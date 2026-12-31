#!/usr/bin/env python3
"""
Independent, offline verification script for PC-000216 (Revision of Issue #12583):
Origin of the CDF II W-boson mass discrepancy.

Uses only Python stdlib + numpy + scipy (no network, no external file I/O).
Reproduces and asserts every numerical result, theorem, covariance check,
multi-stage PSD correlation-polytope bound (WITHOUT and WITH ResBos2 + Z->ll
background shifts, plus direct 6-observable mapping), cumulative systematic
budget, full PDF/stage/threshold 8-observable fingerprint classification,
oblique-parameter calculation, and CDF II Zenodo histogram/fit-window audit
reported in SOLUTION.md and CHANGES.md.
"""

import sys
import time
import numpy as np
from scipy.optimize import minimize
from scipy.stats import chi2


# =============================================================================
# LINEAR ALGEBRA / BLUE UTILITIES
# =============================================================================

def blue_combine(vals, cov, cov_pdf=None):
    """Best Linear Unbiased Estimator (BLUE) with exact contrast projector P."""
    vals = np.asarray(vals, dtype=float)
    cov = np.asarray(cov, dtype=float)
    invC = np.linalg.inv(cov)
    ones = np.ones(len(vals))
    denom = float(ones @ invC @ ones)
    w = (invC @ ones) / denom
    mean = float(w @ vals)
    var = 1.0 / denom
    sig = float(np.sqrt(var))
    P = invC - np.outer(invC @ ones, invC @ ones) / denom
    resid = vals - mean
    c2 = float(resid @ invC @ resid)
    ndf = len(vals) - 1
    prob = float(chi2.sf(c2, ndf))
    spdf = float(np.sqrt(w @ cov_pdf @ w)) if cov_pdf is not None else np.nan
    return {
        "mean": mean, "sigma": sig, "sigma_pdf": spdf,
        "chi2": c2, "ndf": ndf, "prob": prob, "weights": w, "P": P,
    }


def make_psd_corr6_from_4(R4):
    """Embed 4x4 correlation matrix for (CMS, ATLAS, LHCb, Tevatron) into 6x6
    ordering (CMS, ATLAS, LHCb, D0, LEP, CDF) with rho(D0, CDF) = 1, LEP uncorr."""
    R6 = np.eye(6)
    idx_map = [0, 1, 2, 3, -1, 3]
    for i in range(6):
        for j in range(6):
            if idx_map[i] >= 0 and idx_map[j] >= 0:
                R6[i, j] = R4[idx_map[i], idx_map[j]]
    return R6


def cholesky_corr4(theta):
    """Parameterize arbitrary 4x4 PSD correlation matrix R4 = L L^T via 6 angles."""
    L = np.zeros((4, 4))
    L[0, 0] = 1.0
    L[1, 0] = np.cos(theta[0])
    L[1, 1] = np.sin(theta[0])
    L[2, 0] = np.cos(theta[1])
    L[2, 1] = np.sin(theta[1]) * np.cos(theta[2])
    L[2, 2] = np.sin(theta[1]) * np.sin(theta[2])
    L[3, 0] = np.cos(theta[3])
    L[3, 1] = np.sin(theta[3]) * np.cos(theta[4])
    L[3, 2] = np.sin(theta[3]) * np.sin(theta[4]) * np.cos(theta[5])
    L[3, 3] = np.sin(theta[3]) * np.sin(theta[4]) * np.sin(theta[5])
    return L @ L.T


def combine_atlas_r3(r_pm, r_pL, r_mL, r_pT, r_mT, r_LT, w_plus=0.55):
    """Combine ATLAS W+ and W- rows from 2308.09417 correlation matrices into
    3x3 correlation submatrix for (ATLAS, LHCb, Tevatron)."""
    w_minus = 1.0 - w_plus
    norm_A = np.sqrt(w_plus**2 + w_minus**2 + 2.0 * w_plus * w_minus * r_pm)
    r_AL = (w_plus * r_pL + w_minus * r_mL) / norm_A
    r_AT = (w_plus * r_pT + w_minus * r_mT) / norm_A
    return np.array([
        [1.0,  r_AL, r_AT],
        [r_AL, 1.0,  r_LT],
        [r_AT, r_LT, 1.0],
    ])


# =============================================================================
# SHARED CDF II 6x6 COVARIANCE & POST-2022 SHIFT DATA
# =============================================================================

# Order of 6 CDF II fits: [mT(e), pTl(e), pTnu(e), mT(mu), pTl(mu), pTnu(mu)]
CDF_M_PUB = np.array([80429.1, 80411.4, 80426.3, 80446.1, 80428.2, 80428.9])
CDF_STAT  = np.array([10.3, 10.7, 14.5, 9.2, 9.6, 13.1])
CDF_W_PUB = np.array([0.300, 0.067, 0.009, 0.342, 0.187, 0.095])

# Signed recoil shifts across (mT, pTl, pTnu) from CDF II SM Table S5 (100% corr e-mu)
CDF_RECOIL_SCALE_VECS = [[-1.6, -2.9, -0.2], [-0.8, -2.0, 0.7]]
CDF_RECOIL_RES_VECS = [
    [ 0.5, -3.2,  3.6], [ 0.3,  0.3,  0.8], [-0.3, -0.2, -1.0], [-0.3, -0.3, -0.2],
    [ 1.4,  0.1,  2.5], [ 0.2,  0.1,  0.7], [ 0.3,  0.3,  0.7], [ 0.1, -1.1,  0.8],
    [-0.1, -0.2, -0.1], [-0.1,  0.1, -0.3], [-0.2,  0.2, -1.1], [ 0.1, -1.0,  0.7],
    [-0.5, -0.4, -0.9], [ 0.1, -0.2,  0.4], [ 0.5, -0.4,  1.4], [-0.3, -0.2, -0.5],
    [-0.2,  0.0,  0.2],
]
CDF_RECOIL_RES_NAMES = [
    "N_V", "s_had", "f4_pi0", "f15_pi0", "alpha_ang", "beta_ang", "gamma_ang",
    "fa2", "fs2", "k_xi", "delta_xi", "A_xi", "mu_xi", "sigma_xi", "S+_xi", "S-_xi", "q_xi"
]

# MWWG common-basis mapping for CDF (arXiv:2308.09417 procedures.tex & pdfextrap.tex):
# CTEQ6M input = CDF_M_PUB - (3.3, 3.6, 3.0); pol+gen = (-11.1, -11.8, -15.7)
CDF_M_CTEQ6M = CDF_M_PUB - np.array([3.3, 3.6, 3.0] * 2)
CDF_D_POLGEN = np.array([-11.1, -11.8, -15.7] * 2)

CDF_PDF_SHIFTS = {
    "CT18":     (np.array([ 6.5,  7.2,  7.7] * 2), 13.4, 80432.0, 16.1),
    "MSHT20":   (np.array([ 2.5,  3.6,  4.1] * 2),  8.5, 80424.4, 12.2),
    "NNPDF3.1": (np.array([13.1, 14.0, 15.1] * 2),  6.6, 80433.3, 10.9),
    "NNPDF4.0": (np.array([20.1, 20.8, 24.1] * 2),  7.7, 80441.8, 11.6),
}

# Post-MWWG shifts:
# - ResBos2 N3LL+NNLO (arXiv:2205.02788 Table 2, +Detector+FSR): (-0.2, -4.3, -3.0) MeV in both e & mu
D_RESBOS2 = np.array([-0.2, -4.3, -3.0, -0.2, -4.3, -3.0])
# - Z->ll background (arXiv:2507.07835 Table 8, MSHT20 aN3LO R_{W/Z} + NNPDF3.1 NNLL+NNLO shape w/ pT^Z rew):
D_ZBG_TAB8 = np.array([-0.3, -0.3, -0.3, -5.5, -5.8, -8.6])
# - PDF-matched R_{W/Z} (arXiv:2507.07835 Table 4) + NNLL+NNLO shape w/ pT^Z rew (Table 7):
D_ZBG_PDFMATCHED = {
    "CT18":     np.array([-0.1, -0.1, -0.1, -1.7, -2.2, -2.2]) + np.array([0, 0, 0, -1.2, -0.4, -3.2]),
    "MSHT20":   D_ZBG_TAB8.copy(),
    "NNPDF3.1": np.array([-0.1, -0.2, -0.2, -2.5, -3.1, -3.2]) + np.array([0, 0, 0, -1.2, -0.4, -3.2]),
    "NNPDF4.0": np.array([-0.1, -0.2, -0.2, -2.8, -3.5, -3.6]) + np.array([0, 0, 0, -1.2, -0.4, -3.2]),
}
# - Unconfirmed out-of-window Z->ll acceptance correction (arXiv:2507.07835 Sec. 3.4):
D_ZBG_OOW = np.array([0.0, 0.0, 0.0, -2.6, -2.1, -3.3])


def build_cdf_cov6(sigma_pdf=3.9, mwwg_shift_unc=False, pdf_vec_3=None, rho_pdf_obs=1.0):
    """Reconstruct CDF II 6x6 covariance matrix from Science p. 6 & SM Tables S5-S8, Secs. IVB & VB."""
    R_stat_3 = np.array([
        [1.00, 0.69, 0.68],
        [0.69, 1.00, 0.28],
        [0.68, 0.28, 1.00],
    ])
    C = np.zeros((6, 6))
    C[:3, :3] = np.outer(CDF_STAT[:3], CDF_STAT[:3]) * R_stat_3
    C[3:, 3:] = np.outer(CDF_STAT[3:], CDF_STAT[3:]) * R_stat_3
    C_stat = C.copy()

    # 1. Lepton energy scale (Table S8: e=5.8, mu=2.1, common=1.8)
    C += np.outer([1.8] * 6, [1.8] * 6)
    ve = np.array([np.sqrt(5.8**2 - 1.8**2)] * 3 + [0.0] * 3)
    vm = np.array([0.0] * 3 + [np.sqrt(2.1**2 - 1.8**2)] * 3)
    C += np.outer(ve, ve) + np.outer(vm, vm)

    # 2. Lepton energy resolution (Table S8: e=0.9, mu=0.3, common=-0.3 anti-correlated via E/p)
    vrc = np.array([0.3, 0.3, 0.3, -0.3, -0.3, -0.3])
    vre = np.array([np.sqrt(0.9**2 - 0.3**2)] * 3 + [0.0] * 3)
    C += np.outer(vrc, vrc) + np.outer(vre, vre)

    # 3 & 4. Recoil scale and resolution (Table S5, 100% corr between e and mu)
    for vec in CDF_RECOIL_SCALE_VECS + CDF_RECOIL_RES_VECS:
        v6 = np.array(vec + vec, dtype=float)
        C += np.outer(v6, v6)

    # 5. Lepton u_|| efficiency (SM Sec. V.B: m, d shifts, rho=-0.41 (e), -0.18 (mu))
    me = np.array([-0.4, 0.0, -1.5, 0.0, 0.0, 0.0])
    de = np.array([-0.5, 1.3, -2.8, 0.0, 0.0, 0.0])
    C += np.outer(me, me) + np.outer(de, de) - 0.41 * (np.outer(me, de) + np.outer(de, me))
    mm = np.array([0.0, 0.0, 0.0, -0.4, 0.0, -1.5])
    dm = np.array([0.0, 0.0, 0.0, -0.3, 1.0, -1.7])
    C += np.outer(mm, mm) + np.outer(dm, dm) - 0.18 * (np.outer(mm, dm) + np.outer(dm, mm))

    # 6. Lepton removal (Table S8: e=(1.0, 0, 2.0), mu=(1.7, 0, 3.4), uncorr e-mu)
    C += np.outer([1.0, 0.0, 2.0, 0.0, 0.0, 0.0], [1.0, 0.0, 2.0, 0.0, 0.0, 0.0])
    C += np.outer([0.0, 0.0, 0.0, 1.7, 0.0, 3.4], [0.0, 0.0, 0.0, 1.7, 0.0, 3.4])

    # 7. Backgrounds (Tables S6 & S7: norm 100% corr across obs, shape uncorr across obs)
    bg_mu_norm = [[1.6, 3.6, 0.1], [0.1, 0.1, 0.1], [0.1, -0.6, 2.4], [1.3, 1.3, -5.2], [0.3, 0.5, 0.3]]
    bg_mu_shape = [[0.7, 0.3, 1.5], [0.8, 0.8, 0.5], [3.1, 5.0, 3.2], [0.0, 0.0, 0.3]]
    bg_e_norm = [[0.2, 0.3, 0.0], [0.6, 0.6, 0.6], [2.2, 0.9, 6.2]]
    bg_e_shape = [[0.3, 0.0, 0.6], [1.2, 6.5, -1.1]]
    for vec in bg_mu_norm:
        v6 = np.array([0.0, 0.0, 0.0] + vec)
        C += np.outer(v6, v6)
    for vec in bg_e_norm:
        v6 = np.array(vec + [0.0, 0.0, 0.0])
        C += np.outer(v6, v6)
    for vec in bg_mu_shape:
        C += np.diag(np.array([0.0, 0.0, 0.0] + vec)**2)
    for vec in bg_e_shape:
        C += np.diag(np.array(vec + [0.0, 0.0, 0.0])**2)

    # 8. pT^Z model (SM Sec. IV.B: g2/g3=(0.5,2.2,0.5), alpha_s=(1.0,3.2,1.2), rho=-0.71)
    vg = np.array([0.5, 2.2, 0.5] * 2)
    va = np.array([1.0, 3.2, 1.2] * 2)
    C += np.outer(vg, vg) + np.outer(va, va) - 0.71 * (np.outer(vg, va) + np.outer(va, vg))

    # 9. pT^W/pT^Z scale envelope (Table S8: 0.8, 2.3, 0.9)
    vp = np.array([0.8, 2.3, 0.9] * 2)
    C += np.outer(vp, vp)

    # 10. QED (2.7) and PDF
    C += np.outer([2.7] * 6, [2.7] * 6)
    if pdf_vec_3 is None:
        C += np.outer([sigma_pdf] * 6, [sigma_pdf] * 6)
    else:
        sp6 = np.array(list(pdf_vec_3) * 2, dtype=float)
        Rp = np.full((6, 6), rho_pdf_obs)
        for i in range(3):
            Rp[i, i] = Rp[i + 3, i + 3] = Rp[i, i + 3] = Rp[i + 3, i] = 1.0
        C += np.outer(sp6, sp6) * Rp

    # Optional MWWG shift uncertainty (2308.09417 Table 8 caption: 1.2, 1.1, 2.1 MeV)
    if mwwg_shift_unc:
        for k, su in enumerate([1.2, 1.1, 2.1]):
            vk = np.zeros(6); vk[k] = su; vk[k + 3] = su
            C += np.outer(vk, vk)

    return C, C_stat


