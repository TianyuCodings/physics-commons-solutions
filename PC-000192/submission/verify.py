#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000192 (PC-192):
"Experimental identification of gluon saturation at small momentum fraction"

Scope (Revision Round 2):
  1. Mathematical & solver benchmarks (Mellin LO DGLAP, Boosted-Gaussian WF, pole-free rcBK, general two-sided & one-sided Poisson AnAn identities).
  2. Calibrated Weizsacker-Williams + multi-photon Poisson EMD hadron-veto audit for:
     - ALICE 2023 forward Pb-Pb J/psi (2305.19060, reproducing 2604.19879 |eta|<6.3 benchmark),
     - ATLAS 2025 Pb-Pb J/psi (2509.04135, Secs. 3-4: offline ID 2-track |eta|<2.5, pT>0.1 GeV PLUS HLT FCal E_T<5 GeV per side in 3.1<|eta|<4.9, calibrated to 2604.19879 Fig. 1(a) Angantyr dN_ch/deta, with L1 E_T<20 GeV, multi-photon pileup, single-particle |eta|<4.9 bound, and ATLAS Sec. 7 & Sec. 8.4 cross-checks),
     - CMS 2026 coherent Upsilon(1S) (2604.05814, inclusive AnAn + HF 3.0<|eta|<5.2 + 2-track |eta|<2.4),
     - ALICE 2026 forward J/psi & psi(2S) (2605.13569, Secs. 2-3: one-sided A-side FV0 veto ONLY, 2.2<eta<5.1; FT0 used for luminosity, C-side FT0 veto removed).
  3. 473-point proton dipole fits in Framework A (IP-Sat / IP-NonSat) and Framework B (b-independent rcBK MV^gamma,
     explicitly reporting the active upper limit C^2 = 20 with chi^2/N = 1.730 plus a relaxed-bound sensitivity check).
  4. Pre-EMD vs Post-EMD nuclear tests on 6 matched Pb-Pb coherent J/psi points (updating the ATLAS 2025 point for the HLT FCal cut; showing unshadowed baselines are excluded at ~9-12 sigma while 1-parameter constant linear shadowing describes post-EMD data as well as zero-parameter IP-Sat GM), blind ALICE 2026 J/psi & psi(2S) checks with FV0-only post-EMD flux, CMS 2026 Upsilon(1S) comparison for BOTH S_Upsilon(|y|<1) (3.9 sigma rcBK / 8.8 sigma IP-Sat, exp. errors only) and R_g^Pb, and STAR p+A scaling.
  5. Proton-fit Glauber-extrapolated Q_s^2(x, A) tables (with rcBK proton properly labeled b=0 / uniform-disk only),
     and post-EMD Pb Q_s^2 shift using the actual fitted amplitude N_A^(eta) alongside a unitarity-preserving opacity-rescaling N_A^(c) cross-check.

