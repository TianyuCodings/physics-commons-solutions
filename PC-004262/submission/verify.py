#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-4262 (PC-004262, Revision Round 2):
Relation between near-zero-wavevector intra-unit-cell magnetism and the cuprate pseudogap.

Reproduces every analytical identity, numerical table, dense r/t scan, mu-grid convergence audit,
and quantitative bound in SOLUTION.md, README.md, and CHANGES.md:
  Pillar 1: Complete 4-flaw analytical & numerical audit of Varma (2019) [arXiv:1903.04699]
  Pillar 2: 3-band Emery gauge invariance, I*T symmetry, Kirchhoff/Bloch checks, exact all-bond
            orbital-moment ceiling M_{c,max} (bare Z=1 & properly matched ARPES Z calibrated by
            occupied coherent bandwidth [cond-mat/0607319] and nodal Fermi velocity [1002.2630],
            plus LDA+DMFT [1005.3100]), Fock-decoupled calibration [1106.6060], and Z-independent
            odd-in-k asymmetry ratio
  Pillar 3: Inter-cell Curl-Flux Theorem for Peierls (pp, dp, sym) and Fock-decoupled couplings
            (domain walls and vortex cores); upgraded exact 3-band Emery supercell spectral
            unfolding using denser mini-BZ mu grids (10x10 for 8x8 supercells, ~80x80 effective
            primitive BZ) and unclipped full-window [-1.0, +1.0] eV whole-cut scans with local
            refinement; dense r/t scan of Emery_D2 8x8 (P=4) true-vortex Fock (p=0.12) showing
            bare (Z=1) antinodal gaps reaching 36-37 meV (38-39 meV at continuum mu) across
            r/t = 0.23-0.27 with gapless nodes (0-3 meV) while Z_ARPES rescaling reduces them
            to 10-14 meV (< 35 meV); plus mu-grid/gamma convergence, supercell-internal M_c,
            sym-Peierls decomposition, period (P=2..5) & doping (p=0.08..0.15, fixed & drifting
            r/t) commensuration, non-uniform Z scaling checks, and cross-model scans (Emery_D2 dp,
            Weber14_Cu4s dp/Fock including r/t=0.42-0.45, Weber09_LDA Fock)
  Pillar 4: Sign-consistent polarized neutron structure factors [2602.17311], Squires calibration
            audit, True Vortex vs Radial Sink vs Hybrid (20x20), and Biot-Savart NMR local fields
  Pillar 5: Static (k,-k) d-wave pairing gap + uniform Theta_II coexistence & pair-breaking test

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from numpy.linalg import eigh
from scipy.optimize import brentq

T_START = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS & PUBLISHED PARAMETER SETS
# ==============================================================================
HBAR_EVS = 6.582119569e-16          # reduced Planck constant [eV*s]
E_C = 1.602176634e-19               # elementary charge [C]
MUB_JT = 9.2740100783e-24           # Bohr magneton [J/T]
R_E_M = 2.8179403262e-15            # classical electron radius [m]
GAMMA_N = 1.91304273                # neutron gyromagnetic ratio
A_ANG = 3.85                        # CuO2 lattice constant [A] (2602.17311 Sec. 3.2)
A_M = A_ANG * 1e-10
A_TRI_M2 = A_M**2 / 8.0             # Cu-O-O loop triangle area = a^2 / 8
MUB_PER_EV = (E_C / HBAR_EVS) * A_TRI_M2 / MUB_JT    # 0.486305 mu_B / eV
P_SQUIRES_MBARN = (0.5 * GAMMA_N * R_E_M)**2 * 1e31  # 72.652 mbarn / mu_B^2
R0_SQ_MBARN = (GAMMA_N * R_E_M)**2 * 1e31            # 290.608 mbarn (4 * p^2)

# Published 3-band Emery parameter sets [eV, hole representation]:
#   Weber09_LDA:  Weber, Lauchli, Mila, Giamarchi, PRL 102, 017005 (2009) [arXiv:0803.3983]
#   Emery_D2:     Correlated charge-transfer gap Delta=2.0 eV [0803.3983; Fischer & Kim 1106.6060]
#   Weber14_Cu4s: Weber, Giamarchi, Varma, PRL 112, 117001 (2014) [arXiv:1305.7275]
PARAM_SETS = {
    "Weber09_LDA":  dict(t_pd=1.30, t_pp=0.65, t_pp2=0.00, Delta=3.50),
    "Emery_D2":     dict(t_pd=1.30, t_pp=0.65, t_pp2=0.00, Delta=2.00),
    "Weber14_Cu4s": dict(t_pd=1.40, t_pp=0.30, t_pp2=-1.00, Delta=2.00),
}

# ==============================================================================
# PILLAR 1: COMPLETE 4-FLAW AUDIT OF VARMA (2019) PRB 99, 224516 [1903.04699]
# ==============================================================================
print("=" * 90)
print("PILLAR 1: EXACT 4-FLAW AUDIT OF VARMA (2019) PRB 99, 224516 [arXiv:1903.04699]")
print("=" * 90)


def varma19_eps0(kx, ky, t=1.0, tp=0.6):
    return -2.0 * t * (np.cos(kx) + np.cos(ky)) + 4.0 * tp * np.cos(kx) * np.cos(ky)


def get_varma19_mu_kF(tp=0.6, p_hole=0.12, Nk=400):
    ks = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(ks, ks, indexing="ij")
    e0 = varma19_eps0(KX, KY, 1.0, tp)
    mu = float(np.quantile(e0.ravel(), (1.0 - p_hole) / 2.0))
    ky_AN = brentq(lambda ky: varma19_eps0(np.pi, ky, 1.0, tp) - mu, 0.0, np.pi)
    kN = brentq(lambda k: varma19_eps0(k, k, 1.0, tp) - mu, 0.0, np.pi)
    return mu, (np.pi, ky_AN), (kN, kN)


