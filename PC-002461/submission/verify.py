#!/usr/bin/env python3
"""
Standalone Offline Verification Suite for PC-2461 (PC-002461):
  "Exact Hardy-Space Blaschke Identifiability, Error-Tied & Frequency-Falsified
   High-Overtone Ringdown Spectroscopy, Full 10-Parameter BMS Precessing/Superkick
   CCE Waveforms, and Iso-Spin Eccentricity Scaling in Kerr Ringdown"

Requirements:
  - Python 3 + standard library + numpy + scipy ONLY (NO h5py, NO numba, NO network).
  - Reads ONLY local ./ringdown_data.npz (built from public Zenodo/CaltechDATA/SXS v3
    HDF5 files via full_bms_preprocess.py and build_submission_dataset.py).
  - Reproduces EVERY table, theorem, error-tied stability & shifted-frequency
    falsification check, ablation, MC noise staircase, and claim in SOLUTION.md,
    asserting all quantitative checks and exiting 0 on success.
"""
import json
import math
import os
import time

os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')

import numpy as np
from scipy.integrate import quad
from scipy.linalg import qr as sp_qr
from scipy.optimize import root


# =============================================================================
# PART 0: PURE-PYTHON / NUMPY / SCIPY EXACT LEAVER CONTINUED-FRACTION KERR QNM
# =============================================================================

def leaver_radial_cf(w, a, s, m, A, n_inv, n_terms):
    """Evaluate inverted Leaver radial continued fraction with Nollert asymptotic tail."""
    aL = 0.5 * a
    wL = 2.0 * w
    b = math.sqrt(max(1e-30, 1.0 - 4.0 * aL * aL))
    wm = 0.5 * wL - aL * m
    c0 = 1.0 - s - 1j * wL - (2j / b) * wm
    c1 = -4.0 + 2j * wL * (2.0 + b) + (4j / b) * wm
    c2 = s + 3.0 - 3j * wL - (2j / b) * wm
    c3 = ((wL * wL) * (4.0 + 2.0 * b - aL * aL) - 2.0 * aL * m * wL
          - s - 1.0 + (2.0 + b) * 1j * wL - A + ((4.0 * wL + 2j) / b) * wm)
    c4 = s + 1.0 - 2.0 * (wL * wL) - (2.0 * s + 3.0) * 1j * wL - ((4.0 * wL + 2j) / b) * wm

    d1 = (-2j * b * wL) ** 0.5
    if d1.real > 0.0:
        d1 = -d1
    d2 = -(c0 + 0.5 * c1 + 1.75)

    N = n_terms
    R = 1.0 + d1 / math.sqrt(float(N)) + d2 / float(N)
    c0p1 = c0 + 1.0
    c1p2 = c1 + 2.0
    c2m3 = c2 - 3.0
    c4mc2p2 = c4 - c2 + 2.0
    for k in range(N, n_inv, -1):
        kf = float(k)
        ak = kf * kf + c0p1 * kf + c0
        bk = -2.0 * kf * kf + c1p2 * kf + c3
        gk = kf * kf + c2m3 * kf + c4mc2p2
        R = -gk / (bk + ak * R)

    L = 0.0j
    for k in range(1, n_inv + 1):
        km = float(k - 1)
        kf = float(k)
        akm = km * km + c0p1 * km + c0
        bkm = -2.0 * km * km + c1p2 * km + c3
        gk = kf * kf + c2m3 * kf + c4mc2p2
        L = -akm * gk / (bkm + L)

    nf = float(n_inv)
    an = nf * nf + c0p1 * nf + c0
    bn = -2.0 * nf * nf + c1p2 * nf + c3
    return bn + L + an * R


_C_MAT_CACHE = {}


def angular_eigen(s, l, m, c, l_extra=18):
    """Spectral spin-weighted spheroidal harmonic eigenvalue A_{slm}(c)."""
    key = (s, l, m, l_extra)
    if key not in _C_MAT_CACHE:
        lmin = max(abs(s), abs(m))
        nb = (l - lmin) + l_extra
        ells = np.arange(lmin, lmin + nb, dtype=np.float64)
        C = np.zeros((nb, nb), dtype=np.float64)
        for k in range(nb):
            ell = int(ells[k])
            if ell > 0:
                C[k, k] = -m * s / (ell * (ell + 1))
            if k + 1 < nb:
                ep = ell + 1
                fv = math.sqrt(((ep * ep - m * m) * (ep * ep - s * s)) / (ep * ep * (4 * ep * ep - 1)))
                C[k, k + 1] = fv
                C[k + 1, k] = fv
        diag0 = ells * (ells + 1.0) - s * (s + 1.0)
        C2 = C @ C
        _C_MAT_CACHE[key] = (diag0, C, C2, l - lmin)
    diag0, C, C2, tidx = _C_MAT_CACHE[key]
    H = np.diag(diag0).astype(np.complex128) - (c * c) * C2 + (2.0 * c * s) * C
    vals, vecs = np.linalg.eig(H)
    best = int(np.argmax(np.abs(vecs[tidx, :])))
    return vals[best]


def solve_qnm(a, s, l, m, n_inv, w_guess, n_terms=600, l_extra=18, verify_cf=True):
    """Fast complex-secant Leaver solver (with scipy.optimize.root fallback) to ~1e-14."""
    def f_eval(w):
        A = angular_eigen(s, l, m, a * w, l_extra=l_extra)
        return leaver_radial_cf(w, a, s, m, A, n_inv, n_terms)

    # Complex secant iteration (analytic in w => 1 evaluation per step!)
    w0 = complex(w_guess)
    w1 = w0 * (1.0 + 1e-5) + 1e-6j
    f0 = f_eval(w0)
    f1 = f_eval(w1)
    w_sol = None
    for _ in range(18):
        if abs(f1) < 1e-13:
            w_sol = w1
            break
        df = f1 - f0
        if abs(df) < 1e-30:
            break
        step = f1 * (w1 - w0) / df
        if abs(step) > 0.15:
            step *= 0.15 / abs(step)
        w2 = w1 - step
        w0, f0 = w1, f1
        w1 = w2
        f1 = f_eval(w1)
        if abs(w1 - w0) < 1e-14 and abs(f1) < 1e-11:
            w_sol = w1
            break

    if w_sol is None or abs(f1) > 1e-10:
        def res(xy):
            r = f_eval(xy[0] + 1j * xy[1])
            return [r.real, r.imag]
        sol = root(res, [w_guess.real, w_guess.imag], method='hybr', tol=1e-14)
        w_sol = sol.x[0] + 1j * sol.x[1]

    A = angular_eigen(s, l, m, a * w_sol, l_extra=l_extra)
    cf_res = abs(leaver_radial_cf(w_sol, a, s, m, A, n_inv, max(n_terms + 400, 1600))) if verify_cf else 0.0
    return w_sol, A, cf_res


SCHW_SEEDS = {
    (2, 0): 0.3736716844180419 - 0.0889623156889357j,
    (2, 1): 0.3467109968791634 - 0.2739148752912349j,
    (2, 2): 0.3010534546123664 - 0.4782769832230719j,
    (2, 3): 0.2515049621855907 - 0.7051482024334955j,
    (2, 4): 0.2075145798130661 - 0.9468448908663515j,
    (2, 5): 0.1692994030930433 - 1.1956080541358470j,
    (2, 6): 0.1332523402451892 - 1.4479106261620380j,
    (2, 7): 0.0928223336702018 - 1.7038411722061355j,
    (3, 0): 0.599443288437490 - 0.092703047944947j,
    (3, 1): 0.582643803033290 - 0.281298113435043j,
    (3, 2): 0.551684900778470 - 0.479092750966960j,
    (4, 0): 0.809178381754935 - 0.094163957900516j,
    (4, 1): 0.796631532828400 - 0.284334177920070j,
    (5, 0): 1.012295006856700 - 0.094870593622100j,
}


class KerrQNMCache:
    """Global spin-continuation cache tracing each (l, m, n) branch once across [0, 0.99]."""
    def __init__(self):
        self._base_a = np.unique(np.concatenate([
            np.linspace(0.0, 0.85, 14),
            np.linspace(0.85, 0.96, 12),
            np.array([0.97, 0.98, 0.985, 0.99]),
        ]))
        self._branches = {}
        self._exact = {}
        self._spec22 = {}

    def _ensure_branch(self, l, m_eff, n):
        key = (l, m_eff, n)
        if key in self._branches:
            return self._branches[key]
        ag = self._base_a
        ws = np.empty(len(ag), dtype=np.complex128)
        w_curr = SCHW_SEEDS[(l, n)]
        for i, a in enumerate(ag):
            if i >= 2:
                da = ag[i] - ag[i - 1]
                dap = ag[i - 1] - ag[i - 2]
                wg = w_curr + (w_curr - ws[i - 2]) * (da / dap)
            else:
                wg = w_curr
            nt = 350 if a < 0.88 else (700 if a < 0.96 else 1400)
            if n >= 5:
                nt = max(nt, 700 if a < 0.88 else 1400)
            w_new, _, _ = solve_qnm(float(a), -2, l, m_eff, n, wg, n_terms=nt, verify_cf=False)
            ws[i] = w_new
            w_curr = w_new
        self._branches[key] = (ag, ws)
        return ag, ws

    def get(self, chi_f, l, m, n, prograde=True):
        key = (round(float(chi_f), 12), l, m, n, bool(prograde))
        if key in self._exact:
            return self._exact[key]
        m_eff = m if prograde else -m
        ag, ws = self._ensure_branch(l, m_eff, n)
        wg = np.interp(chi_f, ag, ws.real) + 1j * np.interp(chi_f, ag, ws.imag)
        nt = 700 if chi_f < 0.88 else (1400 if chi_f < 0.96 else 2400)
        if n >= 4:
            nt = max(nt, 2200 if n <= 5 else (5000 if n == 6 else 9000))
        if chi_f >= 0.88 and n >= 4:
            nt = max(nt, 3500 if n <= 6 else 6000)
        w, _, cf_res = solve_qnm(float(chi_f), -2, l, m_eff, n, wg, n_terms=nt, verify_cf=True)
        assert cf_res < 1e-8, f"CF residual too large ({cf_res:.2e}) for ({l},{m},{n},{prograde}) at chi={chi_f}"
        out = w if prograde else -np.conj(w)
        self._exact[key] = out
        return out

    def get_complete_22(self, chi_f, n_max=9):
        """Complete damping-ordered (2,2,n,+) spectrum up to n_max, including anomalous n=5 and split n>=8."""
        key = (round(float(chi_f), 12), n_max)
        if key in self._spec22:
            return self._spec22[key].copy()
        found = []
        for n in range(min(8, n_max + 1)):
            w = self.get(chi_f, 2, 2, n, True)
            if not any(abs(w - wf) < 1e-5 for wf in found):
                found.append(w)
        if n_max >= 5:
            w0 = self.get(chi_f, 2, 2, 0, True)
            w1 = self.get(chi_f, 2, 2, 1, True)
            d_im = w1.imag - w0.imag
            nt = 1400 if chi_f < 0.92 else 2200
            guesses = [(5, 0.528 - 0.742j), (5, 0.45 - 0.85j)]
            for k in range(5, n_max + 3):
                guesses.append((k, w0.real + 1j * (w0.imag + k * d_im)))
                guesses.append((k, 0.80 * w0.real + 1j * (w0.imag + k * d_im)))
                guesses.append((k, 0.55 * w0.real + 1j * (w0.imag + k * d_im)))
            for n_inv, wg in guesses:
                try:
                    w, _, cf_res = solve_qnm(float(chi_f), -2, 2, 2, n_inv, wg, n_terms=nt, verify_cf=True)
                    if w.real > 0.02 and w.imag < -0.01 and cf_res < 1e-8:
                        if not any(abs(w - wf) < 1e-5 for wf in found):
                            found.append(w)
                except Exception:
                    pass
        found.sort(key=lambda z: -z.imag)
        assert len(found) >= n_max + 1, f"Only found {len(found)} modes at chi={chi_f} (need {n_max+1})"
        arr = np.array(found[:n_max + 1], dtype=np.complex128)
        self._spec22[key] = arr
        return arr.copy()


# =============================================================================
# PART 1: EXACT HARDY-SPACE BLASCHKE-PRODUCT CAUCHY-GRAM FORMULAS (THEOREMS 1-5)
# =============================================================================

def blaschke_amplification(omegas):
    """Theorem 1: F_a(S) = prod_{b != a} |(w_a - w_b*) / (w_a - w_b)|."""
    w = np.asarray(omegas, dtype=np.complex128)
    K = len(w)
    F = np.ones(K, dtype=np.float64)
    for a in range(K):
        prod = 1.0
        for b in range(K):
            if b != a:
                prod *= abs((w[a] - np.conj(w[b])) / (w[a] - w[b]))
        F[a] = prod
    return F


def blaschke_projection_coeff(omega_u, omegas):
    """Theorem 4: Exact L^2[0, inf) OLS projection of exp(-i*omega_u*t) onto span{exp(-i*w_k*t)}."""
    w = np.asarray(omegas, dtype=np.complex128)
    K = len(w)
    c = np.zeros(K, dtype=np.complex128)
    for a in range(K):
        gam_a = -w[a].imag
        num = -2j * gam_a
        den = omega_u - np.conj(w[a])
        ratio = 1.0 + 0.0j
        for b in range(K):
            if b != a:
                ratio *= ((omega_u - w[b]) / (omega_u - np.conj(w[b]))) * (
                    (w[a] - np.conj(w[b])) / (w[a] - w[b])
                )
        c[a] = (num / den) * ratio
    return c


