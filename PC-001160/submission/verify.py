#!/usr/bin/env python3
"""
Verification script for PC-001160 (Revision Round 2):
"Can cryptochrome spin dynamics explain weak radiofrequency disruption of the avian compass?"

Reproduces every quantitative number, theorem verification, full 27-nucleus DFT
spectral-span calculation, band-limited vs. white-noise counterexample, behaviorally
derived Total Variation / photon-budget analysis across both lossless experiment-matched
laboratory illumination (2.1-2.5 mW/m^2, 1 s / 1 min / 1 h) and first-principles
Beer-Lambert retinal CRY4a absorption & photocycle budgets, relaxation-constrained
Corollaries 1b/3a, realistic dipolar cryptochrome models, and magnetite-hybrid limits
in SOLUTION.md and CHANGES.md using only the Python standard library, NumPy, and SciPy
(zero network calls).
"""
import time
import numpy as np
from scipy.linalg import eigh, norm
from scipy.sparse import csc_matrix, csr_matrix, eye as speye, kron as spkron, bmat
from scipy.sparse.linalg import spsolve, eigsh
from scipy.integrate import quad
from scipy.special import i0, i1

# ---------------------------------------------------------------------------
# Fundamental constants (CODATA 2018/2022)
# ---------------------------------------------------------------------------
GAMMA_E = 1.76085963023e11                 # rad s^-1 T^-1 (g_e * mu_B / hbar)
GAMMA_E_HZ_PER_T = GAMMA_E / (2.0 * np.pi) # 28.024951424e9 Hz T^-1
GAMMA_E_MHZ_PER_UT = GAMMA_E_HZ_PER_T * 1e-12
MU0 = 4.0 * np.pi * 1e-7                   # N A^-2
HBAR = 1.054571817e-34                     # J s
H_PLANCK = 6.62607015e-34                  # J s
C_LIGHT = 2.99792458e8                     # m s^-1
N_AVOGADRO = 6.02214076e23                 # mol^-1
KB = 1.380649e-23                          # J K^-1

# ---------------------------------------------------------------------------
# Reduced-model published hyperfine principal values (mT) from
# Hiscock et al. (2016) PNAS 10.1073/pnas.1600341113 and
# Lee et al. (2014) J. R. Soc. Interface 10.1098/rsif.2013.1063
# ---------------------------------------------------------------------------
A_FAD_N5 = (-0.087, -0.100, 1.757)    # I = 1 (FAD*- N5)
A_FAD_N10 = (-0.014, -0.024, 0.605)   # I = 1 (FAD*- N10)
A_FAD_H6 = (-0.400, -0.400, -0.400)   # I = 1/2 (representative ~0.4 mT proton for Z-scaling test)
A_TRP_N1 = (0.0, 0.0, 1.0812)         # I = 1 (TrpH*+ N1 axial, Hiscock et al. 2016)
D_DIPOLAR_MT = -0.4                   # mT (~1.9 nm separation; also Hore 2026 arXiv:2611.21293 Fig. 4)

# ---------------------------------------------------------------------------
# Complete 27-nucleus DFT hyperfine tensors (MHz) and pigeon ClCry4a X-ray
# crystal orientation & dipolar tensors from Leberecht et al. (2023) PNAS
# 10.1073/pnas.2301153120 (public repository quantbiolab/actionspectrumhistograms)
# ---------------------------------------------------------------------------
R_FAD_G = np.array([
    [0.8603464852717276, -0.5097096480159905, 0.0],
    [0.5097096480159905,  0.8603464852717276, 0.0],
    [0.0,                 0.0,                1.0],
])
R_TRP_G = np.array([
    [-0.6285147275607671,  0.7655969456514179,  0.13722446592512128],
    [ 0.7349868475114238,  0.6423291560285440, -0.21727307541634640],
    [-0.2544868782951958, -0.035701150189851295, -0.9664170200543283],
])
R_CLCRY_FC = np.array([
    [-0.16589802507880655,  0.9440869552950132, -0.2849169459978530],
    [ 0.08311958567422897, -0.2745056082497105, -0.9579863284602765],
    [-0.98263369561210150, -0.18261021844696496, -0.032932178282882314],
])
R_CLCRY_WC = np.array([
    [ 0.73322853936310110,  0.012948875903588501,  0.67985898219872550],
    [ 0.008596141712293476, 0.99956225695228140,  -0.028309023722545124],
    [-0.67992794869097400,  0.026601148270232990,  0.73279626329532380],
])
R_CLCRY_WD = np.array([
    [ 0.7133272281445452,  0.6493298385470600, -0.2636949494398193],
    [-0.6979171990445918,  0.6924352441633543, -0.18287978542798936],
    [ 0.06384237515452737, 0.3144903709382608,  0.9471113755634781],
])
DIP_VEC_WC_ANG = np.array([-9.561276096275549, -13.691239246983221, 5.540701853737576])
DIP_VEC_WD_ANG = np.array([-9.134908673801750, -18.701824557441580, 4.290105664647810])

# (spin_I, a_iso_MHz, anis_MHz, axes_3x3) in Gaussian frame
DFT_FAD_ANISO = {
    "FN5":  (1.0,  14.66545, [-17.472, -17.099, 34.571], [[0.9518, -0.3068, 0.0], [0.3068, 0.9518, 0.0], [0.0, 0.0, 1.0]]),
    "FN10": (1.0,   5.28776, [-5.965,  -5.691,  11.656], [[0.6845,  0.7291, 0.0], [0.7291, -0.6845, 0.0], [0.0, 0.0, 1.0]]),
    "FH6":  (0.5, -10.85125, [-4.014,  -1.300,   5.314], [[0.4220,  0.9066, 0.0], [0.0, 0.0, 1.0], [0.9066, -0.4220, 0.0]]),
    "FH9":  (0.5,   1.58379, [-1.723,  -0.045,   1.768], [[0.0, 0.0, 1.0], [0.9961, -0.0882, 0.0], [0.0882, 0.9961, 0.0]]),
    "FN3":  (1.0,  -1.07389, [-0.135,  -0.013,   0.149], [[0.8526, -0.5226, 0.0], [0.0, 0.0, 1.0], [0.5226, 0.8526, 0.0]]),
    "FH3":  (0.5,  -0.52839, [-1.280,  -0.317,   1.596], [[0.0, 0.0, 1.0], [0.8790, -0.4769, 0.0], [0.4769, 0.8790, 0.0]]),
    "FN1":  (1.0,  -0.09682, [-0.667,  -0.495,   1.162], [[-0.4670, 0.8843, 0.0], [0.8843, 0.4670, 0.0], [0.0, 0.0, 1.0]]),
}
# Isotropic methyl/CH2 groups on FAD*- (3x H8, 2x H1'/H1'', 3x H7 = 8 nuclei -> total 15 FAD*- nuclei)
DFT_FAD_ISO_GROUPS = {
    "FH8_3": (3, 12.32934),   # FH81, FH82, FH83 (methyl-averaged isotropic)
    "FH1_2": (2, 11.40703),   # FH1', FH1'' (isotropic)
    "FH7_3": (3, -3.96765),   # FH71, FH72, FH73 (methyl-averaged isotropic)
}
# Full 12 nuclei on TrpH*+ (WHNm is the average of WHNa and WHNb per Leberecht et al. 2023)
DFT_TRP_NUCLEI = {
    "WNE1": (1.0,   9.01091, [-10.793, -10.496, 21.288], [[0.3221, 0.9353, -0.1463], [0.9173, -0.3466, -0.1963], [0.2343, 0.0710, 0.9696]]),
    "WHE1": (0.5, -16.76857, [-13.571,  -3.001, 16.573], [[0.7540, 0.6139, -0.2336], [0.2344,  0.0808,  0.9688], [-0.6136, 0.7853, 0.0830]]),
    "WHB1": (0.5,  44.96815, [ -2.986,  -1.277,  4.262], [[0.2968, -0.3935, 0.8701], [0.8180,  0.5749, -0.0190], [-0.4927, 0.7174, 0.4925]]),
    "WHE3": (0.5, -13.67631, [ -7.064,  -1.346,  8.410], [[0.5359,  0.8279, -0.1653], [0.2657, 0.0205,  0.9638], [0.8014, -0.5604, -0.2090]]),
    "WHZ2": (0.5, -10.19254, [ -5.452,  -1.665,  7.117], [[0.5779,  0.7959, -0.1803], [0.2498, 0.0378,  0.9676], [0.7769, -0.6042, -0.1769]]),
    "WHD1": (0.5,  -7.79138, [ -5.426,  -2.575,  8.001], [[0.9190, -0.3028, -0.2525], [0.2782, 0.0442,  0.9595], [0.2793,  0.9520, -0.1249]]),
    "WHH2": (0.5,  -5.83710, [ -4.161,  -1.385,  5.546], [[-0.6290, 0.7659,  0.1335], [0.2463, 0.0335,  0.9686], [0.7373,  0.6421, -0.2097]]),
    "WN":   (1.0,   4.10515, [ -0.627,  -0.581,  1.208], [[-0.4082, 0.6826,  0.6062], [0.6009, 0.7008, -0.3844], [0.6872, -0.2073,  0.6962]]),
    "WHA":  (0.5,  -2.60835, [ -3.060,   1.105,  1.955], [[-0.0934, 0.5118,  0.8540], [0.9368, 0.3356, -0.0987], [-0.3371, 0.7908, -0.5108]]),
    "WHB2": (0.5,   1.28070, [ -2.124,  -1.270,  3.393], [[0.3333,  0.0783,  0.9396], [-0.2430, 0.9700, 0.0053], [0.9110,  0.2301, -0.3423]]),
    "WHZ3": (0.5,  -1.12131, [ -1.771,  -1.727,  3.498], [[-0.5520, 0.4129,  0.7245], [0.6965, -0.2494, 0.6728], [0.4585,  0.8759, -0.1499]]),
}
DFT_TRP_HNA = (0.5, -0.29119, [-2.197, -0.709, 2.906], [[0.2189, 0.9709, -0.0971], [-0.6701, 0.2219, 0.7083], [0.7093, -0.0899, 0.6992]])
DFT_TRP_HNB = (0.5,  0.65336, [-1.733, -0.392, 2.125], [[-0.4432, 0.1417, 0.8852], [-0.2267, 0.9376, -0.2636], [0.8673, 0.3175, 0.3834]])


def _dft_tensor_gauss_MHz(iso, anis, axes):
    ax = np.array(axes, dtype=float)
    return ax.T @ np.diag(iso + np.array(anis, dtype=float)) @ ax


def fad_dft_tensor_MHz(name):
    _, iso, anis, axes = DFT_FAD_ANISO[name]
    T_g = _dft_tensor_gauss_MHz(iso, anis, axes)
    return R_FAD_G @ T_g @ R_FAD_G.T


def trp_dft_tensor_MHz(name, R_wc=R_CLCRY_WC):
    if name == "WHNm":
        T_a = R_TRP_G @ _dft_tensor_gauss_MHz(*DFT_TRP_HNA[1:]) @ R_TRP_G.T
        T_b = R_TRP_G @ _dft_tensor_gauss_MHz(*DFT_TRP_HNB[1:]) @ R_TRP_G.T
        T_wpa = 0.5 * (T_a + T_b)
    else:
        _, iso, anis, axes = DFT_TRP_NUCLEI[name]
        T_wpa = R_TRP_G @ _dft_tensor_gauss_MHz(iso, anis, axes) @ R_TRP_G.T
    T_c = np.linalg.inv(R_wc) @ T_wpa @ R_wc
    return R_CLCRY_FC @ T_c @ np.linalg.inv(R_CLCRY_FC)


def dipolar_tensor_rad_s(dip_vec_ang):
    r = dip_vec_ang * 1e-10
    rlen = np.linalg.norm(r)
    pref = (MU0 / (4.0 * np.pi)) * HBAR * (GAMMA_E ** 2)
    return pref * ((rlen ** 2) * np.eye(3) - 3.0 * np.outer(r, r)) / (rlen ** 5)


def spin_ops(S: float):
    """Return dense (Sx, Sy, Sz, I) matrices for spin quantum number S."""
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


def spin_ops_sparse(S: float):
    sx, sy, sz, _ = spin_ops(S)
    return [csr_matrix(sx), csr_matrix(sy), csr_matrix(sz)]


def kron_list(ops):
    res = ops[0]
    for op in ops[1:]:
        res = np.kron(res, op)
    return res


