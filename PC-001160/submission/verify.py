#!/usr/bin/env python3
"""
Verification script for PC-001160:
"Can cryptochrome spin dynamics explain weak radiofrequency disruption of the avian compass?"

Reproduces every quantitative number, theorem verification, and assertion in SOLUTION.md
using only the Python standard library, NumPy, and SciPy.
"""
import time
import numpy as np
from scipy.linalg import eigh, norm
from scipy.sparse import csc_matrix, eye as speye, kron as spkron, bmat
from scipy.sparse.linalg import spsolve
from scipy.integrate import quad

# ---------------------------------------------------------------------------
# Fundamental constants (CODATA 2018/2022)
# ---------------------------------------------------------------------------
GAMMA_E = 1.76085963023e11          # rad s^-1 T^-1 (g_e * mu_B / hbar)
GAMMA_E_HZ_PER_T = GAMMA_E / (2.0 * np.pi)  # 28.024951424e9 Hz T^-1
MU0 = 4.0 * np.pi * 1e-7            # N A^-2
KB = 1.380649e-23                   # J K^-1

# Published hyperfine principal values (mT) from Hiscock et al. (2016) PNAS
# DOI: 10.1073/pnas.1600341113 and Lee et al. (2014) J. R. Soc. Interface 10.1098/rsif.2013.1063
A_FAD_N5 = (-0.087, -0.100, 1.757)    # I = 1 (FAD*- N5)
A_FAD_N10 = (-0.014, -0.024, 0.605)   # I = 1 (FAD*- N10)
A_FAD_H6 = (-0.400, -0.400, -0.400)   # I = 1/2 (representative ~0.4 mT proton scale for Z-scaling test)
A_TRP_N1 = (0.0, 0.0, 1.0812)         # I = 1 (TrpH*+ N1 axial, Hiscock et al. 2016)
D_DIPOLAR_MT = -0.4                   # mT (~1.9 nm separation, Atkins et al. 2019 / Babcock & Kattnig)


def spin_ops(S: float):
    """Return (Sx, Sy, Sz, I) matrices for spin quantum number S."""
    dim = int(round(2 * S + 1))
    m = np.arange(S, -S - 1, -1, dtype=complex)
    Sz = np.diag(m)
    Sp = np.zeros((dim, dim), dtype=complex)
    for i in range(dim - 1):
        mp = m[i + 1]
        Sp[i, i + 1] = np.sqrt(S * (S + 1) - mp * (mp + 1))
    Sx = 0.5 * (Sp + Sp.conj().T)
    Sy = -0.5j * (Sp - Sp.conj().T)
    return Sx, Sy, Sz, np.eye(dim, dtype=complex)


def kron_list(ops):
    res = ops[0]
    for op in ops[1:]:
        res = np.kron(res, op)
    return res


def build_system(nuclei_specs, B0_T=50e-6, theta=np.pi / 4, phi_B=0.0,
                 D_mT=0.0, J_mT=0.0, M_electrons=2):
    """
    Build M-electron spin Hamiltonian H0 (rad s^-1) and projection operators.
    nuclei_specs: list of (electron_index, spin_I, A_principal_mT_or_3x3)
    """
    sx, sy, sz, _ = spin_ops(0.5)
    e_dims = [2] * M_electrons
    n_dims = [int(round(2 * s[1] + 1)) for s in nuclei_specs]
    all_dims = e_dims + n_dims
    dim = int(np.prod(all_dims))
    Z = int(np.prod(n_dims)) if n_dims else 1

    def embed(op, pos):
        ops = [np.eye(d, dtype=complex) for d in all_dims]
        ops[pos] = op
        return kron_list(ops)

    S_elec = [[embed(op, m) for op in (sx, sy, sz)] for m in range(M_electrons)]
    Stot = [sum(S_elec[m][a] for m in range(M_electrons)) for a in range(3)]

    I_all = np.eye(dim, dtype=complex)
    S01 = sum(S_elec[0][a] @ S_elec[1][a] for a in range(3))
    PS12 = 0.25 * I_all - S01
    PT12 = I_all - PS12
    PS23 = None
    if M_electrons == 3:
        S12 = sum(S_elec[1][a] @ S_elec[2][a] for a in range(3))
        PS23 = 0.25 * I_all - S12

    B0_vec = B0_T * np.array([
        np.sin(theta) * np.cos(phi_B),
        np.sin(theta) * np.sin(phi_B),
        np.cos(theta),
    ])
    H0 = GAMMA_E * sum(B0_vec[a] * Stot[a] for a in range(3))

    for idx, (e_idx, spin_I, A_spec) in enumerate(nuclei_specs):
        Ix, Iy, Iz, _ = spin_ops(spin_I)
        I_ops = [embed(op, M_electrons + idx) for op in (Ix, Iy, Iz)]
        A = np.diag(A_spec) if np.ndim(A_spec) == 1 else np.array(A_spec, dtype=float)
        A_rad = GAMMA_E * 1e-3 * A
        for a in range(3):
            for b in range(3):
                if A_rad[a, b] != 0.0:
                    H0 += A_rad[a, b] * (S_elec[e_idx][a] @ I_ops[b])

    if D_mT != 0.0:
        D_rad = GAMMA_E * 1e-3 * D_mT
        H0 += (2.0 / 3.0) * D_rad * (3.0 * (S_elec[0][2] @ S_elec[1][2]) - S01)
    if J_mT != 0.0:
        J_rad = GAMMA_E * 1e-3 * J_mT
        H0 += -2.0 * J_rad * S01

    return H0, PS12, PT12, PS23, S_elec, Stot, dim, Z


def build_liouvillian_sparse(H0, K, S_elec=None, gamma_rel_list=None, gamma_dep=0.0,
                             PS=None, PT=None, jones_hore_rate=0.0):
    """Build column-stacked superoperator L0 = -i[H0,.] - 1/2{K,.} + D(.)."""
    d = H0.shape[0]
    I_sp = speye(d, format='csc', dtype=complex)
    H0_sp = csc_matrix(H0)
    K_sp = csc_matrix(K)
    L = -1j * (spkron(I_sp, H0_sp, format='csc') - spkron(H0_sp.T, I_sp, format='csc'))
    L += -0.5 * (spkron(I_sp, K_sp, format='csc') + spkron(K_sp.T, I_sp, format='csc'))
    if jones_hore_rate > 0.0 and PS is not None and PT is not None:
        # Jones-Hore (2010) extra ST dephasing: (k_S + k_T)/2 * (P_S rho P_S + P_T rho P_T - rho)
        PS_sp, PT_sp = csc_matrix(PS), csc_matrix(PT)
        L += 0.5 * jones_hore_rate * (
            spkron(PS_sp.T, PS_sp, format='csc')
            + spkron(PT_sp.T, PT_sp, format='csc')
            - speye(d * d, format='csc', dtype=complex)
        )
    if gamma_rel_list is not None:
        for m, g_rel in enumerate(gamma_rel_list):
            if g_rel > 0.0:
                for Sop in S_elec[m]:
                    S_sp = csc_matrix(Sop)
                    S2_sp = S_sp.conj().T @ S_sp
                    L += g_rel * (
                        spkron(S_sp.conj(), S_sp, format='csc')
                        - 0.5 * (spkron(I_sp, S2_sp, format='csc') + spkron(S2_sp.T, I_sp, format='csc'))
                    )
    if gamma_dep > 0.0:
        vecI = np.eye(d, dtype=complex).flatten('F')
        L += gamma_dep * (csc_matrix(np.outer(vecI, vecI.conj()) / d) - speye(d * d, format='csc', dtype=complex))
    return L


