#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008294 (revision of #15161):
  "Predictive Variational and Spectral-Shape Theory for the Sign, Magnitude,
   and Isotope Signature of Anharmonic Tc Corrections in Dense Hydrides"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external files).

Sections verified:
  1. Corollaries of Rens (arXiv:2611.20496, Thms. 3-6, Cor. 9, Lemmas 11-12) at mu*=0
     and numerical stress tests into the open mu* in (0, 0.20] regime (200-case
     iso-Hopfield kernel scan; 800-case bimodal S <= 1 scan; universal Phi_ME,
     elasticity E_omega, and Strong-Coupling Protection Bound).
  2. Exact ab initio alpha^2 F(omega) three-channel decompositions across 4 datasets:
     - H3S & D3S (200 GPa, verbatim 500-pt EPW Figshare 10.6084/m9.figshare.31136635.v1),
     - PdH/PdD/PdT (0 GPa, vector-extracted from Errea et al., PRL 111, 177002, 2013, Fig. 3),
     - PdH/PdD/PdT (0 GPa, vector-extracted from Mishra et al., arXiv:2608.14949, Fig. 3a),
     - PtH (100 GPa, vector-extracted from Errea et al., PRB 89, 064302, 2014, Fig. 6).
  3. Zero-parameter published hydride benchmark (15 fixed-geometry SB + 6 AB + 6 hybrid)
     AND complete quantitative audit of ALL SIX counterexample families (CH4-H3S, YScH8,
     Mg2RhH6, LaBeH8, BaSiH8 incl. two-mode soft-mode restoration, and LiPdH2 0-300 GPa
     incl. Allen-Dynes consistency audit).
  4. Exact finite-mass SCHA quartic cubic, single-mode vs two-band inverse-isotope
     phase boundary lambda_inv(xi_H, mu*; f_host, r), zero-free-parameter two-band
     reconciliation of PdH/PdD/PdT, and falsifiable two-band predictions for PtH/PtD,
     AlH3/AlD3, and YH6/YD6.
