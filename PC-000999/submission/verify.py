#!/usr/bin/env python3
"""
Self-Contained Verification Script for Physics Commons Problem PC-000999 (PC-999):
"The iron-opacity discrepancy at the base of the solar convection zone"

Reproduces and asserts every quantitative result in SOLUTION.md across four parts:
  Part 1: Non-relativistic direct-photoionization CI audit of open-L-shell Fe16+
          (2s^2 2p^5 3p ^1S_0) and closed-shell control (2s^2 2p^6 ^1S_0):
          (1A) Exact 1-orbital bound-vs-continuum completeness theorem demonstrating
               length-gauge bound-only overshoot (+8.1% at n<=8, eps=5 Ha) vs
               velocity-gauge monotonic convergence;
          (1B) 4-basis balanced initial (H^(8)) + final (H^(7)) singles CI across
               n<=3, 4, 6 (and n<=8 check) in both Length and Velocity gauges, showing
               length-gauge divergence vs velocity-gauge convergence across all 4 bases;
          (1C) Exact Roothaan-Hall HF closed-shell Brillouin control (BasisA_HF) and
               balanced singles+doubles (2p2h, with 3d) CI at n<=4 across 3 bases;
          (1D) Balanced initial+final CI even+odd thermal LTE average at T_e=180 eV
               across 3 bases;
          (1E) Fe15+ vs Fe16+/Fe17+ 2p-orbital contraction, non-orthogonal spectator
               overlap, and radial grid convergence.
          Scope explicitly restricted to non-relativistic direct photoionization
          (relativistic Dirac-Coulomb FAC n<=8 doubles and bound-bound/autoionization
          CI are not tested here and remain open).
  Part 2: Hartree-Fock, Stobbe, 3D HNC_ASD plasma-screened, Saha-Boltzmann LTE, and
          H-like Mg11+ Lyman-wing audit of Mg K-shell opacity, restricting the rigorous
          K-shell continuum ceiling strictly to E >= 1800 eV (above the 1744.6 eV
          Mg11+ Ly-beta line wing; the earlier bound-free-only 1760 eV bound and the
          SCO-RCG-referenced 1800 eV Z2624 Fe-shift bias limits are both withdrawn).
  Part 3: Direct vector-data, full-L-shell ceiling, high-energy slope, and optical-depth
          audit of published Z-machine Cr, Fe, and Ni spectra (Bailey+15, Nagayama+19,
          OP, Zhou+26 Figs. 4c & 5a-c), quantifying above-threshold Fe screening
          propagation in Fig. 4c (retaining Zhou+26's Mg ramp at E <= 1750 eV) and
          +37.2% Ni integrated-absorption overprediction in Fig. 5c.
  Part 4: Relativistic Dirac Pauli-blocking 1s->2p oscillator strength across Fe16+..Fe20+
          (correcting prior submission #10083), calibrated to Buldgen+25 (arXiv:2504.06891)
          & Krief+16 (arXiv:1601.01930 Table 1), two-multiplier convex KKT Pareto frontier
          (Pauli-TRK + cold-Fe ceiling + Hoarty+23 NIF burn-through, verified via primal-dual
          gap < 1e-9), and direct substitution of digitized Bailey+15 Fe spectra into solar BCZ.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network, no external files.
"""
import base64
import json
import time
import zlib
from itertools import combinations
from math import factorial
import numpy as np
from scipy.fft import dst
from scipy.integrate import simpson
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.special import erfcx

# ==============================================================================
# CODATA 2018 PHYSICAL CONSTANTS
# ==============================================================================
RY_EV = 13.605693122994
HA_EV = 2.0 * RY_EV
ALPHA = 1.0 / 137.035999084
C_AU = 1.0 / ALPHA
A0_CM = 5.29177210903e-9
N_A = 6.02214076e23
E_ESU = 4.80320471257e-10
M_E = 9.1093837015e-28
C_CGS = 2.99792458e10
H_CGS = 6.62607015e-27
EV_ERG = 1.602176634e-12
KB_CGS = 1.380649e-16
SIGMA_T = 6.6524587321e-25

C_F_CM2_EV = (np.pi * E_ESU**2 * H_CGS / (M_E * C_CGS)) / EV_ERG
MASSES = {'Mg': 24.305, 'Cr': 51.9961, 'Fe': 55.845, 'Ni': 58.6934}
K_PER_F = {el: (N_A / A) * C_F_CM2_EV for el, A in MASSES.items()}

# ==============================================================================
# EMBEDDED PUBLISHED DATA (EXACT PROVENANCE)
# 1. Lossless delta-encoded vector polyline vertices extracted directly from the
#    arXiv LaTeX PDF figures of Zhou et al. (2026, arXiv:2607.21238):
#      - figure4.pdf Panel (c): Fe plasma OP [Nagayama+19], SC, SC+Scr, CI+Scr
#      - figure5.pdf Panels (a)-(c): Cr (Nagayama+19), Fe (Bailey+15), Ni (Nagayama+19)
#        Experiment, OP, and Zhou+26 (with & without Mg subtraction correction).
#    Encoding: JSON dict {key: [delta_E_0p1eV, delta_kappa_cm2g]} compressed with zlib+b64.
# ==============================================================================
PUBLISHED_SPECTRA_B64 = (
    "eNrtfUvPLLtu3X/xuBvQW6pML2IggzwAz3Jh3IHh2J7EgZEAAYL892itRapU/fr6HNtxHGyc8/XurtKDoiiKksil//Vn/+Xv"
    "/qb81Z/+43/6s3/zxz/GGEK4xXoLN/y19e/jE/zFeIt9fiuXlJ//tXz+oF0fXFPjE2V3+wyrpvM9Pmf2PWOzb1aq0r2swlM+"
    "P/fir2/aRkTbSOpbyrZKiWn70S7FtUtV1/fXdvbt7SzwubA9m76z3vam3rBleP9G+dpT0853z7liuTzot3isFtjXs7h+IaM/"
    "VHR+H2fx2UrTa5bo6cZea76l8PRur3dcankso6uu2Rp8SxE/PE2s5xc+VmF9z1qd1r4KTeiQWeC4NLRb3r6RyNwpMiczeLH6"
    "m687S2G6btmROON5ybdjSz/UJRnFpWw1zS8z86Qosh2Nj4+V51CehIpyuuXBd/o7mzSsKXo+Kw58mMp6G/jcWMJ6K+hp83GJ"
    "8yNF0tdvaf4PLh78O/BoJiENSDxfx6GHiTQmpEHiKkaTZPTXcatIFSuzBT6v8/n8Uiidg6REaq1wYJT0wR+56h/9Snw15lD7"
    "y9sf0xHarfTbff7FSfh9llVminuemdqk7J5yu+HHvUxSSp9Jxywl53K7t9mRacwnddaaZg/NXHEvbZI0vx1sSGHPZ3RKIjsL"
    "xS+TzWRHQT/GceCNkmR2rbKCsjvqL5Nv/IIxkm/3WNKkYr6c9cQj8N/SZ5o8ptqcJN5RWI99awJojAW03JHUMg0VpgbMVs/8"
    "d/AAD+91Clae+e+5DxXJ2kUouMZ3k61HqEo9ZtfcwR/yCPxAE+afWuKMuh+zr8W2+U1pJxPQdpITwbT77NEyvxaRSopQGZPj"
    "oyYUOnsuMU3srUyBamQLFMbMhDJm1tZAX58qvwdVdU9HTSx3VgjOgRPsYfGJLPG+TDfxMKgTnMxZcGBqEEPO1ITWDFGFJqMd"
    "JBy9VMTWQDkJzg80af7T2sHeEJdnDj6AWPaINmeTtEHGY/jMx5Vij76fYj4wmkEMmAbJTJj2e2xGIZvJxoI9dzKWjBPFXdyl"
    "3JMm1I0PcBRyMemiHYHmoHIw4D5Cp4TfKY4qJBo3ZyF8gqECytAqjli8nVSD+SBUnZBUsvc0h1PydMdYbBML2YnIyL8i0caf"
    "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"
    "UBfO6fBb5U4UTJouB7N+0Af4gHHUKqJ7o/vS9qY5NXbuB3TiD2liFgoIQlWmVUOoK+1mHLOgyeMKm7HCXLYNLflQ1+5cwomG"
    "9jBkQqsAnUM086ee1dPxtIn/mXY3dlAJHQOuOGDVHfhH6BoBfGFzkXYN90EYbwUTlkFBNDIgKkmZD8QN0ZRm0Hhm4FJc7qwN"
    "Eey0P5pCewTcAx/l6hyqiqKBZMBCFKCPQJLMskeEmh202QbbZHTXVj+9RLhYgY1B/DTF1AHcjFHzRXs9vh6hc3AluhoFlrZT"
    "YwfdyB3FjaVEh2WOgJZPN1AGNQWipXGZw+gvbjZF8wRoOAcS/JwsIQg74ufW8S8D4RCnbQE2UC+0nxKChSYvM3whZOKN4nZ2"
    "sD3Gu59uBbZB20HF8FbgXEwLd5izOBdQMOlB7uRJ5fokmDcv7cAkwxK28zD/53ozG1kRSVnu376LNutSUFWRH65OVRk+V8zp"
    "Wusq26dMZmDSFT+cDsXwys9FiIa2sUVBZWy+aaWqou9y3DULPjI8Pau9fZzZueCQxN+CmdbBOi8uKSVBvSj6ndn6YU4T1IMY"
    "Xt0ch0O3DTuFYw0FjFcP4eLqi5JiAsGQwGHexyIawYCHmdikWfh/rFeBWjLMjTCugzFsEmXDIA4Yd5+1Dk7dVhvNYv/NtU+r"
    "2WOFfGWL6nL/bkRQdJKUKv2y6UDNYVDNeDfoITlMW/VCCDhk9bMKxldoXapVlflA//lfuw90R7Chubedjs7VPKPycp3bXYSz"
    "vd3f1c1zuq5n+fIrXPy96lPOq0v14zeVFjZX3Fd1lku5j07OHPp5Oag++j2X9WYvNr/1jD4dXR9TXX8dRlZ9qu/65GzWcXmK"
    "NMfFvXdnze76+8IN23zc6nJ0Izbl/h4KWN64J3fjWWqMq/LnP8v4DL5bHhySr++Ph2LaUy+4n+lG1etk7VLJY4putG9e0I/1"
    "Hg/ZLg7TdSv1e9DhlJ4gh5eT9C+84d+KN7xR+k8DNrzl/IU0/E+ANJzCvzzOMFn+/xbMsLlA/3+AMjyXVU02IrFEx4KAJRyq"
    "gVsSW6pzhwKqBtu+3HWHz2qnqe9Al9NgYvxmmBPlApTlCocgvLGSvELDZ65MOjc+caIgONBhQJxKwaVKckTWac4Q9XgYLgYx"
    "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"
)

# 2. Published Zhou et al. (2026, arXiv:2607.21238) Fig. 3(a) & 3(b) vector direct PI
#    cross sections (numeric ordinate values; note Fig. 3 prints 10^-18 cm^2 on y-axis
#    though physical values match 10^-19 cm^2 and Fig. 4b's ~3500 cm^2/g):
ZHOU_FIG3A_2P6 = {
    'SC': {1280: 3.6751, 1460: 3.2598, 1600: 2.5333, 1800: 1.8470, 2000: 1.4182},
    'CI': {1280: 3.6145, 1460: 3.3153, 1600: 2.5649, 1800: 1.8652, 2000: 1.4311},
}
ZHOU_FIG3B_2P53P = {
    'SC': {1350: 3.1073, 1460: 3.2559, 1600: 2.5132, 1800: 1.8268, 2000: 1.3788},
    'CI': {1350: 3.6643, 1460: 3.7608, 1600: 2.8154, 1800: 2.0060, 2000: 1.4927},
}

# 3. Tick-calibrated pixel trace (linear tick-fit max residual <= 0.46 px ~ 4 cm^2/g)
#    from Zhou et al. (2026) Supplemental Fig. S2 (mg_opacity_comparison.png,
#    T_e=182 eV, n_e=3.1e22 cm^-3). Note PrismSPECT curve ends at ~1767 eV (7.02 A),
#    matching the short-wavelength edge of Bailey et al. (2015) Extended Data Fig. 2d:
ZHOU_FIGS2_MG = {
    'This_work':   {1620: 635.0, 1680: 1126.0, 1745: 5106.0, 1760: 3765.0,
                    1800: 3392.0, 1820: 3298.0, 1850: 3184.0, 1870: 3061.0, 1895: 3019.0},
    'Te3_ne_m25':  {1620: 474.0, 1680:  993.0, 1745: 5639.0, 1760: 3349.0,
                    1800: 2986.0, 1820: 2920.0, 1850: 2873.0, 1870: 2721.0, 1895: 2740.0},
    'Linear_ramp': {1680: 937.0},
    'PrismSPECT':  {1620: 521.0, 1680: 1711.0, 1745: 4043.0, 1760: 2419.0, 1767: 2410.0},
}

# 4. Buldgen et al. (2025, Nat. Commun. 16, 693, arXiv:2504.06891) vector EPS solar-BCZ opacities [cm^2/g]:
BULDGEN25_BCZ = {
    'AGSS09': {'OPAS21_Ref': 17.03, 'OPAS15_Ref': 17.24, 'Seismic': 18.26},
    'AAG21':  {'OPAL_Ref': 17.13, 'Seismic': 18.79, 'SCORCG_Ref': 22.97, 'SCORCG_Seismic': 23.26},
}
# Krief, Feigel & Gazit (2016, ApJ 821, 45, arXiv:1601.01930) Table 1 AGSS09 BCZ opacity fractions:
KRIEF16_OPAC_FRAC = {'O': 0.318, 'Fe': 0.249, 'Ne': 0.184, 'Mg': 0.0731, 'H': 0.0402, 'Si': 0.0238}

# 5. Pain & Benredjem (2025, arXiv:2509.00207) Table 1 Fe average-atom subshell populations
#    at T = 182 eV, rho = 0.17 g/cm^3:
PAIN25_SUBSHELLS = {'1s': 2.000, '2s': 1.637, '2p': 4.328, '3p': 0.1468, 'n_ge_3': 1.033, 'N_LM': 6.998}


def load_embedded_spectra():
    enc = json.loads(zlib.decompress(base64.b64decode(PUBLISHED_SPECTRA_B64)))
    out = {}
    for k, (de, dk) in enc.items():
        E = np.cumsum(de) * 0.1
        kap = np.cumsum(dk).astype(float)
        out[k] = (E, kap)
    return out


# ==============================================================================
# SHARED ATOMIC & PLASMA RADIAL SOLVERS
# ==============================================================================
def make_grid(N, r_min=1e-5, r_max=20.0):
    x = np.linspace(np.log(r_min), np.log(r_max), N)
    dx = x[1] - x[0]
    r = np.exp(x)
    return x, dx, r, np.sqrt(r)


def Yk(Pa, Pb, k, r, dx):
    N = len(r)
    f = Pa * Pb
    g1 = f * (r**(k + 1))
    I1 = np.zeros(N); I1[1:] = np.cumsum(0.5 * (g1[:-1] + g1[1:]) * dx)
    g2 = f * (r**(-k))
    I2 = np.zeros(N); I2[:-1] = np.cumsum((0.5 * (g2[:-1] + g2[1:]) * dx)[::-1])[::-1]
    return I1 * (r**(-k)) + I2 * (r**(k + 1))


def hartree_pot(rho, r, dx):
    N = len(r)
    g1 = rho * r
    I1 = np.zeros(N); I1[1:] = np.cumsum(0.5 * (g1[:-1] + g1[1:]) * dx)
    I2 = np.zeros(N); I2[:-1] = np.cumsum((0.5 * (rho[:-1] + rho[1:]) * dx)[::-1])[::-1]
    return I1 / r + I2


def Rk(Pa, Pb, Pc, Pd, k, x, r, dx):
    return simpson(Pa * Pc * (Yk(Pb, Pd, k, r, dx) / r) * r, x=x)


def solve_bound_schr(V, l, n_nodes, E_lo, E_hi, x, dx, r, sr, Z):
    N = len(r)
    def shoot(E):
        q = (l + 0.5)**2 + 2.0 * r**2 * (V - E)
        tp = np.where(q < 0)[0]
        if len(tp) == 0: return -1, 1.0, None
        m = tp[-1]
        if m < 20: return -1, 1.0, None
        if m > N - 20: return 999, -1.0, None
        c1 = (1.0 - dx**2 * q / 12.0).tolist()
        c0 = (2.0 + 10.0 * dx**2 * q / 12.0).tolist()
        u = [0.0] * N
        u[0] = float(r[0]**(l + 0.5) * (1.0 - Z * r[0] / (l + 1)))
        u[1] = float(r[1]**(l + 0.5) * (1.0 - Z * r[1] / (l + 1)))
        nodes = 0
        for i in range(1, m + 1):
            ui1 = (c0[i] * u[i] - c1[i - 1] * u[i - 1]) / c1[i + 1]
            u[i + 1] = ui1
            if ui1 * u[i] < 0.0: nodes += 1
        d_out = (u[m + 1] - u[m - 1]) / (2.0 * dx * u[m])
        ui = [0.0] * N; ui[N - 1] = 1e-30
        ui[N - 2] = float(1e-30 * np.exp(np.sqrt(max(q[N - 1], 1e-12)) * dx))
        for i in range(N - 2, m - 1, -1):
            um1 = (c0[i] * ui[i] - c1[i + 1] * ui[i + 1]) / c1[i - 1]
            ui[i - 1] = um1
            if abs(um1) > 1e80:
                for kk in range(i - 1, N): ui[kk] *= 1e-80
        d_in = (ui[m + 1] - ui[m - 1]) / (2.0 * dx * ui[m])
        u = np.array(u, dtype=float)
        u[m:] = np.array(ui[m:], dtype=float) * (u[m] / ui[m])
        P = u * sr
        P /= np.sqrt(simpson(P**2 * r, x=x))
        if P[5] < 0: P = -P
        return nodes, d_out - d_in, P
    lo, hi = E_lo, E_hi
    for _ in range(58):
        mid = 0.5 * (lo + hi)
        if mid == lo or mid == hi: break
        nd, diff, _ = shoot(mid)
        if nd < n_nodes: lo = mid
        elif nd > n_nodes: hi = mid
        elif diff > 0: lo = mid
        else: hi = mid
    E = 0.5 * (lo + hi)
    return E, shoot(E)[2]


