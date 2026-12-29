#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-4262 (PC-004262):
Relation between near-zero-wavevector intra-unit-cell magnetism and the cuprate pseudogap.

Reproduces every analytical identity, numerical table, counter-row diagnostic, and quantitative
bound in SOLUTION.md and CHANGES.md:
  Pillar 1: Complete 4-flaw analytical & numerical audit of Varma (2019) [arXiv:1903.04699]
  Pillar 2: 3-band Emery model gauge invariance, I*T symmetry, Kirchhoff/Bloch checks,
            exact all-bond orbital-moment ceiling M_{c,max} (bare Z=1 & ARPES Z),
            Fock-decoupled calibration [1106.6060], and Z-independent odd-in-k asymmetry ratio
  Pillar 3: Inter-cell Curl-Flux Theorem (domain walls +-2*Phi and vortex cores +-4*Phi),
            exact 3-band Emery supercell spectral unfolding with self-consistent mu(Phi) and
            L-path FS tracking across all sampled textures at p=0.12, plus explicit audit of
            all antinode-selective P=4 counter-rows (AN_x/AN_y/N+/N-, Phi-scan, p=0.08/0.12/0.15)
  Pillar 4: Sign-consistent polarized neutron structure factors [2602.17311], Squires calibration
            audit, True Vortex vs Radial Sink vs Hybrid (20x20), and Biot-Savart NMR local fields
  Pillar 5: Companion (k,-k) d-wave pairing gap + uniform Theta_II coexistence & pair-breaking test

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
print("=" * 82)
print("PILLAR 1: EXACT 4-FLAW AUDIT OF VARMA (2019) PRB 99, 224516 [arXiv:1903.04699]")
print("=" * 82)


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
print("\n" + "=" * 82)
print("PILLAR 2: 3-BAND EMERY GAUGE INVARIANCE, IT-SYMMETRY, CEILING & BCK RATIO")
print("=" * 82)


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
    return dict(mu=mu, M_eff=M_eff, M_ul=MUB_PER_EV * abs(J_ul), M_dp=MUB_PER_EV * abs(J_d_oxp),
                J_net_x=J_net_x, K_Cu=K_Cu, K_Ox=K_Ox, it_err=it_err, bw=bw, J_pp2x=J_pp2x)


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


print("2A. Exact Gauge Invariance (pp vs dp vs sym), I*T Symmetry & Kirchhoff/Bloch Checks (Phi=0.60):")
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

print("\n2B. Global All-Bond Orbital-Moment Ceiling M_{c,max} (Phi in [0,pi], p=0.12) & Z-Independent BCK Ratio:")
Phis_scan = np.linspace(0.10, np.pi - 0.10, 31)
ceilings = {}
Z_ARPES_MAP = {}
for pname, par in PARAM_SETS.items():
    r0 = uniform_3band_solve(par, 0.0, Nk=100)
    mu0 = r0["mu"]
    ky_AN = brentq(lambda ky: eval_unif_e0(par, np.pi, ky, 0.0) - mu0, 0.0, np.pi)
    kN = brentq(lambda k: eval_unif_e0(par, k, k, 0.0) - mu0, 0.0, np.pi)
    vals = [uniform_3band_solve(par, ph, Nk=80) for ph in Phis_scan]
    meffs = [v["M_eff"] for v in vals]
    im = int(np.argmax(meffs))
    Z_arpes = 1.35 / r0["bw"]
    Z_ARPES_MAP[pname] = Z_arpes
    r02 = uniform_3band_solve(par, 0.20, Nk=100)
    dN_p = 0.5 * abs(eval_unif_e0(par, kN, kN, 0.20) - eval_unif_e0(par, -kN, -kN, 0.20)) * 1e3
    dAN  = 0.5 * abs(eval_unif_e0(par, np.pi, ky_AN, 0.20) - eval_unif_e0(par, -np.pi, -ky_AN, 0.20)) * 1e3
    ratio_N = dN_p / r02["M_eff"]
    ratio_AN = dAN / r02["M_eff"]
    ceilings[pname] = (meffs[im], Z_arpes * meffs[im], ratio_N, ratio_AN)
    assert meffs[im] < 0.080
    assert Z_arpes * meffs[im] < 0.030
    print(f"  {pname:12s}: M_c,max(Z=1)={meffs[im]:.4f} mu_B (Phi={Phis_scan[im]:.2f}) | W_bare={r0['bw']:.2f} eV, "
          f"Z_ARPES={Z_arpes:.2f} -> M_c,max(Z)={Z_arpes*meffs[im]:.4f} mu_B | dE_odd/M_c: Node={ratio_N:.0f}, AN={ratio_AN:.0f} meV/mu_B")

