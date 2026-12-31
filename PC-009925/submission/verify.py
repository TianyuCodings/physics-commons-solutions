#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-009925 (PC-9925):
Effect of sulfate aging on the refractive index and remote sensing of Icelandic volcanic dust.

Uses ONLY Python 3 standard library, numpy, and scipy (zero network access).
Reproduces every benchmark, mathematical self-consistency check, quadrature convergence
check, thermodynamic anchor (250 K, 273.15 K, 298.15 K), core-shell vs effective-medium
vs widened & AERONET-bounded homogeneous-sphere optical inversion table, phase-function
angular diagnostic, Fe-dissolution bound, aged-vs-fresh absolute variability decomposition
across explicit (f_s, RH) grids, multi-sensor remote-sensing analysis (single-band and
4-wavelength 440/675/870/1020 nm joint PSD+(n,k) AERONET inversions; high-latitude MODIS
SZA 45/60/75 deg and multi-band Deep Blue 412 nm / Dark Target 470/550/660 nm radiative
transfer; core-shell Mie lidar ratios at 355/532/1064 nm and parametric CALIOP V4
Fernald-Klett sensitivity coupled to model-computed 532 nm E_ext), cold free-troposphere
250 K sensitivity, size-regime sensitivity, four-mixing-state physical bracket (CS vs MG
vs Bruggeman vs External Mixture + 50/50 patchy ensembles), and solar-weighted 370-950 nm
broadband shortwave direct radiative forcing perturbations reported in SOLUTION.md and CHANGES.md.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import time
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq, least_squares


# ==============================================================================
# SECTION 1: NUMERICALLY STABLE HOMOGENEOUS & CORE-SHELL MIE ENGINE
# ==============================================================================
def _nstop(y):
    return int(np.ceil(y + 4.3 * (y ** (1.0 / 3.0)) + 10.0))


def _d1_downward(z, nmax):
    """Logarithmic derivative D_n^(1)(z) = psi_n'(z) / psi_n(z) for n = 0..nmax."""
    zabs = abs(z)
    n_start = int(max(nmax, np.ceil(zabs))) + int(np.ceil(4.5 * (max(zabs, 1.0) ** (1.0 / 3.0)))) + 25
    D = np.zeros(nmax + 1, dtype=np.complex128)
    d = 0.0 + 0.0j
    for n in range(n_start, 0, -1):
        rn = n / z
        d = rn - 1.0 / (d + rn)
        if n - 1 <= nmax:
            D[n - 1] = d
    return D


def _d3_upward(z, nmax):
    """Logarithmic derivative D_n^(3)(z) and cancellation-free R_n^(3)(z) = D_n^(3)(z) + n/z."""
    D3 = np.empty(nmax + 1, dtype=np.complex128)
    R3 = np.empty(nmax + 1, dtype=np.complex128)
    D3[0] = 1.0j
    R3[0] = 1.0j
    for n in range(1, nmax + 1):
        rn = n / z
        r3 = 1.0 / (rn - D3[n - 1])
        R3[n] = r3
        D3[n] = -rn + r3
    return D3, R3


def _scaled_psi_xi(z, D1, nmax):
    """
    Scaled Riccati-Bessel functions psi_s[n] = exp(-Im(z))*psi_n(z) via Miller downward
    recurrence seeded by D1[nmax], and xi_s[n] = exp(+Im(z))*xi_n(z) via 3-term upward.
    """
    xr, xi_im = z.real, z.imag
    e_m2im = np.exp(-2.0 * xi_im)
    psi0_s = (np.exp(1.0j * xr) * e_m2im - np.exp(-1.0j * xr)) / (2.0j)
    cos0_s = (np.exp(1.0j * xr) * e_m2im + np.exp(-1.0j * xr)) / 2.0

    psi_s = np.empty(nmax + 1, dtype=np.complex128)
    if nmax == 0:
        psi_s[0] = psi0_s
    else:
        f = np.empty(nmax + 1, dtype=np.complex128)
        f[nmax] = 1.0 + 0.0j
        f[nmax - 1] = D1[nmax] + nmax / z
        for n in range(nmax - 1, 0, -1):
            val = ((2 * n + 1) / z) * f[n] - f[n + 1]
            f[n - 1] = val
            if abs(val) > 1e100:
                f[n - 1 :] *= 1e-100
        psi1_s = psi0_s / z - cos0_s
        scale = (psi0_s / f[0]) if abs(psi0_s) >= abs(psi1_s) else (psi1_s / f[1])
        psi_s[:] = f * scale

    xi_s = np.empty(nmax + 1, dtype=np.complex128)
    xi_s[0] = -1.0j * np.exp(1.0j * xr)
    if nmax >= 1:
        xi_s[1] = xi_s[0] * (1.0 / z - 1.0j)
    for n in range(2, nmax + 1):
        xi_s[n] = ((2 * n - 1) / z) * xi_s[n - 1] - xi_s[n - 2]
    return psi_s, xi_s


def _riccati_psi_xi(y, nmax):
    D1 = _d1_downward(complex(y, 0.0), nmax)
    psi_s, xi_s = _scaled_psi_xi(complex(y, 0.0), D1, nmax)
    return psi_s.real, xi_s


def mie_ab_homog(x, m):
    if x <= 0.0:
        return np.zeros(1, dtype=np.complex128), np.zeros(1, dtype=np.complex128)
    nmax = _nstop(x)
    D1 = _d1_downward(m * x, nmax)
    psi, xi = _riccati_psi_xi(x, nmax)
    n = np.arange(1, nmax + 1, dtype=np.float64)
    nx = n / x
    Ha = D1[1:] / m + nx
    Hb = m * D1[1:] + nx
    an = (Ha * psi[1:] - psi[:-1]) / (Ha * xi[1:] - xi[:-1])
    bn = (Hb * psi[1:] - psi[:-1]) / (Hb * xi[1:] - xi[:-1])
    return an, bn


def mie_ab_coated(x, y, m1, m2):
    """Concentric coated-sphere Mie coefficients (Bohren-Huffman / Yang 2003 ratio-scaled)."""
    if y <= 0.0:
        return np.zeros(1, dtype=np.complex128), np.zeros(1, dtype=np.complex128)
    if x <= 1e-14 * y:
        return mie_ab_homog(y, m2)
    if (y - x) <= 1e-14 * y:
        return mie_ab_homog(x, m1)

    nmax = _nstop(y)
    z1, z2 = m2 * x, m2 * y
    D1_m1x = _d1_downward(m1 * x, nmax)
    D1_z1 = _d1_downward(z1, nmax)
    D1_z2 = _d1_downward(z2, nmax)
    D3_z1, R3_z1 = _d3_upward(z1, nmax)
    D3_z2, R3_z2 = _d3_upward(z2, nmax)

    Q = np.empty(nmax + 1, dtype=np.complex128)
    n_cut1 = min(nmax, int(np.floor(abs(z1))) + 1)
    n_cut2 = min(nmax, int(np.floor(abs(z2))) + 1)
    psi1_s, xi1_s = _scaled_psi_xi(z1, D1_z1, n_cut1)
    psi2_s, xi2_s = _scaled_psi_xi(z2, D1_z2, n_cut2)

    r1 = np.empty(n_cut2 + 1, dtype=np.complex128)
    r1[: n_cut1 + 1] = psi1_s / xi1_s
    for n in range(n_cut1 + 1, n_cut2 + 1):
        r1[n] = r1[n - 1] * (R3_z1[n] / (D1_z1[n] + n / z1))

    scale_im = np.exp(2.0 * (z1.imag - z2.imag))
    for n in range(0, n_cut2 + 1):
        if abs(psi2_s[n]) < 1e-13 * max(1.0, abs(xi2_s[n])):
            if n > 0:
                Q[n] = Q[n - 1] * (R3_z1[n] / (D1_z1[n] + n / z1)) * ((D1_z2[n] + n / z2) / R3_z2[n])
            else:
                Q[0] = (np.sin(z1) / np.sin(z2)) * np.exp(1.0j * (z2 - z1))
        else:
            Q[n] = scale_im * r1[n] * (xi2_s[n] / psi2_s[n])
    for n in range(n_cut2 + 1, nmax + 1):
        Q[n] = Q[n - 1] * (R3_z1[n] / (D1_z1[n] + n / z1)) * ((D1_z2[n] + n / z2) / R3_z2[n])

    d1_c = D1_m1x[1:]
    d1_s1, d3_s1 = D1_z1[1:], D3_z1[1:]
    d1_s2, d3_s2 = D1_z2[1:], D3_z2[1:]
    q = Q[1:]
    A_core = (m2 * d1_c - m1 * d1_s1) / (m2 * d1_c - m1 * d3_s1)
    B_core = (m1 * d1_c - m2 * d1_s1) / (m1 * d1_c - m2 * d3_s1)
    Ha_shell = (d1_s2 - q * A_core * d3_s2) / (1.0 - q * A_core)
    Hb_shell = (d1_s2 - q * B_core * d3_s2) / (1.0 - q * B_core)

    psi, xi = _riccati_psi_xi(y, nmax)
    n = np.arange(1, nmax + 1, dtype=np.float64)
    ny = n / y
    Ha = Ha_shell / m2 + ny
    Hb = m2 * Hb_shell + ny
    an = (Ha * psi[1:] - psi[:-1]) / (Ha * xi[1:] - xi[:-1])
    bn = (Hb * psi[1:] - psi[:-1]) / (Hb * xi[1:] - xi[:-1])
    return an, bn


def mie_efficiencies_from_ab(y, an, bn):
    nmax = len(an)
    n = np.arange(1, nmax + 1, dtype=np.float64)
    twon1 = 2.0 * n + 1.0
    inv_y2 = 1.0 / (y * y)
    Qext = 2.0 * inv_y2 * np.sum(twon1 * (an.real + bn.real))
    Qsca = 2.0 * inv_y2 * np.sum(twon1 * (np.abs(an) ** 2 + np.abs(bn) ** 2))
    Qabs = max(Qext - Qsca, 0.0)
    signs = np.where((np.arange(1, nmax + 1) % 2) == 1, -1.0, 1.0)
    Qback = inv_y2 * (abs(np.sum(twon1 * signs * (an - bn))) ** 2)
    if nmax >= 2 and Qsca > 0.0:
        n1 = n[:-1]
        c1 = n1 * (n1 + 2.0) / (n1 + 1.0)
        c2 = twon1 / (n * (n + 1.0))
        term1 = np.sum(c1 * (an[:-1] * np.conj(an[1:]) + bn[:-1] * np.conj(bn[1:])).real)
        term2 = np.sum(c2 * (an * np.conj(bn)).real)
        g = (4.0 * inv_y2 / Qsca) * (term1 + term2)
    else:
        g = 0.0
    return float(Qext), float(Qsca), float(Qabs), float(Qback), float(g)


def _precompute_pi_tau(mu, max_n):
    n_ang = len(mu)
    pi_mat = np.empty((max_n, n_ang), dtype=np.float64)
    tau_mat = np.empty((max_n, n_ang), dtype=np.float64)
    fac = np.empty(max_n, dtype=np.float64)
    pi_prev = np.zeros(n_ang)
    pi_curr = np.ones(n_ang)
    for idx in range(max_n):
        n = idx + 1
        tau_curr = n * mu * pi_curr - (n + 1) * pi_prev
        pi_mat[idx] = pi_curr
        tau_mat[idx] = tau_curr
        fac[idx] = (2 * n + 1) / (n * (n + 1))
        pi_next = ((2 * n + 1) * mu * pi_curr - (n + 1) * pi_prev) / n
        pi_prev, pi_curr = pi_curr, pi_next
    return pi_mat, tau_mat, fac


def polydisperse_optics(r_core, r_out, w_num, wl, m_core, m_shell=None,
                        theta_deg=None, trunc_deg=None):
    """Vectorized-angle polydisperse Mie / core-shell ensemble integration."""
    r_core = np.asarray(r_core, dtype=np.float64)
    r_out = np.asarray(r_out, dtype=np.float64)
    w_num = np.asarray(w_num, dtype=np.float64)
    if m_shell is None and trunc_deg is None and (theta_deg is None or theta_deg is AERONET_ANGLES):
        ev = _get_homog_evaluator(r_out, w_num, wl)
        res = ev.evaluate_batch([m_core], need_ang=True, need_pf=(theta_deg is not None))[0]
        if theta_deg is None:
            res.pop("P_theta", None)
        return res
    k_wave = 2.0 * np.pi / wl
    ys = k_wave * r_out
    max_n = _nstop(float(np.max(ys)))

    if trunc_deg is not None:
        mu_lo = np.cos(np.deg2rad(trunc_deg[1]))
        mu_hi = np.cos(np.deg2rad(trunc_deg[0]))
        gl_x, gl_w = np.polynomial.legendre.leggauss(140)
        mu_tr = 0.5 * (mu_hi - mu_lo) * gl_x + 0.5 * (mu_hi + mu_lo)
        w_tr = 0.5 * (mu_hi - mu_lo) * gl_w
        pi_tr, tau_tr, fac_tr = _precompute_pi_tau(mu_tr, max_n)
    else:
        mu_tr = None

    if theta_deg is not None:
        mu_pf = np.cos(np.deg2rad(theta_deg))
        pi_pf, tau_pf, fac_pf = _precompute_pi_tau(mu_pf, max_n)
        i_pf_sum = np.zeros(len(mu_pf), dtype=np.float64)
    else:
        mu_pf = None

    ext = sca = absp = back_sr = g_sca = sca_trunc = 0.0
    for i in range(len(r_core)):
        wi = w_num[i]
        if wi <= 0.0:
            continue
        rc, ro = r_core[i], r_out[i]
        x, y = k_wave * rc, ys[i]
        if m_shell is None or ro <= rc * (1.0 + 1e-13):
            an, bn = mie_ab_homog(y, m_core)
        else:
            an, bn = mie_ab_coated(x, y, m_core, m_shell)
        nm = len(an)
        Qe, Qs, Qa, Qb, gi = mie_efficiencies_from_ab(y, an, bn)
        area = np.pi * ro * ro
        ext += wi * area * Qe
        sca += wi * area * Qs
        absp += wi * area * Qa
        back_sr += wi * area * (Qb / (4.0 * np.pi))
        g_sca += wi * area * Qs * gi

        if mu_tr is not None:
            fa, fb = fac_tr[:nm] * an, fac_tr[:nm] * bn
            S1t = fa @ pi_tr[:nm] + fb @ tau_tr[:nm]
            S2t = fa @ tau_tr[:nm] + fb @ pi_tr[:nm]
            i_u = 0.5 * (np.abs(S1t) ** 2 + np.abs(S2t) ** 2)
            sca_trunc += wi * (2.0 * np.pi / (k_wave * k_wave)) * np.dot(w_tr, i_u)
        if mu_pf is not None:
            fa, fb = fac_pf[:nm] * an, fac_pf[:nm] * bn
            S1p = fa @ pi_pf[:nm] + fb @ tau_pf[:nm]
            S2p = fa @ tau_pf[:nm] + fb @ pi_pf[:nm]
            i_pf_sum += wi * 0.5 * (np.abs(S1p) ** 2 + np.abs(S2p) ** 2)

    out = {
        "ext": ext, "sca": sca, "abs": absp, "back_sr": back_sr,
        "ssa": sca / ext, "g": g_sca / sca, "lidar_ratio": ext / back_sr,
    }
    if mu_tr is not None:
        out["C_trunc"] = sca / sca_trunc
    if mu_pf is not None:
        out["P_theta"] = (4.0 * np.pi / (k_wave * k_wave * sca)) * i_pf_sum
    return out


class HomogMieFast:
    """Bucketed, m-batched vectorized homogeneous-sphere Mie evaluator for fast optical inversion."""
    def __init__(self, r_out, w_num, wl, theta_deg):
        self.r_out = np.asarray(r_out, dtype=np.float64)
        self.w_num = np.asarray(w_num, dtype=np.float64)
        self.k_wave = 2.0 * np.pi / float(wl)
        self.ys = self.k_wave * self.r_out
        self.areas = np.pi * self.r_out ** 2
        self.w_area = self.w_num * self.areas
        nmax_arr = np.array([_nstop(y) for y in self.ys], dtype=np.int32)
        max_n_all = int(np.max(nmax_arr))
        self.pi_all, self.tau_all, self.fac_all = _precompute_pi_tau(np.cos(np.deg2rad(theta_deg)), max_n_all)

        # Partition active size bins into tight nmax buckets to avoid padding small bins
        nz = np.where(self.w_num > 0.0)[0]
        cuts = sorted(set([16, 32, 60, max_n_all]))
        self.buckets = []
        lo = 0
        for hi in cuts:
            idx = nz[(nmax_arr[nz] > lo) & (nmax_arr[nz] <= hi)]
            lo = hi
            if len(idx) == 0:
                continue
            ys_b = self.ys[idx]
            nm_b = nmax_arr[idx]
            mn = int(np.max(nm_b))
            nb = len(idx)
            psi_m = np.zeros((mn + 1, nb), dtype=np.float64)
            xi_m = np.ones((mn + 1, nb), dtype=np.complex128)
            valid = np.zeros((mn, nb), dtype=np.bool_)
            for j, (y, nm) in enumerate(zip(ys_b, nm_b)):
                p, x = _riccati_psi_xi(float(y), int(nm))
                psi_m[: nm + 1, j] = p
                xi_m[: nm + 1, j] = x
                valid[:nm, j] = True
            n = np.arange(1, mn + 1, dtype=np.float64)
            n1 = n[:-1]
            self.buckets.append({
                "ys": ys_b,
                "w_num": self.w_num[idx],
                "w_area": self.w_area[idx],
                "inv_y2": 1.0 / (ys_b * ys_b),
                "max_n": mn,
                "psi": psi_m,
                "xi": xi_m,
                "valid": valid,
                "ny": n[:, None] / ys_b[None, :],
                "twon1": 2.0 * n + 1.0,
                "twon1_signs": (2.0 * n + 1.0) * np.where((np.arange(1, mn + 1) % 2) == 1, -1.0, 1.0),
                "c1": n1 * (n1 + 2.0) / (n1 + 1.0),
                "c2": (2.0 * n + 1.0) / (n * (n + 1.0)),
                "fac": self.fac_all[:mn],
                "pi_T": self.pi_all[:mn].T.copy(),
                "tau_T": self.tau_all[:mn].T.copy(),
            })

    def evaluate_batch(self, m_arr, need_ang=True, need_pf=True):
        """Vectorized evaluation across a batch of complex refractive indices m_arr."""
        m_arr = np.asarray(m_arr, dtype=np.complex128)
        M = len(m_arr)
        n_ang = self.pi_all.shape[1]
        ext = np.zeros(M, dtype=np.float64)
        sca = np.zeros(M, dtype=np.float64)
        absp = np.zeros(M, dtype=np.float64)
        back_sr = np.zeros(M, dtype=np.float64)
        g_sca = np.zeros(M, dtype=np.float64)
        i_pf_sum = np.zeros((M, n_ang), dtype=np.float64) if (need_ang and need_pf) else None

        m_col = m_arr[:, None, None]
        inv_m_col = 1.0 / m_col

        for b in self.buckets:
            mn = b["max_n"]
            ys = b["ys"]
            nb = len(ys)
            z = m_arr[:, None] * ys[None, :]
            inv_z = 1.0 / z
            zabs_max = float(np.max(np.abs(z)))
            n_start = int(max(mn, np.ceil(zabs_max))) + int(np.ceil(4.5 * (max(zabs_max, 1.0) ** (1.0 / 3.0)))) + 25
            D1 = np.empty((mn + 1, M, nb), dtype=np.complex128)
            d = np.zeros((M, nb), dtype=np.complex128)
            for n in range(n_start, 0, -1):
                rn = n * inv_z
                d = rn - 1.0 / (d + rn)
                if n - 1 <= mn:
                    D1[n - 1] = d
            D1s = np.swapaxes(D1[1:], 0, 1)
            Ha = D1s * inv_m_col + b["ny"][None, :, :]
            Hb = D1s * m_col + b["ny"][None, :, :]
            psi1, psi0 = b["psi"][1:][None, :, :], b["psi"][:-1][None, :, :]
            xi1, xi0 = b["xi"][1:][None, :, :], b["xi"][:-1][None, :, :]
            an = (Ha * psi1 - psi0) / (Ha * xi1 - xi0)
            bn = (Hb * psi1 - psi0) / (Hb * xi1 - xi0)
            vm = b["valid"][None, :, :]
            an = np.where(vm, an, 0.0)
            bn = np.where(vm, bn, 0.0)

            inv_y2 = b["inv_y2"][None, :]
            wa = b["w_area"]
            t1 = b["twon1"]
            Qe = 2.0 * inv_y2 * np.tensordot(an.real + bn.real, t1, axes=([1], [0]))
            Qs = 2.0 * inv_y2 * np.tensordot(an.real * an.real + an.imag * an.imag +
                                             bn.real * bn.real + bn.imag * bn.imag, t1, axes=([1], [0]))
            Qa = np.maximum(Qe - Qs, 0.0)
            ext += Qe @ wa
            sca += Qs @ wa
            absp += Qa @ wa

            if need_ang:
                Qb = inv_y2 * (np.abs(np.tensordot(an - bn, b["twon1_signs"], axes=([1], [0]))) ** 2)
                back_sr += (Qb @ wa) / (4.0 * np.pi)
                if mn >= 2:
                    tm1 = np.tensordot(an[:, :-1, :].real * an[:, 1:, :].real + an[:, :-1, :].imag * an[:, 1:, :].imag +
                                       bn[:, :-1, :].real * bn[:, 1:, :].real + bn[:, :-1, :].imag * bn[:, 1:, :].imag,
                                       b["c1"], axes=([1], [0]))
                else:
                    tm1 = 0.0
                tm2 = np.tensordot(an.real * bn.real + an.imag * bn.imag, b["c2"], axes=([1], [0]))
                g_sca += (4.0 * inv_y2 * (tm1 + tm2)) @ wa

                if need_pf:
                    fac = b["fac"][None, :, None]
                    fa, fb = fac * an, fac * bn
                    S1 = np.matmul(b["pi_T"][None, :, :], fa) + np.matmul(b["tau_T"][None, :, :], fb)
                    S2 = np.matmul(b["tau_T"][None, :, :], fa) + np.matmul(b["pi_T"][None, :, :], fb)
                    i_u = 0.5 * (S1.real * S1.real + S1.imag * S1.imag + S2.real * S2.real + S2.imag * S2.imag)
                    i_pf_sum += np.tensordot(i_u, b["w_num"], axes=([2], [0]))

        if not need_ang:
            return {"ext": ext, "sca": sca, "abs": absp}
        out = []
        k2 = self.k_wave * self.k_wave
        for i in range(M):
            rec = {
                "ext": float(ext[i]), "sca": float(sca[i]), "abs": float(absp[i]),
                "back_sr": float(back_sr[i]), "ssa": float(sca[i] / ext[i]),
                "g": float(g_sca[i] / sca[i]), "lidar_ratio": float(ext[i] / back_sr[i]),
            }
            if need_pf:
                rec["P_theta"] = (4.0 * np.pi / (k2 * sca[i])) * i_pf_sum[i]
            out.append(rec)
        return out

    def evaluate(self, m):
        return self.evaluate_batch([m], need_ang=True)[0]


_EV_CACHE = {}


def _get_homog_evaluator(r_out, w_num, wl_um):
    r_arr = np.asarray(r_out, dtype=np.float64)
    w_arr = np.asarray(w_num, dtype=np.float64)
    key = (round(float(wl_um), 6), r_arr.tobytes(), w_arr.tobytes())
    ev = _EV_CACHE.get(key)
    if ev is None:
        ev = HomogMieFast(r_arr, w_arr, wl_um, AERONET_ANGLES)
        _EV_CACHE[key] = ev
    return ev