def solve_cont_schr(V, l, eps_Ha, x, dx, r, sr, Z):
    N = len(r)
    q = (l + 0.5)**2 + 2.0 * r**2 * (V - eps_Ha)
    c1 = (1.0 - dx**2 * q / 12.0).tolist(); c0 = (2.0 + 10.0 * dx**2 * q / 12.0).tolist()
    k_loc = np.sqrt(np.maximum(0.0, 2.0 * (eps_Ha - V) - l * (l + 1) / r**2))
    bad = np.where(k_loc * r * dx > 0.22)[0]
    ie = int(bad[0] - 8) if len(bad) > 0 else N - 2
    u = [0.0] * (ie + 1)
    u[0] = float(r[0]**(l + 0.5) * (1.0 - Z * r[0] / (l + 1)))
    u[1] = float(r[1]**(l + 0.5) * (1.0 - Z * r[1] / (l + 1)))
    for i in range(1, ie):
        u[i + 1] = (c0[i] * u[i] - c1[i - 1] * u[i - 1]) / c1[i + 1]
    P = np.array(u, dtype=float) * sr[:ie + 1]
    dPdx = np.zeros_like(P)
    dPdx[2:-2] = (-P[4:] + 8 * P[3:-1] - 8 * P[1:-3] + P[:-4]) / (12.0 * dx)
    dPdr = dPdx / r[:ie + 1]
    kf = k_loc[:ie + 1]
    j0 = max(ie - 160, int(0.60 * ie))
    j1 = ie - 15
    dkdx = (-kf[j0 + 2:j1 + 2] + 8 * kf[j0 + 1:j1 + 1] - 8 * kf[j0 - 1:j1 - 1] + kf[j0 - 2:j1 - 2]) / (12.0 * dx)
    dkdr = dkdx / r[j0:j1]
    d2kdx2 = (-kf[j0 + 2:j1 + 2] + 16 * kf[j0 + 1:j1 + 1] - 30 * kf[j0:j1] + 16 * kf[j0 - 1:j1 - 1] - kf[j0 - 2:j1 - 2]) / (12.0 * dx**2)
    d2kdr2 = (d2kdx2 - dkdx) / (r[j0:j1]**2)
    k_sub = np.maximum(kf[j0:j1], 1e-12)
    valid = kf[j0:j1] > 1e-6
    if np.sum(valid) < 10:
        valid = np.ones_like(k_sub, dtype=bool)
    ks = k_sub[valid]; dkr = dkdr[valid]; d2kr = d2kdr2[valid]
    K2 = np.maximum(ks**2 + 0.75 * (dkr / ks)**2 - 0.5 * (d2kr / ks), 1e-12)
    K_eff = np.sqrt(K2)
    Pv = P[j0:j1][valid]; dPv = dPdr[j0:j1][valid]
    amp = np.sqrt(np.median(K_eff * Pv**2 + (dPv + 0.5 * (dkr / ks) * Pv)**2 / K_eff))
    return P * np.sqrt(2.0 / np.pi) / amp, ie


def dipole_LV(Pb, lb, Pc, lf, dE_Ha, ie, x, dx, r):
    M_L = simpson(Pb[:ie + 1] * Pc * r[:ie + 1]**2, x=x[:ie + 1])
    dPcdx = np.zeros_like(Pc)
    dPcdx[2:-2] = (-Pc[4:] + 8 * Pc[3:-1] - 8 * Pc[1:-3] + Pc[:-4]) / (12.0 * dx)
    dPcdx[1] = (Pc[2] - Pc[0]) / (2 * dx)
    dPcdx[-2] = (Pc[-1] - Pc[-3]) / (2 * dx)
    dPcdr = dPcdx / r[:ie + 1]
    l_max = max(lb, lf)
    sgn = +1.0 if lf == lb + 1 else -1.0
    M_V = simpson(Pb[:ie + 1] * (dPcdr + sgn * l_max * Pc / r[:ie + 1]) * r[:ie + 1], x=x[:ie + 1]) / dE_Ha
    return M_L, M_V


def stobbe_1s(hw_eV, Z):
    I = Z**2 * RY_EV
    if hw_eV <= I: return 0.0
    xx = np.sqrt(I / (hw_eV - I))
    return (2**9 * np.pi**2 / 3.0) * ALPHA * A0_CM**2 * (I / hw_eV)**4 / Z**2 * np.exp(-4.0 * xx * np.arctan(1.0 / xx)) / (1.0 - np.exp(-2.0 * np.pi * xx))


def stobbe_2p(hw_eV, Z):
    I2 = Z**2 * RY_EV / 4.0
    if hw_eV <= I2: return 0.0
    eta = 2.0 * np.sqrt(I2 / (hw_eV - I2))
    return (2**14 * np.pi**2 / 9.0) * ALPHA * A0_CM**2 / Z**2 * (I2 / hw_eV)**5 * (3.0 + 8.0 * I2 / hw_eV) * np.exp(-4.0 * eta * np.arctan(2.0 / eta)) / (1.0 - np.exp(-2.0 * np.pi * eta))


def solve_dirac_bound(V, kappa, n_nodes, E_lo, E_hi, x, dx, r, Z):
    """Radial Dirac RK4 shooting solver on logarithmic mesh x = ln r."""
    N = len(r)
    gam = np.sqrt(kappa**2 - (Z / C_AU)**2)
    r_l = r.tolist(); V_l = V.tolist()
    rm_l = [float(np.sqrt(r_l[i] * r_l[i + 1])) for i in range(N - 1)]
    vm_l = [0.5 * (V_l[i] + V_l[i + 1]) for i in range(N - 1)]
    inv_c = 1.0 / C_AU; two_c2 = 2.0 * C_AU**2; dx_h = 0.5 * dx; dx_6 = dx / 6.0
    def shoot(E):
        idx_allow = np.where(V < E)[0]
        if len(idx_allow) == 0: return -1, 1.0, None, None
        m = min(int(idx_allow[-1]), N - 40)
        if m < 30: return -1, 1.0, None, None
        P = [0.0] * N; Q = [0.0] * N
        P[0] = float(r_l[0]**gam)
        Q[0] = P[0] * (gam + kappa) / (Z * inv_c) if kappa < 0 else P[0] * (-(Z * inv_c) / (gam - kappa))
        nodes = 0
        for i in range(m):
            r0 = r_l[i]; v0 = V_l[i]; r1 = r_l[i + 1]; v1 = V_l[i + 1]; rm = rm_l[i]; vm = vm_l[i]
            pi = P[i]; qi = Q[i]
            k1p = -kappa * pi + (r0 * inv_c) * (two_c2 + E - v0) * qi
            k1q =  kappa * qi - (r0 * inv_c) * (E - v0) * pi
            p2 = pi + dx_h * k1p; q2 = qi + dx_h * k1q
            k2p = -kappa * p2 + (rm * inv_c) * (two_c2 + E - vm) * q2
            k2q =  kappa * q2 - (rm * inv_c) * (E - vm) * p2
            p3 = pi + dx_h * k2p; q3 = qi + dx_h * k2q
            k3p = -kappa * p3 + (rm * inv_c) * (two_c2 + E - vm) * q3
            k3q =  kappa * q3 - (rm * inv_c) * (E - vm) * p3
            p4 = pi + dx * k3p; q4 = qi + dx * k3q
            k4p = -kappa * p4 + (r1 * inv_c) * (two_c2 + E - v1) * q4
            k4q =  kappa * q4 - (r1 * inv_c) * (E - v1) * p4
            pn = pi + dx_6 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            P[i + 1] = pn
            Q[i + 1] = qi + dx_6 * (k1q + 2.0 * k2q + 2.0 * k3q + k4q)
            if pn * pi < 0.0: nodes += 1
        r_out = Q[m] / P[m]
        Pi = [0.0] * N; Qi = [0.0] * N
        lam_inf = float(np.sqrt(max(-2.0 * E - (E * inv_c)**2, 1e-12)))
        Pi[N - 1] = 1e-30; Qi[N - 1] = -Pi[N - 1] * (lam_inf * 0.5 * inv_c)
        h = -dx; hh = -dx_h; h6 = -dx_6
        for i in range(N - 1, m, -1):
            r0 = r_l[i]; v0 = V_l[i]; r1 = r_l[i - 1]; v1 = V_l[i - 1]; rm = rm_l[i - 1]; vm = vm_l[i - 1]
            pi = Pi[i]; qi = Qi[i]
            k1p = -kappa * pi + (r0 * inv_c) * (two_c2 + E - v0) * qi
            k1q =  kappa * qi - (r0 * inv_c) * (E - v0) * pi
            p2 = pi + hh * k1p; q2 = qi + hh * k1q
            k2p = -kappa * p2 + (rm * inv_c) * (two_c2 + E - vm) * q2
            k2q =  kappa * q2 - (rm * inv_c) * (E - vm) * p2
            p3 = pi + hh * k2p; q3 = qi + hh * k2q
            k3p = -kappa * p3 + (rm * inv_c) * (two_c2 + E - vm) * q3
            k3q =  kappa * q3 - (rm * inv_c) * (E - vm) * p3
            p4 = pi + h * k3p; q4 = qi + h * k3q
            k4p = -kappa * p4 + (r1 * inv_c) * (two_c2 + E - v1) * q4
            k4q =  kappa * q4 - (r1 * inv_c) * (E - v1) * p4
            pm1 = pi + h6 * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
            qm1 = qi + h6 * (k1q + 2.0 * k2q + 2.0 * k3q + k4q)
            Pi[i - 1] = pm1; Qi[i - 1] = qm1
            if abs(pm1) > 1e80:
                for kk in range(i - 1, N):
                    Pi[kk] *= 1e-80; Qi[kk] *= 1e-80
        r_in = Qi[m] / Pi[m]
        scale = P[m] / Pi[m]
        P = np.array(P, dtype=float); Q = np.array(Q, dtype=float)
        P[m:] = np.array(Pi[m:], dtype=float) * scale; Q[m:] = np.array(Qi[m:], dtype=float) * scale
        norm = np.sqrt(simpson((P**2 + Q**2) * r, x=x))
        P /= norm; Q /= norm
        if P[5] < 0: P = -P; Q = -Q
        return nodes, r_out - r_in, P, Q
    lo, hi = E_lo, E_hi
    for _ in range(58):
        mid = 0.5 * (lo + hi)
        if mid == lo or mid == hi: break
        nd, diff, _, _ = shoot(mid)
        if nd < n_nodes: lo = mid
        elif nd > n_nodes: hi = mid
        elif diff > 0: lo = mid
        else: hi = mid
    E = 0.5 * (lo + hi)
    _, _, P, Q = shoot(E)
    return E, P, Q


# ==============================================================================
# PART 1: NON-RELATIVISTIC DIRECT-PI CI AUDIT & BOUND-CONTINUUM GAUGE THEOREM
# ==============================================================================
def w3j(j1, j2, j3, m1, m2, m3):
    if m1 + m2 + m3 != 0 or abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3 or j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    j1, j2, j3, m1, m2, m3 = int(j1), int(j2), int(j3), int(m1), int(m2), int(m3)
    tri = factorial(j1 + j2 - j3) * factorial(j1 - j2 + j3) * factorial(-j1 + j2 + j3) / factorial(j1 + j2 + j3 + 1)
    pref = np.sqrt(tri * factorial(j1 + m1) * factorial(j1 - m1) * factorial(j2 + m2) * factorial(j2 - m2) * factorial(j3 + m3) * factorial(j3 - m3))
    s = 0.0
    for t in range(max(0, j2 - j3 - m1, j1 - j3 + m2), min(j1 + j2 - j3, j1 - m1, j2 + m2) + 1):
        s += ((-1)**t) / (factorial(t) * factorial(j3 - j2 + t + m1) * factorial(j3 - j1 + t - m2) * factorial(j1 + j2 - j3 - t) * factorial(j1 - t - m1) * factorial(j2 - t + m2))
    return ((-1)**(j1 - j2 - m3)) * pref * s


_CK_CACHE = {}
def ck_gaunt(l1, m1, l2, m2, k):
    key = (l1, m1, l2, m2, k)
    if key not in _CK_CACHE:
        _CK_CACHE[key] = ((-1)**m1) * np.sqrt((2 * l1 + 1) * (2 * l2 + 1)) * w3j(l1, k, l2, 0, 0, 0) * w3j(l1, k, l2, -m1, m1 - m2, m2)
    return _CK_CACHE[key]


def build_scf_potential(occ_tuple, tail_charge, x, dx, r, sr, Z=26.0):
    V = -Z / r
    for _ in range(28):
        _, P1s = solve_bound_schr(V, 0, 0, -400, -200, x, dx, r, sr, Z)
        _, P2s = solve_bound_schr(V, 0, 1, -100, -30, x, dx, r, sr, Z)
        _, P2p = solve_bound_schr(V, 1, 0, -100, -30, x, dx, r, sr, Z)
        rho = occ_tuple[0] * P1s**2 + occ_tuple[1] * P2s**2 + occ_tuple[2] * P2p**2
        if occ_tuple[3] > 0:
            _, P3s = solve_bound_schr(V, 0, 2, -45, -8, x, dx, r, sr, Z)
            rho = rho + occ_tuple[3] * P3s**2
        if occ_tuple[4] > 0:
            _, P3p = solve_bound_schr(V, 1, 1, -45, -8, x, dx, r, sr, Z)
            rho = rho + occ_tuple[4] * P3p**2
        V_H = hartree_pot(rho, r, dx)
        V_x = -0.72 * 1.5 * ((3.0 / np.pi) * rho / (4.0 * np.pi * r**2))**(1.0 / 3.0)
        V = 0.5 * V + 0.5 * np.minimum(-Z / r + V_H + V_x, -tail_charge / r)
    return V


def precompute_cont_waves(Vc, l_list, eps_grid, x, dx, r, sr, Z=26.0):
    """Precompute continuum radial waves (Pc, ie) once per continuum potential."""
    cache = {}
    for lf in l_list:
        cache[lf] = [solve_cont_schr(Vc, lf, ep, x, dx, r, sr, Z) for ep in eps_grid]
    return cache


