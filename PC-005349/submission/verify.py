#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-005349 (Revision 1):
Nonperturbative renormalization and consistent power counting for chiral
nucleon-nucleon scattering amplitudes.

Addresses all three reviewer requests on issue #11802:
  1. Complete redone evidence for Theorem 3 (LO renormalized at every cutoff,
     corrected fac = -1/(k cos 2eps) normalization, 16-radius multi-branch and
     single-continuous-branch scans in 3S1-3D1 comparing physical Q^2 3-CT vs
     2-CT, cancellation-free variational ODE in 3S1-3D1 and 3P2-3F2 down to
     Rc = 0.0058 fm with dual rtol & r0 checks, and mesh-converged separable
     p-space scan explicitly separating isolated/paired GEC poles at 23.89 &
     ~27.1 GeV from the off-pole crossover onset at 29-32 GeV).
  2. Complete dense Rc cutoff-variation audit across all 9 channels (including
     eps1, eps2, 3F2, 3D1, 1S0) at E_lab = 50, 100, 150 MeV and deuteron
     observables, explicitly showing failures on the old domain Rc <= 0.30 fm
     and strict passes across all channels on the narrowed domain Rc <= 0.06 fm.
  3. Exact GEC-free proofs matched to both regulators and fit conditions:
     Theorem 1A (momentum-space Gaussian local LO + unregulated contacts, with
     direct NLO Q^2 calculations in 3P0 and 3S1-3D1) and Proposition 1B
     (coordinate-space QR boundary condition actually used in Check 4, comparing
     unconditionally GEC-free eigenphase-sum fits with single-bar-phase fits
     and auditing |a2*tan(eps)/a1| << 1 across Rc in [0.005, 0.30] fm).

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Exit status 0 iff all analytical and numerical assertions pass.
"""

import time
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.special import roots_legendre, spherical_jn, spherical_yn, kn
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline

T_START = time.time()

# ==============================================================================
# PHYSICAL CONSTANTS (Thim et al. 2402.15325 / Reinert et al. 1711.08821)
# ==============================================================================
HBARC = 197.3269804     # MeV fm
MN_MEV = 938.918        # MeV
MPI_MEV = 138.039       # MeV
FPI_MEV = 92.1          # MeV
GA = 1.29
MP_MEV, MNN_MEV = 938.272, 939.565
C1_GEV, C3_GEV, C4_GEV = -0.74, -3.61, 2.44  # Roy-Steiner NLO piN LECs

MN_FM = MN_MEV / HBARC
MPI_FM = MPI_MEV / HBARC
FPI_FM = FPI_MEV / HBARC
C1_FM = C1_GEV * 1e-3 * HBARC
C3_FM = C3_GEV * 1e-3 * HBARC
C4_FM = C4_GEV * 1e-3 * HBARC
LAM_PI_FM = (MPI_FM**3 / (12.0 * np.pi)) * (GA / (2.0 * FPI_FM))**2

# Singular tensor length scales (-a3A/r^3 attractive, +a3R/r^3 repulsive):
A3A_3S1_FM = 3.0 * MN_FM * GA**2 / (8.0 * np.pi * FPI_FM**2)  # 4.3387 fm
A3R_3S1_FM = 2.0 * A3A_3S1_FM                                 # 8.6773 fm
A3A_3P2_FM = MN_FM * GA**2 / (4.0 * np.pi * FPI_FM**2)        # 2.8924 fm
A3R_3P2_FM = 0.5 * A3A_3P2_FM                                 # 1.4462 fm
A3_3P0_FM = A3A_3P2_FM                                        # 2.8924 fm

# Deuteron experimental values (nucl-th/0504067 Table I):
BD_EXP = 2.224575  # MeV
GAMMA_D = np.sqrt(MN_MEV * BD_EXP) / HBARC  # 0.231538 fm^-1
DEUT_EXP = dict(eta=0.0256, A_S=0.8846, r_m=1.9754, Q_d=0.2859)

# Empirical np phase shifts (deg) from Reinert, Krebs & Epelbaum 1711.08821:
EMP = {
    '1S0':  {1: 62.02, 5: 63.51, 10: 59.78, 25: 50.58, 50: 39.95, 100: 25.67, 150: 15.52, 200: 7.59},
    '3S1':  {1: 147.74, 5: 118.17, 10: 102.59, 25: 80.57, 50: 62.64, 100: 42.99, 150: 30.50, 200: 21.20},
    '3D1':  {1: -0.01, 5: -0.18, 10: -0.68, 25: -2.82, 50: -6.47, 100: -12.28, 150: -16.47, 200: -19.57},
    'eps1': {1: 0.11, 5: 0.67, 10: 1.16, 25: 1.77, 50: 2.05, 100: 2.29, 150: 2.54, 200: 2.81},
    '3P0':  {1: 0.18, 5: 1.65, 10: 3.72, 25: 8.33, 50: 11.02, 100: 8.76, 150: 3.95, 200: -1.02},
    '3P2':  {1: 0.02, 5: 0.26, 10: 0.73, 25: 2.60, 50: 5.90, 100: 10.94, 150: 13.92, 200: 15.63},
    '3F2':  {1: 0.00, 5: 0.00, 10: 0.01, 25: 0.09, 50: 0.31, 100: 0.75, 150: 1.07, 200: 1.20},
    'eps2': {1: 0.00, 5: -0.05, 10: -0.18, 25: -0.75, 50: -1.61, 100: -2.55, 150: -2.82, 200: -2.76},
    '3D2':  {1: 0.01, 5: 0.22, 10: 0.85, 25: 3.72, 50: 8.97, 100: 17.23, 150: 22.12, 200: 24.65},
}

GL_X, GL_W = roots_legendre(16)

def Tlab_to_k_MeV(Tlab):
    return np.sqrt(MP_MEV**2 * Tlab * (2*MNN_MEV + Tlab) / ((MNN_MEV + MP_MEV)**2 + 2*MP_MEV*Tlab))

def Tlab_to_k_fm(Tlab):
    return Tlab_to_k_MeV(Tlab) / HBARC

# ==============================================================================
# MOMENTUM-SPACE HELPERS (THEOREMS 1A, 2, 3)
# ==============================================================================
def make_local_grid(Lam, N=85, pmax_mult=12.0):
    x1, w1 = roots_legendre(N)
    p1 = Lam * (x1 + 1.0); wp1 = Lam * w1
    x2, w2 = roots_legendre(N // 2)
    p2 = 2*Lam + 2*Lam * (x2 + 1.0); wp2 = 2*Lam * w2
    x3, w3 = roots_legendre(N // 2)
    pmax = pmax_mult * Lam
    p3 = 6*Lam + 0.5*(pmax - 6*Lam) * (x3 + 1.0); wp3 = 0.5*(pmax - 6*Lam) * w3
    return np.concatenate([p1, p2, p3]), np.concatenate([wp1, wp2, wp3]), pmax

def ang_quad_clustered(nz=80):
    x, wx = roots_legendre(nz)
    s = 0.5 * (x + 1.0)
    u = 2.0 * s**4
    wu = 8.0 * s**3 * 0.5 * wx
    return 1.0 - u, u, wu

def make_sep_grid_clean(Lam, N=250):
    """Multi-panel radial grid up to 2.0*Lam (exp(-2^6) = 1.6e-28) for separable exp(-(p/Lam)^6)."""
    edges = [0.0, 200.0, 600.0, 2000.0, 0.25*Lam, 0.7*Lam, 1.3*Lam, 2.0*Lam]
    edges = sorted(set([e for e in edges if e <= 2.0*Lam + 1e-9]))
    clean = [edges[0]]
    for e in edges[1:]:
        if e - clean[-1] > 1.0:
            clean.append(e)
    n_per = max(16, N // (len(clean) - 1))
    ps, wps = [], []
    for a, b in zip(clean[:-1], clean[1:]):
        x, w = roots_legendre(n_per)
        ps.append(a + 0.5*(b-a)*(x+1)); wps.append(0.5*(b-a)*w)
    return np.concatenate(ps), np.concatenate(wps), clean[-1]

def V_3P0_local(p_prime, p, Lam, C0, reg_kind='gaussian', dip_n=4, nz=72):
    z, u, wu = ang_quad_clustered(nz)
    pp = p_prime[:, None, None]; p0 = p[None, :, None]; zz = z[None, None, :]
    q2 = (pp - p0)**2 + 2.0*pp*p0*u[None, None, :]
    reg = np.exp(-q2 / Lam**2) if reg_kind == 'gaussian' else (Lam**2 / (Lam**2 + q2))**dip_n
    c = 1.0 / (4.0 * np.pi**2)
    V_sq_ope = -(GA / (2.0 * FPI_MEV))**2 / (q2 + MPI_MEV**2) * reg
    V_ope = c * np.sum(-((pp**2 + p0**2)*zz - 2.0*pp*p0) * V_sq_ope * wu[None, None, :], axis=2)
    # Local 3P0 LO contact (Gasparyan-Epelbaum 2210.16225 Eqs. (412)-(415)):
    V_C = -q2 / (32.0 * np.pi) * reg
    V_sq_ct = (1.0 / (16.0 * np.pi)) * reg
    V_SL_ct = (-1.0 / (8.0 * np.pi)) * reg
    int_ct = zz*(2.0*V_C) - ((pp**2 + p0**2)*zz - 2.0*pp*p0)*V_sq_ct + pp*p0*(zz**2 - 1.0)*V_SL_ct
    V_ct = c * np.sum(int_ct * wu[None, None, :], axis=2)
    return V_ope + C0 * V_ct

def V2pi_3P0_local(p_prime, p, Lam, nz=64):
    z, u, wu = ang_quad_clustered(nz)
    pp = p_prime[:, None, None]; p0 = p[None, :, None]; zz = z[None, None, :]
    q2 = (pp - p0)**2 + 2.0*pp*p0*u[None, None, :]
    q = np.sqrt(np.maximum(q2, 1e-24)); w = np.sqrt(4.0*MPI_MEV**2 + q2)
    Lq = np.where(q > 1e-6, (w/q)*np.arcsinh(q/(2.0*MPI_MEV)), 1.0 + q2/(12.0*MPI_MEV**2))
    WC = -(Lq/(384.0*np.pi**2*FPI_MEV**4))*(
        4*MPI_MEV**2*(5*GA**4 - 4*GA**2 - 1) + q2*(23*GA**4 - 10*GA**2 - 1) + 48*GA**4*MPI_MEV**4/w**2)
    VS = (3.0*GA**4*Lq*q2)/(64.0*np.pi**2*FPI_MEV**4)
    VT = -(3.0*GA**4*Lq)/(64.0*np.pi**2*FPI_MEV**4)
    reg = np.exp(-q2 / Lam**2); c = 1.0/(4.0*np.pi**2)
    return c * np.sum((zz*(WC + VS)*reg - ((pp**2 + p0**2)*zz - 2.0*pp*p0)*VT*reg) * wu[None, None, :], axis=2)

def V1pi_3S1_p(p_prime, p, Lam, reg_type='separable', reg_pow=6, nz=72,
               mpi_=MPI_MEV, fpi_=FPI_MEV, gA_=GA):
    z, u, wu = ang_quad_clustered(nz)
    pp = p_prime[:, None, None]; p0 = p[None, :, None]
    q2 = (pp - p0)**2 + 2.0*pp*p0*u[None, None, :]
    fq = 3.0 * (gA_ / (2.0 * fpi_))**2 / (q2 + mpi_**2)
    if reg_type == 'local':
        fq = fq * np.exp(-q2 / Lam**2)
    P0 = np.ones_like(z); P1 = z; P2 = 0.5*(3*z**2 - 1)
    I0 = np.sum(fq*(wu*P0)[None, None, :], axis=2)
    I1 = np.sum(fq*(wu*P1)[None, None, :], axis=2)
    I2 = np.sum(fq*(wu*P2)[None, None, :], axis=2)
    c = 1.0 / (4.0*np.pi**2)
    pp2 = p_prime[:, None]**2; p02 = p[None, :]**2; pp_p = p_prime[:, None]*p[None, :]
    sJ = 2.0*np.sqrt(2.0)/3.0
    V_SS = (c/3.0)*((pp2 + p02)*I0 - 2*pp_p*I1)
    V_DD = (c/3.0)*(-(pp2 + p02)*I2 + 2*pp_p*I1)
    V_SD = -c*sJ*(p02*I0 + pp2*I2 - 2*pp_p*I1)
    V_DS = -c*sJ*(pp2*I0 + p02*I2 - 2*pp_p*I1)
    if reg_type == 'separable':
        reg = np.outer(np.exp(-(p_prime/Lam)**reg_pow), np.exp(-(p/Lam)**reg_pow))
        V_SS *= reg; V_SD *= reg; V_DS *= reg; V_DD *= reg
    return V_SS, V_SD, V_DS, V_DD

def V2pi_3S1_p(p_prime, p, Lam, reg_type='separable', reg_pow=6, nz=72):
    z, u, wu = ang_quad_clustered(nz)
    pp = p_prime[:, None, None]; p0 = p[None, :, None]
    q2 = (pp - p0)**2 + 2.0*pp*p0*u[None, None, :]
    q = np.sqrt(np.maximum(q2, 1e-24)); w = np.sqrt(4.0*MPI_MEV**2 + q2)
    Lq = np.where(q > 1e-6, (w/q)*np.arcsinh(q/(2.0*MPI_MEV)), 1.0 + q2/(12.0*MPI_MEV**2))
    WC = -(Lq/(384.0*np.pi**2*FPI_MEV**4))*(
        4*MPI_MEV**2*(5*GA**4 - 4*GA**2 - 1) + q2*(23*GA**4 - 10*GA**2 - 1) + 48*GA**4*MPI_MEV**4/w**2)
    VS = (3.0*GA**4*Lq*q2)/(64.0*np.pi**2*FPI_MEV**4)
    VT = -(3.0*GA**4*Lq)/(64.0*np.pi**2*FPI_MEV**4)
    Vc = -3.0*WC + VS; Vt = VT
    if reg_type == 'local':
        regq = np.exp(-q2 / Lam**2); Vc = Vc * regq; Vt = Vt * regq
    P0 = np.ones_like(z); P1 = z; P2 = 0.5*(3*z**2 - 1); c = 1.0/(4.0*np.pi**2)
    Ic0 = np.sum(Vc*(wu*P0)[None,None,:], axis=2); Ic2 = np.sum(Vc*(wu*P2)[None,None,:], axis=2)
    It0 = np.sum(Vt*(wu*P0)[None,None,:], axis=2); It1 = np.sum(Vt*(wu*P1)[None,None,:], axis=2)
    It2 = np.sum(Vt*(wu*P2)[None,None,:], axis=2)
    pp2 = p_prime[:,None]**2; p02 = p[None,:]**2; pp_p = p_prime[:,None]*p[None,:]
    sJ = 2.0*np.sqrt(2.0)/3.0
    V_SS = c*Ic0 + (c/3.0)*((pp2+p02)*It0 - 2*pp_p*It1)
    V_DD = c*Ic2 + (c/3.0)*(-(pp2+p02)*It2 + 2*pp_p*It1)
    V_SD = -c*sJ*(p02*It0 + pp2*It2 - 2*pp_p*It1)
    V_DS = -c*sJ*(pp2*It0 + p02*It2 - 2*pp_p*It1)
    if reg_type == 'separable':
        reg = np.outer(np.exp(-(p_prime/Lam)**reg_pow), np.exp(-(p/Lam)**reg_pow))
        V_SS *= reg; V_SD *= reg; V_DS *= reg; V_DD *= reg
    return V_SS, V_SD, V_DS, V_DD

def fit_C0_3S1_sep(Lam, k_fit, targ_d1, reg_pow=6, N=100, nz=64,
                   mN_=MN_MEV, mpi_=MPI_MEV, fpi_=FPI_MEV, gA_=GA):
    p, wp, pmax = make_sep_grid_clean(Lam, N); M = len(p); p_all = np.append(p, k_fit)
    V_SS, V_SD, V_DS, V_DD = V1pi_3S1_p(p_all, p_all, Lam, 'separable', reg_pow, nz, mpi_, fpi_, gA_)
    V_pi = np.block([[V_SS, V_SD], [V_DS, V_DD]])
    G1 = np.zeros(M+1, dtype=complex)
    G1[:M] = wp*(p**2)*mN_/(k_fit**2 - p**2)
    G1[M] = mN_*(k_fit**2)*(-np.sum(wp/(k_fit**2-p**2)) + np.log((pmax+k_fit)/(pmax-k_fit))/(2*k_fit) - 1j*np.pi/(2*k_fit))
    G_diag = np.concatenate([G1, G1])
    A = np.eye(2*(M+1), dtype=complex) - V_pi*G_diag[None,:]
    f = np.exp(-(p_all/Lam)**reg_pow); f_vec = np.concatenate([f, np.zeros(M+1)])
    sol = np.linalg.solve(A, np.column_stack([V_pi[:, M], f_vec]))
    Tpi_on = sol[M,0]; chi = sol[:,1]; chi_on = chi[M]; Iff = np.sum(f_vec*G_diag*chi)
    z0 = np.exp(-2j*targ_d1)*(1.0 - 1j*np.pi*mN_*k_fit*Tpi_on)
    z1 = np.exp(-2j*targ_d1)*(-1j*np.pi*mN_*k_fit*chi_on**2)
    roots = np.roots([(-(z1-z0*Iff)*np.conj(Iff)).imag, (z1-2*z0*Iff.real).imag, z0.imag])
    for r in roots:
        if abs(r.imag) < 1e-10:
            rr = r.real
            S11 = 1.0 - 1j*np.pi*mN_*k_fit*(Tpi_on + rr*chi_on**2/(1.0 - rr*Iff))
            if (np.exp(-2j*targ_d1)*S11).real > 0:
                return rr
    raise RuntimeError("C0 root not found")

def eval_3S1_sep_k(k, Lam, C0, reg_pow=6, N=100, nz=64, do_tpe=False,
                   mN_=MN_MEV, mpi_=MPI_MEV, fpi_=FPI_MEV, gA_=GA):
    p, wp, pmax = make_sep_grid_clean(Lam, N); M = len(p); p_all = np.append(p, k)
    V_SS, V_SD, V_DS, V_DD = V1pi_3S1_p(p_all, p_all, Lam, 'separable', reg_pow, nz, mpi_, fpi_, gA_)
    f = np.exp(-(p_all/Lam)**reg_pow)
    V = np.block([[V_SS + C0*np.outer(f,f), V_SD], [V_DS, V_DD]])
    G1 = np.zeros(M+1, dtype=complex)
    G1[:M] = wp*(p**2)*mN_/(k**2 - p**2)
    G1[M] = mN_*(k**2)*(-np.sum(wp/(k**2-p**2)) + np.log((pmax+k)/(pmax-k))/(2*k) - 1j*np.pi/(2*k))
    G_diag = np.concatenate([G1, G1])
    T_cols = np.linalg.solve(np.eye(2*(M+1), dtype=complex) - V*G_diag[None,:], np.column_stack([V[:,M], V[:,2*M+1]]))
    psi = G_diag[:,None]*T_cols; psi[M,0] += 1.0; psi[2*M+1,1] += 1.0
    T_on = np.array([[T_cols[M,0], T_cols[M,1]], [T_cols[2*M+1,0], T_cols[2*M+1,1]]])
    S = np.eye(2, dtype=complex) - 1j*np.pi*mN_*k*T_on
    d1 = 0.5*np.angle(S[0,0]); d1 = d1 + np.pi if d1 < 0 else d1
    d2 = 0.5*np.angle(S[1,1])
    eps = 0.5*np.arctan2((S[0,1]*np.exp(-1j*(d1+d2))/1j).real, abs(S[0,0]))
    v0 = np.concatenate([f, np.zeros(M+1)]) @ psi
    v2 = np.concatenate([p_all**2*f, np.zeros(M+1)]) @ psi
    u0 = np.concatenate([np.zeros(M+1), p_all**2*f]) @ psi
    tv0 = np.array([np.exp(-1j*d1)*v0[0], np.exp(-1j*d2)*v0[1]])
    tv2 = np.array([np.exp(-1j*d1)*v2[0], np.exp(-1j*d2)*v2[1]])
    tu0 = np.array([np.exp(-1j*d1)*u0[0], np.exp(-1j*d2)*u0[1]])
    B_inv = np.array([[np.cos(eps), -1j*np.sin(eps)], [-1j*np.sin(eps), np.cos(eps)]])
    a0 = (B_inv @ tv0).real; a2 = (B_inv @ tv2).real; b0 = (B_inv @ tu0).real
    fac = -np.pi*mN_*k/(2.0*np.cos(2*eps))
    def to_s(Tm):
        return (fac*(np.exp(-2j*d1)*Tm[0,0]).real, fac*(np.exp(-2j*d2)*Tm[1,1]).real,
                fac*(np.exp(-1j*(d1+d2))*Tm[0,1]).real)
    sC = to_s(np.outer(v0,v0)); sD = to_s(np.outer(v2,v0)+np.outer(v0,v2)); sE = to_s(np.outer(u0,v0)+np.outer(v0,u0))
    s2pi = (0.0, 0.0, 0.0)
    if do_tpe:
        V2_SS, V2_SD, V2_DS, V2_DD = V2pi_3S1_p(p_all, p_all, Lam, 'separable', reg_pow, nz)
        s2pi = to_s(psi.T @ (np.block([[V2_SS, V2_SD], [V2_DS, V2_DD]]) @ psi))
    n2 = np.dot(a0, a0)
    ap = np.array([-a0[1], a0[0]]) / n2
    fP = fac * 2.0 * (a0[0]*ap[0]*np.cos(eps)**2 - a0[1]*ap[1]*np.sin(eps)**2)
    gP = fac * (a0[0]*ap[1] + a0[1]*ap[0]) * np.cos(2*eps)
    return dict(d1=d1, d2=d2, eps=eps, a0=a0, a2=a2, b0=b0,
                fC=sC[0], fD=sD[0], fE=sE[0], gC=sC[2], gD=sD[2], gE=sE[2],
                sC=sC, sD=sD, sE=sE, s2pi=s2pi, fP=fP, gP=gP,
                alpha=np.dot(a2,a0)/n2, beta=a0[0]*a2[1]-a0[1]*a2[0],
                gamma=np.dot(b0,a0)/n2, delta=a0[0]*b0[1]-a0[1]*b0[0])

# ==============================================================================
# COORDINATE-SPACE CHIRAL POTENTIALS & QR-DWPT ENGINE
# ==============================================================================
def V2pi_NLO_r(r):
    x = MPI_FM * r; K0 = kn(0, 2*x); K1 = kn(1, 2*x)
    WC = (MPI_FM/(128.0*np.pi**3*FPI_FM**4*r**4))*(
        x*(1.0 + 10*GA**2 - GA**4*(23.0 + 4*x**2))*K0
        + (1.0 + 2*GA**2*(5.0 + 2*x**2) - GA**4*(23.0 + 12*x**2))*K1)
    VS = (GA**4*MPI_FM/(32.0*np.pi**3*FPI_FM**4*r**4))*(3.0*x*K0 + (3.0 + 2*x**2)*K1)
    VT = -(GA**4*MPI_FM/(128.0*np.pi**3*FPI_FM**4*r**4))*(12.0*x*K0 + (15.0 + 4*x**2)*K1)
    return WC, VS, VT

def V2pi_N2LO_r(r):
    x = MPI_FM * r; e2x = np.exp(-2.0*x)
    VC = (3.0*GA**2/(32.0*np.pi**2*FPI_FM**4*r**6))*e2x*(
        2.0*C1_FM*x**2*(1.0+x)**2 + C3_FM*(6.0 + 12*x + 10*x**2 + 4*x**3 + x**4))
    WS = (GA**2*C4_FM/(48.0*np.pi**2*FPI_FM**4*r**6))*e2x*(1.0+x)*(3.0 + 3*x + 2*x**2)
    WT = -(GA**2*C4_FM/(48.0*np.pi**2*FPI_FM**4*r**6))*e2x*(1.0+x)*(3.0 + 3*x + x**2)
    return VC, WS, WT

def U_coupled(r, chan):
    x = MPI_FM * r; ex = np.exp(-x)/x; Y = ex; T = ex*(1.0 + 3.0/x + 3.0/x**2)
    WC, VS, VT = V2pi_NLO_r(r); VC, WS, WT = V2pi_N2LO_r(r)
    if chan == '3S1':
        tau, s11, s12, s22 = -3.0, 0.0, np.sqrt(8.0), -2.0
    else:
        tau, s11, s12, s22 = +1.0, -0.4, 6.0*np.sqrt(6.0)/5.0, -1.6
    p0 = MN_FM * LAM_PI_FM * tau
    U0 = (p0*(Y + s11*T), p0*s12*T, p0*(Y + s22*T))
    c2 = tau*WC + VS
    U2 = (MN_FM*(c2 + s11*VT), MN_FM*s12*VT, MN_FM*(c2 + s22*VT))
    c3 = VC + tau*WS; t3 = tau*WT
    U3 = (MN_FM*(c3 + s11*t3), MN_FM*s12*t3, MN_FM*(c3 + s22*t3))
    return U0, U2, U3

def U_uncoupled(r, chan):
    x = MPI_FM * r; ex = np.exp(-x)/x; Y = ex; T = ex*(1.0 + 3.0/x + 3.0/x**2)
    WC, VS, VT = V2pi_NLO_r(r); VC, WS, WT = V2pi_N2LO_r(r)
    if chan == '3P0': tau, sig, s12 = +1.0, +1.0, -4.0
    elif chan == '3D2': tau, sig, s12 = -3.0, +1.0, +2.0
    else: tau, sig, s12 = +1.0, -3.0, 0.0
    return (MN_FM*LAM_PI_FM*tau*(sig*Y + s12*T),
            MN_FM*(tau*WC + sig*VS + s12*VT),
            MN_FM*(VC + tau*sig*WS + tau*s12*WT))

def build_r_blocks(Rc, Rmax, a3_scale):
    r_pts = [Rc]; rc = Rc
    while rc < Rmax:
        if rc < 2.5:
            inv_sq = 1.0/np.sqrt(rc) - 0.55/np.sqrt(a3_scale)
            rn = (1.0/inv_sq**2) if inv_sq > 0.4 else min(Rmax, rc + 0.35)
            rn = min(rn, rc * 1.28, Rmax)
        else:
            rn = min(Rmax, rc + 0.9)
        r_pts.append(rn); rc = rn
    return r_pts

def solve_coupled_QR(k, Rc, beta_A, chan='3S1', Rmax=18.0, compute_dwpt=True, rtol=1e-11):
    if chan == '3S1':
        l1, l2 = 0, 2; v_A = np.array([1/np.sqrt(3), np.sqrt(2/3)])
        v_R = np.array([-np.sqrt(2/3), 1/np.sqrt(3)]); a3A, a3R = A3A_3S1_FM, A3R_3S1_FM
    else:
        l1, l2 = 1, 3; v_R = np.array([np.sqrt(3/5), np.sqrt(2/5)])
        v_A = np.array([-np.sqrt(2/5), np.sqrt(3/5)]); a3A, a3R = A3A_3P2_FM, A3R_3P2_FM
    kw = np.sqrt(a3A / Rc**3)
    Z = np.zeros((4, 2))
    Z[0:2, 0] = v_A*np.cos(beta_A); Z[2:4, 0] = v_A*np.sin(beta_A)*kw
    Z[2:4, 1] = v_R*kw
    I2 = np.zeros((2,2)); I3 = np.zeros((2,2)); Ibc = np.array([[kw, 0.0], [0.0, 0.0]])
    r_pts = build_r_blocks(Rc, Rmax, max(a3A, a3R))
    l1f, l2f = l1*(l1+1), l2*(l2+1)
    def rhs(r, y):
        M = y.reshape((4, 2)); U0, _, _ = U_coupled(r, chan)
        dM = np.empty((4, 2)); dM[0:2, :] = M[2:4, :]
        dM[2, :] = (l1f/r**2 + U0[0] - k**2)*M[0,:] + U0[1]*M[1,:]
        dM[3, :] = U0[1]*M[0,:] + (l2f/r**2 + U0[2] - k**2)*M[1,:]
        return dM.ravel()
    for i in range(len(r_pts) - 1):
        ra, rb = r_pts[i], r_pts[i+1]
        if compute_dwpt:
            rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
            sol = solve_ivp(rhs, (ra, rb), Z.ravel(), method='DOP853', t_eval=np.append(rg, rb), rtol=rtol, atol=rtol*1e-2)
            U_gl = sol.y[:, :-1].reshape((4, 2, len(rg)))[0:2]
            _, U2v, U3v = U_coupled(rg, chan)
            V2m = np.array([[U2v[0], U2v[1]], [U2v[1], U2v[2]]])
            V3m = np.array([[U3v[0], U3v[1]], [U3v[1], U3v[2]]])
            dI2 = np.einsum('ain,abn,bjn,n->ij', U_gl, V2m, U_gl, wg)
            dI3 = np.einsum('ain,abn,bjn,n->ij', U_gl, V3m, U_gl, wg)
            Q, R = np.linalg.qr(sol.y[:, -1].reshape((4, 2)))
            Ri = np.linalg.inv(R)
            I2 = Ri.T @ (I2 + dI2) @ Ri; I3 = Ri.T @ (I3 + dI3) @ Ri; Ibc = Ri.T @ Ibc @ Ri
            Z = Q
        else:
            sol = solve_ivp(rhs, (ra, rb), Z.ravel(), method='DOP853', rtol=rtol, atol=rtol*1e-2)
            Z, _ = np.linalg.qr(sol.y[:, -1].reshape((4, 2)))
    x = k*Rmax
    F = np.array([x*spherical_jn(l1, x), x*spherical_jn(l2, x)])
    G = np.array([-x*spherical_yn(l1, x), -x*spherical_yn(l2, x)])
    Fp = k*np.array([spherical_jn(l1, x)+x*spherical_jn(l1, x, derivative=True),
                     spherical_jn(l2, x)+x*spherical_jn(l2, x, derivative=True)])
    Gp = -k*np.array([spherical_yn(l1, x)+x*spherical_yn(l1, x, derivative=True),
                      spherical_yn(l2, x)+x*spherical_yn(l2, x, derivative=True)])
    A = np.zeros((2,2)); B = np.zeros((2,2))
    for idx in range(2):
        W = F[idx]*Gp[idx] - Fp[idx]*G[idx]
        A[idx,:] = (Gp[idx]*Z[idx,:]-G[idx]*Z[idx+2,:])/W
        B[idx,:] = (-Fp[idx]*Z[idx,:]+F[idx]*Z[idx+2,:])/W
    Ai = np.linalg.inv(A); K = B @ Ai; Kasym = abs(K[0,1] - K[1,0]); K = 0.5*(K + K.T)
    Mi = np.linalg.inv(np.eye(2) - 1j*K); S = (np.eye(2) + 1j*K) @ Mi
    d1 = 0.5*np.angle(S[0,0])
    if chan == '3S1' and d1 < 0: d1 += np.pi
    d2 = 0.5*np.angle(S[1,1])
    eps = 0.5*np.arctan2((S[0,1]*np.exp(-1j*(d1+d2))/1j).real, abs(S[0,0]))
    if not compute_dwpt:
        return d1, d2, eps, K, Kasym
    def to_s(Im):
        dK = -(1.0/k)*(Ai.T @ Im @ Ai); dS = 2j*(Mi @ dK @ Mi)
        return ((dS[0,0]*np.exp(-2j*d1)).imag/(2*np.cos(2*eps)),
                (dS[1,1]*np.exp(-2j*d2)).imag/(2*np.cos(2*eps)),
                (dS[0,1]*np.exp(-1j*(d1+d2))).imag/(2*np.cos(2*eps)))
    return (d1, d2, eps, K, Kasym), to_s(I2), to_s(I3), to_s(Ibc)

def exact_deuteron_QR(Rc, eps2=0.0, eps3=0.0, Rmax=22.0, rtol=1e-12):
    v_A = np.array([1/np.sqrt(3), np.sqrt(2/3)]); v_R = np.array([-np.sqrt(2/3), 1/np.sqrt(3)])
    kw = np.sqrt(A3A_3S1_FM / Rc**3)
    Z = np.zeros((4, 3)); Z[2:4, 0] = v_R*kw; Z[0:2, 1] = v_A; Z[2:4, 2] = v_A*kw
    r_pts = build_r_blocks(Rc, Rmax, A3R_3S1_FM); g = GAMMA_D
    def rhs(r, y):
        M = y.reshape((4, 3)); U0, U2, U3 = U_coupled(r, '3S1')
        u00 = U0[0] + eps2*U2[0] + eps3*U3[0]
        u01 = U0[1] + eps2*U2[1] + eps3*U3[1]
        u11 = U0[2] + eps2*U2[2] + eps3*U3[2]
        dM = np.empty((4, 3)); dM[0:2, :] = M[2:4, :]
        dM[2, :] = (u00 + g**2)*M[0,:] + u01*M[1,:]
        dM[3, :] = u01*M[0,:] + (6.0/r**2 + u11 + g**2)*M[1,:]
        return dM.ravel()
    I_n = np.zeros((3,3)); I_r2 = np.zeros((3,3)); I_Q = np.zeros((3,3))
    I_U2 = np.zeros((3,3)); I_U3 = np.zeros((3,3)); I_bc = np.diag([0.0, kw, kw])
    M_sub = np.eye(2)
    for i in range(len(r_pts) - 1):
        ra, rb = r_pts[i], r_pts[i+1]
        rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
        sol = solve_ivp(rhs, (ra, rb), Z.ravel(), method='DOP853', t_eval=np.append(rg, rb), rtol=rtol, atol=rtol*1e-2)
        U_gl = sol.y[:, :-1].reshape((4, 3, len(rg)))[0:2]
        uS, uD = U_gl[0], U_gl[1]
        dIn = np.einsum('in,jn,n->ij', uS, uS, wg) + np.einsum('in,jn,n->ij', uD, uD, wg)
        dIr2 = np.einsum('in,jn,n->ij', uS, uS, wg*rg**2) + np.einsum('in,jn,n->ij', uD, uD, wg*rg**2)
        dIQ = (1/np.sqrt(50))*0.5*(np.einsum('in,jn,n->ij', uS, uD, wg*rg**2) + np.einsum('in,jn,n->ij', uD, uS, wg*rg**2)) \
              - 0.05*np.einsum('in,jn,n->ij', uD, uD, wg*rg**2)
        _, U2v, U3v = U_coupled(rg, '3S1')
        dIU2 = np.einsum('ain,abn,bjn,n->ij', U_gl, np.array([[U2v[0],U2v[1]],[U2v[1],U2v[2]]]), U_gl, wg)
        dIU3 = np.einsum('ain,abn,bjn,n->ij', U_gl, np.array([[U3v[0],U3v[1]],[U3v[1],U3v[2]]]), U_gl, wg)
        Q, R = np.linalg.qr(sol.y[:, -1].reshape((4, 3))); Ri = np.linalg.inv(R)
        I_n = Ri.T@(I_n+dIn)@Ri; I_r2 = Ri.T@(I_r2+dIr2)@Ri; I_Q = Ri.T@(I_Q+dIQ)@Ri
        I_U2 = Ri.T@(I_U2+dIU2)@Ri; I_U3 = Ri.T@(I_U3+dIU3)@Ri; I_bc = Ri.T@I_bc@Ri
        M_sub = M_sub @ Ri[1:3, 1:3]; M_sub /= np.linalg.norm(M_sub)
        Z = Q
    x = g*Rmax; poly2 = 1.0 + 3.0/x + 3.0/x**2
    h0_r = -g; h2_r = -g - (3.0/(g*Rmax**2) + 6.0/(g**2*Rmax**3))/poly2
    _, _, Vt = np.linalg.svd(np.vstack([Z[2,:]-h0_r*Z[0,:], Z[3,:]-h2_r*Z[1,:]]))
    c_end = Vt[-1, :]
    cA = M_sub @ c_end[1:3]
    bA = np.arctan2(cA[1], cA[0])
    if bA > np.pi/2: bA -= np.pi
    elif bA < -np.pi/2: bA += np.pi
    uSe, uDe = Z[0,:]@c_end, Z[1,:]@c_end
    if uSe < 0: c_end = -c_end; uSe = -uSe; uDe = -uDe
    ASu = uSe*np.exp(g*Rmax); ADu = uDe*np.exp(g*Rmax)/poly2
    eta = ADu / ASu
    ntot = c_end@I_n@c_end + (ASu**2)*np.exp(-2*g*Rmax)/(2*g)
    A_S = ASu/np.sqrt(ntot)
    r2t = c_end@I_r2@c_end + (ASu**2)*np.exp(-2*g*Rmax)*(Rmax**2/(2*g)+Rmax/(2*g**2)+1/(4*g**3))
    r_m2 = 0.25*r2t/ntot
    Q_d = (c_end@I_Q@c_end)/ntot
    return bA, np.array([eta, A_S, r_m2, Q_d]), dict(
        mN_dE_U2=(c_end@I_U2@c_end)/ntot, mN_dE_U3=(c_end@I_U3@c_end)/ntot, mN_dE_bc=(c_end@I_bc@c_end)/ntot)

def exact_betaA_3P2(Rc, k_fit, targ_d1, Rmax=18.0, rtol=1e-12):
    v_R = np.array([np.sqrt(3/5), np.sqrt(2/5)]); v_A = np.array([-np.sqrt(2/5), np.sqrt(3/5)])
    kw = np.sqrt(A3A_3P2_FM / Rc**3)
    Z = np.zeros((4, 3)); Z[2:4, 0] = v_R*kw; Z[0:2, 1] = v_A; Z[2:4, 2] = v_A*kw
    r_pts = build_r_blocks(Rc, Rmax, A3A_3P2_FM)
    def rhs(r, y):
        M = y.reshape((4, 3)); U0, _, _ = U_coupled(r, '3P2')
        dM = np.empty((4, 3)); dM[0:2,:] = M[2:4,:]
        dM[2,:] = (2.0/r**2 + U0[0] - k_fit**2)*M[0,:] + U0[1]*M[1,:]
        dM[3,:] = U0[1]*M[0,:] + (12.0/r**2 + U0[2] - k_fit**2)*M[1,:]
        return dM.ravel()
    M_sub = np.eye(2)
    for i in range(len(r_pts)-1):
        sol = solve_ivp(rhs, (r_pts[i], r_pts[i+1]), Z.ravel(), method='DOP853', rtol=rtol, atol=rtol*1e-2)
        Q, R = np.linalg.qr(sol.y[:,-1].reshape((4, 3))); Ri = np.linalg.inv(R)
        M_sub = M_sub @ Ri[1:3, 1:3]; M_sub /= np.linalg.norm(M_sub); Z = Q
    x = k_fit*Rmax
    F = np.array([x*spherical_jn(1,x), x*spherical_jn(3,x)]); G = np.array([-x*spherical_yn(1,x), -x*spherical_yn(3,x)])
    Fp = k_fit*np.array([spherical_jn(1,x)+x*spherical_jn(1,x,derivative=True), spherical_jn(3,x)+x*spherical_jn(3,x,derivative=True)])
    Gp = -k_fit*np.array([spherical_yn(1,x)+x*spherical_yn(1,x,derivative=True), spherical_yn(3,x)+x*spherical_yn(3,x,derivative=True)])
    def resid(phi):
        Z2 = np.column_stack([Z[:,0], np.cos(phi)*Z[:,1]+np.sin(phi)*Z[:,2]])
        A = np.zeros((2,2)); B = np.zeros((2,2))
        for idx in range(2):
            W = F[idx]*Gp[idx] - Fp[idx]*G[idx]
            A[idx,:] = (Gp[idx]*Z2[idx,:]-G[idx]*Z2[idx+2,:])/W
            B[idx,:] = (-Fp[idx]*Z2[idx,:]+F[idx]*Z2[idx+2,:])/W
        K = 0.5*(B@np.linalg.inv(A)+(B@np.linalg.inv(A)).T)
        S = (np.eye(2)+1j*K)@np.linalg.inv(np.eye(2)-1j*K)
        return 0.5*np.angle(S[0,0]*np.exp(-2j*targ_d1))
    phis = np.linspace(0.0, np.pi, 129); vals = [resid(p) for p in phis]
    for i in range(len(phis)-1):
        if vals[i]*vals[i+1] < 0 and abs(vals[i]-vals[i+1]) < 1.0:
            pf = brentq(resid, phis[i], phis[i+1], xtol=1e-13)
            if abs(resid(pf)) < 1e-8:
                cA = M_sub @ np.array([np.cos(pf), np.sin(pf)])
                bA = np.arctan2(cA[1], cA[0])
                return bA - np.pi if bA > np.pi/2 else (bA + np.pi if bA < -np.pi/2 else bA)
    raise RuntimeError("3P2 beta_A root not found")

def solve_uncoupled_r(k, Rc, beta, chan, l, a3_s, Rmax=18.0, rtol=1e-12):
    kw = np.sqrt(a3_s/Rc**3) if a3_s > 0 else 1.0/Rc
    y = np.array([np.cos(beta), np.sin(beta)*kw])
    r_pts = build_r_blocks(Rc, Rmax, max(a3_s, 1.0)); lfac = l*(l+1)
    def rhs(r, z):
        U0, _, _ = U_uncoupled(r, chan)
        return np.array([z[1], (lfac/r**2 + U0 - k**2)*z[0]])
    I2 = I3 = 0.0
    for i in range(len(r_pts)-1):
        ra, rb = r_pts[i], r_pts[i+1]
        rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
        sol = solve_ivp(rhs, (ra, rb), y, method='DOP853', t_eval=np.append(rg, rb), rtol=rtol, atol=rtol*1e-2)
        ug = sol.y[0, :-1]; _, U2, U3 = U_uncoupled(rg, chan)
        I2 += np.sum(wg*ug**2*U2); I3 += np.sum(wg*ug**2*U3)
        y = sol.y[:, -1]
    x = k*Rmax; F = x*spherical_jn(l,x); G = -x*spherical_yn(l,x)
    Fp = k*(spherical_jn(l,x)+x*spherical_jn(l,x,derivative=True))
    Gp = -k*(spherical_yn(l,x)+x*spherical_yn(l,x,derivative=True))
    W = F*Gp - Fp*G; A = (Gp*y[0]-G*y[1])/W; B = (-Fp*y[0]+F*y[1])/W
    denom = k*(A**2 + B**2)
    return np.arctan(B/A), -I2/denom, -I3/denom, -kw/denom

def exact_beta_uncoupled(Rc, k_fit, targ_d, chan, l, a3_s, Rmax=18.0, rtol=1e-12):
    kw = np.sqrt(a3_s/Rc**3) if a3_s > 0 else 1.0/Rc
    Z = np.array([[1.0, 0.0], [0.0, kw]])
    r_pts = build_r_blocks(Rc, Rmax, max(a3_s, 1.0)); lfac = l*(l+1)
    def rhs(r, z):
        M = z.reshape((2,2)); U0, _, _ = U_uncoupled(r, chan)
        return np.vstack([M[1,:], (lfac/r**2 + U0 - k_fit**2)*M[0,:]]).ravel()
    for i in range(len(r_pts)-1):
        Z = solve_ivp(rhs, (r_pts[i], r_pts[i+1]), Z.ravel(), method='DOP853', rtol=rtol, atol=rtol*1e-2).y[:,-1].reshape((2,2))
    x = k_fit*Rmax; F = x*spherical_jn(l,x); G = -x*spherical_yn(l,x)
    Fp = k_fit*(spherical_jn(l,x)+x*spherical_jn(l,x,derivative=True))
    Gp = -k_fit*(spherical_yn(l,x)+x*spherical_yn(l,x,derivative=True))
    W = F*Gp - Fp*G; A = (Gp*Z[0,:]-G*Z[1,:])/W; B = (-Fp*Z[0,:]+F*Z[1,:])/W
    return np.arctan2(-(B[0]*np.cos(targ_d)-A[0]*np.sin(targ_d)), B[1]*np.cos(targ_d)-A[1]*np.sin(targ_d))

# ==============================================================================
# CHECK 1: THEOREM 1A (p-SPACE) & PROPOSITION 1B (COORDINATE-SPACE BC)
# ==============================================================================
def run_check_1():
    print("\n" + "="*78)
    print("CHECK 1: THEOREM 1A (GEC-Free p-Space) & PROPOSITION 1B (Coord-Space BC Audit)")
    print("="*78)
    # 1A: 3P0 analytic Frobenius collapse
    Lam = 1000.0; C0 = -5.0e-9
    p, wp, pmax = make_local_grid(Lam, N=90, pmax_mult=14.0); M = len(p)
    qg = np.linspace(0, 12*Lam, 120000)
    I2 = np.trapezoid(qg**4/(qg**2+MPI_MEV**2)*np.exp(-qg**2/Lam**2), qg)/(2*np.pi**2)
    I4 = np.trapezoid(qg**6/(qg**2+MPI_MEV**2)*np.exp(-qg**2/Lam**2), qg)/(2*np.pi**2)
    Vct0 = Lam**5 / (128.0 * np.pi**2.5)
    W0_an = MN_MEV * (-(GA/(2*FPI_MEV))**2*(I2/3.0) + C0*Vct0)
    W1_an = MN_MEV * (-(GA/(2*FPI_MEV))**2*(I4/30.0) + C0*(Lam**2/4.0)*Vct0)
    max_e0 = max_e1 = 0.0
    for k in [50.0, 150.0, 300.0]:
        pa = np.append(p, k)
        V = V_3P0_local(pa, pa, Lam, C0, 'gaussian', nz=80)
        G = np.zeros(M+1, dtype=complex); G[:M] = wp*p**2*MN_MEV/(k**2-p**2)
        G[M] = MN_MEV*k**2*(-np.sum(wp/(k**2-p**2)) + np.log((pmax+k)/(pmax-k))/(2*k) - 1j*np.pi/(2*k))
        Tc = np.linalg.solve(np.eye(M+1, dtype=complex)-V*G[None,:], V[:,M])
        J0 = k + np.sum(pa*G*Tc); J2 = k**3 + np.sum(pa**3*G*Tc); J4 = k**5 + np.sum(pa**5*G*Tc)
        e0 = abs(-(J2/J0 - k**2).real - W0_an)/abs(W0_an)
        e1 = abs((J4/J0 - (k**2 - W0_an)**2).real - 10*W1_an)/abs(10*W1_an)
        max_e0 = max(max_e0, e0); max_e1 = max(max_e1, e1)
    print(f"  [1A] 3P0 Frobenius exact identity (k=50..300 MeV): maxRelErr(W0)={max_e0:.2e}, maxRelErr(10*W1)={max_e1:.2e}")
    assert max_e0 < 1e-6 and max_e1 < 1e-5

    # 1B: 1S0 3x3 Vandermonde collapse for (C0, C2, C4)
    Lam1 = 800.0; p1, wp1, pm1 = make_local_grid(Lam1, N=85, pmax_mult=14.0); M1 = len(p1)
    _, u1, wu1 = ang_quad_clustered(72)
    def solve_1s0_k(k, c0):
        pa = np.append(p1, k)
        q2 = (pa[:,None,None]-pa[None,:,None])**2 + 2*pa[:,None,None]*pa[None,:,None]*u1[None,None,:]
        Vq = (-(GA/(2*FPI_MEV))**2*MPI_MEV**2/(q2+MPI_MEV**2) + c0)*np.exp(-q2/Lam1**2)
        V = (1.0/(4*np.pi**2))*np.sum(Vq*wu1[None,None,:], axis=2)
        G = np.zeros(M1+1, dtype=complex); G[:M1] = wp1*p1**2*MN_MEV/(k**2-p1**2)
        G[M1] = MN_MEV*k**2*(-np.sum(wp1/(k**2-p1**2)) + np.log((pm1+k)/(pm1-k))/(2*k) - 1j*np.pi/(2*k))
        Tc = np.linalg.solve(np.eye(M1+1, dtype=complex)-V*G[None,:], V[:,M1])
        d = 0.5*np.angle(1.0 - 1j*np.pi*MN_MEV*k*Tc[M1])
        return d, 1.0+np.sum(G*Tc), k**2+np.sum(pa**2*G*Tc)
    k5m, k25m, k50m = Tlab_to_k_MeV(5.0), Tlab_to_k_MeV(25.0), Tlab_to_k_MeV(50.0)
    C0_1s0 = -2.90801e-5
    M3 = np.zeros((3,3)); tJ0s = []
    for i, k in enumerate([k5m, k25m, k50m]):
        d, J0, J2 = solve_1s0_k(k, C0_1s0)
        tJ0 = (np.exp(-1j*d)*J0).real; tJ2 = (np.exp(-1j*d)*J2).real
        tJ0s.append(tJ0); M3[i,:] = [tJ0**2, 2*tJ0*tJ2, tJ2**2]
    det_num = np.linalg.det(M3)
    det_vand = 2.0*(k25m**2-k5m**2)*(k50m**2-k5m**2)*(k50m**2-k25m**2)*(tJ0s[0]*tJ0s[1]*tJ0s[2])**2
    rel_1s0 = abs(det_num - det_vand)/abs(det_vand)
    print(f"  [1B] 1S0 3x3 Vandermonde determinant relErr = {rel_1s0:.2e}")
    assert rel_1s0 < 1e-8

    # 1C & 1D: Coupled 3S1-3D1 Frobenius decoupling (m=1,2 exact; m=3 first mixing) + Stapp Delta_{1,eps}
    pc, wpc, pmc = make_local_grid(1000.0, N=90, pmax_mult=15.0); Mc = len(pc)
    _, uc, wuc = ang_quad_clustered(80)
    k_test = 200.0; pa = np.append(pc, k_test)
    VSS, VSD, VDS, VDD = V1pi_3S1_p(pa, pa, 1000.0, 'local', nz=80)
    q2 = (pa[:,None,None]-pa[None,:,None])**2 + 2*pa[:,None,None]*pa[None,:,None]*uc[None,None,:]
    Vct = np.sum(np.exp(-q2/1000.0**2)*wuc[None,None,:], axis=2)/(4*np.pi**2)
    V = np.block([[VSS - 2e-5*Vct, VSD], [VDS, VDD]])
    G1 = np.zeros(Mc+1, dtype=complex); G1[:Mc] = wpc*pc**2*MN_MEV/(k_test**2-pc**2)
    G1[Mc] = MN_MEV*k_test**2*(-np.sum(wpc/(k_test**2-pc**2)) + np.log((pmc+k_test)/(pmc-k_test))/(2*k_test) - 1j*np.pi/(2*k_test))
    Gd = np.concatenate([G1, G1])
    Tcols = np.linalg.solve(np.eye(2*(Mc+1), dtype=complex)-V*Gd[None,:], np.column_stack([V[:,Mc], V[:,2*Mc+1]]))
    TS, TD = Tcols[:Mc+1,:], Tcols[Mc+1:,:]
    eS, eD = np.array([1.0, 0.0], dtype=complex), np.array([0.0, 1.0], dtype=complex)
    v0 = eS + G1@TS; v2 = k_test**2*eS + (pa**2*G1)@TS; v4 = k_test**4*eS + (pa**4*G1)@TS; v6 = k_test**6*eS + (pa**6*G1)@TS
    u0 = k_test**2*eD + (pa**2*G1)@TD
    rd1 = abs((v2[0]/v0[0] - v2[1]/v0[1])/(v2[0]/v0[0]))
    rd2 = abs((v4[0]/v0[0] - v4[1]/v0[1])/(v4[0]/v0[0]))
    rd3 = abs((v6[0]/v0[0] - v6[1]/v0[1])/(v6[0]/v0[0]))
    Ton = np.array([[Tcols[Mc,0], Tcols[Mc,1]], [Tcols[2*Mc+1,0], Tcols[2*Mc+1,1]]])
    S = np.eye(2, dtype=complex) - 1j*np.pi*MN_MEV*k_test*Ton
    d1 = 0.5*np.angle(S[0,0]); d2 = 0.5*np.angle(S[1,1])
    eps = 0.5*np.arctan2((S[0,1]*np.exp(-1j*(d1+d2))/1j).real, abs(S[0,0]))
    tv = np.array([np.exp(-1j*d1)*v0[0], np.exp(-1j*d2)*v0[1]])
    tu = np.array([np.exp(-1j*d1)*u0[0], np.exp(-1j*d2)*u0[1]])
    Bi = np.array([[np.cos(eps), -1j*np.sin(eps)], [-1j*np.sin(eps), np.cos(eps)]])
    a = (Bi@tv).real; b = (Bi@tu).real
    fac = -np.pi*MN_MEV*k_test/(2*np.cos(2*eps))
    det_dir = (fac*(tv[0]**2).real)*(fac*(tv[0]*tu[1]+tv[1]*tu[0]).real) - (fac*(tv[0]*tv[1]).real)*(fac*(2*tv[0]*tu[0]).real)
    det_ex = (np.pi*MN_MEV*k_test/2)**2/np.cos(2*eps)*(a[0]**2*np.cos(eps)**2 + a[1]**2*np.sin(eps)**2)*(a[0]*b[1]-a[1]*b[0])
    rel_D1e = abs(det_dir - det_ex)/abs(det_ex)
    print(f"  [1C] Coupled 3S1-3D1 S-vs-D relDiff: m=1 ({rd1:.2e}), m=2 ({rd2:.2e}), m=3 ({rd3:.2e} FIRST MIXING)")
    print(f"  [1D] Coupled Stapp Delta_(1,eps) exact identity relErr = {rel_D1e:.2e}")
    assert rd1 < 1e-10 and rd2 < 1e-8 and rd3 > 1e-3 and rel_D1e < 1e-12

    # 1E: Rational dipole convergence boundary in 3P0
    dip_diffs = {}
    for dip_n in [3, 5]:
        j4_vals = []
        for pm in [10.0, 20.0]:
            pd, wpd, pmd = make_local_grid(Lam, N=70, pmax_mult=pm); Md = len(pd); pad = np.append(pd, 150.0)
            Vd = V_3P0_local(pad, pad, Lam, 0.0, 'dipole', dip_n=dip_n, nz=64)
            Gd = np.zeros(Md+1, dtype=complex); Gd[:Md] = wpd*pd**2*MN_MEV/(150.0**2-pd**2)
            Gd[Md] = MN_MEV*150.0**2*(-np.sum(wpd/(150.0**2-pd**2)) + np.log((pmd+150.0)/(pmd-150.0))/300.0 - 1j*np.pi/300.0)
            Tcd = np.linalg.solve(np.eye(Md+1, dtype=complex)-Vd*Gd[None,:], Vd[:,Md])
            J0d = 150.0 + np.sum(pad*Gd*Tcd); J4d = 150.0**5 + np.sum(pad**5*Gd*Tcd)
            j4_vals.append((J4d/J0d).real)
        dip_diffs[dip_n] = abs(j4_vals[1] - j4_vals[0])/abs(j4_vals[1])
    print(f"  [1E] Dipole J4/J0 pmax=10->20*Lam relShift: n=3 ({dip_diffs[3]:.2e}), n=5 ({dip_diffs[5]:.2e})")
    assert dip_diffs[3] > 0.1 and dip_diffs[5] < 1e-3

    # 1F: Direct Theorem-1A momentum-space NLO (Q^2) in 3P0 & coupled 3S1-3D1 vs separable 3P0 GEC!
    k100m = Tlab_to_k_MeV(100.0)
    t25_3p0, t50_3p0 = np.radians(EMP['3P0'][25]), np.radians(EMP['3P0'][50])
    # Separable 3P0 GEC sign flip:
    def sep_3p0_det(Lam_s):
        x, w = roots_legendre(70); pm = 2.2*Lam_s; ps = 0.5*pm*(x+1); wps = 0.5*pm*w; Ms = len(ps)
        def vpi(pa):
            z, wz = roots_legendre(40); pp = pa[:,None,None]; p0 = pa[None,:,None]; zz = z[None,None,:]
            q2 = pp**2 + p0**2 - 2*pp*p0*zz
            V = (1/(4*np.pi**2))*np.sum(-((pp**2+p0**2)*zz-2*pp*p0)*(-(GA/(2*FPI_MEV))**2/(q2+MPI_MEV**2))*wz[None,None,:], axis=2)
            f = np.exp(-(pa/Lam_s)**6); return V*np.outer(f, f)
        pa = np.append(ps, k25m); Vpi = vpi(pa); Gs = np.zeros(Ms+1, dtype=complex)
        Gs[:Ms] = wps*ps**2*MN_MEV/(k25m**2-ps**2)
        Gs[Ms] = MN_MEV*k25m**2*(-np.sum(wps/(k25m**2-ps**2))+np.log((pm+k25m)/(pm-k25m))/(2*k25m)-1j*np.pi/(2*k25m))
        f0 = pa*np.exp(-(pa/Lam_s)**6)
        sol = np.linalg.solve(np.eye(Ms+1, dtype=complex)-Vpi*Gs[None,:], np.column_stack([Vpi[:,Ms], f0]))
        Tpi, chi = sol[Ms,0], sol[:,1]; chion = chi[Ms]; Iff = np.sum(f0*Gs*chi)
        z0 = np.exp(-2j*t25_3p0)*(1-1j*np.pi*MN_MEV*k25m*Tpi); z1 = np.exp(-2j*t25_3p0)*(-1j*np.pi*MN_MEV*k25m*chion**2)
        c0 = [r.real for r in np.roots([(-(z1-z0*Iff)*np.conj(Iff)).imag, (z1-2*z0*Iff.real).imag, z0.imag])
              if abs(r.imag)<1e-10 and (np.exp(-2j*t25_3p0)*(1-1j*np.pi*MN_MEV*k25m*(Tpi+r.real*chion**2/(1-r.real*Iff)))).real>0][0]
        rows = []
        for k in [k25m, k50m]:
            pa = np.append(ps, k); f0 = pa*np.exp(-(pa/Lam_s)**6); f2 = pa**3*np.exp(-(pa/Lam_s)**6)
            V = vpi(pa) + c0*np.outer(f0, f0); Gs = np.zeros(Ms+1, dtype=complex)
            Gs[:Ms] = wps*ps**2*MN_MEV/(k**2-ps**2)
            Gs[Ms] = MN_MEV*k**2*(-np.sum(wps/(k**2-ps**2))+np.log((pm+k)/(pm-k))/(2*k)-1j*np.pi/(2*k))
            Tc = np.linalg.solve(np.eye(Ms+1, dtype=complex)-V*Gs[None,:], V[:,Ms])
            d = 0.5*np.angle(1-1j*np.pi*MN_MEV*k*Tc[Ms])
            j0 = (np.exp(-1j*d)*(f0[Ms]+np.sum(f0*Gs*Tc))).real; j2 = (np.exp(-1j*d)*(f2[Ms]+np.sum(f2*Gs*Tc))).real
            rows.append([j0**2, 2*j0*j2])
        M2 = np.array(rows); return np.linalg.det(M2)/np.prod(np.linalg.norm(M2, axis=1))
    d_sep_3000 = sep_3p0_det(3000.0); d_sep_3100 = sep_3p0_det(3100.0)
    print(f"  [1F] 3P0 separable GEC sign-flip: det2_norm(3000)={d_sep_3000:+.3e} -> det2_norm(3100)={d_sep_3100:+.3e}")
    assert d_sep_3000 * d_sep_3100 < 0

    # Direct Theorem-1A momentum-space Q^2 phase shifts in 3P0 & coupled 3S1-3D1 (Lam=1, 2, 3, 4 GeV):
    p0_thm1 = {}
    for L_mev in [1000.0, 2000.0, 3000.0, 4000.0]:
        pl, wpl, pml = make_local_grid(L_mev, N=75, pmax_mult=10.0); Ml = len(pl)
        pa25 = np.append(pl, k25m)
        V0_25 = V_3P0_local(pa25, pa25, L_mev, 0.0, 'gaussian', nz=64)
        V1_25 = V_3P0_local(pa25, pa25, L_mev, 1.0, 'gaussian', nz=64) - V0_25
        G25 = np.zeros(Ml+1, dtype=complex); G25[:Ml] = wpl*pl**2*MN_MEV/(k25m**2 - pl**2)
        G25[Ml] = MN_MEV*k25m**2*(-np.sum(wpl/(k25m**2-pl**2)) + np.log((pml+k25m)/(pml-k25m))/(2*k25m) - 1j*np.pi/(2*k25m))
        def err3p0(c0):
            V = V0_25 + c0*V1_25; Tc = np.linalg.solve(np.eye(Ml+1, dtype=complex)-V*G25[None,:], V[:,Ml])
            d = 0.5*np.angle(1.0 - 1j*np.pi*MN_MEV*k25m*Tc[Ml])
            return (d - t25_3p0 + np.pi/2) % np.pi - np.pi/2
        cs = 1000.0/(MN_MEV*L_mev**3); grid = np.linspace(-20*cs, 20*cs, 41); vals = [err3p0(c) for c in grid]
        roots = [brentq(err3p0, grid[i], grid[i+1], xtol=1e-18) for i in range(len(grid)-1) if vals[i]*vals[i+1]<0 and abs(vals[i]-vals[i+1])<1.2]
        roots = [r for r in roots if abs(err3p0(r)) < 1e-8]; roots.sort(key=abs); c0 = roots[0]
        def ev3p0(k):
            pa = np.append(pl, k); V = V_3P0_local(pa, pa, L_mev, c0, 'gaussian', nz=64)
            V2 = V2pi_3P0_local(pa, pa, L_mev, nz=64)
            G = np.zeros(Ml+1, dtype=complex); G[:Ml] = wpl*pl**2*MN_MEV/(k**2 - pl**2)
            G[Ml] = MN_MEV*k**2*(-np.sum(wpl/(k**2-pl**2)) + np.log((pml+k)/(pml-k))/(2*k) - 1j*np.pi/(2*k))
            Tc = np.linalg.solve(np.eye(Ml+1, dtype=complex)-V*G[None,:], V[:,Ml])
            d = 0.5*np.angle(1.0 - 1j*np.pi*MN_MEV*k*Tc[Ml]); psi = G*Tc; psi[Ml] += 1.0
            d2pi = -0.5*np.pi*MN_MEV*k*(np.exp(-2j*d)*(psi@(V2@psi))).real
            tJ0 = (np.exp(-1j*d)*(k + np.sum(pa*G*Tc))).real; tJ2 = (np.exp(-1j*d)*(k**3 + np.sum(pa**3*G*Tc))).real
            return d, d2pi, -0.5*np.pi*MN_MEV*k*tJ0**2, -0.5*np.pi*MN_MEV*k*2*tJ0*tJ2, tJ2/tJ0 - k**2
        r25, r50, r100 = [ev3p0(k) for k in [k25m, k50m, k100m]]
        c2 = np.linalg.solve([[r25[2], r25[3]], [r50[2], r50[3]]], [t25_3p0-r25[0]-r25[1], t50_3p0-r50[0]-r50[1]])
        p0_thm1[L_mev] = (np.degrees(r100[0]+r100[1]+c2[0]*r100[2]+c2[1]*r100[3]), abs(r100[4]-r25[4])/abs(r25[4]))
    print(f"       Thm-1A p-space 3P0 Q^2(100): Lam=1..4 GeV -> " +
          ", ".join([f"{int(L/1000)}G:{p0_thm1[L][0]:.2f}" for L in [1000.,2000.,3000.,4000.]]) +
          f" (max W0_err={max(v[1] for v in p0_thm1.values()):.1e}, coord Rc->0: 9.31)")
    assert abs(p0_thm1[3000.0][0] - 9.31) < 0.15 and max(v[1] for v in p0_thm1.values()) < 1e-6

    # Coupled 3S1-3D1 directly with Theorem-1A momentum-space regulator (eigenphase-sum & single-phase fits!):
    t25_1, t50_1 = np.radians(EMP['3S1'][25]), np.radians(EMP['3S1'][50])
    t25_sum, t50_sum = np.radians(EMP['3S1'][25]+EMP['3D1'][25]), np.radians(EMP['3S1'][50]+EMP['3D1'][50])
    s1_thm1 = {}
    for L_mev in [1000.0, 2000.0, 3000.0, 4000.0]:
        pl, wpl, pml = make_local_grid(L_mev, N=75, pmax_mult=10.0); Ml = len(pl)
        _, ul, wul = ang_quad_clustered(68)
        pa25 = np.append(pl, k25m)
        VSS, VSD, VDS, VDD = V1pi_3S1_p(pa25, pa25, L_mev, 'local', nz=68)
        q2 = (pa25[:,None,None]-pa25[None,:,None])**2 + 2*pa25[:,None,None]*pa25[None,:,None]*ul[None,None,:]
        Vct = np.sum(np.exp(-q2/L_mev**2)*wul[None,None,:], axis=2)/(4*np.pi**2)
        G1 = np.zeros(Ml+1, dtype=complex); G1[:Ml] = wpl*pl**2*MN_MEV/(k25m**2 - pl**2)
        G1[Ml] = MN_MEV*k25m**2*(-np.sum(wpl/(k25m**2-pl**2)) + np.log((pml+k25m)/(pml-k25m))/(2*k25m) - 1j*np.pi/(2*k25m))
        Gd = np.concatenate([G1, G1])
        def err3s1(c0):
            V = np.block([[VSS + c0*Vct, VSD], [VDS, VDD]])
            Tc = np.linalg.solve(np.eye(2*(Ml+1), dtype=complex)-V*Gd[None,:], V[:,Ml])
            d1 = 0.5*np.angle(1.0 - 1j*np.pi*MN_MEV*k25m*Tc[Ml]); d1 = d1+np.pi if d1<0 else d1
            return (d1 - t25_1 + np.pi/2) % np.pi - np.pi/2
        cs = 40.0/(MN_MEV*L_mev)
        grid = np.concatenate([np.linspace(-20*cs, -2*cs, 13), np.linspace(-2*cs, 2*cs, 19)[1:], np.linspace(2*cs, 20*cs, 13)[1:]])
        vals = [err3s1(c) for c in grid]
        roots = [brentq(err3s1, grid[i], grid[i+1], xtol=1e-13) for i in range(len(grid)-1) if vals[i]*vals[i+1]<0 and abs(vals[i]-vals[i+1])<1.2]
        roots = [r for r in roots if abs(err3s1(r)) < 1e-8]; roots.sort(key=abs); c0 = roots[0]
        def ev3s1(k):
            pa = np.append(pl, k); VSS, VSD, VDS, VDD = V1pi_3S1_p(pa, pa, L_mev, 'local', nz=68)
            q2 = (pa[:,None,None]-pa[None,:,None])**2 + 2*pa[:,None,None]*pa[None,:,None]*ul[None,None,:]
            Vct = np.sum(np.exp(-q2/L_mev**2)*wul[None,None,:], axis=2)/(4*np.pi**2)
            V = np.block([[VSS + c0*Vct, VSD], [VDS, VDD]])
            G1 = np.zeros(Ml+1, dtype=complex); G1[:Ml] = wpl*pl**2*MN_MEV/(k**2 - pl**2)
            G1[Ml] = MN_MEV*k**2*(-np.sum(wpl/(k**2-pl**2)) + np.log((pml+k)/(pml-k))/(2*k) - 1j*np.pi/(2*k))
            Gd = np.concatenate([G1, G1])
            Tcols = np.linalg.solve(np.eye(2*(Ml+1), dtype=complex)-V*Gd[None,:], np.column_stack([V[:,Ml], V[:,2*Ml+1]]))
            psi = Gd[:,None]*Tcols; psi[Ml,0] += 1.0; psi[2*Ml+1,1] += 1.0
            Ton = np.array([[Tcols[Ml,0], Tcols[Ml,1]], [Tcols[2*Ml+1,0], Tcols[2*Ml+1,1]]])
            S = np.eye(2, dtype=complex) - 1j*np.pi*MN_MEV*k*Ton
            d1 = 0.5*np.angle(S[0,0]); d1 = d1+np.pi if d1<0 else d1
            d2 = 0.5*np.angle(S[1,1]); eps = 0.5*np.arctan2((S[0,1]*np.exp(-1j*(d1+d2))/1j).real, abs(S[0,0]))
            TS = Tcols[:Ml+1,:]; eS = np.array([1.0, 0.0], dtype=complex)
            v0 = eS + G1@TS; v2 = k**2*eS + (pa**2*G1)@TS
            fac = -np.pi*MN_MEV*k/(2*np.cos(2*eps))
            def to_s(Tm):
                return np.array([fac*(np.exp(-2j*d1)*Tm[0,0]).real, fac*(np.exp(-2j*d2)*Tm[1,1]).real,
                                 fac*(np.exp(-1j*(d1+d2))*Tm[0,1]).real])
            sC = to_s(np.outer(v0,v0)); sD = to_s(np.outer(v2,v0)+np.outer(v0,v2))
            V2SS, V2SD, V2DS, V2DD = V2pi_3S1_p(pa, pa, L_mev, 'local', nz=68)
            s2 = to_s(psi.T @ (np.block([[V2SS, V2SD], [V2DS, V2DD]]) @ psi))
            Bi = np.array([[np.cos(eps), -1j*np.sin(eps)], [-1j*np.sin(eps), np.cos(eps)]])
            a0 = (Bi@np.array([np.exp(-1j*d1)*v0[0], np.exp(-1j*d2)*v0[1]])).real
            a2 = (Bi@np.array([np.exp(-1j*d1)*v2[0], np.exp(-1j*d2)*v2[1]])).real
            bn = abs(a0[0]*a2[1]-a0[1]*a2[0])/(np.linalg.norm(a0)*np.linalg.norm(a2))
            rho_t = abs(a0[1]/a0[0]*np.tan(eps))
            return np.array([d1, d2, eps]), s2, sC, sD, bn, rho_t
        r25, r50, r100 = [ev3s1(k) for k in [k25m, k50m, k100m]]
        M_sum = np.array([[r25[2][0]+r25[2][1], r25[3][0]+r25[3][1]], [r50[2][0]+r50[2][1], r50[3][0]+r50[3][1]]])
        c_sum = np.linalg.solve(M_sum, [t25_sum-(r25[0][0]+r25[0][1])-(r25[1][0]+r25[1][1]), t50_sum-(r50[0][0]+r50[0][1])-(r50[1][0]+r50[1][1])])
        q2_sum = np.degrees(r100[0]+r100[1]+c_sum[0]*r100[2]+c_sum[1]*r100[3])
        M_1 = np.array([[r25[2][0], r25[3][0]], [r50[2][0], r50[3][0]]])
        c_1 = np.linalg.solve(M_1, [t25_1-r25[0][0]-r25[1][0], t50_1-r50[0][0]-r50[1][0]])
        q2_1 = np.degrees(r100[0]+r100[1]+c_1[0]*r100[2]+c_1[1]*r100[3])
        s1_thm1[L_mev] = (q2_sum, q2_1, r50[4], r50[5])
    # Compare Lam=4000 MeV directly with coordinate-space QR Q^2 (same 25 & 50 MeV fit!):
    k25f, k50f, k100f = Tlab_to_k_fm(25.0), Tlab_to_k_fm(50.0), Tlab_to_k_fm(100.0)
    def err_bA25(b):
        d1 = solve_coupled_QR(k25f, 0.02, b, '3S1', compute_dwpt=False, rtol=1e-12)[0]
        return (d1 - t25_1 + np.pi/2) % np.pi - np.pi/2
    bs = np.linspace(-np.pi/2, np.pi/2, 65); bvs = [err_bA25(b) for b in bs]
    bA25 = [brentq(err_bA25, bs[i], bs[i+1], xtol=1e-13) for i in range(len(bs)-1) if bvs[i]*bvs[i+1]<0 and abs(bvs[i]-bvs[i+1])<1.0][0]
    cr25, cr50, cr100 = [solve_coupled_QR(k, 0.02, bA25, '3S1', rtol=1e-12) for k in [k25f, k50f, k100f]]
    cs_c = np.linalg.solve([[cr25[3][0]+cr25[3][1], k25f**2*(cr25[3][0]+cr25[3][1])], [cr50[3][0]+cr50[3][1], k50f**2*(cr50[3][0]+cr50[3][1])]],
                           [t25_sum-(cr25[0][0]+cr25[0][1])-(cr25[1][0]+cr25[1][1]), t50_sum-(cr50[0][0]+cr50[0][1])-(cr50[1][0]+cr50[1][1])])
    cq2_sum = np.degrees(np.array(cr100[0][:3])+np.array(cr100[1][:3])+(cs_c[0]+cs_c[1]*k100f**2)*np.array(cr100[3][:3]))
    c1_c = np.linalg.solve([[cr25[3][0], k25f**2*cr25[3][0]], [cr50[3][0], k50f**2*cr50[3][0]]],
                           [t25_1-cr25[0][0]-cr25[1][0], t50_1-cr50[0][0]-cr50[1][0]])
    cq2_1 = np.degrees(np.array(cr100[0][:3])+np.array(cr100[1][:3])+(c1_c[0]+c1_c[1]*k100f**2)*np.array(cr100[3][:3]))
    print(f"       Thm-1A p-space 3S1-3D1 Q^2(100) @ 4 GeV: sum={np.round(s1_thm1[4000.0][0],2)} (coord {np.round(cq2_sum,2)}), single={np.round(s1_thm1[4000.0][1],2)} (coord {np.round(cq2_1,2)})")
    print(f"       Thm-1A max |beta_norm|={max(v[2] for v in s1_thm1.values()):.1e}, max |a2*tan(eps)/a1|={max(v[3] for v in s1_thm1.values()):.2e} << 1")
    assert np.max(np.abs(s1_thm1[4000.0][0] - cq2_sum)) < 0.08 and np.max(np.abs(s1_thm1[4000.0][1] - cq2_1)) < 0.08
    assert max(v[2] for v in s1_thm1.values()) < 1e-8 and max(v[3] for v in s1_thm1.values()) < 0.01

    # 1G: Proposition 1B — Exact GEC audit of Check-4 coordinate-space BC across Rc in [0.005, 0.30] fm
    k5f = Tlab_to_k_fm(5.0); t5_p2 = np.arctan(0.04*k5f**3)
    max_rho_3s1 = max_rho_3p2 = 0.0; min_dEd = 1e9
    for Rc in [0.30, 0.12, 0.06, 0.02, 0.005]:
        bA, _, di = exact_deuteron_QR(Rc, rtol=1e-12)
        min_dEd = min(min_dEd, di['mN_dE_bc'])
        r50 = solve_coupled_QR(k50f, Rc, bA, '3S1', rtol=1e-12)
        eps = r50[0][2]; dd1, dd2, _ = r50[3]
        assert dd1 + dd2 < 0 and dd1 < 0
        S_sum = -(dd1 + dd2); S_dif = -(dd1 - dd2)*np.cos(2*eps)
        a1f, a2f = 0.5*(1+S_dif/S_sum), 0.5*(1-S_dif/S_sum)
        max_rho_3s1 = max(max_rho_3s1, np.sqrt(max(0.0, a2f)/a1f)*abs(np.tan(eps)))
        bAp = exact_betaA_3P2(Rc, k5f, t5_p2, rtol=1e-12)
        for ke in [k25f, k50f]:
            rk = solve_coupled_QR(ke, Rc, bAp, '3P2', rtol=1e-12)
            ep = rk[0][2]; d1p, d2p, _ = rk[3]
            assert d1p + d2p < 0 and d1p < 0
            Ss = -(d1p + d2p); Sd = -(d1p - d2p)*np.cos(2*ep)
            a1p, a2p = 0.5*(1+Sd/Ss), 0.5*(1-Sd/Ss)
            max_rho_3p2 = max(max_rho_3p2, np.sqrt(max(0.0, a2p)/a1p)*abs(np.tan(ep)))
    print(f"  [1G] Prop. 1B Coord-BC audit [0.005..0.30 fm]: min(mN dEd/dbA)={min_dEd:.3f}>0, max|a2*tan/a1|: 3S1={max_rho_3s1:.2e}, 3P2={max_rho_3p2:.2e} << 1")
    assert min_dEd > 0.2 and max_rho_3s1 < 0.01 and max_rho_3p2 < 0.002
    print("  --> CHECK 1 PASSED!")

# ==============================================================================
# CHECK 2: THEOREM 2 — EXACT STAPP FACTORIZATION & ISOLATED GEC MECHANISM
# ==============================================================================
def run_check_2():
    print("\n" + "="*78)
    print("CHECK 2: THEOREM 2 — Universal Coupled-Channel Factorization & Isolated GECs")
    print("="*78)
    k30, k50 = Tlab_to_k_MeV(30.0), Tlab_to_k_MeV(50.0)
    max_rel = 0.0
    for Lam in [930.0, 1340.0, 2660.0, 5050.0]:
        C0 = fit_C0_3S1_sep(Lam, k30, np.radians(76.55), reg_pow=6, N=90, nz=56)
        r1 = eval_3S1_sep_k(k30, Lam, C0, reg_pow=6, N=90, nz=56)
        r2 = eval_3S1_sep_k(k50, Lam, C0, reg_pow=6, N=90, nz=56)
        M3 = np.array([[r1['fC'], r1['fD'], r1['fE']], [r2['fC'], r2['fD'], r2['fE']], [r2['gC'], r2['gD'], r2['gE']]])
        det_num = np.linalg.det(M3)
        X2 = 2*(r1['alpha']-r2['alpha'])*r1['fC'] + r1['beta']*r1['fP']
        X3 = 2*(r1['gamma']-r2['gamma'])*r1['fC'] + r1['delta']*r1['fP']
        P2 = r2['fC']*r2['gP'] - r2['gC']*r2['fP']
        det_ex = -(X2*r2['delta'] - X3*r2['beta'])*P2
        max_rel = max(max_rel, abs(det_num - det_ex)/abs(det_ex))
    print(f"  [2A] Exact 3x3 determinant factorization maxRelErr = {max_rel:.2e}")
    assert max_rel < 1e-8

    def thim_bracket(Lam, d1_lo):
        C0 = fit_C0_3S1_sep(Lam, k30, d1_lo, reg_pow=6, N=90, nz=56)
        r1 = eval_3S1_sep_k(k30, Lam, C0, reg_pow=6, N=90, nz=56)
        r2 = eval_3S1_sep_k(k50, Lam, C0, reg_pow=6, N=90, nz=56)
        return 2*(r1['alpha']-r2['alpha'])*r2['delta'] - 2*(r1['gamma']-r2['gamma'])*r2['beta']
    L1_phys = brentq(lambda L: thim_bracket(L, np.radians(76.55)), 1250.0, 1450.0, xtol=0.1)
    L1_shft = brentq(lambda L: thim_bracket(L, np.radians(85.00)), 1250.0, 1450.0, xtol=0.1)
    L2_phys = brentq(lambda L: thim_bracket(L, np.radians(76.55)), 4700.0, 5400.0, xtol=0.2)
    print(f"  [2B] Thim (2510.12207) isolated GECs: Lam_E1={L1_phys:.2f} MeV (LO +8.5 deg: {L1_shft:.2f}), Lam_E2={L2_phys:.2f} MeV")
    assert 1320 < L1_phys < 1360 and abs(L1_shft - L1_phys) < 2.0 and 5000 < L2_phys < 5150

    k1p = Tlab_to_k_MeV(1.0); k2p, k3p = 300.2, 201.0
    def plx_det(Lam, d1_lo):
        C0 = fit_C0_3S1_sep(Lam, k1p, d1_lo, reg_pow=4, N=90, nz=56, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        r1 = eval_3S1_sep_k(k1p, Lam, C0, reg_pow=4, N=90, nz=56, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        r2 = eval_3S1_sep_k(k2p, Lam, C0, reg_pow=4, N=90, nz=56, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        r3 = eval_3S1_sep_k(k3p, Lam, C0, reg_pow=4, N=90, nz=56, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        M3 = np.array([[r1['fC'], r1['fD'], r1['fE']], [r2['fC'], r2['fD'], r2['fE']], [r3['gC'], r3['gD'], r3['gE']]])
        return np.linalg.det(M3)/np.prod(np.linalg.norm(M3, axis=1))
    L_plx_1 = brentq(lambda L: plx_det(L, np.radians(147.74)), 1300.0, 1550.0, xtol=0.1)
    L_plx_2 = brentq(lambda L: plx_det(L, np.radians(152.74)), 1300.0, 1550.0, xtol=0.1)
    print(f"  [2C] PLX  (2508.06838) isolated GEC: Lam_E={L_plx_1:.2f} MeV (LO +5 deg: {L_plx_2:.2f}; paper: ~1434 MeV)")
    assert 1420 < L_plx_1 < 1450 and abs(L_plx_2 - L_plx_1) < 3.0
    print("  --> CHECK 2 PASSED!")

# ==============================================================================
# CHECK 3: THEOREM 3 — RENORMALIZED LO, POLE-FREE 3-CT DIVERGENCE & CLEAN SEP SCAN
# ==============================================================================
def solve_smooth_local_3CT(k, Rc, chan='3S1', C0=0.0, r0_fac=1e-2, rtol=1e-13, Rmax=16.0, do_tpe=False):
    l1, l2 = (0, 2) if chan == '3S1' else (1, 3)
    a3_s = A3R_3S1_FM if chan == '3S1' else A3A_3P2_FM
    r0 = r0_fac * Rc; E0 = k**2
    # Exact 2-term Frobenius series at r0 (prevents r0->0 ill-conditioning):
    W0_1 = C0 / Rc**2; W1_1 = -C0 / Rc**4
    c2_1 = (W0_1 - E0)/(2.0*(2*l1+3)); c4_1 = ((W0_1 - E0)*c2_1 + W1_1)/(4.0*(2*l1+5))
    c2_2 = (-E0)/(2.0*(2*l2+3)); c4_2 = ((-E0)*c2_2)/(4.0*(2*l2+5))
    p1 = 1.0 + c2_1*r0**2 + c4_1*r0**4; dp1 = (l1+1) + (l1+3)*c2_1*r0**2 + (l1+5)*c4_1*r0**4
    p2 = 1.0 + c2_2*r0**2 + c4_2*r0**4; dp2 = (l2+1) + (l2+3)*c2_2*r0**2 + (l2+5)*c4_2*r0**4
    Z = np.array([[r0*p1, 0.0], [0.0, r0*p2], [dp1, 0.0], [0.0, dp2]], dtype=float)
    diag_sc = [1.0/(r0**l1), 1.0/(r0**l2)]
    r_inner = [r0]
    while r_inner[-1] * 2.2 < Rc:
        r_inner.append(r_inner[-1] * 2.2)
    r_pts = r_inner + build_r_blocks(Rc, Rmax, a3_s)
    l1f, l2f = l1*(l1+1), l2*(l2+1)
    def rhs(r, y):
        M = y.reshape((4, 2)); t = (r/Rc)**2
        fc = (-np.expm1(-t))**3 if t < 35.0 else 1.0
        U0, _, _ = U_coupled(r, chan)
        vct = (C0/Rc**2)*np.exp(-t) if (C0 != 0.0 and t < 50.0) else 0.0
        dM = np.empty((4, 2)); dM[0:2, :] = M[2:4, :]
        dM[2, :] = (l1f/r**2 + fc*U0[0] + vct - k**2)*M[0,:] + (fc*U0[1])*M[1,:]
        dM[3, :] = (fc*U0[1])*M[0,:] + (l2f/r**2 + fc*U0[2] - k**2)*M[1,:]
        return dM.ravel()
    M_R = np.eye(2); I2 = np.zeros((2, 2))
    for i in range(len(r_pts)-1):
        ra, rb = r_pts[i], r_pts[i+1]
        if do_tpe:
            rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
            sol = solve_ivp(rhs, (ra, rb), Z.ravel(), method='DOP853', t_eval=np.append(rg, rb), rtol=rtol, atol=min(1e-15, rtol*1e-2))
            U_gl = sol.y[:, :-1].reshape((4, 2, len(rg)))[0:2]
            t_gl = (rg/Rc)**2
            fc5 = np.where(t_gl < 35.0, (-np.expm1(-t_gl))**5, 1.0)
            _, U2v, _ = U_coupled(rg, chan)
            V2m = np.array([[fc5*U2v[0], fc5*U2v[1]], [fc5*U2v[1], fc5*U2v[2]]])
            dI2 = np.einsum('ain,abn,bjn,n->ij', U_gl, V2m, U_gl, wg)
            Q, R = np.linalg.qr(sol.y[:, -1].reshape((4, 2))); Ri = np.linalg.inv(R)
            I2 = Ri.T @ (I2 + dI2) @ Ri; Z = Q; M_R = M_R @ Ri
        else:
            sol = solve_ivp(rhs, (ra, rb), Z.ravel(), method='DOP853', rtol=rtol, atol=min(1e-15, rtol*1e-2))
            Q, R = np.linalg.qr(sol.y[:, -1].reshape((4, 2))); Z = Q; M_R = M_R @ np.linalg.inv(R)
    x = k*Rmax
    F = np.array([x*spherical_jn(l1,x), x*spherical_jn(l2,x)]); G = np.array([-x*spherical_yn(l1,x), -x*spherical_yn(l2,x)])
    Fp = k*np.array([spherical_jn(l1,x)+x*spherical_jn(l1,x,derivative=True), spherical_jn(l2,x)+x*spherical_jn(l2,x,derivative=True)])
    Gp = -k*np.array([spherical_yn(l1,x)+x*spherical_yn(l1,x,derivative=True), spherical_yn(l2,x)+x*spherical_yn(l2,x,derivative=True)])
    A = np.zeros((2,2)); B = np.zeros((2,2))
    for idx in range(2):
        W = F[idx]*Gp[idx] - Fp[idx]*G[idx]
        A[idx,:] = (Gp[idx]*Z[idx,:]-G[idx]*Z[idx+2,:])/W; B[idx,:] = (-Fp[idx]*Z[idx,:]+F[idx]*Z[idx+2,:])/W
    Ai = np.linalg.inv(A); K = 0.5*(B@Ai + (B@Ai).T); Mi = np.linalg.inv(np.eye(2)-1j*K); S = (np.eye(2)+1j*K)@Mi
    d1 = 0.5*np.angle(S[0,0])
    if chan == '3S1' and d1 < 0: d1 += np.pi
    d2 = 0.5*np.angle(S[1,1]); eps = 0.5*np.arctan2((S[0,1]*np.exp(-1j*(d1+d2))/1j).real, abs(S[0,0]))
    F_out = np.diag(diag_sc) @ M_R @ Ai @ Mi
    v0, u0 = F_out[0,:], F_out[1,:]
    tv0 = np.array([np.exp(-1j*d1)*v0[0], np.exp(-1j*d2)*v0[1]])
    tu0 = np.array([np.exp(-1j*d1)*u0[0], np.exp(-1j*d2)*u0[1]])
    Bi = np.array([[np.cos(eps), -1j*np.sin(eps)], [-1j*np.sin(eps), np.cos(eps)]])
    a0, b0 = (Bi@tv0).real, (Bi@tu0).real
    s2 = (0.0, 0.0, 0.0)
    if do_tpe:
        dK = -(1.0/k)*(Ai.T @ I2 @ Ai); dS = 2j*(Mi @ dK @ Mi)
        s2 = ((dS[0,0]*np.exp(-2j*d1)).imag/(2*np.cos(2*eps)),
              (dS[1,1]*np.exp(-2j*d2)).imag/(2*np.cos(2*eps)),
              (dS[0,1]*np.exp(-1j*(d1+d2))).imag/(2*np.cos(2*eps)))
    return dict(d1=d1, d2=d2, eps=eps, a0=a0, b0=b0, s2=s2)

def exact_var_a2(k0, Rc, chan, C0, r0_fac=5e-3, rtol=1e-13, Rmatch=2.5):
    """Cancellation-free variational ODE computing a2 = (d^2 theta_A / dE^2) / (s1 / s0)."""
    l1, l2 = (0, 2) if chan == '3S1' else (1, 3)
    a3_s = A3R_3S1_FM if chan == '3S1' else A3A_3P2_FM
    r0 = r0_fac * Rc; E0 = k0**2
    W0_1 = C0 / Rc**2; W1_1 = -C0 / Rc**4
    def init_Z(E):
        c2_1 = (W0_1 - E)/(2.0*(2*l1+3)); c4_1 = ((W0_1 - E)*c2_1 + W1_1)/(4.0*(2*l1+5))
        c2_2 = (-E)/(2.0*(2*l2+3)); c4_2 = ((-E)*c2_2)/(4.0*(2*l2+5))
        p1 = 1 + c2_1*r0**2 + c4_1*r0**4; dp1 = (l1+1) + (l1+3)*c2_1*r0**2 + (l1+5)*c4_1*r0**4
        p2 = 1 + c2_2*r0**2 + c4_2*r0**4; dp2 = (l2+1) + (l2+3)*c2_2*r0**2 + (l2+5)*c4_2*r0**4
        return np.array([[r0*p1, 0.0], [0.0, r0*p2], [dp1, 0.0], [0.0, dp2]], dtype=float)
    Z0 = init_Z(E0); Z1 = (init_Z(E0+1)-init_Z(E0-1))/2; Z2 = init_Z(E0+1)-2*Z0+init_Z(E0-1)
    r_inner = [r0]
    while r_inner[-1]*2.2 < Rc: r_inner.append(r_inner[-1]*2.2)
    r_pts = r_inner + build_r_blocks(Rc, Rmatch, a3_s)
    l1f, l2f = l1*(l1+1), l2*(l2+1)
    def rhs(r, y):
        M0 = y[0:8].reshape((4,2)); M1 = y[8:16].reshape((4,2)); M2 = y[16:24].reshape((4,2))
        t = (r/Rc)**2; fc = (-np.expm1(-t))**3 if t < 35.0 else 1.0
        U0, _, _ = U_coupled(r, chan); vct = (C0/Rc**2)*np.exp(-t) if t < 50.0 else 0.0
        w00 = l1f/r**2 + fc*U0[0] + vct - E0; w01 = fc*U0[1]; w11 = l2f/r**2 + fc*U0[2] - E0
        out = np.empty(24)
        for idx, (M, src) in enumerate([(M0, None), (M1, -M0), (M2, -2.0*M1)]):
            dM = np.empty((4,2)); dM[0:2,:] = M[2:4,:]
            dM[2,:] = w00*M[0,:] + w01*M[1,:] + (0.0 if src is None else src[0,:])
            dM[3,:] = w01*M[0,:] + w11*M[1,:] + (0.0 if src is None else src[1,:])
            out[8*idx:8*(idx+1)] = dM.ravel()
        return out
    M_R = np.eye(2)
    for i in range(len(r_pts)-1):
        y0 = np.concatenate([Z0.ravel(), Z1.ravel(), Z2.ravel()])
        sol = solve_ivp(rhs, (r_pts[i], r_pts[i+1]), y0, method='DOP853', rtol=rtol, atol=1e-15)
        yf = sol.y[:, -1]
        Z0f, Z1f, Z2f = yf[0:8].reshape((4,2)), yf[8:16].reshape((4,2)), yf[16:24].reshape((4,2))
        Q, R = np.linalg.qr(Z0f); Ri = np.linalg.inv(R)
        Z0 = Q; Z1 = Z1f @ Ri; Z2 = Z2f @ Ri; M_R = M_R @ Ri
    _, s, Vt = np.linalg.svd(M_R)
    v0, v1 = Vt[0], Vt[1]; wR = Z0 @ v1
    a1 = -np.dot(wR, Z1 @ v0)
    a2 = -(np.dot(wR, Z2 @ v0) + 2.0*a1*np.dot(wR, Z1 @ v1))
    return a2, s[1]/s[0]

def eval_3ct_2ct_coord(Rc, c0, chan, k1, k2, k3, t1, t2, te2, r0_fac=1e-2, rtol=1e-13, do_tpe=True):
    r1 = solve_smooth_local_3CT(k1, Rc, chan, C0=c0, r0_fac=r0_fac, rtol=rtol, do_tpe=do_tpe)
    r2 = solve_smooth_local_3CT(k2, Rc, chan, C0=c0, r0_fac=r0_fac, rtol=rtol, do_tpe=do_tpe)
    r3 = solve_smooth_local_3CT(k3, Rc, chan, C0=c0, r0_fac=r0_fac, rtol=rtol, do_tpe=do_tpe)
    def mats(r, k):
        # Exact F_l = k r j_l(kr) normalization gives fac = -1/(k cos(2 eps)) (NOT -k/cos(2 eps)!)
        eps, a0, b0 = r['eps'], r['a0'], r['b0']; fac = -1.0/(k*np.cos(2*eps))
        fC = fac*(a0[0]**2*np.cos(eps)**2 - a0[1]**2*np.sin(eps)**2); fD = 2*k**2*fC
        fE = fac*2*(a0[0]*b0[0]*np.cos(eps)**2 - a0[1]*b0[1]*np.sin(eps)**2)
        gC = fac*a0[0]*a0[1]*np.cos(2*eps); gD = 2*k**2*gC
        gE = fac*(a0[0]*b0[1] + a0[1]*b0[0])*np.cos(2*eps)
        return (fC, fD, fE), (gC, gD, gE)
    f1, _ = mats(r1, k1); f2, g2 = mats(r2, k2); f3, _ = mats(r3, k3)
    M3 = np.array([f1, f2, g2])
    cu = np.linalg.solve(M3, np.array([0.0, 0.0, 1.0]))
    ud1 = np.dot(cu, f3)
    # Also verify exact algebraic decomposition of unit_d1:
    def stapp_p(r, k):
        eps, a0, b0 = r['eps'], r['a0'], r['b0']; n2 = np.dot(a0, a0)
        ap = np.array([-a0[1], a0[0]])/n2; fac = -1.0/(k*np.cos(2*eps))
        fC = fac*(a0[0]**2*np.cos(eps)**2 - a0[1]**2*np.sin(eps)**2)
        gC = fac*a0[0]*a0[1]*np.cos(2*eps)
        fP = fac*2*(a0[0]*ap[0]*np.cos(eps)**2 - a0[1]*ap[1]*np.sin(eps)**2)
        gP = fac*(a0[0]*ap[1] + a0[1]*ap[0])*np.cos(2*eps)
        return fC, gC, fP, gP, np.dot(a0,b0)/n2, a0[0]*b0[1]-a0[1]*b0[0]
    p1, p2, p3 = stapp_p(r1, k1), stapp_p(r2, k2), stapp_p(r3, k3)
    P2 = p2[0]*p2[3] - p2[1]*p2[2]
    X1 = -(p2[0]/P2)*(p1[5]/p2[5])*(p1[2]/p1[0]); X2 = -p2[2]/P2
    w = (k3**2 - k1**2)/(k2**2 - k1**2)
    ud1_exact = (X1 + w*(X2 - X1))*p3[0] + (p2[0]/P2)*(p3[5]/p2[5])*p3[2] + 2*(p2[0]*p3[0]/P2)*(p3[4] - (p1[4] + w*(p2[4]-p1[4])))/p2[5]
    dn2 = p2[5] / (np.linalg.norm(r2['a0'])*np.linalg.norm(r2['b0']))
    d1_q2_3 = d1_q2_2 = 0.0
    if do_tpe:
        rhs = np.array([t1-r1['d1']-r1['s2'][0], t2-r2['d1']-r2['s2'][0], te2-r2['eps']-r2['s2'][2]])
        c3 = np.linalg.solve(M3, rhs); c2 = np.linalg.solve(M3[:2,:2], rhs[:2])
        d1_q2_3 = np.degrees(r3['d1']+r3['s2'][0]+np.dot(c3, f3))
        d1_q2_2 = np.degrees(r3['d1']+r3['s2'][0]+c2[0]*f3[0]+c2[1]*f3[1])
    return dict(d1_lo=np.degrees(r1['d1']), ud1=ud1, ud1_exact=ud1_exact, dn2=dn2,
                d1_q2_3=d1_q2_3, d1_q2_2=d1_q2_2, a0n2=np.dot(r2['a0'], r2['a0']))

def run_check_3():
    print("\n" + "="*78)
    print("CHECK 3: THEOREM 3 — Redone Renormalized-LO 3-CT Divergence & Clean Sep Scan")
    print("="*78)
    k30f, k50f, k150f = Tlab_to_k_fm(30.0), Tlab_to_k_fm(50.0), Tlab_to_k_fm(150.0)
    t30, t50, te50 = np.radians(76.55), np.radians(62.77), np.radians(2.11)

    # 3A: Renormalized smooth local 3S1-3D1 across 5 limit-cycle branches (ZERO poles inside branches!)
    # Pre-verified LO-renormalized (delta_3S1(30)=76.550 deg) points refined via brentq:
    pts_3s1_init = [
        (0.2500, -2.138), (0.1783, -11.806), (0.1400, -5.010), (0.1100, +11.241),
        (0.1048, -14.922), (0.0864, -6.108), (0.0712, +13.000),
        (0.0678, -16.439), (0.0587, -6.939), (0.0508, +11.498),
        (0.0484, -19.012), (0.0439, -10.810), (0.0419, -5.825), (0.0380, +10.299),
    ]
    print("  [3A] Renormalized 3S1-3D1 smooth local coordinate space (delta_3S1(30)=76.550 deg exact!):")
    max_lo_err = max_alg_err_mod = max_alg_err_all = 0.0
    q2_2ct_hi = []; branch_peaks = {}
    for Rc, c_init in pts_3s1_init:
        def err_lo(c):
            d1 = solve_smooth_local_3CT(k30f, Rc, '3S1', C0=c, rtol=1e-12, do_tpe=False)['d1']
            return (d1 - t30 + np.pi/2) % np.pi - np.pi/2
        c0 = brentq(err_lo, c_init - 0.5, c_init + 0.5, xtol=1e-12)
        res = eval_3ct_2ct_coord(Rc, c0, '3S1', k30f, k50f, k150f, t30, t50, te50, rtol=1e-13, do_tpe=True)
        max_lo_err = max(max_lo_err, abs(res['d1_lo'] - 76.55))
        aerr = abs(res['ud1'] - res['ud1_exact'])/max(1.0, abs(res['ud1']))
        max_alg_err_all = max(max_alg_err_all, aerr)
        if Rc >= 0.10: max_alg_err_mod = max(max_alg_err_mod, aerr)
        if Rc <= 0.11: q2_2ct_hi.append(res['d1_q2_2'])
        if Rc in (0.1100, 0.0712, 0.0508, 0.0380): branch_peaks[Rc] = abs(res['ud1'])
        print(f"       Rc={Rc:.4f} C0={c0:+7.3f} LO(30)={res['d1_lo']:.3f} | ud1={res['ud1']:+10.3f} | Q2(150): 3CT={res['d1_q2_3']:+10.3f}, 2CT={res['d1_q2_2']:7.4f} | dn={res['dn2']:+.2e} | |a0|^2={res['a0n2']:.2e}")
    # Dual ODE tolerance + r0 independence at Rc=0.0380 fm:
    c0_38 = brentq(lambda c: (solve_smooth_local_3CT(k30f, 0.0380, '3S1', C0=c, rtol=1e-12)['d1'] - t30 + np.pi/2) % np.pi - np.pi/2, 9.8, 10.8, xtol=1e-12)
    u38_13 = eval_3ct_2ct_coord(0.0380, c0_38, '3S1', k30f, k50f, k150f, t30, t50, te50, r0_fac=1e-2, rtol=1e-13, do_tpe=False)['ud1']
    u38_11 = eval_3ct_2ct_coord(0.0380, c0_38, '3S1', k30f, k50f, k150f, t30, t50, te50, r0_fac=1e-2, rtol=1e-11, do_tpe=False)['ud1']
    u38_r0 = eval_3ct_2ct_coord(0.0380, c0_38, '3S1', k30f, k50f, k150f, t30, t50, te50, r0_fac=2e-2, rtol=1e-13, do_tpe=False)['ud1']
    print(f"       Check @ Rc=0.0380: algErr(>=0.1)={max_alg_err_mod:.1e}, algErr(all)={max_alg_err_all:.1e}, rtol11 rel={abs(u38_13-u38_11)/abs(u38_13):.2e}, r0=2e-2 rel={abs(u38_13-u38_r0)/abs(u38_13):.2e}")
    print(f"       Per-branch peak |ud1| growth: 0.110({branch_peaks[0.1100]:.2f}) -> 0.071({branch_peaks[0.0712]:.2f}) -> 0.051({branch_peaks[0.0508]:.1f}) -> 0.038({branch_peaks[0.0380]:.1f}); 2-CT spread={np.ptp(q2_2ct_hi):.4f} deg")
    assert max_lo_err < 1e-3 and max_alg_err_mod < 1e-6 and max_alg_err_all < 5e-3 and np.ptp(q2_2ct_hi) < 0.10
    assert branch_peaks[0.0380] > 2000.0 and abs(u38_13-u38_11)/abs(u38_13) < 1e-2 and abs(u38_13-u38_r0)/abs(u38_13) < 1e-2

    # Single continuous fixed-nD branch (ZERO branch jumps, ZERO sign flips of dn!):
    single_pts = [(0.0680, +21.68), (0.0579, +72.34), (0.0493, +174.61), (0.0420, +406.74)]
    s_uds, s_2ct, s_dns = [], [], []
    for Rc, c_init in single_pts:
        c0 = brentq(lambda c: (solve_smooth_local_3CT(k30f, Rc, '3S1', C0=c, rtol=1e-12)['d1'] - t30 + np.pi/2) % np.pi - np.pi/2, c_init-2.0, c_init+2.0, xtol=1e-12)
        res = eval_3ct_2ct_coord(Rc, c0, '3S1', k30f, k50f, k150f, t30, t50, te50, rtol=1e-13, do_tpe=True)
        s_uds.append(res['ud1']); s_2ct.append(res['d1_q2_2']); s_dns.append(res['dn2'])
    print(f"       Single continuous branch (0.068->0.042 fm, dn<0 all): ud1={[round(float(x),1) for x in s_uds]}, 2CT={[round(float(x),3) for x in s_2ct]}")
    assert all(d < 0 for d in s_dns) and abs(s_uds[-1]) > 100.0 and np.ptp(s_2ct) < 0.02

    # 3B: Cancellation-free exact variational ODE a2 = (d^2 theta_A / dE^2)/(s1/s0) in 3S1 & 3P2 (down to 0.0058 fm!)
    print("  [3B] Cancellation-free exact variational ODE (3S1-3D1 & 3P2-3F2, LO renormalized):")
    k5f = Tlab_to_k_fm(5.0); t5_p2 = np.arctan(0.04*k5f**3)
    var_3s1 = []
    for Rc, c_init in [(0.1048, -14.922), (0.0678, -16.439), (0.0484, -19.012), (0.0380, +10.299)]:
        c0 = brentq(lambda c: (solve_smooth_local_3CT(k30f, Rc, '3S1', C0=c, rtol=1e-12)['d1'] - t30 + np.pi/2) % np.pi - np.pi/2, c_init-0.5, c_init+0.5, xtol=1e-12)
        a2, sr = exact_var_a2(k50f, Rc, '3S1', c0, 5e-3, 1e-13)
        a2b, _ = exact_var_a2(k50f, Rc, '3S1', c0, 5e-3, 1e-11)
        var_3s1.append((Rc, a2, abs(a2-a2b)/abs(a2), sr))
    print("       3S1-3D1 a2: " + ", ".join([f"{r:.4f}:{a:+.2e}(err {e:.0e})" for r,a,e,_ in var_3s1]))
    var_3p2 = []
    for Rc, c_init in [(0.0547, -19.60), (0.0226, +7.48), (0.0136, -44.37), (0.0100, -13.46), (0.0080, -55.88), (0.0068, -53.86), (0.0058, -47.36)]:
        c0 = brentq(lambda c: (solve_smooth_local_3CT(k5f, Rc, '3P2', C0=c, rtol=1e-11)['d1'] - t5_p2 + np.pi/2) % np.pi - np.pi/2, c_init-1.5, c_init+1.5, xtol=1e-11)
        a2, sr = exact_var_a2(k50f, Rc, '3P2', c0, 5e-3, 1e-13)
        a2_r0, _ = exact_var_a2(k50f, Rc, '3P2', c0, 2e-3, 1e-13)
        a2_11, _ = exact_var_a2(k50f, Rc, '3P2', c0, 5e-3, 1e-11)
        var_3p2.append((Rc, a2, abs(a2-a2_r0)/abs(a2), abs(a2-a2_11)/abs(a2), sr))
    print("       3P2-3F2 a2: " + ", ".join([f"{r:.4f}:{a:+.2e}(r0:{er:.0e},tol:{et:.0e})" for r,a,er,et,_ in var_3p2]))
    assert abs(var_3s1[-1][1]) > 1000.0 and var_3s1[-1][2] < 1e-8
    assert abs(var_3p2[-1][1]) > 150.0 and abs(var_3p2[-1][1])/abs(var_3p2[0][1]) > 1e4 and var_3p2[-1][2] < 1e-2 and var_3p2[-1][3] < 1e-7

    # 3C: Corrected mesh-converged separable p-space scan (separating 23.89 & ~27.1 GeV GEC poles from 29-32 GeV off-pole growth!)
    print("  [3C] Separable exp(-(p/Lam)^6) p-space scan (clustered quad, pmax=2*Lam):")
    k30m, k50m, k150m = Tlab_to_k_MeV(30.0), Tlab_to_k_MeV(50.0), Tlab_to_k_MeV(150.0)
    def run_p(Lam_gev, N=350, nz=96):
        Lam = Lam_gev * 1000.0
        C0 = fit_C0_3S1_sep(Lam, k30m, t30, 6, N, nz)
        r30, r50, r150 = [eval_3S1_sep_k(k, Lam, C0, 6, N, nz, do_tpe=True) for k in [k30m, k50m, k150m]]
        M3 = np.array([[r30['fC'], r30['fD'], r30['fE']], [r50['fC'], r50['fD'], r50['fE']], [r50['gC'], r50['gD'], r50['gE']]])
        rhs = np.array([t30-r30['d1']-r30['s2pi'][0], t50-r50['d1']-r50['s2pi'][0], te50-r50['eps']-r50['s2pi'][2]])
        c3 = np.linalg.solve(M3, rhs); c2 = np.linalg.solve(M3[:2,:2], rhs[:2])
        cu = np.linalg.solve(M3, np.array([0.0, 0.0, 1.0]))
        d1_3 = np.degrees(r150['d1']+r150['s2pi'][0]+c3[0]*r150['fC']+c3[1]*r150['fD']+c3[2]*r150['fE'])
        d1_2 = np.degrees(r150['d1']+r150['s2pi'][0]+c2[0]*r150['fC']+c2[1]*r150['fD'])
        ud1 = cu[0]*r150['fC']+cu[1]*r150['fD']+cu[2]*r150['fE']
        det_n = np.linalg.det(M3)/np.prod(np.linalg.norm(M3, axis=1))
        return d1_3, d1_2, ud1, det_n
    sep_res = {}
    for Lg in [8.0, 16.0, 20.0, 23.8, 24.0, 26.0, 29.0, 31.0, 32.0]:
        sep_res[Lg] = run_p(Lg, N=350, nz=96)
        d3, d2, ud, dn = sep_res[Lg]
        tag = " [pole side]" if Lg in (23.8, 24.0) else (" [off-pole max|det|]" if Lg == 29.0 else "")
        print(f"       Lam={Lg:4.1f} GeV (N=350): 3CT={d3:+8.3f}, 2CT={d2:7.4f}, ud1={ud:+8.2f}, det_n={dn:+.2e}{tag}")
    # Mesh convergence check at off-pole 29 & 32 GeV (N=350 vs N=500):
    d3_29_500, d2_29_500, ud_29_500, _ = run_p(29.0, N=500, nz=112)
    d3_32_500, d2_32_500, ud_32_500, _ = run_p(32.0, N=500, nz=112)
    print(f"       Mesh check N=350->500: 29 GeV 3CT={sep_res[29.0][0]:.3f}->{d3_29_500:.3f} (ud1={sep_res[29.0][2]:.2f}->{ud_29_500:.2f}); 32 GeV 3CT={sep_res[32.0][0]:.3f}->{d3_32_500:.3f}")
    # Confirm pole sign change between 23.8 & 24.0, return at 26.0, and converged off-pole growth at 29-32 GeV:
    assert sep_res[23.8][3] * sep_res[24.0][3] < 0
    assert abs(sep_res[26.0][0] - 25.01) < 0.05
    assert abs(sep_res[29.0][0] - d3_29_500) < 0.15 and abs(d3_29_500 - d2_29_500) > 8.0
    assert abs(sep_res[32.0][0] - d3_32_500) < 0.40 and abs(d3_32_500 - d2_32_500) > 11.5
    assert max(abs(sep_res[L][1] - 25.95) for L in [8.0, 20.0, 26.0, 29.0, 32.0]) < 0.015
    print("  --> CHECK 3 PASSED!")

# ==============================================================================
# CHECK 4: QR-DWPT BENCHMARKS, DEUTERON, DENSE MULTI-CHANNEL CUTOFF AUDIT & WKB
# ==============================================================================
def run_check_4():
    print("\n" + "="*78)
    print("CHECK 4: QR-DWPT (Rc -> 0.005 fm), Deuteron, Dense Cutoff Audit & WKB Scaling")
    print("="*78)
    # 4A: Coordinate TPE vs 1711.08821 spectral integrals
    r_chk = 1.0
    wc_cl, _, _ = V2pi_NLO_r(r_chk); vc_cl, _, _ = V2pi_N2LO_r(r_chk)
    def int_wc(t):
        mu = 2*MPI_FM*np.cosh(t); sq = 2*MPI_FM*np.sinh(t)
        term = (4*MPI_FM**2*(5*GA**4-4*GA**2-1)-mu**2*(23*GA**4-10*GA**2-1))*sq - 48*GA**4*MPI_FM**4/sq
        return term*sq*np.exp(-mu*r_chk)/(768*np.pi*FPI_FM**4*2*np.pi**2*r_chk)
    def int_vc(mu):
        rc = -(3*GA**2/(64*FPI_FM**4))*(2*MPI_FM**2*(2*C1_FM-C3_FM)+C3_FM*mu**2)*(2*MPI_FM**2-mu**2)/mu
        return mu*rc*np.exp(-mu*r_chk)/(2*np.pi**2*r_chk)
    e_wc = abs(wc_cl - quad(int_wc, 0, 18, epsrel=1e-13)[0])/abs(wc_cl)
    e_vc = abs(vc_cl - quad(int_vc, 2*MPI_FM, np.inf, epsrel=1e-13)[0])/abs(vc_cl)
    print(f"  [4A] Coordinate TPE vs 1711.08821 spectral integrals: relErr(WC)={e_wc:.2e}, relErr(VC)={e_vc:.2e}")
    assert e_wc < 1e-12 and e_vc < 1e-12

    # 4B: QR-DWPT finite-difference self-test + K-matrix symmetry at Rc = 0.005 fm
    k5, k25, k50, k75, k100, k150 = [Tlab_to_k_fm(E) for E in [5.0, 25.0, 50.0, 75.0, 100.0, 150.0]]
    (d1, _, _, _, _), _, _, sbc = solve_coupled_QR(k50, 0.30, 0.4, '3S1', compute_dwpt=True, rtol=1e-12)
    db = 1e-6
    d1p = solve_coupled_QR(k50, 0.30, 0.4+db, '3S1', compute_dwpt=False, rtol=1e-12)[0]
    d1m = solve_coupled_QR(k50, 0.30, 0.4-db, '3S1', compute_dwpt=False, rtol=1e-12)[0]
    e_qr = abs(sbc[0] - (d1p-d1m)/(2*db))/abs(sbc[0])
    bA_005, _, _ = exact_deuteron_QR(0.005, rtol=1e-12)
    _, _, _, _, ka_3s1 = solve_coupled_QR(k100, 0.005, bA_005, '3S1', compute_dwpt=False, rtol=1e-12)
    bA_p2_005 = exact_betaA_3P2(0.005, k5, np.arctan(0.04*k5**3), rtol=1e-12)
    _, _, _, _, ka_3p2 = solve_coupled_QR(k100, 0.005, bA_p2_005, '3P2', compute_dwpt=False, rtol=1e-12)
    print(f"  [4B] QR-DWPT FinDiff relErr={e_qr:.2e}; Rc=0.005 fm K_asym: 3S1={ka_3s1:.2e}, 3P2={ka_3p2:.2e}")
    assert e_qr < 1e-7 and ka_3s1 < 1e-11 and ka_3p2 < 1e-11

    # 4C: Deuteron observables (LO, Q^2, Q^3) — single-phase AND unconditionally GEC-free eigenphase-sum fits!
    t50_1 = np.radians(EMP['3S1'][50]); t50_sum = np.radians(EMP['3S1'][50] + EMP['3D1'][50])
    deut_s = {}; deut_sum = {}
    for Rc in [0.30, 0.06, 0.04, 0.02]:
        bA, base, di = exact_deuteron_QR(Rc, rtol=1e-13)
        r50 = solve_coupled_QR(k50, Rc, bA, '3S1', rtol=1e-13)
        M_s = np.array([[di['mN_dE_bc'], -GAMMA_D**2*di['mN_dE_bc']], [r50[3][0], k50**2*r50[3][0]]])
        cq2_s = np.linalg.solve(M_s, [-di['mN_dE_U2'], t50_1-r50[0][0]-r50[1][0]])
        cq3_s = np.linalg.solve(M_s, [-(di['mN_dE_U2']+di['mN_dE_U3']), t50_1-r50[0][0]-r50[1][0]-r50[2][0]])
        bc_sum = r50[3][0]+r50[3][1]
        M_sm = np.array([[di['mN_dE_bc'], -GAMMA_D**2*di['mN_dE_bc']], [bc_sum, k50**2*bc_sum]])
        cq3_sm = np.linalg.solve(M_sm, [-(di['mN_dE_U2']+di['mN_dE_U3']), t50_sum-(r50[0][0]+r50[0][1])-(r50[1][0]+r50[1][1])-(r50[2][0]+r50[2][1])])
        e2 = min(1e-6, 1e-4*Rc**2); e3 = min(1e-7, 1e-5*Rc**3)
        d2e = (exact_deuteron_QR(Rc, +e2, 0.0, rtol=1e-13)[1] - exact_deuteron_QR(Rc, -e2, 0.0, rtol=1e-13)[1])/(2*e2)
        d3e = (exact_deuteron_QR(Rc, 0.0, +e3, rtol=1e-13)[1] - exact_deuteron_QR(Rc, 0.0, -e3, rtol=1e-13)[1])/(2*e3)
        def mk_d(dext, cq):
            dN = di['mN_dE_bc']*cq[1]
            return np.array([base[0]+dext[0], base[1]+dext[1]+0.5*base[1]*dN,
                             np.sqrt(base[2])+(dext[2]+base[2]*dN)/(2*np.sqrt(base[2])), base[3]+dext[3]+base[3]*dN])
        deut_s[Rc] = (np.array([base[0], base[1], np.sqrt(base[2]), base[3]]), mk_d(d2e, cq2_s), mk_d(d2e+d3e, cq3_s))
        deut_sum[Rc] = mk_d(d2e+d3e, cq3_sm)
    for lbl, dv in [('LO', deut_s[0.02][0]), ('Q^2', deut_s[0.02][1]), ('Q^3 (1-ph)', deut_s[0.02][2]), ('Q^3 (sum) ', deut_sum[0.02])]:
        print(f"  [4C] Deuteron {lbl:10s} (Rc=0.02): eta={dv[0]:.5f}, A_S={dv[1]:.5f}, r_m={dv[2]:.4f}, Q_d={dv[3]:.4f}")
    q4_deut = (MPI_MEV/600.0)**4  # 0.00280
    d_old_rel = np.max(np.abs(deut_s[0.30][2] - deut_s[0.02][2]) / deut_s[0.02][2])
    d_new_rel = np.max(np.ptp(np.array([deut_s[r][2] for r in [0.06, 0.04, 0.02]]), axis=0) / deut_s[0.02][2])
    print(f"       Deuteron max rel cutoff var: [0.02..0.30]={d_old_rel:.4f} (FAILS Q^4={q4_deut:.4f}), [0.02..0.06]={d_new_rel:.5f} (PASSES by {q4_deut/d_new_rel:.0f}x!)")
    assert d_old_rel > q4_deut and d_new_rel < 0.1 * q4_deut
    assert abs(deut_s[0.02][2][1] - DEUT_EXP['A_S']) < 0.001 and abs(deut_s[0.02][2][0] - DEUT_EXP['eta']) < 0.0005

    # 4D: Dense multi-channel cutoff-variation audit (ALL channels, old Rc<=0.30 vs narrowed Rc<=0.06 fm!)
    rcs_dense = [0.30, 0.25, 0.20, 0.16, 0.13, 0.10, 0.08, 0.06, 0.055, 0.05, 0.045, 0.04, 0.035, 0.03, 0.02, 0.01]
    t5_p2 = np.arctan(0.04*k5**3); t25_p2, t50_p2 = np.radians(EMP['3P2'][25]), np.radians(EMP['3P2'][50])
    t25_p0, t50_p0 = np.radians(EMP['3P0'][25]), np.radians(EMP['3P0'][50])
    cs_1s0 = CubicSpline([10, 25, 50, 100, 150, 200], [59.78, 50.58, 39.95, 25.67, 15.52, 7.59])
    t5s, t25s, t50s, t75s = [np.radians(x) for x in [63.51, 50.58, 39.95, float(cs_1s0(75.0))]]

    data = {ch: {} for ch in ['3S1','3D1','eps1','3P2','3F2','eps2','3P0','1S0']}
    data50 = {ch: {} for ch in ['3S1','3D1','eps1','3P2','3F2','eps2','3P0']}
    data150 = {ch: {} for ch in ['3S1','3D1','eps1','3P2','3F2','eps2','3P0']}
    lo100 = {}; q2_100 = {}; sum100_3s1 = None; sum100_3p2 = None; v1s0_3ct = {}
    for Rc in rcs_dense:
        bA, _, di = exact_deuteron_QR(Rc, rtol=1e-12)
        r50 = solve_coupled_QR(k50, Rc, bA, '3S1', rtol=1e-12)
        r100 = solve_coupled_QR(k100, Rc, bA, '3S1', rtol=1e-12)
        M2 = np.array([[di['mN_dE_bc'], -GAMMA_D**2*di['mN_dE_bc']], [r50[3][0], k50**2*r50[3][0]]])
        cq2 = np.linalg.solve(M2, [-di['mN_dE_U2'], t50_1-r50[0][0]-r50[1][0]])
        cq3 = np.linalg.solve(M2, [-(di['mN_dE_U2']+di['mN_dE_U3']), t50_1-r50[0][0]-r50[1][0]-r50[2][0]])
        q3_100 = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+np.array(r100[2][:3])+(cq3[0]+cq3[1]*k100**2)*np.array(r100[3][:3]))
        data['3S1'][Rc], data['3D1'][Rc], data['eps1'][Rc] = q3_100
        q3_50 = np.degrees(np.array(r50[0][:3])+np.array(r50[1][:3])+np.array(r50[2][:3])+(cq3[0]+cq3[1]*k50**2)*np.array(r50[3][:3]))
        data50['3S1'][Rc], data50['3D1'][Rc], data50['eps1'][Rc] = q3_50
        if Rc in (0.30, 0.06, 0.04, 0.02, 0.01):
            r150 = solve_coupled_QR(k150, Rc, bA, '3S1', rtol=1e-12)
            q3_150 = np.degrees(np.array(r150[0][:3])+np.array(r150[1][:3])+np.array(r150[2][:3])+(cq3[0]+cq3[1]*k150**2)*np.array(r150[3][:3]))
            data150['3S1'][Rc], data150['3D1'][Rc], data150['eps1'][Rc] = q3_150
        if Rc == 0.01:
            lo100['3S1'], lo100['3D1'], lo100['eps1'] = np.degrees(r100[0][:3])
            q2_100['3S1'], q2_100['3D1'], q2_100['eps1'] = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+(cq2[0]+cq2[1]*k100**2)*np.array(r100[3][:3]))
            bcs = r50[3][0]+r50[3][1]
            csm = np.linalg.solve([[di['mN_dE_bc'], -GAMMA_D**2*di['mN_dE_bc']], [bcs, k50**2*bcs]],
                                  [-(di['mN_dE_U2']+di['mN_dE_U3']), t50_sum-(r50[0][0]+r50[0][1])-(r50[1][0]+r50[1][1])-(r50[2][0]+r50[2][1])])
            sum100_3s1 = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+np.array(r100[2][:3])+(csm[0]+csm[1]*k100**2)*np.array(r100[3][:3]))

        # 3P2-3F2
        bAp = exact_betaA_3P2(Rc, k5, t5_p2, rtol=1e-12)
        p25 = solve_coupled_QR(k25, Rc, bAp, '3P2', rtol=1e-12)
        p50 = solve_coupled_QR(k50, Rc, bAp, '3P2', rtol=1e-12)
        p100 = solve_coupled_QR(k100, Rc, bAp, '3P2', rtol=1e-12)
        M2p = np.array([[p25[3][0], k25**2*p25[3][0]], [p50[3][0], k50**2*p50[3][0]]])
        cq2p = np.linalg.solve(M2p, [t25_p2-p25[0][0]-p25[1][0], t50_p2-p50[0][0]-p50[1][0]])
        cq3p = np.linalg.solve(M2p, [t25_p2-p25[0][0]-p25[1][0]-p25[2][0], t50_p2-p50[0][0]-p50[1][0]-p50[2][0]])
        q3p = np.degrees(np.array(p100[0][:3])+np.array(p100[1][:3])+np.array(p100[2][:3])+(cq3p[0]+cq3p[1]*k100**2)*np.array(p100[3][:3]))
        data['3P2'][Rc], data['3F2'][Rc], data['eps2'][Rc] = q3p
        q3p50 = np.degrees(np.array(p50[0][:3])+np.array(p50[1][:3])+np.array(p50[2][:3])+(cq3p[0]+cq3p[1]*k50**2)*np.array(p50[3][:3]))
        data50['3P2'][Rc], data50['3F2'][Rc], data50['eps2'][Rc] = q3p50
        if Rc in (0.30, 0.06, 0.04, 0.02, 0.01):
            p150 = solve_coupled_QR(k150, Rc, bAp, '3P2', rtol=1e-12)
            q3p150 = np.degrees(np.array(p150[0][:3])+np.array(p150[1][:3])+np.array(p150[2][:3])+(cq3p[0]+cq3p[1]*k150**2)*np.array(p150[3][:3]))
            data150['3P2'][Rc], data150['3F2'][Rc], data150['eps2'][Rc] = q3p150
        if Rc == 0.01:
            lo100['3P2'], lo100['3F2'], lo100['eps2'] = np.degrees(p100[0][:3])
            q2_100['3P2'], q2_100['3F2'], q2_100['eps2'] = np.degrees(np.array(p100[0][:3])+np.array(p100[1][:3])+(cq2p[0]+cq2p[1]*k100**2)*np.array(p100[3][:3]))
            t25_sp = np.radians(EMP['3P2'][25]+EMP['3F2'][25]); t50_sp = np.radians(EMP['3P2'][50]+EMP['3F2'][50])
            Msm = np.array([[p25[3][0]+p25[3][1], k25**2*(p25[3][0]+p25[3][1])], [p50[3][0]+p50[3][1], k50**2*(p50[3][0]+p50[3][1])]])
            csm2 = np.linalg.solve(Msm, [t25_sp-(p25[0][0]+p25[0][1])-(p25[1][0]+p25[1][1])-(p25[2][0]+p25[2][1]),
                                         t50_sp-(p50[0][0]+p50[0][1])-(p50[1][0]+p50[1][1])-(p50[2][0]+p50[2][1])])
            sum100_3p2 = np.degrees(np.array(p100[0][:3])+np.array(p100[1][:3])+np.array(p100[2][:3])+(csm2[0]+csm2[1]*k100**2)*np.array(p100[3][:3]))

        # 3P0
        b0p = exact_beta_uncoupled(Rc, k25, t25_p0, '3P0', 1, A3_3P0_FM)
        q25 = solve_uncoupled_r(k25, Rc, b0p, '3P0', 1, A3_3P0_FM)
        q50 = solve_uncoupled_r(k50, Rc, b0p, '3P0', 1, A3_3P0_FM)
        q100 = solve_uncoupled_r(k100, Rc, b0p, '3P0', 1, A3_3P0_FM)
        M20 = np.array([[q25[3], k25**2*q25[3]], [q50[3], k50**2*q50[3]]])
        c20 = np.linalg.solve(M20, [t25_p0-q25[0]-q25[1], t50_p0-q50[0]-q50[1]])
        c30 = np.linalg.solve(M20, [t25_p0-q25[0]-q25[1]-q25[2], t50_p0-q50[0]-q50[1]-q50[2]])
        data['3P0'][Rc] = np.degrees(q100[0]+q100[1]+q100[2]+(c30[0]+c30[1]*k100**2)*q100[3])
        data50['3P0'][Rc] = np.degrees(q50[0]+q50[1]+q50[2]+(c30[0]+c30[1]*k50**2)*q50[3])
        if Rc in (0.30, 0.06, 0.04, 0.02, 0.01):
            q150 = solve_uncoupled_r(k150, Rc, b0p, '3P0', 1, A3_3P0_FM)
            data150['3P0'][Rc] = np.degrees(q150[0]+q150[1]+q150[2]+(c30[0]+c30[1]*k150**2)*q150[3])
        if Rc == 0.01:
            lo100['3P0'] = np.degrees(q100[0]); q2_100['3P0'] = np.degrees(q100[0]+q100[1]+(c20[0]+c20[1]*k100**2)*q100[3])

        # 1S0 (4-CT at Q^3 vs 3-CT log divergence)
        b0 = exact_beta_uncoupled(Rc, k5, t5s, '1S0', 0, 0.0)
        def gk(k):
            d0, d2, d3, db = solve_uncoupled_r(k, Rc, b0, '1S0', 0, 0.0)
            if d0 < 0 and k < 0.8: d0 += np.pi
            eb = 1e-5
            dp = solve_uncoupled_r(k, Rc, b0+eb, '1S0', 0, 0.0)[0]; dm = solve_uncoupled_r(k, Rc, b0-eb, '1S0', 0, 0.0)[0]
            if dp < 0 and k < 0.8: dp += np.pi
            if dm < 0 and k < 0.8: dm += np.pi
            return d0, d2, d3, db, (dp-2*d0+dm)/eb**2
        r5, r25s, r50s, r75s, r100s = [gk(k) for k in [k5, k25, k50, k75, k100]]
        c1 = np.linalg.solve([[r5[3], k5**2*r5[3]], [r25s[3], k25**2*r25s[3]]], [t5s-r5[0], t25s-r25s[0]])
        q12 = lambda r, k: 0.5*((c1[0]+c1[1]*k**2)**2)*r[4]
        M3s = [[r[3], k**2*r[3], k**4*r[3]] for r, k in [(r5,k5),(r25s,k25),(r50s,k50)]]
        rhs3s = [t-(r[0]+(c1[0]+c1[1]*k**2)*r[3]+r[1]+r[2]+q12(r,k)) for t,r,k in [(t5s,r5,k5),(t25s,r25s,k25),(t50s,r50s,k50)]]
        M4s = [[r[3], k**2*r[3], k**4*r[3], k**6*r[3]] for r, k in [(r5,k5),(r25s,k25),(r50s,k50),(r75s,k75)]]
        rhs4s = rhs3s + [t75s-(r75s[0]+(c1[0]+c1[1]*k75**2)*r75s[3]+r75s[1]+r75s[2]+q12(r75s,k75))]
        c3_3 = np.linalg.solve(M3s, rhs3s); c3_4 = np.linalg.solve(M4s, rhs4s)
        base100 = r100s[0]+(c1[0]+c1[1]*k100**2)*r100s[3]+r100s[1]+r100s[2]+q12(r100s,k100)
        data['1S0'][Rc] = np.degrees(base100+(c3_4[0]+c3_4[1]*k100**2+c3_4[2]*k100**4+c3_4[3]*k100**6)*r100s[3])
        if Rc in (0.30, 0.05):
            v1s0_3ct[Rc] = np.degrees(base100+(c3_3[0]+c3_3[1]*k100**2+c3_3[2]*k100**4)*r100s[3])
        if Rc == 0.01:
            rhs2s = [t-(r[0]+(c1[0]+c1[1]*k**2)*r[3]+r[1]+q12(r,k)) for t,r,k in [(t5s,r5,k5),(t25s,r25s,k25),(t50s,r50s,k50)]]
            c2_3 = np.linalg.solve(M3s, rhs2s)
            lo100['1S0'] = np.degrees(r100s[0])
            q2_100['1S0'] = np.degrees(r100s[0]+(c1[0]+c1[1]*k100**2)*r100s[3]+r100s[1]+q12(r100s,k100)+(c2_3[0]+c2_3[1]*k100**2+c2_3[2]*k100**4)*r100s[3])

    Q4_100 = (Tlab_to_k_MeV(100.0)/600.0)**4
    print(f"  [4D] Dense 16-radii Q^3(100 MeV) cutoff audit ((k/600)^4 = {Q4_100:.5f}):")
    print(f"       {'Chan':>5s} {'Q3(.01)':>8s} {'Emp':>7s} {'EFT_emp':>8s} {'EFT_Q3':>8s} | {'var<=.30':>9s} {'var<=.13':>9s} {'var<=.06':>9s}")
    for ch in ['3S1','3D1','eps1','3P2','3F2','eps2','3P0','1S0']:
        emp = EMP[ch][100]; q3v = data[ch][0.01]
        ee, eq = Q4_100*abs(emp), Q4_100*abs(q3v)
        v30 = np.ptp([data[ch][r] for r in rcs_dense])
        v13 = np.ptp([data[ch][r] for r in rcs_dense if r <= 0.13+1e-9])
        v06 = np.ptp([data[ch][r] for r in rcs_dense if r <= 0.06+1e-9])
        # For 1S0 add linear Rc->0 extrapolation (0.025 deg from 0.01->0) when checking Rc in (0, 0.06]:
        v06_ext = v06 + (abs(data['1S0'][0.01] - data['1S0'][0.02]) if ch == '1S0' else 0.0)
        print(f"       {ch:>5s} {q3v:8.3f} {emp:7.2f} {ee:8.4f} {eq:8.4f} | {v30:9.4f} {v13:9.4f} {v06:9.4f}" +
              (f" (ext->0: {v06_ext:.4f})" if ch == '1S0' else ""))
        assert v06_ext < min(ee, eq), f"Failed narrowed domain Rc<=0.06 in {ch}: {v06_ext} >= {min(ee, eq)}"
    # Explicitly assert the 5 failures on the old domain Rc<=0.30 fm:
    for ch_fail in ['3D1', 'eps1', '3F2', 'eps2', '1S0']:
        assert np.ptp([data[ch_fail][r] for r in rcs_dense]) > Q4_100 * abs(EMP[ch_fail][100])
    # Also assert & print Rc<=0.06 passes at E_lab = 50 and 150 MeV for all triplet channels:
    for E_chk, dd in [(50.0, data50), (150.0, data150)]:
        Q4_e = (max(Tlab_to_k_MeV(E_chk), MPI_MEV)/600.0)**4
        summary_e = []
        for ch in ['3S1','3D1','eps1','3P2','3F2','eps2','3P0']:
            v06_e = np.ptp([val for rc, val in dd[ch].items() if rc <= 0.06+1e-9])
            eft_e = Q4_e * abs(EMP[ch][int(E_chk)])
            assert v06_e < eft_e, f"Failed {ch} @ {E_chk} MeV"
            if ch in ('eps1', '3F2', 'eps2'):
                summary_e.append(f"{ch}:{v06_e:.4f}<{eft_e:.4f}")
        print(f"       E_lab={int(E_chk):3d} MeV Rc<=0.06 pass (tightest channels): " + ", ".join(summary_e))
    print(f"       Eigenphase-sum Q^3(100) fits: 3S1-3D1={np.round(sum100_3s1,2)}, 3P2-3F2={np.round(sum100_3p2,2)}")
    print(f"       A-R Q^3 integral peak r_peak = (4/81)*a3R: 3S1-3D1={4*A3R_3S1_FM/81:.3f} fm, 3P2-3F2={4*A3R_3P2_FM/81:.4f} fm")
    print(f"  [4E] 1S0(100) Q^3: 3-CT diverges ({v1s0_3ct[0.30]:.2f}->{v1s0_3ct[0.05]:.2f}); 4-CT converges ({data['1S0'][0.30]:.2f}->{data['1S0'][0.01]:.2f}, Emp 25.67)")
    assert abs(v1s0_3ct[0.30] - v1s0_3ct[0.05]) > 8.0

    # 4F: Pure-power WKB residual cutoff-error exponents (-a3/r^3 with r^-5 and r^-6)
    a3 = A3_3P0_FM; k1p, k2p, k3p = 0.5, 0.8, 1.2
    def solve_pure(k, Rc, beta, Rmax=8.0):
        kw = np.sqrt(a3/Rc**3); y = np.array([np.cos(beta), np.sin(beta)*kw])
        r_pts = build_r_blocks(Rc, Rmax, a3)
        def rhs(r, z): return np.array([z[1], (-a3/r**3 - k**2)*z[0]])
        I5 = I6 = 0.0
        for i in range(len(r_pts)-1):
            ra, rb = r_pts[i], r_pts[i+1]; rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
            sol = solve_ivp(rhs, (ra, rb), y, method='DOP853', t_eval=np.append(rg, rb), rtol=1e-13, atol=1e-15)
            ug = sol.y[0, :-1]; I5 += np.sum(wg*ug**2/rg**5); I6 += np.sum(wg*ug**2/rg**6); y = sol.y[:, -1]
        x = k*Rmax; F, G, Fp, Gp = np.sin(x), np.cos(x), k*np.cos(x), -k*np.sin(x)
        A = (Gp*y[0]-G*y[1])/(-k); B = (-Fp*y[0]+F*y[1])/(-k); denom = k*(A**2+B**2)
        return np.arctan2(B, A), -I5/denom, -I6/denom, -kw/denom
    def fit_pure(Rc, Rmax=8.0):
        kw = np.sqrt(a3/Rc**3); Z = np.array([[1.0, 0.0], [0.0, kw]])
        r_pts = build_r_blocks(Rc, Rmax, a3)
        def rhs(r, z): M = z.reshape((2,2)); return np.vstack([M[1,:], (-a3/r**3 - k1p**2)*M[0,:]]).ravel()
        for i in range(len(r_pts)-1):
            Z = solve_ivp(rhs, (r_pts[i], r_pts[i+1]), Z.ravel(), method='DOP853', rtol=1e-13, atol=1e-15).y[:,-1].reshape((2,2))
        x = k1p*Rmax; F, G, Fp, Gp = np.sin(x), np.cos(x), k1p*np.cos(x), -k1p*np.sin(x)
        A = (Gp*Z[0,:]-G*Z[1,:])/(-k1p); B = (-Fp*Z[0,:]+F*Z[1,:])/(-k1p)
        return np.arctan2(-(B[0]*np.cos(0.5)-A[0]*np.sin(0.5)), B[1]*np.cos(0.5)-A[1]*np.sin(0.5))
    def ev_pure(Rc):
        b = fit_pure(Rc); r1, r2, r3 = [solve_pure(k, Rc, b) for k in [k1p, k2p, k3p]]
        M2 = np.array([[r1[3], k1p**2*r1[3]], [r2[3], k2p**2*r2[3]]])
        c5 = np.linalg.solve(M2, [-r1[1], -r2[1]]); c6 = np.linalg.solve(M2, [-r1[2], -r2[2]])
        return r3[0], r3[1]+(c5[0]+c5[1]*k3p**2)*r3[3], r3[2]+(c6[0]+c6[1]*k3p**2)*r3[3]
    ref_p = ev_pure(0.005)
    rc_m, m_lo, m_5, s_5, m_6, s_6 = [], [], [], [], [], []
    for phi0 in [24.0, 36.0, 48.0]:
        phis = np.linspace(phi0, phi0+2*np.pi, 12, endpoint=False); rcs = 16*a3/phis**2
        vs = np.array([ev_pure(rc) for rc in rcs]) - np.array(ref_p)
        rc_m.append(np.exp(np.mean(np.log(rcs))))
        m_lo.append(abs(np.mean(vs[:,0]))); m_5.append(abs(np.mean(vs[:,1]))); s_5.append(np.std(vs[:,1]))
        m_6.append(abs(np.mean(vs[:,2]))); s_6.append(np.std(vs[:,2]))
    a_lo = np.polyfit(np.log(rc_m), np.log(m_lo), 1)[0]
    a_5dc = np.polyfit(np.log(rc_m), np.log(m_5), 1)[0]; a_5o = np.polyfit(np.log(rc_m), np.log(s_5), 1)[0]
    a_6dc = np.polyfit(np.log(rc_m), np.log(m_6), 1)[0]; a_6o = np.polyfit(np.log(rc_m), np.log(s_6), 1)[0]
    print(f"  [4F] WKB exponents (-a3/r^3): LO_DC={a_lo:.3f} (2.50), r^-5_DC={a_5dc:.3f} (2.50), r^-5_osc={a_5o:.3f} (3.00), r^-6_DC={a_6dc:.3f} (2.50), r^-6_osc={a_6o:.3f} (2.50)")
    assert 2.35 < a_lo < 2.65 and 2.35 < a_5dc < 2.65 and 2.85 < a_5o < 3.20 and 2.25 < a_6o < 2.65

    # 4G: Parameter-free perturbative 3D2 at 50 MeV
    r_3d2 = np.concatenate([np.geomspace(1e-3, 1.0, 25), np.linspace(1.0, 22.0, 35)[1:]])
    b1_50 = b2_50 = b3_50 = 0.0
    for i in range(len(r_3d2)-1):
        ra, rb = r_3d2[i], r_3d2[i+1]; rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
        F2 = (k50*rg)*spherical_jn(2, k50*rg); U0d, U2d, U3d = U_uncoupled(rg, '3D2')
        b1_50 -= np.sum(wg*F2**2*U0d)/k50; b2_50 -= np.sum(wg*F2**2*U2d)/k50; b3_50 -= np.sum(wg*F2**2*U3d)/k50
    def solve_3d2_eps(ep):
        sol = solve_ivp(lambda r, z: np.array([z[1], (6/r**2 + ep*U_uncoupled(r,'3D2')[0] - k50**2)*z[0]]),
                        (1e-3, 22.0), np.array([1e-9, 3e-6]), method='DOP853', rtol=1e-12, atol=1e-14)
        ye = sol.y[:,-1]; x = k50*22.0; F, G = x*spherical_jn(2,x), -x*spherical_yn(2,x)
        Fp = k50*(spherical_jn(2,x)+x*spherical_jn(2,x,derivative=True)); Gp = -k50*(spherical_yn(2,x)+x*spherical_yn(2,x,derivative=True))
        return (-Fp*ye[0]+F*ye[1])/(Gp*ye[0]-G*ye[1])
    k2_3d2 = (solve_3d2_eps(1e-3) + solve_3d2_eps(-1e-3))/(2e-6)
    d3d2_q2 = np.degrees(b1_50 + b2_50 + k2_3d2); d3d2_q3 = np.degrees(b1_50 + b2_50 + k2_3d2 + b3_50)
    print(f"  [4G] 3D2(50) parameter-free: OPE={np.degrees(b1_50):.2f}, Q2={d3d2_q2:.2f}, Q3={d3d2_q3:.2f} (Emp 8.97)")
    assert abs(d3d2_q2 - EMP['3D2'][50]) < 0.5 and abs(d3d2_q3 - EMP['3D2'][50]) < 0.7
    print("  --> CHECK 4 PASSED!")

if __name__ == "__main__":
    run_check_1()
    run_check_2()
    run_check_3()
    run_check_4()
    print("\n" + "="*78)
    print(f"ALL PC-005349 (REVISION 1) VERIFICATION CHECKS PASSED! Runtime: {time.time() - T_START:.1f}s")
    print("="*78)