def build_varma19_Hb_realspace(P, phi, k_sc, tp=0.6):
    """Exact (2P)^2 x (2P)^2 real-space Hamiltonian H0 + Hb of Varma19 Eq. (14)."""
    L = 2 * P
    N = L * L
    H = np.zeros((N, N), dtype=complex)
    kx0, ky0 = k_sc

    def idx(x, y):
        return (x % L) * L + (y % L)

    def add_hop(x1, y1, x2, y2, val):
        wx = (x2 // L) - (x1 // L)
        wy = (y2 // L) - (y1 // L)
        ph = np.exp(1j * (wx * kx0 + wy * ky0))
        i, j = idx(x1, y1), idx(x2, y2)
        H[i, j] += val * ph
        H[j, i] += np.conj(val * ph)

    for x in range(L):
        for y in range(L):
            add_hop(x, y, x + 1, y, -1.0)
            add_hop(x, y, x, y + 1, -1.0)
            add_hop(x, y, x + 1, y + 1, +tp)
            add_hop(x + 1, y, x, y + 1, +tp)

    if phi != 0.0:
        for x in range(P):
            add_hop(x, 0, x + 1, 0, +1j * phi)
            add_hop(x + P, 0, x + P + 1, 0, -1j * phi)
            add_hop(x, P, x + 1, P, -1j * phi)
            add_hop(x + P, P, x + P + 1, P, +1j * phi)
        for y in range(P):
            add_hop(0, y, 0, y + 1, -1j * phi)
            add_hop(0, y + P, 0, y + P + 1, +1j * phi)
            add_hop(P, y, P, y + 1, +1j * phi)
            add_hop(P, y + P, P, y + P + 1, -1j * phi)
    return H


def varma19_exact_FT_elem(p, g, P, phi):
    L = 2 * P
    k_sc = (p[0] * L, p[1] * L)
    Hb = build_varma19_Hb_realspace(P, phi, k_sc) - build_varma19_Hb_realspace(P, 0.0, k_sc)
    xs, ys = np.meshgrid(np.arange(L), np.arange(L), indexing="ij")
    psi1 = np.exp(1j * (p[0] * xs + p[1] * ys)).ravel() / L
    psi2 = np.exp(1j * ((p[0] + g[0]) * xs + (p[1] + g[1]) * ys)).ravel() / L
    return complex(np.vdot(psi1, Hb @ psi2))


def varma19_5x5_A(p, P, m_amp, mu, w_grid, gamma, pauli_block=True):
    dq = np.pi / P
    gs = [(+dq, +dq), (+dq, -dq), (-dq, +dq), (-dq, -dq)]
    e0 = varma19_eps0(p[0], p[1]) - mu
    H5 = np.zeros((5, 5), dtype=complex)
    H5[0, 0] = e0
    F1 = -2.0 / (P * (np.exp(1j * np.pi / P) - 1.0))
    for i, g in enumerate(gs, start=1):
        p2 = (p[0] + g[0], p[1] + g[1])
        ei = varma19_eps0(p2[0], p2[1]) - mu
        H5[i, i] = ei
        Fx = F1 if g[0] > 0 else np.conj(F1)
        Fy = F1 if g[1] > 0 else np.conj(F1)
        form = (np.cos(p[0]) - np.cos(p[1])) + (np.cos(p2[0]) - np.cos(p2[1]))
        M0i = 0.5 * m_amp * 1j * (Fx + Fy) * form
        if pauli_block and (e0 * ei >= 0.0):
            M0i = 0.0
        H5[0, i] = M0i
        H5[i, 0] = np.conj(M0i)
    ev, ec = eigh(H5)
    wt = np.abs(ec[0, :])**2
    diff = w_grid[:, None] - ev[None, :]
    return np.sum(wt[None, :] * (gamma / np.pi) / (diff**2 + gamma**2), axis=1)


mu_v, kAN_v, kN_v = get_varma19_mu_kF(tp=0.6, p_hole=0.12)
print(f"Bare 1-band (t'=0.6t, p=0.12): mu={mu_v:.4f}t, kF_AN=(pi, {kAN_v[1]/np.pi:.4f}pi), kF_N=({kN_v[0]/np.pi:.4f}pi)^2")

# Flaw 1: Pure-gauge radial ABCD bulk identity
P_g, phi_g = 4, 0.35
L_g = 2 * P_g
k_g = (0.37, 0.71)
H0_g = build_varma19_Hb_realspace(P_g, 0.0, k_g, tp=0.6)
chi = np.zeros((L_g, L_g))
for x in range(L_g):
    for y in range(L_g):
        cx = x * phi_g if x <= P_g else (2 * P_g - x) * phi_g
        cy = y * phi_g if y <= P_g else (2 * P_g - y) * phi_g
        chi[x, y] = cx + cy
U_g = np.diag(np.exp(1j * chi.ravel()))
H_bulk_g = U_g.conj().T @ H0_g @ U_g
max_diff_bulk = float(np.max(np.abs(np.linalg.eigvalsh(H_bulk_g) - np.linalg.eigvalsh(H0_g))))
assert max_diff_bulk < 1e-13
print(f"Flaw 1 (Radial ABCD bulk pure-gauge identity, P=4, phi=0.35): max|E_bulk - E_0| = {max_diff_bulk:.2e}")

# Flaw 2: Exact Fourier vertex of Eq. (14) Hb for g1=(+pi/P,+pi/P) and g2=(+pi/P,-pi/P)
P_f2, phi_f2 = 9, 0.45
dq_f2 = np.pi / P_f2
M_AN_g1 = abs(varma19_exact_FT_elem(kAN_v, (+dq_f2, +dq_f2), P_f2, phi_f2))
M_AN_g2 = abs(varma19_exact_FT_elem(kAN_v, (+dq_f2, -dq_f2), P_f2, phi_f2))
M_N_g1  = abs(varma19_exact_FT_elem(kN_v,  (+dq_f2, +dq_f2), P_f2, phi_f2))
M_N_g2  = abs(varma19_exact_FT_elem(kN_v,  (+dq_f2, -dq_f2), P_f2, phi_f2))
M_vh_g2 = abs(varma19_exact_FT_elem((np.pi, 0.0), (+dq_f2, -dq_f2), P_f2, phi_f2))
rms_AN = np.sqrt(0.5 * (M_AN_g1**2 + M_AN_g2**2))
rms_N  = np.sqrt(0.5 * (M_N_g1**2 + M_N_g2**2))
assert M_N_g1 < 1e-13
print(f"Flaw 2 (Exact FT of Eq. 14 Hb at P={P_f2}, phi={phi_f2}):")
print(f"  g1=(+pi/P,+pi/P): |M_AN|={M_AN_g1:.5f}t, |M_N|={M_N_g1:.5f}t (nodal zero on g1)")
print(f"  g2=(+pi/P,-pi/P): |M_AN|={M_AN_g2:.5f}t, |M_N|={M_N_g2:.5f}t (Node/AN = {M_N_g2/M_AN_g2:.2f}x!), |M(pi,0)|={M_vh_g2:.5f}t")
print(f"  4-vector RMS    : RMS_AN={rms_AN:.5f}t, RMS_N={rms_N:.5f}t (Node/AN = {rms_N/rms_AN:.2f}x -> OPPOSITE to d-wave!)")
assert M_N_g2 > 2.0 * M_AN_g2 and rms_N > 1.3 * rms_AN

# Flaw 3: Pauli-blocked 5x5 vs Unblocked 5x5 vs Exact (2P)^2 x (2P)^2 diagonalization
w_v = np.linspace(-0.5, 0.5, 1001)
gamma_v = 0.03
A0_v = 1.0 / (np.pi * gamma_v)
i0_v = np.argmin(np.abs(w_v))
print("\nFlaw 3 (Varma19 Antinodal vs Nodal A(kF, 0)/A0 at 2*phi/P = 0.10, gamma = 0.03 t):")
print(f"  {'P':>3s} {'phi':>5s} | {'PB-5x5 A(0)/A0':>14s} {'PB w_pk(t)':>10s} | {'Unblk-5x5 A(0)/A0':>17s} {'Unblk w_pk':>10s} | {'Exact-(2P)^2 AN':>15s} {'Exact-(2P)^2 N':>14s}")
pb_vals, ex_an_vals, ex_n_vals = [], [], []
for P in [4, 6, 9, 12]:
    m_amp = 0.10
    phi = 0.5 * m_amp * P
    kAN_eps = (kAN_v[0], kAN_v[1] - 0.003)
    A_pb = varma19_5x5_A(kAN_eps, P, m_amp, mu_v, w_v, gamma_v, pauli_block=True)
    A_ub = varma19_5x5_A(kAN_eps, P, m_amp, mu_v, w_v, gamma_v, pauli_block=False)

    L = 2 * P
    xs, ys = np.meshgrid(np.arange(L), np.arange(L), indexing="ij")
    ev_a, ec_a = eigh(build_varma19_Hb_realspace(P, phi, (kAN_v[0] * L, kAN_v[1] * L)))
    psi_a = np.exp(1j * (kAN_v[0] * xs + kAN_v[1] * ys)).ravel() / L
    wt_a = np.abs(ec_a.conj().T @ psi_a)**2
    A_ex_an = np.sum(wt_a[None, :] * (gamma_v / np.pi) / ((w_v[:, None] + mu_v - ev_a[None, :])**2 + gamma_v**2), axis=1)

    ev_n, ec_n = eigh(build_varma19_Hb_realspace(P, phi, (kN_v[0] * L, kN_v[1] * L)))
    psi_n = np.exp(1j * (kN_v[0] * xs + kN_v[1] * ys)).ravel() / L
    wt_n = np.abs(ec_n.conj().T @ psi_n)**2
    A_ex_n = np.sum(wt_n[None, :] * (gamma_v / np.pi) / ((w_v[:, None] + mu_v - ev_n[None, :])**2 + gamma_v**2), axis=1)

    pb_r, ub_r, ea_r, en_r = A_pb[i0_v] / A0_v, A_ub[i0_v] / A0_v, A_ex_an[i0_v] / A0_v, A_ex_n[i0_v] / A0_v
    pb_vals.append(pb_r); ex_an_vals.append(ea_r); ex_n_vals.append(en_r)
    print(f"  {P:3d} {phi:5.2f} | {pb_r:14.4f} {w_v[np.argmax(A_pb)]:+10.4f} | {ub_r:17.4f} {w_v[np.argmax(A_ub)]:+10.4f} | {ea_r:15.4f} {en_r:14.4f}")

assert pb_vals[-1] < pb_vals[0] and pb_vals[-1] < 0.25
assert ex_an_vals[-1] > 0.75 and ex_n_vals[-1] < 0.30

# Flaw 4: Fixed local phase phi = 0.20 rad scaling as 1/P
print("\nFlaw 4 (Fixed local phase phi = 0.20 rad vs P in Exact (2P)^2 Eq. 14 Hb):")
f4_m, f4_a = [], []
for P in [4, 6, 9, 12]:
    L = 2 * P
    xs, ys = np.meshgrid(np.arange(L), np.arange(L), indexing="ij")
    ev_a, ec_a = eigh(build_varma19_Hb_realspace(P, 0.20, (kAN_v[0] * L, kAN_v[1] * L)))
    psi_a = np.exp(1j * (kAN_v[0] * xs + kAN_v[1] * ys)).ravel() / L
    wt_a = np.abs(ec_a.conj().T @ psi_a)**2
    A_ex_an = np.sum(wt_a[None, :] * (gamma_v / np.pi) / ((w_v[:, None] + mu_v - ev_a[None, :])**2 + gamma_v**2), axis=1)
    M1 = abs(varma19_exact_FT_elem(kAN_v, (np.pi / P, np.pi / P), P, 0.20))
    f4_m.append(M1); f4_a.append(A_ex_an[i0_v] / A0_v)
    print(f"  P={P:2d}: |<k_AN|Hb|k_AN+g1>| = {M1:.5f}t, A_AN(0)/A0 = {A_ex_an[i0_v]/A0_v:.5f}")
assert f4_m[-1] < 0.25 * f4_m[0] and f4_a[-1] > 0.85


# ==============================================================================
# PILLAR 2: 3-BAND EMERY CALIBRATION, UNIFORM q=0 THEOREM & MOMENT CEILING
# ==============================================================================
print("\n" + "=" * 90)
print("PILLAR 2: 3-BAND EMERY GAUGE INVARIANCE, IT-SYMMETRY, CEILING, Z_ARPES & BCK RATIO")
print("=" * 90)


def uniform_3band_solve(params, Phi, gauge="pp", Nk=100, p_hole=0.12, fock_r=None):
    t_pd, t_pp, t_pp2, Delta = params["t_pd"], params["t_pp"], params["t_pp2"], params["Delta"]
    ks = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    KX, KY = np.meshgrid(ks, ks, indexing="ij")
    ex, ey = np.exp(1j * KX), np.exp(1j * KY)

    if fock_r is not None:
        r_pd, r_pp = fock_r
        h_d_oxp, h_d_oxm = +(t_pd + 1j * r_pd), -(t_pd - 1j * r_pd)
        h_d_oyp, h_d_oym = -(t_pd + 1j * r_pd), +(t_pd - 1j * r_pd)
        h_pp_ul, h_pp_lr = -(t_pp - 1j * r_pp), -(t_pp + 1j * r_pp)
        h_pp_ur, h_pp_ll = +t_pp, +t_pp
        h_pp2_x, h_pp2_y = t_pp2, t_pp2
    else:
        tdp = 0.0 if gauge == "pp" else (Phi / 2.0 if gauge == "dp" else Phi / 3.0)
        tpp = Phi if gauge == "pp" else (0.0 if gauge == "dp" else Phi / 3.0)
        h_d_oxp, h_d_oxm = +t_pd * np.exp(+1j * tdp), -t_pd * np.exp(-1j * tdp)
        h_d_oyp, h_d_oym = -t_pd * np.exp(+1j * tdp), +t_pd * np.exp(-1j * tdp)
        h_pp_ul, h_pp_lr = -t_pp * np.exp(-1j * tpp), -t_pp * np.exp(+1j * tpp)
        h_pp_ur, h_pp_ll = +t_pp, +t_pp
        h_pp2_x, h_pp2_y = t_pp2 * np.exp(+2j * tdp), t_pp2 * np.exp(+2j * tdp)

    H = np.zeros((Nk, Nk, 3, 3), dtype=complex)
    H[:, :, 1, 1] = Delta + h_pp2_x * ex + np.conj(h_pp2_x) * np.conj(ex)
    H[:, :, 2, 2] = Delta + h_pp2_y * ey + np.conj(h_pp2_y) * np.conj(ey)
    H[:, :, 0, 1] = h_d_oxp + h_d_oxm * np.conj(ex)
    H[:, :, 1, 0] = np.conj(H[:, :, 0, 1])
    H[:, :, 0, 2] = h_d_oyp + h_d_oym * np.conj(ey)
    H[:, :, 2, 0] = np.conj(H[:, :, 0, 2])
    H[:, :, 1, 2] = h_pp_ur + h_pp_ll * ex * np.conj(ey) + h_pp_ul * ex + h_pp_lr * np.conj(ey)
    H[:, :, 2, 1] = np.conj(H[:, :, 1, 2])

    # Exact I*T symmetry verification: U_I H*(k) U_I^dag = H(k)
    U_I = np.zeros((Nk, Nk, 3, 3), dtype=complex)
    U_I[:, :, 0, 0] = 1.0
    U_I[:, :, 1, 1] = -ex
    U_I[:, :, 2, 2] = -ey
    H_IT = np.einsum("ijab,ijbc,ijdc->ijad", U_I, np.conj(H), np.conj(U_I))
    it_err = float(np.max(np.abs(H_IT - H)))

    evals, evecs = np.linalg.eigh(H)
    e0 = evals[:, :, 0]
    mu = float(np.quantile(e0.ravel(), (1.0 + p_hole) / 2.0))
    occ = (evals <= mu).astype(float)
    rho = np.einsum("ijn,ijan,ijbn->ijab", occ, evecs, np.conj(evecs))

    # All directed bond hole currents J(i->j) = -4 Im[H_{ij} rho_{ji}] (factor 2 for spin):
    J_d_oxp = float(-4.0 * np.mean(np.imag(h_d_oxp * rho[:, :, 1, 0])))
    J_d_oxm = float(-4.0 * np.mean(np.imag(h_d_oxm * np.conj(ex) * rho[:, :, 1, 0])))
    J_d_oyp = float(-4.0 * np.mean(np.imag(h_d_oyp * rho[:, :, 2, 0])))
    J_d_oym = float(-4.0 * np.mean(np.imag(h_d_oym * np.conj(ey) * rho[:, :, 2, 0])))
    J_ul    = float(-4.0 * np.mean(np.imag(h_pp_ul * ex * rho[:, :, 2, 1])))
    J_lr    = float(-4.0 * np.mean(np.imag(h_pp_lr * np.conj(ey) * rho[:, :, 2, 1])))
    J_ur    = float(-4.0 * np.mean(np.imag(h_pp_ur * rho[:, :, 2, 1])))
    J_ll    = float(-4.0 * np.mean(np.imag(h_pp_ll * ex * np.conj(ey) * rho[:, :, 2, 1])))
    J_pp2x  = float(-4.0 * np.mean(np.imag(h_pp2_x * ex * rho[:, :, 1, 1])))
    J_pp2y  = float(-4.0 * np.mean(np.imag(h_pp2_y * ey * rho[:, :, 2, 2])))

    J_net_x = 0.5 * (J_d_oxp - J_d_oxm + J_ul - J_lr + J_ll - J_ur) + J_pp2x
    K_Cu = J_d_oxp + J_d_oxm + J_d_oyp + J_d_oym
    K_Ox = -J_d_oxp - J_d_oxm + J_ul + J_lr + J_ur + J_ll

    # Exact microscopic all-bond Fourier current j_y(Q=(1,0,0)) -> exact neutron-equivalent M_c^eff:
    segs = [
        ((0.0, 0.0), (+0.5, 0.0), J_d_oxp), ((0.0, 0.0), (-0.5, 0.0), J_d_oxm),
        ((0.0, 0.0), (0.0, +0.5), J_d_oyp), ((0.0, 0.0), (0.0, -0.5), J_d_oym),
        ((-0.5, 0.0), (0.0, +0.5), J_ul),   ((+0.5, 0.0), (0.0, -0.5), J_lr),
        ((+0.5, 0.0), (0.0, +0.5), J_ur),   ((-0.5, 0.0), (0.0, -0.5), J_ll),
        ((+0.5, 0.0), (+1.5, 0.0), J_pp2x), ((0.0, +0.5), (0.0, +1.5), J_pp2y),
    ]
    jy_10 = sum(J * (y2 - y1) * np.exp(-1j * np.pi * (x1 + x2)) * np.sinc(x2 - x1) for (x1, y1), (x2, y2), J in segs)
    M_eff = MUB_PER_EV * abs(jy_10)
    bw = float(np.max(e0) - np.min(e0))
    bw_occ = float(np.max(e0) - mu)  # bare occupied electron bandwidth (E_F to Gamma=(0,0))
    return dict(mu=mu, M_eff=M_eff, M_ul=MUB_PER_EV * abs(J_ul), M_dp=MUB_PER_EV * abs(J_d_oxp),
                J_net_x=J_net_x, K_Cu=K_Cu, K_Ox=K_Ox, it_err=it_err, bw=bw, bw_occ=bw_occ, J_pp2x=J_pp2x)


def eval_unif_e0(params, kx, ky, Phi):
    t_pd, t_pp, t_pp2, Delta = params["t_pd"], params["t_pp"], params["t_pp2"], params["Delta"]
    ex, ey = np.exp(1j * kx), np.exp(1j * ky)
    H = np.zeros((3, 3), dtype=complex)
    H[1, 1] = Delta + 2.0 * t_pp2 * np.cos(kx)
    H[2, 2] = Delta + 2.0 * t_pp2 * np.cos(ky)
    H[0, 1] = t_pd * (1.0 - np.conj(ex)); H[1, 0] = np.conj(H[0, 1])
    H[0, 2] = t_pd * (-1.0 + np.conj(ey)); H[2, 0] = np.conj(H[0, 2])
    H[1, 2] = t_pp * (1.0 + ex * np.conj(ey) - np.exp(-1j * Phi) * ex - np.exp(+1j * Phi) * np.conj(ey))
    H[2, 1] = np.conj(H[1, 2])
    return float(np.linalg.eigvalsh(H)[0])


print("2A. Exact Gauge Invariance (pp vs dp), I*T Symmetry & Kirchhoff/Bloch Checks (Phi=0.60):")
for pname, par in PARAM_SETS.items():
    r_pp = uniform_3band_solve(par, 0.60, "pp", Nk=100)
    k_t = (0.73, 1.41)

    def H_k_g(g):
        tdp = 0.0 if g == "pp" else (0.30 if g == "dp" else 0.20)
        tpp = 0.60 if g == "pp" else (0.0 if g == "dp" else 0.20)
        ex, ey = np.exp(1j * k_t[0]), np.exp(1j * k_t[1])
        H = np.zeros((3, 3), dtype=complex)
        H[1, 1] = par["Delta"] + 2.0 * par["t_pp2"] * np.cos(k_t[0] + 2 * tdp)
        H[2, 2] = par["Delta"] + 2.0 * par["t_pp2"] * np.cos(k_t[1] + 2 * tdp)
        H[0, 1] = par["t_pd"] * (np.exp(1j * tdp) - np.exp(-1j * tdp) * np.conj(ex)); H[1, 0] = np.conj(H[0, 1])
        H[0, 2] = par["t_pd"] * (-np.exp(1j * tdp) + np.exp(-1j * tdp) * np.conj(ey)); H[2, 0] = np.conj(H[0, 2])
        H[1, 2] = par["t_pp"] * (1.0 + ex * np.conj(ey) - np.exp(-1j * tpp) * ex - np.exp(1j * tpp) * np.conj(ey)); H[2, 1] = np.conj(H[1, 2])
        return np.linalg.eigvalsh(H)

    e_pp_k = H_k_g("pp")

    def H_k_dp_shifted():
        tdp = 0.30
        ex, ey = np.exp(1j * (k_t[0] - 2 * tdp)), np.exp(1j * (k_t[1] - 2 * tdp))
        H = np.zeros((3, 3), dtype=complex)
        H[1, 1] = par["Delta"] + 2.0 * par["t_pp2"] * np.cos(k_t[0])
        H[2, 2] = par["Delta"] + 2.0 * par["t_pp2"] * np.cos(k_t[1])
        H[0, 1] = par["t_pd"] * (np.exp(1j * tdp) - np.exp(-1j * tdp) * np.conj(ex)); H[1, 0] = np.conj(H[0, 1])
        H[0, 2] = par["t_pd"] * (-np.exp(1j * tdp) + np.exp(-1j * tdp) * np.conj(ey)); H[2, 0] = np.conj(H[0, 2])
        H[1, 2] = par["t_pp"] * (1.0 + ex * np.conj(ey) - ex - np.conj(ey)); H[2, 1] = np.conj(H[1, 2])
        return np.linalg.eigvalsh(H)

    gauge_spec_err = float(np.max(np.abs(e_pp_k - H_k_dp_shifted())))
    assert gauge_spec_err < 1e-14
    assert r_pp["it_err"] < 1e-14
    assert abs(r_pp["K_Cu"]) < 1e-14 and abs(r_pp["K_Ox"]) < 1e-14
    assert abs(r_pp["J_net_x"]) < 1e-3
    print(f"  {pname:12s}: gauge_err={gauge_spec_err:.1e}, IT_err={r_pp['it_err']:.1e}, K_Cu={r_pp['K_Cu']:.1e}, "
          f"J_net={r_pp['J_net_x']:+.1e}, M_c^eff={r_pp['M_eff']:.4f} mu_B")

print("\n2B. Global All-Bond Orbital-Moment Ceiling M_{c,max} (Phi in [0,pi], p=0.12), Matched ARPES Z Calibration & BCK Ratio:")
Phis_scan = np.linspace(0.10, np.pi - 0.10, 31)
ceilings = {}
Z_ARPES_MAP = {}
Z_OCC_MAP = {}
Z_VF_MAP = {}
for pname, par in PARAM_SETS.items():
    r0 = uniform_3band_solve(par, 0.0, Nk=100)
    mu0 = r0["mu"]
    ky_AN = brentq(lambda ky: eval_unif_e0(par, np.pi, ky, 0.0) - mu0, 0.0, np.pi)
    kN = brentq(lambda k: eval_unif_e0(par, k, k, 0.0) - mu0, 0.0, np.pi)
    # Nodal bare Fermi velocity |grad_k E| in eV*A
    dk = 1e-5
    dEdk_N = (eval_unif_e0(par, kN + dk / np.sqrt(2.0), kN + dk / np.sqrt(2.0), 0.0) -
              eval_unif_e0(par, kN - dk / np.sqrt(2.0), kN - dk / np.sqrt(2.0), 0.0)) / (2.0 * dk)
    vF_N_bare = abs(dEdk_N) * A_ANG
    vals = [uniform_3band_solve(par, ph, Nk=80) for ph in Phis_scan]
    meffs = [v["M_eff"] for v in vals]
    im = int(np.argmax(meffs))
    # Matched occupied-only & nodal-velocity ARPES calibrations (avoiding occupied/total mismatch):
    #   Z_occ  = 0.50 eV / W_occ_bare  (coherent occupied band bottom at Gamma ~0.5 eV, Graf et al. cond-mat/0607319;
    #                                   note Graf's high-energy 1.3-1.4 eV bottom matches bare LDA W_occ=1.42 eV -> 0.95)
    #   Z_vF   = 1.40 eV*A / vF_N_bare (near-EF 0-7 meV nodal velocity at p~0.12, Vishik et al. 1002.2630 Fig. 3a)
    #   Z_vmid = 1.80 eV*A / vF_N_bare (30-40 meV universal nodal velocity, Vishik et al. 1002.2630 p. 2; conservative)
    Z_occ  = 0.50 / r0["bw_occ"]
    Z_vF   = 1.40 / vF_N_bare
    Z_vmid = 1.80 / vF_N_bare
    Z_OCC_MAP[pname] = Z_occ
    Z_VF_MAP[pname] = Z_vF
    Z_ARPES_MAP[pname] = Z_vmid
    r02 = uniform_3band_solve(par, 0.20, Nk=100)
    dN_p = 0.5 * abs(eval_unif_e0(par, kN, kN, 0.20) - eval_unif_e0(par, -kN, -kN, 0.20)) * 1e3
    dAN  = 0.5 * abs(eval_unif_e0(par, np.pi, ky_AN, 0.20) - eval_unif_e0(par, -np.pi, -ky_AN, 0.20)) * 1e3
    ratio_N = dN_p / r02["M_eff"]
    ratio_AN = dAN / r02["M_eff"]
    ceilings[pname] = (meffs[im], Z_vmid * meffs[im], ratio_N, ratio_AN)
    assert meffs[im] < 0.080
    assert Z_vmid * meffs[im] < 0.030 and Z_occ * meffs[im] < 0.025
    print(f"  {pname:12s}: M_c,max(Z=1)={meffs[im]:.4f} mu_B (Phi={Phis_scan[im]:.2f}) | W_occ={r0['bw_occ']:.2f} eV (W_tot={r0['bw']:.2f}), "
          f"Z_occ={Z_occ:.3f}, vF_N={vF_N_bare:.2f} eV*A (Z_vF={Z_vF:.3f}, Z_vmid={Z_vmid:.3f}) -> "
          f"M_c,max(Z_occ/Z_vmid)={Z_occ*meffs[im]:.4f}/{Z_vmid*meffs[im]:.4f} mu_B | dE_odd/M_c: Node={ratio_N:.0f}, AN={ratio_AN:.0f} meV/mu_B")
print(f"  [Graf et al. cond-mat/0607319 high-energy occupied scale 1.35 eV / W_occ(Weber09_LDA=1.42 eV) = {1.35/uniform_3band_solve(PARAM_SETS['Weber09_LDA'], 0.0, Nk=100)['bw_occ']:.2f} (matches bare LDA)]")

print("\n2C. Fock-Decoupled Additive Coupling [Fischer-Kim 1106.6060] in Emery_D2 (uniform 1x1 calibration):")
for rf in [0.10, 0.20, 0.25, 0.30, 0.35, 0.50]:
    res = uniform_3band_solve(PARAM_SETS["Emery_D2"], 0.0, Nk=100, fock_r=(rf * 1.30, rf * 0.65))
    print(f"  r/t={rf:.2f} (r_pd={rf*1.30:.3f}, r_pp={rf*0.65:.3f} eV, Phi_tri=3*atan={3*np.arctan(rf):.3f} rad): M_c^eff={res['M_eff']:.4f} mu_B")


# ==============================================================================
# PILLAR 3: INTER-CELL CURL-FLUX THEOREM & EXACT 3-BAND SUPERCELL UNFOLDING
# ==============================================================================
print("\n" + "=" * 90)
print("PILLAR 3: INTER-CELL CURL-FLUX THEOREM, DENSE r/t SCAN & CONVERGED 3-BAND UNFOLDING")
print("=" * 90)


def make_true_vortex(P):
    L = 2 * P
    sx = np.zeros((L, L)); sy = np.zeros((L, L))
    sx[:, :P] = +1.0; sx[:, P:] = -1.0
    sy[:P, :] = -1.0; sy[P:, :] = +1.0
    return sx, sy


def make_radial_sink(P):
    L = 2 * P
    sx = np.zeros((L, L)); sy = np.zeros((L, L))
    sx[:P, :] = +1.0; sx[P:, :] = -1.0
    sy[:, :P] = +1.0; sy[:, P:] = -1.0
    return sx, sy


def make_bounoua_hybrid(L=12, r_vortex=3):
    P = L // 2
    sx, sy = make_true_vortex(P)
    c0, c1 = P - r_vortex, P + r_vortex
    for x in range(c0, c1):
        for y in range(c0, c1):
            sx[x, y] = +1.0 if (y % 2 == 0) else -1.0
            sy[x, y] = -1.0 if (x % 2 == 0) else +1.0
    return sx, sy


def make_random_domains(L=10, xi=2.5, seed=200):
    rng = np.random.default_rng(seed)
    kx = np.fft.fftfreq(L) * 2.0 * np.pi
    KX, KY = np.meshgrid(kx, kx, indexing="ij")
    filt = np.exp(-0.25 * xi**2 * (KX**2 + KY**2))
    f1 = np.fft.ifft2(np.fft.fft2(rng.standard_normal((L, L))) * filt).real
    f2 = np.fft.ifft2(np.fft.fft2(rng.standard_normal((L, L))) * filt).real
    return np.where(f1 >= 0, 1.0, -1.0), np.where(f2 >= 0, 1.0, -1.0)


def prebuild_3band_supercell(Lx, Ly, sx_grid, sy_grid, Phi, params, gauge="pp", fock_r=None):
    """Prebuild Fourier-wrap components H(wx, wy) so H(k_sc) = sum H(wx,wy) exp(i(wx*kx+wy*ky)) is instant."""
    t_pd, t_pp, t_pp2, Delta = params["t_pd"], params["t_pp"], params["t_pp2"], params["Delta"]
    N = 3 * Lx * Ly
    blocks = {}

    def idx(x, y, orb):
        return ((x % Lx) * Ly + (y % Ly)) * 3 + orb

    def add_hop(x1, y1, o1, x2, y2, o2, val):
        wx = (x2 // Lx) - (x1 // Lx)
        wy = (y2 // Ly) - (y1 // Ly)
        i, j = idx(x1, y1, o1), idx(x2, y2, o2)
        if (wx, wy) not in blocks:
            blocks[(wx, wy)] = np.zeros((N, N), dtype=complex)
        blocks[(wx, wy)][i, j] += val
        if (-wx, -wy) not in blocks:
            blocks[(-wx, -wy)] = np.zeros((N, N), dtype=complex)
        blocks[(-wx, -wy)][j, i] += np.conj(val)

    blocks[(0, 0)] = np.zeros((N, N), dtype=complex)
    tdp = 0.0 if gauge == "pp" else (Phi / 2.0 if gauge == "dp" else Phi / 3.0)
    tpp = Phi if gauge == "pp" else (0.0 if gauge == "dp" else Phi / 3.0)

    for x in range(Lx):
        for y in range(Ly):
            blocks[(0, 0)][idx(x, y, 1), idx(x, y, 1)] += Delta
            blocks[(0, 0)][idx(x, y, 2), idx(x, y, 2)] += Delta
            sx, sy = sx_grid[x, y], sy_grid[x, y]
            if fock_r is not None:
                r_pd, r_pp = fock_r
                add_hop(x, y, 0, x, y, 1, +(t_pd + 1j * sx * r_pd))
                add_hop(x, y, 0, x - 1, y, 1, -(t_pd - 1j * sx * r_pd))
                add_hop(x, y, 0, x, y, 2, -(t_pd + 1j * sy * r_pd))
                add_hop(x, y, 0, x, y - 1, 2, +(t_pd - 1j * sy * r_pd))
                if sx * sy > 0:
                    add_hop(x, y, 1, x, y, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y - 1, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y, 2, -(t_pp - 1j * sx * r_pp))
                    add_hop(x, y, 1, x, y - 1, 2, -(t_pp + 1j * sx * r_pp))
                elif sx * sy < 0:
                    add_hop(x - 1, y, 1, x, y, 2, -t_pp)
                    add_hop(x, y, 1, x, y - 1, 2, -t_pp)
                    add_hop(x, y, 1, x, y, 2, +(t_pp + 1j * sx * r_pp))
                    add_hop(x - 1, y, 1, x, y - 1, 2, +(t_pp - 1j * sx * r_pp))
                else:
                    add_hop(x, y, 1, x, y, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y - 1, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y, 2, -t_pp)
                    add_hop(x, y, 1, x, y - 1, 2, -t_pp)
                if t_pp2 != 0.0:
                    add_hop(x, y, 1, x + 1, y, 1, t_pp2)
                    add_hop(x, y, 2, x, y + 1, 2, t_pp2)
            else:
                add_hop(x, y, 0, x, y, 1, +t_pd * np.exp(+1j * sx * tdp))
                add_hop(x, y, 0, x - 1, y, 1, -t_pd * np.exp(-1j * sx * tdp))
                add_hop(x, y, 0, x, y, 2, -t_pd * np.exp(+1j * sy * tdp))
                add_hop(x, y, 0, x, y - 1, 2, +t_pd * np.exp(-1j * sy * tdp))
                if sx * sy > 0:
                    add_hop(x, y, 1, x, y, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y - 1, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y, 2, -t_pp * np.exp(-1j * sx * tpp))
                    add_hop(x, y, 1, x, y - 1, 2, -t_pp * np.exp(+1j * sx * tpp))
                elif sx * sy < 0:
                    add_hop(x - 1, y, 1, x, y, 2, -t_pp)
                    add_hop(x, y, 1, x, y - 1, 2, -t_pp)
                    add_hop(x, y, 1, x, y, 2, +t_pp * np.exp(+1j * sx * tpp))
                    add_hop(x - 1, y, 1, x, y - 1, 2, +t_pp * np.exp(-1j * sx * tpp))
                else:
                    add_hop(x, y, 1, x, y, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y - 1, 2, +t_pp)
                    add_hop(x - 1, y, 1, x, y, 2, -t_pp)
                    add_hop(x, y, 1, x, y - 1, 2, -t_pp)
                if t_pp2 != 0.0:
                    add_hop(x, y, 1, x + 1, y, 1, t_pp2 * np.exp(+2j * sx * tdp))
                    add_hop(x, y, 2, x, y + 1, 2, t_pp2 * np.exp(+2j * sy * tdp))
    return blocks


def eval_blocks_H(blocks, k_sc):
    kx0, ky0 = k_sc
    H = blocks[(0, 0)].copy()
    for (wx, wy), B in blocks.items():
        if wx != 0 or wy != 0:
            H += B * np.exp(1j * (wx * kx0 + wy * ky0))
    return H


def build_3band_supercell(Lx, Ly, sx_grid, sy_grid, Phi, params, k_sc=(0.0, 0.0), gauge="pp", fock_r=None):
    return eval_blocks_H(prebuild_3band_supercell(Lx, Ly, sx_grid, sy_grid, Phi, params, gauge, fock_r), k_sc)


# 3A. Exact Inter-Cell Curl-Flux Theorem audit (Peierls pp/dp/sym AND Fock-decoupled)
def audit_plaquette_fluxes(sx, sy, Phi, gauge="pp", fock_r=None):
    Lx0, Ly0 = sx.shape
    sx_t = np.tile(sx, (3 if Lx0 < 3 else 1, 3 if Ly0 < 3 else 1))
    sy_t = np.tile(sy, (3 if Lx0 < 3 else 1, 3 if Ly0 < 3 else 1))
    Lx, Ly = sx_t.shape
    par = PARAM_SETS["Emery_D2"]
    H0 = build_3band_supercell(Lx, Ly, sx_t, sy_t, 0.0, par, (0.0, 0.0), gauge="pp")
    H = build_3band_supercell(Lx, Ly, sx_t, sy_t, Phi, par, (0.0, 0.0), gauge=gauge, fock_r=fock_r)

    def idx(x, y, o):
        return ((x % Lx) * Ly + (y % Ly)) * 3 + o

    def loop_flux(nodes):
        prod = 1.0 + 0.0j
        prod0 = 1.0 + 0.0j
        for k in range(len(nodes)):
            i = idx(*nodes[k]); j = idx(*nodes[(k + 1) % len(nodes)])
            prod *= H[i, j]; prod0 *= H0[i, j]
        return float(np.angle(prod / prod0))

    max_cu_sum = 0.0
    max_o4 = 0.0
    max_cu4o4 = 0.0
    max_stokes_err = 0.0
    o4_vals = set()
    cu4_vals = set()
    for x in range(Lx0):
        for y in range(Ly0):
            f_ul = loop_flux([(x, y, 0), (x, y, 2), (x - 1, y, 1)])
            f_lr = loop_flux([(x, y, 0), (x, y - 1, 2), (x, y, 1)])
            f_ur = loop_flux([(x, y, 0), (x, y, 1), (x, y, 2)])
            f_ll = loop_flux([(x, y, 0), (x - 1, y, 1), (x, y - 1, 2)])
            max_cu_sum = max(max_cu_sum, abs(f_ul + f_lr + f_ur + f_ll))
            f_o4 = loop_flux([(x, y, 1), (x + 1, y, 2), (x, y + 1, 1), (x, y, 2)])
            f_cu4 = loop_flux([(x, y, 0), (x, y, 1), (x + 1, y, 0), (x + 1, y, 2),
                               (x + 1, y + 1, 0), (x, y + 1, 1), (x, y + 1, 0), (x, y, 2)])
            f_4tri = (loop_flux([(x, y, 0), (x, y, 1), (x, y, 2)]) +
                      loop_flux([(x + 1, y, 0), (x + 1, y, 2), (x, y, 1)]) +
                      loop_flux([(x + 1, y + 1, 0), (x, y + 1, 1), (x + 1, y, 2)]) +
                      loop_flux([(x, y + 1, 0), (x, y, 2), (x, y + 1, 1)]))
            err = abs(np.angle(np.exp(1j * (f_cu4 - f_o4 - f_4tri))))
            max_stokes_err = max(max_stokes_err, err)
            max_o4 = max(max_o4, abs(f_o4))
            max_cu4o4 = max(max_cu4o4, abs(f_cu4))
            o4_vals.add(round(abs(f_o4), 3))
            cu4_vals.add(round(abs(f_cu4), 3))
    return max_cu_sum, max_o4, max_cu4o4, max_stokes_err, sorted(o4_vals), sorted(cu4_vals)


print("3A. Inter-Cell Curl-Flux & Stokes Identity Audit (Peierls Phi=0.40 rad & Fock r/t=0.25, 0.30):")
for name, (sx, sy), exp_o4_pp, exp_cu4_dp in [
    ("Uniform q=0 (1x1)",     (np.array([[1.0]]), np.array([[1.0]])), 0.0, 0.0),
    ("True Vortex P=1 (2x2)", make_true_vortex(1),                    1.6, 1.6),
    ("True Vortex P=2 (4x4)", make_true_vortex(2),                    1.6, 1.6),
    ("True Vortex P=4 (8x8)", make_true_vortex(4),                    1.6, 1.6),
    ("Radial Sink P=2 (4x4)", make_radial_sink(2),                    0.0, 0.0),
]:
    c_pp, o4_pp, cu4_pp, st_pp, o4_set_pp, _ = audit_plaquette_fluxes(sx, sy, 0.40, "pp")
    c_dp, o4_dp, cu4_dp, st_dp, _, cu4_set_dp = audit_plaquette_fluxes(sx, sy, 0.40, "dp")
    assert c_pp < 1e-13 and c_dp < 1e-13 and st_pp < 1e-13 and st_dp < 1e-13
    assert abs(o4_pp - exp_o4_pp) < 1e-12 and cu4_pp < 1e-12
    assert o4_dp < 1e-12 and abs(cu4_dp - exp_cu4_dp) < 1e-12
    print(f"  {name:22s}: [pp] |O4| in {o4_set_pp}, |Cu4O4|={cu4_pp:.3f} | [dp] |O4|={o4_dp:.3f}, |Cu4O4| in {cu4_set_dp} rad (Stokes err < 1e-13)")

sx4, sy4 = make_true_vortex(4)
for rf in [0.20, 0.25, 0.30, 0.50]:
    c_f, o4_f, cu4_f, st_f, o4_sf, cu4_sf = audit_plaquette_fluxes(sx4, sy4, 0.0, fock_r=(rf * 1.30, rf * 0.65))
    assert c_f < 1e-13 and st_f < 1e-13
    th = np.arctan(rf)
    print(f"  Fock P=4 r/t={rf:.2f} (Phi_tri=3*atan={3*th:.3f}): |O4| in {o4_sf}, |Cu4O4| in {cu4_sf} rad (Stokes err={st_f:.1e})")


# 3B. Converged mu solver (denser Nk_sc = 10 for 8x8 supercells) & Unclipped Whole-Cut Spectral Unfolding
def compute_sc_mu(Lx, Ly, blocks, p_hole=0.12, Nk_sc=None, kT=0.0, check_d4=True):
    """
    Self-consistent chemical potential on a dense mini-BZ grid (default 10x10 for 8x8 -> 80x80 effective primitive BZ).
    Automatically verifies exact D4 (8-fold) eigenvalue symmetry at runtime to fold even-Nk grids to the 1/8 IBZ
    (exact to <1e-13, ~6.7x speedup), falling back to the full mini-BZ whenever symmetry is absent (e.g. disordered).
    """
    if Nk_sc is None:
        Nk_sc = 10 if Lx == 8 else (6 if Lx == 12 else (8 if Lx == 10 else max(6, int(round(64 / Lx)))))
    ks = np.linspace(-np.pi, np.pi, Nk_sc, endpoint=False) + np.pi / Nk_sc
    use_d4 = False
    if check_d4 and (Nk_sc % 2 == 0) and Nk_sc >= 4:
        e_ref = np.linalg.eigvalsh(eval_blocks_H(blocks, (0.37, 1.13)))
        e_mx  = np.linalg.eigvalsh(eval_blocks_H(blocks, (-0.37, 1.13)))
        e_sw  = np.linalg.eigvalsh(eval_blocks_H(blocks, (1.13, 0.37)))
        if max(float(np.max(np.abs(e_ref - e_mx))), float(np.max(np.abs(e_ref - e_sw)))) < 1e-11:
            use_d4 = True

    if use_d4:
        ks_pos = ks[ks > 0.0]
        ev_list = []
        for ix, kx in enumerate(ks_pos):
            for iy in range(ix, len(ks_pos)):
                ky = ks_pos[iy]
                ev = np.linalg.eigvalsh(eval_blocks_H(blocks, (kx, ky)))
                mult = 4 if ix == iy else 8
                ev_list.append(np.repeat(ev, mult))
        all_ev = np.sort(np.concatenate(ev_list))
    else:
        all_ev = [np.linalg.eigvalsh(eval_blocks_H(blocks, (kx, ky))) for kx in ks for ky in ks]
        all_ev = np.sort(np.concatenate(all_ev))

    target = (1.0 + p_hole) / 6.0 * len(all_ev)
    if kT <= 0.0:
        idx_f = int(round(target))
        return float(0.5 * (all_ev[idx_f - 1] + all_ev[idx_f]))
    def f(mu):
        x = np.clip((all_ev - mu) / kT, -100.0, 100.0)
        return float(np.sum(1.0 / (1.0 + np.exp(x))) - target)
    return float(brentq(f, all_ev[0] - 0.5, all_ev[-1] + 0.5))


def eval_A_point(Lx, Ly, blocks, bare_blocks, mu_sc, kpt, w_grid, gamma, xs, ys):
    H = eval_blocks_H(blocks, (kpt[0] * Lx, kpt[1] * Ly))
    ev, ec = eigh(H)
    _, u0 = eigh(eval_blocks_H(bare_blocks, kpt))
    u_b0 = u0[:, 0]
    phase = np.exp(1j * (kpt[0] * xs + kpt[1] * ys)).ravel() / np.sqrt(Lx * Ly)
    psi_p = np.zeros(3 * Lx * Ly, dtype=complex)
    for o in range(3):
        psi_p[o::3] = phase * u_b0[o]
    wt = np.abs(ec.conj().T @ psi_p)**2
    mask = wt > 1e-7
    wt_m = wt[mask]
    ev_m = ev[mask]
    diff = (w_grid[:, None] + mu_sc) - ev_m[None, :]
    return np.sum(wt_m[None, :] * (gamma / np.pi) / (diff**2 + gamma**2), axis=1)


def scan_cut_whole(Lx, Ly, blocks, bare_blocks, mu_sc, path_fn, s_min, s_max, w_grid, gamma=0.020,
                   n_coarse=66, n_refine=21):
    """
    Exact whole-cut spectral scan over the full unclipped energy window [-1.0, +1.0] eV:
      Pass 1: full eigh at n_coarse points across [s_min, s_max] -> locates global min |w_peak| AND max A(k,0).
      Pass 2: fine local refinement (n_refine pts) around s_min_gap (and around s_max_A0 if distinct) to eliminate
              discrete s-grid jitter (especially on steep nodal crossings).
    Note on energy sign: hole energy w_hole = E_hole - mu; electron ARPES energy w_elec = -w_hole.
    """
    A0_0 = 1.0 / (np.pi * gamma)
    i0 = np.argmin(np.abs(w_grid))
    xs, ys = np.meshgrid(np.arange(Lx), np.arange(Ly), indexing="ij")
    s_coarse = np.linspace(s_min, s_max, n_coarse)
    ds = s_coarse[1] - s_coarse[0]

    min_gap = 1e9; s_mg = 0.0; wpk_mg = 0.0; a0_mg = 0.0; a0am_mg = 0.0; am_mg = 0.0
    best_A0 = -1.0; s_kg = 0.0; wpk_kg = 0.0; a0am_kg = 0.0

    def eval_and_update(s_list):
        nonlocal min_gap, s_mg, wpk_mg, a0_mg, a0am_mg, am_mg, best_A0, s_kg, wpk_kg, a0am_kg
        for s in s_list:
            A = eval_A_point(Lx, Ly, blocks, bare_blocks, mu_sc, path_fn(s), w_grid, gamma, xs, ys)
            r0 = float(A[i0] / A0_0)
            rm = float(A.max() / A0_0)
            wpk = round(float(w_grid[np.argmax(A)] * 1e3), 6)  # hole energy [meV]; electron ARPES energy = -wpk
            if abs(wpk) < min_gap:
                min_gap = abs(wpk); s_mg = float(s); wpk_mg = wpk
                a0_mg = r0; a0am_mg = float(r0 / rm); am_mg = rm
            if r0 > best_A0:
                best_A0 = r0; s_kg = float(s); wpk_kg = wpk; a0am_kg = float(r0 / rm)

    eval_and_update(s_coarse)
    s_mg0, s_kg0 = s_mg, s_kg
    if n_refine > 0:
        eval_and_update(np.linspace(max(s_min, s_mg0 - 1.5 * ds), min(s_max, s_mg0 + 1.5 * ds), n_refine))
        if abs(s_kg0 - s_mg0) > 1.5 * ds:
            eval_and_update(np.linspace(max(s_min, s_kg0 - 1.5 * ds), min(s_max, s_kg0 + 1.5 * ds), 11))

    return dict(
        min_gap_meV=min_gap, s_mg=s_mg, wpk_hole_mg=wpk_mg, wpk_elec_mg=-wpk_mg,
        a0_at_mg=a0_mg, a0am_at_mg=a0am_mg, am_at_mg=am_mg,
        max_A0_ratio=best_A0, s_kg=s_kg, wpk_hole_kg=wpk_kg, A0_over_Amax=a0am_kg
    )


def an_L_path(s):
    return (np.pi + s * np.pi, 0.0) if s < 0 else (np.pi, s * np.pi)


def an_y_path(s):
    return (0.0, np.pi + s * np.pi) if s < 0 else (s * np.pi, np.pi)


def node_path_p(s):
    return (s * np.pi, s * np.pi)


def node_path_m(s):
    return (s * np.pi, -s * np.pi)


w_wide = np.linspace(-1.0, 1.0, 2001)   # 1 meV grid over [-1, +1] eV (zero peak clipping!)
gamma_3b = 0.020
par_d2 = PARAM_SETS["Emery_D2"]
bare_blk_d2 = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par_d2, "pp")
Z_d2 = Z_ARPES_MAP["Emery_D2"]

# ------------------------------------------------------------------------------
# 3B. DENSE r/t SCAN ON EMERY_D2 8x8 (P=4) TRUE-VORTEX FOCK (p=0.12, 10x10 mu, WHOLE CUT)
# ------------------------------------------------------------------------------
print("\n3B. DENSE r/t SCAN: Emery_D2 8x8 (P=4) True-Vortex Fock (p=0.12, 10x10 mu grid, whole cut, w in [-1,1] eV, gamma=20 meV):")
print(f"  [Note: w_e = -w_hole is electron ARPES binding energy (<0 occupied); conservative Z_vmid(Emery_D2) = {Z_d2:.4f}, Z_occ = {Z_OCC_MAP['Emery_D2']:.4f}]")
print(f"  {'r/t':>5s} {'M_c(uB)':>7s} {'mu_10':>9s} | {'AN_gap':>6s} {'w_e(mg)':>7s} {'s_mg':>6s} {'A_mg/A0':>7s} {'A0/Am':>6s} {'maxA/A0':>7s} {'Z*AN':>5s} | {'N_gap':>5s} {'N_A/A0':>6s} {'N_0/m':>6s}")

rt_scan_grid = [0.05, 0.10, 0.15, 0.20, 0.22, 0.23, 0.24, 0.25, 0.26, 0.27, 0.28, 0.30, 0.32, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]
rt_scan_results = {}
blk_cache_fock = {}
for rf in rt_scan_grid:
    fr = (rf * 1.30, rf * 0.65)
    Mc = uniform_3band_solve(par_d2, 0.0, Nk=100, fock_r=fr)["M_eff"]
    blk = prebuild_3band_supercell(8, 8, sx4, sy4, 0.0, par_d2, fock_r=fr)
    mu10 = compute_sc_mu(8, 8, blk, 0.12, Nk_sc=10)
    rAN = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rNp = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    rt_scan_results[rf] = (Mc, mu10, rAN, rNp)
    blk_cache_fock[rf] = blk
    print(f"  {rf:5.2f} {Mc:7.4f} {mu10:+9.5f} | {rAN['min_gap_meV']:5.1f}  {rAN['wpk_elec_mg']:+7.1f} {rAN['s_mg']:+6.3f} "
          f"{rAN['a0_at_mg']:7.3f} {rAN['a0am_at_mg']:6.3f} {rAN['max_A0_ratio']:7.3f} {Z_d2*rAN['min_gap_meV']:5.1f} | "
          f"{rNp['min_gap_meV']:5.1f} {rNp['max_A0_ratio']:6.3f} {rNp['A0_over_Amax']:6.3f}")

# Verify reviewer's key finding quantitatively: bare AN gap reaches >=35 meV across r/t=0.23-0.27 with gapless node,
# while Z_ARPES * Delta_AN remains strictly < 20 meV across the entire coherent-node window (and even up to r/t=0.60)!
assert rt_scan_results[0.23][2]["min_gap_meV"] >= 35.0 and rt_scan_results[0.23][3]["min_gap_meV"] <= 3.0
assert rt_scan_results[0.25][2]["min_gap_meV"] >= 35.0 and rt_scan_results[0.25][3]["min_gap_meV"] <= 3.0
assert rt_scan_results[0.27][2]["min_gap_meV"] >= 35.0 and rt_scan_results[0.27][3]["min_gap_meV"] <= 3.0
coherent_rows = [(rf, res) for rf, res in rt_scan_results.items() if res[3]["min_gap_meV"] <= 5.0 and res[3]["max_A0_ratio"] >= 0.40]
peak_coh_rf, peak_coh_res = max(coherent_rows, key=lambda x: x[1][2]["min_gap_meV"])
peak_bare = peak_coh_res[2]["min_gap_meV"]
assert peak_bare >= 36.0
assert Z_d2 * max(res[2]["min_gap_meV"] for res in rt_scan_results.values()) < 20.0
# Single-point spectral anatomy checks (r/t=0.25 occ/unocc peaks & shadow band at s=+0.22; r/t=0.30 at s=+0.100):
xs8, ys8 = np.meshgrid(np.arange(8), np.arange(8), indexing="ij")
A0_3b = 1.0 / (np.pi * gamma_3b)
i0_3b = int(np.argmin(np.abs(w_wide)))
A_25_100 = eval_A_point(8, 8, blk_cache_fock[0.25], bare_blk_d2, rt_scan_results[0.25][1], an_L_path(0.100), w_wide, gamma_3b, xs8, ys8)
w_occ_25 = -float(w_wide[w_wide > 0][np.argmax(A_25_100[w_wide > 0])] * 1e3)
w_unocc_25 = -float(w_wide[w_wide < 0][np.argmax(A_25_100[w_wide < 0])] * 1e3)
A_25_220 = eval_A_point(8, 8, blk_cache_fock[0.25], bare_blk_d2, rt_scan_results[0.25][1], an_L_path(0.220), w_wide, gamma_3b, xs8, ys8)
w_dom_220 = float(w_wide[np.argmax(A_25_220)] * 1e3)
A_30_100 = eval_A_point(8, 8, blk_cache_fock[0.30], bare_blk_d2, rt_scan_results[0.30][1], an_L_path(0.100), w_wide, gamma_3b, xs8, ys8)
w_e_30_100 = -float(w_wide[np.argmax(A_30_100)] * 1e3)
print(f"\n  [Coherent-node peak (N_gap<=5 meV, N_A/A0>=0.40, Nk=10)]: r/t={peak_coh_rf:.2f} -> "
      f"bare AN={peak_bare:.1f} meV (N={peak_coh_res[3]['min_gap_meV']:.1f} meV); "
      f"r/t=0.25 -> bare AN={rt_scan_results[0.25][2]['min_gap_meV']:.1f} meV (N={rt_scan_results[0.25][3]['min_gap_meV']:.1f} meV).")
print(f"  [Spectral anatomy]: r/t=0.25 s=+0.100 w_e(occ/unocc)={w_occ_25:+.1f}/{w_unocc_25:+.1f} meV | "
      f"s=+0.220 shadow A(0)/A0={A_25_220[i0_3b]/A0_3b:.3f}, dom w_hole={w_dom_220:+.1f} meV | "
      f"r/t=0.30 s=+0.100 w_e={w_e_30_100:+.1f} meV.")
print(f"  [Z_ARPES sensitivity on bare {peak_bare:.1f} meV peak (p=0.12)]: "
      f"Z_DMFT=0.22 -> {0.22*peak_bare:.1f} meV | Z_occ=0.268/Z_vF=0.270 -> {Z_OCC_MAP['Emery_D2']*peak_bare:.1f}/{Z_VF_MAP['Emery_D2']*peak_bare:.1f} meV | "
      f"Z_vmid=0.347 -> {Z_d2*peak_bare:.1f} meV | above-kink Z_hi=0.58-0.68 -> {0.579*peak_bare:.1f}-{0.676*peak_bare:.1f} meV | "
      f"p=0.12 threshold for 35 meV: Z_min = {35.0/peak_bare:.2f} (0.90 at 39 meV continuum).")

# ------------------------------------------------------------------------------
# 3C. CONVERGENCE, SYMMETRY, GAMMA, SC-MOMENT, SYM-PEIERLS, PERIOD & DOPING AUDITS
# ------------------------------------------------------------------------------
print("\n3C. Convergence & Mechanism Audits (mu-grid Nk=4/10/12/16 & kT=5meV, gamma, AN_x=AN_y, sym-Peierls, P=2..5, p=0.08..0.15, non-uniform Z):")
print("  (i) mu-grid convergence & continuum limit (kT=5 meV) at r/t = 0.24, 0.25, 0.27, 0.30, 0.50:")
for rf in [0.24, 0.25, 0.27, 0.30, 0.50]:
    blk = blk_cache_fock[rf]
    row_strs = []
    for Nk, kT, tag in [(4, 0.0, "4x4"), (10, 0.0, "10x10"), (12, 0.0, "12x12"), (16, 0.0, "16x16"), (10, 0.005, "10x10+5meV")]:
        if Nk == 10 and kT == 0.0:
            rAN, rNp = rt_scan_results[rf][2], rt_scan_results[rf][3]
        else:
            mu_k = compute_sc_mu(8, 8, blk, 0.12, Nk_sc=Nk, kT=kT)
            rAN = scan_cut_whole(8, 8, blk, bare_blk_d2, mu_k, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
            rNp = scan_cut_whole(8, 8, blk, bare_blk_d2, mu_k, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
        row_strs.append(f"{tag}: AN={rAN['min_gap_meV']:.0f}/N={rNp['min_gap_meV']:.0f}")
    print(f"      r/t={rf:.2f} -> " + " | ".join(row_strs))

print("  (ii) Broadening (gamma=5 vs 20 meV), exact C4/nodal symmetry (AN_x=AN_y, N+=N-), & sym-Peierls equivalence at r/t=0.25, 0.30:")
for rf in [0.25, 0.30]:
    blk = blk_cache_fock[rf]
    _, mu10, rAx, rNp = rt_scan_results[rf]
    rAy = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, an_y_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rNm = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, node_path_m, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    assert abs(rAx["min_gap_meV"] - rAy["min_gap_meV"]) < 1e-6 and abs(rNp["min_gap_meV"] - rNm["min_gap_meV"]) < 1e-6
    rA_g5 = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, an_L_path, -0.30, 0.35, w_wide, 0.005, n_coarse=51, n_refine=17)
    # Compare with pure-Peierls sym gauge at identical triangle flux Phi = 3*arctan(rf) (no bond-amplitude modulation!)
    Phi_eq = 3.0 * np.arctan(rf)
    blk_sym = prebuild_3band_supercell(8, 8, sx4, sy4, Phi_eq, par_d2, gauge="sym")
    mu_sym = compute_sc_mu(8, 8, blk_sym, 0.12, Nk_sc=10)
    rA_sym = scan_cut_whole(8, 8, blk_sym, bare_blk_d2, mu_sym, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rN_sym = scan_cut_whole(8, 8, blk_sym, bare_blk_d2, mu_sym, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    assert abs(rA_sym["min_gap_meV"] - rAx["min_gap_meV"]) <= 2.0
    print(f"      r/t={rf:.2f}: gamma=20 AN={rAx['min_gap_meV']:.1f}, gamma=5 AN={rA_g5['min_gap_meV']:.1f} (A_mg/A0={rA_g5['a0_at_mg']:.3f}) "
          f"| Peierls-sym (Phi={Phi_eq:.3f}): AN={rA_sym['min_gap_meV']:.1f}, N={rN_sym['min_gap_meV']:.1f} meV [AN_x=AN_y, N+=N-]")

print("  (iii) Supercell-internal orbital moments (Emery_D2 Fock P=4 8x8, Nk=6 density matrix):")
def idx8(x, y, o):
    return ((x % 8) * 8 + (y % 8)) * 3 + o

for rf in [0.25, 0.30]:
    blk = blk_cache_fock[rf]
    mu10 = rt_scan_results[rf][1]
    ks6 = np.linspace(-np.pi, np.pi, 6, endpoint=False) + np.pi / 6
    rho_blks = {k: np.zeros((192, 192), dtype=complex) for k in blk}
    for kx in ks6:
        for ky in ks6:
            ev, ec = eigh(eval_blocks_H(blk, (kx, ky)))
            occ = (ev <= mu10).astype(float)
            rho_k = (ec * occ[None, :]) @ ec.conj().T
            for (wx, wy) in blk:
                rho_blks[(wx, wy)] += rho_k * np.exp(-1j * (wx * kx + wy * ky)) / 36.0
    M_cells = np.zeros((8, 8))
    for x in range(8):
        for y in range(8):
            def bond_J(x1, y1, o1, x2, y2, o2):
                wx = (x2 // 8) - (x1 // 8); wy = (y2 // 8) - (y1 // 8)
                i, j = idx8(x1, y1, o1), idx8(x2, y2, o2)
                return float(-4.0 * np.imag(blk[(wx, wy)][i, j] * np.conj(rho_blks[(wx, wy)][i, j])))
            if sx4[x, y] * sy4[x, y] > 0:
                J1, J2 = bond_J(x - 1, y, 1, x, y, 2), bond_J(x, y, 1, x, y - 1, 2)
            else:
                J1, J2 = bond_J(x, y, 1, x, y, 2), bond_J(x - 1, y, 1, x, y - 1, 2)
            M_cells[x, y] = MUB_PER_EV * 0.5 * (abs(J1) + abs(J2))
    print(f"      r/t={rf:.2f}: SC mean M_c={M_cells.mean():.4f} mu_B (bulk={M_cells[1,1]:.4f}, core={M_cells[3,3]:.4f}; uniform={rt_scan_results[rf][0]:.4f} mu_B)")

print("  (iv) Period commensuration (P=2, 3, 4, 5 at p=0.12) & Doping sensitivity (p=0.08, 0.10, 0.12, 0.15 at P=4) for r/t=0.25, 0.30:")
for P in [2, 3, 4, 5]:
    L = 2 * P
    sxp, syp = make_true_vortex(P)
    Nk_p = 10 if L == 8 else (8 if L == 10 else max(8, int(round(64 / L))))
    out_p = []
    for rf in [0.25, 0.30]:
        if P == 4:
            rAN, rNp = rt_scan_results[rf][2], rt_scan_results[rf][3]
        else:
            blk = prebuild_3band_supercell(L, L, sxp, syp, 0.0, par_d2, fock_r=(rf * 1.30, rf * 0.65))
            mu_p = compute_sc_mu(L, L, blk, 0.12, Nk_sc=Nk_p)
            nc_a = 31 if L == 10 else 51
            nc_n = 21 if L == 10 else 25
            nr_p = 11 if L == 10 else 17
            rAN = scan_cut_whole(L, L, blk, bare_blk_d2, mu_p, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=nc_a, n_refine=nr_p)
            rNp = scan_cut_whole(L, L, blk, bare_blk_d2, mu_p, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=nc_n, n_refine=nr_p)
        out_p.append(f"r/t={rf:.2f}: AN={rAN['min_gap_meV']:4.1f}/N={rNp['min_gap_meV']:3.1f} meV")
        if P in (2, 5):
            assert rAN["min_gap_meV"] < 10.0
    print(f"      P={P} ({L:2d}x{L:2d}, Nk={Nk_p:2d}): " + " | ".join(out_p))

for rf in [0.25, 0.30]:
    blk = blk_cache_fock[rf]
    out_d = []
    for p_hole in [0.08, 0.10, 0.12, 0.15]:
        if p_hole == 0.12:
            rAN, rNp = rt_scan_results[rf][2], rt_scan_results[rf][3]
        else:
            mu_p = compute_sc_mu(8, 8, blk, p_hole, Nk_sc=10)
            rAN = scan_cut_whole(8, 8, blk, bare_blk_d2, mu_p, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
            rNp = scan_cut_whole(8, 8, blk, bare_blk_d2, mu_p, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
        out_d.append(f"p={p_hole:.2f}: AN={rAN['min_gap_meV']:4.1f}(Z={Z_d2*rAN['min_gap_meV']:4.1f})/N={rNp['min_gap_meV']:3.1f}")
    print(f"      Doping (P=4, r/t={rf:.2f}): " + " | ".join(out_d))

# Underdoped drifting-r/t peaks (if r/t grows with underdoping):
drift_strs = []
for p_hole, rf in [(0.10, 0.32), (0.08, 0.40)]:
    blk = blk_cache_fock[rf]
    mu_p = compute_sc_mu(8, 8, blk, p_hole, Nk_sc=10)
    rAN = scan_cut_whole(8, 8, blk, bare_blk_d2, mu_p, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rNp = scan_cut_whole(8, 8, blk, bare_blk_d2, mu_p, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    _, _, cu4_m, _, _, _ = audit_plaquette_fluxes(sx4, sy4, 0.0, fock_r=(rf * 1.30, rf * 0.65))
    drift_strs.append(f"p={p_hole:.2f},r/t={rf:.2f}: AN={rAN['min_gap_meV']:4.1f}(Z_occ={Z_OCC_MAP['Emery_D2']*rAN['min_gap_meV']:4.1f},Z_vmid={Z_d2*rAN['min_gap_meV']:4.1f})/N={rNp['min_gap_meV']:3.1f}(N_A0={rNp['max_A0_ratio']:.3f},|Cu4O4|={cu4_m:.2f})")
print("      Doping (P=4, drifting r/t): " + " | ".join(drift_strs))

print(f"  (v) Non-uniform Z renormalization check at Emery_D2 P=4 r/t=0.25 (Z = Z_vmid = {Z_d2:.3f}, keeping r bare):")
for label, sc_Delta in [("H(Zt, ZDelta; r)", Z_d2 * 2.00), ("H(Zt, Delta; r)", 2.00)]:
    par_nu = dict(t_pd=Z_d2 * 1.30, t_pp=Z_d2 * 0.65, t_pp2=0.0, Delta=sc_Delta)
    bare_nu = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par_nu, "pp")
    blk_nu = prebuild_3band_supercell(8, 8, sx4, sy4, 0.0, par_nu, fock_r=(0.25 * 1.30, 0.25 * 0.65))
    mu_nu = compute_sc_mu(8, 8, blk_nu, 0.12, Nk_sc=10)
    rAN_nu = scan_cut_whole(8, 8, blk_nu, bare_nu, mu_nu, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rNp_nu = scan_cut_whole(8, 8, blk_nu, bare_nu, mu_nu, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    assert rAN_nu["min_gap_meV"] < 30.0 and rNp_nu["min_gap_meV"] > 40.0
    print(f"      {label:17s}: AN={rAN_nu['min_gap_meV']:4.1f} meV (A_mg/A0={rAN_nu['a0_at_mg']:.3f}) | N={rNp_nu['min_gap_meV']:4.1f} meV (N_A0={rNp_nu['max_A0_ratio']:.3f})")

# ------------------------------------------------------------------------------
# 3D. FULL DETERMINISTIC TEXTURE MATRIX & CROSS-MODEL SCANS (CONVERGED mu & WHOLE CUT)
# ------------------------------------------------------------------------------
print("\n3D. Converged 3-Band Supercell Spectral Unfolding Matrix (p=0.12, dense mu grid, whole cut, w in [-1,1] eV):")
dp_p4_cache = {}
for pname in ["Emery_D2", "Weber14_Cu4s"]:
    par = PARAM_SETS[pname]
    bare_blk = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par, "pp")
    print(f"\n  --- Model: {pname} (Z_vmid = {Z_ARPES_MAP[pname]:.3f}, Z_occ = {Z_OCC_MAP[pname]:.3f}) ---")
    for Phi in [0.40, 0.80, 1.20]:
        Mc_u = uniform_3band_solve(par, Phi, Nk=80)["M_eff"]
        print(f"  [Phi = {Phi:.2f} rad, uniform M_c^eff = {Mc_u:.4f} mu_B]")
        print(f"    {'Texture':24s} {'g':2s} | {'AN gap':>7s} {'AN A_mg/0':>9s} {'AN A0/Am':>8s} {'s_mg':>6s} | {'N+ gap':>7s} {'N+ A0/A0b':>9s} {'N+ A0/Am':>8s}")
        specs = [
            ("Uniform q=0 (1x1)",      (np.array([[1.0]]), np.array([[1.0]])), ["pp"]),
            ("True Vortex P=1 (2x2)",  make_true_vortex(1),                    ["pp", "dp"]),
            ("True Vortex P=2 (4x4)",  make_true_vortex(2),                    ["pp", "dp"]),
            ("True Vortex P=4 (8x8)",  make_true_vortex(4),                    ["pp", "dp"]),
            ("Radial Sink P=4 (8x8)",  make_radial_sink(4),                    ["pp"]),
            ("Bounoua Hybrid (12x12)", make_bounoua_hybrid(12, 3),             ["pp"]),
        ]
        for tname, (sxg, syg), gauges in specs:
            Lx, Ly = sxg.shape
            nc_an = 31 if Lx == 12 else 51
            nc_n  = 25 if Lx == 12 else 25
            nr_an = 13 if Lx == 12 else 17
            nr_n  = 15 if Lx == 12 else 19
            for g in gauges:
                blk = prebuild_3band_supercell(Lx, Ly, sxg, syg, Phi, par, gauge=g)
                mu_sc = compute_sc_mu(Lx, Ly, blk, 0.12)
                rAN = scan_cut_whole(Lx, Ly, blk, bare_blk, mu_sc, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=nc_an, n_refine=nr_an)
                rNp = scan_cut_whole(Lx, Ly, blk, bare_blk, mu_sc, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=nc_n, n_refine=nr_n)
                if g == "pp":
                    assert rAN["min_gap_meV"] < 15.0, f"Unexpected pp AN gap in {pname} {tname} Phi={Phi}: {rAN}"
                assert Z_ARPES_MAP[pname] * rAN["min_gap_meV"] < 20.0
                if tname == "True Vortex P=4 (8x8)" and g == "dp":
                    dp_p4_cache[(pname, Phi)] = (rAN, rNp)
                print(f"    {tname:24s} {g:2s} | {rAN['min_gap_meV']:5.1f}meV {rAN['a0_at_mg']:9.3f} {rAN['a0am_at_mg']:8.3f} {rAN['s_mg']:+6.2f} | "
                      f"{rNp['min_gap_meV']:5.1f}meV {rNp['max_A0_ratio']:9.3f} {rNp['A0_over_Amax']:8.3f}")

print("\n3E. Cross-Model P=4 (8x8, Nk=10, p=0.12) Scans & Disordered 10x10 Ensembles:")
# Emery_D2 dp Phi-scan
print("  Emery_D2 dp P=4 Phi-scan (Nk=10, whole cut):")
dp_d2_max = 0.0
for Phi in [0.20, 0.30, 0.35, 0.40, 0.50, 0.60, 0.80, 1.00, 1.20]:
    if ("Emery_D2", Phi) in dp_p4_cache:
        rAN, rNp = dp_p4_cache[("Emery_D2", Phi)]
    else:
        blk = prebuild_3band_supercell(8, 8, sx4, sy4, Phi, par_d2, gauge="dp")
        mu10 = compute_sc_mu(8, 8, blk, 0.12, Nk_sc=10)
        rAN = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
        rNp = scan_cut_whole(8, 8, blk, bare_blk_d2, mu10, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    dp_d2_max = max(dp_d2_max, rAN["min_gap_meV"])
    print(f"    Phi={Phi:.2f}: AN={rAN['min_gap_meV']:4.1f} meV (Z*AN={Z_d2*rAN['min_gap_meV']:4.1f}, A_mg/A0={rAN['a0_at_mg']:.3f}) | N={rNp['min_gap_meV']:4.1f} meV (N_A0={rNp['max_A0_ratio']:.3f})")
assert dp_d2_max < 26.0

# Weber14_Cu4s Fock & dp P=4
par_w14 = PARAM_SETS["Weber14_Cu4s"]
bare_w14 = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par_w14, "pp")
Z_w14 = Z_ARPES_MAP["Weber14_Cu4s"]
Z_w14_occ = Z_OCC_MAP["Weber14_Cu4s"]
print(f"  Weber14_Cu4s P=4 Fock r/t-scan & high-Phi dp check (Z_vmid={Z_w14:.3f}, Z_occ={Z_w14_occ:.3f}, Nk=10, whole cut):")
for rf in [0.20, 0.25, 0.30, 0.35, 0.40, 0.42, 0.43, 0.45, 0.50]:
    blk = prebuild_3band_supercell(8, 8, sx4, sy4, 0.0, par_w14, fock_r=(rf * par_w14["t_pd"], rf * par_w14["t_pp"]))
    mu10 = compute_sc_mu(8, 8, blk, 0.12, Nk_sc=10)
    rAN = scan_cut_whole(8, 8, blk, bare_w14, mu10, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rNp = scan_cut_whole(8, 8, blk, bare_w14, mu10, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    assert Z_w14 * rAN["min_gap_meV"] < 26.0 and Z_w14_occ * rAN["min_gap_meV"] < 15.0
    print(f"    Weber14 Fock r/t={rf:.2f}: AN={rAN['min_gap_meV']:4.1f} meV (Z_occ={Z_w14_occ*rAN['min_gap_meV']:4.1f}, Z_vmid={Z_w14*rAN['min_gap_meV']:4.1f}, A_mg/A0={rAN['a0_at_mg']:.3f}) | N={rNp['min_gap_meV']:4.1f} meV (N_A0={rNp['max_A0_ratio']:.3f})")
for Phi in [1.20, 1.30, 1.40]:
    if ("Weber14_Cu4s", Phi) in dp_p4_cache:
        rAN, rNp = dp_p4_cache[("Weber14_Cu4s", Phi)]
    else:
        blk = prebuild_3band_supercell(8, 8, sx4, sy4, Phi, par_w14, gauge="dp")
        mu10 = compute_sc_mu(8, 8, blk, 0.12, Nk_sc=10)
        rAN = scan_cut_whole(8, 8, blk, bare_w14, mu10, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=66, n_refine=21)
        rNp = scan_cut_whole(8, 8, blk, bare_w14, mu10, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=36, n_refine=25)
    print(f"    Weber14 dp   Phi={Phi:.2f}: AN={rAN['min_gap_meV']:4.1f} meV (Z_occ={Z_w14_occ*rAN['min_gap_meV']:4.1f}, Z_vmid={Z_w14*rAN['min_gap_meV']:4.1f}, A_mg/A0={rAN['a0_at_mg']:.3f}) | N={rNp['min_gap_meV']:5.1f} meV (N_A0={rNp['max_A0_ratio']:.3f})")

# Weber09_LDA Fock P=4
par_w09 = PARAM_SETS["Weber09_LDA"]
bare_w09 = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par_w09, "pp")
Z_w09 = Z_ARPES_MAP["Weber09_LDA"]
print(f"  Weber09_LDA P=4 Fock r/t-scan (Z_vmid={Z_w09:.3f}, Z_occ={Z_OCC_MAP['Weber09_LDA']:.3f}, Nk=10, whole cut):")
for rf in [0.20, 0.25, 0.30, 0.40, 0.50]:
    blk = prebuild_3band_supercell(8, 8, sx4, sy4, 0.0, par_w09, fock_r=(rf * par_w09["t_pd"], rf * par_w09["t_pp"]))
    mu10 = compute_sc_mu(8, 8, blk, 0.12, Nk_sc=10)
    rAN = scan_cut_whole(8, 8, blk, bare_w09, mu10, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=51, n_refine=17)
    rNp = scan_cut_whole(8, 8, blk, bare_w09, mu10, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=19)
    assert rAN["min_gap_meV"] < 20.0
    print(f"    Weber09 Fock r/t={rf:.2f}: AN={rAN['min_gap_meV']:4.1f} meV (Z*AN={Z_w09*rAN['min_gap_meV']:4.1f}, A_mg/A0={rAN['a0_at_mg']:.3f}) | N={rNp['min_gap_meV']:4.1f} meV (N_A0={rNp['max_A0_ratio']:.3f})")

# Disordered 10x10 short-range domains (Emery_D2, pp & Fock r/t=0.25)
print("  Disordered 10x10 short-range domains (xi=2.5a, 4 seeds, Nk=6, whole cut, Emery_D2):")
for label, Phi_d, fr_d in [("pp Phi=0.40", 0.40, None), ("pp Phi=0.80", 0.80, None), ("Fock r/t=0.25", 0.0, (0.25 * 1.30, 0.25 * 0.65))]:
    an_g, an_a, n_g, n_a = [], [], [], []
    for sd in range(4):
        sxg, syg = make_random_domains(10, xi=2.5, seed=200 + sd)
        blk = prebuild_3band_supercell(10, 10, sxg, syg, Phi_d, par_d2, gauge="pp", fock_r=fr_d)
        mu_d = compute_sc_mu(10, 10, blk, 0.12, Nk_sc=6, check_d4=False)
        rAN = scan_cut_whole(10, 10, blk, bare_blk_d2, mu_d, an_L_path, -0.30, 0.35, w_wide, gamma_3b, n_coarse=31, n_refine=13)
        rNp = scan_cut_whole(10, 10, blk, bare_blk_d2, mu_d, node_path_p, 0.25, 0.60, w_wide, gamma_3b, n_coarse=25, n_refine=15)
        an_g.append(rAN["min_gap_meV"]); an_a.append(rAN["a0_at_mg"])
        n_g.append(rNp["min_gap_meV"]); n_a.append(rNp["max_A0_ratio"])
    assert np.mean(an_g) < 15.0
    print(f"    {label:14s}: AN gap={np.mean(an_g):4.1f}+-{np.std(an_g):.1f} meV (A_mg/A0={np.mean(an_a):.3f}+-{np.std(an_a):.3f}) | "
          f"N+ gap={np.mean(n_g):4.1f}+-{np.std(n_g):.1f} meV (N_A0={np.mean(n_a):.3f}+-{np.std(n_a):.3f})")


# ==============================================================================
# PILLAR 4: POLARIZED NEUTRON STRUCTURE FACTORS & BIOT-SAVART NMR LOCAL FIELDS
# ==============================================================================
print("\n" + "=" * 90)
print("PILLAR 4: POLARIZED NEUTRON DIFFRACTION [2602.17311] & BIOT-SAVART NMR BOUNDS")
print("=" * 90)


def f_Cu2(Q_invA):
    """Brown (2003) / ILL Neutron Data Booklet Cu2+ <j0> magnetic form factor."""
    s = Q_invA / (4.0 * np.pi)
    return 0.0232 * np.exp(-34.969 * s**2) + 0.4023 * np.exp(-11.564 * s**2) + 0.5882 * np.exp(-3.843 * s**2) - 0.0137


def cell_B_consistent(H, K, M_c=0.10, mode="wire", x0=0.146):
    """Sign-consistent single-cell magnetic scattering vector B_z(H, K, 0) [in mu_B] for Pa (+,+) and Pb (+,-)."""
    Q = (2.0 * np.pi / A_ANG) * np.hypot(H, K)
    if Q < 1e-12:
        return 0.0j, 0.0j
    fQ = f_Cu2(Q)
    if mode == "point":
        return +2j * fQ * np.sin(2.0 * np.pi * x0 * (H - K)) * M_c, -2j * fQ * np.sin(2.0 * np.pi * x0 * (H + K)) * M_c
    sinc = np.sinc
    ja_x = +sinc(H) - sinc(0.5 * (H + K)) * np.cos(0.5 * np.pi * (H - K))
    ja_y = +sinc(K) - sinc(0.5 * (H + K)) * np.cos(0.5 * np.pi * (H - K))
    jb_x = +sinc(H) - sinc(0.5 * (H - K)) * np.cos(0.5 * np.pi * (H + K))
    jb_y = -sinc(K) + sinc(0.5 * (H - K)) * np.cos(0.5 * np.pi * (H + K))
    denom = 2.0 * np.pi * (H**2 + K**2)
    return +1j * fQ * (H * ja_y - K * ja_x) / denom * (8.0 * M_c), +1j * fQ * (H * jb_y - K * jb_x) / denom * (8.0 * M_c)


# 4A. Benchmark 2602.17311 Sec. 3.3 & Squires calibration audit
Ba_pt, Bb_pt = cell_B_consistent(1.0, 0.0, 0.10, "point")
Ba_wr, Bb_wr = cell_B_consistent(1.0, 0.0, 0.10, "wire")
assert abs(Ba_pt + Bb_pt) < 1e-15 and abs(Ba_wr + Bb_wr) < 1e-15
I_pt_r0 = R0_SQ_MBARN * abs(Ba_pt)**2
I_wr_r0 = R0_SQ_MBARN * abs(Ba_wr)**2
I_pt_sq = P_SQUIRES_MBARN * abs(Ba_pt)**2
I_wr_sq = P_SQUIRES_MBARN * abs(Ba_wr)**2
ratio_wp = I_wr_sq / I_pt_sq
assert abs(I_pt_r0 - 5.694) < 0.01 and abs(I_wr_r0 - 3.660) < 0.01 and abs(ratio_wp - 0.6429) < 0.001
print(f"4A. 2602.17311 Sec. 3.3 Benchmark at Q=(1,0,0), M_c=0.10 mu_B, f_Cu={f_Cu2(2*np.pi/A_ANG):.4f}:")
print(f"    r0^2 = 290.6 mbarn (2602.17311 Sec. 3.3): I_pt={I_pt_r0:.3f}, I_wire={I_wr_r0:.3f} mbarn, ratio={ratio_wp:.4f}")
print(f"    Squires (r0/2)^2 = 72.65 mbarn/layer    : I_pt={I_pt_sq:.3f}, I_wire={I_wr_sq:.3f} mbarn/layer")
Mc_ybco_lo = 0.10 * np.sqrt(1.0 / I_wr_sq)
Mc_ybco_hi = 0.10 * np.sqrt(3.0 / I_wr_sq)
print(f"    Implied wire-model M_c for bilayer crisscrossed YBCO (2-6 mbarn/f.u. = 1-3 mbarn/layer): {Mc_ybco_lo:.3f} - {Mc_ybco_hi:.3f} mu_B")


def eval_neutron_texture(sx, sy, M_c=0.10, mode="wire", prefactor=P_SQUIRES_MBARN):
    Lx, Ly = sx.shape; Ncell = Lx * Ly
    wa = np.where(sx * sy > 0, sx, 0.0); wb = np.where(sx * sy < 0, sx, 0.0)
    Wa = np.fft.fftn(wa) / Ncell; Wb = np.fft.fftn(wb) / Ncell
    I_n10 = I_050 = I_005 = I_0505 = 0.0
    for mx in range(-Lx // 2, Lx // 2 + 1):
        for my in range(-Ly // 2, Ly // 2 + 1):
            qx, qy = mx / Lx, my / Ly
            if abs(qx) <= 0.15 and abs(qy) <= 0.15:
                if (mx == -Lx // 2 and Lx % 2 == 0) or (my == -Ly // 2 and Ly % 2 == 0):
                    continue
                Ba, Bb = cell_B_consistent(1.0 + qx, qy, M_c, mode)
                I_n10 += prefactor * abs(Ba * Wa[mx % Lx, my % Ly] + Bb * Wb[mx % Lx, my % Ly])**2
    for mx in range(Lx):
        for my in range(Ly):
            H, K = mx / Lx, my / Ly
            Ba, Bb = cell_B_consistent(H, K, M_c, mode)
            Iq = prefactor * abs(Ba * Wa[mx, my] + Bb * Wb[mx, my])**2
            if abs(H - 0.5) <= 0.15 and min(K, 1.0 - K) <= 0.15:
                I_050 += Iq
            if min(H, 1.0 - H) <= 0.15 and abs(K - 0.5) <= 0.15:
                I_005 += Iq
            if abs(H - 0.5) <= 0.15 and abs(K - 0.5) <= 0.15:
                I_0505 += Iq
    return dict(I_n10=I_n10, I_050=I_050, I_005=I_005, I_0505=I_0505)


print("\n4B. Monolayer Polarized Neutron Intensities (Squires 72.65 mbarn/muB^2, M_c=0.10 mu_B, wire model):")
for tname, (sxg, syg) in [
    ("Uniform q=0 (1x1)",             (np.array([[1.0]]), np.array([[1.0]]))),
    ("True Vortex P=1 (2x2)",         make_true_vortex(1)),
    ("Radial Sink P=1 (2x2)",         make_radial_sink(1)),
    ("True Vortex P=10 (20x20)",      make_true_vortex(10)),
    ("Radial Sink P=10 (20x20)",      make_radial_sink(10)),
    ("Bounoua Hybrid 20x20 (f=0.16)", make_bounoua_hybrid(20, 4)),
    ("Bounoua Hybrid 20x20 (f=0.25)", make_bounoua_hybrid(20, 5)),
]:
    rw = eval_neutron_texture(sxg, syg, 0.10, "wire", P_SQUIRES_MBARN)
    rat = rw["I_n10"] / rw["I_050"] if rw["I_050"] > 1e-9 else np.inf
    if tname == "True Vortex P=1 (2x2)":
        assert rw["I_050"] > 0.5 and abs(rw["I_050"] - rw["I_005"]) < 1e-12 and rw["I_0505"] < 1e-14
    if tname == "Radial Sink P=1 (2x2)":
        assert rw["I_050"] < 1e-14 and rw["I_005"] < 1e-14
    if tname == "Bounoua Hybrid 20x20 (f=0.16)":
        assert 8.0 < rat < 18.0
    print(f"  {tname:30s}: near(1,0)={rw['I_n10']:.3f}, (.5,0)={rw['I_050']:.3f}, (0,.5)={rw['I_005']:.3f}, (.5,.5)={rw['I_0505']:.3f} mbarn | ratio 0/(1/2)={rat:5.1f}")


# 4C. Exact Biot-Savart NMR local static magnetic fields
def biot_savart_seg(p1, p2, r_obs, I_A, delta_A=0.0):
    e_hat = (p2 - p1) / np.linalg.norm(p2 - p1)
    r1 = r_obs - p1; r2 = r_obs - p2
    cross = np.cross(e_hat, r1)
    perp_sq = np.dot(cross, cross) + delta_A**2
    if perp_sq < 1e-12:
        return np.zeros(3)
    d1 = np.sqrt(np.dot(r1, r1) + delta_A**2)
    d2 = np.sqrt(np.dot(r2, r2) + delta_A**2)
    return 1e7 * I_A * cross * ((np.dot(r1, e_hat) / d1 - np.dot(r2, e_hat) / d2) / perp_sq)


def cell_segs(x, y, sx, sy, a=A_ANG):
    c = np.array([x * a, y * a, 0.0])
    oxp = c + np.array([+0.5 * a, 0.0, 0.0]); oxm = c + np.array([-0.5 * a, 0.0, 0.0])
    oyp = c + np.array([0.0, +0.5 * a, 0.0]); oym = c + np.array([0.0, -0.5 * a, 0.0])
    loops = [(c, oyp), (oyp, oxm), (oxm, c), (c, oxp), (oxp, oym), (oym, c)] if sx * sy > 0 else \
            [(c, oxp), (oxp, oyp), (oyp, c), (c, oym), (oym, oxm), (oxm, c)]
    return [(p1, p2) if sx > 0 else (p2, p1) for p1, p2 in loops]


def nmr_field(sx, sy, r_obs, M_c=0.10, R_cut=7, delta_A=0.0):
    Lx, Ly = sx.shape
    I_A = M_c * MUB_JT / A_TRI_M2
    B = np.zeros(3)
    for x in range(-R_cut, R_cut + 1):
        for y in range(-R_cut, R_cut + 1):
            for p1, p2 in cell_segs(x, y, sx[x % Lx, y % Ly], sy[x % Lx, y % Ly]):
                B += biot_savart_seg(p1, p2, r_obs, I_A, delta_A)
    return B


print("\n4C. Exact Biot-Savart Local Static Fields (planar 2D Theta_II, M_c=0.10 mu_B, I=50.05 uA):")
hyb20 = make_bounoua_hybrid(20, 4)  # f = 0.16 (matches Pillar 4B & Table 4)
B_u_Y = float(np.linalg.norm(nmr_field(np.array([[1.0]]), np.array([[1.0]]), np.array([0.0, 0.0, 2.30]))))
B_v_Y = float(np.linalg.norm(nmr_field(*make_true_vortex(1), np.array([0.0, 0.0, 2.30]))))
assert B_u_Y > 60.0 and B_v_Y > 2.2 * B_u_Y
for tname, (sxg, syg) in [
    ("Uniform q=0 (1x1)",                 (np.array([[1.0]]), np.array([[1.0]]))),
    ("True Vortex P=1 (2x2)",             make_true_vortex(1)),
    ("Bounoua Hybrid 20x20 f=0.16 (core)", (np.roll(np.roll(hyb20[0], -10, 0), -10, 1), np.roll(np.roll(hyb20[1], -10, 0), -10, 1))),
    ("Bounoua Hybrid 20x20 f=0.16 (bulk)", (np.roll(np.roll(hyb20[0], -2, 0), -2, 1),   np.roll(np.roll(hyb20[1], -2, 0), -2, 1))),
]:
    B_apY = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.0, 0.0, 2.30]))))
    B_apH = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.0, 0.0, 2.78]))))
    B_Ba  = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.5 * A_ANG, 0.5 * A_ANG, 2.15]))))
    B_O2r = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.5 * A_ANG, 0.0, 0.25]), delta_A=0.80)))
    print(f"  {tname:34s}: |B_ap(YBCO)|={B_apY:5.1f} G ({B_apY/0.3:4.0f}x Wu15), |B_ap(Hg)|={B_apH:5.1f} G ({B_apH/0.4:3.0f}x Mounce13), "
          f"|B_Ba|={B_Ba:5.1f} G, |B_O2(0.8A)|={B_O2r:5.1f} G")