class Fe16BasisModel:
    """Reusable orbital & integral engine for balanced initial (N=8) + final (N=7) CI."""
    def __init__(self, Vb, x, dx, r, sr, n_max=6, include_d_max=0, fock_rot_2p6=False, Z=26.0):
        self.Vb = Vb; self.x = x; self.dx = dx; self.r = r; self.sr = sr; self.Z = Z
        self.n_max = n_max; self.include_d_max = include_d_max
        _, self.P1s = solve_bound_schr(Vb, 0, 0, -400, -200, x, dx, r, sr, Z)
        orb_specs = [('2s', 0, 1, -100, -30), ('2p', 1, 0, -100, -30)]
        for n in range(3, n_max + 1):
            e_lo = -(21.5**2) / (2.0 * n**2)
            e_hi = -(14.5**2) / (2.0 * n**2)
            orb_specs.append((f'{n}s', 0, n - 1, e_lo, e_hi))
            orb_specs.append((f'{n}p', 1, n - 2, e_lo, e_hi))
            if n <= include_d_max:
                orb_specs.append((f'{n}d', 2, n - 3, e_lo, e_hi))
        self.orb_specs = orb_specs
        self.orb_names = [s[0] for s in orb_specs]
        self.orbs = {on: (l,) + solve_bound_schr(Vb, l, nn, elo, ehi, x, dx, r, sr, Z)
                     for on, l, nn, elo, ehi in orb_specs}
        self.h1_rot = None
        self.V_1s_J = 2.0 * hartree_pot(self.P1s**2, r, dx)

        if fock_rot_2p6:
            # Exact Roothaan-Hall closed-shell HF rotation of s and p orbitals within 2..n_max
            # so Brillouin's theorem <2s^2 2p^6 | H | 1p1h> = 0 holds to machine precision!
            h1_blocks = {}
            for l_val, pfx in [(0, 's'), (1, 'p')]:
                nms = [f'{n}{pfx}' for n in range(2, n_max + 1)]
                m = len(nms)
                Ps = [self.orbs[nm][2].copy() for nm in nms]
                Es = [self.orbs[nm][1] for nm in nms]
                hm = np.zeros((m, m))
                for a in range(m):
                    for b in range(a, m):
                        val = (Es[b] if a == b else 0.0) + simpson(Ps[a] * Ps[b] * (-Z / r + self.V_1s_J - Vb) * r, x=x)
                        val -= Rk(Ps[a], self.P1s, self.P1s, Ps[b], l_val, x, r, dx) / (2.0 * l_val + 1.0)
                        hm[a, b] = hm[b, a] = val
                h1_blocks[pfx] = (nms, Ps, hm)
            nms_s, Ps_s, h1_s = h1_blocks['s']
            nms_p, Ps_p, h1_p = h1_blocks['p']
            C_s = np.eye(len(nms_s)); C_p = np.eye(len(nms_p))
            for _ in range(16):
                P2s_c = sum(C_s[i, 0] * Ps_s[i] for i in range(len(nms_s)))
                P2p_c = sum(C_p[i, 0] * Ps_p[i] for i in range(len(nms_p)))
                V_J = 2.0 * hartree_pot(P2s_c**2, r, dx) + 6.0 * hartree_pot(P2p_c**2, r, dx)
                Fs = h1_s.copy()
                for a in range(len(nms_s)):
                    for b in range(a, len(nms_s)):
                        val = (simpson(Ps_s[a] * Ps_s[b] * V_J * r, x=x)
                               - Rk(Ps_s[a], P2s_c, P2s_c, Ps_s[b], 0, x, r, dx)
                               - Rk(Ps_s[a], P2p_c, P2p_c, Ps_s[b], 1, x, r, dx))
                        Fs[a, b] += val
                        if a != b: Fs[b, a] += val
                Fp = h1_p.copy()
                for a in range(len(nms_p)):
                    for b in range(a, len(nms_p)):
                        val = (simpson(Ps_p[a] * Ps_p[b] * V_J * r, x=x)
                               - (1.0 / 3.0) * Rk(Ps_p[a], P2s_c, P2s_c, Ps_p[b], 1, x, r, dx)
                               - Rk(Ps_p[a], P2p_c, P2p_c, Ps_p[b], 0, x, r, dx)
                               - (2.0 / 5.0) * Rk(Ps_p[a], P2p_c, P2p_c, Ps_p[b], 2, x, r, dx))
                        Fp[a, b] += val
                        if a != b: Fp[b, a] += val
                es, C_s = np.linalg.eigh(Fs); ep, C_p = np.linalg.eigh(Fp)
            self.h1_rot = {}
            for l_val, nms, Ps, hm, evals, C in [(0, nms_s, Ps_s, h1_s, es, C_s), (1, nms_p, Ps_p, h1_p, ep, C_p)]:
                sgns = np.ones(len(nms))
                for j, nm in enumerate(nms):
                    Pj = sum(C[i, j] * Ps[i] for i in range(len(nms)))
                    if Pj[5] < 0: Pj = -Pj; sgns[j] = -1.0
                    self.orbs[nm] = (l_val, evals[j], Pj)
                H1_new = sgns[:, None] * (C.T @ hm @ C) * sgns[None, :]
                for a, na in enumerate(nms):
                    for b, nb in enumerate(nms):
                        self.h1_rot[(na, nb)] = H1_new[a, b]

        self.spin_orbs = [(on, self.orbs[on][0], m, s)
                          for on in self.orb_names
                          for m in range(-self.orbs[on][0], self.orbs[on][0] + 1)
                          for s in (-1, 1)]
        self.M_so = len(self.spin_orbs)
        self.idx_by_orb = {}
        for i, so in enumerate(self.spin_orbs):
            self.idx_by_orb.setdefault(so[0], []).append(i)

        self.h_mat = np.zeros((self.M_so, self.M_so))
        for p in range(self.M_so):
            for q in range(self.M_so):
                if self.spin_orbs[p][1:] == self.spin_orbs[q][1:]:
                    self.h_mat[p, q] = self._h1(self.spin_orbs[p][0], self.spin_orbs[q][0])
        self.rk_c = {}
        self.g_cache = {}
        self.hpair_cache = {}

    def _h1(self, na, nb):
        if self.h1_rot is not None and (na, nb) in self.h1_rot:
            return self.h1_rot[(na, nb)]
        la, Ea, Pa = self.orbs[na]; lb, Eb, Pb = self.orbs[nb]
        if la != lb: return 0.0
        val = (Eb if na == nb else 0.0) + simpson(Pa * Pb * (-self.Z / self.r + self.V_1s_J - self.Vb) * self.r, x=self.x)
        val -= Rk(Pa, self.P1s, self.P1s, Pb, la, self.x, self.r, self.dx) / (2.0 * la + 1.0)
        return val

    def _get_Rk(self, na, nb, nc, nd, k):
        key = (na, nb, nc, nd, k)
        if key not in self.rk_c:
            self.rk_c[key] = Rk(self.orbs[na][2], self.orbs[nb][2], self.orbs[nc][2], self.orbs[nd][2], k, self.x, self.r, self.dx)
        return self.rk_c[key]

    def g_anti(self, p, q, ri, si):
        key = (p, q, ri, si)
        if key in self.g_cache: return self.g_cache[key]
        def gd(a, b, c, d):
            na, la, ma, sa = self.spin_orbs[a]; nb, lb, mb, sb = self.spin_orbs[b]
            nc, lc, mc, sc = self.spin_orbs[c]; nd, ld, md, sd = self.spin_orbs[d]
            if sa != sc or sb != sd or (ma + mb) != (mc + md): return 0.0
            val = 0.0
            for k in range(max(abs(la - lc), abs(lb - ld)), min(la + lc, lb + ld) + 1):
                if (la + lc + k) % 2 or (lb + ld + k) % 2: continue
                c1 = ck_gaunt(la, ma, lc, mc, k); c2 = ck_gaunt(ld, md, lb, mb, k)
                if c1 and c2: val += c1 * c2 * self._get_Rk(na, nb, nc, nd, k)
            return val
        val = gd(p, q, ri, si) - gd(p, q, si, ri)
        self.g_cache[key] = val
        return val

    @staticmethod
    def _bit_list(mask):
        res = []
        while mask:
            lsb = mask & -mask; res.append(lsb.bit_length() - 1); mask ^= lsb
        return res

    def slater_H(self, m1, d1, m2, d2):
        xor = m1 ^ m2; nb = xor.bit_count()
        if nb > 4: return 0.0
        if nb == 0:
            e = sum(self.h_mat[i, i] for i in d1)
            for ia in range(len(d1)):
                for ib in range(ia + 1, len(d1)): e += self.g_anti(d1[ia], d1[ib], d1[ia], d1[ib])
            return e
        if nb == 2:
            a = (m1 & xor).bit_length() - 1; b = (m2 & xor).bit_length() - 1
            sign = -1.0 if ((d1.index(a) + d2.index(b)) & 1) else 1.0
            return sign * (self.h_mat[a, b] + sum(self.g_anti(a, c, b, c) for c in self._bit_list(m1 & m2)))
        d1_d = self._bit_list(m1 & xor); d2_d = self._bit_list(m2 & xor)
        a, b = d1_d; c, d = d2_d
        sign = -1.0 if ((d1.index(a) + d1.index(b) - 1 + d2.index(c) + d2.index(d) - 1) & 1) else 1.0
        return sign * self.g_anti(a, b, c, d)

    def build_H(self, dets_list):
        n = len(dets_list)
        ms = [sum(1 << i for i in d) for d in dets_list]
        H = np.zeros((n, n))
        hc = self.hpair_cache
        for i in range(n):
            mi = ms[i]; di = dets_list[i]
            k0 = (mi, mi)
            v0 = hc.get(k0)
            if v0 is None:
                v0 = self.slater_H(mi, di, mi, di)
                hc[k0] = v0
            H[i, i] = v0
            for j in range(i + 1, n):
                mj = ms[j]
                if (mi ^ mj).bit_count() <= 4:
                    kp = (mi, mj) if mi < mj else (mj, mi)
                    vp = hc.get(kp)
                    if vp is None:
                        vp = self.slater_H(mi, di, mj, dets_list[j])
                        hc[kp] = vp
                    H[i, j] = H[j, i] = vp
        return H

    def dipole_tables(self, cont_cache, eps_grid, active_orbs=None, cont_grid=None):
        ML_tab, PV_tab = {}, {}
        names = active_orbs if active_orbs is not None else self.orb_names
        xc, dxc, rc = cont_grid if cont_grid is not None else (self.x, self.dx, self.r)
        for on in names:
            la, _, Pb = self.orbs[on]
            Pb_c = CubicSpline(self.x, Pb)(xc) if cont_grid is not None else Pb
            for lf in [la - 1, la + 1]:
                if lf < 0 or lf not in cont_cache: continue
                ml_v, pv_v = [], []
                for Pc, ie in cont_cache[lf]:
                    ml, mv1 = dipole_LV(Pb_c, la, Pc, lf, 1.0, ie, xc, dxc, rc)
                    ml_v.append(ml); pv_v.append(mv1)
                ML_tab[(on, lf)] = np.array(ml_v)
                PV_tab[(on, lf)] = np.array(pv_v)
        return ML_tab, PV_tab

    def solve_1S0_sector(self, n_cap, include_doubles_n3=False):
        """Build & diagonalize balanced initial (N=8) + final (N=7) CI for 2s^2 2p^6 and 2p^5 3p (^1S_0)."""
        allowed_so = [i for i, so in enumerate(self.spin_orbs)
                      if int(so[0][0]) <= n_cap and (so[0][1] in ('s', 'p') or (include_doubles_n3 and so[0] == '3d'))]
        L_shell = self.idx_by_orb['2s'] + self.idx_by_orb['2p']
        init_set = {}
        def add_i(occ, lbl):
            occ = tuple(sorted(occ))
            if len(occ) != 8 or len(set(occ)) != 8: return
            if (sum(self.spin_orbs[i][2] for i in occ) == 0 and
                sum(self.spin_orbs[i][3] for i in occ) == 0 and
                sum(self.spin_orbs[i][1] for i in occ) % 2 == 0):
                if occ not in init_set: init_set[occ] = lbl
        ref_init = []
        add_i(L_shell, '2s2_2p6'); ref_init.append(tuple(sorted(L_shell)))
        for h in self.idx_by_orb['2p']:
            for p in self.idx_by_orb['3p']:
                occ = tuple(sorted([i for i in L_shell if i != h] + [p]))
                if sum(self.spin_orbs[i][2] for i in occ) == 0 and sum(self.spin_orbs[i][3] for i in occ) == 0:
                    add_i(occ, '2p5_3p'); ref_init.append(occ)
        for h in self.idx_by_orb['2s']:
            for p in self.idx_by_orb['3s']:
                occ = tuple(sorted([i for i in L_shell if i != h] + [p]))
                if sum(self.spin_orbs[i][2] for i in occ) == 0 and sum(self.spin_orbs[i][3] for i in occ) == 0:
                    add_i(occ, '2s1_3s'); ref_init.append(occ)
        for d in list(ref_init):
            dset = set(d)
            for h in d:
                for p in allowed_so:
                    if (p not in dset and self.spin_orbs[h][2] == self.spin_orbs[p][2] and
                        self.spin_orbs[h][3] == self.spin_orbs[p][3] and
                        (self.spin_orbs[h][1] - self.spin_orbs[p][1]) % 2 == 0):
                        add_i(tuple(sorted([i for i in d if i != h] + [p])), 'singles')
        if include_doubles_n3:
            M3 = self.idx_by_orb['3s'] + self.idx_by_orb['3p'] + self.idx_by_orb['3d']
            for h1_, h2_ in combinations(L_shell, 2):
                for p1_, p2_ in combinations(M3, 2):
                    add_i([i for i in L_shell if i not in (h1_, h2_)] + [p1_, p2_], '2p2h_33')

        dets_i = list(init_set.keys()); lbls_i = [init_set[d] for d in dets_i]
        H_i = self.build_H(dets_i)
        idx0 = lbls_i.index('2s2_2p6')
        max_brill = max(abs(H_i[idx0, j]) for j in range(len(dets_i))
                        if (sum(1 << k for k in dets_i[idx0]) ^ sum(1 << k for k in dets_i[j])).bit_count() == 2)
        H_i_sc = np.where(np.array([[lbls_i[a] == lbls_i[b] for b in range(len(dets_i))] for a in range(len(dets_i))]), H_i, 0.0)
        ev_ci, U_ci = np.linalg.eigh(H_i); ev_sc, U_sc = np.linalg.eigh(H_i_sc)
        idx_2p6 = [i for i, l in enumerate(lbls_i) if l == '2s2_2p6']
        k_2p6_sc = max(range(len(dets_i)), key=lambda k: sum(U_sc[i, k]**2 for i in idx_2p6))
        idx_2p53p = [i for i, l in enumerate(lbls_i) if l == '2p5_3p']
        k_1S0_sc = max([k for k in range(len(dets_i)) if sum(U_sc[i, k]**2 for i in idx_2p53p) > 0.9], key=lambda k: ev_sc[k])
        v2p6_sc, v1S0_sc = U_sc[:, k_2p6_sc], U_sc[:, k_1S0_sc]
        k_2p6_ci = max(range(len(dets_i)), key=lambda k: (U_ci[:, k] @ v2p6_sc)**2)
        k_1S0_ci = max(range(len(dets_i)), key=lambda k: (U_ci[:, k] @ v1S0_sc)**2)

        # Balanced final-ion N=7 spaces (1e removals from ref_init + all singles + 1e removals from dets_i)
        ref_7, all_7 = {}, {}
        for d in ref_init:
            for pos, so in enumerate(d):
                df = d[:pos] + d[pos + 1:]
                key = (sum(self.spin_orbs[i][1] for i in df) % 2, sum(self.spin_orbs[i][2] for i in df), sum(self.spin_orbs[i][3] for i in df))
                ref_7.setdefault(key, set()).add(df); all_7.setdefault(key, set()).add(df)
        for key, rset in ref_7.items():
            for df in list(rset):
                dfset = set(df)
                for h in df:
                    for p in allowed_so:
                        if (p not in dfset and self.spin_orbs[h][2] == self.spin_orbs[p][2] and
                            self.spin_orbs[h][3] == self.spin_orbs[p][3] and
                            (self.spin_orbs[h][1] - self.spin_orbs[p][1]) % 2 == 0):
                            all_7[key].add(tuple(sorted([i for i in df if i != h] + [p])))
        for d in dets_i:
            for pos, so in enumerate(d):
                df = d[:pos] + d[pos + 1:]
                key = (sum(self.spin_orbs[i][1] for i in df) % 2, sum(self.spin_orbs[i][2] for i in df), sum(self.spin_orbs[i][3] for i in df))
                all_7.setdefault(key, set()).add(df)

        fblocks = {}
        for key, fset in all_7.items():
            fd = sorted(fset)
            fcfg = [tuple(sorted(self.spin_orbs[i][0] for i in df)) for df in fd]
            Hf = self.build_H(fd)
            Hf_sc = np.where(np.array([[fcfg[a] == fcfg[b] for b in range(len(fd))] for a in range(len(fd))]), Hf, 0.0)
            ef_ci, Uf_ci = np.linalg.eigh(Hf); ef_sc, Uf_sc = np.linalg.eigh(Hf_sc)
            fblocks[key] = (fd, {df: idx for idx, df in enumerate(fd)}, ef_sc, Uf_sc, ef_ci, Uf_ci)

        return {'dets_i': dets_i, 'fblocks': fblocks, 'max_brill': max_brill,
                'v2p6_sc': v2p6_sc, 'e2p6_sc': ev_sc[k_2p6_sc], 'v2p6_ci': U_ci[:, k_2p6_ci], 'e2p6_ci': ev_ci[k_2p6_ci],
                'v1S0_sc': v1S0_sc, 'e1S0_sc': ev_sc[k_1S0_sc], 'v1S0_ci': U_ci[:, k_1S0_ci], 'e1S0_ci': ev_ci[k_1S0_ci]}

    def eval_pi_LV(self, dets_i, fblocks, vec_i, Ei, use_fci, hws, ML_tab, PV_tab, eps_grid):
        chan_A = {}
        for I, c in enumerate(vec_i):
            if abs(c) < 1e-8: continue
            d = dets_i[I]
            for pos, so in enumerate(d):
                df = d[:pos] + d[pos + 1:]
                on, la, ma, sa = self.spin_orbs[so]
                fkey = (sum(self.spin_orbs[i][1] for i in df) % 2, sum(self.spin_orbs[i][2] for i in df), sum(self.spin_orbs[i][3] for i in df))
                if fkey not in fblocks: continue
                chan_A.setdefault((la, ma, sa, fkey), {}).setdefault(df, {})
                chan_A[(la, ma, sa, fkey)][df][on] = chan_A[(la, ma, sa, fkey)][df].get(on, 0.0) + c * ((-1)**pos)
        outL = {hw: 0.0 for hw in hws}; outV = {hw: 0.0 for hw in hws}
        for (la, ma, sa, fkey), df_dict in chan_A.items():
            fd, fmap, ef_sc, Uf_sc, ef_ci, Uf_ci = fblocks[fkey]
            ef, Uf = (ef_ci, Uf_ci) if use_fci else (ef_sc, Uf_sc)
            ons = sorted({on for dd in df_dict.values() for on in dd})
            A = np.zeros((len(fd), len(ons)))
            for df, dd in df_dict.items():
                row = fmap[df]
                for j, on in enumerate(ons): A[row, j] = dd.get(on, 0.0)
            A_eig = Uf.T @ A
            active = np.where(np.sum(A_eig**2, axis=1) > 1e-12)[0]
            for hw in hws:
                hw_Ha = hw / HA_EV
                pref = (4.0 * np.pi**2 / 3.0) * ALPHA * A0_CM**2 * hw_Ha * 1e19
                for lf in [la - 1, la + 1]:
                    if lf < 0 or (ons[0], lf) not in ML_tab: continue
                    w = max(la, lf) / (2.0 * la + 1.0)
                    for fi in active:
                        eps = hw_Ha - (ef[fi] - Ei)
                        if eps <= 0: continue
                        ampL = sum(A_eig[fi, j] * np.interp(eps, eps_grid, ML_tab[(ons[j], lf)]) for j in range(len(ons)))
                        ampV = sum(A_eig[fi, j] * np.interp(eps, eps_grid, PV_tab[(ons[j], lf)]) for j in range(len(ons))) / hw_Ha
                        outL[hw] += pref * w * ampL**2
                        outV[hw] += pref * w * ampV**2
        return outL, outV

    def run_thermal_lte(self, n_cap, hws, ML_tab, PV_tab, eps_grid, T_eV=180.0):
        """Even + odd 2^8 + 2^7 3^1 thermal LTE average with balanced initial+final radial CI."""
        allowed_so = [i for i, so in enumerate(self.spin_orbs) if int(so[0][0]) <= n_cap]
        L_shell = self.idx_by_orb['2s'] + self.idx_by_orb['2p']
        M3 = self.idx_by_orb['3s'] + self.idx_by_orb['3p'] + self.idx_by_orb['3d']
        par_data = {}
        for par in [0, 1]:
            ref_i, init_set = [], {}
            def add_i(occ, lbl):
                occ = tuple(sorted(occ))
                if len(occ) != 8 or len(set(occ)) != 8: return
                if (sum(self.spin_orbs[i][2] for i in occ) == 0 and
                    sum(self.spin_orbs[i][3] for i in occ) == 0 and
                    sum(self.spin_orbs[i][1] for i in occ) % 2 == par):
                    if occ not in init_set: init_set[occ] = lbl
            if par == 0:
                add_i(L_shell, '2s2_2p6'); ref_i.append(tuple(sorted(L_shell)))
            for h in L_shell:
                for p in M3:
                    occ = tuple(sorted([i for i in L_shell if i != h] + [p]))
                    if (sum(self.spin_orbs[i][2] for i in occ) == 0 and
                        sum(self.spin_orbs[i][3] for i in occ) == 0 and
                        sum(self.spin_orbs[i][1] for i in occ) % 2 == par):
                        add_i(occ, f'{self.spin_orbs[h][0]}-1_{self.spin_orbs[p][0]}'); ref_i.append(occ)
            for d in ref_i:
                dset = set(d)
                for h in d:
                    for p in allowed_so:
                        if (p not in dset and self.spin_orbs[h][1] == self.spin_orbs[p][1] and
                            self.spin_orbs[h][2] == self.spin_orbs[p][2] and
                            self.spin_orbs[h][3] == self.spin_orbs[p][3]):
                            add_i(tuple(sorted([i for i in d if i != h] + [p])), 'singles')
            dets_i = list(init_set.keys()); lbls_i = [init_set[d] for d in dets_i]
            H_i = self.build_H(dets_i)
            H_i_sc = np.where(np.array([[lbls_i[a] == lbls_i[b] for b in range(len(dets_i))] for a in range(len(dets_i))]), H_i, 0.0)
            ev_ci, U_ci = np.linalg.eigh(H_i); ev_sc, U_sc = np.linalg.eigh(H_i_sc)
            ref_7, all_7 = {}, {}
            for d in ref_i:
                for pos, so in enumerate(d):
                    df = d[:pos] + d[pos + 1:]
                    key = (sum(self.spin_orbs[i][1] for i in df) % 2, sum(self.spin_orbs[i][2] for i in df), sum(self.spin_orbs[i][3] for i in df))
                    ref_7.setdefault(key, set()).add(df); all_7.setdefault(key, set()).add(df)
            for key, rset in ref_7.items():
                for df in list(rset):
                    dfset = set(df)
                    for h in df:
                        for p in allowed_so:
                            if (p not in dfset and self.spin_orbs[h][1] == self.spin_orbs[p][1] and
                                self.spin_orbs[h][2] == self.spin_orbs[p][2] and
                                self.spin_orbs[h][3] == self.spin_orbs[p][3]):
                                all_7[key].add(tuple(sorted([i for i in df if i != h] + [p])))
            for d in dets_i:
                for pos, so in enumerate(d):
                    df = d[:pos] + d[pos + 1:]
                    key = (sum(self.spin_orbs[i][1] for i in df) % 2, sum(self.spin_orbs[i][2] for i in df), sum(self.spin_orbs[i][3] for i in df))
                    if key in all_7: all_7[key].add(df)
            fblocks = {}
            for key, fset in all_7.items():
                fd = sorted(fset)
                fcfg = [tuple(sorted(self.spin_orbs[i][0] for i in df)) for df in fd]
                Hf = self.build_H(fd)
                Hf_sc = np.where(np.array([[fcfg[a] == fcfg[b] for b in range(len(fd))] for a in range(len(fd))]), Hf, 0.0)
                ef_ci, Uf_ci = np.linalg.eigh(Hf); ef_sc, Uf_sc = np.linalg.eigh(Hf_sc)
                fblocks[key] = (fd, {df: idx for idx, df in enumerate(fd)}, ef_sc, Uf_sc, ef_ci, Uf_ci)
            par_data[par] = (dets_i, lbls_i, ev_sc, U_sc, ev_ci, U_ci, fblocks)

        T_Ha = T_eV / HA_EV
        E0s, E0c = par_data[0][2][0], par_data[0][4][0]
        cfg_g = {'2s2_2p6': (1, 1), '2p-1_3p': (36, 6), '2s-1_3s': (4, 2), '2s-1_3d': (20, 2),
                 '2p-1_3s': (12, 2), '2p-1_3d': (60, 10), '2s-1_3p': (12, 2)}
        num_scL = {h: 0.0 for h in hws}; num_scV = {h: 0.0 for h in hws}; den_sc = 0.0
        num_ciL = {h: 0.0 for h in hws}; num_ciV = {h: 0.0 for h in hws}; den_ci = 0.0
        for par in [0, 1]:
            dets_i, lbls_i, ev_sc, U_sc, ev_ci, U_ci, fblocks = par_data[par]
            for k in range(len(dets_i)):
                w_cfg = {}
                for I, lbl in enumerate(lbls_i): w_cfg[lbl] = w_cfg.get(lbl, 0.0) + U_sc[I, k]**2
                dom_cfg, dom_w = max(w_cfg.items(), key=lambda kv: kv[1])
                if dom_cfg not in cfg_g or dom_w < 0.9: continue
                g_tot, n_ml0 = cfg_g[dom_cfg]
                g_w = g_tot / n_ml0
                vec_s = U_sc[:, k]
                k_c = max(range(len(dets_i)), key=lambda j: (U_ci[:, j] @ vec_s)**2)
                ws = g_w * np.exp(-(ev_sc[k] - E0s) / T_Ha)
                wc = g_w * np.exp(-(ev_ci[k_c] - E0c) / T_Ha)
                sL, sV = self.eval_pi_LV(dets_i, fblocks, vec_s, ev_sc[k], False, hws, ML_tab, PV_tab, eps_grid)
                cL, cV = self.eval_pi_LV(dets_i, fblocks, U_ci[:, k_c], ev_ci[k_c], True, hws, ML_tab, PV_tab, eps_grid)
                den_sc += ws; den_ci += wc
                for h in hws:
                    num_scL[h] += ws * sL[h]; num_scV[h] += ws * sV[h]
                    num_ciL[h] += wc * cL[h]; num_ciV[h] += wc * cV[h]
        return ({h: num_scL[h] / den_sc for h in hws}, {h: num_ciL[h] / den_ci for h in hws},
                {h: num_scV[h] / den_sc for h in hws}, {h: num_ciV[h] / den_ci for h in hws})


