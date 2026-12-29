#!/usr/bin/env python3
"""
Self-contained verification script for PC-005513 (PC-5513, revision of #11810):
  Part I   : Coupled 3D Milky Way-LMC (+ Matched-Control Test-Particle Dark-Halo
             Quadrupole Wake + Real-Orbit Sgr) outer-disk perturbation, polar-infall
             tidal compression, 8-seed independent (disk, halo) error budget, and
             full-disk + 60k-subset timestep convergence audit.
  Part II  : Chandrasekhar homoeoidal solver for oblate/prolate/triaxial dark halos,
             axisymmetric multipole solver for radially varying q(r), Galactic-plane
             test of Erkal+26 & Vasiliev+21 halos, Monari+26 B-spline marginalization,
             oblate halo preference across three baryonic models, and Dec 2026
             multi-probe fits evaluated under a single explicit p >= 0.05 threshold
             (with p >= 0.01 sensitivity check).
  Part III : Analytical & Monte-Carlo analysis of Wang+26 (2612.01379) Monoceros/TriAnd
             outer-disc ridge in Jiao+26's (2609.30364v3) pipeline, reporting BOTH
             GP-median and raw-GMM ridge fractions for h_2,eff and the 4-stage bias.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls.
Run from any working directory (e.g., /tmp):
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -W error verify.py
"""
import os
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize, brentq
from scipy.special import erf, eval_legendre, gammainc, gammaln, i0, i1, k0, k1, j1, jn_zeros
from scipy.stats import chi2 as chi2_dist

T_START = time.time()

# Physical constants in (kpc, km/s, Gyr, 1e10 Msun) units
G_10 = 43009.172706                     # G * 1e10 Msun [kpc (km/s)^2]
KMS_TO_KPC_GYR = 1.0227121650537077     # 1 km/s in kpc/Gyr
RHO_CR_PLANCK = 126.07                  # Msun/kpc^3 (H0 = 67.4 km/s/Mpc, Planck 2020)
MSUN10_KPC3_TO_GEV_CM3 = 379.64702      # 1e10 Msun/kpc^3 -> GeV/cm^3

# =============================================================================
# PART I: COUPLED 3D MILKY WAY - LMC (+ TEST-PARTICLE HALO WAKE + REAL-ORBIT SGR)
# =============================================================================
MW_P = {
    "Mb": 1.55, "rb": 0.70,              # 1.55e10 Msun Hernquist bulge
    "Md": 5.35, "ad": 2.65, "bd": 0.28,  # 5.35e10 Msun Miyamoto-Nagai disk
    "M200_dm": 78.0, "c200": 14.8,       # 7.8e11 Msun NFW halo (M200_tot = 8.49e11 Msun)
}

def _setup_nfw(M200_10, c200, rho_cr=RHO_CR_PLANCK):
    rho_200 = 200.0 * rho_cr * 1e-10
    r200 = (M200_10 / (4.0 * np.pi / 3.0 * rho_200))**(1.0 / 3.0)
    rs = r200 / c200
    fc = np.log(1.0 + c200) - c200 / (1.0 + c200)
    Ms = M200_10 / fc
    rho_s = Ms / (4.0 * np.pi * rs**3)
    return r200, rs, Ms, rho_s

R200_MW, RS_MW, MS_MW, RHOS_MW = _setup_nfw(MW_P["M200_dm"], MW_P["c200"])

def mw_accel(x, y, z):
    r2 = x*x + y*y + z*z + 1e-12
    r = np.sqrt(r2)
    fb = -G_10 * MW_P["Mb"] / (r * (r + MW_P["rb"])**2)
    u = r / RS_MW
    m_nfw = MS_MW * (np.log(1.0 + u) - u / (1.0 + u))
    fh = -G_10 * m_nfw / (r2 * r)
    R2 = x*x + y*y
    zb = np.sqrt(z*z + MW_P["bd"]**2)
    azb = MW_P["ad"] + zb
    fd_R = -G_10 * MW_P["Md"] / (R2 + azb*azb)**1.5
    fd_z = fd_R * azb / zb
    return (fb + fh + fd_R)*x, (fb + fh + fd_R)*y, (fb + fh + fd_z)*z

def mw_phi(x, y, z):
    r = np.sqrt(x*x + y*y + z*z + 1e-12)
    return (-G_10 * MW_P["Mb"] / (r + MW_P["rb"])
            - G_10 * MS_MW * np.log(1.0 + r / RS_MW) / r
            - G_10 * MW_P["Md"] / np.sqrt(x*x + y*y + (MW_P["ad"] + np.sqrt(z*z + MW_P["bd"]**2))**2))

def mw_vc(R):
    R = np.asarray(R, dtype=float)
    ax, _, _ = mw_accel(R, np.zeros_like(R), np.zeros_like(R))
    return np.sqrt(np.maximum(-R * ax, 0.0))

def mw_rho_dm(r):
    u = np.maximum(r, 1e-3) / RS_MW
    return RHOS_MW / (u * (1.0 + u)**2)

def hernquist_accel(dx, dy, dz, M_10, a_kpc):
    r2 = dx*dx + dy*dy + dz*dz + 1e-8
    r = np.sqrt(r2)
    f = -G_10 * M_10 / (r * (r + a_kpc)**2)
    return f*dx, f*dy, f*dz

def icrs_to_gc(ra_deg, dec_deg, dist_kpc, pmra_cosdec, pmdec, rv_kms,
               R0=8.178, z0=0.0208, vsun=(11.1, 245.0, 7.25)):
    aG = np.deg2rad(192.8594812065348)
    dG = np.deg2rad(27.12825118085622)
    lNCP = np.deg2rad(122.9319185680026)
    e_z = np.array([np.cos(dG)*np.cos(aG), np.cos(dG)*np.sin(aG), np.sin(dG)])
    u_NCP = np.array([0.0, 0.0, 1.0]) - e_z[2]*e_z
    u_NCP /= np.linalg.norm(u_NCP)
    v_NCP = np.cross(e_z, u_NCP)
    R_G = np.vstack([np.cos(lNCP)*u_NCP - np.sin(lNCP)*v_NCP,
                     np.sin(lNCP)*u_NCP + np.cos(lNCP)*v_NCP, e_z])
    ra, dec = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    u_r = np.array([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)])
    u_ra = np.array([-np.sin(ra), np.cos(ra), 0.0])
    u_dec = np.array([-np.sin(dec)*np.cos(ra), -np.sin(dec)*np.sin(ra), np.cos(dec)])
    K = 4.740470463533349
    r_gc = R_G @ (dist_kpc*u_r) + np.array([-R0, 0.0, z0])
    v_gc = R_G @ (rv_kms*u_r + K*dist_kpc*(pmra_cosdec*u_ra + pmdec*u_dec)) + np.array(vsun)
    return r_gc, v_gc

# Present-day 6D LMC (Erkal+26 Table 1, arXiv:2612.37648) & Sgr (Vasiliev+21, arXiv:2009.10726)
R_LMC0, V_LMC0 = icrs_to_gc(78.76, -69.19, 49.34, 1.914, 0.256, 262.9)
R_SGR0, V_SGR0 = icrs_to_gc(283.76, -30.48, 26.5, -2.692, -1.359, 142.0)

def get_mw_lmc_orbit(M_10, a_kpc, f_DF=1.0, T_gyr=2.0, n_steps=500):
    dt = -T_gyr / n_steps
    x_mw = np.zeros((n_steps+1, 3)); v_mw = np.zeros((n_steps+1, 3))
    x_lm = np.zeros((n_steps+1, 3)); v_lm = np.zeros((n_steps+1, 3))
    x_lm[0] = R_LMC0; v_lm[0] = V_LMC0
    def derivs(xmw, vmw, xlm, vlm):
        dr = xlm - xmw; dv = vlm - vmw
        r = np.linalg.norm(dr); v = np.linalg.norm(dv)
        amw = np.array(hernquist_accel(-dr[0], -dr[1], -dr[2], M_10, a_kpc))
        alm = np.array(mw_accel(dr[0], dr[1], dr[2]))
        if M_10 > 0.0:
            rho = mw_rho_dm(r)
            lnL = max(0.0, np.log(max(r, 1.0) / (1.6 * a_kpc)))
            X = v / (np.sqrt(2.0) * 120.0)
            m_df = M_10 * (r / (r + a_kpc))**2
            adf = (f_DF * 4.0*np.pi*(G_10**2)*m_df*rho*lnL
                   * (erf(X) - 2.0*X/np.sqrt(np.pi)*np.exp(-X*X)) / max(v**3, 1e-6))
            alm = alm - adf * dv
        return vmw*KMS_TO_KPC_GYR, amw*KMS_TO_KPC_GYR, vlm*KMS_TO_KPC_GYR, alm*KMS_TO_KPC_GYR
    for i in range(n_steps):
        y0 = (x_mw[i], v_mw[i], x_lm[i], v_lm[i])
        k1 = derivs(*y0)
        k2 = derivs(*(y0[j]+0.5*dt*k1[j] for j in range(4)))
        k3 = derivs(*(y0[j]+0.5*dt*k2[j] for j in range(4)))
        k4 = derivs(*(y0[j]+dt*k3[j] for j in range(4)))
        x_mw[i+1] = x_mw[i] + (dt/6.0)*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
        v_mw[i+1] = v_mw[i] + (dt/6.0)*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        x_lm[i+1] = x_lm[i] + (dt/6.0)*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        v_lm[i+1] = v_lm[i] + (dt/6.0)*(k1[3]+2*k2[3]+2*k3[3]+k4[3])
    t_fwd = np.linspace(-T_gyr, 0.0, n_steps+1)
    r_rel = (x_lm - x_mw)[::-1].copy()
    return t_fwd, r_rel

def get_sgr_orbit(r_lmc_fwd, M_lmc, a_lmc, T_gyr=2.0, n_steps=500):
    dt = -T_gyr / n_steps
    x_s = np.zeros((n_steps+1, 3)); v_s = np.zeros((n_steps+1, 3))
    x_s[0] = R_SGR0; v_s[0] = V_SGR0
    r_lmc_bwd = r_lmc_fwd[::-1]
    def acc(xs, vs, idx):
        a = np.array(mw_accel(xs[0], xs[1], xs[2]))
        if M_lmc > 0.0:
            rl = r_lmc_bwd[idx]
            a += np.array(hernquist_accel(xs[0]-rl[0], xs[1]-rl[1], xs[2]-rl[2], M_lmc, a_lmc))
            a -= np.array(hernquist_accel(-rl[0], -rl[1], -rl[2], M_lmc, a_lmc))
        r = np.linalg.norm(xs); v = np.linalg.norm(vs)
        m_s = 0.05 + 1.45 * (idx / n_steps)
        rho = mw_rho_dm(r); lnL = max(0.0, np.log(max(r, 1.0)/3.0))
        X = v / (np.sqrt(2.0)*120.0)
        adf = 4.0*np.pi*(G_10**2)*m_s*rho*lnL*(erf(X)-2.0*X/np.sqrt(np.pi)*np.exp(-X*X))/max(v**3, 1e-6)
        return a - adf * vs
    for i in range(n_steps):
        a1 = acc(x_s[i], v_s[i], i)
        x2 = x_s[i] + 0.5*dt*v_s[i]*KMS_TO_KPC_GYR; v2 = v_s[i] + 0.5*dt*a1*KMS_TO_KPC_GYR
        a2 = acc(x2, v2, i)
        x3 = x_s[i] + 0.5*dt*v2*KMS_TO_KPC_GYR;     v3 = v_s[i] + 0.5*dt*a2*KMS_TO_KPC_GYR
        a3 = acc(x3, v3, i)
        x4 = x_s[i] + dt*v3*KMS_TO_KPC_GYR;         v4 = v_s[i] + dt*a3*KMS_TO_KPC_GYR
        a4 = acc(x4, v4, min(i+1, n_steps))
        x_s[i+1] = x_s[i] + (dt/6.0)*KMS_TO_KPC_GYR*(v_s[i]+2*v2+2*v3+v4)
        v_s[i+1] = v_s[i] + (dt/6.0)*KMS_TO_KPC_GYR*(a1+2*a2+2*a3+a4)
    return x_s[::-1].copy()

def _step_mw_inplace(x, y, z, vx, vy, vz, n_st, dt):
    """In-place symplectic KDK leapfrog in the axisymmetric analytic MW potential."""
    N = len(x)
    r2 = np.empty(N); r = np.empty(N); t1 = np.empty(N); t2 = np.empty(N)
    ax = np.empty(N); ay = np.empty(N); az = np.empty(N)
    kv = KMS_TO_KPC_GYR * dt; hkv = 0.5 * kv
    Mb_G = -G_10 * MW_P["Mb"]; rb = MW_P["rb"]
    Md_G = -G_10 * MW_P["Md"]; ad = MW_P["ad"]; bd2 = MW_P["bd"]**2
    inv_RS = 1.0 / RS_MW; Ms_G = -G_10 * MS_MW

    def mw_acc():
        np.multiply(x, x, out=t1); np.multiply(y, y, out=r2); np.add(r2, t1, out=r2)
        np.multiply(z, z, out=t1)
        np.add(t1, bd2, out=t2); np.sqrt(t2, out=t2)
        np.add(t2, ad, out=ax)
        np.multiply(ax, ax, out=ay); np.add(ay, r2, out=ay)
        np.sqrt(ay, out=az); np.multiply(ay, az, out=ay)
        np.divide(Md_G, ay, out=ay)
        np.multiply(ay, ax, out=az); np.divide(az, t2, out=az)

        np.add(r2, t1, out=r2); np.add(r2, 1e-12, out=r2)
        np.sqrt(r2, out=r)
        np.add(r, rb, out=t1); np.multiply(t1, t1, out=t1); np.multiply(t1, r, out=t1)
        np.divide(Mb_G, t1, out=t1)
        np.add(ay, t1, out=ay); np.add(az, t1, out=az)

        np.multiply(r, inv_RS, out=t1)
        np.add(t1, 1.0, out=t2)
        np.log(t2, out=ax)
        np.divide(t1, t2, out=t2)
        np.subtract(ax, t2, out=ax); np.multiply(ax, Ms_G, out=ax)
        np.divide(ax, r2, out=ax); np.divide(ax, r, out=ax)
        np.add(ay, ax, out=ay); np.add(az, ax, out=az)

        np.multiply(ay, x, out=ax)
        np.multiply(ay, y, out=ay)
        np.multiply(az, z, out=az)

    mw_acc()
    for _ in range(n_st):
        np.multiply(hkv, ax, out=t1); vx += t1
        np.multiply(hkv, ay, out=t1); vy += t1
        np.multiply(hkv, az, out=t1); vz += t1
        np.multiply(kv, vx, out=t1); x += t1
        np.multiply(kv, vy, out=t1); y += t1
        np.multiply(kv, vz, out=t1); z += t1
        mw_acc()
        np.multiply(hkv, ax, out=t1); vx += t1
        np.multiply(hkv, ay, out=t1); vy += t1
        np.multiply(hkv, az, out=t1); vz += t1
    return x, y, z, vx, vy, vz

