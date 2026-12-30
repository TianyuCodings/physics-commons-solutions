#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons problem PC-006053 (PC-6053):
  "Origin of the excess galaxy peculiar-velocity bulk flow at 150-200 h^-1 Mpc in CosmicFlows-4"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no CAMB).
Reads cf4_compact_catalog.npz and DATA_PROVENANCE.json from Path(__file__).resolve().parent
and recomputes every numerical result and cross-check reported in SOLUTION.md, README.md, and CHANGES.md.
"""
import hashlib
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.fft import rfftn, irfftn
from scipy.integrate import cumulative_trapezoid, trapezoid
from scipy.interpolate import interp1d
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.linalg import LinearOperator, cg
from scipy.spatial import cKDTree
from scipy.stats import chi2, norm

T_START = time.time()
HERE = Path(__file__).resolve().parent
C_LIGHT = 299792.458
A_LN10_5 = np.log(10.0) / 5.0

# Planck 2018 flat LCDM cosmology (TT,TE,EE+lowE+lensing+BAO; identical to Nusser & Tully 2026, AJ 172, 333)
H0_PL = 67.66
h_PL = H0_PL / 100.0
Om0 = 0.3111
Ob0 = 0.04897
Ol0 = 1.0 - Om0
sig8_PL = 0.8102
ns_PL = 0.9665


def nsig(p):
    return float(norm.isf(np.clip(p, 1e-300, 1.0) / 2.0))


def gal_to_lb(u):
    amp = float(np.linalg.norm(u))
    if amp < 1e-12:
        return 0.0, 0.0, 0.0
    l_deg = float(np.rad2deg(np.arctan2(u[1], u[0])) % 360.0)
    b_deg = float(np.rad2deg(np.arcsin(np.clip(u[2] / amp, -1.0, 1.0))))
    return amp, l_deg, b_deg


def lb_to_gal(l_deg, b_deg):
    lr, br = np.deg2rad(l_deg), np.deg2rad(b_deg)
    return np.array([np.cos(br) * np.cos(lr), np.cos(br) * np.sin(lr), np.sin(br)])


def growth_f0(Om):
    a_g = np.linspace(1e-5, 1.0, 20001)
    E_g = np.sqrt(Om / a_g**3 + (1.0 - Om))
    D1 = 2.5 * Om * trapezoid(1.0 / (a_g * E_g)**3, a_g)
    return float(-1.5 * Om + 2.5 * Om / D1)


def eh98_transfer(k_hmpc, Om=Om0, Ob=Ob0, h=h_PL, Tcmb=2.7255):
    """Eisenstein & Hu (1998) full baryon+CDM transfer function."""
    k = k_hmpc * h
    omhh, obhh = Om * h**2, Ob * h**2
    fb, fc = Ob / Om, 1.0 - Ob / Om
    theta = Tcmb / 2.7
    zeq = 2.50e4 * omhh * theta**(-4)
    keq = 7.46e-2 * omhh * theta**(-2)
    b1 = 0.313 * omhh**(-0.419) * (1.0 + 0.607 * omhh**0.674)
    b2 = 0.238 * omhh**0.223
    zd = 1291.0 * (omhh**0.251 / (1.0 + 0.659 * omhh**0.828)) * (1.0 + b1 * obhh**b2)
    Rd = 31.5 * obhh * theta**(-4) * (1000.0 / zd)
    Req = 31.5 * obhh * theta**(-4) * (1000.0 / zeq)
    s = (2.0 / (3.0 * keq)) * np.sqrt(6.0 / Req) * np.log(
        (np.sqrt(1.0 + Rd) + np.sqrt(Rd + Req)) / (1.0 + np.sqrt(Req))
    )
    ksilk = 1.6 * obhh**0.52 * omhh**0.73 * (1.0 + (10.4 * omhh)**(-0.95))
    a1 = (46.9 * omhh)**0.670 * (1.0 + (32.1 * omhh)**(-0.532))
    a2 = (12.0 * omhh)**0.424 * (1.0 + (45.0 * omhh)**(-0.582))
    ac = a1**(-fb) * a2**(-fb**3)
    bb1 = 0.944 / (1.0 + (458.0 * omhh)**(-0.708))
    bb2 = (0.395 * omhh)**(-0.0266)
    bc = 1.0 / (1.0 + bb1 * (fc**bb2 - 1.0))

    def T0(k_, ac_, bc_):
        q_ = k_ / (13.41 * keq)
        C_ = 14.2 / ac_ + 386.0 / (1.0 + 69.9 * q_**1.08)
        return np.log(np.e + 1.8 * bc_ * q_) / (np.log(np.e + 1.8 * bc_ * q_) + C_ * q_**2)

    f = 1.0 / (1.0 + (k * s / 5.4)**4)
    Tc = f * T0(k, 1.0, bc) + (1.0 - f) * T0(k, ac, bc)
    y = (1.0 + zeq) / (1.0 + zd)
    Gy = y * (-6.0 * np.sqrt(1.0 + y) + (2.0 + 3.0 * y) * np.log((np.sqrt(1.0 + y) + 1.0) / (np.sqrt(1.0 + y) - 1.0)))
    ab = 2.07 * keq * s * (1.0 + Rd)**(-0.75) * Gy
    bb = 0.5 + fb + (3.0 - 2.0 * fb) * np.sqrt((17.2 * omhh)**2 + 1.0)
    bnode = 8.41 * omhh**0.435
    stilde = s / (1.0 + (bnode / (k * s))**3)**(1.0 / 3.0)
    Tb = (
        T0(k, 1.0, 1.0) / (1.0 + (k * s / 5.2)**2)
        + ab / (1.0 + (bb / (k * s))**3) * np.exp(-(k / ksilk)**1.4)
    ) * np.sin(k * stilde) / (k * stilde)
    return fb * Tb + fc * Tc


# Build Planck 2018 linear power spectrum & linear velocity correlation constants
k_arr = np.geomspace(1e-4, 10.0, 2048)
Tk_arr = eh98_transfer(k_arr)
Pk_raw = k_arr**ns_PL * Tk_arr**2
x8 = k_arr * 8.0
W8 = 3.0 * (np.sin(x8) - x8 * np.cos(x8)) / x8**3
Pk_arr = Pk_raw * (sig8_PL**2 / (trapezoid(k_arr**2 * Pk_raw * W8**2, k_arr) / (2.0 * np.pi**2)))
f0 = growth_f0(Om0)
PREF = (100.0 * f0)**2 / (2.0 * np.pi**2)
psi0 = float(PREF * trapezoid(Pk_arr, k_arr) / 3.0)
RHO_BAR_H = 2.775366e11 * Om0
COEF_VEL = (100.0 * f0) / (4.0 * np.pi * RHO_BAR_H)


def sig_delta_R(R_hmpc):
    x = k_arr * R_hmpc
    W = 3.0 * (np.sin(x) - x * np.cos(x)) / x**3
    return float(np.sqrt(trapezoid(k_arr**2 * Pk_arr * W**2, k_arr) / (2.0 * np.pi**2)))


def build_q_func(R_hmpc):
    xR = k_arr * R_hmpc
    W_TH = 3.0 * (np.sin(xR) - xR * np.cos(xR)) / xR**3
    r_g = np.linspace(0.0, 420.0, 841)
    q_g = np.zeros_like(r_g)
    q_g[0] = PREF * trapezoid(Pk_arr * W_TH, k_arr) / 3.0
    kr = np.outer(r_g[1:], k_arr)
    kern = np.sin(kr) / kr - 2.0 * (np.sin(kr) / kr - np.cos(kr)) / kr**2
    q_g[1:] = PREF * trapezoid(kern * (Pk_arr * W_TH)[None, :], k_arr, axis=1)
    sigU2 = float(PREF * trapezoid(Pk_arr * W_TH**2, k_arr) / 3.0)
    return interp1d(r_g, q_g, kind="cubic", bounds_error=False, fill_value=0.0), sigU2


def build_sigma_cal8(sig_glob=0.0, sig_6df=0.048, sig_fp=0.017, sig_tf=0.017, rho_fp_tf=0.4, rho_6df_oth=0.4):
    """
    8x8 hierarchical CF4 calibration covariance from Tully et al. (2023) Figs. 7 & 16.
    Order: [SDSS, 6dFGS, OtherFP, TFR, SNIa, SNII, SBF, Geom(TRGB/Ceph/Maser)].
    """
    S = np.full((8, 8), sig_glob**2, dtype=np.float64)
    for i in (0, 1, 2):
        for j in (0, 1, 2):
            S[i, j] += sig_fp**2
    S[3, 3] += sig_tf**2
    for i in (0, 1, 2):
        S[i, 3] += rho_fp_tf * sig_fp * sig_tf
        S[3, i] += rho_fp_tf * sig_fp * sig_tf
    S[1, 1] += sig_6df**2
    S[2, 2] += 0.038**2
    S[1, 2] += rho_6df_oth * sig_6df * 0.038
    S[2, 1] += rho_6df_oth * sig_6df * 0.038
    S[5, 5] += 0.076**2
    S[6, 6] += 0.026**2
    return S


class ExactFastVelCov:
    """
    Zero-padded non-periodic 3D real-space tensor FFT (long-range) + exact cKDTree (short-range)
    linear peculiar-velocity covariance operator S_{ij} = <v_los(r_i) v_los(r_j)>.
    """
    _KERNEL_CACHE = {}

    @classmethod
    def _get_kernels(cls, R_split, L0, N0, s_cut, workers):
        key = (float(R_split), float(L0), int(N0), float(s_cut))
        if key in cls._KERNEL_CACHE:
            return cls._KERNEL_CACHE[key]
        dx = L0 / N0
        Ng = 2 * N0
        x = k_arr * R_split
        w_long = (1.0 + x**2 + 0.5 * x**4) * np.exp(-x**2)
        P_long = Pk_arr * w_long
        P_short = Pk_arr * (1.0 - w_long)

        smax = np.sqrt(3.0) * L0 + 20.0
        s_lg = np.arange(0.0, smax + 0.5, 0.5)
        pp_l = np.zeros_like(s_lg)
        pt_l = np.zeros_like(s_lg)
        p0_l = PREF * trapezoid(P_long, k_arr) / 3.0
        pp_l[0] = pt_l[0] = p0_l
        ks = np.outer(s_lg[1:], k_arr)
        j0 = np.sin(ks) / ks
        j1x = (np.sin(ks) / ks - np.cos(ks)) / ks**2
        pp_l[1:] = PREF * trapezoid((j0 - 2.0 * j1x) * P_long[None, :], k_arr, axis=1)
        pt_l[1:] = PREF * trapezoid(j1x * P_long[None, :], k_arr, axis=1)

        g1 = np.fft.fftfreq(Ng, d=1.0 / Ng) * dx
        GX, GY, GZ = np.meshgrid(g1, g1, g1, indexing="ij")
        GS = np.sqrt(GX**2 + GY**2 + GZ**2)
        nz = GS > 1e-8
        pp_g = np.interp(GS, s_lg, pp_l)
        pt_g = np.interp(GS, s_lg, pt_l)
        dp_g = np.where(nz, (pp_g - pt_g) / np.where(nz, GS**2, 1.0), 0.0)
        Gc = (GX, GY, GZ)

        kf = 2.0 * np.pi * np.fft.fftfreq(Ng, d=dx)
        kfr = 2.0 * np.pi * np.fft.rfftfreq(Ng, d=dx)
        KX, KY, KZ = np.meshgrid(kf, kf, kfr, indexing="ij")

        def sinc_k(kk):
            xx = 0.5 * kk * dx
            return np.where(np.abs(xx) < 1e-8, 1.0, np.sin(xx) / np.where(np.abs(xx) < 1e-8, 1.0, xx))

        Wt = (sinc_k(KX) * sinc_k(KY) * sinc_k(KZ))**3
        deconv = np.where(Wt > 0.15, 1.0 / (Wt**2), 0.0)
        K_hat = {}
        for a in range(3):
            for b in range(a, 3):
                Kab = dp_g * Gc[a] * Gc[b]
                if a == b:
                    Kab = Kab + pt_g
                K_hat[(a, b)] = rfftn(Kab, workers=workers) * deconv

        s_sg = np.linspace(0.0, s_cut + 1.0, 501)
        pp_s = np.zeros_like(s_sg)
        pt_s = np.zeros_like(s_sg)
        p0_s = PREF * trapezoid(P_short, k_arr) / 3.0
        pp_s[0] = pt_s[0] = p0_s
        ks_s = np.outer(s_sg[1:], k_arr)
        j0_s = np.sin(ks_s) / ks_s
        j1x_s = (np.sin(ks_s) / ks_s - np.cos(ks_s)) / ks_s**2
        pp_s[1:] = PREF * trapezoid((j0_s - 2.0 * j1x_s) * P_short[None, :], k_arr, axis=1)
        pt_s[1:] = PREF * trapezoid(j1x_s * P_short[None, :], k_arr, axis=1)

        out = (K_hat, s_sg, pp_s, pt_s, p0_s)
        cls._KERNEL_CACHE[key] = out
        return out

    def __init__(self, pos, rhat, diag_noise=None, R_split=10.0, L0=700.0, N0=64, s_cut=42.0, workers=2):
        self.pos, self.rhat = pos, rhat
        self.diag = diag_noise
        self.N = len(pos)
        self.dx = L0 / N0
        self.Ng = 2 * N0
        self.workers = workers
        Ng = self.Ng
        Ng3 = Ng**3

        self.K_hat, s_sg, pp_s, pt_s, p0_s = self._get_kernels(R_split, L0, N0, s_cut, workers=4)

        # Adjoint sparse CSR TSC interpolation matrix
        u = (pos + 0.5 * L0) / self.dx + 2.0
        ic = np.round(u).astype(np.int64)
        d = u - ic
        wx = [0.5 * (0.5 - d[:, 0])**2, 0.75 - d[:, 0]**2, 0.5 * (0.5 + d[:, 0])**2]
        wy = [0.5 * (0.5 - d[:, 1])**2, 0.75 - d[:, 1]**2, 0.5 * (0.5 + d[:, 1])**2]
        wz = [0.5 * (0.5 - d[:, 2])**2, 0.75 - d[:, 2]**2, 0.5 * (0.5 + d[:, 2])**2]
        rows_p = np.repeat(np.arange(self.N, dtype=np.int32), 27)
        cols_p = np.empty(27 * self.N, dtype=np.int32)
        vals_p = np.empty(27 * self.N, dtype=np.float64)
        c = 0
        for oi, ox in enumerate((-1, 0, 1)):
            ix = ic[:, 0] + ox
            for oj, oy in enumerate((-1, 0, 1)):
                iy = ic[:, 1] + oy
                for ok_, oz in enumerate((-1, 0, 1)):
                    iz = ic[:, 2] + oz
                    cols_p[c::27] = (ix * Ng + iy) * Ng + iz
                    vals_p[c::27] = wx[oi] * wy[oj] * wz[ok_]
                    c += 1
        self.P_tsc = csr_matrix((vals_p, (rows_p, cols_p)), shape=(self.N, Ng3))
        self.PT_tsc = self.P_tsc.T.tocsr()

        # Short-range sparse velocity covariance
        pairs = cKDTree(pos).query_pairs(r=s_cut, output_type="ndarray")
        ii, jj = pairs[:, 0], pairs[:, 1]
        diff = pos[ii] - pos[jj]
        s = np.linalg.norm(diff, axis=1)
        rd = np.einsum("ij,ij->i", rhat[ii], rhat[jj])
        nzp = s > 1e-8
        sh = np.zeros_like(diff)
        sh[nzp] = diff[nzp] / s[nzp, None]
        c1 = np.einsum("ij,ij->i", rhat[ii], sh)
        c2 = np.einsum("ij,ij->i", rhat[jj], sh)
        vv = np.interp(s, s_sg, pt_s) * rd + (np.interp(s, s_sg, pp_s) - np.interp(s, s_sg, pt_s)) * c1 * c2
        self.S_short = coo_matrix(
            (
                np.concatenate([vv, vv, np.full(self.N, p0_s)]),
                (
                    np.concatenate([ii, jj, np.arange(self.N)]),
                    np.concatenate([jj, ii, np.arange(self.N)]),
                ),
            ),
            shape=(self.N, self.N),
        ).tocsr()

    def subset(self, mask):
        """Construct an exact sub-catalog operator view reusing K_hat, P_tsc[mask], and S_short[mask][:, mask]."""
        obj = ExactFastVelCov.__new__(ExactFastVelCov)
        obj.pos = self.pos[mask]
        obj.rhat = self.rhat[mask]
        obj.diag = None if self.diag is None else self.diag[mask]
        obj.N = int(np.sum(mask))
        obj.dx = self.dx
        obj.Ng = self.Ng
        obj.workers = self.workers
        obj.K_hat = self.K_hat
        obj.P_tsc = self.P_tsc[mask]
        obj.PT_tsc = obj.P_tsc.T.tocsr()
        obj.S_short = self.S_short[mask][:, mask]
        return obj

    def matvec_S(self, x):
        y = self.S_short @ x
        Ng = self.Ng
        Jk = [rfftn((self.PT_tsc @ (self.rhat[:, a] * x)).reshape(Ng, Ng, Ng), workers=self.workers) for a in range(3)]
        for a in range(3):
            Vk = (
                self.K_hat[(a, 0) if a <= 0 else (0, a)] * Jk[0]
                + self.K_hat[(a, 1) if a <= 1 else (1, a)] * Jk[1]
                + self.K_hat[(a, 2) if a <= 2 else (2, a)] * Jk[2]
            )
            Va = irfftn(Vk, s=(Ng, Ng, Ng), workers=self.workers).ravel()
            y += self.rhat[:, a] * (self.P_tsc @ Va)
        return y

    def matvec_G(self, x):
        return self.matvec_S(x) + self.diag * x

    def solve_G(self, b, tol=2e-4, x0=None):
        op = LinearOperator((self.N, self.N), matvec=self.matvec_G, dtype=np.float64)
        M = LinearOperator((self.N, self.N), matvec=lambda v: v / (self.diag + psi0), dtype=np.float64)
        sol, info = cg(op, b, x0=x0, rtol=tol, maxiter=250, M=M)
        assert info == 0, f"CG failed with info={info}"
        return sol

    def solve_G_batch(self, B_list, tol=2e-4, x0_list=None, max_threads=4):
        if x0_list is None:
            x0_list = [None] * len(B_list)
        with ThreadPoolExecutor(max_workers=min(max_threads, len(B_list))) as ex:
            futs = [ex.submit(self.solve_G, b, tol, x0) for b, x0 in zip(B_list, x0_list)]
            return [f.result() for f in futs]


def dense_S_matrix(pos, rhat):
    """Exact O(N^2) dense linear velocity covariance matrix for cross-checking."""
    s_ex = np.linspace(0.0, 650.0, 3251)
    pp_e = np.zeros_like(s_ex)
    pt_e = np.zeros_like(s_ex)
    pp_e[0] = pt_e[0] = psi0
    ks = np.outer(s_ex[1:], k_arr)
    j0 = np.sin(ks) / ks
    j1x = (np.sin(ks) / ks - np.cos(ks)) / ks**2
    pp_e[1:] = PREF * trapezoid((j0 - 2.0 * j1x) * Pk_arr[None, :], k_arr, axis=1)
    pt_e[1:] = PREF * trapezoid(j1x * Pk_arr[None, :], k_arr, axis=1)
    diff = pos[:, None, :] - pos[None, :, :]
    ds = np.linalg.norm(diff, axis=-1)
    nz = ds > 1e-8
    sh = np.zeros_like(diff)
    sh[nz] = diff[nz] / ds[nz, None]
    rdot = rhat @ rhat.T
    c1 = np.einsum("ik,ijk->ij", rhat, sh)
    c2 = np.einsum("jk,ijk->ij", rhat, sh)
    S = np.interp(ds, s_ex, pt_e) * rdot + (np.interp(ds, s_ex, pp_e) - np.interp(ds, s_ex, pt_e)) * c1 * c2
    np.fill_diagonal(S, psi0)
    return S


def main():
    print("=" * 78)
    print("PC-006053 OFFLINE VERIFICATION SUITE (CosmicFlows-4 Bulk Flow & Shell Dipoles)")
    print("=" * 78)

    # ------------------------------------------------------------------
    # MODULE 1: Data integrity, VizieR SDSS sign-flip check, group overlaps
    # ------------------------------------------------------------------
    print("\n[MODULE 1] Data Provenance, SDSS Sign Check & Disjoint Group Overlaps")
    npz_path = HERE / "cf4_compact_catalog.npz"
    prov_path = HERE / "DATA_PROVENANCE.json"
    with prov_path.open("r", encoding="utf-8") as f:
        prov = json.load(f)
    h = hashlib.sha256()
    with npz_path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    assert h.hexdigest() == prov["bundle_sha256"], "Bundle SHA-256 mismatch!"
    D = np.load(npz_path)

    ind_pgc = D["ind_pgc"]
    ind_1pgc = D["ind_1pgc"]
    ind_vcmb = D["ind_vcmb"].astype(np.float64)
    ind_dm = D["ind_dm"].astype(np.float64)
    ind_edm = D["ind_edm"].astype(np.float64)
    ind_dmfp = D["ind_dmfp"].astype(np.float64)
    ind_edmfp = D["ind_edmfp"].astype(np.float64)
    ind_dmtf = D["ind_dmtf"].astype(np.float64)
    ind_edmtf = D["ind_edmtf"].astype(np.float64)
    ind_dmsnia = D["ind_dmsnia"].astype(np.float64)
    ind_edmsnia = D["ind_edmsnia"].astype(np.float64)
    ind_dec = D["ind_dec"].astype(np.float64)
    ind_sgl = D["ind_sgl"].astype(np.float64)
    ind_sgb = D["ind_sgb"].astype(np.float64)
    ind_glon = D["ind_glon"].astype(np.float64)
    ind_glat = D["ind_glat"].astype(np.float64)
    ind_is_sdss = D["ind_is_sdss"]
    ind_is_6df = D["ind_is_6df"]
    ind_sdss_zcmb = D["ind_sdss_zcmb"].astype(np.float64)
    ind_sdss_ldc = D["ind_sdss_ldc"].astype(np.float64)
    ind_omega = D["ind_omega"].astype(np.float64)

    grp_v3k = D["grp_v3k"].astype(np.float64)
    grp_fv3k = D["grp_fv3k"].astype(np.float64)
    grp_dm_viz = D["grp_dm_viz"].astype(np.float64)
    grp_dm_edd21 = D["grp_dm_edd21"].astype(np.float64)
    grp_dm_edd35 = D["grp_dm_edd35"].astype(np.float64)
    grp_dm_flip0 = D["grp_dm_flip0"].astype(np.float64)
    grp_edm = D["grp_edm"].astype(np.float64)
    grp_glon = D["grp_glon"].astype(np.float64)
    grp_glat = D["grp_glat"].astype(np.float64)
    grp_omega = D["grp_omega"].astype(np.float64)
    grp_omega = grp_omega / grp_omega.sum(axis=1, keepdims=True)

    assert len(ind_pgc) == 55877 and len(grp_v3k) == 38004
    assert np.allclose(grp_omega.sum(axis=1), 1.0, atol=1e-5)
    print(f"  Verified SHA-256 ({h.hexdigest()[:16]}...): {len(ind_pgc)} individual galaxies, {len(grp_v3k)} groups.")

    z_grid = np.linspace(0.0, 0.20, 20001)
    hDc_of_z = interp1d(
        z_grid,
        (C_LIGHT / 100.0) * cumulative_trapezoid(1.0 / np.sqrt(Om0 * (1.0 + z_grid)**3 + Ol0), z_grid, initial=0.0),
        kind="cubic",
    )

    def dmz_fn(z, H0=74.6):
        Dc = (C_LIGHT / H0) * (hDc_of_z(z) / (C_LIGHT / 100.0))
        return 5.0 * np.log10(np.maximum((1.0 + z) * Dc, 1e-10)) + 25.0

    # Verify VizieR J/ApJ/944/94 SDSS sign flip vs Howlett+2022 logdist_corr
    ms_chk = ind_is_sdss & np.isfinite(ind_dmfp) & np.isfinite(ind_sdss_zcmb) & np.isfinite(ind_sdss_ldc)
    dmu_viz = ind_dmfp[ms_chk] - dmz_fn(ind_sdss_zcmb[ms_chk], 74.6)
    corr_sign = float(np.corrcoef(dmu_viz, -5.0 * ind_sdss_ldc[ms_chk])[0, 1])
    med_plus = float(np.median(ind_dmfp[ms_chk] - (dmz_fn(ind_sdss_zcmb[ms_chk], 74.6) + 5.0 * ind_sdss_ldc[ms_chk])))
    assert corr_sign < -0.99, f"Expected VizieR SDSS sign flip, got corr={corr_sign}"
    print(f"  VizieR J/ApJ/944/94 SDSS check (N={ms_chk.sum()}): corr(DMfp-DMz, -5*ldc)={corr_sign:+.5f}, med(DMfp-(DMz+5*ldc))={med_plus:+.4f} mag")

    # Strictly-disjoint-galaxy group-overlap zero-point consistency check (zero cosmic variance!)
    is_othfp = np.isfinite(ind_dmfp) & (~ind_is_sdss) & (~ind_is_6df)
    cats = {"6dFGS": {}, "SDSS_EDD": {}, "OtherFP": {}, "TFR": {}, "SNIa": {}}
    for k in range(len(ind_pgc)):
        g = int(ind_1pgc[k])
        p = int(ind_pgc[k])
        if ind_is_6df[k] and np.isfinite(ind_edmfp[k]):
            cats["6dFGS"].setdefault(g, []).append((p, ind_dmfp[k], ind_edmfp[k]))
        if is_othfp[k] and np.isfinite(ind_edmfp[k]):
            cats["OtherFP"].setdefault(g, []).append((p, ind_dmfp[k], ind_edmfp[k]))
        if ind_is_sdss[k] and np.isfinite(ind_edmfp[k]) and np.isfinite(ind_sdss_zcmb[k]):
            dm_s = float(dmz_fn(ind_sdss_zcmb[k], 74.6) - 5.0 * ind_sdss_ldc[k] - 0.021)
            cats["SDSS_EDD"].setdefault(g, []).append((p, dm_s, ind_edmfp[k]))
        if np.isfinite(ind_dmtf[k]) and np.isfinite(ind_edmtf[k]):
            cats["TFR"].setdefault(g, []).append((p, ind_dmtf[k], ind_edmtf[k]))
        if np.isfinite(ind_dmsnia[k]) and np.isfinite(ind_edmsnia[k]):
            cats["SNIa"].setdefault(g, []).append((p, ind_dmsnia[k], ind_edmsnia[k]))

    print("  Strictly-disjoint-galaxy group overlaps (zero cosmic variance):")
    for c1, c2 in [("6dFGS", "TFR"), ("6dFGS", "SNIa"), ("6dFGS", "OtherFP"), ("SDSS_EDD", "TFR"), ("SDSS_EDD", "SNIa"), ("SDSS_EDD", "OtherFP"), ("TFR", "SNIa")]:
        diffs, errs = [], []
        for g in cats[c1]:
            if g not in cats[c2]:
                continue
            p1 = {x[0] for x in cats[c1][g]}
            p2 = {x[0] for x in cats[c2][g]}
            l1 = [x for x in cats[c1][g] if x[0] not in p2]
            l2 = [x for x in cats[c2][g] if x[0] not in p1]
            if not l1 or not l2:
                continue
            a1 = np.array([x[1] for x in l1]); s1 = np.array([x[2] for x in l1])
            a2 = np.array([x[1] for x in l2]); s2 = np.array([x[2] for x in l2])
            w1 = 1.0 / s1**2; m1 = np.sum(w1 * a1) / np.sum(w1); e1 = 1.0 / np.sqrt(np.sum(w1))
            w2 = 1.0 / s2**2; m2 = np.sum(w2 * a2) / np.sum(w2); e2 = 1.0 / np.sqrt(np.sum(w2))
            diffs.append(m1 - m2)
            errs.append(np.sqrt(e1**2 + e2**2))
        d_a, e_a = np.array(diffs), np.array(errs)
        w = 1.0 / e_a**2
        wm = float(np.sum(w * d_a) / np.sum(w))
        wse = float(1.0 / np.sqrt(np.sum(w)))
        c2r = float(np.sum(w * (d_a - wm)**2) / max(len(d_a) - 1, 1))
        wse_emp = wse * np.sqrt(max(c2r, 1.0))
        print(f"    {c1:8s} - {c2:8s} (N={len(d_a):3d}): wmean={wm:+.4f} +/- {wse_emp:.4f} mag ({wm/wse_emp:+.2f}s, chi2/dof={c2r:.2f})")

    # ------------------------------------------------------------------
    # MODULE 2: EH98 vs CAMB P(k), Bessel W_TH = j0 + j2, Dense vs FFT check
    # ------------------------------------------------------------------
    print("\n[MODULE 2] Power Spectrum Cross-Check, Exact Bessel Split & Operator Validation")
    kh_camb = D["camb_k"] / 0.6732
    Ph_camb = D["camb_P"] * (0.6732**3)
    Tk_cmp = eh98_transfer(kh_camb, Om=0.315, Ob=0.0493, h=0.6732)
    Pk_cmp = kh_camb**0.965 * Tk_cmp**2
    i_lin = int(np.argmin(np.abs(kh_camb - 0.01)))
    Pk_cmp *= Ph_camb[i_lin] / Pk_cmp[i_lin]
    for R in (50.0, 100.0, 150.0, 200.0):
        x = kh_camb * R
        W = 3.0 * (np.sin(x) - x * np.cos(x)) / x**3
        s_cb = float(np.sqrt(((100.0 * f0)**2 / (6.0 * np.pi**2)) * trapezoid(Ph_camb * W**2, kh_camb)))
        s_eh = float(np.sqrt(((100.0 * f0)**2 / (6.0 * np.pi**2)) * trapezoid(Pk_cmp * W**2, kh_camb)))
        rel = (s_eh / s_cb - 1.0) * 100.0
        assert abs(rel) < 1.5, f"EH98 vs CAMB mismatch at R={R}: {rel}%"
        print(f"  EH98 vs CAMB (R={R:3.0f} h^-1 Mpc): CAMB={s_cb:6.2f}, EH98={s_eh:6.2f} km/s (diff={rel:+.2f}%)")

    # Exact Bessel identity W_TH(x) = j0(x) + j2(x) (internal vs external linear bulk flow)
    rq, wr = np.polynomial.legendre.leggauss(64)
    rq = 0.5 * 150.0 * (rq + 1.0); wr = 0.5 * 150.0 * wr
    mq, wm = np.polynomial.legendre.leggauss(64)
    RR, MM = np.meshgrid(rq, mq, indexing="ij")
    x_t = 0.02 * 150.0
    W_int_num = float((0.5 / 150.0**3) * np.sum(np.outer(wr * rq**3, wm * mq) * np.sin(0.02 * RR * MM)) * 0.02)
    j0_t = np.sin(x_t) / x_t
    j1_t = (np.sin(x_t) / x_t - np.cos(x_t)) / x_t
    j2_t = (3.0 / x_t**3 - 1.0 / x_t) * np.sin(x_t) - 3.0 * np.cos(x_t) / x_t**2
    assert abs(W_int_num - j2_t) < 1e-14 and abs(3.0 * j1_t / x_t - (j0_t + j2_t)) < 1e-14
    print(f"  Exact Bessel split verified: |W_int_quad - j2(3)|={abs(W_int_num-j2_t):.2e}, |W_TH - (j0+j2)|={abs(3*j1_t/x_t-(j0_t+j2_t)):.2e}")

    print("  Planck 2018 internal (r<R: j2) vs external (r>R: j0) linear bulk-flow decomposition:")
    for R in (50.0, 100.0, 150.0, 200.0, 250.0):
        x = k_arr * R
        j0 = np.sin(x) / x
        j1 = (np.sin(x) / x - np.cos(x)) / x
        j2 = (3.0 / x**3 - 1.0 / x) * np.sin(x) - 3.0 * np.cos(x) / x**2
        W_th = 3.0 * j1 / x
        v_tot = float((PREF / 3.0) * trapezoid(Pk_arr * W_th**2, k_arr))
        v_int = float((PREF / 3.0) * trapezoid(Pk_arr * j2**2, k_arr))
        v_ext = float((PREF / 3.0) * trapezoid(Pk_arr * j0**2, k_arr))
        cov_ie = float((PREF / 3.0) * trapezoid(Pk_arr * j0 * j2, k_arr))
        print(f"    R={R:3.0f}: 1D_tot={np.sqrt(v_tot):5.1f} [3D={np.sqrt(3*v_tot):5.1f}] | 1D_ext={np.sqrt(v_ext):5.1f} ({v_ext/v_tot*100:4.1f}% var) | 1D_int={np.sqrt(v_int):5.1f} | corr={cov_ie/np.sqrt(v_int*v_ext):+.3f}")

    # Validate ExactFastVelCov against exact dense O(N^2) S on real N=1000 CF4 groups
    gl_r, gb_r = np.deg2rad(grp_glon), np.deg2rad(grp_glat)
    rhat_gal = np.column_stack([np.cos(gb_r) * np.cos(gl_r), np.cos(gb_r) * np.sin(gl_r), np.sin(gb_r)])
    r_z_grp = hDc_of_z(grp_v3k / C_LIGHT)
    pos_gal = r_z_grp[:, None] * rhat_gal
    diag_grp = (A_LN10_5 * grp_edm * grp_fv3k)**2 + 300.0**2

    rng = np.random.default_rng(42)
    sub = rng.choice(len(pos_gal), 1000, replace=False)
    S_dense_sub = dense_S_matrix(pos_gal[sub], rhat_gal[sub])
    op_sub = ExactFastVelCov(pos_gal[sub], rhat_gal[sub], diag_grp[sub], R_split=10.0, L0=700.0, N0=64, s_cut=42.0, workers=8)
    b_t = rhat_gal[sub, 0]
    err_Sv = float(np.linalg.norm(op_sub.matvec_S(b_t) - S_dense_sub @ b_t) / np.linalg.norm(S_dense_sub @ b_t))
    x_ex = np.linalg.solve(S_dense_sub + np.diag(diag_grp[sub]), b_t)
    x_fa = op_sub.solve_G(b_t, tol=1e-6)
    err_Ginv = float(np.linalg.norm(x_fa - x_ex) / np.linalg.norm(x_ex))
    assert err_Sv < 5e-4 and err_Ginv < 2.5e-3
    print(f"  ExactFastVelCov vs dense O(N^2) (N=1000 CF4 groups): rel_err(S@v)={err_Sv:.2e}, rel_err(G^-1 b)={err_Ginv:.2e}")

    # ------------------------------------------------------------------
    # MODULE 3: Full 6-Shell Nusser & Tully (2026, AJ 172, 333) + Calibration Covariance
    #           (Direct benchmark vs Sec. 6.3 2% 6dFGS-only + full 8-class hierarchical)
    # ------------------------------------------------------------------
    print("\n[MODULE 3] Full 6-Shell Nusser & Tully (2026, AJ 172, 333) + Calibration Covariance")
    ok_ind = (ind_vcmb > 0) & (ind_vcmb < 42000) & np.isfinite(ind_dm) & np.isfinite(ind_edm) & (ind_edm > 0)
    z_ind = np.where(ok_ind, ind_vcmb / C_LIGHT, 0.001)
    r_ind = hDc_of_z(z_ind)
    sgl_r, sgb_r = np.deg2rad(ind_sgl), np.deg2rad(ind_sgb)
    rhat_sg = np.column_stack([np.cos(sgb_r) * np.cos(sgl_r), np.cos(sgb_r) * np.sin(sgl_r), np.sin(sgb_r)])

    H0_REF = 74.9
    Ez_i = np.sqrt(Om0 * (1.0 + z_ind)**3 + Ol0)
    Dc_ref = (C_LIGHT / H0_REF) * (r_ind / (C_LIGHT / 100.0))
    DL_ref = (1.0 + z_ind) * Dc_ref
    DMz_ref = 5.0 * np.log10(DL_ref) + 25.0
    Hz_ref = H0_REF * Ez_i
    B_ref = 1.0 - (Hz_ref * Dc_ref) / (C_LIGHT * (1.0 + z_ind))
    K_ref = (Hz_ref / ((1.0 + z_ind) * B_ref)) * DL_ref

    # Exact Galactic -> Supergalactic rotation matrix verified from CF4 coordinates
    gl_i, gb_i = np.deg2rad(ind_glon[ok_ind][:2000]), np.deg2rad(ind_glat[ok_ind][:2000])
    G_ref = np.column_stack([np.cos(gb_i) * np.cos(gl_i), np.cos(gb_i) * np.sin(gl_i), np.sin(gb_i)])
    M_gal2sg = np.linalg.lstsq(G_ref, rhat_sg[ok_ind][:2000], rcond=None)[0].T
    assert np.max(np.abs(M_gal2sg @ M_gal2sg.T - np.eye(3))) < 1e-5

    has_nonfp = np.isfinite(ind_dmtf) | np.isfinite(ind_dmsnia) | (ind_omega[:, 5] > 0) | (ind_omega[:, 6] > 0) | (ind_omega[:, 7] > 0)

    def make_dm_edd(dmu_s):
        d_out = ind_dm.copy()
        m_rep = ind_is_sdss & (~has_nonfp) & (~ind_is_6df) & np.isfinite(ind_sdss_zcmb) & np.isfinite(ind_sdss_ldc)
        d_out[m_rep] = dmz_fn(ind_sdss_zcmb[m_rep], 74.6) - 5.0 * ind_sdss_ldc[m_rep] + dmu_s
        return d_out

    bins = [(40, 60), (60, 90), (90, 120), (120, 160), (160, 200), (200, 300)]
    in_40_300 = ok_ind & (r_ind >= 40.0) & (r_ind < 300.0)
    idx_all = np.where(in_40_300)[0]
    pos_all = r_ind[idx_all, None] * rhat_sg[idx_all]
    rhat_all = rhat_sg[idx_all]
    K_all = K_ref[idx_all]
    edm_all = ind_edm[idx_all]
    om_all = ind_omega[idx_all]
    r_all = r_ind[idx_all]

    fcov_ind = ExactFastVelCov(pos_all, rhat_all, R_split=10.0, L0=700.0, N0=64, s_cut=42.0, workers=8)
    A_stack = np.zeros((24, len(idx_all)))
    C_meas = np.zeros((24, 24))
    J_stack = np.zeros((24, 8))
    bin_counts = []
    for b_i, (rlo, rhi) in enumerate(bins):
        mb = (r_all >= rlo) & (r_all < rhi)
        bin_counts.append(int(mb.sum()))
        # Match Nusser & Tully (2026, AJ 172, 333, Eq. 7) velocity floor sigma_floor = 100 km/s
        sig_b = np.sqrt((K_all[mb] * A_LN10_5 * edm_all[mb])**2 + 100.0**2)
        w_b = 1.0 / sig_b**2
        X_b = np.column_stack([np.ones(mb.sum()), rhat_all[mb]])
        F_inv = np.linalg.inv((X_b.T * w_b) @ X_b)
        A_b = F_inv @ (X_b.T * w_b)
        A_stack[4 * b_i : 4 * b_i + 4, mb] = A_b
        C_meas[4 * b_i : 4 * b_i + 4, 4 * b_i : 4 * b_i + 4] = F_inv
        J_stack[4 * b_i : 4 * b_i + 4, :] = -A_b @ ((A_LN10_5 * K_all[mb])[:, None] * om_all[mb])

    SA_T = np.column_stack([fcov_ind.matvec_S(A_stack[j]) for j in range(24)])
    C_cv = 0.5 * (A_stack @ SA_T + (A_stack @ SA_T).T)
    C_pred = C_cv + C_meas
    assert np.all(np.linalg.eigvalsh(C_cv) > 0) and np.all(np.linalg.eigvalsh(C_pred) > 0)

    # Cross-check Bin 0 (40-60) C_cv against exact dense O(N^2) on a random 1000-galaxy subsample
    m0 = (r_all >= 40) & (r_all < 60)
    sub0 = rng.choice(np.where(m0)[0], 1000, replace=False)
    A0_sub = A_stack[:4, sub0]
    C0_dense = A0_sub @ dense_S_matrix(pos_all[sub0], rhat_all[sub0]) @ A0_sub.T
    op0_sub = ExactFastVelCov(pos_all[sub0], rhat_all[sub0], R_split=10.0, L0=700.0, N0=64, s_cut=42.0, workers=8)
    C0_fft = A0_sub @ np.column_stack([op0_sub.matvec_S(A0_sub[j]) for j in range(4)])
    err_c0 = float(np.linalg.norm(C0_fft - C0_dense) / np.linalg.norm(C0_dense))
    assert err_c0 < 2e-3
    print(f"  N(40-300)={len(idx_all)}, bin counts={bin_counts}; Bin 0 C_cv FFT vs dense rel_err={err_c0:.2e}")

    # Calibration covariance matrices:
    # 1) Direct Nusser & Tully (2026, AJ 172, 333, Sec. 6.3 & Eq. A14) 2% shared 6dFGS-only scale (sigma_D=0.02 -> 0.04343 mag)
    sig_mu_nt2pct = 0.02 / A_LN10_5
    Sig_nt63 = np.zeros((8, 8)); Sig_nt63[1, 1] = sig_mu_nt2pct**2
    # 2) Tully et al. (2023) Fig. 7 6dFGS-only width (0.048 mag = 2.21%, sigma_eta = 0.0096)
    Sig_6df8 = np.zeros((8, 8)); Sig_6df8[1, 1] = 0.048**2
    # 3) Full 8-class hierarchical relative calibration covariance (Tully et al. 2023 Figs. 7 & 16)
    Sig_rel8 = build_sigma_cal8(sig_glob=0.0, sig_6df=0.048)

    C_nt63 = C_pred + J_stack @ Sig_nt63 @ J_stack.T
    C_6df = C_pred + J_stack @ Sig_6df8 @ J_stack.T
    C_rel = C_pred + J_stack @ Sig_rel8 @ J_stack.T

    # Per-bin table at fiducial dmu_S = -0.035 (matches NT26 AJ Table 3 120-160 to 0.03s!)
    dm_35 = make_dm_edd(-0.035)
    beta_35 = A_stack @ (-K_all * A_LN10_5 * (dm_35[idx_all] - DMz_ref[idx_all]))
    j6_120 = J_stack[12:16, 1] * 0.048
    cos_nt26 = float(np.dot(beta_35[12:16], j6_120) / (np.linalg.norm(beta_35[12:16]) * np.linalg.norm(j6_120)))
    print(f"  120-160 6dFGS cal mode (0.048 mag = 2.21%) = ({j6_120[0]:+.1f}, {j6_120[1]:+.1f}, {j6_120[2]:+.1f}, {j6_120[3]:+.1f}) km/s | 4D cos alignment = {cos_nt26:+.4f} ({np.rad2deg(np.arccos(abs(cos_nt26))):.1f} deg)")

    print("  Per-bin All Individual (dmu_S=-0.035):")
    for b_i, (rlo, rhi) in enumerate(bins):
        sl = slice(4 * b_i, 4 * b_i + 4)
        slV = slice(4 * b_i + 1, 4 * b_i + 4)
        b4 = beta_35[sl]; b3 = beta_35[slV]
        pV0 = float(chi2.sf(b3 @ np.linalg.solve(C_pred[slV, slV], b3), 3))
        pmV0 = float(chi2.sf(b4 @ np.linalg.solve(C_pred[sl, sl], b4), 4))
        pVn = float(chi2.sf(b3 @ np.linalg.solve(C_nt63[slV, slV], b3), 3))
        pmVn = float(chi2.sf(b4 @ np.linalg.solve(C_nt63[sl, sl], b4), 4))
        pV6 = float(chi2.sf(b3 @ np.linalg.solve(C_6df[slV, slV], b3), 3))
        pmV6 = float(chi2.sf(b4 @ np.linalg.solve(C_6df[sl, sl], b4), 4))
        pVr = float(chi2.sf(b3 @ np.linalg.solve(C_rel[slV, slV], b3), 3))
        pmVr = float(chi2.sf(b4 @ np.linalg.solve(C_rel[sl, sl], b4), 4))
        zX0 = b4[1] / np.sqrt(C_pred[4 * b_i + 1, 4 * b_i + 1])
        zXr = b4[1] / np.sqrt(C_rel[4 * b_i + 1, 4 * b_i + 1])
        print(f"    [{rlo:3d}-{rhi:3d}] N={bin_counts[b_i]:5d}: m={b4[0]:+6.1f} V=({b4[1]:+6.1f},{b4[2]:+6.1f},{b4[3]:+6.1f}) |V|={np.linalg.norm(b3):5.1f} | base {nsig(pV0):.2f}/{nsig(pmV0):.2f}s -> NT26-6.3(2%) {nsig(pVn):.2f}/{nsig(pmVn):.2f}s -> +6dF(0.048) {nsig(pV6):.2f}/{nsig(pmV6):.2f}s -> +RelCal {nsig(pVr):.2f}/{nsig(pmVr):.2f}s (pV={pVr:.5f}, pmV={pmVr:.5f}, zX:{zX0:+.2f}->{zXr:+.2f})")

    # Direct benchmark against Nusser & Tully (2026, AJ 172, 333, Sec. 6.3):
    # Published AJ Sec. 6.3 (2% 6dFGS-only): 90-120: 3.1/3.1 -> 2.6/2.4s; 120-160: 3.4/3.9 -> 2.1/1.9s; 6-shell: 2.3/2.4 -> 1.2/1.1s
    v4 = [4 * b + c for b in range(4) for c in (1, 2, 3)]
    m4 = list(range(16))
    v6 = [4 * b + c for b in range(6) for c in (1, 2, 3)]
    m6 = list(range(24))
    x6 = [4 * b + 1 for b in range(6)]

    s120V_nt63 = nsig(chi2.sf(beta_35[13:16] @ np.linalg.solve(C_nt63[13:16, 13:16], beta_35[13:16]), 3))
    s120m_nt63 = nsig(chi2.sf(beta_35[12:16] @ np.linalg.solve(C_nt63[12:16, 12:16], beta_35[12:16]), 4))
    s6V_nt63 = nsig(chi2.sf(beta_35[v6] @ np.linalg.solve(C_nt63[np.ix_(v6, v6)], beta_35[v6]), 18))
    s6m_nt63 = nsig(chi2.sf(beta_35[m6] @ np.linalg.solve(C_nt63[np.ix_(m6, m6)], beta_35[m6]), 24))
    assert abs(s120V_nt63 - 2.1) < 0.1 and abs(s120m_nt63 - 1.9) < 0.1, f"NT26 Sec 6.3 120-160 mismatch: {s120V_nt63}, {s120m_nt63}"
    assert abs(s6V_nt63 - 1.2) < 0.15 and abs(s6m_nt63 - 1.1) < 0.15, f"NT26 Sec 6.3 6-shell mismatch: {s6V_nt63}, {s6m_nt63}"
    print(f"  Direct benchmark vs Nusser & Tully (2026, AJ 172, 333, Sec. 6.3, 2% 6dFGS-only = {sig_mu_nt2pct:.4f} mag):")
    print(f"    120-160: reproduced {s120V_nt63:.2f}s / {s120m_nt63:.2f}s vs AJ Sec. 6.3 published 2.1s / 1.9s")
    print(f"    6-shell: reproduced {s6V_nt63:.2f}s / {s6m_nt63:.2f}s vs AJ Sec. 6.3 published 1.2s / 1.1s")

    # Direct check on Nusser & Tully (2026) published 120-160 vector:
    # AJ 172, 333 Eq. (26) & Table 8: m=+270+-40, V_SGX=-560, |V|=630+-80 (arXiv v1 unrounded: m=+275+-43, V_SGX=-556, |V|=628+-82; Fig. 3: V_SGY~-178, V_SGZ~-228)
    for v_lbl, beta_nt_pub in [
        ("NT26 AJ 172, 333 rounded (270,-560,-178,-228)", np.array([270.0, -560.0, -178.0, -228.0])),
        ("NT26 arXiv v1 unrounded  (275,-556,-178,-228)", np.array([275.0, -556.0, -178.0, -228.0])),
    ]:
        C120_0 = C_pred[12:16, 12:16]
        C120_n = C_nt63[12:16, 12:16]
        C120_6 = C_6df[12:16, 12:16]
        C120_r = C_rel[12:16, 12:16]
        C120_c30 = C120_0 + J_stack[12:16] @ build_sigma_cal8(0.0, sig_6df=0.030) @ J_stack[12:16].T
        cos_pub_nt = float(np.dot(beta_nt_pub, j6_120) / (np.linalg.norm(beta_nt_pub) * np.linalg.norm(j6_120)))
        print(f"  Direct check on {v_lbl} (cos_4D={cos_pub_nt:+.4f}):")
        for lbl, Cm in [("Baseline", C120_0), ("+NT26-6.3(2%)", C120_n), ("+6dF(0.048)", C120_6), ("+RelCal", C120_r), ("+Cons30", C120_c30)]:
            pV = float(chi2.sf(beta_nt_pub[1:] @ np.linalg.solve(Cm[1:, 1:], beta_nt_pub[1:]), 3))
            pmV = float(chi2.sf(beta_nt_pub @ np.linalg.solve(Cm, beta_nt_pub), 4))
            print(f"    {lbl:14s}: pV={pV:.5f} ({nsig(pV):.2f}s) | pmV={pmV:.5f} ({nsig(pmV):.2f}s)")

    # Cross-bin tests, sensitivity sweep & joint relative zero-point posterior fit
    print("  Global cross-bin tests & sensitivity sweep:")
    for dmu_s in (-0.035, -0.021, 0.000):
        dm_e = make_dm_edd(dmu_s)
        be = A_stack @ (-K_all * A_LN10_5 * (dm_e[idx_all] - DMz_ref[idx_all]))
        cases = [
            ("Baseline", C_pred),
            ("+NT26-6.3(2% 6dF)", C_nt63),
            ("+6dF-only(0.048)", C_6df),
            ("+RelCal(0.048,fid)", C_rel),
            ("+RelCal(0.048,r=0)", C_pred + J_stack @ build_sigma_cal8(0.0, 0.048, 0.017, 0.017, 0.0, 0.0) @ J_stack.T),
            ("+RelCal(0.048,r=.8)", C_pred + J_stack @ build_sigma_cal8(0.0, 0.048, 0.017, 0.017, 0.8, 0.8) @ J_stack.T),
            ("+Cons30(0.030)", C_pred + J_stack @ build_sigma_cal8(0.0, 0.030, 0.017, 0.017, 0.4, 0.4) @ J_stack.T),
            ("+Min20(0.020)", C_pred + J_stack @ build_sigma_cal8(0.0, 0.020, 0.017, 0.017, 0.4, 0.4) @ J_stack.T),
        ]
        for lbl, Ct in cases:
            if dmu_s != -0.035 and lbl in ("+6dF-only(0.048)", "+RelCal(0.048,r=0)", "+RelCal(0.048,r=.8)", "+Min20(0.020)"):
                continue
            pV4 = float(chi2.sf(be[v4] @ np.linalg.solve(Ct[np.ix_(v4, v4)], be[v4]), 12))
            pm4 = float(chi2.sf(be[m4] @ np.linalg.solve(Ct[np.ix_(m4, m4)], be[m4]), 16))
            pV6 = float(chi2.sf(be[v6] @ np.linalg.solve(Ct[np.ix_(v6, v6)], be[v6]), 18))
            pm6 = float(chi2.sf(be[m6] @ np.linalg.solve(Ct[np.ix_(m6, m6)], be[m6]), 24))
            pX6 = float(chi2.sf(be[x6] @ np.linalg.solve(Ct[np.ix_(x6, x6)], be[x6]), 6))
            print(f"    dmuS={dmu_s:+.3f} {lbl:19s}: 4b pV={pV4:.4f}({nsig(pV4):.2f}s) pmV={pm4:.4f}({nsig(pm4):.2f}s) | 6b pV={pV6:.4f}({nsig(pV6):.2f}s) pmV={pm6:.4f}({nsig(pm6):.2f}s) pSGX={pX6:.5f}({nsig(pX6):.2f}s)")
        if dmu_s in (-0.035, -0.021):
            j6 = J_stack[:, 1]
            Cib = np.linalg.solve(C_pred, be)
            Cij = np.linalg.solve(C_pred, j6)
            vf = float(1.0 / (j6 @ Cij)); df = float(vf * (j6 @ Cib))
            vm = float(1.0 / (j6 @ Cij + 1.0 / 0.048**2)); dm_m = float(vm * (j6 @ Cib))
            c2_0 = float(be @ Cib); c2_f = float((be - df * j6) @ np.linalg.solve(C_pred, be - df * j6))
            print(f"    >> 1-param 6dF ZP fit (dmuS={dmu_s:+.3f}): free={df:+.4f}+/-{np.sqrt(vf):.4f} mag (chi2_24: {c2_0:.2f}->{c2_f:.2f}, dchi2={c2_0-c2_f:.2f}, p_res={chi2.sf(c2_f,23):.3f}); MAP={dm_m:+.4f}+/-{np.sqrt(vm):.4f} mag ({dm_m/0.048:+.2f} sigma_prior)")

    # Multi-tracer check in 90-120 South Shapley region (Dec<0, SGX<0)
    print("  90-120 h^-1 Mpc South-Shapley octant (Dec<0, SGX<0) multi-tracer cross-check:")
    m_ss = ok_ind & (r_ind >= 90.0) & (r_ind < 120.0) & (ind_dec < 0.0) & (rhat_sg[:, 0] < 0.0)
    for nm, cm, dmc, edmc in [
        ("TFR  ", np.isfinite(ind_dmtf), ind_dmtf, ind_edmtf),
        ("6dFGS", ind_is_6df, ind_dmfp, ind_edmfp),
        ("SN Ia", np.isfinite(ind_dmsnia), ind_dmsnia, ind_edmsnia),
    ]:
        mk = m_ss & cm & np.isfinite(dmc) & np.isfinite(edmc)
        u_k = -K_ref[mk] * A_LN10_5 * (dmc[mk] - DMz_ref[mk])
        w_k = 1.0 / ((K_ref[mk] * A_LN10_5 * edmc[mk])**2 + 100.0**2)
        wm = float(np.sum(w_k * u_k) / np.sum(w_k)); we = float(1.0 / np.sqrt(np.sum(w_k)))
        print(f"    {nm}: N={mk.sum():4d}, <u_w> = {wm:+6.1f} +/- {we:3.0f} km/s")

    # ------------------------------------------------------------------
    # MODULE 4: Full 38,004-Group Peery MV + Multi-Survey ZP-Invariant MV
    #           (exact shared-solve linear algebra + NT26-2% & Whitford-0.085mag checks)
    # ------------------------------------------------------------------
    print("\n[MODULE 4] Full 38,004-Group Peery MV & Multi-Survey ZP-Invariant MV")
    t_m4 = time.time()
    op_grp = ExactFastVelCov(pos_gal, rhat_gal, diag_grp, R_split=10.0, L0=700.0, N0=64, s_cut=42.0, workers=1)
    dm_fv = 5.0 * np.log10(grp_fv3k / 74.6) + 25.0
    v_edd21 = -grp_fv3k * A_LN10_5 * (grp_dm_edd21 - dm_fv)
    v_edd35 = -grp_fv3k * A_LN10_5 * (grp_dm_edd35 - dm_fv)
    v_flip0 = -grp_fv3k * A_LN10_5 * (grp_dm_flip0 - dm_fv)

    # Linear-theory LOS velocity on CF4 groups from optical/redshift-survey Shapley + Vela
    def vel_sphere(pos_pts, r_a, dM_h, R_a):
        dr = r_a[None, :] - pos_pts
        dist = np.linalg.norm(dr, axis=1)
        fac = np.where(dist < R_a, 1.0 / R_a**3, 1.0 / np.maximum(dist**3, 1e-12))
        return (COEF_VEL * dM_h) * fac[:, None] * dr

    r_shap_gal = 145.0 * lb_to_gal(312.0, 31.0)
    r_vela_gal = 189.0 * lb_to_gal(266.0, 1.0)
    v_sv_fid = np.einsum("ij,ij->i", vel_sphere(pos_gal, r_shap_gal, 3.7e16, 30.0) + vel_sphere(pos_gal, r_vela_gal, 5.0e16, 40.0), rhat_gal)
    v_sv_hi  = np.einsum("ij,ij->i", vel_sphere(pos_gal, r_shap_gal, 5.0e16, 35.0) + vel_sphere(pos_gal, r_vela_gal, 10.0e16, 50.0), rhat_gal)

    # Shared CG solves in parallel threads (scipy FFT + CSR SpMV release the GIL!):
    sol_c = op_grp.solve_G_batch(
        [rhat_gal[:, 0], rhat_gal[:, 1], rhat_gal[:, 2], grp_fv3k,
         grp_fv3k * grp_omega[:, 0], grp_fv3k * grp_omega[:, 1], grp_fv3k * grp_omega[:, 3]],
        tol=2e-4, max_threads=7,
    )
    Ginv_rhat = np.column_stack(sol_c[:3])
    Ginv_fv, Ginv_s0, Ginv_s1, Ginv_s3 = sol_c[3], sol_c[4], sol_c[5], sol_c[6]
    Ginv_soth = Ginv_fv - Ginv_s0 - Ginv_s1 - Ginv_s3  # exact linearity: omega_0 + omega_1 + omega_3 + omega_oth = 1!

    C_peery = np.column_stack([rhat_gal, grp_fv3k])
    Ginv_C_peery = np.column_stack([Ginv_rhat, Ginv_fv])
    T_peery = np.vstack([np.eye(3), np.zeros((1, 3))])
    Inv_peery = np.linalg.inv(C_peery.T @ Ginv_C_peery)

    om_oth = grp_omega[:, 2] + grp_omega[:, 4] + grp_omega[:, 5] + grp_omega[:, 6] + grp_omega[:, 7]
    C_mzp = np.column_stack([rhat_gal, grp_fv3k * grp_omega[:, 0], grp_fv3k * grp_omega[:, 1], grp_fv3k * grp_omega[:, 3], grp_fv3k * om_oth])
    Ginv_C_mzp = np.column_stack([Ginv_rhat, Ginv_s0, Ginv_s1, Ginv_s3, Ginv_soth])
    T_mzp = np.vstack([np.eye(3), np.zeros((4, 3))])
    Inv_mzp = np.linalg.inv(C_mzp.T @ Ginv_C_mzp)

    radii = (100.0, 150.0, 200.0)
    Ginv_Q_dict = {}
    prev_Q = [None, None, None]
    for R in radii:
        q_fn, _ = build_q_func(R)
        Q_mat = rhat_gal * q_fn(r_z_grp)[:, None]
        sol_q = op_grp.solve_G_batch([Q_mat[:, j] for j in range(3)], tol=2e-4, x0_list=prev_Q, max_threads=3)
        prev_Q = sol_q
        Ginv_Q_dict[R] = np.column_stack(sol_q)

    Sig_cons8 = build_sigma_cal8(sig_glob=0.0, sig_6df=0.030)
    # Whitford et al. (2023, Sec. 4.3.3) tested deterministic relative offset:
    # sigma_eta = 0.017 in log10 distance ratio => delta_mu = 5 * 0.017 = 0.085 mag (5x Tully+23 Fig. 16's 0.017 mag = 0.0034 dex)
    DMU_WHITFORD = 5.0 * 0.017  # 0.085 mag

    def eval_mv_mode(mode_name, C_m, Ginv_Cm, T_m, Inv_m, is_peery):
        print(f"\n  --- {mode_name} ---")
        W_store = {}
        SW_store = {}
        J_store = {}
        for R in radii:
            Gq = Ginv_Q_dict[R]
            W_T = Gq - Ginv_Cm @ (Inv_m @ (C_m.T @ Gq - T_m))
            W = W_T.T
            SW_T = np.column_stack([op_grp.matvec_S(W_T[:, j]) for j in range(3)])
            R_cv = 0.5 * (W @ SW_T + (W @ SW_T).T)
            R_meas = W @ (diag_grp[:, None] * W_T)
            R_tot = R_cv + R_meas
            J_mv = -W @ ((A_LN10_5 * grp_fv3k)[:, None] * grp_omega)
            W_store[R] = W; SW_store[R] = SW_T; J_store[R] = J_mv

            # Algebraic zero-point constraint checks
            sum_err = float(np.max(np.abs(J_mv.sum(axis=1))))
            assert sum_err < 1e-8, f"Sum rule violated: {sum_err}"
            mzp_err = 0.0
            if not is_peery:
                # SDSS (col 0), 6dFGS (col 1), TFR (col 3), and combined Other block must be individually zero
                j_other = J_mv[:, 2] + J_mv[:, 4] + J_mv[:, 5] + J_mv[:, 6] + J_mv[:, 7]
                mzp_err = float(max(np.max(np.abs(J_mv[:, [0, 1, 3]])), np.max(np.abs(j_other))))
                assert mzp_err < 1e-8, f"Multi-ZP invariance violated: {mzp_err}"

            m1d = float(np.sqrt(np.mean(np.diag(R_meas))))
            c1d = float(np.sqrt(np.mean(np.diag(R_cv))))
            if is_peery:
                print(f"    R={R:3.0f} h^-1 Mpc (meas_1D={m1d:.2f}, cv_1D={c1d:.1f}, max|sum_s J|={sum_err:.1e}):")
            else:
                print(f"    R={R:3.0f} h^-1 Mpc (meas_1D={m1d:.2f}, cv_1D={c1d:.1f}, max|sum_s J|={sum_err:.1e}, max|J_4blk|={mzp_err:.1e}):")
            if is_peery:
                v6 = J_mv[:, 1] * 0.048; a6, l6, b6 = gal_to_lb(v6)
                vs = J_mv[:, 0] * 0.048; a_s, ls, bs = gal_to_lb(vs)
                v6_w = J_mv[:, 1] * DMU_WHITFORD; a6_w, l6_w, b6_w = gal_to_lb(v6_w)
                vt_w = J_mv[:, 3] * DMU_WHITFORD; at_w, lt_w, bt_w = gal_to_lb(vt_w)
                print(f"      du(6dF  +0.048 mag [Fig.7 1s]) = {a6:5.1f} km/s (l={l6:5.1f}, b={b6:+5.1f}) | du(SDSS +0.048) = {a_s:5.1f} (l={ls:5.1f}, b={bs:+5.1f})")
                print(f"      du(Whitford Sec.4.3.3 sig_eta=0.017 -> 0.085 mag): 6dF={a6_w:5.1f} km/s ({l6_w:5.1f},{b6_w:+5.1f}) | TFR={at_w:5.1f} km/s ({lt_w:5.1f},{bt_w:+5.1f})")

            for vnm, varr in [("v_WF(EDD-21)", v_edd21), ("v_WF(EDD-35)", v_edd35), ("v_WF(flip-0)", v_flip0)]:
                u = W @ varr
                amp, l_u, b_u = gal_to_lb(u)
                c0 = float(u @ np.linalg.solve(R_tot, u))
                cn = float(u @ np.linalg.solve(R_tot + J_mv @ Sig_nt63 @ J_mv.T, u))
                c6 = float(u @ np.linalg.solve(R_tot + J_mv @ Sig_6df8 @ J_mv.T, u))
                cr = float(u @ np.linalg.solve(R_tot + J_mv @ Sig_rel8 @ J_mv.T, u))
                cw = float(u @ np.linalg.solve(R_cv + 3.78 * R_meas, u))
                cwr = float(u @ np.linalg.solve(R_cv + 3.78 * R_meas + J_mv @ Sig_rel8 @ J_mv.T, u))
                print(f"      {vnm:12s}: |u|={amp:5.1f} ({l_u:5.1f},{b_u:+5.1f}) | base:{c0:5.2f}({nsig(chi2.sf(c0,3)):.2f}s) | +NT2%:{cn:5.2f}({nsig(chi2.sf(cn,3)):.2f}s) | +6dF:{c6:5.2f}({nsig(chi2.sf(c6,3)):.2f}s) | +Rel:{cr:5.2f}({nsig(chi2.sf(cr,3)):.2f}s) | W3.78:{cw:5.2f}({nsig(chi2.sf(cw,3)):.2f}s) | W+Rel:{cwr:5.2f}({nsig(chi2.sf(cwr,3)):.2f}s)")
            if not is_peery:
                # Verify invariance to Whitford+2023 Sec. 4.3.3 0.085 mag (sigma_eta=0.017) shifts on BOTH 6dFGS and TFR, and to pure SDSS constant offset (EDD-35 vs flip-0)
                dv_6df_w = -(A_LN10_5 * grp_fv3k) * grp_omega[:, 1] * DMU_WHITFORD
                dv_tfr_w = -(A_LN10_5 * grp_fv3k) * grp_omega[:, 3] * DMU_WHITFORD
                assert float(np.linalg.norm(W @ dv_6df_w)) < 1e-8
                assert float(np.linalg.norm(W @ dv_tfr_w)) < 1e-8
                diff_zp = float(np.linalg.norm(W @ (v_edd35 - v_flip0)))
                assert diff_zp < 0.05, f"Multi-ZP not invariant to SDSS shift: {diff_zp}"

            # Direct check on Watkins et al. (2023, MNRAS 524, 1885 / CosmoVerse Table 3) published vectors:
            # R=150: 395+-29 km/s toward (l=297+-4, b=-4+-3); R=200: 427+-37 km/s toward (l=298+-5, b=-7+-4)
            if is_peery and R in (150.0, 200.0):
                u_pub = (395.0 * lb_to_gal(297.0, -4.0)) if R == 150.0 else (427.0 * lb_to_gal(298.0, -7.0))
                cos6 = float(np.dot(u_pub, J_mv[:, 1]) / (np.linalg.norm(u_pub) * np.linalg.norm(J_mv[:, 1])))
                c0 = float(u_pub @ np.linalg.solve(R_tot, u_pub))
                cn = float(u_pub @ np.linalg.solve(R_tot + J_mv @ Sig_nt63 @ J_mv.T, u_pub))
                c6 = float(u_pub @ np.linalg.solve(R_tot + J_mv @ Sig_6df8 @ J_mv.T, u_pub))
                cr = float(u_pub @ np.linalg.solve(R_tot + J_mv @ Sig_rel8 @ J_mv.T, u_pub))
                cc = float(u_pub @ np.linalg.solve(R_tot + J_mv @ Sig_cons8 @ J_mv.T, u_pub))
                cwr = float(u_pub @ np.linalg.solve(R_cv + 3.78 * R_meas + J_mv @ Sig_rel8 @ J_mv.T, u_pub))
                print(f"      WATKINS23 PUB ({np.linalg.norm(u_pub):.0f}): cos(u,J_6dF)={cos6:+.3f} | base:{c0:5.2f}({nsig(chi2.sf(c0,3)):.2f}s) | +NT2%:{cn:5.2f}({nsig(chi2.sf(cn,3)):.2f}s) | +6dF:{c6:5.2f}({nsig(chi2.sf(c6,3)):.2f}s) | +Rel:{cr:5.2f}({nsig(chi2.sf(cr,3)):.2f}s) | +Cons30:{cc:5.2f}({nsig(chi2.sf(cc,3)):.2f}s) | W+Rel:{cwr:5.2f}({nsig(chi2.sf(cwr,3)):.2f}s)")

            # Linear-theory Shapley + Vela propagation through MV weights
            u_obs = W @ v_edd21
            for sv_lbl, v_sv in [("Shap+Vela fid", v_sv_fid), ("Shap+Vela hi ", v_sv_hi)]:
                u_sv = W @ v_sv
                res = u_obs - u_sv
                a_sv, l_sv, b_sv = gal_to_lb(u_sv)
                c_res = float(res @ np.linalg.solve(R_tot, res))
                c_resw = float(res @ np.linalg.solve(R_cv + 3.78 * R_meas, res))
                print(f"      MV({sv_lbl})={a_sv:5.1f}({l_sv:5.1f},{b_sv:+5.1f}) -> |obs-SV|={np.linalg.norm(res):5.1f}, c2={c_res:5.2f}({nsig(chi2.sf(c_res,3)):.2f}s) [W3.78:{c_resw:5.2f}({nsig(chi2.sf(c_resw,3)):.2f}s)]")

            # Hemispheric radial contribution profile at R=200 (Watkins+2026 Fig. 9 analog)
            if is_peery and R == 200.0:
                uhat = u_obs / np.linalg.norm(u_obs)
                w_proj = uhat @ W
                cos_th = rhat_gal @ uhat
                dv_6df = -(A_LN10_5 * grp_fv3k) * grp_omega[:, 1] * (-0.048)
                print("      Hemispheric radial contribution profile at R=200 along uhat:")
                tot_cal_fwd, tot_cal_80_160 = 0.0, 0.0
                for rlo, rhi in [(0, 40), (40, 80), (80, 120), (120, 160), (160, 200), (200, 300)]:
                    ms = (r_z_grp >= rlo) & (r_z_grp < rhi)
                    mf = ms & (cos_th > 0); mb = ms & (cos_th <= 0)
                    of = float(np.sum(w_proj[mf] * v_edd21[mf])); ob = float(np.sum(w_proj[mb] * v_edd21[mb]))
                    cf = float(np.sum(w_proj[mf] * dv_6df[mf])); cb = float(np.sum(w_proj[mb] * dv_6df[mb]))
                    tot_cal_fwd += cf
                    if rlo in (80, 120):
                        tot_cal_80_160 += cf
                    print(f"        [{rlo:3d},{rhi:3d}]: obs_fwd={of:+6.1f}, obs_bwd={ob:+6.1f} | dmu_6dF(-0.048): cal_fwd={cf:+5.1f}, cal_bwd={cb:+5.1f}")
                print(f"        Fraction of 6dFGS cal fwd power in [80,160]: {tot_cal_80_160/tot_cal_fwd*100:.1f}%")

        # Joint 6-dof (R=150, R=200) cross-radius test!
        W6 = np.vstack([W_store[150.0], W_store[200.0]])
        SW6_T = np.column_stack([SW_store[150.0], SW_store[200.0]])
        J6 = np.vstack([J_store[150.0], J_store[200.0]])
        R6_cv = 0.5 * (W6 @ SW6_T + (W6 @ SW6_T).T)
        R6_meas = W6 @ (diag_grp[:, None] * W6.T)
        R6_tot = R6_cv + R6_meas
        corr150_200 = [float(R6_tot[i, i + 3] / np.sqrt(R6_tot[i, i] * R6_tot[i + 3, i + 3])) for i in range(3)]
        u6 = W6 @ v_edd21
        c6_0 = float(u6 @ np.linalg.solve(R6_tot, u6))
        c6_n = float(u6 @ np.linalg.solve(R6_tot + J6 @ Sig_nt63 @ J6.T, u6))
        c6_r = float(u6 @ np.linalg.solve(R6_tot + J6 @ Sig_rel8 @ J6.T, u6))
        c6_wr = float(u6 @ np.linalg.solve(R6_cv + 3.78 * R6_meas + J6 @ Sig_rel8 @ J6.T, u6))
        print(f"    Joint 6-dof (150,200) EDD-21 [corr={np.round(corr150_200,3)}]: base chi2_6={c6_0:.2f}({nsig(chi2.sf(c6_0,6)):.2f}s) | +NT2%:{c6_n:.2f}({nsig(chi2.sf(c6_n,6)):.2f}s) | +Rel:{c6_r:.2f}({nsig(chi2.sf(c6_r,6)):.2f}s) | W+Rel:{c6_wr:.2f}({nsig(chi2.sf(c6_wr,6)):.2f}s)")
        if is_peery:
            u6_pub = np.concatenate([395.0 * lb_to_gal(297.0, -4.0), 427.0 * lb_to_gal(298.0, -7.0)])
            cp_0 = float(u6_pub @ np.linalg.solve(R6_tot, u6_pub))
            cp_n = float(u6_pub @ np.linalg.solve(R6_tot + J6 @ Sig_nt63 @ J6.T, u6_pub))
            cp_r = float(u6_pub @ np.linalg.solve(R6_tot + J6 @ Sig_rel8 @ J6.T, u6_pub))
            cp_wr = float(u6_pub @ np.linalg.solve(R6_cv + 3.78 * R6_meas + J6 @ Sig_rel8 @ J6.T, u6_pub))
            print(f"    Joint 6-dof (150,200) WATKINS23 PUB: base chi2_6={cp_0:.2f}({nsig(chi2.sf(cp_0,6)):.2f}s) | +NT2%:{cp_n:.2f}({nsig(chi2.sf(cp_n,6)):.2f}s) | +Rel:{cp_r:.2f}({nsig(chi2.sf(cp_r,6)):.2f}s) | W+Rel:{cp_wr:.2f}({nsig(chi2.sf(cp_wr,6)):.2f}s)")

    eval_mv_mode("ALL CF4 GROUPS (Standard Peery MV)", C_peery, Ginv_C_peery, T_peery, Inv_peery, True)
    eval_mv_mode("ALL CF4 GROUPS (Multi-Survey ZP-Invariant MV)", C_mzp, Ginv_C_mzp, T_mzp, Inv_mzp, False)
    print(f"  [Module 4 runtime: {time.time()-t_m4:.1f}s]")

    # ------------------------------------------------------------------
    # MODULE 5: Full 4-Survey Leave-One-Out Jackknife (Peery MV & Multi-ZP MV, R=150, 200)
    # ------------------------------------------------------------------
    print("\n[MODULE 5] Full 4-Survey Leave-One-Out Jackknife (Peery MV vs Multi-ZP MV, R=150, 200)")
    t_m5 = time.time()
    loo_specs = [
        ("MINUS 6dFGS", grp_omega[:, 1] < 0.5, 1),
        ("MINUS SDSS ", grp_omega[:, 0] < 0.5, 0),
        ("MINUS TFR  ", grp_omega[:, 3] < 0.5, 3),
        ("MINUS SNIa ", grp_omega[:, 4] < 0.5, 4),
    ]
    peery_loo_200, mzp_loo_200 = [], []
    idx_map = {0: 4, 1: 5, 3: 6}
    for s_lbl, mask_s, drop_col in loo_specs:
        op_s = op_grp.subset(mask_s)
        om_s = grp_omega[mask_s]
        fv_s = grp_fv3k[mask_s]
        rh_s = rhat_gal[mask_s]
        dg_s = diag_grp[mask_s]
        keep_cols = [c for c in (0, 1, 3) if c != drop_col]

        rhs_c = [rh_s[:, 0], rh_s[:, 1], rh_s[:, 2], fv_s] + [fv_s * om_s[:, c] for c in keep_cols]
        x0_c = [sol_c[0][mask_s], sol_c[1][mask_s], sol_c[2][mask_s], sol_c[3][mask_s]] + [sol_c[idx_map[c]][mask_s] for c in keep_cols]
        sol_cs = op_s.solve_G_batch(rhs_c, tol=2e-4, x0_list=x0_c, max_threads=len(rhs_c))
        Ginv_rh_s = np.column_stack(sol_cs[:3])
        Ginv_fv_s = sol_cs[3]
        Ginv_ks_s = sol_cs[4:]
        Ginv_oth_s = Ginv_fv_s - sum(Ginv_ks_s)

        C_ps = np.column_stack([rh_s, fv_s])
        GC_ps = np.column_stack([Ginv_rh_s, Ginv_fv_s])
        Inv_ps = np.linalg.inv(C_ps.T @ GC_ps)

        om_oth_s = 1.0 - sum(om_s[:, c] for c in keep_cols)
        C_ms = np.column_stack([rh_s] + [fv_s * om_s[:, c] for c in keep_cols] + [fv_s * om_oth_s])
        GC_ms = np.column_stack([Ginv_rh_s] + Ginv_ks_s + [Ginv_oth_s])
        T_ms = np.vstack([np.eye(3), np.zeros((len(keep_cols) + 1, 3))])
        Inv_ms = np.linalg.inv(C_ms.T @ GC_ms)

        for R in (150.0, 200.0):
            q_fn, _ = build_q_func(R)
            Q_s = rh_s * q_fn(r_z_grp[mask_s])[:, None]
            x0_q = [Ginv_Q_dict[R][mask_s, j] for j in range(3)]
            Gq_s = np.column_stack(op_s.solve_G_batch([Q_s[:, j] for j in range(3)], tol=2e-4, x0_list=x0_q, max_threads=3))
            for mnm, Cm, GCm, Tm, Invm, is_p in [
                ("Peery  ", C_ps, GC_ps, T_peery, Inv_ps, True),
                ("MultiZP", C_ms, GC_ms, T_ms, Inv_ms, False),
            ]:
                W_T = Gq_s - GCm @ (Invm @ (Cm.T @ Gq_s - Tm))
                W = W_T.T
                SW_T = np.column_stack([op_s.matvec_S(W_T[:, j]) for j in range(3)])
                R_cv = 0.5 * (W @ SW_T + (W @ SW_T).T)
                R_meas = W @ (dg_s[:, None] * W_T)
                R_tot = R_cv + R_meas
                if not is_p:
                    J_chk = -W @ ((A_LN10_5 * fv_s)[:, None] * om_s)
                    assert float(np.max(np.abs(J_chk[:, keep_cols]))) < 1e-8, f"LOO Multi-ZP invariance failed on {s_lbl}"
                u21 = W @ v_edd21[mask_s]; a21, l21, b21 = gal_to_lb(u21)
                u35 = W @ v_edd35[mask_s]; a35, l35, b35 = gal_to_lb(u35)
                c0 = float(u21 @ np.linalg.solve(R_tot, u21))
                cw = float(u21 @ np.linalg.solve(R_cv + 3.78 * R_meas, u21))
                c0_35 = float(u35 @ np.linalg.solve(R_tot, u35))
                if R == 200.0:
                    (peery_loo_200 if is_p else mzp_loo_200).append(a21)
                print(f"  {s_lbl} (N={mask_s.sum():5d}) R={R:3.0f} {mnm}: EDD21={a21:5.1f}({l21:5.1f},{b21:+5.1f}) [EDD35={a35:5.1f}({l35:5.1f},{b35:+5.1f}), c2={c0_35:5.2f}({nsig(chi2.sf(c0_35,3)):.2f}s)] | base:{c0:5.2f}({nsig(chi2.sf(c0,3)):.2f}s) | W3.78:{cw:5.2f}({nsig(chi2.sf(cw,3)):.2f}s)")
    sp_p = max(peery_loo_200) - min(peery_loo_200)
    sp_m = max(mzp_loo_200) - min(mzp_loo_200)
    print(f"  4-Survey LOO spread at R=200 (EDD-21): Peery MV = {sp_p:.1f} km/s ({min(peery_loo_200):.1f}-{max(peery_loo_200):.1f}) vs Multi-ZP MV = {sp_m:.1f} km/s ({min(mzp_loo_200):.1f}-{max(mzp_loo_200):.1f}) [{sp_p/sp_m:.2f}x tighter]")
    assert sp_p > 100.0 and sp_m < 45.0 and sp_p / sp_m > 3.0
    print(f"  [Module 5 runtime: {time.time()-t_m5:.1f}s]")

    # ------------------------------------------------------------------
    # MODULE 6: Physical Matter Distribution & Linear Gravitational Growth
    # ------------------------------------------------------------------
    print("\n[MODULE 6] Observed Superclusters, Monopole Sign Test & External Attractor Bounds")

    def exact_sphere_tophat_bf(R_bf, r_a_vec, dM_h, R_a):
        ra = float(np.linalg.norm(r_a_vec))
        rhat_a = r_a_vec / ra
        r_q, wr_q = np.polynomial.legendre.leggauss(64)
        r_q = 0.5 * R_bf * (r_q + 1.0); wr_q = 0.5 * R_bf * wr_q
        mu_q, wmu_q = np.polynomial.legendre.leggauss(64)
        RR_q, MM_q = np.meshgrid(r_q, mu_q, indexing="ij")
        W2 = np.outer(wr_q * r_q**2, wmu_q)
        dist = np.sqrt(np.maximum(RR_q**2 + ra**2 - 2.0 * RR_q * ra * MM_q, 1e-12))
        fac = np.where(dist < R_a, 1.0 / R_a**3, 1.0 / dist**3)
        vz = (COEF_VEL * dM_h) * fac * (ra - RR_q * MM_q)
        return float((1.5 / R_bf**3) * np.sum(W2 * vz)) * rhat_a

    # Newton shell theorem cross-check (external & internal point-mass limits)
    b_ext_num = exact_sphere_tophat_bf(150.0, np.array([200.0, 0.0, 0.0]), 1e17, 1.0)[0]
    b_ext_ana = COEF_VEL * 1e17 / 200.0**2
    b_int_num = exact_sphere_tophat_bf(200.0, np.array([150.0, 0.0, 0.0]), 1e17, 1.0)[0]
    b_int_ana = COEF_VEL * 1e17 * 150.0 / 200.0**3
    assert abs(b_ext_num / b_ext_ana - 1.0) < 1e-4 and abs(b_int_num / b_int_ana - 1.0) < 2e-3
    print(f"  Newton shell theorem check: ext={b_ext_num:.2f} vs {b_ext_ana:.2f} | int={b_int_num:.2f} vs {b_int_ana:.2f}")

    # Optical/z-survey Shapley + Vela top-hat bulk flow & Nusser-Tully shell monopole/dipole projections
    shap_sg = M_gal2sg @ r_shap_gal
    vela_sg = M_gal2sg @ r_vela_gal
    for mnm, objs in [
        ("Opt/z Shapley(3.7e16) + Vela(5e16) fid", [(shap_sg, 3.7e16, 30.0), (vela_sg, 5.0e16, 40.0)]),
        ("Opt/z Shapley(5e16) + Vela(1e17) hi   ", [(shap_sg, 5.0e16, 35.0), (vela_sg, 10.0e16, 50.0)]),
    ]:
        print(f"  {mnm}:")
        for R in (100.0, 150.0, 200.0):
            B_sg = sum(exact_sphere_tophat_bf(R, ra_v, dM_v, Ra_v) for ra_v, dM_v, Ra_v in objs)
            amp, lb_l, lb_b = gal_to_lb(M_gal2sg.T @ B_sg)
            print(f"    Top-hat B(R={R:3.0f}): |B|={amp:5.1f} km/s (l={lb_l:5.1f}, b={lb_b:+5.1f})")
        v_los = np.zeros(len(idx_all))
        for ra_v, dM_v, Ra_v in objs:
            v_los += np.einsum("ij,ij->i", vel_sphere(pos_all, ra_v, dM_v, Ra_v), rhat_all)
        b_nt = A_stack @ v_los
        assert b_nt[12] < 0.0, "Gravitational infall into Shapley/Vela must give negative monopole in 120-160!"
        print(f"    NT26 [90-120]: m={b_nt[8]:+5.1f}, V=({b_nt[9]:+6.1f},{b_nt[10]:+6.1f},{b_nt[11]:+6.1f}) | [120-160]: m={b_nt[12]:+5.1f} (NEGATIVE!), V=({b_nt[13]:+6.1f},{b_nt[14]:+6.1f},{b_nt[15]:+6.1f})")

    # Hollinger+ 2026 Table 2 (arXiv:2603.09339 v2) excess masses & LCDM top-hat rarities
    h_H26 = 0.746
    rho_H26 = 4.63e10 / (h_H26**3)
    print("  Hollinger+ 2026 (CF4++ZOA Table 2) excess masses & Planck 2018 top-hat rarities:")
    for nm, Mt, Vt, Mc, Vc in [
        ("Shapley", 39.1, 20.2, 10.1, 3.0),
        ("Vela", 30.6, 16.8, 7.0, 2.1),
        ("Columba-Lepus", 35.5, 19.6, 4.4, 1.5),
        ("Apus", 31.1, 17.2, 4.0, 1.3),
    ]:
        dMt = (Mt * 1e16 - rho_H26 * Vt * 1e5) * h_H26
        Rt = (3.0 * Vt * 1e5 / (4.0 * np.pi))**(1.0 / 3.0)
        delt = (Mt * 1e16 / (rho_H26 * Vt * 1e5)) - 1.0
        dMc = (Mc * 1e16 - rho_H26 * Vc * 1e5) * h_H26
        Rc = (3.0 * Vc * 1e5 / (4.0 * np.pi))**(1.0 / 3.0)
        delc = (Mc * 1e16 / (rho_H26 * Vc * 1e5)) - 1.0
        print(f"    {nm:14s}: full dM={dMt/1e16:5.2f}e16 h^-1Msun (R={Rt:.1f}, dbar={delt:.2f}, {delt/sig_delta_R(Rt):.1f}s) | core dM={dMc/1e16:4.2f}e16 (R={Rc:.1f}, dbar={delc:.2f}, {delc/sig_delta_R(Rc):.1f}s)")

    # External point-mass attractor mass & W_ext = j0(kR) LCDM bounds
    print("  External attractor mass & exact W_ext=j0(kR) LCDM significance bounds:")
    for r_a, u_tgt in [(200.0, 427.0), (200.0, 341.0)]:
        dM_req = u_tgt * r_a**2 / COEF_VEL
        dbar80 = dM_req / ((4.0 / 3.0) * np.pi * 80.0**3 * RHO_BAR_H)
        print(f"    r_a={r_a:.0f}, u={u_tgt:.0f} km/s: dM_req={dM_req/1e17:.2f}e17 h^-1 Msun -> R=80 top-hat dbar={dbar80:.2f} ({dbar80/sig_delta_R(80.0):.1f}s LCDM)")
    for R, u_pub, u_mzp in [(150.0, 395.0, 336.2), (200.0, 427.0, 341.1)]:
        x = k_arr * R
        v_ext = float((PREF / 3.0) * trapezoid(Pk_arr * (np.sin(x) / x)**2, k_arr))
        c_pe = u_pub**2 / v_ext; c_me = u_mzp**2 / v_ext
        print(f"    Ideal ext-only (r>{R:.0f}, j0): pub {u_pub:.0f}->chi2={c_pe:.2f}({nsig(chi2.sf(c_pe,3)):.2f}s) | MultiZP {u_mzp:.1f}->chi2={c_me:.2f}({nsig(chi2.sf(c_me,3)):.2f}s)")

    elapsed = time.time() - T_START
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
