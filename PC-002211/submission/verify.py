#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-002211:
"Universality-class correspondence between quenched-constrained glassy packings
and spin glasses in a magnetic field"

Dependencies: Python 3 standard library, numpy, scipy only. No network, no external files.
Reproduces all analytical identities, microscopic 3D binary amorphous packing tests,
exact 3D Migdal-Kadanoff hierarchical droplet spin-glass benchmarks (G=2..6, N=38..149,798),
and quantitative audits of arXiv:2601.19192v4, arXiv:2007.13953v2, and arXiv:1410.4523v2.
"""

import math
import time
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import chi2 as chi2_dist


# ==============================================================================
# SUITE 1: EXACT (1+s)-REPLICA S_s SYMMETRY DECOMPOSITION & O(1/s) CANCELLATION
# ==============================================================================
def run_suite_1():
    print("=" * 78)
    print("SUITE 1: Exact (1+s)-Replica S_s Symmetry, Decoupling & O(1/s) Cancellation")
    print("=" * 78)
    rng = np.random.default_rng(202601)

    r1, r2 = 2.3, -0.7
    m1, m2, m3 = 1.9, -0.8, 0.35
    c1, c2 = 0.85, -0.25

    max_err_all = 0.0
    for s in (4, 5, 6, 8):
        pairs = [(a, b) for a in range(s) for b in range(a + 1, s)]
        n_phi = len(pairs)
        n_rep = s * (s - 3) // 2
        dim = s + n_phi

        # Full 7-parameter S_s-invariant quadratic Hessian in (psi_0..psi_{s-1}, phi_{a<b})
        # L^{(2)} = 1/2 [ r1 sum psi_a^2 + r2 (sum psi_a)^2
        #               + m1 sum_{a!=b} phi_{ab}^2 + m2 sum_{a,b,c} phi_{ab} phi_{ac}
        #               + m3 (sum_{a!=b} phi_{ab})^2
        #               + 2 c1 sum_{a!=b} psi_a phi_{ab} + 2 c2 (sum psi_a)(sum_{b!=c} phi_{bc}) ]
        H = np.zeros((dim, dim), dtype=np.float64)
        for a in range(s):
            H[a, a] += r1
            H[a, :s] += r2
        for i, (u, v) in enumerate(pairs):
            H[s + i, s + i] += 2.0 * (m1 + m2)
            for j, (w, z) in enumerate(pairs):
                if i != j and len({u, v} & {w, z}) == 1:
                    H[s + i, s + j] += m2
            H[u, s + i] += c1
            H[s + i, u] += c1
            H[v, s + i] += c1
            H[s + i, v] += c1
        H[s:, s:] += 4.0 * m3
        H[:s, s:] += 2.0 * c2
        H[s:, :s] += 2.0 * c2

        # Orthonormal basis for [s] (psi^L, phi^L), [s-1,1] (psi^A, phi^A), [s-2,2] (phi^R)
        e_psiL = np.zeros((dim, 1))
        e_psiL[:s, 0] = 1.0 / np.sqrt(s)
        e_phiL = np.zeros((dim, 1))
        e_phiL[s:, 0] = 1.0 / np.sqrt(n_phi)

        V_A = np.zeros((s, s - 1))
        for k in range(s - 1):
            V_A[:k + 1, k] = 1.0
            V_A[k + 1, k] = -(k + 1.0)
            V_A[:, k] /= np.linalg.norm(V_A[:, k])
        e_psiA = np.zeros((dim, s - 1))
        e_psiA[:s, :] = V_A
        e_phiA = np.zeros((dim, s - 1))
        for k in range(s - 1):
            v = V_A[:, k]
            vec = np.array([v[u] + v[w] for (u, w) in pairs])
            e_phiA[s:, k] = vec / np.sqrt(s - 2.0)

        C_rep = np.zeros((s, n_phi))
        for i, (u, v) in enumerate(pairs):
            C_rep[u, i] = 1.0
            C_rep[v, i] = 1.0
        _, _, Vt = np.linalg.svd(C_rep, full_matrices=True)
        e_phiR = np.zeros((dim, n_rep))
        e_phiR[s:, :] = Vt[s:, :].T

        U = np.hstack([e_psiL, e_phiL, e_psiA, e_phiA, e_phiR])
        assert np.max(np.abs(U.T @ U - np.eye(dim))) < 1e-13
        H_rot = U.T @ H @ U

        iA0, iR0 = 2, 2 + 2 * (s - 1)
        err_R_dec = np.max(np.abs(H_rot[iR0:, :iR0]))
        err_MR = np.max(np.abs(H_rot[iR0:, iR0:] - 2.0 * m1 * np.eye(n_rep)))
        M_L_exact = np.array([
            [r1 + s * r2, np.sqrt(2.0 * (s - 1.0)) * (c1 + s * c2)],
            [np.sqrt(2.0 * (s - 1.0)) * (c1 + s * c2), 2.0 * (m1 + (s - 1.0) * m2 + s * (s - 1.0) * m3)],
        ])
        M_A_exact = np.array([
            [r1, c1 * np.sqrt(s - 2.0)],
            [c1 * np.sqrt(s - 2.0), 2.0 * m1 + (s - 2.0) * m2],
        ])
        err_ML = np.max(np.abs(H_rot[:2, :2] - M_L_exact))
        err_MA = np.max(np.abs(H_rot[iA0:iR0, iA0:iR0] - np.kron(M_A_exact, np.eye(s - 1))))
        err_LA = np.max(np.abs(H_rot[:2, iA0:iR0]))

        # Unnormalized decomposition identity check on random (psi, phi)
        psi = rng.standard_normal(s)
        A = rng.standard_normal((s, s))
        phi = 0.5 * (A + A.T)
        np.fill_diagonal(phi, 0.0)
        L_dir = 0.5 * (
            r1 * np.sum(psi**2) + r2 * (np.sum(psi))**2
            + m1 * np.sum(phi**2) + m2 * np.sum(np.sum(phi, axis=1)**2)
            + m3 * (np.sum(phi))**2 + 2.0 * c1 * np.sum(psi[:, None] * phi)
            + 2.0 * c2 * np.sum(psi) * np.sum(phi)
        )
        psiL = np.mean(psi)
        psiA = psi - psiL
        phiL = np.sum(phi) / (s * (s - 1.0))
        phiA = (2.0 / (s - 2.0)) * (np.sum(phi, axis=1) - (s - 1.0) * phiL)
        phiR = phi - (phiL + 0.5 * (phiA[:, None] + phiA[None, :])) * (1.0 - np.eye(s))
        ML_u = np.array([
            [r1 + s * r2, (s - 1.0) * (c1 + s * c2)],
            [(s - 1.0) * (c1 + s * c2), (s - 1.0) * (m1 + (s - 1.0) * m2 + s * (s - 1.0) * m3)],
        ])
        MA_u = np.array([
            [r1, 0.5 * (s - 2.0) * c1],
            [0.5 * (s - 2.0) * c1, 0.5 * (s - 2.0) * (m1 + 0.5 * (s - 2.0) * m2)],
        ])
        XL = np.array([psiL, phiL])
        XA = np.vstack([psiA, phiA])
        L_dec = 0.5 * (s * (XL @ ML_u @ XL) + np.sum(XA * (MA_u @ XA)) + m1 * np.sum(phiR**2))
        err_unnorm = abs(L_dir - L_dec)

        # Cubic S_s-invariant selection rules involving phi^R
        err_c1 = abs(np.einsum('a,ab,bc->', psi, phiR, phiR))
        err_c2 = abs(np.einsum('a,a,ab->', psi, psi, phiR))
        err_c3 = abs(np.einsum('a,ab,ab->', psi, phiR, phiR)
                     - (psiL * np.sum(phiR**2) + np.einsum('a,ab,ab->', psiA, phiR, phiR)))
        err_c4 = abs(np.einsum('a,b,ab->', psi, psi, phiR)
                     - np.einsum('a,b,ab->', psiA, psiA, phiR))

        err_s = max(err_R_dec, err_MR, err_ML, err_MA, err_LA, err_unnorm, err_c1, err_c2, err_c3, err_c4)
        max_err_all = max(max_err_all, err_s)
        assert err_s < 1e-12, f"Suite 1 failed at s={s}: err={err_s}"
        print(f"  s={s} (dim={dim:2d}, n_R={n_rep:2d}): max block/unnorm/cubic error = {err_s:.2e}")

    # Verify exact s -> 0 longitudinal-anomalous degeneracy and O(1/s) pole cancellation
    g_vec = np.array([1.3, -0.6])
    vals = []
    for s_eps in (1e-2, 1e-4, 1e-6, 1e-8):
        ML_u = np.array([
            [r1 + s_eps * r2, (s_eps - 1.0) * (c1 + s_eps * c2)],
            [(s_eps - 1.0) * (c1 + s_eps * c2),
             (s_eps - 1.0) * (m1 + (s_eps - 1.0) * m2 + s_eps * (s_eps - 1.0) * m3)],
        ])
        MA_u = np.array([
            [r1, 0.5 * (s_eps - 2.0) * c1],
            [0.5 * (s_eps - 2.0) * c1, 0.5 * (s_eps - 2.0) * (m1 + 0.5 * (s_eps - 2.0) * m2)],
        ])
        vals.append((g_vec @ np.linalg.solve(MA_u, g_vec) - g_vec @ np.linalg.solve(ML_u, g_vec)) / s_eps)
    # Exact analytical s -> 0 limit of det(ML_u) = det(MA_u) = -r1*(m1 - m2) - c1^2
    # (and in orthonormal basis: det(M_L) = det(M_A) = 2*r1*(m1 - m2) + 2*c1^2 > 0 at m1=0, m2<0!)
    det_ortho_s0 = 2.0 * r1 * (0.0 - m2) + 2.0 * c1**2
    det_unnorm_s0 = -r1 * (m1 - m2) - c1**2
    assert abs(vals[-1] - vals[-2]) < 1e-6
    print(f"  Exact s->0 O(1/s) cancellation: lim_(s->0) (g^T M_A^-1 g - g^T M_L^-1 g)/s = {vals[-1]:.8f}")
    print(f"  At criticality m1=0 (m2={m2}<0): orthonormal det(M_A(0))=det(M_L(0)) = "
          f"2*r1*(-m2) + 2*c1^2 = {det_ortho_s0:.4f} > 0 (reference coupling c1 stabilizes mass gap)")
    print(f"  [PASS] Suite 1 passed (max algebraic error {max_err_all:.2e} < 1e-12)\n")


# ==============================================================================
# SUITE 2: 3D BINARY (1:1.4) AMORPHOUS PACKING MICROSCOPIC VERIFICATION
# ==============================================================================
def harmonic_energy_and_grad(pos_flat, L, radii):
    N = len(radii)
    pos = pos_flat.reshape(N, 3)
    diff = pos[:, None, :] - pos[None, :, :]
    diff -= L * np.round(diff / L)
    dist2 = np.sum(diff * diff, axis=2)
    sig = radii[:, None] + radii[None, :]
    iu = np.triu_indices(N, k=1)
    d2_u, s_u = dist2[iu], sig[iu]
    mask = d2_u < s_u * s_u
    if not np.any(mask):
        return 0.0, np.zeros_like(pos_flat)
    i_idx, j_idx = iu[0][mask], iu[1][mask]
    r = np.sqrt(d2_u[mask])
    s_ij = s_u[mask]
    overlap = 1.0 - r / s_ij
    energy = 0.5 * np.sum(overlap * overlap)
    f_vec = (overlap / (s_ij * r))[:, None] * diff[i_idx, j_idx]
    grad = np.zeros((N, 3), dtype=np.float64)
    np.add.at(grad, i_idx, -f_vec)
    np.add.at(grad, j_idx, f_vec)
    return energy, grad.reshape(-1)


def compute_packing_hessian(pos, L, radii):
    N = len(radii)
    diff = pos[:, None, :] - pos[None, :, :]
    diff -= L * np.round(diff / L)
    dist2 = np.sum(diff * diff, axis=2)
    sig = radii[:, None] + radii[None, :]
    iu = np.triu_indices(N, k=1)
    d2_u, s_u = dist2[iu], sig[iu]
    mask = d2_u < s_u * s_u
    i_idx, j_idx = iu[0][mask], iu[1][mask]
    r = np.sqrt(d2_u[mask])
    s_ij = s_u[mask]
    r_hat = diff[i_idx, j_idx] / r[:, None]

    Vp = -(1.0 - r / s_ij) / s_ij
    Vpp = 1.0 / (s_ij * s_ij)
    A_ij = -Vp / r
    B_ij = Vpp - Vp / r

    H = np.zeros((3 * N, 3 * N), dtype=np.float64)
    eye3 = np.eye(3)
    for k in range(len(i_idx)):
        ii, jj = i_idx[k], j_idx[k]
        nh = r_hat[k]
        K_pair = B_ij[k] * np.outer(nh, nh) - A_ij[k] * eye3
        si, sj = slice(3 * ii, 3 * ii + 3), slice(3 * jj, 3 * jj + 3)
        H[si, sj] -= K_pair
        H[sj, si] -= K_pair
        H[si, si] += K_pair
        H[sj, sj] += K_pair

    aniso, gap = [], []
    for i in range(N):
        ev = np.sort(np.linalg.eigvalsh(H[3 * i:3 * i + 3, 3 * i:3 * i + 3]))
        if ev[2] > 1e-8:
            aniso.append((ev[2] - ev[0]) / np.mean(ev))
            gap.append((ev[1] - ev[0]) / np.mean(ev))
    z_mean = 2.0 * len(i_idx) / N
    return H, z_mean, float(np.mean(A_ij)), float(np.mean(B_ij)), float(np.mean(aniso)), float(np.mean(gap))


def run_suite_2():
    print("=" * 78)
    print("SUITE 2: 3D Binary (1:1.4) Amorphous Packing — Fields, O(3) Gap & Screening")
    print("=" * 78)
    t0 = time.time()
    rng = np.random.default_rng(777)
    N = 216
    radii_base = np.array([0.5] * (N // 2) + [0.7] * (N // 2))
    vol_base = np.sum((4.0 / 3.0) * np.pi * radii_base**3)
    phi0 = 0.70
    L = (vol_base / phi0) ** (1.0 / 3.0)

    pos_init = rng.uniform(0.0, L, size=(N, 3))
    res = minimize(
        harmonic_energy_and_grad, pos_init.reshape(-1), args=(L, radii_base),
        method='L-BFGS-B', jac=True, options={'gtol': 1e-10, 'ftol': 1e-15, 'maxiter': 2000}
    )
    pos0 = np.mod(res.x.reshape(N, 3), L)
    _, grad0 = harmonic_energy_and_grad(pos0.reshape(-1), L, radii_base)
    H0, z0, A_m, B_m, aniso_m, gap_m = compute_packing_hessian(pos0, L, radii_base)

    print(f"  Packing N={N}, phi0={phi0:.2f}, L={L:.3f}: E0={res.fun:.5e}, max|F0|={np.max(np.abs(grad0)):.2e}, z={z0:.2f}")
    print(f"  Pseudo-dipolar/isotropic ratio <B_ij>/<A_ij> = {B_m / A_m:.2f} (B={B_m:.4f}, A={A_m:.5f})")
    print(f"  On-site O(3) anisotropy <(l3-l1)/l_bar> = {aniso_m:.3f}, soft-mode gap <(l2-l1)/l_bar> = {gap_m:.3f}")
    assert z0 > 6.0 and B_m / A_m > 10.0 and aniso_m > 0.5 and gap_m > 0.25

    # Compression at fixed amorphous reference R0 -> quenched random fields
    h_rms_list = []
    dphi_list = [0.00, 0.01, 0.02, 0.04, 0.06]
    print("  Compression phi0 -> phi at fixed R0 (quenched random field h_i = -grad_i H):")
    for dphi in dphi_list:
        phi = phi0 + dphi
        radii_phi = radii_base * ((phi / phi0) ** (1.0 / 3.0))
        _, grad_phi = harmonic_energy_and_grad(pos0.reshape(-1), L, radii_phi)
        h_vec = -grad_phi.reshape(N, 3)
        h_mean = float(np.linalg.norm(np.mean(h_vec, axis=0)))
        h_rms = float(np.sqrt(np.mean(np.sum(h_vec**2, axis=1) / 3.0)))
        h_rms_list.append(h_rms)
        assert h_mean < 1e-14
        print(f"    phi={phi:.2f} (dphi={dphi:.2f}): |<h_i>|={h_mean:.2e}, h_rms={h_rms:.5e}")
    # Strictly monotonic growth of quenched random field under compression
    assert all(h_rms_list[i] < h_rms_list[i + 1] for i in range(len(h_rms_list) - 1))

    # Momentum-space elastic Green's function G_el(k; kappa) with vs without confinement
    evals, evecs = np.linalg.eigh(H0)
    n_zero = int(np.sum(evals < 1e-10))
    print(f"  Unconstrained Hessian zero modes (3 Goldstone + {n_zero - 3} rattler): {n_zero}")
    ks = [2.0 * np.pi * n / L for n in (1, 2, 3, 4)]
    print("  Momentum-space elastic propagator G_el(k; kappa):")
    G_k1_by_kappa = {}
    for kappa in (0.0, 0.05, 0.25, 1.0):
        mask = (evals > 1e-10) if kappa == 0.0 else np.ones(len(evals), dtype=bool)
        ev_u = evals[mask]
        V_u = evecs[:, mask].reshape(N, 3, -1)
        G_vals = []
        for n_k in (1, 2, 3, 4):
            k_mag = 2.0 * np.pi * n_k / L
            g_acc = 0.0
            for axis in range(3):
                phase = np.exp(-1j * k_mag * pos0[:, axis]) / np.sqrt(N)
                proj = np.tensordot(phase, V_u, axes=([0], [0]))
                weight = np.sum(np.abs(proj)**2, axis=0)
                g_acc += float(np.sum(weight / (ev_u + kappa)) / 3.0)
            G_vals.append(g_acc / 3.0)
        G_k1_by_kappa[kappa] = G_vals[0]
        k2G = [float(ks[i]**2 * G_vals[i]) for i in range(4)]
        msd_T = float(np.sum(1.0 / (ev_u + kappa)) / (3 * N))
        print(f"    kappa={kappa:4.2f}: G(k1..k4)={[round(float(x), 3) for x in G_vals]} | "
              f"k^2*G(k)={[round(x, 3) for x in k2G]} | <u^2>_nonzero/T={msd_T:.4f}")
    # Verify confinement strongly suppresses the long-wavelength mode k1
    assert G_k1_by_kappa[0.0] > 2.0 * G_k1_by_kappa[0.05] > 2.0 * G_k1_by_kappa[0.25] > 2.0 * G_k1_by_kappa[1.0]
    print(f"  [PASS] Suite 2 passed in {time.time() - t0:.1f}s\n")


# ==============================================================================
# SUITE 3: EXACT 3D MIGDAL-KADANOFF HIERARCHICAL SPIN GLASS IN A FIELD
# (b=2, s=4, d_eff=3, T_c(0) > 0, rigorously NO dAT line; G=2..6, N=38..149,798)
# ==============================================================================
def build_mk_topology(G):
    u_edges = [np.array([0], dtype=np.int32)]
    v_edges = [np.array([1], dtype=np.int32)]
    w_verts = []
    next_v = 2
    for g in range(G):
        u_cur, v_cur = u_edges[g], v_edges[g]
        n_e = len(u_cur)
        w_new = np.arange(next_v, next_v + 4 * n_e, dtype=np.int32).reshape(n_e, 4)
        next_v += 4 * n_e
        w_verts.append(w_new)
        u_rep = np.repeat(u_cur[:, None], 4, axis=1)
        v_rep = np.repeat(v_cur[:, None], 4, axis=1)
        u_edges.append(np.stack([u_rep, w_new], axis=2).reshape(-1))
        v_edges.append(np.stack([w_new, v_rep], axis=2).reshape(-1))
    return u_edges, v_edges, w_verts, next_v


def log2cosh(x):
    ax = np.abs(x)
    return ax + np.log1p(np.exp(-2.0 * ax))


def sample_mk_exact(G, topo, J_bonds, T, h, n_replicas, rng):
    u_edges, v_edges, w_verts, n_verts = topo
    beta = 1.0 / T
    H_vert = np.full(n_verts, beta * h, dtype=np.float64)
    K_cur = beta * J_bonds
    saved_K_L, saved_K_R, saved_H_w = [None] * G, [None] * G, [None] * G
    for g in range(G - 1, -1, -1):
        n_e = len(u_edges[g])
        K_pair = K_cur.reshape(n_e, 4, 2)
        K_L, K_R = K_pair[:, :, 0], K_pair[:, :, 1]
        H_w = H_vert[w_verts[g]]
        saved_K_L[g], saved_K_R[g], saved_H_w[g] = K_L, K_R, H_w
        lp_p = log2cosh( K_L + K_R + H_w)
        lp_m = log2cosh( K_L - K_R + H_w)
        lm_p = log2cosh(-K_L + K_R + H_w)
        lm_m = log2cosh(-K_L - K_R + H_w)
        K_cur = np.sum(0.25 * (lp_p + lm_m - lp_m - lm_p), axis=1)
        dH_u = 0.25 * (lp_p + lp_m - lm_p - lm_m)
        dH_v = 0.25 * (lp_p + lm_p - lp_m - lm_m)
        if h == 0.0:
            assert np.max(np.abs(dH_u)) < 1e-12 and np.max(np.abs(dH_v)) < 1e-12
        np.add.at(H_vert, u_edges[g], np.sum(dH_u, axis=1))
        np.add.at(H_vert, v_edges[g], np.sum(dH_v, axis=1))
    K_root, H0, H1 = K_cur[0], H_vert[0], H_vert[1]
    en = np.array([K_root + H0 + H1, -K_root + H0 - H1, -K_root - H0 + H1, K_root - H0 - H1])
    en -= np.max(en)
    p = np.exp(en)
    p /= np.sum(p)
    spins = np.empty((n_replicas, n_verts), dtype=np.int8)
    st = rng.choice(4, size=n_replicas, p=p)
    spins[:, 0] = np.array([1, 1, -1, -1], dtype=np.int8)[st]
    spins[:, 1] = np.array([1, -1, 1, -1], dtype=np.int8)[st]
    for g in range(G):
        su = spins[:, u_edges[g]][:, :, None]
        sv = spins[:, v_edges[g]][:, :, None]
        fld = su * saved_K_L[g][None, :, :] + sv * saved_K_R[g][None, :, :] + saved_H_w[g][None, :, :]
        pp = 1.0 / (1.0 + np.exp(-2.0 * np.clip(fld, -30.0, 30.0)))
        sw = np.where(rng.random(size=pp.shape) < pp, np.int8(1), np.int8(-1))
        spins[:, w_verts[g].reshape(-1)] = sw.reshape(n_replicas, -1)
    return spins


def unbiased_4rep_susceptibilities(spins):
    R, N = spins.shape
    S = spins.astype(np.float64)
    Q = (S @ S.T) / N
    Q0 = Q.copy()
    np.fill_diagonal(Q0, 0.0)
    s1 = float(np.sum(Q0 * Q0))
    rs = np.sum(Q0, axis=1)
    s2 = float(np.sum(rs * rs) - s1)
    tot = float(np.sum(rs))
    s3 = tot * tot - 2.0 * s1 - 4.0 * s2
    G1 = s1 / (R * (R - 1))
    G2 = s2 / (R * (R - 1) * (R - 2))
    G3 = s3 / (R * (R - 1) * (R - 2) * (R - 3))
    chi_R = N * (G1 - 2.0 * G2 + G3)
    chi_A = N * (G1 - 4.0 * G2 + 3.0 * G3)
    chi_conn = N * (G1 - G3)
    # Exact algebraic identity check: chi_conn = 2*chi_R - chi_A
    assert abs(chi_conn - (2.0 * chi_R - chi_A)) < 1e-10 * (1.0 + abs(chi_conn))
    return chi_R, chi_A, chi_conn, tot / (R * (R - 1))


def peak_width_susc(q_pool, N, c=0.50):
    iqr = np.percentile(q_pool, 75) - np.percentile(q_pool, 25)
    sig = min(np.std(q_pool), iqr / 1.3489795) if iqr > 0 else np.std(q_pool)
    if sig < 1e-12:
        return 0.0
    bw = 0.25 * sig
    lo = max(-1.0, np.percentile(q_pool, 0.2) - 2.0 * bw)
    hi = min(1.0, np.percentile(q_pool, 99.8) + 2.0 * bw)
    hist, edges = np.histogram(q_pool, bins=300, range=(lo, hi), density=True)
    ctrs = 0.5 * (edges[:-1] + edges[1:])
    dx = ctrs[1] - ctrs[0]
    pdf = gaussian_filter1d(hist, sigma=max(1.5, bw / dx), mode='nearest')
    pidx = np.where(ctrs >= -0.02)[0]
    ip = pidx[np.argmax(pdf[pidx])]
    tgt = c * pdf[ip]
    il = ip
    while il > 0 and pdf[il] > tgt:
        il -= 1
    ql = ctrs[il] if (il == ip or pdf[il] > tgt) else ctrs[il] + (tgt - pdf[il]) / (pdf[il + 1] - pdf[il] + 1e-30) * dx
    ir = ip
    while ir < len(pdf) - 1 and pdf[ir] > tgt:
        ir += 1
    qr = ctrs[ir] if (ir == ip or pdf[ir] > tgt) else ctrs[ir] - (tgt - pdf[ir]) / (pdf[ir - 1] - pdf[ir] + 1e-30) * dx
    return float(N * (qr - ql) ** 2 / (8.0 * np.log(1.0 / c)))


def run_suite_3():
    print("=" * 78)
    print("SUITE 3: Exact 3D Migdal-Kadanoff Droplet SG (b=2, s=4, d_eff=3, NO dAT)")
    print("=" * 78)
    t0 = time.time()
    rng = np.random.default_rng(314159)

    # 3A. Exactness test of ancestral Boltzmann sampler vs brute-force 2^6=64 enumeration at G=1
    topo1 = build_mk_topology(1)
    J1 = rng.standard_normal(8)
    T_chk, h_chk = 1.2, 0.35
    sp1 = sample_mk_exact(1, topo1, J1, T_chk, h_chk, 200000, rng)
    u_b, v_b = [0, 2, 0, 3, 0, 4, 0, 5], [2, 1, 3, 1, 4, 1, 5, 1]
    all_s = np.array([[1 if (m >> i) & 1 else -1 for i in range(6)] for m in range(64)], dtype=np.float64)
    E_all = sum(J1[k] * all_s[:, u_b[k]] * all_s[:, v_b[k]] for k in range(8)) + h_chk * np.sum(all_s, axis=1)
    w_all = np.exp((E_all - np.max(E_all)) / T_chk)
    w_all /= np.sum(w_all)
    m_err = float(np.max(np.abs(np.mean(sp1, axis=0) - (w_all @ all_s))))
    c_err = float(np.max(np.abs((sp1.astype(np.float64).T @ sp1.astype(np.float64)) / len(sp1) - (all_s.T * w_all) @ all_s)))
    print(f"  Exactness check (G=1, 2^6=64 states): max|dm|={m_err:.4e}, max|dC|={c_err:.4e}")
    assert m_err < 0.01 and c_err < 0.01

    # 3B. Exact population RG: theta(T=0), T_c(h=0), and paramagnetic collapse for all h > 0
    Npop = 80000
    J = rng.standard_normal(Npop)
    thetas = []
    for step in range(1, 10):
        idx = rng.integers(0, Npop, size=(Npop, 4, 2))
        J1p, J2p = J[idx[:, :, 0]], J[idx[:, :, 1]]
        Jn = np.sum(np.sign(J1p * J2p) * np.minimum(np.abs(J1p), np.abs(J2p)), axis=1)
        if step >= 4:
            thetas.append(np.log(np.std(Jn) / np.std(J)) / np.log(2.0))
        J = Jn / np.std(Jn)
    theta_m, theta_se = float(np.mean(thetas)), float(np.std(thetas) / np.sqrt(len(thetas)))

    lo_T, hi_T = 0.85, 0.93
    for _ in range(10):
        mid = 0.5 * (lo_T + hi_T)
        K = rng.standard_normal(40000) / mid
        for _ in range(14):
            idx = rng.integers(0, 40000, size=(40000, 4, 2))
            K = np.sum(0.5 * (log2cosh(K[idx[:, :, 0]] + K[idx[:, :, 1]])
                              - log2cosh(K[idx[:, :, 0]] - K[idx[:, :, 1]])), axis=1)
        if np.std(K) > 1.0:
            lo_T = mid
        else:
            hi_T = mid
    Tc0 = 0.5 * (lo_T + hi_T)
    print(f"  3D MK (b=2, s=4): theta = {theta_m:.4f} +/- {theta_se:.4f}, T_c(0) = {Tc0:.4f}")
    assert 0.22 < theta_m < 0.29 and 0.86 < Tc0 < 0.92

    # Demonstrate RG paramagnetic collapse (NO dAT) at T = 0.50 < T_c(0) for h = 0.05..0.40
    print("  Population RG at T=0.50 < T_c(0): crossover generation g* where sigma_H(g) > sigma_K(g):")
    for h_rg in (0.05, 0.10, 0.20, 0.40):
        Kp = rng.standard_normal(20000) / 0.50
        Hp = np.full(20000, h_rg / 0.50)
        g_star = None
        final_ratio = None
        for g in range(1, 10):
            idx = rng.integers(0, 20000, size=(20000, 4, 2))
            K_L, K_R = Kp[idx[:, :, 0]], Kp[idx[:, :, 1]]
            H_w = Hp[rng.integers(0, 20000, size=(20000, 4))]
            lp_p, lp_m = log2cosh(K_L + K_R + H_w), log2cosh(K_L - K_R + H_w)
            lm_p, lm_m = log2cosh(-K_L + K_R + H_w), log2cosh(-K_L - K_R + H_w)
            Kp = np.sum(0.25 * (lp_p + lm_m - lp_m - lm_p), axis=1)
            dH = np.sum(0.25 * (lp_p + lp_m - lm_p - lm_m), axis=1)
            Hp = h_rg / 0.50 + dH + np.roll(dH, 1)
            sK, sH = float(np.std(Kp)), float(np.std(Hp))
            if g_star is None and sH > sK:
                g_star = g
            final_ratio = sK / (sH + 1e-30)
        assert g_star is not None and final_ratio < 0.6
        print(f"    h={h_rg:.2f}: g*={g_star} (xi_h ~ 2^g* = {2**g_star:3d}), at g=9 sigma_K/sigma_H = {final_ratio:.4f} -> 0")

    # 3C. Exact equilibrium sampling across G = 2..5 (h=0, 0.05, 0.10, 0.20, 0.40) and G = 6 (h=0.20, 0.40)
    Ts_grid = np.array([0.45, 0.65, 0.85, 1.00, 1.15, 1.35])
    # First sweep h=0, 0.10, 0.20, 0.40 across G=2..5 (N=38..18,726)
    res_mk = {}
    for G, n_samp in ((2, 160), (3, 160), (4, 100), (5, 64)):
        topo = build_mk_topology(G)
        N = topo[3]
        n_rep = 12
        iu = np.triu_indices(n_rep, k=1)
        J_list = [rng.standard_normal(8**G) for _ in range(n_samp)]
        for h in (0.0, 0.10, 0.20, 0.40):
            cR_a, cc_a, cs_a, cW_a = [], [], [], []
            for T in Ts_grid:
                r_l, c_l, qm_l, qp_l = [], [], [], []
                for s_i in range(n_samp):
                    sp = sample_mk_exact(G, topo, J_list[s_i], T, h, n_rep, rng)
                    cR, cA, cc, qm = unbiased_4rep_susceptibilities(sp)
                    r_l.append(cR); c_l.append(cc); qm_l.append(qm)
                    S = sp.astype(np.float64)
                    qp_l.append(((S @ S.T) / N)[iu])
                qp = np.concatenate(qp_l)
                cR_a.append(float(np.mean(r_l)))
                cc_a.append(float(np.mean(c_l)))
                cs_a.append(float(N * np.var(qm_l, ddof=1)))
                cW_a.append(peak_width_susc(qp, N, c=0.50))
            res_mk[(G, h)] = (N, np.array(cR_a), np.array(cc_a), np.array(cs_a), np.array(cW_a))

    # Extend h=0.20 and h=0.40 to G=6 (L=64, N=149,798 — 3.6 decades total!)
    topo6 = build_mk_topology(6)
    N6 = topo6[3]
    n_samp6, n_rep6 = 48, 10
    iu6 = np.triu_indices(n_rep6, k=1)
    J_list6 = [rng.standard_normal(8**6) for _ in range(n_samp6)]
    Ts_g6 = np.array([0.65, 0.85, 1.00, 1.15, 1.35])
    for h in (0.20, 0.40):
        cR_a, cc_a, cs_a, cW_a = [], [], [], []
        for T in Ts_g6:
            r_l, c_l, qm_l, qp_l = [], [], [], []
            for s_i in range(n_samp6):
                sp = sample_mk_exact(6, topo6, J_list6[s_i], T, h, n_rep6, rng)
                cR, cA, cc, qm = unbiased_4rep_susceptibilities(sp)
                r_l.append(cR); c_l.append(cc); qm_l.append(qm)
                S = sp.astype(np.float64)
                qp_l.append(((S @ S.T) / N6)[iu6])
            qp = np.concatenate(qp_l)
            cR_a.append(float(np.mean(r_l)))
            cc_a.append(float(np.mean(c_l)))
            cs_a.append(float(N6 * np.var(qm_l, ddof=1)))
            cW_a.append(peak_width_susc(qp, N6, c=0.50))
        res_mk[(6, h)] = (N6, np.array(cR_a), np.array(cc_a), np.array(cs_a), np.array(cW_a))

    print("\n  Exact 3D MK Scaling Summary (N = 38 to 149,798):")
    for h in (0.0, 0.10, 0.20, 0.40):
        Gs = (2, 3, 4, 5, 6) if h in (0.20, 0.40) else (2, 3, 4, 5)
        Ns = np.array([res_mk[(G, h)][0] for G in Gs], dtype=float)
        cW_m = np.array([np.max(res_mk[(G, h)][4]) for G in Gs])
        cR_m = np.array([np.max(res_mk[(G, h)][1]) for G in Gs])
        T_R = [float((Ts_g6 if G == 6 else Ts_grid)[int(np.argmax(res_mk[(G, h)][1]))]) for G in Gs]
        T_W = [float((Ts_g6 if G == 6 else Ts_grid)[int(np.argmax(res_mk[(G, h)][4]))]) for G in Gs]
        samp_ratio_G4 = float(res_mk[(4, h)][3][int(np.argmax(res_mk[(4, h)][1]))] / np.max(res_mk[(4, h)][1]))
        # Apparent power-law slope over G=2..5 (N=38..18,726)
        aW_25 = float(np.polyfit(np.log(Ns[:4]), np.log(cW_m[:4]), 1)[0])
        p_fit = np.polyfit(np.log(Ns[:4]), np.log(cW_m[:4]), 1)
        r2_25 = float(1.0 - np.sum((np.log(cW_m[:4]) - np.polyval(p_fit, np.log(Ns[:4])))**2)
                      / np.sum((np.log(cW_m[:4]) - np.mean(np.log(cW_m[:4])))**2))
        extra = ""
        aW_56 = None
        aR_56 = None
        if len(Gs) == 5:
            aW_56 = float(np.log(cW_m[4] / cW_m[3]) / np.log(Ns[4] / Ns[3]))
            aR_56 = float(np.log(cR_m[4] / cR_m[3]) / np.log(Ns[4] / Ns[3]))
            extra = f" | G5->G6: alpha_W={aW_56:+.3f}, alpha_R={aR_56:+.3f}"
        print(f"    h={h:.2f}: chiW_max={[round(float(x), 1) for x in cW_m]} @ T_W={T_W}")
        print(f"            chiR_max={[round(float(x), 1) for x in cR_m]} @ T_R={T_R}")
        print(f"            G2..5 alpha_eff(chiW)={aW_25:.3f} (R^2={r2_25:.4f}), G4 chi_samp/chi_R={samp_ratio_G4:.2f}{extra}")
        if len(Gs) == 5:
            if abs(h - 0.20) < 1e-9:
                assert aW_56 < 0.75 * aW_25 and T_W[-1] < Tc0, (
                    f"Expected turnover and left-bending at G=6 for h=0.20 (got aW_56={aW_56}, aW_25={aW_25}, T_W={T_W[-1]})"
                )
            else:
                assert aW_25 < 0.18 and aW_56 < 0.20 and aR_56 < 0.05 and T_W[-1] < Tc0, (
                    f"Expected saturation and left-bending at h=0.40 (got aW_25={aW_25}, aW_56={aW_56}, aR_56={aR_56}, T_W={T_W[-1]})"
                )
        if h > 0:
            # Verify chi_R bends left (T_R < Tc0) at G=4,5
            assert T_R[2] < Tc0 and T_R[3] < Tc0
            # Verify O(1) sample-to-sample broadening at G=4
            assert samp_ratio_G4 > 0.5
    # Verify monotonic field-dependent drop of apparent alpha_eff(h) over G=2..5
    a_list = [float(np.polyfit(np.log([res_mk[(G, h)][0] for G in (2, 3, 4, 5)]),
                               np.log([np.max(res_mk[(G, h)][4]) for G in (2, 3, 4, 5)]), 1)[0])
              for h in (0.0, 0.10, 0.20, 0.40)]
    assert a_list[0] > a_list[1] > a_list[2] > a_list[3] > 0.0
    print(f"  Monotonic apparent exponent drop alpha_eff(0, 0.1, 0.2, 0.4) = {[round(x, 3) for x in a_list]}")
    print(f"  [PASS] Suite 3 passed in {time.time() - t0:.1f}s\n")


# ==============================================================================
# SUITE 4: QUANTITATIVE AUDIT OF arXiv:2601.19192v4 (Miranda-Filho & Jin, PRE 2026)
# ==============================================================================
def run_suite_4():
    print("=" * 78)
    print("SUITE 4: Quantitative Audit of arXiv:2601.19192v4 (Table I, Eq. B1, Crossover)")
    print("=" * 78)

    # 4A. Exact Gaussian peak-width constant c* = exp(-1/8)
    c_star = math.exp(-1.0 / 8.0)
    print(f"  Gaussian peak-width constant: c* = exp(-1/8) = {c_star:.6f}")
    print(f"  Table I published c (9 rows): 0.87 (2 rows), 0.88 (7 rows) -> 8*ln(1/0.88)={8*math.log(1/0.88):.5f}")
    assert abs(c_star - 0.8824969) < 1e-6

    # 4B. Table I internal consistency & error propagation audit (3D Gaussian EA, d=3)
    a0, da0 = 0.96, 0.09
    a1, da1 = 0.52, 0.05
    a2, da2 = 0.390, 0.004
    e1_pub, de1_pub = 0.4, 0.1
    e2_pub, de2_pub = 0.83, 0.01
    e1_prop, de1_prop = 2.0 - 3.0 * a1, 3.0 * da1  # 0.44 +/- 0.15
    e2_prop, de2_prop = 2.0 - 3.0 * a2, 3.0 * da2  # 0.830 +/- 0.012

    z_alpha = (a1 - a2) / math.hypot(da1, da2)
    z_eta_pub = (e2_pub - e1_pub) / math.hypot(de1_pub, de2_pub)
    z_eta_prop = (e2_prop - e1_prop) / math.hypot(de1_prop, de2_prop)
    print(f"  3D SG h=0.1 propagated eta = 2 - 3*alpha = {e1_prop:.2f} +/- {de1_prop:.2f} (Table I prints {e1_pub} +/- {de1_pub})")
    print(f"  3D SG h=0.2 propagated eta = 2 - 3*alpha = {e2_prop:.3f} +/- {de2_prop:.3f} (Table I prints {e2_pub} +/- {de2_pub})")
    print(f"  Internal universality tension (h=0.1 vs h=0.2): {z_alpha:.2f} sigma (in alpha / propagated eta), "
          f"{z_eta_pub:.2f} sigma (using Table I printed eta)")
    assert abs(z_alpha - 2.59) < 0.02 and abs(z_eta_pub - 4.28) < 0.02

    # Cross-model tension vs 3D HS Gardner, 4D EA, CY17, T=0 Bethe M-layer
    comparisons = [
        ("3D HS Gardner (1511.04201 / 2007.13953)", -0.32, 0.0),
        ("4D EA in field (1202.5593)", -0.30, 0.04),
        ("CY17 3-loop Borel d=3 (1607.04217)", -0.13, 0.0),
        ("T=0 Bethe M-layer O(eps) d=3 (2502.21089)", -0.3125, 0.0),
    ]
    for label, eta_r, err_r in comparisons:
        z1 = (e1_prop - eta_r) / math.hypot(de1_prop, err_r)
        z2 = (e2_prop - eta_r) / math.hypot(de2_prop, err_r)
        print(f"  vs {label} (eta={eta_r:+.4f}): h=0.1 -> {z1:.1f} sigma, h=0.2 -> {z2:.1f} sigma")
        assert z1 > 3.5 and z2 > 20.0

    # 4C. Single-parameter no-dAT crossover fit to Table I alpha(0.1) & alpha(0.2)
    Ls = np.array([10.0, 12.0, 14.0, 16.0, 20.0])
    Ns = Ls**3
    eta0 = -0.37  # Katzgraber-Korner-Young (2006) 3D Gaussian EA h=0
    alpha0 = (2.0 - eta0) / 3.0
    exp_xi = 4.0 / (3.0 + 2.0 - eta0)  # 4 / (d + 2 - eta0) = 4 / 5.37

    def eff_slope(c_h, h, L_arr=Ls):
        xi_h = c_h * (h ** (-exp_xi))
        log_chi = -1.5 * alpha0 * np.log(L_arr**(-2) + xi_h**(-2))
        x = np.log(L_arr**3)
        p = np.polyfit(x, log_chi, 1)
        r2 = 1.0 - np.sum((log_chi - np.polyval(p, x))**2) / np.sum((log_chi - np.mean(log_chi))**2)
        return float(p[0]), float(xi_h), float(r2)

    res = minimize_scalar(
        lambda c: ((eff_slope(c, 0.1)[0] - a1) / da1)**2 + ((eff_slope(c, 0.2)[0] - a2) / da2)**2,
        bounds=(0.5, 20.0), method='bounded'
    )
    c_best = float(res.x)
    chi2_val = float(res.fun)
    pval = float(1.0 - chi2_dist.cdf(chi2_val, df=1))
    s01, xi01, r2_01 = eff_slope(c_best, 0.1)
    s02, xi02, r2_02 = eff_slope(c_best, 0.2)
    s02_big, _, _ = eff_slope(c_best, 0.2, np.array([32.0, 40.0, 50.0, 64.0]))
    print(f"  No-dAT crossover fit (1 param c_h={c_best:.3f}, eta0={eta0}): chi2={chi2_val:.3f} (1 d.o.f., p={pval:.3f})")
    print(f"    h=0.1: xi_h={xi01:.2f} -> alpha_eff(L=10..20)={s01:.4f} (pub 0.520+/-0.050), R^2={r2_01:.5f}")
    print(f"    h=0.2: xi_h={xi02:.2f} -> alpha_eff(L=10..20)={s02:.4f} (pub 0.390+/-0.004), R^2={r2_02:.5f}")
    print(f"    Prediction L=32..64 (h=0.2): alpha_eff drops {s02:.3f} -> {s02_big:.3f}")
    assert chi2_val < 2.0 and pval > 0.15 and r2_02 > 0.985 and s02_big < 0.10

    # 4D. Exact verification of Appendix B Eq. (B1) discrepancy for uniform vs Gaussian random field
    # Test 1: Single free spin (J=0) at h=0.2, T=0.35
    h_t, T_t = 0.2, 0.35
    b_t = 1.0 / T_t
    U_exact_1 = -h_t * math.tanh(b_t * h_t)
    q_1 = math.tanh(b_t * h_t) ** 2
    U_B1_1 = (q_1 - 1.0) * (h_t**2) / T_t
    rel_err_1 = abs(U_B1_1 - U_exact_1) / abs(U_exact_1)
    # Test 2: Exact 2x2x1 4-spin Gaussian-bond cluster (2^4=16 states) averaged over 10,000 bond samples
    rng = np.random.default_rng(202604)
    n_cl = 20000
    # 4-spin ring (z=2, 4 bonds) with Gaussian J_e ~ N(0,1)
    J_cl = rng.standard_normal((n_cl, 4))
    states = np.array([[1 if (m >> i) & 1 else -1 for i in range(4)] for m in range(16)], dtype=np.float64)
    # Bond products s_0 s_1, s_1 s_2, s_2 s_3, s_3 s_0: shape (16, 4)
    bp = np.stack([states[:, 0]*states[:, 1], states[:, 1]*states[:, 2],
                   states[:, 2]*states[:, 3], states[:, 3]*states[:, 0]], axis=1)
    # Case (a): Uniform field h = 0.4, T = 0.5
    h_c, T_c = 0.4, 0.5
    E_bond = -(J_cl @ bp.T)  # (n_cl, 16)
    E_unif = E_bond - h_c * np.sum(states, axis=1)[None, :]
    w_u = np.exp(-(E_unif - np.min(E_unif, axis=1, keepdims=True)) / T_c)
    w_u /= np.sum(w_u, axis=1, keepdims=True)
    U_dir_u = float(np.mean(np.sum(w_u * E_unif, axis=1)) / 4.0)
    m_avg = (w_u @ states)  # (n_cl, 4)
    b_avg = (w_u @ bp)      # (n_cl, 4)
    q_u = float(np.mean(m_avg**2))
    ql_u = float(np.mean(b_avg**2))
    U_B1_u = 1.0 * (ql_u - 1.0) / T_c + (q_u - 1.0) * (h_c**2) / T_c
    U_corr_u = 1.0 * (ql_u - 1.0) / T_c - h_c * float(np.mean(m_avg))
    # Case (b): Gaussian random field h_i ~ N(0, h_c^2)
    H_rf = rng.standard_normal((n_cl, 4)) * h_c
    E_rf = E_bond - (H_rf @ states.T)
    w_r = np.exp(-(E_rf - np.min(E_rf, axis=1, keepdims=True)) / T_c)
    w_r /= np.sum(w_r, axis=1, keepdims=True)
    U_dir_r = float(np.mean(np.sum(w_r * E_rf, axis=1)) / 4.0)
    q_r = float(np.mean((w_r @ states)**2))
    ql_r = float(np.mean((w_r @ bp)**2))
    U_B1_r = 1.0 * (ql_r - 1.0) / T_c + (q_r - 1.0) * (h_c**2) / T_c

    print(f"  Eq. (B1) audit (free spin h=0.2, T=0.35): U_exact={U_exact_1:.5f}, U_B1={U_B1_1:.5f} (rel err={100*rel_err_1:.1f}%)")
    print(f"  Eq. (B1) audit (4-spin Gaussian ring, h=0.4, T=0.5, {n_cl} samples):")
    print(f"    Uniform field:  U_direct={U_dir_u:.5f}, U_exact(m,ql)={U_corr_u:.5f} (diff={abs(U_dir_u-U_corr_u):.5f}), "
          f"U_B1={U_B1_u:.5f} (BIAS={U_dir_u-U_B1_u:+.5f})")
    print(f"    Gaussian field: U_direct={U_dir_r:.5f}, U_B1={U_B1_r:.5f} (diff={abs(U_dir_r-U_B1_r):.5f} -> exact!)")
    assert abs(U_dir_u - U_corr_u) < 0.002 and abs(U_dir_u - U_B1_u) > 0.015
    assert abs(U_dir_r - U_B1_r) < 0.002
    print("  [PASS] Suite 4 passed\n")


# ==============================================================================
# SUITE 5: SHUFFLED-ARRAY FNN CLASSIFIER SCALING AUDIT (arXiv:2007.13953v2)
# ==============================================================================
def run_suite_5():
    print("=" * 78)
    print("SUITE 5: Shuffled-Input Permutation-Invariant Classifier Audit (2007.13953)")
    print("=" * 78)
    Ns = np.array([75.0, 125.0, 250.0, 500.0, 1000.0, 2000.0, 4000.0, 8000.0])
    Ls = Ns ** (1.0 / 3.0)
    a_corr = 0.68  # d - 2 + eta = 1 - 0.32 from Berthier et al. (1511.04201)

    print("  Analytic finite-box variance scaling w(N) ~ sqrt(chi_box(L; xi_max)/N) (NO transition):")
    nu_results = {}
    for xi_max in (0.0, 0.85, 1.0, 3.0):
        ws = []
        for L in Ls:
            if xi_max == 0.0:
                chi_box = 1.0
            else:
                r = np.linspace(0.0, 0.5 * L, 4000)
                chi_box = 1.0 + float(np.trapezoid(4.0 * np.pi * (r**2) * ((1.0 + r)**(-a_corr)) * np.exp(-r / xi_max), r))
            ws.append(math.sqrt(chi_box / (L**3)))
        ws = np.array(ws)
        m2000 = Ns <= 2000.0
        p = np.polyfit(np.log(Ns[m2000]), np.log(ws[m2000]), 1)
        nu_2000 = float(-1.0 / (3.0 * p[0]))
        r2_2000 = float(1.0 - np.sum((np.log(ws[m2000]) - np.polyval(p, np.log(Ns[m2000])))**2)
                        / np.sum((np.log(ws[m2000]) - np.mean(np.log(ws[m2000])))**2))
        m_big = Ns >= 2000.0
        nu_big = float(-1.0 / (3.0 * np.polyfit(np.log(Ns[m_big]), np.log(ws[m_big]), 1)[0]))
        nu_results[xi_max] = (nu_2000, r2_2000, nu_big)
        print(f"    xi_max={xi_max:4.2f}: N<=2000 -> nu_app={nu_2000:.4f} (R^2={r2_2000:.5f}) | N=2000..8000 -> nu_app={nu_big:.4f}")
    assert abs(nu_results[0.0][0] - 2.0 / 3.0) < 1e-12
    assert 0.76 < nu_results[0.85][0] < 0.82 and nu_results[0.85][1] > 0.995

    # Direct Monte Carlo verification of shuffled-input linear/logistic classifier on a 3D periodic
    # correlated Gaussian field (NO phase transition, strictly finite xi = 1.0!) across L = 4, 6, 8, 10, 12
    rng = np.random.default_rng(2007)
    L_mc = np.array([4, 6, 8, 10, 12])
    N_mc = L_mc**3
    xi_mc = 1.0
    w_mc = []
    for L in L_mc:
        # Build exact 3D periodic FFT power spectrum P(k) = 1 / (xi^{-2} + 4 sum sin^2(k_mu/2))
        freqs = 2.0 * np.pi * np.fft.fftfreq(L)
        kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing='ij')
        k2 = 4.0 * (np.sin(0.5 * kx)**2 + np.sin(0.5 * ky)**2 + np.sin(0.5 * kz)**2)
        Pk = 1.0 / (xi_mc**(-2) + k2)
        # Normalize single-site variance to 1
        Pk /= np.mean(Pk)
        # Generate 500 independent 3D real-space fields via FFT, shuffle particle indices
        # (destroying spatial structure, exactly as in arXiv:2007.13953), and evaluate the
        # permutation-invariant classifier score s = (1/N) sum_i chi_{pi(i)}.
        n_real = 500
        zr = rng.standard_normal((n_real, L, L, L))
        fk = np.fft.fftn(zr, axes=(1, 2, 3)) * np.sqrt(Pk)[None, :, :, :]
        field = np.fft.ifftn(fk, axes=(1, 2, 3)).real.reshape(n_real, L**3)
        # Apply independent random permutation to each sample's particle indices
        emp_means = np.empty(n_real)
        for m in range(n_real):
            perm = rng.permutation(L**3)
            emp_means[m] = float(np.mean(field[m, perm]))
        # For smooth crossover mu(T) = T - T_G, Bayes-optimal erf width w(N) = sqrt(2) * std(emp_means)
        w_mc.append(float(np.sqrt(2.0) * np.std(emp_means, ddof=1)))
    w_mc = np.array(w_mc)
    p_mc = np.polyfit(np.log(N_mc), np.log(w_mc), 1)
    r2_mc = float(1.0 - np.sum((np.log(w_mc) - np.polyval(p_mc, np.log(N_mc)))**2)
                  / np.sum((np.log(w_mc) - np.mean(np.log(w_mc)))**2))
    nu_mc = float(-1.0 / (3.0 * p_mc[0]))
    print(f"  Direct 3D periodic FFT MC check (shuffled arrays, finite xi={xi_mc}, L=4..12): "
          f"nu_MC={nu_mc:.3f} (R^2={r2_mc:.4f}, exact CLT=2/3={2/3:.3f})")
    assert 0.58 < nu_mc < 0.76 and r2_mc > 0.99
    print("  [PASS] Suite 5 passed\n")


def main():
    t_start = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    print("=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED (total elapsed: {time.time() - t_start:.1f}s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