def floquet_yield_sparse(L0_sp, G_sp, B1, omega, vec_rho0, vec_KS, n_harm=2):
    """
    Exact non-perturbative phase-averaged Floquet yield for
      d(rho)/dt = (L0 + B1 cos(omega t + phi) G) rho.
    """
    N = L0_sp.shape[0]
    I_sp = speye(N, format='csc', dtype=complex)
    modes = list(range(-n_harm, n_harm + 1))
    M_modes = len(modes)
    blocks = [[None for _ in range(M_modes)] for _ in range(M_modes)]
    coupling = -0.5 * B1 * G_sp
    for idx, n in enumerate(modes):
        blocks[idx][idx] = -L0_sp + 1j * n * omega * I_sp
        if idx > 0:
            blocks[idx][idx - 1] = coupling
        if idx < M_modes - 1:
            blocks[idx][idx + 1] = coupling
    F_mat = bmat(blocks, format='csc')
    rhs = np.zeros(M_modes * N, dtype=complex)
    idx0 = n_harm
    rhs[idx0 * N:(idx0 + 1) * N] = vec_rho0
    sol = spsolve(F_mat, rhs)
    bar_U0 = sol[idx0 * N:(idx0 + 1) * N]
    return float(np.real(np.vdot(vec_KS, bar_U0)))


def exact_eigenbasis_kernel(H0, PS, A_rf, k):
    """
    For K = k I and D = 0, return exact eigenbasis response tensors (W, C_ab, Phi0, normX, normY, evals).
    Here C_ab = X_{ba} Y_{ab} so R_S(omega) = 0.5 Re sum_{a,b} C_ab [1/(k+i(W-w)) + 1/(k+i(W+w))].
    """
    evals, U = eigh(H0)
    PS_e = U.conj().T @ PS @ U
    rho0_e = PS_e / np.trace(PS)
    A_e = U.conj().T @ A_rf @ U
    W = evals[:, None] - evals[None, :]
    bar_rho0_e = rho0_e / (k + 1j * W)
    ES_e = (k * PS_e) / (k - 1j * W)
    Phi0 = float(np.real(np.sum(ES_e.conj() * rho0_e)))
    X_e = 1j * GAMMA_E * (A_e @ ES_e - ES_e @ A_e)
    Y_e = -1j * GAMMA_E * (A_e @ bar_rho0_e - bar_rho0_e @ A_e)
    C_ab = X_e.T * Y_e
    return W, C_ab, Phi0, float(norm(X_e, 'fro')), float(norm(Y_e, 'fro')), evals


def band_integral_R(W, C_ab, k, f1_Hz, f2_Hz):
    """Exact analytical integral int_{f1}^{f2} R_S(2*pi*f) df."""
    w1, w2 = 2.0 * np.pi * f1_Hz, 2.0 * np.pi * f2_Hz
    I1 = 1j * (np.log(k + 1j * (W - w2)) - np.log(k + 1j * (W - w1)))
    I2 = -1j * (np.log(k + 1j * (W + w2)) - np.log(k + 1j * (W + w1)))
    return 0.5 * float(np.real(np.sum(C_ab * (I1 + I2)))) / (2.0 * np.pi)


def point_R(W, C_ab, k, f_Hz):
    """Exact monochromatic action spectrum R_S(2*pi*f)."""
    w = 2.0 * np.pi * f_Hz
    return 0.5 * float(np.real(np.sum(C_ab * (1.0 / (k + 1j * (W - w)) + 1.0 / (k + 1j * (W + w))))))