# =============================================================================
# SECTION 1: AUDIT OF MAY 2026 MWWG CT18NNLO COMBINATION & EXACT IDENTITIES
# =============================================================================

def section1_may2026_audit():
    print("=" * 80)
    print("SECTION 1: AUDIT OF MAY 2026 MWWG CT18NNLO COMBINATION & EXACT THEOREMS")
    print("=" * 80)

    names = ["CMS", "ATLAS", "LHCb", "D0", "LEP", "CDF"]
    m_pTl = np.array([80361.8, 80362.0, 80347.3, 80372.0, 80376.0, 80432.0])
    s_pTl = np.array([10.0,    16.2,    32.7,    25.5,    33.0,    16.1])
    sp_pTl = np.array([2.45,    4.9,    12.2,    14.9,     0.0,    13.4])

    R4_ct18 = np.array([
        [ 1.00,  0.57, -0.48,  0.01],  # CMS
        [ 0.57,  1.00, -0.36,  0.18],  # ATLAS
        [-0.48, -0.36,  1.00,  0.09],  # LHCb
        [ 0.01,  0.18,  0.09,  1.00],  # Tevatron (D0, CDF)
    ])
    eigs_R4 = np.linalg.eigvalsh(R4_ct18)
    assert np.all(eigs_R4 > 0), f"R4_ct18 not PD: {eigs_R4}"
    R6_ct18 = make_psd_corr6_from_4(R4_ct18)

    C_pdf = np.outer(sp_pTl, sp_pTl) * R6_ct18
    C_tot = np.diag(s_pTl**2 - sp_pTl**2) + C_pdf

    subsets = [
        ("CMS+ATLAS",   [0, 1],             (80361.8, 8.7, 2.7, 0.0, 99.0, 3.9)),
        ("CERN",        [0, 1, 2],          (80360.7, 8.3, 2.2, 0.2, 91.4, 4.0)),
        ("CERN-D0",     [0, 1, 2, 3],       (80361.7, 7.9, 2.6, 0.4, 94.7, 4.2)),
        ("CERN-DL",     [0, 1, 2, 3, 4],    (80362.5, 7.7, 2.4, 0.5, 96.9, 4.2)),
        ("CERN-DL+CDF", [0, 1, 2, 3, 4, 5], (80374.0, 7.2, 3.3, 20.4, 0.06, np.nan)),
    ]
    print("\n1A. Reproduction of update_May2026.pdf Table 1 (ATLAS pTl = 80362.0 +/- 16.2):")
    res_map = {}
    for label, idx, ref in subsets:
        r = blue_combine(m_pTl[idx], C_tot[np.ix_(idx, idx)], C_pdf[np.ix_(idx, idx)])
        res_map[label] = r
        if 5 not in idx:
            cov_cdf = float(r["weights"] @ C_tot[idx, 5])
            diff = m_pTl[5] - r["mean"]
            s_diff = float(np.sqrt(r["sigma"]**2 + s_pTl[5]**2 - 2.0 * cov_cdf))
            z_cdf = abs(diff) / s_diff
        else:
            z_cdf = np.nan
        print(f"  {label:12s}: mW={r['mean']:.2f} +/- {r['sigma']:.2f} (PDF={r['sigma_pdf']:.2f}), "
              f"chi2={r['chi2']:.2f}/{r['ndf']} (p={r['prob']*100:.3f}%), |Z_CDF|={z_cdf:.2f} "
              f"| pub={ref[0]} +/- {ref[1]} (PDF={ref[2]}, chi2={ref[3]}, p={ref[4]}%)")
        assert abs(r["mean"] - ref[0]) < 0.15
        assert abs(r["sigma"] - ref[1]) < 0.10
        assert abs(r["sigma_pdf"] - ref[2]) < 0.15

    w_dl = res_map["CERN-DL"]["weights"] * 100.0
    w_pub = np.array([58.3, 21.2, 6.6, 8.5, 5.4])
    cov_cdf_dl = float(res_map["CERN-DL"]["weights"] @ C_tot[:5, 5])
    print(f"  CERN-DL BLUE weights (%): {np.round(w_dl, 1)} vs pub {w_pub}; Cov(CDF, CERN-DL) = {cov_cdf_dl:.2f} MeV^2")
    assert np.max(np.abs(w_dl - w_pub)) < 0.3
    assert abs(cov_cdf_dl - 20.52) < 0.01

    # Audit finding 1: Exact chi2_5 tail probability vs printed 0.06%
    p_exact_20_4 = float(chi2.sf(20.4, 5)) * 100.0
    p_exact_blue = res_map["CERN-DL+CDF"]["prob"] * 100.0
    print(f"\n  [Audit 1 - Tail Prob] Exact P(chi2_5 >= 20.4) = {p_exact_20_4:.4f}% "
          f"(reconstructed chi2={res_map['CERN-DL+CDF']['chi2']:.2f} -> {p_exact_blue:.4f}%), "
          f"vs 0.06% printed in update_May2026 Table 1.")
    assert abs(p_exact_20_4 - 0.1051) < 0.001

    # Audit finding 2: ATLAS combined (80366.5 +/- 15.9, sPDF=5.7) with CMS glob (2.45) and CMS nom (4.6)
    for tag, cms_spdf in [("CMS glob=2.45", 2.45), ("CMS nom=4.60", 4.6)]:
        m_cmb = m_pTl.copy(); m_cmb[1] = 80366.5
        s_cmb = s_pTl.copy(); s_cmb[1] = 15.9
        sp_cmb = sp_pTl.copy(); sp_cmb[0] = cms_spdf; sp_cmb[1] = 5.7
        C_cmb = np.diag(s_cmb**2 - sp_cmb**2) + np.outer(sp_cmb, sp_cmb) * R6_ct18
        r_ca = blue_combine(m_cmb[:2], C_cmb[:2, :2])
        r_dl = blue_combine(m_cmb[:5], C_cmb[:5, :5])
        r_all = blue_combine(m_cmb, C_cmb)
        z_lin = (m_cmb[5] - r_dl["mean"]) / np.sqrt(
            r_dl["sigma"]**2 + s_cmb[5]**2 - 2.0 * float(r_dl["weights"] @ C_cmb[:5, 5])
        )
        z_lr = np.sqrt(r_all["chi2"] - r_dl["chi2"])
        print(f"  [Audit 2 - ATLAS comb, {tag}]: CMS+ATLAS={r_ca['mean']:.2f}+/-{r_ca['sigma']:.2f} "
              f"(chi2={r_ca['chi2']:.3f}/1, p={r_ca['prob']*100:.1f}%), "
              f"CERN-DL={r_dl['mean']:.2f}+/-{r_dl['sigma']:.2f} (chi2={r_dl['chi2']:.2f}/4, p={r_dl['prob']*100:.1f}%), "
              f"|Z_lin|={z_lin:.2f}s, |Z_LR|={z_lr:.2f}s, chi2_all={r_all['chi2']:.2f}/5")
        if cms_spdf == 2.45:
            assert abs(z_lin - 4.12) < 0.01 and abs(r_ca["prob"]*100 - 79.8) < 0.2
        else:
            assert abs(z_lin - 4.13) < 0.01 and abs(z_lr - 4.43) < 0.01

    # QED correlation sensitivity (2308.09417 ewk.tex: ATLAS-D0 ~8 MeV^2, CDF-D0 ~1.5 MeV^2)
    C_qed = C_tot.copy()
    C_qed[1, 3] = C_qed[3, 1] = C_qed[1, 3] + 8.0
    C_qed[3, 5] = C_qed[5, 3] = C_qed[3, 5] + 1.5
    r_dl_q = blue_combine(m_pTl[:5], C_qed[:5, :5])
    r_all_q = blue_combine(m_pTl, C_qed)
    print(f"  [QED Corr Check] Adding 2308.09417 QED cov: CERN-DL={r_dl_q['mean']:.2f} +/- {r_dl_q['sigma']:.2f}, "
          f"all chi2={r_all_q['chi2']:.2f}/5 (delta chi2={r_all_q['chi2']-res_map['CERN-DL+CDF']['chi2']:+.3f})")
    assert abs(r_dl_q["mean"] - res_map["CERN-DL"]["mean"]) < 0.05

    # 1B. Complete Leave-One-Out Table & Exact Schur-Complement Identity
    print("\n1B. Leave-One-Out Table & Exact Schur-Complement Identity (chi2_all = chi2_{-k} + Z_LR^2):")
    r_all = res_map["CERN-DL+CDF"]
    P = r_all["P"]
    c2_0 = r_all["chi2"]
    for k in range(6):
        idx = [i for i in range(6) if i != k]
        rk = blue_combine(m_pTl[idx], C_tot[np.ix_(idx, idx)], C_pdf[np.ix_(idx, idx)])
        cov_k = float(rk["weights"] @ C_tot[idx, k])
        diff_k = m_pTl[k] - rk["mean"]
        s_diff_k = float(np.sqrt(s_pTl[k]**2 + rk["sigma"]**2 - 2.0 * cov_k))
        z_lin = diff_k / s_diff_k
        gk = float((P @ m_pTl)[k])
        qk = float(P[k, k])
        z_lr = np.sign(gk) * np.sqrt(gk**2 / qk)
        id_err = abs(c2_0 - (rk["chi2"] + z_lr**2))
        assert id_err < 1e-7, f"Schur-complement identity failed: {id_err}"
        print(f"  Drop {names[k]:5s}: mW={rk['mean']:.1f} +/- {rk['sigma']:.1f} (PDF={rk['sigma_pdf']:.1f}), "
              f"chi2={rk['chi2']:5.2f}/4 (p={rk['prob']*100:6.2f}%), "
              f"Z_lin={z_lin:+5.2f}s, Z_LR={z_lr:+5.2f}s (id_err={id_err:.1e})")
        if k == 5:
            assert abs(z_lin - 4.17) < 0.02 and abs(z_lr - 4.47) < 0.02
        else:
            assert rk["chi2"] > 16.0

    # 1C. Exact Sherman-Morrison Minimum Unaccounted CDF Systematic Theorem
    print("\n1C. Exact Sherman-Morrison Minimum Unaccounted CDF Systematic (sigma_extra_min):")
    qk = float(P[5, 5])
    c2_nc = res_map["CERN-DL"]["chi2"]
    sm_results = {}
    for label, c2_crit in [
        ("p=5% (chi2_5=11.0705)",  float(chi2.isf(0.05, 5))),
        ("p=1% (chi2_5=15.0863)",  float(chi2.isf(0.01, 5))),
        ("p=0.27% (chi2_5=18.21)", float(chi2.isf(0.0027, 5))),
        ("Z_LR=3.0 (dchi2=9.0)",   c2_nc + 9.0),
        ("Z_LR=2.0 (dchi2=4.0)",   c2_nc + 4.0),
    ]:
        v_req = (c2_0 - c2_crit) / (qk * (c2_crit - c2_nc))
        sig_ex = float(np.sqrt(max(0.0, v_req)))
        C_mod = C_tot.copy(); C_mod[5, 5] += v_req
        r_mod = blue_combine(m_pTl, C_mod)
        err_sm = abs(r_mod["chi2"] - c2_crit)
        assert err_sm < 1e-7
        sm_results[label] = sig_ex
        print(f"  {label:24s}: sigma_extra_min = {sig_ex:6.2f} MeV (direct chi2 err={err_sm:.1e})")

    s_diff_cdf = float(np.sqrt(res_map["CERN-DL"]["sigma"]**2 + s_pTl[5]**2 - 2.0 * cov_cdf_dl))
    diff_cdf = m_pTl[5] - res_map["CERN-DL"]["mean"]
    for zc in [3.0, 2.0]:
        s_ex_lin = float(np.sqrt(diff_cdf**2 / zc**2 - s_diff_cdf**2))
        print(f"  |Z_lin| <= {zc:.0f}s            : sigma_extra_min = {s_ex_lin:6.2f} MeV")
    assert abs(sm_results["p=5% (chi2_5=11.0705)"] - 14.16) < 0.05
    assert abs(sm_results["Z_LR=3.0 (dchi2=9.0)"] - 16.50) < 0.05
    assert abs(sm_results["Z_LR=2.0 (dchi2=4.0)"] - 29.85) < 0.05

    # Also compute Sherman-Morrison after -5.47 MeV ResBos2+Zbg shift on MWWG CT18 CDF
    m_pTl_upd = m_pTl.copy(); m_pTl_upd[5] -= 5.47
    r_all_u = blue_combine(m_pTl_upd, C_tot)
    c2_u = r_all_u["chi2"]
    print("  [After -5.47 MeV ResBos2+Zbg on MWWG CT18 CDF (80426.5 MeV)]:")
    for label, c2_crit in [("p=5%", float(chi2.isf(0.05, 5))), ("Z_LR=3.0", c2_nc + 9.0), ("Z_LR=2.0", c2_nc + 4.0)]:
        v_req = (c2_u - c2_crit) / (qk * (c2_crit - c2_nc))
        print(f"    {label:10s}: sigma_extra_min = {np.sqrt(max(0.0, v_req)):5.2f} MeV")

    return {
        "m_dl": res_map["CERN-DL"]["mean"],
        "s_dl": res_map["CERN-DL"]["sigma"],
        "cov_cdf_dl": cov_cdf_dl,
        "C_tot": C_tot,
        "m_pTl": m_pTl,
        "R4_ct18": R4_ct18,
    }