print("\n2C. Fock-Decoupled Additive Coupling [Fischer-Kim 1106.6060] in Emery_D2:")
for rf in [0.10, 0.20, 0.35, 0.50]:
    res = uniform_3band_solve(PARAM_SETS["Emery_D2"], 0.0, Nk=100, fock_r=(rf * 1.30, rf * 0.65))
    print(f"  r/t={rf:.2f} (r_pd={rf*1.30:.3f}, r_pp={rf*0.65:.3f} eV): M_c^eff={res['M_eff']:.4f} mu_B")


# ==============================================================================
# PILLAR 3: INTER-CELL CURL-FLUX THEOREM & EXACT 3-BAND SUPERCELL UNFOLDING
# ==============================================================================
print("\n" + "=" * 82)
print("PILLAR 3: INTER-CELL CURL-FLUX THEOREM & 3-BAND SUPERCELL ARPES UNFOLDING")
print("=" * 82)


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


# 3A. Exact Inter-Cell Curl-Flux Theorem audit (including both domain-wall +-2*Phi and core +-4*Phi)
def audit_plaquette_fluxes(sx, sy, Phi, gauge):
    Lx0, Ly0 = sx.shape
    sx_t = np.tile(sx, (3 if Lx0 < 3 else 1, 3 if Ly0 < 3 else 1))
    sy_t = np.tile(sy, (3 if Lx0 < 3 else 1, 3 if Ly0 < 3 else 1))
    Lx, Ly = sx_t.shape
    par = PARAM_SETS["Emery_D2"]
    H0 = build_3band_supercell(Lx, Ly, sx_t, sy_t, 0.0, par, (0.0, 0.0), gauge=gauge)
    H = build_3band_supercell(Lx, Ly, sx_t, sy_t, Phi, par, (0.0, 0.0), gauge=gauge)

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


print("3A. Inter-Cell Curl-Flux & Stokes Identity Audit (Phi = 0.40 rad; wall = 2*Phi = 0.800, core = 4*Phi = 1.600 rad):")
for name, (sx, sy), exp_o4_pp, exp_cu4_dp in [
    ("Uniform q=0 (1x1)",     (np.array([[1.0]]), np.array([[1.0]])), 0.0, 0.0),
    ("True Vortex P=1 (2x2)", make_true_vortex(1),                    1.6, 1.6),
    ("True Vortex P=2 (4x4)", make_true_vortex(2),                    1.6, 1.6),
    ("True Vortex P=4 (8x8)", make_true_vortex(4),                    1.6, 1.6),
    ("Radial Sink P=2 (4x4)", make_radial_sink(2),                    0.0, 0.0),
]:
    c_pp, o4_pp, cu4_pp, st_pp, o4_set_pp, _ = audit_plaquette_fluxes(sx, sy, 0.40, "pp")
    c_dp, o4_dp, cu4_dp, st_dp, _, cu4_set_dp = audit_plaquette_fluxes(sx, sy, 0.40, "dp")
    assert c_pp < 1e-13 and c_dp < 1e-13
    assert st_pp < 1e-13 and st_dp < 1e-13
    assert abs(o4_pp - exp_o4_pp) < 1e-12 and cu4_pp < 1e-12
    assert o4_dp < 1e-12 and abs(cu4_dp - exp_cu4_dp) < 1e-12
    print(f"  {name:22s}: [pp] |O4| in {o4_set_pp}, |Cu4O4|={cu4_pp:.3f} | [dp] |O4|={o4_dp:.3f}, |Cu4O4| in {cu4_set_dp} rad (Stokes err < 1e-13)")