def run_part1():
    print("=" * 78)
    print("PART 1: NON-RELATIVISTIC DIRECT-PI CI AUDIT & BOUND-CONTINUUM GAUGE THEOREM")
    print("=" * 78)
    x, dx, r, sr = make_grid(N=2400, r_min=1e-5, r_max=45.0)
    Z = 26.0

    # Analytic H-like Z=26 2p benchmark
    V_H = -Z / r
    E2p_H, P2p_H = solve_bound_schr(V_H, 1, 0, -100.0, -70.0, x, dx, r, sr, Z)
    E2p_exact = -(Z**2 / 8.0) * HA_EV
    stob_errs, gauge_errs = [], []
    for hw in [2400.0, 2800.0, 3500.0, 5000.0]:
        eps = hw / HA_EV + E2p_H
        sig = 0.0
        for lf, w in [(0, 1.0 / 3.0), (2, 2.0 / 3.0)]:
            Pc, ie = solve_cont_schr(V_H, lf, eps, x, dx, r, sr, Z)
            ML, MV = dipole_LV(P2p_H, 1, Pc, lf, hw / HA_EV, ie, x, dx, r)
            sig += w * (4.0 * np.pi**2 / 3.0) * ALPHA * A0_CM**2 * (hw / HA_EV) * ML**2
            gauge_errs.append(abs(ML / MV - 1.0))
        stob_errs.append(abs(sig / stobbe_2p(hw, Z) - 1.0))
    print(f"[Benchmark] H-like Z=26 2p: E={E2p_H*HA_EV:.6f} eV (err={abs(E2p_H*HA_EV-E2p_exact):.2e} eV)")
    print(f"[Benchmark] Stobbe 2p max rel err={max(stob_errs):.2e} | L/V gauge max rel diff={max(gauge_errs):.2e}")
    assert abs(E2p_H * HA_EV - E2p_exact) < 1e-5
    assert max(stob_errs) < 2e-4 and max(gauge_errs) < 2e-4

    # Zhou+26 Fig. 3 vector data check (shows closed-shell shifts +0.9..+1.7% above 1460 eV, -1.65% at 1280 eV)
    print("\n[Zhou+26 Fig. 3 Vector Direct-PI Reference (arXiv:2607.21238 figure3.pdf)]:")
    print("  2s2_2p6   CI/SC: " + " | ".join(
        f"@{e}: {ZHOU_FIG3A_2P6['SC'][e]:.3f}->{ZHOU_FIG3A_2P6['CI'][e]:.3f} ({ZHOU_FIG3A_2P6['CI'][e]/ZHOU_FIG3A_2P6['SC'][e]:.4f})"
        for e in [1280, 1460, 1600, 1800, 2000]))
    print("  2p5_3p    CI/SC: " + " | ".join(
        f"@{e}: {ZHOU_FIG3B_2P53P['SC'][e]:.3f}->{ZHOU_FIG3B_2P53P['CI'][e]:.3f} ({ZHOU_FIG3B_2P53P['CI'][e]/ZHOU_FIG3B_2P53P['SC'][e]:.4f})"
        for e in [1460, 1600, 1800, 2000]))
    print(f"  Note: Zhou+26 2p5_3p CI exceeds 2s2_2p6 CI by +{(ZHOU_FIG3B_2P53P['CI'][1460]/ZHOU_FIG3A_2P6['CI'][1460]-1)*100:.1f}% at 1460 eV!")

    # Four distinct SCF potentials spanning under-relaxed to over-relaxed 2p shells
    V_A = build_scf_potential((2, 2, 6, 0, 0), 17.0, x, dx, r, sr, Z)  # 10e ground 2s^2 2p^6
    V_B = build_scf_potential((2, 2, 5, 0, 0), 17.0, x, dx, r, sr, Z)  # 9e Fe17+ ion core
    V_C = build_scf_potential((2, 2, 5, 0, 1), 17.0, x, dx, r, sr, Z)  # 10e relaxed excited 2p^5 3p
    V_D = build_scf_potential((2, 2, 4, 0, 1), 17.0, x, dx, r, sr, Z)  # 9e final-ion 2p^4 3p (prev Basis C)

    # ------------------------------------------------------------------
    # 1A: Exact One-Orbital Bound-vs-Continuum Completeness Theorem (fine grid N=7200, r_max=25 so r_cut>=14.6 a0 >> r_tp(8p)=7.5 a0)
    # ------------------------------------------------------------------
    print("\n[1A: Exact One-Orbital Bound-vs-Continuum Completeness (P_2p^(B) expanded in V_A np, n=2..8)]:")
    x1, dx1, r1, sr1 = make_grid(N=7200, r_min=1e-5, r_max=25.0)
    V_A1 = CubicSpline(x, V_A)(x1)
    V_B1 = CubicSpline(x, V_B)(x1)
    V_C1 = CubicSpline(x, V_C)(x1)
    E2p_B, P2p_B = solve_bound_schr(V_B1, 1, 0, -100, -30, x1, dx1, r1, sr1, Z)
    np_A = {}
    for n in range(2, 9):
        e_lo = -(22.0**2) / (2.0 * n**2); e_hi = -(14.0**2) / (2.0 * n**2)
        En, Pn = solve_bound_schr(V_A1, 1, n - 2, e_lo, e_hi, x1, dx1, r1, sr1, Z)
        np_A[n] = (En, Pn, simpson(Pn * P2p_B * r1, x=x1))
    P_cont = P2p_B - sum(np_A[n][2] * np_A[n][1] for n in range(2, 9))
    cont_norm2 = simpson(P_cont**2 * r1, x=x1)
    print(f"  Bound norm^2 (n<=8) = {1.0 - cont_norm2:.6f} | Omitted continuum norm^2 = {cont_norm2:.3e} ({cont_norm2*100:.4f}%)")
    for eps_Ha in [5.0, 10.0, 25.0]:
        hw_Ha = eps_Ha - E2p_B
        Pc_d, ie = solve_cont_schr(V_B1, 2, eps_Ha, x1, dx1, r1, sr1, Z)
        ML_ex, MV_ex = dipole_LV(P2p_B, 1, Pc_d, 2, hw_Ha, ie, x1, dx1, r1)
        sL = sV = 0.0
        pts = {}
        for n in range(2, 9):
            ML_n, MV_n = dipole_LV(np_A[n][1], 1, Pc_d, 2, hw_Ha, ie, x1, dx1, r1)
            sL += np_A[n][2] * ML_n; sV += np_A[n][2] * MV_n
            if n in (2, 3, 4, 6, 8):
                pts[n] = ((sL / ML_ex)**2, (sV / MV_ex)**2)
        ML_rem, MV_rem = dipole_LV(P_cont, 1, Pc_d, 2, hw_Ha, ie, x1, dx1, r1)
        cl_L = (sL + ML_rem) / ML_ex; cl_V = (sV + MV_rem) / MV_ex
        print(f"  eps={eps_Ha:4.1f} Ha (hw={hw_Ha*HA_EV:4.0f} eV, r_cut={r1[ie]:.2f} a0): "
              + " | ".join(f"n<={n}: L={pts[n][0]:.4f},V={pts[n][1]:.4f}" for n in (2, 4, 6, 8)))
        print(f"    Continuum remainder: dML/ML={ML_rem/ML_ex*100:+.2f}%, dMV/MV={MV_rem/MV_ex*100:+.2f}% | Closure L={cl_L:.6f}, V={cl_V:.6f}")
        assert abs(cl_L - 1.0) < 1e-6 and abs(cl_V - 1.0) < 1e-6 and r1[ie] > 14.0
        if eps_Ha == 5.0:
            assert pts[8][0] > 1.075 and 0.985 < pts[8][1] < 1.000
            assert ML_rem / ML_ex < -0.035 and abs(MV_rem / MV_ex) < 0.01

    # Precompute common Fe17+ continuum waves on V_B on fine grid (N=7200, r_max=25 a0 so r_cut>=14.1 a0 through 2000 eV)!
    eps_grid = np.geomspace(0.05, 85.0, 34)
    cgrid = (x1, dx1, r1)
    cont_B = precompute_cont_waves(V_B1, [0, 1, 2, 3], eps_grid, x1, dx1, r1, sr1, Z)
    hws = [1460.0, 1600.0, 1800.0, 2000.0]

    # Build reusable basis engines (n<=6 with 3d, 4d for thermal & doubles; plus n<=8 for A & C!)
    models = {
        'BasisA_2p6':   Fe16BasisModel(V_A, x, dx, r, sr, n_max=8, include_d_max=4, Z=Z),
        'BasisB_2p5':   Fe16BasisModel(V_B, x, dx, r, sr, n_max=6, include_d_max=4, Z=Z),
        'BasisC_2p53p': Fe16BasisModel(V_C, x, dx, r, sr, n_max=8, include_d_max=4, Z=Z),
        'BasisD_2p43p': Fe16BasisModel(V_D, x, dx, r, sr, n_max=6, include_d_max=0, Z=Z),
    }
    dip_B = {bn: m.dipole_tables(cont_B, eps_grid, cont_grid=cgrid) for bn, m in models.items()}

    # ------------------------------------------------------------------
    # 1B: 4-Basis Balanced Initial (H^8) + Final (H^7) Singles CI (n<=3, 4, 6; plus n<=8 for A, C)
    # ------------------------------------------------------------------
    sol6_saved = {}
    for n_cap in [3, 4, 6]:
        print(f"\n[1B: 4-Basis Balanced Initial+Final Singles CI (n<={n_cap}, common V_cont=V_B)]:")
        v2p6_1460, v1S0_1460, l1S0_1460 = [], [], []
        v1S0_1600 = []
        for bn in ['BasisA_2p6', 'BasisB_2p5', 'BasisC_2p53p', 'BasisD_2p43p']:
            m = models[bn]; ML_t, PV_t = dip_B[bn]
            sol = m.solve_1S0_sector(n_cap, include_doubles_n3=False)
            if n_cap == 6: sol6_saved[bn] = sol
            dE = (sol['e1S0_ci'] - sol['e2p6_ci']) * HA_EV
            s0L_s, s0V_s = m.eval_pi_LV(sol['dets_i'], sol['fblocks'], sol['v2p6_sc'], sol['e2p6_sc'], False, hws, ML_t, PV_t, eps_grid)
            s0L_c, s0V_c = m.eval_pi_LV(sol['dets_i'], sol['fblocks'], sol['v2p6_ci'], sol['e2p6_ci'], True,  hws, ML_t, PV_t, eps_grid)
            s6L_s, s6V_s = m.eval_pi_LV(sol['dets_i'], sol['fblocks'], sol['v1S0_sc'], sol['e1S0_sc'], False, hws, ML_t, PV_t, eps_grid)
            s6L_c, s6V_c = m.eval_pi_LV(sol['dets_i'], sol['fblocks'], sol['v1S0_ci'], sol['e1S0_ci'], True,  hws, ML_t, PV_t, eps_grid)
            v2p6_1460.append(s0V_c[1460.0]); v1S0_1460.append(s6V_c[1460.0]); l1S0_1460.append(s6L_c[1460.0])
            v1S0_1600.append(s6V_c[1600.0])
            print(f"  {bn:13s} (ni={len(sol['dets_i']):3d}, dE={dE:.2f} eV):")
            print("    2p6  [LEN]: " + " | ".join(f"@{int(h)}: {s0L_s[h]:.3f}->{s0L_c[h]:.3f} ({s0L_c[h]/s0L_s[h]:.4f})" for h in hws))
            print("    2p6  [VEL]: " + " | ".join(f"@{int(h)}: {s0V_s[h]:.3f}->{s0V_c[h]:.3f} ({s0V_c[h]/s0V_s[h]:.4f})" for h in hws))
            print("    2p53p[LEN]: " + " | ".join(f"@{int(h)}: {s6L_s[h]:.3f}->{s6L_c[h]:.3f} ({s6L_c[h]/s6L_s[h]:.4f})" for h in hws))
            print("    2p53p[VEL]: " + " | ".join(f"@{int(h)}: {s6V_s[h]:.3f}->{s6V_c[h]:.3f} ({s6V_c[h]/s6V_s[h]:.4f})" for h in hws))
            if n_cap == 6 and bn == 'BasisC_2p53p':
                assert all(0.980 < s6L_c[h] / s6L_s[h] < 1.005 for h in hws)
                assert all(0.990 < s6V_c[h] / s6V_s[h] < 1.005 for h in hws)
        sp_L = (max(l1S0_1460) / min(l1S0_1460) - 1.0) * 100.0
        sp_V = (max(v1S0_1460) / min(v1S0_1460) - 1.0) * 100.0
        sp_V0 = (max(v2p6_1460) / min(v2p6_1460) - 1.0) * 100.0
        sp_V16 = (max(v1S0_1600) / min(v1S0_1600) - 1.0) * 100.0
        print(f"  --> 4-Basis Spread @1460 eV: 2p53p [LEN]={sp_L:.2f}% vs [VEL]={sp_V:.2f}% (@1600: {sp_V16:.2f}%) | 2p6 [VEL]={sp_V0:.2f}%")
        if n_cap == 6:
            assert sp_L > 20.0 and sp_V < 1.0 and sp_V0 < 1.0 and sp_V16 < 1.5

    # n<=8 check for BasisA vs BasisC (matching Zhou+26 Fig. 3 n<=8 cutoff for singles)
    print("\n[1B-ext: n<=8 Balanced Singles CI (BasisA_2p6 vs BasisC_2p53p) & FAC-like V_cont=V_basis (n<=6)]:")
    v8_vals = {}
    sol8_saved = {}
    for bn in ['BasisA_2p6', 'BasisC_2p53p']:
        m = models[bn]; ML_t, PV_t = dip_B[bn]
        sol8 = m.solve_1S0_sector(8, include_doubles_n3=False)
        sol8_saved[bn] = sol8
        s6L_s, s6V_s = m.eval_pi_LV(sol8['dets_i'], sol8['fblocks'], sol8['v1S0_sc'], sol8['e1S0_sc'], False, hws, ML_t, PV_t, eps_grid)
        s6L_c, s6V_c = m.eval_pi_LV(sol8['dets_i'], sol8['fblocks'], sol8['v1S0_ci'], sol8['e1S0_ci'], True,  hws, ML_t, PV_t, eps_grid)
        v8_vals[bn] = (s6L_c[1460.0], s6V_c[1460.0])
        print(f"  {bn:13s} (n<=8, ni={len(sol8['dets_i'])}):")
        print("    2p53p[LEN]: " + " | ".join(f"@{int(h)}: {s6L_s[h]:.3f}->{s6L_c[h]:.3f} ({s6L_c[h]/s6L_s[h]:.4f})" for h in hws))
        print("    2p53p[VEL]: " + " | ".join(f"@{int(h)}: {s6V_s[h]:.3f}->{s6V_c[h]:.3f} ({s6V_c[h]/s6V_s[h]:.4f})" for h in hws))
    assert v8_vals['BasisA_2p6'][0] / v8_vals['BasisC_2p53p'][0] > 1.13
    assert abs(v8_vals['BasisA_2p6'][1] / v8_vals['BasisC_2p53p'][1] - 1.0) < 0.01

    # FAC-like self-potential V_cont = V_basis at n<=6 (reusing exact sol6 from 1B, fine continuum grid!)
    for bn, Vc1 in [('BasisA_2p6', V_A1), ('BasisC_2p53p', V_C1)]:
        m = models[bn]
        cont_self = precompute_cont_waves(Vc1, [0, 1, 2], eps_grid, x1, dx1, r1, sr1, Z)
        ML_s, PV_s = m.dipole_tables(cont_self, eps_grid, [on for on in m.orb_names if int(on[0]) <= 6 and on[1] in ('s', 'p')], cont_grid=cgrid)
        sol6 = sol6_saved[bn]
        s0L_s, s0V_s = m.eval_pi_LV(sol6['dets_i'], sol6['fblocks'], sol6['v2p6_sc'], sol6['e2p6_sc'], False, hws, ML_s, PV_s, eps_grid)
        s0L_c, s0V_c = m.eval_pi_LV(sol6['dets_i'], sol6['fblocks'], sol6['v2p6_ci'], sol6['e2p6_ci'], True,  hws, ML_s, PV_s, eps_grid)
        s6L_s, s6V_s = m.eval_pi_LV(sol6['dets_i'], sol6['fblocks'], sol6['v1S0_sc'], sol6['e1S0_sc'], False, hws, ML_s, PV_s, eps_grid)
        s6L_c, s6V_c = m.eval_pi_LV(sol6['dets_i'], sol6['fblocks'], sol6['v1S0_ci'], sol6['e1S0_ci'], True,  hws, ML_s, PV_s, eps_grid)
        print(f"  FAC-like {bn:13s} (V_cont=V_basis, n<=6):")
        print("    2p6  [LEN]: " + " | ".join(f"@{int(h)}: {s0L_s[h]:.3f}->{s0L_c[h]:.3f} ({s0L_c[h]/s0L_s[h]:.4f})" for h in hws))
        print("    2p6  [VEL]: " + " | ".join(f"@{int(h)}: {s0V_s[h]:.3f}->{s0V_c[h]:.3f} ({s0V_c[h]/s0V_s[h]:.4f})" for h in hws))
        print("    2p53p[LEN]: " + " | ".join(f"@{int(h)}: {s6L_s[h]:.3f}->{s6L_c[h]:.3f} ({s6L_c[h]/s6L_s[h]:.4f})" for h in hws))
        print("    2p53p[VEL]: " + " | ".join(f"@{int(h)}: {s6V_s[h]:.3f}->{s6V_c[h]:.3f} ({s6V_c[h]/s6V_s[h]:.4f})" for h in hws))
        if bn == 'BasisA_2p6':
            assert s6L_c[1460.0] > s0L_c[1460.0] * 1.07  # Reproduces Zhou+26's spurious 2p53p > 2p6 length overshoot!
            assert s6V_c[1460.0] < s0V_c[1460.0]          # Velocity gauge restores physical ordering 2p53p < 2p6!

    # ------------------------------------------------------------------
    # 1C: Exact Roothaan-Hall HF Brillouin Control (BasisA_HF) & Balanced Singles+Doubles (2p2h, n<=4)
    # ------------------------------------------------------------------
    print("\n[1C: Exact Roothaan-Hall HF Control (BasisA_HF) & Balanced Singles+Doubles (2p2h, 3d, n<=4)]:")
    m_Ahf = Fe16BasisModel(V_A, x, dx, r, sr, n_max=6, include_d_max=3, fock_rot_2p6=True, Z=Z)
    dip_Ahf = m_Ahf.dipole_tables(cont_B, eps_grid, cont_grid=cgrid)
    sol_Ahf6 = m_Ahf.solve_1S0_sector(6, include_doubles_n3=False)
    print(f"  [Brillouin Check BasisA_HF (n<=6)]: max |<2s^2 2p^6 | H | 1p1h>| = {sol_Ahf6['max_brill']:.2e} Ha")
    assert sol_Ahf6['max_brill'] < 1e-10
    s0L_s, s0V_s = m_Ahf.eval_pi_LV(sol_Ahf6['dets_i'], sol_Ahf6['fblocks'], sol_Ahf6['v2p6_sc'], sol_Ahf6['e2p6_sc'], False, hws, *dip_Ahf, eps_grid)
    s0L_c, s0V_c = m_Ahf.eval_pi_LV(sol_Ahf6['dets_i'], sol_Ahf6['fblocks'], sol_Ahf6['v2p6_ci'], sol_Ahf6['e2p6_ci'], True,  hws, *dip_Ahf, eps_grid)
    print("  BasisA_HF (n<=6 singles) 2p6 [LEN]: " + " | ".join(f"@{int(h)}: {s0L_s[h]:.3f}->{s0L_c[h]:.3f} ({s0L_c[h]/s0L_s[h]:.4f})" for h in hws))
    print("  BasisA_HF (n<=6 singles) 2p6 [VEL]: " + " | ".join(f"@{int(h)}: {s0V_s[h]:.3f}->{s0V_c[h]:.3f} ({s0V_c[h]/s0V_s[h]:.4f})" for h in hws))
    assert all(abs(s0V_c[h] / s0V_s[h] - 1.0) < 0.008 and abs(s0L_c[h] / s0L_s[h] - 1.0) < 0.012 for h in hws)

    v2p2h_1460 = []
    for bn, m, dip in [('BasisA_HF', m_Ahf, dip_Ahf), ('BasisB_2p5', models['BasisB_2p5'], dip_B['BasisB_2p5']), ('BasisC_2p53p', models['BasisC_2p53p'], dip_B['BasisC_2p53p'])]:
        sol4d = m.solve_1S0_sector(4, include_doubles_n3=True)
        s0L_s, s0V_s = m.eval_pi_LV(sol4d['dets_i'], sol4d['fblocks'], sol4d['v2p6_sc'], sol4d['e2p6_sc'], False, hws, *dip, eps_grid)
        s0L_c, s0V_c = m.eval_pi_LV(sol4d['dets_i'], sol4d['fblocks'], sol4d['v2p6_ci'], sol4d['e2p6_ci'], True,  hws, *dip, eps_grid)
        s6L_s, s6V_s = m.eval_pi_LV(sol4d['dets_i'], sol4d['fblocks'], sol4d['v1S0_sc'], sol4d['e1S0_sc'], False, hws, *dip, eps_grid)
        s6L_c, s6V_c = m.eval_pi_LV(sol4d['dets_i'], sol4d['fblocks'], sol4d['v1S0_ci'], sol4d['e1S0_ci'], True,  hws, *dip, eps_grid)
        v2p2h_1460.append(s6V_c[1460.0])
        print(f"  {bn:13s} (n<=4 + 2p2h doubles, ni={len(sol4d['dets_i'])}):")
        print("    2p6  [VEL]: " + " | ".join(f"@{int(h)}: {s0V_s[h]:.3f}->{s0V_c[h]:.3f} ({s0V_c[h]/s0V_s[h]:.4f})" for h in hws))
        print("    2p53p[LEN]: " + " | ".join(f"@{int(h)}: {s6L_s[h]:.3f}->{s6L_c[h]:.3f} ({s6L_c[h]/s6L_s[h]:.4f})" for h in hws))
        print("    2p53p[VEL]: " + " | ".join(f"@{int(h)}: {s6V_s[h]:.3f}->{s6V_c[h]:.3f} ({s6V_c[h]/s6V_s[h]:.4f})" for h in hws))
        if bn == 'BasisC_2p53p':
            assert all(0.985 < s6L_c[h] / s6L_s[h] < 1.005 and 0.990 < s6V_c[h] / s6V_s[h] < 1.005 for h in hws)
    sp_2p2h = (max(v2p2h_1460) / min(v2p2h_1460) - 1.0) * 100.0
    print(f"  --> 3-Basis (n<=4 + 2p2h) Spread @1460 eV [VEL] = {sp_2p2h:.2f}%")
    assert sp_2p2h < 1.2

    # ------------------------------------------------------------------
    # 1D: Balanced Initial+Final CI Even+Odd Thermal LTE Average at T_e = 180 eV
    # ------------------------------------------------------------------
    print("\n[1D: Thermal LTE Average at T_e=180 eV (even+odd 2^8+2^7 3^1, n<=4, BALANCED i+f CI, V_cont=V_B)]:")
    th_V1460 = []
    for bn in ['BasisA_2p6', 'BasisB_2p5', 'BasisC_2p53p']:
        m = models[bn]
        sL, cL, sV, cV = m.run_thermal_lte(4, hws, *dip_B[bn], eps_grid, T_eV=180.0)
        th_V1460.append(cV[1460.0])
        print(f"  {bn:13s} [LEN]: " + " | ".join(f"@{int(h)}: {sL[h]:.3f}->{cL[h]:.3f} ({cL[h]/sL[h]:.4f})" for h in hws))
        print(f"  {bn:13s} [VEL]: " + " | ".join(f"@{int(h)}: {sV[h]:.3f}->{cV[h]:.3f} ({cV[h]/sV[h]:.4f})" for h in hws))
        if bn in ('BasisB_2p5', 'BasisC_2p53p'):
            assert all(cV[h] / sV[h] < 1.00 and cL[h] / sL[h] < 1.00 for h in hws)
    th_sp = (max(th_V1460) / min(th_V1460) - 1.0) * 100.0
    print(f"  --> 3-Basis Thermal LTE Spread @1460 eV [VEL] = {th_sp:.2f}%")
    assert th_sp < 1.2

    # ------------------------------------------------------------------
    # 1E: Closed-L Fe15+ vs Open-L Fe16+/Fe17+ Contraction, Sudden Overlap, & Grid Convergence
    # ------------------------------------------------------------------
    print("\n[1E: Closed-L Fe15+ vs Open-L Fe16+/Fe17+ 2p-Orbital Contraction & Sudden Overlap]:")
    V_15g = build_scf_potential((2, 2, 6, 1, 0), 16.0, x, dx, r, sr, Z)
    V_15e = build_scf_potential((2, 2, 6, 0, 1), 16.0, x, dx, r, sr, Z)
    V_17g = build_scf_potential((2, 2, 5, 0, 0), 18.0, x, dx, r, sr, Z)
    V_17e = build_scf_potential((2, 2, 4, 0, 1), 18.0, x, dx, r, sr, Z)
    ovs = []
    for ion, Vg, Ve in [('Fe15+ (closed 2p^6: 3s->3p)', V_15g, V_15e),
                        ('Fe16+ (open 2p^5 3p vs 2p^6)', V_A, V_C),
                        ('Fe17+ (open 2p^4 3p vs 2p^5)', V_17g, V_17e)]:
        eg, pg = solve_bound_schr(Vg, 1, 0, -100, -30, x, dx, r, sr, Z)
        ee, pe = solve_bound_schr(Ve, 1, 0, -100, -30, x, dx, r, sr, Z)
        _, p3 = solve_bound_schr(Vg, 1, 1, -45, -8, x, dx, r, sr, Z)
        dI = (eg - ee) * HA_EV
        ov = abs(simpson(p3 * pe * r, x=x))
        drp = (simpson(pe**2 * r**2, x=x) / simpson(pg**2 * r**2, x=x) - 1.0) * 100.0
        ovs.append(ov)
        print(f"  {ion:30s}: dI_2p={dI:+6.2f} eV | |<3p_g|2p_exc>|={ov:.5f} | d<r>_2p={drp:+.3f}%")
    assert ovs[1] / ovs[0] > 30.0

    # Non-orthogonal spectator overlap |det S|^2 between relaxed initial 2p^5 3p (V_C) and relaxed final 2p^4 3p (V_D)
    S_spec2 = (simpson(models['BasisC_2p53p'].P1s * models['BasisD_2p43p'].P1s * r, x=x)**4 *
               simpson(models['BasisC_2p53p'].orbs['2s'][2] * models['BasisD_2p43p'].orbs['2s'][2] * r, x=x)**4 *
               simpson(models['BasisC_2p53p'].orbs['2p'][2] * models['BasisD_2p43p'].orbs['2p'][2] * r, x=x)**8 *
               simpson(models['BasisC_2p53p'].orbs['3p'][2] * models['BasisD_2p43p'].orbs['3p'][2] * r, x=x)**2)
    print(f"  Non-orthogonal sudden overlap |det S_spec|^2 (2p^5 3p -> 2p^4 3p) = {S_spec2:.5f} (shakeup={(1-S_spec2)*100:.2f}%)")
    assert 0.985 < S_spec2 < 0.998

    print("\n[Radial & Continuum-Cutoff Grid Convergence Check]:")
    print("  BasisC_2p53p (n<=4 balanced i+f CI, 2p5 3p ^1S0 @1600 eV, bound grid N=1800..3000):")
    g_rats = []
    for Ng in [1800, 2400, 3000]:
        if Ng == 2400:
            mg, dipg = models['BasisC_2p53p'], dip_B['BasisC_2p53p']
        else:
            xg, dxg, rg, srg = make_grid(N=Ng, r_min=1e-5, r_max=45.0)
            VBg = build_scf_potential((2, 2, 5, 0, 0), 17.0, xg, dxg, rg, srg, Z)
            VCg = build_scf_potential((2, 2, 5, 0, 1), 17.0, xg, dxg, rg, srg, Z)
            mg = Fe16BasisModel(VCg, xg, dxg, rg, srg, n_max=4, include_d_max=0, Z=Z)
            cg = precompute_cont_waves(CubicSpline(xg, VBg)(x1), [0, 1, 2], eps_grid, x1, dx1, r1, sr1, Z)
            dipg = mg.dipole_tables(cg, eps_grid, cont_grid=cgrid)
        solg = mg.solve_1S0_sector(4, include_doubles_n3=False)
        sL_s, sV_s = mg.eval_pi_LV(solg['dets_i'], solg['fblocks'], solg['v1S0_sc'], solg['e1S0_sc'], False, [1600.0], *dipg, eps_grid)
        sL_c, sV_c = mg.eval_pi_LV(solg['dets_i'], solg['fblocks'], solg['v1S0_ci'], solg['e1S0_ci'], True,  [1600.0], *dipg, eps_grid)
        g_rats.append(sV_c[1600.0] / sV_s[1600.0])
        print(f"    N={Ng:4d}: [LEN]={sL_c[1600.0]:.5f} (CI/SC={sL_c[1600.0]/sL_s[1600.0]:.5f}) | [VEL]={sV_c[1600.0]:.5f} (CI/SC={sV_c[1600.0]/sV_s[1600.0]:.5f})")
    assert abs(g_rats[2] - g_rats[1]) < 5e-4
    print("  BasisA_2p6 (n<=8 balanced i+f CI, 2p5 3p ^1S0 @1600 & @2000 eV, continuum grid N_c=5400..9600, r_max=25 a0):")
    mA = models['BasisA_2p6']; sA8 = sol8_saved['BasisA_2p6']
    c_chk = []
    for Nc in [5400, 7200, 9600]:
        if Nc == 7200:
            dip_c = dip_B['BasisA_2p6']
        else:
            xc_, dxc_, rc_, src_ = make_grid(N=Nc, r_min=1e-5, r_max=25.0)
            cc_ = precompute_cont_waves(CubicSpline(x, V_B)(xc_), [0, 1, 2], eps_grid, xc_, dxc_, rc_, src_, Z)
            dip_c = mA.dipole_tables(cc_, eps_grid, [on for on in mA.orb_names if on[1] in ('s', 'p')], cont_grid=(xc_, dxc_, rc_))
        sL_s, sV_s = mA.eval_pi_LV(sA8['dets_i'], sA8['fblocks'], sA8['v1S0_sc'], sA8['e1S0_sc'], False, [1600.0, 2000.0], *dip_c, eps_grid)
        sL_c, sV_c = mA.eval_pi_LV(sA8['dets_i'], sA8['fblocks'], sA8['v1S0_ci'], sA8['e1S0_ci'], True,  [1600.0, 2000.0], *dip_c, eps_grid)
        c_chk.append((sL_c[1600.0], sL_c[2000.0], sV_c[1600.0], sV_c[2000.0]))
        print(f"    N_c={Nc:4d}: @1600 [LEN]={sL_c[1600.0]:.5f} ({sL_c[1600.0]/sL_s[1600.0]:.5f}), [VEL]={sV_c[1600.0]:.5f} | @2000 [LEN]={sL_c[2000.0]:.5f} ({sL_c[2000.0]/sL_s[2000.0]:.5f}), [VEL]={sV_c[2000.0]:.5f}")
    assert abs(c_chk[2][0] - c_chk[1][0]) / c_chk[2][0] < 1e-3 and abs(c_chk[2][1] - c_chk[1][1]) / c_chk[2][1] < 1e-3


