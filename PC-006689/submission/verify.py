#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-006689:
Chiral-EFT determination of the gravitational form factors of the Delta(1232)
at its complex resonance pole z_Delta = (1.210 - 0.050i) GeV.

Requirements: Python 3 standard library, numpy, scipy only. No network, no external file I/O.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations, permutations, product
from multiprocessing import Pool
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import roots_jacobi, gamma as sp_gamma

# ==============================================================================
# PART 1: Exact Covariant One-Loop pi-N Engine (Fig. 1 a,b,c,d + WFR + mass CT)
#         with Second-Riemann-Sheet Analytic Continuation to Complex z_Delta
# ==============================================================================
eta = np.diag([1.0, -1.0, -1.0, -1.0])
I2 = np.eye(2, dtype=complex); Z2 = np.zeros((2, 2), dtype=complex); I4 = np.eye(4, dtype=complex)
sx = np.array([[0, 1], [1, 0]], dtype=complex)
sy = np.array([[0, -1j], [1j, 0]], dtype=complex)
sz = np.array([[1, 0], [0, -1]], dtype=complex)

g0 = np.block([[I2, Z2], [Z2, -I2]])
g1 = np.block([[Z2, sx], [-sx, Z2]])
g2 = np.block([[Z2, sy], [-sy, Z2]])
g3 = np.block([[Z2, sz], [-sz, Z2]])
gam_up = np.array([g0, g1, g2, g3])
gam_dn = np.einsum('mn,nab->mab', eta, gam_up)
sig_up = np.zeros((4, 4, 4, 4), dtype=complex)
for _m in range(4):
    for _n in range(4):
        sig_up[_m, _n] = 0.5j * (gam_up[_m] @ gam_up[_n] - gam_up[_n] @ gam_up[_m])

def dot(a, b): return a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]
def slash(v): return v[0]*gam_dn[0] + v[1]*gam_dn[1] + v[2]*gam_dn[2] + v[3]*gam_dn[3]

def dirac_u(p, s_idx, m):
    E, px, py, pz = p
    chi = np.array([1.0, 0.0], dtype=complex) if s_idx == 0 else np.array([0.0, 1.0], dtype=complex)
    return np.sqrt(E + m) * np.concatenate([chi, ((px*sx + py*sy + pz*sz) @ chi) / (E + m)])

def eps_vec(p, lam, m):
    E, px, py, pz = p; p3 = np.array([px, py, pz], dtype=complex)
    e_hat = {+1: np.array([-1., -1j, 0.])/np.sqrt(2), 0: np.array([0., 0., 1.]),
             -1: np.array([1., -1j, 0.])/np.sqrt(2)}[lam]
    edotp = np.dot(e_hat, p3)
    return np.array([edotp/m, *(e_hat + p3*edotp/(m*(E+m)))], dtype=complex)

def rs_u(p, s2, m):
    cg = {3:[(1,0,1.)], 1:[(1,1,np.sqrt(1/3)),(0,0,np.sqrt(2/3))],
         -1:[(0,1,np.sqrt(2/3)),(-1,0,np.sqrt(1/3))], -3:[(-1,1,1.)]}
    return sum(c * np.outer(eps_vec(p, lam, m), dirac_u(p, s, m)) for lam, s, c in cg[s2])

def rs_ubar(p, s2, m):
    E, px, py, pz = p; p3 = np.array([px, py, pz], dtype=complex)
    cg = {3:[(1,0,1.)], 1:[(1,1,np.sqrt(1/3)),(0,0,np.sqrt(2/3))],
         -1:[(0,1,np.sqrt(2/3)),(-1,0,np.sqrt(1/3))], -3:[(-1,1,1.)]}
    res = np.zeros((4, 4), dtype=complex)
    for lam, s, c in cg[s2]:
        ec_hat = {+1: np.array([-1., 1j, 0.])/np.sqrt(2), 0: np.array([0., 0., 1.]),
                  -1: np.array([1., 1j, 0.])/np.sqrt(2)}[lam]
        edotp = np.dot(ec_hat, p3)
        ec = np.array([edotp/m, *(ec_hat + p3*edotp/(m*(E+m)))], dtype=complex)
        chi_d = np.array([1., 0.], dtype=complex) if s == 0 else np.array([0., 1.], dtype=complex)
        ub = np.sqrt(E + m) * np.concatenate([chi_d, -(chi_d @ (px*sx + py*sy + pz*sz)) / (E + m)])
        res += c * np.outer(ec, ub)
    return res

def build_projector(q_val, m):
    E = np.sqrt(m**2 + q_val**2 / 4.0)
    pi_v = np.array([E, 0.0, 0.0, -q_val/2.0], dtype=complex)
    pf_v = np.array([E, 0.0, 0.0, +q_val/2.0], dtype=complex)
    P = 0.5 * (pi_v + pf_v); D = pf_v - pi_v; t = dot(D, D)

    sigD = np.einsum('nrab,r->nab', sig_up, eta @ D)
    PsigD = np.einsum('m,nab->mnab', P, sigD) + np.einsum('n,mab->mnab', P, sigD)
    PP = np.outer(P, P) / m; DD_t = (np.outer(D, D) - eta * t) / (4.0 * m); DaDa = -np.outer(D, D) / (2.0 * m**2)

    B = np.zeros((10, 4, 4, 4, 4, 4, 4), dtype=complex)
    B[0] = -np.einsum('ab,mn,ij->abmnij', eta, PP, I4)
    B[1] = -np.einsum('ab,mn,ij->abmnij', DaDa, PP, I4)
    B[2] = -np.einsum('ab,mn,ij->abmnij', eta, DD_t, I4)
    B[3] = -np.einsum('ab,mn,ij->abmnij', DaDa, DD_t, I4)
    B[4] = -np.einsum('ab,mn,ij->abmnij', eta, m*eta, I4)
    B[5] = -np.einsum('ab,mn,ij->abmnij', DaDa, m*eta, I4)
    B[6] = -(0.5j / m) * np.einsum('ab,mnij->abmnij', eta, PsigD)
    B[7] = -(0.5j / m) * np.einsum('ab,mnij->abmnij', DaDa, PsigD)
    T5 = (np.einsum('bm,n,a->abmn', eta, D, D) + np.einsum('bn,m,a->abmn', eta, D, D)
          + np.einsum('am,n,b->abmn', eta, D, D) + np.einsum('an,m,b->abmn', eta, D, D)
          - 2.0 * np.einsum('mn,b,a->abmn', eta, D, D)
          - t * (np.einsum('bm,na->abmn', eta, eta) + np.einsum('bn,ma->abmn', eta, eta)))
    B[8] = (1.0 / m) * np.einsum('abmn,ij->abmnij', T5, I4)
    B[9] = -m * np.einsum('abmn,ij->abmnij',
                          np.einsum('ma,nb->abmn', eta, eta) + np.einsum('na,mb->abmn', eta, eta), I4)

    sym_mu = np.array([mu for mu in range(4) for nu in range(mu, 4)])
    sym_nu = np.array([nu for mu in range(4) for nu in range(mu, 4)])
    s_vals = [3, 1, -1, -3]
    UI = np.array([eta @ rs_u(pi_v, s, m) for s in s_vals])       # (4, 4, 4): (si, b, j)
    UBF = np.array([eta @ rs_ubar(pf_v, s, m) for s in s_vals])   # (4, 4, 4): (sf, a, i)

    # Vectorized contraction: (10, 4, 4, 4, 4) -> (160, 10)
    M_B = np.einsum('fai,kabmnij,sbj->kfsmin', UBF, B, UI, optimize=True) if False else None
    M_B = np.einsum('fai,kabmnij,sbj->fsmnk', UBF, B, UI, optimize=True)
    A_mat = M_B[:, :, sym_mu, sym_nu, :].reshape(160, 10)
    col_norms = np.linalg.norm(A_mat, axis=0)
    A_pinv = np.linalg.pinv(A_mat / col_norms, rcond=1e-14) / col_norms[:, None]

    # Pre-flatten projector for ultra-fast extraction:
    # rhs[f, s, p] = sum_{a,b,m,n,i,j} UBF[f,a,i] * UI[s,b,j] * V[a,b,m,n,i,j] evaluated at (sym_mu[p], sym_nu[p])
    def extract(V_abmnij):
        t_v = np.einsum('fai,abmnij->fbmnj', UBF, V_abmnij)
        M_V = np.einsum('fbmnj,sbj->fsmn', t_v, UI)
        rhs = M_V[:, :, sym_mu, sym_nu].reshape(160)
        ff = A_pinv @ rhs
        err = np.max(np.abs(A_mat @ ff - rhs))
        return ff, err

    return pi_v, pf_v, P, D, t, extract

def analytic_u_integrals(A, B, C, mu, max_m=7):
    A = complex(A); B = complex(B); C = complex(C)
    is_real = (abs(A.imag) < 1e-15 and abs(B.imag) < 1e-15 and abs(C.imag) < 1e-15)
    above_thresh = is_real and ((B.real**2 - 4.0 * A.real * C.real) > 0.0)
    C_ie = (C - 1e-13j) if above_thresh else C
    disc = np.sqrt(B**2 - 4.0 * A * C_ie)
    r1 = (-B - disc) / (2.0 * A)
    r2 = (-B + disc) / (2.0 * A)

    def int_um_over_u_minus_r(r, max_k):
        J = np.zeros(max_k + 1, dtype=complex)
        J[0] = np.log(1.0 - r) - np.log(-r)
        for k in range(1, max_k + 1):
            J[k] = 1.0 / k + r * J[k - 1]
        return J

    J1 = int_um_over_u_minus_r(r1, max_m + 1)
    J2 = int_um_over_u_minus_r(r2, max_m + 1)
    inv_m = (J1[:max_m+1] - J2[:max_m+1]) / (A * (r1 - r2))

    logQ0_true = np.log(C_ie / (mu**2))
    logQ0_fact = np.log(A / (mu**2)) + np.log(-r1) + np.log(-r2)
    shift_2pi = 2j * np.pi * np.round((logQ0_true - logQ0_fact).imag / (2 * np.pi))
    logA_eff = np.log(A / (mu**2)) + shift_2pi

    log_m = np.zeros(max_m + 1, dtype=complex)
    for m in range(max_m + 1):
        log_m[m] = (logA_eff + (np.log(1.0 - r1) - J1[m + 1]) + (np.log(1.0 - r2) - J2[m + 1])) / (m + 1.0)
    return inv_m, log_m

def analytic_u_integrals_sheet2(A_fn, B_fn, C_fn, s_target, mu, max_m=7, n_steps=40):
    """Exact second-Riemann-sheet analytic continuation of int_0^1 u^m / DF(u) du and
    int_0^1 u^m ln(DF(u)/mu^2) du from the physical upper lip s = Re(s) + i0^+ down to s_target."""
    s_re = complex(s_target).real
    s_im = complex(s_target).imag
    if abs(s_im) < 1e-14:
        return analytic_u_integrals(A_fn(s_target), B_fn(s_target), C_fn(s_target), mu, max_m=max_m)

    eps0 = 1e-9
    taus = np.linspace(0.0, 1.0, n_steps + 1)
    s0 = s_re + 1j * eps0
    A0, B0, C0 = complex(A_fn(s0)), complex(B_fn(s0)), complex(C_fn(s0))
    disc0 = np.sqrt(B0**2 - 4.0*A0*C0)
    r1 = (-B0 - disc0) / (2.0 * A0)
    r2 = (-B0 + disc0) / (2.0 * A0)
    J1_0 = np.log(1.0 - r1) - np.log(-r1)
    J2_0 = np.log(1.0 - r2) - np.log(-r2)
    log_1mr1 = np.log(1.0 - r1)
    log_1mr2 = np.log(1.0 - r2)
    logQ0_true = np.log(C0 / (mu**2))
    logA_eff = np.log(A0 / (mu**2))
    logA_eff += 2j * np.pi * np.round((logQ0_true - (logA_eff + np.log(-r1) + np.log(-r2))).imag / (2*np.pi))

    def cont_log(z_new, val_prev):
        raw = np.log(z_new)
        return raw + 2j * np.pi * np.round((val_prev - raw).imag / (2*np.pi))

    for tau in taus[1:]:
        s = s_re + 1j * ((1.0 - tau) * eps0 + tau * s_im)
        A, B, C = complex(A_fn(s)), complex(B_fn(s)), complex(C_fn(s))
        disc = np.sqrt(B**2 - 4.0*A*C)
        ra = (-B - disc) / (2.0 * A)
        rb = (-B + disc) / (2.0 * A)
        if abs(ra - r1) + abs(rb - r2) <= abs(rb - r1) + abs(ra - r2):
            r1_n, r2_n = ra, rb
        else:
            r1_n, r2_n = rb, ra
        J1_0 = cont_log((1.0 - r1_n) / (-r1_n), J1_0)
        J2_0 = cont_log((1.0 - r2_n) / (-r2_n), J2_0)
        log_1mr1 = cont_log(1.0 - r1_n, log_1mr1)
        log_1mr2 = cont_log(1.0 - r2_n, log_1mr2)
        logA_eff = cont_log(A / (mu**2), logA_eff)
        r1, r2 = r1_n, r2_n

    J1 = np.zeros(max_m + 2, dtype=complex); J1[0] = J1_0
    J2 = np.zeros(max_m + 2, dtype=complex); J2[0] = J2_0
    for k in range(1, max_m + 2):
        J1[k] = 1.0 / k + r1 * J1[k - 1]
        J2[k] = 1.0 / k + r2 * J2[k - 1]

    inv_m = (J1[:max_m+1] - J2[:max_m+1]) / (A * (r1 - r2))
    log_m = np.zeros(max_m + 1, dtype=complex)
    for m in range(max_m + 1):
        log_m[m] = (logA_eff + (log_1mr1 - J1[m + 1]) + (log_1mr2 - J2[m + 1])) / (m + 1.0)
    return inv_m, log_m

def eval_self_energy_piN_exact(p_sq, mD_ext, mN, M, mu):
    A = p_sq; B = mN**2 - M**2 - p_sq; C = M**2
    inv_m, log_m = analytic_u_integrals_sheet2(lambda s: s, lambda s: mN**2 - M**2 - s, lambda s: M**2, p_sq, mu, max_m=4)
    def int_DF_p(m): return A/(m+3.0) + B/(m+2.0) + C/(m+1.0)
    def int_DF_l(m): return A*log_m[m+2] + B*log_m[m+1] + C*log_m[m]

    S1_p = 0.5 * mN * int_DF_p(0)
    S1_f = -0.5 * mN * int_DF_l(0)
    S6_p = 0.5 * (int_DF_p(0) - int_DF_p(1))
    S6_f = -0.5 * (int_DF_l(0) - int_DF_l(1))

    def int_dDF_p(m): return 1.0/(m+3.0) - 1.0/(m+2.0)
    def int_dDF_l(m): return (log_m[m+2] - log_m[m+1]) + (1.0/(m+3.0) - 1.0/(m+2.0))

    dS1_p = 0.5 * mN * int_dDF_p(0)
    dS1_f = -0.5 * mN * int_dDF_l(0)
    dS6_p = 0.5 * (int_dDF_p(0) - int_dDF_p(1))
    dS6_f = -0.5 * (int_dDF_l(0) - int_dDF_l(1))

    dZ_p = S6_p + 2.0 * mD_ext * (dS1_p + mD_ext * dS6_p)
    dZ_f = S6_f + 2.0 * mD_ext * (dS1_f + mD_ext * dS6_f)
    dm_p = S1_p + mD_ext * S6_p
    dm_f = S1_f + mD_ext * S6_f
    return (dm_p, dm_f), (dZ_p, dZ_f)

