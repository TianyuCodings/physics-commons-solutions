#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-006729 (PC-6729):
"External magnetic field and dynamo coupling in a layered rocky-planet core"

Uses ONLY Python standard library, numpy, and scipy (no numba, no network).
Reproduces and asserts every quantitative claim in SOLUTION.md:
  1. Solver validation against exact free-decay Bessel roots, Roberts (1972) /
     Giesecke et al. (2012, arXiv:1202.2218) spherical alpha^2 benchmarks, and
     spatial/temporal resolution convergence (linear & nonlinear, including a2=0
     and a2=0.75*ac2 dt-convergence).
  2. Exact planar conducting-slab onset theorem (C_slab = 2*y0 = 1.72066718),
     spherical thin-shell asymptotic scaling alpha_c*d/eta = 2*y0 + c1*sqrt(d/r_mid),
     quadrupole-beats-dipole crossover (d/Rc <= 0.25), deep-interior radial collapse
     vs CMB insulating vacuum-BC penalty, and geometric multipolarity collapse.
  3. Multi-shell (N = 1..5) collective two-scale homogenization law
     (phi_conv * alpha_{c,coupled} ~ const for unipolar helicity vs complete
     homogenization failure for zero-mean bipolar helicity) and SSL decoupling
     coupling curve J(delta_s).
  4. Pure-alpha^2 ferromagnetic (parallel) locking across uniform-eta SSLs,
     geometric r^0 vs (r1/r2)^3 outer-shell polarity seizure threshold in B_eq1/B_eq2,
     and explicit shear-vs-outer-alpha decomposition & radial-field (B_r) comparison
     against Vilim, Stanley & Hauck (2010, JGR 115, E11003) -- showing explicitly
     that corr_T = -1 already occurs at a2 = 0 (shear-driven), corr_P = corr_Br = +1,
     and B_r keeps one sign per hemisphere in C2 and at the CMB (with opposite-sign
     u3/u1 for global columnar alpha, and Vilim-sign u3/u1 > 0 yet still non-inverting
     B_r when alpha2 is restricted outside the deep-snow tangent cylinder), while
     quantifying the genuine outer-alpha dipole suppression and P3/P1 boost relative
     to same-C_Omega a2 = 0 controls.
  5. Full linear spectrum of M(a1, a2, C_Omega) at marginal driving (leading steady
     mode never collides; decaying modes 2 & 3 collide at a subcritical branch point
     and overtake mode 1 via a steady-Hopf mode crossing) and at Vilim-case driving
     (inner-shell alpha^2-Omega wave is linearly fastest-growing for C_Omega = 80..150),
     nonlinear Lorentz-quenched stabilization verified via small-IC trajectories,
     and exact L-stable Frechet Jacobian J(B_sat), pinpointing the outer-shell-driven
     nonlinear Hopf bifurcation and full weak -> vigorous outer-shell transition.
  6. Multi-shell (N = 2..4) shear disruption and Jacobson et al. (2017,
     EPSL 474, 375-386, arXiv:1710.01770) Earth (E-0, E-2.5) & Venus (V-5) archetypes,
     each paired with passive-outer (a_{j>1} = 0) sheared controls and poloidal/toroidal
     correlations to separate kinematic shear reversals from active outer-shell effects.
  7. Calibrated Earth, Early-Earth, Venus, and Mercury scaling predictions
     (Davidson 2013 QG-MAC, Christensen & Aubert 2006 / Yadav et al. 2013,
     Nataf & Schaeffer 2024 fast-rotator criterion, Garcia et al. 2026 Venus
     parameters) plus Gastine, Aubert & Fournier (2020, arXiv:1910.05102)
     skin-effect + geometric attenuation across stagnant outer core layers.