# ==============================================================================
# PART 2: MAGNESIUM K-SHELL CONTINUUM CEILING (E >= 1800 eV) & LYMAN-WING AUDIT
# ==============================================================================
def solve_hnc_asd_mg(Z_star, Z_ion_tail, T_eV, ne_cm3, r):
    T_Ha = T_eV / HA_EV; ne_au = ne_cm3 * A0_CM**3; ni_au = ne_au / Z_star
    R_WS = (3.0 / (4.0 * np.pi * ni_au))**(1.0 / 3.0)
    lam_De = np.sqrt(T_Ha / (4.0 * np.pi * ne_au))
    Gamma = Z_star**2 / (R_WS * T_Ha)
    M = 1024; R_box = 20.0 * R_WS; dr = R_box / M; rg = np.arange(1, M) * dr
    dk = np.pi / R_box; kg = np.arange(1, M) * dk
    beta_u = (Z_star**2 / (T_Ha * rg)) * np.exp(-rg / lam_De)
    gamma_r = np.zeros_like(rg)
    for it in range(400):
        c_r = np.exp(-beta_u + gamma_r) - 1.0 - gamma_r
        ck = (4.0 * np.pi / kg) * (0.5 * dst(rg * c_r, type=1) * dr)
        denom = np.maximum(1.0 - ni_au * ck, 0.05)
        gammak = ck / denom - ck
        gamma_new = (1.0 / (2.0 * np.pi**2 * rg)) * (0.5 * dst(kg * gammak, type=1) * dk)
        err = np.max(np.abs(gamma_new - gamma_r))
        mix = 0.25 if it < 60 else 0.45
        gamma_r = (1.0 - mix) * gamma_r + mix * gamma_new
        if err < 1e-9: break
    g_ii = np.exp(-beta_u + gamma_r)
    lam_th = 1.0 / np.sqrt(2.0 * np.pi * T_Ha)
    r_eff = np.sqrt(rg**2 + lam_th**2)
    V_tot = -(Z_star / r_eff) * np.exp(-rg / lam_De)
    for _ in range(80):
        y = np.maximum(0.0, -V_tot / T_Ha)
        dn_e = ne_au * (erfcx(np.sqrt(y)) + 2.0 * np.sqrt(y / np.pi) - 1.0)
        Q_ion = np.trapezoid(-Z_star * ni_au * (g_ii - 1.0) * 4.0 * np.pi * rg**2, rg)
        Q_e = np.trapezoid(dn_e * 4.0 * np.pi * rg**2, rg)
        scale_e = max(0.0, (Z_star - Q_ion) / max(Q_e, 1e-30))
        rho_scr = scale_e * dn_e - Z_star * ni_au * (g_ii - 1.0)
        g1 = rho_scr * 4.0 * np.pi * rg**2
        I1 = np.zeros_like(rg); I1[1:] = np.cumsum(0.5 * (g1[:-1] + g1[1:]) * dr)
        g2 = rho_scr * 4.0 * np.pi * rg
        I2 = np.zeros_like(rg); I2[:-1] = np.cumsum((0.5 * (g2[:-1] + g2[1:]) * dr)[::-1])[::-1]
        V_scr_g = I1 / rg + I2
        V_tot = 0.6 * V_tot + 0.4 * (-Z_star / r_eff + V_scr_g)
    V_scr = np.interp(r, rg, V_scr_g, left=V_scr_g[0], right=Z_star / r[-1]) * (Z_ion_tail / Z_star)
    return V_scr, R_WS, Gamma, err


