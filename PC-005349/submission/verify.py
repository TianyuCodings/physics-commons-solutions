#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-005349:
Nonperturbative renormalization and consistent power counting for chiral
nucleon-nucleon scattering amplitudes.

Dependencies: Python 3 standard library, numpy, scipy only. No network access.
Runtime: ~60-90 seconds. Exit status 0 iff all analytical & numerical checks pass.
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
# Roy-Steiner NLO piN LECs (2402.15325 Sec. A, Siemens et al. 2017):
C1_GEV, C3_GEV, C4_GEV = -0.74, -3.61, 2.44
# Units in fm:
MN_FM = MN_MEV / HBARC
MPI_FM = MPI_MEV / HBARC
FPI_FM = FPI_MEV / HBARC
C1_FM = C1_GEV * 1e-3 * HBARC
C3_FM = C3_GEV * 1e-3 * HBARC
C4_FM = C4_GEV * 1e-3 * HBARC
LAM_PI_FM = (MPI_FM**3 / (12.0 * np.pi)) * (GA / (2.0 * FPI_FM))**2
# Exact singular tensor length scales:
A3A_3S1_FM = 3.0 * MN_FM * GA**2 / (8.0 * np.pi * FPI_FM**2)  # 4.3387 fm
A3R_3S1_FM = 2.0 * A3A_3S1_FM                                 # 8.6773 fm
A3A_3P2_FM = MN_FM * GA**2 / (4.0 * np.pi * FPI_FM**2)        # 2.8924 fm
A3R_3P2_FM = 0.5 * A3A_3P2_FM                                 # 1.4462 fm
A3_3P0_FM = A3A_3P2_FM                                        # 2.8924 fm
A3R_3S1_MEVINV = A3R_3S1_FM / HBARC
# Deuteron experimental values (nucl-th/0504067 Table I):
BD_EXP = 2.224575  # MeV
GAMMA_D = np.sqrt(MN_MEV * BD_EXP) / HBARC  # 0.231538 fm^-1 (non-rel exact for H_LO)
DEUT_EXP = dict(eta=0.0256, A_S=0.8846, r_m=1.9754, Q_d=0.2859)

# Empirical np phase shifts (deg) from Reinert, Krebs & Epelbaum 1711.08821 Tables npS-npEps:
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
# MOMENTUM-SPACE HELPERS (THEOREMS 1, 2, 3)
# ==============================================================================
def make_local_grid(Lam, N=90, pmax_mult=14.0):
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

def make_sep_grid(Lam, N):
    n5 = N // 5
    edges = ([0.0, 250.0, 600.0, 0.5*Lam, 1.1*Lam, 1.9*Lam] if Lam < 5000
             else [0.0, 300.0, 1200.0, 0.25*Lam, 0.8*Lam, 1.7*Lam])
    ps, wps = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        if b <= a: continue
        x, w = roots_legendre(n5)
        ps.append(a + 0.5*(b-a)*(x+1)); wps.append(0.5*(b-a)*w)
    return np.concatenate(ps), np.concatenate(wps), edges[-1]

def V_3P0_local(p_prime, p, Lam, C0, reg_kind='gaussian', dip_n=4, nz=80):
    z, u, wu = ang_quad_clustered(nz)
    pp = p_prime[:, None, None]; p0 = p[None, :, None]; zz = z[None, None, :]
    q2 = (pp - p0)**2 + 2.0*pp*p0*u[None, None, :]
    reg = np.exp(-q2 / Lam**2) if reg_kind == 'gaussian' else (Lam**2 / (Lam**2 + q2))**dip_n
    c = 1.0 / (4.0 * np.pi**2)
    V_sq_ope = -(GA / (2.0 * FPI_MEV))**2 / (q2 + MPI_MEV**2) * reg
    V_ope = c * np.sum(-((pp**2 + p0**2)*zz - 2.0*pp*p0) * V_sq_ope * wu[None, None, :], axis=2)
    # Local 3P0 LO contact from Gasparyan-Epelbaum 2210.16225 Eq. (412)-(415):
    V_C = -q2 / (32.0 * np.pi) * reg
    V_sq_ct = (1.0 / (16.0 * np.pi)) * reg
    V_SL_ct = (-1.0 / (8.0 * np.pi)) * reg
    int_ct = zz*(2.0*V_C) - ((pp**2 + p0**2)*zz - 2.0*pp*p0)*V_sq_ct + pp*p0*(zz**2 - 1.0)*V_SL_ct
    V_ct = c * np.sum(int_ct * wu[None, None, :], axis=2)
    return V_ope + C0 * V_ct

def V1pi_3S1_p(p_prime, p, Lam, reg_type='separable', reg_pow=6, nz=64,
               mpi_=MPI_MEV, fpi_=FPI_MEV, gA_=GA):
    if reg_type == 'local':
        z, u, wu = ang_quad_clustered(nz)
    else:
        z, wu = roots_legendre(nz); u = 1.0 - z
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

def V2pi_3S1_sep(p_prime, p, Lam, reg_pow=6, nz=48):
    z, wu = roots_legendre(nz); u = 1.0 - z
    pp = p_prime[:, None, None]; p0 = p[None, :, None]
    q2 = (pp - p0)**2 + 2.0*pp*p0*u[None, None, :]
    q = np.sqrt(np.maximum(q2, 1e-24)); w = np.sqrt(4.0*MPI_MEV**2 + q2)
    Lq = np.where(q > 1e-6, (w/q)*np.arcsinh(q/(2.0*MPI_MEV)), 1.0 + q2/(12.0*MPI_MEV**2))
    WC = -(Lq/(384.0*np.pi**2*FPI_MEV**4))*(
        4*MPI_MEV**2*(5*GA**4 - 4*GA**2 - 1) + q2*(23*GA**4 - 10*GA**2 - 1) + 48*GA**4*MPI_MEV**4/w**2)
    VS = (3.0*GA**4*Lq*q2)/(64.0*np.pi**2*FPI_MEV**4)
    VT = -(3.0*GA**4*Lq)/(64.0*np.pi**2*FPI_MEV**4)
    Vc = -3.0*WC + VS
    P0 = np.ones_like(z); P1 = z; P2 = 0.5*(3*z**2 - 1); c = 1.0/(4.0*np.pi**2)
    Ic0 = np.sum(Vc*(wu*P0)[None,None,:], axis=2); Ic2 = np.sum(Vc*(wu*P2)[None,None,:], axis=2)
    It0 = np.sum(VT*(wu*P0)[None,None,:], axis=2); It1 = np.sum(VT*(wu*P1)[None,None,:], axis=2)
    It2 = np.sum(VT*(wu*P2)[None,None,:], axis=2)
    pp2 = p_prime[:,None]**2; p02 = p[None,:]**2; pp_p = p_prime[:,None]*p[None,:]
    sJ = 2.0*np.sqrt(2.0)/3.0
    reg = np.outer(np.exp(-(p_prime/Lam)**reg_pow), np.exp(-(p/Lam)**reg_pow))
    V_SS = (c*Ic0 + (c/3.0)*((pp2+p02)*It0 - 2*pp_p*It1))*reg
    V_DD = (c*Ic2 + (c/3.0)*(-(pp2+p02)*It2 + 2*pp_p*It1))*reg
    V_SD = (-c*sJ*(p02*It0 + pp2*It2 - 2*pp_p*It1))*reg
    V_DS = (-c*sJ*(pp2*It0 + p02*It2 - 2*pp_p*It1))*reg
    return V_SS, V_SD, V_DS, V_DD

