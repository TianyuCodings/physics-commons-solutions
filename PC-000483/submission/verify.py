#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000483 (Round 2 Revision of Issue #11569):
  Two-Parity-Channel Local Fermi-Liquid Framework for Quantum Point Contacts
  with Two Scattering Eigenphases: Exact 2-Body Transport & Noise Theorems,
  Parity-Diagonal Static-Response Non-Uniqueness and Static tau_x Source-Vertex
  Renormalization, Perturbative O(U^2) Three-Body Shifts, Model-Specific QPC vs.
  KQD Benchmarks, and Quantitative Experimental Consistency Checks.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network).
Expected runtime: ~70-90 seconds.
Exits with code 0 iff ALL 7 analytic, microscopic, causal, linear-algebra/tau_x,
convergence, 3-body SOPT, static fRG2, and experimental benchmark checks pass.
"""

import time
from itertools import permutations
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import gamma as cgamma, jv

t_global_start = time.time()

# =============================================================================
# SHARED CONSTANTS & TWO-PARITY-CHANNEL SCATTERING BASIS HELPERS
# =============================================================================
# Basis ordering: 0 = (e, up), 1 = (e, dn), 2 = (o, up), 3 = (o, dn)
I4 = np.eye(4, dtype=np.complex128)
X4 = np.array([[0, 0, 1, 0],
               [0, 0, 0, 1],
               [1, 0, 0, 0],
               [0, 1, 0, 0]], dtype=np.complex128)
ETAS = (+1.0, -1.0)
F0_REG = (+1.0, 0.0, -1.0)
DF_REG = (0.0, 1.0, 0.0)


def build_V_b(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta):
    """Exact antisymmetrized 4-tensor V[a, b, c, d] in the incoming-wave chiral basis b_{a,sigma}
       for all 5 symmetry-allowed real 2-body couplings (phi_ee, phi_oo, phi_p, phi_s, phi_t),
       where pair scattering carries exp(+-2i*Delta) relative to standing-wave tilde_b = exp(i*delta_a)*b."""
    V = np.zeros((4, 4, 4, 4), dtype=np.complex128)
    S = np.exp(2j * Delta)
    Sc = np.conj(S)

    def add_amp(ket_pair, bra_pair, val):
        a, b = bra_pair
        c, d = ket_pair
        for (a1, b1, s1) in ((a, b, 1), (b, a, -1)):
            for (c1, d1, s2) in ((c, d, 1), (d, c, -1)):
                V[a1, b1, c1, d1] += s1 * s2 * val

    add_amp((0, 1), (0, 1), phi_ee)
    add_amp((2, 3), (2, 3), phi_oo)
    add_amp((2, 3), (0, 1), phi_p * Sc)
    add_amp((0, 1), (2, 3), phi_p * S)
    add_amp((0, 3), (0, 3), 0.5 * phi_s)
    add_amp((1, 2), (1, 2), 0.5 * phi_s)
    add_amp((1, 2), (0, 3), -0.5 * phi_s)
    add_amp((0, 3), (1, 2), -0.5 * phi_s)
    add_amp((0, 2), (0, 2), phi_t)
    add_amp((1, 3), (1, 3), phi_t)
    add_amp((0, 3), (0, 3), 0.5 * phi_t)
    add_amp((1, 2), (1, 2), 0.5 * phi_t)
    add_amp((1, 2), (0, 3), 0.5 * phi_t)
    add_amp((0, 3), (1, 2), 0.5 * phi_t)
    return V


def make_J(Delta):
    """Symmetrized current operator matrices J_in (y=-1) and J_out (y=+1) in incoming b-basis."""
    S = np.exp(2j * Delta)
    Sc = np.conj(S)
    J_in = X4.copy()
    J_out = np.zeros((4, 4), dtype=np.complex128)
    J_out[2, 0] = -S
    J_out[3, 1] = -S
    J_out[0, 2] = -Sc
    J_out[1, 3] = -Sc
    return {-1: J_in, +1: J_out}


def get_g_chiral_flat(dy_sign, e1, e2, reg):
    """Flat-band chiral Green's function in frequency region reg in {0: w<-V/2, 1: |w|<V/2, 2: w>V/2}."""
    F0 = F0_REG[reg]
    Df = DF_REG[reg]
    eta1 = ETAS[e1]
    eta2 = ETAS[e2]
    if dy_sign > 0:
        d = F0 - eta2
    elif dy_sign < 0:
        d = F0 + eta1
    else:
        d = F0 + 0.5 * (eta1 - eta2)
    return 1j * np.pi * (d * I4 + Df * X4)


Gtab_flat = np.zeros((3, 2, 2, 3, 4, 4), dtype=np.complex128)
for _dyi, _dy in enumerate((-1, 0, +1)):
    for _e1 in range(2):
        for _e2 in range(2):
            for _r in range(3):
                Gtab_flat[_dyi, _e1, _e2, _r] = get_g_chiral_flat(_dy, _e1, _e2, _r)


def perm_sign(seq):
    inv = 0
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                inv += 1
    return -1 if (inv % 2) else 1


def theorem1_I2b(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta):
    """Exact Theorem 1: coefficients of (pi*T)^2 and (eV)^2 in delta I_{2b} / (G_0 V),
       and corresponding coefficients c_T^{2b}, c_V^{2b} in dI/dV = G_0 [T_0 - c_T (pi T)^2 - c_V (eV)^2]."""
    T0 = np.sin(Delta)**2
    R0 = np.cos(Delta)**2
    L1 = phi_ee - phi_oo
    L2p = phi_ee + phi_oo - 2.0 * phi_s + 2.0 * phi_p
    L2m = phi_ee + phi_oo - 2.0 * phi_s - 2.0 * phi_p
    I_T = (1.0 / 3.0) * ((R0 - T0) * L1**2 + R0 * L2p**2 - T0 * L2m**2)
    I_V = (1.0 / 12.0) * (R0 - T0) * L1**2 + (1.0 / 3.0) * R0 * L2p**2 - (1.0 / 3.0) * T0 * L2m**2
    cT = -I_T
    cV = -3.0 * I_V
    return I_T, I_V, cT, cV


def theorem2_S2b(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta):
    """Exact Theorem 2: coefficient of (4 e^5 |V|^3 / h) in total 2-body shot noise delta S_{2b}(V)."""
    T0 = np.sin(Delta)**2
    R0 = np.cos(Delta)**2
    L1 = phi_ee - phi_oo
    L2p = phi_ee + phi_oo - 2.0 * phi_s + 2.0 * phi_p
    L2m = phi_ee + phi_oo - 2.0 * phi_s - 2.0 * phi_p
    return ((1.0 / 12.0) * (1.0 - 8.0 * T0 * R0) * L1**2
            + (2.0 / 3.0) * R0 * (1.0 - 2.0 * T0) * L2p**2
            + (2.0 / 3.0) * T0 * (1.0 - 2.0 * R0) * L2m**2
            + (1.0 / 3.0) * T0 * R0 * (L2p - L2m)**2)


# =============================================================================
# SUITE 1: EXACT THEOREM 1 (2-BODY CURRENT + LANDAUER DIPOLE + MICROSCOPIC SOPT)
# =============================================================================
def run_suite1():
    print("=" * 80)
    print("SUITE 1: EXACT THEOREM 1 — 2-CHANNEL CURRENT, DIPOLE & MICROSCOPIC SOPT")
    print("=" * 80)

    def eval_chiral_sunset_TV(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta):
        """Exact chiral-basis 2nd-order sunset current via exact analytic z=0 residue of
           F(z) = sum_{k=0}^4 c_k g_d^{4-k} g_m^k."""
        V_mat = build_V_b(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta)
        J = -make_J(Delta)[+1]
        JX = J @ X4 + X4 @ J
        A_arr = [I4, X4]
        B_arr = [-I4, X4]
        M = [np.zeros((4, 4), dtype=np.complex128) for _ in range(4)]
        for i1 in (0, 1):
            for i2 in (0, 1):
                for i3 in (0, 1):
                    M[i1 + i2 + i3] += 0.5 * np.einsum('abij,klcd,ik,jl,db->ac', V_mat, V_mat, A_arr[i1], A_arr[i2], B_arr[i3])
        c1 = -2.0 * np.trace(J @ M[1]) + np.trace(JX @ M[0])
        c3 = -2.0 * np.trace(J @ M[3]) + np.trace(JX @ M[2])
        assert abs(c1.imag) < 1e-13 and abs(c3.imag) < 1e-13
        A1 = (-0.25 * c1).real
        A3 = (-c3 / 16.0).real
        return (2.0 / 3.0) * A1, (5.0 / 12.0) * A1 + A3

    C_pos_I = [0, 2, 4, 5]; v_C_I = [0, 1, 2, 2]
    A_pos_I = [1, 3, 6, 7]; v_A_I = [0, 1, 2, 2]
    valid_1tad_I = []
    for p in permutations(range(4)):
        if any(v_A_I[k] == v_C_I[p[k]] for k in range(4)):
            continue
        adj = {v: set() for v in range(3)}
        for k in range(4):
            adj[v_A_I[k]].add(v_C_I[p[k]]); adj[v_C_I[p[k]]].add(v_A_I[k])
        vis = {0}; st = [0]
        while st:
            u = st.pop()
            for w in adj[u]:
                if w not in vis: vis.add(w); st.append(w)
        if len(vis) < 3:
            continue
        seq = []
        for k in range(4): seq.extend([A_pos_I[k], C_pos_I[p[k]]])
        edges = [(v_A_I[k], v_C_I[p[k]]) for k in range(4)]
        out_e = {v: [] for v in range(3)}
        for k, (u, v) in enumerate(edges): out_e[u].append((k, v))
        cycles = []
        for k_start, nxt in out_e[2]:
            cyc = [k_start]; cur = nxt
            while cur != 2:
                k_n, cur = out_e[cur][0]; cyc.append(k_n)
            cycles.append(cyc)
        valid_1tad_I.append((p, perm_sign(seq), edges, cycles))

    def eval_chiral_1tad_I(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta):
        V_mat = build_V_b(phi_ee, phi_oo, phi_p, phi_s, phi_t, Delta)
        Js = make_J(Delta)
        h_dip = np.einsum('abcd,db->ac', V_mat, 0.5 * X4)
        if np.max(np.abs(h_dip)) < 1e-14:
            return 0.0
        C1 = np.zeros((3, 3), dtype=np.complex128)
        for p, sgn, edges, cycles in valid_1tad_I:
            for y1 in (-1, +1):
                yv = [y1, 0, 0]; vmat = [Js[y1], h_dip]
                for e1 in range(2):
                    for e2 in range(2):
                        ksgn = ETAS[e1] * ETAS[e2]; kv = [0, e1, e2]
                        cmats, caxes = [], []
                        for cyc in cycles:
                            M_r = np.zeros((3, 4, 4), dtype=np.complex128)
                            for r in range(3):
                                mat = np.eye(4, dtype=np.complex128)
                                for ke in cyc:
                                    u, v = edges[ke]
                                    dy = int(np.sign(yv[u] - yv[v])) + 1
                                    mat = mat @ Gtab_flat[dy, kv[u], kv[v], r]
                                    if v != 2: mat = mat @ vmat[v]
                                M_r[r] = mat
                            cmats.append(M_r)
                            caxes.append((3 if cyc[0] == 2 else 2, 0 if p[cyc[-1]] == 2 else 1))
                        (a0, c0), (a1, c1) = caxes
                        ch = ['a', 'b', 'c', 'd']
                        C1 += sgn * ksgn * np.einsum(f'abcd,p{ch[a0]}{ch[c0]},q{ch[a1]}{ch[c1]}->pq', V_mat, cmats[0], cmats[1])
        L = 6.0; scale = -1.0 / (64.0 * np.pi**4)
        fs = {V: (np.einsum('p,q,pq->', np.array([L-0.5*V, V, L-0.5*V]), np.array([L-0.5*V, V, L-0.5*V]), C1) * scale).real for V in (1., 2., 3.)}
        return 0.5 * (fs[3.] - 2.0 * fs[2.] + fs[1.])

    max_err_T, max_err_V = 0.0, 0.0
    test_cases = [
        ("Single-channel Mora 2015",  (1.0, 0.0, 0.0, 0.0, 0.0), 0.62),
        ("Karki 2018 (Delta=0)",      (1.2, 0.5, 0.0, 1.5, -0.5), 0.0),
        ("Homogeneous wire (T0=1)",   (3.0, 3.0, 1.0, 2.0, 0.0), 0.5 * np.pi),
        ("Pure triplet phi_t",        (0.0, 0.0, 0.0, 0.0, 1.0), 0.55),
        ("Charge-flavor H_tot+p",     (1.0, 1.0, 0.7, 1.0, 1.0), 0.71),
        ("Generic 5-coupling #1",     (1.3, 0.7, 0.5, 1.1, 0.9), 0.43),
        ("Generic 5-coupling #2",     (0.8, 1.4, -0.6, 0.9, -0.4), 1.12),
        ("T0 = 0.5 (Delta=pi/4)",     (1.5, 0.4, 0.8, 0.6, 1.1), 0.25 * np.pi),
    ]
    for label, p, D in test_cases:
        IT_sun, IV_sun = eval_chiral_sunset_TV(*p, D)
        IV_1tad = eval_chiral_1tad_I(*p, D)
        T0 = np.sin(D)**2; R0 = np.cos(D)**2
        IV_2tad = -2.0 * p[2] * (p[3] - 3.0 * p[4]) * T0 * R0
        IT_th1, IV_th1, _, _ = theorem1_I2b(*p, D)
        eT = abs(IT_sun - IT_th1)
        eV = abs((IV_sun + IV_1tad + IV_2tad) - IV_th1)
        max_err_T = max(max_err_T, eT); max_err_V = max(max_err_V, eV)
        print(f"  {label:25s} | I_T={IT_sun:+.8f} (err={eT:.1e}) | I_V={IV_sun+IV_1tad+IV_2tad:+.8f} (err={eV:.1e})")
    assert max_err_T < 1e-10 and max_err_V < 1e-10
    D_t = 0.63
    base_T, base_V, _, _ = theorem1_I2b(1.3, 0.7, 0.5, 1.1, 0.0, D_t)
    t_T, t_V, _, _ = theorem1_I2b(1.3, 0.7, 0.5, 1.1, 4.7, D_t)
    g_T, g_V, _, _ = theorem1_I2b(1.3 + 2.5, 0.7 + 2.5, 0.5, 1.1 + 2.5, 2.5, D_t)
    assert abs(base_T - t_T) < 1e-15 and abs(base_V - t_V) < 1e-15
    assert abs(base_T - g_T) < 1e-15 and abs(base_V - g_V) < 1e-15
    print(f"  [PASS] Theorem 1 chiral Keldysh verified: max |err_T|={max_err_T:.2e}, max |err_V|={max_err_V:.2e}")

    def verify_micro_chain(V_pot, U_arr, mu=0.0):
        N = len(V_pot)
        H = np.diag(V_pot.astype(float))
        for i in range(N - 1): H[i, i + 1] = -1.0; H[i + 1, i] = -1.0
        sig_l = 0.5 * mu - 1j * np.sqrt(1.0 - 0.25 * mu**2)
        gm = -2.0 * sig_l.imag
        SigL = np.zeros((N, N), dtype=np.complex128); SigL[0, 0] = sig_l
        SigR = np.zeros((N, N), dtype=np.complex128); SigR[N - 1, N - 1] = sig_l
        GamL = np.zeros((N, N), dtype=np.complex128); GamL[0, 0] = gm
        GamR = np.zeros((N, N), dtype=np.complex128); GamR[N - 1, N - 1] = gm
        GR = np.linalg.inv(mu * np.eye(N) - H - SigL - SigR)
        GA = GR.conj().T
        AL = (1.0 / (2.0 * np.pi)) * (GR @ GamL @ GA)
        AR = (1.0 / (2.0 * np.pi)) * (GR @ GamR @ GA)
        A = (AL + AR).real
        T0 = float(np.real(np.trace(GamL @ GR @ GamR @ GA)))
        R0 = 1.0 - T0
        P_op = np.eye(N)[::-1]
        Pe = 0.5 * (np.eye(N) + P_op); Po = 0.5 * (np.eye(N) - P_op)
        eve, vce = np.linalg.eigh(Pe @ A @ Pe); evo, vco = np.linalg.eigh(Po @ A @ Po)
        pe = np.sqrt(max(0.0, eve[-1])) * vce[:, -1]
        po = np.sqrt(max(0.0, evo[-1])) * vco[:, -1]
        phi_ee = np.pi * np.sum(U_arr * pe**4)
        phi_oo = np.pi * np.sum(U_arr * po**4)
        phi_p = np.pi * np.sum(U_arr * pe**2 * po**2)
        phi_s = 2.0 * phi_p
        L1 = phi_ee - phi_oo; L2p = phi_ee + phi_oo - 2.0 * phi_p; L2m = phi_ee + phi_oo - 6.0 * phi_p

        ML = GA @ GamL @ GR
        M2 = (GR @ GamR @ GA @ GamL @ GR) - (GA @ GamL @ GR @ GamR @ GA)
        U_out = np.outer(U_arr, U_arr)
        r_rad = 0.05; Mpts = 128
        th = np.linspace(0.0, 2.0 * np.pi, Mpts, endpoint=False)
        z_arr = r_rad * np.exp(1j * th); dz_arr = 1j * z_arr * (2.0 * np.pi / Mpts)

        def eval_mw(piT, eV):
            res1, res2 = 0j, 0j
            for z, dz in zip(z_arr, dz_arr):
                gL = -piT * np.exp(-0.5j * eV * z) / np.sinh(piT * z)
                gR = -piT * np.exp(+0.5j * eV * z) / np.sinh(piT * z)
                dF = 2j * piT * np.sin(0.5 * eV * z) / np.sinh(piT * z)
                G_fwd = gL * AL + gR * AR
                G_bwd_T = -gR * AL.T - gL * AR.T
                Sig_lt = U_out * (G_fwd * G_fwd) * G_bwd_T
                res1 += (-2j * np.pi * gR * np.trace(ML @ Sig_lt)) * dz / (2j * np.pi)
                res2 += (np.pi * dF * np.trace(M2 @ Sig_lt)) * dz / (2j * np.pi)
            return ((res1 + res2) / eV).real

        I_T_mic = eval_mw(1.0, 1e-4)
        I_V_mic = eval_mw(1e-4, 1.0)
        I_T_fl = (1.0 / 3.0) * ((R0 - T0) * L1**2 + R0 * L2p**2 - T0 * L2m**2)
        I_V_fl = (1.0 / 12.0) * (R0 - T0) * L1**2 + R0 * (1.0 / 3.0 - 0.25 * T0) * L2p**2 - T0 * (1.0 / 3.0 - 0.25 * R0) * L2m**2

        W1 = np.diag(0.5 * U_arr * (np.diag(AL).real - np.diag(AR).real))
        dGR_on = (-1j * np.pi * A) @ W1 @ GR
        dAL_on = (1.0 / (2.0 * np.pi)) * (dGR_on @ GamL @ GA + GR @ GamL @ dGR_on.conj().T)
        dAR_on = (1.0 / (2.0 * np.pi)) * (dGR_on @ GamR @ GA + GR @ GamR @ dGR_on.conj().T)
        W2_on = np.diag(0.5 * U_arr * (np.diag(dAL_on).real - np.diag(dAR_on).real))
        t0 = 1j * gm * GR[0, N - 1]
        c1_mic = float(2.0 * np.real(np.conj(t0) * (1j * gm * (GR @ W2_on @ GR)[0, N - 1])))
        t1 = 1j * gm * (GR @ W1 @ GR)[0, N - 1]
        t2_on = 1j * gm * (GR @ W1 @ (-1j * np.pi * A) @ W1 @ GR)[0, N - 1]
        c2_mic = float(abs(t1)**2 + 2.0 * np.real(np.conj(t0) * t2_on))
        c1_fl = 2.0 * (phi_ee + phi_oo - phi_s) * phi_p * T0 * R0
        c2_fl = -2.0 * phi_s * phi_p * T0 * R0
        return T0, I_T_mic, I_T_fl, I_V_mic, I_V_fl, c1_mic, c1_fl, c2_mic, c2_fl

    N21 = 21
    j21 = np.arange(N21) - 10.0
    l21 = j21 / 10.5
    U21 = 0.7 * np.exp(-l21**6 / (1.0 - l21**2))
    micro_cases = [
        ("1-site dot (V=0.5)",       np.array([0.5]),                     np.array([1.0]),                     0.0),
        ("2-site barrier (V=0.3)",   np.array([0.3, 0.3]),                np.array([1.0, 1.0]),                0.0),
        ("5-site QPC (Vc=0.8)",      np.array([0.1, 0.5, 0.8, 0.5, 0.1]), np.array([0.5, 0.9, 1.0, 0.9, 0.5]), 0.0),
        ("21-site QPC (Vc=+0.1)",    np.maximum(0.0, 1.1 * (1 - (j21 / 10.5)**2)), U21, -1.0),
        ("21-site QPC (Vc=-0.1)",    np.maximum(0.0, 0.9 * (1 - (j21 / 10.5)**2)), U21, -1.0),
    ]
    print("\n  Microscopic real-space SOPT (sunset) + self-consistent Hartree (1-tad + 2-tad):")
    for nm, Vp, Up, mu_v in micro_cases:
        T0, ITm, ITf, IVm, IVf, c1m, c1f, c2m, c2f = verify_micro_chain(Vp, Up, mu_v)
        assert abs(ITm - ITf) < 1e-6, f"Sunset T fail on {nm}: {ITm} vs {ITf}"
        assert abs(IVm - IVf) < 1e-6, f"Sunset V fail on {nm}: {IVm} vs {IVf}"
        assert abs(c1m - c1f) < 1e-12, f"1-tad fail on {nm}: {c1m} vs {c1f}"
        assert abs(c2m - c2f) < 1e-12, f"2-tad fail on {nm}: {c2m} vs {c2f}"
        print(f"    {nm:23s} | T0={T0:.4f} | dI_T err={abs(ITm-ITf):.1e} | dI_V_sun err={abs(IVm-IVf):.1e} | 1tad err={abs(c1m-c1f):.1e} | 2tad err={abs(c2m-c2f):.1e}")
    print("  [PASS] SUITE 1 COMPLETE (all chiral + microscopic real-space SOPT/dipole tests PASSED)\n")