"""
import os

# Prevent BLAS/OpenMP thread oversubscription on high-core-count hosts (must run before numpy/scipy import)
for _env_var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ[_env_var] = "1"

from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
from scipy.sparse import coo_matrix, eye as speye
from scipy.sparse.linalg import LinearOperator, eigs, gmres, splu
from scipy.special import eval_legendre, lpmv


# ==============================================================================
# Core Axisymmetric Spherical Poloidal-Toroidal Mean-Field Dynamo Solver
# ==============================================================================
class SphericalDynamoSolver:
    """
    Axisymmetric spherical-shell poloidal-toroidal induction solver on r in [0, 1]
    (radius normalized by R_c, time by R_c^2 / eta, uniform conductivity eta = 1).

    Field decomposition:
      B = curl(curl(S r_hat)) + curl(T r_hat),
      S(r, theta, t) = sum_l [u_l(r, t) / sqrt(l(l+1))] * Ptilde_l(cos theta),
      T(r, theta, t) = sum_l [v_l(r, t) / sqrt(l(l+1))] * Ptilde_l(cos theta),
    where int_{-1}^1 Ptilde_l(x) Ptilde_{l'}(x) dx = delta_{l,l'}.

    Exact boundary conditions:
      - Regularity at r = 0: u_l(0) = 0, v_l(0) = 0.
      - Insulating mantle vacuum at r = 1: r du_l/dr + l u_l = 0, v_l(1) = 0.
      - Exact continuity of B and tangential E across all internal shell/SSL
        interfaces via conservative finite-volume discretization of d/dr(r E_theta).
    """

    def __init__(self, Nr=140, Lmax=18, parity="dipole", ntheta=None):
        self.Nr = Nr
        self.Lmax = Lmax
        self.parity = parity
        self.dr = 1.0 / Nr
        self.inv_dr = float(Nr)
        self.rc = (np.arange(Nr) + 0.5) * self.dr
        self.rf = np.arange(Nr + 1) * self.dr
        self.inv_rc = (1.0 / self.rc)[:, None]
        self.inv_rc2 = (1.0 / (self.rc ** 2))[:, None]

        if parity == "dipole":
            self.l_pol = np.arange(1, Lmax + 1, 2)
            self.l_tor = np.arange(2, Lmax + 1, 2)
        elif parity == "quadrupole":
            self.l_pol = np.arange(2, Lmax + 1, 2)
            self.l_tor = np.arange(1, Lmax + 1, 2)
        else:
            self.l_pol = np.arange(1, Lmax + 1)
            self.l_tor = np.arange(1, Lmax + 1)

        self.n_pol = len(self.l_pol)
        self.n_tor = len(self.l_tor)
        self.nm = self.n_pol + self.n_tor
        self.Ntot = self.nm * Nr

        if ntheta is None:
            ntheta = max(2 * Lmax + 8, 48)
        self.ntheta = ntheta
        self.x, self.w = leggauss(ntheta)
        self.sint = np.sqrt(1.0 - self.x ** 2)
        self.theta = np.arccos(self.x)

        Ptilde = np.zeros((Lmax, ntheta))
        Phi = np.zeros((Lmax, ntheta))
        for i, l in enumerate(range(1, Lmax + 1)):
            normP = np.sqrt((2 * l + 1) / 2.0)
            Ptilde[i] = normP * eval_legendre(l, self.x)
            Phi[i] = -lpmv(1, l, self.x) * normP / np.sqrt(l * (l + 1.0))

        self.Phi_pol = np.ascontiguousarray(Phi[self.l_pol - 1])
        self.Phi_tor = np.ascontiguousarray(Phi[self.l_tor - 1])
        self.P_pol = np.ascontiguousarray(Ptilde[self.l_pol - 1])
        self.P_tor = np.ascontiguousarray(Ptilde[self.l_tor - 1])
        self.sq_lp = np.sqrt(self.l_pol * (self.l_pol + 1.0))
        self.sq_lt = np.sqrt(self.l_tor * (self.l_tor + 1.0))

        # Precomputed C-contiguous projection operators for zero-redundancy RHS evaluation
        self.P_pol_sq = np.ascontiguousarray(self.sq_lp[:, None] * self.P_pol)
        self.Phi_pol_wT = np.ascontiguousarray((self.Phi_pol * self.w[None, :]).T)
        self.Phi_tor_wT = np.ascontiguousarray((self.Phi_tor * self.w[None, :]).T)
        self.P_tor_sq_wT = np.ascontiguousarray((self.P_tor * self.w[None, :]).T * self.sq_lt[None, :])
        self.bc_top_fac = -self.l_pol / (1.0 + 0.5 * self.l_pol * self.dr)

        self.D_mat = self._build_diffusion_matrix(np.ones(Nr), np.ones(Nr + 1))
        self.lu_negD = splu((-self.D_mat).tocsc())

    def _build_diffusion_matrix(self, eta_c, eta_f):
        Nr, dr, nm = self.Nr, self.dr, self.nm
        inv_dr2 = 1.0 / (dr * dr)
        rc = self.rc
        j_all = np.arange(Nr)
        j_L = np.arange(1, Nr)
        j_R = np.arange(0, Nr - 1)
        rows, cols, vals = [], [], []

        def add(r, c, v):
            rows.append(r)
            cols.append(c)
            vals.append(v)

        for ip, lp in enumerate(self.l_pol):
            idx = j_all * nm + ip
            diag = -eta_c * lp * (lp + 1.0) / (rc * rc)
            diag[0] += -2.0 * eta_f[0] * inv_dr2
            diag[1:] += -eta_f[1:Nr] * inv_dr2
            diag[:-1] += -eta_f[1:Nr] * inv_dr2
            diag[-1] += -eta_f[Nr] * lp / (dr * (1.0 + 0.5 * lp * dr))
            add(idx, idx, diag)
            add(j_L * nm + ip, (j_L - 1) * nm + ip, eta_f[1:Nr] * inv_dr2)
            add(j_R * nm + ip, (j_R + 1) * nm + ip, eta_f[1:Nr] * inv_dr2)

        for it, lt in enumerate(self.l_tor):
            m = self.n_pol + it
            idx = j_all * nm + m
            diag = -eta_c * lt * (lt + 1.0) / (rc * rc)
            diag[0] += -2.0 * eta_f[0] * inv_dr2
            diag[1:] += -eta_f[1:Nr] * inv_dr2
            diag[:-1] += -eta_f[1:Nr] * inv_dr2
            diag[-1] += -2.0 * eta_f[Nr] * inv_dr2
            add(idx, idx, diag)
            add(j_L * nm + m, (j_L - 1) * nm + m, eta_f[1:Nr] * inv_dr2)
            add(j_R * nm + m, (j_R + 1) * nm + m, eta_f[1:Nr] * inv_dr2)

        return coo_matrix(
            (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
            shape=(self.Ntot, self.Ntot),
        ).tocsr()

    def assemble_induction_matrix(self, alpha_c, alpha_f, dOm_dr=None, dOm_dth=None):
        """Assemble linear induction operator L_ind = L_alpha + L_omega (without diffusion D)."""
        Nr, dr, nm = self.Nr, self.dr, self.nm
        inv_dr2 = 1.0 / (dr * dr)
        rc = self.rc
        w = self.w
        j_all = np.arange(Nr)
        j_L = np.arange(1, Nr)
        j_R = np.arange(0, Nr - 1)

        M_pt_c = np.einsum("pt,jt,qt,t->jpq", self.Phi_pol, alpha_c, self.Phi_tor, w)
        M_tp_f = np.einsum("qt,ft,pt,t->fqp", self.Phi_tor, alpha_f, self.Phi_pol, w)
        M_tp_PP = np.einsum("qt,jt,pt,t->jqp", self.P_tor, alpha_c, self.P_pol, w)

        has_om = dOm_dr is not None
        if has_om:
            W_r = np.einsum(
                "qt,jt,pt,t->jqp",
                self.Phi_tor,
                self.sint[None, :] * dOm_dr,
                self.P_pol,
                w,
            )
            W_th = np.einsum(
                "qt,jt,pt,t->jqp",
                self.Phi_tor,
                self.sint[None, :] * dOm_dth,
                self.Phi_pol,
                w,
            )

        rows, cols, vals = [], [], []

        def add(r, c, v):
            mask = np.abs(v) > 1e-15
            if np.any(mask):
                rows.append(r[mask])
                cols.append(c[mask])
                vals.append(v[mask])

        for ip in range(self.n_pol):
            r_idx = j_all * nm + ip
            for it in range(self.n_tor):
                add(r_idx, j_all * nm + (self.n_pol + it), M_pt_c[:, ip, it])

        for it, lt in enumerate(self.l_tor):
            mt = self.n_pol + it
            r_all = j_all * nm + mt
            sq_lt = self.sq_lt[it]
            for ip, lp in enumerate(self.l_pol):
                sq_lp = self.sq_lp[ip]
                cR = M_tp_f[1:, it, ip]
                cL = M_tp_f[:-1, it, ip]

                d_vu = (sq_lt * sq_lp / (rc * rc)) * M_tp_PP[:, it, ip]
                d_vu[:-1] += cR[:-1] * inv_dr2
                d_vu[-1] += cR[-1] * lp / (dr * (1.0 + 0.5 * lp * dr))
                d_vu[0] += 2.0 * cL[0] * inv_dr2
                d_vu[1:] += cL[1:] * inv_dr2
                add(r_all, j_all * nm + ip, d_vu)
                add(j_R * nm + mt, (j_R + 1) * nm + ip, -cR[:-1] * inv_dr2)
                add(j_L * nm + mt, (j_L - 1) * nm + ip, -cL[1:] * inv_dr2)

                if has_om:
                    add(r_all, j_all * nm + ip, W_r[:, it, ip] * sq_lp)
                    wth = W_th[:, it, ip]
                    if abs(wth[0]) > 1e-15:
                        add(np.array([mt]), np.array([ip]), np.array([-wth[0] / (2.0 * dr)]))
                        add(np.array([mt]), np.array([nm + ip]), np.array([-wth[0] / (2.0 * dr)]))
                    jm = np.arange(1, Nr - 1)
                    add(jm * nm + mt, (jm + 1) * nm + ip, -wth[jm] / (2.0 * dr))
                    add(jm * nm + mt, (jm - 1) * nm + ip, +wth[jm] / (2.0 * dr))
                    if abs(wth[-1]) > 1e-15:
                        c_last = -wth[-1] * 0.5 * (1.0 / dr - lp / (1.0 + 0.5 * lp * dr))
                        add(
                            np.array([(Nr - 1) * nm + mt]),
                            np.array([(Nr - 1) * nm + ip]),
                            np.array([c_last]),
                        )
                        add(
                            np.array([(Nr - 1) * nm + mt]),
                            np.array([(Nr - 2) * nm + ip]),
                            np.array([+wth[-1] / (2.0 * dr)]),
                        )

        if len(vals) == 0:
            return coo_matrix((self.Ntot, self.Ntot)).tocsr()
        return coo_matrix(
            (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
            shape=(self.Ntot, self.Ntot),
        ).tocsr()

    def assemble_matrix(self, alpha_c, alpha_f, dOm_dr=None, dOm_dth=None):
        return self.D_mat + self.assemble_induction_matrix(alpha_c, alpha_f, dOm_dr, dOm_dth)

    def find_crit_steady(self, prof_c, prof_f):
        """
        Fast exact marginal dynamo onset via (-D)^{-1} L_alpha x = (1/alpha_c) x,
        with shift-invert refinement if the leading mode is weakly complex.
        """
        L_ind = self.assemble_induction_matrix(prof_c, prof_f)
        op = LinearOperator(
            shape=(self.Ntot, self.Ntot),
            matvec=lambda x: self.lu_negD.solve(L_ind @ x),
            dtype=float,
        )
        vals, vecs = eigs(op, k=8, which="LR", tol=1e-9)
        idx = int(np.argmax(vals.real))
        mu = vals[idx]
        if mu.real <= 0:
            raise RuntimeError("No positive dynamo onset found.")
        a0 = float(1.0 / mu.real)
        if abs(mu.imag) < 1e-6 * mu.real:
            return a0, vecs[:, idx].real

        def max_re(a):
            M = self.D_mat + a * L_ind
            v, _ = eigs(M, k=6, sigma=0.0, which="LM", tol=1e-9)
            return float(np.max(v.real))

        lo, hi = 0.96 * a0, 1.04 * a0
        while max_re(lo) > 0:
            lo *= 0.92
        while max_re(hi) < 0:
            hi *= 1.08
        ac = brentq(max_re, lo, hi, xtol=1e-3)
        v, vr = eigs(self.D_mat + ac * L_ind, k=6, sigma=0.0, which="LM", tol=1e-10)
        return float(ac), vr[:, int(np.argmax(v.real))]

    def unpack(self, vec):
        arr = vec.reshape(self.Nr, self.nm)
        return arr[:, : self.n_pol].T, arr[:, self.n_pol :].T

    def pack(self, u, v):
        arr = np.empty((self.Nr, self.nm), dtype=u.dtype)
        arr[:, : self.n_pol] = u.T
        arr[:, self.n_pol :] = v.T
        return arr.ravel()

    def fields_grid(self, u, v):
        Nr, dr = self.Nr, self.dr
        rc = self.rc
        up_f = np.empty((self.n_pol, Nr + 1), dtype=u.dtype)
        up_f[:, 0] = 2.0 * u[:, 0] / dr
        up_f[:, 1:Nr] = (u[:, 1:] - u[:, :-1]) / dr
        up_f[:, Nr] = self.bc_top_fac * u[:, -1]
        up_c = 0.5 * (up_f[:, :-1] + up_f[:, 1:])

        Br = ((self.sq_lp[:, None] * u / (rc[None, :] ** 2)).T) @ self.P_pol
        Bth = ((-up_c / rc[None, :]).T) @ self.Phi_pol
        Bphi = ((v / rc[None, :]).T) @ self.Phi_tor
        return Br, Bth, Bphi, up_f

    def cmb_lowes_spectrum(self, u):
        u_cmb = u[:, -1] / (1.0 + 0.5 * self.l_pol * self.dr)
        Rl = 0.5 * self.l_pol * (2 * self.l_pol + 1) * np.abs(u_cmb) ** 2
        return self.l_pol, Rl

    def cmb_Br(self, u):
        u_cmb = u[:, -1] / (1.0 + 0.5 * self.l_pol * self.dr)
        return (self.sq_lp * u_cmb) @ self.P_pol, u_cmb

    def make_fast_rhs(self, alpha0_c, alpha0_f, Beq2_c, Beq2_f, dOm_dr=None, dOm_dth=None):
        """
        Zero-redundancy closure for the nonlinear Lorentz-quenched induction RHS:
        exact to machine precision (~1e-15) relative to fields_grid, eliminating
        3 redundant matrix multiplies and per-step transposes/allocations.
        """
        Nr = self.Nr
        n_pol = self.n_pol
        nm = self.nm
        inv_dr = self.inv_dr
        inv_rc = self.inv_rc
        inv_rc2 = self.inv_rc2
        P_pol_sq = self.P_pol_sq
        Phi_pol = self.Phi_pol
        Phi_tor = self.Phi_tor
        Phi_pol_wT = self.Phi_pol_wT
        Phi_tor_wT = self.Phi_tor_wT
        P_tor_sq_wT = self.P_tor_sq_wT
        bc_top_fac = self.bc_top_fac

        inv_Beq2_c = 1.0 / Beq2_c
        inv_Beq2_f = 1.0 / Beq2_f
        has_om = dOm_dr is not None
        sint_dOm_dr = (self.sint[None, :] * dOm_dr) if has_om else None
        has_om_th = bool(has_om and dOm_dth is not None and np.any(dOm_dth))
        sint_dOm_dth = (self.sint[None, :] * dOm_dth) if has_om_th else None

        up_f_T = np.empty((Nr + 1, n_pol))
        B2_f = np.empty((Nr + 1, self.ntheta))

        def rhs_vec(y_vec, out_buf):
            y2 = y_vec.reshape(Nr, nm)
            uT = y2[:, :n_pol]
            vT = y2[:, n_pol:]

            up_f_T[0] = (2.0 * inv_dr) * uT[0]
            np.subtract(uT[1:], uT[:-1], out=up_f_T[1:Nr])
            up_f_T[1:Nr] *= inv_dr
            up_f_T[Nr] = bc_top_fac * uT[-1]

            r2Br = uT @ P_pol_sq
            rup_Phi_f = up_f_T @ Phi_pol
            rBphi = vT @ Phi_tor

            rBth = -0.5 * (rup_Phi_f[:-1] + rup_Phi_f[1:])
            Br = r2Br * inv_rc2
            Bth = rBth * inv_rc
            Bphi = rBphi * inv_rc
            B2_c = Br * Br + Bth * Bth + Bphi * Bphi
            B2_f[0] = B2_c[0]
            B2_f[1:Nr] = 0.5 * (B2_c[:-1] + B2_c[1:])
            B2_f[Nr] = B2_c[-1]

            alpha_c = alpha0_c / (1.0 + B2_c * inv_Beq2_c)
            alpha_f = alpha0_f / (1.0 + B2_f * inv_Beq2_f)

            out2 = out_buf.reshape(Nr, nm)
            np.matmul(alpha_c * rBphi, Phi_pol_wT, out=out2[:, :n_pol])

            flux_lt = (alpha_f * rup_Phi_f) @ Phi_tor_wT
            dv = out2[:, n_pol:]
            np.subtract(flux_lt[:-1], flux_lt[1:], out=dv)
            dv *= inv_dr

            dv += ((alpha_c * r2Br) @ P_tor_sq_wT) * inv_rc2
            if has_om:
                if has_om_th:
                    dv += (r2Br * sint_dOm_dr + rBth * sint_dOm_dth) @ Phi_tor_wT
                else:
                    dv += (r2Br * sint_dOm_dr) @ Phi_tor_wT
            return out_buf

        return rhs_vec


# ==============================================================================
# Helper Functions (Masks, Observables, Profiles, Nonlinear Integrator)
# ==============================================================================
def smooth_box(r, r1, r2, w=0.012):
    return 0.5 * (np.tanh((r - r1) / w) - np.tanh((r - r2) / w))


def columnar_ang(theta):
    """Normalized quasi-geostrophic columnar helicity profile max|f(theta)| = 1."""
    return (3.0 * np.sqrt(3.0) / 2.0) * np.cos(theta) * (np.sin(theta) ** 2)


def make_shell_masks(rc, rf, shells, w=0.012):
    p_c, p_f = [], []
    for r1, r2 in shells:
        wi = min(w, 0.15 * (r2 - r1))
        p_c.append(smooth_box(rc, r1, r2, wi))
        p_f.append(smooth_box(rf, r1, r2, wi))
    return p_c, p_f


def make_init_state(s, shells, signs, amp=0.5):
    u = np.zeros((s.n_pol, s.Nr))
    v = np.zeros((s.n_tor, s.Nr))
    for (r1, r2), sgn in zip(shells, signs):
        mr = (s.rc >= r1) & (s.rc <= r2)
        prof = np.sin(np.pi * (s.rc[mr] - r1) / (r2 - r1))
        u[0, mr] = sgn * amp * prof
        v[0, mr] = sgn * amp * prof
    return s.pack(u, v)


def build_vilim_peak_omega(rc, theta, r_peak=0.58, sig=0.16, C_om=100.0):
    """
    Smooth peaked radial zonal jet: dOmega/dr > 0 inside inner shell, peaking
    at r_peak = 0.58, and dOmega/dr < 0 across the SSL [0.61, 0.74] and outer shell.
    """
    R = rc[:, None]
    TH = theta[None, :]
    g = np.exp(-0.5 * ((R - r_peak) / sig) ** 2)
    dg_dr = -((R - r_peak) / sig ** 2) * g
    return C_om * dg_dr * np.ones_like(TH), np.zeros_like(R * TH)


def build_multilayer_shear(rc, theta, shells, om_amps):
    """Multi-shell generalization of peaked reversing SSL jets across N shells."""
    R = rc[:, None]
    TH = theta[None, :]
    dOm_dr = np.zeros_like(R * TH)
    dOm_dth = np.zeros_like(R * TH)
    for j in range(len(shells) - 1):
        r1a, r1b = shells[j]
        r2a, r2b = shells[j + 1]
        r_peak = r1b - 0.10 * (r1b - r1a)
        sig = 0.55 * (0.5 * (r2a + r2b) - 0.5 * (r1a + r1b))
        g = np.exp(-0.5 * ((R - r_peak) / sig) ** 2)
        dg = -((R - r_peak) / sig ** 2) * g
        dOm_dr += om_amps[j] * dg
    return dOm_dr, dOm_dth


def measure_shell_observables(s, u, v, shells, rcmb_rp=0.5462, r_tc=0.74):
    Br, Bth, Bphi, _ = s.fields_grid(u, v)
    Br_cmb, u_cmb = s.cmb_Br(u)
    mN = s.x > 0.0
    mN15 = s.x > 0.15
    x_tc = np.sqrt(max(0.0, 1.0 - r_tc ** 2))
    mN_pol = s.x > x_tc
    mN_eq = (s.x > 0.0) & (s.x <= x_tc)

    out = []
    for r1, r2 in shells:
        mr = (s.rc >= r1) & (s.rc <= r2)
        vol_w = (s.rc[mr] ** 2)[:, None] * s.w[None, :]
        vol_wN = (s.rc[mr] ** 2)[:, None] * s.w[None, mN]
        vol_wN15 = (s.rc[mr] ** 2)[:, None] * s.w[None, mN15]
        E_pol = 0.5 * np.sum((Br[mr] ** 2 + Bth[mr] ** 2) * vol_w) * s.dr
        E_tor = 0.5 * np.sum((Bphi[mr] ** 2) * vol_w) * s.dr
        u1_mean = np.sum(u[0, mr] * s.rc[mr] ** 2) / (np.sum(s.rc[mr] ** 2) + 1e-30)
        Br_N = np.sum(Br[np.ix_(mr, mN)] * vol_wN) / (np.sum(vol_wN) + 1e-30)
        Bphi_N = np.sum(Bphi[np.ix_(mr, mN15)] * vol_wN15) / (np.sum(vol_wN15) + 1e-30)
        out.append(dict(E_pol=E_pol, E_tor=E_tor, u1=u1_mean, Br_N=Br_N, Bphi_N=Bphi_N))

    sgn = 1.0 if out[0]["Br_N"] >= 0.0 else -1.0
    mr_out = (s.rc >= shells[-1][0]) & (s.rc <= shells[-1][1])
    w_outN = (s.rc[mr_out] ** 2)[:, None] * s.w[None, mN]
    Br_outN = sgn * Br[np.ix_(mr_out, mN)]
    Br_cmbN = sgn * Br_cmb[mN]
    inv_outer = float(np.sum(w_outN[Br_outN < 0.0]) / (np.sum(w_outN) + 1e-30))
    inv_cmb = float(np.sum(s.w[mN][Br_cmbN < 0.0]) / (np.sum(s.w[mN]) + 1e-30))
    Br_cmb_pol = float(np.sum(sgn * Br_cmb[mN_pol] * s.w[mN_pol]) / (np.sum(s.w[mN_pol]) + 1e-30))
    Br_cmb_eq = float(np.sum(sgn * Br_cmb[mN_eq] * s.w[mN_eq]) / (np.sum(s.w[mN_eq]) + 1e-30))
    Br_cmb_N_min = float(np.min(Br_cmbN))
    u3_u1 = float(u_cmb[1] / (u_cmb[0] + 1e-30)) if len(u_cmb) > 1 else 0.0

    ls, Rl_cmb = s.cmb_lowes_spectrum(u)
    Rl_surf = Rl_cmb * (rcmb_rp ** (2 * ls + 4))
    P1_cmb, P3_cmb = Rl_cmb[0], (Rl_cmb[1] if len(Rl_cmb) > 1 else 0.0)
    P1_surf, P3_surf = Rl_surf[0], (Rl_surf[1] if len(Rl_surf) > 1 else 0.0)
    fdip_cmb = np.sqrt(P1_cmb / (np.sum(Rl_cmb[ls <= 12]) + 1e-30))
    fdip_surf = np.sqrt(P1_surf / (np.sum(Rl_surf[ls <= 12]) + 1e-30))
    return out, dict(
        ls=ls,
        Rl_cmb=Rl_cmb,
        Rl_surf=Rl_surf,
        dip_cmb=np.sqrt(P1_cmb),
        dip_surf=np.sqrt(P1_surf),
        P3_P1_cmb=P3_cmb / (P1_cmb + 1e-30),
        P3_P1_surf=P3_surf / (P1_surf + 1e-30),
        fdip_cmb=fdip_cmb,
        fdip_surf=fdip_surf,
        inv_outer=inv_outer,
        inv_cmb=inv_cmb,
        Br_cmb_pol=Br_cmb_pol,
        Br_cmb_eq=Br_cmb_eq,
        Br_cmb_N_min=Br_cmb_N_min,
        u3_u1=u3_u1,
    )


def cmb_Br_fine_patch(s, u):
    """Evaluate exact fine-latitude (2001-pt) Northern CMB B_r negative-patch area and latitude bounds."""
    _, u_cmb = s.cmb_Br(u)
    sgn = 1.0 if u_cmb[0] >= 0.0 else -1.0
    lats = np.linspace(0.0, 90.0, 2001)
    xf = np.sin(np.deg2rad(lats))
    Br_fine = np.zeros_like(xf)
    for idx_l, lp in enumerate(s.l_pol):
        normP = np.sqrt((2 * lp + 1) / 2.0)
        Br_fine += np.sqrt(lp * (lp + 1.0)) * (sgn * u_cmb[idx_l]) * normP * eval_legendre(lp, xf)
    neg = Br_fine < 0.0
    if not np.any(neg):
        return 0.0, float(np.min(Br_fine)), None
    area_frac = float(np.trapezoid(neg.astype(float), xf))
    neg_lats = lats[neg]
    return area_frac, float(np.min(Br_fine)), (float(neg_lats[0]), float(neg_lats[-1]))


def integrate_N_shells(
    s,
    y0,
    ac_c,
    ac_f,
    Beq2_c,
    Beq2_f,
    shells,
    dOm_dr=None,
    dOm_dth=None,
    dt=2.0e-4,
    n_trans=8000,
    n_avg=3000,
    sample_every=30,
    rcmb_rp=0.5462,
    tol_steady=1e-5,
    return_state=False,
):
    """Crank-Nicolson / Adams-Bashforth-2 nonlinear integration with full Br/poloidal/toroidal diagnostics."""
    I = speye(s.Ntot, format="csc")
    lu = splu((I - 0.5 * dt * s.D_mat).tocsc())
    A_rhs = (I + 0.5 * dt * s.D_mat).tocsr()
    eval_N = s.make_fast_rhs(ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)

    y = y0.copy()
    N_prev = np.empty(s.Ntot)
    N_curr = np.empty(s.Ntot)
    eval_N(y, N_prev)
    y = lu.solve(A_rhs @ y + dt * N_prev)

    steady = False
    early_flips = 0
    prev_sgn = None
    idx_u1_cmb = (s.Nr - 1) * s.nm
    for step in range(1, n_trans):
        eval_N(y, N_curr)
        y_new = lu.solve(A_rhs @ y + dt * (1.5 * N_curr - 0.5 * N_prev))
        N_prev, N_curr = N_curr, N_prev
        if step % 100 == 0 and step <= 4000:
            sgn_now = 1 if y_new[idx_u1_cmb] >= 0 else -1
            if prev_sgn is not None and sgn_now != prev_sgn:
                early_flips += 1
            prev_sgn = sgn_now
        if step % 200 == 0 and step > 600:
            diff = np.linalg.norm(y_new - y) / (np.linalg.norm(y_new) + 1e-30) / dt
            if diff < tol_steady:
                y = y_new
                steady = True
                break
        y = y_new

    u_end, v_end = s.unpack(y)
    d2u = float(np.linalg.norm(np.diff(u_end, n=2, axis=1)) / (np.linalg.norm(u_end) + 1e-30))
    d2v = float(np.linalg.norm(np.diff(v_end, n=2, axis=1)) / (np.linalg.norm(v_end) + 1e-30))
    if d2u > 0.08 or d2v > 0.08:
        raise RuntimeError(f"Grid-scale sawtooth/CFL instability detected (d2u={d2u:.3f}, d2v={d2v:.3f}; reduce dt)")

    N = len(shells)
    if steady:
        sh, gl = measure_shell_observables(s, u_end, v_end, shells, rcmb_rp=rcmb_rp)
        u1s = np.array([x["u1"] for x in sh])
        brs = np.array([x["Br_N"] for x in sh])
        bps = np.array([x["Bphi_N"] for x in sh])
        E_tot = np.array([x["E_pol"] + x["E_tor"] for x in sh])
        corr_P = [float(np.sign(u1s[j] * u1s[j + 1])) for j in range(N - 1)]
        corr_Br = [float(np.sign(brs[j] * brs[j + 1])) for j in range(N - 1)]
        corr_T = [float(np.sign(bps[j] * bps[j + 1])) for j in range(N - 1)]
        ls, Rl_c, Rl_s = gl["ls"], gl["Rl_cmb"], gl["Rl_surf"]
        res = dict(
            steady=True,
            u1_mean=u1s,
            u1_rms=np.abs(u1s),
            br_rms=np.abs(brs),
            bp_rms=np.abs(bps),
            E_tot=E_tot,
            corr_P=corr_P,
            corr_Br=corr_Br,
            corr_T=corr_T,
            dip_c=float(gl["dip_cmb"]),
            dip_s=float(gl["dip_surf"]),
            P3_P1_c=float(gl["P3_P1_cmb"]),
            P3_P1_s=float(gl["P3_P1_surf"]),
            fdip_c=float(gl["fdip_cmb"]),
            fdip_s=float(gl["fdip_surf"]),
            l_pk_c=int(ls[np.argmax(Rl_c)]),
            l_pk_s=int(ls[np.argmax(Rl_s)]),
            inv_outer=gl["inv_outer"],
            inv_cmb=gl["inv_cmb"],
            Br_cmb_pol=gl["Br_cmb_pol"],
            Br_cmb_eq=gl["Br_cmb_eq"],
            Br_cmb_N_min=gl["Br_cmb_N_min"],
            u3_u1=gl["u3_u1"],
            osc_amp=0.0,
            osc_in=0.0,
            early_flips=early_flips,
        )
        if return_state:
            res["y"] = y
        return res

    u1_hist = [[] for _ in range(N)]
    br_hist = [[] for _ in range(N)]
    bp_hist = [[] for _ in range(N)]
    E_acc = np.zeros(N)
    Rl_cmb_acc = None
    inv_out_acc = inv_cmb_acc = bpol_acc = beq_acc = bmin_acc = 0.0
    u1c_hist = []
    u3c_hist = []
    n_samp = 0
    for step in range(n_avg):
        eval_N(y, N_curr)
        y = lu.solve(A_rhs @ y + dt * (1.5 * N_curr - 0.5 * N_prev))
        N_prev, N_curr = N_curr, N_prev
        if step % sample_every == 0:
            u_now, v_now = s.unpack(y)
            sh, gl = measure_shell_observables(s, u_now, v_now, shells, rcmb_rp=rcmb_rp)
            _, u_cmb_now = s.cmb_Br(u_now)
            u1c_hist.append(float(u_cmb_now[0]))
            u3c_hist.append(float(u_cmb_now[1]) if len(u_cmb_now) > 1 else 0.0)
            for j in range(N):
                u1_hist[j].append(sh[j]["u1"])
                br_hist[j].append(sh[j]["Br_N"])
                bp_hist[j].append(sh[j]["Bphi_N"])
                E_acc[j] += sh[j]["E_pol"] + sh[j]["E_tor"]
            Rl_cmb_acc = gl["Rl_cmb"].copy() if Rl_cmb_acc is None else Rl_cmb_acc + gl["Rl_cmb"]
            inv_out_acc += gl["inv_outer"]
            inv_cmb_acc += gl["inv_cmb"]
            bpol_acc += gl["Br_cmb_pol"]
            beq_acc += gl["Br_cmb_eq"]
            bmin_acc += gl["Br_cmb_N_min"]
            n_samp += 1

    u_fin, v_fin = s.unpack(y)
    d2u = float(np.linalg.norm(np.diff(u_fin, n=2, axis=1)) / (np.linalg.norm(u_fin) + 1e-30))
    d2v = float(np.linalg.norm(np.diff(v_fin, n=2, axis=1)) / (np.linalg.norm(v_fin) + 1e-30))
    if d2u > 0.08 or d2v > 0.08:
        raise RuntimeError(f"Grid-scale sawtooth/CFL instability detected (d2u={d2u:.3f}, d2v={d2v:.3f}; reduce dt)")

    u1_arr = np.array(u1_hist)
    br_arr = np.array(br_hist)
    bp_arr = np.array(bp_hist)
    u1c_arr = np.array(u1c_hist)
    u3c_arr = np.array(u3c_hist)
    u3_u1_corr = float(np.mean(u3c_arr * u1c_arr) / (np.mean(u1c_arr ** 2) + 1e-30))
    u1_rms = np.sqrt(np.mean(u1_arr ** 2, axis=1))
    br_rms = np.sqrt(np.mean(br_arr ** 2, axis=1))
    bp_rms = np.sqrt(np.mean(bp_arr ** 2, axis=1))
    corr_P = [
        float(np.mean(u1_arr[j] * u1_arr[j + 1]) / (u1_rms[j] * u1_rms[j + 1] + 1e-30))
        for j in range(N - 1)
    ]
    corr_Br = [
        float(np.mean(br_arr[j] * br_arr[j + 1]) / (br_rms[j] * br_rms[j + 1] + 1e-30))
        for j in range(N - 1)
    ]
    corr_T = [
        float(np.mean(bp_arr[j] * bp_arr[j + 1]) / (bp_rms[j] * bp_rms[j + 1] + 1e-30))
        for j in range(N - 1)
    ]
    Rl_c = Rl_cmb_acc / n_samp
    ls = s.l_pol
    Rl_s = Rl_c * (rcmb_rp ** (2 * ls + 4))
    osc_u = np.std(u1_arr, axis=1) / (u1_rms + 1e-30)
    osc_bp = np.std(bp_arr, axis=1) / (bp_rms + 1e-30)
    osc_all = float(max(np.max(osc_u), np.max(osc_bp)))
    osc_in = float(osc_u[0])
    res = dict(
        steady=(osc_all < 1e-2),
        u1_mean=np.mean(u1_arr, axis=1),
        u1_rms=u1_rms,
        br_rms=br_rms,
        bp_rms=bp_rms,
        E_tot=E_acc / n_samp,
        corr_P=corr_P,
        corr_Br=corr_Br,
        corr_T=corr_T,
        dip_c=float(np.sqrt(Rl_c[0])),
        dip_s=float(np.sqrt(Rl_s[0])),
        P3_P1_c=float(Rl_c[1] / (Rl_c[0] + 1e-30)),
        P3_P1_s=float(Rl_s[1] / (Rl_s[0] + 1e-30)),
        fdip_c=float(np.sqrt(Rl_c[0] / (np.sum(Rl_c[ls <= 12]) + 1e-30))),
        fdip_s=float(np.sqrt(Rl_s[0] / (np.sum(Rl_s[ls <= 12]) + 1e-30))),
        l_pk_c=int(ls[np.argmax(Rl_c)]),
        l_pk_s=int(ls[np.argmax(Rl_s)]),
        inv_outer=inv_out_acc / n_samp,
        inv_cmb=inv_cmb_acc / n_samp,
        Br_cmb_pol=bpol_acc / n_samp,
        Br_cmb_eq=beq_acc / n_samp,
        Br_cmb_N_min=bmin_acc / n_samp,
        u3_u1=u3_u1_corr,
        osc_amp=osc_all,
        osc_in=osc_in,
        early_flips=early_flips,
    )
    if return_state:
        res["y"] = y
    return res


def shell_energy_fractions(s, vec, shells):
    u, v = s.unpack(vec)
    Br, Bth, Bphi, _ = s.fields_grid(u, v)
    E2 = np.abs(Br) ** 2 + np.abs(Bth) ** 2 + np.abs(Bphi) ** 2
    w_all = (s.rc ** 2)[:, None] * s.w[None, :]
    Et = float(np.sum(E2 * w_all)) + 1e-30
    fracs = []
    for r1, r2 in shells:
        mr = (s.rc >= r1) & (s.rc <= r2)
        fracs.append(float(np.sum(E2[mr] * w_all[mr]) / Et))
    return fracs


def get_leading_modes(M, shifts, k=6):
    all_v, all_vec = [], []
    for sig in shifts:
        vals, vecs = eigs(M, k=k, sigma=sig, which="LM", tol=1e-9)
        for j, z in enumerate(vals):
            if all(abs(z - w) > 1e-3 for w in all_v):
                all_v.append(z)
                all_vec.append(vecs[:, j])
    order = np.argsort([z.real for z in all_v])[::-1]
    res = []
    for i in order:
        if all_v[i].imag >= -1e-4:
            res.append((all_v[i], all_vec[i]))
    return res


def make_analytic_dN(s, y_sat, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr=None, dOm_dth=None):
    """Exact analytical Frechet derivative dN/dy|_{y_sat} of the Lorentz-quenched nonlinear induction RHS."""
    Nr = s.Nr
    n_pol = s.n_pol
    nm = s.nm
    inv_dr = s.inv_dr
    inv_rc = s.inv_rc
    inv_rc2 = s.inv_rc2
    P_pol_sq = s.P_pol_sq
    Phi_pol = s.Phi_pol
    Phi_tor = s.Phi_tor
    Phi_pol_wT = s.Phi_pol_wT
    Phi_tor_wT = s.Phi_tor_wT
    P_tor_sq_wT = s.P_tor_sq_wT
    bc_top_fac = s.bc_top_fac
    has_om = dOm_dr is not None
    sint_dOm_dr = (s.sint[None, :] * dOm_dr) if has_om else None
    has_om_th = bool(has_om and dOm_dth is not None and np.any(dOm_dth))
    sint_dOm_dth = (s.sint[None, :] * dOm_dth) if has_om_th else None

    y2_0 = y_sat.reshape(Nr, nm)
    u0T, v0T = y2_0[:, :n_pol], y2_0[:, n_pol:]
    up0_f = np.empty((Nr + 1, n_pol))
    up0_f[0] = (2.0 * inv_dr) * u0T[0]
    up0_f[1:Nr] = (u0T[1:] - u0T[:-1]) * inv_dr
    up0_f[Nr] = bc_top_fac * u0T[-1]

    r2Br0 = u0T @ P_pol_sq
    rup0_f = up0_f @ Phi_pol
    rBphi0 = v0T @ Phi_tor
    rBth0 = -0.5 * (rup0_f[:-1] + rup0_f[1:])
    Br0 = r2Br0 * inv_rc2
    Bth0 = rBth0 * inv_rc
    Bphi0 = rBphi0 * inv_rc
    B2_0c = Br0 * Br0 + Bth0 * Bth0 + Bphi0 * Bphi0
    B2_0f = np.empty((Nr + 1, s.ntheta))
    B2_0f[0] = B2_0c[0]
    B2_0f[1:Nr] = 0.5 * (B2_0c[:-1] + B2_0c[1:])
    B2_0f[Nr] = B2_0c[-1]

    den_c = 1.0 + B2_0c / Beq2_c
    den_f = 1.0 + B2_0f / Beq2_f
    a0_sat_c = ac_c / den_c
    a0_sat_f = ac_f / den_f
    da_dB2_c = -(2.0 * ac_c / Beq2_c) / (den_c * den_c)
    da_dB2_f = -(2.0 * ac_f / Beq2_f) / (den_f * den_f)

    dup_f = np.empty((Nr + 1, n_pol))
    dBdot_f = np.empty((Nr + 1, s.ntheta))
    out_dN = np.empty((Nr, nm))

    def dN_analytic(dy):
        dy2 = dy.reshape(Nr, nm)
        duT, dvT = dy2[:, :n_pol], dy2[:, n_pol:]
        dup_f[0] = (2.0 * inv_dr) * duT[0]
        np.subtract(duT[1:], duT[:-1], out=dup_f[1:Nr])
        dup_f[1:Nr] *= inv_dr
        dup_f[Nr] = bc_top_fac * duT[-1]

        dr2Br = duT @ P_pol_sq
        drup_f = dup_f @ Phi_pol
        drBphi = dvT @ Phi_tor
        drBth = -0.5 * (drup_f[:-1] + drup_f[1:])

        dBdot_c = Br0 * (dr2Br * inv_rc2) + Bth0 * (drBth * inv_rc) + Bphi0 * (drBphi * inv_rc)
        dBdot_f[0] = dBdot_c[0]
        dBdot_f[1:Nr] = 0.5 * (dBdot_c[:-1] + dBdot_c[1:])
        dBdot_f[Nr] = dBdot_c[-1]

        da_c = da_dB2_c * dBdot_c
        da_f = da_dB2_f * dBdot_f

        np.matmul(a0_sat_c * drBphi + da_c * rBphi0, Phi_pol_wT, out=out_dN[:, :n_pol])
        dflux = (a0_sat_f * drup_f + da_f * rup0_f) @ Phi_tor_wT
        dv = out_dN[:, n_pol:]
        np.subtract(dflux[:-1], dflux[1:], out=dv)
        dv *= inv_dr
        dv += ((a0_sat_c * dr2Br + da_c * r2Br0) @ P_tor_sq_wT) * inv_rc2
        if has_om:
            if has_om_th:
                dv += (dr2Br * sint_dOm_dr + drBth * sint_dOm_dth) @ Phi_tor_wT
            else:
                dv += (dr2Br * sint_dOm_dr) @ Phi_tor_wT
        return out_dN.ravel().copy()

    return dN_analytic


def solve_steady_newton(s, y_guess, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr=None, dOm_dth=None, tol=1e-11):
    """GMRES-Newton solver for exact steady states D y + N(y) = 0 (preconditioned by D^{-1})."""
    eval_N = s.make_fast_rhs(ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)
    M_pre = LinearOperator((s.Ntot, s.Ntot), matvec=lambda v: -s.lu_negD.solve(v), dtype=float)
    y = y_guess.copy()
    N_y = np.empty(s.Ntot)
    for _ in range(12):
        eval_N(y, N_y)
        F = s.D_mat @ y + N_y
        rel = float(np.linalg.norm(F) / (np.linalg.norm(y) + 1e-30))
        if rel < tol:
            return y, rel
        dN = make_analytic_dN(s, y, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)
        J_op = LinearOperator((s.Ntot, s.Ntot), matvec=lambda v: s.D_mat @ v + dN(v), dtype=float)
        dy, info = gmres(J_op, -F, M=M_pre, rtol=1e-10, atol=1e-13, maxiter=200)
        if info != 0:
            raise RuntimeError(f"Newton GMRES failed with info={info}")
        y += dy
    eval_N(y, N_y)
    F = s.D_mat @ y + N_y
    return y, float(np.linalg.norm(F) / (np.linalg.norm(y) + 1e-30))


def compute_frechet_jacobian_eigs(s, y_sat, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth, shells):
    """
    Rightmost eigenvalues of the exact analytical Frechet Jacobian J(y_sat) of
    the nonlinear quenched dynamo PDE, via a 2nd-order L-stable IMEX-BDF2
    exponential propagator exp(J * T) (zero Crank-Nicolson high-k artifacts
    and ~100x smaller time-step error than IMEX-BDF1, matching exact shift-invert
    eigenvalues to <= 0.005).
    """
    dN_analytic = make_analytic_dN(s, y_sat, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)

    dt = 1.0e-4
    n_sub = 210  # T = 0.021 -> resolves |Im(lambda)| up to pi/T = 149
    T = n_sub * dt
    I = speye(s.Ntot, format="csc")
    lu1 = splu((I - dt * s.D_mat).tocsc())
    lu2 = splu((1.5 * I - dt * s.D_mat).tocsc())

    def expJT_matvec(dy0):
        dn_prev = dN_analytic(dy0)
        dy_curr = lu1.solve(dy0 + dt * dn_prev)
        dy_prev = dy0
        for _ in range(1, n_sub):
            dn_curr = dN_analytic(dy_curr)
            dy_next = lu2.solve(2.0 * dy_curr - 0.5 * dy_prev + dt * (2.0 * dn_curr - dn_prev))
            dy_prev, dy_curr, dn_prev = dy_curr, dy_next, dn_curr
        return dy_curr

    op = LinearOperator((s.Ntot, s.Ntot), matvec=expJT_matvec, dtype=float)
    mus, vecs = eigs(op, k=5, which="LM", tol=1e-5)
    lams = np.log(mus) / T
    order = np.argsort(lams.real)[::-1]
    out = []
    for i in order:
        if lams[i].imag >= -1e-3:
            fracs = shell_energy_fractions(s, vecs[:, i], shells)
            out.append((lams[i], fracs))
    return out[:3]


# ==============================================================================
# Top-Level Worker Functions (for fork ProcessPoolExecutor with 1 BLAS thread)
# ==============================================================================
_WORKER_CACHE = {}


def _get_solver(Nr, Lmax, parity="dipole"):
    key = (Nr, Lmax, parity)
    if key not in _WORKER_CACHE:
        _WORKER_CACHE[key] = SphericalDynamoSolver(Nr=Nr, Lmax=Lmax, parity=parity)
    return _WORKER_CACHE[key]


def _get_vilim_setup(Nr=120, Lmax=16):
    key = ("vilim", Nr, Lmax)
    if key not in _WORKER_CACHE:
        s = _get_solver(Nr, Lmax, "dipole")
        ang = columnar_ang(s.theta)
        shells = [(0.343, 0.61), (0.74, 0.95)]
        pc, pf = make_shell_masks(s.rc, s.rf, shells, w=0.014)
        p1_c, p2_c = pc[0][:, None] * ang[None, :], pc[1][:, None] * ang[None, :]
        p1_f, p2_f = pf[0][:, None] * ang[None, :], pf[1][:, None] * ang[None, :]
        ac1, _ = s.find_crit_steady(p1_c, p1_f)
        ac2, _ = s.find_crit_steady(p2_c, p2_f)
        _WORKER_CACHE[key] = (s, shells, p1_c, p2_c, p1_f, p2_f, ac1, ac2)
    return _WORKER_CACHE[key]


def _worker_mod1_nl_conv(task):
    a2_mult, Nr_t, Lm_t, dt_t = task
    st = _get_solver(Nr_t, Lm_t, "dipole")
    ang = columnar_ang(st.theta)
    sh = [(0.343, 0.61), (0.74, 0.95)]
    pc, pf = make_shell_masks(st.rc, st.rf, sh, w=0.014)
    p1_c, p2_c = pc[0][:, None] * ang[None, :], pc[1][:, None] * ang[None, :]
    p1_f, p2_f = pf[0][:, None] * ang[None, :], pf[1][:, None] * ang[None, :]
    ac1, _ = st.find_crit_steady(p1_c, p1_f)
    ac2, _ = st.find_crit_steady(p2_c, p2_f)
    dOm_dr, dOm_dth = build_vilim_peak_omega(st.rc, st.theta, C_om=120.0)
    y0 = make_init_state(st, sh, [+1, +1])
    res = integrate_N_shells(
        st, y0, 1.6 * ac1 * p1_c + a2_mult * ac2 * p2_c, 1.6 * ac1 * p1_f + a2_mult * ac2 * p2_f,
        np.ones((st.Nr, st.ntheta)), np.ones((st.Nr + 1, st.ntheta)), sh,
        dOm_dr=dOm_dr, dOm_dth=dOm_dth, dt=dt_t, n_trans=int(round(2.4 / dt_t)), rcmb_rp=0.75,
    )
    return (res["dip_s"], res["P3_P1_s"])


def _worker_mod2_thin(task):
    kind, val = task
    s = _get_solver(220, 30, "dipole")
    ang = columnar_ang(s.theta)
    if kind == "sweep":
        sq = _get_solver(220, 30, "quadrupole")
        d = val
        r_out = 0.95
        r_in = r_out - d
        rm = 0.5 * (r_in + r_out)
        w = min(0.008, 0.10 * d)
        pc = smooth_box(s.rc, r_in, r_out, w)[:, None] * ang[None, :]
        pf = smooth_box(s.rf, r_in, r_out, w)[:, None] * ang[None, :]
        ac_d, vec_d = s.find_crit_steady(pc, pf)
        ac_q, _ = sq.find_crit_steady(pc, pf)
        u_d, _ = s.unpack(vec_d)
        ls, Rl_c = s.cmb_lowes_spectrum(u_d)
        Rl_E = Rl_c * (0.5462 ** (2 * ls + 4))
        l_pk = int(ls[np.argmax(Rl_c)])
        fd_c = float(np.sqrt(Rl_c[0] / np.sum(Rl_c[ls <= 12])))
        fd_E = float(np.sqrt(Rl_E[0] / np.sum(Rl_E[ls <= 12])))
        return dict(d=d, rm=rm, ac_d=ac_d, ac_q=ac_q, l_pk=l_pk, fd_c=fd_c, fd_E=fd_E)
    rm = val
    d = 0.20 * rm
    w = min(0.008, 0.10 * d)
    pc = smooth_box(s.rc, rm - 0.5 * d, rm + 0.5 * d, w)[:, None] * ang[None, :]
    pf = smooth_box(s.rf, rm - 0.5 * d, rm + 0.5 * d, w)[:, None] * ang[None, :]
    ac_d, _ = s.find_crit_steady(pc, pf)
    return dict(rm=rm, d=d, ac_d=ac_d)


def _worker_mod3_unipolar(N):
    s = _get_solver(120, 16, "dipole")
    ang = columnar_ang(s.theta)
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))
    r_bot, r_top, ds = 0.35, 0.95, 0.045
    d_each = ((r_top - r_bot) - (N - 1) * ds) / N
    phi_c = (N * d_each) / (r_top - r_bot)
    shells = [(r_bot + j * (d_each + ds), r_bot + j * (d_each + ds) + d_each) for j in range(N)]
    pc, pf = make_shell_masks(s.rc, s.rf, shells, w=min(0.010, 0.15 * d_each))
    acs = [s.find_crit_steady(pc[j][:, None] * ang[None, :], pf[j][:, None] * ang[None, :])[0] for j in range(N)]
    pc_sum = sum(pc)[:, None] * ang[None, :]
    pf_sum = sum(pf)[:, None] * ang[None, :]
    ac_cpl, _ = s.find_crit_steady(pc_sum, pf_sum)
    y0 = make_init_state(s, shells, [+1] * N)
    res = integrate_N_shells(
        s, y0, 25.0 * pc_sum, 25.0 * pf_sum, Beq2_c, Beq2_f, shells, dt=1.5e-4, n_trans=10000, rcmb_rp=0.5462
    )
    return N, d_each, phi_c, acs, ac_cpl, res


def _worker_mod3_bipolar(N):
    sb = _get_solver(200, 22, "dipole")
    ang_b = columnar_ang(sb.theta)
    r_bot, r_top, ds = 0.35, 0.95, 0.045
    d_each = ((r_top - r_bot) - (N - 1) * ds) / N
    shells = [(r_bot + j * (d_each + ds), r_bot + j * (d_each + ds) + d_each) for j in range(N)]

    def bipolar_mask(r_arr, ra, rb):
        return ((r_arr >= ra) & (r_arr <= rb)).astype(float) * np.sin(2.0 * np.pi * (r_arr - ra) / (rb - ra))

    def find_crit_bipolar(pc_tot, pf_tot, N_loc):
        L_ind = sb.assemble_induction_matrix(pc_tot, pf_tot)
        shifts = [0.0, 0.0 + 15.0j, 0.0 + 35.0j, 0.0 + 65.0j]

        def f(a):
            M = sb.D_mat + a * L_ind
            return max(float(np.max(eigs(M, k=10, sigma=sig, which="LM", tol=1e-7)[0].real)) for sig in shifts)

        a = 15.0 if N_loc == 1 else (30.0 if N_loc == 2 else 45.0)
        assert f(a) < 0.0
        while True:
            a_next = a + 3.0
            if f(a_next) > 0.0:
                return brentq(f, a, a_next, xtol=1e-2)
            a = a_next

    bpc = [bipolar_mask(sb.rc, a, b)[:, None] * ang_b[None, :] for (a, b) in shells]
    bpf = [bipolar_mask(sb.rf, a, b)[:, None] * ang_b[None, :] for (a, b) in shells]
    ac_iso = [find_crit_bipolar(bpc[j], bpf[j], N) for j in range(N)]
    ac_cpl = find_crit_bipolar(sum(bpc), sum(bpf), N)
    return N, d_each, ac_iso, ac_cpl


def _worker_mod3_decouple(ds_val):
    sc = _get_solver(160, 18, "dipole")
    ang_c = columnar_ang(sc.theta)
    d = 0.14
    r_mid = 0.65
    shells = [(r_mid - 0.5 * ds_val - d, r_mid - 0.5 * ds_val), (r_mid + 0.5 * ds_val, r_mid + 0.5 * ds_val + d)]
    pc, pf = make_shell_masks(sc.rc, sc.rf, shells, w=min(0.008, 0.25 * ds_val))
    p1_c, p2_c = pc[0][:, None] * ang_c[None, :], pc[1][:, None] * ang_c[None, :]
    p1_f, p2_f = pf[0][:, None] * ang_c[None, :], pf[1][:, None] * ang_c[None, :]
    ac1, _ = sc.find_crit_steady(p1_c, p1_f)
    ac2, _ = sc.find_crit_steady(p2_c, p2_f)
    ac_cpl, _ = sc.find_crit_steady(p1_c + p2_c, p1_f + p2_f)
    M = sc.assemble_matrix(ac1 * p1_c + ac2 * p2_c, ac1 * p1_f + ac2 * p2_f)
    vals, vecs = eigs(M, k=8, sigma=5.0, which="LM", tol=1e-9)
    idx = np.argsort(vals.real)[::-1]
    vals, vecs = vals[idx], vecs[:, idx]
    ev_P = ev_A = np.nan
    for k in range(len(vals)):
        sh, _ = measure_shell_observables(sc, *sc.unpack(vecs[:, k].real), shells)
        if sh[0]["u1"] * sh[1]["u1"] > 0 and np.isnan(ev_P):
            ev_P = float(vals[k].real)
        elif sh[0]["u1"] * sh[1]["u1"] < 0 and np.isnan(ev_A):
            ev_A = float(vals[k].real)
    return ds_val, ac1, ac2, ac_cpl, ev_P, ev_A


def _worker_vilim_nl(task):
    a1_mult, a2_mult, Com, dt, n_trans, n_avg, sample_every, rcmb_rp, ic_amp = task
    s, shells, p1_c, p2_c, p1_f, p2_f, ac1, ac2 = _get_vilim_setup(120, 16)
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))
    dOm_dr, dOm_dth = build_vilim_peak_omega(s.rc, s.theta, C_om=float(Com)) if Com > 0 else (None, None)
    y0 = make_init_state(s, shells, [+1, +1], amp=ic_amp)
    need_patch = (Com == 150 and abs(a2_mult - 0.75) < 1e-6) or (Com == 120 and abs(a2_mult - 0.88) < 1e-6)
    need_state = need_patch or (Com == 120 and abs(a2_mult - 1.0) < 1e-6)
    res = integrate_N_shells(
        s, y0, a1_mult * ac1 * p1_c + a2_mult * ac2 * p2_c, a1_mult * ac1 * p1_f + a2_mult * ac2 * p2_f,
        Beq2_c, Beq2_f, shells, dOm_dr=dOm_dr, dOm_dth=dOm_dth,
        dt=dt, n_trans=n_trans, n_avg=n_avg, sample_every=sample_every, rcmb_rp=rcmb_rp,
        return_state=need_state,
    )
    if need_patch:
        u_st, _ = s.unpack(res.pop("y"))
        res["fine_patch"] = cmb_Br_fine_patch(s, u_st)
    return res


def _worker_lin_eigs(task):
    a1_mult, a2_mult, Com, shifts = task
    s, shells, p1_c, p2_c, p1_f, p2_f, ac1, ac2 = _get_vilim_setup(120, 16)
    dOm_dr, dOm_dth = build_vilim_peak_omega(s.rc, s.theta, C_om=float(Com)) if Com > 0 else (None, None)
    M = s.assemble_matrix(a1_mult * ac1 * p1_c + a2_mult * ac2 * p2_c, a1_mult * ac1 * p1_f + a2_mult * ac2 * p2_f, dOm_dr, dOm_dth)
    modes = get_leading_modes(M, shifts, k=6)
    return [(z, shell_energy_fractions(s, vec, shells)) for z, vec in modes[:3]]


def _worker_jacobian(task):
    Com, r2 = task
    s, shells, p1_c, p2_c, p1_f, p2_f, ac1, ac2 = _get_vilim_setup(120, 16)
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))
    dOr, dOt = build_vilim_peak_omega(s.rc, s.theta, C_om=float(Com))
    # Obtain steady state directly by integration (when well below Hopf) or Newton continuation from r2=0.75
    r2_seed = min(r2, 0.75) if Com == 120.0 else r2
    y_seed = make_init_state(s, shells, [+1, +1], amp=0.5)
    res_st = integrate_N_shells(
        s, y_seed, 1.6 * ac1 * p1_c + r2_seed * ac2 * p2_c, 1.6 * ac1 * p1_f + r2_seed * ac2 * p2_f,
        Beq2_c, Beq2_f, shells, dOr, dOt,
        dt=2.0e-4, n_trans=12000, n_avg=1000, rcmb_rp=0.75, tol_steady=1e-6, return_state=True,
    )
    assert res_st["steady"]
    y_sat = res_st["y"]
    # Polish / continue to exact machine-precision steady state via GMRES-Newton
    steps_r2 = [r2] if abs(r2 - r2_seed) < 1e-9 else list(np.linspace(r2_seed, r2, 3)[1:])
    for rk in steps_r2:
        ac_c = 1.6 * ac1 * p1_c + rk * ac2 * p2_c
        ac_f = 1.6 * ac1 * p1_f + rk * ac2 * p2_f
        y_sat, n_rel = solve_steady_newton(s, y_sat, ac_c, ac_f, Beq2_c, Beq2_f, dOr, dOt)
        assert n_rel < 1e-10
    ac_c = 1.6 * ac1 * p1_c + r2 * ac2 * p2_c
    ac_f = 1.6 * ac1 * p1_f + r2 * ac2 * p2_f

    # Validate analytical Frechet derivative dN_analytic against central finite differences on Com=120, r2=0.75
    fd_err = None
    if Com == 120.0 and abs(r2 - 0.75) < 1e-9:
        dN = make_analytic_dN(s, y_sat, ac_c, ac_f, Beq2_c, Beq2_f, dOr, dOt)
        eval_N = s.make_fast_rhs(ac_c, ac_f, Beq2_c, Beq2_f, dOr, dOt)
        rng = np.random.default_rng(12345)
        dy = rng.standard_normal(s.Ntot)
        dy /= np.linalg.norm(dy)
        h = 1e-6
        fp, fm = np.empty(s.Ntot), np.empty(s.Ntot)
        eval_N(y_sat + h * dy, fp)
        eval_N(y_sat - h * dy, fm)
        dN_ex = dN(dy)
        dN_fd = (fp - fm) / (2.0 * h)
        fd_err = float(np.linalg.norm(dN_ex - dN_fd) / np.linalg.norm(dN_ex))
        assert fd_err < 1e-9

    u_s, v_s = s.unpack(y_sat)
    Br_s, Bth_s, Bphi_s, _ = s.fields_grid(u_s, v_s)
    B2_s = Br_s ** 2 + Bth_s ** 2 + Bphi_s ** 2
    mr1 = (s.rc >= 0.343) & (s.rc <= 0.61)
    mr2 = (s.rc >= 0.74) & (s.rc <= 0.95)
    q1 = float(np.mean(1.0 / (1.0 + B2_s[mr1])))
    q2 = float(np.mean(1.0 / (1.0 + B2_s[mr2])))
    j_eigs = compute_frechet_jacobian_eigs(s, y_sat, ac_c, ac_f, Beq2_c, Beq2_f, dOr, dOt, shells)
    return q1, q2, j_eigs, fd_err


def _worker_mod6_run(task):
    shells, w_mask, a_vec, Com, rcmb_rp, T_trans = task
    s = _get_solver(160, 20, "dipole")
    ang = columnar_ang(s.theta)
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))
    pc, pf = make_shell_masks(s.rc, s.rf, shells, w=w_mask)
    N = len(shells)
    ac_c = sum(a_vec[j] * pc[j] for j in range(N))[:, None] * ang[None, :]
    ac_f = sum(a_vec[j] * pf[j] for j in range(N))[:, None] * ang[None, :]
    dOm_dr, dOm_dth = build_multilayer_shear(s.rc, s.theta, shells, [Com] * (N - 1)) if Com > 0 else (None, None)
    y0 = make_init_state(s, shells, [+1 if a > 0.0 else 0 for a in a_vec])
    # Respect explicit AB2 CFL limit on both alpha_max and |dOmega/dr|_max
    max_shear = float(np.max(np.abs(dOm_dr))) if dOm_dr is not None else 0.0
    dt = 5.0e-5 if (max(a_vec) > 45.0 or max_shear > 500.0) else 1.5e-4
    n_trans = int(round(T_trans / dt))
    n_avg = int(round(0.6 / dt))
    sample_every = max(1, int(round(0.006 / dt)))
    return integrate_N_shells(
        s, y0, ac_c, ac_f, Beq2_c, Beq2_f, shells, dOm_dr, dOm_dth,
        dt=dt, n_trans=n_trans, n_avg=n_avg, sample_every=sample_every, rcmb_rp=rcmb_rp,
    )


def _map_tasks(pool, fn, tasks):
    if pool is None:
        return [fn(t) for t in tasks]
    return list(pool.map(fn, tasks))


# ==============================================================================
# MODULE 1: Benchmarks & Numerical Convergence
# ==============================================================================
def verify_1_benchmarks(pool=None):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 1: Analytical Free-Decay, Roberts (1972) / Giesecke (2012) Benchmarks & Convergence")
    print("=" * 80)

    sd = _get_solver(160, 16, "dipole")
    sq = _get_solver(160, 16, "quadrupole")

    ev_d = np.sort(eigs(sd.D_mat, k=4, sigma=0.0, which="LM", tol=1e-11)[0].real)[::-1]
    ev_q = np.sort(eigs(sq.D_mat, k=4, sigma=0.0, which="LM", tol=1e-11)[0].real)[::-1]
    exact_d1 = -(np.pi ** 2)
    exact_q1 = -(4.4934094579 ** 2)
    exact_d2 = -(5.7634591969 ** 2)
    print(f"  Free-decay dipole  ev1 = {ev_d[0]:.5f} (exact -pi^2 = {exact_d1:.5f}), ev2 = {ev_d[1]:.5f} (exact {exact_d2:.5f})")
    print(f"  Free-decay quad    ev1 = {ev_q[0]:.5f} (exact {exact_q1:.5f})")
    assert abs(ev_d[0] - exact_d1) / abs(exact_d1) < 2e-4
    assert abs(ev_q[0] - exact_q1) / abs(exact_q1) < 2e-4
    assert abs(ev_d[1] - exact_d2) / abs(exact_d2) < 2e-4

    ac_c = np.cos(sd.theta)[None, :] * np.ones((sd.Nr, 1))
    ac_f = np.cos(sd.theta)[None, :] * np.ones((sd.Nr + 1, 1))
    a_dip, _ = sd.find_crit_steady(ac_c, ac_f)
    a_quad, _ = sq.find_crit_steady(ac_c, ac_f)
    print(f"  Roberts/Giesecke full-sphere: alpha_c(dip) = {a_dip:.5f} (ref 7.645), alpha_c(quad) = {a_quad:.5f} (ref 7.813)")
    assert abs(a_dip - 7.645) / 7.645 < 1e-3
    assert abs(a_quad - 7.813) / 7.813 < 1e-3

    def giesecke_rad(r):
        return (r >= 0.35).astype(float) * np.sin(2.0 * np.pi * (r - 0.35) / 0.65)

    gc = giesecke_rad(sd.rc)[:, None] * np.cos(sd.theta)[None, :]
    gf = giesecke_rad(sd.rf)[:, None] * np.cos(sd.theta)[None, :]
    L_gies = sd.assemble_induction_matrix(gc, gf)

    def f_gies(a):
        vals, _ = eigs(sd.D_mat + a * L_gies, k=8, sigma=1.0 + 3.0j, which="LM", tol=1e-9)
        return float(np.max(vals.real))

    a_gies = brentq(f_gies, 14.0, 20.0, xtol=1e-3)
    vals_g, _ = eigs(sd.D_mat + a_gies * L_gies, k=6, sigma=1.0 + 3.0j, which="LM", tol=1e-10)
    ev_g = vals_g[np.argmax(vals_g.real)]
    print(f"  Giesecke oscillatory shell (R_in=0.35): alpha_c = {a_gies:.4f}, omega = {abs(ev_g.imag):.4f} (ref ~16.9, oscillatory)")
    assert abs(a_gies - 16.9) / 16.9 < 1e-2 and abs(ev_g.imag) > 1.0

    ac_res = []
    for Nr_t, Lm_t in [(140, 20), (220, 30)]:
        st = _get_solver(Nr_t, Lm_t, "dipole")
        ang = columnar_ang(st.theta)
        pc = smooth_box(st.rc, 0.85, 0.95, 0.008)[:, None] * ang[None, :]
        pf = smooth_box(st.rf, 0.85, 0.95, 0.008)[:, None] * ang[None, :]
        ac_v, _ = st.find_crit_steady(pc, pf)
        ac_res.append(ac_v)
    rel_lin = abs(ac_res[1] - ac_res[0]) / ac_res[1]
    print(f"  Linear convergence (d=0.10): Nr=140/L=20 -> {ac_res[0]:.4f}, Nr=220/L=30 -> {ac_res[1]:.4f} (diff={100*rel_lin:.3f}%)")
    assert rel_lin < 2e-3

    nl_tasks = [
        (0.0, 120, 16, 2.0e-4),
        (0.0, 140, 18, 1.0e-4),
        (0.75, 120, 16, 2.0e-4),
        (0.75, 140, 18, 1.0e-4),
    ]
    nl_out = _map_tasks(pool, _worker_mod1_nl_conv, nl_tasks)
    for idx_pair, label in [(0, "a2=0"), (2, "a2=0.75*ac2")]:
        v0, v1 = nl_out[idx_pair], nl_out[idx_pair + 1]
        rel_nl = abs(v1[0] - v0[0]) / v1[0]
        print(
            f"  Nonlinear convergence (Com=120, {label:11s}): "
            f"(120,16,2e-4)->dip={v0[0]:.5f}, P3/P1={v0[1]:.4f}; "
            f"(140,18,1e-4)->dip={v1[0]:.5f}, P3/P1={v1[1]:.4f} (diff={100*rel_nl:.2f}%)"
        )
        assert rel_nl < 5e-3
    print(f"  [Module 1 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 2: Exact Planar Conducting-Slab Theorem & Thin-Shell Asymptotics
# ==============================================================================
def verify_2_thin_shells(pool=None):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 2: Exact Planar Conducting-Slab Theorem & Spherical Thin-Shell Asymptotics")
    print("=" * 80)

    y0 = brentq(lambda y: y * np.tan(y) - 1.0, 0.1, 1.4)
    C_slab = 2.0 * y0
    print(f"  Exact planar slab root: y0 = {y0:.8f}, C_slab = 2*y0 = {C_slab:.8f}")
    assert abs(C_slab - 1.72066718) < 1e-7

    ds_list = [0.60, 0.45, 0.30, 0.25, 0.20, 0.15, 0.10, 0.075, 0.05, 0.035]
    rms_list = [0.45, 0.60, 0.75, 0.85]
    tasks = [("sweep", d) for d in ds_list] + [("rad", rm) for rm in rms_list]
    out_all = _map_tasks(pool, _worker_mod2_thin, tasks)
    out_sweep = out_all[: len(ds_list)]
    out_rad = out_all[len(ds_list) :]

    print(f"  {'d/Rc':>6s} {'r_mid':>6s} {'sqrt(d/rm)':>10s} | {'ac_dip':>8s} {'ac_quad':>8s} {'ac_d*d':>7s} | {'l_pk_C':>6s} {'fdip_C':>7s} {'fdip_E':>7s}")
    x_fit, y_fit = [], []
    results = {}
    for row in out_sweep:
        d, rm = row["d"], row["rm"]
        ac_d, ac_q = row["ac_d"], row["ac_q"]
        l_pk, fd_c, fd_E = row["l_pk"], row["fd_c"], row["fd_E"]
        sr = np.sqrt(d / rm)
        if d <= 0.25:
            x_fit.append(sr)
            y_fit.append(ac_d * d)
        results[d] = row
        print(f"  {d:6.3f} {rm:6.3f} {sr:10.4f} | {ac_d:8.3f} {ac_q:8.3f} {ac_d*d:7.4f} | {l_pk:6d} {fd_c:7.4f} {fd_E:7.4f}")

    c1, c0 = np.polyfit(x_fit, y_fit, 1)
    intercept_err = abs(c0 - C_slab) / C_slab
    print(f"  Asymptotic fit (d<=0.25): alpha_c*d/eta = {c0:.4f} + {c1:.4f}*sqrt(d/r_mid)  (slab 2*y0={C_slab:.4f}, err={100*intercept_err:.2f}%)")
    assert intercept_err < 0.01
    assert results[0.60]["ac_d"] < results[0.60]["ac_q"]
    assert results[0.30]["ac_d"] < results[0.30]["ac_q"]
    assert results[0.25]["ac_q"] < results[0.25]["ac_d"]
    assert results[0.10]["ac_q"] < results[0.10]["ac_d"]
    assert results[0.05]["ac_q"] < results[0.05]["ac_d"]
    assert results[0.60]["l_pk"] == 1 and results[0.60]["fd_c"] > 0.90
    assert results[0.10]["l_pk"] >= 5 and results[0.10]["fd_c"] < 0.45
    assert results[0.035]["fd_c"] < 0.20 and results[0.035]["l_pk"] >= 7

    prods = {}
    print("  Radial-position test at fixed d/r_mid = 0.20 (deep conducting interior vs CMB vacuum proximity):")
    for row in out_rad:
        rm, d, ac_d = row["rm"], row["d"], row["ac_d"]
        prods[rm] = ac_d * d
        gap_cmb = 1.0 - (rm + 0.5 * d)
        print(f"    r_mid={rm:.2f}, d={d:.4f}, CMB gap={gap_cmb:.3f}: alpha_c={ac_d:7.3f}, alpha_c*d={ac_d*d:.4f}")
    deep_diff = abs(prods[0.60] - prods[0.45]) / prods[0.45]
    cmb_boost = (prods[0.85] - prods[0.45]) / prods[0.45]
    print(f"  Deep interior collapse (r_mid=0.45 vs 0.60): {100*deep_diff:.2f}%; CMB vacuum-BC penalty (r_mid=0.85): +{100*cmb_boost:.1f}%")
    assert deep_diff < 0.03 and cmb_boost > 0.15
    print(f"  [Module 2 PASSED in {time.time() - t0:.1f}s]\n")
    return c0, c1


# ==============================================================================
# MODULE 3: Collective Two-Scale Homogenization, Bipolar Shutdown & SSL Decoupling
# ==============================================================================
def verify_3_homogenization_and_decoupling(pool=None):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 3: Collective N-Shell Homogenization vs Bipolar Shutdown & SSL Decoupling")
    print("=" * 80)

    out_uni = _map_tasks(pool, _worker_mod3_unipolar, [1, 2, 3, 4, 5])
    phi_prods = []
    print("  [3a] Unipolar helicity (<alpha>_r != 0), N = 1..5 shells, ds = 0.045 (157 km in Earth), global alpha_0 = 25:")
    for N, d_each, phi_c, acs, ac_cpl, res in out_uni:
        phi_prods.append(phi_c * ac_cpl)
        n_indep = sum(1 for a in acs if 25.0 > a)
        print(
            f"    N={N} (d={d_each:.3f}={d_each*3480:3.0f}km, phi={phi_c:.3f}): ac_iso={[round(a,1) for a in acs]} "
            f"(indep={n_indep}/{N}) | ac_cpl={ac_cpl:5.2f}, phi*ac_cpl={phi_c*ac_cpl:5.2f} | "
            f"dip_c={res['dip_c']:.4f} fd_c={res['fdip_c']:.3f} l_pk={res['l_pk_c']}"
        )
        if N == 5:
            assert n_indep == 0
            assert ac_cpl < 13.0 and res["fdip_c"] > 0.90 and res["l_pk_c"] == 1
    assert (max(phi_prods) - min(phi_prods)) / np.mean(phi_prods) < 0.05

    print("\n  [3b] Zero-mean radially bipolar helicity (<alpha_j>_r = 0), N = 1..3 (NO collective rescue):")
    out_bip = _map_tasks(pool, _worker_mod3_bipolar, [1, 2, 3])
    for N, d_each, ac_iso, ac_cpl in out_bip:
        ratio = ac_cpl / min(ac_iso)
        print(f"    Bipolar N={N} (d={d_each:.3f}): ac_iso={[round(a,1) for a in ac_iso]}, ac_cpl={ac_cpl:.2f} (ac_cpl/min={ratio:.4f})")
        assert ratio > 0.90

    print("\n  [3c] SSL decoupling curve J(ds) = (ev_P - ev_A)/2 for two thin shells (d1=d2=0.14):")
    d = 0.14
    out_dec = _map_tasks(pool, _worker_mod3_decouple, [0.02, 0.04, 0.08, 0.12, 0.18, 0.26, 0.36])
    Js = []
    for ds_val, ac1, ac2, ac_cpl, ev_P, ev_A in out_dec:
        J = 0.5 * (ev_P - ev_A)
        Js.append(J)
        print(
            f"    ds={ds_val:5.3f} (ds/d={ds_val/d:4.2f}): ac1={ac1:5.2f}, ac2={ac2:5.2f}, ac_cpl={ac_cpl:5.2f} "
            f"(ratio={ac_cpl/min(ac1,ac2):.4f}) | ev_P={ev_P:+6.2f}, ev_A={ev_A:+6.2f}, J={J:5.2f}"
        )
    assert all(Js[i] > Js[i + 1] for i in range(len(Js) - 1))
    assert Js[0] > 12.0 and Js[-1] > 4.0
    print(f"  [Module 3 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 4: Pure-alpha^2 Locking, Shear vs Outer-Alpha Separation & Vilim B_r Audit
# ==============================================================================
def verify_4_pure_alpha2_and_shear_separation(pool=None):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 4: Pure-alpha^2 Dominance, Shear vs Outer-Alpha Separation & Vilim (2010) B_r Comparison")
    print("=" * 80)

    s, shells, p1_c, p2_c, p1_f, p2_f, ac1, ac2 = _get_vilim_setup(120, 16)
    ang = columnar_ang(s.theta)
    pc, pf = make_shell_masks(s.rc, s.rf, shells, w=0.014)
    print(f"  Two-shell geometry C1=[0.343,0.61], C2=[0.74,0.95]: ac1={ac1:.3f}, ac2={ac2:.3f}")

    # 4a. Pure alpha^2 (C_om=0): ferromagnetic locking & geometric r^0 vs (r1/r2)^3 polarity hierarchy
    print("\n  [4a] Pure alpha^2 (C_om=0) from physical-|B| antiparallel IC (+Beq1 inner, -Beq2 outer, mu1=mu2=1.6):")
    r_mid_ssl = 0.675
    m_in_c = (s.rc < r_mid_ssl)[:, None]
    m_in_f = (s.rf < r_mid_ssl)[:, None]
    final_signs = {}
    for b_ratio in [1.0, 1.5, 2.0, 4.0]:
        Beq2_c = np.where(m_in_c, b_ratio ** 2, 1.0) * np.ones((1, s.ntheta))
        Beq2_f = np.where(m_in_f, b_ratio ** 2, 1.0) * np.ones((1, s.ntheta))
        u_s = np.zeros((s.n_pol, s.Nr))
        v_s = np.zeros((s.n_tor, s.Nr))
        for (r1, r2), sgn, beq in zip(shells, [+1, -1], [b_ratio, 1.0]):
            mr = (s.rc >= r1) & (s.rc <= r2)
            prof = np.sin(np.pi * (s.rc[mr] - r1) / (r2 - r1))
            u_s[0, mr] = sgn * beq * (s.rc[mr] ** 2) * prof
            v_s[0, mr] = sgn * beq * s.rc[mr] * prof
        res = integrate_N_shells(
            s, s.pack(u_s, v_s), 1.6 * ac1 * p1_c + 1.6 * ac2 * p2_c, 1.6 * ac1 * p1_f + 1.6 * ac2 * p2_f,
            Beq2_c, Beq2_f, shells, dt=3.0e-4, n_trans=5500, rcmb_rp=0.5462,
        )
        winner = "OUTER (-,-)" if res["u1_mean"][0] < 0 else "INNER (+,+)"
        final_signs[b_ratio] = float(np.sign(res["u1_mean"][0]))
        print(
            f"    Beq1/Beq2={b_ratio:3.1f}: steady={res['steady']} corr_P={res['corr_P'][0]:+.2f} corr_Br={res['corr_Br'][0]:+.2f} "
            f"u1=({res['u1_mean'][0]:+.3f},{res['u1_mean'][1]:+.3f}) -> {winner}"
        )
        assert res["steady"] and res["corr_P"][0] > 0.99 and res["corr_Br"][0] > 0.99
    assert final_signs[1.0] < 0 and final_signs[1.5] > 0 and final_signs[2.0] > 0

    # 4b. Side-by-side separation of imposed shear (a2=0) vs weak outer alpha (a2=0.75*ac2) at dt=2.0e-4
    print("\n  [4b] Separating imposed shear (a2=0) from outer alpha (a2=0.75*ac2) across C_Omega (a1=1.6*ac1, R_CMB/R_M=0.75):")
    coms_4b = [0, 40, 80, 100, 120, 135, 150, 200]
    tasks_4b = []
    for Com in coms_4b:
        tasks_4b.append((1.6, 0.0, Com, 2.0e-4, 8000, 3000, 30, 0.75, 0.5))
        tasks_4b.append((1.6, 0.75, Com, 2.0e-4, 8000, 3000, 30, 0.75, 0.5))
    out_4b = _map_tasks(pool, _worker_vilim_nl, tasks_4b)

    res_ctrl = {}
    res_act = {}
    for idx_c, Com in enumerate(coms_4b):
        r0, r1 = out_4b[2 * idx_c], out_4b[2 * idx_c + 1]
        res_ctrl[Com], res_act[Com] = r0, r1
        for tag_a, r, ratio_ref in [("a2=0.00", r0, r0["dip_s"] / res_ctrl[0]["dip_s"]),
                                    ("a2=0.75", r1, r1["dip_s"] / r0["dip_s"])]:
            st = "STEADY" if r["steady"] else f"OSC({r['osc_amp']:.2f})"
            ref_lbl = "vs0" if tag_a == "a2=0.00" else "vs_a2=0"
            print(
                f"    Com={Com:3d} {tag_a} [{st:9s}] | cT={r['corr_T'][0]:+.2f} cP={r['corr_P'][0]:+.2f} cBr={r['corr_Br'][0]:+.2f} | "
                f"u3/u1={r['u3_u1']:+.3f} CMB(pol={r['Br_cmb_pol']:+.4f}, eq={r['Br_cmb_eq']:+.4f}, inv={100*r['inv_cmb']:4.1f}%) "
                f"C2inv={100*r['inv_outer']:4.1f}% | dip={r['dip_s']:.5f} ({ref_lbl}=x{ratio_ref:.2f}) P3/P1={r['P3_P1_s']:.4f} fdC={r['fdip_c']:.3f}"
            )

    for Com in [40, 80, 100, 120, 135, 150]:
        assert res_ctrl[Com]["steady"] and res_ctrl[Com]["corr_T"][0] < -0.99
        assert res_ctrl[Com]["corr_P"][0] > 0.99 and res_ctrl[Com]["corr_Br"][0] > 0.99
    for Com in [80, 100, 120]:
        assert res_act[Com]["steady"]
        assert res_act[Com]["corr_P"][0] > 0.99 and res_act[Com]["corr_Br"][0] > 0.99
        assert res_act[Com]["inv_cmb"] == 0.0 and res_act[Com]["inv_outer"] == 0.0
        assert res_act[Com]["u3_u1"] < -0.15
        assert res_act[Com]["dip_s"] < 0.40 * res_ctrl[Com]["dip_s"]
        assert res_act[Com]["P3_P1_s"] > 25.0 * res_ctrl[Com]["P3_P1_s"]
    assert res_act[120]["dip_s"] < 0.25 * res_ctrl[120]["dip_s"]
    area150, min150, lats150 = res_act[150]["fine_patch"]
    print(
        f"    Fine-grid CMB B_r patch at Com=150, a2=0.75: area={100*area150:.2f}%, "
        f"min_Br={min150:+.5f}, lat=[{lats150[0]:.1f}°, {lats150[1]:.1f}°] (mid-high lat, NOT equator)"
    )
    assert lats150[0] > 45.0 and lats150[1] < 60.0

    # 4c. Outside-tangent-cylinder outer alpha_2 diagnostic (Vilim Sec. 3.2: r*sin(theta) > 0.74)
    # Run directly at high angular/radial resolution (160, 24, dt=1e-4) to resolve sharp TC edge accurately.
    print("\n  [4c] Outside-tangent-cylinder outer alpha_2 diagnostic (r*sin(theta) > 0.74, Com=120, Nr=160, Lmax=24):")
    s_tc = _get_solver(160, 24, "dipole")
    ang_tc = columnar_ang(s_tc.theta)
    pc_tc, pf_tc = make_shell_masks(s_tc.rc, s_tc.rf, shells, w=0.012)
    p1c_tc = pc_tc[0][:, None] * ang_tc[None, :]
    p1f_tc = pf_tc[0][:, None] * ang_tc[None, :]
    ac1_tc, _ = s_tc.find_crit_steady(p1c_tc, p1f_tc)
    Beq2_c = np.ones((s_tc.Nr, s_tc.ntheta))
    Beq2_f = np.ones((s_tc.Nr + 1, s_tc.ntheta))
    y0_tc = make_init_state(s_tc, shells, [+1, +1])
    R_c = s_tc.rc[:, None]
    R_f = s_tc.rf[:, None]
    TH = s_tc.theta[None, :]
    tc_c = 0.5 * (1.0 + np.tanh((R_c * np.sin(TH) - 0.74) / 0.04))
    tc_f = 0.5 * (1.0 + np.tanh((R_f * np.sin(TH) - 0.74) / 0.04))
    p2c_tc = pc_tc[1][:, None] * ang_tc[None, :] * tc_c
    p2f_tc = pf_tc[1][:, None] * ang_tc[None, :] * tc_f
    mx_tc = np.max(np.abs(p2c_tc))
    p2c_tc /= mx_tc
    p2f_tc /= mx_tc
    ac2_tc, _ = s_tc.find_crit_steady(p2c_tc, p2f_tc)
    dOm_dr120, dOm_dth120 = build_vilim_peak_omega(s_tc.rc, s_tc.theta, C_om=120.0)
    r_tc75 = integrate_N_shells(
        s_tc, y0_tc, 1.6 * ac1_tc * p1c_tc + 0.75 * ac2_tc * p2c_tc, 1.6 * ac1_tc * p1f_tc + 0.75 * ac2_tc * p2f_tc,
        Beq2_c, Beq2_f, shells, dOm_dr=dOm_dr120, dOm_dth=dOm_dth120, dt=1.0e-4, n_trans=16000, n_avg=4000,
        rcmb_rp=0.75, return_state=True,
    )
    u_tc_st, _ = s_tc.unpack(r_tc75.pop("y"))
    area_tc, min_tc, _ = cmb_Br_fine_patch(s_tc, u_tc_st)
    _, u_cmb_tc = s_tc.cmb_Br(u_tc_st)
    sgn_tc = 1.0 if u_cmb_tc[0] >= 0.0 else -1.0
    # Exact equatorial derivative dB_r / d(cos theta)|_{0^+} on 2001-pt fine grid
    dBr_dx_eq = sum(
        np.sqrt(lp * (lp + 1.0)) * (sgn_tc * u_cmb_tc[idx_l]) * np.sqrt((2 * lp + 1) / 2.0)
        * (lp * eval_legendre(lp - 1, 0.0))
        for idx_l, lp in enumerate(s_tc.l_pol)
    )
    print(
        f"    Outside-TC a2=0.75*ac2_tc (ac2_tc={ac2_tc:.2f}) [{'STEADY' if r_tc75['steady'] else 'OSC':6s}]: "
        f"u3/u1={r_tc75['u3_u1']:+.3f} (Vilim sign > 0!) | CMB(pol={r_tc75['Br_cmb_pol']:+.4f}, eq={r_tc75['Br_cmb_eq']:+.4f}, "
        f"dBr/dx(0+)={dBr_dx_eq:+.4f}, fine_inv={100*area_tc:4.1f}%) | "
        f"dip={r_tc75['dip_s']:.5f} (vs_a2=0=x{r_tc75['dip_s']/res_ctrl[120]['dip_s']:.2f}) P3/P1={r_tc75['P3_P1_s']:.4f}"
    )
    assert r_tc75["steady"] and r_tc75["u3_u1"] > 0.10 and area_tc == 0.0 and dBr_dx_eq > 0.0
    assert r_tc75["Br_cmb_pol"] > 3.0 * r_tc75["Br_cmb_eq"]
    print(f"  [Module 4 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 5: Full Linear Spectrum, Nonlinear Quenched Stabilization & Hopf Transition
# ==============================================================================
def verify_5_spectrum_jacobian_and_vigor_sweep(pool=None):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 5: Full Operator Spectrum, Quenched Stabilization, Frechet Jacobian Hopf & Vigor Sweep")
    print("=" * 80)

    _, _, _, _, _, _, ac1, ac2 = _get_vilim_setup(120, 16)

    # 5a. Marginal driving (a1=ac1, a2=ac2) linear spectrum
    print(f"  [5a] Full linear spectrum at marginal driving (a1={ac1:.2f}, a2={ac2:.2f}):")
    coms_5a = [0.0, 2.0, 2.4, 2.6, 4.0, 14.0, 16.0, 20.0, 40.0, 45.0, 60.0, 120.0, 140.0]
    tasks_5a = [
        (1.0, 1.0, Com, [8.0, -2.5, -2.5 + 1.5j] if Com < 15 else [5.0, 3.0 + 12.0j, 6.0 + 30.0j, 15.0 + 65.0j])
        for Com in coms_5a
    ]
    out_5a = _map_tasks(pool, _worker_lin_eigs, tasks_5a)
    marg_top = dict(zip(coms_5a, out_5a))
    for Com in coms_5a:
        parts = [f"({z.real:+6.2f}{z.imag:+6.2f}i E=[{fr[0]:.2f},{fr[1]:.2f}])" for z, fr in marg_top[Com]]
        print(f"    Com={Com:5.1f}: " + "  ".join(parts))

    assert abs(marg_top[0.0][0][0].imag) < 1e-6 and marg_top[0.0][1][0].real < 0 and marg_top[0.0][2][0].real < 0
    assert abs(marg_top[2.4][1][0].imag) < 1e-6 and abs(marg_top[2.4][2][0].imag) < 1e-6
    assert abs(marg_top[2.6][1][0].imag) > 0.1 and marg_top[2.6][1][0].real < 0
    assert abs(marg_top[20.0][0][0].imag) < 1e-6 and abs(marg_top[20.0][0][0].real - 3.55) < 0.05
    assert marg_top[14.0][1][0].real < 0 and marg_top[16.0][1][0].real > 0
    assert abs(marg_top[40.0][0][0].imag) < 1e-6
    assert abs(marg_top[45.0][0][0].imag) > 20.0 and abs(marg_top[45.0][1][0].imag) < 1e-6
    assert abs(marg_top[140.0][1][0].imag) < 1e-6 and marg_top[140.0][1][0].real > 0

    # 5b. Vilim-case driving linear spectrum + Com=120 a2-sweep linear spectrum
    print(f"\n  [5b] Full linear spectrum at Vilim-case driving (a1=1.6*ac1, a2=0.75*ac2) vs C_Omega:")
    coms_5b = [0.0, 60.0, 62.0, 64.0, 80.0, 100.0, 120.0, 135.0, 150.0, 200.0]
    shifts_5b = [45.0, 20.0, 33.0 + 15.0j, 33.0 + 40.0j, 0.0 + 50.0j]
    r2s_5b2 = [0.0, 0.75, 0.85, 1.0, 1.3, 1.6, 2.0, 2.5]
    shifts_5b2 = [33.0 + 29.0j, 15.0, 10.0 + 55.0j, 90.0 + 80.0j, 180.0 + 80.0j, 260.0 + 75.0j]
    tasks_5b_all = [(1.6, 0.75, Com, shifts_5b) for Com in coms_5b] + [(1.6, r2, 120.0, shifts_5b2) for r2 in r2s_5b2]
    out_5b_all = _map_tasks(pool, _worker_lin_eigs, tasks_5b_all)
    vil_lin = dict(zip(coms_5b, out_5b_all[: len(coms_5b)]))
    a2_lin = dict(zip(r2s_5b2, out_5b_all[len(coms_5b) :]))

    for Com in coms_5b:
        parts = [f"({z.real:+6.2f}{z.imag:+6.2f}i E=[{fr[0]:.2f},{fr[1]:.2f}])" for z, fr in vil_lin[Com]]
        print(f"    Com={Com:5.1f}: " + "  ".join(parts))

    assert abs(vil_lin[62.0][0][0].imag) < 1e-6 and abs(vil_lin[62.0][1][0].imag) < 1e-6
    assert abs(vil_lin[64.0][0][0].imag) > 1.0
    for Com in [80.0, 100.0, 120.0, 135.0, 150.0]:
        z0, fr0 = vil_lin[Com][0]
        assert z0.real > 30.0 and abs(z0.imag) > 10.0 and fr0[0] > 0.85

    print("\n  [5b-ii] Linear spectrum at Com=120, a1=1.6*ac1 vs a2/ac2 (inner vs outer alpha^2-Omega waves):")
    for r2 in r2s_5b2:
        parts = [f"({z.real:+6.2f}{z.imag:+6.2f}i E=[{fr[0]:.2f},{fr[1]:.2f}])" for z, fr in a2_lin[r2]]
        print(f"    a2/ac2={r2:4.2f}: " + "  ".join(parts))
    assert abs(a2_lin[0.0][0][0].real - 32.76) < 0.2 and abs(a2_lin[0.0][0][0].imag - 29.12) < 0.2
    assert a2_lin[1.3][0][1][1] > 0.75

    # 5c. Small-IC trajectories + exact analytical Frechet Jacobian J(B_sat) via 2nd-order L-stable IMEX-BDF2
    print("\n  [5c] Nonlinear Lorentz-quenched stabilization, small-IC trajectories & exact Frechet Jacobian J(B_sat):")
    coms_sic = [80.0, 120.0, 150.0]
    tasks_sic = [(1.6, 0.75, Com, 1.5e-4, 14000, 3000, 30, 0.75, 1e-4) for Com in coms_sic]
    out_sic = _map_tasks(pool, _worker_vilim_nl, tasks_sic)
    for Com, rs in zip(coms_sic, out_sic):
        tag = "STEADY" if rs["steady"] else f"OSC({rs['osc_in']:.2f})"
        print(
            f"    Small-IC (amp=1e-4) Com={Com:5.1f}, a2=0.75: [{tag:9s}] early_flips={rs['early_flips']:d}, "
            f"dip={rs['dip_s']:.5f}, P3/P1={rs['P3_P1_s']:.4f}"
        )
        if Com <= 120.0:
            assert rs["steady"] and rs["early_flips"] >= 1
        else:
            assert not rs["steady"]

    jac_pts = [
        (80.0, 0.75),
        (120.0, 0.70),
        (120.0, 0.75),
        (120.0, 0.80),
        (120.0, 0.88),
        (120.0, 0.90),
        (150.0, 0.75),
    ]
    out_jac = _map_tasks(pool, _worker_jacobian, jac_pts)
    jac_data = {}
    for (Com, r2), (q1, q2, j_eigs, fd_err) in zip(jac_pts, out_jac):
        jac_data[(Com, r2)] = j_eigs
        s_j = "  ".join(f"({z.real:+6.2f}{z.imag:+6.2f}i E=[{fr[0]:.2f},{fr[1]:.2f}])" for z, fr in j_eigs[:2])
        fd_str = f" [FD rel err={fd_err:.2e}]" if fd_err is not None else ""
        print(f"    Jacobian J(B_sat) Com={Com:5.1f} a2/ac2={r2:4.2f} (<q>=[{q1:.2f},{q2:.2f}]): {s_j}{fd_str}")
        assert j_eigs[0][1][1] > 0.50
        if r2 <= 0.80:
            assert j_eigs[0][0].real < -3.0

    re88 = jac_data[(120.0, 0.88)][0][0].real
    re90 = jac_data[(120.0, 0.90)][0][0].real
    im88 = jac_data[(120.0, 0.88)][0][0].imag
    im90 = jac_data[(120.0, 0.90)][0][0].imag
    assert re88 < -0.2 and re90 > 0.5
    r2_hopf_exact = 0.88 + 0.02 * (-re88 / (re90 - re88))
    om_hopf_exact = im88 + (im90 - im88) * (-re88 / (re90 - re88))
    print(f"    Exact Frechet Jacobian nonlinear Hopf onset at Com=120: a2_H / ac2 = {r2_hopf_exact:.3f} (omega_H = {om_hopf_exact:.1f})")
    assert 0.882 < r2_hopf_exact < 0.892

    # 5d. Converged (dt=2.0e-4) nonlinear outer-shell vigor sweep a2/ac2 = 0.0 -> 2.5 at Com=120
    print("\n  [5d] Nonlinear outer-shell vigor transition (a1=1.6*ac1, Com=120, dt=2.0e-4, Earth Rc/Rp=0.5462):")
    r2s_5d = [0.0, 0.4, 0.7, 0.75, 0.88, 0.90, 1.0, 1.3, 1.6, 2.0, 2.5]
    tasks_5d = [
        (
            1.6,
            r2,
            120.0,
            2.0e-4,
            72000 if r2 == 0.88 else (24000 if r2 == 0.90 else 7500),
            3500,
            25,
            0.5462,
            0.5,
        )
        for r2 in r2s_5d
    ]
    out_5d = _map_tasks(pool, _worker_vilim_nl, tasks_5d)
    sweep = dict(zip(r2s_5d, out_5d))
    for r2 in r2s_5d:
        res = sweep[r2]
        tag = "STEADY" if res["steady"] else f"OSC({res['osc_in']:.2f})"
        print(
            f"    a2/ac2={r2:4.2f} [{tag:9s}] | cT={res['corr_T'][0]:+.3f} cP={res['corr_P'][0]:+.3f} cBr={res['corr_Br'][0]:+.3f} | "
            f"u3/u1={res['u3_u1']:+.3f} invCMB={100*res['inv_cmb']:4.1f}% | "
            f"u1=({res['u1_rms'][0]:.3f},{res['u1_rms'][1]:.3f}) bp=({res['bp_rms'][0]:.3f},{res['bp_rms'][1]:.3f}) | "
            f"dipE={res['dip_s']:.5f} P3/P1E={res['P3_P1_s']:.4f} fdC={res['fdip_c']:.3f}"
        )
    area88, min88, lats88 = sweep[0.88]["fine_patch"]
    print(
        f"    Fine-grid CMB B_r patch at Com=120, a2=0.88: area={100*area88:.2f}%, "
        f"min_Br={min88:+.5f}, lat=[{lats88[0]:.1f}°, {lats88[1]:.1f}°] (mid-high lat, NOT equator)"
    )
    assert lats88[0] > 40.0 and lats88[1] < 65.0
    # Reverse-continuation supercriticality check: restart r2=0.85 directly from r2=1.00 oscillatory state
    s_rev, shells_rev, p1c_rev, p2c_rev, p1f_rev, p2f_rev, ac1_rev, ac2_rev = _get_vilim_setup(120, 16)
    dOr_rev, dOt_rev = build_vilim_peak_omega(s_rev.rc, s_rev.theta, C_om=120.0)
    r_rev = integrate_N_shells(
        s_rev, sweep[1.0].pop("y"), 1.6 * ac1_rev * p1c_rev + 0.85 * ac2_rev * p2c_rev,
        1.6 * ac1_rev * p1f_rev + 0.85 * ac2_rev * p2f_rev,
        np.ones((s_rev.Nr, s_rev.ntheta)), np.ones((s_rev.Nr + 1, s_rev.ntheta)),
        shells_rev, dOm_dr=dOr_rev, dOm_dth=dOt_rev, dt=2.0e-4, n_trans=25000, n_avg=2000, sample_every=25, rcmb_rp=0.5462,
    )
    print(
        f"    Reverse-continuation check (a2/ac2=1.00 OSC -> 0.85): [{'STEADY' if r_rev['steady'] else 'OSC':6s}] "
        f"cT={r_rev['corr_T'][0]:+.3f}, dipE={r_rev['dip_s']:.5f} (no subcritical hysteresis => supercritical Hopf)"
    )
    assert r_rev["steady"] and r_rev["corr_T"][0] < -0.999
    assert sweep[0.0]["steady"] and sweep[0.0]["corr_T"][0] < -0.99
    assert sweep[0.7]["steady"] and sweep[0.7]["dip_s"] < 0.30 * sweep[0.0]["dip_s"]
    assert sweep[0.88]["steady"] and sweep[0.88]["corr_T"][0] < -0.999 and sweep[0.88]["dip_s"] < 0.20 * sweep[0.0]["dip_s"]
    assert not sweep[0.90]["steady"]
    assert (not sweep[1.3]["steady"]) and sweep[1.3]["fdip_c"] < 0.45
    assert sweep[2.5]["u1_rms"][1] > 2.5 * sweep[2.5]["u1_rms"][0]
    assert sweep[2.5]["corr_T"][0] > 0.30
    assert sweep[2.5]["dip_s"] > 8.0 * sweep[0.7]["dip_s"]
    print(f"  [Module 5 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 6: Multi-Shell (N = 2..4) Shear Disruption & Jacobson (2017) Archetypes
# ==============================================================================
def verify_6_multishell_and_jacobson(pool=None):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 6: N = 2..4 Shear Disruption & Jacobson et al. (2017) Archetypes (with Passive-Outer Controls)")
    print("=" * 80)

    s = _get_solver(160, 20, "dipole")
    ang = columnar_ang(s.theta)

    r_bot, r_top, ds = 0.35, 0.95, 0.045
    tasks_6a = []
    meta_6a = []
    for N in [2, 3, 4]:
        d_each = ((r_top - r_bot) - (N - 1) * ds) / N
        shells = [(r_bot + j * (d_each + ds), r_bot + j * (d_each + ds) + d_each) for j in range(N)]
        w_m = min(0.010, 0.15 * d_each)
        pc, pf = make_shell_masks(s.rc, s.rf, shells, w=w_m)
        acs = [s.find_crit_steady(pc[j][:, None] * ang[None, :], pf[j][:, None] * ang[None, :])[0] for j in range(N)]
        a_all = [1.5 * a for a in acs]
        a_pass = [1.5 * acs[0]] + [0.0] * (N - 1)
        tasks_6a.append((shells, w_m, a_all, 0.0, 0.5462, 1.2))
        tasks_6a.append((shells, w_m, a_pass, 90.0, 0.5462, 3.0 if N == 4 else 1.2))
        tasks_6a.append((shells, w_m, a_all, 90.0, 0.5462, 1.2))
        meta_6a.append(N)

    archetypes = [
        ("Earth E-0 (4 shells, 0% mix)", [(0.20, 0.50), (0.55, 0.67), (0.71, 0.82), (0.86, 0.94)], 0.5462, 3480.0),
        ("Earth E-2.5 (2 shells, 2.5% mix)", [(0.35, 0.80), (0.85, 0.94)], 0.5462, 3480.0),
        ("Venus V-5 (3 shells, 5% mix)", [(0.20, 0.72), (0.77, 0.85), (0.89, 0.95)], 0.5100, 3087.0),
    ]
    tasks_6b = []
    meta_6b = []
    for name, shells, rcmb_rp, Rc_km in archetypes:
        N = len(shells)
        pc, pf = make_shell_masks(s.rc, s.rf, shells, w=0.009)
        acs = [s.find_crit_steady(pc[j][:, None] * ang[None, :], pf[j][:, None] * ang[None, :])[0] for j in range(N)]
        d_arr = np.array([b - a for (a, b) in shells])
        idx_max = int(np.argmax(d_arr))
        a_CA = (1.6 * acs[idx_max] / (d_arr[idx_max] ** 0.18)) * (d_arr ** 0.18)
        a_pass = np.zeros(N)
        a_pass[0] = a_CA[0]
        a_top = a_CA.copy()
        a_top[-1] = 1.8 * acs[-1]
        cases = [
            ("CA06 (Com=0)", list(a_CA), 0.0),
            ("Pass-out (Com=110)", list(a_pass), 110.0),
            ("CA06 (Com=110)", list(a_CA), 110.0),
            ("Vigorous outer (Com=110)", list(a_top), 110.0),
        ]
        for _, a_vec, Com in cases:
            tasks_6b.append((shells, 0.009, a_vec, Com, rcmb_rp, 1.2))
        meta_6b.append((name, shells, Rc_km, acs, cases))

    all_out = _map_tasks(pool, _worker_mod6_run, tasks_6a + tasks_6b)
    out_6a = all_out[: len(tasks_6a)]
    out_6b = all_out[len(tasks_6a) :]

    print("  [6a] Equal-partition N = 2, 3, 4 shells: pure alpha^2 vs passive-outer shear vs all-active shear (Com=90):")
    for idx_n, N in enumerate(meta_6a):
        r0, r_pass, r90 = out_6a[3 * idx_n : 3 * idx_n + 3]
        for label, r in [("All-act Com= 0", r0), ("Pass-out Com=90", r_pass), ("All-act Com=90", r90)]:
            st = "STEADY" if r["steady"] else "OSC   "
            print(
                f"    N={N} {label:15s} [{st}]: cT={[round(x,2) for x in r['corr_T']]} cP={[round(x,2) for x in r['corr_P']]} | "
                f"dip_c={r['dip_c']:.4f} fd_c={r['fdip_c']:.3f} fd_E={r['fdip_s']:.3f} l_pk={r['l_pk_c']}"
            )
        assert r0["steady"] and r0["fdip_c"] > 0.90 and r0["l_pk_c"] == 1
        assert r_pass["fdip_c"] > (0.92 if N <= 3 else 0.70) and r_pass["l_pk_c"] == 1
        assert r90["dip_c"] < 0.30 * r0["dip_c"] and r90["fdip_c"] < 0.50 and r90["l_pk_c"] >= 3

    print("\n  [6b] Jacobson et al. (2017) Core Archetypes (with Passive-Outer Sheared Controls at Com=110):")
    cursor = 0
    for name, shells, Rc_km, acs, cases in meta_6b:
        N = len(shells)
        print(f"    {name}: d(km)={[round((b-a)*Rc_km) for (a,b) in shells]}, ac_iso={[round(a,1) for a in acs]}")
        runs = {}
        for sname, a_vec, _ in cases:
            r = out_6b[cursor]
            cursor += 1
            runs[sname] = r
            st = "STEADY" if r["steady"] else "OSC   "
            r_str = [round(float(a_vec[j] / acs[j]), 2) for j in range(N)]
            print(
                f"      {sname:24s} a/ac={str(r_str):26s} [{st}] | "
                f"cT={[round(x,2) for x in r['corr_T']]} cP={[round(x,2) for x in r['corr_P']]} | "
                f"dip_s={r['dip_s']:.5f} fd_c={r['fdip_c']:.3f} fd_s={r['fdip_s']:.3f} l_pk={r['l_pk_c']}"
            )
        if name.startswith("Earth E-0"):
            assert runs["Pass-out (Com=110)"]["steady"] and runs["Pass-out (Com=110)"]["fdip_c"] > 0.98
            assert (not runs["CA06 (Com=110)"]["steady"]) and runs["CA06 (Com=110)"]["dip_s"] < 0.75 * runs["Pass-out (Com=110)"]["dip_s"]
            assert (not runs["Vigorous outer (Com=110)"]["steady"]) and runs["Vigorous outer (Com=110)"]["fdip_c"] < 0.20 and runs["Vigorous outer (Com=110)"]["l_pk_c"] >= 5
        if name.startswith("Earth E-2.5"):
            assert runs["Pass-out (Com=110)"]["steady"] and runs["Pass-out (Com=110)"]["corr_T"][0] < -0.99
            assert runs["CA06 (Com=110)"]["steady"] and runs["CA06 (Com=110)"]["corr_T"][0] < -0.99 and runs["CA06 (Com=110)"]["corr_P"][0] > 0.99
            assert (not runs["Vigorous outer (Com=110)"]["steady"]) and runs["Vigorous outer (Com=110)"]["fdip_c"] < 0.75
        if name.startswith("Venus V-5"):
            assert runs["Pass-out (Com=110)"]["steady"] and runs["Pass-out (Com=110)"]["corr_T"][0] > 0.99 and runs["Pass-out (Com=110)"]["corr_T"][1] < -0.99
            assert runs["CA06 (Com=110)"]["steady"] and runs["CA06 (Com=110)"]["corr_T"][0] > 0.99 and runs["CA06 (Com=110)"]["corr_T"][1] < -0.99
            assert all(x > 0.99 for x in runs["CA06 (Com=110)"]["corr_P"])
            assert (not runs["Vigorous outer (Com=110)"]["steady"]) and runs["Vigorous outer (Com=110)"]["fdip_c"] < 0.55 and runs["Vigorous outer (Com=110)"]["l_pk_c"] >= 5

    print(f"  [Module 6 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 7: Calibrated Planetary Scaling Laws & Gastine (2020) Skin-Effect Filtering
# ==============================================================================
def verify_7_planetary_scaling_and_skin_effect(c0_fit, c1_fit):
    t0 = time.time()
    print("=" * 80)
    print("MODULE 7: Calibrated Planetary Scaling Laws & Gastine (2020) Skin-Effect Attenuation")
    print("=" * 80)

    def C_loc(d_frac, r_mid_frac):
        return c0_fit + c1_fit * np.sqrt(d_frac / r_mid_frac)

    C_ref = C_loc(0.65, 0.675)
    c_D = 0.54
    p_E_ref = 1.635e-12 / ((7.29e-5) ** 3 * (2.26e6) ** 2)
    u_E_ref = 7.29e-5 * 2.26e6 * c_D * (p_E_ref ** (4.0 / 9.0))
    Rm_E_ref = u_E_ref * 2.26e6 / 1.0
    print(f"  Earth outer-core calibration (D=2260 km, c_D=0.54): u = {u_E_ref*1e3:.3f} mm/s, Rm = {Rm_E_ref:.1f}")
    assert abs(u_E_ref * 1e3 - 0.3794) < 1e-3 and abs(Rm_E_ref - 857.4) < 0.5

    planets = [
        ("Present Earth (P=3 TW, 1x Om_E)", 3.48e6, 6.3781e6, 10900.0, 1.0, 7.29e-5, 1.635e-12),
        ("Early Earth (P=10 TW, 3x Om_E)", 3.48e6, 6.3781e6, 10900.0, 1.0, 3 * 7.29e-5, 5.45e-12),
        ("Early Earth (P=0.5 TW, 2x Om_E)", 3.48e6, 6.3781e6, 10900.0, 1.0, 2 * 7.29e-5, 2.72e-13),
        ("Venus slow (P=1 TW, Om_V)", 3.087e6, 6.0528e6, 10985.0, 1.0, 2.993e-7, 7.5e-13),
        ("Venus weak-heat (P=0.05 TW, Om_V)", 3.087e6, 6.0528e6, 10985.0, 1.0, 2.993e-7, 3.75e-14),
        ("Proto-Venus fast (P=3 TW, 1x Om_E)", 3.087e6, 6.0528e6, 10985.0, 1.0, 7.29e-5, 2.25e-12),
        ("Mercury (P=0.01 TW, Om_M)", 2.02e6, 2.44e6, 7200.0, 2.0, 1.24e-6, 4.0e-14),
    ]

    print(
        f"  {'Planet / Regime':35s} | {'p/(Om^2 eta)':>12s} | {'d_min(50)':>9s} {'d_min(c)':>8s} {'d_seed(10)':>10s} | "
        f"{'Rm(200)':>7s} {'Ro_CIA(200)':>11s} {'Ro_MAC(200)':>11s} {'d_mult(0.12)':>12s}"
    )
    table = {}
    for name, Rc, Rp, rho, eta, Om, F in planets:
        fast_rot = F / (Om ** 2 * eta)

        def shell_diag(d_m, r_mid_frac=0.80):
            p_star = F / (Om ** 3 * d_m ** 2)
            u_qg = Om * d_m * c_D * (p_star ** (4.0 / 9.0))
            u_ff = (F * d_m) ** (1.0 / 3.0)
            u = min(u_qg, u_ff)
            Ro = u / (Om * d_m)
            Rm = u * d_m / eta
            Ro_l_CIA = np.sqrt(Ro)
            Ro_l_MAC = Ro / min(1.0, p_star ** (1.0 / 9.0))
            Rm_c_cond = 50.0 * (C_loc(d_m / Rc, r_mid_frac) / C_ref)
            return Rm, Rm_c_cond, Ro_l_CIA, Ro_l_MAC

        d_50 = brentq(lambda d: shell_diag(d)[0] - 50.0, 1e3, Rc)
        d_cond = brentq(lambda d: shell_diag(d)[0] - shell_diag(d)[1], 1e3, Rc)
        d_10 = brentq(lambda d: shell_diag(d)[0] - 10.0, 1e3, Rc)

        f_lo = shell_diag(1e4)[2] - 0.12
        f_hi = shell_diag(Rc)[2] - 0.12
        if f_lo < 0:
            d_mult = 0.0
        elif f_hi > 0:
            d_mult = np.inf
        else:
            d_mult = brentq(lambda d: shell_diag(d)[2] - 0.12, 1e4, Rc)

        Rm200, _, RolC200, RolM200 = shell_diag(2.0e5)
        table[name] = dict(fast_rot=fast_rot, d_50=d_50, d_cond=d_cond, d_10=d_10, Rm200=Rm200, RolC200=RolC200, d_mult=d_mult)
        dm_str = "ALL (>Rc)" if np.isinf(d_mult) else f"{d_mult/1e3:6.0f} km"
        print(
            f"  {name:35s} | {fast_rot:12.2e} | {d_50/1e3:6.0f} km {d_cond/1e3:5.0f} km {d_10/1e3:7.0f} km | "
            f"{Rm200:7.1f} {RolC200:11.4f} {RolM200:11.4f} {dm_str:>12s}"
        )

    assert table["Present Earth (P=3 TW, 1x Om_E)"]["fast_rot"] < 1e-3
    assert table["Present Earth (P=3 TW, 1x Om_E)"]["RolC200"] < 0.01
    assert table["Early Earth (P=0.5 TW, 2x Om_E)"]["d_50"] > 400e3
    assert table["Venus slow (P=1 TW, Om_V)"]["fast_rot"] > 1.0
    assert table["Venus slow (P=1 TW, Om_V)"]["RolC200"] > 0.12

    print("\n  [7b] Gastine et al. (2020) Skin-Effect Q_l^SK & Geometric Attenuation Across Passive Outer Core:")
    for name, r_in, r_s, Rc, Rp, Rm_deep in [
        ("Earth E-2.5 (H_s=696 km, d_dyn=1566 km, Rm=400)", 0.35, 0.80, 3.48e6, 6.3781e6, 400.0),
        ("Venus V-5 slow (H_s=864 km, d_dyn=1605 km, Rm=500)", 0.20, 0.72, 3.087e6, 6.0528e6, 500.0),
        ("Venus V-5 weak (H_s=864 km, d_dyn=1605 km, Rm=150)", 0.20, 0.72, 3.087e6, 6.0528e6, 150.0),
    ]:
        Hs = (1.0 - r_s) * Rc
        d_dyn = (r_s - r_in) * Rc
        print(f"    {name} (H_s/d_dyn = {Hs/d_dyn:.3f}; steady l=1 geom B_surf/B_dyn = {(r_s*Rc/Rp)**3:.3e}):")
        for l in [1, 2, 3, 5, 8]:
            Q_sk = np.exp(-0.5 * (Hs / d_dyn) * np.sqrt(Rm_deep * l))
            Q_geom_surf = (r_s * Rc / Rp) ** (2 * l + 4)
            B_ratio_tv = np.sqrt(Q_sk * Q_geom_surf)
            print(f"      l={l}: Q_SK={Q_sk:.2e}, geom_surf={Q_geom_surf:.2e}, B_surf/B_dyn(time-var)={B_ratio_tv:.2e}")
            if name.startswith("Venus V-5 slow") and l == 3:
                assert B_ratio_tv < 1e-4

    print(f"  [Module 7 PASSED in {time.time() - t0:.1f}s]\n")


if __name__ == "__main__":
    T_start = time.time()
    n_workers = min(8, os.cpu_count() or 1)
    # Pre-warm commonly shared solvers before forking so workers inherit them copy-on-write
    _get_vilim_setup(120, 16)
    _get_solver(160, 20, "dipole")
    _get_solver(220, 30, "dipole")
    _get_solver(220, 30, "quadrupole")
    ctx = mp.get_context("fork")
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as pool:
        verify_1_benchmarks(pool)
        c0, c1 = verify_2_thin_shells(pool)
        verify_3_homogenization_and_decoupling(pool)
        verify_4_pure_alpha2_and_shear_separation(pool)
        verify_5_spectrum_jacobian_and_vigor_sweep(pool)
        verify_6_multishell_and_jacobson(pool)
        verify_7_planetary_scaling_and_skin_effect(c0, c1)
    print("=" * 80)
    print(f"ALL 7 VERIFICATION MODULES PASSED (Total elapsed: {time.time() - T_start:.1f}s, workers={n_workers})")
    print("=" * 80)