# 3B. Exact 3-band Supercell Spectral Unfolding with Self-Consistent mu(Phi) & L-Path FS Tracking
def compute_sc_mu(Lx, Ly, blocks, p_hole=0.12):
    Nk_sc = max(3, int(round(32 / Lx)))
    ks = np.linspace(-np.pi, np.pi, Nk_sc, endpoint=False) + np.pi / Nk_sc
    all_ev = [np.linalg.eigvalsh(eval_blocks_H(blocks, (kx, ky))) for kx in ks for ky in ks]
    all_ev = np.sort(np.concatenate(all_ev))
    idx_f = int(round((1.0 + p_hole) / 6.0 * len(all_ev)))
    return float(0.5 * (all_ev[idx_f - 1] + all_ev[idx_f]))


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
    diff = (w_grid[:, None] + mu_sc) - ev[None, :]
    return np.sum(wt[None, :] * (gamma / np.pi) / (diff**2 + gamma**2), axis=1)


def eval_A0_green(Lx, Ly, blocks, bare_blocks, mu_sc, kpt, gamma, xs, ys):
    """Exact A(k, w=0) = -(1/pi) Im <psi_p|(mu_sc + i*gamma - H)^{-1}|psi_p> via linear solve."""
    H = eval_blocks_H(blocks, (kpt[0] * Lx, kpt[1] * Ly))
    _, u0 = eigh(eval_blocks_H(bare_blocks, kpt))
    u_b0 = u0[:, 0]
    phase = np.exp(1j * (kpt[0] * xs + kpt[1] * ys)).ravel() / np.sqrt(Lx * Ly)
    psi_p = np.zeros(3 * Lx * Ly, dtype=complex)
    for o in range(3):
        psi_p[o::3] = phase * u_b0[o]
    zI_minus_H = -H
    idx_diag = np.arange(3 * Lx * Ly)
    zI_minus_H[idx_diag, idx_diag] += (mu_sc + 1j * gamma)
    sol = np.linalg.solve(zI_minus_H, psi_p)
    return float(-np.imag(np.vdot(psi_p, sol)) / np.pi)


def scan_cut_2stage(Lx, Ly, blocks, bare_blocks, mu_sc, path_fn, s_min, s_max, w_grid, gamma=0.020):
    """2-stage scan: fast exact Green's-function coarse pass (25 pts) + full-eigh fine zoom (11 pts) around k_G."""
    A0_0 = 1.0 / (np.pi * gamma)
    i0 = np.argmin(np.abs(w_grid))
    xs, ys = np.meshgrid(np.arange(Lx), np.arange(Ly), indexing="ij")
    s_coarse = np.linspace(s_min, s_max, 25)
    ds = s_coarse[1] - s_coarse[0]
    A0s = [eval_A0_green(Lx, Ly, blocks, bare_blocks, mu_sc, path_fn(s), gamma, xs, ys) / A0_0 for s in s_coarse]
    ib = int(np.argmax(A0s))
    s_fine = np.linspace(max(s_min, s_coarse[ib] - 1.25 * ds), min(s_max, s_coarse[ib] + 1.25 * ds), 11)
    best_A0 = -1.0; best_A = None; min_gap = 1e9; best_s = 0.0; wpk_at_kG = 0.0
    for s in s_fine:
        A = eval_A_point(Lx, Ly, blocks, bare_blocks, mu_sc, path_fn(s), w_grid, gamma, xs, ys)
        r = A[i0] / A0_0
        wpk = w_grid[np.argmax(A)] * 1e3
        if abs(wpk) < min_gap:
            min_gap = abs(wpk)
        if r > best_A0:
            best_A0 = r; best_A = A; best_s = s; wpk_at_kG = wpk
    return dict(min_gap_meV=min_gap, max_A0_ratio=best_A0, A0_over_Amax=float(best_A[i0] / best_A.max()),
                s_best=best_s, wpk_at_kG=wpk_at_kG)


def an_L_path(s):
    return (np.pi + s * np.pi, 0.0) if s < 0 else (np.pi, s * np.pi)


def an_y_path(s):
    return (0.0, np.pi + s * np.pi) if s < 0 else (s * np.pi, np.pi)


def node_path_p(s):
    return (s * np.pi, s * np.pi)


def node_path_m(s):
    return (s * np.pi, -s * np.pi)


w_3b = np.linspace(-0.25, 0.25, 501)
gamma_3b = 0.020

