#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-005469 (PC-5469):
  Existence and superconducting role of the bonding d_{3z^2-r^2} gamma Fermi-surface
  pocket in pressurized bulk La3Ni2O7.

Dependencies: Python 3 standard library + numpy + scipy only (no network access).
Runtime: ~1-3 minutes (strictly < 5 minutes) via real-space rfft/irfft symmetry and
Anderson/Pulay DIIS fixed-point acceleration.
Reproduces every analytical identity, published benchmark, 4-method bulk Lifshitz
phase diagram, double-counting decomposition, critical submersion depth, FLEX T_c
temperature scaling & low-T d_{x^2-y^2} crossover, Jiang et al. (2409.17861) bulk
high-pressure series (14.1-90.0 GPa), high-resolution (32x32, Nw=512) convergence
audit, and Stoichiometric Bulk Hall-Sign Theorem + 4-probe discriminant matrix
reported in SOLUTION.md.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
from multiprocessing import Pool
import numpy as np
from scipy.fft import fft, ifft, fft2, ifft2, rfft, irfft, fftshift, ifftshift

# ==============================================================================
# 1. PHYSICAL CONSTANTS & PUBLISHED BULK HIGH-PRESSURE WANNIER TB MODELS (eV)
# ==============================================================================
E_CHG = 1.602176634e-19       # C
PHI0  = 2.067833848e-15       # T m^2
EPS0  = 8.8541878128e-12      # F / m
KB_EV = 8.617333262e-5        # eV / K

# Luo et al., PRL 131, 126001 (2023) [arXiv:2305.15564], Table 1 (GGA-PBE, 29.5 GPa)
LUO_GGA = dict(
    t1x=-0.483, t1z=-0.110, t2x=0.069, t2z=-0.017, t3=0.239, t4=-0.034,
    tpx=0.005, tpz=-0.635, ex=0.776, ez=0.409
)
# Wang, Zhang, Jiang (2025) [arXiv:2412.20465], Table 1 (Hybrid HSE06, HP bulk)
WANG_HSE = dict(
    t1x=-0.6003, t1z=-0.149, t2x=0.0391, t2z=-0.0007, t3=0.2679, t4=-0.072,
    tpx=0.038, tpz=-0.999, ex=1.2193, ez=0.0048
)
# Jiang et al., PRL 134, 076001 (2025) [arXiv:2409.17861], Tables 1 & 2 (GGA, 14.1-90 GPa)
JIANG_PRESSURE = {
    14.1: (dict(ex=0.728, ez=0.402, t1x=-0.470, t1z=-0.118, t3=0.235, tpx=0.008, tpz=-0.623, t2x=0.071, t2z=-0.018, t4=-0.036), 3.756, 20.020),
    29.8: (dict(ex=0.769, ez=0.417, t1x=-0.501, t1z=-0.126, t3=0.249, tpx=0.010, tpz=-0.651, t2x=0.072, t2z=-0.018, t4=-0.036), 3.686, 19.591),
    50.0: (dict(ex=0.833, ez=0.437, t1x=-0.535, t1z=-0.139, t3=0.269, tpx=0.010, tpz=-0.698, t2x=0.073, t2z=-0.016, t4=-0.042), 3.605, 18.976),
    90.0: (dict(ex=0.918, ez=0.461, t1x=-0.593, t1z=-0.155, t3=0.293, tpx=0.008, tpz=-0.753, t2x=0.071, t2z=-0.016, t4=-0.046), 3.450, 18.402),
}

TB_KEYS = ['t1x','t1z','t2x','t2z','t3','t4','tpx','tpz','ex','ez']
PERM = [0, 2, 1, 3]
PAIRS8 = [(0,0),(0,2),(2,0),(2,2),(1,1),(1,3),(3,1),(3,3)]
PA8 = np.array([p[0] for p in PAIRS8])
PB8 = np.array([p[1] for p in PAIRS8])

# ==============================================================================
# 2. HAMILTONIAN, INTERACTIONS, AND REAL-FFT + ANDERSON-DIIS FLEX CORE
# ==============================================================================
def build_Hk(params, Nk):
    k = 2.0 * np.pi * np.arange(Nk) / Nk
    kx, ky = np.meshgrid(k, k, indexing='ij')
    cx, cy = np.cos(kx), np.cos(ky)
    Tx = 2*params['t1x']*(cx + cy) + 4*params['t2x']*cx*cy + params['ex']
    Tz = 2*params['t1z']*(cx + cy) + 4*params['t2z']*cx*cy + params['ez']
    V  = 2*params['t3']*(cx - cy)
    Vp = 2*params['t4']*(cx - cy)
    Hk = np.zeros((Nk, Nk, 4, 4), dtype=np.float64)
    Hk[:, :, 0, 0] = Tx; Hk[:, :, 1, 1] = Tx
    Hk[:, :, 2, 2] = Tz; Hk[:, :, 3, 3] = Tz
    Hk[:, :, 0, 1] = params['tpx']; Hk[:, :, 1, 0] = params['tpx']
    Hk[:, :, 2, 3] = params['tpz']; Hk[:, :, 3, 2] = params['tpz']
    Hk[:, :, 0, 2] = V;  Hk[:, :, 2, 0] = V
    Hk[:, :, 1, 3] = V;  Hk[:, :, 3, 1] = V
    Hk[:, :, 0, 3] = Vp; Hk[:, :, 3, 0] = Vp
    Hk[:, :, 1, 2] = Vp; Hk[:, :, 2, 1] = Vp
    return Hk, kx, ky

def build_Us_Uc_8(U, J):
    Up = U - 2*J; Jp = J
    layer = [0, 1, 0, 1]
    Us = np.zeros((8, 8), dtype=np.float64)
    Uc = np.zeros((8, 8), dtype=np.float64)
    for I, (a, b) in enumerate(PAIRS8):
        for J_, (c, d) in enumerate(PAIRS8):
            if layer[a] != layer[c]:
                continue
            if a == b == c == d:
                Us[I, J_] = U; Uc[I, J_] = U
            elif a == b and c == d and a != c:
                Us[I, J_] = J; Uc[I, J_] = 2*Up - J
            elif a == c and b == d and a != b:
                Us[I, J_] = Up; Uc[I, J_] = -Up + 2*J
            elif a == d and b == c and a != b:
                Us[I, J_] = Jp; Uc[I, J_] = Jp
    return Us, Uc

def find_bare_mu(E, T, target_n=3.0):
    lo, hi = -3.0, 3.0
    for _ in range(70):
        mid = 0.5*(lo + hi)
        n = 8.0 * np.mean(1.0 / (np.exp(np.clip((E - mid)/T, -60, 60)) + 1.0))
        if n < target_n: lo = mid
        else: hi = mid
    return 0.5*(lo + hi)

def build_G_w_sym(Hk, Sigma_w, mu, T, Nw):
    h = Nw // 2
    wn_pos = (2*np.arange(h) + 1) * np.pi * T
    I4 = np.eye(4, dtype=np.complex128)[None, None, None, :, :]
    Ginv_pos = (1j * wn_pos[:, None, None, None, None] + mu) * I4 - Hk[None] - Sigma_w[h:]
    G_pos = np.linalg.inv(Ginv_pos)
    return np.concatenate([G_pos[::-1].conj(), G_pos], axis=0)

def fast_occ_from_Gw(Hk, Sigma_tot_w, E_ref, mu, T, Nw):
    h = Nw // 2
    wn_pos = (2*np.arange(h) + 1) * np.pi * T
    ek = E_ref - mu
    n_ref = 8.0 * np.mean(1.0 / (np.exp(np.clip(ek / T, -60, 60)) + 1.0))
    G_w = build_G_w_sym(Hk, Sigma_tot_w, mu, T, Nw)
    tr_G_pos = np.trace(G_w[h:], axis1=-2, axis2=-1).real
    tr_Gref_pos = np.sum(1.0 / (1j * wn_pos[:, None, None, None] - ek[None]), axis=-1).real
    dn = 4.0 * T * np.mean(np.sum(tr_G_pos - tr_Gref_pos, axis=0))
    return float(n_ref + dn), G_w