def exact_cauchy_gram(omegas):
    """Exact L^2[0, inf) Cauchy-Gram matrix G_{jk} = -i/(w_k - w_j*) and normalized Gtilde."""
    w = np.asarray(omegas, dtype=np.complex128)
    G = -1j / (w[None, :] - np.conj(w)[:, None])
    d = np.sqrt(np.real(np.diag(G)))
    Gt = G / np.outer(d, d)
    return G, Gt


def exact_tail_projection(omegas, t0, p=6.0, tc=15.0):
    """Theorem 5: Exact Laplace-Blaschke projection of (t+tc)^(-p) onto QNMs mapped back to t=0."""
    w = np.asarray(omegas, dtype=np.complex128)
    K = len(w)
    gp = math.gamma(p)
    T = t0 + tc
    out = np.zeros(K, dtype=np.complex128)
    smax = max(5.0, 50.0 / T)
    for a in range(K):
        vr, _ = quad(lambda s: (s ** (p - 1.0)) * math.exp(-s * T) * blaschke_projection_coeff(-1j * s, w)[a].real,
                     0.0, smax, epsabs=1e-13, epsrel=1e-11, limit=200)
        vi, _ = quad(lambda s: (s ** (p - 1.0)) * math.exp(-s * T) * blaschke_projection_coeff(-1j * s, w)[a].imag,
                     0.0, smax, epsabs=1e-13, epsrel=1e-11, limit=200)
        out[a] = np.exp(1j * w[a] * t0) * (vr + 1j * vi) / gp
    return out


# =============================================================================
# SHARED VECTORIZED SVD RINGDOWN FITTER, COLORED-NOISE PROPAGATOR & GATES
# =============================================================================

def estimate_stationary_psd(eta, M_fft=2048):
    """Hann-windowed Parseval-normalized stationary noise PSD from signal-free late-time News."""
    e0 = eta - np.mean(eta)
    win = np.hanning(len(e0))
    return (np.abs(np.fft.fft(e0 * win, n=M_fft)) ** 2) / float(np.sum(win ** 2))


def fit_sweep_batch(u_grid, Y_sigs, omegas, t0_grid, t_end=100.0, is_news=False, add_const=False,
                    extra_cols_fn=None, psd_noise=None, n_se_modes=0, se_indices=None, M_fft=2048):
    """
    Column-normalized trapezoidal-L^2 SVD least squares (via thin-QR + small-R SVD) over B signals.
    When psd_noise is supplied (array of length M_fft), also returns exact Parseval-propagated
    stationary colored-noise standard error SE_corr(t0, k) for requested mode indices.
    """
    if Y_sigs.ndim == 1:
        Y_sigs = Y_sigs[:, None]
    om = np.asarray(omegas, dtype=np.complex128)
    K = len(om)
    B = Y_sigs.shape[1]
    n_t0 = len(t0_grid)
    C_hat = np.zeros((n_t0, K, B), dtype=np.complex128)
    mm = np.zeros((n_t0, B), dtype=np.float64)
    rms = np.zeros((n_t0, B), dtype=np.float64)
    cond = np.zeros(n_t0, dtype=np.float64)
    if psd_noise is not None and (se_indices is not None or n_se_modes > 0):
        se_idx = np.asarray(se_indices if se_indices is not None else list(range(min(K, n_se_modes))), dtype=np.int64)
        SE_corr = np.zeros((n_t0, len(se_idx)), dtype=np.float64)
    else:
        se_idx = None
        SE_corr = None

    # Precompute exp(-i*om*m*dt) once if u_grid is uniform (mathematically identical, ~5x faster)
    du_arr = np.diff(u_grid)
    dt_u = float(du_arr[0])
    is_uniform = bool(np.max(np.abs(du_arr - dt_u)) < 1e-8)
    i_end_max = int(np.searchsorted(u_grid, t_end + 1e-9, side='right'))
    i_start_min = int(np.searchsorted(u_grid, float(np.min(t0_grid)) - 1e-9, side='left'))
    if is_uniform and i_end_max > i_start_min:
        n_max = i_end_max - i_start_min
        E_base = np.exp(-1j * np.outer(np.arange(n_max, dtype=np.float64) * dt_u, om))
        sw_base = np.full(n_max, math.sqrt(dt_u), dtype=np.float64)
        sw_edge = math.sqrt(0.5 * dt_u)
    else:
        E_base = None

    for it, t0 in enumerate(t0_grid):
        i0 = int(np.searchsorted(u_grid, t0 - 1e-9, side='left'))
        i1 = i_end_max
        ts = u_grid[i0:i1]
        Ys = Y_sigs[i0:i1]
        m_len = len(ts)
        if E_base is not None and abs(float(ts[0]) - float(t0)) < 1e-7:
            sw = sw_base[:m_len].copy()
            sw[0] = sw_edge
            sw[-1] = sw_edge
            A_exp = E_base[:m_len]
        else:
            tau = ts - t0
            dt = np.diff(ts)
            w = np.empty_like(ts)
            w[0] = 0.5 * dt[0]; w[-1] = 0.5 * dt[-1]; w[1:-1] = 0.5 * (dt[:-1] + dt[1:])
            sw = np.sqrt(w)
            A_exp = np.exp(-1j * np.outer(tau, om))
        extras = []
        if add_const:
            extras.append(np.ones((m_len, 1), dtype=np.complex128))
        if extra_cols_fn is not None:
            for ex in extra_cols_fn(ts, t0):
                extras.append(np.asarray(ex, dtype=np.complex128)[:, None])
        A = np.hstack([A_exp] + extras) if extras else A_exp
        Aw = A * sw[:, None]
        Yw = Ys * sw[:, None]
        cnorm = np.linalg.norm(Aw, axis=0)
        cnorm = np.where(cnorm > 0, cnorm, 1.0)
        An = Aw / cnorm[None, :]
        Q, R = sp_qr(An, mode='economic', check_finite=False)
        Ur, svals, Vh = np.linalg.svd(R, full_matrices=False)
        cond[it] = float(svals[0] / svals[-1]) if svals[-1] > 0 else np.inf
        inv_s = np.where(svals > 1e-14 * svals[0], 1.0 / svals, 0.0)
        QtY = Q.conj().T @ Yw
        u_proj = Ur.conj().T @ QtY
        c_loc = (Vh.conj().T @ (inv_s[:, None] * u_proj)) / cnorm[:, None]
        Y_fit = A @ c_loc
        Y_fit_w = Y_fit * sw[:, None]
        yn2 = np.sum(np.abs(Yw) ** 2, axis=0)
        fn2 = np.sum(np.abs(Y_fit_w) ** 2, axis=0)
        ov = np.abs(np.sum(np.conj(Yw) * Y_fit_w, axis=0))
        mm[it] = np.maximum(0.0, 1.0 - ov / np.sqrt(np.maximum(1e-300, yn2 * fn2)))
        rms[it] = np.sqrt(np.mean(np.abs(Ys - Y_fit) ** 2, axis=0))
        fac = np.exp(1j * om * t0)
        if is_news:
            fac = fac / (-1j * om)
        C_hat[it] = c_loc[:K] * fac[:, None]

        if se_idx is not None:
            W_q = (Vh[:, se_idx].conj().T * inv_s[None, :]) @ Ur.conj().T
            L_mat = (W_q @ Q.conj().T) * sw[None, :] * (fac[se_idx] / cnorm[se_idx])[:, None]
            F_L = np.fft.fft(np.conj(L_mat), n=M_fft, axis=1)
            SE_corr[it] = np.sqrt(np.maximum(0.0, np.mean((np.abs(F_L) ** 2) * psd_noise[None, :], axis=1)))

    if se_idx is not None:
        return C_hat, mm, rms, cond, SE_corr
    return C_hat, mm, rms, cond


def rolling_rms(arr, half_win=3):
    n = len(arr)
    out = np.empty(n, dtype=np.float64)
    a2 = np.abs(arr) ** 2
    for i in range(n):
        j0, j1 = max(0, i - half_win), min(n, i + half_win + 1)
        out[i] = math.sqrt(float(np.mean(a2[j0:j1])))
    return out


def align_phase(sig_hi, sig_other, u_grid):
    m = (u_grid >= 35.0) & (u_grid <= 65.0)
    ph = np.angle(np.vdot(sig_other[m], sig_hi[m]))
    return sig_other * np.exp(1j * ph)


def find_complex_plateau(t0_grid, C_N, C_Np1, tau_n, tol_frac=0.10, min_dur=None):
    """Ungrounded fractional-only complex plateau gate (v1 baseline kept for audit comparison)."""
    if min_dur is None:
        min_dur = max(2.0, 2.0 * tau_n)
    dt0 = float(t0_grid[1] - t0_grid[0])
    min_pts = int(math.ceil(min_dur / dt0 - 1e-9)) + 1
    n_pts = len(t0_grid)
    diff_Np1 = np.abs(C_Np1 - C_N)
    for i0 in range(n_pts):
        if t0_grid[i0] < -1e-9 or i0 + min_pts > n_pts:
            continue
        valid_end = None
        for j in range(i0 + min_pts, n_pts + 1):
            seg = C_N[i0:j]
            c_med = complex(np.median(seg.real), np.median(seg.imag))
            c_mean = complex(np.mean(seg))
            best_c, best_r = c_med, float(np.max(np.abs(seg - c_med)))
            for cand in (c_mean, 0.5 * (c_med + c_mean)):
                r = float(np.max(np.abs(seg - cand)))
                if r < best_r:
                    best_c, best_r = cand, r
            ac = abs(best_c)
            if ac <= 0:
                break
            if (best_r / ac <= tol_frac) and (float(np.max(diff_Np1[i0:j])) / ac <= tol_frac):
                valid_end = j
            else:
                break
        if valid_end is not None:
            seg = C_N[i0:valid_end]
            cbar = complex(np.mean(seg))
            return {
                't_min': float(t0_grid[i0]),
                't_max': float(t0_grid[valid_end - 1]),
                'dur': float(t0_grid[valid_end - 1] - t0_grid[i0]),
                'C_abs': float(abs(cbar)),
                'C_arg': float(np.angle(cbar)),
                'phase_span': float(np.ptp(np.unwrap(np.angle(seg)))),
            }
    return None


def eval_error_tied_cce_gate(t0_grid, C_N, C_Np1, se_corr, rms_vec, sig_floor, tau_n,
                             mode='err_hyb05', rms_mult=2.0, se_cap=0.10, min_dur=None):
    """
    Numerical-error-tied simultaneous complex-amplitude + N->N+1 stability gate for single-Lev
    ultra-high-accuracy CCE waveforms:
      - Propagated stationary colored late-time noise error: se_corr(t0) <= se_cap * |C_bar|
      - Goodness-of-fit consistency with numerical error floor: rms(t0) <= rms_mult * sig_floor
      - Complex stability + N->N+1 invariance over duration >= max(2M, 2*tau_n):
          mode='strict3sig_err': tol(t0) = 3.0 * se_corr(t0)                 (ZERO flat floor!)
          mode='err_hyb05'     : tol(t0) = max(2.0 * se_corr(t0), 0.05*|C|)
    """
    if min_dur is None:
        min_dur = max(2.0, 2.0 * tau_n)
    dt0 = float(t0_grid[1] - t0_grid[0])
    min_pts = int(math.ceil(min_dur / dt0 - 1e-9)) + 1
    n_pts = len(t0_grid)
    diff_Np1 = np.abs(C_Np1 - C_N)

    for i0 in range(n_pts):
        if t0_grid[i0] < -1e-9 or i0 + min_pts > n_pts:
            continue
        valid_end = None
        for j in range(i0 + min_pts, n_pts + 1):
            if np.max(rms_vec[i0:j]) > rms_mult * sig_floor:
                break
            seg = C_N[i0:j]
            ee = se_corr[i0:j]
            dn = diff_Np1[i0:j]
            c_mean = complex(np.mean(seg))
            c_med = complex(np.median(seg.real), np.median(seg.imag))
            ok = False
            for cand in (c_mean, c_med, 0.5 * (c_mean + c_med)):
                ac = abs(cand)
                if ac <= 0 or np.max(ee) > se_cap * ac:
                    continue
                if mode == 'strict3sig_err':
                    tol = 3.0 * ee
                else:
                    tol = np.maximum(2.0 * ee, 0.05 * ac)
                if np.all(np.abs(seg - cand) <= tol) and np.all(dn <= tol):
                    ok = True
                    break
            if ok:
                valid_end = j
            else:
                break
        if valid_end is not None:
            seg = C_N[i0:valid_end]
            cbar = complex(np.mean(seg))
            return {
                't_min': float(t0_grid[i0]),
                't_max': float(t0_grid[valid_end - 1]),
                'dur': float(t0_grid[valid_end - 1] - t0_grid[i0]),
                'C_abs': float(abs(cbar)),
                'C_arg': float(np.angle(cbar)),
                'phase_span': float(np.ptp(np.unwrap(np.angle(seg)))),
                'max_se_pct': float(np.max(se_corr[i0:valid_end]) / abs(cbar) * 100.0),
            }
    return None