# ==============================================================================
# PILLAR 5: STATIC (k,-k) d-WAVE PAIRING GAP + UNIFORM THETA_II PAIR-BREAKING
# ==============================================================================
print("\n" + "=" * 90)
print("PILLAR 5: STATIC (k,-k) d-WAVE PAIRING GAP + UNIFORM THETA_II PAIR-BREAKING")
print("=" * 90)

r0_d2 = uniform_3band_solve(par_d2, 0.0, Nk=120)
mu0_d2 = r0_d2["mu"]
ky_AN_d2 = brentq(lambda ky: eval_unif_e0(par_d2, np.pi, ky, 0.0) - mu0_d2, 0.0, np.pi)
kN_d2 = brentq(lambda k: eval_unif_e0(par_d2, k, k, 0.0) - mu0_d2, 0.0, np.pi)
w_bdg = np.linspace(-0.25, 0.25, 501)
i0_bdg = np.argmin(np.abs(w_bdg))
A0_bdg = 1.0 / (np.pi * gamma_3b)

print("5A. Static (k,-k) d-Wave Pairing (Delta_0 = 55 meV) Coexisting with Uniform Theta_II in Emery_D2:")
bdg_gaps = {}
for Phi in [0.00, 0.05, 0.10, 0.20, 0.40, 0.60]:
    r_u = uniform_3band_solve(par_d2, Phi, Nk=100)
    mu_u = r_u["mu"]
    dN_odd = 0.5 * abs(eval_unif_e0(par_d2, kN_d2, kN_d2, Phi) - eval_unif_e0(par_d2, -kN_d2, -kN_d2, Phi)) * 1e3
    dAN_odd = 0.5 * abs(eval_unif_e0(par_d2, np.pi, ky_AN_d2, Phi) - eval_unif_e0(par_d2, -np.pi, -ky_AN_d2, Phi)) * 1e3

    best_A0_an = -1.0; mg_an = 1e9
    for s in np.linspace(-0.20, 0.30, 81):
        kpt = an_L_path(s)
        ep = eval_unif_e0(par_d2, kpt[0], kpt[1], Phi) - mu_u
        em = eval_unif_e0(par_d2, -kpt[0], -kpt[1], Phi) - mu_u
        Dk = 0.5 * 0.055 * (np.cos(kpt[0]) - np.cos(kpt[1]))
        ev, ec = eigh(np.array([[ep, Dk], [Dk, -em]]))
        wt = np.abs(ec[0, :])**2
        A = np.sum(wt[None, :] * (gamma_3b / np.pi) / ((w_bdg[:, None] - ev[None, :])**2 + gamma_3b**2), axis=1)
        best_A0_an = max(best_A0_an, A[i0_bdg] / A0_bdg)
        mg_an = min(mg_an, abs(w_bdg[np.argmax(A)]) * 1e3)

    best_A0_n = -1.0; mg_n = 1e9
    for s in np.linspace(0.30, 0.55, 81):
        kpt = node_path_p(s)
        ep = eval_unif_e0(par_d2, kpt[0], kpt[1], Phi) - mu_u
        em = eval_unif_e0(par_d2, -kpt[0], -kpt[1], Phi) - mu_u
        Dk = 0.5 * 0.055 * (np.cos(kpt[0]) - np.cos(kpt[1]))
        ev, ec = eigh(np.array([[ep, Dk], [Dk, -em]]))
        wt = np.abs(ec[0, :])**2
        A = np.sum(wt[None, :] * (gamma_3b / np.pi) / ((w_bdg[:, None] - ev[None, :])**2 + gamma_3b**2), axis=1)
        best_A0_n = max(best_A0_n, A[i0_bdg] / A0_bdg)
        mg_n = min(mg_n, abs(w_bdg[np.argmax(A)]) * 1e3)

    bdg_gaps[Phi] = (mg_an, best_A0_an, dN_odd, dAN_odd)
    print(f"  Phi={Phi:.2f} (M_c={r_u['M_eff']:.4f} mu_B): BdG_AN gap={mg_an:4.1f} meV (A0/A0b={best_A0_an:.3f}), "
          f"BdG_N gap={mg_n:4.1f} meV (A0/A0b={best_A0_n:.3f}) | dE_odd(N+)={dN_odd:5.1f}, dE_odd(AN)={dAN_odd:5.1f} meV")

assert bdg_gaps[0.00][0] >= 50.0 and bdg_gaps[0.00][1] < 0.15
assert bdg_gaps[0.40][0] < 5.0 and bdg_gaps[0.40][1] > 0.90
assert bdg_gaps[0.40][2] > 190.0

elapsed = time.time() - T_START
print("\n" + "=" * 90)
print(f"ALL ASSERTIONS PASSED. Total verification wall time: {elapsed:.2f} s")
print("=" * 90)
