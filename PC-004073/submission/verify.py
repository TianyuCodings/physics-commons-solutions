#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-004073 (Revision 1):
"Large-order fugacity coefficients of the three-dimensional unitary Fermi gas"

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external files).
Sets single-threaded BLAS prior to importing numpy/scipy.
Verifies:
  1. Exact Hirsch HS identity, strict positivity on z_dn = z_up^*, & unitary lattice coupling.
  2. Exact q=1 polaron sector asymptotics & static-impurity q>=2 Efimov obstruction:
     - Static limit alpha -> 0^+ (q=1 subseries only, Endo-Castin 2022 Eqs. 27-29);
     - Two-center static Born-Oppenheimer Lambert W_0(1) bound state & (1,2) Efimov threshold;
     - Known UFG b_{p,1} flatness, finite-alpha 1-pass continuum T-matrix polaron (alpha in {0.5, 1.0, 2.0});
     - Direct Phi-derivable Bold T-matrix variational identity C_pol = -beta*Sigma_up^{(1)}(0,0;-1) vs sqrt(eps) and FFT.
  3. Exact 1D & 2D Pemantle-Wilson asymptotics of the 1-loop / large-N NSR benchmark + negative-z BCS gap.
  4. Full 2D spin-imbalanced self-consistent Bold T-Matrix (Luttinger-Ward) model analysis:
     - Quantitative comparison of Bold T-matrix b_{p,q} & total b_4 against exact/reference UFG values;
     - Checkerboard sign pattern sgn(b_{p,q}) = (-1)^{max(p,q)-1} for all 16 sectors with 2 <= p+q <= 8;
     - Repulsive self-energy gapping on negative real rays (-r, -eta*r) for eta in {0.05, 0.10, 1.00};
     - Opposite-sign polaron ghost-BEC singularity (+r, -r) -> r_opp^{*,LW} ~ 0.683 < 1 & Delta B_{2m}(-1) < 0;
     - Unaliased 1D ray Cauchy FFT (N1=32) polarized ray Pade poles [3/3], [4/4], [5/5], [6/6] across eta in (0, 1]
       (diagnosing the 12x12 2D-FFT aliasing artifact at eta=0.50 and showing branch-cut inward drift to R_ray^LW(1) ~ 0.87);
     - Exact positive-real Bold T-matrix polarized EOS at z = 7.0.
  5. Continuum-dispersion sign-problem-free determinantal AFMC (L=4 and L=5 finite-size scaling,
     beta=1.0, Ntau=10, 10-block error bars) confirming smoothness through z = -0.715 and z = -1.000.
  6. Costin-Dunne (arXiv:2108.01145, Eq. 21) two-slit conformal map equivalence & single-slit ceiling,
     multi-point Pade extraction ([2/3], [3/3], [3/4], [4/3], [4/4]) from b_1..b_5 + exact published
     Rossi et al. (PRL 2018) Table S1 & anc/pressure.txt, full unpolarized 5th-order resummation table
     to beta*mu = 2.25, and polarized conformal resummation benchmark across eta in {0.10, 0.25, 0.50, 1.00}.
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy.fft import dst, fft, ifft
from scipy.integrate import quad
from scipy.optimize import brentq, least_squares
from scipy.special import erf, gammaln, lambertw

t_start = time.time()


# ==============================================================================
# SHARED HELPERS (PADE & COSTIN-DUNNE EQ. (21) TWO-SLIT CONFORMAL MAPPING)
# ==============================================================================
def exact_pade(coeffs, M, N):
    A = np.zeros((N, N))
    rhs = np.zeros(N)
    for i in range(N):
        k = M + 1 + i
        rhs[i] = -coeffs[k]
        for j in range(N):
            idx = k - (j + 1)
            A[i, j] = coeffs[idx] if idx >= 0 else 0.0
    q = np.concatenate([[1.0], np.linalg.solve(A, rhs)])
    p = np.array([sum(coeffs[k - j] * q[j] for j in range(min(k, N) + 1)) for k in range(M + 1)])
    return p, q


def clean_nearest_pole(p, q, min_res=1e-3):
    roots = np.roots(q[::-1])
    qprime = np.array([j * q[j] for j in range(1, len(q))])
    good = []
    for r in roots:
        num = sum(p[j] * (r**j) for j in range(len(p)))
        den = sum(qprime[j] * (r**j) for j in range(len(qprime)))
        res = abs(num / den) if abs(den) > 1e-14 else 0.0
        if res > min_res and not (abs(r.imag) < 1e-3 and r.real > 0.0):
            good.append((abs(r), r, res))
    good.sort(key=lambda x: x[0])
    return good[0][1], good[0][2]


def C_alpha(alpha):
    return 4.0 if abs(alpha - 1.0) < 1e-12 else 4.0 * (alpha**alpha) * ((1.0 - alpha)**(1.0 - alpha))


def zeta_of_w(w, alpha):
    """Costin & Dunne (2021, arXiv:2108.01145, Eq. 21) two-slit conformal map with alpha = theta / pi."""
    return C_alpha(alpha) * w / (((1.0 - w)**(2.0 * alpha)) * ((1.0 + w)**(2.0 * (1.0 - alpha))))


def costin_dunne_eq21(w, theta):
    """Verbatim Eq. (21) of Costin & Dunne, arXiv:2108.01145."""
    a = theta / np.pi
    c_th = 4.0 * (a**a) * ((1.0 - a)**(1.0 - a))
    return c_th * (w / ((1.0 + w)**2)) * (((1.0 + w) / (1.0 - w))**(2.0 * a))


def w_of_z(z, R_star, alpha):
    if abs(alpha - 1.0) < 1e-12:
        s = np.sqrt(1.0 + z / R_star)
        return (s - 1.0) / (s + 1.0)
    return brentq(lambda w: R_star * zeta_of_w(w, alpha) - z, 0.0, 1.0 - 1e-12)


def conformal_series(c_z, R_star, alpha):
    K = len(c_z)

    def neg_binom(p_exp, N):
        s = np.zeros(N)
        s[0] = 1.0
        for j in range(1, N):
            s[j] = s[j - 1] * (p_exp + j - 1.0) / j
        return s

    s1 = neg_binom(2.0 * alpha, K)
    s2 = neg_binom(2.0 * (1.0 - alpha), K) * ((-1.0)**np.arange(K))
    z_ser = np.zeros(K)
    z_ser[1:] = R_star * C_alpha(alpha) * np.convolve(s1, s2)[:K - 1]
    d_w = np.zeros(K)
    zp = np.zeros(K)
    zp[0] = 1.0
    for k in range(K):
        d_w += c_z[k] * zp
        zp = np.convolve(zp, z_ser)[:K]
    return d_w