all_p12_rows = []
print("\n3B. Exact 3-Band Supercell Spectral Unfolding (p=0.12, Self-Consistent mu, L-Path FS Scan, gamma=20 meV):")
for pname in ["Emery_D2", "Weber14_Cu4s"]:
    par = PARAM_SETS[pname]
    bare_blk = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par, "pp")
    print(f"\n  --- Model: {pname} ---")
    for Phi in [0.40, 0.80, 1.20]:
        Mc_u = uniform_3band_solve(par, Phi, Nk=80)["M_eff"]
        print(f"  [Phi = {Phi:.2f} rad, uniform M_c^eff = {Mc_u:.4f} mu_B]")
        print(f"    {'Texture':24s} {'g':2s} | {'AN gap':>7s} {'AN A0/A0b':>9s} {'AN A0/Am':>8s} {'s_AN':>6s} | {'N+ gap':>7s} {'N+ A0/A0b':>9s} {'N+ A0/Am':>8s}")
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
            for g in gauges:
                blk = prebuild_3band_supercell(Lx, Ly, sxg, syg, Phi, par, gauge=g)
                mu_sc = compute_sc_mu(Lx, Ly, blk)
                rAN = scan_cut_2stage(Lx, Ly, blk, bare_blk, mu_sc, an_L_path, -0.30, 0.35, w_3b, gamma_3b)
                rNp = scan_cut_2stage(Lx, Ly, blk, bare_blk, mu_sc, node_path_p, 0.25, 0.60, w_3b, gamma_3b)
                if g == "pp":
                    assert rAN["min_gap_meV"] < 15.0, f"Unexpected AN gap in {pname} {tname} Phi={Phi}: {rAN}"
                assert rAN["min_gap_meV"] < 35.0, f"AN gap >= 35 meV in {pname} {tname} {g} Phi={Phi}: {rAN}"
                all_p12_rows.append((f"{pname} Phi={Phi:.2f} {tname} {g}", rAN, rNp))
                print(f"    {tname:24s} {g:2s} | {rAN['min_gap_meV']:5.1f}meV {rAN['max_A0_ratio']:9.3f} {rAN['A0_over_Amax']:8.3f} {rAN['s_best']:+6.2f} | "
                      f"{rNp['min_gap_meV']:5.1f}meV {rNp['max_A0_ratio']:9.3f} {rNp['A0_over_Amax']:8.3f}")

# 3C. Fock-decoupled additive vortices & disordered short-range 4-domain ensemble (Emery_D2)
print("\n3C. Fock-Decoupled Additive Vortices & Disordered Short-Range Domains (Emery_D2, p=0.12):")
par_d2 = PARAM_SETS["Emery_D2"]
bare_blk_d2 = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par_d2, "pp")
fock_results = {}
for rf in [0.20, 0.50]:
    fr = (rf * 1.30, rf * 0.65)
    for tname, (sxg, syg) in [("True Vortex P=1 (2x2)", make_true_vortex(1)), ("True Vortex P=4 (8x8)", make_true_vortex(4))]:
        Lx, Ly = sxg.shape
        blk = prebuild_3band_supercell(Lx, Ly, sxg, syg, 0.0, par_d2, fock_r=fr)
        mu_sc = compute_sc_mu(Lx, Ly, blk)
        rAN = scan_cut_2stage(Lx, Ly, blk, bare_blk_d2, mu_sc, an_L_path, -0.30, 0.35, w_3b, gamma_3b)
        rNp = scan_cut_2stage(Lx, Ly, blk, bare_blk_d2, mu_sc, node_path_p, 0.25, 0.60, w_3b, gamma_3b)
        assert rAN["min_gap_meV"] < 35.0
        fock_results[(rf, tname)] = (rAN, rNp)
        all_p12_rows.append((f"Emery_D2 Fock r/t={rf:.2f} {tname}", rAN, rNp))
        print(f"  Fock r/t={rf:.2f} {tname:22s}: AN gap={rAN['min_gap_meV']:4.1f}meV, A_AN/A0={rAN['max_A0_ratio']:.3f} (A0/Am={rAN['A0_over_Amax']:.3f}) | "
              f"N+ gap={rNp['min_gap_meV']:5.1f}meV, A_N+/A0={rNp['max_A0_ratio']:.3f} (A0/Am={rNp['A0_over_Amax']:.3f})")