def compute_piN_exact(q_val, mD, mN, M, mu, n_v=24):
    pi_v, pf_v, P, D, t, extract = build_projector(q_val, mD)
    Id4 = np.eye(4, dtype=complex)
    S4 = (np.einsum('ij,km->ijkm', eta, eta)
          + np.einsum('ik,jm->ijkm', eta, eta)
          + np.einsum('im,jk->ijkm', eta, eta))

    Ps = slash(P)
    V_tree = np.zeros((4, 4, 4, 4, 4, 4), dtype=complex)
    V_mct = np.zeros((4, 4, 4, 4, 4, 4), dtype=complex)
    for ap in range(4):
        for a in range(4):
            for mu_i in range(4):
                for nu_i in range(4):
                    Mt = (-eta[ap, mu_i]*eta[a, nu_i]*Ps
                          + gam_up[ap]*P[mu_i]*eta[a, nu_i]
                          + eta[ap, mu_i]*P[nu_i]*gam_up[a]
                          + mD*eta[ap, mu_i]*eta[a, nu_i]*I4
                          - 0.5*eta[ap, a]*gam_up[mu_i]*P[nu_i]
                          + 0.5*(eta[ap, mu_i]*gam_up[nu_i]*P[a]
                                 + P[ap]*gam_up[nu_i]*eta[a, mu_i]
                                 - eta[ap, mu_i]*(gam_up[nu_i]@Ps@gam_up[a])
                                 - (gam_up[ap]@gam_up[nu_i]@gam_up[a])*P[mu_i]
                                 - (gam_up[ap]@Ps@gam_up[nu_i])*eta[a, mu_i])
                          - 0.25*(gam_up[mu_i]*(D[ap]*eta[a, nu_i] - D[a]*eta[ap, nu_i])
                                  + D[mu_i]*(eta[nu_i, ap]*gam_up[a] - eta[nu_i, a]*gam_up[ap])
                                  + eta[mu_i, nu_i]*(D[a]*gam_up[ap] - D[ap]*gam_up[a]))
                          - 0.5*mD*(eta[ap, mu_i]*(gam_up[nu_i]@gam_up[a]) + (gam_up[ap]@gam_up[nu_i])*eta[a, mu_i]))
                    L_free = (eta[ap, a]*Ps - mD*eta[ap, a]*I4 - gam_up[ap]*P[a] - P[ap]*gam_up[a]
                              + gam_up[ap]@Ps@gam_up[a] + mD*gam_up[ap]@gam_up[a])
                    Mt += 0.5 * eta[mu_i, nu_i] * L_free
                    V_tree[ap, a, mu_i, nu_i] = Mt
                    V_mct[ap, a, mu_i, nu_i] = -(eta[ap, mu_i]*eta[a, nu_i] - 0.5*eta[mu_i, nu_i]*eta[ap, a]) * I4
    ff_tree, _ = extract(V_tree + np.swapaxes(V_tree, 2, 3))
    ff_mct_unit, _ = extract(V_mct + np.swapaxes(V_mct, 2, 3))

    (dm_p, dm_f), (dZ_p, dZ_f) = eval_self_energy_piN_exact(mD**2, mD, mN, M, mu)
    wfr_p = dZ_p * ff_tree + dm_p * ff_mct_unit
    wfr_f = dZ_f * ff_tree + dm_f * ff_mct_unit

    D_max = 5
    u_nodes = np.linspace(0.0, 1.0, D_max + 1)
    V_inv = np.linalg.inv(np.vander(u_nodes, N=D_max + 1, increasing=True))
    gv, gwv = leggauss(n_v)
    gv = 0.5*(gv + 1.0); gwv = 0.5*gwv

    def integrate_poly_u(ff_u_nodes, A_c, B_c, C_c, inv_m, log_m, mode):
        coeffs = V_inv @ ff_u_nodes
        m_idx = np.arange(1, D_max + 2)
        if mode == 'J30_f':
            w_m = -0.5 * inv_m[m_idx]
        elif mode == 'J31_p':
            w_m = 0.25 / (m_idx + 1.0)
        elif mode == 'J31_f':
            w_m = 0.25 * (-1.0 / (m_idx + 1.0) - log_m[m_idx])
        elif mode == 'J32_p':
            w_m = 0.125 * (A_c/(m_idx + 3.0) + B_c/(m_idx + 2.0) + C_c/(m_idx + 1.0))
        elif mode == 'J32_f':
            w_m = -0.125 * (A_c*log_m[m_idx + 2] + B_c*log_m[m_idx + 1] + C_c*log_m[m_idx])
        return w_m @ coeffs

    ff_a_p = np.zeros(10, dtype=complex); ff_a_f = np.zeros(10, dtype=complex)
    ff_b_p = np.zeros(10, dtype=complex); ff_b_f = np.zeros(10, dtype=complex)

    V1_b = (-0.5 * (np.einsum('mij,nr->mnrij', gam_up, Id4) + np.einsum('nij,mr->mnrij', gam_up, Id4))
            + np.einsum('mn,rij->mnrij', eta, gam_dn))
    V1_up = np.einsum('rs,mnsij->mnrij', eta, V1_b)
    M3_0 = 6.0 * np.einsum('mn,uij->mnuij', eta, gam_up) - 2.0 * V1_up
    M3_1 = -4.0 * np.einsum('mn,uij->mnuij', eta, gam_up) + 2.0 * V1_up

    for iv in range(n_v):
        v = gv[iv]; wv = gwv[iv]
        fac_v = -2.0 * wv

        # --- Diagram (a) ---
        Aa = mD**2 - v*(1.0 - v)*t; Ba = M**2 - mN**2 - mD**2; Ca = mN**2
        inv_a, log_a = analytic_u_integrals_sheet2(
            lambda s, vv=v: s - vv*(1.0 - vv)*t,
            lambda s: M**2 - mN**2 - s,
            lambda s: mN**2,
            mD**2, mu, max_m=D_max + 3)

        C0_a = np.zeros((D_max+1, 10), dtype=complex)
        C1_a = np.zeros((D_max+1, 10), dtype=complex)
        C1e_a = np.zeros((D_max+1, 10), dtype=complex)
        C2_a = np.zeros((D_max+1, 10), dtype=complex)
        C2e_a = np.zeros((D_max+1, 10), dtype=complex)

        for iu, u in enumerate(u_nodes):
            x = u*(1.0 - v); y = u*v
            Q = (1.0 - u)*P + 0.5*(x - y)*D
            Q1 = Q - 0.5*D; Q2 = Q + 0.5*D; QN = P - Q
            S0 = slash(QN) + mN*I4
            W0 = np.outer(Q1, Q2) + np.outer(Q2, Q1) - eta*(dot(Q1, Q2) - M**2)
            Q12_dn = eta @ (Q1 + Q2)
            W1 = (np.einsum('m,nr->mnr', Q1 + Q2, Id4) + np.einsum('n,mr->mnr', Q1 + Q2, Id4)
                  - np.einsum('mn,r->mnr', eta, Q12_dn))
            T0 = np.outer(Q2, Q1)
            T1 = np.einsum('a,br->abr', Q2, Id4) + np.einsum('b,ar->abr', Q1, Id4)

            N0 = np.einsum('ab,mn,ij->abmnij', T0, W0, S0)
            N1 = (np.einsum('ab,mn,ij->abmnij', eta, W0, S0)
                  + np.einsum('abr,mns,rs,ij->abmnij', T1, W1, eta, S0)
                  - np.einsum('abr,mn,rij->abmnij', T1, W0, gam_up)
                  - np.einsum('ab,mnr,rij->abmnij', T0, W1, gam_up)
                  - 2.0 * np.einsum('ab,mn,ij->abmnij', T0, eta, S0))
            N1e = +2.0 * np.einsum('ab,mn,ij->abmnij', T0, eta, S0)
            N2 = (2.0 * np.einsum('abmn,ij->abmnij', S4, S0)
                  - np.einsum('abrs,mnr,sij->abmnij', S4, W1, gam_dn)
                  - 2.0 * np.einsum('abr,rmns,sij->abmnij', T1, S4, gam_dn)
                  - 6.0 * np.einsum('ab,mn,ij->abmnij', eta, eta, S0)
                  + 6.0 * np.einsum('abr,mn,rij->abmnij', T1, eta, gam_up))
            N2e = (+2.0 * np.einsum('ab,mn,ij->abmnij', eta, eta, S0)
                   - 2.0 * np.einsum('abr,mn,rij->abmnij', T1, eta, gam_up))

            C0_a[iu], _ = extract(N0)
            C1_a[iu], _ = extract(N1)
            C1e_a[iu], _ = extract(N1e)
            C2_a[iu], _ = extract(N2)
            C2e_a[iu], _ = extract(N2e)

        ff_a_p += fac_v * (integrate_poly_u(C1_a, Aa, Ba, Ca, inv_a, log_a, 'J31_p')
                           + integrate_poly_u(C2_a, Aa, Ba, Ca, inv_a, log_a, 'J32_p'))
        ff_a_f += fac_v * (integrate_poly_u(C0_a, Aa, Ba, Ca, inv_a, log_a, 'J30_f')
                           + integrate_poly_u(C1_a, Aa, Ba, Ca, inv_a, log_a, 'J31_f')
                           + integrate_poly_u(C1e_a, Aa, Ba, Ca, inv_a, log_a, 'J31_p')
                           + integrate_poly_u(C2_a, Aa, Ba, Ca, inv_a, log_a, 'J32_f')
                           + integrate_poly_u(C2e_a, Aa, Ba, Ca, inv_a, log_a, 'J32_p'))

        # --- Diagram (b) ---
        Ab = mD**2 - v*(1.0 - v)*t; Bb = mN**2 - M**2 - mD**2; Cb = M**2
        inv_b, log_b = analytic_u_integrals_sheet2(
            lambda s, vv=v: s - vv*(1.0 - vv)*t,
            lambda s: mN**2 - M**2 - s,
            lambda s: M**2,
            mD**2, mu, max_m=D_max + 3)

        C0_b = np.zeros((D_max+1, 10), dtype=complex)
        C1_b = np.zeros((D_max+1, 10), dtype=complex)
        C1e_b = np.zeros((D_max+1, 10), dtype=complex)
        C2_b = np.zeros((D_max+1, 10), dtype=complex)
        C2e_b = np.zeros((D_max+1, 10), dtype=complex)

        for iu, u in enumerate(u_nodes):
            x = u*(1.0 - v); y = u*v
            Q = u*P + 0.5*(y - x)*D
            Q1 = pi_v - Q; Q2 = pf_v - Q; Q12 = Q1 + Q2
            A0 = slash(Q2) + mN*I4; B0 = slash(Q1) + mN*I4
            V0_1g = (0.25*(np.einsum('mij,n->mnij', gam_up, Q12) + np.einsum('nij,m->mnij', gam_up, Q12))
                     - 0.5*np.einsum('mn,ij->mnij', eta, slash(Q12)))
            V0_0g = mN * np.einsum('mn,ij->mnij', eta, I4)
            V0 = V0_1g + V0_0g
            T0 = np.outer(Q, Q)
            T1 = np.einsum('a,br->abr', Q, Id4) + np.einsum('b,ar->abr', Q, Id4)
            M0 = np.einsum('ik,mnkl,lj->mnij', A0, V0, B0)
            M1 = (np.einsum('ik,mnrkl,lj->mnrij', A0, V1_b, B0)
                  - np.einsum('rik,mnkl,lj->mnrij', gam_dn, V0, B0)
                  - np.einsum('ik,mnkl,rlj->mnrij', A0, V0, gam_dn))
            M2_tr_0 = -2.0*V0_1g + 4.0*V0_0g - 3.0*np.einsum('mn,ij->mnij', eta, A0 + B0)
            M2_tr_1 = +2.0*V0_1g - 2.0*V0_0g + 2.0*np.einsum('mn,ij->mnij', eta, A0 + B0)
            M2_up = (np.einsum('aik,mnkl,blj->abmnij', gam_up, V0, gam_up)
                     - np.einsum('aik,mnbkl,lj->abmnij', gam_up, V1_up, B0)
                     - np.einsum('ik,mnakl,blj->abmnij', A0, V1_up, gam_up))

            N0 = np.einsum('ab,mnij->abmnij', T0, M0)
            N1 = (np.einsum('ab,mnij->abmnij', eta, M0)
                  + np.einsum('abr,rs,mnsij->abmnij', T1, eta, M1)
                  + np.einsum('ab,mnij->abmnij', T0, M2_tr_0))
            N1e = np.einsum('ab,mnij->abmnij', T0, M2_tr_1)
            N2 = (np.einsum('ab,mnij->abmnij', eta, M2_tr_0)
                  + M2_up + np.swapaxes(M2_up, 0, 1)
                  + np.einsum('abu,mnuij->abmnij', T1, M3_0))
            N2e = (np.einsum('ab,mnij->abmnij', eta, M2_tr_1)
                   + np.einsum('abu,mnuij->abmnij', T1, M3_1))

            C0_b[iu], _ = extract(N0)
            C1_b[iu], _ = extract(N1)
            C1e_b[iu], _ = extract(N1e)
            C2_b[iu], _ = extract(N2)
            C2e_b[iu], _ = extract(N2e)

        ff_b_p += fac_v * (integrate_poly_u(C1_b, Ab, Bb, Cb, inv_b, log_b, 'J31_p')
                           + integrate_poly_u(C2_b, Ab, Bb, Cb, inv_b, log_b, 'J32_p'))
        ff_b_f += fac_v * (integrate_poly_u(C0_b, Ab, Bb, Cb, inv_b, log_b, 'J30_f')
                           + integrate_poly_u(C1_b, Ab, Bb, Cb, inv_b, log_b, 'J31_f')
                           + integrate_poly_u(C1e_b, Ab, Bb, Cb, inv_b, log_b, 'J31_p')
                           + integrate_poly_u(C2_b, Ab, Bb, Cb, inv_b, log_b, 'J32_f')
                           + integrate_poly_u(C2e_b, Ab, Bb, Cb, inv_b, log_b, 'J32_p'))

    # --- Diagrams (c) and (d) ---
    def W_c_vec(v):
        vs = slash(v)
        return (np.einsum('mn,a,ij->amnij', eta, v, I4) - np.einsum('am,n,ij->amnij', eta, v, I4)
                - np.einsum('an,m,ij->amnij', eta, v, I4)
                + 0.5*(np.einsum('am,nik,kj->amnij', eta, gam_up, vs) + np.einsum('an,mik,kj->amnij', eta, gam_up, vs)))
    def W_d_vec(v):
        vs = slash(v)
        return (np.einsum('mn,b,ij->bmnij', eta, v, I4) - np.einsum('bm,n,ij->bmnij', eta, v, I4)
                - np.einsum('bn,m,ij->bmnij', eta, v, I4)
                + 0.5*(np.einsum('bm,ik,nkj->bmnij', eta, vs, gam_up) + np.einsum('bn,ik,mkj->bmnij', eta, vs, gam_up)))

    W_c_up = (np.einsum('mn,ab,ij->abmnij', eta, eta, I4) - np.einsum('am,bn,ij->abmnij', eta, eta, I4)
              - np.einsum('an,bm,ij->abmnij', eta, eta, I4)
              + 0.5*(np.einsum('am,nik,bkj->abmnij', eta, gam_up, gam_up) + np.einsum('an,mik,bkj->abmnij', eta, gam_up, gam_up)))
    W_d_up = (np.einsum('mn,ab,ij->abmnij', eta, eta, I4) - np.einsum('bm,an,ij->abmnij', eta, eta, I4)
              - np.einsum('bn,am,ij->abmnij', eta, eta, I4)
              + 0.5*(np.einsum('bm,aik,nkj->abmnij', eta, gam_up, gam_up) + np.einsum('bn,aik,mkj->abmnij', eta, gam_up, gam_up)))
    Wc_gam_0 = np.einsum('mn,aij->amnij', eta, gam_up) + np.einsum('am,nij->amnij', eta, gam_up) + np.einsum('an,mij->amnij', eta, gam_up)
    Wc_gam_1 = -(np.einsum('am,nij->amnij', eta, gam_up) + np.einsum('an,mij->amnij', eta, gam_up))
    Wd_gam_0 = np.einsum('mn,bij->bmnij', eta, gam_up) + np.einsum('bm,nij->bmnij', eta, gam_up) + np.einsum('bn,mij->bmnij', eta, gam_up)
    Wd_gam_1 = -(np.einsum('bm,nij->bmnij', eta, gam_up) + np.einsum('bn,mij->bmnij', eta, gam_up))

    W_c_pi = W_c_vec(pi_v); W_d_pf = W_d_vec(pf_v)
    A_cd = mD**2; B_cd = mN**2 - M**2 - mD**2; C_cd = M**2
    inv_cd, log_cd = analytic_u_integrals_sheet2(
        lambda s: s, lambda s: mN**2 - M**2 - s, lambda s: M**2, mD**2, mu, max_m=6)

    x_nodes = np.linspace(0.0, 1.0, 4)
    V_cd_inv = np.linalg.inv(np.vander(x_nodes, N=4, increasing=True))
    m_cd = np.arange(0, 4)
    def int_cd(vals, mode):
        cs = V_cd_inv @ vals
        if mode == 'J20_p': w = 1.0 / (m_cd + 1.0)
        elif mode == 'J20_f': w = -1.0/(m_cd + 1.0) - log_cd[m_cd]
        elif mode == 'J21_p': w = 0.5*(A_cd/(m_cd+3.0) + B_cd/(m_cd+2.0) + C_cd/(m_cd+1.0))
        elif mode == 'J21_f': w = -0.5*(A_cd*log_cd[m_cd+2] + B_cd*log_cd[m_cd+1] + C_cd*log_cd[m_cd])
        return -1.0 * (w @ cs)

    Cc0 = np.zeros((4, 10), dtype=complex); Cc1 = np.zeros((4, 10), dtype=complex); Cc1e = np.zeros((4, 10), dtype=complex)
    Cd0 = np.zeros((4, 10), dtype=complex); Cd1 = np.zeros((4, 10), dtype=complex); Cd1e = np.zeros((4, 10), dtype=complex)
    for ix, x in enumerate(x_nodes):
        S0c = (1.0 - x)*slash(pi_v) + mN*I4
        Cc0[ix], _ = extract((x**2)*np.einsum('amnik,kj,b->abmnij', W_c_pi, S0c, pi_v))
        Cc1[ix], _ = extract(-x*np.einsum('amnik,bkj->abmnij', W_c_pi, gam_up)
                             + np.einsum('abmnik,kj->abmnij', W_c_up, S0c)
                             - x*np.einsum('amnij,b->abmnij', Wc_gam_0, pi_v))
        Cc1e[ix], _ = extract(-x*np.einsum('amnij,b->abmnij', Wc_gam_1, pi_v))

        S0d = (1.0 - x)*slash(pf_v) + mN*I4
        Cd0[ix], _ = extract((x**2)*np.einsum('a,ik,bmnkj->abmnij', pf_v, S0d, W_d_pf))
        Cd1[ix], _ = extract(-x*np.einsum('aik,bmnkj->abmnij', gam_up, W_d_pf)
                             + np.einsum('ik,abmnkj->abmnij', S0d, W_d_up)
                             - x*np.einsum('a,bmnij->abmnij', pf_v, Wd_gam_0))
        Cd1e[ix], _ = extract(-x*np.einsum('a,bmnij->abmnij', pf_v, Wd_gam_1))

    ff_c_p = int_cd(Cc0, 'J20_p') + int_cd(Cc1, 'J21_p')
    ff_c_f = int_cd(Cc0, 'J20_f') + int_cd(Cc1, 'J21_f') + int_cd(Cc1e, 'J21_p')
    ff_d_p = int_cd(Cd0, 'J20_p') + int_cd(Cd1, 'J21_p')
    ff_d_f = int_cd(Cd0, 'J20_f') + int_cd(Cd1, 'J21_f') + int_cd(Cd1e, 'J21_p')

    tot_p = ff_a_p + ff_b_p + ff_c_p + ff_d_p + wfr_p
    tot_f = ff_a_f + ff_b_f + ff_c_f + ff_d_f + wfr_f
    return {'a':(ff_a_p, ff_a_f), 'b':(ff_b_p, ff_b_f), 'c':(ff_c_p, ff_c_f),
            'd':(ff_d_p, ff_d_f), 'wfr':(wfr_p, wfr_f), 'tot':(tot_p, tot_f)}



# ==============================================================================
# PART 2: Exact Covariant One-Loop pi-Delta Engine (Fig. 1 e,f,g,h + WFR + mass CT)
#         via D=4..8 Clifford Embedding + Exact Rational O(eps) Polynomial R_eps
# ==============================================================================
g5 = 1j * g0 @ g1 @ g2 @ g3

SYM_MU = np.array([m for m in range(4) for n in range(m, 4)])
SYM_NU = np.array([n for m in range(4) for n in range(m, 4)])

# ==============================================================================
# 1. Exact D-dimensional Clifford algebra embedding & S^3 x w_perp cubature
# ==============================================================================

_CLIFF_CACHE = {}
def get_clifford(D):
    if D in _CLIFF_CACHE:
        return _CLIFF_CACHE[D]
    d_extra = D - 4
    eta_D = np.diag([1.0] + [-1.0]*(D - 1))
    if d_extra == 0:
        aux_dim = 1
        gams = [g0, g1, g2, g3]
    elif d_extra == 1:
        aux_dim = 1
        gams = [g0, g1, g2, g3, 1j*g5]
    elif d_extra in (2, 3):
        aux_dim = 2
        gams = [np.kron(g, I2) for g in (g0, g1, g2, g3)]
        extras = [np.kron(g5, 1j*sx), np.kron(g5, 1j*sy), np.kron(g5, 1j*sz)]
        gams += extras[:d_extra]
    elif d_extra in (4, 5):
        aux_dim = 4
        I4a = np.eye(4, dtype=complex)
        gams = [np.kron(g, I4a) for g in (g0, g1, g2, g3)]
        e1 = np.kron(sx, I2); e2 = np.kron(sy, I2); e3 = np.kron(sz, sx)
        e4 = np.kron(sz, sy); e5 = np.kron(sz, sz)
        extras = [np.kron(g5, 1j*e) for e in (e1, e2, e3, e4, e5)]
        gams += extras[:d_extra]
    else:
        raise ValueError(f"Unsupported D={D}")
    gu = np.array(gams)
    gd = np.einsum('mn,nab->mab', eta_D, gu)
    _CLIFF_CACHE[D] = (eta_D, gu, gd, aux_dim)
    return _CLIFF_CACHE[D]

_S3_CACHE = {}
def get_s3_cubature(max_deg):
    if max_deg in _S3_CACHE:
        return _S3_CACHE[max_deg]
    D = 4
    def gen_orbit(vals):
        k = len(vals)
        norm = np.sqrt(sum(v*v for v in vals))
        pts = []
        uniq_perms = sorted(set(permutations(vals)))
        for idxs in combinations(range(D), k):
            for p in uniq_perms:
                for signs in product([1.0, -1.0], repeat=k - 1):
                    v = np.zeros(D)
                    v[idxs[0]] = p[0] / norm
                    for j in range(1, k):
                        v[idxs[j]] = signs[j - 1] * p[j] / norm
                    pts.append(v)
        return np.array(pts)
    def sph_mom(exps):
        num = 1.0
        for e in exps:
            for j in range(1, 2*e, 2): num *= j
        den = 1.0
        for j in range(sum(exps)): den *= (D + 2*j)
        return num / den
    if max_deg <= 4:
        orbits = [(1.0,), (1.0, 1.0)]; monos = [(), (2,)]
    elif max_deg <= 6:
        orbits = [(1.0,), (1.0, 1.0), (1.0, 1.0, 1.0)]; monos = [(), (2,), (3,)]
    elif max_deg <= 8:
        orbits = [(1.0,), (1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0, 1.0), (2.0, 1.0)]
        monos = [(), (2,), (3,), (4,), (2, 2)]
    else:
        raise ValueError(max_deg)
    orb_pts = [gen_orbit(o) for o in orbits]
    M = np.zeros((len(monos), len(orbits)))
    rhs = np.zeros(len(monos))
    for i, exps in enumerate(monos):
        rhs[i] = sph_mom(exps)
        for j, pts in enumerate(orb_pts):
            if len(exps) == 0: val = 1.0
            else:
                p = np.ones(len(pts))
                for k_idx, e in enumerate(exps): p *= pts[:, k_idx]**(2*e)
                val = np.mean(p)
            M[i, j] = val
    w_orb = np.linalg.solve(M, rhs)
    all_pts = np.vstack(orb_pts)
    all_w = np.concatenate([np.full(len(pts), w / len(pts)) for pts, w in zip(orb_pts, w_orb)])
    _S3_CACHE[max_deg] = (all_pts, all_w)
    return _S3_CACHE[max_deg]