# =============================================================================
# SUITE 2: EXACT THEOREM 2 — CAUSAL FINITE-BANDWIDTH 2-CHANNEL SHOT NOISE
# =============================================================================
def run_suite2():
    print("=" * 80)
    print("SUITE 2: EXACT THEOREM 2 — CAUSAL FINITE-BANDWIDTH 2-CHANNEL SHOT NOISE")
    print("=" * 80)

    C_pos = [0, 2, 4, 6, 7]; v_C = [0, 1, 2, 3, 3]
    A_pos = [1, 3, 5, 8, 9]; v_A = [0, 1, 2, 3, 3]
    valid_1tad = []
    for p in permutations(range(5)):
        if any(v_A[k] == v_C[p[k]] for k in range(5)):
            continue
        adj = {v: set() for v in range(4)}
        for k in range(5):
            adj[v_A[k]].add(v_C[p[k]]); adj[v_C[p[k]]].add(v_A[k])
        vis = {0}; st = [0]
        while st:
            u = st.pop()
            for w in adj[u]:
                if w not in vis: vis.add(w); st.append(w)
        if len(vis) < 4:
            continue
        seq = []
        for k in range(5): seq.extend([A_pos[k], C_pos[p[k]]])
        edges = [(v_A[k], v_C[p[k]]) for k in range(5)]
        out_e = {v: [] for v in range(4)}
        for k, (u, v) in enumerate(edges): out_e[u].append((k, v))
        cycles = []
        for k_start, nxt in out_e[3]:
            cyc = [k_start]; cur = nxt
            while cur != 3:
                k_n, cur = out_e[cur][0]; cyc.append(k_n)
            cycles.append(cyc)
        valid_1tad.append((p, perm_sign(seq), edges, cycles))
    assert len(valid_1tad) == 24

    u_gl, wt_gl = leggauss(160)
    w_inf = np.tan(0.5 * np.pi * u_gl)
    dw_inf = (0.5 * np.pi / np.cos(0.5 * np.pi * u_gl)**2) * wt_gl
    int_gR2 = np.sum(dw_inf * (np.pi / (w_inf + 1j))**2) / (2.0 * np.pi)
    assert abs(int_gR2) < 1e-12
    print(f"  Causal Green's function check: |int (g^R)^2 dw/(2pi)| = {abs(int_gR2):.2e}")

    def precompute_causal_V(V_bias, D=1.0):
        x_in, w_in = leggauss(28); x_out, w_out = leggauss(72)
        w1 = 0.5 * V_bias * x_in; wt1 = 0.5 * V_bias * w_in
        w2a = 0.5 * V_bias + V_bias * (x_in + 1.0); wt2a = V_bias * w_in
        u = 0.25 * np.pi * (x_out + 1.0); du = 0.25 * np.pi * w_out
        w2b = 2.5 * V_bias + D * np.tan(u); wt2b = D / (np.cos(u)**2) * du
        w_pos = np.concatenate([w2a, w2b]); wt_pos = np.concatenate([wt2a, wt2b])
        w = np.concatenate([-w_pos[::-1], w1, w_pos])
        wt = np.concatenate([wt_pos[::-1], wt1, wt_pos])
        Nw = len(w); rho = D**2 / (w**2 + D**2)
        f0 = np.where(w < -0.5 * V_bias, 1.0, np.where(w <= 0.5 * V_bias, 0.5, 0.0))
        df = np.where(np.abs(w) <= 0.5 * V_bias, 0.5, 0.0)
        G_w = np.zeros((3, 2, 2, Nw, 4, 4), dtype=np.complex128)
        Gl = (2j * np.pi * rho * f0)[:, None, None] * I4 + (2j * np.pi * rho * df)[:, None, None] * X4
        Gg = (-2j * np.pi * rho * (1.0 - f0))[:, None, None] * I4 + (2j * np.pi * rho * df)[:, None, None] * X4
        gR_m = {-1: np.zeros(Nw, dtype=np.complex128), 0: np.pi * D / (w + 1j * D), +1: -2j * np.pi * rho}
        gA_m = {-1: +2j * np.pi * rho, 0: np.pi * D / (w - 1j * D), +1: np.zeros(Nw, dtype=np.complex128)}
        for dy_i, dy in enumerate((-1, 0, +1)):
            G_w[dy_i, 0, 1] = Gl; G_w[dy_i, 1, 0] = Gg
            G_w[dy_i, 0, 0] = gR_m[dy][:, None, None] * I4 + Gl
            G_w[dy_i, 1, 1] = (-gA_m[dy])[:, None, None] * I4 + Gl

        xt, wtt = leggauss(44)
        t_edges = sorted(set([0.0, 0.1/D, 0.5/D, 2.0/D, 8.0/D, 25.0/D, 0.2/V_bias, 1.0/V_bias, 5.0/V_bias, 25.0/V_bias, 100.0/V_bias, 400.0/V_bias]))
        ts, wts = [], []
        for a, b in zip(t_edges[:-1], t_edges[1:]):
            if b - a < 1e-13: continue
            ts.append(0.5 * (b - a) * xt + 0.5 * (b + a)); wts.append(0.5 * (b - a) * wtt)
        t_pos = np.concatenate(ts); wt_pos = np.concatenate(wts)
        t_all = np.concatenate([-t_pos[::-1], t_pos])
        wt_t = np.concatenate([wt_pos[::-1], wt_pos]) / (2.0 * np.pi)
        Nt = len(t_all)

        xs_s, ws_s = leggauss(56); q = 0.5 * (xs_s + 1.0); dq = 0.5 * ws_s
        pos = t_all > 0; tp = t_all[pos]
        s_lo = np.minimum(D, 1.0 / tp); s_hi = np.maximum(D, 1.0 / tp)
        log_r = np.log(s_hi / s_lo + 1e-30)
        s_mid = s_lo[:, None] * np.exp(log_r[:, None] * q[None, :]); ds_mid = s_mid * log_r[:, None] * dq[None, :]
        s_a = s_hi[:, None] * (10.0**q[None, :]); ds_a = s_a * np.log(10.0) * dq[None, :]
        s_b = 10.0 * s_hi[:, None] * (10.0**q[None, :]); ds_b = s_b * np.log(10.0) * dq[None, :]
        s_c = 100.0 * s_hi[:, None] / q[None, :]; ds_c = 100.0 * s_hi[:, None] * (dq / (q**2))[None, :]
        s = np.concatenate([s_lo[:, None] * q[None, :], s_mid, s_a, s_b, s_c], axis=1)
        ds = np.concatenate([s_lo[:, None] * dq[None, :], ds_mid, ds_a, ds_b, ds_c], axis=1)
        st = s * tp[:, None]; c_ang = 0.4
        w0 = -0.5 * V_bias + (-c_ang + 1j) * s; w2 = +0.5 * V_bias + (+c_ang + 1j) * s
        e0 = np.exp((-1.0 - c_ang * 1j) * st); e2 = np.exp((-1.0 + c_ang * 1j) * st)
        r0 = D**2 / (w0**2 + D**2); r2 = D**2 / (w2**2 + D**2)
        Js_reg = {}
        for mp in (1, 2, 3):
            x = D * tp
            if mp == 1: res_u = np.pi * D * np.exp(-x)
            elif mp == 2: res_u = 0.5 * np.pi * D * (1.0 + x) * np.exp(-x)
            else: res_u = 0.125 * np.pi * D * (3.0 + 3.0 * x + x**2) * np.exp(-x)
            J = np.zeros((3, Nt), dtype=np.complex128)
            J0_p = (c_ang - 1j) * np.exp(-0.5j * V_bias * tp) * np.sum(ds * e0 * (r0**mp), axis=1)
            J2_p = (c_ang + 1j) * np.exp(+0.5j * V_bias * tp) * np.sum(ds * e2 * (r2**mp), axis=1)
            J[0, pos] = J0_p; J[1, pos] = res_u - J0_p - J2_p; J[2, pos] = J2_p
            J[:, ~pos] = np.conj(J[:, pos][:, ::-1])
            Js_reg[mp] = J
        J1 = Js_reg[1]
        F_f0 = J1[0] + 0.5 * J1[1]; F_df = 0.5 * J1[1]; F_tot = J1[0] + J1[1] + J1[2]
        F_gR = np.where(t_all < 0, -2j * np.pi**2 * D * np.exp(-D * np.abs(t_all)), 0.0)
        F_gA = np.where(t_all > 0, +2j * np.pi**2 * D * np.exp(-D * np.abs(t_all)), 0.0)
        G0_t = np.zeros((2, 2, Nt, 4, 4), dtype=np.complex128)
        Gl_t = (2j * np.pi * F_f0)[:, None, None] * I4 + (2j * np.pi * F_df)[:, None, None] * X4
        Gg_t = (-2j * np.pi * (F_tot - F_f0))[:, None, None] * I4 + (2j * np.pi * F_df)[:, None, None] * X4
        G0_t[0, 1] = Gl_t; G0_t[1, 0] = Gg_t
        G0_t[0, 0] = F_gR[:, None, None] * I4 + Gl_t
        G0_t[1, 1] = (-F_gA)[:, None, None] * I4 + Gl_t
        r_idx = np.where(w < -0.5 * V_bias, 0, np.where(w <= 0.5 * V_bias, 1, 2))
        int_rho2 = np.array([np.sum(wt[r_idx == r] * rho[r_idx == r]**2) for r in range(3)])
        return (V_bias, D, w, wt, G_w, wt_t, Js_reg[2], Js_reg[3], G0_t, int_rho2)

    def eval_cached_noise(cache, p_vec, Delta, J1s=None, J2s=None):
        V_bias, D, w, wt, G_w, wt_t, J2, J3, G0_t, int_rho2 = cache
        V_mat = build_V_b(*p_vec, Delta)
        Js = make_J(Delta)
        if J1s is None: J1s = Js
        if J2s is None: J2s = Js
        B0_r = np.zeros((2, 2, 3, 4, 4), dtype=np.complex128)
        B1_r = np.zeros((2, 2, 3, 4, 4), dtype=np.complex128)
        ESE_r = np.zeros((2, 2, 3, 4, 4), dtype=np.complex128)
        for e1 in range(2):
            for e2 in range(2):
                for r in range(3):
                    for y1 in (-1, +1):
                        B0_r[e1, e2, r] += Gtab_flat[-y1 + 1, e2, 0, r] @ J1s[y1] @ Gtab_flat[y1 + 1, 0, e1, r]
                        B1_r[e1, e2, r] += Gtab_flat[-y1 + 1, e2, 1, r] @ J2s[y1] @ Gtab_flat[y1 + 1, 1, e1, r]
                        for y2 in (-1, +1):
                            dy12 = int(np.sign(y1 - y2)) + 1; dy21 = int(np.sign(y2 - y1)) + 1
                            ESE_r[e1, e2, r] += Gtab_flat[-y1 + 1, e2, 0, r] @ J1s[y1] @ Gtab_flat[dy12, 0, 1, r] @ J2s[y2] @ Gtab_flat[y2 + 1, 1, e1, r]
                            ESE_r[e1, e2, r] += Gtab_flat[-y2 + 1, e2, 1, r] @ J2s[y2] @ Gtab_flat[dy21, 1, 0, r] @ J1s[y1] @ Gtab_flat[y1 + 1, 0, e1, r]
        B0_t = np.einsum('rn,efrij->efnij', J2, B0_r)
        B1_t = np.einsum('rn,efrij->efnij', J2, B1_r)
        ESE_t = np.einsum('rn,efrij->efnij', J3, ESE_r)
        tot_0 = 0j
        for e1 in range(2):
            for e2 in range(2):
                ksgn = ETAS[e1] * ETAS[e2]
                G12_p = G0_t[e1, e2]; G21_m = G0_t[e2, e1, ::-1]
                T1 = np.einsum('abcd,nce,ndf->nabef', V_mat, G12_p, G12_p)
                T2 = np.einsum('efgh,nga,nhb->nefab', V_mat, ESE_t[e1, e2, ::-1], G21_m)
                tot_0 += ksgn * 16.0 * np.einsum('n,nabef,nefab->', wt_t, T1, T2)
                T1_m = np.einsum('abcd,nce,ndf->nabef', V_mat, G0_t[e1, e2, ::-1], G0_t[e1, e2, ::-1])
                T2_pp = np.einsum('efgh,nga,nhb->nefab', V_mat, B0_t[e1, e2], B1_t[e1, e2])
                tot_0 += ksgn * 16.0 * np.einsum('n,nabef,nefab->', wt_t, T1_m, T2_pp)
                T1_ph = np.einsum('abcd,nce,ndf->nabef', V_mat, B1_t[e2, e1], G12_p)
                T2_ph = np.einsum('efgh,nga,nhb->nefab', V_mat, B0_t[e1, e2, ::-1], G21_m)
                tot_0 += ksgn * 32.0 * np.einsum('n,nabef,nefab->', wt_t, T1_ph, T2_ph)
                B0_int = np.einsum('r,rij->ij', int_rho2, B0_r[e1, e1])
                B1_int = np.einsum('r,rij->ij', int_rho2, B1_r[e2, e2])
                K1 = np.einsum('abcd,ca->bd', V_mat, B0_int); K2 = np.einsum('efgh,ge->fh', V_mat, B1_int)
                tot_0 += ksgn * (-32.0) * np.einsum('n,ab,nbc,cd,nda->', wt, K1, G_w[1, e1, e2], K2, G_w[1, e2, e1])
        f0 = (tot_0 / (4096.0 * np.pi**6)).real

        fac_dip = D * np.arctan(0.5 * V_bias / D)
        h_dip = np.einsum('abcd,db->ac', V_mat, fac_dip * X4)
        f1 = 0.0; f2 = 0.0
        if np.max(np.abs(h_dip)) > 1e-15:
            Nw = len(w)
            e1_arr = np.array([0, 0, 1, 1])
            e2_arr = np.array([0, 1, 0, 1])
            ksgn4 = np.array([ETAS[0]*ETAS[0], ETAS[0]*ETAS[1], ETAS[1]*ETAS[0], ETAS[1]*ETAS[1]])
            kv_tbl = np.array([[0, 0, 0, 0], [1, 1, 1, 1], e1_arr, e2_arr])
            tot_1 = 0j
            for p, sgn, edges, cycles in valid_1tad:
                for y1 in (-1, +1):
                    for y2 in (-1, +1):
                        yv = [y1, y2, 0, 0]; vmat = [J1s[y1], J2s[y2], h_dip]
                        cmats, caxes = [], []
                        for cyc in cycles:
                            M_w = np.broadcast_to(I4, (4, Nw, 4, 4)).copy()
                            for ke in cyc:
                                u, v = edges[ke]; dy = int(np.sign(yv[u] - yv[v])) + 1
                                M_w = M_w @ G_w[dy, kv_tbl[u], kv_tbl[v]]
                                if v != 3:
                                    M_w = M_w @ vmat[v]
                            cmats.append(np.einsum('n,enij->eij', wt, M_w))
                            caxes.append((3 if cyc[0] == 3 else 2, 0 if p[cyc[-1]] == 3 else 1))
                        (a0, c0), (a1, c1) = caxes; ch = ['a', 'b', 'c', 'd']
                        tot_1 += sgn * np.einsum(f'e,abcd,e{ch[a0]}{ch[c0]},e{ch[a1]}{ch[c1]}->', ksgn4, V_mat, cmats[0], cmats[1])
            f1 = (tot_1 * (-1j / (256.0 * np.pi**5))).real
            cycles2 = [(0, p[0], p[1], p[2]) for p in permutations([1, 2, 3])]
            tot_2 = 0j
            for cyc in cycles2:
                for y1 in (-1, +1):
                    for y2 in (-1, +1):
                        yv = [y1, y2, 0, 0]; vmat = [J1s[y1], J2s[y2], h_dip, h_dip]
                        M_w = np.broadcast_to(I4, (4, Nw, 4, 4)).copy()
                        for idx in range(4):
                            u = cyc[idx]; v = cyc[(idx + 1) % 4]; dy = int(np.sign(yv[u] - yv[v])) + 1
                            M_w = M_w @ G_w[dy, kv_tbl[u], kv_tbl[v]] @ vmat[v]
                        tot_2 += np.einsum('e,n,enii->', ksgn4, wt, M_w)
            f2 = (tot_2 / (64.0 * np.pi**4)).real
        return f0 + f1 + f2

    Vs = np.array([0.01, 0.02, 0.03, 0.04, 0.06])
    caches = {V: precompute_causal_V(V, D=1.0) for V in Vs}
    A_vand = np.column_stack([Vs, Vs**2, Vs**3, Vs**4, Vs**5])

    def extract_causal_a123(p, D_ang, J1s=None, J2s=None):
        vals = np.array([eval_cached_noise(caches[V], p, D_ang, J1s, J2s) for V in Vs])
        c = np.linalg.solve(A_vand, vals)
        return c[0], c[1], c[2]

    noise_tests = [
        ("Mora 2015 1ch (ee)",       (1.0, 0.0, 0.0, 0.0, 0.0), 0.62),
        ("Lunde 2009 open (T0=1)",   (1.3, 0.4, 0.6, 0.9, 0.5), 0.5 * np.pi),
        ("Homogeneous wire (T0=1)",  (3.0, 3.0, 1.0, 2.0, 0.0), 0.5 * np.pi),
        ("Cross ee+p (no cos6D!)",   (1.0, 0.0, 1.0, 0.0, 0.0), 0.62),
        ("Cross p+s",                (0.0, 0.0, 1.0, 1.0, 0.0), 0.62),
        ("Charge-flavor H_tot+p",    (1.0, 1.0, 1.0, 1.0, 1.0), 0.62),
        ("T0=0.5 positive flip",     (1.4, 0.2, 0.8, 0.6, 1.2), 0.25 * np.pi),
        ("Generic 5-coupling",       (1.3, 0.7, 0.5, 1.1, 0.9), 0.35),
    ]
    max_diff = 0.0
    for lbl, p, D_ang in noise_tests:
        a1, a2, a3 = extract_causal_a123(p, D_ang)
        th2 = theorem2_S2b(*p, D_ang)
        diff = abs(a3 - th2)
        max_diff = max(max_diff, diff)
        assert abs(a1) < 1e-7 and abs(a2) < 1e-5, f"Nonzero a1={a1} or a2={a2} on {lbl}"
        assert diff < 1e-4, f"Theorem 2 mismatch on {lbl}: {a3} vs {th2}"
        print(f"  {lbl:25s} | a1={a1:+.1e} a2={a2:+.1e} | a3={a3:+.8f} | Thm2={th2:+.8f} | diff={diff:.1e}")

    D_w = 0.62; p_w = (1.3, 0.7, 0.5, 1.1, 0.9)
    Js_w = make_J(D_w)
    JL = {-1: I4 + X4, +1: -I4 + Js_w[+1]}
    JR = {-1: -I4 + X4, +1: I4 + Js_w[+1]}
    s_ll = eval_cached_noise(caches[0.02], p_w, D_w, JL, JL)
    s_rr = eval_cached_noise(caches[0.02], p_w, D_w, JR, JR)
    s_lr = eval_cached_noise(caches[0.02], p_w, D_w, JL, JR)
    s_sym = eval_cached_noise(caches[0.02], p_w, D_w, Js_w, Js_w)
    ward_err = max(abs(s_ll - s_sym), abs(s_rr - s_sym), abs(s_lr - s_sym)) / abs(s_sym)
    lr_sym_err = abs(s_ll - s_rr) / abs(s_sym)
    assert ward_err < 1e-5 and lr_sym_err < 1e-8, f"Ward err={ward_err}, LR err={lr_sym_err}"
    print(f"  Exact U(1) Ward identity (V=0.02D): |S_LL-S_RR|/S_sym={lr_sym_err:.2e}, max|S_ab-S_sym|/S_sym={ward_err:.2e}")
    print(f"  [PASS] SUITE 2 COMPLETE (max |a3 - Thm2| = {max_diff:.2e})\n")


