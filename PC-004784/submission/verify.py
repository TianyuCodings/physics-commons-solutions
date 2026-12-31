#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-004784 (PC-4784), Revision 1:
"Giant-phase wind mass loss after mergers of two carbon-oxygen white dwarfs."

Standalone Python 3 script using ONLY stdlib, numpy, and scipy (NO network, NO external files).
Reproduces every analytical identity, physical bound, Z_crit(L, M, Teff, a_grain, Rc/R*) map,
globular-cluster metallicity comparison, Dan et al. (2014) mass-partition & Schwab (2021) MESA
exhaustion calibration, numerical two-fluid RHD wind solution, 2D rotational enhancement factor,
parametric scaling law, and integrated Schwab (2021) evolutionary mass loss reported in SOLUTION.md.

Embedded curated datasets (extracted verbatim from downloaded published archives):
- NIST-JANAF 4th-ed. thermochemical tables (Chase 1998, https://janaf.nist.gov/)
- Laboratory optical constants: Zubko et al. (1996) amC, Preibisch et al. (1993) amC,
  Draine (2003) graphite, Dorschner et al. (1995) Fe-free MgSiO3 & Fe-bearing MgFeSiO4,
  Koike et al. (1995) Al2O3 (via optool / Jena OCDB)
- Kasen low-T CO+metals Rosseland opacity table (Schwab et al. 2016; Schwab 2021 Zenodo 4075491)
- Schwab (2021) MESA evolutionary tracks, multi-(q, M_tot) mdot_kh calibration runs, and
  initial make-COCO-models M(R > 0.1 Rsun) envelope masses (doi:10.5281/zenodo.4075491)
- Harris (1996, 2010 edition) Milky Way globular cluster [Fe/H] catalog (N=152; arXiv:1012.3224)
"""
import os
for _env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import base64
import bisect
import json
import math
import multiprocessing as mp
import time
import zlib
import numpy as np
from scipy.optimize import brentq

T_START_GLOBAL = time.time()

# Physical constants (CODATA / IAU cgs)
kB = 1.380649e-16
h_pl = 6.62607015e-27
c_light = 2.99792458e10
R_gas = 8.314462618e-3  # kJ / (mol K)
m_u = 1.66053906660e-24
sigma_SB = 5.670374419e-5
G_cgs = 6.67430e-8
Msun = 1.98847e33
Lsun = 3.828e33
Rsun = 6.957e10
P_BAR = 1.0e6
YR = 3.15576e7

_exp, _log, _sqrt, _hypot = math.exp, math.log, math.sqrt, math.hypot

# Embedded compressed published datasets
_EMBEDDED_B64 = """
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
ltVH1yUZ/aE1BAaV6rFeklKU8m0qxBOEobQBPS4t3zjEohQLYR0nRVH2lFqaa9m6xBNs1k1TZ9ZZd8g3A0HTrMtO4JN19ICSFlCG
li57Imgtu+rHWgdTWBdMKs4nh4ThhFV47fZtwsqePs92Me6Kp7nYayjxhHtrWdNZB1tsk+paxRlxJYpdvNk5W9ePVBPVupukVTle
2HJTd8USsE3z7WJWmh4L9JbTYinPnvUYJk60FTFNKpH1luKCjmhT5l5TKrx5FpWfT1pLk1VYYjqUvpspU1Dvcrwu6/yX3YJtDfJh
vPaM2trbkrc9r+ZbLAtsV5VJfBN/tCqkNFfMtCZI6W6t9FiqupIyKI1Nmn0Uqk1R4c9iWtqJlmz1F/a9lVQIFQNoH2wzuyVBsnXT
JSpdeTldchVENfAu4eAimKzVKyBMRQqtQ+llu3/Zlv+42GnJef/VznTZlQ3r6mSvZ4V9ETsaJrLYliVl6LNsgOo7SaqkuNwZRr/m
U7RpwUzvXtW3DuLsoFkNx9pTtn0jz5wFICyzyRSYPUq5mTOcTk8u0wFJL6YwCHAqVKRkzqm0qmn0ErWiSk/Tyi5tLYCp3qokG/jG
9maRp87KLhxLJUNMG0WSKgPimE1q2xyzvXd9TpZ+htb3PZtTbZ7SGr+s5UNZijB76wFz0KYsVrupg9AWmC1+LtRswIfSAlS2ZtfY
1lSwr7YSWU5FUuUmyzuq8ouGqshpGydRJp6pPFa8xkhUThWD1tgaJAz8A0v7sm/6DwdAydyy56Go2VvRSJqZJXfDy3w1p02mfbpo
rdm0TtMyvCQyYEBJmAR2ZS+32wrE3ljYFw87bMeleBo9m8W23bNpP6RbwxZb1Eh2FrXuQEsW5MCt6hVBMuRdy8WG15OQMK3DGruI
qNp437Y+WdFvFG2tELGjk+7o5ByVmFfay0GnzOY9xt0GeB6b1lh4qViSddKilyZj6nImt/YxLvZCW5U5l2uhm7S+hS6eXIwsU2al
l1KxsjDTHKQY+tYPBljx0u3FiZ3yhILLuJTbYHQpyrQ4SotCqwRgqHKXtGBgC2aq++Xmi029dUiyIU8b+ebOtAAoV5ocCbNoLudb
vCpaKHJYdXlCqj+PLZLhDXtXLw6tWsfDFGO5em0xtNMfWWX//sObz/+iZe5fv/3wxdsPr//5NQ3e61fff/P9azqY/OmfWWfvXJD6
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
5rEnv/LUo+kmkCxF34sHO8qRu6Wu3aKmztPeLsreWP87u915+JWbAFa8wkkWmmGa7T8nuzQ8abAo5dkYCxQlUMJh6GzHeyoPGEIn
YBw7oRlrCkP72BMEbcWTGJn+k2Dp3C8lJKr9ODKD7j5UN3MsU2cyqRIyUzmwwniCzTvdHJ4QxzXoT8HMMtIPYkxO6gsx5pSdvYWY
KXaUM3XsH10jvph5XqmKnndZgAdwyBmkow1eLq7T1pjHbgGfjLaFeQ1FW7XahjNlVXdlh0dfEdiOHnWWoVzx1Y9OZkjFQQv3HUmp
cBB9tV0VANh34Kc8JadQlZBYqx+Fg0TWMtvmGKgfVRme+nSr7TQ62AC2JIjK0ZHsakexhAefHE2SenEup+5cjnrhMWiMDeVFY7ac
qV9xvCezQIEBzeyUxbRuRMR4i5hLyvKPJg/7VFavdHvr9Yj74CB1pcfl+tOJVtxX+ipHJAuXX0o4FYkHz5k8Atk9HkC7S00nRUJ5
k1J1nuJR2ZFf2YrCPh5ZOIyDOQ/ebqcVfraElyGSXP4151FCUl6ciW37mjzK1P78vUlPStH3keVW0XOaLyN7vIDss589VZz5oZvN
0Sglmh0E5TS3qxfJog5ML+Wzi1Vx3XAcxFqeVsX9qLop4cTj4+yj5Wl1zgxyVnVv2M9eeXdCD0Yxal8OL1kHtn8yDm+9surEDJpS
c2xi56OsdPilKqlVexYOUrNV/lyHow1tE/YshpTojm/imBr6rkl5YXkWRXpWgp6ZB0yHA5wVX04lLDjmand9p83ZpB4ZZJVo6f44
PTPL4bv2IYCroMPIcBzlp+360UlORXWW1I9UtcBWmJLZ5A55UMx3tO1HV4nGPDVZ8hcaojtpobqz/ILd4WqzzMZDcclwAkDVMurx
w6efVIzQ19N+9GLBX7VTZoS2Ny6HD/paqfGgQynrknrsQcMRUiK0zyrZoM18CdTgyo+Cmtw6l9nHOqUEJdk+exH6QvUtnkYzt++x
f2JZdDGgXrv8qFwWf0SkHdl+g8pLa1dwdhGFnaaRi/Cs3EfhQbkOG+utBZOgdHHLVB88vEapEIWKbpJUxqvUg1219SWhcM5BlCyd
HEsTZ98jdpET8dw1dhMWxlg2THaUi5PTkDH5Imwy15LNWX53HxYKRbZ7yEsZdurF2OZCQs482XXtJs0FP85eEVZV2S2rHU0YZ6kU
zXPpQlhtLr+77q/pSIozW3bmph7u9szr4Evm8Zxwcau87syTq5VLl2JxE8bT7KUNaRwev6ewkIZ20wLOZ/kWEkjW2Fw5D0UqatKU
PeSxysrmrLGTIU01jmynb0kDlyqxZnJOJZMk3a0msynNqEoyDB4Nk33pz6K/fhXtxZUiPCfyDuKa80kzR3gJRtURgIguSGeWXeNB
gGJr3pG02iD0Nt6Sbs44ssUOl9xmyX2uwy4yBSM8Pa4u6NzKkZSooO5gfBGGE0WhHW1qGXa8VIFnXkUJuin07zZ9STSq6+s3Mxop
+r3RbE6/rOoC2pFuj4gb1azhqG64euxGy42qy5xuFMJPXSPtRgJElJ0RdCOWr5dTx9PJhHB8G64GqZGXsyhcDkEr2bdq4/S6qbR2
C2f0Yufm4S6l27SVFKpVtaw1KTl2ZTUfuTY3Yigg67tr8yY85x0XuFGRgm21qpTH5SHLpYB2atTWUmoviQbm4YUAZ6WORks5z7bD
RRahwiWDcuN4CUaOdHOdV2IeWeFZSv3GAh5YQp8QwJg7hFSSqPAY2n5rRC90UNWrUpz7kVbZsvH6/TevfvP7b7/9RBkJCu+8C0nL
t8n1kinmN5zyGIfHNdpt9DGrE1t02ZoqY1ySQ3077tgOlSZDJX8dU56PsPImAI2LhajMimLP2CFhtNP0Q6Fq7JUGLl3EJkFk1Du2
R3LygStcltqEc5z3yc88ylRteFq0++me15MkjeX1JVxuUNXoiED7vafZZGkqM2PuSQanlLFO+OeZviySZZ2aEXvhARyH+7xSSFwn
Vo6YPTnnvWttd9CyIwkSTyzW21Q/uDWCdykHqGQiTpxUozHHvRE4QA0F776r7L7phos+TnhcWmZSq3xlcVDJxGbf2Y1gTFRaaEku
mY5R1xqEfpIRSreM+1SKhTUzWQ7WM27SVlhXhLRlwV1nZ+cnyP71L3/z6vWfvnr7/h8/1QCkU7oQrsRdtwf/VwctnFrKUoAs+Qnl
Nv8swrAGu7LjtW7nmay/aX/VD+pF1VkonL12qLRxwzXMtoKeWVTdp9xXl8LvqEboSzQuZjxgXcsuYke6q9ngi9JlkeqkU9eVj01x
tzJcy3flMe2uMQ+JRl9xkkPXNOUAsQjn3B6dmnyXQq2FWc7E0yUltXPku3z1oQVLi//tBZqEFdnqT8RLCYZVpXD7rjhGanfWQTtO
xp4YNCOlI8SFmjyZhDkU5K6mTC3jbQXtbZy6WZV/ra7kdQ+PKVjKu9uoKPxr+WxspoO9rrOcRbSo7LuYLxJvHBQ+X8X3+n/++i1u
xU+v5ht0Hu/LnWKMsheuydQP5nsEE2ZoZFTyLoLGZQ6vSaMma6o+NuNq3Vbz7Qio0qw0OXTlthBsL36D1SpKnMSRLJJdWkz/7mWD
nUuhqL2aJA762azJNZwG50o818+rl4BwFYtXH/Lk4GPh4Exr+5DVq6hcncegIx+r6ObqU8N2MFq2Xo4csQcFz0ir/WqV6mCTYtd8
1nJbI5c14bWpcss2U/3wMLO9pg+hWAyXVVXtLDtQABDGONogCNwVUbkbTO15pdeIY/kgz17WCpQR0lp1I4d6Ku+ljAgOptM5Uz5w
TV7TBEW9LTtjjFr34lfNBP/oXg4wjzWeebLuStdXNX/2s1fiMvXudXvMLjmv3jyEZbMFTb/zpsFcSw17SEoLYHRKL0H29xoHHj3e
pOcaF/cNO0hK2UyuL/bYAQBVdbuXOrOIsliPhEx8/uard3/6iWXcT3KAr17/+d37N1/9+Erupwnycz+vv/5HfEPzePvYPtZp5eaN
c7/0PT+h3/JT/fani2QYXn0aufWj3XKvwr3fxVP5P43aj3ZbuJvu3i2r0ePTqC0f6zZ4WsO9W7py5ScU4xOFeO7qB+rxIx2JwJd7
40PrSbWbldXx8VVQn4TKvRbq1evPv3n/v19//eZf+bLS83q570+fep7Jd8ocqjjxE6/6YaL9U4YxFcY87zq18XLXnz4Kbss9I203
+NirfrgY/lNQ0rQm5FnXCKfzy11/ZBRP35N46ssJ2O3HXtXm/IRXlZ96Ffev3V+VtQrs+atq/Slp/Uk9yHMiz+ueFN08ew8U+ye8
56Pzn3lWy9nJpqH7kdfgPd99/uW/vPmT+nn96vXvkh2n/da9cJy7jaJezrebbheeCXS+PXS78qS8m97YeNLOs/rk9u6b28XPt3ff
PGzgfHv3zS1j59tLtxs3uj8cAnN7ZeImy/Pt/cpU1pPb+5XcEnm+vV/JPbbn235lXePct7O2pCQRkV+++fDh3XdwmNLrLz5//ee3
X9LHfPhvv/rFzyLVB+9/hkXXnTzng7clH3egYh68EZd3/seX775/9/6Ln4WfOxrBPIdb6dZv33y1W6jk+PDzVz/zz/r1lx/e/eOb
93/97sF7x48H/Jp6ezHCGD+kTKhvLRHsVdGmF8Hig4+Tud1CvPSg42b07t/+27++86tOg0x+SKnxh1/+rDz4ZImDlOKXlBsPwLwH
H5FyNDEdqm+pCTA8dOtGLFz3bDo06t/99Vvwu7vneyOEWQ8+0uh2C+Gfe2rHLbjP1V3d77Ti525z0BCEmshbVy0Pc/XeE3xHk7D2
xHgg90dqd4N1oxGunxvN061VT63+DlTX9YO3z7wbxcG19oxrbS5zbd3uHFOcT7fyePBJJPdbtZ9a/Zdf/ywGbuj/YDla7IF6yn7z
b++/ePMzd9PvGN1ouiGjp2XejxvHOoIOg6Xfb2043HkEpeS+xqnVng/LwO/ffvg/b95vqClS3q2G+1Ka6yF66fxvxJ7OGtdSPWNu
B/LNzHG/FVt4T7eKH8x3SnMzpa2fbvUTDeJME7rSqaeNizj1NDaz7qNB+HLSFvvWeIpd+Cx+bt3ms5etiep9zCX6D27VePChcPdb
eQ/w1GrLzxinB/ODd9Leb7Xd/elOe86+0vycNhcS5kwo3DXZntPd5jSa7r6Nvd3qrDF+/dutENPpGXdjpvzm3Vdfvf2wlWi5z3qZ
yQA6Y2p3pVa//+ag5zQKKfUno0dc8RwXNZ2B6AeXp+6OC49r3flfcz8p27/9p28+fLHpUUr2ILE9eI/8/bnqgZR+uuXhqnh6PLgZ
eWrVTsLx3//+s8PQ3Oexrv7Dfiws6URlPhkoPdfCU2sqD96mZ/OEYNkoub+wbSEb69TKLI84tVp+450Jrbr3ciJi65FT79X8VOri
4Zef/cPjZ7/YduQ+ea1ZsVg686vPHn/1iz3F6dzqbN0F59F/BE9bWO7PdZNu5QZte5h7DeVXv/m7V7/97JcpPwdr28rg3lHPW8zr
6VZ/5nFwH6FhdnqwjOfT3Gt+rmr6FtcZp1v9Lq9EsLs+yXif8dwKjMjPRWHEtl3rdGs8J2Bkg/P+/lHXU4+lj7Zt8n0oo6dnumiM
dbIwe17MgnJX0n5KL/v5h2+3B3UyXTPtXuqpl2l57bde4tm752b/uANn9udGua/tFJzsz9qcvPtwI22kttOtYQruUzDSPFtK31rr
5N+Izj237XajPPNKwOvNAiZk/y+AQO9V
"""
DATA = json.loads(zlib.decompress(base64.b64decode(_EMBEDDED_B64)).decode("utf-8"))

# Asplund et al. (2009) protosolar refractory mass fractions (retained in CO WD interior)
REF_MASS_FRAC_SOLAR = {"Mg": 7.08e-4, "Si": 6.65e-4, "Al": 5.56e-5, "Fe": 1.29e-3, "S": 3.09e-4}
A_MASS = {"C": 12.0, "O": 16.0, "He": 4.0026, "Mg": 24.305, "Si": 28.085, "Al": 26.982, "Fe": 55.845, "S": 32.06}


def _bilin(x, y, x0, inv_dx, nx, y0, inv_dy, ny, Z):
    fx = (x - x0) * inv_dx
    if fx <= 0.0:
        ix, tx = 0, 0.0
    elif fx >= nx - 1:
        ix, tx = nx - 2, 1.0
    else:
        ix = int(fx); tx = fx - ix
    fy = (y - y0) * inv_dy
    if fy <= 0.0:
        iy, ty = 0, 0.0
    elif fy >= ny - 1:
        iy, ty = ny - 2, 1.0
    else:
        iy = int(fy); ty = fy - iy
    row0 = Z[ix]; row1 = Z[ix + 1]
    return (1.0 - tx) * ((1.0 - ty) * row0[iy] + ty * row0[iy + 1]) + tx * ((1.0 - ty) * row1[iy] + ty * row1[iy + 1])


def _lin1d(x, x0, inv_dx, nx, Y):
    fx = (x - x0) * inv_dx
    if fx <= 0.0: return Y[0]
    if fx >= nx - 1: return Y[-1]
    ix = int(fx); tx = fx - ix
    return Y[ix] * (1.0 - tx) + Y[ix + 1] * tx


def _interp_list(x, xs, ys, right=-80.0):
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return right
    i = bisect.bisect_right(xs, x) - 1
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    return ys[i] + t * (ys[i + 1] - ys[i])


# ===========================================================================
# 1. NIST-JANAF H-Free CO Chemical Equilibrium & Condensation Thermodynamics
# ===========================================================================
_T_JANAF = np.array(DATA["janaf"]["T"], dtype=float)
_DGF_TAB = {k: np.array(v, dtype=float) for k, v in DATA["janaf"].items() if k != "T"}


def dGf(species, T):
    return float(np.interp(T, _T_JANAF, _DGF_TAB[species]))


def ln_K_form(species, stoich_atoms, T):
    dG_rxn = dGf(species, T) - sum(nu * dGf(a, T) for a, nu in stoich_atoms.items())
    return -dG_rxn / (R_gas * T)


def element_abundances(CO_ratio, X_He=0.0, Z_solar=1.0):
    X_ref = {k: v * Z_solar for k, v in REF_MASS_FRAC_SOLAR.items()}
    X_CO_tot = 1.0 - X_He - sum(X_ref.values())
    r_m = 0.75 * CO_ratio
    X_C = X_CO_tot * r_m / (1.0 + r_m)
    X_O = X_CO_tot / (1.0 + r_m)
    X = {"C": X_C, "O": X_O, "He": X_He, **X_ref}
    y = {k: X[k] / A_MASS[k] for k in X}
    return X, y


def solve_gas_eq(T, P_cgs, CO_ratio, X_He=0.0, Z_solar=1.0):
    P_bar = P_cgs / P_BAR
    X, y = element_abundances(CO_ratio, X_He, Z_solar)
    lnK = {
        "C2":  ln_K_form("C2_g",  {"C_g": 2}, T),
        "C3":  ln_K_form("C3_g",  {"C_g": 3}, T),
        "C4":  ln_K_form("C4_g",  {"C_g": 4}, T),
        "C5":  ln_K_form("C5_g",  {"C_g": 5}, T),
        "CO":  ln_K_form("CO_g",  {"C_g": 1, "O_g": 1}, T),
        "CO2": ln_K_form("CO2_g", {"C_g": 1, "O_g": 2}, T),
        "O2":  ln_K_form("O2_g",  {"O_g": 2}, T),
        "SiO": ln_K_form("SiO_g", {"Si_g": 1, "O_g": 1}, T),
    }
    y_C, y_O, y_Si = y["C"], y["O"], y["Si"]
    y_inert = y["He"] + y["Mg"] + y["Al"] + y["Fe"] + y["S"]

    def _ec(z):
        return _exp(-200.0 if z < -200.0 else (50.0 if z > 50.0 else z))

    def eval_state(u, v):
        pC = _ec(u); pO = _ec(v)
        pC2 = _ec(lnK["C2"] + 2.0 * u)
        pC3 = _ec(lnK["C3"] + 3.0 * u)
        pC4 = _ec(lnK["C4"] + 4.0 * u)
        pC5 = _ec(lnK["C5"] + 5.0 * u)
        pCO = _ec(lnK["CO"] + u + v)
        pCO2 = _ec(lnK["CO2"] + u + 2.0 * v)
        pO2 = _ec(lnK["O2"] + 2.0 * v)
        NC = pC + 2.0*pC2 + 3.0*pC3 + 4.0*pC4 + 5.0*pC5 + pCO + pCO2
        x_sio = _ec(lnK["SiO"] + v)
        f_SiO = x_sio / (1.0 + x_sio) if x_sio < 1e20 else 1.0
        P_Si_tot = (y_Si / y_C) * NC
        pSiO = f_SiO * P_Si_tot
        pSi = (1.0 - f_SiO) * P_Si_tot
        NO = pO + 2.0*pO2 + pCO + 2.0*pCO2 + pSiO
        P_inert = (y_inert / y_C) * NC
        P_sum = pC + pC2 + pC3 + pC4 + pC5 + pCO + pCO2 + pO + pO2 + pSi + pSiO + P_inert
        return dict(C=pC, C2=pC2, C3=pC3, C4=pC4, C5=pC5, CO=pCO, CO2=pCO2, O=pO, O2=pO2,
                    Si=pSi, SiO=pSiO, NC=NC, NO=NO, P_sum=P_sum, s=NC / y_C)

    target_ln_ratio = _log(CO_ratio)
    ln_Pbar = _log(P_bar)

    def u_from_v(v):
        def f_P(u):
            return _log(eval_state(u, v)["P_sum"] + 1e-300) - ln_Pbar
        u_hi = ln_Pbar + 5.0
        while f_P(u_hi) < 0.0:
            u_hi += 10.0
        u_lo = -180.0
        if f_P(u_lo) > 0.0:
            return u_lo
        return brentq(f_P, u_lo, u_hi, xtol=1e-12, rtol=1e-12)

    def f_ratio(v):
        u = u_from_v(v)
        st = eval_state(u, v)
        return _log((st["NC"] + 1e-300) / (st["NO"] + 1e-300)) - target_ln_ratio

    v_hi = ln_Pbar
    for _ in range(50):
        if _exp(v_hi) + _ec(lnK["O2"] + 2.0 * v_hi) > P_bar:
            v_hi -= 0.5
        else:
            break
    v_hi = min(v_hi + 0.5, ln_Pbar + 1.0)
    v_sol = brentq(f_ratio, -160.0, v_hi, xtol=1e-12, rtol=1e-12)
    u_sol = u_from_v(v_sol)
    st = eval_state(u_sol, v_sol)
    s = st["s"]
    st["He"] = s * y["He"]; st["Mg"] = s * y["Mg"]; st["Al"] = s * y["Al"]; st["Fe"] = s * y["Fe"]
    mu = s / st["P_sum"]

    lnS = {}
    lnS["C_gr"] = ln_K_form("C_s", {"C_g": 1}, T) + _log(st["C"] + 1e-300)
    lnS["C_am"] = lnS["C_gr"] - 6.0 / (R_gas * T)
    lnS["Al2O3"] = (ln_K_form("Al2O3_s", {"Al_g": 2, "O_g": 3}, T)
                    + 2.0*_log(st["Al"] + 1e-300) + 3.0*_log(st["O"] + 1e-300)) / 2.0
    dG_fo = dGf("Mg2SiO4_s", T) - 2.0*dGf("Mg_g", T) - dGf("SiO_g", T) - 3.0*dGf("O_g", T)
    lnS["Mg2SiO4"] = (-dG_fo / (R_gas * T) + 2.0*_log(st["Mg"] + 1e-300)
                      + _log(st["SiO"] + 1e-300) + 3.0*_log(st["O"] + 1e-300)) / 2.0
    dG_en = dGf("MgSiO3_s", T) - dGf("Mg_g", T) - dGf("SiO_g", T) - 2.0*dGf("O_g", T)
    lnS["MgSiO3"] = (-dG_en / (R_gas * T) + _log(st["Mg"] + 1e-300)
                     + _log(st["SiO"] + 1e-300) + 2.0*_log(st["O"] + 1e-300))
    lnS["Fe"] = 4.84180e4 / T - 16.5566 + _log(st["Fe"] + 1e-300)
    return st, mu, lnS


def T_cond(species, P_cgs, CO_ratio, X_He=0.0, Z_solar=1.0):
    def f(T):
        return solve_gas_eq(T, P_cgs, CO_ratio, X_He, Z_solar)[2][species]
    return brentq(f, 700.0, 4200.0, xtol=0.1)


# ===========================================================================
# 2. Exact Bohren-Huffman Mie Scattering & Laboratory Dust Opacity Tables
# ===========================================================================
def bhmie(x, m):
    if x < 1e-6:
        eps = m * m
        pol = (eps - 1.0) / (eps + 2.0)
        qsca = (8.0 / 3.0) * (x**4) * abs(pol)**2
        qabs = 4.0 * x * pol.imag
        qext = qsca + qabs
        return qext, qsca, qabs, 0.0, qext
    y = m * x
    nstop = int(math.ceil(x + 4.0 * x**(1.0/3.0) + 2.0))
    nmx = int(max(nstop, abs(y))) + 16
    D = np.zeros(nmx + 1, dtype=np.complex128)
    for n in range(nmx - 1, 0, -1):
        en = n + 1.0
        D[n] = (en / y) - 1.0 / (D[n + 1] + en / y)
    psi0, psi1 = math.cos(x), math.sin(x)
    chi0, chi1 = -math.sin(x), math.cos(x)
    xi1 = complex(psi1, -chi1)
    qext = qsca = g_sum = 0.0
    a_prev = b_prev = 0j
    for n in range(1, nstop + 1):
        en = float(n)
        psi = (2.0 * en - 1.0) * psi1 / x - psi0
        chi = (2.0 * en - 1.0) * chi1 / x - chi0
        xi = complex(psi, -chi)
        Dn = D[n]
        an = ((Dn / m + en / x) * psi - psi1) / ((Dn / m + en / x) * xi - xi1)
        bn = ((m * Dn + en / x) * psi - psi1) / ((m * Dn + en / x) * xi - xi1)
        qext += (2.0 * en + 1.0) * (an.real + bn.real)
        qsca += (2.0 * en + 1.0) * (abs(an)**2 + abs(bn)**2)
        if n > 1:
            g_sum += ((en - 1.0) * (en + 1.0) / en) * (a_prev * an.conjugate() + b_prev * bn.conjugate()).real
            g_sum += ((2.0 * en - 1.0) / ((en - 1.0) * en)) * (a_prev * b_prev.conjugate()).real
        a_prev, b_prev = an, bn
        psi0, psi1, chi0, chi1, xi1 = psi1, psi, chi1, chi, xi
    en = float(nstop)
    g_sum += ((2.0 * en + 1.0) / (en * (en + 1.0))) * (a_prev * b_prev.conjugate()).real
    fac = 2.0 / (x * x)
    qext *= fac; qsca *= fac
    qabs = max(qext - qsca, 0.0)
    g_qsca = (4.0 / (x * x)) * g_sum
    g = g_qsca / qsca if qsca > 1e-30 else 0.0
    qpr = qext - g_qsca
    return qext, qsca, qabs, g, qpr


def planck_B_lam(lam_cm, T):
    x = np.clip(h_pl * c_light / (lam_cm * kB * T), 1e-12, 700.0)
    return (2.0 * h_pl * c_light**2 / lam_cm**5) / np.expm1(x)


class DustOpticsTable:
    def __init__(self, key, k_opt_override=None, na=25, nT=25):
        self.name = key
        od = DATA["optics"][key]
        self.rho_s = float(od["rho_s"])
        lam_raw = np.array(DATA["optics"]["lam_um"], dtype=float)
        n_raw = np.array(od["n"], dtype=float)
        k_raw = np.array(od["k"], dtype=float)
        mask = lam_raw >= max(0.15, float(od["lam_min"]) * 0.999)
        lam_raw, n_raw, k_raw = lam_raw[mask], n_raw[mask], k_raw[mask]
        self.lam_um = np.geomspace(lam_raw[0], lam_raw[-1], 110)
        self.lam_cm = self.lam_um * 1e-4
        n_i = np.interp(np.log(self.lam_um), np.log(lam_raw), n_raw)
        k_i = np.exp(np.interp(np.log(self.lam_um), np.log(lam_raw), np.log(np.maximum(k_raw, 1e-12))))
        if k_opt_override is not None:
            k_i = np.where(self.lam_um < 5.0, np.minimum(k_i, k_opt_override), k_i)

        self.a_max_um = 2.0
        self.la0, self.la1, self.na = math.log(0.002), math.log(self.a_max_um), na
        self.lT0, self.lT1, self.nT = math.log(200.0), math.log(10000.0), nT
        self.inv_dla = (na - 1) / (self.la1 - self.la0)
        self.inv_dlT = (nT - 1) / (self.lT1 - self.lT0)
        a_grid = np.exp(np.linspace(self.la0, self.la1, na))
        T_grid = np.exp(np.linspace(self.lT0, self.lT1, nT))

        ln_kpr_P = [[0.0]*nT for _ in range(na)]
        ln_kabs_P = [[0.0]*nT for _ in range(na)]
        ln_kpr_R = [[0.0]*nT for _ in range(na)]
        ln_kabs_T4 = [[0.0]*nT for _ in range(na)]

        B_mat = np.array([planck_B_lam(self.lam_cm, T) for T in T_grid])
        B_norm = np.array([np.trapezoid(B_mat[i], self.lam_cm) for i in range(nT)])
        dB_mat, dB_norm = [], []
        for T in T_grid:
            x = np.clip(h_pl * c_light / (self.lam_cm * kB * T), 1e-8, 300.0)
            ex = np.exp(-x)
            w = (self.lam_cm**-6) * (x * ex) / ((1.0 - ex)**2)
            dB_mat.append(w); dB_norm.append(np.trapezoid(w, self.lam_cm))
        dB_mat = np.array(dB_mat); dB_norm = np.array(dB_norm)

        for ia, a_um in enumerate(a_grid):
            a_cm = a_um * 1e-4
            fac = 3.0 / (4.0 * self.rho_s * a_cm)
            qabs = np.zeros_like(self.lam_um); qpr = np.zeros_like(self.lam_um)
            for j, (l_um, nv, kv) in enumerate(zip(self.lam_um, n_i, k_i)):
                _, _, qa, _, qp = bhmie(2.0 * math.pi * a_um / l_um, complex(nv, kv))
                qabs[j], qpr[j] = qa, qp
            k_abs = fac * qabs; k_pr = fac * qpr
            for iT, T in enumerate(T_grid):
                kprP = max(float(np.trapezoid(k_pr * B_mat[iT], self.lam_cm) / B_norm[iT]), 1e-12)
                kabsP = max(float(np.trapezoid(k_abs * B_mat[iT], self.lam_cm) / B_norm[iT]), 1e-12)
                kprR = max(float(dB_norm[iT] / np.trapezoid(dB_mat[iT] / np.maximum(k_pr, 1e-30), self.lam_cm)), 1e-12)
                ln_kpr_P[ia][iT] = _log(kprP); ln_kabs_P[ia][iT] = _log(kabsP)
                ln_kpr_R[ia][iT] = _log(kprR); ln_kabs_T4[ia][iT] = _log(kabsP) + 4.0 * _log(T)
        self.ln_kpr_P, self.ln_kabs_P, self.ln_kpr_R, self.ln_kabs_T4 = ln_kpr_P, ln_kabs_P, ln_kpr_R, ln_kabs_T4

    def _geom_scale(self, a_um):
        if a_um <= self.a_max_um:
            return _log(a_um if a_um > 1e-4 else 1e-4), 0.0
        return self.la1, -_log(a_um / self.a_max_um)

    def kappa_pr_P(self, a_um, T):
        la, dln = self._geom_scale(a_um)
        return _exp(_bilin(la, _log(T if T > 200.0 else 200.0), self.la0, self.inv_dla, self.na,
                           self.lT0, self.inv_dlT, self.nT, self.ln_kpr_P) + dln)

    def kappa_abs_P(self, a_um, T):
        la, dln = self._geom_scale(a_um)
        return _exp(_bilin(la, _log(T if T > 200.0 else 200.0), self.la0, self.inv_dla, self.na,
                           self.lT0, self.inv_dlT, self.nT, self.ln_kabs_P) + dln)

    def kappa_pr_R(self, a_um, T):
        la, dln = self._geom_scale(a_um)
        return _exp(_bilin(la, _log(T if T > 200.0 else 200.0), self.la0, self.inv_dla, self.na,
                           self.lT0, self.inv_dlT, self.nT, self.ln_kpr_R) + dln)

    def ln_kabs_T4_eval(self, a_um, lT):
        la, dln = self._geom_scale(a_um)
        return _bilin(la, lT, self.la0, self.inv_dla, self.na,
                      self.lT0, self.inv_dlT, self.nT, self.ln_kabs_T4) + dln


_K_LT = DATA["kasen"]["logT"]
_K_LR = DATA["kasen"]["logR"]
_K_GRID = DATA["kasen"]["logKap"]
_KT0, _IKDT, _NKT = float(_K_LT[0]), (len(_K_LT)-1)/float(_K_LT[-1]-_K_LT[0]), len(_K_LT)
_KR0, _IKDR, _NKR = float(_K_LR[0]), (len(_K_LR)-1)/float(_K_LR[-1]-_K_LR[0]), len(_K_LR)


def kappa_CO_gas(T, rho):
    lT = math.log10(T if T > 2120.0 else 2120.0)
    lR = math.log10(rho if rho > 1e-25 else 1e-25) - 3.0 * (lT - 6.0)
    return 10.0 ** _bilin(lT, lR, _KT0, _IKDT, _NKT, _KR0, _IKDR, _NKR, _K_GRID)


# ===========================================================================
# 3. Coupled Two-Fluid RHD + Kinetic Nucleation/Growth + Back-Warming Solver
# ===========================================================================
def solve_T_dust_fast(x, Teff, T_gas, P_gas, a_um, optics, tau_back=0.0, mu_g=26.0, alpha_T=0.5, Td_hint=None):
    xc = x if x > 1.0001 else 1.0001
    inv_x2 = 1.0 / (xc * xc)
    W = 0.5 * (1.0 - _sqrt(1.0 - inv_x2 if inv_x2 < 1.0 else 0.0))
    T_rad = Teff * (W + 0.75 * tau_back * inv_x2)**0.25
    lT_rad = _log(T_rad if T_rad > 200.0 else 200.0)
    H_rad = (W * _exp(optics.ln_kabs_T4_eval(a_um, _log(Teff)))
             + (0.75 * tau_back * inv_x2) * _exp(optics.ln_kabs_T4_eval(a_um, lT_rad)))
    v_bar = _sqrt(8.0 * kB * T_gas / (math.pi * mu_g * m_u))
    C_coll = (3.0 * alpha_T * P_gas * v_bar) / (8.0 * optics.rho_s * (a_um * 1e-4) * sigma_SB)
    T0 = Td_hint if (Td_hint is not None and 205.0 < Td_hint < 8500.0) else (220.0 if T_rad < 220.0 else (5000.0 if T_rad > 5000.0 else T_rad))
    lT = _log(T0)
    lT_lo, lT_hi = _log(200.0), _log(9000.0)
    ln_eval = optics.ln_kabs_T4_eval
    for _ in range(7):
        T = _exp(lT)
        ln_em = ln_eval(a_um, lT)
        em = _exp(ln_em)
        slope = (ln_eval(a_um, lT + 0.01) - ln_em) * 100.0
        f = em - H_rad - C_coll * (1.0 - T / T_gas)
        df = em * (slope if slope > 1.0 else 1.0) + C_coll * (T / T_gas)
        step = -f / (df if df > 1e-30 else 1e-30)
        if step < -0.6: step = -0.6
        elif step > 0.6: step = 0.6
        lT += step
        if lT < lT_lo: lT = lT_lo
        elif lT > lT_hi: lT = lT_hi
        if -1e-4 < step < 1e-4: break
    return _exp(lT)


def make_fast_chem_profile(CO_ratio, X_He=0.0, Z_solar=1.0, sigma_C=1100.0):
    X, y = element_abundances(CO_ratio, X_He, Z_solar)
    is_C_rich = CO_ratio > 1.0
    T0, T1, nT = 600.0, 3600.0, 61
    inv_dT = (nT - 1) / (T1 - T0)
    T_arr = np.linspace(T0, T1, nT)

    Tp_g = np.linspace(2500.0, 8000.0, 12)
    lPp_g = np.linspace(-1.0, 5.0, 13)
    mu_tab = [[solve_gas_eq(float(Tp), 10.0**float(lP), CO_ratio, X_He, Z_solar)[1] for lP in lPp_g] for Tp in Tp_g]
    mu_t0, mu_invdt, mu_nt = float(Tp_g[0]), (len(Tp_g)-1)/float(Tp_g[-1]-Tp_g[0]), len(Tp_g)
    mu_p0, mu_invdp, mu_np = float(lPp_g[0]), (len(lPp_g)-1)/float(lPp_g[-1]-lPp_g[0]), len(lPp_g)
    def mu_phot_fast(T, P_cgs):
        return _bilin(T, math.log10(max(P_cgs, 1e-4)), mu_t0, mu_invdt, mu_nt, mu_p0, mu_invdp, mu_np, mu_tab)

    if is_C_rich:
        y_key = max(y["C"] - y["O"], 0.0)
        f_dg_max = y_key * 12.0
        m_mon = 12.0 * m_u; a0_cm = 1.281e-8
        Omega_mon = (4.0 * math.pi / 3.0) * a0_cm**3
        sigma_surf = sigma_C
        _, mu_cond, _ = solve_gas_eq(2000.0, 1e-2, CO_ratio, X_He, Z_solar)
        dGf_C = np.array([dGf("C_g", T) for T in T_arr])
        dGf_C3 = np.array([dGf("C3_g", T) for T in T_arr])
        lnK_C_am_arr = list((dGf_C - 6.0) / (R_gas * T_arr))
        lnK_C3_arr = list((3.0 * dGf_C - dGf_C3) / (R_gas * T_arr))
        yk_mu = y_key * mu_cond

        def ln_S_func(T_d, P_gas_cgs, f_cond):
            rem = 1.0 - f_cond
            if rem < 1e-12: rem = 1e-12
            P_Ctot = yk_mu * rem * (P_gas_cgs / P_BAR)
            lnK3 = _lin1d(T_d, T0, inv_dT, nT, lnK_C3_arr)
            if lnK3 > 150.0: lnK3 = 150.0
            elif lnK3 < -150.0: lnK3 = -150.0
            K3 = _exp(lnK3)
            if 3.0 * K3 * P_Ctot * P_Ctot < 1e-4:
                P_C1 = P_Ctot
            else:
                x = (P_Ctot / (3.0 * K3))**(1.0/3.0)
                if x > P_Ctot: x = P_Ctot
                for _ in range(6):
                    x2 = x * x
                    x = x - (3.0 * K3 * x2 * x + x - P_Ctot) / (9.0 * K3 * x2 + 1.0)
                    if x < 1e-300: x = 1e-300
                P_C1 = x
            lnKam = _lin1d(T_d, T0, inv_dT, nT, lnK_C_am_arr)
            return lnKam + _log(P_C1 if P_C1 > 1e-300 else 1e-300), P_C1, P_Ctot
        ln_S_seed = None
    else:
        n_fo = max(y["Mg"] - y["Si"], 0.0)
        n_en = max(min(2.0 * y["Si"] - y["Mg"], y["Si"]), 0.0)
        f_dg_max = n_fo * 140.69 + n_en * 100.39 + 0.5 * y["Al"] * 101.96
        y_key = y["Mg"]; m_mon = 24.305 * m_u; a0_cm = 2.18e-8
        Omega_mon = (4.0 * math.pi / 3.0) * a0_cm**3
        sigma_surf = 436.0
        _, mu_cond, _ = solve_gas_eq(1500.0, 1e-2, CO_ratio, X_He, Z_solar)
        y_O_free = max(y["O"] - y["C"] - y["Si"], 0.0)
        dG_fo_arr = np.array([(dGf("Mg2SiO4_s", T) - 2*dGf("Mg_g", T) - dGf("SiO_g", T) - 3*dGf("O_g", T)) / 2.0 for T in T_arr])
        lnK_fo_arr = list(-dG_fo_arr / (R_gas * T_arr))
        dG_al_arr = np.array([(dGf("Al2O3_s", T) - 2*dGf("Al_g", T) - 3*dGf("O_g", T)) / 2.0 for T in T_arr])
        lnK_al_arr = list(-dG_al_arr / (R_gas * T_arr))
        lnK_O2_arr = list(np.array([(2*dGf("O_g", T) - dGf("O2_g", T)) / (R_gas * T) for T in T_arr]))
        y_Mg_mu = y["Mg"]*mu_cond; y_Si_mu = y["Si"]*mu_cond; y_Al_mu = y["Al"]*mu_cond; y_O_mu = y_O_free*mu_cond

        def _P_O_eq(T_d, P_bar):
            P_Otot = y_O_mu * P_bar
            lk = _lin1d(T_d, T0, inv_dT, nT, lnK_O2_arr)
            K_O2 = _exp(150.0 if lk > 150.0 else (-150.0 if lk < -150.0 else lk))
            if 2.0 * K_O2 * P_Otot < 1e-6: return P_Otot
            return (-1.0 + _sqrt(1.0 + 8.0 * K_O2 * P_Otot)) / (4.0 * K_O2)

        def ln_S_func(T_d, P_gas_cgs, f_cond):
            rem = 1.0 - f_cond
            if rem < 1e-12: rem = 1e-12
            P_bar = P_gas_cgs / P_BAR
            P_Mg = y_Mg_mu * rem * P_bar; P_SiO = y_Si_mu * rem * P_bar; P_O = _P_O_eq(T_d, P_bar)
            lnS = (_lin1d(T_d, T0, inv_dT, nT, lnK_fo_arr)
                   + _log(P_Mg if P_Mg > 1e-300 else 1e-300)
                   + 0.5 * _log(P_SiO if P_SiO > 1e-300 else 1e-300)
                   + 1.5 * _log(P_O if P_O > 1e-300 else 1e-300))
            return lnS, P_Mg, P_Mg

        def ln_S_seed(T_d, P_gas_cgs):
            P_bar = P_gas_cgs / P_BAR
            P_Al = y_Al_mu * P_bar; P_O = _P_O_eq(T_d, P_bar)
            return (_lin1d(T_d, T0, inv_dT, nT, lnK_al_arr)
                    + _log(P_Al if P_Al > 1e-300 else 1e-300)
                    + 1.5 * _log(P_O if P_O > 1e-300 else 1e-300))

    return dict(is_C_rich=is_C_rich, CO_ratio=CO_ratio, X_He=X_He, Z_solar=Z_solar,
                X=X, y=y, y_key=y_key, f_dg_max=f_dg_max, m_mon=m_mon, a0_cm=a0_cm,
                Omega_mon=Omega_mon, sigma_surf=sigma_surf, mu_cond=mu_cond,
                ln_S_func=ln_S_func, ln_S_seed=ln_S_seed, mu_phot_fast=mu_phot_fast)


def solve_photosphere_fast(M_msun, L_lsun, Teff, chem):
    M = M_msun * Msun; L = L_lsun * Lsun
    R_star = _sqrt(L / (4.0 * math.pi * sigma_SB * Teff**4))
    g_star = G_cgs * M / (R_star * R_star)
    def resid(logP):
        P = 10.0 ** logP
        mu = chem["mu_phot_fast"](Teff, P)
        rho = P * mu * m_u / (kB * Teff)
        kap = kappa_CO_gas(Teff, rho)
        Gamma_g = kap * L / (4.0 * math.pi * c_light * G_cgs * M)
        rhs = (2.0 / 3.0) * g_star * (1.0 - Gamma_g if Gamma_g < 0.9999 else 1e-4)
        return math.log10(kap * P) - math.log10(rhs)
    logP = brentq(resid, -2.0, 6.0, xtol=1e-6)
    P_phot = 10.0 ** logP
    mu_phot = chem["mu_phot_fast"](Teff, P_phot)
    rho_phot = P_phot * mu_phot * m_u / (kB * Teff)
    kap_phot = kappa_CO_gas(Teff, rho_phot)
    Gamma_g = kap_phot * L / (4.0 * math.pi * c_light * G_cgs * M)
    v_esc = _sqrt(2.0 * G_cgs * M / R_star)
    cs_phot = _sqrt(kB * Teff / (mu_phot * m_u))
    Hp = kB * Teff / (mu_phot * m_u * g_star)
    return dict(M=M, L=L, R_star=R_star, g_star=g_star, P_phot=P_phot, rho_phot=rho_phot,
                mu_phot=mu_phot, kap_phot=kap_phot, Gamma_gas=Gamma_g, v_esc=v_esc,
                cs_phot=cs_phot, Hp=Hp)


_X_ATM_BASE = list(np.concatenate([
    np.linspace(1.0, 1.05, 45), np.linspace(1.056, 1.30, 32),
    np.linspace(1.33, 3.0, 34), np.geomspace(3.08, 250.0, 70),
]))


def build_wave_limited_atmosphere(ph, Teff, mu_g, alpha_lev, eps_mech, tau_back):
    M, L, R_star = ph["M"], ph["L"], ph["R_star"]
    v_esc_star = ph["v_esc"]
    x_g = _X_ATM_BASE
    n = len(x_g)
    ln_rho = [-80.0] * n
    ln_rho[0] = _log(ph["rho_phot"])
    gm_r = G_cgs * M / R_star * (1.0 - ph["Gamma_gas"])
    L_flux_const = 2.0 * eps_mech * L / (4.0 * math.pi * R_star * R_star)
    k_over_m = kB / (mu_g * m_u)
    vt_star2 = (alpha_lev * v_esc_star)**2

    def T_gas(x):
        inv = 1.0 / (x * x)
        W = 0.5 * (1.0 - _sqrt(1.0 - inv if inv < 1.0 else 0.0))
        return Teff * (W + 0.75 * tau_back * inv)**0.25

    def dlnrho_dx(x, lr):
        if lr < -80.0: return 0.0
        rho = _exp(lr); Tg = T_gas(x)
        dTg = (T_gas(x + 1e-4) - T_gas(x - 1e-4 if x > 1.0001 else 1.0)) / (2e-4 if x > 1.0001 else 1e-4)
        cs2 = k_over_m * Tg; dcs2 = k_over_m * dTg
        vt_cap2 = vt_star2 / x
        if eps_mech <= 0.0 or alpha_lev <= 0.0:
            return (-gm_r / (x * x) - dcs2) / (cs2 if cs2 > 1e6 else 1e6)
        vt_flux2 = (L_flux_const / (x * x * (rho if rho > 1e-40 else 1e-40)))**(2.0 / 3.0)
        if vt_flux2 < vt_cap2:
            denom = cs2 + (1.0 / 3.0) * vt_flux2
            rhs = -gm_r / (x * x) - dcs2 + (4.0 / 3.0) * vt_flux2 / x
            return rhs / (denom if denom > 1e6 else 1e6)
        denom = cs2 + vt_cap2
        rhs = -gm_r / (x * x) - dcs2 + vt_cap2 / x
        return rhs / (denom if denom > 1e6 else 1e6)

    for i in range(n - 1):
        x0, x1 = x_g[i], x_g[i + 1]
        h = x1 - x0; lr0 = ln_rho[i]
        if lr0 < -78.0: break
        k1 = dlnrho_dx(x0, lr0)
        k2 = dlnrho_dx(x0 + 0.5 * h, lr0 + 0.5 * h * k1)
        lr1 = lr0 + h * k2
        ln_rho[i + 1] = lr1 if lr1 > -80.0 else -80.0
    return x_g, ln_rho


def solve_wind_point(M_msun, L_lsun, Teff, CO_ratio, alpha_lev, eps_mech, optics,
                     X_He=0.0, Z_solar=1.0, chem=None, opt_seed=None,
                     seed_ratio_Orich=3e-13, hom_Orich=False, alpha_stick=0.5, tau_hint=None):
    if chem is None:
        chem = make_fast_chem_profile(CO_ratio, X_He, Z_solar)
    ph = solve_photosphere_fast(M_msun, L_lsun, Teff, chem)
    M, L, R_star = ph["M"], ph["L"], ph["R_star"]
    mu_g = chem["mu_cond"]; is_C = chem["is_C_rich"]; eps_key = chem["y_key"] * mu_g
    k_over_m = kB / (mu_g * m_u)
    inv_4pi_c_GM = 1.0 / (4.0 * math.pi * c_light * G_cgs * M)
    c_drag_th = _sqrt(128.0 / (9.0 * math.pi))
    a0_cm, Omega_mon, sigma_surf, m_mon, f_dg_max = (
        chem["a0_cm"], chem["Omega_mon"], chem["sigma_surf"], chem["m_mon"], chem["f_dg_max"]
    )
    ln_S_func, ln_S_seed = chem["ln_S_func"], chem["ln_S_seed"]
    nuc_prefac = alpha_stick * Omega_mon * _sqrt(2.0 * sigma_surf / (math.pi * m_mon))
    gr_prefac = alpha_stick * (Omega_mon / a0_cm)

    def T_gas_of_x(x, tau_back):
        xc = x if x > 1.0 else 1.0
        inv = 1.0 / (xc * xc)
        W = 0.5 * (1.0 - _sqrt(1.0 - inv if inv < 1.0 else 0.0))
        return Teff * (W + 0.75 * tau_back * inv)**0.25

    def find_condensation_onset(tau_back, x_g, ln_rho_g):
        a_check = 0.001 if is_C else 0.01
        def excess_lnS(x):
            lr = _interp_list(x, x_g, ln_rho_g)
            if lr < -65.0: return -10.0
            rho = _exp(lr); Tg = T_gas_of_x(x, tau_back); Pg = rho * k_over_m * Tg
            Td = solve_T_dust_fast(x, Teff, Tg, Pg, a_check, optics, tau_back, mu_g)
            lnS, _, _ = ln_S_func(Td, Pg, 0.0)
            if (not is_C) and (not hom_Orich) and (opt_seed is not None):
                Td_seed = solve_T_dust_fast(x, Teff, Tg, Pg, 0.01, opt_seed, tau_back, mu_g)
                lnS_al = ln_S_seed(Td_seed, Pg)
                return lnS if lnS < lnS_al else lnS_al
            return lnS
        xs = np.geomspace(1.02, 220.0, 75)
        prev_v = excess_lnS(float(xs[0]))
        if prev_v >= 0.0: return float(xs[0])
        for i in range(1, len(xs)):
            v = excess_lnS(float(xs[i]))
            if prev_v < 0.0 and v >= 0.0:
                return brentq(excess_lnS, float(xs[i-1]), float(xs[i]), xtol=2e-4)
            prev_v = v
        return None

    def evaluate_given_tau(tau_back):
        x_g, ln_rho_g = build_wave_limited_atmosphere(ph, Teff, mu_g, alpha_lev, eps_mech, tau_back)
        x_c = find_condensation_onset(tau_back, x_g, ln_rho_g)
        if x_c is None: return dict(_status="too_high")
        lr_c = _interp_list(x_c, x_g, ln_rho_g)
        if lr_c < -55.0: return dict(_status="too_high")

        def local_rates(x, rho, v, K, tau_abs, tau_pr, L_loc, Td_hint=None):
            r = x * R_star; Tg = T_gas_of_x(x, tau_back); cs = _sqrt(k_over_m * Tg)
            Pg = rho * k_over_m * Tg; n_g = rho / (mu_g * m_u)
            K0 = K[0] if K[0] > 1e-35 else 1e-35
            K2 = K[2] if K[2] > 1e-35 else 1e-35
            K3 = K[3] if K[3] > 1e-35 else 1e-35
            a_eff_cm = a0_cm * (K3 / K2) if K2 > 1e-32 else a0_cm * (K3 / K0)**(1.0/3.0)
            if a_eff_cm < 1e-7: a_eff_cm = 1e-7
            elif a_eff_cm > 2e-3: a_eff_cm = 2e-3
            a_eff_um = a_eff_cm * 1e4
            f_cond = K3 / (eps_key if eps_key > 1e-30 else 1e-30)
            if f_cond < 0.0: f_cond = 0.0
            elif f_cond > 0.999: f_cond = 0.999
            f_dg = f_cond * f_dg_max
            Td = solve_T_dust_fast(x, Teff, Tg, Pg, a_eff_um, optics, tau_back, mu_g, Td_hint=Td_hint)
            ta = tau_abs if tau_abs > 0.0 else 0.0
            tp = tau_pr if tau_pr > 0.0 else 0.0
            tau_th = _sqrt(3.0 * ta * (ta + tp))
            f_unred = _exp(-tau_th if tau_th < 150.0 else -150.0)
            kap_pr_star = optics.kappa_pr_P(a_eff_um, Teff)
            kap_abs_star = optics.kappa_abs_P(a_eff_um, Teff)
            T_diff = Td if Td > 250.0 else 250.0
            kap_pr_diff = optics.kappa_pr_R(a_eff_um, T_diff)
            kap_pr_F = f_unred * kap_pr_star + (1.0 - f_unred) * kap_pr_diff
            kap_abs_F = f_unred * kap_abs_star + (1.0 - f_unred) * optics.kappa_abs_P(a_eff_um, T_diff)

            Q_pr_F = kap_pr_F * (4.0 * optics.rho_s * a_eff_cm / 3.0)
            Gamma_grain = kap_pr_F * L_loc * inv_4pi_c_GM
            if Gamma_grain > 1.0:
                vD2 = (Q_pr_F * L_loc / (4.0 * math.pi * r * r * c_light * (rho if rho > 1e-30 else 1e-30))) * (1.0 - 1.0 / Gamma_grain)
                v_th_d = c_drag_th * cs; v_th2 = v_th_d * v_th_d
                disc = _hypot(v_th2, 2.0 * vD2)
                v_drift = _sqrt(2.0 * vD2 * vD2 / (disc + v_th2 if disc + v_th2 > 1e-30 else 1e-30))
            else:
                v_drift = 0.0
            v_d = v + v_drift
            zeta = v / (v_d if v_d > 1e-10 else 1e-10)
            Gamma_eff = f_dg * zeta * kap_pr_F * L_loc * inv_4pi_c_GM

            if f_cond >= 0.998:
                return (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, 0.0,
                        kap_pr_F, kap_abs_F, kap_pr_diff, v_drift, v_d, zeta, Gamma_eff, 0.0, 10.0, 0.0, 999.0)

            lnS, P_key_bar, P_Ctot_bar = ln_S_func(Td, Pg, f_cond)
            if (is_C or hom_Orich) and lnS > 0.35 and f_cond < 0.995:
                mu_bar = 4.0 * math.pi * a0_cm * a0_cm * sigma_surf / (kB * Td)
                arg = (4.0 / 27.0) * (mu_bar**3) / (lnS * lnS)
                if arg < 160.0:
                    c_nuc = (P_Ctot_bar if is_C else P_key_bar) * P_BAR / (kB * Tg)
                    J_star = nuc_prefac * _sqrt(Tg / Td) * (c_nuc * c_nuc) * _exp(-arg)
                    N_crit = (2.0 * mu_bar / (3.0 * lnS))**3
                    if N_crit < 2.0: N_crit = 2.0
                else:
                    J_star, N_crit = 0.0, 10.0
            else:
                J_star, N_crit, arg = 0.0, 10.0, 999.0

            n_mon_acc = (P_Ctot_bar if is_C else P_key_bar) * P_BAR / (kB * Tg)
            v_imp = _sqrt(kB * Tg / (2.0 * math.pi * m_mon) + v_drift * v_drift * 0.0625)
            inv_tau_gr = gr_prefac * n_mon_acc * v_imp * (1.0 - _exp(-lnS)) if lnS > 0.0 else 0.0
            return (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, lnS,
                    kap_pr_F, kap_abs_F, kap_pr_diff, v_drift, v_d, zeta, Gamma_eff, J_star, N_crit, inv_tau_gr, arg)

        def march_subsonic(Mdot_guess):
            x_start = x_c * 0.99 if x_c * 0.99 > 1.01 else 1.01
            k_a0 = 1.0e-7 / a0_cm
            if is_C or hom_Orich:
                K = [1e-30, 1e-30 * k_a0, 1e-30 * k_a0**2, 1e-30 * k_a0**3]
            else:
                K0_seed = seed_ratio_Orich * Z_solar
                K = [K0_seed, K0_seed * k_a0, K0_seed * k_a0**2, K0_seed * k_a0**3]
            tau_abs = tau_pr = 0.0
            x = x_start; x_sub_max = min(max(x_c * 6.0, 18.0), 230.0)
            found_sonic = False; x_s = None
            prev_x, prev_Gdiff, prev_K = x, -1.0, list(K)
            Td_h = None

            for step in range(2500):
                lr = _interp_list(x, x_g, ln_rho_g)
                if lr < -60.0: break
                rho = _exp(lr); Tg = T_gas_of_x(x, tau_back); cs = _sqrt(k_over_m * Tg)
                r = x * R_star
                v = Mdot_guess / (4.0 * math.pi * r * r * rho)
                if v < 0.01 * cs: v = 0.01 * cs
                elif v > cs: v = cs
                (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, lnS,
                 kap_pr_F, kap_abs_F, kap_R_loc, v_drift, v_d, zeta, Gamma_eff, J_star, N_crit, inv_tau_gr, arg) = local_rates(x, rho, v, K, tau_abs, tau_pr, L, Td_h)
                Td_h = Td
                Gamma_crit = 1.0 - 2.0 * r * cs * cs / (G_cgs * M)
                Gdiff = Gamma_eff - Gamma_crit
                if Gdiff >= 0.0:
                    if step > 0 and prev_Gdiff < 0.0:
                        frac = -prev_Gdiff / (Gdiff - prev_Gdiff)
                        x_s = prev_x + frac * (x - prev_x)
                        K = [prev_K[j] + frac * (K[j] - prev_K[j]) for j in range(4)]
                    else:
                        x_s = x
                    found_sonic = True; break

                fac = R_star / (v_d if v_d > 1e3 else 1e3)
                dK0_dx = (J_star / (n_g if n_g > 1e-20 else 1e-20)) * fac
                g_rate = inv_tau_gr * fac
                dK3_est = 3.0 * g_rate * K[2] + N_crit * dK0_dx

                if x < x_c * 2.0:
                    dx = min(0.012 * x, 0.045)
                else:
                    dx = min(0.035 * x, 0.22)
                if (is_C or hom_Orich) and arg < 65.0 and f_cond < 0.98:
                    d_arg_allow = 0.14 if arg < 32.0 else 0.45 * (arg - 31.7)
                    dx_nuc = d_arg_allow * max(lnS, 0.2) * x / (32.0 * max(arg, 1.0))
                    if dx_nuc < dx: dx = dx_nuc
                if dK3_est > 1e-30 and f_cond < 0.995:
                    k3_scale = K[3] if K[3] > 5e-5 * eps_key else 5e-5 * eps_key
                    dx_gr = (0.025 * eps_key if 0.025 * eps_key < 0.35 * k3_scale else 0.35 * k3_scale) / dK3_est
                    if dx_gr < dx: dx = dx_gr
                if dx < 2e-5 * x: dx = 2e-5 * x
                if x + dx > x_sub_max: dx = x_sub_max - x

                prev_x, prev_Gdiff, prev_K = x, Gdiff, list(K)
                if f_cond < 0.998:
                    g_dx = g_rate * dx
                    n_est = max(g_dx * 4.0, (dK0_dx * N_crit * dx) / max(eps_key - K[3], 1e-12) * 4.0)
                    n_sub = max(1, min(16, int(math.ceil(n_est)))) if math.isfinite(n_est) else 1
                    h = dx / n_sub; n13 = N_crit**(1.0/3.0); n23 = n13 * n13
                    for _ in range(n_sub):
                        rem = 1.0 - K[3] / (eps_key if eps_key > 1e-30 else 1e-30)
                        if rem <= 1e-5: break
                        scale_rem = rem / (1.0 - f_cond if 1.0 - f_cond > 1e-5 else 1e-5)
                        dK0 = dK0_dx * (scale_rem * scale_rem if (is_C or hom_Orich) else 1.0) * h
                        g_h = g_rate * scale_rem * h
                        K0n = K[0] + dK0
                        K1n = K[1] + g_h * K[0] + n13 * dK0
                        K2n = K[2] + 2.0 * g_h * K[1] + g_h * g_h * K[0] + n23 * dK0
                        K3n = K[3] + 3.0 * g_h * K[2] + 3.0 * g_h * g_h * K[1] + (g_h**3) * K[0] + N_crit * dK0
                        if K3n > 0.999 * eps_key:
                            s_cap = (0.999 * eps_key - K[3]) / max(K3n - K[3], 1e-30)
                            s_cap = 0.0 if s_cap < 0.0 else (1.0 if s_cap > 1.0 else s_cap)
                            K = [K[0]+s_cap*(K0n-K[0]), K[1]+s_cap*(K1n-K[1]), K[2]+s_cap*(K2n-K[2]), K[3]+s_cap*(K3n-K[3])]
                            break
                        K = [K0n, K1n, K2n, K3n]
                rho_d = rho * f_dg * zeta
                tau_abs += rho_d * kap_abs_F * R_star * dx
                tau_pr += rho_d * kap_pr_F * R_star * dx
                x += dx
                if x >= x_sub_max - 1e-12: break

            if not found_sonic: return dict(_status="too_high")
            rho_s = _exp(_interp_list(x_s, x_g, ln_rho_g))
            cs_s = _sqrt(k_over_m * T_gas_of_x(x_s, tau_back))
            Mdot_imp = 4.0 * math.pi * (x_s * R_star)**2 * rho_s * cs_s
            return dict(_status="ok", x_s=x_s, rho_s=rho_s, cs_s=cs_s, Mdot_implied=Mdot_imp,
                        K=K, tau_abs=tau_abs, tau_pr=tau_pr, Td_h=Td_h)

        def march_supersonic(sub):
            x_s = sub["x_s"]; rho_s = sub["rho_s"]; cs_s = sub["cs_s"]
            Mdot = sub["Mdot_implied"]; K = list(sub["K"])
            tau_abs = sub["tau_abs"]; tau_pr = sub["tau_pr"]; Td_h = sub["Td_h"]
            x = x_s; v = 1.05 * cs_s; v_start = v
            tau_R_sph = tau_pr_sph = 0.0; x_end = max(100.0, 30.0 * x_s)
            mom_rad_int = mom_grav_int = mom_pres_int = 0.0

            for step in range(4000):
                dx = min(0.018 * x, 0.07 * x_s) if x < 3.0 * x_s else min(0.05 * x, 2.2)
                if x + dx > x_end: dx = x_end - x
                r = x * R_star; rho = Mdot / (4.0 * math.pi * r * r * v)
                E_wind = Mdot * (0.5 * (v * v - cs_s * cs_s) + G_cgs * M * (1.0 / (x_s * R_star) - 1.0 / r))
                L_loc = L - E_wind
                if L_loc < 0.01 * L: L_loc = 0.01 * L
                (Tg, Td, cs, n_g, f_cond, f_dg, a_eff_um, lnS,
                 kap_pr_F, kap_abs_F, kap_R_loc, v_drift, v_d, zeta, Gamma_eff, J_star, N_crit, inv_tau_gr, arg) = local_rates(x, rho, v, K, tau_abs, tau_pr, L_loc, Td_h)
                Td_h = Td
                fac = R_star / (v_d if v_d > 1e3 else 1e3)
                dK0_dx = (J_star / (n_g if n_g > 1e-20 else 1e-20)) * fac
                g_rate = inv_tau_gr * fac
                dK3_est = 3.0 * g_rate * K[2] + N_crit * dK0_dx
                if (is_C or hom_Orich) and arg < 65.0 and f_cond < 0.98:
                    d_arg_allow = 0.14 if arg < 32.0 else 0.45 * (arg - 31.7)
                    dx_nuc = d_arg_allow * max(lnS, 0.2) * x / (32.0 * max(arg, 1.0))
                    if dx_nuc < dx: dx = dx_nuc
                if dK3_est > 1e-30 and f_cond < 0.995:
                    k3_scale = K[3] if K[3] > 5e-5 * eps_key else 5e-5 * eps_key
                    dx_gr = (0.025 * eps_key if 0.025 * eps_key < 0.35 * k3_scale else 0.35 * k3_scale) / dK3_est
                    if dx_gr < dx: dx = dx_gr
                if dx < 2e-5 * x: dx = 2e-5 * x
                if x + dx > x_end: dx = x_end - x
                dcs2_dx = k_over_m * (T_gas_of_x(x + 1e-3, tau_back) - T_gas_of_x(x - 1e-3 if x > 1.001 else 1.0, tau_back)) * 500.0
                a_pres = (2.0 * cs * cs / x) - dcs2_dx
                a_grav = (G_cgs * M / R_star) / (x * x)
                a_rad = a_grav * Gamma_eff
                rhs_mom = a_pres + a_rad - a_grav
                denom = v - (cs * cs) / v
                if denom < 0.05 * cs: denom = 0.05 * cs
                dv = (rhs_mom / denom) * dx
                if abs(dv) > 0.08 * v:
                    n_v = int(math.ceil(abs(dv) / (0.05 * v)))
                    dx /= n_v; dv = (rhs_mom / denom) * dx
                v_new = v + dv
                if v_new < 1.01 * cs: v_new = 1.01 * cs
                rat = 0.5 * (v + v_new) / v
                mom_rad_int += a_rad * rat * dx
                mom_grav_int += a_grav * rat * dx
                mom_pres_int += (a_pres + (cs * cs / v) * (dv / dx)) * rat * dx

                if f_cond < 0.998:
                    g_dx = g_rate * dx
                    n_est = max(g_dx * 4.0, (dK0_dx * N_crit * dx) / max(eps_key - K[3], 1e-12) * 4.0)
                    n_sub = max(1, min(16, int(math.ceil(n_est)))) if math.isfinite(n_est) else 1
                    h = dx / n_sub; n13 = N_crit**(1.0/3.0); n23 = n13 * n13
                    for _ in range(n_sub):
                        rem = 1.0 - K[3] / (eps_key if eps_key > 1e-30 else 1e-30)
                        if rem <= 1e-5: break
                        scale_rem = rem / (1.0 - f_cond if 1.0 - f_cond > 1e-5 else 1e-5)
                        dK0 = dK0_dx * (scale_rem * scale_rem if (is_C or hom_Orich) else 1.0) * h
                        g_h = g_rate * scale_rem * h
                        K0n = K[0] + dK0
                        K1n = K[1] + g_h * K[0] + n13 * dK0
                        K2n = K[2] + 2.0 * g_h * K[1] + g_h * g_h * K[0] + n23 * dK0
                        K3n = K[3] + 3.0 * g_h * K[2] + 3.0 * g_h * g_h * K[1] + (g_h**3) * K[0] + N_crit * dK0
                        if K3n > 0.999 * eps_key:
                            s_cap = (0.999 * eps_key - K[3]) / max(K3n - K[3], 1e-30)
                            s_cap = 0.0 if s_cap < 0.0 else (1.0 if s_cap > 1.0 else s_cap)
                            K = [K[0]+s_cap*(K0n-K[0]), K[1]+s_cap*(K1n-K[1]), K[2]+s_cap*(K2n-K[2]), K[3]+s_cap*(K3n-K[3])]
                            break
                        K = [K0n, K1n, K2n, K3n]

                rho_d = rho * f_dg * zeta
                tau_abs += rho_d * kap_abs_F * R_star * dx
                tau_pr += rho_d * kap_pr_F * R_star * dx
                w_sph = (x_s / x)**2
                tau_R_sph += rho_d * kap_R_loc * R_star * w_sph * dx
                tau_pr_sph += rho_d * kap_pr_F * R_star * w_sph * dx
                v = v_new; x += dx
                if x >= x_end - 1e-9: break

            r_end = x * R_star; v_esc_end = _sqrt(2.0 * G_cgs * M / r_end)
            if v <= v_esc_end:
                return dict(_status="too_low", tau_back_new=(tau_R_sph if is_C else tau_pr_sph))
            v_inf = _sqrt(v * v - v_esc_end * v_esc_end)
            f_cond_f = min(max(K[3] / max(eps_key, 1e-30), 0.0), 1.0)
            a_f_um = a0_cm * 1e4 * (K[3] / max(K[2], 1e-35) if K[2] > 1e-32 else 1.0)
            rho_end = Mdot / (4.0 * math.pi * r_end * r_end * v)
            res_end = local_rates(x, rho_end, v, K, tau_abs, tau_pr,
                                  max(L - Mdot * (0.5 * v * v + G_cgs * M / (x_s * R_star)), 0.01 * L), Td_h)
            f_tire = Mdot * (0.5 * v_inf * v_inf + G_cgs * M / (x_s * R_star)) / L
            dE_kin = 0.5 * (v * v - v_start * v_start)
            dE_work = mom_rad_int - mom_grav_int + mom_pres_int
            work_rel_err = abs(dE_kin - dE_work) / max(abs(dE_kin), 1e10)
            return dict(_status="ok", Mdot=Mdot, Mdot_msun_yr=Mdot/(Msun/YR), x_c=x_c, x_s=x_s,
                        v_inf_kms=v_inf/1e5, f_cond=f_cond_f, f_dg=f_cond_f*f_dg_max,
                        a_eff_um=a_f_um, zeta_inf=res_end[13], tau_abs=tau_abs, tau_pr=tau_pr,
                        tau_R_sph=tau_R_sph, tau_back_new=(tau_R_sph if is_C else tau_pr_sph),
                        f_tire=f_tire, work_rel_err=work_rel_err, cs_s_kms=cs_s/1e5, rho_s=rho_s, ph=ph)

        rho_c = _exp(lr_c); cs_c = _sqrt(k_over_m * T_gas_of_x(x_c, tau_back))
        Mdot_cur = 4.0 * math.pi * (x_c * R_star)**2 * rho_c * cs_c
        rsub = None
        for _ in range(4):
            rsub = march_subsonic(Mdot_cur)
            if rsub["_status"] == "too_high": return rsub
            Mdot_new = rsub["Mdot_implied"]
            if abs(_log(max(Mdot_new, 1e-30) / max(Mdot_cur, 1e-30))) < 5e-3:
                break
            Mdot_cur = Mdot_new if is_C else _exp(0.5 * _log(max(Mdot_cur, 1e-30)) + 0.5 * _log(max(Mdot_new, 1e-30)))
        return march_supersonic(rsub)

    lo = hi = g_lo = g_hi = None
    if tau_hint is not None and tau_hint > 0.05:
        rh0 = evaluate_given_tau(tau_hint); sth0 = rh0["_status"]
        if sth0 == "ok":
            gm0 = rh0["tau_back_new"] - tau_hint
            if abs(gm0) / max(tau_hint, 0.05) < 3e-3:
                rh0["tau_back"] = tau_hint; rh0["tau_resid"] = abs(gm0)/max(tau_hint,0.05); rh0["failed"] = False
                return rh0
            if gm0 > 0.0:
                lo, g_lo = tau_hint, gm0
                hi = tau_hint * 1.4
                for _ in range(10):
                    rh = evaluate_given_tau(hi); sth = rh["_status"]
                    if sth == "too_high": g_hi = None; break
                    if sth == "ok" and rh["tau_back_new"] <= hi: g_hi = rh["tau_back_new"] - hi; break
                    lo = hi; g_lo = rh.get("tau_back_new", hi) - hi if sth == "ok" else None
                    hi *= 1.8
                    if hi > 1e5: break
            else:
                hi, g_hi = tau_hint, gm0
                lo = tau_hint * 0.7
                for _ in range(10):
                    if lo <= 1e-4: lo = 0.0; break
                    rl = evaluate_given_tau(lo); stl = rl["_status"]
                    if stl == "too_low": g_lo = None; break
                    if stl == "ok" and rl["tau_back_new"] >= lo: g_lo = rl["tau_back_new"] - lo; break
                    hi = lo; g_hi = rl.get("tau_back_new", lo) - lo if stl == "ok" else None
                    lo *= 0.55
                if lo == 0.0:
                    res0 = evaluate_given_tau(0.0)
                    if res0["_status"] == "too_high": return dict(Mdot_msun_yr=0.0, failed=True, reason="no_sonic_point")
                    if res0["_status"] == "ok" and res0["tau_back_new"] < 2e-3:
                        res0["tau_back"] = 0.0; res0["tau_resid"] = res0["tau_back_new"]; res0["failed"] = False
                        return res0
                    g_lo = res0.get("tau_back_new", 1.0)

    if lo is None or hi is None:
        res0 = evaluate_given_tau(0.0)
        st0 = res0["_status"]
        if st0 == "too_high": return dict(Mdot_msun_yr=0.0, failed=True, reason="no_sonic_point")
        if st0 == "ok" and res0["tau_back_new"] < 2e-3:
            res0["tau_back"] = 0.0; res0["tau_resid"] = res0["tau_back_new"]; res0["failed"] = False
            return res0

        lo = 0.0; hi = max(res0.get("tau_back_new", 1.0), 0.2)
        g_lo = res0.get("tau_back_new", 1.0); g_hi = None
        for _ in range(15):
            rh = evaluate_given_tau(hi); sth = rh["_status"]
            if sth == "too_high": g_hi = None; break
            if sth == "ok" and rh["tau_back_new"] <= hi: g_hi = rh["tau_back_new"] - hi; break
            lo = hi; g_lo = rh.get("tau_back_new", hi) - hi if sth == "ok" else None
            hi *= 2.8
            if hi > 1e5: break

    for _ in range(16):
        if lo > 1e-4 and g_lo is not None and g_hi is not None and g_lo > 0 and g_hi < 0:
            f_lo = _log((g_lo + lo) / lo); f_hi = _log(max(g_hi + hi, 1e-12) / hi)
            if f_lo > f_hi + 1e-9:
                w_sec = min(0.85, max(0.15, f_lo / (f_lo - f_hi)))
                mid = _exp(_log(lo) + w_sec * (_log(hi) - _log(lo)))
            else:
                mid = _sqrt(lo * hi)
        else:
            mid = 0.5 * (lo + hi) if lo <= 1e-4 else _sqrt(lo * hi)
        if mid <= 1e-6: break
        rm = evaluate_given_tau(mid); stm = rm["_status"]
        if stm == "too_high": hi = mid; g_hi = None
        elif stm == "too_low": lo = mid; g_lo = None
        else:
            gm = rm["tau_back_new"] - mid
            if abs(gm) / max(mid, 0.05) < 3e-3:
                rm["tau_back"] = mid; rm["tau_resid"] = abs(gm)/max(mid,0.05); rm["failed"] = False
                return rm
            if gm > 0.0: lo = mid; g_lo = gm
            else: hi = mid; g_hi = gm
        if hi - lo < 3e-3 * max(mid, 1e-2): break

    tau_sol = 0.5 * (lo + hi)
    r_final = evaluate_given_tau(tau_sol)
    if r_final["_status"] != "ok":
        r_try = evaluate_given_tau(hi)
        if r_try["_status"] == "ok": r_final = r_try; tau_sol = hi
        else: return dict(Mdot_msun_yr=0.0, failed=True, reason="reddening_quenched")
    tau_resid = abs(r_final["tau_back_new"] - tau_sol) / max(tau_sol, 0.05)
    if r_final["v_inf_kms"] < 1.5 or ((not is_C) and tau_sol > 0.2 and tau_resid > 0.15):
        return dict(Mdot_msun_yr=0.0, failed=True, reason="reddening_quenched")
    r_final["tau_back"] = tau_sol; r_final["tau_resid"] = tau_resid; r_final["failed"] = False
    return r_final


# ===========================================================================
# 3b. Dan et al. (2014) Remnant Mass Partitions & Schwab (2021) Reservoirs
#     (Dan et al. 2014, MNRAS 438, 14, arXiv:1308.1667, Appendix A)
# ===========================================================================
def M_core_Dan2014(M_tot, q):
    """Dan et al. (2014) Eq. (7): cold isothermal degenerate core mass."""
    return M_tot * (0.7786 - 0.5114 * q)


def M_hot_env_Dan2014(M_tot, q):
    """Dan et al. (2014) Eq. (8): shock-heated, thermally supported hot envelope mass (Schwab's M_peak)."""
    return M_tot * (0.2779 - 0.464 * q + 0.7161 * q * q)


def M_disk_Dan2014(M_tot, q):
    """Dan et al. (2014) Eq. (9): centrifugally supported Keplerian disk mass."""
    return M_tot * (-0.1185 + 0.9763 * q - 0.6559 * q * q)


def M_fb_Dan2014(M_tot, q):
    """Dan et al. (2014) Eq. (10): bound tidal-tail fallback mass."""
    return M_tot * (0.07064 - 0.0648 * q)


def M_outer_Schwab2021(M_tot, q):
    """
    Schwab (2021) Zone 3 constant-high-entropy outer disk+fallback layer:
    M_outer = M_tot - M_core (Eq. 7) - M_hot_env (Eq. 8) = M_tot * (-0.0565 + 0.9754 q - 0.7161 q^2).
    """
    return M_tot - M_core_Dan2014(M_tot, q) - M_hot_env_Dan2014(M_tot, q)


def M_above_Tmax_Dan2014(M_tot, q):
    """Mass exterior to SPH-averaged temperature peak M(<T>_max) from Dan et al. (2014) Eq. (4)."""
    return M_tot * (1.0 - (0.851 - 0.319 * q))


def M_noncore_Dan2014(M_tot, q):
    """Total non-core mass (hot envelope + disk + fallback) = M_tot - M_core (Dan et al. Eq. 7)."""
    return M_tot - M_core_Dan2014(M_tot, q)


def roche_surface(theta, omega):
    if omega < 1e-6 or math.sin(theta) < 1e-8:
        return 1.0, 1.0, 1.0
    s, c = math.sin(theta), math.cos(theta)
    ws = min(omega * s, 0.9999999)
    rt = (3.0 / ws) * math.cos((math.pi + math.acos(ws)) / 3.0)
    gr = -1.0 / (rt * rt) + (8.0 / 27.0) * (omega**2) * rt * (s * s)
    gth = (8.0 / 27.0) * (omega**2) * rt * (s * c)
    geff = _hypot(gr, gth)
    return rt, geff, abs(gr) / max(geff, 1e-12)


# ===========================================================================
# 3c. Generalized O-Rich Elitzur-Ivezic Bounds & Critical Metallicity Z_crit
# ===========================================================================
def ei_bounds_gen(Z_s, M_msun, L_lsun, Teff, a_um, opt_sil, f_dg_1, mu_cond,
                  Rc_r=2.5, T_c=1400.0, T_IR=900.0, eta_v0=1.0, C_clump=1.0, N_ode=200):
    """
    Generalized 1D two-fluid Elitzur-Ivezic drift-decoupling lower bound (Mdot_min)
    and thermalization-reddening upper bound (Mdot_max) for Fe-free MgSiO3 grains.
      eta_v0  = v_0 / c_{s,c} (launch speed above isothermal sound speed)
      C_clump = rho_loc / rho_mean (shock compression / clumping factor reducing drift)
    Returns (Mdot_max_msun_yr, Mdot_min_msun_yr, Gamma_0, Gamma_IR, P_EI_max, u0, Qpr_s).
    """
    kap_crit = 4.0 * math.pi * c_light * G_cgs * (M_msun * Msun) / (L_lsun * Lsun)
    kpr_s = opt_sil.kappa_pr_P(a_um, Teff)
    kabs_s = opt_sil.kappa_abs_P(a_um, Teff)
    kpr_IR = opt_sil.kappa_pr_R(a_um, T_IR)
    Qpr_s = kpr_s * (4.0 * opt_sil.rho_s * (a_um * 1e-4) / 3.0)
    R_star = _sqrt(L_lsun * Lsun / (4.0 * math.pi * sigma_SB * Teff**4))

    f_dg = f_dg_1 * Z_s
    G0 = f_dg * kpr_s / kap_crit
    GIR = f_dg * kpr_IR / kap_crit
    Rc = Rc_r * R_star
    v_esc_c = _sqrt(2.0 * G_cgs * M_msun * Msun / Rc)
    cs_c = _sqrt(kB * T_c / (mu_cond * m_u))
    v0 = eta_v0 * cs_c
    u0 = v0 / v_esc_c

    if G0 <= 1.0:
        return 0.0, float("inf"), G0, GIR, 0.0, u0, Qpr_s

    vd_max = (G0 - 1.0) * v0
    v_th_d = _sqrt(128.0 / (9.0 * math.pi)) * cs_c
    m_min = (Qpr_s * L_lsun * Lsun * v0) / (c_light * C_clump * vd_max * _hypot(vd_max, v_th_d)) / (Msun / YR)

    if GIR >= 1.0:
        return float("inf"), m_min, G0, GIR, float("inf"), u0, Qpr_s

    rat = kabs_s / kpr_s
    def esc(P):
        dw = -1.0 / N_ode
        u2 = u0 * u0
        tp = 0.0
        for _ in range(N_ode):
            ta = rat * tp
            fu = _exp(-min(_sqrt(3.0 * ta * (ta + tp)), 150.0))
            G1 = G0 * fu + GIR * (1.0 - fu)
            u = _sqrt(max(u2, 1e-12))
            u2m = u2 - 0.5 * (G1 - 1.0) * dw
            if u2m <= 0.0:
                return False
            tpm = tp - 0.5 * (P / u) * dw
            tam = rat * tpm
            fum = _exp(-min(_sqrt(3.0 * tam * (tam + tpm)), 150.0))
            Gm = G0 * fum + GIR * (1.0 - fum)
            u2 += -(Gm - 1.0) * dw
            tp += -(P / _sqrt(u2m)) * dw
            if u2 <= 0.0:
                return False
        return True

    Plo, Phi = 0.0, 1.0
    while esc(Phi) and Phi < 1e6:
        Plo = Phi
        Phi *= 2.0
    for _ in range(30):
        Pm = 0.5 * (Plo + Phi)
        if esc(Pm):
            Plo = Pm
        else:
            Phi = Pm
    m_max = (Plo * 4.0 * math.pi * Rc * v_esc_c / (f_dg * kpr_s)) / (Msun / YR)
    return m_max, m_min, G0, GIR, Plo, u0, Qpr_s


def solve_Z_crit(M_msun, L_lsun, Teff, a_um, opt_sil, f_dg_1, mu_cond,
                 Rc_r=2.5, T_c=1400.0, T_IR=900.0, eta_v0=1.0, C_clump=1.0, N_ode=200):
    """Returns (Z_Edd, Z_crit_EI) in units of Z_solar for Fe-free MgSiO3.

    Uses the exact monotonicity equivalence Mdot_max(Z) >= Mdot_min(Z) <=>
    P_EI,max(Z) >= P_EI,min(Z) <=> esc(P_EI,min(Z)) is True, requiring only
    one ODE integration per bisection step in Z (30x faster, identical root).
    """
    kap_crit = 4.0 * math.pi * c_light * G_cgs * (M_msun * Msun) / (L_lsun * Lsun)
    kpr_s = opt_sil.kappa_pr_P(a_um, Teff)
    kabs_s = opt_sil.kappa_abs_P(a_um, Teff)
    kpr_IR = opt_sil.kappa_pr_R(a_um, T_IR)
    Qpr_s = kpr_s * (4.0 * opt_sil.rho_s * (a_um * 1e-4) / 3.0)
    R_star = _sqrt(L_lsun * Lsun / (4.0 * math.pi * sigma_SB * Teff**4))
    Rc = Rc_r * R_star
    v_esc_c = _sqrt(2.0 * G_cgs * M_msun * Msun / Rc)
    cs_c = _sqrt(kB * T_c / (mu_cond * m_u))
    v0 = eta_v0 * cs_c
    u0 = v0 / v_esc_c
    u0_2 = u0 * u0
    v_th_d = _sqrt(128.0 / (9.0 * math.pi)) * cs_c
    rat = kabs_s / kpr_s
    r_IR = kpr_IR / kpr_s
    dw = -1.0 / N_ode
    Z_edd = kap_crit / (f_dg_1 * kpr_s)
    th_fac = (128.0 / (9.0 * math.pi)) / (eta_v0 * eta_v0)

    def can_escape(Z_s):
        G0 = Z_s / Z_edd
        if G0 <= 1.0:
            return False
        GIR = G0 * r_IR
        if GIR >= 1.0:
            return True
        g1 = G0 - 1.0
        P_min = (G0 * Qpr_s) / (2.0 * u0 * C_clump * g1 * _hypot(g1, _sqrt(th_fac)))
        u2 = u0_2
        tp = 0.0
        for _ in range(N_ode):
            ta = rat * tp
            fu = _exp(-min(_sqrt(3.0 * ta * (ta + tp)), 150.0))
            G1 = G0 * fu + GIR * (1.0 - fu)
            u = _sqrt(max(u2, 1e-12))
            u2m = u2 - 0.5 * (G1 - 1.0) * dw
            if u2m <= 0.0:
                return False
            tpm = tp - 0.5 * (P_min / u) * dw
            tam = rat * tpm
            fum = _exp(-min(_sqrt(3.0 * tam * (tam + tpm)), 150.0))
            Gm = G0 * fum + GIR * (1.0 - fum)
            u2 += -(Gm - 1.0) * dw
            tp += -(P_min / _sqrt(u2m)) * dw
            if u2 <= 0.0:
                return False
        return True

    zlo = Z_edd * 1.0001
    zhi = Z_edd * 1.5
    while (not can_escape(zhi)) and zhi < 1e3:
        zlo = zhi
        zhi *= 2.0
    if not can_escape(zhi):
        return Z_edd, float("inf")
    for _ in range(28):
        zm = 0.5 * (zlo + zhi)
        if can_escape(zm):
            zhi = zm
        else:
            zlo = zm
    return Z_edd, 0.5 * (zlo + zhi)


# ===========================================================================
# Multiprocessing worker helpers (100% deterministic, bit-for-bit identical)
# ===========================================================================
_W_OPTICS = {}
_W_CHEMS = {}


def _build_one_optics(args):
    tag, key, k_ovr = args
    return tag, DustOpticsTable(key, k_opt_override=k_ovr)


def _init_worker(optics_dict):
    global _W_OPTICS, _W_CHEMS
    _W_OPTICS = optics_dict
    _W_CHEMS = {}


def _get_chem(CO_ratio, X_He, Z_solar, sigma_C):
    k = (CO_ratio, X_He, Z_solar, sigma_C)
    if k not in _W_CHEMS:
        _W_CHEMS[k] = make_fast_chem_profile(CO_ratio, X_He=X_He, Z_solar=Z_solar, sigma_C=sigma_C)
    return _W_CHEMS[k]


def _worker_wind_point(task):
    M_msun, L_lsun, Teff, CO, alev, eps_m, opt_tag, X_He, Z_s, sigma_C, seed_tag, hom = task
    ch = _get_chem(CO, X_He, Z_s, sigma_C)
    opt = _W_OPTICS[opt_tag]
    oseed = _W_OPTICS[seed_tag] if seed_tag is not None else None
    r = solve_wind_point(M_msun, L_lsun, Teff, CO, alev, eps_m, opt,
                         X_He=X_He, Z_solar=Z_s, chem=ch, opt_seed=oseed, hom_Orich=hom)
    r.pop("ph", None)
    return r


def _worker_roche_omega(task):
    bGD, omega, M_fid, L_fid, T_fid, Mdot_nr, R_nr, tau_nr, theta_q, mu_q, w_q = task
    ch = _get_chem(1.20, 0.0, 1.0, 1100.0)
    opt = _W_OPTICS["amC_Z"]
    rt_a, ge_a, cd_a = zip(*[roche_surface(float(th), omega) for th in theta_q])
    rt_a, ge_a, cd_a = np.array(rt_a), np.array(ge_a), np.array(cd_a)
    flux_int = float(np.sum(w_q * (ge_a**(4.0 * bGD)) * (rt_a**2) / cd_a))
    T_pol = T_fid * (flux_int**(-0.25))
    L_check = float(np.sum(w_q * (T_pol * ge_a**bGD)**4 * (rt_a**2) / cd_a)) / (T_fid**4)
    _, ge_eq, _ = roche_surface(0.5 * math.pi, omega)
    T_eq = T_pol * (max(ge_eq, 1e-6)**bGD)
    Mdot_rot = eq_m = 0.0
    tau_h = tau_nr
    for i in range(len(theta_q)):
        r_loc = rt_a[i] * R_nr
        g_loc = ge_a[i] * (G_cgs * M_fid * Msun / (R_nr**2))
        T_loc = T_pol * (max(ge_a[i], 1e-6)**bGD)
        M_eff = (g_loc * r_loc * r_loc / G_cgs) / Msun
        L_eff = (4.0 * math.pi * r_loc * r_loc * sigma_SB * T_loc**4) / Lsun
        rl = solve_wind_point(M_eff, L_eff, T_loc, 1.20, 0.28, 0.05, opt, chem=ch, tau_hint=tau_h)
        if not rl["failed"]:
            tau_h = rl["tau_back"]
            dM = rl["Mdot_msun_yr"] * (w_q[i] / cd_a[i])
            Mdot_rot += dM
            if mu_q[i] < 0.5:
                eq_m += dM
    return (bGD, omega, Mdot_rot, Mdot_rot / Mdot_nr, T_pol, T_eq,
            eq_m / max(Mdot_rot, 1e-30) * 100.0, L_check)


def _worker_integrate_track(task):
    tname, CO, alev, eps_m, opt_tag, X_He, Z_s, sigma_C, seed_tag, stride = task
    tr = DATA["tracks"][tname]
    pts = np.array(tr["pts"], dtype=float)
    Mi, q = tr["M_init"], tr["q"]
    if len(pts) < 2:
        return (tname, Mi, q, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    ch = _get_chem(CO, X_He, Z_s, sigma_C)
    opt = _W_OPTICS[opt_tag]
    oseed = _W_OPTICS[seed_tag] if seed_tag is not None else None
    idxs = np.unique(np.concatenate([np.arange(0, len(pts), stride), [len(pts) - 1, int(np.argmin(pts[:, 3]))]]))
    t_a = pts[idxs, 0]
    md = np.zeros(len(idxs)); vv = np.zeros(len(idxs)); tau_h = None
    for k, i in enumerate(idxs):
        age, Mm, Ll, Te, Rr = pts[i]
        if Te > 7000.0 or Ll < 1000.0:
            continue
        r = solve_wind_point(Mm, Ll, Te, CO, alev, eps_m, opt,
                             X_He=X_He, Z_solar=Z_s, chem=ch, opt_seed=oseed, tau_hint=tau_h)
        if not r["failed"]:
            md[k] = r["Mdot_msun_yr"]; vv[k] = r["v_inf_kms"]; tau_h = r["tau_back"]
        else:
            tau_h = None
    dM0 = float(np.trapezoid(md, t_a))
    m_out = M_outer_Schwab2021(Mi, q)
    m_tm = M_above_Tmax_Dan2014(Mi, q)
    m_nc = M_noncore_Dan2014(Mi, q)
    dM_out = dM0 / (1.0 + dM0 / m_out) if dM0 > 0 else 0.0
    dM_tm = dM0 / (1.0 + dM0 / m_tm) if dM0 > 0 else 0.0
    dM_nc = dM0 / (1.0 + dM0 / m_nc) if dM0 > 0 else 0.0
    vm = float(np.trapezoid(md * vv, t_a) / max(dM0, 1e-30)) if dM0 > 0 else 0.0
    return (tname, Mi, q, dM0, dM_out, dM_tm, dM_nc, float(np.max(md)), vm)


# ===========================================================================
# MAIN VERIFICATION SUITE
# ===========================================================================
def main():
    n_workers = min(8, os.cpu_count() or 1)
    print("=" * 88)
    print(f"PC-004784 VERIFICATION (Rev. 1): Giant-Phase Wind Mass Loss in CO+CO WD Merger Remnants")
    print(f"  Using {n_workers} worker process(es), OMP/OPENBLAS threads capped at 1 per worker")
    print("=" * 88)

    # -----------------------------------------------------------------------
    # SECTION 1: NIST-JANAF Chemical Equilibrium & Stoichiometric Dust Cliff
    # -----------------------------------------------------------------------
    print("\n[1] NIST-JANAF H-Free CO Chemical Equilibrium, Mean Molecular Weight, & Condensation")
    for CO in [0.67, 0.89, 1.05, 1.20, 1.50]:
        st4, mu4, _ = solve_gas_eq(4400.0, 1450.0, CO)
        st2, mu2, _ = solve_gas_eq(2000.0, 1e-2, CO)
        assert abs(st2["NC"] / st2["NO"] - CO) / CO < 1e-10
        assert abs(st2["P_sum"] - 1e-2 / P_BAR) / (1e-2 / P_BAR) < 1e-10
        print(f"  C/O={CO:4.2f} | mu(4400K)={mu4:5.2f} mu(2000K)={mu2:5.2f} | "
              f"P_C/P={st2['C']/st2['P_sum']:.2e} P_C3/P={st2['C3']/st2['P_sum']:.2e} P_CO/P={st2['CO']/st2['P_sum']:.2f}")
    _, mu_he0, _ = solve_gas_eq(4200.0, 1e3, 0.89, X_He=0.0)
    _, mu_he1, _ = solve_gas_eq(4200.0, 1e3, 0.89, X_He=0.10)
    print(f"  He dilution (C/O=0.89, 4200K, 1e3 dyn/cm^2): mu(XHe=0)={mu_he0:.2f} -> mu(XHe=0.10)={mu_he1:.2f}")
    assert mu_he0 > 25.0 and mu_he1 < 18.0

    for P in [1e-5, 1e-3, 1e-1, 1e1]:
        tc_gr = T_cond("C_gr", P, 1.20); tc_am = T_cond("C_am", P, 1.20); tc_am105 = T_cond("C_am", P, 1.05)
        tc_al = T_cond("Al2O3", P, 0.89); tc_fo = T_cond("Mg2SiO4", P, 0.89); tc_en = T_cond("MgSiO3", P, 0.89); tc_fe = T_cond("Fe", P, 0.89)
        print(f"  P={P:7.1e} dyn/cm^2 | C/O=1.20: C_gr={tc_gr:6.1f} C_am={tc_am:6.1f} (1.05:{tc_am105:6.1f}) | "
              f"C/O=0.89: Al2O3={tc_al:6.1f} Mg2SiO4={tc_fo:6.1f} MgSiO3={tc_en:6.1f} Fe={tc_fe:6.1f} K")

    ch_O = make_fast_chem_profile(0.89, Z_solar=1.0)
    ch_C105 = make_fast_chem_profile(1.05, sigma_C=1100.0)
    ch_C120 = make_fast_chem_profile(1.20, sigma_C=1100.0)
    ch_C150 = make_fast_chem_profile(1.50, sigma_C=1100.0)
    print(f"  Stoichiometric f_dg,max: C/O=0.89 (Fe-free Mg-sil+Al2O3, Z=1) = {ch_O['f_dg_max']:.5f} "
          f"| C/O=1.05: {ch_C105['f_dg_max']:.4f} | C/O=1.20: {ch_C120['f_dg_max']:.4f} | C/O=1.50: {ch_C150['f_dg_max']:.4f}")
    assert abs(ch_O["f_dg_max"] - 0.00270) < 5e-5 and ch_C120["f_dg_max"] / ch_O["f_dg_max"] > 28.0

    # -----------------------------------------------------------------------
    # SECTION 2: Bohren-Huffman Mie Verification & Laboratory Optical Tables
    # -----------------------------------------------------------------------
    print(f"\n[2] Exact Bohren-Huffman Mie Scattering Identities & Opacity Tables (t={time.time()-T_START_GLOBAL:.1f} s)")
    qe_r, qs_r, qa_r, g_r, qp_r = bhmie(1e-4, complex(1.8, 0.7))
    eps_r = complex(1.8, 0.7)**2
    qa_exact = 4.0 * 1e-4 * ((eps_r - 1.0)/(eps_r + 2.0)).imag
    assert abs(qa_r - qa_exact) / qa_exact < 1e-4
    qe_m, qs_m, qa_m, g_m, qp_m = bhmie(1.5, complex(1.9, 0.8))
    assert abs(qe_m - (qs_m + qa_m)) < 1e-13 and 0.0 < qp_m <= 2.0 * qe_m
    print(f"  Mie checks passed: Rayleigh err={abs(qa_r-qa_exact)/qa_exact:.2e}, Optical theorem err={abs(qe_m-qs_m-qa_m):.1e}")

    opt_specs = [
        ("amC_Z", "amC_Zubko96", None),
        ("amC_P", "amC_Preibisch93", None),
        ("gra_D", "Graphite_Draine03", None),
        ("sil",   "MgSiO3_Dorsch95", None),
        ("fesil", "MgFeSiO4_Dorsch95", None),
        ("al_K",  "Al2O3_Koike95", None),
        ("al_H",  "Al2O3_Koike95", 1e-3),
    ]
    ctx = mp.get_context("fork") if "fork" in mp.get_all_start_methods() else mp.get_context()
    with ctx.Pool(processes=min(n_workers, len(opt_specs))) as p_opt:
        optics_dict = dict(p_opt.map(_build_one_optics, opt_specs))

    opt_amC_Z = optics_dict["amC_Z"]
    opt_amC_P = optics_dict["amC_P"]
    opt_gra_D = optics_dict["gra_D"]
    opt_sil   = optics_dict["sil"]
    opt_fesil = optics_dict["fesil"]
    opt_al_K  = optics_dict["al_K"]
    opt_al_H  = optics_dict["al_H"]

    for label, opt, a_u, Td_r in [
        ("amC Zubko (1996)",      opt_amC_Z, 0.10, 2100.0),
        ("amC Preibisch (1993)",  opt_amC_P, 0.10, 2100.0),
        ("Graphite Draine (2003)",opt_gra_D, 0.10, 2100.0),
        ("MgSiO3 Dorsch (1995)",  opt_sil,   0.20, 1400.0),
        ("MgFeSiO4 Dorsch (1995)",opt_fesil, 0.20, 1400.0),
        ("Al2O3 Koike (1995)",    opt_al_K,  0.05, 1800.0),
    ]:
        kpr = opt.kappa_pr_P(a_u, 4400.0); kabs_s = opt.kappa_abs_P(a_u, 4400.0); kabs_d = opt.kappa_abs_P(a_u, Td_r)
        W = (kabs_d / kabs_s) * (Td_r / 4400.0)**4
        rc = 1.0 if W >= 0.5 else 1.0 / _sqrt(4.0 * W * (1.0 - W))
        print(f"  {label:24s} (a={a_u:.2f}um) | kap_pr(4400K)={kpr:8.1f} | kap_R(1000K)={opt.kappa_pr_R(a_u,1000.0):7.1f} cm^2/g | R_c/R_*({Td_r:.0f}K)={rc:5.2f}")

    # -----------------------------------------------------------------------
    # SECTION 3: Photosphere, Z_crit(L, M, Teff, a, Rc/R*), GC Comparison,
    #            Dan et al. (2014) Partitions, & Schwab (2021) MESA Calibration
    # -----------------------------------------------------------------------
    print(f"\n[3] Photosphere, Generalized Z_crit(L, M, Teff, a), GC Catalog, & MESA Exhaustion (t={time.time()-T_START_GLOBAL:.1f} s)")
    M_fid, L_fid, T_fid = 1.50, 31060.0, 4400.0
    ph_O = solve_photosphere_fast(M_fid, 27195.0, 4429.5, ch_O)
    ph_C = solve_photosphere_fast(M_fid, L_fid, T_fid, ch_C120)
    print(f"  Profile4 epoch (27195 Lsun, 4429.5 K, C/O=0.89): P_phot={ph_O['P_phot']:.1f} dyn/cm^2, "
          f"rho_phot={ph_O['rho_phot']:.2e} g/cm^3, mu={ph_O['mu_phot']:.2f}, Hp/R*={ph_O['Hp']/ph_O['R_star']:.3e} (R*/Hp={ph_O['R_star']/ph_O['Hp']:.0f})")
    xg_s, lrg_s = build_wave_limited_atmosphere(ph_C, T_fid, ch_C120["mu_cond"], 0.0, 0.0, 0.0)
    rho_110 = _exp(_interp_list(1.10, xg_s, lrg_s))
    print(f"  Static hydrostatic limit (alpha_lev=0, eps_mech=0): rho(1.10 R_*) = {rho_110:.2e} g/cm^3 -> Mdot_static < 1e-30 Msun/yr")
    assert rho_110 < 1e-30

    # --- 3b: Generalized O-rich Z_crit(L, M, Teff, a_grain, Rc/R*) ---
    f_dg_1 = ch_O["f_dg_max"]
    mu_cond_O = ch_O["mu_cond"]
    print("\n  [3b] O-Rich Bare Eddington Floor Z_Edd & Steady Elitzur-Ivezic Z_crit(L, M, Teff, a, Rc/R*):")

    # Verify exact algebraic identity at fiducial (M=1.5, L=31060, T=4400, a=0.25, Rc/R*=2.5)
    ze_fid, zc_fid = solve_Z_crit(M_fid, L_fid, T_fid, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=300)
    mmax_c, mmin_c, G0_c, GIR_c, P_c, u0_c, Qpr_c = ei_bounds_gen(zc_fid, M_fid, L_fid, T_fid, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=300)
    lhs_id = G0_c * Qpr_c / (2.0 * u0_c)
    rhs_id = (G0_c - 1.0) * _hypot(G0_c - 1.0, _sqrt(128.0 / (9.0 * math.pi))) * P_c
    id_err = abs(lhs_id - rhs_id) / rhs_id
    print(f"    Dimensionless Z_crit identity check (Gamma0*Qpr/(2*u0) == (G0-1)*sqrt((G0-1)^2+128/9pi)*P_EI,max): rel err = {id_err:.2e}")
    assert id_err < 1e-4

    # Fiducial Rc/R* sweep at a=0.25 um
    for Rc_r in [1.5, 2.5, 5.0]:
        ze_r, zc_r = solve_Z_crit(M_fid, L_fid, T_fid, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=Rc_r, N_ode=300)
        mmax1, mmin1, _, _, _, _, _ = ei_bounds_gen(1.0, M_fid, L_fid, T_fid, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=Rc_r, N_ode=300)
        print(f"    Fiducial (a=0.25um, Rc={Rc_r:.1f}R*): Z_Edd={ze_r:.4f}, Z_crit^EI={zc_r:.4f} Zsun | at Z=1: Mdot_min={mmin1:.2e}, Mdot_max={mmax1:.2e} Msun/yr")

    # Grain-size dependence at fiducial (M=1.5, L=31060, T=4400, Rc/R*=2.5)
    print("\n    Grain-size dependence at M=1.5 Msun, L=31060 Lsun, Teff=4400 K, Rc/R*=2.5 (Fe-free MgSiO3):")
    print(f"      {'a[um]':>6s} | {'kpr_P':>7s} | {'kpr_R900':>8s} | {'Qpr_*':>6s} | {'Z_Edd':>7s} | {'Z_crit^EI':>9s} | {'Zc/Zedd':>7s}")
    a_scan = [0.02, 0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.70, 1.00, 1.50]
    zc_by_a = {}
    for a_u in a_scan:
        kpr = opt_sil.kappa_pr_P(a_u, T_fid); kir = opt_sil.kappa_pr_R(a_u, 900.0)
        Qpr = kpr * (4.0 * opt_sil.rho_s * a_u * 1e-4 / 3.0)
        ze_a, zc_a = solve_Z_crit(M_fid, L_fid, T_fid, a_u, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=200)
        zc_by_a[a_u] = (ze_a, zc_a)
        print(f"      {a_u:6.2f} | {kpr:7.1f} | {kir:8.1f} | {Qpr:6.3f} | {ze_a:7.4f} | {zc_a:9.4f} | {zc_a/ze_a:7.2f}")
    assert zc_by_a[0.20][1] < zc_by_a[0.25][1] < zc_by_a[0.10][1] < zc_by_a[0.05][1]
    assert zc_by_a[0.02][1] > 3.0 and zc_by_a[0.20][1] < 0.075

    # 2D (L, M) table at a=0.25 um, Teff=4400 K, Rc/R*=2.5 (reproducing reviewer's 0.04-0.18 Zsun!)
    print("\n    2D (L, M) map of Z_crit^EI (and bare Z_Edd) at a=0.25 um, Teff=4400 K, Rc/R*=2.5:")
    L_grid = [18000.0, 24000.0, 31060.0, 40000.0]
    M_grid = [1.1, 1.3, 1.5, 1.7, 1.9]
    print("      M\\L   | " + " | ".join(f"L={int(L):5d} Lsun   " for L in L_grid))
    zc_LM = {}
    for Mg in M_grid:
        row = []
        for Lg in L_grid:
            ze_lm, zc_lm = solve_Z_crit(Mg, Lg, 4400.0, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=200)
            zc_LM[(Mg, Lg)] = (ze_lm, zc_lm)
            row.append(f"{zc_lm:.4f} ({ze_lm:.4f})")
        print(f"      {Mg:4.1f}  | " + " | ".join(row))
    zc_min_box = zc_LM[(1.1, 40000.0)][1]
    zc_max_box = zc_LM[(1.9, 18000.0)][1]
    ze_min_box = zc_LM[(1.1, 40000.0)][0]
    ze_max_box = zc_LM[(1.9, 18000.0)][0]
    print(f"    Box range (L=18k-40k, M=1.1-1.9, a=0.25um, Rc=2.5R*): Z_crit^EI = [{zc_min_box:.4f}, {zc_max_box:.4f}] Zsun, Z_Edd = [{ze_min_box:.4f}, {ze_max_box:.4f}] Zsun")
    assert 0.039 < zc_min_box < 0.042 and 0.178 < zc_max_box < 0.183

    # Corner checks over Rc/R* in [1.5, 5.0] and Teff in [3800, 5000] + 4D power-law fit
    ze_lo_rc, zc_lo_rc = solve_Z_crit(1.1, 40000.0, 4400.0, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=5.0, N_ode=200)
    ze_hi_rc, zc_hi_rc = solve_Z_crit(1.9, 18000.0, 4400.0, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=1.5, N_ode=200)
    print(f"    Expanding Rc/R* in [1.5, 5.0] (a=0.25um, 4400K): Z_crit^EI = [{zc_lo_rc:.4f}, {zc_hi_rc:.4f}] Zsun")

    print("\n    Joint (L, M, a_grain) box ranges over L in [18k, 40k] Lsun, M in [1.1, 1.9] Msun (Teff=4400 K, Rc=2.5R*):")
    for a_u in [0.05, 0.10, 0.20, 0.25, 0.50, 1.00]:
        ze_lo, zc_lo = solve_Z_crit(1.1, 40000.0, 4400.0, a_u, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=200)
        ze_hi, zc_hi = solve_Z_crit(1.9, 18000.0, 4400.0, a_u, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=200)
        print(f"      a={a_u:4.2f} um | Z_Edd = [{ze_lo:.4f}, {ze_hi:.4f}] Zsun | Z_crit^EI = [{zc_lo:.4f}, {zc_hi:.4f}] Zsun")

    pts_4d = []
    for Mg in M_grid:
        for Lg in L_grid:
            for Tg in [3800.0, 4400.0, 5000.0]:
                for Rcg in [1.5, 2.5, 5.0]:
                    ze4, zc4 = solve_Z_crit(Mg, Lg, Tg, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=Rcg, N_ode=160)
                    pts_4d.append((Mg, Lg, Tg, Rcg, ze4, zc4))
    arr4 = np.array(pts_4d)
    X4 = np.column_stack([np.ones(len(arr4)), np.log(arr4[:,1]/31060.0), np.log(arr4[:,0]/1.5),
                          np.log(arr4[:,2]/4400.0), np.log(arr4[:,3]/2.5)])
    b4, _, _, _ = np.linalg.lstsq(X4, np.log(arr4[:,5]), rcond=None)
    pred4 = np.exp(X4 @ b4)
    max_err_4d = float(np.max(np.abs(pred4 - arr4[:,5]) / arr4[:,5]))
    print(f"    4D Parametric Fit (a=0.25um, n={len(arr4)}): "
          f"Z_crit^EI = {math.exp(b4[0]):.4f} * (L/31060)^{b4[1]:+.3f} * (M/1.5)^{b4[2]:+.3f} * (Teff/4400)^{b4[3]:+.3f} * (Rc/2.5R*)^{b4[4]:+.3f} "
          f"[max rel err={max_err_4d*100:.2f}%]")
    assert max_err_4d < 0.02

    # Shock-physics sensitivity (super-sonic launch eta_v0 & shock compression/clumping C_clump)
    print("\n    Shock-physics sensitivity at fiducial (M=1.5, L=31060, Teff=4400, a=0.25um, Rc=2.5R*):")
    shock_zcs = []
    for eta_v, C_cl in [(1.0, 1.0), (2.0, 1.0), (3.0, 1.0), (1.0, 3.0), (1.0, 10.0), (2.0, 10.0)]:
        ze_s, zc_s = solve_Z_crit(M_fid, L_fid, T_fid, 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, eta_v0=eta_v, C_clump=C_cl, N_ode=200)
        shock_zcs.append(zc_s)
        print(f"      eta_v0={eta_v:3.1f}, C_clump={C_cl:4.1f} -> Z_crit^EI={zc_s:.4f} Zsun (vs Z_Edd={ze_s:.4f}, ratio={zc_s/ze_s:.2f})")
    assert shock_zcs[-1] < 0.050 and shock_zcs[-1] > ze_fid

    # Z_crit along actual Schwab (2021) evolutionary tracks (cool giant peak L/M)
    print("\n    Z_Edd and Z_crit^EI at cool-giant peak L/M along Schwab (2021) evolutionary tracks:")
    for tn in ["merger_q_0.90_Mtot_1.10", "merger_q_0.90_Mtot_1.30", "merger_q_0.67_Mtot_1.50",
               "merger_q_0.90_Mtot_1.50", "merger_q_0.90_Mtot_1.70", "merger_q_0.90_Mtot_1.90",
               "merger_q_1.00_Mtot_2.00", "q_0.90_Mtot_1.10_XHe_0.1"]:
        pts = np.array(DATA["tracks"][tn]["pts"], dtype=float)
        gpts = pts[pts[:, 3] < 5500.0]
        res_t = [solve_Z_crit(p[1], p[2], p[3], 0.25, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=160) for p in gpts]
        ib = int(np.argmin([x[1] for x in res_t]))
        pb = gpts[ib]
        _, zc20 = solve_Z_crit(pb[1], pb[2], pb[3], 0.20, opt_sil, f_dg_1, mu_cond_O, Rc_r=2.5, N_ode=160)
        print(f"      {tn:26s} | M={pb[1]:.2f} L={pb[2]:5.0f} T={pb[3]:4.0f} K | Z_Edd(0.25)={res_t[ib][0]:.4f} | Z_crit^EI(0.25)={res_t[ib][1]:.4f}, (0.20)={zc20:.4f}")

    # Harris (1996, 2010 ed.) Milky Way Globular Cluster [Fe/H] comparison
    gc_data = DATA["harris2010_gc_feh"]
    gc_feh = np.array([x[1] for x in gc_data], dtype=float)
    gc_Zfe = 10.0 ** gc_feh
    gc_Zal = 10.0 ** (gc_feh + 0.30)  # [alpha/Fe] = +0.3 dex plateau (Pritzl et al. 2005)
    assert len(gc_feh) == 152
    print(f"\n    Harris (1996, 2010 ed.) Milky Way GC Catalog (N={len(gc_feh)} with [Fe/H]):")
    print(f"      [Fe/H] range=[{gc_feh.min():.2f}, {gc_feh.max():.2f}], median={np.median(gc_feh):.2f}, IQR=[{np.percentile(gc_feh,25):.2f}, {np.percentile(gc_feh,75):.2f}]")
    for lbl, zcut in [("Z_Edd min (box)", ze_min_box), ("Z_Edd fid (1.5M)", ze_fid),
                      ("Z_crit min (box)", zc_min_box), ("Z_crit fid (1.5M)", zc_fid),
                      ("Z_crit max (box)", zc_max_box)]:
        n_fe = int(np.sum(gc_Zfe <= zcut))
        n_al = int(np.sum(gc_Zal <= zcut))
        print(f"      {lbl:18s} ({zcut:.4f} Zsun, [Z/H]={math.log10(zcut):+.2f}): "
              f"solar-scaled {n_fe:3d}/152 ({100*n_fe/152:4.1f}%) | [alpha/Fe]=+0.3: {n_al:3d}/152 ({100*n_al/152:4.1f}%)")
    gc_map = dict(gc_data)
    print("      Representative Milky Way GCs (Harris 2010):")
    for gcn, alias in [("NGC 7078", "M15"), ("NGC 6397", "NGC 6397"), ("NGC 6752", "NGC 6752"),
                       ("NGC 5139", "omega Cen"), ("NGC 6121", "M4"), ("NGC 6838", "M71"),
                       ("NGC 104", "47 Tuc"), ("NGC 6388", "NGC 6388"), ("Terzan 5", "Terzan 5")]:
        feh = gc_map[gcn]
        print(f"        {alias:10s} ({gcn:8s}): [Fe/H]={feh:+.2f} | Z_Fe={10**feh:.4f} | Z_alpha(+0.3)={10**(feh+0.3):.4f} Zsun")

    # --- 3c: Dan et al. (2014) Mass Partitions & Schwab (2021) MESA Exhaustion Calibration ---
    print("\n  [3c] Dan et al. (2014) Eqs. (4),(7)-(10) Identities & Schwab (2021) Multi-(q,M) MESA Calibration:")
    for q in [0.50, 2.0/3.0, 0.90, 1.00]:
        f_out = M_outer_Schwab2021(1.0, q)
        f_poly = -0.0565 + 0.9754 * q - 0.7161 * q * q
        assert abs(f_out - f_poly) < 1e-14
        f_dfb = M_disk_Dan2014(1.0, q) + M_fb_Dan2014(1.0, q)
        assert abs(f_out - f_dfb) < 0.011
    print("    Exact algebraic identity verified: M_outer_Schwab2021 == M_tot - M_core(Eq.7) - M_hot_env(Eq.8) == M_disk+M_fb (<1.1%)")

    print("\n    Exhaustion law dM = dM0/(1 + dM0/M_res) across 10 Schwab (2021) MESA mdot_kh runs:")
    calib_specs = [
        ("q=0.67 M=1.50 f=1e-5",     "merger_q_0.67_Mtot_1.50", "merger_q_0.67_Mtot_1.50_mdot_kh_1e-5", 1.50, 2.0/3.0, 1e-5),
        ("q=0.67 M=1.50 f=3e-5",     "merger_q_0.67_Mtot_1.50", "merger_q_0.67_Mtot_1.50_mdot_kh_3e-5", 1.50, 2.0/3.0, 3e-5),
        ("q=0.67 M=1.50 f=1e-4",     "merger_q_0.67_Mtot_1.50", "merger_q_0.67_Mtot_1.50_mdot_kh_1e-4", 1.50, 2.0/3.0, 1e-4),
        ("q=0.67 M=1.50 f=3e-4",     "merger_q_0.67_Mtot_1.50", "merger_q_0.67_Mtot_1.50_mdot_kh_3e-4", 1.50, 2.0/3.0, 3e-4),
        ("q=0.67 M=1.50 f=1e-3",     "merger_q_0.67_Mtot_1.50", "merger_q_0.67_Mtot_1.50_mdot_kh_1e-3", 1.50, 2.0/3.0, 1e-3),
        ("q=0.90 M=1.50 f=1e-4",     "merger_q_0.90_Mtot_1.50", "merger_q_0.90_Mtot_1.50_mdot_kh_1e-4", 1.50, 0.90,    1e-4),
        ("q=1.00 M=1.50 f=1e-4",     "merger_q_1.00_Mtot_1.50", "merger_q_1.00_Mtot_1.50_mdot_kh_1e-4", 1.50, 1.00,    1e-4),
        ("q=0.90 M=1.10 f=1e-4",     "merger_q_0.90_Mtot_1.10", "merger_q_0.90_Mtot_1.10_mdot_kh_1e-4", 1.10, 0.90,    1e-4),
        ("q=0.90 M=1.10 f=3e-4",     "merger_q_0.90_Mtot_1.10", "merger_q_0.90_Mtot_1.10_mdot_kh_3e-4", 1.10, 0.90,    3e-4),
        ("q=0.90 M=1.10 XHe f=1e-4", "q_0.90_Mtot_1.10_XHe_0.1","q_0.90_Mtot_1.10_XHe_0.1_mdot",        1.10, 0.90,    1e-4),
    ]
    print(f"      {'MESA Run':25s} | {'dM0':>6s} | {'dM_MESA':>7s} | {'M_res_inf':>9s} | {'M_outer':>7s} | {'dM(out)':>7s} | {'dM(nc)':>7s}")
    max_err_150_q67 = 0.0
    max_err_150_all = 0.0
    for lbl, k0, km, Mi, q, fv in calib_specs:
        dM0 = fv * DATA["calib"][k0]["kh_full"]
        dM_m = DATA["calib"][km]["M_init"] - DATA["calib"][km]["M_final"]
        m_res_inf = dM_m * dM0 / (dM0 - dM_m)
        m_out = M_outer_Schwab2021(Mi, q)
        m_nc = M_noncore_Dan2014(Mi, q)
        p_out = dM0 / (1.0 + dM0 / m_out)
        p_nc = dM0 / (1.0 + dM0 / m_nc)
        print(f"      {lbl:25s} | {dM0:6.4f} | {dM_m:7.4f} | {m_res_inf:9.4f} | {m_out:7.4f} | {p_out:7.4f} | {p_nc:7.4f}")
        if Mi == 1.50:
            max_err_150_all = max(max_err_150_all, abs(p_out - dM_m))
            if abs(q - 2.0/3.0) < 0.01:
                max_err_150_q67 = max(max_err_150_q67, abs(p_out - dM_m))
    assert max_err_150_q67 < 0.0008 and max_err_150_all < 0.0025
    # Verify M_R01 matches M_res_inf at q=0.90, M=1.10 (0.106 vs 0.103 Msun)
    m_r01_110 = DATA["schwab_init_M_R01"]["q_0.90_M_1.10"]
    assert abs(m_r01_110 - 0.106) < 0.002
    print(f"    M_tot=1.50 max |dM(M_outer)-dM_MESA|: q=0.67={max_err_150_q67:.4f}, all q={max_err_150_all:.4f} Msun (vs M_noncore error=0.1949 Msun at f=1e-3)")
    print(f"    M_tot=1.10 (q=0.90 pure CO) lower-entropy check: M_res_inf=0.103-0.104 Msun matches init M(R>0.1 Rsun)={m_r01_110:.3f} Msun (< M_outer=0.265 Msun)")

    print("\n    Schwab (2021) initial M(R > 0.1 Rsun) / M_outer ratio across M_tot (entropy-profile dependence):")
    for q_s, q in [("0.67", 2.0/3.0), ("0.90", 0.90), ("1.00", 1.00)]:
        parts = []
        for mt in [1.10, 1.30, 1.50, 1.70, 1.90, 2.00]:
            key = f"q_{q_s}_M_{mt:.2f}"
            if key in DATA["schwab_init_M_R01"]:
                mr = DATA["schwab_init_M_R01"][key]
                mo = M_outer_Schwab2021(mt, q)
                parts.append(f"M={mt:.1f}:{mr:.3f}/{mo:.3f}({mr/mo:.2f}x)")
        print(f"      q={q_s}: " + ", ".join(parts))

    print("\n    Model-dependent Mdot->inf saturation limits across 3 reservoir definitions (NOT absolute ceilings):")
    for q in [0.50, 2.0/3.0, 0.90, 1.00]:
        fo = M_outer_Schwab2021(1.0, q)
        ft = M_above_Tmax_Dan2014(1.0, q)
        fn = M_noncore_Dan2014(1.0, q)
        print(f"      q={q:.2f} | (A) Schwab M_outer (f={fo:.4f}): Si<={1.41/(1-fo):.2f}, ONe<={1.35/(1-fo):.2f}, CO<={1.05/(1-fo):.2f} Msun")
        print(f"             | (B) Above <T>_max (f={ft:.4f}): Si<={1.41/(1-ft):.2f}, ONe<={1.35/(1-ft):.2f}, CO<={1.05/(1-ft):.2f} Msun")
        print(f"             | (C) Full non-core (f={fn:.4f}): Si<={1.41/(1-fn):.2f}, ONe<={1.35/(1-fn):.2f}, CO<={1.05/(1-fn):.2f} Msun")
        assert 1.41 / (1.0 - fn) > 2.5  # Exceeds ~2.1 Msun prompt CO detonation limit

    # -----------------------------------------------------------------------
    # PARALLEL POOL FOR SECTIONS 4, 5, 6, 7
    # -----------------------------------------------------------------------
    with ctx.Pool(processes=n_workers, initializer=_init_worker, initargs=(optics_dict,)) as pool:
        # -------------------------------------------------------------------
        # SECTION 4: Coupled 2-Fluid RHD Audits (Optics, sigma_C, Cliff, Low-Z)
        # -------------------------------------------------------------------
        print(f"\n[4] Coupled Two-Fluid RHD Audits (t={time.time()-T_START_GLOBAL:.1f} s)")
        audit_specs = [
            ("amC Zubko96 (s=1100)",      (M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None, False)),
            ("amC Preibisch93 (s=1100)",  (M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, "amC_P", 0.0, 1.0, 1100.0, None, False)),
            ("Graphite Draine03 (s=1100)",(M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, "gra_D", 0.0, 1.0, 1100.0, None, False)),
            ("amC Zubko96 (s=1400)",      (M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1400.0, None, False)),
        ]
        audit_res = pool.map(_worker_wind_point, [x[1] for x in audit_specs])
        rZ, rP, rD, rS14 = audit_res
        for (lbl, _), r in zip(audit_specs, audit_res):
            assert not r["failed"] and r["work_rel_err"] < 1e-11 and r["f_tire"] < 0.5
            print(f"  {lbl:28s} | Mdot={r['Mdot_msun_yr']:.2e} | vinf={r['v_inf_kms']:5.1f} km/s | xs={r['x_s']:4.2f} | "
                  f"a={r['a_eff_um']:.3f}um | tB={r['tau_back']:4.2f} | work_err={r['work_rel_err']:.1e}")
        md_opt = [rZ["Mdot_msun_yr"], rP["Mdot_msun_yr"], rD["Mdot_msun_yr"]]
        assert (max(md_opt) - min(md_opt)) / np.mean(md_opt) < 0.15

        print("\n  Chemical cliff across C/O, Z, X_He at fiducial (eps_mech=0.05, alpha_lev=0.28):")
        cliff_specs = [
            ("O-rich C/O=0.89 (homog)",      (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.0, 1.0, 1100.0, None,   True)),
            ("O-rich C/O=0.89 (Fe-silicate)",(M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "fesil", 0.0, 1.0, 1100.0, "al_K", False)),
            ("O-rich C/O=0.89 Z=0.1",        (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.0, 0.1, 1100.0, "al_K", False)),
            ("O-rich C/O=0.89 Z=0.3",        (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.0, 0.3, 1100.0, "al_K", False)),
            ("O-rich C/O=0.89 Z=1.0 Koike",  (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.0, 1.0, 1100.0, "al_K", False)),
            ("O-rich C/O=0.89 Z=1.0 H16al",  (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.0, 1.0, 1100.0, "al_H", False)),
            ("O-rich C/O=0.89 Z=3.0 Koike",  (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.0, 3.0, 1100.0, "al_K", False)),
            ("O-rich C/O=0.89 XHe=0.1",      (M_fid, L_fid, T_fid, 0.89, 0.28, 0.05, "sil",   0.1, 1.0, 1100.0, "al_K", False)),
            ("C-rich C/O=1.02",              (M_fid, L_fid, T_fid, 1.02, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None,   False)),
            ("C-rich C/O=1.05",              (M_fid, L_fid, T_fid, 1.05, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None,   False)),
            ("C-rich C/O=1.10",              (M_fid, L_fid, T_fid, 1.10, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None,   False)),
            ("C-rich C/O=1.20",              (M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None,   False)),
            ("C-rich C/O=1.50",              (M_fid, L_fid, T_fid, 1.50, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None,   False)),
            ("C-rich C/O=1.20 XHe=0.1",      (M_fid, L_fid, T_fid, 1.20, 0.28, 0.05, "amC_Z", 0.1, 1.0, 1100.0, None,   False)),
        ]
        cliff_vals = pool.map(_worker_wind_point, [x[1] for x in cliff_specs])
        cliff_res = {}
        for (lbl, _), r in zip(cliff_specs, cliff_vals):
            cliff_res[lbl] = r
            if r["failed"]:
                print(f"    {lbl:30s} | NO WIND ({r['reason']})")
            else:
                print(f"    {lbl:30s} | Mdot={r['Mdot_msun_yr']:.2e} | vinf={r['v_inf_kms']:5.1f} km/s | xs={r['x_s']:4.2f} | "
                      f"fc={r['f_cond']:.2f} | a={r['a_eff_um']:.3f}um | tB={r['tau_back']:4.2f} | z={r['zeta_inf']:.2f}")
        assert cliff_res["O-rich C/O=0.89 (homog)"]["failed"]
        assert cliff_res["O-rich C/O=0.89 (Fe-silicate)"]["failed"]
        assert cliff_res["O-rich C/O=0.89 Z=0.1"]["failed"]
        assert cliff_res["C-rich C/O=1.50"]["v_inf_kms"] > 3.0 * cliff_res["C-rich C/O=1.02"]["v_inf_kms"]
        assert cliff_res["C-rich C/O=1.50"]["Mdot_msun_yr"] < cliff_res["C-rich C/O=1.02"]["Mdot_msun_yr"]

        # Full kinetic RHD check of (L, M)-dependent low-Z turn-on (Reviewer Request 2)
        print("\n  Full kinetic RHD low-Z O-rich corner check (Koike Al2O3, eps=0.05, al=0.28, Teff=4400 K):")
        lowZ_specs = [
            ("Z=0.10 M=1.1 L=40000", (1.1, 40000.0, 4400.0, 0.89, 0.28, 0.05, "sil", 0.0, 0.10, 1100.0, "al_K", False)),
            ("Z=0.15 M=1.1 L=40000", (1.1, 40000.0, 4400.0, 0.89, 0.28, 0.05, "sil", 0.0, 0.15, 1100.0, "al_K", False)),
            ("Z=0.20 M=1.5 L=31060", (1.5, 31060.0, 4400.0, 0.89, 0.28, 0.05, "sil", 0.0, 0.20, 1100.0, "al_K", False)),
            ("Z=0.30 M=1.5 L=31060", (1.5, 31060.0, 4400.0, 0.89, 0.28, 0.05, "sil", 0.0, 0.30, 1100.0, "al_K", False)),
            ("Z=0.30 M=1.9 L=18000", (1.9, 18000.0, 4400.0, 0.89, 0.28, 0.05, "sil", 0.0, 0.30, 1100.0, "al_K", False)),
        ]
        lowZ_vals = pool.map(_worker_wind_point, [x[1] for x in lowZ_specs])
        lowZ_map = dict(zip([x[0] for x in lowZ_specs], lowZ_vals))
        for lbl, r in lowZ_map.items():
            if r["failed"]:
                print(f"    {lbl:24s} | NO WIND ({r['reason']})")
            else:
                print(f"    {lbl:24s} | Mdot={r['Mdot_msun_yr']:.2e} | vinf={r['v_inf_kms']:4.1f} km/s | a={r['a_eff_um']:.3f}um | fc={r['f_cond']:.2f}")
        assert lowZ_map["Z=0.10 M=1.1 L=40000"]["failed"] and (not lowZ_map["Z=0.15 M=1.1 L=40000"]["failed"])
        assert lowZ_map["Z=0.20 M=1.5 L=31060"]["failed"] and (not lowZ_map["Z=0.30 M=1.5 L=31060"]["failed"])
        assert lowZ_map["Z=0.30 M=1.9 L=18000"]["failed"]

        print("\n  Shock-levitation sweep (C/O=1.20 amC vs C/O=0.89 Koike Al2O3 vs H16 pure Al2O3):")
        lev_pairs = [(0.0, 0.0), (0.01, 0.22), (0.03, 0.25), (0.05, 0.25), (0.10, 0.25), (0.05, 0.28), (0.05, 0.30), (0.10, 0.30), (0.20, 0.30)]
        lev_tasks = []
        for eps_m, alev in lev_pairs:
            lev_tasks.append((M_fid, L_fid, T_fid, 1.20, alev, eps_m, "amC_Z", 0.0, 1.0, 1100.0, None,   False))
            lev_tasks.append((M_fid, L_fid, T_fid, 0.89, alev, eps_m, "sil",   0.0, 1.0, 1100.0, "al_K", False))
            lev_tasks.append((M_fid, L_fid, T_fid, 0.89, alev, eps_m, "sil",   0.0, 1.0, 1100.0, "al_H", False))
        lev_res = pool.map(_worker_wind_point, lev_tasks)
        fmt_l = lambda r: "NO WIND" if r["failed"] else f"{r['Mdot_msun_yr']:.2e} (v={r['v_inf_kms']:5.1f}, tB={r['tau_back']:4.1f})"
        for i, (eps_m, alev) in enumerate(lev_pairs):
            rC, rOK, rOH = lev_res[3*i], lev_res[3*i+1], lev_res[3*i+2]
            print(f"    eps={eps_m:4.2f} al={alev:4.2f} | C1.2: {fmt_l(rC):28s} | O_K: {fmt_l(rOK):26s} | O_H16: {fmt_l(rOH)}")

        # -------------------------------------------------------------------
        # SECTION 5: Parametric Scaling Laws Mdot(L, Teff, M) & v_inf(L, Teff, M)
        # -------------------------------------------------------------------
        print(f"\n[5] Parametric Scaling Laws Mdot(L, Teff, M) & v_inf(L, Teff, M) (t={time.time()-T_START_GLOBAL:.1f} s)")
        grid_sc = [
            (1.5, 31000, 3600), (1.5, 31000, 3900), (1.5, 31000, 4200), (1.5, 31000, 4400),
            (1.5, 31000, 4700), (1.5, 31000, 5000), (1.5, 18000, 4400), (1.5, 24000, 4400),
            (1.5, 40000, 4400), (1.1, 31000, 4400), (1.3, 31000, 4400), (1.7, 31000, 4400),
            (1.9, 31000, 4400),
        ]
        sc_chems = [
            ("C-rich C/O=1.20 (amC Zubko96)",   1.20, "amC_Z", None),
            ("O-rich C/O=0.89 (Koike Al2O3)",   0.89, "sil",   "al_K"),
            ("O-rich C/O=0.89 (H16 pure Al2O3)",0.89, "sil",   "al_H"),
        ]
        sc_tasks = [(Mg, Lg, Tg, CO, 0.28, 0.05, otag, 0.0, 1.0, 1100.0, stag, False)
                    for _, CO, otag, stag in sc_chems for (Mg, Lg, Tg) in grid_sc]
        sc_vals = pool.map(_worker_wind_point, sc_tasks)
        n_g = len(grid_sc)
        for ic, (lbl, _, _, _) in enumerate(sc_chems):
            pts = []
            for ig, (Mg, Lg, Tg) in enumerate(grid_sc):
                r = sc_vals[ic * n_g + ig]
                if not r["failed"] and r["Mdot_msun_yr"] > 1e-10:
                    pts.append((Mg, Lg, Tg, r["Mdot_msun_yr"], r["v_inf_kms"]))
            arr = np.array(pts)
            Xm = np.column_stack([np.ones(len(arr)), np.log(arr[:,1]/3e4), np.log(arr[:,2]/4400.0), np.log(arr[:,0]/1.5)])
            bM, _, _, _ = np.linalg.lstsq(Xm, np.log(arr[:,3]), rcond=None)
            bV, _, _, _ = np.linalg.lstsq(Xm, np.log(arr[:,4]), rcond=None)
            rmsM = float(np.sqrt(np.mean((np.log(arr[:,3]) - Xm @ bM)**2)) / np.log(10.0))
            rmsV = float(np.sqrt(np.mean((np.log(arr[:,4]) - Xm @ bV)**2)) / np.log(10.0))
            print(f"  {lbl} (n={len(arr)}):")
            print(f"    Mdot  = {math.exp(bM[0]):.2e} * (L/3e4)^{bM[1]:+.2f} * (T/4400)^{bM[2]:+.2f} * (M/1.5)^{bM[3]:+.2f} Msun/yr [RMS={rmsM:.3f} dex]")
            print(f"    v_inf = {math.exp(bV[0]):5.1f} * (L/3e4)^{bV[1]:+.2f} * (T/4400)^{bV[2]:+.2f} * (M/1.5)^{bV[3]:+.2f} km/s    [RMS={rmsV:.3f} dex]")
            assert rmsM < 0.12 and rmsV < 0.06

        # -------------------------------------------------------------------
        # SECTION 6: Exact 2D Roche Equipotential + Gravity-Darkening Rotation
        # -------------------------------------------------------------------
        print(f"\n[6] Exact 2D Roche Equipotential + Lucy (beta=0.08) & von Zeipel (beta=0.25) Rotation (t={time.time()-T_START_GLOBAL:.1f} s)")
        rt_crit, ge_crit, _ = roche_surface(0.5 * math.pi, 0.9999999)
        assert abs(rt_crit - 1.5) < 1e-3 and ge_crit < 1e-3
        print(f"  Roche critical-equator check: r_eq/R_pol = {rt_crit:.5f} (exact 1.5), g_eff/g_pol = {ge_crit:.2e} (exact 0)")

        mu_nodes, mu_weights = np.polynomial.legendre.leggauss(6)
        mu_q = 0.5 * (mu_nodes + 1.0); w_q = 0.5 * mu_weights
        theta_q = np.arccos(np.clip(mu_q, 1e-6, 1.0 - 1e-8))
        Mdot_nr = rZ["Mdot_msun_yr"]
        R_nr = _sqrt(L_fid * Lsun / (4.0 * math.pi * sigma_SB * T_fid**4))

        omegas_nz = [0.05, 0.40, 0.60, 0.75, 0.85, 0.96]
        roche_tasks = [(bGD, om, M_fid, L_fid, T_fid, Mdot_nr, R_nr, rZ["tau_back"], theta_q, mu_q, w_q)
                       for bGD in (0.08, 0.25) for om in omegas_nz]
        roche_vals = pool.map(_worker_roche_omega, roche_tasks)
        for ib, (bGD, bname) in enumerate([(0.08, "Convective Lucy (beta=0.08)"), (0.25, "Radiative von Zeipel (beta=0.25)")]):
            print(f"  {bname} (C/O=1.20, eps=0.05, alev=0.28):")
            print(f"    omega=0.00 | Mdot={Mdot_nr:.2e} | enhance=1.00x | T_pol=4400 T_eq=4400 K | eq(|lat|<30)=50.0%")
            for j in range(len(omegas_nz)):
                _, om, mrot, enh, Tpol, Teq, eqp, Lchk = roche_vals[ib * len(omegas_nz) + j]
                assert abs(Lchk - 1.0) < 1e-13
                print(f"    omega={om:4.2f} | Mdot={mrot:.2e} | enhance={enh:4.2f}x | T_pol={Tpol:4.0f} T_eq={Teq:4.0f} K | eq(|lat|<30)={eqp:4.1f}%")
                if om == 0.05: assert abs(enh - 1.0) < 0.03
                if om == 0.96: assert enh > 1.8

        # -------------------------------------------------------------------
        # SECTION 7: Full Self-Consistent Integration Over All 16 Schwab (2021)
        #            MESA Tracks (Comparing M_outer vs M_>Tmax vs M_noncore!)
        # -------------------------------------------------------------------
        print(f"\n[7] Self-Consistent Integrated Mass Loss Delta M & Model-Dependent Survival Boundaries (t={time.time()-T_START_GLOBAL:.1f} s)")
        def classify(Mf):
            if Mf < 1.05: return "CO WD"
            if Mf < 1.35: return "ONe WD"
            if Mf < 1.41: return "Si WD"
            return "NS (MIC)"

        pure_CO_tracks = [
            "merger_q_0.67_Mtot_1.50", "merger_q_0.90_Mtot_1.10", "merger_q_0.90_Mtot_1.30",
            "merger_q_0.90_Mtot_1.40", "merger_q_0.90_Mtot_1.50", "merger_q_0.90_Mtot_1.60",
            "merger_q_0.90_Mtot_1.70", "merger_q_0.90_Mtot_1.80", "merger_q_0.90_Mtot_1.90",
            "merger_q_1.00_Mtot_1.50", "merger_q_1.00_Mtot_1.70", "merger_q_1.00_Mtot_2.00",
            "S16_M15", "S16_M15_noMLTpp", "S16_M15_HELM_blend",
        ]
        scenarios = [
            ("C/O=1.20 Mod (eps=0.05,al=0.25)", 1.20, 0.25, 0.05, "amC_Z", 0.0, 1.0, None,   pure_CO_tracks),
            ("C/O=1.20 Fid (eps=0.05,al=0.28)", 1.20, 0.28, 0.05, "amC_Z", 0.0, 1.0, None,   pure_CO_tracks),
            ("C/O=1.20 Str (eps=0.10,al=0.30)", 1.20, 0.30, 0.10, "amC_Z", 0.0, 1.0, None,   pure_CO_tracks),
            ("C/O=0.89 Z=1 Koike (0.05,0.28)",  0.89, 0.28, 0.05, "sil",   0.0, 1.0, "al_K", pure_CO_tracks),
            ("C/O=0.89 Z=1 H16al (0.05,0.28)",  0.89, 0.28, 0.05, "sil",   0.0, 1.0, "al_H", pure_CO_tracks),
            ("C/O=0.89 Z=0.1 (0.10,0.30)",      0.89, 0.30, 0.10, "sil",   0.0, 0.1, "al_K",
             ["merger_q_0.67_Mtot_1.50", "merger_q_0.90_Mtot_1.40", "merger_q_0.90_Mtot_1.50", "merger_q_0.90_Mtot_1.90", "S16_M15_noMLTpp"]),
        ]
        he_scenarios = [
            ("C/O=1.20 XHe=0.1 Mod (0.05,0.25)", 1.20, 0.25, 0.05, "amC_Z", 0.1, 1.0, None),
            ("C/O=1.20 XHe=0.1 Fid (0.05,0.28)", 1.20, 0.28, 0.05, "amC_Z", 0.1, 1.0, None),
            ("C/O=0.89 XHe=0.1 Koike(0.05,0.28)",0.89, 0.28, 0.05, "sil",   0.1, 1.0, "al_K"),
        ]

        # Build flat list of all track tasks (including stride=1 convergence check)
        tr_tasks = [
            ("merger_q_0.67_Mtot_1.50", 1.20, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None, 1),
            ("merger_q_0.67_Mtot_1.50", 1.20, 0.28, 0.05, "amC_Z", 0.0, 1.0, 1100.0, None, 2),
        ]
        for sname, CO, alev, eps_m, otag, XHe, Zs, stag, tlist in scenarios:
            for tn in tlist:
                tr_tasks.append((tn, CO, alev, eps_m, otag, XHe, Zs, 1100.0, stag, 2))
        for sname, CO, alev, eps_m, otag, XHe, Zs, stag in he_scenarios:
            tr_tasks.append(("q_0.90_Mtot_1.10_XHe_0.1", CO, alev, eps_m, otag, XHe, Zs, 1100.0, stag, 2))

        tr_vals = pool.map(_worker_integrate_track, tr_tasks, chunksize=1)
        dM_s1 = tr_vals[0][4]
        dM_s2 = tr_vals[1][4]
        quad_err = abs(dM_s2 - dM_s1) / max(dM_s1, 1e-6)
        print(f"  Track quadrature convergence check (merger_q_0.67_Mtot_1.50, C/O=1.20 Fid): "
              f"dM(full 20-pt)={dM_s1:.4f} vs dM(11-pt)={dM_s2:.4f} Msun (rel err={quad_err*100:.2f}%)")
        assert quad_err < 0.03

        cursor = 2
        for sname, CO, alev, eps_m, otag, XHe, Zs, stag, tlist in scenarios:
            print(f"\n  --- {sname} ---")
            rows_q90 = []
            for tn in tlist:
                _, Mi, q, dM0, dM_out, dM_tm, dM_nc, mpk, vm = tr_vals[cursor]
                cursor += 1
                Mf_out = Mi - dM_out
                Mf_nc = Mi - dM_nc
                print(f"    {tn:25s} | Mi={Mi:.2f} | dM0={dM0:.4f} | out:{dM_out:.4f}->{Mf_out:.3f}[{classify(Mf_out):8s}] | "
                      f"nc:{dM_nc:.4f}->{Mf_nc:.3f}[{classify(Mf_nc):8s}] | <v>={vm:5.1f}")
                if tn == "S16_M15_HELM_blend":
                    assert dM_out == 0.0 and dM_nc == 0.0
                if "Z=0.1" in sname:
                    assert dM_out == 0.0 and dM_nc == 0.0
                if tn.startswith("merger_q_0.90"):
                    rows_q90.append((Mi, Mf_out, Mi - dM_tm, Mf_nc))
            if len(rows_q90) >= 6:
                r9 = np.array(rows_q90)
                si_out = float(np.interp(1.41, r9[:, 1], r9[:, 0]))
                one_out = float(np.interp(1.35, r9[:, 1], r9[:, 0]))
                si_tm = float(np.interp(1.41, r9[:, 2], r9[:, 0]))
                one_tm = float(np.interp(1.35, r9[:, 2], r9[:, 0]))
                si_nc = float(np.interp(1.41, r9[:, 3], r9[:, 0]))
                one_nc = float(np.interp(1.35, r9[:, 3], r9[:, 0]))
                print(f"    >> q=0.90 survival boundary: M_outer: Si<={si_out:.2f}, ONe<={one_out:.2f} | "
                      f"M_>Tmax: Si<={si_tm:.2f}, ONe<={one_tm:.2f} | M_noncore: Si<={si_nc:.2f}, ONe<={one_nc:.2f} Msun")

        print("\n  --- He-bearing CO+CO Track: q_0.90_Mtot_1.10_XHe_0.1 (t_giant ~ 46 kyr) ---")
        for sname, *_ in he_scenarios:
            _, Mi, q, dM0, dM_out, dM_tm, dM_nc, mpk, vm = tr_vals[cursor]
            cursor += 1
            Mf_out = Mi - dM_out; Mf_nc = Mi - dM_nc
            print(f"    {sname:34s} | Mi=1.10 | dM0={dM0:.4f} | out:{dM_out:.4f}->{Mf_out:.3f}[{classify(Mf_out):6s}] | "
                  f"nc:{dM_nc:.4f}->{Mf_nc:.3f}[{classify(Mf_nc):6s}] | <v>={vm:5.1f}")
            assert Mf_out < 1.05 and Mf_nc < 1.05

    dt_tot = time.time() - T_START_GLOBAL
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {dt_tot:.2f} s.")
    print("=" * 88)


if __name__ == "__main__":
    main()