_L_CACHE = {}
def get_batched_l_grid(D, max_k):
    """Return (L_all, W_k) where:
      L_all: shape (N_tot, D) containing r=0 and +-r_m*l_hat for m=1..max_k
      W_k:   shape (max_k + 1, N_tot) such that W_k @ f(L_all) gives F_k(D) = poch(D/2, k) <N_{2k}>_{S^{D-1}}!"""
    key = (D, max_k)
    if key in _L_CACHE:
        return _L_CACHE[key]
    max_deg = 2 * max_k
    pts4, w4 = get_s3_cubature(max_deg)
    if D == 4:
        l_hats = pts4.astype(complex); l_hats[:, 0] *= -1j; w_hats = w4
    else:
        d_extra = D - 4
        # Gauss-Jacobi with n_w points integrates polynomials of degree <= 2*n_w - 1 in w = rho^2.
        # Degree in w is max_deg // 2 = max_k, so n_w = (max_k // 2) + 1 (2 for k<=3, 3 for k=4) is 100% exact!
        n_w = (max_k // 2) + 1
        z_j, wz_j = roots_jacobi(n_w, 1.0, 0.5*d_extra - 1.0)
        w_nodes = 0.5 * (1.0 + z_j); w_weights = wz_j / np.sum(wz_j)
        N4 = len(pts4)
        l_list, wt_list = [], []
        for iw in range(n_w):
            s4 = np.sqrt(1.0 - w_nodes[iw]); sp = np.sqrt(w_nodes[iw])
            arr = np.zeros((N4, D), dtype=complex)
            arr[:, :4] = s4 * pts4; arr[:, 0] *= -1j; arr[:, 4] = sp
            l_list.append(arr); wt_list.append(w_weights[iw] * w4)
        l_hats = np.vstack(l_list); w_hats = np.concatenate(wt_list)

    r_vals = np.linspace(0.0, 1.0, max_k + 1)
    V_inv = np.linalg.inv(np.vander(r_vals**2, N=max_k + 1, increasing=True))
    N_h = len(l_hats)
    # Assemble L_all: index 0 is 0; for m=1..max_k, append +r_m*l_hats and -r_m*l_hats
    L_blocks = [np.zeros((1, D), dtype=complex)]
    for m in range(1, max_k + 1):
        L_blocks.append(r_vals[m] * l_hats)
        L_blocks.append(-r_vals[m] * l_hats)
    L_all = np.vstack(L_blocks)
    N_tot = len(L_all)

    # Build weight matrix R_mat (max_k+1, N_tot) such that (R_mat @ f)[m] = avg_by_r[m]
    R_mat = np.zeros((max_k + 1, N_tot), dtype=float)
    R_mat[0, 0] = 1.0
    pos = 1
    for m in range(1, max_k + 1):
        R_mat[m, pos:pos + N_h] = 0.5 * w_hats
        R_mat[m, pos + N_h:pos + 2*N_h] = 0.5 * w_hats
        pos += 2 * N_h
    W_k = V_inv @ R_mat
    for k in range(max_k + 1):
        poch = 1.0
        for j in range(k): poch *= (0.5 * D + j)
        W_k[k] *= poch
    _L_CACHE[key] = (L_all, W_k)
    return _L_CACHE[key]

def harmonic(p):
    return sum(1.0 / j for j in range(1, p + 1))

def scalar_K_coeff(m, k):
    p = k - m + 2
    if p < 0:
        return -0.5, None, -1
    fact_m1 = 1.0 if m == 2 else 2.0
    fact_p = float(int(round(sp_gamma(p + 1))))
    c_mk = ((-1.0)**(m + p)) / (fact_m1 * fact_p)
    return c_mk, harmonic(p) - 1.0, p

def interp_D_val_and_deriv(D_list, Y_list, p_RS):
    D_arr = np.array(D_list, dtype=float)
    P_arr = np.array([((D - 1.0)**p_RS) * y for D, y in zip(D_list, Y_list)])
    V_inv = np.linalg.inv(np.vander(D_arr - 4.0, N=len(D_list), increasing=True))
    coeffs = np.tensordot(V_inv, P_arr, axes=([1], [0]))
    F4 = coeffs[0] / (3.0**p_RS)
    F4_p = coeffs[1] / (3.0**p_RS) - (p_RS / 3.0) * F4
    h_err = np.max(np.abs(coeffs[-1])) / (np.max(np.abs(P_arr)) + 1e-30)
    return F4, F4_p, h_err

# ==============================================================================
# 2. Batched Building Blocks (axis 0 = batch N)
# ==============================================================================

def apply_RS_P_tilde_on_L(GL_sf, q_batch, mD, D, eta_D, gu, lower_right=False):
    """Apply P_tilde^{r,s}(q) on the RIGHT of GL_sf (shape (N, M, D, S)) WITHOUT materializing (N, D, D, S, S)!"""
    N, M, _, S = GL_sf.shape
    IS = np.eye(S, dtype=complex)
    e_diag = np.diag(eta_D)
    q_dn = q_batch * e_diag[None, :]
    qs = (q_dn @ gu.reshape(D, S*S)).reshape(N, S, S)
    pref = -qs + mD * IS[None, :, :]
    inv_Dm1 = 1.0 / (D - 1.0)
    c_qq = -(D - 2.0) * inv_Dm1 / (mD**2)
    c_qg = -inv_Dm1 / mD

    Gp = (GL_sf.reshape(N, M*D, S) @ pref).reshape(N, M, D, S)
    Aq = np.einsum('nmrk,nr->nmk', Gp, q_batch)
    Ag = (Gp.reshape(N*M, D*S) @ gu.reshape(D*S, S)).reshape(N, M, S)

    out = Gp * e_diag[None, None, :, None]
    Cg = -inv_Dm1 * Ag + c_qg * Aq
    out += (Cg.reshape(N*M, S) @ gu.transpose(1, 0, 2).reshape(S, D*S)).reshape(N, M, D, S)
    Cq = c_qq * Aq - c_qg * Ag
    out += Cq[:, :, None, :] * q_batch[:, None, :, None]
    if lower_right:
        out *= e_diag[None, None, :, None]
    return out

def apply_RS_P_tilde_on_R(q_batch, GR_si, mD, D, eta_D, gu, lower_left=False):
    """Apply P_tilde^{r,s}(q) on the LEFT of GR_si (shape (N, D, S, M)) WITHOUT materializing (N, D, D, S, S)!"""
    N, _, S, M = GR_si.shape
    IS = np.eye(S, dtype=complex)
    e_diag = np.diag(eta_D)
    q_dn = q_batch * e_diag[None, :]
    qs = (q_dn @ gu.reshape(D, S*S)).reshape(N, S, S)
    pref = -qs + mD * IS[None, :, :]
    inv_Dm1 = 1.0 / (D - 1.0)
    c_qq = -(D - 2.0) * inv_Dm1 / (mD**2)
    c_qg = -inv_Dm1 / mD

    Bq = np.einsum('ns,nslm->nlm', q_batch, GR_si)
    gu_left = gu.transpose(1, 0, 2).reshape(S, D*S)
    Bg = (gu_left @ GR_si.reshape(N, D*S, M)).reshape(N, S, M)

    tmp = GR_si * e_diag[None, :, None, None]
    Dg = -inv_Dm1 * Bg - c_qg * Bq
    tmp += (gu.reshape(D*S, S) @ Dg).reshape(N, D, S, M)
    Dq = c_qq * Bq + c_qg * Bg
    tmp += q_batch[:, :, None, None] * Dq[:, None, :, :]

    out = (pref @ tmp.transpose(0, 2, 1, 3).reshape(N, S, D*M)).reshape(N, S, D, M).transpose(0, 2, 1, 3)
    if lower_left:
        out *= e_diag[None, :, None, None]
    return out

def batch_Gamma_L(k_batch, D, eta_D, gu):
    """k_batch: (N, D) -> Gamma_L^{ap, r}(k) with r ALREADY LOWERED by eta_D, shape (N, 4, D, S, S)."""
    e_diag = np.diag(eta_D)
    k_dn = k_batch * e_diag[None, :]
    ks = np.einsum('nr,rij->nij', k_dn, gu)  # (N, S, S)
    e4D_low = np.eye(4, D)  # eta^{ap, r} * eta_{r, r} = delta^{ap}_r!
    gu_low = gu * e_diag[:, None, None]
    out = np.einsum('ar,nij->narij', e4D_low, ks) - np.einsum('na,rij->narij', k_batch[:, :4], gu_low)
    return out

def batch_Gamma_R(k_batch, D, eta_D, gu):
    """k_batch: (N, D) -> Gamma_R^{s, a}(k) with s ALREADY LOWERED by eta_D, shape (N, D, 4, S, S)."""
    e_diag = np.diag(eta_D)
    k_dn = k_batch * e_diag[None, :]
    ks = np.einsum('nr,rij->nij', k_dn, gu)
    eD4_low = np.eye(D, 4)
    gu_low = gu * e_diag[:, None, None]
    out = np.einsum('sa,nij->nsaij', eD4_low, ks) - np.einsum('sij,na->nsaij', gu_low, k_batch[:, :4])
    return out

def batch_C_contact_L(k_batch, D, eta_D, gu):
    """k_batch: (N, D) -> C_L^{ap, r; p}(k) with r LOWERED and p=0..9 symmetric (m,n), shape (N, 4, D, 10, S, S)."""
    N = k_batch.shape[0]; S = gu.shape[1]
    e_diag = np.diag(eta_D)
    k_dn = k_batch * e_diag[None, :]
    ks = np.einsum('nr,rij->nij', k_dn, gu)  # (N, S, S)
    e44 = eta_D[:4, :4]; e4D = eta_D[:4, :]; eD4 = eta_D[:, :4]
    g4 = gu[:4]; k4 = k_batch[:, :4]
    g4ks = np.einsum('mik,nkj->nmij', g4, ks)
    g4ksgD = np.einsum('nmik,rkj->nmrij', g4ks, gu)
    C = np.zeros((N, 4, D, 4, 4, S, S), dtype=complex)
    C += -np.einsum('am,rq,nij->narmqij', e44, eD4, ks)
    C += -0.5 * np.einsum('ar,nm,qij->narmqij', e4D, k4, g4)
    C += +np.einsum('am,nq,rij->narmqij', e44, k4, gu)
    C += +0.5 * np.einsum('na,qij,rm->narmqij', k4, g4, eD4)
    C += +0.5 * np.einsum('am,qij,nr->narmqij', e44, g4, k_batch)
    C += -0.5 * np.einsum('am,nqrij->narmqij', e44, g4ksgD)
    C += +0.5 * np.einsum('mq,ar,nij->narmqij', e44, e4D, ks)
    C += -0.5 * np.einsum('mq,na,rij->narmqij', e44, k4, gu)
    C_sym = C + np.swapaxes(C, 3, 4)
    C_p = C_sym[:, :, :, SYM_MU, SYM_NU, :, :]
    return C_p * e_diag[None, None, :, None, None, None]

def batch_C_contact_R(k_batch, D, eta_D, gu):
    """k_batch: (N, D) -> C_R^{s, a; p}(k) with s LOWERED and p=0..9 symmetric (m,n), shape (N, D, 4, 10, S, S)."""
    N = k_batch.shape[0]; S = gu.shape[1]
    e_diag = np.diag(eta_D)
    k_dn = k_batch * e_diag[None, :]
    ks = np.einsum('nr,rij->nij', k_dn, gu)
    e44 = eta_D[:4, :4]; eD4 = eta_D[:, :4]
    g4 = gu[:4]; k4 = k_batch[:, :4]
    gDks = np.einsum('sik,nkj->nsij', gu, ks)
    gDksg4 = np.einsum('nsik,qkj->nsqij', gDks, g4)
    C = np.zeros((N, D, 4, 4, 4, S, S), dtype=complex)
    C += -np.einsum('sm,aq,nij->nsamqij', eD4, e44, ks)
    C += -0.5 * np.einsum('sa,nm,qij->nsamqij', eD4, k4, g4)
    C += +np.einsum('sij,nq,am->nsamqij', gu, k4, e44)
    C += +0.5 * np.einsum('ns,qij,am->nsamqij', k_batch, g4, e44)
    C += +0.5 * np.einsum('sm,qij,na->nsamqij', eD4, g4, k4)
    C += -0.5 * np.einsum('nsqij,am->nsamqij', gDksg4, e44)
    C += +0.5 * np.einsum('mq,sa,nij->nsamqij', e44, eD4, ks)
    C += -0.5 * np.einsum('mq,sij,na->nsamqij', e44, gu, k4)
    C_sym = C + np.swapaxes(C, 3, 4)
    C_p = C_sym[:, :, :, SYM_MU, SYM_NU, :, :]
    return C_p * e_diag[None, :, None, None, None, None]

def build_V_Delta_tilde_sym(Q, D_vec, mD, D, eta_D, gu, include_const=True):
    """Build gamma_5 V_Delta^{r2, r3; p}(Q, D_vec, mD) gamma_5 at p=0..9 symmetric (m, n),
    with r2 and r3 BOTH UPPER (shape (D, D, 10, S, S)).
    If include_const=False, returns ONLY the part linear in Q (sets D_vec=0, mD=0)."""
    S = gu.shape[1]; IS = np.eye(S, dtype=complex)
    g = -gu
    Q_dn = eta_D @ Q
    Qs = np.einsum('r,rij->ij', Q_dn, g)
    eD4 = eta_D[:, :4]; e44 = eta_D[:4, :4]; g4 = g[:4]; Q4 = Q[:4]

    gg_D4 = np.einsum('aik,mkj->amij', g, g4)
    gg_4D = np.einsum('mik,akj->maij', g4, g)
    gg_DD = np.einsum('aik,bkj->abij', g, g)
    gQs_D = np.einsum('aik,kj->aij', g, Qs)
    g4Qs = np.einsum('mik,kj->mij', g4, Qs)
    g4QsgD = np.einsum('nik,bkj->nbij', g4Qs, g)
    gDg4gD = np.einsum('anik,bkj->abnij', gg_D4, g)
    gDQsg4 = np.einsum('aik,nkj->anij', gQs_D, g4)
    gQsg = np.einsum('aik,bkj->abij', gQs_D, g)

    V = np.zeros((D, D, 4, 4, S, S), dtype=complex)
    V += np.einsum('am,bn,ij->abmnij', eD4, eD4, -Qs)
    V += np.einsum('aij,m,bn->abmnij', g, Q4, eD4)
    V += np.einsum('am,n,bij->abmnij', eD4, Q4, g)
    V += -0.5 * np.einsum('ab,mij,n->abmnij', eta_D, g4, Q4)
    V += +0.5 * np.einsum('am,nij,b->abmnij', eD4, g4, Q)
    V += +0.5 * np.einsum('a,nij,bm->abmnij', Q, g4, eD4)
    V += -0.5 * np.einsum('am,nbij->abmnij', eD4, g4QsgD)
    V += -0.5 * np.einsum('abnij,m->abmnij', gDg4gD, Q4)
    V += -0.5 * np.einsum('anij,bm->abmnij', gDQsg4, eD4)
    L_Q = (np.einsum('ab,ij->abij', eta_D, Qs)
           - np.einsum('aij,b->abij', g, Q) - np.einsum('a,bij->abij', Q, g) + gQsg)
    V += 0.5 * np.einsum('mn,abij->abmnij', e44, L_Q)

    if include_const:
        D4 = D_vec[:4]
        V += np.einsum('am,bn,ij->abmnij', eD4, eD4, mD * IS)
        V += -0.25 * np.einsum('mij,a,bn->abmnij', g4, D_vec, eD4)
        V += +0.25 * np.einsum('mij,b,an->abmnij', g4, D_vec, eD4)
        V += -0.25 * np.einsum('m,an,bij->abmnij', D4, eD4, g)
        V += +0.25 * np.einsum('m,bn,aij->abmnij', D4, eD4, g)
        V += -0.25 * np.einsum('mn,b,aij->abmnij', e44, D_vec, g)
        V += +0.25 * np.einsum('mn,a,bij->abmnij', e44, D_vec, g)
        V += -0.5 * mD * np.einsum('am,nbij->abmnij', eD4, gg_4D)
        V += -0.5 * mD * np.einsum('anij,bm->abmnij', gg_D4, eD4)
        L_m = -mD * np.einsum('ab,ij->abij', eta_D, IS) + mD * gg_DD
        V += 0.5 * np.einsum('mn,abij->abmnij', e44, L_m)

    V_sym = V + np.swapaxes(V, 2, 3)
    return V_sym[:, :, SYM_MU, SYM_NU, :, :]

_WGRAD_CACHE = {}
def get_W_grad_5(D):
    """Precompute dV_Delta_tilde / dQ_lam for lam in 0..min(D,5)-1 (since Q and l only use axes 0..4!).
    Returns shape (n_lam, D*S, D*S, 10) reshaped for fast matrix dot!
    Specifically, W_grad[lam, r2, k, r3, l, p] -> shape (n_lam, D*S*D*S, 10)."""
    if D in _WGRAD_CACHE:
        return _WGRAD_CACHE[D]
    eta_D, gu, _, _ = get_clifford(D)
    S = gu.shape[1]
    n_lam = min(D, 5)
    Wg = np.zeros((n_lam, D*S*D*S, 10), dtype=complex)
    zD = np.zeros(D, dtype=complex)
    for lam in range(n_lam):
        e_lam = np.zeros(D, dtype=complex); e_lam[lam] = 1.0
        V_p = build_V_Delta_tilde_sym(e_lam, zD, 0.0, D, eta_D, gu, include_const=False)  # (D, D, 10, S, S)
        # Reorder to (r2, k, r3, l, p) -> (D*S*D*S, 10)
        Wg[lam] = V_p.transpose(0, 3, 1, 4, 2).reshape(D*S*D*S, 10)
    _WGRAD_CACHE[D] = Wg
    return Wg

# ==============================================================================
# 3. Fast Spinor Projector returning UBF, UI, A_pinv directly
# ==============================================================================

def build_fast_projector(q_val, m):
    E = np.sqrt(m**2 + q_val**2 / 4.0)
    pi_v = np.array([E, 0.0, 0.0, -q_val/2.0], dtype=complex)
    pf_v = np.array([E, 0.0, 0.0, +q_val/2.0], dtype=complex)
    P = 0.5 * (pi_v + pf_v); D_vec = pf_v - pi_v; t = dot(D_vec, D_vec)

    sigD = np.einsum('nrab,r->nab', sig_up, eta @ D_vec)
    PsigD = np.einsum('m,nab->mnab', P, sigD) + np.einsum('n,mab->mnab', P, sigD)
    PP = np.outer(P, P) / m; DD_t = (np.outer(D_vec, D_vec) - eta * t) / (4.0 * m); DaDa = -np.outer(D_vec, D_vec) / (2.0 * m**2)

    B = np.zeros((10, 4, 4, 4, 4, 4, 4), dtype=complex)
    B[0] = -np.einsum('ab,mn,ij->abmnij', eta, PP, I4)
    B[1] = -np.einsum('ab,mn,ij->abmnij', DaDa, PP, I4)
    B[2] = -np.einsum('ab,mn,ij->abmnij', eta, DD_t, I4)
    B[3] = -np.einsum('ab,mn,ij->abmnij', DaDa, DD_t, I4)
    B[4] = -np.einsum('ab,mn,ij->abmnij', eta, m*eta, I4)
    B[5] = -np.einsum('ab,mn,ij->abmnij', DaDa, m*eta, I4)
    B[6] = -(0.5j / m) * np.einsum('ab,mnij->abmnij', eta, PsigD)
    B[7] = -(0.5j / m) * np.einsum('ab,mnij->abmnij', DaDa, PsigD)
    T5 = (np.einsum('bm,n,a->abmn', eta, D_vec, D_vec) + np.einsum('bn,m,a->abmn', eta, D_vec, D_vec)
          + np.einsum('am,n,b->abmn', eta, D_vec, D_vec) + np.einsum('an,m,b->abmn', eta, D_vec, D_vec)
          - 2.0 * np.einsum('mn,b,a->abmn', eta, D_vec, D_vec)
          - t * (np.einsum('bm,na->abmn', eta, eta) + np.einsum('bn,ma->abmn', eta, eta)))
    B[8] = (1.0 / m) * np.einsum('abmn,ij->abmnij', T5, I4)
    B[9] = -m * np.einsum('abmn,ij->abmnij',
                          np.einsum('ma,nb->abmn', eta, eta) + np.einsum('na,mb->abmn', eta, eta), I4)

    s_vals = [3, 1, -1, -3]
    UI = np.array([eta @ rs_u(pi_v, s, m) for s in s_vals])       # (4, 4, 4): (si, a, j4)
    UBF = np.array([eta @ rs_ubar(pf_v, s, m) for s in s_vals])   # (4, 4, 4): (sf, ap, i4)
    M_B = np.einsum('fai,kabmnij,sbj->fsmnk', UBF, B, UI, optimize=True)
    A_mat = M_B[:, :, SYM_MU, SYM_NU, :].reshape(160, 10)
    col_norms = np.linalg.norm(A_mat, axis=0)
    A_pinv = np.linalg.pinv(A_mat / col_norms, rcond=1e-14) / col_norms[:, None]
    return pi_v, pf_v, P, D_vec, t, UBF, UI, A_pinv

# ==============================================================================
# 4. Batched Self-Energy Sigma_{pi Delta}(p)
# ==============================================================================

def eval_self_energy_piD_exact(p_sq, mD_ext, mD_int, M, mu, check_D=False):
    eps_p = np.array([0.0, -1.0, -1j, 0.0], dtype=complex) / np.sqrt(2.0)
    eps_c = np.array([0.0, -1.0, +1j, 0.0], dtype=complex) / np.sqrt(2.0)

    def compute_S1_S6_at_psq(psq_val):
        E = np.sqrt(complex(psq_val))
        p4 = np.array([E, 0.0, 0.0, 0.0], dtype=complex)
        A_c = psq_val; B_c = mD_int**2 - M**2 - psq_val; C_c = M**2
        _, log_m = analytic_u_integrals(A_c, B_c, C_c, mu, max_m=12)

        D_u = 5
        u_nodes = np.linspace(0.0, 1.0, D_u + 1)
        V_u_inv = np.linalg.inv(np.vander(u_nodes, N=D_u + 1, increasing=True))
        D_list = [4, 5, 6]  # Exact deg<=2 verified to 7.8e-15!
        F_by_D = []
        for D in D_list:
            eta_D, gu, _, aux = get_clifford(D)
            S = gu.shape[1]
            L_all, W_k = get_batched_l_grid(D, max_k=2)
            pD = np.zeros(D, dtype=complex); pD[:4] = p4
            F_u = np.zeros((3, D_u + 1, 2), dtype=complex)
            for iu, u in enumerate(u_nodes):
                k_b = u * pD[None, :] + L_all
                q_b = (1.0 - u) * pD[None, :] - L_all
                GL = batch_Gamma_L(k_b, D, eta_D, gu)       # (N, 4, D, S, S)
                GR = batch_Gamma_R(k_b, D, eta_D, gu)       # (N, D, 4, S, S)
                GL_e = np.einsum('a,narij->nrij', eps_c, GL).transpose(0, 2, 1, 3)  # (N, S, D, S)
                GR_e = np.einsum('nsaij,a->nsij', GR, eps_p)  # (N, D, S, S)
                tmp = apply_RS_P_tilde_on_L(GL_e, q_b, mD_int, D, eta_D, gu)  # (N, S, D, S)
                M_SS = np.einsum('nisl,nslj->nij', tmp, GR_e)
                M4 = M_SS.reshape(-1, 4, aux, 4, aux)
                M4 = np.einsum('naibi->nab', M4) / aux
                M11 = M4[:, 0, 0]; M22 = -M4[:, 2, 2]
                vals = np.stack([0.5*(M22 - M11), -0.5*(M11 + M22)/E], axis=1)  # (N, 2)
                F_u[:, iu, :] = W_k @ vals
            F_by_D.append(F_u)

        F4, F4_p, h_err = interp_D_val_and_deriv(D_list, F_by_D, p_RS=1)
        pref_sign = +5.0 / 12.0
        S_pole = np.zeros(2, dtype=complex); S_fin = np.zeros(2, dtype=complex)
        m_u = np.arange(0, D_u + 1)
        for k in range(3):
            c_mk, hm1, p_pow = scalar_K_coeff(2, k)
            c4 = V_u_inv @ F4[k]; c4p = V_u_inv @ F4_p[k]
            df_c = np.array([1.0], dtype=complex)
            base = np.array([C_c, B_c, A_c], dtype=complex)
            for _ in range(p_pow): df_c = np.convolve(df_c, base)
            w_p = np.zeros(D_u + 1, dtype=complex); w_l = np.zeros(D_u + 1, dtype=complex)
            for j, dj in enumerate(df_c):
                w_p += dj / (m_u + j + 1.0); w_l += dj * log_m[m_u + j]
            S_pole += pref_sign * c_mk * (w_p @ c4)
            S_fin += pref_sign * c_mk * (hm1 * (w_p @ c4) - (w_l @ c4) - 2.0 * (w_p @ c4p))
        return S_pole, S_fin

    Sp0, Sf0 = compute_S1_S6_at_psq(p_sq)
    h = 1e-5 * abs(p_sq)
    Sp_p, Sf_p = compute_S1_S6_at_psq(p_sq + h)
    Sp_m, Sf_m = compute_S1_S6_at_psq(p_sq - h)
    dSp = (Sp_p - Sp_m) / (2.0 * h); dSf = (Sf_p - Sf_m) / (2.0 * h)

    dm_p = Sp0[0] + mD_ext * Sp0[1]; dm_f = Sf0[0] + mD_ext * Sf0[1]
    dZ_p = Sp0[1] + 2.0 * mD_ext * (dSp[0] + mD_ext * dSp[1])
    dZ_f = Sf0[1] + 2.0 * mD_ext * (dSf[0] + mD_ext * dSf[1])
    return (dm_p, dm_f), (dZ_p, dZ_f)

# ==============================================================================
# 5. Fast Batched Class 2 (pi-Delta): Diagrams (e), (f), (g), (h) + WFR/mct
# ==============================================================================

def compute_piD_exact(q_val, mD, M, mu, n_v=12, check_D=False):
    pi_v, pf_v, P, D_vec, t, UBF, UI, A_pinv = build_fast_projector(q_val, mD)

    # Tree and mass-counterterm GFFs
    V_tree_p = build_V_Delta_tilde_sym(P, D_vec, mD, 4, eta, -gam_up, include_const=True)  # (4,4,10,4,4)
    M_tr = np.einsum('fai,abpij,sbj->fsp', UBF, V_tree_p, UI, optimize=True).reshape(160)
    ff_tree = A_pinv @ M_tr

    V_mct = np.zeros((4, 4, 4, 4, 4, 4), dtype=complex)
    for ap in range(4):
        for a in range(4):
            for mi in range(4):
                for ni in range(4):
                    V_mct[ap, a, mi, ni] = -(eta[ap, mi]*eta[a, ni] - 0.5*eta[mi, ni]*eta[ap, a]) * I4
    V_mct_sym = (V_mct + np.swapaxes(V_mct, 2, 3))[:, :, SYM_MU, SYM_NU, :, :]
    ff_mct_unit = A_pinv @ np.einsum('fai,abpij,sbj->fsp', UBF, V_mct_sym, UI, optimize=True).reshape(160)

    (dm_p, dm_f), (dZ_p, dZ_f) = eval_self_energy_piD_exact(mD**2, mD, mD, M, mu, check_D=check_D)
    wfr_p = dZ_p * ff_tree + dm_p * ff_mct_unit
    wfr_f = dZ_f * ff_tree + dm_f * ff_mct_unit

    def integrate_u_layer(F4_u, F4p_u, V_u_inv, A_c, B_c, C_c, inv_m, log_m, m_denom, max_k, prefac):
        n_u = F4_u.shape[1]
        m_u = np.arange(0, n_u)
        u_shift = 1 if m_denom == 3 else 0
        out_p = np.zeros(10, dtype=complex); out_f = np.zeros(10, dtype=complex)
        for k in range(max_k + 1):
            c_mk, hm1, p_pow = scalar_K_coeff(m_denom, k)
            c4 = V_u_inv @ F4_u[k]
            if p_pow < 0:
                out_f += prefac * c_mk * (inv_m[m_u + u_shift] @ c4)
            else:
                c4p = V_u_inv @ F4p_u[k]
                df_c = np.array([1.0], dtype=complex)
                base = np.array([C_c, B_c, A_c], dtype=complex)
                for _ in range(p_pow): df_c = np.convolve(df_c, base)
                w_p = np.zeros(n_u, dtype=complex); w_l = np.zeros(n_u, dtype=complex)
                for j, dj in enumerate(df_c):
                    idx = m_u + u_shift + j
                    w_p += dj / (idx + 1.0); w_l += dj * log_m[idx]
                out_p += prefac * c_mk * (w_p @ c4)
                out_f += prefac * c_mk * (hm1 * (w_p @ c4) - (w_l @ c4) - 2.0 * (w_p @ c4p))
        return out_p, out_f

    # ------------------------------------------------------------------
    # Diagrams (g) and (h): m=2, max_k=2, p_RS=1 (exact deg<=2 in D -> [4,5,6])
    # ------------------------------------------------------------------
    A_gh = mD**2; B_gh = -M**2; C_gh = M**2
    inv_gh, log_gh = analytic_u_integrals(A_gh, B_gh, C_gh, mu, max_m=12)
    D_u_gh = 5
    u_gh = np.linspace(0.0, 1.0, D_u_gh + 1)
    V_u_gh = np.linalg.inv(np.vander(u_gh, N=D_u_gh + 1, increasing=True))
    D_list_gh = [4, 5, 6]
    Fg_by_D, Fh_by_D = [], []
    for D in D_list_gh:
        eta_D, gu, _, aux = get_clifford(D); S = gu.shape[1]
        L_all, W_k = get_batched_l_grid(D, max_k=2)
        piD = np.zeros(D, dtype=complex); piD[:4] = pi_v
        pfD = np.zeros(D, dtype=complex); pfD[:4] = pf_v
        Fg_u = np.zeros((3, D_u_gh + 1, 10), dtype=complex)
        Fh_u = np.zeros((3, D_u_gh + 1, 10), dtype=complex)
        for iu, u in enumerate(u_gh):
            # Diagram (g)
            kg = u * piD[None, :] + L_all; qg = (1.0 - u) * piD[None, :] - L_all
            CL = batch_C_contact_L(kg, D, eta_D, gu)       # (N, 4, D, 10, S, S)
            GR = batch_Gamma_R(kg, D, eta_D, gu)           # (N, D, 4, S, S)
            CL_sf = np.einsum('fai,narpixk->nfxrpk', UBF, CL.reshape(-1, 4, D, 10, 4, aux, S))
            GR_si = np.einsum('nsaljx,taj->nsltx', GR.reshape(-1, D, 4, S, 4, aux), UI).reshape(-1, D, S, 4*aux)
            R_g = apply_RS_P_tilde_on_R(qg, GR_si, mD, D, eta_D, gu).reshape(-1, D, S, 4, aux)
            M_g = np.einsum('nfxrpk,nrktx->nftp', CL_sf, R_g) / aux
            Mk_g = np.tensordot(W_k, M_g, axes=([1], [0])).reshape(3, 160)
            Fg_u[:, iu, :] = Mk_g @ A_pinv.T

            # Diagram (h)
            kh = u * pfD[None, :] + L_all; qh = (1.0 - u) * pfD[None, :] - L_all
            GL = batch_Gamma_L(kh, D, eta_D, gu)
            CR = batch_C_contact_R(kh, D, eta_D, gu)       # (N, D, 4, 10, S, S)
            GL_sf = np.einsum('fai,narixk->nfxrk', UBF, GL.reshape(-1, 4, D, 4, aux, S)).reshape(-1, 4*aux, D, S)
            L_h = apply_RS_P_tilde_on_L(GL_sf, qh, mD, D, eta_D, gu).reshape(-1, 4, aux, D, S)
            CR_si = np.einsum('nsapljx,taj->nstplx', CR.reshape(-1, D, 4, 10, S, 4, aux), UI)
            M_h = np.einsum('nfxsl,nstplx->nftp', L_h, CR_si) / aux
            Mk_h = np.tensordot(W_k, M_h, axes=([1], [0])).reshape(3, 160)
            Fh_u[:, iu, :] = Mk_h @ A_pinv.T
        Fg_by_D.append(Fg_u); Fh_by_D.append(Fh_u)
    Fg4, Fg4p, _ = interp_D_val_and_deriv(D_list_gh, Fg_by_D, p_RS=1)
    Fh4, Fh4p, _ = interp_D_val_and_deriv(D_list_gh, Fh_by_D, p_RS=1)
    ff_g_p, ff_g_f = integrate_u_layer(Fg4, Fg4p, V_u_gh, A_gh, B_gh, C_gh, inv_gh, log_gh, 2, 2, -5.0/12.0)
    ff_h_p, ff_h_f = integrate_u_layer(Fh4, Fh4p, V_u_gh, A_gh, B_gh, C_gh, inv_gh, log_gh, 2, 2, -5.0/12.0)

    # ------------------------------------------------------------------
    # Diagram (e): pion EMT, m=3, max_k=3, p_RS=1
    # ------------------------------------------------------------------
    D_u_e = 7
    u_e = np.linspace(0.0, 1.0, D_u_e + 1)
    V_u_e = np.linalg.inv(np.vander(u_e, N=D_u_e + 1, increasing=True))
    # Use v <-> 1-v symmetry (even integrand!) -> half-interval [0, 0.5] with weights summing to 1.0!
    n_v_half = max(4, (n_v + 1) // 2)
    gv, gwv = leggauss(n_v_half); gv = 0.25*(gv + 1.0); gwv = 0.5*gwv
    n_v_rat_e = 3  # half-interval 3 pts = exact for deg <= 11 even poly in (v - 0.5)!
    gv_re, gwv_re = leggauss(n_v_rat_e); gv_re = 0.25*(gv_re + 1.0); gwv_re = 0.5*gwv_re

    def eval_e_Fk_at_D(v, D):
        eta_D, gu, _, aux = get_clifford(D); S = gu.shape[1]
        e_diag = np.diag(eta_D)
        L_all, W_k = get_batched_l_grid(D, max_k=3)
        PD = np.zeros(D, dtype=complex); PD[:4] = P
        DD = np.zeros(D, dtype=complex); DD[:4] = D_vec
        e44_p = eta_D[SYM_MU, SYM_NU]
        Fe_u = np.zeros((4, D_u_e + 1, 10), dtype=complex)
        for iu, u in enumerate(u_e):
            x = u*(1.0 - v); y = u*v
            Q_c = (1.0 - u)*PD + 0.5*(x - y)*DD
            k1 = (Q_c - 0.5*DD)[None, :] + L_all
            k2 = (Q_c + 0.5*DD)[None, :] + L_all
            q = (PD - Q_c)[None, :] - L_all
            k1_dot_k2 = np.sum(k1 * (k2 * e_diag[None, :]), axis=1)
            W_p = (k1[:, SYM_MU] * k2[:, SYM_NU] + k2[:, SYM_MU] * k1[:, SYM_NU]
                   - e44_p[None, :] * (k1_dot_k2 - M**2)[:, None])  # (N, 10)
            GL = batch_Gamma_L(k2, D, eta_D, gu)
            GR = batch_Gamma_R(k1, D, eta_D, gu)
            GL_sf = np.einsum('fai,narixk->nfxrk', UBF, GL.reshape(-1, 4, D, 4, aux, S)).reshape(-1, 4*aux, D, S)
            GR_si = np.einsum('nsaljx,taj->nstlx', GR.reshape(-1, D, 4, S, 4, aux), UI)
            tmp = apply_RS_P_tilde_on_L(GL_sf, q, mD, D, eta_D, gu).reshape(-1, 4, aux, D, S)
            M_ft = np.einsum('nfxsl,nstlx->nft', tmp, GR_si) / aux
            M_ftp = M_ft[:, :, :, None] * W_p[:, None, None, :]
            Mk = np.tensordot(W_k, M_ftp, axes=([1], [0])).reshape(4, 160)
            Fe_u[:, iu, :] = Mk @ A_pinv.T
        return Fe_u

    ff_e_p = np.zeros(10, dtype=complex); ff_e_f = np.zeros(10, dtype=complex)
    for iv in range(len(gv)):
        v = gv[iv]; wv = gwv[iv]
        Ae = mD**2 - v*(1.0 - v)*t; Be = M**2 - 2.0*mD**2; Ce = mD**2
        inv_e, log_e = analytic_u_integrals(Ae, Be, Ce, mu, max_m=D_u_e + 10)
        Fe4 = eval_e_Fk_at_D(v, 4)
        ep, ef = integrate_u_layer(Fe4, np.zeros_like(Fe4), V_u_e, Ae, Be, Ce, inv_e, log_e, 3, 3, -2.0*(5.0/12.0)*wv)
        ff_e_p += ep; ff_e_f += ef

    # Collapsed D-derivative for Diagram (e): exact deg in u is 6 -> 4 GL pts, even deg in v is 6 -> 2 half-interval pts!
    gu_e, gwu_e = leggauss(4); gu_e = 0.5*(gu_e + 1.0); gwu_e = 0.5*gwu_e
    gv_re, gwv_re = leggauss(2); gv_re = 0.25*(gv_re + 1.0); gwv_re = 0.5*gwv_re
    c_3k_e = np.array([scalar_K_coeff(3, k)[0] for k in range(1, 4)])
    D_list_e = [4, 5, 6, 7, 8]
    Se_by_D = []
    for D in D_list_e:
        eta_D, gu, _, aux = get_clifford(D); S = gu.shape[1]
        e_diag = np.diag(eta_D); e44_p = eta_D[SYM_MU, SYM_NU]
        L_all, W_k = get_batched_l_grid(D, max_k=3)
        PD = np.zeros(D, dtype=complex); PD[:4] = P
        DD = np.zeros(D, dtype=complex); DD[:4] = D_vec
        acc_e = np.zeros(10, dtype=complex)
        for v, wv in zip(gv_re, gwv_re):
            Ae = mD**2 - v*(1.0 - v)*t; Be = M**2 - 2.0*mD**2; Ce = mD**2
            for u, wu in zip(gu_e, gwu_e):
                DFe = Ae*u**2 + Be*u + Ce
                w_comb = (c_3k_e[0]*W_k[1] + c_3k_e[1]*DFe*W_k[2] + c_3k_e[2]*(DFe**2)*W_k[3]) * (u*wu*wv)
                x = u*(1.0 - v); y = u*v
                Q_c = (1.0 - u)*PD + 0.5*(x - y)*DD
                k1 = (Q_c - 0.5*DD)[None, :] + L_all; k2 = (Q_c + 0.5*DD)[None, :] + L_all; q = (PD - Q_c)[None, :] - L_all
                k1_dot_k2 = np.sum(k1 * (k2 * e_diag[None, :]), axis=1)
                W_p = (k1[:, SYM_MU] * k2[:, SYM_NU] + k2[:, SYM_MU] * k1[:, SYM_NU]
                       - e44_p[None, :] * (k1_dot_k2 - M**2)[:, None])
                GL = batch_Gamma_L(k2, D, eta_D, gu)
                GR = batch_Gamma_R(k1, D, eta_D, gu)
                GL_sf = np.einsum('fai,narixk->nfxrk', UBF, GL.reshape(-1, 4, D, 4, aux, S)).reshape(-1, 4*aux, D, S)
                GR_si = np.einsum('nsaljx,taj->nstlx', GR.reshape(-1, D, 4, S, 4, aux), UI)
                tmp = apply_RS_P_tilde_on_L(GL_sf, q, mD, D, eta_D, gu).reshape(-1, 4, aux, D, S)
                M_ft = np.einsum('nfxsl,nstlx->nft', tmp, GR_si) / aux
                acc_e += A_pinv @ (w_comb @ (M_ft[:, :, :, None] * W_p[:, None, None, :]).reshape(len(L_all), 160))
        Se_by_D.append(acc_e)
    _, Se4p_tot, he = interp_D_val_and_deriv(D_list_e, Se_by_D, p_RS=1)
    ff_e_f += (-2.0*(5.0/12.0)) * (-2.0 * Se4p_tot)
    if check_D:
        print(f"  [Diag e] highest D-poly coeff ratio (D={D_list_e}) = {he:.2e}")

    # ------------------------------------------------------------------
    # Diagram (f): internal Delta EMT, m=3, max_k=4, p_RS=2
    # Ultra-fast ZGEMM contraction using VD(Q) = VD_base + sum_{lam<5} Q_lam * W_grad[lam]!
    # ------------------------------------------------------------------
    D_u_f = 9
    u_f = np.linspace(0.0, 1.0, D_u_f + 1)
    V_u_f = np.linalg.inv(np.vander(u_f, N=D_u_f + 1, increasing=True))
    n_v_rat_f = 2  # half-interval 2 pts = exact for deg <= 6 even poly in (v - 0.5)!
    gv_rf, gwv_rf = leggauss(n_v_rat_f); gv_rf = 0.25*(gv_rf + 1.0); gwv_rf = 0.5*gwv_rf

    # Precompute VD_base(D) for each D used
    VD_base_cache = {}
    def get_VD_base(D):
        if D not in VD_base_cache:
            eta_D, gu, _, _ = get_clifford(D); S = gu.shape[1]
            DD = np.zeros(D, dtype=complex); DD[:4] = D_vec
            Vb = build_V_Delta_tilde_sym(np.zeros(D, dtype=complex), DD, mD, D, eta_D, gu, include_const=True)
            VD_base_cache[D] = Vb.transpose(0, 3, 1, 4, 2).reshape(D*S*D*S, 10)
        return VD_base_cache[D]

    def eval_f_Fk_at_D(v, D, k_list=None):
        """Evaluate F_k(D) for Diagram (f). If k_list is given, only compute those k in W_k."""
        eta_D, gu, _, aux = get_clifford(D); S = gu.shape[1]
        e_diag = np.diag(eta_D)
        L_all, W_k = get_batched_l_grid(D, max_k=4)
        N_tot = len(L_all)
        piD = np.zeros(D, dtype=complex); piD[:4] = pi_v
        pfD = np.zeros(D, dtype=complex); pfD[:4] = pf_v
        PD = np.zeros(D, dtype=complex); PD[:4] = P
        DD = np.zeros(D, dtype=complex); DD[:4] = D_vec
        VD_base = get_VD_base(D)       # (DS*DS, 10)
        W_grad = get_W_grad_5(D)       # (n_lam, DS*DS, 10)
        n_lam = W_grad.shape[0]
        ks = range(5) if k_list is None else k_list
        Ff_u = np.zeros((5, D_u_f + 1, 10), dtype=complex)

        for iu, u in enumerate(u_f):
            x = u*(1.0 - v); y = u*v
            Q_c = u*PD + 0.5*(y - x)*DD
            Q1_c = piD - Q_c; Q2_c = pfD - Q_c
            Q_mid_0 = 0.5 * (Q1_c + Q2_c)  # only first 4 comps nonzero!

            k_b = Q_c[None, :] + L_all
            q1_b = Q1_c[None, :] - L_all
            q2_b = Q2_c[None, :] - L_all

            GL = batch_Gamma_L(k_b, D, eta_D, gu)
            GR = batch_Gamma_R(k_b, D, eta_D, gu)
            GL_sf = np.einsum('fai,narixk->nfxrk', UBF, GL.reshape(N_tot, 4, D, 4, aux, S)).reshape(N_tot, 4*aux, D, S)
            L_mat = apply_RS_P_tilde_on_L(GL_sf, q2_b, mD, D, eta_D, gu, lower_right=True).reshape(N_tot, 4, aux, D, S)
            GR_si = np.einsum('nsaljx,taj->nsltx', GR.reshape(N_tot, D, 4, S, 4, aux), UI).reshape(N_tot, D, S, 4*aux)
            R_mat = apply_RS_P_tilde_on_R(q1_b, GR_si, mD, D, eta_D, gu, lower_left=True).reshape(N_tot, D, S, 4, aux)

            # Reshape for ultra-fast BLAS ZGEMM:
            L_flat = L_mat.transpose(1, 3, 4, 0, 2).reshape(4 * D * S, N_tot * aux)
            R_flat = R_mat.transpose(0, 4, 3, 1, 2).reshape(N_tot * aux, 4 * D * S)

            # For each k in ks, form T_0 and T_Q via BLAS matmul!
            # Notice VD_const = VD_base + sum_{lam<4} Q_mid_0[lam] * W_grad[lam]
            VD_const = VD_base.copy()
            for lam in range(4):
                if abs(Q_mid_0[lam]) > 0:
                    VD_const += Q_mid_0[lam] * W_grad[lam]

            for k_idx in ks:
                wk = W_k[k_idx]  # (N_tot,)
                wk_rep = np.repeat(wk, aux) / aux  # (N_tot * aux,)
                # T_0: (4*D*S, 4*D*S) -> (sf, r2*k, si, r3*l) -> (sf, si, r2*k*r3*l)
                T0 = (L_flat * wk_rep[None, :]) @ R_flat
                T0_r = T0.reshape(4, D*S, 4, D*S).transpose(0, 2, 1, 3).reshape(16, D*S*D*S)
                M_fsp = T0_r @ VD_const  # (16, 10)
                # Linear -L_all[:, lam] part for lam in 0..n_lam-1:
                for lam in range(n_lam):
                    wl_rep = np.repeat(-wk * L_all[:, lam], aux) / aux
                    Tl = (L_flat * wl_rep[None, :]) @ R_flat
                    Tl_r = Tl.reshape(4, D*S, 4, D*S).transpose(0, 2, 1, 3).reshape(16, D*S*D*S)
                    M_fsp += Tl_r @ W_grad[lam]
                Ff_u[k_idx, iu, :] = A_pinv @ M_fsp.reshape(160)
        return Ff_u

    ff_f_p = np.zeros(10, dtype=complex); ff_f_f = np.zeros(10, dtype=complex)
    for iv in range(len(gv)):
        v = gv[iv]; wv = gwv[iv]
        Af = mD**2 - v*(1.0 - v)*t; Bf = -M**2; Cf = M**2
        inv_f, log_f = analytic_u_integrals(Af, Bf, Cf, mu, max_m=D_u_f + 12)
        Ff4 = eval_f_Fk_at_D(v, 4)
        fp, ff_val = integrate_u_layer(Ff4, np.zeros_like(Ff4), V_u_f, Af, Bf, Cf, inv_f, log_f, 3, 4, +2.0*(5.0/12.0)*wv)
        ff_f_p += fp; ff_f_f += ff_val

    # D-derivative for Diagram (f): collapse k=1..4 into a SINGLE combined weight vector w_comb(u,v)
    # so we only do 1 matmul set per u instead of 4 (4x speedup!), and use exact 9-pt Gauss-Legendre in u!
    # Exact deg in u of u * DF^{k-1} * F_k(u) is 8 for all k=1..4 -> 5 Gauss-Legendre pts is 100% exact!
    gu_f, gwu_f = leggauss(5); gu_f = 0.5*(gu_f + 1.0); gwu_f = 0.5*gwu_f
    c_3k_arr = np.array([scalar_K_coeff(3, k)[0] for k in range(1, 5)])

    def eval_f_Srat_at_D(v, D):
        """Return int_0^1 du u * sum_{k=1}^4 c_{3,k} DF(u,v)^{k-1} F_k(u,v; D) directly!"""
        eta_D, gu, _, aux = get_clifford(D); S = gu.shape[1]
        e_diag = np.diag(eta_D)
        L_all, W_k = get_batched_l_grid(D, max_k=4)
        N_tot = len(L_all)
        piD = np.zeros(D, dtype=complex); piD[:4] = pi_v
        pfD = np.zeros(D, dtype=complex); pfD[:4] = pf_v
        PD = np.zeros(D, dtype=complex); PD[:4] = P
        DD = np.zeros(D, dtype=complex); DD[:4] = D_vec
        VD_base = get_VD_base(D)
        W_grad = get_W_grad_5(D)
        n_lam = W_grad.shape[0]
        Af = mD**2 - v*(1.0 - v)*t; Bf = -M**2; Cf = M**2
        acc = np.zeros(10, dtype=complex)

        for iu in range(len(gu_f)):
            u = gu_f[iu]; wu = gwu_f[iu]
            DF_uv = Af * u**2 + Bf * u + Cf
            # Combined weight vector over L_all:
            w_comb = np.zeros(N_tot, dtype=complex)
            for idx_k, k_val in enumerate(range(1, 5)):
                w_comb += c_3k_arr[idx_k] * (DF_uv**(k_val - 1)) * W_k[k_val]
            w_comb *= (u * wu)

            x = u*(1.0 - v); y = u*v
            Q_c = u*PD + 0.5*(y - x)*DD
            Q1_c = piD - Q_c; Q2_c = pfD - Q_c
            Q_mid_0 = 0.5 * (Q1_c + Q2_c)

            k_b = Q_c[None, :] + L_all
            q1_b = Q1_c[None, :] - L_all
            q2_b = Q2_c[None, :] - L_all

            GL = batch_Gamma_L(k_b, D, eta_D, gu)
            GR = batch_Gamma_R(k_b, D, eta_D, gu)
            GL_sf = np.einsum('fai,narixk->nfxrk', UBF, GL.reshape(N_tot, 4, D, 4, aux, S)).reshape(N_tot, 4*aux, D, S)
            L_mat = apply_RS_P_tilde_on_L(GL_sf, q2_b, mD, D, eta_D, gu, lower_right=True).reshape(N_tot, 4, aux, D, S)
            GR_si = np.einsum('nsaljx,taj->nsltx', GR.reshape(N_tot, D, 4, S, 4, aux), UI).reshape(N_tot, D, S, 4*aux)
            R_mat = apply_RS_P_tilde_on_R(q1_b, GR_si, mD, D, eta_D, gu, lower_left=True).reshape(N_tot, D, S, 4, aux)

            L_flat = L_mat.transpose(1, 3, 4, 0, 2).reshape(4 * D * S, N_tot * aux)
            R_flat = R_mat.transpose(0, 4, 3, 1, 2).reshape(N_tot * aux, 4 * D * S)

            VD_const = VD_base.copy()
            for lam in range(4):
                if abs(Q_mid_0[lam]) > 0:
                    VD_const += Q_mid_0[lam] * W_grad[lam]

            wk_rep = np.repeat(w_comb, aux) / aux
            T0 = (L_flat * wk_rep[None, :]) @ R_flat
            T0_r = T0.reshape(4, D*S, 4, D*S).transpose(0, 2, 1, 3).reshape(16, D*S*D*S)
            M_fsp = T0_r @ VD_const
            for lam in range(n_lam):
                wl_rep = np.repeat(-w_comb * L_all[:, lam], aux) / aux
                Tl = (L_flat * wl_rep[None, :]) @ R_flat
                Tl_r = Tl.reshape(4, D*S, 4, D*S).transpose(0, 2, 1, 3).reshape(16, D*S*D*S)
                M_fsp += Tl_r @ W_grad[lam]
            acc += A_pinv @ M_fsp.reshape(160)
        return acc

    D_list_f = [4, 5, 6, 7, 8]
    # Also combine v directly into a SINGLE D-interpolation (since v-integral is linear in D!)
    Srat_by_D = []
    for D in D_list_f:
        acc_v = np.zeros(10, dtype=complex)
        for iv in range(n_v_rat_f):
            acc_v += gwv_rf[iv] * eval_f_Srat_at_D(gv_rf[iv], D)
        Srat_by_D.append(acc_v)
    _, Sf4p_tot, hf = interp_D_val_and_deriv(D_list_f, Srat_by_D, p_RS=2)
    ff_f_f += (+2.0 * (5.0 / 12.0)) * (-2.0 * Sf4p_tot)
    if check_D:
        print(f"  [Diag f] highest D-poly coeff ratio (D={D_list_f}) = {hf:.2e}")

    tot_p = ff_e_p + ff_f_p + ff_g_p + ff_h_p + wfr_p
    tot_f = ff_e_f + ff_f_f + ff_g_f + ff_h_f + wfr_f
    return {'e': (ff_e_p, ff_e_f), 'f': (ff_f_p, ff_f_f), 'g': (ff_g_p, ff_g_f),
            'h': (ff_h_p, ff_h_f), 'wfr': (wfr_p, wfr_f), 'tot': (tot_p, tot_f)}


def R_eps_piD_exact_poly(t, mD, M):
    """Exact universal O(eps) rational contribution mD^2 * R_eps_hat(x=t/mD^2, y=M^2/mD^2)
    for Class 2 (pi-Delta) one-loop GFFs (F10, F11, F20, F21, 0, 0, F40, F41, F50, 0),
    reconstructed to exact rational fractions (denominators dividing 15552 = 2^6 * 3^5)
    from full D=4..8 Clifford embedding and verified out-of-sample (real & complex zD) to < 1e-9."""
    x = t / (mD**2)
    y = (M**2) / (mD**2)
    out = np.zeros(10, dtype=complex)
    out[0] = (1/36) + (35/432)*y + (3599/7776)*x - (415/7776)*x*y - (47/864)*x**2 + (35/1944)*x**2*y - (1/108)*x**3
    out[1] = (235/108) - (5/72)*y - (55/216)*x + (35/486)*x*y - (1/27)*x**2
    out[2] = (451/324) - (875/3888)*y - (347/3888)*x + (35/972)*x*y - (1/54)*x**2
    out[3] = 28/243
    out[6] = (-7/36) + (25/432)*y + (4277/15552)*x - (695/15552)*x*y - (31/1728)*x**2 + (35/3888)*x**2*y - (1/216)*x**3
    out[7] = 0.5 * out[1]
    out[8] = (221/648) - (5/576)*y - (547/15552)*x + (35/3888)*x*y - (1/216)*x**2
    return (mD**2) * out


def compute_piD_fast(q_val, mD, M, mu, n_v=12):
    """Exact Class 2 (pi-Delta) one-loop GFFs in units of g_1^2 / (16 pi^2 F^2),
    evaluating the full D=4 integrals + exact universal O(eps) rational polynomial R_eps_piD_exact_poly.
    Works for BOTH real mD and complex pole zD = mD_pole - i Gamma/2! Runs in ~2 seconds."""
    pi_v, pf_v, P, D_vec, t, UBF, UI, A_pinv = build_fast_projector(q_val, mD)
    eta_4, gu4, _, _ = get_clifford(4)
    e_diag = np.diag(eta_4)
    e44_p = eta_4[SYM_MU, SYM_NU]

    # Tree and mass-counterterm GFFs
    V_tree_p = build_V_Delta_tilde_sym(P, D_vec, mD, 4, eta_4, -gu4, include_const=True)
    ff_tree = A_pinv @ np.einsum('fai,abpij,sbj->fsp', UBF, V_tree_p, UI, optimize=True).reshape(160)
    V_mct = np.zeros((4, 4, 4, 4, 4, 4), dtype=complex)
    for ap in range(4):
        for a in range(4):
            for mi in range(4):
                for ni in range(4):
                    V_mct[ap, a, mi, ni] = -(eta_4[ap, mi]*eta_4[a, ni] - 0.5*eta_4[mi, ni]*eta_4[ap, a]) * I4
    ff_mct_unit = A_pinv @ np.einsum('fai,abpij,sbj->fsp', UBF, (V_mct + np.swapaxes(V_mct, 2, 3))[:, :, SYM_MU, SYM_NU], UI, optimize=True).reshape(160)

    # WFR (D=4 part only!)
    eps_p = np.array([0.0, -1.0, -1j, 0.0], dtype=complex) / np.sqrt(2.0)
    eps_c = np.array([0.0, -1.0, +1j, 0.0], dtype=complex) / np.sqrt(2.0)
    L2, W2 = get_batched_l_grid(4, max_k=2)
    D_u_se = 5; u_se = np.linspace(0.0, 1.0, D_u_se + 1)
    V_u_se = np.linalg.inv(np.vander(u_se, N=D_u_se + 1, increasing=True))
    m_se = np.arange(0, D_u_se + 1)
    def S16_D4(psq):
        E = np.sqrt(complex(psq)); p4 = np.array([E, 0, 0, 0], dtype=complex)
        Ac = psq; Bc = mD**2 - M**2 - psq; Cc = M**2
        _, log_m = analytic_u_integrals(Ac, Bc, Cc, mu, max_m=12)
        F_u = np.zeros((3, D_u_se + 1, 2), dtype=complex)
        for iu, u in enumerate(u_se):
            kb = u*p4[None,:] + L2; qb = (1-u)*p4[None,:] - L2
            GL_e = np.einsum('a,narij->nrij', eps_c, batch_Gamma_L(kb, 4, eta_4, gu4)).transpose(0, 2, 1, 3)
            GR_e = np.einsum('nsaij,a->nsij', batch_Gamma_R(kb, 4, eta_4, gu4), eps_p)
            tmp = apply_RS_P_tilde_on_L(GL_e, qb, mD, 4, eta_4, gu4)
            M4 = np.einsum('nisl,nslj->nij', tmp, GR_e)
            M11 = M4[:,0,0]; M22 = -M4[:,2,2]
            F_u[:, iu, :] = W2 @ np.stack([0.5*(M22-M11), -0.5*(M11+M22)/E], axis=1)
        Sp = np.zeros(2, dtype=complex); Sf = np.zeros(2, dtype=complex)
        for k in range(3):
            c_mk, hm1, p_pow = scalar_K_coeff(2, k)
            c4 = V_u_se @ F_u[k]
            df_c = np.array([1.0], dtype=complex); base = np.array([Cc, Bc, Ac], dtype=complex)
            for _ in range(p_pow): df_c = np.convolve(df_c, base)
            w_p = np.zeros(D_u_se+1, dtype=complex); w_l = np.zeros(D_u_se+1, dtype=complex)
            for j, dj in enumerate(df_c): w_p += dj/(m_se+j+1.0); w_l += dj*log_m[m_se+j]
            Sp += (5.0/12.0)*c_mk*(w_p @ c4)
            Sf += (5.0/12.0)*c_mk*(hm1*(w_p @ c4) - (w_l @ c4))
        return Sp, Sf

    sp0, sf0 = S16_D4(mD**2); h = 1e-5 * abs(mD**2)
    spp, sfp = S16_D4(mD**2 + h); spm, sfm = S16_D4(mD**2 - h)
    dsp = (spp - spm)/(2*h); dsf = (sfp - sfm)/(2*h)
    wfr_p = (sp0[1] + 2*mD*(dsp[0]+mD*dsp[1]))*ff_tree + (sp0[0]+mD*sp0[1])*ff_mct_unit
    wfr_f = (sf0[1] + 2*mD*(dsf[0]+mD*dsf[1]))*ff_tree + (sf0[0]+mD*sf0[1])*ff_mct_unit

    def int_u_D4(F4_u, V_inv, Ac, Bc, Cc, inv_m, log_m, m_den, max_k, prefac):
        n_u = F4_u.shape[1]; m_u = np.arange(0, n_u); us = 1 if m_den == 3 else 0
        op = np.zeros(10, dtype=complex); of = np.zeros(10, dtype=complex)
        for k in range(max_k + 1):
            c_mk, hm1, p_pow = scalar_K_coeff(m_den, k)
            c4 = V_inv @ F4_u[k]
            if p_pow < 0:
                of += prefac * c_mk * (inv_m[m_u + us] @ c4)
            else:
                df_c = np.array([1.0], dtype=complex); base = np.array([Cc, Bc, Ac], dtype=complex)
                for _ in range(p_pow): df_c = np.convolve(df_c, base)
                w_p = np.zeros(n_u, dtype=complex); w_l = np.zeros(n_u, dtype=complex)
                for j, dj in enumerate(df_c):
                    idx = m_u + us + j; w_p += dj/(idx+1.0); w_l += dj*log_m[idx]
                op += prefac * c_mk * (w_p @ c4)
                of += prefac * c_mk * (hm1*(w_p @ c4) - (w_l @ c4))
        return op, of

    # Diagrams (g) and (h) (D=4 part)
    A_gh = mD**2; B_gh = -M**2; C_gh = M**2
    inv_gh, log_gh = analytic_u_integrals(A_gh, B_gh, C_gh, mu, max_m=12)
    Fg_u = np.zeros((3, 6, 10), dtype=complex); Fh_u = np.zeros((3, 6, 10), dtype=complex)
    for iu, u in enumerate(u_se):
        kg = u*pi_v[None,:]+L2; qg = (1-u)*pi_v[None,:]-L2
        CL_sf = np.einsum('fai,narpik->nfrpk', UBF, batch_C_contact_L(kg, 4, eta_4, gu4))
        GR_si = np.einsum('nsalj,taj->nslt', batch_Gamma_R(kg, 4, eta_4, gu4), UI)
        Rg = apply_RS_P_tilde_on_R(qg, GR_si, mD, 4, eta_4, gu4)
        Fg_u[:, iu, :] = np.tensordot(W2, np.einsum('nfrpk,nrkt->nftp', CL_sf, Rg), axes=([1],[0])).reshape(3, 160) @ A_pinv.T

        kh = u*pf_v[None,:]+L2; qh = (1-u)*pf_v[None,:]-L2
        GL_sf = np.einsum('fai,narik->nfrk', UBF, batch_Gamma_L(kh, 4, eta_4, gu4))
        Lh = apply_RS_P_tilde_on_L(GL_sf, qh, mD, 4, eta_4, gu4)
        CR_si = np.einsum('nsaplj,taj->nstpl', batch_C_contact_R(kh, 4, eta_4, gu4), UI)
        Fh_u[:, iu, :] = np.tensordot(W2, np.einsum('nfsl,nstpl->nftp', Lh, CR_si), axes=([1],[0])).reshape(3, 160) @ A_pinv.T
    gp, gf = int_u_D4(Fg_u, V_u_se, A_gh, B_gh, C_gh, inv_gh, log_gh, 2, 2, -5.0/12.0)
    hp, hf = int_u_D4(Fh_u, V_u_se, A_gh, B_gh, C_gh, inv_gh, log_gh, 2, 2, -5.0/12.0)

    # Diagrams (e) and (f) (D=4 part)
    n_v_half = max(4, (n_v + 1) // 2)
    gv, gwv = leggauss(n_v_half); gv = 0.25*(gv + 1.0); gwv = 0.5*gwv
    u_e = 0.5 * (1.0 - np.cos(np.pi * np.arange(8) / 7.0)); V_u_e = np.linalg.inv(np.vander(u_e, N=8, increasing=True))
    u_f = 0.5 * (1.0 - np.cos(np.pi * np.arange(10) / 9.0)); V_u_f = np.linalg.inv(np.vander(u_f, N=10, increasing=True))
    L3, W3 = get_batched_l_grid(4, max_k=3); L4, W4 = get_batched_l_grid(4, max_k=4); N4 = len(L4)
    Vb = build_V_Delta_tilde_sym(np.zeros(4, dtype=complex), D_vec, mD, 4, eta_4, gu4, include_const=True).transpose(0,3,1,4,2).reshape(256, 10)
    Wg = get_W_grad_5(4)

    ep = np.zeros(10, dtype=complex); ef = np.zeros(10, dtype=complex)
    fp = np.zeros(10, dtype=complex); ff = np.zeros(10, dtype=complex)
    for v, wv in zip(gv, gwv):
        Ae = mD**2 - v*(1-v)*t; Be = M**2 - 2*mD**2; Ce = mD**2
        inv_e, log_e = analytic_u_integrals(Ae, Be, Ce, mu, max_m=17)
        Fe_u = np.zeros((4, 8, 10), dtype=complex)
        for iu, u in enumerate(u_e):
            Qc = (1-u)*P + 0.5*u*(1-2*v)*D_vec
            k1 = (Qc - 0.5*D_vec)[None,:]+L3; k2 = (Qc + 0.5*D_vec)[None,:]+L3; q = (P-Qc)[None,:]-L3
            Wp = k1[:,SYM_MU]*k2[:,SYM_NU] + k2[:,SYM_MU]*k1[:,SYM_NU] - e44_p[None,:]*(np.sum(k1*(k2*e_diag[None,:]),axis=1)-M**2)[:,None]
            GL_sf = np.einsum('fai,narik->nfrk', UBF, batch_Gamma_L(k2, 4, eta_4, gu4))
            GR_si = np.einsum('nsalj,taj->nstl', batch_Gamma_R(k1, 4, eta_4, gu4), UI)
            tmp = apply_RS_P_tilde_on_L(GL_sf, q, mD, 4, eta_4, gu4)
            Mft = np.einsum('nfsl,nstl->nft', tmp, GR_si)
            Fe_u[:, iu, :] = np.tensordot(W3, Mft[:,:,:,None]*Wp[:,None,None,:], axes=([1],[0])).reshape(4, 160) @ A_pinv.T
        ep1, ef1 = int_u_D4(Fe_u, V_u_e, Ae, Be, Ce, inv_e, log_e, 3, 3, -2.0*(5.0/12.0)*wv)
        ep += ep1; ef += ef1

        Af = mD**2 - v*(1-v)*t; Bf = -M**2; Cf = M**2
        inv_f, log_f = analytic_u_integrals(Af, Bf, Cf, mu, max_m=21)
        Ff_u = np.zeros((5, 10, 10), dtype=complex)
        for iu, u in enumerate(u_f):
            Qc = u*P + 0.5*u*(2*v-1)*D_vec; Q1c = pi_v - Qc; Q2c = pf_v - Qc; Qm0 = 0.5*(Q1c+Q2c)
            kb = Qc[None,:]+L4; q1b = Q1c[None,:]-L4; q2b = Q2c[None,:]-L4
            GL_sf = np.einsum('fai,narik->nfrk', UBF, batch_Gamma_L(kb, 4, eta_4, gu4))
            L_mat = apply_RS_P_tilde_on_L(GL_sf, q2b, mD, 4, eta_4, gu4, lower_right=True)
            GR_si = np.einsum('nsalj,taj->nslt', batch_Gamma_R(kb, 4, eta_4, gu4), UI)
            R_mat = apply_RS_P_tilde_on_R(q1b, GR_si, mD, 4, eta_4, gu4, lower_left=True)
            Lf = L_mat.transpose(1,2,3,0).reshape(64, N4)
            Rf = R_mat.transpose(0,3,1,2).reshape(N4, 64)
            VDc = Vb + sum(Qm0[l]*Wg[l] for l in range(4))
            for k_idx in range(5):
                wk = W4[k_idx]
                M_fsp = ((Lf * wk[None,:]) @ Rf).reshape(4,16,4,16).transpose(0,2,1,3).reshape(16,256) @ VDc
                for l in range(4):
                    M_fsp += ((Lf * (-wk*L4[:,l])[None,:]) @ Rf).reshape(4,16,4,16).transpose(0,2,1,3).reshape(16,256) @ Wg[l]
                Ff_u[k_idx, iu, :] = A_pinv @ M_fsp.reshape(160)
        fp1, ff1 = int_u_D4(Ff_u, V_u_f, Af, Bf, Cf, inv_f, log_f, 3, 4, +2.0*(5.0/12.0)*wv)
        fp += fp1; ff += ff1

    tot_p = ep + fp + gp + hp + wfr_p
    tot_f = ef + ff + gf + hf + wfr_f + R_eps_piD_exact_poly(t, mD, M)
    return tot_p, tot_f



# ==============================================================================
# PART 3: Tree-Level, EOMS Counterterm, Multipole, & Nucleon Loop Definitions
# ==============================================================================

NAMES = ['F10', 'F11', 'F20', 'F21', 'F30', 'F31', 'F40', 'F41', 'F50', 'F60']
CONSERVED = [0, 1, 2, 3, 6, 7, 8]
HBARC = 0.1973269804  # GeV * fm


def tree_GFFs(t, zD, H1, H2, H3, H4, H5, strict_eps3=False):
    """Exact tree-level Eq. (18) of arXiv:2209.01233 in terms of the 5 LEC combinations (H1..H5).
    When strict_eps3=True, drops O(eps^4)-O(eps^5) H5*t and H5*t^2 terms while retaining -0.5*H5*t in F40."""
    out = np.zeros(10, dtype=complex)
    out[0] = 1.0 - t / (zD**2) + (H4 / zD) * t + (0.0 if strict_eps3 else (H5 / (2.0 * zD**2)) * t**2)
    out[1] = -4.0 - 4.0 * zD * H2 + (0.0 if strict_eps3 else 2.0 * H5 * t)
    out[2] = -2.0 - 4.0 * zD * H1 + (0.0 if strict_eps3 else H5 * t)
    out[3] = 0.0
    out[6] = 1.5 - t / (2.0 * zD**2) + (H4 / (2.0 * zD) - 0.5 * H5) * t + (0.0 if strict_eps3 else (H5 / (4.0 * zD**2)) * t**2)
    out[7] = -2.0 - 2.0 * zD * H2 + (0.0 if strict_eps3 else H5 * t)
    out[8] = -0.5 + 0.5 * zD * H3 + (0.0 if strict_eps3 else 0.25 * H5 * t)
    return out


def eoms_counterterms_H(mN, g_piND, g1, F):
    """Exact finite EOMS counterterms delta H_1..H_4 from Eq. (19) of arXiv:2209.01233 (mu = mN),
    in physical units (GeV^-1), with dh12 = dh6 = dh11 = 0."""
    pN = g_piND**2 / (16.0 * np.pi**2 * F**2)
    pD = g1**2 / (16.0 * np.pi**2 * F**2)
    dH1 = (-11.0 / 48.0 * pN + 197.0 / 270.0 * pD) * mN
    dH2 = (+1.0 / 72.0 * pN + 245.0 / 324.0 * pD) * mN
    dH3 = (-1.0 / 36.0 * pN - 2393.0 / 1620.0 * pD) * mN
    dH4_z = (-11.0 / 48.0 * pN - 341.0 / 1620.0 * pD)
    dH4_m = (-1.0 / 72.0 * pN - 245.0 / 324.0 * pD) * mN
    return dH1, dH2, dH3, dH4_z, dH4_m


def eoms_CT_GFFs(t, zD, mN, g_piND, g1, F, mode='consistent_zD'):
    """Finite EOMS counterterm shift to all 7 conserved GFFs:
      - 'consistent_zD': literal Lagrangian substitution of real Eq.(19) counterterms into Eq.(18) at zD;
      - 'consistent_mN': mD -> mN in CT prefactors, still including induced CTs on F41 and s40;
      - 'paper_fig2':    published arXiv:2209.01233 Eq.(20),(22) & Fig.2 convention (omitting F41 & s40 CTs)."""
    dH1, dH2, dH3, dH4_z, dH4_m = eoms_counterterms_H(mN, g_piND, g1, F)
    out = np.zeros(10, dtype=complex)
    if mode == 'consistent_zD':
        dH4 = dH4_z * zD + dH4_m
        out[0] = (dH4 / zD) * t
        out[1] = -4.0 * zD * dH2
        out[2] = -4.0 * zD * dH1
        out[6] = (dH4 / (2.0 * zD)) * t
        out[7] = -2.0 * zD * dH2
        out[8] = +0.5 * zD * dH3
    elif mode == 'consistent_mN':
        dH4 = dH4_z * mN + dH4_m
        out[0] = (dH4 / mN) * t
        out[1] = -4.0 * mN * dH2
        out[2] = -4.0 * mN * dH1
        out[6] = (dH4 / (2.0 * mN)) * t
        out[7] = -2.0 * mN * dH2
        out[8] = +0.5 * mN * dH3
    elif mode == 'paper_fig2':
        dH4 = dH4_z * mN + dH4_m
        out[0] = (dH4 / mN) * t
        out[1] = -4.0 * mN * dH2
        out[2] = -4.0 * mN * dH1
        out[8] = +0.5 * mN * dH3
    return out


def kim_sun_multipoles(ff, t, m):
    """Exact Kim & Sun (arXiv:2011.00292, Eur. Phys. J. C 81, 85 (2021)) spin-3/2 gravitational multipoles."""
    F10, F11, F20, F21, _, _, F40, F41, F50, _ = ff
    tau = t / (m**2)
    E0 = (F10
          + (tau / 6.0) * (-2.5 * F10 - F11 - 1.5 * F20 + 4.0 * F50 + 3.0 * F40)
          + (tau**2 / 12.0) * (0.5 * F10 + F11 + 0.5 * F20 + 0.5 * F21 - 4.0 * F50 - F40 - F41)
          + (tau**3 / 48.0) * (-0.5 * F11 - 0.5 * F21 + F41))
    E2 = (-(1.0 / 6.0) * (F10 + F11 - 4.0 * F50)
          + (tau / 12.0) * (0.5 * F10 + F11 + 0.5 * F20 + 0.5 * F21 - 4.0 * F50 - F40 - F41)
          + (tau**2 / 48.0) * (-0.5 * F11 - 0.5 * F21 + F41))
    J1 = (1.0 / 3.0) * F40 - (tau / 15.0) * (F40 + F41 + 5.0 * F50) + (tau**2 / 60.0) * F41
    J3 = -(1.0 / 6.0) * (F40 + F41) + (tau / 24.0) * F41
    D0 = F20 - (16.0 / 3.0) * F50 - (tau / 6.0) * (F20 + F21 - 4.0 * F50) + (tau**2 / 24.0) * F21
    D2 = (4.0 / 3.0) * F50
    D3 = (1.0 / 6.0) * (-F20 - F21 + 4.0 * F50) + (tau / 24.0) * F21
    return {'E0': E0, 'E2': E2, 'J1': J1, 'J3': J3, 'D0': D0, 'D2': D2, 'D3': D3}


def nucleon_Oeps3_loops(mN, mD, M, F, gA, g_piND):
    """Exact O(eps^3) EOMS one-loop contributions to nucleon (D^N(0), A'_N(0), J'_N(0)) at mu = mN
    from arXiv:2006.05890 (pi-N) and arXiv:2312.09675 (pi-Delta), restoring the ln(M/mN) term in sJ_piN
    omitted in Eq. (302) of 2312.09675."""
    delta = mD - mN
    if delta >= M:
        sq = np.sqrt(delta**2 - M**2)
        L_dm = np.log((delta + sq) / M)
    else:
        sq = 1j * np.sqrt(M**2 - delta**2)
        L_dm = 1j * np.arccos(delta / M)
    L_Mm = np.log(M / mN)

    D_piN = (gA**2 * mN * M) / (16.0 * np.pi * F**2)
    sA_piN = -(7.0 * gA**2 * M) / (128.0 * np.pi * F**2 * mN)
    sJ_piN = -(gA**2 / (32.0 * np.pi**2 * F**2)) * L_Mm - (5.0 * gA**2) / (64.0 * np.pi**2 * F**2)

    D_piD = -(g_piND**2 * mN / (54.0 * np.pi**2 * F**2)) * (17.0 * delta + 12.0 * delta * L_Mm + 12.0 * sq * L_dm).real
    sA_piD = (g_piND**2 / (432.0 * np.pi**2 * F**2 * mN * (M**2 - delta**2))) * (
        7.0 * delta * (M**2 - delta**2) + 144.0 * delta * (M**2 - delta**2) * L_Mm
        + 12.0 * (7.0 * M**2 - 12.0 * delta**2) * sq * L_dm).real
    sJ_piD = (g_piND**2 / (1152.0 * np.pi**2 * F**2 * (M**2 - delta**2))) * (
        3.0 * (M**2 - delta**2) + 32.0 * (M**2 - delta**2) * L_Mm - 32.0 * delta * sq * L_dm).real

    return {'D_piN': D_piN, 'D_piD': D_piD, 'D_tot': D_piN + D_piD,
            'sA_piN': sA_piN, 'sA_piD': sA_piD, 'sA_tot': sA_piN + sA_piD,
            'sJ_piN': sJ_piN, 'sJ_piD': sJ_piD, 'sJ_tot': sJ_piN + sJ_piD}


def _parallel_worker(task):
    """Unified multiprocessing worker for all one-loop tasks."""
    kind = task[0]
    if kind == 'pair':
        _, q, zD, mN, M, mu, nv1, nv2 = task
        p1, f1 = compute_piN_exact(q, zD, mN, M, mu, n_v=nv1)['tot']
        p2, f2 = compute_piD_fast(q, zD, M, mu, n_v=nv2)
        return (p1, f1, p2, f2)
    elif kind == 'piD_full':
        _, q, zD, M, mu, nv2 = task
        res = compute_piD_exact(q, zD, M, mu, n_v=nv2, check_D=False)
        return res['tot']
    elif kind == 'piN_only':
        _, q, zD, mN, M, mu, nv1 = task
        return compute_piN_exact(q, zD, mN, M, mu, n_v=nv1)['tot']
    raise ValueError(f"Unknown task kind: {kind}")


def map_h15_to_H5(mD):
    """Exact 5x15 matrix mapping bare/renormalized LECs (h_1..h_15) -> (H_1..H_5)."""
    M = np.zeros((5, 15), dtype=complex)
    M[0, 0] = 2.0;  M[0, 9] = -2.0; M[0, 12] = 1.0
    M[1, 11] = mD;  M[1, 9] = -2.0; M[1, 12] = 1.0
    M[2, 3] = 1.0;  M[2, 9] = 4.0;  M[2, 12] = -1.0
    M[3, 4] = 2*mD; M[3, 9] = 2.0;  M[3, 12] = -1.0
    M[4, 5] = 2.0;  M[4, 10] = -2.0; M[4, 11] = -1.0
    return M


def verify_tree_lagrangian_eq16(zD, q_val=0.25):
    """Directly vary S_{piDelta,b}^{(2)} (Eq. 16 of arXiv:2209.01233) with respect to g_{mu nu}
    for all 15 operators h_1..h_15 and compare against tree_GFFs (Eq. 18)."""
    pi_v, pf_v, P, D, t, extract = build_projector(q_val, zD)
    D_up = D.copy()
    pi_dn = eta @ pi_v; pf_dn = eta @ pf_v; P_dn = eta @ P

    E_sym = 0.5 * (np.einsum('am,dn->admn', eta, eta) + np.einsum('an,dm->admn', eta, eta))
    dR = -0.5 * (
        np.einsum('c,b,admn->abcdmn', D_up, D_up, E_sym)
        - np.einsum('c,a,bdmn->abcdmn', D_up, D_up, E_sym)
        - np.einsum('d,b,acmn->abcdmn', D_up, D_up, E_sym)
        + np.einsum('d,a,bcmn->abcdmn', D_up, D_up, E_sym)
    )
    dRic = np.einsum('ac,abcdmn->bdmn', eta, dR)
    dRsc = np.einsum('bd,bdmn->mn', eta, dRic)
    sig_dn = np.einsum('rm,sn,mnij->rsij', eta, eta, sig_up)
    gam_dn2 = np.einsum('rik,skj->rsij', gam_dn, gam_dn)

    rng = np.random.default_rng(2026)
    h = rng.normal(size=15)

    # All 8 on-shell-nonvanishing operators (h1, h4, h5, h6, h10, h11, h12, h13):
    V_on = np.zeros((4, 4, 4, 4, 4, 4), dtype=complex)
    V_on += h[0] * np.einsum('ab,mn,ij->abmnij', eta, dRsc, I4)
    V_on += h[3] * np.einsum('abmn,ij->abmnij', dRic, I4)
    V_on += h[4] * 2.0 * np.einsum('rsmn,ab,rij,s->abmnij', dRic, eta, gam_dn, P_dn)
    V_on += h[5] * (np.einsum('rbmn,rij,a->abmnij', dRic, gam_dn, pi_v)
                    + np.einsum('ramn,rij,b->abmnij', dRic, gam_dn, pf_v))
    V_on += 1j * h[9] * np.einsum('rsabmn,rsij->abmnij', dR, sig_dn)
    R11_12 = h[10] * dR + h[11] * dR.transpose(0, 2, 1, 3, 4, 5)
    V_on += (np.einsum('rsabmn,rij,s->abmnij', R11_12, gam_dn, pi_dn)
             + np.einsum('rsbamn,rij,s->abmnij', R11_12, gam_dn, pf_dn))
    V_on += h[12] * np.einsum('rasbmn,rsij->abmnij', dR, gam_dn2)

    # All 7 off-shell operators (h2, h3, h7, h8, h9, h14, h15) containing bar_Psi_a gamma^a or gamma^b Psi_b:
    V_off = np.zeros((4, 4, 4, 4, 4, 4), dtype=complex)
    V_off += h[1] * np.einsum('mn,aik,bkj->abmnij', dRsc, gam_up, gam_up)
    V_off += h[2] * (np.einsum('mn,bij,a->abmnij', dRsc, gam_up, pi_v) + np.einsum('mn,aij,b->abmnij', dRsc, gam_up, pf_v))
    V_off += h[6] * (np.einsum('rbmn,aij,r->abmnij', dRic, gam_up, pi_dn) + np.einsum('ramn,bij,r->abmnij', dRic, gam_up, pf_dn))
    V_off += h[7] * (np.einsum('rbmn,aik,rkj->abmnij', dRic, gam_up, gam_dn)
                     + np.einsum('ramn,rik,bkj->abmnij', dRic, gam_dn, gam_up))
    g3_9L = np.einsum('aik,bkl,rlj->abrij', gam_up, gam_up, gam_dn)
    g3_9R = np.einsum('rik,akl,blj->abrij', gam_dn, gam_up, gam_up)
    V_off += h[8] * (np.einsum('rsmn,abrij,s->abmnij', dRic, g3_9L, pi_dn)
                     + np.einsum('rsmn,abrij,s->abmnij', dRic, g3_9R, pf_dn))
    R14_15 = h[13] * dR + h[14] * dR.transpose(0, 2, 1, 3, 4, 5)
    g3_14L = np.einsum('aik,rkl,slj->arsij', gam_up, gam_dn, gam_dn)
    g3_14R = np.einsum('sik,rkl,blj->brsij', gam_dn, gam_dn, gam_up)
    V_off += (np.einsum('rstbmn,arsij,t->abmnij', R14_15, g3_14L, pi_dn)
              + np.einsum('rstamn,brsij,t->abmnij', R14_15, g3_14R, pf_dn))
    # T^{mn} = -2 dS/dg_{mn}:
    ff_on, res_on = extract(-2.0 * V_on)
    ff_off, _ = extract(-2.0 * V_off)

    H_vec = map_h15_to_H5(zD) @ h
    ff_eq18 = tree_GFFs(t, zD, *H_vec, strict_eps3=False) - tree_GFFs(t, zD, 0, 0, 0, 0, 0, strict_eps3=False)
    diff = np.max(np.abs(ff_on - ff_eq18))
    ward = max(abs(ff_on[4]), abs(ff_on[5]), abs(ff_on[9]))
    off_norm = np.max(np.abs(ff_off))
    return diff, ward, res_on, off_norm


def extract_loop_0_and_slopes(f1_arr, f2_arr, q2_0, q2_1, zD, mN, g_piND, g1, F, ct_mode='consistent_zD'):
    """Linearly extrapolate F_loop(0) and slopes dF_loop/dt from (Q^2_0, Q^2_1)."""
    pN = g_piND**2 / (16.0 * np.pi**2 * F**2)
    pD = g1**2 / (16.0 * np.pi**2 * F**2)
    t1, t2 = -q2_0, -q2_1
    L1 = pN * f1_arr[0] + pD * f2_arr[0] + eoms_CT_GFFs(t1, zD, mN, g_piND, g1, F, mode=ct_mode)
    L2 = pN * f1_arr[1] + pD * f2_arr[1] + eoms_CT_GFFs(t2, zD, mN, g_piND, g1, F, mode=ct_mode)
    L0 = (t2 * L1 - t1 * L2) / (t2 - t1)
    sL = (L2 - L1) / (t2 - t1)
    return L0, sL


def eval_full_pole(H, f1_arr, f2_arr, zD, mN, g_piND, g1, F, q2_0=0.0004, q2_1=0.0016,
                   ct_mode='consistent_zD', strict_eps3=True, loop_scale=1.0):
    """Evaluate total GFFs, slopes, and Kim-Sun multipoles at t -> 0 for real LEC vector H=(H1..H5).
    Optional loop_scale rescales the entire one-loop + EOMS counterterm contribution (default 1.0)."""
    t1, t2 = -q2_0, -q2_1
    pN = g_piND**2 / (16.0 * np.pi**2 * F**2)
    pD = g1**2 / (16.0 * np.pi**2 * F**2)
    tot1 = (tree_GFFs(t1, zD, *H, strict_eps3=strict_eps3)
            + loop_scale * (pN * f1_arr[0] + pD * f2_arr[0] + eoms_CT_GFFs(t1, zD, mN, g_piND, g1, F, mode=ct_mode)))
    tot2 = (tree_GFFs(t2, zD, *H, strict_eps3=strict_eps3)
            + loop_scale * (pN * f1_arr[1] + pD * f2_arr[1] + eoms_CT_GFFs(t2, zD, mN, g_piND, g1, F, mode=ct_mode)))
    tot0 = (t2 * tot1 - t1 * tot2) / (t2 - t1)
    stot = (tot2 - tot1) / (t2 - t1)
    m0 = kim_sun_multipoles(tot0, 0.0, zD)
    m1 = kim_sun_multipoles(tot1, t1, zD)
    m2 = kim_sun_multipoles(tot2, t2, zD)
    E0p = (m2['E0'] - m1['E0']) / (t2 - t1)
    J1p = (m2['J1'] - m1['J1']) / (t2 - t1)
    D0p = (m2['D0'] - m1['D0']) / (t2 - t1)
    return tot0, stot, m0, E0p, J1p, D0p


# ==============================================================================
# PART 4: Main Verification & Prediction Pipeline (Revised for Issue #15015)
# ==============================================================================

def main():
    t_wall0 = time.time()
    print("=" * 88)
    print("PC-006689 VERIFICATION SUITE: CHIRAL-EFT GRAVITATIONAL FORM FACTORS OF DELTA(1232)")
    print("AT ITS COMPLEX RESONANCE POLE z_Delta = (1.210 - 0.050i) GeV [O(eps^3), EOMS]")
    print("Includes BOTH m_Delta/m_N-weighted and unweighted (arXiv:2004.02912 Eq. 26) matching,")
    print("plus explicit verification of loop-independence of matched Re D_0(0).")
    print("=" * 88)

    # Physical constants (PDG 2024 & arXiv:2312.09675)
    mN_ph = 0.93827
    M_ph = 0.13957
    F_ph = 0.0922
    gA_ph = 1.289
    g_piND_ph = 1.35
    g1_ph = (9.0 / 5.0) * gA_ph  # 2.3202
    zD_pole = 1.210 - 0.050j
    mD_re = 1.210
    mD_bw = 1.232
    mu_ph = mN_ph

    # Primary nucleon QCD input: Roy-Steiner dispersive (arXiv:2411.13398, 2507.05375)
    DN_rs, sDN_rs = -3.38, 0.35
    rM_rs, srM_rs = 0.70, 0.035  # fm (+0.03/-0.04)
    rJ_rs, srJ_rs = 0.70, 0.020  # fm (+-0.02)
    E0p_N_rs = (rM_rs / HBARC)**2 / 6.0
    sE0p_N_rs = 2.0 * E0p_N_rs * (srM_rs / rM_rs)
    sJ_N_rs = (rJ_rs / HBARC)**2 / 20.0
    ssJ_N_rs = 2.0 * sJ_N_rs * (srJ_rs / rJ_rs)
    sA_N_rs = E0p_N_rs + DN_rs / (4.0 * mN_ph**2)

    # ==========================================================================
    # SECTION 1: TREE-LEVEL EQ.(16)->(18), EXACT RANK/NULLSPACE, & LET THEOREM
    # ==========================================================================
    print("\n" + "=" * 88)
    print("SECTION 1: TREE-LEVEL LAGRANGIAN (EQ.16->18), RANK/NULLSPACE, & PARAMETER-FREE LET")
    print("=" * 88)

    for lbl_z, z_test in [("Real mD=1.210 GeV", 1.210), ("Complex pole zD=1.210-0.050i GeV", zD_pole)]:
        diff, ward, res_on, off_norm = verify_tree_lagrangian_eq16(z_test, q_val=0.25)
        print(f"  Eq.(16)->Eq.(18) direct variation [{lbl_z:32s}]: max_diff={diff:.2e}, Ward={ward:.2e}, off-shell={off_norm:.2e}")
        assert diff < 1e-11, f"Eq.16->Eq.18 mismatch: {diff}"
        assert ward < 1e-12, f"Tree Ward violation: {ward}"
        assert off_norm < 1e-12, f"Off-shell operators non-zero: {off_norm}"

    M_fix = map_h15_to_H5(mD_re)
    M_var = np.vstack([map_h15_to_H5(mD_re), map_h15_to_H5(1.485)])
    rk_fix = np.linalg.matrix_rank(M_fix)
    rk_var = np.linalg.matrix_rank(M_var)
    print(f"  Rank(h_1..15 -> H_1..5) at fixed z_Delta       = {rk_fix} (nullspace dim = {15 - rk_fix})")
    print(f"  Rank(h_1..15 -> H_1..5) across varying m_Delta = {rk_var} (nullspace dim = {15 - rk_var})")
    assert rk_fix == 5 and rk_var == 6

    def compute_J5(z_val):
        J = np.zeros((5, 5), dtype=complex)
        t1, t2 = -1e-4, -4e-4
        def _obs(H):
            f1 = tree_GFFs(t1, z_val, *H, strict_eps3=True)
            f2 = tree_GFFs(t2, z_val, *H, strict_eps3=True)
            m1 = kim_sun_multipoles(f1, t1, z_val)
            m2 = kim_sun_multipoles(f2, t2, z_val)
            f0 = (t2 * f1 - t1 * f2) / (t2 - t1)
            m0 = kim_sun_multipoles(f0, 0.0, z_val)
            return np.array([m0['J3'], m0['D2'], m0['D0'], (m2['E0'] - m1['E0']) / (t2 - t1), (m2['J1'] - m1['J1']) / (t2 - t1)])
        b = _obs(np.zeros(5))
        for j in range(5):
            ej = np.zeros(5); ej[j] = 1.0
            J[:, j] = _obs(ej) - b
        return J

    J5_re = compute_J5(mD_re)
    J5_cp = compute_J5(zD_pole)
    rk_J = np.linalg.matrix_rank(J5_cp)
    det_J = abs(np.linalg.det(J5_cp))
    cond_J = np.linalg.cond(J5_cp)
    print(f"  5x5 Matching Jacobian d(J3,D2,D0,E0',J1')/d(H1..H5): rank={rk_J}, |det(zD)|={det_J:.6f}, cond={cond_J:.2f}")
    assert rk_J == 5
    for r_nm, row in zip(['J3(0) ', 'D2(0) ', 'D0(0) ', "E0'(0)", "J1'(0)"], J5_re.real):
        print(f"    {r_nm}: " + "  ".join(f"{v:+9.5f}" for v in row))

    rng = np.random.default_rng(42)
    H_rnd = rng.normal(size=5)
    fr = tree_GFFs(0.0, zD_pole, *H_rnd, strict_eps3=True)
    mr = kim_sun_multipoles(fr, 0.0, zD_pole)
    let_err = abs((mr['E2'] - 2.0 * mr['J3'] - 0.5 * mr['D2']) - 1.0 / 3.0)
    print(f"  Parameter-free multipole theorem |E2(0)-2*J3(0)-0.5*D2(0) - 1/3| (random H, zD) = {let_err:.2e}")
    assert let_err < 1e-14

    # ==========================================================================
    # SECTION 2: ALGEBRAIC IDENTITIES + PARALLEL COVARIANT ONE-LOOP EVALUATIONS
    # ==========================================================================
    print("\n" + "=" * 88)
    print("SECTION 2: EXACT ALGEBRAIC, WARD, R_eps, CHIRAL-LIMIT, & FIG.2 BENCHMARK CHECKS")
    print("=" * 88)

    # 2a. Isospin factor sum_a xi^{3/2} tau_a xi^{3/2} tau_a xi^{3/2} = (5/3) xi^{3/2}
    taus = [sx, sy, sz]
    xi32 = np.zeros((3, 3, 2, 2), dtype=complex)
    for i in range(3):
        for j in range(3):
            xi32[i, j] = (1.0 if i == j else 0.0) * I2 - (1.0 / 3.0) * (taus[i] @ taus[j])
    iso_sum = np.zeros((3, 3, 2, 2), dtype=complex)
    for a in range(3):
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    for l in range(3):
                        iso_sum[i, j] += xi32[i, k] @ taus[a] @ xi32[k, l] @ taus[a] @ xi32[l, j]
    iso_err = np.max(np.abs(iso_sum - (5.0 / 3.0) * xi32))
    print(f"  pi-Delta isospin identity |sum_a xi*tau_a*xi*tau_a*xi - (5/3)*xi| = {iso_err:.2e}")
    assert iso_err < 1e-14

    # 2b. D-dimensional RS propagator identity P_tilde * O = (q^2 - m^2) * I for D=4..8
    max_rs_err = 0.0
    for D_chk in [4, 5, 6, 7, 8]:
        eta_D, guD, gdD, aux_dim = get_clifford(D_chk)
        sdim = 4 * aux_dim
        q_chk = np.array([1.3, 0.2, -0.3, 0.4] + [0.15] * (D_chk - 4), dtype=complex)
        q_dn_chk = eta_D @ q_chk
        qsq_chk = float(np.sum(q_chk * q_dn_chk).real)
        qs_chk = np.tensordot(q_chk, gdD, axes=(0, 0))
        I_s = np.eye(sdim, dtype=complex)
        O_mat = np.zeros((D_chk, sdim, D_chk, sdim), dtype=complex)
        for a in range(D_chk):
            for b in range(D_chk):
                O_mat[a, :, b, :] = ((-qs_chk - mD_re * I_s) * eta_D[a, b]
                                     + gdD[a] * q_dn_chk[b] + q_dn_chk[a] * gdD[b]
                                     + gdD[a] @ (-qs_chk + mD_re * I_s) @ gdD[b])
        GL_id = np.zeros((1, D_chk * sdim, D_chk, sdim), dtype=complex)
        for a in range(D_chk):
            for s in range(sdim):
                GL_id[0, a * sdim + s, a, s] = 1.0
        P_out = apply_RS_P_tilde_on_L(GL_id, q_chk[None, :], mD_re, D_chk, eta_D, guD, lower_right=False)
        P_mat = P_out[0].reshape(D_chk * sdim, D_chk * sdim)
        O_2d = O_mat.reshape(D_chk * sdim, D_chk * sdim)
        err_D = np.max(np.abs(P_mat @ O_2d - (qsq_chk - mD_re**2) * np.eye(D_chk * sdim)))
        max_rs_err = max(max_rs_err, err_D)
    print(f"  D=4..8 Rarita-Schwinger propagator |P_tilde * O - (q^2-m^2)I|     = {max_rs_err:.2e}")
    assert max_rs_err < 1e-13

    # 2c. Exact Delta -> pi N decay width check from Im[Sigma_piN]
    for mD_w in [1.210, 1.232]:
        (_, dm_f), _ = eval_self_energy_piN_exact(mD_w**2, mD_w, mN_ph, M_ph, mu_ph)
        EN = (mD_w**2 + mN_ph**2 - M_ph**2) / (2.0 * mD_w)
        ppi = np.sqrt(EN**2 - mN_ph**2)
        gam_exact = (1.0 / (12.0 * np.pi * F_ph**2)) * ((EN + mN_ph) / mD_w) * ppi**3
        gam_from_se = -2.0 * (1.0 / (16.0 * np.pi**2 * F_ph**2)) * dm_f.imag
        rel_w = abs(gam_from_se - gam_exact) / gam_exact
        print(f"  Delta->piN width (g=1, mD={mD_w:.3f}): Im(Sigma)={gam_from_se*1e3:.4f} MeV vs exact={gam_exact*1e3:.4f} MeV (rel={rel_w:.2e})")
        assert rel_w < 1e-11

    # 2d. Launch ALL one-loop evaluations in ONE parallel pool!
    Q2_grid = np.array([0.0004, 0.0016, 0.01, 0.04, 0.09, 0.16, 0.25])
    tasks = []
    tasks.append(('piD_full', 0.2, zD_pole, M_ph, mu_ph, 10))
    tasks.append(('pair', 0.001, 1.0, 1.0, 0.004, 1.0, 16, 10))
    tasks.append(('pair', 0.002, 1.0, 1.0, 0.004, 1.0, 16, 10))
    tasks.append(('pair', np.sqrt(0.001), 1.210, 0.939, 0.139, 1.0, 16, 10))
    tasks.append(('pair', np.sqrt(0.250), 1.210, 0.939, 0.139, 1.0, 16, 10))
    for q2 in Q2_grid:
        tasks.append(('pair', np.sqrt(q2), zD_pole, mN_ph, M_ph, mu_ph, 16, 10))
    for q2 in [0.0004, 0.0016, 0.04, 0.25]:
        tasks.append(('pair', np.sqrt(q2), mD_re, mN_ph, M_ph, mu_ph, 16, 10))
    for q2 in [0.0004, 0.0016, 0.04, 0.25]:
        tasks.append(('pair', np.sqrt(q2), mD_bw, mN_ph, M_ph, mu_ph, 16, 10))
    for q2 in [0.0004, 0.0016, 0.04, 0.25]:
        tasks.append(('pair', np.sqrt(q2), 1.245, 0.960, 0.169, mu_ph, 16, 10))
    for q2 in [0.0004, 0.0016, 0.04, 0.25]:
        tasks.append(('pair', np.sqrt(q2), 1.485, 1.224, 0.450, mu_ph, 16, 10))
    for z_var in [1.211 - 0.050j, 1.210 - 0.051j]:
        for q2 in [0.0004, 0.0016]:
            tasks.append(('pair', np.sqrt(q2), z_var, mN_ph, M_ph, mu_ph, 16, 10))

    n_workers = min(len(tasks), max(1, min(32, os.cpu_count() or 1)))
    t_p0 = time.time()
    print(f"  Running {len(tasks)} exact covariant one-loop tasks across {n_workers} worker processes...")
    with Pool(n_workers) as pool:
        res_all = pool.map(_parallel_worker, tasks)
    print(f"  Completed all {len(tasks)} covariant loop evaluations in {time.time() - t_p0:.2f} s.")

    piD_full_p, piD_full_f = res_all[0]
    cl_q1, cl_q2 = res_all[1], res_all[2]
    fig2_001, fig2_250 = res_all[3], res_all[4]
    blkA = res_all[5:12]; blkB = res_all[12:16]; blkC = res_all[16:20]
    blkD = res_all[20:24]; blkE = res_all[24:28]; blkF = res_all[28:32]

    blkA_p1 = np.array([r[0] for r in blkA]); blkA_f1 = np.array([r[1] for r in blkA])
    blkA_p2 = np.array([r[2] for r in blkA]); blkA_f2 = np.array([r[3] for r in blkA])
    blkB_f1 = np.array([r[1] for r in blkB]); blkB_f2 = np.array([r[3] for r in blkB])
    blkC_f1 = np.array([r[1] for r in blkC]); blkC_f2 = np.array([r[3] for r in blkC])
    blkD_f1 = np.array([r[1] for r in blkD]); blkD_f2 = np.array([r[3] for r in blkD])
    blkE_f1 = np.array([r[1] for r in blkE]); blkE_f2 = np.array([r[3] for r in blkE])
    blkF_f1 = np.array([r[1] for r in blkF]); blkF_f2 = np.array([r[3] for r in blkF])

    # 2e. Gravitational Ward identities & exact R_eps(x,y) verification at complex pole zD
    w_piN_p = max(abs(blkA_p1[3, 4]), abs(blkA_p1[3, 5]), abs(blkA_p1[3, 9]))
    w_piN_f = max(abs(blkA_f1[3, 4]), abs(blkA_f1[3, 5]), abs(blkA_f1[3, 9]))
    w_piD_p = max(abs(piD_full_p[4]), abs(piD_full_p[5]), abs(piD_full_p[9]))
    w_piD_f = max(abs(piD_full_f[4]), abs(piD_full_f[5]), abs(piD_full_f[9]))
    diff_Reps = np.max(np.abs(blkA_f2[3, CONSERVED] - piD_full_f[CONSERVED]))
    print(f"  Complex-pole Ward ID (Class 1 piN, 2nd sheet, Q^2=0.04): pole={w_piN_p:.2e}, fin={w_piN_f:.2e}")
    print(f"  Complex-pole Ward ID (Class 2 piD, full D=4..8, Q^2=0.04): pole={w_piD_p:.2e}, fin={w_piD_f:.2e}")
    print(f"  Out-of-sample check |compute_piD_fast(R_eps) - full D=4..8| at zD = {diff_Reps:.2e}")
    assert w_piN_p < 1e-12 and w_piN_f < 1e-11
    assert w_piD_p < 1e-9 and w_piD_f < 1e-7
    assert diff_Reps < 1e-6

    # 2f. Chiral-limit EOMS PCVs & PROOF OF INDUCED-CT CORRECTION TO 2209.01233 EQ. (20)
    t_c1, t_c2 = -0.001**2, -0.002**2
    f1_cl0 = (t_c2 * cl_q1[1] - t_c1 * cl_q2[1]) / (t_c2 - t_c1)
    s1_cl0 = (cl_q2[1] - cl_q1[1]) / (t_c2 - t_c1)
    f2_cl0 = (t_c2 * cl_q1[3] - t_c1 * cl_q2[3]) / (t_c2 - t_c1)
    s2_cl0 = (cl_q2[3] - cl_q1[3]) / (t_c2 - t_c1)

    M_cl = 0.004
    print(f"\n  Chiral-limit EOMS PCV + O(M) check (M={M_cl} GeV, mD=mN=1.0 GeV, units of g^2/(16 pi^2 F^2)):")
    checks_cl = [
        ("piN F11_raw - O(M)", f1_cl0[1].real - (2.0 * np.pi / 3.0) * M_cl,   1.0 / 18.0,      0.015),
        ("piN F20_raw - O(M)", f1_cl0[2].real - (4.0 * np.pi / 3.0) * M_cl,  -11.0 / 12.0,     0.005),
        ("piN F50_raw - O(M)", f1_cl0[8].real - (np.pi / 6.0) * M_cl,         1.0 / 72.0,      0.015),
        ("piN s10_raw - O(M)", s1_cl0[0].real + (np.pi / 6.0) * M_cl,        35.0 / 144.0,     0.002),
        ("piN F41_raw(0)",     f1_cl0[7].real,                                5.0 / 36.0,      0.002),
        ("piN s40+(1/3)lnM",   s1_cl0[6].real + (1.0 / 3.0) * np.log(M_cl), -163.0 / 288.0,    0.010),
        ("piD F11_raw - O(M)", f2_cl0[1].real + (10.0 * np.pi / 27.0) * M_cl, 245.0 / 81.0,    0.002),
        ("piD F20_raw - O(M)", f2_cl0[2].real + (5.0 * np.pi / 27.0) * M_cl,  394.0 / 135.0,   0.002),
        ("piD F50_raw - O(M)", f2_cl0[8].real + (5.0 * np.pi / 54.0) * M_cl, 2393.0 / 3240.0,  0.002),
        ("piD s10_raw - O(M)", s2_cl0[0].real + (85.0 * np.pi / 216.0) * M_cl, 29.0 / 30.0,    0.002),
        ("piD F41_raw(0)",     f2_cl0[7].real,                               235.0 / 162.0,    0.002),
        ("piD s40+(5/54)lnM",  s2_cl0[6].real + (5.0 / 54.0) * np.log(M_cl), 877.0 / 1620.0,   0.005),
    ]
    for cname, got, exact_v, tol in checks_cl:
        rel_c = abs(got - exact_v) / max(abs(exact_v), 1e-6)
        print(f"    {cname:18s}: computed = {got:+10.6f} | exact = {exact_v:+10.6f} | rel = {rel_c:.2e}")
        assert rel_c < tol, f"Chiral limit mismatch on {cname}: {got} vs {exact_v}"

    f41_piN_eoms = f1_cl0[7].real - 1.0 / 36.0
    f41_piD_eoms = f2_cl0[7].real - 245.0 / 162.0
    let_piN_raw = (f1_cl0[1].real - (2.0 * np.pi / 3.0) * M_cl) - 2.0 * f1_cl0[7].real
    let_piD_raw = (f2_cl0[1].real + (10.0 * np.pi / 27.0) * M_cl) - 2.0 * f2_cl0[7].real
    print("  Induced-CT correction to arXiv:2209.01233 Eq.(20) F41(0) [chiral limit, mN=1]:")
    print(f"    piN F41_EOMS = {f41_piN_eoms:+.6f} (exact +1/9 = {+1/9:+.6f}; paper printed raw +5/36 = {+5/36:+.6f})")
    print(f"    piD F41_EOMS = {f41_piD_eoms:+.6f} (exact -5/81 = {-5/81:+.6f}; paper printed raw +235/162 = {+235/162:+.6f} -> SIGN FLIP!)")
    print(f"    Scheme-invariant LET F11(0)-2*F41(0): piN={let_piN_raw:+.6f} (-2/9={-2/9:+.6f}), piD={let_piD_raw:+.6f} (+10/81={+10/81:+.6f})")
    assert abs(f41_piN_eoms - 1.0 / 9.0) < 0.001
    assert abs(f41_piD_eoms - (-5.0 / 81.0)) < 0.001
    assert abs(let_piN_raw - (-2.0 / 9.0)) < 0.002
    assert abs(let_piD_raw - (10.0 / 81.0)) < 0.002

    # 2g. Reproduction of all 14 curves of Fig. 2 of arXiv:2209.01233
    print("\n  Benchmark reproduction of arXiv:2209.01233 Fig. 2 (g_piND=1, g1=1, mD=1.210, mN=0.939, M=0.139, F=0.0924, mu=1.0):")
    p0_f2 = 1.0 / (16.0 * np.pi**2 * 0.0924**2)
    fig2_ref = {
        0.001: {'res': fig2_001,
                'Re': (0.00015, 1.7255, 1.4296, -12.603, -0.00054, 1.6799, 0.4559),
                'Im': (-0.00002, -0.1759, -0.6683, +10.585, -0.00003, +0.0212, +0.0307)},
        0.250: {'res': fig2_250,
                'Re': (0.03530, 1.9904, 1.7062, -5.6302, -0.13334, 1.7790, 0.4924),
                'Im': (-0.06199, -0.6061, -0.1097, +18.533, -0.10508, +0.1421, +0.0580)},
    }
    for q2_b, bdict in fig2_ref.items():
        _, f1b, _, f2b = bdict['res']
        ct_b = eoms_CT_GFFs(-q2_b, 1.210, 0.939, 1.0, 1.0, 0.0924, mode='paper_fig2')
        tot_b = p0_f2 * (f1b + f2b) + ct_b
        print(f"    Q^2 = {q2_b:.3f} GeV^2:")
        for k_i, idx_f in enumerate(CONSERVED):
            rg, ig = tot_b[idx_f].real, tot_b[idx_f].imag
            rr, ir = bdict['Re'][k_i], bdict['Im'][k_i]
            print(f"      {NAMES[idx_f]:4s} | Re: {rg:+10.5f} (Fig.2: {rr:+10.5f}) | Im: {ig:+10.5f} (Fig.2: {ir:+10.5f})")
            assert abs(rg - rr) < max(0.025 * abs(rr), 0.005), f"Fig.2 Re mismatch on {NAMES[idx_f]} at Q^2={q2_b}"
            assert abs(ig - ir) < max(0.025 * abs(ir), 0.005), f"Fig.2 Im mismatch on {NAMES[idx_f]} at Q^2={q2_b}"

    # ==========================================================================
    # SECTION 3: COVARIANT O(eps^3) EOMS LOOPS ACROSS ALL 5 KINEMATIC REGIMES
    # ==========================================================================
    print("\n" + "=" * 88)
    print("SECTION 3: COVARIANT O(eps^3) EOMS ONE-LOOP RESULTS & PARAMETER-FREE LET PREDICTIONS")
    print("=" * 88)

    max_im_E1 = np.max(np.abs(blkE_f1[:, CONSERVED].imag))
    max_im_E2_hi = np.max(np.abs(blkE_f2[2:, CONSERVED].imag))
    max_im_E2_all = np.max(np.abs(blkE_f2[:, CONSERVED].imag))
    print(f"  Stable-Delta reality check (m_pi=450 MeV, mN=1.224, mD=1.485): "
          f"max|Im piN|={max_im_E1:.2e}, max|Im piD(Q^2>=0.04)|={max_im_E2_hi:.2e}, max|Im piD(all)|={max_im_E2_all:.2e}")
    assert max_im_E1 < 1e-12 and max_im_E2_hi < 1e-8 and max_im_E2_all < 5e-5

    regimes = [
        ("Complex pole zD=1.210-0.050i", blkA_f1, blkA_f2, zD_pole),
        ("Real pole    mD=1.210 GeV   ", blkB_f1, blkB_f2, mD_re),
        ("Real BW      mD=1.232 GeV   ", blkC_f1, blkC_f2, mD_bw),
        ("Lattice m_pi=169 MeV        ", blkD_f1, blkD_f2, 1.245),
        ("Lattice m_pi=450 MeV (STAB) ", blkE_f1, blkE_f2, 1.485),
    ]
    print(f"  {'Regime':28s} | {'D0_lp(0)':>17s} | {'F21(0)':>17s} | {'LET F11-2F41':>17s} | {'LET E2-2J3-D2/2':>17s}")
    print("  " + "-" * 106)
    for rlbl, f1a, f2a, zd_r in regimes:
        L0_r, _ = extract_loop_0_and_slopes(f1a, f2a, 0.0004, 0.0016, zd_r, mN_ph, g_piND_ph, g1_ph, F_ph, 'consistent_zD')
        D0_lr = L0_r[2] - (16.0 / 3.0) * L0_r[8]
        let_f = L0_r[1] - 2.0 * L0_r[7]
        let_m = (1.0 / 3.0) - (1.0 / 6.0) * let_f
        print(f"  {rlbl:28s} | {D0_lr.real:+8.4f}{D0_lr.imag:+8.4f}i | {L0_r[3].real:+8.3f}{L0_r[3].imag:+8.3f}i | "
              f"{let_f.real:+8.4f}{let_f.imag:+8.4f}i | {let_m.real:+8.4f}{let_m.imag:+8.4f}i")

    # ==========================================================================
    # SECTION 4: MATCHING (WEIGHTED vs UNWEIGHTED), LOOP-INDEPENDENCE, & SCHEME RECONCILIATION
    # ==========================================================================
    print("\n" + "=" * 88)
    print("SECTION 4: WEIGHTED vs UNWEIGHTED MATCHING, LOOP-INDEPENDENCE, & SCHEME RECONCILIATION")
    print("=" * 88)

    # 4a. Nucleon O(eps^3) loops & exact large-Nc log cancellation check in J'_N(0)
    g_largeNc = (3.0 / (2.0 * np.sqrt(2.0))) * gA_ph
    log_coeff_piN = -gA_ph**2 / (32.0 * np.pi**2 * F_ph**2)
    log_coeff_piD = +g_largeNc**2 / (36.0 * np.pi**2 * F_ph**2)
    print(f"  Large-Nc log cancellation in J'_N(0) (g_piND=3gA/2sqrt2): piN={log_coeff_piN:+.6f}, piD={log_coeff_piD:+.6f}, sum={log_coeff_piN+log_coeff_piD:.2e}")
    assert abs(log_coeff_piN + log_coeff_piD) < 1e-15

    nl_1210 = nucleon_Oeps3_loops(mN_ph, mD_re, M_ph, F_ph, gA_ph, g_piND_ph)
    c8_wD = (DN_rs - nl_1210['D_tot']) / mN_ph
    c9_wD = -0.5 * mN_ph * (sA_N_rs - nl_1210['sA_tot'])
    dg4_wD = (sJ_N_rs - nl_1210['sJ_tot'] + c9_wD / mN_ph) / (2.0 * mN_ph)
    print(f"  Roy-Steiner nucleon input (2411.13398): D^N(0)={DN_rs:+.2f}({sDN_rs:.2f}), E0'_N={E0p_N_rs:.4f}({sE0p_N_rs:.4f}), J'_N={sJ_N_rs:.4f}({ssJ_N_rs:.4f}) GeV^-2")
    print(f"  Nucleon O(eps^3) Delta-ful loops (mD=1.210): D_lp={nl_1210['D_tot']:+.4f} (piN={nl_1210['D_piN']:+.4f}, piD={nl_1210['D_piD']:+.4f})")
    print(f"  Extracted Delta-ful nucleon LECs: c8^D={c8_wD:+.3f} GeV^-1, c9^D={c9_wD:+.3f} GeV^-1, d_g4^D={dg4_wD:+.4f} GeV^-3")

    # Unified matching solver supporting:
    #   weight_mode='wt'   : Re D0(0) = (Re z_Delta / m_N - 2*D3_frac) * D^N(0)  [subleading O(1/Nc^2) mass-weighted]
    #   weight_mode='unwt' : Re D0(0) = (1 - 2*D3_frac) * D^N(0)                 [arXiv:2004.02912 Eq. (26) verbatim]
    #   weight_mode='mid'  : Re D0(0) = (0.5*(Re z_Delta/m_N + 1) - 2*D3_frac) * D^N(0) [exact midpoint of wt & unwt]
    def solve_and_eval(weight_mode='mid', DN_v=DN_rs, E0pN_v=E0p_N_rs, sJN_v=sJ_N_rs, D3_frac=0.125,
                       J3_shift=0.0, D2_shift=0.0, D0_shift=0.0, E0p_shift=0.0, J1p_shift=0.0,
                       g_piND=g_piND_ph, g1=g1_ph, mu_v=mu_ph, strict_eps3=True,
                       f1_arr=blkA_f1, f2_arr=blkA_f2, p1_arr=blkA_p1, p2_arr=blkA_p2, zD=zD_pole,
                       loop_scale=1.0):
        ln_fac = np.log((mu_v**2) / (mN_ph**2))
        f1m = f1_arr + (p1_arr * ln_fac if p1_arr is not None else 0.0)
        f2m = f2_arr + (p2_arr * ln_fac if p2_arr is not None else 0.0)
        mD_r = complex(zD).real
        D3_g = D3_frac * DN_v
        J3_t = 0.0 + J3_shift
        D2_t = 0.4 * D3_g + D2_shift
        if weight_mode == 'wt':
            wt_fac = mD_r / mN_ph
        elif weight_mode == 'unwt':
            wt_fac = 1.0
        elif weight_mode == 'mid':
            wt_fac = 0.5 * (mD_r / mN_ph + 1.0)
        else:
            raise ValueError(f"Unknown weight_mode: {weight_mode}")
        D0_t = wt_fac * DN_v - 2.0 * D3_g + D0_shift

        _, _, m0_0, E0p_0, J1p_0, _ = eval_full_pole(
            np.zeros(5), f1m, f2m, zD, mN_ph, g_piND, g1, F_ph, strict_eps3=strict_eps3, loop_scale=loop_scale)
        obs0 = np.array([m0_0['J3'].real, m0_0['D2'].real, m0_0['D0'].real, E0p_0.real, J1p_0.real])
        J_r = np.zeros((5, 5))
        for j in range(5):
            ej = np.zeros(5); ej[j] = 1.0
            _, _, mj, E0pj, J1pj, _ = eval_full_pole(
                ej, f1m, f2m, zD, mN_ph, g_piND, g1, F_ph, strict_eps3=strict_eps3, loop_scale=loop_scale)
            J_r[:, j] = np.array([mj['J3'].real, mj['D2'].real, mj['D0'].real, E0pj.real, J1pj.real]) - obs0
        H123 = np.linalg.solve(J_r[:3, :3], np.array([J3_t, D2_t, D0_t]) - obs0[:3])
        _, _, m0_123, _, _, _ = eval_full_pole(
            [H123[0], H123[1], H123[2], 0, 0], f1m, f2m, zD, mN_ph, g_piND, g1, F_ph, strict_eps3=strict_eps3, loop_scale=loop_scale)
        E2_p = m0_123['E2'].real
        E0p_t = (mN_ph / mD_r) * E0pN_v + (5.0 / mD_r**2) * E2_p + E0p_shift
        J1p_t = sJN_v + J1p_shift
        H = np.linalg.solve(J_r, np.array([J3_t, D2_t, D0_t, E0p_t, J1p_t]) - obs0)

        t0, st, m0, E0p, J1p, D0p = eval_full_pole(
            H, f1m, f2m, zD, mN_ph, g_piND, g1, F_ph, strict_eps3=strict_eps3, loop_scale=loop_scale)
        pN_v = g_piND**2 / (16.0 * np.pi**2 * F_ph**2); pD_v = g1**2 / (16.0 * np.pi**2 * F_ph**2)
        curves = np.zeros((len(f1m), 10), dtype=complex)
        for iq in range(len(f1m)):
            tq = -Q2_grid[iq] if len(f1m) == len(Q2_grid) else (-0.0004 if iq == 0 else -0.0016)
            curves[iq] = (tree_GFFs(tq, zD, *H, strict_eps3=strict_eps3)
                          + loop_scale * (pN_v * f1m[iq] + pD_v * f2m[iq] + eoms_CT_GFFs(tq, zD, mN_ph, g_piND, g1, F_ph)))
        return H, t0, st, m0, E0p, J1p, D0p, curves, J_r

    res_wt = solve_and_eval('wt')
    res_un = solve_and_eval('unwt')
    res_mid = solve_and_eval('mid')
    H_wt, H_un, H_mid = res_wt[0], res_un[0], res_mid[0]

    # Exact affine linearity check: mid == 0.5 * (wt + unwt)
    lin_err_H = np.max(np.abs(H_mid - 0.5 * (H_wt + H_un)))
    lin_err_C = np.max(np.abs(res_mid[7] - 0.5 * (res_wt[7] + res_un[7])))
    print(f"\n  Exact affine linearity check |mid - 0.5*(wt+unwt)|: H={lin_err_H:.2e}, curves={lin_err_C:.2e}")
    assert lin_err_H < 1e-13 and lin_err_C < 1e-13

    # Verify exact analytical formulas for matched Re D0(0)
    re_D0_wt_exact = (mD_re / mN_ph - 0.25) * DN_rs
    re_D0_un_exact = (1.0 - 0.25) * DN_rs
    assert abs(res_wt[3]['D0'].real - re_D0_wt_exact) < 1e-12
    assert abs(res_un[3]['D0'].real - re_D0_un_exact) < 1e-12
    print(f"  Matched Re D0(0) exact check:")
    print(f"    Mass-weighted (subleading O(1/Nc^2) choice): (Re zD/mN - 0.25)*D0(N) = {re_D0_wt_exact:+.4f} (solved {res_wt[3]['D0'].real:+.4f})")
    print(f"    Unweighted    (arXiv:2004.02912 Eq. 26)    : (1 - 0.25)*D0(N)        = {re_D0_un_exact:+.4f} (solved {res_un[3]['D0'].real:+.4f})")
    print(f"    Midpoint      (half-spread = {0.5*abs(re_D0_wt_exact - re_D0_un_exact):.4f})     : {0.5*(re_D0_wt_exact+re_D0_un_exact):+.4f} (solved {res_mid[3]['D0'].real:+.4f})")

    # 4b. Explicit proof of loop-independence of Re D0(0) vs loop-dependence of Im D0(0), E2(0), D0(Q^2)-D0(0)
    print("\n  Loop-independence audit (rescaling entire 1-loop + EOMS CT by lambda_loop in [0, 0.5, 1, 2]):")
    for w_lbl, w_mode, target_re in [
        ("Mass-weighted", 'wt', re_D0_wt_exact),
        ("Unweighted   ", 'unwt', re_D0_un_exact),
    ]:
        print(f"    [{w_lbl}]")
        for lam in [0.0, 0.5, 1.0, 2.0]:
            Hl, _, _, m0l, _, _, _, curl, _ = solve_and_eval(w_mode, loop_scale=lam)
            dD0_25 = kim_sun_multipoles(curl[6], -0.25, zD_pole)['D0'] - m0l['D0']
            assert abs(m0l['D0'].real - target_re) < 1e-12, f"Re D0(0) varied with loop_scale={lam}!"
            print(f"      lam={lam:3.1f} | H_D={Hl[0]+2/3*Hl[2]:+7.4f} | D0(0)={m0l['D0'].real:+8.4f}{m0l['D0'].imag:+8.4f}i | "
                  f"E2(0)={m0l['E2'].real:+7.4f}{m0l['E2'].imag:+7.4f}i | D0(.25)-D0(0)={dD0_25.real:+7.4f}{dD0_25.imag:+7.4f}i")

    # 4c. Imaginary-part decomposition: genuine one-loop vs kinematic complex-pole tree term
    _, _, m0_lp0, E0p_lp0, J1p_lp0, _ = eval_full_pole(np.zeros(5), blkA_f1, blkA_f2, zD_pole, mN_ph, g_piND_ph, g1_ph, F_ph)
    print("\n  Imaginary-part decomposition at z_Delta [total = genuine 1-loop(H=0) + tree_zD(H)]:")
    for w_lbl, r_obj in [("Mass-weighted", res_wt), ("Unweighted   ", res_un), ("Midpoint     ", res_mid)]:
        im_tot = r_obj[3]['D0'].imag
        im_lp = m0_lp0['D0'].imag
        print(f"    {w_lbl}: Im D0(0) = {im_tot:+.4f} = loop({im_lp:+.4f}) + tree_zD({im_tot - im_lp:+.4f}) "
              f"[loop share = {abs(im_lp)/(abs(im_lp)+abs(im_tot-im_lp))*100:.1f}%]")

    # 4d. Renormalization-scheme reconciliation (for BOTH mass-weighted core and unweighted core)
    pN_ph = g_piND_ph**2 / (16.0 * np.pi**2 * F_ph**2)
    pD_ph = g1_ph**2 / (16.0 * np.pi**2 * F_ph**2)
    L0_pole, _ = extract_loop_0_and_slopes(blkA_f1, blkA_f2, 0.0004, 0.0016, zD_pole, mN_ph, g_piND_ph, g1_ph, F_ph, 'consistent_zD')
    D0_lp_zD = L0_pole[2] - (16.0 / 3.0) * L0_pole[8]
    p2_0 = (Q2_grid[1] * blkA_p2[0] - Q2_grid[0] * blkA_p2[1]) / (Q2_grid[1] - Q2_grid[0])
    ddH1_piD = (197.0 / 270.0) * pD_ph * (mD_re - mN_ph)
    ddH2_piD = (245.0 / 324.0) * pD_ph * (mD_re - mN_ph)
    ddH3_piD = -(2393.0 / 1620.0) * pD_ph * (mD_re - mN_ph)
    dlog_Dm = np.log((mD_re / mN_ph)**2)
    dD0_mD = -4.0 * mD_re * (ddH1_piD + (2.0 / 3.0) * ddH3_piD)
    dD0_log = pD_ph * (p2_0[2] - (16.0 / 3.0) * p2_0[8]).real * dlog_Dm
    D3_gen_c = 0.125 * DN_rs
    dD_nuc_log = -(g_piND_ph**2 * mN_ph / (54.0 * np.pi**2 * F_ph**2)) * (12.0 * (mD_re - mN_ph) * np.log(mN_ph / mD_re))
    c8_muD = (DN_rs - (nl_1210['D_tot'] + dD_nuc_log)) / mN_ph

    print("\n  Renormalization-scheme reconciliation (both mass-weighted and unweighted core matching):")
    print(f"    Scheme-artifact shifts in pi-Delta D0_loop: mD-sub = {dD0_mD:+.4f}, ln(mD^2/mN^2) = {dD0_log:+.4f}, sum = {dD0_mD+dD0_log:+.4f}")
    for c_lbl, m_core, r_ref in [
        ("Mass-weighted core (c8*m_Delta) vs Scheme B_wt", mD_re, res_wt),
        ("Unweighted core    (c8*m_N)     vs Scheme B_unwt", mN_ph, res_un),
    ]:
        HD_A = (2.0 / 3.0 - c8_wD * m_core + 2.0 * D3_gen_c) / (4.0 * mD_re)
        D0_A = (2.0 / 3.0 - 4.0 * zD_pole * HD_A) + D0_lp_zD
        HD_Ap = HD_A - dD0_mD / (4.0 * mD_re)
        D0_Ap = (2.0 / 3.0 - 4.0 * zD_pole * HD_Ap) + D0_lp_zD
        HD_App = HD_A - (dD0_mD + dD0_log) / (4.0 * mD_re)
        D0_App = (2.0 / 3.0 - 4.0 * zD_pole * HD_App) + D0_lp_zD
        HD_bothD = (2.0 / 3.0 - c8_muD * m_core + 2.0 * D3_gen_c) / (4.0 * mD_re) - (dD0_mD + dD0_log) / (4.0 * mD_re)
        D0_bothD = (2.0 / 3.0 - 4.0 * zD_pole * HD_bothD) + D0_lp_zD
        H_ref = r_ref[0]; D0_ref = r_ref[3]['D0']
        print(f"    [{c_lbl}]")
        print(f"      Naive Scheme A  (unmatched mN-sub core)    : H_D={HD_A:+.4f} => D0(0) = {D0_A.real:+8.4f}{D0_A.imag:+8.4f}i")
        print(f"      Scheme A'       (mD-sub piD core, mu=mN)   : H_D={HD_Ap:+.4f} => D0(0) = {D0_Ap.real:+8.4f}{D0_Ap.imag:+8.4f}i")
        print(f"      Scheme A''      (symmetric mu_piD=mD core) : H_D={HD_App:+.4f} => D0(0) = {D0_App.real:+8.4f}{D0_App.imag:+8.4f}i")
        print(f"      Both-baryons    (both at mu=mD core)       : H_D={HD_bothD:+.4f} => D0(0) = {D0_bothD.real:+8.4f}{D0_bothD.imag:+8.4f}i")
        print(f"      Scheme B        (physical large-Nc match)  : H_D={H_ref[0]+2/3*H_ref[2]:+.4f} => D0(0) = {D0_ref.real:+8.4f}{D0_ref.imag:+8.4f}i")
        assert abs(D0_Ap.real - D0_ref.real) < 0.55 * abs(D0_A.real - D0_ref.real)
        assert abs(D0_App.real - D0_ref.real) < 0.25
        assert abs(D0_bothD.real - D0_ref.real) < 0.20

    # Symmetric-scale piN vs piD physical one-loop decomposition
    L0_piN, _ = extract_loop_0_and_slopes(blkA_f1, np.zeros_like(blkA_f2), 0.0004, 0.0016, zD_pole, mN_ph, g_piND_ph, 0.0, F_ph, 'consistent_zD')
    L0_piD_raw, _ = extract_loop_0_and_slopes(np.zeros_like(blkA_f1), blkA_f2, 0.0004, 0.0016, zD_pole, mN_ph, 0.0, g1_ph, F_ph, 'consistent_zD')
    L0_piD_sym = L0_piD_raw.copy()
    L0_piD_sym[1] -= 4.0 * zD_pole * ddH2_piD
    L0_piD_sym[2] -= 4.0 * zD_pole * ddH1_piD
    L0_piD_sym[7] -= 2.0 * zD_pole * ddH2_piD
    L0_piD_sym[8] += 0.5 * zD_pole * ddH3_piD
    L0_piD_sym += pD_ph * p2_0 * dlog_Dm
    D0_lp_piN = L0_piN[2] - (16.0 / 3.0) * L0_piN[8]
    D0_lp_piD_sym = L0_piD_sym[2] - (16.0 / 3.0) * L0_piD_sym[8]
    print(f"  Symmetric-scale D0 loop cancellation: piN={D0_lp_piN.real:+.3f}{D0_lp_piN.imag:+.3f}i, "
          f"piD(mD-sub,mu=mD)={D0_lp_piD_sym.real:+.3f}{D0_lp_piD_sym.imag:+.3f}i, "
          f"sum={(D0_lp_piN+D0_lp_piD_sym).real:+.3f}{(D0_lp_piN+D0_lp_piD_sym).imag:+.3f}i")

    # 4e. Exact bare-Lagrangian shift invariance
    d_sh = np.array([+0.5, -0.3, +0.8, -0.7, +0.4])
    f_orig = tree_GFFs(-0.04, zD_pole, *H_mid, strict_eps3=True)
    f_shft = (tree_GFFs(-0.04, zD_pole, *(H_mid - d_sh), strict_eps3=True)
              + tree_GFFs(-0.04, zD_pole, *d_sh, strict_eps3=True)
              - tree_GFFs(-0.04, zD_pole, 0, 0, 0, 0, 0, strict_eps3=True))
    bare_err = np.max(np.abs(f_orig - f_shft))
    print(f"  Bare-Lagrangian counterterm shift invariance |F_orig(zD)-F_shifted(zD)| = {bare_err:.2e}")
    assert bare_err < 1e-14

    # 4f. RG scale variation mu in [0.70, 0.93827, 1.210] GeV (Midpoint, Weighted, Unweighted)
    print("\n  RG scale variation mu in [0.70, 0.93827, 1.210] GeV (re-matched):")
    for m_lbl, mode_k in [("Combined Midpoint", 'mid'), ("Mass-weighted    ", 'wt'), ("Unweighted Eq.26 ", 'unwt')]:
        print(f"    [{m_lbl}]")
        for mu_v in [0.700, mN_ph, 1.210]:
            Hm, _, _, m0m, _, _, _, curm, _ = solve_and_eval(mode_k, mu_v=mu_v)
            m25m = kim_sun_multipoles(curm[6], -0.25, zD_pole)
            print(f"      mu={mu_v:.5f} GeV: H_D={Hm[0]+2/3*Hm[2]:+7.4f} | D0(0)={m0m['D0'].real:+7.4f}{m0m['D0'].imag:+7.4f}i | "
                  f"E2(0)={m0m['E2'].real:+6.4f}{m0m['E2'].imag:+6.4f}i | D0(-0.25)={m25m['D0'].real:+7.4f}{m25m['D0'].imag:+7.4f}i")

    # 4g. Cross-check across all 3 nucleon QCD datasets (BOTH weighted and unweighted!)
    DN_lat_z, DN_lat_dip = -3.35, -3.87
    sA_lat = 2 * 0.501 / (1.262**2) + 2 * 0.510 / (1.477**2)
    sJ_lat = 2 * 0.255 / (1.399**2) + 2 * 0.251 / (1.620**2)
    E0p_lat_z = sA_lat - DN_lat_z / (4.0 * 0.960**2)
    E0p_lat_d = sA_lat - DN_lat_dip / (4.0 * 0.960**2)
    def f2s(x):
        return f"{Decimal(f'{x:.10f}').quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):+6.2f}"
    def f2u(x):
        return f"{Decimal(f'{x:.10f}').quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):.2f}"

    print("\n  Cross-check across independent total (q+g) nucleon QCD datasets [WT | UNWT | MID]:")
    for dlbl, dnv, e0v, sjv in [
        ("Roy-Steiner (2411.13398, Primary)", DN_rs, E0p_N_rs, sJ_N_rs),
        ("Lattice z-exp  (2310.08484)      ", DN_lat_z, E0p_lat_z, sJ_lat),
        ("Lattice dipole (2310.08484)      ", DN_lat_dip, E0p_lat_d, sJ_lat),
        ("DDPM + Lattice (2602.19267)      ", -4.30, 2.02, 0.55),
    ]:
        Hw, _, _, m0w, _, _, _, _, _ = solve_and_eval('wt', DN_v=dnv, E0pN_v=e0v, sJN_v=sjv)
        Hu, _, _, m0u, _, _, _, _, _ = solve_and_eval('unwt', DN_v=dnv, E0pN_v=e0v, sJN_v=sjv)
        Hm, _, _, m0m, _, _, _, _, _ = solve_and_eval('mid', DN_v=dnv, E0pN_v=e0v, sJN_v=sjv)
        print(f"    {dlbl}: WT={f2s(m0w['D0'].real)}{f2s(m0w['D0'].imag)}i | "
              f"UNWT={f2s(m0u['D0'].real)}{f2s(m0u['D0'].imag)}i | "
              f"MID={f2s(m0m['D0'].real)}{f2s(m0m['D0'].imag)}i | E2={m0m['E2'].real:+.4f}{m0m['E2'].imag:+.4f}i")

    # ==========================================================================
    # SECTION 5: FINAL COMPLEX POLE PREDICTIONS & UNIFORM ERROR BUDGETS
    # ==========================================================================
    print("\n" + "=" * 88)
    print("SECTION 5: FINAL COMPLEX POLE PREDICTIONS & COMPLETELY UNIFORM ERROR BUDGETS")
    print("=" * 88)

    # Symmetric-scale physical loop vector across the ENTIRE Q^2_grid
    def sym_loop_components_grid():
        L_piN_g = np.zeros((len(Q2_grid), 10), dtype=complex)
        L_piD_g = np.zeros((len(Q2_grid), 10), dtype=complex)
        ddH4_piD_m = -(245.0 / 324.0) * pD_ph * (mD_re - mN_ph)
        for iq, q2 in enumerate(Q2_grid):
            tq = -q2
            L_piN_g[iq] = pN_ph * blkA_f1[iq] + eoms_CT_GFFs(tq, zD_pole, mN_ph, g_piND_ph, 0.0, F_ph, 'consistent_zD')
            ct_d = eoms_CT_GFFs(tq, zD_pole, mN_ph, 0.0, g1_ph, F_ph, 'consistent_zD')
            ct_d[0] += (ddH4_piD_m / zD_pole) * tq
            ct_d[1] -= 4.0 * zD_pole * ddH2_piD
            ct_d[2] -= 4.0 * zD_pole * ddH1_piD
            ct_d[6] += (ddH4_piD_m / (2.0 * zD_pole)) * tq
            ct_d[7] -= 2.0 * zD_pole * ddH2_piD
            ct_d[8] += 0.5 * zD_pole * ddH3_piD
            L_piD_g[iq] = pD_ph * (blkA_f2[iq] + blkA_p2[iq] * dlog_Dm) + ct_d
        return L_piN_g, L_piD_g

    L_piN_g, L_piD_g = sym_loop_components_grid()
    t1_g, t2_g = -Q2_grid[0], -Q2_grid[1]
    L_piN_0 = (t2_g * L_piN_g[0] - t1_g * L_piN_g[1]) / (t2_g - t1_g)
    L_piD_0 = (t2_g * L_piD_g[0] - t1_g * L_piD_g[1]) / (t2_g - t1_g)
    m_piN_0 = kim_sun_multipoles(L_piN_0, 0.0, zD_pole); m_piD_0 = kim_sun_multipoles(L_piD_0, 0.0, zD_pole)
    m_piN_1 = kim_sun_multipoles(L_piN_g[0], t1_g, zD_pole); m_piN_2 = kim_sun_multipoles(L_piN_g[1], t2_g, zD_pole)
    m_piD_1 = kim_sun_multipoles(L_piD_g[0], t1_g, zD_pole); m_piD_2 = kim_sun_multipoles(L_piD_g[1], t2_g, zD_pole)
    E0p_piN = (m_piN_2['E0'] - m_piN_1['E0']) / (t2_g - t1_g); E0p_piD = (m_piD_2['E0'] - m_piD_1['E0']) / (t2_g - t1_g)
    J1p_piN = (m_piN_2['J1'] - m_piN_1['J1']) / (t2_g - t1_g); J1p_piD = (m_piD_2['J1'] - m_piD_1['J1']) / (t2_g - t1_g)
    D0p_piN = (m_piN_2['D0'] - m_piN_1['D0']) / (t2_g - t1_g); D0p_piD = (m_piD_2['D0'] - m_piD_1['D0']) / (t2_g - t1_g)

    def quad_mag(a, b):
        return np.hypot(abs(a), abs(b))

    eps_pc = (mD_re - mN_ph) / 1.0  # = 0.27173
    let_piN = (L_piN_0[1] - 2.0 * L_piN_0[7]).real
    let_piD = (L_piD_0[1] - 2.0 * L_piD_0[7]).real
    L_let = quad_mag(let_piN, let_piD)

    v_names = ['H1', 'H2', 'H3', 'H4', 'H5', 'H_D',
               'Re D0', 'Im D0', 'Re D2', 'Im D2', 'Re D3', 'Im D3', 'Re E2', 'Im E2', 'Re J3', 'Im J3',
               "Re E0'", "Im E0'", "Re J1'", "Im J1'", "Re D0'", "Im D0'",
               'Re rE2', 'Im rE2',
               'Re F11', 'Im F11', 'Re F20', 'Im F20', 'Re F21', 'Im F21', 'Re F41', 'Im F41', 'Re F50', 'Im F50']

    def pack_vec(res):
        H, t0, st, m0, E0p, J1p, D0p, _, _ = res
        rE2 = 6.0 * E0p * (HBARC**2)
        return np.array([
            H[0], H[1], H[2], H[3], H[4], H[0] + (2.0 / 3.0) * H[2],
            m0['D0'].real, m0['D0'].imag, m0['D2'].real, m0['D2'].imag,
            m0['D3'].real, m0['D3'].imag, m0['E2'].real, m0['E2'].imag,
            m0['J3'].real, m0['J3'].imag,
            E0p.real, E0p.imag, J1p.real, J1p.imag, D0p.real, D0p.imag,
            rE2.real, rE2.imag,
            t0[1].real, t0[1].imag, t0[2].real, t0[2].imag,
            t0[3].real, t0[3].imag, t0[7].real, t0[7].imag, t0[8].real, t0[8].imag,
        ])

    vw_vec = pack_vec(res_wt)
    vu_vec = pack_vec(res_un)

    def compute_budget(mode, include_mass_wt=False):
        res0 = solve_and_eval(mode)
        v0 = pack_vec(res0)
        J_r0 = res0[8]

        def vh(kp, km):
            return 0.5 * np.abs(pack_vec(solve_and_eval(mode, **kp)) - pack_vec(solve_and_eval(mode, **km)))

        e_qcd = np.sqrt(
            vh(dict(DN_v=DN_rs + sDN_rs), dict(DN_v=DN_rs - sDN_rs))**2
            + vh(dict(E0pN_v=E0p_N_rs + sE0p_N_rs), dict(E0pN_v=E0p_N_rs - sE0p_N_rs))**2
            + vh(dict(sJN_v=sJ_N_rs + ssJ_N_rs), dict(sJN_v=sJ_N_rs - ssJ_N_rs))**2
        )
        e_Nc = np.sqrt(
            vh(dict(D3_frac=0.125 + 0.08), dict(D3_frac=0.125 - 0.08))**2
            + vh(dict(D0_shift=+0.51), dict(D0_shift=-0.51))**2
            + vh(dict(J3_shift=+0.05), dict(J3_shift=-0.05))**2
            + vh(dict(D2_shift=+0.25), dict(D2_shift=-0.25))**2
            + vh(dict(E0p_shift=+0.31), dict(E0p_shift=-0.31))**2
            + vh(dict(J1p_shift=+0.094), dict(J1p_shift=-0.094))**2
        )
        e_mwt = 0.5 * np.abs(vw_vec - vu_vec) if include_mass_wt else np.zeros_like(v0)
        e_g = np.sqrt(
            vh(dict(g_piND=1.40), dict(g_piND=1.30))**2
            + vh(dict(g1=g1_ph + 0.25), dict(g1=g1_ph - 0.25))**2
        )
        e_mu = vh(dict(mu_v=1.210), dict(mu_v=0.700))

        # Rigorous chiral O(eps^4) loop-truncation error:
        #   - Extracted LECs H1..H5, H_D absorb O(eps^4) shifts in the 5 matched loops via J_inv.
        #   - Directly matched real parts at t=0 (Re D0, Re D2, Re J3, Re J1', Re F20, Re F41, Re F50)
        #     are fixed by matching independently of the loop calculation -> ZERO chiral loop error at t=0!
        #   - Unmatched / loop-driven real parts (Re E2 & Re F11 via LET, Re E0' via 5/mD^2 Re E2,
        #     Re F21, Re D3, Re D0') and ALL imaginary parts carry full O(eps^4) loop-truncation errors.
        L_5 = np.array([
            quad_mag(m_piN_0['J3'].real, m_piD_0['J3'].real),
            quad_mag(m_piN_0['D2'].real, m_piD_0['D2'].real),
            quad_mag(m_piN_0['D0'].real, m_piD_0['D0'].real),
            quad_mag(E0p_piN.real, E0p_piD.real),
            quad_mag(J1p_piN.real, J1p_piD.real),
        ])
        J_inv = np.linalg.inv(J_r0)
        e_H_pc = np.sqrt((J_inv**2) @ ((eps_pc * L_5)**2))
        row_HD = J_inv[0] + (2.0 / 3.0) * J_inv[2]
        e_HD_pc = np.sqrt(np.sum((row_HD * (eps_pc * L_5))**2))

        L_vec = np.zeros(len(v0))
        L_vec[0:5] = e_H_pc / eps_pc
        L_vec[5] = e_HD_pc / eps_pc
        L_vec[6] = 0.0   # Re D0 (set by matching)
        L_vec[7] = abs(v0[7])
        L_vec[8] = 0.0   # Re D2 (set by matching)
        L_vec[9] = abs(v0[9])
        L_vec[10] = quad_mag(m_piN_0['D3'].real, m_piD_0['D3'].real)
        L_vec[11] = abs(v0[11])
        L_vec[12] = L_let / 6.0  # Re E2 (loop-driven via LET)
        L_vec[13] = abs(v0[13])
        L_vec[14] = 0.0  # Re J3 (set by matching)
        L_vec[15] = abs(v0[15])
        L_vec[16] = (5.0 / (mD_re**2)) * (L_let / 6.0)
        L_vec[17] = abs(v0[17])
        L_vec[18] = 0.0  # Re J1' (set by matching)
        L_vec[19] = abs(v0[19])
        L_vec[20] = quad_mag(D0p_piN.real, D0p_piD.real)
        L_vec[21] = abs(v0[21])
        L_vec[22] = 6.0 * (HBARC**2) * L_vec[16]
        L_vec[23] = abs(v0[23])
        L_vec[24] = L_let  # Re F11 = 2*Re F41(matched) + LET(loop)
        L_vec[25] = abs(v0[25])
        L_vec[26] = 0.0    # Re F20 (matched)
        L_vec[27] = abs(v0[27])
        L_vec[28] = quad_mag(L_piN_0[3].real, L_piD_0[3].real)
        L_vec[29] = abs(v0[29])
        L_vec[30] = 0.0    # Re F41 (matched)
        L_vec[31] = abs(v0[31])
        L_vec[32] = 0.0    # Re F50 (matched)
        L_vec[33] = abs(v0[33])

        e_chi = np.sqrt(e_mu**2 + (eps_pc * L_vec)**2)
        v_re1 = pack_vec(solve_and_eval(mode, f1_arr=blkF_f1[0:2], f2_arr=blkF_f2[0:2], p1_arr=None, p2_arr=None, zD=1.211 - 0.050j))
        v_im1 = pack_vec(solve_and_eval(mode, f1_arr=blkF_f1[2:4], f2_arr=blkF_f2[2:4], p1_arr=None, p2_arr=None, zD=1.210 - 0.051j))
        e_pole = np.sqrt((v_re1 - v0)**2 + (v_im1 - v0)**2)
        e_tot = np.sqrt(e_qcd**2 + e_Nc**2 + e_mwt**2 + e_g**2 + e_chi**2 + e_pole**2)
        return v0, e_tot, e_qcd, e_Nc, e_mwt, e_g, e_chi, e_pole

    b_mid = compute_budget('mid', include_mass_wt=True)
    b_wt = compute_budget('wt', include_mass_wt=False)
    b_un = compute_budget('unwt', include_mass_wt=False)

    # Assert exact zero loop-sensitivity (g,g1 = 0 and Chiral = 0) on matched Re D0(0)!
    for b_obj in (b_mid, b_wt, b_un):
        assert b_obj[5][6] < 1e-13 and b_obj[6][6] < 1e-13

    print("\n  [5A] COMBINED MIDPOINT PREDICTIONS (folding m_Delta/m_N-weighted vs unweighted MassWt spread):")
    print(f"  {'Quantity':8s} | {'Central':>9s} | {'+-Tot':>7s} | {'QCD':>6s} | {'1/Nc':>6s} | {'MassWt':>6s} | {'g,g1':>6s} | {'Chiral':>6s} | {'Pole':>6s}")
    print("  " + "-" * 85)
    v0_m, et_m, eq_m, en_m, emw_m, eg_m, ec_m, ep_m = b_mid
    for i, nm in enumerate(v_names):
        print(f"  {nm:8s} | {v0_m[i]:+9.4f} | {et_m[i]:7.4f} | {eq_m[i]:6.4f} | {en_m[i]:6.4f} | {emw_m[i]:6.4f} | {eg_m[i]:6.4f} | {ec_m[i]:6.4f} | {ep_m[i]:6.4f}")

    print("\n  [5B] SIDE-BY-SIDE PRESCRIPTION BREAKDOWN (all quantities affected by Condition 3 mass weighting):")
    print(f"  {'Quantity':8s} | {'Weighted (mD/mN)':>19s} | {'Unweighted (Eq.26)':>19s} | {'Combined Midpoint':>19s} | {'HalfSpread':>10s}")
    print("  " + "-" * 88)
    for i, nm in enumerate(v_names):
        if emw_m[i] > 1e-6 or nm in ('H2', 'H3'):
            print(f"  {nm:8s} | {b_wt[0][i]:+9.4f} +- {b_wt[1][i]:6.4f} | {b_un[0][i]:+9.4f} +- {b_un[1][i]:6.4f} | "
                  f"{b_mid[0][i]:+9.4f} +- {b_mid[1][i]:6.4f} | {emw_m[i]:10.4f}")

    # Real vs complex pole shift comparison (for mid, wt, unwt!)
    print("\n  Complex-pole shift (fixed matched LECs H):")
    for m_lbl, H_u, r_u in [("Combined Midpoint", H_mid, res_mid), ("Mass-weighted    ", H_wt, res_wt), ("Unweighted Eq.26 ", H_un, res_un)]:
        _, _, m0_re1210, _, _, _ = eval_full_pole(H_u, blkB_f1, blkB_f2, mD_re, mN_ph, g_piND_ph, g1_ph, F_ph)
        _, _, m0_re1232, _, _, _ = eval_full_pole(H_u, blkC_f1, blkC_f2, mD_bw, mN_ph, g_piND_ph, g1_ph, F_ph)
        sh_1210 = r_u[3]['D0'] - m0_re1210['D0']
        print(f"    {m_lbl}: zD={r_u[3]['D0'].real:+7.4f}{r_u[3]['D0'].imag:+7.4f}i | "
              f"real(1.210)={m0_re1210['D0'].real:+7.4f}{m0_re1210['D0'].imag:+7.4f}i "
              f"(shift={sh_1210.real:+.4f}{sh_1210.imag:+.4f}i) | BW(1.232)={m0_re1232['D0'].real:+7.4f}{m0_re1232['D0'].imag:+7.4f}i")

    # Spacelike pole form factors F_ij(Q^2; zD) & D0(Q^2; zD) for Q^2 in [0, 0.25] GeV^2
    Q2_rep = np.array([0.0, 0.01, 0.04, 0.09, 0.16, 0.25])
    def eval_curves_and_D0(mode, **kw):
        _, t0_k, _, _, _, _, _, cur_k, _ = solve_and_eval(mode, **kw)
        F_out = np.vstack([t0_k[None, :], cur_k[2:]])
        D0_out = np.array([kim_sun_multipoles(F_out[i], -Q2_rep[i], zD_pole)['D0'] for i in range(6)])
        return F_out, D0_out

    Fw_rep, Dw_rep = eval_curves_and_D0('wt')
    Fu_rep, Du_rep = eval_curves_and_D0('unwt')
    F0_rep, D0_rep = eval_curves_and_D0('mid')

    var_pairs = [
        (dict(DN_v=DN_rs + sDN_rs), dict(DN_v=DN_rs - sDN_rs)),
        (dict(E0pN_v=E0p_N_rs + sE0p_N_rs), dict(E0pN_v=E0p_N_rs - sE0p_N_rs)),
        (dict(sJN_v=sJ_N_rs + ssJ_N_rs), dict(sJN_v=sJ_N_rs - ssJ_N_rs)),
        (dict(D3_frac=0.125 + 0.08), dict(D3_frac=0.125 - 0.08)),
        (dict(D0_shift=+0.51), dict(D0_shift=-0.51)),
        (dict(J3_shift=+0.05), dict(J3_shift=-0.05)),
        (dict(D2_shift=+0.25), dict(D2_shift=-0.25)),
        (dict(E0p_shift=+0.31), dict(E0p_shift=-0.31)),
        (dict(J1p_shift=+0.094), dict(J1p_shift=-0.094)),
        (dict(g_piND=1.40), dict(g_piND=1.30)),
        (dict(g1=g1_ph + 0.25), dict(g1=g1_ph - 0.25)),
        (dict(mu_v=1.210), dict(mu_v=0.700)),
    ]
    # Start with MassWt half-spread variance:
    eF_re2 = (0.5 * (Fw_rep.real - Fu_rep.real))**2
    eF_im2 = (0.5 * (Fw_rep.imag - Fu_rep.imag))**2
    eD_re2 = (0.5 * (Dw_rep.real - Du_rep.real))**2
    eD_im2 = (0.5 * (Dw_rep.imag - Du_rep.imag))**2

    for kp, km in var_pairs:
        Fp, Dp = eval_curves_and_D0('mid', **kp)
        Fm, Dm = eval_curves_and_D0('mid', **km)
        eF_re2 += (0.5 * (Fp.real - Fm.real))**2
        eF_im2 += (0.5 * (Fp.imag - Fm.imag))**2
        eD_re2 += (0.5 * (Dp.real - Dm.real))**2
        eD_im2 += (0.5 * (Dp.imag - Dm.imag))**2

    # Higher-order H5 truncation (full Eq.18 vs strict O(eps^3)):
    F_ns, D_ns = eval_curves_and_D0('mid', strict_eps3=False)
    eF_re2 += (F_ns.real - F0_rep.real)**2
    eF_im2 += (F_ns.imag - F0_rep.imag)**2
    eD_re2 += (D_ns.real - D0_rep.real)**2
    eD_im2 += (D_ns.imag - D0_rep.imag)**2

    # Symmetric-scale O(eps^4) loop truncation (strictly consistent with zero loop error on matched t=0 real parts!):
    L_piN_rep = np.vstack([L_piN_0[None, :], L_piN_g[2:]])
    L_piD_rep = np.vstack([L_piD_0[None, :], L_piD_g[2:]])
    for iq, q2 in enumerate(Q2_rep):
        for idx_f in CONSERVED:
            if idx_f in (2, 7, 8):
                l_mag_f = quad_mag((L_piN_rep[iq, idx_f] - L_piN_rep[0, idx_f]).real,
                                   (L_piD_rep[iq, idx_f] - L_piD_rep[0, idx_f]).real)
                q_trunc = eps_pc * q2 * abs(F0_rep[0, idx_f].real)
            elif idx_f == 1:
                l_mag_f = quad_mag(let_piN + (L_piN_rep[iq, 1] - L_piN_rep[0, 1]).real,
                                   let_piD + (L_piD_rep[iq, 1] - L_piD_rep[0, 1]).real)
                q_trunc = eps_pc * q2 * abs(F0_rep[0, 1].real)
            elif idx_f == 3:
                l_mag_f = quad_mag(L_piN_rep[iq, 3].real, L_piD_rep[iq, 3].real)
                q_trunc = 0.0
            else:
                l_mag_f = quad_mag(L_piN_rep[iq, idx_f].real, L_piD_rep[iq, idx_f].real)
                q_trunc = eps_pc * (q2**2) * abs(F0_rep[0, idx_f].real)
            eF_re2[iq, idx_f] += (eps_pc * l_mag_f)**2 + q_trunc**2
            eF_im2[iq, idx_f] += (eps_pc * abs(F0_rep[iq, idx_f].imag))**2
        mN_q = kim_sun_multipoles(L_piN_rep[iq], -q2, zD_pole)
        mD_q = kim_sun_multipoles(L_piD_rep[iq], -q2, zD_pole)
        mN_0 = kim_sun_multipoles(L_piN_rep[0], 0.0, zD_pole)
        mD_0 = kim_sun_multipoles(L_piD_rep[0], 0.0, zD_pole)
        l_mag_D0 = quad_mag((mN_q['D0'] - mN_0['D0']).real, (mD_q['D0'] - mD_0['D0']).real)
        q_trunc_D0 = eps_pc * q2 * abs(D0_rep[0].real)
        eD_re2[iq] += (eps_pc * l_mag_D0)**2 + q_trunc_D0**2
        eD_im2[iq] += (eps_pc * abs(D0_rep[iq].imag))**2

    eD_re2 += ep_m[6]**2; eD_im2 += ep_m[7]**2
    for idx_v, idx_f in [(24, 1), (26, 2), (28, 3), (30, 7), (32, 8)]:
        eF_re2[:, idx_f] += ep_m[idx_v]**2
        eF_im2[:, idx_f] += ep_m[idx_v + 1]**2

    eF_re = np.sqrt(eF_re2); eF_im = np.sqrt(eF_im2)
    eD_re = np.sqrt(eD_re2); eD_im = np.sqrt(eD_im2)

    # Assert exact Q^2 = 0 continuity between forward table and spacelike table!
    assert abs(eD_re[0] - et_m[6]) < 1e-12 and abs(eD_im[0] - et_m[7]) < 1e-12
    for idx_v, idx_f in [(24, 1), (26, 2), (28, 3), (30, 7), (32, 8)]:
        assert abs(eF_re[0, idx_f] - et_m[idx_v]) < 1e-12
        assert abs(eF_im[0, idx_f] - et_m[idx_v + 1]) < 1e-12

    print("\n  Spacelike pole form factors F_ij(Q^2; zD) & D0(Q^2; zD) [Combined Midpoint, 0 <= Q^2 <= 0.25 GeV^2]:")
    for iq, q2 in enumerate(Q2_rep):
        print(f"    Q^2 = {q2:.2f} GeV^2:")
        for idx_f in CONSERVED:
            print(f"      {NAMES[idx_f]:4s}: Re = {F0_rep[iq, idx_f].real:+8.4f} +- {eF_re[iq, idx_f]:6.4f} | "
                  f"Im = {F0_rep[iq, idx_f].imag:+8.4f} +- {eF_im[iq, idx_f]:6.4f}")
        print(f"      D0  : Re = {D0_rep[iq].real:+8.4f} +- {eD_re[iq]:6.4f} | "
              f"Im = {D0_rep[iq].imag:+8.4f} +- {eD_im[iq]:6.4f} "
              f"[wt: {f2s(Dw_rep[iq].real).strip()}{f2s(Dw_rep[iq].imag).strip()}i, "
              f"unwt: {f2s(Du_rep[iq].real).strip()}{f2s(Du_rep[iq].imag).strip()}i]")

    print("\n  Spacelike D0(Q^2; zD), F20(Q^2; zD), & F10(Q^2; zD) side-by-side (Mass-weighted vs Unweighted):")
    print(f"    {'Q^2':>5s} | {'D0_wt(Q^2)':>17s} | {'D0_unwt(Q^2)':>17s} | {'D0_wt(Q2)-D0_wt(0)':>19s} | {'D0_un(Q2)-D0_un(0)':>19s}")
    print("    " + "-" * 86)
    for iq, q2 in enumerate(Q2_rep):
        dw_d = Dw_rep[iq] - Dw_rep[0]; du_d = Du_rep[iq] - Du_rep[0]
        print(f"    {q2:5.2f} | {Dw_rep[iq].real:+8.4f}{Dw_rep[iq].imag:+8.4f}i | {Du_rep[iq].real:+8.4f}{Du_rep[iq].imag:+8.4f}i | "
              f"{dw_d.real:+8.4f}{dw_d.imag:+8.4f}i   | {du_d.real:+8.4f}{du_d.imag:+8.4f}i")
    print(f"    {'Q^2':>5s} | {'F20_wt(Q^2)':>17s} | {'F20_unwt(Q^2)':>17s} | {'F10_wt(Q^2)':>19s} | {'F10_unwt(Q^2)':>19s}")
    print("    " + "-" * 86)
    for iq, q2 in enumerate(Q2_rep):
        print(f"    {q2:5.2f} | {Fw_rep[iq,2].real:+8.4f}{Fw_rep[iq,2].imag:+8.4f}i | {Fu_rep[iq,2].real:+8.4f}{Fu_rep[iq,2].imag:+8.4f}i | "
              f"{Fw_rep[iq,0].real:+8.4f}{Fw_rep[iq,0].imag:+8.4f}i   | {Fu_rep[iq,0].real:+8.4f}{Fu_rep[iq,0].imag:+8.4f}i")

    # Pion-mass evolution & Lattice QCD (2107.10368, m_pi=450 MeV) consistency table
    print("\n  Pion-mass evolution with quark-mass-independent LECs (fixed mN_ren=mN_ph, F_0=F_ph, mu=mN_ph):")
    for m_lbl, H_u in [("Combined Midpoint LECs", H_mid), ("Mass-weighted LECs    ", H_wt), ("Unweighted Eq.26 LECs ", H_un)]:
        print(f"    [{m_lbl}]")
        print(f"    {'Ensemble':24s} | {'D0(0)':>16s} | {'E2(0)':>8s} | {'J3(0)':>8s} | {'E0p(0)':>8s} | {'J1p(0)':>8s} | {'F21(0)':>15s} | {'D3(0)':>13s}")
        print("    " + "-" * 116)
        for elbl, f1e, f2e, zde in [
            ("Physical pole 139.6 MeV", blkA_f1, blkA_f2, zD_pole),
            ("Lattice       169   MeV", blkD_f1, blkD_f2, 1.245),
            ("Lattice       450   MeV", blkE_f1, blkE_f2, 1.485),
        ]:
            t0e, _, m0e, E0pe, J1pe, _ = eval_full_pole(H_u, f1e, f2e, zde, mN_ph, g_piND_ph, g1_ph, F_ph)
            print(f"    {elbl:24s} | {m0e['D0'].real:+7.3f}{m0e['D0'].imag:+7.3f}i | {m0e['E2'].real:+8.3f} | "
                  f"{m0e['J3'].real:+8.3f} | {E0pe.real:+8.3f} | {J1pe.real:+8.3f} | "
                  f"{t0e[3].real:+7.2f}{t0e[3].imag:+6.2f}i | {m0e['D3'].real:+6.2f}{m0e['D3'].imag:+5.2f}i")

    # Summary headline assertion
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t_wall0:.2f} s.")
    print(f"HEADLINE COMBINED RESULT : D_0(0; z_Delta) = ({f2s(v0_m[6]).strip()} +- {f2u(et_m[6])}) + i ({f2s(v0_m[7]).strip()} +- {f2u(et_m[7])})")
    print(f"  Mass-weighted choice   : D_0(0; z_Delta) = ({f2s(b_wt[0][6]).strip()} +- {f2u(b_wt[1][6])}) + i ({f2s(b_wt[0][7]).strip()} +- {f2u(b_wt[1][7])})  [Re D0 = (Re zD/mN - 0.25)*D0(N)]")
    print(f"  Unweighted (Eq. 26)    : D_0(0; z_Delta) = ({f2s(b_un[0][6]).strip()} +- {f2u(b_un[1][6])}) + i ({f2s(b_un[0][7]).strip()} +- {f2u(b_un[1][7])})  [Re D0 = (1 - 0.25)*D0(N)]")
    print(f"PARAMETER-FREE LOOP LET  : F11(0)-2*F41(0) = {L0_pole[1].real - 2*L0_pole[7].real:+.4f} {L0_pole[1].imag - 2*L0_pole[7].imag:+.4f}i")
    print("=" * 88)


if __name__ == '__main__':
    main()