class HomogMieKernel:
    """Per-unit-volume vectorized homogeneous-sphere Mie kernel evaluator on a fixed radius grid."""
    def __init__(self, r_grid, wl_um, theta_deg):
        self.r_grid = np.asarray(r_grid, dtype=np.float64)
        self.nr = len(self.r_grid)
        self.wl = float(wl_um)
        self.k_wave = 2.0 * np.pi / self.wl
        self.ys = self.k_wave * self.r_grid
        self.vol = (4.0 * np.pi / 3.0) * (self.r_grid ** 3)
        self.area_per_vol = 0.75 / self.r_grid
        self.ang_prefac = (4.0 * np.pi / (self.k_wave ** 2)) / self.vol

        nmax_arr = np.array([_nstop(y) for y in self.ys], dtype=np.int32)
        max_n_all = int(np.max(nmax_arr))
        self.pi_all, self.tau_all, self.fac_all = _precompute_pi_tau(np.cos(np.deg2rad(theta_deg)), max_n_all)
        self.n_ang = len(theta_deg)

        cuts = sorted(set([16, 32, 60, 100, max_n_all]))
        self.buckets = []
        lo = 0
        all_idx = np.arange(self.nr)
        for hi in cuts:
            idx = all_idx[(nmax_arr > lo) & (nmax_arr <= hi)]
            lo = hi
            if len(idx) == 0:
                continue
            ys_b = self.ys[idx]
            nm_b = nmax_arr[idx]
            mn = int(np.max(nm_b))
            nb = len(idx)
            psi_m = np.zeros((mn + 1, nb), dtype=np.float64)
            xi_m = np.ones((mn + 1, nb), dtype=np.complex128)
            valid = np.zeros((mn, nb), dtype=np.bool_)
            for j, (y, nm) in enumerate(zip(ys_b, nm_b)):
                p, x = _riccati_psi_xi(float(y), int(nm))
                psi_m[: nm + 1, j] = p
                xi_m[: nm + 1, j] = x
                valid[:nm, j] = True
            n = np.arange(1, mn + 1, dtype=np.float64)
            self.buckets.append({
                "idx": idx,
                "ys": ys_b,
                "inv_y2": 1.0 / (ys_b * ys_b),
                "area_per_vol": self.area_per_vol[idx],
                "ang_prefac": self.ang_prefac[idx],
                "max_n": mn,
                "psi": psi_m,
                "xi": xi_m,
                "valid": valid,
                "ny": n[:, None] / ys_b[None, :],
                "twon1": 2.0 * n + 1.0,
                "fac": self.fac_all[:mn],
                "pi_T": self.pi_all[:mn].T.copy(),
                "tau_T": self.tau_all[:mn].T.copy(),
            })

    def kernels_batch(self, m_arr, need_ang=True):
        m_arr = np.asarray(m_arr, dtype=np.complex128)
        M = len(m_arr)
        K_ext = np.empty((M, self.nr), dtype=np.float64)
        K_sca = np.empty((M, self.nr), dtype=np.float64)
        K_abs = np.empty((M, self.nr), dtype=np.float64)
        K_ang = np.empty((M, self.n_ang, self.nr), dtype=np.float64) if need_ang else None

        m_col = m_arr[:, None, None]
        inv_m_col = 1.0 / m_col
        for b in self.buckets:
            idx = b["idx"]
            mn = b["max_n"]
            ys = b["ys"]
            nb = len(ys)
            z = m_arr[:, None] * ys[None, :]
            inv_z = 1.0 / z
            zabs_max = float(np.max(np.abs(z)))
            n_start = int(max(mn, np.ceil(zabs_max))) + int(np.ceil(4.5 * (max(zabs_max, 1.0) ** (1.0 / 3.0)))) + 25
            D1 = np.empty((mn + 1, M, nb), dtype=np.complex128)
            d = np.zeros((M, nb), dtype=np.complex128)
            for n in range(n_start, 0, -1):
                rn = n * inv_z
                d = rn - 1.0 / (d + rn)
                if n - 1 <= mn:
                    D1[n - 1] = d
            D1s = np.swapaxes(D1[1:], 0, 1)
            Ha = D1s * inv_m_col + b["ny"][None, :, :]
            Hb = D1s * m_col + b["ny"][None, :, :]
            psi1, psi0 = b["psi"][1:][None, :, :], b["psi"][:-1][None, :, :]
            xi1, xi0 = b["xi"][1:][None, :, :], b["xi"][:-1][None, :, :]
            an = (Ha * psi1 - psi0) / (Ha * xi1 - xi0)
            bn = (Hb * psi1 - psi0) / (Hb * xi1 - xi0)
            vm = b["valid"][None, :, :]
            an = np.where(vm, an, 0.0)
            bn = np.where(vm, bn, 0.0)

            inv_y2 = b["inv_y2"][None, :]
            apv = b["area_per_vol"][None, :]
            t1 = b["twon1"]
            Qe = 2.0 * inv_y2 * np.tensordot(an.real + bn.real, t1, axes=([1], [0]))
            Qs = 2.0 * inv_y2 * np.tensordot(an.real * an.real + an.imag * an.imag +
                                             bn.real * bn.real + bn.imag * bn.imag, t1, axes=([1], [0]))
            Qa = np.maximum(Qe - Qs, 0.0)
            K_ext[:, idx] = Qe * apv
            K_sca[:, idx] = Qs * apv
            K_abs[:, idx] = Qa * apv
            if need_ang:
                fac = b["fac"][None, :, None]
                fa, fb = fac * an, fac * bn
                S1 = np.matmul(b["pi_T"][None, :, :], fa) + np.matmul(b["tau_T"][None, :, :], fb)
                S2 = np.matmul(b["tau_T"][None, :, :], fa) + np.matmul(b["pi_T"][None, :, :], fb)
                i_u = 0.5 * (S1.real * S1.real + S1.imag * S1.imag + S2.real * S2.real + S2.imag * S2.imag)
                K_ang[:, :, idx] = i_u * b["ang_prefac"][None, None, :]
        return K_ext, K_sca, K_abs, K_ang


# ==============================================================================
# SECTION 2: PUBLISHED PRIMARY DATA TABLES & THERMODYNAMICS
# ==============================================================================
BALDO_WL_UM = np.array([0.370, 0.470, 0.520, 0.590, 0.660, 0.880, 0.950])
RHO_DUST = 2.90  # g cm^-3 (Baldo et al. 2020, 2023; measured range 2.80-3.1)
HOTSPOTS = ["D3", "H55", "Land1", "Maeli2", "MIR45"]

# Baldo et al. (2023) Table 1 (SSA_avg, Base), Table 2 (k_avg), Table S3 (Base & Test 1 k), Table 3 (n_avg)
BALDO_SSA = {
    "D3":     np.array([0.93, 0.95, 0.96, 0.96, 0.96, 0.96, 0.96]),
    "H55":    np.array([0.94, 0.96, 0.96, 0.96, 0.96, 0.96, 0.96]),
    "Land1":  np.array([0.91, 0.94, 0.95, 0.95, 0.96, 0.96, 0.96]),
    "Maeli2": np.array([0.90, 0.93, 0.94, 0.95, 0.95, 0.96, 0.95]),
    "MIR45":  np.array([0.90, 0.92, 0.93, 0.94, 0.94, 0.94, 0.94]),
}
BALDO_K = {
    "D3":     np.array([0.004, 0.003, 0.002, 0.002, 0.002, 0.002, 0.002]),
    "H55":    np.array([0.004, 0.004, 0.003, 0.002, 0.002, 0.002, 0.002]),
    "Land1":  np.array([0.004, 0.004, 0.004, 0.003, 0.003, 0.002, 0.002]),
    "Maeli2": np.array([0.004, 0.004, 0.002, 0.003, 0.003, 0.002, 0.002]),
    "MIR45":  np.array([0.004, 0.004, 0.003, 0.003, 0.003, 0.003, 0.003]),
}
BALDO_K_BASE = {
    "D3":     np.array([0.006, 0.005, 0.003, 0.002, 0.002, 0.002, 0.002]),
    "H55":    np.array([0.005, 0.005, 0.005, 0.002, 0.003, 0.002, 0.002]),
    "Land1":  np.array([0.005, 0.005, 0.005, 0.005, 0.004, 0.003, 0.002]),
    "Maeli2": np.array([0.005, 0.005, 0.002, 0.004, 0.003, 0.002, 0.002]),
    "MIR45":  np.array([0.005, 0.005, 0.004, 0.004, 0.003, 0.003, 0.003]),
}
BALDO_K_T1 = {
    "D3":     np.array([0.002, 0.001, 0.001, 0.001, 0.001, 0.001, 0.001]),
    "H55":    np.array([0.003, 0.002, 0.001, 0.001, 0.001, 0.002, 0.002]),
    "Land1":  np.array([0.003, 0.002, 0.002, 0.001, 0.001, 0.001, 0.002]),
    "Maeli2": np.array([0.002, 0.002, 0.002, 0.002, 0.002, 0.002, 0.002]),
    "MIR45":  np.array([0.002, 0.002, 0.002, 0.002, 0.002, 0.002, 0.002]),
}
BALDO_N = {
    "D3":     np.array([1.60, 1.60, 1.60, 1.60, 1.60, 1.60, 1.60]),
    "H55":    np.array([1.60, 1.60, 1.60, 1.60, 1.61, 1.60, 1.60]),
    "Land1":  np.array([1.60, 1.60, 1.60, 1.60, 1.61, 1.60, 1.61]),
    "Maeli2": np.array([1.60, 1.60, 1.60, 1.61, 1.60, 1.61, 1.61]),
    "MIR45":  np.array([1.60, 1.60, 1.60, 1.60, 1.61, 1.60, 1.60]),
}
BALDO_N_MEAN = np.mean([BALDO_N[h] for h in HOTSPOTS], axis=0)
BALDO_K_MEAN = np.mean([BALDO_K[h] for h in HOTSPOTS], axis=0)

URUPINA_BET = {"MIR45": 1.5, "H55": 4.5, "D3": 7.0, "Maeli2": 8.2}
N_MONOLAYER_H2SO4 = 4.22e14  # cm^-2 (Urupina et al. 2019)
M_H2SO4, M_H2O, N_AVOGADRO = 98.07948, 18.01528, 6.02214076e23


def fresh_m(wl_um, hotspot="mean"):
    n_arr = BALDO_N_MEAN if hotspot == "mean" else BALDO_N[hotspot]
    k_arr = BALDO_K_MEAN if hotspot == "mean" else BALDO_K[hotspot]
    return complex(float(np.interp(wl_um, BALDO_WL_UM, n_arr)),
                   float(np.interp(wl_um, BALDO_WL_UM, k_arr)))


def build_size_distribution(regime="SW-OPA", n_per_decade=64):
    if regime == "SW-OPA":
        D_min, D_max = 0.02, 9.0
        modes = [(18.0, 0.05, 1.60), (250.0, 0.45, 1.48), (125.0, 1.80, 1.55)]
    elif regime == "CESAM":
        D_min, D_max = 0.02, 20.0
        modes = [(18.0, 0.05, 1.60), (250.0, 0.45, 1.48), (150.0, 2.50, 1.85)]
    elif regime == "Arctic":
        D_min, D_max = 0.02, 5.0
        modes = [(25.0, 0.06, 1.55), (320.0, 0.36, 1.50), (65.0, 1.35, 1.45)]
    else:
        raise ValueError(regime)
    n_bins = int(np.ceil(np.log10(D_max / D_min) * n_per_decade))
    edges = np.linspace(np.log10(D_min), np.log10(D_max), n_bins + 1)
    dlogD = edges[1] - edges[0]
    D = 10.0 ** (0.5 * (edges[:-1] + edges[1:]))
    dN = np.zeros_like(D)
    for Ni, Dgi, sig in modes:
        lns = np.log(sig)
        dN += (np.log(10.0) * Ni / (np.sqrt(2.0 * np.pi) * lns)) * np.exp(-0.5 * (np.log(D / Dgi) / lns) ** 2)
    w = dN * dlogD
    w /= np.sum(w)
    mf, mc = D <= 1.0, D > 1.0
    Deff_f = float(np.sum(w[mf] * D[mf] ** 3) / np.sum(w[mf] * D[mf] ** 2))
    Deff_c = float(np.sum(w[mc] * D[mc] ** 3) / np.sum(w[mc] * D[mc] ** 2))
    Deff_t = float(np.sum(w * D ** 3) / np.sum(w * D ** 2))
    return {
        "D_um": D, "r_um": 0.5 * D, "w_num": w,
        "Deff_fine": Deff_f, "Deff_coarse": Deff_c, "Deff_tot": Deff_t,
        "SSA_geom": 6.0 / (RHO_DUST * Deff_t),
        "mass_pg": float(np.sum(w * (np.pi / 6.0) * D ** 3)) * RHO_DUST,
    }


# Zeleznik (1991, JPCRD 20, 1157) Tables 7 & 8 verbatim
_ZEL_M = np.array([0.01, 0.05, 0.10, 0.20, 0.50, 1.00, 1.50, 2.00, 3.00, 4.00, 5.00,
                   6.00, 7.00, 8.00, 10.0, 12.0, 15.0, 18.0, 20.0, 25.0, 30.0])
_ZEL_PHI_273 = np.array([0.8514, 0.8083, 0.7740, 0.7309, 0.6848, 0.7105, 0.7833, 0.8742, 1.0696, 1.2585, 1.4312,
                         1.5856, 1.7226, 1.8437, 2.0456, 2.2043, 2.3826, 2.5090, 2.5719, 2.6742, 2.7198])
_ZEL_PHI_298 = np.array([0.7835, 0.7521, 0.7277, 0.6980, 0.6728, 0.7033, 0.7701, 0.8498, 1.0178, 1.1791, 1.3265,
                         1.4587, 1.5764, 1.6810, 1.8565, 1.9956, 2.1534, 2.2660, 2.3221, 2.4134, 2.4536])
_ZEL_X1_HI = np.array([0.40, 0.50, 0.60, 0.70, 0.80, 0.90])
_ZEL_NL_298_HI = np.array([4.9052, 6.8584, 8.6533, 10.0160, 10.9522, 12.2345])
_ZEL_NL_250_HI = np.array([6.1504, 8.5649, 10.7710, 12.3897, 13.4652, 15.1345]) - 0.1499
_F273 = (1.0 / 273.15 - 1.0 / 298.15) / (1.0 / 250.0 - 1.0 / 298.15)
_ZEL_NL_273_HI = (1.0 - _F273) * _ZEL_NL_298_HI + _F273 * _ZEL_NL_250_HI


def _mk_aw_interp(phi, hi):
    x1_lo = (_ZEL_M * (M_H2O / 1000.0)) / (1.0 + _ZEL_M * (M_H2O / 1000.0))
    nl_lo = 3.0 * (x1_lo / (1.0 - x1_lo)) * phi
    x1 = np.concatenate(([0.0], x1_lo, _ZEL_X1_HI, [0.99]))
    y = np.concatenate(([0.0], nl_lo, hi, [hi[-1] + 5.0]))
    w = (x1 * M_H2SO4) / (x1 * M_H2SO4 + (1.0 - x1) * M_H2O)
    return PchipInterpolator(w, y)


_AW_273 = _mk_aw_interp(_ZEL_PHI_273, _ZEL_NL_273_HI)
_AW_298 = _mk_aw_interp(_ZEL_PHI_298, _ZEL_NL_298_HI)

# Zeleznik (1991, JPCRD 20, 1157) Table 7 verbatim at T = 250.000 K (p. 1190), minus pure-water ref 0.1499
_ZEL_X1_250 = np.array([0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20,
                        0.22, 0.24, 0.26, 0.28, 0.30, 0.32, 0.34, 0.36, 0.38, 0.40,
                        0.50, 0.60, 0.70, 0.80, 0.90, 0.98])
_ZEL_NMU2_250 = np.array([0.1499, 0.1951, 0.2701, 0.3870, 0.5428, 0.7327, 0.9523, 1.1983,
                          1.4679, 1.7594, 2.0713, 2.4029, 2.7534, 3.1223, 3.5090, 3.9129,
                          4.3330, 4.7684, 5.2176, 5.6790, 6.1504,
                          8.5649, 10.7710, 12.3897, 13.4652, 15.1345, 18.4988])
_ZEL_W_250 = (_ZEL_X1_250 * M_H2SO4) / (_ZEL_X1_250 * M_H2SO4 + (1.0 - _ZEL_X1_250) * M_H2O)
_AW_250 = PchipInterpolator(_ZEL_W_250, _ZEL_NMU2_250 - 0.1499)


def h2so4_wt_from_rh(rh_frac, T_K=273.15):
    if rh_frac <= 1e-5:
        return 0.985
    if abs(T_K - 250.0) < 1e-6:
        interp, w_hi = _AW_250, 0.980
    elif abs(T_K - 273.15) < 1e-6:
        interp, w_hi = _AW_273, 0.985
    else:
        interp, w_hi = _AW_298, 0.985
    target = -np.log(rh_frac)
    return float(brentq(lambda w: float(interp(w)) - target, 1e-6, w_hi))


_RHO_W = np.array([0.00, 0.10, 0.20, 0.25, 0.30, 0.38, 0.50, 0.60, 0.70, 0.75, 0.80, 0.845, 0.90, 0.956, 1.00])
_RHO_298 = PchipInterpolator(_RHO_W, [0.9970, 1.0640, 1.1365, 1.1750, 1.2150, 1.2825, 1.3911, 1.4940, 1.6059, 1.6644, 1.7221, 1.7702, 1.8091, 1.8295, 1.8255])
_RHO_273 = PchipInterpolator(_RHO_W, [0.9998, 1.0735, 1.1510, 1.1914, 1.2326, 1.3020, 1.4132, 1.5181, 1.6321, 1.6914, 1.7497, 1.7975, 1.8355, 1.8555, 1.8517])


def h2so4_density(w, T_K=273.15):
    r273, r298 = float(_RHO_273(w)), float(_RHO_298(w))
    return r273 + ((T_K - 273.15) / 25.0) * (r298 - r273)


# Oxford ARIA verbatim: Hale & Querry (1973) water & Palmer & Williams (1975) aqueous H2SO4 (300 K), incl. 412 nm DB
_ARIA_WL = np.array([0.355, 0.370, 0.412, 0.440, 0.470, 0.520, 0.532, 0.550, 0.590, 0.660, 0.675, 0.870, 0.880, 0.950, 1.020, 1.064])
_ARIA_W = np.array([0.00, 0.25, 0.38, 0.50, 0.75, 0.845, 0.956])
_ARIA_N300 = np.array([
    [1.3426, 1.3414, 1.3385, 1.3374, 1.3362, 1.3342, 1.3337, 1.3330, 1.3324, 1.3310, 1.3310, 1.3282, 1.3280, 1.3270, 1.3267, 1.3260],
    [1.3830, 1.3809, 1.3726, 1.3699, 1.3684, 1.3670, 1.3667, 1.3662, 1.3653, 1.3639, 1.3635, 1.3610, 1.3610, 1.3600, 1.3580, 1.3580],
    [1.4070, 1.4038, 1.3915, 1.3881, 1.3864, 1.3850, 1.3847, 1.3842, 1.3835, 1.3826, 1.3824, 1.3785, 1.3780, 1.3770, 1.3750, 1.3730],
    [1.4210, 1.4182, 1.4074, 1.4034, 1.4010, 1.3987, 1.3981, 1.3973, 1.3963, 1.3949, 1.3945, 1.3920, 1.3920, 1.3906, 1.3890, 1.3870],
    [1.4520, 1.4490, 1.4374, 1.4334, 1.4318, 1.4313, 1.4312, 1.4311, 1.4303, 1.4289, 1.4285, 1.4250, 1.4250, 1.4230, 1.4210, 1.4200],
    [1.4630, 1.4598, 1.4474, 1.4434, 1.4412, 1.4393, 1.4389, 1.4382, 1.4375, 1.4366, 1.4364, 1.4305, 1.4300, 1.4280, 1.4260, 1.4250],
    [1.4590, 1.4556, 1.4425, 1.4391, 1.4372, 1.4353, 1.4349, 1.4342, 1.4335, 1.4326, 1.4324, 1.4290, 1.4288, 1.4270, 1.4270, 1.4260],
])
_RHO300 = np.array([h2so4_density(w, 300.0) for w in _ARIA_W])
_LL300 = ((_ARIA_N300 ** 2 - 1.0) / (_ARIA_N300 ** 2 + 2.0)) / _RHO300[:, None]
_LL_INT = [PchipInterpolator(_ARIA_W, _LL300[:, j]) for j in range(len(_ARIA_WL))]


def h2so4_m(wl_um, w, T_K=273.15):
    """Aqueous H2SO4 m(wl, w, T) via ARIA Palmer-Williams (1975) & Lorentz-Lorenz T-scaling."""
    wc = float(np.clip(w, 0.0, 0.985))
    rho_T = h2so4_density(wc, T_K)
    if wc <= 0.956:
        ll = np.array([float(it(wc)) for it in _LL_INT])
    else:
        ll = _LL300[-1, :] + ((_LL300[-1, :] - _LL300[-2, :]) / (0.956 - 0.845)) * (wc - 0.956)
    F = float(np.interp(wl_um, _ARIA_WL, ll)) * rho_T
    return complex(float(np.sqrt((1.0 + 2.0 * F) / (1.0 - F))), 1.0e-6)


# Cotterell et al. (2017) Table 2 Cauchy-RH parameters (Eqs. 7-9);
# Petters & Kreidenweis (2007) Table 1 CCN kappa: (NH4)2SO4=0.61, (NH4)3H(SO4)2=0.65 (used as ABS proxy)
_COTT = {
    "AS":  {"n0": [1.3764, 0.8552e-2, -2.7632e-4, 3.3769e-6, -1.5096e-8],
            "n1": [-5.7022e-2, 46.6467e-4, -82.4706e-6, 42.4736e-8],
            "n_dry": 1.521, "rho_dry": 1.77, "kappa": 0.61, "drh": 0.80, "erh": 0.35},
    "ABS": {"n0": [1.4649, 0.0690e-2, -0.4877e-4, 0.6234e-6, -0.3336e-8],
            "n1": [3.8202e-2, 4.1621e-4, -6.4225e-6, -0.5106e-8],
            "n_dry": 1.473, "rho_dry": 1.78, "kappa": 0.65, "drh": 0.40, "erh": 0.05},
}


def nh4_shell_props(species, rh_frac, wl_um, metastable=True):
    p = _COTT[species]
    rh_cut = p["erh"] if metastable else p["drh"]
    if rh_frac < rh_cut:
        return 1.0, complex(p["n_dry"], 1e-6)
    aw = float(np.clip(rh_frac, rh_cut, 0.98))
    v_rat = 1.0 + p["kappa"] * aw / (1.0 - aw)
    rhp = 100.0 * aw
    n0 = sum(c * (rhp ** i) for i, c in enumerate(p["n0"]))
    n1 = sum(c * (rhp ** i) for i, c in enumerate(p["n1"]))
    n_val = n0 + n1 * ((0.525 / float(np.clip(wl_um, 0.370, 0.950))) ** 2 - 1.0)
    n_val = float(np.clip(n_val, h2so4_m(wl_um, 0.0, 298.15).real, p["n_dry"]))
    return float(v_rat), complex(n_val, 1e-6)


def surface_coverage_to_fs(theta_ml, bet_m2_g):
    return float((theta_ml * N_MONOLAYER_H2SO4 * bet_m2_g * 1e4 / N_AVOGADRO) * M_H2SO4)


