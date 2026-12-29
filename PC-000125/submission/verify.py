#!/usr/bin/env python3
"""
Self-contained, offline verification suite for Physics Commons PC-000125 (PC-125):
"Origin of the CMB quadrupole-octopole alignment and Cold Spot" (Revision of #11508)

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network, no healpy/astropy).
Reproduces every analytical identity, Monte Carlo cross-check, and real-data
measurement across 26 public Planck PR3/PR4 & WMAP 9-yr FITS maps (18 component-
separated / mask / half-mission / SEVEM-fgsub maps + 8 raw non-foreground-subtracted
Planck PR3 30-545 GHz full-mission maps) reported in SOLUTION.md and CHANGES.md.
Exits with code 0 iff every mathematical, statistical, and provenance check passes.
"""
import os
import sys
import json
import time
import hashlib
import numpy as np
from scipy.special import eval_legendre, sph_harm_y
from scipy.stats import norm
from scipy.linalg import expm
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
T_CMB_UK = 2.7255e6
T_CMB_K = 2.7255
H_OVER_K_GHZ = 0.04799243073  # h * 1e9 / k_B [K / GHz]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


# =============================================================================
# Core Legendre, HEALPix RING, SHT, and Spin-2 Q_r/U_r primitives (pure numpy/scipy)
# =============================================================================

def build_dI0_int(lmax, edges_deg):
    """Exact integral int_{mu_{k+1}}^{mu_k} sqrt((2l+1)/(4pi)) P_l(mu) dmu."""
    mu = np.cos(np.deg2rad(edges_deg))
    ls = np.arange(2, lmax + 1)
    P = np.array([eval_legendre(l, mu) for l in range(0, lmax + 3)])
    Pbar = np.sqrt((2 * np.arange(lmax + 3)[:, None] + 1) / (4.0 * np.pi)) * P
    I0 = (Pbar[ls + 1] / np.sqrt((2 * ls + 1)[:, None] * (2 * ls + 3)[:, None])
          - Pbar[ls - 1] / np.sqrt((2 * ls + 1)[:, None] * (2 * ls - 1)[:, None]))
    return I0[:, :-1] - I0[:, 1:]


def build_dI2(lmax, edges_deg):
    r"""
    Exact binned associated Legendre kernel \widehat{\Delta I_l^2}(\hat\mu_i)
    (Marcos-Caballero+ 2016/2017; LiteBIRD 2026 Appendix C Eqs. C.9-C.13).
    """
    mu = np.cos(np.deg2rad(edges_deg))
    ls = np.arange(2, lmax + 1)
    P = np.array([eval_legendre(l, mu) for l in range(0, lmax + 3)])
    Pbar = np.sqrt((2 * np.arange(lmax + 3)[:, None] + 1) / (4.0 * np.pi)) * P
    I0 = (Pbar[ls + 1] / np.sqrt((2 * ls + 1)[:, None] * (2 * ls + 3)[:, None])
          - Pbar[ls - 1] / np.sqrt((2 * ls + 1)[:, None] * (2 * ls - 1)[:, None]))
    n2 = np.sqrt((ls + 2.0) * (ls + 1.0) * ls * (ls - 1.0))[:, None]
    I2 = (-2.0 * I0 + (ls + 3)[:, None] * mu[None, :] * Pbar[ls]
          - (ls + 1)[:, None] * np.sqrt((2 * ls + 1) / (2 * ls + 3))[:, None] * Pbar[ls + 1]) / n2
    return (I2[:, :-1] - I2[:, 1:]) / (mu[:-1] - mu[1:])[None, :]


def ring_layout(nside):
    nrings = 4 * nside - 1
    ncap = 2 * nside * (nside - 1)
    npix = 12 * nside * nside
    starts = np.empty(nrings, dtype=np.int64)
    nphis = np.empty(nrings, dtype=np.int64)
    thetas = np.empty(nrings, dtype=np.float64)
    phi0s = np.empty(nrings, dtype=np.float64)
    for ir in range(1, nrings + 1):
        i = ir - 1
        if ir < nside:
            starts[i] = 2 * ir * (ir - 1)
            nphis[i] = 4 * ir
            z = 1.0 - (ir * ir) / (3.0 * nside * nside)
            phi0s[i] = np.pi / (4.0 * ir)
        elif ir <= 3 * nside:
            starts[i] = ncap + (ir - nside) * 4 * nside
            nphis[i] = 4 * nside
            z = (2 * nside - ir) / (1.5 * nside)
            fodd = 0.5 * (1 + ((ir + nside) & 1))
            phi0s[i] = (1.0 - fodd) * np.pi / (2.0 * nside)
        else:
            irs = 4 * nside - ir
            starts[i] = npix - 2 * irs * (irs + 1)
            nphis[i] = 4 * irs
            z = -1.0 + (irs * irs) / (3.0 * nside * nside)
            phi0s[i] = np.pi / (4.0 * irs)
        thetas[i] = np.arccos(np.clip(z, -1.0, 1.0))
    return starts, nphis, thetas, phi0s


def spin2_ylm_theta0(l, m, thetas):
    ct, st = np.cos(thetas), np.sin(thetas)
    Y = sph_harm_y(l, m, thetas, 0.0).real
    if l - 1 >= abs(m):
        Ym1 = sph_harm_y(l - 1, m, thetas, 0.0).real
        c_lm = np.sqrt((2 * l + 1.0) / (2 * l - 1.0) * (l * l - m * m))
        st_A = l * ct * Y - c_lm * Ym1
    else:
        st_A = l * ct * Y
    A = st_A / st
    norm_s = np.sqrt((l + 2.0) * (l + 1.0) * l * (l - 1.0))
    Gp = (-2.0 * (ct / st) * A + (2.0 * m * m / (st * st) - l * (l + 1.0)) * Y) / norm_s
    Gm = (-2.0 * (m / st) * A + (2.0 * m * ct / (st * st)) * Y) / norm_s
    return Gp + Gm, Gp - Gm


def map2alm_scalar(m_ring, nside, lmax):
    npix = 12 * nside * nside
    pix_area = 4.0 * np.pi / npix
    starts, nphis, thetas, phi0s = ring_layout(nside)
    nrings = len(starts)
    F = np.zeros((nrings, lmax + 1), dtype=np.complex128)
    ms = np.arange(lmax + 1)
    for r in range(nrings):
        s, n = starts[r], nphis[r]
        fft_full = np.fft.fft(m_ring[s:s + n].astype(np.float64))
        F[r, :] = fft_full[ms % n] * np.exp(-1j * ms * phi0s[r]) * pix_area
    alm = {}
    for m in range(0, lmax + 1):
        Fm = F[:, m]
        for l in range(m, lmax + 1):
            alm[(l, m)] = np.dot(sph_harm_y(l, m, thetas, 0.0).real, Fm)
    return alm


def alm2map_scalar(alm, nside, lmax):
    starts, nphis, thetas, phi0s = ring_layout(nside)
    nrings = len(starts)
    out = np.zeros(12 * nside * nside, dtype=np.float64)
    G = np.zeros((nrings, lmax + 1), dtype=np.complex128)
    for m in range(0, lmax + 1):
        col = np.zeros(nrings, dtype=np.complex128)
        for l in range(m, lmax + 1):
            a = alm.get((l, m), 0.0)
            if a != 0.0:
                col += a * sph_harm_y(l, m, thetas, 0.0).real
        G[:, m] = col * np.exp(1j * m * phi0s)
    for r in range(nrings):
        s, n = starts[r], nphis[r]
        spec = np.zeros(n, dtype=np.complex128)
        spec[0] += G[r, 0].real
        for m in range(1, lmax + 1):
            spec[m % n] += 2.0 * G[r, m]
        out[s:s + n] = (np.fft.ifft(spec) * n).real
    return out


def alm2map_pol(aE, aB, nside, lmax):
    starts, nphis, thetas, phi0s = ring_layout(nside)
    nrings = len(starts)
    Q_out = np.zeros(12 * nside * nside, dtype=np.float64)
    U_out = np.zeros(12 * nside * nside, dtype=np.float64)
    Gp_pos = np.zeros((nrings, lmax + 1), dtype=np.complex128)
    Gp_neg = np.zeros((nrings, lmax + 1), dtype=np.complex128)
    for m in range(0, lmax + 1):
        col_p = np.zeros(nrings, dtype=np.complex128)
        col_n = np.zeros(nrings, dtype=np.complex128)
        for l in range(max(2, m), lmax + 1):
            ae, ab = aE.get((l, m), 0.0), aB.get((l, m), 0.0)
            if ae != 0.0 or ab != 0.0:
                yp2, ym2 = spin2_ylm_theta0(l, m, thetas)
                ap2, am2 = -(ae + 1j * ab), -(ae - 1j * ab)
                col_p += ap2 * yp2
                if m > 0:
                    col_n += np.conj(am2) * ym2
        Gp_pos[:, m] = col_p * np.exp(1j * m * phi0s)
        if m > 0:
            Gp_neg[:, m] = col_n * np.exp(-1j * m * phi0s)
    for r in range(nrings):
        s, n = starts[r], nphis[r]
        spec = np.zeros(n, dtype=np.complex128)
        spec[0] += Gp_pos[r, 0]
        for m in range(1, lmax + 1):
            spec[m % n] += Gp_pos[r, m]
            spec[(-m) % n] += Gp_neg[r, m]
        qpiu = np.fft.ifft(spec) * n
        Q_out[s:s + n] = qpiu.real
        U_out[s:s + n] = qpiu.imag
    return Q_out, U_out


def map2alm_pol(Q_ring, U_ring, nside, lmax):
    npix = 12 * nside * nside
    pix_area = 4.0 * np.pi / npix
    starts, nphis, thetas, phi0s = ring_layout(nside)
    nrings = len(starts)
    Fp = np.zeros((nrings, lmax + 1), dtype=np.complex128)
    Fm = np.zeros((nrings, lmax + 1), dtype=np.complex128)
    ms = np.arange(lmax + 1)
    for r in range(nrings):
        s, n = starts[r], nphis[r]
        q = Q_ring[s:s + n].astype(np.float64)
        u = U_ring[s:s + n].astype(np.float64)
        phase = np.exp(-1j * ms * phi0s[r]) * pix_area
        Fp[r, :] = np.fft.fft(q + 1j * u)[ms % n] * phase
        Fm[r, :] = np.fft.fft(q - 1j * u)[ms % n] * phase
    aE, aB = {}, {}
    for m in range(0, lmax + 1):
        for l in range(max(2, m), lmax + 1):
            yp2, ym2 = spin2_ylm_theta0(l, m, thetas)
            ap2 = np.dot(yp2, Fp[:, m])
            am2 = np.dot(ym2, Fm[:, m])
            aE[(l, m)] = -0.5 * (ap2 + am2)
            aB[(l, m)] = 0.5j * (ap2 - am2)
    return aE, aB


