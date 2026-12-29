#!/usr/bin/env python3
"""
Self-contained verification suite for Physics Commons problem PC-004556:
"Existence of a high-pressure low-temperature supersolid phase in dense deuterium"

Reproduces and checks all four quantitative pillars of SOLUTION.md using only
Python 3 stdlib, numpy, and scipy (no network, no external data files).
Digitized datasets from Myung, Hirshberg & Parrinello, PRL 128, 045301 (2022)
(arXiv:2103.13974v4 lossless PNGs) are embedded with exact figure provenance.
"""

from collections import deque
import itertools
import math
import time
import numpy as np
from scipy.optimize import curve_fit
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, spsolve

# =============================================================================
# 0. CODATA 2018 PHYSICAL CONSTANTS & PUBLISHED PARAMETERS (arXiv:2103.13974)
# =============================================================================
HBAR = 1.054571817e-34           # J s
KB = 1.380649e-23                # J / K
EV = 1.602176634e-19             # J
MEV = 1.0e-3 * EV                # J
AMU = 1.66053906660e-27          # kg
ANG = 1.0e-10                    # m
BOHR_A = 0.529177210903          # A
MU_N = 5.0507837461e-27          # J / T (nuclear magneton)
MU_D_OVER_MUN = 0.8574382338     # deuteron magnetic moment / mu_N
MU_D = MU_D_OVER_MUN * MU_N      # J / T
MU_0 = 4.0 * np.pi * 1.0e-7      # T m / A

K_PER_MEV = MEV / KB             # 11.60451812 K / meV
MEV_PER_K = 1.0 / K_PER_MEV

M_D = 2.014101778 * AMU          # deuterium atomic mass (kg)
M_HE4 = 4.002603254 * AMU        # 4He atomic mass (kg)

HBAR2_MD_MEV = (HBAR**2 / (M_D * MEV)) / (ANG**2)     # 2.075446 meV * A^2
HBAR2_MD_K = (HBAR**2 / (M_D * KB)) / (ANG**2)        # 24.084550 K * A^2
HBAR2_HE_MEV = (HBAR**2 / (M_HE4 * MEV)) / (ANG**2)   # 1.044360 meV * A^2
HBAR2_HE_K = (HBAR**2 / (M_HE4 * KB)) / (ANG**2)      # 12.119296 K * A^2

# I4_1/amd Wyckoff 4a sites (conventional body-centered tetragonal cell, 4 atoms)
SITES_4A = np.array([
    [0.0, 0.0, 0.0],
    [0.0, 0.5, 0.25],
    [0.5, 0.5, 0.5],
    [0.5, 0.0, 0.75],
], dtype=float)

# Lattice parameters of I4_1/amd at p = 800 GPa:
# (1) Myung et al. (arXiv:2103.13974v4) vdW-DF2 from Main Fig. 1 (4x4x2 cell, N=128)
#     and Main Fig. 2(b) Bragg peaks q_(200)=11.46 A^-1, q_(101)=6.05 A^-1:
A_MYUNG = 1.0965   # A  (= 4*pi / 11.460)
C_MYUNG = 3.1900   # A  (2c = 6.38 A from Fig. 1b,c; c/a = 2.909)
N_ATOMS = 128      # 4 x 4 x 2 conventional cell
LX_MYUNG, LY_MYUNG, LZ_MYUNG = 4.0 * A_MYUNG, 4.0 * A_MYUNG, 2.0 * C_MYUNG
R_NN_MYUNG = math.sqrt((0.5 * A_MYUNG)**2 + (0.25 * C_MYUNG)**2)  # 0.9678 A

# (2) McMahon & Ceperley (PRB 84, 144515, 2011; arXiv:1106.5526 Table I) PBE at 0.8 TPa:
A_PBE = 2.094 * BOHR_A           # 1.1081 A
C_PBE = 2.769 * A_PBE            # 3.0683 A
R_NN_PBE = math.sqrt((0.5 * A_PBE)**2 + (0.25 * C_PBE)**2)        # 0.9462 A

# Digitized data from arXiv:2103.13974v4 lossless PNGs:
# Main Fig. 3 (figs/rho_s.png): superfluid fraction vs T at p=800 GPa, P=256, N=128
FIG3_RHOS = [
    (0.4, 0.0851, 0.0043),
    (0.5, 0.0867, 0.0133),
    (0.6, 0.0904, 0.0118),
    (0.7, 0.0808, 0.0056),
    (0.8, 0.0558, 0.0058),
    (1.0, 0.0000, 0.0000),
    (1.2, 0.0000, 0.0000),
]

# Main Fig. 2(b) (figs/geo_analysis.png): S(q) Bragg peak heights at T=0.5 K, p=800 GPa
# Caption explicitly states omitted MD peak (*) amplitude is 14.9.
FIG2B_SQ = {
    "q101": (6.05, {"MD": 3.85, "PIMD": 2.50, "PIMDB": 2.51}),
    "q200": (11.46, {"MD": 14.90, "PIMD": 4.63, "PIMDB": 4.62}),
}

# Supp. Fig. 7(a,b) (figs-si/conv-ekin.png, conv-etot.png): T=5 K, p=800 GPa vs P
SUPP_FIG7_P = np.array([64, 80, 100, 130, 160, 180, 200, 240, 280], dtype=float)
SUPP_FIG7_EKIN = np.array([35.23, 41.63, 48.55, 57.09, 64.00, 67.90, 71.36, 77.03, 81.44])
SUPP_FIG7_ETOT = np.array([
    -12.82521, -12.81801, -12.81113, -12.80472, -12.80009,
    -12.79863, -12.79687, -12.79051, -12.79179,
])
SUPP_FIG7_ETOT_INF_LINEAR = -12.7815  # red dashed linear 1/P -> 0 intercept
SUPP_FIG11_ETOT_04K_256 = -12.8566    # figs-si/shuffle_effect_Etot_T_P.png (T=0.4 K, P=256)

# Supp. Fig. 8 (figs-si/rho_s_conv.png): rho_s/rho vs P at T=0.4 K, p=800 GPa
SUPP_FIG8_RHOS_P = [(48, 0.0945), (72, 0.0957), (96, 0.0891), (168, 0.0806), (256, 0.0852)]