def main():
    t0 = time.time()
    print("=" * 80)
    print("PC-001160 VERIFICATION SUITE")
    print("=" * 80)
    print(f"gamma_e / (2*pi) = {GAMMA_E_HZ_PER_T/1e9:.6f} GHz/T ({GAMMA_E_HZ_PER_T/1e9:.6f} MHz/mT = {GAMMA_E_HZ_PER_T/1e9:.6f} Hz/nT)")
    f_larmor_50 = GAMMA_E_HZ_PER_T * 50e-6
    w_larmor_50 = 2.0 * np.pi * f_larmor_50
    print(f"Larmor frequency at B0 = 50.0 uT: {f_larmor_50/1e6:.5f} MHz")

    # =========================================================================
    # SECTION 1: Lemma 1 Operator-Norm Sharpness & Effect-Operator Range
    # =========================================================================
    print("\n[1] Lemma 1: Commutator-Norm Sharpness & Adjoint Effect Operator Range")
    rng = np.random.default_rng(2026)
    sx, sy, sz, I2 = spin_ops(0.5)
    A2 = np.kron(sz, I2) + np.kron(I2, sz)
    A3 = kron_list([sz, I2, I2]) + kron_list([I2, sz, I2]) + kron_list([I2, I2, sz])
    for M, A_op in [(2, A2), (3, A3)]:
        d = A_op.shape[0]
        max_c1, max_c2 = 0.0, 0.0
        for _ in range(2000):
            U = np.linalg.qr(rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d)))[0]
            E = U @ np.diag(rng.uniform(0.0, 1.0, size=d)) @ U.conj().T
            c1 = E @ A_op - A_op @ E
            c2 = A_op @ c1 - c1 @ A_op
            max_c1 = max(max_c1, float(norm(c1, 2)))
            max_c2 = max(max_c2, float(norm(c2, 2)))
        # Exact extremal saturation on |+> = (|+M/2> + |-M/2>)/sqrt(2)
        psi_ext = np.zeros(d, dtype=complex)
        psi_ext[0] = 1.0 / np.sqrt(2.0)
        psi_ext[-1] = 1.0 / np.sqrt(2.0)
        E_ext = np.outer(psi_ext, psi_ext.conj())
        ext_c1 = float(norm(E_ext @ A_op - A_op @ E_ext, 2))
        ext_c2 = float(norm(A_op @ (A_op @ E_ext - E_ext @ A_op) - (A_op @ E_ext - E_ext @ A_op) @ A_op, 2))
        assert max_c1 <= M / 2.0 + 1e-12
        assert max_c2 <= M**2 / 2.0 + 1e-12
        assert abs(ext_c1 - M / 2.0) < 1e-12
        assert abs(ext_c2 - M**2 / 2.0) < 1e-12
        print(f"  M={M}: random max ||[E,A]||_inf={max_c1:.4f}, extremal={ext_c1:.4f} (bound {M/2:.4f}); "
              f"random max ||[A,[A,E]]||_inf={max_c2:.4f}, extremal={ext_c2:.4f} (bound {M**2/2:.4f})")

    # =========================================================================
    # SECTION 2: Theorem 1 (Floquet vs 2nd-Order, Quartic Remainder, Asymmetric kS!=kT, Depolarization)
    # =========================================================================
    print("\n[2] Theorem 1: Non-Perturbative Floquet, Quartic Remainder, Asymmetric Rates, & Relaxation")
    H1, PS1, PT1, _, S1e, S1t, d1, _ = build_system([(0, 1.0, A_FAD_N5)], B0_T=50e-6, theta=np.pi / 4)
    k = 1e6
    L0_1 = build_liouvillian_sparse(H1, k * np.eye(d1))
    rho0_1 = PS1 / np.trace(PS1)
    vr0_1 = rho0_1.flatten('F')
    vKS_1 = (k * PS1).flatten('F')
    vES_1 = spsolve(-L0_1.conj().T, vKS_1)
    ES_1 = vES_1.reshape((d1, d1), order='F')
    ev_ES1 = np.linalg.eigvalsh(0.5 * (ES_1 + ES_1.conj().T))
    assert ev_ES1.min() >= -1e-12 and ev_ES1.max() <= 1.0 + 1e-12
    Phi0_1 = float(np.real(np.vdot(vES_1, vr0_1)))
    print(f"  FAD(N5)-Z (k=1e6 s^-1): Phi0={Phi0_1:.6f}, eig(E_S^(0)) in [{ev_ES1.min():.6f}, {ev_ES1.max():.6f}]")

    I1_sp = speye(d1, format='csc', dtype=complex)
    A1_sp = csc_matrix(S1t[1])
    G1_sp = -1j * GAMMA_E * (spkron(I1_sp, A1_sp, format='csc') - spkron(A1_sp.T, I1_sp, format='csc'))
    vbr_1 = spsolve(-L0_1, vr0_1)
    R_lar_1 = float(np.real(np.vdot(
        G1_sp.conj().T @ vES_1,
        spsolve(-L0_1 - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_1)
    )))

    for B1_nT in [15.0, 500.0]:
        B1 = B1_nT * 1e-9
        Phi_fl = floquet_yield_sparse(L0_1, G1_sp, B1, w_larmor_50, vr0_1, vKS_1, n_harm=2)
        dPhi_fl = Phi_fl - Phi0_1
        dPhi_2 = 0.5 * (B1 ** 2) * R_lar_1
        rem_actual = abs(dPhi_fl - dPhi_2)
        rem_bound = (3.0 * (2 ** 4) / 16.0) * (GAMMA_E * B1 / k) ** 4
        thm1_bnd = 2.0 * (GAMMA_E * (B1 / np.sqrt(2.0)) / k) ** 2
        assert abs(dPhi_fl) <= thm1_bnd
        assert rem_actual <= rem_bound
        print(f"  Floquet B1={B1_nT:5.1f} nT: exact={dPhi_fl:+.6e}, 2nd-ord={dPhi_2:+.6e}, "
              f"|rem|={rem_actual:.2e} <= rem4_bnd={rem_bound:.2e}, Thm1_bnd={thm1_bnd:.3e} ({thm1_bnd/abs(dPhi_fl):.1f}x)")

    # Asymmetric recombination k_S != k_T
    print("  Asymmetric recombination (FAD(N5)-Z, B1=15 nT @ Larmor):")
    for kS, kT in [(1e6, 1e6), (5e6, 1e6), (1e6, 5e6), (1e7, 1e6), (1e6, 1e7)]:
        L_a = build_liouvillian_sparse(H1, kS * PS1 + kT * PT1)
        vES_a = spsolve(-L_a.conj().T, (kS * PS1).flatten('F'))
        vbr_a = spsolve(-L_a, vr0_1)
        tau_a = float(np.real(np.trace(vbr_a.reshape((d1, d1), order='F'))))
        R_a = float(np.real(np.vdot(
            G1_sp.conj().T @ vES_a,
            spsolve(-L_a - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_a)
        )))
        dPhi_a = abs(0.5 * (15e-9) ** 2 * R_a)
        kmin = min(kS, kT)
        bnd_a = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0))) ** 2 * tau_a / kmin
        assert dPhi_a <= bnd_a
        print(f"    kS={kS:.0e}, kT={kT:.0e}: tau_bar={tau_a*1e6:.3f} us, |dPhi|={dPhi_a:.3e} <= bnd={bnd_a:.3e}")

    # Non-Haberkorn Jones-Hore (2010) reaction operator & unequal g-factors (Delta g) checks
    L_jh = build_liouvillian_sparse(H1, k * np.eye(d1), PS=PS1, PT=PT1, jones_hore_rate=2.0 * k)
    vES_jh = spsolve(-L_jh.conj().T, vKS_1)
    ES_jh = vES_jh.reshape((d1, d1), order='F')
    ev_ES_jh = np.linalg.eigvalsh(0.5 * (ES_jh + ES_jh.conj().T))
    assert ev_ES_jh.min() >= -1e-12 and ev_ES_jh.max() <= 1.0 + 1e-12
    vbr_jh = spsolve(-L_jh, vr0_1)
    R_jh = float(np.real(np.vdot(
        G1_sp.conj().T @ vES_jh,
        spsolve(-L_jh - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_jh)
    )))
    dPhi_jh_15 = abs(0.5 * (15e-9) ** 2 * R_jh)
    Phi0_jh = float(np.real(np.vdot(vES_jh, vr0_1)))
    dPhi_jh_w = abs(float(np.real(np.vdot(vKS_1, spsolve(-(L_jh + 0.25 * 1e-24 * (G1_sp @ G1_sp)), vr0_1)))) - Phi0_jh)
    assert dPhi_jh_15 <= 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k) ** 2
    assert dPhi_jh_w <= 0.5 * (GAMMA_E ** 2) * 1e-24 / k
    print(f"  Jones-Hore (2010) kinetics (k=1e6 s^-1): eig(E_S^(0)) in [{ev_ES_jh.min():.4f}, {ev_ES_jh.max():.4f}], "
          f"|dPhi(15nT)|={dPhi_jh_15:.3e} <= {2.0*(GAMMA_E*(15e-9/np.sqrt(2.0))/k)**2:.3e}, "
          f"|dPhi(white)|={dPhi_jh_w:.3e} <= {0.5*(GAMMA_E**2)*1e-24/k:.3e}")

    # Unequal g-factors (g1=2.0034, g2=2.0026; typical organic radical Delta g ~ 8e-4)
    g_ratio_1, g_ratio_2 = 2.0034 / 2.0023193, 2.0026 / 2.0023193
    A1_dg = csc_matrix(g_ratio_1 * S1e[0][1] + g_ratio_2 * S1e[1][1])
    G1_dg = -1j * GAMMA_E * (spkron(I1_sp, A1_dg, format='csc') - spkron(A1_dg.T, I1_sp, format='csc'))
    R_dg = float(np.real(np.vdot(
        G1_dg.conj().T @ vES_1,
        spsolve(-L0_1 - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_dg @ vbr_1)
    )))
    dPhi_dg = abs(0.5 * (15e-9) ** 2 * R_dg)
    bnd_dg = 0.5 * ((g_ratio_1 + g_ratio_2) * GAMMA_E * (15e-9 / np.sqrt(2.0)) / k) ** 2
    assert dPhi_dg <= bnd_dg
    print(f"  Unequal g-factors (g1=2.0034, g2=2.0026): |dPhi(15nT)|={dPhi_dg:.3e} <= generalized bnd={bnd_dg:.3e}")

    # Global depolarization Corollary 1b/2b vs local electron-spin random-field relaxation
    print("  Relaxation suppression (FAD(N5)-Z, k=1e5 s^-1 [tau=10 us], B1=15 nT & S0=1e-24 T^2/Hz):")
    k_rel_base = 1e5
    vKS_r = (k_rel_base * PS1).flatten('F')
    S0_eng = 1e-24
    for g_r in [0.0, 1e5, 1e6, 1e7]:
        L_dep = build_liouvillian_sparse(H1, k_rel_base * np.eye(d1), gamma_dep=g_r)
        vES_d = spsolve(-L_dep.conj().T, vKS_r)
        vbr_d = spsolve(-L_dep, vr0_1)
        R_d = float(np.real(np.vdot(
            G1_sp.conj().T @ vES_d,
            spsolve(-L_dep - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_d)
        )))
        dPhi_dep_15 = abs(0.5 * (15e-9) ** 2 * R_d)
        Phi0_d = float(np.real(np.vdot(vES_d, vr0_1)))
        dPhi_dep_w = abs(float(np.real(np.vdot(vKS_r, spsolve(-(L_dep + 0.25 * S0_eng * (G1_sp @ G1_sp)), vr0_1)))) - Phi0_d)

        L_loc = build_liouvillian_sparse(H1, k_rel_base * np.eye(d1), S1e, [g_r, g_r])
        vES_l = spsolve(-L_loc.conj().T, vKS_r)
        vbr_l = spsolve(-L_loc, vr0_1)
        R_l = float(np.real(np.vdot(
            G1_sp.conj().T @ vES_l,
            spsolve(-L_loc - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_l)
        )))
        dPhi_loc_15 = abs(0.5 * (15e-9) ** 2 * R_l)
        Phi0_l = float(np.real(np.vdot(vES_l, vr0_1)))
        dPhi_loc_w = abs(float(np.real(np.vdot(vKS_r, spsolve(-(L_loc + 0.25 * S0_eng * (G1_sp @ G1_sp)), vr0_1)))) - Phi0_l)

        k_eff = k_rel_base + g_r
        # Exact Corollary 1b/2b (M=2, ||rho_tr(0)||_1 = 3/2)
        bnd_15 = min(2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k_rel_base) ** 2,
                     3.0 * k_rel_base * (GAMMA_E * (15e-9 / np.sqrt(2.0))) ** 2 / (k_eff ** 3))
        bnd_w = min(0.5 * (GAMMA_E ** 2) * S0_eng / k_rel_base,
                    0.75 * k_rel_base * (GAMMA_E ** 2) * S0_eng / (k_eff ** 2))
        assert dPhi_dep_15 <= bnd_15 and dPhi_loc_15 <= bnd_15
        assert dPhi_dep_w <= bnd_w and dPhi_loc_w <= bnd_w
        print(f"    gamma={g_r:7.1e}: 15nT [dep={dPhi_dep_15:.2e}, loc={dPhi_loc_15:.2e}, bnd={bnd_15:.2e}] | "
              f"white [dep={dPhi_dep_w:.2e}, loc={dPhi_loc_w:.2e}, bnd={bnd_w:.2e}]")

    # Extremal sharpness check (M=2 resonant model)
    S1m = [np.kron(op, I2) for op in (sx, sy, sz)]
    S2m = [np.kron(I2, op) for op in (sx, sy, sz)]
    Stm = [S1m[a] + S2m[a] for a in range(3)]
    PSm = 0.25 * np.eye(4) - sum(S1m[a] @ S2m[a] for a in range(3))
    H_ext = (20.0 * k) * Stm[2] + (50.0 * k) * (S1m[2] - S2m[2])
    W_ex, C_ex, _, _, _, _ = exact_eigenbasis_kernel(H_ext, PSm, Stm[0], k)
    w_res = np.unique(np.round(np.abs(W_ex[np.abs(C_ex) > 1e-10 * np.max(np.abs(C_ex))]), 1))
    max_R_ex = max(abs(point_R(W_ex, C_ex, k, w / (2.0 * np.pi))) for w in w_res)
    dPhi_ex_15 = 0.5 * (15e-9) ** 2 * max_R_ex
    dPhi_ex_w = abs(0.25 * S0_eng * float(np.real(np.sum(C_ex))))
    bnd_ex_15 = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k) ** 2
    bnd_ex_w = 0.5 * (GAMMA_E ** 2) * S0_eng / k
    assert dPhi_ex_15 <= bnd_ex_15 and dPhi_ex_w <= bnd_ex_w
    print(f"  Sharpness (extremal M=2 model, k=1e6 s^-1): mono 15nT={dPhi_ex_15:.4e} (bound {bnd_ex_15:.4e}, "
          f"ratio={bnd_ex_15/dPhi_ex_15:.2f}x); white 1 pT/rtHz={dPhi_ex_w:.4e} (bound {bnd_ex_w:.4e}, ratio={bnd_ex_w/dPhi_ex_w:.2f}x)")

    # =========================================================================
    # SECTION 3: Theorem 2 Direct Stratonovich Stochastic Trajectory Cross-Check
    # =========================================================================
    print("\n[3] Theorem 2: Direct Stratonovich Stochastic Trajectory Verification of Itô-Lindblad Prefactor")
    k_mc = 1e6
    H_mc, PS_mc, _, _, _, St_mc, d_mc, Z_mc = build_system([(0, 0.5, (-0.1, -0.1, 1.5))], B0_T=50e-6, theta=np.pi / 4)
    L0_mc = build_liouvillian_sparse(H_mc, k_mc * np.eye(d_mc))
    rho0_mc = PS_mc / np.trace(PS_mc)
    vr0_mc = rho0_mc.flatten('F')
    vKS_mc = (k_mc * PS_mc).flatten('F')
    I_mc = speye(d_mc, format='csc', dtype=complex)
    A_mc_sp = csc_matrix(St_mc[1])
    G_mc_sp = -1j * GAMMA_E * (spkron(I_mc, A_mc_sp, format='csc') - spkron(A_mc_sp.T, I_mc, format='csc'))

    S0_mc = 4.0 * (0.25 * k_mc) / (GAMMA_E ** 2)
    Phi0_mc = float(np.real(np.vdot(vKS_mc, spsolve(-L0_mc, vr0_mc))))
    Phi_ito = float(np.real(np.vdot(vKS_mc, spsolve(-(L0_mc + 0.25 * S0_mc * (G_mc_sp @ G_mc_sp)), vr0_mc))))
    dPhi_ito = Phi_ito - Phi0_mc
    thm2_mc_bnd = 0.5 * (GAMMA_E ** 2) * S0_mc / k_mc
    assert abs(dPhi_ito) <= thm2_mc_bnd

    rng_mc = np.random.default_rng(12345)
    dt = 2e-9
    n_steps = 6000
    # Verify one-sided FFT PSD convention S1(f) = (2*dt/N)|rfft(b)|^2 = S0
    b_check = np.sqrt(S0_mc / (2.0 * dt)) * rng_mc.normal(size=n_steps)
    S1_emp = float(np.mean((2.0 * dt / n_steps) * np.abs(np.fft.rfft(b_check)[1:-1]) ** 2))
    assert abs(S1_emp / S0_mc - 1.0) < 0.05

    ev_H, U_H = eigh(H_mc)
    U_half = U_H @ np.diag(np.exp(-0.5j * ev_H * dt)) @ U_H.conj().T
    U_full = U_H @ np.diag(np.exp(-1.0j * ev_H * dt)) @ U_H.conj().T
    ev_Sy, V_Sy = eigh(St_mc[1])
    ev_PS, vec_PS = eigh(PS_mc)
    S_states = vec_PS[:, ev_PS > 0.5]

    t_grid = np.arange(n_steps) * dt
    weights = k_mc * np.exp(-k_mc * t_grid) * dt
    weights[0] *= 0.5
    weights[-1] *= 0.5

    psi_cur = S_states.copy()
    Phi0_grid = 0.0
    for n in range(n_steps):
        Phi0_grid += weights[n] * float(np.real(np.sum(psi_cur.conj() * (PS_mc @ psi_cur)))) / Z_mc
        psi_cur = U_full @ psi_cur

    M_step = V_Sy.conj().T @ U_full @ V_Sy
    PS_phi = V_Sy.conj().T @ U_half @ PS_mc @ U_half.conj().T @ V_Sy
    phi_init = V_Sy.conj().T @ U_half @ S_states
    sigma_alpha = GAMMA_E * np.sqrt(S0_mc * dt / 2.0)

    # Fast vectorized Stratonovich propagation exploiting S_tot,y eigenvalues in {-1, 0, +1}
    N_traj = 6000
    batch_size = 2000
    idx_neg = np.where(ev_Sy < -0.5)[0]
    idx_pos = np.where(ev_Sy > 0.5)[0]
    yields_mc = np.zeros(N_traj)
    for b0 in range(0, N_traj, batch_size):
        nb = min(batch_size, N_traj - b0)
        y_batch = np.zeros(nb)
        for m_nuc in range(Z_mc):
            phi = np.repeat(phi_init[:, m_nuc:m_nuc + 1], nb, axis=1)
            y_m = np.zeros(nb)
            for n in range(n_steps):
                y_m += weights[n] * np.real(np.sum(phi.conj() * (PS_phi @ phi), axis=0))
                alphas = sigma_alpha * rng_mc.normal(size=nb)
                c_a = np.cos(alphas)
                s_a = np.sin(alphas)
                phi[idx_neg] *= (c_a + 1j * s_a)
                phi[idx_pos] *= (c_a - 1j * s_a)
                phi = M_step @ phi
            y_batch += y_m / Z_mc
        yields_mc[b0:b0 + nb] = y_batch

    dPhi_mc = float(np.mean(yields_mc)) - Phi0_grid
    se_mc = float(np.std(yields_mc, ddof=1) / np.sqrt(N_traj))
    z_mc = abs(dPhi_mc - dPhi_ito) / se_mc
    assert z_mc < 3.0 and abs(dPhi_mc - dPhi_ito) / abs(dPhi_ito) < 0.05
    print(f"  One-sided PSD S0={S0_mc:.6e} T^2/Hz; empirical FFT S1={S1_emp:.6e} (ratio={S1_emp/S0_mc:.4f})")
    print(f"  Exact Itô-Lindblad (1/4 gamma_e^2 S0) dPhi = {dPhi_ito:+.6e}")
    print(f"  Direct Stratonovich MC ({N_traj} traj) dPhi = {dPhi_mc:+.6e} +/- {se_mc:.2e} (z={z_mc:.2f})")

    # =========================================================================
    # SECTION 4: Theorem 3 (Closed-Form Dispersive Integral & Nuclear Z-Scaling)
    # =========================================================================
    print("\n[4] Theorem 3: Exact Dispersive Integral Identity & Nuclear-Spin Z-Scaling")
    for a_val in [0.5, 5.0, 50.0, 500.0]:
        u0 = np.sqrt(1.0 + a_val ** 2)
        f_ha = lambda u: abs((a_val - u) / (1.0 + (u - a_val) ** 2) + (a_val + u) / (1.0 + (u + a_val) ** 2))
        num_int = quad(f_ha, 0.0, u0, limit=200)[0] + quad(f_ha, u0, np.inf, limit=200)[0]
        exact_int = 2.0 * np.arcsinh(a_val)
        assert abs(num_int - exact_int) / exact_int < 1e-7
    print("  Verified exact closed-form identity int_0^inf |h_a(u)| du = 2*arsinh(a) to < 1e-7 across a in [0.5, 500].")

    z_configs = [
        ("Z=1  (no nuclei)",             []),
        ("Z=2  (1x I=1/2)",              [(0, 0.5, A_FAD_H6)]),
        ("Z=3  (FAD N5)",                [(0, 1.0, A_FAD_N5)]),
        ("Z=6  (FAD N5, H6)",            [(0, 1.0, A_FAD_N5), (0, 0.5, A_FAD_H6)]),
        ("Z=9  (FAD N5, N10)",           [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10)]),
        ("Z=18 (FAD N5,N10,H6)",         [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (0, 0.5, A_FAD_H6)]),
        ("Z=27 (FAD N5,N10 + Trp N1)",   [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)]),
    ]
    g2_over_k = (GAMMA_E ** 2) / k
    XY_univ = 2.0 * np.sqrt(2.0) * g2_over_k
    f_grid_z = np.linspace(0.0, 150e6, 3001)
    w_grid_z = 2.0 * np.pi * f_grid_z

    for label, specs in z_configs:
        H0, PS, _, _, _, Stot, _, Z = build_system(specs, B0_T=50e-6, theta=np.pi / 4)
        W, C_ab, _, nX, nY, evals = exact_eigenbasis_kernel(H0, PS, Stot[1], k)
        prod_XY = nX * nY
        Omega_max = float(evals.max() - evals.min())
        fac_L1 = np.sqrt(1.0 / 16.0 + (np.arcsinh(Omega_max / k) ** 2) / (4.0 * np.pi ** 2))
        L1_bnd = fac_L1 * XY_univ
        mask = np.abs(C_ab) > 1e-14 * max(np.max(np.abs(C_ab)), 1e-30)
        c_nz, w_nz = C_ab[mask], W[mask]
        R_vals = np.zeros_like(f_grid_z)
        if len(c_nz) > 0:
            for i0 in range(0, len(w_grid_z), 500):
                wc = w_grid_z[i0:i0 + 500][:, None]
                R_vals[i0:i0 + 500] = 0.5 * np.real(
                    np.sum(c_nz[None, :] * (1.0 / (k + 1j * (w_nz[None, :] - wc)) + 1.0 / (k + 1j * (w_nz[None, :] + wc))), axis=1)
                )
        L1_num = float(np.trapezoid(np.abs(R_vals), f_grid_z))
        assert prod_XY <= XY_univ + 1e-12
        assert L1_num <= L1_bnd + 1e-12
        print(f"  {label:28s}: ||X||2||Y||2/(g^2/k)={prod_XY/g2_over_k:.4f} (<= {2*np.sqrt(2):.4f}), "
              f"L1_num/(g^2/k)={L1_num/g2_over_k:.5f} (<= {L1_bnd/g2_over_k:.3f})")

    # =========================================================================
    # SECTION 5: Theorem 4 (Two-Tier High-Frequency Spectral Cutoff & Tail Bound)
    # =========================================================================
    print("\n[5] Theorem 4: Two-Tier Spectral Cutoff on Published [FAD(N5,N10)-TrpH(N1)]")
    Ix, Iy, Iz, I3 = spin_ops(1.0)
    B0_v = 50e-6 * np.array([np.sin(np.pi / 4), 0.0, np.cos(np.pi / 4)])
    H_r1 = GAMMA_E * sum(B0_v[a] * kron_list([[sx, sy, sz][a], I3, I3]) for a in range(3))
    for a in range(3):
        H_r1 += GAMMA_E * 1e-3 * A_FAD_N5[a] * kron_list([[sx, sy, sz][a], [Ix, Iy, Iz][a], I3])
        H_r1 += GAMMA_E * 1e-3 * A_FAD_N10[a] * kron_list([[sx, sy, sz][a], I3, [Ix, Iy, Iz][a]])
    ev_r1 = eigh(H_r1, eigvals_only=True)
    df_r1 = float((ev_r1.max() - ev_r1.min()) / (2.0 * np.pi))

    H_r2 = GAMMA_E * sum(B0_v[a] * kron_list([[sx, sy, sz][a], I3]) for a in range(3))
    for a in range(3):
        H_r2 += GAMMA_E * 1e-3 * A_TRP_N1[a] * kron_list([[sx, sy, sz][a], [Ix, Iy, Iz][a]])
    ev_r2 = eigh(H_r2, eigvals_only=True)
    df_r2 = float((ev_r2.max() - ev_r2.min()) / (2.0 * np.pi))
    print(f"  Single-radical spans: Delta_f^(FAD N5,N10)={df_r1/1e6:.3f} MHz, Delta_f^(TrpH N1)={df_r2/1e6:.3f} MHz")
    print(f"  Tier-1 secular cutoff={max(df_r1, df_r2)/1e6:.3f} MHz; Tier-2 absolute cutoff={(df_r1+df_r2)/1e6:.3f} MHz")

    for D_val in [0.0, D_DIPOLAR_MT]:
        H0, PS, _, _, _, Stot, _, _ = build_system(
            [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)],
            B0_T=50e-6, theta=np.pi / 4, D_mT=D_val
        )
        W, C_ab, _, nX, nY, evals = exact_eigenbasis_kernel(H0, PS, Stot[1], k)
        Omega_max = float(evals.max() - evals.min())
        print(f"  D={D_val:+.1f} mT (Omega_max/(2pi)={Omega_max/(2*np.pi*1e6):.3f} MHz), band yields at 1 pT/rtHz:")
        bands = [
            ("0.1-100 kHz (Kobylkov)",  1e2, 1e5),
            ("0.05-5 MHz  (Engels)",    5e4, 5e6),
            ("0.1-10 MHz  (Ritz/Schw)", 1e5, 10e6),
            ("20-30 MHz   (<Tier1)",    20e6, 30e6),
            ("55-65 MHz   (<Tier1)",    55e6, 65e6),
            ("75-85 MHz   (T1..T2)",    75e6, 85e6),
            ("105-115 MHz (>Tier2)",    105e6, 115e6),
            ("140-150 MHz (Leb23)",     140e6, 150e6),
            ("235-245 MHz (Leb23)",     235e6, 245e6),
        ]
        for blab, f1, f2 in bands:
            val = S0_eng * band_integral_R(W, C_ab, k, f1, f2)
            print(f"    {blab:24s}: dPhi = {val:+.4e}")
        # Verify exact Theorem 4 tail inequality for all f > Omega_max/(2*pi)
        for f_hi in [120e6, 145e6, 240e6]:
            w_hi = 2.0 * np.pi * f_hi
            R_hi = abs(point_R(W, C_ab, k, f_hi))
            tail_bnd_tight = (np.sqrt(k**2 + Omega_max**2) / (w_hi**2 - Omega_max**2 + k**2)) * (nX * nY)
            tail_bnd_univ = (np.sqrt(k**2 + Omega_max**2) / (w_hi**2 - Omega_max**2 + k**2)) * XY_univ
            assert R_hi <= tail_bnd_tight <= tail_bnd_univ
        max_t1 = max(abs(point_R(W, C_ab, k, f)) for f in np.linspace(0.5e6, 67e6, 666))
        max_t2 = max(abs(point_R(W, C_ab, k, f)) for f in np.linspace(70e6, 99e6, 291))
        max_t3 = max(abs(point_R(W, C_ab, k, f)) for f in np.linspace(110e6, 250e6, 141))
        assert max_t3 / max_t1 < 1e-4
        print(f"    Peak |R|: Tier1={max_t1:.3e}, Tier1-2={max_t2:.3e} ({max_t2/max_t1:.2e}), >Tier2={max_t3:.3e} ({max_t3/max_t1:.2e}); Thm4 tail verified.")

        # 3D isotropic uncorrelated broadband RF check (S_{1,x}=S_{1,y}=S_{1,z}=S_tot/3)
        dPhi_3d_eng = 0.0
        for ax in range(3):
            W_ax, C_ax, _, _, _, _ = exact_eigenbasis_kernel(H0, PS, Stot[ax], k)
            dPhi_3d_eng += (S0_eng / 3.0) * band_integral_R(W_ax, C_ax, k, 50e3, 5e6)
        bnd_pars_3d = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0_eng / k * np.sqrt(4.95e6 / k)
        assert abs(dPhi_3d_eng) <= bnd_pars_3d
        print(f"    3D isotropic Engels (S_tot=1e-24 T^2/Hz, S_a=S_tot/3): dPhi={dPhi_3d_eng:+.4e} <= Thm3a(S_tot)={bnd_pars_3d:.3e}")

    # =========================================================================
    # SECTION 6: Quantum Needle, Realistic ErCry4a, Kattnig M=3 Triad, & Diurnal Shift
    # =========================================================================
    print("\n[6] Quantum Needle, Realistic ErCry4a Core, Diurnal Benchmark, & Kattnig M=3 Triad")
    thetas = np.array([0.0, np.pi / 6, np.pi / 4, np.pi / 3, np.radians(85.0), np.radians(89.0), np.pi / 2])
    realistic_results = {}
    for name, specs, D_val in [
        ("FAD(N5,N10)-Z (D=0)",           [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10)], 0.0),
        ("FAD(N5,N10)-TrpH(N1) (D=0)",    [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)], 0.0),
        ("FAD(N5,N10)-TrpH(N1) (D=-0.4)", [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)], D_DIPOLAR_MT),
    ]:
        for k_val in [1e6, 2e5]:
            phi0s, lar15s, engs = [], [], []
            for th in thetas:
                H0, PS, _, _, _, Stot, _, _ = build_system(specs, B0_T=50e-6, theta=th, D_mT=D_val)
                W, C_ab, Phi0, _, _, _ = exact_eigenbasis_kernel(H0, PS, Stot[1], k_val)
                phi0s.append(Phi0)
                lar15s.append(0.5 * (15e-9) ** 2 * point_R(W, C_ab, k_val, f_larmor_50))
                engs.append(S0_eng * band_integral_R(W, C_ab, k_val, 50e3, 5e6))
            contrast = max(phi0s) - min(phi0s)
            max_lar = max(abs(x) for x in lar15s)
            max_eng = max(abs(x) for x in engs)
            bnd_lar = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k_val) ** 2
            bnd_pars = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0_eng / k_val * np.sqrt(4.95e6 / k_val)
            assert max_lar <= bnd_lar and max_eng <= bnd_pars
            realistic_results[(name, k_val)] = (contrast, max_lar, max_eng)
            print(f"  {name:31s} k={k_val:.0e}: compass={contrast:.4f} | "
                  f"15nT_Lar={max_lar:.2e} (ratio={max_lar/contrast:.2e}) | Engels={max_eng:.2e} (ratio={max_eng/contrast:.2e})")

        # Diurnal 25 nT static shift & 1-deg angular jitter at k=1e6 s^-1
        def phi_static(B0_val, th):
            H0, PS, _, _, _, _, _, Z = build_system(specs, B0_T=B0_val, theta=th, D_mT=D_val)
            ev, U = eigh(H0)
            PS_e = U.conj().T @ PS @ U
            W = ev[:, None] - ev[None, :]
            return float(np.real(np.sum(np.abs(PS_e) ** 2 * (k ** 2 / (k ** 2 + W ** 2)))) / Z)
        dphi_diu = max(abs(phi_static(50e-6 + 25e-9, th) - phi_static(50e-6, th)) for th in [0.0, np.pi / 4, np.radians(85.0), np.pi / 2])
        dphi_1deg = max(abs(phi_static(50e-6, th + np.radians(1.0)) - phi_static(50e-6, th)) for th in [np.pi / 4, np.radians(85.0)])
        print(f"    -> Diurnal(25 nT)={dphi_diu:.3e}, 1-deg jitter={dphi_1deg:.3e} "
              f"(diurnal/Engels={dphi_diu/realistic_results[(name, 1e6)][2]:.1f}x)")

    # Kattnig (2017) M=3 radical triad under dipolar blocking D=-0.4 mT
    print("  Kattnig (2017) M=3 Radical Triad (FAD(N5)-Trp-Scav, D=-0.4 mT, k_b=k_f=1e6 s^-1):")
    k_b, k_f = 1e6, 1e6
    triad_contrasts = []
    for k_X in [0.0, 1e6, 1e7, 5e7]:
        phis_rec = []
        dPhi_rf = 0.0
        bnd3 = 0.0
        for th in [0.0, np.pi / 4, np.pi / 2]:
            H3, PS12, _, PS23, S3e, S3t, d3, _ = build_system([(0, 1.0, A_FAD_N5)], B0_T=50e-6, theta=th, D_mT=D_DIPOLAR_MT, M_electrons=3)
            K3 = k_b * PS12 + k_f * np.eye(d3) + k_X * PS23
            L3 = build_liouvillian_sparse(H3, K3)
            vr0 = (PS12 / np.trace(PS12)).flatten('F')
            vErec = spsolve(-L3.conj().T, (k_b * PS12).flatten('F'))
            phis_rec.append(float(np.real(np.vdot(vErec, vr0))))
            if abs(th - np.pi / 4) < 1e-6:
                vbr = spsolve(-L3, vr0)
                I3_sp = speye(d3, format='csc', dtype=complex)
                A3_sp = csc_matrix(S3t[1])
                G3_sp = -1j * GAMMA_E * (spkron(I3_sp, A3_sp, format='csc') - spkron(A3_sp.T, I3_sp, format='csc'))
                R3 = float(np.real(np.vdot(
                    G3_sp.conj().T @ vErec,
                    spsolve(-L3 - 1j * w_larmor_50 * speye(d3 * d3, format='csc', dtype=complex), G3_sp @ vbr)
                )))
                dPhi_rf = abs(0.5 * (15e-9) ** 2 * R3)
                tau3 = float(np.real(np.trace(vbr.reshape((d3, d3), order='F'))))
                bnd3 = (9.0 / 2.0) * (GAMMA_E * (15e-9 / np.sqrt(2.0))) ** 2 * tau3 / k_f
        c_tri = abs(phis_rec[0] - phis_rec[2])
        triad_contrasts.append(c_tri)
        assert dPhi_rf <= bnd3
        print(f"    k_X={k_X:5.0e}: compass={c_tri:.5f}, |dPhi(15nT)|={dPhi_rf:.3e} <= Thm1(M=3)_bnd={bnd3:.3e} (RF/compass={dPhi_rf/c_tri:.2e})")
    assert triad_contrasts[-1] / triad_contrasts[0] > 15.0  # confirms >15x static Zeno amplification!
    print(f"    -> Confirmed {triad_contrasts[-1]/triad_contrasts[0]:.1f}x static chemical-Zeno amplification while strictly obeying M=3 RF bound.")

    # =========================================================================
    # SECTION 7: Theorem 5 (Exact Hellinger/Data-Processing Photon Budget, tau_min, & Magnetite Hybrid)
    # =========================================================================
    print("\n[7] Theorem 5: Decoder-Independent Hellinger Photon Budget, Minimum Lifetimes, & Magnetite Hybrid")
    # Verify exact non-asymptotic Hellinger identity (at dq = 0.05 to avoid float64 cancellation in 1 - F^2)
    for p_ref, dq_ref in [(0.30, 0.05), (0.25, 0.10), (0.50, 0.01)]:
        q_ref = p_ref + dq_ref
        F_hell = np.sqrt(p_ref * q_ref) + np.sqrt((1.0 - p_ref) * (1.0 - q_ref))
        one_minus_F2_exact = 1.0 - F_hell ** 2
        one_minus_F2_alg = (dq_ref ** 2) / ((np.sqrt(p_ref * (1.0 - q_ref)) + np.sqrt((1.0 - p_ref) * q_ref)) ** 2)
        assert abs(one_minus_F2_exact - one_minus_F2_alg) / one_minus_F2_alg < 1e-11
    print(f"  Verified exact Hellinger identity 1 - F^2 = dPhi^2 / (sqrt(p(1-q)) + sqrt((1-p)q))^2 (rel err < 1e-11).")

    # Reference behavioral thresholds at tau = 1 us and 10 us (Phi_S = 0.30 -> p(1-p) = 0.21, TV = 0.25)
    tv_target = 0.25
    p_var = 0.30 * 0.70  # 0.21
    Om_full = 2.0 * np.pi * 220e6
    for tau_us in [1.0, 10.0]:
        kv = 1.0 / (tau_us * 1e-6)
        print(f"  --- Hamiltonian-independent M=2 ceilings at tau = {tau_us:.0f} us (k_min = {kv:.0e} s^-1) ---")
        for label, B1_nT in [("Ritz 2009 (1.315 MHz, 15 nT)", 15.0), ("Ritz 2004 (7.0 MHz, 470 nT)", 470.0)]:
            B1 = B1_nT * 1e-9
            b1 = 2.0 * (GAMMA_E * (B1 / np.sqrt(2.0)) / kv) ** 2
            rem4 = 3.0 * (GAMMA_E * B1 / kv) ** 4
            Nmin = 4.0 * p_var * (tv_target ** 2) / (b1 ** 2)
            print(f"    {label:36s}: Thm1={b1:.3e} (rem4={rem4:.2e}), N_RP^min(TV=0.25)={Nmin:.2e}")
        for label, b0_pT, df_MHz in [
            ("Engels 2014 (0.05-5 MHz, 1 pT/rtHz)", 1.0, 4.95),
            ("Leberecht 2022 (75-85 MHz, 2.53 pT)", 2.53, 10.0),
            ("Leberecht 2022 (75-85 MHz, 3 pT cap)", 3.0, 10.0),
            ("Ritz 2004 BB (0.1-10 MHz, 85 nT rms)", 85e3 / np.sqrt(9.9e6), 9.9),
        ]:
            S0 = (b0_pT * 1e-12) ** 2
            df = df_MHz * 1e6
            Brms = np.sqrt(S0 * df)
            b_w = 0.5 * (GAMMA_E ** 2) * S0 / kv
            b_p = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0 / kv * np.sqrt(df / kv)
            b_l1 = np.sqrt(1.0 / 16.0 + (np.arcsinh(Om_full / kv) ** 2) / (4.0 * np.pi ** 2)) * 2.0 * np.sqrt(2.0) * (GAMMA_E ** 2) * S0 / kv
            rem4 = 24.0 * (GAMMA_E * Brms / kv) ** 4
            b_all = min(b_p, b_l1) + rem4
            Nmin_all = 4.0 * p_var * (tv_target ** 2) / (b_all ** 2)
            Nmin_w = 4.0 * p_var * (tv_target ** 2) / (b_w ** 2)
            print(f"    {label:36s}: Thm2={b_w:.2e}, Thm3a={b_p:.2e}, Thm3b={b_l1:.2e}, rem4={rem4:.1e}, "
                  f"N_RP^min(band)={Nmin_all:.2e} (white={Nmin_w:.2e})")

    # Realistic ErCry4a core N_RP^min at tau = 1 us
    _, lar_d0, eng_d0 = realistic_results[("FAD(N5,N10)-TrpH(N1) (D=0)", 1e6)]
    _, lar_dm, eng_dm = realistic_results[("FAD(N5,N10)-TrpH(N1) (D=-0.4)", 1e6)]
    print(f"  Realistic [FAD(N5,N10)-TrpH(N1)] N_RP^min (tau=1 us, TV=0.25):")
    print(f"    D=0:      Ritz 15 nT -> {4*p_var*tv_target**2/lar_d0**2:.2e}; Engels -> {4*p_var*tv_target**2/eng_d0**2:.2e}")
    print(f"    D=-0.4mT: Ritz 15 nT -> {4*p_var*tv_target**2/lar_dm**2:.2e}; Engels -> {4*p_var*tv_target**2/eng_dm**2:.2e}")

    # Minimum lifetimes tau_min to achieve |dPhi| = 1e-3 (0.1%) even at the universal M=2 ceiling
    target_dphi = 1e-3
    tau_15 = np.sqrt(target_dphi) / (GAMMA_E * 15e-9)
    tau_eng_w = 2.0 * target_dphi / ((GAMMA_E ** 2) * 1e-24)
    tau_eng_p = (np.sqrt(2.0) * target_dphi / ((GAMMA_E ** 2) * 1e-24 * np.sqrt(4.95e6))) ** (2.0 / 3.0)
    tau_leb_w = 2.0 * target_dphi / ((GAMMA_E ** 2) * 9e-24)
    tau_leb_p = (np.sqrt(2.0) * target_dphi / ((GAMMA_E ** 2) * 9e-24 * np.sqrt(10e6))) ** (2.0 / 3.0)
    assert tau_15 > 10e-6 and tau_eng_p > 0.5e-3 and tau_leb_p > 0.1e-3
    print(f"  Minimum lifetimes tau_min for |dPhi|=1e-3 (M=2 Hamiltonian-independent ceilings):")
    print(f"    Ritz 2009 (15 nT):        >= {tau_15*1e6:.2f} us (Thm 1)")
    print(f"    Engels 2014 (1 pT/rtHz):  >= {tau_eng_w*1e3:.2f} ms (Thm 2 white) | {tau_eng_p*1e3:.2f} ms (Thm 3a Parseval)")
    print(f"    Leberecht 2022 (3 pT cap): >= {tau_leb_w*1e3:.2f} ms (Thm 2 white) | {tau_leb_p*1e3:.2f} ms (Thm 3a Parseval)")
    tau_leb253_w = 2.0 * target_dphi / ((GAMMA_E ** 2) * (2.53e-12 ** 2))
    tau_leb253_p = (np.sqrt(2.0) * target_dphi / ((GAMMA_E ** 2) * (2.53e-12 ** 2) * np.sqrt(10e6))) ** (2.0 / 3.0)
    print(f"    Leberecht 2022 (2.53 pT):  >= {tau_leb253_w*1e3:.2f} ms (Thm 2 white) | {tau_leb253_p*1e3:.2f} ms (Thm 3a Parseval)")

    # Magnetite-radical-pair hybrid (Hore 2026 PNAS) RF macrospin, viscous & demagnetization analysis
    Ms = 4.8e5          # A/m (Fe3O4)
    K1 = 1.35e4         # J/m^3 (|K1| cubic anisotropy, K1 < 0 => <111> easy axes)
    eta = 0.7e-3        # Pa*s (pure water at 310 K lower bound)
    T = 310.0           # K
    B_loc = 5e-3        # 5 mT (Hore 2026 PNAS)
    B_pole = (2.0 / 3.0) * MU0 * Ms
    r3_over_R3 = B_loc / B_pole
    R_over_r_pole = r3_over_R3 ** (-1.0 / 3.0)
    R_over_r_eq = (2.0 * r3_over_R3) ** (-1.0 / 3.0)
    # Cubic <111> anisotropy field B_A = 4|K1|/(3 Ms); for a saturated single-domain sphere,
    # M x (-M/3) = 0 so demagnetization gives zero net restoring torque on coherent macrospin tilt.
    B_A = (4.0 / 3.0) * K1 / Ms
    f_FMR = GAMMA_E_HZ_PER_T * B_A
    chi_ext_sd_sph = MU0 * Ms / B_A
    amp_sd_sph_max = 1.0 + 2.0 * B_loc / B_A            # worst-case equator at B_loc = 5 mT
    amp_sd_sph_pole = 1.0 + 0.5 * B_loc / B_A           # pole upper envelope (actual pole opposes B1)
    amp_sd_sph_100MHz = 1.0 + (2.0 * B_loc / B_A) / (1.0 - (100e6 / f_FMR) ** 2)
    amp_soft_sph = 1.0 + 2.0 * r3_over_R3               # unpinned soft linear sphere chi->inf at pole
    dB_mech_1p3 = (Ms * B_loc) / (3.0 * eta * 2.0 * np.pi * 1.315e6)
    dB_mech_75 = (Ms * B_loc) / (3.0 * eta * 2.0 * np.pi * 75e6)
    f_lar_hyb = GAMMA_E_HZ_PER_T * B_loc
    assert amp_sd_sph_100MHz < 1.30 and amp_soft_sph < 1.03 and dB_mech_1p3 < 0.15 and f_lar_hyb > 140e6
    print(f"  Magnetite-hybrid (Hore 2026 PNAS, B_loc=5 mT): B_pole={B_pole*1e3:.1f} mT => R/r={R_over_r_pole:.2f} (pole) / {R_over_r_eq:.2f} (eq)")
    print(f"    Cubic <111> SD sphere: B_A={B_A*1e3:.2f} mT, f_FMR={f_FMR/1e9:.2f} GHz, chi_ext,SD={chi_ext_sd_sph:.2f} => "
          f"RF amp <= {amp_sd_sph_max:.4f}x (pole <= {amp_sd_sph_pole:.4f}x, 100 MHz <= {amp_sd_sph_100MHz:.4f}x)")
    print(f"    Soft linear sphere (chi->inf): RF amp <= {amp_soft_sph:.4f}x (surface <= 3x); shifted Larmor={f_lar_hyb/1e6:.2f} MHz")
    print(f"    Forced viscous mechanical tilt (untethered, water): |dB_RF|/B1 <= {dB_mech_1p3:.4f} (1.315 MHz), {dB_mech_75:.4f} (75 MHz)")
    # Prolate spheroid single-domain sensitivity (aspect ratio kappa = a/b = 2, 5)
    # Shape anisotropy B_shape = (N_perp - N_par)*mu0*Ms adds to B_A, raising f_FMR and reducing RF tilt.
    vol_fac = B_loc / (MU0 * Ms)  # V / (2*pi*R^3) at pole field B_loc = 5 mT
    for kappa in [2.0, 5.0]:
        ecc = np.sqrt(1.0 - 1.0 / (kappa ** 2))
        N_par = ((1.0 - ecc ** 2) / (2.0 * ecc ** 3)) * (np.log((1.0 + ecc) / (1.0 - ecc)) - 2.0 * ecc)
        N_perp = 0.5 * (1.0 - N_par)
        B_shape = (N_perp - N_par) * MU0 * Ms
        B_eff = B_A + B_shape
        f_fmr_p = GAMMA_E_HZ_PER_T * B_eff
        chi_ext_sd_perp = MU0 * Ms / B_eff
        amp_sd_prolate_max = 1.0 + 2.0 * B_loc / B_eff
        amp_sd_prolate_pole = 1.0 + 0.5 * B_loc / B_eff
        amp_soft_prolate = 1.0 + (1.0 / N_par) * vol_fac  # hypothetical unpinned soft grain chi->inf
        assert amp_sd_prolate_max < amp_sd_sph_max and amp_soft_prolate < 1.2
        print(f"    Prolate kappa={kappa:.0f}: N_par={N_par:.4f}, N_perp={N_perp:.4f}, B_eff={B_eff*1e3:.1f} mT, f_FMR={f_fmr_p/1e9:.2f} GHz, "
              f"SD RF amp <= {amp_sd_prolate_max:.4f}x (pole <= {amp_sd_prolate_pole:.4f}x; soft chi->inf <= {amp_soft_prolate:.4f}x)")
    for r_nm in [20.0, 30.0, 40.0]:
        V = (4.0 / 3.0) * np.pi * (r_nm * 1e-9) ** 3
        tau_B = 3.0 * eta * V / (KB * T)
        f_B = 1.0 / (2.0 * np.pi * tau_B)
        assert f_B < 10e3
        print(f"    r={r_nm:2.0f} nm: m={Ms*V*1e15:.3f} fA*m^2, tau_B={tau_B*1e6:.1f} us, f_B={f_B/1e3:.2f} kHz")

    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 80)


if __name__ == "__main__":
    main()