def generate_eq_disk(N_orb=36000, n_snaps=5, hR=2.6, sigma_R0=42.0, h_sig=27.4,
                     sigma_z0=22.0, h_sigz=27.4, dt_gyr=0.002, t_burn=2.0, t_avg=2.5, seed=42):
    rng = np.random.default_rng(seed)
    R_min, R_max, h_prop = 5.0, 45.0, 12.0
    u = rng.uniform(0.0, 1.0, N_orb)
    e1, e2 = np.exp(-R_min/h_prop), np.exp(-R_max/h_prop)
    R0 = -h_prop * np.log(e1 - u*(e1 - e2))
    w0 = R0 * np.exp(-R0/hR + R0/h_prop)
    w0 /= np.mean(w0)
    phi0 = rng.uniform(0.0, 2.0*np.pi, N_orb)
    vc0 = mw_vc(R0)
    sigR = sigma_R0 * np.exp(-R0/h_sig)
    sigz = sigma_z0 * np.exp(-R0/h_sigz)
    sigp = sigR / np.sqrt(2.0)
    v_ad = sigR**2 / (2.0*vc0) * np.maximum(R0/hR + 2.0*R0/h_sig - 0.5, 0.0)
    vphi0 = np.maximum(vc0 - v_ad + rng.normal(0.0, sigp), 50.0)
    vR0 = rng.normal(0.0, sigR); vz0 = rng.normal(0.0, sigz)
    z0 = rng.normal(0.0, 0.35*np.exp(R0/28.0))
    x = R0*np.cos(phi0); y = R0*np.sin(phi0); z = z0
    vx = vR0*np.cos(phi0) + vphi0*np.sin(phi0)
    vy = vR0*np.sin(phi0) - vphi0*np.cos(phi0)
    vz = vz0
    E0 = 0.5*(vx**2+vy**2+vz**2) + mw_phi(x, y, z)
    x, y, z, vx, vy, vz = _step_mw_inplace(x, y, z, vx, vy, vz, int(round(t_burn/dt_gyr)), dt_gyr)
    E1 = 0.5*(vx**2+vy**2+vz**2) + mw_phi(x, y, z)
    med_dE = float(np.median(np.abs((E1-E0)/E0)))
    xs, ys, zs, vxs, vys, vzs, ws = [], [], [], [], [], [], []
    n_gap = int(round((t_avg/n_snaps)/dt_gyr))
    for _ in range(n_snaps):
        x, y, z, vx, vy, vz = _step_mw_inplace(x, y, z, vx, vy, vz, n_gap, dt_gyr)
        ang = rng.uniform(0.0, 2.0*np.pi, N_orb)
        ca, sa = np.cos(ang), np.sin(ang)
        xs.append(ca*x-sa*y); ys.append(sa*x+ca*y); zs.append(z.copy())
        vxs.append(ca*vx-sa*vy); vys.append(sa*vx+ca*vy); vzs.append(vz.copy())
        ws.append(w0.copy())
    return (np.concatenate(xs), np.concatenate(ys), np.concatenate(zs),
            np.concatenate(vxs), np.concatenate(vys), np.concatenate(vzs), np.concatenate(ws), med_dE)

def init_halo_particles(N_halo=24000, seed=77):
    """Initialize antithetic test-particle NFW halo tracers (no mutual self-gravity)."""
    rng = np.random.default_rng(seed)
    r_grid = np.linspace(10.0, 220.0, 1500)
    u_g = r_grid / RS_MW
    M_g = MS_MW * (np.log(1.0 + u_g) - u_g / (1.0 + u_g))
    M_shell = M_g[-1] - M_g[0]
    r0 = np.interp(rng.uniform(0.0, 1.0, N_halo), (M_g - M_g[0]) / M_shell, r_grid)
    m_p = M_shell / N_halo
    ct = rng.uniform(-1.0, 1.0, N_halo); st = np.sqrt(1.0 - ct**2)
    ph = rng.uniform(0.0, 2.0*np.pi, N_halo)
    xh = r0*st*np.cos(ph); yh = r0*st*np.sin(ph); zh = r0*ct
    sig = mw_vc(r0) / np.sqrt(2.8)
    vxh = rng.normal(0.0, sig); vyh = rng.normal(0.0, sig); vzh = rng.normal(0.0, sig)
    half = N_halo // 2
    xh[half:] = -xh[:half]; yh[half:] = -yh[:half]; zh[half:] = -zh[:half]
    vxh[half:] = -vxh[:half]; vyh[half:] = -vyh[:half]; vzh[half:] = -vzh[:half]
    return xh, yh, zh, vxh, vyh, vzh, m_p

def compute_halo_quadrupole_trace(xh0, yh0, zh0, vxh0, vyh0, vzh0, m_p,
                                  r_lmc=None, M_lmc=0.0, a_lmc=10.84, T_gyr=2.0, n_steps=500):
    """
    Evolve non-self-gravitating test-particle NFW halo tracers in the analytic MW + LMC
    potential (no mutual particle-particle gravity) to compute the interior tidal tensor
    of the test-particle dark-halo wake and the outer-halo reflex travel speed.
    """
    xh, yh, zh = xh0.copy(), yh0.copy(), zh0.copy()
    vxh, vyh, vzh = vxh0.copy(), vyh0.copy(), vzh0.copy()
    def calc_T(x, y, z):
        r2 = x*x + y*y + z*z
        mo = r2 > 28.0**2
        xo, yo, zo, r2o = x[mo], y[mo], z[mo], r2[mo]
        inv_r5 = 1.0 / (r2o * r2o * np.sqrt(r2o))
        c = (xo, yo, zo)
        T = np.zeros((3, 3))
        for a in range(3):
            for b in range(a, 3):
                val = np.sum((3.0*c[a]*c[b] - (r2o if a==b else 0.0)) * inv_r5)
                T[a, b] = T[b, a] = G_10 * m_p * val
        return T
    T_arr = np.zeros((n_steps+1, 3, 3))
    T_arr[0] = calc_T(xh, yh, zh)
    dt = T_gyr / n_steps; kv = KMS_TO_KPC_GYR * dt
    def acc_h(x, y, z, idx):
        ax, ay, az = mw_accel(x, y, z)
        if M_lmc > 0.0 and r_lmc is not None:
            rl = r_lmc[idx]
            alx, aly, alz = hernquist_accel(x-rl[0], y-rl[1], z-rl[2], M_lmc, a_lmc)
            amwx, amwy, amwz = hernquist_accel(-rl[0], -rl[1], -rl[2], M_lmc, a_lmc)
            ax += alx - amwx; ay += aly - amwy; az += alz - amwz
        return ax, ay, az
    ax, ay, az = acc_h(xh, yh, zh, 0)
    for i in range(n_steps):
        vxh += 0.5*kv*ax; vyh += 0.5*kv*ay; vzh += 0.5*kv*az
        xh += kv*vxh; yh += kv*vyh; zh += kv*vzh
        ax, ay, az = acc_h(xh, yh, zh, i+1)
        vxh += 0.5*kv*ax; vyh += 0.5*kv*ay; vzh += 0.5*kv*az
        T_arr[i+1] = calc_T(xh, yh, zh)
    r_f = np.sqrt(xh**2 + yh**2 + zh**2)
    m100 = (r_f > 80.0) & (r_f < 120.0)
    v_tr = -np.array([np.mean(vxh[m100]), np.mean(vyh[m100]), np.mean(vzh[m100])])
    vm = float(np.linalg.norm(v_tr))
    l_ap = float(np.rad2deg(np.arctan2(v_tr[1], v_tr[0]))) % 360.0
    b_ap = float(np.rad2deg(np.arcsin(v_tr[2] / max(vm, 1e-9))))
    return T_arr, vm, l_ap, b_ap

def evolve_disk(x0, y0, z0, vx0, vy0, vz0, r_lmc=None, M_lmc=0.0, a_lmc=10.84,
                T_wake=None, r_sgr=None, M_sgr_init=0.0, T_gyr=2.0, n_steps=500):
    """In-place symplectic KDK leapfrog for test-particle disk in coupled MW+LMC+wake+Sgr."""
    dt = T_gyr / n_steps; kv = KMS_TO_KPC_GYR * dt; hkv = 0.5 * kv
    x = x0.copy(); y = y0.copy(); z = z0.copy()
    vx = vx0.copy(); vy = vy0.copy(); vz = vz0.copy()
    N = len(x)
    r2 = np.empty(N); r = np.empty(N); t1 = np.empty(N); t2 = np.empty(N)
    ax = np.empty(N); ay = np.empty(N); az = np.empty(N)
    dx = np.empty(N); dy = np.empty(N); dz = np.empty(N)
    Mb_G = -G_10 * MW_P["Mb"]; rb = MW_P["rb"]
    Md_G = -G_10 * MW_P["Md"]; ad = MW_P["ad"]; bd2 = MW_P["bd"]**2
    inv_RS = 1.0 / RS_MW; Ms_G = -G_10 * MS_MW

    def tot_acc(idx):
        np.multiply(x, x, out=t1); np.multiply(y, y, out=r2); np.add(r2, t1, out=r2)
        np.multiply(z, z, out=t1)
        np.add(t1, bd2, out=t2); np.sqrt(t2, out=t2)
        np.add(t2, ad, out=ax)
        np.multiply(ax, ax, out=ay); np.add(ay, r2, out=ay)
        np.sqrt(ay, out=az); np.multiply(ay, az, out=ay)
        np.divide(Md_G, ay, out=ay)
        np.multiply(ay, ax, out=az); np.divide(az, t2, out=az)

        np.add(r2, t1, out=r2); np.add(r2, 1e-12, out=r2)
        np.sqrt(r2, out=r)
        np.add(r, rb, out=t1); np.multiply(t1, t1, out=t1); np.multiply(t1, r, out=t1)
        np.divide(Mb_G, t1, out=t1)
        np.add(ay, t1, out=ay); np.add(az, t1, out=az)

        np.multiply(r, inv_RS, out=t1)
        np.add(t1, 1.0, out=t2)
        np.log(t2, out=ax)
        np.divide(t1, t2, out=t2)
        np.subtract(ax, t2, out=ax); np.multiply(ax, Ms_G, out=ax)
        np.divide(ax, r2, out=ax); np.divide(ax, r, out=ax)
        np.add(ay, ax, out=ay); np.add(az, ax, out=az)

        np.multiply(ay, x, out=ax)
        np.multiply(ay, y, out=ay)
        np.multiply(az, z, out=az)

        if M_lmc > 0.0 and r_lmc is not None:
            rl = r_lmc[idx]
            amwx, amwy, amwz = hernquist_accel(-rl[0], -rl[1], -rl[2], M_lmc, a_lmc)
            np.subtract(x, rl[0], out=dx); np.subtract(y, rl[1], out=dy); np.subtract(z, rl[2], out=dz)
            np.multiply(dx, dx, out=r2); np.multiply(dy, dy, out=t1); np.add(r2, t1, out=r2)
            np.multiply(dz, dz, out=t1); np.add(r2, t1, out=r2); np.add(r2, 1e-8, out=r2)
            np.sqrt(r2, out=r)
            np.add(r, a_lmc, out=t1); np.multiply(t1, t1, out=t1); np.multiply(t1, r, out=t1)
            np.divide(-G_10 * M_lmc, t1, out=t1)
            np.multiply(dx, t1, out=dx); np.subtract(dx, amwx, out=dx); np.add(ax, dx, out=ax)
            np.multiply(dy, t1, out=dy); np.subtract(dy, amwy, out=dy); np.add(ay, dy, out=ay)
            np.multiply(dz, t1, out=dz); np.subtract(dz, amwz, out=dz); np.add(az, dz, out=az)
        if T_wake is not None:
            Tw = T_wake[idx]
            np.multiply(Tw[0,0], x, out=t1); np.add(ax, t1, out=ax)
            np.multiply(Tw[0,1], y, out=t1); np.add(ax, t1, out=ax)
            np.multiply(Tw[0,2], z, out=t1); np.add(ax, t1, out=ax)
            np.multiply(Tw[1,0], x, out=t1); np.add(ay, t1, out=ay)
            np.multiply(Tw[1,1], y, out=t1); np.add(ay, t1, out=ay)
            np.multiply(Tw[1,2], z, out=t1); np.add(ay, t1, out=ay)
            np.multiply(Tw[2,0], x, out=t1); np.add(az, t1, out=az)
            np.multiply(Tw[2,1], y, out=t1); np.add(az, t1, out=az)
            np.multiply(Tw[2,2], z, out=t1); np.add(az, t1, out=az)
        if M_sgr_init > 0.0 and r_sgr is not None:
            rs = r_sgr[idx]
            frac = 1.0 - idx / n_steps
            ms = 0.05 + (M_sgr_init - 0.05) * frac
            a_s = 3.0 + 3.0 * frac
            asmx, asmy, asmz = hernquist_accel(-rs[0], -rs[1], -rs[2], ms, a_s)
            np.subtract(x, rs[0], out=dx); np.subtract(y, rs[1], out=dy); np.subtract(z, rs[2], out=dz)
            np.multiply(dx, dx, out=r2); np.multiply(dy, dy, out=t1); np.add(r2, t1, out=r2)
            np.multiply(dz, dz, out=t1); np.add(r2, t1, out=r2); np.add(r2, 1e-8, out=r2)
            np.sqrt(r2, out=r)
            np.add(r, a_s, out=t1); np.multiply(t1, t1, out=t1); np.multiply(t1, r, out=t1)
            np.divide(-G_10 * ms, t1, out=t1)
            np.multiply(dx, t1, out=dx); np.subtract(dx, asmx, out=dx); np.add(ax, dx, out=ax)
            np.multiply(dy, t1, out=dy); np.subtract(dy, asmy, out=dy); np.add(ay, dy, out=ay)
            np.multiply(dz, t1, out=dz); np.subtract(dz, asmz, out=dz); np.add(az, dz, out=az)

    tot_acc(0)
    for i in range(n_steps):
        np.multiply(hkv, ax, out=t1); vx += t1
        np.multiply(hkv, ay, out=t1); vy += t1
        np.multiply(hkv, az, out=t1); vz += t1
        np.multiply(kv, vx, out=t1); x += t1
        np.multiply(kv, vy, out=t1); y += t1
        np.multiply(kv, vz, out=t1); z += t1
        tot_acc(i+1)
        np.multiply(hkv, ax, out=t1); vx += t1
        np.multiply(hkv, ay, out=t1); vy += t1
        np.multiply(hkv, az, out=t1); vz += t1
    return x, y, z, vx, vy, vz