# =============================================================================
# SUITE 3: THEOREM 3 — SUSCEPTIBILITIES, c_B, NON-UNIQUENESS & tau_x VERTEX
# =============================================================================
def run_suite3():
    print("=" * 80)
    print("SUITE 3: THEOREM 3 — SUSCEPTIBILITIES, c_B, NON-UNIQUENESS & tau_x ANALYSIS")
    print("=" * 80)

    # [3A] Microscopic 5-site chain susceptibility & nonlinear HF c_B verification
    N = 5
    H0 = np.diag([0.1, 0.4, 0.7, 0.4, 0.1])
    for i in range(N - 1): H0[i, i + 1] = -1.0; H0[i + 1, i] = -1.0
    Gamma = 2.0
    Sig_wb = np.zeros((N, N), dtype=np.complex128)
    Sig_wb[0, 0] = -0.5j * Gamma; Sig_wb[N - 1, N - 1] = -0.5j * Gamma
    P_op = np.eye(N)[::-1]; Pe = 0.5 * (np.eye(N) + P_op); Po = 0.5 * (np.eye(N) - P_op)

    def phases_wb(H_sp, w):
        GR = np.linalg.inv(w * np.eye(N) - H_sp - Sig_wb)
        se = 1.0 - 1j * Gamma * (GR[0, 0] + GR[0, N - 1])
        so = 1.0 - 1j * Gamma * (GR[0, 0] - GR[0, N - 1])
        return 0.5 * np.angle(se), 0.5 * np.angle(so), abs(0.5 * (se - so))**2, GR

    _, _, _, GR0 = phases_wb(H0, 0.0)
    A0 = (-1.0 / np.pi) * GR0.imag
    eve, vce = np.linalg.eigh(Pe @ A0 @ Pe); evo, vco = np.linalg.eigh(Po @ A0 @ Po)
    pe = np.sqrt(eve[-1]) * vce[:, -1]; po = np.sqrt(evo[-1]) * vco[:, -1]
    U_val, W_val = 0.3, 0.15
    V_int = U_val * np.eye(N)
    for i in range(N - 1): V_int[i, i + 1] = W_val; V_int[i + 1, i] = W_val
    phi_ee = np.pi * (pe**2 @ V_int @ pe**2)
    phi_oo = np.pi * (po**2 @ V_int @ po**2)
    W_dir = np.pi * (pe**2 @ V_int @ po**2)
    W_ex = np.pi * ((pe * po) @ V_int @ (pe * po))
    phi_s = W_dir + W_ex; phi_t = W_dir - W_ex

    dB = 1e-5
    dH_B = -0.5 * dB * (V_int * A0)
    dep, dop, _, _ = phases_wb(H0 + dH_B, +0.5 * dB); dem, dom, _, _ = phases_wb(H0 - dH_B, -0.5 * dB)
    dep0, dop0, _, _ = phases_wb(H0, +0.5 * dB); dem0, dom0, _, _ = phases_wb(H0, -0.5 * dB)
    d_xse = ((dep - dem) - (dep0 - dem0)) / (2.0 * dB * np.pi)
    d_xso = ((dop - dom) - (dop0 - dom0)) / (2.0 * dB * np.pi)
    fl_xse = (phi_ee + 0.5 * (phi_s - phi_t)) / (2.0 * np.pi)
    fl_xso = (phi_oo + 0.5 * (phi_s - phi_t)) / (2.0 * np.pi)

    dmu = 1e-5
    dH_m = np.diag(V_int @ (2.0 * dmu * np.diag(A0))) - dmu * (V_int * A0)
    dep, dop, _, _ = phases_wb(H0 + dH_m, +dmu); dem, dom, _, _ = phases_wb(H0 - dH_m, -dmu)
    dep0, dop0, _, _ = phases_wb(H0, +dmu); dem0, dom0, _, _ = phases_wb(H0, -dmu)
    d_xce = 2.0 * ((dep - dem) - (dep0 - dem0)) / (2.0 * dmu * np.pi)
    d_xco = 2.0 * ((dop - dom) - (dop0 - dom0)) / (2.0 * dmu * np.pi)
    fl_xce = -2.0 * (phi_ee + 0.5 * (phi_s + 3.0 * phi_t)) / np.pi
    fl_xco = -2.0 * (phi_oo + 0.5 * (phi_s + 3.0 * phi_t)) / np.pi
    assert max(abs(d_xse - fl_xse), abs(d_xso - fl_xso), abs(d_xce - fl_xce), abs(d_xco - fl_xco)) < 1e-10
    print(f"  [3A] 5-site chain (U={U_val}, W_nn={W_val}, phi_t={phi_t:.5f}):")
    print(f"       d(chi_s,e) err={abs(d_xse-fl_xse):.2e} | d(chi_s,o) err={abs(d_xso-fl_xso):.2e}")
    print(f"       d(chi_c,e) err={abs(d_xce-fl_xce):.2e} | d(chi_c,o) err={abs(d_xco-fl_xco):.2e}")

    xs, ws = leggauss(48)
    u = 0.25 * np.pi * (xs + 1.0); du = 0.25 * np.pi * ws
    s_g = 2.0 * np.tan(u); ds_g = 2.0 / (np.cos(u)**2) * du

    def get_rho(H_sp, mu_sp):
        res = np.zeros((N, N), dtype=float)
        for si, dsi in zip(s_g, ds_g):
            res += dsi * np.linalg.inv((mu_sp + 1j * si) * np.eye(N) - H_sp - Sig_wb).real
        return 0.5 * np.eye(N) + (1.0 / np.pi) * res

    rho0 = get_rho(H0, 0.0)

    def eval_hf_B(Bv):
        Hu, Hd = H0.copy(), H0.copy()
        for _ in range(30):
            ru = get_rho(Hu, +0.5 * Bv) - rho0; rd = get_rho(Hd, -0.5 * Bv) - rho0
            Hun = H0 + np.diag(V_int @ np.diag(ru + rd)) - V_int * ru
            Hdn = H0 + np.diag(V_int @ np.diag(ru + rd)) - V_int * rd
            if max(np.max(np.abs(Hun - Hu)), np.max(np.abs(Hdn - Hd))) < 1e-14:
                Hu, Hd = Hun, Hdn; break
            Hu, Hd = Hun, Hdn
        deu, dou, Tu, _ = phases_wb(Hu, +0.5 * Bv)
        _, _, Td, _ = phases_wb(Hd, -0.5 * Bv)
        return deu, dou, 0.5 * (Tu + Td)

    hB = 2e-3
    de0, do0, g0 = eval_hf_B(0.0); dep, dop, gp = eval_hf_B(+hB); dem, dom, gm = eval_hf_B(-hB)
    D0 = de0 - do0
    D1 = ((dep - dop) - (dem - dom)) / (2.0 * hB)
    D2 = ((dep - dop) - 2.0 * D0 + (dem - dom)) / (hB**2)
    cB_num = -(gp - 2.0 * g0 + gm) / (2.0 * hB**2)
    cB_th3 = -np.cos(2.0 * D0) * D1**2 - 0.5 * np.sin(2.0 * D0) * D2
    assert abs(cB_num - cB_th3) < 1e-6
    print(f"       Self-consistent HF c_B={cB_num:+.8f} vs Theorem 3={cB_th3:+.8f} (diff={abs(cB_num-cB_th3):.2e})")

    # [3B] Exact Linear-Algebra Rank & Nullity Analysis for the 7 First-Order FL Parameters
    # Parameter ordering: [alpha_{1,e}, alpha_{1,o}, phi_ee, phi_oo, phi_p, phi_s, phi_t]
    M4 = np.array([
        [1, 0,  1,  0, 0,  0.5, -0.5],  # 2*pi*chi_{s,e}
        [0, 1,  0,  1, 0,  0.5, -0.5],  # 2*pi*chi_{s,o}
        [1, 0, -1,  0, 0, -0.5, -1.5],  # (pi/2)*chi_{c,e}
        [0, 1,  0, -1, 0, -0.5, -1.5],  # (pi/2)*chi_{c,o}
    ], dtype=float)
    M5 = np.vstack([M4, [1, 1, 0, 0, 0, 0, 0]])  # + linear specific heat gamma_imp ~ a1_e + a1_o
    M7_diag = np.vstack([
        M5,
        [1, 1,  1,  1, 0, -1.0,  1.0],  # nonlocal parity-staggered spin chi_{s,P} (m_e - m_o)
        [1, 1, -1, -1, 0,  1.0,  3.0],  # nonlocal parity-staggered charge chi_{c,P} (n_e - n_o)
    ])
    row_tx0 = np.array([0.5, 0.5, 0.0, 0.0, -1.0, -0.5, 1.5])  # unrenormalized taux*s0
    row_txz = np.array([0.5, 0.5, 0.0, 0.0, +1.0, +0.5, 0.5])  # unrenormalized taux*sz
    row_ty0 = np.array([0.5, 0.5, 0.0, 0.0, +1.0, -0.5, 1.5])  # unrenormalized tauy*s0 (T-odd)
    M5_tx0 = np.vstack([M5, row_tx0])
    M5_tx0z = np.vstack([M5, row_tx0, row_txz])
    M7_tx0 = np.vstack([M7_diag, row_tx0])
    M5_txy = np.vstack([M5, row_tx0, row_ty0])

    r4 = int(np.linalg.matrix_rank(M4))
    r5 = int(np.linalg.matrix_rank(M5))
    r7 = int(np.linalg.matrix_rank(M7_diag))
    r5_tx0 = int(np.linalg.matrix_rank(M5_tx0))
    r5_tx0z = int(np.linalg.matrix_rank(M5_tx0z))
    r7_tx0 = int(np.linalg.matrix_rank(M7_tx0))
    r5_txy = int(np.linalg.matrix_rank(M5_txy))
    assert (r4, r5, r7, r5_tx0, r5_tx0z, r7_tx0, r5_txy) == (4, 5, 6, 6, 6, 7, 7)

    targets = {
        "alpha_{1-}": np.array([1, -1, 0, 0, 0, 0, 0], float),
        "alpha_{1+}": np.array([1,  1, 0, 0, 0, 0, 0], float),
        "Lambda_1":   np.array([0, 0,  1, -1, 0,  0, 0], float),
        "Lambda_2,0": np.array([0, 0,  1,  1, 0, -2, 0], float),
        "Lambda_2+":  np.array([0, 0,  1,  1, 2, -2, 0], float),
        "Lambda_2-":  np.array([0, 0,  1,  1, -2, -2, 0], float),
        "phi_p":      np.array([0, 0,  0,  0, 1,  0, 0], float),
        "phi_t":      np.array([0, 0,  0,  0, 0,  0, 1], float),
    }

    def is_fixed(M, vec):
        x, _, _, _ = np.linalg.lstsq(M.T, vec, rcond=None)
        return float(np.linalg.norm(M.T @ x - vec))

    print("\n  [3B] Exact rank/nullity analysis (7 first-order FL parameters vs listed static responses):")
    print(f"       4 uniform parity-diag susceptibilities (M4)   : rank={r4}, nullity={7-r4}")
    print(f"       + linear specific heat gamma_imp (M5)         : rank={r5}, nullity={7-r5}")
    print(f"       + nonlocal parity-staggered tau_z (M7_diag)   : rank={r7}, nullity={7-r7}")
    print(f"       M5 + unrenorm tilde_tau_x*s0 (& *sz)          : rank={r5_tx0} (both={r5_tx0z}), nullity={7-r5_tx0z}")
    print(f"       M7_diag + unrenorm tilde_tau_x*s0 (or +tau_y) : rank={r7_tx0} (M5+tx+ty={r5_txy}), nullity=0")
    for nm, vec in targets.items():
        e4, e5, e7, etx = is_fixed(M4, vec), is_fixed(M5, vec), is_fixed(M7_diag, vec), is_fixed(M5_tx0z, vec)
        s4 = "FIXED" if e4 < 1e-12 else f"FREE(r={e4:.2f})"
        s5 = "FIXED" if e5 < 1e-12 else f"FREE(r={e5:.2f})"
        s7 = "FIXED" if e7 < 1e-12 else f"FREE(r={e7:.2f})"
        stx = "FIXED" if etx < 1e-12 else f"FREE(r={etx:.2f})"
        print(f"         {nm:11s} | M4: {s4:13s} | M5: {s5:13s} | M7_diag: {s7:13s} | M5+tx(0,z): {stx:13s}")
    assert is_fixed(M4, targets["alpha_{1-}"]) < 1e-14 and is_fixed(M4, targets["Lambda_1"]) < 1e-14
    assert is_fixed(M5, targets["Lambda_2+"]) > 1.0 and is_fixed(M5, targets["Lambda_2-"]) > 1.0
    assert is_fixed(M7_diag, targets["Lambda_2,0"]) < 1e-14 and is_fixed(M7_diag, targets["phi_p"]) > 0.99
    assert is_fixed(M5_tx0z, targets["phi_p"]) > 0.35 and is_fixed(M5_tx0z, targets["Lambda_2+"]) > 2.5 and is_fixed(M5_tx0z, targets["Lambda_2-"]) > 1.2

    # Explicit 2-parameter kernel shift (eta, zeta) for M5 leaving all 4 susceptibilities & gamma_imp invariant:
    eta, zeta = 0.37, -0.53
    dp_null = np.array([0.0, 0.0, eta, eta, zeta, -2.0 * eta, 0.0])
    assert np.max(np.abs(M5 @ dp_null)) < 1e-15
    dL2p = float(targets["Lambda_2+"] @ dp_null)
    dL2m = float(targets["Lambda_2-"] @ dp_null)
    assert abs(dL2p - (6.0 * eta + 2.0 * zeta)) < 1e-14 and abs(dL2m - (6.0 * eta - 2.0 * zeta)) < 1e-14
    print(f"       Explicit M5 kernel shift (eta,zeta): max|M5*dp|={np.max(np.abs(M5@dp_null)):.1e}, d(L2+,L2-)=(6*eta+2*zeta, 6*eta-2*zeta) exact (det J = -24)")

    # Explicit 1-parameter kernel shift for M5 + unrenormalized (taux*s0, taux*sz):
    dp_tx = np.array([0.0, 0.0, eta, eta, eta, -2.0 * eta, 0.0])
    assert np.max(np.abs(M5_tx0z @ dp_tx)) < 1e-15
    assert abs(float(targets["phi_p"] @ dp_tx) - eta) < 1e-15
    assert abs(float(targets["Lambda_2+"] @ dp_tx) - 8.0 * eta) < 1e-14
    assert abs(float(targets["Lambda_2-"] @ dp_tx) - 4.0 * eta) < 1e-14
    print(f"       Explicit M5+tx(0,z) kernel shift: max|(M5+tx)*dp|={np.max(np.abs(M5_tx0z@dp_tx)):.1e}, d(phi_p,L2+,L2-)=(eta, 8*eta, 4*eta) exact")

    # [3C] Standing-Wave HF Response Matrix & Exact 4-Mode Fock-Space Commutator Hierarchy
    pe_t, po_t, pp_t, ps_t, pt_t = 1.3, 0.7, 0.5, 1.1, 0.9
    V0 = build_V_b(pe_t, po_t, pp_t, ps_t, pt_t, 0.0)
    V0_dp = build_V_b(pe_t, po_t, pp_t + 1.0, ps_t, pt_t, 0.0) - V0
    t0 = np.eye(2); tx = np.array([[0, 1], [1, 0]]); ty = np.array([[0, -1j], [1j, 0]]); tz = np.array([[1, 0], [0, -1]])
    s0 = np.eye(2); sz = np.array([[1, 0], [0, -1]])
    max_diag_dpp = max(np.max(np.abs(np.einsum('abcd,db->ac', V0_dp, M)))
                       for M in (np.kron(t0, s0), np.kron(t0, sz), np.kron(tz, s0), np.kron(tz, sz)))
    assert max_diag_dpp < 1e-15
    offdiag_checks = [
        ("taux*s0", np.kron(tx, s0), +pp_t + 0.5 * ps_t - 1.5 * pt_t),
        ("tauy*s0", np.kron(ty, s0), -pp_t + 0.5 * ps_t - 1.5 * pt_t),
        ("taux*sz", np.kron(tx, sz), -pp_t - 0.5 * ps_t - 0.5 * pt_t),
        ("tauy*sz", np.kron(ty, sz), +pp_t - 0.5 * ps_t - 0.5 * pt_t),
    ]
    max_off_err = 0.0
    for _, M, exp_c in offdiag_checks:
        h = np.einsum('abcd,db->ac', V0, M)
        max_off_err = max(max_off_err, float(np.max(np.abs(h - exp_c * M))))
    assert max_off_err < 1e-15
    D_chk = 0.62
    U_st = np.diag([np.exp(1j * D_chk), np.exp(1j * D_chk), 1.0, 1.0])
    err_dip_basis = float(np.max(np.abs(U_st @ X4 @ U_st.conj().T - (np.cos(D_chk) * np.kron(tx, s0) - np.sin(D_chk) * np.kron(ty, s0)))))
    assert err_dip_basis < 1e-15

    # Exact 16-state 4-mode Fock-space commutators ||[H_phi, Q_M]||_F:
    c_fock = []
    for k_mode in range(4):
        op = np.zeros((16, 16), dtype=np.complex128)
        for st in range(16):
            if (st >> k_mode) & 1:
                par = bin(st & ((1 << k_mode) - 1)).count("1")
                op[st ^ (1 << k_mode), st] = (-1.0)**par
        c_fock.append(op)
    cd_fock = [op.conj().T for op in c_fock]

    def fock_Hphi(V_ten):
        Hf = np.zeros((16, 16), dtype=np.complex128)
        for a in range(4):
            for b in range(4):
                for cc in range(4):
                    for d in range(4):
                        if abs(V_ten[a, b, cc, d]) > 1e-15:
                            Hf += 0.25 * V_ten[a, b, cc, d] * (cd_fock[a] @ cd_fock[b] @ c_fock[d] @ c_fock[cc])
        return Hf

    def fock_bil(M):
        op = np.zeros((16, 16), dtype=np.complex128)
        for a in range(4):
            for b in range(4):
                if abs(M[a, b]) > 1e-15:
                    op += M[a, b] * (cd_fock[a] @ c_fock[b])
        return op

    Hf_gen = fock_Hphi(V0)
    Hf_nop = fock_Hphi(build_V_b(pe_t, po_t, 0.0, ps_t, pt_t, 0.0))
    comm_gen = {}
    comm_nop = {}
    for tnm, tm in (("t0", t0), ("tz", tz), ("tx", tx), ("ty", ty)):
        for snm, sm in (("s0", s0), ("sz", sz)):
            Qm = fock_bil(np.kron(tm, sm))
            comm_gen[f"{tnm}*{snm}"] = float(np.linalg.norm(Hf_gen @ Qm - Qm @ Hf_gen))
            comm_nop[f"{tnm}*{snm}"] = float(np.linalg.norm(Hf_nop @ Qm - Qm @ Hf_nop))
    assert comm_gen["t0*s0"] < 1e-14 and comm_gen["t0*sz"] < 1e-14
    assert comm_nop["tz*s0"] < 1e-14 and comm_gen["tz*s0"] > 2.0
    assert comm_gen["tz*sz"] > 0.5 and comm_gen["tx*s0"] > 1.5 and comm_gen["tx*sz"] > 1.5
    print(f"  [3C] Standing-wave HF & Fock commutators: max|dh_diag/dphi_p|={max_diag_dpp:.1e}; off-diag err={max_off_err:.1e}; dipole err={err_dip_basis:.1e}")
    print(f"       ||[H_phi, Q_M]||_F (generic phi_p=0.5): t0*s0={comm_gen['t0*s0']:.1e}, t0*sz={comm_gen['t0*sz']:.1e}, "
          f"tz*s0={comm_gen['tz*s0']:.3f} (0 at phi_p=0), tz*sz={comm_gen['tz*sz']:.3f}, "
          f"tx*s0={comm_gen['tx*s0']:.3f}, tx*sz={comm_gen['tx*sz']:.3f}, ty*s0={comm_gen['ty*s0']:.3f}, ty*sz={comm_gen['ty*sz']:.3f}")

    # [3D] Static tau_x (Left-Right Barrier Tilt) Response & Source-Vertex Renormalization
    # (i) Causal 1-loop H_FL UV-cutoff & band-edge-shape dependence:
    u_c, wt_c = leggauss(160)
    th_c = 0.25 * np.pi * (u_c + 1.0)
    max_causal_err = 0.0
    for D_uv in (1.0, 2.5, 5.0):
        w_n = -D_uv * np.tan(th_c)
        dw_n = D_uv / (np.cos(th_c)**2) * 0.25 * np.pi * wt_c
        gR_n = np.pi * D_uv / (w_n + 1j * D_uv)
        rho_n = D_uv**2 / (w_n**2 + D_uv**2)
        g_lt_n = 2j * np.pi * rho_n
        d_occ = np.sum(dw_n / (2.0 * np.pi) * (-1j) * (gR_n * g_lt_n + g_lt_n * np.conj(gR_n)) / np.pi).real
        max_causal_err = max(max_causal_err, abs(d_occ + D_uv))
    # Exact 1D tight-binding band (half-bandwidth D_TB = 2*tau = 2) comparison:
    Lam_tb = 2.0 * np.tan(th_c); dLam_tb = 2.0 / (np.cos(th_c)**2) * 0.25 * np.pi * wt_c
    def n0_wire(V0_w):
        return 0.5 + (1.0 / np.pi) * np.sum(dLam_tb * (1.0 / (1j * np.sqrt(Lam_tb**2 + 4.0) - V0_w)).real)
    dn_tb = (n0_wire(1e-5) - n0_wire(-1e-5)) / 2e-5
    tb_coeff = 4.0 * np.pi * dn_tb  # U*dn0/dV0 in units of phi (analytic: -pi = -(pi/2)*D_TB)
    assert max_causal_err < 1e-13 and abs(dn_tb + 0.25) < 1e-11 and abs(tb_coeff + np.pi) < 1e-10

    # (ii) Microscopic 5-site chain (1st-order HF + mixed O(lam*B), O(lam*mu)) across 3 physical local tilts:
    tilts_5 = [
        ("linear", np.diag([-2.0, -1.0, 0.0, 1.0, 2.0])),
        ("outer",  np.diag([-1.0,  0.0, 0.0, 0.0, 1.0])),
        ("inner",  np.diag([ 0.0, -1.0, 0.0, 1.0, 0.0])),
    ]
    M_fs5 = np.outer(pe, po) + np.outer(po, pe)
    c_tx0_w0 = (np.pi * np.sum(U_val * pe**2 * po**2)) * 2.0  # onsite: +phi_p + 0.5*(2*phi_p) - 0 = 2*phi_p
    c_tx0_w15 = (np.pi * ((pe * po) @ V_int @ (pe * po))) + 0.5 * phi_s - 1.5 * phi_t
    print(f"\n  [3D] Static tau_x (left-right barrier tilt) source-vertex renormalization:")
    print(f"       Causal H_FL 1-loop (D=1,2.5,5): d(gamma_P)/gamma_P = -D*(phi_p + phi_s/2 - 3*phi_t/2) [max err={max_causal_err:.1e}]")
    print(f"       Band-shape contrast (1D TB wire, D_TB=2*tau): prefactor = {tb_coeff:+.6f} = -(pi/2)*D_TB (analytic {-np.pi:+.6f}, err={abs(tb_coeff+np.pi):.1e})")
    print(f"       5-site chain c_{{tau_x,0}}: onsite(W=0) = {c_tx0_w0:+.5f}, finite-range(W=0.15) = {c_tx0_w15:+.5f}")

    V_onsite = U_val * np.eye(N)
    ratios_w0, ratios_w15, orth_fracs = [], [], []
    for nm, OP in tilts_5:
        lam = 1e-5
        drho0 = (get_rho(H0 + lam * OP, 0.0) - get_rho(H0 - lam * OP, 0.0)) / (2.0 * lam)
        proj_c = np.sum(drho0 * M_fs5) / np.sum(M_fs5 * M_fs5)
        orth_f = float(np.linalg.norm(drho0 - proj_c * M_fs5) / np.linalg.norm(drho0))
        orth_fracs.append(orth_f)
        gP0 = float(np.pi * (pe @ OP @ po))
        dSig_w0 = np.diag(V_onsite @ (2.0 * np.diag(drho0))) - V_onsite * drho0
        dSig_w15 = np.diag(V_int @ (2.0 * np.diag(drho0))) - V_int * drho0
        r_w0 = float(np.pi * (pe @ dSig_w0 @ po) / gP0)
        r_w15 = float(np.pi * (pe @ dSig_w15 @ po) / gP0)
        ratios_w0.append(r_w0); ratios_w15.append(r_w15)
        print(f"       5-site {nm:6s} tilt | orth_FS={100*orth_f:5.1f}% | dgP1/gP0(W=0)={r_w0:+.5f} (D_eff={-r_w0/c_tx0_w0:.2f}) | dgP1/gP0(W=0.15)={r_w15:+.5f} (D_eff={-r_w15/c_tx0_w15:.2f})")
    assert min(orth_fracs) > 0.65
    assert max(ratios_w0) < 0.0 and min(ratios_w15) > 0.0
    assert (max(ratios_w15) / min(ratios_w15)) > 2.0

    # Mixed O(lam*B) and O(lam*mu) self-consistent HF check across the 3 tilts (U=0.3, W=0.15):
    def S_eo_5(H_sp, w):
        GR = np.linalg.inv(w * np.eye(N) - H_sp - Sig_wb)
        SLR = np.eye(2, dtype=np.complex128) - 1j * Gamma * np.array([[GR[0, 0], GR[0, N - 1]], [GR[N - 1, 0], GR[N - 1, N - 1]]])
        U_eo = np.array([[1, 1], [1, -1]], dtype=np.complex128) / np.sqrt(2.0)
        return U_eo @ SLR @ U_eo.T

    def solve_hf_tilt(OP, lam, Bv, muv):
        Hu, Hd = H0 + lam * OP, H0 + lam * OP
        for _ in range(50):
            ru = get_rho(Hu, muv + 0.5 * Bv) - rho0; rd = get_rho(Hd, muv - 0.5 * Bv) - rho0
            Hun = H0 + lam * OP + np.diag(V_int @ np.diag(ru + rd)) - V_int * ru
            Hdn = H0 + lam * OP + np.diag(V_int @ np.diag(ru + rd)) - V_int * rd
            if max(np.max(np.abs(Hun - Hu)), np.max(np.abs(Hdn - Hd))) < 1e-14:
                Hu, Hd = Hun, Hdn; break
            Hu, Hd = Hun, Hdn
        return S_eo_5(Hu, muv + 0.5 * Bv)

    mixed_vals = []
    hL_m, hB_m = 1e-4, 1e-4
    for nm, OP in tilts_5:
        def get_gP_up(Bv, muv):
            Sp = solve_hf_tilt(OP, +hL_m, Bv, muv)
            Sm = solve_hf_tilt(OP, -hL_m, Bv, muv)
            S0b = solve_hf_tilt(OP, 0.0, Bv, muv)
            de_b, do_b = 0.5 * np.angle(S0b[0, 0]), 0.5 * np.angle(S0b[1, 1])
            return float(np.real(1j * np.exp(-1j * (de_b + do_b)) * (Sp[0, 1] - Sm[0, 1]) / (4.0 * hL_m)))
        g0_m = get_gP_up(0.0, 0.0)
        dgB = (get_gP_up(+hB_m, 0.0) - get_gP_up(-hB_m, 0.0)) / (2.0 * hB_m)
        dgmu = (get_gP_up(0.0, +hB_m) - get_gP_up(0.0, -hB_m)) / (2.0 * hB_m)
        mixed_vals.append((dgB - 0.5 * dgmu) / g0_m)
    assert abs(mixed_vals[0] - mixed_vals[2]) > 0.05
    print(f"       5-site mixed (dgP/dB - 0.5*dgP/dmu)/gP across tilts (linear,outer,inner): ({mixed_vals[0]:+.4f}, {mixed_vals[1]:+.4f}, {mixed_vals[2]:+.4f}) [profile-dependent]")

    # (iii) Coupled-ladder sfRG2 source-vertex renormalization Z_P on N=11 smooth QPC:
    N11 = 11
    j11 = np.arange(N11) - (N11 - 1) / 2.0
    V11 = 1.9 * np.exp(-0.08 * j11**2)
    U11 = 0.7 * np.exp(-(j11 / 4.0)**6)

    def eval_sfrg11(V_pot):
        Su, _, P_r, X_r, _, _ = solve_sfrg2(V_pot, U11, B=0.0, B_in_leads=True)
        H11 = np.diag(V_pot.astype(float))
        for i in range(N11 - 1): H11[i, i + 1] = -1.0; H11[i + 1, i] = -1.0
        sl = lead_sig_mats(1e-12, mu=0.0, tau=1.0); gm = -2.0 * sl.imag
        M = (-(H11 + Su)).astype(np.complex128); M[0, 0] -= sl; M[N11 - 1, N11 - 1] -= sl
        GR = np.linalg.inv(M)
        SLR = np.eye(2, dtype=np.complex128) - 1j * gm * np.array([[GR[0, 0], GR[0, N11 - 1]], [GR[N11 - 1, 0], GR[N11 - 1, N11 - 1]]])
        U_eo = np.array([[1, 1], [1, -1]], dtype=np.complex128) / np.sqrt(2.0)
        return U_eo @ SLR @ U_eo.T, Su, P_r, X_r, (-1.0 / np.pi) * GR.imag

    S11_0, Su11_0, P11, X11, A11 = eval_sfrg11(V11)
    de11, do11 = 0.5 * np.angle(S11_0[0, 0]), 0.5 * np.angle(S11_0[1, 1])
    T11 = float(np.sin(de11 - do11)**2)
    P11_op = np.eye(N11)[::-1]; Pe11 = 0.5 * (np.eye(N11) + P11_op); Po11 = 0.5 * (np.eye(N11) - P11_op)
    ev_e, vc_e = np.linalg.eigh(Pe11 @ A11 @ Pe11); ev_o, vc_o = np.linalg.eigh(Po11 @ A11 @ Po11)
    pe11 = np.sqrt(ev_e[-1]) * vc_e[:, -1]; po11 = np.sqrt(ev_o[-1]) * vc_o[:, -1]
    pe2_11, po2_11, peo_11 = pe11**2, po11**2, pe11 * po11
    p11 = float(np.pi * (np.sum(U11 * pe2_11 * po2_11) + pe2_11 @ P11 @ po2_11 + peo_11 @ X11 @ peo_11))
    Vd11 = float(np.pi * (np.sum(U11 * pe2_11 * po2_11) + peo_11 @ P11 @ peo_11 + peo_11 @ X11 @ peo_11))
    Vx11 = float(np.pi * (np.sum(U11 * pe2_11 * po2_11) + peo_11 @ P11 @ peo_11 + pe2_11 @ X11 @ po2_11))
    c_tx0_11 = p11 + 0.5 * (Vd11 + Vx11) - 1.5 * (Vd11 - Vx11)
    Z_sfrg_list, Deff_sfrg_list = [], []
    for nm, f_arr in (("linear", j11 / 5.0), ("tanh", np.tanh(j11 / 2.0)), ("dipole", j11 * np.exp(-(j11 / 2.5)**2))):
        Sp, Sup, _, _, _ = eval_sfrg11(V11 + 1e-4 * f_arr)
        Sm, Sum, _, _, _ = eval_sfrg11(V11 - 1e-4 * f_arr)
        dSu = (Sup - Sum) / 2e-4
        gP_b = float(np.pi * np.sum(f_arr * pe11 * po11))
        gP_e = float(np.pi * (pe11 @ (np.diag(f_arr) + dSu) @ po11))
        gP_S = float(np.real(1j * np.exp(-1j * (de11 + do11)) * (Sp[0, 1] - Sm[0, 1]) / 4e-4))
        assert abs(abs(gP_e) - abs(gP_S)) < 1e-5
        Z_P = gP_e / gP_b
        D_eff = (1.0 / Z_P - 1.0) / c_tx0_11
        Z_sfrg_list.append(Z_P); Deff_sfrg_list.append(D_eff)
        print(f"       sfRG2 N=11 QPC (T0={T11:.4f}, c_tx0={c_tx0_11:+.4f}) {nm:6s}: |gP_eff|={abs(gP_e):.6f} (S-mat={abs(gP_S):.6f}), Z_P={Z_P:.4f}, D_eff={D_eff:.3f}")
    assert max(Deff_sfrg_list) / min(Deff_sfrg_list) > 1.7
    print("  [PASS] SUITE 3 COMPLETE\n")