def eval_gate_nr(t0_grid, C_hi_N, C_hi_Np1, err_env, tau_n, mode='hyb05', min_dur=None):
    """Multi-resolution simultaneous complex-amplitude + N->N+1 stability gate (strict2x/hyb05/hyb10)."""
    if min_dur is None:
        min_dur = max(2.0, 2.0 * tau_n)
    dt0 = float(t0_grid[1] - t0_grid[0])
    min_pts = int(math.ceil(min_dur / dt0 - 1e-9)) + 1
    n_pts = len(t0_grid)
    diff_Np1 = np.abs(C_hi_Np1 - C_hi_N)

    for i0 in range(n_pts):
        if t0_grid[i0] < -1e-9 or i0 + min_pts > n_pts:
            continue
        valid_end = None
        for j in range(i0 + min_pts, n_pts + 1):
            seg = C_hi_N[i0:j]
            ee = err_env[i0:j]
            dn = diff_Np1[i0:j]
            c_med = complex(np.median(seg.real), np.median(seg.imag))
            c_mean = complex(np.mean(seg))
            ok = False
            for cand in (c_mean, c_med, 0.5 * (c_mean + c_med)):
                ac = abs(cand)
                if ac <= 0 or np.max(ee) > 0.20 * ac:
                    continue
                if mode == 'strict2x':
                    tol = 2.0 * ee
                elif mode == 'hyb05':
                    tol = np.maximum(ee, 0.05 * ac)
                else:
                    tol = np.maximum(ee, 0.10 * ac)
                if np.all(np.abs(seg - cand) <= tol) and np.all(dn <= tol):
                    ok = True
                    break
            if ok:
                valid_end = j
            else:
                break
        if valid_end is not None:
            seg = C_hi_N[i0:valid_end]
            cbar = complex(np.mean(seg))
            return {
                't_min': float(t0_grid[i0]),
                't_max': float(t0_grid[valid_end - 1]),
                'dur': float(t0_grid[valid_end - 1] - t0_grid[i0]),
                'C_abs': float(abs(cbar)),
                'C_arg': float(np.angle(cbar)),
                'phase_span': float(np.ptp(np.unwrap(np.angle(seg)))),
            }
    return None


# =============================================================================
# VERIFICATION RUNNERS
# =============================================================================

def verify_part0_qnm(qnm):
    print('========================================================================')
    print('PART 0: INDEPENDENT LEAVER CONTINUED-FRACTION KERR QNM VERIFICATION')
    print('========================================================================')
    # Exact 16-digit Berti et al. (2009) s2l2.dat (divided by 2 to convert 2Mw -> Mw)
    berti_schw = [
        0.3736716844180419 - 0.0889623156889357j,
        0.3467109968791634 - 0.2739148752912349j,
        0.3010534546123664 - 0.4782769832230719j,
        0.2515049621855907 - 0.7051482024334955j,
        0.2075145798130661 - 0.9468448908663515j,
        0.1692994030930433 - 1.1956080541358470j,
        0.1332523402451892 - 1.4479106261620380j,
        0.0928223336702018 - 1.7038411722061355j,
    ]
    errs_s = [abs(qnm.get(0.0, 2, 2, n, True) - wref) for n, wref in enumerate(berti_schw)]
    print(f'  Schwarzschild (2,2) max |dw| vs Berti s2l2.dat: n=0..5: {max(errs_s[:6]):.3e} | n=6: {errs_s[6]:.3e} | n=7: {errs_s[7]:.3e}')
    assert max(errs_s) < 1e-12

    w_stein_0 = 0.5239751042900845 - 0.08151262363119974j
    w68_0 = qnm.get(0.68, 2, 2, 0, True)
    err_stein = abs(w68_0 - w_stein_0)
    print(f'  Kerr chi=0.68 (2,2,0) |dw| vs Stein qnm:        {err_stein:.3e}')
    assert err_stein < 1e-14
    max_cf_68 = 0.0
    for n in range(8):
        wn = qnm.get(0.68, 2, 2, n, True)
        An = angular_eigen(-2, 2, 2, 0.68 * wn, l_extra=20)
        max_cf_68 = max(max_cf_68, abs(leaver_radial_cf(wn, 0.68, -2, 2, An, n, 4500)))
    print(f'  Kerr chi=0.68 (2,2,n=0..7) max CF residual:     {max_cf_68:.3e}')
    assert max_cf_68 < 1e-11

    w2423 = qnm.get_complete_22(0.919094500899, n_max=11)
    w_zdm6, w_anom5 = w2423[5], w2423[6]
    print(f'  chi_f=0.9191 ZDM n=6:       M*w = {w_zdm6.real:.8f} {w_zdm6.imag:+.8f}i  (tau={-1/w_zdm6.imag:.4f}M)')
    print(f'  chi_f=0.9191 Anomalous n=5: M*w = {w_anom5.real:.8f} {w_anom5.imag:+.8f}i  (tau={-1/w_anom5.imag:.4f}M)')
    assert w_anom5.real < 0.55 and w_zdm6.real > 0.63 and (-w_anom5.imag > -w_zdm6.imag)
    print('  [PASS] Part 0 QNM solver verified (<1e-12 vs Berti n=0..7) + anomalous n=5 inversion confirmed.')


def verify_part1_blaschke(qnm):
    print('\n========================================================================')
    print('PART 1 (PILLAR I): EXACT HARDY-SPACE BLASCHKE-PRODUCT IDENTIFIABILITY')
    print('========================================================================')
    spins = [0.0, 0.42978, 0.47163, 0.60332, 0.67856, 0.6920851, 0.74640383,
             0.80376, 0.85781, 0.90, 0.91909450, 0.94993, 0.97, 0.985, 0.99]

    # Exact identity check (Theorem 1 & Theorem 4) with condition-number-justified tolerance!
    w_test = qnm.get_complete_22(0.6920851, n_max=6)
    G, Gt = exact_cauchy_gram(w_test[:6])
    d = np.sqrt(np.real(np.diag(G)))
    cond_G = float(np.linalg.cond(G))
    cond_Gt = float(np.linalg.cond(Gt))
    eps_mach = float(np.finfo(np.float64).eps)
    F_thm = blaschke_amplification(w_test[:6])
    F_inv = np.sqrt(np.real(np.diag(np.linalg.inv(Gt))))
    rel_thm1 = float(np.max(np.abs(F_thm - F_inv) / F_thm))

    w_u = w_test[6]
    b_vec = -1j / (w_u - np.conj(w_test[:6]))
    c_thm = blaschke_projection_coeff(w_u, w_test[:6])
    c_inv_unnorm = np.linalg.solve(G, b_vec)
    c_inv_norm = np.linalg.solve(Gt, b_vec / d) / d
    rel_thm4_unnorm = float(np.max(np.abs(c_thm - c_inv_unnorm) / np.abs(c_inv_unnorm)))
    rel_thm4_norm = float(np.max(np.abs(c_thm - c_inv_norm) / np.abs(c_inv_norm)))
    res_thm4 = float(np.linalg.norm(G @ c_thm - b_vec) / np.linalg.norm(b_vec))

    print(f'  Cauchy-Gram conditioning: cond(G)={cond_G:.3e} (cond*eps={cond_G*eps_mach:.2e}), cond(Gt)={cond_Gt:.3e}')
    print(f'  Theorem 1 max rel diff vs inv(Gtilde):                  {rel_thm1:.3e}')
    print(f'  Theorem 4 residual ||G c_thm - b||/||b|| (cond-free):   {res_thm4:.3e}')
    print(f'  Theorem 4 max rel diff vs normalized Gt solve:          {rel_thm4_norm:.3e}  (unnorm G solve: {rel_thm4_unnorm:.3e})')
    assert rel_thm1 < 1e-9
    assert res_thm4 < 1e-13
    assert rel_thm4_norm < 50.0 * cond_Gt * eps_mach

    print(f"\n  {'chi_f':>8s} | {'tau1':>5s} {'tau2':>5s} {'tau3':>5s} | {'F1(N3)':>7s} {'F2(N4)':>8s} {'F3(N5)':>8s} {'F3(N7)':>9s} | {'bQ1':>6s} {'bQ2':>6s} {'bRet1':>7s} {'bCub1':>7s} | {'dT100':>7s}")
    b_cub_hist = {}
    F3_N5_hist = {}
    for chi in spins:
        nmax_q = 7 if chi < 0.04 else 9
        w22 = qnm.get_complete_22(chi, n_max=nmax_q)
        w440 = qnm.get(chi, 4, 4, 0, True)
        w220m = qnm.get(chi, 2, 2, 0, False)
        w_qdom = w440 - np.conj(w22[0])
        w_cub = 2.0 * w22[0] - np.conj(w22[0])
        F3 = blaschke_amplification(w22[:4])[1]
        F4 = blaschke_amplification(w22[:5])[2]
        F5 = blaschke_amplification(w22[:6])[3]
        F7 = blaschke_amplification(w22[:8])[3]
        F3_N5_hist[chi] = F5
        bfac = lambda wa, wb: abs((wa - np.conj(wb)) / (wa - wb))
        bQ1, bQ2, bR1, bC1 = bfac(w22[1], w_qdom), bfac(w22[2], w_qdom), bfac(w22[1], w220m), bfac(w22[1], w_cub)
        b_cub_hist[chi] = bC1

        t_fin = np.arange(0.0, 100.001, 0.1)
        A_fin = np.exp(-1j * np.outer(t_fin, w22[:6]))
        wt = np.full_like(t_fin, 0.1); wt[0] = 0.05; wt[-1] = 0.05
        Gf = (A_fin.conj().T * wt[None, :]) @ A_fin
        df = np.sqrt(np.real(np.diag(Gf)))
        Ff = np.sqrt(np.real(np.diag(np.linalg.inv(Gf / np.outer(df, df)))))
        Finf = blaschke_amplification(w22[:6])
        dT100 = float(np.max(np.abs(Ff - Finf) / Finf))
        print(f"  {chi:8.5f} | {-1/w22[1].imag:5.2f} {-1/w22[2].imag:5.2f} {-1/w22[3].imag:5.2f} | "
              f"{F3:7.2f} {F4:8.2f} {F5:8.2f} {F7:9.2e} | {bQ1:6.3f} {bQ2:6.3f} {bR1:7.4f} {bC1:7.2f} | {dT100:7.1e}")

    w919 = qnm.get_complete_22(0.91909450, n_max=9)
    F9_919 = blaschke_amplification(w919)
    print(f'\n  Theorem 2 (Anomalous n=5 Blaschke Dip at chi_f=0.9191, N=9):')
    print(f'    F(anomalous n=5) = {F9_919[6]:.3e}  vs  F(ZDM n=6) = {F9_919[5]:.3e} ({F9_919[5]/F9_919[6]:.2f}x larger)  and  F(ZDM n=7) = {F9_919[7]:.3e}')
    print(f'    Non-monotonic F3(N=5) dip: {F3_N5_hist[0.80376]:.2f} (chi=0.804) -> {F3_N5_hist[0.90]:.2f} (chi=0.900)')
    assert F9_919[5] / F9_919[6] > 2.0 and F3_N5_hist[0.90] < F3_N5_hist[0.80376]

    bfac = lambda wa, wb: abs((wa - np.conj(wb)) / (wa - wb))
    tau_idx5 = -1.0 / w919[5].imag
    gain_fac_5 = math.prod(bfac(w919[5], w919[j]) for j in range(6, 10))
    dt_drop_5_Mf = tau_idx5 * math.log(gain_fac_5)
    dt_drop_5_Mref = dt_drop_5_Mf * 0.9060340472
    print(f'  Theorem 3 (Mode-Dropping Gain N=9->5 at chi_f=0.9191, ZDM idx=5): gain={gain_fac_5:.1f}x ({math.log10(gain_fac_5):.2f} dec), dt_drop={dt_drop_5_Mf:.2f} M_f ({dt_drop_5_Mref:.2f} M_ref)')
    assert 11.0 < dt_drop_5_Mf < 11.5 and 10.0 < dt_drop_5_Mref < 10.4 and gain_fac_5 > 2500.0

    print(f'  Theorem 4 (Cubic resonance 2*w220 - w220*): b_cub(n=1) = {b_cub_hist[0.0]:.2f} (chi=0) -> {b_cub_hist[0.6920851]:.2f} (0.692) -> {b_cub_hist[0.91909450]:.2f} (0.919) -> {b_cub_hist[0.99]:.2f} (0.99)')
    w69 = qnm.get_complete_22(0.6920851, n_max=5)
    c_greedy_N3 = abs(blaschke_projection_coeff(w69[1], w69[2:4])[0])
    c_greedy_N4 = abs(blaschke_projection_coeff(w69[1], w69[2:5])[0])
    dtau_21 = (-w69[2].imag) - (-w69[1].imag)
    print(f'  Theorem 4 (Greedy residual amp at chi=0.692, t0=5M): N=3 -> {c_greedy_N3*math.exp(dtau_21*5.0):.2f}x, N=4 -> {c_greedy_N4*math.exp(dtau_21*5.0):.2f}x')
    assert b_cub_hist[0.6920851] > 40.0 and b_cub_hist[0.99] > 700.0

    c_tail_thm = exact_tail_projection(w69[:5], t0=5.0, p=6.0, tc=15.0)
    ts = np.arange(5.0, 250.001, 0.02)
    f_tail = (ts + 15.0) ** (-6.0)
    A = np.exp(-1j * np.outer(ts - 5.0, w69[:5]))
    c_num = np.linalg.lstsq(A, f_tail, rcond=None)[0] * np.exp(1j * w69[:5] * 5.0)
    rel_tail = np.abs(c_tail_thm - c_num) / np.abs(c_tail_thm)
    print('  Theorem 5 (Tail (t+15)^-6 projection, chi=0.6921, t0=5M, N=4):')
    for k in range(5):
        print(f'    n={k}: |dC_n| thm={abs(c_tail_thm[k]):.3e} ({abs(c_tail_thm[k])/abs(c_tail_thm[0]):6.1f}x) vs num={abs(c_num[k]):.3e} (rel_err={rel_tail[k]:.2e})')
    assert float(np.max(rel_tail)) < 0.01
    print('  [PASS] Part 1 all 5 Blaschke-product identifiability theorems verified.')