def eval_jeans(x, y, z, vx, vy, vz, w, bin_edges, phi_c=0.0, half_w=30.0, z_cut=2.0):
    R = np.sqrt(x*x + y*y)
    vR = (x*vx + y*vy)/np.maximum(R, 1e-9)
    vphi = (y*vx - x*vy)/np.maximum(R, 1e-9)
    mask = (np.abs(z) < z_cut) & (R >= bin_edges[0]) & (R < bin_edges[-1])
    if phi_c is not None:
        phi_ac = np.rad2deg(np.arctan2(y, -x))
        dphi = ((phi_ac - phi_c + 180.0) % 360.0) - 180.0
        mask &= (np.abs(dphi) <= half_w)
    Rm, zm, vRm, vpm, wm = R[mask], z[mask], vR[mask], vphi[mask], w[mask]
    nb = len(bin_edges) - 1
    Rc = np.zeros(nb); Sigma = np.zeros(nb); vp2 = np.zeros(nb); vR2 = np.zeros(nb)
    mvR = np.zeros(nb); mvp = np.zeros(nb); mz = np.zeros(nb); neff = np.zeros(nb)
    for k in range(nb):
        sel = (Rm >= bin_edges[k]) & (Rm < bin_edges[k+1])
        wk = wm[sel]; sw = np.sum(wk)
        area = np.pi*(bin_edges[k+1]**2 - bin_edges[k]**2)*(1.0 if phi_c is None else half_w/180.0)
        Rc[k] = np.sum(wk*Rm[sel])/sw; Sigma[k] = sw/area
        vp2[k] = np.sum(wk*vpm[sel]**2)/sw; vR2[k] = np.sum(wk*vRm[sel]**2)/sw
        mvp[k] = np.sum(wk*vpm[sel])/sw; mvR[k] = np.sum(wk*vRm[sel])/sw; mz[k] = np.sum(wk*zm[sel])/sw
        neff[k] = (sw*sw) / np.sum(wk*wk)
    lnR = np.log(Rc)
    dlnP = np.gradient(np.log(np.maximum(Sigma*vR2, 1e-30)), lnR)
    Vc = np.sqrt(np.maximum(vp2 - vR2*(1.0 + dlnP), 1.0))
    return {"R": Rc, "Vc": Vc, "mvp": mvp, "mvR": mvR, "mz": mz, "neff": neff}

def _worker_halo_seed(args):
    hseed, r_lmc_L1, r_lmc_L2 = args
    xh0, yh0, zh0, vxh0, vyh0, vzh0, mp_h = init_halo_particles(N_halo=24000, seed=hseed)
    T_ctrl, _, _, _ = compute_halo_quadrupole_trace(xh0, yh0, zh0, vxh0, vyh0, vzh0, mp_h, M_lmc=0.0, T_gyr=2.0, n_steps=500)
    T_L1_raw, v1, l1, b1 = compute_halo_quadrupole_trace(xh0, yh0, zh0, vxh0, vyh0, vzh0, mp_h, r_lmc_L1, 16.4, 10.84, T_gyr=2.0, n_steps=500)
    T_L2_raw, v2, l2, b2 = compute_halo_quadrupole_trace(xh0, yh0, zh0, vxh0, vyh0, vzh0, mp_h, r_lmc_L2, 24.4, 24.30, T_gyr=2.0, n_steps=500)
    Tw1 = T_L1_raw - T_ctrl
    Tw2 = T_L2_raw - T_ctrl
    return {
        "hseed": hseed,
        "v1": v1, "l1": l1, "b1": b1, "Tw1_25": float(np.linalg.norm(Tw1[-1])*25.0), "Tw1": Tw1,
        "v2": v2, "l2": l2, "b2": b2, "Tw2_25": float(np.linalg.norm(Tw2[-1])*25.0), "Tw2": Tw2,
    }

def _worker_disk_seed(args):
    dseed, hseed, r_lmc_L1, r_lmc_L2, Tw1, Tw2, r_sgr = args
    bin_edges = np.arange(10.0, 29.0, 1.5)
    x0, y0, z0, vx0, vy0, vz0, w0, med_dE = generate_eq_disk(N_orb=36000, n_snaps=5, seed=dseed)
    xc, yc, zc, vxc, vyc, vzc = evolve_disk(x0, y0, z0, vx0, vy0, vz0, M_lmc=0.0, T_gyr=2.0, n_steps=500)
    c_init = eval_jeans(x0, y0, z0, vx0, vy0, vz0, w0, bin_edges, phi_c=None)
    c_ctrl = eval_jeans(xc, yc, zc, vxc, vyc, vzc, w0, bin_edges, phi_c=None)
    c_ctrl_ac = eval_jeans(xc, yc, zc, vxc, vyc, vzc, w0, bin_edges, phi_c=0.0)
    null_rms = float(np.sqrt(np.mean((c_ctrl["Vc"][1:-1] - c_init["Vc"][1:-1])**2)))
    m_out = (c_ctrl_ac["R"] >= 16.0) & (c_ctrl_ac["R"] <= 27.0)
    gam_ctrl_ac = float(np.polyfit(np.log(c_ctrl_ac["R"][m_out]), np.log(c_ctrl_ac["Vc"][m_out]), 1)[0])

    cases = [
        ("L1 Erkal+26 (1.64e11, reflex+tidal)",            r_lmc_L1, 16.4, 10.84, None, None,  0.0),
        ("L1 Erkal+26 + Test-Particle Halo Wake",          r_lmc_L1, 16.4, 10.84, Tw1,  None,  0.0),
        ("L2 Brooks+26 (2.44e11) + Test-Particle Wake",    r_lmc_L2, 24.4, 24.30, Tw2,  None,  0.0),
        ("Real-Orbit Sgr ONLY (M_init=1.0e10)",            None,     0.0,  10.84, None, r_sgr, 1.0),
        ("Real-Orbit Sgr ONLY (M_init=2.0e10)",            None,     0.0,  10.84, None, r_sgr, 2.0),
        ("Real-Orbit Sgr ONLY (M_init=3.0e10)",            None,     0.0,  10.84, None, r_sgr, 3.0),
        ("L1 + Test-Particle Wake + Real-Orbit Sgr(2e10)", r_lmc_L1, 16.4, 10.84, Tw1,  r_sgr, 2.0),
    ]
    out = {
        "dseed": dseed, "hseed": hseed, "med_dE": med_dE, "null_rms": null_rms,
        "neff_360": c_ctrl["neff"][[4,6,8,10]], "neff_ac": c_ctrl_ac["neff"][[4,6,8,10]],
        "cases": {},
    }
    Rc = np.sqrt(xc**2 + yc**2); Lzc = -(xc*vyc - yc*vxc); vpc = (yc*vxc - xc*vyc)/Rc
    for lbl, rlm, mlm, alm, tw, rsgr, msgr in cases:
        xp, yp, zp, vxp, vyp, vzp = evolve_disk(x0, y0, z0, vx0, vy0, vz0, rlm, mlm, alm, tw, rsgr, msgr, T_gyr=2.0, n_steps=500)
        r360 = eval_jeans(xp, yp, zp, vxp, vyp, vzp, w0, bin_edges, phi_c=None)
        rac  = eval_jeans(xp, yp, zp, vxp, vyp, vzp, w0, bin_edges, phi_c=0.0)
        d360 = r360["Vc"] - c_ctrl["Vc"]; dac = rac["Vc"] - c_ctrl_ac["Vc"]
        dgam = float(np.polyfit(np.log(rac["R"][m_out]), np.log(rac["Vc"][m_out]), 1)[0]) - gam_ctrl_ac
        out["cases"][lbl] = {
            "d360": np.array([d360[6], d360[8], d360[10]]),
            "dac":  np.array([dac[4], dac[6], dac[8], dac[10]]),
            "dgam": dgam, "mz26": float(rac["mz"][10]), "mvR23": float(rac["mvR"][8]),
        }
        if lbl.startswith("L1 Erkal+26 ("):
            Rp = np.sqrt(xp**2 + yp**2); Lzp = -(xp*vyp - yp*vxp); vpp = (yp*vxp - xp*vyp)/Rp
            lag = []
            for r1, r2 in [(14.5, 16.0), (19.0, 20.5), (22.0, 23.5), (25.0, 26.5)]:
                mc = (Rc >= r1) & (Rc < r2) & (np.abs(zc) < 2.0)
                mp = (Rp >= r1) & (Rp < r2) & (np.abs(zp) < 2.0)
                dR_l = float(np.average(Rp[mc]-Rc[mc], weights=w0[mc]))
                dLz_l = float(np.average(Lzp[mc]-Lzc[mc], weights=w0[mc])) / (0.5*(r1+r2))
                dvp_e = float(np.average(vpp[mp], weights=w0[mp]) - np.average(vpc[mc], weights=w0[mc]))
                lag.append((dR_l, dLz_l, dvp_e))
            out["L1_lag"] = np.array(lag)
            sec23, sec26 = [], []
            for pc in [0, 45, 90, 135, 180, -135, -90, -45]:
                rw = eval_jeans(xp, yp, zp, vxp, vyp, vzp, w0, bin_edges, phi_c=pc)
                rc = eval_jeans(xc, yc, zc, vxc, vyc, vzc, w0, bin_edges, phi_c=pc)
                sec23.append(rw["Vc"][8]-rc["Vc"][8]); sec26.append(rw["Vc"][10]-rc["Vc"][10])
            out["L1_sec23"] = np.array(sec23); out["L1_sec26"] = np.array(sec26)

    # Cold Cepheid disk (sigma_R0 = 18 km/s) under L1
    x0c, y0c, z0c, vx0c, vy0c, vz0c, w0c, _ = generate_eq_disk(N_orb=12000, n_snaps=4, sigma_R0=18.0, sigma_z0=10.0, seed=dseed+57)
    xcc, ycc, zcc, vxcc, vycc, vzcc = evolve_disk(x0c, y0c, z0c, vx0c, vy0c, vz0c, M_lmc=0.0, T_gyr=2.0, n_steps=500)
    xpc, ypc, zpc, vxpc, vypc, vzpc = evolve_disk(x0c, y0c, z0c, vx0c, vy0c, vz0c, r_lmc_L1, 16.4, 10.84, T_gyr=2.0, n_steps=500)
    cc360 = eval_jeans(xcc,ycc,zcc,vxcc,vycc,vzcc,w0c,bin_edges,phi_c=None)
    ccac  = eval_jeans(xcc,ycc,zcc,vxcc,vycc,vzcc,w0c,bin_edges,phi_c=0.0)
    cp360 = eval_jeans(xpc,ypc,zpc,vxpc,vypc,vzpc,w0c,bin_edges,phi_c=None)
    cpac  = eval_jeans(xpc,ypc,zpc,vxpc,vypc,vzpc,w0c,bin_edges,phi_c=0.0)
    dc360 = cp360["Vc"] - cc360["Vc"]; dcac = cpac["Vc"] - ccac["Vc"]
    mc = (ccac["R"] >= 16.0) & (ccac["R"] <= 27.0)
    dgam_c = float(np.polyfit(np.log(cpac["R"][mc]), np.log(cpac["Vc"][mc]), 1)[0]) - float(np.polyfit(np.log(ccac["R"][mc]), np.log(ccac["Vc"][mc]), 1)[0])
    out["cases"]["Cold Cepheid Disk (sig_R0=18), L1"] = {
        "d360": np.array([dc360[6], dc360[8], dc360[10]]),
        "dac":  np.array([dcac[4], dcac[6], dcac[8], dcac[10]]),
        "dgam": dgam_c, "mz26": float(cpac["mz"][10]), "mvR23": float(cpac["mvR"][8]),
    }
    return out

def _worker_halo_only_on_fixed_disk(args):
    hseed, Tw1, x0, y0, z0, vx0, vy0, vz0, w0, c360_vc, cac_vc, gam_c, r_lmc_L1 = args
    bin_edges = np.arange(10.0, 29.0, 1.5)
    xp, yp, zp, vxp, vyp, vzp = evolve_disk(x0, y0, z0, vx0, vy0, vz0, r_lmc_L1, 16.4, 10.84, Tw1, T_gyr=2.0, n_steps=500)
    r3 = eval_jeans(xp, yp, zp, vxp, vyp, vzp, w0, bin_edges, phi_c=None)
    ra = eval_jeans(xp, yp, zp, vxp, vyp, vzp, w0, bin_edges, phi_c=0.0)
    d3 = r3["Vc"] - c360_vc; da = ra["Vc"] - cac_vc
    m_out = (ra["R"] >= 16.0) & (ra["R"] <= 27.0)
    dg = float(np.polyfit(np.log(ra["R"][m_out]), np.log(ra["Vc"][m_out]), 1)[0]) - gam_c
    return hseed, np.array([d3[6], d3[8], d3[10]]), np.array([da[4], da[6], da[8], da[10]]), dg

def _worker_dt_run(args):
    tag, nst, x0, y0, z0, vx0, vy0, vz0, w0 = args
    bin_edges = np.arange(10.0, 29.0, 1.5)
    _, rl = get_mw_lmc_orbit(16.4, 10.84, 1.0, T_gyr=2.0, n_steps=nst)
    xc, yc, zc, vxc, vyc, vzc = evolve_disk(x0, y0, z0, vx0, vy0, vz0, M_lmc=0.0, T_gyr=2.0, n_steps=nst)
    xp, yp, zp, vxp, vyp, vzp = evolve_disk(x0, y0, z0, vx0, vy0, vz0, rl, 16.4, 10.84, T_gyr=2.0, n_steps=nst)
    r3c = eval_jeans(xc,yc,zc,vxc,vyc,vzc,w0,bin_edges,phi_c=None)
    rac = eval_jeans(xc,yc,zc,vxc,vyc,vzc,w0,bin_edges,phi_c=0.0)
    r3p = eval_jeans(xp,yp,zp,vxp,vyp,vzp,w0,bin_edges,phi_c=None)
    rap = eval_jeans(xp,yp,zp,vxp,vyp,vzp,w0,bin_edges,phi_c=0.0)
    d3 = r3p["Vc"] - r3c["Vc"]; da = rap["Vc"] - rac["Vc"]
    m_out = (rac["R"] >= 16.0) & (rac["R"] <= 27.0)
    dg = float(np.polyfit(np.log(rap["R"][m_out]), np.log(rap["Vc"][m_out]), 1)[0]) - float(np.polyfit(np.log(rac["R"][m_out]), np.log(rac["Vc"][m_out]), 1)[0])
    return tag, nst, np.array([d3[6], d3[8], d3[10]]), np.array([da[4], da[6], da[8], da[10]]), dg

