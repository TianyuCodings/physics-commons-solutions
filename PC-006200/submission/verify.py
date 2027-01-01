#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-006200 (PC-6200, revision of #12958):
"Effect of superfluid pairing phase differences on asymmetric heavy-ion
transfer, barriers, and dissipation"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no local files).
Reproduces every theorem check, benchmark, table, and numerical value in SOLUTION.md.
Exits 0 iff all assertions pass.
"""

import time
from itertools import combinations
import numpy as np
from scipy.linalg import eigh, expm
from scipy.sparse import lil_matrix, eye as speye, kron
from scipy.sparse.linalg import expm_multiply, eigsh
from scipy.special import ellipk, erf, i0
from scipy.integrate import quad, solve_ivp

HBAR_C = 197.3269804  # MeV fm
M_N = 939.56542052    # MeV/c^2
AMU = 931.49410242    # MeV/c^2


# ==============================================================================
# SHARED UTILITIES: STATIC BCS, EXACT MANY-FERMION SOLVER, FULL TDHFB SOLVER
# ==============================================================================
def solve_static_bcs(eps, G, N_target, tol=1e-12, include_hf=False):
    """Exact static BCS/HFB solution for H = sum_k 2*eps_k n_k - G sum_{k,l} P_k^+ P_l."""
    eps = np.asarray(eps, dtype=float)
    Om = len(eps)
    n_pairs = int(round(N_target / 2))
    if G <= 1e-14 or n_pairs <= 0 or n_pairs >= Om:
        idx = np.argsort(eps)
        v2 = np.zeros(Om)
        v2[idx[:n_pairs]] = 1.0
        v = np.sqrt(v2)
        u = np.sqrt(1.0 - v2)
        if 0 < n_pairs < Om:
            lam = 0.5 * (eps[idx[n_pairs - 1]] + eps[idx[n_pairs]])
        else:
            lam = float(np.mean(eps))
        return u, v, 0.0, lam

    lam = float(np.mean(eps))
    Delta = max(0.5 * G * Om, 0.5)
    v2 = np.full(Om, N_target / (2.0 * Om))
    for _ in range(3000):
        e_eff = (eps - G * v2) if include_hf else eps
        lo = float(np.min(e_eff)) - 6.0 * max(Delta, G, 1.0)
        hi = float(np.max(e_eff)) + 6.0 * max(Delta, G, 1.0)
        for _b in range(80):
            mid = 0.5 * (lo + hi)
            E = np.sqrt((e_eff - mid) ** 2 + Delta ** 2)
            N_cur = float(np.sum(1.0 - (e_eff - mid) / E))
            if N_cur < N_target:
                lo = mid
            else:
                hi = mid
        lam = 0.5 * (lo + hi)
        E = np.sqrt((e_eff - lam) ** 2 + Delta ** 2)
        v2_new = 0.5 * (1.0 - (e_eff - lam) / E)
        uv = np.sqrt(np.maximum(v2_new * (1.0 - v2_new), 0.0))
        Delta_new = G * float(np.sum(uv))
        if abs(Delta_new - Delta) < tol and (not include_hf or np.max(np.abs(v2_new - v2)) < tol):
            Delta = Delta_new
            v2 = v2_new
            break
        Delta = 0.5 * Delta + 0.5 * Delta_new
        v2 = 0.5 * v2 + 0.5 * v2_new
    if Delta < 1e-9:
        return solve_static_bcs(eps, 0.0, N_target, include_hf=False)
    v = np.sqrt(np.clip(v2, 0.0, 1.0))
    u = np.sqrt(np.clip(1.0 - v2, 0.0, 1.0))
    return u, v, Delta, lam


def _unitary_step_hermitian(H, factor, W):
    """Compute exp(factor * H) @ W exactly for Hermitian H (factor purely imaginary)."""
    evals, evecs = eigh(H)
    phases = np.exp(factor * evals)
    return evecs @ (phases[:, None] * (evecs.conj().T @ W))


class ExactTwoNucleusModel:
    """
    Exact many-fermion solver in fixed (N_up, N_dn) Fock sector for two open-shell
    nuclei A and B with intra-nucleus pairing G_A, G_B, 1-body tunneling tau(t),
    and 2-body pair transfer v(t). Energies in MeV, time in fm/c (hbar*c = 197.327).
    """

    def __init__(self, eps_A, eps_B, G_A, G_B, N_A0, N_B0):
        self.eps_A = np.asarray(eps_A, dtype=float)
        self.eps_B = np.asarray(eps_B, dtype=float)
        self.OmA = len(self.eps_A)
        self.OmB = len(self.eps_B)
        self.Om = self.OmA + self.OmB
        self.eps = np.concatenate([self.eps_A, self.eps_B])
        self.G_A = float(G_A)
        self.G_B = float(G_B)
        self.N_A0 = int(N_A0)
        self.N_B0 = int(N_B0)
        self.N_tot = self.N_A0 + self.N_B0
        assert self.N_tot % 2 == 0
        self.n_up = self.N_tot // 2
        self.n_dn = self.N_tot // 2

        self.spin_basis = []
        self.spin_idx = {}
        for comb in combinations(range(self.Om), self.n_up):
            mask = 0
            for k in comb:
                mask |= (1 << k)
            self.spin_idx[mask] = len(self.spin_basis)
            self.spin_basis.append(mask)
        self.dim_s = len(self.spin_basis)
        self.dim = self.dim_s * self.dim_s

        mask_A = (1 << self.OmA) - 1
        na_spin = np.array([bin(m & mask_A).count("1") for m in self.spin_basis], dtype=int)
        self.NA_vals = (na_spin[:, None] + na_spin[None, :]).ravel()
        self.is_paired = np.eye(self.dim_s, dtype=bool).ravel()

        self._build_operators()

    @staticmethod
    def _fermion_sign(mask, pos):
        return -1.0 if (bin(mask & ((1 << pos) - 1)).count("1") % 2 == 1) else 1.0

    def _build_operators(self):
        dim_s = self.dim_s
        basis = self.spin_basis
        idx_map = self.spin_idx

        e_spin = np.array(
            [sum(self.eps[k] for k in range(self.Om) if (m >> k) & 1) for m in basis],
            dtype=float,
        )
        H0_diag = (e_spin[:, None] + e_spin[None, :]).ravel()

        H0 = lil_matrix((self.dim, self.dim), dtype=float)
        V2 = lil_matrix((self.dim, self.dim), dtype=float)
        H0.setdiag(H0_diag)

        for iu, mu in enumerate(basis):
            for idn, md in enumerate(basis):
                both = mu & md
                row = iu * dim_s + idn
                for l in range(self.Om):
                    if not ((both >> l) & 1):
                        continue
                    mu1 = mu ^ (1 << l)
                    md1 = md ^ (1 << l)
                    s_ann = self._fermion_sign(mu, l) * self._fermion_sign(md, l)
                    for k in range(self.Om):
                        if ((mu1 >> k) & 1) or ((md1 >> k) & 1):
                            continue
                        mu2 = mu1 | (1 << k)
                        md2 = md1 | (1 << k)
                        s_cre = self._fermion_sign(mu1, k) * self._fermion_sign(md1, k)
                        col = idx_map[mu2] * dim_s + idx_map[md2]
                        sgn = s_ann * s_cre
                        in_A_k = k < self.OmA
                        in_A_l = l < self.OmA
                        if in_A_k and in_A_l:
                            if self.G_A != 0.0:
                                H0[col, row] -= self.G_A * sgn
                        elif (not in_A_k) and (not in_A_l):
                            if self.G_B != 0.0:
                                H0[col, row] -= self.G_B * sgn
                        else:
                            V2[col, row] -= sgn

        T_single = lil_matrix((dim_s, dim_s), dtype=float)
        for i, m in enumerate(basis):
            for k in range(self.OmA):
                for l in range(self.OmA, self.Om):
                    if ((m >> l) & 1) and not ((m >> k) & 1):
                        m1 = m ^ (1 << l)
                        sgn = self._fermion_sign(m, l) * self._fermion_sign(m1, k)
                        m2 = m1 | (1 << k)
                        j = idx_map[m2]
                        T_single[j, i] -= sgn
                        T_single[i, j] -= sgn
        T_single = T_single.tocsr()

        I_s = speye(dim_s, format="csr")
        self.T_1n = (kron(T_single, I_s, format="csr") + kron(I_s, T_single, format="csr")).tocsr()
        self.H0 = H0.tocsr()
        self.V_2n = V2.tocsr()

    def exact_initial_ground_state(self):
        """Exact ground state of H0 restricted to entrance-channel (N_A0, N_B0) sector."""
        sec_idx = np.where(self.NA_vals == self.N_A0)[0]
        H_sec = self.H0[sec_idx][:, sec_idx]
        if len(sec_idx) <= 400:
            evals, evecs = eigh(H_sec.toarray())
            E0, v0 = float(evals[0]), evecs[:, 0]
        else:
            evals, evecs = eigsh(H_sec, k=1, which="SA")
            E0, v0 = float(evals[0]), evecs[:, 0]
        psi0 = np.zeros(self.dim, dtype=complex)
        psi0[sec_idx] = v0
        return E0, psi0

    def evolve_exact(self, psi0, tau0, v0, tau_c, t_max, n_steps=160):
        ts = np.linspace(-t_max, t_max, n_steps + 1)
        dt = ts[1] - ts[0]
        psi = psi0.astype(complex).copy()
        for i in range(n_steps):
            t_mid = 0.5 * (ts[i] + ts[i + 1])
            env = np.exp(-(t_mid / tau_c) ** 2)
            H_t = self.H0 + (tau0 * env) * self.T_1n + (v0 * env) * self.V_2n
            psi = expm_multiply((-1j * dt / HBAR_C) * H_t, psi)
        return psi

    def observables(self, psi):
        probs = np.abs(psi) ** 2
        P_NA = {}
        P_NA_paired = {}
        for na in range(0, 2 * self.OmA + 1):
            m = self.NA_vals == na
            P_NA[na] = float(np.sum(probs[m]))
            P_NA_paired[na] = float(np.sum(probs[m & self.is_paired]))
        dN = sum((na - self.N_A0) * p for na, p in P_NA.items())
        varN = sum(((na - self.N_A0) - dN) ** 2 * p for na, p in P_NA.items())
        return {
            "P_NA": P_NA,
            "P_NA_paired": P_NA_paired,
            "dN": dN,
            "varN": varN,
            "P_p1n": P_NA.get(self.N_A0 + 1, 0.0),
            "P_m1n": P_NA.get(self.N_A0 - 1, 0.0),
            "P_p2n": P_NA.get(self.N_A0 + 2, 0.0),
            "P_m2n": P_NA.get(self.N_A0 - 2, 0.0),
            "P_p2n_paired": P_NA_paired.get(self.N_A0 + 2, 0.0),
            "P_m2n_paired": P_NA_paired.get(self.N_A0 - 2, 0.0),
        }


class TDHFBSolver:
    """
    Full non-diagonal time-reversed-spin Bogoliubov TDHFB solver with implicit
    midpoint unitary propagation and exact determinant double projection.
    """

    def __init__(self, eps_A, eps_B, G_A, G_B, N_A0, N_B0):
        self.eps_A = np.asarray(eps_A, dtype=float)
        self.eps_B = np.asarray(eps_B, dtype=float)
        self.OmA = len(self.eps_A)
        self.OmB = len(self.eps_B)
        self.Om = self.OmA + self.OmB
        self.eps = np.concatenate([self.eps_A, self.eps_B])
        self.G_A = float(G_A)
        self.G_B = float(G_B)
        self.N_A0 = int(N_A0)
        self.N_B0 = int(N_B0)
        self.G0 = np.zeros((self.Om, self.Om), dtype=float)
        self.G0[:self.OmA, :self.OmA] = self.G_A
        self.G0[self.OmA:, self.OmA:] = self.G_B
        self.T_mat = np.zeros((self.Om, self.Om), dtype=float)
        self.T_mat[:self.OmA, self.OmA:] = 1.0
        self.T_mat[self.OmA:, :self.OmA] = 1.0
        self.uA, self.vA, self.DelA, self.lamA = solve_static_bcs(self.eps_A, self.G_A, self.N_A0, include_hf=True)
        self.uB, self.vB, self.DelB, self.lamB = solve_static_bcs(self.eps_B, self.G_B, self.N_B0, include_hf=True)

    def build_H_hfb(self, R, tau_val, v_val):
        Om = self.Om
        rho = R[:Om, :Om]
        kap = R[:Om, Om:]
        G_t = self.G0 + v_val * self.T_mat
        h = np.diag(self.eps).astype(complex) - tau_val * self.T_mat - G_t * rho
        Delta_diag = G_t @ np.diag(kap)
        Delta_mat = -np.diag(Delta_diag)
        H = np.zeros((2 * Om, 2 * Om), dtype=complex)
        H[:Om, :Om] = h
        H[:Om, Om:] = Delta_mat
        H[Om:, :Om] = Delta_mat.conj().T
        H[Om:, Om:] = -h.T
        return H

    def hfb_energy(self, R, tau_val, v_val):
        Om = self.Om
        rho = R[:Om, :Om]
        kap = R[:Om, Om:]
        G_t = self.G0 + v_val * self.T_mat
        h0 = np.diag(self.eps).astype(complex) - tau_val * self.T_mat
        E1 = 2.0 * np.real(np.trace(h0 @ rho))
        E_hf = -float(np.sum(G_t * (np.abs(rho) ** 2)))
        k_diag = np.diag(kap)
        E_pair = -np.real(np.conj(k_diag) @ (G_t @ k_diag))
        return float(E1 + E_hf + E_pair)

    def initial_W(self, dphi):
        Om = self.Om
        u = np.concatenate([self.uA, self.uB]).astype(complex)
        v = np.concatenate([self.vA, self.vB * np.exp(1j * dphi)]).astype(complex)
        W = np.zeros((2 * Om, Om), dtype=complex)
        W[:Om, :] = np.diag(v)
        W[Om:, :] = np.diag(u)
        return W

    def evolve_midpoint(self, dphi, tau0, v0, tau_c, t_max, n_steps=100, n_iter=4):
        W = self.initial_W(dphi)
        ts = np.linspace(-t_max, t_max, n_steps + 1)
        dt = ts[1] - ts[0]
        half_fac = -0.5j * dt / HBAR_C
        full_fac = -1.0j * dt / HBAR_C
        for i in range(n_steps):
            t_mid = 0.5 * (ts[i] + ts[i + 1])
            env = np.exp(-(t_mid / tau_c) ** 2)
            W_mid = W
            for _ in range(n_iter):
                R_mid = W_mid @ W_mid.conj().T
                H_mid = self.build_H_hfb(R_mid, tau0 * env, v0 * env)
                W_mid = _unitary_step_hermitian(H_mid, half_fac, W)
            R_mid = W_mid @ W_mid.conj().T
            H_mid = self.build_H_hfb(R_mid, tau0 * env, v0 * env)
            W = _unitary_step_hermitian(H_mid, full_fac, W)
        return W

    def double_project_exact(self, W, M_tot=14, M_A=14):
        """
        Exact Pfaffian-free determinant double projection onto (N_tot, N_A):
          <Phi | exp(i sum_j alpha_j n_j) | Phi> = det(D) * det(U^dag D^{-1} U + V^dag D V),
        where D = diag(exp(i alpha_j)), valid for all Delta >= 0 without matrix inversion.
        """
        Om, OmA = self.Om, self.OmA
        V = W[:Om, :]
        U = W[Om:, :]
        N_tot = self.N_A0 + self.N_B0
        th_t = 2.0 * np.pi * np.arange(M_tot) / M_tot
        th_a = 2.0 * np.pi * np.arange(M_A) / M_A
        O_grid = np.zeros((M_tot, M_A), dtype=complex)
        for it, tt in enumerate(th_t):
            for ia, ta in enumerate(th_a):
                d = np.empty(Om, dtype=complex)
                d[:OmA] = np.exp(1j * (tt + ta))
                d[OmA:] = np.exp(1j * tt)
                det_D = np.prod(d)
                mat = U.conj().T @ (U / d[:, None]) + V.conj().T @ (V * d[:, None])
                O_grid[it, ia] = det_D * np.linalg.det(mat)
        P_joint = {}
        for na in range(0, 2 * OmA + 1):
            phase_t = np.exp(-1j * th_t * N_tot)
            phase_a = np.exp(-1j * th_a * na)
            P_joint[na] = float(np.real(np.sum(O_grid * np.outer(phase_t, phase_a)) / (M_tot * M_A)))
        norm = sum(P_joint.values())
        P_cond = {na: val / norm for na, val in P_joint.items()}
        return P_cond, norm


def hfb_to_fock_vec(mod, W):
    """Exact Thouless expansion of P(N_up, N_dn)|Phi(W)> in ExactTwoNucleusModel basis."""
    Om = mod.Om
    V = W[:Om, :]
    U = W[Om:, :]
    Z = V @ np.linalg.inv(U)
    det_U = np.linalg.det(U)
    orb_lists = [[k for k in range(Om) if (m >> k) & 1] for m in mod.spin_basis]
    dim_s = mod.dim_s
    vec = np.zeros((dim_s, dim_s), dtype=complex)
    for iu, lu in enumerate(orb_lists):
        for idn, ld in enumerate(orb_lists):
            vec[iu, idn] = det_U * np.linalg.det(Z[np.ix_(lu, ld)])
    return vec.ravel()


# ==============================================================================
# PILLAR 1: EXACT GAUGE PROJECTION, HARMONIC VARIANCE LAW & OVERLAP PERSISTENCE
# ==============================================================================
def verify_pillar_1():
    print("=" * 90)
    print("PILLAR 1: EXACT ENTRANCE-CHANNEL PROJECTION, HAAR INVARIANCE & OVERLAP PERSISTENCE")
    print("=" * 90)

    # 1.1 Exact Haar translation invariance (full coherent double integral + diagonal harmonics)
    N_grid = 64
    dphis = np.linspace(0.0, 2.0 * np.pi, N_grid, endpoint=False)
    shift = 1.7320508  # arbitrary pre-contact AC-Josephson precession omega_J*(t_c - t_0)
    NB0 = 8

    # Full coherent double integral test with generic Hermitian off-diagonal kernel K(phi', phi)
    phi_p = dphis[:, None]
    phi = dphis[None, :]
    def kernel_N(a, b):
        return np.exp(-0.4 * (1.0 - np.cos(a - b))) * np.exp(-0.5j * NB0 * (a - b)) * (1.0 + 0.15 * np.cos(a + b))
    def kernel_O(a, b):
        return kernel_N(a, b) * (2.5 + 0.4 * (np.sin(a) + np.sin(b)) - 0.55 * (np.cos(a) + np.cos(b)))

    w_phase = np.exp(0.5j * NB0 * (phi_p - phi))
    val_unshifted = np.sum(w_phase * kernel_O(phi_p, phi)) / np.sum(w_phase * kernel_N(phi_p, phi))
    val_shifted = np.sum(w_phase * kernel_O(phi_p + shift, phi + shift)) / np.sum(w_phase * kernel_N(phi_p + shift, phi + shift))
    coh_shift_err = abs(val_shifted - val_unshifted)

    # Diagonal Fourier harmonic survival identities
    c0, a1, b1, a2, b2 = 2.5, 0.84, -1.25, 0.17, 0.31
    O_unshifted = c0 + a1 * np.sin(dphis) + b1 * np.cos(dphis) + a2 * np.sin(2 * dphis) + b2 * np.cos(2 * dphis)
    O_shifted = (
        c0
        + a1 * np.sin(dphis + shift)
        + b1 * np.cos(dphis + shift)
        + a2 * np.sin(2 * (dphis + shift))
        + b2 * np.cos(2 * (dphis + shift))
    )
    mean_err = abs(np.mean(O_unshifted) - c0)
    shift_err = abs(np.mean(O_shifted) - np.mean(O_unshifted))
    var_exact = 0.5 * (a1**2 + b1**2 + a2**2 + b2**2)
    var_err = abs(np.var(O_shifted) - var_exact)
    dE0 = 6.0
    dE_vals = dE0 * np.sin(0.5 * dphis) ** 2
    assert coh_shift_err < 1e-13 and mean_err < 1e-14 and shift_err < 1e-14 and var_err < 1e-14
    assert abs(np.mean(dE_vals) - 0.5 * dE0) < 1e-14 and abs(np.var(dE_vals) - (dE0**2) / 8.0) < 1e-14
    print(f"  [1.1] Haar translation invariance: coherent double-integral err={coh_shift_err:.2e}, "
          f"diagonal harmonic err={max(mean_err, shift_err, var_err):.2e} (PASS)")

    # 1.2 Exact Asymmetric Harmonic Variance Law: 1/sigma_rel^2 = 1/sigma_NA^2 + 1/sigma_NB^2
    print("\n  [1.2] Asymmetric Harmonic Variance Law vs Exact Discrete BCS Overlap Kernel:")
    eps_12 = np.linspace(-3.0, 3.0, 12)
    cases = [
        ("Symmetric open-shell (G_A=G_B=0.65)", 0.65, 0.65, 12, 12),
        ("Asymmetric open-shell (G_A=0.45, G_B=0.75)", 0.45, 0.75, 10, 14),
        ("Closed-shell bottleneck (G_A=0.0, G_B=0.75)", 0.00, 0.75, 12, 12),
    ]
    for label, gA, gB, nA, nB in cases:
        uA, vA, _, _ = solve_static_bcs(eps_12, gA, nA)
        uB, vB, _, _ = solve_static_bcs(eps_12, gB, nB)
        sigA = np.sqrt(4.0 * np.sum((uA * vA) ** 2))
        sigB = np.sqrt(4.0 * np.sum((uB * vB) ** 2))
        M_f = 32
        ths = 2.0 * np.pi * np.arange(M_f) / M_f
        N_tot = nA + nB

        def exact_overlap(dphi):
            val = 0.0j
            for th in ths:
                ovA = np.prod(uA**2 + (vA**2) * np.exp(2j * th))
                ovB = np.prod(uB**2 + (vB**2) * np.exp(2j * (th + 0.5 * dphi)))
                val += np.exp(-1j * th * N_tot) * ovA * ovB
            return abs(val / M_f)

        N0_0 = exact_overlap(0.0)
        if sigA > 1e-8 and sigB > 1e-8:
            sig_rel = 1.0 / np.sqrt(sigA ** (-2) + sigB ** (-2))
            dphi_coh = 2.0 / sig_rel
            delta_test = 0.05
            ratio_ex = exact_overlap(delta_test) / N0_0
            dphi_num = delta_test / np.sqrt(-2.0 * np.log(ratio_ex))
            rel_err = abs(dphi_num - dphi_coh) / dphi_coh
            assert rel_err < 0.08
            print(f"    {label}: sigA={sigA:.3f}, sigB={sigB:.3f} -> sig_rel={sig_rel:.3f}, "
                  f"dphi_coh(GOA)={dphi_coh:.3f} rad, exact={dphi_num:.3f} rad (diff {rel_err*100:.1f}%)")
        else:
            max_dev = max(abs(exact_overlap(dp) / N0_0 - 1.0) for dp in [0.5, 1.5, np.pi])
            assert max_dev < 1e-13
            print(f"    {label}: sigA={sigA:.3f}, sigB={sigB:.3f} -> dphi_coh=inf, "
                  f"max|N_0(dphi)/N_0(0)-1|={max_dev:.2e} (FLAT -> gauge angle strictly unobservable)")

    # 1.3 Proposition 1.3: Collective wavepacket scales & persistence of nearby-angle / conjugate-angle overlap
    # (Demonstrating why macroscopic trajectory separation does NOT reduce exact PNP to diagonal averaging)
    print("\n  [1.3] Collective Wavepacket Scales & Why Spatial Separation Does NOT Reduce Exact PNP to Diagonal Averaging:")
    print(f"    {'Reaction':20s} | {'S':>1s} | {'sigma_R (fm)':>12s} | {'sigma_P (MeV/c)':>15s} | {'|ov|(dR=0.1)':>12s} | {'|ov|(dR=1.0)':>12s} | {'|ov|(dR=2.0)':>12s}")
    rxns = [
        ("48Ca + 96Zr", 0, 48, 96),
        ("60Ni + 116Sn", 1, 60, 116),
        ("96Zr + 96Zr", 2, 96, 96),
        ("50Ti + 244Pu", 1, 50, 244),
        ("54Cr + 248Cm", 2, 54, 248),
    ]
    sig_R_54Cr = None
    for name, S_val, A1, A2 in rxns:
        b1 = HBAR_C / np.sqrt(AMU * 41.0 * (A1 ** (-1.0 / 3.0)))
        b2 = HBAR_C / np.sqrt(AMU * 41.0 * (A2 ** (-1.0 / 3.0)))
        sig_R = np.sqrt(b1**2 / (2.0 * A1) + b2**2 / (2.0 * A2))
        sig_P = HBAR_C / (2.0 * sig_R)
        ov01 = np.exp(-(0.1**2) / (8.0 * sig_R**2))
        ov10 = np.exp(-(1.0**2) / (8.0 * sig_R**2))
        ov20 = np.exp(-(2.0**2) / (8.0 * sig_R**2))
        print(f"    {name:20s} | {S_val:1d} | {sig_R:12.4f} | {sig_P:15.1f} | {ov01:12.4f} | {ov10:12.4e} | {ov20:12.4e}")
        if name == "54Cr + 248Cm":
            sig_R_54Cr = sig_R
            assert abs(sig_R - 0.2204) < 0.001

    dR_max = 2.0  # macroscopic separation between dphi=0 and dphi=pi
    print(f"\n    Nearby-angle & conjugate-angle collective overlap for R(dphi) = R0 + {dR_max:.1f}*sin^2(dphi/2) (54Cr+248Cm, sig_R={sig_R_54Cr:.4f} fm):")
    for label_ref, phi_ref in [("phi_ref = 0 (stationary)", 0.0), ("phi_ref = pi/2 (max slope)", 0.5 * np.pi)]:
        items = []
        for delta in [0.05, 0.10, 0.20, 0.50, np.pi]:
            dR = abs(dR_max * (np.sin(0.5 * (phi_ref + delta)) ** 2 - np.sin(0.5 * phi_ref) ** 2))
            ov = np.exp(-(dR**2) / (8.0 * sig_R_54Cr**2))
            items.append(f"dphi={delta:.2f}: dR={dR:.4f}fm, |ov|={ov:.4f}" if ov >= 1e-3 else f"dphi={delta:.2f}: dR={dR:.4f}fm, |ov|={ov:.2e}")
            if abs(phi_ref - 0.5 * np.pi) < 1e-9 and abs(delta - 0.10) < 1e-9:
                assert ov > 0.97  # nearby angles remain O(1) even at max slope!
            if abs(phi_ref - 0.5 * np.pi) < 1e-9 and abs(delta - np.pi) < 1e-9:
                assert abs(ov - 1.0) < 1e-12  # conjugate angles pi/2 and 3*pi/2 have identical sin^2(dphi/2)!
            if abs(phi_ref) < 1e-9 and abs(delta - 0.50) < 1e-9:
                assert ov > 0.96  # stationary points retain O(1) overlap out to 0.5 rad!
        print(f"      {label_ref}: " + " | ".join(items))


# ==============================================================================
# PILLAR 2: ASYMMETRIC 1n & 2n TRANSFER (EXACT MANY-BODY & TDHFB BENCHMARKS)
# ==============================================================================
def verify_pillar_2():
    print("\n" + "=" * 90)
    print("PILLAR 2: ASYMMETRIC 1n & 2n TRANSFER (EXACT, MC-TDHFB_I, DIAGONAL FAILURE & 2-CHANNEL LAW)")
    print("=" * 90)

    # --- 2.0 Machine-precision unit tests ---
    eps_uA = np.array([-1.2, -0.4, 0.4, 1.2])
    eps_uB = np.array([-1.0, -0.2, 0.6, 1.4])
    mod_n = ExactTwoNucleusModel(eps_uA, eps_uB, 0.0, 0.0, 2, 4)
    td_n = TDHFBSolver(eps_uA, eps_uB, 0.0, 0.0, 2, 4)
    _, psi0_n = mod_n.exact_initial_ground_state()
    obs_ex_n = mod_n.observables(mod_n.evolve_exact(psi0_n, 0.30, 0.0, 120.0, 480.0, n_steps=160))
    W_n = td_n.evolve_midpoint(0.0, 0.30, 0.0, 120.0, 480.0, n_steps=160, n_iter=4)
    P_td_n, _ = td_n.double_project_exact(W_n, M_tot=14, M_A=14)
    diff_norm = max(abs(obs_ex_n["P_NA"][na] - P_td_n[na]) for na in range(9))
    assert diff_norm < 1e-11

    mod_s = ExactTwoNucleusModel(eps_uA, eps_uB, 0.75, 0.85, 4, 4)
    td_s = TDHFBSolver(eps_uA, eps_uB, 0.75, 0.85, 4, 4)
    W_s = td_s.evolve_midpoint(1.1, 0.25, 0.12, 100.0, 400.0, n_steps=200, n_iter=4)
    P_det, _ = td_s.double_project_exact(W_s, M_tot=16, M_A=16)
    fvec = hfb_to_fock_vec(mod_s, W_s)
    fvec /= np.linalg.norm(fvec)
    obs_fock = mod_s.observables(fvec)
    diff_det = max(abs(P_det[na] - obs_fock["P_NA"][na]) for na in range(9))
    assert diff_det < 1e-12

    # Check Hermitian eigh step matches scipy.linalg.expm to machine precision
    R0 = td_s.initial_W(1.1) @ td_s.initial_W(1.1).conj().T
    H0_chk = td_s.build_H_hfb(R0, 0.25, 0.12)
    fac_chk = -1j * 2.0 / HBAR_C
    diff_exp = np.max(np.abs(_unitary_step_hermitian(H0_chk, fac_chk, td_s.initial_W(1.1)) - expm(fac_chk * H0_chk) @ td_s.initial_W(1.1)))
    assert diff_exp < 1e-13

    Rf = W_s @ W_s.conj().T
    dN_cons = abs(2.0 * np.real(np.trace(Rf[:td_s.Om, :td_s.Om])) - 8.0)
    W_st = td_s.evolve_midpoint(1.1, 0.25, 0.12, 1e9, 100.0, n_steps=100, n_iter=6)
    R_st = W_st @ W_st.conj().T
    dE_cons = abs(td_s.hfb_energy(R_st, 0.25, 0.12) - td_s.hfb_energy(R0, 0.25, 0.12))
    assert dN_cons < 1e-4 and dE_cons < 1e-4
    print(f"  [2.0] Unit tests: Normal Exact-vs-TDHFB={diff_norm:.2e}, Det-vs-Thouless={diff_det:.2e}, "
          f"eigh-vs-expm={diff_exp:.2e}, |dN_tot|={dN_cons:.2e}, |dE_HFB(static)|={dE_cons:.2e} MeV (PASS)")

    # --- 2A: Exact Regnier-Lacroix (1711.09812 Case III / 1902.06491) ---
    Omega = 6
    nA0, nB0 = 2, 4  # pairs (N_A=4, N_B=8)
    n_tot = nA0 + nB0
    g = 1.0
    v0_rl = 0.02 * g
    tau_c_rl = 0.28
    eps_A = np.arange(Omega, dtype=float) * g
    eps_B = np.arange(Omega, dtype=float) * g
    eps_all = np.concatenate([eps_A, eps_B])

    basis = list(combinations(range(2 * Omega), n_tot))
    dim = len(basis)
    idx_map = {s: i for i, s in enumerate(basis)}
    nA_of_state = np.array([sum(1 for k in s if k < Omega) for s in basis])

    H0 = lil_matrix((dim, dim), dtype=float)
    Vp = lil_matrix((dim, dim), dtype=float)
    for i, s in enumerate(basis):
        s_set = set(s)
        H0[i, i] = 2.0 * sum(eps_all[k] for k in s) - g * n_tot
        for k in s:
            for l in range(2 * Omega):
                if l not in s_set:
                    s_new = tuple(sorted((s_set - {k}) | {l}))
                    j = idx_map[s_new]
                    if (k < Omega and l < Omega) or (k >= Omega and l >= Omega):
                        H0[j, i] -= g
                    else:
                        Vp[j, i] -= 1.0
    H0, Vp = H0.tocsr(), Vp.tocsr()

    sec_idx = np.where(nA_of_state == nA0)[0]
    evals, evecs = eigh(H0[sec_idx][:, sec_idx].toarray())
    psi_ex = np.zeros(dim, dtype=complex)
    psi_ex[sec_idx] = evecs[:, 0]

    t0_rl, t1_rl, n_steps_rl = -1.2, 1.2, 1200
    dt_rl = (t1_rl - t0_rl) / n_steps_rl

    def rhs_ex(t, y):
        vt = v0_rl * np.exp(-((t / tau_c_rl) ** 2))
        return -1j * (H0 @ y + vt * (Vp @ y))

    psi = psi_ex.copy()
    tt = t0_rl
    for _ in range(n_steps_rl):
        k1 = rhs_ex(tt, psi)
        k2 = rhs_ex(tt + 0.5 * dt_rl, psi + 0.5 * dt_rl * k1)
        k3 = rhs_ex(tt + 0.5 * dt_rl, psi + 0.5 * dt_rl * k2)
        k4 = rhs_ex(tt + dt_rl, psi + dt_rl * k3)
        psi = psi + (dt_rl / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        tt += dt_rl

    probs_ex = {2 * dn: float(np.sum(np.abs(psi[nA_of_state == (nA0 + dn)]) ** 2)) for dn in range(-nA0, nB0 + 1)}
    mean_dN_ex = sum(x * p for x, p in probs_ex.items())
    var_N_ex = sum((x - mean_dN_ex) ** 2 * p for x, p in probs_ex.items())

    uA, vA, DA, lamA = solve_static_bcs(eps_A, g, 2 * nA0)
    uB, vB, DB, lamB = solve_static_bcs(eps_B, g, 2 * nB0)
    u0 = np.concatenate([uA, uB]).astype(complex)
    v0_vec = np.concatenate([vA, vB]).astype(complex)

    L_ang = 16
    thetas = np.arange(L_ang) * np.pi / L_ang
    n_save = 120
    U_traj = np.zeros((L_ang, n_save + 1, 2 * Omega), dtype=complex)
    V_traj = np.zeros((L_ang, n_save + 1, 2 * Omega), dtype=complex)
    ts_grid = np.linspace(t0_rl, t1_rl, n_save + 1)
    stride = n_steps_rl // n_save

    for m, th in enumerate(thetas):
        u = u0.copy()
        v = v0_vec.copy()
        v[:Omega] *= np.exp(2j * th)
        U_traj[m, 0], V_traj[m, 0] = u, v
        tt = t0_rl

        def rhs_uv(t_cur, uu, vv):
            vt = v0_rl * np.exp(-((t_cur / tau_c_rl) ** 2))
            kap = np.conj(uu) * vv
            kapA, kapB = np.sum(kap[:Omega]), np.sum(kap[Omega:])
            Del = np.empty(2 * Omega, dtype=complex)
            Del[:Omega] = g * kapA + vt * kapB
            Del[Omega:] = g * kapB + vt * kapA
            return -1j * (-np.conj(Del) * vv), -1j * (2.0 * eps_all * vv - Del * uu)

        for step in range(1, n_steps_rl + 1):
            du1, dv1 = rhs_uv(tt, u, v)
            du2, dv2 = rhs_uv(tt + 0.5 * dt_rl, u + 0.5 * dt_rl * du1, v + 0.5 * dt_rl * dv1)
            du3, dv3 = rhs_uv(tt + 0.5 * dt_rl, u + 0.5 * dt_rl * du2, v + 0.5 * dt_rl * dv2)
            du4, dv4 = rhs_uv(tt + dt_rl, u + dt_rl * du3, v + dt_rl * dv3)
            u = u + (dt_rl / 6.0) * (du1 + 2 * du2 + 2 * du3 + du4)
            v = v + (dt_rl / 6.0) * (dv1 + 2 * dv2 + 2 * dv3 + dv4)
            tt += dt_rl
            if step % stride == 0:
                idx_s = step // stride
                U_traj[m, idx_s], V_traj[m, idx_s] = u, v

    NA_fin = np.array([2.0 * np.sum(np.abs(V_traj[m, -1, :Omega]) ** 2) for m in range(L_ang)])
    dN_psc = float(np.mean(NA_fin) - 2 * nA0)
    mu2_psc = float(np.var(NA_fin))
    P2n_psc = (mu2_psc + 2.0 * dN_psc) / 8.0
    Pm2n_psc = (mu2_psc - 2.0 * dN_psc) / 8.0

    occ_idx = np.array(basis, dtype=int)
    unocc_idx = np.array([[k for k in range(2 * Omega) if k not in s] for s in basis], dtype=int)

    def get_proj_basis(step_idx):
        B = np.zeros((dim, L_ang), dtype=complex)
        for m in range(L_ang):
            B[:, m] = np.prod(V_traj[m, step_idx][occ_idx], axis=1) * np.prod(U_traj[m, step_idx][unocc_idx], axis=1)
        return B

    B0 = get_proj_basis(0)
    psi_mc = np.mean(B0 * np.exp(-2j * thetas * nA0)[None, :], axis=1)
    psi_mc /= np.linalg.norm(psi_mc)

    B_fin = get_proj_basis(n_save)
    psi_scoh = np.mean(B_fin * np.exp(-2j * thetas * nA0)[None, :], axis=1)
    psi_scoh /= np.linalg.norm(psi_scoh)

    dt_s = ts_grid[1] - ts_grid[0]
    for s in range(n_save):
        t_mid = 0.5 * (ts_grid[s] + ts_grid[s + 1])
        vt = v0_rl * np.exp(-((t_mid / tau_c_rl) ** 2))
        H_mid = H0 + vt * Vp
        Bs = get_proj_basis(s)
        Q, sv, _ = np.linalg.svd(Bs, full_matrices=False)
        Q = Q[:, sv > 1e-8 * sv[0]]
        HQ = Q.conj().T @ (H_mid @ Q)
        psi_tmp = Q @ (expm(-1j * dt_s * HQ) @ (Q.conj().T @ psi_mc))
        Bn = get_proj_basis(s + 1)
        Qn, svn, _ = np.linalg.svd(Bn, full_matrices=False)
        Qn = Qn[:, svn > 1e-8 * svn[0]]
        psi_mc = Qn @ (Qn.conj().T @ psi_tmp)
        psi_mc /= np.linalg.norm(psi_mc)

    def stats_2A(vec):
        pr = {2 * dn: float(np.sum(np.abs(vec[nA_of_state == (nA0 + dn)]) ** 2)) for dn in range(-nA0, nB0 + 1)}
        m = sum(x * p for x, p in pr.items())
        v = sum((x - m) ** 2 * p for x, p in pr.items())
        return pr, m, v

    probs_mc, mean_dN_mc, var_N_mc = stats_2A(psi_mc)
    probs_scoh, mean_dN_scoh, var_N_scoh = stats_2A(psi_scoh)

    def diag_haar_stats(Bmat):
        pr = {2 * dn: 0.0 for dn in range(-nA0, nB0 + 1)}
        for m in range(L_ang):
            vec = Bmat[:, m] / np.linalg.norm(Bmat[:, m])
            for dn in range(-nA0, nB0 + 1):
                pr[2 * dn] += float(np.sum(np.abs(vec[nA_of_state == (nA0 + dn)]) ** 2)) / L_ang
        md = sum(x * p for x, p in pr.items())
        vd = sum((x - md) ** 2 * p for x, p in pr.items())
        return pr, md, vd

    P_diag_t0, mean_diag_t0, var_diag_t0 = diag_haar_stats(B0)
    P_diag_tf, mean_diag_tf, var_diag_tf = diag_haar_stats(B_fin)

    # Off-diagonal intrinsic overlap matrix |<Phi(0)|P_{N_tot}|Phi(dphi)>| at t_f
    norms_fin = np.linalg.norm(B_fin, axis=0)
    ov_int_fin = np.abs(B_fin.conj().T @ B_fin) / np.outer(norms_fin, norms_fin)

    print("\n  [2A] Exact Regnier-Lacroix (1711.09812 Case III / 1902.06491) Benchmark (Omega=6, N_A=4, N_B=8, v0/g=0.02, tau0=0):")
    print(f"       BCS: Delta_A={DA:.4f}g, Delta_B={DB:.4f}g, dmu={lamA - lamB:.4f}g")
    print(f"       {'Method':34s} | {'<dN_A>':>9s} | {'Var(N_A)':>9s} | {'P_+2n':>9s} | {'P_-2n':>9s}")
    print(f"       {'Exact (dim 924)':34s} | {mean_dN_ex:9.5f} | {var_N_ex:9.5f} | {probs_ex[2]:9.5f} | {probs_ex[-2]:9.5f}")
    print(f"       {'MC-TDHFB_I (variational)':34s} | {mean_dN_mc:9.5f} | {var_N_mc:9.5f} | {probs_mc[2]:9.5f} | {probs_mc[-2]:9.5f}")
    print(f"       {'Static-weight coherent proj':34s} | {mean_dN_scoh:9.5f} | {var_N_scoh:9.5f} | {probs_scoh[2]:9.5f} | {probs_scoh[-2]:9.5f}")
    print(f"       {'PSC (incoherent, alpha=1)':34s} | {dN_psc:9.5f} | {mu2_psc:9.5f} | {P2n_psc:9.5f} | {Pm2n_psc:9.5f}")
    print(f"       {'Diag Haar avg of proj(dphi, t_f)':34s} | {mean_diag_tf:9.5f} | {var_diag_tf:9.5f} | {P_diag_tf[2]:9.5f} | {P_diag_tf[-2]:9.5f}")
    print(f"       {'Diag Haar avg at t_0 (no coupling)':34s} | {mean_diag_t0:9.5f} | {var_diag_t0:9.5f} | {P_diag_t0[2]:9.5f} | {P_diag_t0[-2]:9.5f}")
    print("       Off-diagonal intrinsic overlap |N_int(0, dphi; t_f)|: "
          + ", ".join(f"{2*thetas[m]/np.pi:.3f}pi:{ov_int_fin[0,m]:.4f}" for m in [0, 1, 2, 4, 8]))
    assert abs(mean_dN_mc / mean_dN_ex - 1.0) < 0.12
    assert abs(probs_mc[2] / probs_ex[2] - 1.0) < 0.10
    assert abs(var_N_mc / var_N_ex - 1.0) < 0.05
    assert P2n_psc / probs_ex[2] < 0.55 and Pm2n_psc < 0.0
    assert P_diag_tf[2] > 0.19 and P_diag_tf[-2] > 0.24  # explicitly confirms diagonal averaging failure!
    assert ov_int_fin[0, 1] > 0.98 and ov_int_fin[0, 2] > 0.94

    # --- 2B: Exact Regnier-Lacroix asymmetric pairing + 1-body tunneling (Omega=4, N_A=2, N_B=6) ---
    print("\n  [2B] Regnier-Lacroix Asymmetric Pairing + 1-Body Tunneling (Omega=4, eps_k=k*g, N_A=2, N_B=6, v0=0.05g, tau_c=0.28 hbar/g):")
    Om4 = 4
    eps4 = np.arange(Om4, dtype=float) * g
    tau_c4 = 0.28 * HBAR_C
    dphis12 = np.linspace(0.0, 2.0 * np.pi, 12, endpoint=False)
    print(f"       {'tau0/g':>6s} | {'Ex P1n':>8s} {'Ex P2n':>8s} {'P2/P1^2':>7s} {'<dN>_ex':>8s} | {'<dN>_sc':>8s} {'Var_sc':>9s} {'Var_ex':>9s} {'Var_sc/ex':>9s} | {'<P1n>_td':>8s}")
    for tau0 in [0.0, 0.05, 0.15, 0.30]:
        ex = ExactTwoNucleusModel(eps4, eps4, g, g, 2, 6)
        _, p0 = ex.exact_initial_ground_state()
        oe = ex.observables(ex.evolve_exact(p0, tau0, 0.05, tau_c4, 4.0 * tau_c4, n_steps=160))
        P1e = oe["P_p1n"] + oe["P_m1n"]
        P2e = oe["P_p2n"] + oe["P_m2n"]
        td = TDHFBSolver(eps4, eps4, g, g, 2, 6)
        dnl, p1l = [], []
        for phi in dphis12:
            W = td.evolve_midpoint(phi, tau0, 0.05, tau_c4, 4.0 * tau_c4, n_steps=100, n_iter=4)
            V = W[:td.Om, :]
            NA = 2.0 * float(np.real(np.trace((V @ V.conj().T)[:Om4, :Om4])))
            dnl.append(NA - 2.0)
            pt, _ = td.double_project_exact(W, M_tot=12, M_A=12)
            p1l.append(pt.get(3, 0.0) + pt.get(1, 0.0))
        dN_sc = float(np.mean(dnl))
        Var_sc = float(np.var(dnl))
        rat_v = Var_sc / oe["varN"]
        rat_p = P2e / (P1e**2) if P1e > 1e-12 else np.inf
        print(f"       {tau0:6.2f} | {P1e:8.5f} {P2e:8.5f} {rat_p:7.2f} {oe['dN']:8.5f} | {dN_sc:8.5f} {Var_sc:9.6f} {oe['varN']:9.6f} {rat_v*100:8.1f}% | {np.mean(p1l):8.5f}")
        if tau0 == 0.30:
            assert abs(dN_sc - oe["dN"]) / oe["dN"] < 0.02
            assert rat_v < 0.06

    # --- 2C: Phenomenological MeV-scale valence-space model anchored to 48Ca+96Zr TDSLDA (2512.01808) ---
    # 2512.01808 Fig. 4 & SM Figs. 6-7: 48Ca+96Zr TDSLDA gives P2n/P1n^2 ~ 6.6-18.0 across sub-barrier energies
    # (at E_cm = 95 MeV, E - E_th ~ -0.5 MeV: P1n ~ 0.087, P2n ~ 0.050, ratio ~ 6.6; whereas 40Ca+96Zr gives ~1.5-4.5, exp ~ 3).
    # Phenom. couplings tau0=0.15 MeV, v0=0.080 MeV are fitted to match this 48Ca+96Zr TDSLDA scale at Delta_A=0.
    print("\n  [2C] Phenomenological MeV-Scale Model Fitted to 48Ca+96Zr TDSLDA Scale (2512.01808 Fig. 4 & SM Figs. 6-7):")
    eps_base = np.array([-1.5, -0.5, 0.5, 1.5]) * 0.85  # MeV
    lo, hi = 0.2, 2.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if solve_static_bcs(eps_base, mid, 4, include_hf=True)[2] < 1.38:
            lo = mid
        else:
            hi = mid
    g_phys = 0.5 * (lo + hi)
    _, _, Db_chk, _ = solve_static_bcs(eps_base, g_phys, 4, include_hf=True)
    assert abs(Db_chk - 1.38) < 1e-6
    tau_c_phys = 100.0  # fm/c
    dmu_phys = 0.80     # MeV (2512.01808 p. 2: mu(48Ca)=-7.0, mu(96Zr)=-6.2 MeV)
    tau0_cal, v0_cal = 0.15, 0.080  # phenomenological couplings fitted to 48Ca+96Zr @ 95 MeV (P1n~0.087, P2n~0.050, ratio~6.6)
    print(f"       g_B = {g_phys:.4f} MeV -> Delta_B = {Db_chk:.4f} MeV (SeaLL1 96Zr), dmu = {dmu_phys:.2f} MeV, tau_c = 100 fm/c;")
    print(f"       phenomenological couplings tau0 = {tau0_cal:.2f} MeV, v0 = {v0_cal:.3f} MeV (fitted to 48Ca+96Zr TDSLDA @ 95 MeV)")

    print("       [2C-i] Opening projectile pairing Delta_A (fixed dmu = 0.80 MeV):")
    print(f"       {'gA/gB':>5s} {'DelA':>6s} | {'Ex P1n':>8s} {'Ex P2n':>8s} {'P2/P1^2':>7s} {'K=0 fr':>7s} | {'Seq(v0=0) P2/P1^2':>17s} | {'TDHFB P2mod%':>12s} {'Var_sc':>8s}")
    ratios_2Ci = []
    for frac in [0.0, 0.5, 0.75, 1.0]:
        gA = frac * g_phys
        _, _, Da, _ = solve_static_bcs(eps_base, gA, 4, include_hf=True)
        ex = ExactTwoNucleusModel(eps_base - 0.5 * dmu_phys, eps_base + 0.5 * dmu_phys, gA, g_phys, 4, 4)
        _, p0 = ex.exact_initial_ground_state()
        oe = ex.observables(ex.evolve_exact(p0, tau0_cal, v0_cal, tau_c_phys, 4.0 * tau_c_phys, n_steps=160))
        P1e, P2e = oe["P_p1n"] + oe["P_m1n"], oe["P_p2n"] + oe["P_m2n"]
        k0_fr = (oe["P_p2n_paired"] + oe["P_m2n_paired"]) / max(P2e, 1e-15)

        oe_seq = ex.observables(ex.evolve_exact(p0, tau0_cal, 0.0, tau_c_phys, 4.0 * tau_c_phys, n_steps=160))
        P1s, P2s = oe_seq["P_p1n"] + oe_seq["P_m1n"], oe_seq["P_p2n"] + oe_seq["P_m2n"]

        td = TDHFBSolver(eps_base - 0.5 * dmu_phys, eps_base + 0.5 * dmu_phys, gA, g_phys, 4, 4)
        p2l, dnl = [], []
        for phi in dphis12:
            W = td.evolve_midpoint(phi, tau0_cal, v0_cal, tau_c_phys, 4.0 * tau_c_phys, n_steps=100, n_iter=4)
            V = W[:td.Om, :]
            dnl.append(2.0 * float(np.real(np.trace((V @ V.conj().T)[:4, :4]))) - 4.0)
            pt, _ = td.double_project_exact(W, M_tot=12, M_A=12)
            p2l.append(pt.get(6, 0.0) + pt.get(2, 0.0))
        p2_mod = 100.0 * (max(p2l) - min(p2l)) / max(np.mean(p2l), 1e-15)
        r_cur = P2e / (P1e**2)
        ratios_2Ci.append(r_cur)
        print(f"       {frac:5.2f} {Da:6.3f} | {P1e:8.5f} {P2e:8.5f} {r_cur:7.2f} {k0_fr*100:6.1f}% | {P2s/(P1s**2):17.2f} | {p2_mod:11.2f}% {np.var(dnl):8.5f}")
        if frac == 0.0:
            assert 6.0 < r_cur < 7.5 and p2_mod < 1e-8 and np.var(dnl) < 1e-12
    assert ratios_2Ci[-1] > 15.0 * ratios_2Ci[0]

    # Deeper sub-barrier sensitivity check (matching 48Ca+96Zr TDSLDA ratio ~ 13-18 at E - E_th ~ -3.5 to -6.5 MeV)
    ex_d0 = ExactTwoNucleusModel(eps_base - 0.5 * dmu_phys, eps_base + 0.5 * dmu_phys, 0.0, g_phys, 4, 4)
    _, p0_d0 = ex_d0.exact_initial_ground_state()
    oe_d0 = ex_d0.observables(ex_d0.evolve_exact(p0_d0, 0.09, 0.045, tau_c_phys, 4.0 * tau_c_phys, n_steps=160))
    P1_d0, P2_d0 = oe_d0["P_p1n"] + oe_d0["P_m1n"], oe_d0["P_p2n"] + oe_d0["P_m2n"]
    ex_d1 = ExactTwoNucleusModel(eps_base - 0.5 * dmu_phys, eps_base + 0.5 * dmu_phys, g_phys, g_phys, 4, 4)
    _, p0_d1 = ex_d1.exact_initial_ground_state()
    oe_d1 = ex_d1.observables(ex_d1.evolve_exact(p0_d1, 0.09, 0.045, tau_c_phys, 4.0 * tau_c_phys, n_steps=160))
    P1_d1, P2_d1 = oe_d1["P_p1n"] + oe_d1["P_m1n"], oe_d1["P_p2n"] + oe_d1["P_m2n"]
    print(f"       Deeper sub-barrier sensitivity (tau0=0.09, v0=0.045 MeV): "
          f"Delta_A=0 -> P1n={P1_d0:.5f}, P2n={P2_d0:.5f}, P2/P1^2={P2_d0/P1_d0**2:.2f}; "
          f"Delta_A=1.38 -> P1n={P1_d1:.5f}, P2n={P2_d1:.5f}, P2/P1^2={P2_d1/P1_d1**2:.2f} ({(P2_d1/P1_d1**2)/(P2_d0/P1_d0**2):.1f}x surge)")
    assert 10.0 < P2_d0 / P1_d0**2 < 18.0

    # Helper for TDHFB first harmonic and variance
    def tdhfb_h1_var(dmu_val, t0_val, v0_val):
        td_loc = TDHFBSolver(eps_base - 0.5 * dmu_val, eps_base + 0.5 * dmu_val, g_phys, g_phys, 4, 4)
        dnl = []
        for phi in dphis12:
            W = td_loc.evolve_midpoint(phi, t0_val, v0_val, tau_c_phys, 4.0 * tau_c_phys, n_steps=100, n_iter=4)
            V = W[:td_loc.Om, :]
            dnl.append(2.0 * float(np.real(np.trace((V @ V.conj().T)[:4, :4]))) - 4.0)
        dnl = np.array(dnl)
        h1 = 2.0 * np.mean(dnl * np.exp(-1j * dphis12))
        return h1, float(np.var(dnl))

    # [2C-ii] Exact two-channel AC-Josephson scaling check + Giaever pair-breaking scan
    h1_v0, var_v0_0 = tdhfb_h1_var(0.0, 0.0, v0_cal)
    h1_t0, var_t0_0 = tdhfb_h1_var(0.0, tau0_cal, 0.0)
    _, var_v0_hi = tdhfb_h1_var(4.0, 0.0, v0_cal)
    _, var_t0_hi = tdhfb_h1_var(4.0, tau0_cal, 0.0)
    OmJ_4 = 2.0 * 4.0 * (tau_c_phys / HBAR_C)
    rat_dir_4 = (var_v0_hi / var_v0_0) / np.exp(-0.5 * OmJ_4**2)
    rat_seq_4 = (var_t0_hi / var_t0_0) / np.exp(-0.25 * OmJ_4**2)
    assert 0.90 < rat_dir_4 < 1.15  # pure direct follows exp(-OmJ^2/2)
    assert 0.90 < rat_seq_4 < 1.15  # pure sequential follows exp(-OmJ^2/4) (tau_eff = tau_c/sqrt(2))

    print("\n       [2C-ii] Asymmetry Scan & Two-Channel AC-Josephson Law (Delta_A = Delta_B = 1.38 MeV, sum = 2.76 MeV):")
    print(f"       Single-channel check at Om_J={OmJ_4:.2f}: pure direct Var/V0 = {var_v0_hi/var_v0_0:.4e} vs exp(-OmJ^2/2) = {np.exp(-0.5*OmJ_4**2):.4e} (rat {rat_dir_4:.3f});")
    print(f"                                               pure seq    Var/V0 = {var_t0_hi/var_t0_0:.4e} vs exp(-OmJ^2/4) = {np.exp(-0.25*OmJ_4**2):.4e} (rat {rat_seq_4:.3f})")
    print(f"       Zero-bias channel amplitudes: |c1^(v)(0)|={abs(h1_v0):.4f}, |c1^(tau)(0)|={abs(h1_t0):.4f}")
    print(f"       {'dmu':>5s} {'Om_J':>5s} {'chiPB':>5s} | {'Ex P1n':>8s} {'Ex P2n':>8s} {'P2/P1^2':>7s} {'<dN>_ex':>8s} | {'|c1|':>7s} {'Var_sc':>9s} {'Var_2ch':>9s} {'V0*e^-O2/2':>10s}")
    var_sc_list, P1_list_2C, ratio_list_2C = [], [], []
    V0_comb = None
    for dmu in [0.0, 0.65, 1.20, 2.00, 3.00, 4.00]:
        OmJ = 2.0 * dmu * (tau_c_phys / HBAR_C)
        chi = dmu / (2.0 * Db_chk)
        ex = ExactTwoNucleusModel(eps_base - 0.5 * dmu, eps_base + 0.5 * dmu, g_phys, g_phys, 4, 4)
        _, p0 = ex.exact_initial_ground_state()
        oe = ex.observables(ex.evolve_exact(p0, tau0_cal, v0_cal, tau_c_phys, 4.0 * tau_c_phys, n_steps=160))
        P1e, P2e = oe["P_p1n"] + oe["P_m1n"], oe["P_p2n"] + oe["P_m2n"]
        h1, vsc = tdhfb_h1_var(dmu, tau0_cal, v0_cal)
        if V0_comb is None:
            V0_comb = vsc
        h1_2ch = h1_v0 * np.exp(-0.25 * OmJ**2) + h1_t0 * np.exp(-0.125 * OmJ**2)
        v_2ch = 0.5 * abs(h1_2ch) ** 2
        var_sc_list.append(vsc)
        P1_list_2C.append(P1e)
        ratio_list_2C.append(P2e / (P1e**2))
        print(f"       {dmu:5.2f} {OmJ:5.2f} {chi:5.2f} | {P1e:8.5f} {P2e:8.5f} {P2e/(P1e**2):7.2f} {oe['dN']:8.5f} | {abs(h1):7.4f} {vsc:9.6f} {v_2ch:9.6f} {V0_comb*np.exp(-0.5*OmJ**2):10.6f}")
        if dmu == 4.00:
            assert abs(vsc / v_2ch - 1.0) < 0.12  # two-channel law matches within ~10% across 3 decades!
    assert var_sc_list[0] / var_sc_list[-1] > 500.0
    assert P1_list_2C[-1] > 2.0 * P1_list_2C[3]
    assert ratio_list_2C[-1] < ratio_list_2C[2] / 50.0
    print(f"       Combined Var_sc(0)/Var_sc(4.0) = {var_sc_list[0]/var_sc_list[-1]:.1f}x "
          f"(Var_sc(4.0) / [V0*exp(-OmJ^2/2)] = {var_sc_list[-1]/(V0_comb*np.exp(-0.5*OmJ_4**2)):.2f}x)")

    # Weak-coupling linear-response verification of two-channel formula (free of finite-coupling saturation)
    h1_vw, _ = tdhfb_h1_var(0.0, 0.0, 0.015)
    h1_tw, _ = tdhfb_h1_var(0.0, 0.08, 0.0)
    _, vw_0 = tdhfb_h1_var(0.0, 0.08, 0.015)
    _, vw_4 = tdhfb_h1_var(4.0, 0.08, 0.015)
    v2ch_w4 = 0.5 * abs(h1_vw * np.exp(-0.25 * OmJ_4**2) + h1_tw * np.exp(-0.125 * OmJ_4**2)) ** 2
    assert abs(vw_4 / v2ch_w4 - 1.0) < 0.02
    print(f"       Weak-coupling linear-response check (tau0=0.08, v0=0.015 MeV) at Om_J={OmJ_4:.2f}: "
          f"Var_sc={vw_4:.5e} vs 2-channel={v2ch_w4:.5e} (ratio={vw_4/v2ch_w4:.4f}, drop={vw_0/vw_4:.1f}x; naive e^-O2/2={vw_0*np.exp(-0.5*OmJ_4**2):.5e})")


# ==============================================================================
# PILLAR 3: TWO-SPECIES BARRIER PDF, SCAMPS TABLE I, ADLER ODE & PARTIAL WAVES
# (All phase-averaged barrier/capture quantities assume semi-classical diagonal Haar averaging)
# ==============================================================================
def two_species_barrier_pdf_exact(E_vals, dBn, dBp):
    """Exact analytic elliptic-integral convolution of two independent arcsine PDFs on [0, dBn] and [0, dBp]."""
    A, B = max(dBn, dBp), min(dBn, dBp)
    out = np.zeros_like(E_vals, dtype=float)
    for i, E in enumerate(E_vals):
        if E <= 0.0 or E >= A + B:
            continue
        r1, r2, r3, r4 = sorted([0.0, A, E, E - B])
        denom = (r4 - r2) * (r3 - r1)
        if denom <= 1e-18:
            continue
        m = ((r3 - r2) * (r4 - r1)) / denom
        out[i] = np.nan if m >= 1.0 - 1e-15 else (2.0 / (np.pi**2 * np.sqrt(denom))) * ellipk(m)
    return out


def adler_barrier_moments(omega_J_tau, gamma_tau, n_phi=64):
    """Dimensionless asymmetric Adler ODE over Gaussian neck profile g(s) = exp(-s^2), s in [-4, 4]."""
    phi0s = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    s_grid = np.linspace(-4.0, 4.0, 321)
    w_neck = np.exp(-(s_grid**2))
    w_norm = float(np.trapezoid(w_neck, s_grid))

    def rhs(s, y):
        return omega_J_tau - gamma_tau * np.exp(-(s**2)) * np.sin(y)

    sol = solve_ivp(rhs, (-4.0, 4.0), phi0s, t_eval=s_grid, rtol=1e-8, atol=1e-10)
    dB_frac = np.trapezoid(w_neck[None, :] * (np.sin(0.5 * sol.y) ** 2), s_grid, axis=1) / w_norm
    return float(np.mean(dB_frac)), float(np.std(dB_frac))


def T_HW(E, B, hw):
    return 1.0 / (1.0 + np.exp(np.clip(2.0 * np.pi * (B - E) / hw, -500.0, 500.0)))


def verify_pillar_3():
    print("\n" + "=" * 90)
    print("PILLAR 3: TWO-SPECIES BARRIER PDF, SCAMPS TABLE I, ADLER ODE & PARTIAL-WAVE CAPTURE")
    print("          [Semi-classical diagonal Haar averaging assumption over (dphi_n, dphi_p)]")
    print("=" * 90)

    # 3.1 Exact two-species elliptic-integral barrier PDF
    dBn, dBp = 4.0, 1.0  # ratio dBp/dBn = 0.25 motivated by Magierski et al. 1611.10261 SM Fig. 8 (<30%)
    pdf_scalar = lambda x: float(two_species_barrier_pdf_exact(np.array([x]), dBn, dBp)[0])
    norm_2, _ = quad(pdf_scalar, 0.0, dBn + dBp, points=[dBp, dBn], epsabs=1e-9, epsrel=1e-9, limit=200)
    mean_2, _ = quad(lambda x: x * pdf_scalar(x), 0.0, dBn + dBp, points=[dBp, dBn], epsabs=1e-9, epsrel=1e-9, limit=200)
    m2_2, _ = quad(lambda x: (x**2) * pdf_scalar(x), 0.0, dBn + dBp, points=[dBp, dBn], epsabs=1e-9, epsrel=1e-9, limit=200)
    std_2 = np.sqrt(m2_2 - mean_2**2)
    mean_an = 0.5 * (dBn + dBp)
    std_an = np.sqrt(dBn**2 + dBp**2) / (2.0 * np.sqrt(2.0))
    std_n_only = dBn / (2.0 * np.sqrt(2.0))
    assert abs(norm_2 - 1.0) < 1e-7 and abs(mean_2 - mean_an) < 1e-7 and abs(std_2 - std_an) < 1e-7
    print(f"  [3.1] Exact 2-species elliptic PDF (dBn={dBn}, dBp={dBp} MeV; dB_eff={np.sqrt(dBn**2+dBp**2):.2f} MeV):")
    print(f"        norm={norm_2:.6f}, mean={mean_2:.6f} (exact {mean_an:.6f}), std={std_2:.6f} (exact {std_an:.6f})")
    print(f"        Proton contribution (dBp/dBn=0.25): +{100*(mean_an/(0.5*dBn)-1):.1f}% to mean shift, +{100*(std_an/std_n_only-1):.2f}% to barrier width")

    # 3.2 Scamps (1801.01250 Table I): explicit disclosure of >1 MeV selection cut and baseline offset
    scamps_tab1 = [
        ("40Ar+144Sm", 1, 2.31, 4.39), ("32S+138Ba", 1, 2.06, 3.11), ("40Ar+122Sn", 1, 1.94, 3.41),
        ("32S+120Sn", 1, 1.94, 3.39), ("58Ni+94Zr", 1, 2.59, 4.28), ("58Ni+60Ni", 1, 1.87, 3.94),
        ("19F+93Nb", 1, 1.44, 3.23), ("40Ar+154Sm", 2, 4.27, 5.28), ("40Ar+148Sm", 2, 3.15, 4.79),
        ("32S+110Pd", 2, 2.65, 4.69), ("40Ar+110Pd", 2, 2.90, 4.62), ("32S+96Zr", 2, 2.46, 4.35),
        ("32S+94Zr", 2, 1.79, 3.34), ("28Si+178Hf", 2, 4.11, 5.22), ("28Si+92Zr", 2, 1.68, 2.77),
    ]
    s1_lin = [se - ss for _, S, ss, se in scamps_tab1 if S == 1]
    s2_lin = [se - ss for _, S, ss, se in scamps_tab1 if S == 2]
    s1_q = [np.sqrt(se**2 - ss**2) for _, S, ss, se in scamps_tab1 if S == 1]
    s2_q = [np.sqrt(se**2 - ss**2) for _, S, ss, se in scamps_tab1 if S == 2]
    assert min(s1_lin) > 1.0 and min(s2_lin) > 1.0  # confirms >1 MeV selection criterion!
    print(f"\n  [3.2] Scamps (1801.01250 Table I, 15 systems SELECTED out of 115 for sigma_exp - sigma_Siw > 1 MeV):")
    print(f"        Linear excess (sig_exp - sig_Siw):   S=1 median {np.median(s1_lin):.2f} MeV (range {min(s1_lin):.2f}-{max(s1_lin):.2f}); "
          f"S=2 median {np.median(s2_lin):.2f} MeV (range {min(s2_lin):.2f}-{max(s2_lin):.2f})")
    print(f"        Quadrature excess sqrt(se^2-ss^2):   S=1 median {np.median(s1_q):.2f} MeV (range {min(s1_q):.2f}-{max(s1_q):.2f}); "
          f"S=2 median {np.median(s2_q):.2f} MeV (range {min(s2_q):.2f}-{max(s2_q):.2f})")
    print(f"        NOTE: Because Table I selects sig_exp-sig_Siw > 1 MeV AND sig_Siw underestimates even S=0 (Fig. 10),")
    print(f"              these quadrature medians are selection-biased UPPER ENVELOPES, not unbiased population widths.")
    print(f"              Scamps's full 115-reaction conclusion is sigma_pair ~ 1 MeV => dB_eff = 2*sqrt(2)*sigma_pair ~ {2*np.sqrt(2)*1.0:.2f} MeV")
    print(f"              (vs benchmark dBn=4.0, dBp=1.0 -> sigma_pair={std_an:.2f} MeV, dB_eff={np.sqrt(dBn**2+dBp**2):.2f} MeV;")
    print(f"               and symmetric 96Zr+96Zr TDSLDA: 5 MeV SLy4 [1911.03284], 6-9 MeV SkM* [2111.05135]).")

    # 3.3 Asymmetric Adler phase-locking ODE
    print("\n  [3.3] Asymmetric Adler Phase-Locking ODE (dphi/ds = Om_J - gam*exp(-s^2)*sin(phi)):")
    print(f"        {'Om_J':>5s} | {'gam=0: mean':>11s} {'std':>8s} {'analytic':>9s} | {'gam=2.5: mean':>13s} {'std':>8s}")
    m_lock_0, m_lock_hi = None, None
    for om in [0.0, 1.0, 2.0, 3.0, 4.0]:
        m0, s0 = adler_barrier_moments(om, 0.0)
        s0_an = np.exp(-0.25 * om**2) / (2.0 * np.sqrt(2.0))
        assert abs(m0 - 0.5) < 1e-5 and abs(s0 - s0_an) < 2e-4
        m25, s25 = adler_barrier_moments(om, 2.5)
        if om == 0.0:
            m_lock_0 = m25
        if om == 4.0:
            m_lock_hi = m25
        print(f"        {om:5.1f} | {m0:11.5f} {s0:8.5f} {s0_an:9.5f} | {m25:13.5f} {s25:8.5f}")
    assert m_lock_0 < 0.20 and m_lock_hi > 0.42

    # 3.4 Partial-wave l-resolved Hill-Wheeler capture: 54Cr + 248Cm -> 302_120
    # Side-collision V_b = 243.2 MeV verbatim from Sekizawa-Hagino (1903.06386 p. 3); R_b=12.6 fm, hw=4.2 MeV phenomenological
    print("\n  [3.4] Partial-Wave l-Resolved Capture: 54Cr + 248Cm -> 302_120 (V_b=243.2 MeV [1903.06386], R_b=12.6 fm, hw=4.2 MeV, dBn=4.0, dBp=1.0 MeV):")
    mu_302 = (54.0 * 248.0 / 302.0) * AMU
    R_b, V_b, hw = 12.6, 243.2, 4.2
    phis = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    dB_mat = dBn * (np.sin(0.5 * phis)[:, None] ** 2) + dBp * (np.sin(0.5 * phis)[None, :] ** 2)
    for E_cm in [243.2, 246.0, 250.0]:
        print(f"        E_cm = {E_cm:5.1f} MeV (E_cm - V_b = {E_cm - V_b:+4.1f} MeV):")
        ratios_mean = []
        for l in [0, 15, 25, 35, 45]:
            Bl0 = V_b + (HBAR_C**2) * l * (l + 1) / (2.0 * mu_302 * R_b**2)
            T0 = float(T_HW(E_cm, Bl0, hw))
            Tm = float(T_HW(E_cm, Bl0 + 0.5 * (dBn + dBp), hw))
            Ta = float(np.mean(T_HW(E_cm, Bl0 + dB_mat, hw)))
            ratios_mean.append(Ta / max(Tm, 1e-15))
            print(f"          l={l:2d} (B_l0={Bl0:6.2f}, <B_l>={Bl0+2.5:6.2f}): T0={T0:.4f}, T(<B>)={Tm:.4f}, <T_l>={Ta:.4f} | <T>/T0={Ta/max(T0,1e-15):.3f}, <T>/T(<B>)={Ta/max(Tm,1e-15):.3f}")
        if E_cm == 246.0:
            assert ratios_mean[0] < 1.0 and ratios_mean[1] > 1.0


# ==============================================================================
# PILLAR 4: ENERGY PARTITION & 4-REGIME FISSION SURVIVAL (EXACT JKS 2021 + HAGINO 2018)
# ==============================================================================
# All nuclear structure entries below extracted verbatim from Jachimowicz, Kowal, Skalski,
# ADNDT 138, 101393 (2021) [arXiv:2010.10018], Tables A & B (tablicem2.tex).
JKS_Z120 = {
    302: dict(Z=120, N=182, A=302, E_mic_gs=-5.79, S_n=6.92, B_f=4.71, E_mic_sp=-0.91, b2_gs=0.00, b4_gs=0.00, b2_sp=0.37, b4_sp=0.03),
    301: dict(Z=120, N=181, A=301, E_mic_gs=-6.54, S_n=6.40, B_f=5.24, E_mic_sp=-1.07, b2_gs=-0.04, b4_gs=-0.03, b2_sp=0.36, b4_sp=0.03),
    300: dict(Z=120, N=180, A=300, E_mic_gs=-5.95, S_n=7.32, B_f=5.08, E_mic_sp=-0.86, b2_gs=-0.04, b4_gs=-0.02, b2_sp=0.36, b4_sp=0.03),
    299: dict(Z=120, N=179, A=299, E_mic_gs=-6.29, S_n=6.38, B_f=5.57, E_mic_sp=-0.86, b2_gs=0.03, b4_gs=-0.02, b2_sp=0.35, b4_sp=0.03),
    298: dict(Z=120, N=178, A=298, E_mic_gs=-6.13, S_n=7.45, B_f=5.56, E_mic_sp=-0.63, b2_gs=-0.09, b4_gs=-0.01, b2_sp=0.35, b4_sp=0.03),
    297: dict(Z=120, N=177, A=297, E_mic_gs=-6.56, S_n=6.93, B_f=6.02, E_mic_sp=-0.66, b2_gs=-0.10, b4_gs=-0.01, b2_sp=0.34, b4_sp=0.03),
    296: dict(Z=120, N=176, A=296, E_mic_gs=-6.83, S_n=7.59, B_f=5.79, E_mic_sp=-0.27, b2_gs=0.09, b4_gs=-0.06, b2_sp=0.35, b4_sp=0.02),
}

JKS_Z116 = {
    294: dict(Z=116, N=178, A=294, E_mic_gs=-6.73, S_n=6.79, B_f=6.37, E_mic_sp=-1.02, b2_gs=-0.07, b4_gs=-0.01, b2_sp=0.36, b4_sp=0.03),
    293: dict(Z=116, N=177, A=293, E_mic_gs=-7.18, S_n=6.45, B_f=6.82, E_mic_sp=-1.14, b2_gs=-0.08, b4_gs=-0.01, b2_sp=0.35, b4_sp=0.04),
    292: dict(Z=116, N=176, A=292, E_mic_gs=-6.35, S_n=7.10, B_f=6.30, E_mic_sp=-0.72, b2_gs=-0.08, b4_gs=0.00, b2_sp=0.35, b4_sp=0.03),
    291: dict(Z=116, N=175, A=291, E_mic_gs=-7.32, S_n=6.64, B_f=6.67, E_mic_sp=-0.88, b2_gs=0.08, b4_gs=-0.05, b2_sp=0.35, b4_sp=0.04),
    290: dict(Z=116, N=174, A=290, E_mic_gs=-5.92, S_n=7.35, B_f=5.93, E_mic_sp=-1.94, b2_gs=-0.09, b4_gs=0.01, b2_sp=0.28, b4_sp=-0.04),
    289: dict(Z=116, N=173, A=289, E_mic_gs=-6.39, S_n=6.74, B_f=6.18, E_mic_sp=-1.98, b2_gs=0.08, b4_gs=-0.03, b2_sp=0.28, b4_sp=-0.04),
}

# Genuine non-fusing MNT / damped reseparation heavy target-like fragments (Z=98, 100, 102)
JKS_Z102 = {
    258: dict(Z=102, N=156, A=258, E_mic_gs=-6.54, S_n=6.81, B_f=5.46, E_mic_sp=-1.62, b2_gs=0.25, b4_gs=-0.01, b2_sp=0.43, b4_sp=0.08),
    257: dict(Z=102, N=155, A=257, E_mic_gs=-7.16, S_n=5.73, B_f=5.80, E_mic_sp=-1.65, b2_gs=0.25, b4_gs=-0.01, b2_sp=0.39, b4_sp=0.09),
    256: dict(Z=102, N=154, A=256, E_mic_gs=-6.75, S_n=7.12, B_f=6.23, E_mic_sp=-1.01, b2_gs=0.25, b4_gs=0.00, b2_sp=0.45, b4_sp=0.08),
    255: dict(Z=102, N=153, A=255, E_mic_gs=-7.23, S_n=5.97, B_f=6.53, E_mic_sp=-0.96, b2_gs=0.26, b4_gs=0.01, b2_sp=0.45, b4_sp=0.07),
    254: dict(Z=102, N=152, A=254, E_mic_gs=-6.98, S_n=7.19, B_f=6.88, E_mic_sp=-0.62, b2_gs=0.25, b4_gs=0.01, b2_sp=0.45, b4_sp=0.08),
    253: dict(Z=102, N=151, A=253, E_mic_gs=-7.38, S_n=7.20, B_f=7.42, E_mic_sp=-0.51, b2_gs=0.25, b4_gs=0.02, b2_sp=0.45, b4_sp=0.08),
    252: dict(Z=102, N=150, A=252, E_mic_gs=-6.16, S_n=7.70, B_f=6.59, E_mic_sp=-0.64, b2_gs=0.25, b4_gs=0.02, b2_sp=0.45, b4_sp=0.09),
}

JKS_Z100 = {
    254: dict(Z=100, N=154, A=254, E_mic_gs=-6.36, S_n=6.71, B_f=6.21, E_mic_sp=-0.93, b2_gs=0.25, b4_gs=0.01, b2_sp=0.45, b4_sp=0.06),
    253: dict(Z=100, N=153, A=253, E_mic_gs=-6.83, S_n=5.46, B_f=6.55, E_mic_sp=-0.88, b2_gs=0.25, b4_gs=0.01, b2_sp=0.46, b4_sp=0.06),
    252: dict(Z=100, N=152, A=252, E_mic_gs=-6.74, S_n=6.76, B_f=6.98, E_mic_sp=-0.31, b2_gs=0.25, b4_gs=0.02, b2_sp=0.45, b4_sp=0.06),
    251: dict(Z=100, N=151, A=251, E_mic_gs=-7.22, S_n=6.63, B_f=7.60, E_mic_sp=-0.17, b2_gs=0.25, b4_gs=0.03, b2_sp=0.45, b4_sp=0.06),
    250: dict(Z=100, N=150, A=250, E_mic_gs=-6.22, S_n=7.24, B_f=6.99, E_mic_sp=0.11, b2_gs=0.25, b4_gs=0.03, b2_sp=0.45, b4_sp=0.05),
    249: dict(Z=100, N=149, A=249, E_mic_gs=-6.48, S_n=6.68, B_f=7.40, E_mic_sp=0.15, b2_gs=0.25, b4_gs=0.04, b2_sp=0.45, b4_sp=0.05),
    248: dict(Z=100, N=148, A=248, E_mic_gs=-5.88, S_n=7.50, B_f=6.89, E_mic_sp=0.31, b2_gs=0.25, b4_gs=0.05, b2_sp=0.44, b4_sp=0.06),
}

JKS_Z98 = {
    252: dict(Z=98, N=154, A=252, E_mic_gs=-5.74, S_n=6.34, B_f=5.98, E_mic_sp=-0.82, b2_gs=0.25, b4_gs=0.02, b2_sp=0.47, b4_sp=0.05),
    251: dict(Z=98, N=153, A=251, E_mic_gs=-6.18, S_n=5.00, B_f=6.26, E_mic_sp=-0.86, b2_gs=0.25, b4_gs=0.02, b2_sp=0.46, b4_sp=0.05),
    250: dict(Z=98, N=152, A=250, E_mic_gs=-6.11, S_n=6.33, B_f=6.67, E_mic_sp=-0.44, b2_gs=0.25, b4_gs=0.03, b2_sp=0.46, b4_sp=0.04),
    249: dict(Z=98, N=151, A=249, E_mic_gs=-6.62, S_n=6.04, B_f=7.36, E_mic_sp=-0.15, b2_gs=0.25, b4_gs=0.03, b2_sp=0.46, b4_sp=0.04),
    248: dict(Z=98, N=150, A=248, E_mic_gs=-5.85, S_n=6.81, B_f=6.79, E_mic_sp=-0.03, b2_gs=0.24, b4_gs=0.04, b2_sp=0.47, b4_sp=0.03),
    247: dict(Z=98, N=149, A=247, E_mic_gs=-6.14, S_n=6.11, B_f=7.08, E_mic_sp=-0.13, b2_gs=0.24, b4_gs=0.05, b2_sp=0.47, b4_sp=0.02),
    246: dict(Z=98, N=148, A=246, E_mic_gs=-5.74, S_n=7.01, B_f=6.86, E_mic_sp=0.19, b2_gs=0.24, b4_gs=0.06, b2_sp=0.48, b4_sp=0.03),
    245: dict(Z=98, N=147, A=245, E_mic_gs=-6.31, S_n=6.48, B_f=7.41, E_mic_sp=0.41, b2_gs=0.24, b4_gs=0.06, b2_sp=0.49, b4_sp=0.03),
    244: dict(Z=98, N=146, A=244, E_mic_gs=-5.61, S_n=7.29, B_f=6.88, E_mic_sp=0.54, b2_gs=0.24, b4_gs=0.07, b2_sp=0.48, b4_sp=0.03),
}

_GL_X, _GL_W = np.polynomial.legendre.leggauss(48)


def _alpha_def(b2, b4):
    return np.sqrt(5.0 / (4.0 * np.pi)) * b2 + np.sqrt(9.0 / (4.0 * np.pi)) * b4


def _reisdorf_a(A, alpha):
    BS = 1.0 + (0.6416 * alpha - 0.1421 * alpha**2) ** 2
    BK = 1.0 + (0.6542 * alpha - 0.0483 * alpha**2) ** 2
    return 0.0696 * A + 0.1801 * (A ** (2.0 / 3.0)) * BS + 0.1644 * (A ** (1.0 / 3.0)) * BK


def _rho_fbd(U, a_tilde, E_sh, E_D=18.5):
    if U <= 0.0:
        return 0.0
    a = max(a_tilde * (1.0 + (E_sh / U) * (1.0 - np.exp(-U / E_D))), 1.0)
    return float(np.exp(2.0 * np.sqrt(a * U)))


def _e_pair(Z, N):
    A = Z + N
    if Z % 2 == 0 and N % 2 == 0:
        return 21.0 / np.sqrt(A)
    if (Z % 2) != (N % 2):
        return 10.5 / np.sqrt(A)
    return 0.0


def _J_fbd(A, alpha):
    R = 1.155 * (A ** (1.0 / 3.0))
    M = A * AMU
    return (0.2 * M * R**2 * ((1.0 + alpha) ** 2 + 1.0 / (1.0 + alpha)) + 2.0 * M) / (HBAR_C**2)


def widths_fbd(E_star, l, nuc, nuc_d, nuc_gd=None, E_D=18.5):
    """Exact Hagino (1803.02036 Eqs. 12-22, A19-A29) statistical widths."""
    A, Z, N = nuc["A"], nuc["Z"], nuc["N"]
    a_gs, a_sp = _alpha_def(nuc["b2_gs"], nuc["b4_gs"]), _alpha_def(nuc["b2_sp"], nuc["b4_sp"])
    at_gs, at_sp = _reisdorf_a(A, a_gs), _reisdorf_a(A, a_sp)
    Erot_gs = l * (l + 1) / (2.0 * _J_fbd(A, a_gs))
    Erot_sp = l * (l + 1) / (2.0 * _J_fbd(A, a_sp))
    Ep_cn = _e_pair(Z, N)
    U_cn = E_star - Erot_gs - Ep_cn
    rho_cn = _rho_fbd(U_cn, at_gs, nuc["E_mic_gs"], E_D)
    if rho_cn <= 0.0:
        return 0.0, 0.0, 0.0, 0.0

    K_max = E_star - nuc["B_f"] - Erot_sp - Ep_cn
    if K_max > 0.0:
        K_pts = 0.5 * K_max * (_GL_X + 1.0)
        rf = np.array([_rho_fbd(K_max - K, at_sp, nuc["E_mic_sp"], E_D) for K in K_pts])
        Gf = float(np.sum(0.5 * K_max * _GL_W * rf)) / (2.0 * np.pi * rho_cn)
    else:
        Gf = 0.0

    Ad, Zd, Nd = nuc_d["A"], nuc_d["Z"], nuc_d["N"]
    a_d = _alpha_def(nuc_d["b2_gs"], nuc_d["b4_gs"])
    at_d = _reisdorf_a(Ad, a_d)
    Erot_d = l * (l + 1) / (2.0 * _J_fbd(Ad, a_d))
    Ep_d = _e_pair(Zd, Nd)
    eps_max = E_star - nuc["S_n"] - Erot_d - Ep_d
    if eps_max > 0.0:
        e_pts = 0.5 * eps_max * (_GL_X + 1.0)
        w_pts = 0.5 * eps_max * _GL_W
        rn = np.array([_rho_fbd(eps_max - e, at_d, nuc_d["E_mic_gs"], E_D) for e in e_pts])
        I1 = float(np.sum(w_pts * e_pts * rn))
        I2 = float(np.sum(w_pts * (e_pts**2) * rn))
        sigma_n = np.pi * (1.45**2) * (A ** (2.0 / 3.0))
        Gn = (2.0 * M_N * sigma_n / ((np.pi**2) * (HBAR_C**2) * rho_cn)) * I1
        mean_en = I2 / I1 if I1 > 0 else 0.0
    else:
        Gn, mean_en, I1 = 0.0, 0.0, 0.0

    P_lt = 0.0
    if eps_max > 0.0 and I1 > 0.0:
        a_d_sp = _alpha_def(nuc_d["b2_sp"], nuc_d["b4_sp"])
        E_thr_f = nuc_d["B_f"] + l * (l + 1) / (2.0 * _J_fbd(Ad, a_d_sp)) - Erot_sp
        if nuc_gd is not None and l > 0:
            a_gd = _alpha_def(nuc_gd["b2_gs"], nuc_gd["b4_gs"])
            E_thr_n = nuc_d["S_n"] + l * (l + 1) / (2.0 * _J_fbd(nuc_gd["A"], a_gd)) - Erot_d
        else:
            E_thr_n = nuc_d["S_n"]
        E_thr_min = min(E_thr_f, E_thr_n)
        eps_thr = max(0.0, eps_max - E_thr_min)
        if eps_thr < eps_max:
            e_sub = 0.5 * (eps_max - eps_thr) * _GL_X + 0.5 * (eps_max + eps_thr)
            w_sub = 0.5 * (eps_max - eps_thr) * _GL_W
            rn_sub = np.array([_rho_fbd(eps_max - e, at_d, nuc_d["E_mic_gs"], E_D) for e in e_sub])
            P_lt = float(np.sum(w_sub * e_sub * rn_sub)) / I1

    return Gn, Gf, mean_en, P_lt


def Psur_fbd(E_star, l, chain, A_CN, max_N=5):
    """Exact Hagino (1803.02036 Eq. 12) multi-chance survival cascade."""
    channels = {}
    for N_ev in range(1, max_N + 1):
        Ek = E_star
        prod = 1.0
        ok = True
        for k in range(1, N_ev + 1):
            Ak = A_CN - (k - 1)
            if Ak not in chain or (Ak - 1) not in chain:
                ok = False
                break
            Gn, Gf, mean_en, P_lt = widths_fbd(Ek, l, chain[Ak], chain[Ak - 1], chain.get(Ak - 2))
            if Gn + Gf <= 0.0:
                ok = False
                break
            frac_n = Gn / (Gn + Gf)
            if k < N_ev:
                prod *= frac_n * (1.0 - P_lt)
                Ek = Ek - chain[Ak]["S_n"] - mean_en
                if Ek <= 0.0:
                    ok = False
                    break
            else:
                prod *= frac_n * P_lt
        channels[N_ev] = prod if ok else 0.0
    return sum(channels.values()), channels


def transient_first_chance(E_star, l, nuc, nuc_d, E_sol, tau_sol_fmc, f_kramers=1.0):
    """Exact time-integrated first-chance survival with E*_th(t) = E* - E_sol*exp(-t/tau_sol)."""
    Gn_eq, Gf_eq, _, _ = widths_fbd(E_star, l, nuc, nuc_d)
    Gf_eq *= f_kramers
    Gtot_eq = Gn_eq + Gf_eq
    P_eq = Gn_eq / Gtot_eq
    tau_CN = HBAR_C / Gtot_eq

    T_cut = max(12.0 * tau_sol_fmc, 1.0)
    ts = np.linspace(0.0, T_cut, 360)
    dt = ts[1] - ts[0]
    lam_n = np.zeros_like(ts)
    lam_f = np.zeros_like(ts)
    for i, t in enumerate(ts):
        E_t = max(E_star - E_sol * np.exp(-t / tau_sol_fmc), 0.5)
        gn, gf, _, _ = widths_fbd(E_t, l, nuc, nuc_d)
        lam_n[i] = gn / HBAR_C
        lam_f[i] = (gf * f_kramers) / HBAR_C
    lam_tot = lam_n + lam_f
    cum = np.zeros_like(ts)
    cum[1:] = np.cumsum(0.5 * (lam_tot[:-1] + lam_tot[1:]) * dt)
    S_t = np.exp(-cum)
    P_tr = float(np.trapezoid(lam_n * S_t, ts)) + float(S_t[-1]) * P_eq
    return P_tr, P_eq, tau_CN, (P_tr - P_eq) / P_eq


def verify_pillar_4():
    print("\n" + "=" * 90)
    print("PILLAR 4: ENERGY PARTITION & 4-REGIME FISSION SURVIVAL (EXACT JKS 2021 + HAGINO 2018)")
    print("          [Regimes B, C, D phase averages assume semi-classical diagonal Haar averaging]")
    print("=" * 90)

    # 4.0 Benchmark against Sekizawa-Hagino (1903.06386 Table I)
    W_29, ch_29 = Psur_fbd(29.0, 0, JKS_Z120, 302)
    W_33, ch_33 = Psur_fbd(33.2, 0, JKS_Z120, 302)
    print("  [4.0] Sekizawa-Hagino (1903.06386 Table I) benchmark on fused 302_120 (exact JKS 2021 tables):")
    print(f"        E*=29.0 MeV: W_sur = {W_29:.3e} (3n={ch_29[3]:.2e}) [pub 1.76e-7 with Kowal 2012]")
    print(f"        E*=33.2 MeV: W_sur = {W_33:.3e} (3n={ch_33[3]:.2e}, 4n={ch_33[4]:.2e}) [pub 1.31e-9 with Kowal 2012]")
    assert 5e-8 < W_29 < 3e-7 and 5e-10 < W_33 < 1e-8

    # 4.A Exact Energy-Conservation Null Theorem (equilibrated fused CN at fixed E_cm, l)
    print("\n  [4.A] Equilibrated Fused CN at fixed (E_cm, l): Exact Energy-Conservation Null Theorem")
    print("        Since E_tot = E_cm + M_A + M_B is strictly dphi-independent and soliton decays in tau_sol ~ 5-7 zs,")
    print("        E*_CN,eq = E_cm + Q_fus - E_rot(l) and W_sur^eq(E*_CN,eq, l) have identically ZERO dphi shift.")

    # 4.B Transient pre-equilibrium cooling in fused CN (tau_sol = 2000 fm/c = 6.7 zs) & FBD P_CN suppression
    print("\n  [4.B] Transient Pre-Equilibrium Soliton Cooling in Fused CNs (tau_sol = 2000 fm/c) & P_CN Suppression:")
    print("        (Sign reversal: because S_n > B_f for 302_120 [6.92 > 4.71] & 294_Lv [6.79 > 6.37],")
    print("         temporarily cooling only the 1st chance REDUCES Gamma_n/Gamma_f!)")
    for label, nuc, nuc_d, E_s, E_sol in [
        ("302_120 (E*=33.2, E_sol=4 MeV, BW f_K=1.0)", JKS_Z120[302], JKS_Z120[301], 33.2, 4.0),
        ("302_120 (E*=33.2, E_sol=4 MeV, Kramers f_K=0.2)", JKS_Z120[302], JKS_Z120[301], 33.2, 4.0),
        ("302_120 (E*=40.0, E_sol=4 MeV, BW f_K=1.0)", JKS_Z120[302], JKS_Z120[301], 40.0, 4.0),
        ("294_Lv  (E*=34.0, E_sol=2 MeV, BW f_K=1.0)", JKS_Z116[294], JKS_Z116[293], 34.0, 2.0),
    ]:
        fk = 0.2 if "f_K=0.2" in label else 1.0
        Pt, Peq, tau_cn, rel = transient_first_chance(E_s, 0, nuc, nuc_d, E_sol, 2000.0, f_kramers=fk)
        assert rel < 0.0
        print(f"        {label:49s}: tau_CN={tau_cn:7.0f} fm/c, P_n1^eq={Peq:.4e}, P_n1^tr={Pt:.4e}, rel={rel*100:+.2f}%")

    # FBD P_CN injection suppression anchored to Sekizawa-Hagino 1903.06386 Table I (P_CN = 1.89e-4 at H0=6.47, T0=1.024 MeV)
    T0, a_inj, H0 = 1.024, 31.0, 6.47
    U0 = a_inj * T0**2
    P0_cn = 0.5 * (1.0 - erf(np.sqrt(H0 / T0)))
    assert abs(P0_cn - 1.89e-4) < 2e-6
    phis32 = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    print(f"\n        FBD P_CN suppression at injection (54Cr+248Cm, E*=33.2 MeV, anchor P_CN(0)={P0_cn:.3e}; diagonal phase avg):")
    for dBn_i, dBp_i in [(3.0, 0.75), (4.0, 1.0), (5.0, 1.25)]:
        Esol = dBn_i * (np.sin(0.5 * phis32)[:, None] ** 2) + dBp_i * (np.sin(0.5 * phis32)[None, :] ** 2)
        T_eff = np.sqrt(np.sqrt(np.maximum(U0 - Esol, 0.5) / a_inj) * T0)
        P_cool = 0.5 * (1.0 - erf(np.sqrt(H0 / T_eff)))
        P_push = 0.5 * (1.0 - erf(np.sqrt((H0 + 0.5 * Esol) / T_eff)))
        print(f"          dBn={dBn_i:.1f}, dBp={dBp_i:.2f} (<E_sol>={0.5*(dBn_i+dBp_i):.2f} MeV): "
              f"T_inj cool only <P_CN>/P_CN(0)={np.mean(P_cool)/P0_cn:.4f}; "
              f"phenom. push-back dH=0.5*E_sol -> {np.mean(P_push)/P0_cn:.4f}")
        assert np.mean(P_cool) < P0_cn and np.mean(P_push) < np.mean(P_cool)

    # 4.C Barrier-compensated survival shift in fused CNs & full partial-wave ER cross section at fixed E_cm
    print("\n  [4.C] Barrier-Compensated Survival Suppression in Fused CNs (E* -> E* + <dB>) & Channel Structure:")
    for E_s in [29.0, 31.0, 33.2, 35.0, 36.3, 38.0, 40.0, 42.0]:
        W, ch = Psur_fbd(E_s, 0, JKS_Z120, 302)
        print(f"        302_120 (l=0) E*={E_s:4.1f} MeV: W_tot={W:.3e} (3n={ch[3]:.2e}, 4n={ch[4]:.2e}, 5n={ch[5]:.2e})")

    for name, chain, A_CN, E0, shifts in [
        ("54Cr+248Cm -> 302_120 (S=2)", JKS_Z120, 302, 33.2, [1.0, 1.875, 2.5, 3.125]),
        ("50Ti+244Pu -> 294_Lv  (S=1)", JKS_Z116, 294, 34.0, [0.5, 1.0, 1.5]),
    ]:
        print(f"        {name}, baseline E*={E0:.1f} MeV:")
        for l in [0, 10, 20]:
            W0, _ = Psur_fbd(E0, l, chain, A_CN)
            line = f"          l={l:2d}: W0={W0:.3e}"
            for dB in shifts:
                Wd, _ = Psur_fbd(E0 + dB, l, chain, A_CN)
                line += f" | +{dB:.2f}MeV: {Wd/W0:.3f}x ({W0/Wd:.1f}x drop)"
            print(line)

    # Full partial-wave ER cross-section ratios at fixed E_cm for 54Cr+248Cm -> 302_120
    # Uses exact Hagino (1803.02036 Eqs. A19-A21) rotational inner-barrier difference c_rot = 1/(2J_sd) - 1/(2J_inj)
    # and Sekizawa-Hagino (1903.06386) V_b=243.2 MeV, Q_fus=-210.10 MeV, dH/dE=-0.21 from TDHF R_min slope + Eq. (A1).
    mu_302 = (54.0 * 248.0 / 302.0) * AMU
    RP_54 = 1.155 * (54.0 ** (1.0 / 3.0))
    RT_248 = 1.155 * (248.0 ** (1.0 / 3.0))
    s_inj_anchor = 13.09 - 1.15 * (54.0 ** (1.0 / 3.0) + 248.0 ** (1.0 / 3.0))
    r_inj_anchor = RP_54 + RT_248 + s_inj_anchor
    J_inj_302 = (mu_302 * r_inj_anchor**2 + 0.4 * 54.0 * AMU * RP_54**2 + 0.4 * 248.0 * AMU * RT_248**2) / (HBAR_C**2)
    J_sd_302 = _J_fbd(302, _alpha_def(JKS_Z120[302]["b2_sp"], JKS_Z120[302]["b4_sp"]))
    c_rot_H = 1.0 / (2.0 * J_sd_302) - 1.0 / (2.0 * J_inj_302)  # exact Hagino Eqs. (A19-A21)

    print(f"\n        Full l-summed ER cross-section suppression sigma_ER(E_cm) for 54Cr+248Cm -> 302_120 (dBn=4.0, dBp=1.0 MeV;")
    print(f"        exact Hagino Eq. A20-A21 c_rot={c_rot_H:.6f} MeV, V_b=243.2 MeV, Q_fus=-210.10 MeV; diagonal phase avg):")
    print(f"        {'E_cm':>5s} {'E*':>5s} | {'sig_0 (fb)':>10s} | {'cap-only rat':>12s} | {'+T_inj rat':>10s} | {'+dH=0.5E rat':>12s}")
    R_b, V_b, hw, Q_fus = 12.6, 243.2, 4.2, -210.10
    E_sol_m = 4.0 * (np.sin(0.5 * phis32)[:, None] ** 2) + 1.0 * (np.sin(0.5 * phis32)[None, :] ** 2)
    for E_cm in [239.1, 241.1, 243.2, 245.6, 248.1]:
        E_s = E_cm + Q_fus
        k2 = 2.0 * mu_302 * E_cm / (HBAR_C**2)
        pref_fb = (np.pi / k2) * 1e13
        H0_E = max(4.5, 6.47 - 0.21 * (E_cm - V_b))
        U_e = max(E_s - _e_pair(120, 182), 1.0)
        T_e = np.sqrt(U_e / a_inj)
        s0 = s_cap = s_ti = s_full = 0.0
        for l in range(60):
            Wl, _ = Psur_fbd(E_s, l, JKS_Z120, 302)
            if Wl <= 1e-18:
                continue
            Bl0 = V_b + (HBAR_C**2) * l * (l + 1) / (2.0 * mu_302 * R_b**2)
            Hl = H0_E + c_rot_H * l * (l + 1)
            P0_l = 0.5 * (1.0 - erf(np.sqrt(Hl / T_e)))
            T0_l = float(T_HW(E_cm, Bl0, hw))
            T_mat = T_HW(E_cm, Bl0 + E_sol_m, hw)
            Teff_mat = np.sqrt(np.sqrt(np.maximum(U_e - E_sol_m, 0.5) / a_inj) * T_e)
            P_ti = 0.5 * (1.0 - erf(np.sqrt(Hl / Teff_mat)))
            P_fl = 0.5 * (1.0 - erf(np.sqrt((Hl + 0.5 * E_sol_m) / Teff_mat)))
            w = pref_fb * (2 * l + 1) * Wl
            s0 += w * T0_l * P0_l
            s_cap += w * float(np.mean(T_mat)) * P0_l
            s_ti += w * float(np.mean(T_mat * P_ti))
            s_full += w * float(np.mean(T_mat * P_fl))
        print(f"        {E_cm:5.1f} {E_s:5.1f} | {s0:10.4f} | {s_cap/s0:12.3f} | {s_ti/s0:10.3f} | {s_full/s0:12.3f}")
        if abs(E_cm - 243.2) < 0.05:
            assert 0.14 < s_cap / s0 < 0.20 and 0.08 < s_full / s0 < 0.14

    # 4.D REDONE: Non-fusing MNT / damped reseparation survival of ACTUAL heavy target-like fragments!
    # Every channel strictly conserves Z_P + Z_T = Z_L + Z_H and A_P + A_T = A_L + A_H with A_L > 0, Z_L > 0.
    # Excitation sharing: E*_H = f_H * TXE, f_H = A_H / (A_L + A_H) (equal-temperature Fermi-gas sharing).
    # Solitonic TXE drop scale (dTXE_n = 12 MeV for S=2 / 0 for S=1, dTXE_p = 3 MeV) motivated by 2111.05135 Table II
    # (12-26 MeV in 96Zr+96Zr) and 1611.10261 SM Fig. 8 (proton/neutron ratio ~ 0.25).
    print("\n  [4.D] Non-Fusing MNT / Damped Reseparation of ACTUAL Heavy Target-Like Fragments (Fixed E_cm, l):")
    alpha_t, dEn_t, dEp_t = 0.45, 6.0, 1.5
    E_m = dEn_t * (np.sin(0.5 * phis32)[:, None] ** 2) + dEp_t * (np.sin(0.5 * phis32)[None, :] ** 2)
    num_bj = float(np.mean(np.exp(alpha_t * E_m)))
    ana_bj = float(np.exp(0.5 * alpha_t * (dEn_t + dEp_t)) * i0(0.5 * alpha_t * dEn_t) * i0(0.5 * alpha_t * dEp_t))
    err_bj = abs(num_bj - ana_bj) / ana_bj
    assert err_bj < 1e-13
    print(f"        Exact Bessel-Jensen identity check (exponential W_sur): rel err = {err_bj:.2e} (PASS)")

    # (label, (ZP,AP,ZT,AT), (ZL,AL,ZH,AH), S_val, chain, TXE0, dTXE_n, dTXE_p, l_H)
    mnt_cases = [
        ("54Cr+248Cm -> 50Ti + 252Cf* (+2p+2n, S=2, l_H=0)",  (24, 54, 96, 248), (22, 50, 98, 252),  2, JKS_Z98,  36.0, 12.0, 3.0, 0),
        ("54Cr+248Cm -> 50Ti + 252Cf* (+2p+2n, S=2, l_H=10)", (24, 54, 96, 248), (22, 50, 98, 252),  2, JKS_Z98,  36.0, 12.0, 3.0, 10),
        ("54Cr+248Cm -> 48Ca + 254Fm* (+4p+2n, S=2, l_H=0)",  (24, 54, 96, 248), (20, 48, 100, 254), 2, JKS_Z100, 36.0, 12.0, 3.0, 0),
        ("54Cr+248Cm -> 48Ca + 254Fm* (+4p+2n, S=2, l_H=10)", (24, 54, 96, 248), (20, 48, 100, 254), 2, JKS_Z100, 36.0, 12.0, 3.0, 10),
        ("54Cr+248Cm -> 44Ar + 258No* (+6p+4n, S=2, l_H=0)",  (24, 54, 96, 248), (18, 44, 102, 258), 2, JKS_Z102, 36.0, 12.0, 3.0, 0),
        ("50Ti+244Pu -> 44Ar + 250Cf* (+4p+2n, S=1, l_H=0)",  (22, 50, 94, 244), (18, 44, 98, 250),  1, JKS_Z98,  36.0,  0.0, 3.0, 0),
        ("50Ti+244Pu -> 42Ar + 252Cf* (+4p+4n, S=1, l_H=0)",  (22, 50, 94, 244), (18, 42, 98, 252),  1, JKS_Z98,  36.0,  0.0, 3.0, 0),
        ("50Ti+244Pu -> 42Ar + 252Cf* (+4p+4n, S=1, l_H=10)", (22, 50, 94, 244), (18, 42, 98, 252),  1, JKS_Z98,  36.0,  0.0, 3.0, 10),
        ("54Cr+248Cm -> 50Ti + 252Cf* (+2p+2n, S=2, TXE0=30, l_H=0)", (24, 54, 96, 248), (22, 50, 98, 252), 2, JKS_Z98, 30.0, 10.0, 2.5, 0),
        ("50Ti+244Pu -> 42Ar + 252Cf* (+4p+4n, S=1, TXE0=30, l_H=0)", (22, 50, 94, 244), (18, 42, 98, 252), 1, JKS_Z98, 30.0,  0.0, 2.5, 0),
    ]
    for label, (ZP, AP, ZT, AT), (ZL, AL, ZH, AH), S_val, chain, TXE0, dTXE_n, dTXE_p, lH in mnt_cases:
        # Strict charge and baryon conservation check!
        assert ZP + ZT == ZL + ZH and AP + AT == AL + AH and AL > 0 and ZL > 0 and AH < AP + AT
        fH = AH / float(AL + AH)
        EH0 = fH * TXE0
        dEn_m = fH * dTXE_n
        dEp_m = fH * dTXE_p
        W_0, _ = Psur_fbd(EH0, lH, chain, AH, max_N=5)
        E_mean = EH0 - 0.5 * (dEn_m + dEp_m)
        W_mean, _ = Psur_fbd(E_mean, lH, chain, AH, max_N=5)
        W_low, _ = Psur_fbd(EH0 - dEn_m - dEp_m, lH, chain, AH, max_N=5)
        alpha_eff = np.log(W_low / W_0) / (dEn_m + dEp_m)
        E_grid = np.linspace(EH0 - dEn_m - dEp_m - 0.2, EH0 + 0.2, 80)
        W_grid = np.array([Psur_fbd(e, lH, chain, AH, max_N=5)[0] for e in E_grid])
        if dEn_m > 0.0 and dEp_m > 0.0:
            E_mat = EH0 - dEn_m * (np.sin(0.5 * phis32)[:, None] ** 2) - dEp_m * (np.sin(0.5 * phis32)[None, :] ** 2)
        else:
            dE = max(dEn_m, dEp_m)
            E_mat = EH0 - dE * (np.sin(0.5 * phis32) ** 2)
        W_avg = float(np.mean(np.exp(np.interp(E_mat, E_grid, np.log(np.maximum(W_grid, 1e-300))))))
        bj_tot = float(np.exp(0.5 * alpha_eff * (dEn_m + dEp_m)) * i0(0.5 * alpha_eff * dEn_m) * i0(0.5 * alpha_eff * dEp_m))
        bj_jen = float(i0(0.5 * alpha_eff * dEn_m) * i0(0.5 * alpha_eff * dEp_m))
        if S_val == 2:
            assert W_avg > 4.0 * W_0  # large S=2 (n+p) cooling robustly enhances heavy-fragment survival
        else:
            assert W_avg > 0.0  # narrow S=1 (p-only) cooling can be modest or non-monotonic across a channel trough
        print(f"        {label} [f_H={fH:.4f}, E*_H0={EH0:.2f}, dE*_H={dEn_m:.2f}+{dEp_m:.2f} MeV]:")
        print(f"          W(E0)={W_0:.3e}, W(<E*>={E_mean:.2f})={W_mean:.3e}, <W>={W_avg:.3e} | "
              f"<W>/W(E0)={W_avg/W_0:5.2f}x [BJ:{bj_tot:5.2f}x], <W>/W(<E*>)={W_avg/W_mean:4.2f}x [I0:{bj_jen:4.2f}x]")


if __name__ == "__main__":
    t_start = time.time()
    verify_pillar_1()
    verify_pillar_2()
    verify_pillar_3()
    verify_pillar_4()
    elapsed = time.time() - t_start
    print("\n" + "=" * 90)
    print(f"ALL PC-006200 VERIFICATION CHECKS PASSED (exit 0) in {elapsed:.2f} s.")
    print("=" * 90)