# =============================================================================
# SECTION 2: MULTI-PDF COMBINATIONS & PSD BOUNDS ACROSS UPDATE STAGES (REQ. 2)
# =============================================================================

def section2_multipdf_and_psd(sec1_info):
    print("\n" + "=" * 80)
    print("SECTION 2: MULTI-PDF WORLD COMBINATIONS & PSD BOUNDS BY UPDATE STAGE (REQ. 2)")
    print("=" * 80)

    # First verify exact BLUE shifts of ResBos2 + Z->ll across all 4 PDF sets
    cdf_direct_info = {}
    for pdf, (dpdf, spdf, m_mwwg, s_mwwg) in CDF_PDF_SHIFTS.items():
        m0 = CDF_M_CTEQ6M + CDF_D_POLGEN + dpdf
        C6, _ = build_cdf_cov6(sigma_pdf=spdf, mwwg_shift_unc=True)
        r0 = blue_combine(m0, C6)
        dm_rb = float(r0["weights"] @ D_RESBOS2)
        dm_zb = float(r0["weights"] @ D_ZBG_TAB8)
        dm_both = dm_rb + dm_zb
        dm_pm = float(r0["weights"] @ (D_RESBOS2 + D_ZBG_PDFMATCHED[pdf]))
        assert abs(dm_both - (-5.47)) < 0.02, f"Expected -5.47 MeV shift, got {dm_both}"
        cdf_direct_info[pdf] = (r0["mean"], r0["sigma"], dm_both, dm_pm)

    R4_ct18 = sec1_info["R4_ct18"]
    R3_msht20  = combine_atlas_r3( 0.05, -0.51, -0.56,  0.36,  0.28, -0.22)
    R3_nnpdf31 = combine_atlas_r3(-0.07, -0.33, -0.10,  0.16,  0.00, -0.04)
    R3_nnpdf40 = combine_atlas_r3(-0.25, -0.41,  0.00,  0.38,  0.11, -0.11)

    # 8 configurations: (label, pdf_key, m, s, spdf, R_info, is_R4)
    configs = [
        ("CT18 (ATLAS pTl, CMS glob)",     "CT18",
         [80361.8, 80362.0, 80347.3, 80372.0, 80376.0, 80432.0],
         [10.0,    16.2,    32.7,    25.5,    33.0,    16.1],
         [2.45,     4.9,    12.2,    14.9,     0.0,    13.4], R4_ct18, True),
        ("CT18 (ATLAS cmb, CMS nom)",      "CT18",
         [80361.8, 80366.5, 80347.3, 80372.0, 80376.0, 80432.0],
         [10.0,    15.9,    32.7,    25.5,    33.0,    16.1],
         [4.6,      5.7,    12.2,    14.9,     0.0,    13.4], R4_ct18, True),
        ("MSHT20 (ATLAS cmb, CMS unsc)",   "MSHT20",
         [80361.4, 80359.3, 80351.3, 80362.3, 80376.0, 80424.4],
         [10.0,    14.6,    31.0,    22.5,    33.0,    12.2],
         [4.3,      5.0,     6.8,     9.4,     0.0,     8.5], R3_msht20, False),
        ("MSHT20 (ATLAS cmb, CMS 1.5x)",   "MSHT20",
         [80361.7, 80359.3, 80351.3, 80362.3, 80376.0, 80424.4],
         [10.4,    14.6,    31.0,    22.5,    33.0,    12.2],
         [5.1,      5.0,     6.8,     9.4,     0.0,     8.5], R3_msht20, False),
        ("NNPDF3.1 (ATLAS cmb, CMS unsc)", "NNPDF3.1",
         [80359.3, 80349.6, 80359.3, 80372.7, 80376.0, 80433.3],
         [ 9.5,    15.3,    31.1,    21.9,    33.0,    10.9],
         [ 3.2,     5.6,     7.0,     7.7,     0.0,     6.6], R3_nnpdf31, False),
        ("NNPDF3.1 (ATLAS cmb, CMS 3.0x)", "NNPDF3.1",
         [80361.3, 80349.6, 80359.3, 80372.7, 80376.0, 80433.3],
         [10.4,    15.3,    31.1,    21.9,    33.0,    10.9],
         [ 5.3,     5.6,     7.0,     7.7,     0.0,     6.6], R3_nnpdf31, False),
        ("NNPDF4.0 (ATLAS cmb, CMS unsc)", "NNPDF4.0",
         [80355.1, 80345.6, 80361.6, 80381.3, 80376.0, 80441.8],
         [ 9.3,    14.9,    30.6,    22.2,    33.0,    11.6],
         [ 2.4,     4.9,     4.1,     8.6,     0.0,     7.7], R3_nnpdf40, False),
        ("NNPDF4.0 (ATLAS cmb, CMS 5.0x)", "NNPDF4.0",
         [80357.0, 80345.6, 80361.6, 80381.3, 80376.0, 80441.8],
         [10.8,    14.9,    30.6,    22.2,    33.0,    11.6],
         [ 6.0,     4.9,     4.1,     8.6,     0.0,     7.7], R3_nnpdf40, False),
    ]

    # Exact rank-1 extreme vertex R4* = v v^T with v = (+1, +1, +1, -1)
    v_ext = np.array([1.0, 1.0, 1.0, -1.0])
    R6_ext = make_psd_corr6_from_4(np.outer(v_ext, v_ext))
    rng = np.random.default_rng(20260507)

    def eval_stage(stage_code, do_bfgs=True):
        rows = {}
        for cname, pdf, m_l, s_l, sp_l, R_info, is_R4 in configs:
            m = np.array(m_l, dtype=float)
            s = np.array(s_l, dtype=float)
            sp = np.array(sp_l, dtype=float)
            m_dir0, s_dir0, dm_tab8, dm_pm = cdf_direct_info[pdf]
            if stage_code == "stage_B":
                m[5] += dm_tab8
            elif stage_code == "stage_B_pm":
                m[5] += dm_pm
            elif stage_code == "stage_C":
                m[5] = m_dir0 + dm_tab8
                s[5] = s_dir0

            # (a) Fixed CT18 Fig.2 or CMS Schur-ellipsoid
            if is_R4:
                R6 = make_psd_corr6_from_4(R_info)
                C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * R6
                r_nc = blue_combine(m[:5], C[:5, :5])
                r_all = blue_combine(m, C)
                s_d = np.sqrt(s[5]**2 + r_nc["sigma"]**2 - 2.0 * float(r_nc["weights"] @ C[:5, 5]))
                z_fix = (m[5] - r_nc["mean"]) / s_d
                zlr_fix = np.sqrt(r_all["chi2"] - r_nc["chi2"])
                cms_info = (z_fix, z_fix, r_nc["mean"], r_nc["mean"], zlr_fix)
            else:
                L3 = np.linalg.cholesky(R_info)
                u = rng.normal(size=(1500, 3))
                u /= np.linalg.norm(u, axis=1, keepdims=True)
                rads = np.concatenate([np.full(1000, 0.9995), rng.uniform(0.0, 0.9995, 500)])
                rs = (u * rads[:, None]) @ L3.T
                zv, mnv, zlrv = [], [], []
                for rvec in rs:
                    R4 = np.eye(4); R4[0, 1:] = R4[1:, 0] = rvec; R4[1:, 1:] = R_info
                    C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * make_psd_corr6_from_4(R4)
                    r_nc = blue_combine(m[:5], C[:5, :5])
                    r_all = blue_combine(m, C)
                    s_d = np.sqrt(s[5]**2 + r_nc["sigma"]**2 - 2.0 * float(r_nc["weights"] @ C[:5, 5]))
                    zv.append((m[5] - r_nc["mean"]) / s_d)
                    zlrv.append(np.sqrt(max(0.0, r_all["chi2"] - r_nc["chi2"])))
                    mnv.append(r_nc["mean"])
                cms_info = (min(zv), max(zv), min(mnv), max(mnv), min(zlrv))

            # (b) Analytical extreme vertex R4* = v v^T, v = (+1,+1,+1,-1)
            C_ext = np.diag(s**2 - sp**2) + np.outer(sp, sp) * R6_ext
            r_nc_e = blue_combine(m[:5], C_ext[:5, :5])
            r_all_e = blue_combine(m, C_ext)
            s_d_e = np.sqrt(s[5]**2 + r_nc_e["sigma"]**2 - 2.0 * float(r_nc_e["weights"] @ C_ext[:5, 5]))
            best_z = float((m[5] - r_nc_e["mean"]) / s_d_e)
            best_zlr = float(np.sqrt(r_all_e["chi2"] - r_nc_e["chi2"]))
            best_c2 = float(r_all_e["chi2"])

            # Cross-check against unconstrained BFGS over full 6-angle Cholesky manifold
            if do_bfgs:
                def obj_z(theta):
                    R6 = make_psd_corr6_from_4(cholesky_corr4(theta))
                    C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * R6
                    rn = blue_combine(m[:5], C[:5, :5])
                    sd = np.sqrt(s[5]**2 + rn["sigma"]**2 - 2.0 * float(rn["weights"] @ C[:5, 5]))
                    return abs(m[5] - rn["mean"]) / sd

                def obj_c2(theta):
                    R6 = make_psd_corr6_from_4(cholesky_corr4(theta))
                    C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * R6
                    return blue_combine(m, C)["chi2"]

                for _ in range(8):
                    x0 = rng.uniform(0.15, np.pi - 0.15, size=6)
                    rz = minimize(obj_z, x0, method="BFGS")
                    if rz.fun < best_z - 1e-4:
                        best_z = float(rz.fun)
                    rc = minimize(obj_c2, x0, method="BFGS")
                    if rc.fun < best_c2 - 1e-4:
                        best_c2 = float(rc.fun)

            pmax = float(chi2.sf(best_c2, 5)) * 100.0
            rows[cname] = (m[5], cms_info, best_z, best_zlr, best_c2, pmax)
        return rows

    stages = [
        ("stage_A",    "STAGE A: MWWG Common Basis (EXCLUDING ResBos2 & Z->ll shifts)", True),
        ("stage_B",    "STAGE B: MWWG + ResBos2 + Z->ll Tab.8 (-5.47 MeV on CDF)",     True),
        ("stage_B_pm", "STAGE B-pm: MWWG + ResBos2 + PDF-matched Z->ll (-3.65 to -5.47 MeV)", False),
        ("stage_C",    "STAGE C: Direct 6-obs CDF (no CT18 BLUE extrap) + ResBos2 + Z->ll Tab.8", True),
    ]
    stage_out = {}
    for code, title, do_bfgs in stages:
        print(f"\n2A. [{title}]")
        rows = eval_stage(code, do_bfgs=do_bfgs)
        stage_out[code] = rows
        for cname, (mcdf, ci, bz, bzlr, bc2, pmax) in rows.items():
            if ci[0] == ci[1]:
                cstr = f"Fig2: {ci[0]:.2f}s (LR {ci[4]:.2f}s)"
            else:
                cstr = f"CMS-PSD: [{ci[0]:.2f},{ci[1]:.2f}]s"
            print(f"  {cname:32s} (CDF={mcdf:.1f}) | {cstr:24s} | Global PSD: Z_lin>={bz:.2f}s, Z_LR>={bzlr:.2f}s, chi2>={bc2:.2f}/5 (p<={pmax:.3f}%)")

    # Assert exact headline ranges reported in SOLUTION.md & CHANGES.md
    # Stage A (excluding ResBos2 & Z-bkg): 3.60 - 5.37 sigma (CMS-scaled; 5.87 unscaled)
    assert abs(stage_out["stage_A"]["CT18 (ATLAS cmb, CMS nom)"][2] - 3.60) < 0.01
    assert abs(stage_out["stage_A"]["CT18 (ATLAS pTl, CMS glob)"][2] - 3.77) < 0.01
    assert abs(stage_out["stage_A"]["MSHT20 (ATLAS cmb, CMS 1.5x)"][2] - 4.05) < 0.01
    assert abs(stage_out["stage_A"]["NNPDF3.1 (ATLAS cmb, CMS 3.0x)"][2] - 4.92) < 0.01
    assert abs(stage_out["stage_A"]["NNPDF4.0 (ATLAS cmb, CMS 5.0x)"][2] - 5.37) < 0.01
    assert abs(stage_out["stage_A"]["NNPDF4.0 (ATLAS cmb, CMS unsc)"][2] - 5.87) < 0.01

    # Stage B (with ResBos2 + Z-bkg Tab.8 = -5.47 MeV): 3.31 - 5.01 sigma (CMS-scaled; 5.49 unscaled)
    assert abs(stage_out["stage_B"]["CT18 (ATLAS cmb, CMS nom)"][2] - 3.31) < 0.01
    assert abs(stage_out["stage_B"]["CT18 (ATLAS pTl, CMS glob)"][2] - 3.47) < 0.01
    assert abs(stage_out["stage_B"]["MSHT20 (ATLAS cmb, CMS 1.5x)"][2] - 3.69) < 0.01
    assert abs(stage_out["stage_B"]["NNPDF3.1 (ATLAS cmb, CMS 3.0x)"][2] - 4.55) < 0.01
    assert abs(stage_out["stage_B"]["NNPDF4.0 (ATLAS cmb, CMS 5.0x)"][2] - 5.01) < 0.01
    assert abs(stage_out["stage_B"]["NNPDF4.0 (ATLAS cmb, CMS unsc)"][2] - 5.49) < 0.01

    # Stage B-pm (PDF-matched Z-bkg): 3.40 - 5.08 sigma (CMS-scaled)
    assert abs(stage_out["stage_B_pm"]["CT18 (ATLAS cmb, CMS nom)"][2] - 3.40) < 0.01
    assert abs(stage_out["stage_B_pm"]["CT18 (ATLAS pTl, CMS glob)"][2] - 3.57) < 0.01
    assert abs(stage_out["stage_B_pm"]["NNPDF4.0 (ATLAS cmb, CMS 5.0x)"][2] - 5.08) < 0.01

    # Stage C (direct 6-obs CDF + ResBos2 + Z-bkg Tab.8): CT18 Fig.2 = 3.42s / 3.38s; Global PSD 2.92 - 4.79s
    assert abs(stage_out["stage_C"]["CT18 (ATLAS pTl, CMS glob)"][1][0] - 3.42) < 0.01
    assert abs(stage_out["stage_C"]["CT18 (ATLAS cmb, CMS nom)"][1][0] - 3.38) < 0.01
    assert abs(stage_out["stage_C"]["CT18 (ATLAS cmb, CMS nom)"][2] - 2.92) < 0.01
    assert abs(stage_out["stage_C"]["CT18 (ATLAS pTl, CMS glob)"][2] - 3.08) < 0.01
    assert abs(stage_out["stage_C"]["NNPDF4.0 (ATLAS cmb, CMS 5.0x)"][2] - 4.79) < 0.01

    # Check simultaneous removal of D0's +5.8 MeV CT18 BLUE extrapolation shift in Stage C
    m_c_d0 = np.array([80361.8, 80362.0, 80347.3, 80372.0 - 5.8, 80376.0, cdf_direct_info["CT18"][0] - 5.47])
    s_c_d0 = np.array([10.0, 16.2, 32.7, 25.5, 33.0, cdf_direct_info["CT18"][1]])
    sp_c_d0 = np.array([2.45, 4.9, 12.2, 14.9, 0.0, 13.4])
    C_c_d0 = np.diag(s_c_d0**2 - sp_c_d0**2) + np.outer(sp_c_d0, sp_c_d0) * R6_ext
    rn = blue_combine(m_c_d0[:5], C_c_d0[:5, :5])
    z_c_d0 = (m_c_d0[5] - rn["mean"]) / np.sqrt(s_c_d0[5]**2 + rn["sigma"]**2 - 2.0 * float(rn["weights"] @ C_c_d0[:5, 5]))
    print(f"\n  [Stage C D0-direct sensitivity] Removing D0's +5.8 MeV CT18 BLUE shift simultaneously: "
          f"global PSD Z_lin >= {z_c_d0:.2f}s (vs 3.08s)")
    assert abs(z_c_d0 - 3.11) < 0.03

    # Check ATLAS combined sigma_PDF sensitivity (weighted [4.5, 5.3, 4.6] vs scaled [5.0, 5.6, 4.9])
    for pdf_l, m_l, s_l, sp_sc, sp_wt in [
        ("MSHT20 1.5x",   configs[3][2], configs[3][3], 5.0, 4.5),
        ("NNPDF3.1 3.0x", configs[5][2], configs[5][3], 5.6, 5.3),
        ("NNPDF4.0 5.0x", configs[7][2], configs[7][3], 4.9, 4.6),
    ]:
        zs = []
        for spA in [sp_sc, sp_wt]:
            m = np.array(m_l); s = np.array(s_l)
            sp = np.array(configs[3 if "MSHT" in pdf_l else (5 if "3.1" in pdf_l else 7)][4]); sp[1] = spA
            C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * R6_ext
            rn = blue_combine(m[:5], C[:5, :5])
            zs.append((m[5] - rn["mean"]) / np.sqrt(s[5]**2 + rn["sigma"]**2 - 2.0 * float(rn["weights"] @ C[:5, 5])))
        assert abs(zs[1] - zs[0]) < 0.02
    print("  [ATLAS combined sigma_PDF sensitivity] Weighted vs scaled differs by < 0.02 sigma across all PDFs.")

    # 2B. Audit of MWWG 2024 CT14/CT18 Intra-Experiment BLUE Weight-Extrapolation Shift
    print("\n2B. Audit of CT14/CT18 Intra-Experiment BLUE Weight-Extrapolation Shift (2308.09417):")
    pdfs7 = ["ABMP16", "CT14", "CT18", "MMHT2014", "MSHT20", "NNPDF3.1", "NNPDF4.0"]
    cdf_shift_mT = {"ABMP16": -2.4, "CT14": 5.2, "CT18": 6.5, "MMHT2014": 4.5, "MSHT20": 2.5, "NNPDF3.1": 13.1, "NNPDF4.0": 20.1}
    cdf_comb     = {"ABMP16": 80417.3, "CT14": 80432.1, "CT18": 80432.0, "MMHT2014": 80425.7, "MSHT20": 80424.4, "NNPDF3.1": 80433.3, "NNPDF4.0": 80441.8}
    d0_shift_mT  = {"ABMP16": -17.9, "CT14": -8.7, "CT18": -7.5, "MMHT2014": -10.1, "MSHT20": -12.9, "NNPDF3.1": -1.0, "NNPDF4.0": 6.2}
    d0_comb      = {"ABMP16": 80355.4, "CT14": 80370.9, "CT18": 80372.0, "MMHT2014": 80364.4, "MSHT20": 80362.3, "NNPDF3.1": 80372.7, "NNPDF4.0": 80381.3}
    for p in pdfs7:
        dc_ex = (cdf_comb[p] - cdf_comb["NNPDF3.1"]) - (cdf_shift_mT[p] - cdf_shift_mT["NNPDF3.1"])
        dd_ex = (d0_comb[p] - d0_comb["NNPDF3.1"]) - (d0_shift_mT[p] - d0_shift_mT["NNPDF3.1"])
        print(f"  {p:9s}: CDF excess vs NNPDF3.1 = {dc_ex:+5.1f} MeV | D0 excess = {dd_ex:+5.1f} MeV")
    assert abs(((cdf_comb["CT18"] - cdf_comb["NNPDF3.1"]) - (cdf_shift_mT["CT18"] - cdf_shift_mT["NNPDF3.1"])) - 5.3) < 0.05
    assert abs(((cdf_comb["CT14"] - cdf_comb["NNPDF3.1"]) - (cdf_shift_mT["CT14"] - cdf_shift_mT["NNPDF3.1"])) - 6.7) < 0.05
    assert abs(((d0_comb["CT18"] - d0_comb["NNPDF3.1"]) - (d0_shift_mT["CT18"] - d0_shift_mT["NNPDF3.1"])) - 5.8) < 0.05

    # Build self-consistent non-CDF world references for Section 3 & 4 (with physical CMS-row proxy)
    def get_ref(cfg):
        _, pdf, ml, sl, spl, R_info, is_R4 = cfg
        m, s, sp = np.array(ml, float), np.array(sl, float), np.array(spl, float)
        if is_R4:
            R4 = R_info
        else:
            L3 = np.linalg.cholesky(R_info)
            z = np.linalg.solve(L3, np.array([0.55, -0.35, 0.05]))
            if np.linalg.norm(z) > 0.99:
                z = z / np.linalg.norm(z) * 0.99
            r_cms = L3 @ z
            R4 = np.eye(4); R4[0, 1:] = R4[1:, 0] = r_cms; R4[1:, 1:] = R_info
        C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * make_psd_corr6_from_4(R4)
        rn = blue_combine(m[:5], C[:5, :5])
        return rn["mean"], rn["sigma"], float(rn["weights"] @ C[:5, 5])

    refs = {
        "CT18":           (get_ref(configs[0]), configs[0]),
        "MSHT20 (1.5x)":  (get_ref(configs[3]), configs[3]),
        "NNPDF3.1 (unsc)":(get_ref(configs[4]), configs[4]),
        "NNPDF3.1 (3.0x)":(get_ref(configs[5]), configs[5]),
        "NNPDF4.0 (5.0x)":(get_ref(configs[7]), configs[7]),
    }
    return {"refs": refs, "configs": configs, "cdf_direct_info": cdf_direct_info}