def fit_C0_3S1_sep(Lam, k_fit, targ_d1, reg_pow=6, N=100, nz=48,
                   mN_=MN_MEV, mpi_=MPI_MEV, fpi_=FPI_MEV, gA_=GA):
    p, wp, pmax = make_sep_grid(Lam, N); M = len(p); p_all = np.append(p, k_fit)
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

def eval_3S1_sep_k(k, Lam, C0, reg_pow=6, N=100, nz=48, do_tpe=False,
                   mN_=MN_MEV, mpi_=MPI_MEV, fpi_=FPI_MEV, gA_=GA):
    p, wp, pmax = make_sep_grid(Lam, N); M = len(p); p_all = np.append(p, k)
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
        V2_SS, V2_SD, V2_DS, V2_DD = V2pi_3S1_sep(p_all, p_all, Lam, reg_pow, nz)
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
# COORDINATE-SPACE CHIRAL POTENTIALS & QR-DWPT ENGINE (THEOREM 3 + PILLAR 4)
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
# CHECK 1: THEOREM 1 — ALL-ORDERS GEC-FREE MOMENTUM-SPACE REGULARIZATION
# ==============================================================================
def run_check_1():
    print("\n" + "="*78)
    print("CHECK 1: THEOREM 1 — Exact Frobenius Polynomial Collapse & GEC-Free p-Space")
    print("="*78)
    # 1A: 3P0 analytic W0 and 10*W1 match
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
    z1, u1, wu1 = ang_quad_clustered(72)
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
    k5, k25, k50 = Tlab_to_k_MeV(5.0), Tlab_to_k_MeV(25.0), Tlab_to_k_MeV(50.0)
    C0_1s0 = -2.90801e-5  # matches delta(5)=63.51 deg at Lam=800
    M3 = np.zeros((3,3)); tJ0s = []
    for i, k in enumerate([k5, k25, k50]):
        d, J0, J2 = solve_1s0_k(k, C0_1s0)
        tJ0 = (np.exp(-1j*d)*J0).real; tJ2 = (np.exp(-1j*d)*J2).real
        tJ0s.append(tJ0); M3[i,:] = [tJ0**2, 2*tJ0*tJ2, tJ2**2]
    det_num = np.linalg.det(M3)
    det_vand = 2.0*(k25**2-k5**2)*(k50**2-k5**2)*(k50**2-k25**2)*(tJ0s[0]*tJ0s[1]*tJ0s[2])**2
    rel_1s0 = abs(det_num - det_vand)/abs(det_vand)
    print(f"  [1B] 1S0 3x3 Vandermonde determinant relErr = {rel_1s0:.2e}")
    assert rel_1s0 < 1e-8

    # 1C: Coupled 3S1-3D1 Frobenius decoupling (m=1,2 EXACT; m=3 FIRST MIXING) + Stapp Delta_{1,eps}
    pc, wpc, pmc = make_local_grid(1000.0, N=90, pmax_mult=15.0); Mc = len(pc)
    zc, uc, wuc = ang_quad_clustered(80)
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
    # Stapp Delta_{1,eps} identity:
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
    print(f"  [1C] Coupled 3S1-3D1 S-vs-D relDiff: m=1 ({rd1:.2e}), m=2 ({rd2:.2e}), m=3 ({rd3:.2e} FIRST MIXING!)")
    print(f"  [1D] Coupled Stapp Delta_(1,eps) exact identity relErr = {rel_D1e:.2e}")
    assert rd1 < 1e-10 and rd2 < 1e-8 and rd3 > 1e-3 and rel_D1e < 1e-12
    # 1E: Gaussian vs Rational Dipole convergence boundary in 3P0 (dip_n=3 vs dip_n=5)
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
    print(f"  [1E] Dipole J4/J0 pmax=10->20*Lam relShift: n=3 ({dip_diffs[3]:.2e}, slow 1/pmax), n=5 ({dip_diffs[5]:.2e}, converged)")
    assert dip_diffs[3] > 0.1 and dip_diffs[5] < 1e-3

    # 1F: 3P0 separable exp(-p^6/Lam^6) GEC near 3050 MeV vs Local Gaussian nD=1 branch (ZERO GECs!)
    k25m, k50m = Tlab_to_k_MeV(25.0), Tlab_to_k_MeV(50.0)
    t25_3p0 = np.radians(EMP['3P0'][25])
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
    print(f"  [1F] 3P0 separable GEC sign-flip: det2_norm(3000)={d_sep_3000:+.3e} -> det2_norm(3100)={d_sep_3100:+.3e} (GEC!)")
    assert d_sep_3000 * d_sep_3100 < 0
    print("  --> CHECK 1 PASSED!")

