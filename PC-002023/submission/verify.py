#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-002023:
Absolute stability of cold bulk up-down quark matter (udQM) at zero pressure.

Dependencies: Python 3 stdlib, numpy, scipy only (zero network, zero external files).
Runtime target: < 30 seconds on a single CPU core.

Reproduces and asserts every numerical and analytical claim in SOLUTION.md across 4 pillars:
  Section 1: Complete Dec 2026 four-loop N3LO cold QCD for Nf=2 & Nf=3 (2612.26762, 2612.27161),
             exact convention map for c0(Nc, Nf), breakdown scales mu_0(X) at mu_B = 930.4 MeV,
             and reanalysis of published continuum physical-mass isospin-LQCD (2406.09273).
  Section 2: Mathematical refutation of Bai & Chen's (2502.20241 Sec. 2.2) NSVZ-LET bound
             B_G^con >= (beta_0^2 / 16) chi_t via exact discrete & BPS-saturating instanton-ensemble
             counterexamples and pure SU(3) Yang-Mills continuum lattice susceptibility (2007.06422).
  Section 3: Theorems 1 & 2 (neutrality-isospin upper bound & closed-form causal bounds on eps_Q,
             n_Q, and partial-restoration B_low) evaluated from (a) pure nonperturbative continuum
             LQCD_I (2406.09273, zero pQCD) and (b) complete N3LO + NLO 2SC (2403.18010) / NLO CFL
             & m_s (2504.03834) at mu_H = 2.6 and 3.0 GeV, plus partial-restoration map.
  Section 4: Conditional astrophysical quark-star bounds (GW170817 Lambda_1.4 <= 580/720,
             PSR J0740+6620 M_max >= 2.08 M_sun, exact critical sound speed (c_s^2)_crit,
             2-segment variational check with first-order phase transition, and GR redshift
             radius lower bound closing the ultra-dilute-mantle loophole).