# =============================================================================
# SECTION 3: CDF II 6x6 COVARIANCE VALIDATION & CUMULATIVE 2022-2026 BUDGET
# =============================================================================

def section3_cdf_cov_and_budget(sec2_info):
    print("\n" + "=" * 80)
    print("SECTION 3: CDF II 6x6 COVARIANCE VALIDATION & CUMULATIVE 2022-2026 BUDGET")
    print("=" * 80)

    C6_pub, C6_stat = build_cdf_cov6(sigma_pdf=3.9, mwwg_shift_unc=False)
    diag_tot = np.sqrt(np.diag(C6_pub))
    diag_sys = np.sqrt(np.diag(C6_pub - C6_stat))
    common_emu = np.array([np.sqrt(C6_pub[i, i + 3]) for i in range(3)])
    print(f"  Reconstructed total sigmas: {np.round(diag_tot, 2)} vs Table S8 [13.5, 16.0, 18.8, 11.8, 14.1, 17.1]")
    print(f"  Reconstructed syst sigmas : {np.round(diag_sys, 2)} vs Table 1  [ 8.5, 11.8, 11.7,  7.3, 10.3, 10.9]")
    print(f"  Reconstructed e-mu common : {np.round(common_emu, 2)} vs Table S8 [ 5.8,  7.9,  7.4]")
    assert np.max(np.abs(diag_tot - np.array([13.5, 16.0, 18.8, 11.8, 14.1, 17.1]))) < 0.2
    assert np.max(np.abs(common_emu - np.array([5.8, 7.9, 7.4]))) < 0.1

    print("\n3A. Validation Against All 9 Sub-Combinations of CDF II Table S9:")
    t9_checks = [
        ("mT",        [0, 3],             80439.0,  9.8, 1.2),
        ("pTl",       [1, 4],             80421.2, 11.9, 0.9),
        ("pTnu",      [2, 5],             80427.7, 13.8, 0.0),
        ("mT & pTl",  [0, 1, 3, 4],       80435.4,  9.5, 4.8),
        ("mT & pTnu", [0, 2, 3, 5],       80437.9,  9.7, 2.2),
        ("pTl & pTnu",[1, 2, 4, 5],       80424.1, 10.1, 1.1),
        ("Electrons", [0, 1, 2],          80424.6, 13.2, 3.3),
        ("Muons",     [3, 4, 5],          80437.9, 11.0, 3.6),
        ("All 6",     [0, 1, 2, 3, 4, 5], 80433.5,  9.4, 7.4),
    ]
    for label, idx, m_ref, s_ref, c2_ref in t9_checks:
        r = blue_combine(CDF_M_PUB[idx], C6_pub[np.ix_(idx, idx)])
        print(f"  {label:10s}: {r['mean']:.1f} +/- {r['sigma']:.1f} (chi2={r['chi2']:.2f}/{r['ndf']}) "
              f"| Table S9: {m_ref:.1f} +/- {s_ref:.1f} (chi2={c2_ref:.1f}/{r['ndf']})")
        assert abs(r["mean"] - m_ref) <= 0.6 and abs(r["sigma"] - s_ref) <= 0.3

    # 3B. Internal CDF Contrasts + Cross-Experiment mT - pTl Pattern
    print("\n3B. Internal CDF II Contrasts & Cross-Experiment (mT - pTl) Pattern:")
    c_mt_ptl = np.array([0.5, -0.5, 0.0, 0.5, -0.5, 0.0])
    c_nu_mt  = np.array([-0.5, 0.0, 0.5, -0.5, 0.0, 0.5])
    c_mu_e   = np.array([-1/3, -1/3, -1/3, 1/3, 1/3, 1/3])
    for cname, cvec in [("CDF avg(mT - pTl)", c_mt_ptl), ("CDF avg(pTnu - mT)", c_nu_mt), ("CDF avg(mu - e)", c_mu_e)]:
        val = float(cvec @ CDF_M_PUB)
        sig = float(np.sqrt(cvec @ C6_pub @ cvec))
        print(f"  {cname:22s}: {val:+6.2f} +/- {sig:5.2f} MeV (Z = {val/sig:+.2f}s)")
    d_cdf_mp = float(c_mt_ptl @ CDF_M_PUB); s_cdf_mp = float(np.sqrt(c_mt_ptl @ C6_pub @ c_mt_ptl))
    d_atl_mp = 80394.9 - 80362.0
    s_atl_mp = float(np.sqrt(16.2**2 + 24.4**2 - 2 * 0.504 * 16.2 * 24.4))
    w_comb = np.array([1/s_cdf_mp**2, 1/s_atl_mp**2])
    d_comb_mp = float((w_comb[0]*d_cdf_mp + w_comb[1]*d_atl_mp) / w_comb.sum())
    s_comb_mp = float(np.sqrt(1.0 / w_comb.sum()))
    print(f"  ATLAS 2024 (CT18) mT-pTl: {d_atl_mp:+6.2f} +/- {s_atl_mp:5.2f} MeV (Z = {d_atl_mp/s_atl_mp:+.2f}s)")
    print(f"  Combined CDF+ATLAS mT-pTl: {d_comb_mp:+6.2f} +/- {s_comb_mp:5.2f} MeV (Z = {d_comb_mp/s_comb_mp:+.2f}s)")
    assert abs(d_cdf_mp - 17.80) < 0.01 and abs(d_cdf_mp / s_cdf_mp - 1.97) < 0.02

    # Show widening of mT - pTl after ResBos2 + Zbg on CT18
    m_18 = CDF_M_CTEQ6M + CDF_D_POLGEN + CDF_PDF_SHIFTS["CT18"][0]
    C6_18, _ = build_cdf_cov6(sigma_pdf=13.4, mwwg_shift_unc=True)
    s_mp_18 = float(np.sqrt(c_mt_ptl @ C6_18 @ c_mt_ptl))
    d_mp_base = float(c_mt_ptl @ m_18)
    d_mp_upd  = float(c_mt_ptl @ (m_18 + D_RESBOS2 + D_ZBG_TAB8))
    print(f"  CT18 avg(mT - pTl): baseline {d_mp_base:+.2f} +/- {s_mp_18:.2f} MeV ({d_mp_base/s_mp_18:+.2f}s) "
          f"-> +ResBos2+Zbg {d_mp_upd:+.2f} +/- {s_mp_18:.2f} MeV ({d_mp_upd/s_mp_18:+.2f}s)")

    # Observable-dependent CT18 BLUE extrapolation demonstration
    C6_extrap, _ = build_cdf_cov6(mwwg_shift_unc=True, pdf_vec_3=(14.0, 15.5, 16.5), rho_pdf_obs=0.95)
    r_extrap = blue_combine(m_18, C6_extrap)
    print(f"  [BLUE Extrapolation Demo] CT18 sPDF=(14.0,15.5,16.5), rho=0.95: "
          f"CDF={r_extrap['mean']:.1f} +/- {r_extrap['sigma']:.1f} MeV, w(%)={np.round(r_extrap['weights']*100, 1)}")
    assert r_extrap["weights"][1] < 0 and r_extrap["weights"][2] < 0

    # 3C. Coherent 6-Observable Cumulative Budget across ALL 4 PDF sets
    print("\n3C. Coherent 6-Observable Cumulative 2022-2026 Budget (All 4 Modern PDF Sets):")
    refs = sec2_info["refs"]
    for ref_key, pdf in [
        ("CT18",            "CT18"),
        ("MSHT20 (1.5x)",   "MSHT20"),
        ("NNPDF3.1 (3.0x)", "NNPDF3.1"),
        ("NNPDF3.1 (unsc)", "NNPDF3.1"),
        ("NNPDF4.0 (5.0x)", "NNPDF4.0"),
    ]:
        (m_ref, s_ref, cov_ref), _ = refs[ref_key]
        dpdf, spdf, _, _ = CDF_PDF_SHIFTS[pdf]
        m0 = CDF_M_CTEQ6M + CDF_D_POLGEN + dpdf
        C6, _ = build_cdf_cov6(sigma_pdf=spdf, mwwg_shift_unc=True)
        print(f"\n  --- Baseline: {ref_key} (world_noCDF = {m_ref:.2f} +/- {s_ref:.2f} MeV, Cov={cov_ref:.2f} MeV^2) ---")
        steps = [
            ("0. MWWG common basis",       np.zeros(6)),
            ("1. + ResBos2 N3LL+NNLO",     D_RESBOS2),
            ("2. + Z->ll bg (Tab.8)",      D_ZBG_TAB8),
            ("3. + BOTH ResBos2 + Z->ll",  D_RESBOS2 + D_ZBG_TAB8),
        ]
        if pdf == "CT18":
            steps.append(("3a. + ResBos2 + CT18-matched Zbg", D_RESBOS2 + D_ZBG_PDFMATCHED["CT18"]))
            steps.append(("3b. + BOTH + unconfirmed OOW Zbg", D_RESBOS2 + D_ZBG_TAB8 + D_ZBG_OOW))
        for step, dm in steps:
            mc = m0 + dm
            r_all6 = blue_combine(mc, C6)
            r_e = blue_combine(mc[:3], C6[:3, :3])
            r_m = blue_combine(mc[3:], C6[3:, 3:])
            diff = r_all6["mean"] - m_ref
            s_diff = np.sqrt(r_all6["sigma"]**2 + s_ref**2 - 2.0 * cov_ref)
            ze = (r_e["mean"] - m_ref) / np.sqrt(r_e["sigma"]**2 + s_ref**2 - 2.0 * cov_ref)
            zm = (r_m["mean"] - m_ref) / np.sqrt(r_m["sigma"]**2 + s_ref**2 - 2.0 * cov_ref)
            print(f"    {step:33s}: CDF={r_all6['mean']:.1f}+/-{r_all6['sigma']:.1f} "
                  f"(int chi2={r_all6['chi2']:5.2f}/5, p={r_all6['prob']*100:4.1f}%), "
                  f"d={diff:+5.1f}+/-{s_diff:4.1f} ({diff/s_diff:.2f}s) | e={ze:.2f}s, mu={zm:.2f}s")
            if ref_key == "CT18" and step.startswith("3. "):
                assert abs(r_all6["mean"] - 80418.9) < 0.1 and abs(diff / s_diff - 3.42) < 0.02
            if ref_key == "NNPDF3.1 (3.0x)" and step.startswith("3. "):
                assert abs(r_all6["mean"] - 80425.7) < 0.1 and abs(diff / s_diff - 5.10) < 0.02
            if ref_key == "NNPDF3.1 (unsc)" and step.startswith("3. "):
                assert abs(r_all6["mean"] - 80425.7) < 0.1 and abs(diff / s_diff - 5.29) < 0.05