def compute_coated_radii(r_core, w_num, f_s_dry, rh_frac, T_K=273.15,
                         species="H2SO4", partitioning="uniform_mass", metastable=True):
    r_core = np.asarray(r_core, dtype=np.float64)
    if f_s_dry <= 0.0:
        return {"r_out": r_core.copy(), "f_shell": 0.0, "m_shell": lambda wl: complex(1.43, 1e-6)}
    if species == "H2SO4":
        w_eq = 1.0 if rh_frac <= 1e-5 else h2so4_wt_from_rh(rh_frac, T_K)
        vol_per_fs = RHO_DUST / (w_eq * h2so4_density(w_eq, T_K))
        m_fn = lambda wl: h2so4_m(wl, w_eq, T_K)
    elif species in ("AS", "ABS"):
        v_rat, _ = nh4_shell_props(species, rh_frac, 0.550, metastable=metastable)
        vol_per_fs = (RHO_DUST / _COTT[species]["rho_dry"]) * v_rat
        m_fn = lambda wl: nh4_shell_props(species, rh_frac, wl, metastable=metastable)[1]
    elif species == "CaSO4":
        vol_per_fs = RHO_DUST / 2.96
        m_fn = lambda wl: complex(1.54, 1e-6)
    else:
        raise ValueError(species)

    Vc = (4.0 * np.pi / 3.0) * (r_core ** 3)
    Vc_tot = float(np.sum(w_num * Vc))
    Vs_tot = f_s_dry * vol_per_fs * Vc_tot
    if partitioning == "uniform_mass":
        wt = Vc
    elif partitioning == "surface_proportional":
        wt = r_core ** 2
    elif partitioning == "condensation":
        Kn = 0.066 / r_core
        wt = r_core * (1.0 + Kn) / (1.0 + 1.71 * Kn + 1.333 * Kn * Kn)
    else:
        raise ValueError(partitioning)
    Vs_i = Vs_tot * (wt / float(np.sum(w_num * wt)))
    r_out = (3.0 * (Vc + Vs_i) / (4.0 * np.pi)) ** (1.0 / 3.0)
    return {"r_out": r_out, "f_shell": float(Vs_tot / (Vc_tot + Vs_tot)), "m_shell": m_fn}


# ==============================================================================
# SECTION 3: EFFECTIVE-MEDIUM THEORIES & WIDENED / AERONET-BOUNDED INVERSION
# ==============================================================================
AERONET_ANGLES = np.array([3.0, 5.0, 7.0, 10.0, 15.0, 20.0, 30.0, 45.0, 60.0, 75.0, 90.0, 105.0, 120.0, 135.0, 150.0])


def emt_mg(mc, ms, f_sh):
    ec, es = mc ** 2, ms ** 2
    fc = 1.0 - f_sh
    m = np.sqrt(es * (ec + 2 * es + 2 * fc * (ec - es)) / (ec + 2 * es - fc * (ec - es)))
    return complex(-m if m.imag < 0 else m)


def emt_bruggeman(mc, ms, f_sh):
    """Symmetric Bruggeman EMT: (1-f_sh)*(ec-eB)/(ec+2eB) + f_sh*(es-eB)/(es+2eB) = 0."""
    ec, es = mc ** 2, ms ** 2
    fc = 1.0 - f_sh
    b = (3.0 * fc - 1.0) * ec + (3.0 * f_sh - 1.0) * es
    disc = np.sqrt(b * b + 8.0 * ec * es)
    r1, r2 = (b + disc) / 4.0, (b - disc) / 4.0
    e = r1 if (r1.real > 0.0 and r1.imag >= -1e-14) else r2
    m = np.sqrt(e)
    return complex(-m if m.imag < 0 else m)


def build_sulfate_acc_psd(Dg_um=0.25, sigma_g=1.60, D_min=0.02, D_max=2.5, n_per_decade=64):
    """Lognormal accumulation-mode aqueous H2SO4 droplet PSD (unit number weight)."""
    n_bins = int(np.ceil(np.log10(D_max / D_min) * n_per_decade))
    edges = np.linspace(np.log10(D_min), np.log10(D_max), n_bins + 1)
    dlogD = edges[1] - edges[0]
    D = 10.0 ** (0.5 * (edges[:-1] + edges[1:]))
    lns = np.log(sigma_g)
    dN = (np.log(10.0) / (np.sqrt(2.0 * np.pi) * lns)) * np.exp(-0.5 * (np.log(D / Dg_um) / lns) ** 2)
    w = dN * dlogD
    w /= np.sum(w)
    r = 0.5 * D
    V_unit = float(np.sum(w * (4.0 * np.pi / 3.0) * (r ** 3)))
    Deff = float(np.sum(w * D ** 3) / np.sum(w * D ** 2))
    return {"r_um": r, "w_num": w, "V_unit": V_unit, "Deff": Deff, "Dg": Dg_um, "sigma_g": sigma_g}


def combine_optics(opt_list, frac_list):
    """Linear optical superposition for external mixtures and partially coated ensembles."""
    ext = sum(f * o["ext"] for f, o in zip(frac_list, opt_list))
    sca = sum(f * o["sca"] for f, o in zip(frac_list, opt_list))
    absp = sum(f * o["abs"] for f, o in zip(frac_list, opt_list))
    back_sr = sum(f * o["back_sr"] for f, o in zip(frac_list, opt_list))
    g = sum(f * o["sca"] * o["g"] for f, o in zip(frac_list, opt_list)) / sca
    out = {
        "ext": float(ext), "sca": float(sca), "abs": float(absp), "back_sr": float(back_sr),
        "ssa": float(sca / ext), "g": float(g), "lidar_ratio": float(ext / back_sr),
    }
    if "P_theta" in opt_list[0]:
        out["P_theta"] = sum(f * o["sca"] * o["P_theta"] for f, o in zip(frac_list, opt_list)) / sca
    return out


def invert_m_wide(r_out, w_num, wl_um, target_cs, m_init, n_min=1.32, n_max=2.40):
    """
    Wide-grid unconstrained and AERONET-bounded homogeneous-sphere optical inversion at
    wet outer radius distribution r_out:
      1) Evaluates Maxwell-Garnett homogeneous sphere (g_MG, PF_MG%) and absorption-matched
         k_abs at n = n_MG.
      2) Globally scans n over wide unconstrained range [1.32, 2.40] (step 0.04, then local
         0.01 refinement over +/-0.05 around the coarse optimum) to guarantee no artificial
         boundary clipping (unlike the prior [1.36, 1.66] grid).
      3) Separately finds the optimum within AERONET V3 operational RRI bounds [1.33, 1.60]
         (Sinyuk et al., 2020, Sect. 5.4.2), reusing cached evaluations where available.
    """
    ev = _get_homog_evaluator(r_out, w_num, wl_um)
    ext_t, abs_t, P_t = target_cs["ext"], target_cs["abs"], target_cs["P_theta"]
    log_Pt = np.log(np.maximum(P_t, 1e-12))
    h_mg = ev.evaluate(m_init)
    pf_mg = 100.0 * float(np.sqrt(np.mean((h_mg["P_theta"] / P_t - 1.0) ** 2)))

    k_at_mg = max(float(m_init.imag), 1e-6)
    for _ in range(4):
        h_tmp = ev.evaluate_batch([complex(float(m_init.real), k_at_mg)], need_ang=False)
        k_at_mg *= abs_t / max(float(h_tmp["abs"][0]), 1e-18)

    cache = {}

    def eval_n_batch(n_list, n_iter=2):
        todo = []
        seen = set()
        for nv in n_list:
            key = round(float(nv), 4)
            if key in seen:
                continue
            seen.add(key)
            if key in cache and cache[key][6] >= n_iter:
                continue
            todo.append(key)
        if todo:
            n_arr = np.array(todo, dtype=np.float64)
            k_arr = np.array([cache[k][2] if k in cache else k_at_mg for k in todo], dtype=np.float64)
            for _ in range(n_iter):
                h_ab = ev.evaluate_batch(n_arr + 1.0j * k_arr, need_ang=False)
                k_arr *= abs_t / np.maximum(h_ab["abs"], 1e-18)
            h_list = ev.evaluate_batch(n_arr + 1.0j * k_arr, need_ang=True)
            for key, k_try, h in zip(todo, k_arr, h_list):
                log_pf = float(np.sqrt(np.mean((np.log(np.maximum(h["P_theta"], 1e-12)) - log_Pt) ** 2)))
                pf_rms = 100.0 * float(np.sqrt(np.mean((h["P_theta"] / P_t - 1.0) ** 2)))
                cost = (2.0 * (h["ext"] / ext_t - 1.0)) ** 2 + (3.0 * (h["abs"] / abs_t - 1.0)) ** 2 + log_pf ** 2
                cache[key] = (cost, float(key), float(k_try), pf_rms, h["ssa"], h["g"], n_iter, h)
        return [cache[round(float(nv), 4)] for nv in n_list]

    # Batch 1: wide coarse scan [1.32, 2.40] step 0.04 (28 pts) + AERONET V3 coarse [1.33, 1.60] (10 pts)
    coarse_n = np.round(np.linspace(n_min, n_max, 28), 4)
    a_nodes = sorted(set(list(np.round(np.linspace(1.33, 1.60, 10), 4)) + [nv for nv in coarse_n if 1.33 <= nv <= 1.60]))
    eval_n_batch(list(coarse_n) + a_nodes, n_iter=2)
    best = min((cache[round(float(nv), 4)] for nv in coarse_n), key=lambda x: x[0])
    abest = min((cache[round(float(nv), 4)] for nv in a_nodes), key=lambda x: x[0])

    # Batch 2: local refinement around unconstrained (+/-0.05 step 0.01) & AERONET (+/-0.03 step 0.005) optima
    lo, hi = max(n_min, best[1] - 0.05), min(n_max, best[1] + 0.05)
    fine_w = np.round(np.arange(lo, hi + 1e-9, 0.01), 4)
    alo, ahi = max(1.33, abest[1] - 0.03), min(1.60, abest[1] + 0.03)
    fine_a = np.round(np.arange(alo, ahi + 1e-9, 0.005), 4)
    eval_n_batch(list(fine_w) + list(fine_a), n_iter=2)
    best = min([best] + [cache[round(float(nv), 4)] for nv in fine_w], key=lambda x: x[0])
    abest = min([abest] + [cache[round(float(nv), 4)] for nv in fine_a], key=lambda x: x[0])
    if 1.33 <= best[1] <= 1.60 and best[0] < abest[0]:
        abest = best

    # Batch 3: final polish on k at unconstrained and AERONET optima
    eval_n_batch([best[1], abest[1]], n_iter=4)
    best = cache[round(float(best[1]), 4)]
    abest = cache[round(float(abest[1]), 4)]
    assert n_min + 0.005 < best[1] < n_max - 0.005, f"Unconstrained n_inv={best[1]} hit grid boundary!"

    return {
        "k_abs": float(k_at_mg),
        "n_inv": best[1], "k_inv": best[2], "pf_mg_pct": pf_mg, "pf_inv_pct": best[3],
        "ssa_ret": best[4], "g_mg": h_mg["g"], "g_inv": best[5], "cost_inv": best[0],
        "n_aero": abest[1], "k_aero": abest[2], "pf_aero_pct": abest[3], "g_aero": abest[5],
        "P_mg": h_mg["P_theta"], "P_inv": best[7]["P_theta"], "P_aero": abest[7]["P_theta"],
    }


def _bimodal_vol_weights(ln_r, dln_r, Cvf, rvf, sf, Cvc, rvc, sc):
    lsf, lsc = np.log(sf), np.log(sc)
    dv = ((Cvf / (np.sqrt(2.0 * np.pi) * lsf)) * np.exp(-0.5 * ((ln_r - np.log(rvf)) / lsf) ** 2) +
          (Cvc / (np.sqrt(2.0 * np.pi) * lsc)) * np.exp(-0.5 * ((ln_r - np.log(rvc)) / lsc) ** 2))
    return dv * dln_r


def _psd_stats(r_arr, v_w):
    v_tot = float(np.sum(v_w))
    r_eff = v_tot / max(float(np.sum(v_w / r_arr)), 1e-30)
    mf = r_arr <= 0.5  # D <= 1.0 um cut matching Baldo et al. (2023)
    mc = ~mf
    vf, vc = float(np.sum(v_w[mf])), float(np.sum(v_w[mc]))
    r_eff_f = vf / max(float(np.sum(v_w[mf] / r_arr[mf])), 1e-30)
    r_eff_c = vc / max(float(np.sum(v_w[mc] / r_arr[mc])), 1e-30)
    return {"V_tot": v_tot, "r_eff": r_eff, "r_eff_f": r_eff_f, "r_eff_c": r_eff_c, "f_Vf": vf / v_tot}


def run_joint_4band_inversion(kevs, K_table, n_coarse, r_grid, ln_r, dln_r, V_dry, V_wet,
                              targets_4, fixed_widths=True, check_linear_n=False):
    """
    Genuine 4-wavelength (440/675/870/1020 nm) joint bimodal-lognormal PSD + (n, k(wl))
    homogeneous-sphere inversion under both unconstrained [1.32, 2.40] and AERONET V3
    operational [1.33, 1.60] bounds. All reported optima use exact Mie kernel evaluations.
    """
    w_ext = 2.0 / np.sqrt(4.0)
    w_pf = 1.0 / np.sqrt(4.0 * len(AERONET_ANGLES))
    if fixed_widths:
        lo = np.log([1e-6 * V_dry, 0.05, 1e-4 * V_dry, 0.65])
        hi = np.log([20.0 * V_dry, 0.95, 50.0 * V_dry, 6.00])
        x0 = np.log([0.05 * V_wet, 0.36, 0.95 * V_wet, 1.60])
    else:
        lo = np.log([1e-6 * V_dry, 0.05, 1.30, 1e-4 * V_dry, 0.65, 1.30])
        hi = np.log([20.0 * V_dry, 0.95, 2.20, 50.0 * V_dry, 6.00, 2.20])
        x0 = np.log([0.05 * V_wet, 0.36, 1.48, 0.95 * V_wet, 1.60, 1.55])

    def unpack(x):
        if fixed_widths:
            Cvf, rvf, Cvc, rvc = np.exp(x)
            return Cvf, rvf, 1.48, Cvc, rvc, 1.55
        return tuple(np.exp(x))

    def fit_psd(Ks_4, x_init, max_nfev=120, tol=1e-7):
        def res(x):
            vw = _bimodal_vol_weights(ln_r, dln_r, *unpack(x))
            out = []
            for j in range(4):
                Ke, Ks, _, Kang = Ks_4[j]
                t = targets_4[j]
                ext, sca = float(Ke @ vw), float(Ks @ vw)
                P = (Kang @ vw) / max(sca, 1e-30)
                out.append(w_ext * (ext / t["ext"] - 1.0))
                out.extend(w_pf * (np.log(np.maximum(P, 1e-12)) - t["log_P"]))
            return np.array(out, dtype=np.float64)

        sol = least_squares(res, np.clip(x_init, lo + 1e-6, hi - 1e-6), bounds=(lo, hi),
                            xtol=tol, ftol=tol, max_nfev=max_nfev)
        return sol.x, float(np.sum(sol.fun ** 2)), unpack(sol.x)

    exact_cache = {}

    def eval_exact_nvec(n_vec, x_init, n_k_iter=3):
        ckey = tuple(round(float(z), 4) for z in n_vec)
        if ckey in exact_cache:
            return exact_cache[ckey]
        k_vec = np.array([0.0025, 0.0022, 0.0020, 0.0020], dtype=np.float64)
        Ks_4 = [tuple(arr[0] for arr in kevs[j].kernels_batch([complex(n_vec[j], k_vec[j])], need_ang=True))
                for j in range(4)]
        xc, _, p = fit_psd(Ks_4, x_init, max_nfev=100, tol=1e-6)
        vw = _bimodal_vol_weights(ln_r, dln_r, *p)
        # Fast k-polishing at fixed PSD (need_ang=False, ~1 ms/iter) converges abs_err to <0.01%
        for j in range(4):
            k_vec[j] = float(np.clip(k_vec[j] * (targets_4[j]["abs"] / max(float(Ks_4[j][2] @ vw), 1e-30)), 1e-6, 0.1))
        for _ in range(n_k_iter):
            done = True
            for j in range(4):
                _, _, Ka, _ = kevs[j].kernels_batch([complex(n_vec[j], k_vec[j])], need_ang=False)
                rat = targets_4[j]["abs"] / max(float(Ka[0] @ vw), 1e-30)
                k_vec[j] = float(np.clip(k_vec[j] * rat, 1e-6, 0.1))
                if abs(rat - 1.0) > 5e-4:
                    done = False
            if done:
                break
        # Final exact kernel + warm-started PSD polish at converged k_vec
        Ks_4 = [tuple(arr[0] for arr in kevs[j].kernels_batch([complex(n_vec[j], k_vec[j])], need_ang=True))
                for j in range(4)]
        xc, _, p = fit_psd(Ks_4, xc, max_nfev=80, tol=1e-7)
        vw = _bimodal_vol_weights(ln_r, dln_r, *p)
        # One final fast k-adjustment if PSD shifted slightly
        for j in range(4):
            k_vec[j] = float(np.clip(k_vec[j] * (targets_4[j]["abs"] / max(float(Ks_4[j][2] @ vw), 1e-30)), 1e-6, 0.1))
        Ks_4 = [tuple(arr[0] for arr in kevs[j].kernels_batch([complex(n_vec[j], k_vec[j])], need_ang=True))
                for j in range(4)]
        cost, pfs, exts, abss, ssas = 0.0, [], [], [], []
        for j in range(4):
            Ke, Ks, Ka, Kang = Ks_4[j]
            t = targets_4[j]
            ext, sca, absp = float(Ke @ vw), float(Ks @ vw), float(Ka @ vw)
            P = (Kang @ vw) / max(sca, 1e-30)
            re, ra = ext / t["ext"] - 1.0, absp / t["abs"] - 1.0
            lpf = float(np.sqrt(np.mean((np.log(np.maximum(P, 1e-12)) - t["log_P"]) ** 2)))
            cost += 0.25 * ((2.0 * re) ** 2 + (3.0 * ra) ** 2 + lpf ** 2)
            pfs.append(100.0 * float(np.sqrt(np.mean((P / t["P_theta"] - 1.0) ** 2))))
            exts.append(100.0 * re); abss.append(100.0 * ra); ssas.append(sca / ext)
        rec = {
            "cost": cost, "n": float(n_vec[0]), "n_vec": np.array(n_vec, dtype=np.float64),
            "k": k_vec, "params": p, "x_psd": xc, "stats": _psd_stats(r_grid, vw),
            "pf_rms": pfs, "pf_mean": float(np.mean(pfs)), "pf_max": float(np.max(pfs)),
            "ext_err": exts, "abs_err": abss, "ssa": ssas,
        }
        exact_cache[ckey] = rec
        return rec

    # Global coarse scan using shared precomputed 4-band Mie kernel table
    coarse = []
    for idx_n, nv in enumerate(n_coarse):
        Ks_4 = [(K_table[j][0][idx_n], K_table[j][1][idx_n], K_table[j][2][idx_n], K_table[j][3][idx_n]) for j in range(4)]
        xs, cs_, _ = fit_psd(Ks_4, x0, max_nfev=60, tol=1e-5)
        coarse.append((cs_, float(nv), xs))
    best_c = min(coarse, key=lambda z: z[0])
    aero_c = min([z for z in coarse if 1.33 - 1e-6 <= z[1] <= 1.60 + 1e-6], key=lambda z: z[0])

    def eval_batch_n(n_vals, x_init, n_k_iter=3):
        """Vectorized batch kernel evaluation across candidate n values (identical to scalar eval_exact_nvec)."""
        todo = [float(nv) for nv in n_vals if (round(float(nv), 4),) * 4 not in exact_cache]
        if todo:
            M_b = len(todo)
            n_arr = np.array(todo, dtype=np.float64)
            k0 = np.array([0.0025, 0.0022, 0.0020, 0.0020], dtype=np.float64)
            # Step 1: batch initial kernels across all todo n values at once
            Kb0 = [kevs[j].kernels_batch(n_arr + 1.0j * k0[j], need_ang=True) for j in range(4)]
            xcs, vws, k_mat = [], [], np.empty((M_b, 4), dtype=np.float64)
            for i in range(M_b):
                Ks_4 = [(Kb0[j][0][i], Kb0[j][1][i], Kb0[j][2][i], Kb0[j][3][i]) for j in range(4)]
                xc, _, p = fit_psd(Ks_4, x_init, max_nfev=100, tol=1e-6)
                vw = _bimodal_vol_weights(ln_r, dln_r, *p)
                xcs.append(xc); vws.append(vw)
                for j in range(4):
                    k_mat[i, j] = float(np.clip(k0[j] * (targets_4[j]["abs"] / max(float(Ks_4[j][2] @ vw), 1e-30)), 1e-6, 0.1))
            # Step 2: batch k-polishing across all M_b candidates at once (need_ang=False)
            for _ in range(n_k_iter):
                done = True
                for j in range(4):
                    _, _, Ka_b, _ = kevs[j].kernels_batch(n_arr + 1.0j * k_mat[:, j], need_ang=False)
                    for i in range(M_b):
                        rat = targets_4[j]["abs"] / max(float(Ka_b[i] @ vws[i]), 1e-30)
                        k_mat[i, j] = float(np.clip(k_mat[i, j] * rat, 1e-6, 0.1))
                        if abs(rat - 1.0) > 5e-4:
                            done = False
                if done:
                    break
            # Step 3: batch exact kernels at converged k_mat + warm-started PSD polish
            Kb1 = [kevs[j].kernels_batch(n_arr + 1.0j * k_mat[:, j], need_ang=True) for j in range(4)]
            xcs2, ps2, vws2 = [], [], []
            for i in range(M_b):
                Ks_4 = [(Kb1[j][0][i], Kb1[j][1][i], Kb1[j][2][i], Kb1[j][3][i]) for j in range(4)]
                xc, _, p = fit_psd(Ks_4, xcs[i], max_nfev=80, tol=1e-7)
                vw = _bimodal_vol_weights(ln_r, dln_r, *p)
                xcs2.append(xc); ps2.append(p); vws2.append(vw)
                for j in range(4):
                    k_mat[i, j] = float(np.clip(k_mat[i, j] * (targets_4[j]["abs"] / max(float(Ks_4[j][2] @ vw), 1e-30)), 1e-6, 0.1))
            # Step 4: final batch exact kernels
            Kb2 = [kevs[j].kernels_batch(n_arr + 1.0j * k_mat[:, j], need_ang=True) for j in range(4)]
            for i, nv in enumerate(todo):
                vw = vws2[i]
                cost, pfs, exts, abss, ssas = 0.0, [], [], [], []
                for j in range(4):
                    Ke, Ks, Ka, Kang = Kb2[j][0][i], Kb2[j][1][i], Kb2[j][2][i], Kb2[j][3][i]
                    t = targets_4[j]
                    ext, sca, absp = float(Ke @ vw), float(Ks @ vw), float(Ka @ vw)
                    P = (Kang @ vw) / max(sca, 1e-30)
                    re, ra = ext / t["ext"] - 1.0, absp / t["abs"] - 1.0
                    lpf = float(np.sqrt(np.mean((np.log(np.maximum(P, 1e-12)) - t["log_P"]) ** 2)))
                    cost += 0.25 * ((2.0 * re) ** 2 + (3.0 * ra) ** 2 + lpf ** 2)
                    pfs.append(100.0 * float(np.sqrt(np.mean((P / t["P_theta"] - 1.0) ** 2))))
                    exts.append(100.0 * re); abss.append(100.0 * ra); ssas.append(sca / ext)
                ckey = (round(nv, 4),) * 4
                exact_cache[ckey] = {
                    "cost": cost, "n": nv, "n_vec": np.array([nv] * 4, dtype=np.float64),
                    "k": k_mat[i].copy(), "params": ps2[i], "x_psd": xcs2[i], "stats": _psd_stats(r_grid, vw),
                    "pf_rms": pfs, "pf_mean": float(np.mean(pfs)), "pf_max": float(np.max(pfs)),
                    "ext_err": exts, "abs_err": abss, "ssa": ssas,
                }
        return [exact_cache[(round(float(nv), 4),) * 4] for nv in n_vals]

    def refine(n_cen, x_init, lb, hb):
        best = None
        for step, rad in [(0.02, 0.06), (0.005, 0.02)]:
            cen = n_cen if best is None else best["n"]
            xst = x_init if best is None else best["x_psd"]
            n_cand = np.unique(np.round(np.clip(np.arange(cen - rad, cen + rad + 1e-9, step), lb, hb), 4))
            for r in eval_batch_n(n_cand, xst, n_k_iter=3):
                if best is None or r["cost"] < best["cost"]:
                    best = r
        return best

    res_u = refine(best_c[1], best_c[2], 1.32, 2.40)
    if 1.33 <= res_u["n"] <= 1.60 and abs(best_c[1] - aero_c[1]) < 1e-4:
        res_a = res_u
    else:
        res_a = refine(aero_c[1], aero_c[2], 1.33, 1.60)
        if 1.33 <= res_u["n"] <= 1.60 and res_u["cost"] < res_a["cost"]:
            res_a = res_u
    res_lin = None
    if check_linear_n:
        wls = [0.440, 0.675, 0.870, 1.020]
        res_lin = res_u
        for slope in [-0.20, -0.10, -0.05, 0.05, 0.10, 0.20]:
            nv_l = [float(np.clip(res_u["n"] + slope * (wl - 0.675), 1.32, 2.40)) for wl in wls]
            rl = eval_exact_nvec(nv_l, res_u["x_psd"], n_k_iter=3)
            if rl["cost"] < res_lin["cost"]:
                res_lin = rl
    return {"uncon": res_u, "aero": res_a, "linear": res_lin}