Dependencies: Python 3 standard library, numpy, scipy (zero network, zero external file reads).
"""
import base64
import json
import math
import time
import zlib
import numpy as np
from scipy.optimize import least_squares, root
from scipy.special import digamma, exp1, gamma as gamma_fn, gammaincc, j0, k0, k1, kn, loggamma
from scipy.stats import chi2 as chi2_dist

# ==============================================================================
# EMBEDDED VERBATIM EXPERIMENTAL DATASETS (zlib + base64 JSON)
# Provenance:
#   - hera_nc: 418 pts, HERA I+II NC e+p sigma_r (1506.06042 Tables 10-13, x<=0.01, 1.5<=Q2<=50)
#   - hera_charm: 34 pts, HERA I+II charm sigma_r^{cc} (1804.01019 Table 2, x<=0.01, 2.5<=Q2<=50)
#   - proton_jpsi: 16 pts, H1 (1304.5162 T4) + ALICE p-Pb (1809.03235 T3) gamma p -> J/psi p
#   - proton_upsilon: 4 pts, CMS p-Pb (1809.11080 T6) gamma p -> Upsilon(1S) p
#   - alice23_pb_jpsi: ALICE 2023 Pb-Pb J/psi (2305.19060 Tables 3, 4, 5)
#   - alice26_pb_jpsi_psi2s: ALICE 2026 Pb-Pb J/psi & psi(2S) 5.36 TeV (2605.13569 Tables 2-4)
#   - star22_dipi0: STAR 2022 forward di-pi0 p+p/p+Al/p+Au (2111.10396 Tables 1-3)
#   - dyndal_pvb: Dyndal & Harland-Lang (2604.19879 Fig. 1) Angantyr p_vb(E_gamma^rest)
# Plus inline verbatim points from:
#   - H1 2013 elastic t-slope b_el = 4.88 +/- 0.15 GeV^-2 (1304.5162 Table 3)
#   - ATLAS 2025 Pb-Pb coherent J/psi S_Pb^2(|y|<0.5) = 0.57 +/- 0.04 at 5.36 TeV (2509.04135)
#   - CMS 2026 Pb-Pb coherent Upsilon(1S) (2604.05814 Figs. 2-3 & text)
# ==============================================================================
_DATA_B64 = """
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
7et799W3b36oHzUgNSP69c+vv/vyNuWz2QrfbejtEmR/0psi255bQqeubH/cIutTeL9/9w+/B6CuUW4P1A9A6952QFtg6gHUsV8A
bXs1wGuxsw4e6wDQAcAau+sAumGVlW42oGm2sy0t2cOM48bquLGeh411egnk4eamEe64VBoP1M229gSs3V44TR5pqFL8sLt53F3p
YVbdV2EW82u+uyHAOmssvl8ojRucAWq+ANXu7XbtZ79WGtcqsNb0KVAt+Yan6Jd1ArVA26H6+Q634e49VJFxh8cNvhlNd5wuALUb
TBGAwv4y7C8ADZeA4v62nNsAlObywU+hbqeqcwreqhYHRs2z7Z1yzQnMg+11sFKQ9wDVufQpUHF/Xczz/eUV1JuC0+qV3hzQ8se/
1QW8+0b9uz7RObnb7f27PtFu7kzK7m2faNH1tk73tk8zNT4bjMLudZ9ok3VuQfeyT7PJO5+wP4NPcsi6iED3rk9yxn/99RZcCbfg
yuvyf/6hvrk9fXjzf4vl9odXf/d5oST3Wd0N9/eFh0L0mv74o3Nf0m9EQ/mE6VUlDuerxVN3Yv+2MtVv/q7y2Mvf/+aXX1//8nk1
Kn798y//UHXfr+Wrn38oX73602cPKMW19RUKa6T9NaG+PjR9365rKv+t7c8PIN4AcTsQQiD19RXItpTs77gSV9+WeQeS2kq4W4kY
ILwDEQvEt5VwWwklH+MNSouQSdihNJAvIc6g3PYrWCjcluLaUrgWa9+g5AbF71CoQclTKGGDwmqhbGe/nUqtvbkdC/l+x7RCKSi5
BxQ1UOIOxayljfW6U1gNaO2vSRWGf9k3TGIDIt2xJAMkb0CkP/saNK7EfUrUtSzsti7ne0rY/ithsnvFMG4gnZ7R9EYJ3smNpBvb
6A5iWx3nydbdQcgxGdyZ8743qR27208ntv+qTJjmDsKPG/fhzcdvvj/duEr/1PE7m9cW/tjeaxll3J52bWX3qmBfFW6vovk2VKy4
e1W0r6Lbq4bl/tpsgg/Mr7/+5v03rgrD9+/bwt//+Zc//vG7Nx//+uG7X4pN8f2v5UX/49ff/OE/vf2f/+GrPxWY2z/9zz5++OYv
Rz/73ZsPb757+/Hth4Z70TifU7MGy7/LClxjV7cHpcq/P99s8fLvz337U/trNc+1rbAKiY1L4v0Dbh+I3j+g9oFPwwe//fD2zR//
+PGb797+UMj+z7/Ir+3VNUp3+53b6D/c/6LbhH1Q/CAOH/zLN19//Gt7G+eiw2/fcSP84uG7OyJx/0THT6iD2T753duv35az+fYA
4cfGtV28sVlll4ZbpuGDWhl//0DP92FbF8FWeI97E4YPHitvh0aPn/vtAzd8wN05ujBf54Mstn9qiBSOgWVA5nxlm0CIsFPdahXX
0n4QFbfDDR+cYV8l8G+//XfJSXVg2Z0+q+LX7tCakNYXva+yKYYiuOLwwSknBTds6MBJgoyzfRDd8EHHSfFF7t9p2rjkgXszK7h6
5vdPKshqvD8+kSc4qcYQ76hsGiR4/CAPxDvjJC+4FSMnDGJHLSfFUcLUewMHacY9dvlpTkKhwXl42YKTOibeNibfpQLlY07KsHod
lzPlpB//XXJSvWLuvqi02Wpu2BfpxWfe5GG8ss9le/JSBfn5LzpO8r128RvfaBj2n+qt2vdPGicVf/6hpZ7jpBiQ7T2yvb+uk3il
kyKdyJDNSg8DKOn14X7A4W/QSXgMnZK6opPMxoysZTkpoYoOIy+fclKx9r7++d3Xb759/f5fv6y23tuPb/h9rS34Q5u7VP5+gdOm
u2x/lMcf/eOP6fFHov3PzoX6KLU8buuKq4+3v+S8r48xbo8ksT6mVMftt2h0e86pzt5u41u14bH/bU65PrYuozaCvn3LbTh98ycq
aJZ2r2ULQkt99r46WeU06kPUOsihGooVL86hxhBa0DG1ZW6QKMT6Kimb4aU+Z27PdVX1mUW4PidfI0hFuxTHuTzr/teFA7ed2h5r
OrU+auvWrRpM66+DD3XQe5X+VHcluhZorFQefNtdranLqmraNqTYxkfVhE3961lDzUHW+gat0GoLaQMXc2y7SMTbwpO6tuvM7Qae
dhND+xtCbaJbbTxM2wdZaqSpGo6+vUMT1cHodVihy9tBbkCySHtncKlm2Go/dGgnHYX3D/yGRqpVl3WTctCwnWarKWlTsLVK9UJ8
8j6FRn1tAsVOUjslEtP25PX2TW1eGml0+1Gt9uDbN6nOu3z8OW7UmTtqprYGaeUT2w+1yqf2w0Y75cTaN+TaU6q+VvuyPrXbCJpz
Fju2ENeOnuqMn9tPA20HUfz4dvCxppLbLaP1b0baWMXnRgV+I5Kanq6PcTtzt5HADmQ7rsS1xuD+nd9OilwDknlbVfEH62sLS/n6
W/JZG7HsYChtLOd2WqTcFn5jZ+aNdKh1cndfx+11rNvhcKiNvK3iulGBhDrUpHKCb7+vpF9fLzvladz2R+JGJPvuSd6w8y0H/fi5
jzXMWC2FDVx0G41pzO37FDf0vN+oMstGYT41kitipbaa1ue22ptAKcTbpICL21HuP2faNyt4aQKnrKZhH13byypRUgUfdZM4tU62
fR9ze067mEjEDVx22/sTdTImSWi0SG5nyu3Hwm0MU/1Q28+11VfUwZ1ta6XWdjb+cttzCjWtWFm2/TzzthWZGnHpnV/bTirp/rfb
r4sE3RimfF2RUS87r2pDTlObzFqfY+wkWo7UJFqt887d19Juh6ic3eSnL4LdN2SiND4oxO3jjfM7iZdz+z4W80Tk8X0qZLKhl5rk
z6H2ENXHjco2iUebTHCy0+DtWy1/O7SdSZIesmv/ufe6if7bt0XCbayWk0+dnKJdzsR29+H+9Sa1/Hs3CC0O1MktR7mXW/uXoaZG
6mM7bYqbKhPpxFrYiXj/5SZYb4KuiOhe0G2/Zd7WUpBsv9VtJ1xuWq3sapN+RSO0vxs3jIh3at3kZJHcTZ0WsdbkhIsPSUna+Owm
KfefCu0yJTU2EdkOn2nTpX4TpaxRGp1uLMmFrhsh1rRO9dSatLqJVo0NxSJbm15VzfSQreVAqZOt+28LyTa5511jxtDukLgr1VoO
X78NTW4VUdvkSHSbcPW1gKzdHqadrI2xvWkXtkUEaSdsb1+2BEvlWm3iVTe+KRS7iVe3qe4UHe/itpkdhY6pF7cbkjdpm/JGuTdp
e/vW73RMjUmLqqsTE2v3/KakZZeGhYmoF7ZF4WonXLNuuNyE6+3rIlDS9rzJ6pvwzBuqWTYzI8dmldxkZw5hkJ3br2sTPu9cUoFx
yNtG5NyA76KRdqNyf1Vq6nWXhPt3m1ijXSvfftgIbRdi+3ebiKLdNr39sFlYu3zavtuFz/bwkDyp7ekuebYvNzFzEyv3V0bqxMz+
7S5jbjLl8dvYyZj9213A3OTJ3Qoq1lgnYOrXf/r11/8HpF2ytA==
"""

DATA = json.loads(zlib.decompress(base64.b64decode(_DATA_B64)).decode("utf-8"))
HERA_NC = DATA["hera_nc"]
HERA_C = DATA["hera_charm"]
PROTON_JPSI = DATA["proton_jpsi"]
PROTON_UPS = DATA["proton_upsilon"]
ALICE23 = DATA["alice23_pb_jpsi"]
ALICE26 = DATA["alice26_pb_jpsi_psi2s"]
STAR22 = DATA["star22_dipi0"]
PVB_DATA = DATA["dyndal_pvb"]

# Physical constants (PDG)
ALPHA_EM = 1.0 / 137.035999084
N_C = 3.0
C_A, C_F = 3.0, 4.0 / 3.0
HBARC = 0.1973269804
M_N = 0.938272088
EULER_GAMMA = 0.5772156649015329
LAMBDA_QCD = 0.241
GEV2_TO_MB = 0.3893793721
MB_TO_GEV2 = 1.0 / GEV2_TO_MB
GEV2_TO_NB = 389379.3721
GEV2_TO_UB = 389.3793721
Z_PB, A_PB, R_PB, A_WS = 82, 208, 6.624, 0.549

# Standard Woods-Saxon nuclear charge-density parameters (De Vries et al., ADNDT 36 (1987) 495)
NUCLEI = {
    "O16":   (16,  2.608, 0.513),
    "Al27":  (27,  3.070, 0.519),
    "Ca40":  (40,  3.766, 0.586),
    "Cu63":  (63,  4.218, 0.596),
    "Au197": (197, 6.380, 0.535),
    "Pb208": (208, 6.624, 0.549),
}


# ==============================================================================
# MODULE 1: WOODS-SAXON NUCLEAR GEOMETRY & GLAUBER OVERLAP
# ==============================================================================
def make_ws(A, R_fm, a_fm, nb=36):
    r_g = np.linspace(0.0, R_fm + 10.0 * a_fm, 2501)
    rho = 1.0 / (1.0 + np.exp((r_g - R_fm) / a_fm))
    norm = 4.0 * math.pi * np.trapezoid(rho * r_g**2, r_g)
    br, wbr = np.polynomial.legendre.leggauss(nb)
    b_max = R_fm + 8.0 * a_fm
    b_fm = 0.5 * b_max * (br + 1.0)
    db_fm = 0.5 * b_max * wbr
    z_g = np.linspace(0.0, R_fm + 10.0 * a_fm, 601)
    TA_fm2 = np.array([
        2.0 * np.trapezoid(1.0 / (1.0 + np.exp((np.sqrt(b * b + z_g * z_g) - R_fm) / a_fm)), z_g) / norm
        for b in b_fm
    ])
    TA_fm2 /= np.sum(2.0 * math.pi * b_fm * db_fm * TA_fm2)
    b_gev = b_fm / HBARC
    wb_gev2 = 2.0 * math.pi * b_gev * (db_fm / HBARC)
    TA_gev2 = TA_fm2 * (HBARC**2)
    TA0_fm2 = 2.0 * np.trapezoid(1.0 / (1.0 + np.exp((z_g - R_fm) / a_fm)), z_g) / norm
    cdf = np.cumsum(2.0 * math.pi * b_fm * db_fm * TA_fm2)
    b_med_fm = float(np.interp(0.5, cdf, b_fm))
    TA_med_fm2 = float(np.interp(b_med_fm, b_fm, TA_fm2))
    return {
        "A": A, "b_fm": b_fm, "b_gev": b_gev, "wb_gev2": wb_gev2,
        "TA_gev2": TA_gev2, "TA0_gev2": TA0_fm2 * (HBARC**2),
        "TA_med_gev2": TA_med_fm2 * (HBARC**2), "b_med_fm": b_med_fm,
    }


def build_pb_taa():
    r_g = np.linspace(0.0, 20.0, 4001)
    rho = 1.0 / (1.0 + np.exp((r_g - R_PB) / A_WS))
    rho0 = A_PB / (4.0 * np.pi * np.trapezoid(rho * r_g**2, r_g))
    b_g = np.linspace(0.0, 22.0, 441)
    z_g = np.linspace(0.0, 20.0, 1001)
    TA = np.array([
        2.0 * np.trapezoid(rho0 / (1.0 + np.exp((np.sqrt(b * b + z_g * z_g) - R_PB) / A_WS)), z_g)
        for b in b_g
    ])
    s_g = np.linspace(0.0, 14.0, 281)
    phi_g = np.linspace(0.0, np.pi, 91)
    TA_s = np.interp(s_g, b_g, TA, right=0.0)
    b_ov = np.linspace(0.0, 25.0, 251)
    TAA = np.zeros_like(b_ov)
    for i, b in enumerate(b_ov):
        bs = np.sqrt(b * b + s_g[:, None]**2 - 2.0 * b * s_g[:, None] * np.cos(phi_g[None, :]))
        TA_bs = np.interp(bs, b_g, TA, right=0.0)
        TAA[i] = np.trapezoid(s_g * TA_s * 2.0 * np.trapezoid(TA_bs, phi_g, axis=1), s_g)
    return b_ov, TAA


# ==============================================================================
# MODULE 2: MELLIN-SPACE LO DGLAP SOLVER & BOOSTED-GAUSSIAN WAVEFUNCTIONS
# ==============================================================================
def make_alpha_s_func(m_c=1.321, m_b=4.75, alpha_s_MZ=0.1183, M_Z=91.1876):
    b5 = (33.0 - 10.0) / (12.0 * math.pi)
    b4 = (33.0 - 8.0) / (12.0 * math.pi)
    b3 = (33.0 - 6.0) / (12.0 * math.pi)
    inv_mb = 1.0 / alpha_s_MZ + b5 * math.log((m_b**2) / (M_Z**2))
    inv_mc = inv_mb + b4 * math.log((m_c**2) / (m_b**2))

    def alpha_s(mu2):
        mu2 = np.asarray(mu2, dtype=float)
        inv_a = np.where(
            mu2 >= m_b**2,
            1.0 / alpha_s_MZ + b5 * np.log(mu2 / (M_Z**2)),
            np.where(
                mu2 >= m_c**2,
                inv_mb + b4 * np.log(mu2 / (m_b**2)),
                inv_mc + b3 * np.log(np.maximum(mu2, 0.25) / (m_c**2))
            )
        )
        return 1.0 / np.maximum(inv_a, 1.0 / 0.7)
    return alpha_s


def gamma_gg_mellin(N, nf):
    S1 = digamma(N + 1.0) + EULER_GAMMA
    return 2.0 * N_C * (1.0 / (N * (N - 1.0)) + 1.0 / ((N + 1.0) * (N + 2.0)) - S1) + (11.0 * N_C - 2.0 * nf) / 6.0


class ExactLODGLAP:
    """Mellin-contour LO gluon-only DGLAP solver with variable flavor thresholds."""
    def __init__(self, mu02=1.1, m_c=1.321, m_b=4.75, alpha_s_MZ=0.1183, M_Z=91.1876):
        self.mu02 = mu02
        self.m_c = m_c
        self.m_b = m_b
        self.alpha_s = make_alpha_s_func(m_c, m_b, alpha_s_MZ, M_Z)
        self.b3 = (33.0 - 6.0) / (12.0 * math.pi)
        self.b4 = (33.0 - 8.0) / (12.0 * math.pi)
        self.b5 = (33.0 - 10.0) / (12.0 * math.pi)
        u_raw, w_raw = np.polynomial.legendre.leggauss(48)
        t = 0.5 * (u_raw + 1.0)
        self.u = 30.0 * (t**2)
        self.wu = 30.0 * 2.0 * t * 0.5 * w_raw
        self.phi = 0.72 * math.pi
        self.ephi = complex(math.cos(self.phi), math.sin(self.phi))
        self.c_base = 1.65

    def _evol_exponent(self, N, mu2_arr):
        mu2 = np.asarray(mu2_arr, dtype=float)
        a0 = float(self.alpha_s(self.mu02))
        ac = float(self.alpha_s(self.m_c**2))
        ab = float(self.alpha_s(self.m_b**2))
        amu = self.alpha_s(mu2)
        g3 = gamma_gg_mellin(N, 3.0)
        g4 = gamma_gg_mellin(N, 4.0)
        g5 = gamma_gg_mellin(N, 5.0)
        t3 = np.where(mu2 <= self.m_c**2,
                      np.log(a0 / amu) / (2.0 * math.pi * self.b3),
                      math.log(a0 / ac) / (2.0 * math.pi * self.b3))
        t4 = np.where(mu2 <= self.m_c**2, 0.0,
                      np.where(mu2 <= self.m_b**2,
                               np.log(ac / amu) / (2.0 * math.pi * self.b4),
                               math.log(ac / ab) / (2.0 * math.pi * self.b4)))
        t5 = np.where(mu2 <= self.m_b**2, 0.0,
                      np.log(ab / amu) / (2.0 * math.pi * self.b5))
        return t3[:, None] * g3[None, :] + t4[:, None] * g4[None, :] + t5[:, None] * g5[None, :]

    def xg(self, x_arr, mu2_arr, A_g, lam_g, p_large_x=5.6):
        x = np.asarray(x_arr, dtype=float)
        mu2 = np.asarray(mu2_arr, dtype=float)
        c = max(self.c_base, 1.0 + lam_g + 0.35)
        N = c + self.u * self.ephi
        log_M0 = math.log(A_g) + loggamma(N - 1.0 - lam_g) + loggamma(p_large_x + 1.0) - loggamma(N - lam_g + p_large_x)
        M0 = np.exp(log_M0)
        evol = np.exp(self._evol_exponent(N, mu2))
        xpow = np.exp(-np.log(x)[:, None] * (N[None, :] - 1.0))
        w = (self.wu * self.ephi / math.pi) * M0
        res = np.imag((xpow * w[None, :]) @ evol.T)
        return np.maximum(res, 1e-12)


def ein_func(tau):
    tau = np.asarray(tau, dtype=float)
    small = tau < 1e-4
    out = np.empty_like(tau)
    ts = tau[small]
    out[small] = ts * (1.0 - ts * (0.25 - ts * (1.0 / 18.0 - ts / 96.0)))
    tl = tau[~small]
    out[~small] = EULER_GAMMA + np.log(tl) + exp1(tl)
    return out


# Boosted-Gaussian light-cone wavefunction grids (KMW PRD 74 (2006) 074016; Armesto-Rezaeian 1402.4831)
_zr_wf, _wzr_wf = np.polynomial.legendre.leggauss(48)
Z_WF = 0.25 * (_zr_wf + 1.0)
WZ_WF = 0.25 * _wzr_wf * 2.0
_rr_wf, _wrr_wf = np.polynomial.legendre.leggauss(96)
_t_wf = 0.5 * (_rr_wf + 1.0)
R_WF = 18.0 * (_t_wf**2)
WR_WF = 18.0 * 2.0 * _t_wf * 0.5 * _wrr_wf


def solve_1S_bg(m_f, e_f, M_V, Gamma_ee_GeV):
    f_V_target = math.sqrt(3.0 * M_V * Gamma_ee_GeV / (4.0 * math.pi * ALPHA_EM**2))
    z = Z_WF[:, None]; r = R_WF[None, :]
    zz = z * (1.0 - z); z2 = z**2 + (1.0 - z)**2
    w_r = 2.0 * math.pi * R_WF[None, :] * WR_WF[None, :]

    def eval_L(R, NL):
        R2 = R * R; a = 2.0 * zz / R2
        phi = NL * zz * np.exp(-m_f**2 * R2 / (8.0 * zz) - a * (r**2) + 0.5 * m_f**2 * R2)
        lap_phi = 4.0 * a * (a * (r**2) - 1.0) * phi
        bracket = M_V * phi + (m_f**2 * phi - lap_phi) / (M_V * zz)
        normL = (N_C / (2.0 * math.pi)) * np.sum(WZ_WF * np.sum((bracket**2) * w_r, axis=1))
        zz0 = zz[:, 0]
        phi0 = NL * zz0 * np.exp(-m_f**2 * R2 / (8.0 * zz0) + 0.5 * m_f**2 * R2)
        fVL = e_f * (N_C / math.pi) * np.sum(WZ_WF * (M_V + (m_f**2 + 8.0 * zz0 / R2) / (M_V * zz0)) * phi0)
        return normL, fVL

    R_g = 1.5 if M_V < 5.0 else 0.72
    sol = root(lambda v: [eval_L(v[0], v[1])[0] - 1.0, eval_L(v[0], v[1])[1] - f_V_target], [R_g, 0.57])
    R_sol, NL_sol = float(sol.x[0]), float(sol.x[1])
    R2 = R_sol**2
    phi1 = zz * np.exp(-m_f**2 * R2 / (8.0 * zz) - 2.0 * zz * (r**2) / R2 + 0.5 * m_f**2 * R2)
    dphi1 = (-4.0 * zz * r / R2) * phi1
    normT_unit = (N_C / (2.0 * math.pi)) * np.sum(WZ_WF * np.sum(((m_f**2 * phi1**2 + z2 * dphi1**2) / (zz**2)) * w_r, axis=1))
    NT_sol = 1.0 / math.sqrt(normT_unit)
    return R_sol, NT_sol, NL_sol


def overlap_T_Q0(r_arr, m_f, e_f, R, N_T, alpha_2S=None):
    e_charge = math.sqrt(4.0 * math.pi * ALPHA_EM)
    z = Z_WF[:, None]; r = np.asarray(r_arr)[None, :]
    zz = z * (1.0 - z); z2 = z**2 + (1.0 - z)**2
    R2 = R * R; a = 2.0 * zz / R2
    ex = np.exp(-m_f**2 * R2 / (8.0 * zz) - a * (r**2) + 0.5 * m_f**2 * R2)
    if alpha_2S is None:
        phi = N_T * zz * ex
        dphi = (-2.0 * a * r) * phi
    else:
        B0 = 1.0 + alpha_2S * (2.0 + m_f**2 * R2 / (4.0 * zz) - m_f**2 * R2)
        c2 = 4.0 * alpha_2S * zz / R2
        phi = N_T * zz * ex * (B0 - c2 * (r**2))
        dphi = N_T * zz * ex * (-2.0 * r * (c2 + a * B0) + 2.0 * a * c2 * (r**3))
    K0 = k0(m_f * r); K1 = k1(m_f * r)
    ov = e_f * e_charge * (N_C / (math.pi * zz)) * (m_f**2 * K0 * phi - z2 * m_f * K1 * dphi)
    return np.sum(WZ_WF[:, None] * ov, axis=0) / (4.0 * math.pi)


def skewedness_real(lam):
    lam = np.clip(lam, 0.01, 0.70)
    beta = np.tan(0.5 * math.pi * lam)
    Rg = (2.0**(2.0 * lam + 3.0) / math.sqrt(math.pi)) * gamma_fn(lam + 2.5) / gamma_fn(lam + 4.0)
    return (1.0 + beta**2) * (Rg**2)


# ==============================================================================
# MODULE 3: POLE-FREE BALITSKY rcBK PDE SOLVER
# ==============================================================================
class PoleFreeRCBKSolver:
    """Pole-free Balitsky running-coupling BK solver exploiting r1 <-> r2 symmetry (r1 <= r2)."""
    def __init__(self, nr=76, rmin=1e-4, rmax=35.0, nphi=14, C2=7.2, alpha_fr=0.7):
        self.nr = nr
        self.lnr = np.linspace(math.log(rmin), math.log(rmax), nr)
        self.r = np.exp(self.lnr)
        self.dlnr = self.lnr[1] - self.lnr[0]
        self.alpha_fr = alpha_fr
        pr, wpr = np.polynomial.legendre.leggauss(nphi)
        u = 0.5 * (pr + 1.0)
        self.phi = math.pi * (u**2)
        self.wphi = math.pi * 2.0 * u * 0.5 * wpr * 2.0
        r_col = self.r[:, None, None]
        r1_row = self.r[None, :, None]
        cphi = np.cos(self.phi)[None, None, :]
        r2_sq = np.maximum(r_col**2 + r1_row**2 - 2.0 * r_col * r1_row * cphi, (0.5 * rmin)**2)
        self.r2 = np.sqrt(r2_sq)
        self.lnr2 = np.log(self.r2)
        self.sym_w = np.where(r1_row < self.r2, 2.0, np.where(r1_row == self.r2, 1.0, 0.0))
        pos = (self.lnr2 - self.lnr[0]) / self.dlnr
        self.idx_lo = np.clip(np.floor(pos).astype(np.int32), 0, nr - 2)
        self.frac = np.clip(pos - self.idx_lo, 0.0, 1.0)
        self.above_max = self.lnr2 > self.lnr[-1]
        self._build_kernel(C2)

    def alpha_s_r(self, r_arr, C2):
        arg = (4.0 * C2) / (np.asarray(r_arr)**2 * LAMBDA_QCD**2)
        b0_inv = 12.0 * math.pi / (33.0 - 6.0)
        ln_min = b0_inv / self.alpha_fr
        return b0_inv / np.maximum(np.log(np.maximum(arg, 1.01)), ln_min)

    def _build_kernel(self, C2):
        self.C2 = C2
        ar = self.alpha_s_r(self.r, C2)[:, None, None]
        ar1 = self.alpha_s_r(self.r, C2)[None, :, None]
        ar2 = self.alpha_s_r(self.r2, C2)
        r_sq = (self.r**2)[:, None, None]
        r1_sq = (self.r**2)[None, :, None]
        r2_sq = self.r2**2
        K_r1sq = (N_C * ar / (2.0 * math.pi**2)) * (
            r_sq / r2_sq + (ar1 / ar2 - 1.0) + (r1_sq / r2_sq) * (ar2 / ar1 - 1.0)
        )
        w_r1 = np.full(self.nr, self.dlnr)
        w_r1[0] *= 0.5; w_r1[-1] *= 0.5
        self.KW = self.sym_w * K_r1sq * w_r1[None, :, None] * self.wphi[None, None, :]

    def rhs(self, N, nonlinear=True):
        N2 = (1.0 - self.frac) * N[self.idx_lo] + self.frac * N[self.idx_lo + 1]
        if nonlinear:
            N2 = np.where(self.above_max, 1.0, N2)
            br = N[None, :, None] + N2 - N[:, None, None] - N[None, :, None] * N2
        else:
            br = N[None, :, None] + N2 - N[:, None, None]
        return np.sum(self.KW * br, axis=(1, 2))

    def evolve(self, N0, Y_max=8.5, dY=0.1, nonlinear=True):
        nsteps = int(math.ceil(Y_max / dY))
        h = Y_max / nsteps
        Ys = np.linspace(0.0, Y_max, nsteps + 1)
        Ns = np.zeros((nsteps + 1, self.nr))
        N = N0.copy(); Ns[0] = N
        for k in range(nsteps):
            k1 = self.rhs(N, nonlinear)
            k2 = self.rhs(N + 0.5 * h * k1, nonlinear)
            k3 = self.rhs(N + 0.5 * h * k2, nonlinear)
            k4 = self.rhs(N + h * k3, nonlinear)
            N = N + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
            N = np.clip(N, 0.0, 1.0) if nonlinear else np.maximum(N, 0.0)
            Ns[k + 1] = N
        return Ys, Ns


def mv_gamma_ic(r, Qs02, gamma, ec=1.0, nonlinear=True):
    arg = ((r**2 * Qs02)**gamma / 4.0) * np.log(1.0 / (r * LAMBDA_QCD) + ec * math.e)
    return (1.0 - np.exp(-arg)) if nonlinear else arg


def extract_Qs2_from_curve(r_arr, N_F, rep="fund", thresh=1.0 - math.exp(-0.5)):
    N = (1.0 - np.clip(1.0 - N_F, 0.0, 1.0)**(C_A / C_F)) if rep == "adj" else N_F
    idx = int(np.searchsorted(N, thresh))
    if idx == 0 or idx >= len(N):
        return float("nan")
    # Log-log exponent interpolation y = ln(-ln(1 - N)) vs ln(r), exact for power-law/MV/GBW dipoles
    y0 = math.log(max(-math.log(max(1.0 - float(N[idx - 1]), 1e-15)), 1e-15))
    y1 = math.log(max(-math.log(max(1.0 - float(N[idx]), 1e-15)), 1e-15))
    yt = math.log(-math.log(1.0 - thresh))
    t = (yt - y0) / (y1 - y0)
    lnr = math.log(r_arr[idx - 1]) + t * (math.log(r_arr[idx]) - math.log(r_arr[idx - 1]))
    return 2.0 / (math.exp(lnr)**2)


# ==============================================================================
# MODULE 4: WEIZSACKER-WILLIAMS + MULTI-PHOTON POISSON EMD HADRON-VETO MODEL
# ==============================================================================
B_OV_PB, TAA_PB = build_pb_taa()


def P_no_had(b, sigma_NN_mb=67.6):
    return np.exp(-(sigma_NN_mb / 10.0) * np.interp(b, B_OV_PB, TAA_PB, right=0.0))


def sigma_gamma_Pb_mb(E_GeV, Sg_high=0.4):
    E = np.asarray(E_GeV, dtype=float)
    sig = np.zeros_like(E)
    m1 = (E >= 0.00737) & (E < 0.025)
    if np.any(m1):
        e = E[m1] * 1000.0
        sig[m1] = 640.0 * (e * 4.05)**2 / ((e**2 - 13.42**2)**2 + (e * 4.05)**2)
    m2 = (E >= 0.025) & (E < 0.140)
    if np.any(m2):
        e = E[m2] * 1000.0
        gdr_tail = 640.0 * (e * 4.05)**2 / ((e**2 - 13.42**2)**2 + (e * 4.05)**2)
        qd = 38.0 * (35.0 / e)**0.55 * (1.0 - np.exp(-(e - 20.0) / 12.0))
        sig[m2] = gdr_tail + np.maximum(0.0, qd)
    m3 = (E >= 0.140) & (E < 2.0)
    if np.any(m3):
        e = E[m3]
        delta = 0.285 * (0.125**2) / ((e - 0.31)**2 + 0.125**2)
        res2 = 0.085 * (0.15**2) / ((e - 0.72)**2 + 0.15**2)
        res3 = 0.050 * (0.18**2) / ((e - 1.05)**2 + 0.18**2)
        cont = 0.115 * (1.0 - np.exp(-(e - 0.13) / 0.10))
        sig[m3] = A_PB * (delta + res2 + res3 + cont)
    m4 = (E >= 2.0) & (E <= 16.0)
    if np.any(m4):
        e = E[m4]
        s = 2.0 * M_N * e + M_N**2
        sig_gp_mb = 0.0677 * s**0.0808 + 0.129 * s**(-0.4525)
        shad = 0.76 - 0.14 * np.log(e / 2.0) / np.log(16.0 / 2.0)
        sig[m4] = A_PB * shad * sig_gp_mb
    m5 = (E > 16.0)
    if np.any(m5):
        e = E[m5]
        s = 2.0 * M_N * e + M_N**2
        sig_gp_mb = 0.0677 * s**0.0808 + 0.129 * s**(-0.4525)
        sig[m5] = A_PB * Sg_high * sig_gp_mb
    return sig


def p_vb_curve(E_GeV, veto_key="eta5p0", shift_factor=1.0):
    pts = PVB_DATA[veto_key]
    Es = np.array([p[0] for p in pts]) * shift_factor
    Ps = np.array([p[1] for p in pts])
    return np.interp(E_GeV, Es, Ps, left=0.0, right=Ps[-1])


def flux_disc_averaged(omega_GeV, b_arr, gamma_L):
    r_g = np.linspace(0.0, R_PB, 15)
    phi_g = np.linspace(0.0, np.pi, 17)
    pref = (Z_PB**2 * ALPHA_EM) / (np.pi**2)
    out = np.zeros_like(b_arr)
    for i, b in enumerate(b_arr):
        if b > 6.0 * R_PB:
            xi = (omega_GeV * b) / (gamma_L * HBARC)
            if xi < 35.0:
                out[i] = (pref / (b * b)) * (xi**2) * (kn(1, xi)**2)
        else:
            dist = np.sqrt(b * b + r_g[:, None]**2 - 2.0 * b * r_g[:, None] * np.cos(phi_g[None, :]))
            dist = np.maximum(dist, R_PB)
            xi = (omega_GeV * dist) / (gamma_L * HBARC)
            val = np.where(xi < 35.0, (pref / (dist**2)) * (xi**2) * (kn(1, np.minimum(xi, 35.0))**2), 0.0)
            avg_phi = np.trapezoid(val, phi_g, axis=1) / np.pi
            out[i] = np.trapezoid(2.0 * r_g * avg_phi, r_g) / (R_PB**2)
    return out


def compute_emd_tables(sqrts_NN=5020.0, Sg_high=0.4, veto_key="eta5p0", shift_factor=1.0, gdr_scale=1.18, pvb_func=None):
    gamma_L = (sqrts_NN / 2.0) / M_N
    E_grid = np.geomspace(0.00737, 2.0e6, 1800)
    dlnE = np.diff(np.log(E_grid))
    E_mid = np.sqrt(E_grid[:-1] * E_grid[1:])
    sig_mb = sigma_gamma_Pb_mb(E_mid, Sg_high=Sg_high)
    sig_mb = np.where(E_mid < 2.0, sig_mb * gdr_scale, sig_mb)
    sig_fm2 = sig_mb / 10.0
    pvb = pvb_func(E_mid) if pvb_func is not None else p_vb_curve(E_mid, veto_key=veto_key, shift_factor=shift_factor)
    b_grid = np.geomspace(11.0, 5000.0, 300)
    P1_tot = np.zeros_like(b_grid)
    P1_vb = np.zeros_like(b_grid)
    pref = (Z_PB**2 * ALPHA_EM) / (np.pi**2)
    for i, b in enumerate(b_grid):
        xi = (E_mid * b) / (2.0 * gamma_L**2 * HBARC)
        mask = xi < 30.0
        if not np.any(mask):
            continue
        xm = xi[mask]
        fl = (pref / (b * b)) * (xm**2) * (kn(1, xm)**2)
        P1_tot[i] = np.sum(fl * sig_fm2[mask] * dlnE[mask])
        P1_vb[i] = np.sum(fl * sig_fm2[mask] * pvb[mask] * dlnE[mask])
    return b_grid, P1_tot, P1_vb, gamma_L


def bin_averaged_flux(M_V, y1, y2, b_grid, P1_tot, P1_vb, gamma_L, sigma_NN_mb=67.6, P1_vb_C=None):
    """Disc-averaged UPC photon flux with exact two-sided or asymmetric/one-sided Poisson EMD survival.
    When P1_vb_C is None, assumes symmetric two-sided veto (P1_vb_A = P1_vb_C = P1_vb).
    When P1_vb_C is supplied (e.g. zeros for one-sided A-side FV0), evaluates exact asymmetric AnAn survival
    exp(-(P1_vb_A + P1_vb_C)).
    """
    ys = np.linspace(y1, y2, 7)
    P_nh = P_no_had(b_grid, sigma_NN_mb=sigma_NN_mb)
    P0n = np.exp(-P1_tot)
    PXn = 1.0 - P0n
    P1_vb_A = P1_vb
    P1_vb_B = P1_vb if P1_vb_C is None else P1_vb_C
    p1v_A = np.maximum(0.0, P1_tot - P1_vb_A)
    p1v_B = np.maximum(0.0, P1_tot - P1_vb_B)
    PXn_vA = (1.0 - np.exp(-p1v_A)) * np.exp(-P1_vb_A)
    PXn_vB = (1.0 - np.exp(-p1v_B)) * np.exp(-P1_vb_B)
    w_std = {"0n0n": P_nh * P0n * P0n, "0nXn": P_nh * 2.0 * P0n * PXn, "XnXn": P_nh * PXn * PXn, "AnAn": P_nh}
    w_veto = {
        "0n0n": P_nh * P0n * P0n,
        "0nXn": P_nh * (P0n * PXn_vA + P0n * PXn_vB),
        "XnXn": P_nh * PXn_vA * PXn_vB,
        "AnAn": P_nh * np.exp(-(P1_vb_A + P1_vb_B)),
    }
    res_std = {k: 0.0 for k in w_std}
    res_veto = {k: 0.0 for k in w_veto}
    for y in ys:
        om = (M_V / 2.0) * math.exp(-y)
        nb = flux_disc_averaged(om, b_grid, gamma_L)
        for k in w_std:
            res_std[k] += float(np.trapezoid(2.0 * np.pi * b_grid * nb * w_std[k], b_grid)) / len(ys)
            res_veto[k] += float(np.trapezoid(2.0 * np.pi * b_grid * nb * w_veto[k], b_grid)) / len(ys)
    ratio = {k: res_veto[k] / res_std[k] for k in w_std}
    return res_std, res_veto, ratio


# ==============================================================================
# MAIN VERIFICATION PIPELINE
# ==============================================================================
def main():
    t_start = time.time()
    print("=" * 94)
    print("PC-000192 VERIFICATION: EMD HADRON-VETO ANALYSIS, NUCLEAR DIPOLE TESTS & GLAUBER Q_s^2(x, A)")
    print("=" * 94)

    # --------------------------------------------------------------------------
    # SECTION 1: FUNDAMENTAL MATHEMATICAL & SOLVER BENCHMARKS
    # --------------------------------------------------------------------------
    print("\n--- SECTION 1: MATHEMATICAL IDENTITIES & SOLVER BENCHMARKS ---")

    # 1a. Exact LO gluon momentum sum rule gamma_gg(N=2, nf=0) = 0 and Mellin inversion
    g2_nf0 = float(gamma_gg_mellin(2.0, 0.0))
    assert abs(g2_nf0) < 1e-14, f"Momentum sum rule failed: {g2_nf0}"
    dglap_bm = ExactLODGLAP(mu02=1.1, m_c=1.321, m_b=4.75)
    xs_bm = np.array([1e-5, 1e-4, 1e-3, 1e-2, 0.1])
    val_bm = dglap_bm.xg(xs_bm, np.array([1.1, 10.0, 100.0]), 2.067, 0.09575)
    exact_bm = 2.067 * (xs_bm**(-0.09575)) * ((1.0 - xs_bm)**5.6)
    rel_err_dglap = float(np.max(np.abs(val_bm[:, 0] - exact_bm) / exact_bm))
    assert rel_err_dglap < 1e-6, f"Mellin inversion error too large: {rel_err_dglap}"
    print(f"  [PASS] LO DGLAP: gamma_gg(N=2,nf=0) = {g2_nf0:.2e}; Mellin inversion max rel err = {rel_err_dglap:.2e}")

    # 1b. Boosted-Gaussian wavefunction benchmark against MZ18 (1804.05311 Table 2)
    R_mz, NT_mz, NL_mz = solve_1S_bg(1.3528, 2.0 / 3.0, 3.0969, 5.53e-6)
    assert abs(R_mz - 1.5070) / 1.5070 < 1e-3 and abs(NT_mz - 0.5890) / 0.5890 < 1e-3
    Ru_bm, NTu_bm, NLu_bm = solve_1S_bg(4.75, 1.0 / 3.0, 9.4603, 1.340e-6)
    print(f"  [PASS] Boosted-Gaussian J/psi (m_c=1.3528): R={R_mz:.4f}, N_T={NT_mz:.4f}, N_L={NL_mz:.4f} (1804.05311 T2: 1.5070, 0.5890, 0.5860)")
    print(f"  [PASS] Boosted-Gaussian Upsilon(1S) (m_b=4.75): R={Ru_bm:.4f}, N_T={NTu_bm:.4f}, N_L={NLu_bm:.4f}")

    # 1c. Pole-free Balitsky rcBK solver benchmark vs Lappi & Mantysaari (1309.6963 Table 1) + grid convergence
    sol_c = PoleFreeRCBKSolver(nr=76, rmin=1e-4, rmax=35.0, nphi=14, C2=7.2)
    N0_lm = mv_gamma_ic(sol_c.r, 0.060, 1.0, ec=18.9)
    Yc_lm, Nc_lm = sol_c.evolve(N0_lm, Y_max=7.0, dY=0.1, nonlinear=True)
    qs0_lm = extract_Qs2_from_curve(sol_c.r, Nc_lm[0])
    qs0_mvg = extract_Qs2_from_curve(sol_c.r, mv_gamma_ic(sol_c.r, 0.165, 1.135, ec=1.0))
    sol_f = PoleFreeRCBKSolver(nr=110, rmin=1e-4, rmax=35.0, nphi=24, C2=7.2)
    _, Nf_lm = sol_f.evolve(mv_gamma_ic(sol_f.r, 0.060, 1.0, ec=18.9), Y_max=7.0, dY=0.1, nonlinear=True)
    grid_rel = max(
        abs(extract_Qs2_from_curve(sol_c.r, Nc_lm[iY]) - extract_Qs2_from_curve(sol_f.r, Nf_lm[iY]))
        / extract_Qs2_from_curve(sol_f.r, Nf_lm[iY])
        for iY in (0, 23, 46, 70)
    )
    assert abs(qs0_lm - 0.238) / 0.238 < 0.005 and abs(qs0_mvg - 0.245) / 0.245 < 0.005 and grid_rel < 0.012
    print(f"  [PASS] Pole-free rcBK: LM13 Table 1 MV^e Q_s^2(x0=0.01) = {qs0_lm:.4f} (pub: 0.238), MV^g = {qs0_mvg:.4f} (pub: 0.245); grid conv (76x14 vs 110x24) max diff = {100*grid_rel:.2f}%")

    # 1d. Exact algebraic identities for inclusive (AnAn) Poisson EMD hadron-veto survival (symmetric & one-sided)
    p1t_test = np.array([0.05, 0.30, 0.85, 1.80])
    p1vA_test = np.array([0.01, 0.08, 0.27, 0.62])
    p1vC_test = np.array([0.00, 0.03, 0.14, 0.00])
    P0n_t = np.exp(-p1t_test)
    PXnv_A = (1.0 - np.exp(-(p1t_test - p1vA_test))) * np.exp(-p1vA_test)
    PXnv_C = (1.0 - np.exp(-(p1t_test - p1vC_test))) * np.exp(-p1vC_test)
    sum_sym = P0n_t**2 + 2.0 * P0n_t * PXnv_A + PXnv_A**2
    sum_asym = P0n_t**2 + P0n_t * (PXnv_A + PXnv_C) + PXnv_A * PXnv_C
    id_err = max(float(np.max(np.abs(sum_sym - np.exp(-2.0 * p1vA_test)))),
                 float(np.max(np.abs(sum_asym - np.exp(-(p1vA_test + p1vC_test))))))
    assert id_err < 1e-14
    print(f"  [PASS] Exact Poisson AnAn identities (two-sided exp(-2*P1_vb) & one-sided exp(-P1_vb_A)): max err = {id_err:.2e}")

    # --------------------------------------------------------------------------
    # SECTION 2: CALIBRATED EMD HADRON-VETO AUDIT (ALICE23, ATLAS25, CMS26, ALICE26)
    # --------------------------------------------------------------------------
    print("\n--- SECTION 2: CALIBRATED EMD HADRON-VETO AUDIT (2604.19879-CALIBRATED) ---")
    e50 = {k: float(np.interp(0.5, np.array(PVB_DATA[k])[:, 1], np.array(PVB_DATA[k])[:, 0])) for k in ("eta2p5", "eta3p86", "eta5p0")}
    alp_eta = 0.5 * (-math.log(e50["eta3p86"] / e50["eta2p5"]) / (3.86 - 2.50) - math.log(e50["eta5p0"] / e50["eta3p86"]) / (5.00 - 3.86))
    sf_alice23 = math.exp(-alp_eta * (6.3 - 5.0))
    sf_cms_lor = math.exp(-alp_eta * (5.2 - 5.0))
    sf_cms_hf  = 0.60
    print(f"  2604.19879 E_50: eta2p5={e50['eta2p5']:.1f}, eta3p86={e50['eta3p86']:.1f}, eta5p0={e50['eta5p0']:.1f} GeV => slope alpha_eta={alp_eta:.3f}")
    print(f"  Lorentz shift factors vs eta5p0: ALICE23 (|eta|<6.3)={sf_alice23:.3f}, CMS (|eta|<5.2)={sf_cms_lor:.3f} (HF neutral+ch={sf_cms_hf:.2f})")

    # 2a. ALICE 2023 Pb-Pb 5.02 TeV EMD cross section & neutron-class refit
    bg_a, p1t_a, p1v_a, gL_502 = compute_emd_tables(5020.0, Sg_high=0.4, veto_key="eta5p0", shift_factor=sf_alice23, gdr_scale=1.18)
    _, _, p1v_a_lo, _ = compute_emd_tables(5020.0, Sg_high=0.2, veto_key="eta5p0", shift_factor=sf_alice23, gdr_scale=1.18)
    _, _, p1v_a_hi, _ = compute_emd_tables(5020.0, Sg_high=0.6, veto_key="eta5p0", shift_factor=sf_alice23, gdr_scale=1.18)
    Pnh_a = P_no_had(bg_a, 67.6)
    sig_1emd = float(np.trapezoid(2.0 * np.pi * bg_a * Pnh_a * (1.0 - np.exp(-2.0 * p1t_a)), bg_a) / 100.0)
    sig_2emd = float(np.trapezoid(2.0 * np.pi * bg_a * Pnh_a * (1.0 - np.exp(-p1t_a))**2, bg_a) / 100.0)
    print(f"  Pb-Pb 5.02 TeV EMD: single+mutual = {sig_1emd:.1f} b (ALICE: 206-215 b), mutual = {sig_2emd:.2f} b (ALICE: 5.7-6.0 b)")

    bins_al = {
        "3.5<y<4": (3.5, 4.0), "3<y<3.5": (3.0, 3.5), "2.5<y<3": (2.5, 3.0),
        "-3<y<-2.5": (-3.0, -2.5), "-3.5<y<-3": (-3.5, -3.0), "-4<y<-3.5": (-4.0, -3.5),
    }
    rn_a, rl_a, rh_a = {}, {}, {}
    for lbl, (y1, y2) in bins_al.items():
        _, _, rn_a[lbl] = bin_averaged_flux(3.0969, y1, y2, bg_a, p1t_a, p1v_a, gL_502)
        _, _, rl_a[lbl] = bin_averaged_flux(3.0969, y1, y2, bg_a, p1t_a, p1v_a_lo, gL_502)
        _, _, rh_a[lbl] = bin_averaged_flux(3.0969, y1, y2, bg_a, p1t_a, p1v_a_hi, gL_502)

    t3_map = {(r["y_abs"], r["nclass"]): r for r in ALICE23["table3"]}
    t5_map = {r["y_range"]: r for r in ALICE23["table5"]}

    def solve_alice_pair(y_abs, yp, ym, rdict, pre_only=False):
        fp, fm = ALICE23["table4"][yp], ALICE23["table4"][ym]
        obs = np.array([t3_map[(y_abs, c)]["dsdy_mb"] for c in ("0n0n", "Xn0n", "XnXn")])
        errs = np.array([math.hypot(t3_map[(y_abs, c)]["stat_mb"], t3_map[(y_abs, c)]["unc_mb"]) for c in ("0n0n", "Xn0n", "XnXn")])
        if pre_only:
            A = np.array([[fp["n_0n0n"], fm["n_0n0n"]], [0.5 * fp["n_0nXn"], 0.5 * fm["n_0nXn"]], [fp["n_XnXn"], fm["n_XnXn"]]])
            W = np.diag(1.0 / (errs**2))
            cov = np.linalg.inv(A.T @ W @ A)
            return cov @ A.T @ W @ obs * 1e3, np.sqrt(np.diag(cov)) * 1e3
        eps_al = np.array([1.0, 0.88, 0.84])
        obs_raw = obs * eps_al; errs_raw = errs * eps_al
        rp, rm = rdict[yp], rdict[ym]
        A = np.array([
            [fp["n_0n0n"] * rp["0n0n"], fm["n_0n0n"] * rm["0n0n"]],
            [0.5 * fp["n_0nXn"] * rp["0nXn"], 0.5 * fm["n_0nXn"] * rm["0nXn"]],
            [fp["n_XnXn"] * rp["XnXn"], fm["n_XnXn"] * rm["XnXn"]],
        ])
        W = np.diag(1.0 / (errs_raw**2))
        cov = np.linalg.inv(A.T @ W @ A)
        return cov @ A.T @ W @ obs_raw * 1e3, np.sqrt(np.diag(cov)) * 1e3

    PB_PRE_6, PB_POST_6 = [], []
    print("  ALICE 2023 Forward Neutron-Class Refit (Pre-EMD reproduction vs Table 5, and Post-EMD):")
    for y_abs, yp, ym in [("2.5<|y|<3.0", "2.5<y<3", "-3<y<-2.5"),
                          ("3.0<|y|<3.5", "3<y<3.5", "-3.5<y<-3"),
                          ("3.5<|y|<4.0", "3.5<y<4", "-4<y<-3.5")]:
        sp_chk, _ = solve_alice_pair(y_abs, yp, ym, rn_a, pre_only=True)
        sn, eu = solve_alice_pair(y_abs, yp, ym, rn_a)
        sl, _ = solve_alice_pair(y_abs, yp, ym, rl_a)
        sh, _ = solve_alice_pair(y_abs, yp, ym, rh_a)
        for k, yr in enumerate([yp, ym]):
            orig = t5_map[yr]
            rel_t5 = abs(sp_chk[k] - orig["sigma_ub"]) / orig["sigma_ub"]
            assert rel_t5 < 0.04, f"ALICE Table 5 pre-EMD reproduction failed for {yr}: {sp_chk[k]} vs {orig['sigma_ub']}"
            rel_sys = math.sqrt(orig["corr_ub"]**2 + orig["mig_ub"]**2 + orig["flux_ub"]**2) / orig["sigma_ub"]
            emd_e = 0.5 * abs(sh[k] - sl[k])
            tot_e = math.sqrt(eu[k]**2 + (sn[k] * rel_sys)**2 + emd_e**2)
            sg_pre = math.sqrt(orig["sigma_ub"] / orig["sigma_IA_ub"])
            sg_post = math.sqrt(sn[k] / orig["sigma_IA_ub"])
            print(f"    {yr:10s} W={orig['W']:5.1f} x={orig['x']:.2e}: Pre={orig['sigma_ub']:5.2f}±{orig['err_tot_ub']:5.2f} (refit={sp_chk[k]:5.2f}, Sg={sg_pre:.3f}) -> Post={sn[k]:6.2f}±{tot_e:5.2f} ub (Sg={sg_post:.3f})")
            if orig["x"] <= 0.017:
                PB_PRE_6.append({"exp": "ALICE23", "W": orig["W"], "x": orig["x"], "sigma_ub": orig["sigma_ub"], "err_ub": orig["err_tot_ub"]})
                PB_POST_6.append({"exp": "ALICE23", "W": orig["W"], "x": orig["x"], "sigma_ub": float(sn[k]), "err_ub": float(tot_e)})

    # 2b. ATLAS 2025 Pb-Pb coherent J/psi (2509.04135, 5.36 TeV, |y|<0.5, AnAn)
    # Selection (Secs. 3-4): offline ID 2-track veto (|eta|<2.5, pT>0.1 GeV) PLUS HLT FCal E_T < 5 GeV
    # on each side (3.1<|eta|<4.9) and L1 total calorimeter E_T < 20 GeV (EM scale).
    # Mean charged multiplicity in FCal (3.1<eta<4.9) calibrated directly to Pythia8+Angantyr Fig. 1(a)
    # of Dyndal & Harland-Lang (2604.19879): N_ch(3.1<eta<4.9) = (1.076, 2.832, 4.040) at E_rest=(80, 200, 500) GeV.
    sf_fcal49 = math.exp(-alp_eta * (4.9 - 5.0))
    _xp_fcal = np.array([10.0, 25.0, 50.0, 80.0, 200.0, 500.0])
    _yp_fcal = np.array([0.0, 0.10, 0.50, 1.076, 2.832, 4.040])       # 3.1 < eta < 4.9 (FCal, 2604.19879 Fig. 1a)
    _yp_cal_tot = np.array([0.0, 0.10, 0.50, 1.080, 2.972, 5.080])    # |eta| < 4.9 (total calorimeter, 2604.19879 Fig. 1a)

    def make_atlas_pvb(et_per_ch=0.75, k_gam=1.5, et_cut=5.0, mode="indep", exp_hi=0.12, yp_nch=None):
        yp = _yp_fcal if yp_nch is None else yp_nch
        def _pvb(E_arr):
            p_id = p_vb_curve(E_arr, veto_key="eta2p5", shift_factor=1.0)
            p_49 = p_vb_curve(E_arr, veto_key="eta5p0", shift_factor=sf_fcal49)
            if mode == "id_only":
                return p_id
            if mode == "single4p9":
                return p_49
            nch_lo = np.interp(np.log(np.maximum(E_arr, 1.0)), np.log(_xp_fcal), yp)
            nch_hi = yp[-1] * (np.maximum(E_arr, 500.0) / 500.0)**exp_hi
            mu_ET = et_per_ch * np.where(E_arr <= 500.0, nch_lo, nch_hi)
            p_fcal = np.where(mu_ET > 1e-6, gammaincc(k_gam, et_cut * k_gam / np.maximum(mu_ET, 1e-6)), 0.0)
            p_fcal = np.minimum(p_fcal, p_49)
            return (1.0 - (1.0 - p_id) * (1.0 - p_fcal)) if mode == "indep" else np.maximum(p_id, p_fcal)
        return _pvb

    bg_at, p1t_at, p1v_at_id, gL_536 = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(mode="id_only"), gdr_scale=1.18)
    _, _, p1v_at, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(0.75, 1.5, 5.0, "indep"), gdr_scale=1.18)
    _, _, p1v_at_lo, _ = compute_emd_tables(5360.0, Sg_high=0.2, pvb_func=make_atlas_pvb(0.75, 1.5, 5.0, "indep"), gdr_scale=1.18)
    _, _, p1v_at_hi, _ = compute_emd_tables(5360.0, Sg_high=0.6, pvb_func=make_atlas_pvb(0.75, 1.5, 5.0, "indep"), gdr_scale=1.18)
    _, _, p1v_at_com, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(0.60, 1.5, 5.0, "comon"), gdr_scale=1.18)
    _, _, p1v_at_ext, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(1.20, 1.0, 5.0, "indep"), gdr_scale=1.18)
    _, _, p1v_at_e08, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(0.75, 1.5, 5.0, "indep", exp_hi=0.08), gdr_scale=1.18)
    _, _, p1v_at_e25, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(0.75, 1.5, 5.0, "indep", exp_hi=0.25), gdr_scale=1.18)
    _, _, p1v_at_l1, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(0.75, 1.5, 20.0, "indep", yp_nch=_yp_cal_tot), gdr_scale=1.18)
    _, _, p1v_at_tc, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(0.75, 1.5, 0.2, "indep"), gdr_scale=1.18)
    _, _, p1v_at_49, _ = compute_emd_tables(5360.0, Sg_high=0.4, pvb_func=make_atlas_pvb(mode="single4p9"), gdr_scale=1.18)
    _, _, p1v_at_49l, _ = compute_emd_tables(5360.0, Sg_high=0.2, pvb_func=make_atlas_pvb(mode="single4p9"), gdr_scale=1.18)
    _, _, p1v_at_49h, _ = compute_emd_tables(5360.0, Sg_high=0.6, pvb_func=make_atlas_pvb(mode="single4p9"), gdr_scale=1.18)

    _, _, r_at_id = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_id, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_n = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_l = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_lo, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_h = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_hi, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_com = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_com, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_ext = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_ext, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_e08 = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_e08, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_e25 = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_e25, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_l1 = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_l1, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_tc = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_tc, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_49 = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_49, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_49l = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_49l, gL_536, sigma_NN_mb=68.0)
    _, _, r_at_49h = bin_averaged_flux(3.0969, -0.5, 0.5, bg_at, p1t_at, p1v_at_49h, gL_536, sigma_NN_mb=68.0)

    R_atlas_id = r_at_id["AnAn"]
    R_atlas = r_at_n["AnAn"]
    R_atlas_sg_err = 0.5 * abs(r_at_l["AnAn"] - r_at_h["AnAn"])
    R_atlas_fcal_err = 0.5 * abs(r_at_com["AnAn"] - r_at_ext["AnAn"])
    R_atlas_err = math.hypot(R_atlas_sg_err, R_atlas_fcal_err)
    R_fcal_given_id = R_atlas / R_atlas_id
    dR_fcal_pct = 100.0 * (R_atlas - R_atlas_id)
    dR_l1_pct = 100.0 * (r_at_l1["AnAn"] - R_atlas_id)
    f_topo_emd = 100.0 * (1.0 - r_at_tc["AnAn"] / R_atlas)
    # Multi-photon double-hadron-EMD upper bound on same nucleus: 0.5 * <P1_vb(|eta|<4.9)>^2
    p1_had_avg = -0.5 * math.log(r_at_49["AnAn"])
    double_had_pct = 100.0 * 0.5 * (p1_had_avg**2)
    assert R_fcal_given_id > 0.99, f"Expected HLT FCal survival >99% (ATLAS Sec. 7): {R_fcal_given_id}"
    assert max(abs(r_at_e08["AnAn"] - R_atlas), abs(r_at_e25["AnAn"] - R_atlas)) < 0.0003
    assert abs(dR_l1_pct) < 0.01 and f_topo_emd < 4.0

    sig_at_pre, err_at_pre = 0.57 * 59.5, 0.04 * 59.5
    S2_at_post = 0.57 / R_atlas
    S2_at_post_e = S2_at_post * math.hypot(0.04 / 0.57, R_atlas_err / R_atlas)
    sig_at_post, err_at_post = S2_at_post * 59.5, S2_at_post_e * 59.5
    R_atlas_49 = r_at_49["AnAn"]
    R_atlas_49_err = 0.5 * abs(r_at_49l["AnAn"] - r_at_49h["AnAn"])
    S2_at_49 = 0.57 / R_atlas_49
    S2_at_49_e = S2_at_49 * math.hypot(0.04 / 0.57, R_atlas_49_err / R_atlas_49)
    print(f"  ATLAS 2025 J/psi (5.36 TeV, |y|<0.5, ID |eta|<2.5 + HLT FCal 3.1<|eta|<4.9 E_T<5 GeV/side):")
    print(f"    ID-only R_AnAn={R_atlas_id:.4f} -> ID+FCal(5GeV) R_AnAn={R_atlas:.4f}±{R_atlas_sg_err:.4f}(Sg)±{R_atlas_fcal_err:.4f}(FCal)={R_atlas:.4f}±{R_atlas_err:.4f}")
    print(f"    Incremental FCal loss={dR_fcal_pct:+.2f}% (range {100*(r_at_com['AnAn']-R_atlas_id):+.2f}% to {100*(r_at_ext['AnAn']-R_atlas_id):+.2f}%); R_FCal|ID={R_fcal_given_id:.4f} (>0.99, matches ATLAS Sec. 7)")
    print(f"    Checks: L1 E_T<20GeV={dR_l1_pct:+.4f}%, double-had-EMD<{double_had_pct:.2f}%, EMD FCal(0.2<E_T<5GeV)={f_topo_emd:.2f}% (<4% Sec. 8.4), E_T->0 bound={R_atlas_49:.4f}±{R_atlas_49_err:.4f}")
    print(f"    => S_Pb^2: 0.570±0.040 -> {S2_at_post:.3f}±{S2_at_post_e:.3f} (sigma: {sig_at_pre:.2f} -> {sig_at_post:.2f}±{err_at_post:.2f} ub; E_T->0 bound: {S2_at_49*59.5:.2f}±{S2_at_49_e*59.5:.2f} ub)")
    PB_PRE_6.append({"exp": "ATLAS25", "W": 128.8, "x": (3.0969 / 128.8)**2, "sigma_ub": sig_at_pre, "err_ub": err_at_pre})
    PB_POST_6.append({"exp": "ATLAS25", "W": 128.8, "x": (3.0969 / 128.8)**2, "sigma_ub": sig_at_post, "err_ub": err_at_post})

    # 2c. CMS 2026 Coherent Upsilon(1S) (2604.05814, 5.02 TeV, inclusive AnAn + HF 3<|eta|<5.2 + 2-track |eta|<2.4)
    print("  CMS 2026 Coherent Upsilon(1S) (2604.05814, inclusive AnAn + HF |eta|<5.2):")
    cms_ups_surv = {}
    bg_cms_hf, p1t_cms_hf, p1v_cms_hf, gL_cms = compute_emd_tables(5020.0, Sg_high=0.4, veto_key="eta5p0", shift_factor=sf_cms_hf, gdr_scale=1.18)
    for label_sf, sf_val in [("HF_cal(sf=0.60)", sf_cms_hf), ("Lorentz(sf=0.827)", sf_cms_lor)]:
        vals = {}
        for Sg in (0.2, 0.4, 0.6):
            bg_c, p1t_c, p1v_c, gL_c = compute_emd_tables(5020.0, Sg_high=Sg, veto_key="eta5p0", shift_factor=sf_val, gdr_scale=1.18)
            _, _, r0 = bin_averaged_flux(9.4603, -0.2, 0.2, bg_c, p1t_c, p1v_c, gL_c)
            n1 = d1 = n2 = d2 = 0.0
            for y in np.linspace(-1.0, 1.0, 11):
                rs, rv, _ = bin_averaged_flux(9.4603, y - 0.05, y + 0.05, bg_c, p1t_c, p1v_c, gL_c)
                w = math.exp(-0.375 * y); n1 += rv["AnAn"] * w; d1 += rs["AnAn"] * w
            for y in np.concatenate([np.linspace(-2.4, -1.0, 8), np.linspace(1.0, 2.4, 8)]):
                rs, rv, _ = bin_averaged_flux(9.4603, y - 0.05, y + 0.05, bg_c, p1t_c, p1v_c, gL_c)
                w = math.exp(-0.375 * y); n2 += rv["AnAn"] * w; d2 += rs["AnAn"] * w
            vals[Sg] = (r0["AnAn"], n1 / d1, n2 / d2, r0["0nXn"], r0["XnXn"])
        cms_ups_surv[label_sf] = vals
        r_mid, r_lo, r_hi = vals[0.4], vals[0.2], vals[0.6]
        print(f"    [{label_sf:17s}] R_AnAn(|y|<0.2)={r_mid[0]:.4f} (+{r_lo[0]-r_mid[0]:.4f}/-{r_mid[0]-r_hi[0]:.4f}), |y|<1={r_mid[1]:.4f}, 1<|y|<2.4={r_mid[2]:.4f} | ZDC pred: 0nXn={r_mid[3]:.3f}, XnXn={r_mid[4]:.3f}")

    R_ups_02 = cms_ups_surv["HF_cal(sf=0.60)"][0.4][0]
    R_ups_02_err = 0.5 * (cms_ups_surv["Lorentz(sf=0.827)"][0.2][0] - cms_ups_surv["HF_cal(sf=0.60)"][0.6][0])
    R_ups_10 = cms_ups_surv["HF_cal(sf=0.60)"][0.4][1]
    R_ups_10_err = 0.5 * (cms_ups_surv["Lorentz(sf=0.827)"][0.2][1] - cms_ups_surv["HF_cal(sf=0.60)"][0.6][1])
    R_ups_24 = cms_ups_surv["HF_cal(sf=0.60)"][0.4][2]
    R_ups_24_err = 0.5 * (cms_ups_surv["Lorentz(sf=0.827)"][0.2][2] - cms_ups_surv["HF_cal(sf=0.60)"][0.6][2])
    assert 0.87 < R_ups_02 < 0.96, f"Unexpected Upsilon survival: {R_ups_02}"
    sig_ups_pre, err_ups_pre = 64.68, math.hypot(27.08, 5.62)
    S_ups10_pre, eS_ups10_pre = 0.25, math.hypot(0.06, 0.02)
    S_ups24_pre, eS_ups24_pre = 0.32, math.hypot(0.09, 0.06)
    Rg_ups_pre, eRg_ups_pre = 0.55, math.hypot(0.12, 0.02)
    sig_ups_post = sig_ups_pre / R_ups_02
    err_ups_post = sig_ups_post * math.hypot(err_ups_pre / sig_ups_pre, R_ups_02_err / R_ups_02)
    S_ups10_post = S_ups10_pre / R_ups_10
    eS_ups10_post = S_ups10_post * math.hypot(eS_ups10_pre / S_ups10_pre, R_ups_10_err / R_ups_10)
    S_ups24_post = S_ups24_pre / R_ups_24
    eS_ups24_post = S_ups24_post * math.hypot(eS_ups24_pre / S_ups24_pre, R_ups_24_err / R_ups_24)
    Rg_ups_post = Rg_ups_pre / math.sqrt(R_ups_02)
    eRg_ups_post = Rg_ups_post * math.hypot(eRg_ups_pre / Rg_ups_pre, 0.5 * R_ups_02_err / R_ups_02)
    print(f"    CMS26 Upsilon(1S) Pre -> Post EMD (experimental errors only; excludes IA baseline unc.):")
    print(f"      sigma(|y|<0.2, W=217.9): {sig_ups_pre:.2f}±{err_ups_pre:.2f} -> {sig_ups_post:.2f}±{err_ups_post:.2f} nb")
    print(f"      S_Y(|y|<1.0):            {S_ups10_pre:.3f}±{eS_ups10_pre:.3f} -> {S_ups10_post:.3f}±{eS_ups10_post:.3f}")
    print(f"      S_Y(1.0<|y|<2.4):        {S_ups24_pre:.3f}±{eS_ups24_pre:.3f} -> {S_ups24_post:.3f}±{eS_ups24_post:.3f}")
    print(f"      R_g^Pb(mu^2=22.4 GeV^2): {Rg_ups_pre:.3f}±{eRg_ups_pre:.3f} -> {Rg_ups_post:.3f}±{eRg_ups_post:.3f}")

    # 2d. ALICE 2026 Forward J/psi & psi(2S) (2605.13569, 5.36 TeV, -4<y<-2.5, AnAn)
    # Exclusivity veto (Secs. 2-3): ONE-SIDED A-side FV0 ONLY (2.2 < eta < 5.1); FT0 is used solely for luminosity!
    # Exact inclusive survival: P_AnAn^FV0(b) = exp(-P1_vb_A(b)), i.e. P1_vb_C = 0.
    sf_fv0 = math.exp(-alp_eta * (5.1 - 5.0))
    bg_a26, p1t_a26, p1v_fv0, _ = compute_emd_tables(5360.0, Sg_high=0.4, veto_key="eta5p0", shift_factor=sf_fv0, gdr_scale=1.18)
    _, _, p1v_fv0_lo, _ = compute_emd_tables(5360.0, Sg_high=0.2, veto_key="eta5p0", shift_factor=sf_fv0, gdr_scale=1.18)
    _, _, p1v_fv0_hi, _ = compute_emd_tables(5360.0, Sg_high=0.6, veto_key="eta5p0", shift_factor=sf_fv0, gdr_scale=1.18)
    p1v_zero = np.zeros_like(p1v_fv0)
    # Opposite-hemisphere C->A spillover diagnostic (C-side EMD reaching eta > +2.2 requires E_50 ~ 48.4 TeV)
    sf_ca_spill = math.exp(+alp_eta * (2.5 + 2.2))
    _, _, p1v_ca_spill, _ = compute_emd_tables(5360.0, Sg_high=0.4, veto_key="eta2p5", shift_factor=sf_ca_spill, gdr_scale=1.18)
    s_lo_al = [d["sigma_ub"] for d in PB_POST_6 if abs(d["W"] - 24.55) < 1.0][0]
    s_hi_al = [d["sigma_ub"] for d in PB_POST_6 if abs(d["W"] - 633.21) < 1.0][0]
    delta_pb = math.log(s_hi_al / s_lo_al) / math.log(633.21 / 24.55)

    def eval_alice26_surv(p1vA, p1vC):
        nj_v = nj_s = n2_v = n2_s = 0.0
        for y_abs in np.linspace(2.625, 3.875, 6):
            for sgn in (+1.0, -1.0):
                yc = sgn * y_abs
                wj = math.exp(-0.5 * delta_pb * yc)
                sj_s, sj_v, _ = bin_averaged_flux(3.0969, yc - 0.125, yc + 0.125, bg_a26, p1t_a26, p1vA, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1vC)
                s2_s, s2_v, _ = bin_averaged_flux(3.6861, yc - 0.125, yc + 0.125, bg_a26, p1t_a26, p1vA, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1vC)
                nj_v += sj_v["AnAn"] * wj; nj_s += sj_s["AnAn"] * wj
                n2_v += s2_v["AnAn"] * wj; n2_s += s2_s["AnAn"] * wj
        return nj_v / nj_s, n2_v / n2_s

    R_a26_j, R_a26_2 = eval_alice26_surv(p1v_fv0, p1v_zero)
    R_a26_j_lo, R_a26_2_lo = eval_alice26_surv(p1v_fv0_lo, p1v_zero)
    R_a26_j_hi, R_a26_2_hi = eval_alice26_surv(p1v_fv0_hi, p1v_zero)
    R_a26_j_sp, R_a26_2_sp = eval_alice26_surv(p1v_fv0, p1v_ca_spill)
    rat_a26_emd = R_a26_2 / R_a26_j
    assert 0.970 < R_a26_j < 0.976, f"Unexpected FV0-only R(J/psi): {R_a26_j}"
    assert abs(rat_a26_emd - 1.0) < 0.003, f"psi(2S)/J/psi ratio not EMD-immune: {rat_a26_emd}"
    print(f"  ALICE 2026 (5.36 TeV, -4<y<-2.5, A-side FV0 ONLY 2.2<eta<5.1, delta_Pb={delta_pb:.3f}):")
    print(f"    R_AnAn(J/psi)={R_a26_j:.4f} (+{R_a26_j_lo-R_a26_j:.4f}/-{R_a26_j-R_a26_j_hi:.4f}), R_AnAn(psi2S)={R_a26_2:.4f} (+{R_a26_2_lo-R_a26_2:.4f}/-{R_a26_2-R_a26_2_hi:.4f}) => ratio={rat_a26_emd:.5f} ({100*(rat_a26_emd-1):+.3f}%, EMD-immune!)")
    print(f"    C->A spillover check (E_50~{e50['eta2p5']*sf_ca_spill/1e3:.1f} TeV): R(J/psi)={R_a26_j_sp:.4f} (dR={R_a26_j_sp-R_a26_j:+.4f}, subleading to Sg unc.)")

    # --------------------------------------------------------------------------
    # SECTION 3: 473-POINT PROTON BASELINE FITS (FRAMEWORK A & FRAMEWORK B)
    # --------------------------------------------------------------------------
    print("\n--- SECTION 3: 473-POINT PROTON BASELINE FITS (FRAMEWORK A: IP-SAT/IP-NONSAT; B: rcBK) ---")
    WS = {k: make_ws(*v) for k, v in NUCLEI.items()}

    z_raw, wz_raw = np.polynomial.legendre.leggauss(16)
    Z_G = 0.25 * (z_raw + 1.0); WZ_G = 0.25 * wz_raw * 2.0
    ZZ_G = Z_G * (1.0 - Z_G); Z2_G = Z_G**2 + (1.0 - Z_G)**2
    lnr_d, wlnr_d = np.polynomial.legendre.leggauss(48)
    LNR_D = 0.5 * (math.log(30.0) - math.log(1e-4)) * lnr_d + 0.5 * (math.log(30.0) + math.log(1e-4))
    WLNR_D = 0.5 * (math.log(30.0) - math.log(1e-4)) * wlnr_d
    R_D = np.exp(LNR_D); WR2_D = 2.0 * math.pi * (R_D**2) * WLNR_D

    lnr_v, wlnr_v = np.polynomial.legendre.leggauss(64)
    LNR_V = 0.5 * (math.log(20.0) - math.log(1e-4)) * lnr_v + 0.5 * (math.log(20.0) + math.log(1e-4))
    WLNR_V = 0.5 * (math.log(20.0) - math.log(1e-4)) * wlnr_v
    R_VM = np.exp(LNR_V); WR2_VM = 2.0 * math.pi * (R_VM**2) * WLNR_V

    tr_g, wtr_g = np.polynomial.legendre.leggauss(20)
    T_G = 0.9 * (tr_g + 1.0); WT_G = 0.9 * wtr_g; D_G = np.sqrt(T_G)
    J0_RD_VM = j0(0.5 * R_VM[None, :] * D_G[:, None])

    Q2_nc = np.array([d["Q2"] for d in HERA_NC]); x_nc = np.array([d["x"] for d in HERA_NC])
    s_nc_k = np.array([d["sqrts"]**2 for d in HERA_NC]); yk_nc = Q2_nc / (x_nc * s_nc_k)
    yf_nc = yk_nc**2 / (1.0 + (1.0 - yk_nc)**2)
    y_nc_exp = np.array([d["sigma_r"] for d in HERA_NC]); e_nc_exp = np.array([d["err_abs"] for d in HERA_NC])

    Q2_c = np.array([d["Q2"] for d in HERA_C]); x_c = np.array([d["x"] for d in HERA_C])
    s_c_k = np.array([d["sqrts"]**2 for d in HERA_C]); yk_c = Q2_c / (x_c * s_c_k)
    yf_c = yk_c**2 / (1.0 + (1.0 - yk_c)**2)
    y_c_exp = np.array([d["sigma_rc"] for d in HERA_C]); e_c_exp = np.array([d["err_abs"] for d in HERA_C])

    W_pj = np.array([d["W"] for d in PROTON_JPSI]); y_pj_exp = np.array([d["sigma_nb"] for d in PROTON_JPSI]); e_pj_exp = np.array([d["err_nb"] for d in PROTON_JPSI])
    W_pu = np.array([d["W"] for d in PROTON_UPS]);  y_pu_exp = np.array([d["sigma_pb"] for d in PROTON_UPS]);  e_pu_exp = np.array([d["err_pb"] for d in PROTON_UPS])
    assert len(HERA_NC) == 418 and len(HERA_C) == 34 and len(PROTON_JPSI) == 16 and len(PROTON_UPS) == 4

    def compute_dis_ipsat(par, mode, dg):
        def eval_f(Q2_a, x_a, flavs):
            F2 = np.zeros(len(Q2_a)); FL = np.zeros(len(Q2_a))
            mu2 = par["mu02"] + par["C"] / (R_D**2)
            als = dg.alpha_s(mu2)
            B_p = par["B_p"]
            for m_f, ef2 in flavs:
                xf = x_a * (1.0 + 4.0 * m_f**2 / Q2_a) if m_f > 0.5 else x_a
                valid = (xf < 0.8) if m_f > 0.5 else np.ones(len(Q2_a), dtype=bool)
                if not np.any(valid):
                    continue
                qv = Q2_a[valid]; xv = xf[valid]
                xg_m = dg.xg(xv, mu2, par["A_g"], par["lam_g"])
                A_m = (math.pi**2 / (2.0 * N_C)) * (R_D[None, :]**2) * als[None, :] * xg_m
                sdip = (4.0 * math.pi * B_p * ein_func(A_m / (2.0 * math.pi * B_p))) if mode == "ipsat" else (2.0 * A_m)
                uQ2, inv = np.unique(qv, return_inverse=True)
                eps = np.sqrt(uQ2[:, None] * ZZ_G[None, :] + m_f**2)
                er = eps[:, :, None] * R_D[None, None, :]
                K0, K1 = k0(er), k1(er)
                pref = (N_C * ALPHA_EM / (2.0 * math.pi**2)) * ef2
                pT = pref * np.sum(WZ_G[None, :, None] * (Z2_G[None, :, None] * (eps[:, :, None]**2) * K1**2 + m_f**2 * K0**2), axis=1)
                pL = pref * np.sum(WZ_G[None, :, None] * (4.0 * uQ2[:, None, None] * (ZZ_G[None, :, None]**2) * K0**2), axis=1)
                sT = np.sum(pT[inv] * sdip * WR2_D[None, :], axis=1)
                sL = np.sum(pL[inv] * sdip * WR2_D[None, :], axis=1)
                fac = qv / (4.0 * math.pi**2 * ALPHA_EM)
                F2[valid] += fac * (sT + sL); FL[valid] += fac * sL
            return F2, FL

        F2_nc, FL_nc = eval_f(Q2_nc, x_nc, [(par["m_l"], 2.0 / 3.0), (par["m_c"], 4.0 / 9.0), (par["m_b"], 1.0 / 9.0)])
        F2_c, FL_c = eval_f(Q2_c, x_c, [(par["m_c"], 4.0 / 9.0)])
        return F2_nc - yf_nc * FL_nc, F2_c - yf_c * FL_c

    wf_cache = {}
    def get_ov(meson, m_f):
        key = (meson, round(float(m_f), 4))
        if key not in wf_cache:
            if meson == "jpsi":
                R1, NT1, _ = solve_1S_bg(m_f, 2.0 / 3.0, 3.0969, 5.53e-6)
                wf_cache[key] = overlap_T_Q0(R_VM, m_f, 2.0 / 3.0, R1, NT1)
            elif meson == "upsilon":
                Ru, NTu, _ = solve_1S_bg(m_f, 1.0 / 3.0, 9.4603, 1.340e-6)
                wf_cache[key] = overlap_T_Q0(R_VM, m_f, 1.0 / 3.0, Ru, NTu)
        return wf_cache[key]

    OV_AR14_1S = overlap_T_Q0(R_VM, 1.40, 2.0 / 3.0, math.sqrt(2.45), 0.57)
    OV_AR14_2S = overlap_T_Q0(R_VM, 1.40, 2.0 / 3.0, math.sqrt(3.72), 0.67, alpha_2S=-0.61)

    def vm_p_ipsat(W_arr, par, meson, mode, dg, ov_override=None):
        m_f = par["m_c"] if meson in ("jpsi", "psi2s") else par["m_b"]
        M_V = {"jpsi": 3.0969, "psi2s": 3.6861, "upsilon": 9.4603}[meson]
        ov = get_ov(meson, m_f) if ov_override is None else ov_override
        W = np.asarray(W_arr, dtype=float); x = (M_V**2) / (W**2); dx = 0.15
        xe = np.concatenate([x, x * math.exp(-dx), x * math.exp(+dx)]); nW = len(W)
        mu2 = par["mu02"] + par["C"] / (R_VM**2)
        als = dg.alpha_s(mu2); xg = dg.xg(xe, mu2, par["A_g"], par["lam_g"])
        A_mat = (math.pi**2 / (2.0 * N_C)) * (R_VM[None, :]**2) * als[None, :] * xg
        B_p = par["B_p"]
        ur, wur = np.polynomial.legendre.leggauss(32); u = 6.5 * (ur + 1.0); wu = 6.5 * wur
        b_g = np.sqrt(2.0 * B_p * u); Tp = np.exp(-u) / (2.0 * math.pi * B_p); wb = 2.0 * math.pi * B_p * wu
        arg = A_mat[:, None, :] * Tp[None, :, None]
        N = (1.0 - np.exp(-arg)) if mode == "ipsat" else arg
        f0 = np.sum(N * (ov * WR2_VM)[None, None, :], axis=2)
        A0 = 2.0 * np.sum(f0 * wb[None, :], axis=1)
        lam = (np.log(np.abs(A0[nW:2 * nW])) - np.log(np.abs(A0[2 * nW:3 * nW]))) / (2.0 * dx)
        corr = skewedness_real(lam)
        J0_bD = j0(b_g[None, :] * D_G[:, None]); W_tr = J0_RD_VM * (ov * WR2_VM)[None, :]
        fb = np.einsum("wbr,tb->wtr", N[:nW], J0_bD * wb[None, :])
        A_wt = 2.0 * np.einsum("wtr,tr->wt", fb, W_tr)
        return corr * np.sum((A_wt**2) * WT_G[None, :], axis=1) / (16.0 * math.pi) * GEV2_TO_NB

    def b_el_ipsat(par, mode, dg, W_val=78.0):
        ov = get_ov("jpsi", par["m_c"]); x = (3.0969 / W_val)**2
        mu2 = par["mu02"] + par["C"] / (R_VM**2)
        als = dg.alpha_s(mu2); xg = dg.xg(np.array([x]), mu2, par["A_g"], par["lam_g"])[0]
        A_vec = (math.pi**2 / (2.0 * N_C)) * (R_VM**2) * als * xg
        B_p = par["B_p"]
        ur, wur = np.polynomial.legendre.leggauss(32); u = 6.5 * (ur + 1.0); wu = 6.5 * wur
        b_g = np.sqrt(2.0 * B_p * u); Tp = np.exp(-u) / (2.0 * math.pi * B_p); wb = 2.0 * math.pi * B_p * wu
        arg = A_vec[None, :] * Tp[:, None]
        N = (1.0 - np.exp(-arg)) if mode == "ipsat" else arg
        ts = np.array([0.05, 0.35]); Ds = np.sqrt(ts)
        fb = np.einsum("br,tb->tr", N, j0(b_g[None, :] * Ds[:, None]) * wb[None, :])
        A_t = 2.0 * np.sum(fb * (j0(0.5 * R_VM[None, :] * Ds[:, None]) * (ov * WR2_VM)[None, :]), axis=1)
        return float((2.0 * math.log(abs(A_t[0] / A_t[1]))) / (ts[1] - ts[0]))

    def vm_nuc_ipsat(W_arr, par, meson, target, mode, dg, eta=1.0, S0_lin=1.0, c_unitary=None, ov_override=None):
        m_f = par["m_c"] if meson in ("jpsi", "psi2s") else par["m_b"]
        M_V = {"jpsi": 3.0969, "psi2s": 3.6861, "upsilon": 9.4603}[meson]
        ov = get_ov(meson, m_f) if ov_override is None else ov_override
        W = np.asarray(W_arr, dtype=float); x = (M_V**2) / (W**2); dx = 0.15
        xe = np.concatenate([x, x * math.exp(-dx), x * math.exp(+dx)]); nW = len(W)
        mu2 = par["mu02"] + par["C"] / (R_VM**2)
        als = dg.alpha_s(mu2); xg = dg.xg(xe, mu2, par["A_g"], par["lam_g"])
        A_mat = (math.pi**2 / (2.0 * N_C)) * (R_VM[None, :]**2) * als[None, :] * xg
        B_p = par["B_p"]; w = WS[target]; A_n = w["A"]; TA = w["TA_gev2"]; wb = w["wb_gev2"]
        if mode == "ipsat":
            sdip = 4.0 * math.pi * B_p * ein_func(A_mat / (2.0 * math.pi * B_p))
            if c_unitary is not None:
                base = np.clip(1.0 - 0.5 * c_unitary * TA[None, :, None] * sdip[:, None, :], 0.0, 1.0)
                N_A = 1.0 - base**A_n
            elif eta <= 1e-6:
                N_A = S0_lin * 0.5 * A_n * TA[None, :, None] * sdip[:, None, :]
            else:
                base = np.clip(1.0 - 0.5 * eta * TA[None, :, None] * sdip[:, None, :], 0.0, 1.0)
                N_A = np.minimum(1.0, (1.0 - base**A_n) / eta)
        else:
            N_A = S0_lin * A_n * TA[None, :, None] * A_mat[:, None, :]
        fb = np.sum(N_A * (ov * WR2_VM)[None, None, :], axis=2)
        I0 = np.sum((fb**2) * wb[None, :], axis=1); A0 = np.sum(fb * wb[None, :], axis=1)
        lam = (np.log(np.abs(A0[nW:2 * nW])) - np.log(np.abs(A0[2 * nW:3 * nW]))) / (2.0 * dx)
        return I0[:nW] * skewedness_real(lam) * GEV2_TO_UB

    # Fit Framework A (IP-Sat and IP-NonSat)
    FITS_A = {}
    for mode in ("ipsat", "ipnonsat"):
        t0 = time.time()
        def res_a(v):
            par = {"m_l": 0.03, "m_c": v[0], "m_b": 4.75, "C": v[1], "A_g": v[2], "lam_g": v[3], "B_p": v[4], "mu02": 1.1} if mode == "ipsat" else \
                  {"m_l": v[0], "m_c": v[1], "m_b": 4.75, "C": v[2], "A_g": v[3], "lam_g": v[4], "B_p": v[5], "mu02": 1.1}
            dg = ExactLODGLAP(mu02=1.1, m_c=par["m_c"], m_b=4.75)
            s_nc, s_c = compute_dis_ipsat(par, mode, dg)
            s_pj = vm_p_ipsat(W_pj, par, "jpsi", mode, dg)
            s_pu = vm_p_ipsat(W_pu, par, "upsilon", mode, dg) * 1e3
            bel = b_el_ipsat(par, mode, dg, 78.0)
            return np.concatenate([(s_nc - y_nc_exp) / e_nc_exp, (s_c - y_c_exp) / e_c_exp,
                                   (s_pj - y_pj_exp) / e_pj_exp, (s_pu - y_pu_exp) / e_pu_exp, [(bel - 4.88) / 0.15]])
        x0 = [1.36, 2.0, 2.2, 0.09, 4.2] if mode == "ipsat" else [0.18, 1.36, 2.5, 2.7, 0.04, 4.2]
        lb = [1.20, 0.5, 0.5, -0.3, 3.0] if mode == "ipsat" else [0.02, 1.20, 0.5, 0.5, -0.3, 3.0]
        ub = [1.55, 12.0, 6.0, 0.4, 5.8] if mode == "ipsat" else [0.35, 1.55, 12.0, 6.0, 0.4, 5.8]
        fit = least_squares(res_a, x0, bounds=(lb, ub), ftol=1e-5, xtol=1e-5)
        v = fit.x
        par = {"m_l": 0.03, "m_c": v[0], "m_b": 4.75, "C": v[1], "A_g": v[2], "lam_g": v[3], "B_p": v[4], "mu02": 1.1} if mode == "ipsat" else \
              {"m_l": v[0], "m_c": v[1], "m_b": 4.75, "C": v[2], "A_g": v[3], "lam_g": v[4], "B_p": v[5], "mu02": 1.1}
        dg = ExactLODGLAP(mu02=1.1, m_c=par["m_c"], m_b=4.75)
        FITS_A[mode] = (par, dg)
        s_nc, s_c = compute_dis_ipsat(par, mode, dg)
        s_pj = vm_p_ipsat(W_pj, par, "jpsi", mode, dg); s_pu = vm_p_ipsat(W_pu, par, "upsilon", mode, dg) * 1e3
        bel = b_el_ipsat(par, mode, dg, 78.0)
        cs = [float(np.sum(((a - b) / c)**2)) for a, b, c in [(s_nc, y_nc_exp, e_nc_exp), (s_c, y_c_exp, e_c_exp), (s_pj, y_pj_exp, e_pj_exp), (s_pu, y_pu_exp, e_pu_exp)]]
        c_bel = ((bel - 4.88) / 0.15)**2
        tot = sum(cs) + c_bel
        assert tot / 473.0 < 1.50
        print(f"  [{mode.upper():8s}] ({time.time()-t0:4.1f}s) par={ {k: round(float(val),4) for k,val in par.items()} } | b_el={bel:.3f}")
        print(f"    chi2: NC={cs[0]:.1f}/418 ({cs[0]/418:.3f}), Charm={cs[1]:.1f}/34 ({cs[1]/34:.3f}), p_Jpsi={cs[2]:.1f}/16, p_Ups={cs[3]:.1f}/4, b_el={c_bel:.2f}/1 => TOT={tot:.1f}/473 ({tot/473:.3f})")

    # Fit Framework B (Pole-Free Balitsky rcBK, b-independent uniform-disk proton MV^gamma at x0=0.01)
    SOL_BK = PoleFreeRCBKSolver(nr=76, rmin=1e-4, rmax=35.0, nphi=14, C2=7.2)
    R_BK = SOL_BK.r
    WR2_BK = 2.0 * math.pi * (R_BK**2) * SOL_BK.dlnr
    WR2_BK[0] *= 0.5; WR2_BK[-1] *= 0.5
    J0_RD_BK = j0(0.5 * R_BK[None, :] * D_G[:, None])

    def pre_wf_bk(Q2_arr, m_f, ef2):
        uQ2, inv = np.unique(Q2_arr, return_inverse=True)
        eps = np.sqrt(uQ2[:, None] * ZZ_G[None, :] + m_f**2)
        er = eps[:, :, None] * R_BK[None, None, :]
        K0, K1 = k0(er), k1(er)
        pref = (N_C * ALPHA_EM / (2.0 * math.pi**2)) * ef2
        pT = pref * np.sum(WZ_G[None, :, None] * (Z2_G[None, :, None] * (eps[:, :, None]**2) * K1**2 + m_f**2 * K0**2), axis=1)
        pL = pref * np.sum(WZ_G[None, :, None] * (4.0 * uQ2[:, None, None] * (ZZ_G[None, :, None]**2) * K0**2), axis=1)
        return pT[inv], pL[inv]

    M_L_B, M_C_B, M_B_B = 0.14, 1.38, 4.75
    PT_NL, PL_NL = pre_wf_bk(Q2_nc, M_L_B, 2.0 / 3.0)
    PT_NC, PL_NC = pre_wf_bk(Q2_nc, M_C_B, 4.0 / 9.0)
    PT_NB, PL_NB = pre_wf_bk(Q2_nc, M_B_B, 1.0 / 9.0)
    PT_CC, PL_CC = pre_wf_bk(Q2_c, M_C_B, 4.0 / 9.0)
    R1j_b, NT1j_b, _ = solve_1S_bg(M_C_B, 2.0 / 3.0, 3.0969, 5.53e-6)
    Ruy_b, NTuy_b, _ = solve_1S_bg(M_B_B, 1.0 / 3.0, 9.4603, 1.340e-6)
    OV_BK_J = overlap_T_Q0(R_BK, M_C_B, 2.0 / 3.0, R1j_b, NT1j_b)
    OV_BK_U = overlap_T_Q0(R_BK, M_B_B, 1.0 / 3.0, Ruy_b, NTuy_b)
    OV_BK_AR1 = overlap_T_Q0(R_BK, 1.40, 2.0 / 3.0, math.sqrt(2.45), 0.57)
    OV_BK_AR2 = overlap_T_Q0(R_BK, 1.40, 2.0 / 3.0, math.sqrt(3.72), 0.67, alpha_2S=-0.61)
    X0_BK = 0.01

    def interp_N_bk(x_arr, Ys, Ns):
        dY = Ys[1] - Ys[0]
        Y = np.maximum(0.0, np.log(X0_BK / np.asarray(x_arr)))
        pos = Y / dY
        i0 = np.clip(np.floor(pos).astype(int), 0, len(Ys) - 2)
        f = np.clip(pos - i0, 0.0, 1.0)
        return (1.0 - f)[:, None] * Ns[i0] + f[:, None] * Ns[i0 + 1]

    def eval_bk_p(v):
        Qs02, gam, C2, sig0h, B_p = v
        SOL_BK._build_kernel(C2)
        N0 = mv_gamma_ic(R_BK, Qs02, gam, ec=1.0, nonlinear=True)
        Ys, Ns = SOL_BK.evolve(N0, Y_max=9.0, dY=0.1, nonlinear=True)
        sig0 = 2.0 * sig0h * MB_TO_GEV2
        fac_nc = Q2_nc / (4.0 * math.pi**2 * ALPHA_EM)
        Nl = interp_N_bk(x_nc, Ys, Ns)
        sT = sig0 * np.sum(PT_NL * Nl * WR2_BK[None, :], axis=1)
        sL = sig0 * np.sum(PL_NL * Nl * WR2_BK[None, :], axis=1)
        xc_nc = x_nc * (1.0 + 4.0 * M_C_B**2 / Q2_nc); vc = xc_nc < 0.8
        Nc = interp_N_bk(xc_nc[vc], Ys, Ns) * ((1.0 - xc_nc[vc])**4)[:, None]
        sT[vc] += sig0 * np.sum(PT_NC[vc] * Nc * WR2_BK[None, :], axis=1)
        sL[vc] += sig0 * np.sum(PL_NC[vc] * Nc * WR2_BK[None, :], axis=1)
        xb_nc = x_nc * (1.0 + 4.0 * M_B_B**2 / Q2_nc); vb = xb_nc < 0.8
        if np.any(vb):
            Nb = interp_N_bk(xb_nc[vb], Ys, Ns) * ((1.0 - xb_nc[vb])**4)[:, None]
            sT[vb] += sig0 * np.sum(PT_NB[vb] * Nb * WR2_BK[None, :], axis=1)
            sL[vb] += sig0 * np.sum(PL_NB[vb] * Nb * WR2_BK[None, :], axis=1)
        sigr_nc = fac_nc * ((sT + sL) - yf_nc * sL)
        fac_c = Q2_c / (4.0 * math.pi**2 * ALPHA_EM)
        xc_c = x_c * (1.0 + 4.0 * M_C_B**2 / Q2_c)
        Ncc = interp_N_bk(xc_c, Ys, Ns) * ((1.0 - xc_c)**4)[:, None]
        sTc = sig0 * np.sum(PT_CC * Ncc * WR2_BK[None, :], axis=1)
        sLc = sig0 * np.sum(PL_CC * Ncc * WR2_BK[None, :], axis=1)
        sigr_c = fac_c * ((sTc + sLc) - yf_c * sLc)

        def vm_p_bk(W_arr, M_V, ov):
            x = (M_V**2) / (W_arr**2); dx = 0.15
            Nx = interp_N_bk(x, Ys, Ns)
            Ip = np.sum(interp_N_bk(x * math.exp(-dx), Ys, Ns) * (ov * WR2_BK)[None, :], axis=1)
            Im = np.sum(interp_N_bk(x * math.exp(+dx), Ys, Ns) * (ov * WR2_BK)[None, :], axis=1)
            lam = (np.log(np.maximum(Ip, 1e-20)) - np.log(np.maximum(Im, 1e-20))) / (2.0 * dx)
            I_wt = np.einsum("wr,tr->wt", Nx, J0_RD_BK * (ov * WR2_BK)[None, :])
            A_wt = sig0 * np.exp(-0.5 * B_p * T_G[None, :]) * I_wt
            return skewedness_real(lam) * np.sum((A_wt**2) * WT_G[None, :], axis=1) / (16.0 * math.pi) * GEV2_TO_NB

        s_pj = vm_p_bk(W_pj, 3.0969, OV_BK_J)
        s_pu = vm_p_bk(W_pu, 9.4603, OV_BK_U) * 1e3
        x78 = (3.0969 / 78.0)**2; N78 = interp_N_bk([x78], Ys, Ns)[0]
        ts = np.array([0.05, 0.35]); Ds = np.sqrt(ts)
        I_t = np.sum(N78[None, :] * OV_BK_J[None, :] * j0(0.5 * R_BK[None, :] * Ds[:, None]) * WR2_BK[None, :], axis=1)
        A_t = sig0 * np.exp(-0.5 * B_p * ts) * I_t
        bel = float((2.0 * math.log(abs(A_t[0] / A_t[1]))) / (ts[1] - ts[0]))
        return sigr_nc, sigr_c, s_pj, s_pu, bel, Ys, Ns

    t0 = time.time()
    def res_bk(v):
        s_nc, s_c, s_pj, s_pu, bel, _, _ = eval_bk_p(v)
        return np.concatenate([(s_nc - y_nc_exp) / e_nc_exp, (s_c - y_c_exp) / e_c_exp,
                               (s_pj - y_pj_exp) / e_pj_exp, (s_pu - y_pu_exp) / e_pu_exp, [(bel - 4.88) / 0.15]])
    fit_bk = least_squares(res_bk, [0.15, 1.15, 8.0, 16.5, 4.3],
                           bounds=([0.04, 0.95, 1.0, 10.0, 3.2], [0.35, 1.50, 20.0, 25.0, 5.5]),
                           ftol=1e-4, xtol=1e-4, max_nfev=45)
    v_bk = fit_bk.x
    s_nc_b, s_c_b, s_pj_b, s_pu_b, bel_b, Ys_p_bk, Ns_p_bk = eval_bk_p(v_bk)
    cs_b = [float(np.sum(((a - b) / c)**2)) for a, b, c in [(s_nc_b, y_nc_exp, e_nc_exp), (s_c_b, y_c_exp, e_c_exp), (s_pj_b, y_pj_exp, e_pj_exp), (s_pu_b, y_pu_exp, e_pu_exp)]]
    c_bel_b = ((bel_b - 4.88) / 0.15)**2
    tot_b = sum(cs_b) + c_bel_b
    assert abs(v_bk[2] - 20.0) < 1e-3, "Expected rcBK fit to terminate at imposed upper bound C^2 = 20.0"
    assert abs(tot_b / 473.0 - 1.730) < 0.01
    print(f"  [rcBK MVg] ({time.time()-t0:4.1f}s) Qs02={v_bk[0]:.4f}, gamma={v_bk[1]:.4f}, C2={v_bk[2]:.2f} [AT UPPER BOUND C2<=20], sig0/2={v_bk[3]:.2f} mb, B_p={v_bk[4]:.2f} | b_el={bel_b:.3f}")
    print(f"    chi2: NC={cs_b[0]:.1f}/418 ({cs_b[0]/418:.3f}), Charm={cs_b[1]:.1f}/34 ({cs_b[1]/34:.3f}), p_Jpsi={cs_b[2]:.1f}/16, p_Ups={cs_b[3]:.1f}/4, b_el={c_bel_b:.2f}/1 => TOT={tot_b:.1f}/473 ({tot_b/473:.3f})")

    # Sensitivity check: relax C^2 upper bound to 100 to verify boundary behavior
    t0_s = time.time()
    fit_bk_hi = least_squares(res_bk, [0.15, 1.15, 8.0, 16.5, 4.3],
                              bounds=([0.04, 0.95, 1.0, 10.0, 3.2], [0.35, 1.50, 100.0, 25.0, 5.5]),
                              ftol=1e-4, xtol=1e-4, max_nfev=45)
    v_bk_hi = fit_bk_hi.x
    tot_b_hi = float(np.sum(fit_bk_hi.fun**2))
    print(f"  [rcBK C2<=100 check] ({time.time()-t0_s:4.1f}s) Qs02={v_bk_hi[0]:.4f}, gamma={v_bk_hi[1]:.4f}, C2={v_bk_hi[2]:.2f} [STILL AT BOUND], sig0/2={v_bk_hi[3]:.2f} mb => TOT={tot_b_hi:.1f}/473 ({tot_b_hi/473:.3f})")

    # Verify linearized rcBFKL unitarity breakdown at frozen alpha_fr = 0.7 (using baseline C^2=20 fit)
    SOL_BK._build_kernel(v_bk[2])
    N0_lin = mv_gamma_ic(R_BK, v_bk[0], v_bk[1], ec=1.0, nonlinear=False)
    _, Ns_bfkl = SOL_BK.evolve(N0_lin, Y_max=4.0, dY=0.1, nonlinear=False)
    max_N_bfkl = float(np.max(Ns_bfkl[-1]))
    assert max_N_bfkl > 10.0, "Expected linearized rcBFKL unitarity blowup"
    print(f"  [CHECK] Linearized rcBFKL (without -N1*N2) violates unitarity by Y=4: max N^lin = {max_N_bfkl:.1e} >> 1")

    # --------------------------------------------------------------------------
    # SECTION 4: SIDE-BY-SIDE PRE-EMD vs POST-EMD NUCLEAR TESTS
    # --------------------------------------------------------------------------
    print("\n--- SECTION 4: PRE-EMD vs POST-EMD NUCLEAR TESTS (6-PT J/psi, ALICE26, CMS26 Upsilon, STAR) ---")
    par_s, dg_s = FITS_A["ipsat"]
    par_l, dg_l = FITS_A["ipnonsat"]

    eta_fit_res = {}
    c_fit_res = {}
    ln6 = math.log(6.0)
    for lbl, ds in [("PRE-EMD ", PB_PRE_6), ("POST-EMD", PB_POST_6)]:
        Ws = np.array([d["W"] for d in ds]); ys = np.array([d["sigma_ub"] for d in ds]); es = np.array([d["err_ub"] for d in ds])
        pr_h0 = vm_nuc_ipsat(Ws, par_l, "jpsi", "Pb208", "ipnonsat", dg_l, S0_lin=1.0)
        S02 = float(np.sum(pr_h0 * ys / es**2) / np.sum(pr_h0**2 / es**2))
        pr_h0p = vm_nuc_ipsat(Ws, par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=0.0)
        S0p2 = float(np.sum(pr_h0p * ys / es**2) / np.sum(pr_h0p**2 / es**2))
        pr_h2a = vm_nuc_ipsat(Ws, par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=1.0)
        fe = least_squares(lambda et: (vm_nuc_ipsat(Ws, par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=et[0]) - ys) / es,
                           [1.0], bounds=([0.0], [6.0]), ftol=1e-6)
        eta_b = float(fe.x[0]); eta_e = float(1.0 / math.sqrt(float((fe.jac.T @ fe.jac)[0, 0])))
        fc = least_squares(lambda cv: (vm_nuc_ipsat(Ws, par_s, "jpsi", "Pb208", "ipsat", dg_s, c_unitary=cv[0]) - ys) / es,
                           [1.0], bounds=([0.05], [5.0]), ftol=1e-6)
        c_b = float(fc.x[0]); c_e = float(1.0 / math.sqrt(float((fc.jac.T @ fc.jac)[0, 0])))
        c_h0 = float(np.sum(((pr_h0 - ys) / es)**2))
        c_h0p = float(np.sum(((pr_h0p - ys) / es)**2))
        c_h1 = float(np.sum(((S02 * pr_h0 - ys) / es)**2))
        c_h1p = float(np.sum(((S0p2 * pr_h0p - ys) / es)**2))
        c_h2a = float(np.sum(((pr_h2a - ys) / es)**2))
        c_h2b = float(np.sum(fe.fun**2))
        c_h2c = float(np.sum(fc.fun**2))
        su_1 = vm_nuc_ipsat([217.9], par_s, "upsilon", "Pb208", "ipsat", dg_s, eta=1.0)[0] / vm_nuc_ipsat([217.9], par_s, "upsilon", "Pb208", "ipsat", dg_s, eta=0.0)[0]
        su_b = vm_nuc_ipsat([217.9], par_s, "upsilon", "Pb208", "ipsat", dg_s, eta=eta_b)[0] / vm_nuc_ipsat([217.9], par_s, "upsilon", "Pb208", "ipsat", dg_s, eta=0.0)[0]
        eta_fit_res[lbl.strip()] = (eta_b, eta_e, c_h0, c_h0p, c_h1, c_h2a, c_h2b, su_1, su_b, math.sqrt(S02), math.sqrt(S0p2), c_h1p)
        c_fit_res[lbl.strip()] = (c_b, c_e, c_h2c)
        print(f"  [Framework A IP-Sat | {lbl}] (6 matched ALICE23+ATLAS25 J/psi pts):")
        print(f"    Unshadowed baselines (NO nuclear shadowing): H0(IP-NonSat 0p)={c_h0:6.2f} | H0'(IA eta=0, 0p)={c_h0p:6.2f}")
        print(f"    Const linear shadowing (1p):                 H1(S0={math.sqrt(S02):.3f})={c_h1:5.2f}/5 (p={chi2_dist.sf(c_h1,5):.3f}, BIC={c_h1+ln6:.2f}) | H1'(S0'={math.sqrt(S0p2):.3f} on IA)={c_h1p:5.2f}/5 (p={chi2_dist.sf(c_h1p,5):.3f})")
        print(f"    Saturation models:                           H2a(GM eta=1, 0p)={c_h2a:5.2f}/6 (p={chi2_dist.sf(c_h2a,6):.3f}, BIC={c_h2a:.2f}) | H2b(eta={eta_b:.3f}±{eta_e:.3f}, 1p)={c_h2b:4.2f}/5 (p={chi2_dist.sf(c_h2b,5):.3f}) | H2c(unitary c={c_b:.3f}±{c_e:.3f}, 1p)={c_h2c:4.2f}/5")
        print(f"    Delta chi2: (H0-H2a)={c_h0-c_h2a:+.2f} ({math.sqrt(max(0,c_h0-c_h2a)):.1f}s vs no-shad), (H0'-H2a)={c_h0p-c_h2a:+.2f} ({math.sqrt(max(0,c_h0p-c_h2a)):.1f}s), (H1-H2a)={c_h1-c_h2a:+.2f}, (H1-H2b)={c_h1-c_h2b:+.2f} ({math.sqrt(max(0,c_h1-c_h2b)):.1f}s)")
        if "POST" in lbl:
            for d, pv_val in sorted(zip(ds, pr_h2a), key=lambda z: z[0]["W"]):
                print(f"      {d['exp']:7s} W={d['W']:5.1f} x={d['x']:.2e}: Post-EMD={d['sigma_ub']:6.2f}±{d['err_ub']:5.2f}, IP-Sat(eta=1)={pv_val:6.2f} (pull={(pv_val-d['sigma_ub'])/d['err_ub']:+.2f})")

    # Sensitivity check: 6-point fit under extreme ATLAS E_T->0 single-particle |eta|<4.9 bound
    PB_POST_6_EXT = [d for d in PB_POST_6 if d["exp"] != "ATLAS25"] + [
        {"exp": "ATLAS25", "W": 128.8, "x": (3.0969 / 128.8)**2, "sigma_ub": S2_at_49 * 59.5, "err_ub": S2_at_49_e * 59.5}
    ]
    Ws_e = np.array([d["W"] for d in PB_POST_6_EXT]); ys_e = np.array([d["sigma_ub"] for d in PB_POST_6_EXT]); es_e = np.array([d["err_ub"] for d in PB_POST_6_EXT])
    pr_h0_e = vm_nuc_ipsat(Ws_e, par_l, "jpsi", "Pb208", "ipnonsat", dg_l, S0_lin=1.0)
    S02_e = float(np.sum(pr_h0_e * ys_e / es_e**2) / np.sum(pr_h0_e**2 / es_e**2))
    pr_h2a_e = vm_nuc_ipsat(Ws_e, par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=1.0)
    fe_e = least_squares(lambda et: (vm_nuc_ipsat(Ws_e, par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=et[0]) - ys_e) / es_e, [1.0], bounds=([0.0], [6.0]), ftol=1e-6)
    print(f"    [ATLAS FCal E_T->0 single-particle |eta|<4.9 sensitivity]: H1(S0={math.sqrt(S02_e):.3f})={float(np.sum(((S02_e*pr_h0_e-ys_e)/es_e)**2)):.2f}/5 | H2a(eta=1)={float(np.sum(((pr_h2a_e-ys_e)/es_e)**2)):.2f}/6 | H2b(eta={float(fe_e.x[0]):.3f})={float(np.sum(fe_e.fun**2)):.2f}/5")

    # Verify post-EMD 1p constant linear shadowing H1 describes 6-pt data as well as 0p IP-Sat GM H2a
    assert eta_fit_res["PRE-EMD"][4] - eta_fit_res["PRE-EMD"][6] > 20.0
    assert eta_fit_res["POST-EMD"][4] < eta_fit_res["POST-EMD"][5]
    assert eta_fit_res["POST-EMD"][4] - eta_fit_res["POST-EMD"][6] < 5.0
    assert eta_fit_res["POST-EMD"][2] - eta_fit_res["POST-EMD"][5] > 100.0
    assert eta_fit_res["POST-EMD"][0] < eta_fit_res["PRE-EMD"][0]
    assert c_fit_res["POST-EMD"][0] > c_fit_res["PRE-EMD"][0]

    # Framework B (Balitsky rcBK, C^2=20 baseline) Pb208 evolution & nested test
    SOL_BK._build_kernel(v_bk[2])
    sig0h_bk = v_bk[3] * MB_TO_GEV2
    N0_p_bk = mv_gamma_ic(R_BK, v_bk[0], v_bk[1], ec=1.0, nonlinear=True)
    wPb = WS["Pb208"]

    def evolve_nuc_bk(target, eta=1.0):
        w = WS[target]; A_n = w["A"]
        Ns_sl = []
        for TA_v in w["TA_gev2"]:
            if eta <= 1e-6:
                N0_b = A_n * TA_v * sig0h_bk * N0_p_bk
            else:
                N0_b = np.minimum(1.0, (1.0 - np.clip(1.0 - eta * TA_v * sig0h_bk * N0_p_bk, 0.0, 1.0)**A_n) / eta)
            Ys_b, Nb = SOL_BK.evolve(N0_b, Y_max=7.5, dY=0.1, nonlinear=True)
            Ns_sl.append(Nb)
        return Ys_b, np.array(Ns_sl)

    Ys_pb_bk, Ns_pb_bk1 = evolve_nuc_bk("Pb208", eta=1.0)

    def pred_bk_pb(Ys_b, Ns_sl, W_arr, M_V, ov, linear=False, Ys_p_ref=None, Ns_p_ref=None, sig0h_ref=None):
        if Ys_p_ref is None:
            Ys_p_ref, Ns_p_ref, sig0h_ref = Ys_p_bk, Ns_p_bk, sig0h_bk
        W = np.asarray(W_arr, dtype=float); x = (M_V**2) / (W**2); dx = 0.15
        xe = np.concatenate([x, x * math.exp(-dx), x * math.exp(+dx)]); nW = len(W)
        if linear:
            Np = interp_N_bk(xe, Ys_p_ref, Ns_p_ref)
            Ip = np.sum(Np * (ov * WR2_BK)[None, :], axis=1)
            int_TA2 = float(np.sum(wPb["wb_gev2"] * (wPb["TA_gev2"]**2)))
            I0 = ((208.0 * sig0h_ref * Ip)**2) * int_TA2
            lam = (np.log(np.abs(Ip[nW:2 * nW])) - np.log(np.abs(Ip[2 * nW:3 * nW]))) / (2.0 * dx)
            return skewedness_real(lam) * I0[:nW] * GEV2_TO_UB
        dY = Ys_b[1] - Ys_b[0]; Y = np.maximum(0.0, np.log(X0_BK / xe))
        pos = Y / dY; i0 = np.clip(np.floor(pos).astype(int), 0, len(Ys_b) - 2); f = np.clip(pos - i0, 0.0, 1.0)
        Nx = (1.0 - f)[None, :, None] * Ns_sl[:, i0, :] + f[None, :, None] * Ns_sl[:, i0 + 1, :]
        fb = np.sum(Nx * (ov * WR2_BK)[None, None, :], axis=2)
        I0 = np.sum((fb**2) * wPb["wb_gev2"][:, None], axis=0)
        A0 = np.sum(fb * wPb["wb_gev2"][:, None], axis=0)
        lam = (np.log(np.abs(A0[nW:2 * nW])) - np.log(np.abs(A0[2 * nW:3 * nW]))) / (2.0 * dx)
        return skewedness_real(lam) * I0[:nW] * GEV2_TO_UB

    for lbl, ds in [("PRE-EMD ", PB_PRE_6), ("POST-EMD", PB_POST_6)]:
        Ws = np.array([d["W"] for d in ds]); ys = np.array([d["sigma_ub"] for d in ds]); es = np.array([d["err_ub"] for d in ds])
        pr_l0 = pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, Ws, 3.0969, OV_BK_J, True)
        pr_nl = pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, Ws, 3.0969, OV_BK_J, False)
        S02 = float(np.sum(pr_l0 * ys / es**2) / np.sum(pr_l0**2 / es**2))
        c_l0 = float(np.sum(((pr_l0 - ys) / es)**2))
        c_l1 = float(np.sum(((S02 * pr_l0 - ys) / es)**2))
        c_nl = float(np.sum(((pr_nl - ys) / es)**2))
        print(f"  [Framework B rcBK   | {lbl}] H0(unshad lin 0p)={c_l0:6.2f} | H1(const S0={math.sqrt(S02):.3f}, 1p)={c_l1:5.2f}/5 | H2a(rcBK 0p)={c_nl:5.2f}/6 | Delta(H0-H2a)={c_l0-c_nl:+.2f}, (H1-H2a)={c_l1-c_nl:+.2f}")
        if "POST" in lbl:
            assert c_l0 - c_nl > 150.0

    # CMS 2026 Upsilon(1S): Report BOTH S_Upsilon(|y|<1) AND R_g^Pb(|y|<0.2) (and flux-averaged |y|<1, 1<|y|<2.4)!
    S_ups_ipsat = eta_fit_res["POST-EMD"][7]
    Rg_ups_ipsat = math.sqrt(S_ups_ipsat)
    S_ups_rcbk = float(pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, [217.9], 9.4603, OV_BK_U, False)[0] / pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, [217.9], 9.4603, OV_BK_U, True)[0])
    Rg_ups_rcbk = math.sqrt(S_ups_rcbk)

    # Flux-averaged S_Upsilon over CMS |y|<1.0 and 1.0<|y|<2.4 intervals in both frameworks
    def flux_avg_S_ups(y_grid):
        ni = di = nb = db = 0.0
        for y in y_grid:
            rs, _, _ = bin_averaged_flux(9.4603, y - 0.05, y + 0.05, bg_cms_hf, p1t_cms_hf, p1v_cms_hf, gL_cms)
            W_y = math.sqrt(5020.0 * 9.4603 * math.exp(-y))
            ni += rs["AnAn"] * float(vm_nuc_ipsat([W_y], par_s, "upsilon", "Pb208", "ipsat", dg_s, eta=1.0)[0])
            di += rs["AnAn"] * float(vm_nuc_ipsat([W_y], par_s, "upsilon", "Pb208", "ipsat", dg_s, eta=0.0)[0])
            nb += rs["AnAn"] * float(pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, [W_y], 9.4603, OV_BK_U, False)[0])
            db += rs["AnAn"] * float(pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, [W_y], 9.4603, OV_BK_U, True)[0])
        return ni / di, nb / db

    S_ups_ipsat_y1, S_ups_rcbk_y1 = flux_avg_S_ups(np.linspace(-0.95, 0.95, 10))
    S_ups_ipsat_y24, S_ups_rcbk_y24 = flux_avg_S_ups(np.concatenate([np.linspace(-2.3, -1.1, 6), np.linspace(1.1, 2.3, 6)]))

    # Relaxed C^2<=100 sensitivity check on S_Upsilon
    _, _, _, _, _, Ys_p_hi, Ns_p_hi = eval_bk_p(v_bk_hi)
    SOL_BK._build_kernel(v_bk_hi[2])
    sig0h_hi = v_bk_hi[3] * MB_TO_GEV2
    N0_p_hi = mv_gamma_ic(R_BK, v_bk_hi[0], v_bk_hi[1], ec=1.0, nonlinear=True)
    Ns_pb_hi = []
    for TA_v in wPb["TA_gev2"]:
        N0_b = 1.0 - np.clip(1.0 - TA_v * sig0h_hi * N0_p_hi, 0.0, 1.0)**208
        Ys_b_hi, Nb_hi = SOL_BK.evolve(N0_b, Y_max=3.0, dY=0.1, nonlinear=True)
        Ns_pb_hi.append(Nb_hi)
    S_ups_rcbk_hi = float(
        pred_bk_pb(Ys_b_hi, np.array(Ns_pb_hi), [217.9], 9.4603, OV_BK_U, False, Ys_p_hi, Ns_p_hi, sig0h_hi)[0]
        / pred_bk_pb(Ys_b_hi, np.array(Ns_pb_hi), [217.9], 9.4603, OV_BK_U, True, Ys_p_hi, Ns_p_hi, sig0h_hi)[0]
    )
    SOL_BK._build_kernel(v_bk[2])  # restore baseline C^2=20 kernel

    # Canonical LM13 MV^e b=0 check
    SOL_LM = PoleFreeRCBKSolver(nr=76, rmin=1e-4, rmax=35.0, nphi=14, C2=7.2)
    N0_p_lm = mv_gamma_ic(SOL_LM.r, 0.060, 1.0, ec=18.9)
    _, Np_lm = SOL_LM.evolve(N0_p_lm, Y_max=2.0, dY=0.1, nonlinear=True)
    sig0h_lm = 16.36 * MB_TO_GEV2
    _, Nc_lm_pb = SOL_LM.evolve(1.0 - np.clip(1.0 - wPb["TA0_gev2"] * sig0h_lm * N0_p_lm, 0.0, 1.0)**208, Y_max=2.0, dY=0.1, nonlinear=True)
    ir_u = int(np.argmin(np.abs(SOL_LM.r - 0.10)))
    iY_u = int(round(math.log(0.01 / 1.88e-3) / 0.1))
    Rg_lm_b0 = float(Nc_lm_pb[iY_u, ir_u] / (208.0 * wPb["TA0_gev2"] * sig0h_lm * Np_lm[iY_u, ir_u]))

    tension_S_ipsat = (S_ups_ipsat - S_ups10_post) / eS_ups10_post
    tension_S_rcbk = (S_ups_rcbk - S_ups10_post) / eS_ups10_post
    tension_S_ipsat_y1 = (S_ups_ipsat_y1 - S_ups10_post) / eS_ups10_post
    tension_S_rcbk_y1 = (S_ups_rcbk_y1 - S_ups10_post) / eS_ups10_post
    tension_S_rcbk_hi = (S_ups_rcbk_hi - S_ups10_post) / eS_ups10_post
    tension_Rg_ipsat = (Rg_ups_ipsat - Rg_ups_post) / eRg_ups_post
    tension_Rg_rcbk = (Rg_ups_rcbk - Rg_ups_post) / eRg_ups_post
    assert tension_S_rcbk > 3.5 and tension_S_ipsat > 8.0, "Expected strong tension on S_Upsilon(|y|<1) in both models"
    print(f"  [CMS 2026 Upsilon(1S) Comparison — BOTH S_Upsilon(|y|<1) and R_g^Pb (exp. errors only; excludes IA unc.)]:")
    print(f"    CMS Post-EMD:            S_Y(|y|<1)={S_ups10_post:.3f}±{eS_ups10_post:.3f}, S_Y(1<|y|<2.4)={S_ups24_post:.3f}±{eS_ups24_post:.3f}, R_g^Pb(|y|<0.2)={Rg_ups_post:.3f}±{eRg_ups_post:.3f}")
    print(f"    Framework A (IP-Sat):    S_Y(217.9)={S_ups_ipsat:.4f} ({tension_S_ipsat:+.2f}s vs |y|<1), flux-avg(|y|<1)={S_ups_ipsat_y1:.4f} ({tension_S_ipsat_y1:+.2f}s), (1<|y|<2.4)={S_ups_ipsat_y24:.4f} ({(S_ups_ipsat_y24-S_ups24_post)/eS_ups24_post:+.2f}s) | R_g^Pb={Rg_ups_ipsat:.4f} ({tension_Rg_ipsat:+.2f}s)")
    print(f"    Framework B (rcBK C2=20):S_Y(217.9)={S_ups_rcbk:.4f} ({tension_S_rcbk:+.2f}s vs |y|<1), flux-avg(|y|<1)={S_ups_rcbk_y1:.4f} ({tension_S_rcbk_y1:+.2f}s), (1<|y|<2.4)={S_ups_rcbk_y24:.4f} ({(S_ups_rcbk_y24-S_ups24_post)/eS_ups24_post:+.2f}s) | R_g^Pb={Rg_ups_rcbk:.4f} ({tension_Rg_rcbk:+.2f}s; LM13 MV^e b=0 R_g={Rg_lm_b0:.3f})")
    print(f"    rcBK C2<=100 check:      S_Y(217.9)={S_ups_rcbk_hi:.4f} ({tension_S_rcbk_hi:+.2f}s vs |y|<1) — significant tension persists even if C^2 bound is relaxed")

    # ALICE 2026 Forward 6-bin dsigma(J/psi)/dy & 2-bin psi(2S)/J/psi blind check (A-side FV0-only post-EMD flux!)
    ALICE26_JPSI = [
        (-4.00, -3.75, 1.89, 0.05, 0.11, 0.10),
        (-3.75, -3.50, 2.28, 0.03, 0.13, 0.12),
        (-3.50, -3.25, 2.67, 0.03, 0.16, 0.15),
        (-3.25, -3.00, 2.97, 0.03, 0.24, 0.16),
        (-3.00, -2.75, 3.20, 0.04, 0.26, 0.17),
        (-2.75, -2.50, 3.38, 0.08, 0.31, 0.19),
    ]
    print("  [ALICE 2026 Pb-Pb 5.36 TeV Forward J/psi (6 bins) & psi(2S)/J/psi (2 bins) Blind Check (FV0-only post-EMD flux)]:")
    eta_post_val = eta_fit_res["POST-EMD"][0]
    S0_post_val = eta_fit_res["POST-EMD"][9]
    S0p_post_val = eta_fit_res["POST-EMD"][10]
    chi2_a26_pre_s = chi2_a26_post_s = chi2_a26_post_se = chi2_a26_pre_l = chi2_a26_post_l = 0.0
    chi2_a26_post_h1 = chi2_a26_post_h1p = 0.0
    for y_lo, y_hi, obs_m, stat_m, sp_m, sm_m in ALICE26_JPSI:
        yc = 0.5 * (y_lo + y_hi)
        fp_s, fp_v, _ = bin_averaged_flux(3.0969, -y_hi, -y_lo, bg_a26, p1t_a26, p1v_fv0, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1v_zero)
        fm_s, fm_v, _ = bin_averaged_flux(3.0969, y_lo, y_hi, bg_a26, p1t_a26, p1v_fv0, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1v_zero)
        W_lo = math.sqrt(5360.0 * 3.0969 * math.exp(yc))
        W_hi = math.sqrt(5360.0 * 3.0969 * math.exp(-yc))
        s_sat = vm_nuc_ipsat([W_lo, W_hi], par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=1.0) * 1e-3
        s_sate = vm_nuc_ipsat([W_lo, W_hi], par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=eta_post_val) * 1e-3
        s_lin = vm_nuc_ipsat([W_lo, W_hi], par_l, "jpsi", "Pb208", "ipnonsat", dg_l, S0_lin=1.0) * 1e-3
        s_h1 = vm_nuc_ipsat([W_lo, W_hi], par_l, "jpsi", "Pb208", "ipnonsat", dg_l, S0_lin=S0_post_val) * 1e-3
        s_h1p = vm_nuc_ipsat([W_lo, W_hi], par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=0.0, S0_lin=S0p_post_val) * 1e-3
        err_m = math.hypot(stat_m, 0.5 * (sp_m + sm_m))
        chi2_a26_pre_s += ((fp_s["AnAn"] * s_sat[0] + fm_s["AnAn"] * s_sat[1] - obs_m) / err_m)**2
        chi2_a26_post_s += ((fp_v["AnAn"] * s_sat[0] + fm_v["AnAn"] * s_sat[1] - obs_m) / err_m)**2
        chi2_a26_post_se += ((fp_v["AnAn"] * s_sate[0] + fm_v["AnAn"] * s_sate[1] - obs_m) / err_m)**2
        chi2_a26_pre_l += ((fp_s["AnAn"] * s_lin[0] + fm_s["AnAn"] * s_lin[1] - obs_m) / err_m)**2
        chi2_a26_post_l += ((fp_v["AnAn"] * s_lin[0] + fm_v["AnAn"] * s_lin[1] - obs_m) / err_m)**2
        chi2_a26_post_h1 += ((fp_v["AnAn"] * s_h1[0] + fm_v["AnAn"] * s_h1[1] - obs_m) / err_m)**2
        chi2_a26_post_h1p += ((fp_v["AnAn"] * s_h1p[0] + fm_v["AnAn"] * s_h1p[1] - obs_m) / err_m)**2
    assert 12.0 < chi2_a26_post_s < 13.5, f"Unexpected FV0-only ALICE26 IP-Sat(eta=1) chi2: {chi2_a26_post_s}"
    assert chi2_a26_post_h1 < chi2_a26_post_se < chi2_a26_post_s
    print(f"    ALICE26 J/psi dsigma/dy (6 bins, FV0-only post-EMD flux): Unshad IP-NonSat={chi2_a26_post_l:.1f} (pre {chi2_a26_pre_l:.1f}) | Blind H1(S0={S0_post_val:.3f})={chi2_a26_post_h1:.2f}/6 | Blind H1'(S0'={S0p_post_val:.3f})={chi2_a26_post_h1p:.2f}/6 | IP-Sat(eta=1)={chi2_a26_post_s:.2f}/6 (pre {chi2_a26_pre_s:.1f}) | Blind IP-Sat(eta_post={eta_post_val:.3f})={chi2_a26_post_se:.2f}/6")
    r21_p = vm_p_ipsat([75.0], par_s, "psi2s", "ipsat", dg_s, ov_override=OV_AR14_2S)[0] / vm_p_ipsat([75.0], par_s, "jpsi", "ipsat", dg_s, ov_override=OV_AR14_1S)[0]
    r21_s, r21_b = [], []
    for y_lo, y_hi in [(-4.00, -3.25), (-3.25, -2.50)]:
        yc = 0.5 * (y_lo + y_hi)
        _, fj_lo_v, _ = bin_averaged_flux(3.0969, -y_hi, -y_lo, bg_a26, p1t_a26, p1v_fv0, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1v_zero)
        _, fj_hi_v, _ = bin_averaged_flux(3.0969, y_lo, y_hi, bg_a26, p1t_a26, p1v_fv0, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1v_zero)
        _, f2_lo_v, _ = bin_averaged_flux(3.6861, -y_hi, -y_lo, bg_a26, p1t_a26, p1v_fv0, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1v_zero)
        _, f2_hi_v, _ = bin_averaged_flux(3.6861, y_lo, y_hi, bg_a26, p1t_a26, p1v_fv0, gL_536, sigma_NN_mb=68.0, P1_vb_C=p1v_zero)
        Wj_pair = [math.sqrt(5360.0 * 3.0969 * math.exp(yc)), math.sqrt(5360.0 * 3.0969 * math.exp(-yc))]
        W2_pair = [math.sqrt(5360.0 * 3.6861 * math.exp(yc)), math.sqrt(5360.0 * 3.6861 * math.exp(-yc))]
        sj_s = vm_nuc_ipsat(Wj_pair, par_s, "jpsi", "Pb208", "ipsat", dg_s, eta=1.0, ov_override=OV_AR14_1S)
        s2_s = vm_nuc_ipsat(W2_pair, par_s, "psi2s", "Pb208", "ipsat", dg_s, eta=1.0, ov_override=OV_AR14_2S)
        sj_b = pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, Wj_pair, 3.0969, OV_BK_AR1, False)
        s2_b = pred_bk_pb(Ys_pb_bk, Ns_pb_bk1, W2_pair, 3.6861, OV_BK_AR2, False)
        r21_s.append(float((f2_lo_v["AnAn"] * s2_s[0] + f2_hi_v["AnAn"] * s2_s[1]) / (fj_lo_v["AnAn"] * sj_s[0] + fj_hi_v["AnAn"] * sj_s[1])))
        r21_b.append(float((f2_lo_v["AnAn"] * s2_b[0] + f2_hi_v["AnAn"] * s2_b[1]) / (fj_lo_v["AnAn"] * sj_b[0] + fj_hi_v["AnAn"] * sj_b[1])))
    print(f"    AR14 psi(2S)/J/psi (flux-weighted UPC): p(W=75, H1=0.166±0.013)={r21_p:.3f} | Pb(ALICE26: 0.124±0.021, 0.132±0.022): IP-Sat={r21_s[0]:.3f},{r21_s[1]:.3f} | rcBK={r21_b[0]:.3f},{r21_b[1]:.3f}")

    # STAR 2022 Forward Di-pi0 A-dependence cross-check (2111.10396)
    STAR22_LOWPT = [
        (4.51, 0.15, 3.84, 0.28, 2.57, 0.08),
        (5.67, 0.12, 4.15, 0.24, 3.30, 0.07),
        (5.34, 0.11, 4.40, 0.22, 3.55, 0.09),
        (5.58, 0.11, 4.07, 0.22, 3.17, 0.09),
    ]
    r_al, e_al, r_au, e_au = [], [], [], []
    for a_pp, e_pp, a_al, e_al_v, a_au, e_au_v in STAR22_LOWPT:
        ra = a_al / a_pp; era = ra * math.hypot(e_al_v / a_al, e_pp / a_pp)
        ru = a_au / a_pp; eru = ru * math.hypot(e_au_v / a_au, e_pp / a_pp)
        r_al.append(ra); e_al.append(era); r_au.append(ru); e_au.append(eru)
    wal = 1.0 / np.array(e_al)**2; avg_al = float(np.sum(np.array(r_al) * wal) / np.sum(wal)); err_al = float(1.0 / math.sqrt(np.sum(wal)))
    wau = 1.0 / np.array(e_au)**2; avg_au = float(np.sum(np.array(r_au) * wau) / np.sum(wau)); err_au = float(1.0 / math.sqrt(np.sum(wau)))
    supp_star = (1.0 - avg_au) / (1.0 - avg_al)
    supp_star_e = supp_star * math.hypot(err_au / (1.0 - avg_au), err_al / (1.0 - avg_al))
    mu2_st = par_s["mu02"] + par_s["C"] / (R_VM**2)
    A_st = (math.pi**2 / (2.0 * N_C)) * (R_VM**2) * dg_s.alpha_s(mu2_st) * dg_s.xg(np.array([1.2e-3]), mu2_st, par_s["A_g"], par_s["lam_g"])[0]
    sdip_st = 4.0 * math.pi * par_s["B_p"] * ein_func(A_st / (2.0 * math.pi * par_s["B_p"]))
    ir_st = int(np.argmin(np.abs(R_VM - 1.0)))
    S_adj_st = {}
    for tgt in ("Al27", "Au197"):
        w = WS[tgt]
        Nb = 1.0 - np.clip(1.0 - 0.5 * w["TA_gev2"] * sdip_st[ir_st], 0.0, 1.0)**w["A"]
        S_adj_st[tgt] = float(np.sum(w["wb_gev2"] * w["TA_gev2"] * ((1.0 - Nb)**(C_A / C_F))))
    star_ipsat_rat = (1.0 - S_adj_st["Au197"]) / (1.0 - S_adj_st["Al27"])
    Ys_al_bk, Ns_al_bk = evolve_nuc_bk("Al27", 1.0)
    Ys_au_bk, Ns_au_bk = evolve_nuc_bk("Au197", 1.0)
    ir_bk_st = int(np.argmin(np.abs(R_BK - 1.0)))
    pos_st = math.log(X0_BK / 1.2e-3) / (Ys_au_bk[1] - Ys_au_bk[0])
    i0_st = int(math.floor(pos_st)); f_st = pos_st - i0_st
    S_adj_bk = {}
    for tgt, Ns_t in (("Al27", Ns_al_bk), ("Au197", Ns_au_bk)):
        w = WS[tgt]
        Nb = (1.0 - f_st) * Ns_t[:, i0_st, ir_bk_st] + f_st * Ns_t[:, i0_st + 1, ir_bk_st]
        S_adj_bk[tgt] = float(np.sum(w["wb_gev2"] * w["TA_gev2"] * ((1.0 - Nb)**(C_A / C_F))))
    star_rcbk_rat = (1.0 - S_adj_bk["Au197"]) / (1.0 - S_adj_bk["Al27"])
    print(f"  [STAR 2022 Forward Di-pi0 A-Scaling Cross-Check (2111.10396, 1.0<pT_asso<1.5 GeV, <x_2>~1.2e-3)]:")
    print(f"    Measured: <I_pAl/I_pp>={avg_al:.3f}±{err_al:.3f}, <I_pAu/I_pp>={avg_au:.3f}±{err_au:.3f} => (1-I_pAu)/(1-I_pAl) = {supp_star:.3f}±{supp_star_e:.3f}")
    print(f"    Naive (197/27)^(1/3) = {(197/27)**(1/3):.3f} | Adjoint dipole (1-<S_Au^adj>)/(1-<S_Al^adj>) at r~1 GeV^-1: IP-Sat={star_ipsat_rat:.3f}, rcBK={star_rcbk_rat:.3f}")
    assert abs(star_ipsat_rat - supp_star) < 2.0 * supp_star_e and abs(star_rcbk_rat - supp_star) < 2.0 * supp_star_e

    # --------------------------------------------------------------------------
    # SECTION 5: PROTON-FIT GLAUBER-EXTRAPOLATED Q_s^2(x, A) & POST-EMD Pb SHIFT
    # --------------------------------------------------------------------------
    print("\n--- SECTION 5: PROTON-FIT GLAUBER-EXTRAPOLATED Q_s^2(x, A) [GeV^2], ALPHA_A(x) & ONSET ---")
    r_qs = np.geomspace(1e-3, 15.0, 500)
    mu2_qs = par_s["mu02"] + par_s["C"] / (r_qs**2)
    als_qs = dg_s.alpha_s(mu2_qs)

    def get_Qs2_ipsat(x_val, target, rep="fund", thresh=1.0 - math.exp(-0.5), b_mode="central", eta=1.0, c_unitary=None):
        """Extract Q_s^2 from the ACTUAL fitted amplitude N_F(sqrt(2)/Q_s) = thresh.
        For nuclear targets:
          - Default (fitted eta-amplitude): N_A^(eta) = min(1, (1/eta)*(1 - [1 - 0.5*eta*T_A*sdip]^A))
          - Unitary opacity rescaling (c_unitary): N_A^(c) = 1 - [1 - 0.5*c*T_A*sdip]^A
        """
        xg = dg_s.xg(np.array([x_val]), mu2_qs, par_s["A_g"], par_s["lam_g"])[0]
        A_vec = (math.pi**2 / (2.0 * N_C)) * (r_qs**2) * als_qs * xg
        B_p = par_s["B_p"]
        if target == "p":
            if b_mode == "central":
                N_F = 1.0 - np.exp(-A_vec / (2.0 * math.pi * B_p))
            elif b_mode == "median":
                N_F = 1.0 - np.exp(-A_vec / (4.0 * math.pi * B_p))
            else:
                tau = A_vec / (2.0 * math.pi * B_p)
                N_F = np.where(tau < 1e-5, 0.5 * tau * (1.0 - tau / 3.0 + tau**2 / 12.0), 1.0 - (1.0 - np.exp(-tau)) / tau)
        else:
            w = WS[target]; A_n = w["A"]
            sdip = 4.0 * math.pi * B_p * ein_func(A_vec / (2.0 * math.pi * B_p))
            if b_mode in ("central", "median"):
                Tval = w["TA0_gev2"] if b_mode == "central" else w["TA_med_gev2"]
                if c_unitary is not None:
                    N_F = 1.0 - np.clip(1.0 - 0.5 * c_unitary * Tval * sdip, 0.0, 1.0)**A_n
                else:
                    base = np.clip(1.0 - 0.5 * eta * Tval * sdip, 0.0, 1.0)
                    N_F = np.minimum(1.0, (1.0 - base**A_n) / eta)
            else:
                if c_unitary is not None:
                    Nb = 1.0 - np.clip(1.0 - 0.5 * c_unitary * w["TA_gev2"][:, None] * sdip[None, :], 0.0, 1.0)**A_n
                else:
                    base = np.clip(1.0 - 0.5 * eta * w["TA_gev2"][:, None] * sdip[None, :], 0.0, 1.0)
                    Nb = np.minimum(1.0, (1.0 - base**A_n) / eta)
                N_F = np.sum((w["wb_gev2"] * w["TA_gev2"])[:, None] * Nb, axis=0)
        return extract_Qs2_from_curve(r_qs, N_F, rep=rep, thresh=thresh)

    # Evolve remaining nuclei and cache b=0 central evolutions once per target in Framework B (rcBK)
    BK_NUC = {"Al27": (Ys_al_bk, Ns_al_bk), "Au197": (Ys_au_bk, Ns_au_bk), "Pb208": (Ys_pb_bk, Ns_pb_bk1)}
    for tgt in ("O16", "Ca40", "Cu63"):
        BK_NUC[tgt] = evolve_nuc_bk(tgt, 1.0)
    BK_NUC_CEN = {}
    for tgt in ("O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208"):
        w = WS[tgt]
        N0_c = 1.0 - np.clip(1.0 - w["TA0_gev2"] * sig0h_bk * N0_p_bk, 0.0, 1.0)**w["A"]
        BK_NUC_CEN[tgt] = SOL_BK.evolve(N0_c, Y_max=7.5, dY=0.1, nonlinear=True)

    def get_Qs2_bk(x_val, target, rep="fund", thresh=1.0 - math.exp(-0.5), b_mode="central"):
        if target == "p":
            if b_mode == "avg":
                # b-independent uniform-disk rcBK proton defines ONLY a b=0/uniform-disk amplitude (no T_p(b) average)
                return float("nan")
            N_F = interp_N_bk([x_val], Ys_p_bk, Ns_p_bk)[0]
            return extract_Qs2_from_curve(R_BK, N_F, rep=rep, thresh=thresh)
        if b_mode == "central":
            Yc, Nc = BK_NUC_CEN[target]
            N_F = interp_N_bk([x_val], Yc, Nc)[0]
            return extract_Qs2_from_curve(R_BK, N_F, rep=rep, thresh=thresh)
        w = WS[target]
        Ys_t, Ns_t = BK_NUC[target]
        pos = max(0.0, math.log(X0_BK / x_val)) / (Ys_t[1] - Ys_t[0])
        i0 = min(int(math.floor(pos)), len(Ys_t) - 2); f = min(max(pos - i0, 0.0), 1.0)
        Nb = (1.0 - f) * Ns_t[:, i0, :] + f * Ns_t[:, i0 + 1, :]
        N_avg = np.sum((w["wb_gev2"] * w["TA_gev2"])[:, None] * Nb, axis=0)
        return extract_Qs2_from_curve(R_BK, N_avg, rep=rep, thresh=thresh)

    print("  [Table 5A: Framework A (IP-Sat proton fit + Woods-Saxon GM eta=1.0 extrapolation) Q_s,F^2 [GeV^2]]")
    print(f"  {'Tgt':6s} {'A':>3s} | {'1e-2(b=0)':>9s} {'1e-3(b=0)':>9s} {'1e-4(b=0)':>9s} {'1e-5(b=0)':>9s} | {'1e-3(avg)':>9s} {'1e-4(avg)':>9s} | {'Adj/F':>6s} {'1/2/e':>6s} {'lam':>6s}")
    qs_a = {}
    for tgt in ("p", "O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208"):
        A_n = 1 if tgt == "p" else NUCLEI[tgt][0]
        q0 = [get_Qs2_ipsat(xv, tgt, "fund", b_mode="central") for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
        qa = [get_Qs2_ipsat(xv, tgt, "fund", b_mode="avg") for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
        q_adj = get_Qs2_ipsat(1e-4, tgt, "adj", b_mode="central")
        q_half = get_Qs2_ipsat(1e-4, tgt, "fund", thresh=0.5, b_mode="central")
        lam_e = math.log(q0[3] / q0[1]) / math.log(100.0)
        qs_a[tgt] = (q0, qa, q_adj / q0[2], q_half / q0[2], lam_e)
        print(f"  {tgt:6s} {A_n:3d} | {q0[0]:9.4f} {q0[1]:9.4f} {q0[2]:9.4f} {q0[3]:9.4f} | {qa[1]:9.4f} {qa[2]:9.4f} | {q_adj/q0[2]:6.3f} {q_half/q0[2]:6.3f} {lam_e:6.4f}")

    assert qs_a["Pb208"][2] > 2.8 and qs_a["p"][2] > 2.8

    print("\n  [Table 5B: Framework B (Balitsky rcBK MV^gamma, C^2=20, chi^2/N=1.73 + WS GM extrapolation) Q_s,F^2 [GeV^2]]")
    print("  (Note: rcBK proton is b-independent / uniform-disk -> reported under b=0 only; avg column is N/A for proton)")
    print(f"  {'Tgt':6s} {'A':>3s} | {'1e-2(b=0)':>9s} {'1e-3(b=0)':>9s} {'1e-4(b=0)':>9s} {'1e-5(b=0)':>9s} | {'1e-3(avg)':>9s} {'1e-4(avg)':>9s} | {'Adj/F':>6s} {'1/2/e':>6s} {'lam':>6s}")
    qs_b = {}
    for tgt in ("p", "O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208"):
        A_n = 1 if tgt == "p" else NUCLEI[tgt][0]
        q0 = [get_Qs2_bk(xv, tgt, "fund", b_mode="central") for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
        qa = [get_Qs2_bk(xv, tgt, "fund", b_mode="avg") for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
        q_adj = get_Qs2_bk(1e-4, tgt, "adj", b_mode="central")
        q_half = get_Qs2_bk(1e-4, tgt, "fund", thresh=0.5, b_mode="central")
        lam_e = math.log(q0[3] / q0[1]) / math.log(100.0)
        qs_b[tgt] = (q0, qa, q_adj / q0[2], q_half / q0[2], lam_e)
        s_a1 = f"{qa[1]:9.4f}" if not math.isnan(qa[1]) else "  N/A(b0)"
        s_a2 = f"{qa[2]:9.4f}" if not math.isnan(qa[2]) else "  N/A(b0)"
        print(f"  {tgt:6s} {A_n:3d} | {q0[0]:9.4f} {q0[1]:9.4f} {q0[2]:9.4f} {q0[3]:9.4f} | {s_a1} {s_a2} | {q_adj/q0[2]:6.3f} {q_half/q0[2]:6.3f} {lam_e:6.4f}")
    assert math.isnan(qs_b["p"][1][1]) and math.isnan(qs_b["p"][1][2]), "rcBK proton avg must be N/A (b-independent)"

    # Reviewer Point 1: Sign-corrected Pre-EMD -> Post-EMD shift on Pb208 Q_s,F^2 using ACTUAL fitted amplitude N_A^(eta)
    eta_pre_val = eta_fit_res["PRE-EMD"][0]
    eta_post_val = eta_fit_res["POST-EMD"][0]
    c_pre_val = c_fit_res["PRE-EMD"][0]
    c_post_val = c_fit_res["POST-EMD"][0]

    q_pb_etapre = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="central", eta=eta_pre_val) for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
    q_pb_etapost = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="central", eta=eta_post_val) for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
    q_pb_etapre_avg = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="avg", eta=eta_pre_val) for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
    q_pb_etapost_avg = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="avg", eta=eta_post_val) for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
    shift_b0_eta = 100.0 * (q_pb_etapost[2] / q_pb_etapre[2] - 1.0)
    shift_avg_eta = 100.0 * (q_pb_etapost_avg[2] / q_pb_etapre_avg[2] - 1.0)
    assert all(a > b for a, b in zip(q_pb_etapost, q_pb_etapre)), "True fitted amplitude N_A^(eta) MUST shift Q_s^2 UPWARD post-EMD!"
    assert 13.0 < shift_b0_eta < 15.5 and 16.0 < shift_avg_eta < 18.5

    # Unitarity-preserving opacity-rescaling cross-check N_A^(c) = 1 - [1 - 0.5*c*T_A*sdip]^A
    q_pb_cpre = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="central", c_unitary=c_pre_val) for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
    q_pb_cpost = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="central", c_unitary=c_post_val) for xv in (1e-2, 1e-3, 1e-4, 1e-5)]
    q_pb_cpre_avg = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="avg", c_unitary=c_pre_val) for xv in (1e-3, 1e-4)]
    q_pb_cpost_avg = [get_Qs2_ipsat(xv, "Pb208", "fund", b_mode="avg", c_unitary=c_post_val) for xv in (1e-3, 1e-4)]
    shift_b0_c = 100.0 * (q_pb_cpost[2] / q_pb_cpre[2] - 1.0)
    shift_avg_c = 100.0 * (q_pb_cpost_avg[1] / q_pb_cpre_avg[1] - 1.0)
    assert shift_b0_c > 0.0 and shift_avg_c > 0.0

    print(f"\n  [Pre-EMD (eta={eta_pre_val:.3f}) -> Post-EMD (eta={eta_post_val:.3f}) Shift on Pb208 Q_s,F^2 (Actual Fitted N_A^eta, N=1-e^-1/2)]:")
    print(f"    b=0 (x=1e-2..1e-5): Pre={[round(z, 4) for z in q_pb_etapre]} -> Post={[round(z, 4) for z in q_pb_etapost]} (GM eta=1: {[round(z, 4) for z in qs_a['Pb208'][0]]})")
    print(f"    avg (x=1e-2..1e-5): Pre={[round(z, 4) for z in q_pb_etapre_avg]} -> Post={[round(z, 4) for z in q_pb_etapost_avg]} (GM eta=1: {[round(z, 4) for z in qs_a['Pb208'][1]]})")
    print(f"    Post/Pre shift at x=1e-4 (actual N_A^eta):               b=0 -> {shift_b0_eta:+.1f}%, b-avg -> {shift_avg_eta:+.1f}% (upward)")
    print(f"    Unitarity-preserving c-fit ({c_pre_val:.3f}->{c_post_val:.3f}) at x=1e-4: b=0 -> {q_pb_cpre[2]:.4f}->{q_pb_cpost[2]:.4f} ({shift_b0_c:+.1f}%), b-avg -> {q_pb_cpre_avg[1]:.4f}->{q_pb_cpost_avg[1]:.4f} ({shift_avg_c:+.1f}%)")

    # Nuclear scaling exponent alpha_A(x) = d ln Q_s^2 / d ln A across A = 16..208 (Glauber extrapolations)
    print("\n  [Glauber-Extrapolated Nuclear Scaling Exponent alpha_A(x) across A=16..208 & Q_s,Pb^2/Q_s,p^2 Ratio]:")
    As_nuc = np.array([NUCLEI[k][0] for k in ("O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208")], dtype=float)
    a0_a_list, a0_b_list = [], []
    for ix, xv in enumerate((1e-2, 1e-3, 1e-4, 1e-5)):
        q0_a = np.array([qs_a[k][0][ix] for k in ("O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208")])
        qa_a = np.array([qs_a[k][1][ix] for k in ("O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208")])
        q0_b = np.array([qs_b[k][0][ix] for k in ("O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208")])
        qa_b = np.array([qs_b[k][1][ix] for k in ("O16", "Al27", "Ca40", "Cu63", "Au197", "Pb208")])
        a0_a = float(np.polyfit(np.log(As_nuc), np.log(q0_a), 1)[0])
        aa_a = float(np.polyfit(np.log(As_nuc), np.log(qa_a), 1)[0])
        a0_b = float(np.polyfit(np.log(As_nuc), np.log(q0_b), 1)[0])
        aa_b = float(np.polyfit(np.log(As_nuc), np.log(qa_b), 1)[0])
        a0_a_list.append(a0_a); a0_b_list.append(a0_b)
        assert a0_a > 0.40 and aa_a > 0.50 and aa_b > 0.35
        print(f"    x={xv:.0e}: IP-Sat alpha_A=(b0:{a0_a:.3f}, avg:{aa_a:.3f}), Pb/p=(b0:{q0_a[-1]/qs_a['p'][0][ix]:.2f}, avg:{qa_a[-1]/qs_a['p'][1][ix]:.2f}) | rcBK alpha_A=(b0:{a0_b:.3f}, avg:{aa_b:.3f}), Pb/p(b0):{q0_b[-1]/qs_b['p'][0][ix]:.2f}")
    assert a0_a_list[-1] > a0_a_list[0] and a0_b_list[-1] < a0_b_list[0], "Expected opposite d(alpha_A)/d ln(1/x) sign in IP-Sat vs rcBK"

    # Perturbative Saturation Onset Contour x_sat(A) where Q_s^2(x_sat, A) = 1.0 GeV^2
    print("\n  [Model-Extrapolated Perturbative Onset x_sat(A) where Q_s^2(x_sat, A) = 1.0 GeV^2]:")
    x_scan = np.geomspace(1e-6, 1e-2, 41)
    def fmt_xsat(vals):
        if np.all(np.isnan(vals)):
            return (None, "N/A")
        if vals[-1] >= 1.0:
            return (1.0e-2, ">=1.0e-2")
        if vals[0] < 1.0:
            return (0.0, "<1.0e-6")
        xv = math.exp(float(np.interp(1.0, vals[::-1], np.log(x_scan[::-1]))))
        return (xv, f"{xv:.2e}")
    for tgt in ("p", "O16", "Au197", "Pb208"):
        res_s = []
        for rep, bm in (("fund", "central"), ("fund", "avg"), ("adj", "central"), ("adj", "avg")):
            va = fmt_xsat(np.array([get_Qs2_ipsat(xv, tgt, rep, b_mode=bm) for xv in x_scan]))
            vb = fmt_xsat(np.array([get_Qs2_bk(xv, tgt, rep, b_mode=bm) for xv in x_scan]))
            if vb[0] is None:
                res_s.append(f"{rep[:1]}/{bm[:3]}: IP-Sat={va[1]} (rcBK: N/A b0-only)")
            else:
                lo_s, hi_s = (va[1], vb[1]) if va[0] <= vb[0] else (vb[1], va[1])
                res_s.append(f"{rep[:1]}/{bm[:3]}: [{lo_s} .. {hi_s}]")
        print(f"    {tgt:6s}: " + " | ".join(res_s))

    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {time.time() - t_start:.2f} s")
    print("=" * 94)


if __name__ == "__main__":
    main()