"""
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import chi2 as chi2_dist

# ==============================================================================
# Physical constants & published inputs
# ==============================================================================
HBARC = 0.1973269804          # GeV fm
GEV4_TO_MEVFM3 = 1000.0 / (HBARC**3)
ZETA2 = math.pi**2 / 6.0
ZETA3 = 1.2020569031595942
LN2 = math.log(2.0)

MU_FE = 0.9304                # GeV, 56Fe energy per baryon (Holdom-Ren-Zhang / Bai-Chen)
N_SAT = 0.16                  # fm^-3, nuclear saturation density
G_MSUN_KM = 1.476625038       # km, G M_sun / c^2
MEVFM3_TO_KM2 = 1.602176634e32 * (6.67430e-11 / (2.99792458e8)**4) * 1e6

# Published continuum physical-mass isospin-LQCD pressure from Abbott et al.,
# PRL 134, 011903 (2025) [arXiv:2406.09273, ancillary publish_data.h5, Jan 2025 release]:
# Columns: (mu_I [GeV], mean p_I [MeV/fm^3], 95%-quantile p_I [MeV/fm^3], mean p_I/p_id, std p_I/p_id)
LQCD_PI_TABLE = [
    (0.621605,   275.8335,   304.5230, 4.483293, 0.275312),
    (0.802207,   530.7249,   593.6054, 3.109797, 0.214379),
    (1.002876,   945.2384,  1063.8329, 2.267572, 0.169662),
    (1.143344,  1344.0820,  1525.6567, 1.908651, 0.156076),
    (1.183478,  1477.6680,  1685.5881, 1.827868, 0.153724),
    (1.303880,  1938.3373,  2234.2638, 1.627378, 0.149148),
    (1.404214,  2399.3803,  2789.2736, 1.497528, 0.147248),
    (1.504548,  2941.2635,  3442.9614, 1.392895, 0.146392),
    (1.544682,  3183.0944,  3740.4842, 1.356757, 0.146235),
    (1.745351,  4637.2187,  5569.5286, 1.212650, 0.146188),
    (1.996187,  7144.3166,  8757.1969, 1.091854, 0.146284),
    (2.247023, 10651.8892, 13285.3895, 1.013924, 0.145798),
    (2.497860, 15477.0946, 19466.9699, 0.964776, 0.146583),
    (2.748696, 21982.9535, 27779.4905, 0.934520, 0.151279),
    (2.909231, 27230.0333, 34743.8515, 0.922454, 0.156951),
    (2.999532, 30633.4516, 39452.0115, 0.918314, 0.162744),
    (3.140000, 36586.7462, 47944.5766, 0.913302, 0.173750),
]

# Published 10-point equidistant mu_q = mu_I/2 >= 1.0 GeV subset of Abbott et al. (2406.09273)
# publish_data.h5 bootstrap ensemble (2000 samples): [c_s^2(10), p/p_id(10), eps/eps_id(10)]
MUQ_10 = np.array([1.003110, 1.063311, 1.128528, 1.188729, 1.253946,
                   1.314147, 1.379365, 1.439565, 1.504783, 1.570000])
YMEAN_30 = np.array([
    0.416698, 0.409589, 0.401309, 0.390124, 0.376960,
    0.367968, 0.360906, 0.356381, 0.351485, 0.480819,
    1.088041, 1.047119, 1.011482, 0.985528, 0.963194,
    0.946819, 0.933661, 0.924605, 0.917845, 0.913302,
    0.873585, 0.870512, 0.871340, 0.872466, 0.871188,
    0.868784, 0.868429, 0.863413, 0.847808, 0.874045,
])
COV30_TRIU = [
    6.791155e-04, 7.341312e-04, 7.854745e-04, 8.376901e-04, 8.970968e-04, 9.574003e-04,
    1.022511e-03, 1.093457e-03, 1.158887e-03, 1.545194e-03, 4.127945e-04, 2.778985e-04,
    1.146501e-04, -5.127164e-05, -2.464842e-04, -4.416583e-04, -6.665366e-04, -8.863334e-04,
    -1.136493e-03, -1.404031e-03, -2.682051e-04, -5.401822e-04, -8.344739e-04, -1.104392e-03,
    -1.397931e-03, -1.668399e-03, -1.955415e-03, -2.221515e-03, -2.512695e-03, -2.863109e-03,
    8.698304e-04, 1.000519e-03, 1.116965e-03, 1.251170e-03, 1.392988e-03, 1.556829e-03,
    1.727332e-03, 1.922688e-03, 2.717941e-03, 1.007685e-03, 8.638428e-04, 6.809031e-04,
    4.874228e-04, 2.536641e-04, 1.604326e-05, -2.614325e-04, -5.363669e-04, -8.474896e-04,
    -1.185643e-03, 2.258976e-04, -1.084415e-04, -5.046882e-04, -8.875998e-04, -1.316977e-03,
    -1.727933e-03, -2.182403e-03, -2.619133e-03, -3.113953e-03, -3.729079e-03, 1.236365e-03,
    1.445318e-03, 1.672024e-03, 1.906257e-03, 2.185967e-03, 2.477288e-03, 2.828895e-03,
    3.998624e-03, 1.702752e-03, 1.548889e-03, 1.346264e-03, 1.124342e-03, 8.485178e-04,
    5.627732e-04, 2.250098e-04, -1.134345e-04, -4.959268e-04, -9.160632e-04, 7.896799e-04,
    3.968958e-04, -1.019179e-04, -6.154185e-04, -1.210313e-03, -1.792074e-03, -2.445359e-03,
    -3.088002e-03, -3.826448e-03, -4.737640e-03, 1.768432e-03, 2.116841e-03, 2.451416e-03,
    2.849378e-03, 3.264860e-03, 3.772839e-03, 5.155355e-03, 2.507409e-03, 2.342097e-03,
    2.120061e-03, 1.872479e-03, 1.557677e-03, 1.224796e-03, 8.254031e-04, 4.210601e-04,
    -3.568900e-05, -5.405445e-04, 1.428364e-03, 9.773007e-04, 3.923758e-04, -2.374077e-04,
    -1.001845e-03, -1.768365e-03, -2.633849e-03, -3.490130e-03, -4.476194e-03, -5.674856e-03,
    2.638570e-03, 3.120993e-03, 3.662384e-03, 4.221293e-03, 4.915196e-03, 6.555703e-03,
    3.503146e-03, 3.324246e-03, 3.079289e-03, 2.803220e-03, 2.447106e-03, 2.062415e-03,
    1.591299e-03, 1.107906e-03, 5.607288e-04, -4.802694e-05, 2.227922e-03, 1.705892e-03,
    1.024115e-03, 2.763372e-04, -6.717230e-04, -1.666352e-03, -2.804195e-03, -3.927199e-03,
    -5.219795e-03, -6.781643e-03, 3.784707e-03, 4.509183e-03, 5.213394e-03, 6.081839e-03,
    8.151395e-03, 4.451048e-03, 4.260854e-03, 3.994081e-03, 3.690039e-03, 3.295098e-03,
    2.864419e-03, 2.327748e-03, 1.768157e-03, 1.129827e-03, 4.160123e-04, 3.032322e-03,
    2.439806e-03, 1.659956e-03, 8.019413e-04, -2.972151e-04, -1.489186e-03, -2.902034e-03,
    -4.305764e-03, -5.920196e-03, -7.813889e-03, 5.494637e-03, 6.422621e-03, 7.469342e-03,
    9.734219e-03, 5.561499e-03, 5.358875e-03, 5.066667e-03, 4.728651e-03, 4.285999e-03,
    3.801642e-03, 3.192830e-03, 2.547600e-03, 1.798230e-03, 9.524705e-04, 3.999289e-03,
    3.327678e-03, 2.434288e-03, 1.445549e-03, 1.807678e-04, -1.202339e-03, -2.893197e-03,
    -4.640273e-03, -6.676076e-03, -8.921513e-03, 7.647525e-03, 8.943621e-03, 1.112311e-02,
    6.767821e-03, 6.547255e-03, 6.222409e-03, 5.842821e-03, 5.342673e-03, 4.795066e-03,
    4.107166e-03, 3.374341e-03, 2.508934e-03, 1.514772e-03, 5.035920e-03, 4.273480e-03,
    3.249305e-03, 2.108111e-03, 6.488783e-04, -9.403878e-04, -2.886003e-03, -4.972634e-03,
    -7.515724e-03, -1.022625e-02, 1.240170e-02, 1.341031e-02, 8.096971e-03, 7.871457e-03,
    7.524477e-03, 7.109535e-03, 6.554129e-03, 5.941869e-03, 5.172628e-03, 4.351570e-03,
    3.399478e-03, 2.228170e-03, 6.128639e-03, 5.252105e-03, 4.036401e-03, 2.656950e-03,
    8.753032e-04, -1.066990e-03, -3.418970e-03, -5.901145e-03, -8.952468e-03, -1.316821e-02,
    6.936998e-02, 8.302965e-03, 7.924726e-03, 7.389171e-03, 6.778727e-03, 6.004624e-03,
    5.207600e-03, 4.259562e-03, 3.308426e-03, 2.419545e-03, 1.528793e-03, 5.212692e-03,
    3.866940e-03, 1.865266e-03, -3.595542e-04, -3.120340e-03, -6.032234e-03, -9.489089e-03,
    -1.260650e-02, -1.570733e-02, -2.076768e-02, 2.140625e-02, 2.131479e-02, 2.108834e-02,
    2.076418e-02, 2.027994e-02, 1.971632e-02, 1.896547e-02, 1.810612e-02, 1.705467e-02,
    1.584521e-02, 1.555954e-02, 1.458385e-02, 1.335764e-02, 1.202829e-02, 1.034175e-02,
    8.541739e-03, 6.331446e-03, 4.052780e-03, 1.317006e-03, -1.607931e-03, 2.132953e-02,
    2.122514e-02, 2.102143e-02, 2.067569e-02, 2.024770e-02, 1.965251e-02, 1.894061e-02,
    1.806549e-02, 1.703999e-02, 1.574985e-02, 1.489208e-02, 1.378586e-02, 1.256140e-02,
    1.098182e-02, 9.275879e-03, 7.159683e-03, 4.958077e-03, 2.307159e-03, -5.290307e-04,
    2.126598e-02, 2.120863e-02, 2.103399e-02, 2.077542e-02, 2.037694e-02, 1.985367e-02,
    1.920558e-02, 1.841936e-02, 1.585744e-02, 1.514899e-02, 1.420320e-02, 1.312495e-02,
    1.170071e-02, 1.013769e-02, 8.174381e-03, 6.107869e-03, 3.612832e-03, 9.510527e-04,
    2.130174e-02, 2.130554e-02, 2.122513e-02, 2.103529e-02, 2.071383e-02, 2.030979e-02,
    1.978235e-02, 1.586838e-02, 1.531659e-02, 1.454666e-02, 1.363473e-02, 1.239141e-02,
    1.099852e-02, 9.222899e-03, 7.327654e-03, 5.032785e-03, 2.601899e-03, 2.152430e-02,
    2.166019e-02, 2.172565e-02, 2.165294e-02, 2.155062e-02, 2.134482e-02, 1.578311e-02,
    1.541971e-02, 1.486736e-02, 1.416826e-02, 1.316415e-02, 1.199855e-02, 1.047791e-02,
    8.819824e-03, 6.803615e-03, 4.697801e-03, 2.201796e-02, 2.234659e-02, 2.253193e-02,
    2.274314e-02, 2.287275e-02, 1.561831e-02, 1.544548e-02, 1.511687e-02, 1.464102e-02,
    1.389540e-02, 1.298191e-02, 1.174578e-02, 1.035467e-02, 8.651478e-03, 6.909675e-03,
    2.299145e-02, 2.348907e-02, 2.407990e-02, 2.461732e-02, 1.533069e-02, 1.538208e-02,
    1.531985e-02, 1.511341e-02, 1.468618e-02, 1.409133e-02, 1.322389e-02, 1.217852e-02,
    1.088159e-02, 9.604029e-03, 2.430019e-02, 2.527085e-02, 2.621918e-02, 1.496133e-02,
    1.523705e-02, 1.544433e-02, 1.551343e-02, 1.541608e-02, 1.515682e-02, 1.468781e-02,
    1.402629e-02, 1.317851e-02, 1.240012e-02, 2.671687e-02, 2.817802e-02, 1.445130e-02,
    1.498387e-02, 1.549679e-02, 1.587671e-02, 1.615014e-02, 1.626886e-02, 1.625273e-02,
    1.604050e-02, 1.573684e-02, 1.551932e-02, 3.020413e-02, 1.382592e-02, 1.463641e-02,
    1.548534e-02, 1.621074e-02, 1.690020e-02, 1.744613e-02, 1.794650e-02, 1.825736e-02,
    1.860769e-02, 1.914315e-02, 1.567819e-02, 1.530490e-02, 1.469765e-02, 1.390777e-02,
    1.278965e-02, 1.147615e-02, 9.740547e-03, 7.901677e-03, 5.476286e-03, 3.102557e-03,
    1.521861e-02, 1.493804e-02, 1.446263e-02, 1.369807e-02, 1.272623e-02, 1.137994e-02,
    9.915786e-03, 7.903971e-03, 6.048398e-03, 1.508386e-02, 1.505424e-02, 1.481897e-02,
    1.438120e-02, 1.366646e-02, 1.282989e-02, 1.153662e-02, 1.061743e-02, 1.553192e-02,
    1.592704e-02, 1.614280e-02, 1.621289e-02, 1.616834e-02, 1.579506e-02, 1.607218e-02,
    1.716253e-02, 1.826816e-02, 1.941913e-02, 2.046792e-02, 2.137033e-02, 2.330568e-02,
    2.037297e-02, 2.275148e-02, 2.504301e-02, 2.739720e-02, 3.119562e-02, 2.671574e-02,
    3.061755e-02, 3.486524e-02, 4.101943e-02, 3.627823e-02, 4.261470e-02, 5.121105e-02,
    5.169173e-02, 6.325103e-02, 8.067165e-02,
]

# ==============================================================================
# Core perturbative QCD & pairing functions
# ==============================================================================
def get_n3lo_coeffs(Nf, Nc=3, phase_quenched=False):
    """Complete 4-loop N3LO pressure coefficients in Gorda et al. (2307.08734, 2612.27161) form,
    using exact 20-digit color-sector p_{0,0}^h and exact analytic p_{-1}^h from
    Abreu, Delto & Kurkela (2612.26762 Table I, Eq. (11), Eq. (19)).
    """
    dA = float(Nc**2 - 1)
    CA = float(Nc)
    CF = (Nc**2 - 1.0) / (2.0 * Nc)
    b0 = 11.0 * Nc / (6.0 * Nf) - 1.0 / 3.0
    b1 = 17.0 * Nc**2 / (12.0 * Nf**2) + 1.0 / (8.0 * Nc * Nf) - 13.0 * Nc / (24.0 * Nf)
    delta = -0.856383207  # Vuorinen (hep-ph/0305183)

    a11 = -0.75 * dA / Nc
    a21 = -0.375 * dA / Nc
    a22 = b0 * a11
    a23 = dA * ((11.0/6.0 - math.pi**2/8.0 - 1.25*LN2 + LN2**2 - (3.0/16.0)*delta)/Nc
                - 415.0/(192.0*Nf) - 51.0/(64.0*Nc**2*Nf))
    a31 = (11.0/32.0) * dA / Nf

    # Exact convention conversion from 2612.26762 Table I & Eq. (11) to Gorda c_0:
    p00_h = (Nf*CA**2 * (-18.262159116331128578)
             + Nf*CA*CF * (15.202644555174946069)
             + Nf*CF**2 * (-5.5428296865966600150)
             + Nf**2*CA * (-4.5097441154776067583)
             + Nf**2*CF * (6.1540694284057909966)
             + Nf**3    * (0.22772676004252931134))
    pm1_h_over_Nf2_X1 = ((23.0/6.0*ZETA2 - 163.0/36.0)*CA
                         + (11.0 - 5.0*ZETA2)*CF
                         + (7.0/24.0*ZETA2 - 5.0/12.0)*Nf)
    pm2_h_over_Nf2 = (11.0/6.0) * CA
    c0 = (p00_h / Nf**2
          - (2.0 + 2.0*LN2) * pm1_h_over_Nf2_X1
          + (2.0*LN2**2 + 4.0*LN2 + 1.0 + 0.75*ZETA2) * pm2_h_over_Nf2)

    # Exact analytic shift in p^h_{-1}[CA] (2.7 sigma vs Gorda 2307.08734 numerical extraction)
    pm1_h_Gorda_CA_exact = (23.0/6.0*ZETA2 - 163.0/36.0) - (2.0 + 2.0*LN2)*(11.0/6.0)
    delta_ps = (-(-0.306569) - pm1_h_Gorda_CA_exact) - 4.73535
    a32 = dA * (0.023665/Nc - (2.4396 + 0.75*delta_ps)/Nf - 0.52037/(Nc**2*Nf))
    a33 = 2.0 * b0 * a21
    a34 = b0**2 * a11
    a35 = b0 * a21 + 2.0 * b0 * a23 + b1 * a11
    a36 = dA * (0.10091/Nc + (1.7864 - 0.75*delta_ps*LN2)/Nf + 0.34245/(Nc**2*Nf) + 0.75*c0/(Nc*Nf))

    pq_shift = 0.0
    if phase_quenched:
        # 2612.26762 Eq. (19) exact analytic 4-loop phase-quenched difference:
        dF2 = dA * (8.0*CF - 3.0*CA) / 16.0
        pq_br = (-1.0 + (25.0/3.0)*ZETA2 + (45.0/4.0)*ZETA3 - (14.0/3.0)*LN2
                 - (44.0/3.0)*LN2**2 + (16.0/3.0)*LN2**3 - 12.0*ZETA2*LN2)
        pq_shift = (Nf * dF2 / Nc) * pq_br
        a36 += pq_shift / (Nf**2)

    return dict(Nf=Nf, Nc=Nc, a11=a11, a21=a21, a22=a22, a23=a23,
                a31=a31, a32=a32, a33=a33, a34=a34, a35=a35, a36=a36,
                c0=c0, pm1_h_Gorda_CA=pm1_h_Gorda_CA_exact, pq_shift=pq_shift)

def make_alpha_fn(Nf_run=3, scheme="3loop_pdg", Lambda=0.378, alpha_ref=0.2994, mu_ref=2.0):
    """MSbar running coupling: 2-loop Bai-Chen (2410.19678) or 2/3-loop PDG RG integration."""
    if scheme == "2loop_bc":
        b0 = (33.0 - 2.0*Nf_run) / 3.0
        beta1 = 102.0 - (38.0/3.0)*Nf_run
        def fn(muR):
            scalar = np.ndim(muR) == 0
            arr = np.atleast_1d(np.asarray(muR, dtype=float))
            out = np.full_like(arr, np.nan)
            m = arr > Lambda * 1.05
            if np.any(m):
                L = np.log((arr[m] / Lambda)**2)
                out[m] = (4.0*np.pi/(b0*L)) * (1.0 - (beta1/b0**2)*np.log(L)/L)
            return float(out[0]) if scalar else out
        return fn
    else:
        order = 3 if "3loop" in scheme else 2
        b0 = (11.0 - 2.0*Nf_run/3.0) / 4.0
        b1 = (102.0 - 38.0*Nf_run/3.0) / 16.0
        b2 = (2857.0/2.0 - 5033.0*Nf_run/18.0 + 325.0*Nf_run**2/54.0) / 64.0
        def rhs(t, y):
            a = y[0]
            return [-(b0*a**2 + b1*a**3 + (b2*a**4 if order >= 3 else 0.0))]
        ev_blow = lambda t, y: y[0] - 2.0
        ev_blow.terminal = True
        t0 = math.log(mu_ref**2)
        a0 = alpha_ref / math.pi
        sol_up = solve_ivp(rhs, [t0, math.log(30.0**2)], [a0], rtol=1e-12, atol=1e-14, dense_output=True)
        sol_dn = solve_ivp(rhs, [t0, math.log(0.30**2)], [a0], events=ev_blow, rtol=1e-12, atol=1e-14, dense_output=True)
        t_min_valid = float(sol_dn.t[-1]) + 1e-4
        def fn(muR):
            scalar = np.ndim(muR) == 0
            arr = np.atleast_1d(np.asarray(muR, dtype=float))
            t = np.log(arr**2)
            out = np.full_like(t, np.nan)
            m_up = t >= t0
            m_dn = (t < t0) & (t >= t_min_valid)
            if np.any(m_up): out[m_up] = sol_up.sol(t[m_up])[0] * math.pi
            if np.any(m_dn): out[m_dn] = sol_dn.sol(t[m_dn])[0] * math.pi
            return float(out[0]) if scalar else out
        return fn

def p_pqcd_ratio(mu, X, coeffs, alpha_fn, order=3):
    """Normalized pressure p / p_free at common quark chemical potential mu."""
    Nf = coeffs["Nf"]
    als = alpha_fn(2.0 * X * mu)
    a = als / np.pi
    L = np.log(X)
    ln_Na = np.log(Nf * a)
    r = 1.0 + a * coeffs["a11"]
    if order >= 2:
        r = r + Nf * a**2 * (coeffs["a21"]*ln_Na + coeffs["a22"]*L + coeffs["a23"])
    if order >= 3:
        r = r + Nf**2 * a**3 * (coeffs["a31"]*ln_Na**2 + coeffs["a32"]*ln_Na
                                + coeffs["a33"]*ln_Na*L + coeffs["a34"]*L**2
                                + coeffs["a35"]*L + coeffs["a36"])
    return r

def p_pqcd_sym(mu, X, coeffs, alpha_fn, order=3):
    pfree = coeffs["Nc"] * coeffs["Nf"] * mu**4 / (12.0 * np.pi**2)
    return pfree * p_pqcd_ratio(mu, X, coeffs, alpha_fn, order=order)

def nB_fixed_muR(mu_B, X, coeffs, alpha_fn, order=3):
    """Fixed-mu_R baryon number density n_B = (1/3) (dp/dmu)|_{mu_R fixed} [GeV^3]."""
    mu = mu_B / 3.0
    als = alpha_fn(2.0 * X * mu)
    if np.isnan(als):
        return -1e9
    Nf = coeffs["Nf"]
    a = als / math.pi
    L = math.log(X)
    ln_Na = math.log(Nf * a)
    R = 1.0 + coeffs["a11"] * a
    dR_dL = 0.0
    if order >= 2:
        R += Nf * a**2 * (coeffs["a21"]*ln_Na + coeffs["a22"]*L + coeffs["a23"])
        dR_dL += Nf * a**2 * coeffs["a22"]
    if order >= 3:
        R += Nf**2 * a**3 * (coeffs["a31"]*ln_Na**2 + coeffs["a32"]*ln_Na
                             + coeffs["a33"]*ln_Na*L + coeffs["a34"]*L**2
                             + coeffs["a35"]*L + coeffs["a36"])
        dR_dL += Nf**2 * a**3 * (coeffs["a33"]*ln_Na + 2.0*coeffs["a34"]*L + coeffs["a35"])
    return (Nf * 3.0 / (12.0 * math.pi**2)) * (mu**3) * (4.0 * R - dR_dL) / 3.0

def p_cs_isospin(mu, X, alpha_fn):
    """Fujimoto (2312.11443) / Bai-Chen (2410.19678 Eqs. C.1-C.2) NLO color-singlet isospin BCS pressure."""
    als = alpha_fn(2.0 * X * mu)
    cR = 4.0 / 3.0; d = 6.0; Nf = 2.0
    a = als / np.pi
    ln_d = (-math.sqrt(3.0)*math.pi/(2.0*math.sqrt(cR)) * a**(-0.5)
            - 2.5*np.log(Nf*a) + math.log(2.0**6.5 / math.pi)
            - (math.pi**2 + 4.0)/(12.0*cR))
    Delta = mu * np.exp(ln_d)
    pcs = d * (mu**2 / (4.0*math.pi**2)) * Delta**2 * (1.0 + (2.0*math.pi/(3.0**1.5*math.sqrt(cR)))*np.sqrt(a))
    return pcs, Delta

# ==============================================================================
# TOV + Tidal Love Number Solvers (Section 4)
# ==============================================================================
def solve_linear_unit(x_c, cs2, nsteps=300):
    """Dimensionless TOV + tidal Love number for linear self-bound EoS p = cs2*(eps - 1)."""
    pc = cs2 * (x_c - 1.0)
    r0 = 1e-4
    cp = (2.0/3.0) * math.pi * (x_c + pc) * (x_c + 3.0*pc)
    u0 = r0 * math.sqrt(cp)
    m0 = (4.0/3.0) * math.pi * x_c * r0**3
    y0 = 2.0
    us = math.sqrt(pc)
    h = (us - u0) / nsteps
    inv = 1.0 / cs2
    fp = 4.0 * math.pi
    r, m, y = r0, m0, y0
    for k in range(nsteps):
        u = u0 + k * h
        def deriv(uu, rr, mm, yy):
            pp = pc - uu * uu
            eps = 1.0 + pp * inv
            r2 = rr * rr; r3 = r2 * rr
            fac = rr * (rr - 2.0 * mm)
            dr = 2.0 * uu * fac / ((eps + pp) * (mm + fp * r3 * pp))
            dm = fp * r2 * eps * dr
            e2l = rr / (rr - 2.0 * mm)
            F = e2l * (1.0 - fp * r2 * (eps - pp))
            dnu = 2.0 * (mm + fp * r3 * pp) / fac
            Q = fp * e2l * (5.0*eps + 9.0*pp + (eps + pp)*inv) - 6.0*e2l/r2 - dnu*dnu
            dy = -(yy*yy + yy*F + r2*Q) / rr * dr
            return dr, dm, dy
        k1 = deriv(u, r, m, y)
        k2 = deriv(u + 0.5*h, r + 0.5*h*k1[0], m + 0.5*h*k1[1], y + 0.5*h*k1[2])
        k3 = deriv(u + 0.5*h, r + 0.5*h*k2[0], m + 0.5*h*k2[1], y + 0.5*h*k2[2])
        k4 = deriv(u + h,     r + h*k3[0],     m + h*k3[1],     y + h*k3[2])
        r += (h/6.0)*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0])
        m += (h/6.0)*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1])
        y += (h/6.0)*(k1[2] + 2*k2[2] + 2*k3[2] + k4[2])
    yR = y - fp * r**3 / m
    C = m / r
    num = (8.0/5.0)*C**5*(1.0-2.0*C)**2*(2.0+2.0*C*(yR-1.0)-yR)
    den = (2.0*C*(6.0-3.0*yR+3.0*C*(5.0*yR-8.0))
           + 4.0*C**3*(13.0-11.0*yR+C*(3.0*yR-2.0)+2.0*C**2*(1.0+yR))
           + 3.0*(1.0-2.0*C)**2*(2.0-yR+2.0*C*(yR-1.0))*math.log(1.0-2.0*C))
    k2 = num / den
    Lam = (2.0/3.0) * k2 / (C**5)
    return m, r, Lam

def solve_tov_tidal_2seg(eps_c, eps_Q, cs1_sq, p_t, d_eps, cs2_sq, nsteps=160):
    """TOV + tidal Love number for 2-segment self-bound EoS with first-order jump d_eps at p_t."""
    eQ = eps_Q * MEVFM3_TO_KM2; pt = p_t * MEVFM3_TO_KM2
    de = d_eps * MEVFM3_TO_KM2; ec = eps_c * MEVFM3_TO_KM2
    e_tm = eQ + pt / cs1_sq; e_tp = e_tm + de
    if ec <= eQ:
        return 0.0, 0.0, 1e9
    if ec <= e_tm:
        pc = cs1_sq * (ec - eQ); in_core = False
    elif ec < e_tp:
        return 0.0, 0.0, 1e9
    else:
        pc = pt + cs2_sq * (ec - e_tp); in_core = True

    def integrate_seg(u0, u1, r, m, y, eb, pb, cs2, N):
        h = (u1 - u0) / N; inv = 1.0 / cs2; fp = 4.0 * math.pi
        for k in range(N):
            u = u0 + k * h
            def d(uu, rr, mm, yy):
                pp = pc - uu*uu; eps = eb + (pp - pb)*inv; r2 = rr*rr; r3 = r2*rr
                fac = rr*(rr - 2.0*mm)
                dr = 2.0*uu*fac / ((eps+pp)*(mm + fp*r3*pp))
                dm = fp*r2*eps*dr; e2l = rr/(rr - 2.0*mm)
                F = e2l*(1.0 - fp*r2*(eps - pp)); dnu = 2.0*(mm + fp*r3*pp)/fac
                Q = fp*e2l*(5.0*eps + 9.0*pp + (eps+pp)*inv) - 6.0*e2l/r2 - dnu*dnu
                dy = -(yy*yy + yy*F + r2*Q)/rr * dr
                return dr, dm, dy
            k1 = d(u, r, m, y)
            k2 = d(u+0.5*h, r+0.5*h*k1[0], m+0.5*h*k1[1], y+0.5*h*k1[2])
            k3 = d(u+0.5*h, r+0.5*h*k2[0], m+0.5*h*k2[1], y+0.5*h*k2[2])
            k4 = d(u+h, r+h*k3[0], m+h*k3[1], y+h*k3[2])
            r += (h/6.0)*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
            m += (h/6.0)*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
            y += (h/6.0)*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        return r, m, y

    cp = (2.0/3.0)*math.pi*(ec+pc)*(ec+3.0*pc)
    r0 = 1e-4; u0 = r0*math.sqrt(cp); m0 = (4.0/3.0)*math.pi*ec*r0**3; y0 = 2.0
    us = math.sqrt(pc)
    if in_core and de > 0 and pt > 0:
        ut = math.sqrt(pc - pt)
        N1 = max(30, int(nsteps*(ut/us))); N2 = max(30, nsteps - N1)
        rt, mt, ytm = integrate_seg(u0, ut, r0, m0, y0, e_tp, pt, cs2_sq, N1)
        ytp = ytm - 4.0*math.pi*rt**3*de / (mt + 4.0*math.pi*rt**3*pt)
        R, M_km, yi = integrate_seg(ut, us, rt, mt, ytp, eQ, 0.0, cs1_sq, N2)
    else:
        R, M_km, yi = integrate_seg(u0, us, r0, m0, y0, eQ, 0.0, cs1_sq, nsteps)
    yR = yi - 4.0*math.pi*R**3*eQ / M_km
    C = M_km / R
    if C >= 0.49 or C <= 0:
        return 0.0, 0.0, 1e9
    num = (8.0/5.0)*C**5*(1.0-2.0*C)**2*(2.0+2.0*C*(yR-1.0)-yR)
    den = (2.0*C*(6.0-3.0*yR+3.0*C*(5.0*yR-8.0))
           + 4.0*C**3*(13.0-11.0*yR+C*(3.0*yR-2.0)+2.0*C**2*(1.0+yR))
           + 3.0*(1.0-2.0*C)**2*(2.0-yR+2.0*C*(yR-1.0))*math.log(1.0-2.0*C))
    k2 = num / den
    Lam = (2.0/3.0)*k2 / (C**5)
    return M_km / G_MSUN_KM, R, Lam

# ==============================================================================
# Main verification suite
# ==============================================================================
def main():
    t_start = time.time()
    alpha_bc3 = make_alpha_fn(3, "2loop_bc", Lambda=0.378)
    alpha_pdg3 = make_alpha_fn(3, "3loop_pdg", alpha_ref=0.2994)
    alpha_pdg2 = make_alpha_fn(3, "2loop_pdg", alpha_ref=0.2994)

    # --------------------------------------------------------------------------
    # SECTION 1: Complete 4-loop N3LO coefficients, breakdown scales, LQCD_I reanalysis
    # --------------------------------------------------------------------------
    print("=" * 78)
    print("SECTION 1: COMPLETE 4-LOOP N3LO COLD QCD & CONTINUUM ISOSPIN-LQCD REANALYSIS")
    print("=" * 78)
    c3 = get_n3lo_coeffs(3, 3, phase_quenched=False)
    c3_pq = get_n3lo_coeffs(3, 3, phase_quenched=True)
    c2 = get_n3lo_coeffs(2, 3, phase_quenched=False)
    c2_pq = get_n3lo_coeffs(2, 3, phase_quenched=True)

    # 1A. Verify exact convention transform against 2612.26762 Eq. (12) & Eq. (19) and 2612.27161 Eq. (4)
    assert abs(c3["c0"] - (-40.85432907480570)) < 1e-13, f"c0(3,3) mismatch: {c3['c0']}"
    assert abs(c3_pq["pq_shift"] - 3.369622961467234) < 1e-12
    assert abs(c2_pq["pq_shift"] - 2.2464153076448223) < 1e-12
    assert abs(c2["c0"] - (-59.76882333496488)) < 1e-12
    assert abs(c2["c0"] - (-59.74)) < 0.09  # within 0.32 sigma of Gorda 2612.27161 Eq. (4)
    sigma_pm1 = abs(c3["pm1_h_Gorda_CA"] - (-4.42878)) / 0.00060
    assert 2.65 < sigma_pm1 < 2.75, f"Expected 2.7 sigma shift, got {sigma_pm1}"

    print(f"c0(Nc=3, Nf=3) = {c3['c0']:.14f}  (ADK 2612.26762: -40.85432907480570)")
    print(f"c0(Nc=3, Nf=2) = {c2['c0']:.14f}  (Gorda 2612.27161 Eq. 4: -59.74(9))")
    print(f"Nf=2: 4*a31 = {4*c2['a31']:.4f}, 4*a32 = {4*c2['a32']:.5f}, 4*a36 = {4*c2['a36']:.4f}, 4*a36^PQ = {4*c2_pq['a36']:.4f}")
    print(f"4-loop PQ shift (2612.26762): Delta_PQ(3,3) = +{c3_pq['pq_shift']:.6f}, Delta_PQ(3,2) = +{c2_pq['pq_shift']:.6f}")
    print(f"p^h_{{-1}}[CA] (Gorda conv.) = {c3['pm1_h_Gorda_CA']:.6f} vs -4.42878(60) ({sigma_pm1:.2f} sigma shift)")

    # Verify Bai-Chen fig_gap.pdf benchmark (X = 1.2, 1.5, 2.0 at mu_q = 1.0 GeV)
    fig_gap_vals = []
    for X in [1.2, 1.5, 2.0]:
        _, Del = p_cs_isospin(1.0, X, alpha_bc3)
        mD = math.sqrt((2.0/math.pi) * alpha_bc3(2.0*X*1.0)) * 1.0
        fig_gap_vals.append(float(mD / Del))
    assert abs(fig_gap_vals[0] - 1.29) < 0.005
    assert abs(fig_gap_vals[1] - 1.44) < 0.005
    assert abs(fig_gap_vals[2] - 1.68) < 0.005
    print(f"Bai-Chen fig_gap.pdf benchmark m_D/Delta(1 GeV): {[round(v, 3) for v in fig_gap_vals]} (paper: 1.29, 1.44, 1.68)")

    # 1B. Fixed-mu_R breakdown thresholds X(mu_0 = 930.4 MeV) and X(p_raw = 0)
    print("\nBreakdown thresholds at mu_B = 930.4 MeV:")
    thresh = {}
    for Nf_lab, c_use in [("Nf=2", c2), ("Nf=3", c3)]:
        for r_lab, af2, af3 in [("PDG", alpha_pdg2, alpha_pdg3), ("BC2", alpha_bc3, alpha_bc3)]:
            Xm2 = brentq(lambda x: nB_fixed_muR(MU_FE, x, c_use, af2, 2), 0.9, 4.0)
            Xm3 = brentq(lambda x: nB_fixed_muR(MU_FE, x, c_use, af3, 3), 1.1, 4.0)
            Xp3 = brentq(lambda x: p_pqcd_ratio(MU_FE/3.0, x, c_use, af3, 3), 1.1, 4.0)
            thresh[(Nf_lab, r_lab)] = (Xm2, Xm3, Xp3)
            print(f"  {Nf_lab} ({r_lab}): X(mu0_N2LO=930.4)={Xm2:.3f}, X(mu0_N3LO=930.4)={Xm3:.3f}, X(p_N3LO=0)={Xp3:.3f}")
    # Assert N2LO reproduces Bai-Chen X=1.42 and N3LO swallows entire canonical X<=2 and BC [1.47, 2.09]!
    assert abs(thresh[("Nf=2", "BC2")][0] - 1.414) < 0.005
    assert thresh[("Nf=2", "BC2")][1] > 2.09   # swallows entire Bai-Chen [1.47, 2.09] window!
    assert thresh[("Nf=2", "PDG")][1] > 2.00   # swallows entire canonical X in [1/2, 2]!
    assert thresh[("Nf=2", "PDG")][2] > 2.25   # raw p_N3LO(930.4) < 0 for all X <= 2.27!

    # Print explicit mu_0(X) and p/p0(930.4) table for Nf=2 (PDG & BC2)
    print("\nNf=2 breakdown scales mu_0(n_B=0) [MeV] and raw p/p_0(930.4 MeV):")
    for r_lab, af2, af3 in [("PDG", alpha_pdg2, alpha_pdg3), ("BC2", alpha_bc3, alpha_bc3)]:
        print(f"  [{r_lab}]")
        for X in [1.0, 1.4, 1.6, 1.8, 2.0]:
            def find_mu0(ord_, af):
                g = np.linspace(0.55, 3.0, 400)
                vals = [nB_fixed_muR(m, X, c2, af, ord_) for m in g]
                for i in range(len(g)-1):
                    if vals[i] < 0 and vals[i+1] > 0:
                        return brentq(lambda m: nB_fixed_muR(m, X, c2, af, ord_), g[i], g[i+1]) * 1e3
                return float("nan")
            m2 = find_mu0(2, af2); m3 = find_mu0(3, af3)
            r2 = p_pqcd_ratio(MU_FE/3.0, X, c2, af2, 2)
            r3 = p_pqcd_ratio(MU_FE/3.0, X, c2, af3, 3)
            print(f"    X={X:.1f}: mu0_N2LO={m2:6.1f}, mu0_N3LO={m3:6.1f} MeV | p/p0(930.4): N2LO={r2:+.4f}, N3LO={r3:+.4f}")
            assert r3 < 0.0, f"Expected p_N3LO(930.4) < 0 at X={X}"

    # 1C. Extracted isospin BCS gap Delta_I(mu_q) from published 2406.09273 (N2LO vs complete N3LO-PQ)
    print("\nIsospin BCS gap Delta_I(mu_q) extracted from published 2406.09273 (PDG, X in [1, 2], B=0):")
    gap_indices = [2, 7, 10, 12, 15]  # mu_I ~ 1.00, 1.50, 2.00, 2.50, 3.00 GeV
    for idx in gap_indices:
        mI, _, _, pm, ps = LQCD_PI_TABLE[idx]
        mq = 0.5 * mI
        pid = 0.5 * mq**4 / math.pi**2
        r2_1 = p_pqcd_ratio(mq, 1.0, c2_pq, alpha_pdg2, 2)
        r2_2 = p_pqcd_ratio(mq, 2.0, c2_pq, alpha_pdg2, 2)
        r3_1 = p_pqcd_ratio(mq, 1.0, c2_pq, alpha_pdg3, 3)
        r3_2 = p_pqcd_ratio(mq, 2.0, c2_pq, alpha_pdg3, 3)
        def inv_del(rpert, X, af):
            dp = (pm - rpert) * pid
            a = af(2.0*X*mq) / math.pi
            fac = 1.0 + (2.0*math.pi/(3.0**1.5*math.sqrt(4.0/3.0)))*math.sqrt(a)
            return math.sqrt(dp / ((6.0/(4.0*math.pi**2))*mq**2*fac)) * 1e3
        d2_lo, d2_hi = inv_del(r2_2, 2.0, alpha_pdg2), inv_del(r2_1, 1.0, alpha_pdg2)
        d3_lo, d3_hi = inv_del(r3_2, 2.0, alpha_pdg3), inv_del(r3_1, 1.0, alpha_pdg3)
        f_lo = p_cs_isospin(mq, 2.0, alpha_pdg3)[1] * 1e3
        f_hi = p_cs_isospin(mq, 1.0, alpha_pdg3)[1] * 1e3
        print(f"  mu_q={mq:.3f} (mu_I={mI:.3f}): p/pid={pm:.4f}+/-{ps:.4f} | "
              f"Delta(N2LO)=[{d2_lo:5.1f},{d2_hi:5.1f}] -> Delta(N3LO-PQ)=[{d3_lo:5.1f},{d3_hi:5.1f}] | Fujimoto=[{f_lo:5.1f},{f_hi:5.1f}] MeV")
        assert d3_lo > d2_lo and d3_hi > d2_hi
        if mq >= 0.99:
            assert f_lo < d3_lo and d3_hi < f_hi  # N3LO-PQ gap lies strictly inside Fujimoto NLO band!

    # 1D. Correlated 10-point eigenfit on published 2406.09273 (mu_q in [1.003, 1.570] GeV)
    cov30 = np.zeros((30, 30))
    pos = 0
    for i in range(30):
        for j in range(i, 30):
            cov30[i, j] = cov30[j, i] = COV30_TRIU[pos]
            pos += 1
    ev, evec = np.linalg.eigh(cov30)
    ev = ev[::-1]; evec = evec[:, ::-1]
    assert ev[0] > 0 and ev[23] > 0

    pid_10 = 0.5 * MUQ_10**4 / math.pi**2
    dM_dB = np.concatenate([np.zeros(10), -1.0/pid_10, +1.0/(3.0*pid_10)])
    Xs = np.linspace(0.55, 2.20, 166)
    print("\nCorrelated 10-point eigenfit to published 2406.09273 (mu_q >= 1.0 GeV):")
    fit_res = {}
    for lbl, ord_, af in [("N2LO (BC2)", 2, alpha_bc3), ("N3LO-PQ (BC2)", 3, alpha_bc3),
                          ("N2LO (PDG2)", 2, alpha_pdg2), ("N3LO-PQ (PDG3)", 3, alpha_pdg3)]:
        M0 = np.empty((len(Xs), 30)); h = 1e-4
        for i, Xv in enumerate(Xs):
            def pt(m):
                return p_pqcd_sym(m, Xv, c2_pq, af, ord_) + p_cs_isospin(m, Xv, af)[0]
            p0 = pt(MUQ_10); pp = pt(MUQ_10+h); pm_ = pt(MUQ_10-h)
            dp = (pp - pm_)/(2*h); d2p = (pp - 2*p0 + pm_)/h**2
            M0[i] = np.concatenate([dp/(MUQ_10*d2p), p0/pid_10, (-p0+MUQ_10*dp)/(3.0*pid_10)])
        for k in [16, 20]:
            Vk = evec[:, :k]; il = 1.0/ev[:k]
            R0 = (M0 - YMEAN_30[None, :]) @ Vk; vB = dM_dB @ Vk
            A = float(np.sum(vB**2 * il))
            ba = np.sum(R0 * vB[None, :] * il[None, :], axis=1)
            ca = np.sum(R0**2 * il[None, :], axis=1)
            Bb = -ba / A; Bp = np.maximum(0.0, Bb)
            cu = ca - ba**2 / A; cp = A*(Bp - Bb)**2 + cu
            im = int(np.argmin(cp)); cm = float(cp[im])
            X9 = Xs[cp <= cm + 4.60517]
            rem = (cm + 4.60517) - cu
            B90 = (max(0.0, float(np.max(Bb[rem>0] + np.sqrt(rem[rem>0]/A))))**0.25) * 1e3
            fit_res[(lbl, k)] = (cm, float(Xs[im]), float(X9[0]), float(X9[-1]), B90)
            print(f"  {lbl:14s} (k={k:2d}): chi2={cm:5.2f}, X_best={Xs[im]:.3f} (90% CL: [{X9[0]:.2f}, {X9[-1]:.2f}]), B_90% < {B90:.1f} MeV")
    # Assert preferred X lies completely below the direct breakdown threshold (X_90_hi < 1.05 << 2.01)!
    assert fit_res[("N3LO-PQ (PDG3)", 20)][3] < 1.00
    assert fit_res[("N3LO-PQ (BC2)", 20)][3] < 1.00

    # --------------------------------------------------------------------------
    # SECTION 2: Refutation of Bai & Chen's (2502.20241 Sec. 2.2) NSVZ-LET bound
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 2: REFUTATION OF 2502.20241 SEC. II.B NSVZ-LET BOUND")
    print("=" * 78)
    # 2A. Exact discrete counterexample saturating |Q| = S everywhere with Var(S) = 0 < <Q^2>
    S_det = 100.0
    Q_vals = np.array([+S_det, -S_det])
    probs = np.array([0.5, 0.5])
    var_S_det = 0.0
    E_Q2_det = float(np.sum(probs * Q_vals**2))
    assert var_S_det < E_Q2_det and E_Q2_det == S_det**2

    # 2B. Exact BPS-saturating instanton/anti-instanton ensemble obeying NSVZ compressibility
    # N = N_+ + N_- ~ Binomial(M, p_bin) with 1 - p_bin = 4/beta_0 => Var(N) = (4/beta_0) E[N]!
    # Conditional on N, independent Rademacher signs sigma_i in {+1,-1} give Q = sum sigma_i,
    # |q_E(x)| = O_E(x) pointwise everywhere, <Q> = 0, and <Q^2> = E[N]!
    for lab, Nf_ym in [("Pure SU(3) YM (Nf=0)", 0), ("Nf=3 QCD", 3)]:
        beta0 = (33.0 - 2.0*Nf_ym) / 3.0
        p_bin = 1.0 - 4.0 / beta0
        M_tr = 1000
        V4 = 100.0
        # Exact analytical moments of Binomial(M_tr, p_bin):
        mean_N = M_tr * p_bin
        var_N = M_tr * p_bin * (1.0 - p_bin)  # = (4/beta0) * mean_N
        chi_G = var_N / V4
        chi_t = mean_N / V4
        ratio = chi_G / chi_t
        assert abs(ratio - 4.0/beta0) < 1e-14
        assert chi_G < chi_t  # violates 2502.20241 Eq. (2.13) chi_G >= chi_t!
        # Also verify by exact probability summation over n = 0..M_tr (no Monte Carlo noise)
        n_arr = np.arange(M_tr + 1)
        from scipy.stats import binom
        pmf = binom.pmf(n_arr, M_tr, p_bin)
        e_N = float(np.sum(pmf * n_arr))
        v_N = float(np.sum(pmf * (n_arr - e_N)**2))
        e_Q2 = float(np.sum(pmf * n_arr))  # E[Q^2 | N=n] = n
        assert abs(v_N / e_Q2 - 4.0/beta0) < 1e-12
        print(f"  {lab:22s} (beta0={beta0:4.1f}): chi_G / chi_t = {ratio:.6f} = 4/{beta0:.0f} < 1 (violates chi_G>=chi_t by {beta0/4:.2f}x)")

    # 2C. Pure SU(3) Yang-Mills quantitative contradiction using Athenodorou & Teper (2007.06422 Sec. 4)
    chi_t_YM_14 = 0.203   # GeV, 203 +/- 4 MeV (2007.06422 Sec. 4)
    chi_t_YM = chi_t_YM_14**4
    beta0_YM = 11.0
    BG_claimed_YM = (beta0_YM**2 / 16.0) * chi_t_YM
    BG_claimed_YM_14 = (BG_claimed_YM**0.25) * 1e3
    G2_claimed_YM = 2.0 * beta0_YM * chi_t_YM  # <as/pi G^2> = (32/beta0)*B_G >= 2*beta0*chi_t
    G2_SVZ = 0.012  # GeV^4
    assert G2_claimed_YM > 3.0 * G2_SVZ
    print(f"  Pure SU(3) YM (chi_t^1/4 = 203 MeV, 2007.06422): claimed bound demands B_G >= ({BG_claimed_YM_14:.1f} MeV)^4")
    print(f"    => <as/pi G^2>_YM >= {G2_claimed_YM:.5f} GeV^4 = {G2_claimed_YM/G2_SVZ:.2f}x canonical SVZ (0.012 GeV^4)!")

    # --------------------------------------------------------------------------
    # SECTION 3: Theorems 1 & 2 — Pure-QCD Model-Independent Bounds
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREMS 1 & 2 — PURE-QCD BOUNDS (ARBITRARY PARTIAL RESTORATION)")
    print("=" * 78)

    # 3A. Numerical check of Theorem 1 convexity / neutrality minimum on massless Nf=2 + e free & N2LO gas
    # At fixed mu_B = 2.6 GeV, vary mu_Q and verify p_tot(mu_B, mu_Q) has unique global minimum at n_Q=0 <= p_sym!
    muB_t = 2.6
    def p_free_tot(muQ):
        mu_u = (muB_t + 2.0*muQ) / 3.0
        mu_d = (muB_t - muQ) / 3.0
        mu_e = -muQ
        return (3.0/(12.0*math.pi**2))*(max(0.0, mu_u)**4 + max(0.0, mu_d)**4) + (1.0/(12.0*math.pi**2))*(max(0.0, mu_e)**4)
    res_min = minimize_scalar(p_free_tot, bounds=(-0.5, 0.2), method="bounded")
    muQ_neut = res_min.x
    ratio_free_neut = res_min.fun / p_free_tot(0.0)
    # Exact free massless Nf=2+e neutrality ratio at fixed mu_B = mu_u + 2*mu_d:
    # 2*mu_u^3 - mu_d^3 - (mu_d - mu_u)^3 = 0 => p_neut/p_sym = 0.9291135...
    assert res_min.fun < p_free_tot(0.0) and abs(ratio_free_neut - 0.9291135) < 1e-5
    print(f"Theorem 1 check (free Nf=2+e at mu_B=2.6 GeV): min at mu_Q={muQ_neut*1e3:.2f} MeV, p_neut/p_sym = {ratio_free_neut:.5f} < 1")

    # 3B. Pure nonperturbative continuum LQCD_I bounds (ZERO pQCD!)
    print("\nTheorem 2A — Pure Nonperturbative Continuum LQCD_I (2406.09273, ZERO pQCD):")
    lqcd_bounds = {}
    for cs_max in [1.0, 0.5, 1.0/3.0]:
        g = 1.0 + 1.0 / cs_max
        best_m = (1e18, 0.0, 0.0); best_95 = (1e18, 0.0, 0.0)
        for mI, pm, p95, _, _ in LQCD_PI_TABLE:
            muB_eq = 1.5 * mI
            if muB_eq <= MU_FE + 0.05:
                continue
            denom = (muB_eq / MU_FE)**g - 1.0
            eq_m = g * pm / denom
            eq_95 = g * p95 / denom
            if eq_m < best_m[0]: best_m = (eq_m, mI, pm)
            if eq_95 < best_95[0]: best_95 = (eq_95, mI, p95)
        n_m = best_m[0] / (MU_FE * 1e3 * N_SAT); n_95 = best_95[0] / (MU_FE * 1e3 * N_SAT)
        Bm = ((best_m[0] / g) / GEV4_TO_MEVFM3)**0.25 * 1e3
        B95 = ((best_95[0] / g) / GEV4_TO_MEVFM3)**0.25 * 1e3
        lqcd_bounds[cs_max] = (best_m[0], n_m, Bm, best_95[0], n_95, B95)
        print(f"  cs_max^2={cs_max:.3f}: mean eps_Q<={best_m[0]:6.1f} MeV/fm^3 (n_Q<={n_m:.2f} n0, B_low^1/4<={Bm:.1f} MeV at mu_I={best_m[1]:.3f} GeV)")
        print(f"                  95%  eps_Q<={best_95[0]:6.1f} MeV/fm^3 (n_Q<={n_95:.2f} n0, B_low^1/4<={B95:.1f} MeV at mu_I={best_95[1]:.3f} GeV)")
    assert 1118.0 < lqcd_bounds[1.0][0] < 1121.0
    assert 222.5 < lqcd_bounds[1.0/3.0][0] < 224.0
    assert 143.5 < lqcd_bounds[1.0/3.0][2] < 144.3

    # 3C. Complete N3LO + NLO 2SC (2403.18010) & NLO CFL/ms (2504.03834) bounds at mu_H = 2.6 & 3.0 GeV
    print("\nTheorem 2B — Complete Dec 2026 N3LO Anchor (3-loop PDG alpha_s(2 GeV)=0.2994, Nf_run=3):")
    def ms_run(muR):
        return 0.0934 * (alpha_pdg3(muR) / 0.2994)**(4.0/9.0)

    n3lo_summary = {}
    for muH in [2.6, 3.0]:
        mq = muH / 3.0
        f4 = (muH/MU_FE)**4 - 1.0; f2 = (muH/MU_FE)**2 - 1.0
        r4 = (muH/MU_FE)**4;       r2 = (muH/MU_FE)**2
        print(f"\n  Anchor mu_H = {muH:.1f} GeV (mu_q = {mq:.4f} GeV):")
        for X in [1.0, 2.0]:
            als = alpha_pdg3(2.0*X*mq); g2 = 4.0*math.pi*als
            p2_sym = p_pqcd_sym(mq, X, c2, alpha_pdg3, 3) * GEV4_TO_MEVFM3
            p2_n2  = p_pqcd_sym(mq, X, c2, alpha_pdg2, 2) * GEV4_TO_MEVFM3
            # Geissel-Gorda-Braun NLO 2SC (2403.18010 Eq. 4): gamma_1 = 2 + 1.09*g^2
            dp_2sc_100 = (mq**2 * 0.100**2 / (2.0*math.pi**2)) * (2.0 + 1.09*g2) * GEV4_TO_MEVFM3
            dp_2sc_140 = dp_2sc_100 * 1.96
            # Nf=3 N3LO + NLO ms (2504.03834 Eq. 10) + NLO CFL (2504.03834 Eqs. 11-12)
            p3_m0 = p_pqcd_sym(mq, X, c3, alpha_pdg3, 3) * GEV4_TO_MEVFM3
            pfree3 = (3.0 * mq**4 / (4.0*math.pi**2)) * GEV4_TO_MEVFM3
            bms = ms_run(2.0*X*mq) / mq
            dp_ms = pfree3 * (-bms**2 + (7.0/72.0)*bms**4 - 0.5*bms**4*math.log(0.5*bms)
                              - (2.0*als*bms**2/(3.0*math.pi))*(5.0 + 6.0*math.log(X)))
            p3_nqm = p3_m0 + dp_ms
            dp_cfl_100 = pfree3 * ((4.0 - (4.0/3.0)*bms**2 + 40.9*als)*(0.100/mq)**2 - 0.25*bms**4)
            dp_cfl_140 = pfree3 * ((4.0 - (4.0/3.0)*bms**2 + 40.9*als)*(0.140/mq)**2 - 0.25*bms**4)

            eq2_c4 = 4.0*p2_sym/f4; eq2_c4_100 = 4.0*(p2_sym+dp_2sc_100)/f4; eq2_c4_140 = 4.0*(p2_sym+dp_2sc_140)/f4
            eq2_c2 = 2.0*p2_sym/f2
            # B_low with B_high >= B_low uses r4=(muH/muQ)^4 (and without uses f4=(muH/muQ)^4 - 1)
            B2_c4_mon = ((p2_sym/r4)/GEV4_TO_MEVFM3)**0.25 * 1e3
            B2_c4_raw = ((p2_sym/f4)/GEV4_TO_MEVFM3)**0.25 * 1e3
            B2_c2_mon = ((p2_sym/r2)/GEV4_TO_MEVFM3)**0.25 * 1e3
            B2_c2_raw = ((p2_sym/f2)/GEV4_TO_MEVFM3)**0.25 * 1e3
            B3_c4_mon = ((p3_nqm/r4)/GEV4_TO_MEVFM3)**0.25 * 1e3
            B3_c4_100 = (((p3_nqm+dp_cfl_100)/r4)/GEV4_TO_MEVFM3)**0.25 * 1e3
            B3_c4_140 = (((p3_nqm+dp_cfl_140)/r4)/GEV4_TO_MEVFM3)**0.25 * 1e3
            n3lo_summary[(muH, X)] = dict(
                p2_sym=p2_sym, p2_n2=p2_n2, dp_2sc_100=dp_2sc_100, dp_2sc_140=dp_2sc_140,
                eq2_c4=eq2_c4, eq2_c4_100=eq2_c4_100, eq2_c4_140=eq2_c4_140, eq2_c2=eq2_c2,
                B2_c4_mon=B2_c4_mon, B2_c4_raw=B2_c4_raw, B2_c2_mon=B2_c2_mon, B2_c2_raw=B2_c2_raw,
                p3_nqm=p3_nqm, dp_ms=dp_ms, dp_cfl_100=dp_cfl_100, dp_cfl_140=dp_cfl_140,
                B3_c4_mon=B3_c4_mon, B3_c4_100=B3_c4_100, B3_c4_140=B3_c4_140
            )
            print(f"    X={X:.1f} (as={als:.4f}):")
            print(f"      Nf=2: p_N3LO={p2_sym:6.1f} (N2LO={p2_n2:6.1f}), dp_2SC(100/140)={dp_2sc_100:5.1f}/{dp_2sc_140:5.1f} MeV/fm^3")
            print(f"            cs^2<=1/3: eps_Q<={eq2_c4:5.1f} ({eq2_c4/(MU_FE*1e3*N_SAT):.2f} n0), +2SC100<={eq2_c4_100:5.1f}, +2SC140<={eq2_c4_140:5.1f}; B_low^1/4<={B2_c4_mon:.1f} ({B2_c4_raw:.1f} unres) MeV")
            print(f"            cs^2<=1  : eps_Q<={eq2_c2:5.1f} ({eq2_c2/(MU_FE*1e3*N_SAT):.2f} n0); B_low^1/4<={B2_c2_mon:.1f} ({B2_c2_raw:.1f} unres) MeV")
            print(f"      Nf=3: p_NQM={p3_nqm:6.1f} (dp_ms={dp_ms:6.1f}), dp_CFL(100/140)={dp_cfl_100:6.1f}/{dp_cfl_140:6.1f} MeV/fm^3")
            print(f"            cs^2<=1/3: B_low^1/4<={B3_c4_mon:.1f} (+CFL100<={B3_c4_100:.1f}, +CFL140<={B3_c4_140:.1f}) MeV  [lattice GMOR: 153+/-6 MeV]")

    # Assert SQM (Delta_CFL=0, cs^2<=1/3) already falls below lattice GMOR 153 MeV at both X=1 and X=2!
    assert n3lo_summary[(2.6, 2.0)]["B3_c4_mon"] < 147.5 < 153.0
    assert n3lo_summary[(2.6, 1.0)]["B3_c4_mon"] < 140.0 < 153.0

    # 3D. Partial condensate restoration map relative to B_F2 = (76.8 MeV)^4 & SVZ B_G = (9/32)*0.012 GeV^4
    BF2_mev4 = 76.8**4
    BG_svz_gev4 = (9.0/32.0) * 0.012
    BG_svz_14 = (BG_svz_gev4**0.25) * 1e3
    BG_svz_mev4 = BG_svz_gev4 * 1e12
    p2_26_x2 = n3lo_summary[(2.6, 2.0)]["p2_sym"]
    print(f"\nPartial gluon-condensate restoration limit (f_ch=1, B_F2=(76.8 MeV)^4, B_G^SVZ=({BG_svz_14:.1f} MeV)^4, mu_H=2.6 GeV X=2):")
    for cs_max in [1.0/3.0, 0.40, 0.50, 1.0]:
        g = 1.0 + 1.0/cs_max
        Bmax_mev4 = ((p2_26_x2 / ((2.6/MU_FE)**g)) / GEV4_TO_MEVFM3) * 1e12
        fg_max = (Bmax_mev4 - BF2_mev4) / BG_svz_mev4
        print(f"  cs_max^2={cs_max:.3f}: B_low^1/4 <= {Bmax_mev4**0.25:5.1f} MeV => f_g <= {fg_max:.3f} ({fg_max*100:.1f}%)")
        if cs_max == 1.0/3.0:
            assert fg_max < 0.085
        if cs_max == 1.0:
            assert fg_max < 0.72  # rules out full gluon-condensate restoration f_g=1 at SVZ magnitude!

    # --------------------------------------------------------------------------
    # SECTION 4: Conditional Self-Bound udQM Star Bounds (GW170817 + PSR J0740+6620)
    # --------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("SECTION 4: CONDITIONAL BARE SELF-BOUND udQM STAR BOUNDS (GW170817 + 2.08 M_sun)")
    print("=" * 78)

    # Validate RK4 accuracy at cs^2=1/3 (N=250 vs N=600)
    m_a, r_a, l_a = solve_linear_unit(2.6, 1.0/3.0, nsteps=250)
    m_b, r_b, l_b = solve_linear_unit(2.6, 1.0/3.0, nsteps=600)
    assert abs(m_a - m_b)/m_b < 1e-4 and abs(l_a - l_b)/l_b < 2e-4

    # Helper: scale-invariant bounds for linear EoS p = cs2*(eps - eps_Q)
    def linear_epsQ_bounds(cs2, Lam_lim=580.0, M_obs=2.08):
        xs = np.geomspace(1.05, 11.0, 40)
        ms = [solve_linear_unit(x, cs2, nsteps=220)[0] for x in xs]
        imax = int(np.argmax(ms))
        res_m = minimize_scalar(lambda x: -solve_linear_unit(x, cs2, nsteps=250)[0],
                                bounds=(xs[max(0, imax-2)], xs[min(len(xs)-1, imax+2)]), method="bounded")
        m_max_dim = -res_m.fun
        epsQ_max_M = (m_max_dim / (M_obs * G_MSUN_KM))**2 / MEVFM3_TO_KM2
        x_l = brentq(lambda x: solve_linear_unit(x, cs2, nsteps=250)[2] - Lam_lim, 1.05, res_m.x)
        m_l, r_l, _ = solve_linear_unit(x_l, cs2, nsteps=250)
        epsQ_min_Lam = (m_l / (1.4 * G_MSUN_KM))**2 / MEVFM3_TO_KM2
        R14_at_Lam = r_l / math.sqrt(epsQ_min_Lam * MEVFM3_TO_KM2)
        return epsQ_min_Lam, epsQ_max_M, R14_at_Lam

    eq_min_580_13, eq_max_208_13, R14_580_13 = linear_epsQ_bounds(1.0/3.0, 580.0, 2.08)
    eq_min_720_13, _, _ = linear_epsQ_bounds(1.0/3.0, 720.0, 2.08)
    print(f"Linear conformal star (cs^2=1/3): GW170817 requires eps_Q >= {eq_min_580_13:.1f} (Lam<=580, R14={R14_580_13:.2f} km) / >= {eq_min_720_13:.1f} (Lam<=720); M_max>=2.08 requires eps_Q <= {eq_max_208_13:.1f} MeV/fm^3")
    assert 211.0 < eq_min_580_13 < 213.0
    assert 213.0 < eq_max_208_13 < 216.0

    # Exact critical sound speed (cs^2)_crit across pairing & mu_H benchmarks
    p2_26_x2 = n3lo_summary[(2.6, 2.0)]["p2_sym"]
    dp100_26 = n3lo_summary[(2.6, 2.0)]["dp_2sc_100"]
    dp140_26 = n3lo_summary[(2.6, 2.0)]["dp_2sc_140"]
    p2_30_x2 = n3lo_summary[(3.0, 2.0)]["p2_sym"]
    p2_26_neut = ratio_free_neut * p2_26_x2  # conservative neutral estimate (free ratio 0.9277; N2LO ratio 0.9286)

    print("\nLinear self-bound udQM star: minimum Lambda_1.4 at cs^2=1/3 and critical sound speed (cs^2)_crit:")
    crit_results = {}
    for name, muH, pH in [
        ("N3LO sym (2.6 GeV, X=2, Delta=0)",     2.6, p2_26_x2),
        ("N3LO neut (2.6 GeV, X=2, Delta=0)",    2.6, p2_26_neut),
        ("N3LO sym + NLO 2SC (100 MeV, 2.6)",    2.6, p2_26_x2 + dp100_26),
        ("N3LO sym + NLO 2SC (140 MeV, 2.6)",    2.6, p2_26_x2 + dp140_26),
        ("N3LO sym (3.0 GeV, X=2, Delta=0)",     3.0, p2_30_x2),
    ]:
        eq13 = 4.0 * pH / ((muH/MU_FE)**4 - 1.0)
        mt = 1.4 * G_MSUN_KM * math.sqrt(eq13 * MEVFM3_TO_KM2)
        x14 = brentq(lambda x: solve_linear_unit(x, 1.0/3.0, nsteps=250)[0] - mt, 1.05, 5.0)
        _, r14d, L14 = solve_linear_unit(x14, 1.0/3.0, nsteps=250)
        R14 = r14d / math.sqrt(eq13 * MEVFM3_TO_KM2)
        c580 = brentq(lambda c: (1.0+1.0/c)*pH/((muH/MU_FE)**(1.0+1.0/c)-1.0) - linear_epsQ_bounds(c, 580.0)[0], 0.30, 0.48, xtol=1e-4)
        c720 = brentq(lambda c: (1.0+1.0/c)*pH/((muH/MU_FE)**(1.0+1.0/c)-1.0) - linear_epsQ_bounds(c, 720.0)[0], 0.30, 0.48, xtol=1e-4)
        crit_results[name] = (eq13, L14, R14, c580, c720)
        print(f"  {name:36s}: eps_Q(1/3)<={eq13:5.1f} => Lam14>={L14:6.1f}, R14>={R14:.2f} km | cs2_crit(580)={c580:.4f}, cs2_crit(720)={c720:.4f}")
        assert L14 > 720.0  # ALL cases violate both Lam_1.4 <= 580 and <= 720 at cs^2 <= 1/3!
        assert c580 > 1.0/3.0

    # Targeted 2-segment variational check at cs_max^2 = 1/3 (first-order transition, eps_Q >= 0.35*eps_Q^max)
    print("\n2-segment variational check (cs^2 <= 1/3, first-order transition, eps_Q >= 0.35*eps_Q^max, M_max >= 2.08 M_sun):")
    for tag, pH_lim in [("N3LO sym (2409.0, Delta=0)", p2_26_x2),
                        ("N3LO sym + 2SC(100) (2666.9)", p2_26_x2 + dp100_26)]:
        eq_up = 4.0 * pH_lim / ((2.6/MU_FE)**4 - 1.0)
        best_L = 1e9; best_cfg = None
        for eq in np.linspace(0.35*eq_up, 0.95*eq_up, 7):
            for cs1 in [1.0/3.0, 0.20, 0.10]:
                g1 = 1.0 + 1.0/cs1
                for pt in [2.0, 5.0, 15.0, 35.0]:
                    mu_t = MU_FE * (1.0 + g1*pt/eq)**(1.0/g1)
                    if mu_t >= 2.5: continue
                    n_m = (eq/MU_FE) * (mu_t/MU_FE)**(g1 - 1.0)
                    rem = pH_lim - pt - (mu_t*n_m/4.0)*((2.6/mu_t)**4 - 1.0)
                    if rem < 0: continue
                    de_max = rem * 4.0 / ((2.6/mu_t)**4 - 1.0)
                    for frac in [0.5, 0.98]:
                        de = frac * de_max
                        e_tm = eq + pt/cs1; e_tp = e_tm + de
                        ecs = np.geomspace(e_tp*1.01, max(e_tp*6.5, 1800.0), 16)
                        Ms = [solve_tov_tidal_2seg(ec, eq, cs1, pt, de, 1.0/3.0, nsteps=110)[0] for ec in ecs]
                        Mmax = max(Ms)
                        if Mmax < 2.08:
                            continue
                        for i in range(len(Ms)-1):
                            if Ms[i+1] > Ms[i] and Ms[i] <= 1.4 <= Ms[i+1]:
                                ec14 = brentq(lambda x: solve_tov_tidal_2seg(x, eq, cs1, pt, de, 1.0/3.0, nsteps=110)[0] - 1.4,
                                              ecs[i], ecs[i+1], xtol=0.2)
                                _, R14, L14 = solve_tov_tidal_2seg(ec14, eq, cs1, pt, de, 1.0/3.0, nsteps=160)
                                if L14 < best_L:
                                    best_L = float(L14); best_cfg = (round(float(eq),1), round(float(cs1),3), pt, round(float(de),1), round(float(Mmax),3), round(float(R14),2))
        print(f"  {tag:30s}: min Lambda_1.4 = {best_L:.1f}  at (eq, cs1, pt, de, Mmax, R14)={best_cfg}")
        assert best_L > 800.0  # remains far above GW170817 (580 and 720)!

    # Exact GR gravitational-redshift lower bound closing the ultra-dilute-mantle (eps_Q -> 0+) loophole
    # To achieve Lam_1.4 <= 580 with cs^2 <= 1/3 above mu_t, core surface density must satisfy e_t^+ >= eq_min_580_13
    # and N3LO p(2.6) <= p2_26_x2 requires (e_t^+/4)*((2.6/mu_t)^4 - 1) <= p2_26_x2 => mu_t >= mu_t_min!
    mu_t_min = 2.6 / (1.0 + 4.0 * p2_26_x2 / eq_min_580_13)**0.25
    ratio_mu = mu_t_min / MU_FE
    twoGM = 2.0 * 1.4 * G_MSUN_KM
    one_minus_2GM_R = (ratio_mu**2) * (1.0 - twoGM / R14_580_13)
    R_min_dilute = twoGM / (1.0 - one_minus_2GM_R)
    print(f"\nGR redshift lower bound closing dilute-mantle (eps_Q->0+) loophole at cs^2<=1/3:")
    print(f"  Core (e_t^+={eq_min_580_13:.1f}, Lam14=580): r_t={R14_580_13:.2f} km, mu_t/mu_Q >= {ratio_mu:.4f} => R_1.4 >= {R_min_dilute:.2f} km!")
    assert R_min_dilute > 15.0

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED CLEANLY IN {elapsed:.2f}s (EXIT 0).")
    print("=" * 78)

if __name__ == "__main__":
    main()