# =============================================================================
# PART II: CHANDRASEKHAR HOMOEOIDAL SOLVER + DEC 2026 MULTI-PROBE FITS
# =============================================================================
_GL_X, _GL_W = leggauss(160)
_S_NODES = 0.5*(34.0 - (-32.0))*_GL_X + 0.5*(34.0 + (-32.0))
_S_W     = 0.5*(34.0 - (-32.0))*_GL_W
_TAU     = np.exp(_S_NODES)
_MU_X, _MU_W = leggauss(24); _MU = 0.5*(_MU_X + 1.0); _MU_W01 = 0.5*_MU_W
_R_X, _R_W   = leggauss(32); _RT = 0.5*(_R_X + 1.0);  _RW = 0.5*_R_W

def homoeoidal_grad_principal(X, Y, Z, rho_fn, p=1.0, q=1.0, vol_preserving=True):
    X = np.atleast_1d(np.asarray(X, dtype=float))
    Y = np.atleast_1d(np.asarray(Y, dtype=float))
    Z = np.atleast_1d(np.asarray(Z, dtype=float))
    if vol_preserving:
        sc = (p*q)**(-1.0/3.0); a1, a2, a3 = sc, p*sc, q*sc; pref = 1.0
    else:
        a1, a2, a3 = 1.0, p, q; pref = p*q
    d1 = a1*a1 + _TAU[None,:]; d2 = a2*a2 + _TAU[None,:]; d3 = a3*a3 + _TAU[None,:]
    Delta = np.sqrt(d1*d2*d3)
    m = np.sqrt(np.maximum((X[:,None]**2)/d1 + (Y[:,None]**2)/d2 + (Z[:,None]**2)/d3, 1e-30))
    common = (2.0*np.pi*G_10*pref) * rho_fn(m) * (_TAU[None,:]/Delta) * _S_W[None,:]
    return X*np.sum(common/d1, axis=1), Y*np.sum(common/d2, axis=1), Z*np.sum(common/d3, axis=1)

def homoeoidal_vc2_oblate(R, rho_fn, q=1.0, vol_preserving=True):
    R = np.atleast_1d(np.asarray(R, dtype=float))
    gX, _, _ = homoeoidal_grad_principal(R, np.zeros_like(R), np.zeros_like(R), rho_fn, p=1.0, q=q, vol_preserving=vol_preserving)
    return R * gX

def spherical_mass_oblate(r_arr, rho_fn, q=1.0, vol_preserving=True):
    r_arr = np.atleast_1d(np.asarray(r_arr, dtype=float))
    fac = (q**(1.0/3.0)) if vol_preserving else 1.0
    ang_fac = fac * np.sqrt(1.0 - _MU**2 + (_MU**2)/(q*q))
    out = np.empty_like(r_arr)
    for i, rmax in enumerate(r_arr):
        mm = (rmax * _RT[:,None]) * ang_fac[None,:]
        out[i] = 4.0*np.pi*(rmax**3) * np.sum((_RT**2) * (rho_fn(mm) @ _MU_W01) * _RW)
    return out

def axisym_multipole_vc2(R_eval, rho_Rz_fn, r_max=400.0, n_r=180, l_max=10):
    r_g = np.geomspace(0.05, r_max, n_r)
    mu_x, mu_w = leggauss(32)
    ls = list(range(0, l_max+1, 2))
    Pl_mu = np.array([eval_legendre(l, mu_x) for l in ls])
    Pl_0  = np.array([eval_legendre(l, 0.0) for l in ls])
    RR = r_g[:,None]*np.sqrt(1.0 - mu_x[None,:]**2)
    ZZ = r_g[:,None]*mu_x[None,:]
    rho_grid = rho_Rz_fn(RR, ZZ)
    rho_l = np.array([0.5*(2*l+1)*(rho_grid @ (mu_w*Pl_mu[il])) for il, l in enumerate(ls)])
    lnr = np.log(r_g); dlnr = np.diff(lnr)
    dPhidr_g = np.zeros(n_r)
    for il, l in enumerate(ls):
        f_in = rho_l[il]*(r_g**(l+3))
        I_in = np.zeros(n_r); I_in[0] = f_in[0]/(l+2.0)
        I_in[1:] = I_in[0] + np.cumsum(0.5*(f_in[:-1]+f_in[1:])*dlnr)
        f_out = rho_l[il]*(r_g**(2-l))
        I_out = np.zeros(n_r)
        I_out[:-1] = np.cumsum((0.5*(f_out[:-1]+f_out[1:])*dlnr)[::-1])[::-1]
        dPhidr_g += Pl_0[il]*(4.0*np.pi*G_10/(2*l+1))*((l+1)*I_in/(r_g**(l+2)) - l*I_out*(r_g**(l-1)))
    return np.interp(R_eval, r_g, r_g*dPhidr_g)

def thin_disk_vc2(R, M_10, Rd):
    R = np.asarray(R, dtype=float); y = np.maximum(R/(2.0*Rd), 1e-8)
    return (2.0*G_10*M_10/Rd)*(y**2)*(i0(y)*k0(y) - i1(y)*k1(y))

def thick_disk_vc2_single(R_val, M_10, Rd, zd):
    if zd <= 1e-6*Rd: return float(thin_disk_vc2(R_val, M_10, Rd))
    x = R_val/Rd; a = zd/Rd; vc2_t = float(thin_disk_vc2(R_val, M_10, Rd))
    zeros = np.concatenate(([0.0], jn_zeros(1, 36)/x))
    terms = [quad(lambda u: a*u*u*j1(u*x)/((1.0+u*u)**1.5*(1.0+a*u)),
                  zeros[k], zeros[k+1], epsabs=1e-11, epsrel=1e-10, limit=80)[0]
             for k in range(len(zeros)-1)]
    s0 = sum(terms[:12]); diff = np.array(terms[12:]); euler = 0.0; fac = 0.5
    for _ in range(min(16, len(diff))):
        euler += fac*diff[0]
        if len(diff) == 1: break
        diff = diff[:-1]+diff[1:]; fac *= 0.5
    return vc2_t - (G_10*M_10/Rd)*x*(s0 + euler)

def thick_disk_vc2(R, M_10, Rd, zd):
    R = np.atleast_1d(np.asarray(R, dtype=float))
    return np.array([thick_disk_vc2_single(float(r), M_10, Rd, zd) for r in R])

def ed_m(r, M, Rd): r = np.asarray(r, dtype=float); return M*(1.0 - (1.0 + r/Rd)*np.exp(-r/Rd))
def hb_v(R, M, rb): R = np.asarray(R, dtype=float); return G_10*M*R/(R+rb)**2
def hb_m(r, M, rb): r = np.asarray(r, dtype=float); return M*(r/(r+rb))**2

def build_baryons():
    return {
        "B2": {
            "vc2": lambda R: hb_v(R,1.55,0.70)+thick_disk_vc2(R,3.65,2.35,0.14)+thick_disk_vc2(R,0.82,18.24,0.52)+thick_disk_vc2(R,0.13,2.57,0.08)+thick_disk_vc2(R,0.007,5.0,0.10),
            "M_enc": lambda r: hb_m(r,1.55,0.70)+ed_m(r,3.65,2.35)+ed_m(r,0.82,18.24)+ed_m(r,0.13,2.57)+ed_m(r,0.007,5.0),
            "M_tot": 6.157,
        },
        "McMillan17": {
            "vc2": lambda R: hb_v(R,0.923,0.50)+thick_disk_vc2(R,3.519,2.50,0.30)+thick_disk_vc2(R,1.049,3.02,0.90)+thick_disk_vc2(R,1.10,7.0,0.085)+thick_disk_vc2(R,0.12,1.5,0.045),
            "M_enc": lambda r: hb_m(r,0.923,0.50)+ed_m(r,3.519,2.50)+ed_m(r,1.049,3.02)+ed_m(r,1.10,7.0)+ed_m(r,0.12,1.5),
            "M_tot": 6.711,
        },
        "Cautun20": {
            "vc2": lambda R: hb_v(R,0.94,0.50)+thick_disk_vc2(R,3.18,2.63,0.30)+thick_disk_vc2(R,0.92,3.80,0.90)+thick_disk_vc2(R,1.10,7.0,0.085)+thick_disk_vc2(R,0.12,1.5,0.045),
            "M_enc": lambda r: hb_m(r,0.94,0.50)+ed_m(r,3.18,2.63)+ed_m(r,0.92,3.80)+ed_m(r,1.10,7.0)+ed_m(r,0.12,1.5),
            "M_tot": 6.260,
        },
        "Khoperskov26": {
            "vc2": lambda R: hb_v(R,1.93,0.70)+thick_disk_vc2(R,2.15,2.11,0.26)+thick_disk_vc2(R,0.45,2.72,0.98)+thick_disk_vc2(R,1.10,7.0,0.085)+thick_disk_vc2(R,0.12,1.5,0.045),
            "M_enc": lambda r: hb_m(r,1.93,0.70)+ed_m(r,2.15,2.11)+ed_m(r,0.45,2.72)+ed_m(r,1.10,7.0)+ed_m(r,0.12,1.5),
            "M_tot": 5.750,
        },
    }

# =============================================================================
# MAIN VERIFICATION RUNNER
# =============================================================================
def _run_map(fn, tasks, max_workers):
    if max_workers <= 1 or len(tasks) <= 1:
        return [fn(t) for t in tasks]
    with ProcessPoolExecutor(max_workers=min(max_workers, len(tasks))) as ex:
        return list(ex.map(fn, tasks))