def G_kw_to_rtau_real(G_w, E_ref, U_ref, mu, T):
    Nw, Nk = G_w.shape[0], G_w.shape[1]
    beta = 1.0 / T
    wn = (2*np.arange(-Nw//2, Nw//2) + 1) * np.pi * T
    ek = E_ref - mu
    inv_iw = 1.0 / (1j * wn[:, None, None, None] - ek[None])
    U_T = U_ref.swapaxes(-1, -2)
    Gref_w = (U_ref[None] * inv_iw[:, :, :, None, :]) @ U_T[None]
    dG_w = G_w - Gref_w
    phase = np.exp(-1j * np.pi * np.arange(Nw) / Nw)[:, None, None, None, None]
    dG_tau = (T * phase * fft(ifftshift(dG_w, axes=0), axis=0, workers=1)).real
    tau = np.arange(Nw, dtype=np.float64) * (beta / Nw)
    pos = ek >= 0.0
    e_pos = np.where(pos, ek, 0.0)
    e_neg = np.where(pos, 0.0, ek)
    t4 = tau[:, None, None, None]
    gb = np.where(pos[None],
                  -np.exp(-e_pos[None]*t4) / (1.0 + np.exp(-beta*e_pos[None])),
                  -np.exp(e_neg[None]*(beta - t4)) / (1.0 + np.exp(beta*e_neg[None])))
    Gref_tau = (U_ref[None] * gb[:, :, :, None, :]) @ U_T[None]
    G_rtau = ifft2(Gref_tau + dG_tau, axes=(1, 2), workers=1).real
    rho_loc = np.eye(4) + G_rtau[0, 0, 0]
    return G_rtau, rho_loc, float(2.0 * np.trace(rho_loc))

def compute_chi0_half(G_rtau, T):
    """Exact real-space rfft polarization bubble chi0(q, i*nu_m) for m = 0..Nw//2."""
    Nw, Nk = G_rtau.shape[0], G_rtau.shape[1]
    beta = 1.0 / T
    idx_mr = (-np.arange(Nk)) % Nk
    G_mr_t = G_rtau[:, idx_mr][:, :, idx_mr]
    G_neg = np.empty_like(G_rtau)
    G_neg[1:] = G_mr_t[Nw-1:0:-1]
    G_neg[0] = -G_mr_t[0]
    G_neg[0, 0, 0] -= np.eye(4)
    G_r_bm = -G_rtau[0].copy()
    G_r_bm[0, 0] -= np.eye(4)
    chi_rt = G_rtau[:, :, :, PB8[:, None], PB8[None, :]] * G_neg[:, :, :, PA8[None, :], PA8[:, None]]
    chi_0m = G_r_bm[:, :, PB8[:, None], PB8[None, :]] * G_mr_t[0][:, :, PA8[None, :], PA8[:, None]]
    chi_rt[0] = 0.5 * (chi_rt[0] + chi_0m)
    return fft2((beta / Nw) * np.conj(rfft(chi_rt, axis=0, workers=1)), axes=(1, 2), workers=1)

def compute_Sigma_FLEX(G_rtau, chi0_half, U, J, T, stoner_cap=0.985):
    Nw, Nk = G_rtau.shape[0], G_rtau.shape[1]
    beta = 1.0 / T
    Us8, Uc8 = build_Us_Uc_8(U, J)
    alpha_s = float(np.linalg.eigvals(chi0_half[0] @ Us8).real.max())
    scale_U = 1.0 if alpha_s <= stoner_cap else stoner_cap / alpha_s
    Us_eff = Us8 * scale_U
    I8 = np.eye(8)[None, None, None, :, :]
    chi_s = np.linalg.solve(I8 - chi0_half @ Us_eff, chi0_half)
    chi_c = np.linalg.solve(I8 + chi0_half @ Uc8, chi0_half)
    Vn_half = 1.5 * (Us_eff @ chi_s @ Us_eff) + 0.5 * (Uc8 @ chi_c @ Uc8) - (Us_eff @ chi0_half @ Us_eff)
    Vn_rt8 = (T * Nw) * irfft(np.conj(ifft2(Vn_half, axes=(1, 2), workers=1)), n=Nw, axis=0, workers=1)

    V_mat = Vn_rt8.reshape(Nw, Nk, Nk, 2, 2, 2, 2, 2, 2).transpose(0,1,2, 3,6, 4,8, 5,7).reshape(Nw, Nk, Nk, 2, 2, 4, 4)
    G_blk = G_rtau[:, :, :, PERM][:, :, :, :, PERM].reshape(Nw, Nk, Nk, 2, 2, 2, 2)
    G_vec = G_blk.transpose(0,1,2, 3,5, 4,6).reshape(Nw, Nk, Nk, 2, 2, 4, 1)
    Sig_blk = (V_mat @ G_vec).reshape(Nw, Nk, Nk, 2, 2, 2, 2).transpose(0,1,2, 3,5, 4,6).reshape(Nw, Nk, Nk, 4, 4)
    Sig_rt = Sig_blk[:, :, :, PERM][:, :, :, :, PERM]

    I_blk = np.eye(4)[np.ix_(PERM, PERM)].reshape(2, 2, 2, 2)
    I_vec = I_blk.transpose(0,2,1,3).reshape(2, 2, 4, 1)
    jump0 = (V_mat[0, 0, 0] @ I_vec).reshape(2, 2, 2, 2).transpose(0,2,1,3).reshape(4, 4)[np.ix_(PERM, PERM)]
    Sig_rt[0, 0, 0] += 0.5 * jump0

    phase_fwd = np.exp(+1j * np.pi * np.arange(Nw) / Nw)[:, None, None, None, None]
    Sig_kw = beta * fftshift(ifft(fft2(Sig_rt * phase_fwd, axes=(1, 2), workers=1), axis=0, workers=1), axes=0)
    Sig_kw = 0.5 * (Sig_kw + Sig_kw[::-1].conj())
    return Sig_kw, alpha_s, scale_U

def fourier_interp_2d(arr_k, Nk_fine):
    Nk = arr_k.shape[0]
    rest = arr_k.shape[2:]
    arr_r = ifft2(arr_k, axes=(0, 1), workers=1)
    pad_r = np.zeros((Nk_fine, Nk_fine) + rest, dtype=np.complex128)
    h = Nk // 2
    pad_r[:h, :h] = arr_r[:h, :h]; pad_r[:h, -h:] = arr_r[:h, -h:]
    pad_r[-h:, :h] = arr_r[-h:, :h]; pad_r[-h:, -h:] = arr_r[-h:, -h:]
    pad_r[h, :h] = pad_r[-h, :h] = 0.5 * arr_r[h, :h]
    pad_r[h, -h:] = pad_r[-h, -h:] = 0.5 * arr_r[h, -h:]
    pad_r[:h, h] = pad_r[:h, -h] = 0.5 * arr_r[:h, h]
    pad_r[-h:, h] = pad_r[-h:, -h] = 0.5 * arr_r[-h:, h]
    pad_r[h, h] = pad_r[h, -h] = pad_r[-h, h] = pad_r[-h, -h] = 0.25 * arr_r[h, h]
    return fft2(pad_r, axes=(0, 1), workers=1)

def warm_interp_sigma(Sigma_coarse, Nw_fine, Nk_fine):
    Nw_c = Sigma_coarse.shape[0]
    Sig_f = np.zeros((Nw_fine, Nk_fine, Nk_fine, 4, 4), dtype=np.complex128)
    hc, hf = Nw_c // 2, Nw_fine // 2
    for iw in range(Nw_c):
        Sig_f[hf - hc + iw] = fourier_interp_2d(Sigma_coarse[iw], Nk_fine)
    tail_pos = Sig_f[hf + hc - 1]
    for m in range(hc, hf):
        fac = (2*hc - 1) / (2*m + 1)
        Sig_f[hf + m] = tail_pos * fac
        Sig_f[hf - 1 - m] = (tail_pos * fac).conj()
    return Sig_f

def run_flex(params, U, J, T=0.01, Nk=24, Nw=256, target_n=3.0, fix_mu=None,
             scheme="full_dyn", max_iter=45, mix=0.35, tol=6e-4, m_diis=5,
             init_sigma=None, init_mu=None):
    Hk, _, _ = build_Hk(params, Nk)
    E0, U0 = np.linalg.eigh(Hk)
    mu = fix_mu if fix_mu is not None else (init_mu if init_mu is not None else find_bare_mu(E0, T, target_n))
    wn = (2*np.arange(-Nw//2, Nw//2) + 1) * np.pi * T
    if init_sigma is not None:
        Sigma_w = init_sigma.copy()
    else:
        Sigma_w = np.zeros((Nw, Nk, Nk, 4, 4), dtype=np.complex128)
        init_im = -0.12 * np.sign(wn) / (1.0 + (wn / 0.8)**2)
        for o in range(4):
            Sigma_w[:, :, :, o, o] = 1j * init_im[:, None, None]
    Sigma_HF = np.zeros((4, 4), dtype=np.float64)
    Up = U - 2*J
    w0_idx = Nw // 2
    h = Nw // 2
    intra_mask = np.zeros((4, 4), dtype=np.float64)
    for a, b in PAIRS8:
        intra_mask[a, b] = 1.0

    E_ref, U_ref = E0, U0
    xs, fs = [], []
    for it in range(max_iter):
        if scheme == "HF_dyn":
            E_ref, U_ref = np.linalg.eigh(Hk + Sigma_HF[None, None])
        Sig_tot = Sigma_w + Sigma_HF[None, None, None]
        if fix_mu is None:
            n_cur, G_w = fast_occ_from_Gw(Hk, Sig_tot, E_ref, mu, T, Nw)
            if abs(n_cur - target_n) > 3e-4:
                dmu = 0.03 * np.sign(target_n - n_cur)
                n_2, _ = fast_occ_from_Gw(Hk, Sig_tot, E_ref, mu + dmu, T, Nw)
                if abs(n_2 - n_cur) > 1e-8:
                    mu = float(np.clip(mu + dmu * (target_n - n_cur) / (n_2 - n_cur), mu - 0.5, mu + 0.5))
                n_cur, G_w = fast_occ_from_Gw(Hk, Sig_tot, E_ref, mu, T, Nw)
                if abs(n_cur - target_n) > 1.5e-3:
                    lo, hi = mu - 0.6, mu + 0.6
                    for _ in range(9):
                        mid = 0.5*(lo + hi)
                        nm, _ = fast_occ_from_Gw(Hk, Sig_tot, E_ref, mid, T, Nw)
                        if nm < target_n: lo = mid
                        else: hi = mid
                    mu = 0.5*(lo + hi)
                    n_cur, G_w = fast_occ_from_Gw(Hk, Sig_tot, E_ref, mu, T, Nw)
        else:
            G_w = build_G_w_sym(Hk, Sig_tot, mu, T, Nw)

        G_rtau, rho_loc, n_tot = G_kw_to_rtau_real(G_w, E_ref, U_ref, mu, T)
        chi0_half = compute_chi0_half(G_rtau, T)
        cap = 0.94 if (it < 3 and init_sigma is None) else 0.988
        Sig_raw, alpha_s, scale_U = compute_Sigma_FLEX(G_rtau, chi0_half, U, J, T, stoner_cap=cap)

        nx = 0.5 * (rho_loc[0, 0] + rho_loc[1, 1])
        nz = 0.5 * (rho_loc[2, 2] + rho_loc[3, 3])
        S_HF_new = np.diag([U*nx + (2*Up - J)*nz, U*nx + (2*Up - J)*nz,
                            U*nz + (2*Up - J)*nx, U*nz + (2*Up - J)*nx])

        if scheme == "full_dyn":
            Sig_target, S_HF_use = Sig_raw, np.zeros((4, 4))
        elif scheme == "sub_Re":
            Sig_target, S_HF_use = Sig_raw - Sig_raw[w0_idx].real[None], np.zeros((4, 4))
        elif scheme == "interlayer":
            Sig_target, S_HF_use = Sig_raw - (Sig_raw[w0_idx].real * intra_mask[None, None])[None], np.zeros((4, 4))
        elif scheme == "HF_dyn":
            Sig_target, S_HF_use = Sig_raw, S_HF_new
        else:
            raise ValueError(scheme)

        diff = float(np.max(np.abs(Sig_target - Sigma_w)) + np.max(np.abs(S_HF_use - Sigma_HF)))
        if diff < tol and scale_U == 1.0 and abs(n_tot - (target_n if fix_mu is None else n_tot)) < 2e-3:
            break

        if scale_U < 1.0 or (it < 2 and init_sigma is None):
            xs.clear(); fs.clear()
            w_m = 0.25 if (it < 2 and init_sigma is None) else mix
            Sigma_w = (1.0 - w_m) * Sigma_w + w_m * Sig_target
            Sigma_HF = (1.0 - w_m) * Sigma_HF + w_m * S_HF_use
        else:
            x_cur = np.concatenate([Sigma_w[h:].real.ravel(), Sigma_w[h:].imag.ravel(), np.diag(Sigma_HF)])
            g_cur = np.concatenate([Sig_target[h:].real.ravel(), Sig_target[h:].imag.ravel(), np.diag(S_HF_use)])
            f_cur = g_cur - x_cur
            xs.append(x_cur); fs.append(f_cur)
            if len(xs) > m_diis:
                xs.pop(0); fs.pop(0)
            m = len(xs)
            if m == 1:
                x_new = x_cur + mix * f_cur
            else:
                F = np.column_stack(fs)
                A = F.T @ F
                reg = 1e-9 * max(np.trace(A) / m, 1e-12)
                M = np.zeros((m + 1, m + 1))
                M[:m, :m] = A + reg * np.eye(m)
                M[:m, m] = 1.0; M[m, :m] = 1.0
                rhs = np.zeros(m + 1); rhs[m] = 1.0
                try:
                    c = np.linalg.solve(M, rhs)[:m]
                    x_bar = sum(c[j] * xs[j] for j in range(m))
                    f_bar = sum(c[j] * fs[j] for j in range(m))
                    x_new = x_bar + mix * f_bar
                    if np.linalg.norm(x_new - x_cur) > 5.0 * np.linalg.norm(f_cur):
                        x_new = x_cur + mix * f_cur
                        xs = [x_cur]; fs = [f_cur]
                except np.linalg.LinAlgError:
                    x_new = x_cur + mix * f_cur
            n_sp = Sigma_w[h:].size
            Sp_new = x_new[:n_sp].reshape(Sigma_w[h:].shape) + 1j * x_new[n_sp:2*n_sp].reshape(Sigma_w[h:].shape)
            Sigma_w = np.concatenate([Sp_new[::-1].conj(), Sp_new], axis=0)
            Sigma_HF = np.diag(x_new[2*n_sp:])

    # Final G_w and chi0_half consistent with converged Sigma_w (no extra FFT when converged on current iterate)
    iM = Nk // 2
    Sig_M_0 = (Sigma_w[w0_idx, iM, iM] + Sigma_HF)
    Sig_M_1 = (Sigma_w[w0_idx + 1, iM, iM] + Sigma_HF)
    Sig_raw_M_0 = Sig_raw[w0_idx, iM, iM]
    Re_Sig_z_intra_M = float(Sig_raw_M_0[2, 2].real)
    Re_Sig_z_inter_M = float(Sig_raw_M_0[2, 3].real)
    Re_Sig_gamma_M   = float((Sig_M_0[2, 2] + Sig_M_0[2, 3]).real)
    Im_Sig_gamma_0   = float((Sig_M_0[2, 2] + Sig_M_0[2, 3]).imag)
    Im_Sig_gamma_1   = float((Sig_M_1[2, 2] + Sig_M_1[2, 3]).imag)
    Z_gamma_M = float(1.0 / (1.0 - (Im_Sig_gamma_1 - Im_Sig_gamma_0) / (2 * np.pi * T)))
    Eg0_M = params['ez'] + params['tpz'] - 4*params['t1z'] + 4*params['t2z']
    Eg_bare_M = float(Eg0_M - (find_bare_mu(E0, T, target_n) if fix_mu is None else fix_mu))
    Eg_pole_M = float(Eg0_M + Re_Sig_gamma_M - mu)
    Eg_qp_M   = float(Z_gamma_M * Eg_pole_M)

    return dict(
        G_w=G_w, chi0_half=chi0_half, Sigma_w=Sigma_w, Sigma_HF=Sigma_HF,
        mu=float(mu), n_tot=float(n_tot), alpha_s=alpha_s,
        Eg_bare_M=Eg_bare_M, Eg_pole_M=Eg_pole_M, Eg_qp_M=Eg_qp_M,
        Re_Sig_z_intra_M=Re_Sig_z_intra_M, Re_Sig_z_inter_M=Re_Sig_z_inter_M,
        Z_gamma_M=Z_gamma_M, converged=(diff < tol and scale_U == 1.0), iters=it+1, diff=diff
    )

def solve_eliashberg_krylov(G_w, chi0_half, U, J, T, sym="A1g", m_kry=9):
    Nw, Nk = G_w.shape[0], G_w.shape[1]
    beta = 1.0 / T
    Us8, Uc8 = build_Us_Uc_8(U, J)
    alpha_s = float(np.linalg.eigvals(chi0_half[0] @ Us8).real.max())
    if alpha_s >= 0.9995:
        return np.nan, alpha_s

    I8 = np.eye(8)[None, None, None, :, :]
    chi_s = np.linalg.solve(I8 - chi0_half @ Us8, chi0_half)
    chi_c = np.linalg.solve(I8 + chi0_half @ Uc8, chi0_half)
    Vdyn_half = 1.5 * (Us8 @ chi_s @ Us8) - 0.5 * (Uc8 @ chi_c @ Uc8)
    Vstat_8 = 0.5 * (Us8 + Uc8)

    Vdyn_rt8 = (T * Nw) * irfft(np.conj(ifft2(Vdyn_half, axes=(1, 2), workers=1)), n=Nw, axis=0, workers=1)
    V_mat = Vdyn_rt8.reshape(Nw, Nk, Nk, 2, 2, 2, 2, 2, 2).transpose(0,1,2, 3,6, 4,8, 5,7).reshape(Nw, Nk, Nk, 2, 2, 4, 4)
    Vstat_mat = Vstat_8.reshape(2, 2, 2, 2, 2, 2).transpose(0,3, 1,5, 2,4).reshape(2, 2, 4, 4)

    idx_mk = (-np.arange(Nk)) % Nk
    G_mk_T = G_w[::-1][:, idx_mk][:, :, idx_mk].swapaxes(-1, -2)
    s_orb = np.array([-1.0, -1.0, 1.0, 1.0])
    S_c4 = np.outer(s_orb, s_orb)
    lex = [1, 0, 3, 2]
    phase_inv = np.exp(-1j * np.pi * np.arange(Nw) / Nw)[:, None, None, None, None]
    phase_fwd = np.exp(+1j * np.pi * np.arange(Nw) / Nw)[:, None, None, None, None]

    def proj(P):
        P = 0.5 * (P + P[:, :, :, lex][:, :, :, :, lex])
        P = 0.5 * (P + P[:, idx_mk][:, :, idx_mk].swapaxes(-1, -2))
        if sym is not None:
            sg = 1.0 if sym in ("A1g", "B1g") else -1.0
            P = 0.5 * (P + sg * P[:, idx_mk])
            P = 0.5 * (P + sg * P[:, :, idx_mk])
            chi_d = 1.0 if sym in ("A1g", "B2g") else -1.0
            P = 0.5 * (P + chi_d * P.transpose(0, 2, 1, 3, 4) * S_c4[None, None, None])
        return P

    def apply_K(Phi_pos):
        Phi_full = np.concatenate([Phi_pos[::-1], Phi_pos], axis=0)
        F_w = G_w @ Phi_full @ G_mk_T
        F_loc = (T / (Nk * Nk)) * np.sum(F_w, axis=(0, 1, 2)).real
        F_loc_vec = F_loc[np.ix_(PERM, PERM)].reshape(2, 2, 2, 2).transpose(0,2, 1,3).reshape(2, 2, 4, 1)
        Phi_stat = -(Vstat_mat @ F_loc_vec).reshape(2, 2, 2, 2).transpose(0,2, 1,3).reshape(4, 4)[np.ix_(PERM, PERM)]
        F_rt = (T * phase_inv * fft(ifft2(ifftshift(F_w, axes=0), axes=(1, 2), workers=1), axis=0, workers=1)).real
        F_vec = F_rt[:, :, :, PERM][:, :, :, :, PERM].reshape(Nw, Nk, Nk, 2, 2, 2, 2).transpose(0,1,2, 3,5, 4,6).reshape(Nw, Nk, Nk, 2, 2, 4, 1)
        Phi_rt = -(V_mat @ F_vec).reshape(Nw, Nk, Nk, 2, 2, 2, 2).transpose(0,1,2, 3,5, 4,6).reshape(Nw, Nk, Nk, 4, 4)[:, :, :, PERM][:, :, :, :, PERM]
        Phi_dyn = beta * fftshift(ifft(fft2(Phi_rt * phase_fwd, axes=(1, 2), workers=1), axis=0, workers=1), axes=0).real
        return proj(Phi_dyn[Nw//2:] + Phi_stat[None, None, None])

    k = 2.0 * np.pi * np.arange(Nk) / Nk
    kx, ky = np.meshgrid(k, k, indexing='ij')
    w_env = 1.0 / (1.0 + (np.arange(Nw//2) / 10.0)**2)[:, None, None]
    shape_half = (Nw//2, Nk, Nk, 4, 4)
    Phi0 = np.zeros(shape_half, dtype=np.float64)
    if sym == "A1g" or sym is None:
        Phi0[:, :, :, 2, 3] = w_env; Phi0[:, :, :, 3, 2] = w_env
        Phi0[:, :, :, 0, 1] = 0.5*w_env; Phi0[:, :, :, 1, 0] = 0.5*w_env
        Phi0[:, :, :, 2, 2] = 0.2*w_env*(np.cos(kx)+np.cos(ky))[None]
        Phi0[:, :, :, 3, 3] = 0.2*w_env*(np.cos(kx)+np.cos(ky))[None]
    elif sym == "B1g":
        f = (np.cos(kx) - np.cos(ky))[None] * w_env
        Phi0[:, :, :, 0, 0] = f; Phi0[:, :, :, 1, 1] = f
        Phi0[:, :, :, 0, 1] = 0.4*f; Phi0[:, :, :, 1, 0] = 0.4*f
    elif sym == "B2g":
        f = (np.sin(kx) * np.sin(ky))[None] * w_env
        Phi0[:, :, :, 0, 0] = f; Phi0[:, :, :, 1, 1] = f
        Phi0[:, :, :, 0, 1] = 0.4*f; Phi0[:, :, :, 1, 0] = 0.4*f
    v_ritz = proj(Phi0).ravel()
    v_ritz /= np.linalg.norm(v_ritz)

    for _ in range(2):
        Q = [v_ritz]
        H = np.zeros((m_kry + 1, m_kry))
        q = v_ritz; m_act = m_kry
        for j in range(m_kry):
            w = apply_K(q.reshape(shape_half)).ravel()
            for i in range(j + 1):
                H[i, j] = np.dot(Q[i], w); w = w - H[i, j] * Q[i]
            for i in range(j + 1):
                dh = np.dot(Q[i], w); H[i, j] += dh; w = w - dh * Q[i]
            h_next = np.linalg.norm(w); H[j + 1, j] = h_next
            if h_next < 1e-12:
                m_act = j + 1; break
            q = w / h_next; Q.append(q)
        evals, evecs = np.linalg.eig(H[:m_act, :m_act])
        idx = np.argmax(evals.real)
        lam = float(evals[idx].real)
        v_ritz = sum(evecs[i, idx].real * Q[i] for i in range(m_act))
        v_ritz /= np.linalg.norm(v_ritz)
        res_norm = abs(H[m_act, m_act-1] * evecs[m_act-1, idx].real) if m_act < H.shape[0] else 0.0
        if res_norm < 5e-3:
            break
    return lam, alpha_s

def solve_static_fs_rpa(params, U_rpa, J_rpa, T=0.01, Nk=32, target_n=3.0, fs_win=0.06):
    Hk, _, _ = build_Hk(params, Nk)
    E, Uvec = np.linalg.eigh(Hk)
    mu = find_bare_mu(E, T, target_n)
    ek = E - mu
    Nw = 256
    G0 = build_G_w_sym(Hk, np.zeros((Nw, Nk, Nk, 4, 4), dtype=np.complex128), mu, T, Nw)
    G0_rt, _, _ = G_kw_to_rtau_real(G0, E, Uvec, mu, T)
    chi0_q0 = compute_chi0_half(G0_rt, T)[0].real
    Us8, Uc8 = build_Us_Uc_8(U_rpa, J_rpa)
    I8 = np.eye(8)[None, None]
    alpha_s = float(np.linalg.eigvals(chi0_q0 @ Us8).real.max())
    if alpha_s >= 0.999:
        return np.nan, np.nan, np.nan
    chi_s = np.linalg.solve(I8 - chi0_q0 @ Us8, chi0_q0)
    chi_c = np.linalg.solve(I8 + chi0_q0 @ Uc8, chi0_q0)
    V_q0 = 1.5 * (Us8 @ chi_s @ Us8) - 0.5 * (Uc8 @ chi_c @ Uc8) + 0.5 * (Us8 + Uc8)
    pts = np.argwhere(np.abs(ek) < fs_win)
    M = len(pts)
    e_pts = ek[pts[:, 0], pts[:, 1], pts[:, 2]]
    w_pts = np.where(np.abs(e_pts) < 1e-7, 1.0/(4*T), np.tanh(e_pts/(2*T))/(2*e_pts)) / (Nk*Nk)
    u_L = Uvec[pts[:, 0], pts[:, 1], :, pts[:, 2]][:, PERM].reshape(M, 2, 2)
    ix, iy = pts[:, 0], pts[:, 1]
    V_pair = V_q0[(ix[:, None] - ix[None, :]) % Nk, (iy[:, None] - iy[None, :]) % Nk]
    P_ij = (u_L[:, None, :, :, None] * u_L[None, :, :, None, :]).reshape(M, M, 8)
    A_ij = np.einsum('ijk,ijkl,ijl->ij', P_ij, V_pair, P_ij.transpose(1, 0, 2), optimize=True)
    sw = np.sqrt(w_pts)
    K_sym = -0.5 * (sw[:, None] * A_ij * sw[None, :] + (sw[:, None] * A_ij * sw[None, :]).T)
    evals, evecs = np.linalg.eigh(K_sym)
    pt_map = {(int(ix[m]), int(iy[m]), int(pts[m, 2])): m for m in range(M)}
    idx_mx = np.array([pt_map[(int((-ix[m]) % Nk), int(iy[m]), int(pts[m, 2]))] for m in range(M)])
    idx_sw = np.array([pt_map[(int(iy[m]), int(ix[m]), int(pts[m, 2]))] for m in range(M)])
    lam_a1 = lam_b1 = lam_b2 = -9.9
    for idx_e in range(M - 1, max(M - 30, -1), -1):
        v = evecs[:, idx_e]
        s_mx = float(np.dot(v, v[idx_mx])); s_sw = float(np.dot(v, v[idx_sw]))
        if s_mx > 0.7 and s_sw > 0.7 and lam_a1 < -9: lam_a1 = float(evals[idx_e])
        elif s_mx > 0.7 and s_sw < -0.7 and lam_b1 < -9: lam_b1 = float(evals[idx_e])
        elif s_mx < -0.7 and s_sw > 0.7 and lam_b2 < -9: lam_b2 = float(evals[idx_e])
    return lam_a1, lam_b1, lam_b2

# ==============================================================================
# 3. EXACT ANALYTIC BOLTZMANN + FLEX-RENORMALIZED TRANSPORT & NMR OBSERVABLES
# ==============================================================================
def analytic_bands_and_derivs(params, Nk=256):
    k = np.linspace(-np.pi, np.pi, Nk, endpoint=False)
    kx, ky = np.meshgrid(k, k, indexing='ij')
    cx, cy, sx, sy = np.cos(kx), np.cos(ky), np.sin(kx), np.sin(ky)

    def blk(t1x, t2x, ex_b, t1z, t2z, ez_b, t3_b):
        a = 2*t1x*(cx + cy) + 4*t2x*cx*cy + ex_b
        d = 2*t1z*(cx + cy) + 4*t2z*cx*cy + ez_b
        b = 2*t3_b*(cx - cy)
        ax = -2*t1x*sx - 4*t2x*sx*cy; ay = -2*t1x*sy - 4*t2x*cx*sy
        dx = -2*t1z*sx - 4*t2z*sx*cy; dy = -2*t1z*sy - 4*t2z*cx*sy
        bx = -2*t3_b*sx; by = +2*t3_b*sy
        s, sx1, sy1 = 0.5*(a+d), 0.5*(ax+dx), 0.5*(ay+dy)
        m, mx1, my1 = 0.5*(a-d), 0.5*(ax-dx), 0.5*(ay-dy)
        R = np.sqrt(np.maximum(m*m + b*b, 1e-24))
        Rx, Ry = (m*mx1 + b*bx)/R, (m*my1 + b*by)/R
        return (s-R, 0.5*(1+m/R), sx1-Rx, sy1-Ry), (s+R, 0.5*(1-m/R), sx1+Rx, sy1+Ry)

    g, a = blk(params['t1x'], params['t2x'], params['ex']+params['tpx'],
               params['t1z'], params['t2z'], params['ez']+params['tpz'], params['t3']+params['t4'])
    b, d = blk(params['t1x'], params['t2x'], params['ex']-params['tpx'],
               params['t1z'], params['t2z'], params['ez']-params['tpz'], params['t3']-params['t4'])
    bands = [g, a, b, d]
    return tuple(np.stack([x[i] for x in bands], axis=0) for i in range(4))

def compute_boltzmann_probes(params, T_K=100.0, target_n=3.0, gz_gx=1.0, zz_zx=1.0,
                             a_A=3.726, c_A=19.746, Nk=256):
    T = T_K * KB_EV
    E, wz, vx, vy = analytic_bands_and_derivs(params, Nk=Nk)
    mu = find_bare_mu(E, T, target_n)
    ek = E - mu
    df = 1.0 / (4.0 * T * np.cosh(np.clip(ek / (2*T), -40, 40))**2)
    Zb = (1.0 - wz) + wz * zz_zx
    tau = 1.0 / ((1.0 - wz) + wz * gz_gx)
    vx_e, vy_e = Zb * vx, Zb * vy
    lx, ly = tau * vx_e, tau * vy_e
    dk = 2.0 * np.pi / Nk
    dlx_dx = (np.roll(lx, -1, axis=1) - np.roll(lx, 1, axis=1)) / (2*dk)
    dlx_dy = (np.roll(lx, -1, axis=2) - np.roll(lx, 1, axis=2)) / (2*dk)
    dly_dx = (np.roll(ly, -1, axis=1) - np.roll(ly, 1, axis=1)) / (2*dk)
    dly_dy = (np.roll(ly, -1, axis=2) - np.roll(ly, 1, axis=2)) / (2*dk)
    sig_xx = float(np.sum(2.0 * np.mean(df * vx_e * lx, axis=(1, 2))))
    sig_xy = float(np.sum(-np.mean(df * tau * (vx_e*(vx_e*dly_dy - vy_e*dly_dx) +
                                               vy_e*(vy_e*dlx_dx - vx_e*dlx_dy)), axis=(1, 2))))
    a_m, c_m = a_A * 1e-10, c_A * 1e-10
    R_H = ((a_m*a_m*0.5*c_m) / E_CHG) * 1e9 * (sig_xy / (sig_xx**2))
    wp2 = (E_CHG / (EPS0 * 0.5 * c_m)) * float(np.sum(2.0 * np.mean(df * vx * vx_e, axis=(1, 2))))
    occ = 2.0 * np.mean(1.0 / (np.exp(np.clip(ek/T, -60, 60)) + 1.0), axis=(1, 2))
    F_sc = PHI0 / (a_m * a_m) * 1e-3
    Eg_M = params['ez'] + params['tpz'] - 4*params['t1z'] + 4*params['t2z'] - mu
    wz_a = float(np.sum(df[1]*wz[1]) / np.sum(df[1]))
    wz_b = float(np.sum(df[2]*wz[2]) / np.sum(df[2]))
    v2_a = float(np.sum(df[1]*(vx[1]**2 + vy[1]**2)) / np.sum(df[1]))
    v2_b = float(np.sum(df[2]*(vx[2]**2 + vy[2]**2)) / np.sum(df[2]))
    return dict(
        Eg_meV=Eg_M*1e3, mu=mu, R_H=R_H, wp_eV=float(np.sqrt(max(wp2, 0.0))),
        p_gamma=float(2.0 - occ[0]),
        F_alpha=float((occ[1]/2.0)*F_sc), F_beta=float(((2.0-occ[2])/2.0)*F_sc), F_gamma=float(((2.0-occ[0])/2.0)*F_sc),
        wz_alpha=wz_a, wz_beta=wz_b, v2_alpha=v2_a, v2_beta=v2_b
    )

def compute_flex_observables(params, res, U, J, T, Nk_fine=160, a_A=3.726, c_A=19.746):
    Nw, Nk = res['G_w'].shape[0], res['G_w'].shape[1]
    w0 = Nw // 2
    Sig_tot_0 = res['Sigma_w'][w0] + res['Sigma_HF'][None, None]
    Sig_tot_1 = res['Sigma_w'][w0 + 1] + res['Sigma_HF'][None, None]
    mu = res['mu']
    ReS = fourier_interp_2d(0.5*(Sig_tot_0.real + Sig_tot_0.real.swapaxes(-1,-2)), Nk_fine).real
    ImS0 = fourier_interp_2d(0.5*(Sig_tot_0.imag + Sig_tot_0.imag.swapaxes(-1,-2)), Nk_fine).real
    ImS1 = fourier_interp_2d(0.5*(Sig_tot_1.imag + Sig_tot_1.imag.swapaxes(-1,-2)), Nk_fine).real
    Slope = (ImS1 - ImS0) / (2.0 * np.pi * T)
    Hk_f, _, _ = build_Hk(params, Nk_fine)
    I4 = np.eye(4)[None, None]
    ev_z, U_z = np.linalg.eigh(I4 - Slope)
    ev_z = np.maximum(ev_z, 1.0)
    Z_half = np.einsum('ijam,ijm,ijbm->ijab', U_z, 1.0/np.sqrt(ev_z), U_z)
    H_qp = 0.5*(Z_half @ (Hk_f + ReS - mu*I4) @ Z_half + (Z_half @ (Hk_f + ReS - mu*I4) @ Z_half).swapaxes(-1,-2))
    Gam_mat = -0.5*(Z_half @ ImS0 @ Z_half + (Z_half @ ImS0 @ Z_half).swapaxes(-1,-2))

    S_tr = np.array([[1,1,0,0],[0,0,1,1],[1,-1,0,0],[0,0,1,-1]], dtype=np.float64) / np.sqrt(2.0)
    H_sa = S_tr @ H_qp @ S_tr.T
    Gam_sa = S_tr @ Gam_mat @ S_tr.T
    dk = 2.0 * np.pi / Nk_fine
    dHsa_x = (np.roll(H_sa, -1, axis=0) - np.roll(H_sa, 1, axis=0)) / (2*dk)
    dHsa_y = (np.roll(H_sa, -1, axis=1) - np.roll(H_sa, 1, axis=1)) / (2*dk)

    E_b = np.zeros((4, Nk_fine, Nk_fine))
    vx_b = np.zeros((4, Nk_fine, Nk_fine))
    vy_b = np.zeros((4, Nk_fine, Nk_fine))
    gam_b = np.zeros((4, Nk_fine, Nk_fine))
    for blk, idxs in [(0, (0, 1)), (2, (2, 3))]:
        ev2, uv2 = np.linalg.eigh(H_sa[:, :, blk:blk+2, blk:blk+2])
        G2 = Gam_sa[:, :, blk:blk+2, blk:blk+2]
        dx2 = dHsa_x[:, :, blk:blk+2, blk:blk+2]
        dy2 = dHsa_y[:, :, blk:blk+2, blk:blk+2]
        for m, b_out in enumerate(idxs):
            u = uv2[:, :, :, m]
            E_b[b_out]   = ev2[:, :, m]
            vx_b[b_out]  = np.einsum('ija,ijab,ijb->ij', u, dx2, u)
            vy_b[b_out]  = np.einsum('ija,ijab,ijb->ij', u, dy2, u)
            gam_b[b_out] = np.maximum(np.einsum('ija,ijab,ijb->ij', u, G2, u), 1e-4)

    tau_s = 1.0 / (2.0 * gam_b)
    df_s = 1.0 / (4.0 * T * np.cosh(np.clip(E_b / (2*T), -40, 40))**2)
    lx, ly = tau_s * vx_b, tau_s * vy_b
    dlx_dx = (np.roll(lx, -1, axis=1) - np.roll(lx, 1, axis=1)) / (2*dk)
    dlx_dy = (np.roll(lx, -1, axis=2) - np.roll(lx, 1, axis=2)) / (2*dk)
    dly_dx = (np.roll(ly, -1, axis=1) - np.roll(ly, 1, axis=1)) / (2*dk)
    dly_dy = (np.roll(ly, -1, axis=2) - np.roll(ly, 1, axis=2)) / (2*dk)
    sig_xx = float(np.sum(2.0 * np.mean(df_s * vx_b * lx, axis=(1, 2))))
    sig_xy = float(np.sum(-np.mean(df_s * tau_s * (vx_b*(vx_b*dly_dy - vy_b*dly_dx) +
                                                   vy_b*(vy_b*dlx_dx - vx_b*dlx_dy)), axis=(1, 2))))
    a_m, c_m = a_A * 1e-10, c_A * 1e-10
    R_H_flex = ((a_m*a_m*0.5*c_m) / E_CHG) * 1e9 * (sig_xy / (sig_xx**2))
    wp2_flex = (E_CHG / (EPS0 * 0.5 * c_m)) * float(np.sum(2.0 * np.mean(df_s * vx_b**2, axis=(1, 2))))
    occ_b = 2.0 * np.mean(1.0 / (np.exp(np.clip(E_b/T, -60, 60)) + 1.0), axis=(1, 2))
    F_sc = PHI0 / (a_m * a_m) * 1e-3

    Us8, _ = build_Us_Uc_8(U, J)
    I8 = np.eye(8)[None, None, None, :, :]
    chi0_h = res['chi0_half']
    chi_s_h = np.linalg.solve(I8 - chi0_h @ Us8, chi0_h)
    cs0 = chi_s_h[0, 0, 0].real
    chi_q0 = float(np.sum(cs0[np.ix_([0,3,4,7],[0,3,4,7])]))
    h = Nw // 2
    wt = np.empty(h + 1)
    wt[0] = 1.0
    wt[1:h] = 2.0 * np.where(np.arange(1, h) % 2 == 0, 1.0, -1.0)
    wt[h] = 1.0 if h % 2 == 0 else -1.0
    cs_mid = T * np.tensordot(wt, np.mean(chi_s_h, axis=(1, 2)).real, axes=(0, 0))
    T1T_xx = float((cs_mid[0,0] + cs_mid[4,4]) / (np.pi * T * T))
    T1T_zz = float((cs_mid[3,3] + cs_mid[7,7]) / (np.pi * T * T))
    T1T_zz_int = float((cs_mid[3,7] + cs_mid[7,3]) / (np.pi * T * T))
    return dict(
        R_H=R_H_flex, wp=float(np.sqrt(max(wp2_flex, 0.0))),
        p_g=float(2.0 - occ_b[0]),
        F=(float((occ_b[1]/2)*F_sc), float(((2-occ_b[2])/2)*F_sc), float(((2-occ_b[0])/2)*F_sc)),
        chi0=chi_q0, T1T_xx=T1T_xx, T1T_zz=T1T_zz, T1T_zz_int=T1T_zz_int,
        R_NMR=T1T_zz / max(T1T_xx, 1e-9)
    )

# ==============================================================================
# 4. WORKER FUNCTIONS FOR SINGLE-POOL ASYNC PIPELINE
# ==============================================================================
def yigao_worker(_):
    t0 = time.time()
    Nk_b, Nw_b, T_b = 32, 512, 0.007
    Hk_h, _, _ = build_Hk(WANG_HSE, Nk_b)
    Eh, Uh = np.linalg.eigh(Hk_h)
    G0h = build_G_w_sym(Hk_h, np.zeros((Nw_b, Nk_b, Nk_b, 4, 4), dtype=np.complex128), 0.0, T_b, Nw_b)
    G0h_rt, _, nh0 = G_kw_to_rtau_real(G0h, Eh, Uh, 0.0, T_b)
    chi0h = compute_chi0_half(G0h_rt, T_b)
    Us1_yg, _ = build_Us_Uc_8(1.0, 1.0/6.0)
    Uc_yg = float(1.0 / np.linalg.eigvals(chi0h[0] @ Us1_yg).real.max())
    ls_17, as_17 = solve_eliashberg_krylov(G0h, chi0h, 1.70, 1.70/6.0, T_b, sym="A1g", m_kry=10)
    ld1_17, _    = solve_eliashberg_krylov(G0h, chi0h, 1.70, 1.70/6.0, T_b, sym="B1g", m_kry=10)
    ld2_17, _    = solve_eliashberg_krylov(G0h, chi0h, 1.70, 1.70/6.0, T_b, sym="B2g", m_kry=10)
    return dict(nh0=nh0, Uc=Uc_yg, alpha_s=as_17, s=ls_17, d1=ld1_17, d2=ld2_17, dt=time.time()-t0)

def flex_worker(job):
    tag, par, U, J, T, Nk, Nw, sch, a_A, c_A, do_rpa, do_d2, return_sig, mix_v = job
    t0 = time.time()
    out = dict(tag=tag, scheme=sch, T=T, Nk=Nk, Nw=Nw)
    if do_rpa:
        Hk, _, _ = build_Hk(par, Nk)
        E0, U0 = np.linalg.eigh(Hk)
        mu0 = find_bare_mu(E0, T, 3.0)
        G0 = build_G_w_sym(Hk, np.zeros((Nw, Nk, Nk, 4, 4), dtype=np.complex128), mu0, T, Nw)
        G0_rt, _, _ = G_kw_to_rtau_real(G0, E0, U0, mu0, T)
        chi0_b = compute_chi0_half(G0_rt, T)
        Us1, _ = build_Us_Uc_8(1.0, 0.1)
        Uc_b = float(1.0 / np.linalg.eigvals(chi0_b[0] @ Us1).real.max())
        Ua = 0.88 * Uc_b
        rpa_s, _  = solve_eliashberg_krylov(G0, chi0_b, Ua, 0.1*Ua, T, sym="A1g", m_kry=9)
        rpa_d1, _ = solve_eliashberg_krylov(G0, chi0_b, Ua, 0.1*Ua, T, sym="B1g", m_kry=9)
        fs_s, fs_d1, fs_d2 = solve_static_fs_rpa(par, Ua, 0.1*Ua, T=T, Nk=32, target_n=3.0)
        out['rpa'] = (rpa_s, rpa_d1)
        out['fs']  = (fs_s, fs_d1, fs_d2)
    res = run_flex(par, U, J, T=T, Nk=Nk, Nw=Nw, target_n=3.0, scheme=sch, max_iter=45, mix=mix_v, tol=6e-4, m_diis=5)
    ls, a_s = solve_eliashberg_krylov(res['G_w'], res['chi0_half'], U, J, T, sym="A1g", m_kry=9)
    ld1, _  = solve_eliashberg_krylov(res['G_w'], res['chi0_half'], U, J, T, sym="B1g", m_kry=9)
    ld2 = solve_eliashberg_krylov(res['G_w'], res['chi0_half'], U, J, T, sym="B2g", m_kry=9)[0] if do_d2 else np.nan
    obs = compute_flex_observables(par, res, U, J, T, Nk_fine=160, a_A=a_A, c_A=c_A)
    out.update(
        conv=res['converged'], iters=res['iters'], alpha_s=a_s,
        Eg_bare=res['Eg_bare_M']*1e3, Eg_pole=res['Eg_pole_M']*1e3, Eg_qp=res['Eg_qp_M']*1e3,
        ReS_intra=res['Re_Sig_z_intra_M']*1e3, ReS_inter=res['Re_Sig_z_inter_M']*1e3,
        Z_g=res['Z_gamma_M'], s=ls, d1=ld1, d2=ld2, obs=obs, dt=time.time()-t0
    )
    if return_sig:
        out['Sigma_w'] = res['Sigma_w']
        out['mu'] = res['mu']
    return out

def warm32_worker(job):
    tag, par, U, J, T, sch, Sig_c, mu_c = job
    t0 = time.time()
    Sig0 = warm_interp_sigma(Sig_c, 512, 32)
    res = run_flex(par, U, J, T=T, Nk=32, Nw=512, target_n=3.0, scheme=sch,
                   max_iter=20, mix=0.40, tol=8e-4, m_diis=4, init_sigma=Sig0, init_mu=mu_c)
    ls, a_s = solve_eliashberg_krylov(res['G_w'], res['chi0_half'], U, J, T, sym="A1g", m_kry=8)
    ld1, _  = solve_eliashberg_krylov(res['G_w'], res['chi0_half'], U, J, T, sym="B1g", m_kry=8)
    obs = compute_flex_observables(par, res, U, J, T, Nk_fine=160)
    return dict(tag=tag, scheme=sch, T=T, Nk=32, Nw=512, conv=res['converged'], iters=res['iters'],
                alpha_s=a_s, Eg_bare=res['Eg_bare_M']*1e3, Eg_qp=res['Eg_qp_M']*1e3,
                ReS_inter=res['Re_Sig_z_inter_M']*1e3, Z_g=res['Z_gamma_M'],
                s=ls, d1=ld1, obs=obs, dt=time.time()-t0)

# ==============================================================================
# 5. MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    t_start = time.time()

    print("================================================================================", flush=True)
    print("SECTION 1: EXACT ANALYTICAL IDENTITIES & PUBLISHED TB PROVENANCE CHECKS", flush=True)
    print("================================================================================", flush=True)
    U_t, J_t = 3.0, 0.5; Up_t = U_t - 2*J_t; Jp_t = J_t
    W = np.zeros((2,2,2,2))
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for d in range(2):
                    if a==b==c==d: W[a,b,c,d] = U_t
                    elif a==c and b==d and a!=b: W[a,b,c,d] = Up_t
                    elif a==d and b==c and a!=b: W[a,b,c,d] = J_t
                    elif a==b and c==d and a!=c: W[a,b,c,d] = Jp_t
    rng = np.random.default_rng(42)
    Gp = rng.normal(size=(2,2)); Gp = 0.5*(Gp + Gp.T)
    Gm = rng.normal(size=(2,2)); Gm = 0.5*(Gm + Gm.T)
    Sig2_exact = np.zeros((2,2))
    for i in range(2):
        for j in range(2):
            Sig2_exact[i,j] = (-2.0*np.einsum('bcd,aef,ca,de,fb->', W[i], W[:,:,j,:], Gp, Gp, Gm)
                               +1.0*np.einsum('bcd,aef,ce,da,fb->', W[i], W[:,:,j,:], Gp, Gp, Gm))
    chi0_2 = np.zeros((4,4)); Us_2 = np.zeros((4,4)); Uc_2 = np.zeros((4,4))
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for d in range(2):
                    I, J_ = 2*a+b, 2*c+d
                    chi0_2[I,J_] = -Gp[b,d]*Gm[c,a]
                    if a==b==c==d: Us_2[I,J_] = Uc_2[I,J_] = U_t
                    elif a==b and c==d and a!=c: Us_2[I,J_] = J_t; Uc_2[I,J_] = 2*Up_t - J_t
                    elif a==c and b==d and a!=b: Us_2[I,J_] = Up_t; Uc_2[I,J_] = -Up_t + 2*J_t
                    elif a==d and b==c and a!=b: Us_2[I,J_] = Uc_2[I,J_] = Jp_t
    V2_exact = (0.5*(Us_2 @ chi0_2 @ Us_2) + 0.5*(Uc_2 @ chi0_2 @ Uc_2)).reshape(2,2,2,2)
    V2_naive = (0.75*(Us_2 @ chi0_2 @ Us_2) + 0.25*(Uc_2 @ chi0_2 @ Uc_2)).reshape(2,2,2,2)
    err_wick2 = np.max(np.abs(np.einsum('icaj,ca->ij', V2_exact, Gp) - Sig2_exact))
    err_naive = np.max(np.abs(np.einsum('icaj,ca->ij', V2_naive, Gp) - Sig2_exact))
    assert err_wick2 < 1e-14 and err_naive > 1.0
    V1_s = (0.5*(Us_2 + Uc_2)).reshape(2,2,2,2)
    F_t = np.array([[0.3, 0.7], [0.7, 0.5]])
    Phi1 = -np.einsum('icdj,cd->ij', V1_s, F_t)
    err_pair1 = max(abs(Phi1[0,0] - (-U_t*0.3 - Jp_t*0.5)), abs(Phi1[0,1] - (-(Up_t + J_t)*0.7)))
    assert err_pair1 < 1e-14
    sq = dict(t1x=-0.5, t1z=-0.1, t2x=0.0, t2z=0.0, t3=0.0, t4=0.0, tpx=0.0, tpz=0.0, ex=0.0, ez=50.0)
    r_e = compute_boltzmann_probes(sq, T_K=50.0, target_n=0.2, Nk=256)
    r_0 = compute_boltzmann_probes(sq, T_K=50.0, target_n=2.0, Nk=256)
    r_h = compute_boltzmann_probes(sq, T_K=50.0, target_n=3.8, Nk=256)
    assert r_e['R_H'] < -4.0 and abs(r_0['R_H']) < 1e-10 and r_h['R_H'] > 4.0
    print(f"  [PASS] Kanamori 2nd-order FLEX Wick error = {err_wick2:.2e} (naive 3/4S+1/4C error = {err_naive:.2f})")
    print(f"  [PASS] Kanamori 1st-order singlet pairing vertex error = {err_pair1:.2e}")
    print(f"  [PASS] 1-band square-lattice Hall sign: n=0.1 -> R_H={r_e['R_H']:+.3f}, n=1.0 -> {r_0['R_H']:+.1e}, n=1.9 -> {r_h['R_H']:+.3f} mm3/C")
    for name, par in [("Luo2023_GGA (2305.15564)", LUO_GGA), ("Wang2025_HSE06 (2412.20465)", WANG_HSE)]:
        Hk, _, _ = build_Hk(par, 128)
        E, _ = np.linalg.eigh(Hk)
        n0 = 8.0 * np.mean(E < 0.0)
        mu3 = find_bare_mu(E, 0.001, 3.0)
        eg0 = par['ez'] + par['tpz'] - 4*par['t1z'] + 4*par['t2z']
        print(f"  [TB] {name:28s}: n(mu=0)={n0:.4f}, mu(n=3)={mu3:+.4f} eV | Eg(M,mu=0)={eg0*1e3:+.1f} meV, Eg(M)-mu={(eg0-mu3)*1e3:+.1f} meV")

    print("\n================================================================================", flush=True)
    print("SECTION 2: STOICHIOMETRIC BULK HALL-SIGN THEOREM (BOLTZMANN, Nk=256, T=100 K)", flush=True)
    print("================================================================================", flush=True)
    print("  Path 2 (CDMFT interlayer |t_perp^z| path on Luo GGA, n=3.0):")
    for tpz in [-0.635, -0.70, -0.80, -0.90, -1.00, -1.20]:
        p = dict(LUO_GGA); p['tpz'] = tpz
        r1 = compute_boltzmann_probes(p, gz_gx=1.0, zz_zx=1.0)
        r4 = compute_boltzmann_probes(p, gz_gx=4.0, zz_zx=0.5)
        if r1['Eg_meV'] < 0:
            assert r1['R_H'] < -0.10 and r4['R_H'] < -0.20
        print(f"    tpz={tpz:6.3f} eV | Eg={r1['Eg_meV']:+6.1f} meV, p_g={r1['p_gamma']:.3f} | R_H(unif)={r1['R_H']:+.4f}, R_H(Gz/Gx=4)={r4['R_H']:+.4f} mm3/C | F=({r1['F_alpha']:.2f}, {r1['F_beta']:.2f}, {r1['F_gamma']:.2f}) kT | wp={r1['wp_eV']:.3f} eV")
    print("  Path 1 (Crystal-field dez path on Luo GGA) & Path 3 (GGA -> HSE06):")
    for dez in [-0.45, -0.65, -0.80]:
        p = dict(LUO_GGA); p['ez'] = LUO_GGA['ez'] + dez
        r1 = compute_boltzmann_probes(p, gz_gx=1.0, zz_zx=1.0)
        r4 = compute_boltzmann_probes(p, gz_gx=4.0, zz_zx=0.5)
        if r1['Eg_meV'] < 0:
            assert r1['R_H'] < -0.02 and r4['R_H'] < -0.25
        print(f"    dez={dez:+6.2f} eV | Eg={r1['Eg_meV']:+6.1f} meV, p_g={r1['p_gamma']:.3f} | R_H(unif)={r1['R_H']:+.4f}, R_H(Gz/Gx=4)={r4['R_H']:+.4f} mm3/C")
    for gz in [0.5, 1.0, 2.0, 4.0, 8.0]:
        assert compute_boltzmann_probes(WANG_HSE, gz_gx=gz, zz_zx=1.0)['R_H'] < 0.0
    for nt in [2.7, 2.8, 2.9, 3.0, 3.1]:
        assert compute_boltzmann_probes(WANG_HSE, target_n=nt, gz_gx=3.0, zz_zx=0.6)['R_H'] < -0.25
    r_h1 = compute_boltzmann_probes(WANG_HSE, gz_gx=1.0, zz_zx=1.0)
    r_h4 = compute_boltzmann_probes(WANG_HSE, gz_gx=4.0, zz_zx=0.5)
    r_l1 = compute_boltzmann_probes(LUO_GGA,  gz_gx=1.0, zz_zx=1.0)
    r_l4 = compute_boltzmann_probes(LUO_GGA,  gz_gx=4.0, zz_zx=0.5)
    assert r_l1['R_H'] > 0 and r_l4['R_H'] > 0 and r_h1['R_H'] < -0.08 and r_h4['R_H'] < -0.45
    print(f"    Luo GGA  (+145 meV): R_H(unif)={r_l1['R_H']:+.4f}, R_H(orb-sel 4)={r_l4['R_H']:+.4f} mm3/C | wz=(a:{r_l1['wz_alpha']:.3f}, b:{r_l1['wz_beta']:.3f}) | <v2>=(a:{r_l1['v2_alpha']:.3f}, b:{r_l1['v2_beta']:.3f}) | F=({r_l1['F_alpha']:.2f}, {r_l1['F_beta']:.2f}, {r_l1['F_gamma']:.2f}) kT")
    print(f"    Wang HSE (-268 meV): R_H(unif)={r_h1['R_H']:+.4f}, R_H(orb-sel 4)={r_h4['R_H']:+.4f} mm3/C | wz=(a:{r_h1['wz_alpha']:.3f}, b:{r_h1['wz_beta']:.3f}) | <v2>=(a:{r_h1['v2_alpha']:.3f}, b:{r_h1['v2_beta']:.3f}) | F=({r_h1['F_alpha']:.2f}, {r_h1['F_beta']:.2f}, {r_h1['F_gamma']:.2f}) kT")
    print("  [PASS] Stoichiometric Hall-Sign Theorem verified across all 3 paths, Gz/Gx >= 0.5, & doping n in [2.7, 3.1]!")

    print("\n================================================================================", flush=True)
    print("SECTION 3: PARALLEL BENCHMARK + 24x24 FLEX SUITE + PIPELINED 32x32, Nw=512 AUDIT", flush=True)
    print("================================================================================", flush=True)
    p_dez055 = dict(LUO_GGA); p_dez055['ez'] = LUO_GGA['ez'] - 0.55
    p_dez015 = dict(LUO_GGA); p_dez015['ez'] = LUO_GGA['ez'] - 0.15
    parent_jobs = [
        ("A_Luo_subRe",   LUO_GGA,  3.0, 0.3, 0.01, 24, 256, "sub_Re",     3.726, 19.746, True,  True,  True,  0.35),
        ("A_Luo_fulDyn",  LUO_GGA,  3.0, 0.3, 0.01, 24, 256, "full_dyn",   3.726, 19.746, False, True,  True,  0.35),
        ("B_s1.0_sub",    WANG_HSE, 3.0, 0.3, 0.01, 24, 256, "sub_Re",     3.726, 19.746, True,  True,  True,  0.35),
        ("B_s1.0_ful",    WANG_HSE, 3.0, 0.3, 0.01, 24, 256, "full_dyn",   3.726, 19.746, False, True,  True,  0.35),
    ]
    other_jobs = [
        ("A_Luo_inter",       LUO_GGA,  3.0, 0.3, 0.0100, 24, 256, "interlayer", 3.726, 19.746, False, True,  False, 0.35),
        ("A_Luo_HFdyn",       LUO_GGA,  3.0, 0.3, 0.0100, 24, 256, "HF_dyn",     3.726, 19.746, False, True,  False, 0.35),
        ("P1_dez055_sub",     p_dez055, 3.0, 0.3, 0.0100, 24, 256, "sub_Re",     3.726, 19.746, False, False, False, 0.25),
        ("P1_dez015_ful",     p_dez015, 3.0, 0.3, 0.0100, 24, 256, "full_dyn",   3.726, 19.746, False, False, False, 0.35),
        ("D_HSE_sub_T0.0070", WANG_HSE, 3.0, 0.3, 0.0070, 24, 256, "sub_Re",     3.726, 19.746, False, False, False, 0.35),
        ("D_HSE_ful_T0.0070", WANG_HSE, 3.0, 0.3, 0.0070, 24, 256, "full_dyn",   3.726, 19.746, False, False, False, 0.35),
        ("D_HSE_sub_T0.0150", WANG_HSE, 3.0, 0.3, 0.0150, 24, 256, "sub_Re",     3.726, 19.746, False, False, False, 0.35),
        ("D_HSE_ful_T0.0150", WANG_HSE, 3.0, 0.3, 0.0150, 24, 256, "full_dyn",   3.726, 19.746, False, False, False, 0.35),
        ("D_Luo_sub_T0.0085", LUO_GGA,  3.0, 0.3, 0.0085, 24, 256, "sub_Re",     3.726, 19.746, False, False, False, 0.35),
        ("D_Luo_sub_T0.0150", LUO_GGA,  3.0, 0.3, 0.0150, 24, 256, "sub_Re",     3.726, 19.746, False, False, False, 0.35),
        ("D_Luo_ful_T0.0085", LUO_GGA,  3.0, 0.3, 0.0085, 24, 256, "full_dyn",   3.726, 19.746, False, False, False, 0.35),
        ("D_Luo_ful_T0.0150", LUO_GGA,  3.0, 0.3, 0.0150, 24, 256, "full_dyn",   3.726, 19.746, False, False, False, 0.35),
    ]
    for s_val in [0.2, 0.6]:
        p = {k: (1-s_val)*LUO_GGA[k] + s_val*WANG_HSE[k] for k in TB_KEYS}
        other_jobs.append((f"B_s{s_val:.1f}_sub", p, 3.0, 0.3, 0.01, 24, 256, "sub_Re",   3.726, 19.746, True,  False, False, 0.35))
        other_jobs.append((f"B_s{s_val:.1f}_ful", p, 3.0, 0.3, 0.01, 24, 256, "full_dyn", 3.726, 19.746, False, False, False, 0.35))
    for tpz in [-1.15, -1.30, -2.20]:
        p = dict(WANG_HSE); p['tpz'] = tpz
        other_jobs.append((f"C_HSE_tpz{tpz:.2f}", p, 3.0, 0.3, 0.01, 24, 256, "sub_Re", 3.726, 19.746, False, False, False, 0.35))
    for P in [14.1, 90.0]:
        par_p, a_p, c_p = JIANG_PRESSURE[P]
        other_jobs.append((f"E_P{P:.1f}_sub", par_p, 3.0, 0.3, 0.01, 24, 256, "sub_Re",   a_p, c_p, False, False, False, 0.35))
        other_jobs.append((f"E_P{P:.1f}_ful", par_p, 3.0, 0.3, 0.01, 24, 256, "full_dyn", a_p, c_p, False, False, False, 0.35))

    t_p0 = time.time()
    rmap = {}
    cmap = {}
    with Pool(10) as pool:
        f_yg = pool.apply_async(yigao_worker, (None,))
        f_parents = {j[0]: pool.apply_async(flex_worker, (j,)) for j in parent_jobs}
        f_others  = {j[0]: pool.apply_async(flex_worker, (j,)) for j in other_jobs}
        f_warm = {}
        parent_done = set()
        while len(parent_done) < len(f_parents):
            for tag, fut in f_parents.items():
                if tag not in parent_done and fut.ready():
                    res = fut.get()
                    rmap[tag] = res
                    parent_done.add(tag)
                    if tag == "A_Luo_subRe":
                        f_warm[("Luo_GGA", "sub_Re")] = pool.apply_async(
                            warm32_worker, (("Luo_GGA", LUO_GGA, 3.0, 0.3, 0.01, "sub_Re", res['Sigma_w'], res['mu']),))
                    elif tag == "A_Luo_fulDyn":
                        f_warm[("Luo_GGA", "full_dyn")] = pool.apply_async(
                            warm32_worker, (("Luo_GGA", LUO_GGA, 3.0, 0.3, 0.01, "full_dyn", res['Sigma_w'], res['mu']),))
                    elif tag == "B_s1.0_sub":
                        f_warm[("Wang_HSE", "sub_Re")] = pool.apply_async(
                            warm32_worker, (("Wang_HSE", WANG_HSE, 3.0, 0.3, 0.01, "sub_Re", res['Sigma_w'], res['mu']),))
                    elif tag == "B_s1.0_ful":
                        f_warm[("Wang_HSE", "full_dyn")] = pool.apply_async(
                            warm32_worker, (("Wang_HSE", WANG_HSE, 3.0, 0.3, 0.01, "full_dyn", res['Sigma_w'], res['mu']),))
            time.sleep(0.15)
        yg = f_yg.get()
        for tag, fut in f_others.items():
            rmap[tag] = fut.get()
        for key, fut in f_warm.items():
            cmap[key] = fut.get()

    print(f"  Completed ALL {1 + len(rmap) + len(cmap)} parallel jobs (incl. 32x32, Nw=512) in {time.time()-t_p0:.1f}s!", flush=True)

    print("\n--- Published Benchmark: Yi Gao (2502.19840) Bare Matsubara RPA (32x32, Nw=512) ---")
    assert 1.85 < yg['Uc'] < 2.00 and yg['s'] > 1.0 and yg['s'] > yg['d1'] > yg['d2']
    print(f"  [PASS] Wang HSE06 (mu=0, n={yg['nh0']:.3f}, T=0.007 eV, J=U/6): U_c={yg['Uc']:.4f} eV | U=1.70 (a_s={yg['alpha_s']:.4f}): s+-={yg['s']:.4f}, d1={yg['d1']:.4f}, d2={yg['d2']:.4f}")

    print("\n--- Group A: Double-Counting Decomposition on Luo GGA (U=3.0, J=0.3, T=116 K) ---")
    for tag in ["A_Luo_subRe", "A_Luo_fulDyn", "A_Luo_inter", "A_Luo_HFdyn"]:
        r = rmap[tag]; o = r['obs']
        assert r['conv'], f"{tag} failed"
        print(f"  {tag:13s} ({r['iters']:2d}it): a_s={r['alpha_s']:.4f} Eg_qp={r['Eg_qp']:+6.1f} meV (p_g={o['p_g']:.3f}) ReS_int={r['ReS_inter']:+6.1f} Zg={r['Z_g']:.3f} | s+-={r['s']:.4f} d1={r['d1']:.4f} d2={r['d2']:.4f} | RH={o['R_H']:+.4f} R_NMR={o['R_NMR']:.2f}")
    assert rmap["A_Luo_subRe"]['ReS_inter'] < -300.0
    assert rmap["A_Luo_fulDyn"]['s'] > rmap["A_Luo_subRe"]['s']
    assert rmap["A_Luo_HFdyn"]['Eg_qp'] < 0.0 and rmap["A_Luo_HFdyn"]['s'] > rmap["A_Luo_subRe"]['s']

    print("\n--- Group B: 4-Method GGA -> HSE06 Lifshitz Phase Diagram (exact n=3.0, T=116 K) ---")
    print(f"  {'s':>4} {'Eg0':>6} | {'FS(s/d1/d2)':>17} | {'RPA88(s/d1)':>11} | {'subFLEX(Eg_qp, s/d1, RH, zz/xx)':>32} | {'fulFLEX(Eg_qp, s/d1, RH, zz/xx)':>32}")
    for s_val in [0.0, 0.2, 0.6, 1.0]:
        rs = rmap["A_Luo_subRe"] if s_val == 0.0 else rmap[f"B_s{s_val:.1f}_sub"]
        rf = rmap["A_Luo_fulDyn"] if s_val == 0.0 else rmap[f"B_s{s_val:.1f}_ful"]
        assert rs['conv'] and rf['conv']
        fs = rs['fs']; br = rs['rpa']; os_, of_ = rs['obs'], rf['obs']
        print(f"  {s_val:4.1f} {rs['Eg_bare']:+6.1f} | {fs[0]:5.2f}/{fs[1]:5.2f}/{fs[2]:5.2f} | {br[0]:5.2f}/{br[1]:5.2f} | "
              f"{rs['Eg_qp']:+6.1f} {rs['s']:5.3f}/{rs['d1']:5.3f} {os_['R_H']:+6.3f} {os_['R_NMR']:4.2f} | "
              f"{rf['Eg_qp']:+6.1f} {rf['s']:5.3f}/{rf['d1']:5.3f} {of_['R_H']:+6.3f} {of_['R_NMR']:4.2f}")
    p1s, p1f = rmap["P1_dez055_sub"], rmap["P1_dez015_ful"]
    assert p1s['conv'] and p1f['conv']
    print(f"  Path 1 domes (Luo_dez): sub_Re peak (dez=-0.55): Eg_qp={p1s['Eg_qp']:+5.1f} meV, s+-={p1s['s']:.4f} (d1={p1s['d1']:.4f}), RH={p1s['obs']['R_H']:+.3f}, R_NMR={p1s['obs']['R_NMR']:.2f}")
    print(f"                          full_dyn peak (dez=-0.15): Eg_qp={p1f['Eg_qp']:+5.1f} meV, s+-={p1f['s']:.4f} (d1={p1f['d1']:.4f}), RH={p1f['obs']['R_H']:+.3f}, R_NMR={p1f['obs']['R_NMR']:.2f}")
    assert rmap["B_s1.0_sub"]['fs'][0] < rmap["B_s1.0_sub"]['fs'][2]
    assert rmap["B_s1.0_sub"]['s'] > 1.10 and rmap["B_s1.0_sub"]['s'] > 1.5 * rmap["A_Luo_subRe"]['s']
    assert rmap["B_s0.2_ful"]['s'] > rmap["A_Luo_fulDyn"]['s'] and rmap["B_s0.2_ful"]['s'] > rmap["B_s1.0_ful"]['s']
    assert rmap["B_s1.0_sub"]['obs']['R_H'] < -0.15 and rmap["B_s1.0_ful"]['obs']['R_H'] < -0.25
    assert rmap["B_s1.0_sub"]['obs']['R_NMR'] / rmap["B_s1.0_ful"]['obs']['R_NMR'] > 30.0

    print("\n--- Group C: Deep HSE06 Critical Submersion Depth (sub_Re FLEX, T=116 K) ---")
    for tag in ["B_s1.0_sub", "C_HSE_tpz-1.15", "C_HSE_tpz-1.30", "C_HSE_tpz-2.20"]:
        r = rmap[tag]; o = r['obs']
        assert r['conv']
        print(f"  {tag:15s}: Eg0={r['Eg_bare']:+7.1f} -> Eg_qp={r['Eg_qp']:+7.1f} meV (Zg={r['Z_g']:.3f}) | s+-={r['s']:.4f} d1={r['d1']:.4f} | RH={o['R_H']:+.3f} T1T_zz={o['T1T_zz']:5.2f} R_NMR={o['R_NMR']:.2f}")
    r1, r2 = rmap["C_HSE_tpz-1.15"], rmap["C_HSE_tpz-1.30"]
    assert r1['s'] > 1.0 > r2['s']
    eg_qp_crit = r1['Eg_qp'] + (1.0 - r1['s']) * (r2['Eg_qp'] - r1['Eg_qp']) / (r2['s'] - r1['s'])
    eg_b_crit  = r1['Eg_bare'] + (1.0 - r1['s']) * (r2['Eg_bare'] - r1['Eg_bare']) / (r2['s'] - r1['s'])
    print(f"  => Critical depth for lambda_s+-(116 K) = 1.00: Eg_qp^crit = {eg_qp_crit:.1f} meV (Eg_bare^crit = {eg_b_crit:.1f} meV)")
    assert -185.0 < eg_qp_crit < -150.0

    print("\n--- Group D: Temperature Scaling, FLEX T_c, & Low-T d_{x^2-y^2} Takeover ---")
    def tc_fit(name, pts):
        Ts = np.array([t for t, _, _ in pts])
        ls = np.array([s for _, s, _ in pts])
        ld = np.array([d for _, _, d in pts])
        bs, as_ = np.polyfit(np.log(Ts), ls, 1)
        bd, ad  = np.polyfit(np.log(Ts), ld, 1)
        tc_s = np.exp((1.0 - as_) / bs) / KB_EV
        tc_d = np.exp((1.0 - ad) / bd) / KB_EV
        print(f"  {name:8s}: " + " | ".join(f"{t/KB_EV:5.1f}K: s={s:.4f}, d1={d:.4f}" for t, s, d in pts))
        print(f"            => log-T fit: T_c(s+-) = {tc_s:.1f} K, T_c(d_x2-y2) = {tc_d:.1f} K")
        return tc_s, tc_d

    for tag in ["D_HSE_sub_T0.0070","D_HSE_ful_T0.0070","D_HSE_sub_T0.0150","D_HSE_ful_T0.0150","D_Luo_sub_T0.0085","D_Luo_ful_T0.0085","D_Luo_sub_T0.0150","D_Luo_ful_T0.0150"]:
        assert rmap[tag]['conv'], f"{tag} failed"
    tc_hs, _ = tc_fit("HSE_sub", [(0.007, rmap["D_HSE_sub_T0.0070"]['s'], rmap["D_HSE_sub_T0.0070"]['d1']),
                                  (0.010, rmap["B_s1.0_sub"]['s'], rmap["B_s1.0_sub"]['d1']),
                                  (0.015, rmap["D_HSE_sub_T0.0150"]['s'], rmap["D_HSE_sub_T0.0150"]['d1'])])
    tc_hf, _ = tc_fit("HSE_ful", [(0.007, rmap["D_HSE_ful_T0.0070"]['s'], rmap["D_HSE_ful_T0.0070"]['d1']),
                                  (0.010, rmap["B_s1.0_ful"]['s'], rmap["B_s1.0_ful"]['d1']),
                                  (0.015, rmap["D_HSE_ful_T0.0150"]['s'], rmap["D_HSE_ful_T0.0150"]['d1'])])
    tc_ls, _ = tc_fit("Luo_sub", [(0.0085, rmap["D_Luo_sub_T0.0085"]['s'], rmap["D_Luo_sub_T0.0085"]['d1']),
                                  (0.010, rmap["A_Luo_subRe"]['s'], rmap["A_Luo_subRe"]['d1']),
                                  (0.015, rmap["D_Luo_sub_T0.0150"]['s'], rmap["D_Luo_sub_T0.0150"]['d1'])])
    tc_lf, _ = tc_fit("Luo_ful", [(0.0085, rmap["D_Luo_ful_T0.0085"]['s'], rmap["D_Luo_ful_T0.0085"]['d1']),
                                  (0.010, rmap["A_Luo_fulDyn"]['s'], rmap["A_Luo_fulDyn"]['d1']),
                                  (0.015, rmap["D_Luo_ful_T0.0150"]['s'], rmap["D_Luo_ful_T0.0150"]['d1'])])
    print(f"  HSE_sub thermal squeezing: Z_g(174.1K->81.2K) = {rmap['D_HSE_sub_T0.0150']['Z_g']:.3f} -> {rmap['D_HSE_sub_T0.0070']['Z_g']:.3f}, Eg_qp = {rmap['D_HSE_sub_T0.0150']['Eg_qp']:+.1f} -> {rmap['D_HSE_sub_T0.0070']['Eg_qp']:+.1f} meV")
    assert tc_hs > 150.0 and tc_lf > tc_ls and tc_hf < 5.0
    assert rmap["D_HSE_ful_T0.0070"]['d1'] > rmap["D_HSE_ful_T0.0070"]['s']

    print("\n--- Group E: Jiang et al. (2409.17861) Bulk High-Pressure Series (U=3.0, J=0.3, T=116 K) ---")
    for P in [14.1, 90.0]:
        rs, rf = rmap[f"E_P{P:.1f}_sub"], rmap[f"E_P{P:.1f}_ful"]
        assert rs['conv'] and rf['conv']
        print(f"  P={P:4.1f} GPa (Eg0={rs['Eg_bare']:+5.1f}) | subRe: s+-={rs['s']:.4f} Zg={rs['Z_g']:.3f} RH={rs['obs']['R_H']:+.4f} R_NMR={rs['obs']['R_NMR']:.2f} | "
              f"full: Eg_qp={rf['Eg_qp']:+5.1f} ReS_int={rf['ReS_inter']:+6.1f} s+-={rf['s']:.4f} RH={rf['obs']['R_H']:+.4f} R_NMR={rf['obs']['R_NMR']:.2f}")
    assert rmap["E_P14.1_sub"]['obs']['R_H'] > 0.0 and rmap["E_P14.1_ful"]['obs']['R_H'] < 0.0
    assert rmap["E_P90.0_sub"]['s'] > rmap["E_P14.1_sub"]['s']

    print("\n--- Group F: High-Resolution Convergence Audit (Nk=32, Nw=512) & 4-Probe Discriminant Matrix ---")
    for key in [("Luo_GGA", "sub_Re"), ("Luo_GGA", "full_dyn"), ("Wang_HSE", "sub_Re"), ("Wang_HSE", "full_dyn")]:
        r = cmap[key]; o = r['obs']
        assert r['conv'], f"32x32 {key} failed"
        print(f"  {key[0]:9s} {key[1]:8s} (32x32, Nw=512, {r['iters']:2d}it): a_s={r['alpha_s']:.4f} Eg_qp={r['Eg_qp']:+6.1f} ReS_int={r['ReS_inter']:+6.1f} Zg={r['Z_g']:.3f} | "
              f"s+-={r['s']:.4f} d1={r['d1']:.4f} | RH={o['R_H']:+.4f} wp={o['wp']:.3f} T1T_zz={o['T1T_zz']:5.2f} T1T_int={o['T1T_zz_int']:+6.2f} R_NMR={o['R_NMR']:.2f} F=({o['F'][0]:.2f},{o['F'][1]:.2f},{o['F'][2]:.2f})")
    assert cmap[("Wang_HSE", "sub_Re")]['s'] > 1.05
    assert cmap[("Wang_HSE", "sub_Re")]['s'] > 1.5 * cmap[("Luo_GGA", "sub_Re")]['s']
    assert cmap[("Wang_HSE", "full_dyn")]['s'] < 0.60 and cmap[("Wang_HSE", "full_dyn")]['obs']['R_NMR'] < 0.10
    assert cmap[("Wang_HSE", "sub_Re")]['obs']['R_H'] < -0.18 and cmap[("Luo_GGA", "full_dyn")]['obs']['R_H'] < -0.05
    assert cmap[("Wang_HSE", "sub_Re")]['obs']['R_NMR'] / cmap[("Wang_HSE", "full_dyn")]['obs']['R_NMR'] > 20.0

    print(f"\nALL VERIFICATION CHECKS PASSED! Total wall time: {time.time()-t_start:.1f}s", flush=True)

if __name__ == "__main__":
    main()