def ring2ang(nside, ipix):
    ipix = np.asarray(ipix, dtype=np.int64)
    npix = 12 * nside * nside
    ncap = 2 * nside * (nside - 1)
    theta = np.empty(ipix.shape, dtype=np.float64)
    phi = np.empty(ipix.shape, dtype=np.float64)
    m_n = ipix < ncap
    if np.any(m_n):
        p = ipix[m_n]
        ph = 0.5 * (p + 1)
        iring = np.floor(np.sqrt(ph - np.sqrt(np.floor(ph)))).astype(np.int64) + 1
        iphi = (p + 1) - 2 * iring * (iring - 1)
        theta[m_n] = np.arccos(np.clip(1.0 - (iring * iring) / (3.0 * nside * nside), -1.0, 1.0))
        phi[m_n] = (iphi - 0.5) * np.pi / (2.0 * iring)
    m_e = (~m_n) & (ipix < npix - ncap)
    if np.any(m_e):
        p = ipix[m_e] - ncap
        iring = (p // (4 * nside)) + nside
        iphi = (p % (4 * nside)) + 1
        fodd = 0.5 * (1 + ((iring + nside) & 1))
        theta[m_e] = np.arccos(np.clip((2 * nside - iring) / (1.5 * nside), -1.0, 1.0))
        phi[m_e] = (iphi - fodd) * np.pi / (2.0 * nside)
    m_s = ipix >= npix - ncap
    if np.any(m_s):
        p = npix - ipix[m_s]
        ph = 0.5 * p
        iring = np.floor(np.sqrt(ph - np.sqrt(np.floor(ph)))).astype(np.int64) + 1
        iphi = 4 * iring + 1 - (p - 2 * iring * (iring - 1))
        theta[m_s] = np.arccos(np.clip(-1.0 + (iring * iring) / (3.0 * nside * nside), -1.0, 1.0))
        phi[m_s] = (iphi - 0.5) * np.pi / (2.0 * iring)
    return theta, phi


def L_mats(l):
    dim = 2 * l + 1
    Lz = np.diag(np.arange(-l, l + 1, dtype=np.float64)).astype(np.complex128)
    Lp = np.zeros((dim, dim), dtype=np.complex128)
    for k in range(dim - 1):
        m = -l + k
        Lp[k + 1, k] = np.sqrt((l - m) * (l + m + 1.0))
    Lm = Lp.T.conj()
    return [0.5 * (Lp + Lm), -0.5j * (Lp - Lm), Lz]


def rot_alm_to_z(v, l, n_hat):
    alpha = np.arctan2(n_hat[1], n_hat[0])
    beta = np.arccos(np.clip(n_hat[2], -1.0, 1.0))
    _, Ly, Lz = L_mats(l)
    return expm(+1j * beta * Ly) @ expm(+1j * alpha * Lz) @ v


# Spectral basis functions in thermodynamic dT_CMB units for raw multi-frequency tests
def g_cmb_to_rj(nu_ghz):
    x = H_OVER_K_GHZ * nu_ghz / T_CMB_K
    return (np.expm1(x) ** 2) / (x ** 2 * np.exp(x))


def f_tsz_norm143(nu_ghz):
    x = H_OVER_K_GHZ * nu_ghz / T_CMB_K
    g = x / np.tanh(0.5 * x) - 4.0
    x143 = H_OVER_K_GHZ * 143.0 / T_CMB_K
    g143 = x143 / np.tanh(0.5 * x143) - 4.0
    return g / g143


def f_powerlaw_rj(nu_ghz, beta, nu_ref=28.4):
    v = g_cmb_to_rj(nu_ghz) * (nu_ghz / nu_ref) ** beta
    return v / v[0]


def f_mbb_dust(nu_ghz, beta_d=1.55, Td=19.6):
    xd = H_OVER_K_GHZ * nu_ghz / Td
    v = g_cmb_to_rj(nu_ghz) * (nu_ghz / 353.0) ** (beta_d + 1.0) / np.expm1(xd)
    return v / v[-1]


def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-000125 OFFLINE VERIFICATION SUITE (REVISED)")
    print("=" * 78)

    # =========================================================================
    # MODULE 0: PROVENANCE & MATHEMATICAL SELF-CHECKS (m=0, SHT, dI2, Q_r sign)
    # =========================================================================
    print("\n[MODULE 0] Provenance, Exact Kernel Quadrature, & m=0 / Spin-2 SHT Self-Checks")
    prov_path = os.path.join(HERE, "DATA_PROVENANCE.json")
    cl_path = os.path.join(HERE, "planck2018_theory_cl.txt")
    npz_path = os.path.join(HERE, "planck_wmap_pc125_data.npz")
    ext_path = os.path.join(HERE, "extract_all_maps.py")
    assert os.path.exists(ext_path), "Missing reproducible extraction script extract_all_maps.py!"
    with open(prov_path, "r") as f:
        prov = json.load(f)
    assert sha256_file(cl_path) == prov["theory_cl"]["sha256"], "Theory Cl SHA-256 mismatch!"
    assert sha256_file(npz_path) == prov["extracted_bundle"]["sha256"], "Data bundle SHA-256 mismatch!"
    assert len(prov["maps"]) == 26, f"Expected 26 source FITS maps in provenance, got {len(prov['maps'])}"
    print(f"  [PASS] SHA-256 verified for theory Cl ({prov['theory_cl']['sha256'][:12]}...) "
          f"and data bundle ({prov['extracted_bundle']['sha256'][:12]}..., {len(prov['maps'])} source FITS maps, extract_all_maps.py present).")

    # Check exact binned associated Legendre integral dI2 vs 64-point Gauss-Legendre quadrature of P_l^2(x)
    lmax = 600
    theta60 = np.arange(0.0, 61.0, 1.0)
    dI2_60 = build_dI2(lmax, theta60)
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    max_dI2_err = 0.0
    for l_chk in [2, 5, 15, 50, 150, 400]:
        for ib in [0, 10, 35, 59]:
            mu_hi, mu_lo = np.cos(np.deg2rad(theta60[ib])), np.cos(np.deg2rad(theta60[ib + 1]))
            x_q = 0.5 * (mu_hi + mu_lo) + 0.5 * (mu_hi - mu_lo) * gl_x
            th_q = np.arccos(x_q)
            yl2 = sph_harm_y(l_chk, 2, th_q, 0.0).real
            num_val = 0.5 * np.dot(gl_w, yl2)
            ana_val = dI2_60[l_chk - 2, ib]
            max_dI2_err = max(max_dI2_err, abs(num_val - ana_val))
    assert max_dI2_err < 1e-12, f"dI2 quadrature check failed: {max_dI2_err}"
    print(f"  [PASS] Exact dI2(l, theta) vs 64-pt Gauss-Legendre (l=2..400): max abs err = {max_dI2_err:.3e}")

    # Check scalar & spin-2 SHT (3-iter) with explicit m=0 vs m!=0 variance & Parseval verification
    rng0 = np.random.default_rng(20260125)
    ns_chk = 32
    aT_in, aE_in, aB_in = {}, {}, {}
    for l in range(2, 11):
        aT_in[(l, 0)] = float(rng0.standard_normal())
        aE_in[(l, 0)] = float(rng0.standard_normal())
        aB_in[(l, 0)] = float(rng0.standard_normal())
        for m in range(1, l + 1):
            aT_in[(l, m)] = (rng0.standard_normal() + 1j * rng0.standard_normal()) / np.sqrt(2.0)
            aE_in[(l, m)] = (rng0.standard_normal() + 1j * rng0.standard_normal()) / np.sqrt(2.0)
            aB_in[(l, m)] = (rng0.standard_normal() + 1j * rng0.standard_normal()) / np.sqrt(2.0)
    T_syn = alm2map_scalar(aT_in, ns_chk, 10)
    aT_out = map2alm_scalar(T_syn, ns_chk, 10)
    for _ in range(3):
        res = T_syn - alm2map_scalar(aT_out, ns_chk, 10)
        dT = map2alm_scalar(res, ns_chk, 10)
        for k in aT_out:
            aT_out[k] += dT[k]
    err_T_m0 = max(abs(aT_in[(l, 0)] - aT_out[(l, 0)]) for l in range(2, 11))
    err_T_mp = max(abs(aT_in[(l, m)] - aT_out[(l, m)]) for l in range(2, 11) for m in range(1, l + 1))

    Q_syn, U_syn = alm2map_pol(aE_in, aB_in, ns_chk, 10)
    aE_out, aB_out = map2alm_pol(Q_syn, U_syn, ns_chk, 10)
    for _ in range(3):
        Qr, Ur = alm2map_pol(aE_out, aB_out, ns_chk, 10)
        dE, dB = map2alm_pol(Q_syn - Qr, U_syn - Ur, ns_chk, 10)
        for k in aE_out:
            aE_out[k] += dE[k]
            aB_out[k] += dB[k]
    err_E_m0 = max(abs(aE_in[(l, 0)] - aE_out[(l, 0)]) for l in range(2, 11))
    err_E_mp = max(abs(aE_in[(l, m)] - aE_out[(l, m)]) for l in range(2, 11) for m in range(1, l + 1))
    err_B_all = max(abs(aB_in[k] - aB_out[k]) for k in aB_in)
    assert err_T_m0 < 1e-10 and err_T_mp < 1e-10 and err_E_m0 < 1e-10 and err_E_mp < 1e-10 and err_B_all < 1e-10

    var_pix = float(np.mean(T_syn ** 2))
    var_harm = sum((abs(aT_in[(l, 0)]) ** 2 + 2.0 * sum(abs(aT_in[(l, m)]) ** 2 for m in range(1, l + 1)))
                   for l in range(2, 11)) / (4.0 * np.pi)
    assert abs(var_pix - var_harm) / var_harm < 2e-4
    print(f"  [PASS] 3-iter SHT round-trip (m=0 & m>0): err_T=({err_T_m0:.2e},{err_T_mp:.2e}), "
          f"err_E=({err_E_m0:.2e},{err_E_mp:.2e}), err_B={err_B_all:.2e}; Parseval rel err={abs(var_pix - var_harm) / var_harm:.2e}")

    # Off-pole spin-2 Q_r/U_r sign check at Cold Spot (209, -57) for rotated pure zonal E-mode a^E_{20}=+1
    th0, ph0 = np.deg2rad(90.0 - (-57.0)), np.deg2rad(209.0)
    aE_cs = {(2, m): np.sqrt(4.0 * np.pi / 5.0) * np.conj(sph_harm_y(2, m, th0, ph0)) for m in range(3)}
    Q_cs_t, U_cs_t = alm2map_pol(aE_cs, {}, 64, 4)
    th64, ph64 = ring2ang(64, np.arange(12 * 64 * 64))
    n0x, n0y, n0z = np.sin(th0) * np.cos(ph0), np.sin(th0) * np.sin(ph0), np.cos(th0)
    nx, ny, nz = np.sin(th64) * np.cos(ph64), np.sin(th64) * np.sin(ph64), np.cos(th64)
    d_deg = np.rad2deg(np.arccos(np.clip(nx * n0x + ny * n0y + nz * n0z, -1.0, 1.0)))
    sel_ring = (d_deg >= 10.0) & (d_deg < 20.0)
    g_th = n0x * np.cos(th64[sel_ring]) * np.cos(ph64[sel_ring]) + n0y * np.cos(th64[sel_ring]) * np.sin(ph64[sel_ring]) - n0z * np.sin(th64[sel_ring])
    g_ph = -n0x * np.sin(ph64[sel_ring]) + n0y * np.cos(ph64[sel_ring])
    gn2 = g_th ** 2 + g_ph ** 2
    c2, s2 = (g_th ** 2 - g_ph ** 2) / gn2, (2.0 * g_th * g_ph) / gn2
    Qr_chk = float(np.mean(Q_cs_t[sel_ring] * c2 + U_cs_t[sel_ring] * s2))
    Ur_chk = float(np.mean(-Q_cs_t[sel_ring] * s2 + U_cs_t[sel_ring] * c2))
    mu_a, mu_b = np.cos(np.deg2rad(10.0)), np.cos(np.deg2rad(20.0))
    exact_Qr_C1 = -np.sqrt(15.0 / (32.0 * np.pi)) * (1.0 - (mu_a ** 2 + mu_a * mu_b + mu_b ** 2) / 3.0)
    assert abs(Qr_chk - exact_Qr_C1) / abs(exact_Qr_C1) < 0.01 and abs(Ur_chk) < 1e-16
    print(f"  [PASS] Off-pole (209,-57) COSMO Q_r sign check: Qr={Qr_chk:+.6f} vs Eq.(C.1) {exact_Qr_C1:+.6f}, Ur={Ur_chk:+.2e}")

    # =========================================================================
    # Load Planck 2018 theory Cls and extracted real-data bundle
    # =========================================================================
    cl_raw = np.loadtxt(cl_path)
    ell_all = cl_raw[:, 0].astype(int)
    fac_all = ell_all * (ell_all + 1.0) / (2.0 * np.pi)
    CTT_all = cl_raw[:, 1] / fac_all
    CTE_all = cl_raw[:, 2] / fac_all
    CEE_all = cl_raw[:, 3] / fac_all
    CBB_all = cl_raw[:, 4] / fac_all

    d = np.load(npz_path, allow_pickle=False)
    ells = np.arange(2, lmax + 1)
    idx = ells - 2
    ctt, cte, cee, cbb = CTT_all[idx], CTE_all[idx], CEE_all[idx], CBB_all[idx]
    rl = cte / np.sqrt(ctt * cee)
    cee_cond = cee * (1.0 - rl ** 2)

    dI0_180 = build_dI0_int(lmax, d["edges_180"])
    sig5 = np.deg2rad(5.0 / 60.0) / np.sqrt(8.0 * np.log(2.0))
    sig30 = np.deg2rad(30.0 / 60.0) / np.sqrt(8.0 * np.log(2.0))
    b5 = np.exp(-0.5 * ells * (ells + 1) * sig5 ** 2)
    b30 = np.exp(-0.5 * ells * (ells + 1) * sig30 ** 2)
    s_pix512 = np.sqrt(4.0 * np.pi / (12 * 512 * 512))
    p512 = np.exp(-ells * (ells + 1) * (s_pix512 ** 2) / 24.0)
    b_map = b5 * p512

    # =========================================================================
    # MODULE 1: EXACT PROOF & REAL-SKY AUDIT OF LITEBIRD JCAP 2026 SEC. 9 CONFOUND
    # =========================================================================
    print("\n" + "=" * 78)
    print("[MODULE 1] Exact Proof & Real-Sky Audit of LiteBIRD JCAP 2026 Sec. 9 Confound")
    print("=" * 78)
    C_cond_LB = (dI2_60.T * (b30 ** 2 * cee_cond)) @ dI2_60
    C_intr_LB = (dI2_60.T * (b30 ** 2 * cee)) @ dI2_60
    Sigma_q_LB = C_intr_LB - C_cond_LB

    M_rand = np.linalg.solve(C_cond_LB, Sigma_q_LB)
    E_snr2_rand = float(np.trace(M_rand))
    Var_snr2_rand = float(2.0 * np.trace(M_rand @ M_rand))
    print(f"  Random non-anomalous sky point (FWHM=30', 60x1 deg rings, 0-60 deg):")
    print(f"    Exact E[SNR^2_rand] = {E_snr2_rand:.4f} +/- {np.sqrt(Var_snr2_rand):.4f}  ->  sqrt(E) = {np.sqrt(E_snr2_rand):.4f}")

    rng1 = np.random.default_rng(42)
    L_q = np.linalg.cholesky(Sigma_q_LB + 1e-30 * np.eye(60))
    Q_mc = L_q @ rng1.standard_normal((60, 20000))
    Cinv_Q = np.linalg.solve(C_cond_LB, Q_mc)
    den_mc = np.sum(Q_mc * Cinv_Q, axis=0)
    num_un_mc = np.sum(Cinv_Q * (C_intr_LB @ Cinv_Q), axis=0)
    sc_mc = 1.0 / np.sqrt(den_mc)
    su_mc = np.sqrt(num_un_mc) / den_mc
    rat_mc = su_mc / sc_mc
    snr_mc = np.sqrt(den_mc)
    assert abs(np.mean(den_mc) - E_snr2_rand) / E_snr2_rand < 0.01
    print(f"    20,000-sky MC: median SNR={np.median(snr_mc):.4f} (16-84% [{np.percentile(snr_mc, 16):.4f}, {np.percentile(snr_mc, 84):.4f}])")
    print(f"    20,000-sky MC: median sigma_con={np.median(sc_mc):.4f}, sigma_uncon={np.median(su_mc):.4f}, ratio={np.median(rat_mc):.4f} (16-84% [{np.percentile(rat_mc, 16):.4f}, {np.percentile(rat_mc, 84):.4f}])")
    print(f"    Compare LiteBIRD Table 2 verbatim: Peak 5 (4.76, 0.21, 0.26, ratio 1.238); Peak 4 (4.10, 0.24, 0.30, ratio 1.250)")

    print("  Exact multipole decomposition of E[SNR^2_rand]:")
    band_fracs = {}
    for l1, l2 in [(2, 20), (21, 40), (41, 80), (81, 150), (151, 300), (301, 600), (2, 40), (41, 600)]:
        m = (ells >= l1) & (ells <= l2)
        Sb = (dI2_60[m].T * (b30[m] ** 2 * (cte[m] ** 2 / ctt[m]))) @ dI2_60[m]
        val = float(np.trace(np.linalg.solve(C_cond_LB, Sb)))
        band_fracs[(l1, l2)] = (val, 100.0 * val / E_snr2_rand)
        print(f"    ell in [{l1:3d},{l2:3d}]: E[SNR^2] = {val:7.4f} ({100.0 * val / E_snr2_rand:5.1f}%)")
    assert abs(band_fracs[(2, 40)][0] + band_fracs[(41, 600)][0] - E_snr2_rand) < 1e-10

    e_in15 = float(np.trace(np.linalg.solve(C_cond_LB[:15, :15], Sigma_q_LB[:15, :15])))
    e_out15 = float(np.trace(np.linalg.solve(C_cond_LB[15:, 15:], Sigma_q_LB[15:, 15:])))
    print("  Exact radial decomposition of E[SNR^2_rand]:")
    print(f"    theta in [ 0, 15] deg: E[SNR^2]={e_in15:7.4f} (sqrt={np.sqrt(e_in15):.4f}, {100 * e_in15 / E_snr2_rand:5.1f}%)")
    print(f"    theta in [15, 60] deg: E[SNR^2]={e_out15:7.4f} (sqrt={np.sqrt(e_out15):.4f}, {100 * e_out15 / E_snr2_rand:5.1f}%)")

    print("  Ring-width dependence (FWHM=30' * p512) on literal PR3 SMICA I_STOKES_INP:")
    for dth in [1.0, 2.0, 3.0]:
        dI2_w = build_dI2(lmax, np.arange(0.0, 60.1, dth))
        Cc_w = (dI2_w.T * ((b30 * p512) ** 2 * cee_cond)) @ dI2_w
        Sq_w = (dI2_w.T * ((b30 * p512) ** 2 * (cte ** 2 / ctt))) @ dI2_w
        snrs_p = []
        for ic in [0, 1]:
            aT_w = 2.0 * np.pi * (dI0_180 @ d["g1_T180"][0, ic].astype(np.float64)) / b_map
            qw = -(b30 * p512 * (cte / ctt) * aT_w) @ dI2_w
            snrs_p.append(float(np.sqrt(qw @ np.linalg.solve(Cc_w, qw))))
        r_snr = float(np.sqrt(np.trace(np.linalg.solve(Cc_w, Sq_w))))
        print(f"    dtheta={dth:.0f} deg: Peak5={snrs_p[0]:.3f}, Peak4={snrs_p[1]:.3f}, RandomSky={r_snr:.3f}")

    print("  Literal PR3 SMICA I_STOKES_INP exact scale/radial breakdown (FWHM=30', 1 deg rings):")
    aT_inp_peaks = {}
    for ic, nm, lb_s in [(0, "Peak 5 (CS: 209,-57)", 4.76), (1, "Peak 4 (176,-52)", 4.10)]:
        aT_dc = 2.0 * np.pi * (dI0_180 @ d["g1_T180"][0, ic].astype(np.float64)) / b5
        aT_inp_peaks[ic] = aT_dc
        q_f = -(b30 * (cte / ctt) * aT_dc) @ dI2_60
        q_l = -(b30 * (cte / ctt) * aT_dc * (ells <= 40)) @ dI2_60
        q_h = -(b30 * (cte / ctt) * aT_dc * (ells > 40)) @ dI2_60
        wf = np.linalg.solve(C_cond_LB, q_f)
        s2_f = float(q_f @ wf)
        s2_l = float(q_l @ np.linalg.solve(C_cond_LB, q_l))
        s2_h = float(q_h @ np.linalg.solve(C_cond_LB, q_h))
        s2_i = float(q_f[:15] @ np.linalg.solve(C_cond_LB[:15, :15], q_f[:15]))
        s2_o = float(q_f[15:] @ np.linalg.solve(C_cond_LB[15:, 15:], q_f[15:]))
        sc = 1.0 / np.sqrt(s2_f)
        su = float(np.sqrt(wf @ C_intr_LB @ wf)) / s2_f
        f_ring = d["g1_N60_mp"][ic] / np.maximum(d["g1_N60_full"][ic], 1)
        S_m = np.diag(1.0 / np.sqrt(np.maximum(f_ring, 0.1)))
        Cm_c = S_m @ C_cond_LB @ S_m
        s2_m = float(q_f @ np.linalg.solve(Cm_c, q_f))
        print(f"    {nm}: full-sky SNR={np.sqrt(s2_f):.3f} (sig_con={sc:.4f}, sig_uncon={su:.4f}, ratio={su / sc:.3f}); "
              f"f_ring-masked SNR={np.sqrt(s2_m):.3f} (LB Table 2: {lb_s:.2f})")
        print(f"      ell<=40: {np.sqrt(s2_l):.3f} ({100 * s2_l / s2_f:4.1f}%) | ell>40: {np.sqrt(s2_h):.3f} ({100 * s2_h / s2_f:4.1f}%) | "
              f"0-15d: {np.sqrt(s2_i):.3f} ({100 * s2_i / s2_f:4.1f}%) | 15-60d: {np.sqrt(s2_o):.3f} ({100 * s2_o / s2_f:4.1f}%)")

    a99_uncon = norm.ppf(0.99) * 0.26
    pow_99_gauss = float(norm.sf((a99_uncon - 1.01) / 0.21))
    pow_99_m100 = float(norm.sf((a99_uncon - 1.00) / 0.21))
    print(f"  Table 2/3 Gaussian cross-check (vs #9990 review): A_99(sig=0.26)={a99_uncon:.4f} -> "
          f"power={100 * pow_99_gauss:.2f}% (mean 1.01) / {100 * pow_99_m100:.2f}% (mean 1.00); "
          f"Table 3 at A=0.615: 1-alpha=97.5% vs Sec 10's misquoted 1-beta=99.2%.")

    # =========================================================================
    # MODULE 2: OPTIMAL CONDITIONAL-RESIDUAL Delta E & PHYSICAL COLD SPOT MODELS
    # =========================================================================
    print("\n" + "=" * 78)
    print("[MODULE 2] Optimal Delta E = E - (C_TE/C_TT)T Ceilings & Real-SMICA H1 Failure")
    print("=" * 78)
    mu_gl, w_gl = np.polynomial.legendre.leggauss(2000)
    th_gl = np.arccos(mu_gl)
    P_gl = np.array([eval_legendre(l, mu_gl) for l in ells])

    def prof2al0(fn):
        return np.sqrt(np.pi * (2 * ells + 1)) * (P_gl @ (w_gl * fn(th_gl)))

    def tex_prof(th, eps, thT_deg):
        A = eps * T_CMB_UK
        thT = np.deg2rad(thT_deg)
        ths = 0.5 * np.sqrt(3.0) * thT
        u = th / thT
        return np.where(th <= ths, -A / np.sqrt(1.0 + 4.0 * u ** 2), -0.5 * A * np.exp(0.375 - 0.5 * u ** 2))

    def comp_void_prof(th, T0_uK, R_deg):
        x2 = (th / np.deg2rad(R_deg)) ** 2
        return T0_uK * (1.0 - 0.5 * x2) * np.exp(-0.5 * x2)

    def gauss_fg_prof(th, T0_uK, R_deg):
        return T0_uK * np.exp(-0.5 * (th / np.deg2rad(R_deg)) ** 2)

    R5 = np.deg2rad(5.0)
    wR = np.exp(-0.5 * ells * (ells + 1) * R5 ** 2)
    ll1 = ells * (ells + 1.0)
    s_nu2 = float(np.sum((2 * ells + 1) / (4.0 * np.pi) * wR ** 2 * ctt))
    s_kap2 = float(np.sum((2 * ells + 1) / (4.0 * np.pi) * ll1 ** 2 * wR ** 2 * ctt))
    s_eta2 = float(np.sum((2 * ells + 1) / (4.0 * np.pi) * ll1 * wR ** 2 * ctt))
    rho_nk = s_eta2 / np.sqrt(s_nu2 * s_kap2)
    bnu_s, bkap_s = np.linalg.solve([[1.0, rho_nk], [rho_nk, 1.0]], [-1.45, -4.26])
    al0_nukap = np.sqrt((2 * ells + 1) / (4.0 * np.pi)) * (bnu_s / np.sqrt(s_nu2) + (bkap_s / np.sqrt(s_kap2)) * ll1) * wR * ctt

    cs_models = [
        ("Texture Cruz+07 (eps=7.7e-5, th=5.1d)",      prof2al0(lambda th: tex_prof(th, 7.7e-5, 5.1))),
        ("Texture FO+25 BF (eps=6.25e-5, th=4.1d)",    prof2al0(lambda th: tex_prof(th, 6.25e-5, 4.1))),
        ("Texture FO+25 2sig (eps=9.75e-5, th=4.1d)",  prof2al0(lambda th: tex_prof(th, 9.75e-5, 4.1))),
        ("Comp. Void sat. (T0=-150 uK, R=5.0d)",       prof2al0(lambda th: comp_void_prof(th, -150.0, 5.0))),
        ("DES Y3 Eridanus Void (T0=-20.1 uK, R=6.0d)", prof2al0(lambda th: comp_void_prof(th, -20.1, 6.0))),
        ("Lambas+24 FG Gauss (T0=-150 uK, R=5.0d)",    prof2al0(lambda th: gauss_fg_prof(th, -150.0, 5.0))),
        ("Empirical (nu=-1.45, kap=-4.26, R=5d)",      al0_nukap),
    ]

    q_obs_cs = -(b30 * (cte / ctt) * aT_inp_peaks[0]) @ dI2_60
    w_obs_cs = np.linalg.solve(C_cond_LB, q_obs_cs)
    snr2_obs_cs = float(q_obs_cs @ w_obs_cs)
    sig_obs_cs = 1.0 / np.sqrt(snr2_obs_cs)

    L_cLB = np.linalg.cholesky(C_cond_LB + 1e-30 * np.eye(60))
    Z_mc = L_cLB @ rng1.standard_normal((60, 20000))
    A_noise_mc = (w_obs_cs @ Z_mc) / snr2_obs_cs

    print(f"  {'Model':42s} | {'T(0)':>7s} | {'NP S2':>6s} | {'NP 60d':>6s} | {'Unc E':>6s} | {'Gain':>6s} | {'P_rej99':>7s} | {'LB E[A|H1]':>10s} | {'LB FalseRej':>11s}")
    for nm, al0 in cs_models:
        T0_c = float(np.sum(np.sqrt((2 * ells + 1) / (4.0 * np.pi)) * al0))
        sig2 = (cte / ctt) ** 2 * al0 ** 2
        snr_s2 = float(np.sqrt(np.sum(sig2 / cee_cond)))
        snr_un = float(np.sqrt(np.sum(sig2 / cee)))
        q60 = -(b30 * (cte / ctt) * al0) @ dI2_60
        snr_60 = float(np.sqrt(q60 @ np.linalg.solve(C_cond_LB, q60)))
        assert snr_60 / snr_s2 > 0.994
        pow_99_opt = float(norm.sf(norm.ppf(0.99) - snr_s2))
        E_A_H1 = 1.0 - float(q60 @ w_obs_cs) / snr2_obs_cs
        z_H1 = E_A_H1 / sig_obs_cs
        p_fr_ana = float(norm.sf(3.0 - z_H1))
        p_fr_mc = float(np.mean((E_A_H1 + A_noise_mc) / sig_obs_cs > 3.0))
        assert abs(p_fr_ana - p_fr_mc) < 0.012
        print(f"  {nm:42s} | {T0_c:+7.1f} | {snr_s2:6.3f} | {snr_60:6.3f} | {snr_un:6.3f} | {100 * (snr_s2 / snr_un - 1):+5.1f}% | {100 * pow_99_opt:6.1f}% | {E_A_H1:10.3f} | {100 * p_fr_ana:5.1f}% (MC {100 * p_fr_mc:4.1f}%)")

    # =========================================================================
    # MODULE 3: REAL-DATA PLANCK PR3 & PR4 EMPIRICAL NOISE, CALIBRATION, & TESTS
    # =========================================================================
    print("\n" + "=" * 78)
    print("[MODULE 3] Real-Data Planck PR3 & PR4 (NPIPE) Noise, Calibration, & Cold Spot Tests")
    print("=" * 78)
    ens_Ur_full = d["ens_Ur_full"].astype(np.float64)
    ens_Qr_hm = d["ens_Qr_hm"].astype(np.float64)
    ens_Ur_hm = d["ens_Ur_hm"].astype(np.float64)
    full_labels = [str(x) for x in d["ens_full_labels"]]
    C_bb_60 = (dI2_60.T * (b_map ** 2 * cbb)) @ dI2_60

    def sample_cov(X):
        Xc = X - np.mean(X, axis=0, keepdims=True)
        return (Xc.T @ Xc) / (X.shape[0] - 1)

    def fit_noise_spectrum(C_emp):
        C_tgt = C_emp - C_bb_60
        diag_tgt = np.diag(C_tgt)
        W = np.zeros((6, 60))
        for k in range(6):
            W[k, 10 * k:10 * (k + 1)] = 0.1
        band_tgt = np.diag(W @ C_tgt @ W.T)
        mean30_tgt = float(np.mean(C_tgt[:30, :30]))

        def loss(p):
            sw, lk, al = np.exp(p[0]), np.exp(p[1]), np.clip(p[2], 0.5, 4.0)
            nw = (sw * np.pi / 10800.0) ** 2
            nl = nw * (1.0 + (lk / ells) ** al)
            Cm = (dI2_60.T * (b_map ** 2 * nl)) @ dI2_60
            r1 = np.mean(((np.diag(Cm) - diag_tgt) / diag_tgt) ** 2)
            r2 = np.mean(((np.diag(W @ Cm @ W.T) - band_tgt) / band_tgt) ** 2)
            r3 = ((np.mean(Cm[:30, :30]) - mean30_tgt) / max(abs(mean30_tgt), 1e-6)) ** 2
            return r1 + 2.0 * r2 + 2.0 * r3

        res = minimize(loss, [np.log(55.0), np.log(20.0), 2.0], method="Nelder-Mead", options={"maxiter": 2000})
        sw, lk, al = np.exp(res.x[0]), np.exp(res.x[1]), np.clip(res.x[2], 0.5, 4.0)
        nw = (sw * np.pi / 10800.0) ** 2
        nl = nw * (1.0 + (lk / ells) ** al)
        Cm = (dI2_60.T * (b_map ** 2 * nl)) @ dI2_60
        return sw, lk, al, nl, Cm

    noise_models = {}
    print("  Empirical 198-center (|b|>=42 deg) noise model fits (N_l = N_w [1 + (l_k/l)^alpha]):")
    print(f"  {'Map':14s} | {'sig_w(uK\')':>9s} | {'l_knee':>6s} | {'alpha':>5s} | {'Emp[0-15]':>9s} | {'Mod[0-15]':>9s} | {'Emp_m30':>7s} | {'Mod_m30':>7s}")
    for i, lbl in enumerate(full_labels):
        Ce = sample_cov(ens_Ur_full[i])
        sw, lk, al, nl, Cm = fit_noise_spectrum(Ce)
        noise_models[lbl] = (sw, lk, al, nl, Cm, Ce)
        print(f"  {lbl:14s} | {sw:9.2f} | {lk:6.2f} | {al:5.2f} | "
              f"{np.sqrt(np.mean(np.diag(Ce)[:15])):9.4f} | {np.sqrt(np.mean(np.diag(Cm + C_bb_60)[:15])):9.4f} | "
              f"{np.sqrt(np.mean(Ce[:30, :30])):7.4f} | {np.sqrt(np.mean((Cm + C_bb_60)[:30, :30])):7.4f}")

    hm_labels = [str(x) for x in d["ens_hm_labels"]]
    print("  Half-mission (hm1-hm2) vs full-map U_r 198-center RMS cross-check:")
    for ih, hl in enumerate(hm_labels):
        fi = 0 if "smica" in hl else 1
        Cq_h = sample_cov(ens_Qr_hm[ih])
        Cu_h = sample_cov(ens_Ur_hm[ih])
        Cu_f = noise_models[full_labels[fi]][5]
        q15, q30, q60 = np.sqrt(np.mean(np.diag(Cq_h)[:15])), np.sqrt(np.mean(Cq_h[:30, :30])), np.sqrt(np.mean(np.diag(Cq_h)[30:]))
        u15, u30, u60 = np.sqrt(np.mean(np.diag(Cu_h)[:15])), np.sqrt(np.mean(Cu_h[:30, :30])), np.sqrt(np.mean(np.diag(Cu_h)[30:]))
        f15, f30, f60 = np.sqrt(np.mean(np.diag(Cu_f)[:15])), np.sqrt(np.mean(Cu_f[:30, :30])), np.sqrt(np.mean(np.diag(Cu_f)[30:]))
        assert abs(q15 / u15 - 1.0) < 0.05 and abs(u15 / f15 - 1.0) < 0.05
        print(f"    {full_labels[fi]:12s}: [0-15d] Q_hm={q15:.4f} U_hm={u15:.4f} U_full={f15:.4f} | "
              f"m30: U_hm={u30:.4f} vs U_full={f30:.4f} | [30-60d] U_hm={u60:.4f} vs U_full={f60:.4f} (+{100 * (f60 / u60 - 1):.1f}% PR3 sys)")

    m30_sv3 = np.sqrt(np.mean(noise_models["sevem_R3"][5][:30, :30]))
    m30_sv4 = np.sqrt(np.mean(noise_models["sevem_R4"][5][:30, :30]))
    r3060_sv3 = np.sqrt(np.mean(np.diag(noise_models["sevem_R3"][5])[30:]))
    r3060_sv4 = np.sqrt(np.mean(np.diag(noise_models["sevem_R4"][5])[30:]))
    print(f"  PR4/PR3 SEVEM large-scale U_r RMS ratio: mean[0-30d]={m30_sv4 / m30_sv3:.3f} (-{100 * (1 - m30_sv4 / m30_sv3):.1f}%), "
          f"ring[30-60d]={r3060_sv4 / r3060_sv3:.3f} (-{100 * (1 - r3060_sv4 / r3060_sv3):.1f}%)")

    C_intr_map = (dI2_60.T * (b_map ** 2 * cee)) @ dI2_60
    C_cond_map = (dI2_60.T * (b_map ** 2 * cee_cond)) @ dI2_60
    print("\n  [3A] Real-Data Confirmation of LiteBIRD Sec. 9 Full-T Realization Confound (All 5 Planck Pol Maps):")
    for i, lbl in enumerate(full_labels):
        _, _, _, _, C_n, _ = noise_models[lbl]
        C_tot = C_cond_map + C_n
        zr_f, zr_h, zr_l, zr_o, zr_i, zr_u = [], [], [], [], [], []
        p5_out, p4_out = None, None
        for ic in range(32):
            aT_c = 2.0 * np.pi * (dI0_180 @ d["g1_T180"][0, ic].astype(np.float64))
            qf = -((cte / ctt) * aT_c) @ dI2_60
            qh = -(((cte / ctt) * aT_c) * (ells > 40)) @ dI2_60
            ql = -(((cte / ctt) * aT_c) * (ells <= 40)) @ dI2_60
            Qr_c, Ur_c = d["g1_Qr60"][i, ic].astype(np.float64), d["g1_Ur60"][i, ic].astype(np.float64)

            def fz(q, Qv, Uv, C):
                w = np.linalg.solve(C, q)
                den = float(q @ w)
                return float(Qv @ w) / den, 1.0 / np.sqrt(den), float(Qv @ w) / np.sqrt(den), float(Uv @ w) / np.sqrt(den)

            af, sf, zf, zu = fz(qf, Qr_c, Ur_c, C_tot)
            _, _, zh, _ = fz(qh, Qr_c, Ur_c, C_tot)
            _, _, zl, _ = fz(ql, Qr_c, Ur_c, C_tot)
            _, _, zo, _ = fz(qf[15:], Qr_c[15:], Ur_c[15:], C_tot[15:, 15:])
            _, _, zi, _ = fz(qf[:15], Qr_c[:15], Ur_c[:15], C_tot[:15, :15])
            if ic == 0:
                p5_out = (af, sf, zf, zh, zl, zo, zi, zu)
            elif ic == 1:
                p4_out = (af, sf, zf, zh, zl, zo, zi, zu)
            else:
                zr_f.append(zf); zr_h.append(zh); zr_l.append(zl); zr_o.append(zo); zr_i.append(zi); zr_u.append(zu)
        assert p5_out[2] > 3.4 and p5_out[3] > 3.3 and p5_out[5] > 3.2
        frac3 = 100.0 * np.mean(np.array(zr_f) > 3.0)
        print(f"    {lbl:12s} | CS: A={p5_out[0]:+.2f}±{p5_out[1]:.2f} ({p5_out[2]:+5.2f}σ; l>40 {p5_out[3]:+5.2f}σ, l<=40 {p5_out[4]:+5.2f}σ, 15-60d {p5_out[5]:+5.2f}σ, Ur {p5_out[7]:+5.2f}σ)")
        print(f"                 | 30 Rand mean: FULL={np.mean(zr_f):+5.2f}σ (med={np.median(zr_f):+5.2f}σ, >3σ: {frac3:4.1f}%), l>40={np.mean(zr_h):+5.2f}σ, 15-60d={np.mean(zr_o):+5.2f}σ, Ur={np.mean(zr_u):+5.2f}±{np.std(zr_u):.2f}σ")

    print("\n  [3B] Planck 2018 VII Sec. 6.5 Table 20 Calibration (Unconditioned Q_r, (nu,kappa) template):")
    q_nk_map = -(b_map * (cte / ctt) * al0_nukap) @ dI2_60
    p18_ref = {"smica_R3": (-0.598, 1.023), "sevem_R3": (+0.152, 1.019), "commander_R3": (-0.232, 0.951), "nilc_R3": (-0.170, 1.035)}
    for i, lbl in enumerate(full_labels):
        _, _, _, _, C_n, _ = noise_models[lbl]
        Qr_obs, Ur_obs = d["g1_Qr60"][i, 0].astype(np.float64), d["g1_Ur60"][i, 0].astype(np.float64)
        w = np.linalg.solve(C_intr_map + C_n, q_nk_map)
        den = float(q_nk_map @ w)
        A_hat, s_A, A_ur = float(Qr_obs @ w) / den, 1.0 / np.sqrt(den), float(Ur_obs @ w) / den
        r_str = f"(P18 VII: {p18_ref[lbl][0]:+.3f}±{p18_ref[lbl][1]:.3f})" if lbl in p18_ref else "(NEW PR4 NPIPE)"
        print(f"    {lbl:12s}: A_Qr = {A_hat:+.3f} ± {s_A:.3f}, A_Ur = {A_ur:+.3f} {r_str}")

    print("\n  [3C] First Real-Data Conditional-Residual Delta Q_r = Q_r^obs - <Q_r|T_SMICA> at Cold Spot (PR4 SEVEM & PR3):")
    aT_sm_cs = 2.0 * np.pi * (dI0_180 @ d["g1_T180"][0, 0].astype(np.float64))
    q_Tobs_cs = -((cte / ctt) * aT_sm_cs) @ dI2_60
    for i, lbl in [(4, "sevem_R4"), (0, "smica_R3"), (1, "sevem_R3"), (2, "commander_R3"), (3, "nilc_R3")]:
        _, _, _, _, C_n, _ = noise_models[lbl]
        Qr_obs, Ur_obs = d["g1_Qr60"][i, 0].astype(np.float64), d["g1_Ur60"][i, 0].astype(np.float64)
        dQr = Qr_obs - q_Tobs_cs
        C_tot = C_cond_map + C_n
        print(f"    [{lbl}]")
        for nm, al0 in [cs_models[0], cs_models[1], cs_models[3], cs_models[5], cs_models[6]]:
            q_s = -(b_map * (cte / ctt) * al0) @ dI2_60
            w = np.linalg.solve(C_tot, q_s)
            den = float(q_s @ w)
            f_sec = -float(dQr @ w) / den
            sf = 1.0 / np.sqrt(den)
            dlnL = (0.5 - f_sec) * den
            z_ur = -float(Ur_obs @ w) / np.sqrt(den)
            print(f"      {nm:40s}: f_sec={f_sec:+.3f}±{sf:.3f} (A_prim={1 - f_sec:+.3f}) | ln(L0/L1)={dlnL:+.2f} | Ur={z_ur:+.2f}σ")

    print("\n  [3D] Real-Data 30-Random-Center (|b|>=50 deg) Null & Covariance Calibration of Optimal Delta Q_r ((nu,kappa) template):")
    for i, lbl in enumerate(full_labels):
        _, _, _, _, C_n, _ = noise_models[lbl]
        C_tot = C_cond_map + C_n
        w_nk = np.linalg.solve(C_tot, q_nk_map)
        den_nk = float(q_nk_map @ w_nk)
        zs_dQ, zs_U = [], []
        for ic in range(2, 32):
            aT_c = 2.0 * np.pi * (dI0_180 @ d["g1_T180"][0, ic].astype(np.float64))
            q_T = -((cte / ctt) * aT_c) @ dI2_60
            dQr_c = d["g1_Qr60"][i, ic].astype(np.float64) - q_T
            Ur_c = d["g1_Ur60"][i, ic].astype(np.float64)
            zs_dQ.append(-float(dQr_c @ w_nk) / np.sqrt(den_nk))
            zs_U.append(-float(Ur_c @ w_nk) / np.sqrt(den_nk))
        zs_dQ, zs_U = np.array(zs_dQ), np.array(zs_U)
        frac3_dQ = 100.0 * float(np.mean(np.abs(zs_dQ) > 3.0))
        assert abs(zs_dQ.mean()) < 0.5 and 0.7 < zs_dQ.std(ddof=1) < 1.4 and frac3_dQ < 5.0
        print(f"    {lbl:12s} | 30 Rand Delta Q_r z: mean={zs_dQ.mean():+.2f}σ, std={zs_dQ.std(ddof=1):.2f}σ, "
              f"max|z|={np.max(np.abs(zs_dQ)):.2f}σ, >3σ={frac3_dQ:4.1f}% | U_r: {zs_U.mean():+.2f}±{zs_U.std(ddof=1):.2f}σ")

    # =========================================================================
    # MODULE 4: RAW PLANCK PR3 30-545 GHz SPECTRAL AUDIT + SEVEM FGSUB + 2D MORPHOLOGY
    # =========================================================================
    print("\n" + "=" * 78)
    print("[MODULE 4] Uncircular RAW Planck PR3 30-545 GHz Spectral Audit, SEVEM-fgsub, & 2D Check")
    print("=" * 78)
    edges_40 = d["edges_40"]
    dmu40 = np.cos(np.deg2rad(edges_40[:-1])) - np.cos(np.deg2rad(edges_40[1:]))
    th_mid40 = np.deg2rad(0.5 * (edges_40[:-1] + edges_40[1:]))

    def smhw_w40(R_deg):
        R = np.deg2rad(R_deg)
        y = 2.0 * np.tan(0.5 * th_mid40)
        N = R * np.sqrt(1.0 + 0.5 * R ** 2 + 0.25 * R ** 4)
        psi = (1.0 / (np.sqrt(2.0 * np.pi) * N)) * (1.0 + 0.25 * y ** 2) ** 2 * (2.0 - (y / R) ** 2) * np.exp(-0.5 * (y / R) ** 2)
        return 2.0 * np.pi * psi * dmu40

    w_sm4 = smhw_w40(4.0)
    w_sm5 = smhw_w40(5.0)

    def smhw40(Tp, R_deg):
        return float((w_sm4 if R_deg == 4.0 else w_sm5) @ Tp)

    def bavg(Tp, a, b):
        m = (edges_40[:-1] >= a) & (edges_40[1:] <= b)
        return float(np.sum(Tp[m] * dmu40[m]) / np.sum(dmu40[m]))

    print("  [4A] Component-Separated CMB Maps & Foreground-Subtracted SEVEM-fgsub (Post-Cleaning Stability):")
    g3_labels = [str(x) for x in d["g3_labels"]]
    g3_T40 = d["g3_T40"].astype(np.float64)
    w4_map = {}
    print(f"  {'Map':16s} | {'T[0-5d]':>8s} | {'T[5-10d]':>8s} | {'T[13-18d]':>9s} | {'SMHW 4d':>8s} | {'SMHW 5d':>8s}")
    for i, lbl in enumerate(g3_labels):
        Tp = g3_T40[i]
        c5, m10, h18, w4, w5 = bavg(Tp, 0, 5), bavg(Tp, 5, 10), bavg(Tp, 13, 18), smhw40(Tp, 4.0), smhw40(Tp, 5.0)
        w4_map[lbl] = w4
        print(f"  {lbl:16s} | {c5:+8.2f} | {m10:+8.2f} | {h18:+9.2f} | {w4:+8.2f} | {w5:+8.2f}")

    diff_sz = g3_T40[g3_labels.index("smica_R3")] - g3_T40[g3_labels.index("smica_nosz_R3")]
    dW4_sz = smhw40(diff_sz, 4.0)
    dW5_sz = smhw40(diff_sz, 5.0)
    freqs_sev = np.array([70.0, 100.0, 143.0, 217.0])
    w4_sev = np.array([w4_map[f"sevem_{int(f):03d}_R3"] for f in freqs_sev])
    spread_sev = 100.0 * (np.max(np.abs(w4_sev)) - np.min(np.abs(w4_sev))) / np.mean(np.abs(w4_sev))
    alpha_sev = float(np.polyfit(np.log(freqs_sev / 143.0), np.log(np.abs(w4_sev)), 1)[0])
    assert spread_sev < 1.0 and abs(dW4_sz) < 0.05
    print(f"  tSZ deprojection check (SMICA - SMICA_noSZ): dT[0-5d]={bavg(diff_sz, 0, 5):+.3f} uK, "
          f"dSMHW4={dW4_sz:+.3f} uK ({100 * abs(dW4_sz / w4_map['smica_R3']):.2f}%), dSMHW5={dW5_sz:+.3f} uK")
    print(f"  SEVEM-fgsub 70-217 GHz (template-cleaned, Planck 2018 IV Sec. 2.3): spread={spread_sev:.2f}%, "
          f"alpha={alpha_sev:+.4f}, W4(217)-W4(100)={w4_sev[3] - w4_sev[1]:+.3f} uK [post-cleaning residual check only]")
    cs_mp = d["cs_m_power"].astype(np.float64)
    rw = np.sin(np.deg2rad(np.arange(0.5, 20.0, 1.0)))
    for im, nm in enumerate(["PR3 SMICA", "PR4 SEVEM"]):
        p5 = np.sum(rw[:5, None] * cs_mp[im, :5, :], axis=0)
        p15 = np.sum(rw[:15, None] * cs_mp[im, :15, :], axis=0)
        print(f"  2D low-m (m<=4) azimuthal power ({nm}): [0-5d] m=0={100 * p5[0] / np.sum(p5):.1f}%; [0-15d] m=0..4={[round(float(100 * x / np.sum(p15)), 1) for x in p15]}%")

    # 4B: Uncircular RAW Planck PR3 30-545 GHz Single-Frequency Analysis!
    print("\n  [4B] Uncleaned, Non-Foreground-Subtracted RAW Planck PR3 Single-Frequency Maps (30-545 GHz):")
    raw_labels = [str(x) for x in d["raw_labels"]]
    raw_freqs = d["raw_freqs_ghz"].astype(np.float64)
    raw_fwhm = d["raw_fwhm_arcmin"].astype(np.float64)
    raw_T40 = d["raw_T40"].astype(np.float64)
    raw_T40_nomd = d["raw_T40_nomd"].astype(np.float64)
    raw_var40 = d["raw_var40"].astype(np.float64)
    raw_g1_W4 = d["raw_grid1_W4"].astype(np.float64)
    raw_g1_W5 = d["raw_grid1_W5"].astype(np.float64)
    dust_slope_545 = d["raw_dust_slope_545"].astype(np.float64)
    dust_corr_545 = d["raw_dust_corr_545"].astype(np.float64)

    # Exact beam smoothing bias across 30-353 GHz relative to 5' on SMICA Cold Spot profile
    dI0_40 = build_dI0_int(lmax, edges_40) / dmu40[None, :]
    beam_w4, beam_w5 = [], []
    for fw in raw_fwhm[:7]:
        sb = np.deg2rad(fw / 60.0) / np.sqrt(8.0 * np.log(2.0))
        bl = np.exp(-0.5 * ells * (ells + 1) * sb ** 2)
        Tp_b = (bl * aT_inp_peaks[0]) @ dI0_40
        beam_w4.append(smhw40(Tp_b, 4.0))
        beam_w5.append(smhw40(Tp_b, 5.0))
    beam_shift4 = np.array(beam_w4) - beam_w4[5]  # shift relative to 217 GHz (4.90')
    beam_shift5 = np.array(beam_w5) - beam_w5[5]
    assert abs(beam_shift4[0]) < 0.06 and abs(beam_shift5[0]) < 0.05

    W4_raw = np.array([smhw40(raw_T40[i], 4.0) for i in range(8)])
    W4_nomd = np.array([smhw40(raw_T40_nomd[i], 4.0) for i in range(8)])
    W5_raw = np.array([smhw40(raw_T40[i], 5.0) for i in range(8)])
    sigW4_inst = np.array([np.sqrt(np.sum((w_sm4 ** 2) * raw_var40[i])) for i in range(8)])
    sigW5_inst = np.array([np.sqrt(np.sum((w_sm5 ** 2) * raw_var40[i])) for i in range(8)])

    print(f"  {'Band':11s} | {'nu(GHz)':>7s} | {'FWHM':>5s} | {'W4_md':>9s} | {'W4_nomd':>9s} | {'sigW4_inst':>10s} | {'BeamSh4':>7s} | {'W5_md':>9s} | {'CS z(30R)':>9s}")
    for i in range(8):
        r30 = raw_g1_W4[i, 2:]
        z_cs = (raw_g1_W4[i, 0] - np.mean(r30)) / np.std(r30, ddof=1)
        bsh = f"{beam_shift4[i]:+7.4f}" if i < 7 else "    ---"
        u_str = "uK" if i < 7 else "MJy/sr"
        print(f"  {raw_labels[i]:11s} | {raw_freqs[i]:7.1f} | {raw_fwhm[i]:5.2f} | {W4_raw[i]:+9.4f} | {W4_nomd[i]:+9.4f} | "
              f"{sigW4_inst[i]:10.5f} | {bsh} | {W5_raw[i]:+9.4f} | {z_cs:+8.2f}σ ({u_str})")

    raw44_143_spread = 100.0 * (np.max(np.abs(W4_raw[1:5])) - np.min(np.abs(W4_raw[1:5]))) / np.mean(np.abs(W4_raw[1:5]))
    print(f"  Raw uncleaned 44-143 GHz SMHW4 range: {np.min(W4_raw[1:5]):+.4f} to {np.max(W4_raw[1:5]):+.4f} uK "
          f"(spread {np.ptp(W4_raw[1:5]):.3f} uK = {raw44_143_spread:.2f}%, max beam shift 30 vs 217 GHz = {beam_shift4[0]:+.4f} uK at R=4d, {beam_shift5[0]:+.4f} uK at R=5d)")

    # Cold Spot foreground-only excesses vs 30 high-latitude random centers (|b|>=50 deg)
    print("  Cold Spot raw foreground excesses vs 30 random |b|>=50 deg sky centers (SMHW R=4 deg):")
    for nm, diff_32 in [
        ("30 - 70 GHz (sync/ff)", raw_g1_W4[0] - raw_g1_W4[2]),
        ("217 - 70 GHz (dust)",   raw_g1_W4[5] - raw_g1_W4[2]),
        ("353 - 70 GHz (dust)",   raw_g1_W4[6] - raw_g1_W4[2]),
        ("545 GHz (MJy/sr)",      raw_g1_W4[7]),
    ]:
        cs_v, r30 = diff_32[0], diff_32[2:]
        z_fg = (cs_v - np.mean(r30)) / np.std(r30, ddof=1)
        print(f"    {nm:23s}: CS={cs_v:+9.4f} vs 30 Rand {np.mean(r30):+8.4f} +/- {np.std(r30, ddof=1):8.4f} (z={z_fg:+.2f}σ)")

    # Global high-latitude (|b|>=45 deg, TMASK>=0.9) empirical 545 GHz dust regression (zero Cold Spot tuning!)
    print("  Global |b|>=45 deg empirical 545 GHz dust regression vs observed Cold Spot raw excess (rel. to 70 GHz):")
    for ir in [3, 4, 5, 6]:
        sl, rc = dust_slope_545[ir], dust_corr_545[ir]
        pred4 = sl * W4_raw[7]
        obs4 = W4_raw[ir] - W4_raw[2]
        cleaned4 = W4_raw[ir] - pred4
        pred5 = sl * W5_raw[7]
        obs5 = W5_raw[ir] - W5_raw[2]
        print(f"    {raw_labels[ir]} (r={rc:.4f}, slope={sl:7.2f} uK/(MJy/sr)): "
              f"dW4 obs={obs4:+7.3f} vs 545-pred={pred4:+7.3f} uK (raw-545*slope={cleaned4:+7.3f} uK) | dW5 obs={obs5:+7.3f} vs pred={pred5:+7.3f}")

    # Multi-component spectral fits on RAW 30-353 GHz (7 bands)
    nu7 = raw_freqs[:7]
    # Planck 2018 I (arXiv:1807.06205) Table 4 dipole-cal + transfer-function fractional uncertainties in quadrature:
    cal_dip = np.array([0.0017, 0.0012, 0.0020, 0.00008, 0.00021, 0.00028, 0.00024])
    cal_tf  = np.array([0.0025, 0.0011, 0.0000, 0.00000, 0.00120, 0.00360, 0.00780])
    cal_pr3 = np.sqrt(cal_dip ** 2 + cal_tf ** 2)

    def run_raw_fits(scale_nm, y7, sig_inst7):
        sig_pr3 = np.sqrt(sig_inst7 ** 2 + (cal_pr3 * y7) ** 2)
        sig_cons = np.sqrt(sig_inst7 ** 2 + (0.01 * y7) ** 2 + 0.05 ** 2)

        def wls(X, sig):
            w = 1.0 / (sig ** 2)
            A = X.T @ (w[:, None] * X)
            th = np.linalg.solve(A, X.T @ (w * y7))
            se = np.sqrt(np.diag(np.linalg.inv(A)))
            res = y7 - X @ th
            return th, se, res, float(np.sum((res / sig) ** 2)), len(y7) - X.shape[1]

        print(f"\n  Multi-component spectral fits on RAW 30-353 GHz ({scale_nm}):")
        for ename, sig in [("Planck18-I Table4 cal + II_COV", sig_pr3), ("Conservative 1% bp/cal + 0.05 uK floor", sig_cons)]:
            print(f"    [{ename}] sig = {np.round(sig, 4)} uK")
            X_csd = np.column_stack([np.ones(7), f_powerlaw_rj(nu7, -3.0), f_mbb_dust(nu7, 1.55, 19.6)])
            th, se, res, c2, dof = wls(X_csd, sig)
            print(f"      CMB + Sync(-3.0) + Dust(1.55) : A_CMB={th[0]:+7.3f}±{se[0]:.3f}, A_s30={th[1]:+6.3f}±{se[1]:.3f}, "
                  f"A_d353={th[2]:+7.3f}±{se[2]:.3f} | chi2/dof={c2:6.2f}/{dof}, max|r|={np.max(np.abs(res)):.3f} uK")
            X_ctsd = np.column_stack([np.ones(7), f_tsz_norm143(nu7), f_powerlaw_rj(nu7, -3.0), f_mbb_dust(nu7, 1.55, 19.6)])
            th_sz, se_sz, _, c2_sz, dof_sz = wls(X_ctsd, sig)
            print(f"      CMB + tSZ + Sync + Dust       : A_CMB={th_sz[0]:+7.3f}±{se_sz[0]:.3f}, A_tSZ143={th_sz[1]:+6.3f}±{se_sz[1]:.3f} "
                  f"({th_sz[1] / se_sz[1]:+.2f}σ) | chi2/dof={c2_sz:6.2f}/{dof_sz}")

            # Scan wide foreground indices for NO-CMB nulls (tSZ+FG and Sync+FF+Dust)
            best_tsz = (1e18, None)
            for bs in np.linspace(-3.5, -2.1, 15):
                for bd in np.linspace(1.2, 2.0, 9):
                    for td in [15.0, 19.6, 25.0]:
                        X = np.column_stack([f_tsz_norm143(nu7), f_powerlaw_rj(nu7, bs), f_mbb_dust(nu7, bd, td)])
                        t_, _, r_, c_, d_ = wls(X, sig)
                        if c_ < best_tsz[0]:
                            best_tsz = (c_, (bs, bd, td, r_, d_))
            c_t, (bs_t, bd_t, td_t, r_t, d_t) = best_tsz
            best_fg = (1e18, None)
            for bs in np.linspace(-3.5, -2.3, 13):
                for bd in np.linspace(1.2, 2.0, 9):
                    for td in [15.0, 19.6, 25.0]:
                        X = np.column_stack([f_powerlaw_rj(nu7, bs), f_powerlaw_rj(nu7, -2.14), f_mbb_dust(nu7, bd, td)])
                        t_, _, r_, c_, d_ = wls(X, sig)
                        if c_ < best_fg[0]:
                            best_fg = (c_, (bs, bd, td, r_, d_))
            c_f, (bs_f, bd_f, td_f, r_f, d_f) = best_fg
            assert c_t > 2000.0 and c_f > 4000.0
            print(f"      NO-CMB best(tSZ+Sync/FF+Dust) : chi2/dof={c_t:8.1f}/{d_t}, max|r|={np.max(np.abs(r_t)):6.2f} uK (bs={bs_t:.2f}, bd={bd_t:.2f}, Td={td_t:.1f})")
            print(f"      NO-CMB best(Sync+FF+Dust)     : chi2/dof={c_f:8.1f}/{d_f}, max|r|={np.max(np.abs(r_f)):6.2f} uK (bs={bs_f:.2f}, bd={bd_f:.2f}, Td={td_f:.1f})")
            if "Conservative" in ename:
                for pnm, vec in [
                    ("Pure Dust(1.55)", f_mbb_dust(nu7, 1.55, 19.6)),
                    ("Pure Sync(-3.0)", f_powerlaw_rj(nu7, -3.0)),
                    ("Pure FF(-2.14)",  f_powerlaw_rj(nu7, -2.14)),
                    ("Pure tSZ",        f_tsz_norm143(nu7)),
                ]:
                    _, _, r_p, c_p, d_p = wls(vec[:, None], sig)
                    assert c_p > 30000.0
                    print(f"      NO-CMB {pnm:22s} : chi2/dof={c_p:8.1f}/{d_p}, max|r|={np.max(np.abs(r_p)):6.2f} uK")
        # Unweighted L2 check scanned across the full foreground-index grid (zero error-model dependence!)
        X_csd = np.column_stack([np.ones(7), f_powerlaw_rj(nu7, -3.0), f_mbb_dust(nu7, 1.55, 19.6)])
        r_u_cmb = y7 - X_csd @ np.linalg.lstsq(X_csd, y7, rcond=None)[0]
        min_u_fg = min(
            float(np.max(np.abs(y7 - X @ np.linalg.lstsq(X, y7, rcond=None)[0])))
            for bs in np.linspace(-3.5, -2.3, 13)
            for bd in np.linspace(1.2, 2.0, 9)
            for td in [15.0, 19.6, 25.0]
            for X in [np.column_stack([f_powerlaw_rj(nu7, bs), f_powerlaw_rj(nu7, -2.14), f_mbb_dust(nu7, bd, td)])]
        )
        min_u_sz = min(
            float(np.max(np.abs(y7 - X @ np.linalg.lstsq(X, y7, rcond=None)[0])))
            for bs in np.linspace(-3.5, -2.1, 15)
            for bd in np.linspace(1.2, 2.0, 9)
            for td in [15.0, 19.6, 25.0]
            for X in [np.column_stack([f_tsz_norm143(nu7), f_powerlaw_rj(nu7, bs), f_mbb_dust(nu7, bd, td)])]
        )
        assert min_u_fg > 7.0 and min_u_sz > 8.0
        print(f"    [Unweighted OLS full-grid min max|res|]: CMB+Sync+Dust={np.max(np.abs(r_u_cmb)):.3f} uK vs "
              f"No-CMB(Sync+FF+Dust)={min_u_fg:.2f} uK, No-CMB(tSZ+FG)={min_u_sz:.2f} uK")

    run_raw_fits("SMHW R=4 deg", W4_raw[:7], sigW4_inst[:7])
    run_raw_fits("SMHW R=5 deg", W5_raw[:7], sigW5_inst[:7])

    # =========================================================================
    # MODULE 5: QUADRUPOLE-OCTOPOLE (l=2, 3) 12-MODE Delta E|T & REAL-DATA AUDIT
    # =========================================================================
    print("\n" + "=" * 78)
    print("[MODULE 5] Quadrupole-Octopole (l=2,3) 12-Mode Delta E|T Theory & Real-Data Audit")
    print("=" * 78)
    r2, r3 = float(rl[0]), float(rl[1])
    print(f"  Planck 2018 best-fit (tau=0.0544): l=2 D_TT={cl_raw[0, 1]:.2f}, D_TE={cl_raw[0, 2]:.4f}, D_EE={cl_raw[0, 3]:.6f}, r_2={r2:+.4f}")
    print(f"                                     l=3 D_TT={cl_raw[1, 1]:.2f}, D_TE={cl_raw[1, 2]:.4f}, D_EE={cl_raw[1, 3]:.6f}, r_3={r3:+.4f}")

    lm_pairs = [tuple(x) for x in d["lm_pairs"]]
    lowl_labels = [str(x) for x in d["lowl_labels"]]
    g4_aT, g4_aE, g4_aB, g4_pol = d["g4_aT"], d["g4_aE"], d["g4_aB"], d["g4_has_pol"]

    def vec_l(arr, l):
        v = np.zeros(2 * l + 1, dtype=np.complex128)
        for m in range(0, l + 1):
            k = lm_pairs.index((l, m))
            v[l + m] = arr[k]
            if m > 0:
                v[l - m] = ((-1) ** m) * np.conj(arr[k])
        return v

    # 5A: General Secondary-Origin SNR Formula (known T_sec = T_obs - T_prim) & Cross-TE Tensor + Blind H1_indep!
    i_sm = lowl_labels.index("smica_R3_inp")
    print("\n  [5A] General Secondary-Origin SNR Regimes (T_obs = T_prim + T_sec) & Cross-TE Tensor A_l^{TE}:")
    rng5 = np.random.default_rng(125)
    q_obs = np.zeros(2)
    pref_l = np.zeros(2)
    for il, l in enumerate([2, 3]):
        vT = vec_l(g4_aT[i_sm], l)
        Ls = L_mats(l)
        AT = np.array([[np.vdot(vT, 0.5 * (Ls[a] @ Ls[b] + Ls[b] @ Ls[a]) @ vT).real for b in range(3)] for a in range(3)])
        normT = float(np.vdot(vT, vT).real)
        _, vecs = np.linalg.eigh(AT / normT)
        nT = vecs[:, 2]
        if nT[2] < 0:
            nT = -nT
        vT_r = rot_alm_to_z(vT, l, nT)
        ms = np.arange(-l, l + 1)
        w_l = CTE_all[l - 2] / CTT_all[l - 2]
        sig_dE = np.sqrt(CEE_all[l - 2] * (1.0 - rl[l - 2] ** 2))
        q_obs[il] = (normT / (2 * l + 1)) / CTT_all[l - 2]
        pref_l[il] = (2 * l + 1) * (rl[l - 2] ** 2) / (1.0 - rl[l - 2] ** 2)
        snr_np0 = float(w_l * np.sqrt(normT) / sig_dE)
        E_ATE = float(w_l * np.sum(ms ** 2 * np.abs(vT_r) ** 2))
        sig_ATE = float(sig_dE * np.sqrt(np.sum(ms ** 4 * np.abs(vT_r) ** 2)))
        snr_ATE = E_ATE / sig_ATE
        z_mc = np.zeros((2 * l + 1, 50000), dtype=np.complex128)
        z_mc[l] = rng5.standard_normal(50000)
        for m in range(1, l + 1):
            c = (rng5.standard_normal(50000) + 1j * rng5.standard_normal(50000)) / np.sqrt(2.0)
            z_mc[l + m] = c
            z_mc[l - m] = ((-1) ** m) * np.conj(c)
        vE_mc = w_l * vT_r[:, None] + sig_dE * z_mc
        ATE_mc = np.sum((ms ** 2)[:, None] * np.real(np.conj(vT_r)[:, None] * vE_mc), axis=0)
        assert abs(np.mean(ATE_mc) - E_ATE) / max(abs(E_ATE), 1e-12) < 0.02
        assert abs(np.std(ATE_mc) - sig_ATE) / sig_ATE < 0.015
        print(f"    l={l} (q_obs,{l}={q_obs[il]:.4f}): zero-primary NP={snr_np0:.4f}σ | A_TE(n_T) SNR={snr_ATE:.4f}σ "
              f"(MC mean err={abs(np.mean(ATE_mc) - E_ATE) / sig_ATE:.3f}σ, std err={100 * abs(np.std(ATE_mc) - sig_ATE) / sig_ATE:.2f}%)")

    # Known-T_sec regimes: q_sec_l = q_obs_l + q_prim_l - 2*sqrt(q_obs_l*q_prim_l)*cos(psi_l)
    print("  Known-T_sec regimes (SNR_NP = sqrt(sum_l (2l+1) r_l^2/(1-r_l^2) q_sec,l)):")
    regimes = [
        ("Zero primary (T_prim=0, T_sec=T_obs)",         np.array([0.0, 0.0]), np.array([0.0, 0.0])),
        ("Collinear 50% secondary (T_sec=0.5*T_obs)",    0.25 * q_obs,         np.array([1.0, 1.0])),
        ("Typical-amp orthogonal (q_prim=1, cos=0)",     np.array([1.0, 1.0]), np.array([0.0, 0.0])),
        ("Typical-amp anti-aligned (q_prim=1, cos=-1)",  np.array([1.0, 1.0]), np.array([-1.0, -1.0])),
        ("Typical-amp aligned (q_prim=1, cos=+1)",       np.array([1.0, 1.0]), np.array([+1.0, +1.0])),
    ]
    for rnm, qp, cpsi in regimes:
        qsec = q_obs + qp - 2.0 * np.sqrt(q_obs * qp) * cpsi
        s2, s3 = np.sqrt(pref_l * qsec)
        stot = float(np.sqrt(np.sum(pref_l * qsec)))
        p05 = float(norm.sf(norm.ppf(0.95) - stot))
        p01 = float(norm.sf(norm.ppf(0.99) - stot))
        print(f"    {rnm:44s} | SNR2={s2:.4f} | SNR3={s3:.4f} | Comb={stot:.4f}σ | Pow(5%)={100 * p05:5.1f}% | Pow(1%)={100 * p01:5.1f}%")

    # Random isotropic primary T_prim ~ N(0, C_TT I) with known T_sec = T_obs - T_prim (100,000-draw MC)
    N_mc5 = 100000
    snr2_mc = np.zeros(N_mc5)
    for il, l in enumerate([2, 3]):
        dim = 2 * l + 1
        t_obs_v = np.zeros(dim)
        t_obs_v[0] = np.sqrt(dim * q_obs[il])
        T_p = rng5.standard_normal((dim, N_mc5))
        snr2_mc += pref_l[il] * np.sum((t_obs_v[:, None] - T_p) ** 2, axis=0) / dim
    snr_mc5 = np.sqrt(snr2_mc)
    exact_rms_rand = float(np.sqrt(np.sum(pref_l * (q_obs + 1.0))))
    assert abs(np.sqrt(np.mean(snr2_mc)) - exact_rms_rand) / exact_rms_rand < 0.01
    print(f"    Random isotropic T_prim (known T_sec=T_obs-T_prim, 100k MC): exact sqrt(E[SNR^2])={exact_rms_rand:.4f}σ "
          f"(MC {np.sqrt(np.mean(snr2_mc)):.4f}σ), median={np.median(snr_mc5):.4f}σ (16-84% [{np.percentile(snr_mc5, 16):.4f}, {np.percentile(snr_mc5, 84):.4f}]σ)")

    # Blind / marginalized uncorrelated normal-amplitude E test (H1_indep: T_sec unknown, E ~ N(0, C_EE I) indep of T_obs)
    v_ind = np.array([1.0 / (1.0 - r2 ** 2)] * 5 + [1.0 / (1.0 - r3 ** 2)] * 7)
    mu_ind = np.zeros(12)
    mu_ind[0] = -np.sqrt(pref_l[0] * q_obs[0])
    mu_ind[5] = -np.sqrt(pref_l[1] * q_obs[1])
    kl10_ind = float(0.5 * np.sum(v_ind + mu_ind ** 2 - 1.0 - np.log(v_ind)))
    kl01_ind = float(0.5 * np.sum((1.0 + mu_ind ** 2) / v_ind - 1.0 + np.log(v_ind)))
    ts_ch = np.linspace(0.001, 0.999, 999)
    ch_ind = float(np.max([0.5 * np.sum(np.log(t * v_ind + 1.0 - t) - t * np.log(v_ind) + t * (1.0 - t) * (mu_ind ** 2) / (t * v_ind + 1.0 - t)) for t in ts_ch]))
    Z0_i = rng5.standard_normal((12, N_mc5))
    Z1_i = mu_ind[:, None] + np.sqrt(v_ind)[:, None] * rng5.standard_normal((12, N_mc5))
    llr0_i = 0.5 * np.sum(Z0_i ** 2 - ((Z0_i - mu_ind[:, None]) ** 2) / v_ind[:, None] - np.log(v_ind)[:, None], axis=0)
    llr1_i = 0.5 * np.sum(Z1_i ** 2 - ((Z1_i - mu_ind[:, None]) ** 2) / v_ind[:, None] - np.log(v_ind)[:, None], axis=0)
    p05_ind = float(np.mean(llr1_i > np.quantile(llr0_i, 0.95)))
    p01_ind = float(np.mean(llr1_i > np.quantile(llr0_i, 0.99)))
    s_mean_i = float(np.linalg.norm(mu_ind))
    s_std_i = float(np.sqrt(np.sum((mu_ind ** 2) * v_ind) / np.sum(mu_ind ** 2)))
    p05_lin_i = float(norm.sf((norm.ppf(0.95) - s_mean_i) / s_std_i))
    p01_lin_i = float(norm.sf((norm.ppf(0.99) - s_mean_i) / s_std_i))
    print(f"  Blind / marginalized uncorrelated normal-E (H1_indep, T_sec unknown, 100k MC):")
    print(f"    D_KL(1||0)={kl10_ind:.4f}, D_KL(0||1)={kl01_ind:.4f}, Chernoff={ch_ind:.4f} (eq. SNR={np.sqrt(8 * ch_ind):.4f}σ)")
    print(f"    12-mode quadratic NP power: {100 * p05_ind:.1f}% (a=5%) / {100 * p01_ind:.1f}% (a=1%) "
          f"[linear-only on H1_indep: {100 * p05_lin_i:.1f}% / {100 * p01_lin_i:.1f}%]")

    # 5B: Exact 12-mode primordial planar/axisymmetric H1_prim along T-fixed axis n_*^T (ZERO look-elsewhere)
    print("\n  [5B] Exact 12-Mode Primordial Planar/Axisymmetric Ceilings along T-Fixed Axis n_*^T (50,000-draw MC ROC):")
    c2 = [2 / 7, 1 / 7, 1 / 7, -2 / 7, -2 / 7]
    c3 = [4 / 15, 3 / 15, 3 / 15, 0.0, 0.0, -5 / 15, -5 / 15]
    prim_models = [
        ("ACW quadrupolar g_2=-0.5",             [1 - 0.5 * c for c in c2] + [1 - 0.5 * c for c in c3]),
        ("ACW max-planar g_2=-1.0 (sin^2 th_k)", [1 - 1.0 * c for c in c2] + [1 - 1.0 * c for c in c3]),
        ("Planar suppression eps=0.50",          [0.50] * 3 + [1.75] * 2 + [0.50] * 5 + [2.25] * 2),
        ("Planar suppression eps=0.20",          [0.20] * 3 + [2.20] * 2 + [0.20] * 5 + [3.00] * 2),
        ("Planar suppression eps=0.10",          [0.10] * 3 + [2.35] * 2 + [0.10] * 5 + [3.25] * 2),
        ("Planar suppression eps=0.05",          [0.05] * 3 + [2.425] * 2 + [0.05] * 5 + [3.375] * 2),
    ]
    rng5b = np.random.default_rng(1255)
    Z0 = rng5b.standard_normal((12, 50000))
    Z1 = rng5b.standard_normal((12, 50000))
    print(f"    {'Primordial Model (fixed axis n_*^T)':38s} | {'D_KL(1||0)':>10s} | {'Chernoff':>8s} | {'Eq.SNR':>6s} | {'Pow(a=5%)':>9s} | {'Pow(a=1%)':>9s}")
    for nm, g_list in prim_models:
        g = np.array(g_list, dtype=float)
        kl10 = float(0.5 * np.sum(g - 1.0 - np.log(g)))
        ts = np.linspace(0.01, 0.99, 99)
        ch = float(np.max([0.5 * np.sum(np.log((1 - t) * g ** t + t * g ** (t - 1))) for t in ts]))
        w_llr = 0.5 * (1.0 - 1.0 / g)
        c_llr = -0.5 * np.sum(np.log(g))
        llr_H0 = (w_llr @ (Z0 ** 2)) + c_llr
        llr_H1 = ((w_llr * g) @ (Z1 ** 2)) + c_llr
        p05 = float(np.mean(llr_H1 > np.quantile(llr_H0, 0.95)))
        p01 = float(np.mean(llr_H1 > np.quantile(llr_H0, 0.99)))
        print(f"    {nm:38s} | {kl10:10.4f} | {ch:8.4f} | {np.sqrt(8 * ch):5.2f}σ | {100 * p05:8.1f}% | {100 * p01:8.1f}%")

    # 5C: Real-data 8-map Planck PR3 / PR4 / WMAP9 table + tSZ & Kinetic DQ & B-mode systematic audit
    print("\n  [5C] Real-Data 8-Map Low-ell (l=2, 3) Temperature, Polarization, & B-Mode Noise Audit:")
    print(f"  {'Map':17s} | {'D2_TT':>6s} | {'D3_TT':>6s} | {'th23':>6s} | {'p23':>6s} | {'D2_EE/BB':>13s} | {'D3_EE/BB':>13s} | {'fsec3(CV/Bsys)':>14s} | {'fpl2/3':>11s}")
    for i, lbl in enumerate(lowl_labels):
        axes, info = {}, {}
        for l in [2, 3]:
            vT = vec_l(g4_aT[i], l)
            Ls = L_mats(l)
            AT = np.array([[np.vdot(vT, 0.5 * (Ls[a] @ Ls[b] + Ls[b] @ Ls[a]) @ vT).real for b in range(3)] for a in range(3)])
            nT2 = float(np.vdot(vT, vT).real)
            _, vecs = np.linalg.eigh(AT / max(nT2, 1e-30))
            nT = vecs[:, 2]
            if nT[2] < 0:
                nT = -nT
            axes[l] = nT
            DTT = l * (l + 1) / (2.0 * np.pi) * nT2 / (2 * l + 1)
            if g4_pol[i]:
                vE, vB = vec_l(g4_aE[i], l), vec_l(g4_aB[i], l)
                DEE = l * (l + 1) / (2.0 * np.pi) * float(np.vdot(vE, vE).real) / (2 * l + 1)
                DBB = l * (l + 1) / (2.0 * np.pi) * float(np.vdot(vB, vB).real) / (2 * l + 1)
                w_l = CTE_all[l - 2] / CTT_all[l - 2]
                vdE = vE - w_l * vT
                vdE_r = rot_alm_to_z(vdE, l, nT)
                c_dE = CEE_all[l - 2] * (1.0 - rl[l - 2] ** 2)
                c_bb_obs = float(np.vdot(vB, vB).real) / (2 * l + 1)
                f_sec = -float(np.vdot(vT, vdE).real) / (w_l * max(nT2, 1e-30))
                sf_cv = np.sqrt(c_dE) / (w_l * np.sqrt(max(nT2, 1e-30)))
                sf_bsys = np.sqrt(c_dE + c_bb_obs) / (w_l * np.sqrt(max(nT2, 1e-30)))
                f_pl = float((abs(vdE_r[0]) ** 2 + abs(vdE_r[-1]) ** 2) / np.vdot(vdE_r, vdE_r).real)
                info[l] = (DTT, DEE, DBB, f_sec, sf_cv, sf_bsys, f_pl)
            else:
                info[l] = (DTT,)
        th23 = float(np.rad2deg(np.arccos(np.clip(abs(np.dot(axes[2], axes[3])), 0, 1))))
        p23 = 1.0 - abs(float(np.dot(axes[2], axes[3])))
        if g4_pol[i] and "hmdiff" not in lbl:
            print(f"  {lbl:17s} | {info[2][0]:6.1f} | {info[3][0]:6.1f} | {th23:5.2f}d | {p23:.4f} | "
                  f"{info[2][1]:.4f}/{info[2][2]:.4f} | {info[3][1]:.4f}/{info[3][2]:.4f} | "
                  f"{info[3][3]:+5.2f}±{info[3][4]:.2f}/{info[3][5]:.2f} | {info[2][6]:.2f}/{info[3][6]:.2f}")
        elif "hmdiff" in lbl:
            print(f"  {lbl:17s} | {info[2][0]:6.2f} | {info[3][0]:6.2f} |    --- |    --- | "
                  f"{info[2][1]:.4f}/{info[2][2]:.4f} | {info[3][1]:.4f}/{info[3][2]:.4f} | {'(noise floor)':>14s} | {'---':>11s}")
        else:
            print(f"  {lbl:17s} | {info[2][0]:6.1f} | {info[3][0]:6.1f} | {th23:5.2f}d | {p23:.4f} | {'---':>13s} | {'---':>13s} | {'---':>14s} | {'---':>11s}")

    v2_sm = vec_l(g4_aT[lowl_labels.index("smica_R3_inp")], 2)
    v2_nsz = vec_l(g4_aT[lowl_labels.index("smica_nosz_inp")], 2)
    v3_sm = vec_l(g4_aT[lowl_labels.index("smica_R3_inp")], 3)
    v3_nsz = vec_l(g4_aT[lowl_labels.index("smica_nosz_inp")], 3)
    dD2_sz = 6.0 / (2 * np.pi) * float(np.vdot(v2_sm - v2_nsz, v2_sm - v2_nsz).real) / 5.0
    dD3_sz = 12.0 / (2 * np.pi) * float(np.vdot(v3_sm - v3_nsz, v3_sm - v3_nsz).real) / 7.0
    print(f"  tSZ shift on l=2,3 (SMICA - SMICA_noSZ): Delta D_2 = {dD2_sz:.2f} uK^2, Delta D_3 = {dD3_sz:.2f} uK^2")

    th_d, ph_d = np.deg2rad(90.0 - 48.253), np.deg2rad(264.021)
    beta_d = 1.23357e-3
    v2_dq = np.array([(8.0 * np.pi / 15.0) * (beta_d ** 2 * T_CMB_UK) * np.conj(sph_harm_y(2, m, th_d, ph_d)) for m in range(-2, 3)])
    D2_dq1 = 6.0 / (2 * np.pi) * float(np.vdot(v2_dq, v2_dq).real) / 5.0
    assert abs(D2_dq1 - (16.0 / 75.0) * (beta_d ** 2 * T_CMB_UK) ** 2) < 1e-10
    for nm, a, b in [
        ("SMICA PR3 - WMAP9", "smica_R3_inp", "wmap9_ilc"),
        ("Commander PR4 - WMAP9", "commander_R4_clip", "wmap9_ilc"),
        ("SEVEM PR4 - PR3", "sevem_R4_clip", "sevem_R3_inp"),
        ("Commander PR4 - PR3", "commander_R4_clip", "commander_R3_inp"),
        ("SEVEM PR4 - WMAP9", "sevem_R4_clip", "wmap9_ilc"),
    ]:
        dv = vec_l(g4_aT[lowl_labels.index(a)], 2) - vec_l(g4_aT[lowl_labels.index(b)], 2)
        q_fit = float(np.vdot(v2_dq, dv).real / np.vdot(v2_dq, v2_dq).real)
        cos_dq = float(np.vdot(v2_dq, dv).real / np.sqrt(np.vdot(v2_dq, v2_dq).real * np.vdot(dv, dv).real))
        dD2 = 6.0 / (2 * np.pi) * float(np.vdot(dv, dv).real) / 5.0
        print(f"  Kinetic DQ ({nm:19s}): Delta D_2={dD2:5.2f} uK^2, proj Q_eff={q_fit:+.3f}, cos={cos_dq:+.4f}")

    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL PC-000125 VERIFICATION CHECKS PASSED IN {elapsed:.2f}s (EXIT 0)")
    print("=" * 78)


if __name__ == "__main__":
    main()