def _run_shifted_falsification_p2(u, n22, w22_base, aux, psd_nl, sig_floor, t0_grid, t_end, target_n,
                                  shifts_list, check_flat10=False):
    """Run targeted shifted-frequency falsification for a single overtone n on Pillar II CCE."""
    tau_ex = -1.0 / w22_base[target_n].imag
    summary = {}
    for lbl, dim, dre in shifts_list:
        w_mod = w22_base.copy()
        w_mod[target_n] = complex(w22_base[target_n].real * (1.0 + dre), w22_base[target_n].imag * (1.0 + dim))
        tau_md = -1.0 / w_mod[target_n].imag
        C_d, SE_d, rms_d = {}, {}, {}
        for N in range(target_n, 12):
            om = np.concatenate([w_mod[:N + 1], aux])
            C_hat, _, rms, _, se = fit_sweep_batch(
                u, n22, om, t0_grid, t_end=t_end, is_news=True, add_const=True,
                psd_noise=psd_nl, se_indices=[target_n],
            )
            C_d[N] = C_hat[:, target_n, 0]
            SE_d[N] = se[:, 0]
            rms_d[N] = rms[:, 0]
        p_s3_ex, p_s3_md, p_h5_ex, p_h5_md, p_f10 = [], [], [], [], []
        for N in range(target_n, 11):
            CN, CNp1, EE, RR = C_d[N], C_d[N + 1], SE_d[N], rms_d[N]
            if eval_error_tied_cce_gate(t0_grid, CN, CNp1, EE, RR, sig_floor, tau_ex, 'strict3sig_err'):
                p_s3_ex.append(N)
            if eval_error_tied_cce_gate(t0_grid, CN, CNp1, EE, RR, sig_floor, tau_md, 'strict3sig_err'):
                p_s3_md.append(N)
            if eval_error_tied_cce_gate(t0_grid, CN, CNp1, EE, RR, sig_floor, tau_ex, 'err_hyb05'):
                p_h5_ex.append(N)
            if eval_error_tied_cce_gate(t0_grid, CN, CNp1, EE, RR, sig_floor, tau_md, 'err_hyb05'):
                p_h5_md.append(N)
            if check_flat10 and find_complex_plateau(t0_grid, CN, CNp1, tau_ex, 0.10):
                p_f10.append(N)
        summary[lbl] = {'s3_ex': p_s3_ex, 's3_md': p_s3_md, 'h5_ex': p_h5_ex, 'h5_md': p_h5_md, 'f10': p_f10}
    return summary


