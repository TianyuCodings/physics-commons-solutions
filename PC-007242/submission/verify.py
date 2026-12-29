#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-007242 (PC-7242):
Common magnetic crossover scale for transport and thermodynamics in microscopic strange metals
(Large-N 2D Yukawa-SYK model).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
"""

import time
import numpy as np
from scipy import special, optimize, integrate, fft as sfft

GAMMA_E = 0.5772156649015329


# =============================================================================
# Core 2D-YSYK self-energy & thermodynamic functions
# =============================================================================
class YSYKModel:
    """
    Large-N 2D Yukawa-SYK model at QCP (Esterlis et al., PRB 103, 235129 (2021) Sec. VIII;
    Guo et al., PRB 109, 075162 (2024); Li et al., PRL 133, 186502 (2024)).
    Parameters:
      lam = N0 * g'^2 / (4 * pi * c^2)   (dimensionless Yukawa coupling)
      a0  = pi * s_f * N0^2 * g'^2        (boson Landau damping scale, c = 1)
      Lq  = UV momentum cutoff of boson
      fixed_delta_ratio: if None, use Esterlis self-consistent QCP thermal mass Delta(T)^2;
                         if float c_d, use fixed-ratio Delta(T)^2 = c_d * a0 * T.
      Gamma_el = 2 * pi * N0 * v^2        (elastic potential disorder rate; 0 for clean potential)
    """

    def __init__(self, lam=0.25, a0=1.0, Lq=4.0, fixed_delta_ratio=None, Gamma_el=0.0):
        self.lam = lam
        self.a0 = a0
        self.Lq = Lq
        self.fixed_delta_ratio = fixed_delta_ratio
        self.Gamma_el = Gamma_el

    def Delta2(self, T):
        if self.fixed_delta_ratio is not None:
            return self.fixed_delta_ratio * self.a0 * T
        y = np.log(self.a0 * np.exp(GAMMA_E) / (2.0 * np.pi * T))
        return np.pi * self.a0 * T * np.real(special.lambertw(y / np.pi)) / y

    @staticmethod
    def _lg_shift(d, b):
        """Accurate loggamma(b + d) - loggamma(b) with zero catastrophic cancellation even for |b| ~ 1e12."""
        if abs(b) > 1e3:
            invb = 1.0 / b
            psi0 = np.log(b) - 0.5 * invb - (1.0 / 12.0) * invb**2 + (1.0 / 120.0) * invb**4
            psi1 = invb + 0.5 * invb**2 + (1.0 / 6.0) * invb**3
            psi2 = -invb**2 - invb**3
            psi3 = 2.0 * invb**3
            return d * psi0 + 0.5 * d**2 * psi1 + (1.0 / 6.0) * d**3 * psi2 + (1.0 / 24.0) * d**4 * psi3
        return special.loggamma(b + d) - special.loggamma(b)

    @staticmethod
    def _psi_asymp(x):
        if abs(x) > 1e3:
            invx = 1.0 / x
            return np.log(x) - 0.5 * invx - (1.0 / 12.0) * invx**2 + (1.0 / 120.0) * invx**4
        return special.digamma(x)

    def Sigma_R(self, z, T):
        """Closed-form Carlsonian analytic continuation of Esterlis Matsubara self-energy."""
        d2 = self.Delta2(T)
        s_L = np.sqrt(self.a0**2 - 4.0 * self.Lq**2 + 0j)
        s_D = np.sqrt(self.a0**2 - 4.0 * d2 + 0j)
        rp_L = (self.a0 + s_L) / (4.0 * np.pi * T)
        rm_L = (self.a0 - s_L) / (4.0 * np.pi * T)
        rp_D = (self.a0 + s_D) / (4.0 * np.pi * T)
        rm_D = (self.a0 - s_D) / (4.0 * np.pi * T)
        d = -0.5 - 1j * np.asarray(z, dtype=np.complex128) / (2.0 * np.pi * T)
        term_sum = (
            self._lg_shift(d, 1.0 + rp_L)
            + self._lg_shift(d, 1.0 + rm_L)
            - self._lg_shift(d, 1.0 + rp_D)
            - self._lg_shift(d, 1.0 + rm_D)
        )
        return -1j * np.pi * self.lam * T * (np.log(self.Lq**2 / d2) + 2.0 * term_sum) - 0.5j * self.Gamma_el

    def Gamma_omega(self, x_arr, T):
        return -2.0 * np.imag(self.Sigma_R(np.asarray(x_arr) * T, T))

    def Z_mats0(self, T):
        d2 = self.Delta2(T)
        return 1.0 + self.lam * np.log(self.Lq**2 / d2) + self.Gamma_el / (2.0 * np.pi * T)

    def mstar_over_m(self, T):
        """Exact analytical derivative 1 - d Re Sigma^R(w, T) / dw at w = 0."""
        d2 = self.Delta2(T)
        s_L = np.sqrt(self.a0**2 - 4.0 * self.Lq**2 + 0j)
        s_D = np.sqrt(self.a0**2 - 4.0 * d2 + 0j)
        rp_L = (self.a0 + s_L) / (4.0 * np.pi * T)
        rm_L = (self.a0 - s_L) / (4.0 * np.pi * T)
        rp_D = (self.a0 + s_D) / (4.0 * np.pi * T)
        rm_D = (self.a0 - s_D) / (4.0 * np.pi * T)
        val = (
            self._psi_asymp(0.5 + rp_L)
            + self._psi_asymp(0.5 + rm_L)
            - self._psi_asymp(0.5 + rp_D)
            - self._psi_asymp(0.5 + rm_D)
        )
        return float(1.0 + self.lam * np.real(val))

    def w_tilde_mats(self, n_arr, T):
        wn = (2.0 * n_arr + 1.0) * np.pi * T
        d2 = self.Delta2(T)
        wt = np.empty_like(wn, dtype=np.float64)
        for i, n in enumerate(n_arr):
            m = np.arange(1, int(n) + 1, dtype=np.float64)
            Om = 2.0 * np.pi * T * m
            s = np.log(self.Lq**2 / d2) + 2.0 * np.sum(
                np.log((Om**2 + self.a0 * Om + self.Lq**2) / (Om**2 + self.a0 * Om + d2))
            )
            wt[i] = wn[i] + np.pi * self.lam * T * s + 0.5 * self.Gamma_el
        return wt

    def _F0_neg_per_sfN(self, T):
        # -F_0(T)/(s_f*N0*N*V) = (pi^2/6) * T^2 * (1 + lam * ln(Lq^2 / Delta(T)^2))
        return (np.pi**2 / 6.0) * T**2 * (1.0 + self.lam * np.log(self.Lq**2 / self.Delta2(T)))

    def S0_per_sfN(self, T):
        dT = 1e-4 * T
        return (self._F0_neg_per_sfN(T + dT) - self._F0_neg_per_sfN(T - dT)) / (2.0 * dT)

    def CV0_over_T_per_sfN(self, T):
        dT = 1e-4 * T
        return (
            self._F0_neg_per_sfN(T + dT) - 2.0 * self._F0_neg_per_sfN(T) + self._F0_neg_per_sfN(T - dT)
        ) / (dT**2)

    def dS_osc_env_ratio(self, T, wc):
        n_arr = np.arange(8)
        dT = 1e-4 * T

        def dom_amp(Tv):
            wt = self.w_tilde_mats(n_arr, Tv)
            return -2.0 * wc * Tv * np.sum(np.exp(-2.0 * np.pi * wt / wc))

        dS_amp = -(dom_amp(T + dT) - dom_amp(T - dT)) / (2.0 * dT)
        return abs(dS_amp) / self.S0_per_sfN(T)

    def dCV_osc_env_ratio(self, T, wc):
        n_arr = np.arange(8)
        dT = 1e-4 * T

        def dom_amp(Tv):
            wt = self.w_tilde_mats(n_arr, Tv)
            return -2.0 * wc * Tv * np.sum(np.exp(-2.0 * np.pi * wt / wc))

        dCVT_amp = -(dom_amp(T + dT) - 2.0 * dom_amp(T) + dom_amp(T - dT)) / (dT**2)
        return abs(dCVT_amp) / self.CV0_over_T_per_sfN(T)


# =============================================================================
# Square-lattice C4 Chambers harmonics & Hofstadter Kubo-Bastin conductivity
# =============================================================================
def chambers_c4_harmonics(mu, n_phi=4096):
    thetas = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    r = np.full_like(thetas, np.arccos(-mu / 4.0) * 1.1)
    ct, st = np.cos(thetas), np.sin(thetas)
    for _ in range(25):
        kx, ky = r * ct, r * st
        f = -2.0 * (np.cos(kx) + np.cos(ky)) - mu
        df = 2.0 * (np.sin(kx) * ct + np.sin(ky) * st)
        r -= f / df
    kx, ky = r * ct, r * st
    vx, vy = 2.0 * np.sin(kx), 2.0 * np.sin(ky)
    dt_orb = (r**2) / (kx * vx + ky * vy)
    dtheta = 2.0 * np.pi / n_phi
    T_orb = np.sum(dt_orb) * dtheta
    N0 = T_orb / (4.0 * np.pi**2)
    m_cyc = T_orb / (2.0 * np.pi)
    dt_mid = 0.5 * (dt_orb + np.roll(dt_orb, 1))
    phi_c = (2.0 * np.pi / T_orb) * np.cumsum(dt_mid) * dtheta
    phi_c -= phi_c[0]
    v_plus = vx + 1j * vy
    ms = np.arange(-47, 50, 4)
    w = dt_orb * dtheta / T_orb
    v_m = np.array([np.sum(w * v_plus * np.exp(-1j * m * phi_c)) for m in ms])
    assert np.max(np.abs(np.imag(v_m))) < 1e-12
    v_m = np.real(v_m)
    S = {p: np.sum((ms.astype(float) ** p) * (v_m**2)) for p in [-2, -1, 0, 1, 2, 3]}
    c_rho = S[2] / S[0] - (S[1] / S[0]) ** 2
    sat_rho = (S[0] * S[-2]) / (S[-1] ** 2) - 1.0
    c_H = S[3] / S[1] - S[2] / S[0]
    sat_H = (S[1] * S[-2]) / (S[0] * S[-1]) - 1.0
    # Electron density per spin n_fill = area inside Fermi contour / (2*pi)^2
    area_fs = 0.5 * np.sum(r**2) * dtheta
    n_fill = area_fs / (4.0 * np.pi**2)
    return {
        "mu": mu, "n_fill": n_fill, "N0": N0, "m_cyc": m_cyc, "ms": ms, "v_m": v_m,
        "c_rho": c_rho, "sat_rho": sat_rho, "c_H": c_H, "sat_H": sat_H,
    }


def chambers_sigma_const_gamma(ch, B, Gamma, s_f=2):
    wc = B / ch["m_cyc"]
    s_cplx = s_f * ch["N0"] * 0.5 * np.sum(ch["v_m"] ** 2 / (Gamma - 1j * ch["ms"] * wc))
    return float(np.real(s_cplx)), float(np.imag(s_cplx)), wc


def hofstadter_kubo_bastin(mu, q, Gamma, nk=8, s_f=2):
    eta = 0.5 * Gamma
    B = 2.0 * np.pi / q
    kxs = (np.arange(nk) + 0.5) * (2.0 * np.pi / (q * nk))
    kys = (np.arange(nk) + 0.5) * (2.0 * np.pi / nk)
    m_idx = np.arange(q)
    weight = 1.0 / (q * nk * nk)
    rows = np.arange(q)
    cols_p = (rows + 1) % q
    cols_m = (rows - 1) % q
    mask = ~np.eye(q, dtype=bool)
    sxx_acc = 0.0
    sxy_acc = 0.0

    def F_mat(P, Q, use_mask=False):
        d = P - Q
        mp = mu - P
        mq = mu - Q
        if use_mask:
            d_safe = np.where(mask, d, 1.0)
            out = -1.0 / (d_safe * mp) + np.log(mq / mp) / (d_safe * d_safe)
            return np.where(mask, out, 0.0)
        return -1.0 / (d * mp) + np.log(mq / mp) / (d * d)

    for kx in kxs:
        ep = np.exp(1j * kx)
        em = np.conj(ep)
        H_off = np.zeros((q, q), dtype=np.complex128)
        H_off[rows, cols_p] = -ep
        H_off[rows, cols_m] = -em
        vx = np.zeros((q, q), dtype=np.complex128)
        vx[rows, cols_p] = -1j * ep
        vx[rows, cols_m] = +1j * em
        for ky in kys:
            H = H_off.copy()
            H[rows, rows] = -2.0 * np.cos(ky + B * m_idx)
            evals, evecs = np.linalg.eigh(H)
            vx_e = evecs.conj().T @ vx @ evecs
            vy_diag = 2.0 * np.sin(ky + B * m_idx)
            vy_e = evecs.conj().T @ (vy_diag[:, None] * evecs)
            imG = -eta / ((mu - evals) ** 2 + eta**2)
            sxx_acc += np.sum(np.abs(vx_e) ** 2 * (imG[:, None] * imG[None, :]))
            pa = evals - 1j * eta
            pa_c = evals + 1j * eta
            p1, p2 = pa[:, None], pa[None, :]
            p1c, p2c = pa_c[:, None], pa_c[None, :]
            B_mat = -F_mat(p1, p2, True) + F_mat(p1, p2c) + F_mat(p2c, p1) - F_mat(p2c, p1c, True)
            sxy_acc += np.real(np.sum((vx_e * vy_e.T) * B_mat))

    return (s_f / np.pi) * weight * sxx_acc, (s_f / (2.0 * np.pi)) * weight * sxy_acc, B


_GL_X, _GL_W = np.polynomial.legendre.leggauss(96)
_X_GRID = 24.0 * _GL_X
_W_THERM = 24.0 * _GL_W / (4.0 * np.cosh(0.5 * _X_GRID) ** 2)


def chambers_transport_deviations(model, ch, T, wc):
    Gams = model.Gamma_omega(_X_GRID, T)
    ms = ch["ms"][None, :]
    v2 = (ch["v_m"] ** 2)[None, :]
    S0_v = np.sum(v2)
    S1_v = np.sum(ms * v2)
    invG_avg = np.sum(_W_THERM / Gams)
    invG2_avg = np.sum(_W_THERM / (Gams**2))
    sxx0 = 0.5 * S0_v * invG_avg
    sxy_lin_per_wc = 0.5 * S1_v * invG2_avg
    rxx0 = 1.0 / sxx0
    wccotH0 = sxx0 / sxy_lin_per_wc

    denom = Gams[:, None] - 1j * ms * wc
    s_cplx = 0.5 * np.sum(_W_THERM[:, None] * v2 / denom)
    sxx, sxy = float(np.real(s_cplx)), float(np.imag(s_cplx))
    rxx = sxx / (sxx**2 + sxy**2)
    wccotH = wc * sxx / sxy
    return (rxx - rxx0) / rxx0, (wccotH - wccotH0) / wccotH0, float(1.0 / invG_avg)


def const_gamma_dev(ch, u):
    s = 0.5 * np.sum(ch["v_m"] ** 2 / (1.0 - 1j * ch["ms"] * u))
    s0 = 0.5 * np.sum(ch["v_m"] ** 2)
    s1 = 0.5 * np.sum(ch["ms"] * ch["v_m"] ** 2)
    rxx = np.real(s) / (np.abs(s) ** 2)
    dmr = float(rxx * s0 - 1.0)
    dH = float((u * np.real(s) / np.imag(s)) / (s0 / s1) - 1.0)
    return dmr, dH


# =============================================================================
# Full self-consistent finite-B Matsubara 2D-YSYK solver (Euler-reflection LL)
# =============================================================================
def stirling_loggamma_diff(x):
    x = np.asarray(x, dtype=np.complex128)
    out = np.empty_like(x)
    big = np.abs(x) > 25.0
    if np.any(big):
        xb = x[big]
        inv = 1.0 / xb
        inv2 = inv * inv
        out[big] = inv * (-1.0 / 24.0 + inv2 * (7.0 / 2880.0 + inv2 * (-31.0 / 40320.0 + inv2 * 127.0 / 215040.0)))
    if np.any(~big):
        xs = x[~big]
        out[~big] = special.loggamma(0.5 + xs) - (xs * np.log(xs) - xs + 0.5 * np.log(2.0 * np.pi))
    return out


def digamma_half_diff(x):
    x = np.asarray(x, dtype=np.complex128)
    out = np.empty_like(x)
    big = np.abs(x) > 25.0
    if np.any(big):
        xb = x[big]
        inv2 = 1.0 / (xb * xb)
        out[big] = inv2 * (1.0 / 24.0 + inv2 * (-7.0 / 960.0 + inv2 * (31.0 / 8064.0 - inv2 * 127.0 / 30720.0)))
    if np.any(~big):
        xs = x[~big]
        out[~big] = special.digamma(0.5 + xs) - np.log(xs)
    return out


def G_loc_exact_B(z, wc, W, N_dos):
    G0 = N_dos * np.log(z / (z - W))
    if wc == 0.0:
        return G0
    dG_sm = N_dos * (digamma_half_diff(z / wc) - digamma_half_diff((W - z) / wc))
    sgn = np.sign(np.imag(z))
    q = np.exp(2j * np.pi * sgn * z / wc)
    dG_osc = 2j * np.pi * N_dos * sgn * (q / (1.0 + q))
    return G0 + dG_sm + dG_osc


def delta_det_B_per_w(z, wc, W):
    if wc == 0.0:
        return np.zeros_like(z)
    sgn = np.sign(np.imag(z))
    q = np.exp(2j * np.pi * sgn * z / wc)
    return wc * (stirling_loggamma_diff((W - z) / wc) + stirling_loggamma_diff(z / wc) + np.log1p(q))


def solve_ysyk_discrete_B(T, wc, gp, ginv_c, M=4096, W=8.0, mu=4.0, Lq=4.0, s_f=2, Sig_init=None):
    N_dos = 1.0 / (2.0 * np.pi)
    n_ord = np.fft.fftfreq(M, d=1.0 / M)
    wn_ord = (2.0 * n_ord + 1.0) * np.pi * T
    Wn = 2.0 * np.pi * T * n_ord
    tau_idx = np.arange(M)
    phase_f = np.exp(-1j * np.pi * tau_idx / M)
    Sig = -1j * 0.1 * np.sign(wn_ord) if Sig_init is None else Sig_init.copy()

    for _ in range(1000):
        z = 1j * wn_ord + mu - Sig
        G_w = G_loc_exact_B(z, wc, W, N_dos)
        G_pos_tau = T * sfft.fft(G_w) * phase_f
        G_mtau = T * M * sfft.ifft(G_w) * np.conj(phase_f)
        Pi_w = np.real((1.0 / T) * sfft.ifft(-s_f * gp**2 * G_pos_tau * G_mtau))
        Pi0 = Pi_w[0]
        Pi_bar = Pi_w - Pi0

        def res(d2):
            denom = Wn**2 + d2 - Pi_bar
            return T * np.sum((1.0 / (4.0 * np.pi)) * np.log((denom + Lq**2) / denom)) - ginv_c

        Delta2 = optimize.brentq(res, 1e-14, 100.0) if res(1e-14) > 0 else 1e-14
        denom = Wn**2 + Delta2 - Pi_bar
        D_w = (1.0 / (4.0 * np.pi)) * np.log((denom + Lq**2) / denom)
        D_tau = np.real(T * sfft.fft(D_w))
        Sig_new = (1.0 / T) * sfft.ifft(gp**2 * G_pos_tau * D_tau * np.conj(phase_f))
        err = float(np.max(np.abs(Sig_new - Sig)))
        Sig = 0.4 * Sig_new + 0.6 * Sig
        if err < 1e-12:
            break

    z = 1j * wn_ord + mu - Sig
    z0 = 1j * wn_ord + mu
    H_diff = ((W - z) * np.log(W - z) + z * np.log(-z)) - ((W - z0) * np.log(W - z0) + z0 * np.log(-z0))
    det_B = delta_det_B_per_w(z, wc, W)
    Om_F = -s_f * T * np.sum(np.real(N_dos * (H_diff + det_B) + Sig * G_w))
    A = Wn**2 + Delta2 - Pi_bar
    A_ref = Wn**2 + 1.0

    def bos_log(X):
        return (1.0 / (4.0 * np.pi)) * ((X + Lq**2) * np.log(X + Lq**2) - X * np.log(X) - Lq**2)

    Om_B = 0.5 * T * np.sum(bos_log(A) - bos_log(A_ref)) - 0.5 * (Delta2 + Pi0) * ginv_c
    return {
        "Om": float(Om_F + Om_B), "Delta2": float(Delta2), "ImSig0": float(np.imag(Sig[0])),
        "Sig": Sig, "wn_ord": wn_ord, "err": err,
    }


def sdh_k1_parabolic_env(model, T, wc):
    """Exact Guo et al. (PRB 109, 075162 (2024)) Eq. (2.49) k=1 SdH oscillation envelope."""
    Z = model.Z_mats0(T)
    X_est = 2.0 * np.pi**2 * T * Z / wc
    Npts = min(120001, max(4001, int(500 * max(1.0, X_est))))
    xs = np.linspace(-18.0, 18.0, Npts)
    dx = xs[1] - xs[0]
    zs = xs * T
    Sig = model.Sigma_R(zs, T)
    Sr, Si = np.real(Sig), -np.imag(Sig)
    w = 1.0 / (4.0 * np.cosh(0.5 * xs) ** 2)
    K = 2.0 * Si / (wc**2 + 4.0 * Si**2)
    s0 = np.sum(w * K) * dx
    osc = np.sum(w * K * np.cos(2.0 * np.pi * (zs - Sr) / wc) * np.exp(-2.0 * np.pi * Si / wc)) * dx
    return float(abs(2.0 * osc / s0)), float(X_est)


def main():
    t0 = time.time()
    print("=" * 88)
    print("VERIFICATION OF PC-007242 (PC-7242): 2D YUKAWA-SYK MAGNETIC CROSSOVER SCALES")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # MODULE 1: Exact loggamma analytic continuation & real-vs-Matsubara dichotomy
    # -------------------------------------------------------------------------
    print("\n[MODULE 1] Exact loggamma analytic continuation & real-axis vs Matsubara dichotomy")
    model = YSYKModel(lam=0.25, a0=1.0, Lq=4.0)
    T_chk = 1e-3
    n_test = np.array([0, 1, 5, 20])
    wn_test = (2.0 * n_test + 1.0) * np.pi * T_chk
    wt_sum = model.w_tilde_mats(n_test, T_chk)
    wt_lg = wn_test - np.imag(model.Sigma_R(1j * wn_test, T_chk))
    max_lg_err = float(np.max(np.abs(wt_sum - wt_lg)))
    print(f"  Max |wt_sum - wt_loggamma| at T={T_chk:.0e}, n={[int(x) for x in n_test]}: {max_lg_err:.3e}")
    assert max_lg_err < 1e-12

    print("  Real-axis Gamma(0,T)/(2*pi*lam*T) vs ln(2*a0*T/Delta^2) and Z_mats0 vs m*/m:")
    for T in [1e-2, 1e-4, 1e-6, 1e-8, 1e-10]:
        g0_norm = float(model.Gamma_omega(np.array([0.0]), T)[0]) / (2.0 * np.pi * model.lam * T)
        L1 = np.log(2.0 * model.a0 * T / model.Delta2(T))
        Zm = model.Z_mats0(T)
        ms = model.mstar_over_m(T)
        ms_an = 1.0 + model.lam * (np.log(model.Lq**2 / (2.0 * np.pi * model.a0 * T)) + GAMMA_E + 2.0 * np.log(2.0))
        print(f"    T={T:7.0e}: g0={g0_norm:.5f}, L1={L1:.5f} (diff={g0_norm-L1:+.4f}) | Z0={Zm:.4f}, m*/m={ms:.4f} (an={ms_an:.4f})")
        if T <= 1e-4:
            assert abs(ms - ms_an) < 0.08

    # -------------------------------------------------------------------------
    # MODULE 2: Square-lattice C4 Chambers harmonics vs microscopic Hofstadter Kubo-Bastin
    # -------------------------------------------------------------------------
    print("\n[MODULE 2] Square-lattice C4 Chambers harmonics & Hofstadter Kubo-Bastin check")
    chs = {}
    for mu in [-0.2, -0.5, -1.0, -2.0]:
        ch = chambers_c4_harmonics(mu)
        chs[mu] = ch
        print(
            f"  mu={mu:5.1f}t (n={ch['n_fill']:.4f}): N0={ch['N0']:.5f}, m_cyc={ch['m_cyc']:.5f}, "
            f"c_rho={ch['c_rho']:.4f}, sat_rho={ch['sat_rho']*100:6.2f}%, "
            f"c_H={ch['c_H']:+.4f}, sat_H={ch['sat_H']*100:+6.2f}%"
        )

    # Compare exact microscopic Hofstadter lattice Kubo-Bastin (q=60, mu=-0.5) against C4 Chambers
    ch05 = chs[-0.5]
    q_hof = 60
    B_hof = 2.0 * np.pi / q_hof
    wc_hof = B_hof / ch05["m_cyc"]
    sxx0_c, _, _ = chambers_sigma_const_gamma(ch05, 0.0, 1.0)
    _, sxy_t, _ = chambers_sigma_const_gamma(ch05, 1e-6, 1.0)
    Bcot0_per_G = 1e-6 * sxx0_c / sxy_t
    print(f"  Microscopic Hofstadter Kubo-Bastin vs C4 Chambers (mu=-0.5t, q={q_hof}, wc={wc_hof:.5f}):")
    for u_val in [0.25, 0.50]:
        Gam = wc_hof / u_val
        sxx_c, sxy_c, _ = chambers_sigma_const_gamma(ch05, B_hof, Gam)
        sxx_h, sxy_h, _ = hofstadter_kubo_bastin(-0.5, q_hof, Gam, nk=8)
        sxy_h_abs = abs(sxy_h)
        rxx_c = sxx_c / (sxx_c**2 + sxy_c**2)
        rxx_h = sxx_h / (sxx_h**2 + sxy_h_abs**2)
        rxx_0 = Gam / sxx0_c
        dmr_c, dmr_h = (rxx_c - rxx_0) / rxx_0, (rxx_h - rxx_0) / rxx_0
        dH_c = (B_hof * sxx_c / sxy_c) / (Gam * Bcot0_per_G) - 1.0
        dH_h = (B_hof * sxx_h / sxy_h_abs) / (Gam * Bcot0_per_G) - 1.0
        print(
            f"    u={u_val:.2f}: sxx_H/sxx_C={sxx_h/sxx_c:.5f}, |sxy_H/sxy_C|={sxy_h_abs/sxy_c:.5f} | "
            f"dMR [C={dmr_c:+.5f}, H={dmr_h:+.5f}] | d(BcotH) [C={dH_c:+.5f}, H={dH_h:+.5f}]"
        )
        assert abs(sxx_h / sxx_c - 1.0) < 0.01
        assert abs(sxy_h_abs / sxy_c - 1.0) < 0.02

    # -------------------------------------------------------------------------
    # MODULE 3: Full nonlinear self-consistent finite-B Matsubara 2D-YSYK thermodynamics
    # -------------------------------------------------------------------------
    print("\n[MODULE 3] Full self-consistent finite-B Matsubara 2D-YSYK thermodynamics")
    # 3a. Verify Euler-reflection Landau-level formulas against explicit LL sums
    W_t, mu_t, wc_t, N_t = 8.0, 4.0, 0.2, 1.0 / (2.0 * np.pi)
    En_t = (np.arange(int(round(W_t / wc_t))) + 0.5) * wc_t
    z_t = np.array([mu_t + 0.05j, mu_t - 0.05j, mu_t + 0.5j, mu_t + 3.0j])
    G_dir = N_t * wc_t * np.sum(1.0 / (z_t[:, None] - En_t[None, :]), axis=1)
    G_err = float(np.max(np.abs(G_dir - G_loc_exact_B(z_t, wc_t, W_t, N_t))))
    det_dir = wc_t * np.sum(np.log(En_t[None, :] - z_t[:, None]), axis=1)
    det_int = (W_t - z_t) * np.log(W_t - z_t) - (W_t - z_t) - ((-z_t) * np.log(-z_t) + z_t)
    det_err = float(np.max(np.abs(np.real(det_dir - det_int - delta_det_B_per_w(z_t, wc_t, W_t)))))
    print(f"  Euler-reflection LL check: max|G_err|={G_err:.2e}, max|det_err|={det_err:.2e}")
    assert G_err < 1e-13 and det_err < 1e-13

    # 3b. Full self-consistent discrete saddle point (gp=4.0, lam=0.20264, M=4096)
    gp_sc = 4.0
    a0_sc = 2.0 * np.pi * N_t**2 * gp_sc**2
    M_sc = 4096
    y01 = np.log(a0_sc * np.exp(GAMMA_E) / (2.0 * np.pi * 0.01))
    d2_target = np.pi * a0_sc * 0.01 * np.real(special.lambertw(y01 / np.pi)) / y01
    ginv_c = optimize.brentq(
        lambda g: solve_ysyk_discrete_B(0.01, 0.0, gp_sc, g, M=M_sc)["Delta2"] - d2_target,
        0.15, 0.45, xtol=1e-9,
    )
    print(f"  Self-consistent QCP (gp={gp_sc}, lam={gp_sc**2/(8*np.pi**2):.5f}, M={M_sc}): ginv_c={ginv_c:.8f}")

    # Hellmann-Feynman stationarity check at T=0.018, wc=0.20
    T_hf, wc_hf, dwc = 0.018, 0.20, 1e-5
    rm = solve_ysyk_discrete_B(T_hf, wc_hf - dwc, gp_sc, ginv_c, M=M_sc)
    r0 = solve_ysyk_discrete_B(T_hf, wc_hf,       gp_sc, ginv_c, M=M_sc, Sig_init=rm["Sig"])
    rp = solve_ysyk_discrete_B(T_hf, wc_hf + dwc, gp_sc, ginv_c, M=M_sc, Sig_init=r0["Sig"])
    dOm_full = (rp["Om"] - rm["Om"]) / (2.0 * dwc)
    z0_hf = 1j * r0["wn_ord"] + 4.0 - r0["Sig"]
    ddet_dwc = (delta_det_B_per_w(z0_hf, wc_hf + dwc, 8.0) - delta_det_B_per_w(z0_hf, wc_hf - dwc, 8.0)) / (2.0 * dwc)
    dOm_part = -2.0 * T_hf * np.sum(np.real(N_t * ddet_dwc))
    hf_rel_err = abs(dOm_full - dOm_part) / abs(dOm_part)
    print(f"  Hellmann-Feynman stationarity: dOm/dwc={dOm_full:+.8e}, partial={dOm_part:+.8e}, rel_err={hf_rel_err:.2e}")
    assert hf_rel_err < 5e-4

    # Symmetric C=+1 (mu/wc=20.0) and C=-1 (mu/wc=20.5) self-consistent dS & boson-mass backreaction
    print("  Self-consistent dS vs explicit LK & boson-mass backreaction (M=4096):")
    for label, wc_sc, c_sgn in [("C=+1", 4.0 / 20.0, +1.0), ("C=-1", 4.0 / 20.5, -1.0)]:
        for T_sc in [0.036, 0.022]:
            dT = 0.0004
            r0m = solve_ysyk_discrete_B(T_sc - dT, 0.0,   gp_sc, ginv_c, M=M_sc)
            r00 = solve_ysyk_discrete_B(T_sc,      0.0,   gp_sc, ginv_c, M=M_sc, Sig_init=r0m["Sig"])
            r0p = solve_ysyk_discrete_B(T_sc + dT, 0.0,   gp_sc, ginv_c, M=M_sc, Sig_init=r00["Sig"])
            rBm = solve_ysyk_discrete_B(T_sc - dT, wc_sc, gp_sc, ginv_c, M=M_sc, Sig_init=r0m["Sig"])
            rB0 = solve_ysyk_discrete_B(T_sc,      wc_sc, gp_sc, ginv_c, M=M_sc, Sig_init=r00["Sig"])
            rBp = solve_ysyk_discrete_B(T_sc + dT, wc_sc, gp_sc, ginv_c, M=M_sc, Sig_init=r0p["Sig"])
            dS_full = -((rBp["Om"] - r0p["Om"]) - (rBm["Om"] - r0m["Om"])) / (2.0 * dT)

            def dOm_exp(r_ref, Tv):
                zz = 1j * r_ref["wn_ord"] + 4.0 - r_ref["Sig"]
                return -2.0 * Tv * np.sum(np.real(N_t * delta_det_B_per_w(zz, wc_sc, 8.0)))

            dS_exp = -(dOm_exp(r0p, T_sc + dT) - dOm_exp(r0m, T_sc - dT)) / (2.0 * dT)
            w0 = np.pi * T_sc - r00["ImSig0"]
            X_sc = 2.0 * np.pi * w0 / wc_sc
            d2_pred = r00["Delta2"] + c_sgn * 4.0 * np.pi * a0_sc * T_sc * np.exp(-X_sc)
            print(
                f"    {label}, T={T_sc:.3f} (X={X_sc:.2f}): D2(0)={r00['Delta2']:.4e}, D2(B)={rB0['Delta2']:.4e} "
                f"(pred={d2_pred:.4e}) | dS_full={dS_full:+.5e}, dS_LK={dS_exp:+.5e}, ratio={dS_full/dS_exp:.4f}"
            )
            if T_sc == 0.036:
                assert abs(dS_full / dS_exp - 1.0) < 0.02

    # Verify self-regulation (Delta2 > 0) at C=-1, T=0.010
    r0_low = solve_ysyk_discrete_B(0.010, 0.0,       gp_sc, ginv_c, M=M_sc)
    rB_low = solve_ysyk_discrete_B(0.010, 4.0 / 20.5, gp_sc, ginv_c, M=M_sc, Sig_init=r0_low["Sig"])
    Z0_l = (np.pi * 0.010 - r0_low["ImSig0"]) / (np.pi * 0.010)
    ZB_l = (np.pi * 0.010 - rB_low["ImSig0"]) / (np.pi * 0.010)
    print(f"  Self-regulation check (C=-1, T=0.010): D2(0)={r0_low['Delta2']:.4e} -> D2(B)={rB_low['Delta2']:.4e}, Z(0)={Z0_l:.3f} -> Z(B)={ZB_l:.3f}")
    assert rB_low["Delta2"] > 0.0 and ZB_l > Z0_l and rB_low["err"] < 1e-11

    # 3c. Smooth O(wc^2) susceptibility thermal derivative dI/dT check (confirming T_sm ~ B^2 lnln/ln^2)
    mu_sm = 4.0

    def smooth_I(T, w_cut=200.0):
        n_max = int(w_cut / (2.0 * np.pi * T))
        wn = (2.0 * np.arange(n_max, dtype=np.float64) + 1.0) * np.pi * T
        Sig = model.Sigma_R(1j * wn, T)
        wt = wn - np.imag(Sig)
        w_last = 2.0 * n_max * np.pi * T
        return float(2.0 * T * np.sum(2.0 * mu_sm / (mu_sm**2 + wt**2)) + (2.0 / np.pi) * np.arctan(mu_sm / w_last))

    dIdT_vals = []
    for T_sm in [0.02, 0.01, 0.005]:
        dT = 0.02 * T_sm
        dIdT = (smooth_I(T_sm + dT) - smooth_I(T_sm - dT)) / (2.0 * dT)
        dIdT_vals.append(dIdT)
    print(f"  Smooth Landau/Pauli dI/dT at T=[0.02, 0.01, 0.005]: {[round(v, 6) for v in dIdT_vals]} (vanishes ~ -1/ln(1/T))")
    assert abs(dIdT_vals[2]) < abs(dIdT_vals[1]) < abs(dIdT_vals[0])

    # -------------------------------------------------------------------------
    # MODULE 4: Main Crossover Table — Square-Lattice QCP across 8 decades of wc
    # -------------------------------------------------------------------------
    print("\n[MODULE 4] Square-lattice QCP crossover scales (mu=-0.2t, lam=0.25, delta=0.05)")
    ch02 = chs[-0.2]
    delta = 0.05
    u_star_rho = optimize.brentq(lambda u: const_gamma_dev(ch02, u)[0] - delta, 1e-4, 10.0)
    u_star_H = optimize.brentq(lambda u: abs(const_gamma_dev(ch02, u)[1]) - delta, 1e-4, 10.0)
    X_star_S = optimize.brentq(lambda X: 12.0 * (1.0 - 1.0 / X) * np.exp(-X) - delta, 2.0, 20.0)
    X_star_CV = optimize.brentq(lambda X: 12.0 * (X - 2.0) * np.exp(-X) - delta, 3.0, 25.0)
    print(f"  Thresholds (delta={delta}): u*_rho={u_star_rho:.6f}, u*_H={u_star_H:.6f}, X*_S={X_star_S:.6f}, X*_CV={X_star_CV:.6f}")
    print(f"  {'wc':>8s} | {'T_tr,rho':>10s} {'T_tr,H':>10s} {'T_th,S':>10s} {'T_th,CV':>10s} | {'T_thS/T_trR':>11s} {'pred':>10s} {'err':>7s} | {'alpha_Pl':>8s}")

    wcs = [1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9]
    ratios_reg1 = []
    for wc in wcs:
        T_tr_r = float(np.exp(optimize.brentq(
            lambda lT: chambers_transport_deviations(model, ch02, np.exp(lT), wc)[0] - delta,
            np.log(wc * 1e-4), np.log(wc * 1e2),
        )))
        T_tr_h = float(np.exp(optimize.brentq(
            lambda lT: abs(chambers_transport_deviations(model, ch02, np.exp(lT), wc)[1]) - delta,
            np.log(wc * 1e-4), np.log(wc * 1e2),
        )))
        T_th_s = float(np.exp(optimize.brentq(
            lambda lT: model.dS_osc_env_ratio(np.exp(lT), wc) - delta,
            np.log(wc * 1e-3), np.log(wc * 1.0),
        )))
        T_th_cv = float(np.exp(optimize.brentq(
            lambda lT: model.dCV_osc_env_ratio(np.exp(lT), wc) - delta,
            np.log(wc * 1e-3), np.log(wc * 1.0),
        )))
        _, _, Gam_tr = chambers_transport_deviations(model, ch02, T_tr_r, 1e-20)
        Z_th = model.Z_mats0(T_th_s)
        pred_r = (X_star_S * u_star_rho / (2.0 * np.pi**2)) * (Gam_tr / T_tr_r) / Z_th
        act_r = T_th_s / T_tr_r
        rel_e = (act_r / pred_r - 1.0) * 100.0
        alpha_pl = (Gam_tr / T_tr_r) / model.mstar_over_m(T_tr_r)
        ratios_reg1.append(act_r)
        print(
            f"  {wc:8.1e} | {T_tr_r:10.4e} {T_tr_h:10.4e} {T_th_s:10.4e} {T_th_cv:10.4e} | "
            f"{act_r:11.6f} {pred_r:10.6f} {rel_e:+6.2f}% | {alpha_pl:8.5f}"
        )
        assert abs(rel_e) < 4.5
    # Verify strictly monotonic decrease of T_th,S / T_tr,rho as B -> 0
    assert all(ratios_reg1[i + 1] < ratios_reg1[i] for i in range(len(ratios_reg1) - 1))
    assert ratios_reg1[-1] / ratios_reg1[0] < 0.72

    # Also verify local log-derivative criterion |d ln rho / d ln T - d ln rho0 / d ln T| = 0.05 gives same scaling
    print("  Local log-derivative criterion check (|Delta d ln rho_xx / d ln T| = 0.05 vs |Delta d ln S / d ln T| = 0.05):")
    ratios_logd = []
    for wc in [1e-3, 1e-6, 1e-9]:
        def logd_rho_diff(lT):
            T = np.exp(lT)
            dl = 1e-3
            r_p = 1.0 + chambers_transport_deviations(model, ch02, np.exp(lT + dl), wc)[0]
            r_m = 1.0 + chambers_transport_deviations(model, ch02, np.exp(lT - dl), wc)[0]
            return abs((np.log(r_p) - np.log(r_m)) / (2.0 * dl)) - 0.05

        # On cooling, |Delta d ln rho_xx / d ln T| rises from 0 at high T to a peak (~0.25) near u ~ 0.35
        # (T ~ 0.8*wc) before returning to 0 in the saturated u >> 1 limit; bracket the high-T onset:
        T_tr_ld = float(np.exp(optimize.brentq(logd_rho_diff, np.log(wc * 0.7), np.log(wc * 1e2))))
        # Note: Delta (d ln S / d ln T) = (C_V,osc/T)/(C_V,0/T) * (C_V,0/S_0) ~ dCV_osc_env_ratio!
        T_th_ld = float(np.exp(optimize.brentq(
            lambda lT: model.dCV_osc_env_ratio(np.exp(lT), wc) - 0.05,
            np.log(wc * 1e-3), np.log(wc * 1.0),
        )))
        ratios_logd.append(T_th_ld / T_tr_ld)
        print(f"    wc={wc:.0e}: T_tr(logd)={T_tr_ld:.4e}, T_th(logd)={T_th_ld:.4e}, ratio={T_th_ld/T_tr_ld:.6f}")
    assert ratios_logd[2] < ratios_logd[1] < ratios_logd[0]

    # Discontinuous fraction-threshold jump at mu=-0.5t (sat_rho = 16.67%)
    print(f"  Fraction-threshold discontinuity at mu=-0.5t (sat_rho={ch05['sat_rho']*100:.2f}%):")
    wc_jmp = 1e-5
    T_tr_5pct = float(np.exp(optimize.brentq(
        lambda lT: chambers_transport_deviations(model, ch05, np.exp(lT), wc_jmp)[0] - 0.05,
        np.log(wc_jmp * 1e-4), np.log(wc_jmp * 1e2),
    )))
    # Check k=0 MR at T = 1e-9 (deep u >> 1) stays strictly below 0.25
    dmr_sat_chk, _, _ = chambers_transport_deviations(model, ch05, 1e-9, wc_jmp)
    # For delta = 0.25 > sat_rho = 16.67%, k=1 SdH must provide the remaining >= 0.0833 -> T_tr jumps down to SdH scale!
    T_sdh_25 = float(np.exp(optimize.brentq(
        lambda lT: sdh_k1_parabolic_env(model, np.exp(lT), wc_jmp)[0] - (0.25 - ch05["sat_rho"]),
        np.log(wc_jmp * 1e-4), np.log(wc_jmp * 0.5),
    )))
    print(
        f"    wc={wc_jmp:.0e}: delta=0.05 -> T_tr={T_tr_5pct:.4e} (k=0 Chambers); "
        f"k=0 max MR at u>>1 is {dmr_sat_chk*100:.2f}% < 25%; delta=0.25 -> T_tr~{T_sdh_25:.4e} (k=1 SdH, {T_tr_5pct/T_sdh_25:.1f}x jump!)"
    )
    assert dmr_sat_chk < 0.20 and T_tr_5pct / T_sdh_25 > 25.0

    # -------------------------------------------------------------------------
    # MODULE 5: Fixed-ratio critical boson Delta^2 = 0.5*a0*T (strictly T-linear rho_xx)
    # -------------------------------------------------------------------------
    print("\n[MODULE 5] Fixed-ratio critical boson Delta^2 = 0.5*a0*T (strictly T-linear rho_xx, mu=-0.2t)")
    model_lin = YSYKModel(lam=0.25, a0=1.0, Lq=4.0, fixed_delta_ratio=0.5)
    ratios_lin = []
    for wc in [1e-3, 1e-5, 1e-7, 1e-9]:
        T_tr_l = float(np.exp(optimize.brentq(
            lambda lT: chambers_transport_deviations(model_lin, ch02, np.exp(lT), wc)[0] - delta,
            np.log(wc * 1e-4), np.log(wc * 1e2),
        )))
        T_th_l = float(np.exp(optimize.brentq(
            lambda lT: model_lin.dS_osc_env_ratio(np.exp(lT), wc) - delta,
            np.log(wc * 1e-3), np.log(wc * 1.0),
        )))
        r_l = T_th_l / T_tr_l
        ratios_lin.append(r_l)
        print(f"  wc={wc:7.0e}: T_tr,rho/wc={T_tr_l/wc:.5f}, T_th,S/wc={T_th_l/wc:.6f}, T_th,S/T_tr,rho={r_l:.6f}")
    assert ratios_lin[-1] / ratios_lin[0] < 0.60

    # -------------------------------------------------------------------------
    # MODULE 6: Fine-tuned strictly isotropic parabolic band (Guo-2024 Eq. 2.49)
    # -------------------------------------------------------------------------
    print("\n[MODULE 6] Fine-tuned strictly isotropic parabolic band (v=0, QCP, Guo-2024 Eq. 2.49)")
    # Exact variance of ln(cosh(x/2)) under -f'(x) = 1/(4 cosh^2(x/2))
    mean_lc, _ = integrate.quad(lambda x: np.log(np.cosh(0.5 * x)) / (4.0 * np.cosh(0.5 * x) ** 2), -40.0, 40.0, epsabs=1e-13, epsrel=1e-13)
    var_lc, _ = integrate.quad(lambda x: (np.log(np.cosh(0.5 * x)) - mean_lc) ** 2 / (4.0 * np.cosh(0.5 * x) ** 2), -40.0, 40.0, epsabs=1e-13, epsrel=1e-13)
    assert abs(mean_lc - (1.0 - np.log(2.0))) < 1e-12
    assert abs(var_lc - (1.0 - np.pi**2 / 12.0)) < 1e-12
    print(f"  Exact MFL frequency moments: <ln cosh(x/2)>={mean_lc:.8f} (1-ln2={1-np.log(2):.8f}), Var={var_lc:.8f} (1-pi^2/12={1-np.pi**2/12:.8f})")

    sats_mfl = []
    for T in [1e-2, 1e-4, 1e-6, 1e-8, 1e-10]:
        Gams = model.Gamma_omega(_X_GRID, T)
        sat_m = float(np.sum(_W_THERM * Gams) * np.sum(_W_THERM / Gams) - 1.0)
        sats_mfl.append(sat_m)
    print(f"  Parabolic k=0 MFL MR saturation at T=[1e-2..1e-10]: {[round(s*100, 3) for s in sats_mfl]}% (all < 5%, -> 0 as T->0)")
    assert all(sats_mfl[i + 1] < sats_mfl[i] for i in range(len(sats_mfl) - 1)) and sats_mfl[0] < 0.05

    # Verify Cauchy residue identity for constant-K SdH integral at wc=1e-6
    T_res, wc_res = 4.4596e-8, 1e-6
    xs_r = np.linspace(-18.0, 18.0, 40001)
    dx_r = xs_r[1] - xs_r[0]
    Sig_r = model.Sigma_R(xs_r * T_res, T_res)
    w_r = 1.0 / (4.0 * np.cosh(0.5 * xs_r) ** 2)
    r_constK = float(abs(2.0 * np.sum(w_r * np.cos(2.0 * np.pi * (xs_r * T_res - np.real(Sig_r)) / wc_res) * np.exp(2.0 * np.pi * np.imag(Sig_r) / wc_res)) * dx_r))
    dz_r = 1e-5 * T_res
    Zp_r = float(np.real(1.0 - (model.Sigma_R(1j * np.pi * T_res + dz_r, T_res) - model.Sigma_R(1j * np.pi * T_res - dz_r, T_res)) / (2.0 * dz_r)))
    X_r = 2.0 * np.pi**2 * T_res * model.Z_mats0(T_res) / wc_res
    r_cauchy = 4.0 * (2.0 * np.pi**2 * T_res * Zp_r / wc_res) * np.exp(-X_r)
    print(f"  Cauchy residue check on SdH integral: num={r_constK:.6e}, 4*X'*exp(-X)={r_cauchy:.6e}, ratio={r_constK/r_cauchy:.6f}")
    assert abs(r_constK / r_cauchy - 1.0) < 2e-3

    # SdH vs dHvA ratio on strictly parabolic band across 5 decades (delta = 0.05 > sat_MFL)
    X_sdh_an = optimize.brentq(lambda X: 4.0 * X * np.exp(-X) - delta, 2.0, 20.0)
    print(f"  Parabolic-band SdH vs dHvA (delta={delta}, asymptotic limit X*_S/X*_SdH={X_star_S/X_sdh_an:.4f}):")
    for wc in [1e-2, 1e-3, 1e-4, 1e-5, 1e-6]:
        T_sdh = float(np.exp(optimize.brentq(
            lambda lT: sdh_k1_parabolic_env(model, np.exp(lT), wc)[0] - delta,
            np.log(wc * 1e-3), np.log(wc * 0.5),
        )))
        T_thS = float(np.exp(optimize.brentq(
            lambda lT: model.dS_osc_env_ratio(np.exp(lT), wc) - delta,
            np.log(wc * 1e-3), np.log(wc * 0.5),
        )))
        X_sdh = 2.0 * np.pi**2 * T_sdh * model.Z_mats0(T_sdh) / wc
        X_thS = 2.0 * np.pi**2 * T_thS * model.Z_mats0(T_thS) / wc
        print(f"    wc={wc:.0e}: T_sdh={T_sdh:.4e} (X={X_sdh:.3f}), T_thS={T_thS:.4e} (X={X_thS:.3f}), T_thS/T_sdh={T_thS/T_sdh:.4f}")
        assert 0.84 < T_thS / T_sdh < 0.98

    # -------------------------------------------------------------------------
    # MODULE 7: Finite potential disorder v != 0 (Gamma_el = 0.05 >> wc = 1e-3)
    # -------------------------------------------------------------------------
    print("\n[MODULE 7] Finite potential disorder (Gamma_el=0.05, wc=1e-3, wc/Gamma_el=0.02)")
    model_dis = YSYKModel(lam=0.25, a0=1.0, Lq=4.0, Gamma_el=0.05)
    for T in [1e-2, 1e-4, 1e-6]:
        dmr, dH, _ = chambers_transport_deviations(model_dis, ch02, T, 1e-3)
        dS_r = model_dis.dS_osc_env_ratio(T, 1e-3)
        print(f"  T={T:.0e}: dMR={dmr:+.4e}, d(BcotH)={dH:+.4e}, |dS_osc|/S0={dS_r:.4e}")
        assert abs(dmr) < 0.002 and abs(dH) < 0.003 and dS_r < 1e-60

    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED in {elapsed:.2f} s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