# =============================================================================
# SUITE 4: EXACT CONTINUUM PARABOLIC-BARRIER (WEBER) & FINITE-RANGE SCREENING
# =============================================================================
def exact_weber_amp_phase(eps):
    nu = -0.5 + 1j * eps
    D0 = (2.0**(0.5 * nu)) * np.sqrt(np.pi) / cgamma(0.5 * (1.0 - nu))
    Dp0 = np.exp(-0.25j * np.pi) * np.sqrt(2.0) * (-(2.0**(0.5 * (nu + 1.0))) * np.sqrt(np.pi) / cgamma(-0.5 * nu))
    denom = np.imag(np.conj(Dp0) * D0)
    alpha_e = np.conj(Dp0) / denom; alpha_o = -np.conj(D0) / denom
    pref = (2.0**(-0.25)) * np.exp(0.25 * np.pi * eps)
    return np.abs(alpha_e) * pref, np.abs(alpha_o) * pref, np.angle(alpha_e) - 0.375 * np.pi, np.angle(alpha_o) - 0.375 * np.pi


def solve_weber_wf(eps, xi_grid):
    Ae, Ao, de, do = exact_weber_amp_phase(eps)
    def rhs(xi, y):
        k2 = xi * xi + 2.0 * eps
        return [y[1], -k2 * y[0], y[3], -k2 * y[2]]
    sol = solve_ivp(rhs, (0.0, xi_grid[-1]), [1.0, 0.0, 0.0, 1.0], method='DOP853', t_eval=xi_grid, rtol=1e-13, atol=1e-14)
    assert sol.success
    assert np.max(np.abs(sol.y[0] * sol.y[3] - sol.y[1] * sol.y[2] - 1.0)) < 1e-10
    return sol.y[0] / (np.sqrt(np.pi) * Ae), sol.y[2] / (np.sqrt(np.pi) * Ao), de, do