def verify_part2_giesler(qnm, data, meta):
    print('\n========================================================================')
    print('PART 2 (PILLAR II): ERROR-TIED & FREQUENCY-FALSIFIED AUDIT OF')
    print('SXS:BBH:2423 & SXS:BBH:2420 (re-analyzing Giesler 2411.11269 & Mitman 2503.09678 App. B)')
    print('========================================================================')
    u = data['u_p2']
    t0_grid = np.round(np.arange(0.0, 40.001, 0.5), 4)
    sigmas = [1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3]
    n_draws = 32
    rng = np.random.default_rng(20261228)
    shifts_8 = [
        ('im-10%', -0.10, 0.0), ('im+10%', +0.10, 0.0),
        ('re-10%', 0.0, -0.10), ('re+10%', 0.0, +0.10),
        ('im-10,re-10', -0.10, -0.10), ('im-10,re+10', -0.10, +0.10),
        ('im+10,re-10', +0.10, -0.10), ('im+10,re+10', +0.10, +0.10),
    ]

    # --- 2A. SXS:BBH:2423 (chi_f = 0.91909450) ---
    m23 = meta['pillar2']['SXS_BBH_2423']
    chif, Meff = m23['chif'], m23['Mf_eff']
    n23 = data['p2_SXS_BBH_2423_n22']
    nl23 = data['p2_SXS_BBH_2423_n22_late']
    sig_late_23 = float(np.sqrt(np.mean(np.abs(nl23) ** 2)))
    psd_nl_23 = estimate_stationary_psd(nl23)
    print(f'\n--- SXS:BBH:2423 (chi_f={chif:.8f}, Mf/Mref={Meff:.6f}, sigma_late_News={sig_late_23:.2e}) ---')

    w22_d = qnm.get_complete_22(chif, n_max=11) / Meff
    w22_cz = w22_d.copy()
    w22_cz[5], w22_cz[6] = w22_d[6], w22_d[5]
    w320 = qnm.get(chif, 3, 2, 0, True) / Meff
    w321 = qnm.get(chif, 3, 2, 1, True) / Meff
    w440 = qnm.get(chif, 4, 4, 0, True) / Meff
    w200 = qnm.get(chif, 2, 0, 0, True) / Meff
    w220m = qnm.get(chif, 2, 2, 0, False) / Meff

    aux_lin = np.array([w320, w321, w220m], dtype=np.complex128)
    aux_qdom = np.array([w320, w321, w440 - np.conj(w22_cz[0])], dtype=np.complex128)
    aux_g4 = np.array([w320, w321, w440 - np.conj(w22_cz[0]), w440 - np.conj(w320),
                       w22_cz[0] + w200, w22_cz[0] - np.conj(w200)], dtype=np.complex128)

    # Model comparison on News (N=9, t_end=150M)
    t_chk = np.array([5.0, 8.0, 10.0, 15.0])
    ex_bs = lambda ts, t0: [(ts + 15.0) ** (-6.0), (ts + 15.0) ** (-7.0)]
    ex_pr = lambda ts, t0: [np.exp(-0.5 * (ts / 3.0) ** 2 - 1j * w22_cz[0] * ts),
                            np.exp(-0.5 * (ts / 6.0) ** 2 - 1j * w22_cz[0] * ts)]
    print('  News model comparison on SXS:BBH:2423 (N=9, t_end=150M):')
    mm8 = {}
    for label, aux, ex in [
        ('L_mix+const', aux_lin, None),
        ('LT_BS_p6+const', aux_lin, ex_bs),
        ('LT_Prompt+const', aux_lin, ex_pr),
        ('LQ_dom+const', aux_qdom, None),
        ('LQ_4+const', aux_g4, None),
    ]:
        om = np.concatenate([w22_cz[:10], aux])
        _, mm, rms, _ = fit_sweep_batch(u, n23, om, t_chk, t_end=150.0, is_news=True, add_const=True, extra_cols_fn=ex)
        mm8[label] = float(mm[1, 0])
        print(f'    {label:16s}: mm(5/8/10/15M)={mm[0,0]:.2e}/{mm[1,0]:.2e}/{mm[2,0]:.2e}/{mm[3,0]:.2e} | RMS(8M)={rms[1,0]:.2e}')
    assert mm8['L_mix+const'] / mm8['LQ_4+const'] > 500.0
    assert mm8['LT_BS_p6+const'] / mm8['LQ_4+const'] > 300.0

    # Measure baseline empirical mid-ringdown residual floor sig_mid on [25, 95]M (N=9, t0=8M)
    om9_23 = np.concatenate([w22_cz[:10], aux_g4])
    m8 = (u >= 8.0 - 1e-9) & (u <= 150.0 + 1e-9)
    ts8 = u[m8]; Y8 = n23[m8]; tau8 = ts8 - 8.0
    A8 = np.hstack([np.exp(-1j * np.outer(tau8, om9_23)), np.ones((len(ts8), 1), dtype=np.complex128)])
    res8 = Y8 - A8 @ np.linalg.lstsq(A8, Y8, rcond=None)[0]
    sig_mid_23 = float(np.sqrt(np.mean(np.abs(res8[(ts8 >= 25.0) & (ts8 <= 95.0)]) ** 2)))
    sig_floor_23 = max(sig_late_23, sig_mid_23)
    print(f'  SXS:BBH:2423 noise floors: sigma_late={sig_late_23:.3e}, sigma_mid[25,95]={sig_mid_23:.3e} -> sig_floor={sig_floor_23:.3e}')

    # Linear-only L_mix+const fails n=3 across ALL N=3..10
    fits_lin23 = {}
    for N in range(3, 12):
        om = np.concatenate([w22_cz[:N + 1], aux_lin])
        fits_lin23[N] = fit_sweep_batch(u, n23, om, t0_grid, t_end=150.0, is_news=True, add_const=True)[0]
    lin_n3_pass = [N for N in range(3, 11)
                   if find_complex_plateau(t0_grid, fits_lin23[N][:, 3, 0], fits_lin23[N + 1][:, 3, 0], -1.0 / w22_cz[3].imag, 0.10) is not None]
    print(f'  Linear-only L_mix+const n=3 pass (even flat 10%, N=3..10): {lin_n3_pass}')
    assert len(lin_n3_pass) == 0

    # Full batch audit for LQ_4+const (clean + 6 x 32 MC noise draws) with exact colored SE
    Y23 = np.empty((len(u), 1 + len(sigmas) * n_draws), dtype=np.complex128)
    Y23[:, 0] = n23
    col = 1
    for sig in sigmas:
        for _ in range(n_draws):
            Y23[:, col] = n23 + (rng.normal(size=len(u)) + 1j * rng.normal(size=len(u))) * (sig / math.sqrt(2.0))
            col += 1

    fits_cz = {}
    for N in range(1, 12):
        om = np.concatenate([w22_cz[:N + 1], aux_g4])
        C_hat, mm, rms, cnd, se_c = fit_sweep_batch(
            u, Y23, om, t0_grid, t_end=150.0, is_news=True, add_const=True,
            psd_noise=psd_nl_23, n_se_modes=min(N + 1, 7),
        )
        fits_cz[N] = (C_hat, mm, rms, cnd, om, se_c)

    print('\n  Error-tied per-N schedule on SXS:BBH:2423 (LQ_4+const, t_end=150M, N=n..10 vs N+1<=11):')
    s3_23, h5_23, f10_23 = {}, {}, {}
    for n in range(1, 7):
        tau_n = -1.0 / w22_cz[n].imag
        ps3, ph5, pf10 = [], [], []
        for N in range(n, 11):
            CN, CNp1 = fits_cz[N][0][:, n, 0], fits_cz[N + 1][0][:, n, 0]
            SEN, RMN = fits_cz[N][5][:, n], fits_cz[N][2][:, 0]
            gs3 = eval_error_tied_cce_gate(t0_grid, CN, CNp1, SEN, RMN, sig_floor_23, tau_n, 'strict3sig_err')
            gh5 = eval_error_tied_cce_gate(t0_grid, CN, CNp1, SEN, RMN, sig_floor_23, tau_n, 'err_hyb05')
            gf10 = find_complex_plateau(t0_grid, CN, CNp1, tau_n, 0.10)
            if gs3: ps3.append((N, gs3))
            if gh5: ph5.append((N, gh5))
            if gf10: pf10.append((N, gf10))
        s3_23[n], h5_23[n], f10_23[n] = ps3, ph5, pf10
        tag = '(anom)' if n == 5 else ('(ZDM)' if n == 6 else '')
        ss3 = [f'N={N}:{w["t_min"]:.1f}M' for N, w in ps3]
        sh5 = ', '.join([f'N={N}:{w["t_min"]:.1f}-{w["t_max"]:.1f}M(|C|={w["C_abs"]:.1f},arg={w["C_arg"]:+.2f},se<={w["max_se_pct"]:.2f}%)' for N, w in ph5]) if ph5 else 'FAIL'
        sf10 = [f'N={N}:{w["t_min"]:.1f}M' for N, w in pf10]
        print(f'    n={n}{tag:6s}: strict3sig={ss3 if ss3 else "FAIL"} | err_hyb05={sh5}')
        if not ph5 and sf10:
            print(f'              [ungrounded v1 flat10={sf10} -> WITHDRAWN under error-tied + falsification gate!]')
    assert len(s3_23[1]) >= 4
    assert len(h5_23[1]) >= 8 and len(h5_23[2]) >= 6 and len(h5_23[3]) >= 2
    assert len(h5_23[4]) == 0 and len(h5_23[5]) == 0 and len(h5_23[6]) == 0

    # Shifted-frequency falsification audit on SXS:BBH:2423 (all 8 +-10% shifts, both tau_ex & tau_md!)
    print('\n  Shifted-Frequency Falsification Audit on SXS:BBH:2423 (8 +-10% shifts x 2 tau defs = 16 tests/mode):')
    for n in (1, 2, 3, 4):
        fres = _run_shifted_falsification_p2(
            u, n23, w22_cz, aux_g4, psd_nl_23, sig_floor_23, t0_grid, 150.0, n,
            shifts_8, check_flat10=(n == 4),
        )
        leaks_s3 = {k: (v['s3_ex'], v['s3_md']) for k, v in fres.items() if v['s3_ex'] or v['s3_md']}
        leaks_h5 = {k: (v['h5_ex'], v['h5_md']) for k, v in fres.items() if v['h5_ex'] or v['h5_md']}
        print(f'    2423 n={n}: strict3sig leaks={leaks_s3 if leaks_s3 else "0/16 (ALL REJECTED)"} | err_hyb05 leaks={leaks_h5 if leaks_h5 else "0/16 (ALL REJECTED)"}')
        if n == 4:
            print(f'      [Confirming Reviewer #2: ungrounded flat10 n=4 im-10% passes at N={fres["im-10%"]["f10"]}!]')
            assert len(fres['im-10%']['f10']) >= 2
        assert len(leaks_s3) == 0 and len(leaks_h5) == 0

    # Order-Inversion Phase-Flip Autopsy on SXS:BBH:2423
    print('\n  Order-Inversion Phase-Flip Autopsy on SXS:BBH:2423 (anom n=5 vs ZDM n=6 & n=7):')
    c5_N9_8 = fits_cz[9][0][16, 5, 0]
    c5_N6_16 = fits_cz[6][0][32, 5, 0]
    c5_N5_16 = fits_cz[5][0][32, 5, 0]
    c5_N5_18 = fits_cz[5][0][36, 5, 0]
    dphi_same_t = abs(np.angle(c5_N5_16 * np.conj(c5_N6_16)))
    dphi_trap = abs(np.angle(c5_N5_18 * np.conj(c5_N9_8)))
    print(f'    Anomalous n=5 (CZ drop at SAME t0=16M): N=6 -> N=5 phase flip = {dphi_same_t:.2f} rad ({math.degrees(dphi_same_t):.1f} deg)')
    print(f'    Anomalous n=5 (N=9@8M -> N=5@18M):      phase flip = {dphi_trap:.2f} rad ({math.degrees(dphi_trap):.1f} deg)')
    assert dphi_trap > 1.5 and dphi_same_t > 1.0
    c7_vals = [abs(fits_cz[N][0][16, 7, 0]) for N in (10, 9, 8, 7)]
    print(f'    n=7 magnitude collapse at t0=8M across N=10->7: {[round(x) for x in c7_vals]} ({c7_vals[0]/c7_vals[-1]:.2f}x collapse)')
    assert c7_vals[0] / c7_vals[-1] > 2.0

    # Direct Blaschke Theorem vs 32-Draw MC RMS Error on 2423 (N=9, t0=8M, sigma=1e-6)
    print('\n  Direct Blaschke Theorem vs 32-Draw MC RMS Error (SXS:BBH:2423, N=9, t0=8M, sigma=1e-6):')
    it8 = int(np.argmin(np.abs(t0_grid - 8.0)))
    F9 = blaschke_amplification(fits_cz[9][4])
    c_1e6 = 1 + 2 * n_draws
    for n in range(1, 7):
        tau_n = -1.0 / w22_cz[n].imag
        diffs = fits_cz[9][0][it8, n, c_1e6:c_1e6 + n_draws] - fits_cz[9][0][it8, n, 0]
        rms_emp = float(np.sqrt(np.mean(np.abs(diffs) ** 2)))
        rms_thm = (1e-6 / abs(w22_cz[n])) * math.exp(8.0 / tau_n) * math.sqrt(2.0 * 0.1 / tau_n) * float(F9[n])
        ratio = rms_emp / rms_thm
        print(f'    n={n}: F_n={F9[n]:9.2e}  RMS_emp={rms_emp:9.3e}  RMS_Blaschke={rms_thm:9.3e}  ratio={ratio:.3f}')
        assert 0.80 < ratio < 1.35

    # 32-Draw MC Noise Staircase on 2423 under error-tied err_hyb05 gate (propagating combined late + injected white PSD)
    print('\n  SXS:BBH:2423 32-Draw MC Noise Staircase (error-tied err_hyb05, N=n..10):')
    mc23 = {}
    for isig, sig in enumerate(sigmas):
        c0 = 1 + isig * n_draws
        sig_fl_mc = math.hypot(sig_floor_23, sig)
        # Combined PSD = psd_nl_23 + white noise sig^2 (for each mode, exact white variance adds sig^2 * L_norm^2)
        parts = []
        mc23[sig] = {}
        for n in range(1, 5):
            tau_n = -1.0 / w22_cz[n].imag
            passed, tmins = 0, []
            # Precompute exact combined SE for each N at this injected noise level sig
            se_comb = {}
            for N in range(n, 11):
                F_N = blaschke_amplification(fits_cz[N][4])[n]
                se_white_N = (sig / abs(w22_cz[n])) * np.exp(t0_grid / tau_n) * math.sqrt(2.0 * 0.1 / tau_n) * float(F_N)
                se_comb[N] = np.hypot(fits_cz[N][5][:, n], se_white_N)
            for di in range(n_draws):
                best_t = None
                for N in range(n, 11):
                    g = eval_error_tied_cce_gate(
                        t0_grid, fits_cz[N][0][:, n, c0 + di], fits_cz[N + 1][0][:, n, c0 + di],
                        se_comb[N], fits_cz[N][2][:, c0 + di], sig_fl_mc, tau_n, 'err_hyb05',
                    )
                    if g and (best_t is None or g['t_min'] < best_t):
                        best_t = g['t_min']
                if best_t is not None:
                    passed += 1; tmins.append(best_t)
            mc23[sig][n] = passed
            parts.append(f'n={n}:{passed:2d}/32({np.median(tmins):.1f}M)' if tmins else f'n={n}: 0/32')
        print(f'    sigma={sig:.0e}: ' + '  '.join(parts))
    assert mc23[1e-8][3] == 32 and mc23[1e-8][4] == 0 and mc23[1e-5][3] == 0

    # --- 2B. SXS:BBH:2420 (chi_f = 0.74640383) ---
    m20 = meta['pillar2']['SXS_BBH_2420']
    chif20, Meff20 = m20['chif'], m20['Mf_eff']
    n20 = data['p2_SXS_BBH_2420_n22']
    nl20 = data['p2_SXS_BBH_2420_n22_late']
    sig_late_20 = float(np.sqrt(np.mean(np.abs(nl20) ** 2)))
    psd_nl_20 = estimate_stationary_psd(nl20)
    print(f'\n--- SXS:BBH:2420 (chi_f={chif20:.8f}, Mf/Mref={Meff20:.6f}, sigma_late_News={sig_late_20:.2e}) ---')
    w22_20 = qnm.get_complete_22(chif20, n_max=11) / Meff20
    w320_20 = qnm.get(chif20, 3, 2, 0, True) / Meff20
    w321_20 = qnm.get(chif20, 3, 2, 1, True) / Meff20
    w322_20 = qnm.get(chif20, 3, 2, 2, True) / Meff20
    w420_20 = qnm.get(chif20, 4, 2, 0, True) / Meff20
    w520_20 = qnm.get(chif20, 5, 2, 0, True) / Meff20
    w440_20 = qnm.get(chif20, 4, 4, 0, True) / Meff20
    w200_20 = qnm.get(chif20, 2, 0, 0, True) / Meff20
    w300_20 = qnm.get(chif20, 3, 0, 0, True) / Meff20
    w400_20 = qnm.get(chif20, 4, 0, 0, True) / Meff20
    w220m_20 = qnm.get(chif20, 2, 2, 0, False) / Meff20
    w221m_20 = qnm.get(chif20, 2, 2, 1, False) / Meff20
    aux_g8 = np.array([
        w320_20, w321_20, w322_20, w420_20, w520_20, w220m_20, w221m_20,
        w440_20 - np.conj(w22_20[0]), w440_20 - np.conj(w320_20),
        w22_20[0] + w200_20, w22_20[0] - np.conj(w200_20),
        w22_20[0] + w300_20, w22_20[0] - np.conj(w300_20),
        w22_20[0] + w400_20, w22_20[0] - np.conj(w400_20),
    ], dtype=np.complex128)

    # Diagnose t>110M CCE boundary reflection on SXS:BBH:2420 (t_end=150M vs clean t_end=100M)
    om9_20 = np.concatenate([w22_20[:10], aux_g8])
    _, mm150, rms150, _ = fit_sweep_batch(u, n20, om9_20, np.array([8.0]), t_end=150.0, is_news=True, add_const=True)
    _, mm100, rms100, _ = fit_sweep_batch(u, n20, om9_20, np.array([8.0]), t_end=100.0, is_news=True, add_const=True)
    print(f'  Boundary-reflection audit (N=9, t0=8M): t_end=150M mm={mm150[0,0]:.2e} (RMS={rms150[0,0]:.2e}) '
          f'vs clean t_end=100M mm={mm100[0,0]:.2e} (RMS={rms100[0,0]:.2e}, {mm150[0,0]/mm100[0,0]:.0f}x cleaner!)')
    assert mm150[0, 0] / mm100[0, 0] > 100.0

    # Confirm reviewer #2 on v1's t_end=150M ungrounded flat10 gate for 2420 n=3 im-10%!
    fres_20_150 = _run_shifted_falsification_p2(
        u, n20, w22_20, aux_g8, psd_nl_20, sig_late_20, t0_grid, 150.0, 3,
        [('im-10%', -0.10, 0.0)], check_flat10=True,
    )
    print(f'  [Confirming Reviewer #2: on t_end=150M ungrounded flat10, 2420 n=3 im-10% passes at N={fres_20_150["im-10%"]["f10"]}!]')
    assert len(fres_20_150['im-10%']['f10']) >= 5

    # Clean pre-reflection t_end=100M full batch audit + MC staircase
    Y20 = np.empty((len(u), 1 + 5 * n_draws), dtype=np.complex128)
    Y20[:, 0] = n20
    col = 1
    for sig in sigmas[:5]:
        for _ in range(n_draws):
            Y20[:, col] = n20 + (rng.normal(size=len(u)) + 1j * rng.normal(size=len(u))) * (sig / math.sqrt(2.0))
            col += 1
    fits_20 = {}
    for N in range(1, 12):
        om = np.concatenate([w22_20[:N + 1], aux_g8])
        C_hat, mm, rms, cnd, se_c = fit_sweep_batch(
            u, Y20, om, t0_grid, t_end=100.0, is_news=True, add_const=True,
            psd_noise=psd_nl_20, n_se_modes=min(N + 1, 6),
        )
        fits_20[N] = (C_hat, mm, rms, cnd, om, se_c)

    sig_floor_20 = sig_late_20
    print('\n  Error-tied per-N schedule on SXS:BBH:2420 (LQ_8+const, clean t_end=100M, N=n..10 vs N+1<=11):')
    s3_20, h5_20 = {}, {}
    for n in range(1, 5):
        tau_n = -1.0 / w22_20[n].imag
        ps3, ph5 = [], []
        for N in range(n, 11):
            CN, CNp1 = fits_20[N][0][:, n, 0], fits_20[N + 1][0][:, n, 0]
            SEN, RMN = fits_20[N][5][:, n], fits_20[N][2][:, 0]
            gs3 = eval_error_tied_cce_gate(t0_grid, CN, CNp1, SEN, RMN, sig_floor_20, tau_n, 'strict3sig_err')
            gh5 = eval_error_tied_cce_gate(t0_grid, CN, CNp1, SEN, RMN, sig_floor_20, tau_n, 'err_hyb05')
            if gs3: ps3.append((N, gs3))
            if gh5: ph5.append((N, gh5))
        s3_20[n], h5_20[n] = ps3, ph5
        ss3 = ', '.join([f'N={N}:{w["t_min"]:.1f}M(|C|={w["C_abs"]:.1f})' for N, w in ps3]) if ps3 else 'FAIL'
        sh5 = ', '.join([f'N={N}:{w["t_min"]:.1f}M(|C|={w["C_abs"]:.1f},se<={w["max_se_pct"]:.2f}%)' for N, w in ph5]) if ph5 else 'FAIL'
        print(f'    2420 n={n}: strict3sig={ss3}')
        print(f'              err_hyb05 ={sh5}')
    assert len(s3_20[1]) >= 9 and len(s3_20[2]) >= 6 and len(s3_20[3]) == 0 and len(s3_20[4]) == 0
    assert len(h5_20[1]) >= 9 and len(h5_20[2]) >= 6 and len(h5_20[3]) == 0 and len(h5_20[4]) == 0

    print('\n  Shifted-Frequency Falsification Audit on SXS:BBH:2420 (t_end=100M, 8 +-10% shifts x 2 tau = 16 tests/mode):')
    for n in (1, 2):
        fres = _run_shifted_falsification_p2(
            u, n20, w22_20, aux_g8, psd_nl_20, sig_floor_20, t0_grid, 100.0, n, shifts_8,
        )
        leaks_s3 = {k: (v['s3_ex'], v['s3_md']) for k, v in fres.items() if v['s3_ex'] or v['s3_md']}
        leaks_h5 = {k: (v['h5_ex'], v['h5_md']) for k, v in fres.items() if v['h5_ex'] or v['h5_md']}
        print(f'    2420 n={n}: strict3sig leaks={leaks_s3 if leaks_s3 else "0/16 (ALL REJECTED)"} | err_hyb05 leaks={leaks_h5 if leaks_h5 else "0/16 (ALL REJECTED)"}')
        assert len(leaks_s3) == 0 and len(leaks_h5) == 0

    print('\n  SXS:BBH:2420 32-Draw MC Noise Staircase (error-tied err_hyb05, t_end=100M, N=n..10):')
    for isig, sig in enumerate(sigmas[:5]):
        c0 = 1 + isig * n_draws
        sig_fl_mc = math.hypot(sig_floor_20, sig)
        parts = []
        for n in range(1, 4):
            tau_n = -1.0 / w22_20[n].imag
            passed, tmins = 0, []
            se_comb = {}
            for N in range(n, 11):
                F_N = blaschke_amplification(fits_20[N][4])[n]
                se_white_N = (sig / abs(w22_20[n])) * np.exp(t0_grid / tau_n) * math.sqrt(2.0 * 0.1 / tau_n) * float(F_N)
                se_comb[N] = np.hypot(fits_20[N][5][:, n], se_white_N)
            for di in range(n_draws):
                best_t = None
                for N in range(n, 11):
                    g = eval_error_tied_cce_gate(
                        t0_grid, fits_20[N][0][:, n, c0 + di], fits_20[N + 1][0][:, n, c0 + di],
                        se_comb[N], fits_20[N][2][:, c0 + di], sig_fl_mc, tau_n, 'err_hyb05',
                    )
                    if g and (best_t is None or g['t_min'] < best_t):
                        best_t = g['t_min']
                if best_t is not None:
                    passed += 1; tmins.append(best_t)
            parts.append(f'n={n}:{passed:2d}/32({np.median(tmins):.1f}M)' if tmins else f'n={n}: 0/32')
        print(f'    sigma={sig:.0e}: ' + '  '.join(parts))
    print('  [PASS] Part 2 error-tied + frequency-falsified CCE audit verified (2423 n_max=3, 2420 n_max=2; 2423 n=4 & 2420 n=3 cleanly withdrawn).')