def run_part1():
    print("=" * 88)
    print("PART I: COUPLED 3D MW-LMC (+ TEST-PARTICLE HALO WAKE + REAL-ORBIT SGR)")
    print("=" * 88)
    t1 = time.time()
    n_workers = int(os.environ.get("VERIFY_WORKERS", str(min(8, os.cpu_count() or 1))))

    # 1.1 Polar-infall compressive tidal force verification
    t_f, r_lmc_L1 = get_mw_lmc_orbit(16.4, 10.84, 1.0, T_gyr=2.0, n_steps=500)
    _,   r_lmc_L2 = get_mw_lmc_orbit(24.4, 24.30, 1.0, T_gyr=2.0, n_steps=500)
    r_mag = np.linalg.norm(r_lmc_L1, axis=1)
    b_deg = np.rad2deg(np.arcsin(r_lmc_L1[:, 2] / r_mag))
    b_crit = float(np.rad2deg(np.arcsin(1.0 / np.sqrt(3.0))))
    phis = np.linspace(0.0, 2.0*np.pi, 180, endpoint=False)
    xs = -25.0*np.cos(phis); ys = 25.0*np.sin(phis); zs = np.zeros_like(xs)
    print(f"1.1 Analytic critical latitude |b_crit| = arcsin(1/sqrt(3)) = {b_crit:.2f} deg")
    aR_peak = 0.0
    for tc in [-1.0, -0.5, -0.25, -0.10, -0.05, 0.0]:
        idx = int(np.argmin(np.abs(t_f - tc)))
        rl = r_lmc_L1[idx]
        alx, aly, _ = hernquist_accel(xs-rl[0], ys-rl[1], zs-rl[2], 16.4, 10.84)
        amwx, amwy, _ = hernquist_accel(-rl[0], -rl[1], -rl[2], 16.4, 10.84)
        aR_mean = float(np.mean((xs*(alx-amwx) + ys*(aly-amwy)) / 25.0))
        if aR_mean < aR_peak: aR_peak = aR_mean
        print(f"    t={t_f[idx]:+5.2f} Gyr | r={r_mag[idx]:5.1f} kpc, b={b_deg[idx]:+6.1f} deg | "
              f"<a_R,tide(25)>_phi = {aR_mean:+7.2f} (km/s)^2/kpc [{'COMPRESSIVE' if aR_mean<0 else 'EXPANSIVE'}]")
    assert aR_peak < -65.0

    # 1.2 Matched-control TEST-PARTICLE dark-halo quadrupole wake (no mutual halo self-gravity)
    halo_seeds = [77, 177, 277, 377, 477, 577, 677, 777]
    h_res = _run_map(_worker_halo_seed, [(hs, r_lmc_L1, r_lmc_L2) for hs in halo_seeds], n_workers)
    v1s = np.array([h["v1"] for h in h_res]); b1s = np.array([h["b1"] for h in h_res]); t1s = np.array([h["Tw1_25"] for h in h_res])
    v2s = np.array([h["v2"] for h in h_res]); b2s = np.array([h["b2"] for h in h_res]); t2s = np.array([h["Tw2_25"] for h in h_res])
    print("1.2 Test-Particle Halo Response (N_halo=24,000, NO halo self-gravity; 8 halo seeds):")
    print("    Brooks+26 (2612.27403) Reflex Calibration [target v_travel(100)=44.0-48.8+/-4.5 km/s, b~-81 deg]:")
    print(f"    L1 Erkal+26  (1.64e11, a=10.84): v_travel(100) = {v1s.mean():.1f}+/-{v1s.std(ddof=1):.1f} km/s (seed 77: {h_res[0]['v1']:.1f}, l={h_res[0]['l1']:5.1f}, b={h_res[0]['b1']:+.1f}) | "
          f"b = {b1s.mean():+.1f}+/-{b1s.std(ddof=1):.1f} deg | |T_wake|*25 = {t1s.mean():.1f}+/-{t1s.std(ddof=1):.1f} (seed 77: {h_res[0]['Tw1_25']:.1f}) (km/s)^2/kpc")
    print(f"    L2 Brooks+26 (2.44e11, a=24.30): v_travel(100) = {v2s.mean():.1f}+/-{v2s.std(ddof=1):.1f} km/s (seed 77: {h_res[0]['v2']:.1f}, l={h_res[0]['l2']:5.1f}, b={h_res[0]['b2']:+.1f}) | "
          f"b = {b2s.mean():+.1f}+/-{b2s.std(ddof=1):.1f} deg | |T_wake|*25 = {t2s.mean():.1f}+/-{t2s.std(ddof=1):.1f} (seed 77: {h_res[0]['Tw2_25']:.1f}) (km/s)^2/kpc")
    assert 38.0 < v1s.mean() < 52.0 and 38.0 < v2s.mean() < 52.0 and b1s.mean() < -75.0 and b2s.mean() < -75.0

    # 1.3 Real Sgr orbit crossings
    r_sgr = get_sgr_orbit(r_lmc_L1, 16.4, 10.84, T_gyr=2.0, n_steps=500)
    z_sgr = r_sgr[:, 2]; R_sgr = np.sqrt(r_sgr[:, 0]**2 + r_sgr[:, 1]**2)
    cross_idx = np.where(np.diff(np.sign(z_sgr)) != 0)[0]
    print("1.3 Real-Orbit Sagittarius Disk Crossings (t [Gyr], R [kpc], phi_AC [deg]):")
    for ci in cross_idx:
        phi_c = float(np.rad2deg(np.arctan2(r_sgr[ci, 1], -r_sgr[ci, 0])))
        print(f"    t={t_f[ci]:+.3f} Gyr | R={R_sgr[ci]:5.1f} kpc | phi_AC={phi_c:+5.0f} deg")

    # 1.4 & 1.5 Independent 8-seed (disk_seed, halo_seed) ensemble (N=180,000 per disk)
    disk_seeds = [42, 101, 202, 303, 404, 505, 606, 707]
    d_tasks = [(disk_seeds[i], halo_seeds[i], r_lmc_L1, r_lmc_L2, h_res[i]["Tw1"], h_res[i]["Tw2"], r_sgr)
               for i in range(len(disk_seeds))]
    d_res = _run_map(_worker_disk_seed, d_tasks, n_workers)

    med_dEs = np.array([d["med_dE"] for d in d_res])
    null_rmss = np.array([d["null_rms"] for d in d_res])
    neff_ac_mean = np.mean([d["neff_ac"] for d in d_res], axis=0)
    neff_360_mean = np.mean([d["neff_360"] for d in d_res], axis=0)
    print(f"1.4 Equilibrium Disk Ensemble (8 independent seeds x N=180k, R0 in [5,45] kpc):")
    print(f"    median |dE/E| = {med_dEs.mean():.2e} +/- {med_dEs.std(ddof=1):.2e} (seed 42: {med_dEs[0]:.2e})")
    print(f"    M=0 2-Gyr Jeans null RMS = {null_rmss.mean():.2f} +/- {null_rmss.std(ddof=1):.2f} km/s (seed 42: {null_rmss[0]:.2f})")
    print(f"    Effective N_eff at R~(17,20,23,26) kpc: 360=({neff_360_mean[0]:.0f},{neff_360_mean[1]:.0f},{neff_360_mean[2]:.0f},{neff_360_mean[3]:.0f}) | "
          f"AC wedge=({neff_ac_mean[0]:.0f},{neff_ac_mean[1]:.0f},{neff_ac_mean[2]:.0f},{neff_ac_mean[3]:.0f})")
    assert np.max(med_dEs) < 5e-5 and np.max(null_rmss) < 1.5

    case_order = [
        "L1 Erkal+26 (1.64e11, reflex+tidal)",
        "L1 Erkal+26 + Test-Particle Halo Wake",
        "L2 Brooks+26 (2.44e11) + Test-Particle Wake",
        "Cold Cepheid Disk (sig_R0=18), L1",
        "Real-Orbit Sgr ONLY (M_init=1.0e10)",
        "Real-Orbit Sgr ONLY (M_init=2.0e10)",
        "Real-Orbit Sgr ONLY (M_init=3.0e10)",
        "L1 + Test-Particle Wake + Real-Orbit Sgr(2e10)",
    ]
    n_s = len(disk_seeds)
    print(f"1.5 Matched-Control Jeans Bias — {n_s}-Seed Independent (Disk, Halo) Ensemble (mean +/- 1-realization SD [SEM = SD/sqrt({n_s})]):")
    print("    Case                                           | dVc_360(20, 23, 26) [km/s]                    | dVc_AC(17, 20, 23, 26) [km/s]                                | d_gam_AC (SD) [min,max]       | <z>_AC(26) | <vR>_AC(23)")
    for lbl in case_order:
        d3 = np.array([d["cases"][lbl]["d360"] for d in d_res])
        da = np.array([d["cases"][lbl]["dac"]  for d in d_res])
        dg = np.array([d["cases"][lbl]["dgam"] for d in d_res])
        mz = np.array([d["cases"][lbl]["mz26"] for d in d_res])
        vr = np.array([d["cases"][lbl]["mvR23"] for d in d_res])
        m3, s3 = d3.mean(axis=0), d3.std(axis=0, ddof=1)
        ma, sa = da.mean(axis=0), da.std(axis=0, ddof=1)
        mg, sg = dg.mean(), dg.std(ddof=1)
        print(f"    {lbl:46s} | {m3[0]:+5.2f}+/-{s3[0]:.2f}, {m3[1]:+5.2f}+/-{s3[1]:.2f}, {m3[2]:+5.2f}+/-{s3[2]:.2f} | "
              f"{ma[0]:+5.2f}+/-{sa[0]:.2f}, {ma[1]:+5.2f}+/-{sa[1]:.2f}, {ma[2]:+5.2f}+/-{sa[2]:.2f}, {ma[3]:+5.2f}+/-{sa[3]:.2f} | "
              f"{mg:+.3f}+/-{sg:.3f} [{dg.min():+.3f},{dg.max():+.3f}] | {mz.mean():+.2f}+/-{mz.std(ddof=1):.2f} | {vr.mean():+5.1f}+/-{vr.std(ddof=1):.1f}")
        print(f"      -> dVc_AC(26) range=[{da[:,3].min():+.2f}, {da[:,3].max():+.2f}], SEM=+/-{sa[3]/np.sqrt(n_s):.2f} km/s | "
              f"seed42 ref: dVc_AC(26)={da[0,3]:+.2f}, d_gam_AC={dg[0]:+.3f}")
        if lbl.startswith("L1 Erkal+26 ("):
            assert np.all(da[:, 3] > 5.0) and np.all(dg > 0.03)
            lag_mean = np.mean([d["L1_lag"] for d in d_res], axis=0)
            sec23_m = np.mean([d["L1_sec23"] for d in d_res], axis=0)
            sec26_m = np.mean([d["L1_sec26"] for d in d_res], axis=0)
            print("      -> L1 Lagrangian compression (8-seed mean vs M=0 control):")
            for (r1, r2), row in zip([(14.5,16.0),(19.0,20.5),(22.0,23.5),(25.0,26.5)], lag_mean):
                print(f"         R={r1:4.1f}-{r2:4.1f}: d<R>={row[0]:+.3f} kpc, d<Lz>/R={row[1]:+.2f} km/s, Eulerian d<vphi>={row[2]:+.2f} km/s")
            print(f"      -> L1 8-sector range: 8-seed mean dVc(22.7)=[{sec23_m.min():+.2f}, {sec23_m.max():+.2f}], dVc(25.7)=[{sec26_m.min():+.2f}, {sec26_m.max():+.2f}] km/s "
                  f"(seed42: [{d_res[0]['L1_sec23'].min():+.2f},{d_res[0]['L1_sec23'].max():+.2f}], [{d_res[0]['L1_sec26'].min():+.2f},{d_res[0]['L1_sec26'].max():+.2f}])")
            assert sec23_m.min() > 2.0 and sec26_m.min() > 4.0
        elif lbl == "L1 Erkal+26 + Test-Particle Halo Wake":
            assert np.all(da[:, 3] > 5.0) and np.all(dg > 0.02)
        elif lbl == "Real-Orbit Sgr ONLY (M_init=2.0e10)":
            assert np.all(da[:, 3] < -2.0) and np.all(dg < -0.05)
        elif lbl == "L1 + Test-Particle Wake + Real-Orbit Sgr(2e10)":
            assert abs(ma[3]) < 3.0 and np.all(dg < 0.0) and mg < -0.05

    # 1.6 Error-budget decomposition: halo-seed-only scatter on fixed disk (seed=42)
    x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, w0_42, _ = generate_eq_disk(N_orb=36000, n_snaps=5, seed=42)
    xc_42, yc_42, zc_42, vxc_42, vyc_42, vzc_42 = evolve_disk(x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, M_lmc=0.0, T_gyr=2.0, n_steps=500)
    bin_edges = np.arange(10.0, 29.0, 1.5)
    c360_42 = eval_jeans(xc_42, yc_42, zc_42, vxc_42, vyc_42, vzc_42, w0_42, bin_edges, phi_c=None)
    cac_42  = eval_jeans(xc_42, yc_42, zc_42, vxc_42, vyc_42, vzc_42, w0_42, bin_edges, phi_c=0.0)
    m_out42 = (cac_42["R"] >= 16.0) & (cac_42["R"] <= 27.0)
    gam_c42 = float(np.polyfit(np.log(cac_42["R"][m_out42]), np.log(cac_42["Vc"][m_out42]), 1)[0])
    h_fixed_tasks = [(h["hseed"], h["Tw1"], x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, w0_42,
                      c360_42["Vc"], cac_42["Vc"], gam_c42, r_lmc_L1) for h in h_res]
    h_fixed_res = _run_map(_worker_halo_only_on_fixed_disk, h_fixed_tasks, n_workers)
    hf_d3 = np.array([x[1] for x in h_fixed_res]); hf_da = np.array([x[2] for x in h_fixed_res]); hf_dg = np.array([x[3] for x in h_fixed_res])
    print("1.6 Error-Budget Decomposition — Halo-Seed-Only Scatter on Fixed Disk (seed=42, 8 halo seeds, L1 + Test-Particle Wake):")
    print(f"    Halo-seed-only SD: dVc_360(20,23,26) = ({hf_d3[:,0].std(ddof=1):.2f}, {hf_d3[:,1].std(ddof=1):.2f}, {hf_d3[:,2].std(ddof=1):.2f}) km/s | "
          f"dVc_AC(17,20,23,26) = ({hf_da[:,0].std(ddof=1):.2f}, {hf_da[:,1].std(ddof=1):.2f}, {hf_da[:,2].std(ddof=1):.2f}, {hf_da[:,3].std(ddof=1):.2f}) km/s | "
          f"d_gam_AC SD = {hf_dg.std(ddof=1):.4f}")

    # 1.7 Honest Timestep Convergence Audit (BOTH 60k subset and full 180k disk, dt = 8, 4, 2, 1 Myr)
    print("1.7 Timestep Convergence Audit (L1 no-wake, seed=42):")
    sub = slice(0, 60000)
    dt_tasks = [
        ("60k",  250, x0_42[sub], y0_42[sub], z0_42[sub], vx0_42[sub], vy0_42[sub], vz0_42[sub], w0_42[sub]),
        ("60k",  500, x0_42[sub], y0_42[sub], z0_42[sub], vx0_42[sub], vy0_42[sub], vz0_42[sub], w0_42[sub]),
        ("60k", 1000, x0_42[sub], y0_42[sub], z0_42[sub], vx0_42[sub], vy0_42[sub], vz0_42[sub], w0_42[sub]),
        ("180k", 250, x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, w0_42),
        ("180k", 500, x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, w0_42),
        ("180k",1000, x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, w0_42),
        ("180k",2000, x0_42, y0_42, z0_42, vx0_42, vy0_42, vz0_42, w0_42),
    ]
    dt_res = _run_map(_worker_dt_run, dt_tasks, n_workers)
    dt_map = {(tag, nst): (d3, da, dg) for tag, nst, d3, da, dg in dt_res}
    print("    [A] 60k subset (reproducing #11810 Sec. 1.7):")
    for nst in [250, 500, 1000]:
        d3, da, dg = dt_map[("60k", nst)]
        print(f"        dt={2000/nst:4.1f} Myr | dVc_360(20,23,26)=({d3[0]:+.2f},{d3[1]:+.2f},{d3[2]:+.2f}) | dVc_AC(20,23,26)=({da[1]:+.2f},{da[2]:+.2f},{da[3]:+.2f}) km/s | dgam={dg:+.4f}")
    max_60k_360 = float(np.max(np.abs(dt_map[("60k", 1000)][0] - dt_map[("60k", 500)][0])))
    max_60k_ac  = float(np.max(np.abs(dt_map[("60k", 1000)][1][1:] - dt_map[("60k", 500)][1][1:])))
    print(f"        -> 60k max |dt=4 - dt=2|: 360 = {max_60k_360:.2f} km/s, AC(20-26) = {max_60k_ac:.2f} km/s (bin-edge jitter in low-N_eff wedge)")

    print("    [B] Full 180k disk (dt = 8, 4, 2, 1 Myr):")
    for nst in [250, 500, 1000, 2000]:
        d3, da, dg = dt_map[("180k", nst)]
        print(f"        dt={2000/nst:4.1f} Myr | dVc_360(20,23,26)=({d3[0]:+.2f},{d3[1]:+.2f},{d3[2]:+.2f}) | dVc_AC(17,20,23,26)=({da[0]:+.2f},{da[1]:+.2f},{da[2]:+.2f},{da[3]:+.2f}) km/s | dgam={dg:+.4f}")
    max_180_42_360 = float(np.max(np.abs(dt_map[("180k", 1000)][0] - dt_map[("180k", 500)][0])))
    max_180_42_ac  = float(np.max(np.abs(dt_map[("180k", 1000)][1] - dt_map[("180k", 500)][1])))
    max_180_21_360 = float(np.max(np.abs(dt_map[("180k", 2000)][0] - dt_map[("180k", 1000)][0])))
    max_180_21_ac  = float(np.max(np.abs(dt_map[("180k", 2000)][1] - dt_map[("180k", 1000)][1])))
    print(f"        -> 180k max |dt=4 - dt=2|: 360 = {max_180_42_360:.2f} km/s, AC = {max_180_42_ac:.2f} km/s")
    print(f"        -> 180k max |dt=2 - dt=1|: 360 = {max_180_21_360:.2f} km/s, AC = {max_180_21_ac:.2f} km/s")
    assert max_180_42_360 < 0.15 and max_180_42_ac < 0.35 and max_180_21_360 < 0.10 and max_180_21_ac < 0.35
    print(f"  [Part I completed in {time.time()-t1:.1f}s using {n_workers} worker(s)]")