def run_suite4():
    print("=" * 80)
    print("SUITE 4: CONTINUUM PARABOLIC-BARRIER (WEBER) — 1ST-ORDER SCREENED BENCHMARK")
    print("=" * 80)

    for eps in (-1.0, 0.0, 0.3, 1.5):
        _, _, de, do = exact_weber_amp_phase(eps)
        err_T = abs(np.sin(de - do)**2 - 1.0 / (1.0 + np.exp(-2.0 * np.pi * eps)))
        assert err_T < 1e-14
    xi_c = np.array([0.5, 2.0, 5.0])
    pe0, po0, _, _ = solve_weber_wf(0.0, xi_c)
    assert np.max(np.abs(pe0 - 0.5 * np.sqrt(xi_c) * jv(-0.25, 0.5 * xi_c**2))) < 1e-12
    assert np.max(np.abs(po0 - 0.5 * np.sqrt(xi_c) * jv(+0.25, 0.5 * xi_c**2))) < 1e-12
    print("  Weber T0(eps) = 1/(1+e^{-2pi eps}) verified to < 1e-14; Bessel eps=0 verified to < 1e-12")

    xs64, ws64 = leggauss(64)

    def bessel_int(p1, p2, T_max):
        edges = np.arange(0.0, T_max + 0.1, np.pi)
        sg = 0.5 * np.sqrt(np.pi) * (xs64 + 1.0); dsg = 0.5 * np.sqrt(np.pi) * ws64
        t0 = sg**2
        tot = np.sum(2.0 * sg**2 * dsg * (jv(-0.25, t0)**p1) * (jv(0.25, t0)**p2))
        for a, b in zip(edges[1:-1], edges[2:]):
            t = 0.5 * (b - a) * xs64 + 0.5 * (b + a); dt = 0.5 * (b - a) * ws64
            tot += np.sum(dt * np.sqrt(t) * (jv(-0.25, t)**p1) * (jv(0.25, t)**p2))
        avg = 0.375 if (p1 == 4 or p2 == 4) else 0.25
        tail = (4.0 / np.pi**2) * avg * (2.0 / np.sqrt(edges[-1]))
        return (np.pi / (4.0 * np.sqrt(2.0))) * (tot + tail)

    bvals = []
    for Tm in (200.0, 400.0, 800.0):
        vee = bessel_int(4, 0, Tm); voo = bessel_int(0, 4, Tm); vp = bessel_int(2, 2, Tm)
        bvals.append((vee, 3.0 * voo, 3.0 * vp))
        print(f"  eps=0 tail conv (T_max={Tm:5.1f}): ee={vee:.8f}, 3*oo={3*voo:.8f}, 3*p={3*vp:.8f} (|ee-3oo|={abs(vee-3*voo):.2e})")
    r_ex = 2.0**1.5
    vee_ext = (r_ex * bvals[2][0] - bvals[1][0]) / (r_ex - 1.0)
    v3oo_ext = (r_ex * bvals[2][1] - bvals[1][1]) / (r_ex - 1.0)
    v3p_ext = (r_ex * bvals[2][2] - bvals[1][2]) / (r_ex - 1.0)
    print(f"  eps=0 Richardson T_max^-3/2 extrap: ee={vee_ext:.8f}, 3*oo={v3oo_ext:.8f}, 3*p={v3p_ext:.8f}")
    assert abs(vee - 3.0 * voo) < 5e-6 and abs(voo - vp) < 1e-6 and abs(vee_ext - 0.9260211) < 5e-7

    xs40, ws40 = leggauss(40)

    def eval_uniform_contact(eps, xi_max=24.0):
        edges = np.linspace(0.0, xi_max, int(xi_max) + 1)
        xi = np.concatenate([0.5 * (b - a) * xs40 + 0.5 * (b + a) for a, b in zip(edges[:-1], edges[1:])])
        wt = np.concatenate([0.5 * (b - a) * ws40 for a, b in zip(edges[:-1], edges[1:])])
        pe, po, de, do = solve_weber_wf(eps, xi)
        ee = 2.0 * np.pi * np.sum(wt * pe**4) + 3.0 / (4.0 * np.pi * xi_max)
        oo = 2.0 * np.pi * np.sum(wt * po**4) + 3.0 / (4.0 * np.pi * xi_max)
        p = 2.0 * np.pi * np.sum(wt * pe**2 * po**2) + (0.5 + 0.25 * np.cos(2.0 * (de - do))) / (np.pi * xi_max)
        _, _, cT, cV = theorem1_I2b(ee, oo, p, 2.0 * p, 0.0, de - do)
        return cT, cV

    for eps in (0.15, 0.30, 0.60):
        cTp, cVp = eval_uniform_contact(+eps, 24.0)
        cTm, cVm = eval_uniform_contact(-eps, 24.0)
        assert abs(cTp - cTm) < 1e-5 and cTp > 0
        print(f"  Uniform contact symmetry eps=+-{eps:.2f}: cT(+eps)={cTp:+.7f}, cT(-eps)={cTm:+.7f} (diff={abs(cTp-cTm):.1e}) | cV(+eps)={cVp:+.7f}, cV(-eps)/cT(-eps)={cVm/cTm:+.3f}")
    _, cT_m1, cV_m1 = 0.0, *eval_uniform_contact(-1.00, 24.0)
    print(f"  Uniform contact deep tunnel eps=-1.00: cV/cT={cV_m1/cT_m1:+.3f} (range eps in [-1.0,-0.15]: 3.30-5.67)")

    xs28, ws28 = leggauss(28)

    def eval_fr(eps, sig, L_env=6.0, xi_max=14.0):
        edges = np.linspace(0.0, xi_max, int(xi_max) + 1)
        xi = np.concatenate([0.5 * (b - a) * xs28 + 0.5 * (b + a) for a, b in zip(edges[:-1], edges[1:])])
        wt = np.concatenate([0.5 * (b - a) * ws28 for a, b in zip(edges[:-1], edges[1:])])
        pe, po, de, do = solve_weber_wf(eps, xi)
        D = de - do; T0 = np.sin(D)**2
        if sig == 0.0:
            env = np.exp(-(xi / L_env)**2)
            ee = 2.0 * np.pi * np.sum(wt * env * pe**4)
            oo = 2.0 * np.pi * np.sum(wt * env * po**4)
            p = 2.0 * np.pi * np.sum(wt * env * pe**2 * po**2)
            s, t = 2.0 * p, 0.0
        else:
            eh = np.exp(-0.5 * (xi / L_env)**2)
            pref = 1.0 / (np.sqrt(2.0 * np.pi) * sig)
            Ks = pref * np.exp(-0.5 * ((xi[:, None] - xi[None, :]) / sig)**2)
            Ko = pref * np.exp(-0.5 * ((xi[:, None] + xi[None, :]) / sig)**2)
            fe = wt * eh * pe**2; fo = wt * eh * po**2; feo = wt * eh * pe * po
            ee = 2.0 * np.pi * (fe @ (Ks + Ko) @ fe)
            oo = 2.0 * np.pi * (fo @ (Ks + Ko) @ fo)
            Wd = 2.0 * np.pi * (fe @ (Ks + Ko) @ fo)
            p = 2.0 * np.pi * (feo @ (Ks - Ko) @ feo)
            s = Wd + p; t = Wd - p
        L1 = ee - oo; L2p = ee + oo - 2.0 * s + 2.0 * p; L2m = ee + oo - 2.0 * s - 2.0 * p
        _, _, cT, cV = theorem1_I2b(ee, oo, p, s, t, D)
        dS = theorem2_S2b(ee, oo, p, s, t, D)
        return T0, ee, oo, p, s, t, L1, L2p, L2m, cT, cV, dS

    r14 = eval_fr(0.25, 0.7, L_env=6.0, xi_max=14.0)
    r18 = eval_fr(0.25, 0.7, L_env=6.0, xi_max=18.0)
    conv_fr = max(abs(r14[9] - r18[9]), abs(r14[10] - r18[10]), abs(r14[11] - r18[11]))
    assert conv_fr < 1e-6
    print(f"  Finite-range xi_max=14->18 convergence (eps=0.25, sig=0.7): max diff = {conv_fr:.2e}")

    print(f"\n  {'sig/lx':>6s} {'eps':>5s} {'T0':>6s} | {'L1':>6s} {'L2+':>6s} {'L2-':>6s} | {'cT_2b':>8s} {'cV_2b':>8s} {'cV/cT':>7s} {'dS_2b':>8s} {'e*2/e':>7s}")
    weber_dS_sig15_eps0 = None
    for sig in (0.0, 0.3, 0.7, 1.5):
        for eps in (0.0, 0.15, 0.25, 0.70, 1.10):
            T0, ee, oo, p, s, t, L1, L2p, L2m, cT, cV, dS = eval_fr(eps, sig, L_env=6.0, xi_max=14.0)
            rVT = cV / cT if abs(cT) > 1e-9 else np.nan
            es = dS / (cV / 3.0) if abs(cV) > 1e-9 else np.nan
            print(f"  {sig:6.2f} {eps:+5.2f} {T0:6.4f} | {L1:+6.3f} {L2p:+6.3f} {L2m:+6.3f} | {cT:+8.4f} {cV:+8.4f} {rVT:+7.3f} {dS:+8.4f} {es:+7.3f}")
            # Model-specific 1st-order continuum Weber open-plateau checks (eps=1.10, T0=0.9990):
            if abs(eps - 1.10) < 1e-6:
                assert abs(es - 1.0) < 0.02, f"Expected e*_2b/e ~ 1.00 on Weber open plateau, got {es}"
                assert rVT <= 0.76, f"Expected cV_2b/cT_2b <= 0.76 on Weber open plateau, got {rVT}"
            if abs(eps) < 1e-6 and sig <= 0.7:
                assert dS > 0.0
            if abs(eps) < 1e-6 and sig >= 1.5:
                assert dS < 0.0
                weber_dS_sig15_eps0 = float(dS)
    # Tunneling-tail check for L_env=6*lx (short-range sig<=0.3 vs large-sig sign change of cT_2b):
    r_tun_03 = eval_fr(-0.30, 0.3, L_env=6.0, xi_max=14.0)
    r_tun_00 = eval_fr(-1.10, 0.0, L_env=6.0, xi_max=14.0)
    r_tun_15 = eval_fr(-0.30, 1.5, L_env=6.0, xi_max=14.0)
    assert r_tun_03[10] / r_tun_03[9] > 8.0 and r_tun_00[10] / r_tun_00[9] > 3.5 and r_tun_15[9] < 0.0
    print(f"  Finite-env tunneling tail (L_env=6): sig=0 eps=-1.10 -> cV/cT={r_tun_00[10]/r_tun_00[9]:.2f}, sig=0.3 eps=-0.30 -> {r_tun_03[10]/r_tun_03[9]:.2f}; sig=1.5 eps=-0.30 -> cT_2b={r_tun_15[9]:+.4f} (<0)")
    print("  [PASS] SUITE 4 COMPLETE\n")
    return weber_dS_sig15_eps0


# =============================================================================
# SUITE 5: MODEL-SPECIFIC STATIC fRG2 (Z=1) BENCHMARK — QPC vs KQD
# =============================================================================
def lead_sig_mats(Lam, mu=0.0, tau=1.0):
    z = mu + 1j * Lam
    r = np.sqrt(z * z - 4.0 * tau * tau)
    if r.imag < 0.0:
        r = -r
    return 0.5 * (z - r)


def solve_sfrg2(V_pot, U_arr, B=0.0, mu=0.0, tau=1.0, B_in_leads=True, rtol=1e-7, atol=1e-9):
    """Static Matsubara coupled-ladder fRG2 (Z=1, Bauer-Heyder-von Delft PRB 89, 045128, 2014)."""
    N = len(V_pot)
    H_base = np.diag(V_pot.astype(float))
    for i in range(N - 1): H_base[i, i + 1] = -tau; H_base[i + 1, i] = -tau
    H_up0 = H_base - 0.5 * B * np.eye(N)
    H_dn0 = H_base + 0.5 * B * np.eye(N)
    mu_u = mu + (0.5 * B if B_in_leads else 0.0)
    mu_d = mu - (0.5 * B if B_in_leads else 0.0)
    spin_sym = (abs(B) < 1e-15)
    U_diag = np.diag(U_arr); idx = np.arange(N)
    t0 = 1e-4
    n_mat = 4 if spin_sym else 6
    y0 = np.zeros((n_mat, N, N), dtype=float)
    y0[0] = 0.5 * U_diag
    if not spin_sym: y0[1] = 0.5 * U_diag

    def rhs(t, y_flat):
        Lam = (1.0 - t) / t; jac = -1.0 / (t * t)
        if spin_sym:
            Sig, P, X, D = y_flat.reshape(4, N, N)
            sl = lead_sig_mats(Lam, mu=mu, tau=tau)
            M = (mu + 1j * Lam) * np.eye(N) - H_base - Sig
            M[0, 0] -= sl; M[N - 1, N - 1] -= sl
            G = np.linalg.inv(M); ReG = G.real
            Pi_p = (1.0 / np.pi) * (G * np.conj(G)).real
            Pi_x = (1.0 / np.pi) * (G * G.T).real
            dP_d = P[idx, idx]; dX_d = X[idx, idx]; dD_d = D[idx, idx]
            Pt = P.copy(); Pt[idx, idx] += dX_d + U_arr
            Xt = X.copy(); Xt[idx, idx] += dP_d + U_arr
            Dt = D.copy(); Dt[idx, idx] -= dD_d
            Iv = dP_d + dX_d + U_arr
            out = np.empty((4, N, N), dtype=float)
            out[0] = jac * (-(1.0 / np.pi) * ((U_diag + P + X - D) * ReG + np.diag(D @ ReG[idx, idx])))
            out[1] = jac * (Pt @ Pi_p @ Pt)
            out[2] = jac * (Xt @ Pi_x @ Xt)
            out[3] = jac * (-(Dt @ Pi_x @ Dt) - (Iv[:, None] * Pi_x * Iv[None, :]))
            return out.ravel()
        else:
            Su, Sd, P, X, Du, Dd = y_flat.reshape(6, N, N)
            slu = lead_sig_mats(Lam, mu=mu_u, tau=tau); sld = lead_sig_mats(Lam, mu=mu_d, tau=tau)
            Mu = (mu + 1j * Lam) * np.eye(N) - H_up0 - Su; Mu[0, 0] -= slu; Mu[N - 1, N - 1] -= slu
            Md = (mu + 1j * Lam) * np.eye(N) - H_dn0 - Sd; Md[0, 0] -= sld; Md[N - 1, N - 1] -= sld
            Gu = np.linalg.inv(Mu); Gd = np.linalg.inv(Md)
            ReGu = Gu.real; ReGd = Gd.real
            Pi_p = (1.0 / np.pi) * (Gu * np.conj(Gd)).real
            Pi_x = (1.0 / np.pi) * (Gu * Gd.T).real
            Pi_du = (1.0 / np.pi) * (Gu * Gu.T).real
            Pi_dd = (1.0 / np.pi) * (Gd * Gd.T).real
            dP_d = P[idx, idx]; dX_d = X[idx, idx]
            Pt = P.copy(); Pt[idx, idx] += dX_d + U_arr
            Xt = X.copy(); Xt[idx, idx] += dP_d + U_arr
            Dut = Du.copy(); Dut[idx, idx] -= Du[idx, idx]
            Ddt = Dd.copy(); Ddt[idx, idx] -= Dd[idx, idx]
            Iv = dP_d + dX_d + U_arr
            out = np.empty((6, N, N), dtype=float)
            out[0] = jac * (-(1.0 / np.pi) * ((U_diag + P + X) * ReGd - Du * ReGu + np.diag(Du @ ReGu[idx, idx])))
            out[1] = jac * (-(1.0 / np.pi) * ((U_diag + P + X) * ReGu - Dd * ReGd + np.diag(Dd @ ReGd[idx, idx])))
            out[2] = jac * (Pt @ Pi_p @ Pt)
            out[3] = jac * (Xt @ Pi_x @ Xt)
            out[4] = jac * (-(Dut @ Pi_du @ Dut) - (Iv[:, None] * Pi_dd * Iv[None, :]))
            out[5] = jac * (-(Ddt @ Pi_dd @ Ddt) - (Iv[:, None] * Pi_du * Iv[None, :]))
            return out.ravel()

    sol = solve_ivp(rhs, (t0, 1.0), y0.ravel(), method='RK45', rtol=rtol, atol=atol)
    assert sol.success, sol.message
    res = sol.y[:, -1].reshape(n_mat, N, N)
    return (res[0], res[0].copy(), res[1], res[2], res[3], res[3].copy()) if spin_sym else tuple(res)