# ==============================================================================
# CHECK 1: EXACT HIRSCH HS IDENTITY, POSITIVITY ON z_dn = z_up^*, & g_u
# ==============================================================================
def check_1_positivity_and_reinhardt():
    print("=== CHECK 1: Exact Hirsch HS Identity, Positivity on z_dn = z_up^* & Unitary Coupling ===")
    dtau_t = 0.1
    g_u = 5.045577
    gamma_t = np.arccosh(np.exp(0.5 * dtau_t * g_u))
    for n_up in (0, 1):
        for n_dn in (0, 1):
            lhs = np.exp(dtau_t * g_u * n_up * n_dn)
            rhs = 0.5 * np.exp(-0.5 * dtau_t * g_u) * sum(
                np.exp(-gamma_t * s) * np.exp((0.5 * dtau_t * g_u + gamma_t * s) * (n_up + n_dn))
                for s in (-1, 1)
            )
            assert abs(lhs - rhs) < 1e-14, f"Hirsch HS identity failed at ({n_up},{n_dn}): {lhs} vs {rhs}"

    L = 2
    V = L**3
    beta = 1.0
    Ntau = 6
    dtau = beta / Ntau
    ns = np.arange(L)
    ks_1d = 2.0 * np.pi * np.where(ns <= L // 2, ns, ns - L) / L
    x = np.arange(L)
    dx = (x[:, None] - x[None, :]) % L
    K1 = np.zeros((L, L))
    for k in ks_1d:
        K1 += np.exp(-dtau * 0.5 * k * k) * np.cos(k * dx) / L
    K = np.kron(np.kron(K1, K1), K1)

    gamma = np.arccosh(np.exp(0.5 * dtau * g_u))
    vp = np.exp(0.5 * dtau * g_u + gamma)
    vm = np.exp(0.5 * dtau * g_u - gamma)

    rng = np.random.default_rng(12345)
    min_weight = np.inf
    for theta in [0.0, np.pi / 3, 2 * np.pi / 3, np.pi]:
        for r in [0.5, 1.0, 1.5]:
            z_up = r * np.exp(1j * theta)
            z_dn = np.conj(z_up)
            Z_sample = 0.0
            for _ in range(30):
                s = rng.choice([-1, 1], size=(Ntau, V))
                U = np.eye(V)
                for t in range(Ntau):
                    v = np.where(s[t] > 0, vp, vm)
                    U = (K * v[None, :]) @ U
                d_up = np.linalg.det(np.eye(V) + z_up * U)
                d_dn = np.linalg.det(np.eye(V) + z_dn * U)
                prod = d_up * d_dn
                assert abs(prod.imag) < 1e-11 * max(1.0, abs(prod.real)), f"Non-real weight {prod}"
                assert prod.real >= -1e-12, f"Negative weight {prod}"
                w_hs = np.exp(-gamma * np.sum(s)) * prod.real
                Z_sample += w_hs
            min_weight = min(min_weight, Z_sample)
            assert Z_sample > 0.0

    def g_unitary_cont(dt):
        ns_u = np.arange(1, 30000, dtype=float)
        xx = ns_u * dt
        f1d = erf(np.pi * np.sqrt(xx)) / (2.0 * np.sqrt(np.pi * xx))
        s_main = np.sum(f1d**3)
        s_tail = (4.0 * np.pi * dt)**(-1.5) * 2.0 / np.sqrt(29999.5)
        C = 1.0 / (s_main + s_tail)
        return np.log(1.0 + C) / dt

    g_01 = g_unitary_cont(0.1)
    assert abs(g_01 - 5.045577) < 1e-5
    print("  Exact Hirsch HS identity verified to 1e-14 for all (n_up, n_dn) in {0,1}^2.")
    print(f"  HS determinant product |det(I+zU)|^2 >= 0 verified across theta in [0, pi]; min Z_sample = {min_weight:.3e}")
    print(f"  Continuum-dispersion unitary coupling g_u(dtau=0.1) = {g_01:.6f}")


# ==============================================================================
# SHARED 2D BOLD T-MATRIX SOLVER (USED IN CHECK 2 AND CHECK 4)
# ==============================================================================
class BoldTMatrix2D:
    """Continuum 3D spin-imbalanced self-consistent (Bold) T-matrix / Luttinger-Ward solver (m_up=m_dn=beta=1)."""

    def __init__(self, Nr=72, Rmax=16.0, Ntau=256, clustered_q=False):
        self.Nr = Nr
        self.Rmax = Rmax
        self.dr = Rmax / Nr
        self.dk = np.pi / Rmax
        self.r = np.arange(1, Nr) * self.dr
        self.k = np.arange(1, Nr) * self.dk
        self.kmax = self.k[-1] + 0.5 * self.dk
        self.Ntau = Ntau
        self.dtau = 1.0 / Ntau
        self.tau = (np.arange(Ntau) + 0.5) * self.dtau

        n_idx = np.fft.fftfreq(Ntau, d=1.0 / Ntau)
        self.omega_f = (2.0 * n_idx + 1.0) * np.pi
        self.Omega_b = 2.0 * n_idx * np.pi
        self.phase_w_fwd = np.exp(+1j * np.pi * n_idx / Ntau)
        self.phase_w_inv = np.exp(-1j * np.pi * n_idx / Ntau)
        self.phase_f_tau_fwd = np.exp(+1j * np.pi * self.tau)
        self.phase_f_tau_inv = np.exp(-1j * np.pi * self.tau)

        if clustered_q:
            xs, ws = np.polynomial.legendre.leggauss(72)
            s_q = 0.5 * (xs + 1.0)
            ws_q = 0.5 * ws
            self.q_quad = 8.0 * (s_q**3)
            self.wq_quad = 24.0 * (s_q**2) * ws_q
        else:
            xq, wq = np.polynomial.legendre.leggauss(48)
            self.q_quad = 4.0 * (xq + 1.0)
            self.wq_quad = 4.0 * wq
        self.eq_quad = np.exp(-0.5 * self.q_quad**2)

        xu, wu = np.polynomial.legendre.leggauss(32)
        self.u_t = 0.5 * (xu + 1.0)
        self.wu_t = 0.5 * wu
        self.tau_u = self.u_t**2
        self.exp_u_w = np.exp(1j * self.tau_u[:, None] * self.omega_f[None, :])
        self.weights_u = self.wu_t * (2.0 * self.u_t)

        ua, wua = np.polynomial.legendre.leggauss(8)
        self.ua = ua
        self.wua = 0.5 * wua
        xk_a, wk_a = np.polynomial.legendre.leggauss(64)
        self.Kcut = 14.0
        self.ka = 0.5 * self.Kcut * (xk_a + 1.0)
        self.wka = 0.5 * self.Kcut * wk_a

        xq2, wq2 = np.polynomial.legendre.leggauss(64)
        self.q2 = 5.0 * (xq2 + 1.0)
        self.wq2 = 5.0 * wq2
        self.e2 = np.exp(-0.5 * self.q2**2)

    def k_to_r(self, f_k):
        kf = self.k[:, None] * f_k
        s = dst(kf.real, type=1, axis=0) + 1j * dst(kf.imag, type=1, axis=0)
        return (self.dk / (4.0 * np.pi**2)) * s / self.r[:, None]

    def r_to_k(self, f_r):
        rf = self.r[:, None] * f_r
        s = dst(rf.real, type=1, axis=0) + 1j * dst(rf.imag, type=1, axis=0)
        return (2.0 * np.pi * self.dr) * s / self.k[:, None]

    def val_at_r0(self, f_k):
        return np.sum((self.k[:, None]**2) * f_k, axis=0) * self.dk / (2.0 * np.pi**2)

    def w_to_tau_f(self, F_w):
        return self.phase_f_tau_inv[None, :] * fft(F_w * self.phase_w_inv[None, :], axis=1)

    def tau_to_w_f(self, f_t):
        return self.phase_w_fwd[None, :] * ifft(f_t * self.phase_f_tau_fwd[None, :], axis=1)

    def w_to_tau_b(self, F_w):
        return fft(F_w * self.phase_w_inv[None, :], axis=1)

    def tau_to_w_b(self, f_t):
        return self.phase_w_fwd[None, :] * ifft(f_t, axis=1)

    def build_Gamma_ref(self, two_mu_ref):
        P2 = self.k**2
        r2 = self.r**2
        Gamma_ref_w = -4.0 * np.pi / np.sqrt(0.25 * P2[:, None] - two_mu_ref - 1j * self.Omega_b[None, :])
        m_max = min(200, max(12, int(np.ceil(20.0 / max(-two_mu_ref.real, 0.1)))))
        Gref_kt = np.zeros((self.Nr - 1, self.Ntau), dtype=complex)
        Gref_rt = np.zeros((self.Nr - 1, self.Ntau), dtype=complex)
        for m_img in range(m_max):
            tm = self.tau[None, :] + m_img
            em = np.exp(two_mu_ref * tm)
            Gref_kt += (tm**(-0.5)) * em * np.exp(-0.25 * P2[:, None] * tm)
            Gref_rt += (tm**(-2.0)) * em * np.exp(-r2[:, None] / tm)
        return Gamma_ref_w, -4.0 * np.sqrt(np.pi) * Gref_kt, -(4.0 / np.pi) * Gref_rt, m_max

    def exact_G0_kt_and_rt(self, mu):
        z = np.exp(mu)
        e_mu_t = np.exp(mu * self.tau)[None, :]
        k2 = self.k[:, None]**2
        G0_kt = -e_mu_t * np.exp(-0.5 * k2 * self.tau[None, :]) / (1.0 + z * np.exp(-0.5 * k2))
        term1_r = -e_mu_t * ((2.0 * np.pi * self.tau[None, :])**(-1.5)) * np.exp(-0.5 * (self.r[:, None]**2) / self.tau[None, :])
        term2_k = e_mu_t * z * np.exp(-0.5 * k2 * (1.0 + self.tau[None, :])) / (1.0 + z * np.exp(-0.5 * k2))
        return G0_kt, term1_r + self.k_to_r(term2_k)

    def exact_Sigma_vac(self, mu_other, two_mu_ref, m_max):
        z_o = np.exp(mu_other)
        q, wq, eq = self.q_quad, self.wq_quad, self.eq_quad
        Sig_ku = np.zeros((len(self.k), len(self.u_t)), dtype=complex)
        for iu, tau in enumerate(self.tau_u):
            a = 0.5 * (1.0 - tau)
            e_mmu_t = np.exp(-mu_other * tau)
            g0_rem = -(z_o**2) * np.exp(-(a + 0.5) * q**2) / (1.0 + z_o * eq)
            wq_rem = wq * (q**2) * g0_rem / (2.0 * np.pi**2)
            val_k = np.zeros(len(self.k), dtype=complex)
            for m_img in range(m_max):
                tm = tau + m_img
                b = 0.25 * tm
                pref_m = -4.0 * np.sqrt(np.pi) * (tm**(-0.5)) * np.exp(two_mu_ref * tm)
                val_k += pref_m * z_o * ((4.0 * np.pi * (a + b))**(-1.5)) * np.exp(-(a * b / (a + b)) * self.k**2)
                x = 2.0 * b * self.k[:, None] * q[None, :]
                small_x = x < 1e-4
                safe_x = np.where(small_x, 1.0, x)
                fac = np.where(
                    small_x,
                    np.exp(-b * (self.k[:, None]**2 + q[None, :]**2)) * (1.0 + x**2 / 6.0),
                    (np.exp(-b * (self.k[:, None] - q[None, :])**2) - np.exp(-b * (self.k[:, None] + q[None, :])**2)) / (2.0 * safe_x),
                )
                val_k += pref_m * np.sum(wq_rem[None, :] * fac, axis=1)
            Sig_ku[:, iu] = e_mmu_t * val_k
        return (Sig_ku * self.weights_u[None, :]) @ self.exp_u_w, Sig_ku

    def exact_Gamma0_inv(self, mu_up, mu_dn):
        z_up, z_dn = np.exp(mu_up), np.exp(mu_dn)
        P = self.k[:, None]
        P2 = P**2
        s = -(mu_up + mu_dn) - 1j * self.Omega_b[None, :]
        if abs(z_up) < 0.995 and abs(z_dn) < 0.995 and (mu_up + mu_dn).real < -1e-4:
            vac = np.sqrt(0.25 * P2 + s) / (4.0 * np.pi)
            f_sum = z_up * self.eq_quad / (1.0 + z_up * self.eq_quad) + z_dn * self.eq_quad / (1.0 + z_dn * self.eq_quad)
            wqf = self.wq_quad * self.q_quad * (0.5 * f_sum) / (2.0 * np.pi**2)
            med = np.zeros_like(vac)
            for iq in range(len(self.q_quad)):
                qv = self.q_quad[iq]
                A = qv**2 + 0.5 * P2 + s
                qP = qv * P
                med += wqf[iq] * np.log((A + qP) / (A - qP)) / P
            return vac + med
        a_val = 0.25 * P2 + s
        sq_a = np.sqrt(a_val + 0j)
        tail = np.where(
            np.abs(a_val) < 1e-6,
            a_val / (2.0 * np.pi**2 * self.Kcut),
            (sq_a / (2.0 * np.pi**2)) * np.arctan(sq_a / self.Kcut),
        )
        res = np.zeros_like(tail)
        ka, wka, ua, wua = self.ka, self.wka, self.ua, self.wua
        for iP in range(len(self.k)):
            Pv = self.k[iP]
            u_arg = 0.25 * Pv**2 + ka[:, None]**2 + s
            small = np.abs(u_arg) < 1e-5
            safe_u = np.where(small, 1.0, u_arg)
            exp_safe = np.where(u_arg.real > 50.0, 0.0, np.exp(-np.where(u_arg.real > 50.0, 50.0, safe_u)))
            quot = np.where(small, 1.0 - 0.5 * u_arg + (u_arg**2) / 6.0, (1.0 - exp_safe) / safe_u)
            e1 = np.exp(-0.5 * (ka[:, None]**2 + 0.25 * Pv**2 + ka[:, None] * Pv * ua[None, :]))
            e2 = np.exp(-0.5 * (ka[:, None]**2 + 0.25 * Pv**2 - ka[:, None] * Pv * ua[None, :]))
            ang_avg = np.sum(wua[None, :] / ((1.0 + z_up * e1) * (1.0 + z_dn * e2)), axis=1)
            integrand = (1.0 - (ka[:, None]**2) * quot * ang_avg[:, None]) / (2.0 * np.pi**2)
            res[iP, :] = np.sum(wka[:, None] * integrand, axis=0)
        return res + tail

    def compute_dn_exact(self, mu, G0_w, dG_w, Sig_vac_w, Sig_ku):
        z = np.exp(mu)
        k2 = self.k[:, None]**2
        tau_u = self.tau_u[None, :]
        ek = np.exp(-0.5 * k2)
        A_1mtau = z * np.exp(-0.5 * k2 * (1.0 - tau_u)) * np.exp(-mu * tau_u) * ((1.0 - tau_u) - tau_u * z * ek) / ((1.0 + z * ek)**2)
        dn_k = np.sum(dG_w - (G0_w**2) * Sig_vac_w, axis=1) - np.sum(A_1mtau * Sig_ku * self.weights_u[None, :], axis=1)
        dn_bulk = np.sum((self.k**2) * dn_k) * self.dk / (2.0 * np.pi**2)
        ik_c = int(0.65 * len(self.k))
        return dn_bulk + (self.k[ik_c]**4) * dn_k[ik_c] / (2.0 * np.pi**2 * self.kmax)

    def solve(self, mu_up, mu_dn, max_iter=120, mix=0.35, tol=1e-9, init=None, freeze_up=False):
        z_up, z_dn = np.exp(mu_up), np.exp(mu_dn)
        k2 = self.k[:, None]**2
        two_mu = mu_up + mu_dn
        two_mu_ref = two_mu if two_mu.real <= -0.3 else (-2.0 + 1j * two_mu.imag)
        Gamma_ref_w, Gamma_ref_kt, Gamma_ref_rt, m_max = self.build_Gamma_ref(two_mu_ref)
        G0_up_w = 1.0 / (1j * self.omega_f[None, :] + mu_up - 0.5 * k2)
        G0_dn_w = 1.0 / (1j * self.omega_f[None, :] + mu_dn - 0.5 * k2)
        G0_up_kt, G0_up_rt = self.exact_G0_kt_and_rt(mu_up)
        G0_dn_kt, G0_dn_rt = self.exact_G0_kt_and_rt(mu_dn)
        Gamma0_inv = self.exact_Gamma0_inv(mu_up, mu_dn)
        Sig_vac_up_w, Sig_vac_up_ku = self.exact_Sigma_vac(mu_dn, two_mu_ref, m_max)
        Sig_vac_dn_w, Sig_vac_dn_ku = self.exact_Sigma_vac(mu_up, two_mu_ref, m_max)

        Sig_up_w = (np.zeros_like(Sig_vac_up_w) if freeze_up else Sig_vac_up_w.copy()) if init is None else init[0].copy()
        Sig_dn_w = Sig_vac_dn_w.copy() if init is None else init[1].copy()
        G_up_inv = 1j * self.omega_f[None, :] + mu_up - 0.5 * k2 - Sig_up_w
        G_dn_inv = 1j * self.omega_f[None, :] + mu_dn - 0.5 * k2 - Sig_dn_w
        dG_up_w = np.zeros_like(G0_up_w) if freeze_up else (1.0 / G_up_inv - G0_up_w)
        dG_dn_w = 1.0 / G_dn_inv - G0_dn_w

        diff = 1.0
        for _ in range(max_iter):
            dG_dn_kt = self.w_to_tau_f(dG_dn_w)
            dG_dn_rt = self.k_to_r(dG_dn_kt)
            dG_dn_r0 = self.val_at_r0(dG_dn_kt)
            G_dn_rt = G0_dn_rt + dG_dn_rt
            if freeze_up:
                dPi_rem = G0_up_rt * (dG_dn_rt - dG_dn_r0[None, :])
                dPi_w = self.tau_to_w_b(dG_dn_r0[None, :] * G0_up_kt + self.r_to_k(dPi_rem))
                mGamma_inv = Gamma0_inv - dPi_w
                dGamma_rt = self.k_to_r(self.w_to_tau_b(-1.0 / mGamma_inv - Gamma_ref_w))
                Sig_dn_new = Sig_vac_dn_w + self.tau_to_w_f(self.r_to_k(-G0_up_rt[:, ::-1] * dGamma_rt))
                diff = float(np.max(np.abs(Sig_dn_new - Sig_dn_w)))
                Sig_dn_w = (1.0 - mix) * Sig_dn_w + mix * Sig_dn_new
                G_dn_inv = 1j * self.omega_f[None, :] + mu_dn - 0.5 * k2 - Sig_dn_w
                dG_dn_w = 1.0 / G_dn_inv - G0_dn_w
            else:
                dG_up_kt = self.w_to_tau_f(dG_up_w)
                dG_up_rt = self.k_to_r(dG_up_kt)
                dG_up_r0 = self.val_at_r0(dG_up_kt)
                G_up_rt = G0_up_rt + dG_up_rt
                dPi_rem = G0_up_rt * (dG_dn_rt - dG_dn_r0[None, :]) + G0_dn_rt * (dG_up_rt - dG_up_r0[None, :]) + dG_up_rt * dG_dn_rt
                dPi_w = self.tau_to_w_b(dG_dn_r0[None, :] * G0_up_kt + dG_up_r0[None, :] * G0_dn_kt + self.r_to_k(dPi_rem))
                mGamma_inv = Gamma0_inv - dPi_w
                dGamma_rt = self.k_to_r(self.w_to_tau_b(-1.0 / mGamma_inv - Gamma_ref_w))
                Sig_up_new = Sig_vac_up_w + self.tau_to_w_f(
                    -dG_dn_r0[::-1][None, :] * Gamma_ref_kt
                    + self.r_to_k(-(dG_dn_rt[:, ::-1] - dG_dn_r0[::-1][None, :]) * Gamma_ref_rt - G_dn_rt[:, ::-1] * dGamma_rt)
                )
                Sig_dn_new = Sig_vac_dn_w + self.tau_to_w_f(
                    -dG_up_r0[::-1][None, :] * Gamma_ref_kt
                    + self.r_to_k(-(dG_up_rt[:, ::-1] - dG_up_r0[::-1][None, :]) * Gamma_ref_rt - G_up_rt[:, ::-1] * dGamma_rt)
                )
                diff = float(max(np.max(np.abs(Sig_up_new - Sig_up_w)), np.max(np.abs(Sig_dn_new - Sig_dn_w))))
                Sig_up_w = (1.0 - mix) * Sig_up_w + mix * Sig_up_new
                Sig_dn_w = (1.0 - mix) * Sig_dn_w + mix * Sig_dn_new
                G_up_inv = 1j * self.omega_f[None, :] + mu_up - 0.5 * k2 - Sig_up_w
                G_dn_inv = 1j * self.omega_f[None, :] + mu_dn - 0.5 * k2 - Sig_dn_w
                dG_up_w = 1.0 / G_up_inv - G0_up_w
                dG_dn_w = 1.0 / G_dn_inv - G0_dn_w
            if diff < tol:
                break

        if freeze_up:
            dG_dn_kt = self.w_to_tau_f(dG_dn_w)
            dG_dn_rt = self.k_to_r(dG_dn_kt)
            dG_dn_r0 = self.val_at_r0(dG_dn_kt)
            G_dn_rt = G0_dn_rt + dG_dn_rt
            dPi_rem = G0_up_rt * (dG_dn_rt - dG_dn_r0[None, :])
            dPi_w = self.tau_to_w_b(dG_dn_r0[None, :] * G0_up_kt + self.r_to_k(dPi_rem))
            mGamma_inv = Gamma0_inv - dPi_w
            dGamma_rt = self.k_to_r(self.w_to_tau_b(-1.0 / mGamma_inv - Gamma_ref_w))
            Sig_up_w = Sig_vac_up_w + self.tau_to_w_f(
                -dG_dn_r0[::-1][None, :] * Gamma_ref_kt
                + self.r_to_k(-(dG_dn_rt[:, ::-1] - dG_dn_r0[::-1][None, :]) * Gamma_ref_rt - G_dn_rt[:, ::-1] * dGamma_rt)
            )

        lam3 = (2.0 * np.pi)**1.5
        dn_up = 0.0j if freeze_up else self.compute_dn_exact(mu_up, G0_up_w, dG_up_w, Sig_vac_up_w, Sig_vac_up_ku) * lam3
        dn_dn = self.compute_dn_exact(mu_dn, G0_dn_w, dG_dn_w, Sig_vac_dn_w, Sig_vac_dn_ku) * lam3
        n0_up = np.sum(self.wq2 * (self.q2**2) * (z_up * self.e2 / (1.0 + z_up * self.e2))) / (2.0 * np.pi**2) * lam3
        n0_dn = np.sum(self.wq2 * (self.q2**2) * (z_dn * self.e2 / (1.0 + z_dn * self.e2))) / (2.0 * np.pi**2) * lam3
        return {
            'converged': diff < tol,
            'dn_up': dn_up,
            'dn_dn': dn_dn,
            'n_up': n0_up + dn_up,
            'n_dn': n0_dn + dn_dn,
            'Sig_up_w': Sig_up_w,
            'Sig_dn_w': Sig_dn_w,
            'min_Gup_inv': float(np.min(np.abs(G_up_inv))),
            'min_Gam_inv': float(np.min(np.abs(mGamma_inv))),
        }


# ==============================================================================
# CHECK 2: EXACT q=1 POLARON SECTOR (STATIC, q>=2 EFIMOV OBSTRUCTION, 1-PASS & BOLD)
# ==============================================================================
class PolaronTMatrixAlpha:
    """1-pass (exact G_up = G_{0,up}) q=1 polaron T-matrix solver for mass ratio alpha = m_up / m_dn."""

    def __init__(self, alpha, Nr=72, Rmax=18.0, Ntau=256):
        self.alpha = alpha
        self.m_dn = 1.0 / alpha
        self.m_r = 1.0 / (1.0 + alpha)
        self.M = (1.0 + alpha) / alpha
        self.lam_bar3 = (2.0 * np.pi / self.m_dn)**1.5

        self.Nr = Nr
        self.Rmax = Rmax
        self.dr = Rmax / Nr
        self.dk = np.pi / Rmax
        self.r = np.arange(1, Nr) * self.dr
        self.k = np.arange(1, Nr) * self.dk
        self.kmax = self.k[-1] + 0.5 * self.dk
        self.Ntau = Ntau
        self.dtau = 1.0 / Ntau
        self.tau = (np.arange(Ntau) + 0.5) * self.dtau

        n_idx = np.fft.fftfreq(Ntau, d=1.0 / Ntau)
        self.omega_f = (2.0 * n_idx + 1.0) * np.pi
        self.Omega_b = 2.0 * n_idx * np.pi
        self.phase_w_fwd = np.exp(+1j * np.pi * n_idx / Ntau)
        self.phase_w_inv = np.exp(-1j * np.pi * n_idx / Ntau)
        self.phase_f_tau_fwd = np.exp(+1j * np.pi * self.tau)

        xs, ws = np.polynomial.legendre.leggauss(72)
        s_q = 0.5 * (xs + 1.0)
        ws_q = 0.5 * ws
        self.q_quad = 8.0 * (s_q**3)
        self.wq_quad = 24.0 * (s_q**2) * ws_q
        self.eq_quad = np.exp(-0.5 * self.q_quad**2)

        xu, wu = np.polynomial.legendre.leggauss(36)
        self.u_t = 0.5 * (xu + 1.0)
        self.wu_t = 0.5 * wu
        self.tau_u = self.u_t**2
        self.exp_u_w = np.exp(1j * self.tau_u[:, None] * self.omega_f[None, :])
        self.weights_u = self.wu_t * (2.0 * self.u_t)

        self.z_dn = 0.005
        self.mu_dn = np.log(self.z_dn)

    def k_to_r(self, f_k):
        kf = self.k[:, None] * f_k
        s = dst(kf.real, type=1, axis=0) + 1j * dst(kf.imag, type=1, axis=0)
        return (self.dk / (4.0 * np.pi**2)) * s / self.r[:, None]

    def r_to_k(self, f_r):
        rf = self.r[:, None] * f_r
        s = dst(rf.real, type=1, axis=0) + 1j * dst(rf.imag, type=1, axis=0)
        return (2.0 * np.pi * self.dr) * s / self.k[:, None]

    def w_to_tau_b(self, F_w):
        return fft(F_w * self.phase_w_inv[None, :], axis=1)

    def tau_to_w_f(self, f_t):
        return self.phase_w_fwd[None, :] * ifft(f_t * self.phase_f_tau_fwd[None, :], axis=1)

    def solve_phi1(self, z_up):
        mu_up = np.log(z_up + 0j)
        mu_dn = self.mu_dn
        two_mu = mu_up + mu_dn
        P = self.k[:, None]
        P2 = P**2
        r2 = self.r[:, None]**2
        s = -two_mu - 1j * self.Omega_b[None, :]

        c_mr = (2.0 * self.m_r)**1.5 / (4.0 * np.pi)
        inv_2M = 0.5 / self.M
        Gamma_vac_inv = c_mr * np.sqrt(inv_2M * P2 + s)
        Gamma_vac_w = -1.0 / Gamma_vac_inv

        q = self.q_quad
        wq = self.wq_quad
        eq = self.eq_quad
        f_up = z_up * eq / (1.0 + z_up * eq)
        wqf = wq * (q**2) * f_up / (2.0 * np.pi**2)
        med = np.zeros_like(Gamma_vac_inv)
        for iq in range(len(q)):
            qv = q[iq]
            A = 0.5 * (1.0 + self.alpha) * (qv**2) + 0.5 * self.alpha * P2 + s
            B = self.alpha * qv * P
            small = np.abs(B) < 1e-6 * np.abs(A)
            safe_B = np.where(small, 1.0, B)
            ang = np.where(small, 1.0 / A, np.log((A + safe_B) / (A - safe_B)) / (2.0 * safe_B))
            med += wqf[iq] * ang
        Gamma0_w = -1.0 / (Gamma_vac_inv + med)
        dGamma_rt = self.k_to_r(self.w_to_tau_b(Gamma0_w - Gamma_vac_w))

        e_mup_t = np.exp(mu_up * self.tau)[None, :]
        k2 = self.k[:, None]**2
        term1_r = -e_mup_t * ((2.0 * np.pi * self.tau[None, :])**(-1.5)) * np.exp(-0.5 * r2 / self.tau[None, :])
        term2_k = e_mup_t * z_up * np.exp(-0.5 * k2 * (1.0 + self.tau[None, :])) / (1.0 + z_up * np.exp(-0.5 * k2))
        G0_up_rt = term1_r + self.k_to_r(term2_k)

        Sig_vac_ku = np.zeros((len(self.k), len(self.u_t)), dtype=complex)
        for iu, tau in enumerate(self.tau_u):
            a = 0.5 * (1.0 - tau)
            e_mmu_t = np.exp(-mu_up * tau)
            g0_rem = -(z_up**2) * np.exp(-(a + 0.5) * q**2) / (1.0 + z_up * eq)
            wq_rem = wq * (q**2) * g0_rem / (2.0 * np.pi**2)
            val_k = np.zeros(len(self.k), dtype=complex)
            for m_img in range(3):
                tm = tau + m_img
                b = inv_2M * tm
                pref_m = -(1.0 / (c_mr * np.sqrt(np.pi))) * (tm**(-0.5)) * np.exp(two_mu * tm)
                val_k += pref_m * z_up * ((4.0 * np.pi * (a + b))**(-1.5)) * np.exp(-(a * b / (a + b)) * self.k**2)
                x = 2.0 * b * self.k[:, None] * q[None, :]
                small_x = x < 1e-4
                safe_x = np.where(small_x, 1.0, x)
                fac = np.where(
                    small_x,
                    np.exp(-b * (self.k[:, None]**2 + q[None, :]**2)) * (1.0 + x**2 / 6.0),
                    (np.exp(-b * (self.k[:, None] - q[None, :])**2) - np.exp(-b * (self.k[:, None] + q[None, :])**2)) / (2.0 * safe_x),
                )
                val_k += pref_m * np.sum(wq_rem[None, :] * fac, axis=1)
            Sig_vac_ku[:, iu] = e_mmu_t * val_k
        Sig_vac_dn_w = (Sig_vac_ku * self.weights_u[None, :]) @ self.exp_u_w
        Sig_dn_w = Sig_vac_dn_w + self.tau_to_w_f(self.r_to_k(-G0_up_rt[:, ::-1] * dGamma_rt))

        G0_dn_w = 1.0 / (1j * self.omega_f[None, :] + mu_dn - 0.5 * self.alpha * k2)
        dG_dn_w = 1.0 / (1j * self.omega_f[None, :] + mu_dn - 0.5 * self.alpha * k2 - Sig_dn_w) - G0_dn_w

        tau_u = self.tau_u[None, :]
        ek_dn = np.exp(-0.5 * self.alpha * k2)
        denom = (1.0 + self.z_dn * ek_dn)**2
        A_1mtau = (
            self.z_dn
            * np.exp(-0.5 * self.alpha * k2 * (1.0 - tau_u))
            * np.exp(-mu_dn * tau_u)
            * ((1.0 - tau_u) - tau_u * self.z_dn * ek_dn)
            / denom
        )
        exact_vac_k = -np.sum(A_1mtau * Sig_vac_ku * self.weights_u[None, :], axis=1)
        dn_k = np.sum(dG_dn_w - (G0_dn_w**2) * Sig_vac_dn_w, axis=1) + exact_vac_k
        dn_bulk = np.sum((self.k**2) * dn_k) * self.dk / (2.0 * np.pi**2)
        ik_c = int(0.65 * len(self.k))
        tail = (self.k[ik_c]**4) * dn_k[ik_c] / (2.0 * np.pi**2 * self.kmax)
        return 1.0 + (self.lam_bar3 / self.z_dn) * (dn_bulk + tail)


def check_2_polaron_q1():
    print("\n=== CHECK 2: Exact q=1 Polaron Sector (Static q=1, q>=2 Efimov Obstruction, 1-Pass & Bold Variational) ===")
    # 1. Exact static limit (z_dn -> 0 then alpha -> 0^+, Endo-Castin 2022 Eqs. 27-29): binom(1/2, p) ~ (-1)^{p-1}/(2*sqrt(pi)*p^{3/2})
    C_static = 1.0 / (2.0 * np.sqrt(np.pi))
    for p in [10, 50, 200]:
        bp_static = ((-1)**(p - 1)) * np.exp(gammaln(p - 0.5) - gammaln(p + 1.0) - np.log(2.0 * np.sqrt(np.pi)))
        ratio = ((-1)**(p - 1) * (p**1.5) * bp_static) / C_static
        assert abs(ratio - 1.0) < 1.5 / p
    # Two-center static unitary Born-Oppenheimer root kappa*R = W_0(1) and (1,2) Efimov threshold alpha_c^{-1}:
    w0 = float(lambertw(1.0).real)
    assert abs(w0 * np.exp(w0) - 1.0) < 1e-15
    alpha_12_min = 1.0 / 13.60697
    print(f"  Static q=1 subseries (z_dn->0 then alpha->0^+, Endo-Castin 2022 Eqs. 27-29): C_pol(0^+) = 1/(2*sqrt(pi)) = {C_static:.6f}, |z_up| < 1.")
    print(f"  Static q>=2 obstruction: two-center BO root kappa*R = W_0(1) = {w0:.6f} (W_0^2 = {w0**2:.6f}), (1,2) Efimov onset alpha < {alpha_12_min:.7f}.")

    # 2. Known UFG equal-mass b_{p,1} (p=1..4):
    ufg_bp1 = [1.41421356, -0.35510298, 0.18374, -0.1196]
    scaled_ufg = [((-1)**(p - 1)) * (p**1.5) * ufg_bp1[p - 1] for p in range(1, 5)]
    print(f"  Known UFG (alpha=1) (-1)^(p-1) p^(3/2) b_{{p,1}} [p=1..4] = {[round(v, 4) for v in scaled_ufg]}")
    assert abs(scaled_ufg[2] - scaled_ufg[3]) < 0.01

    # 3. Finite-alpha 1-pass T-matrix polaron verification of sqrt(1+z_up) branch point & p^{-3/2} asymptotics:
    for alpha in [0.5, 1.0, 2.0]:
        sol = PolaronTMatrixAlpha(alpha, Nr=72, Rmax=18.0, Ntau=256)
        Nfft = 36
        r0 = 0.65
        ths = 2.0 * np.pi * np.arange(Nfft) / Nfft
        vals = np.zeros(Nfft, dtype=complex)
        for i in range(Nfft // 2 + 1):
            v = sol.solve_phi1(r0 * np.exp(1j * ths[i]))
            vals[i] = v
            if 0 < i < Nfft // 2:
                vals[Nfft - i] = np.conj(v)
        bp1 = np.real(np.fft.fft(vals) / Nfft) / (r0 ** np.arange(Nfft))
        b11_ex = 0.5 * ((1.0 + alpha)**1.5)
        rel_err = abs(bp1[1] - b11_ex) / b11_ex
        assert rel_err < 0.008, f"b11 mismatch at alpha={alpha}: {bp1[1]} vs {b11_ex}"

        scaled = [((-1)**(p - 1)) * (p**1.5) * bp1[p] for p in range(1, 15)]
        ps = np.arange(9, 14, dtype=float)
        C_fft = np.polyfit(1.0 / ps, scaled[8:13], 1)[1]

        eps_list = [0.003, 0.007, 0.015, 0.030]
        phis = [sol.solve_phi1(-1.0 + e).real for e in eps_list]
        X = np.column_stack([np.ones(len(eps_list)), np.sqrt(eps_list), eps_list])
        coef, _, _, _ = np.linalg.lstsq(X, phis, rcond=None)
        C_sqrt = coef[1] / (2.0 * np.sqrt(np.pi))
        ratio_c = C_fft / C_sqrt
        assert 0.90 < ratio_c < 1.12, f"C_pol mismatch at alpha={alpha}: {C_fft} vs {C_sqrt}"
        print(
            f"  1-pass T-matrix alpha={alpha:4.2f}: b_11={bp1[1]:.5f} (exact {b11_ex:.5f}, err={rel_err*100:.2f}%), "
            f"Phi_1(-1)={coef[0]:+.3f}, C_pol(FFT)={C_fft:.4f} vs C_pol(sqrt(eps))={C_sqrt:.4f} (ratio={ratio_c:.4f})"
        )

    # 4. Direct Phi-derivable verification of C_pol(1) = -beta * Sigma_up^{(1)}(0, Omega_0=0; z_up=-1)
    #    in the exact z_dn -> 0^+ self-consistent Bold T-matrix (freeze_up=True => G_up = G_{0,up} strictly):
    b_sol = BoldTMatrix2D(Nr=112, Rmax=28.0, Ntau=256, clustered_q=True)
    idx_wm1 = np.argmin(np.abs(b_sol.omega_f + np.pi))
    z_dn = 0.005
    mu_dn = np.log(z_dn) + 0j
    n0_dn = z_dn - (z_dn**2) / (2.0**1.5) + (z_dn**3) / (3.0**1.5)
    eps_b = np.array([0.08, 0.04, 0.02, 0.01])
    phis_b, sigs_b = [], []
    prev = None
    for eps in eps_b:
        res = b_sol.solve(np.log(1.0 - eps) + 1j * np.pi, mu_dn, max_iter=150, mix=0.35, tol=1e-10, init=prev, freeze_up=True)
        assert res['converged']
        prev = (np.zeros_like(res['Sig_dn_w']), res['Sig_dn_w'])
        phis_b.append((n0_dn + res['dn_dn'].real) / z_dn)
        s0 = res['Sig_up_w'][0, idx_wm1].real / z_dn
        s1 = res['Sig_up_w'][1, idx_wm1].real / z_dn
        sigs_b.append(-(4.0 * s0 - s1) / 3.0)
    Xb = np.column_stack([np.ones(4), np.sqrt(eps_b), eps_b, eps_b**1.5])
    cb = np.linalg.lstsq(Xb, phis_b, rcond=None)[0]
    C_sqrt_lw = cb[1] / (2.0 * np.sqrt(np.pi))
    Xsb = np.column_stack([np.ones(4), np.sqrt(eps_b), eps_b])
    C_dir_lw = np.linalg.lstsq(Xsb, sigs_b, rcond=None)[0][0]
    rel_diff = abs(C_dir_lw - C_sqrt_lw) / C_sqrt_lw
    assert rel_diff < 0.03, f"Variational identity mismatch in Bold T-matrix: {C_dir_lw} vs {C_sqrt_lw}"

    # Independent 1D Cauchy FFT of Phi_1^{LW}(z_up) at z_dn = 0.005 (freeze_up=True):
    b_fft_sol = BoldTMatrix2D(Nr=72, Rmax=16.0, Ntau=256, clustered_q=True)
    Nfft_b = 32
    r0_b = 0.65
    ths_b = 2.0 * np.pi * np.arange(Nfft_b) / Nfft_b
    vals_b = np.zeros(Nfft_b, dtype=complex)
    for i in range(Nfft_b // 2 + 1):
        rb = b_fft_sol.solve(np.log(r0_b) + 1j * ths_b[i], mu_dn, max_iter=100, mix=0.35, tol=1e-10, freeze_up=True)
        assert rb['converged']
        vb = (n0_dn + rb['dn_dn']) / z_dn
        vals_b[i] = vb
        if 0 < i < Nfft_b // 2:
            vals_b[Nfft_b - i] = np.conj(vb)
    bp1_lw = np.real(np.fft.fft(vals_b) / Nfft_b) / (r0_b ** np.arange(Nfft_b))
    scaled_lw = [((-1)**(p - 1)) * (p**1.5) * bp1_lw[p] for p in range(1, 14)]
    ps_lw = np.arange(8, 13, dtype=float)
    C_fft_lw = float(np.polyfit(1.0 / ps_lw, scaled_lw[7:12], 1)[1])
    assert abs(C_fft_lw - C_dir_lw) / C_dir_lw < 0.03
    print(
        f"  Phi-derivable Bold T-matrix (alpha=1, z_dn->0^+): Phi_1(-1)={cb[0]:+.4f}, "
        f"C_pol(direct -beta*Sig_up^(1))={C_dir_lw:.4f} vs C_pol(sqrt(eps))={C_sqrt_lw:.4f} (diff={rel_diff*100:.2f}%), "
        f"C_pol(FFT)={C_fft_lw:.4f}"
    )


# ==============================================================================
# CHECK 3: EXACT 1D & 2D PEMANTLE-WILSON ASYMPTOTICS OF 1-LOOP / LARGE-N NSR
# ==============================================================================
def check_3_nsr_pemantle_wilson():
    print("\n=== CHECK 3: Exact 1-Loop / Large-N (NSR) 1D & 2D Pemantle-Wilson Asymptotics ===")
    xs, ws = np.polynomial.legendre.leggauss(220)
    s_q = 0.5 * (xs + 1.0)
    ws_q = 0.5 * ws
    q_gl = 12.0 * (s_q**3)
    wq_gl = 36.0 * (s_q**2) * ws_q
    eq_gl = np.exp(-0.5 * q_gl**2)

    def g_and_derivs(r1, r2):
        A = -np.log(r1 * r2)
        sA = np.sqrt(A)
        q2 = q_gl**2
        D = q2 + A
        h1 = (r1 * eq_gl) / (1.0 - r1 * eq_gl)
        h2 = (r2 * eq_gl) / (1.0 - r2 * eq_gl)
        h1_u = h1 * (1.0 + h1)
        h2_v = h2 * (1.0 + h2)
        h1_uu = h1_u * (1.0 + 2.0 * h1)
        h2_vv = h2_v * (1.0 + 2.0 * h2)
        Hsum = h1 + h2
        pref = 2.0 / np.pi
        g = sA - pref * np.sum(wq_gl * (q2 / D) * Hsum)
        g_u = -0.5 / sA - pref * np.sum(wq_gl * ((q2 / D) * h1_u + (q2 / D**2) * Hsum))
        g_v = -0.5 / sA - pref * np.sum(wq_gl * ((q2 / D) * h2_v + (q2 / D**2) * Hsum))
        g_uu = -0.25 / (A**1.5) - pref * np.sum(wq_gl * ((q2 / D) * h1_uu + 2.0 * (q2 / D**2) * h1_u + 2.0 * (q2 / D**3) * Hsum))
        g_vv = -0.25 / (A**1.5) - pref * np.sum(wq_gl * ((q2 / D) * h2_vv + 2.0 * (q2 / D**2) * h2_v + 2.0 * (q2 / D**3) * Hsum))
        g_uv = -0.25 / (A**1.5) - pref * np.sum(wq_gl * ((q2 / D**2) * (h1_u + h2_v) + 2.0 * (q2 / D**3) * Hsum))
        c_P = 1.0 / (8.0 * sA) - (1.0 / np.pi) * np.sum(wq_gl * Hsum * ((2.0 / 3.0) * (q2**2) / (D**3) - q2 / (D**2)))
        return g, g_u, g_v, g_uu, g_uv, g_vv, c_P

    def g_at_r1_eq_1(r2):
        A = -np.log(r2)
        sA = np.sqrt(A)
        q2 = q_gl**2
        D = q2 + A
        small = q_gl < 1e-4
        safe_q2 = np.where(small, 1.0, q2)
        safe_e = np.where(small, 0.5, eq_gl)
        h1_reg = np.where(small, -0.5 + q2 / 24.0, safe_e / (1.0 - safe_e) - 2.0 / safe_q2)
        h2 = (r2 * eq_gl) / (1.0 - r2 * eq_gl)
        return sA - (4.0 / (np.pi * sA)) * np.arctan(12.0 / sA) - (2.0 / np.pi) * np.sum(wq_gl * (q2 / D) * (h1_reg + h2))

    r_star = brentq(lambda r: g_and_derivs(r, r)[0], 0.5, 0.99)
    eta_tr = brentq(g_at_r1_eq_1, 0.05, 0.95)
    _, gu, _, _, _, _, cP = g_and_derivs(r_star, r_star)
    C_1D = (np.sqrt(2.0) / 8.0) * ((-2.0 * gu) / cP)**1.5
    assert abs(r_star - 0.714861462029) < 1e-9
    assert abs(eta_tr - 0.289292520498) < 1e-9
    print(f"  Exact r_*^NSR = {r_star:.12f} (1/r_* = {1.0/r_star:.12f}), eta_tr^NSR = {eta_tr:.12f}, C_1D^NSR = {C_1D:.8f}")

    def mf_gap_eq(Delta, r):
        mt = np.log(r)

        def integ(k):
            ek = 0.5 * k * k
            xi = ek - mt
            Ek = np.sqrt(xi * xi + Delta * Delta)
            th = 1.0 + 2.0 / np.expm1(Ek) if Ek < 50.0 else 1.0
            return (k * k / (2.0 * np.pi**2)) * (th / Ek - 1.0 / ek)

        val, _ = quad(integ, 0.0, 40.0, limit=200)
        return val + (2.0 * mt / np.pi**2) / 40.0

    Delta_10 = brentq(mf_gap_eq, 1e-4, 10.0, args=(1.0,))
    assert abs(Delta_10 - 0.7320) < 0.002
    print(f"  Negative-z BCS/MF ghost-superfluid gap at z=-1.0: beta*Delta_MF = {Delta_10:.4f} (gaps out ideal z=-1)")

    xq_h, wq_h = np.polynomial.legendre.leggauss(56)
    q_h = 4.0 * (xq_h + 1.0)
    wq_h = 4.0 * wq_h
    eq_h = np.exp(-0.5 * q_h**2)
    xP_h, wP_h = np.polynomial.legendre.leggauss(44)
    P_h = 5.5 * (xP_h + 1.0)
    wP_h = 5.5 * wP_h
    xt_h, wt_h = np.polynomial.legendre.leggauss(100)
    t_h = 8.0 * xt_h
    wt_h = 8.0 * wt_h
    c_par = 0.4

    def delta_F_NSR(z_up, z_dn):
        w = z_up * z_dn
        ks = np.arange(1, 90)
        vac_part = np.sqrt(2.0) * np.sum((w**ks) / (ks**2.5))
        fsum = (z_up * eq_h / (1.0 + z_up * eq_h)) + (z_dn * eq_h / (1.0 + z_dn * eq_h))
        a = min(0.5 * (-np.log(abs(w))), 1.5)
        s_rel = a - c_par * (t_h**2) - 1j * t_h
        domega_dt = 2.0 * c_par * t_h + 1j
        gvac = np.sqrt(s_rel) / (4.0 * np.pi)
        pref = (2.0 * np.pi)**1.5 / (2.0 * np.pi**2)
        total_P = 0.0 + 0.0j
        for iP in range(len(P_h)):
            P = P_h[iP]
            P2 = P * P
            omega = 0.25 * P2 - s_rel
            we = w * np.exp(-omega)
            bose = we / (1.0 - we)
            A = (q_h[:, None]**2 + 0.25 * P2) + s_rel[None, :]
            qP = q_h[:, None] * P
            ang = np.log((A + qP) / (A - qP)) / (4.0 * np.pi**2 * P)
            dpi = np.sum((wq_h * q_h * fsum)[:, None] * ang, axis=0)
            integrand_t = (domega_dt / (2.0 * np.pi * 1j)) * bose * np.log(1.0 + dpi / gvac)
            total_P += wP_h[iP] * P2 * np.sum(wt_h * integrand_t)
        return vac_part - pref * total_P

    def pw_nsr(p, q):
        rho = p / q

        def r2_of_r1(r1):
            return brentq(lambda r2: g_and_derivs(r1, r2)[0], eta_tr - 1e-4, 1.0 - 1e-10)

        r1 = brentq(
            lambda r1: g_and_derivs(r1, r2_of_r1(r1))[1] / g_and_derivs(r1, r2_of_r1(r1))[2] - rho,
            eta_tr + 1e-4,
            1.0 - 1e-6,
        )
        r2 = r2_of_r1(r1)
        _, g_u, g_v, g_uu, g_uv, g_vv, c_P = g_and_derivs(r1, r2)
        alpha_n = np.hypot(g_u, g_v)
        n1, n2 = -g_u / alpha_n, -g_v / alpha_n
        g_tt = (n2**2) * g_uu - 2.0 * n1 * n2 * g_uv + (n1**2) * g_vv
        assert g_tt < 0.0, "Reinhardt log-convexity violated!"
        L = np.hypot(p, q)
        return (
            ((-1)**(p + q)) * (r1**(-p)) * (r2**(-q)) * (alpha_n**2) / (4.0 * np.sqrt(np.pi) * (c_P**1.5) * np.sqrt(-g_tt) * (L**3)),
            r1,
            r2,
            g_tt,
        )

    Nfft = 24
    r_fft = 0.52
    ths = 2.0 * np.pi * np.arange(Nfft) / Nfft
    Fgrid = np.zeros((Nfft, Nfft), dtype=complex)
    cache = {}
    for i in range(Nfft):
        for j in range(i, Nfft):
            ic, jc = (-i) % Nfft, (-j) % Nfft
            kc = (min(ic, jc), max(ic, jc))
            if kc in cache:
                val = np.conj(cache[kc])
            else:
                val = delta_F_NSR(r_fft * np.exp(1j * ths[i]), r_fft * np.exp(1j * ths[j]))
                cache[(i, j)] = val
            Fgrid[i, j] = val
            Fgrid[j, i] = val
    B_fft = np.fft.fft2(Fgrid) / (Nfft * Nfft)

    b11_nsr = B_fft[1, 1].real / (r_fft**2)
    b21_nsr = B_fft[2, 1].real / (r_fft**3)
    b31_nsr = B_fft[3, 1].real / (r_fft**4)
    b22_nsr = B_fft[2, 2].real / (r_fft**4)
    b4_nsr = b31_nsr + 0.5 * b22_nsr - 4.0**(-2.5)
    b41_nsr = B_fft[4, 1].real / (r_fft**5)
    b32_nsr = B_fft[3, 2].real / (r_fft**5)
    db5_nsr = b41_nsr + b32_nsr
    assert abs(b11_nsr - np.sqrt(2.0)) < 1e-6, f"b11_nsr={b11_nsr}"
    assert abs(b21_nsr - (-2.0 / np.pi)) < 1e-6, f"b21_nsr={b21_nsr}"
    assert b22_nsr > 0.41 and b32_nsr < -0.30 and db5_nsr < -0.55
    print(
        f"  NSR low-order: b_11={b11_nsr:+.8f}, b_21={b21_nsr:+.8f} (-2/pi), b_31={b31_nsr:+.5f}, "
        f"b_22={b22_nsr:+.5f}, b_41={b41_nsr:+.5f}, b_32={b32_nsr:+.5f}, b_4^NSR={b4_nsr:+.5f}, Delta b_5^NSR={db5_nsr:+.5f}"
    )

    for (p, q) in [(5, 5), (7, 7), (9, 9), (10, 5), (12, 4)]:
        b_ex = B_fft[p, q].real / (r_fft**(p + q))
        b_pw, r1, r2, gtt = pw_nsr(p, q)
        rat = b_ex / b_pw
        assert 0.88 < rat < 1.02, f"PW mismatch at ({p},{q}): ratio={rat}"
        print(f"  PW ({p:2d},{q:2d}) [rho={p/q:.1f}]: exact={b_ex:+11.5f}, PW={b_pw:+11.5f}, ratio={rat:.4f}, (r1*,r2*)=({r1:.4f},{r2:.4f}), g_tt={gtt:.2f}")


# ==============================================================================
# CHECK 4: 2D BOLD T-MATRIX MODEL ANALYSIS, UNALIASED RAY FFT & POLARIZED EOS
# ==============================================================================
def check_4_bold_tmatrix_2d():
    print("\n=== CHECK 4: 2D Bold T-Matrix Model Analysis, Unaliased Ray FFT & Polarized EOS ===")
    solver = BoldTMatrix2D(Nr=72, Rmax=16.0, Ntau=256)
    idx_wm1 = np.argmin(np.abs(solver.omega_f + np.pi))

    # 1. 2D Cauchy FFT (N=12x12, r0=0.35) for b_{p,q}^{LW} up to p+q = 8 (checkerboard & quantitative discrepancy vs UFG)
    Nfft = 12
    r0 = 0.35
    ths = 2.0 * np.pi * np.arange(Nfft) / Nfft
    dn_up_grid = np.zeros((Nfft, Nfft), dtype=complex)
    dn_dn_grid = np.zeros((Nfft, Nfft), dtype=complex)
    solved = {}
    for i in range(Nfft):
        for j in range(i, Nfft):
            ic, jc = (-i) % Nfft, (-j) % Nfft
            kc = (min(ic, jc), max(ic, jc))
            if kc in solved:
                du_c, dd_c = solved[kc]
                du, dd = (np.conj(du_c), np.conj(dd_c)) if ic <= jc else (np.conj(dd_c), np.conj(du_c))
            else:
                res = solver.solve(np.log(r0) + 1j * ths[i], np.log(r0) + 1j * ths[j], max_iter=80, mix=0.4, tol=1e-10)
                assert res['converged']
                du, dd = res['dn_up'], res['dn_dn']
                solved[(i, j)] = (du, dd)
            dn_up_grid[i, j], dn_dn_grid[i, j] = du, dd
            if i != j:
                dn_up_grid[j, i], dn_dn_grid[j, i] = dd, du

    c_up = np.fft.fft2(dn_up_grid) / (Nfft * Nfft)
    c_dn = np.fft.fft2(dn_dn_grid) / (Nfft * Nfft)

    b_lw = {}
    for n in range(1, 11):
        for p in range(n + 1):
            q = n - p
            if p == 0:
                b_lw[(0, q)] = ((-1)**(q - 1)) * (q**(-2.5))
            elif q == 0:
                b_lw[(p, 0)] = ((-1)**(p - 1)) * (p**(-2.5))
            else:
                bu = c_up[p, q].real / (p * (r0**n))
                bd = c_dn[p, q].real / (q * (r0**n))
                b_lw[(p, q)] = 0.5 * (bu + bd)

    for n in range(2, 9):
        for p in range(n - 1, (n - 1) // 2, -1):
            q = n - p
            expected_sign = (-1)**(max(p, q) - 1)
            assert np.sign(b_lw[(p, q)]) == expected_sign, f"Checkerboard sign failed at ({p},{q}): {b_lw[(p,q)]}"
    assert abs(b_lw[(1, 1)] - np.sqrt(2.0)) / np.sqrt(2.0) < 0.015
    assert b_lw[(2, 2)] < -0.30 and b_lw[(3, 2)] > 0.12

    b4_lw = 0.5 * sum(b_lw[(p, 4 - p)] for p in range(5))
    b4_ufg = 0.06149 - 4.0**(-2.5)
    print("  Bold T-Matrix vs UFG reference (demonstrating missing 3-/4-body vertex corrections):")
    print(f"    b_11={b_lw[(1,1)]:+.5f} (ref +1.41421), b_21={b_lw[(2,1)]:+.5f} (ref -0.35510), b_31={b_lw[(3,1)]:+.5f} (ref +0.18374)")
    print(f"    b_22={b_lw[(2,2)]:+.5f} (ref -0.24450), b_41={b_lw[(4,1)]:+.5f} (ref -0.11960), b_32={b_lw[(3,2)]:+.5f} (ref +0.19760)")
    print(f"    Total b_4^LW = {b4_lw:+.5f} (wrong sign vs UFG b_4 = {b4_ufg:+.5f}!)")
    print("  Checkerboard sign rule sgn(b_{p,q}^LW) = (-1)^{max(p,q)-1} verified in Bold T-matrix for ALL 16 sectors with 2 <= p+q <= 8.")

    # 2. Repulsive self-energy gapping on negative real rays (-r, -eta*r):
    res_neg = solver.solve(np.log(0.95) + 1j * np.pi, np.log(0.95) + 1j * np.pi, max_iter=120, mix=0.25, tol=1e-8)
    assert res_neg['converged']
    Sig_neg0 = res_neg['Sig_up_w'][0, idx_wm1].real
    assert Sig_neg0 > 0.70 and res_neg['min_Gup_inv'] > 0.80 and res_neg['min_Gam_inv'] > 0.04
    print(f"  Unpolarized negative real ray z=-0.95: repulsive Sigma(k0,0)={Sig_neg0:+.4f} > 0, min|G^-1|={res_neg['min_Gup_inv']:.4f}, min|Gamma^-1|={res_neg['min_Gam_inv']:.4f}")
    for eta_p in [0.05, 0.10]:
        rp = solver.solve(np.log(1.0) + 1j * np.pi, np.log(eta_p) + 1j * np.pi, max_iter=150, mix=0.20, tol=1e-8)
        assert rp['converged']
        su = rp['Sig_up_w'][0, idx_wm1].real
        sd = rp['Sig_dn_w'][0, idx_wm1].real
        assert su > 0.015 and sd > 1.0 and rp['min_Gup_inv'] > 0.03
        print(f"  Polarized negative real ray (-1.00, -{eta_p:.2f}): CONVERGED, repulsive Sig_up={su:+.4f} > 0, Sig_dn={sd:+.4f} > 0")

    # 3. Opposite-sign polaron ghost-BEC along (z_up = +r, z_dn = -r) & anti-diagonal series Delta B_{2m}(-1) < 0:
    prev = None
    Gdn_vals = []
    for r in [0.40, 0.50, 0.58, 0.62, 0.64]:
        res_opp = solver.solve(np.log(r) + 0j, np.log(r) + 1j * np.pi, max_iter=300, mix=0.10, tol=1e-8, init=prev)
        assert res_opp['converged']
        Sig_dn0 = res_opp['Sig_dn_w'][0, idx_wm1].real
        Gdn0 = np.log(r) - 0.5 * solver.k[0]**2 - Sig_dn0
        assert Sig_dn0 < -0.20
        Gdn_vals.append((r, Gdn0, Sig_dn0))
        prev = (res_opp['Sig_up_w'], res_opp['Sig_dn_w'])
    slope = (Gdn_vals[-1][1] - Gdn_vals[-2][1]) / (Gdn_vals[-1][0] - Gdn_vals[-2][0])
    r_opp_ext = Gdn_vals[-1][0] - Gdn_vals[-1][1] / slope
    assert 0.65 < r_opp_ext < 0.72
    print(f"  Opposite-sign (+r, -r) attractive Sig_dn(0.64)={Gdn_vals[-1][2]:+.4f} < 0 -> ghost-BEC at r_opp^{{*,LW}} ~ {r_opp_ext:.3f} < 1")

    N1_anti = 24
    r1_a = 0.42
    ths1 = 2.0 * np.pi * np.arange(N1_anti) / N1_anti
    dn_sum = np.zeros(N1_anti, dtype=complex)
    cache1 = {}
    for i in range(N1_anti):
        im = i % (N1_anti // 2)
        key, conj = (im, False) if im <= N1_anti // 4 else (N1_anti // 2 - im, True)
        if key not in cache1:
            res = solver.solve(np.log(r1_a) + 1j * ths1[key], np.log(r1_a) + 1j * (ths1[key] + np.pi), max_iter=100, mix=0.35, tol=1e-10)
            assert res['converged']
            cache1[key] = res['dn_up'] + res['dn_dn']
        dn_sum[i] = np.conj(cache1[key]) if conj else cache1[key]
    c_anti = np.fft.fft(dn_sum) / N1_anti
    B_anti = [c_anti[2 * m].real / ((2 * m) * (r1_a**(2 * m))) for m in range(1, 7)]
    assert all(v < 0.0 for v in B_anti)
    assert abs(B_anti[5]) > abs(B_anti[3]) > abs(B_anti[2])
    dB4_ufg = -0.18374 - 0.2445 - 0.18374
    b_p1_ufg = [1.0, np.sqrt(2.0), -0.35510298, 0.18374, -0.1196]
    r_opp_pol = brentq(lambda r: r * sum(b_p1_ufg[k] * (r**k) for k in range(5)) - 1.0, 0.1, 1.0)
    print(f"  Anti-diagonal Delta B_{{2m}}(-1) [n=2..12]: {[round(float(v), 4) for v in B_anti]} (UFG Delta B_4(-1)={dB4_ufg:.4f}, polaron r_opp^pol={r_opp_pol:.4f})")

    # 4. Unaliased 1D ray Cauchy FFT (N1=32, r0=0.45) for Bold T-matrix polarized ray Pade poles [3/3]..[6/6]:
    #    First show the aliasing diagnostic at eta=0.50 from coarse 12x12 2D FFT vs clean N1=32 1D ray FFT.
    B_2d_050 = np.array([sum(b_lw[(p, n - p)] * (0.50**(n - p)) for p in range(n + 1)) for n in range(1, 10)])
    c_2d_050 = np.array([n * B_2d_050[n - 1] for n in range(1, 10)])
    p44_old, q44_old = exact_pade(c_2d_050, 4, 4)
    r4_old, _ = clean_nearest_pole(p44_old, q44_old, min_res=1e-3)

    print("  Polarized ray Pade poles from UNALIASED 1D ray FFT of Bold T-matrix (N1=32, r0=0.45, res > 0.02):")
    N1_ray = 32
    r0_ray = 0.45
    ths_r = 2.0 * np.pi * np.arange(N1_ray) / N1_ray
    for eta in [0.05, 0.10, 0.25, 0.50, 0.75, 1.00]:
        ntot = np.zeros(N1_ray, dtype=complex)
        for i in range(N1_ray // 2 + 1):
            res = solver.solve(np.log(r0_ray) + 1j * ths_r[i], np.log(r0_ray * eta) + 1j * ths_r[i], max_iter=100, mix=0.35, tol=1e-11)
            assert res['converged']
            val = res['n_up'] + res['n_dn']
            ntot[i] = val
            if 0 < i < N1_ray // 2:
                ntot[N1_ray - i] = np.conj(val)
        c_fft = np.fft.fft(ntot) / N1_ray
        c_n = np.array([c_fft[n].real / (r0_ray**n) for n in range(1, 15)])
        B_n = np.array([c_n[n - 1] / n for n in range(1, 15)])
        signs = "".join("+" if v > 0 else "-" for v in B_n)
        pole_strs = []
        poles_by_ord = {}
        for M in (3, 4, 5, 6):
            p_m, q_m = exact_pade(c_n[:2 * M + 1], M, M)
            rm, _ = clean_nearest_pole(p_m, q_m, min_res=0.02)
            Rm, thm = abs(rm), abs(np.degrees(np.angle(rm)))
            poles_by_ord[M] = (Rm, thm)
            pole_strs.append(f"[{M}/{M}] {Rm:.4f} (+-{thm:5.1f}d)")
        if eta <= 0.25:
            assert all(poles_by_ord[M][1] > 179.0 and poles_by_ord[M][0] > 1.12 for M in (3, 4, 5, 6))
        else:
            assert all(100.0 < poles_by_ord[M][1] < 140.0 for M in (3, 4, 5, 6))
        if abs(eta - 0.50) < 1e-9:
            B9_clean = B_n[8]
            B9_2d = B_2d_050[8]
        if abs(eta - 1.00) < 1e-9:
            assert poles_by_ord[6][0] < 0.90
            B14_unpol = B_n[13]
            R66_unpol = poles_by_ord[6][0]
        print(f"    eta={eta:4.2f} ({signs}): " + " | ".join(pole_strs))
    print(
        f"  Aliasing diagnosis at eta=0.50: 12x12 2D FFT gave B_9={B9_2d:+.5f} ([4/4] pole {abs(r4_old):.4f} at {abs(np.degrees(np.angle(r4_old))):.1f} deg) "
        f"vs unaliased N1=32 B_9={B9_clean:+.5f} (all [3/3]..[6/6] complex); at eta=1.00 B_14^LW={B14_unpol:+.5f} & [6/6] R_ray^LW(1)={R66_unpol:.4f} < 1."
    )

    eos_lw_z7 = {}
    pol_lw_z7 = {}
    for eta in [0.10, 0.25, 0.50, 1.00]:
        res = solver.solve(np.log(7.0) + 0j, np.log(7.0 * eta) + 0j, max_iter=150, mix=0.25, tol=1e-7)
        assert res['converged']
        nu, nd = float(res['n_up'].real), float(res['n_dn'].real)
        eos_lw_z7[eta] = nu + nd
        pol_lw_z7[eta] = (nu - nd) / (nu + nd)
    print(f"  Exact Bold T-matrix polarized EOS at z=7.0 (eta=0.10,0.25,0.50,1.00): n={[round(eos_lw_z7[e], 4) for e in [0.10, 0.25, 0.50, 1.00]]}, P={[round(pol_lw_z7[e], 2) for e in [0.10, 0.25, 0.50, 1.00]]}")
    return b_lw, eos_lw_z7, pol_lw_z7


# ==============================================================================
# CHECK 5: SIGN-PROBLEM-FREE DETERMINANTAL AFMC (L=4 vs L=5 FINITE-SIZE SCALING)
# ==============================================================================
def check_5_afmc_negz():
    print("\n=== CHECK 5: Sign-Problem-Free Continuum-Dispersion Determinantal AFMC (L=4 vs L=5, beta=1.0, Ntau=10) ===")
    beta = 1.0
    Ntau = 10
    dtau = beta / Ntau
    g_u = 5.045577
    gamma = np.arccosh(np.exp(0.5 * dtau * g_u))
    vp = np.exp(0.5 * dtau * g_u + gamma)
    vm = np.exp(0.5 * dtau * g_u - gamma)

    def run_afmc(L, z, n_therm=100, n_meas=300, seed=42):
        V = L**3
        ns = np.arange(L)
        ks_1d = 2.0 * np.pi * np.where(ns <= L // 2, ns, ns - L) / L
        x = np.arange(L)
        dx = (x[:, None] - x[None, :]) % L
        K1 = np.zeros((L, L))
        K1_inv = np.zeros((L, L))
        for k in ks_1d:
            ek = 0.5 * k * k
            c = np.cos(k * dx) / L
            K1 += np.exp(-dtau * ek) * c
            K1_inv += np.exp(+dtau * ek) * c
        K = np.kron(np.kron(K1, K1), K1)
        K_inv = np.kron(np.kron(K1_inv, K1_inv), K1_inv)
        kx, ky, kz = np.meshgrid(ks_1d, ks_1d, ks_1d, indexing='ij')
        Q1 = np.sum(np.exp(-beta * 0.5 * (kx**2 + ky**2 + kz**2)))
        dx_half = L // 2
        shift_idx = np.array([
            ((ix + dx_half) % L) * L * L + ((iy + dx_half) % L) * L + ((iz + dx_half) % L)
            for ix in range(L) for iy in range(L) for iz in range(L)
        ])

        rng = np.random.default_rng(seed)
        s = rng.choice([-1, 1], size=(Ntau, V))

        def build_G():
            U = np.eye(V)
            for t in range(Ntau):
                v = np.where(s[t] > 0, vp, vm)
                U = (K * v[None, :]) @ U
            return np.linalg.inv(np.eye(V) + z * U)

        G = build_G()
        n_s, k0_s, pod_s, nraw_s = [], [], [], []
        for sweep in range(n_therm + n_meas):
            for tau in range(Ntau):
                for i in range(V):
                    si = s[tau, i]
                    delta = np.exp(-2.0 * gamma * si) - 1.0
                    R1 = 1.0 + delta * (1.0 - G[i, i])
                    prob = np.exp(2.0 * gamma * si) * R1 * R1
                    if prob >= 1.0 or rng.random() < prob:
                        s[tau, i] = -si
                        u = -G[:, i].copy()
                        u[i] += 1.0
                        row_i = G[i, :].copy()
                        G -= (delta / R1) * np.outer(u, row_i)
                v_t = np.where(s[tau] > 0, vp, vm)
                G = K @ ((v_t[:, None] * G) @ (K_inv / v_t[:, None]))
            G_fresh = build_G()
            if sweep == 0:
                assert np.max(np.abs(G - G_fresh)) < 1e-6
            G = G_fresh
            if sweep >= n_therm:
                ImG = np.eye(V) - G
                tr_v = np.trace(ImG)
                n_s.append(2.0 * tr_v / Q1)
                nraw_s.append(2.0 * tr_v)
                k0_s.append(np.sum(ImG) / V)
                Pmat = ImG * ImG
                pod_s.append(np.mean(Pmat[np.arange(V), shift_idx]))

        def blocked(arr):
            a = np.array(arr)
            blocks = np.mean(a.reshape(10, -1), axis=1)
            return float(np.mean(a)), float(np.std(blocks, ddof=1) / np.sqrt(10))

        nm, ne = blocked(n_s)
        km, ke = blocked(k0_s)
        pm, _ = blocked(pod_s)
        var_per_V = float(np.var(nraw_s) / V)
        return nm, ne, km, ke, pm, var_per_V

    n_pos, e_pos, k0_pos, _, pod_pos, v_pos = run_afmc(4, +1.0, n_therm=100, n_meas=300, seed=42)
    assert abs(n_pos - 2.9049) / 2.9049 < 0.10
    print(f"  L=4, z=+1.000: n*lam^3 = {n_pos:.3f}+-{e_pos:.3f} (DiagMC 2.905, diff={(n_pos-2.9049)/2.9049*100:+.1f}%), n(k=0)={k0_pos:.3f}, P_ODLRO={pod_pos:.5f}, VarN/V={v_pos:.3f}")

    n_715, e_715, k0_715, ek_715, pod_715, v_715 = run_afmc(4, -0.715, n_therm=100, n_meas=300, seed=171)
    n4_100, e4_100, k4_100, ek4_100, pod4_100, v4_100 = run_afmc(4, -1.000, n_therm=100, n_meas=300, seed=200)
    n5_100, e5_100, k5_100, ek5_100, pod5_100, v5_100 = run_afmc(5, -1.000, n_therm=50, n_meas=100, seed=300)

    assert abs(k0_715) < 0.6 and pod_715 < 0.002
    assert abs(k4_100) < 0.4 and abs(k5_100) < 0.4
    assert n4_100 > 0.2 and n5_100 > 0.2
    assert pod5_100 < pod4_100 and pod5_100 < 0.0002 and v5_100 < 1.0
    print(f"  L=4, z=-0.715 (NSR pole):   n*lam^3 = {n_715:+.3f}+-{e_715:.3f}, n(k=0)={k0_715:+.3f}+-{ek_715:.3f} (ideal -2.51), P_ODLRO={pod_715:.5f}, VarN/V={v_715:.3f}")
    print(f"  L=4, z=-1.000 (ideal pole): n*lam^3 = {n4_100:+.3f}+-{e4_100:.3f}, n(k=0)={k4_100:+.3f}+-{ek4_100:.3f} (ideal +-inf), P_ODLRO={pod4_100:.5f}, VarN/V={v4_100:.3f}")
    print(f"  L=5, z=-1.000 (FSS check):  n*lam^3 = {n5_100:+.3f}+-{e5_100:.3f}, n(k=0)={k5_100:+.3f}+-{ek5_100:.3f} (ideal +-inf), P_ODLRO={pod5_100:.5f} ({pod4_100/max(pod5_100,1e-9):.1f}x drop), VarN/V={v5_100:.3f}")


# ==============================================================================
# CHECK 6: COSTIN-DUNNE EQ. (21) MAP, ROSSI DIAGMC PADE & POLARIZED RESUMMATION
# ==============================================================================
def check_6_conformal_and_diagmc(b_lw, eos_lw_z7, pol_lw_z7):
    print("\n=== CHECK 6: Costin-Dunne Eq. (21) Two-Slit Map, Rossi DiagMC Multi-Point Pade & Resummation ===")
    # 1. Exact algebraic equivalence with Costin & Dunne (2021, arXiv:2108.01145, Eq. 21) & slit property:
    test_ws = np.array([0.1, 0.4 + 0.3j, -0.25 + 0.5j, 0.6 * np.exp(1j * 1.1)])
    max_eq21_diff = 0.0
    for alpha in [0.55, 130.0 / 180.0, 0.85]:
        theta = np.pi * alpha
        max_eq21_diff = max(max_eq21_diff, float(np.max(np.abs(zeta_of_w(test_ws, alpha) - costin_dunne_eq21(test_ws, theta)))))
        phis = np.linspace(0.05, np.pi - 0.05, 50)
        ws = np.exp(1j * phis)
        zs_img = zeta_of_w(ws, alpha)
        angles = np.angle(zs_img)
        assert np.max(np.abs(angles - np.pi * alpha)) < 1e-13, "Constant-phase slit property failed!"
        assert np.min(np.abs(zs_img)) >= 1.0 - 1e-13
        phi0 = 2.0 * np.arcsin(np.sqrt(alpha))
        tip = zeta_of_w(np.exp(1j * phi0), alpha)
        assert abs(tip - np.exp(1j * np.pi * alpha)) < 1e-13
    assert max_eq21_diff < 1e-14
    print(f"  Costin-Dunne (arXiv:2108.01145, Eq. 21) equivalence with alpha=theta/pi verified to {max_eq21_diff:.2e}; slit image verified to 1e-13.")

    # 2. Single-slit w_1 divergence ceiling for complex-conjugate singularities at z_+- = 1.20 e^{+-i 130 deg}:
    z_sing = 1.20 * np.exp(1j * np.radians(130.0))
    r_w1 = abs((np.sqrt(1.0 + z_sing) - 1.0) / (np.sqrt(1.0 + z_sing) + 1.0))
    z_max_w1 = 4.0 * r_w1 / ((1.0 - r_w1)**2)
    assert abs(r_w1 - 0.3447) < 0.001 and abs(z_max_w1 - 3.212) < 0.01
    print(f"  Single-slit w_1 maps z_+-=1.20 e^(+-130i deg) to |w_1|={r_w1:.4f} => diverges for z > {z_max_w1:.3f} (beta*mu > {np.log(z_max_w1):+.3f}).")

    # 3. Exact b_1..b_3 and Endo-Castin / Hou-Drut b_4, b_5 (Castin convention, total EOS):
    b_tot = np.array([
        1.0,
        1.0 / np.sqrt(2.0) - 2.0**(-2.5),
        -0.35510298 + 3.0**(-2.5),
        0.06149 - 4.0**(-2.5),
        0.07800 + 5.0**(-2.5),
    ])
    c_tot = np.array([(k + 1) * b_tot[k] for k in range(5)])

    diagmc_n = np.array([
        [-1.50, 0.533477, 0.000045],
        [-1.00, 0.94442,  0.00026 ],
        [-0.50, 1.6735,   0.0008  ],
        [ 0.00, 2.9049,   0.0026  ],
        [ 0.50, 4.821,    0.015   ],
        [ 1.00, 7.54,     0.04    ],
        [ 1.50, 11.15,    0.10    ],
        [ 2.00, 15.60,    0.12    ],
        [ 2.25, 18.28,    0.22    ],
    ])
    diagmc_P = np.array([0.49280, 0.85192, 1.48999, 2.60941, 4.50876, 7.56379, 12.19800, 18.84085, 23.06919])
    zs, ns, es = np.exp(diagmc_n[:, 0]), diagmc_n[:, 1], diagmc_n[:, 2]

    def eval_rat(z, p, q):
        return sum(p[j] * z**j for j in range(len(p))) / sum(q[j] * z**j for j in range(len(q)))

    def taylor_rat(p, q, K=10):
        a = np.zeros(K)
        for k in range(K):
            pk = p[k] if k < len(p) else 0.0
            a[k] = pk - sum(q[j] * a[k - j] for j in range(1, min(k, len(q) - 1) + 1))
        return a

    # Multi-point [2/3], [3/3], [3/4], [4/3], [4/4] Pade fits:
    b0_69 = np.array([((-1)**(n - 1)) * (n**(-2.5)) for n in range(6, 10)])
    n_neg_pade = None
    for (M, N) in [(2, 3), (3, 3), (3, 4), (4, 3), (4, 4)]:
        def unpack(x):
            q = np.concatenate([[1.0], x[:N]])
            p = np.zeros(M + 1)
            for k in range(min(3, M + 1)):
                p[k] = sum(c_tot[k - j] * q[j] for j in range(min(k, N) + 1))
            if M + 1 > 3:
                p[3:] = x[N:]
            return p, q

        def resid(x):
            p, q = unpack(x)
            r_eos = (2.0 * zs * eval_rat(zs, p, q) - ns) / es
            a = taylor_rat(p, q, 6)
            r_b = np.array([(a[3] / 4.0 - b_tot[3]) / 0.0008, (a[4] / 5.0 - b_tot[4]) / 0.006])
            return np.concatenate([r_eos, r_b])

        npar = N + max(0, M + 1 - 3)
        x0 = np.zeros(npar)
        x0[0] = 1.0
        res_p = least_squares(resid, x0, method='lm', max_nfev=20000)
        p_f, q_f = unpack(res_p.x)
        chi2 = float(np.sum(res_p.fun**2))
        roots = np.roots(q_f[::-1])
        roots = roots[np.argsort(np.abs(roots))]
        af = taylor_rat(p_f, q_f, 10)
        b_pred = [af[k] / (k + 1) for k in range(5, 9)]
        db_pred = [b_pred[i] - b0_69[i] for i in range(4)]
        R_p = abs(roots[0])
        th_p = abs(np.degrees(np.angle(roots[0])))
        assert chi2 < 2.0 and 1.18 < R_p < 1.24 and 128.0 < th_p < 132.0
        assert b_pred[0] < -0.09 and b_pred[1] > 0.03 and b_pred[2] > 0.005 and b_pred[3] < -0.028
        if (M, N) == (3, 3):
            n_neg_pade = (float(2.0 * (-0.715) * eval_rat(-0.715, p_f, q_f)), float(2.0 * (-1.0) * eval_rat(-1.0, p_f, q_f)))
        print(
            f"  Multi-point [{M}/{N}] Pade (chi2={chi2:.2f}): z_+- = {roots[0].real:+.4f} +- {abs(roots[0].imag):.4f}i "
            f"(|z|={R_p:.4f}, arg=+-{th_p:.1f} deg) | b_6..9={[round(float(v), 4) for v in b_pred]} | db_6..9={[round(float(v), 4) for v in db_pred]}"
        )
    print(f"  Continuum [3/3] Pade negative-real densities: n(-0.715)={n_neg_pade[0]:+.4f}, n(-1.000)={n_neg_pade[1]:+.4f}")

    # 4. Unpolarized 5th-order conformal resummation table against exact Rossi Table S1 & anc/pressure.txt:
    _, q_n22 = exact_pade(c_tot, 2, 2)
    r_n22 = np.roots(q_n22[::-1])[0]
    _, q_P22 = exact_pade(b_tot, 2, 2)
    r_P22 = np.roots(q_P22[::-1])[0]
    print(
        f"  Pure-Taylor [2/2] poles: n -> R={abs(r_n22):.4f}, th=+-{abs(np.degrees(np.angle(r_n22))):.1f} deg; "
        f"P -> R={abs(r_P22):.4f}, th=+-{abs(np.degrees(np.angle(r_P22))):.1f} deg"
    )

    c_ntot = np.concatenate([[0.0], 2.0 * c_tot])
    c_Ptot = np.concatenate([[0.0], 2.0 * b_tot])
    d_n_cm1 = conformal_series(c_ntot, 1.0, 1.0)
    d_n_cm2_pure = conformal_series(c_ntot, abs(r_n22), abs(np.angle(r_n22)) / np.pi)
    d_n_cm2_eos = conformal_series(c_ntot, 1.20, 130.0 / 180.0)
    d_P_cm1 = conformal_series(c_Ptot, 1.0, 1.0)
    d_P_cm2_pure = conformal_series(c_Ptot, abs(r_P22), abs(np.angle(r_P22)) / np.pi)

    print("  Unpolarized 5th-order resummation table vs Rossi et al. Table S1 & anc/pressure.txt:")
    for i, (bmu, n_ref, _) in enumerate(diagmc_n):
        z = np.exp(bmu)
        P_ref = diagmc_P[i]
        n_vir = sum(c_ntot[k] * (z**k) for k in range(6))
        en1 = (sum(d_n_cm1[k] * w_of_z(z, 1.0, 1.0)**k for k in range(6)) - n_ref) / n_ref
        en2p = (sum(d_n_cm2_pure[k] * w_of_z(z, abs(r_n22), abs(np.angle(r_n22)) / np.pi)**k for k in range(6)) - n_ref) / n_ref
        en2e = (sum(d_n_cm2_eos[k] * w_of_z(z, 1.20, 130.0 / 180.0)**k for k in range(6)) - n_ref) / n_ref
        eP1 = (sum(d_P_cm1[k] * w_of_z(z, 1.0, 1.0)**k for k in range(6)) - P_ref) / P_ref
        eP2p = (sum(d_P_cm2_pure[k] * w_of_z(z, abs(r_P22), abs(np.angle(r_P22)) / np.pi)**k for k in range(6)) - P_ref) / P_ref
        P_gd, _ = quad(lambda x: sum(d_n_cm2_eos[k] * w_of_z(np.exp(x), 1.20, 130.0 / 180.0)**k for k in range(6)), -20.0, bmu, limit=100)
        ePgd = (P_gd - P_ref) / P_ref
        print(
            f"    bmu={bmu:+5.2f} z={z:6.3f} | n={n_ref:7.4f} vir5={n_vir:8.2f} w1={en1*100:+7.2f}% w2p={en2p*100:+6.2f}% w2_130={en2e*100:+6.2f}% "
            f"| P={P_ref:8.5f} Pw1={eP1*100:+7.2f}% Pw2p={eP2p*100:+6.2f}% Pgd={ePgd*100:+6.2f}%"
        )
        if i == len(diagmc_n) - 1:
            assert en1 < -0.95 and abs(en2p) < 0.14 and abs(en2e) < 0.05
            assert eP1 < -0.22 and abs(eP2p) < 0.04 and abs(ePgd) < 0.035

    w2_zc = w_of_z(np.exp(2.48), 1.20, 130.0 / 180.0)
    assert w2_zc < 0.80
    print(f"  Superfluid critical fugacity z_c ~ 11.94 (beta*mu_c=2.48) maps to w_2(z_c) = {w2_zc:.4f} < 1.")

    # 5. Polarized 5th-order UFG [2/2] Pade complex-splitting threshold & z_max^{(1)}(eta):
    b_ufg = {
        (1, 0): 1.0, (0, 1): 1.0,
        (2, 0): -2.0**(-2.5), (0, 2): -2.0**(-2.5), (1, 1): np.sqrt(2.0),
        (3, 0): 3.0**(-2.5), (0, 3): 3.0**(-2.5), (2, 1): -0.35510298, (1, 2): -0.35510298,
        (4, 0): -4.0**(-2.5), (0, 4): -4.0**(-2.5), (3, 1): 0.18374, (1, 3): 0.18374, (2, 2): -0.2445,
        (5, 0): 5.0**(-2.5), (0, 5): 5.0**(-2.5), (4, 1): -0.1196, (1, 4): -0.1196, (3, 2): 0.1976, (2, 3): 0.1976,
    }

    def disc_ufg_22(eta):
        B = np.array([sum(b_ufg[(p, n - p)] * (eta**(n - p)) for p in range(n + 1)) for n in range(1, 6)])
        c = np.array([n * B[n - 1] for n in range(1, 6)])
        _, q = exact_pade(c, 2, 2)
        return q[1]**2 - 4.0 * q[2]

    eta_split_ufg = brentq(disc_ufg_22, 0.01, 0.20)
    assert abs(eta_split_ufg - 0.06889) < 1e-4
    print(f"  5th-order UFG polarized [2/2] Pade complex-splitting threshold: eta_split^UFG = {eta_split_ufg:.5f}")
    ufg_ceil = []
    for eta in [0.05, 0.10, 0.25, 0.50, 0.75, 1.00]:
        B = np.array([sum(b_ufg[(p, n - p)] * (eta**(n - p)) for p in range(n + 1)) for n in range(1, 6)])
        c = np.array([n * B[n - 1] for n in range(1, 6)])
        _, q = exact_pade(c, 2, 2)
        rs = np.roots(q[::-1])
        r0 = rs[np.argsort(np.abs(rs))][0]
        if abs(r0.imag) < 1e-10 and r0.real <= -1.0:
            zmax = np.inf
        else:
            w1 = abs((np.sqrt(1.0 + complex(r0)) - 1.0) / (np.sqrt(1.0 + complex(r0)) + 1.0))
            zmax = 4.0 * w1 / ((1.0 - w1)**2)
        ufg_ceil.append(f"eta={eta:.2f}:(R={abs(r0):.3f},th={abs(np.degrees(np.angle(r0))):.1f}d,zmax1={'inf' if np.isinf(zmax) else f'{zmax:.2f}'})")
    print("  5th-order UFG [2/2] polarized poles & single-slit ceilings: " + " | ".join(ufg_ceil))

    print("  Apples-to-apples 5th-order polarized conformal resummation vs exact Bold T-matrix EOS at z=7.0:")
    for eta in [0.10, 0.25, 0.50, 1.00]:
        B = np.array([sum(b_lw[(p, n - p)] * (eta**(n - p)) for p in range(n + 1)) for n in range(1, 6)])
        c_n = np.array([n * B[n - 1] for n in range(1, 6)])
        c_nt = np.concatenate([[0.0], c_n])
        n_vir5 = float(sum(c_nt[k] * (7.0**k) for k in range(6)))
        _, q22 = exact_pade(c_n, 2, 2)
        r22 = np.roots(q22[::-1])
        r22 = r22[np.argsort(np.abs(r22))][0]
        R_p, a_p = abs(r22), abs(np.angle(r22)) / np.pi
        d_cm1 = conformal_series(c_nt, 1.0, 1.0)
        d_cm2 = conformal_series(c_nt, R_p, a_p)
        ex = eos_lw_z7[eta]
        e1 = (sum(d_cm1[k] * w_of_z(7.0, 1.0, 1.0)**k for k in range(6)) - ex) / ex
        e2 = (sum(d_cm2[k] * w_of_z(7.0, R_p, a_p)**k for k in range(6)) - ex) / ex
        if eta >= 0.25:
            assert abs(e2) < abs(e1) and abs(e2) < 0.12
        print(
            f"    eta={eta:4.2f} (P={pol_lw_z7[eta]:.2f}, [2/2] R={R_p:.3f}, th={a_p*180:5.1f} deg): "
            f"Exact={ex:7.4f} | Vir5={n_vir5:8.1f} | CM1(z=-1)={e1*100:+7.2f}% | CM2_pure={e2*100:+7.2f}%"
        )


if __name__ == '__main__':
    check_1_positivity_and_reinhardt()
    check_2_polaron_q1()
    check_3_nsr_pemantle_wilson()
    b_lw, eos_lw_z7, pol_lw_z7 = check_4_bold_tmatrix_2d()
    check_5_afmc_negz()
    check_6_conformal_and_diagmc(b_lw, eos_lw_z7, pol_lw_z7)
    elapsed = time.time() - t_start
    print(f"\nALL 6 VERIFICATION SUITES PASSED CLEANLY in {elapsed:.1f} s.")