def verify_part3_cce(qnm, data, meta):
    print('\n========================================================================')
    print('PART 3 (PILLAR III): 5 FULL-BMS MULTI-LEV SXS CCE BINARIES & AUDIT OF #9936')
    print('========================================================================')
    aud = meta['wigner_d_9936_audit']
    print(f"  #9936 Wigner-D Sign-Bug Audit (bbh_q4_precessing, full_bms_preprocess.py):")
    print(f"    #9936 Euler (Rb=-y-ix): ||dh/du - N||/||N|| = {aud['dh_minus_N_rel_9936_bug']:.4f} "
          f"vs exact quat (Rb=-y+ix) = {aud['dh_minus_N_rel_exact_quat']:.2e} ({aud['improvement_factor']:.0f}x improvement)")
    assert aud['dh_minus_N_rel_9936_bug'] > 0.50 and aud['dh_minus_N_rel_exact_quat'] < 1e-5

    u = data['u_p3']
    t0_grid = np.round(np.arange(0.0, 40.001, 0.5), 4)
    sims = ['bbh_q4_precessing', 'bbh_q1_precessing', 'bbh_q4_antialigned_chi0_4',
            'bbh_q1_superkick', 'bbh_q1_aligned_chi0_2']

    print(f"\n  {'Binary':26s} {'q':>4s} {'chi_f':>7s} {'v_bef->v_aft':>18s} {'|dx_CoM|':>9s} {'G_aft':>8s} {'tilt':>6s} {'J_err':>6s} {'dLev':>8s} {'dR':>8s}")
    for sim in sims:
        m = meta['pillar3'][sim]
        dh = m['diag_hi']
        print(f"  {sim:26s} {m['q']:4.1f} {m['chif']:7.4f} {dh['v_bondi_before']:8.2e}->{dh['v_bondi_after']:7.1e} "
              f"{dh['delta_x_com_norm']:8.5f}M {dh['G_after_norm']:8.1e} {dh['spin_tilt_deg']:5.2f}d {dh['bondi_vs_ah_spin_deg']:5.3f}d "
              f"{m['rms_lev_0_80']:8.2e} {m['rms_rad_0_80']:8.2e}")
        assert dh['v_bondi_after'] < 1e-14 and dh['G_after_norm'] < 1e-11 and dh['bondi_vs_ah_spin_deg'] < 0.01

    for sim in sims:
        m = meta['pillar3'][sim]
        chif, Meff = m['chif'], m['Mf_eff']
        h_hi = data[f'p3_{sim}_hi_h22']
        h_lo = align_phase(h_hi, data[f'p3_{sim}_lo_h22'], u)
        h_rs = align_phase(h_hi, data[f'p3_{sim}_rsec_h22'], u)
        n_hi = data[f'p3_{sim}_hi_n22']
        n_lo = align_phase(n_hi, data[f'p3_{sim}_lo_n22'], u)
        n_rs = align_phase(n_hi, data[f'p3_{sim}_rsec_n22'], u)
        hm_hi = h_hi - data[f'p3_{sim}_hi_mem22']
        hm_lo = align_phase(hm_hi, data[f'p3_{sim}_lo_h22'] - data[f'p3_{sim}_lo_mem22'], u)
        hm_rs = align_phase(hm_hi, data[f'p3_{sim}_rsec_h22'] - data[f'p3_{sim}_rsec_mem22'], u)

        w22 = qnm.get_complete_22(chif, n_max=7) / Meff
        w320 = qnm.get(chif, 3, 2, 0, True) / Meff
        w321 = qnm.get(chif, 3, 2, 1, True) / Meff
        w420 = qnm.get(chif, 4, 2, 0, True) / Meff
        w440 = qnm.get(chif, 4, 4, 0, True) / Meff
        w200 = qnm.get(chif, 2, 0, 0, True) / Meff
        w220m = qnm.get(chif, 2, 2, 0, False) / Meff
        w221m = qnm.get(chif, 2, 2, 1, False) / Meff
        q_dom = [w440 - np.conj(w22[0])]
        q_3 = [w440 - np.conj(w22[0]), w22[0] + w200, w22[0] - np.conj(w200)]

        models = {
            'L_pure':    ([h_hi, h_lo, h_rs], [], False, None),
            'L_mix':     ([h_hi, h_lo, h_rs], [w320, w420, w220m], False, None),
            'LQ_dom':    ([h_hi, h_lo, h_rs], [w320, w420, w220m] + q_dom, False, None),
            'LQ_prec':   ([h_hi, h_lo, h_rs], [w320, w321, w420, w220m, w221m] + q_3, False, None),
            'LQ_nomem':  ([hm_hi, hm_lo, hm_rs], [w320, w420, w220m] + q_dom, False, None),
            'L_news':    ([n_hi, n_lo, n_rs], [w320, w420, w220m], True, None),
            'LQ_news':   ([n_hi, n_lo, n_rs], [w320, w420, w220m] + q_dom, True, None),
            'LT_BS_p6':  ([h_hi, h_lo, h_rs], [w320, w420, w220m], False, lambda ts, t0: [(ts + 15.0) ** (-6.0)]),
            'LT_Prompt': ([h_hi, h_lo, h_rs], [w320, w420, w220m], False, lambda ts, t0: [np.exp(-0.5 * (ts / 3.0) ** 2 - 1j * w22[0] * ts)]),
        }

        print(f'\n--- {sim} (q={m["q"]:.1f}, chi_f={chif:.5f}) ---')
        pass_summary = {}
        for mname, (sigs, aux, is_news, ex_fn) in models.items():
            Y = np.column_stack(sigs)
            fits = {}
            for N in range(1, 8):
                om = np.concatenate([w22[:N + 1], np.array(aux, dtype=np.complex128)]) if aux else w22[:N + 1]
                fits[N] = fit_sweep_batch(u, Y, om, t0_grid, t_end=100.0, is_news=is_news, extra_cols_fn=ex_fn)
            pass_summary[mname] = {}
            line_parts = [f'mm10(N4)={fits[4][1][20, 0]:.2e}']
            for n in (1, 2, 3):
                tau_n = -1.0 / w22[n].imag
                p10, p05, p2x = [], [], []
                for N in range(n, 7):
                    CN, CNp1 = fits[N][0][:, n, 0], fits[N + 1][0][:, n, 0]
                    ee = np.maximum(rolling_rms(CN - fits[N][0][:, n, 1]), rolling_rms(CN - fits[N][0][:, n, 2]))
                    g10 = eval_gate_nr(t0_grid, CN, CNp1, ee, tau_n, 'hyb10')
                    g05 = eval_gate_nr(t0_grid, CN, CNp1, ee, tau_n, 'hyb05')
                    g2x = eval_gate_nr(t0_grid, CN, CNp1, ee, tau_n, 'strict2x')
                    if g10: p10.append((N, g10))
                    if g05: p05.append((N, g05))
                    if g2x: p2x.append((N, g2x))
                pass_summary[mname][n] = (p10, p05, p2x)
                if p05 or p2x:
                    s = ','.join([f'N{N}:{g["t_min"]:.1f}M({g["C_abs"]:.2f})' for N, g in p05]) if p05 else '5%:FAIL'
                    if p2x:
                        s += f'[2x:N{p2x[0][0]}@{p2x[0][1]["t_min"]:.1f}M]'
                    line_parts.append(f'n{n}(5%)=[{s}]')
                elif p10:
                    s10 = ','.join([f'N{N}:{g["t_min"]:.1f}M({g["C_abs"]:.2f})' for N, g in p10])
                    line_parts.append(f'n{n}(10%-only)=[{s10}]')
            if sim == 'bbh_q4_precessing' and mname in ('L_mix', 'LQ_dom', 'L_news'):
                tau_r = -1.0 / w220m.imag
                pr10, pr05 = [], []
                for N in range(1, 7):
                    idx_r = N + 3
                    CrN, CrNp1 = fits[N][0][:, idx_r, 0], fits[N + 1][0][:, idx_r + 1, 0]
                    eer = np.maximum(rolling_rms(CrN - fits[N][0][:, idx_r, 1]), rolling_rms(CrN - fits[N][0][:, idx_r, 2]))
                    gr10 = eval_gate_nr(t0_grid, CrN, CrNp1, eer, tau_r, 'hyb10')
                    gr05 = eval_gate_nr(t0_grid, CrN, CrNp1, eer, tau_r, 'hyb05')
                    if gr10: pr10.append((N, gr10))
                    if gr05: pr05.append((N, gr05))
                pass_summary[mname]['ret0'] = (pr10, pr05)
                if pr10:
                    g0 = pr10[0][1]
                    line_parts.append(f'ret0=5%:N{[x[0] for x in pr05]}({g0["t_min"]:.1f}M,|C|={g0["C_abs"]:.5f})')
            print(f'  {mname:10s}: ' + ' | '.join(line_parts))

        if sim == 'bbh_q4_precessing':
            assert all(len(pass_summary[mn][1][0]) == 0 for mn in models)
            assert len(pass_summary['L_mix']['ret0'][0]) == 6
            assert len(pass_summary['L_news']['ret0'][1]) == 6
        elif sim == 'bbh_q1_precessing':
            assert len(pass_summary['L_mix'][1][1]) >= 4 and (len(pass_summary['L_news'][1][2]) >= 1 or len(pass_summary['LQ_news'][1][2]) >= 1)
            assert len(pass_summary['L_mix'][2][0]) == 0
        elif sim == 'bbh_q4_antialigned_chi0_4':
            assert len(pass_summary['L_mix'][1][1]) >= 5 and len(pass_summary['L_mix'][2][1]) == 0 and len(pass_summary['LQ_dom'][2][0]) == 0
        elif sim == 'bbh_q1_aligned_chi0_2':
            assert len(pass_summary['L_mix'][1][1]) >= 5 and len(pass_summary['L_mix'][3][0]) == 0

    # Shifted-frequency falsification check on Pillar III primary recoveries (hyb05)
    print('\n--- Pillar III Shifted-Frequency Falsification Checks (hyb05, +-10% shifts) ---')
    for sim, is_news, is_retro, tn, use_prec in [
        ('bbh_q4_precessing', True, True, 0, False),
        ('bbh_q1_precessing', False, False, 1, False),
        ('bbh_q4_antialigned_chi0_4', False, False, 1, False),
        ('bbh_q1_superkick', True, False, 1, False),
        ('bbh_q1_aligned_chi0_2', False, False, 2, True),
    ]:
        m = meta['pillar3'][sim]
        chif, Meff = m['chif'], m['Mf_eff']
        k = 'n22' if is_news else 'h22'
        hi = data[f'p3_{sim}_hi_{k}']
        lo = align_phase(hi, data[f'p3_{sim}_lo_{k}'], u)
        rs = align_phase(hi, data[f'p3_{sim}_rsec_{k}'], u)
        Y = np.column_stack([hi, lo, rs])
        w22 = qnm.get_complete_22(chif, n_max=7) / Meff
        w320 = qnm.get(chif, 3, 2, 0, True) / Meff
        w420 = qnm.get(chif, 4, 2, 0, True) / Meff
        w220m = qnm.get(chif, 2, 2, 0, False) / Meff
        if use_prec:
            w321 = qnm.get(chif, 3, 2, 1, True) / Meff
            w221m = qnm.get(chif, 2, 2, 1, False) / Meff
            w440 = qnm.get(chif, 4, 4, 0, True) / Meff
            w200 = qnm.get(chif, 2, 0, 0, True) / Meff
            aux0 = [w320, w321, w420, w220m, w221m, w440 - np.conj(w22[0]), w22[0] + w200, w22[0] - np.conj(w200)]
        else:
            aux0 = [w320, w420, w220m]
        leaks = []
        for slbl, dim, dre in [('im-10%', -0.10, 0), ('im+10%', 0.10, 0), ('re-10%', 0, -0.10), ('re+10%', 0, 0.10)]:
            w22_m = w22.copy(); aux_m = list(aux0)
            if is_retro:
                wr = aux_m[-1]; aux_m[-1] = complex(wr.real * (1 + dre), wr.imag * (1 + dim)); tau_t = -1.0 / wr.imag
            else:
                w22_m[tn] = complex(w22[tn].real * (1 + dre), w22[tn].imag * (1 + dim)); tau_t = -1.0 / w22[tn].imag
            fits = {N: fit_sweep_batch(u, Y, np.concatenate([w22_m[:N + 1], aux_m]), t0_grid, t_end=100.0, is_news=is_news) for N in range(1, 8)}
            for N in range(1 if is_retro else tn, 7):
                iN = (N + 3) if is_retro else tn
                iNp = (N + 4) if is_retro else tn
                CN, CNp1 = fits[N][0][:, iN, 0], fits[N + 1][0][:, iNp, 0]
                ee = np.maximum(rolling_rms(CN - fits[N][0][:, iN, 1]), rolling_rms(CN - fits[N][0][:, iN, 2]))
                if eval_gate_nr(t0_grid, CN, CNp1, ee, tau_t, 'hyb05'):
                    leaks.append((slbl, N))
        lbl_m = 'ret0 L_news' if is_retro else (f'n={tn} LQ_prec' if use_prec else (f'n={tn} L_news' if is_news else f'n={tn} L_mix'))
        print(f"  {sim:26s} ({lbl_m:12s}): hyb05 +-10% leaks = {leaks if leaks else '0/4 (ALL REJECTED)'}")
        assert len(leaks) == 0

    # Superkick hemispheric peak-time shift verification
    print('\n--- Superkick Hemispheric Peak-Time Asymmetry (bbh_q1_superkick) ---')
    ms = meta['pillar3']['bbh_q1_superkick']
    chif, Meff = ms['chif'], ms['Mf_eff']
    h_hi = data['p3_bbh_q1_superkick_hi_h22']
    h_lo = align_phase(h_hi, data['p3_bbh_q1_superkick_lo_h22'], u)
    h_rs = align_phase(h_hi, data['p3_bbh_q1_superkick_rsec_h22'], u)
    hm2_hi = data['p3_bbh_q1_superkick_hi_h2m2']
    hm2_lo = align_phase(hm2_hi, data['p3_bbh_q1_superkick_lo_h2m2'], u)
    hm2_rs = align_phase(hm2_hi, data['p3_bbh_q1_superkick_rsec_h2m2'], u)
    hl2 = data['p3_bbh_q1_superkick_hi_hl2_norm']
    nl2 = data['p3_bbh_q1_superkick_hi_nl2_norm']
    tpk_l2 = float(u[np.argmax(hl2)])
    tpk_2m2 = float(u[np.argmax(np.abs(hm2_hi))])
    tpk_nl2 = float(u[np.argmax(nl2)])
    w22 = qnm.get_complete_22(chif, n_max=7) / Meff
    w320 = qnm.get(chif, 3, 2, 0, True) / Meff
    w420 = qnm.get(chif, 4, 2, 0, True) / Meff
    w220m = qnm.get(chif, 2, 2, 0, False) / Meff
    tau1 = -1.0 / w22[1].imag
    exp_fac = math.exp(tpk_l2 / tau1)
    print(f'  Peaks: |h22|={np.max(np.abs(h_hi)):.4f}@0.0M, |h_l=2|={np.max(hl2):.4f}@+{tpk_l2:.2f}M, |h_{{2,-2}}|={np.max(np.abs(hm2_hi)):.4f}@+{tpk_2m2:.2f}M, |N_l=2|@+{tpk_nl2:.2f}M')
    print(f'  Exact exponential clock-shift factor exp(+{tpk_l2:.1f}/tau1) = {exp_fac:.3f} (tau1={tau1:.4f}M)')
    Ysk_h = np.column_stack([h_hi, h_lo, h_rs])
    n_sk_hi = data['p3_bbh_q1_superkick_hi_n22']
    n_sk_lo = align_phase(n_sk_hi, data['p3_bbh_q1_superkick_lo_n22'], u)
    n_sk_rs = align_phase(n_sk_hi, data['p3_bbh_q1_superkick_rsec_n22'], u)
    Ysk_n = np.column_stack([n_sk_hi, n_sk_lo, n_sk_rs])
    c1_news_by_ref = {}
    for lbl, sh in [('t_ref=|h22|', 0.0), ('t_ref=|h_l=2|', tpk_l2)]:
        fits_n = {N: fit_sweep_batch(u - sh, Ysk_n, np.concatenate([w22[:N + 1], [w320, w420, w220m]]), t0_grid, t_end=100.0 - sh, is_news=True) for N in range(1, 8)}
        res_n = []
        for N in range(1, 7):
            CN, CNp1 = fits_n[N][0][:, 1, 0], fits_n[N + 1][0][:, 1, 0]
            ee = np.maximum(rolling_rms(CN - fits_n[N][0][:, 1, 1]), rolling_rms(CN - fits_n[N][0][:, 1, 2]))
            g = eval_gate_nr(t0_grid, CN, CNp1, ee, tau1, 'hyb05')
            if g: res_n.append((N, round(g['t_min'], 1), round(g['C_abs'], 2)))
        c1_news_by_ref[lbl] = res_n
        print(f'    {lbl:15s} (L_news, hyb05): n=1 = {res_n}')
        fits_h = {N: fit_sweep_batch(u - sh, Ysk_h, np.concatenate([w22[:N + 1], [w320, w420, w220m]]), t0_grid, t_end=100.0 - sh) for N in range(1, 8)}
        res_h = []
        for N in range(1, 7):
            CN, CNp1 = fits_h[N][0][:, 1, 0], fits_h[N + 1][0][:, 1, 0]
            ee = np.maximum(rolling_rms(CN - fits_h[N][0][:, 1, 1]), rolling_rms(CN - fits_h[N][0][:, 1, 2]))
            g = eval_gate_nr(t0_grid, CN, CNp1, ee, tau1, 'hyb10')
            if g: res_h.append((N, round(g['t_min'], 1), round(g['C_abs'], 2)))
        print(f'    {lbl:15s} (L_mix,  hyb10): n=1 = {res_h}')
    Ym2 = np.column_stack([hm2_hi, hm2_lo, hm2_rs])
    w2m2 = -np.conj(w22)
    fits_m2 = {N: fit_sweep_batch(u - tpk_2m2, Ym2, np.concatenate([w2m2[:N + 1], [-np.conj(w320), -np.conj(w420), -np.conj(w220m)]]), t0_grid, t_end=100.0 - tpk_2m2) for N in range(1, 8)}
    res_m2 = []
    for N in range(1, 7):
        CN, CNp1 = fits_m2[N][0][:, 1, 0], fits_m2[N + 1][0][:, 1, 0]
        ee = np.maximum(rolling_rms(CN - fits_m2[N][0][:, 1, 1]), rolling_rms(CN - fits_m2[N][0][:, 1, 2]))
        g = eval_gate_nr(t0_grid, CN, CNp1, ee, tau1, 'hyb10')
        if g: res_m2.append((N, round(g['t_min'], 1), round(g['C_abs'], 2)))
    print(f'    (2,-2)@own peak (L_mix,  hyb10): n=1 = {res_m2}')
    assert abs(c1_news_by_ref['t_ref=|h22|'][0][2] / c1_news_by_ref['t_ref=|h_l=2|'][0][2] - exp_fac) < 0.35

    # BMS Frame Ablation Table across all 3 asymmetric CCE binaries (L_mix, N=4)
    print('\n--- BMS Frame Ablations across Asymmetric CCE Binaries (L_mix, N=4) ---')
    t_ev = np.array([10.0, 15.0, 20.0])
    for sim in ['bbh_q4_precessing', 'bbh_q1_precessing', 'bbh_q1_superkick']:
        m = meta['pillar3'][sim]
        chif, Meff = m['chif'], m['Mf_eff']
        h_full = data[f'p3_{sim}_hi_h22']
        w22 = qnm.get_complete_22(chif, n_max=5) / Meff
        om = np.concatenate([w22[:5], [qnm.get(chif, 3, 2, 0, True) / Meff, qnm.get(chif, 4, 2, 0, True) / Meff, qnm.get(chif, 2, 2, 0, False) / Meff]])
        abls = [k for k in ['nocom', 'ah1', 'notilt'] if f'p3_{sim}_abl_{k}_h22' in data]
        Y = np.column_stack([h_full] + [align_phase(h_full, data[f'p3_{sim}_abl_{k}_h22'], u) for k in abls])
        C, mm, _, _ = fit_sweep_batch(u, Y, om, t_ev, t_end=100.0)
        for ia, k in enumerate(abls, start=1):
            dC0 = abs(C[0, 0, ia] - C[0, 0, 0]) / abs(C[0, 0, 0]) * 100.0
            dC1_10 = abs(C[0, 1, ia] - C[0, 1, 0]) / abs(C[0, 1, 0]) * 100.0
            dC1_15 = abs(C[1, 1, ia] - C[1, 1, 0]) / abs(C[1, 1, 0]) * 100.0
            dC1_20 = abs(C[2, 1, ia] - C[2, 1, 0]) / abs(C[2, 1, 0]) * 100.0
            mm_r = mm[0, ia] / max(1e-30, mm[0, 0])
            print(f'  {sim:20s} vs {k:6s}: mm_ratio(10M)={mm_r:6.2f}x | dC0(10M)={dC0:5.2f}% | dC1(10/15/20M)={dC1_10:6.2f}%/{dC1_15:7.2f}%/{dC1_20:7.2f}%')
            if sim == 'bbh_q4_precessing' and k == 'notilt':
                assert mm_r > 50.0 and dC1_10 > 300.0
            if sim == 'bbh_q1_precessing' and k == 'notilt':
                assert dC1_10 > 10.0 and dC1_20 > 50.0
    print('  [PASS] Part 3 Full-BMS CCE binaries, #9936 audit, retrograde detection, superkick shift & ablations verified.')