def make_qpc_tb(N, Vc, Omega_x=0.35, w_U=12.0, U0=0.7):
    j = np.arange(N) - (N - 1) / 2.0
    V_top = 2.0 + Vc
    a_c = (Omega_x**2) / (4.0 * max(0.5, V_top))
    Vj = V_top * np.exp(-a_c * j**2) * np.exp(-(j / (w_U + 3.0))**6)
    Uj = U0 * np.exp(-(j / w_U)**6)
    return Vj, Uj


def make_kqd_tb(N, Vc, Vs=0.05, j_s=6.0, w_s=2.5, U0=0.35):
    Np = (N - 1) / 2.0; j = np.arange(N) - Np
    l_j = j / (Np + 0.5); env = np.exp(-l_j**6 / (1.0 - l_j**2))
    b_side = (2.0 + Vs) * (np.exp(-((j - j_s) / w_s)**2) + np.exp(-((j + j_s) / w_s)**2))
    well = np.exp(-(j / (0.85 * j_s))**4)
    b_c = 2.0 * (2.0 + Vs) * np.exp(-(j_s / w_s)**2)
    Vj = (b_side + (2.0 + Vc - b_c) * well) * env
    return Vj, U0 * env


def run_suite5():
    print("=" * 80)
    print("SUITE 5: MODEL-SPECIFIC STATIC fRG2 (Z=1) BENCHMARK — QPC vs KQD")
    print("=" * 80)

    def wrap_pi(x):
        return (x + 0.5 * np.pi) % np.pi - 0.5 * np.pi

    def analyze_sfrg2(Vj, Uj, hB=1e-3, hmu=1e-3, B_in_leads=True, need_B=True):
        N = len(Vj)
        H_base = np.diag(Vj.astype(float))
        for i in range(N - 1): H_base[i, i + 1] = -1.0; H_base[i + 1, i] = -1.0

        def phases_H(H_eff, mu_val):
            sl = lead_sig_mats(1e-12, mu=mu_val, tau=1.0)
            gm = -2.0 * sl.imag
            M = (mu_val * np.eye(N) - H_eff).astype(np.complex128)
            M[0, 0] -= sl; M[N - 1, N - 1] -= sl
            GR = np.linalg.inv(M)
            se = 1.0 - 1j * gm * (GR[0, 0] + GR[0, N - 1])
            so = 1.0 - 1j * gm * (GR[0, 0] - GR[0, N - 1])
            return 0.5 * np.angle(se), 0.5 * np.angle(so), abs(0.5 * (se - so))**2, (-1.0 / np.pi) * GR.imag

        Su0, _, P0, X0, Du0, _ = solve_sfrg2(Vj, Uj, B=0.0, B_in_leads=B_in_leads)
        de0, do0, T0, A0 = phases_H(H_base + Su0, 0.0)
        D0 = (de0 - do0) % np.pi

        if need_B:
            Sup, Sdp, _, _, _, _ = solve_sfrg2(Vj, Uj, B=hB, B_in_leads=B_in_leads)
            if B_in_leads:
                dep, dop, Tp, _ = phases_H(H_base + Sup, +0.5 * hB)
                dem, dom, Tm, _ = phases_H(H_base + Sdp, -0.5 * hB)
            else:
                dep, dop, Tp, _ = phases_H(H_base - 0.5 * hB * np.eye(N) + Sup, 0.0)
                dem, dom, Tm, _ = phases_H(H_base + 0.5 * hB * np.eye(N) + Sdp, 0.0)
            ddep, ddop = wrap_pi(dep - de0), wrap_pi(dop - do0)
            ddem, ddom = wrap_pi(dem - de0), wrap_pi(dom - do0)
            chi_se = (ddep - ddem) / (2.0 * hB * np.pi)
            chi_so = (ddop - ddom) / (2.0 * hB * np.pi)
            D1 = np.pi * (chi_se - chi_so)
            D2 = ((ddep - ddop) + (ddem - ddom)) / (hB**2)
            cB_num = -(0.5 * (Tp + Tm) - T0) / (hB**2)
            cB_th3 = -np.cos(2.0 * D0) * D1**2 - 0.5 * np.sin(2.0 * D0) * D2
        else:
            chi_se = chi_so = D1 = D2 = cB_num = cB_th3 = 0.0

        de_ep, do_ep, _, _ = phases_H(H_base + Su0, +hmu)
        de_em, do_em, _, _ = phases_H(H_base + Su0, -hmu)
        a1m = (wrap_pi(de_ep - de0) - wrap_pi(do_ep - do0) - (wrap_pi(de_em - de0) - wrap_pi(do_em - do0))) / (2.0 * hmu)
        a2m = 0.5 * (wrap_pi(de_ep - de0) - wrap_pi(do_ep - do0) + (wrap_pi(de_em - de0) - wrap_pi(do_em - do0))) / (hmu**2)

        P_op = np.eye(N)[::-1]; Pe = 0.5 * (np.eye(N) + P_op); Po = 0.5 * (np.eye(N) - P_op)
        eve, vce = np.linalg.eigh(Pe @ A0 @ Pe); evo, vco = np.linalg.eigh(Po @ A0 @ Po)
        pe = np.sqrt(max(0.0, eve[-1])) * vce[:, -1]; po = np.sqrt(max(0.0, evo[-1])) * vco[:, -1]
        pe2, po2, peo = pe**2, po**2, pe * po
        ee = np.pi * (np.sum(Uj * pe**4) + pe2 @ P0 @ pe2 + pe2 @ X0 @ pe2)
        oo = np.pi * (np.sum(Uj * po**4) + po2 @ P0 @ po2 + po2 @ X0 @ po2)
        p = np.pi * (np.sum(Uj * pe2 * po2) + pe2 @ P0 @ po2 + peo @ X0 @ peo)
        Vd = np.pi * (np.sum(Uj * pe2 * po2) + peo @ P0 @ peo + peo @ X0 @ peo)
        Vx = np.pi * (np.sum(Uj * pe2 * po2) + peo @ P0 @ peo + pe2 @ X0 @ po2)
        s = Vd + Vx; t = Vd - Vx
        L1 = ee - oo; L2p = ee + oo - 2.0 * s + 2.0 * p; L2m = ee + oo - 2.0 * s - 2.0 * p
        _, _, cT_2b, cV_2b = theorem1_I2b(ee, oo, p, s, t, D0)
        dS_2b = theorem2_S2b(ee, oo, p, s, t, D0)
        R0 = 1.0 - T0
        cT_el = (1.0 / 3.0) * ((T0 - R0) * a1m**2 - np.sin(2.0 * D0) * a2m)
        cV_el = 0.25 * ((T0 - R0) * a1m**2 - np.sin(2.0 * D0) * a2m)
        dS_el = (1.0 / 12.0) * np.cos(4.0 * D0) * a1m**2 + (1.0 / 24.0) * np.sin(4.0 * D0) * a2m
        return dict(T0=T0, chi_se=chi_se, chi_so=chi_so, chi_diff=chi_se - chi_so, chi_sum=chi_se + chi_so,
                    cB_num=cB_num, cB_th3=cB_th3, cB_chi=(2 * T0 - 1) * D1**2,
                    cB_curv=-0.5 * np.sin(2 * D0) * D2,
                    cB_curv_el=-0.25 * np.sin(2 * D0) * a2m,
                    cB_curv_3b=-0.5 * np.sin(2 * D0) * (D2 - 0.5 * a2m),
                    L1=L1, L2p=L2p, L2m=L2m, p=p, cT_2b=cT_2b, cV_2b=cV_2b, dS_2b=dS_2b,
                    cT_tot=cT_2b + cT_el, cV_tot=cV_2b + cV_el, dS_tot=dS_2b + dS_el)

    Su1, Sd1, P1, X1, Du1, Dd1 = solve_sfrg2(np.array([-0.25]), np.array([0.5]), B=0.0, B_in_leads=False)
    assert abs(Su1[0, 0] - 0.25) < 1e-8 and abs(Du1[0, 0] + X1[0, 0]) < 1e-8 and abs(P1[0, 0] + X1[0, 0]) < 1e-8
    print(f"  [5.0] 1-site PH-symmetric Anderson sfRG2 check (U=0.5): Sig0={Su1[0,0]:.6f}, |D+X|={abs(Du1[0,0]+X1[0,0]):.1e}, |P+X|={abs(P1[0,0]+X1[0,0]):.1e}")

    for eps_f in (-0.3, 0.15, 0.5):
        T_f = 1.0 / (1.0 + np.exp(-2.0 * np.pi * eps_f)); R_f = 1.0 - T_f
        D1_f = 0.5 * np.pi * np.sqrt(T_f * R_f)
        D2_f = 0.25 * np.pi**2 * (1.0 - 2.0 * T_f) * np.sqrt(T_f * R_f)
        assert abs((2.0 * T_f - 1.0) * D1_f**2 - (-np.sqrt(T_f * R_f) * D2_f)) < 1e-15
    print("  [5A] Smooth Parabolic QPC (N=41, Omega_x=0.35, w_U=12, U0=0.7, uniform B; U=0 curv=50.0% exact):")
    print(f"  {'Vc':>5s} {'T0':>6s} | {'chi_e':>6s} {'chi_o':>6s} {'diff':>6s} | {'cB_num':>8s} {'cB_th3':>8s} {'el%':>5s} {'3b%':>5s} {'tot%':>5s} | {'L1':>6s} {'L2+':>6s} {'L2-':>6s} | {'cV2/cT2':>7s} {'cVt/cTt':>7s} {'e*t/e':>7s}")
    sfrg_qpc_info = {}
    for Vc in (-0.45, -0.30, -0.15, -0.05, +0.05, +0.15):
        Vj, Uj = make_qpc_tb(41, Vc)
        r = analyze_sfrg2(Vj, Uj, hB=1e-3, B_in_leads=True)
        rel_cB = abs(r['cB_num'] - r['cB_th3']) / max(1e-6, abs(r['cB_num']))
        assert rel_cB < 1e-4, f"Thm3 QPC fail at Vc={Vc}: {r['cB_num']} vs {r['cB_th3']}"
        rVT2 = r['cV_2b'] / r['cT_2b']; rVTt = r['cV_tot'] / r['cT_tot']
        est = r['dS_tot'] / (r['cV_tot'] / 3.0)
        frac_el = 100.0 * r['cB_curv_el'] / r['cB_th3'] if abs(r['cB_th3']) > 1e-4 else 0.0
        frac_3b = 100.0 * r['cB_curv_3b'] / r['cB_th3'] if abs(r['cB_th3']) > 1e-4 else 0.0
        frac_tot = 100.0 * r['cB_curv'] / r['cB_th3'] if abs(r['cB_th3']) > 1e-4 else 0.0
        print(f"  {Vc:+5.2f} {r['T0']:6.4f} | {r['chi_se']:+6.3f} {r['chi_so']:+6.3f} {r['chi_diff']:+6.3f} | {r['cB_num']:+8.4f} {r['cB_th3']:+8.4f} {frac_el:+5.1f} {frac_3b:+5.1f} {frac_tot:+5.1f} | {r['L1']:+6.3f} {r['L2p']:+6.3f} {r['L2m']:+6.3f} | {rVT2:+7.3f} {rVTt:+7.3f} {est:+7.3f}")
        sfrg_qpc_info[Vc] = r
    # Also evaluate exact T0=0.500 point (B=0 only) for Suite 7 DiCarlo comparison:
    Vc_05 = brentq(lambda v: analyze_sfrg2(*make_qpc_tb(41, v), need_B=False)['T0'] - 0.5, -0.05, +0.05, xtol=1e-4)
    sfrg_qpc_info['T0=0.5'] = (Vc_05, analyze_sfrg2(*make_qpc_tb(41, Vc_05), need_B=False))

    print("\n  [5B] Finite-size convergence (N = 41 -> 51 -> 61, Vc = -0.15, uniform B vs CCR-only sum):")
    conv_rows = []
    for N in (41, 51, 61):
        Vj, Uj = make_qpc_tb(N, -0.15)
        r_unif = analyze_sfrg2(Vj, Uj, hB=1e-3, B_in_leads=True)
        r_ccr = analyze_sfrg2(Vj, Uj, hB=1e-3, B_in_leads=False)
        conv_rows.append(r_unif)
        print(f"    N={N:2d} | T0={r_unif['T0']:.6f} | chi_s^CCR(SUM)={r_ccr['chi_sum']:.4f} | chi_-(DIFF)={r_unif['chi_diff']:.6f} | cB={r_unif['cB_num']:.6f} | L1={r_unif['L1']:.6f} | cVt/cTt={r_unif['cV_tot']/r_unif['cT_tot']:.5f}")
    assert abs(conv_rows[0]['L1'] - conv_rows[2]['L1']) < 1e-4
    assert abs(conv_rows[0]['chi_diff'] - conv_rows[2]['chi_diff']) < 1e-3
    assert abs(conv_rows[0]['cB_num'] - conv_rows[2]['cB_num']) < 1e-2

    print("\n  [5C] Calibrated Kondo Quantum Dot (KQD, N=41, Vs=0.05, U0=0.35, hB=1e-4):")
    print(f"  {'Vc':>5s} {'T0':>6s} | {'chi_e':>6s} {'chi_o':>6s} {'diff':>6s} | {'cB_num':>9s} {'cB_th3':>9s} {'curv%':>6s} {'rel':>7s} | {'L1':>7s} {'L2+':>7s} {'L2-':>7s} | {'cV2/cT2':>7s} {'cVt/cTt':>7s} {'e*t/e':>7s}")
    for Vc in (-1.14, -1.11, -1.10, -1.08):
        Vj, Uj = make_kqd_tb(41, Vc)
        r = analyze_sfrg2(Vj, Uj, hB=1e-4, hmu=1e-4, B_in_leads=True)
        rel_cB = abs(r['cB_num'] - r['cB_th3']) / abs(r['cB_num'])
        assert rel_cB < 1e-4
        rVT2 = r['cV_2b'] / r['cT_2b']; rVTt = r['cV_tot'] / r['cT_tot']
        est = r['dS_tot'] / (r['cV_tot'] / 3.0)
        fcurv = 100.0 * r['cB_curv'] / r['cB_th3']
        print(f"  {Vc:+5.2f} {r['T0']:6.4f} | {r['chi_se']:+6.2f} {r['chi_so']:+6.2f} {r['chi_diff']:+6.2f} | {r['cB_num']:+9.2f} {r['cB_th3']:+9.2f} {fcurv:+6.1f} {rel_cB:7.1e} | {r['L1']:+7.2f} {r['L2p']:+7.2f} {r['L2m']:+7.2f} | {rVT2:+7.4f} {rVTt:+7.4f} {est:+7.4f}")
        if abs(Vc + 1.08) < 1e-6:
            assert abs(r['L2m'] / r['L1'] - 1.0) < 0.02
            assert abs(rVT2 - 1.875) < 0.02
            assert est > 1.50
            inv_pi_chi_Bstar = np.sqrt(r['cB_num'] / r['T0']) / (np.pi * r['chi_diff'])
            assert abs(inv_pi_chi_Bstar - 1.0) < 0.02
    print("  [PASS] SUITE 5 COMPLETE\n")
    return sfrg_qpc_info