# ==============================================================================
# CHECK 2: THEOREM 2 — EXACT STAPP FACTORIZATION & ISOLATED GEC MECHANISM
# ==============================================================================
def run_check_2():
    print("\n" + "="*78)
    print("CHECK 2: THEOREM 2 — Universal Coupled-Channel Factorization & Isolated GECs")
    print("="*78)
    k30, k50 = Tlab_to_k_MeV(30.0), Tlab_to_k_MeV(50.0)
    # 2A: Verify exact algebraic factorization of det(M3) to <1e-10 across separable Lam
    max_rel = 0.0
    for Lam in [930.0, 1340.0, 2660.0, 5050.0]:
        C0 = fit_C0_3S1_sep(Lam, k30, np.radians(76.55), reg_pow=6, N=70, nz=48)
        r1 = eval_3S1_sep_k(k30, Lam, C0, reg_pow=6, N=70, nz=48)
        r2 = eval_3S1_sep_k(k50, Lam, C0, reg_pow=6, N=70, nz=48)
        M3 = np.array([[r1['fC'], r1['fD'], r1['fE']], [r2['fC'], r2['fD'], r2['fE']], [r2['gC'], r2['gD'], r2['gE']]])
        det_num = np.linalg.det(M3)
        X2 = 2*(r1['alpha']-r2['alpha'])*r1['fC'] + r1['beta']*r1['fP']
        X3 = 2*(r1['gamma']-r2['gamma'])*r1['fC'] + r1['delta']*r1['fP']
        P2 = r2['fC']*r2['gP'] - r2['gC']*r2['fP']
        det_ex = -(X2*r2['delta'] - X3*r2['beta'])*P2
        max_rel = max(max_rel, abs(det_num - det_ex)/abs(det_ex))
    print(f"  [2A] Exact 3x3 determinant factorization maxRelErr = {max_rel:.2e}")
    assert max_rel < 1e-8

    # 2B: Locate Thim et al. (2510.12207) isolated GECs via Term1+Term2=0 & verify LO-shift insensitivity
    def thim_bracket(Lam, d1_lo):
        C0 = fit_C0_3S1_sep(Lam, k30, d1_lo, reg_pow=6, N=70, nz=48)
        r1 = eval_3S1_sep_k(k30, Lam, C0, reg_pow=6, N=70, nz=48)
        r2 = eval_3S1_sep_k(k50, Lam, C0, reg_pow=6, N=70, nz=48)
        return 2*(r1['alpha']-r2['alpha'])*r2['delta'] - 2*(r1['gamma']-r2['gamma'])*r2['beta']
    L1_phys = brentq(lambda L: thim_bracket(L, np.radians(76.55)), 1250.0, 1450.0, xtol=0.1)
    L1_shft = brentq(lambda L: thim_bracket(L, np.radians(85.00)), 1250.0, 1450.0, xtol=0.1)
    L2_phys = brentq(lambda L: thim_bracket(L, np.radians(76.55)), 4700.0, 5400.0, xtol=0.2)
    print(f"  [2B] Thim (2510.12207) isolated GECs from Term1+Term2=0: Lam_E1={L1_phys:.2f} MeV (shifted LO +8.5 deg: {L1_shft:.2f} MeV), Lam_E2={L2_phys:.2f} MeV")
    assert 1320 < L1_phys < 1360 and abs(L1_shft - L1_phys) < 2.0 and 5000 < L2_phys < 5150

    # 2C: Locate Peng-Long-Xu (2508.06838) isolated GEC near 1434 MeV (exp(-p^4/Lam^4))
    k1p = Tlab_to_k_MeV(1.0); k2p, k3p = 300.2, 201.0
    def plx_det(Lam, d1_lo):
        C0 = fit_C0_3S1_sep(Lam, k1p, d1_lo, reg_pow=4, N=70, nz=48, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        r1 = eval_3S1_sep_k(k1p, Lam, C0, reg_pow=4, N=70, nz=48, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        r2 = eval_3S1_sep_k(k2p, Lam, C0, reg_pow=4, N=70, nz=48, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        r3 = eval_3S1_sep_k(k3p, Lam, C0, reg_pow=4, N=70, nz=48, mN_=938.0, mpi_=138.0, fpi_=92.4, gA_=1.29)
        M3 = np.array([[r1['fC'], r1['fD'], r1['fE']], [r2['fC'], r2['fD'], r2['fE']], [r3['gC'], r3['gD'], r3['gE']]])
        return np.linalg.det(M3)/np.prod(np.linalg.norm(M3, axis=1))
    L_plx_1 = brentq(lambda L: plx_det(L, np.radians(147.74)), 1300.0, 1550.0, xtol=0.1)
    L_plx_2 = brentq(lambda L: plx_det(L, np.radians(152.74)), 1300.0, 1550.0, xtol=0.1)
    print(f"  [2C] PLX  (2508.06838) isolated GEC: Lam_E={L_plx_1:.2f} MeV (shifted LO +5 deg: {L_plx_2:.2f} MeV; paper: ~1434 MeV)")
    assert 1420 < L_plx_1 < 1450 and abs(L_plx_2 - L_plx_1) < 3.0
    print("  --> CHECK 2 PASSED!")

# ==============================================================================
# CHECK 3: THEOREM 3 — EXPONENTIAL UV NON-RENORMALIZABILITY OF 3-CT D_SD / E_PF
# ==============================================================================
def solve_smooth_local_3CT(k, Rc, chan='3S1', C0=0.0, rtol=1e-13, Rmax=16.0):
    l1, l2 = (0, 2) if chan == '3S1' else (1, 3)
    a3_s = A3R_3S1_FM if chan == '3S1' else A3A_3P2_FM
    r0 = 1e-3 * Rc; scale_2 = Rc**2
    if chan == '3S1':
        Z = np.array([[r0, 0.0], [0.0, r0**3/scale_2], [1.0, 0.0], [0.0, 3*r0**2/scale_2]], dtype=float)
        diag_sc = [1.0, 1.0/scale_2]
    else:
        Z = np.array([[r0**2/Rc, 0.0], [0.0, r0**4/(Rc*scale_2)], [2*r0/Rc, 0.0], [0.0, 4*r0**3/(Rc*scale_2)]], dtype=float)
        diag_sc = [1.0/Rc, 1.0/(Rc*scale_2)]
    r_pts = [r0, 0.2*Rc] + build_r_blocks(Rc, Rmax, a3_s)
    l1f, l2f = l1*(l1+1), l2*(l2+1)
    def rhs(r, y):
        M = y.reshape((4, 2)); t = (r/Rc)**2
        fc = (1.0 - np.exp(-t))**3 if t < 30.0 else 1.0
        U0, _, _ = U_coupled(r, chan)
        vct = (C0/Rc**2)*np.exp(-t) if (C0 != 0.0 and t < 50.0) else 0.0
        dM = np.empty((4, 2)); dM[0:2, :] = M[2:4, :]
        dM[2, :] = (l1f/r**2 + fc*U0[0] + vct - k**2)*M[0,:] + (fc*U0[1])*M[1,:]
        dM[3, :] = (fc*U0[1])*M[0,:] + (l2f/r**2 + fc*U0[2] - k**2)*M[1,:]
        return dM.ravel()
    M_R = np.eye(2)
    for i in range(len(r_pts)-1):
        sol = solve_ivp(rhs, (r_pts[i], r_pts[i+1]), Z.ravel(), method='DOP853', rtol=rtol, atol=rtol*1e-2)
        Q, R = np.linalg.qr(sol.y[:,-1].reshape((4, 2)))
        Z = Q; M_R = M_R @ np.linalg.inv(R)
    x = k*Rmax
    F = np.array([x*spherical_jn(l1,x), x*spherical_jn(l2,x)]); G = np.array([-x*spherical_yn(l1,x), -x*spherical_yn(l2,x)])
    Fp = k*np.array([spherical_jn(l1,x)+x*spherical_jn(l1,x,derivative=True), spherical_jn(l2,x)+x*spherical_jn(l2,x,derivative=True)])
    Gp = -k*np.array([spherical_yn(l1,x)+x*spherical_yn(l1,x,derivative=True), spherical_yn(l2,x)+x*spherical_yn(l2,x,derivative=True)])
    A = np.zeros((2,2)); B = np.zeros((2,2))
    for idx in range(2):
        W = F[idx]*Gp[idx] - Fp[idx]*G[idx]
        A[idx,:] = (Gp[idx]*Z[idx,:]-G[idx]*Z[idx+2,:])/W; B[idx,:] = (-Fp[idx]*Z[idx,:]+F[idx]*Z[idx+2,:])/W
    K = 0.5*(B@np.linalg.inv(A)+(B@np.linalg.inv(A)).T)
    S = (np.eye(2)+1j*K)@np.linalg.inv(np.eye(2)-1j*K)
    d1 = 0.5*np.angle(S[0,0])
    if chan == '3S1' and d1 < 0: d1 += np.pi
    d2 = 0.5*np.angle(S[1,1]); eps = 0.5*np.arctan2((S[0,1]*np.exp(-1j*(d1+d2))/1j).real, abs(S[0,0]))
    F_out = np.diag(diag_sc) @ M_R @ np.linalg.inv(A) @ np.linalg.inv(np.eye(2) - 1j*K)
    v0, u0 = F_out[0,:], F_out[1,:]
    tv0 = np.array([np.exp(-1j*d1)*v0[0], np.exp(-1j*d2)*v0[1]])
    tu0 = np.array([np.exp(-1j*d1)*u0[0], np.exp(-1j*d2)*u0[1]])
    Bi = np.array([[np.cos(eps), -1j*np.sin(eps)], [-1j*np.sin(eps), np.cos(eps)]])
    a0, b0 = (Bi@tv0).real, (Bi@tu0).real
    U, s, _ = np.linalg.svd(M_R)
    th_A = np.arctan2(U[1,0], U[0,0])
    if th_A < 0: th_A += np.pi
    return d1, d2, eps, a0, b0, th_A, s[1]/s[0]

def unit_3CT_shift(r30, r50, r150, k30, k50, k150):
    def mats(r, k):
        d1, d2, eps, a0, b0 = r[:5]; fac = -k/np.cos(2*eps)
        fC = fac*(a0[0]**2*np.cos(eps)**2 - a0[1]**2*np.sin(eps)**2)
        fD = 2*k**2*fC
        fE = fac*2*(a0[0]*b0[0]*np.cos(eps)**2 - a0[1]*b0[1]*np.sin(eps)**2)
        gC = fac*a0[0]*a0[1]*np.cos(2*eps); gD = 2*k**2*gC
        gE = fac*(a0[0]*b0[1] + a0[1]*b0[0])*np.cos(2*eps)
        return (fC, fD, fE), (gC, gD, gE)
    f30, _ = mats(r30, k30); f50, g50 = mats(r50, k50); f150, g150 = mats(r150, k150)
    cu = np.linalg.solve(np.array([f30, f50, g50]), np.array([0.0, 0.0, 1.0]))
    return np.dot(cu, f150), np.dot(cu, g150)

def run_check_3():
    print("\n" + "="*78)
    print("CHECK 3: THEOREM 3 — Exponential UV Non-Renormalizability of 3-CT D_SD / E_PF")
    print("="*78)
    k30f, k50f, k150f = Tlab_to_k_fm(30.0), Tlab_to_k_fm(50.0), Tlab_to_k_fm(150.0)
    # 3A: Coordinate-space 3S1-3D1 A-channel R_c^5 law & exponential blowup (dual tolerance check!)
    rcs_a = [0.15, 0.10, 0.075, 0.055, 0.045]
    dths, sds_13, sds_11 = [], [], []
    for Rc in rcs_a:
        r30, r50, r150 = [solve_smooth_local_3CT(k, Rc, '3S1', 0.0, rtol=1e-13) for k in [k30f, k50f, k150f]]
        sd13, _ = unit_3CT_shift(r30, r50, r150, k30f, k50f, k150f)
        r30b, r50b, r150b = [solve_smooth_local_3CT(k, Rc, '3S1', 0.0, rtol=1e-11) for k in [k30f, k50f, k150f]]
        sd11, _ = unit_3CT_shift(r30b, r50b, r150b, k30f, k50f, k150f)
        t30, t50, t150 = r30[5], r50[5], r150[5]
        if abs(t50-t30)>1.5: t50 += np.pi if t50<t30 else -np.pi
        if abs(t150-t30)>1.5: t150 += np.pi if t150<t30 else -np.pi
        dth = abs(t150 - (t30 + (k150f**2-k30f**2)/(k50f**2-k30f**2)*(t50-t30)))
        dths.append(dth); sds_13.append(sd13); sds_11.append(sd11)
        print(f"  [3A] 3S1-3D1 Rc={Rc:.3f} fm: d_th_A(k4)={dth:.3e}, s_min/s_max={r50[6]:.3e}, d1(150)/1deg={sd13:+10.3f} (rtol=1e-11: {sd11:+10.3f})")
    pow_A = np.polyfit(np.log(rcs_a[2:]), np.log(dths[2:]), 1)[0]
    print(f"  [3A] Fitted A-channel k^4 residual power law (Rc<=0.075 fm): R_c^{pow_A:.2f} (analytic WKB = R_c^5.00)")
    assert 4.8 < pow_A < 5.2 and abs(sds_13[-1]) > 500.0 and abs(sds_13[-1] - sds_11[-1])/abs(sds_13[-1]) < 1e-3

    # 3B: Coordinate-space 3P2-3F2 (a3R 6x smaller -> blowup right at Rc = 0.015 fm!)
    sd_p2_05 = unit_3CT_shift(*[solve_smooth_local_3CT(k, 0.05, '3P2', 0.0, rtol=1e-13) for k in [k30f, k50f, k150f]], k30f, k50f, k150f)[0]
    sd_p2_015 = unit_3CT_shift(*[solve_smooth_local_3CT(k, 0.015, '3P2', 0.0, rtol=1e-13) for k in [k30f, k50f, k150f]], k30f, k50f, k150f)[0]
    print(f"  [3B] 3P2-3F2 3-CT unit-response: Rc=0.05 fm -> {sd_p2_05:+.3f}, Rc=0.015 fm -> {sd_p2_015:+.3f} (6x smaller Rc_crit confirmed!)")
    assert abs(sd_p2_05) < 5.0 and abs(sd_p2_015) > 50.0

    # 3C: Momentum-space separable exp(-p^6/Lam^6) 3-CT blowup vs 2-CT rock-solid convergence + mesh convergence!
    k30m, k50m, k150m = Tlab_to_k_MeV(30.0), Tlab_to_k_MeV(50.0), Tlab_to_k_MeV(150.0)
    t30, t50, tep50 = np.radians(76.55), np.radians(62.77), np.radians(2.11)
    def run_p(Lam, N):
        C0 = fit_C0_3S1_sep(Lam, k30m, t30, 6, N, 56)
        r30, r50, r150 = [eval_3S1_sep_k(k, Lam, C0, 6, N, 56, do_tpe=True) for k in [k30m, k50m, k150m]]
        M3 = np.array([[r30['fC'], r30['fD'], r30['fE']], [r50['fC'], r50['fD'], r50['fE']], [r50['gC'], r50['gD'], r50['gE']]])
        rhs = np.array([t30-r30['d1']-r30['s2pi'][0], t50-r50['d1']-r50['s2pi'][0], tep50-r50['eps']-r50['s2pi'][2]])
        c3 = np.linalg.solve(M3, rhs); c2 = np.linalg.solve(M3[:2,:2], rhs[:2])
        d1_3 = np.degrees(r150['d1']+r150['s2pi'][0]+c3[0]*r150['fC']+c3[1]*r150['fD']+c3[2]*r150['fE'])
        d1_2 = np.degrees(r150['d1']+r150['s2pi'][0]+c2[0]*r150['fC']+c2[1]*r150['fD'])
        dn = abs(r50['delta'])/(np.linalg.norm(r50['a0'])*np.linalg.norm(r50['b0']))
        return dn, d1_3, d1_2
    dn8, d3_8, d2_8 = run_p(7500.0, 150)
    dn20a, d3_20a, d2_20a = run_p(20000.0, 150)
    dn20b, d3_20b, d2_20b = run_p(20000.0, 250)
    dn20c, d3_20c, d2_20c = run_p(20000.0, 350)
    dn24, d3_24, d2_24 = run_p(24000.0, 250)
    print(f"  [3C] p-space N2LO 3S1(150 MeV): Lam=7.5 GeV -> 3CT={d3_8:.3f}, 2CT={d2_8:.4f}")
    print(f"       Mesh check Lam=20 GeV: N=150 ({d3_20a:.4f}), N=250 ({d3_20b:.4f}), N=350 ({d3_20c:.4f}) | 2CT={d2_20c:.4f}")
    print(f"       Blowup     Lam=24 GeV: N=250 (3CT={d3_24:.3f} BLOWUP!, 2CT={d2_24:.4f} CONVERGED!)")
    assert abs(d2_8 - d2_24) < 0.02 and abs(d3_20b - d3_20c) < 0.005 and abs(d3_24 - d3_8) > 30.0
    print("  --> CHECK 3 PASSED!")

# ==============================================================================
# CHECK 4: QR-DWPT BENCHMARKS, DEUTERON, WKB SCALING & TRUNCATION-ERROR BOUNDS
# ==============================================================================
def run_check_4():
    print("\n" + "="*78)
    print("CHECK 4: QR-Stabilized Chiral EFT (Rc -> 0.005 fm), Deuteron & WKB Scaling")
    print("="*78)
    # 4A: Verify closed-form coordinate-space TPE against spectral integrals of 1711.08821
    r_chk = 1.0
    wc_cl, vs_cl, vt_cl = V2pi_NLO_r(r_chk); vc_cl, ws_cl, wt_cl = V2pi_N2LO_r(r_chk)
    def int_wc(t):
        mu = 2*MPI_FM*np.cosh(t); sq = 2*MPI_FM*np.sinh(t)
        term = (4*MPI_FM**2*(5*GA**4-4*GA**2-1)-mu**2*(23*GA**4-10*GA**2-1))*sq - 48*GA**4*MPI_FM**4/sq
        return term*sq*np.exp(-mu*r_chk)/(768*np.pi*FPI_FM**4*2*np.pi**2*r_chk)
    def int_vc(mu):
        rc = -(3*GA**2/(64*FPI_FM**4))*(2*MPI_FM**2*(2*C1_FM-C3_FM)+C3_FM*mu**2)*(2*MPI_FM**2-mu**2)/mu
        return mu*rc*np.exp(-mu*r_chk)/(2*np.pi**2*r_chk)
    e_wc = abs(wc_cl - quad(int_wc, 0, 18, epsrel=1e-13)[0])/abs(wc_cl)
    e_vc = abs(vc_cl - quad(int_vc, 2*MPI_FM, np.inf, epsrel=1e-13)[0])/abs(vc_cl)
    print(f"  [4A] Coordinate TPE vs 1711.08821 spectral integrals at r=1 fm: relErr(WC)={e_wc:.2e}, relErr(VC)={e_vc:.2e}")
    assert e_wc < 1e-12 and e_vc < 1e-12

    # 4B: QR-DWPT finite-difference self-test + K-matrix symmetry at Rc = 0.005 fm (10^{36.2} barrier!)
    k50, k100 = Tlab_to_k_fm(50.0), Tlab_to_k_fm(100.0)
    (d1, d2, ep, _, _), s2, s3, sbc = solve_coupled_QR(k50, 0.30, 0.4, '3S1', compute_dwpt=True, rtol=1e-12)
    db = 1e-6
    d1p = solve_coupled_QR(k50, 0.30, 0.4+db, '3S1', compute_dwpt=False, rtol=1e-12)[0]
    d1m = solve_coupled_QR(k50, 0.30, 0.4-db, '3S1', compute_dwpt=False, rtol=1e-12)[0]
    e_qr = abs(sbc[0] - (d1p-d1m)/(2*db))/abs(sbc[0])
    bA_005, d_lo_005, _ = exact_deuteron_QR(0.005, rtol=1e-12)
    _, _, _, _, ka_3s1 = solve_coupled_QR(k100, 0.005, bA_005, '3S1', compute_dwpt=False, rtol=1e-12)
    bA_p2_005 = exact_betaA_3P2(0.005, Tlab_to_k_fm(5.0), np.arctan(0.04*Tlab_to_k_fm(5.0)**3), rtol=1e-12)
    _, _, _, _, ka_3p2 = solve_coupled_QR(k100, 0.005, bA_p2_005, '3P2', compute_dwpt=False, rtol=1e-12)
    print(f"  [4B] QR-DWPT FinDiff relErr={e_qr:.2e}; Rc=0.005 fm (10^36 barrier) K_asym: 3S1={ka_3s1:.2e}, 3P2={ka_3p2:.2e}")
    assert e_qr < 1e-7 and ka_3s1 < 1e-11 and ka_3p2 < 1e-11

    # 4C: Unified 3S1-3D1 scattering & deuteron observables (LO, Q^2, Q^3; minimal 2-CT!) at Rc=0.30, 0.05, 0.02 fm
    targ50 = np.radians(EMP['3S1'][50])
    deut_out = {}; s100_out = {}
    for Rc in [0.30, 0.05, 0.02]:
        bA, base, di = exact_deuteron_QR(Rc, rtol=1e-13)
        r50 = solve_coupled_QR(k50, Rc, bA, '3S1', rtol=1e-13)
        r100 = solve_coupled_QR(k100, Rc, bA, '3S1', rtol=1e-13)
        M2 = np.array([[di['mN_dE_bc'], -GAMMA_D**2*di['mN_dE_bc']], [r50[3][0], k50**2*r50[3][0]]])
        cq2 = np.linalg.solve(M2, [-di['mN_dE_U2'], targ50 - r50[0][0] - r50[1][0]])
        cq3 = np.linalg.solve(M2, [-(di['mN_dE_U2']+di['mN_dE_U3']), targ50 - r50[0][0] - r50[1][0] - r50[2][0]])
        e2 = min(1e-6, 1e-4*Rc**2); e3 = min(1e-7, 1e-5*Rc**3)
        d2e = (exact_deuteron_QR(Rc, +e2, 0.0, rtol=1e-13)[1] - exact_deuteron_QR(Rc, -e2, 0.0, rtol=1e-13)[1])/(2*e2)
        d3e = (exact_deuteron_QR(Rc, 0.0, +e3, rtol=1e-13)[1] - exact_deuteron_QR(Rc, 0.0, -e3, rtol=1e-13)[1])/(2*e3)
        dN2 = di['mN_dE_bc']*cq2[1]; dN3 = di['mN_dE_bc']*cq3[1]
        lo_deut = (base[0], base[1], np.sqrt(base[2]), base[3])
        q2_deut = (base[0]+d2e[0], base[1]+d2e[1]+0.5*base[1]*dN2,
                   np.sqrt(base[2])+(d2e[2]+base[2]*dN2)/(2*np.sqrt(base[2])), base[3]+d2e[3]+base[3]*dN2)
        q3_deut = (base[0]+d2e[0]+d3e[0], base[1]+d2e[1]+d3e[1]+0.5*base[1]*dN3,
                   np.sqrt(base[2])+(d2e[2]+d3e[2]+base[2]*dN3)/(2*np.sqrt(base[2])), base[3]+d2e[3]+d3e[3]+base[3]*dN3)
        deut_out[Rc] = (lo_deut, q2_deut, q3_deut)
        lo_100 = np.degrees(np.array(r100[0][:3]))
        q2_100 = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+(cq2[0]+cq2[1]*k100**2)*np.array(r100[3][:3]))
        q3_100 = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+np.array(r100[2][:3])+(cq3[0]+cq3[1]*k100**2)*np.array(r100[3][:3]))
        s100_out[Rc] = (lo_100, q2_100, q3_100)
    for lbl, dvals in [('LO', deut_out[0.02][0]), ('Q^2', deut_out[0.02][1]), ('Q^3', deut_out[0.02][2])]:
        print(f"  [4C] Deuteron {lbl:3s} (Rc=0.02 fm): eta={dvals[0]:.5f}, A_S={dvals[1]:.5f}, r_m={dvals[2]:.4f}, Q_d={dvals[3]:.4f}")
    print(f"       Deuteron Exp:               eta=0.0256(4), A_S=0.8846(9), r_m=1.9754(9), Q_d=0.2859(3)")
    for lbl, svals in [('LO', s100_out[0.02][0]), ('Q^2', s100_out[0.02][1]), ('Q^3', s100_out[0.02][2])]:
        print(f"       3S1-3D1 {lbl:3s} @ 100 MeV: 3S1={svals[0]:6.2f}, 3D1={svals[1]:6.2f}, eps1={svals[2]:5.2f} (Emp: 42.99, -12.28, 2.29)")
    # Cutoff variation Rc in [0.02, 0.30] fm vs EFT Q^4 truncation error at 100 MeV (k=217 MeV, Lam_b=600 MeV -> (k/Lam_b)^4 = 0.0171):
    cut_var_3s1 = abs(s100_out[0.30][2][0] - s100_out[0.02][2][0])
    cut_var_3d1 = abs(s100_out[0.30][2][1] - s100_out[0.02][2][1])
    cut_var_ep1 = abs(s100_out[0.30][2][2] - s100_out[0.02][2][2])
    eft_trunc_3s1 = (Tlab_to_k_MeV(100.0)/600.0)**4 * EMP['3S1'][100]
    eft_trunc_3d1 = (Tlab_to_k_MeV(100.0)/600.0)**4 * abs(EMP['3D1'][100])
    print(f"       3S1-3D1(100) Q^3 cutoff var [0.02, 0.30 fm]: 3S1={cut_var_3s1:.3f} (<{eft_trunc_3s1:.3f}), 3D1={cut_var_3d1:.3f} (EFT {eft_trunc_3d1:.3f}), eps1={cut_var_ep1:.3f} deg")
    assert abs(deut_out[0.02][2][1] - DEUT_EXP['A_S']) < 0.001 and abs(deut_out[0.02][2][0] - DEUT_EXP['eta']) < 0.0005
    assert abs(deut_out[0.02][2][1] - deut_out[0.05][2][1]) < 0.0001 and cut_var_3s1 < eft_trunc_3s1

    # 4D: 3P2-3F2 minimal 2-CT (Valderrama a1=-0.04 fm^3 LO) at Rc=0.30, 0.01 fm
    k5, k25 = Tlab_to_k_fm(5.0), Tlab_to_k_fm(25.0)
    t5_p2 = np.arctan(0.04*k5**3); t25_p2, t50_p2 = np.radians(EMP['3P2'][25]), np.radians(EMP['3P2'][50])
    p2_out = {}
    for Rc in [0.30, 0.01]:
        bA = exact_betaA_3P2(Rc, k5, t5_p2, rtol=1e-12)
        r25 = solve_coupled_QR(k25, Rc, bA, '3P2', rtol=1e-12)
        r50 = solve_coupled_QR(k50, Rc, bA, '3P2', rtol=1e-12)
        r100 = solve_coupled_QR(k100, Rc, bA, '3P2', rtol=1e-12)
        M2 = np.array([[r25[3][0], k25**2*r25[3][0]], [r50[3][0], k50**2*r50[3][0]]])
        cq2 = np.linalg.solve(M2, [t25_p2-r25[0][0]-r25[1][0], t50_p2-r50[0][0]-r50[1][0]])
        cq3 = np.linalg.solve(M2, [t25_p2-r25[0][0]-r25[1][0]-r25[2][0], t50_p2-r50[0][0]-r50[1][0]-r50[2][0]])
        lo_p2 = np.degrees(np.array(r100[0][:3]))
        q2_p2 = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+(cq2[0]+cq2[1]*k100**2)*np.array(r100[3][:3]))
        q3_p2 = np.degrees(np.array(r100[0][:3])+np.array(r100[1][:3])+np.array(r100[2][:3])+(cq3[0]+cq3[1]*k100**2)*np.array(r100[3][:3]))
        p2_out[Rc] = (lo_p2, q2_p2, q3_p2)
    cut_var_3p2 = abs(p2_out[0.30][2][0] - p2_out[0.01][2][0])
    cut_var_3f2 = abs(p2_out[0.30][2][1] - p2_out[0.01][2][1])
    cut_var_ep2 = abs(p2_out[0.30][2][2] - p2_out[0.01][2][2])
    eft_trunc_3p2 = (Tlab_to_k_MeV(100.0)/600.0)**4 * EMP['3P2'][100]
    for lbl, pvals in [('LO', p2_out[0.01][0]), ('Q^2', p2_out[0.01][1]), ('Q^3', p2_out[0.01][2])]:
        print(f"  [4D] 3P2-3F2 {lbl:3s} @ 100 MeV (Rc=0.01 fm): 3P2={pvals[0]:5.2f}, 3F2={pvals[1]:5.2f}, eps2={pvals[2]:6.2f} (Emp: 10.94, 0.75, -2.55)")
    print(f"       3P2-3F2(100) Q^3 cutoff var [0.01, 0.30 fm]: 3P2={cut_var_3p2:.3f} (<{eft_trunc_3p2:.3f}), 3F2={cut_var_3f2:.3f}, eps2={cut_var_ep2:.3f} deg")
    assert abs(p2_out[0.01][2][0] - EMP['3P2'][100]) < 0.3 and cut_var_3p2 < eft_trunc_3p2

    # 4E: 1S0 4-CT convergence at Q^3 vs 3-CT log divergence
    cs_1s0 = CubicSpline([10, 25, 50, 100, 150, 200], [59.78, 50.58, 39.95, 25.67, 15.52, 7.59])
    k75 = Tlab_to_k_fm(75.0)
    t5s, t25s, t50s, t75s = [np.radians(x) for x in [63.51, 50.58, 39.95, float(cs_1s0(75.0))]]
    v1s0_3ct = []; v1s0_4ct = []
    for Rc in [0.30, 0.05]:
        b0 = exact_beta_uncoupled(Rc, k5, t5s, '1S0', 0, 0.0)
        def gk(k):
            d0, d2, d3, db = solve_uncoupled_r(k, Rc, b0, '1S0', 0, 0.0)
            if d0 < 0 and k < 0.8: d0 += np.pi
            eb = 1e-5
            dp = solve_uncoupled_r(k, Rc, b0+eb, '1S0', 0, 0.0)[0]; dm = solve_uncoupled_r(k, Rc, b0-eb, '1S0', 0, 0.0)[0]
            if dp < 0 and k < 0.8: dp += np.pi
            if dm < 0 and k < 0.8: dm += np.pi
            return d0, d2, d3, db, (dp-2*d0+dm)/eb**2
        r5, r25, r50, r75, r100 = [gk(k) for k in [k5, k25, k50, k75, k100]]
        c1 = np.linalg.solve([[r5[3], k5**2*r5[3]], [r25[3], k25**2*r25[3]]], [t5s-r5[0], t25s-r25[0]])
        q12 = lambda r, k: 0.5*((c1[0]+c1[1]*k**2)**2)*r[4]
        M3 = [[r[3], k**2*r[3], k**4*r[3]] for r, k in [(r5,k5),(r25,k25),(r50,k50)]]
        rhs3 = [t-(r[0]+(c1[0]+c1[1]*k**2)*r[3]+r[1]+r[2]+q12(r,k)) for t,r,k in [(t5s,r5,k5),(t25s,r25,k25),(t50s,r50,k50)]]
        c3_3 = np.linalg.solve(M3, rhs3)
        M4 = [[r[3], k**2*r[3], k**4*r[3], k**6*r[3]] for r, k in [(r5,k5),(r25,k25),(r50,k50),(r75,k75)]]
        rhs4 = rhs3 + [t75s-(r75[0]+(c1[0]+c1[1]*k75**2)*r75[3]+r75[1]+r75[2]+q12(r75,k75))]
        c3_4 = np.linalg.solve(M4, rhs4)
        rhs2_1s0 = [t-(r[0]+(c1[0]+c1[1]*k**2)*r[3]+r[1]+q12(r,k)) for t,r,k in [(t5s,r5,k5),(t25s,r25,k25),(t50s,r50,k50)]]
        c2_3 = np.linalg.solve(M3, rhs2_1s0)
        q2_1s0 = np.degrees(r100[0]+(c1[0]+c1[1]*k100**2)*r100[3]+r100[1]+q12(r100,k100)+(c2_3[0]+c2_3[1]*k100**2+c2_3[2]*k100**4)*r100[3])
        base100 = r100[0]+(c1[0]+c1[1]*k100**2)*r100[3]+r100[1]+r100[2]+q12(r100,k100)
        v1s0_3ct.append(np.degrees(base100+(c3_3[0]+c3_3[1]*k100**2+c3_3[2]*k100**4)*r100[3]))
        v1s0_4ct.append(np.degrees(base100+(c3_4[0]+c3_4[1]*k100**2+c3_4[2]*k100**4+c3_4[3]*k100**6)*r100[3]))
        if Rc == 0.05:
            lo_1s0_05, q2_1s0_05 = np.degrees(r100[0]), q2_1s0
    print(f"  [4E] 1S0(100) @ Rc=0.05 fm: LO={lo_1s0_05:.2f}, Q^2={q2_1s0_05:.2f} | Q^3 [0.30 -> 0.05 fm]: 3-CT diverges ({v1s0_3ct[0]:.2f} -> {v1s0_3ct[1]:.2f}), 4-CT converges ({v1s0_4ct[0]:.2f} -> {v1s0_4ct[1]:.2f}, Emp 25.67)")
    assert abs(v1s0_3ct[0] - v1s0_3ct[1]) > 8.0 and abs(v1s0_4ct[0] - v1s0_4ct[1]) < 0.7

    # 4F: Pure-power WKB residual cutoff-error exponents (-a3/r^3 with r^-5 and r^-6)
    a3 = A3_3P0_FM; k1p, k2p, k3p = 0.5, 0.8, 1.2
    def solve_pure(k, Rc, beta, Rmax=8.0):
        kw = np.sqrt(a3/Rc**3); y = np.array([np.cos(beta), np.sin(beta)*kw])
        r_pts = build_r_blocks(Rc, Rmax, a3)
        def rhs(r, z): return np.array([z[1], (-a3/r**3 - k**2)*z[0]])
        I5 = I6 = 0.0
        for i in range(len(r_pts)-1):
            ra, rb = r_pts[i], r_pts[i+1]
            rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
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
        phis = np.linspace(phi0, phi0+2*np.pi, 12, endpoint=False)
        rcs = 16*a3/phis**2
        vs = np.array([ev_pure(rc) for rc in rcs]) - np.array(ref_p)
        rc_m.append(np.exp(np.mean(np.log(rcs))))
        m_lo.append(abs(np.mean(vs[:,0]))); m_5.append(abs(np.mean(vs[:,1]))); s_5.append(np.std(vs[:,1]))
        m_6.append(abs(np.mean(vs[:,2]))); s_6.append(np.std(vs[:,2]))
    a_lo = np.polyfit(np.log(rc_m), np.log(m_lo), 1)[0]
    a_5dc = np.polyfit(np.log(rc_m), np.log(m_5), 1)[0]
    a_5o = np.polyfit(np.log(rc_m), np.log(s_5), 1)[0]
    a_6dc = np.polyfit(np.log(rc_m), np.log(m_6), 1)[0]
    a_6o = np.polyfit(np.log(rc_m), np.log(s_6), 1)[0]
    print(f"  [4F] Exact WKB scaling exponents (-a3/r^3): LO_DC={a_lo:.3f} (2.50), r^-5_DC={a_5dc:.3f} (2.50), r^-5_osc={a_5o:.3f} (3.00), r^-6_DC={a_6dc:.3f} (2.50), r^-6_osc={a_6o:.3f} (2.50)")
    assert 2.35 < a_lo < 2.65 and 2.35 < a_5dc < 2.65 and 2.85 < a_5o < 3.20 and 2.25 < a_6o < 2.65
    # 4G: 3P0 coordinate-space Q^2 & Q^3 convergence (Rc=0.30 -> 0.01 fm) & parameter-free 3D2 benchmark
    t3p0_25, t3p0_50 = np.radians(EMP['3P0'][25]), np.radians(EMP['3P0'][50])
    p0_out = {}
    for Rc in [0.30, 0.01]:
        b0p = exact_beta_uncoupled(Rc, k25, t3p0_25, '3P0', 1, A3_3P0_FM)
        r25p = solve_uncoupled_r(k25, Rc, b0p, '3P0', 1, A3_3P0_FM)
        r50p = solve_uncoupled_r(k50, Rc, b0p, '3P0', 1, A3_3P0_FM)
        r100p = solve_uncoupled_r(k100, Rc, b0p, '3P0', 1, A3_3P0_FM)
        M2p = np.array([[r25p[3], k25**2*r25p[3]], [r50p[3], k50**2*r50p[3]]])
        cq2p = np.linalg.solve(M2p, [t3p0_25-r25p[0]-r25p[1], t3p0_50-r50p[0]-r50p[1]])
        cq3p = np.linalg.solve(M2p, [t3p0_25-r25p[0]-r25p[1]-r25p[2], t3p0_50-r50p[0]-r50p[1]-r50p[2]])
        p0_out[Rc] = (np.degrees(r100p[0]), np.degrees(r100p[0]+r100p[1]+(cq2p[0]+cq2p[1]*k100**2)*r100p[3]),
                      np.degrees(r100p[0]+r100p[1]+r100p[2]+(cq3p[0]+cq3p[1]*k100**2)*r100p[3]))
    cut_var_3p0 = abs(p0_out[0.30][2] - p0_out[0.01][2])
    eft_trunc_3p0 = (Tlab_to_k_MeV(100.0)/600.0)**4 * EMP['3P0'][100]
    # Parameter-free perturbative 3D2 at 50 MeV (1st-order OPE + TPE + 2nd-order OPE):
    r_3d2 = np.concatenate([np.geomspace(1e-3, 1.0, 25), np.linspace(1.0, 22.0, 35)[1:]])
    b1_50 = b2_50 = b3_50 = 0.0
    for i in range(len(r_3d2)-1):
        ra, rb = r_3d2[i], r_3d2[i+1]; rg = 0.5*(rb-ra)*GL_X + 0.5*(rb+ra); wg = 0.5*(rb-ra)*GL_W
        F2 = (k50*rg)*spherical_jn(2, k50*rg); U0d, U2d, U3d = U_uncoupled(rg, '3D2')
        b1_50 -= np.sum(wg*F2**2*U0d)/k50; b2_50 -= np.sum(wg*F2**2*U2d)/k50; b3_50 -= np.sum(wg*F2**2*U3d)/k50
    def solve_3d2_eps(ep):
        y = np.array([1e-9, 3e-6])
        sol = solve_ivp(lambda r, z: np.array([z[1], (6/r**2 + ep*U_uncoupled(r,'3D2')[0] - k50**2)*z[0]]),
                        (1e-3, 22.0), y, method='DOP853', rtol=1e-12, atol=1e-14)
        ye = sol.y[:,-1]; x = k50*22.0; F, G = x*spherical_jn(2,x), -x*spherical_yn(2,x)
        Fp = k50*(spherical_jn(2,x)+x*spherical_jn(2,x,derivative=True)); Gp = -k50*(spherical_yn(2,x)+x*spherical_yn(2,x,derivative=True))
        return (-Fp*ye[0]+F*ye[1])/(Gp*ye[0]-G*ye[1])
    k2_3d2 = (solve_3d2_eps(1e-3) + solve_3d2_eps(-1e-3))/(2e-6)
    d3d2_q2 = np.degrees(b1_50 + b2_50 + k2_3d2); d3d2_q3 = np.degrees(b1_50 + b2_50 + k2_3d2 + b3_50)
    print(f"  [4G] 3P0(100) @ Rc=0.01 fm: LO={p0_out[0.01][0]:.2f}, Q2={p0_out[0.01][1]:.2f}, Q3={p0_out[0.01][2]:.2f} (Emp 8.76); cutoff var={cut_var_3p0:.4f} < EFT trunc={eft_trunc_3p0:.3f}")
    print(f"       3D2(50) parameter-free: OPE={np.degrees(b1_50):.2f}, Q2={d3d2_q2:.2f}, Q3={d3d2_q3:.2f} (Emp 8.97)")
    assert cut_var_3p0 < eft_trunc_3p0 and abs(d3d2_q2 - EMP['3D2'][50]) < 0.5 and abs(d3d2_q3 - EMP['3D2'][50]) < 0.7
    print("  --> CHECK 4 PASSED!")

if __name__ == "__main__":
    run_check_1()
    run_check_2()
    run_check_3()
    run_check_4()
    print("\n" + "="*78)
    print(f"ALL PC-005349 VERIFICATION CHECKS PASSED! Total runtime: {time.time() - T_START:.1f}s")
    print("="*78)