for Phi in [0.40, 0.80]:
    an_g, an_a, n_g, n_a = [], [], [], []
    for sd in range(4):
        sxg, syg = make_random_domains(10, xi=2.5, seed=200 + sd)
        blk = prebuild_3band_supercell(10, 10, sxg, syg, Phi, par_d2, gauge="pp")
        mu_sc = compute_sc_mu(10, 10, blk)
        rAN = scan_cut_2stage(10, 10, blk, bare_blk_d2, mu_sc, an_L_path, -0.30, 0.35, w_3b, gamma_3b)
        rNp = scan_cut_2stage(10, 10, blk, bare_blk_d2, mu_sc, node_path_p, 0.25, 0.60, w_3b, gamma_3b)
        an_g.append(rAN["min_gap_meV"]); an_a.append(rAN["max_A0_ratio"])
        n_g.append(rNp["min_gap_meV"]); n_a.append(rNp["max_A0_ratio"])
    assert np.mean(an_g) < 10.0 and np.mean(an_a) > np.mean(n_a)
    print(f"  Disordered 10x10 xi=2.5a (4 seeds) Phi={Phi:.2f}: AN gap={np.mean(an_g):.1f} meV, A_AN/A0={np.mean(an_a):.3f}+-{np.std(an_a):.3f} | "
          f"N+ gap={np.mean(n_g):.1f} meV, A_N+/A0={np.mean(n_a):.3f}+-{np.std(n_a):.3f}")

# Global summary of all sampled p=0.12 runs + explicit verification of the 4 headline counter-rows
max_row = max(all_p12_rows, key=lambda x: x[1]["min_gap_meV"])
assert abs(max_row[1]["min_gap_meV"] - 29.0) < 0.1
print(f"\n  [Summary across all {len(all_p12_rows)} deterministic p=0.12 runs]: max Delta_AN = {max_row[1]['min_gap_meV']:.1f} meV ({max_row[0]}) < 35 meV.")

# 3D. Explicit audit of the 4 P=4 counter-rows: C4/nodal symmetry, bare vs Z_ARPES gap, Phi-scan & doping sensitivity
print("\n3D. Explicit Counter-Row Audit (P=4 dp/Fock: AN_x/AN_y/N+/N-, Z_ARPES scaling, Phi-scan, p=0.08/0.12/0.15):")
sx4, sy4 = make_true_vortex(4)
counter_specs = [
    ("Emery_D2 dp P=4 Phi=0.40",    "Emery_D2",     0.40, "dp", None,                23.0, 3.0),
    ("Weber14_Cu4s dp P=4 Phi=1.20","Weber14_Cu4s", 1.20, "dp", None,                21.0, 0.0),
    ("Emery_D2 Fock r/t=0.20 P=4",  "Emery_D2",     0.00, "pp", (0.20*1.30,0.20*0.65), 17.0, 6.0),
    ("Emery_D2 Fock r/t=0.50 P=4",  "Emery_D2",     0.00, "pp", (0.50*1.30,0.50*0.65), 29.0, 6.0),
]
for label, pname, Phi, g, fr, exp_an, exp_n in counter_specs:
    par = PARAM_SETS[pname]
    bare_b = prebuild_3band_supercell(1, 1, np.zeros((1, 1)), np.zeros((1, 1)), 0.0, par, "pp")
    blk = prebuild_3band_supercell(8, 8, sx4, sy4, Phi, par, gauge=g, fock_r=fr)
    mu12 = compute_sc_mu(8, 8, blk, 0.12)
    rAx = scan_cut_2stage(8, 8, blk, bare_b, mu12, an_L_path, -0.30, 0.35, w_3b, gamma_3b)
    rAy = scan_cut_2stage(8, 8, blk, bare_b, mu12, an_y_path, -0.30, 0.35, w_3b, gamma_3b)
    rNp = scan_cut_2stage(8, 8, blk, bare_b, mu12, node_path_p, 0.25, 0.60, w_3b, gamma_3b)
    rNm = scan_cut_2stage(8, 8, blk, bare_b, mu12, node_path_m, 0.25, 0.60, w_3b, gamma_3b)
    assert abs(rAx["min_gap_meV"] - exp_an) < 0.1 and abs(rNp["min_gap_meV"] - exp_n) < 0.1
    assert abs(rAx["min_gap_meV"] - rAy["min_gap_meV"]) < 1e-6 and abs(rNp["min_gap_meV"] - rNm["min_gap_meV"]) < 1e-6
    z_fac = Z_ARPES_MAP[pname]
    print(f"  {label:28s}: AN={rAx['min_gap_meV']:4.1f} meV (Z*AN={z_fac*rAx['min_gap_meV']:4.1f} meV, A0/A0b={rAx['max_A0_ratio']:.3f}, "
          f"A0/Am={rAx['A0_over_Amax']:.3f}, wpk@kG={rAx['wpk_at_kG']:+5.1f}) | N={rNp['min_gap_meV']:3.1f} meV (A0/A0b={rNp['max_A0_ratio']:.3f}) [AN_x=AN_y, N+=N-]")
    for p_hole in [0.08, 0.15]:
        mu_p = compute_sc_mu(8, 8, blk, p_hole)
        rA_p = scan_cut_2stage(8, 8, blk, bare_b, mu_p, an_L_path, -0.30, 0.35, w_3b, gamma_3b)
        rN_p = scan_cut_2stage(8, 8, blk, bare_b, mu_p, node_path_p, 0.25, 0.60, w_3b, gamma_3b)
        assert rA_p["min_gap_meV"] < 35.0
        print(f"    -> doping p={p_hole:.2f}: AN={rA_p['min_gap_meV']:4.1f} meV (Z*AN={z_fac*rA_p['min_gap_meV']:4.1f} meV, A0/A0b={rA_p['max_A0_ratio']:.3f}, "
              f"A0/Am={rA_p['A0_over_Amax']:.3f}) | N+={rN_p['min_gap_meV']:4.1f} meV (A0/A0b={rN_p['max_A0_ratio']:.3f})")