# Supp. Fig. 14 (figs-si/permutation_prob.png): N*p_l digitized from cyan bars (N=128)
SUPP_FIG14_NPL = {
    1.0: {1: 96.289, 2: 20.428, 3: 4.121, 4: 1.111, 5: 0.362, 8: 0.205},
    0.8: {1: 72.969, 2: 32.567, 3: 9.117, 4: 4.854, 5: 3.326, 6: 0.751,
          7: 0.715, 8: 1.601, 9: 0.00061, 11: 0.00017},
    0.6: {1: 72.969, 2: 24.065, 3: 11.880, 4: 10.342, 5: 5.791, 6: 0.780,
          7: 0.780, 8: 0.00485, 9: 0.205, 11: 0.00087, 13: 0.00308,
          14: 0.00016, 16: 0.00092},
    0.4: {1: 72.055, 2: 20.687, 3: 17.560, 4: 6.997, 5: 3.368, 6: 2.279,
          7: 2.034, 8: 0.671, 9: 0.144, 10: 0.00145, 11: 0.0360,
          13: 0.112, 14: 0.0112, 16: 0.521},
    0.2: {1: 58.157, 2: 11.880, 3: 9.468, 4: 9.233, 5: 14.353, 6: 6.737,
          7: 5.105, 8: 3.542, 9: 1.839, 10: 0.292, 11: 1.621, 12: 0.800,
          13: 0.311, 14: 0.967, 15: 0.271, 16: 0.897, 17: 0.0114, 18: 0.288,
          19: 0.179, 20: 0.0145, 21: 0.00392, 22: 0.00923, 23: 0.105,
          25: 0.00021, 27: 0.00368, 28: 0.00031, 29: 0.00053, 48: 0.00011},
    0.1: {1: 29.443, 2: 9.003, 3: 7.085, 4: 8.779, 5: 8.347, 6: 5.719,
          7: 5.865, 8: 5.438, 9: 6.909, 10: 3.918, 11: 2.139, 12: 1.749,
          13: 2.585, 14: 2.788, 15: 1.309, 16: 3.123, 17: 2.718, 18: 1.910,
          19: 1.183, 20: 1.503, 21: 1.839, 22: 1.292, 23: 0.852, 24: 0.967,
          25: 1.125, 26: 0.955, 27: 0.874, 28: 1.154, 29: 0.688, 30: 0.630,
          31: 0.733, 32: 0.307, 33: 0.380, 34: 0.179, 35: 0.230, 36: 0.261,
          37: 0.208, 38: 0.233, 39: 0.239, 40: 0.0758, 41: 0.0927, 42: 0.0758,
          43: 0.112, 44: 0.0939, 45: 0.0458, 46: 0.0817, 47: 0.108, 48: 0.271,
          49: 0.0488, 50: 0.0582, 51: 0.0212, 52: 0.0360, 53: 0.0114, 54: 0.0424,
          55: 0.0116, 56: 0.0133, 57: 0.0310, 58: 0.0247, 59: 0.00971, 60: 0.00363,
          61: 0.00492, 62: 0.00217, 63: 0.00565, 64: 0.0284, 65: 0.00511, 66: 0.00262,
          67: 0.00382, 68: 0.00814, 69: 0.00439, 70: 0.00186, 71: 0.00087, 72: 0.00462,
          73: 0.00100, 74: 0.00121, 75: 0.00077, 76: 0.00152, 77: 0.00084, 78: 0.00082,
          79: 0.00074, 80: 0.0294, 81: 0.00037, 82: 0.00024, 83: 0.00062, 84: 0.00255,
          85: 0.00012, 86: 0.00020, 87: 0.00027, 88: 0.00075, 89: 0.00013, 92: 0.00034,
          96: 0.00530, 97: 0.00036, 98: 0.00037, 99: 0.00038, 100: 0.00038,
          101: 0.00011, 104: 0.00102, 108: 0.00026, 109: 0.00034, 110: 0.00031,
          111: 0.00031, 112: 0.00051},
}

# =============================================================================
# PILLAR 1: IMAGINARY-TIME (TROTTER) DISCRETIZATION FAILURE & BARRIER SKIPPING
# =============================================================================
def k_prim_ho_mode(hw_meV, T_K, P):
    """Exact 1D primitive-Trotter harmonic-oscillator kinetic energy (meV)."""
    tau = 1.0 / (P * T_K * MEV_PER_K)
    u = tau * hw_meV
    th = np.arcsinh(0.5 * u)
    coth = np.where(P * th < 50.0, 1.0 / np.tanh(P * th), 1.0)
    return 0.25 * hw_meV * coth / np.sqrt(1.0 + 0.25 * u**2)