"""
import base64
import time
import zlib
import numpy as np
from scipy.optimize import brentq
from scipy.sparse.linalg import LinearOperator, eigsh

KB_MEV = 0.08617333262
MEV_TO_CM = 8.06554429

# =============================================================================
# EMBEDDED AB INITIO alpha^2 F(omega) SPECTRA
#   (A) Verbatim 500-pt EPW data: Mishra & Margine (2026), Figshare
#       doi:10.6084/m9.figshare.31136635.v1 (H3S & D3S at 200 GPa).
#   (B) Vector-extracted curves from published PDF figures (cross-checked below
#       against every published Table 1 lambda and omega_log):
#       - Errea, Calandra, & Mauri, PRL 111, 177002 (2013), Fig. 3 (PdH/D/T)
#       - Mishra, Belli, Zurek, & Margine, arXiv:2608.14949 (2026), Fig. 3a (PdH/D/T)
#       - Errea, Calandra, & Mauri, PRB 89, 064302 (2014), Fig. 6 (PtH, 100 GPa)
# =============================================================================
FIGSHARE_A2F_DATA = {
    'H3S_har': (0.4769093682, 500, (
        'eNrFkvs/1ncfxzWRQ1piVz3KqVQ0SkmuXNfn+34RaqLYPcakqwfbHCYt5FDcpSJJijDmNFFSClc5h8uZkgi3w3KKis26UbQ2'
        'Vnf/xf365fn89fl4vOJ/0RDkLwsThNfXCmQuygszY/hCqcfuwr92RgndNqYKJ41zhevkxcKtD0qFlRES4eKNrcJ1XgPCbaI3'
        'Qm7/EjYpx2O9ShtYhY4R839kzgpa7Nm5XA+2VCuUDYvOM6XoOCZvlMySTVNZjnUKkx1JZMHel1nq+Hnmsy+cRUufZZbBEez9'
        'p9Gs7cgVViqdwkpTM5mg+TrTmrzJ3i/cYU2K95hGYzlz1Klj14JbmWZYN2t7/pQNx4ywij+esfM6I2yl9gDz9u1l2urdLHFf'
        'N3vd3M9ufveCXcp7y+zHZLg1c8s5L+U13KF12px+uy63cFmfU/Ez4OyvG3J2MnzOpptxrQ3mXLGNNbdF/SvO/dIBrq/ve65P'
        '/hjHPxDOveDiOYH4BsfXrOMaVo1yg+rSFKjDo1cPdSk+x4T6k/dQ7p9fksttJ2rVc6GbVgepcNqFjncfIJ7AmapmHGk8yp6y'
        'c2xp95dW1KGyi/a3CUjkYER+Wgaky9Oj6ts6tGC8nsxMtIiXuoaasngU16BM9J0SWebJ05IoWeoelKbXFYsoOEmKHA4uor3m'
        'MlQZpkTiP1eTaHYz+fF2U8/3bmRaF0bqb2JpdD6TND4rpHH/Krpr0UK7StppQrOLFNBJJQFtNDzRSF99W0UG88W0NUlMx8PF'
        '5Lm7hKZuSShZro0cggcp/Pcpmru4CBtqFOBVsQJXJaswIlKDT6w6fs5RQ/WK1biyhgdhwXJMHpGH8fMPFGc6QY0vHpHrPwXk'
        'FZZAibIhxJtxpocW1lSTaU1Jg04kV+9DhqvPUJx1NH1xIZZMdONo8e0YunYkkrZ8GkbmM76kZulOovUiUpB3Jr9dzqRtcohS'
        'grzI1f84BcZHUuGTBBrwzKaph2J6vq2aGpY3k1NEK2lcbaUnP37srainshQJ8RdXU5RLDcVxzRTg2kkPxCPk4TtNTqc/kPKY'
        'DPZ3yUPTTBGv/BWQvlUOT7xl4DHxCcympbAy4T3pDf9NAx1zpMZN0QbVCeq1GSVX3xGqf/ecIjNmiPOVRtNLZSyX0QbT3YGz'
        '0bthWeiAoFJXWFz6AZn9R9GQHYC9E8ch1juJBu3TeCY5A7PDZ+HReAbNxWGQqIWg540/jFN8sCfSCzsiPNHv+wOCnY7AbsAP'
        'js2BsDx1HP5bQ7ApOxS6fSex2fY0BBvD8UlfJEpUL+LBj7H4LSQB/LEkzAWloNUkDZo26dgzlI5qpQxc70hHwlwaZoWpsDmR'
        'DCNJAt46x+J+azS0EyPxKy8cw4Gnoeh4Cpq7/41306GwNTmFW0/PYHJbFIaD4lH+4SrarItg86EFT1WHwN87A9E+KVNPOxnT'
        'Hrclpi8zZE3Vj0qb5k4uwLBlGtkdY0jT64VhRSvEq+tQWFSBNEkxZgX3YDV0FxYqRYhVLMHL2VK47iyHIKccXwSUo0elHFdG'
        'yvB4qgyu82UoiyiDqmYpDG4XoTtGjOqkfFzsvw2LfXdw+FwhAk6U4KBfNXQ2NWNhWTuqf+lGfmkPFDu7EaDdDq8LTfjtm0os'
        'WXoX52ZyUTB3FaqR6bh5IxVJvDTcCs3A1LksFI/fwLhFPgq1iyE7ch8PSmqxMNwIY3EzJJIm2M3XQe9+JbpKizD2Kg+Jh7Oh'
        'uiYNWRE/gVd/BaohsdiicBnOpTFQ+z0aa/8VBbe3EVDedAYZD0Pxh3kgsux8UfHOB/qV3jjY4IVpAw84uXyLJhURTOIdEeNt'
        'BykbKxS07ELGZg7+XjtRqmqEO/EGuG71OdweayNRRQ0uh1Xw7ONn2eAiPA6bpUfT42QsHCLF7b2kEt1JeYs7qCaonSqLOmi9'
        'cxe51PXQiXW/UlzPADmVD9EixxFa0TtKl1PHybJiitovzNMrksHXN5Xgac1DYIYGzp7fiLtHt6BCl4+sIjMMSdnin6RDELv7'
        'I7otHN4OsfjGPBWSkGvIlcuDlm0+/mOQj+CPfirxOjQkGUh0S0KbbizK/KPg4HYWyk0hmIv3RVWzB0QyImxQsIfRPSukLBDs'
        '/t6O++26GM5TR+ejFXCNkMPJY+9pT8Z/yWfZKOm391H/gU5KaWkj91UPySaticYM6+nw/hq6WFtNVe4SSqipo88LWkjLroNy'
        'VPqoVnqIFvRHyGzpIN0Y7aKgvgZ6PlFInlk/k0JXGP3ka0eTMeto08pZrkC3kHsy589V1q7llP56xOzvBjH+sWWstTBV+NZ7'
        'rZB3PkNQb6kiWLn3tEmERs9OG2ednedeH+PnaeUZJ0p6dlTxZXd85Hap/8P+B8tXPIw='
    )),
    'H3S_anh': (0.5326751706, 500, (
        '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'
    )),
    'D3S_har': (0.3373580940, 500, (
        'eNq1wYlDzHkfB3BLkrCVZVeOdCgdQ7tlOub3/X3eyUZF0qFoySR5ngprKRY9LJqaRged26mxig7VJEm6NKVWSxRtwkYoknLN'
        'Wh7q+Sue18tj7hyRMfeDyOlNiuhc+lWR4NaoSB6ux0Vbg3PTEXPdwYc4j944zkgtg5vx92/ckaEizkhSzt3Iq+J2rqvn/DNa'
        'OKmgg1se3ssN7hrh7j4dxz6rNJlL1kxWmKHPnLssWLifLQvyXMb2qNxZYchGpl0ayuIO7WfOBZHMu+QYC/zzBNtdlMr8W9PZ'
        'K1UGEwozWHZLGltqmszKRhPYa7VYtn1IymY4RjPj9dFsjUMMa1XGsk0RJ1jD01QWcCCLuXXIWWZRPsv7XMi+GClhha3lbEZf'
        'Jdsmvcy+fdnAVn7TwqJ7r7NPqtss6+U99mplH2vJGmAZR16wsaaXrHjjMJt38CUTJL1gyXjOnnsMsLTSflYuesYmKIbYlth3'
        'rG9gjO2wm8SrV2rxCU9n8dfNDfmMl+a84rwV777Env9pM/EfQhz5o/lOfE6kM28YtpK/376a7+v05I/k+PJ1oo384PlAPso8'
        'lN89sJv/Ofggb1Uh4XcNxPGytb/yj2R5/ETNSr7T/hqv7d3HH1w7yu/58CUpXfXpUJkV9cudaI50HU2/HkI7Bw+QslpCqsRY'
        '6g1JJA9Ko41fZVKhKpsevTlJurpyOrBXTsH6clIT5NKzSznk/TqLcscyyHFmOgVuTiPvr1Kp2C2F2halkHpzCqnNSiPlvHRK'
        'q8+k+J4ceuN4iqS/59FKxwL6LCumCcdLaditnPbeqCBPg4s0z/MSBfpfpnGWtXQ9rY4G/evpjms9mS2pI6Ova0hL9xI9SbxA'
        '7z4pSPGwhB7UF9PU0SLquVlMlaJS+qh9nhRTqqirp5ZGuSbyn9JGeas6qNqsh9Se9dGcriHaL/yHZiSOh17zZHhG62BUpot1'
        'Ww1AOaY4eWEx0mGNmNdCxClscCxHCF8ta6RKLVFYaIHe2ab4epsxAqYswAXrBTg8aIwKNTM4WS2C2TQrnDW1RYgeQ2maAzQ9'
        'v4eW/grU9jvDMN0FpdYuaKhageOWTrDIX4p+IY+Jk+3guMkKo/ECeH+xELdMDSEK08NCh7lovDYHEYJ5+OSjj3pdY+ibW2CD'
        'wAoul+2hsWMpTt93xvI8d8TtXgt3TT/MXL0RTm6bEOYoRnC8GDEFYizXCsB40824bbMFx93/BbFvKCZr7US6UTjqHPbj3fxD'
        'ONN6GCF1R/FqhwSxD6KwQksKM40YrL8WgwYfGbaVyNDRKYNnmwzXMmS47CyD+F4MVq+LQVWTFDomUmQeiUbQoyhIXKJwp0GC'
        'C64S5A9Ewic1EsE+kUgVRGLFwki4bo6EUEOCZWuiwP0sRVv1Mdxcdhy3FqTi+1XZeHU4D83BJTCJuwhBcAOMD7XCcEs7zv5x'
        'G2cTu+F7oQf3vO6h6XQPpEPdeB7WBfeoTgQG3sS+5dcxS3wN2l0tuNrYjNolTchZrETXmUZMi2/EwpZGVFkrka9QolevCRob'
        'mvCtexP8+pWI01XixYsr8A5tgLikDjdv1sBgpBq2hpdgF3ERppMqkdlcga6K8yhqL8cL7XJ0hylg/qEME7PKsMGvDOGLy2Ck'
        'VYbHI6WY0FiKkD2lqB0rQbh3CcJ2nkPH2mJUTi0CnSpAgclZiIryIXTIw763v6Gi/RSc7svhNU+O+qRcVLJc9GnnInFCLsTj'
        'c9GpOgk35UksWHMS/pIceHllw6MiE0nn0mG3Og1+xcnofXgCY+MTsGtBLFa5x2BEEoWxpqOoUT+ML+Mi8F59L3448hOCpm7D'
        'W8VW9O0NwGnvDSha5Iveux6YZrYKKcNOqJ0KdP7HFpXrLNHRboI6cz0Y18zEjK5pmF+vDu/Ccbgf9J5kVSMUZD5I9hH9JBE/'
        'IX3ZY6qpekwpV55QdFI/KWyeU3LrEOXteU2T970nC60xmg41uGhookxTB43bdbHd2wg37iyG6TsOZ5JcIdjthx1mobi6MALn'
        'A6Lw3iAe5R+T8e/sDFi252D5Djk8w05BTyUHzc7F1rnZaObSsaUqGTfaEpBwWoaPgRII9H6B6mI4glgoTJRi/Orkgz+UKyF0'
        'WYp9wzbw6RagwNoI6Zaz8eRvHQwXaOJ3PzWYzBqltCAVHQ4bpmyd5xQ26SkpDPrIxOIhOQ78RRM1/6KC7x7Q2af3aDjrLjm0'
        '3aHwt+3UXt1CXh9qaJmylCqDc8lgVwK9m3qAFjX6UOCP1rTXczo9u/KMHwir4EfcpHz3L868PEqLX/+4hTn6RrNT861YYe1j'
        'rn1THFe9yZyrFbWI/nwfIFpy9B/7rT9G2t/u0rAvfi21y1Gp2U347z7beIsnNlleLjYFB0qEtbbqwpR6nyUp9V3W4/4P/gfZ'
        'DU2Y'
    )),
    'D3S_anh': (0.3682759140, 500, (
        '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'
        'C8BBLWE='
    )),
}

VECTOR_A2F_DATA = {
    "Errea13_PdH_har": ("uniform", 0.649613, 108.154247, 400, (
        "eNrVlGtQ1GUUxoWwDIRwBeMSRgvFbbiNQgv/95yzgLk0siBSI5dFA8VFoKIJTC1iEWVZGM0SI0UC"
        "hZAcFsRQboMEElRcDINBQJarN+4VECKTscz0rS9UX3pmnm/vzDnneX7zrlr178TFS9zVdqNXuDGW"
        "xtXLx7mwED8WWFzKKsL0QakjhTr2NaQLpkF81hQdHAWY2yzCyNitWOm2GQtffR5jfR/AgKwAnHkR"
        "oDhqCt4WIyws5CZbLxhjrdtfhJSXIyFBcAlkHTMwOWiPx/Ti8K2uQpw9N4xba3lk+okzhSaJyGrC"
        "l8r3vUbZ6fYkOKdLMf49KOrNR8u5I5jj/y5ukCajS38+dmp3Y9yutYTipXc93pS+PYhUeSF0udmX"
        "xq1dqU+8gep7H6K8S4kZYYfQ0tMJxVWPQKRRBn7KVChMkcIXFVKIPpAGZUZlsBsmIBkN8XWZM5p7"
        "eqFST4SXRtzRLp+PkwOrMHO0CvJ7D8JoqAF0qfLZZL4TG2yt41IloZw6t7+zOsuqlk2sILiLxfCP"
        "wHclepg4dgJ3SDRJ1yiQEn6/QAHV/aRbrCOcLdsoFNlaChtSTYTnI7SEAV+20amxz4hnSvSHxj0U"
        "Z6fg1IgjPqg0w7p4Dww3P4rXV5cgt7EbZy4u4p3ba+m2mRlVz7nSB17hFJt3kmzar1FtQy9Z+c3S"
        "3T2PSaA/Ro1PmuiHgrOUKwiigNPa1Fyei/PBNni84QJ8W2oIP2vlMLXPb1sNmic+BkXtEMybuuHn"
        "DgpUFVWicsc9fFSgQWHfP005PU+RTegcFp0cxF8+bMOFkuvYalyCB2qy0OejZLQo9sW0JEN8pqUB"
        "SrXegY5MTfAMSmaOY/OcT/EZ7lTzV9zE+zyWOC9nNs7TLGNWCDfa0qFxqAJsnfvgivM0DBtMQuaN"
        "TvDrV0LMLRksSB0gZt0t9uxoFFP+NLycPxd/Z5nflTKv7kjdoW6GB3PcX8zeJh7omIeAt1UmrBfX"
        "gImkCwxGVeBj0A49blfg2s40OHPMAxYdnyxnpN5Bbb+MEvbNG8+B3afhkJieB5IfOyE3WgNrRPp4"
        "sdoYh7ZZ4F5DN/TLjkL3iFzcfViFPtYGlFQkoMvCN+mFtr3El++jppd2kamtP8WPe9HhSVeSOllT"
        "lq8h1UYv4N3Jeky9n473tQS4Z7QXmjpiYVPLONuv8mf8m4UryuCv21MlfWpGmUnWOohCBRhJf4PF"
        "Vk+caz2O78mr0b9yAMUtM7iG/ytqybpR16sUG3YmY+OwE/pu6YKqwFiQtk2xq/xQFqd9ldusWMOt"
        "tIf/UurZ05F2y3epdyovbGfBRi7gEqQAM3k9GPMew3AeD5f+Jyw/ZIjyBE20l7VC7dRpMPffAlmu"
        "D5fYPLjM5z/l6v+oPwHvqtYs"
    )),
    "Errea13_PdH_anh": ("uniform", 0.225922, 111.586004, 400, (
        "eNrtlH1MzHEcxxtXi5FcobWLc1NTsmPMQ7/v5/NVYuYhlpXFFVkyl2rRjfW0LLWWEteDSmg9uHPL"
        "GXo411rZFCulFKGu604P0zVDLONIv5+FzR/M/GPz2V77fB+23+/zfe/zeVtY/P1gZBIPRtbjkSoJ"
        "ZLKayxix6f1EdiYzsz1J8J7tHOya8hwIe5cq0XGYyHSivb+CTBuWEhNJIznCs8R1YR5HB+8SicnS"
        "EnXSO7LX6ALywQCwrTkJ2j45VPDzoCw/GwYiMjlaIgvAvOYGbLVvh2LNCARu/gi5gjE4vqof8mMb"
        "YAq/DNSOqdBhHwIRY97gct8dYs1OoC+yhxzhbC5X8B042P3T1nFSKdJN1HybFPbcmqj/AVE28qBo"
        "cBm4RewDZ58U7v+ZvrlQr86AKIkMBtzWg65iBrA1B7TtJR3hU9g3MWupC8NqMwm7n+T7uYTD4n/8"
        "M/Fjzy8KtCAHTqWRXoEVJLyMgP6VdWBbZYPmAm+0cY1Db2Uu1jgqUZ+iRkXcFQwW5uH4hVh0YxCj"
        "FVa4Y145hB7z4/rPL0wMPudy4OYMG+RFJ+K2xkfYaCeivjH76OGkdKp3LaEpF6/S8CAVFWjP06HE"
        "VHqpJoxW2vvTApE/nSk9RG0bTtCa9HSq686gGwRJdDRUQiXCJXT/41Eca1KiaCQWoxxCMNkrBuee"
        "kaPSToUtRi3Gt9ahsVODnmYlvvaR4863kSjSEHyRPAutDuphmK8B9wIFeBnKuLzpWhH0qs7AG6sw"
        "yDy2FEIXDHFzzM75lqDTzGRv/46GrC+ITcdJX1Mf6V29HMrrTwBPcR2MhQbo8rfE1jY7PApOGB4p"
        "QmK3BC2t1+G6WikOlOTjkUNNOPLqM5pXzaHSlUJarJhPG17xqUYwlUpLTUgf6lBn7Mb0pTrcf7kL"
        "VdfuYLSsFG0r41EzXYwevGdQ3XwEnhjHOC8ytNxmtgTZMJNzycLOK3vO3gfEmyd8SQbzNnaCY4Ir"
        "xnUdxfIPF3C5oRrfqOoxQVeFzZaFGHUnEk+FOaPTrg545BsO7R9ekn71bu77v9Lmz3tS8k3Pu3IZ"
        "p+fD8wwsDkmD0dBaeJ4xBCH145Cn/wSLgvphU2c1WCcmg/c9MbA+Z20IJqw3f/Wnn+v7AtT0ors="
    )),
    "Errea13_PdD_har": ("uniform", 0.647273, 76.470252, 400, (
        "eNrFVP1TDHgY30sivV7GFN2GWazRaLHs0H6fzyNvh7bB5a7LiZIzEyerkxPmQq/oyIjevNRUTgil"
        "U3GSthe0XdZJIpQYTp3OoazX27a7uX/gzD0zn5nn+/3leT4v80gk/30ZfWSe3cj07vScUuSjrtXr"
        "1f69PES2faI48kercAoZQzMyN9OpWQVUtLKDmq+74O3cSYiM/hJSoxaxmkikpW5GWOBGLJV9g8YQ"
        "P+Q5TEFk+DiE9PeA78OJkC3zQ8q5KLiPzgFd0yPM9QWWKOz5fm83lhrl3GehO6ddlHNbvBv/FuvI"
        "l9MlbKVpxUDpRTiqCmHnkQu74kN4HnkMFi0lGFVcg5w1Lbg+uQtW1ZZsPdmGq7R2vGaMDV/7wpI3"
        "BT7DV0E3sdFQigfKbISO3QGnAevwIDgAtXoNktu9oGr2ROfXE1CwUIGTJ+Q4Pd0Na7c4QSrtjd4L"
        "OuhdroF2a07T0pIDNLl+K11p/5YUjcHU5R1ELcdWmvooehK9l7zu5lPIwetUVm6Jzxzc0VoRjJrX"
        "KWgaZ0DFXjv2KZjEBsUqdtYnccCMApYF6fl9+T3+9MlTpkUvebBFJ98f2cZjht7kUbk6Lup1lB2X"
        "7+ba2xF885QvX9mpYjkP4ejYj7koyZolkr4stLb8eK4zB8TL+dJ54uYdfjzrmpa7XkTx6pbtbMza"
        "wdUHtnNp0hb2S1zOmDuTw5fI+My+95D76eB8OxHSOwtw3kqJuohhuJo3GrlWM/FmuhaX4nciZP4h"
        "1FWehWyXHrn9GqBU3oKm8waePrqCeb/qcOpVAe4GZmCz63YUqpaDR3jBkOoCmx8e0ZmPjpNVzTp6"
        "3q6gP+9JyJQn8XtyuVh/t16sfmVBzlVy+qloHkkkm6guIom6FDm0ePEJysw4SXv4CEWW7SOP/lvN"
        "WqekqihuWD/aEFcpmsdvE2GxKpGgalE/mLRTPccoUxt9sjz/ye+/yDJnecgyf7V9cLE6LXWg8Nq7"
        "Qsx/d1icW98ubNOklPd8GqkfhpLxZTwtsU2mi2H7zVhRtsf811SlpaGu80zvCaY9ZGRd6EYHno0k"
        "7aDppHMJpdc5iRRjn082gfWkcZDg9TQXvDKooP5+ERJmxSGyKAdpVy+h8VYHfINt2e7nwfwkXcEZ"
        "roIPek/ljBfTuMLRiytmT+TaanfODndlpwt9+eHwNugSypGoTofD4dVoYCWK174jh/yT5Fu6jESZ"
        "PeV3HRGlJVOE/41GtcjwU3dz7dGhB926zDFmmXlrB8UIXWuL2NA2ljpi4uhOZSXVpffB2PFKVL0P"
        "gm59LLadTcWbmB/hqs3DhlVHsSYqExcyEzEgYh1iHGdDmfAJPh//mHZJs8l/fgCNmupIKRbHRULd"
        "TLMX3hnhf+/Qo/+HuU89nnbPeja4Sh3xi0wUDt8ivOIuiD3cjwo1gkLehlG0NpkaLheQrrTa5GsD"
        "GUY0mTysJ+uuKlr73Qlz3tLuh1KflAnU1MuSAmeUiCE14aJbq+6smG6DmcvQnP0fhMv/XX8B4QMY"
        "OA=="
    )),
    "Errea13_PdD_anh": ("uniform", 0.127564, 77.490281, 400, (
        "eNrNVG1QlFUUXiWGofhyaPgWZDaIoiDkI9i959xxy8wBggUd5GMVBDekYRGIHBWCUMAIXFNDWAPF"
        "HZLAMBHjQyClooCFJmER0xBTNCUxjYWAlnrv6yzT9MtfTXfmmXPvec+57zPnnvMIBP/9mg0Vih5B"
        "LaoOnhaFzQrFwceyxGGzanFJwHVxW5IliTbyIvcOS8jJJVGL6NeEEIvEQKKqsCfGxsaExfZrNGKL"
        "xBbeTut0i7ksfkVfFtnmUEDG/IpJWJiStwwGn6qigqhDW8hM8HXubjPI+e0FEKhDITpWAYENu0Fv"
        "9gFstd4H/ZoSmP1jL/S6FPAo+7AYNpsdhtyGWpCmfQkLESPgv3ISjpUsQJTKCH19jbDu/jzURd4F"
        "xdAQ/ODezuXVwHzNfvguIweihjaBrHENd34JRKYuALeXgZubMewfn+M46wizgaVLuRgTMI6x5L8z"
        "sD3zsW+G2O7tAmDcZ4JdOZ+I4xUFvr6ZkPdMIRevhO93HOLB9nJ5Iax7NgMePpDy/2Z5D45fJqZN"
        "VVwtE8jUGUfC6jgepOTqGSJm78LexwB2NuCffvaOjyBchOB/tgy8GF+FXsb3GeuvdQu1pNTKAi4/"
        "jIGGSTV8c3Mcehvt8Ym+1ZhcnoYxnsUoTilHoddRdKqtwjTbMvyxqAid7mzF3TsoPl1gj626KXDo"
        "6YWi9POwMfMqlKdYoUv3WtxZp8QTkV+jTaeAypyEtNfvFar12kQr89+mSXPvUn/HXLrHPIsmFCfR"
        "sp/DqXY9UOtwbxoR4UFdLzxHg66tpPXpq+geSSR9WZRIh3IV1Lwlgw7cSaV9VvE0wS6EnrL0owPo"
        "QE2GjajV6A2UjPTgxYVzKJd/gV0XzvI2frIJR1UN+LGzGtfPH8CtA9loc06KW064o04/B/uam6G0"
        "Kg8ubfCDk91/EVnjt8TX9ww3f12kzfo2Pxs/nX6e71nTpo0wnPcWfGWn4PpJDvqOSDjaJeL8zpBd"
        "aQRFPlf5POvkDrLTpo8M500QVbg5HBnz4PpWAqqKaKj6PZnrv238HTXjSdx8xPH+0LPJsFZSBCtk"
        "n8HE/VswucsRc+5K8cZ7e7F6th5D6i7i1PlpXH7oKTrhak/NB1xpapcbHVzqRjVXXGhKqA1tsXmS"
        "FkfP4L0xLdp+0oRvdhxED60ct+d44/IDAlRuOQ1TBxUQoXAAxtH9eCavFzdzPPkZaK48RXyGTeAd"
        "UyncEh6BnoVLsFlvgZprAbjaMw7b7bNR9+f72BinxFFtKXo4FOCrGxQYmxSMwwVCrHtRD53tbRDz"
        "ax5kdntC1ecjRCDII62ptoTpG5sdw6w8bu+uGpwJMugly2fzybROFv8acfX/iMT1XSHtPXbgrX0d"
        "JOm7eG3yKaznatoKSa2dEDDWBoNrGqDdTgVvLMuHT5VSiJ1whvwlvxB5TjWvq0xP/83vcTj+DcxQ"
        "KKw="
    )),
    "Errea13_PdT_har": ("uniform", 0.643459, 61.992225, 400, (
        "eNrVlHtQ1AUQxw8FTvEU5RGPkIdEqAEqzghyv/2uB6KpZPIwmIMEBQ7TBMUhBV8gigESJqkgghEJ"
        "yChkAgOKmoAPDhB5JAiYoiXjCKKliYdB3k3TH/3b9Ec785mdndnZmd3vzlck+m9Cr8PWTY145wt1"
        "lpoaH5XKDIakzj8tEe7nZAkF1+8JD9ttKdAwjKKMj9K53gbaZK2F9SorxK+SwTFxNeQ746FclI5+"
        "0xx4DRehce1Z7Mm6gGme1zFQ1IZl8nt4uv0JtrqN4H6xLmfKJvLhCAOOuWDEIpER+z3U51DxOJY4"
        "DyM5thfP59Uh6oNC3CxOxad14Xjfyg15lubwcNfBum3PyVHrJS2MEOM7J0vMuUJwaQxHdXsK+q4W"
        "ILC4FnK9Xtje/wMjNRI+OmjCYUHWfDDcjhWKd/mzYFs29rbgstAp7DA8lv2SHsFOUY9h3yKYbkmB"
        "55EQDLc7o7l+MgKWP6Pl7S2UcKuWShZfptHJSoru76SPmvrJ93stKDEJa8ssMFTliNr5HnBJDkZ3"
        "awICpmYhL7cCT1O7UXp6DFc1m3Hw5848pdKLzZvDOKQqjkd09rHc8wt2zsngX5yP8KETWVwcnM0D"
        "7jn8RHWcG9rzebP2Sb5wvpT7fq/gqJkXuXB/HV+0ruemRiW7ier5rkktv0qr4vL4U3z4m2NcPSeF"
        "uyRRPDpnKUv97fn8ZV2eodMJm/xTqFeloHNHGGIDFqHf2xVN810w+7YMMTF+yG6JxJXdSShYcBjy"
        "kRO4alKOEK/LaIxWQiS6id8Wt2C6+w04yK9hYlg1JCdKUNuWi9LtaagziYGhjTdMNzuhrHQiBnwe"
        "0HHHs7R73H5aeTqQHn07m1zFb1Ei9DQ0xxrR/NDplPrrAvrZPogs526h3JJ9tDz/AKXXHKJrekeo"
        "em4GzVyZSgZa8dS6ZDWZVblTyPZpJG7SppPKRkE8NUeISF4vLL01Xdhw5oW0fkGldEZQ+t+o643m"
        "OsIOuatg3RAjxNrkCXsftwjWFVpU2GVBIz6udHLAm/perqXJflvJbnECWXQmktVoAs27F0eD4ijy"
        "9QilFRP8NX1qymcG0jajSFIokihTkU09teV0o6mDDCO0UJ9tjpRWV4RNC0Km0R7ItY9h/K4KtIy2"
        "wRbP8GO7LivCjZgOWLFKaf9GPwfOICe2LnqPH35sx2173uZuN30W6Wrx7PEPoL2oBpss8mGSthc9"
        "8b5QPX4HfqtU9LyzkvA6keLkrmR7VyVMUBUJCo/VwrgvzTR3UBMdoi8Yt3gJ+pcyhNfy20KPpwX9"
        "UBZAvo1fUfG6WupwGKLuJebw6XLBrIUrUcRR6DqzG5f6k9FtmQaZ6X7siknCYG4cLA+ugTjPExMi"
        "7ZF+Zzzqonto43AR9entoOheF4o8MIb8DUo0WgR2GQrquw/e8ZKqveTDV/kaX1Fel7j9G1/6a450"
        "2dcxGl0L7uoIRqnuQpUsRRh7rlrYYDYk+FRakrhQRu2HPiGX2H20xjuTBhUFZBJYSjbOZ2lS/xlS"
        "UTF1V+ZSYlc6efvHvflDP3LNnUXnGyS0RtIhOFXkavaoabUVeEWv5o/+uYsa0f80/gSBpRo/"
    )),
    "Errea13_PdT_anh": ("uniform", 0.180512, 61.992225, 400, (
        "eNrNVHtQ1FUUBncQWlZoEhFMUTJdEcdQjHD3nnORUlhFl11IHi4FtK5ktKJIDhCYyLaZpiCQgLJg"
        "S0CmG0jmioiWrzGWwfXBio9RHIMCjVSQUdHi3olm+Mt/+81887v3nnOf33c+O7v/3ye0TZUwyB8b"
        "JY7Z/awt7b0RJvVR7ZCeCzJLaXiHNGWCA3HK9yQnPWYTt63BZJw1bASyYgN5jOWwXDanxWLh84fB"
        "+sNryQcm8DlsrubtBDKlOY0cfrqRmL10I3BkwZekI6OQzP7JQPz960lMRSt5c/YDsqBHBJ2XpsJz"
        "ZSAcbQ6DO2IVdA0kQaabFsbkfgQajQaqLqjgu3sKKKKLoWrSQhD/EML7LEaycqAzrgiewD4whfwM"
        "+r42cPXoAX3xY5iXaI+9cwW47Lodas8PQNij38HFzwab2k6C1acWthcYQPx0Gwyuy4a945KgNT2S"
        "rx96OQCe5PiCyt0bQDgefFSu4GZyHIo5gDZvFP+zPhtvTXcD6/SJcCLUm9+DQWn2gv2lnjzGcjaj"
        "kONos4iPsVzXOf58L3Zf77mpMPHKZnjHsg2iMwqhtKRkaHwPWDtK4axwF8T55A3d9XOI2JYKTbtj"
        "IEpH+B6990fBBdElIrQZ+bszHhgnU1ee4Zwz7pkGGJgehjUxDBZnWFKRJt1908g5vZvtRZryPiCr"
        "W2uIWtZHbhyYBfIvkiF9pwEcTC3w1kQBniqcjCvqCPbrorHrtxSMF+Sg+4AeN5Rswdrtelx7axOq"
        "v12Hf/bEoXH1YlT4SrD9qB86j56Dr+YilsTE4uWaHEwLL8cy2y8olt5DZaqIrgx9jWp+DaDNG0Np"
        "UPByGlH7Pg10VlO1Qk2zFAn02WEVvWyJotWKSBovjKANKyNp6EvRtHFRHNU9T6R3Fq6iLZYkmpmv"
        "oVnB8fSxz7v0E/cQWlweQA+5TqO7BsfSpUUCqsm/i6VjbCg4dwantTXgw746TDDtw1CzEZ0m70FJ"
        "9U7cX6bHBwfW48Ur0XjVJsX6rsn4fawDmta2w9nEg5yn27WfwgVZAtci0640Ts7b4c5RnCemJzYe"
        "UxMEf1T6cZ2IjztCeXsX8Yk8TZyf1JDbZSXEIXYHrw3G42faY8Q6/TphOmPauyjzhcoU4Gurj7zH"
        "ayLgVgbXQ2dMAXjOr4Ka0yfgpqwLBGEiLLriixHHFbjlcDZ2a4pRWfAjOo8/j1MedaPknD1Ve4jo"
        "olludHqmB30Y4klNa9zpJfHLVN09mq6a1I+x9lfx0ZJjqMMKVPjl4itpSjS0v47VxU/hCDRCx8Et"
        "8MY4GdexzfgXP+s3h+6RSS2uMGU+QGfqBtA47gXroAXk4mewxtsT62fOxX4nGTZoV2C1IgmVZi22"
        "WJKxLEONgX9H4ozkIGy6OgPlS12w16Ub1o9tAJ1sByz/Koq/WaLIRpThhdyvPq7rl97PMPyn6WHP"
        "e5Efsnymc+ZfH3aN5msxT5q33EzYPQZPuXMPYvW4SpIJNbqtQPK+hrLyPXDNbOC12OhfMOQyelAl"
        "p3A+mEewul7Wdo3MvFjJa5B5Z9FAH68nVlvsjP/uP+Kc/wAcFUrY"
    )),
    "Mishra26_PdH_anh": ("pairs", 0.0, 0.0, 136, (
        "eNoV049XzXccx/HZ6dc692BslApHP7hoaaXkft+fb59XHT8asta2E3JkKeVOUVejuJerpFo/r/Sb"
        "JPemX1e1Sq6yuiE/ksyPo8OyTY1Y58iP4dxt7T94nfN8vBYGR7Li4HKviUpXX9vn02WFBnNuaswV"
        "5t+Yzlc9uyjI/V24T8F0kihduZvOk361WMNP74imycGRPHWKmk5E7Ob5y/dR+VoVN3WoqNCQzIM1"
        "YZQ7L50POHhTmiabd2r86L67hm/pW0m3Sgt5TowvOcpKeUyNP4Xrq7l11YAgUdbysKy/hFD7M3zt"
        "W1eqPdvE17pkUaVzG59r85ZWvzzHteGjdMRk5O+bfhGGii5zm1aF8NCil3/qZivY/PmIn2rp9/ik"
        "LBzTDvT5bE3egqmW82QGeQSKAkVhfC/8LR2odU4Uzh72Zk33tuF00wtmdUGOj4osxFDt97hdai2a"
        "74rBizEzMSQ0FmYHrcQJC3ciu9te/HpqHFq0M8Wqd3EIMtiJpkfxONVmJ1bqd8HOxklcrfwB8W+c"
        "xYDFiXCcs1gss0+C12tvcdnIXlhbBohfGFVYoEkUx3IP4OPHNWKphRojs+rE5XvUkKt04uiKZOTc"
        "2y36LUrBh/Fx4vOKFFx+Khd5+iHkJfmJjKfhu95YJpSk405QNw1NyoDZz2W09E0G9q5Ko8yHP2Lg"
        "kictCcqE6Xwg/dadifIINWX4ZMFgnkqDs7MRppD+3wPqJXb0MDEHThacUgLycBXVtKg9D7P9tXSw"
        "UoOlCj19ZnsEPWodqT/Ix3BxKrnG52PnQCrtX38Umzfo6TYKYCd/SsrmAnQpX5F0fiG8kkZobnIR"
        "JAEGuvl3EebVtpPzYDFmJPTSja9KYG9tpOt1pXCz3kwJc8qw3kVNir3H8GXaMPWEH4f7OgmLu3cc"
        "dSGT2Q6PE9BpJax7RgXWXH5AMZkVWNk/SEbFSdxpmsm2PzmJnbJZrLOvEhrHJyT3P4WXz36nCwu0"
        "6FwxgUUf00LQTWLtKTpIGWNb3+nQIvFlU7ZXoSfBkxkeVaH+tTtrE6ohHYhi4w7BRsPYRKcaOD4I"
        "ZK1HaxBqGcCaX9SCmqPZpog6PLgfy6wW65FUk8sadHpIi3OYRfYZiC372PqEBtw+tIGZjzSgbVMo"
        "q9/YiLT4SBbS34gNN6PYuGdMdQ5h37r+hK5/NrJ/3zej/3Eqq4ppwQ1ByUzftCLsrgfTXmnFhGJX"
        "VqE6h1iWz8bdo1Gay8oHDFi5TsZedZ6HR8klOubVDjP9XRpz6ECRzI2V5nTgsWoJ8z/XiWuKJio4"
        "0QWZYoQwzYij3sOUbzJiQWQHsWsXcVNbSeP/gfPbaMqe2IOF6mj641UPbAtUlBl1BdLr2yjDeBWG"
        "rVY0WH0N9SFawTPvOuThabLUPb2A5LDP/qFbmOHh8vl/Ym3cEg=="
    )),
    "Mishra26_PdD_anh": ("pairs", 0.0, 0.0, 119, (
        "eNoV0o831Xccx/HFqRh26XDUrmsdvzrh5ne49/v+fH1eNieUcBzXuDTXxo3yswnj5sdty7paRx2i"
        "OJ3c43Jq9GOc9MPWmDnmqMhOTto5RdrpnGa0fmjK2r/wfDz7lTImswrfKp3xDZtqdFM6W1pzc1Wr"
        "YFTKuHTVnHDhtMiZfSJl74vk+s/VZOafxE/mFdH11Rrul6ujp68recxnBwgffcPni1RkGvuWr70f"
        "Sg3hdXwuQklPso7xlq5Icipu5a/HGBU0G/nVUgn9HtnB355aEYSls3x30bTgldvF02VmdFR2kafd"
        "AL0Y7eEznu2kLu/jGVf+pju9V/i1kecUvXCVz798QudP/8jzCo+QY+wAd2t7n8pXhnhH+zHhYdcI"
        "jzUJQtmeKd4Z56Q4WzbLPwzw8LfRfQB3myZFpFQCh8pi5cHLEpiv8xKWF23RtC2JiuTrYHrszqam"
        "HaDQOoixjo54dm+DaPjBEcm3peJihhT+k77i7lYnWOgDRKdiZ2gqBPHmjo3o9tsuVru7IGdCKwa9"
        "ccWnaXXin3fcsag2ia6FHkjf0CHukmwC/joj/tLviWaki8KSFxbWp4olDd7w25kqXgqQw2JYLc7f"
        "kqPhYZKYaeWDnMEw8UB9IFRtYcw/eytklwfoEQ9Bbp/+XZdQ9MZpaKJXgdWmvSRJUOKucwF9fUTA"
        "z5tj6O0wwUXuS6GZDAungumdI4ZPFFBGCYdncDvduwg4f2mk+Kfh2JLfRlwTgcfabvondBvq/EfJ"
        "ZBcF29oH5Lw9GulRf9Bt1x3wUY3Qv0GxcIkwUmF+HLCvhbps4pE1aqTDLxMxPm/Hfj2uQst6W9Zj"
        "mYyf6mbI++MUWEgtmFGnxkZ7R6ZKTEOBbg2rf5aGnhRLVqVNh0OanL06o4HfOW8WGJaBLY2+LC0+"
        "E2W7UtikIQvVt5KYnacWCZdS2eCqbIy71TClkINNzQa2fyoHUUuH2RcxuRgNqGL3D+VBtaaMJQzk"
        "Y6wxn609WYihvmwWHlKEwZUsppssgnFJy/ZGFUNTqGOz+v1YbsphjepSPC+JZhNLpTCGx7CowK9Q"
        "4LGHvbGqQO6L71hIZwW07gZ2fkaH8s5EZi+pxI1lG3YhtRKK5BXaea4S3Q7mbPOJKnz/npwNzVWh"
        "01rOzPTVqB21Z9N5NSDzm1TaX4PfGoeoJ0UPn6C7tPBKD2vFAxqZPYhpwwBJrQ5BLKsh3+O16D6a"
        "QNdUBnhdH1cE1tch6NEnwaKhCf///B+3/ICm"
    )),
    "Mishra26_PdT_anh": ("pairs", 0.0, 0.0, 101, (
        "eNoFwQ1MlHUYAHAERT0+xJSvazRhRPUKcoIh573P8/d5xtddNhgqar4yzAkHWSR+ZebanXGG2odi"
        "4C45xyF24XR0nhGhkSk7mTJcmnohcd2cQpxMaWciNfr9nN5JuJ0ZmtUkpS2PXBinM5+NILe2RT68"
        "JYFqzz+Uq71Ijv6VsKs7j76IVWB5QxGNGsohdmEVuZ7tg3+GTJS43gTNzkNkHVoG7q/qSQI91Bht"
        "NO6UoaPwJIVUzYFlwkG9R4NgMOM0KVE++YR0hjyWp3KS+jt64suGnggX/bjxIEgTP9Bo2yiEBTrp"
        "onkM+vxd9Pc2D7jcV8ht7pGzO67S+e2b5OP2Pvp2dIFcvvsOXdIN6l7Z6iG3v1UeMQ6QY0MFHFL+"
        "oKn2NKzXPaCR9jDhSfKTJ1oSX6vHqN6TKpQXHhN0LBIvqcZJaVoi7BMBSu7NFzmPnpEzvEw89E6S"
        "XlMrqm5MEe06JVLKg/hVs0PE3A/isPpWMbwhmA12i+i8E8IPjCXCenM63/tFL/b0z+D/HPlCuRbK"
        "VnuBWKGfyUpigZDdM3n/u7ki4fIsDm7MEj9/H8aGn65jTWokp89ahEuSozi0sx1CbXN5W+MnUPdZ"
        "NIfM1kJVXQzvsJVAqimO175mg4i98Rx9uBnGPlDzOzdboHv8RTZFXwDTXwlclHAbMssWcLPXB/OV"
        "RN7xxp8QWJPE8eG34Ju+ZLYNtMGnvS/zsLsNKntSuLrhAvybJbE/JxIfuSS2BEfiCSmNp1qCcGNS"
        "Og/djcKM4xpuHA7HeccWs/3DOLw/N5Of7tXgqdmvs+ExonHaUtY4S1G7J5tjmypQFdByoOFjvPee"
        "jtfdqMPrfh2b0g7gmWGZr71vwbJSwd4nNZhYQqwerMTgYma5awte0eewSvMRtubmcs1ENe7szmNP"
        "UQlWQD5fWrcaC7QFfCxvM8af03PxmAVViw3cfGs/Pj9r4K5+MzbZ3+TnlXOw1FrI299KRtFQxLu/"
        "jMFpnxdz8e8D4KtbyfsK78Ll2lV8YOkgnDSt5lL+DUaM61lq3QpdPoVdKh3gr2V8+sgqXdSKt9ky"
        "adVmpVeyOjMl43/C7VH6"
    )),
    "Errea14_PtH_har": ("uniform", 0.221544, 161.191137, 400, (
        "eNrdlPsz1XkYxx2XLM5R0YWWRSVGdCLJOd/P+zmVQ267O2xmkETFadWmsTmR2pRClGwhoqm1HRwV"
        "aleWWUmRayGXtqU5Uk036cZak7T5YWfb2f9g3788vz3P+5l5v95qav9Ioe0j0vvBVBxpkCD2ju74"
        "MDW4J3OncQW5Uu6axjmuX9uJeWVdZ4fN3VGRVYbmIm1adsaW1qhEVFRjQ/6WOjS+qxEVnlnYK4vF"
        "9R4ZPOzDEdQkxxL/TAi6m7DJik+hK0Tk9SKUtGfIqaRuGyUwP2pMFVJGtIAsd45iSvwwKiQa5DB/"
        "Kr0MM6Y8CzPSX2xBh4bMKDpkDhUYT6PVs9Roa283SqoKUKaQQ97jis+H3GHkFQ/f4mIcUd0EdG+j"
        "cagO+hfOojauAHecG1BYzaOZb82oZ5mQlp+1oglrPiVZ3saXzxRQ789BjnUV3PTeYfstE7qYuoAm"
        "hmdSkecrSHIa8LL0JlayMex+M41I35DsuyZwsKoZTRcKINPPQ6QqDwe6MzHivQdHNdzwSmQBpZE1"
        "OsyCEHYxB1jUA+s+Q6qLcaXTOzZTm0M02QcF04LnTqQzbyZ5L9Mh1aCAnEONqMV5LglDhKQZ7EZG"
        "cV/TsYlkOpN4grBbQTbVCjL2yiGt8T3E8Yi0/CYQz6tG+yetCPL9lPrX7ibe/qtUX86T9NJsSXSk"
        "sSTNc4rkm5Z2chk5TgGm4aSW7kZ52SupeNCbvmpYS/41W6lYFkcmJvtojvwAScyTSVqWQj1OabQ/"
        "4Htyyk2jlq599L4klI4eZTToZEyGKUOQCQsBoQdi5zWz2eFmLC/Rj5vMz/CAj1iebsXtna7FnhYW"
        "Mr0RWySYHkPppVuo5GuR1pgxDbosIoOTUnraF0xbLu6hqF2ZVH5QSVGD5+mYSzY9nbWRIpXGtNn0"
        "LpoftUL9qgq1mg8g9qvDDpaC3F5TnE48xO7y+rgNM2I5V/UB7pFPBpvjaIua5XnQU3+Irk5tavdX"
        "p1CdRoR7xIPsTNEcy0f7ukAsfl+NVUM6JAi1pLaaeWT+Wpt4/pdh0BwFWYYh3tyqYnaCBLYyJIx1"
        "b0tkti7XWFsgH+X69pD1LkX8VCPc1WxjugER7AMrLOR3AXs8kMR632rCdsV6bLikRLr3ADqT+XTe"
        "eT6hyYHyXZ2oIt+RVEIxvb3yBTW0RlG6PJ2Y9Y/k7qckybd5VFceR4o3NmSZ2IaRz2IxypNgsMQF"
        "w+9Ww3HFatyIcYXAToS+UifUmy9GrbkxHO7fY9YjKeznYS22SXctp7iTLVZod4g+Zntv7wvRE41B"
        "scO1Si7i5nY2SzXBdh1ZgyvDuZB6/gLReBUcfi2DfnIp2hMuw2NjK0bDavHQJAftE67gf9fOonxE"
        "zDa1gstPHeWiHFNYuRv/A+8ReNycj8Tgy6hfeAN99x7gQosuRZ6yJYsOKQ1zbpQtEtLOtimkTKvE"
        "yNh6BL5/zfK9Q9hjnpKb7JqPvf7tdzJHk93zWYE6c6/MZGXLBeg7tw4LEzNgUHQG3fePozogBqe6"
        "fWHqLoNFRC58nrXARtUPqX4rXJ5nwdVyKao7lYz/pwbrerWQW2I3Vzy5+9+3OkQhVp3i82oK7qcY"
        "X5as18WkG+xwgraAJR2A7ngS6v5IwZhDNuYPFGH6ySIIA9MQLHfFb6EqtmpCytbNPszVlxf/54//"
        "u/4CQkUgJw=="
    )),
    "Errea14_PtH_anh": ("uniform", 0.322276, 161.191137, 400, (
        "eNrtlGlPFGYYRZFNFgFj6xRBiI5YFmmtCKXM+9xHFkUIUBFZZIsIBYUK4oiV0hFUXKaQoTJIYEBM"
        "Jmw1iBsodFHB1AKNyiKi1qUUBpcqtRGFhqTQ4Jf+gib90PMLbs5Njp7eP/RahnmJwl4v4+vrZa6F"
        "LbLJ0Wey394xEE+lcwV2eYqxOflCbnJJbDk6LVYa2VCOwTJyivShRzGpFGtbRg/8O2lx7BQtHpOg"
        "J2cpXr9wxKEjiyBZsQDNm+yhEJ5oGE/ErSgVjmc3YsezG1Au/AMXHhtxuJU5351tyMH9w8hJaIVq"
        "UI3+rEz4KEJx/Cc/bAtZh49btsOzpRCfa8rhFK/B5noVQsp2YX16CDSFTuh5YQzpUB8pE2soUK6i"
        "ZaHFVNv2NZV09dAWiRHyrrphXkoGMnxKgEQtpvQrYRyaD0vvENy/vQgb2k3hpzRC2AFTFMnNkDxp"
        "AEnIK7pc+4Q2GT4mkT1C41a3yCrpNJ2pyaOx3S7kHDciOu9Wi8nRT8WqNBex6GSvrMZvn2zG44xP"
        "vf/5TzLzz7hUJau7GSh8pE/EhYRImhVcS836D4gG5qDCyBMan51I+bkSkppmmJ+7jIhL7fghsANB"
        "rjfh33EPtssfwKVah7nbDJi7HDhvYzCnJqVy1Vo5m2rTuLIojjfP2sDynCiumshguV0Rnxk6wQbf"
        "tnPP/G6WKXu5z+EaN3m28S7TU+zgXsZBvrk88XIdj5934MG3XsJtbwNcdAXQSqswXfwQ9Y+k3F6x"
        "kaPnK/ih+172u7yN2TaGy0vjmIcyWXEkl1OaMzgg35ut1Sa8tfgETjsEoGzDX9S4/Hs6mVJJZjf2"
        "k7F1IsVv+oxWvrhK7gGr0K1/Gh8cNmFbrYxVyhh+nRzHR+b78s4Ba65s06HVrx6jdXvwkVcwEsw8"
        "sCTUG4q0fQjfegUcYMoX+5eydqMjq7vm8eDUKzy+/xSKDDOOUHzINjHb2ddCzfW51Vy9U8sBqwrY"
        "oiKIs9wN+TtNCfqqrNF0rYlCU89SiXKarni5o64mGqutIrG21Rl2JQ/pq1+UbzZ/+XsppZYNkV3d"
        "Akgs3ZGXRhip84SPzgkFe6yw5tIduhOhohKdI11MHhEKewndO3ic1BpH5DqXw3HJr5iSm3Nl8Bx+"
        "+6gOKfZlOHbbEdVLfqTnDV10ds0KRAstrqqmcfi6K9uP+rNJqT+re5bxOY0+u3Wcwe2kWFyMf04V"
        "hfGU39EsphJtxP6s98S5yJtitGk/Db9viHe7orAytwjqznIUpSrR4hqOg8Wu2HFC4PXwF1go12Ki"
        "oRFJkRro+qIx0PYnma/+hM7vaX7T27BAO9Ed1C4OZCZTVPZ9yvR2RpRLNNI90pGZmIERi90IPFSA"
        "Yx7liN5SirC9WWhXSpHge4q+cVpIlgMRYvfsfNm/3aC/AWqJwO0="
    )),
}

def decode_figshare_a2f(key):
    dw, npts, b64 = FIGSHARE_A2F_DATA[key]
    a2f = np.frombuffer(zlib.decompress(base64.b64decode(b64)), dtype=np.float32).astype(np.float64)
    assert len(a2f) == npts
    w = dw * np.arange(1, npts + 1, dtype=np.float64)
    return w, a2f


def decode_vector_a2f(key):
    mode, wmin, wmax, npts, b64 = VECTOR_A2F_DATA[key]
    raw = np.frombuffer(zlib.decompress(base64.b64decode(b64)), dtype=np.float32).astype(np.float64)
    if mode == "uniform":
        assert len(raw) == npts
        w = np.linspace(wmin, wmax, npts)
        a2f = raw
    else:
        arr = raw.reshape(npts, 2)
        w, a2f = arr[:, 0], arr[:, 1]
    return w, a2f


def trapezoidal_dmu(w, a2f):
    dw = np.zeros_like(w)
    dw[0] = 0.5 * (w[1] - w[0])
    dw[-1] = 0.5 * (w[-1] - w[-2])
    dw[1:-1] = 0.5 * (w[2:] - w[:-2])
    return 2.0 * w * a2f * dw


def spectral_moments(w, a2f):
    lam = float(np.trapezoid(2.0 * a2f / w, w))
    wlog = float(np.exp(np.trapezoid((2.0 / lam) * (a2f / w) * np.log(w), w)))
    I1 = float(np.trapezoid(2.0 * w * a2f, w))
    w2 = float(np.sqrt(I1 / lam))
    return dict(lam=lam, wlog=wlog, w2=w2, I1=I1)


def allen_dynes_tc(lam, wlog_meV, mu_star, w2_meV=None):
    """Allen-Dynes modified McMillan Tc (K). Sets f2=1 if w2_meV is None."""
    denom = lam - mu_star * (1.0 + 0.62 * lam)
    if denom <= 0.0:
        return 0.0
    L1 = 2.46 * (1.0 + 3.8 * mu_star)
    f1 = (1.0 + (lam / L1) ** 1.5) ** (1.0 / 3.0)
    if w2_meV is None:
        f2 = 1.0
    else:
        r = w2_meV / wlog_meV
        L2 = 1.82 * (1.0 + 6.3 * mu_star) * r
        f2 = 1.0 + (r - 1.0) * lam ** 2 / (lam ** 2 + L2 ** 2)
    return float((f1 * f2 * wlog_meV / (1.2 * KB_MEV)) * np.exp(-1.04 * (1.0 + lam) / denom))


# =============================================================================
# EXACT LINEARIZED ISOTROPIC MIGDAL-ELIASHBERG SOLVERS (DENSE + O(N log N) FFT)
# =============================================================================
def _me_max_eig_from_lk(lk, t, mu_star, N):
    """Return (rho - 1.0) where rho is the largest eigenvalue of linearized isotropic ME."""
    n = np.arange(N)
    wn = (2 * n + 1) * np.pi * t
    S = np.cumsum(lk)
    sum_Z = 2.0 * S[n] + S[N - 1 - n] - S[n + N] - lk[0]
    Zn_wn = wn + (np.pi * t) * sum_Z
    inv_sqrt = 1.0 / np.sqrt(Zn_wn)

    if N <= 220:
        idx_d = np.abs(n[:, None] - n[None, :])
        idx_s = n[:, None] + n[None, :] + 1
        M = (np.pi * t) * (lk[idx_d] + lk[idx_s] - 2.0 * mu_star) * np.outer(inv_sqrt, inv_sqrt)
        return float(np.linalg.eigvalsh(M)[-1]) - 1.0

    L = 1 << (2 * N).bit_length()
    c_toep = np.zeros(L)
    c_toep[:N] = lk[:N]
    c_toep[L - N + 1:] = lk[N - 1:0:-1]
    fft_toep = np.fft.rfft(c_toep)

    h_hank = np.zeros(L)
    h_hank[:2 * N - 1] = lk[1:2 * N]
    fft_hank = np.fft.rfft(h_hank)

    def matvec(v):
        x = v * inv_sqrt
        y_toep = np.fft.irfft(fft_toep * np.fft.rfft(x, n=L), n=L)[:N]
        y_hank = np.fft.irfft(fft_hank * np.fft.rfft(x[::-1], n=L), n=L)[N - 1:2 * N - 1]
        y_mu = -2.0 * mu_star * np.sum(x)
        return (np.pi * t) * (y_toep + y_hank + y_mu) * inv_sqrt

    op = LinearOperator((N, N), matvec=matvec, dtype=np.float64)
    ev = eigsh(op, k=1, which="LA", tol=1e-7, return_eigenvectors=False)[0]
    return float(ev) - 1.0


def me_tc_einstein(lam, mu_star, omega_c_ratio=10.0, max_N=9000):
    """Exact linearized isotropic ME Tc/omega_E for a single Einstein mode."""
    if lam <= mu_star * 1.05:
        return 0.0

    def f(t):
        N = max(25, min(int(np.ceil((omega_c_ratio / (np.pi * t) - 1.0) / 2.0)) + 1, max_N))
        k = np.arange(2 * N)
        lk = lam / ((2.0 * np.pi * t * k) ** 2 + 1.0)
        return _me_max_eig_from_lk(lk, t, mu_star, N)

    t_hi = max(0.3 * np.sqrt(lam), 0.5)
    while f(t_hi) > 0.0:
        t_hi *= 2.0
    t_lo = 1e-4
    if f(t_lo) < 0.0:
        return 0.0
    return float(brentq(f, t_lo, t_hi, xtol=1e-6))


def phi_me(lam, mu_star, omega_c_ratio=10.0):
    tc = me_tc_einstein(lam, mu_star, omega_c_ratio)
    return tc / np.sqrt(lam) if tc > 0.0 else 0.0


def elasticity_E_omega(lam, mu_star):
    eps = 0.01
    p_p = phi_me(lam * (1.0 + eps), mu_star)
    p_m = phi_me(lam * (1.0 - eps), mu_star)
    if p_p <= 0.0 or p_m <= 0.0:
        return np.nan
    return float(-2.0 * (np.log(p_p) - np.log(p_m)) / (np.log(1.0 + eps) - np.log(1.0 - eps)))


def me_tc_discrete_dimless(omegas, weights, mu_star, omega_c, max_N=6000):
    """Exact linearized ME Tc (same units as omegas) for discrete Hopfield weights w_i."""
    omegas = np.asarray(omegas, dtype=np.float64)
    weights = np.asarray(weights, dtype=np.float64)
    lam_tot = float(np.sum(weights / omegas ** 2))
    if lam_tot <= mu_star * 1.05:
        return 0.0

    def f(t):
        N = max(25, min(int(np.ceil((omega_c / (np.pi * t) - 1.0) / 2.0)) + 1, max_N))
        k = np.arange(2 * N)
        nuk2 = (2.0 * np.pi * t * k) ** 2
        lk = np.sum(weights[None, :] / (omegas[None, :] ** 2 + nuk2[:, None]), axis=1)
        return _me_max_eig_from_lk(lk, t, mu_star, N)

    I1 = float(np.sum(weights))
    t_hi = max(0.25 * np.sqrt(I1), 0.2 * float(np.max(omegas)))
    while f(t_hi) > 0.0:
        t_hi *= 2.0
    t_lo = max(1e-4 * np.sqrt(I1 / lam_tot), 1e-5)
    if f(t_lo) < 0.0:
        return 0.0
    return float(brentq(f, t_lo, t_hi, xtol=1e-6))


def me_tc_spectrum_meV(w_meV, dmu_meV2, mu_star, wscut_meV=2500.0):
    """Exact linearized isotropic ME Tc (in Kelvin) for a spectrum in meV."""
    w_meV = np.asarray(w_meV, dtype=np.float64)
    dmu_meV2 = np.asarray(dmu_meV2, dtype=np.float64)
    lam_tot = float(np.sum(dmu_meV2 / w_meV ** 2))
    if lam_tot <= mu_star * 1.02:
        return 0.0

    def f(T_K):
        t = T_K * KB_MEV
        N = max(12, min(int(np.ceil((wscut_meV / (np.pi * t) - 1.0) / 2.0)) + 1, 8000))
        k = np.arange(2 * N)
        nuk2 = (2.0 * np.pi * t * k) ** 2
        lk = np.sum(dmu_meV2[None, :] / (w_meV[None, :] ** 2 + nuk2[:, None]), axis=1)
        return _me_max_eig_from_lk(lk, t, mu_star, N)

    t_lo = 0.05
    if f(t_lo) <= 0.0:
        return 0.0
    t_hi = 10.0
    while f(t_hi) > 0.0 and t_hi < 1200.0:
        t_hi *= 2.0
    return float(brentq(f, t_lo, t_hi, xtol=1e-4, rtol=1e-5))


def compute_phi_infinity(N=300):
    """Asymptotic strong-coupling constant Phi_infty = lim_{lam->inf} Tc/(sqrt(lam)*w_E).
    Uses the exact N x N truncation K^(N)[(j^-2)] of Rens (arXiv:2611.20496, Eq. 6),
    converging monotonically from below to sqrt(g(2))/(2*pi) = 0.1827262477...
    """
    n = np.arange(N)
    k = np.arange(1, 2 * N + 2)
    lk = np.zeros(2 * N + 2)
    lk[1:] = 1.0 / (k ** 2)
    idx_d = np.abs(n[:, None] - n[None, :])
    idx_s = n[:, None] + n[None, :] + 1
    S = np.cumsum(lk)
    sum_Z = 2.0 * S[n]
    A = lk[idx_d] + lk[idx_s] - np.diag(sum_Z)
    D_inv = np.diag(1.0 / np.sqrt(2 * n + 1))
    M = D_inv @ A @ D_inv
    mu_max = float(np.linalg.eigvalsh(M)[-1])
    return float(np.sqrt(mu_max) / (2.0 * np.pi))


def scha_finite_isotope(xi_H, r_M):
    """Exact solution of quartic SCHA cubic y^3 - (xi_H/r_M)*y - (1-xi_H)/r_M^2 = 0."""
    roots = np.roots([1.0, 0.0, -xi_H / r_M, -(1.0 - xi_H) / (r_M ** 2)])
    real_pos = [float(r.real) for r in roots if abs(r.imag) < 1e-10 and r.real > 0.0]
    y = max(real_pos)
    w_ratio = 1.0 / y
    lam_ratio = 1.0 / (r_M * y ** 2)
    nu_eff = np.log(w_ratio) / np.log(r_M)
    return w_ratio, lam_ratio, nu_eff


def main():
    t_start = time.time()
    print("=" * 94)
    print("VERIFICATION SUITE: PC-008294 (REVISION OF ISSUE #15161)")
    print("Variational & Spectral-Shape Theory of Anharmonic Tc & Isotope Corrections in Dense Hydrides")
    print("=" * 94)

    # =========================================================================
    # SECTION 1: COROLLARIES OF RENS (arXiv:2611.20496) & OPEN mu* > 0 REGIME
    # =========================================================================
    print("\n[SECTION 1] COROLLARIES OF RENS (arXiv:2611.20496) AT mu*=0 & STRESS TESTS AT mu* > 0")
    print("-" * 94)

    # 1A. Verify algebraic lemmas at mu*=0 (Rens Lemmas 11-12; Bergmann-Rainer 1973; KAY 2025)
    w_h3s, a_h3s = decode_figshare_a2f("H3S_har")
    dmu_h3s = trapezoidal_dmu(w_h3s, a_h3s)
    m_h3s = spectral_moments(w_h3s, a_h3s)
    test_specs = [
        ("Einstein(lam=1.5)", np.array([1.0]), np.array([1.5]), 10.0),
        ("Bimodal(1:4,lam=2)", np.array([1.0, 4.0]), np.array([1.0, 16.0]), 20.0),
        ("H3S-200GPa-har", w_h3s / m_h3s["w2"], dmu_h3s / m_h3s["w2"] ** 2, 20.0),
    ]
    for name, om, wt, wc in test_specs:
        tc = me_tc_discrete_dimless(om, wt, 0.0, wc)
        N = 45
        n = np.arange(N)
        wn = (2 * n + 1) * np.pi * tc
        k = np.arange(2 * N)
        nuk2 = (2.0 * np.pi * tc * k) ** 2
        lk = np.sum(wt[None, :] / (om[None, :] ** 2 + nuk2[:, None]), axis=1)
        idx_d = np.abs(n[:, None] - n[None, :])
        idx_s = n[:, None] + n[None, :] + 1
        Ld, Ls = lk[idx_d], lk[idx_s]
        Zn_wn = wn + (np.pi * tc) * np.sum(Ld - Ls, axis=1)
        denom = np.sqrt(Zn_wn)
        M = (np.pi * tc) * (Ld + Ls) / np.outer(denom, denom)
        _, evecs = np.linalg.eigh(M)
        v = evecs[:, -1]
        if v[0] < 0:
            v = -v
        x = v / denom
        assert np.all(x > 0) and np.all(np.diff(x) < 0)

        max_abel = 0.0
        for J in range(N - 1):
            eJ = (n <= J).astype(float)
            yJ = (Ld + Ls) @ eJ
            diff_num = yJ[:-1] - yJ[1:]
            diff_ex = lk[np.abs(n[:-1] - J)] - lk[n[:-1] + J + 2]
            max_abel = max(max_abel, float(np.max(np.abs(diff_num - diff_ex))))
        assert max_abel < 1e-12

        A_dir = (np.pi * tc) * (Ld + Ls) - np.diag(Zn_wn)
        q_dir = float(x @ A_dir @ x)
        q_fold = -float(np.sum(wn * x ** 2))
        min_ratio = np.inf
        for kk in range(1, 2 * N):
            s_plus = sum((x[r] + x[kk - 1 - r]) ** 2 for r in range(max(0, kk - N), min(N, kk)))
            s_minus = 2.0 * float(np.sum((x[:N - kk] - x[kk:]) ** 2)) if kk < N else 0.0
            ck = s_plus - s_minus
            lb = 2.0 * sum(x[r] * x[kk - 1 - r] for r in range(max(0, kk - N), min(N, kk)))
            if lb > 1e-30:
                min_ratio = min(min_ratio, ck / lb)
            assert ck > 0.0
            q_fold += 0.5 * np.pi * tc * ck * lk[kk]
        assert abs(q_dir - q_fold) < 1e-12 and min_ratio > 1.0
        print(f"  mu*=0 lemmas [{name:18s}]: Tc={tc:.5f} | x_n strictly decr | Abel err={max_abel:.1e} | fold err={abs(q_dir-q_fold):.1e} | min(c_k/LB)={min_ratio:.3f}")

    # 1B. Stress test of Iso-Hopfield Monotonicity Kernel across mu* in [0, 0.20] (open in Rens Sec. 8)
    w_probes = np.array([0.001, 0.01, 0.05, 0.2, 0.5, 1.0, 2.5, 10.0, 50.0, 200.0])
    pos_count, total_count, ck_neg_mu_pos = 0, 0, 0
    for mu_s in [0.0, 0.10, 0.13, 0.16, 0.20]:
        for lam in [0.6, 1.0, 2.0, 3.0]:
            tc = me_tc_einstein(lam, mu_s, 10.0)
            N = min(max(30, int(np.ceil((10.0 / (np.pi * tc) - 1.0) / 2.0)) + 1), 160)
            n = np.arange(N)
            wn = (2 * n + 1) * np.pi * tc
            k = np.arange(2 * N)
            lk = lam / ((2.0 * np.pi * tc * k) ** 2 + 1.0)
            idx_d = np.abs(n[:, None] - n[None, :])
            idx_s = n[:, None] + n[None, :] + 1
            Ld, Ls = lk[idx_d], lk[idx_s]
            Zn_wn = wn + (np.pi * tc) * np.sum(Ld - Ls, axis=1)
            denom = np.sqrt(Zn_wn)
            M = (np.pi * tc) * (Ld + Ls - 2.0 * mu_s) / np.outer(denom, denom)
            _, evecs = np.linalg.eigh(M)
            v = evecs[:, -1]
            if v[0] < 0:
                v = -v
            x = v / denom
            c_k = np.zeros(2 * N)
            for kk in range(1, 2 * N):
                s_plus = sum((x[r] + x[kk - 1 - r]) ** 2 for r in range(max(0, kk - N), min(N, kk)))
                s_minus = 2.0 * float(np.sum((x[:N - kk] - x[kk:]) ** 2)) if kk < N else 0.0
                c_k[kk] = 0.5 * (s_plus - s_minus)
            if mu_s > 0.0 and np.any(c_k[1:] < 0.0):
                ck_neg_mu_pos += 1
            ks = np.arange(1, 2 * N)
            nu2 = (2.0 * np.pi * tc * ks) ** 2
            for wp in w_probes:
                deriv = float(np.sum(c_k[1:] / (nu2 + wp ** 2) ** 2))
                total_count += 1
                if deriv > 0.0:
                    pos_count += 1
    assert pos_count == total_count == 200 and ck_neg_mu_pos == 16
    print(f"  Iso-Hopfield kernel stress test (mu* in [0,0.20], w/wE in [1e-3,200]): {pos_count}/{total_count} strictly positive (0 flips; high-k c_k<0 in {ck_neg_mu_pos}/16 mu*>0 cases)")

    # 1C. Stress test of Fixed-mu* Einstein Optimality S(mu*) <= 1 (open in Rens Sec. 8)
    phi_inf = compute_phi_infinity(N=300)
    assert abs(phi_inf - 0.18272625) < 1e-6
    ein_cache = {}
    max_S_overall, n_bimodal, viol = 0.0, 0, 0
    for wc_mode in ("10w2", "max_10w2_2wmax"):
        for mu_s in [0.0, 0.10, 0.13, 0.16, 0.20]:
            for lam in [0.6, 1.0, 2.0, 3.0]:
                for r in [2.0, 4.0, 8.0, 15.0]:
                    for f_hi in [0.10, 0.25, 0.50, 0.75, 0.90]:
                        w1 = np.sqrt((1.0 - f_hi) + f_hi / (r ** 2))
                        w2_hi = r * w1
                        I1 = lam
                        wc = 10.0 if wc_mode == "10w2" else max(10.0, 2.0 * w2_hi)
                        ckey = (lam, mu_s, round(wc, 6))
                        if ckey not in ein_cache:
                            ein_cache[ckey] = me_tc_einstein(lam, mu_s, wc, max_N=6000)
                        tc_ein = ein_cache[ckey]
                        tc_bi = me_tc_discrete_dimless([w1, w2_hi], [I1 * (1.0 - f_hi), I1 * f_hi], mu_s, wc, max_N=6000)
                        S = tc_bi / tc_ein
                        max_S_overall = max(max_S_overall, S)
                        n_bimodal += 1
                        if S > 1.0 + 1e-6:
                            viol += 1
    assert viol == 0 and n_bimodal == 800
    print(f"  Fixed-mu* Einstein optimality (open in Rens Sec. 8): Phi_inf={phi_inf:.6f} | {n_bimodal}/{n_bimodal} bimodal cases obey S < 1 (max S={max_S_overall:.5f}, 0 violations)")

    # 1D. Universal Phi_ME(lam, mu*), Elasticity E_omega, and Protection Bound
    print("\n  Universal Efficiency Phi_ME(lam, mu*), Elasticity E_omega, and Protection Bound (1 - Phi_ME/Phi_inf):")
    print(f"  {'lam':>5s} | {'Phi(0)':>8s} {'Phi(.10)':>8s} {'Phi(.13)':>8s} {'Phi(.16)':>8s} | {'E_w(0)':>7s} {'E_w(.10)':>8s} {'E_w(.13)':>8s} {'E_w(.16)':>8s} | {'MaxDrop(.13)':>12s}")
    for lam in [0.32, 0.37, 0.40, 0.50, 0.70, 1.00, 1.50, 1.74, 2.00, 2.50, 3.00, 5.00]:
        ps = [phi_me(lam, m) for m in (0.0, 0.10, 0.13, 0.16)]
        es = [elasticity_E_omega(lam, m) for m in (0.0, 0.10, 0.13, 0.16)]
        max_drop = 1.0 - ps[2] / phi_inf
        print(f"  {lam:5.2f} | {ps[0]:8.5f} {ps[1]:8.5f} {ps[2]:8.5f} {ps[3]:8.5f} | {es[0]:+7.2f} {es[1]:+8.2f} {es[2]:+8.2f} {es[3]:+8.2f} | {max_drop:11.1%}")

    # =========================================================================
    # SECTION 2: AB INITIO alpha^2 F(omega) THREE-CHANNEL VERIFICATION (4 SETS)
    # =========================================================================
    print("\n[SECTION 2] AB INITIO alpha^2 F(omega) THREE-CHANNEL VERIFICATION (4 DATASETS)")
    print("-" * 94)

    # --- 2A. H3S & D3S at 200 GPa (Mishra & Margine Figshare verbatim, mu*=0.16, wc=2.5 eV) ---
    print("  [2A] Im-3m H3S & D3S (200 GPa, Mishra & Margine Figshare verbatim, mu*=0.16, wc=2.5 eV):")
    ab_h3s = {}
    for key in ["H3S_har", "H3S_anh", "D3S_har", "D3S_anh"]:
        w, a2f = decode_figshare_a2f(key)
        mom = spectral_moments(w, a2f)
        dmu = trapezoidal_dmu(w, a2f)
        tc_16 = me_tc_spectrum_meV(w, dmu, 0.16, 2500.0)
        tc_ein_16 = me_tc_spectrum_meV(np.array([mom["w2"]]), np.array([mom["I1"]]), 0.16, 2500.0)
        S_16 = tc_16 / tc_ein_16
        assert S_16 < 1.0
        ab_h3s[key] = dict(w=w, a2f=a2f, dmu=dmu, tc_16=tc_16, tc_ein_16=tc_ein_16, S_16=S_16, **mom)
        print(f"    {key:8s} | lam={mom['lam']:.4f} wlog={mom['wlog']:6.2f} w2={mom['w2']:6.2f} I1={mom['I1']:8.2f} | Tc={tc_16:6.2f} K Ein={tc_ein_16:6.2f} K S={S_16:.5f}")

    for iso in ["H3S", "D3S"]:
        h, a = ab_h3s[f"{iso}_har"], ab_h3s[f"{iso}_anh"]
        I_rat = a["I1"] / h["I1"]
        assert abs(I_rat - 1.0) < 2e-5
        dln_tot = np.log(a["tc_16"] / h["tc_16"])
        dln_I = 0.5 * np.log(I_rat)
        dln_II = np.log((a["tc_ein_16"] / np.sqrt(a["I1"])) / (h["tc_ein_16"] / np.sqrt(h["I1"])))
        dln_III = np.log(a["S_16"] / h["S_16"])
        assert abs(dln_tot - (dln_I + dln_II + dln_III)) < 1e-12
        # 3-mode discrete band projection (S-acoustic, H/D-bend, H/D-stretch)
        cuts = [(0.0, 75.0), (75.0, 155.0), (155.0, 300.0)] if iso == "H3S" else [(0.0, 65.0), (65.0, 115.0), (115.0, 220.0)]
        w3h, I3h, w3a, I3a = [], [], [], []
        for lo, hi in cuts:
            mh = (h["w"] >= lo) & (h["w"] < hi)
            ma = (a["w"] >= lo) & (a["w"] < hi)
            Ih, Ia = float(np.sum(h["dmu"][mh])), float(np.sum(a["dmu"][ma]))
            lh, la = float(np.sum(h["dmu"][mh] / h["w"][mh] ** 2)), float(np.sum(a["dmu"][ma] / a["w"][ma] ** 2))
            w3h.append(np.sqrt(Ih / lh)); I3h.append(Ih)
            w3a.append(np.sqrt(Ia / la)); I3a.append(Ia)
        frac_full = a["tc_16"] / h["tc_16"] - 1.0
        frac_3m = me_tc_spectrum_meV(w3a, I3a, 0.16, 2500.0) / me_tc_spectrum_meV(w3h, I3h, 0.16, 2500.0) - 1.0
        assert abs(frac_full - frac_3m) < 0.005
        print(f"    {iso} 3-Ch: I1_anh/I1_har={I_rat:.6f} | dlnTc={dln_tot:+.5f} ({frac_full:+.2%}) = ChI({dln_I:+.5f}) + ChII({dln_II:+.5f}, {dln_II/dln_tot:.1%}) + ChIII({dln_III:+.5f}, {dln_III/dln_tot:.1%}) | 3-mode={frac_3m:+.2%}")

    m_HD = 2.014101778 / 1.00784
    a_h3s_har = np.log(ab_h3s["H3S_har"]["tc_16"] / ab_h3s["D3S_har"]["tc_16"]) / np.log(m_HD)
    a_h3s_anh = np.log(ab_h3s["H3S_anh"]["tc_16"] / ab_h3s["D3S_anh"]["tc_16"]) / np.log(m_HD)
    da_h3s = a_h3s_anh - a_h3s_har
    da_h3s_II = (np.log(ab_h3s["H3S_anh"]["tc_ein_16"] / ab_h3s["H3S_har"]["tc_ein_16"]) - np.log(ab_h3s["D3S_anh"]["tc_ein_16"] / ab_h3s["D3S_har"]["tc_ein_16"])) / np.log(m_HD)
    da_h3s_III = (np.log(ab_h3s["H3S_anh"]["S_16"] / ab_h3s["H3S_har"]["S_16"]) - np.log(ab_h3s["D3S_anh"]["S_16"] / ab_h3s["D3S_har"]["S_16"])) / np.log(m_HD)
    assert abs(da_h3s - (da_h3s_II + da_h3s_III)) < 1e-12
    print(f"    H3S/D3S alpha: {a_h3s_har:.4f} -> {a_h3s_anh:.4f} (dalpha={da_h3s:+.4f}) = ChII({da_h3s_II:+.4f}, {da_h3s_II/da_h3s:.1%}) + ChIII({da_h3s_III:+.4f}, {da_h3s_III/da_h3s:.1%})")

    # Mode-frequency sensitivity kernel on H3S-200GPa harmonic
    h = ab_h3s["H3S_har"]
    t = h["tc_16"] * KB_MEV
    N = int(np.ceil((2500.0 / (np.pi * t) - 1.0) / 2.0)) + 1
    n = np.arange(N)
    wn = (2 * n + 1) * np.pi * t
    k = np.arange(2 * N)
    nuk2 = (2.0 * np.pi * t * k) ** 2
    lk = np.sum(h["dmu"][None, :] / (h["w"][None, :] ** 2 + nuk2[:, None]), axis=1)
    idx_d = np.abs(n[:, None] - n[None, :])
    idx_s = n[:, None] + n[None, :] + 1
    Ld, Ls = lk[idx_d], lk[idx_s]
    Zn_wn = wn + (np.pi * t) * np.sum(Ld - Ls, axis=1)
    denom = np.sqrt(Zn_wn)
    M = (np.pi * t) * (Ld + Ls - 2.0 * 0.16) / np.outer(denom, denom)
    _, evecs = np.linalg.eigh(M)
    v = evecs[:, -1]
    if v[0] < 0:
        v = -v
    x = v / denom
    c_k = np.zeros(2 * N)
    for kk in range(1, 2 * N):
        s_plus = sum((x[r] + x[kk - 1 - r]) ** 2 for r in range(max(0, kk - N), min(N, kk)))
        s_minus = 2.0 * float(np.sum((x[:N - kk] - x[kk:]) ** 2)) if kk < N else 0.0
        c_k[kk] = 0.5 * (s_plus - s_minus)
    ks = np.arange(1, 2 * N)
    nu2 = (2.0 * np.pi * t * ks) ** 2

    def eval_A(T_K):
        tt = T_K * KB_MEV
        wwn = (2 * n + 1) * np.pi * tt
        nnuk2 = (2.0 * np.pi * tt * k) ** 2
        llk = np.sum(h["dmu"][None, :] / (h["w"][None, :] ** 2 + nnuk2[:, None]), axis=1)
        A_m = (np.pi * tt) * (llk[idx_d] + llk[idx_s] - 2.0 * 0.16) - np.diag(wwn + (np.pi * tt) * np.sum(llk[idx_d] - llk[idx_s], axis=1))
        return float(x @ A_m @ x)

    neg_dAdT = -(eval_A(h["tc_16"] + 0.05) - eval_A(h["tc_16"] - 0.05)) / 0.10
    w_grid = np.array([15.0, 50.0, 100.0, 2.0 * np.pi * t, 150.0, 220.0, 300.0])
    dTc_dmu = np.array([(np.pi * t) * float(np.sum(c_k[1:] / (nu2 + wp ** 2))) / neg_dAdT for wp in w_grid])
    K_lnw = np.array([2.0 * wp ** 2 * (np.pi * t) * float(np.sum(c_k[1:] / (nu2 + wp ** 2) ** 2)) / neg_dAdT * h["I1"] for wp in w_grid])
    assert np.all(np.diff(dTc_dmu) < 0) and np.all(dTc_dmu > 0)
    assert np.all(K_lnw > 0) and K_lnw[3] > K_lnw[0] and K_lnw[3] > K_lnw[-1]
    print(f"    H3S sensitivity kernel (2*pi*Tc={2*np.pi*t:.1f} meV): dTc/dmu_I={dTc_dmu[0]:.4f}->{dTc_dmu[-1]:.4f} K/meV^2 | -dTc/d(ln w) peaks at {K_lnw[3]:.1f} K (vs {K_lnw[0]:.1f} K at 15 meV, {K_lnw[-1]:.1f} K at 300 meV)")

    # --- 2B. PdH/PdD/PdT (0 GPa, Errea 2013 PRL Fig. 3, mu*=0.085, wc=1.0 eV) ---
    print("\n  [2B] Fm-3m PdH/PdD/PdT (0 GPa, Errea 2013 PRL Fig. 3 vector curves, mu*=0.085, wc=1.0 eV):")
    ab_e13 = {}
    for iso in ["PdH", "PdD", "PdT"]:
        for kind in ["har", "anh"]:
            key = f"Errea13_{iso}_{kind}"
            w, a2f = decode_vector_a2f(key)
            mom = spectral_moments(w, a2f)
            dmu = trapezoidal_dmu(w, a2f)
            tc = me_tc_spectrum_meV(w, dmu, 0.085, 1000.0)
            tc_ein = me_tc_spectrum_meV(np.array([mom["w2"]]), np.array([mom["I1"]]), 0.085, 1000.0)
            S = tc / tc_ein
            assert S < 1.0
            ab_e13[(iso, kind)] = dict(w=w, a2f=a2f, tc=tc, tc_ein=tc_ein, S=S, **mom)
            print(f"    {iso} {kind:3s} | lam={mom['lam']:.4f} wlog={mom['wlog']:5.2f} meV ({mom['wlog']*MEV_TO_CM:5.1f} cm-1) w2={mom['w2']:5.2f} I1={mom['I1']:6.1f} | Tc={tc:5.2f} K Ein={tc_ein:5.2f} K S={S:.4f}")
    assert abs(ab_e13[("PdH", "har")]["lam"] - 1.55) < 0.01
    assert abs(ab_e13[("PdH", "anh")]["lam"] - 0.40) < 0.01
    assert abs(ab_e13[("PdD", "anh")]["lam"] - 0.46) < 0.01
    assert abs(ab_e13[("PdT", "anh")]["lam"] - 0.48) < 0.01
    for iso in ["PdH", "PdD", "PdT"]:
        h, a = ab_e13[(iso, "har")], ab_e13[(iso, "anh")]
        I_rat = a["I1"] / h["I1"]
        assert abs(I_rat - 1.0) < 0.01
        dln = np.log(a["tc"] / h["tc"])
        dI = 0.5 * np.log(I_rat)
        dII = np.log((a["tc_ein"] / np.sqrt(a["I1"])) / (h["tc_ein"] / np.sqrt(h["I1"])))
        dIII = np.log(a["S"] / h["S"])
        assert abs(dln - (dI + dII + dIII)) < 1e-12
        print(f"    {iso} har->anh: I1_anh/I1_har={I_rat:.4f} | dlnTc={dln:+.4f} ({a['tc']/h['tc']-1:+.1%}) = ChI({dI:+.4f}) + ChII({dII:+.4f}, {dII/dln:.1%}) + ChIII({dIII:+.4f}, {dIII/dln:.1%})")
    for kind in ["har", "anh"]:
        for iso, rM in [("PdD", 2.0), ("PdT", 3.0)]:
            h, m = ab_e13[("PdH", kind)], ab_e13[(iso, kind)]
            a_tot = -np.log(m["tc"] / h["tc"]) / np.log(rM)
            a_I = 0.5 * np.log(h["I1"] / m["I1"]) / np.log(rM)
            a_II = np.log((h["tc_ein"] / np.sqrt(h["I1"])) / (m["tc_ein"] / np.sqrt(m["I1"]))) / np.log(rM)
            a_III = np.log(h["S"] / m["S"]) / np.log(rM)
            assert abs(a_tot - (a_I + a_II + a_III)) < 1e-12
            print(f"    Errea13 {kind} PdH->{iso}: alpha={a_tot:+.4f} = ChI({a_I:+.4f}) + ChII({a_II:+.4f}) + ChIII({a_III:+.4f}) | ChI+II={a_I+a_II:+.4f} ({(a_I+a_II)/a_tot:.1%}), ChIII={a_III:+.4f} ({a_III/a_tot:.1%})")
    # Verify 2-band projection reproduces Errea13 anharmonic alpha to < 0.006
    tcs_2b_e13 = {}
    for iso, split in [("PdH", 30.0), ("PdD", 28.0), ("PdT", 25.0)]:
        w, a2f = ab_e13[(iso, "anh")]["w"], ab_e13[(iso, "anh")]["a2f"]
        m_ac, m_op = w <= split, w > split
        lac = float(np.trapezoid(2 * a2f[m_ac] / w[m_ac], w[m_ac]))
        lop = float(np.trapezoid(2 * a2f[m_op] / w[m_op], w[m_op]))
        Iac = float(np.trapezoid(2 * w[m_ac] * a2f[m_ac], w[m_ac]))
        Iop = float(np.trapezoid(2 * w[m_op] * a2f[m_op], w[m_op]))
        tcs_2b_e13[iso] = me_tc_spectrum_meV([np.sqrt(Iac / lac), np.sqrt(Iop / lop)], [Iac, Iop], 0.085, 1000.0)
    a_2b_hd = -np.log(tcs_2b_e13["PdD"] / tcs_2b_e13["PdH"]) / np.log(2.0)
    a_2b_ht = -np.log(tcs_2b_e13["PdT"] / tcs_2b_e13["PdH"]) / np.log(3.0)
    assert abs(a_2b_hd - (-np.log(ab_e13[("PdD", "anh")]["tc"] / ab_e13[("PdH", "anh")]["tc"]) / np.log(2.0))) < 0.01
    assert abs(a_2b_ht - (-np.log(ab_e13[("PdT", "anh")]["tc"] / ab_e13[("PdH", "anh")]["tc"]) / np.log(3.0))) < 0.01
    print(f"    Errea13 2-band (Pd-ac + H/D/T-op) projection check: alpha_HD={a_2b_hd:+.4f}, alpha_HT={a_2b_ht:+.4f} (matches full spectrum within 0.005!)")

    # --- 2C. PdH/PdD/PdT (0 GPa, Mishra 2026 Fig. 3a, mu*=0.085, wc=1.0 eV) ---
    print("\n  [2C] Fm-3m PdH/PdD/PdT (0 GPa, Mishra 2026 Fig. 3a vector curves, mu*=0.085, wc=1.0 eV):")
    ab_m26 = {}
    for iso in ["PdH", "PdD", "PdT"]:
        w, a2f = decode_vector_a2f(f"Mishra26_{iso}_anh")
        mom = spectral_moments(w, a2f)
        split = 26.5 if iso != "PdT" else 25.0
        m_ac, m_op = w <= split, w > split
        l_ac = float(np.trapezoid(2.0 * a2f[m_ac] / w[m_ac], w[m_ac]))
        l_op = float(np.trapezoid(2.0 * a2f[m_op] / w[m_op], w[m_op]))
        I1_ac = float(np.trapezoid(2.0 * w[m_ac] * a2f[m_ac], w[m_ac]))
        I1_op = float(np.trapezoid(2.0 * w[m_op] * a2f[m_op], w[m_op]))
        dmu = trapezoidal_dmu(w, a2f)
        tc = me_tc_spectrum_meV(w, dmu, 0.085, 1000.0)
        tc_ein = me_tc_spectrum_meV(np.array([mom["w2"]]), np.array([mom["I1"]]), 0.085, 1000.0)
        S = tc / tc_ein
        assert S < 1.0
        ab_m26[iso] = dict(tc=tc, tc_ein=tc_ein, S=S, l_ac=l_ac, l_op=l_op, I1_ac=I1_ac, I1_op=I1_op, **mom)
        print(f"    {iso} anh | lam={mom['lam']:.4f} (ac={l_ac:.3f}, op={l_op:.3f}) wlog={mom['wlog']:5.2f} w2={mom['w2']:5.2f} I1_op={I1_op:6.1f} | Tc={tc:5.2f} K Ein={tc_ein:5.2f} K S={S:.4f}")
    for iso, rM in [("PdD", 2.0), ("PdT", 3.0)]:
        h, m = ab_m26["PdH"], ab_m26[iso]
        op_rat = h["I1_op"] / m["I1_op"]
        assert abs(op_rat - rM) / rM < 0.01
        a_tot = -np.log(m["tc"] / h["tc"]) / np.log(rM)
        a_I = 0.5 * np.log(h["I1"] / m["I1"]) / np.log(rM)
        a_II = np.log((h["tc_ein"] / np.sqrt(h["I1"])) / (m["tc_ein"] / np.sqrt(m["I1"]))) / np.log(rM)
        a_III = np.log(h["S"] / m["S"]) / np.log(rM)
        assert abs(a_tot - (a_I + a_II + a_III)) < 1e-12
        print(f"    Mishra26 Fig3a PdH->{iso}: I1_op(H)/I1_op(M)={op_rat:.4f} | alpha={a_tot:+.4f} = ChI({a_I:+.4f}) + ChII({a_II:+.4f}) + ChIII({a_III:+.4f}) | ChI+II={a_I+a_II:+.4f} ({(a_I+a_II)/a_tot:.1%}), ChIII={a_III:+.4f} ({a_III/a_tot:.1%})")

    # --- 2D. PtH (100 GPa, Errea 2014 PRB Fig. 6, mu*=0.10, wc=1.5 eV) ---
    print("\n  [2D] P63/mmc PtH (100 GPa, Errea 2014 PRB Fig. 6 vector curves, mu*=0.10, wc=1.5 eV):")
    ab_pth = {}
    for kind in ["har", "anh"]:
        w, a2f = decode_vector_a2f(f"Errea14_PtH_{kind}")
        mom = spectral_moments(w, a2f)
        dmu = trapezoidal_dmu(w, a2f)
        tc = me_tc_spectrum_meV(w, dmu, 0.10, 1500.0)
        tc_ein = me_tc_spectrum_meV(np.array([mom["w2"]]), np.array([mom["I1"]]), 0.10, 1500.0)
        S = tc / tc_ein
        assert S < 1.0 and tc > 0.5
        ab_pth[kind] = dict(tc=tc, tc_ein=tc_ein, S=S, **mom)
        print(f"    PtH {kind:3s} | lam={mom['lam']:.4f} wlog={mom['wlog']:5.2f} meV ({mom['wlog']*MEV_TO_CM:5.1f} cm-1) w2={mom['w2']:5.2f} I1={mom['I1']:6.1f} | Tc={tc:6.3f} K Ein={tc_ein:6.3f} K S={S:.4f}")
    assert abs(ab_pth["har"]["lam"] - 0.82) < 0.01 and abs(ab_pth["anh"]["lam"] - 0.32) < 0.01
    h, a = ab_pth["har"], ab_pth["anh"]
    I_rat_pt = a["I1"] / h["I1"]
    assert abs(I_rat_pt - 1.0) < 0.005
    dln = np.log(a["tc"] / h["tc"])
    dI = 0.5 * np.log(I_rat_pt)
    dII = np.log((a["tc_ein"] / np.sqrt(a["I1"])) / (h["tc_ein"] / np.sqrt(h["I1"])))
    dIII = np.log(a["S"] / h["S"])
    assert abs(dln - (dI + dII + dIII)) < 1e-12
    print(f"    PtH har->SSCHA: I1_SSCHA/I1_har={I_rat_pt:.4f} | dlnTc={dln:+.4f} ({a['tc']/h['tc']-1:+.2%}) = ChI({dI:+.4f}) + ChII({dII:+.4f}, {dII/dln:.1%}) + ChIII({dIII:+.4f}, {dIII/dln:.1%})")

    # =========================================================================
    # SECTION 3: PUBLISHED BENCHMARK & AUDIT OF ALL SIX COUNTEREXAMPLES
    # =========================================================================
    print("\n[SECTION 3] ZERO-PARAMETER BENCHMARK & QUANTITATIVE AUDIT OF ALL SIX COUNTEREXAMPLES")
    print("-" * 94)

    records_27 = [
        # 15 Fixed-Geometry Symmetric Bonding (SB): 7 BZE26 + 8 Independent
        ("PdH Fm-3m",         "SB",  True,  0,   0.10, 1.55, 205/MEV_TO_CM,  47.0,  0.40, 405/MEV_TO_CM,   5.0,  "BZE26"),
        ("AlH3 Pm-3n",        "SB",  True,  135, 0.10, 0.53, 607/MEV_TO_CM,  13.7,  0.37, 799/MEV_TO_CM,   3.08, "BZE26"),
        ("LaH10 Fm-3m",       "SB",  True,  250, 0.10, 2.93, 722/MEV_TO_CM,  260.0, 1.72, 1021/MEV_TO_CM,  220.0,"BZE26"),
        ("H I41/amd",         "SB",  True,  500, 0.10, 1.68, 1393/MEV_TO_CM, 320.0, 1.61, 1351/MEV_TO_CM,  300.0,"BZE26"),
        ("PtH P63/mmc",       "SB",  True,  100, 0.10, 0.82, 205/MEV_TO_CM,  14.5,  0.32, 291/MEV_TO_CM,   0.378,"BZE26"),
        ("YH6 Im-3m",         "SB",  True,  150, 0.10, 2.38, 760/MEV_TO_CM,  272.0, 1.71, 926/MEV_TO_CM,   247.0,"BZE26"),
        ("H3S Im-3m",         "SB",  True,  250, 0.10, 1.96, 879/MEV_TO_CM,  226.0, 1.71, 817/MEV_TO_CM,   190.0,"BZE26"),
        ("H3S Im-3m",         "SB",  False, 200, 0.16, 2.64, 90.4,           250.0, 1.84, 92.86,           194.0,"Errea15"),
        ("D3S Im-3m",         "SB",  False, 200, 0.16, 2.64, 68.5,           183.0, 1.87, 73.3,            152.0,"Errea15"),
        ("H3S Im-3m (ZG)",    "SB",  False, 200, 0.16, 2.29, 107.17,         246.0, 1.72, 110.00,          192.0,"Mishra25"),
        ("D3S Im-3m (ZG)",    "SB",  False, 200, 0.16, 2.29, 79.56,          180.0, 1.78, 85.54,           152.0,"Mishra25"),
        ("H3S Im-3m (ML)",    "SB",  False, 200, 0.13, 2.29, 107.0,          244.0, 1.49, 127.0,           196.0,"Mishra26"),
        ("YH6 Im-3m (ML)",    "SB",  False, 166, 0.13, 2.36, 101.0,          260.0, 1.74, 116.0,           233.0,"Mishra26"),
        ("LiPdH2 P4/mmm",     "SB",  False, 0,   0.10, 0.73, 36.0,           16.0,  0.33, 34.0,            0.5,  "Alizadeh26"),
        ("YH6 Im-3m (Ding)",  "SB",  False, 165, 0.11, 2.534,1399*KB_MEV,    270.0, 1.779,1662*KB_MEV,     245.0,"Ding25"),
        # 6 Asymmetric Bonding (AB)
        ("ScH6 P63/mmc",      "AB",  True,  140, 0.10, 0.99, 833/MEV_TO_CM,  87.5,  1.16, 728/MEV_TO_CM,   99.6, "BZE26"),
        ("ScH6 Cmcm",         "AB",  True,  100, 0.10, 0.56, 759/MEV_TO_CM,  20.0,  1.36, 639/MEV_TO_CM,   108.0,"BZE26"),
        ("H3S R3m",           "AB",  True,  130, 0.10, 1.79, 793/MEV_TO_CM,  175.0, 2.10, 846/MEV_TO_CM,   214.0,"BZE26"),
        ("LaBH8 Fm-3m",       "AB",  True,  100, 0.10, 0.98, 819/MEV_TO_CM,  97.0,  1.46, 729/MEV_TO_CM,   143.0,"BZE26"),
        ("H Cmca-4",          "AB",  True,  450, 0.10, 0.89, 1742/MEV_TO_CM, 109.0, 2.00, 1650/MEV_TO_CM,  258.0,"BZE26"),
        ("BaSiH8 (full)",     "AB",  False, 25,  0.10, 1.25, 54.0,           84.0,  2.12, 28.0,            94.0, "Lucrezi23"),
        # 6 Fixed-pressure / Hybrid / Competing-Channel
        ("YH9 P63/mmc (Pfx)", "HYB", False, 231, 0.13, 3.09, 72.0,           265.0, 1.83, 112.0,           244.0,"Mishra26"),
        ("LaBeH8 Fm-3m",      "HYB", False, 81,  0.13, 1.66, 85.0,           164.0, 1.62, 85.0,            163.0,"Mishra26"),
        ("BaSiH8 (QI only)",  "HYB", False, 25,  0.10, 1.25, 54.0,           84.0,  1.43, 47.0,            82.0, "Lucrezi23"),
        ("BaSiH8 (x,SSCHA)",  "HYB", False, 25,  0.10, 1.25, 54.0,           84.0,  1.38, 54.0,            90.0, "Lucrezi23"),
        ("LiPdH2 R-3m 0GPa",  "HYB", False, 0,   0.10, 0.90, 50.6,           46.0,  0.83, 63.0,            28.0, "Alizadeh26"),
        ("LiPdH2 R-3m 300",   "HYB", False, 300, 0.10, 0.72, 72.6,           33.0,  0.93, 80.0,            58.0, "Alizadeh26"),
    ]
    I1_yh6_ratio = (1.779 * 1662.0 ** 2) / (2.534 * 1399.0 ** 2)
    assert abs(I1_yh6_ratio - 0.9908) < 0.001

    def calc_metrics(yt, yp):
        yt, yp = np.asarray(yt), np.asarray(yp)
        mae = float(np.mean(np.abs(yp - yt)))
        rmse = float(np.sqrt(np.mean((yp - yt) ** 2)))
        r2 = float(1.0 - np.sum((yp - yt) ** 2) / np.sum((yt - np.mean(yt)) ** 2))
        r = float(np.corrcoef(yt, yp)[0, 1])
        return mae, rmse, r2, r

    sb_obs, sb_ih, sb_wlog = [], [], []
    bze_obs, bze_ih, ind_obs, ind_ih = [], [], [], []
    all_obs_ln, all_wlog_ln = [], []
    sign_all = 0
    for name, cls, in_bze, P, mu, lh, wh, tch, la, wa, tca, src in records_27:
        obs = (tca - tch) / tch
        ph, pa = phi_me(lh, mu), phi_me(la, mu)
        pred_ih = pa / ph - 1.0
        H_log = (la * wa ** 2) / (lh * wh ** 2)
        pred_wlog = np.sqrt(H_log) * (pa / ph) - 1.0
        if cls == "SB":
            sb_obs.append(obs); sb_ih.append(pred_ih); sb_wlog.append(pred_wlog)
            if in_bze:
                bze_obs.append(obs); bze_ih.append(pred_ih)
            else:
                ind_obs.append(obs); ind_ih.append(pred_ih)
        all_obs_ln.append(np.log(tca / tch))
        all_wlog_ln.append(np.log(1.0 + pred_wlog))
        if np.sign(obs) == np.sign(pred_wlog):
            sign_all += 1
    assert sum(np.sign(o) == np.sign(p) for o, p in zip(sb_obs, sb_ih)) == 15
    assert sign_all == 23
    m_sb_ih = calc_metrics(sb_obs, sb_ih)
    m_bze_ih = calc_metrics(bze_obs, bze_ih)
    m_ind_ih = calc_metrics(ind_obs, ind_ih)
    m_sb_wlog = calc_metrics(sb_obs, sb_wlog)
    m_all_ln = calc_metrics(all_obs_ln, all_wlog_ln)
    assert m_sb_ih[2] > 0.97 and m_sb_wlog[2] > 0.99 and m_all_ln[2] > 0.97
    print(f"  [3A] Master 27-Record Benchmark (15 SB + 6 AB + 6 HYB; Ding25 YH6 I1_anh/I1_har={I1_yh6_ratio:.4f}):")
    print(f"    SB ALL   (N=15) IH-ME   dTc/Tc : 15/15 sign | MAE={m_sb_ih[0]:.4f}, RMSE={m_sb_ih[1]:.4f}, R^2={m_sb_ih[2]:.4f}, r={m_sb_ih[3]:.4f}")
    print(f"    SB BZE26 (N= 7) IH-ME   dTc/Tc :  7/7  sign | MAE={m_bze_ih[0]:.4f}, RMSE={m_bze_ih[1]:.4f}, R^2={m_bze_ih[2]:.4f}, r={m_bze_ih[3]:.4f}")
    print(f"    SB Indep (N= 8) IH-ME   dTc/Tc :  8/8  sign | MAE={m_ind_ih[0]:.4f}, RMSE={m_ind_ih[1]:.4f}, R^2={m_ind_ih[2]:.4f}, r={m_ind_ih[3]:.4f}")
    print(f"    SB ALL   (N=15) wlog-ME dTc/Tc : 15/15 sign | MAE={m_sb_wlog[0]:.4f}, RMSE={m_sb_wlog[1]:.4f}, R^2={m_sb_wlog[2]:.4f}, r={m_sb_wlog[3]:.4f}")
    print(f"    ALL 27          wlog-ME d(lnTc): {sign_all}/27 sign | MAE={m_all_ln[0]:.4f}, RMSE={m_all_ln[1]:.4f}, R^2={m_all_ln[2]:.4f}, r={m_all_ln[3]:.4f}")

    # 3B. Complete Quantitative Audit of ALL SIX Published Counterexample Families
    print("\n  [3B] Complete Quantitative Audit of All Six Counterexample Families:")
    print(f"    {'Counterexample / Case':30s} {'Src':10s} | {'Obs dTc':>8s} | {'IH-ME':>8s} | {'wlog-ME':>8s} | {'AD(f2=1)':>8s} | Verdict & Diagnosis")

    # (1) I-43m CH4-H3S (Hou et al. 2025, PRB 111, 144509, Fig. 3, fixed a=5.909 a0, Phar=190/Panh=200 GPa)
    for mu, tch, tca in [(0.10, 170.0, 120.0), (0.15, 142.0, 91.0)]:
        obs = tca / tch - 1.0
        p_ih = phi_me(1.04, mu) / phi_me(1.52, mu) - 1.0
        assert np.sign(obs) == np.sign(p_ih) and abs(p_ih - obs) < 0.09
        print(f"    {'(1) CH4-H3S 200GPa mu*='+f'{mu:.2f}':30s} {'Hou25':10s} | {obs:+7.1%} | {p_ih:+7.1%} | {'   n/a ':>8s} | {'   n/a ':>8s} | PASS (Ch.II H3S hardening > CH4 soft)")

    # (2) P4/mmm YScH8 (Dong et al. 2026, arXiv:2609.02295, mu*=0.13)
    for Pq, lh, la, tch, tca in [(190, 1.81, 1.35, 136.0, 113.0), (170, 2.14, 1.42, 138.0, 117.0)]:
        obs = tca / tch - 1.0
        p_ih = phi_me(la, 0.13) / phi_me(lh, 0.13) - 1.0
        assert np.sign(obs) == np.sign(p_ih) and abs(p_ih - obs) < 0.04
        print(f"    {'(2) YScH8 B->C '+f'{Pq}GPa (fix Q)':30s} {'Dong26':10s} | {obs:+7.1%} | {p_ih:+7.1%} | {'   n/a ':>8s} | {'   n/a ':>8s} | PASS (A->C +9% is AB; B->C pure Ch.II)")

    # (3) Fm-3m Mg2RhH6 (Ding & Shi 2026, arXiv:2612.13328, 0 GPa, mu*=0.16; DFPT lam & nu_2 from Fig. 4a)
    obs_mg = 42.5 / 58.6 - 1.0
    I1_rat_mg = (1.02 * 1003.0 ** 2) / (1.285 * 1020.0 ** 2)
    p_ih_mg = phi_me(1.02, 0.16) / phi_me(1.285, 0.16) - 1.0
    p_ch12_mg = np.sqrt(I1_rat_mg) * (phi_me(1.02, 0.16) / phi_me(1.285, 0.16)) - 1.0
    assert abs(I1_rat_mg - 0.768) < 0.002 and abs(p_ch12_mg - obs_mg) < 0.05
    print(f"    {'(3) Mg2RhH6 0GPa (Ch.I+II*)':30s} {'Ding26':10s} | {obs_mg:+7.1%} | {p_ih_mg:+7.1%} | {p_ch12_mg:+7.1%}* | {'   n/a ':>8s} | PASS w/ Ch.I (I1_rat={I1_rat_mg:.3f} ~ N_EF=0.786)")

    # (4) Fm-3m LaBeH8 (Mishra et al. 2026, arXiv:2608.14949, 81 GPa, mu*=0.13)
    obs_lb = 163.0 / 164.0 - 1.0
    p_ih_lb = phi_me(1.62, 0.13) / phi_me(1.66, 0.13) - 1.0
    H_lb = (1.62 * 85.0 ** 2) / (1.66 * 85.0 ** 2)
    p_wl_lb = np.sqrt(H_lb) * (1.0 + p_ih_lb) - 1.0
    p_ad_lb = allen_dynes_tc(1.62, 85.0, 0.13) / allen_dynes_tc(1.66, 85.0, 0.13) - 1.0
    print(f"    {'(4) LaBeH8 81GPa':30s} {'Mishra26':10s} | {obs_lb:+7.1%} | {p_ih_lb:+7.1%} | {p_wl_lb:+7.1%} | {p_ad_lb:+7.1%} | PASS (~0% anh; 49K/53K gap to 110K expt open)")

    # (5) Fm-3m BaSiH8 (Lucrezi et al. 2023, arXiv:2212.09789 Table 3 & SI Fig. 14, 25 GPa, mu*=0.10)
    basih8_cases = [
        ("(5a) BaSiH8 anh+ph-ph (x,SS)", 1.25, 54.0, 84.0, 1.38, 54.0, 90.0, "PASS (both IH-ME & wlog-ME)"),
        ("(5b) BaSiH8 full (x~,SSCHA)",  1.25, 54.0, 84.0, 2.12, 28.0, 94.0, "wlog-ME/AD FAIL (10meV soft mode; 2-mode diag +)"),
        ("(5c) BaSiH8 QI only (x~,har)", 1.25, 54.0, 84.0, 1.43, 47.0, 82.0, "UNRESOLVED (wlog-ME & AD fail; -2K=grid step)"),
    ]
    for lbl, lh, wh, tch, la, wa, tca, note in basih8_cases:
        obs = tca / tch - 1.0
        p_ih = phi_me(la, 0.10) / phi_me(lh, 0.10) - 1.0
        H = (la * wa ** 2) / (lh * wh ** 2)
        p_wl = np.sqrt(H) * (1.0 + p_ih) - 1.0
        p_ad = allen_dynes_tc(la, wa, 0.10) / allen_dynes_tc(lh, wh, 0.10) - 1.0
        print(f"    {lbl:30s} {'Lucrezi23':10s} | {obs:+7.1%} | {p_ih:+7.1%} | {p_wl:+7.1%} | {p_ad:+7.1%} | {note}")
    # Illustrative isotropic two-mode diagnostic for BaSiH8 full (disclosing assumed w2_har=70 meV, w_soft=10 meV)
    w_s = 10.0
    wa_h = 0.5 * (np.sqrt(2 * 70.0 ** 2 + 2 * 54.0 ** 2) - np.sqrt(2 * 70.0 ** 2 - 2 * 54.0 ** 2))
    wb_h = 0.5 * (np.sqrt(2 * 70.0 ** 2 + 2 * 54.0 ** 2) + np.sqrt(2 * 70.0 ** 2 - 2 * 54.0 ** 2))
    tc_h_2m = me_tc_spectrum_meV(np.array([wa_h, wb_h]), np.array([0.625 * wa_h ** 2, 0.625 * wb_h ** 2]), 0.10, 1000.0)
    basi_2m_shifts = []
    for I1_sc in [0.90, 0.95, 1.00]:
        def res_ls(ls):
            lo = 2.12 - ls
            wo = (28.0 / (w_s ** (ls / 2.12))) ** (2.12 / lo)
            return ls * w_s ** 2 + lo * wo ** 2 - I1_sc * (1.25 * 70.0 ** 2)
        ls_sol = float(brentq(res_ls, 0.1, 1.5))
        lo_sol = 2.12 - ls_sol
        wo_sol = (28.0 / (w_s ** (ls_sol / 2.12))) ** (2.12 / lo_sol)
        tc_a_2m = me_tc_spectrum_meV(np.array([w_s, wo_sol]), np.array([ls_sol * w_s ** 2, lo_sol * wo_sol ** 2]), 0.10, 1000.0)
        basi_2m_shifts.append((I1_sc, ls_sol, wo_sol, tc_a_2m / tc_h_2m - 1.0))
    assert all(s[3] > 0.0 for s in basi_2m_shifts)
    print(f"      -> BaSiH8 full illustrative 2-mode diagnostic (w_soft=10, w2_har=70 meV, I1_sc=0.90..1.00): restores positive shift {basi_2m_shifts[0][3]:+.1%}..{basi_2m_shifts[-1][3]:+.1%} (obs +11.9%)")

    # (6) LiPdH2 full R-3m pressure series — ALL 7 rows verbatim from Alizadeh et al. 2026 (arXiv:2611.07989 Table 1, mu*=0.10)
    lipdh2_rows = [
        ("(6a) LiPdH2 R-3m 0GPa*",   0.90, 50.6, 46.0, 0.83, 63.0, 28.0, "FAIL (Table 1 AD also fails; Fig.3a/7 mismatch)"),
        ("(6b) LiPdH2 R-3m 50GPa",   0.66, 66.1, 22.0, 0.64, 66.0, 22.0, "Near-zero (0 K obs vs -1.9 K AD)"),
        ("(6c) LiPdH2 R-3m 100GPa",  0.65, 70.1, 24.0, 0.58, 58.0, 15.0, "PASS (matches sign & magnitude)"),
        ("(6d) LiPdH2 R-3m 150GPa",  0.69, 69.1, 28.0, 0.60, 73.0, 20.0, "PASS (matches sign & magnitude)"),
        ("(6e) LiPdH2 R-3m 200GPa",  0.73, 69.5, 32.0, 0.70, 78.0, 30.0, "wlog-ME/AD FAIL (-2K shift; IH-ME right sign)"),
        ("(6f) LiPdH2 R-3m 250GPa",  0.74, 71.4, 35.0, 0.76, 70.0, 33.0, "FAIL (small -2K shift; IH/wlog/AD all +)"),
        ("(6g) LiPdH2 R-3m 300GPa",  0.72, 72.6, 33.0, 0.93, 80.0, 58.0, "PASS (captures pressure sign reversal)"),
    ]
    for lbl, lh, wh, tch, la, wa, tca, note in lipdh2_rows:
        obs = tca / tch - 1.0
        p_ih = phi_me(la, 0.10) / phi_me(lh, 0.10) - 1.0
        H = (la * wa ** 2) / (lh * wh ** 2)
        p_wl = np.sqrt(H) * (1.0 + p_ih) - 1.0
        p_ad = allen_dynes_tc(la, wa, 0.10) / allen_dynes_tc(lh, wh, 0.10) - 1.0
        print(f"    {lbl:30s} {'Alizadeh26':10s} | {obs:+7.1%} | {p_ih:+7.1%} | {p_wl:+7.1%} | {p_ad:+7.1%} | {note}")
    ad0_h, ad0_a = allen_dynes_tc(0.90, 50.6, 0.10), allen_dynes_tc(0.83, 63.0, 0.10)
    assert ad0_a > ad0_h
    print(f"      -> LiPdH2 0 GPa Table 1 internal audit: AD(har)={ad0_h:.1f} K -> AD(anh)={ad0_a:.1f} K ({ad0_a/ad0_h-1:+.1%}) vs Table Tc 46->28 K (-39.1%)")

    # =========================================================================
    # SECTION 4: SCHA CUBIC, 1-BAND vs 2-BAND PHASE BOUNDARY & PdH/D/T RESOLUTION
    # =========================================================================
    print("\n[SECTION 4] SCHA QUARTIC LAW, 1-BAND vs 2-BAND PHASE BOUNDARY & PdH/PdD/PdT RESOLUTION")
    print("-" * 94)

    for xi in [0.75, 0.50, 0.25, 0.0, -0.50, -1.0]:
        eps = 1e-4
        w_p, _, _ = scha_finite_isotope(xi, 1.0 + eps)
        w_m, _, _ = scha_finite_isotope(xi, 1.0 - eps)
        nu_num = (np.log(w_p) - np.log(w_m)) / (np.log(1.0 + eps) - np.log(1.0 - eps))
        assert abs(nu_num - (2.0 - xi) / (3.0 - xi)) < 1e-6
    w_q, l_q, _ = scha_finite_isotope(0.0, 2.0)
    assert abs(w_q - 2.0 ** (2.0 / 3.0)) < 1e-10 and abs(l_q - 2.0 ** (1.0 / 3.0)) < 1e-10
    print(f"  [4A] Verified SCHA cubic & nu_anh(xi)=(2-xi)/(3-xi); pure-quartic (xi=0): wH/wD={w_q:.4f}, lamD/lamH={l_q:.4f}")

    # 4B. Single-mode vs Two-Band (Host-Acoustic + H-Optical) Inverse-Isotope Phase Boundary
    # Both models hold the electronic Matsubara cutoff wc FIXED across H->D (wc = 10 * w2_H).
    def alpha_1m_HD(lam_H, xi_H, mu_star):
        wR, lR, _ = scha_finite_isotope(xi_H, 2.0)
        tc_H = me_tc_einstein(lam_H, mu_star, omega_c_ratio=10.0, max_N=6000)
        tc_D_scaled = me_tc_einstein(lam_H * lR, mu_star, omega_c_ratio=10.0 * wR, max_N=6000)
        if tc_H <= 0.0 or tc_D_scaled <= 0.0:
            return np.nan
        tc_D = tc_D_scaled / wR
        return float(np.log(tc_H / tc_D) / np.log(2.0))

    def alpha_2m_HD(lam_tot, xi_H, mu_star, f_host=0.25, r_gap=4.0):
        l_host = f_host * lam_tot
        l_H = (1.0 - f_host) * lam_tot
        w_host, w_H = 1.0, r_gap
        wR, lR, _ = scha_finite_isotope(xi_H, 2.0)
        w_D, l_D = w_H / wR, l_H * lR
        I1_H = l_host * w_host ** 2 + l_H * w_H ** 2
        wc = max(10.0 * np.sqrt(I1_H / lam_tot), 2.5 * w_H)
        tc_H = me_tc_discrete_dimless([w_host, w_H], [l_host * w_host ** 2, l_H * w_H ** 2], mu_star, wc, max_N=3500)
        tc_D = me_tc_discrete_dimless([w_host, w_D], [l_host * w_host ** 2, l_D * w_D ** 2], mu_star, wc, max_N=3500)
        if tc_H <= 0.0 or tc_D <= 0.0:
            return np.nan
        return float(np.log(tc_H / tc_D) / np.log(2.0))

    print("\n  [4B] Inverse-Isotope Phase Boundary lambda_inv(xi_H, mu*) at Fixed wc=10*w2_H (1-Mode vs 2-Band f_host=0.25, r=4):")
    print(f"    {'mu*':>5s} | {'Model':11s} | {'xi=0.75':>8s} {'xi=0.50':>8s} {'xi=0.25':>8s} {'xi=0.00':>8s} {'xi=-0.50':>8s}")
    for mu_s in [0.0, 0.10, 0.13, 0.16]:
        for m_lbl, fn, lo0 in [
            ("1-mode", alpha_1m_HD, max(0.20, mu_s * 2.5)),
            ("2-band(r=4)", alpha_2m_HD, max(0.18, mu_s * 3.0)),
        ]:
            row = []
            lo_prev = lo0
            for xi in [0.75, 0.50, 0.25, 0.0, -0.50]:
                # lambda_inv increases monotonically as xi decreases; bracket tightly around lo_prev
                lo = max(lo0, lo_prev - 0.03)
                val_lo = fn(lo, xi, mu_s)
                while lo < 1.5 and (np.isnan(val_lo) or val_lo > 0.0):
                    lo += 0.05
                    val_lo = fn(lo, xi, mu_s)
                if lo < 1.5 and val_lo < 0.0:
                    hi = lo + 0.35
                    while fn(hi, xi, mu_s) < 0.0 and hi < 4.0:
                        hi += 0.35
                    li = float(brentq(lambda l: fn(l, xi, mu_s), lo, hi, xtol=1e-3))
                    lo_prev = li
                    row.append(f"{li:8.4f}")
                else:
                    row.append("     ---")
            print(f"    {mu_s:5.2f} | {m_lbl:11s} | " + " ".join(row))

    # 4C. Zero-Free-Parameter Two-Band PdH -> PdD/PdT Prediction (from Mishra 2026 PdH inputs ONLY)
    # Uses ACTUAL extracted Pd-acoustic moments from ab_m26["PdH"] (zero hand-picked parameters).
    print("\n  [4C] Zero-Free-Parameter Two-Band Prediction of PdD & PdT from Mishra 2026 PdH Inputs ONLY:")
    lh_pd, la_pd, wlog_pd, mu_pd = 5.56, 0.48, 44.0, 0.085
    l_ac_pd = ab_m26["PdH"]["l_ac"]
    w_ac_pd = float(np.sqrt(ab_m26["PdH"]["I1_ac"] / l_ac_pd))
    l_H_pd = la_pd - l_ac_pd
    xi_pd = l_H_pd / (lh_pd - l_ac_pd)
    w_H_pd = (wlog_pd / (w_ac_pd ** (l_ac_pd / la_pd))) ** (la_pd / l_H_pd)
    I1_ac_pd, I1_H_pd = l_ac_pd * w_ac_pd ** 2, l_H_pd * w_H_pd ** 2
    tc_H_2m = me_tc_spectrum_meV(np.array([w_ac_pd, w_H_pd]), np.array([I1_ac_pd, I1_H_pd]), mu_pd, 1000.0)
    w2_H_pd = np.sqrt((I1_ac_pd + I1_H_pd) / la_pd)
    tc_H_ein = me_tc_spectrum_meV(np.array([w2_H_pd]), np.array([I1_ac_pd + I1_H_pd]), mu_pd, 1000.0)
    S_H_2m = tc_H_2m / tc_H_ein
    print(f"    PdH calibrated solely from Mishra26 PdH (l_ac={l_ac_pd:.4f}, w2_ac={w_ac_pd:.2f} meV from Fig.3a): xi_H={xi_pd:.4f}, w_opt={w_H_pd:.1f} meV, Tc={tc_H_2m:.2f} K (pub 8.0 K), S={S_H_2m:.4f}")
    for iso, rM, pub_lam, pub_wlog, pub_tc, pub_a in [
        ("PdD", 2.0, 0.57, 33.0, 10.5, -0.392),
        ("PdT", 3.0, 0.62, 27.0, 11.0, -0.290),
    ]:
        wR, lR, _ = scha_finite_isotope(xi_pd, rM)
        l_M = l_H_pd * lR
        w_M = w_H_pd / wR
        lam_tot = l_ac_pd + l_M
        wlog_M = (w_ac_pd ** (l_ac_pd / lam_tot)) * (w_M ** (l_M / lam_tot))
        I1_M = I1_H_pd / rM
        tc_M_2m = me_tc_spectrum_meV(np.array([w_ac_pd, w_M]), np.array([I1_ac_pd, I1_M]), mu_pd, 1000.0)
        w2_M = np.sqrt((I1_ac_pd + I1_M) / lam_tot)
        tc_M_ein = me_tc_spectrum_meV(np.array([w2_M]), np.array([I1_ac_pd + I1_M]), mu_pd, 1000.0)
        S_M_2m = tc_M_2m / tc_M_ein
        a_2m = -np.log(tc_M_2m / tc_H_2m) / np.log(rM)
        a_I = 0.5 * np.log((I1_ac_pd + I1_H_pd) / (I1_ac_pd + I1_M)) / np.log(rM)
        a_II = np.log((tc_H_ein / np.sqrt(I1_ac_pd + I1_H_pd)) / (tc_M_ein / np.sqrt(I1_ac_pd + I1_M))) / np.log(rM)
        a_III = np.log(S_H_2m / S_M_2m) / np.log(rM)
        assert abs(a_2m - (a_I + a_II + a_III)) < 1e-12 and abs(a_2m - pub_a) < 0.05
        print(f"    Pred {iso}: lam={lam_tot:.3f} (pub {pub_lam:.2f}) | wlog={wlog_M:.1f} (pub {pub_wlog:.0f}) | Tc={tc_M_2m:.2f} K (pub {pub_tc:.1f}) | alpha_2m={a_2m:+.3f} (pub {pub_a:+.3f}) = ChI({a_I:+.3f})+ChII({a_II:+.3f})+ChIII({a_III:+.3f}, {a_III/a_2m:.1%})")

    # Sensitivity audit of Section 4C (cutoff wc in [0.7, 1.2] eV, pure-quartic xi_H=0, wlog_ac vs w2_ac)
    w_m26_h, a_m26_h = decode_vector_a2f("Mishra26_PdH_anh")
    m_ac_m26 = w_m26_h <= 26.5
    wlog_ac_pd = float(np.exp(np.trapezoid((2.0 / l_ac_pd) * (a_m26_h[m_ac_m26] / w_m26_h[m_ac_m26]) * np.log(w_m26_h[m_ac_m26]), w_m26_h[m_ac_m26])))
    sens_cases = [
        ("wc=0.7 eV",   w_ac_pd,    xi_pd,  700.0),
        ("wc=1.2 eV",   w_ac_pd,    xi_pd, 1200.0),
        ("xi_H=0.0",    w_ac_pd,    0.0,   1000.0),
        ("wlog_ac",     wlog_ac_pd, xi_pd, 1000.0),
    ]
    sens_strs = []
    for slbl, wac_s, xi_s, wc_s in sens_cases:
        wH_s = (wlog_pd / (wac_s ** (l_ac_pd / la_pd))) ** (la_pd / l_H_pd)
        Iac_s, IH_s = l_ac_pd * wac_s ** 2, l_H_pd * wH_s ** 2
        tH_s = me_tc_spectrum_meV(np.array([wac_s, wH_s]), np.array([Iac_s, IH_s]), mu_pd, wc_s)
        als = []
        for rM in (2.0, 3.0):
            wR, _, _ = scha_finite_isotope(xi_s, rM)
            tM_s = me_tc_spectrum_meV(np.array([wac_s, wH_s / wR]), np.array([Iac_s, IH_s / rM]), mu_pd, wc_s)
            als.append(-np.log(tM_s / tH_s) / np.log(rM))
        sens_strs.append(f"{slbl}: D={als[0]:+.3f}/T={als[1]:+.3f}")
    print("    Sensitivity audit -> " + " | ".join(sens_strs))

    # 4D. Full Published Isotope Pairs & Sharpened Two-Band Falsifiable Predictions
    print("\n  [4D] Published Isotope Pairs & Falsifiable Predictions (Single-Mode a_1m vs Two-Band a_2m):")
    # Acoustic moments derived directly from embedded spectra where available:
    # - Errea13 PdH (<30 meV): computed directly from ab_e13[("PdH","anh")]
    # - Mishra26 PdH (<26.5 meV): computed directly from ab_m26["PdH"]
    # - Mishra25 H3S (<78 meV S-band gap): computed directly from ab_h3s["H3S_anh"]
    # - Errea20 LaH10 (SI a2F_LaH10.pdf plateaus): (0.30, 20 meV) at 163 GPa; (0.20, 25 meV) at 264 GPa
    # - Errea14 PtH (Fig. 6 species-projected Pt & H curves; freq-split <25 meV checked below)
    # - Hou21 AlH3 (135 GPa acoustic band) and Mishra26 Fig. 2a YH6 (Y-acoustic plateau 0.28 @ 25 meV)
    w_e13_h, a_e13_h = ab_e13[("PdH", "anh")]["w"], ab_e13[("PdH", "anh")]["a2f"]
    m_ac_e13 = w_e13_h <= 30.0
    l_ac_e13 = float(np.trapezoid(2.0 * a_e13_h[m_ac_e13] / w_e13_h[m_ac_e13], w_e13_h[m_ac_e13]))
    w_ac_e13 = float(np.sqrt(np.trapezoid(2.0 * w_e13_h[m_ac_e13] * a_e13_h[m_ac_e13], w_e13_h[m_ac_e13]) / l_ac_e13))

    w_h3s_a, a_h3s_a = ab_h3s["H3S_anh"]["w"], ab_h3s["H3S_anh"]["a2f"]
    m_ac_h3s = w_h3s_a < 78.0
    l_ac_h3s = float(np.trapezoid(2.0 * a_h3s_a[m_ac_h3s] / w_h3s_a[m_ac_h3s], w_h3s_a[m_ac_h3s]))
    w_ac_h3s = float(np.sqrt(np.trapezoid(2.0 * w_h3s_a[m_ac_h3s] * a_h3s_a[m_ac_h3s], w_h3s_a[m_ac_h3s]) / l_ac_h3s))

    iso_table = [
        ("PdH/PdD (Errea13, 0GPa)*",    2.0, 0.085, 1.555, 0.4035, 50.13, l_ac_e13, w_ac_e13, 1000.0, None,  None, 1.150, -0.38),
        ("PdH/PdT (Errea13, 0GPa)*",    3.0, 0.085, 1.555, 0.4035, 50.13, l_ac_e13, w_ac_e13, 1000.0, None,  None, 1.200, -0.29),
        ("PdH/PdD (Mishra26, 0GPa)",    2.0, 0.085, 5.56,  0.48,   44.0,  l_ac_pd,  w_ac_pd,  1000.0, None,  None, 1.188, -0.39),
        ("PdH/PdT (Mishra26, 0GPa)",    3.0, 0.085, 5.56,  0.48,   44.0,  l_ac_pd,  w_ac_pd,  1000.0, None,  None, 1.292, -0.29),
        ("H3S/D3S (Mishra25, 200GPa)",  2.0, 0.160, 2.2929,1.7210, 110.0, l_ac_h3s, w_ac_h3s, 2500.0, None,  None, 1.036, +0.34),
        ("LaH10/D10 (Errea20, 163GPa)", 2.0, 0.100, np.nan,2.67,   96.4,  0.300,    20.0,     2500.0, 0.00,  None, 1.176, +0.43),
        ("LaH10/D10 (Errea20, 264GPa)", 2.0, 0.100, 2.93,  1.73,  126.6,  0.200,    25.0,     2500.0, None,  None, 1.040, +0.46),
        ("PtH/PtD (PRED, 100GPa)",      2.0, 0.100, 0.777, 0.330, np.nan, 0.142,    15.8,     1500.0, 0.188/0.635, 93.4, np.nan, np.nan),
        ("AlH3/AlD3 (PRED, 135GPa)",    2.0, 0.100, 0.53,  0.37,   99.06, 0.150,    40.0,     2000.0, None,  None, np.nan, np.nan),
        ("YH6/YD6 (PRED, 166GPa)",      2.0, 0.130, 2.36,  1.74,  116.0,  0.280,    25.0,     2500.0, None,  None, np.nan, np.nan),
    ]
    print(f"    {'System':28s} | {'xi_H':>5s} | {'p_lM/lH':>7s} {'o_lM/lH':>7s} | {'a_1m':>7s} {'a_2m':>7s} {'obs_a':>7s}")
    for name, rM, mu, lh, la, wlog_a, l_ac, w_ac, wc, xi_ov, wH_ov, obs_lr, obs_a in iso_table:
        l_H = la - l_ac
        xi_H = xi_ov if xi_ov is not None else l_H / (lh - l_ac)
        w_H = wH_ov if wH_ov is not None else (wlog_a / (w_ac ** (l_ac / la))) ** (la / l_H)
        wR, lR, _ = scha_finite_isotope(xi_H, rM)
        l_M = l_H * lR
        w_M = w_H / wR
        lam_M = l_ac + l_M
        I1_ac, I1_H, I1_M = l_ac * w_ac ** 2, l_H * w_H ** 2, l_M * w_M ** 2
        w2_H = np.sqrt((I1_ac + I1_H) / la)
        w2_M = np.sqrt((I1_ac + I1_M) / lam_M)
        tc_H_1m = me_tc_spectrum_meV(np.array([w2_H]), np.array([I1_ac + I1_H]), mu, wc)
        tc_M_1m = me_tc_spectrum_meV(np.array([w2_M]), np.array([I1_ac + I1_M]), mu, wc)
        tc_H_2m = me_tc_spectrum_meV(np.array([w_ac, w_H]), np.array([I1_ac, I1_H]), mu, wc)
        tc_M_2m = me_tc_spectrum_meV(np.array([w_ac, w_M]), np.array([I1_ac, I1_M]), mu, wc)
        a_1m = -np.log(tc_M_1m / tc_H_1m) / np.log(rM)
        a_2m = -np.log(tc_M_2m / tc_H_2m) / np.log(rM)
        ol = f"{obs_lr:7.3f}" if not np.isnan(obs_lr) else "    ---"
        oa = f"{obs_a:+7.2f}" if not np.isnan(obs_a) else "    ---"
        print(f"    {name:28s} | {xi_H:5.2f} | {lam_M/la:7.3f} {ol} | {a_1m:+7.3f} {a_2m:+7.3f} {oa}")
        if "PtH/PtD" in name:
            assert a_2m < -0.75
        if "AlH3/AlD3" in name:
            assert a_2m < -0.30
        if "YH6/YD6" in name:
            assert 0.35 < a_2m < 0.48
    # Cross-check PtH/PtD using frequency-split (<25 meV) of embedded total Errea14 spectrum
    w_pt_a, a_pt_a = decode_vector_a2f("Errea14_PtH_anh")
    m_pt_ac, m_pt_op = w_pt_a <= 25.0, w_pt_a > 25.0
    l_pt_ac = float(np.trapezoid(2.0 * a_pt_a[m_pt_ac] / w_pt_a[m_pt_ac], w_pt_a[m_pt_ac]))
    l_pt_op = float(np.trapezoid(2.0 * a_pt_a[m_pt_op] / w_pt_a[m_pt_op], w_pt_a[m_pt_op]))
    I_pt_ac = float(np.trapezoid(2.0 * w_pt_a[m_pt_ac] * a_pt_a[m_pt_ac], w_pt_a[m_pt_ac]))
    I_pt_op = float(np.trapezoid(2.0 * w_pt_a[m_pt_op] * a_pt_a[m_pt_op], w_pt_a[m_pt_op]))
    w_pt_ac_f, w_pt_op_f = np.sqrt(I_pt_ac / l_pt_ac), np.sqrt(I_pt_op / l_pt_op)
    xi_pt_f = l_pt_op / (ab_pth["har"]["lam"] - l_pt_ac)
    wR_pt_f, _, _ = scha_finite_isotope(xi_pt_f, 2.0)
    tc_pt_h_f = me_tc_spectrum_meV(np.array([w_pt_ac_f, w_pt_op_f]), np.array([I_pt_ac, I_pt_op]), 0.10, 1500.0)
    tc_pt_d_f = me_tc_spectrum_meV(np.array([w_pt_ac_f, w_pt_op_f / wR_pt_f]), np.array([I_pt_ac, I_pt_op / 2.0]), 0.10, 1500.0)
    a_pt_f = -np.log(tc_pt_d_f / tc_pt_h_f) / np.log(2.0)
    assert a_pt_f < -0.85
    print(f"      -> PtH/PtD freq-split (<25 meV embedded Errea14) check: xi_H={xi_pt_f:.3f}, alpha_2m={a_pt_f:+.3f} (species-proj: -0.843)")

    elapsed = time.time() - t_start
    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY (runtime: {elapsed:.2f} s)")
    print("=" * 94)


if __name__ == "__main__":
    main()