def saha_mg(T_eV, ne_cm3, ipd_mode='SP'):
    lam_th = H_CGS / np.sqrt(2.0 * np.pi * M_E * T_eV * EV_ERG)
    saha_p = 2.0 / (ne_cm3 * lam_th**3)
    def get_ipd(Z_ion):
        if ipd_mode == 'none': return 0.0
        a_i = (3.0 * Z_ion / (4.0 * np.pi * ne_cm3))**(1.0 / 3.0)
        if ipd_mode == 'IS': return 1.5 * Z_ion * E_ESU**2 / a_i / EV_ERG
        if ipd_mode == 'HNC_match': return 1.04 * 1.5 * Z_ion * E_ESU**2 / a_i / EV_ERG
        zstar = 12.0
        D = np.sqrt(T_eV * EV_ERG / (4.0 * np.pi * ne_cm3 * (zstar + 1.0) * E_ESU**2))
        return (T_eV / (2.0 * (zstar + 1.0))) * (((a_i / D)**3 + 1.0)**(2.0 / 3.0) - 1.0)
    dI8, dI9, dI10, dI11 = [get_ipd(z) for z in (9, 10, 11, 12)]
    U12 = 1.0
    U11 = 2.0 + sum(2 * n**2 * np.exp(-1962.665 * (1 - 1 / n**2) / T_eV) for n in (2, 3, 4, 5) if 1962.665 * (1 - 1 / n**2) < 1962.665 - dI11)
    U10 = 1.0 + sum(4 * n**2 * np.exp(-En / T_eV) for n, En in [(2, 1345.0), (3, 1580.0), (4, 1660.0), (5, 1696.0)] if En < 1761.805 - dI10)
    U9 = 2.0 + 6.0 * np.exp(-20.0 / T_eV) + sum(g * np.exp(-En / T_eV) for g, En in [(18, 205.0), (32, 275.0)] if En < 367.489 - dI9)
    U8 = 1.0 + 12.0 * np.exp(-20.0 / T_eV) + 15.0 * np.exp(-45.0 / T_eV) + (36.0 * np.exp(-185.0 / T_eV) if 185.0 < 327.99 - dI8 else 0.0)
    w8 = 1.0
    w9 = w8 * (U9 / U8) * saha_p * np.exp(-(327.99 - dI8) / T_eV)
    w10 = w9 * (U10 / U9) * saha_p * np.exp(-(367.489 - dI9) / T_eV)
    w11 = w10 * (U11 / U10) * saha_p * np.exp(-(1761.805 - dI10) / T_eV)
    w12 = w11 * (U12 / U11) * saha_p * np.exp(-(1962.665 - dI11) / T_eV)
    tot = w8 + w9 + w10 + w11 + w12
    fr = {'Be': w8 / tot, 'Li': w9 / tot, 'He': w10 / tot, 'H': w11 / tot, 'bare': w12 / tot}
    return fr, (U10 - 1.0) / U10, sum(z * fr[k] for z, k in [(8,'Be'),(9,'Li'),(10,'He'),(11,'H'),(12,'bare')])


def run_part2():
    print("\n" + "=" * 78)
    print("PART 2: MAGNESIUM K-SHELL CONTINUUM CEILING (E >= 1800 eV) & LYMAN-WING AUDIT")
    print("=" * 78)
    x, dx, r, sr = make_grid(N=2000, r_min=1e-5, r_max=60.0)
    Z = 12.0; A_MG = MASSES['Mg']

    # 1. Exact H-like Mg11+ benchmark, K-shell TRK, and exact Lyman series oscillator strengths
    V_H = -Z / r
    E_H, P_H = solve_bound_schr(V_H, 0, 0, -80.0, -55.0, x, dx, r, sr, Z)
    E_H_ex = -72.0 * HA_EV
    s_errs, g_errs = [], []
    for hw in [1970.0, 2200.0, 2500.0, 3000.0]:
        Pc, ie = solve_cont_schr(V_H, 1, hw / HA_EV + E_H, x, dx, r, sr, Z)
        ML, MV = dipole_LV(P_H, 0, Pc, 1, hw / HA_EV, ie, x, dx, r)
        sig = (4.0 * np.pi**2 / 3.0) * ALPHA * A0_CM**2 * (hw / HA_EV) * ML**2
        s_errs.append(abs(sig / stobbe_1s(hw, Z) - 1.0)); g_errs.append(abs(ML / MV - 1.0))
    f_bb = 0.0
    lyman_lines = []
    lyman_hi = []
    I_H_nist = 1962.665
    for n in range(2, 16):
        Enp, Pnp = solve_bound_schr(V_H, 1, n - 2, -72.0 / n**2 * 1.15, -72.0 / n**2 * 0.85, x, dx, r, sr, Z)
        fn = (2.0 / 3.0) * (Enp - E_H) * simpson(P_H * Pnp * r**2, x=x)**2
        f_bb += fn
        if n in (3, 4, 5):  # Ly-beta (1744.6 eV), Ly-gamma (1840.0 eV), Ly-delta (1884.2 eV)
            lyman_lines.append((n, I_H_nist * (1.0 - 1.0 / n**2), fn))
        elif n >= 6:
            lyman_hi.append((n, I_H_nist * (1.0 - 1.0 / n**2), fn))
    eps_bf = np.geomspace(1e-3, 1500.0, 110)
    df_bf = []
    for ep in eps_bf:
        Pc, ie = solve_cont_schr(V_H, 1, ep, x, dx, r, sr, Z)
        df_bf.append((2.0 / 3.0) * (ep - E_H) * simpson(P_H[:ie + 1] * Pc * r[:ie + 1]**2, x=x[:ie + 1])**2)
    f_bf = simpson(np.array(df_bf), x=eps_bf)
    print(f"[Benchmark] Mg11+ 1s: E={E_H*HA_EV:.6f} eV (err={abs(E_H*HA_EV-E_H_ex):.2e}) | Stobbe err={max(s_errs):.2e} | L/V gauge={max(g_errs):.2e}")
    print(f"[Benchmark] Mg11+ K-shell TRK: F_BB(n<=15)={f_bb:.5f} + F_BF={f_bf:.5f} = {f_bb+f_bf:.5f} (exact 1.00000)")
    print("[Mg11+ Lyman Lines Above 1700 eV]: " + " | ".join(f"1s->{n}p: {E0:.2f} eV (f={fn:.5f})" for n, E0, fn in lyman_lines))
    assert abs(E_H * HA_EV - E_H_ex) < 1e-5 and max(s_errs) < 2e-5 and max(g_errs) < 1e-8 and abs(f_bb + f_bf - 0.9946) < 0.005

    # 2. Exact HF Mg10+ (1s^2), Mg9+ (1s^2 2s), and Cold Neutral Mg0 (1s^2 2s^2 2p^6 3s^2)
    P_He = P_H.copy()
    for _ in range(35):
        V_ee = hartree_pot(P_He**2, r, dx)
        V_He = -Z / r + V_ee
        E_He, P_He = solve_bound_schr(V_He, 0, 0, -75.0, -55.0, x, dx, r, sr, Z)
    I_He_dSCF = (E_H - (2.0 * E_He - simpson(P_He**2 * V_ee * r, x=x))) * HA_EV

    V_Li = V_He.copy()
    for _ in range(30):
        E1s_Li, P1s_Li = solve_bound_schr(V_Li, 0, 0, -75.0, -50.0, x, dx, r, sr, Z)
        _, P2s_Li = solve_bound_schr(V_Li, 0, 1, -20.0, -8.0, x, dx, r, sr, Z)
        V_Li = 0.5 * V_Li + 0.5 * (-Z / r + hartree_pot(P1s_Li**2 + P2s_Li**2, r, dx))
    V_Li_2sc = -Z / r + hartree_pot(2.0 * P1s_Li**2, r, dx)
    E2s_ion, P2s_ion = solve_bound_schr(V_Li_2sc, 0, 1, -20.0, -8.0, x, dx, r, sr, Z)

    xc0, dxc0, rc0, src0 = make_grid(N=1600, r_min=1e-5, r_max=20.0)
    Vn0 = -Z / rc0
    for _ in range(28):
        e1n0, p1n0 = solve_bound_schr(Vn0, 0, 0, -70, -35, xc0, dxc0, rc0, src0, Z)
        e2sn0, p2sn0 = solve_bound_schr(Vn0, 0, 1, -15, -1, xc0, dxc0, rc0, src0, Z)
        e2pn0, p2pn0 = solve_bound_schr(Vn0, 1, 0, -15, -0.5, xc0, dxc0, rc0, src0, Z)
        _, p3sn0 = solve_bound_schr(Vn0, 0, 2, -2, -0.05, xc0, dxc0, rc0, src0, Z)
        rhn0 = 2 * p1n0**2 + 2 * p2sn0**2 + 6 * p2pn0**2 + 2 * p3sn0**2
        Vn0 = 0.5 * Vn0 + 0.5 * np.minimum(-Z / rc0 + hartree_pot(rhn0, rc0, dxc0) - 0.72 * 1.5 * ((3 / np.pi) * rhn0 / (4 * np.pi * rc0**2))**(1 / 3), -1.0 / rc0)
    V_sic0 = -Z / rc0 + hartree_pot(1 * p1n0**2 + 2 * p2sn0**2 + 6 * p2pn0**2 + 2 * p3sn0**2, rc0, dxc0)
    xf, dxf, rf, srf = make_grid(N=4000, r_min=1e-5, r_max=20.0)
    V_neu = np.interp(xf, xc0, Vn0); V_neu_sic = np.interp(xf, xc0, V_sic0)
    e1n, p1n = solve_bound_schr(V_neu_sic, 0, 0, -70, -35, xf, dxf, rf, srf, Z)
    e2sn, p2sn = solve_bound_schr(V_neu, 0, 1, -15, -1, xf, dxf, rf, srf, Z)
    e2pn, p2pn = solve_bound_schr(V_neu, 1, 0, -15, -0.5, xf, dxf, rf, srf, Z)
    print(f"[HF Ionization] Mg10+ dSCF I={I_He_dSCF:.2f} eV (NIST 1761.81) | Mg9+ I_2s={-E2s_ion*HA_EV:.2f} eV (NIST 367.49) | Cold Mg0 1s={-e1n*HA_EV:.1f} eV (NIST 1303.0)")

    # 3. Plasma screening audit on Mg10+ at T_e=182 eV, n_e=3.1e22 cm^-3
    T_z, ne_z = 182.0, 3.1e22
    ne_au = ne_z * A0_CM**3
    R_WS = (3.0 * 10.0 / (4.0 * np.pi * ne_au))**(1.0 / 3.0)
    lam_De = np.sqrt((T_z / HA_EV) / (4.0 * np.pi * ne_au))
    V_DH = np.minimum(V_He + (11.0 / r) * (1.0 - np.exp(-r / lam_De)), 0.0)
    V_IS = np.minimum(V_He + np.where(r <= R_WS, (11.0 / (2.0 * R_WS)) * (3.0 - (r / R_WS)**2), 11.0 / r), 0.0)
    V_scr_HNC, _, Gam_Mg, hnc_err = solve_hnc_asd_mg(10.0, 11.0, T_z, ne_z, r)
    V_HNC = np.minimum(V_He + V_scr_HNC, 0.0)
    assert hnc_err < 1e-8

    print(f"[Mg10+ Screening Audit at T_e=182 eV, n_e=3.1e22 cm^-3 (Gamma={Gam_Mg:.3f}, HNC res={hnc_err:.2e})]:")
    scr_k = {}
    for pname, Vp in [('Isolated', V_He), ('DH_elec', V_DH), ('IS', V_IS), ('HNC_ASD', V_HNC)]:
        Eb, Pb = solve_bound_schr(Vp, 0, 0, -75.0, -50.0, x, dx, r, sr, Z)
        ipd = (Eb - E_He) * HA_EV
        Pc18, ie18 = solve_cont_schr(Vp, 1, 1800.0 / HA_EV + Eb, x, dx, r, sr, Z)
        k1800 = 2.0 * (4 * np.pi**2 / 3) * ALPHA * A0_CM**2 * (1800.0 / HA_EV) * (N_A / A_MG) * simpson(Pb[:ie18 + 1] * Pc18 * r[:ie18 + 1]**2, x=x[:ie18 + 1])**2
        eps40 = 40.0 / HA_EV; hw40 = (eps40 - Eb) * HA_EV
        Pc40, ie40 = solve_cont_schr(Vp, 1, eps40, x, dx, r, sr, Z)
        k_e40 = 2.0 * (4 * np.pi**2 / 3) * ALPHA * A0_CM**2 * (hw40 / HA_EV) * (N_A / A_MG) * simpson(Pb[:ie40 + 1] * Pc40 * r[:ie40 + 1]**2, x=x[:ie40 + 1])**2
        scr_k[pname] = (Eb, Pb, Vp, ipd, k1800, k_e40)
    k1800_iso, ke40_iso = scr_k['Isolated'][4], scr_k['Isolated'][5]
    for pname in ['Isolated', 'DH_elec', 'IS', 'HNC_ASD']:
        _, _, _, ipd, k18, ke = scr_k[pname]
        print(f"  {pname:8s}: IPD={ipd:5.2f} eV | fixed-eps(40eV)={ke/ke40_iso:.4f} | fixed-hw(1800)={k18:.1f} ({k18/k1800_iso:.5f})")
        assert abs(k18 / k1800_iso - 1.0) < 0.001

    # 4. Audit of 1745-1760 eV Ly-beta line wing (withdrawing pure-BF bound at 1760 eV) &
    #    Rigorous K-shell Continuum Ceiling strictly at E >= 1800 eV (1800, 1820, 1850, 1870, 1895 eV)
    fr_nom, fHe_exc, Zbar = saha_mg(T_z, ne_z, 'SP')
    fr_cd, fHe_cd, _ = saha_mg(T_z * 0.96, ne_z * 1.25, 'SP')
    fr_hs, fHe_hs, _ = saha_mg(T_z * 1.04, ne_z * 0.75, 'SP')
    Eb_h, Pb_h, Vp_h = scr_k['HNC_ASD'][:3]

    def lyman_wing(hw, fH, gam_eV):
        return sum(fH * fn * K_PER_F['Mg'] * (gam_eV / np.pi) / ((hw - E0)**2 + gam_eV**2)
                   for _, E0, fn in lyman_lines)

    print(f"\n[1745-1760 eV Mg11+ Ly-beta Line Wing Check (f_H nom={fr_nom['H']:.3f}, hot/low-ne={fr_hs['H']:.3f})]:")
    print(f"  Fig. S2 @1745 eV (Ly-beta peak): PrismSPECT={ZHOU_FIGS2_MG['PrismSPECT'][1745]:.0f} | Zhou+26={ZHOU_FIGS2_MG['This_work'][1745]:.0f} cm^2/g")
    print(f"  Lorentzian Ly-b/g/d wing @1760 eV (15.4 eV from Ly-b): nom(gam=6eV)=+{lyman_wing(1760, fr_nom['H'], 6.0):.1f}, hot(gam=10eV)=+{lyman_wing(1760, fr_hs['H'], 10.0):.1f} cm^2/g")
    print("  --> Earlier bound-free-only 1760 eV ceiling (2615 cm^2/g) & +131.8 cm^2/g Z2624 bound WITHDRAWN; rigorous ceiling restricted to E >= 1800 eV.")

    print("\n[Rigorous Mg K-Shell Continuum Ceiling at E >= 1800 eV (Above 1744.6 eV Ly-beta Line)]:")
    ceil_1800 = cold_1800 = lte_cd_1800 = lte_hs_1800 = wing_1800_hot = 0.0
    for hw in [1800.0, 1820.0, 1850.0, 1870.0, 1895.0]:
        pref = (4 * np.pi**2 / 3) * ALPHA * A0_CM**2 * (hw / HA_EV) * (N_A / A_MG)
        Pc_he, ie_he = solve_cont_schr(Vp_h, 1, hw / HA_EV + Eb_h, x, dx, r, sr, Z)
        k_he = 2.0 * pref * simpson(Pb_h[:ie_he + 1] * Pc_he * r[:ie_he + 1]**2, x=x[:ie_he + 1])**2
        Pc_l1, ie_l1 = solve_cont_schr(V_Li, 1, hw / HA_EV + E1s_Li, x, dx, r, sr, Z)
        Pc_l2, ie_l2 = solve_cont_schr(V_Li_2sc, 1, hw / HA_EV + E2s_ion, x, dx, r, sr, Z)
        k_li = pref * (2.0 * simpson(P1s_Li[:ie_l1 + 1] * Pc_l1 * r[:ie_l1 + 1]**2, x=x[:ie_l1 + 1])**2
                       + simpson(P2s_ion[:ie_l2 + 1] * Pc_l2 * r[:ie_l2 + 1]**2, x=x[:ie_l2 + 1])**2)
        Pc_n1, ie_n1 = solve_cont_schr(V_neu_sic, 1, hw / HA_EV + e1n, xf, dxf, rf, srf, Z)
        Pc_n2, ie_n2 = solve_cont_schr(V_neu, 1, hw / HA_EV + e2sn, xf, dxf, rf, srf, Z)
        k_neu = pref * (2.0 * simpson(p1n[:ie_n1 + 1] * Pc_n1 * rf[:ie_n1 + 1]**2, x=xf[:ie_n1 + 1])**2
                        + 2.0 * simpson(p2sn[:ie_n2 + 1] * Pc_n2 * rf[:ie_n2 + 1]**2, x=xf[:ie_n2 + 1])**2)
        for lf, w in [(0, 1.0 / 3.0), (2, 2.0 / 3.0)]:
            Pc_np, ie_np = solve_cont_schr(V_neu, lf, hw / HA_EV + e2pn, xf, dxf, rf, srf, Z)
            k_neu += 6.0 * w * pref * simpson(p2pn[:ie_np + 1] * Pc_np * rf[:ie_np + 1]**2, x=xf[:ie_np + 1])**2
        T_K = T_z * EV_ERG / KB_CGS; nu = hw * EV_ERG / H_CGS
        k_ffsc = 3.692e8 * (T_K**(-0.5)) * (Zbar**2) * ne_z * (N_A / A_MG) * (nu**(-3)) * 1.15 * (1 - np.exp(-hw / T_z)) + SIGMA_T * Zbar * (N_A / A_MG)
        k_ceil_hot = max(k_he, k_li) + k_ffsc
        k_ceil_cold = k_neu + k_ffsc
        k_lte = (fr_nom['Be'] + fr_nom['Li']) * k_li + fr_nom['He'] * (1.0 - 0.5 * fHe_exc) * k_he + k_ffsc
        kw_nom = lyman_wing(hw, fr_nom['H'], 10.0)
        kw_hot = lyman_wing(hw, fr_hs['H'], 10.0)
        k_ceil_wing = k_ceil_hot + kw_hot  # Conservative hot-K + hot-corner Ly-b/g/d Lorentzian wing (HWHM=10 eV)
        kz = ZHOU_FIGS2_MG['This_work'][int(hw)]
        kb = ZHOU_FIGS2_MG['Te3_ne_m25'][int(hw)]
        if hw == 1800.0:
            ceil_1800, cold_1800, wing_1800_hot = k_ceil_hot, k_ceil_cold, kw_hot
            lte_cd_1800 = (fr_cd['Be'] + fr_cd['Li']) * k_li + fr_cd['He'] * (1.0 - 0.5 * fHe_cd) * k_he + k_ffsc
            lte_hs_1800 = (fr_hs['Be'] + fr_hs['Li']) * k_li + fr_hs['He'] * (1.0 - 0.5 * fHe_hs) * k_he + k_ffsc
        print(f"  E={int(hw):4d} eV: Zhou={kz:4.0f} (low-ne={kb:4.0f}) | Hot-K={k_ceil_hot:6.1f} (+{(kz/k_ceil_hot-1)*100:4.1f}%) | +Wing(hot,10eV)={k_ceil_wing:6.1f} (+{(kz/k_ceil_wing-1)*100:4.1f}%) | ColdMg0={k_ceil_cold:6.1f} (+{(kz/k_ceil_cold-1)*100:4.1f}%) | LTE={k_lte:6.1f}")
        min_wing_rat = 1.29 if hw == 1850.0 else 1.32  # 1850 eV sits 10 eV above Ly-gamma (1840 eV); valleys exceed >32%
        assert kz / k_ceil_hot > 1.36 and kz / k_ceil_wing > min_wing_rat and kz / k_ceil_cold > 1.34 and kb / k_ceil_hot > 1.20

    # Higher Lyman series (n=6..15, starting at 1908.2 eV near the IPD-merged edge) & He-like 1s2l excited population check
    hi_wings = [sum(fr_hs['H'] * fn * K_PER_F['Mg'] * (10.0 / np.pi) / ((hw - E0)**2 + 100.0) for _, E0, fn in lyman_hi)
                for hw in [1800.0, 1820.0, 1850.0, 1870.0, 1895.0]]
    assert max(hi_wings[:4]) < 10.0 and hi_wings[4] < 45.0
    assert fr_nom['He'] * fHe_exc < 0.03 and fr_hs['He'] * fHe_hs < 0.04
    print(f"  Higher Lyman (n=6..15, E>=1908.2 eV, un-dissolved hot-corner wing): "
          f"{hi_wings[0]:.1f}, {hi_wings[1]:.1f}, {hi_wings[2]:.1f}, {hi_wings[3]:.1f}, {hi_wings[4]:.1f} cm^2/g | "
          f"He*(1s2l exc): nom={fr_nom['He']*fHe_exc*100:.1f}%, hot={fr_hs['He']*fHe_hs*100:.1f}%")

    # PrismSPECT baseline scope & withdrawal of SCO-RCG-referenced Z2624 Fe-shift limits at 1800 eV
    print("[PrismSPECT Baseline Scope & Withdrawal of SCO-RCG-Referenced Z2624 Bound at 1800 eV]:")
    print(f"  LTE_box@1800=[{lte_hs_1800:.1f}, {lte_cd_1800:.1f}] | Hot-K={ceil_1800:.1f} (+hot-wing={ceil_1800+wing_1800_hot:.1f}) | ColdMg0={cold_1800:.1f} cm^2/g")
    print(f"  Fig. S2 PrismSPECT curve ends at ~1767 eV ({ZHOU_FIGS2_MG['PrismSPECT'][1767]:.0f} cm^2/g; Bailey+15 ED Fig. 2d ends at 7.0 A ~ 1771 eV).")
    print("  --> Earlier SCO-RCG-referenced Z2624 Fe-shift bounds (+77.3, +105.5, +103.6, 168.0 cm^2/g) and +1032.1 cm^2/g ramp comparison at 1800 eV WITHDRAWN.")
    print(f"  Direct PrismSPECT comparison @1680 eV: Zhou+26 Fig. S2 ramp = +{ZHOU_FIGS2_MG['Linear_ramp'][1680]:.0f} cm^2/g (x eta=0.658 -> +{ZHOU_FIGS2_MG['Linear_ramp'][1680]*0.658:.0f}; Fig. 5b plots +577 cm^2/g) EVEN THOUGH Zhou+26 ({ZHOU_FIGS2_MG['This_work'][1680]:.0f}) < PrismSPECT ({ZHOU_FIGS2_MG['PrismSPECT'][1680]:.0f})!")
    assert ZHOU_FIGS2_MG['This_work'][1680] < ZHOU_FIGS2_MG['PrismSPECT'][1680]
    assert ZHOU_FIGS2_MG['Linear_ramp'][1680] > 900.0