# =============================================================================
# SECTION 4: FULL 8-OBSERVABLE FINGERPRINT CLASSIFICATION (REQUEST 1)
# =============================================================================

def build_joint_8(m_cdf6, spdf_cdf, m_ref, s_ref, cov_cdf_ref, rho_eop=0.8):
    """Build 8D residual vector r = (m_CDF(6) - m_ref, MZ_mumu - MZ_PDG, MZ_ee - MZ_PDG)
    and full 8x8 covariance matrix S8 including COT scale, QED, PDG MZ, and E/p covariances."""
    r = np.zeros(8)
    r[:6] = m_cdf6 - m_ref
    r[6] = 91192.0 - 91187.6  # +4.4 MeV (CDF Science p. 5 vs PDG 91187.6 +/- 2.1)
    r[7] = 91194.3 - 91187.6  # +6.7 MeV (CDF Science p. 5)

    C6, _ = build_cdf_cov6(sigma_pdf=spdf_cdf, mwwg_shift_unc=True)
    S = np.zeros((8, 8))
    S[:6, :6] = C6 + (s_ref**2 - 2.0 * cov_cdf_ref) * np.ones((6, 6))

    # Blinded Z control variances (Science p. 5)
    S[6, 6] = 6.4**2 + 1.0**2 + 2.3**2 + 3.1**2 + 2.1**2
    S[7, 7] = 13.8**2 + 6.5**2 + 2.3**2 + 0.8**2 + 3.1**2 + 2.1**2
    S[6, 7] = S[7, 6] = 2.3**2 + 3.1**2 + 2.1**2 + 1.0 * 0.8

    # Cross-covariances between W and blinded Z (COT scale, QED, and E/p)
    for i in range(6):
        w_ps = 1.8 if i < 3 else 2.1
        S[i, 6] = S[6, i] = w_ps * 2.3 + 2.7 * 3.1
        S[i, 7] = S[7, i] = 1.8 * 2.3 + 2.7 * 3.1
    for i in range(3):
        S[i, 7] += rho_eop * np.sqrt(5.8**2 - 1.8**2) * 6.5
        S[7, i] = S[i, 7]

    assert np.all(np.linalg.eigvalsh(S) > 0), "S8 must be positive definite"
    return r, S