def verify_part4_v3(qnm, data, meta):
    print('\n========================================================================')
    print('PART 4 (PILLAR IV): ULTRA-HIGH-SPIN SXS:BBH:0178 & ECCENTRICITY LADDER')
    print('========================================================================')
    u = data['u_p4']
    t0_grid = np.round(np.arange(0.0, 40.001, 0.5), 4)

    # --- 4A. SXS:BBH:0178 (chi_f = 0.94993) ---
    m0 = meta['pillar4']['SXS_BBH_0178']
    chif, Meff = m0['chif'], m0['Mf_eff']
    h_hi = data['p4_SXS_BBH_0178_hi_h22']
    h_lo = align_phase(h_hi, data['p4_SXS_BBH_0178_lo_h22'], u)
    n_hi = data['p4_SXS_BBH_0178_hi_n22']
    n_lo = align_phase(n_hi, data['p4_SXS_BBH_0178_lo_n22'], u)
    w22 = qnm.get_complete_22(chif, n_max=8) / Meff
    w320 = qnm.get(chif, 3, 2, 0, True) / Meff
    w420 = qnm.get(chif, 4, 2, 0, True) / Meff
    w440 = qnm.get(chif, 4, 4, 0, True) / Meff
    w220m = qnm.get(chif, 2, 2, 0, False) / Meff
    q_dom = [w440 - np.conj(w22[0])]
    print(f'\n--- SXS:BBH:0178 (chi_f={chif:.6f}, q=1.0, dLev={m0["rms_lev_0_80"]:.2e}) ---')
    p0178 = {}
    for mname, sigs, aux, is_news in [
        ('L_pure', [h_hi, h_lo], [], False),
        ('L_mix',  [h_hi, h_lo], [w320, w420, w220m], False),
        ('LQ_dom', [h_hi, h_lo], [w320, w420, w220m] + q_dom, False),
        ('L_news', [n_hi, n_lo], [w320, w420, w220m], True),
    ]:
        Y = np.column_stack(sigs)
        fits = {N: fit_sweep_batch(u, Y, np.concatenate([w22[:N + 1], aux]) if aux else w22[:N + 1], t0_grid, t_end=100.0, is_news=is_news) for N in range(1, 9)}
        parts = [f'mm10(N4)={fits[4][1][20, 0]:.2e}']
        p0178[mname] = {}
        for n in (1, 2, 3):
            tau_n = -1.0 / w22[n].imag
            p10, p05, p2x = [], [], []
            for N in range(n, 8):
                CN, CNp1 = fits[N][0][:, n, 0], fits[N + 1][0][:, n, 0]
                ee = rolling_rms(CN - fits[N][0][:, n, 1])
                g10 = eval_gate_nr(t0_grid, CN, CNp1, ee, tau_n, 'hyb10')
                g05 = eval_gate_nr(t0_grid, CN, CNp1, ee, tau_n, 'hyb05')
                g2x = eval_gate_nr(t0_grid, CN, CNp1, ee, tau_n, 'strict2x')
                if g10: p10.append((N, g10))
                if g05: p05.append((N, g05))
                if g2x: p2x.append((N, g2x))
            p0178[mname][n] = (p10, p05, p2x)
            if p05 or p2x:
                s = ','.join([f'N{N}:{g["t_min"]:.1f}M({g["C_abs"]:.1f})' for N, g in p05]) if p05 else '5%:FAIL'
                if p2x:
                    s += f'[2x:N{p2x[0][0]}@{p2x[0][1]["t_min"]:.1f}M]'
                parts.append(f'n{n}=[{s}]')
            elif p10:
                parts.append(f'n{n}(10%)=[' + ','.join([f'N{N}:{g["t_min"]:.1f}M({g["C_abs"]:.1f})' for N, g in p10]) + ']')
        print(f'  {mname:8s}: ' + ' | '.join(parts))
    assert len(p0178['L_mix'][1][1]) >= 5 and len(p0178['L_mix'][1][2]) >= 4 and len(p0178['L_mix'][3][0]) == 0
    assert len(p0178['LQ_dom'][3][0]) == 0

    # --- 4B. 6-Binary Iso-chi_f Eccentricity Ladder (e = 0.18 -> 0.80) ---
    ecc_sims = ['SXS_BBH_1357', 'SXS_BBH_1360', 'SXS_BBH_1362', 'SXS_BBH_2522', 'SXS_BBH_2525', 'SXS_BBH_2527']
    print(f"\n--- 6-Binary Iso-chi_f Eccentricity Ladder (q=1, chi_f=0.685..0.692, e=0.18->0.80) ---")
    print(f"  {'Sim':12s} {'e_ref':>6s} {'chi_f':>7s} {'dLev':>8s} | {'|C220|':>7s} {'|C221|':>7s} {'t1_5%(N5)':>9s} {'2x':>3s} {'nmax':>4s} | {'mm2 L_mix':>10s} {'LQ_dom':>10s} {'LT_BS':>10s} | {'late_hi':>9s} {'late_dL':>9s}")
    c0_list, c1_list = [], []
    for sim in ecc_sims:
        ms = meta['pillar4'][sim]
        chif, Meff = ms['chif'], ms['Mf_eff']
        h_hi = data[f'p4_{sim}_hi_h22']
        h_lo = align_phase(h_hi, data[f'p4_{sim}_lo_h22'], u)
        w22 = qnm.get_complete_22(chif, n_max=7) / Meff
        w320 = qnm.get(chif, 3, 2, 0, True) / Meff
        w420 = qnm.get(chif, 4, 2, 0, True) / Meff
        w440 = qnm.get(chif, 4, 4, 0, True) / Meff
        w220m = qnm.get(chif, 2, 2, 0, False) / Meff
        Y = np.column_stack([h_hi, h_lo])
        aux_mix = [w320, w420, w220m]
        fits = {N: fit_sweep_batch(u, Y, np.concatenate([w22[:N + 1], aux_mix]), t0_grid, t_end=100.0) for N in range(1, 8)}
        tau1, tau2 = -1.0 / w22[1].imag, -1.0 / w22[2].imag
        p1_05, p1_2x, p2_10 = [], [], []
        for N in range(1, 7):
            ee1 = rolling_rms(fits[N][0][:, 1, 0] - fits[N][0][:, 1, 1])
            g1_05 = eval_gate_nr(t0_grid, fits[N][0][:, 1, 0], fits[N + 1][0][:, 1, 0], ee1, tau1, 'hyb05')
            g1_2x = eval_gate_nr(t0_grid, fits[N][0][:, 1, 0], fits[N + 1][0][:, 1, 0], ee1, tau1, 'strict2x')
            if g1_05: p1_05.append((N, g1_05))
            if g1_2x: p1_2x.append((N, g1_2x))
            if N >= 2:
                ee2 = rolling_rms(fits[N][0][:, 2, 0] - fits[N][0][:, 2, 1])
                g2 = eval_gate_nr(t0_grid, fits[N][0][:, 2, 0], fits[N + 1][0][:, 2, 0], ee2, tau2, 'hyb10')
                if g2: p2_10.append((N, g2))
        nmax = 2 if p2_10 else (1 if p1_05 else 0)
        g1_n5 = [g for N, g in p1_05 if N == 5][0]
        c0_val = float(abs(fits[5][0][20, 0, 0]))
        c1_val = g1_n5['C_abs']
        c0_list.append(c0_val); c1_list.append(c1_val)

        t10 = np.array([10.0])
        ex_bs = lambda ts, t0: [(ts + 15.0) ** (-6.0)]
        mm_mix = float(fits[2][1][20, 0])
        mm_qd = float(fit_sweep_batch(u, h_hi, np.concatenate([w22[:3], aux_mix, [w440 - np.conj(w22[0])]]), t10, t_end=100.0)[1][0, 0])
        mm_bs = float(fit_sweep_batch(u, h_hi, np.concatenate([w22[:3], aux_mix]), t10, t_end=100.0, extra_cols_fn=ex_bs)[1][0, 0])
        n_hi = data[f'p4_{sim}_hi_n22']
        mm4n_qd = float(fit_sweep_batch(u, n_hi, np.concatenate([w22[:5], aux_mix, [w440 - np.conj(w22[0])]]), t10, t_end=100.0, is_news=True)[1][0, 0])
        mm4n_bs = float(fit_sweep_batch(u, n_hi, np.concatenate([w22[:5], aux_mix]), t10, t_end=100.0, is_news=True, extra_cols_fn=ex_bs)[1][0, 0])

        m_late = (u >= 70.0) & (u <= 130.0)
        ts_l = u[m_late]
        Al = np.column_stack([
            np.exp(-1j * w22[0] * (ts_l - 70.0)),
            np.exp(-1j * w320 * (ts_l - 70.0)),
            np.exp(-1j * w220m * (ts_l - 70.0)),
            np.ones_like(ts_l, dtype=np.complex128),
        ])
        res_hi = h_hi[m_late] - Al @ np.linalg.lstsq(Al, h_hi[m_late], rcond=None)[0]
        res_lo = h_lo[m_late] - Al @ np.linalg.lstsq(Al, h_lo[m_late], rcond=None)[0]
        rms_hi_l = float(np.sqrt(np.mean(np.abs(res_hi) ** 2)))
        rms_dl_l = float(np.sqrt(np.mean(np.abs(res_hi - res_lo) ** 2)))

        print(f"  {sim:12s} {ms['e_ref']:6.3f} {chif:7.4f} {ms['rms_lev_0_80']:8.2e} | "
              f"{c0_val:7.4f} {c1_val:7.3f} {g1_n5['t_min']:8.1f}M {'Y' if p1_2x else 'N':>3s} {nmax:4d} | "
              f"{mm_mix:10.2e} {mm_qd:10.2e} {mm_bs:10.2e} | {rms_hi_l:9.2e} {rms_dl_l:9.2e}")
        assert nmax == 1 and g1_n5['t_min'] <= 2.0
        assert mm_qd < mm_bs and mm4n_qd < mm4n_bs
        assert rms_dl_l > rms_hi_l

    dC0_pct = (c0_list[-1] / c0_list[0] - 1.0) * 100.0
    dC1_pct = (c1_list[-1] / c1_list[0] - 1.0) * 100.0
    print(f'  Eccentricity scaling (e=0.181 -> 0.799): |C220| {c0_list[0]:.4f}->{c0_list[-1]:.4f} ({dC0_pct:+.2f}%), |C221| {c1_list[0]:.3f}->{c1_list[-1]:.3f} ({dC1_pct:+.2f}%)')
    assert dC0_pct > 4.0 and dC1_pct > 9.0

    # Shifted-frequency falsification check on Pillar IV (SXS:BBH:0178 & SXS:BBH:2527 n=1 under hyb05 + strict2x)
    print('\n--- Pillar IV Shifted-Frequency Falsification Checks (L_mix n=1, +-10% shifts) ---')
    for sim, Nmax in [('SXS_BBH_0178', 7), ('SXS_BBH_2527', 6)]:
        ms = meta['pillar4'][sim]
        chif, Meff = ms['chif'], ms['Mf_eff']
        hi = data[f'p4_{sim}_hi_h22']
        lo = align_phase(hi, data[f'p4_{sim}_lo_h22'], u)
        Y = np.column_stack([hi, lo])
        w22 = qnm.get_complete_22(chif, n_max=Nmax + 1) / Meff
        aux0 = [qnm.get(chif, 3, 2, 0, True) / Meff, qnm.get(chif, 4, 2, 0, True) / Meff, qnm.get(chif, 2, 2, 0, False) / Meff]
        tau1 = -1.0 / w22[1].imag
        leaks_05, leaks_2x = [], []
        for slbl, dim, dre in [('im-10%', -0.10, 0), ('im+10%', 0.10, 0), ('re-10%', 0, -0.10), ('re+10%', 0, 0.10)]:
            w22_m = w22.copy()
            w22_m[1] = complex(w22[1].real * (1 + dre), w22[1].imag * (1 + dim))
            fits = {N: fit_sweep_batch(u, Y, np.concatenate([w22_m[:N + 1], aux0]), t0_grid, t_end=100.0) for N in range(1, Nmax + 2)}
            for N in range(1, Nmax + 1):
                CN, CNp1 = fits[N][0][:, 1, 0], fits[N + 1][0][:, 1, 0]
                ee = rolling_rms(CN - fits[N][0][:, 1, 1])
                if eval_gate_nr(t0_grid, CN, CNp1, ee, tau1, 'hyb05'): leaks_05.append((slbl, N))
                if eval_gate_nr(t0_grid, CN, CNp1, ee, tau1, 'strict2x'): leaks_2x.append((slbl, N))
        print(f'  {sim:12s} n=1: hyb05 leaks={leaks_05 if leaks_05 else "0/4 (ALL REJECTED)"} | strict2x leaks={leaks_2x if leaks_2x else "0/4 (ALL REJECTED)"}')
        assert len(leaks_05) == 0 and len(leaks_2x) == 0
    # Also audit SXS:BBH:0178 n=2 (only passes loose hyb10, NOT hyb05)
    ms0 = meta['pillar4']['SXS_BBH_0178']
    chif0, Meff0 = ms0['chif'], ms0['Mf_eff']
    hi0 = data['p4_SXS_BBH_0178_hi_h22']
    lo0 = align_phase(hi0, data['p4_SXS_BBH_0178_lo_h22'], u)
    Y0 = np.column_stack([hi0, lo0])
    w220 = qnm.get_complete_22(chif0, n_max=8) / Meff0
    aux0 = [qnm.get(chif0, 3, 2, 0, True) / Meff0, qnm.get(chif0, 4, 2, 0, True) / Meff0, qnm.get(chif0, 2, 2, 0, False) / Meff0]
    tau20 = -1.0 / w220[2].imag
    leaks_0178_n2_05, leaks_0178_n2_10 = [], []
    for slbl, dim, dre in [('im-10%', -0.10, 0), ('im+10%', 0.10, 0), ('re-10%', 0, -0.10), ('re+10%', 0, 0.10)]:
        wm = w220.copy(); wm[2] = complex(w220[2].real * (1 + dre), w220[2].imag * (1 + dim))
        fits = {N: fit_sweep_batch(u, Y0, np.concatenate([wm[:N + 1], aux0]), t0_grid, t_end=100.0) for N in range(2, 9)}
        for N in range(2, 8):
            CN, CNp1 = fits[N][0][:, 2, 0], fits[N + 1][0][:, 2, 0]
            ee = rolling_rms(CN - fits[N][0][:, 2, 1])
            if eval_gate_nr(t0_grid, CN, CNp1, ee, tau20, 'hyb05'): leaks_0178_n2_05.append((slbl, N))
            if eval_gate_nr(t0_grid, CN, CNp1, ee, tau20, 'hyb10'): leaks_0178_n2_10.append((slbl, N))
    print(f'  SXS_BBH_0178 n=2: hyb05 leaks={leaks_0178_n2_05 if leaks_0178_n2_05 else "0/4"} (exact also FAILS hyb05) | hyb10 leaks={leaks_0178_n2_10} (provisional only)')
    assert len(leaks_0178_n2_05) == 0
    print('  [PASS] Part 4 ultra-high-spin SXS:BBH:0178 & iso-chi_f eccentricity ladder verified.')


def main():
    t0 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    npz_path = os.path.join(here, 'ringdown_data.npz')
    assert os.path.exists(npz_path), f'Missing local dataset {npz_path}'
    data = np.load(npz_path)
    meta = json.loads(str(data['metadata_json']))
    print(f'Loaded {npz_path} ({len(data.files)} arrays, {len(meta["raw_sha256"])} raw HDF5 SHA-256 provenance records).')

    qnm = KerrQNMCache()
    verify_part0_qnm(qnm)
    verify_part1_blaschke(qnm)
    verify_part2_giesler(qnm, data, meta)
    verify_part3_cce(qnm, data, meta)
    verify_part4_v3(qnm, data, meta)

    print(f'\n========================================================================')
    print(f'ALL PC-2461 VERIFICATION CHECKS PASSED (exit 0) in {time.time() - t0:.2f}s!')
    print(f'========================================================================')


if __name__ == '__main__':
    main()
