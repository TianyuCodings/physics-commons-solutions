"""
Self-contained verification script for Physics Commons problem PC-002654:
"Parameter scaling and temporal evolution of kinetic relative entropy
 during magnetic reconnection"

Requirements: Python 3 stdlib + numpy + scipy ONLY; no network; no external files.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import time
import numpy as np
from scipy.fft import rfft, irfft, dst, idst
from scipy.integrate import quad
from scipy.spatial import cKDTree
from scipy.special import digamma, erfcx


# =============================================================================
# PART 1: EXACT THREE-WAY PYTHAGOREAN KL DECOMPOSITION
# =============================================================================

def verify_part1_pythagorean():
    print("=" * 78)
    print("PART 1: Exact Three-Way Pythagorean Decomposition of s_{s,rel}/n_s")
    print("=" * 78)
    # 1a. General non-gyrotropic 3D Gaussian: exact identity s_rel = s_aniso + s_agyro, s_HO = 0
    A = np.array([[2.0, 0.5, 0.0], [0.5, 1.2, 0.3], [0.0, 0.3, 0.7]])
    C = A @ A.T
    b = np.array([1.0, 0.0, 0.0])
    T = np.trace(C) / 3.0
    T_par = float(b @ C @ b)
    T_perp = 0.5 * (np.trace(C) - T_par)
    detC = float(np.linalg.det(C))
    s_gauss = -0.5 * np.log((T ** 3) / detC)
    s_aniso = -0.5 * np.log((T ** 3) / (T_par * T_perp ** 2))
    s_agyro = -0.5 * np.log((T_par * T_perp ** 2) / detC)
    err_3way = abs(s_gauss - (s_aniso + s_agyro))
    assert s_aniso <= 0.0 and s_agyro <= 0.0 and err_3way < 1e-14
    print(f"  [1a] Agyrotropic 3D Gaussian: s_Gauss={s_gauss:.6f} = s_aniso({s_aniso:.6f}) + s_agyro({s_agyro:.6f}), err={err_3way:.2e}")

    # 1b. Two counter-streaming Maxwellian beams (M = u_b / v_th = 2.5)
    M = 2.5
    f1d = lambda x: 0.5 / np.sqrt(2.0 * np.pi) * (np.exp(-0.5 * (x - M) ** 2) + np.exp(-0.5 * (x + M) ** 2))
    h1d, _ = quad(lambda x: -f1d(x) * np.log(max(f1d(x), 1e-300)), -16.0, 16.0, limit=200)
    s_ho_beam = h1d - 0.5 * np.log(2.0 * np.pi * np.e * (1.0 + M ** 2))
    T_b = (3.0 + M ** 2) / 3.0
    s_aniso_beam = -0.5 * np.log((T_b ** 3) / (1.0 + M ** 2))
    s_rel_beam = s_aniso_beam + s_ho_beam
    # Direct 1D+2D KL integral vs Maxwellian f_M(T_b):
    h_tot_beam = h1d + np.log(2.0 * np.pi * np.e)
    h_M_beam = 1.5 * np.log(2.0 * np.pi * np.e * T_b)
    err_beam = abs((h_tot_beam - h_M_beam) - s_rel_beam)
    assert s_ho_beam < 0.0 and err_beam < 1e-13
    print(f"  [1b] 2-Beam (M=2.5): s_rel={s_rel_beam:.6f} = s_aniso({s_aniso_beam:.6f}) + s_HO({s_ho_beam:.6f}), err={err_beam:.2e}")

    # 1c. Two-temperature isotropic asymmetric mixture (eta1=0.75, T1=1; eta2=0.25, T2=6) -> s_Gauss=0, pure s_HO!
    eta1, T1, T2 = 0.75, 1.0, 6.0
    eta2 = 1.0 - eta1
    T_mix = eta1 * T1 + eta2 * T2
    def f_r(v):
        f = (eta1 * (2 * np.pi * T1) ** (-1.5) * np.exp(-0.5 * v ** 2 / T1)
             + eta2 * (2 * np.pi * T2) ** (-1.5) * np.exp(-0.5 * v ** 2 / T2))
        return -4.0 * np.pi * v ** 2 * f * np.log(max(f, 1e-300))
    h_mix, _ = quad(f_r, 0.0, 35.0, limit=200)
    s_rel_mix = h_mix - 1.5 * np.log(2.0 * np.pi * np.e * T_mix)
    jensen_bound = 1.5 * np.log(T_mix / (T1 ** eta1 * T2 ** eta2))
    assert s_rel_mix < -0.25 and abs(s_rel_mix) <= jensen_bound + (-eta1 * np.log(eta1) - eta2 * np.log(eta2))
    print(f"  [1c] 2-Temp Iso Mix: s_rel=s_HO={s_rel_mix:.6f} (s_Gauss=0; thermal-mix bound={jensen_bound:.6f})")

    # 1d. Egedal trapped-passing distribution (Liang et al. JPP 2020 Eqs. 3.16-3.22)
    def egedal_decomp(b_rat, Phi):
        sqP = np.sqrt(Phi)
        om = max(1.0 - b_rat, 1e-12)
        sqPb = np.sqrt(Phi / om)
        nr = 2.0 * b_rat * np.sqrt(Phi / np.pi) + erfcx(sqP) - (om ** 1.5) * erfcx(sqPb)
        G = (2.0 * b_rat * np.sqrt(Phi / np.pi) + (1.0 - 2.0 * Phi / 3.0) * erfcx(sqP)
             - np.sqrt(om) * (om - 2.0 * Phi / 3.0) * erfcx(sqPb))
        Tpar = (erfcx(sqP) + 2.0 * b_rat * (2.0 - b_rat + 2.0 * Phi / 3.0) * np.sqrt(Phi / np.pi)
                - (om ** 2.5) * erfcx(sqPb)) / nr
        Tperp = (erfcx(sqP) + b_rat * (3.0 * b_rat - 1.0) * np.sqrt(Phi / np.pi)
                 + (om ** 1.5) * (Phi * b_rat / om - (1.5 * b_rat + 1.0)) * erfcx(sqPb)) / nr
        Teff = (2.0 * Tperp + Tpar) / 3.0
        mbar = 1.0 - G / nr + np.log(Teff / (nr ** (2.0 / 3.0)))
        s_rel = -1.5 * mbar
        s_an = -0.5 * np.log((Teff ** 3) / (Tpar * Tperp ** 2))
        return mbar, s_rel, s_an, s_rel - s_an, Tpar / Tperp

    # Verify Liang et al. JPP 2020 Table 1 exact benchmarks:
    mbar_eg, sr_eg, sa_eg, sho_eg, anis_eg = egedal_decomp(0.57, 0.88)
    assert abs(mbar_eg - 0.151) < 0.005
    # Liang Table 1 Electron Beam (m_e/m_i = 1/25 = 0.04; n1=0.0457, u1=2.455, T1=0.0350; n2=0.114, u2=-1.80, T2=0.0534):
    m_e_l = 1.0 / 25.0
    n1b, u1b, T1b, n2b, u2b, T2b = 0.0457, 2.455, 0.0350, 0.114, -1.80, 0.0534
    nb = n1b + n2b
    Tb_l = (m_e_l * n1b * n2b / (3.0 * nb ** 2)) * (u1b - u2b) ** 2 + (n1b * T1b + n2b * T2b) / nb
    mbar_beam_l = np.log((Tb_l / nb ** (2 / 3)) / ((T1b / n1b ** (2 / 3)) ** (n1b / nb) * (T2b / n2b ** (2 / 3)) ** (n2b / nb)))
    assert abs(Tb_l - 0.0974) < 0.001 and abs(mbar_beam_l - 0.323) < 0.003
    # Liang Table 1 Bi-Maxwellian (Tperp=0.197, Tpar=0.425):
    Tperp_l, Tpar_l = 0.197, 0.425
    mbar_bim_l = np.log(((2 * Tperp_l + Tpar_l) / 3.0) / (Tperp_l ** (2 / 3) * Tpar_l ** (1 / 3)))
    assert abs(mbar_bim_l - 0.0700) < 0.001
    print(f"  [1d] Liang et al. (JPP 2020) Table 1 reproduced: Egedal={mbar_eg:.4f} (pub 0.151), Beam={mbar_beam_l:.4f} (pub 0.323), Bi-M={mbar_bim_l:.4f} (pub 0.0700)")
    for b_r, Ph in [(0.70, 0.5), (0.50, 1.5), (0.30, 4.0), (0.15, 8.0)]:
        _, sr, sa, sh, tr = egedal_decomp(b_r, Ph)
        assert sh < 0.0 and sa < 0.0
        print(f"       Egedal (b={b_r:.2f}, Phi={Ph:3.1f}): Tpar/Tperp={tr:5.2f} | s_rel={sr:+.4f} = s_aniso({sa:+.4f}) + s_HO({sh:+.4f}) [HO={100*sh/sr:4.1f}%]")


# =============================================================================
# PART 2: EXACT COLLISIONLESS VLASOV GAUSSIAN-RATE IDENTITY
# =============================================================================

def verify_part2_vlasov_identity():
    print("\n" + "=" * 78)
    print("PART 2: Exact Collisionless Vlasov Gaussian-Rate Identity")
    print("  n_s dE_{s,Gauss}/dt = -Pi-D_s + div(q_s) - (P_s/2) Tr[P_s^{-1} (div Q_s)]")
    print("=" * 78)
    def gmm_moments(x):
        comps = [
            (0.65 + 0.15 * np.sin(x),
             np.array([0.4 + 0.3 * np.cos(x), 0.2 * np.sin(2 * x), -0.5 + 0.2 * np.cos(x)]),
             np.array([[1.4 + 0.3 * np.cos(x), 0.25 * np.sin(x), -0.15],
                       [0.25 * np.sin(x), 0.8 + 0.1 * np.sin(x), 0.2 * np.cos(x)],
                       [-0.15, 0.2 * np.cos(x), 1.1]])),
            (0.35 + 0.10 * np.cos(1.3 * x),
             np.array([-0.6 + 0.2 * np.sin(x), -0.3 * np.cos(x), 0.7 + 0.15 * np.sin(x)]),
             np.array([[0.7, -0.1 * np.cos(x), 0.2 * np.sin(x)],
                       [-0.1 * np.cos(x), 1.3 + 0.2 * np.cos(x), -0.15],
                       [0.2 * np.sin(x), -0.15, 0.6 + 0.1 * np.sin(x)]])),
        ]
        n = 0.0; M1 = np.zeros(3); M2 = np.zeros((3, 3)); M3 = np.zeros((3, 3, 3))
        for wk, mk, Sk in comps:
            n += wk; M1 += wk * mk; M2 += wk * (Sk + np.outer(mk, mk))
            for i in range(3):
                for j in range(3):
                    for k in range(3):
                        M3[i, j, k] += wk * (mk[i]*mk[j]*mk[k] + mk[i]*Sk[j, k] + mk[j]*Sk[i, k] + mk[k]*Sk[i, j])
        u = M1 / n
        P = M2 - n * np.outer(u, u)
        Q = np.zeros((3, 3, 3))
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    Q[i, j, k] = M3[i, j, k] - u[i]*P[j, k] - u[j]*P[i, k] - u[k]*P[i, j] - n*u[i]*u[j]*u[k]
        return n, u, P, Q

    x0 = 0.73; h = 1e-6; B = np.array([0.6, -0.4, 0.9])
    n0, u0, P0, Q0 = gmm_moments(x0)
    _, up, _, Qp = gmm_moments(x0 + h)
    _, um, _, Qm = gmm_moments(x0 - h)
    du_dx = (up - um) / (2 * h)
    dQ_dx = (Qp - Qm) / (2 * h)

    grad_u = np.zeros((3, 3)); grad_u[0, :] = du_dx
    div_u = du_dx[0]; div_Q = dQ_dx[0, :, :]
    P_grad_u = P0 @ grad_u
    eps = np.zeros((3, 3, 3))
    eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1.0
    eps[0, 2, 1] = eps[2, 1, 0] = eps[1, 0, 2] = -1.0
    PxB = np.einsum("jkl,ik,l->ij", eps, P0, B)
    dP_dt = -P0 * div_u - P_grad_u - P_grad_u.T - div_Q + PxB + PxB.T

    P_s = np.trace(P0) / 3.0
    dP_s_dt = np.trace(dP_dt) / 3.0
    P_inv = np.linalg.inv(P0)
    lhs = P_s * (-1.5 * dP_s_dt / P_s + 0.5 * np.trace(P_inv @ dP_dt))

    Pi = P0 - P_s * np.eye(3)
    D = 0.5 * (grad_u + grad_u.T) - (div_u / 3.0) * np.eye(3)
    Pi_D = -np.sum(Pi * D)
    div_q = 0.5 * np.trace(div_Q)
    rhs = -Pi_D + div_q - 0.5 * P_s * np.trace(P_inv @ div_Q)
    err = abs(lhs - rhs)
    assert err < 1e-14
    print(f"  LHS (n dE_Gauss/dt)  = {lhs:+.15e}")
    print(f"  RHS (-PiD + H_aniso) = {rhs:+.15e}")
    print(f"  |LHS - RHS|          = {err:.3e}  (PASSED < 1e-14)")


# =============================================================================
# PART 3: EXACT ASYMMETRIC LIOUVILLE MIXING & ASYMPTOTIC BETA CROSSOVER
# =============================================================================

def verify_part3_liouville_scaling():
    print("\n" + "=" * 78)
    print("PART 3: Exact Asymmetric Liouville Scaling & Low/High-Beta Crossover")
    print("=" * 78)
    # 3a. Verify asymptotic beta scaling of symmetric counter-streaming two-beam model:
    # u_b = c_b * V_A => M^2 = (u_b / v_th)^2 = 2 * c_b^2 / beta_s
    c_b = 0.7
    betas_lo = np.array([0.02, 0.05, 0.10])
    betas_hi = np.array([5.0, 10.0, 20.0])

    def two_beam_s_rel(beta):
        M = np.sqrt(2.0) * c_b / np.sqrt(beta)
        f1d = lambda x: 0.5 / np.sqrt(2 * np.pi) * (np.exp(-0.5 * (x - M) ** 2) + np.exp(-0.5 * (x + M) ** 2))
        lim = max(12.0, M + 8.0)
        h1d, _ = quad(lambda x: -f1d(x) * np.log(max(f1d(x), 1e-300)), -lim, lim, limit=250)
        T_eff = (3.0 + M ** 2) / 3.0
        s_rel = (h1d + np.log(2 * np.pi * np.e)) - 1.5 * np.log(2 * np.pi * np.e * T_eff)
        s_aniso = -0.5 * np.log((T_eff ** 3) / (1.0 + M ** 2))
        return s_rel, s_aniso, s_rel - s_aniso

    # High-beta exact perturbation theory: -s_aniso ~ (1/6) M^4 = (2/3) c_b^4 / beta^2, -s_HO ~ O(beta^-4)
    s_hi = [abs(two_beam_s_rel(b)[0]) for b in betas_hi]
    p_hi = np.polyfit(np.log(betas_hi), np.log(s_hi), 1)[0]
    assert abs(p_hi - (-2.0)) < 0.12
    # Low-beta logarithmic growth: -s_rel ~ 1.5*ln(M^2/3 + 1) - ln(2)
    s_lo = [abs(two_beam_s_rel(b)[0]) for b in betas_lo]
    asymp_lo = [1.5 * np.log((2.0 * c_b ** 2 / (3.0 * b)) + 1.0) - np.log(2.0) for b in betas_lo]
    rel_err_lo = max(abs(a - b) / a for a, b in zip(s_lo, asymp_lo))
    assert rel_err_lo < 0.03
    print(f"  [3a] High-beta perturbative exponent: |s_rel| ~ beta^({p_hi:.3f}) (exact -2.000; dE_rel/dt ~ T|s_rel| ~ beta^({p_hi+1:.3f}))")
    print(f"  [3b] Low-beta Liouville log law: max relative error vs exact integral = {100*rel_err_lo:.2f}% (PASSED < 3%)")

    # 3c. Asymmetric Liouville mixing formula on Series C parameters (P1 + B1^2/2 = P2 + B2^2/2)
    beta1 = 2.30; P1 = 0.5 * beta1
    print("  [3c] Asymmetric Liouville mixing terms (beta1=2.30, pressure balanced):")
    mix_sums = []
    for label, B2, n2 in [("C0_sym", 1.0, 1.0), ("C3_asym_mp", 1.6, 0.35), ("C2_asym_B", 1.6, 1.0), ("C1_asym_n", 1.0, 0.35)]:
        B1, n1 = 1.0, 1.0
        P2 = P1 + 0.5 * (B1 ** 2 - B2 ** 2)
        T1, T2 = P1 / n1, P2 / n2
        eta1 = (n1 * B2) / (n1 * B2 + n2 * B1)
        eta2 = 1.0 - eta1
        n_out = (n1 * B2 + n2 * B1) / (B1 + B2)
        mix_T = 1.5 * np.log((eta1 * T1 + eta2 * T2) / (T1 ** eta1 * T2 ** eta2))
        mix_n = -np.log(n_out / (n1 ** eta1 * n2 ** eta2))
        assert mix_T >= -1e-15 and mix_T + mix_n >= -1e-15
        mix_sums.append(mix_T + mix_n)
        print(f"       {label:11s} (B2={B2:.1f}, n2={n2:.2f}): mix_T={mix_T:+.4f}, mix_n={mix_n:+.4f}, total_mix={mix_T+mix_n:+.4f}")
    assert mix_sums[0] < mix_sums[1] < mix_sums[2] < mix_sums[3]


# =============================================================================
# PART 4: SELF-CONTAINED PURE-NUMPY 2D3V ELECTROMAGNETIC PIC VERIFICATION SUITE
# =============================================================================

_KNN_BIAS_CACHE = {}


def _knn_bias_3d(N, k=4):
    key = (int(round(np.log2(max(N, 64)) * 4)), k)
    if key not in _KNN_BIAS_CACHE:
        n_ref = int(round(2 ** (key[0] / 4.0)))
        rng = np.random.default_rng(20262654 + key[0])
        h_norm = 1.5 * np.log(2.0 * np.pi * np.e)
        n_rep = 8 if n_ref <= 1500 else 4
        bs = []
        for _ in range(n_rep):
            pts = rng.standard_normal((n_ref, 3))
            pts -= pts.mean(axis=0)
            C = (pts.T @ pts) / n_ref
            ev, ec = np.linalg.eigh(C)
            pw = pts @ (ec @ np.diag(1.0 / np.sqrt(np.maximum(ev, 1e-30))) @ ec.T)
            d, _ = cKDTree(pw).query(pw, k=k + 1)
            r = np.maximum(d[:, k], 1e-15)
            bs.append(digamma(n_ref) - digamma(k) + np.log(4.0 * np.pi / 3.0) + 3.0 * np.mean(np.log(r)) - h_norm)
        _KNN_BIAS_CACHE[key] = float(np.mean(bs))
    return _KNN_BIAS_CACHE[key]


def _smooth_j(Jx, Jy, Jz, passes=2):
    for _ in range(passes):
        Jx = 0.25 * np.roll(Jx, 1, axis=0) + 0.5 * Jx + 0.25 * np.roll(Jx, -1, axis=0)
        Jy = 0.25 * np.roll(Jy, 1, axis=0) + 0.5 * Jy + 0.25 * np.roll(Jy, -1, axis=0)
        Jz = 0.25 * np.roll(Jz, 1, axis=0) + 0.5 * Jz + 0.25 * np.roll(Jz, -1, axis=0)
        tx = Jx.copy()
        Jx[:, 1:-1] = 0.25 * tx[:, :-2] + 0.5 * tx[:, 1:-1] + 0.25 * tx[:, 2:]
        Jx[:, 0] = 0.75 * tx[:, 0] + 0.25 * tx[:, 1]; Jx[:, -1] = 0.25 * tx[:, -2] + 0.75 * tx[:, -1]
        tz = Jz.copy()
        Jz[:, 1:-1] = 0.25 * tz[:, :-2] + 0.5 * tz[:, 1:-1] + 0.25 * tz[:, 2:]
        Jz[:, 0] = 0.75 * tz[:, 0] + 0.25 * tz[:, 1]; Jz[:, -1] = 0.25 * tz[:, -2] + 0.75 * tz[:, -1]
        ty = Jy.copy()
        Jy[:, 1:-1] = 0.25 * ty[:, :-2] + 0.5 * ty[:, 1:-1] + 0.25 * ty[:, 2:]
        Jy[:, 0] = 0.5 * ty[:, 0] + 0.25 * ty[:, 1]; Jy[:, -1] = 0.25 * ty[:, -2] + 0.5 * ty[:, -1]
    return Jx, Jy, Jz


def _smooth_rho(arr, passes=2):
    out = arr.copy()
    for _ in range(passes):
        out = 0.25 * np.roll(out, 1, axis=0) + 0.5 * out + 0.25 * np.roll(out, -1, axis=0)
        t = out.copy()
        out[:, 1:-1] = 0.25 * t[:, :-2] + 0.5 * t[:, 1:-1] + 0.25 * t[:, 2:]
        out[:, 0] = 0.75 * t[:, 0] + 0.25 * t[:, 1]; out[:, -1] = 0.25 * t[:, -2] + 0.75 * t[:, -1]
    return out


def _dep_node(x, y, val, dx, dy, nx, ny):
    fx = x / dx; fy = y / dy
    ix = np.floor(fx).astype(np.int64); iy = np.clip(np.floor(fy).astype(np.int64), 0, ny - 1)
    wx1 = fx - ix; wx0 = 1.0 - wx1; wy1 = fy - iy; wy0 = 1.0 - wy1
    ix0 = ix % nx; ix1 = (ix + 1) % nx; ny1 = ny + 1
    out = np.bincount(ix0 * ny1 + iy, weights=val * wx0 * wy0, minlength=nx * ny1)
    out += np.bincount(ix1 * ny1 + iy, weights=val * wx1 * wy0, minlength=nx * ny1)
    out += np.bincount(ix0 * ny1 + iy + 1, weights=val * wx0 * wy1, minlength=nx * ny1)
    out += np.bincount(ix1 * ny1 + iy + 1, weights=val * wx1 * wy1, minlength=nx * ny1)
    return out.reshape((nx, ny1)) / (dx * dy)


def _dep_hx(x, y, val, dx, dy, nx, ny):
    fx = x / dx - 0.5; fy = y / dy
    ix = np.floor(fx).astype(np.int64); iy = np.clip(np.floor(fy).astype(np.int64), 0, ny - 1)
    wx1 = fx - ix; wx0 = 1.0 - wx1; wy1 = fy - iy; wy0 = 1.0 - wy1
    ix0 = ix % nx; ix1 = (ix + 1) % nx; ny1 = ny + 1
    out = np.bincount(ix0 * ny1 + iy, weights=val * wx0 * wy0, minlength=nx * ny1)
    out += np.bincount(ix1 * ny1 + iy, weights=val * wx1 * wy0, minlength=nx * ny1)
    out += np.bincount(ix0 * ny1 + iy + 1, weights=val * wx0 * wy1, minlength=nx * ny1)
    out += np.bincount(ix1 * ny1 + iy + 1, weights=val * wx1 * wy1, minlength=nx * ny1)
    return out.reshape((nx, ny1)) / (dx * dy)


def _dep_hy(x, y, val, dx, dy, nx, ny):
    fx = x / dx; fy = y / dy - 0.5
    ix = np.floor(fx).astype(np.int64); iy = np.floor(fy).astype(np.int64)
    wx1 = fx - ix; wx0 = 1.0 - wx1; wy1 = fy - iy; wy0 = 1.0 - wy1
    ix0 = ix % nx; ix1 = (ix + 1) % nx
    iy0 = np.clip(iy, 0, ny - 1); iy1 = np.clip(iy + 1, 0, ny - 1)
    out = np.bincount(ix0 * ny + iy0, weights=val * wx0 * wy0, minlength=nx * ny)
    out += np.bincount(ix1 * ny + iy0, weights=val * wx1 * wy0, minlength=nx * ny)
    out += np.bincount(ix0 * ny + iy1, weights=val * wx0 * wy1, minlength=nx * ny)
    out += np.bincount(ix1 * ny + iy1, weights=val * wx1 * wy1, minlength=nx * ny)
    return out.reshape((nx, ny)) / (dx * dy)


def _eval_macro_entropy(xp, yp, vx, vy, vz, m, w, Bx, By, Bz, Lx, Ly, mx=8, my=16, k=4):
    dx_m = Lx / mx; dy_m = Ly / my; dV_m = dx_m * dy_m
    nx, ny = Bx.shape; sx = nx // mx; sy = ny // my
    B_mac = np.zeros((mx, my, 3))
    for i in range(mx):
        for j in range(my):
            B_mac[i, j, 0] = np.mean(Bx[i*sx:(i+1)*sx, j*sy:(j+1)*sy])
            B_mac[i, j, 1] = np.mean(By[i*sx:(i+1)*sx, j*sy:(j+1)*sy+1])
            B_mac[i, j, 2] = np.mean(Bz[i*sx:(i+1)*sx, j*sy:(j+1)*sy])
    ix = np.clip((xp / dx_m).astype(np.int64), 0, mx - 1)
    iy = np.clip((yp / dy_m).astype(np.int64), 0, my - 1)
    cid = ix * my + iy
    order = np.argsort(cid)
    bnds = np.searchsorted(cid[order], np.arange(mx * my + 1))

    n_arr = np.zeros((mx, my)); T_arr = np.zeros((mx, my)); u_arr = np.zeros((mx, my, 3))
    s_rel = np.zeros((mx, my)); s_an = np.zeros((mx, my)); s_ag = np.zeros((mx, my)); s_ho = np.zeros((mx, my))
    for c_idx in range(mx * my):
        i, j = c_idx // my, c_idx % my
        a, b = bnds[c_idx], bnds[c_idx + 1]
        cnt = b - a
        n_arr[i, j] = cnt * w / dV_m
        if cnt >= 40:
            idx = order[a:b]
            v = np.column_stack((vx[idx], vy[idx], vz[idx]))
            u = v.mean(axis=0); dv = v - u
            C = (dv.T @ dv) / cnt
            ev, ec = np.linalg.eigh(C); ev = np.maximum(ev, 1e-30)
            c_tr = float(np.sum(ev) / 3.0)
            sg = -0.5 * np.log((c_tr ** 3) / float(ev[0] * ev[1] * ev[2]))
            Bn = np.linalg.norm(B_mac[i, j])
            if Bn > 1e-10:
                bh = B_mac[i, j] / Bn
                cp = float(bh @ C @ bh); cperp = max(0.5 * (np.trace(C) - cp), 1e-30)
                san = -0.5 * np.log((c_tr ** 3) / (cp * cperp * cperp))
                sag = sg - san
            else:
                san, sag = sg, 0.0
            vw = dv @ (ec @ np.diag(1.0 / np.sqrt(ev)) @ ec.T)
            d, _ = cKDTree(vw).query(vw, k=k + 1)
            r = np.maximum(d[:, k], 1e-15)
            h_est = digamma(cnt) - digamma(k) + np.log(4.0 * np.pi / 3.0) + 3.0 * np.mean(np.log(r))
            sho = (h_est - 1.5 * np.log(2.0 * np.pi * np.e)) - _knn_bias_3d(cnt, k=k)
            u_arr[i, j] = u; T_arr[i, j] = m * c_tr
            s_an[i, j] = san; s_ag[i, j] = sag; s_ho[i, j] = sho; s_rel[i, j] = sg + sho
    return {"n": n_arr, "T": T_arr, "u": u_arr, "s_rel": s_rel, "s_aniso": s_an, "s_agyro": s_ag, "s_ho": s_ho}


def run_pic_case(label, beta_i1, beta_e1, Bg=0.0, B2=1.0, n2=1.0,
                 nx=64, ny=32, Lx=12.8, Ly=6.4, w0=0.5, mass_ratio=9.0,
                 c=6.0, ppc_bg=12, dt=0.015, t_end=13.5, seed=42):
    t0_w = time.time()
    dx = Lx / nx; dy = Ly / ny; yc = 0.5 * Ly
    B1, n1 = 1.0, 1.0
    T_i1 = 0.5 * beta_i1; T_e1 = 0.5 * beta_e1
    P1 = T_i1 + T_e1; P2 = P1 + 0.5 * (B1 ** 2 - B2 ** 2)
    f_i = T_i1 / P1; f_e = 1.0 - f_i
    B_bar = 0.5 * (B1 + B2); dB = 0.5 * (B2 - B1)

    Ex = np.zeros((nx, ny + 1)); Ey = np.zeros((nx, ny)); Ez = np.zeros((nx, ny + 1))
    yh = (np.arange(ny) + 0.5) * dy
    Bx = np.broadcast_to((dB + B_bar * np.tanh((yh - yc) / w0))[None, :], (nx, ny)).copy()
    By = np.zeros((nx, ny + 1)); Bz = np.full((nx, ny), Bg, dtype=np.float64)

    kx = 2.0 * np.pi / Lx; ky = np.pi / Ly; psi0 = 0.12 * B_bar / kx
    xn = np.arange(nx) * dx; yn = np.arange(ny + 1) * dy
    Az_p = psi0 * np.cos(kx * (xn[:, None] - 0.5 * Lx)) * np.sin(ky * yn[None, :])
    Bx += (Az_p[:, 1:] - Az_p[:, :-1]) / dy
    By -= (np.roll(Az_p, -1, axis=0) - Az_p) / dx

    m_x = np.arange(nx // 2 + 1); m_y = np.arange(1, ny)
    inv_k2 = 1.0 / ((-4.0 * np.sin(np.pi * m_x / nx) ** 2 / dx ** 2)[:, None]
                    + (-4.0 * np.sin(np.pi * m_y / (2.0 * ny)) ** 2 / dy ** 2)[None, :])

    n_prof = lambda y: 0.5 * (n1 + n2) + 0.5 * (n2 - n1) * np.tanh((y - yc) / w0) + (1.0 - np.tanh((y - yc) / w0) ** 2)
    P_prof = lambda y: 0.5 * (P1 + P2) + 0.5 * (P2 - P1) * np.tanh((y - yc) / w0) + 0.5 * B_bar ** 2 * (1.0 - np.tanh((y - yc) / w0) ** 2)

    yq = np.linspace(0.0, Ly, 2001)
    n_mean = np.trapezoid(n_prof(yq), yq) / Ly
    Np = int(round(ppc_bg * nx * ny * n_mean))
    w = n_mean * Lx * Ly / Np

    rng = np.random.default_rng(seed)
    cdf = np.cumsum(0.5 * (n_prof(yq[:-1]) + n_prof(yq[1:])) * (yq[1] - yq[0]))
    cdf = np.concatenate(([0.0], cdf / cdf[-1]))
    uy = (np.arange(Np) + rng.random(Np)) / Np; rng.shuffle(uy)
    y0 = np.clip(np.interp(uy, cdf, yq), 1e-5 * dy, Ly - 1e-5 * dy)
    x0 = rng.uniform(0.0, Lx, Np)

    nv = n_prof(y0); Pv = P_prof(y0)
    Jz0 = -(B_bar / w0) * (1.0 - np.tanh((y0 - yc) / w0) ** 2)
    mi = 1.0; me = 1.0 / mass_ratio
    xi, yi, xe, ye = x0.copy(), y0.copy(), x0.copy(), y0.copy()
    vxi = rng.standard_normal(Np) * np.sqrt(f_i * Pv / (nv * mi))
    vyi = rng.standard_normal(Np) * np.sqrt(f_i * Pv / (nv * mi))
    vzi = rng.standard_normal(Np) * np.sqrt(f_i * Pv / (nv * mi)) + f_i * Jz0 / nv
    vxe = rng.standard_normal(Np) * np.sqrt(f_e * Pv / (nv * me))
    vye = rng.standard_normal(Np) * np.sqrt(f_e * Pv / (nv * me))
    vze = rng.standard_normal(Np) * np.sqrt(f_e * Pv / (nv * me)) - f_e * Jz0 / nv

    c2 = c * c; ones_w = np.full(Np, w)

    def totU():
        dV = dx * dy
        return (0.5 * dV * (np.sum(Bx ** 2) + np.sum(By[:, 1:-1] ** 2) + np.sum(Bz ** 2))
                + 0.5 / c2 * dV * (np.sum(Ex[:, 1:-1] ** 2) + np.sum(Ey ** 2) + np.sum(Ez[:, 1:-1] ** 2))
                + 0.5 * mi * w * np.sum(vxi ** 2 + vyi ** 2 + vzi ** 2)
                + 0.5 * me * w * np.sum(vxe ** 2 + vye ** 2 + vze ** 2))

    def flux_xpt():
        Az = np.zeros((nx, ny + 1)); Az[:, 1:] = np.cumsum(Bx * dy, axis=1)
        an = np.min(Az[:, 2:-2], axis=1)
        ixX = int(np.argmax(an)); iyX = int(np.argmin(Az[ixX, 2:-2])) + 2
        return float(np.max(an) - np.min(an)), ixX * dx, iyX * dy

    def push(xp, yp, vx, vy, vz, q, m):
        fx = xp / dx; fy = yp / dy
        ix = np.floor(fx).astype(np.int64); iy = np.clip(np.floor(fy).astype(np.int64), 0, ny - 1)
        wx1 = fx - ix; wx0 = 1.0 - wx1; wy1 = fy - iy; wy0 = 1.0 - wy1
        ix0 = ix % nx; ix1 = (ix + 1) % nx
        fxh = fx - 0.5; fyh = fy - 0.5
        ixh = np.floor(fxh).astype(np.int64); iyh = np.floor(fyh).astype(np.int64)
        wxh1 = fxh - ixh; wxh0 = 1.0 - wxh1; wyh1 = fyh - iyh; wyh0 = 1.0 - wyh1
        ixh0 = ixh % nx; ixh1 = (ixh + 1) % nx
        iyh0 = np.clip(iyh, 0, ny - 1); iyh1 = np.clip(iyh + 1, 0, ny - 1)
        ex = wxh0*wy0*Ex[ixh0,iy] + wxh1*wy0*Ex[ixh1,iy] + wxh0*wy1*Ex[ixh0,iy+1] + wxh1*wy1*Ex[ixh1,iy+1]
        ey = wx0*wyh0*Ey[ix0,iyh0] + wx1*wyh0*Ey[ix1,iyh0] + wx0*wyh1*Ey[ix0,iyh1] + wx1*wyh1*Ey[ix1,iyh1]
        ez = wx0*wy0*Ez[ix0,iy] + wx1*wy0*Ez[ix1,iy] + wx0*wy1*Ez[ix0,iy+1] + wx1*wy1*Ez[ix1,iy+1]
        bx = wx0*wyh0*Bx[ix0,iyh0] + wx1*wyh0*Bx[ix1,iyh0] + wx0*wyh1*Bx[ix0,iyh1] + wx1*wyh1*Bx[ix1,iyh1]
        by = wxh0*wy0*By[ixh0,iy] + wxh1*wy0*By[ixh1,iy] + wxh0*wy1*By[ixh0,iy+1] + wxh1*wy1*By[ixh1,iy+1]
        bz = wxh0*wyh0*Bz[ixh0,iyh0] + wxh1*wyh0*Bz[ixh1,iyh0] + wxh0*wyh1*Bz[ixh0,iyh1] + wxh1*wyh1*Bz[ixh1,iyh1]
        a = 0.5 * q * dt / m
        vmx = vx + a * ex; vmy = vy + a * ey; vmz = vz + a * ez
        tx = a * bx; ty = a * by; tz = a * bz
        s = 2.0 / (1.0 + tx * tx + ty * ty + tz * tz)
        sx, sy, sz = s * tx, s * ty, s * tz
        vpx = vmx + vmy * tz - vmz * ty; vpy = vmy + vmz * tx - vmx * tz; vpz = vmz + vmx * ty - vmy * tx
        vx = vmx + vpy * sz - vpz * sy + a * ex
        vy = vmy + vpz * sx - vpx * sz + a * ey
        vz = vmz + vpx * sy - vpy * sx + a * ez
        xm = (xp + 0.5 * vx * dt) % Lx; ym = np.clip(yp + 0.5 * vy * dt, 1e-6 * dy, Ly - 1e-6 * dy)
        xp = (xp + vx * dt) % Lx; yp = yp + vy * dt
        lo = yp < 0.0; yp[lo] = -yp[lo]; vy[lo] = -vy[lo]
        hi = yp > Ly; yp[hi] = 2.0 * Ly - yp[hi]; vy[hi] = -vy[hi]
        qw = q * w
        return (xp, yp, vx, vy, vz,
                _dep_hx(xm, ym, qw * vx, dx, dy, nx, ny),
                _dep_hy(xm, ym, qw * vy, dx, dy, nx, ny),
                _dep_node(xm, ym, qw * vz, dx, dy, nx, ny))

    U0 = totU(); psi0_v, _, _ = flux_xpt()
    n_steps = int(round(t_end / dt))
    me_t0 = _eval_macro_entropy(xe, ye, vxe, vye, vze, me, w, Bx, By, Bz, Lx, Ly)
    mi_t0 = _eval_macro_entropy(xi, yi, vxi, vyi, vzi, mi, w, Bx, By, Bz, Lx, Ly)
    s0_e = float(np.mean(me_t0["s_rel"])); s0_i = float(np.mean(mi_t0["s_rel"]))

    # Save a triplet near t_end - 0.30 for dE_rel/dt check
    step_fd = 18
    step_mid = n_steps - step_fd
    snap_e, snap_i = {}, {}

    for step in range(1, n_steps + 1):
        Bx -= (0.5 * dt / dy) * (Ez[:, 1:] - Ez[:, :-1])
        By[:, 1:-1] += (0.5 * dt / dx) * (np.roll(Ez[:, 1:-1], -1, axis=0) - Ez[:, 1:-1])
        Bz += (0.5 * dt / dy) * (Ex[:, 1:] - Ex[:, :-1]) - (0.5 * dt / dx) * (np.roll(Ey, -1, axis=0) - Ey)
        xi, yi, vxi, vyi, vzi, jxi, jyi, jzi = push(xi, yi, vxi, vyi, vzi, 1.0, mi)
        xe, ye, vxe, vye, vze, jxe, jye, jze = push(xe, ye, vxe, vye, vze, -1.0, me)
        Jx, Jy, Jz = _smooth_j(jxi + jxe, jyi + jye, jzi + jze, passes=2)
        Bx -= (0.5 * dt / dy) * (Ez[:, 1:] - Ez[:, :-1])
        By[:, 1:-1] += (0.5 * dt / dx) * (np.roll(Ez[:, 1:-1], -1, axis=0) - Ez[:, 1:-1])
        Bz += (0.5 * dt / dy) * (Ex[:, 1:] - Ex[:, :-1]) - (0.5 * dt / dx) * (np.roll(Ey, -1, axis=0) - Ey)
        Ex[:, 1:-1] += c2 * dt * ((Bz[:, 1:] - Bz[:, :-1]) / dy - Jx[:, 1:-1])
        Ey += c2 * dt * (-(Bz - np.roll(Bz, 1, axis=0)) / dx - Jy)
        Ez[:, 1:-1] += c2 * dt * ((By[:, 1:-1] - np.roll(By[:, 1:-1], 1, axis=0)) / dx - (Bx[:, 1:] - Bx[:, :-1]) / dy - Jz[:, 1:-1])
        rho = _smooth_rho(_dep_node(xi, yi, ones_w, dx, dy, nx, ny) - _dep_node(xe, ye, ones_w, dx, dy, nx, ny), passes=2)
        divE = (Ex[:, 1:-1] - np.roll(Ex[:, 1:-1], 1, axis=0)) / dx + (Ey[:, 1:] - Ey[:, :-1]) / dy
        rhs = divE - c2 * rho[:, 1:-1]
        phi_k = idst(dst(rfft(rhs, axis=0), type=1, axis=1) * inv_k2, type=1, axis=1)
        phi = np.zeros((nx, ny + 1)); phi[:, 1:-1] = irfft(phi_k, n=nx, axis=0)
        Ex[:, 1:-1] -= (np.roll(phi[:, 1:-1], -1, axis=0) - phi[:, 1:-1]) / dx
        Ey -= (phi[:, 1:] - phi[:, :-1]) / dy

        if step in (step_mid - step_fd, step_mid, step_mid + step_fd):
            snap_e[step] = _eval_macro_entropy(xe, ye, vxe, vye, vze, me, w, Bx, By, Bz, Lx, Ly)
            snap_i[step] = _eval_macro_entropy(xi, yi, vxi, vyi, vzi, mi, w, Bx, By, Bz, Lx, Ly)

    U1 = totU(); psi1, xX, yX = flux_xpt()
    divB = float(np.max(np.abs((np.roll(Bx, -1, axis=0) - Bx) / dx + (By[:, 1:] - By[:, :-1]) / dy)))
    rho = _smooth_rho(_dep_node(xi, yi, ones_w, dx, dy, nx, ny) - _dep_node(xe, ye, ones_w, dx, dy, nx, ny), passes=2)
    divE = (Ex[:, 1:-1] - np.roll(Ex[:, 1:-1], 1, axis=0)) / dx + (Ey[:, 1:] - Ey[:, :-1]) / dy
    gauss = float(np.max(np.abs(divE - c2 * rho[:, 1:-1])))
    dU_pct = (U1 - U0) / U0 * 100.0

    # Region averages centered on X-point (mx=8, my=16 -> dx_m=1.6, dy_m=0.4 < w0=0.5 resolves current sheet cleanly)
    mx, my = 8, 16; dx_m, dy_m = Lx / mx, Ly / my
    xc = (np.arange(mx) + 0.5) * dx_m; yc_g = (np.arange(my) + 0.5) * dy_m
    adx = np.abs(((xc[:, None] - xX + 0.5 * Lx) % Lx) - 0.5 * Lx)
    ady = np.abs(yc_g[None, :] - yX)
    edr_m = (adx <= 1.6) & (ady <= 0.6)
    exh_m = (adx >= 1.6) & (adx <= 4.8) & (ady <= 0.8)

    def reg_stats(sn_dict, mask):
        m0 = sn_dict[step_mid - step_fd]; m1 = sn_dict[step_mid]; m2 = sn_dict[step_mid + step_fd]
        nw = m1["n"][mask]; ns = float(np.sum(nw)) + 1e-30
        sr = float(np.sum(nw * m1["s_rel"][mask]) / ns)
        san = float(np.sum(nw * m1["s_aniso"][mask]) / ns)
        sag = float(np.sum(nw * m1["s_agyro"][mask]) / ns)
        sho = float(np.sum(nw * m1["s_ho"][mask]) / ns)
        # Centered Lagrangian rate dE_rel/dt = T*(dt + u.grad)(s_rel/n)
        dsdt = (m2["s_rel"] - m0["s_rel"]) / (2.0 * step_fd * dt)
        dsdx = (np.roll(m1["s_rel"], -1, axis=0) - np.roll(m1["s_rel"], 1, axis=0)) / (2.0 * dx_m)
        dsdy = np.zeros_like(m1["s_rel"])
        dsdy[:, 1:-1] = (m1["s_rel"][:, 2:] - m1["s_rel"][:, :-2]) / (2.0 * dy_m)
        dE = m1["T"] * (dsdt + m1["u"][:, :, 0] * dsdx + m1["u"][:, :, 1] * dsdy)
        return {"s_rel": sr, "s_aniso": san, "s_agyro": sag, "s_ho": sho,
                "dE_rel": float(np.mean(dE[mask])), "dE_rms": float(np.sqrt(np.mean(dE[mask] ** 2)))}

    res = {
        "label": label, "elapsed": time.time() - t0_w, "dpsi": psi1 - psi0_v,
        "dU_pct": dU_pct, "divB": divB, "gauss": gauss, "s0_e": s0_e, "s0_i": s0_i,
        "e_EDR": reg_stats(snap_e, edr_m), "e_Exh": reg_stats(snap_e, exh_m),
        "i_EDR": reg_stats(snap_i, edr_m), "i_Exh": reg_stats(snap_i, exh_m),
    }
    print(f"  [{label:11s}] {res['elapsed']:4.1f}s | dpsi={res['dpsi']:+.3f} | dU={dU_pct:+.2f}% | divB={divB:.1e} g={gauss:.1e} | "
          f"eEDR={res['e_EDR']['s_rel']:+.3f}(an={res['e_EDR']['s_aniso']:+.2f},ag={res['e_EDR']['s_agyro']:+.2f},HO={res['e_EDR']['s_ho']:+.2f}) eExh={res['e_Exh']['s_rel']:+.3f} | "
          f"iEDR={res['i_EDR']['s_rel']:+.3f}(HO={res['i_EDR']['s_ho']:+.2f}) iExh={res['i_Exh']['s_rel']:+.3f}")
    assert abs(dU_pct) < 2.0 and divB < 1e-11 and gauss < 1e-10
    return res


def verify_part4_live_pic():
    print("\n" + "=" * 78)
    print("PART 4: Live Pure-NumPy 2D3V Electromagnetic PIC Parameter Verification")
    print("=" * 78)
    r_lo = run_pic_case("V1_lowbeta",  beta_i1=0.15, beta_e1=0.03, Bg=0.0, B2=1.0, n2=1.0)
    r_hi = run_pic_case("V2_highbeta", beta_i1=1.50, beta_e1=0.30, Bg=0.0, B2=1.0, n2=1.0, c=7.5, dt=0.014)
    r_bg = run_pic_case("V3_Bg15",     beta_i1=0.50, beta_e1=0.10, Bg=1.5, B2=1.0, n2=1.0, c=7.5, dt=0.014)
    r_as = run_pic_case("V4_asym_n",   beta_i1=1.50, beta_e1=0.30, Bg=0.0, B2=1.0, n2=0.35, c=8.5, dt=0.012)

    # 1. Temporal growth from t=0 noise floor to active reconnection
    assert abs(r_lo["e_EDR"]["s_rel"]) > 3.0 * abs(r_lo["s0_e"]) + 0.02
    assert abs(r_lo["i_EDR"]["s_rel"]) > 5.0 * abs(r_lo["s0_i"]) + 0.05

    # 2. Upstream beta scaling: low-beta >> high-beta for BOTH electrons and ions in EDR & Exhaust
    assert abs(r_lo["e_EDR"]["s_rel"]) > 2.0 * abs(r_hi["e_EDR"]["s_rel"])
    assert abs(r_lo["i_EDR"]["s_rel"]) > 3.0 * abs(r_hi["i_EDR"]["s_rel"])
    assert abs(r_lo["i_Exh"]["s_rel"]) > 2.5 * abs(r_hi["i_Exh"]["s_rel"])

    # 3. Guide-field transition: electron s_aniso dominates EDR under strong B_g, agyrotropy suppressed, exhaust |s_e| enhanced
    aniso_frac_bg = abs(r_bg["e_EDR"]["s_aniso"]) / (abs(r_bg["e_EDR"]["s_rel"]) + 1e-12)
    agyro_frac_bg = abs(r_bg["e_EDR"]["s_agyro"]) / (abs(r_bg["e_EDR"]["s_rel"]) + 1e-12)
    agyro_frac_ap = abs(r_lo["e_EDR"]["s_agyro"]) / (abs(r_lo["e_EDR"]["s_rel"]) + 1e-12)
    assert aniso_frac_bg > 0.45 and agyro_frac_bg < agyro_frac_ap
    assert abs(r_bg["e_Exh"]["s_rel"]) > 1.8 * abs(r_lo["e_Exh"]["s_rel"])

    # 4. Inflow asymmetry (pure density/temperature mixing at identical B1=B2=1, beta1=1.8):
    #    boosts |s_rel| by > 1.8x in both EDR and Exhaust via strictly higher-order s_HO!
    assert abs(r_as["i_EDR"]["s_rel"]) > 2.0 * abs(r_hi["i_EDR"]["s_rel"])
    assert abs(r_as["i_Exh"]["s_rel"]) > 1.8 * abs(r_hi["i_Exh"]["s_rel"])
    ho_frac_asym_i = abs(r_as["i_EDR"]["s_ho"]) / (abs(r_as["i_EDR"]["s_rel"]) + 1e-12)
    assert ho_frac_asym_i > 0.50

    print(f"  [PASS] Temporal growth (low-beta): s_e,EDR={r_lo['e_EDR']['s_rel']:+.3f} (t=0: {r_lo['s0_e']:+.3f}), "
          f"s_i,EDR={r_lo['i_EDR']['s_rel']:+.3f} (t=0: {r_lo['s0_i']:+.3f})")
    print(f"  [PASS] Beta scaling: |s_e,EDR| low/high = {abs(r_lo['e_EDR']['s_rel'])/max(abs(r_hi['e_EDR']['s_rel']),1e-4):.2f}x, "
          f"|s_i,EDR| low/high = {abs(r_lo['i_EDR']['s_rel'])/max(abs(r_hi['i_EDR']['s_rel']),1e-4):.2f}x, "
          f"|s_i,Exh| low/high = {abs(r_lo['i_Exh']['s_rel'])/max(abs(r_hi['i_Exh']['s_rel']),1e-4):.2f}x")
    print(f"  [PASS] Guide-field transition (Bg=1.5): e_EDR aniso={100*aniso_frac_bg:.1f}%, agyro drops {100*agyro_frac_ap:.1f}% -> {100*agyro_frac_bg:.1f}%, "
          f"|s_e,Exh| boost = {abs(r_bg['e_Exh']['s_rel'])/max(abs(r_lo['e_Exh']['s_rel']),1e-4):.2f}x")
    print(f"  [PASS] Asymmetric mixing (n2/n1=0.35 vs sym): |s_i,EDR| boost = {abs(r_as['i_EDR']['s_rel'])/max(abs(r_hi['i_EDR']['s_rel']),1e-4):.2f}x, "
          f"|s_i,Exh| boost = {abs(r_as['i_Exh']['s_rel'])/max(abs(r_hi['i_Exh']['s_rel']),1e-4):.2f}x, i_EDR HO={100*ho_frac_asym_i:.1f}%")


if __name__ == "__main__":
    t_all = time.time()
    verify_part1_pythagorean()
    verify_part2_vlasov_identity()
    verify_part3_liouville_scaling()
    verify_part4_live_pic()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATIONS PASSED in {time.time() - t_all:.2f} s.")
    print("=" * 78)