def run_pillar1_trotter():
    print("=" * 78)
    print("PILLAR 1: IMAGINARY-TIME (TROTTER) BREAKDOWN & BARRIER-SKIPPING ARTIFACT")
    print("=" * 78)

    # 1A. Two-band acoustic+optical exact primitive-Trotter fit to Supp. Fig. 7(a)
    def model_2band(P, hw_lo, hw_hi):
        return 1.5 * k_prim_ho_mode(hw_lo, 5.0, P) + 1.5 * k_prim_ho_mode(hw_hi, 5.0, P)

    popt, _ = curve_fit(model_2band, SUPP_FIG7_P, SUPP_FIG7_EKIN,
                        p0=[60.0, 210.0], bounds=([20.0, 100.0], [200.0, 350.0]))
    hw_lo, hw_hi = float(popt[0]), float(popt[1])
    k_inf = 0.375 * (hw_lo + hw_hi)
    rms = float(np.sqrt(np.mean((SUPP_FIG7_EKIN - model_2band(SUPP_FIG7_P, hw_lo, hw_hi))**2)))
    u1d_2b = math.sqrt(0.5 * (HBAR2_MD_MEV / (2.0 * hw_lo) + HBAR2_MD_MEV / (2.0 * hw_hi)))

    print(f"[1A] 2-band harmonic primitive-Trotter fit to Supp. Fig. 7a (T=5 K, 9 points):")
    print(f"     hw_lo = {hw_lo:.2f} meV ({hw_lo*K_PER_MEV:.1f} K), hw_hi = {hw_hi:.2f} meV ({hw_hi*K_PER_MEV:.1f} K)")
    print(f"     Mean hw = {0.5*(hw_lo+hw_hi):.2f} meV, K_inf = {k_inf:.2f} meV/atom, RMS = {rms:.3f} meV")
    print(f"     Implied P->inf harmonic u_1D_rms = {u1d_2b:.4f} A (3D = {math.sqrt(3)*u1d_2b:.4f} A)")
    assert rms < 0.1, f"Unexpectedly large fit RMS: {rms}"
    assert 55.0 < hw_lo < 66.0 and 200.0 < hw_hi < 220.0

    def find_P_req(T_K, frac_target):
        lo, hi = 10.0, 1.0e6
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            val = (1.5 * k_prim_ho_mode(hw_lo, T_K, mid) + 1.5 * k_prim_ho_mode(hw_hi, T_K, mid)) / k_inf
            if val < frac_target:
                lo = mid
            else:
                hi = mid
        return hi

    print("     ZPE recovery at P=256 and required beads for 95%/99% convergence:")
    zpe_fracs = {}
    for T in [5.0, 1.0, 0.8, 0.6, 0.5, 0.4, 0.2, 0.1]:
        k256 = float(1.5 * k_prim_ho_mode(hw_lo, T, 256) + 1.5 * k_prim_ho_mode(hw_hi, T, 256))
        frac = k256 / k_inf
        zpe_fracs[T] = frac
        p95, p99 = find_P_req(T, 0.95), find_P_req(T, 0.99)
        sig_bead = math.sqrt(HBAR2_MD_K / (256.0 * T))
        print(f"       T={T:4.1f} K: K_256={k256:6.2f} meV ({100*frac:5.1f}%), sig_bead={sig_bead:.3f} A, "
              f"P_95%={p95:7.0f}, P_99%={p99:7.0f}")
    assert 0.10 < zpe_fracs[0.4] < 0.16, "Expected ~12.8% ZPE recovery at 0.4 K, P=256"
    assert zpe_fracs[0.1] < 0.04, "Expected ~3.3% ZPE recovery at 0.1 K, P=256"

    # Cross-check Supp. Fig. 11 energy deficit at T=0.4 K, P=256
    slope_et, int_et = np.polyfit(SUPP_FIG7_EKIN, SUPP_FIG7_ETOT, 1)
    et_inf_2b = slope_et * k_inf + int_et
    deficit_vs_myung_lin = (SUPP_FIG7_ETOT_INF_LINEAR - SUPP_FIG11_ETOT_04K_256) * 1000.0
    deficit_vs_2b = (et_inf_2b - SUPP_FIG11_ETOT_04K_256) * 1000.0
    print(f"     Supp. Fig. 11 E_tot(0.4 K, P=256) = {SUPP_FIG11_ETOT_04K_256:.4f} eV/atom vs "
          f"Supp. Fig. 7b P->inf intercept {SUPP_FIG7_ETOT_INF_LINEAR:.4f} eV/atom:")
    print(f"     Observed energy deficit = {deficit_vs_myung_lin:.1f} meV/atom ({deficit_vs_myung_lin*K_PER_MEV:.0f} K/atom); "
          f"vs 2-band P->inf = {deficit_vs_2b:.1f} meV/atom ({deficit_vs_2b*K_PER_MEV:.0f} K/atom)")
    assert deficit_vs_myung_lin > 70.0

    # 1B. Exact 1D discrete-Trotter vs continuum Bloch transfer matrix on V(x)=(Vb/2)(1-cos(2pi x/a))
    def exact_continuum_1d(Vb_meV, a_A, hbar2_m, Npw=41):
        ns = np.arange(-(Npw // 2), Npw // 2 + 1)
        G = 2.0 * np.pi * ns / a_A
        def e0(k):
            H = np.diag(0.5 * hbar2_m * (k + G)**2 + 0.5 * Vb_meV)
            for i in range(len(ns) - 1):
                H[i, i + 1] = H[i + 1, i] = -0.25 * Vb_meV
            return float(np.linalg.eigvalsh(H)[0])
        dk = 1.0e-3 / a_A
        E0, Ep = e0(0.0), e0(dk)
        return E0, 2.0 * (Ep - E0) / (dk**2 * hbar2_m)

    def exact_trotter_1d(Vb_meV, a_A, hbar2_m, T_K, P, Nx=64):
        tau = 1.0 / (P * T_K * MEV_PER_K)
        xs = np.linspace(0.0, a_A, Nx, endpoint=False)
        dx = a_A / Nx
        V = 0.5 * Vb_meV * (1.0 - np.cos(2.0 * np.pi * xs / a_A))
        sig_b = math.sqrt(hbar2_m * tau)
        nmax = max(3, int(math.ceil(6.0 * sig_b / a_A)) + 1)
        X1, X2 = xs[:, None], xs[None, :]
        pref = dx / math.sqrt(2.0 * np.pi * hbar2_m * tau)
        ev = np.exp(-0.5 * tau * V)
        ev_mat = ev[:, None] * ev[None, :]
        def lmax(k):
            K = np.zeros((Nx, Nx), dtype=np.complex128)
            for n in range(-nmax, nmax + 1):
                diff = X1 - X2 + n * a_A
                K += np.exp(-diff**2 / (2.0 * hbar2_m * tau) - 1j * k * diff)
            K *= pref * ev_mat
            return float(np.linalg.eigvalsh(K)[-1])
        dk = 1.0e-3 / a_A
        E0 = -math.log(lmax(0.0)) / tau
        Ep = -math.log(lmax(dk)) / tau
        return E0, 2.0 * (Ep - E0) / (dk**2 * hbar2_m)

    # Mean-phonon barrier Vb = (hw^2 a^2) / (2 pi^2 hbar^2/mD) for hw = 139 meV -> 445 meV
    E0_c445, fs_c445 = exact_continuum_1d(445.0, R_NN_MYUNG, HBAR2_MD_MEV)
    E0_c280, fs_c280 = exact_continuum_1d(280.0, R_NN_MYUNG, HBAR2_MD_MEV)
    print(f"\n[1B] 1D periodic discrete-Trotter vs continuum Bloch transfer matrix (a = r_NN = {R_NN_MYUNG:.4f} A):")
    print(f"     Vb=445 meV continuum (P=inf): E0={E0_c445:.3f} meV, f_s = m_D/m* = {fs_c445:.4e}")
    print(f"     Vb=280 meV continuum (P=inf): E0={E0_c280:.3f} meV, f_s = m_D/m* = {fs_c280:.4e}")
    print("     False-plateau sweep at T=0.4 K (matching Supp. Fig. 8 P=48..256, then collapse at P>=512):")
    fs_445_map = {}
    for P in [48, 72, 96, 168, 256, 512, 1024, 2048, 4096, 8192]:
        e445, f445 = exact_trotter_1d(445.0, R_NN_MYUNG, HBAR2_MD_MEV, 0.4, P)
        e280, f280 = exact_trotter_1d(280.0, R_NN_MYUNG, HBAR2_MD_MEV, 0.4, P)
        fs_445_map[P] = f445
        print(f"       P={P:4d} (PT={0.4*P:6.1f} K): Vb=445 f_s={f445:.4e} (x{f445/fs_c445:7.1f}) | "
              f"Vb=280 f_s={f280:.4e} (x{f280/fs_c280:6.1f})")
    assert fs_445_map[256] / fs_c445 > 800.0
    assert abs(fs_445_map[8192] / fs_c445 - 1.0) < 0.03

    # Exact T_art(P) proportional to 1/P check: f_s(T=0.8 K, P=256) == f_s(T=0.4 K, P=512)
    _, fs_08_256 = exact_trotter_1d(445.0, R_NN_MYUNG, HBAR2_MD_MEV, 0.8, 256)
    assert abs(fs_08_256 - fs_445_map[512]) < 1.0e-12
    print(f"     Exact P*T scaling verified: f_s(0.8 K, P=256) = {fs_08_256:.6f} == f_s(0.4 K, P=512) = {fs_445_map[512]:.6f}")

    # 1C. Exact 2-particle pair-exchange ring (deuterium 800 GPa & hcp 4He 5.5 MPa)
    def pair_exchange_ring(V_exch_meV, r_nn, hbar2_m, T_K, P, m_max=60):
        """
        Exact continuum (Fourier diagonalization + Mathieu WKB asymptotic check)
        vs exact discrete primitive-Trotter transfer operator in Fourier basis
        K_P = exp(-tau T/2) exp(-tau V) exp(-tau T/2) on [0, 2*pi).
        """
        hbar2_I = 2.0 * hbar2_m / (r_nn**2)
        def diag_sec(ms):
            H = np.diag(0.5 * hbar2_I * ms**2 + 0.5 * V_exch_meV)
            for i in range(len(ms) - 1):
                H[i, i + 1] = H[i + 1, i] = -0.25 * V_exch_meV
            return np.linalg.eigvalsh(H)
        ms_e = np.arange(-m_max, m_max + 1, 2)
        ms_o = np.arange(-m_max + 1, m_max, 2)
        ev_e = diag_sec(ms_e)
        ev_o = diag_sec(ms_o)
        J2_c = (ev_o[0] - ev_e[0]) * K_PER_MEV
        # Exact Mathieu asymptotic WKB splitting (cross-check when J2_c/E0 approaches eps_mach):
        q = V_exch_meV / (2.0 * hbar2_I)
        J2_wkb = ((hbar2_I / 2.0) * (32.0 * math.sqrt(2.0) / math.sqrt(math.pi))
                  * (q**0.75) * math.exp(-4.0 * math.sqrt(q))
                  * (1.0 - 7.0 / (32.0 * math.sqrt(q))) * K_PER_MEV)
        beta = 1.0 / (T_K * MEV_PER_K)
        e0 = min(ev_e[0], ev_o[0])
        Ze = np.sum(np.exp(-beta * (ev_e - e0)))
        Zo = np.sum(np.exp(-beta * (ev_o - e0)))
        p2_c = ((Ze - Zo) / (Ze + Zo)) / (1.0 + (Ze - Zo) / (Ze + Zo))

        tau = beta / P
        Ngrid = 256
        ths = np.linspace(0.0, 2.0 * np.pi, Ngrid, endpoint=False)
        eV = np.exp(-tau * 0.5 * V_exch_meV * (1.0 - np.cos(2.0 * ths)))
        c_fft = np.fft.fft(eV) / Ngrid

        def transfer_eigs(ms):
            diff = ms[:, None] - ms[None, :]
            M = np.real(c_fft[diff % Ngrid])
            t_half = np.exp(-0.25 * tau * hbar2_I * ms**2)
            K = (t_half[:, None] * M) * t_half[None, :]
            return np.linalg.eigvalsh(K)

        we = transfer_eigs(ms_e)
        wo = transfer_eigs(ms_o)
        wmax = max(we[-1], wo[-1])
        Zpe = np.sum((we[we > 0] / wmax)**P)
        Zpo = np.sum((wo[wo > 0] / wmax)**P)
        Rd = (Zpe - Zpo) / (Zpe + Zpo)
        p2_d = Rd / (1.0 + Rd)
        J2_d = -(math.log(wo[-1]) - math.log(we[-1])) / tau * K_PER_MEV
        return J2_c, J2_wkb, p2_c, J2_d, p2_d

    print("\n[1C] 2-particle pair-exchange ring model at T=0.4 K (deuterium, r_NN=0.9678 A):")
    for Vex in [280.0, 445.0, 560.0]:
        jc, jwkb, pc, jd256, pd256 = pair_exchange_ring(Vex, R_NN_MYUNG, HBAR2_MD_MEV, 0.4, 256)
        _, _, _, jd4096, _ = pair_exchange_ring(Vex, R_NN_MYUNG, HBAR2_MD_MEV, 0.4, 4096)
        # Use WKB cross-check only for sanity; exact jc has full precision for 280 & 445 meV
        jref = jc if Vex < 500.0 else jwkb
        print(f"     V_exch={Vex:.0f} meV: cont J2={jc:.3e} K (WKB={jwkb:.3e} K, p2={pc:.3e}) | "
              f"P=256 J2={jd256:.3e} K (p2={pd256:.3e}, x{jd256/jref:.2e}) | "
              f"P=4096 x{jd4096/jref:.3f}")
        assert abs(jc / jwkb - 1.0) < (0.01 if Vex < 500.0 else 0.15)
        assert jd256 / jref > 1.0e4
        if Vex == 280.0:
            _, _, _, jd8192, _ = pair_exchange_ring(Vex, R_NN_MYUNG, HBAR2_MD_MEV, 0.4, 8192)
            assert abs(jd8192 / jc - 1.0) < 0.01
        elif Vex == 445.0:
            assert abs(jd4096 / jc - 1.0) < 0.08

    # hcp 4He control benchmark diagnostic (Supp. Fig. 13b: 5.5 MPa, T=0.1 K, P=64)
    dS_he_1link = (64.0 * 0.1 / (2.0 * HBAR2_HE_K)) * (3.55**2)
    print(f"     hcp 4He benchmark (5.5 MPa, T=0.1 K, P=64, r_NN~3.55 A): "
          f"1-link jump dS = {dS_he_1link:.2f}, exp(-dS) = {math.exp(-dS_he_1link):.3e} (cf. Supp. Fig. 13b p2 ~ 3e-2)")
    assert 3.0 < dS_he_1link < 3.7
    return u1d_2b


# =============================================================================
# PILLAR 2: EXACT 3D LEGGETT (1970, 1998) BOUNDS & 3D NON-GAUSSIAN BLOCH TEST
# =============================================================================
def eval_rho_sep(xs, ys, zs, a, c, sigma_xy, sigma_z):
    """Fast vectorized separable evaluation of periodic Gaussian crystal density on I4_1/amd."""
    rho = np.zeros((len(xs), len(ys), len(zs)), dtype=float)
    for sf in SITES_4A:
        sx, sy, sz = sf[0] * a, sf[1] * a, sf[2] * c
        ex = sum(np.exp(-0.5 * ((xs - (sx + ix * a)) / sigma_xy)**2) for ix in range(-2, 3))
        ey = sum(np.exp(-0.5 * ((ys - (sy + iy * a)) / sigma_xy)**2) for iy in range(-2, 3))
        ez = sum(np.exp(-0.5 * ((zs - (sz + iz * c)) / sigma_z)**2) for iz in range(-1, 2))
        rho += ex[:, None, None] * ey[None, :, None] * ez[None, None, :]
    return rho


def leggett_3d_pde_and_certified_H1(a, c, sigma_xy, sigma_z, nx=20, ny=20, nz=40):
    """
    Computes:
      (1) Leggett (1970) 1D planar-averaged upper bounds L70_x, L70_z;
      (2) Finite-volume 3D Leggett (1998) PDE values L98_pde_x, L98_pde_z;
      (3) Mathematically certified H^1_per(Omega) upper bounds L98_cert_x, L98_cert_z
          by evaluating the exact continuous Q1-trilinear trial field via 2x2x2
          Gauss-Legendre quadrature per voxel.
    """
    hx, hy, hz = a / nx, a / ny, c / nz
    xs = np.linspace(0.0, a, nx, endpoint=False)
    ys = np.linspace(0.0, a, ny, endpoint=False)
    zs = np.linspace(0.0, c, nz, endpoint=False)

    rho_n = eval_rho_sep(xs, ys, zs, a, c, sigma_xy, sigma_z)
    mean_rho = float(np.mean(rho_n))
    rho_n /= mean_rho
    L70_x = float(1.0 / np.mean(1.0 / np.mean(rho_n, axis=(1, 2))))
    L70_z = float(1.0 / np.mean(1.0 / np.mean(rho_n, axis=(0, 1))))

    rx = eval_rho_sep(xs + 0.5 * hx, ys, zs, a, c, sigma_xy, sigma_z) / mean_rho
    ry = eval_rho_sep(xs, ys + 0.5 * hy, zs, a, c, sigma_xy, sigma_z) / mean_rho
    rz = eval_rho_sep(xs, ys, zs + 0.5 * hz, a, c, sigma_xy, sigma_z) / mean_rho

    N = nx * ny * nz
    I, J, K = np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing="ij")
    p = ((I * ny + J) * nz + K).ravel()
    px = ((((I + 1) % nx) * ny + J) * nz + K).ravel()
    py = ((I * ny + ((J + 1) % ny)) * nz + K).ravel()
    pz = ((I * ny + J) * nz + ((K + 1) % nz)).ravel()
    wx, wy, wz = (rx / (hx * hx)).ravel(), (ry / (hy * hy)).ravel(), (rz / (hz * hz)).ravel()

    rows = np.concatenate([p, px, p, py, p, pz, np.arange(N)])
    cols = np.concatenate([px, p, py, p, pz, p, np.arange(N)])
    diag = np.zeros(N)
    np.add.at(diag, p, wx + wy + wz)
    np.add.at(diag, px, wx)
    np.add.at(diag, py, wy)
    np.add.at(diag, pz, wz)
    vals = np.concatenate([-wx, -wx, -wy, -wy, -wz, -wz, diag])
    A = csr_matrix((vals, (rows, cols)), shape=(N, N)).tolil()
    A[0, :] = 0.0
    A[0, 0] = 1.0
    A = A.tocsr()

    bx = np.zeros(N)
    np.add.at(bx, p, wx * hx)
    np.add.at(bx, px, -wx * hx)
    bx[0] = 0.0
    bz = np.zeros(N)
    np.add.at(bz, p, wz * hz)
    np.add.at(bz, pz, -wz * hz)
    bz[0] = 0.0

    ux = spsolve(A, bx)
    uz = spsolve(A, bz)

    pde_x = float(np.mean(
        rx.ravel() * ((ux[px] - ux[p]) / hx + 1.0)**2
        + ry.ravel() * ((ux[py] - ux[p]) / hy)**2
        + rz.ravel() * ((ux[pz] - ux[p]) / hz)**2
    ))
    pde_z = float(np.mean(
        rx.ravel() * ((uz[px] - uz[p]) / hx)**2
        + ry.ravel() * ((uz[py] - uz[p]) / hy)**2
        + rz.ravel() * ((uz[pz] - uz[p]) / hz + 1.0)**2
    ))

    # Certified H^1_per Q1-trilinear variational evaluation (2x2x2 Gauss-Legendre per voxel)
    gl_pts = (0.5 - 0.5 / math.sqrt(3.0), 0.5 + 0.5 / math.sqrt(3.0))

    def q1_eval(u_grid, dir_axis):
        u000 = u_grid
        u100 = np.roll(u_grid, -1, axis=0)
        u010 = np.roll(u_grid, -1, axis=1)
        u110 = np.roll(u100, -1, axis=1)
        u001 = np.roll(u_grid, -1, axis=2)
        u101 = np.roll(u100, -1, axis=2)
        u011 = np.roll(u010, -1, axis=2)
        u111 = np.roll(u110, -1, axis=2)
        num, den = 0.0, 0.0
        for xi in gl_pts:
            for eta in gl_pts:
                for zeta in gl_pts:
                    rq = eval_rho_sep(xs + xi * hx, ys + eta * hy, zs + zeta * hz, a, c, sigma_xy, sigma_z)
                    dux = ((1 - eta) * (1 - zeta) * (u100 - u000) + eta * (1 - zeta) * (u110 - u010)
                           + (1 - eta) * zeta * (u101 - u001) + eta * zeta * (u111 - u011)) / hx
                    duy = ((1 - xi) * (1 - zeta) * (u010 - u000) + xi * (1 - zeta) * (u110 - u100)
                           + (1 - xi) * zeta * (u011 - u001) + xi * zeta * (u111 - u101)) / hy
                    duz = ((1 - xi) * (1 - eta) * (u001 - u000) + xi * (1 - eta) * (u101 - u100)
                           + (1 - xi) * eta * (u011 - u010) + xi * eta * (u111 - u110)) / hz
                    if dir_axis == 0:
                        dux = dux + 1.0
                    else:
                        duz = duz + 1.0
                    num += float(np.sum(rq * (dux**2 + duy**2 + duz**2)))
                    den += float(np.sum(rq))
        return num / den

    cert_x = q1_eval(ux.reshape((nx, ny, nz)), 0)
    cert_z = q1_eval(uz.reshape((nx, ny, nz)), 2)
    return L70_x, L70_z, pde_x, pde_z, cert_x, cert_z


def solve_3d_nongaussian_bloch(V_int_meV, w_A, n_xy=6, n_z=17):
    """3D plane-wave Bloch diagonalization on I4_1/amd (non-Gaussian WKB tails)."""
    a, c = A_MYUNG, C_MYUNG
    gmax2 = (2.0 * np.pi * n_xy / a)**2 * 1.01
    G_int = np.array([
        (h, k, l)
        for h in range(-n_xy, n_xy + 1)
        for k in range(-n_xy, n_xy + 1)
        for l in range(-n_z, n_z + 1)
        if (h + k + l) % 2 == 0
        and (2 * np.pi * h / a)**2 + (2 * np.pi * k / a)**2 + (2 * np.pi * l / c)**2 <= gmax2
    ])
    nb = len(G_int)
    G_vec = np.column_stack([2 * np.pi * G_int[:, 0] / a, 2 * np.pi * G_int[:, 1] / a, 2 * np.pi * G_int[:, 2] / c])

    def eval_V_raw(pt):
        val = 0.0
        for sf in SITES_4A:
            sx, sy, sz = sf[0] * a, sf[1] * a, sf[2] * c
            for ix in range(-3, 4):
                for iy in range(-3, 4):
                    for iz in range(-2, 3):
                        r2 = (pt[0] - (sx + ix * a))**2 + (pt[1] - (sy + iy * a))**2 + (pt[2] - (sz + iz * c))**2
                        val -= math.exp(-0.5 * r2 / (w_A**2))
        return val

    v4a, v4b = eval_V_raw([0.0, 0.0, 0.0]), eval_V_raw([0.0, 0.0, 0.5 * c])
    scale = V_int_meV / (v4b - v4a)
    dh = G_int[:, None, 0] - G_int[None, :, 0]
    dk = G_int[:, None, 1] - G_int[None, :, 1]
    dl = G_int[:, None, 2] - G_int[None, :, 2]
    dG2 = (2 * np.pi * dh / a)**2 + (2 * np.pi * dk / a)**2 + (2 * np.pi * dl / c)**2
    F_mat = sum(0.25 * np.exp(-2j * np.pi * (dh * sf[0] + dk * sf[1] + dl * sf[2])) for sf in SITES_4A)
    V_mat = (-scale * (4.0 / (a * a * c)) * ((2 * np.pi * w_A * w_A)**1.5)) * F_mat * np.exp(-0.5 * dG2 * w_A**2)
    V_mat += np.eye(nb) * (-scale * v4a)

    def gs(kvec):
        kG = G_vec + kvec[None, :]
        H = V_mat + np.diag(0.5 * HBAR2_MD_MEV * np.sum(kG**2, axis=1))
        vals, vecs = eigsh(H, k=1, which="SA", tol=1e-11)
        return float(vals[0]), vecs[:, 0]

    E0, psi0 = gs(np.zeros(3))
    dkv = 2.0e-3
    Ex, _ = gs(np.array([dkv, 0.0, 0.0]))
    Ez, _ = gs(np.array([0.0, 0.0, dkv]))
    fs_x = 2.0 * (Ex - E0) / (dkv**2 * HBAR2_MD_MEV)
    fs_z = 2.0 * (Ez - E0) / (dkv**2 * HBAR2_MD_MEV)
    T_exp = float(np.sum(np.abs(psi0)**2 * 0.5 * HBAR2_MD_MEV * np.sum(G_vec**2, axis=1)))
    idx_map = {tuple(g): i for i, g in enumerate(G_int)}
    rho_200 = sum(np.conj(psi0[i]) * psi0[idx_map[(h + 2, k, l)]]
                  for i, (h, k, l) in enumerate(G_int) if (h + 2, k, l) in idx_map)
    dw200 = float(np.abs(rho_200)**2)
    return nb, E0, T_exp, dw200, fs_x, fs_z


def run_pillar2_leggett(u1d_2b):
    print("\n" + "=" * 78)
    print("PILLAR 2: 3D LEGGETT (1970, 1998) BOUNDS & NON-GAUSSIAN BLOCH MODEL")
    print("=" * 78)

    # Extract Debye-Waller widths directly from Main Fig. 2(b)
    q200, s200 = FIG2B_SQ["q200"]
    q101, s101 = FIG2B_SQ["q101"]
    sig_200 = math.sqrt(-math.log(s200["PIMD"] / s200["MD"])) / q200
    sig_101 = math.sqrt(-math.log(s101["PIMD"] / s101["MD"])) / q101
    pimdb_ratio_200 = s200["PIMDB"] / s200["PIMD"]
    pimdb_ratio_101 = s101["PIMDB"] / s101["PIMD"]
    print(f"[2A] Main Fig. 2(b) Bragg peak audit:")
    print(f"     q_(200)={q200:.2f} A^-1: S_MD={s200['MD']:.2f}, S_PIMD={s200['PIMD']:.2f}, S_PIMDB={s200['PIMDB']:.2f} "
          f"(ratio={pimdb_ratio_200:.4f}) -> sigma_1D = {sig_200:.4f} A (3D/r_NN = {math.sqrt(3)*sig_200/R_NN_MYUNG:.3f})")
    print(f"     q_(101)={q101:.2f} A^-1: S_MD={s101['MD']:.2f}, S_PIMD={s101['PIMD']:.2f}, S_PIMDB={s101['PIMDB']:.2f} "
          f"(ratio={pimdb_ratio_101:.4f}) -> sigma_1D = {sig_101:.4f} A")
    # Uniform delocalized condensate floor c=0.0851 would suppress S(G) by (1-c)^2 = 0.837 (-16.3%)
    c_claim = FIG3_RHOS[0][1]
    drop_expected = 1.0 - (1.0 - c_claim)**2
    print(f"     An 8.51% uniform background requires -{100*drop_expected:.1f}% Bragg peak drop; observed: {100*(pimdb_ratio_200-1.0):+.2f}%.")
    assert abs(pimdb_ratio_200 - 1.0) < 0.005

    print("\n[2B] 3D Leggett (1998) PDE & certified H^1_per Q1-trilinear upper bounds:")
    cases = [
        ("vdW-DF2, sig=0.0860 A (mean phonon)", A_MYUNG, C_MYUNG, 0.0860, 0.0860),
        (f"vdW-DF2, sig={sig_200:.4f} A (S(200) DW)", A_MYUNG, C_MYUNG, sig_200, sig_200),
        (f"vdW-DF2, sig={u1d_2b:.4f} A (2-band P->inf)", A_MYUNG, C_MYUNG, u1d_2b, u1d_2b),
        (f"vdW-DF2, sig={sig_101:.4f} A (S(101) DW)", A_MYUNG, C_MYUNG, sig_101, sig_101),
        (f"vdW-DF2, aniso sig_xy={sig_200:.4f}, sig_z=0.14", A_MYUNG, C_MYUNG, sig_200, 0.1400),
        (f"PBE 800 GPa (1106.5526), sig={sig_200:.4f} A", A_PBE, C_PBE, sig_200, sig_200),
    ]
    for label, a_, c_, sxy, sz in cases:
        l70x, l70z, px, pz, cx, cz = leggett_3d_pde_and_certified_H1(a_, c_, sxy, sz, 20, 20, 40)
        p_iso = (2.0 * px + pz) / 3.0
        c_iso = (2.0 * cx + cz) / 3.0
        print(f"     {label:40s}: L70_z={l70z:.3e} | PDE_iso={p_iso:.3e} | CERT_H1_iso<={c_iso:.3e} (x{c_claim/c_iso:6.1f} < 0.0851)")
        assert c_iso >= p_iso  # Q1-trilinear variational energy >= midpoint PDE approximation
        assert c_iso < 0.02    # Every case far below 0.0851

    # 2C. 3D non-Gaussian plane-wave Bloch crystal calibrated to DW(200) ~ 0.311
    nb, E0, Texp, dw200, fsx, fsz = solve_3d_nongaussian_bloch(647.0, 0.28, n_xy=6, n_z=17)
    fs_iso_bloch = (2.0 * fsx + fsz) / 3.0
    print(f"\n[2C] 3D non-Gaussian I4_1/amd Bloch crystal (V_int=647 meV, w=0.28 A, nb={nb} PWs):")
    print(f"     E0={E0:.2f} meV, <T>={Texp:.2f} meV, DW(200)={dw200:.4f} (Fig 2b: {s200['PIMD']/s200['MD']:.4f})")
    print(f"     f_s^(x) = {fsx:.4e}, f_s^(z) = {fsz:.4e}, f_s^iso = {fs_iso_bloch:.4e} ({c_claim/fs_iso_bloch:.1f}x below 0.0851)")
    assert fs_iso_bloch < 0.003


# =============================================================================
# PILLAR 3: CYCLE-LENGTH vs WINDING-NUMBER AUDIT & MIC-PBC CRITERION
# =============================================================================
def run_pillar3_winding_mic():
    print("\n" + "=" * 78)
    print("PILLAR 3: CYCLE-LENGTH vs WINDING-NUMBER CONTRADICTION & MIC-PBC AUDIT")
    print("=" * 78)

    # 3A. Exact graph shortest winding lengths in Myung et al.'s 4x4x2 supercell (N=128)
    def build_offsets(r_cut):
        offsets = {s: [] for s in range(4)}
        for s1 in range(4):
            p1 = SITES_4A[s1] * np.array([A_MYUNG, A_MYUNG, C_MYUNG])
            for ix in range(-2, 3):
                for iy in range(-2, 3):
                    for iz in range(-2, 3):
                        for s2 in range(4):
                            if ix == 0 and iy == 0 and iz == 0 and s1 == s2:
                                continue
                            p2 = (SITES_4A[s2] + np.array([ix, iy, iz])) * np.array([A_MYUNG, A_MYUNG, C_MYUNG])
                            if np.linalg.norm(p2 - p1) < r_cut:
                                offsets[s1].append((ix, iy, iz, s2))
        return offsets

    nn_off = build_offsets(1.02)   # z = 4 (r_NN = 0.968 A)
    nn2_off = build_offsets(1.15)  # z = 8 (r_NN + r_2NN = 1.097 A)
    assert all(len(nn_off[s]) == 4 for s in range(4))
    assert all(len(nn2_off[s]) == 8 for s in range(4))

    def shortest_winding(offsets, Lc=(4, 4, 2)):
        q = deque([((0, 0, 0, 0), 0)])
        dist = {(0, 0, 0, 0): 0}
        targets = {"x": (Lc[0], 0, 0, 0), "z": (0, 0, Lc[2], 0)}
        found = {}
        while q and len(found) < 2:
            node, d = q.popleft()
            for k, t in targets.items():
                if node == t and k not in found:
                    found[k] = d
            if d >= 10:
                continue
            ix, iy, iz, s = node
            for dx, dy, dz, s2 in offsets[s]:
                nxt = (ix + dx, iy + dy, iz + dz, s2)
                if nxt not in dist:
                    dist[nxt] = d + 1
                    q.append((nxt, d + 1))
        return found

    sw_nn = shortest_winding(nn_off)
    sw_nn2 = shortest_winding(nn2_off)
    print(f"[3A] Shortest winding cycle lengths in 4x4x2 supercell (N=128):")
    print(f"     NN graph (z=4, r_NN=0.968 A): l_min_x = {sw_nn['x']}, l_min_z = {sw_nn['z']}")
    print(f"     NN+2NN graph (z=8, r_2NN=1.097 A): l_min_x = {sw_nn2['x']}, l_min_z = {sw_nn2['z']}")
    assert sw_nn == {"x": 8, "z": 8} and sw_nn2 == {"x": 4, "z": 8}

    # 3B. Direct contradiction between Main Fig. 3 (rho_s) and Supp. Fig. 14 (exact p_l)
    fig3_map = {t: rs for t, rs, _ in FIG3_RHOS}
    print("\n[3B] Main Fig. 3 (Algorithm 1 rho_s) vs exact unbiased-cycle upper bounds from Supp. Fig. 14:")
    print(f"     {'T(K)':>4s} {'lam_D(A)':>8s} {'rho_s(F3)':>9s} {'Req W_eff^2':>11s} "
          f"{'xi_l':>6s} {'E[c>=4]':>8s} {'E[c>=8]':>8s} {'UB_NN(>=8)':>11s} {'UB_2NN(>=4)':>11s}")
    for T in [1.0, 0.8, 0.6, 0.4, 0.2, 0.1]:
        raw = SUPP_FIG14_NPL[T]
        tot = sum(raw.values())
        pd = {l: v / tot for l, v in raw.items()}  # exact normalized p_l
        lam_D = math.sqrt(2.0 * np.pi * HBAR2_MD_K / T)
        pref_x = (2.0 * np.pi / (3.0 * N_ATOMS)) * (LX_MYUNG / lam_D)**2
        pref_z = (2.0 * np.pi / (3.0 * N_ATOMS)) * (LZ_MYUNG / lam_D)**2
        ec4 = sum(N_ATOMS * v / l for l, v in pd.items() if l >= 4)
        ec8 = sum(N_ATOMS * v / l for l, v in pd.items() if l >= 8)
        # Unbiased-cycle (E[w_a w_b]=0 for a!=b) exact upper bound summing all 3 axes:
        # NN graph (l_min=8 on all axes): max prefactor pref_z
        ub_nn = pref_z * sum((N_ATOMS * v / l) * ((l // 8)**2) for l, v in pd.items() if l >= 8)
        # NN+2NN graph (l_min=4 on x,y -> pref_x; l_min=8 on z -> pref_z):
        # conservatively take max(pref_x*(l//4)^2, pref_z*(l//8)^2) per cycle!
        ub_2nn = sum((N_ATOMS * v / l) * max(pref_x * ((l // 4)**2), pref_z * ((l // 8)**2))
                     for l, v in pd.items() if l >= 4)
        # Exponential decay length xi_l fit on N*p_l > 1e-3
        fl = np.array([l for l, v in sorted(raw.items()) if v > 1e-3], dtype=float)
        fy = np.array([math.log(raw[int(l)]) for l in fl])
        slope, _ = np.polyfit(fl, fy, 1)
        xi_l = -1.0 / slope
        if T in fig3_map:
            rs = fig3_map[T]
            req = rs / pref_x
            print(f"     {T:4.1f} {lam_D:8.2f} {rs:9.4f} {req:11.2f} {xi_l:6.2f} {ec4:8.2f} {ec8:8.3f} {ub_nn:11.5f} {ub_2nn:11.5f}")
            if T in (0.4, 0.6, 0.8):
                assert rs / ub_nn > 75.0
                assert rs / ub_2nn > 10.0
        else:
            print(f"     {T:4.1f} {lam_D:8.2f} {'(n/a)':>9s} {'(n/a)':>11s} {xi_l:6.2f} {ec4:8.2f} {ec8:8.3f} {ub_nn:11.5f} {ub_2nn:11.5f}")

    # 3C. MIC-PBC breakdown criterion (Higer, Feldman & Hirshberg 2025, arXiv:2501.17618)
    print("\n[3C] MIC-PBC discarded winding weight 1 - Pr(w*) (arXiv:2501.17618, L_x = 4.386 A):")
    for T, P in [(0.4, 48), (0.4, 72), (0.4, 256), (0.2, 256), (0.1, 256)]:
        alpha_s = (P * T) / (2.0 * HBAR2_MD_K)
        def p_disc(dx):
            ws = np.arange(-5, 6)
            w = np.exp(-alpha_s * (dx + ws * LX_MYUNG)**2)
            return float(1.0 - np.max(w) / np.sum(w))
        dS_half = alpha_s * (0.5 * LX_MYUNG)**2
        print(f"     T={T:3.1f} K, P={P:3d}: dS_wrap(Lx/2)={dS_half:5.2f}, "
              f"P_disc(dx=r_NN)={p_disc(R_NN_MYUNG):.3e}, P_disc(dx=1.5A)={p_disc(1.5):.3e}")
        if (T, P) == (0.4, 48):
            assert p_disc(1.5) > 0.08
        if (T, P) == (0.1, 256):
            assert p_disc(1.5) > 0.03

    # 3D. Floating-point exponent shift threshold in fix_pimd.cpp line 4952
    beta_04_eV = 1.0 / (0.4 * MEV_PER_K * 1e-3)  # eV^-1
    dE_overflow_meV = (math.log(1.7976931348623157e308) / beta_04_eV) * 1000.0
    print(f"\n[3D] fix_pimd.cpp audit: at T=0.4 K, beta = {beta_04_eV:.1f} eV^-1 -> "
          f"DBL_MAX/underflow threshold in line 4952 Emax mismatch is only {dE_overflow_meV:.2f} meV.")
    assert 24.0 < dE_overflow_meV < 25.0
    return nn_off, nn2_off


# =============================================================================
# PILLAR 4: EXACT SPIN-1 (I=1, g_s=3) THERMODYNAMICS, PERCOLATION & ZEEMAN
# =============================================================================
def run_pillar4_spin1(nn_off, nn2_off):
    print("\n" + "=" * 78)
    print("PILLAR 4: EXACT NUCLEAR SPIN-1 (g_s=3) RECURSION, PERCOLATION & ZEEMAN")
    print("=" * 78)

    # 4A. Exact machine-precision check of spin-unpolarized O(N^2) recursion vs full N! sum
    print("[4A] Exact verification of spin-unpolarized (g_s=3) recursion vs N! permutation sum:")
    rng = np.random.default_rng(2026)
    g_s = 3
    for N_t in [2, 3, 4, 5, 6]:
        pos = rng.normal(0.0, 1.0, size=(N_t, 4))
        E_int = np.sum((pos[:, 1:] - pos[:, :-1])**2, axis=1)
        E_link = (pos[:, -1, None] - pos[None, :, 0])**2

        # Direct N! sum: (1/N!) sum_sigma g_s^{-(N-C(sigma))} exp(-E_sigma)
        Z_ex = 0.0
        for perm in itertools.permutations(range(N_t)):
            vis = [False] * N_t
            ncyc = 0
            etot = 0.0
            for i in range(N_t):
                etot += E_int[i] + E_link[i, perm[i]]
                if not vis[i]:
                    ncyc += 1
                    cur = i
                    while not vis[cur]:
                        vis[cur] = True
                        cur = perm[cur]
            Z_ex += (g_s ** (-(N_t - ncyc))) * math.exp(-etot)
        Z_ex /= math.factorial(N_t)

        # Average of Hirshberg-type O(N^2) recursion over all N! label orderings
        Z_rec = 0.0
        for order in itertools.permutations(range(N_t)):
            Zm = [0.0] * (N_t + 1)
            Zm[0] = 1.0
            for m in range(1, N_t + 1):
                acc = 0.0
                for k in range(1, m + 1):
                    ec = 0.0
                    for idx in range(m - k, m):
                        ai = order[idx]
                        an = order[idx + 1] if idx < m - 1 else order[m - k]
                        ec += E_int[ai] + E_link[ai, an]
                    acc += (g_s ** (-(k - 1))) * math.exp(-ec) * Zm[m - k]
                Zm[m] = acc / m
            Z_rec += Zm[N_t]
        Z_rec /= math.factorial(N_t)
        rel_err = abs(Z_ex - Z_rec) / Z_ex
        print(f"     N={N_t}, g_s={g_s}: Z_exact={Z_ex:.10e}, Z_rec={Z_rec:.10e}, rel_err={rel_err:.2e}")
        assert rel_err < 1.0e-14

    # 4B. Reweighting Supp. Fig. 14 from g_s=1 to g_s=3 + ideal-gas Tc ratio
    tc_ratio_ideal = 3.0 ** (-2.0 / 3.0)
    print(f"\n[4B] Ideal Bose gas T_c(g_s=3)/T_c(g_s=1) = 3^(-2/3) = {tc_ratio_ideal:.4f} ({100*(1-tc_ratio_ideal):.1f}% drop)")
    print("     Exact cycle-factor reweighting p_l^(unpol) ~ 3^{-(l-1)} p_l^(pol) on Supp. Fig. 14:")
    for T in [0.8, 0.6, 0.4, 0.2, 0.1]:
        raw = SUPP_FIG14_NPL[T]
        s_pol = sum(raw.values())
        p8_pol = sum(v for l, v in raw.items() if l >= 8) / s_pol
        unp = {l: v * (3.0 ** (-(l - 1))) for l, v in raw.items()}
        s_unp = sum(unp.values())
        p8_unp = sum(v for l, v in unp.items() if l >= 8) / s_unp
        print(f"       T={T:3.1f} K: P_pol(l>=8)={p8_pol:.4f} -> P_unpol(l>=8)={p8_unp:.3e} (suppressed x{p8_pol/p8_unp:.0f})")
        if T in (0.4, 0.1):
            assert p8_pol / p8_unp > 2500.0

    # 4C. Exact NN I4_1/amd (diamond, z=4) SAW enumeration (n=1..10) & site percolation
    counts = np.zeros(11, dtype=np.int64)
    counts[0] = 1
    visited = {(0, 0, 0, 0)}

    def dfs_saw(node, depth):
        if depth == 10:
            return
        ix, iy, iz, s = node
        for dx, dy, dz, s2 in nn_off[s]:
            nxt = (ix + dx, iy + dy, iz + dz, s2)
            if nxt not in visited:
                counts[depth + 1] += 1
                visited.add(nxt)
                dfs_saw(nxt, depth + 1)
                visited.remove(nxt)

    dfs_saw((0, 0, 0, 0), 0)
    expected_diamond_saw = [1, 4, 12, 36, 108, 324, 948, 2796, 8196, 24060, 70188]
    assert list(counts) == expected_diamond_saw
    r10 = counts[10] / counts[9]
    print(f"\n[4C] Exact I4_1/amd NN (diamond, z=4) SAW counts c_1..c_10 = {expected_diamond_saw[1:]}")
    print(f"     Ratio c_10/c_9 = {r10:.5f} < g_s = 3 (lambda <= {r10/3.0:.4f} * e^(-alpha) < 1 for all alpha >= 0!)")
    assert r10 < 3.0

    # Site percolation on 10x10x5 I4_1/amd supercell (N=2000 sites) at p=1/3
    def run_perc(offsets, p_occ, Lc=(10, 10, 5), ntrials=50):
        Lx_c, Ly_c, Lz_c = Lc
        Ntot = 4 * Lx_c * Ly_c * Lz_c
        idx = lambda ix, iy, iz, s: (((ix % Lx_c) * Ly_c + (iy % Ly_c)) * Lz_c + (iz % Lz_c)) * 4 + s
        adj = [[] for _ in range(Ntot)]
        for ix in range(Lx_c):
            for iy in range(Ly_c):
                for iz in range(Lz_c):
                    for s in range(4):
                        u = idx(ix, iy, iz, s)
                        for dx, dy, dz, s2 in offsets[s]:
                            adj[u].append((idx(ix + dx, iy + dy, iz + dz, s2), dx, dy, dz))
        rng_p = np.random.default_rng(77)
        nwrap = 0
        maxf = []
        for _ in range(ntrials):
            occ = rng_p.random(Ntot) < p_occ
            vis = np.zeros(Ntot, dtype=bool)
            coords = np.zeros((Ntot, 3), dtype=np.int32)
            wraps = False
            msz = 0
            for u0 in range(Ntot):
                if occ[u0] and not vis[u0]:
                    vis[u0] = True
                    coords[u0] = 0
                    stk = [u0]
                    sz = 0
                    while stk:
                        u = stk.pop()
                        sz += 1
                        cx, cy, cz = coords[u]
                        for v, dx, dy, dz in adj[u]:
                            if not occ[v]:
                                continue
                            nx_, ny_, nz_ = cx + dx, cy + dy, cz + dz
                            if not vis[v]:
                                vis[v] = True
                                coords[v] = (nx_, ny_, nz_)
                                stk.append(v)
                            elif coords[v][0] != nx_ or coords[v][1] != ny_ or coords[v][2] != nz_:
                                wraps = True
                    if sz > msz:
                        msz = sz
            nwrap += int(wraps)
            maxf.append(msz / Ntot)
        return nwrap / ntrials, float(np.mean(maxf))

    pwrap_nn, maxf_nn = run_perc(nn_off, 1.0 / 3.0)
    pwrap_nn2, maxf_nn2 = run_perc(nn2_off, 1.0 / 3.0)
    print(f"     Quenched spin-1 site percolation (p=1/3, N=2000, 50 trials):")
    print(f"       NN (z=4, diamond): P(wraps) = {pwrap_nn:.3f}, E[max_cluster/N] = {maxf_nn:.4f} (strictly sub-percolating)")
    print(f"       NN+2NN (z=8):      P(wraps) = {pwrap_nn2:.3f}, E[max_cluster/N] = {maxf_nn2:.4f} (percolates)")
    assert pwrap_nn == 0.0 and pwrap_nn2 == 1.0

    # 4D. Nuclear Zeeman fields & dipolar scale
    muD_K_per_T = MU_D / KB
    E_dip_uK = ((MU_0 / (4.0 * np.pi)) * (MU_D**2) / ((R_NN_MYUNG * ANG)**3 * KB)) * 1.0e6

    def solve_x(Pz_target):
        lo, hi = 0.0, 20.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if (2.0 * math.sinh(mid) / (1.0 + 2.0 * math.cosh(mid))) < Pz_target:
                lo = mid
            else:
                hi = mid
        return hi

    x50, x90 = solve_x(0.50), solve_x(0.90)
    B50_05 = x50 * 0.5 / muD_K_per_T
    B90_05 = x90 * 0.5 / muD_K_per_T
    B90_01 = x90 * 0.1 / muD_K_per_T
    x_45T_05K = muD_K_per_T * 45.0 / 0.5
    Pz_45T_05K = 2.0 * math.sinh(x_45T_05K) / (1.0 + 2.0 * math.cosh(x_45T_05K))

    print(f"\n[4D] Physical nuclear-spin polarization scales for spin-1 deuterons:")
    print(f"     mu_D / k_B = {muD_K_per_T*1e3:.4f} mK/T; nuclear dipole-dipole E_dip(r_NN) = {E_dip_uK:.4f} uK")
    print(f"     B(P_z=50%, T=0.5 K) = {B50_05:.1f} T; B(P_z=90%, T=0.5 K) = {B90_05:.1f} T; B(P_z=90%, T=0.1 K) = {B90_01:.1f} T")
    print(f"     In B=45 T at T=0.5 K: P_z = {100*Pz_45T_05K:.2f}% (effectively unpolarized)")
    assert 3750.0 < B90_05 < 3820.0
    assert Pz_45T_05K < 0.02


def main():
    t0 = time.perf_counter()
    u1d_2b = run_pillar1_trotter()
    run_pillar2_leggett(u1d_2b)
    nn_off, nn2_off = run_pillar3_winding_mic()
    run_pillar4_spin1(nn_off, nn2_off)
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL PC-004556 VERIFICATION CHECKS PASSED (elapsed: {dt:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