# ==============================================================================
# PART 3: DIRECT VECTOR-DATA AUDIT OF Z-MACHINE Cr, Fe, Ni (FIGS. 4c & 5a-c)
# ==============================================================================
def ion_L_opacity_fast(Z, A, n2s, n2p, energies, x, dx, r, sr):
    n_core = 2 + n2s + max(n2p - 1, 0)
    Z_tail = Z - n_core
    V = -Z / r
    for _ in range(28):
        E1s, P1s = solve_bound_schr(V, 0, 0, -0.6 * Z**2, -0.3 * Z**2, x, dx, r, sr, Z)
        E2s, P2s = solve_bound_schr(V, 0, 1, -0.22 * Z**2, -0.02 * Z**2, x, dx, r, sr, Z)
        E2p, P2p = solve_bound_schr(V, 1, 0, -0.22 * Z**2, -0.02 * Z**2, x, dx, r, sr, Z)
        rho = 2 * P1s**2 + n2s * P2s**2 + max(n2p - 1, 0) * P2p**2
        V = 0.5 * V + 0.5 * np.minimum(-Z / r + hartree_pot(rho, r, dx) - 0.72 * 1.5 * ((3 / np.pi) * rho / (4 * np.pi * r**2))**(1 / 3), -Z_tail / r)
    kaps = {}
    for hw in energies:
        sig = 0.0
        pref = (4.0 * np.pi**2 / 3.0) * ALPHA * A0_CM**2 * (hw / HA_EV)
        if hw / HA_EV + E2s > 0 and n2s > 0:
            Pc, ie = solve_cont_schr(V, 1, hw / HA_EV + E2s, x, dx, r, sr, Z)
            sig += n2s * pref * simpson(P2s[:ie + 1] * Pc * r[:ie + 1]**2, x=x[:ie + 1])**2
        if hw / HA_EV + E2p > 0 and n2p > 0:
            for lf, w in [(0, 1.0 / 3.0), (2, 2.0 / 3.0)]:
                Pc, ie = solve_cont_schr(V, lf, hw / HA_EV + E2p, x, dx, r, sr, Z)
                sig += n2p * w * pref * simpson(P2p[:ie + 1] * Pc * r[:ie + 1]**2, x=x[:ie + 1])**2
        kaps[hw] = sig * N_A / A
    return kaps


def exact_win_f(E, k, E1, E2, el):
    """Exact endpoint-interpolated trapezoidal integral of kappa(E) over [E1, E2] in units of f."""
    m = (E > E1) & (E < E2)
    Eg = np.concatenate(([E1], E[m], [E2]))
    kg = np.concatenate(([np.interp(E1, E, k)], k[m], [np.interp(E2, E, k)]))
    return float(np.trapezoid(kg, Eg) / K_PER_F[el])


def fit_slope(E, k, E1, E2):
    m = (E >= E1) & (E <= E2) & (k > 0)
    return float(-np.polyfit(np.log(E[m]), np.log(k[m]), 1)[0])


def run_part3(spec):
    print("\n" + "=" * 78)
    print("PART 3: DIRECT VECTOR-DATA AUDIT OF Z-MACHINE Cr, Fe, Ni (FIGS. 4c & 5a-c)")
    print("=" * 78)
    x, dx, r, sr = make_grid(N=1600, r_min=1e-5, r_max=20.0)

    E_sc, k_sc = spec['fig4c_SC']; E_scr, k_scr = spec['fig4c_SC_Scr']; E_cis, k_cis = spec['fig4c_CI_Scr']
    E_fe_ex, k_fe_ex = spec['Fe_Expt']; E_fe_zMg, k_fe_zMg = spec['Fe_Zhou_Mg']; E_fe_zNo, k_fe_zNo = spec['Fe_Zhou_noMg']
    E_fe_op, k_fe_op = spec['Fe_OP']

    e_pts = [1500, 1600, 1750]
    full_L = {el: ion_L_opacity_fast(Z, MASSES[el], 2, 6, e_pts, x, dx, r, sr)
              for el, Z in [('Cr', 24.0), ('Fe', 26.0), ('Ni', 28.0)]}

    # Verify Fig. 4c (total Fe plasma opacity, CI+Scr) matches Fig. 5b Fe_Zhou_noMg to <0.2% across 1400-1780 eV
    max_4c_5b_rel = max(abs(float(np.interp(ev, E_fe_zNo, k_fe_zNo)) / float(np.interp(ev, E_cis, k_cis)) - 1.0)
                        for ev in [1400, 1500, 1600, 1750, 1780])
    dMg_1680_5b = float(np.interp(1680, E_fe_zMg, k_fe_zMg) - np.interp(1680, E_fe_zNo, k_fe_zNo))
    assert max_4c_5b_rel < 0.002 and abs(dMg_1680_5b - 576.9) < 1.0
    print(f"[Audit 3A: Zhou+26 Fig. 4c Total-Fe-Plasma Screening Ratio (matches Fig. 5b noMg to {max_4c_5b_rel*100:.2f}%) & Decomposition (Mg Ramp Retained)]:")
    for ev in [1500, 1600, 1750, 1780]:
        v_sc = float(np.interp(ev, E_sc, k_sc)); v_scr = float(np.interp(ev, E_scr, k_scr)); v_cis = float(np.interp(ev, E_cis, k_cis))
        r_scr = v_scr / v_sc; r_ci = v_cis / v_scr
        if ev <= 1750:
            kex = float(np.interp(ev, E_fe_ex, k_fe_ex))
            kzM = float(np.interp(ev, E_fe_zMg, k_fe_zMg))
            kzN = float(np.interp(ev, E_fe_zNo, k_fe_zNo))
            dMg = kzM - kzN
            k_fe_noScr = kzN / r_scr
            k_tot_noScr = k_fe_noScr + dMg
            k_fe_cond_noCI = k_fe_noScr / r_ci
            k_tot_cond_noCI = k_fe_cond_noCI + dMg
            print(f"  E={ev} eV: (SC+Scr)/SC={r_scr:.4f} (CI/Scr={r_ci:.4f}) | Expt={kex:4.0f} | Zhou(+Mg)={kzM:4.0f} [Fe={kzN:4.0f} +Mg={dMg:3.0f}] | Fe/Scr={k_fe_noScr:4.0f} | Fe/Scr+Mg={k_tot_noScr:4.0f} ({k_tot_noScr/kex*100:.1f}%) | cond_noCI+Mg={k_tot_cond_noCI:4.0f} ({k_tot_cond_noCI/kex*100:.1f}%) | Full-L(8e)={full_L['Fe'][ev]:.0f}")
            if ev == 1750:
                assert r_scr > 1.15 and dMg > 750.0 and 0.68 < k_tot_noScr / kex < 0.70 and k_fe_noScr < full_L['Fe'][1750] and kex / full_L['Fe'][1750] > 1.80
        else:
            print(f"  E={ev} eV: (SC+Scr)/SC={r_scr:.4f} (CI/Scr={r_ci:.4f}) [200-520 eV above all Fe16+..Fe19+ edges!]")
            assert r_scr > 1.15

    print("\n[Audit 3B: Cross-Elemental Integrated Oscillator Strengths f_win (Endpoint-Exact)]:")
    for el, E1, E2, keys in [
        ('Cr', 900.0, 1750.0, ['Cr_OP', 'Cr_Zhou', 'Cr_Expt']),
        ('Fe', 980.0, 1650.0, ['Fe_OP', 'Fe_Zhou_noMg', 'Fe_Zhou_Mg', 'Fe_Expt']),
        ('Ni', 1150.0, 1760.0, ['Ni_OP', 'Ni_Zhou', 'Ni_Expt']),
    ]:
        vals = {k: exact_win_f(spec[k][0], spec[k][1], E1, E2, el) for k in keys}
        print(f"  {el} [{int(E1)}-{int(E2)} eV]: " + " | ".join(f"{k}={v:.3f}" for k, v in vals.items()))
        if el == 'Ni':
            over_ex = (vals['Ni_Zhou'] / vals['Ni_Expt'] - 1.0) * 100.0
            over_op = (vals['Ni_Zhou'] / vals['Ni_OP'] - 1.0) * 100.0
            ni1500_z = float(np.interp(1500, *spec['Ni_Zhou'])); ni1500_e = float(np.interp(1500, *spec['Ni_Expt']))
            print(f"    --> Zhou+26 OVERSHOOTS Nagayama+19 Ni f_win by +{over_ex:.1f}% (+{over_op:.1f}% vs OP); @1500 eV: {ni1500_z:.0f} vs {ni1500_e:.0f} (+{(ni1500_z/ni1500_e-1)*100:.1f}%)!")
            assert over_ex > 35.0
        if el == 'Fe':
            assert (vals['Fe_Expt'] / vals['Fe_OP'] - 1.0) > 0.35

    p_cr_ex = fit_slope(*spec['Cr_Expt'], 1480, 1750); p_cr_op = fit_slope(*spec['Cr_OP'], 1480, 1750)
    p_fe_ex = fit_slope(*spec['Fe_Expt'], 1480, 1750); p_fe_op = fit_slope(*spec['Fe_OP'], 1480, 1650)
    p_fe_fl = float(-np.polyfit(np.log(e_pts), np.log([full_L['Fe'][e] for e in e_pts]), 1)[0])
    print(f"\n[Audit 3C: High-Energy Slopes p in E^-p]: Cr Expt={p_cr_ex:.2f} vs OP={p_cr_op:.2f} | Fe Expt={p_fe_ex:.2f} vs OP={p_fe_op:.2f}, Full-L={p_fe_fl:.2f}")
    assert p_fe_ex < 1.0 and p_fe_fl > 2.4

    Sigma_Fe = 0.926e18 * MASSES['Fe'] / N_A
    Sigma_Cr = 3.0e18 * MASSES['Cr'] / N_A
    k_fe_op_1650 = float(np.interp(1650, E_fe_op, k_fe_op))
    print(f"[Audit 3D: Optical-Depth Residuals Delta_tau = Sigma*(Expt-OP), Sigma_Fe={Sigma_Fe:.3e}, Sigma_Cr={Sigma_Cr:.3e} g/cm^2]:")
    for ev in [1500, 1600, 1750]:
        kf_ex = float(np.interp(ev, E_fe_ex, k_fe_ex))
        kf_op = float(np.interp(ev, E_fe_op, k_fe_op)) if ev <= 1650 else k_fe_op_1650 * (1650.0 / ev)**p_fe_op
        kc_ex = float(np.interp(ev, *spec['Cr_Expt'])); kc_op = float(np.interp(ev, *spec['Cr_OP']))
        dt_fe = Sigma_Fe * (kf_ex - kf_op); dt_cr = Sigma_Cr * (kc_ex - kc_op)
        print(f"  E={ev} eV: dk_Fe=+{kf_ex-kf_op:5.0f} (dtau_Fe={dt_fe:.4f}) | dk_Cr=+{kc_ex-kc_op:4.0f} (dtau_Cr={dt_cr:.4f}) | ratio dtau_Fe/Cr={dt_fe/dt_cr:.2f}x")
    return p_fe_op


# ==============================================================================
# PART 4: PAULI-CORRECTED TRK BUDGETS & MULTI-BENCHMARK SOLAR-BCZ BOUNDS
# ==============================================================================
def W_R(u):
    u = np.asarray(u, dtype=float)
    eu = np.exp(-u); denom = np.expm1(-u)**2
    return np.where(u > 1e-4, (15.0 / (4.0 * np.pi**4)) * (u**4) * eu / np.maximum(denom, 1e-300),
                    (15.0 / (4.0 * np.pi**4)) * (u**2))


def rosseland_mean(u, kappa):
    w = W_R(u)
    return 1.0 / (simpson(w / kappa, x=u) / simpson(w, x=u))


def compute_pauli_dirac():
    Z = 26.0
    x, dx, r, sr = make_grid(N=1600, r_min=1e-5, r_max=16.0)
    E1s_d, _, _ = solve_dirac_bound(-Z / r, -1, 0, -400.0, -300.0, x, dx, r, Z)
    E1s_ex = (C_AU**2 * (np.sqrt(1.0 - (Z / C_AU)**2) - 1.0)) * HA_EV
    print(f"[Dirac Benchmark] H-like Z=26 1s1/2: E={E1s_d*HA_EV:.4f} eV (exact {E1s_ex:.4f} eV, err={abs(E1s_d*HA_EV-E1s_ex):.2e} eV)")
    assert abs(E1s_d * HA_EV - E1s_ex) < 0.25

    pt = {}
    print("[Relativistic Dirac & NR Pauli-Blocking 1s->2p Across Fe16+..Fe20+]:")
    for chg, n2s, n2p in [(16, 2, 6), (17, 2, 5), (18, 2, 4), (19, 2, 3), (20, 2, 2)]:
        V = -Z / r
        for _ in range(28):
            E1s, P1s = solve_bound_schr(V, 0, 0, -400, -250, x, dx, r, sr, Z)
            E2s, P2s = solve_bound_schr(V, 0, 1, -100, -30, x, dx, r, sr, Z)
            E2p, P2p = solve_bound_schr(V, 1, 0, -100, -30, x, dx, r, sr, Z)
            rho = 2 * P1s**2 + n2s * P2s**2 + n2p * P2p**2
            V = 0.5 * V + 0.5 * np.minimum(-Z / r + hartree_pot(rho, r, dx) - 0.72 * 1.5 * ((3 / np.pi) * rho / (4 * np.pi * r**2))**(1 / 3), -(chg + 1.0) / r)
        E3p, P3p = solve_bound_schr(V, 1, 1, -45, -8, x, dx, r, sr, Z)
        f12_nr = (2.0 / 3.0) * (E2p - E1s) * simpson(P1s * P2p * r**2, x=x)**2
        f13_nr = (2.0 / 3.0) * (E3p - E1s) * simpson(P1s * P3p * r**2, x=x)**2
        E1r, P1r, Q1r = solve_dirac_bound(V, -1, 0, -400, -250, x, dx, r, Z)
        E21r, P21r, Q21r = solve_dirac_bound(V, +1, 0, -100, -30, x, dx, r, Z)
        E23r, P23r, Q23r = solve_dirac_bound(V, -2, 0, -100, -30, x, dx, r, Z)
        M1 = simpson((P1r * P21r + Q1r * Q21r) * r**2, x=x)
        M3 = simpson((P1r * P23r + Q1r * Q23r) * r**2, x=x)
        f12_d = (2.0 / 3.0) * ((1.0 / 3.0) * (E21r - E1r) * M1**2 + (2.0 / 3.0) * (E23r - E1r) * M3**2)
        pt[chg] = {'f12_nr': f12_nr, 'f12_d': f12_d, 'f13_nr': f13_nr, 'per_2p_d': f12_d / 3.0, 'pauli_2p_d': (n2p / 3.0) * f12_d}
        print(f"  Fe{chg}+ (2p^{n2p}): f12(NR)={f12_nr:.5f}, f12(Dirac)={f12_d:.5f} | |f(2p->1s)|_D={f12_d/3:.5f} | Pauli_2p(D)=+{(n2p/3)*f12_d:.4f}")
    return pt


def water_filling_box(u, k0, X_Fe, S_budget, k_max=None):
    w = W_R(u); s = -np.expm1(-u); sq = np.sqrt(w * s)
    def eval_C(C):
        kf = np.maximum(0.0, (C * sq - k0) / (X_Fe * s))
        return np.minimum(kf, k_max) if k_max is not None else kf
    C_hi = 1.0
    while simpson(eval_C(C_hi), x=u) < S_budget: C_hi *= 2.0
    C_star = brentq(lambda C: simpson(eval_C(C), x=u) - S_budget, 0.0, C_hi, xtol=1e-12, rtol=1e-12)
    kf = eval_C(C_star)
    return rosseland_mean(u, k0 + X_Fe * s * kf), kf, C_star