# =============================================================================
# SUITE 6: PERTURBATIVE O(U)+O(U^2) 3-BODY (gamma_T, gamma_V) + SENSITIVITY
# =============================================================================
def run_suite6():
    print("=" * 80)
    print("SUITE 6: PERTURBATIVE O(U)+O(U^2) 3-BODY (gamma_T, gamma_V) & SENSITIVITY")
    print("=" * 80)

    def lead_sig_ret(w, tau=1.0):
        z = w + 1e-13j
        r = np.sqrt(z * z - 4.0 * tau * tau)
        s = 0.5 * (z - r)
        return np.where(s.imag > 0.0, 0.5 * (z + r), s)

    def build_chain(V_pot, tau=1.0):
        N = len(V_pot)
        H0 = np.diag(V_pot.astype(float))
        for i in range(N - 1):
            H0[i, i + 1] = -tau; H0[i + 1, i] = -tau
        return H0

    def get_GR(H, w, wb_gamma=None, tau=1.0):
        N = H.shape[0]
        M = (w * np.eye(N) - H).astype(np.complex128)
        sl = -0.5j * wb_gamma if wb_gamma is not None else lead_sig_ret(w, tau=tau)
        M[0, 0] -= sl; M[N - 1, N - 1] -= sl
        return np.linalg.inv(M), -2.0 * sl.imag

    def analytic_gamma_TV(H, U_arr, mu=0.0, wb_gamma=None, tau=1.0, n_gl=72):
        N = H.shape[0]
        GR0, gm0 = get_GR(H, mu, wb_gamma=wb_gamma, tau=tau)
        GA0 = GR0.conj().T; ReGR0 = GR0.real
        GamL = np.zeros((N, N), dtype=np.complex128); GamL[0, 0] = gm0
        GamR = np.zeros((N, N), dtype=np.complex128); GamR[N - 1, N - 1] = gm0
        AL0 = (1.0 / (2.0 * np.pi)) * (GR0 @ GamL @ GA0)
        AR0 = (1.0 / (2.0 * np.pi)) * (GR0 @ GamR @ GA0)
        A0 = (AL0 + AR0).real; Am0 = AL0 - AR0
        se = 1.0 - 1j * gm0 * (GR0[0, 0] + GR0[0, N - 1])
        so = 1.0 - 1j * gm0 * (GR0[0, 0] - GR0[0, N - 1])
        D0 = (0.5 * np.angle(se) - 0.5 * np.angle(so)) % np.pi
        T0 = float(np.sin(D0)**2); R0 = 1.0 - T0; sin2D = float(np.sin(2.0 * D0))
        P_op = np.eye(N)[::-1]; Pe = 0.5 * (np.eye(N) + P_op); Po = 0.5 * (np.eye(N) - P_op)
        eve, vce = np.linalg.eigh(Pe @ A0 @ Pe); evo, vco = np.linalg.eigh(Po @ A0 @ Po)
        pe = np.sqrt(max(0.0, eve[-1])) * vce[:, -1]; po = np.sqrt(max(0.0, evo[-1])) * vco[:, -1]

        def dDelta(dSig):
            return float(-np.pi * np.real(pe @ dSig @ pe - po @ dSig @ po))

        hw = 1e-4
        def A_at(w):
            G, _ = get_GR(H, w, wb_gamma=wb_gamma, tau=tau)
            return (-1.0 / np.pi) * G.imag
        Ap_prime = (-A_at(mu + 2*hw) + 8*A_at(mu + hw) - 8*A_at(mu - hw) + A_at(mu - 2*hw)) / (12.0 * hw)

        xs, ws = leggauss(n_gl)
        u = 0.25 * np.pi * (xs + 1.0); du = 0.25 * np.pi * ws
        Lam_g = np.tan(u); dLam_g = du / (np.cos(u)**2)
        Pi0 = np.zeros((N, N)); Kpp0 = np.zeros((N, N)); Kpp_p_int = np.zeros((N, N))
        for Lam, dLam in zip(Lam_g, dLam_g):
            M = ((mu + 1j * Lam) * np.eye(N) - H).astype(np.complex128)
            if wb_gamma is not None:
                sl = -0.5j * wb_gamma; dM_dLam = 1j * np.eye(N)
            else:
                sl = lead_sig_mats(Lam, mu=mu, tau=tau)
                z = mu + 1j * Lam; r = np.sqrt(z * z - 4.0 * tau * tau)
                if r.imag < 0.0: r = -r
                dsl_dLam = 0.5j * (1.0 - z / r)
                dM_dLam = 1j * np.eye(N); dM_dLam[0, 0] -= dsl_dLam; dM_dLam[N - 1, N - 1] -= dsl_dLam
            M[0, 0] -= sl; M[N - 1, N - 1] -= sl
            Gm = np.linalg.inv(M)
            Pi0 += dLam * (-(1.0 / np.pi) * (Gm * Gm).real)
            Kpp0 += dLam * (-(1.0 / np.pi) * (Gm * Gm.conj()).real)
            dGm_dLam = -Gm @ dM_dLam @ Gm
            Kpp_p_int += dLam * (-(1.0 / np.pi) * (dGm_dLam * Gm.conj()).imag)
        Kpp_prime = ReGR0 * A0 + Kpp_p_int

        dn0 = np.diag(Ap_prime); U_out = np.outer(U_arr, U_arr)
        gT_H1 = dDelta(np.diag(U_arr * dn0) / 6.0)
        gV_H1 = dDelta(np.diag(U_arr * dn0) / 8.0)
        scr = -(U_arr * (Pi0 @ (U_arr * dn0)))
        gT_H2 = dDelta(np.diag(scr) / 6.0)
        gV_H2 = dDelta(np.diag(scr) / 8.0)
        M_sun_lin = U_out * (2.0 * Pi0 * Ap_prime + Ap_prime * Kpp0 + A0 * Kpp_prime)
        gT_sun_lin = dDelta(M_sun_lin / 6.0)
        gV_sun_lin = dDelta(M_sun_lin / 8.0)

        W1 = np.diag(0.5 * U_arr * np.diag(Am0).real)
        dGR_off = ReGR0 @ W1 @ GR0
        dAL_off = (1.0 / (2.0 * np.pi)) * (dGR_off @ GamL @ GA0 + GR0 @ GamL @ dGR_off.conj().T)
        dAR_off = (1.0 / (2.0 * np.pi)) * (dGR_off @ GamR @ GA0 + GR0 @ GamR @ dGR_off.conj().T)
        W2_off = np.diag(0.5 * U_arr * (np.diag(dAL_off).real - np.diag(dAR_off).real))
        gV_1tad_off = dDelta(W2_off)
        gV_2tad_off = dDelta(W1 @ ReGR0 @ W1)
        H_quad_full = -0.25 * U_out * ((Am0 * Am0) + 2.0 * (Am0 * Am0.conj()).real) * ReGR0
        gV_sun_quad = dDelta(H_quad_full.real)
        dT_tr = float(2.0 * np.real(np.trace(GamL @ GR0 @ H_quad_full @ GR0 @ GamR @ GA0)))
        assert abs(dT_tr - sin2D * gV_sun_quad) < 1e-12

        return dict(T0=T0, R0=R0, D0=D0, sin2D=sin2D, pe=pe, po=po,
                    gT_H1=gT_H1, gV_H1=gV_H1, gT_H2=gT_H2, gV_H2=gV_H2,
                    gT_sun_lin=gT_sun_lin, gV_sun_lin=gV_sun_lin,
                    gV_1tad_off=gV_1tad_off, gV_2tad_off=gV_2tad_off, gV_sun_quad=gV_sun_quad,
                    gT_tot=gT_H1 + gT_H2 + gT_sun_lin,
                    gV_tot=gV_H1 + gV_H2 + gV_sun_lin + gV_1tad_off + gV_2tad_off + gV_sun_quad)

    # [6A] 1-site asymmetric Anderson dot vs Oguri & Hewson (2018) O(U+U^2) Ward identity:
    Delta_a = 1.0; U_a = 0.2
    xs_m, ws_m = leggauss(64)
    u_m = 0.25 * np.pi * (xs_m + 1.0); du_m = 0.25 * np.pi * ws_m
    w_m = np.tan(u_m); dw_m = du_m / (np.cos(u_m)**2)

    def Pi_lor(e, w):
        z1 = (1j * (w + Delta_a) - e) / (1j * Delta_a - e)
        z2 = (1j * (w + Delta_a) + e) / (1j * Delta_a + e)
        s_ln = (np.log(z1) + np.log(z2)).real
        return (-s_ln / w + s_ln / (w + 2.0 * Delta_a)) / (2.0 * np.pi)

    max_oh_err = 0.0
    for ed0 in (-0.7, -0.3, 0.0, 0.4, 0.9):
        g = analytic_gamma_TV(np.array([[ed0]]), np.array([U_a]), wb_gamma=Delta_a, n_gl=96)
        c0 = 0.5 - np.arctan(ed0 / Delta_a) / np.pi
        def Om_O2(eu, ed):
            nu = 0.5 - np.arctan(eu / Delta_a) / np.pi - c0
            nd = 0.5 - np.arctan(ed / Delta_a) / np.pi - c0
            ru = Delta_a / (np.pi * (eu**2 + Delta_a**2)); rd = Delta_a / (np.pi * (ed**2 + Delta_a**2))
            return (U_a * nu * nd - 0.5 * U_a**2 * (nu**2 * rd + nd**2 * ru)
                    - 0.5 * U_a**2 * (1.0 / np.pi) * np.sum(dw_m * Pi_lor(eu, w_m) * Pi_lor(ed, w_m)))
        h = 2e-3
        d3 = ((Om_O2(ed0+h, ed0+h) - 2*Om_O2(ed0+h, ed0) + Om_O2(ed0+h, ed0-h))
              - (Om_O2(ed0-h, ed0+h) - 2*Om_O2(ed0-h, ed0) + Om_O2(ed0-h, ed0-h))) / (2.0 * h**3)
        gT_oh = (np.pi / 6.0) * d3
        max_oh_err = max(max_oh_err, abs(g['gT_tot'] - gT_oh))
        if abs(g['gT_tot']) > 1e-12:
            assert abs(g['gV_tot'] / g['gT_tot'] - 0.75) < 1e-14
    assert max_oh_err < 1e-7
    print(f"  [6A] 1-site Anderson vs Oguri-Hewson (2018) O(U+U^2) Ward identity: max err={max_oh_err:.2e}, gV/gT=0.75000000 exact")

    # [6B] Multi-site (N=2, A_- != 0) brute-force FFT sunset cross-check:
    V2 = np.array([0.4, 0.4]); U2 = np.array([1.0, 1.0]); H2 = build_chain(V2); wb2 = 2.0
    g2 = analytic_gamma_TV(H2, U2, wb_gamma=wb2, n_gl=96)
    M_fft = 1 << 15; W_max = 40.0; dw = 2.0 * W_max / M_fft
    w_grid = -W_max + dw * np.arange(M_fft)
    Mm = (w_grid[:, None, None] * np.eye(2)[None, :, :] - H2[None, :, :]).astype(np.complex128)
    Mm[:, 0, 0] += 0.5j * wb2; Mm[:, 1, 1] += 0.5j * wb2
    GRw = np.linalg.inv(Mm)
    gLw = GRw[:, :, 0]; gRw = GRw[:, :, 1]
    ALw = (wb2 / (2.0 * np.pi)) * (gLw[:, :, None] * np.conj(gLw[:, None, :]))
    ARw = (wb2 / (2.0 * np.pi)) * (gRw[:, :, None] * np.conj(gRw[:, None, :]))
    U2_out = np.outer(U2, U2); dt = 2.0 * np.pi / (2.0 * W_max); half = M_fft // 2
    idx_neg = (-np.arange(M_fft)) % M_fft
    def eval_S2(T, V):
        fL = 1.0 / (np.exp(np.clip((w_grid - 0.5 * V) / T, -50, 50)) + 1.0)
        fR = 1.0 / (np.exp(np.clip((w_grid + 0.5 * V) / T, -50, 50)) + 1.0)
        Gl_t = np.fft.fft(np.fft.ifftshift((2j*np.pi)*(ALw*fL[:,None,None] + ARw*fR[:,None,None]), axes=0), axis=0) * (dw/(2*np.pi))
        Gg_t = np.fft.fft(np.fft.ifftshift((-2j*np.pi)*(ALw*(1-fL)[:,None,None] + ARw*(1-fR)[:,None,None]), axes=0), axis=0) * (dw/(2*np.pi))
        df = U2_out[None,:,:] * ((Gg_t[:half]**2)*np.transpose(Gl_t[idx_neg],(0,2,1))[:half]
                                 - (Gl_t[:half]**2)*np.transpose(Gg_t[idx_neg],(0,2,1))[:half])
        df[0] *= 0.5
        return np.sum(df, axis=0) * dt
    AT = np.linalg.inv(np.array([[1.0, (np.pi*t)**2, (np.pi*t)**4] for t in (0.015, 0.025, 0.035)]))
    dST_fft = AT[1,0]*eval_S2(0.015,0) + AT[1,1]*eval_S2(0.025,0) + AT[1,2]*eval_S2(0.035,0)
    AV = np.linalg.inv(np.array([[0.04**2, 0.04**4], [0.06**2, 0.06**4]]))
    def cV_T2(Tv):
        S0 = eval_S2(Tv, 0.0)
        return AV[0,0]*(eval_S2(Tv,0.04)-S0) + AV[0,1]*(eval_S2(Tv,0.06)-S0)
    dSV_fft = (0.025**2 * cV_T2(0.015) - 0.015**2 * cV_T2(0.025)) / (0.025**2 - 0.015**2)
    def proj2(M):
        Hm = 0.5 * (M + M.conj().T)
        return float(-np.pi * np.real(g2['pe'] @ Hm @ g2['pe'] - g2['po'] @ Hm @ g2['po']))
    eT_fft = abs(proj2(dST_fft) - g2['gT_sun_lin'])
    eV_fft = abs(proj2(dSV_fft) - (g2['gV_sun_lin'] + g2['gV_sun_quad']))
    assert eT_fft < 3e-5 and eV_fft < 2e-5
    print(f"  [6B] Multi-site N=2 (A_- != 0) brute-force FFT sunset check: err(gT_sun)={eT_fft:.2e}, err(gV_sun)={eV_fft:.2e} (gV_sQ={g2['gV_sun_quad']:+.5f})")

    # [6C] Conserving Hartree-redefined O(U)+O(U^2) SOPT scan on Smooth QPC vs KQD
    #      NOTE (Point 2 fix): fractional 3-body shifts are computed relative to the
    #      without-3-body baseline: relT% = 100 * cT_3b / cT_no3, relV% = 100 * cV_3b / cV_no3.
    xs_h, ws_h = leggauss(56)
    u_h = 0.25 * np.pi * (xs_h + 1.0); du_h = 0.25 * np.pi * ws_h
    Lam_h = np.tan(u_h); dLam_h = du_h / (np.cos(u_h)**2)
    sl_h = np.array([lead_sig_mats(L, mu=0.0, tau=1.0) for L in Lam_h])

    def solve_sc_hartree(Vj, Uj):
        N = len(Vj); H0 = build_chain(Vj); H = H0 + np.diag(0.5 * Uj)
        for _ in range(100):
            acc = np.zeros(N)
            for L, dL, sl in zip(Lam_h, dLam_h, sl_h):
                M = (1j * L * np.eye(N) - H).astype(np.complex128)
                M[0, 0] -= sl; M[N - 1, N - 1] -= sl
                acc += dL * np.diag(np.linalg.inv(M)).real
            Hn = H0 + np.diag(Uj * (0.5 + acc / np.pi))
            diff = np.max(np.abs(Hn - H))
            H = 0.6 * Hn + 0.4 * H
            if diff < 1e-12: break
        return H

    def full_sopt(Vj, Uj):
        N = len(Vj); H = solve_sc_hartree(Vj, Uj)
        g = analytic_gamma_TV(H, Uj, mu=0.0, n_gl=64)
        def wrap_pi(x): return (x + 0.5 * np.pi) % np.pi - 0.5 * np.pi
        def ph(w):
            G, gm = get_GR(H, w)
            se = 1.0 - 1j*gm*(G[0,0] + G[0,N-1]); so = 1.0 - 1j*gm*(G[0,0] - G[0,N-1])
            return 0.5 * np.angle(se), 0.5 * np.angle(so)
        hw = 1e-4; de0, do0 = ph(0.0); dep, dop = ph(+hw); dem, dom = ph(-hw)
        dDp = wrap_pi(dep - de0) - wrap_pi(dop - do0); dDm = wrap_pi(dem - de0) - wrap_pi(dom - do0)
        a1m = (dDp - dDm) / (2.0 * hw); a2m = 0.5 * (dDp + dDm) / (hw**2)
        pe, po = g['pe'], g['po']; D0 = g['D0']; T0 = g['T0']; R0 = g['R0']; s2 = g['sin2D']
        ee = np.pi * np.sum(Uj * pe**4); oo = np.pi * np.sum(Uj * po**4); p = np.pi * np.sum(Uj * pe**2 * po**2)
        _, _, cT_2b, cV_2b = theorem1_I2b(ee, oo, p, 2.0 * p, 0.0, D0)
        dS_2b = theorem2_S2b(ee, oo, p, 2.0 * p, 0.0, D0)
        cT_el = (1.0 / 3.0) * ((T0 - R0) * a1m**2 - s2 * a2m)
        cV_el = 0.25 * ((T0 - R0) * a1m**2 - s2 * a2m)
        dS_el = (1.0 / 12.0) * np.cos(4.0 * D0) * a1m**2 + (1.0 / 24.0) * np.sin(4.0 * D0) * a2m
        cT_3b = -s2 * g['gT_tot']; cV_3b = -3.0 * s2 * g['gV_tot']; dS_3b = 0.5 * np.sin(4.0 * D0) * g['gV_tot']
        cT_no3 = cT_el + cT_2b; cV_no3 = cV_el + cV_2b; dS_no3 = dS_el + dS_2b
        cT_all = cT_no3 + cT_3b; cV_all = cV_no3 + cV_3b; dS_all = dS_no3 + dS_3b
        return dict(T0=T0, gT=g['gT_tot'], gV=g['gV_tot'], gV_sQ=g['gV_sun_quad'],
                    gV_gT=g['gV_tot'] / g['gT_tot'],
                    cT_no3=cT_no3, cT_3b=cT_3b, cT_all=cT_all,
                    cV_no3=cV_no3, cV_3b=cV_3b, cV_all=cV_all,
                    dS_2b=dS_2b, dS_3b=dS_3b, dS_all=dS_all,
                    relT_pct=100.0 * cT_3b / cT_no3, relV_pct=100.0 * cV_3b / cV_no3,
                    rVT_no3=cV_no3 / cT_no3, rVT_all=cV_all / cT_all,
                    es_no3=dS_no3 / (cV_no3 / 3.0), es_all=dS_all / (cV_all / 3.0))

    print("\n  [6C-1] Smooth Parabolic QPC (N=41, Omega_x=0.35, w_U=12, U0=0.70; dT/no3% = 100*cT_3b/cT_no3, dV/no3% = 100*cV_3b/cV_no3):")
    print(f"  {'Vc':>6s} {'T0':>6s} | {'gT':>7s} {'gV':>7s} {'gV/gT':>7s} | {'cT_no3':>7s} {'cT_all':>7s} {'dT/no3%':>7s} | {'cV_no3':>7s} {'cV_all':>7s} {'dV/no3%':>7s} | {'rVT_no3':>7s} {'rVT_all':>7s} {'e*_all':>7s}")
    qpc_rVT_all_riser = []
    sopt_qpc_info = {}
    for Vc in (-0.38, -0.30, -0.22, -0.15, -0.10, -0.05, +0.02, +0.10):
        r = full_sopt(*make_qpc_tb(41, Vc, U0=0.70))
        sopt_qpc_info[Vc] = r
        print(f"  {Vc:+6.2f} {r['T0']:6.4f} | {r['gT']:+7.4f} {r['gV']:+7.4f} {r['gV_gT']:+7.2f} | {r['cT_no3']:+7.3f} {r['cT_all']:+7.3f} {r['relT_pct']:+6.1f}% | {r['cV_no3']:+7.3f} {r['cV_all']:+7.3f} {r['relV_pct']:+6.1f}% | {r['rVT_no3']:+7.3f} {r['rVT_all']:+7.3f} {r['es_all']:+7.3f}")
        if 0.60 <= r['T0'] <= 0.99:
            qpc_rVT_all_riser.append(r['rVT_all'])
            assert r['rVT_all'] < r['rVT_no3']
    # Verify exact corrected relative 3-body suppression values c_3b / c_no3:
    assert abs(sopt_qpc_info[-0.05]['relV_pct'] - (-54.22)) < 0.1
    assert abs(sopt_qpc_info[-0.10]['relV_pct'] - (-32.48)) < 0.1
    assert max(qpc_rVT_all_riser) < 0.70

    print("\n  [6C-2] Double-Barrier KQD (N=41, Vs=0.05, U0=0.35; dT/no3% = 100*cT_3b/cT_no3, dV/no3% = 100*cV_3b/cV_no3):")
    print(f"  {'Vc':>7s} {'T0':>6s} | {'gT':>8s} {'gV':>8s} {'gV/gT':>7s} | {'cT_no3':>8s} {'cT_all':>8s} {'dT/no3%':>7s} | {'cV_no3':>8s} {'cV_all':>8s} {'dV/no3%':>7s} | {'rVT_no3':>7s} {'rVT_all':>7s} {'e*_all':>7s}")
    kqd_rVT_all_riser = []
    for Vc in (-1.150, -1.105, -1.095, -1.085, -1.075, -1.050):
        r = full_sopt(*make_kqd_tb(41, Vc, U0=0.35))
        print(f"  {Vc:+7.3f} {r['T0']:6.4f} | {r['gT']:+8.3f} {r['gV']:+8.3f} {r['gV_gT']:+7.4f} | {r['cT_no3']:+8.2f} {r['cT_all']:+8.2f} {r['relT_pct']:+6.1f}% | {r['cV_no3']:+8.2f} {r['cV_all']:+8.2f} {r['relV_pct']:+6.1f}% | {r['rVT_no3']:+7.3f} {r['rVT_all']:+7.3f} {r['es_all']:+7.3f}")
        assert abs(r['gV_gT'] - 0.75) < 0.08, f"Expected KQD gV/gT ~ 0.75, got {r['gV_gT']}"
        if r['T0'] >= 0.80:
            kqd_rVT_all_riser.append(r['rVT_all'])
            assert r['rVT_all'] >= r['rVT_no3'] - 1e-6
    assert min(kqd_rVT_all_riser) > 1.35 and max(qpc_rVT_all_riser) < 0.70

    # [6D] Finite-size convergence N = 41 -> 51 -> 61 on QPC (Vc = -0.15, U0 = 0.70):
    print("\n  [6D] Finite-size convergence of 3-body (gamma_T, gamma_V) on QPC (Vc=-0.15, U0=0.70):")
    conv6 = []
    for N in (41, 51, 61):
        r = full_sopt(*make_qpc_tb(N, -0.15, U0=0.70))
        conv6.append(r)
        print(f"    N={N:2d} | T0={r['T0']:.6f} | gT={r['gT']:+.6f} | gV={r['gV']:+.6f} | gV/gT={r['gV_gT']:+.5f} | dV/no3={r['relV_pct']:+.2f}% | rVT_all={r['rVT_all']:.5f}")
    assert abs(conv6[0]['gT'] - conv6[2]['gT']) < 1e-4 and abs(conv6[0]['gV'] - conv6[2]['gV']) < 1e-4

    # [6E] Model/Parameter Sensitivity Scan (Point 3): vary (U0, Omega_x) at fixed T0 = 0.8750!
    print("\n  [6E] Parameter-sensitivity scan of QPC O(U^2) SOPT at fixed T0 = 0.8750 (N=41, w_U=12):")
    print(f"  {'U0':>4s} {'Ox':>4s} {'Vc':>8s} {'T0':>6s} | {'gV/gT':>7s} {'dT/no3%':>7s} {'dV/no3%':>7s} | {'rVT_no3':>7s} {'rVT_all':>7s} {'eV*/kT*':>7s}")
    def T0_sc_only(Vc, Ox, U0):
        H = solve_sc_hartree(*make_qpc_tb(41, Vc, Omega_x=Ox, U0=U0))
        G, gm = get_GR(H, 0.0)
        se = 1.0 - 1j*gm*(G[0,0] + G[0,-1]); so = 1.0 - 1j*gm*(G[0,0] - G[0,-1])
        return float(abs(0.5*(se - so))**2)
    rVT_sens = []
    for U0 in (0.35, 0.50, 0.70, 0.90):
        for Ox in (0.25, 0.35, 0.50):
            vc_star = brentq(lambda v: T0_sc_only(v, Ox, U0) - 0.875, -0.50, +0.10, xtol=1e-4)
            r = full_sopt(*make_qpc_tb(41, vc_star, Omega_x=Ox, U0=U0))
            assert abs(r['T0'] - 0.875) < 5e-4
            rVT_sens.append((U0, Ox, r['rVT_all'], r['relV_pct']))
            print(f"  {U0:4.2f} {Ox:4.2f} {vc_star:+8.5f} {r['T0']:6.4f} | {r['gV_gT']:+7.2f} {r['relT_pct']:+6.1f}% {r['relV_pct']:+6.1f}% | {r['rVT_no3']:+7.3f} {r['rVT_all']:+7.3f} {np.pi/np.sqrt(r['rVT_all']):7.2f}")
    # Also compute SOPT QPC at T0 = 0.500 (U0=0.70, Ox=0.35) for Suite 7 DiCarlo audit:
    vc_sopt_05 = brentq(lambda v: T0_sc_only(v, 0.35, 0.70) - 0.500, -0.06, +0.06, xtol=1e-4)
    sopt_qpc_info['T0=0.5'] = (vc_sopt_05, full_sopt(*make_qpc_tb(41, vc_sopt_05, Omega_x=0.35, U0=0.70)))
    print("  [PASS] SUITE 6 COMPLETE (corrected c_3b/c_no3% + (U0, Omega_x) parameter sensitivity verified)\n")
    return sopt_qpc_info


