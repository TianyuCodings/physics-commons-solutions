#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-006729 (PC-6729):
"External magnetic field and dynamo coupling in a layered rocky-planet core"

Uses ONLY Python standard library, numpy, and scipy (no numba, no network).
Reproduces and asserts every quantitative claim in SOLUTION.md:
  1. Solver validation against exact free-decay Bessel roots, Roberts (1972) /
     Giesecke et al. (2012, arXiv:1202.2218) spherical alpha^2 benchmarks, and
     spatial/temporal resolution convergence (linear & nonlinear).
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
     and Vilim, Stanley & Hauck (2010, JGR 115, E11003) N=2 weak-outer-shell steady
     opposing-polarity reproduction (P3/P1 in [0.13, 0.37], strong dipole suppression).
  5. Non-reciprocal Exceptional Point in the 2-shell spherical operator M(a1,a2,C_om)
     and full weak -> vigorous outer-shell nonlinear transition (Vilim cancellation well
     -> Hopf traveling dynamo wave -> outer-shell dominance).
  6. Multi-shell (N = 2..4) reversing-shear disruption and Jacobson et al. (2017,
     EPSL 474, 375-386, arXiv:1710.01770) Earth (E-0, E-2.5) & Venus (V-5) archetypes.
  7. Calibrated Earth, Early-Earth, Venus, and Mercury scaling predictions
     (Davidson 2013 QG-MAC, Christensen & Aubert 2006 / Yadav et al. 2013,
     Nataf & Schaeffer 2024 fast-rotator criterion, Garcia et al. 2026 Venus
     parameters) plus Gastine, Aubert & Fournier (2020, arXiv:1910.05102)
     skin-effect + geometric attenuation across stagnant outer core layers.