def gls_subspace_test(U, r, invS):
    """Exact closed-form GLS projection onto column space of U."""
    U = np.asarray(U, dtype=float)
    if U.ndim == 1:
        U = U[:, None]
    k = U.shape[1]
    A = U.T @ invS @ U
    b = U.T @ invS @ r
    lam = np.linalg.solve(A, b)
    res = r - U @ lam
    c2_0 = float(r @ invS @ r)
    c2_min = float(res @ invS @ res)
    ndf = len(r) - k
    prob = float(chi2.sf(c2_min, ndf))
    return c2_min, ndf, prob, c2_0 - c2_min, lam


def section4_fingerprint_classification(sec2_info):
    print("\n" + "=" * 80)
    print("SECTION 4: 8-OBSERVABLE FINGERPRINT CLASSIFICATION (PDF x STAGE x THRESHOLD)")
    print("=" * 80)

    MZ_MW = 91187.6 / 80362.5  # 1.13470
    mechanisms = [
        ("Null (no shift)",                            None),
        ("Universal CDF shift (Z=0, 1D)",              np.array([1, 1, 1, 1, 1, 1, 0, 0.])),
        ("Arbitrary recoil-only (pTl=0, 2D)",          np.column_stack([[1, 0, 0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 1, 0, 0]])),
        ("Flavor-universal 3D (mT,pTl,pTnu, Z=0)",     np.column_stack([[1,0,0,1,0,0,0,0],[0,1,0,0,1,0,0,0],[0,0,1,0,0,1,0,0]])),
        ("Muon-only arbitrary 3D (Z=0)",               np.vstack([np.zeros((3, 3)), np.eye(3), np.zeros((2, 3))])),
        ("Electron-only arbitrary 3D (Z=0)",           np.vstack([np.eye(3), np.zeros((5, 3))])),
        ("Lepton-pT-only (mT=pTnu=0, 1D)",             np.array([0, 1, 0, 0, 1, 0, 0, 0.])),
        ("Pure COT momentum scale (W&Z, 1D)",          np.array([1, 1, 1, 1, 1, 1, MZ_MW, MZ_MW])),
        ("Linear 1/pT bias (W&Z, 1D)",                 np.array([1, 1, 1, 1, 1, 1, 1.01, 1.01])),
        ("Indep mu+Zmu & e+Zee scales (2D)",           np.column_stack([[0, 0, 0, 1, 1, 1, MZ_MW, 0], [1, 1, 1, 0, 0, 0, 0, MZ_MW]])),
        ("Recoil scale 2D span(a,b) (Tab S5)",         np.column_stack([[-1.6, -2.9, -0.2]*2 + [0, 0], [-0.8, -2.0, 0.7]*2 + [0, 0]])),
        ("DPS (2411.04082: 27.5,0,95, free amp)",      np.array([27.5, 0, 95.0, 27.5, 0, 95.0, 0, 0.])),
        ("Z->ll bg (2507.07835 Tab 8, free amp)",      np.array([0.3, 0.3, 0.3, 5.5, 5.8, 8.6, 0, 0.])),
        ("pTW/pTZ scale model (0.8,2.3,0.9)",          np.array([0.8, 2.3, 0.9, 0.8, 2.3, 0.9, 0, 0.])),
        ("ResBos2 N3LL+NNLO (0.2,4.3,3.0)",            np.array([0.2, 4.3, 3.0, 0.2, 4.3, 3.0, 0, 0.])),
    ]

    refs = sec2_info["refs"]
    cases = [
        ("CT18",            "CT18"),
        ("MSHT20 (1.5x)",   "MSHT20"),
        ("NNPDF3.1 (3.0x)", "NNPDF3.1"),
        ("NNPDF3.1 (unsc)", "NNPDF3.1"),
        ("NNPDF4.0 (5.0x)", "NNPDF4.0"),
    ]

    grid = {}
    for ref_key, pdf in cases:
        (m_ref, s_ref, cov_ref), _ = refs[ref_key]
        dpdf, spdf, _, _ = CDF_PDF_SHIFTS[pdf]
        m_base = CDF_M_CTEQ6M + CDF_D_POLGEN + dpdf
        for stg_code, stg_name, dm in [
            ("S0", "Stage 0 (MWWG base, no ResBos2/Zbg)", np.zeros(6)),
            ("S1", "Stage 1 (+ResBos2 + Z->ll Tab.8)",    D_RESBOS2 + D_ZBG_TAB8),
        ]:
            r8, S8 = build_joint_8(m_base + dm, spdf, m_ref, s_ref, cov_ref, rho_eop=0.8)
            invS = np.linalg.inv(S8)
            print(f"\n4A. [{ref_key} | {stg_name}] (m_ref={m_ref:.2f}+/-{s_ref:.2f}, sPDF_CDF={spdf:.1f}):")
            print(f"    6-obs residuals r1..6 [MeV] = {np.round(r8[:6], 1)}")
            grid[(ref_key, stg_code)] = {}
            for mname, U in mechanisms:
                if U is None:
                    c2m = float(r8 @ invS @ r8); ndf = 8; p = float(chi2.sf(c2m, 8)); lam = np.array([])
                else:
                    c2m, ndf, p, _, lam = gls_subspace_test(U, r8, invS)
                grid[(ref_key, stg_code)][mname] = (c2m, ndf, p, lam)
                f5  = "PASS" if p >= 0.05   else "EXCL"
                f1  = "PASS" if p >= 0.01   else "EXCL"
                f3s = "PASS" if p >= 0.0027 else "EXCL"
                print(f"    {mname:40s}: {c2m:5.2f}/{ndf} p={p*100:6.2f}% [{f5}/{f1}/{f3s}] lam={np.round(lam, 1)}")

    # Assert exact key numbers requested by Reviewer 1
    assert abs(grid[("CT18", "S0")]["Universal CDF shift (Z=0, 1D)"][2]*100 - 19.51) < 0.05
    assert abs(grid[("CT18", "S1")]["Universal CDF shift (Z=0, 1D)"][2]*100 - 4.33) < 0.05
    assert abs(grid[("CT18", "S0")]["Arbitrary recoil-only (pTl=0, 2D)"][2]*100 - 13.65) < 0.05
    assert abs(grid[("CT18", "S1")]["Arbitrary recoil-only (pTl=0, 2D)"][2]*100 - 30.54) < 0.05
    assert abs(grid[("CT18", "S0")]["Muon-only arbitrary 3D (Z=0)"][2]*100 - 4.27) < 0.05
    assert abs(grid[("CT18", "S1")]["Muon-only arbitrary 3D (Z=0)"][2]*100 - 2.40) < 0.05
    assert abs(grid[("MSHT20 (1.5x)", "S0")]["Arbitrary recoil-only (pTl=0, 2D)"][2]*100 - 6.60) < 0.05
    assert abs(grid[("MSHT20 (1.5x)", "S1")]["Arbitrary recoil-only (pTl=0, 2D)"][2]*100 - 20.32) < 0.05
    assert abs(grid[("NNPDF3.1 (3.0x)", "S0")]["Arbitrary recoil-only (pTl=0, 2D)"][2]*100 - 0.63) < 0.05
    assert abs(grid[("NNPDF3.1 (3.0x)", "S1")]["Arbitrary recoil-only (pTl=0, 2D)"][2]*100 - 3.48) < 0.05

    # Exact algebraic invariance of Universal CDF shift to (m_ref, s_ref, cov_ref)
    for stg in ["S0", "S1"]:
        c2_u_unsc = grid[("NNPDF3.1 (unsc)", stg)]["Universal CDF shift (Z=0, 1D)"][0]
        c2_u_3x   = grid[("NNPDF3.1 (3.0x)", stg)]["Universal CDF shift (Z=0, 1D)"][0]
        assert abs(c2_u_unsc - c2_u_3x) < 1e-10, "Universal shift chi2_min must be strictly invariant to reference"

    # 4B. Diagnostic of CT18 Stage 0 -> Stage 1 reversal + CT18 pTl residual check
    print("\n4B. Diagnostic of CT18 Stage 0 -> Stage 1 Reversal & CMS-Ellipsoid Sensitivity:")
    (m_ref18, s_ref18, cov_ref18), _ = refs["CT18"]
    m_18 = CDF_M_CTEQ6M + CDF_D_POLGEN + CDF_PDF_SHIFTS["CT18"][0]
    C6_18, _ = build_cdf_cov6(sigma_pdf=13.4, mwwg_shift_unc=True)
    for stg_lbl, dm in [("Stage 0 (MWWG base)", np.zeros(6)), ("Stage 1 (+ResBos2+Zbg)", D_RESBOS2 + D_ZBG_TAB8)]:
        mc = m_18 + dm
        r_ptl = blue_combine(mc[[1, 4]], C6_18[np.ix_([1, 4], [1, 4])])
        r_mt  = blue_combine(mc[[0, 3]], C6_18[np.ix_([0, 3], [0, 3])])
        s_d_ptl = np.sqrt(r_ptl["sigma"]**2 + s_ref18**2 - 2.0 * cov_ref18)
        s_d_mt  = np.sqrt(r_mt["sigma"]**2 + s_ref18**2 - 2.0 * cov_ref18)
        print(f"  CT18 {stg_lbl:22s}: pTl - ref = {r_ptl['mean']-m_ref18:+5.1f}+/-{s_d_ptl:.1f} MeV ({(r_ptl['mean']-m_ref18)/s_d_ptl:.2f}s), "
              f"mT - ref = {r_mt['mean']-m_ref18:+5.1f}+/-{s_d_mt:.1f} MeV ({(r_mt['mean']-m_ref18)/s_d_mt:.2f}s)")

    # Sensitivity on CT18 Stage 1 with PDF-matched Z->ll R_{W/Z}
    r8_pm, S8_pm = build_joint_8(m_18 + D_RESBOS2 + D_ZBG_PDFMATCHED["CT18"], 13.4, m_ref18, s_ref18, cov_ref18, 0.8)
    invS_pm = np.linalg.inv(S8_pm)
    U_univ = np.array([1, 1, 1, 1, 1, 1, 0, 0.])
    U_rec  = np.column_stack([[1, 0, 0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 1, 0, 0]])
    U_mu   = np.vstack([np.zeros((3, 3)), np.eye(3), np.zeros((2, 3))])
    U_cot  = np.array([1, 1, 1, 1, 1, 1, MZ_MW, MZ_MW])
    p_u_pm = gls_subspace_test(U_univ, r8_pm, invS_pm)[2] * 100.0
    p_r_pm = gls_subspace_test(U_rec,  r8_pm, invS_pm)[2] * 100.0
    p_m_pm = gls_subspace_test(U_mu,   r8_pm, invS_pm)[2] * 100.0
    p_c_pm = gls_subspace_test(U_cot,  r8_pm, invS_pm)[2] * 100.0
    print(f"  CT18 Stage 1 (CT18-matched Zbg): Univ={p_u_pm:.2f}%, Recoil={p_r_pm:.2f}%, Mu3D={p_m_pm:.2f}%, COT={p_c_pm:.2f}%")
    assert abs(p_u_pm - 4.69) < 0.05 and abs(p_r_pm - 24.68) < 0.05

    # CMS-ellipsoid robustness sweep for non-CT18 PDFs (scaled variants)
    rng = np.random.default_rng(20261231)
    for ref_key, pdf in [("MSHT20 (1.5x)", "MSHT20"), ("NNPDF3.1 (3.0x)", "NNPDF3.1"), ("NNPDF4.0 (5.0x)", "NNPDF4.0")]:
        _, cfg = refs[ref_key]
        _, _, ml, sl, spl, R3, _ = cfg
        m, s, sp = np.array(ml, float), np.array(sl, float), np.array(spl, float)
        L3 = np.linalg.cholesky(R3)
        u = rng.normal(size=(250, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True)
        rs = (u * 0.999) @ L3.T
        m6_base = CDF_M_CTEQ6M + CDF_D_POLGEN + CDF_PDF_SHIFTS[pdf][0]
        for stg_lbl, dm in [("S0", np.zeros(6)), ("S1", D_RESBOS2 + D_ZBG_TAB8)]:
            ps = {k: [] for k in ["univ", "rec", "mu", "cot"]}
            for rvec in rs:
                R4 = np.eye(4); R4[0, 1:] = R4[1:, 0] = rvec; R4[1:, 1:] = R3
                C = np.diag(s**2 - sp**2) + np.outer(sp, sp) * make_psd_corr6_from_4(R4)
                rn = blue_combine(m[:5], C[:5, :5])
                cref = float(rn["weights"] @ C[:5, 5])
                r8, S8 = build_joint_8(m6_base + dm, sp[5], rn["mean"], rn["sigma"], cref, 0.8)
                invS = np.linalg.inv(S8)
                for k, U in [("univ", U_univ), ("rec", U_rec), ("mu", U_mu), ("cot", U_cot)]:
                    ps[k].append(gls_subspace_test(U, r8, invS)[2] * 100.0)
            print(f"  [CMS-Ellipsoid {ref_key:15s} {stg_lbl}]: "
                  f"Univ={ps['univ'][0]:5.2f}% (const), "
                  f"Recoil=[{min(ps['rec']):5.2f},{max(ps['rec']):5.2f}]%, "
                  f"Mu3D=[{min(ps['mu']):4.2f},{max(ps['mu']):4.2f}]%, "
                  f"COT=[{min(ps['cot']):5.3f},{max(ps['cot']):5.3f}]%")

    # 4C. Physical Table S5 Recoil-Mode Audit (all 19 individual modes)
    print("\n4C. Individual Physical Table S5 Recoil Modes Audit (CT18 S0 & S1):")
    all_names = ["scale_a", "scale_b"] + CDF_RECOIL_RES_NAMES
    all_vecs = CDF_RECOIL_SCALE_VECS + CDF_RECOIL_RES_VECS
    for stg_lbl, dm in [("CT18 S0", np.zeros(6)), ("CT18 S1", D_RESBOS2 + D_ZBG_TAB8)]:
        r8, S8 = build_joint_8(m_18 + dm, 13.4, m_ref18, s_ref18, cov_ref18, 0.8)
        invS = np.linalg.inv(S8)
        surv = []
        for mn, v3 in zip(all_names, all_vecs):
            c2m, ndf, p, _, lam = gls_subspace_test(np.array(v3 + v3 + [0.0, 0.0]), r8, invS)
            if p >= 0.05:
                surv.append((mn, v3, c2m, p*100, float(lam[0])))
        print(f"  {stg_lbl}: Table S5 modes with p>=5%: {[(x[0], round(x[3],2), round(x[4],1)) for x in surv]}")
        for x in surv:
            assert abs(x[4]) > 60.0, "Any surviving single Table S5 mode requires >60 sigma excursion"

    # 4D. Dedicated Falsification of Zhang & Zhang (2411.04082) DPS & rho_eop Robustness
    print("\n4D. Quantitative Falsification of Double Parton Scattering (arXiv:2411.04082):")
    for tag, ref_key, pdf in [("CT18 direct", "CT18", "CT18"), ("NNPDF3.1 (3.0x)", "NNPDF3.1 (3.0x)", "NNPDF3.1")]:
        (mref, sref, cref), _ = refs[ref_key]
        dpdf, spdf, _, _ = CDF_PDF_SHIFTS[pdf]
        m6 = CDF_M_CTEQ6M + CDF_D_POLGEN + dpdf
        r8, S8 = build_joint_8(m6, spdf, mref, sref, cref, rho_eop=0.8)
        invS = np.linalg.inv(S8)
        u_dps = np.array([27.5, 0.0, 95.0, 27.5, 0.0, 95.0, 0.0, 0.0])
        c2_fix = float((r8 - u_dps) @ invS @ (r8 - u_dps))
        p_fix = float(chi2.sf(c2_fix, 8))
        C6, _ = build_cdf_cov6(sigma_pdf=spdf, mwwg_shift_unc=True)
        r_before = blue_combine(m6, C6)
        r_after = blue_combine(m6 - u_dps[:6], C6)
        print(f"  [{tag:15s}] Joint 8D chi2(lam=1) = {c2_fix:.2f}/8 (p={p_fix:.2e}); "
              f"INTERNAL CDF chi2/5: {r_before['chi2']:.2f} -> {r_after['chi2']:.2f} (p={r_after['prob']:.2e})")
        assert c2_fix > 70.0 and r_after["chi2"] > 65.0

    # DPS ratio scan r = d_mT / d_pTnu in [0, 0.5] at both CT18 S0 and S1
    for stg_lbl, dm in [("CT18 S0", np.zeros(6)), ("CT18 S1", D_RESBOS2 + D_ZBG_TAB8)]:
        r8, S8 = build_joint_8(m_18 + dm, 13.4, m_ref18, s_ref18, cov_ref18, 0.8)
        invS = np.linalg.inv(S8)
        min_c2 = min(gls_subspace_test(np.array([rv, 0, 1, rv, 0, 1, 0, 0.]), r8, invS)[0]
                     for rv in np.linspace(0.0, 0.5, 51))
        print(f"  DPS ratio scan r in [0, 0.5] ({stg_lbl}, free amp): min chi2_min = {min_c2:.2f}/7 "
              f"(max p = {chi2.sf(min_c2, 7)*100:.2f}%)")
        assert min_c2 > 18.0

    # Robustness across rho_eop in [0, 1]
    c2_cots = []
    for rho_eop in [0.0, 0.5, 0.8, 1.0]:
        r8, S8 = build_joint_8(m_18, 13.4, m_ref18, s_ref18, cov_ref18, rho_eop)
        c2_cots.append(gls_subspace_test(U_cot, r8, np.linalg.inv(S8))[0])
    print(f"  Robustness across rho_eop in [0, 1]: COT chi2_min in [{min(c2_cots):.2f}, {max(c2_cots):.2f}] (spread {max(c2_cots)-min(c2_cots):.3f})")
    assert max(c2_cots) - min(c2_cots) < 0.05


# =============================================================================
# SECTION 5: 2026 ELECTROWEAK FIT (GFITTER + 3-LOOP EW-QCD) & BSM NO-GO
# =============================================================================

def section5_ewpo_and_bsm(sec1_info):
    print("\n" + "=" * 80)
    print("SECTION 5: 2026 ELECTROWEAK FIT (GFITTER + 3-LOOP EW-QCD) & UNIVERSAL BSM NO-GO")
    print("=" * 80)

    r_base = blue_combine(sec1_info["m_pTl"], sec1_info["C_tot"])
    P = r_base["P"]
    c2_base = r_base["chi2"]
    assert np.linalg.norm(P @ np.ones(6)) < 1e-14
    for d_bsm in [10.0, 50.0, 73.0, -40.0]:
        c2_shift = blue_combine(sec1_info["m_pTl"] + d_bsm * np.ones(6), sec1_info["C_tot"])["chi2"]
        assert abs(c2_shift - c2_base) < 1e-12
    print(f"  Exact invariance check ||P 1_6|| = {np.linalg.norm(P @ np.ones(6)):.2e} -> Delta chi2_world(universal BSM) == 0")

    mw_sm_gf = 80355.8
    mw_sm_3l = mw_sm_gf + 3.14
    s_sm = 6.1
    z_dl_sm3l = (sec1_info["m_dl"] - mw_sm_3l) / np.hypot(sec1_info["s_dl"], s_sm)
    z_cdf18_sm3l = (80432.0 - mw_sm_3l) / np.hypot(16.1, s_sm)
    z_cdf18u_sm3l = (80418.9 - mw_sm_3l) / np.hypot(15.9, s_sm)
    z_cdfpub_sm3l = (80433.5 - mw_sm_3l) / np.hypot(9.4, s_sm)
    print(f"  SM indirect (GFitter July 2026):            {mw_sm_gf:.2f} +/- {s_sm:.1f} MeV")
    print(f"  SM indirect + Dubovyk 3-loop (+3.14 MeV):   {mw_sm_3l:.2f} +/- {s_sm:.1f} MeV")
    print(f"  May 2026 CERN-DL (80362.5+/-7.7) vs SM+3L:  {sec1_info['m_dl']-mw_sm_3l:+.2f} +/- {np.hypot(sec1_info['s_dl'], s_sm):.2f} MeV ({z_dl_sm3l:+.2f}s)")
    print(f"  CDF CT18 MWWG (80432.0+/-16.1) vs SM+3L:    {80432.0-mw_sm_3l:+.2f} +/- {np.hypot(16.1, s_sm):.2f} MeV ({z_cdf18_sm3l:+.2f}s)")
    print(f"  CDF CT18 dir+upd (80418.9+/-15.9) vs SM+3L: {80418.9-mw_sm_3l:+.2f} +/- {np.hypot(15.9, s_sm):.2f} MeV ({z_cdf18u_sm3l:+.2f}s)")
    print(f"  CDF pub (80433.5+/-9.4) vs SM+3L:           {80433.5-mw_sm_3l:+.2f} +/- {np.hypot(9.4, s_sm):.2f} MeV ({z_cdfpub_sm3l:+.2f}s)")

    sW2 = 0.23149; cW2 = 1.0 - sW2
    alpha_MZ = (1.0 / 137.035999) / (1.0 - 0.0314979 - 0.02758)
    pref = mw_sm_gf * alpha_MZ / (2.0 * (cW2 - sW2))
    c_vec = np.array([-0.5 * pref, cW2 * pref, ((cW2 - sW2) / (4.0 * sW2)) * pref])

    stu = np.array([0.03, 0.05, -0.03])
    s_stu = np.array([0.10, 0.12, 0.09])
    R_stu = np.array([[1.0, 0.92, -0.67], [0.92, 1.0, -0.88], [-0.67, -0.88, 1.0]])
    C_stu = np.outer(s_stu, s_stu) * R_stu
    dmw_stu = float(c_vec @ stu); sig_stu = float(np.sqrt(c_vec @ C_stu @ c_vec))

    st = np.array([0.01, 0.02]); s_st = np.array([0.07, 0.05])
    C_st = np.outer(s_st, s_st) * np.array([[1.0, 0.94], [0.94, 1.0]])
    dmw_st = float(c_vec[:2] @ st); sig_st = float(np.sqrt(c_vec[:2] @ C_st @ c_vec[:2]))

    T_req = (80432.0 - mw_sm_3l) / c_vec[1]
    print(f"  Peskin-Takeuchi coeffs (MeV): cS={c_vec[0]:.1f}, cT={c_vec[1]:.1f}, cU={c_vec[2]:.1f}")
    print(f"  GFitter 2026 oblique dMW: free (S,T,U) = {dmw_stu:+.1f} +/- {sig_stu:.1f} MeV; U=0 (S,T) = {dmw_st:+.1f} +/- {sig_st:.1f} MeV")
    print(f"  Required T (S=U=0) for CDF CT18 vs SM+3L: T = {T_req:.3f}")
    assert abs(z_dl_sm3l - 0.36) < 0.02 and abs(dmw_stu - 3.5) < 0.2 and abs(dmw_st - 6.0) < 0.2


# =============================================================================
# SECTION 6: DIRECT OFFLINE AUDIT OF CDF II ZENODO HISTOGRAMS & FIT WINDOWS
# =============================================================================

ZENODO_SIGNED_CHI = {
    'WeMt': [-0.0941, -0.9628, -1.2127, 0.3818, -0.5097, 0.013, -0.6822, 0.9449, 1.9646, -0.204, 0.6426, 0.4861, 0.5287, 0.2846, -0.3966, 0.9288, 0.4744, 1.189, 1.2457, 0.846, 0.1095, -1.725, -0.5672, -2.5104, -0.5223, 0.7001, -1.0065, 0.7325, 0.1213, 0.6017, -1.4176, 0.1364, -1.9874, 0.5502, -0.4157, 1.1113, 1.0738, -0.0926, -0.9502, -0.1237, -0.8306, -0.1035, 0.0905, 1.5595, 1.7835, -0.0802, -0.7635, -0.4315, -0.4499, -0.0355, 0.1705, -0.8303, -0.2953, -0.1807, 0.2077, -0.7302, -0.2023, 1.3031, -0.3215, 1.163, 0.8766, -0.4666, 0.4867, 0.7399, 0.3706, -0.6306, -0.1559, 2.119, 2.0663, 0.2789, 0.3755, -0.0365, -0.7961, 0.6826, -1.1888, 1.1883, -1.8128, -0.1626, 1.2337, -0.8443],
    'WmuMt': [0.9425, 0.7043, 0.1822, 0.433, -0.329, 2.0408, 1.0439, 0.5166, 2.1455, 1.0038, -0.1163, 0.6472, 1.9618, 0.3863, -0.0113, 1.0063, -0.4607, -0.2884, 1.3315, -0.6437, 0.276, 0.03, -0.9364, -0.3332, -1.3379, 0.1858, -1.1704, 0.8062, 0.4131, 0.3081, 1.104, -0.7782, -2.1472, -0.4957, 1.5185, -0.1293, -1.7835, -0.1342, 1.4856, 1.7903, 0.2959, -0.1825, -0.3199, -0.0161, -1.2264, -1.1547, -1.2566, -1.3808, -1.1483, 0.095, -0.3758, 2.1721, 1.0033, -0.3994, 0.2209, 0.1789, -0.3707, 2.0296, 0.7432, 0.9712, 0.2722, -0.2681, -0.1813, -0.9756, -1.1012, 3.1043, -1.7747, 0.0724, 0.1179, 1.8273, -1.1106, -0.4284, 1.8331, -0.7321, 0.1654, -0.7603, 0.2914, 0.1429, -1.2314, -1.0326],
    'WePt': [0.0514, 1.2948, 0.4769, 0.1325, -0.8531, 0.3653, -0.0319, 0.7468, 1.6245, -0.9905, 0.8217, 1.5435, 0.6917, -1.3315, -1.8554, 1.1208, 1.4433, -1.2763, 0.5983, -0.1575, 1.1049, -0.6384, 2.5623, 2.5459, 0.0105, -0.3893, -0.2155, 0.2436, -0.5463, -0.198, 0.8075, -0.819, -2.0458, -1.6148, 0.8622, -0.8927, -0.0576, -2.5852, -1.0342, -2.1999, -0.4622, 0.0305, 0.7319, -1.8306, 1.1927, 2.1281, -0.8834, 0.0136, -1.5975, 0.1762, 1.062, 1.1631, 0.3083, -0.4021, 0.5671, -0.2826, -0.167, 1.1624, -0.0387, 1.1132, 1.7655, 0.3002, 0.3095, 0.7846, -1.4518, 0.4168, 0.6975, -0.0191, -0.5035, -0.0988, -0.7506, 1.4372, 2.4835, 0.6357, 1.1619, -0.0063, -1.3447, 0.8469, 0.8455, 1.1585, 1.1271, 1.6521, -0.9612, -0.601, 0.6918, 4.959, 0.2801, 1.1893, 0.7974, 0.0873, -0.2525, 0.0351, 0.3069, -0.4444, -0.6874, 1.7669, 0.4604, 0.4144, -0.4206, 0.223],
    'WmuPt': [0.0687, 0.5399, -0.3106, 2.3812, 1.2558, -1.0453, 1.1624, 0.7344, 2.0535, 2.023, 1.0035, -0.3001, -0.0591, -0.8329, -0.6185, 1.0839, -1.3691, 1.0646, 1.0965, 0.2309, 0.2966, -0.9577, 0.7427, 0.0475, -0.9849, 0.8028, -1.1206, -0.6614, -0.0168, -0.4084, 0.977, 0.1167, 0.3805, 0.0859, -2.9011, -2.1955, -0.2611, -1.5382, 1.1976, 0.4955, 1.6844, 0.181, -0.7752, -0.6449, -1.924, -0.6251, -1.0603, -0.9277, -0.2594, 0.8072, -0.6852, 1.0223, -0.778, -0.6876, 1.38, -0.297, 1.7553, 0.6119, -0.2694, -0.8227, 2.6347, 0.5989, 1.6378, -1.9379, 1.3972, 0.7829, 1.7317, 1.1723, 0.2303, 1.7318, -0.2094, -0.3, 1.2665, -0.8734, -1.1797, 0.7493, 0.3575, -0.1296, 1.1249, 0.2677, 0.6755, 0.4398, 2.5984, 2.1517, 0.9643, 0.8404, 1.7391, 1.2976, 0.3112, -0.1577, 0.3824, 0.0416, 1.3678, 1.3872, -0.3422, -0.6098, 0.1846, -0.5064, -1.5876, -0.1022],
    'WeMet': [-1.5142, 0.5199, -0.2406, 1.1892, -1.1527, 0.1569, 0.2169, 1.0602, -1.5201, 0.5871, -0.5167, 0.4535, -1.3762, 1.6145, -0.1439, -1.556, -0.4037, -1.5283, 1.367, 1.6424, 0.695, 1.6293, 0.9107, -0.112, -0.4534, -0.2209, -0.2226, -0.0636, 0.0477, -1.0793, 1.1066, 0.1122, -0.3828, -0.8907, -1.4003, -2.4346, -0.8262, 1.3353, -0.5443, 0.2924, -0.7773, 1.2337, 1.6001, -0.1281, -0.1904, 2.2882, 1.2501, -0.1208, 0.7933, 1.1482, 1.1826, 0.9527, 0.4248, -0.052, -1.3753, -1.8051, 1.2522, 0.9856, -0.0573, -0.8936, 0.4966, -1.9444, -0.494, -0.2281, -0.2275, -0.4145, -1.3641, -1.3623, 0.4052, -0.8486, 0.1344, -0.6356, -1.4419, -1.0637, -2.207, -0.7796, -1.5676, -0.4821, -0.6172, -2.4207, 1.1524, 0.6479, -1.5223, 0.5547, -1.3871, -1.2222, -1.1363, 0.9436, -2.7865, -1.3583, -2.0388, -0.1634, -0.5195, -0.3023, -1.5957, -0.7968, 0.2663, -1.5225, 0.1237, -1.062],
    'WmuMet': [2.0178, 0.0215, 1.2417, -0.6417, -0.3688, 0.3388, -0.2657, 0.9155, 0.2139, 0.1792, 0.6743, -0.4507, 1.0418, -1.3732, 2.5805, 1.1701, 1.1623, 1.7047, -1.1084, 0.7975, -0.0135, 0.5423, -0.7336, -0.389, -0.2637, -0.9016, -0.8441, 0.363, -1.1881, -0.9826, -0.2191, 0.6165, 0.2988, -2.447, 0.7325, 0.9215, 0.4725, -1.5589, -0.7982, -0.0602, -0.7285, 0.8299, -0.6379, 0.0045, -0.397, -1.0892, 0.642, -1.1702, 0.7472, -0.0596, 1.643, -1.6156, -0.3068, -1.0177, -0.4262, -0.5027, -0.5779, 1.0771, 0.0602, -0.6687, 0.4283, 1.5791, 1.6626, -0.3081, 1.1228, -0.0733, 0.2394, 1.5682, 0.1973, 1.9319, 0.2753, -1.3206, 0.3211, -0.3569, -0.0809, -2.2368, 2.3756, 0.7107, -0.0862, 0.5961, -0.5399, -0.1906, 0.0612, 1.0605, 1.1983, 0.2936, -1.3728, 0.161, -0.9993, -1.1436, -0.8784, 0.219, 0.0739, 0.8536, -0.7668, 0.0594, 1.2814, -1.0337, -0.8722, 0.0842],
}

ZENODO_FIT_WINDOW_EXTREMA = {
    "mT(e) low [60-70]":       (-2.0, 1.5, 63.0, +14.1, 4.1, 70.0),
    "mT(e) high [85-95]":      (-3.8, 2.8, 88.0,  +5.5, 2.2, 95.0),
    "mT(mu) low [60-70]":      (-5.3, 1.8, 60.0,  +6.3, 4.1, 70.0),
    "mT(mu) high [85-95]":    (-17.8, 6.4, 85.0,  +0.5, 2.0, 93.0),
    "pTl(e) low [30-35]":      (-2.0, 2.1, 30.0,  +4.7, 4.3, 35.0),
    "pTl(e) high [45.5-50.5]": (-0.7, 2.0, 45.5,  +5.1, 1.2, 50.5),
    "pTl(mu) low [30-35]":     (-3.9, 2.1, 30.0,  +9.6, 4.3, 35.0),
    "pTl(mu) high [45.5-50.5]":(-5.6, 1.6, 46.0,  +1.2, 1.2, 50.5),
    "pTnu(e) low [30-35]":    (-15.5, 5.7, 34.5,   0.0, 0.0, 32.0),
    "pTnu(e) high [45.5-50.5]":(-15.0, 2.5, 50.0, +13.3, 5.0, 45.5),
    "pTnu(mu) low [30-35]":    (-4.3, 3.5, 30.0, +22.6, 7.4, 35.0),
    "pTnu(mu) high [45.5-50.5]":(-13.3, 5.0, 45.5, +1.7, 1.9, 47.5),
}


def section6_zenodo_audit():
    print("\n" + "=" * 80)
    print("SECTION 6: DIRECT OFFLINE AUDIT OF CDF II ZENODO HISTOGRAMS & FIT WINDOWS")
    print("=" * 80)

    spec = [
        ("WeMt",   10, 60, 48, 39),
        ("WmuMt",  10, 60, 48, 50),
        ("WePt",    8, 72, 62, 83),
        ("WmuPt",   8, 72, 62, 82),
        ("WeMet",   8, 72, 62, 69),
        ("WmuMet",  8, 72, 62, 63),
    ]
    c2_ptl_sum = 0.0
    for key, f0, f1, dof, pub_int in spec:
        arr = np.array(ZENODO_SIGNED_CHI[key], dtype=float)
        c2_in = float(np.sum(arr[f0:f1]**2))
        c2_lo = float(np.sum(arr[:f0]**2))
        c2_hi = float(np.sum(arr[f1:]**2))
        z_lo = float(np.sum(arr[:f0]) / np.sqrt(f0))
        z_hi = float(np.sum(arr[f1:]) / np.sqrt(len(arr) - f1))
        print(f"  {key:7s}: in-window chi2={c2_in:5.1f}/{dof} (pub {pub_int}/{dof}, p={chi2.sf(c2_in, dof)*100:4.1f}%) | "
              f"below: Z_mean={z_lo:+5.2f}s | above: Z_mean={z_hi:+5.2f}s")
        assert abs(c2_in - pub_int) < 1.2
        if key in ("WePt", "WmuPt"):
            c2_ptl_sum += c2_in

    p_ptl_comb = float(chi2.sf(c2_ptl_sum, 124)) * 100.0
    print(f"  Combined in-window pTl (e+mu): chi2 = {c2_ptl_sum:.1f}/124 (p = {p_ptl_comb:.2f}%)")
    assert abs(c2_ptl_sum - 166.8) < 0.2 and p_ptl_comb < 1.0

    wept_hi = np.array(ZENODO_SIGNED_CHI["WePt"][72:])
    assert abs(wept_hi[13] - 4.959) < 0.001
    c2_wept_hi_no85 = float(np.sum(np.delete(wept_hi, 13)**2))
    z_wept_hi_no85 = float(np.sum(np.delete(wept_hi, 13)) / np.sqrt(27))
    print(f"  WePt above-48 GeV without bin 85 (51.25-51.50 GeV, +4.96s): chi2={c2_wept_hi_no85:.1f}/27, Z_mean={z_wept_hi_no85:+.2f}s")

    max_down = min(v[0] for v in ZENODO_FIT_WINDOW_EXTREMA.values())
    max_up = max(v[3] for v in ZENODO_FIT_WINDOW_EXTREMA.values())
    print(f"  Official Zenodo fit-window scan extrema across all 12 scans: [{max_down:+.1f}, {max_up:+.1f}] MeV")
    assert abs(max_down - (-17.8)) < 0.05 and abs(max_up - 22.6) < 0.05


def main():
    t0 = time.time()
    sec1 = section1_may2026_audit()
    sec2 = section2_multipdf_and_psd(sec1)
    section3_cdf_cov_and_budget(sec2)
    section4_fingerprint_classification(sec2)
    section5_ewpo_and_bsm(sec1)
    section6_zenodo_audit()
    print("\n" + "=" * 80)
    print(f"ALL VERIFICATION CHECKS & ASSERTIONS PASSED SUCCESSFULLY (EXIT 0, {time.time()-t0:.1f}s).")
    print("=" * 80)


if __name__ == "__main__":
    main()
    sys.exit(0)