# =============================================================================
# SUITE 7: SINGLE-CHANNEL KONDO BOUNDS & QUANTITATIVE EXPERIMENTAL BENCHMARKS
# =============================================================================
def run_suite7(weber_dS_sig15_eps0, sfrg_qpc_info, sopt_qpc_info):
    print("=" * 80)
    print("SUITE 7: SINGLE-CHANNEL BOUNDS & QUANTITATIVE EXPERIMENTAL AUDITS (DICARLO, MA)")
    print("=" * 80)

    # [7A] Single-channel unitary limit (T0=1, sin(2*Delta)=0, Wilson ratio R = 1 + phi_1/alpha_1 in [1, 2]):
    for R, name in [(1.0, "Noninteracting (R=1)"), (1.5, "Intermediate (R=1.5)"), (2.0, "Kondo SU(2) (R=2)")]:
        a1 = 1.0; p1 = R - 1.0
        _, _, cT_2b, cV_2b = theorem1_I2b(p1, 0.0, 0.0, 0.0, 0.0, 0.5 * np.pi)
        dS_2b = theorem2_S2b(p1, 0.0, 0.0, 0.0, 0.0, 0.5 * np.pi)
        cT_tot = (1.0 / 3.0) * a1**2 + cT_2b
        cV_tot = 0.25 * a1**2 + cV_2b
        dS_tot = (1.0 / 12.0) * a1**2 + dS_2b
        rVT = cV_tot / cT_tot
        es = dS_tot / (cV_tot / 3.0)
        assert abs(rVT - 0.75 * (1.0 + 5.0 * (R - 1.0)**2) / (1.0 + 2.0 * (R - 1.0)**2)) < 1e-14
        assert abs(es - (1.0 + 9.0 * (R - 1.0)**2) / (1.0 + 5.0 * (R - 1.0)**2)) < 1e-14
        print(f"  [7A] {name:22s} | c_V/c_T = {rVT:.6f} | e*/e = {es:.6f} | eV_*/(kB T_*) = {np.pi/np.sqrt(rVT):.3f}")

    # [7B] Quantitative DiCarlo et al. (2006) audit (Point 3):
    #      Energy-dependent saddle-point transmission + phenomenological spin splitting
    #      vs. actual size of Theorem 2's O(V^3) FL interaction term in DiCarlo's bias window!
    hwx = 500.0                      # ueV (1st mode saddle-point curvature)
    kBT = 86.17333262 * 0.290        # 24.9903 ueV (T_e = 290 mK)
    xs_d, ws_d = leggauss(96)
    Vs_d = np.linspace(5.0, 150.0, 25)
    basis = Vs_d / np.tanh(Vs_d / (2.0 * kBT)) - 2.0 * kBT
    bb = float(np.dot(basis, basis))

    def dicarlo_N_and_g(Delta_s, mu=0.0):
        e_dn, e_up = -0.5 * Delta_s, +0.5 * Delta_s
        S_V, g_V = [], []
        for V in Vs_d:
            Emax = 0.5 * V + 18.0 * kBT
            E = mu + Emax * xs_d; dE = Emax * ws_d
            fL = 1.0 / (1.0 + np.exp(np.clip((E - mu - 0.5 * V) / kBT, -100, 100)))
            fR = 1.0 / (1.0 + np.exp(np.clip((E - mu + 0.5 * V) / kBT, -100, 100)))
            td = 1.0 / (1.0 + np.exp(np.clip(2.0 * np.pi * (e_dn - E) / hwx, -100, 100)))
            tu = 1.0 / (1.0 + np.exp(np.clip(2.0 * np.pi * (e_up - E) / hwx, -100, 100)))
            S_V.append(0.5 * np.sum(dE * (td * (1.0 - td) + tu * (1.0 - tu)) * (fL - fR)**2))
            dfL = 1.0 / (4.0 * kBT * np.cosh(0.5 * (E - mu - 0.5 * V) / kBT)**2)
            dfR = 1.0 / (4.0 * kBT * np.cosh(0.5 * (E - mu + 0.5 * V) / kBT)**2)
            g_V.append(0.25 * np.sum(dE * (dfL + dfR) * (td + tu)))
        return float(np.dot(S_V, basis) / bb), float(np.mean(g_V))

    N0_05, _ = dicarlo_N_and_g(0.0, 0.0)
    assert abs(N0_05 - 0.235243) < 1e-4
    Ds_for_020 = brentq(lambda d: dicarlo_N_and_g(d, 0.0)[0] - 0.20, 0.0, 400.0)
    muB = 57.883818  # ueV / T
    EZ_044 = 0.44 * muB * 7.5
    EZ_060 = 0.60 * muB * 7.5
    N_Z044_only, _ = dicarlo_N_and_g(EZ_044, 0.0)
    N_Z060_only, _ = dicarlo_N_and_g(EZ_060, 0.0)
    N_Ds_Z044, _ = dicarlo_N_and_g(Ds_for_020 + EZ_044, 0.0)
    N_Ds_Z060, _ = dicarlo_N_and_g(Ds_for_020 + EZ_060, 0.0)

    # Thermally broadened self-consistent density-dependent spin splitting Delta_s = gamma_1 * rho_1:
    hbar_c = 197.3269804; m_star_c2 = 0.067 * 510998.95
    pref_rho = (np.sqrt(2.0 * m_star_c2) / hbar_c) * 1e-3 / np.pi
    gamma1_lit = 0.012 * 1.439964548e6  # 17279.6 ueV*nm (DiCarlo text: 0.012 e^2/(4*pi*eps_0))
    u_t = np.tan(0.25 * np.pi * (xs_d + 1.0))
    du_t = (0.25 * np.pi / np.cos(0.25 * np.pi * (xs_d + 1.0))**2) * ws_d

    def rho_1d_th(mu_minus_eps):
        return pref_rho * np.sum(du_t / (1.0 + np.exp(np.clip((u_t**2 - mu_minus_eps) / kBT, -100, 100))))

    def eval_dicarlo_sc(g_target, gamma1_val):
        def get_g_N(mu):
            D = 400.0
            for _ in range(200):
                Dn = gamma1_val * (rho_1d_th(mu + 0.5 * D) + rho_1d_th(mu - 0.5 * D))
                if abs(Dn - D) < 1e-10: D = Dn; break
                D = 0.5 * D + 0.5 * Dn
            Nf, gavg = dicarlo_N_and_g(D, mu)
            return gavg, Nf, D
        mu_sol = brentq(lambda m: get_g_N(m)[0] - g_target, -300.0, 500.0)
        gavg, Nf, D = get_g_N(mu_sol)
        return D, Nf

    sc_zero = {gt: eval_dicarlo_sc(gt, 0.0) for gt in (0.3, 0.5, 0.7)}
    sc_1x = {gt: eval_dicarlo_sc(gt, gamma1_lit) for gt in (0.3, 0.5, 0.7)}
    sc_2x = {gt: eval_dicarlo_sc(gt, 2.0 * gamma1_lit) for gt in (0.3, 0.5, 0.7)}

    # Actual size of Theorem 2's O(V^3) cubic FL interaction noise projected onto DiCarlo Eq. (2):
    w_V2 = float(np.dot((Vs_d**3) / (hwx**2), basis) / bb)
    w_V2_T0 = float(np.dot((Vs_d**3) / (hwx**2), Vs_d) / np.dot(Vs_d, Vs_d))
    dN_weber_u1 = w_V2 * weber_dS_sig15_eps0           # tilde_u = 1
    dN_weber_u2 = 4.0 * dN_weber_u1                    # tilde_u = 2
    Ox = 0.35
    _, r_sfrg_05 = sfrg_qpc_info['T0=0.5']
    r_sfrg_061 = sfrg_qpc_info[-0.05]
    r_sfrg_088 = sfrg_qpc_info[-0.15]
    dN_sfrg_05 = w_V2 * r_sfrg_05['dS_2b'] * (Ox**2)
    dN_sfrg_061 = w_V2 * r_sfrg_061['dS_2b'] * (Ox**2)
    _, r_sopt_05 = sopt_qpc_info['T0=0.5']
    dN_sopt_05 = w_V2 * (r_sopt_05['dS_2b'] + r_sopt_05['dS_3b']) * (Ox**2)
    dN_sopt_077 = w_V2 * (sopt_qpc_info[-0.10]['dS_2b'] + sopt_qpc_info[-0.10]['dS_3b']) * (Ox**2)
    Tstar_riser_lo = (np.sqrt(r_sfrg_061['T0'] / r_sfrg_061['cT_tot']) / np.pi) / Ox
    Tstar_riser_hi = (np.sqrt(r_sfrg_088['T0'] / r_sfrg_088['cT_tot']) / np.pi) / Ox

    # Assert quantitative rejection of assigning DiCarlo's -0.0352 residual to Theorem 2's O(V^3) term:
    assert abs(dN_weber_u1) < 0.05 * abs(N0_05 - 0.20)
    assert dN_sfrg_05 > 0.0 and dN_sopt_05 > 0.0
    assert sc_1x[0.3][1] > sc_1x[0.7][1] and sc_2x[0.3][1] > sc_2x[0.7][1]

    print("\n  [7B] Quantitative DiCarlo et al. (2006) shot-noise audit (hwx=500 ueV, Te=290 mK, |Vsd|<=150 ueV):")
    print(f"       Noninteracting saddle-point (Ds=0)  : N_0(0.3)={sc_zero[0.3][1]:.4f}, N_0(0.5)={N0_05:.4f}, N_0(0.7)={sc_zero[0.7][1]:.4f} (symmetric)")
    print(f"       Const spin splitting for N(0.5)=0.20: Ds={Ds_for_020:.2f} ueV ({Ds_for_020/hwx:.3f}*hwx) reproduces full -0.0352 (-15.0%) drop")
    print(f"       B=7.5 T Zeeman at g=0.5             : pure EZ -> N={N_Z044_only:.4f} (g*=0.44), {N_Z060_only:.4f} (g*=0.60); Ds+EZ -> {N_Ds_Z044:.4f}, {N_Ds_Z060:.4f}")
    print(f"       Self-consistent Ds=gamma1*rho1 (1x) : N(0.3)={sc_1x[0.3][1]:.4f}, N(0.5)={sc_1x[0.5][1]:.4f}, N(0.7)={sc_1x[0.7][1]:.4f} (asym={sc_1x[0.3][1]-sc_1x[0.7][1]:+.4f})")
    print(f"       Self-consistent Ds=2*gamma1*rho1    : N(0.3)={sc_2x[0.3][1]:.4f}, N(0.5)={sc_2x[0.5][1]:.4f}, N(0.7)={sc_2x[0.7][1]:.4f} (asym={sc_2x[0.3][1]-sc_2x[0.7][1]:+.4f})")
    print(f"       Theorem 2 O(V^3) weight in Eq. (2)  : w_V2(290mK)={w_V2:.5f} (w_V2(T=0)={w_V2_T0:.5f})")
    print(f"         Weber finite-range (sig=1.5*lx)   : dN_2b(0.5) = {dN_weber_u1:+.5f}*u^2 ({100*dN_weber_u1/N0_05:+.2f}% at u=1, {100*dN_weber_u2/N0_05:+.2f}% at u=2)")
    print(f"         Onsite sfRG2 QPC (U0=0.70,Ox=0.35): dN_2b(0.50)={dN_sfrg_05:+.5f} ({100*dN_sfrg_05/N0_05:+.2f}%), dN_2b(0.615)={dN_sfrg_061:+.5f} ({100*dN_sfrg_061/N0_05:+.2f}%) [OPPOSITE SIGN]")
    print(f"         Onsite SOPT  QPC (2b+3b)          : dN_int(0.50)={dN_sopt_05:+.5f} ({100*dN_sopt_05/N0_05:+.2f}%), dN_int(0.767)={dN_sopt_077:+.5f} ({100*dN_sopt_077/N0_05:+.2f}%)")
    print(f"         FL scale check (sfRG2 riser)      : kB*T*/hwx = {Tstar_riser_lo:.3f}-{Tstar_riser_hi:.3f} => kB*T* = {Tstar_riser_lo*hwx:.0f}-{Tstar_riser_hi*hwx:.0f} ueV (eV_max/kB*T* ~ {150/(Tstar_riser_hi*hwx):.2f}-{150/(Tstar_riser_lo*hwx):.2f})")

    # [7C] Ma et al. (2024) 1D Coulomb projection scaling identity:
    y0, d0 = 1.0, 10.0
    u_c, w_c = leggauss(200); t_c = 0.5 * np.pi * u_c
    x_c = 10.0 * np.tan(t_c); dx_c = 10.0 / (np.cos(t_c)**2) * 0.5 * np.pi * w_c
    I_coul = np.sum(dx_c * (1.0 / np.sqrt(x_c**2 + y0**2) - 1.0 / np.sqrt(x_c**2 + y0**2 + 4.0 * d0**2)))
    assert abs(I_coul - np.log(1.0 + 4.0 * d0**2 / y0**2)) < 1e-10
    print(f"\n  [7C] Ma (2024) 1D Coulomb projection: short-range ~ sqrt(E_y/E_x); image-screened d>>l_y = ln(1+4d^2/y^2) (err={abs(I_coul-np.log(1+4*d0**2/y0**2)):.1e})")
    print("  [PASS] SUITE 7 COMPLETE\n")


if __name__ == "__main__":
    run_suite1()
    run_suite2()
    run_suite3()
    weber_dS = run_suite4()
    sfrg_info = run_suite5()
    sopt_info = run_suite6()
    run_suite7(weber_dS, sfrg_info, sopt_info)
    print("=" * 80)
    print(f"ALL 7 VERIFICATION SUITES PASSED! Total runtime: {time.time() - t_global_start:.2f} s")
    print("=" * 80)