def solve_joint_bcz_nif_kkt(u, k0, k_fe_bg, X_Fe, S_budget, k_max, kR_fe_min):
    w = W_R(u); s = -np.expm1(-u); w_norm = simpson(w, x=u)
    kR0, kf0, _ = water_filling_box(u, k0, X_Fe, S_budget, k_max)
    kRfe0 = rosseland_mean(u, k_fe_bg + s * kf0)
    if kRfe0 >= kR_fe_min:
        return kR0, kRfe0, kf0, 0.0, 0.0

    def solve_kf(lam, mu):
        F0 = w * s * (X_Fe / k0**2 + mu / k_fe_bg**2)
        act = F0 > lam
        kf = np.zeros_like(u)
        if not np.any(act): return kf
        k_hi = np.maximum((np.sqrt(2.0 * w[act] * X_Fe * s[act] / lam) - k0[act]) / (X_Fe * s[act]),
                          (np.sqrt(2.0 * mu * w[act] * s[act] / lam) - k_fe_bg[act]) / s[act])
        k_hi = np.maximum(k_hi, 1e-6)
        if k_max is not None: k_hi = np.minimum(k_hi, k_max[act])
        lo = np.zeros_like(k_hi); hi = k_hi.copy()
        wa, sa, k0a, kbga = w[act], s[act], k0[act], k_fe_bg[act]
        for _ in range(42):
            mid = 0.5 * (lo + hi)
            Fmid = wa * sa * (X_Fe / (k0a + X_Fe * sa * mid)**2 + mu / (kbga + sa * mid)**2)
            lo = np.where(Fmid > lam, mid, lo); hi = np.where(Fmid > lam, hi, mid)
        kf[act] = 0.5 * (lo + hi)
        return kf

    def solve_mu(mu):
        lo_l, hi_l = -40.0, 20.0
        while simpson(solve_kf(np.exp(lo_l), mu), x=u) < S_budget: lo_l -= 10.0
        while simpson(solve_kf(np.exp(hi_l), mu), x=u) > S_budget: hi_l += 10.0
        ll = brentq(lambda z: simpson(solve_kf(np.exp(z), mu), x=u) - S_budget, lo_l, hi_l, xtol=1e-9)
        lam = np.exp(ll); kf = solve_kf(lam, mu)
        return rosseland_mean(u, k0 + X_Fe * s * kf), rosseland_mean(u, k_fe_bg + s * kf), kf, lam

    mu_hi = 1.0
    while solve_mu(mu_hi)[1] < kR_fe_min and mu_hi < 1e12: mu_hi *= 4.0
    mu_star = brentq(lambda m: solve_mu(m)[1] - kR_fe_min, 0.0, mu_hi, xtol=1e-8, rtol=1e-6)
    kR_bcz, kR_fe, kf, lam_star = solve_mu(mu_star)
    primal = simpson(w / (k0 + X_Fe * s * kf), x=u)
    dual = primal + lam_star * (simpson(kf, x=u) - S_budget) + mu_star * (simpson(w / (k_fe_bg + s * kf), x=u) - w_norm / kR_fe_min)
    pd_gap = abs(primal - dual) / primal
    # Independently assert pointwise KKT interior stationarity & complementary slackness
    F_chk = w * s * (X_Fe / (k0 + X_Fe * s * kf)**2 + mu_star / (k_fe_bg + s * kf)**2)
    interior = (kf > 1e-6) & ((kf < k_max * (1.0 - 1e-6)) if k_max is not None else True)
    assert np.any(interior) and float(np.max(np.abs(F_chk[interior] - lam_star) / lam_star)) < 1e-9
    at_zero = kf <= 1e-12
    if np.any(at_zero): assert float(np.max((F_chk[at_zero] - lam_star) / lam_star)) < 1e-9
    if k_max is not None:
        at_max = kf >= k_max * (1.0 - 1e-9)
        if np.any(at_max): assert float(np.max((lam_star - F_chk[at_max]) / lam_star)) < 1e-9
    return kR_bcz, kR_fe, kf, mu_star, pd_gap


def build_bcz_mixture(u, T_eV, rho, abund, k_target, fe_share_goal, spec, p_fe_op, S_base_f=7.473):
    E_eV = u * T_eV; s_u = -np.expm1(-u)
    S_pf = K_PER_F['Fe'] / T_eV
    if abund == 'AGSS09':
        X_H, Y_He, X_Fe = 0.736, 0.251, 1.30e-3
        metals = {'C':(6,12.011,2.38e-3,490.0), 'N':(7,14.007,6.97e-4,667.0), 'O':(8,15.999,5.77e-3,871.4),
                  'Ne':(10,20.180,1.26e-3,1362.2), 'Mg':(12,24.305,7.12e-4,1962.7), 'Si':(14,28.085,6.69e-4,2673.0), 'S':(16,32.06,3.11e-4,3494.0)}
    else:
        X_H, Y_He, X_Fe = 0.736, 0.250, 1.32e-3
        metals = {'C':(6,12.011,2.52e-3,490.0), 'N':(7,14.007,7.18e-4,667.0), 'O':(8,15.999,5.95e-3,871.4),
                  'Ne':(10,20.180,1.68e-3,1362.2), 'Mg':(12,24.305,6.72e-4,1962.7), 'Si':(14,28.085,6.90e-4,2673.0), 'S':(16,32.06,3.15e-4,3494.0)}
    ne = rho * N_A * (X_H + 0.5 * Y_He + 0.5 * 0.014)
    T_K = T_eV * EV_ERG / KB_CGS; nu = E_eV * EV_ERG / H_CGS
    k_sc = SIGMA_T * ne / rho
    g_ff = np.minimum(2.5, 1.0 + 0.20 / np.maximum(u, 0.2))
    Z2A = X_H + Y_He * (4.0 / 4.0026) + sum(Xm * (Zm**2 / Am) for Zm, Am, Xm, _ in metals.values()) + X_Fe * (18.0**2 / MASSES['Fe'])
    k_ff = 3.692e8 * (T_K**(-0.5)) * Z2A * ne * N_A * (nu**(-3)) * g_ff * s_u
    lam_th = H_CGS / np.sqrt(2.0 * np.pi * M_E * T_eV * EV_ERG); saha_p = 2.0 / (ne * lam_th**3)
    k_met = np.zeros_like(u)
    for Zm, Am, Xm, I_H in metals.values():
        ipd = 0.055 * Zm**2 * (ne / 9.0e22)**(1.0 / 3.0) * 10.0
        I_He = I_H * ((Zm - 0.56) / Zm)**2
        rH = 2.0 * saha_p * np.exp(-(I_He - ipd) / T_eV); rB = 0.5 * saha_p * np.exp(-(I_H - ipd) / T_eV)
        wt = 1.0 + rH + rH * rB; f_He, f_H = 1.0 / wt, rH / wt
        k_bf = np.zeros_like(u)
        mH = E_eV >= (I_H - ipd); k_bf[mH] += f_H * (6.304e-18 / Zm**2) * ((I_H - ipd) / E_eV[mH])**2.85
        mHe = E_eV >= (I_He - ipd); k_bf[mHe] += f_He * (2 * 6.304e-18 / (Zm - 0.56)**2) * ((I_He - ipd) / E_eV[mHe])**2.85
        El = 0.75 * I_H; Eh = 0.76 * I_He; gam = 0.015 * El
        k_bb = (f_H * 0.416 * (gam / np.pi) / ((E_eV - El)**2 + gam**2) + f_He * 0.75 * (gam / np.pi) / ((E_eV - Eh)**2 + gam**2)) * C_F_CM2_EV
        k_met += Xm * (N_A / Am) * (k_bf + k_bb) * s_u
    k_ffsc = k_sc + k_ff

    E_op, k_op = spec['Fe_OP']
    k_op_1650 = float(np.interp(1650.0, E_op, k_op))
    kf_hi = np.zeros_like(u)
    m_op = (E_eV >= 980.0) & (E_eV <= 1650.0)
    kf_hi[m_op] = np.interp(E_eV[m_op], E_op, k_op) / s_u[m_op]
    m_gt = E_eV > 1650.0
    kf_hi[m_gt] = (k_op_1650 * (1650.0 / E_eV[m_gt])**p_fe_op) / s_u[m_gt]
    sub = E_eV < 980.0; Es = E_eV[sub]
    f_hi = simpson(kf_hi[~sub], x=u[~sub]) / S_pf
    f_lo = S_base_f - f_hi

    if fe_share_goal is not None:
        alpha_bg = brentq(lambda a: rosseland_mean(u, k_ffsc + a * k_met) - (1.0 - fe_share_goal) * k_target, 0.2, 5.0)
        k_bg = k_ffsc + alpha_bg * k_met
        def mk_sub(cm):
            lines = (45000*np.exp(-0.5*((Es-826)/6)**2) + 55000*np.exp(-0.5*((Es-870)/7)**2)
                     + 40000*np.exp(-0.5*((Es-918)/7)**2) + 18000*np.exp(-0.5*((Es-740)/7)**2) + 16000*np.exp(-0.5*((Es-785)/7)**2))
            m_bg = cm * (600*np.exp(-0.5*((Es-450)/150)**2) + 250*(300/np.maximum(Es,80))**2.2)
            t = lines + m_bg; t *= (f_lo / (simpson(t, x=u[sub]) / S_pf))
            kf = kf_hi.copy(); kf[sub] = t; return kf
        cm_s = brentq(lambda cm: rosseland_mean(u, k_bg + X_Fe * s_u * mk_sub(cm)) - k_target, 0.001, 50.0)
        kf_base = mk_sub(cm_s)
    else:
        uta = (18000*np.exp(-0.5*((Es-826)/18)**2) + 24000*np.exp(-0.5*((Es-870)/22)**2)
               + 16000*np.exp(-0.5*((Es-918)/22)**2) + 7000*np.exp(-0.5*((Es-740)/20)**2) + 6000*np.exp(-0.5*((Es-785)/20)**2)
               + 2200*np.exp(-0.5*((Es-450)/160)**2) + 850*(300/np.maximum(Es,80))**2.2)
        kf_base = kf_hi.copy(); kf_base[sub] = uta * (f_lo / (simpson(uta, x=u[sub]) / S_pf))
        alpha_bg = brentq(lambda a: rosseland_mean(u, k_ffsc + a * k_met + X_Fe * s_u * kf_base) - k_target, 0.2, 5.0)
        k_bg = k_ffsc + alpha_bg * k_met

    ne_fe = 0.17 * N_A * 18.0 / MASSES['Fe']
    k_fe_bg = SIGMA_T * 18.0 * N_A / MASSES['Fe'] + 3.692e8 * (T_K**(-0.5)) * (18.0**2 / MASSES['Fe']) * ne_fe * N_A * (nu**(-3)) * g_ff * s_u
    kR0 = rosseland_mean(u, k_bg + X_Fe * s_u * kf_base)
    fe_share = 1.0 - rosseland_mean(u, k_bg) / kR0
    kR_fe0 = rosseland_mean(u, k_fe_bg + s_u * kf_base)
    return k_bg, kf_base, k_fe_bg, X_Fe, S_pf, kR0, fe_share, kR_fe0, alpha_bg


def run_part4(spec, p_fe_op):
    print("\n" + "=" * 78)
    print("PART 4: PAULI-CORRECTED TRK BUDGETS & MULTI-BENCHMARK SOLAR-BCZ BOUNDS")
    print("=" * 78)
    pt = compute_pauli_dirac()
    f_per2p_avg = 0.5 * (pt[17]['per_2p_d'] + pt[18]['per_2p_d'])
    f_per3p = pt[17]['f13_nr'] / 3.0
    budgets = {
        'O_like_Fe18 (N=6.00)': (6.000, 6.000 + pt[18]['pauli_2p_d']),
        'Pain25_BCZ (N=7.00)':  (6.998, 6.998 + 4.328 * f_per2p_avg + 0.1468 * f_per3p),
        'Ref_10083 (N=7.50)':   (7.500, 7.500 + 5.000 * pt[17]['per_2p_d'] + 0.15 * f_per3p),
        'Ne_like_Fe16 (N=8.0)': (8.000, 8.000 + pt[16]['pauli_2p_d']),
    }
    print("\n[Relativistic Dirac Pauli-Corrected Fe L+M Budgets S_LM^up = N_LM + Delta_Pauli]:")
    for lbl, (su, sp) in budgets.items():
        print(f"  {lbl:22s}: {su:.3f} -> {sp:.3f} (Delta=+{sp-su:.3f}, +{(sp/su-1)*100:.2f}%)")
    assert 7.45 < budgets['Pain25_BCZ (N=7.00)'][1] < 7.50
    assert 8.02 < budgets['Ref_10083 (N=7.50)'][1] < 8.07
    assert 8.60 < budgets['Ne_like_Fe16 (N=8.0)'][1] < 8.66

    T_bcz, rho_bcz = 187.9, 0.187
    u = np.linspace(0.02, 42.0, 2400); E_eV = u * T_bcz; s_u = -np.expm1(-u)
    w = W_R(u)
    I_BD = simpson(np.sqrt(w), x=u)**2
    I_BD_s = simpson(np.sqrt(w / s_u), x=u)**2
    kR_bd, _, _ = water_filling_box(u, np.full_like(u, 1e-12), 1.0, 100.0)
    bd_err = abs(kR_bd / (100.0 / I_BD_s) - 1.0)
    print(f"\n[Benchmark] int W_R du={simpson(w, x=u):.8f} | BD03={I_BD:.8f} | Water-filling BD-stim err={bd_err:.2e}")
    assert bd_err < 1e-6

    k_cold_fe = np.where(E_eV >= 1400.0, 3450.0 * (1500.0 / np.maximum(E_eV, 1400.0))**2.55, 1e12)
    E_fe_ex, k_fe_ex = spec['Fe_Expt']; E_fe_zN, k_fe_zN = spec['Fe_Zhou_noMg']
    in_b = (E_eV >= 980.0) & (E_eV <= 1765.0); sub_b = E_eV < 980.0

    for calib_name, fsh_goal in [('Krief+16/Buldgen+25 Calibrated 24.9% Fe-Share', 0.249),
                                 ('Broader-UTA Sensitivity (~31.9% Fe-Share, #10083 regime)', None)]:
        print(f"\n--- {calib_name} ---")
        for abund, k_targ, k_seis in [('AGSS09', 17.03, 18.26), ('AAG21', 17.13, 18.79)]:
            k_bg, kf_base, k_fe_bg, X_Fe, S_pf, kR0, fsh, kR_fe0, abg = build_bcz_mixture(
                u, T_bcz, rho_bcz, abund, k_targ, fsh_goal, spec, p_fe_op, budgets['Pain25_BCZ (N=7.00)'][1])
            print(f"  [{abund}: k_R={kR0:.3f}, Seismic={k_seis:.2f} (+{(k_seis/kR0-1)*100:.1f}%), Fe share={fsh*100:.2f}%, alpha_bg={abg:.3f}, kR_Fe0={kR_fe0:.1f}]")
            for lbl, (su, sp) in budgets.items():
                kRu, _, _ = water_filling_box(u, k_bg, X_Fe, su * S_pf)
                kRp, kfp, _ = water_filling_box(u, k_bg, X_Fe, sp * S_pf)
                kRfep = rosseland_mean(u, k_fe_bg + s_u * kfp)
                print(f"    Unconstr {lbl:22s}: Uncorr +{(kRu/kR0-1)*100:5.2f}% -> Pauli +{(kRp/kR0-1)*100:5.2f}% (NIF shift {(kRfep/kR_fe0-1)*100:+6.1f}%)")
                assert kRp > kRu
            for lbl in ['Pain25_BCZ (N=7.00)', 'Ref_10083 (N=7.50)']:
                S_bud = budgets[lbl][1] * S_pf
                kRc, _, _ = water_filling_box(u, k_bg, X_Fe, S_bud, k_max=k_cold_fe)
                kRj10, _, _, _, pd10 = solve_joint_bcz_nif_kkt(u, k_bg, k_fe_bg, X_Fe, S_bud, k_cold_fe, 0.90 * kR_fe0)
                kRj05, _, _, _, pd05 = solve_joint_bcz_nif_kkt(u, k_bg, k_fe_bg, X_Fe, S_bud, k_cold_fe, 0.95 * kR_fe0)
                print(f"    Joint    {lbl:22s}: +Cold=+{(kRc/kR0-1)*100:5.2f}% | +NIF(-10%)=+{(kRj10/kR0-1)*100:5.2f}% (PD={pd10:.2e}) | +NIF(-5%)=+{(kRj05/kR0-1)*100:5.2f}% (PD={pd05:.2e})")
                assert pd10 < 1e-8 and pd05 < 1e-8 and kRj05 <= kRj10 <= kRc

            kf_b15 = kf_base.copy(); kf_b15[in_b] = np.interp(E_eV[in_b], E_fe_ex, k_fe_ex) / s_u[in_b]
            f_ex = (simpson(kf_b15, x=u) - simpson(kf_base, x=u)) / S_pf
            f_sub = simpson(kf_base[sub_b], x=u[sub_b]) / S_pf
            kf_b15_t = kf_b15.copy(); kf_b15_t[sub_b] *= max(0.05, (f_sub - f_ex) / f_sub)
            kf_z = kf_base.copy(); kf_z[in_b] = np.interp(E_eV[in_b], E_fe_zN, k_fe_zN) / s_u[in_b]
            f_ez = (simpson(kf_z, x=u) - simpson(kf_base, x=u)) / S_pf
            kf_z_t = kf_z.copy(); kf_z_t[sub_b] *= max(0.05, (f_sub - f_ez) / f_sub)
            for snm, kfs in [('Bailey+15 uncomp', kf_b15), ('Bailey+15 Pauli-TRK', kf_b15_t),
                             ('Zhou+26 noMg uncomp', kf_z), ('Zhou+26 noMg Pauli-TRK', kf_z_t)]:
                d_bcz = (rosseland_mean(u, k_bg + X_Fe * s_u * kfs) / kR0 - 1.0) * 100.0
                d_nif = (rosseland_mean(u, k_fe_bg + s_u * kfs) / kR_fe0 - 1.0) * 100.0
                print(f"    DirectSub {snm:23s}: Solar-BCZ {d_bcz:+6.2f}% | Pure-Fe NIF {d_nif:+6.2f}%")
                if snm == 'Bailey+15 Pauli-TRK':
                    assert 2.5 < d_bcz < 4.0 and d_nif < -15.0
                if snm == 'Zhou+26 noMg Pauli-TRK':
                    assert d_bcz < 1.5

    print("\n[Frequency-Grid Convergence Check (AAG21, 24.9% Fe-share, Pain+25 Pauli-TRK)]:")
    gvals = []
    for Nu in [1200, 2400, 4800]:
        ug = np.linspace(0.02, 42.0, Nu)
        kbg, _, _, Xf, Spf, kR0g, _, _, _ = build_bcz_mixture(ug, T_bcz, rho_bcz, 'AAG21', 17.13, 0.249, spec, p_fe_op, budgets['Pain25_BCZ (N=7.00)'][1])
        kRg, _, _ = water_filling_box(ug, kbg, Xf, budgets['Pain25_BCZ (N=7.00)'][1] * Spf)
        dp = (kRg / kR0g - 1.0) * 100.0
        gvals.append(dp)
        print(f"  N_u={Nu:4d}: d_kR_max = +{dp:.4f}%")
    assert abs(gvals[2] - gvals[1]) < 0.05


def main():
    t0 = time.time()
    spec = load_embedded_spectra()
    run_part1()
    run_part2()
    p_fe_op = run_part3(spec)
    run_part4(spec, p_fe_op)
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL BENCHMARKS, CONVERGENCE CHECKS, AND QUANTITATIVE ASSERTIONS PASSED ({dt:.1f}s)")
    print("=" * 78)


if __name__ == '__main__':
    main()