print("\n  Non-monotonic Phi-scan of Emery_D2 dp P=4 (8x8) at p=0.12:")
for Phi in [0.20, 0.30, 0.40, 0.50, 0.60, 0.80, 1.00, 1.20]:
    blk = prebuild_3band_supercell(8, 8, sx4, sy4, Phi, par_d2, gauge="dp")
    mu_sc = compute_sc_mu(8, 8, blk, 0.12)
    rAN = scan_cut_2stage(8, 8, blk, bare_blk_d2, mu_sc, an_L_path, -0.30, 0.35, w_3b, gamma_3b)
    rNp = scan_cut_2stage(8, 8, blk, bare_blk_d2, mu_sc, node_path_p, 0.25, 0.60, w_3b, gamma_3b)
    assert rAN["min_gap_meV"] < 35.0
    print(f"    Phi={Phi:.2f}: AN={rAN['min_gap_meV']:4.1f} meV (A0/A0b={rAN['max_A0_ratio']:.3f}, A0/Am={rAN['A0_over_Amax']:.3f}) | "
          f"N+={rNp['min_gap_meV']:5.1f} meV (A0/A0b={rNp['max_A0_ratio']:.3f})")


# ==============================================================================
# PILLAR 4: POLARIZED NEUTRON STRUCTURE FACTORS & BIOT-SAVART NMR LOCAL FIELDS
# ==============================================================================
print("\n" + "=" * 82)
print("PILLAR 4: POLARIZED NEUTRON DIFFRACTION [2602.17311] & BIOT-SAVART NMR BOUNDS")
print("=" * 82)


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
hyb20 = make_bounoua_hybrid(20, 5)
B_u_Y = float(np.linalg.norm(nmr_field(np.array([[1.0]]), np.array([[1.0]]), np.array([0.0, 0.0, 2.30]))))
B_v_Y = float(np.linalg.norm(nmr_field(*make_true_vortex(1), np.array([0.0, 0.0, 2.30]))))
assert B_u_Y > 60.0 and B_v_Y > 2.2 * B_u_Y
for tname, (sxg, syg) in [
    ("Uniform q=0 (1x1)",           (np.array([[1.0]]), np.array([[1.0]]))),
    ("True Vortex P=1 (2x2)",       make_true_vortex(1)),
    ("Bounoua Hybrid 20x20 (core)", (np.roll(np.roll(hyb20[0], -10, 0), -10, 1), np.roll(np.roll(hyb20[1], -10, 0), -10, 1))),
    ("Bounoua Hybrid 20x20 (bulk)", (np.roll(np.roll(hyb20[0], -2, 0), -2, 1),   np.roll(np.roll(hyb20[1], -2, 0), -2, 1))),
]:
    B_apY = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.0, 0.0, 2.30]))))
    B_apH = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.0, 0.0, 2.78]))))
    B_Ba  = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.5 * A_ANG, 0.5 * A_ANG, 2.15]))))
    B_O2r = float(np.linalg.norm(nmr_field(sxg, syg, np.array([0.5 * A_ANG, 0.0, 0.25]), delta_A=0.80)))
    print(f"  {tname:28s}: |B_ap(YBCO)|={B_apY:5.1f} G ({B_apY/0.3:4.0f}x Wu15), |B_ap(Hg)|={B_apH:5.1f} G ({B_apH/0.4:3.0f}x Mounce13), "
          f"|B_Ba|={B_Ba:5.1f} G, |B_O2(0.8A)|={B_O2r:5.1f} G")


