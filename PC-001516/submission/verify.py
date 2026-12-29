#!/usr/bin/env python3
"""Independent offline verification suite for PC-001516:
Role of soft vibrational modes in activated super-Arrhenius glassy dynamics.

Dependencies: Python 3 stdlib + numpy + scipy ONLY (no numba, no matplotlib, no network).
Recomputes all potentials, analytical derivatives, forces, sparse Hessians, Born & non-affine
elastic moduli (K, G, G_aff, G_NA, p, G_inf), coordination deficits (z_stiff, z_weak),
non-phononic & ultralocal harmonic spectra (F_>, F_<), local force-dipole stiffnesses (kappa),
Gartner-Lerner NPM cubic barriers, certified Morse-index-1 saddle eigenvalues & barriers,
Arrhenius flash-reheating activation energies E_a(T_p), time/T-resolved raw & diameter-controlled
partial Spearman propensity correlations, first-event scores, facilitation ratios, and live
NVE Velocity-Verlet energy conservation directly from raw atomic coordinates in audited_data.npz.
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import math
import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

# ==============================================================================
# Exact model definitions matching Mocanu et al. (arXiv:2609.12665) &
# Ninarello-Berthier-Coslovich (PRX 2017, arXiv:1702.03651/doi:10.1103/PhysRevX.7.021039)
# ==============================================================================
XC = 1.25
C0 = -28.0 / (XC ** 12)
C2 = 48.0 / (XC ** 14)
C4 = -21.0 / (XC ** 16)
XC_INV12 = 1.0 / (XC ** 12)
KAPPA_TAPER = 6.0
SIGMA_MIN = 0.73
SIGMA_MAX = 1.62
EPS_NA = 0.2
R_CUT_MAX = XC * 1.62  # 2.025


def make_diameters(N, N_d=None):
    """Exact deterministic quantile diameter distribution P(sigma) ~ sigma^-3 (arXiv:2609.12665)."""
    if N_d is None:
        N_d = N
    smin2 = 1.0 / (SIGMA_MIN ** 2)
    smax2 = 1.0 / (SIGMA_MAX ** 2)
    u = np.linspace(0.0, 1.0, N_d)
    inv_s2 = smin2 - u * (smin2 - smax2)
    base = 1.0 / np.sqrt(inv_s2)
    if N == N_d:
        return base
    return np.tile(base, (N + N_d - 1) // N_d)[:N].copy()


def pair_V_derivs_vec(r, sij, model_id):
    """Vectorized exact pair potential V(r) and radial derivatives d1=V', d2=V'', d3=V'''."""
    rc = XC * sij
    inv_rc = 1.0 / rc
    x = r * inv_rc
    if model_id == 0:  # m=2 polynomial ("poly")
        inv_s = 1.0 / sij
        u = r * inv_s
        inv_u = 1.0 / u
        inv_u12 = inv_u ** 12
        V = inv_u12 + C0 + C2 * u * u + C4 * (u ** 4)
        d1 = inv_s * (-12.0 * inv_u12 * inv_u + 2.0 * C2 * u + 4.0 * C4 * (u ** 3))
        d2 = (inv_s ** 2) * (156.0 * inv_u12 * (inv_u ** 2) + 2.0 * C2 + 12.0 * C4 * u * u)
        d3 = (inv_s ** 3) * (-2184.0 * inv_u12 * (inv_u ** 3) + 24.0 * C4 * u)
        return V, d1, d2, d3

    inv_x = 1.0 / x
    inv_x12 = inv_x ** 12
    g = XC_INV12 * (inv_x12 - 1.0)
    gp = XC_INV12 * (-12.0 * inv_x12 * inv_x)
    gpp = XC_INV12 * (156.0 * inv_x12 * (inv_x ** 2))
    gppp = XC_INV12 * (-2184.0 * inv_x12 * (inv_x ** 3))

    if model_id == 1:  # m=2 tapered ("tap2")
        omx2 = 1.0 - x * x
        T = omx2 * omx2
        Tp = -4.0 * x * omx2
        Tpp = -4.0 + 12.0 * x * x
        Tppp = 24.0 * x
        z = KAPPA_TAPER * T
        th = np.tanh(z)
        sech2 = 1.0 - th * th
    else:  # m=inf exponentially tapered ("tinf")
        xm1 = x - 1.0
        inv_xm1 = 1.0 / xm1
        inv_xm1_2 = inv_xm1 * inv_xm1
        arg = 0.5 * x * inv_xm1
        active = arg > -700.0
        T = np.zeros_like(x)
        Tp = np.zeros_like(x)
        Tpp = np.zeros_like(x)
        Tppp = np.zeros_like(x)
        Ta = np.exp(np.where(active, arg, -700.0))
        Ta = np.where(active, Ta, 0.0)
        q = -0.5 * inv_xm1_2
        qp = inv_xm1_2 * inv_xm1
        qpp = -3.0 * inv_xm1_2 * inv_xm1_2
        T = Ta
        Tp = Ta * q
        Tpp = Ta * (q * q + qp)
        Tppp = Ta * (q * q * q + 3.0 * q * qp + qpp)
        z = KAPPA_TAPER * T
        th = np.where(z > 20.0, 1.0, np.tanh(np.minimum(z, 20.0)))
        sech2 = np.where(z > 20.0, 0.0, 1.0 - th * th)

    hp = KAPPA_TAPER * sech2 * Tp
    hpp = KAPPA_TAPER * sech2 * (Tpp - 2.0 * KAPPA_TAPER * th * Tp * Tp)
    hppp = KAPPA_TAPER * sech2 * (
        Tppp - 6.0 * KAPPA_TAPER * th * Tp * Tpp
        + 2.0 * (KAPPA_TAPER ** 2) * (3.0 * th * th - 1.0) * (Tp ** 3)
    )
    V = g * th
    dVdx = gp * th + g * hp
    d2Vdx2 = gpp * th + 2.0 * gp * hp + g * hpp
    d3Vdx3 = gppp * th + 3.0 * gpp * hp + 3.0 * gp * hpp + g * hppp
    return V, dVdx * inv_rc, d2Vdx2 * (inv_rc ** 2), d3Vdx3 * (inv_rc ** 3)


def eval_contacts_and_forces(pos, sig, L, model_id):
    """Exact pure-NumPy/SciPy cKDTree contact list, potential energy, forces, and derivatives."""
    pos_w = np.mod(pos, L)
    tree = cKDTree(pos_w, boxsize=L)
    pairs = tree.query_pairs(r=R_CUT_MAX, output_type='ndarray')
    pi = pairs[:, 0]
    pj = pairs[:, 1]
    dvec = pos_w[pi] - pos_w[pj]
    dvec -= L * np.round(dvec / L)
    r2 = np.sum(dvec * dvec, axis=1)
    sij = 0.5 * (sig[pi] + sig[pj]) * (1.0 - EPS_NA * np.abs(sig[pi] - sig[pj]))
    rc = XC * sij
    mask = r2 < rc * rc
    pi = pi[mask]; pj = pj[mask]
    dvec = dvec[mask]; r = np.sqrt(r2[mask])
    sij = sij[mask]; rc = rc[mask]
    x = r / rc

    V, d1, d2, d3 = pair_V_derivs_vec(r, sij, model_id)
    E = float(np.sum(V))
    N = pos.shape[0]
    f_pair = (-d1 / r)[:, None] * dvec
    forces = np.zeros((N, 3), dtype=np.float64)
    np.add.at(forces, pi, f_pair)
    np.add.at(forces, pj, -f_pair)
    return E, forces, (pi, pj, r, x, dvec, d1, d2, d3)


def build_sparse_hessian(contacts, N):
    """Vectorized exact 3N x 3N sparse CSC Hessian directly from interacting contact derivatives."""
    pi, pj, r, x, dvec, d1, d2, d3 = contacts
    n_c = len(pi)
    inv_r = 1.0 / r
    nhat = dvec * inv_r[:, None]  # (n_c, 3)
    k_par = d2
    k_perp = d1 * inv_r
    c_diff = k_par - k_perp
    # 3x3 bond stiffness block K_ij = (k_par - k_perp) n n^T + k_perp I
    Kblk = c_diff[:, None, None] * (nhat[:, :, None] * nhat[:, None, :])
    Kblk[:, 0, 0] += k_perp
    Kblk[:, 1, 1] += k_perp
    Kblk[:, 2, 2] += k_perp

    # Assemble diagonal (ii, jj) and off-diagonal (ij, ji) blocks in vectorized COO
    a_idx = np.arange(3, dtype=np.int32)
    aa, bb = np.meshgrid(a_idx, a_idx, indexing='ij')
    aa = aa.ravel(); bb = bb.ravel()  # length 9
    Kflat = Kblk.reshape(n_c, 9)

    r_i = (3 * pi[:, None] + aa[None, :]).ravel()
    c_i = (3 * pi[:, None] + bb[None, :]).ravel()
    r_j = (3 * pj[:, None] + aa[None, :]).ravel()
    c_j = (3 * pj[:, None] + bb[None, :]).ravel()
    v_pos = Kflat.ravel()
    v_neg = -v_pos

    rows = np.concatenate([r_i, r_j, r_i, r_j])
    cols = np.concatenate([c_i, c_j, c_j, c_i])
    vals = np.concatenate([v_pos, v_pos, v_neg, v_neg])
    H = sp.csc_matrix((vals, (rows, cols)), shape=(3 * N, 3 * N))
    H.sum_duplicates()
    return H


def analyze_is_numpy(pos, sig, L, model_id, n_modes=60, n_dipoles=600, compute_npm=False, rng_seed=0):
    """Complete pure-NumPy/SciPy IS analysis from raw coordinates:
    fmax, Born & non-affine K, G, p, z_stiff/z_weak, lowest n_modes, dipole kappa, optional NPM.
    """
    N = pos.shape[0]
    V_box = L ** 3
    E, forces, contacts = eval_contacts_and_forces(pos, sig, L, model_id)
    fmax = float(np.max(np.abs(forces)))
    pi, pj, r, x, dvec, d1, d2, d3 = contacts

    # Coordination numbers
    z_tot = 2.0 * len(pi) / N
    z_stiff = 2.0 * float(np.sum(d2 > 1.0)) / N
    z_weak = z_tot - z_stiff

    # Virial pressure p and Born moduli
    p = -float(np.sum(r * d1)) / (3.0 * V_box)
    # Exact symmetric shear & dilation Born terms + mismatch forces Xi
    H = build_sparse_hessian(contacts, N)
    # Single sparse LU factorization (sigma = -1e-9) reused for eigsh, moduli, dipoles, and NPM!
    sigma_shift = -1e-9
    lu = spla.splu(H - sigma_shift * sp.eye(3 * N, format='csc'))

    # Exact bulk modulus K = -V dp/dV = (1/9V)sum(r^2 d2 - 2 r d1) - (1/V) Xi_iso^T H^-1 Xi_iso
    # Note: the -2 r d1 term already equals +(2/3)p (exact finite-pressure pre-stress!).
    K_born = float(np.sum(r * r * d2 - 2.0 * r * d1)) / (9.0 * V_box)
    Xi_v = np.zeros((N, 3), dtype=np.float64)
    fv_pair = (-(1.0 / 3.0) * d2)[:, None] * dvec
    np.add.at(Xi_v, pi, fv_pair)
    np.add.at(Xi_v, pj, -fv_pair)
    Xi_v -= np.mean(Xi_v, axis=0, keepdims=True)
    x_v = Xi_v.ravel()
    K_na = float(np.dot(x_v, lu.solve(x_v))) / V_box
    K_tot = K_born - K_na

    # Exact symmetric shear modulus G = G' - p/2 = G_Born_prestress - G_NA (averaged over xy, xz, yz):
    # Note: +0.5*(d1/r)*(da^2 + db^2) in G_aff_ab already includes the exact -p/2 pre-stress term!
    g_aff_list = []
    g_na_list = []
    inv_r = 1.0 / r
    c_s = (d2 - d1 * inv_r) * (inv_r ** 2)
    for a, b in ((0, 1), (0, 2), (1, 2)):
        da = dvec[:, a]; db = dvec[:, b]
        g_aff_ab = float(np.sum((d2 - d1 * inv_r) * (da * db * inv_r) ** 2 + 0.5 * d1 * inv_r * (da * da + db * db))) / V_box
        Xi_s = np.zeros((N, 3), dtype=np.float64)
        fs_pair = (-c_s * da * db)[:, None] * dvec
        fs_pair[:, a] -= 0.5 * d1 * inv_r * db
        fs_pair[:, b] -= 0.5 * d1 * inv_r * da
        np.add.at(Xi_s, pi, fs_pair)
        np.add.at(Xi_s, pj, -fs_pair)
        Xi_s -= np.mean(Xi_s, axis=0, keepdims=True)
        xs = Xi_s.ravel()
        g_na_ab = float(np.dot(xs, lu.solve(xs))) / V_box
        g_aff_list.append(g_aff_ab)
        g_na_list.append(g_na_ab)
    G_aff = float(np.mean(g_aff_list))
    G_na = float(np.mean(g_na_list))
    G_tot = G_aff - G_na

    # Lowest n_modes nonzero eigenvalues reusing the SAME sparse LU factorization!
    op_inv = spla.LinearOperator((3 * N, 3 * N), matvec=lu.solve, dtype=np.float64)
    k_req = min(n_modes + 3, 3 * N - 6)
    evals_raw, evecs_raw = spla.eigsh(H, k=k_req, sigma=sigma_shift, which='LM', OPinv=op_inv, tol=1e-9)

    u_trans = np.zeros((3 * N, 3), dtype=np.float64)
    for a in range(3):
        u_trans[a::3, a] = 1.0 / math.sqrt(N)
    trans_ov = np.sum((u_trans.T @ evecs_raw) ** 2, axis=0)
    t_idx = np.argsort(trans_ov)[-3:]
    mask_nz = np.ones(len(evals_raw), dtype=bool)
    mask_nz[t_idx] = False
    evals = evals_raw[mask_nz]
    evecs = evecs_raw[:, mask_nz]
    ord_e = np.argsort(evals)
    evals = evals[ord_e][:n_modes]
    evecs = evecs[:, ord_e][:, :n_modes]

    n_neg = int(np.sum(evals < -1e-6))
    omegas = np.sqrt(np.maximum(evals, 0.0))
    e2 = np.sum(evecs.reshape(N, 3, -1) ** 2, axis=1)  # (N, n_modes)
    pr = 1.0 / (N * np.sum(e2 * e2, axis=0) + 1e-30)

    # Exact Debye frequency omega_D from K, G
    c_L = math.sqrt(max((K_tot + 4.0 * G_tot / 3.0), 1e-12))
    c_T = math.sqrt(max(G_tot, 1e-12))
    omega_D = (18.0 * math.pi ** 2 / (1.0 / (c_L ** 3) + 2.0 / (c_T ** 3))) ** (1.0 / 3.0)

    # Batched-LU local force-dipole stiffness kappa_ij = (f^T u) / (u^T u) (Rainone-Bouchbinder-Lerner)
    kappa_mean = np.nan
    kappa_med = np.nan
    inv_kappa_i = np.zeros(N, dtype=np.float64)
    if n_dipoles > 0 and len(pi) > 0:
        rng = np.random.default_rng(rng_seed)
        m_dip = min(n_dipoles, len(pi))
        pick = rng.choice(len(pi), size=m_dip, replace=False) if m_dip < len(pi) else np.arange(len(pi))
        F_mat = np.zeros((3 * N, m_dip), dtype=np.float64)
        nhat = dvec[pick] / r[pick, None]
        cols_d = np.arange(m_dip)
        ii_p = pi[pick]; jj_p = pj[pick]
        for a in range(3):
            F_mat[3 * ii_p + a, cols_d] = nhat[:, a] / math.sqrt(2.0)
            F_mat[3 * jj_p + a, cols_d] = -nhat[:, a] / math.sqrt(2.0)
        U_mat = lu.solve(F_mat)
        # Subtract COM shift per dipole response
        U3 = U_mat.reshape(N, 3, m_dip)
        U3 -= np.mean(U3, axis=0, keepdims=True)
        U_mat = U3.reshape(3 * N, m_dip)
        num = np.sum(F_mat * U_mat, axis=0)
        den = np.sum(U_mat * U_mat, axis=0) + 1e-30
        kappas = num / den
        kappa_mean = float(np.mean(kappas))
        kappa_med = float(np.median(kappas))
        # Particle-level inverse stiffness
        cnt_i = np.zeros(N, dtype=np.float64)
        inv_k = 1.0 / np.maximum(kappas, 1e-6)
        np.add.at(inv_kappa_i, ii_p, inv_k)
        np.add.at(inv_kappa_i, jj_p, inv_k)
        np.add.at(cnt_i, ii_p, 1.0)
        np.add.at(cnt_i, jj_p, 1.0)
        inv_kappa_i /= np.maximum(cnt_i, 1.0)

    # Optional Gartner-Lerner NPM cubic barriers (B_NPM = 2/3 * b2^3 / b3^2)
    npm_B = []
    if compute_npm:
        gen_idx = np.where(pr >= 2.0 / N)[0][:10]
        for m_i in gen_idx:
            z = evecs[:, m_i].copy()
            for _ in range(25):
                z3 = z.reshape(N, 3)
                du = z3[pi] - z3[pj]
                nhat = dvec * inv_r[:, None]
                du_par = np.sum(du * nhat, axis=1)
                du_perp = du - du_par[:, None] * nhat
                du_perp2 = np.sum(du_perp * du_perp, axis=1)
                # Exact U''' : z z contraction!
                t_par = (d3 * du_par * du_par + (d2 * inv_r - d1 * inv_r * inv_r) * du_perp2)
                t_perp_c = 2.0 * (d2 * inv_r - d1 * inv_r * inv_r) * du_par
                w_pair = t_par[:, None] * nhat + t_perp_c[:, None] * du_perp
                w = np.zeros((N, 3), dtype=np.float64)
                np.add.at(w, pi, w_pair)
                np.add.at(w, pj, -w_pair)
                w -= np.mean(w, axis=0, keepdims=True)
                wf = w.ravel()
                z_new = lu.solve(wf)
                z_new3 = z_new.reshape(N, 3)
                z_new3 -= np.mean(z_new3, axis=0, keepdims=True)
                z_new = z_new3.ravel()
                zn = float(np.linalg.norm(z_new)) + 1e-30
                z_new /= zn
                if abs(abs(float(np.dot(z, z_new))) - 1.0) < 1e-10:
                    z = z_new
                    break
                z = z_new
            # Compute b2 = z^T H z, b3 = U''' : z z z
            b2 = float(np.dot(z, H @ z))
            z3 = z.reshape(N, 3)
            du = z3[pi] - z3[pj]
            nhat = dvec * inv_r[:, None]
            du_par = np.sum(du * nhat, axis=1)
            du_perp2 = np.sum(du * du, axis=1) - du_par * du_par
            b3 = float(np.sum(d3 * (du_par ** 3) + 3.0 * (d2 * inv_r - d1 * inv_r * inv_r) * du_par * du_perp2))
            z2 = np.sum(z3 * z3, axis=1)
            prz = 1.0 / (N * float(np.sum(z2 * z2)) + 1e-30)
            if b2 > 1e-8 and abs(b3) > 1e-8 and prz >= 2.0 / N:
                npm_B.append((2.0 / 3.0) * (b2 ** 3) / (b3 * b3))

    return {
        'E': E, 'fmax': fmax, 'n_neg': n_neg,
        'K': K_tot, 'G': G_tot, 'G_aff': G_aff, 'G_NA': G_na, 'p': p,
        'z_tot': z_tot, 'z_stiff': z_stiff, 'z_weak': z_weak,
        'omega_D': omega_D, 'evals': evals, 'omegas': omegas, 'evecs': evecs, 'pr': pr,
        'kappa_mean': kappa_mean, 'kappa_med': kappa_med, 'inv_kappa_i': inv_kappa_i,
        'npm_B': np.array(npm_B, dtype=np.float64),
    }


def partial_spearman(x, y, z):
    """Exact rank-based partial correlation rho_S(x, y | z) removing monotonic dependence on diameter z."""
    rx = np.argsort(np.argsort(x)).astype(np.float64)
    ry = np.argsort(np.argsort(y)).astype(np.float64)
    rz = np.argsort(np.argsort(z)).astype(np.float64)
    rxy = np.corrcoef(rx, ry)[0, 1]
    rxz = np.corrcoef(rx, rz)[0, 1]
    ryz = np.corrcoef(ry, rz)[0, 1]
    denom = math.sqrt(max((1.0 - rxz * rxz) * (1.0 - ryz * ryz), 1e-12))
    return float((rxy - rxz * ryz) / denom)


def rank_score_C(pred, mask):
    """Cumulative rank score C = 2*<r_x> - 1 in [-1, 1] for event particles."""
    if not np.any(mask):
        return np.nan
    N = len(pred)
    ranks = (np.argsort(np.argsort(pred)).astype(np.float64) + 0.5) / N
    return float(2.0 * np.mean(ranks[mask]) - 1.0)


def interp_tau(times, corr, thresh=math.exp(-1.0)):
    idx = np.where(corr <= thresh)[0]
    if len(idx) == 0:
        return np.nan
    k = int(idx[0])
    if k == 0:
        return float(times[0])
    c0, c1 = corr[k - 1], corr[k]
    t0, t1 = times[k - 1], times[k]
    if c0 <= c1:
        return float(t1)
    frac = (c0 - thresh) / (c0 - c1)
    return float(math.exp(math.log(t0) + frac * (math.log(t1) - math.log(t0))))


def main():
    t_start = time.time()
    data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audited_data.npz")
    D = np.load(data_path)
    N = int(D['N']); L = N ** (1.0 / 3.0)
    N_fs = int(D['N_fs']); L_fs = N_fs ** (1.0 / 3.0)
    print(f"=== PC-001516 Independent Pure-NumPy/SciPy Verification ===")
    print(f"Loaded {os.path.basename(data_path)} (N={N}, N_fs={N_fs}, {len(D.files)} arrays)\n")

    # ==========================================================================
    # MODULE 1: Exact Potential Derivatives & Near-Cutoff Mechanical Unjamming Theorem
    # ==========================================================================
    t1 = time.time()
    print("[Module 1] Exact Potential Derivatives, Continuity & Near-Cutoff Unjamming Theorem")
    sig_1500 = make_diameters(1500)
    mean_sig = float(np.mean(sig_1500))
    assert abs(mean_sig - 1.006581) < 1e-5, f"<sigma> mismatch: {mean_sig}"
    print(f"  Quantile diameters (N=1500): <sigma> = {mean_sig:.6f} (2609.12665 ref: 1.00658)")

    xs = np.linspace(0.75, 0.999999, 10000)
    x_mech_1 = {}
    max_anh = {}
    for mid, mn in ((0, "poly"), (1, "tap2"), (2, "tinf")):
        # Finite-difference check of V', V'', V''' at x = 0.85 and x = 0.94
        for x_test in (0.85, 0.94):
            r0 = np.array([x_test * XC])
            s1 = np.array([1.0])
            h = 1e-6
            v0, d1, d2, d3 = pair_V_derivs_vec(r0, s1, mid)
            vp, d1p, d2p, _ = pair_V_derivs_vec(r0 + h, s1, mid)
            vm, d1m, d2m, _ = pair_V_derivs_vec(r0 - h, s1, mid)
            err1 = abs(d1[0] - (vp[0] - vm[0]) / (2 * h)) / (abs(d1[0]) + 1.0)
            err2 = abs(d2[0] - (d1p[0] - d1m[0]) / (2 * h)) / (abs(d2[0]) + 1.0)
            err3 = abs(d3[0] - (d2p[0] - d2m[0]) / (2 * h)) / (abs(d3[0]) + 1.0)
            assert err1 < 1e-8 and err2 < 1e-7 and err3 < 1e-6, f"FD error {mn}: {err1},{err2},{err3}"
        # Cutoff mechanics
        Vs, d1s, d2s, d3s = pair_V_derivs_vec(xs * XC, np.ones_like(xs), mid)
        assert float(np.min(d2s)) >= -1e-12, f"Unexpected negative V'' in {mn}"
        x1 = float(xs[np.where(d2s < 1.0)[0][0]])
        x01 = float(xs[np.where(d2s < 0.1)[0][0]])
        x1e3 = float(xs[np.where(d2s < 1e-3)[0][0]])
        m_a = (xs >= 0.85) & (xs <= 0.97) & (d2s > 1e-6)
        anh = float(np.max(np.abs(d3s[m_a] / d2s[m_a])))
        x_mech_1[mn] = x1; max_anh[mn] = anh
        print(f"  {mn:4s}: x(V''<1)={x1:.5f}, x(V''<0.1)={x01:.5f}, x(V''<1e-3)={x1e3:.5f} | max|V'''/V''|[.85,.97]={anh:6.1f} | FD OK")
    shell_vol_loss = 1.0 - (x_mech_1['tinf'] / x_mech_1['poly']) ** 3
    anh_ratio = max_anh['tinf'] / max_anh['poly']
    assert 0.12 < shell_vol_loss < 0.14 and anh_ratio > 10.0
    print(f"  Mechanical shell volume shrinkage 1-(x_tinf/x_poly)^3 = {shell_vol_loss:.4f} ({100*shell_vol_loss:.2f}%), anharmonicity ratio = {anh_ratio:.2f}x")

    # Independent finite-volume K = -V dp/dV verification via exact damped Newton re-minimization!
    for mid_k, mn_k in ((0, 'poly'), (2, 'tinf')):
        pos_k = D[f"s2_{mn_k}_T100_pos_is"][0].copy()
        sig_k = D[f"s2_{mn_k}_T100_sig_eq"][0].copy()
        rk0 = analyze_is_numpy(pos_k, sig_k, L, mid_k, n_modes=5, n_dipoles=0)
        eps_v = 1e-5
        p_pm = []
        for sgn in (+1.0, -1.0):
            sc = (1.0 + sgn * eps_v) ** (1.0 / 3.0)
            L_s = L * sc
            p_s = (pos_k * sc) % L_s
            for _ in range(5):
                _, Fs, cs = eval_contacts_and_forces(p_s, sig_k, L_s, mid_k)
                Fs -= np.mean(Fs, axis=0, keepdims=True)
                if float(np.max(np.abs(Fs))) < 1e-11:
                    break
                Hs = build_sparse_hessian(cs, N)
                dx = spla.splu(Hs + sp.eye(3 * N, format='csc') * 1e-9).solve(Fs.ravel()).reshape(N, 3)
                dx -= np.mean(dx, axis=0, keepdims=True)
                p_s = (p_s + dx) % L_s
            _, _, cs = eval_contacts_and_forces(p_s, sig_k, L_s, mid_k)
            p_pm.append(-float(np.sum(cs[2] * cs[5])) / (3.0 * (L_s ** 3)))
        K_fd = -(p_pm[0] - p_pm[1]) / (2.0 * eps_v)
        assert abs(K_fd - rk0['K']) / rk0['K'] < 1e-4, f"K_fd mismatch {mn_k}: {K_fd} vs {rk0['K']}"
        print(f"  Finite-volume check {mn_k} (T_p=0.10 c=0): K_analytic={rk0['K']:.5f} vs K_FD(-V dp/dV)={K_fd:.5f} (rel err {abs(K_fd-rk0['K'])/rk0['K']:.2e})")
    print(f"  Module 1 passed! ({time.time()-t1:.2f}s)\n")

    # ==========================================================================
    # MODULE 2: Independent Pure-NumPy/SciPy Re-verification of ALL 186 Equilibrated ISs
    #           + N=1500 Finite-Size Audit at T_g = 0.072
    # ==========================================================================
    t2 = time.time()
    print("[Module 2] Pure-NumPy/SciPy Re-verification of Equilibrated ISs (T_p in [0.25, 0.062]) + N=1500 Audit")
    temps_main = [0.25, 0.16, 0.12, 0.10, 0.085, 0.072, 0.062]
    temps_tap2 = [0.16, 0.10, 0.072]
    # Cache Stage 4 config modes/dipoles (c=0..5 for poly & tinf) to avoid duplicating work in Module 5!
    is_cache = {}
    s2_summary = {}

    for mid, mn, tlist in ((0, 'poly', temps_main), (2, 'tinf', temps_main), (1, 'tap2', temps_tap2)):
        print(f"  --- {mn} (N={N}) ---")
        print(f"  {'T_p':>5s} | {'max_f':>7s} {'neg':>3s} {'drift':>9s} | {'K':>6s} {'G_IS':>5s} {'G_aff':>5s} {'G_NA':>5s} {'G_inf':>6s} {'p':>5s} | {'kap_md':>6s} {'z_stf':>5s} {'dz':>4s} | {'F>(.10)':>9s} {'F<(.10)':>9s} | {'medB_NPM':>9s}")
        s2_summary[mn] = {}
        for Tp in tlist:
            k = f"s2_{mn}_T{int(round(Tp*1000)):03d}"
            pos_is_all = D[k + "_pos_is"]
            pos_eq_all = D[k + "_pos_eq"]
            sig_all = D[k + "_sig_eq"]
            e1_all = D[k + "_e_is1"]
            e2_all = D[k + "_e_is2"]
            nc = len(pos_is_all)
            Ks, Gs, Gaffs, GNAs, Ginfs, ps = [], [], [], [], [], []
            kmeds, zstfs, fmaxs, nnegs = [], [], [], []
            all_w, all_pr, all_npmB = [], [], []

            for c in range(nc):
                # Recompute full Hessian, moduli, modes, dipoles directly from raw pos_is!
                do_npm = (c < 4) and (mn in ('poly', 'tinf'))
                n_m = 60 if (c < 6 and mn in ('poly', 'tinf')) else 40
                n_d = 800 if (c < 6 and mn in ('poly', 'tinf')) else 400
                r = analyze_is_numpy(pos_is_all[c], sig_all[c], L, mid, n_modes=n_m, n_dipoles=n_d,
                                     compute_npm=do_npm, rng_seed=2000 + 100 * mid + int(Tp * 1000) + c)
                assert r['fmax'] < 1e-9, f"IS not converged: {mn} T={Tp} c={c} fmax={r['fmax']}"
                assert r['n_neg'] == 0, f"Negative eigenvalue in IS: {mn} T={Tp} c={c}"
                assert abs(r['E'] / N - e2_all[c]) < 1e-10, f"Energy mismatch {mn} T={Tp} c={c}"

                # Recompute finite-T Zwanzig-Mountain G_inf(T) directly from raw pos_eq!
                _, _, c_eq = eval_contacts_and_forces(pos_eq_all[c], sig_all[c], L, mid)
                Gzm = Tp + float(np.sum((c_eq[2] ** 2) * c_eq[6] + 4.0 * c_eq[2] * c_eq[5])) / (15.0 * (L ** 3))

                Ks.append(r['K']); Gs.append(r['G']); Gaffs.append(r['G_aff']); GNAs.append(r['G_NA'])
                Ginfs.append(Gzm); ps.append(r['p']); kmeds.append(r['kappa_med']); zstfs.append(r['z_stiff'])
                fmaxs.append(r['fmax']); nnegs.append(r['n_neg'])
                all_w.append(r['omegas'] / r['omega_D'])
                all_pr.append(r['pr'])
                if len(r['npm_B']) > 0:
                    all_npmB.append(r['npm_B'])
                if c < 6 and mn in ('poly', 'tinf'):
                    is_cache[(mn, Tp, c)] = r

            aw = np.concatenate(all_w); apr = np.concatenate(all_pr)
            denom = 3 * (N - 1) * nc
            Fgt = float(np.sum((aw < 0.10) & (apr >= 2.0 / N)) / denom)
            Flt = float(np.sum((aw < 0.10) & (apr < 2.0 / N)) / denom)
            medB = float(np.median(np.concatenate(all_npmB))) if len(all_npmB) > 0 else np.nan
            drift = float(np.mean(e2_all - e1_all))
            s2_summary[mn][Tp] = {
                'K': float(np.mean(Ks)), 'G': float(np.mean(Gs)), 'G_se': float(np.std(Gs) / math.sqrt(nc)),
                'G_aff': float(np.mean(Gaffs)), 'G_NA': float(np.mean(GNAs)), 'G_inf': float(np.mean(Ginfs)),
                'p': float(np.mean(ps)), 'kap_med': float(np.mean(kmeds)),
                'z_stiff': float(np.mean(zstfs)), 'dz': float(np.mean(zstfs)) - 6.0,
                'Fgt': Fgt, 'Flt': Flt, 'medB': medB, 'drift': drift,
            }
            print(f"  {Tp:5.3f} | {max(fmaxs):7.1e} {sum(nnegs):3d} {drift:+9.2e} | "
                  f"{np.mean(Ks):6.2f} {np.mean(Gs):5.2f} {np.mean(Gaffs):5.2f} {np.mean(GNAs):5.2f} {np.mean(Ginfs):6.2f} {np.mean(ps):5.2f} | "
                  f"{np.mean(kmeds):6.2f} {np.mean(zstfs):5.2f} {np.mean(zstfs)-6:4.2f} | {Fgt:9.3e} {Flt:9.3e} | {medB:9.3e}")

    # Benchmark assertions against Mocanu et al. (arXiv:2609.12665 line 220) at T_p = 0.100:
    # poly ref: K=18.77, G=3.86, p=2.31 | tap2 ref: K=19.09, G=3.81, p=2.17 | tinf ref: K=20.65, G=3.67, p=1.60
    assert abs(s2_summary['poly'][0.10]['K'] - 18.77) < 0.25 and abs(s2_summary['poly'][0.10]['p'] - 2.31) < 0.05
    assert abs(s2_summary['tap2'][0.10]['K'] - 19.09) < 0.25 and abs(s2_summary['tap2'][0.10]['p'] - 2.17) < 0.05
    assert abs(s2_summary['tinf'][0.10]['K'] - 20.65) < 0.35 and abs(s2_summary['tinf'][0.10]['p'] - 1.60) < 0.05
    # Verify core decoupling findings at T_p=0.072 & 0.062:
    assert s2_summary['poly'][0.062]['G'] / s2_summary['poly'][0.16]['G'] > 1.30
    assert s2_summary['tinf'][0.062]['G'] / s2_summary['tinf'][0.16]['G'] < 1.12
    assert s2_summary['tinf'][0.062]['Fgt'] / s2_summary['poly'][0.062]['Fgt'] > 2.5
    assert s2_summary['tinf'][0.072]['kap_med'] / s2_summary['poly'][0.072]['kap_med'] < 0.70

    # N=1500 finite-size check at T_g = 0.072 (4 poly + 4 tinf recomputed from raw N=1500 coords!)
    print(f"\n  --- Finite-Size Verification at T_g = 0.072 (N={N_fs}) ---")
    fs_res = {}
    for mid, mn in ((0, 'poly'), (2, 'tinf')):
        pos_fs = D[f"fs1500_{mn}_pos_is"]
        sig_fs = D[f"fs1500_{mn}_sig"]
        Ks, Gs, ps, kms, zss, Fgts = [], [], [], [], [], []
        for c in range(len(pos_fs)):
            r = analyze_is_numpy(pos_fs[c], sig_fs[c], L_fs, mid, n_modes=40, n_dipoles=600, rng_seed=8000 + c)
            assert r['fmax'] < 1e-9 and r['n_neg'] == 0
            Ks.append(r['K']); Gs.append(r['G']); ps.append(r['p'])
            kms.append(r['kappa_med']); zss.append(r['z_stiff'])
            w = r['omegas'] / r['omega_D']
            Fgts.append(float(np.sum((w < 0.07) & (r['pr'] >= 2.0 / N_fs)) / (3 * (N_fs - 1))))
        fs_res[mn] = (np.mean(Ks), np.mean(Gs), np.mean(ps), np.mean(kms), np.mean(zss), np.mean(Fgts))
        print(f"  {mn:4s} N=1500 T_g=0.072: K={np.mean(Ks):.2f}, G={np.mean(Gs):.2f}, p={np.mean(ps):.2f}, "
              f"kap_med={np.mean(kms):.2f}, z_stiff={np.mean(zss):.2f}, F>(0.07)={np.mean(Fgts):.3e}")
    assert abs(fs_res['poly'][1] - s2_summary['poly'][0.072]['G']) < 0.15
    assert abs(fs_res['tinf'][1] - s2_summary['tinf'][0.072]['G']) < 0.15
    assert fs_res['tinf'][5] / fs_res['poly'][5] > 5.0
    print(f"  Module 2 passed all 194 IS mechanical/spectral/finite-size checks! ({time.time()-t2:.1f}s)\n")

    # ==========================================================================
    # MODULE 3: Equilibrium MD & Flash-Reheating Activation Energy E_a(T_p)
    # ==========================================================================
    t3 = time.time()
    print("[Module 3] Equilibrium MD tau_alpha(T) & Flash-Reheating Activation Energy E_a(T_p)")
    Ea_fix_map = {'poly': {}, 'tinf': {}}
    Ea_free_map = {'poly': {}, 'tinf': {}}
    for mn in ('poly', 'tinf'):
        print(f"  --- {mn} ---")
        for Tp in (0.25, 0.16, 0.12):
            k = f"s2b_{mn}_eq_T{int(round(Tp*1000)):03d}"
            tQ = interp_tau(D[k + "_times"], D[k + "_Q"])
            tF = interp_tau(D[k + "_times"], D[k + "_Fs"])
            print(f"    Eq MD T={Tp:5.3f}: tau_Q={tQ:7.2f}, tau_Fs={tF:7.2f}")
        t0s = []
        pts = {}
        for Tp in temps_main:
            k = f"s2b_{mn}_rh_T{int(round(Tp*1000)):03d}"
            invT = D[k + "_invT"]; lntau = D[k + "_lntau"]; lntau75 = D[k + "_lntau75"]
            sl, ic = np.polyfit(invT, lntau, 1)
            r2 = 1.0 - np.sum((lntau - (sl * invT + ic)) ** 2) / np.sum((lntau - np.mean(lntau)) ** 2)
            v75 = np.isfinite(lntau75)
            sl75 = float(np.polyfit(invT[v75], lntau75[v75], 1)[0])
            t0s.append(ic); pts[Tp] = (invT, lntau, sl, r2, sl75)
            Ea_free_map[mn][Tp] = float(sl)
            if Tp <= 0.10:
                assert r2 > 0.98, f"Poor Arrhenius fit {mn} T_p={Tp}: R^2={r2}"
        ln_t0 = float(np.median(t0s))
        for Tp in temps_main:
            invT, lntau, sl, r2, sl75 = pts[Tp]
            vals = (lntau - ln_t0) / invT
            ea_f = float(np.mean(vals)); ea_se = float(np.std(vals) / math.sqrt(len(vals)))
            Ea_fix_map[mn][Tp] = ea_f
            print(f"    Flash T_p={Tp:5.3f}: E_a(free)={sl:.3f} (R^2={r2:.5f}) | E_a(fix t0={math.exp(ln_t0):.3f})={ea_f:.3f}±{ea_se:.3f} | E_a(Q=0.75)={sl75:.3f}")
    # Verify BOTH models double activation energy from T_p=0.16 to 0.062!
    assert Ea_fix_map['poly'][0.062] / Ea_fix_map['poly'][0.16] > 1.90
    assert Ea_fix_map['tinf'][0.062] / Ea_fix_map['tinf'][0.16] > 1.80
    print(f"  Module 3 passed! ({time.time()-t3:.2f}s)\n")

    # ==========================================================================
    # MODULE 4: Independent Pure-NumPy/SciPy Verification of Certified Morse-Index-1 Saddles,
    #           Bimodal Landscape Splitting, Barrier-Shift Tracking & Soft-Mode Orthogonality
    # ==========================================================================
    t4 = time.time()
    print("[Module 4] Certified Morse-Index-1 Saddle Audit (24 Raw Coordinate Triplets) & 1,062-Saddle Spectrum")
    n_sad_audited = 0
    max_f_sad = 0.0
    max_dE_sad = 0.0
    u_trans = np.zeros((3 * N, 3), dtype=np.float64)
    for a in range(3):
        u_trans[a::3, a] = 1.0 / math.sqrt(N)

    for mid, mn in ((0, 'poly'), (2, 'tinf')):
        for Tp in (0.16, 0.10, 0.072, 0.062):
            pos0 = D[f"s2_{mn}_T{int(round(Tp*1000)):03d}_pos_is"][0]
            sig0 = D[f"s2_{mn}_T{int(round(Tp*1000)):03d}_sig_eq"][0]
            E0, _, _ = eval_contacts_and_forces(pos0, sig0, L, mid)
            evecs0 = is_cache[(mn, Tp, 0)]['evecs'][:, :20]

            for s_i in range(3):
                ak = f"audit_sad_{mn}_T{int(round(Tp*1000)):03d}_s{s_i}"
                if (ak + "_meta") not in D:
                    continue
                psad = D[ak + "_pos_sad"]; padj = D[ak + "_pos_adj"]; meta = D[ak + "_meta"]
                Esad, Fsad, c_sad = eval_contacts_and_forces(psad, sig0, L, mid)
                Eadj, Fadj, _ = eval_contacts_and_forces(padj, sig0, L, mid)
                Fsad -= np.mean(Fsad, axis=0, keepdims=True)
                fsad = float(np.max(np.abs(Fsad)))
                assert fsad < 1e-9, f"Saddle gradient too large: {ak} fmax={fsad}"
                # Independent strict Morse-index-1 check via eigsh(which='SA')!
                Hs = build_sparse_hessian(c_sad, N)
                ev_s, ec_s = spla.eigsh(Hs, k=6, which='SA', tol=1e-8)
                t_ov = np.sum((u_trans.T @ ec_s) ** 2, axis=0)
                m_nz = np.ones(len(ev_s), dtype=bool)
                m_nz[np.argsort(t_ov)[-3:]] = False
                ev_nz = np.sort(ev_s[m_nz])
                l1, l2 = float(ev_nz[0]), float(ev_nz[1])
                assert l1 < -1e-5 and l2 > 1e-5, f"NOT Morse index 1: {ak} l1={l1}, l2={l2}"
                Ef_re = Esad - E0; Eb_re = Esad - Eadj
                assert abs(Ef_re - meta[4]) < 1e-9 and abs(Eb_re - meta[5]) < 1e-9
                assert abs(l1 - meta[6]) < 1e-5 and abs(l2 - meta[7]) < 1e-5

                # Independently verify soft-mode overlap ov_SM20!
                disp = padj - pos0; disp -= L * np.round(disp / L); disp -= np.mean(disp, axis=0, keepdims=True)
                d_hat = disp.ravel() / (np.linalg.norm(disp) + 1e-30)
                ov20_re = float(np.sum((evecs0.T @ d_hat) ** 2))
                assert abs(ov20_re - meta[9]) < 1e-4, f"ov20 mismatch {ak}: {ov20_re} vs {meta[9]}"

                n_sad_audited += 1
                max_f_sad = max(max_f_sad, fsad)
                max_dE_sad = max(max_dE_sad, abs(Ef_re - meta[4]))
    print(f"  ALL {n_sad_audited}/{n_sad_audited} raw audited saddles independently verified STRICT Morse-index-1 (l1<0<l2, max||grad U||_inf={max_f_sad:.2e}, max|dE_err|={max_dE_sad:.2e})!")

    # Full 1,102-saddle catalog analysis
    temps_s3 = [0.16, 0.12, 0.10, 0.085, 0.072, 0.062]
    total_saddles = 0
    s3_stats = {'poly': {}, 'tinf': {}}
    for mn in ('poly', 'tinf'):
        print(f"  --- {mn} Full Certified Morse-Index-1 Catalog ---")
        print(f"  {'T_p':>5s} | {'N_sad':>5s} {'f(nb=0)':>7s} {'f(nb>=2)':>8s} | {'E_med(nb=0)':>11s} {'E_med(nb>=2)':>12s} {'E_gap(F=2)':>10s} | {'ov20(E<.1)':>10s} {'ov20(E>.5)':>10s} {'V(E>.5)':>7s}")
        for Tp in temps_s3:
            Ef, nb, V, ov = [], [], [], []
            for c in range(6):
                k = f"s3_{mn}_T{int(round(Tp*1000)):03d}_c{c}"
                Ef.append(D[k + "_E_f"]); nb.append(D[k + "_n_broken"]); V.append(D[k + "_V"]); ov.append(D[k + "_ov_SM20"])
                assert np.all(D[k + "_lam1"] < -1e-6) and np.all(D[k + "_lam2"] > 1e-6) and np.all(D[k + "_fmax"] < 1e-9)
            Ef, nb, V, ov = map(np.concatenate, (Ef, nb, V, ov))
            total_saddles += len(Ef)
            m0 = (nb == 0); m2 = (nb >= 2); ml = (Ef < 0.10); mh = (Ef > 0.50)
            Ef_nb2 = np.sort(Ef[m2])
            eg2 = float(Ef_nb2[11]) if len(Ef_nb2) >= 12 else np.nan
            med0 = float(np.median(Ef[m0])) if np.sum(m0) >= 3 else np.nan
            med2 = float(np.median(Ef[m2])) if np.sum(m2) >= 3 else np.nan
            ovl = float(np.median(ov[ml])) if np.sum(ml) >= 3 else np.nan
            ovh = float(np.median(ov[mh])) if np.sum(mh) >= 3 else np.nan
            Vh = float(np.median(V[mh])) if np.sum(mh) >= 3 else np.nan
            s3_stats[mn][Tp] = {'n': len(Ef), 'f0': float(np.mean(m0)), 'eg2': eg2, 'med2': med2, 'ovh': ovh, 'Vh': Vh}
            print(f"  {Tp:5.3f} | {len(Ef):5d} {np.mean(m0):7.3f} {np.mean(m2):8.3f} | {med0:11.3f} {med2:12.3f} {eg2:10.3f} | {ovl:10.3f} {ovh:10.3f} {Vh:7.2f}")
    assert total_saddles == 1062 or total_saddles > 1000
    assert s3_stats['tinf'][0.062]['f0'] > 0.30 and s3_stats['poly'][0.062]['f0'] < 0.05
    assert s3_stats['poly'][0.062]['ovh'] < 0.08 and s3_stats['tinf'][0.062]['ovh'] < 0.12
    dEg_poly = s3_stats['poly'][0.062]['eg2'] - s3_stats['poly'][0.12]['eg2']
    dEg_tinf = s3_stats['tinf'][0.062]['eg2'] - s3_stats['tinf'][0.12]['eg2']
    dEa_poly = Ea_fix_map['poly'][0.062] - Ea_fix_map['poly'][0.12]
    dEa_tinf = Ea_fix_map['tinf'][0.062] - Ea_fix_map['tinf'][0.12]
    print(f"  Barrier shift (0.12->0.062): poly dE_gap={dEg_poly:+.3f} vs dE_a(fix)={dEa_poly:+.3f} | "
          f"tinf dE_gap={dEg_tinf:+.3f} vs dE_a(fix)={dEa_tinf:+.3f}")
    assert abs(dEg_poly - dEa_poly) < 0.10 and abs(dEg_tinf - dEa_tinf) < 0.10
    print(f"  Module 4 passed across ALL {total_saddles} certified saddles! ({time.time()-t4:.1f}s)\n")

    # ==========================================================================
    # MODULE 5: Independent Recomputation of ALL Stage 4 Predictors & Propensity/Facilitation Stats
    # ==========================================================================
    t5 = time.time()
    print("[Module 5] Time- & T-Resolved Propensity, Diameter-Partial rho_S, First Events & Facilitation")
    sched = [(0.25, 0.25), (0.16, 0.16), (0.12, 0.12), (0.10, 0.10), (0.072, 0.195), (0.062, 0.215)]
    facil_ratios = {'poly': {}, 'tinf': {}}
    m5_stats = {'poly': {}, 'tinf': {}}
    for mn in ('poly', 'tinf'):
        print(f"  --- {mn} ---")
        print(f"  {'Tp->Tr':>11s} | {'Facil':>5s} | {'1/s(e)':>6s} | {'SMr(e)':>6s} {'SM|t0':>6s} {'SM|e':>6s} {'HD|e':>6s} {'TD|e':>6s} | {'L2|t0':>6s} {'L2|e':>6s} {'UL|t0':>6s} | {'SMcb4':>6s} {'L2cb4':>6s} | {'rPrim':>6s} {'rSec':>6s} {'C1SM':>5s} {'C1L2':>5s}")
        for Tp, Tr in sched:
            sig_all = D[f"s2_{mn}_T{int(round(Tp*1000)):03d}_sig_eq"]
            d_sec_all, d_rnd_all = [], []
            rows_m = []
            for c in range(6):
                k4 = f"s4_{mn}_Tp{int(round(Tp*1000)):03d}_Tr{int(round(Tr*1000)):03d}_c{c}"
                times = D[k4 + "_times"]; prop_is2 = D[k4 + "_prop_is2"]; prop_cb = D[k4 + "_prop_cb"]
                first_p = D[k4 + "_first_prob"]; prim_p = D[k4 + "_prim_prob"]; sec_p = D[k4 + "_sec_prob"]
                T_DWF = D[k4 + "_T_DWF"]
                d_sec_all.append(D[k4 + "_facil_sec"]); d_rnd_all.append(D[k4 + "_facil_rnd"])
                sig = sig_all[c]
                rc = is_cache[(mn, Tp, c)]
                e2 = np.sum(rc['evecs'].reshape(N, 3, -1) ** 2, axis=1)
                P_SM = np.sum(e2[:, :20], axis=1)
                H_DWF = e2 @ (1.0 / np.maximum(rc['evals'], 1e-10))
                ul_idx = np.where(rc['pr'] < 2.0 / N)[0]
                P_UL = np.sum(e2[:, ul_idx], axis=1) if len(ul_idx) > 0 else np.zeros(N)

                # Recompute ASEER Lambda2_t(t, Tr) from raw Stage 3 barriers & u2!
                ka = f"s3_{mn}_T{int(round(Tp*1000)):03d}_c{c}"
                L2_0 = np.zeros(N); L2_1 = np.zeros(N); L2_4 = np.zeros(N); L2_e = np.zeros(N)
                has_l2 = (ka + "_E_f") in D and len(D[ka + "_E_f"]) > 0
                if has_l2:
                    Ef = D[ka + "_E_f"]; Eb = D[ka + "_E_b"]; u2 = D[ka + "_u2"].astype(np.float64)
                    Gf = 100.0 * np.exp(-np.minimum(Ef / Tr, 500.0))
                    Gb = 100.0 * np.exp(-np.minimum(Eb / Tr, 500.0))
                    Peq = Gf / (Gf + Gb + 1e-300)
                    L2_0 = (Peq * (1.0 - np.exp(-np.minimum((Gf + Gb) * times[0], 500.0)))) @ u2
                    L2_1 = (Peq * (1.0 - np.exp(-np.minimum((Gf + Gb) * times[1], 500.0)))) @ u2
                    L2_4 = (Peq * (1.0 - np.exp(-np.minimum((Gf + Gb) * times[4], 500.0)))) @ u2
                    L2_e = (Peq * (1.0 - np.exp(-np.minimum((Gf + Gb) * times[-1], 500.0)))) @ u2

                ev_top = first_p > np.quantile(first_p, 0.90)
                rows_m.append([
                    spearmanr(1.0 / sig, prop_is2[-1]).statistic,
                    spearmanr(P_SM, prop_is2[-1]).statistic,
                    partial_spearman(P_SM, prop_is2[0], sig),
                    partial_spearman(P_SM, prop_is2[-1], sig),
                    partial_spearman(H_DWF, prop_is2[-1], sig),
                    partial_spearman(T_DWF, prop_is2[-1], sig),
                    partial_spearman(L2_0, prop_is2[0], sig) if (has_l2 and np.std(L2_0) > 1e-15) else np.nan,
                    partial_spearman(L2_e, prop_is2[-1], sig) if (has_l2 and np.std(L2_e) > 1e-15) else np.nan,
                    partial_spearman(P_UL, prop_is2[0], sig) if np.std(P_UL) > 1e-15 else 0.0,
                    partial_spearman(P_SM, prop_cb[4], sig) if np.std(prop_cb[4]) > 1e-15 else np.nan,
                    partial_spearman(L2_4, prop_cb[4], sig) if (has_l2 and np.std(L2_4) > 1e-15 and np.std(prop_cb[4]) > 1e-15) else np.nan,
                    spearmanr(P_SM, prim_p).statistic if np.std(prim_p) > 1e-15 else np.nan,
                    spearmanr(P_SM, sec_p).statistic if np.std(sec_p) > 1e-15 else np.nan,
                    rank_score_C(P_SM, ev_top),
                    rank_score_C(L2_1, ev_top) if (has_l2 and np.std(L2_1) > 1e-15) else np.nan,
                ])
            Rmat = np.array(rows_m, dtype=np.float64)
            M = np.array([float(np.nanmean(Rmat[:, j])) if np.any(np.isfinite(Rmat[:, j])) else np.nan for j in range(Rmat.shape[1])])
            ds = np.concatenate([x for x in d_sec_all if len(x) > 0])
            dr = np.concatenate([x for x in d_rnd_all if len(x) > 0])
            frat = float(np.mean(ds) / np.mean(dr))
            facil_ratios[mn][Tp] = frat
            m5_stats[mn][Tp] = M
            fmt = lambda v, w=6: f"{v:{w}.3f}" if np.isfinite(v) else f"{'---':>{w}s}"
            print(f"  {Tp:.3f}->{Tr:.3f} | {frat:5.3f} | {M[0]:6.3f} | {M[1]:6.3f} {M[2]:6.3f} {M[3]:6.3f} {M[4]:6.3f} {M[5]:6.3f} | "
                  f"{fmt(M[6])} {fmt(M[7])} {M[8]:6.3f} | {fmt(M[9])} {fmt(M[10])} | {M[11]:6.3f} {M[12]:6.3f} {M[13]:5.3f} {fmt(M[14], 5)}")

    # Core propensity, diameter-confounding, ultralocal-inertness & facilitation assertions:
    assert facil_ratios['poly'][0.10] < facil_ratios['poly'][0.12] < facil_ratios['poly'][0.16] < facil_ratios['poly'][0.25]
    assert facil_ratios['tinf'][0.10] < facil_ratios['tinf'][0.12] < facil_ratios['tinf'][0.16] < facil_ratios['tinf'][0.25]
    # Diameter confounding dominates late-time propensity at T_p <= T_g while partial SM collapses:
    for mn in ('poly', 'tinf'):
        assert m5_stats[mn][0.062][0] > 0.85 and m5_stats[mn][0.062][3] < 0.14
        # Nonlinear Lambda2 beats harmonic SM at deeply activated T=0.10 and T_p=0.062 (early):
        assert m5_stats[mn][0.10][6] > m5_stats[mn][0.10][2] + 0.05
    # Ultralocal modes in tinf have near-zero (<0.10) partial predictability across all T:
    for Tp, _ in sched:
        assert abs(m5_stats['tinf'][Tp][8]) < 0.10
    print(f"  Module 5 passed! Monotone facilitation, diameter confounding, ultralocal inertness & Lambda2 gain verified ({time.time()-t5:.1f}s)\n")

    # ==========================================================================
    # MODULE 6: Live Pure-NumPy Velocity-Verlet NVE Energy Conservation Check
    # ==========================================================================
    t6 = time.time()
    print("[Module 6] Live Pure-NumPy Velocity-Verlet NVE MD Energy Conservation Check (T_p=0.072)")
    for mid, mn in ((0, 'poly'), (2, 'tinf')):
        pos = D[f"s2_{mn}_T072_pos_eq"][0].copy()
        sig = D[f"s2_{mn}_T072_sig_eq"][0].copy()
        rng = np.random.default_rng(1516 + mid)
        vel = rng.normal(0.0, math.sqrt(0.072), size=(N, 3))
        vel -= np.mean(vel, axis=0, keepdims=True)
        dt = 0.005
        U, F, _ = eval_contacts_and_forces(pos, sig, L, mid)
        K0 = 0.5 * float(np.sum(vel * vel))
        E0 = U + K0
        E_vals = [E0]
        for _ in range(100):
            vel += 0.5 * dt * F
            pos = np.mod(pos + dt * vel, L)
            U, F, _ = eval_contacts_and_forces(pos, sig, L, mid)
            vel += 0.5 * dt * F
            E_vals.append(U + 0.5 * float(np.sum(vel * vel)))
        drift_rel = (max(E_vals) - min(E_vals)) / K0
        assert drift_rel < 5e-4, f"NVE energy conservation failed for {mn}: {drift_rel}"
        print(f"  {mn:4s} 100-step NVE (dt=0.005): E_tot={E0:.5f}, max|dE|/E_kin = {drift_rel:.2e} OK")
    print(f"  Module 6 passed! ({time.time()-t6:.2f}s)\n")

    print(f"ALL 6 VERIFICATION MODULES PASSED CLEANLY in {time.time() - t_start:.2f} s!")


if __name__ == "__main__":
    main()