"""
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.optimize import brentq
from scipy.sparse import coo_matrix, eye as speye
from scipy.sparse.linalg import LinearOperator, eigs, splu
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
        self.rc = (np.arange(Nr) + 0.5) * self.dr
        self.rf = np.arange(Nr + 1) * self.dr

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

        self.Phi_pol = Phi[self.l_pol - 1]
        self.Phi_tor = Phi[self.l_tor - 1]
        self.P_pol = Ptilde[self.l_pol - 1]
        self.P_tor = Ptilde[self.l_tor - 1]
        self.sq_lp = np.sqrt(self.l_pol * (self.l_pol + 1.0))
        self.sq_lt = np.sqrt(self.l_tor * (self.l_tor + 1.0))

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
        Fast exact marginal dynamo onset:
        1) Solve generalized eigenvalue problem (-D)^{-1} L_alpha x = (1/alpha_c) x
           reusing prefactored (-D)^{-1} (~0.08s).
        2) If the leading eigenvalue is strictly real (steady onset, lambda=0),
           1/mu is exact. If weakly complex (slow oscillatory onset from CMB vacuum
           asymmetry in very thin shells), refine alpha_c to Re(lambda)=0 in a tight
           bracket around 1/Re(mu).
        Returns (alpha_c, marginal_eigenvector).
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

        # Weakly oscillatory marginal mode: refine Re(lambda_max(D + a*L_ind)) = 0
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
        up_f[:, Nr] = -self.l_pol * u[:, -1] / (1.0 + 0.5 * self.l_pol * dr)
        up_c = 0.5 * (up_f[:, :-1] + up_f[:, 1:])

        Br = ((self.sq_lp[:, None] * u / (rc[None, :] ** 2)).T) @ self.P_pol
        Bth = ((-up_c / rc[None, :]).T) @ self.Phi_pol
        Bphi = ((v / rc[None, :]).T) @ self.Phi_tor
        return Br, Bth, Bphi, up_f

    def cmb_lowes_spectrum(self, u):
        u_cmb = u[:, -1] / (1.0 + 0.5 * self.l_pol * self.dr)
        Rl = 0.5 * self.l_pol * (2 * self.l_pol + 1) * np.abs(u_cmb) ** 2
        return self.l_pol, Rl

    def eval_rhs_nonlinear(
        self, u, v, alpha0_c, alpha0_f, Beq2_c, Beq2_f, dOm_dr=None, dOm_dth=None
    ):
        """Local algebraic Lorentz quenching: alpha(r, B) = alpha0(r) / (1 + |B|^2 / Beq^2)."""
        Br, Bth, Bphi, up_f = self.fields_grid(u, v)
        B2_c = Br ** 2 + Bth ** 2 + Bphi ** 2
        B2_f = np.empty((self.Nr + 1, self.ntheta))
        B2_f[0] = B2_c[0]
        B2_f[1 : self.Nr] = 0.5 * (B2_c[:-1] + B2_c[1:])
        B2_f[self.Nr] = B2_c[-1]

        alpha_c = alpha0_c / (1.0 + B2_c / Beq2_c)
        alpha_f = alpha0_f / (1.0 + B2_f / Beq2_f)

        Ephi_r = alpha_c * (v.T @ self.Phi_tor)
        du_ind = (Ephi_r * self.w[None, :]) @ self.Phi_pol.T

        rE_alpha_f = alpha_f * (up_f.T @ self.Phi_pol)
        flux_lt = (rE_alpha_f * self.w[None, :]) @ self.Phi_tor.T
        dv_ind = -(flux_lt[1:] - flux_lt[:-1]) / self.dr

        r2Br = (self.sq_lp[:, None] * u).T @ self.P_pol
        dv_ind += ((alpha_c * r2Br * self.w[None, :]) @ self.P_tor.T) * (
            self.sq_lt[None, :] / (self.rc[:, None] ** 2)
        )

        if dOm_dr is not None:
            om_src = self.sint[None, :] * (r2Br * dOm_dr + (self.rc[:, None] * Bth) * dOm_dth)
            dv_ind += (om_src * self.w[None, :]) @ self.Phi_tor.T

        return du_ind.T, dv_ind.T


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
    Smooth peaked radial zonal jet matching Vilim et al. (2010) Fig. 3/8:
    dOmega/dr > 0 inside inner shell, peaking just below SSL, and dOmega/dr < 0
    across the SSL and outer midlatitudes.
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


def measure_shell_observables(s, u, v, shells, rcmb_rp=0.5462):
    Br, Bth, Bphi, _ = s.fields_grid(u, v)
    mN = s.x > 0.15
    out = []
    for r1, r2 in shells:
        mr = (s.rc >= r1) & (s.rc <= r2)
        vol_w = (s.rc[mr] ** 2)[:, None] * s.w[None, :]
        E_pol = 0.5 * np.sum((Br[mr] ** 2 + Bth[mr] ** 2) * vol_w) * s.dr
        E_tor = 0.5 * np.sum((Bphi[mr] ** 2) * vol_w) * s.dr
        u1_mean = np.sum(u[0, mr] * s.rc[mr] ** 2) / (np.sum(s.rc[mr] ** 2) + 1e-30)
        Bphi_N = np.sum(Bphi[np.ix_(mr, mN)] * (s.rc[mr] ** 2)[:, None] * s.w[None, mN]) / (
            np.sum((s.rc[mr] ** 2)[:, None] * s.w[None, mN]) + 1e-30
        )
        out.append(dict(E_pol=E_pol, E_tor=E_tor, u1=u1_mean, Bphi_N=Bphi_N))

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
    )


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
    dt=3.0e-4,
    n_trans=5500,
    n_avg=2000,
    sample_every=20,
    rcmb_rp=0.5462,
):
    """Crank-Nicolson / Adams-Bashforth-2 nonlinear integration with steady/oscillatory averaging."""
    I = speye(s.Ntot, format="csc")
    lu = splu((I - 0.5 * dt * s.D_mat).tocsc())
    A_rhs = (I + 0.5 * dt * s.D_mat).tocsr()

    y = y0.copy()
    u, v = s.unpack(y)
    du0, dv0 = s.eval_rhs_nonlinear(u, v, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)
    N_prev = s.pack(du0, dv0)
    y = lu.solve(A_rhs @ y + dt * N_prev)

    steady = False
    for step in range(1, n_trans):
        u, v = s.unpack(y)
        du, dv = s.eval_rhs_nonlinear(u, v, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)
        N_curr = s.pack(du, dv)
        y_new = lu.solve(A_rhs @ y + dt * (1.5 * N_curr - 0.5 * N_prev))
        N_prev = N_curr
        if step % 200 == 0 and step > 600:
            diff = np.linalg.norm(y_new - y) / (np.linalg.norm(y_new) + 1e-30) / dt
            if diff < 1e-5:
                y = y_new
                steady = True
                break
        y = y_new

    N = len(shells)
    if steady:
        sh, gl = measure_shell_observables(s, *s.unpack(y), shells, rcmb_rp=rcmb_rp)
        u1s = np.array([x["u1"] for x in sh])
        bps = np.array([x["Bphi_N"] for x in sh])
        E_tot = np.array([x["E_pol"] + x["E_tor"] for x in sh])
        corr_P = [float(np.sign(u1s[j] * u1s[j + 1])) for j in range(N - 1)]
        corr_T = [float(np.sign(bps[j] * bps[j + 1])) for j in range(N - 1)]
        ls, Rl_c, Rl_s = gl["ls"], gl["Rl_cmb"], gl["Rl_surf"]
        return dict(
            steady=True,
            u1_mean=u1s,
            u1_rms=np.abs(u1s),
            bp_rms=np.abs(bps),
            E_tot=E_tot,
            corr_P=corr_P,
            corr_T=corr_T,
            dip_c=float(gl["dip_cmb"]),
            dip_s=float(gl["dip_surf"]),
            P3_P1_c=float(gl["P3_P1_cmb"]),
            P3_P1_s=float(gl["P3_P1_surf"]),
            fdip_c=float(gl["fdip_cmb"]),
            fdip_s=float(gl["fdip_surf"]),
            l_pk_c=int(ls[np.argmax(Rl_c)]),
            l_pk_s=int(ls[np.argmax(Rl_s)]),
            osc_amp=0.0,
        )

    u1_hist = [[] for _ in range(N)]
    bp_hist = [[] for _ in range(N)]
    E_acc = np.zeros(N)
    Rl_cmb_acc = None
    n_samp = 0
    for step in range(n_avg):
        u, v = s.unpack(y)
        du, dv = s.eval_rhs_nonlinear(u, v, ac_c, ac_f, Beq2_c, Beq2_f, dOm_dr, dOm_dth)
        N_curr = s.pack(du, dv)
        y = lu.solve(A_rhs @ y + dt * (1.5 * N_curr - 0.5 * N_prev))
        N_prev = N_curr
        if step % sample_every == 0:
            sh, gl = measure_shell_observables(s, *s.unpack(y), shells, rcmb_rp=rcmb_rp)
            for j in range(N):
                u1_hist[j].append(sh[j]["u1"])
                bp_hist[j].append(sh[j]["Bphi_N"])
                E_acc[j] += sh[j]["E_pol"] + sh[j]["E_tor"]
            Rl_cmb_acc = gl["Rl_cmb"].copy() if Rl_cmb_acc is None else Rl_cmb_acc + gl["Rl_cmb"]
            n_samp += 1

    u1_arr = np.array(u1_hist)
    bp_arr = np.array(bp_hist)
    u1_rms = np.sqrt(np.mean(u1_arr ** 2, axis=1))
    bp_rms = np.sqrt(np.mean(bp_arr ** 2, axis=1))
    corr_P = [
        float(np.mean(u1_arr[j] * u1_arr[j + 1]) / (u1_rms[j] * u1_rms[j + 1] + 1e-30))
        for j in range(N - 1)
    ]
    corr_T = [
        float(np.mean(bp_arr[j] * bp_arr[j + 1]) / (bp_rms[j] * bp_rms[j + 1] + 1e-30))
        for j in range(N - 1)
    ]
    Rl_c = Rl_cmb_acc / n_samp
    ls = s.l_pol
    Rl_s = Rl_c * (rcmb_rp ** (2 * ls + 4))
    osc = float(np.std(u1_arr[0]) / (u1_rms[0] + 1e-30))
    return dict(
        steady=(osc < 1e-2),
        u1_mean=np.mean(u1_arr, axis=1),
        u1_rms=u1_rms,
        bp_rms=bp_rms,
        E_tot=E_acc / n_samp,
        corr_P=corr_P,
        corr_T=corr_T,
        dip_c=float(np.sqrt(Rl_c[0])),
        dip_s=float(np.sqrt(Rl_s[0])),
        P3_P1_c=float(Rl_c[1] / (Rl_c[0] + 1e-30)),
        P3_P1_s=float(Rl_s[1] / (Rl_s[0] + 1e-30)),
        fdip_c=float(np.sqrt(Rl_c[0] / (np.sum(Rl_c[ls <= 12]) + 1e-30))),
        fdip_s=float(np.sqrt(Rl_s[0] / (np.sum(Rl_s[ls <= 12]) + 1e-30))),
        l_pk_c=int(ls[np.argmax(Rl_c)]),
        l_pk_s=int(ls[np.argmax(Rl_s)]),
        osc_amp=osc,
    )


# ==============================================================================
# MODULE 1: Benchmarks & Numerical Convergence
# ==============================================================================
def verify_1_benchmarks():
    t0 = time.time()
    print("=" * 80)
    print("MODULE 1: Analytical Free-Decay, Roberts (1972) / Giesecke (2012) Benchmarks & Convergence")
    print("=" * 80)

    sd = SphericalDynamoSolver(Nr=160, Lmax=16, parity="dipole")
    sq = SphericalDynamoSolver(Nr=160, Lmax=16, parity="quadrupole")

    # 1a. Exact free-decay Bessel eigenvalues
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

    # 1b. Roberts (1972) / Giesecke et al. (2012, arXiv:1202.2218) full-sphere alpha = a0 cos(theta)
    ac_c = np.cos(sd.theta)[None, :] * np.ones((sd.Nr, 1))
    ac_f = np.cos(sd.theta)[None, :] * np.ones((sd.Nr + 1, 1))
    a_dip, _ = sd.find_crit_steady(ac_c, ac_f)
    a_quad, _ = sq.find_crit_steady(ac_c, ac_f)
    print(f"  Roberts/Giesecke full-sphere: alpha_c(dip) = {a_dip:.5f} (ref 7.645), alpha_c(quad) = {a_quad:.5f} (ref 7.813)")
    assert abs(a_dip - 7.645) / 7.645 < 1e-3
    assert abs(a_quad - 7.813) / 7.813 < 1e-3

    # 1c. Giesecke et al. (2012) oscillatory shell R_in = 0.35, alpha = a0 cos(theta) sin[2pi(r-0.35)/0.65]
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

    # 1d. Spatial & temporal convergence checks (linear thin-shell + nonlinear Vilim steady state)
    ac_res = []
    for Nr_t, Lm_t in [(140, 20), (220, 30)]:
        st = SphericalDynamoSolver(Nr=Nr_t, Lmax=Lm_t, parity="dipole")
        ang = columnar_ang(st.theta)
        pc = smooth_box(st.rc, 0.85, 0.95, 0.008)[:, None] * ang[None, :]
        pf = smooth_box(st.rf, 0.85, 0.95, 0.008)[:, None] * ang[None, :]
        ac_v, _ = st.find_crit_steady(pc, pf)
        ac_res.append(ac_v)
    rel_lin = abs(ac_res[1] - ac_res[0]) / ac_res[1]
    print(f"  Linear convergence (d=0.10): Nr=140/L=20 -> {ac_res[0]:.4f}, Nr=220/L=30 -> {ac_res[1]:.4f} (diff={100*rel_lin:.3f}%)")
    assert rel_lin < 2e-3

    nl_dips = []
    for Nr_t, Lm_t, dt_t in [(120, 16, 3.0e-4), (140, 18, 1.5e-4)]:
        st = SphericalDynamoSolver(Nr=Nr_t, Lmax=Lm_t, parity="dipole")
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
            st, y0, 1.6 * ac1 * p1_c + 0.75 * ac2 * p2_c, 1.6 * ac1 * p1_f + 0.75 * ac2 * p2_f,
            np.ones((st.Nr, st.ntheta)), np.ones((st.Nr + 1, st.ntheta)), sh,
            dOm_dr=dOm_dr, dOm_dth=dOm_dth, dt=dt_t, n_trans=5500, rcmb_rp=0.75,
        )
        nl_dips.append((res["dip_s"], res["P3_P1_s"]))
    rel_nl = abs(nl_dips[1][0] - nl_dips[0][0]) / nl_dips[1][0]
    print(
        f"  Nonlinear Vilim convergence (Com=120): Nr=120/L=16/dt=3.0e-4 -> dip={nl_dips[0][0]:.5f}, P3/P1={nl_dips[0][1]:.4f}; "
        f"Nr=140/L=18/dt=1.5e-4 -> dip={nl_dips[1][0]:.5f}, P3/P1={nl_dips[1][1]:.4f} (diff={100*rel_nl:.2f}%)"
    )
    assert rel_nl < 1e-2
    print(f"  [Module 1 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 2: Exact Planar Conducting-Slab Theorem & Thin-Shell Asymptotics
# ==============================================================================
def verify_2_thin_shells():
    t0 = time.time()
    print("=" * 80)
    print("MODULE 2: Exact Planar Conducting-Slab Theorem & Spherical Thin-Shell Asymptotics")
    print("=" * 80)

    # Exact planar conducting-slab dispersion: (q/kh)*tan(q*d/2) = 1 + 2/(1 - exp(-kh*d))
    # Limit kh*d -> 0: (q*d/2) * tan(q*d/2) = 1 -> y0 = 0.86033359, C_slab = 2*y0 = 1.72066718
    y0 = brentq(lambda y: y * np.tan(y) - 1.0, 0.1, 1.4)
    C_slab = 2.0 * y0
    print(f"  Exact planar slab root: y0 = {y0:.8f}, C_slab = 2*y0 = {C_slab:.8f}")
    assert abs(C_slab - 1.72066718) < 1e-7

    # Spherical thin-shell onset sweep (Nr=220, Lmax=30 -> ultrafast with find_crit_steady!)
    s = SphericalDynamoSolver(Nr=220, Lmax=30, parity="dipole")
    sq = SphericalDynamoSolver(Nr=220, Lmax=30, parity="quadrupole")
    ang = columnar_ang(s.theta)

    print(f"  {'d/Rc':>6s} {'r_mid':>6s} {'sqrt(d/rm)':>10s} | {'ac_dip':>8s} {'ac_quad':>8s} {'ac_d*d':>7s} | {'l_pk_C':>6s} {'fdip_C':>7s} {'fdip_E':>7s}")
    ds_list = [0.60, 0.45, 0.30, 0.25, 0.20, 0.15, 0.10, 0.075, 0.05, 0.035]
    x_fit, y_fit = [], []
    results = {}
    for d in ds_list:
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
        sr = np.sqrt(d / rm)
        if d <= 0.25:
            x_fit.append(sr)
            y_fit.append(ac_d * d)
        results[d] = dict(ac_d=ac_d, ac_q=ac_q, l_pk=l_pk, fd_c=fd_c, fd_E=fd_E)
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

    # Radial-position collapse (deep conducting interior vs CMB insulating vacuum-BC penalty)
    prods = {}
    print("  Radial-position test at fixed d/r_mid = 0.20 (deep conducting interior vs CMB vacuum proximity):")
    for rm in [0.45, 0.60, 0.75, 0.85]:
        d = 0.20 * rm
        w = min(0.008, 0.10 * d)
        pc = smooth_box(s.rc, rm - 0.5 * d, rm + 0.5 * d, w)[:, None] * ang[None, :]
        pf = smooth_box(s.rf, rm - 0.5 * d, rm + 0.5 * d, w)[:, None] * ang[None, :]
        ac_d, _ = s.find_crit_steady(pc, pf)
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
def verify_3_homogenization_and_decoupling():
    t0 = time.time()
    print("=" * 80)
    print("MODULE 3: Collective N-Shell Homogenization vs Bipolar Shutdown & SSL Decoupling")
    print("=" * 80)

    s = SphericalDynamoSolver(Nr=120, Lmax=16, parity="dipole")
    ang = columnar_ang(s.theta)
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))

    # 3a. Unipolar N = 1..5 collective rescue law (r in [0.35, 0.95], ds = 0.045)
    r_bot, r_top, ds = 0.35, 0.95, 0.045
    phi_prods = []
    print("  [3a] Unipolar helicity (<alpha>_r != 0), N = 1..5 shells, ds = 0.045 (157 km in Earth), global alpha_0 = 25:")
    for N in [1, 2, 3, 4, 5]:
        d_each = ((r_top - r_bot) - (N - 1) * ds) / N
        phi_c = (N * d_each) / (r_top - r_bot)
        shells = [(r_bot + j * (d_each + ds), r_bot + j * (d_each + ds) + d_each) for j in range(N)]
        pc, pf = make_shell_masks(s.rc, s.rf, shells, w=min(0.010, 0.15 * d_each))
        acs = [s.find_crit_steady(pc[j][:, None] * ang[None, :], pf[j][:, None] * ang[None, :])[0] for j in range(N)]
        pc_sum = sum(pc)[:, None] * ang[None, :]
        pf_sum = sum(pf)[:, None] * ang[None, :]
        ac_cpl, _ = s.find_crit_steady(pc_sum, pf_sum)
        phi_prods.append(phi_c * ac_cpl)
        n_indep = sum(1 for a in acs if 25.0 > a)
        y0 = make_init_state(s, shells, [+1] * N)
        res = integrate_N_shells(s, y0, 25.0 * pc_sum, 25.0 * pf_sum, Beq2_c, Beq2_f, shells, rcmb_rp=0.5462)
        print(
            f"    N={N} (d={d_each:.3f}={d_each*3480:3.0f}km, phi={phi_c:.3f}): ac_iso={[round(a,1) for a in acs]} "
            f"(indep={n_indep}/{N}) | ac_cpl={ac_cpl:5.2f}, phi*ac_cpl={phi_c*ac_cpl:5.2f} | "
            f"dip_c={res['dip_c']:.4f} fd_c={res['fdip_c']:.3f} l_pk={res['l_pk_c']}"
        )
        if N == 5:
            assert n_indep == 0  # ALL 5 shells individually subcritical!
            assert ac_cpl < 13.0 and res["fdip_c"] > 0.90 and res["l_pk_c"] == 1
    assert (max(phi_prods) - min(phi_prods)) / np.mean(phi_prods) < 0.05

    # 3b. Zero-mean radially bipolar helicity (<alpha_j>_r = 0, Giesecke-type): NO homogenization rescue!
    print("\n  [3b] Zero-mean radially bipolar helicity (<alpha_j>_r = 0), N = 1..3 (NO collective rescue):")
    sb = SphericalDynamoSolver(Nr=100, Lmax=12, parity="dipole")
    ang_b = columnar_ang(sb.theta)

    def bipolar_mask(r_arr, ra, rb):
        return ((r_arr >= ra) & (r_arr <= rb)).astype(float) * np.sin(2.0 * np.pi * (r_arr - ra) / (rb - ra))

    def find_crit_bipolar(pc_tot, pf_tot, d_ref, N_loc):
        L_ind = sb.assemble_induction_matrix(pc_tot, pf_tot)
        shifts = [1.0, 1.0 + 12.0j, 1.0 + 35.0j, 1.0 + 75.0j] if N_loc == 3 else [1.0, 1.0 + 12.0j, 1.0 + 30.0j]

        def f(a):
            M = sb.D_mat + a * L_ind
            return max(float(np.max(eigs(M, k=6, sigma=sig, which="LM", tol=1e-7)[0].real)) for sig in shifts)

        lo, hi = max(5.0, 7.0 / d_ref), max(25.0, 13.0 / d_ref)
        while f(lo) > 0:
            lo *= 0.7
        while f(hi) < 0:
            hi *= 1.4
        return brentq(f, lo, hi, xtol=5e-2)

    for N in [1, 2, 3]:
        d_each = ((r_top - r_bot) - (N - 1) * ds) / N
        shells = [(r_bot + j * (d_each + ds), r_bot + j * (d_each + ds) + d_each) for j in range(N)]
        bpc = [bipolar_mask(sb.rc, a, b)[:, None] * ang_b[None, :] for (a, b) in shells]
        bpf = [bipolar_mask(sb.rf, a, b)[:, None] * ang_b[None, :] for (a, b) in shells]
        ac_iso = [find_crit_bipolar(bpc[j], bpf[j], d_each, N) for j in range(N)]
        ac_cpl = find_crit_bipolar(sum(bpc), sum(bpf), d_each, N)
        ratio = ac_cpl / min(ac_iso)
        print(f"    Bipolar N={N} (d={d_each:.3f}): ac_iso={[round(a,1) for a in ac_iso]}, ac_cpl={ac_cpl:.2f} (ac_cpl/min={ratio:.4f})")
        assert ratio > 0.90  # Homogenization fails!

    # 3c. SSL thickness decoupling curve J(ds) for two thin shells d1 = d2 = 0.14
    print("\n  [3c] SSL decoupling curve J(ds) = (ev_P - ev_A)/2 for two thin shells (d1=d2=0.14):")
    sc = SphericalDynamoSolver(Nr=160, Lmax=18, parity="dipole")
    ang_c = columnar_ang(sc.theta)
    d = 0.14
    r_mid = 0.65
    Js = []
    for ds_val in [0.02, 0.04, 0.08, 0.12, 0.18, 0.26, 0.36]:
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
# MODULE 4: Pure-alpha^2 Locking, Outer-Shell Geometric Dominance & Vilim (2010)
# ==============================================================================
def verify_4_pure_alpha2_and_vilim():
    t0 = time.time()
    print("=" * 80)
    print("MODULE 4: Pure-alpha^2 Locking, Geometric Dominance & Vilim (2010) Reproduction")
    print("=" * 80)

    s = SphericalDynamoSolver(Nr=120, Lmax=16, parity="dipole")
    ang = columnar_ang(s.theta)
    shells = [(0.343, 0.61), (0.74, 0.95)]
    pc, pf = make_shell_masks(s.rc, s.rf, shells, w=0.014)
    p1_c, p2_c = pc[0][:, None] * ang[None, :], pc[1][:, None] * ang[None, :]
    p1_f, p2_f = pf[0][:, None] * ang[None, :], pf[1][:, None] * ang[None, :]
    ac1, _ = s.find_crit_steady(p1_c, p1_f)
    ac2, _ = s.find_crit_steady(p2_c, p2_f)
    print(f"  Vilim shells C1=[0.343,0.61], C2=[0.74,0.95]: ac1={ac1:.3f}, ac2={ac2:.3f}")

    # 4a. Pure alpha^2 (C_om=0): ferromagnetic locking & geometric r^0 vs (r1/r2)^3 polarity hierarchy
    # Unbiased physical-|B| antiparallel IC: +Beq1 in inner shell (u1 ~ r^2, v2 ~ r), -Beq2 in outer shell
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
            Beq2_c, Beq2_f, shells, rcmb_rp=0.5462,
        )
        winner = "OUTER (-,-)" if res["u1_mean"][0] < 0 else "INNER (+,+)"
        final_signs[b_ratio] = float(np.sign(res["u1_mean"][0]))
        print(
            f"    Beq1/Beq2={b_ratio:3.1f}: steady={res['steady']} corr_P={res['corr_P'][0]:+.2f} "
            f"u1=({res['u1_mean'][0]:+.3f},{res['u1_mean'][1]:+.3f}) -> {winner}"
        )
        assert res["steady"] and res["corr_P"][0] > 0.99
    assert final_signs[1.0] < 0 and final_signs[2.0] > 0

    # 4b. Vilim et al. (2010) steady opposing-polarity reproduction (a2 = 0.75*ac2, R_CMB/R_M = 0.75)
    print("\n  [4b] Vilim (2010) reproduction (a1=1.6*ac1, weak outer a2=0.75*ac2, R_CMB/R_M=0.75):")
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))
    y0 = make_init_state(s, shells, [+1, +1])
    a1 = 1.6 * ac1
    a2 = 0.75 * ac2
    ctrl = integrate_N_shells(s, y0, a1 * p1_c, a1 * p1_f, Beq2_c, Beq2_f, shells, rcmb_rp=0.75)
    print(f"    Control (a2=0, Com=0): dip_s={ctrl['dip_s']:.5f}, P3/P1_s={ctrl['P3_P1_s']:.4f}, fdip_c={ctrl['fdip_c']:.4f}")

    vilim_ok = False
    for Com in [0, 40, 80, 100, 120, 135, 150, 200]:
        dOm_dr, dOm_dth = build_vilim_peak_omega(s.rc, s.theta, C_om=float(Com)) if Com > 0 else (None, None)
        res = integrate_N_shells(
            s, y0, a1 * p1_c + a2 * p2_c, a1 * p1_f + a2 * p2_f,
            Beq2_c, Beq2_f, shells, dOm_dr=dOm_dr, dOm_dth=dOm_dth, rcmb_rp=0.75,
        )
        tag = "STEADY" if res["steady"] else f"OSC({res['osc_amp']:.2f})"
        ratio_dip = res["dip_s"] / ctrl["dip_s"]
        print(
            f"    Com={Com:3d} [{tag:9s}] | corr_T={res['corr_T'][0]:+.3f} corr_P={res['corr_P'][0]:+.3f} | "
            f"dip_s={res['dip_s']:.5f} (x{ratio_dip:.2f}) P3/P1_s={res['P3_P1_s']:.4f} fdip_c={res['fdip_c']:.3f}"
        )
        if 80 <= Com <= 150:
            assert res["steady"] and res["corr_T"][0] < -0.99
            assert ratio_dip < 0.40
            if Com >= 120:
                assert ratio_dip < 0.25
            if 0.13 <= res["P3_P1_s"] <= 0.37:
                vilim_ok = True
    assert vilim_ok
    print(f"  [Module 4 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 5: Non-Reciprocal Exceptional Point & Weak -> Vigorous Outer-Shell Transition
# ==============================================================================
def verify_5_exceptional_point_and_vigor_sweep():
    t0 = time.time()
    print("=" * 80)
    print("MODULE 5: Non-Reciprocal Exceptional Point & Weak -> Vigorous Outer-Shell Transition")
    print("=" * 80)

    s = SphericalDynamoSolver(Nr=120, Lmax=16, parity="dipole")
    ang = columnar_ang(s.theta)
    shells = [(0.343, 0.61), (0.74, 0.95)]
    pc, pf = make_shell_masks(s.rc, s.rf, shells, w=0.014)
    p1_c, p2_c = pc[0][:, None] * ang[None, :], pc[1][:, None] * ang[None, :]
    p1_f, p2_f = pf[0][:, None] * ang[None, :], pf[1][:, None] * ang[None, :]
    ac1, _ = s.find_crit_steady(p1_c, p1_f)
    ac2, _ = s.find_crit_steady(p2_c, p2_f)

    # 5a. Linear Exceptional Point & oscillatory overtake at (a1=ac1, a2=ac2)
    print(f"  [5a] Full spherical 2-shell eigenvalues at marginality (a1={ac1:.2f}, a2={ac2:.2f}):")
    dom_ev = {}
    for Com in [0, 20, 40, 60, 85, 110, 140]:
        dOm_dr, dOm_dth = build_vilim_peak_omega(s.rc, s.theta, C_om=float(Com)) if Com > 0 else (None, None)
        M = s.assemble_matrix(ac1 * p1_c + ac2 * p2_c, ac1 * p1_f + ac2 * p2_f, dOm_dr, dOm_dth)
        v1, _ = eigs(M, k=8, sigma=2.0, which="LM", tol=1e-9)
        v2, _ = eigs(M, k=8, sigma=2.0 + 15.0j, which="LM", tol=1e-9)
        all_v = list(v1)
        for z in v2:
            if all(abs(z - w) > 1e-4 for w in all_v):
                all_v.append(z)
        all_v.sort(key=lambda z: z.real, reverse=True)
        dom_ev[Com] = all_v[0]
        s_ev = "  ".join(f"({z.real:+6.2f}{z.imag:+6.2f}i)" for z in all_v[:3])
        print(f"    Com={Com:3d}: {s_ev}")
    assert abs(dom_ev[0].imag) < 1e-6 and abs(dom_ev[40].imag) < 1e-6
    assert abs(dom_ev[60].imag) > 20.0 and abs(dom_ev[140].imag) > 50.0

    # 5b. Full nonlinear outer-shell vigor sweep a2/ac2 = 0.0 -> 2.5 at C_om = 120 (Earth Rc/Rp = 0.5462)
    print("\n  [5b] Nonlinear outer-shell vigor transition (a1=1.6*ac1, Com=120, Earth Rc/Rp=0.5462):")
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))
    y0 = make_init_state(s, shells, [+1, +1])
    dOm_dr, dOm_dth = build_vilim_peak_omega(s.rc, s.theta, C_om=120.0)
    sweep = {}
    for r2 in [0.0, 0.4, 0.7, 1.0, 1.3, 1.6, 2.0, 2.5]:
        res = integrate_N_shells(
            s, y0, 1.6 * ac1 * p1_c + r2 * ac2 * p2_c, 1.6 * ac1 * p1_f + r2 * ac2 * p2_f,
            Beq2_c, Beq2_f, shells, dOm_dr=dOm_dr, dOm_dth=dOm_dth, rcmb_rp=0.5462,
        )
        sweep[r2] = res
        tag = "STEADY" if res["steady"] else f"OSC({res['osc_amp']:.2f})"
        print(
            f"    a2/ac2={r2:3.1f} [{tag:9s}] | corr_T={res['corr_T'][0]:+.3f} corr_P={res['corr_P'][0]:+.3f} | "
            f"u1=({res['u1_rms'][0]:.3f},{res['u1_rms'][1]:.3f}) bp=({res['bp_rms'][0]:.3f},{res['bp_rms'][1]:.3f}) | "
            f"dip_E={res['dip_s']:.5f} P3/P1_E={res['P3_P1_s']:.4f} fdip_c={res['fdip_c']:.3f}"
        )
    assert sweep[0.7]["steady"] and sweep[0.7]["corr_T"][0] < -0.99
    assert sweep[0.7]["dip_s"] < 0.30 * sweep[0.0]["dip_s"]
    assert (not sweep[1.3]["steady"]) and sweep[1.3]["fdip_c"] < 0.45
    assert sweep[2.5]["u1_rms"][1] > 2.5 * sweep[2.5]["u1_rms"][0]
    assert sweep[2.5]["corr_T"][0] > 0.30
    assert sweep[2.5]["dip_s"] > 5.0 * sweep[0.7]["dip_s"]
    print(f"  [Module 5 PASSED in {time.time() - t0:.1f}s]\n")


# ==============================================================================
# MODULE 6: Multi-Shell (N = 2..4) Shear Disruption & Jacobson (2017) Archetypes
# ==============================================================================
def verify_6_multishell_and_jacobson():
    t0 = time.time()
    print("=" * 80)
    print("MODULE 6: N = 2..4 Shear Disruption & Jacobson et al. (2017) Earth/Venus Archetypes")
    print("=" * 80)

    # Use finer resolution (Nr=160, Lmax=20, dt=1.5e-4) to resolve thin d=0.06-0.08 outer shells
    s = SphericalDynamoSolver(Nr=160, Lmax=20, parity="dipole")
    ang = columnar_ang(s.theta)
    Beq2_c = np.ones((s.Nr, s.ntheta))
    Beq2_f = np.ones((s.Nr + 1, s.ntheta))

    # 6a. N = 2, 3, 4 equal-partition supercritical shells (mu_j = 1.5): pure alpha^2 vs shear Com = 90
    print("  [6a] Equal-partition N = 2, 3, 4 supercritical shells (a_j = 1.5*ac_j): Com = 0 vs Com = 90:")
    r_bot, r_top, ds = 0.35, 0.95, 0.045
    for N in [2, 3, 4]:
        d_each = ((r_top - r_bot) - (N - 1) * ds) / N
        shells = [(r_bot + j * (d_each + ds), r_bot + j * (d_each + ds) + d_each) for j in range(N)]
        pc, pf = make_shell_masks(s.rc, s.rf, shells, w=min(0.010, 0.15 * d_each))
        acs = [s.find_crit_steady(pc[j][:, None] * ang[None, :], pf[j][:, None] * ang[None, :])[0] for j in range(N)]
        ac_c = sum(1.5 * acs[j] * pc[j] for j in range(N))[:, None] * ang[None, :]
        ac_f = sum(1.5 * acs[j] * pf[j] for j in range(N))[:, None] * ang[None, :]
        y0 = make_init_state(s, shells, [+1] * N)

        r0 = integrate_N_shells(
            s, y0, ac_c, ac_f, Beq2_c, Beq2_f, shells,
            dt=1.5e-4, n_trans=8000, n_avg=4000, sample_every=40, rcmb_rp=0.5462,
        )
        dOm_dr, dOm_dth = build_multilayer_shear(s.rc, s.theta, shells, [90.0] * (N - 1))
        r90 = integrate_N_shells(
            s, y0, ac_c, ac_f, Beq2_c, Beq2_f, shells, dOm_dr, dOm_dth,
            dt=1.5e-4, n_trans=8000, n_avg=4000, sample_every=40, rcmb_rp=0.5462,
        )

        for label, r in [("Com= 0", r0), ("Com=90", r90)]:
            st = "STEADY" if r["steady"] else "OSC   "
            print(
                f"    N={N} {label} [{st}]: cT={[round(x,2) for x in r['corr_T']]} | "
                f"dip_c={r['dip_c']:.4f} fd_c={r['fdip_c']:.3f} fd_E={r['fdip_s']:.3f} l_pk={r['l_pk_c']}"
            )
        assert r0["steady"] and r0["fdip_c"] > 0.90 and r0["l_pk_c"] == 1
        assert r90["dip_c"] < 0.30 * r0["dip_c"] and r90["fdip_c"] < 0.50 and r90["l_pk_c"] >= 3

    # 6b. Jacobson et al. (2017, arXiv:1710.01770) Earth (E-0, E-2.5) & Venus (V-5) archetypes
    print("\n  [6b] Jacobson et al. (2017) Core Archetypes (CA06-scaled vs vigorous outer shell, shear Com=0 vs 110):")
    archetypes = [
        ("Earth E-0 (4 shells, 0% mix)", [(0.20, 0.50), (0.55, 0.67), (0.71, 0.82), (0.86, 0.94)], 0.5462, 3480.0),
        ("Earth E-2.5 (2 shells, 2.5% mix)", [(0.35, 0.80), (0.85, 0.94)], 0.5462, 3480.0),
        ("Venus V-5 (3 shells, 5% mix)", [(0.20, 0.72), (0.77, 0.85), (0.89, 0.95)], 0.5100, 3087.0),
    ]
    for name, shells, rcmb_rp, Rc_km in archetypes:
        N = len(shells)
        pc, pf = make_shell_masks(s.rc, s.rf, shells, w=0.009)
        acs = [s.find_crit_steady(pc[j][:, None] * ang[None, :], pf[j][:, None] * ang[None, :])[0] for j in range(N)]
        d_arr = np.array([b - a for (a, b) in shells])
        idx_max = int(np.argmax(d_arr))
        a_CA = (1.6 * acs[idx_max] / (d_arr[idx_max] ** 0.18)) * (d_arr ** 0.18)
        a_top = a_CA.copy()
        a_top[-1] = 1.8 * acs[-1]
        print(f"    {name}: d(km)={[round((b-a)*Rc_km) for (a,b) in shells]}, ac_iso={[round(a,1) for a in acs]}")
        for sname, a_vec, Com in [
            ("CA06 (Com=0)", a_CA, 0.0),
            ("CA06 (Com=110)", a_CA, 110.0),
            ("Vigorous outer (Com=0)", a_top, 0.0),
            ("Vigorous outer (Com=110)", a_top, 110.0),
        ]:
            ac_c = sum(a_vec[j] * pc[j] for j in range(N))[:, None] * ang[None, :]
            ac_f = sum(a_vec[j] * pf[j] for j in range(N))[:, None] * ang[None, :]
            dOm_dr, dOm_dth = build_multilayer_shear(s.rc, s.theta, shells, [Com] * (N - 1)) if Com > 0 else (None, None)
            y0 = make_init_state(s, shells, [+1] * N)
            r = integrate_N_shells(
                s, y0, ac_c, ac_f, Beq2_c, Beq2_f, shells, dOm_dr, dOm_dth,
                dt=1.5e-4, n_trans=8000, n_avg=4000, sample_every=40, rcmb_rp=rcmb_rp,
            )
            st = "STEADY" if r["steady"] else "OSC   "
            r_str = [round(float(a_vec[j] / acs[j]), 2) for j in range(N)]
            print(
                f"      {sname:24s} a/ac={r_str} [{st}] | "
                f"cT={[round(x,2) for x in r['corr_T']]} dip_s={r['dip_s']:.5f} fd_c={r['fdip_c']:.3f} fd_s={r['fdip_s']:.3f} l_pk={r['l_pk_c']}"
            )
            if name.startswith("Earth E-0") and sname == "Vigorous outer (Com=110)":
                assert r["fdip_c"] < 0.25 and r["l_pk_c"] >= 5
            if name.startswith("Earth E-2.5") and sname == "CA06 (Com=110)":
                assert r["steady"] and r["corr_T"][0] < -0.99
            if name.startswith("Venus V-5") and sname == "CA06 (Com=110)":
                assert r["steady"] and r["corr_T"][0] > 0.99 and r["corr_T"][1] < -0.99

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
    c_D = 0.54  # Davidson (2013) QG-MAC prefactor calibrated to Earth u=0.40 mm/s, Rm=900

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
    for name, r_s, Rc, Rp, Rm_deep in [
        ("Earth E-2.5 (H_s=696 km, Rm=400)", 0.80, 3.48e6, 6.3781e6, 400.0),
        ("Venus V-5 slow (H_s=864 km, Rm=500)", 0.72, 3.087e6, 6.0528e6, 500.0),
        ("Venus V-5 weak (H_s=864 km, Rm=150)", 0.72, 3.087e6, 6.0528e6, 150.0),
    ]:
        Hs = (1.0 - r_s) * Rc
        d_dyn = (r_s - 0.20) * Rc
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
    verify_1_benchmarks()
    c0, c1 = verify_2_thin_shells()
    verify_3_homogenization_and_decoupling()
    verify_4_pure_alpha2_and_vilim()
    verify_5_exceptional_point_and_vigor_sweep()
    verify_6_multishell_and_jacobson()
    verify_7_planetary_scaling_and_skin_effect(c0, c1)
    print("=" * 80)
    print(f"ALL 7 VERIFICATION MODULES PASSED (Total elapsed: {time.time() - T_start:.1f}s)")
    print("=" * 80)