# ==============================================================================
# SECTION 4: FOURIER ADDING-DOUBLING RADIATIVE TRANSFER & FERNALD-KLETT LIDAR
# ==============================================================================
def legendre_moments(mu_gl, w_gl, P_gl, n_mom):
    Pn = P_gl / (0.5 * np.dot(w_gl, P_gl))
    b = np.empty(n_mom + 1)
    p0, p1 = np.ones_like(mu_gl), mu_gl.copy()
    b[0] = 0.5 * np.dot(w_gl, Pn * p0)
    b[1] = 0.5 * np.dot(w_gl, Pn * p1)
    for l in range(2, n_mom + 1):
        p2 = ((2 * l - 1) * mu_gl * p1 - (l - 1) * p0) / l
        b[l] = 0.5 * np.dot(w_gl, Pn * p2)
        p0, p1 = p1, p2
    return b


def rayleigh_tau(wl_um):
    return float(0.008569 * (wl_um ** -4) * (1.0 + 0.0113 * wl_um ** -2 + 0.00013 * wl_um ** -4))


def rayleigh_phase(c, dep=0.0279):
    g = (1.0 - dep) / (1.0 + 0.5 * dep)
    return 0.75 * (1.0 + g * c * c) / (1.0 + 0.25 * (g - 1.0))


def rayleigh_moments(n_mom, dep=0.0279):
    g = (1.0 - dep) / (1.0 + 0.5 * dep)
    b = np.zeros(n_mom + 1)
    b[0] = 1.0
    if n_mom >= 2:
        b[2] = (2.0 * g) / (5.0 * (3.0 + g))
    return b


def _phase_fourier(m, betas, mu):
    L, n = len(betas) - 1, len(mu)
    P_pp = np.zeros((n, n))
    P_pm = np.zeros((n, n))
    if m > L:
        return P_pp, P_pm
    s = np.sqrt(np.maximum(1.0 - mu * mu, 0.0))
    c_mm = 1.0
    for k in range(1, m + 1):
        c_mm *= np.sqrt((2.0 * k - 1.0) / (2.0 * k))
    Yp = c_mm * (s ** m)
    out = np.outer(Yp, Yp)
    wl = (2 * m + 1) * betas[m]
    P_pp += wl * out
    P_pm += wl * out
    if m + 1 <= L:
        Yc = np.sqrt(2.0 * m + 1.0) * mu * Yp
        out = np.outer(Yc, Yc)
        wl = (2 * m + 3) * betas[m + 1]
        P_pp += wl * out
        P_pm -= wl * out
    for l in range(m + 2, L + 1):
        Yn = ((2 * l - 1) * mu * Yc - np.sqrt((l - 1) ** 2 - m * m) * Yp) / np.sqrt(l * l - m * m)
        out = np.outer(Yn, Yn)
        wl = (2 * l + 1) * betas[l]
        P_pp += wl * out
        P_pm += wl * out if ((l - m) % 2 == 0) else -wl * out
        Yp, Yc = Yc, Yn
    return P_pp, P_pm


def _doubling(tau, omega, betas, m, mu_all, w_q, nq):
    na = len(mu_all)
    if tau <= 1e-12 or omega <= 0.0:
        return np.zeros((na, na)), np.zeros((na, na))
    P_pp, P_pm = _phase_fourier(m, betas, mu_all)
    K = max(0, int(np.ceil(np.log2(max(tau / 1e-8, 1.0)))))
    dt = tau / (2 ** K)
    inv_m = 1.0 / mu_all
    sum_inv = inv_m[:, None] + inv_m[None, :]
    R = (omega / (4.0 * (mu_all[:, None] + mu_all[None, :]))) * (1.0 - np.exp(-dt * sum_inv)) * P_pm
    diff_inv = inv_m[:, None] - inv_m[None, :]
    ea = np.exp(-dt * inv_m)
    with np.errstate(divide="ignore", invalid="ignore"):
        kern = np.where(np.abs(diff_inv * dt) < 1e-6,
                        dt * np.exp(-0.5 * dt * sum_inv) * (1.0 + (dt * diff_inv) ** 2 / 24.0),
                        (ea[None, :] - ea[:, None]) / diff_inv)
    T = (omega / (4.0 * mu_all[:, None] * mu_all[None, :])) * kern * P_pp
    qw = np.zeros(na)
    qw[:nq] = 2.0 * mu_all[:nq] * w_q
    Iq = np.eye(nq)
    tc = dt
    for _ in range(K):
        ed = np.exp(-tc * inv_m)
        A = R[:, :nq] * qw[None, :nq]
        Tm = T[:, :nq] * qw[None, :nq]
        Aq = A[:nq, :]
        Dq = np.linalg.solve(Iq - Aq @ Aq, T[:nq, :] + Aq @ (R[:nq, :] * ed[None, :]))
        Uf = R * ed[None, :] + A @ Dq
        Df = T + A @ Uf[:nq, :]
        R = R + ed[:, None] * Uf + Tm @ Uf[:nq, :]
        T = ed[:, None] * Df + T * ed[None, :] + Tm @ Dq
        tc *= 2.0
    return R, T


def _add_layers(R1, T1, t1, R2, T2, t2, mu_all, w_q, nq):
    na = len(mu_all)
    inv_m = 1.0 / mu_all
    e1, e2 = np.exp(-t1 * inv_m), np.exp(-t2 * inv_m)
    qw = np.zeros(na)
    qw[:nq] = 2.0 * mu_all[:nq] * w_q
    A1, A2 = R1[:, :nq] * qw[None, :nq], R2[:, :nq] * qw[None, :nq]
    T1m, T2m = T1[:, :nq] * qw[None, :nq], T2[:, :nq] * qw[None, :nq]
    Dq = np.linalg.solve(np.eye(nq) - A1[:nq, :] @ A2[:nq, :], T1[:nq, :] + A1[:nq, :] @ (R2[:nq, :] * e1[None, :]))
    Uf = R2 * e1[None, :] + A2 @ Dq
    Df = T1 + A1 @ Uf[:nq, :]
    return R1 + e1[:, None] * Uf + T1m @ Uf[:nq, :], e2[:, None] * Df + T2 * e1[None, :] + T2m @ Dq


_RT_ATM_CACHE = {}
_RT_RAY_CACHE = {}


def solve_toa_rt(tau_aer, omega_aer, betas_aer, P_aer_fn, wl_um,
                 sza_deg=60.0, vza_deg=20.0, dphi_deg=120.0, rho_s=0.02, f_ray_bot=0.30, n_quad=12):
    mu0, muv = float(np.cos(np.deg2rad(sza_deg))), float(np.cos(np.deg2rad(vza_deg)))
    dphi = float(np.deg2rad(dphi_deg))
    cos_Th = -mu0 * muv + np.sqrt(1.0 - mu0 * mu0) * np.sqrt(1.0 - muv * muv) * np.cos(dphi)
    P_aer_c = float(P_aer_fn(cos_Th))
    ba_arr = np.asarray(betas_aer, dtype=np.float64)
    atm_key = (float(tau_aer), float(omega_aer), ba_arr.tobytes(), P_aer_c,
               float(wl_um), float(sza_deg), float(vza_deg), float(dphi_deg), float(f_ray_bot), int(n_quad))
    atm = _RT_ATM_CACHE.get(atm_key)
    if atm is None:
        tau_R = rayleigh_tau(wl_um)
        tau_Rt, tau_Rb = (1.0 - f_ray_bot) * tau_R, f_ray_bot * tau_R
        gx, gw = np.polynomial.legendre.leggauss(n_quad)
        mu_q, w_q = 0.5 * (gx + 1.0), 0.5 * gw
        mu_all = np.concatenate((mu_q, [mu0, muv]))
        i0, iv = n_quad, n_quad + 1
        M = 2 * n_quad
        b_R = rayleigh_moments(M)
        tau_b = tau_aer + tau_Rb
        if tau_b > 0.0:
            om_b = (tau_aer * omega_aer + tau_Rb) / tau_b
            ba = np.zeros(M + 1)
            nb = min(len(ba_arr), M + 1)
            ba[:nb] = ba_arr[:nb]
            b_b = (tau_aer * omega_aer * ba + tau_Rb * b_R) / max(tau_aer * omega_aer + tau_Rb, 1e-15)
        else:
            om_b, b_b = 1.0, b_R.copy()

        f_dm = float(np.clip(b_b[M], 0.0, 0.99)) if len(b_b) > M else 0.0
        tau_bs = (1.0 - om_b * f_dm) * tau_b
        om_bs = ((1.0 - f_dm) * om_b) / max(1.0 - om_b * f_dm, 1e-15)
        b_bs = (b_b[:M] - f_dm) / max(1.0 - f_dm, 1e-15)
        b_bs[0] = 1.0
        b_Rs = b_R[:M]

        att = float(np.exp(-tau_Rt * (1.0 / mu0 + 1.0 / muv)))
        R_atm = 0.0
        R0 = T0 = R0_bot = None
        for m in range(M):
            Rb, Tb = _doubling(tau_bs, om_bs, b_bs, m, mu_all, w_q, n_quad)
            if m <= 2:
                rkey = (round(tau_Rt, 12), m, float(sza_deg), float(vza_deg), int(n_quad))
                rt_pair = _RT_RAY_CACHE.get(rkey)
                if rt_pair is None:
                    rt_pair = _doubling(tau_Rt, 1.0, b_Rs, m, mu_all, w_q, n_quad)
                    _RT_RAY_CACHE[rkey] = rt_pair
                Rt, Tt = rt_pair
                Rc, Tc = _add_layers(Rt, Tt, tau_Rt, Rb, Tb, tau_bs, mu_all, w_q, n_quad)
                if m == 0:
                    R0, T0 = Rc, Tc
                    R_atm += Rc[iv, i0]
                    R0_bot, _ = _add_layers(Rb, Tb, tau_bs, Rt, Tt, tau_Rt, mu_all, w_q, n_quad)
                else:
                    R_atm += 2.0 * Rc[iv, i0] * np.cos(m * dphi)
            else:
                # Upper Rayleigh layer has zero moments for m > 2 (Rt = Tt = 0 identically)
                R_atm += 2.0 * (att * Rb[iv, i0]) * np.cos(m * dphi)

        # TMS un-truncated single-scattering correction
        if tau_b > 0.0:
            P_ex = (tau_aer * omega_aer * P_aer_c + tau_Rb * float(rayleigh_phase(cos_Th))) / max(tau_aer * omega_aer + tau_Rb, 1e-15)
            p0, p1 = 1.0, cos_Th
            P_tr = b_bs[0] * p0 + 3.0 * b_bs[1] * p1
            for l in range(2, len(b_bs)):
                p2 = ((2 * l - 1) * cos_Th * p1 - (l - 1) * p0) / l
                P_tr += (2 * l + 1) * b_bs[l] * p2
                p0, p1 = p1, p2
            ss_ex = att * (om_b / (4.0 * (mu0 + muv))) * (1.0 - np.exp(-tau_b * (1.0 / mu0 + 1.0 / muv))) * P_ex
            ss_tr = att * (om_bs / (4.0 * (mu0 + muv))) * (1.0 - np.exp(-tau_bs * (1.0 / mu0 + 1.0 / muv))) * P_tr
            R_atm += (ss_ex - ss_tr)

        qw_q = 2.0 * mu_q * w_q
        s_bar = float(np.dot(qw_q, R0_bot[:n_quad, :n_quad] @ qw_q))
        tau_ts = tau_Rt + tau_bs
        td0 = float(np.exp(-tau_ts / mu0) + np.dot(qw_q, T0[:n_quad, i0]))
        tuv = float(np.exp(-tau_ts / muv) + np.dot(qw_q, T0[:n_quad, iv]))
        r_hem0 = float(np.dot(qw_q, R0[:n_quad, i0]))
        t_hem = float(np.dot(qw_q, np.exp(-tau_ts / mu_q)) + np.dot(qw_q, T0[:n_quad, :n_quad] @ qw_q))
        atm = (float(R_atm), s_bar, td0, tuv, r_hem0, t_hem)
        _RT_ATM_CACHE[atm_key] = atm

    R_atm, s_bar, td0, tuv, r_hem0, t_hem = atm
    R_toa = float(R_atm + (rho_s * td0 * tuv) / (1.0 - rho_s * s_bar))
    alb_dir = float(r_hem0 + (rho_s * td0 * t_hem) / (1.0 - rho_s * s_bar))
    return {"R_toa": R_toa, "albedo_dir": alb_dir, "s_bar": s_bar, "cos_Theta": cos_Th}


def solve_toa_albedo(tau_aer, omega_aer, betas_aer, wl_um, sza_deg=60.0, rho_s=0.02, f_ray_bot=0.30, n_quad=12):
    """Azimuthally-averaged (m=0) delta-M adding-doubling TOA directional-hemispheric albedo."""
    mu0 = float(np.cos(np.deg2rad(sza_deg)))
    tau_R = rayleigh_tau(wl_um)
    tau_Rt, tau_Rb = (1.0 - f_ray_bot) * tau_R, f_ray_bot * tau_R
    gx, gw = np.polynomial.legendre.leggauss(n_quad)
    mu_q, w_q = 0.5 * (gx + 1.0), 0.5 * gw
    mu_all = np.concatenate((mu_q, [mu0]))
    i0 = n_quad
    M = 2 * n_quad
    b_R = rayleigh_moments(M)
    tau_b = tau_aer + tau_Rb
    if tau_b > 0.0:
        om_b = (tau_aer * omega_aer + tau_Rb) / tau_b
        ba = np.zeros(M + 1)
        nb = min(len(betas_aer), M + 1)
        ba[:nb] = betas_aer[:nb]
        b_b = (tau_aer * omega_aer * ba + tau_Rb * b_R) / max(tau_aer * omega_aer + tau_Rb, 1e-15)
    else:
        om_b, b_b = 1.0, b_R.copy()
    f_dm = float(np.clip(b_b[M], 0.0, 0.99)) if len(b_b) > M else 0.0
    tau_bs = (1.0 - om_b * f_dm) * tau_b
    om_bs = ((1.0 - f_dm) * om_b) / max(1.0 - om_b * f_dm, 1e-15)
    b_bs = (b_b[:M] - f_dm) / max(1.0 - f_dm, 1e-15)
    b_bs[0] = 1.0
    b_Rs = b_R[:M]

    Rb, Tb = _doubling(tau_bs, om_bs, b_bs, 0, mu_all, w_q, n_quad)
    Rt, Tt = _doubling(tau_Rt, 1.0, b_Rs, 0, mu_all, w_q, n_quad)
    R0, T0 = _add_layers(Rt, Tt, tau_Rt, Rb, Tb, tau_bs, mu_all, w_q, n_quad)
    R0_bot, _ = _add_layers(Rb, Tb, tau_bs, Rt, Tt, tau_Rt, mu_all, w_q, n_quad)

    qw_q = 2.0 * mu_q * w_q
    s_bar = float(np.dot(qw_q, R0_bot[:n_quad, :n_quad] @ qw_q))
    tau_ts = tau_Rt + tau_bs
    td0 = float(np.exp(-tau_ts / mu0) + np.dot(qw_q, T0[:n_quad, i0]))
    r_hem0 = float(np.dot(qw_q, R0[:n_quad, i0]))
    t_hem = float(np.dot(qw_q, np.exp(-tau_ts / mu_q)) + np.dot(qw_q, T0[:n_quad, :n_quad] @ qw_q))
    if np.ndim(rho_s) == 0:
        return float(r_hem0 + (rho_s * td0 * t_hem) / (1.0 - rho_s * s_bar))
    return [float(r_hem0 + (r * td0 * t_hem) / (1.0 - r * s_bar)) for r in rho_s]


def phase_and_moments(r_c, r_o, w_n, wl_um, mc, ms=None, n_gl=120, n_mom=32):
    mu_gl, w_gl = np.polynomial.legendre.leggauss(n_gl)
    th_deg = np.rad2deg(np.arccos(np.clip(mu_gl, -1.0, 1.0)))
    opt = polydisperse_optics(r_c, r_o, w_n, wl_um, mc, ms, theta_deg=th_deg, trunc_deg=None)
    betas = legendre_moments(mu_gl, w_gl, opt["P_theta"], n_mom)
    ord_i = np.argsort(mu_gl)
    mu_s, P_s = mu_gl[ord_i], opt["P_theta"][ord_i]
    return opt, betas, (lambda c: float(np.interp(c, mu_s, P_s)))


def fernald_klett(tau_true, S_true, S_assumed, wl_um=0.532, z_bot=0.5, z_top=3.0, nz=250):
    z = np.linspace(z_bot, z_top, nz + 1)
    dz = z[1] - z[0]
    S_m = 8.0 * np.pi / 3.0
    alpha_m = (rayleigh_tau(wl_um) / 8.0) * np.exp(-z / 8.0)
    beta_m = alpha_m / S_m
    alpha_a = np.full_like(z, tau_true / (z_top - z_bot))
    beta_a = alpha_a / S_true
    alpha_tot = alpha_a + alpha_m
    tau_cum = np.zeros_like(z)
    int_bm = np.zeros_like(z)
    for i in range(nz - 1, -1, -1):
        tau_cum[i] = tau_cum[i + 1] + 0.5 * (alpha_tot[i] + alpha_tot[i + 1]) * dz
        int_bm[i] = int_bm[i + 1] + 0.5 * (beta_m[i] + beta_m[i + 1]) * dz
    beta_att = (beta_a + beta_m) * np.exp(-2.0 * tau_cum)
    Y = beta_att * np.exp(-2.0 * (S_assumed - S_m) * int_bm)
    int_Y = np.zeros_like(z)
    for i in range(nz - 1, -1, -1):
        int_Y[i] = int_Y[i + 1] + 0.5 * (Y[i] + Y[i + 1]) * dz
    U = 1.0 - 2.0 * S_assumed * int_Y
    if np.any(U <= 0.02):
        return {"tau_ret": np.nan, "rel_err_pct": np.nan, "diverged": True}
    tau_ret = float(np.trapezoid(S_assumed * np.maximum(Y / U - beta_m, 0.0), z))
    return {"tau_ret": tau_ret, "rel_err_pct": 100.0 * (tau_ret / tau_true - 1.0), "diverged": False}