# ==============================================================================
# PILLAR 5: STATIC (k,-k) d-WAVE PAIRING GAP + UNIFORM THETA_II PAIR-BREAKING
# ==============================================================================
print("\n" + "=" * 82)
print("PILLAR 5: STATIC (k,-k) d-WAVE PAIRING GAP + UNIFORM THETA_II PAIR-BREAKING")
print("=" * 82)

r0_d2 = uniform_3band_solve(par_d2, 0.0, Nk=120)
mu0_d2 = r0_d2["mu"]
ky_AN_d2 = brentq(lambda ky: eval_unif_e0(par_d2, np.pi, ky, 0.0) - mu0_d2, 0.0, np.pi)
kN_d2 = brentq(lambda k: eval_unif_e0(par_d2, k, k, 0.0) - mu0_d2, 0.0, np.pi)
i0_3b = np.argmin(np.abs(w_3b))
A0_3b = 1.0 / (np.pi * gamma_3b)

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
        A = np.sum(wt[None, :] * (gamma_3b / np.pi) / ((w_3b[:, None] - ev[None, :])**2 + gamma_3b**2), axis=1)
        best_A0_an = max(best_A0_an, A[i0_3b] / A0_3b)
        mg_an = min(mg_an, abs(w_3b[np.argmax(A)]) * 1e3)

    best_A0_n = -1.0; mg_n = 1e9
    for s in np.linspace(0.30, 0.55, 81):
        kpt = node_path_p(s)
        ep = eval_unif_e0(par_d2, kpt[0], kpt[1], Phi) - mu_u
        em = eval_unif_e0(par_d2, -kpt[0], -kpt[1], Phi) - mu_u
        Dk = 0.5 * 0.055 * (np.cos(kpt[0]) - np.cos(kpt[1]))
        ev, ec = eigh(np.array([[ep, Dk], [Dk, -em]]))
        wt = np.abs(ec[0, :])**2
        A = np.sum(wt[None, :] * (gamma_3b / np.pi) / ((w_3b[:, None] - ev[None, :])**2 + gamma_3b**2), axis=1)
        best_A0_n = max(best_A0_n, A[i0_3b] / A0_3b)
        mg_n = min(mg_n, abs(w_3b[np.argmax(A)]) * 1e3)

    bdg_gaps[Phi] = (mg_an, best_A0_an, dN_odd, dAN_odd)
    print(f"  Phi={Phi:.2f} (M_c={r_u['M_eff']:.4f} mu_B): BdG_AN gap={mg_an:4.1f} meV (A0/A0b={best_A0_an:.3f}), "
          f"BdG_N gap={mg_n:4.1f} meV (A0/A0b={best_A0_n:.3f}) | dE_odd(N+)={dN_odd:5.1f}, dE_odd(AN)={dAN_odd:5.1f} meV")

assert bdg_gaps[0.00][0] >= 50.0 and bdg_gaps[0.00][1] < 0.15
assert bdg_gaps[0.40][0] < 5.0 and bdg_gaps[0.40][1] > 0.90
assert bdg_gaps[0.40][2] > 190.0

elapsed = time.time() - T_START
print("\n" + "=" * 82)
print(f"ALL ASSERTIONS PASSED. Total verification wall time: {elapsed:.2f} s")
print("=" * 82)