def run_part2():
    print("\n" + "=" * 88)
    print("PART II: CHANDRASEKHAR HOMOEOIDAL NON-SPHERICAL HALOS & DEC 2026 MULTI-PROBE FITS")
    print("=" * 88)
    t2 = time.time()
    BMS = build_baryons()

    # 2.1 High-precision benchmarks (<1e-10 spherical & oblate BT Eq. 2.132; <5e-4 multipole Poisson)
    r200_8, rs_8, Ms_8, rhos_8 = _setup_nfw(80.0, 12.0)
    rf_8 = lambda m: rhos_8 / ((m/rs_8)*(1.0 + m/rs_8)**2)
    Rs_bm = np.array([2.0, 8.2, 16.0, 20.0, 26.5, 50.0, 100.0])
    vc_hom_sph = np.sqrt(homoeoidal_vc2_oblate(Rs_bm, rf_8, q=1.0, vol_preserving=True))
    vc_ana_sph = np.sqrt(G_10 * Ms_8 * (np.log(1.0 + Rs_bm/rs_8) - (Rs_bm/rs_8)/(1.0 + Rs_bm/rs_8)) / Rs_bm)
    err_sph = float(np.max(np.abs(vc_hom_sph - vc_ana_sph) / vc_ana_sph))

    q_bm = 0.60
    vc_hom_ob = np.sqrt(homoeoidal_vc2_oblate(Rs_bm, rf_8, q=q_bm, vol_preserving=True))
    vc_bt_ob = np.array([
        np.sqrt(4.0*np.pi*G_10*q_bm*quad(
            lambda th: rf_8((q_bm**(1/3))*Rv*np.sin(th))*(Rv*np.sin(th))**2*(Rv*np.cos(th))/np.sqrt(Rv**2-(1-q_bm**2)*(Rv*np.sin(th))**2),
            0.0, 0.5*np.pi, epsabs=1e-14, epsrel=1e-13)[0])
        for Rv in Rs_bm
    ])
    err_ob = float(np.max(np.abs(vc_hom_ob - vc_bt_ob) / vc_bt_ob))

    R_chk = np.array([8.178, 19.0, 20.0, 26.5])
    vc2_mul06 = axisym_multipole_vc2(R_chk, lambda R, Z: rf_8((0.60**(1/3))*np.sqrt(R**2 + Z**2/0.60**2)), l_max=10)
    vc2_h06   = homoeoidal_vc2_oblate(R_chk, rf_8, q=0.60, vol_preserving=True)
    err_mul = float(np.max(np.abs(np.sqrt(vc2_mul06) - np.sqrt(vc2_h06)) / np.sqrt(vc2_h06)))
    print(f"2.1 Benchmarks: Spherical q=1 rel err = {err_sph:.2e} (<1e-10), Oblate BT q=0.6 rel err = {err_ob:.2e} (<1e-10), Multipole rel err = {err_mul:.2e}")
    assert err_sph < 1e-10 and err_ob < 1e-10 and err_mul < 5e-4

    # 2.2 Constant flattening sweep (both volume-preserving & fixed-major-axis conventions)
    vb2_chk = BMS["B2"]["vc2"](R_chk)
    print("2.2 Constant Flattening Sweep (NFW M200_DM=8e11, c200=12 + B2 baryons):")
    gams_vp = []
    for vp_flag, tag in [(True, "vol-pres"), (False, "fix-maj ")]:
        for qz in [0.40, 0.60, 0.83, 1.00, 1.20, 1.60]:
            rf_q = (lambda m, qz=qz: (rhos_8/(1.0 if vp_flag else qz)) / ((m/rs_8)*(1.0 + m/rs_8)**2))
            vc2_d = homoeoidal_vc2_oblate(R_chk, rf_q, q=qz, vol_preserving=vp_flag)
            vt = np.sqrt(vc2_d + vb2_chk)
            gam = float(np.log(vt[3]/vt[1])/np.log(26.5/19.0))
            if vp_flag: gams_vp.append(gam)
            rho0 = float(rf_q(8.178*(qz**(1/3) if vp_flag else 1.0))) * MSUN10_KPC3_TO_GEV_CM3
            if vp_flag or qz in (0.60, 0.83, 1.00, 1.20):
                print(f"    q_z={qz:4.2f} ({tag}) | Vc(20)={vt[2]:6.2f}, Vc(26.5)={vt[3]:6.2f} | gamma={gam:+.4f} | rho_DM(R0)={rho0:.3f} GeV/cm^3")
    assert (max(gams_vp) - min(gams_vp)) < 0.03

    # 2.3 Radially-varying flattening q(r) bounds
    print("2.3 Radially-Varying Flattening q(r) Bounds (mass-conserving fixed-major-axis):")
    dgam_list = []; gam_sph_ref = None
    for lbl, qin, qout, rq in [
        ("Spherical control (1.0 -> 1.0)",                  1.00, 1.00, 15.0),
        ("Stream-favored prolate->oblate (1.20 -> 0.70)",   1.20, 0.70, 18.0),
        ("Max-steepening oblate->spherical (0.50 -> 1.00)", 0.50, 1.00, 15.0),
        ("Max-steepening oblate->prolate (0.50 -> 1.40)",   0.50, 1.40, 18.0),
        ("Inner dark-disk -> spherical outer (0.30 -> 1.0)",0.30, 1.00, 14.0),
    ]:
        def rho_fma(R, Z, qin=qin, qout=qout, rq=rq):
            r = np.sqrt(R*R + Z*Z + 1e-12)
            qr = (qin + qout*(r/rq)**2)/(1.0 + (r/rq)**2)
            return rf_8(np.sqrt(R*R + Z*Z/(qr*qr))) / qr
        vt = np.sqrt(np.maximum(axisym_multipole_vc2(R_chk, rho_fma) + vb2_chk, 1.0))
        gam = float(np.log(vt[3]/vt[1])/np.log(26.5/19.0))
        if gam_sph_ref is None: gam_sph_ref = gam
        dgam_list.append(gam - gam_sph_ref)
        print(f"    {lbl:50s} | Vc(8.2)={vt[0]:5.1f}, Vc(20)={vt[2]:5.1f}, Vc(26.5)={vt[3]:5.1f} | gamma={gam:+.4f} (d_gam={gam-gam_sph_ref:+.4f})")
    assert min(dgam_list) > -0.06 and max(dgam_list) < 0.04

    # 2.4 Published tilted triaxial stream halos in the Galactic plane
    def lb_vec(l_d, b_d):
        l, b = np.deg2rad(l_d), np.deg2rad(b_d)
        return np.array([np.cos(b)*np.cos(l), np.cos(b)*np.sin(l), np.sin(b)])
    u_s = lb_vec(10.1, 44.95); u_l = lb_vec(220.6, 40.6)
    u_lo = u_l - np.dot(u_l, u_s)*u_s; u_lo /= np.linalg.norm(u_lo)
    R_E26 = np.vstack([np.cross(u_lo, u_s), u_lo, u_s])

    def make_zhao(rs, gam, bet, alp, rt, M30_10):
        un = lambda m: ((np.maximum(m, 1e-4)/rs)**(-gam))*((1.0+(np.maximum(m,1e-4)/rs)**alp)**((gam-bet)/alp))*np.exp(-(m/rt)**2)
        I30, _ = quad(lambda s: 4.0*np.pi*s*s*un(s), 0.0, 30.0, epsrel=1e-10)
        return lambda m: (M30_10 / I30) * un(m)

    rho_E26 = make_zhao(37.5, 1.37, 2.13, 0.70, 250.0, 30.0*(180.0**2)/G_10)
    rho_V21_u = make_zhao(7.8, 1.20, 2.44, 2.48, 250.0, 20.3)
    m30_v21_sph = float(spherical_mass_oblate([30.0], rho_V21_u, q=0.614)[0])
    rho_V21 = make_zhao(7.8, 1.20, 2.44, 2.48, 250.0, 20.3 * (20.3 / m30_v21_sph))
    def e26_bar_vc2(R):
        R = np.asarray(R, dtype=float)
        return G_10*1.2/np.maximum(R, 0.5) + thick_disk_vc2(R, 5.0, 3.0, 0.40)

    print("2.4 Published Tilted Triaxial Stream Halos Evaluated in the Galactic Plane (z=0):")
    phis_d = np.linspace(-180.0, 180.0, 73)[:-1]
    ph_r = np.deg2rad(phis_d); i_ac = int(np.argmin(np.abs(phis_d)))
    vc_e26_20 = None; az_e26_20 = None
    for Rv in [16.0, 20.0, 25.0]:
        xg = -Rv*np.cos(ph_r); yg = Rv*np.sin(ph_r); zg = np.zeros_like(xg)
        pts = R_E26 @ np.vstack([xg, yg, zg])
        gX, gY, gZ = homoeoidal_grad_principal(pts[0], pts[1], pts[2], rho_E26, p=1.20, q=0.458, vol_preserving=True)
        g_gc = R_E26.T @ np.vstack([gX, gY, gZ])
        dPhidR = (xg*g_gc[0] + yg*g_gc[1]) / Rv
        vc_phi = np.sqrt(Rv*dPhidR + float(e26_bar_vc2(np.array([Rv]))[0]))
        az_max = float(np.max(np.abs(g_gc[2])))
        if Rv == 20.0: vc_e26_20 = float(vc_phi[i_ac]); az_e26_20 = az_max
        print(f"    Erkal+26 (c/a=0.38, b_s=45 deg) R={Rv:4.1f}: Vc_mean={vc_phi.mean():6.2f}, AC={vc_phi[i_ac]:6.2f} "
              f"(m=2 amp +/-{0.5*(vc_phi.max()-vc_phi.min()):.2f} km/s) | max |a_z(z=0)|={az_max:5.1f} (km/s)^2/kpc")
    R_sl = np.array([19.0, 26.5]); vb2_sl = e26_bar_vc2(R_sl)
    pts_ac = R_E26 @ np.vstack([-R_sl, np.zeros(2), np.zeros(2)])
    gX, gY, gZ = homoeoidal_grad_principal(pts_ac[0], pts_ac[1], pts_ac[2], rho_E26, p=1.20, q=0.458)
    g_gc = R_E26.T @ np.vstack([gX, gY, gZ])
    vc_e26_sl = np.sqrt(R_sl*(-g_gc[0]) + vb2_sl)
    gam_e26 = float(np.log(vc_e26_sl[1]/vc_e26_sl[0])/np.log(26.5/19.0))
    R_v21 = np.array([16.0, 19.0, 20.0, 25.0, 26.5])
    vc_v21_arr = np.sqrt(homoeoidal_vc2_oblate(R_v21, rho_V21, q=0.614) + e26_bar_vc2(R_v21))
    gam_v21 = float(np.log(vc_v21_arr[4]/vc_v21_arr[1])/np.log(26.5/19.0))
    print(f"    Erkal+26 AC gamma(19-26.5) = {gam_e26:+.4f} | Tension vs DR4 Cepheids(20): {(217.9-vc_e26_20)/2.8:.1f} sigma, vs Dillamore(20): {(214.9-vc_e26_20)/3.5:.1f} sigma")
    print(f"    Vasiliev+21 (q_in=0.614, r_q=57.6): Vc(16,20,25)=({vc_v21_arr[0]:.1f},{vc_v21_arr[2]:.1f},{vc_v21_arr[3]:.1f}), gamma={gam_v21:+.4f}, a_z(z=0)=0")
    assert az_e26_20 > 400.0 and vc_e26_20 < 205.0

    # 2.5 Off-plane vertical gradient diagnostic (R=11, z=1.5 kpc)
    print("2.5 Off-plane Halo Gradients at (R=11 kpc, z=1.5 kpc) vs q_z (NFW M200=8e11, c=12):")
    for qz in [0.40, 0.60, 0.83, 1.00, 1.20]:
        gR0, _, _ = homoeoidal_grad_principal([11.0],[0.0],[0.0], rf_8, q=qz)
        gRz, _, gZz = homoeoidal_grad_principal([11.0],[0.0],[1.5], rf_8, q=qz)
        print(f"    q_z={qz:4.2f}: dv_c,DM(0->1.5 kpc) = {np.sqrt(11*gRz[0])-np.sqrt(11*gR0[0]):+5.2f} km/s | |a_z,DM(11,1.5)| = {abs(gZz[0]):5.1f} (km/s)^2/kpc")

    # 2.6 Monari+26 Cubic B-spline decomposition & covariance construction
    MONARI_R = np.array([8.0, 10.5, 13.0, 16.0, 19.0, 20.0, 22.0])
    MONARI_V = np.array([230.9, 223.0, 231.0, 223.5, 216.5, 217.9, 222.5])
    MONARI_E = np.array([1.10, 1.25, 1.20, 1.45, 2.95, 2.80, 4.95])
    KNOTS_M  = np.array([10.5, 13.0, 16.0, 19.0])
    def monari_B(R, rj, h=0.12):
        u = np.abs(np.log(R/rj))/h
        return np.where(u<1.0, 1.0-1.5*u**2+0.75*u**3, np.where(u<2.0, 0.25*(2.0-u)**3, 0.0))
    B_m = np.array([[monari_B(R, rj) for rj in KNOTS_M] for R in MONARI_R])
    J_spl = (6900.0 / (2.0 * MONARI_V[:, None])) * B_m
    A_MED_M = np.array([-0.30, +0.44, +0.09, -0.37])
    Vc_sm = np.sqrt(MONARI_V**2 - 6900.0*(B_m @ A_MED_M))
    print("2.6 Monari+26 Cubic B-Spline Local-Wiggle Decomposition:")
    print("    R [kpc]  :", np.round(MONARI_R, 1))
    print("    Vc_total :", np.round(MONARI_V, 1))
    print("    dVc_spl  :", np.round(MONARI_V - Vc_sm, 2))
    print("    Vc_smooth:", np.round(Vc_sm, 1))

    R_d = np.concatenate([MONARI_R, [20.0]])
    V_d = np.concatenate([MONARI_V, [214.9]])
    E_d = np.concatenate([MONARI_E, [3.50]])
    dR_m = MONARI_R[:,None] - MONARI_R[None,:]
    C_old = np.diag(E_d**2); C_old[:7,:7] += (3.0**2)*np.exp(-0.5*(dR_m/2.5)**2)
    C_spl = np.diag(E_d**2); C_spl[:7,:7] += (0.35**2)*(J_spl @ J_spl.T) + (1.2**2)*np.ones((7,7))
    C_spl_s8 = C_spl.copy(); C_spl_s8[0, 0] += 3.5**2

    HALO_BASE = [("Koposov+23", 32.4, 2.85, 0.09, 0.09), ("Vasiliev+21", 100.0, 5.60, 0.40, 0.40), ("Shen+22", 100.0, 6.90, 1.15, 1.11)]
    r_unique = np.array([8.0, 10.5, 13.0, 16.0, 19.0, 20.0, 22.0, 26.5])
    BM_PRE = {}
    for bn, bm in BMS.items():
        v_map = {float(r): float(v) for r, v in zip(r_unique, bm["vc2"](r_unique))}
        BM_PRE[bn] = {
            "vc2_d": np.array([v_map[float(r)] for r in R_d]),
            "vc2_19": v_map[19.0], "vc2_265": v_map[26.5],
            "M_enc": bm["M_enc"], "M_tot": bm["M_tot"],
        }

    def eval_prof_fast(prof, R_rc, r_halo, theta, bpre, q_h=1.0):
        rho_200 = 200.0*RHO_CR_PLANCK*1e-10
        if prof == "NFW":
            M200 = 10**theta[0]; c200 = 10**theta[1]
            r200 = (M200/(4*np.pi/3*rho_200))**(1/3); rs = r200/c200
            Ms = M200/(np.log(1+c200)-c200/(1+c200)); rhos = Ms/(4*np.pi*rs**3)
            rf = lambda m: rhos/((m/rs)*(1+m/rs)**2); ce = c200
        elif prof == "cNFW":
            f_b = 0.157; M200_d = 10**theta[0]; c200 = 10**theta[1]
            r200_d = (M200_d/(4*np.pi/3*rho_200))**(1/3); rs = r200_d/c200; fc = np.log(1+c200)-c200/(1+c200)
            def mdm(s):
                u = np.maximum(s, 1e-4)/rs; mt = (M200_d/fc)*(np.log(1+u)-u/(1+u))
                return (1-f_b)*mt*(0.45 + 0.38*(bpre["M_enc"](s)/np.maximum(f_b*mt, 1e-12) + 1.16)**0.53)
            rf = lambda m: np.maximum((mdm(m*1.001)-mdm(m*0.999))/(0.002*m*4*np.pi*m*m), 1e-20)
            r200 = brentq(lambda rv: float(mdm(rv)+bpre["M_enc"](rv)) - 4*np.pi/3*rho_200*rv**3, 30.0, 500.0)
            M200 = float(mdm(r200)); ce = c200
        elif prof == "Einasto":
            M200 = 10**theta[0]; cm2 = 10**theta[1]; alp = 10**theta[2]
            r200 = (M200/(4*np.pi/3*rho_200))**(1/3); rm2 = r200/cm2; a = 3.0/alp
            P200 = gammainc(a, (2/alp)*(cm2**alp))
            if P200 <= 1e-20: return None
            lrm2 = np.log(M200)-np.log(P200)-np.log(4*np.pi)-3*np.log(rm2)-(3/alp)*np.log(alp/2)-(2/alp)-gammaln(a)+np.log(alp)
            rf = lambda m: np.exp(np.clip(lrm2 - (2/alp)*((m/rm2)**alp - 1.0), -250.0, 250.0)); ce = cm2
        elif prof == "Burkert":
            rho0 = 10**theta[0]; rb = 10**theta[1]
            rf = lambda m: rho0/((1+m/rb)*(1+(m/rb)**2))
            mb = lambda rv: np.pi*rho0*(rb**3)*(np.log(1+(rv/rb)**2)+2*np.log(1+rv/rb)-2*np.arctan(rv/rb))
            r200 = brentq(lambda rv: float(mb(rv)) - 4*np.pi/3*rho_200*rv**3, 15.0, 700.0)
            M200 = float(mb(r200)); ce = r200/rb
        R_all = np.concatenate([R_rc, [19.0, 26.5]])
        if abs(q_h - 1.0) < 1e-6:
            if prof == "NFW":
                u = R_all/rs; M_all = Ms*(np.log(1+u)-u/(1+u))
                M_h = Ms*(np.log(1+r_halo/rs)-(r_halo/rs)/(1+r_halo/rs)) if len(r_halo)>0 else np.array([])
            elif prof == "cNFW":
                M_all = mdm(R_all); M_h = mdm(r_halo) if len(r_halo)>0 else np.array([])
            elif prof == "Einasto":
                M_all = M200*gammainc(a, (2/alp)*(R_all/rm2)**alp)/P200
                M_h = M200*gammainc(a, (2/alp)*(r_halo/rm2)**alp)/P200 if len(r_halo)>0 else np.array([])
            elif prof == "Burkert":
                M_all = mb(R_all); M_h = mb(r_halo) if len(r_halo)>0 else np.array([])
            vc2_all = G_10 * M_all / R_all
        else:
            vc2_all = homoeoidal_vc2_oblate(R_all, rf, q=q_h)
            M_h = spherical_mass_oblate(r_halo, rf, q=q_h) if len(r_halo)>0 else np.array([])
        vc19 = np.sqrt(max(vc2_all[-2] + bpre["vc2_19"], 1.0))
        vc26 = np.sqrt(max(vc2_all[-1] + bpre["vc2_265"], 1.0))
        rho0_loc = float(rf(8.178*(q_h**(1/3)))) * MSUN10_KPC3_TO_GEV_CM3
        return vc2_all[:-2], M_h, (M200+bpre["M_tot"])/10.0, ce, rho0_loc, float(np.log(vc26/vc19)/np.log(26.5/19.0))

    specs = {"NFW":([1.90,1.10],[(1.2,2.5),(0.5,1.6)]), "cNFW":([1.95,1.00],[(1.2,2.5),(0.5,1.5)]),
             "Einasto":([1.90,1.10,-0.70],[(1.2,2.5),(0.5,1.6),(-0.95,0.30)]), "Burkert":([-2.2,1.15],[(-4.0,-0.8),(0.5,2.0)])}

    def run_fit(prof, bn, C_use, hlist, M200_priors=None, rho0_prior=None, q_mode="fixed_1.0", get_err=False):
        bpre = BM_PRE[bn]; cf = cho_factor(C_use, lower=True)
        r_h = np.array([x[1] for x in hlist], dtype=float)
        M_obs = np.array([x[2]*10.0 for x in hlist], dtype=float)
        ep = np.array([x[3]*10.0 for x in hlist], dtype=float)
        em = np.array([x[4]*10.0 for x in hlist], dtype=float)
        Mbar_h = bpre["M_enc"](r_h) if len(r_h)>0 else np.array([])
        p0, bnds = list(specs[prof][0]), list(specs[prof][1])
        free_q = q_mode in ("free", "palau_prior")
        if free_q: p0.append(0.83); bnds.append((0.45, 1.45))
        def obj(par):
            for v,(lo,hi) in zip(par, bnds):
                if v<lo or v>hi: return 1e9
            qh = par[-1] if free_q else float(q_mode.split("_")[1])
            th = par[:-1] if free_q else par
            res = eval_prof_fast(prof, R_d, r_h, th, bpre, q_h=qh)
            if res is None: return 1e9
            vc2_dm, M_dm_h, M200, _, rho0_l, _ = res
            dv = np.sqrt(np.maximum(vc2_dm + bpre["vc2_d"], 1.0)) - V_d
            c2 = float(dv @ cho_solve(cf, dv))
            for i in range(len(r_h)):
                mt = M_dm_h[i] + Mbar_h[i]; s = ep[i] if mt >= M_obs[i] else em[i]
                c2 += ((mt - M_obs[i])/s)**2
            if M200_priors:
                for mo, so in M200_priors: c2 += ((M200 - mo)/so)**2
            if rho0_prior:
                c2 += ((rho0_l - rho0_prior[0])/rho0_prior[1])**2
            if q_mode == "palau_prior":
                c2 += ((qh - 0.83)/0.055)**2
            return c2
        opt = minimize(obj, p0, method="Nelder-Mead", options={"maxiter": 1400, "xatol": 1e-4, "fatol": 1e-4})
        qh = opt.x[-1] if free_q else float(q_mode.split("_")[1])
        th = opt.x[:-1] if free_q else opt.x
        _, _, M200, ce, rho0_l, gam = eval_prof_fast(prof, R_d, r_h, th, bpre, q_h=qh)
        n_obs = len(R_d) + len(r_h) + (len(M200_priors) if M200_priors else 0) + (1 if rho0_prior else 0) + (1 if q_mode=="palau_prior" else 0)
        dof = max(n_obs - len(p0), 1)
        out = {"chi2": float(opt.fun), "dof": dof, "p": float(chi2_dist.sf(opt.fun, dof)),
               "M200": M200, "c": ce, "rho0": rho0_l, "gam": gam, "q": qh}
        if get_err:
            ndim = len(opt.x); eps = 1e-3; H = np.zeros((ndim, ndim))
            f0 = opt.fun
            for i in range(ndim):
                ei = np.zeros(ndim); ei[i] = eps
                H[i,i] = (obj(opt.x+ei) - 2*f0 + obj(opt.x-ei)) / (eps*eps)
                for j in range(i+1, ndim):
                    ej = np.zeros(ndim); ej[j] = eps
                    H[i,j] = H[j,i] = (obj(opt.x+ei+ej)-obj(opt.x+ei-ej)-obj(opt.x-ei+ej)+obj(opt.x-ei-ej))/(4*eps*eps)
            try:
                cov = 2.0 * np.linalg.inv(H)
                gM = np.zeros(ndim); gG = np.zeros(ndim)
                for i in range(ndim):
                    ei = np.zeros(ndim); ei[i] = eps
                    qp = (opt.x[i]+eps if (free_q and i==ndim-1) else qh)
                    qm = (opt.x[i]-eps if (free_q and i==ndim-1) else qh)
                    tp = (opt.x[:-1] if free_q else opt.x) + (ei[:-1] if free_q else ei)
                    tm = (opt.x[:-1] if free_q else opt.x) - (ei[:-1] if free_q else ei)
                    rp = eval_prof_fast(prof, R_d, r_h, tp, bpre, q_h=qp)
                    rm = eval_prof_fast(prof, R_d, r_h, tm, bpre, q_h=qm)
                    gM[i] = (rp[2] - rm[2])/(2*eps); gG[i] = (rp[5] - rm[5])/(2*eps)
                out["M200_err"] = float(np.sqrt(max(gM @ cov @ gM, 0.0)))
                out["gam_err"]  = float(np.sqrt(max(gG @ cov @ gG, 0.0)))
                out["q_err"]    = float(np.sqrt(max(cov[-1, -1], 0.0))) if free_q else 0.0
            except Exception:
                out["M200_err"] = np.nan; out["gam_err"] = np.nan; out["q_err"] = np.nan
        return out

    P_ACCEPT = 0.05
    all_fits_27_29 = []

    print(f"2.7 Resolution of #10536's Failing Gaia DR4 Fits [Primary acceptance threshold: p >= {P_ACCEPT:.2f}]:")
    r_old_nfw = run_fit("NFW", "B2", C_old, HALO_BASE, q_mode="fixed_1.0", get_err=True)
    print(f"    #10536 repro (B2, old cov, sph NFW)     : chi2={r_old_nfw['chi2']:5.2f}/{r_old_nfw['dof']} (p={r_old_nfw['p']:.4f}) [REJECT] | "
          f"M200={r_old_nfw['M200']:.2f}+/-{r_old_nfw['M200_err']:.2f}e11, gam={r_old_nfw['gam']:+.3f}+/-{r_old_nfw['gam_err']:.3f}")
    sec27_fits = []
    for bn in ["Cautun20", "Khoperskov26", "McMillan17"]:
        for prof in ["NFW", "Einasto", "Burkert", "cNFW"]:
            C_u = C_spl_s8 if prof == "cNFW" else C_spl
            r = run_fit(prof, bn, C_u, HALO_BASE, q_mode="fixed_0.83", get_err=True)
            tag = "C_spl+s8" if prof=="cNFW" else "C_spl"
            st = "ACCEPT" if r["p"] >= P_ACCEPT else "REJECT"
            r["sec"] = "2.7"; r["name"] = f"{bn} o{prof}"
            sec27_fits.append(r); all_fits_27_29.append(r)
            print(f"    {bn:12s} o{prof:7s} (q=0.83, {tag:8s}): chi2={r['chi2']:5.2f}/{r['dof']} (p={r['p']:.4f}) [{st}] | "
                  f"M200={r['M200']:5.2f}+/-{r['M200_err']:.2f}e11, c={r['c']:4.1f}, rho0={r['rho0']:.3f}, gam={r['gam']:+.3f}+/-{r['gam_err']:.3f}")
    assert r_old_nfw["p"] < 0.005 and sec27_fits[0]["p"] > 0.20

    # 2.8 Oblate halo preference across all three modern baryonic models
    print("2.8 Oblate vs Spherical Halo Preference (DR4 Disk + Base Streams + Khoperskov+26 rho_DM + Kravtsov 26):")
    for bn in ["McMillan17", "Cautun20", "Khoperskov26"]:
        r_sph = run_fit("NFW", bn, C_spl, HALO_BASE, M200_priors=[(12.4, 1.9)], rho0_prior=(0.44, 0.03), q_mode="fixed_1.0", get_err=True)
        r_pal = run_fit("NFW", bn, C_spl, HALO_BASE, M200_priors=[(12.4, 1.9)], rho0_prior=(0.44, 0.03), q_mode="palau_prior", get_err=True)
        r_fre = run_fit("NFW", bn, C_spl, HALO_BASE, M200_priors=[(12.4, 1.9)], rho0_prior=(0.44, 0.03), q_mode="free", get_err=True)
        dchi2_ob = r_sph["chi2"] - r_fre["chi2"]
        print(f"    [{bn}] Free oblate improvement: Delta_chi2 = -{dchi2_ob:.2f} ({np.sqrt(max(dchi2_ob,0.0)):.2f} sigma preference for q < 1)")
        for lbl, r in [("Spherical (q=1.00)", r_sph), ("Palau+26 prior", r_pal), ("Free oblate q_h", r_fre)]:
            st = "ACCEPT" if r["p"] >= P_ACCEPT else "REJECT"
            qstr = f"{r['q']:.2f}+/-{r['q_err']:.2f}" if r.get("q_err", 0.0) > 0 else f"{r['q']:.2f}      "
            print(f"      {lbl:20s}: q={qstr} | chi2={r['chi2']:5.2f}/{r['dof']} (p={r['p']:.4f}) [{st}] | "
                  f"M200={r['M200']:.2f}+/-{r['M200_err']:.2f}e11, rho0={r['rho0']:.3f}, gam={r['gam']:+.3f}")
            r["sec"] = "2.8"; r["name"] = f"{bn} {lbl}"
            all_fits_27_29.append(r)
        if bn == "McMillan17":
            assert dchi2_ob > 11.0

    # 2.9 Dec 2026 Outer-Halo Tension Diagnosis & Stress Tests (Cautun20 + oNFW, Palau+26 prior)
    t_er_br = (4.72 - 3.34) / np.sqrt(0.13**2 + 0.12**2)
    t_er_va = (4.72 - 3.76) / np.sqrt(0.13**2 + 0.08**2)
    t_va_br = (3.76 - 3.34) / np.sqrt(0.08**2 + 0.12**2)
    t_kr_br = (12.40 - 5.41) / np.sqrt(1.90**2 + 0.38**2)
    print(f"2.9 Dec 2026 Pairwise Outer-Halo Tensions: Erkal vs Brooks(50) = {t_er_br:.2f}s, Erkal vs V21(50) = {t_er_va:.2f}s, "
          f"V21 vs Brooks(50) = {t_va_br:.2f}s, Kravtsov vs Brooks(M200) = {t_kr_br:.2f}s")
    stress = [
        ("A. DR4 + Brooks+26 (M50=3.34, M200=5.41)", [("Brooks+26", 50.0, 3.34, 0.13, 0.11)], [(5.41, 0.38)]),
        ("B. DR4 + Base Streams + Roche+24 v_esc",   HALO_BASE, [(6.4, 1.45)]),
        ("C. DR4 + Base Streams + Kravtsov+DESI",    HALO_BASE, [(12.4, 1.9), (11.9, 1.3)]),
        ("D. DR4 + Erkal+26 (30,50) + Kravtsov",     [("Erkal30", 30.0, 2.73, 0.11, 0.08), ("Erkal50", 50.0, 4.72, 0.13, 0.12)], [(12.4, 1.9)]),
    ]
    for sname, hlist, mp in stress:
        r = run_fit("NFW", "Cautun20", C_spl, hlist, M200_priors=mp, q_mode="palau_prior", get_err=True)
        st = "ACCEPT" if r["p"] >= P_ACCEPT else "REJECT"
        r["sec"] = "2.9"; r["name"] = sname
        all_fits_27_29.append(r)
        print(f"    {sname:42s} | oNFW: chi2={r['chi2']:5.2f}/{r['dof']} (p={r['p']:.4f}) [{st}] | "
              f"M200={r['M200']:5.2f}+/-{r['M200_err']:.2f}e11, c={r['c']:4.1f}, q={r['q']:.2f}, gam={r['gam']:+.3f}")

    # 2.10 Programmatic Acceptance-Threshold Summary across ALL Sec 2.7-2.9 fits
    print("2.10 Programmatic Mass & Slope Envelopes across ALL Sec. 2.7-2.9 Fits:")
    for p_thr, desc in [(0.05, "PRIMARY threshold p >= 0.05"), (0.01, "SENSITIVITY threshold p >= 0.01")]:
        acc = [r for r in all_fits_27_29 if r["p"] >= p_thr]
        rej = [r for r in all_fits_27_29 if r["p"] < p_thr]
        acc27 = [r for r in sec27_fits if r["p"] >= p_thr]
        p_lo, p_hi = min(r["p"] for r in acc), max(r["p"] for r in acc)
        m_lo, m_hi = min(r["M200"] for r in acc), max(r["M200"] for r in acc)
        g_lo, g_hi = min(r["gam"] for r in acc), max(r["gam"] for r in acc)
        m_lo_n = min(acc, key=lambda r: r["M200"])["name"]
        m_hi_n = max(acc, key=lambda r: r["M200"])["name"]
        g_lo_n = min(acc, key=lambda r: r["gam"])["name"]
        g_hi_n = max(acc, key=lambda r: r["gam"])["name"]
        print(f"    [{desc}] Accepted {len(acc)}/{len(all_fits_27_29)} fits ({len(acc27)}/12 in Sec. 2.7):")
        print(f"      p-value range : [{p_lo:.4f}, {p_hi:.4f}]")
        print(f"      M200_tot range: [{m_lo:.2f}, {m_hi:.2f}] x 1e11 Msun  ({m_lo_n} -> {m_hi_n})")
        print(f"      gamma range   : [{g_lo:+.3f}, {g_hi:+.3f}]          ({g_lo_n} -> {g_hi_n})")
        print("      Excluded fits : " + ", ".join(f"{r['name']} (p={r['p']:.4f})" for r in rej))
        if p_thr == 0.05:
            assert len(acc27) == 9 and len(acc) == 13
            assert abs(m_lo - 6.19) < 0.02 and abs(m_hi - 8.81) < 0.02
            assert abs(g_lo - (-0.169)) < 0.002 and abs(g_hi - (-0.110)) < 0.002
        elif p_thr == 0.01:
            assert abs(m_lo - 6.19) < 0.02 and abs(m_hi - 10.63) < 0.02
            assert abs(g_lo - (-0.169)) < 0.002 and abs(g_hi - (-0.087)) < 0.002
    print(f"  [Part II completed in {time.time()-t2:.1f}s]")