# ==============================================================================
# SECTION 5: COMPLETE REPRODUCIBLE VERIFICATION SUITE
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 112)
    print("PC-009925 VERIFICATION SUITE (REVISED): SULFATE AGING OF ICELANDIC VOLCANIC DUST")
    print("=" * 112)

    # --------------------------------------------------------------------------
    # 1. MATHEMATICAL & PHYSICAL SELF-CONSISTENCY CHECKS
    # --------------------------------------------------------------------------
    print("\n[1] Mathematical & Physical Self-Consistency Checks (Mie, Lidar Convention, RT, Thermodynamics, Quadrature)")
    m1, m2 = 1.60 + 0.004j, 1.38 + 1e-6j
    max_eq = max(
        np.max(np.abs(np.array(mie_efficiencies_from_ab(y, *mie_ab_coated(0.6 * y, y, m1, m1))) -
                      np.array(mie_efficiencies_from_ab(y, *mie_ab_homog(y, m1)))))
        for y in [0.5, 20.0, 100.0, 200.0]
    )
    assert max_eq < 1e-13
    h120 = mie_efficiencies_from_ab(120.0, *mie_ab_homog(120.0, m1))
    c120 = mie_efficiencies_from_ab(180.0, *mie_ab_coated(120.0, 180.0, m1, 1.0 + 0j))
    sc = (120.0 / 180.0) ** 2
    vac_err = max(abs(c120[i] - sc * h120[i]) / (sc * h120[i]) for i in range(4))
    assert vac_err < 1e-12
    xr, yr = 1e-3, 1.5e-3
    fc = (xr / yr) ** 3
    e1, e2 = m1 ** 2, m2 ** 2
    al = ((e2 - 1) * (e1 + 2 * e2) + fc * (e1 - e2) * (1 + 2 * e2)) / ((e2 + 2) * (e1 + 2 * e2) + fc * (2 * e2 - 2) * (e1 - e2))
    _, Qsr, Qar, _, _ = mie_efficiencies_from_ab(yr, *mie_ab_coated(xr, yr, m1, m2))
    ray_err = max(abs(Qar - 4 * yr * al.imag) / (4 * yr * al.imag),
                  abs(Qsr - (8.0 / 3.0) * yr ** 4 * abs(al) ** 2) / ((8.0 / 3.0) * yr ** 4 * abs(al) ** 2))
    assert ray_err < 1e-5

    sd = build_size_distribution("SW-OPA", n_per_decade=64)
    r_c, w_n, mass_pg = sd["r_um"], sd["w_num"], sd["mass_pg"]
    # Lidar ratio convention verification: S = ext/back_sr == 4*pi / (SSA * P(180 deg))
    o532_chk = polydisperse_optics(r_c, r_c, w_n, 0.532, fresh_m(0.532, "mean"), theta_deg=np.array([180.0]))
    S_from_P180 = 4.0 * np.pi / (o532_chk["ssa"] * o532_chk["P_theta"][0])
    S_conv_err = abs(o532_chk["lidar_ratio"] - S_from_P180)
    assert S_conv_err < 1e-12

    gx, gw = np.polynomial.legendre.leggauss(12)
    mq, wq = 0.5 * (gx + 1.0), 0.5 * gw
    qwq = 2.0 * mq * wq
    R0, T0 = _doubling(1.0, 1.0, np.array([1.0, 0.5, 0.25]), 0, mq, wq, 12)
    rt_flux_err = float(np.max(np.abs(qwq @ R0 + np.exp(-1.0 / mq) + qwq @ T0 - 1.0)))
    assert rt_flux_err < 1e-6
    fk_ex = fernald_klett(0.50, 44.0, 44.0)
    fk_th = fernald_klett(0.001, 37.0, 44.0, wl_um=10.0)
    assert abs(fk_ex["rel_err_pct"]) < 1e-3 and abs(fk_th["rel_err_pct"] - 100 * (44.0 / 37.0 - 1.0)) < 0.05
    w_t7 = (0.10 * M_H2SO4) / (0.10 * M_H2SO4 + 0.90 * M_H2O)
    aw_t7 = float(np.exp(-_AW_298(w_t7)))
    assert abs(aw_t7 - np.exp(-0.4931)) < 5e-4
    print(f"  PASS: m1=m2 err={max_eq:.1e}, vac-shell(y=180) err={vac_err:.1e}, Rayleigh err={ray_err:.1e}, "
          f"S532 identity err={S_conv_err:.1e}, RT flux err={rt_flux_err:.1e}, FK err={fk_ex['rel_err_pct']:+.4f}%, "
          f"Zeleznik aw(x1=0.10)={aw_t7:.4f} (ref 0.6107)")

    # Quadrature convergence check (npd=64 vs npd=128) on bulk optics & widened n_inv at 550 nm
    sd128 = build_size_distribution("SW-OPA", n_per_decade=128)
    mc550 = fresh_m(0.550, "mean")
    fr128 = polydisperse_optics(sd128["r_um"], sd128["r_um"], sd128["w_num"], 0.550, mc550)
    for lbl_q, fs_q in [("II-c (5%, 80% RH)", 0.05), ("III-b (20%, 80% RH)", 0.20)]:
        gq = compute_coated_radii(sd128["r_um"], sd128["w_num"], fs_q, 0.80, 273.15)
        msq = gq["m_shell"](0.550)
        csq = polydisperse_optics(sd128["r_um"], gq["r_out"], sd128["w_num"], 0.550, mc550, msq, theta_deg=AERONET_ANGLES)
        mmgq = emt_mg(mc550, msq, gq["f_shell"])
        invq = invert_m_wide(gq["r_out"], sd128["w_num"], 0.550, csq, mmgq)
        print(f"  Quadrature npd=128 {lbl_q:19s}: E_ext={csq['ext']/fr128['ext']:.3f}, E_abs={csq['abs']/fr128['abs']:.3f}, "
              f"SSA={csq['ssa']:.4f}, g={csq['g']:.4f}, n_inv={invq['n_inv']:.2f} (PF={invq['pf_inv_pct']:.1f}%)")
        if fs_q == 0.05:
            assert 1.68 <= invq["n_inv"] <= 1.73
        else:
            assert 1.93 <= invq["n_inv"] <= 2.00

    # --------------------------------------------------------------------------
    # 2. BALDO ET AL. (2023) FRESH ICELANDIC DUST BENCHMARK (npd=64)
    # --------------------------------------------------------------------------
    print("\n[2] Baldo et al. (2023) Fresh Icelandic Dust Benchmark (SW-OPA, dlog10 D = 1/64)")
    print(f"  SW-OPA: Deff_fine={sd['Deff_fine']:.3f} um (Baldo 0.5-0.7), Deff_coarse={sd['Deff_coarse']:.3f} um (Baldo 2.5-3.5), "
          f"Deff_tot={sd['Deff_tot']:.3f} um, SSA_geom={sd['SSA_geom']:.3f} m^2/g")
    ref_base_rmse = {"D3": 0.06, "H55": 0.07, "Land1": 0.06, "Maeli2": 0.04, "MIR45": 0.04}
    ref_t1_rmse = {"D3": 0.01, "H55": 0.03, "Land1": 0.02, "Maeli2": 0.01, "MIR45": 0.01}
    for h in HOTSPOTS:
        obs = BALDO_SSA[h]
        mod_b = np.array([polydisperse_optics(r_c, r_c, w_n, wl, complex(BALDO_N[h][j], BALDO_K_BASE[h][j]))["ssa"]
                          for j, wl in enumerate(BALDO_WL_UM)])
        mod_t1 = np.array([polydisperse_optics(r_c, r_c, w_n, wl, complex(BALDO_N[h][j], BALDO_K_T1[h][j]))["ssa"]
                           for j, wl in enumerate(BALDO_WL_UM)])
        rb = float(np.sqrt(np.mean((mod_b - obs) ** 2)))
        rt1 = float(np.sqrt(np.mean((mod_t1 - obs) ** 2)))
        assert abs(rb - ref_base_rmse[h]) < 0.015 and abs(rt1 - ref_t1_rmse[h]) < 0.012
        print(f"  {h:6s}: Base SSA RMSE={rb:.4f} (Table S5: {ref_base_rmse[h]:.2f}) | Test 1 RMSE={rt1:.4f} (Table S5: {ref_t1_rmse[h]:.2f})")
    c_trunc = [polydisperse_optics(r_c, r_c, w_n, wl, fresh_m(wl, "mean"), trunc_deg=(7.0, 170.0))["C_trunc"]
               for wl in [0.450, 0.550, 0.700]]
    assert 1.3 <= c_trunc[2] < c_trunc[1] < c_trunc[0] <= 1.9
    print(f"  Nephelometer C_trunc (450, 550, 700 nm): {[round(float(x), 3) for x in c_trunc]} (Baldo Sec. 2.2.2: 1.3-1.9)")

    # --------------------------------------------------------------------------
    # 3. THERMODYNAMICS, KINETICS & MONOLAYER MASS FRACTIONS
    # --------------------------------------------------------------------------
    print("\n[3] Zeleznik (1991) H2SO4-H2O Thermodynamics & Urupina/Lasne Kinetic Scaling (T=273.15 K)")
    for rh in [0.30, 0.50, 0.70, 0.80, 0.90, 0.95]:
        w273 = h2so4_wt_from_rh(rh, 273.15)
        w298 = h2so4_wt_from_rh(rh, 298.15)
        n273 = h2so4_m(0.550, w273, 273.15).real
        v_fac = RHO_DUST / (w273 * h2so4_density(w273, 273.15))
        print(f"  RH={int(rh*100):2d}%: w(273K)={w273*100:5.2f}% (298K: {w298*100:5.2f}%) | n550(273K)={n273:.4f} | V_sh/V_dust per fs={v_fac:5.2f}")

    v_bar = np.sqrt(8.0 * 8.314462618 * 273.15 / (np.pi * 0.064066)) * 100.0
    n_air = (101325.0 / (1.380649e-23 * 273.15)) * 1e-6
    N_half = 0.5 * N_MONOLAYER_H2SO4
    for lbl, ppb in [("Arctic background (0.5 ppb)", 0.5), ("Arctic haze (5 ppb)", 5.0),
                     ("Volcanic fringe (50 ppb)", 50.0), ("Volcanic plume (500 ppb)", 500.0)]:
        n_s = ppb * 1e-9 * n_air
        tf = N_half / (0.25 * 7.3e-8 * v_bar * n_s) / 3600.0
        ts = N_half / (0.25 * 2.6e-8 * v_bar * n_s) / 3600.0
        print(f"  {lbl:28s}: t(0.5 ML, UV) = {tf:7.1f} - {ts:7.1f} h ({tf/24:5.2f} - {ts/24:6.2f} d)")
    for h, bet in URUPINA_BET.items():
        print(f"  {h:6s} (BET={bet:3.1f} m^2/g, R={bet/sd['SSA_geom']:4.1f}): 0.5 ML -> {surface_coverage_to_fs(0.5, bet)*100:.3f} wt%, "
              f"1.0 ML -> {surface_coverage_to_fs(1.0, bet)*100:.3f} wt%")

    # --------------------------------------------------------------------------
    # 4. CORE-SHELL vs EMT vs WIDENED & AERONET-BOUNDED INVERSION AT 550 nm
    # --------------------------------------------------------------------------
    print("\n[4] Core-Shell vs MG Mixing Rule vs Widened [1.32,2.40] & AERONET [1.33,1.60] Inversion at 550 nm (SW-OPA, 273.15 K)")
    wl550 = 0.550
    fr550 = polydisperse_optics(r_c, r_c, w_n, wl550, mc550, theta_deg=AERONET_ANGLES)
    print(f"  FRESH 550 nm: m={mc550.real:.4f}-{mc550.imag:.4f}i | SSA={fr550['ssa']:.4f}, g={fr550['g']:.4f}, "
          f"MEC={fr550['ext']/mass_pg:.3f} m^2/g, MAC={fr550['abs']/mass_pg:.4f} m^2/g, S550_sphere={fr550['lidar_ratio']:.2f} sr")

    scenarios = [
        ("I-a: Urupina 0.5 ML, 30% RH (Maeli2)", surface_coverage_to_fs(0.5, 8.2), 0.30, "H2SO4", "surface_proportional", True),
        ("I-b: Urupina 1.0 ML, 50% RH (Maeli2)", surface_coverage_to_fs(1.0, 8.2), 0.50, "H2SO4", "surface_proportional", True),
        ("I-c: Urupina 1.0 ML, 90% RH (Maeli2)", surface_coverage_to_fs(1.0, 8.2), 0.90, "H2SO4", "surface_proportional", True),
        ("I-d: Urupina 1.0 ML, 95% RH (Maeli2)", surface_coverage_to_fs(1.0, 8.2), 0.95, "H2SO4", "surface_proportional", True),
        ("II-a: Mod. fs=5% H2SO4, 30% RH (u)",   0.05, 0.30, "H2SO4", "uniform_mass", True),
        ("II-b: Mod. fs=5% H2SO4, 70% RH (u)",   0.05, 0.70, "H2SO4", "uniform_mass", True),
        ("II-c: Mod. fs=5% H2SO4, 80% RH (u)",   0.05, 0.80, "H2SO4", "uniform_mass", True),
        ("II-d: Mod. fs=5% H2SO4, 90% RH (u)",   0.05, 0.90, "H2SO4", "uniform_mass", True),
        ("II-e: Mod. fs=5% H2SO4, 80% RH (c)",   0.05, 0.80, "H2SO4", "condensation", True),
        ("II-f: Mod. fs=10% H2SO4, 80% RH (u)",  0.10, 0.80, "H2SO4", "uniform_mass", True),
        ("III-a: Plume fs=20% H2SO4, 50% RH (u)",0.20, 0.50, "H2SO4", "uniform_mass", True),
        ("III-b: Plume fs=20% H2SO4, 80% RH (u)",0.20, 0.80, "H2SO4", "uniform_mass", True),
        ("III-c: Plume fs=20% H2SO4, 90% RH (u)",0.20, 0.90, "H2SO4", "uniform_mass", True),
        ("III-d: Plume fs=20% H2SO4, 80% RH (c)",0.20, 0.80, "H2SO4", "condensation", True),
        ("IV-a: (NH4)2SO4 fs=10%, 50% RH (dry)", 0.10, 0.50, "AS",    "uniform_mass", False),
        ("IV-b: (NH4)2SO4 fs=10%, 85% RH (aq)",  0.10, 0.85, "AS",    "uniform_mass", True),
        ("IV-c: NH4HSO4 fs=10%, 80% RH (aq)",    0.10, 0.80, "ABS",   "uniform_mass", True),
        ("IV-d: CaSO4 fs=10%, 85% RH (control)", 0.10, 0.85, "CaSO4", "uniform_mass", True),
    ]
    print(f"  {'Scenario':38s} | {'f_sh':5s} | {'n_MG':6s} {'n_inv':5s} {'n_aer':5s} | "
          f"{'k_MG':6s} {'k_abs':6s} {'k_inv':6s} | {'SSAcs':6s} {'SSAMG':6s} | "
          f"{'g_cs':6s} {'g_MG':6s} | {'E_ext':5s} {'E_abs':5s} | {'PF_MG':5s} {'PF_in':5s} {'PF_ae':5s}")
    iii_b_pf = None
    sec4_inv_cache = {}
    for lbl, fs, rh, sp, part, meta in scenarios:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part, meta)
        ms = g["m_shell"](wl550)
        cs = polydisperse_optics(r_c, g["r_out"], w_n, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
        mmg = emt_mg(mc550, ms, g["f_shell"])
        omg = polydisperse_optics(g["r_out"], g["r_out"], w_n, wl550, mmg)
        inv = invert_m_wide(g["r_out"], w_n, wl550, cs, mmg)
        sec4_inv_cache[lbl.split(":")[0]] = inv
        E_ext, E_abs = cs["ext"] / fr550["ext"], cs["abs"] / fr550["abs"]
        print(f"  {lbl:38s} | {g['f_shell']:5.3f} | {mmg.real:6.4f} {inv['n_inv']:5.2f} {inv['n_aero']:5.3f} | "
              f"{mmg.imag:6.4f} {inv['k_abs']:6.4f} {inv['k_inv']:6.4f} | {cs['ssa']:6.4f} {omg['ssa']:6.4f} | "
              f"{cs['g']:6.4f} {inv['g_mg']:6.4f} | {E_ext:5.2f} {E_abs:5.2f} | "
              f"{inv['pf_mg_pct']:4.1f}% {inv['pf_inv_pct']:4.1f}% {inv['pf_aero_pct']:4.1f}%")
        if lbl.startswith("II-c"):
            assert mmg.real < 1.54 and 1.68 <= inv["n_inv"] <= 1.75 and inv["n_aero"] >= 1.595
        if lbl.startswith("III-b"):
            iii_b_pf = (cs["P_theta"], inv["P_mg"], inv["P_inv"], inv["P_aero"])
            assert E_abs > 1.30 and inv["k_abs"] > 1.35 * mmg.imag and omg["ssa"] - cs["ssa"] > 0.012
            assert inv["g_mg"] - cs["g"] > 0.06 and inv["pf_mg_pct"] > 25.0
            assert mmg.real < 1.46 and 1.92 <= inv["n_inv"] <= 2.05 and inv["n_aero"] >= 1.595
            assert inv["pf_inv_pct"] > 10.0 and inv["pf_aero_pct"] > 20.0

    # Angular phase-function mechanism diagnostic for III-b at 550 nm
    P_cs, P_mg, P_inv, P_aer = iii_b_pf
    side_mask = (AERONET_ANGLES >= 105.0) & (AERONET_ANGLES <= 135.0)
    side_ratio_min = float(np.min(P_cs[side_mask] / P_mg[side_mask]))
    side_ratio_max = float(np.max(P_cs[side_mask] / P_mg[side_mask]))
    assert side_ratio_min > 2.5
    print(f"  Phase-function side-scattering diagnostic (III-b, 550 nm, Theta=105-135 deg): "
          f"P_cs/P_MG = {side_ratio_min:.2f}x - {side_ratio_max:.2f}x "
          f"(P_aer/P_cs = {float(np.min(P_aer[side_mask]/P_cs[side_mask])):.2f} - {float(np.max(P_aer[side_mask]/P_cs[side_mask])):.2f})")

    # --------------------------------------------------------------------------
    # 5. SPECTRAL EVOLUTION (370-950 nm) & Fe-DISSOLUTION BOUNDS
    # --------------------------------------------------------------------------
    print("\n[5] Spectral Evolution (370-950 nm) & Acid Fe-Dissolution Bounds (Baldo 2020)")
    for tag, fs, rh, part in [("FRESH", 0.0, 0.0, "uniform_mass"),
                              ("MOD-UNIF (5%, 80%)", 0.05, 0.80, "uniform_mass"),
                              ("PLUME-80 (20%, 80%)", 0.20, 0.80, "uniform_mass"),
                              ("PLUME-90 (20%, 90%)", 0.20, 0.90, "uniform_mass")]:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, "H2SO4", part)
        exts, abss = [], []
        print(f"  --- {tag} (f_sh={g['f_shell']:.3f}) ---")
        for wl in BALDO_WL_UM:
            mc = fresh_m(wl, "mean")
            fr = polydisperse_optics(r_c, r_c, w_n, wl, mc)
            if fs == 0.0:
                cs = fr; ni, na, ki, kinv, nm, km, smg, pfi = mc.real, mc.real, mc.imag, mc.imag, mc.real, mc.imag, fr["ssa"], 0.0
            else:
                ms = g["m_shell"](wl)
                cs = polydisperse_optics(r_c, g["r_out"], w_n, wl, mc, ms, theta_deg=AERONET_ANGLES)
                mmg = emt_mg(mc, ms, g["f_shell"])
                smg = polydisperse_optics(g["r_out"], g["r_out"], w_n, wl, mmg)["ssa"]
                inv = invert_m_wide(g["r_out"], w_n, wl, cs, mmg)
                ni, na, ki, kinv, nm, km, pfi = inv["n_inv"], inv["n_aero"], inv["k_abs"], inv["k_inv"], mmg.real, mmg.imag, inv["pf_inv_pct"]
            exts.append(cs["ext"]); abss.append(cs["abs"])
            print(f"    {int(round(wl*1000)):3d} nm: n_MG={nm:.4f} | n_inv={ni:.2f} (PF {pfi:4.1f}%) n_aer={na:.3f} | "
                  f"k_abs={ki:.5f} k_inv={kinv:.5f} (MG {km:.5f}, k_abs +{100*(ki/km-1):4.1f}%) | "
                  f"SSA={cs['ssa']:.4f} (MG {smg:.4f}) | g={cs['g']:.4f} | E_ext={cs['ext']/fr['ext']:.2f} E_abs={cs['abs']/fr['abs']:.2f}")
        eae = -np.log(exts[1] / exts[5]) / np.log(BALDO_WL_UM[1] / BALDO_WL_UM[5])
        aae = -np.log(abss[0] / abss[6]) / np.log(BALDO_WL_UM[0] / BALDO_WL_UM[6])
        print(f"    => EAE(470/880)={eae:+.3f}, AAE(370/950)={aae:+.3f}")

    print("  Acid Fe-dissolution sensitivity (550 nm, RH=80%):")
    for fs in [0.10, 0.20]:
        g = compute_coated_radii(r_c, w_n, fs, 0.80, 273.15)
        ms = g["m_shell"](wl550)
        for lf, dsc in [(0.0, "0% leached (conserved core)"), (0.15, "15% leached (MIR45/H55)"), (0.30, "30% leached (D3/Maeli2)")]:
            mcl = complex(mc550.real, mc550.imag * (1.0 - lf))
            cs = polydisperse_optics(r_c, g["r_out"], w_n, wl550, mcl, ms, theta_deg=AERONET_ANGLES)
            mmg = emt_mg(mcl, ms, g["f_shell"])
            inv = invert_m_wide(g["r_out"], w_n, wl550, cs, mmg)
            print(f"    fs={int(fs*100):2d}% | {dsc:28s}: k_abs={inv['k_abs']:.5f}, k_inv={inv['k_inv']:.5f}, "
                  f"SSA={cs['ssa']:.4f}, E_abs={cs['abs']/fr550['abs']:.3f}, MAC={cs['abs']/mass_pg:.4f} m^2/g")

    # --------------------------------------------------------------------------
    # 6. AGED VS FRESH ABSOLUTE VARIABILITY ACROSS EXPLICIT (f_s, RH) GRIDS
    # --------------------------------------------------------------------------
    print("\n[6] Aged vs Fresh Absolute Variability Across Explicit (f_s, RH) Grids (vs Baldo 2023 Uncertainties)")
    print("  Baldo et al. (2023) fresh-dust baseline uncertainties: n_avg rounded to 1.60/1.61 (per-sample +/-0.01 to +/-0.02,")
    print("  stated overall <2% ~ +/-0.032; Table S4 sensitivity envelope 1.57-1.63 width 0.06); k_avg up to 99%; SSA +/-0.01-0.08.")
    grids = [
        ("Moderate grid (fs=0.5-5%, RH=30-90%, 5x15)",    [0.005, 0.02, 0.05],             [0.30, 0.50, 0.70, 0.80, 0.90]),
        ("Full grid (fs=0.5-20%, RH=30-90%, 5x25)",       [0.005, 0.02, 0.05, 0.10, 0.20], [0.30, 0.50, 0.70, 0.80, 0.90]),
        ("Humid sub-Arctic (fs=0.5-20%, RH=50-90%, 5x20)",[0.005, 0.02, 0.05, 0.10, 0.20], [0.50, 0.70, 0.80, 0.90]),
    ]
    for wlv in [0.550, 0.880]:
        fr_n, fr_k, fr_ssa, fr_g = [], [], [], []
        for h in HOTSPOTS:
            mh = fresh_m(wlv, h)
            o = polydisperse_optics(r_c, r_c, w_n, wlv, mh)
            fr_n.append(mh.real); fr_k.append(mh.imag); fr_ssa.append(o["ssa"]); fr_g.append(o["g"])
        fr_n, fr_k, fr_ssa, fr_g = map(np.array, (fr_n, fr_k, fr_ssa, fr_g))
        print(f"\n  wl={int(round(wlv*1000))} nm | Fresh (5 hotspots, rounded Table 3): "
              f"n=[{fr_n.min():.4f},{fr_n.max():.4f}] (span {fr_n.max()-fr_n.min():.4f}), "
              f"k=[{fr_k.min():.4f},{fr_k.max():.4f}] (span {fr_k.max()-fr_k.min():.4f}), "
              f"SSA=[{fr_ssa.min():.4f},{fr_ssa.max():.4f}] (span {fr_ssa.max()-fr_ssa.min():.4f}), "
              f"g=[{fr_g.min():.4f},{fr_g.max():.4f}] (span {fr_g.max()-fr_g.min():.4f})")
        # Monolayer-only regime on high-BET Maeli2 (0.5-1.0 ML, RH=30-95%)
        ml_n = []
        mh_m = fresh_m(wlv, "Maeli2")
        for theta_ml, rh_ml in [(0.5, 0.30), (1.0, 0.50), (1.0, 0.90), (1.0, 0.95)]:
            gm = compute_coated_radii(r_c, w_n, surface_coverage_to_fs(theta_ml, 8.2), rh_ml, 273.15, "H2SO4", "surface_proportional")
            ml_n.append(emt_mg(mh_m, gm["m_shell"](wlv), gm["f_shell"]).real)
        ml_span = max(ml_n) - min(ml_n)
        assert ml_span < 0.035
        print(f"    Monolayer-only (0.5-1.0 ML Maeli2, RH=30-95%): n_MG=[{min(ml_n):.4f},{max(ml_n):.4f}] (span={ml_span:.4f}, within <2% fresh unc.)")

        # Cache hotspot x (fs, RH) states (deduplicating identical (m_core, fs, RH) across hotspots)
        state_cache = {}
        opt_dedup = {}
        for h in HOTSPOTS:
            mh = fresh_m(wlv, h)
            m_key = (round(mh.real, 8), round(mh.imag, 8))
            for fs in [0.005, 0.02, 0.05, 0.10, 0.20]:
                for rh in [0.30, 0.50, 0.70, 0.80, 0.90]:
                    dkey = (m_key, fs, rh)
                    if dkey not in opt_dedup:
                        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15)
                        ms = g["m_shell"](wlv)
                        oa = polydisperse_optics(r_c, g["r_out"], w_n, wlv, mh, ms)
                        mmg = emt_mg(mh, ms, g["f_shell"])
                        opt_dedup[dkey] = (mmg.real, mmg.imag, oa["ssa"], oa["g"])
                    state_cache[(h, fs, rh)] = opt_dedup[dkey]

        for glbl, fs_list, rh_list in grids:
            vals = [state_cache[(h, fs, rh)] for h in HOTSPOTS for fs in fs_list for rh in rh_list]
            arr = np.array(vals)
            print(f"    {glbl}:")
            for idx, nm in enumerate(["n_MG", "k_MG", "SSA_cs", "g_cs"]):
                aa = arr[:, idx]
                span, sd_v = float(aa.max() - aa.min()), float(np.std(aa))
                print(f"      {nm:6s}: [{aa.min():.4f}, {aa.max():.4f}] | abs span={span:.4f}, SD={sd_v:.4f}")
                if nm == "n_MG" and glbl.startswith("Moderate"):
                    assert span > 0.10  # exceeds Baldo Table S4 0.06 envelope & <2% (~0.032) unc.
                if nm == "n_MG" and glbl.startswith("Full"):
                    assert span > 0.18
                if nm == "SSA_cs" and wlv == 0.550 and glbl.startswith("Full"):
                    assert span < 0.07

    # --------------------------------------------------------------------------
    # 7. MULTI-SENSOR REMOTE-SENSING ANALYSIS
    # --------------------------------------------------------------------------
    rs_cases = [
        ("Fresh baseline",                0.00, 0.00, "H2SO4", "uniform_mass"),
        ("I-d: Urupina 1 ML, 95% RH",     surface_coverage_to_fs(1.0, 8.2), 0.95, "H2SO4", "surface_proportional"),
        ("II-c: Mod. fs=5%, 80% RH (u)",  0.05, 0.80, "H2SO4", "uniform_mass"),
        ("II-e: Mod. fs=5%, 80% RH (c)",  0.05, 0.80, "H2SO4", "condensation"),
        ("III-b: Plume fs=20%, 80% RH",   0.20, 0.80, "H2SO4", "uniform_mass"),
        ("III-c: Plume fs=20%, 90% RH",   0.20, 0.90, "H2SO4", "uniform_mass"),
        ("IV-b: (NH4)2SO4 fs=10%, 85%RH", 0.10, 0.85, "AS",    "uniform_mass"),
        ("IV-d: CaSO4 fs=10%, 85% RH",    0.10, 0.85, "CaSO4", "uniform_mass"),
    ]

    print("\n[7A] AERONET Sun-Sky Retrieval Analysis (440/675/870/1020 nm, npd=64, 273.15 K)")
    fr440 = polydisperse_optics(r_c, r_c, w_n, 0.440, fresh_m(0.440, "mean"), theta_deg=AERONET_ANGLES)
    fr870 = polydisperse_optics(r_c, r_c, w_n, 0.870, fresh_m(0.870, "mean"))
    print(f"  {'Case':30s} | {'f_sh':5s} | {'n440_MG':7s} {'n440_in':7s} {'n440_ae':7s} | "
          f"{'k440_ab':7s} {'k440_in':7s} {'SSA440':6s} | {'EAE':6s} {'AAE':6s} | {'M_vol%':7s} {'M_ext%':7s} | "
          f"{'PF_MG':5s} {'PF_in':5s} {'PF_ae':5s}")
    for lbl, fs, rh, sp, part in rs_cases:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
        if fs == 0.0:
            c440, c870 = fr440, fr870
            nmg = n440 = nae = fresh_m(0.440, "mean").real
            k440 = k440_i = fresh_m(0.440, "mean").imag
            pf_mg = pf_in = pf_ae = 0.0
        else:
            c440 = polydisperse_optics(r_c, g["r_out"], w_n, 0.440, fresh_m(0.440, "mean"), g["m_shell"](0.440), theta_deg=AERONET_ANGLES)
            c870 = polydisperse_optics(r_c, g["r_out"], w_n, 0.870, fresh_m(0.870, "mean"), g["m_shell"](0.870))
            mmg = emt_mg(fresh_m(0.440, "mean"), g["m_shell"](0.440), g["f_shell"])
            inv = invert_m_wide(g["r_out"], w_n, 0.440, c440, mmg)
            nmg, n440, nae = mmg.real, inv["n_inv"], inv["n_aero"]
            k440, k440_i = inv["k_abs"], inv["k_inv"]
            pf_mg, pf_in, pf_ae = inv["pf_mg_pct"], inv["pf_inv_pct"], inv["pf_aero_pct"]
        eae = -np.log(c440["ext"] / c870["ext"]) / np.log(0.440 / 0.870)
        aae = -np.log(c440["abs"] / c870["abs"]) / np.log(0.440 / 0.870)
        mv = 100.0 * g["f_shell"] / max(1.0 - g["f_shell"], 1e-9)
        me = 100.0 * (c440["ext"] / fr440["ext"] - 1.0)
        print(f"  {lbl:30s} | {g['f_shell']:5.3f} | {nmg:7.4f} {n440:7.2f} {nae:7.3f} | "
              f"{k440:7.5f} {k440_i:7.5f} {c440['ssa']:6.4f} | {eae:+6.3f} {aae:+6.3f} | "
              f"{mv:+6.1f}% {me:+6.1f}% | {pf_mg:4.1f}% {pf_in:4.1f}% {pf_ae:4.1f}%")

    # Multi-band AERONET (675, 870, 1020 nm) check for II-c, III-b, III-c
    print("  AERONET longer-band inversions (675 / 870 / 1020 nm):")
    for lbl, fs, rh in [("II-c (5%, 80% RH)", 0.05, 0.80), ("III-b (20%, 80% RH)", 0.20, 0.80), ("III-c (20%, 90% RH)", 0.20, 0.90)]:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15)
        parts = []
        for wl in [0.675, 0.870, 1.020]:
            mc = fresh_m(wl, "mean")
            cs = polydisperse_optics(r_c, g["r_out"], w_n, wl, mc, g["m_shell"](wl), theta_deg=AERONET_ANGLES)
            mmg = emt_mg(mc, g["m_shell"](wl), g["f_shell"])
            inv = invert_m_wide(g["r_out"], w_n, wl, cs, mmg)
            parts.append(f"{int(wl*1000)}nm: n_MG={mmg.real:.3f}/n_inv={inv['n_inv']:.2f}(PF {inv['pf_inv_pct']:.1f}%)/n_aer={inv['n_aero']:.3f}(PF {inv['pf_aero_pct']:.1f}%)")
        print(f"    {lbl:20s} | " + " | ".join(parts))

    print("\n[7B] Passive Satellite SW Retrieval Biases (MODIS 550 nm, SZA=60, VZA=20, dphi=120 deg, npd=64)")
    ofr, bfr, pfr = phase_and_moments(r_c, r_c, w_n, wl550, mc550, None)
    tau_grid = np.concatenate(([0.0], np.geomspace(0.01, 2.5, 28)))
    case_optics = {}
    for lbl, fs, rh, sp, part in rs_cases:
        if fs == 0.0:
            case_optics[lbl] = (ofr, bfr, pfr)
        else:
            g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
            case_optics[lbl] = phase_and_moments(r_c, g["r_out"], w_n, wl550, mc550, g["m_shell"](wl550))

    for s_lbl, rho_s in [("North Atlantic Ocean (rho_s=0.02)", 0.02),
                         ("Sub-Arctic Land (rho_s=0.12)",      0.12),
                         ("Arctic Snow/Sea-Ice (rho_s=0.80)",  0.80)]:
        R_lut = np.array([solve_toa_rt(tg, ofr["ssa"], bfr, pfr, wl550, rho_s=rho_s)["R_toa"] for tg in tau_grid])
        alb_fr = solve_toa_rt(0.30, ofr["ssa"], bfr, pfr, wl550, rho_s=rho_s)["albedo_dir"]
        sgn = np.sign(R_lut[10] - R_lut[0])
        print(f"\n  Surface: {s_lbl} (clear R={R_lut[0]:.4f}, fresh_0.30 alb={alb_fr:.4f})")
        print(f"    {'Case':30s} | {'E_ext':5s} {'E_abs':5s} {'P(128)':6s} | {'tau_ret':7s} {'dTau%':8s} | {'dM_tot%':8s} | {'dAlb(M)':8s}")
        for lbl, fs, rh, sp, part in rs_cases:
            oag, bag, pag = case_optics[lbl]
            E_ext = oag["ext"] / ofr["ext"]
            E_abs = oag["abs"] / ofr["abs"]
            rt1 = solve_toa_rt(0.30, oag["ssa"], bag, pag, wl550, rho_s=rho_s)
            rtM = solve_toa_rt(0.30 * E_ext, oag["ssa"], bag, pag, wl550, rho_s=rho_s)
            if sgn > 0:
                tr = float(np.interp(rt1["R_toa"], R_lut, tau_grid))
                trM = float(np.interp(rtM["R_toa"], R_lut, tau_grid))
            else:
                tr = 0.0 if rt1["R_toa"] >= R_lut[0] else float(np.interp(rt1["R_toa"], R_lut[::-1], tau_grid[::-1]))
                trM = 0.0 if rtM["R_toa"] >= R_lut[0] else float(np.interp(rtM["R_toa"], R_lut[::-1], tau_grid[::-1]))
            dalb = rtM["albedo_dir"] - alb_fr
            print(f"    {lbl:30s} | {E_ext:5.2f} {E_abs:5.2f} {pag(rt1['cos_Theta']):6.3f} | "
                  f"{tr:7.3f} {100*(tr/0.3-1):+7.1f}% | {100*(trM/0.3-1):+7.1f}% | {dalb:+8.5f}")
            if rho_s == 0.80 and lbl.startswith("III-b"):
                g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
                mmg = emt_mg(mc550, g["m_shell"](wl550), g["f_shell"])
                omg, bmg, pmg = phase_and_moments(g["r_out"], g["r_out"], w_n, wl550, mmg, None)
                alb_mg = solve_toa_rt(0.30 * (omg["ext"] / ofr["ext"]), omg["ssa"], bmg, pmg, wl550, rho_s=0.80)["albedo_dir"]
                dalb_mg = alb_mg - alb_fr
                print(f"    >>> ARCTIC SNOW EMT SIGN-FLIP CHECK (III-b): Core-Shell dAlb={dalb:+.5f} (WARMING) vs Maxwell-Garnett dAlb={dalb_mg:+.5f} (COOLING!)")
                assert dalb < -0.010 and dalb_mg > +0.005

    print("\n[7C] Spherical Core-Shell Mie Lidar Ratios (355/532/1064 nm) & Parametric CALIOP V4 Fernald-Klett Sensitivity")
    print("  [7C-1] Spherical Core-Shell vs MG Mie Lidar Ratios S = 4*pi / (SSA * P(180)) (caveat: 180-deg sphere glory!):")
    e_ext_532 = {}
    for wl in [0.355, 0.532, 1.064]:
        mc_l = fresh_m(wl, "mean")
        fr_l = polydisperse_optics(r_c, r_c, w_n, wl, mc_l)
        print(f"  wl={int(round(wl*1000)):4d} nm | Fresh spherical S = {fr_l['lidar_ratio']:.2f} sr:")
        for lbl, fs, rh, sp, part, meta in scenarios:
            if not any(lbl.startswith(p) for p in ["I-c", "I-d", "II-a", "II-c", "II-d", "II-e", "II-f", "III-a", "III-b", "III-c", "III-d", "IV-b", "IV-d"]):
                continue
            g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part, meta)
            ms = g["m_shell"](wl)
            cs = polydisperse_optics(r_c, g["r_out"], w_n, wl, mc_l, ms)
            mmg = emt_mg(mc_l, ms, g["f_shell"])
            omg = polydisperse_optics(g["r_out"], g["r_out"], w_n, wl, mmg)
            e_ex = cs["ext"] / fr_l["ext"]
            e_bk = cs["back_sr"] / fr_l["back_sr"]
            if abs(wl - 0.532) < 1e-6:
                e_ext_532[lbl.split(":")[0]] = e_ex
            print(f"    {lbl:38s} | f_sh={g['f_shell']:.3f} | S_cs={cs['lidar_ratio']:6.2f} sr ({cs['lidar_ratio']/fr_l['lidar_ratio']:4.2f}x) | "
                  f"S_MG={omg['lidar_ratio']:6.2f} sr | E_ext={e_ex:5.3f} | E_back={e_bk:5.2f}")
    assert e_ext_532["II-c"] > 1.25 and e_ext_532["II-f"] > 1.50 and e_ext_532["III-b"] > 1.90 and e_ext_532["III-c"] > 2.35

    print("\n  [7C-2] Parametric CALIOP V4 Fernald-Klett Sensitivity at 532 nm (assumed S_a = 44 sr, Kim et al. 2018)")
    print("         (Sensitivity to assumed S_true, NOT a prediction of aged-dust S; mass columns use model-computed E_ext_532):")
    print(f"         Model-computed E_ext_532: II-c={e_ext_532['II-c']:.3f}, II-f={e_ext_532['II-f']:.3f}, III-b={e_ext_532['III-b']:.3f}, III-c={e_ext_532['III-c']:.3f}")
    caliop_bench = [
        (30.0, "Assumed low-S benchmark (30 sr)"),
        (35.0, "CALIOP V4 dust lower 1-sigma (44-9=35 sr)"),
        (37.0, "Ref: CALIOP dust-marine mix (37 sr, Kim 2018)"),
        (44.0, "CALIOP V4 dust nominal (44 sr, zero S bias)"),
        (50.0, "Ref: CALIOP strat. sulfate/other (50 sr)"),
        (53.0, "CALIOP V4 dust upper 1-sigma (44+9=53 sr)"),
        (55.0, "Ref: CALIOP polluted-dust mix (55 sr)"),
    ]
    for S_tr, desc in caliop_bench:
        res_t = [fernald_klett(t, S_tr, 44.0, 0.532) for t in [0.10, 0.30, 0.60, 1.00]]
        strs = ["DIVERGED" if r["diverged"] else f"{r['rel_err_pct']:+7.1f}%" for r in res_t]
        dms = []
        for code in ["II-c", "II-f", "III-b", "III-c"]:
            if res_t[1]["diverged"]:
                dms.append("DIV")
            else:
                dms.append(f"{100*((res_t[1]['tau_ret']/0.30)*e_ext_532[code] - 1.0):+6.1f}%")
        print(f"    {desc:46s} | 0.10:{strs[0]} | 0.30:{strs[1]} | 0.60:{strs[2]} | 1.00:{strs[3]} | "
              f"dM@0.30 (IIc/IIf/IIIb/IIIc): {' / '.join(dms)}")

    print("\n[7D] Size-Regime Sensitivity (550 nm, fs=20% H2SO4 at RH=80%, npd=64)")
    for reg in ["Arctic", "SW-OPA", "CESAM"]:
        sdr = build_size_distribution(reg, n_per_decade=64)
        rc, wn = sdr["r_um"], sdr["w_num"]
        fr = polydisperse_optics(rc, rc, wn, wl550, mc550)
        g = compute_coated_radii(rc, wn, 0.20, 0.80, 273.15)
        ms = g["m_shell"](wl550)
        cs = polydisperse_optics(rc, g["r_out"], wn, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
        mmg = emt_mg(mc550, ms, g["f_shell"])
        smg = polydisperse_optics(g["r_out"], g["r_out"], wn, wl550, mmg)["ssa"]
        inv = invert_m_wide(g["r_out"], wn, wl550, cs, mmg)
        print(f"  {reg:7s} (Deff={sdr['Deff_tot']:.2f} um, fresh SSA={fr['ssa']:.4f}): "
              f"n_MG={mmg.real:.4f} | n_inv={inv['n_inv']:.2f} (PF {inv['pf_inv_pct']:.1f}%) n_aer={inv['n_aero']:.3f} | "
              f"k_abs={inv['k_abs']:.5f} k_inv={inv['k_inv']:.5f} (MG {mmg.imag:.5f}) | "
              f"SSA={cs['ssa']:.4f} (MG {smg:.4f}) | E_ext={cs['ext']/fr['ext']:.2f} E_abs={cs['abs']/fr['abs']:.2f} | PF_MG={inv['pf_mg_pct']:.1f}%")

    # --------------------------------------------------------------------------
    # 8. PHASE-2 SCIENTIFIC DEEPENING: JOINT 4-BAND INVERSION, HIGH-LATITUDE
    #    MODIS GEOMETRY & MULTI-BAND RT, AND COLD FREE-TROPOSPHERE 250 K
    # --------------------------------------------------------------------------
    print("\n[8A] Genuine 4-Wavelength (440/675/870/1020 nm) Joint PSD + (n, k) AERONET-Style Inversion")
    WLS_AERO = [0.440, 0.675, 0.870, 1.020]
    V_dry = float(np.sum(w_n * (4.0 * np.pi / 3.0) * (r_c ** 3)))
    st_dry = _psd_stats(r_c, w_n * (4.0 * np.pi / 3.0) * (r_c ** 3))
    dlog10 = float(np.log10(r_c[1] / r_c[0]))
    n_extra = int(np.ceil(np.log10(8.0 / r_c[-1]) / dlog10))
    r_grid = np.concatenate([r_c, r_c[-1] * (10.0 ** (dlog10 * np.arange(1, n_extra + 1)))])
    ln_r = np.log(r_grid)
    dln_r = float(ln_r[1] - ln_r[0])

    kevs_4 = [HomogMieKernel(r_grid, wl, AERONET_ANGLES) for wl in WLS_AERO]
    n_coarse_j = np.round(np.unique(np.concatenate([np.linspace(1.32, 2.40, 28), np.linspace(1.33, 1.60, 10)])), 4)
    K_table_j = [kev.kernels_batch(n_coarse_j + 0.0025j, need_ang=True) for kev in kevs_4]

    joint_cases = [
        ("Fresh",               0.00, 0.00, "H2SO4", "uniform_mass"),
        ("II-c (5%, 80% u)",    0.05, 0.80, "H2SO4", "uniform_mass"),
        ("II-e (5%, 80% c)",    0.05, 0.80, "H2SO4", "condensation"),
        ("III-b (20%, 80% u)",  0.20, 0.80, "H2SO4", "uniform_mass"),
        ("III-c (20%, 90% u)",  0.20, 0.90, "H2SO4", "uniform_mass"),
    ]
    print(f"  Extended npd=64 retrieval grid: {len(r_grid)} bins, r in [{r_grid[0]:.4f}, {r_grid[-1]:.3f}] um | "
          f"True dry: r_eff={st_dry['r_eff']:.3f} (f={st_dry['r_eff_f']:.3f}, c={st_dry['r_eff_c']:.3f}) um, f_Vf={st_dry['f_Vf']*100:.2f}%")
    print("  Primary 4-param bimodal PSD (C_Vf, r_Vf, C_Vc, r_Vc; fixed fresh widths sigma_f=1.48, sigma_c=1.55) + achromatic n + spectral k(wl):")
    joint_targets = {}
    joint_cs_results = {}
    for lbl, fs, rh, sp, part in joint_cases:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
        v_wet_b = w_n * (4.0 * np.pi / 3.0) * (g["r_out"] ** 3)
        V_wet = float(np.sum(v_wet_b))
        st_wet = _psd_stats(g["r_out"], v_wet_b)
        t4 = []
        for wl in WLS_AERO:
            mc = fresh_m(wl, "mean")
            cs = polydisperse_optics(r_c, r_c if fs == 0.0 else g["r_out"], w_n, wl, mc,
                                     None if fs == 0.0 else g["m_shell"](wl), theta_deg=AERONET_ANGLES)
            cs["log_P"] = np.log(np.maximum(cs["P_theta"], 1e-12))
            t4.append(cs)
        joint_targets[lbl] = (V_wet, st_wet, t4)
        chk_lin = lbl.startswith(("II-c", "II-e", "III-b"))
        res_fw = run_joint_4band_inversion(kevs_4, K_table_j, n_coarse_j, r_grid, ln_r, dln_r,
                                           V_dry, V_wet, t4, fixed_widths=True, check_linear_n=chk_lin)
        joint_cs_results[lbl] = res_fw
        for mode_tag, r in [("UNCON", res_fw["uncon"]), ("AERON", res_fw["aero"])]:
            st = r["stats"]
            p = r["params"]
            dM_j = 100.0 * (st["V_tot"] / V_dry - 1.0)
            dM_naive = 100.0 * (V_wet / V_dry - 1.0)
            dV_w = 100.0 * (st["V_tot"] / V_wet - 1.0)
            print(f"    {lbl:18s} [{mode_tag}]: n={r['n']:.3f} | k440={r['k'][0]:.5f} k870={r['k'][2]:.5f} | "
                  f"r_eff={st['r_eff']:.3f} (f={st['r_eff_f']:.3f},c={st['r_eff_c']:.3f}; wet {st_wet['r_eff']:.3f}) | "
                  f"f_Vf={st['f_Vf']*100:4.1f}% (wet {st_wet['f_Vf']*100:4.1f}%) | "
                  f"dM_j={dM_j:+6.1f}% (naive {dM_naive:+6.1f}%, dV_w={dV_w:+5.1f}%) | "
                  f"PF={r['pf_mean']:4.1f}% (max {r['pf_max']:4.1f}%)")
            # Strictly interior PSD radius checks across all primary runs
            assert 0.06 < p[1] < 0.90 and 0.75 < p[4] < 5.50, f"PSD radius hit bound: {lbl} {mode_tag} {p}"
            assert max(abs(x) for x in r["abs_err"]) < 1.0
        ru, ra = res_fw["uncon"], res_fw["aero"]
        assert 1.325 < ru["n"] < 2.395
        if lbl == "Fresh":
            assert abs(ru["n"] - 1.605) <= 0.01 and abs(ru["stats"]["r_eff"] / st_dry["r_eff"] - 1.0) < 0.01
            assert abs(ru["stats"]["V_tot"] / V_dry - 1.0) < 0.01 and ru["pf_mean"] < 1.0
        elif lbl.startswith("II-c"):
            assert ru["n"] > 1.65 and ra["n"] >= 1.595 and ra["stats"]["f_Vf"] > 1.4 * st_wet["f_Vf"]
        elif lbl.startswith("II-e"):
            assert ru["pf_mean"] > 12.0 and ra["stats"]["f_Vf"] > 1.4 * st_wet["f_Vf"]
        elif lbl.startswith("III-b"):
            assert ru["n"] > 1.92 and ra["n"] >= 1.595 and ru["pf_mean"] > 9.5 and ra["pf_mean"] > 25.0
            assert ra["stats"]["f_Vf"] > 2.5 * st_wet["f_Vf"] and ra["stats"]["r_eff"] < 0.80 * st_wet["r_eff"]
        elif lbl.startswith("III-c"):
            assert 1.84 < ru["n"] < 1.93 and ra["n"] >= 1.595 and ru["pf_mean"] > 16.0 and ra["pf_mean"] > 24.0
        if res_fw["linear"] is not None:
            rl = res_fw["linear"]
            print(f"      -> linear n(wl) check: n={[round(float(x), 3) for x in rl['n_vec']]}, PF={rl['pf_mean']:.1f}%, "
                  f"dM_j={100*(rl['stats']['V_tot']/V_dry-1):+.1f}%")

    print("  Free-width 6-param PSD sensitivity (sigma_f, sigma_c in [1.30, 2.20], key aged scenarios):")
    for lbl in ["II-c (5%, 80% u)", "III-b (20%, 80% u)", "III-c (20%, 90% u)"]:
        V_wet, st_wet, t4 = joint_targets[lbl]
        res_free = run_joint_4band_inversion(kevs_4, K_table_j, n_coarse_j, r_grid, ln_r, dln_r,
                                             V_dry, V_wet, t4, fixed_widths=False, check_linear_n=False)
        ru, ra = res_free["uncon"], res_free["aero"]
        print(f"    {lbl:18s} | UNCON: n={ru['n']:.3f}, r_eff={ru['stats']['r_eff']:.3f}, dM={100*(ru['stats']['V_tot']/V_dry-1):+.1f}%, PF={ru['pf_mean']:.1f}% | "
              f"AERON: n={ra['n']:.3f}, r_Vf={ra['params'][1]:.3f}, r_eff={ra['stats']['r_eff']:.3f}, f_Vf={ra['stats']['f_Vf']*100:.1f}%, "
              f"dM={100*(ra['stats']['V_tot']/V_dry-1):+.1f}%, PF={ra['pf_mean']:.1f}%")
        assert ru["n"] > 1.65 and ra["n"] >= 1.595
        if lbl.startswith("III-b"):
            assert ru["n"] > 1.92 and ru["pf_mean"] > 9.5 and ra["pf_mean"] > 20.0

    # --------------------------------------------------------------------------
    print("\n[8B] High-Latitude MODIS Geometry (SZA=45/60/75 deg) & Multi-Band (412/470/550/660 nm) RT Sensitivity")
    modis_key = [
        ("II-c: Mod. fs=5%, 80% RH (u)",  0.05, 0.80, "H2SO4", "uniform_mass"),
        ("II-e: Mod. fs=5%, 80% RH (c)",  0.05, 0.80, "H2SO4", "condensation"),
        ("III-b: Plume fs=20%, 80% RH",   0.20, 0.80, "H2SO4", "uniform_mass"),
        ("III-c: Plume fs=20%, 90% RH",   0.20, 0.90, "H2SO4", "uniform_mass"),
    ]
    print("  [8B-1] High-latitude SZA sweep at 550 nm (VZA=20, dphi=120 deg -> Theta=141.8 / 128.2 / 114.1 deg):")
    g_3b_m = compute_coated_radii(r_c, w_n, 0.20, 0.80, 273.15)
    mmg_3b_550 = emt_mg(mc550, g_3b_m["m_shell"](wl550), g_3b_m["f_shell"])
    omg_3b_550, bmg_3b_550, pmg_3b_550 = phase_and_moments(g_3b_m["r_out"], g_3b_m["r_out"], w_n, wl550, mmg_3b_550, None)

    for sza in [45.0, 60.0, 75.0]:
        mu0_s, muv_s = np.cos(np.deg2rad(sza)), np.cos(np.deg2rad(20.0))
        Th_s = float(np.rad2deg(np.arccos(-mu0_s * muv_s + np.sqrt(1.0 - mu0_s ** 2) * np.sqrt(1.0 - muv_s ** 2) * np.cos(np.deg2rad(120.0)))))
        print(f"    SZA={sza:4.1f} deg (Theta={Th_s:.1f} deg):")
        for s_lbl, rho_s in [("Ocean (0.02)", 0.02), ("Land (0.12)", 0.12), ("Snow (0.80)", 0.80)]:
            R_lut = np.array([solve_toa_rt(tg, ofr["ssa"], bfr, pfr, wl550, sza_deg=sza, rho_s=rho_s)["R_toa"] for tg in tau_grid])
            alb_fr = solve_toa_rt(0.30, ofr["ssa"], bfr, pfr, wl550, sza_deg=sza, rho_s=rho_s)["albedo_dir"]
            sgn = np.sign(R_lut[10] - R_lut[0])
            row_parts = []
            for lbl, fs, rh, sp, part in modis_key:
                oag, bag, pag = case_optics[lbl]
                E_ext = oag["ext"] / ofr["ext"]
                rt1 = solve_toa_rt(0.30, oag["ssa"], bag, pag, wl550, sza_deg=sza, rho_s=rho_s)
                rtM = solve_toa_rt(0.30 * E_ext, oag["ssa"], bag, pag, wl550, sza_deg=sza, rho_s=rho_s)
                if sgn > 0:
                    tr = float(np.interp(rt1["R_toa"], R_lut, tau_grid))
                    trM = float(np.interp(rtM["R_toa"], R_lut, tau_grid))
                else:
                    tr = 0.0 if rt1["R_toa"] >= R_lut[0] else float(np.interp(rt1["R_toa"], R_lut[::-1], tau_grid[::-1]))
                    trM = 0.0 if rtM["R_toa"] >= R_lut[0] else float(np.interp(rtM["R_toa"], R_lut[::-1], tau_grid[::-1]))
                dt_p, dm_p, dalb = 100.0 * (tr / 0.30 - 1.0), 100.0 * (trM / 0.30 - 1.0), rtM["albedo_dir"] - alb_fr
                code = lbl.split(":")[0]
                row_parts.append(f"{code}: dTau={dt_p:+5.1f}% dM={dm_p:+6.1f}% dAlb={dalb:+.5f}")
                if rho_s == 0.80 and code == "III-b":
                    alb_mg = solve_toa_rt(0.30 * (omg_3b_550["ext"] / ofr["ext"]), omg_3b_550["ssa"],
                                          bmg_3b_550, pmg_3b_550, wl550, sza_deg=sza, rho_s=0.80)["albedo_dir"]
                    dalb_mg = alb_mg - alb_fr
                    row_parts.append(f"[MG dAlb={dalb_mg:+.5f}]")
                    assert dalb < -0.007 and dalb_mg > +0.0015
                if sza == 75.0 and rho_s == 0.02 and code == "III-b":
                    assert dt_p > 55.0 and dm_p > 230.0
                if sza == 75.0 and rho_s == 0.12 and code == "III-b":
                    assert dt_p > 150.0 and dm_p > 430.0
                if sza == 75.0 and rho_s == 0.80 and code == "II-e":
                    assert dalb > +0.005  # grazing-incidence cooling crossover
            print(f"      {s_lbl:12s} | " + " | ".join(row_parts))

    print("\n  [8B-2] Multi-band MODIS Deep Blue (412 nm) & Dark Target (470/550/660 nm) at SZA=60 deg:")
    band_specs = [
        (0.412, "DB 412 nm", [("Ocean 0.02", 0.02), ("DB Land 0.05", 0.05), ("Snow 0.80", 0.80)]),
        (0.470, "DT 470 nm", [("Ocean 0.02", 0.02), ("DT Land 0.06", 0.06), ("Snow 0.80", 0.80)]),
        (0.550, "DT 550 nm", [("Ocean 0.02", 0.02), ("DT Land 0.12", 0.12), ("Snow 0.80", 0.80)]),
        (0.660, "DT 660 nm", [("Ocean 0.02", 0.02), ("DT Land 0.12", 0.12), ("Snow 0.80", 0.80)]),
    ]
    modis_band_cache = {}
    for wl_b, blbl, surfs in band_specs:
        mc_b = fresh_m(wl_b, "mean")
        if abs(wl_b - 0.550) < 1e-6:
            ofr_b, bfr_b, pfr_b = ofr, bfr, pfr
            b_opts = {lbl: case_optics[lbl] for lbl, *_ in modis_key}
            omg_b, bmg_b, pmg_b = omg_3b_550, bmg_3b_550, pmg_3b_550
        else:
            ofr_b, bfr_b, pfr_b = phase_and_moments(r_c, r_c, w_n, wl_b, mc_b, None)
            b_opts = {}
            for lbl, fs, rh, sp, part in modis_key:
                g = compute_coated_radii(r_c, w_n, fs, rh, 273.15, sp, part)
                b_opts[lbl] = phase_and_moments(r_c, g["r_out"], w_n, wl_b, mc_b, g["m_shell"](wl_b))
            mmg_b = emt_mg(mc_b, g_3b_m["m_shell"](wl_b), g_3b_m["f_shell"])
            omg_b, bmg_b, pmg_b = phase_and_moments(g_3b_m["r_out"], g_3b_m["r_out"], w_n, wl_b, mmg_b, None)
        modis_band_cache[round(wl_b, 3)] = {
            "fr": (ofr_b, bfr_b),
            "II-c": (b_opts["II-c: Mod. fs=5%, 80% RH (u)"][0], b_opts["II-c: Mod. fs=5%, 80% RH (u)"][1]),
            "III-b": (b_opts["III-b: Plume fs=20%, 80% RH"][0], b_opts["III-b: Plume fs=20%, 80% RH"][1]),
            "III-b_MG": (omg_b, bmg_b),
        }
        o3b_b, b3b_b, p3b_b = b_opts["III-b: Plume fs=20%, 80% RH"]
        rc_fr = float(brentq(lambda r: solve_toa_rt(0.30, ofr_b["ssa"], bfr_b, pfr_b, wl_b, rho_s=r)["R_toa"] -
                                       solve_toa_rt(0.0, ofr_b["ssa"], bfr_b, pfr_b, wl_b, rho_s=r)["R_toa"], 0.0, 0.9))
        rc_3b = float(brentq(lambda r: solve_toa_rt(0.30, o3b_b["ssa"], b3b_b, p3b_b, wl_b, rho_s=r)["R_toa"] -
                                       solve_toa_rt(0.0, o3b_b["ssa"], b3b_b, p3b_b, wl_b, rho_s=r)["R_toa"], 0.0, 0.9))
        if wl_b <= 0.471:
            assert rc_fr < 0.12 < rc_3b  # critical-reflectance breakdown window spans rho_s=0.12 at 412 & 470 nm!
        E_abs_3b = o3b_b["abs"] / ofr_b["abs"]
        if abs(wl_b - 0.412) < 1e-6:
            assert abs(E_abs_3b - 1.5083) < 0.005
        print(f"    {blbl} (fresh SSA={ofr_b['ssa']:.4f}, tau_R={rayleigh_tau(wl_b):.4f}, III-b E_abs={E_abs_3b:.3f} | rho_c: fresh {rc_fr:.3f} -> III-b {rc_3b:.3f}):")
        for s_lbl, rho_s in surfs:
            R_lut = np.array([solve_toa_rt(tg, ofr_b["ssa"], bfr_b, pfr_b, wl_b, rho_s=rho_s)["R_toa"] for tg in tau_grid])
            alb_fr = solve_toa_rt(0.30, ofr_b["ssa"], bfr_b, pfr_b, wl_b, rho_s=rho_s)["albedo_dir"]
            sgn = np.sign(R_lut[10] - R_lut[0])
            row_parts = []
            for lbl, *_ in modis_key:
                oag, bag, pag = b_opts[lbl]
                E_ext = oag["ext"] / ofr_b["ext"]
                rt1 = solve_toa_rt(0.30, oag["ssa"], bag, pag, wl_b, rho_s=rho_s)
                rtM = solve_toa_rt(0.30 * E_ext, oag["ssa"], bag, pag, wl_b, rho_s=rho_s)
                if sgn > 0:
                    tr = float(np.interp(rt1["R_toa"], R_lut, tau_grid))
                    trM = float(np.interp(rtM["R_toa"], R_lut, tau_grid))
                else:
                    tr = 0.0 if rt1["R_toa"] >= R_lut[0] else float(np.interp(rt1["R_toa"], R_lut[::-1], tau_grid[::-1]))
                    trM = 0.0 if rtM["R_toa"] >= R_lut[0] else float(np.interp(rtM["R_toa"], R_lut[::-1], tau_grid[::-1]))
                dt_p, dm_p, dalb = 100.0 * (tr / 0.30 - 1.0), 100.0 * (trM / 0.30 - 1.0), rtM["albedo_dir"] - alb_fr
                code = lbl.split(":")[0]
                row_parts.append(f"{code}: dTau={dt_p:+5.1f}% dM={dm_p:+6.1f}% dAlb={dalb:+.5f}")
                if rho_s == 0.80 and code == "III-b":
                    alb_mg = solve_toa_rt(0.30 * (omg_b["ext"] / ofr_b["ext"]), omg_b["ssa"],
                                          bmg_b, pmg_b, wl_b, rho_s=0.80)["albedo_dir"]
                    dalb_mg = alb_mg - alb_fr
                    row_parts.append(f"[MG dAlb={dalb_mg:+.5f}]")
                    assert dalb < -0.010 and dalb_mg > +0.002
                    if abs(wl_b - 0.412) < 1e-6:
                        assert dalb < -0.034  # >2x 550 nm snow warming at 412 nm!
            print(f"      {s_lbl:12s} | " + " | ".join(row_parts))

    # --------------------------------------------------------------------------
    print("\n[8C] Cold Arctic Free-Troposphere Temperature Sensitivity (250 K vs 273.15 K vs 298.15 K, Zeleznik 1991)")
    # Exact Zeleznik Table 7 (250 K) check at x1=0.10 and Table 6+7+15 ice-solution equilibrium a_w,ice(250 K)
    w_x10 = (0.10 * M_H2SO4) / (0.10 * M_H2SO4 + 0.90 * M_H2O)
    aw_250_x10 = float(np.exp(-_AW_250(w_x10)))
    assert abs(aw_250_x10 - np.exp(-(0.7327 - 0.1499))) < 1e-4
    R_zel = 8.31441
    G_ice_250 = -293730.6 - R_zel * 250.0 * 4.9887
    mu2_ref_250 = -285830.0 - 250.0 * 69.9541
    aw_ice_250 = float(np.exp(-(-(G_ice_250 - mu2_ref_250) / (R_zel * 250.0) - 0.1499)))
    assert abs(aw_ice_250 - 0.7976) < 5e-4
    print(f"  Zeleznik (1991) 250 K anchor: a_w(x1=0.10)={aw_250_x10:.4f} (Table 7: 0.5583) | "
          f"ice-solution equilibrium a_w,ice(250 K)={aw_ice_250:.4f} (RH_w={aw_ice_250*100:.2f}%; RH_w>79.8% is supercooled liquid)")
    for rh in [0.30, 0.50, 0.70, 0.80, 0.90, 0.95]:
        ws = [h2so4_wt_from_rh(rh, T) for T in (250.0, 273.15, 298.15)]
        vfs = [RHO_DUST / (w * h2so4_density(w, T)) for w, T in zip(ws, (250.0, 273.15, 298.15))]
        ns = [h2so4_m(wl550, w, T).real for w, T in zip(ws, (250.0, 273.15, 298.15))]
        print(f"  RH={int(rh*100):2d}%: w(250/273/298K)={ws[0]*100:5.2f}/{ws[1]*100:5.2f}/{ws[2]*100:5.2f}% | "
              f"V_sh/V_dust per fs={vfs[0]:5.2f}/{vfs[1]:5.2f}/{vfs[2]:5.2f} ({100*(vfs[0]/vfs[1]-1):+4.1f}% vs 273K) | "
              f"n550={ns[0]:.4f}/{ns[1]:.4f}/{ns[2]:.4f}")
    for lbl, fs, rh in [("II-c (5%, 80% RH)", 0.05, 0.80),
                        ("III-b (20%, 80% RH)", 0.20, 0.80),
                        ("III-c (20%, 90% RH, supercooled)", 0.20, 0.90)]:
        res_T = {}
        print(f"  {lbl} at 550 nm:")
        for T_K in [250.0, 273.15, 298.15]:
            g = compute_coated_radii(r_c, w_n, fs, rh, T_K, "H2SO4", "uniform_mass")
            ms = g["m_shell"](wl550)
            cs = polydisperse_optics(r_c, g["r_out"], w_n, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
            mmg = emt_mg(mc550, ms, g["f_shell"])
            inv = invert_m_wide(g["r_out"], w_n, wl550, cs, mmg)
            res_T[T_K] = (g["f_shell"], mmg.real, inv["n_inv"], cs["ssa"], cs["g"], cs["ext"] / fr550["ext"], cs["abs"] / fr550["abs"])
            print(f"    T={T_K:6.2f} K: f_sh={g['f_shell']:.4f} | n_sh={ms.real:.4f} | n_MG={mmg.real:.4f} | "
                  f"n_inv={inv['n_inv']:.2f} | SSA={cs['ssa']:.4f} | g={cs['g']:.4f} | "
                  f"E_ext={cs['ext']/fr550['ext']:.3f} | E_abs={cs['abs']/fr550['abs']:.3f}")
        assert abs(res_T[250.0][1] - res_T[273.15][1]) < 0.003
        assert abs(res_T[250.0][3] - res_T[273.15][3]) < 0.0015
        assert abs(res_T[250.0][6] - res_T[273.15][6]) < 0.02

    # --------------------------------------------------------------------------
    # 9. PHASE-3 SCIENTIFIC UPGRADE: FOUR-MIXING-STATE PHYSICAL BRACKET (CS vs
    #    MG vs BRUGGEMAN vs EXTERNAL MIXTURE + PARTIAL COATING) & SOLAR-WEIGHTED
    #    370-950 nm BROADBAND DIRECT RADIATIVE FORCING PERTURBATION (W m^-2)
    # --------------------------------------------------------------------------
    print("\n[9A] Four-Mixing-State Physical Bracket (CS vs MG vs Bruggeman vs External + 50/50 Patchy, 273.15 K)")
    # Verify Bruggeman EMT physical root, equation residual, and f_shell -> 0, 1 limits
    ms_chk = h2so4_m(wl550, h2so4_wt_from_rh(0.80, 273.15), 273.15)
    assert abs(emt_bruggeman(mc550, ms_chk, 0.0) - mc550) < 1e-13
    assert abs(emt_bruggeman(mc550, ms_chk, 1.0) - ms_chk) < 1e-13
    for f_test in [0.10, 0.32, 0.65, 0.90]:
        mb_t = emt_bruggeman(mc550, ms_chk, f_test)
        eb_t, ec_t, es_t = mb_t ** 2, mc550 ** 2, ms_chk ** 2
        res_b = (1.0 - f_test) * (ec_t - eb_t) / (ec_t + 2.0 * eb_t) + f_test * (es_t - eb_t) / (es_t + 2.0 * eb_t)
        assert abs(res_b) < 1e-13 and eb_t.real > 0.0 and eb_t.imag > 0.0
    print("  Bruggeman EMT checks PASS: f=0->m_c, f=1->m_s, Im(eps_B)>0 physical root, max eq. residual < 1e-13.")

    # Verify fast m=0 TOA albedo matches full 24-moment solve_toa_rt to < 1e-14
    for rho_chk in [0.02, 0.12, 0.80]:
        a_full = solve_toa_rt(0.30, ofr["ssa"], bfr, pfr, wl550, rho_s=rho_chk)["albedo_dir"]
        a_m0 = solve_toa_albedo(0.30, ofr["ssa"], bfr, wl550, rho_s=rho_chk)
        assert abs(a_full - a_m0) < 1e-14
    print("  Fast m=0 TOA albedo vs full Fourier adding-doubling identity PASS (max diff < 1e-14).")

    acc25 = build_sulfate_acc_psd(Dg_um=0.25, sigma_g=1.60)
    acc20 = build_sulfate_acc_psd(Dg_um=0.20, sigma_g=1.60)
    acc30 = build_sulfate_acc_psd(Dg_um=0.30, sigma_g=1.60)
    print(f"  External accumulation-mode H2SO4 PSD (sigma_g=1.60): Dg=0.25 um (Deff={acc25['Deff']:.3f} um); "
          f"sensitivity Dg=0.20 ({acc20['Deff']:.3f}) & 0.30 ({acc30['Deff']:.3f}) um")

    print("\n  [9A-1] 550 nm Mixing-State Bracket & Fixed-PSD Homogeneous-Sphere Inversions (SW-OPA):")
    for cname, fs, rh, do_inv in [("II-c (5%, 80% RH)", 0.05, 0.80, True),
                                  ("III-b (20%, 80% RH)", 0.20, 0.80, True),
                                  ("III-c (20%, 90% RH)", 0.20, 0.90, False)]:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15)
        g2 = compute_coated_radii(r_c, w_n, 2.0 * fs, rh, 273.15)
        f_sh = g["f_shell"]
        ms = g["m_shell"](wl550)
        V_aq = V_dry * f_sh / (1.0 - f_sh)
        r_sm = r_c * ((V_aq / V_dry) ** (1.0 / 3.0))
        N_acc = V_aq / acc25["V_unit"]

        o_cs = polydisperse_optics(r_c, g["r_out"], w_n, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
        o_cs2 = polydisperse_optics(r_c, g2["r_out"], w_n, wl550, mc550, ms, theta_deg=AERONET_ANGLES)
        m_mg = emt_mg(mc550, ms, f_sh)
        m_br = emt_bruggeman(mc550, ms, f_sh)
        ev_out = _get_homog_evaluator(g["r_out"], w_n, wl550)
        o_mg, o_br = ev_out.evaluate_batch([m_mg, m_br], need_ang=True, need_pf=True)
        o_aq_sm = polydisperse_optics(r_sm, r_sm, w_n, wl550, ms, theta_deg=AERONET_ANGLES)
        o_aq_acc = polydisperse_optics(acc25["r_um"], acc25["r_um"], N_acc * acc25["w_num"], wl550, ms, theta_deg=AERONET_ANGLES)
        o_aq_20 = polydisperse_optics(acc20["r_um"], acc20["r_um"], (V_aq / acc20["V_unit"]) * acc20["w_num"], wl550, ms, theta_deg=AERONET_ANGLES)
        o_aq_30 = polydisperse_optics(acc30["r_um"], acc30["r_um"], (V_aq / acc30["V_unit"]) * acc30["w_num"], wl550, ms, theta_deg=AERONET_ANGLES)
        o_ext_sm = combine_optics([fr550, o_aq_sm], [1.0, 1.0])
        o_ext_acc = combine_optics([fr550, o_aq_acc], [1.0, 1.0])
        o_ext_20 = combine_optics([fr550, o_aq_20], [1.0, 1.0])
        o_ext_30 = combine_optics([fr550, o_aq_30], [1.0, 1.0])
        o_p50_sm = combine_optics([o_cs, o_ext_sm], [0.5, 0.5])
        o_p50_acc = combine_optics([o_cs, o_ext_acc], [0.5, 0.5])
        o_cb50 = combine_optics([o_cs2, fr550], [0.5, 0.5])

        # Verify transparent-shell (k_s=0) EXT has zero lensing (E_abs == 1.000000)
        o_aq_zero = polydisperse_optics(r_sm, r_sm, w_n, wl550, complex(ms.real, 0.0))
        e_abs_zero = (fr550["abs"] + o_aq_zero["abs"]) / fr550["abs"]
        assert abs(e_abs_zero - 1.0) < 1e-12

        # Strict physical absorption-enhancement ordering across all scenarios:
        # E_abs(MG) < E_abs(BRUG) < 1.000 <= E_abs(EXT) < E_abs(50/50 CS+EXT) < E_abs(50/50 Coat+Bare) < E_abs(CS)
        ea_mg, ea_br = o_mg["abs"] / fr550["abs"], o_br["abs"] / fr550["abs"]
        ea_ex, ea_p50 = o_ext_sm["abs"] / fr550["abs"], o_p50_sm["abs"] / fr550["abs"]
        ea_cb, ea_cs = o_cb50["abs"] / fr550["abs"], o_cs["abs"] / fr550["abs"]
        assert ea_mg < ea_br < 1.0 <= ea_ex < 1.0015 and ea_ex < ea_p50 < ea_cb < ea_cs

        print(f"    --- {cname} (f_sh={f_sh:.4f}, V_aq/V_dust={V_aq/V_dry:.3f}) | "
              f"MG={m_mg.real:.4f}-{m_mg.imag:.5f}i, BRUG={m_br.real:.4f}-{m_br.imag:.5f}i | k_s=0 EXT E_abs={e_abs_zero:.6f} ---")
        print(f"      {'Mixing State':21s} | {'E_ext':6s} {'E_abs':6s} | {'SSA':6s} {'g':6s} | {'PF_vCS':6s} | {'n_inv':5s} {'n_aer':5s} {'k_inv':7s} {'PF_in':5s} {'PF_ae':5s}")
        mrows = [
            ("CS (concentric)",      o_cs,      g["r_out"], w_n),
            ("MG (EMT)",             o_mg,      None, None),
            ("BRUG (EMT)",           o_br,      None, None),
            ("EXT-sm (size-match)",  o_ext_sm,  np.concatenate([r_c, r_sm]), np.concatenate([w_n, w_n])),
            ("EXT-acc (Dg=0.25)",    o_ext_acc, np.concatenate([r_c, acc25["r_um"]]), np.concatenate([w_n, N_acc * acc25["w_num"]])),
            ("EXT-acc (Dg=0.20)",    o_ext_20,  None, None),
            ("EXT-acc (Dg=0.30)",    o_ext_30,  None, None),
            ("50/50 CS+EXT-sm",      o_p50_sm,  np.concatenate([g["r_out"], r_c, r_sm]), np.concatenate([0.5 * w_n, 0.5 * w_n, 0.5 * w_n])),
            ("50/50 CS+EXT-acc",     o_p50_acc, np.concatenate([g["r_out"], r_c, acc25["r_um"]]), np.concatenate([0.5 * w_n, 0.5 * w_n, 0.5 * N_acc * acc25["w_num"]])),
            ("50/50 Coat(2fs)+Bare", o_cb50,    np.concatenate([g2["r_out"], r_c]), np.concatenate([0.5 * w_n, 0.5 * w_n])),
        ]
        for mlbl, om, ri, wi in mrows:
            pf_cs = 100.0 * float(np.sqrt(np.mean((om["P_theta"] / o_cs["P_theta"] - 1.0) ** 2)))
            if do_inv and ri is not None:
                inv = sec4_inv_cache[cname.split()[0]] if mlbl == "CS (concentric)" else invert_m_wide(ri, wi, wl550, om, m_mg)
                inv_s = f"{inv['n_inv']:5.2f} {inv['n_aero']:5.3f} {inv['k_inv']:7.5f} {inv['pf_inv_pct']:4.1f}% {inv['pf_aero_pct']:4.1f}%"
                if mlbl == "EXT-sm (size-match)":
                    assert inv["n_inv"] < 1.52 and inv["n_aero"] < 1.52
                elif mlbl == "EXT-acc (Dg=0.25)":
                    assert inv["n_inv"] < 1.40 and inv["n_aero"] < 1.40
                elif mlbl == "50/50 Coat(2fs)+Bare":
                    assert inv["n_inv"] > 1.64
            elif mlbl == "MG (EMT)":
                inv_s = f"{m_mg.real:5.2f} {m_mg.real:5.3f} {m_mg.imag:7.5f}  0.0%  0.0%"
            elif mlbl == "BRUG (EMT)":
                inv_s = f"{m_br.real:5.2f} {m_br.real:5.3f} {m_br.imag:7.5f}  0.0%  0.0%"
            else:
                inv_s = "  --    --     --     --    --"
            print(f"      {mlbl:21s} | {om['ext']/fr550['ext']:6.3f} {om['abs']/fr550['abs']:6.4f} | "
                  f"{om['ssa']:6.4f} {om['g']:6.4f} | {pf_cs:5.1f}% | {inv_s}")

    print("\n  [9A-2] 4-Wavelength (440/675/870/1020 nm) Joint PSD + (n, k) Mixing-State Diagnostic:")
    fr4_a = joint_targets["Fresh"][2]
    for cname, jkey, fs, rh in [("II-c (5%, 80% RH)", "II-c (5%, 80% u)", 0.05, 0.80),
                                ("III-b (20%, 80% RH)", "III-b (20%, 80% u)", 0.20, 0.80)]:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15)
        g2 = compute_coated_radii(r_c, w_n, 2.0 * fs, rh, 273.15)
        f_sh = g["f_shell"]
        V_aq = V_dry * f_sh / (1.0 - f_sh)
        V_wet = V_dry + V_aq
        r_sm = r_c * ((V_aq / V_dry) ** (1.0 / 3.0))
        N_acc = V_aq / acc25["V_unit"]
        cs4 = joint_targets[jkey][2]

        ms_t4 = {"CS": cs4, "50/50 Coat+Bare": [], "50/50 CS+EXT-sm": [],
                 "50/50 CS+EXT-acc": [], "EXT-sm": [], "EXT-acc": []}
        for j, wl in enumerate(WLS_AERO):
            mc = fresh_m(wl, "mean")
            ms = g["m_shell"](wl)
            o_cs2 = polydisperse_optics(r_c, g2["r_out"], w_n, wl, mc, ms, theta_deg=AERONET_ANGLES)
            o_aq_sm = polydisperse_optics(r_sm, r_sm, w_n, wl, ms, theta_deg=AERONET_ANGLES)
            o_aq_acc = polydisperse_optics(acc25["r_um"], acc25["r_um"], N_acc * acc25["w_num"], wl, ms, theta_deg=AERONET_ANGLES)
            o_ext_sm = combine_optics([fr4_a[j], o_aq_sm], [1.0, 1.0])
            o_ext_acc = combine_optics([fr4_a[j], o_aq_acc], [1.0, 1.0])
            for km, om in [("50/50 Coat+Bare", combine_optics([o_cs2, fr4_a[j]], [0.5, 0.5])),
                           ("50/50 CS+EXT-sm", combine_optics([cs4[j], o_ext_sm], [0.5, 0.5])),
                           ("50/50 CS+EXT-acc", combine_optics([cs4[j], o_ext_acc], [0.5, 0.5])),
                           ("EXT-sm", o_ext_sm),
                           ("EXT-acc", o_ext_acc)]:
                om["log_P"] = np.log(np.maximum(om["P_theta"], 1e-12))
                ms_t4[km].append(om)

        print(f"    --- {cname} (true V_wet/V_dry={V_wet/V_dry:.3f}, naive dM={100*(V_wet/V_dry-1):+.1f}%) ---")
        for km in ["CS", "50/50 Coat+Bare", "50/50 CS+EXT-sm", "50/50 CS+EXT-acc", "EXT-sm", "EXT-acc"]:
            t4 = ms_t4[km]
            eae = -np.log(t4[0]["ext"] / t4[2]["ext"]) / np.log(0.440 / 0.870)
            res = joint_cs_results[jkey] if km == "CS" else run_joint_4band_inversion(
                kevs_4, K_table_j, n_coarse_j, r_grid, ln_r, dln_r, V_dry, V_wet, t4, fixed_widths=True, check_linear_n=False)
            ru, ra = res["uncon"], res["aero"]
            for rr in (ru, ra):
                assert 0.06 < rr["params"][1] < 0.90 and 0.75 < rr["params"][4] < 5.50
            print(f"      {km:16s} (EAE={eae:+.3f}) | UNCON: n={ru['n']:.3f}, k440={ru['k'][0]:.5f}, r_eff={ru['stats']['r_eff']:.3f}, "
                  f"f_Vf={ru['stats']['f_Vf']*100:4.1f}%, dM={100*(ru['stats']['V_tot']/V_dry-1):+6.1f}%, PF={ru['pf_mean']:4.1f}% | "
                  f"AERON: n={ra['n']:.3f}, r_eff={ra['stats']['r_eff']:.3f}, f_Vf={ra['stats']['f_Vf']*100:4.1f}%, "
                  f"dM={100*(ra['stats']['V_tot']/V_dry-1):+6.1f}%, PF={ra['pf_mean']:4.1f}%")
            if km == "EXT-sm":
                assert ru["n"] < 1.50 and abs(ru["n"] - ra["n"]) < 1e-3 and ru["pf_mean"] < 6.5
            elif km == "EXT-acc":
                assert ru["n"] < 1.46 and abs(ru["n"] - ra["n"]) < 1e-3 and eae > 0.90 and ru["pf_mean"] < 6.5
            elif km == "50/50 Coat+Bare":
                assert ru["n"] > 1.65 and ra["n"] >= 1.595
            elif km == "50/50 CS+EXT-acc":
                assert ru["n"] < 1.52 and eae > 0.55

    # --------------------------------------------------------------------------
    print("\n[9B] Solar-Weighted Shortwave (370-950 nm) Broadband Direct Radiative Forcing Perturbation (W m^-2)")
    # 9 wavelengths spanning Baldo et al. (2023) 370-950 nm + MODIS 412/550 nm
    WLS_BB = np.array([0.370, 0.412, 0.470, 0.520, 0.550, 0.590, 0.660, 0.880, 0.950])
    # Piecewise-linear finite-element hat quadrature weights integrated directly from ASTM G173-03 AM0
    # (SMARTS v2.9.2, Gueymard 2004, TSI=1366.1 W m^-2) scaled to IAU 2015 S0=1361.0 W m^-2 (Kopp & Lean 2011)
    W_SOLAR_ASTM = np.array([24.0191, 80.4212, 104.4774, 75.2179, 64.6010, 96.1173, 202.3627, 154.8180, 30.2432])
    I_BB_ASTM = float(np.sum(W_SOLAR_ASTM))
    assert abs(I_BB_ASTM - 832.2778) < 0.01 and abs(I_BB_ASTM / 1361.0 - 0.61152) < 1e-4

    # Independent analytic Planck T_sun = 5778 K cross-check normalized to S0 = 1361.0 W m^-2
    h_p, c_p, kB_p, sig_p, T_sun = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8, 5778.0
    nodes_nm = WLS_BB * 1000.0
    W_SOLAR_PLANCK = np.zeros(len(WLS_BB))
    for j in range(len(WLS_BB)):
        lo = nodes_nm[j - 1] if j > 0 else nodes_nm[0]
        hi = nodes_nm[j + 1] if j < len(WLS_BB) - 1 else nodes_nm[-1]
        ws = np.linspace(lo, hi, int((hi - lo) * 4) + 1)
        lam = ws * 1e-9
        e_bb = ((2.0 * np.pi * h_p * c_p ** 2 / lam ** 5) / np.expm1(h_p * c_p / (lam * kB_p * T_sun))) * (1361.0 / (sig_p * T_sun ** 4)) * 1e-9
        if j == 0:
            phi = (nodes_nm[1] - ws) / (nodes_nm[1] - nodes_nm[0])
        elif j == len(WLS_BB) - 1:
            phi = (ws - nodes_nm[-2]) / (nodes_nm[-1] - nodes_nm[-2])
        else:
            phi = np.where(ws <= nodes_nm[j],
                           (ws - nodes_nm[j - 1]) / (nodes_nm[j] - nodes_nm[j - 1]),
                           (nodes_nm[j + 1] - ws) / (nodes_nm[j + 1] - nodes_nm[j]))
        W_SOLAR_PLANCK[j] = float(np.trapezoid(e_bb * phi, ws))
    I_BB_PLANCK = float(np.sum(W_SOLAR_PLANCK))
    assert abs(I_BB_PLANCK / I_BB_ASTM - 1.0) < 0.025
    mu0_bb = 0.50  # SZA = 60 deg (high-latitude Icelandic summer daytime mean)
    print(f"  370-950 nm extraterrestrial solar irradiance (S0=1361.0 W m^-2):")
    print(f"    ASTM G173-03 AM0 (scaled): I={I_BB_ASTM:.2f} W m^-2 ({100*I_BB_ASTM/1361.0:.2f}% of S0) | mu0*I (SZA=60)={mu0_bb*I_BB_ASTM:.2f} W m^-2")
    print(f"    Planck 5778 K cross-check: I={I_BB_PLANCK:.2f} W m^-2 ({100*I_BB_PLANCK/1361.0:.2f}% of S0) | mu0*I (SZA=60)={mu0_bb*I_BB_PLANCK:.2f} W m^-2")

    mu_gl, w_gl = np.polynomial.legendre.leggauss(120)
    th_gl = np.rad2deg(np.arccos(np.clip(mu_gl, -1.0, 1.0)))
    rhos_bb = [0.02, 0.12, 0.80]
    szas_bb = [45.0, 60.0, 75.0]
    rhos_arctic_key = [0.02, 0.12, 0.20, 0.55, 0.80]  # Ocean, Land, Tundra, Bare Sea Ice, Fresh Snow
    rhos_dense = np.linspace(0.0, 1.0, 201)
    rhos_all_bb = list(rhos_arctic_key) + list(rhos_dense)
    n_ark = len(rhos_arctic_key)
    sza_states = ["CS", "MG", "BRUG", "EXT-sm", "EXT-acc", "50/50 Coat+Bare"]

    def _homog_gl_batch(r_arr, w_arr, wl_v, m_list):
        ev = HomogMieFast(r_arr, w_arr, wl_v, th_gl)
        olist = ev.evaluate_batch(m_list, need_ang=True, need_pf=True)
        return [(o, legendre_moments(mu_gl, w_gl, o["P_theta"], 32)) for o in olist]

    def _cs_gl(r_core_a, r_out_a, w_a, wl_v, mc_v, ms_v):
        o = polydisperse_optics(r_core_a, r_out_a, w_a, wl_v, mc_v, ms_v, theta_deg=th_gl)
        return o, legendre_moments(mu_gl, w_gl, o["P_theta"], 32)

    def _comb_ob(obs, frs):
        om = combine_optics([x[0] for x in obs], frs)
        bm = sum(f * o["sca"] * b for (o, b), f in zip(obs, frs)) / om["sca"]
        return om, bm

    fr_spec = []
    for wl_v in WLS_BB:
        wkey = round(float(wl_v), 3)
        if wkey in modis_band_cache:
            fr_spec.append(modis_band_cache[wkey]["fr"])
        else:
            fr_spec.append(_homog_gl_batch(r_c, w_n, wl_v, [fresh_m(wl_v, "mean")])[0])

    ext_fr_550 = fr_spec[4][0]["ext"]
    M_dust_col = 0.30 / (ext_fr_550 / mass_pg)
    alb_clear = np.zeros((len(WLS_BB), 3))
    alb_fresh = np.zeros((len(WLS_BB), 3))
    alb_clear_sza = {sza: np.zeros((len(WLS_BB), len(rhos_all_bb))) for sza in szas_bb}
    alb_fresh_sza = {sza: np.zeros((len(WLS_BB), len(rhos_all_bb))) for sza in szas_bb}
    for j, wl_v in enumerate(WLS_BB):
        tau_fr_j = 0.30 * (fr_spec[j][0]["ext"] / ext_fr_550)
        for sza in szas_bb:
            alb_clear_sza[sza][j] = solve_toa_albedo(0.0, 1.0, np.array([1.0]), wl_v, sza_deg=sza, rho_s=rhos_all_bb)
            alb_fresh_sza[sza][j] = solve_toa_albedo(tau_fr_j, fr_spec[j][0]["ssa"], fr_spec[j][1], wl_v, sza_deg=sza, rho_s=rhos_all_bb)
        alb_clear[j] = [alb_clear_sza[60.0][j, 0], alb_clear_sza[60.0][j, 1], alb_clear_sza[60.0][j, 4]]
        alb_fresh[j] = [alb_fresh_sza[60.0][j, 0], alb_fresh_sza[60.0][j, 1], alb_fresh_sza[60.0][j, 4]]
    F_fresh_bb = -mu0_bb * (W_SOLAR_ASTM @ (alb_fresh - alb_clear))
    print(f"  Fresh dry dust baseline (tau550=0.30, M_dust={M_dust_col:.3f} g m^-2, clear-sky ref, 370-950 nm):")
    print(f"    Ocean (0.02): {F_fresh_bb[0]:+6.2f} W m^-2 | Land (0.12): {F_fresh_bb[1]:+6.2f} W m^-2 | Snow (0.80): {F_fresh_bb[2]:+6.2f} W m^-2")

    def _find_crossover(rho_g, dF_g):
        """Find broadband cooling-to-warming crossover surface albedo rho_{s,crit}^BB where dF_TOA(rho_s)=0."""
        for ii in range(len(rho_g) - 1):
            if dF_g[ii] <= 0.0 <= dF_g[ii + 1] and dF_g[ii + 1] > dF_g[ii]:
                t = -dF_g[ii] / (dF_g[ii + 1] - dF_g[ii])
                return float(rho_g[ii] + t * (rho_g[ii + 1] - rho_g[ii]))
        return None

    print("  Fresh dry dust SZA & Arctic surface-type sweep (370-950 nm, clear-sky ref, crossover rho_crit^BB):")
    fresh_rcrit = {}
    for sza in szas_bb:
        mu0_s = float(np.cos(np.deg2rad(sza)))
        F_all = -mu0_s * (W_SOLAR_ASTM @ (alb_fresh_sza[sza] - alb_clear_sza[sza]))
        rc = _find_crossover(rhos_dense, F_all[n_ark:])
        fresh_rcrit[sza] = rc
        print(f"    SZA={sza:4.1f} deg (mu0={mu0_s:.3f}): Ocean={F_all[0]:+6.2f}, Land={F_all[1]:+6.2f}, Tundra(0.20)={F_all[2]:+6.2f}, "
              f"SeaIce(0.55)={F_all[3]:+6.2f}, Snow(0.80)={F_all[4]:+6.2f} W m^-2 | rho_crit^BB={rc:.4f}")

    bb_states = ["CS", "MG", "BRUG", "EXT-sm", "EXT-acc", "50/50 CS+EXT-sm", "50/50 CS+EXT-acc", "50/50 Coat+Bare"]
    for cname, mkey, fs, rh in [("II-c (5%, 80% RH)", "II-c", 0.05, 0.80),
                                ("III-b (20%, 80% RH)", "III-b", 0.20, 0.80)]:
        g = compute_coated_radii(r_c, w_n, fs, rh, 273.15)
        g2 = compute_coated_radii(r_c, w_n, 2.0 * fs, rh, 273.15)
        f_sh = g["f_shell"]
        V_aq = V_dry * f_sh / (1.0 - f_sh)
        r_sm = r_c * ((V_aq / V_dry) ** (1.0 / 3.0))
        N_acc = V_aq / acc25["V_unit"]

        albs = {st: np.zeros((len(WLS_BB), 3)) for st in bb_states}
        albs_sza = {sza: {st: np.zeros((len(WLS_BB), len(rhos_all_bb))) for st in sza_states} for sza in szas_bb}
        for j, wl_v in enumerate(WLS_BB):
            wkey = round(float(wl_v), 3)
            mc_v = fresh_m(wl_v, "mean")
            ms_v = g["m_shell"](wl_v)
            o_fr, b_fr = fr_spec[j]
            if wkey in modis_band_cache:
                o_cs, b_cs = modis_band_cache[wkey][mkey]
            else:
                o_cs, b_cs = _cs_gl(r_c, g["r_out"], w_n, wl_v, mc_v, ms_v)
            o_cs2, b_cs2 = _cs_gl(r_c, g2["r_out"], w_n, wl_v, mc_v, ms_v)
            m_mg, m_br = emt_mg(mc_v, ms_v, f_sh), emt_bruggeman(mc_v, ms_v, f_sh)
            (o_mg, b_mg), (o_br, b_br) = _homog_gl_batch(g["r_out"], w_n, wl_v, [m_mg, m_br])
            o_aq_sm, b_aq_sm = _homog_gl_batch(r_sm, w_n, wl_v, [ms_v])[0]
            o_aq_acc, b_aq_acc = _homog_gl_batch(acc25["r_um"], N_acc * acc25["w_num"], wl_v, [ms_v])[0]

            o_esm, b_esm = _comb_ob([(o_fr, b_fr), (o_aq_sm, b_aq_sm)], [1.0, 1.0])
            o_eacc, b_eacc = _comb_ob([(o_fr, b_fr), (o_aq_acc, b_aq_acc)], [1.0, 1.0])
            o_p50_sm, b_p50_sm = _comb_ob([(o_cs, b_cs), (o_esm, b_esm)], [0.5, 0.5])
            o_p50_acc, b_p50_acc = _comb_ob([(o_cs, b_cs), (o_eacc, b_eacc)], [0.5, 0.5])
            o_cb50, b_cb50 = _comb_ob([(o_cs2, b_cs2), (o_fr, b_fr)], [0.5, 0.5])

            for st, (om, bm) in [("CS", (o_cs, b_cs)), ("MG", (o_mg, b_mg)), ("BRUG", (o_br, b_br)),
                                 ("EXT-sm", (o_esm, b_esm)), ("EXT-acc", (o_eacc, b_eacc)),
                                 ("50/50 CS+EXT-sm", (o_p50_sm, b_p50_sm)),
                                 ("50/50 CS+EXT-acc", (o_p50_acc, b_p50_acc)),
                                 ("50/50 Coat+Bare", (o_cb50, b_cb50))]:
                tau_j = 0.30 * (om["ext"] / ext_fr_550)
                if st in sza_states:
                    for sza in szas_bb:
                        albs_sza[sza][st][j] = solve_toa_albedo(tau_j, om["ssa"], bm, wl_v, sza_deg=sza, rho_s=rhos_all_bb)
                    albs[st][j] = [albs_sza[60.0][st][j, 0], albs_sza[60.0][st][j, 1], albs_sza[60.0][st][j, 4]]
                else:
                    albs[st][j] = solve_toa_albedo(tau_j, om["ssa"], bm, wl_v, sza_deg=60.0, rho_s=rhos_bb)

        print(f"\n  --- Broadband 370-950 nm Forcing Perturbation dF_TOA (W m^-2, aged - fresh at M_dust={M_dust_col:.3f} g m^-2): {cname} ---")
        print(f"    {'Mixing State':18s} | {'Ocean (0.02) [dAlb]':21s} | {'Land (0.12) [dAlb]':21s} | {'Snow (0.80) [dAlb]':21s} | {'Snow Err vs CS (Planck)'}")
        dF_cs = -mu0_bb * (W_SOLAR_ASTM @ (albs["CS"] - alb_fresh))
        dF_map = {}
        for st in bb_states:
            dalb_bar = (W_SOLAR_ASTM @ (albs[st] - alb_fresh)) / I_BB_ASTM
            dF = -mu0_bb * I_BB_ASTM * dalb_bar
            dF_pl = -mu0_bb * (W_SOLAR_PLANCK @ (albs[st] - alb_fresh))
            dF_map[st] = dF
            print(f"    {st:18s} | {dF[0]:+7.2f} [{dalb_bar[0]:+.5f}] | {dF[1]:+7.2f} [{dalb_bar[1]:+.5f}] | "
                  f"{dF[2]:+7.2f} [{dalb_bar[2]:+.5f}] | {dF[2]-dF_cs[2]:+7.2f} W m^-2 ({dF_pl[2]:+6.2f})")

        # Assert full Arctic snow sign reversal between CS and MG/BRUG/EXT-sm/EXT-acc
        assert dF_map["CS"][2] > 3.5 and dF_map["50/50 Coat+Bare"][2] > 2.0 and dF_map["50/50 CS+EXT-sm"][2] > 1.0
        assert dF_map["MG"][2] < -0.5 and dF_map["BRUG"][2] < -0.5 and dF_map["EXT-sm"][2] < -1.0 and dF_map["EXT-acc"][2] < -4.0
        if mkey == "III-b":
            # Verify snow sign reversal holds at EVERY single wavelength from 370 to 950 nm!
            dalb_snow_cs = albs["CS"][:, 2] - alb_fresh[:, 2]
            dalb_snow_mg = albs["MG"][:, 2] - alb_fresh[:, 2]
            dalb_snow_br = albs["BRUG"][:, 2] - alb_fresh[:, 2]
            dalb_snow_es = albs["EXT-sm"][:, 2] - alb_fresh[:, 2]
            dalb_snow_ea = albs["EXT-acc"][:, 2] - alb_fresh[:, 2]
            assert np.all(dalb_snow_cs < 0.0) and np.all(dalb_snow_mg > 0.0) and np.all(dalb_snow_br > 0.0)
            assert np.all(dalb_snow_es > 0.0) and np.all(dalb_snow_ea > 0.0)
            assert dF_map["CS"][0] < -24.0 and dF_map["MG"][0] > -18.0 and dF_map["BRUG"][0] > -18.0
            print("    Spectral 9-band Arctic snow dAlb(lambda) sign-reversal check (III-b, 370-950 nm):")
            print("      wl(nm): " + " ".join(f"{int(round(w*1000)):7d}" for w in WLS_BB))
            for slbl, arr in [("CS    ", dalb_snow_cs), ("MG    ", dalb_snow_mg), ("BRUG  ", dalb_snow_br),
                              ("EXT-sm", dalb_snow_es), ("EXT-ac", dalb_snow_ea)]:
                print(f"      {slbl}: " + " ".join(f"{v:+7.4f}" for v in arr))

        # High-latitude SZA (45, 60, 75 deg) & Arctic surface-type broadband sweep + cooling-to-warming crossover rho_crit^BB
        print(f"    High-latitude SZA & Arctic surface-albedo broadband sweep + crossover rho_crit^BB ({cname}):")
        print(f"      {'State':16s} | {'SZA':4s} | {'Ocean':7s} | {'Land':7s} | {'Tundra':7s} | {'SeaIce':7s} | {'Snow':7s} | {'rho_crit^BB'}")
        for st in sza_states:
            for sza in szas_bb:
                mu0_s = float(np.cos(np.deg2rad(sza)))
                dF_all = -mu0_s * (W_SOLAR_ASTM @ (albs_sza[sza][st] - alb_fresh_sza[sza]))
                rc = _find_crossover(rhos_dense, dF_all[n_ark:])
                rc_str = f"{rc:.4f}" if rc is not None else ">1.000 (cool)"
                print(f"      {st:16s} | {sza:4.0f} | {dF_all[0]:+7.2f} | {dF_all[1]:+7.2f} | {dF_all[2]:+7.2f} | {dF_all[3]:+7.2f} | {dF_all[4]:+7.2f} | {rc_str}")
                if st == "CS":
                    assert dF_all[4] > 0.5 and rc is not None and 0.30 < rc < 0.78
                elif st in ("MG", "BRUG"):
                    assert dF_all[4] < 0.0 and rc is None  # E_abs < 1 => cools even at rho_s = 1.0!
                elif st in ("EXT-sm", "EXT-acc"):
                    assert dF_all[3] < 0.0 and (rc is None or rc > 0.75)
                    if sza >= 60.0:
                        assert dF_all[4] < 0.0 and (rc is None or rc > 0.80)

    elapsed = time.time() - t0
    print(f"\nALL VERIFICATION CHECKS PASSED in {elapsed:.1f} s.")
    assert elapsed < 80.0


if __name__ == "__main__":
    main()