def build_system(nuclei_specs, B0_T=50e-6, theta=np.pi / 4, phi_B=0.0,
                 D_mT=0.0, D_tensor_rad=None, J_mT=0.0, M_electrons=2,
                 A_units="mT"):
    """
    Build M-electron spin Hamiltonian H0 (rad s^-1) and projection operators.
    nuclei_specs: list of (electron_index, spin_I, A_principal_or_3x3)
    A_units: 'mT' or 'MHz' or 'rad_s'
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

    scale = GAMMA_E * 1e-3 if A_units == "mT" else (2.0 * np.pi * 1e6 if A_units == "MHz" else 1.0)
    for idx, (e_idx, spin_I, A_spec) in enumerate(nuclei_specs):
        Ix, Iy, Iz, _ = spin_ops(spin_I)
        I_ops = [embed(op, M_electrons + idx) for op in (Ix, Iy, Iz)]
        A = np.diag(A_spec) if np.ndim(A_spec) == 1 else np.array(A_spec, dtype=float)
        A_rad = scale * A
        for a in range(3):
            for b in range(3):
                if A_rad[a, b] != 0.0:
                    H0 += A_rad[a, b] * (S_elec[e_idx][a] @ I_ops[b])

    if D_tensor_rad is not None:
        for a in range(3):
            for b in range(3):
                if D_tensor_rad[a, b] != 0.0:
                    H0 += D_tensor_rad[a, b] * (S_elec[0][a] @ S_elec[1][b])
    elif D_mT != 0.0:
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
    """Non-perturbative phase-averaged Floquet yield for d(rho)/dt = (L0 + B1 cos(omega t + phi) G) rho."""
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


def exact_eigenbasis_kernel(H0, Pc, PS_init, A_rf, k):
    """For K = k I and D = 0, return eigenbasis response tensors (W, C_ab, Phi0, normX, normY, evals)."""
    evals, U = eigh(H0)
    Pc_e = U.conj().T @ Pc @ U
    rho0_e = (U.conj().T @ PS_init @ U) / np.trace(PS_init)
    A_e = U.conj().T @ A_rf @ U
    W = evals[:, None] - evals[None, :]
    bar_rho0_e = rho0_e / (k + 1j * W)
    Ec_e = (k * Pc_e) / (k - 1j * W)
    Phi0 = float(np.real(np.sum(Ec_e.conj() * rho0_e)))
    X_e = 1j * GAMMA_E * (A_e @ Ec_e - Ec_e @ A_e)
    Y_e = -1j * GAMMA_E * (A_e @ bar_rho0_e - bar_rho0_e @ A_e)
    C_ab = X_e.T * Y_e
    return W, C_ab, Phi0, float(norm(X_e, 'fro')), float(norm(Y_e, 'fro')), evals


def band_integral_R(W, C_ab, k, f1_Hz, f2_Hz):
    """Analytical integral int_{f1}^{f2} R_c(2*pi*f) df."""
    w1, w2 = 2.0 * np.pi * f1_Hz, 2.0 * np.pi * f2_Hz
    I1 = 1j * (np.log(k + 1j * (W - w2)) - np.log(k + 1j * (W - w1)))
    I2 = -1j * (np.log(k + 1j * (W + w2)) - np.log(k + 1j * (W + w1)))
    return 0.5 * float(np.real(np.sum(C_ab * (I1 + I2)))) / (2.0 * np.pi)


def point_R(W, C_ab, k, f_Hz):
    """Monochromatic action spectrum R_c(2*pi*f)."""
    w = 2.0 * np.pi * f_Hz
    return 0.5 * float(np.real(np.sum(C_ab * (1.0 / (k + 1j * (W - w)) + 1.0 / (k + 1j * (W + w))))))


def build_single_radical_sparse_MHz(tensors_MHz, spins):
    """Build sparse single-radical hyperfine Hamiltonian H_hfc (MHz) and electron spin ops S_full."""
    S_e = spin_ops_sparse(0.5)
    dims = [2] + [int(round(2 * I + 1)) for I in spins]
    Z = int(np.prod(dims[1:]))
    H_hfc = csr_matrix((2 * Z, 2 * Z), dtype=complex)
    for k, (A, I) in enumerate(zip(tensors_MHz, spins)):
        I_ops = spin_ops_sparse(I)
        dL = int(np.prod(dims[1:k + 1])) if k > 0 else 1
        dR = int(np.prod(dims[k + 2:])) if k + 1 < len(spins) else 1
        IL = speye(dL, format='csr', dtype=complex)
        IR = speye(dR, format='csr', dtype=complex)
        for a in range(3):
            Ma = sum(A[a, b] * I_ops[b] for b in range(3) if abs(A[a, b]) > 1e-15)
            if isinstance(Ma, int):
                continue
            H_hfc = H_hfc + spkron(S_e[a], spkron(spkron(IL, Ma, format='csr'), IR, format='csr'), format='csr')
    S_full = [spkron(S_e[a], speye(Z, format='csr', dtype=complex), format='csr') for a in range(3)]
    return H_hfc.tocsr(), S_full


def sparse_radical_extremes_MHz(H_hfc, S_full, B0_uT, theta, phi, v0_max=None, v0_min=None, tol=1e-7):
    Bv = B0_uT * np.array([np.sin(theta) * np.cos(phi), np.sin(theta) * np.sin(phi), np.cos(theta)])
    H = H_hfc + GAMMA_E_MHZ_PER_UT * sum(Bv[a] * S_full[a] for a in range(3))
    if v0_max is None or v0_min is None:
        diag = H.diagonal().real
        rng_v = np.random.default_rng(101)
        v0_max = np.zeros(H.shape[0], dtype=complex)
        v0_max[np.argmax(diag)] = 1.0
        v0_max += 1e-3 * rng_v.normal(size=H.shape[0])
        v0_min = np.zeros(H.shape[0], dtype=complex)
        v0_min[np.argmin(diag)] = 1.0
        v0_min += 1e-3 * rng_v.normal(size=H.shape[0])
    emax, umax = eigsh(H, k=1, which='LA', v0=v0_max, tol=tol)
    emin, umin = eigsh(H, k=1, which='SA', v0=v0_min, tol=tol)
    return float(emax[0] - emin[0]), float(emax[0]), float(emin[0]), umax[:, 0], umin[:, 0]


def tv_von_mises_uniform(r_target):
    """Total variation distance TV(vM(kappa), Uniform) for mean vector length r_target = I1(k)/I0(k)."""
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if i1(mid) / i0(mid) < r_target:
            lo = mid
        else:
            hi = mid
    kap = 0.5 * (lo + hi)
    ts = np.linspace(-np.pi, np.pi, 10001)
    pdf = np.exp(kap * np.cos(ts)) / (2.0 * np.pi * i0(kap))
    return kap, float(0.5 * np.trapezoid(np.abs(pdf - 1.0 / (2.0 * np.pi)), ts))


def all_orders_band_bound(tau, b0_pT, df_MHz):
    """All-orders Hamiltonian-independent band-limited M=2 ceiling: min(Thm 1b, Thm 3a + Eq. 7 rem4)."""
    S0 = (b0_pT * 1e-12) ** 2
    df = df_MHz * 1e6
    Brms = np.sqrt(S0 * df)
    b1b = 2.0 * (GAMMA_E * Brms * tau) ** 2
    b3a = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0 * (tau ** 1.5) * np.sqrt(df)
    rem4 = 24.0 * (GAMMA_E * Brms * tau) ** 4
    return min(b1b, b3a + rem4), b3a, rem4, b1b


def solve_tau_min_all_orders_band(dphi_req, b0_pT, df_MHz):
    lo, hi = 1e-9, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if all_orders_band_bound(mid, b0_pT, df_MHz)[0] < dphi_req:
            lo = mid
        else:
            hi = mid
    return hi


def cor3a_all_orders_band_bound(k, gamma_dep, b0_pT, df_MHz):
    """All-orders relaxation-constrained M=2 band-limited bound (Corollaries 1b & 3a + Eq. 8 quartic rem)."""
    S0 = (b0_pT * 1e-12) ** 2
    df = df_MHz * 1e6
    Brms = np.sqrt(S0 * df)
    k_eff = k + gamma_dep
    b1b = 3.0 * k * ((GAMMA_E * Brms) ** 2) / (k_eff ** 3)
    b3a = (1.5 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0 * k / (k_eff ** 2.5) * np.sqrt(df)
    rem4 = 36.0 * k * ((GAMMA_E * Brms) ** 4) / (k_eff ** 5)
    return min(b1b, b3a + rem4), b3a, rem4, b1b


def planck_spectral_radiance_lam(lam_m, T_K):
    """Blackbody spectral radiance B_lambda(T) in W m^-3 sr^-1."""
    return (2.0 * H_PLANCK * (C_LIGHT ** 2) / (lam_m ** 5)) / (
        np.exp(H_PLANCK * C_LIGHT / (lam_m * KB * T_K)) - 1.0
    )


def incandescent_blue_photon_rate_per_eye(E_vis_mWm2, T_K=2500.0, pupil_diam_m=4.0e-3,
                                          T_om=0.85, mono_450=False):
    """
    Whole-retina 350-500 nm photon rate (photons/s, one eye) under diffuse irradiance E_vis_mWm2.
    For incandescent light, E_vis_mWm2 is conservatively normalized to visible 400-700 nm power
    (if a radiometer included NIR >700 nm, blue flux would be even lower).
    """
    S_pupil = np.pi * ((0.5 * pupil_diam_m) ** 2)
    if mono_450:
        E_ph = H_PLANCK * C_LIGHT / 450e-9
        return (E_vis_mWm2 * 1e-3 / E_ph) * S_pupil * T_om, 1.0
    lams_vis = np.linspace(400e-9, 700e-9, 3001)
    lams_blue = np.linspace(350e-9, 500e-9, 1501)
    B_vis = planck_spectral_radiance_lam(lams_vis, T_K)
    B_blue = planck_spectral_radiance_lam(lams_blue, T_K)
    P_vis = float(np.trapezoid(B_vis, lams_vis))
    P_blue = float(np.trapezoid(B_blue, lams_blue))
    N_blue_ph = float(np.trapezoid(B_blue / (H_PLANCK * C_LIGHT / lams_blue), lams_blue))
    F_ret_blue = (E_vis_mWm2 * 1e-3) * (N_blue_ph / P_vis) * S_pupil * T_om
    return F_ret_blue, P_blue / P_vis


def main():
    t0 = time.time()
    print("=" * 84)
    print("PC-001160 VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 84)
    print(f"gamma_e / (2*pi) = {GAMMA_E_HZ_PER_T/1e9:.6f} GHz/T ({GAMMA_E_HZ_PER_T/1e9:.6f} MHz/mT = {GAMMA_E_HZ_PER_T/1e9:.6f} Hz/nT)")
    f_larmor_50 = GAMMA_E_HZ_PER_T * 50e-6
    w_larmor_50 = 2.0 * np.pi * f_larmor_50
    print(f"Larmor frequency at B0 = 50.0 uT: {f_larmor_50/1e6:.5f} MHz")

    # =========================================================================
    # SECTION 1: Lemma 1 Commutator Sharpness & Singlet-Yield Floor
    # =========================================================================
    print("\n[1] Lemma 1: Commutator-Norm Sharpness & Hamiltonian-Independent Singlet Floor")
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
        psi_ext = np.zeros(d, dtype=complex)
        psi_ext[0] = 1.0 / np.sqrt(2.0)
        psi_ext[-1] = 1.0 / np.sqrt(2.0)
        E_ext = np.outer(psi_ext, psi_ext.conj())
        ext_c1 = float(norm(E_ext @ A_op - A_op @ E_ext, 2))
        ext_c2 = float(norm(A_op @ (A_op @ E_ext - E_ext @ A_op) - (A_op @ E_ext - E_ext @ A_op) @ A_op, 2))
        assert max_c1 <= M / 2.0 + 1e-12
        assert max_c2 <= M ** 2 / 2.0 + 1e-12
        assert abs(ext_c1 - M / 2.0) < 1e-12
        assert abs(ext_c2 - M ** 2 / 2.0) < 1e-12
        print(f"  M={M}: random max ||[E,A]||_inf={max_c1:.4f}, extremal={ext_c1:.4f} (bound {M/2:.4f}); "
              f"random max ||[A,[A,E]]||_inf={max_c2:.4f}, extremal={ext_c2:.4f} (bound {M**2/2:.4f})")

    # Verify Hamiltonian-independent singlet-yield lower bound Phi_S^(0) >= 1/4 for singlet-born M=2 (K=kI, D=0)
    S1_2 = [np.kron(op, I2) for op in (sx, sy, sz)]
    S2_2 = [np.kron(I2, op) for op in (sx, sy, sz)]
    PS_4 = 0.25 * np.eye(4, dtype=complex) - sum(S1_2[a] @ S2_2[a] for a in range(3))
    min_phiS = 1.0
    for _ in range(500):
        Mr = rng.normal(size=(8, 8)) + 1j * rng.normal(size=(8, 8))
        Hr = 1e8 * 0.5 * (Mr + Mr.conj().T)
        PS_8 = np.kron(PS_4, I2)
        ev, U = eigh(Hr)
        PSe = U.conj().T @ PS_8 @ U
        W = ev[:, None] - ev[None, :]
        phi_s = float(np.real(np.sum(np.abs(PSe) ** 2 * (1e12 / (1e12 + W ** 2)))) / 2.0)
        min_phiS = min(min_phiS, phi_s)
    assert min_phiS >= 0.25 - 1e-12
    print(f"  Singlet-born M=2 floor check (500 random H0, Z=2): min Phi_S^(0) = {min_phiS:.6f} >= 0.250000")

    # =========================================================================
    # SECTION 2: Theorem 1 (Floquet, Quartic Remainder, Asymmetric, Jones-Hore, Relaxation, Sharpness)
    # =========================================================================
    print("\n[2] Theorem 1 & Corollaries 1b/3a: Floquet, Kinetics, Relaxation, & Extremal Sharpness")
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
        assert abs(dPhi_fl) <= thm1_bnd and rem_actual <= rem_bound
        print(f"  Floquet B1={B1_nT:5.1f} nT: Floquet={dPhi_fl:+.6e}, 2nd-ord={dPhi_2:+.6e}, "
              f"|rem|={rem_actual:.2e} <= rem4_bnd={rem_bound:.2e}, Thm1_bnd={thm1_bnd:.3e} ({thm1_bnd/abs(dPhi_fl):.1f}x)")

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

    # Jones-Hore (2010) non-Haberkorn kinetics & unequal g-factors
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

    # Global depolarization (Corollaries 1b & 3a) vs local random-field relaxation at k=1e5 s^-1 (tau=10 us)
    print("  Relaxation suppression at k=1e5 s^-1 (tau=10 us) [15 nT mono & 0.05-5 MHz 1 pT/rtHz band]:")
    k_rel_base = 1e5
    vKS_r = (k_rel_base * PS1).flatten('F')
    S0_eng = 1e-24
    f_band_grid = np.linspace(50e3, 5e6, 200)
    for g_r in [0.0, 1e5, 1e6, 1e7]:
        L_dep = build_liouvillian_sparse(H1, k_rel_base * np.eye(d1), gamma_dep=g_r)
        vES_d = spsolve(-L_dep.conj().T, vKS_r)
        vbr_d = spsolve(-L_dep, vr0_1)
        R_d = float(np.real(np.vdot(
            G1_sp.conj().T @ vES_d,
            spsolve(-L_dep - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_d)
        )))
        dPhi_dep_15 = abs(0.5 * (15e-9) ** 2 * R_d)
        # Band-limited Engels response under depolarization (quadrature over 0.05-5 MHz)
        if g_r in [1e6, 1e7]:
            R_d_band = [float(np.real(np.vdot(
                G1_sp.conj().T @ vES_d,
                spsolve(-L_dep - 1j * 2.0 * np.pi * ff * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_d)
            ))) for ff in f_band_grid]
            dPhi_dep_eng = abs(S0_eng * float(np.trapezoid(R_d_band, f_band_grid)))
        else:
            dPhi_dep_eng = None

        L_loc = build_liouvillian_sparse(H1, k_rel_base * np.eye(d1), S1e, [g_r, g_r])
        vES_l = spsolve(-L_loc.conj().T, vKS_r)
        vbr_l = spsolve(-L_loc, vr0_1)
        R_l = float(np.real(np.vdot(
            G1_sp.conj().T @ vES_l,
            spsolve(-L_loc - 1j * w_larmor_50 * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_l)
        )))
        dPhi_loc_15 = abs(0.5 * (15e-9) ** 2 * R_l)
        if g_r in [1e6, 1e7]:
            R_l_band = [float(np.real(np.vdot(
                G1_sp.conj().T @ vES_l,
                spsolve(-L_loc - 1j * 2.0 * np.pi * ff * speye(d1 * d1, format='csc', dtype=complex), G1_sp @ vbr_l)
            ))) for ff in f_band_grid]
            dPhi_loc_eng = abs(S0_eng * float(np.trapezoid(R_l_band, f_band_grid)))
        else:
            dPhi_loc_eng = None

        k_eff = k_rel_base + g_r
        bnd_15 = min(2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k_rel_base) ** 2,
                     3.0 * k_rel_base * (GAMMA_E * (15e-9 / np.sqrt(2.0))) ** 2 / (k_eff ** 3))
        bnd_3a_dep = min((1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0_eng / k_rel_base * np.sqrt(4.95e6 / k_rel_base),
                         (1.5 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0_eng * k_rel_base / (k_eff ** 2.5) * np.sqrt(4.95e6))
        assert dPhi_dep_15 <= bnd_15 and dPhi_loc_15 <= bnd_15
        if dPhi_dep_eng is not None:
            assert dPhi_loc_eng <= dPhi_dep_eng <= bnd_3a_dep
            extra = f" | Engels band [dep={dPhi_dep_eng:.2e}, loc={dPhi_loc_eng:.2e}, Cor3a={bnd_3a_dep:.2e}]"
        else:
            extra = f" | Engels Cor3a={bnd_3a_dep:.2e}"
        print(f"    gamma={g_r:7.1e}: 15nT [dep={dPhi_dep_15:.2e}, loc={dPhi_loc_15:.2e}, Cor1b={bnd_15:.2e}]{extra}")

    # Scope check for Corollaries 1b/3a: pure singlet-triplet dephasing (without T1 electron depolarization)
    # leaves triplet T0 <-> T+/- transitions undamped and can exceed Corollary 1b (while still obeying Thm 1).
    PT_4 = np.eye(4, dtype=complex) - PS_4
    Stm = [S1_2[a] + S2_2[a] for a in range(3)]
    H_ext_st = (20.0 * k_rel_base) * Stm[2] + (50.0 * k_rel_base) * (S1_2[2] - S2_2[2])
    L_st_only = build_liouvillian_sparse(H_ext_st, k_rel_base * np.eye(4), PS=PS_4, PT=PT_4, jones_hore_rate=2.0 * 1e6)
    Isp4 = speye(4, format='csc', dtype=complex)
    A4_sp = csc_matrix(Stm[0])
    G4_sp = -1j * GAMMA_E * (spkron(Isp4, A4_sp, format='csc') - spkron(A4_sp.T, Isp4, format='csc'))
    vES_st = spsolve(-L_st_only.conj().T, (k_rel_base * PS_4).flatten('F'))
    vbr_st = spsolve(-L_st_only, PS_4.flatten('F'))
    R_st_max = max(
        abs(float(np.real(np.vdot(
            G4_sp.conj().T @ vES_st,
            spsolve(-L_st_only - 1j * w_s * speye(16, format='csc', dtype=complex), G4_sp @ vbr_st)
        )))) for w_s in [20.0 * k_rel_base, 30.0 * k_rel_base, 50.0 * k_rel_base, 70.0 * k_rel_base]
    )
    dPhi_st_15 = 0.5 * (15e-9) ** 2 * R_st_max
    cor1b_1e6 = 3.0 * k_rel_base * (GAMMA_E * (15e-9 / np.sqrt(2.0))) ** 2 / ((k_rel_base + 1e6) ** 3)
    thm1_1e5 = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k_rel_base) ** 2
    assert cor1b_1e6 < dPhi_st_15 < thm1_1e5
    print(f"  Relaxation-model scope check (extremal M=2, k=1e5, pure S-T dephasing gamma_ST=1e6): "
          f"|dPhi(15nT)|={dPhi_st_15:.3e} = {dPhi_st_15/cor1b_1e6:.2f}x Cor1b (still <= Thm1={thm1_1e5:.3e})")

    # Extremal M=2 sharpness check at tau = 1 us and tau = 10 us
    for k_sh in [1e6, 1e5]:
        H_ext = (20.0 * k_sh) * Stm[2] + (50.0 * k_sh) * (S1_2[2] - S2_2[2])
        W_ex, C_ex, _, _, _, _ = exact_eigenbasis_kernel(H_ext, PS_4, PS_4, Stm[0], k_sh)
        w_res = np.unique(np.round(np.abs(W_ex[np.abs(C_ex) > 1e-10 * np.max(np.abs(C_ex))]), 1))
        max_R_ex = max(abs(point_R(W_ex, C_ex, k_sh, w / (2.0 * np.pi))) for w in w_res)
        dPhi_ex_15 = 0.5 * (15e-9) ** 2 * max_R_ex
        dPhi_ex_w = abs(0.25 * S0_eng * float(np.real(np.sum(C_ex))))
        bnd_ex_15 = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k_sh) ** 2
        bnd_ex_w = 0.5 * (GAMMA_E ** 2) * S0_eng / k_sh
        assert dPhi_ex_15 <= bnd_ex_15 and dPhi_ex_w <= bnd_ex_w
        print(f"  Sharpness (extremal M=2, tau={1e6/k_sh:2.0f} us): mono 15nT={dPhi_ex_15:.4e} (Thm1={bnd_ex_15:.4e}, "
              f"ratio={bnd_ex_15/dPhi_ex_15:.2f}x); white 1 pT/rtHz={dPhi_ex_w:.4e} (Thm2={bnd_ex_w:.4e}, ratio={bnd_ex_w/dPhi_ex_w:.2f}x)")

    # =========================================================================
    # SECTION 3: Theorem 2 (Infinite-Bandwidth White Noise ONLY) & Band-Limited Counterexample
    # =========================================================================
    print("\n[3] Theorem 2 (Ideal White Noise Benchmark) & Counterexample Proving Failure on Band-Limited Noise")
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
                c_a, s_a = np.cos(alphas), np.sin(alphas)
                phi[idx_neg] *= (c_a + 1j * s_a)
                phi[idx_pos] *= (c_a - 1j * s_a)
                phi = M_step @ phi
            y_batch += y_m / Z_mc
        yields_mc[b0:b0 + nb] = y_batch

    dPhi_mc = float(np.mean(yields_mc)) - Phi0_grid
    se_mc = float(np.std(yields_mc, ddof=1) / np.sqrt(N_traj))
    z_mc = abs(dPhi_mc - dPhi_ito) / se_mc
    assert z_mc < 3.0 and abs(dPhi_mc - dPhi_ito) / abs(dPhi_ito) < 0.05
    print(f"  White-noise Stratonovich MC check: S0={S0_mc:.6e} T^2/Hz (FFT ratio={S1_emp/S0_mc:.4f})")
    print(f"    Ito-Lindblad dPhi = {dPhi_ito:+.6e}; MC ({N_traj} traj) = {dPhi_mc:+.6e} +/- {se_mc:.2e} (z={z_mc:.2f})")

    # Explicit M=2 counterexample proving Theorem 2 is NOT a ceiling for band-limited noise!
    # A_b has exact spectrum {-1, 0, 0, +1} (unitarily equivalent to S_tot,z).
    thm2_fac = 0.5 * (GAMMA_E ** 2) / k
    A_b = np.zeros((4, 4), dtype=complex)
    A_b[0, 2] = A_b[2, 0] = 1.0
    assert np.allclose(np.sort(np.linalg.eigvalsh(A_b)), [-1.0, 0.0, 0.0, 1.0])
    psi0_ce = np.array([1.0, 1.0, 0.0, 0.0], dtype=complex) / np.sqrt(2.0)
    phic_ce = np.array([1.0, 1j, 0.0, 0.0], dtype=complex) / np.sqrt(2.0)
    rho0_ce = np.outer(psi0_ce, psi0_ce.conj())
    Pc_ce = np.outer(phic_ce, phic_ce.conj())
    print("  Explicit M=2 counterexample (band-limited noise on [0, sqrt(k^2+Omega^2)/(2pi)] vs Theorem 2):")
    for Om_ratio in [100.0, 1e3, 1e4, 1e6]:
        evals_ce = np.array([0.0, 0.0, Om_ratio * k, 0.0])
        W_ce = evals_ce[:, None] - evals_ce[None, :]
        bar_rho_ce = rho0_ce / (k + 1j * W_ce)
        ES_ce = (k * Pc_ce) / (k - 1j * W_ce)
        X_ce = 1j * GAMMA_E * (A_b @ ES_ce - ES_ce @ A_b)
        Y_ce = -1j * GAMMA_E * (A_b @ bar_rho_ce - bar_rho_ce @ A_b)
        C_ce = X_ce.T * Y_ce
        # Exact closed-form matrix-element & integral identity check:
        # C_02 = C_20 = -(1/4) g^2/k (absorptive at +/-Omega); C_12 = +(i/4) g^2/k, C_21 = -(i/4) g^2/k (dispersive).
        g2_k = (GAMMA_E ** 2) / k
        assert abs(C_ce[0, 2] + 0.25 * g2_k) / g2_k < 1e-12 and abs(C_ce[2, 0] + 0.25 * g2_k) / g2_k < 1e-12
        assert abs(C_ce[1, 2] - 0.25j * g2_k) / g2_k < 1e-12 and abs(C_ce[2, 1] + 0.25j * g2_k) / g2_k < 1e-12
        white_ce = 0.25 * float(np.real(np.sum(C_ce)))
        f2_ce = np.sqrt(1.0 + Om_ratio ** 2) * k / (2.0 * np.pi)
        band_ce = band_integral_R(W_ce, C_ce, k, 0.0, f2_ce)
        band_ce_exact = -(1.0 / 16.0 + np.arcsinh(Om_ratio) / (8.0 * np.pi)) * g2_k
        assert abs(band_ce - band_ce_exact) / abs(band_ce_exact) < 1e-10
        nX_ce, nY_ce = float(norm(X_ce, 'fro')), float(norm(Y_ce, 'fro'))
        thm3b_ce = np.sqrt(1.0 / 16.0 + (np.arcsinh(Om_ratio) ** 2) / (4.0 * np.pi ** 2)) * nX_ce * nY_ce
        thm3a_ce = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) / k * np.sqrt(f2_ce / k)
        assert abs(band_ce) > abs(white_ce)
        assert abs(band_ce) <= thm3b_ce and abs(band_ce) <= thm3a_ce
        if Om_ratio >= 1e6:
            assert abs(band_ce) > thm2_fac  # Strictly VIOLATES Theorem 2 white-noise ceiling!
        print(f"    Omega/k={Om_ratio:7.0f}: white/Thm2={white_ce/thm2_fac:+.4f}, band/Thm2={band_ce/thm2_fac:+.4f} "
              f"(|band/white|={abs(band_ce/white_ce):.2f}x; |band|/Thm3b={abs(band_ce)/thm3b_ce:.4f}, |band|/Thm3a={abs(band_ce)/thm3a_ce:.4f})")

    # Physical 1-nucleus cryptochrome RP check: R_S(2pi f) changes sign so a finite band exceeds the white-noise integral
    H_sc, PS_sc, _, _, _, St_sc, _, _ = build_system([(0, 1.0, A_FAD_N5)], B0_T=50e-6, theta=np.pi / 2)
    W_sc, C_sc, _, _, _, _ = exact_eigenbasis_kernel(H_sc, PS_sc, PS_sc, St_sc[2], k)
    white_sc = 0.25 * float(np.real(np.sum(C_sc)))
    fs_sc = np.linspace(0.0, 80e6, 3201)
    Rs_sc = np.array([point_R(W_sc, C_sc, k, ff) for ff in fs_sc])
    assert Rs_sc.max() > 0.0 and Rs_sc.min() < 0.0
    cum_sc = np.concatenate([[0.0], np.cumsum(0.5 * (Rs_sc[:-1] + Rs_sc[1:]) * (fs_sc[1] - fs_sc[0]))])
    i_lo, i_hi = int(np.argmin(cum_sc)), int(np.argmax(cum_sc))
    f_lo, f_hi = min(fs_sc[i_lo], fs_sc[i_hi]), max(fs_sc[i_lo], fs_sc[i_hi])
    band_sc = band_integral_R(W_sc, C_sc, k, f_lo, f_hi)
    assert abs(band_sc) > 4.0 * abs(white_sc)
    print(f"  Physical FAD(N5)-Z (theta=pi/2, B1||z) sign-change check: R_S in [{Rs_sc.min():.2e}, {Rs_sc.max():.2e}] T^-2; "
          f"|band[{f_lo/1e6:.2f}-{f_hi/1e6:.2f} MHz]|={abs(band_sc):.3e} > |white|={abs(white_sc):.3e} ({abs(band_sc/white_sc):.2f}x)")

    # =========================================================================
    # SECTION 4: Theorem 3 (Closed-Form Dispersive Integral & Nuclear Z-Scaling)
    # =========================================================================
    print("\n[4] Theorem 3: Closed-Form Dispersive Integral Identity & Nuclear-Spin Z-Scaling")
    for a_val in [0.5, 5.0, 50.0, 500.0]:
        u0 = np.sqrt(1.0 + a_val ** 2)
        f_ha = lambda u: abs((a_val - u) / (1.0 + (u - a_val) ** 2) + (a_val + u) / (1.0 + (u + a_val) ** 2))
        num_int = quad(f_ha, 0.0, u0, limit=200)[0] + quad(f_ha, u0, np.inf, limit=200)[0]
        exact_int = 2.0 * np.arcsinh(a_val)
        assert abs(num_int - exact_int) / exact_int < 1e-7
    print("  Verified closed-form identity int_0^inf |h_a(u)| du = 2*arsinh(a) to < 1e-7 across a in [0.5, 500].")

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
        W, C_ab, _, nX, nY, evals = exact_eigenbasis_kernel(H0, PS, PS, Stot[1], k)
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
        assert prod_XY <= XY_univ + 1e-12 and L1_num <= L1_bnd + 1e-12
        print(f"  {label:28s}: ||X||2||Y||2/(g^2/k)={prod_XY/g2_over_k:.4f} (<= {2*np.sqrt(2):.4f}), "
              f"L1_num/(g^2/k)={L1_num/g2_over_k:.5f} (<= {L1_bnd/g2_over_k:.3f})")

    # =========================================================================
    # SECTION 5: Direct Full 27-Nucleus DFT Spectral Spans & Theorem 4 Tail Domain
    # =========================================================================
    print("\n[5] Direct 27-Nucleus DFT Spectral Spans (Sparse Lanczos) & Theorem 4 Verification")
    # 5a. First verify SU(2) spin-symmetry reduction on 11-nucleus FAD*- (dim 9216 unreduced vs 1728 reduced)
    t_11_full = [fad_dft_tensor_MHz(nm) for nm in ["FN5", "FN10", "FH6"]] + \
                [12.32934 * np.eye(3)] * 3 + [11.40703 * np.eye(3)] * 2 + [-3.96765 * np.eye(3)] * 3
    s_11_full = [1.0, 1.0, 0.5] + [0.5] * 8
    H11_f, S11_f = build_single_radical_sparse_MHz(t_11_full, s_11_full)
    sp11_f, emax11_f, emin11_f, _, _ = sparse_radical_extremes_MHz(H11_f, S11_f, 50.0, np.pi / 4, 0.0, tol=1e-9)

    t_11_red = [fad_dft_tensor_MHz(nm) for nm in ["FN5", "FN10", "FH6"]] + \
               [12.32934 * np.eye(3), 11.40703 * np.eye(3), -3.96765 * np.eye(3)]
    s_11_red = [1.0, 1.0, 0.5, 1.5, 1.0, 1.5]
    H11_r, S11_r = build_single_radical_sparse_MHz(t_11_red, s_11_red)
    sp11_r, emax11_r, emin11_r, _, _ = sparse_radical_extremes_MHz(H11_r, S11_r, 50.0, np.pi / 4, 0.0, tol=1e-9)
    assert abs(sp11_f - sp11_r) < 1e-8
    print(f"  Symmetry-reduction check (11-nuc FAD*-, dim 9216 vs 1728): {sp11_f:.8f} vs {sp11_r:.8f} MHz (diff={abs(sp11_f-sp11_r):.2e})")

    # 5b. Full 15-nucleus FAD*- (exact maximal-I symmetry sector dim=62,208) & full 12-nucleus TrpC/TrpD H*+ (unreduced dim=18,432)
    fad_aniso_names = ["FN5", "FN10", "FH6", "FH9", "FN3", "FH3", "FN1"]
    fad15_tensors = [fad_dft_tensor_MHz(nm) for nm in fad_aniso_names] + [
        DFT_FAD_ISO_GROUPS["FH8_3"][1] * np.eye(3),
        DFT_FAD_ISO_GROUPS["FH1_2"][1] * np.eye(3),
        DFT_FAD_ISO_GROUPS["FH7_3"][1] * np.eye(3),
    ]
    fad15_spins = [DFT_FAD_ANISO[nm][0] for nm in fad_aniso_names] + [1.5, 1.0, 1.5]
    H_fad15, S_fad15 = build_single_radical_sparse_MHz(fad15_tensors, fad15_spins)

    trp12_names = ["WNE1", "WHE1", "WHB1", "WHE3", "WHZ2", "WHD1", "WHH2", "WN", "WHA", "WHB2", "WHZ3", "WHNm"]
    trp12_spins = [1.0 if nm in ("WNE1", "WN") else 0.5 for nm in trp12_names]
    trpC12_tensors = [trp_dft_tensor_MHz(nm, R_CLCRY_WC) for nm in trp12_names]
    trpD12_tensors = [trp_dft_tensor_MHz(nm, R_CLCRY_WD) for nm in trp12_names]
    H_trpC12, S_trpC12 = build_single_radical_sparse_MHz(trpC12_tensors, trp12_spins)
    H_trpD12, S_trpD12 = build_single_radical_sparse_MHz(trpD12_tensors, trp12_spins)

    # Exact ClCry4a dipolar coupling operator spans (MHz)
    DC_WC_rad = dipolar_tensor_rad_s(DIP_VEC_WC_ANG)
    DC_WD_rad = dipolar_tensor_rad_s(DIP_VEC_WD_ANG)
    DC_WC_MHz = DC_WC_rad / (2.0 * np.pi * 1e6)
    DC_WD_MHz = DC_WD_rad / (2.0 * np.pi * 1e6)
    H_dip_WC_MHz = sum(DC_WC_MHz[a, b] * np.kron((sx, sy, sz)[a], (sx, sy, sz)[b]) for a in range(3) for b in range(3))
    H_dip_WD_MHz = sum(DC_WD_MHz[a, b] * np.kron((sx, sy, sz)[a], (sx, sy, sz)[b]) for a in range(3) for b in range(3))
    ev_dip_WC = np.linalg.eigvalsh(H_dip_WC_MHz)
    ev_dip_WD = np.linalg.eigvalsh(H_dip_WD_MHz)
    span_dip_WC = float(ev_dip_WC.max() - ev_dip_WC.min())
    span_dip_WD = float(ev_dip_WD.max() - ev_dip_WD.min())
    print(f"  ClCry4a dipolar spans: TrpC (r=1.76 nm)={span_dip_WC:.3f} MHz, TrpD (r=2.12 nm)={span_dip_WD:.3f} MHz")

    def elec_spin_vec(vec):
        psi = vec.reshape((2, -1))
        rho_e = psi @ psi.conj().T
        return np.array([float(np.real(np.trace(rho_e @ op))) for op in (sx, sy, sz)])

    orientations = [
        ("z-axis (th=0)",   0.0, 0.0),
        ("45 deg (th=pi/4)", np.pi / 4, 0.0),
        ("xy-plane (pi/2)", np.pi / 2, 0.0),
        ("Leb23 dir #1",    1.0557309970918598, 4.167529475811419),
    ]
    fad_spans, trpC_spans, uncoupled_sums, coupled_lo_WC, coupled_hi_WC = [], [], [], [], []
    vf_max = vf_min = vw_max = vw_min = None
    for olab, th_o, ph_o in orientations:
        sf, _, _, vf_max, vf_min = sparse_radical_extremes_MHz(H_fad15, S_fad15, 50.0, th_o, ph_o, vf_max, vf_min)
        sw, _, _, vw_max, vw_min = sparse_radical_extremes_MHz(H_trpC12, S_trpC12, 50.0, th_o, ph_o, vw_max, vw_min)
        d_max = float(elec_spin_vec(vf_max) @ DC_WC_MHz @ elec_spin_vec(vw_max))
        d_min = float(elec_spin_vec(vf_min) @ DC_WC_MHz @ elec_spin_vec(vw_min))
        rr_lo = sf + sw + d_max - d_min
        weyl_hi = sf + sw + span_dip_WC
        fad_spans.append(sf); trpC_spans.append(sw)
        uncoupled_sums.append(sf + sw); coupled_lo_WC.append(rr_lo); coupled_hi_WC.append(weyl_hi)
        print(f"  Full 27-nuc [{olab:16s}]: FAD(15)={sf:.3f} MHz, TrpC(12)={sw:.3f} MHz | "
              f"D=0 sum={sf+sw:.3f} MHz | coupled bracket=[{rr_lo:.3f}, {weyl_hi:.3f}] MHz")

    # Verify Leb23 dir #1 TrpC span matches Leberecht et al. (2023) CSV value 105.783156 MHz!
    assert abs(trpC_spans[-1] - 105.783156) < 1e-4
    sp_trpD, _, _, _, _ = sparse_radical_extremes_MHz(H_trpD12, S_trpD12, 50.0, 1.0557309970918598, 4.167529475811419)
    print(f"  Full 12-nuc TrpD [Leb23 dir #1]: {sp_trpD:.3f} MHz (coupled Weyl upper={fad_spans[-1]+sp_trpD+span_dip_WD:.3f} MHz)")
    Om_full_Weyl_MHz = max(coupled_hi_WC)
    Om_full_rad = 2.0 * np.pi * Om_full_Weyl_MHz * 1e6
    Om_FAD_Z_MHz = max(fad_spans) + f_larmor_50 / 1e6
    assert Om_FAD_Z_MHz < 120.0 and min(coupled_lo_WC) > 215.0 and Om_full_Weyl_MHz > 230.0
    print(f"  -> Full [FAD(15)-Z] (D=0) Omega_max <= {Om_FAD_Z_MHz:.3f} MHz (< 140 MHz: Thm 4 tail covers 140-150 MHz)")
    print(f"  -> Full [FAD(15)-TrpC(12)] coupled Omega_max in [{min(coupled_lo_WC):.2f}, {Om_full_Weyl_MHz:.2f}] MHz "
          f"(> 150 MHz: Thm 4 tail applies ONLY above ~{Om_full_Weyl_MHz:.1f} MHz, NOT at 140-150 MHz!)")

    # 5c. 5-nucleus realistic ClCry4a coupled dynamic model [FAD(N5,N10,H6)-TrpC(NE1,HE1)] (dim=432)
    specs5 = [
        (0, 1.0, fad_dft_tensor_MHz("FN5")),
        (0, 1.0, fad_dft_tensor_MHz("FN10")),
        (0, 0.5, fad_dft_tensor_MHz("FH6")),
        (1, 1.0, trp_dft_tensor_MHz("WNE1", R_CLCRY_WC)),
        (1, 0.5, trp_dft_tensor_MHz("WHE1", R_CLCRY_WC)),
    ]
    H_f3_sp, S_f3_sp = build_single_radical_sparse_MHz([s[2] for s in specs5[:3]], [s[1] for s in specs5[:3]])
    H_w2_sp, S_w2_sp = build_single_radical_sparse_MHz([s[2] for s in specs5[3:]], [s[1] for s in specs5[3:]])
    sp_f3, _, _, _, _ = sparse_radical_extremes_MHz(H_f3_sp, S_f3_sp, 50.0, np.pi / 4, 0.0)
    sp_w2, _, _, _, _ = sparse_radical_extremes_MHz(H_w2_sp, S_w2_sp, 50.0, np.pi / 4, 0.0)
    print(f"  5-nuc ClCry4a model [FAD(N5,N10,H6)-TrpC(NE1,HE1)] (dim=432, th=45 deg):")
    print(f"    Single-radical spans: FAD(3)={sp_f3:.3f} MHz, TrpC(2)={sp_w2:.3f} MHz, sum={sp_f3+sp_w2:.3f} MHz")
    for dlab, Dt in [("D=0", None), ("ClCry4a WC dipolar (14.33 MHz)", DC_WC_rad)]:
        H5, PS5, _, _, _, St5, _, _ = build_system(specs5, B0_T=50e-6, theta=np.pi / 4, D_tensor_rad=Dt, A_units="MHz")
        W5, C5, _, nX5, nY5, ev5 = exact_eigenbasis_kernel(H5, PS5, PS5, St5[1], k)
        Om5_rad = float(ev5.max() - ev5.min())
        Om5_MHz = Om5_rad / (2.0 * np.pi * 1e6)
        b_50 = S0_eng * band_integral_R(W5, C5, k, 50e6, 60e6)
        b_75 = S0_eng * band_integral_R(W5, C5, k, 75e6, 85e6)
        b_95 = S0_eng * band_integral_R(W5, C5, k, 95e6, 105e6)
        b_140 = S0_eng * band_integral_R(W5, C5, k, 140e6, 150e6)
        # Verify Theorem 4 tail bound strictly above Om5_MHz (at 145 MHz and 240 MHz)
        for f_hi in [145e6, 240e6]:
            w_hi = 2.0 * np.pi * f_hi
            R_hi = abs(point_R(W5, C5, k, f_hi))
            tail_t = (np.sqrt(k ** 2 + Om5_rad ** 2) / (w_hi ** 2 - Om5_rad ** 2 + k ** 2)) * (nX5 * nY5)
            tail_u = (np.sqrt(k ** 2 + Om5_rad ** 2) / (w_hi ** 2 - Om5_rad ** 2 + k ** 2)) * XY_univ
            assert R_hi <= tail_t <= tail_u
        print(f"    {dlab:32s} (Om_max={Om5_MHz:.2f} MHz): 50-60MHz={b_50:+.2e}, 75-85MHz={b_75:+.2e}, "
              f"95-105MHz={b_95:+.2e}, 140-150MHz={b_140:+.2e}; Thm4 tail verified (>Om_max).")

    # 5d. 3-nucleus reduced model [FAD(N5,N10)-TrpH(N1)] (Hiscock 2016 / Lee 2014) + 3D isotropic RF check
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
    print(f"  3-nuc reduced model [FAD(N5,N10)-TrpH(N1)] spans: FAD={df_r1/1e6:.3f} MHz, TrpH={df_r2/1e6:.3f} MHz (sum={(df_r1+df_r2)/1e6:.3f} MHz)")
    for D_val in [0.0, D_DIPOLAR_MT]:
        H0, PS, _, _, _, Stot, _, _ = build_system(
            [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)],
            B0_T=50e-6, theta=np.pi / 4, D_mT=D_val
        )
        W, C_ab, _, nX, nY, evals = exact_eigenbasis_kernel(H0, PS, PS, Stot[1], k)
        Omega_max = float(evals.max() - evals.min())
        for f_hi in [120e6, 145e6, 240e6]:
            w_hi = 2.0 * np.pi * f_hi
            R_hi = abs(point_R(W, C_ab, k, f_hi))
            tail_t = (np.sqrt(k ** 2 + Omega_max ** 2) / (w_hi ** 2 - Omega_max ** 2 + k ** 2)) * (nX * nY)
            tail_u = (np.sqrt(k ** 2 + Omega_max ** 2) / (w_hi ** 2 - Omega_max ** 2 + k ** 2)) * XY_univ
            assert R_hi <= tail_t <= tail_u
        max_t1 = max(abs(point_R(W, C_ab, k, f)) for f in np.linspace(0.5e6, 67e6, 666))
        max_t2 = max(abs(point_R(W, C_ab, k, f)) for f in np.linspace(70e6, 99e6, 291))
        max_t3 = max(abs(point_R(W, C_ab, k, f)) for f in np.linspace(110e6, 250e6, 141))
        assert max_t3 / max_t1 < 1e-4
        dPhi_3d_eng = 0.0
        for ax in range(3):
            W_ax, C_ax, _, _, _, _ = exact_eigenbasis_kernel(H0, PS, PS, Stot[ax], k)
            dPhi_3d_eng += (S0_eng / 3.0) * band_integral_R(W_ax, C_ax, k, 50e3, 5e6)
        bnd_pars_3d = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0_eng / k * np.sqrt(4.95e6 / k)
        assert abs(dPhi_3d_eng) <= bnd_pars_3d
        print(f"    D={D_val:+.1f} mT (Om_max={Omega_max/(2*np.pi*1e6):.3f} MHz): Peak |R| Tier1={max_t1:.3e}, "
              f"Tier1-2={max_t2:.3e} ({max_t2/max_t1:.2e}), >Tier2={max_t3:.3e} ({max_t3/max_t1:.2e}); "
              f"3D Engels={dPhi_3d_eng:+.3e} <= Thm3a={bnd_pars_3d:.3e}")

    # =========================================================================
    # SECTION 6: Candidate Cryptochrome Models (Hore 2026 Fig. 4, ErCry4a Core at 1 & 10 us, Triad)
    # =========================================================================
    print("\n[6] Candidate Cryptochrome Models (tau=1 & 10 us), Hore 2026 Fig. 4, Diurnal Shift, & Kattnig M=3 Triad")
    # 6a. Hore (2026, arXiv:2611.21293) Fig. 4 exact benchmark model
    specs_h4 = [(0, 0.5, (0.0, 0.0, 1.0)), (1, 0.5, (0.0, 0.0, 0.3))]
    H0_h4_z, PS_h4_z, PT_h4_z, _, _, St_h4_z, _, _ = build_system(specs_h4, B0_T=0.0, theta=0.0, D_mT=-0.4)
    for kv in [1e6, 1e5]:
        _, _, PhiT_z, _, _, _ = exact_eigenbasis_kernel(H0_h4_z, PT_h4_z, PS_h4_z, St_h4_z[0], kv)
        phis_h4, rf100_h4, rf15_h4, phis_raw_h4, rf15_raw_h4 = [], [], [], [], []
        for th in np.linspace(0.0, np.pi / 2, 19):
            H0_h4, PS_h4, PT_h4, _, _, St_h4, _, _ = build_system(specs_h4, B0_T=50e-6, theta=th, D_mT=-0.4)
            W_h4, C_h4, Phi0_h4, _, _, _ = exact_eigenbasis_kernel(H0_h4, PT_h4, PS_h4, St_h4[0], kv)
            R_905 = point_R(W_h4, C_h4, kv, 9.05e6)
            phis_raw_h4.append(Phi0_h4)
            rf15_raw_h4.append(0.5 * (15e-9 ** 2) * R_905)
            phis_h4.append(100.0 * (Phi0_h4 - PhiT_z) / PhiT_z)
            rf100_h4.append(100.0 * 0.5 * (100e-9 ** 2) * R_905 / PhiT_z)
            rf15_h4.append(100.0 * 0.5 * (15e-9 ** 2) * R_905 / PhiT_z)
        st_span = max(phis_h4) - min(phis_h4)
        st_raw = max(phis_raw_h4) - min(phis_raw_h4)
        r100 = max(abs(x) for x in rf100_h4)
        r15 = max(abs(x) for x in rf15_h4)
        r15_raw = max(abs(x) for x in rf15_raw_h4)
        print(f"  Hore 2026 Fig.4 (tau={1e6/kv:2.0f} us, PhiT(0)={PhiT_z:.4f}): static={st_span:.3f}% (raw={st_raw:.4f}), "
              f"RF(100nT,9.05MHz)={r100:.5f}% ({st_span/r100:.0f}x smaller), "
              f"RF(15nT)={r15:.6f}% (raw={r15_raw:.2e}, {st_span/r15:.0f}x smaller)")

    # 6b. Published [FAD(N5,N10)-Z] and [FAD(N5,N10)-TrpH(N1)] at tau = 1 us and tau = 10 us
    thetas = np.array([0.0, np.pi / 6, np.pi / 4, np.pi / 3, np.radians(85.0), np.radians(89.0), np.pi / 2])
    realistic_results = {}
    for name, specs, D_val in [
        ("FAD(N5,N10)-Z (D=0)",           [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10)], 0.0),
        ("FAD(N5,N10)-TrpH(N1) (D=0)",    [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)], 0.0),
        ("FAD(N5,N10)-TrpH(N1) (D=-0.4)", [(0, 1.0, A_FAD_N5), (0, 1.0, A_FAD_N10), (1, 1.0, A_TRP_N1)], D_DIPOLAR_MT),
    ]:
        for k_val in [1e6, 1e5]:
            phi0s, lar15s, lar24s, engs = [], [], [], []
            for th in thetas:
                H0, PS, _, _, _, Stot, _, _ = build_system(specs, B0_T=50e-6, theta=th, D_mT=D_val)
                W, C_ab, Phi0, _, _, _ = exact_eigenbasis_kernel(H0, PS, PS, Stot[1], k_val)
                phi0s.append(Phi0)
                R_lar = point_R(W, C_ab, k_val, f_larmor_50)
                lar15s.append(0.5 * (15e-9) ** 2 * R_lar)
                lar24s.append(0.5 * (2.4e-9) ** 2 * R_lar)
                engs.append(S0_eng * band_integral_R(W, C_ab, k_val, 50e3, 5e6))
            contrast = max(phi0s) - min(phi0s)
            max_lar15 = max(abs(x) for x in lar15s)
            max_lar24 = max(abs(x) for x in lar24s)
            max_eng = max(abs(x) for x in engs)
            bnd_lar = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / k_val) ** 2
            bnd_pars = (1.0 / np.sqrt(2.0)) * (GAMMA_E ** 2) * S0_eng / k_val * np.sqrt(4.95e6 / k_val)
            assert max_lar15 <= bnd_lar and max_eng <= bnd_pars
            realistic_results[(name, k_val)] = (contrast, max_lar15, max_lar24, max_eng)
            print(f"  {name:30s} tau={1e6/k_val:2.0f} us: compass={contrast:.4f} | "
                  f"15nT={max_lar15:.2e} (RF/comp={max_lar15/contrast:.2e}) | "
                  f"2.4nT={max_lar24:.2e} | Engels={max_eng:.2e}")

        # Diurnal 25 nT static shift at tau = 1 us and tau = 10 us
        for k_val in [1e6, 1e5]:
            def phi_static(B0_val, th):
                H0, PS, _, _, _, _, _, Z = build_system(specs, B0_T=B0_val, theta=th, D_mT=D_val)
                ev, U = eigh(H0)
                PS_e = U.conj().T @ PS @ U
                W = ev[:, None] - ev[None, :]
                return float(np.real(np.sum(np.abs(PS_e) ** 2 * (k_val ** 2 / (k_val ** 2 + W ** 2)))) / Z)
            dphi_diu = max(abs(phi_static(50e-6 + 25e-9, th) - phi_static(50e-6, th))
                           for th in [0.0, np.pi / 4, np.radians(85.0), np.pi / 2])
            _, m15, _, meng = realistic_results[(name, k_val)]
            print(f"    -> tau={1e6/k_val:2.0f} us Diurnal(25 nT)={dphi_diu:.3e} "
                  f"(diurnal/15nT={dphi_diu/m15:.1f}x, diurnal/Engels={dphi_diu/meng:.1f}x)")

    # 6c. Kattnig (2017) M=3 radical triad under dipolar blocking D=-0.4 mT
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
        print(f"    k_X={k_X:5.0e}: compass={c_tri:.5f}, |dPhi(15nT)|={dPhi_rf:.3e} <= Thm1(M=3)={bnd3:.3e} (RF/compass={dPhi_rf/c_tri:.2e})")
    assert triad_contrasts[-1] / triad_contrasts[0] > 15.0
    print(f"    -> Confirmed {triad_contrasts[-1]/triad_contrasts[0]:.1f}x static chemical-Zeno amplification while strictly obeying M=3 RF bound.")

    # =========================================================================
    # SECTION 7: Theorem 5 (Behaviorally Derived TV, Photon Budget, All-Orders tau_min, Magnetite Hybrid)
    # =========================================================================
    print("\n[7] Theorem 5: Behaviorally Derived TV, Decoder-Independent Photon Budget, & Magnetite Hybrid")
    for p_ref, dq_ref in [(0.30, 0.05), (0.25, 0.10), (0.50, 0.01)]:
        q_ref = p_ref + dq_ref
        F_hell = np.sqrt(p_ref * q_ref) + np.sqrt((1.0 - p_ref) * (1.0 - q_ref))
        one_minus_F2_exact = 1.0 - F_hell ** 2
        one_minus_F2_alg = (dq_ref ** 2) / ((np.sqrt(p_ref * (1.0 - q_ref)) + np.sqrt((1.0 - p_ref) * q_ref)) ** 2)
        assert abs(one_minus_F2_exact - one_minus_F2_alg) / one_minus_F2_alg < 1e-11
    print("  Verified algebraic Hellinger identity 1 - F^2 = dPhi^2 / (sqrt(p(1-q)) + sqrt((1-p)q))^2 (rel err < 1e-11).")
    for pj, qj in [(0.25, 0.251), (0.30, 0.301), (0.50, 0.501), (0.74, 0.75)]:
        F_test = np.sqrt(pj * qj) + np.sqrt((1.0 - pj) * (1.0 - qj))
        v_min_pair = min(pj * (1.0 - pj), qj * (1.0 - qj))
        assert 1.0 - F_test ** 2 <= (qj - pj) ** 2 / (4.0 * v_min_pair) + 1e-15

    # Behaviorally derived Total Variation bounds from reported Rayleigh vector lengths (no arbitrary 1e-3!)
    print("  Behaviorally derived Total Variation distance lower bounds (TV >= (r0 - r_RF)/2):")
    for blab, r0, r_rf in [
        ("Leberecht 2022 NMF (75-85 MHz)",       0.4018, 0.1237),
        ("Leberecht 2022 CMF (75-85 MHz)",       0.4122, 0.0740),
        ("Pakhomov 2017 (1.403 MHz, 7 nT)",      0.4500, 0.1600),
        ("Benchmark r0=0.40 -> uniform (r=0)",   0.4000, 0.0000),
    ]:
        tv_obs = 0.5 * (r0 - r_rf)
        tv_uni = 0.5 * r0
        kap, tv_vm = tv_von_mises_uniform(r0)
        print(f"    {blab:36s}: dist-free(obs)>={tv_obs:.3f}, dist-free(unif)>={tv_uni:.3f}, vM(k={kap:.2f},unif)={tv_vm:.3f}")

    # Primary behaviorally grounded TV target: eps = 0.20 (distribution-free bound for r0=0.40 -> uniform)
    # Also cross-check conservative finite-sample eps = 0.14 (Leberecht 2022 NMF observed r0 - r_RF)
    eps_beh = 0.20
    eps_cons = 0.14
    p_var = 0.30 * 0.70  # 0.21 (consistent with proved Phi_S^(0) >= 1/4 floor)

    # -------------------------------------------------------------------------
    # 7a. Experiment-Matched Photoreception Budgets: Lossless vs Beer-Lambert CRY4a
    # -------------------------------------------------------------------------
    N_star_1s = 2.0e8 / 60.0        # 3.333e6 photons/s (one-eye double cones, Hiscock 2019 / Ren 2021 / Hore 2026 PNAS)
    N_star_1m = 2.0e8               # 2.00e8 photons/min
    E_star_mWm2 = (3e-4 / 683.0) * 1e3  # 4.392e-4 mW/m^2 (3e-4 lux @ 555 nm photopic equivalence)
    scale_2p1 = 2.1 / E_star_mWm2   # 4781.0x (Engels 2014: 2.1 mW/m^2 incandescent, 1 h)
    scale_2p5 = 2.5 / E_star_mWm2   # 5691.7x (Schwarze 2016, Kobylkov 2019, Leberecht 2022/2023: 2.5 mW/m^2, 1 h)
    R_ll_2p1_1e = N_star_1s * scale_2p1  # 1.594e10 ph/s (1 eye lossless)
    R_ll_2p5_1e = N_star_1s * scale_2p5  # 1.897e10 ph/s (1 eye lossless)

    print("\n  [7a] Experiment-Matched Lossless vs. First-Principles Beer-Lambert CRY4a Budgets:")
    print(f"    Starlight (3e-4 lux = {E_star_mWm2:.4e} mW/m^2, 1-eye lossless): "
          f"1s={N_star_1s:.2e}, 1m={N_star_1m:.2e}, 40m={N_star_1s*2400:.2e}, 1h={N_star_1s*3600:.2e}")
    print(f"    Engels 2014 (2.1 mW/m^2 = {scale_2p1:.0f}x starlight, 1-eye lossless): "
          f"1s={R_ll_2p1_1e:.2e}, 1m={R_ll_2p1_1e*60:.2e}, 1h={R_ll_2p1_1e*3600:.2e} (2-eye 1h={2*R_ll_2p1_1e*3600:.2e})")
    print(f"    Leberecht/Kobylkov/Schwarze (2.5 mW/m^2 = {scale_2p5:.0f}x starlight, 1-eye lossless): "
          f"1s={R_ll_2p5_1e:.2e}, 1m={R_ll_2p5_1e*60:.2e}, 1h={R_ll_2p5_1e*3600:.2e} (2-eye 1h={2*R_ll_2p5_1e*3600:.2e})")

    # First-principles Beer-Lambert retinal CRY4a absorption & photocycle budget:
    # Primary published inputs:
    #   - Watari et al. (2012) JBC PMC3522264: ~180 ng CRY4 per retina, MW = 61 kDa
    #   - Galindo-Romero et al. (2016) PLOS ONE PMC5017579: chicken P4 retinal area = 197.5 mm^2
    #   - Hochstoeger et al. (2020) Sci Adv PMC7423367 & Xu et al. (2021) Nature: eps_FAD(447-450 nm) = 11,300 M^-1 cm^-1
    #   - Timmer et al. (2023) JACS PMC10236492: WT ErCRY4a electron-transfer yield phi_RP = 1.0 * 0.78 * 0.77 = 0.6006
    #   - Olsson et al. (2021) JEB PMC8601714 & Talbi et al. (2026) arXiv:2612.41083: d_p = 4 mm, T_om = 0.85 (350-500 nm)
    N_cry4_ref = (180e-9 / 61e3) * N_AVOGADRO     # 1.777e12 molecules/retina
    S_ret_chick = 197.5e-6                        # m^2
    sigma_ref = N_cry4_ref / S_ret_chick          # 8.998e15 m^-2 (0.911 ng/mm^2)
    eps_peak_SI = 0.1 * 11300.0                   # 1130 m^2 mol^-1 (1 M^-1 cm^-1 = 0.1 m^2 mol^-1)
    phi_RP = 1.0 * 0.78 * 0.77                    # 0.6006
    A_peak_1x = eps_peak_SI * (sigma_ref / N_AVOGADRO)  # 1.688e-5
    f_abs_peak_1x = 1.0 - 10.0 ** (-A_peak_1x)    # 3.887e-5
    f_RP_peak_1x = f_abs_peak_1x * phi_RP         # 2.335e-5 (peak upper bound; Talbi 2026 spectral-weighted ~1.69e-5)

    F_blue_2p1_2500, frac_blue_2500 = incandescent_blue_photon_rate_per_eye(2.1, T_K=2500.0)
    F_blue_2p1_2200, frac_blue_2200 = incandescent_blue_photon_rate_per_eye(2.1, T_K=2200.0)
    F_blue_2p1_2800, frac_blue_2800 = incandescent_blue_photon_rate_per_eye(2.1, T_K=2800.0)
    F_blue_2p5_2500, _ = incandescent_blue_photon_rate_per_eye(2.5, T_K=2500.0)
    F_mono450_2p1, _ = incandescent_blue_photon_rate_per_eye(2.1, mono_450=True)
    F_mono450_2p5, _ = incandescent_blue_photon_rate_per_eye(2.5, mono_450=True)

    print(f"    Beer-Lambert CRY4a (Watari 2012 + Galindo-Romero 2016 + Hochstoeger 2020 + Timmer 2023):")
    print(f"      N_ref={N_cry4_ref:.3e}, sigma_ref={sigma_ref:.3e} m^-2 (0.911 ng/mm^2), "
          f"A_peak(450nm)={A_peak_1x:.3e}, f_abs,peak={f_abs_peak_1x:.3e}, f_RP,peak={f_RP_peak_1x:.3e} (1 in {1.0/f_RP_peak_1x:.0f})")
    print(f"      Incandescent 350-500 nm fraction of 400-700 nm power: "
          f"2200K={frac_blue_2200*100:.1f}%, 2500K={frac_blue_2500*100:.1f}%, 2800K={frac_blue_2800*100:.1f}%")
    print(f"      Whole-retina 350-500 nm flux (1 eye, d_p=4mm, T_om=0.85) @ 2.1 mW/m^2: "
          f"Inc2500={F_blue_2p1_2500:.3e}/s (2200-2800K: {F_blue_2p1_2200:.2e}-{F_blue_2p1_2800:.2e}/s); mono450={F_mono450_2p1:.3e}/s")

    # Photocycle saturation check (robin retina ~100 mm^2 -> N_mol = mult * sigma_ref * 100 mm^2; ~2.5e6 double cones, Ren 2021)
    # In optically thin limit, per-molecule photon-absorption rate k_abs = (F_blue / S_ret_robin) * sigma_abs
    # and radical-pair formation rate k_RP = phi_RP * k_abs are independent of mult!
    S_ret_robin = 100.0e-6  # ~2*pi*(4 mm)^2 = 100.5 mm^2 (Ren et al. 2021)
    sigma_abs_m2 = np.log(10.0) * eps_peak_SI / N_AVOGADRO  # 4.321e-21 m^2
    geom_fac_ret = 0.85 * (np.pi * (2.0e-3) ** 2) / S_ret_robin  # T_om * S_pupil / S_ret_robin = 0.1068
    k_abs_2p1 = (F_blue_2p1_2500 / S_ret_robin) * sigma_abs_m2
    k_abs_2p5 = (F_blue_2p5_2500 / S_ret_robin) * sigma_abs_m2
    k_rp_2p1 = (F_blue_2p1_2500 * f_RP_peak_1x) / (sigma_ref * S_ret_robin)
    k_rp_2p5 = (F_blue_2p5_2500 * f_RP_peak_1x) / (sigma_ref * S_ret_robin)
    assert abs(k_rp_2p1 / (phi_RP * k_abs_2p1) - 1.0) < 1e-4
    assert k_abs_2p1 < 1e-6 and k_abs_2p5 < 1e-6  # << 1/tau_rec (~2.3e-4 to 1.7e-2 s^-1 for tau_rec=60-4300 s)
    lams_bol = np.linspace(200e-9, 20000e-9, 20000)
    lams_b = np.linspace(350e-9, 500e-9, 1501)
    frac_bol_2500 = float(np.trapezoid(planck_spectral_radiance_lam(lams_b, 2500.0), lams_b) /
                          np.trapezoid(planck_spectral_radiance_lam(lams_bol, 2500.0), lams_bol))
    copies_per_dc_100x = (100.0 * sigma_ref * S_ret_robin) / (S_ret_robin / 40e-12)  # Ren 2021: 1 DC / 40 um^2 -> 2.5e6 DC
    print(f"      Peak isotropic sigma_abs={sigma_abs_m2:.3e} m^2; ocular geom T_om*S_p/S_ret={geom_fac_ret:.4f}; "
          f"2500K 350-500nm/bolometric={frac_bol_2500*100:.2f}%; 100x ref={copies_per_dc_100x:.2e} CRY4a/double-cone")
    print(f"      Photocycle saturation check: k_abs = {k_abs_2p1:.2e} s^-1 (2.1 mW/m^2), {k_abs_2p5:.2e} s^-1 (2.5 mW/m^2) "
          f"[k_RP = {k_rp_2p1:.2e}, {k_rp_2p5:.2e} s^-1] << tau_rec^-1 (~2.3e-4 to 1.7e-2 s^-1) => strictly Beer-Lambert absorption-limited!")

    bl_rates_2p1 = {}
    bl_rates_2p5 = {}
    for mult in [1.0, 10.0, 100.0]:
        f_rp_m = (1.0 - 10.0 ** (-mult * A_peak_1x)) * phi_RP
        r21 = F_blue_2p1_2500 * f_rp_m
        r25 = F_blue_2p5_2500 * f_rp_m
        bl_rates_2p1[mult] = r21
        bl_rates_2p5[mult] = r25
        print(f"      BL {mult:3.0f}x ref (f_RP={f_rp_m:.2e}): "
              f"2.1 mW/m^2 [1-eye 1s={r21:.2e}, 1m={r21*60:.2e}, 1h={r21*3600:.2e}; 2-eye 1h={2*r21*3600:.2e}] | "
              f"2.5 mW/m^2 [2-eye 1m={2*r25*60:.2e}, 2-eye 1h={2*r25*3600:.2e}]")
    R_bl100_mono450_2p1 = F_mono450_2p1 * (1.0 - 10.0 ** (-100.0 * A_peak_1x)) * phi_RP
    R_bl100_mono450_2p5 = F_mono450_2p5 * (1.0 - 10.0 ** (-100.0 * A_peak_1x)) * phi_RP
    print(f"      Extreme spectral upper bound (100% mono 450nm, 100x ref): "
          f"2.1 mW/m^2 2-eye 1h={2*R_bl100_mono450_2p1*3600:.2e}; 2.5 mW/m^2 2-eye 1h={2*R_bl100_mono450_2p5*3600:.2e}")

    # -------------------------------------------------------------------------
    # 7b. Clean Experimental Ceilings (ONLY Thm 1 and Thm 3a/3b + Eq. 7; ZERO Thm 2!)
    # -------------------------------------------------------------------------
    exp_list = [
        # (label, kind, p1_nT_or_pT, p2_df_MHz, E_exp_mWm2, T_exp_s)
        ("Ritz 2004 mono (7.0 MHz, 470 nT)",           "mono", 470.0, None, 2.1, 4500.0),
        ("Ritz 2004 BB (0.1-10 MHz, 85 nT rms)",       "band", 85e3 / np.sqrt(9.9e6), 9.9, 2.1, 4500.0),
        ("Ritz 2009 mono (1.315 MHz, 15 nT)",          "mono", 15.0,  None, 2.1, 4500.0),
        ("Pakhomov 2017 mono (1.403 MHz, 2.4 nT)",     "mono", 2.4,   None, 2.1, 2400.0),  # actual: outdoor twilight; 2.1 shown for comparison
        ("Ultra-weak mono (1.0 nT, Hore 2026)",        "mono", 1.0,   None, 2.1, 3600.0),
        ("Leberecht 2022 (75-85 MHz, 2.53 pT max)",    "band", 2.53,  10.0, 2.5, 3600.0),
        ("Leberecht 2022 (75-85 MHz, 0.80 pT RMS)",    "band", 2.53 / np.sqrt(10.0), 10.0, 2.5, 3600.0),
        ("Engels 2014 std (0.05-5 MHz, 1.0 pT/rtHz)",  "band", 1.0,   4.95, 2.1, 3600.0),
        ("Engels 2014 black (0.6-3.0 MHz, 0.43 pT)",   "band", 0.43,  2.40, 2.1, 3600.0),
    ]

    Nmin_store = {}
    for tau_us in [1.0, 10.0]:
        kv = 1.0 / (tau_us * 1e-6)
        print(f"\n  --- Hamiltonian-independent M=2 ceilings at tau = {tau_us:.0f} us (k_min = {kv:.0e} s^-1, eps={eps_beh:.2f}) ---")
        for label, kind, p1, p2, E_exp, T_exp in exp_list:
            if kind == "mono":
                B1 = p1 * 1e-9
                b_all = 2.0 * (GAMMA_E * (B1 / np.sqrt(2.0)) / kv) ** 2
                rem4 = 3.0 * (GAMMA_E * B1 / kv) ** 4
                Nmin_020 = 4.0 * p_var * (eps_beh ** 2) / (b_all ** 2)
                Nmin_014 = 4.0 * p_var * (eps_cons ** 2) / (b_all ** 2)
                Nmin_store[(label, tau_us)] = Nmin_020
                print(f"    {label:43s}: Thm1={b_all:.3e} (rem4={rem4:.1e}), "
                      f"N_RP^min(eps=0.20)={Nmin_020:.2e} [eps=0.14: {Nmin_014:.2e}]")
            else:
                S0 = (p1 * 1e-12) ** 2
                b_all_3a, b_3a_2nd, rem4, b_1b = all_orders_band_bound(1.0 / kv, p1, p2)
                b_3b_2nd = np.sqrt(1.0 / 16.0 + (np.arcsinh(Om_full_rad / kv) ** 2) / (4.0 * np.pi ** 2)) * \
                           2.0 * np.sqrt(2.0) * (GAMMA_E ** 2) * S0 / kv
                b_all_3b = min(b_1b, b_3b_2nd + rem4)
                Nmin_3a = 4.0 * p_var * (eps_beh ** 2) / (b_all_3a ** 2)
                Nmin_3b = 4.0 * p_var * (eps_beh ** 2) / (b_all_3b ** 2)
                Nmin_store[(label, tau_us)] = Nmin_3a
                print(f"    {label:43s}: Thm3a+rem={b_all_3a:.2e} (N={Nmin_3a:.2e}) | "
                      f"Thm3b+rem={b_all_3b:.2e} (N={Nmin_3b:.2e}) [rem4={rem4:.1e}]")

    # -------------------------------------------------------------------------
    # 7c. TABLE A (Lossless Scaling at 2.1 / 2.5 mW/m^2 vs Starlight) + Reviewer-1 Assertions
    # -------------------------------------------------------------------------
    weak_list = exp_list[2:]  # From Ritz 15 nT down to Engels 0.43 pT
    print("\n  [7c] TABLE A: Lossless Laboratory-Light Scaling (1-eye, eps=0.20) vs. Starlight:")
    for tau_us in [1.0, 10.0]:
        print(f"    -- tau = {tau_us:.0f} us (gamma = 0) --")
        for label, kind, p1, p2, E_exp, T_exp in weak_list:
            Nmin = Nmin_store[(label, tau_us)]
            R_exp = R_ll_2p1_1e if E_exp == 2.1 else R_ll_2p5_1e
            s_st1m = "EXCL" if Nmin > N_star_1m else "NOT"
            s_21_1s = "EXCL" if Nmin > R_ll_2p1_1e else "NOT"
            s_21_1m = "EXCL" if Nmin > R_ll_2p1_1e * 60.0 else "NOT"
            s_21_1h = "EXCL" if Nmin > R_ll_2p1_1e * 3600.0 else "NOT"
            s_ex_1s = "EXCL" if Nmin > R_exp else "NOT"
            s_ex_1m = "EXCL" if Nmin > R_exp * 60.0 else "NOT"
            s_ex_1h = "EXCL" if Nmin > R_exp * 3600.0 else "NOT"
            print(f"      {label:43s} N={Nmin:.2e} | Star1m:{s_st1m:4s} | "
                  f"2.1[1s:{s_21_1s:4s} 1m:{s_21_1m:4s} 1h:{s_21_1h:4s}] | "
                  f"Own({E_exp:.1f})[1s:{s_ex_1s:4s} 1m:{s_ex_1m:4s} 1h:{s_ex_1h:4s}]")

    # Reviewer-1 exact verification assertions at tau = 10 us, lossless 2.1 mW/m^2:
    # 1) NO listed case is excluded at tau = 10 us with 1 min integration under lossless 2.1 mW/m^2!
    for label, _, _, _, _, _ in weak_list:
        assert Nmin_store[(label, 10.0)] < R_ll_2p1_1e * 60.0, f"Unexpected exclusion at 2.1 mW/m^2 1 min: {label}"
    # 2) At tau = 10 us with 1 s integration under lossless 2.1 mW/m^2, 15 nT, 2.4 nT, 1.0 nT, 2.53 pT, and Engels 1.0 pT are NOT excluded!
    for label in [
        "Ritz 2009 mono (1.315 MHz, 15 nT)",
        "Pakhomov 2017 mono (1.403 MHz, 2.4 nT)",
        "Ultra-weak mono (1.0 nT, Hore 2026)",
        "Leberecht 2022 (75-85 MHz, 2.53 pT max)",
        "Engels 2014 std (0.05-5 MHz, 1.0 pT/rtHz)",
    ]:
        assert Nmin_store[(label, 10.0)] < R_ll_2p1_1e, f"Expected NOT excluded at 2.1 mW/m^2 1 s: {label}"
    # 3) At Leberecht's actual 2.5 mW/m^2, even Leberecht 0.80 pT RMS is NOT excluded at tau=10 us, 1 s!
    assert Nmin_store[("Leberecht 2022 (75-85 MHz, 0.80 pT RMS)", 10.0)] < R_ll_2p5_1e
    # 4) Under starlight (1 min), Engels 1.0 pT, Engels 0.43 pT, Leberecht 0.80 pT, and 1.0 nT ARE excluded across [1, 10] us!
    for label in [
        "Ultra-weak mono (1.0 nT, Hore 2026)",
        "Leberecht 2022 (75-85 MHz, 0.80 pT RMS)",
        "Engels 2014 std (0.05-5 MHz, 1.0 pT/rtHz)",
        "Engels 2014 black (0.6-3.0 MHz, 0.43 pT)",
    ]:
        assert Nmin_store[(label, 10.0)] > N_star_1m
    print("    -> Verified Reviewer-1 lossless 2.1/2.5 mW/m^2 scaling assertions exactly!")

    # -------------------------------------------------------------------------
    # 7d. TABLE B: All-Orders Minimum Lifetimes tau_min Across Starlight, Lossless Lab, & Beer-Lambert CRY4a
    # -------------------------------------------------------------------------
    print("\n  [7d] TABLE B: All-Orders Minimum Lifetimes tau_min (us, eps=0.20) Across Light & Absorption Regimes:")
    for label, kind, p1, p2, E_exp, T_exp in weak_list:
        R_ll = R_ll_2p1_1e if E_exp == 2.1 else R_ll_2p5_1e
        bl_d = bl_rates_2p1 if E_exp == 2.1 else bl_rates_2p5
        regimes = [
            ("Star1s",    N_star_1s),
            ("Star1m",    N_star_1m),
            ("LL-1s",     R_ll),
            ("LL-1m",     R_ll * 60.0),
            ("LL-1h",     R_ll * 3600.0),
            ("BL1x-1h2e", 2.0 * bl_d[1.0] * 3600.0),
            ("BL10x-1h2e", 2.0 * bl_d[10.0] * 3600.0),
            ("BL100x-1m2e", 2.0 * bl_d[100.0] * 60.0),
            ("BL100x-1h2e", 2.0 * bl_d[100.0] * 3600.0),
        ]
        parts = []
        for rtag, Nph in regimes:
            dphi_req = 2.0 * np.sqrt(p_var) * eps_beh / np.sqrt(Nph)
            if kind == "mono":
                tm = np.sqrt(dphi_req) / (GAMMA_E * p1 * 1e-9)
            else:
                tm = solve_tau_min_all_orders_band(dphi_req, p1, p2)
            parts.append(f"{rtag}={tm*1e6:.2f}")
        print(f"    {label:43s} ({E_exp:.1f} mW/m^2): " + ", ".join(parts))

    # Special outdoor astronomical-twilight check for Pakhomov et al. (2017) (40 min under frosted glass):
    print("    Pakhomov 2017 outdoor astronomical-twilight check (2.4 nT, 40 min test):")
    for tlab, Nph in [
        ("Starlight 3e-4 lux, 1 min (1-eye)",       N_star_1m),
        ("Starlight 3e-4 lux, 40 min (1-eye)",      N_star_1s * 2400.0),
        ("Starlight 3e-4 lux, 40 min (2-eye)",      2.0 * N_star_1s * 2400.0),
        ("Bright twilight 3e-3 lux, 40 min (2-eye)", 20.0 * N_star_1s * 2400.0),
    ]:
        dphi_req = 2.0 * np.sqrt(p_var) * eps_beh / np.sqrt(Nph)
        tm = np.sqrt(dphi_req) / (GAMMA_E * 2.4e-9)
        print(f"      {tlab:44s} (N={Nph:.2e}): tau_min >= {tm*1e6:6.2f} us")

    # -------------------------------------------------------------------------
    # 7e. TABLE C: Layer 3 - Relaxation-Constrained Corollaries 1b/3a & Realistic Dipolar Models
    #     vs. Full 1-Hour Two-Eye Lossless Laboratory Light!
    # -------------------------------------------------------------------------
    k_c, g_c = 1e5, 1e6
    k_eff_c = k_c + g_c
    print(f"\n  [7e] TABLE C: Relaxation-Constrained Corollaries 1b/3a (k=1e5 s^-1, gamma_dep=1e6 s^-1, eps=0.20):")
    for label, kind, p1, p2, E_exp, T_exp in weak_list:
        R_ll_2e_1h = 2.0 * (R_ll_2p1_1e if E_exp == 2.1 else R_ll_2p5_1e) * 3600.0
        N_bl100_2e_1h = 2.0 * (bl_rates_2p1[100.0] if E_exp == 2.1 else bl_rates_2p5[100.0]) * 3600.0
        if kind == "mono":
            b_rel = 3.0 * k_c * ((GAMMA_E * (p1 * 1e-9 / np.sqrt(2.0))) ** 2) / (k_eff_c ** 3)
        else:
            b_rel, _, _, _ = cor3a_all_orders_band_bound(k_c, g_c, p1, p2)
        N_rel = 4.0 * p_var * (eps_beh ** 2) / (b_rel ** 2)
        ex_ll = "EXCL" if N_rel > R_ll_2e_1h else "NOT"
        ex_bl = "EXCL" if N_rel > N_bl100_2e_1h else "NOT"
        print(f"    {label:43s}: Cor={b_rel:.2e}, N_RP^min={N_rel:.2e} | "
              f"vs 2-eye 1h lossless({R_ll_2e_1h:.2e}): {ex_ll:4s} ({N_rel/R_ll_2e_1h:.2g}x) | "
              f"vs 2-eye 1h BL100x({N_bl100_2e_1h:.2e}): {ex_bl:4s}")
        if label in (
            "Ultra-weak mono (1.0 nT, Hore 2026)",
            "Leberecht 2022 (75-85 MHz, 0.80 pT RMS)",
            "Engels 2014 std (0.05-5 MHz, 1.0 pT/rtHz)",
            "Engels 2014 black (0.6-3.0 MHz, 0.43 pT)",
        ):
            assert N_rel > R_ll_2e_1h  # Excluded even under lossless 1-hour two-eye laboratory light!

    # Candidate [FAD(N5,N10)-TrpH(N1)] N_RP^min at tau = 1 us and tau = 10 us (eps=0.20) + looseness ratio
    print("  Candidate [FAD(N5,N10)-TrpH(N1)] N_RP^min (eps=0.20) vs. 2-eye 1h lossless (1.15e14):")
    for tau_us, kv in [(1.0, 1e6), (10.0, 1e5)]:
        for dlab in ["FAD(N5,N10)-TrpH(N1) (D=0)", "FAD(N5,N10)-TrpH(N1) (D=-0.4)"]:
            _, m15, m24, meng = realistic_results[(dlab, kv)]
            N15 = 4.0 * p_var * (eps_beh ** 2) / (m15 ** 2)
            N24 = 4.0 * p_var * (eps_beh ** 2) / (m24 ** 2)
            Neng = 4.0 * p_var * (eps_beh ** 2) / (meng ** 2)
            b15_u = 2.0 * (GAMMA_E * (15e-9 / np.sqrt(2.0)) / kv) ** 2
            beng_u = all_orders_band_bound(1.0 / kv, 1.0, 4.95)[0]
            print(f"    tau={tau_us:2.0f} us, {dlab:29s}: 15nT N={N15:.2e} (ceil/sim={b15_u/m15:.0f}x) | "
                  f"2.4nT N={N24:.2e} | Engels 1pT N={Neng:.2e} (ceil/sim={beng_u/meng:.0f}x)")
            if "D=-0.4" in dlab:
                assert N15 > 2.0 * R_ll_2p1_1e * 3600.0 and Neng > 2.0 * R_ll_2p1_1e * 3600.0

    # Magnetite-radical-pair hybrid (Hore 2026 PNAS, B_loc=5 mT, T=313 K avian body temp, R=20-50 nm)
    Ms = 4.8e5          # A/m (Fe3O4)
    K1 = 1.35e4         # J/m^3 (|K1| cubic anisotropy, K1 < 0 => <111> easy axes)
    eta = 0.653e-3      # Pa*s (pure water at 40 C = 313 K lower bound; ~0.7e-3 at 310 K)
    T = 313.15          # K (40 C, Hore 2026 PNAS)
    B_loc = 5e-3        # 5 mT (Hore 2026 PNAS)
    B_pole = (2.0 / 3.0) * MU0 * Ms
    r3_over_R3 = B_loc / B_pole
    R_over_r_pole = r3_over_R3 ** (-1.0 / 3.0)
    R_over_r_eq = (2.0 * r3_over_R3) ** (-1.0 / 3.0)
    B_A = (4.0 / 3.0) * K1 / Ms
    f_FMR = GAMMA_E_HZ_PER_T * B_A
    chi_ext_sd_sph = MU0 * Ms / B_A
    amp_sd_sph_max = 1.0 + 2.0 * B_loc / B_A
    amp_sd_sph_pole = 1.0 + 0.5 * B_loc / B_A
    amp_sd_sph_100MHz = 1.0 + (2.0 * B_loc / B_A) / (1.0 - (100e6 / f_FMR) ** 2)
    amp_soft_sph_pole = 1.0 + 2.0 * r3_over_R3
    amp_soft_sph_max = 1.0 + 6.0 * (B_loc / (MU0 * Ms))  # Equator (R/r = 3.43) with radial B1 perp m0
    dB_mech_1p3 = (Ms * B_loc) / (3.0 * eta * 2.0 * np.pi * 1.315e6)
    dB_mech_75 = (Ms * B_loc) / (3.0 * eta * 2.0 * np.pi * 75e6)
    f_lar_hyb = GAMMA_E_HZ_PER_T * B_loc
    assert amp_sd_sph_100MHz < 1.30 and amp_soft_sph_max < 1.06 and dB_mech_1p3 < 0.16 and f_lar_hyb > 140e6
    print(f"  Magnetite-hybrid (Hore 2026 PNAS, B_loc=5 mT, T=313 K): B_pole={B_pole*1e3:.1f} mT => "
          f"R/r={R_over_r_pole:.2f} (pole) / {R_over_r_eq:.2f} (eq)")
    print(f"    Cubic <111> SD sphere: B_A={B_A*1e3:.2f} mT, f_FMR={f_FMR/1e9:.2f} GHz, chi_ext,SD={chi_ext_sd_sph:.2f} => "
          f"RF amp <= {amp_sd_sph_max:.4f}x (pole <= {amp_sd_sph_pole:.4f}x, 100 MHz <= {amp_sd_sph_100MHz:.4f}x)")
    print(f"    Soft linear sphere (chi->inf): RF amp <= {amp_soft_sph_max:.4f}x (equator radial; pole <= {amp_soft_sph_pole:.4f}x; surface <= 3x); shifted Larmor={f_lar_hyb/1e6:.2f} MHz")
    print(f"    Forced viscous mechanical tilt (untethered, water 40 C): |dB_RF|/B1 <= {dB_mech_1p3:.4f} (1.315 MHz), {dB_mech_75:.4f} (75 MHz)")
    vol_fac = B_loc / (MU0 * Ms)
    for kappa in [2.0, 5.0]:
        ecc = np.sqrt(1.0 - 1.0 / (kappa ** 2))
        N_par = ((1.0 - ecc ** 2) / (2.0 * ecc ** 3)) * (np.log((1.0 + ecc) / (1.0 - ecc)) - 2.0 * ecc)
        N_perp = 0.5 * (1.0 - N_par)
        B_shape = (N_perp - N_par) * MU0 * Ms
        B_eff = B_A + B_shape
        f_fmr_p = GAMMA_E_HZ_PER_T * B_eff
        amp_sd_prolate_max = 1.0 + 2.0 * B_loc / B_eff
        amp_sd_prolate_pole = 1.0 + 0.5 * B_loc / B_eff
        amp_soft_prolate = 1.0 + (1.0 / N_par) * vol_fac
        assert amp_sd_prolate_max < amp_sd_sph_max and amp_soft_prolate < 1.2
        print(f"    Prolate kappa={kappa:.0f}: N_par={N_par:.4f}, N_perp={N_perp:.4f}, B_eff={B_eff*1e3:.1f} mT, f_FMR={f_fmr_p/1e9:.2f} GHz, "
              f"SD RF amp <= {amp_sd_prolate_max:.4f}x (pole <= {amp_sd_prolate_pole:.4f}x; soft chi->inf <= {amp_soft_prolate:.4f}x)")
    for r_nm in [20.0, 30.0, 40.0, 50.0]:
        V = (4.0 / 3.0) * np.pi * (r_nm * 1e-9) ** 3
        tau_B = 3.0 * eta * V / (KB * T)
        f_B = 1.0 / (2.0 * np.pi * tau_B)
        assert f_B < 11e3
        print(f"    r={r_nm:2.0f} nm: m={Ms*V*1e15:.3f} fA*m^2, tau_B={tau_B*1e6:.1f} us, f_B={f_B/1e3:.2f} kHz")

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