def run_part3():
    print("\n" + "=" * 88)
    print("PART III: WANG+26 (2612.01379) RIDGE IN JIAO+26 (2609.30364v3) PIPELINE")
    print("=" * 88)
    t3 = time.time()

    R_W26 = np.array([14.75, 15.25, 15.75, 16.5, 17.5, 18.5, 20.0, 22.0, 24.0])
    W_GP  = np.array([0.24, 0.29, 0.35, 0.41, 0.43, 0.37, 0.45, 0.51, 0.61])
    W_RAW = np.array([0.23, 0.30, 0.33, 0.42, 0.46, 0.32, 0.59, 0.51, 0.70])
    MU_VP_BG = np.array([205.5, 206.0, 206.5, 208.5, 211.5, 210.0, 206.8, 200.8, 193.5])
    SG_VP_BG = np.array([ 21.0,  21.0,  21.0,  20.5,  21.5,  17.5,  16.5,  18.5,  16.0])
    MU_VR_BG = np.array([ 11.5,  13.5,   9.5,   6.5,   7.5,   1.5,   1.5,   1.0,  10.0])
    SG_VR_BG = np.array([ 26.5,  27.0,  27.5,  26.0,  24.0,  24.0,  23.5,  26.5,  26.5])
    MU_VZ_BG = np.array([  3.0,   1.5,   1.0,   0.0,  -1.5,  -2.5,   0.0,   4.5,   5.5])
    SG_VZ_BG = np.array([ 21.0,  22.0,  23.5,  26.5,  27.5,  31.0,  34.5,  35.5,  28.0])
    MU_VP_RG = np.array([223.0, 220.0, 216.0, 210.0, 204.5, 197.0, 190.0, 181.5, 166.5])
    SG_VP_RG = np.array([  8.0,  10.0,  10.0,   9.5,   8.0,   7.0,  10.5,   7.5,   5.0])
    MU_VR_RG = np.array([-14.0, -13.0, -15.5, -17.0, -18.5, -19.5, -15.0,  -5.5, -20.0])
    SG_VR_RG = np.array([ 21.5,  23.5,  24.5,  25.5,  20.0,  19.5,  20.5,  19.5,  14.5])
    MU_VZ_RG = np.array([ -6.5,  -6.5,  -6.0,  -6.0,  -6.5,  -5.5,  -9.0, -11.5,  -8.0])
    SG_VZ_RG = np.array([ 27.5,  28.0,  27.0,  26.5,  20.0,  14.0,  15.5,  11.0,  12.5])

    # 3.1 Analytic Density-Flattening Identity (reporting BOTH GP-median AND raw-GMM + exact sigma)
    R_d = np.array([14.75, 15.25, 15.75, 16.5, 17.5, 18.5, 20.0, 21.0])
    b_gp  = float(np.polyfit(R_d, -np.log(1.0 - np.interp(R_d, R_W26, W_GP)),  1)[0])
    b_raw = float(np.polyfit(R_d, -np.log(1.0 - np.interp(R_d, R_W26, W_RAW)), 1)[0])
    h2_obs, h2_em = 3.75, 0.50
    print("3.1 Analytic Density-Flattening Identity over Jiao+26 outer window (14.75-21.0 kpc):")
    print(f"    d ln(1/(1-w_ridge))/dR = +{b_gp:.4f} kpc^-1 (GP median) | +{b_raw:.4f} kpc^-1 (raw GMM)")
    print(f"    Target Jiao+26 measured outer break: h_2 = 3.75 +0.56/-0.50 kpc (sigma_- = 0.50 kpc)")
    for h_bg in [2.35, 2.50, 2.60, 2.75]:
        h_gp  = 1.0 / (1.0/h_bg - b_gp)
        h_raw = 1.0 / (1.0/h_bg - b_raw)
        s_gp  = (h2_obs - h_gp) / h2_em
        s_raw = (h2_obs - h_raw) / h2_em
        req_b = 1.0/h_bg - 1.0/h2_obs
        print(f"    h_bg={h_bg:.2f} kpc -> GP median: h_2,eff={h_gp:.2f} kpc ({s_gp:.2f}s low, {100*b_gp/req_b:2.0f}% of break) | "
              f"Raw GMM: h_2,eff={h_raw:.2f} kpc ({s_raw:.2f}s low, {100*b_raw/req_b:2.0f}% of break)")
    assert 2.80 < 1.0/(1.0/2.50 - b_gp) < 2.95 and 3.10 < 1.0/(1.0/2.50 - b_raw) < 3.25
    assert 3.15 < 1.0/(1.0/2.75 - b_gp) < 3.25 and 3.50 < 1.0/(1.0/2.75 - b_raw) < 3.65

    # 3.2 4-Stage Cumulative Pipeline Audit (20% clip, 12% clip, AND self-consistent ridge-only h_2,eff)
    J26_R = np.array([14.40, 15.42, 16.44, 17.45, 18.48, 19.45, 20.41, 21.28, 22.01, 23.41, 25.53])
    J26_V = np.array([224.20, 221.68, 219.74, 215.42, 212.79, 203.57, 195.44, 196.68, 187.96, 188.32, 175.07])
    J26_int = np.interp(R_W26, J26_R, J26_V)

    rng = np.random.default_rng(42)
    N_mc = 100000; h_bg = 2.50; h_j2 = 3.75; h_sig = 27.35; m16 = R_W26 >= 16.0

    for w_lbl, W_U, b_use in [("GP median w_ridge", W_GP, b_gp), ("Raw GMM w_ridge", W_RAW, b_raw)]:
        h_self = 1.0 / (1.0/h_bg - b_use)
        print(f"3.2 4-Stage Cumulative Audit [{w_lbl}, h_bg={h_bg:.2f}, ridge-only h_2,eff={h_self:.2f}, Jiao+26 h_2=3.75]:")
        print("    R     | Vc_BG | S1:+Ridge | S2:+2D(20%) | S3:+h2=3.75 | S4:+tilt | J26_Tab1 | Tot(20%/12%/self)     | kept_BG/RG(20%)")
        st = {k: [] for k in ["BG","S1","S2","S3","S4","S4_12","S4_self"]}
        kept_24 = None
        for i, R in enumerate(R_W26):
            wr = W_U[i]
            is_rg = rng.uniform(0.0, 1.0, N_mc) < wr
            n_rg = int(np.sum(is_rg)); n_bg = N_mc - n_rg
            vp = np.empty(N_mc); vR = np.empty(N_mc); vz = np.empty(N_mc)
            vp[~is_rg] = rng.normal(MU_VP_BG[i], SG_VP_BG[i], n_bg)
            vR[~is_rg] = rng.normal(MU_VR_BG[i], SG_VR_BG[i], n_bg)
            vz[~is_rg] = rng.normal(MU_VZ_BG[i], SG_VZ_BG[i], n_bg)
            vp[is_rg]  = rng.normal(MU_VP_RG[i], SG_VP_RG[i], n_rg)
            vR[is_rg]  = rng.normal(MU_VR_RG[i], SG_VR_RG[i], n_rg)
            vz[is_rg]  = rng.normal(MU_VZ_RG[i], SG_VZ_RG[i], n_rg)

            vp2_bg = MU_VP_BG[i]**2 + SG_VP_BG[i]**2
            vR2_bg = MU_VR_BG[i]**2 + SG_VR_BG[i]**2
            vc_bg = float(np.sqrt(vp2_bg - vR2_bg*(1.0 - R/h_bg - 2.0*R/h_sig)))
            vc_1  = float(np.sqrt(np.mean(vp**2) - np.mean(vR**2)*(1.0 - R/h_bg - 2.0*R/h_sig)))

            m = (vp > 100.0) & (vp < 350.0)
            vRm, vpm, vzm = vR[m], vp[m], vz[m]
            medR, medp, medz = np.median(vRm), np.median(vpm), np.median(vzm)
            dRp = np.vstack([vRm-medR, vpm-medp]); mRp = np.sum(dRp*np.linalg.solve(np.cov(vRm,vpm), dRp), axis=0)
            dRz = np.vstack([vRm-medR, vzm-medz]); mRz = np.sum(dRz*np.linalg.solve(np.cov(vRm,vzm), dRz), axis=0)

            keep20 = np.zeros(N_mc, dtype=bool); keep20[m] = (mRp <= 2.08**2) & (mRz <= 2.08**2)
            keep12 = np.zeros(N_mc, dtype=bool); keep12[m] = (mRp <= 2.38**2) & (mRz <= 2.38**2)
            vp2_20, vR2_20 = float(np.mean(vp[keep20]**2)), float(np.mean(vR[keep20]**2))
            vp2_12, vR2_12 = float(np.mean(vp[keep12]**2)), float(np.mean(vR[keep12]**2))

            vc_2 = float(np.sqrt(vp2_20 - vR2_20*(1.0 - R/h_bg - 2.0*R/h_sig)))
            vc_3 = float(np.sqrt(vp2_20 - vR2_20*(1.0 - R/h_j2 - 2.0*R/h_sig)))
            vc_4 = float(np.sqrt(max(vp2_20 - vR2_20*(1.0 - R/h_j2 - 2.0*R/h_sig) - 17.14*R, 1.0)))
            vc_4_12 = float(np.sqrt(max(vp2_12 - vR2_12*(1.0 - R/h_j2 - 2.0*R/h_sig) - 17.14*R, 1.0)))
            vc_4_self = float(np.sqrt(max(vp2_20 - vR2_20*(1.0 - R/h_self - 2.0*R/h_sig) - 17.14*R, 1.0)))
            fbg = float(np.sum(keep20 & (~is_rg))/n_bg); frg = float(np.sum(keep20 & is_rg)/n_rg)
            if R == 24.0: kept_24 = (fbg, frg)
            for k, v in [("BG",vc_bg),("S1",vc_1),("S2",vc_2),("S3",vc_3),("S4",vc_4),("S4_12",vc_4_12),("S4_self",vc_4_self)]: st[k].append(v)
            print(f"    {R:5.2f} | {vc_bg:5.1f} |   {vc_1-vc_bg:+6.2f}  |   {vc_2-vc_1:+6.2f}   |    {vc_3-vc_2:+6.2f}   |  {vc_4-vc_3:+5.2f}  |  {J26_int[i]:5.1f}   | "
                  f"{vc_4-vc_bg:+6.2f}/{vc_4_12-vc_bg:+6.2f}/{vc_4_self-vc_bg:+6.2f} | {fbg:.2f}/{frg:.2f}")
        gams = {k: float(np.polyfit(np.log(R_W26[m16]), np.log(np.array(st[k])[m16]), 1)[0]) for k in ["BG","S1","S2","S3","S4","S4_12","S4_self"]}
        print("    -> gamma(16.5-24.0): " + " | ".join(f"{k}={gams[k]:+.3f}" for k in ["BG","S1","S2","S3","S4","S4_12","S4_self"]))
        assert gams["BG"] > -0.15 and gams["S4"] < -0.44 and gams["S4_12"] < -0.42 and gams["S4_self"] < -0.43
        assert kept_24[1] > 0.95 and kept_24[0] < 0.50

    print(f"  [Part III completed in {time.time()-t3:.1f}s]")


if __name__ == "__main__":
    run_part1()
    run_part2()
    run_part3()
    print(f"\nALL ASSERTIONS PASSED. Total wall time: {time.time()-T_START:.1f}s")
