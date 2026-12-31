#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-003435 (Revision 1):
"Multiscale prediction of phase evolution through inorganic synthesis"

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).

Embedded published primary data (verbatim):
  1. BTO_ONSAGER_DATA (55 tensors, 11 phases x 5 T):
     mcgalcode/rxn-ca/src/rxn_ca/phases/transport_db/Ba-Ti-O.json
     (Karan et al., Nat. Mater. 25, 1385-1392, 2026; arXiv:2501.08560).
  2. LTO_ONSAGER_DATA (28 tensors, 7 phases x 4 T):
     mcgalcode/rxn-ca/src/rxn_ca/phases/transport_db/Li-Ti-O.json
     (bundled in mcgalcode/rxn-ca).
  3. BTO_VOLUMES_A3 (formula-unit crystal volumes in A^3):
     mcgalcode/rxn-ca/tests/integration/batio3_library.json (MP DFT).
  4. McDermott et al., ACS Cent. Sci. 9, 1957-1975 (2023), Tables 2 & 4 (MP+Bartel
     reaction energies for BaO+TiO2->BaTiO3, Ba2TiO4+TiO2->2BaTiO3,
     Ba2TiO4+BaTi2O5->3BaTiO3) and Figs. 6a, 7a-d (Expt. 1 gradient-furnace SPXRD).
  5. Karan & Persson, Chem. Mater. 38, 10644-10656 (2026), Figs. 2, 3A, 4A-B, Table 1,
     Methods p. 10653 (Y-Fe-O & Ba-Fe-O r2SCAN hulls, polaron L_hop=2.2e22 vs ionic
     L_OO=3.5e19, K_D(T), T_f=3000 K); Buscaglia et al. (1997) Acta Mater. 45, 1213
     benchmark k_p(Y3Fe5O12, 1625 K) = 1.64e-10 cm^2/s.
  6. NIST-JANAF thermochemistry (Chase 1998): BaCO3 <-> BaO + CO2 (dH0=268 kJ/mol,
     dS0=173 J/(mol K)) and 6 Fe2O3 <-> 4 Fe3O4 + O2 (dH0=478 kJ/mol, dS0=274 J/(mol K)).
"""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import math
import re
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import lil_matrix

KB = 8.617333262e-5        # eV / K
EV_PER_KJMOL = 1.0 / 96.48533212
R_GAS = 8.314462618        # J / (mol K)
R_GAS_ATM = 8.205736608e-5 # m^3 atm / (mol K)

MASSES = {"Ba": 137.327, "Ti": 47.867, "O": 15.999, "Li": 6.941}
CHARGES = {"Ba": 2.0, "Ti": 4.0, "O": -2.0, "Li": 1.0}

# --- Embedded verbatim published datasets ---
BTO_ONSAGER_DATA = [('Ba2Ti9O20', 750.0, ['Ba', 'Ti', 'O'], [[3.982e+16, -4.981e+16, -1.18415e+17], [-4.981e+16, 1.2362e+17, 2.17596e+17], [-1.18415e+17, 2.17596e+17, 9.518e+17]], [[6.42e+16, 0.0, 0.0], [0.0, 1.27e+17, 0.0], [0.0, 0.0, 6.09e+17]]), ('Ba2Ti9O20', 1000.0, ['Ba', 'Ti', 'O'], [[2.255125e+17, -2.31275e+17, -5.8975e+17], [-2.31275e+17, 7.266875e+17, 9.8609e+17], [-5.8975e+17, 9.8609e+17, 4.14e+18]], [[2.43e+17, 0.0, 0.0], [0.0, 5.28e+17, 0.0], [0.0, 0.0, 3.77e+18]]), ('Ba2Ti9O20', 1250.0, ['Ba', 'Ti', 'O'], [[1.82e+18, -4.128375e+18, -5.566125e+18], [-4.128375e+18, 6.84375e+18, 7.125e+18], [-5.566125e+18, 7.125e+18, 2.80525e+19]], [[2.55e+18, 0.0, 0.0], [0.0, 5.6e+18, 0.0], [0.0, 0.0, 3.32e+19]]), ('Ba2Ti9O20', 1500.0, ['Ba', 'Ti', 'O'], [[5.41e+18, -7.096e+18, -8.534e+18], [-7.096e+18, 2.782e+19, 2.808e+19], [-8.534e+18, 2.808e+19, 8.542e+19]], [[8.52e+18, 0.0, 0.0], [0.0, 2.6e+19, 0.0], [0.0, 0.0, 1.17e+20]]), ('Ba2Ti9O20', 1750.0, ['Ba', 'Ti', 'O'], [[1.8423e+19, -3.415e+19, -4.55e+19], [-3.415e+19, 5.3825e+19, 5.765714285714285e+19], [-4.55e+19, 5.765714285714285e+19, 3.337e+20]], [[1.8e+19, 0.0, 0.0], [0.0, 5.36e+19, 0.0], [0.0, 0.0, 2.37e+20]]), ('Ba2TiO4', 750.0, ['Ba', 'Ti', 'O'], [[3.552e+16, -2.3188e+16, -1.19546e+17], [-2.3188e+16, 4.086e+16, 7.018e+16], [-1.19546e+17, 7.018e+16, 8.768e+17]], [[1.42e+17, 0.0, 0.0], [0.0, 6.69e+16, 0.0], [0.0, 0.0, 7.8e+17]]), ('Ba2TiO4', 1000.0, ['Ba', 'Ti', 'O'], [[2.3985714285714285e+17, -3.0752857142857146e+17, -1.0334285714285714e+18], [-3.0752857142857146e+17, 4.1087142857142854e+17, 1.386e+18], [-1.0334285714285714e+18, 1.386e+18, 5.062857142857143e+18]], [[9.87e+17, 0.0, 0.0], [0.0, 2.06e+17, 0.0], [0.0, 0.0, 2.56e+18]]), ('Ba2TiO4', 1250.0, ['Ba', 'Ti', 'O'], [[1.2652857142857142e+17, -7.05e+16, -5.613142857142857e+17], [-7.05e+16, 1.7974285714285715e+17, 5.032e+17], [-5.613142857142857e+17, 5.032e+17, 4.652857142857143e+18]], [[3.65e+17, 0.0, 0.0], [0.0, 1.74e+17, 0.0], [0.0, 0.0, 4.92e+18]]), ('Ba2TiO4', 1500.0, ['Ba', 'Ti', 'O'], [[2.83725e+17, -1.1131375e+17, -8.585e+17], [-1.1131375e+17, 3.976625e+17, 5.770375e+17], [-8.585e+17, 5.770375e+17, 9.5775e+18]], [[9.54e+17, 0.0, 0.0], [0.0, 2.78e+17, 0.0], [0.0, 0.0, 1.09e+19]]), ('Ba2TiO4', 1750.0, ['Ba', 'Ti', 'O'], [[7.086e+17, -5.7486e+17, -3.879e+18], [-5.7486e+17, 7.78e+17, 2.97538e+18], [-3.879e+18, 2.97538e+18, 3.2952e+19]], [[2.33e+18, 0.0, 0.0], [0.0, 3.27e+17, 0.0], [0.0, 0.0, 2.41e+19]]), ('Ba3TiO5', 750.0, ['Ba', 'Ti', 'O'], [[3.9475e+16, -1.01355e+16, -4.535e+16], [-1.01355e+16, 3.4575e+16, 3.2975e+16], [-4.535e+16, 3.2975e+16, 1.1975e+18]], [[1.89e+17, 0.0, 0.0], [0.0, 5.35e+16, 0.0], [0.0, 0.0, 8.45e+17]]), ('Ba3TiO5', 1000.0, ['Ba', 'Ti', 'O'], [[3.966e+16, -7710000000000000.0, -1.6306e+17], [-7710000000000000.0, 2.632e+16, 5.20742e+16], [-1.6306e+17, 5.20742e+16, 1.0452e+18]], [[1.65e+17, 0.0, 0.0], [0.0, 3.87e+16, 0.0], [0.0, 0.0, 9.7e+17]]), ('Ba3TiO5', 1250.0, ['Ba', 'Ti', 'O'], [[4.7266666666666664e+16, -2.6633333333333332e+16, -1.2006666666666669e+17], [-2.6633333333333332e+16, 2.1366666666666668e+16, 6.91e+16], [-1.2006666666666669e+17, 6.91e+16, 2.135e+18]], [[1.25e+17, 0.0, 0.0], [0.0, 2.49e+16, 0.0], [0.0, 0.0, 3.34e+18]]), ('Ba3TiO5', 1500.0, ['Ba', 'Ti', 'O'], [[2.8275e+17, -1.30875e+17, -1.192e+18], [-1.30875e+17, 2.92025e+17, -2.355e+17], [-1.192e+18, -2.355e+17, 1.58925e+19]], [[7.58e+17, 0.0, 0.0], [0.0, 2.32e+17, 0.0], [0.0, 0.0, 1.35e+19]]), ('Ba3TiO5', 1750.0, ['Ba', 'Ti', 'O'], [[3.643333333333333e+17, 2.4566666666666662e+17, -4.1333333333333335e+18], [2.4566666666666662e+17, 1.339e+17, -1.87e+18], [-4.1333333333333335e+18, -1.87e+18, 3.483333333333333e+19]], [[6.34e+17, 0.0, 0.0], [0.0, 9e+16, 0.0], [0.0, 0.0, 3.01e+19]]), ('Ba4Ti13O30', 750.0, ['Ba', 'Ti', 'O'], [[1.529e+16, -1.46022e+16, -9032000000000000.0], [-1.46022e+16, 8.682e+16, -4.246e+16], [-9032000000000000.0, -4.246e+16, 5.528e+17]], [[1.47e+16, 0.0, 0.0], [0.0, 7.94e+16, 0.0], [0.0, 0.0, 3.5e+17]]), ('Ba4Ti13O30', 1000.0, ['Ba', 'Ti', 'O'], [[2.2284e+17, -3.6634e+17, -9.7442e+18], [-3.6634e+17, 7.544e+17, 9.4592e+17], [-9.7442e+18, 9.4592e+17, 3.176e+18]], [[4.42e+17, 0.0, 0.0], [0.0, 4.53e+17, 0.0], [0.0, 0.0, 3.61e+18]]), ('Ba4Ti13O30', 1250.0, ['Ba', 'Ti', 'O'], [[2.6956e+18, -5.0382e+18, -1.46e+19], [-5.0382e+18, 9.922e+18, 1.4348e+19], [-1.46e+19, 1.4348e+19, 6.618e+19]], [[3.97e+18, 0.0, 0.0], [0.0, 5.55e+18, 0.0], [0.0, 0.0, 3.41e+19]]), ('Ba4Ti13O30', 1500.0, ['Ba', 'Ti', 'O'], [[1.215e+19, -2.196875e+19, -4.833285714285715e+19], [-2.196875e+19, 3.305e+19, 4.149833333333334e+19], [-4.833285714285715e+19, 4.149833333333334e+19, 2.0775e+20]], [[1.54e+19, 0.0, 0.0], [0.0, 2.23e+19, 0.0], [0.0, 0.0, 1.05e+20]]), ('Ba4Ti13O30', 1750.0, ['Ba', 'Ti', 'O'], [[1.5962e+19, -2.0473e+19, -2.5324285714285715e+19], [-2.0473e+19, 4.777e+19, 4.582857142857143e+19], [-2.5324285714285715e+19, 4.582857142857143e+19, 3.4538e+20]], [[2.5e+19, 0.0, 0.0], [0.0, 4.74e+19, 0.0], [0.0, 0.0, 2.12e+20]]), ('Ba4TiO6', 750.0, ['Ba', 'Ti', 'O'], [[3.1442e+16, -2.545232e+16, -1.0874e+17], [-2.545232e+16, 4.966e+16, 1.11882e+17], [-1.0874e+17, 1.11882e+17, 8.6e+17]], [[2.8e+17, 0.0, 0.0], [0.0, 6.79e+16, 0.0], [0.0, 0.0, 1.1e+18]]), ('Ba4TiO6', 1000.0, ['Ba', 'Ti', 'O'], [[8.0375e+16, -2.813625e+16, -3.154985e+17], [-2.813625e+16, 5.97475e+16, 1.30915e+17], [-3.154985e+17, 1.30915e+17, 2.433125e+18]], [[2.39e+17, 0.0, 0.0], [0.0, 5.92e+16, 0.0], [0.0, 0.0, 2.12e+18]]), ('Ba4TiO6', 1250.0, ['Ba', 'Ti', 'O'], [[2.9345e+17, -2.2292625e+17, -2.275475e+18], [-2.2292625e+17, 1.975625e+17, 1.149925e+18], [-2.275475e+18, 1.149925e+18, 1.277625e+19]], [[8.64e+17, 0.0, 0.0], [0.0, 1.47e+17, 0.0], [0.0, 0.0, 9.41e+18]]), ('Ba4TiO6', 1500.0, ['Ba', 'Ti', 'O'], [[3.2675e+17, -1.012e+17, -1.842625e+18], [-1.012e+17, 3.21425e+17, -8.11275e+17], [-1.842625e+18, -8.11275e+17, 1.725125e+19]], [[1.34e+18, 0.0, 0.0], [0.0, 2.36e+17, 0.0], [0.0, 0.0, 1.71e+19]]), ('Ba4TiO6', 1750.0, ['Ba', 'Ti', 'O'], [[2.046e+18, -8.088e+17, -1.0696e+19], [-8.088e+17, 1.4246e+18, 7.758e+18], [-1.0696e+19, 7.758e+18, 8.932e+19]], [[8.39e+18, 0.0, 0.0], [0.0, 1.19e+18, 0.0], [0.0, 0.0, 6.71e+19]]), ('Ba6Ti17O40', 750.0, ['Ba', 'Ti', 'O'], [[4.33525e+16, -4.51e+16, -1.07775e+17], [-4.51e+16, 1.16725e+17, 8.56e+16], [-1.07775e+17, 8.56e+16, 9.0375e+17]], [[8.58e+16, 0.0, 0.0], [0.0, 1.25e+17, 0.0], [0.0, 0.0, 6.29e+17]]), ('Ba6Ti17O40', 1000.0, ['Ba', 'Ti', 'O'], [[2.703375e+17, -4.738625e+17, -8.085375e+17], [-4.738625e+17, 9.76e+17, 1.303e+18], [-8.085375e+17, 1.303e+18, 4.74125e+18]], [[5.61e+17, 0.0, 0.0], [0.0, 6.13e+17, 0.0], [0.0, 0.0, 4.66e+18]]), ('Ba6Ti17O40', 1250.0, ['Ba', 'Ti', 'O'], [[2.64125e+18, -4.108125e+18, -7.53725e+18], [-4.108125e+18, 7.73125e+18, 1.275e+19], [-7.53725e+18, 1.275e+19, 4.91875e+19]], [[3.94e+18, 0.0, 0.0], [0.0, 6.73e+18, 0.0], [0.0, 0.0, 3.93e+19]]), ('Ba6Ti17O40', 1500.0, ['Ba', 'Ti', 'O'], [[1.164125e+19, -1.827625e+19, -3.4581428571428573e+19], [-1.827625e+19, 2.1685714285714285e+19, 4.235714285714285e+19], [-3.4581428571428573e+19, 4.235714285714285e+19, 1.839375e+20]], [[1.51e+19, 0.0, 0.0], [0.0, 2.34e+19, 0.0], [0.0, 0.0, 1.12e+20]]), ('Ba6Ti17O40', 1750.0, ['Ba', 'Ti', 'O'], [[1.6906e+19, -2.7494e+19, -2.5637142857142858e+19], [-2.7494e+19, 4.712222222222222e+19, 5.089e+19], [-2.5637142857142858e+19, 5.089e+19, 3.2418e+20]], [[2.51e+19, 0.0, 0.0], [0.0, 5.03e+19, 0.0], [0.0, 0.0, 2.42e+20]]), ('BaTi2O5', 750.0, ['Ba', 'Ti', 'O'], [[4.816e+16, -3e+16, -2.054e+16], [-3e+16, 1.0136e+17, 1.9372e+17], [-2.054e+16, 1.9372e+17, 1.0692e+18]], [[1.34e+17, 0.0, 0.0], [0.0, 1.61e+17, 0.0], [0.0, 0.0, 1.03e+18]]), ('BaTi2O5', 1000.0, ['Ba', 'Ti', 'O'], [[4.183875e+17, -6.916e+17, -1.771625e+18], [-6.916e+17, 1.246625e+18, 1.911e+18], [-1.771625e+18, 1.911e+18, 8.28875e+18]], [[8.6e+17, 0.0, 0.0], [0.0, 7.87e+17, 0.0], [0.0, 0.0, 6.49e+18]]), ('BaTi2O5', 1250.0, ['Ba', 'Ti', 'O'], [[3.72e+18, -4.988125e+18, -8.84875e+18], [-4.988125e+18, 9.95125e+18, 1.74625e+19], [-8.84875e+18, 1.74625e+19, 6.37625e+19]], [[5.15e+18, 0.0, 0.0], [0.0, 7.33e+18, 0.0], [0.0, 0.0, 4.18e+19]]), ('BaTi2O5', 1500.0, ['Ba', 'Ti', 'O'], [[7.16e+18, -8.672092307692307e+18, -3.2403846153846153e+19], [-8.672092307692307e+18, 1.9927692307692302e+19, 3.4095384615384617e+19], [-3.2403846153846153e+19, 3.4095384615384617e+19, 1.785846153846154e+20]], [[1.6e+19, 0.0, 0.0], [0.0, 2.25e+19, 0.0], [0.0, 0.0, 1.26e+20]]), ('BaTi2O5', 1750.0, ['Ba', 'Ti', 'O'], [[1.048777777777778e+19, -2.205111111111111e+19, -4.013875e+19], [-2.205111111111111e+19, 3.498e+19, 4.581444444444444e+19], [-4.013875e+19, 4.581444444444444e+19, 2.300333333333333e+20]], [[2.65e+19, 0.0, 0.0], [0.0, 4.38e+19, 0.0], [0.0, 0.0, 2.24e+20]]), ('BaTi4O9', 750.0, ['Ba', 'Ti', 'O'], [[3.477e+16, -5.6708e+16, -1.4964e+17], [-5.6708e+16, 1.425e+17, 1.2766e+17], [-1.4964e+17, 1.2766e+17, 1.1962e+18]], [[6.54e+16, 0.0, 0.0], [0.0, 1.35e+17, 0.0], [0.0, 0.0, 5.73e+17]]), ('BaTi4O9', 1000.0, ['Ba', 'Ti', 'O'], [[8.6675e+16, -1.34286625e+17, -5.044125e+17], [-1.34286625e+17, 3.29e+17, 2.273625e+17], [-5.044125e+17, 2.273625e+17, 4.10625e+18]], [[1.2e+17, 0.0, 0.0], [0.0, 3.81e+17, 0.0], [0.0, 0.0, 3.55e+18]]), ('BaTi4O9', 1250.0, ['Ba', 'Ti', 'O'], [[6.868875e+17, -1.15494875e+18, -1.498125e+18], [-1.15494875e+18, 3.307625e+18, -8.44625e+17], [-1.498125e+18, -8.44625e+17, 3.68375e+19]], [[1.05e+18, 0.0, 0.0], [0.0, 6.01e+18, 0.0], [0.0, 0.0, 3.68e+19]]), ('BaTi4O9', 1500.0, ['Ba', 'Ti', 'O'], [[4.805e+18, -4.11e+18, -2.28375e+19], [-4.11e+18, 2.055e+19, -1.504e+18], [-2.28375e+19, -1.504e+18, 1.64575e+20]], [[4.52e+18, 0.0, 0.0], [0.0, 2.93e+19, 0.0], [0.0, 0.0, 1.4e+20]]), ('BaTi4O9', 1750.0, ['Ba', 'Ti', 'O'], [[9.828e+18, -1.5122e+19, -3.608e+19], [-1.5122e+19, 4.014e+19, 3.0672e+19], [-3.608e+19, 3.0672e+19, 2.742e+20]], [[1.19e+19, 0.0, 0.0], [0.0, 6.46e+19, 0.0], [0.0, 0.0, 2.94e+20]]), ('BaTi5O11', 750.0, ['Ba', 'Ti', 'O'], [[9264000000000000.0, -5939000000000000.0, -2.2428e+16], [-5939000000000000.0, 4.962e+16, -1340000000000000.0], [-2.2428e+16, -1340000000000000.0, 4.9086e+17]], [[1.34e+16, 0.0, 0.0], [0.0, 9.03e+16, 0.0], [0.0, 0.0, 5.63e+17]]), ('BaTi5O11', 1000.0, ['Ba', 'Ti', 'O'], [[3.568375e+16, -3.963875e+16, -2.69525e+17], [-3.963875e+16, 2.51425e+17, -1.74925e+16], [-2.69525e+17, -1.74925e+16, 2.49875e+18]], [[6.03e+16, 0.0, 0.0], [0.0, 3.59e+17, 0.0], [0.0, 0.0, 2.67e+18]]), ('BaTi5O11', 1250.0, ['Ba', 'Ti', 'O'], [[2.27e+17, -8.617142857142858e+16, -1.3644285714285714e+18], [-8.617142857142858e+16, 1.6484285714285714e+18, -2.2032857142857144e+18], [-1.3644285714285714e+18, -2.2032857142857144e+18, 2.12e+19]], [[2.3e+17, 0.0, 0.0], [0.0, 2.72e+18, 0.0], [0.0, 0.0, 2.06e+19]]), ('BaTi5O11', 1500.0, ['Ba', 'Ti', 'O'], [[1.884875e+18, -1.8735e+18, -6.633546875e+18], [-1.8735e+18, 1.166125e+19, -1.640875e+19], [-6.633546875e+18, -1.640875e+19, 8.36125e+19]], [[1.81e+18, 0.0, 0.0], [0.0, 1.82e+19, 0.0], [0.0, 0.0, 1.09e+20]]), ('BaTi5O11', 1750.0, ['Ba', 'Ti', 'O'], [[5.368e+18, -4.46e+18, -2.868e+19], [-4.46e+18, 2.236e+19, -4.4122e+18], [-2.868e+19, -4.4122e+18, 2.398e+20]], [[6.05e+18, 0.0, 0.0], [0.0, 5.13e+19, 0.0], [0.0, 0.0, 2.65e+20]]), ('BaTi6O13', 750.0, ['Ba', 'Ti', 'O'], [[4.481e+16, -1.0592e+16, -7.28194e+16], [-1.0592e+16, 1.3372e+17, 2.1872e+17], [-7.28194e+16, 2.1872e+17, 6.266e+17]], [[4.68e+16, 0.0, 0.0], [0.0, 1.74e+17, 0.0], [0.0, 0.0, 7.57e+17]]), ('BaTi6O13', 1000.0, ['Ba', 'Ti', 'O'], [[8.175e+16, -1.2357e+17, -2.5255e+17], [-1.2357e+17, 4.6765e+17, 8.21625e+16], [-2.5255e+17, 8.21625e+16, 3.995625e+18]], [[9.3e+16, 0.0, 0.0], [0.0, 5.25e+17, 0.0], [0.0, 0.0, 3.68e+18]]), ('BaTi6O13', 1250.0, ['Ba', 'Ti', 'O'], [[9.979875e+17, -1.8382625e+18, -2.8469e+18], [-1.8382625e+18, 5.03875e+18, 9.3625e+17], [-2.8469e+18, 9.3625e+17, 3.44075e+19]], [[1.06e+18, 0.0, 0.0], [0.0, 8.84e+18, 0.0], [0.0, 0.0, 4.07e+19]]), ('BaTi6O13', 1500.0, ['Ba', 'Ti', 'O'], [[3.27125e+18, -3.87875e+18, -1.81405e+19], [-3.87875e+18, 1.3935e+19, 1.0125e+18], [-1.81405e+19, 1.0125e+18, 1.055e+20]], [[4.44e+18, 0.0, 0.0], [0.0, 3.52e+19, 0.0], [0.0, 0.0, 1.62e+20]]), ('BaTi6O13', 1750.0, ['Ba', 'Ti', 'O'], [[8.075e+18, -8.8025e+18, -3.3245e+19], [-8.8025e+18, 3.4525e+19, -2.605e+18], [-3.3245e+19, -2.605e+18, 2.9975e+20]], [[9.82e+18, 0.0, 0.0], [0.0, 7.81e+19, 0.0], [0.0, 0.0, 3.46e+20]]), ('BaTiO3', 750.0, ['Ba', 'Ti', 'O'], [[1.36975e+17, -2.304e+17, -7.6745e+17], [-2.304e+17, 2.115e+17, 5.2375e+17], [-7.6745e+17, 5.2375e+17, 1.6615e+18]], [[2.28e+17, 0.0, 0.0], [0.0, 1.37e+17, 0.0], [0.0, 0.0, 1.38e+18]]), ('BaTiO3', 1000.0, ['Ba', 'Ti', 'O'], [[4.5725e+17, -5.333875e+17, -1.841e+18], [-5.333875e+17, 7.63875e+17, 2.17575e+18], [-1.841e+18, 2.17575e+18, 8.7825e+18]], [[8.98e+17, 0.0, 0.0], [0.0, 7.14e+17, 0.0], [0.0, 0.0, 6.78e+18]]), ('BaTiO3', 1250.0, ['Ba', 'Ti', 'O'], [[3.9075e+18, -4.369375e+18, -1.2993375e+19], [-4.369375e+18, 6.51125e+18, 1.957375e+19], [-1.2993375e+19, 1.957375e+19, 7.76375e+19]], [[6.25e+18, 0.0, 0.0], [0.0, 5.19e+18, 0.0], [0.0, 0.0, 4.04e+19]]), ('BaTiO3', 1500.0, ['Ba', 'Ti', 'O'], [[4.886153846153846e+18, -6.190153846153846e+18, -1.7649115384615383e+19], [-6.190153846153846e+18, 1.3436153846153849e+19, 2.695846153846154e+19], [-1.7649115384615383e+19, 2.695846153846154e+19, 1.0974615384615384e+20]], [[1.51e+19, 0.0, 0.0], [0.0, 1.38e+19, 0.0], [0.0, 0.0, 9.59e+19]]), ('BaTiO3', 1750.0, ['Ba', 'Ti', 'O'], [[1.1872e+19, -1.5372e+19, -3.478e+19], [-1.5372e+19, 2.5986e+19, 4.650625e+19], [-3.478e+19, 4.650625e+19, 2.5929999999999997e+20]], [[2.72e+19, 0.0, 0.0], [0.0, 2.71e+19, 0.0], [0.0, 0.0, 1.87e+20]])]

LTO_ONSAGER_DATA = [('Li2Ti3O7', 1000.0, ['Li', 'Ti', 'O'], [[7e+17, -1.61e+17, 1.81e+17], [-1.61e+17, 7.96e+16, -5.8e+16], [1.81e+17, -5.8e+16, 4.68e+17]], [[4.11e+17, 0.0, 0.0], [0.0, 1.22e+17, 0.0], [0.0, 0.0, 4.48e+17]]), ('Li2Ti3O7', 1250.0, ['Li', 'Ti', 'O'], [[2.55e+18, -1.88e+16, -4.86e+17], [-1.88e+16, 1.33e+17, -2.58e+17], [-4.86e+17, -2.58e+17, 1.45e+18]], [[1.64e+18, 0.0, 0.0], [0.0, 1.47e+17, 0.0], [0.0, 0.0, 6.9e+17]]), ('Li2Ti3O7', 1500.0, ['Li', 'Ti', 'O'], [[1.44e+20, -2.84e+19, -6.6e+18], [-2.84e+19, 5.53e+18, -1.47e+19], [-6.6e+18, -1.47e+19, 3.95e+19]], [[1.08e+20, 0.0, 0.0], [0.0, 1.23e+19, 0.0], [0.0, 0.0, 4.78e+19]]), ('Li2Ti3O7', 1750.0, ['Li', 'Ti', 'O'], [[2.57e+20, -1.4e+19, -1.24e+20], [-1.4e+19, 2.57e+19, -7.71e+19], [-1.24e+20, -7.71e+19, 1.86e+20]], [[2.39e+20, 0.0, 0.0], [0.0, 5.67e+19, 0.0], [0.0, 0.0, 1.98e+20]]), ('Li2Ti6O13', 1000.0, ['Li', 'Ti', 'O'], [[2.93e+19, -3.7e+18, -3.78e+18], [-3.7e+18, 5.43e+17, -3.48e+16], [-3.78e+18, -3.48e+16, 2.15e+18]], [[1.92e+19, 0.0, 0.0], [0.0, 5.1e+17, 0.0], [0.0, 0.0, 1.74e+18]]), ('Li2Ti6O13', 1250.0, ['Li', 'Ti', 'O'], [[5.9e+19, -9.33e+18, -2.9e+18], [-9.33e+18, 1.91e+18, -5.38e+18], [-2.9e+18, -5.38e+18, 1.53e+19]], [[6.02e+19, 0.0, 0.0], [0.0, 7.62e+18, 0.0], [0.0, 0.0, 2.52e+19]]), ('Li2Ti6O13', 1500.0, ['Li', 'Ti', 'O'], [[9.58e+19, -1.43e+19, 9.62e+18], [-1.43e+19, 5.14e+18, -2.1e+19], [9.62e+18, -2.1e+19, 5.66e+19]], [[4.25e+19, 0.0, 0.0], [0.0, 8.48e+18, 0.0], [0.0, 0.0, 7.12e+19]]), ('Li2Ti6O13', 1750.0, ['Li', 'Ti', 'O'], [[1.22e+20, 7.71e+18, -6.68e+19], [7.71e+18, 2.13e+19, -6.17e+19], [-6.68e+19, -6.17e+19, 1.66e+20]], [[9.2e+19, 0.0, 0.0], [0.0, 3.4e+19, 0.0], [0.0, 0.0, 1.89e+20]]), ('Li2TiO3', 1000.0, ['Li', 'Ti', 'O'], [[2.32e+19, -1.14e+18, -3.3e+18], [-1.14e+18, 1.18e+17, 2.61e+17], [-3.3e+18, 2.61e+17, 1.33e+18]], [[7.98e+18, 0.0, 0.0], [0.0, 4.71e+16, 0.0], [0.0, 0.0, 1.66e+17]]), ('Li2TiO3', 1250.0, ['Li', 'Ti', 'O'], [[2.17e+19, -8.55e+17, -1.74e+18], [-8.55e+17, 1.53e+17, 2.63e+17], [-1.74e+18, 2.63e+17, 1.56e+18]], [[1.27e+19, 0.0, 0.0], [0.0, 1.76e+17, 0.0], [0.0, 0.0, 9.05e+17]]), ('Li2TiO3', 1500.0, ['Li', 'Ti', 'O'], [[1.46e+20, -1.73e+19, -2.74e+19], [-1.73e+19, 1.45e+18, 1.9e+18], [-2.74e+19, 1.9e+18, 7.76e+18]], [[4.5e+19, 0.0, 0.0], [0.0, 3.3e+17, 0.0], [0.0, 0.0, 2.91e+18]]), ('Li2TiO3', 1750.0, ['Li', 'Ti', 'O'], [[2.03e+20, -7.37e+18, -3.71e+19], [-7.37e+18, 1.67e+18, 1.46e+18], [-3.71e+19, 1.46e+18, 1.65e+19]], [[9.84e+19, 0.0, 0.0], [0.0, 5.59e+17, 0.0], [0.0, 0.0, 5.83e+18]]), ('Li4Ti5O12', 1000.0, ['Li', 'Ti', 'O'], [[1.86e+19, -1.13e+18, -8.28e+17], [-1.13e+18, 2.03e+17, 9.75e+16], [-8.28e+17, 9.75e+16, 8.56e+17]], [[1.08e+19, 0.0, 0.0], [0.0, 2.78e+17, 0.0], [0.0, 0.0, 3.26e+17]]), ('Li4Ti5O12', 1250.0, ['Li', 'Ti', 'O'], [[1.78e+20, -1.31e+19, -2.12e+19], [-1.31e+19, 1.91e+18, 2.69e+18], [-2.12e+19, 2.69e+18, 8.68e+18]], [[1.52e+20, 0.0, 0.0], [0.0, 7.96e+17, 0.0], [0.0, 0.0, 1.45e+18]]), ('Li4Ti5O12', 1500.0, ['Li', 'Ti', 'O'], [[2.43e+20, -2.03e+19, -6.24e+19], [-2.03e+19, 1.46e+18, 4.63e+18], [-6.24e+19, 4.63e+18, 9.78e+18]], [[1.13e+20, 0.0, 0.0], [0.0, 8.31e+17, 0.0], [0.0, 0.0, 4.94e+17]]), ('Li4Ti5O12', 1750.0, ['Li', 'Ti', 'O'], [[3.43e+20, -1.62e+19, -3.88e+19], [-1.62e+19, 2.89e+18, 3.46e+18], [-3.88e+19, 3.46e+18, 1.54e+19]], [[2.28e+20, 0.0, 0.0], [0.0, 1.95e+18, 0.0], [0.0, 0.0, 2.15e+18]]), ('Li4TiO4', 1000.0, ['Li', 'Ti', 'O'], [[7.38e+18, -3.82e+17, -9.73e+17], [-3.82e+17, 5.57e+16, 3.91e+16], [-9.73e+17, 3.91e+16, 4.85e+17]], [[4.37e+18, 0.0, 0.0], [0.0, 9.24e+16, 0.0], [0.0, 0.0, 2.01e+17]]), ('Li4TiO4', 1250.0, ['Li', 'Ti', 'O'], [[4.35e+19, -2.62e+18, -1.17e+19], [-2.62e+18, 1.6e+17, 7.04e+17], [-1.17e+19, 7.04e+17, 3.05e+18]], [[3.67e+19, 0.0, 0.0], [0.0, 5.45e+16, 0.0], [0.0, 0.0, 1.2e+17]]), ('Li4TiO4', 1500.0, ['Li', 'Ti', 'O'], [[2.24e+21, -1.35e+20, -7.63e+20], [-1.35e+20, 1.16e+19, 2.14e+19], [-7.63e+20, 2.14e+19, 1.87e+20]], [[1.38e+21, 0.0, 0.0], [0.0, 1.25e+19, 0.0], [0.0, 0.0, 9.94e+19]]), ('Li4TiO4', 1750.0, ['Li', 'Ti', 'O'], [[1.03e+21, -6.56e+19, -2.55e+20], [-6.56e+19, 6.41e+18, 1.95e+19], [-2.55e+20, 1.95e+19, 1.07e+20]], [[1.32e+21, 0.0, 0.0], [0.0, 2.09e+18, 0.0], [0.0, 0.0, 2.54e+18]]), ('Li6Ti2O7', 1000.0, ['Li', 'Ti', 'O'], [[8.69e+19, -6.43e+18, -2.07e+19], [-6.43e+18, 4.91e+17, 1.62e+18], [-2.07e+19, 1.62e+18, 7.97e+18]], [[6.15e+19, 0.0, 0.0], [0.0, 9.61e+16, 0.0], [0.0, 0.0, 3.22e+17]]), ('Li6Ti2O7', 1250.0, ['Li', 'Ti', 'O'], [[2.78e+20, -1.48e+19, -5.12e+19], [-1.48e+19, 1.38e+18, 4.12e+18], [-5.12e+19, 4.12e+18, 1.63e+19]], [[1.38e+20, 0.0, 0.0], [0.0, 2.41e+17, 0.0], [0.0, 0.0, 1.81e+18]]), ('Li6Ti2O7', 1500.0, ['Li', 'Ti', 'O'], [[9.78e+20, -4.55e+19, -1.76e+20], [-4.55e+19, 4.17e+18, 1.5e+19], [-1.76e+20, 1.5e+19, 5.52e+19]], [[4.01e+20, 0.0, 0.0], [0.0, 6.65e+17, 0.0], [0.0, 0.0, 5.9e+18]]), ('Li6Ti2O7', 1750.0, ['Li', 'Ti', 'O'], [[8.33e+20, -3.48e+19, -1.38e+20], [-3.48e+19, 4.46e+18, 1.1e+19], [-1.38e+20, 1.1e+19, 5.68e+19]], [[5.09e+20, 0.0, 0.0], [0.0, 1.04e+18, 0.0], [0.0, 0.0, 7.59e+18]]), ('Li8TiO6', 1000.0, ['Li', 'Ti', 'O'], [[3.59e+20, -8.39e+18, -3.95e+19], [-8.39e+18, 9.6e+17, 4.83e+18], [-3.95e+19, 4.83e+18, 2.46e+19]], [[2.21e+20, 0.0, 0.0], [0.0, 2.24e+17, 0.0], [0.0, 0.0, 2.56e+18]]), ('Li8TiO6', 1250.0, ['Li', 'Ti', 'O'], [[2.03e+21, -1.39e+20, -5.55e+20], [-1.39e+20, 8.47e+18, 2.78e+19], [-5.55e+20, 2.78e+19, 1.53e+20]], [[1.07e+21, 0.0, 0.0], [0.0, 4.71e+18, 0.0], [0.0, 0.0, 5.17e+19]]), ('Li8TiO6', 1500.0, ['Li', 'Ti', 'O'], [[1.93e+21, -1.45e+19, -2.94e+20], [-1.45e+19, 9.71e+18, 1.45e+19], [-2.94e+20, 1.45e+19, 1.82e+20]], [[1.83e+21, 0.0, 0.0], [0.0, 1.06e+19, 0.0], [0.0, 0.0, 1.65e+20]]), ('Li8TiO6', 1750.0, ['Li', 'Ti', 'O'], [[4.08e+21, -1.82e+20, -1.24e+21], [-1.82e+20, 1.22e+19, 4.53e+19], [-1.24e+21, 4.53e+19, 4.09e+20]], [[2.32e+21, 0.0, 0.0], [0.0, 1.41e+19, 0.0], [0.0, 0.0, 2.35e+20]])]

BTO_VOLUMES_A3 = {'BaO': 44.25500294484119, 'TiO2': 51.2367304697529, 'Ba2TiO4': 129.27431008570716, 'BaTiO3': 67.97032701923261, 'BaTi2O5': 114.26624425715428, 'Ba6Ti17O40': 823.0486745526687, 'Ba4Ti13O30': 612.5607932639558, 'BaTi4O9': 179.7782166628761, 'Ba2Ti9O20': 383.15772825382254, 'BaTi5O11': 207.82610348268173, 'BaTi6O13': 237.5725554909653}

# Karan & Persson (2026) Chem. Mater. 38, 10644, Fig. 4A-B K_D [cm^2/s] at [1000, 1250, 1500, 1750] K
FERRITE_T_GRID = np.array([1000.0, 1250.0, 1500.0, 1750.0])
KD_YFO_GRID = np.array([2.3e-6, 1.0e-5, 1.8e-5, 2.5e-5])
KD_YIG_GRID = np.array([4.2e-6, 1.2e-5, 2.4e-5, 3.7e-5])
KD_BFO_DATA = {
    "Ba2Fe2O5":  np.array([5.2e-7, 7.2e-6, 2.4e-5, 5.1e-5]),
    "BaFe2O4":   np.array([2.7e-6, 1.7e-5, 3.8e-5, 8.2e-5]),
    "BaFe12O19": np.array([6.5e-5, 1.4e-4, 2.0e-4, 2.7e-4]),
}


def parse_formula(formula):
    return {el: (int(n) if n else 1) for el, n in re.findall(r"([A-Z][a-z]*)(\d*)", formula)}


def galilean_com_regularize(L_raw, L_self, comp, species, masses, charges, eps_floor=0.05):
    """
    Theorem 1: Galilean center-of-mass frame projection
        T_COM = I - c m^T / (m^T c),   L_COM = T_COM L_sym T_COM^T
    followed by minimum linear shrinkage toward the strictly positive-definite
    Nernst-Einstein COM baseline L_NE = T_COM L_self T_COM^T whenever finite-time
    Green-Kubo cross-correlation noise produces a non-PSD eigenvalue on m^perp.
    """
    c = np.array([float(comp[s]) for s in species], dtype=float)
    assert abs(np.dot(charges, c)) < 1e-12, f"Electroneutrality violated: {comp}"
    T_com = np.eye(3) - np.outer(c, masses) / float(np.dot(masses, c))
    L_sym = 0.5 * (L_raw + L_raw.T)
    L_com = T_com @ L_sym @ T_com.T
    L_com = 0.5 * (L_com + L_com.T)
    L_ne = T_com @ L_self @ T_com.T
    L_ne = 0.5 * (L_ne + L_ne.T)

    mh = masses / np.linalg.norm(masses)
    u1 = np.array([1.0, 0.0, 0.0]) - mh[0] * mh
    if np.linalg.norm(u1) < 1e-6:
        u1 = np.array([0.0, 1.0, 0.0]) - mh[1] * mh
    u1 /= np.linalg.norm(u1)
    u2 = np.cross(mh, u1)
    Q = np.column_stack([u1, u2])

    A = Q.T @ L_com @ Q
    B = Q.T @ L_ne @ Q
    vb, ub = np.linalg.eigh(B)
    Bmh = (ub * (vb ** -0.5)) @ ub.T
    M = 0.5 * (Bmh @ A @ Bmh + (Bmh @ A @ Bmh).T)
    mu_min = float(np.linalg.eigvalsh(M)[0])
    alpha = 0.0 if mu_min >= eps_floor else (eps_floor - mu_min) / (1.0 - mu_min)
    L_reg = (1.0 - alpha) * L_com + alpha * L_ne
    L_reg = 0.5 * (L_reg + L_reg.T)
    return L_reg, L_ne, alpha, mu_min, T_com


def ambipolar_tensor(L_phys, z, t_e=0.0):
    """
    Theorem 2: Unified ambipolar effective Onsager tensor for arbitrary electronic
    transference number t_e = L_ee / (L_ee + z^T L_phys z) in [0, 1]:
        L_eff(t_e) = L_phys - (1 - t_e) * (L_phys z)(L_phys z)^T / (z^T L_phys z).
    """
    zLz = float(z @ L_phys @ z)
    return L_phys - (1.0 - t_e) * np.outer(L_phys @ z, L_phys @ z) / zLz


def lower_convex_hull(xs, gs):
    """Lower convex hull for strictly decreasing x[0] > x[1] > ... > x[n-1]."""
    n = len(xs)
    pts = [(xs[i], gs[i], i) for i in range(n - 1, -1, -1)]
    hull = []
    for pt in pts:
        while len(hull) >= 2:
            x1, y1, _ = hull[-2]
            x2, y2, _ = hull[-1]
            x3, y3, _ = pt
            if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) <= 1e-12:
                hull.pop()
            else:
                break
        hull.append(pt)
    return [h[2] for h in reversed(hull)]


def audit_onsager_databases():
    print("=" * 78)
    print("SECTION 1: SECOND-LAW & GALILEAN COM AUDIT OF PUBLISHED ONSAGER DATABASES")
    print("=" * 78)
    stats = {}
    for name, dataset in [("Ba-Ti-O", BTO_ONSAGER_DATA), ("Li-Ti-O", LTO_ONSAGER_DATA)]:
        n_all = len(dataset)
        n_raw_nonpsd_all = 0
        n_cs_viol_all = 0
        max_cs_ratio = 0.0
        max_cs_info = None
        com_res_all = []
        n_ge1000 = 0
        n_raw_nonpsd_ge1000 = 0
        n_com_nonpsd_ge1000 = 0
        max_com_after = 0.0
        max_gauge_err = 0.0

        for formula, T, sp, L_list, Ls_list in dataset:
            L = 0.5 * (np.array(L_list, dtype=float) + np.array(L_list, dtype=float).T)
            Ls = np.array(Ls_list, dtype=float)
            m = np.array([MASSES[s] for s in sp])
            z = np.array([CHARGES[s] for s in sp])
            comp = parse_formula(formula)

            com_res_all.append(np.linalg.norm(m @ L) / (np.linalg.norm(m) * np.linalg.norm(L)))
            eigs = np.linalg.eigvalsh(L)
            if eigs[0] < -1e-6 * eigs[-1]:
                n_raw_nonpsd_all += 1

            viol = False
            for i in range(3):
                for j in range(i + 1, 3):
                    if L[i, i] > 0 and L[j, j] > 0:
                        r = abs(L[i, j]) / math.sqrt(L[i, i] * L[j, j])
                        if r > 1.0:
                            viol = True
                            if r > max_cs_ratio:
                                max_cs_ratio = r
                                max_cs_info = (formula, T, f"{sp[i]}-{sp[j]}", r)
            if viol:
                n_cs_viol_all += 1

            if T >= 1000.0:
                n_ge1000 += 1
                if eigs[0] < -1e-6 * eigs[-1]:
                    n_raw_nonpsd_ge1000 += 1
                L_reg, L_ne, alpha, mu_min, T_com = galilean_com_regularize(L, Ls, comp, sp, m, z)
                if mu_min < 0.0:
                    n_com_nonpsd_ge1000 += 1
                max_com_after = max(max_com_after, np.linalg.norm(m @ L_reg) / np.linalg.norm(L_reg))
                L_amb = ambipolar_tensor(L_reg, z, t_e=0.0)
                max_gauge_err = max(max_gauge_err, np.linalg.norm(L_amb @ z) / max(np.linalg.norm(L_amb), 1e-30))
                eigs_amb = np.linalg.eigvalsh(0.5 * (L_amb + L_amb.T))
                assert abs(eigs_amb[0]) <= 1e-12 * eigs_amb[2] and abs(eigs_amb[1]) <= 1e-12 * eigs_amb[2]
                assert eigs_amb[2] > 0.0

        print(f"  {name} (total N={n_all}):")
        print(f"    Raw non-PSD (lambda_min < 0): {n_raw_nonpsd_all}/{n_all} ({100*n_raw_nonpsd_all/n_all:.1f}%)")
        print(f"    Raw Cauchy-Schwarz violations: {n_cs_viol_all}/{n_all}, worst={max_cs_info}")
        print(f"    Raw COM residual ||m^T L||/(||m||||L||): median={np.median(com_res_all):.3f}, max={np.max(com_res_all):.3f}")
        print(f"    For T>=1000 K (N={n_ge1000}): raw non-PSD={n_raw_nonpsd_ge1000}/{n_ge1000} -> after Galilean COM T_COM: {n_com_nonpsd_ge1000}/{n_ge1000}")
        print(f"    Post-projection invariants: max ||m^T L_reg||/||L_reg|| = {max_com_after:.2e}, max ||L_amb z||/||L_amb|| = {max_gauge_err:.2e}")
        assert max_com_after < 1e-12
        assert max_gauge_err < 1e-12
        stats[name] = (n_raw_nonpsd_all, n_cs_viol_all, n_raw_nonpsd_ge1000, n_com_nonpsd_ge1000)

    assert stats["Ba-Ti-O"] == (14, 10, 13, 1)
    assert stats["Li-Ti-O"] == (11, 9, 11, 2)
    return stats


def verify_ambipolar_transport_and_ferrite_unification():
    print("\n" + "=" * 78)
    print("SECTION 2: AMBIPOLAR WAGNER-ONSAGER TRANSPORT (Ba-Ti-O, Li-Ti-O, FERRITES)")
    print("=" * 78)

    L_hop_fe3o4 = 2.2e22
    zLz_fe3o4 = 4.0 * 3.5e19  # 1.4e20 (1/(eV cm s))
    t_e_ferrite = L_hop_fe3o4 / (L_hop_fe3o4 + zLz_fe3o4)
    print(f"  [Unification] Fe3O4 @ 1500 K (Karan-2026 Fig. 3A): L_hop={L_hop_fe3o4:.1e}, z^T L z~{zLz_fe3o4:.1e} -> t_e = {t_e_ferrite:.4f}")
    assert 0.99 < t_e_ferrite < 1.0

    order_bto = ["BaTi6O13", "BaTi5O11", "Ba2Ti9O20", "BaTi4O9", "Ba4Ti13O30", "Ba6Ti17O40", "BaTi2O5", "BaTiO3", "Ba2TiO4"]
    print("\n  [Ba-Ti-O @ 1250 K] Ambipolar kappa_amb (t_e=0) vs Unscreened (t_e=1) vs Self-NE vs diffusion.py bug:")
    print(f"  {'Phase':11s} {'Ba:Ti':>6s} {'kappa_0':>11s} {'kappa_1':>11s} {'k0/k1':>7s} {'k0/kNE':>7s} {'diff.py_bias':>12s}")
    bto_1250 = {}
    V_fu_bto = BTO_VOLUMES_A3["BaTiO3"]
    V_at_bto = V_fu_bto / 5.0
    for p in order_bto:
        rec = [d for d in BTO_ONSAGER_DATA if d[0] == p and d[1] == 1250.0][0]
        comp = parse_formula(p)
        a, b = comp["Ba"], comp["Ti"]
        xA, xB = a / (a + b), b / (a + b)
        sp = rec[2]
        m = np.array([MASSES[s] for s in sp])
        z = np.array([CHARGES[s] for s in sp])
        c = np.array([float(comp[s]) for s in sp])
        L_reg, L_ne, alpha, _, T_com = galilean_com_regularize(np.array(rec[3]), np.array(rec[4]), comp, sp, m, z)
        assert alpha == 0.0
        w = np.array([xB, -xA, 0.0])
        assert abs(np.dot(w, c)) < 1e-14
        assert np.linalg.norm(T_com.T @ w - w) < 1e-14
        assert np.linalg.norm(T_com.T @ z - z) < 1e-14
        L_amb = ambipolar_tensor(L_reg, z, t_e=0.0)
        L_ne_amb = ambipolar_tensor(L_ne, z, t_e=0.0)
        L_self_amb = ambipolar_tensor(np.array(rec[4]), z, t_e=0.0)
        assert abs(float(w @ L_ne_amb @ w) - float(w @ L_self_amb @ w)) / float(w @ L_self_amb @ w) < 1e-13

        V_cat = (BTO_VOLUMES_A3[p] / (a + b)) * 1e-24
        k0 = V_cat * float(w @ L_amb @ w) / (xA * xB)
        k1 = V_cat * float(w @ L_reg @ w) / (xA * xB)
        k_ne = V_cat * float(w @ L_ne_amb @ w) / (xA * xB)
        k05 = V_cat * float(w @ ambipolar_tensor(L_reg, z, t_e=0.5) @ w) / (xA * xB)
        assert k0 <= k05 + 1e-20 and k05 <= k1 + 1e-20
        nat = a + b + comp["O"]
        V_fu = BTO_VOLUMES_A3[p]
        V_at = V_fu / nat
        bug_bias = (V_fu_bto * V_at_bto) / (V_fu * V_at)
        bto_1250[p] = (k0, k1, k_ne, bug_bias)
        print(f"  {p:11s} {a/b:6.3f} {k0:11.3e} {k1:11.3e} {k0/k1:7.3f} {k0/k_ne:7.3f} {bug_bias:11.3f}x")

    ratio_t1 = bto_1250["BaTi2O5"][1] / bto_1250["BaTiO3"][1]
    ratio_t0 = bto_1250["BaTi2O5"][0] / bto_1250["BaTiO3"][0]
    supp_bto = bto_1250["BaTiO3"][1] / bto_1250["BaTiO3"][0]
    print(f"  -> BaTiO3 ambipolar suppression (k1/k0) = {supp_bto:.3f}x")
    print(f"  -> BaTi2O5/BaTiO3 kinetic ratio: unscreened={ratio_t1:.3f}x -> ambipolar={ratio_t0:.3f}x")
    print(f"  -> rxn-ca/diffusion.py formula-unit volume bug bias on Ba6Ti17O40 vs BaTiO3 = {bto_1250['Ba6Ti17O40'][3]:.3f}x ({1/bto_1250['Ba6Ti17O40'][3]:.1f}x suppression)")
    assert abs(supp_bto - 2.011) < 0.01
    assert abs(ratio_t0 - 2.535) < 0.01
    assert abs(1.0 / bto_1250["Ba6Ti17O40"][3] - 11.63) < 0.2

    print("\n  [Ba-Ti-O 1000-1750 K] Ambipolar Arrhenius Fits for Lambda_amb(T) & kappa_amb(T):")
    bto_arrh = {}
    print(f"  {'Phase':11s} {'k(1000K)':>10s} {'k(1250K)':>10s} {'k(1500K)':>10s} {'k(1750K)':>10s} {'Ea_MD(eV)':>9s} {'R2':>6s}")
    for p in order_bto:
        comp = parse_formula(p)
        a, b = comp["Ba"], comp["Ti"]
        xA, xB = a / (a + b), b / (a + b)
        w = np.array([xB, -xA, 0.0])
        V_cat = (BTO_VOLUMES_A3[p] / (a + b)) * 1e-24
        Ts_fit, lams_fit, ks_all = [], [], []
        for T in [1000.0, 1250.0, 1500.0, 1750.0]:
            rec = [d for d in BTO_ONSAGER_DATA if d[0] == p and d[1] == T][0]
            sp = rec[2]
            m = np.array([MASSES[s] for s in sp])
            z = np.array([CHARGES[s] for s in sp])
            L_reg, _, _, _, _ = galilean_com_regularize(np.array(rec[3]), np.array(rec[4]), comp, sp, m, z)
            lam = float(w @ ambipolar_tensor(L_reg, z, t_e=0.0) @ w)
            ks_all.append(V_cat * lam / (xA * xB))
            if not (p == "Ba4Ti13O30" and T == 1000.0):
                Ts_fit.append(T)
                lams_fit.append(lam)
        invT = 1.0 / np.array(Ts_fit)
        y = np.log(lams_fit)
        sl, ic = np.polyfit(invT, y, 1)
        yp = sl * invT + ic
        r2 = 1.0 - float(np.sum((y - yp) ** 2) / np.sum((y - np.mean(y)) ** 2))
        ea = -sl * KB
        bto_arrh[p] = (math.exp(ic), ea, r2, ks_all)
        print(f"  {p:11s} {ks_all[0]:10.3e} {ks_all[1]:10.3e} {ks_all[2]:10.3e} {ks_all[3]:10.3e} {ea:9.3f} {r2:6.3f}")
    k_b2t = bto_arrh["Ba2TiO4"][3]
    assert k_b2t[0] < k_b2t[1] < k_b2t[2] < k_b2t[3]
    assert bto_arrh["BaTiO3"][2] > 0.995
    assert bto_arrh["BaTi4O9"][2] > 0.997

    print("\n  [Li-Ti-O @ 1250 K] Superionic Ambipolar Selectivity Reversal (G = Lambda / (xA xB) [1/(eV cm s)]):")
    lto_rows = []
    for formula, T, sp, L_list, Ls_list in LTO_ONSAGER_DATA:
        if T != 1250.0:
            continue
        comp = parse_formula(formula)
        a, b = comp["Li"], comp["Ti"]
        nA, nB = a / 2.0, float(b)
        xA, xB = nA / (nA + nB), nB / (nA + nB)
        w = np.array([xB / 2.0, -xA, 0.0])
        m = np.array([MASSES[s] for s in sp])
        z = np.array([CHARGES[s] for s in sp])
        L_reg, L_ne, alpha, _, _ = galilean_com_regularize(np.array(L_list), np.array(Ls_list), comp, sp, m, z)
        G0 = float(w @ ambipolar_tensor(L_reg, z, t_e=0.0) @ w) / (xA * xB)
        G1 = float(w @ L_reg @ w) / (xA * xB)
        G_ne = float(w @ ambipolar_tensor(L_ne, z, t_e=0.0) @ w) / (xA * xB)
        lto_rows.append((a / b, formula, xA, G0, G1, G1 / G0, G_ne, alpha))
    lto_rows.sort()
    print(f"  {'Phase':10s} {'Li:Ti':>6s} {'G_amb(0)':>11s} {'G_unscr(1)':>11s} {'Bias(1/0)':>10s} {'G_NE_amb':>11s} {'alpha':>6s}")
    for r in lto_rows:
        print(f"  {r[1]:10s} {r[0]:6.2f} {r[3]:11.3e} {r[4]:11.3e} {r[5]:9.2f}x {r[6]:11.3e} {r[7]:6.3f}")
    rank_t1 = [r[1] for r in sorted(lto_rows, key=lambda x: -x[4])]
    rank_t0 = [r[1] for r in sorted(lto_rows, key=lambda x: -x[3])]
    lto_map = {r[1]: r for r in lto_rows}
    swing = (lto_map["Li2Ti6O13"][3] / lto_map["Li8TiO6"][3]) / (lto_map["Li2Ti6O13"][4] / lto_map["Li8TiO6"][4])
    print(f"  -> Unscreened (t_e=1) rank: {rank_t1}")
    print(f"  -> Ambipolar  (t_e=0) rank: {rank_t0}")
    print(f"  -> Net Li2Ti6O13 / Li8TiO6 selectivity swing from restoring grad(phi) = {swing:.2f}x")
    assert rank_t1[0] == "Li8TiO6" and rank_t0[0] == "Li2Ti6O13"
    assert abs(lto_map["Li6Ti2O7"][5] - 22.19) < 0.2
    assert abs(lto_map["Li8TiO6"][5] - 10.81) < 0.2
    assert abs(lto_map["Li4Ti5O12"][5] - 7.41) < 0.1
    assert abs(swing - 10.24) < 0.15

    return bto_arrh


def build_microstructural_bridge():
    print("\n" + "=" * 78)
    print("SECTION 3: SCALE II MICROSTRUCTURAL BRIDGE, phi_gb SENSITIVITY & THEOREM 3")
    print("=" * 78)
    sl_yig, ic_yig = np.polyfit(1.0 / FERRITE_T_GRID, np.log(KD_YIG_GRID), 1)
    sl_yfo, ic_yfo = np.polyfit(1.0 / FERRITE_T_GRID, np.log(KD_YFO_GRID), 1)
    KD_yig_1625 = math.exp(ic_yig + sl_yig / 1625.0)
    KD_yfo_1625 = math.exp(ic_yfo + sl_yfo / 1625.0)

    kp_exp_yig_1625 = 1.64e-10  # Buscaglia et al. (1997) Acta Mater. 45, 1213 (1352 C)
    eta_1625 = kp_exp_yig_1625 / KD_yig_1625
    phi_gb = 2.0e-3  # Baseline assumed Hart grain-boundary geometry: 2*(0.5 nm)/(2*250 nm)
    T_f = 3000.0     # Melt-quench temperature in Karan & Persson (2026) Methods p. 10653
    dH_def = -KB * math.log(eta_1625 / phi_gb) / (1.0 / 1625.0 - 1.0 / T_f)

    print(f"  K_D^amorph(Y3Fe5O12, 1625 K) = {KD_yig_1625:.3e} cm^2/s (Ea_MD = {-sl_yig*KB:.3f} eV)")
    print(f"  k_p^exp(Y3Fe5O12, 1625 K)    = {kp_exp_yig_1625:.3e} cm^2/s (Buscaglia 1997)")
    print(f"  eta_micro(1625 K)            = {eta_1625:.3e} (gap = {KD_yig_1625/kp_exp_yig_1625:.3e}x)")
    print(f"  Baseline Hart phi_gb = {phi_gb:.2e}, T_f = {T_f:.0f} K -> dH_def = {dH_def:.4f} eV ({dH_def/EV_PER_KJMOL:.1f} kJ/mol)")

    print("\n  [Sensitivity 3A] Extrapolation sensitivity to assumed grain size d_g / phi_gb (holding Buscaglia 1997 fixed):")
    eta_1273_vals, eta_1030_vals = [], []
    for dg_nm, pgb in [(25.0, 2.0e-2), (250.0, 2.0e-3), (2500.0, 2.0e-4)]:
        dH = -KB * math.log(eta_1625 / pgb) / (1.0 / 1625.0 - 1.0 / T_f)
        e1273 = pgb * math.exp(-dH / KB * (1.0 / 1273.15 - 1.0 / T_f))
        e1030 = pgb * math.exp(-dH / KB * (1.0 / 1030.0 - 1.0 / T_f))
        eta_1273_vals.append(e1273)
        eta_1030_vals.append(e1030)
        print(f"    d_g={dg_nm:6.1f} nm (phi_gb={pgb:.0e}): dH_def={dH:.3f} eV ({dH/EV_PER_KJMOL:5.1f} kJ/mol) | eta(1273K)={e1273:.2e} | eta(1030K)={e1030:.2e}")
    spread_1273 = max(eta_1273_vals) / min(eta_1273_vals)
    spread_1030 = max(eta_1030_vals) / min(eta_1030_vals)
    print(f"  -> 100x span in d_g (25 nm - 2.5 um) shifts eta_micro by {spread_1273:.1f}x at 1273 K and {spread_1030:.0f}x at 1030 K.")
    assert 15.0 < spread_1273 < 17.0
    assert 300.0 < spread_1030 < 360.0

    # Theorem 3: Guaranteed 2-layer planar coexistence for Y2O3 | YFeO3 | Y3Fe5O12 | Fe2O3
    x0, x1, x2, x3 = 1.0, 0.5, 0.375, 0.0
    V_yfo, V_yig = 28.0, 29.6
    c12 = (V_yfo / V_yig) * (x2 - x3) / (x1 - x3)
    c21 = (V_yig / V_yfo) * (x0 - x1) / (x0 - x2)
    assert abs(c12 * c21 - 0.60) < 1e-12 and c12 * c21 < 1.0
    print(f"\n  [Theorem 3] 2-layer coupling: c12={c12:.4f}, c21={c21:.4f}, c12*c21={c12*c21:.4f} < 1 (coexistence guaranteed)")
    for dG_mev in [2.0, 5.0, 10.0, 15.0]:
        g1 = -0.575
        g2 = 0.75 * g1 - 2.5 * (dG_mev / 1000.0)
        s01, s12, s23 = (0 - g1) / (x0 - x1), (g1 - g2) / (x1 - x2), (g2 - 0) / (x2 - x3)
        dmu1_win, dmu1_iso = s01 - s12, abs(g1) / (x1 * (1 - x1))
        dmu2_win, dmu2_iso = s12 - s23, abs(g2) / (x2 * (1 - x2))
        geom1 = ((x0 - x2) / ((x0 - x1) * (x1 - x2))) * (x1 * (1 - x1))
        geom2 = ((x1 - x3) / ((x1 - x2) * (x2 - x3))) * (x2 * (1 - x2))
        k1_int = eta_1625 * KD_yfo_1625 * (dmu1_win / dmu1_iso) * geom1
        k2_int = eta_1625 * KD_yig_1625 * (dmu2_win / dmu2_iso) * geom2
        bq = c12 * k2_int - c21 * k1_int
        rho = (-bq + math.sqrt(bq ** 2 + 4.0 * k2_int * k1_int)) / (2.0 * k2_int)
        k1_app = k1_int - c12 * k2_int * rho
        k2_app = k2_int - c21 * k1_int / rho
        assert k1_app > 0 and k2_app > 0
        assert abs(rho ** 2 - k1_app / k2_app) / (rho ** 2) < 1e-12
        print(f"    dG_hull(YIG)={dG_mev:4.1f} meV/at -> dmu_YIG={dmu2_win:.3f} eV, rho=h_YFO/h_YIG={rho:5.2f}, k1_app={k1_app:.2e}, k2_app={k2_app:.2e}")

    assert abs(dH_def - 1.8071) < 0.01
    return phi_gb, T_f, dH_def, (math.exp(ic_yfo), -sl_yfo * KB), (math.exp(ic_yig), -sl_yig * KB)


def verify_nonisothermal_fourier_law(bto_arrh, phi_gb, T_f, dH_def):
    print("\n" + "=" * 78)
    print("SECTION 4: CLOSED-FORM NON-ISOTHERMAL FOURIER LAW Fo_ramp(beta, T, R0)")
    print("=" * 78)
    zV = BTO_VOLUMES_A3["BaTiO3"] / BTO_VOLUMES_A3["TiO2"]
    F_vc_1 = (zV - zV ** (2.0 / 3.0)) / (2.0 * (zV - 1.0))

    def F_vc(y):
        return (zV - (1.0 + (zV - 1.0) * y) ** (2.0 / 3.0) - (zV - 1.0) * (1.0 - y) ** (2.0 / 3.0)) / (2.0 * (zV - 1.0))

    lam0, ea_md, _, _ = bto_arrh["BaTiO3"]
    V_cat = (BTO_VOLUMES_A3["BaTiO3"] / 2.0) * 1e-24
    dG_cat = 1.195 / 2.0
    kp0 = phi_gb * math.exp(dH_def / (KB * T_f)) * V_cat * lam0 * dG_cat / (0.25 ** 2)
    Ea_eff = ea_md + dH_def

    print(f"  BaTiO3: z_V = {zV:.4f}, F_VC(1; z_V) = {F_vc_1:.5f}, Ea_eff = {Ea_eff:.3f} eV ({Ea_eff/EV_PER_KJMOL:.1f} kJ/mol)")
    print(f"  {'R0(um)':>7s} {'beta(K/m)':>10s} {'T05_ODE':>9s} {'T05_Ana':>9s} {'err(K)':>8s} {'T95_ODE':>9s} {'T95_Ana':>9s} {'err(K)':>8s} {'Rc(1100K)':>10s}")
    max_err_K = 0.0
    t_table = {}
    for R0_um, beta_Km in [(0.1, 10.0), (0.5, 10.0), (2.0, 10.0), (5.0, 10.0), (0.5, 1.0), (0.5, 50.0), (1.0, 20.0)]:
        R0_cm = R0_um * 1e-4
        beta_Ks = beta_Km / 60.0

        def rhs(T, Fo):
            return [kp0 * math.exp(-Ea_eff / (KB * T)) / (beta_Ks * R0_cm ** 2)]

        sol = solve_ivp(rhs, (600.0, 1500.0), [0.0], rtol=1e-9, atol=1e-14, dense_output=True)

        def Fo_ana(T):
            eps = KB * T / Ea_eff
            return (KB * T ** 2 / (beta_Ks * Ea_eff * R0_cm ** 2)) * kp0 * math.exp(-Ea_eff / (KB * T)) * (1.0 - 2.0 * eps + 6.0 * eps ** 2)

        def bisect(fn, target):
            lo, hi = 600.0, 1500.0
            for _ in range(55):
                mid = 0.5 * (lo + hi)
                if fn(mid) < target:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)

        t05_n = bisect(lambda T: sol.sol(T)[0], F_vc(0.05))
        t05_a = bisect(Fo_ana, F_vc(0.05))
        t95_n = bisect(lambda T: sol.sol(T)[0], F_vc(0.95))
        t95_a = bisect(Fo_ana, F_vc(0.95))
        max_err_K = max(max_err_K, abs(t05_a - t05_n), abs(t95_a - t95_n))
        T_ref = 1100.0
        eps_ref = KB * T_ref / Ea_eff
        Rc_cm = math.sqrt((1.0 / F_vc_1) * (KB * T_ref ** 2 / (beta_Ks * Ea_eff)) * kp0 * math.exp(-Ea_eff / (KB * T_ref)) * (1.0 - 2.0 * eps_ref + 6.0 * eps_ref ** 2))
        t_table[(R0_um, beta_Km)] = (t05_n, t95_n, Rc_cm * 1e4)
        print(f"  {R0_um:7.2f} {beta_Km:10.1f} {t05_n:9.2f} {t05_a:9.2f} {t05_a-t05_n:+8.3f} {t95_n:9.2f} {t95_a:9.2f} {t95_a-t95_n:+8.3f} {Rc_cm*1e4:9.3f}um")

    print(f"  -> Max Laplace asymptotic error across 12,500x span of (beta R0^2) = {max_err_K:.4f} K (< 0.1 K)")
    assert max_err_K < 0.10
    assert t_table[(5.0, 10.0)][0] - t_table[(0.1, 10.0)][0] > 195.0
    assert t_table[(0.5, 50.0)][0] - t_table[(0.5, 1.0)][0] > 90.0


def simulate_bto_smooth(
    x_glob, R0_cm, T_of_t, t_span, t_eval, bto_arrh, phi_gb, T_f, dH_def,
    p_tot_atm=1.0, y_co2_furnace=4e-4, carbonate=True, tau_gas=16.0, P_stoich=1280.0,
    init_phases=None, regrind_t=None, gamma_rg=1.0, regrind_mode="scale"
):
    """
    Smooth, normalized Scale III-IV spherical core-shell Valensi-Carter-Wagner-Dybkov
    solver coupled to the Stefan-Maxwell/Darcy porous-bed gas-mole-fraction ODE.
    Supports two regrinding parameterizations:
      - regrind_mode='reset': one-time shell-thickness stripping at t = regrind_t,
          h_eff(t) = max(0, h_k(t) - (1 - gamma_rg)*h_k(t_rg-)), preserving full 1x
          parabolic diffusion impedance for newly grown shells (bounded by sqrt(2) for
          a single midpoint reset without comminution).
      - regrind_mode='scale': permanent post-regrind effective thickness scaling
          h_eff(t) = gamma_rg * h_k(t) for t >= regrind_t (previous formulation,
          combining shell fracture with permanent comminution/contact-area increase).
    """
    names = ["BaO", "Ba2TiO4", "BaTiO3", "BaTi2O5", "TiO2"]
    xs = np.array([1.0, 2.0 / 3.0, 0.5, 1.0 / 3.0, 0.0])
    g_cat_oxide = np.array([0.0, -2.030 / 3.0, -1.195 / 2.0, -1.540 / 3.0, 0.0])
    V_cat = np.array([
        BTO_VOLUMES_A3["BaO"],
        BTO_VOLUMES_A3["Ba2TiO4"] / 3.0,
        BTO_VOLUMES_A3["BaTiO3"] / 2.0,
        BTO_VOLUMES_A3["BaTi2O5"] / 3.0,
        BTO_VOLUMES_A3["TiO2"],
    ]) * 1e-24
    dH_carb = 268.0 * EV_PER_KJMOL
    dS_carb = 0.173 * EV_PER_KJMOL

    V_core0 = (4.0 / 3.0) * math.pi * (R0_cm ** 3)
    if init_phases is None:
        N_B0 = V_core0 / V_cat[4]
        N_A0 = N_B0 * x_glob / (1.0 - x_glob)
        N_init = np.array([N_A0, 0.0, 0.0, 0.0, N_B0], dtype=float)
    else:
        N_tot_ref = V_core0 / V_cat[4] / (1.0 - x_glob)
        N_init = np.array([init_phases.get(nm, 0.0) * N_tot_ref for nm in names], dtype=float)
        N_A0 = max(N_init[0], N_tot_ref * x_glob)
    N_tot = float(np.sum(N_init))
    f_init = N_init / N_tot
    f_A0 = N_A0 / N_tot
    eps_dep = 1e-7
    eps_s = 1e-4
    h_c_cm = 5e-7
    tau_rel = max(tau_gas / P_stoich, 0.5)

    def eta_T(T):
        return phi_gb * math.exp(-dH_def / KB * (1.0 / T - 1.0 / T_f))

    def get_hull_and_radii(f, T, p_co2):
        present = [k for k in range(5) if f[k] > eps_dep]
        if len(present) <= 1:
            return [], g_cat_oxide.copy(), 0.0, {}, {}
        iL, iR = present[0], present[-1]
        g_cur = g_cat_oxide.copy()
        if carbonate:
            dmu_c = max(0.0, dH_carb - T * dS_carb + KB * T * math.log(max(p_co2, 1e-12)))
            g_cur[0] = -dmu_c
        active = [iL + idx for idx in lower_convex_hull(xs[iL : iR + 1], g_cur[iL : iR + 1])]
        N_q = f * N_tot
        r_core = (3.0 * N_q[iR] * V_cat[iR] / (4.0 * math.pi)) ** (1.0 / 3.0)
        r_in_map, r_out_map = {}, {}
        vol_cum = (4.0 / 3.0) * math.pi * (r_core ** 3)
        for m in range(len(active) - 2, 0, -1):
            k = active[m]
            r_in = (3.0 * vol_cum / (4.0 * math.pi)) ** (1.0 / 3.0)
            vol_cum += N_q[k] * V_cat[k]
            r_out = (3.0 * vol_cum / (4.0 * math.pi)) ** (1.0 / 3.0)
            r_in_map[k], r_out_map[k] = r_in, r_out
        return active, g_cur, r_core, r_in_map, r_out_map

    def make_rhs(h_offset=None, h_scale=1.0):
        def rhs(t, y):
            T = T_of_t(t)
            eT = eta_T(T)
            y_co2 = y[5]
            p_co2 = max(y_co2, 1e-10) * p_tot_atm
            f = np.maximum(y[:5], 0.0)
            active, g_cur, r_core, r_in_map, r_out_map = get_hull_and_radii(f, T, p_co2)
            df = np.zeros(5)
            if len(active) > 2:
                slopes = [(g_cur[active[m]] - g_cur[active[m + 1]]) / (xs[active[m]] - xs[active[m + 1]]) for m in range(len(active) - 1)]
                for m in range(1, len(active) - 1):
                    k = active[m]
                    dmu_win = max(0.0, slopes[m - 1] - slopes[m])
                    if dmu_win <= 0.0:
                        continue
                    l0, ea, _, _ = bto_arrh[names[k]]
                    lam_eff = eT * l0 * math.exp(-ea / (KB * T))
                    r_in = max(r_in_map.get(k, r_core), 1e-8)
                    r_out = max(r_out_map.get(k, r_in), r_in)
                    h_raw = r_out - r_in
                    h_k = max(0.0, h_raw - h_offset.get(k, 0.0)) if h_offset is not None else h_raw * h_scale
                    taper = 1.0
                    if m - 1 == 0:
                        taper *= f[active[0]] / (f[active[0]] + 5.0 * eps_dep)
                    if m + 1 == len(active) - 1:
                        taper *= f[active[-1]] / (f[active[-1]] + 5.0 * eps_dep)
                    Qm = taper * (4.0 * math.pi * r_in * r_out / (h_k + h_c_cm)) * lam_eff * dmu_win / N_tot
                    kL, kR = active[m - 1], active[m + 1]
                    kLL, kRR = active[0], active[-1]
                    thL = (f[kL] / (f[kL] + eps_s)) if (m - 1 > 0) else 1.0
                    thR = (f[kR] / (f[kR] + eps_s)) if (m + 1 < len(active) - 1) else 1.0
                    for aL, wL in ((kL, thL), (kLL, 1.0 - thL)):
                        if wL <= 0.0:
                            continue
                        for aR, wR in ((kR, thR), (kRR, 1.0 - thR)):
                            if wR <= 0.0:
                                continue
                            q_sub = wL * wR * Qm
                            dxL, dxR, dxT = xs[aL] - xs[k], xs[k] - xs[aR], xs[aL] - xs[aR]
                            df[k] += (dxT / (dxL * dxR)) * q_sub
                            df[aL] -= (1.0 / dxL) * q_sub
                            df[aR] -= (1.0 / dxR) * q_sub
            if not carbonate or tau_gas <= 0.0:
                dy_g = -(y_co2 - y_co2_furnace) / tau_rel
            else:
                dy_g = (1.0 - y_co2) * (tau_gas / (tau_rel * p_tot_atm)) * max(0.0, -df[0] / f_A0) - (y_co2 - y_co2_furnace) / tau_rel
            return np.append(df, dy_g)
        return rhs

    y0 = np.append(f_init, y_co2_furnace)
    if regrind_t is None or gamma_rg >= 1.0:
        sol = solve_ivp(make_rhs(None, 1.0), t_span, y0, method="Radau", t_eval=t_eval, max_step=120.0, rtol=1e-5, atol=1e-8)
        assert sol.success, f"ODE solver failed: {sol.message}"
        ts_out, y_all = sol.t, sol.y
    else:
        t1 = t_eval[t_eval <= regrind_t]
        t2 = t_eval[t_eval >= regrind_t]
        s1 = solve_ivp(make_rhs(None, 1.0), (t_span[0], regrind_t), y0, method="Radau", t_eval=t1, max_step=120.0, rtol=1e-5, atol=1e-8)
        assert s1.success, f"Pre-regrind ODE failed: {s1.message}"
        y_mid = s1.y[:, -1]
        if regrind_mode == "reset":
            _, _, _, rin_m, rout_m = get_hull_and_radii(np.maximum(y_mid[:5], 0.0), T_of_t(regrind_t), max(y_mid[5], 1e-10) * p_tot_atm)
            h_off = {k: (1.0 - gamma_rg) * (rout_m[k] - rin_m[k]) for k in rin_m}
            s2 = solve_ivp(make_rhs(h_off, 1.0), (regrind_t, t_span[1]), y_mid, method="Radau", t_eval=t2, max_step=120.0, rtol=1e-5, atol=1e-8)
        else:
            s2 = solve_ivp(make_rhs(None, gamma_rg), (regrind_t, t_span[1]), y_mid, method="Radau", t_eval=t2, max_step=120.0, rtol=1e-5, atol=1e-8)
        assert s2.success, f"Post-regrind ODE failed: {s2.message}"
        if len(t1) and len(t2) and abs(t1[-1] - t2[0]) < 1e-9:
            ts_out = np.concatenate([s1.t, s2.t[1:]])
            y_all = np.hstack([s1.y, s2.y[:, 1:]])
        else:
            ts_out = np.concatenate([s1.t, s2.t])
            y_all = np.hstack([s1.y, s2.y])

    f_traj = np.maximum(y_all[:5], 0.0)
    p_traj = np.clip(y_all[5], 0.0, 1.0) * p_tot_atm
    ba_err = float(np.max(np.abs(xs @ f_traj - xs @ f_init)) / (xs @ f_init))
    ti_err = float(np.max(np.abs((1.0 - xs) @ f_traj - (1.0 - xs) @ f_init)) / ((1.0 - xs) @ f_init))
    n_cat = np.array([1.0, 3.0, 2.0, 3.0, 1.0])
    mol_fu = f_traj / n_cat[:, None]
    mol_frac = mol_fu / np.sum(mol_fu, axis=0, keepdims=True)
    h_traj = np.zeros((3, len(ts_out)))
    for it in range(len(ts_out)):
        _, _, _, rin_m, rout_m = get_hull_and_radii(f_traj[:, it], T_of_t(ts_out[it]), p_traj[it])
        for k in (1, 2, 3):
            if k in rin_m:
                h_traj[k - 1, it] = (rout_m[k] - rin_m[k]) * 1e7  # nm
    return ts_out, mol_frac, h_traj, p_traj, ba_err, ti_err


def simulate_bto_psd_coupled_bed(
    R_med_um, sigma_lnR, T_of_t, t_span, t_eval, bto_arrh, phi_gb, T_f, dH_def,
    p_tot_atm=1.0, y_co2_furnace=4e-4, tau_gas=16.0, P_stoich=1280.0, n_quad=7
):
    """
    Coupled polydisperse powder-bed + shared Stefan-Darcy CO2 pore gas ODE:
    n_quad Gauss-Hermite particle size classes coupled to ONE shared bed gas state.
    """
    if sigma_lnR <= 0.0 or n_quad == 1:
        gh_x, gh_w = np.array([0.0]), np.array([1.0])
        n_quad = 1
    else:
        gh_x, gh_w = np.polynomial.hermite.hermgauss(n_quad)
        gh_w = gh_w / math.sqrt(math.pi)
    R_bins = [R_med_um * 1e-4 * math.exp(math.sqrt(2.0) * sigma_lnR * xi) for xi in gh_x]

    names = ["BaO", "Ba2TiO4", "BaTiO3", "BaTi2O5", "TiO2"]
    xs = np.array([1.0, 2.0 / 3.0, 0.5, 1.0 / 3.0, 0.0])
    g_cat_oxide = np.array([0.0, -2.030 / 3.0, -1.195 / 2.0, -1.540 / 3.0, 0.0])
    V_cat = np.array([
        BTO_VOLUMES_A3["BaO"], BTO_VOLUMES_A3["Ba2TiO4"] / 3.0,
        BTO_VOLUMES_A3["BaTiO3"] / 2.0, BTO_VOLUMES_A3["BaTi2O5"] / 3.0,
        BTO_VOLUMES_A3["TiO2"],
    ]) * 1e-24
    dH_carb = 268.0 * EV_PER_KJMOL
    dS_carb = 0.173 * EV_PER_KJMOL
    h_c_cm = 5e-7
    tau_rel = max(tau_gas / P_stoich, 1.0)

    N_A0_bins = [(4.0 / 3.0) * math.pi * (R_cm ** 3) / V_cat[4] for R_cm in R_bins]
    y0 = np.zeros(5 * n_quad + 1)
    for q in range(n_quad):
        y0[5 * q + 0] = 0.5
        y0[5 * q + 4] = 0.5
    y0[-1] = y_co2_furnace
    eps_dep = 1e-7
    eps_s = 1e-4

    S = lil_matrix((5 * n_quad + 1, 5 * n_quad + 1), dtype=int)
    for q in range(n_quad):
        S[5 * q : 5 * q + 5, 5 * q : 5 * q + 5] = 1
        S[5 * q : 5 * q + 5, -1] = 1
        S[-1, 5 * q : 5 * q + 5] = 1
    S[-1, -1] = 1
    S = S.tocsc()

    l0_arr = [0.0, bto_arrh["Ba2TiO4"][0], bto_arrh["BaTiO3"][0], bto_arrh["BaTi2O5"][0], 0.0]
    ea_arr = [0.0, bto_arrh["Ba2TiO4"][1], bto_arrh["BaTiO3"][1], bto_arrh["BaTi2O5"][1], 0.0]
    c_sph = 3.0 / (4.0 * math.pi)
    f4pi = 4.0 * math.pi

    def rhs(t, y):
        T = T_of_t(t)
        eT = phi_gb * math.exp(-dH_def / KB * (1.0 / T - 1.0 / T_f))
        lam_T = [
            0.0,
            eT * l0_arr[1] * math.exp(-ea_arr[1] / (KB * T)),
            eT * l0_arr[2] * math.exp(-ea_arr[2] / (KB * T)),
            eT * l0_arr[3] * math.exp(-ea_arr[3] / (KB * T)),
            0.0,
        ]
        y_co2 = y[-1]
        p_co2 = max(y_co2, 1e-10) * p_tot_atm
        dmu_c = max(0.0, dH_carb - T * dS_carb + KB * T * math.log(max(p_co2, 1e-12)))
        g_cur = g_cat_oxide.copy()
        g_cur[0] = -dmu_c

        dy = np.zeros_like(y)
        r_co2_bed = 0.0
        for q in range(n_quad):
            f = np.maximum(y[5 * q : 5 * q + 5], 0.0)
            present = [k for k in range(5) if f[k] > eps_dep]
            if len(present) <= 1:
                continue
            iL, iR = present[0], present[-1]
            active = [iL + idx for idx in lower_convex_hull(xs[iL : iR + 1], g_cur[iL : iR + 1])]
            if len(active) <= 2:
                continue
            N_tot_q = 2.0 * N_A0_bins[q]
            N_q = f * N_tot_q
            vol_cum = N_q[iR] * V_cat[iR]
            r_core = (c_sph * vol_cum) ** (1.0 / 3.0)
            r_in_map, r_out_map = {}, {}
            for m in range(len(active) - 2, 0, -1):
                k = active[m]
                r_in = (c_sph * vol_cum) ** (1.0 / 3.0)
                vol_cum += N_q[k] * V_cat[k]
                r_out = (c_sph * vol_cum) ** (1.0 / 3.0)
                r_in_map[k], r_out_map[k] = r_in, r_out

            slopes = [(g_cur[active[m]] - g_cur[active[m + 1]]) / (xs[active[m]] - xs[active[m + 1]]) for m in range(len(active) - 1)]
            df = np.zeros(5)
            for m in range(1, len(active) - 1):
                k = active[m]
                dmu_win = slopes[m - 1] - slopes[m]
                if dmu_win <= 0.0:
                    continue
                r_in = max(r_in_map.get(k, r_core), 1e-8)
                r_out = max(r_out_map.get(k, r_in), r_in)
                taper = 1.0
                if m - 1 == 0:
                    taper *= f[active[0]] / (f[active[0]] + 5.0 * eps_dep)
                if m + 1 == len(active) - 1:
                    taper *= f[active[-1]] / (f[active[-1]] + 5.0 * eps_dep)
                Qm = taper * (f4pi * r_in * r_out / ((r_out - r_in) + h_c_cm)) * lam_T[k] * dmu_win / N_tot_q
                kL, kR = active[m - 1], active[m + 1]
                kLL, kRR = active[0], active[-1]
                thL = (f[kL] / (f[kL] + eps_s)) if (m - 1 > 0) else 1.0
                thR = (f[kR] / (f[kR] + eps_s)) if (m + 1 < len(active) - 1) else 1.0
                for aL, wL in ((kL, thL), (kLL, 1.0 - thL)):
                    if wL <= 0.0:
                        continue
                    for aR, wR in ((kR, thR), (kRR, 1.0 - thR)):
                        if wR <= 0.0:
                            continue
                        q_sub = wL * wR * Qm
                        dxL, dxR, dxT = xs[aL] - xs[k], xs[k] - xs[aR], xs[aL] - xs[aR]
                        df[k] += (dxT / (dxL * dxR)) * q_sub
                        df[aL] -= (1.0 / dxL) * q_sub
                        df[aR] -= (1.0 / dxR) * q_sub
            dy[5 * q : 5 * q + 5] = df
            if df[0] < 0.0:
                r_co2_bed += gh_w[q] * (-df[0] / 0.5)

        dy[-1] = (1.0 - y_co2) * (tau_gas / (tau_rel * p_tot_atm)) * r_co2_bed - (y_co2 - y_co2_furnace) / tau_rel
        return dy

    sol = solve_ivp(rhs, t_span, y0, method="BDF", jac_sparsity=S, t_eval=t_eval, max_step=120.0, rtol=1e-4, atol=1e-7)
    assert sol.success, f"PSD bed solver failed: {sol.message}"
    n_cat = np.array([1.0, 3.0, 2.0, 3.0, 1.0])
    mf_ens = np.zeros((5, len(sol.t)))
    for q in range(n_quad):
        fq = np.maximum(sol.y[5 * q : 5 * q + 5], 0.0)
        mol_fu = fq / n_cat[:, None]
        mf_q = mol_fu / np.sum(mol_fu, axis=0, keepdims=True)
        mf_ens += gh_w[q] * mf_q
    p_traj = np.clip(sol.y[-1], 0.0, 1.0) * p_tot_atm
    return sol.t, mf_ens, p_traj


def verify_bto_mcdermott_and_scenarios(bto_arrh, phi_gb, T_f, dH_def):
    print("\n" + "=" * 78)
    print("SECTION 5: Ba-Ti-O CO2 BOUNDARY, MCDERMOTT EXPT. 1 TEST & SENSITIVITY STUDIES")
    print("=" * 78)

    # 5A. Closed-form Ba2TiO4 thermodynamic CO2-suppression boundary p_CO2^crit(T)
    dH_carb = 268.0 * EV_PER_KJMOL
    dS_carb = 0.173 * EV_PER_KJMOL
    dG_bto_to_b2t = 0.835  # eV = |G_fu(Ba2TiO4) - G_fu(BaTiO3)| from McDermott 2023 Table 4
    print("  [5A. Closed-form CO2 phase-suppression boundary p_CO2^crit(T) for Ba2TiO4]:")
    pcrit = {}
    for T in [950.0, 973.15, 1000.0, 1030.0, 1050.0, 1095.0, 1173.15, 1273.15]:
        p = math.exp((dG_bto_to_b2t - (dH_carb - T * dS_carb)) / (KB * T))
        peq = math.exp(-(dH_carb - T * dS_carb) / (KB * T))
        pcrit[T] = p
        print(f"    T = {T:7.2f} K ({T-273.15:6.1f} C): p_CO2^crit = {p:8.4f} atm | p_CO2^eq(BaCO3) = {peq:.3e} atm")
    assert 0.17 < pcrit[1000.0] < 0.18
    assert 0.33 < pcrit[1030.0] < 0.35
    assert pcrit[1273.15] > 20.0  # 22.21 atm >> 0.33 atm vacuum capillary!

    # 5B. Independent porous-bed transport calculation of P_stoich and tau_gas
    V_baco3_cm3 = 197.34 / 4.286   # 46.04 cm^3/mol
    V_tio2_cm3 = 79.87 / 3.89      # 20.53 cm^3/mol
    c_baco3_0 = 1.0 / ((V_baco3_cm3 + V_tio2_cm3) * 1e-6)  # 1.502e4 mol/m^3 solid
    eps_bed = 0.50
    T_ref = 1030.0
    P_stoich_calc = R_GAS_ATM * T_ref * ((1.0 - eps_bed) / eps_bed) * c_baco3_0
    D_mol_1030 = 1.6e-5 * ((T_ref / 298.15) ** 1.75)  # Chapman-Enskog CO2-air @ 1 atm, 1030 K
    v_bar_co2 = math.sqrt(8.0 * R_GAS * T_ref / (math.pi * 0.04401))
    D_kn_05um = (2.0 / 3.0) * 0.5e-6 * v_bar_co2      # Knudsen in 0.5 um pore radius
    D_eff_bed = (eps_bed / 3.0) / (1.0 / D_mol_1030 + 1.0 / D_kn_05um)  # tortuosity = 3
    tau_open_05mm = R_GAS_ATM * T_ref * (0.5e-3 ** 2) * (1.0 - eps_bed) * c_baco3_0 / 1.0e-5
    tau_open_5mm = R_GAS_ATM * T_ref * (5.0e-3 ** 2) * (1.0 - eps_bed) * c_baco3_0 / 1.0e-5
    tau_cap_1e5 = R_GAS_ATM * T_ref * (10.0e-3 ** 2) * (1.0 - eps_bed) * c_baco3_0 / 1.0e-5
    tau_cap_1e6 = R_GAS_ATM * T_ref * (10.0e-3 ** 2) * (1.0 - eps_bed) * c_baco3_0 / 1.0e-6
    print(f"\n  [5B. Independent Porous-Bed Gas Transport Estimates at {T_ref:.0f} K (eps={eps_bed})]:")
    print(f"    c_BaCO3^0 = {c_baco3_0:.3e} mol/m^3 -> P_stoich = {P_stoich_calc:.0f} atm (vs 1280 atm in solver)")
    print(f"    D_mol(1 atm)={D_mol_1030:.2e} m^2/s, D_Kn(r_p=0.5 um)={D_kn_05um:.2e} m^2/s -> Bosanquet D_eff={D_eff_bed:.2e} m^2/s")
    print(f"    tau_gas: open 0.5 mm (D_eff=1e-5) = {tau_open_05mm:.1f} atm*s | open 5 mm = {tau_open_5mm:.0f} atm*s")
    print(f"    tau_gas: 10 mm capillary (no Darcy sweep): D_eff=1e-5 -> {tau_cap_1e5:.0f} atm*s | D_eff=1e-6 -> {tau_cap_1e6:.0f} atm*s")
    assert 1200.0 < P_stoich_calc < 1350.0

    # 5C. DIRECT COMPARISON AGAINST MCDERMOTT 2023 EXPT. 1 (1000 C, 60 min isothermal, unsealed capillary under pulled vacuum P_tot=0.33 atm)
    # Experimental benchmark (McDermott 2023 Figs. 6a, 7a):
    #   Largely incomplete at 1000 C (60 min): P ~ 54 mol% unreacted BaCO3+TiO2,
    #   T ~ 18-25 mol% BaTiO3, I ~ 18-24 mol% BaTi2O5, 0 mol% Ba2TiO4 across 189-1025 C.
    print("\n  [5C. DIRECT TEST VS. MCDERMOTT 2023 EXPT. 1 (WITHDRAWAL OF PREVIOUS MATCH CLAIM)]:")
    print("    Expt. 1 actual conditions: gradient furnace (~60 min isothermal at each T up to 1000-1025 C),")
    print("    unsealed 0.9 mm ID capillary under pulled vacuum (P_gage = -20 in Hg -> P_tot = 0.33 atm).")
    print("    Expt. 1 observed (Figs. 6a, 7a): Prec ~ 54%, BaTiO3 ~ 18-25%, BaTi2O5 ~ 18-24%, Ba2TiO4 = 0%.")
    t_60 = np.linspace(0.0, 3600.0, 61)

    # Gradient-furnace T-profile scan at baseline R0=1.5 um and coarse R0=10 um under pulled vacuum (tau=16 vs 6e4)
    cache_1000 = {}
    for R0_um in [1.5, 10.0]:
        for gas_lbl, tgas in [("Pulled vacuum open (P=0.33 atm, tau=16)", 16.0), ("Plugged capillary upper bound (P=0.33 atm, tau=6e4)", 6e4)]:
            print(f"\n    Gradient-furnace 60-min isothermal scan: R0={R0_um:.1f} um, {gas_lbl}")
            print(f"    {'T(C)':>6s} {'T(K)':>7s} {'Prec%':>7s} {'BaTiO3%':>8s} {'BaTi2O5%':>9s} {'Ba2TiO4%':>9s} {'max_pCO2':>9s}")
            for T_C in [700, 757, 800, 850, 900, 950, 1000]:
                T_K = T_C + 273.15
                _, mf, _, pt, berr, terr = simulate_bto_smooth(
                    0.5, R0_um * 1e-4, lambda t, TK=T_K: TK, (0.0, 3600.0), t_60,
                    bto_arrh, phi_gb, T_f, dH_def, p_tot_atm=0.33, y_co2_furnace=4e-4, carbonate=True, tau_gas=tgas
                )
                assert berr < 1e-12 and terr < 1e-12
                if T_C == 1000:
                    cache_1000[(tgas, R0_um)] = (mf, pt)
                print(f"    {T_C:6d} {T_K:7.1f} {(mf[0,-1]+mf[4,-1])*100:7.1f} {mf[2,-1]*100:8.1f} {mf[3,-1]*100:9.1f} {mf[1,-1]*100:9.1f} {np.max(pt):9.4f}")

    # Sweep R0 at T = 1000 C (1273.15 K), 60 min hold, pulled vacuum (tau=16 and tau=6e4) + PSD at 1000 C
    print("\n    1000 C (1273.15 K) 60-min isothermal particle-size sweep under pulled vacuum (P_tot = 0.33 atm):")
    res_1000 = {}
    for tgas, glbl in [(16.0, "tau=16"), (6e4, "tau=6e4")]:
        print(f"    -- {glbl} --")
        for R0_um in [0.5, 1.0, 1.5, 3.0, 5.0, 10.0, 20.0]:
            if (tgas, R0_um) in cache_1000:
                mf, pt = cache_1000[(tgas, R0_um)]
            else:
                _, mf, _, pt, _, _ = simulate_bto_smooth(
                    0.5, R0_um * 1e-4, lambda t: 1273.15, (0.0, 3600.0), t_60,
                    bto_arrh, phi_gb, T_f, dH_def, p_tot_atm=0.33, y_co2_furnace=4e-4, carbonate=True, tau_gas=tgas
                )
            prec = (mf[0, -1] + mf[4, -1]) * 100.0
            res_1000[(tgas, R0_um)] = (prec, mf[2, -1] * 100.0, mf[3, -1] * 100.0, mf[1, -1] * 100.0, np.max(mf[1]) * 100.0)
            print(f"      R0={R0_um:4.1f} um: Prec={prec:5.1f}% | BaTiO3={mf[2,-1]*100:5.1f}% | BaTi2O5={mf[3,-1]*100:5.1f}% | Ba2TiO4={mf[1,-1]*100:5.1f}% (pk {np.max(mf[1])*100:4.1f}%) | max_pCO2={np.max(pt):.3f}")

    # Assert quantitative mismatch proving previous McDermott Expt. 1 match claim must be withdrawn:
    # 1. At baseline R0=1.5 um, model predicts 100% completion (vs ~54% unreacted precursors in Expt. 1)
    assert res_1000[(16.0, 1.5)][1] > 99.0 and res_1000[(6e4, 1.5)][1] > 99.0
    # 2. Even at coarse R0=10-20 um where conversion is incomplete, model still forms >=7% Ba2TiO4
    #    (absent in Expt. 1) and at 20 um underpredicts BaTiO3 (<5% vs ~18-25% in Expt. 1)
    assert res_1000[(16.0, 10.0)][3] > 30.0 and res_1000[(6e4, 10.0)][3] > 25.0
    assert res_1000[(16.0, 20.0)][1] < 5.0 and res_1000[(6e4, 20.0)][3] > 5.0

    print("\n    1000 C (1273.15 K) 60-min PSD sweep (sigma_lnR=0.7, P_tot=0.33 atm, tau=16):")
    for Rmed in [1.5, 5.0, 10.0, 15.0]:
        _, mf, _ = simulate_bto_psd_coupled_bed(
            Rmed, 0.7, lambda t: 1273.15, (0.0, 3600.0), t_60,
            bto_arrh, phi_gb, T_f, dH_def, p_tot_atm=0.33, y_co2_furnace=4e-4, tau_gas=16.0, n_quad=7
        )
        print(f"      R_med={Rmed:4.1f} um: Prec={(mf[0,-1]+mf[4,-1])*100:5.1f}% | BaTiO3={mf[2,-1]*100:5.1f}% | BaTi2O5={mf[3,-1]*100:5.1f}% | Ba2TiO4={mf[1,-1]*100:5.1f}% (pk {np.max(mf[1])*100:4.1f}%)")
        if Rmed == 1.5:
            assert mf[2, -1] * 100.0 > 90.0  # Strongly overpredicts completion vs Expt. 1
        if Rmed >= 10.0:
            assert mf[1, -1] * 100.0 > 15.0  # Persistent Ba2TiO4 absent in Expt. 1

    # 5D. ILLUSTRATIVE SCENARIO 1: Monodisperse open-air ramp & 1030 K tau_gas sensitivity study
    def T_1A(t):
        return min(1300.0, 800.0 + (10.0 / 60.0) * t)

    t_ev_1A = np.linspace(0.0, 10200.0, 205)
    ts, mf, hs, pt, ba_e, ti_e = simulate_bto_smooth(
        0.5, 0.5e-4, T_1A, (0.0, 10200.0), t_ev_1A, bto_arrh, phi_gb, T_f, dH_def,
        p_tot_atm=1.0, y_co2_furnace=4e-4, carbonate=True, tau_gas=16.0
    )
    idx_on = int(np.argmax((mf[1] + mf[2] + mf[3]) > 0.05))
    T_on = T_1A(ts[idx_on])
    print(f"\n  [5D. Illustrative Scenario 1A] 1:1 BaCO3+TiO2 open air (assumed R0=0.5 um, 10 K/min -> 1300 K, tau_gas=16):")
    print(f"    Conservation error: Ba={ba_e:.2e}, Ti={ti_e:.2e}")
    print(f"    Onset T (5% prod) = {T_on:.1f} K, peak p_CO2 = {np.max(pt):.4f} atm")
    print(f"    Peak Ba2TiO4 = {np.max(mf[1])*100:.1f} mol% (peak h = {np.max(hs[0]):.1f} nm)")
    print(f"    Peak BaTi2O5 = {np.max(mf[3])*100:.1f} mol% (peak h = {np.max(hs[2]):.1f} nm)")
    print(f"    Final BaTiO3 (1300 K) = {mf[2,-1]*100:.1f} mol%")
    assert ba_e < 1e-12 and ti_e < 1e-12 and mf[2, -1] > 0.99

    print("\n  [5D. Sensitivity Study 1B] Illustrative isothermal 1030 K (757 C, 60 min, assumed R0=1.0 um) — tau_gas sweep:")
    print("    (Note: 1030 K is inside the narrow T<=1050 K window where p_CO2^crit = 0.340 atm; NOT McDermott Expt. 1's 1000 C!)")
    t_iso = np.linspace(0.0, 3600.0, 61)
    b2t_1030 = {}
    for ptot in [0.33, 1.0]:
        print(f"    -- P_tot = {ptot:.2f} atm --")
        for tgas in [1.0, 16.0, 100.0, 1000.0, 6000.0, 60000.0, 100000.0]:
            _, mf_i, _, pt_i, _, _ = simulate_bto_smooth(
                0.5, 1.0e-4, lambda t: 1030.0, (0.0, 3600.0), t_iso, bto_arrh, phi_gb, T_f, dH_def,
                p_tot_atm=ptot, y_co2_furnace=4e-4 / ptot, carbonate=True, tau_gas=tgas
            )
            pk_b2t = float(np.max(mf_i[1]) * 100.0)
            b2t_1030[(ptot, tgas)] = pk_b2t
            print(f"      tau_gas={tgas:8.0f} atm*s: max_pCO2={np.max(pt_i):.4f} atm | peak Ba2TiO4={pk_b2t:5.1f}% | peak BaTi2O5={np.max(mf_i[3])*100:5.1f}% | final BaTiO3={mf_i[2,-1]*100:5.1f}%")
    _, mf_co2, _, pt_co2, _, _ = simulate_bto_smooth(
        0.5, 1.0e-4, lambda t: 1030.0, (0.0, 3600.0), t_iso, bto_arrh, phi_gb, T_f, dH_def,
        p_tot_atm=1.0, y_co2_furnace=1.0, carbonate=True, tau_gas=16.0
    )
    print(f"    -- Flowing 1.0 atm pure CO2 (y_furnace=1.0, tau_gas=16): max_pCO2={np.max(pt_co2):.4f} atm | peak Ba2TiO4={np.max(mf_co2[1])*100:5.1f}% | peak BaTi2O5={np.max(mf_co2[3])*100:5.1f}%")
    assert b2t_1030[(0.33, 1.0)] > b2t_1030[(0.33, 16.0)] > b2t_1030[(0.33, 6000.0)] > b2t_1030[(0.33, 60000.0)]
    assert float(np.max(mf_co2[1])) == 0.0

    # 5E. ILLUSTRATIVE SCENARIO 2: Coupled PSD Bed Sensitivity Study (10 K/min 800->1273 K, hold to 150 min)
    print("\n  [5E. Sensitivity Study 1C] Illustrative Coupled PSD Bed (10 K/min 800->1273 K, hold to 150 min):")
    t_psd = np.linspace(0.0, 9000.0, 151)
    it_67 = int(np.argmin(np.abs(t_psd - 67.0 * 60.0)))

    def T_1C(t):
        return min(1273.0, 800.0 + (10.0 / 60.0) * t)

    print("    -- Particle-size & width sensitivity in open air (P_tot=1 atm, tau_gas=16) --")
    psd_sweep = {}
    ref_open_row = None
    for Rmed, sig in [(0.5, 0.0), (1.5, 0.0), (1.5, 0.3), (1.5, 0.7), (1.5, 1.0), (3.0, 0.7), (5.0, 0.7)]:
        _, mf_e, p_e = simulate_bto_psd_coupled_bed(
            Rmed, sig, T_1C, (0.0, 9000.0), t_psd, bto_arrh, phi_gb, T_f, dH_def,
            p_tot_atm=1.0, y_co2_furnace=4e-4, tau_gas=16.0, n_quad=(1 if sig == 0.0 else 7)
        )
        psd_sweep[(Rmed, sig)] = (float(np.max(mf_e[1]) * 100), float(mf_e[2, it_67] * 100), float(mf_e[2, -1] * 100))
        if (Rmed, sig) == (1.5, 0.7):
            ref_open_row = (np.max(p_e), np.max(mf_e[1]) * 100, np.max(mf_e[3]) * 100, mf_e[2, it_67] * 100, mf_e[2, -1] * 100)
        print(f"      R_med={Rmed:4.1f} um, sig={sig:3.1f}: pk_Ba2TiO4={np.max(mf_e[1])*100:5.1f}% | pk_BaTi2O5={np.max(mf_e[3])*100:5.1f}% | @67m BTO={mf_e[2,it_67]*100:5.1f}% (BT2={mf_e[3,it_67]*100:4.1f}%, B2T={mf_e[1,it_67]*100:4.1f}%) | @150m BTO={mf_e[2,-1]*100:5.1f}%")
    assert psd_sweep[(0.5, 0.0)][0] - psd_sweep[(1.5, 1.0)][0] > 18.0
    assert psd_sweep[(0.5, 0.0)][1] - psd_sweep[(5.0, 0.7)][1] > 50.0

    print("    -- Atmosphere comparison at reference illustrative PSD (R_med=1.5 um, sig=0.7) --")
    print(f"      {'Open air (P=1 atm, tau=16)':44s}: max_pCO2={ref_open_row[0]:.3f} | pk_B2T={ref_open_row[1]:4.1f}% | pk_BT2={ref_open_row[2]:4.1f}% | @67m BTO={ref_open_row[3]:4.1f}% | @150m BTO={ref_open_row[4]:4.1f}%")
    for lbl, ptot, yfurn, tgas in [
        ("High-retention vacuum (P=0.33 atm, tau=6e4)", 0.33, 4e-4 / 0.33, 6e4),
        ("Flowing 1 atm CO2 (tau=16)", 1.0, 1.0, 16.0),
    ]:
        _, mf_e, p_e = simulate_bto_psd_coupled_bed(
            1.5, 0.7, T_1C, (0.0, 9000.0), t_psd, bto_arrh, phi_gb, T_f, dH_def,
            p_tot_atm=ptot, y_co2_furnace=yfurn, tau_gas=tgas, n_quad=7
        )
        print(f"      {lbl:44s}: max_pCO2={np.max(p_e):.3f} | pk_B2T={np.max(mf_e[1])*100:4.1f}% | pk_BT2={np.max(mf_e[3])*100:4.1f}% | @67m BTO={mf_e[2,it_67]*100:4.1f}% | @150m BTO={mf_e[2,-1]*100:4.1f}%")

    # 5F. ILLUSTRATIVE SCENARIOS 3-5: Precursor switch, 1:2 stoichiometry, and Regrinding Sensitivity (reset vs scale)
    t_rg = np.linspace(0.0, 7200.0, 121)
    _, mf_ex3, _, _, b_ex3, t_ex3 = simulate_bto_smooth(
        0.5, 1.5e-4, lambda t: 1200.0, (0.0, 7200.0), t_rg, bto_arrh, phi_gb, T_f, dH_def,
        carbonate=False, tau_gas=0.0, init_phases={"Ba2TiO4": 0.75, "TiO2": 0.25}
    )
    _, mf_zhu, _, _, _, _ = simulate_bto_smooth(
        1.0 / 3.0, 0.5e-4, lambda t: 1200.0 if t < 3600 else (1300.0 if t < 7200 else 1400.0),
        (0.0, 10800.0), np.linspace(0.0, 10800.0, 121), bto_arrh, phi_gb, T_f, dH_def,
        carbonate=True, tau_gas=16.0
    )
    print(f"\n  [5F. Illustrative Scenarios 1D-1F]")
    print(f"    Scenario 1D (Precursor switch Ba2TiO4+TiO2, assumed R0=1.5 um, 1200 K, 2 h): final BaTiO3={mf_ex3[2,-1]*100:.1f}%, transient peak BaTi2O5={np.max(mf_ex3[3])*100:.1f}% (cons err={max(b_ex3,t_ex3):.2e})")
    print(f"    Scenario 1E (1:2 stoichiometry, assumed R0=0.5 um, 1200->1300->1400 K): final BaTi2O5={mf_zhu[3,-1]*100:.1f}%")
    assert mf_zhu[3, -1] > 0.99 and mf_ex3[2, -1] > 0.99 and b_ex3 < 1e-12 and t_ex3 < 1e-12

    print("    Scenario 1F (Illustrative BaTiO3 Regrinding Sensitivity: 1:1, assumed R0=3.0 um, 1200 K, 2 h, regrind @ 1 h):")
    bto_rg = {}
    for mode in ["reset", "scale"]:
        print(f"      -- Mode: {mode} --")
        for grg in [1.00, 0.50, 0.25, 0.10, 0.05, 0.01]:
            _, mf_r, _, _, berr, terr = simulate_bto_smooth(
                0.5, 3.0e-4, lambda t: 1200.0, (0.0, 7200.0), t_rg, bto_arrh, phi_gb, T_f, dH_def,
                carbonate=True, tau_gas=16.0, regrind_t=3600.0, gamma_rg=grg, regrind_mode=mode
            )
            assert berr < 1e-12 and terr < 1e-12
            bto_rg[(mode, grg)] = float(mf_r[2, -1] * 100.0)
            gain = mf_r[2, -1] * 100.0 - bto_rg[(mode, 1.00)]
            print(f"        gamma_rg={grg:4.2f}: BaTiO3={mf_r[2,-1]*100:5.1f}% ({gain:+5.1f} pp), Ba2TiO4={mf_r[1,-1]*100:4.1f}%, BaTi2O5={mf_r[3,-1]*100:4.1f}%")
    assert bto_rg[("reset", 0.05)] < bto_rg[("scale", 0.05)] - 10.0  # Reset bounded well below permanent 20x scaling


def verify_ferrite_protocols(phi_gb, T_f, dH_def, yfo_arrh_pair, yig_arrh_pair):
    print("\n" + "=" * 78)
    print("SECTION 6: REDOX-ACTIVE FERRITES (O2 REDOX, Y-Fe-O, Ba-Fe-O & REGRIND BOUND)")
    print("=" * 78)

    def eta_T(T):
        return phi_gb * math.exp(-dH_def / KB * (1.0 / T - 1.0 / T_f))

    # 6A. Open-O2 hematite/magnetite redox boundary: 6 Fe2O3 <-> 4 Fe3O4 + O2 (NIST-JANAF)
    dH_red = 478000.0
    dS_red = 274.0
    print("  [6A. Open-O2 Redox Crossover T_redox(p_O2) for 6 Fe2O3 <-> 4 Fe3O4 + O2]:")
    t_red = {}
    for atm_name, p_o2 in [("Pure O2 (1.0 atm)", 1.0), ("Air (0.21 atm)", 0.21), ("Argon (1e-4 atm)", 1e-4)]:
        Tr = dH_red / (dS_red - R_GAS * math.log(p_o2))
        t_red[atm_name] = Tr
        print(f"    {atm_name:20s}: T_redox = {Tr:.1f} K ({Tr-273.15:.0f} C)")
    assert 1650.0 < t_red["Air (0.21 atm)"] < 1680.0
    assert t_red["Pure O2 (1.0 atm)"] > t_red["Air (0.21 atm)"] > t_red["Argon (1e-4 atm)"]

    # 6B. Y-Fe-O 3:5 powder synthesis (illustrative R0=1 um)
    def run_yfo(R0_cm, T_of_t, t_span, t_eval):
        names = ["Y2O3", "YFeO3", "Y3Fe5O12", "Fe2O3"]
        xs = np.array([1.0, 0.5, 0.375, 0.0])
        g1 = -0.575
        g2 = 0.75 * g1 - 2.5 * 0.005
        g_cat = np.array([0.0, g1, g2, 0.0])
        V_cat = np.array([37.4, 28.0, 29.6, 25.1]) * 1e-24
        arrh_map = {"YFeO3": yfo_arrh_pair, "Y3Fe5O12": yig_arrh_pair}
        lam_map = {}
        for k in (1, 2):
            k0, ea = arrh_map[names[k]]
            xk = xs[k]
            lam_map[names[k]] = (k0 * (xk * (1.0 - xk)) ** 2 / (V_cat[k] * abs(g_cat[k])), ea)
        V_core0 = (4.0 / 3.0) * math.pi * (R0_cm ** 3)
        N_B0 = V_core0 / V_cat[3]
        N_A0 = N_B0 * 0.375 / 0.625
        N_init = np.array([N_A0, 0.0, 0.0, N_B0], dtype=float)
        N_tot = float(np.sum(N_init))
        eps_dep = 1e-7 * N_tot
        h_c_cm = 5e-7

        def rhs(t, N_vec):
            T = T_of_t(t)
            eT = eta_T(T)
            N = np.maximum(N_vec, 0.0)
            present = [k for k in range(4) if N[k] > eps_dep]
            if len(present) <= 1:
                return np.zeros(4)
            iL, iR = present[0], present[-1]
            active = [iL + idx for idx in lower_convex_hull(xs[iL : iR + 1], g_cat[iL : iR + 1])]
            if len(active) <= 2:
                return np.zeros(4)
            r_core = (3.0 * N[iR] * V_cat[iR] / (4.0 * math.pi)) ** (1.0 / 3.0)
            r_in_map, r_out_map = {}, {}
            vol_cum = (4.0 / 3.0) * math.pi * (r_core ** 3)
            for m in range(len(active) - 2, 0, -1):
                k = active[m]
                r_in = (3.0 * vol_cum / (4.0 * math.pi)) ** (1.0 / 3.0)
                vol_cum += N[k] * V_cat[k]
                r_out = (3.0 * vol_cum / (4.0 * math.pi)) ** (1.0 / 3.0)
                r_in_map[k], r_out_map[k] = r_in, r_out
            dN = np.zeros(4)
            for _ in range(3):
                if len(active) <= 2:
                    return np.zeros(4)
                slopes = [(g_cat[active[m]] - g_cat[active[m + 1]]) / (xs[active[m]] - xs[active[m + 1]]) for m in range(len(active) - 1)]
                Q = np.zeros(len(active))
                for m in range(1, len(active) - 1):
                    k = active[m]
                    dmu_win = max(0.0, slopes[m - 1] - slopes[m])
                    l0, ea = lam_map[names[k]]
                    lam_eff = eT * l0 * math.exp(-ea / (KB * T))
                    r_in = max(r_in_map.get(k, r_core), 1e-8)
                    r_out = max(r_out_map.get(k, r_in), r_in)
                    taper = 1.0
                    if m - 1 == 0:
                        taper *= N[active[0]] / (N[active[0]] + 5.0 * eps_dep)
                    if m + 1 == len(active) - 1:
                        taper *= N[active[-1]] / (N[active[-1]] + 5.0 * eps_dep)
                    Q[m] = taper * (4.0 * math.pi * r_in * r_out / ((r_out - r_in) + h_c_cm)) * lam_eff * dmu_win
                dN = np.zeros(4)
                for m in range(1, len(active) - 1):
                    kL, k, kR = active[m - 1], active[m], active[m + 1]
                    dxL, dxR, dxT = xs[kL] - xs[k], xs[k] - xs[kR], xs[kL] - xs[kR]
                    dN[k] += (dxT / (dxL * dxR)) * Q[m]
                    dN[kL] -= (1.0 / dxL) * Q[m]
                    dN[kR] -= (1.0 / dxR) * Q[m]
                bad = [m for m in range(1, len(active) - 1) if N[active[m]] <= 2.0 * eps_dep and dN[active[m]] < 0.0]
                if not bad:
                    break
                for m_rm in reversed(bad):
                    active.pop(m_rm)
            return dN

        sol = solve_ivp(rhs, t_span, N_init, method="Radau", t_eval=t_eval, rtol=1e-7, atol=1e-13 * N_tot)
        assert sol.success, f"Y-Fe-O ODE failed: {sol.message}"
        N_traj = np.maximum(sol.y, 0.0)
        y_err = float(np.max(np.abs(xs @ N_traj - xs @ N_init)) / (xs @ N_init))
        mw_cat = np.array([225.81 / 2.0, 192.75 / 2.0, 737.94 / 8.0, 159.69 / 2.0])
        wt = N_traj * mw_cat[:, None]
        wt /= np.sum(wt, axis=0, keepdims=True)
        return sol.t, wt, y_err

    def T_yig_ramp(t):
        return min(1650.0, 1000.0 + (10.0 / 60.0) * t)

    ts_y, wt_y, y_err = run_yfo(1.0e-4, T_yig_ramp, (0.0, 7500.0), np.linspace(0.0, 7500.0, 151))
    pk_yfo = float(np.max(wt_y[1]) * 100.0)
    T_pk_yfo = T_yig_ramp(ts_y[int(np.argmax(wt_y[1]))])
    print(f"\n  [6B. Y-Fe-O 3:5 Synthesis] Illustrative R0=1 um, 10 K/min 1000->1650 K (cons err={y_err:.2e}):")
    print(f"    First product: YFeO3 (peak {pk_yfo:.1f} wt% at T={T_pk_yfo:.0f} K) -> Final Y3Fe5O12={wt_y[2,-1]*100:.1f} wt%")
    assert y_err < 1e-12 and pk_yfo > 60.0 and wt_y[2, -1] > 0.99

    # 6C. Ba-Fe-O across 1:1, 1:2, 1:12 stoichiometries + Regrinding Sensitivity & Parabolic sqrt(2) Bound
    bfo_arrh = {}
    for p, arr in KD_BFO_DATA.items():
        sl, ic = np.polyfit(1.0 / FERRITE_T_GRID, np.log(arr), 1)
        bfo_arrh[p] = (math.exp(ic), -sl * KB)

    def run_bfo(x_glob, R0_cm, T_of_t, t_span, t_eval, regrind_t=None, gamma_rg=1.0, regrind_mode="scale"):
        names = ["BaO", "Ba2Fe2O5", "BaFe2O4", "BaFe12O19", "Fe2O3"]
        xs = np.array([1.0, 0.5, 1.0 / 3.0, 1.0 / 13.0, 0.0])
        g_cat = np.array([0.0, -0.495, -0.488, -0.123, 0.0])
        V_cat = np.array([44.3, 36.0, 34.5, 26.7, 25.1]) * 1e-24
        lam_bfo = {}
        for k in (1, 2, 3):
            k0, ea = bfo_arrh[names[k]]
            xk = xs[k]
            lam_bfo[names[k]] = (k0 * (xk * (1.0 - xk)) ** 2 / (V_cat[k] * abs(g_cat[k])), ea)
        V_core0 = (4.0 / 3.0) * math.pi * (R0_cm ** 3)
        N_B0 = V_core0 / V_cat[4]
        N_A0 = N_B0 * x_glob / (1.0 - x_glob)
        N_init = np.array([N_A0, 0.0, 0.0, 0.0, N_B0], dtype=float)
        N_tot = float(np.sum(N_init))
        eps_dep = 1e-7 * N_tot
        eps_s = 1e-4 * N_tot
        h_c_cm = 5e-7

        def get_radii(N):
            present = [k for k in range(5) if N[k] > eps_dep]
            if len(present) <= 1:
                return [], 0.0, {}, {}
            iL, iR = present[0], present[-1]
            active = [iL + idx for idx in lower_convex_hull(xs[iL : iR + 1], g_cat[iL : iR + 1])]
            r_core = (3.0 * N[iR] * V_cat[iR] / (4.0 * math.pi)) ** (1.0 / 3.0)
            r_in_map, r_out_map = {}, {}
            vol_cum = (4.0 / 3.0) * math.pi * (r_core ** 3)
            for m in range(len(active) - 2, 0, -1):
                k = active[m]
                r_in = (3.0 * vol_cum / (4.0 * math.pi)) ** (1.0 / 3.0)
                vol_cum += N[k] * V_cat[k]
                r_out = (3.0 * vol_cum / (4.0 * math.pi)) ** (1.0 / 3.0)
                r_in_map[k], r_out_map[k] = r_in, r_out
            return active, r_core, r_in_map, r_out_map

        def make_rhs(h_off=None, h_scale=1.0):
            def rhs(t, N_vec):
                T = T_of_t(t)
                eT = eta_T(T)
                N = np.maximum(N_vec, 0.0)
                active, r_core, r_in_map, r_out_map = get_radii(N)
                if len(active) <= 2:
                    return np.zeros(5)
                slopes = [(g_cat[active[m]] - g_cat[active[m + 1]]) / (xs[active[m]] - xs[active[m + 1]]) for m in range(len(active) - 1)]
                dN = np.zeros(5)
                for m in range(1, len(active) - 1):
                    k = active[m]
                    dmu_win = max(0.0, slopes[m - 1] - slopes[m])
                    if dmu_win <= 0.0:
                        continue
                    l0, ea = lam_bfo[names[k]]
                    lam_eff = eT * l0 * math.exp(-ea / (KB * T))
                    r_in = max(r_in_map.get(k, r_core), 1e-8)
                    r_out = max(r_out_map.get(k, r_in), r_in)
                    h_raw = r_out - r_in
                    h_k = max(0.0, h_raw - h_off.get(k, 0.0)) if h_off is not None else h_raw * h_scale
                    taper = 1.0
                    if m - 1 == 0:
                        taper *= N[active[0]] / (N[active[0]] + 5.0 * eps_dep)
                    if m + 1 == len(active) - 1:
                        taper *= N[active[-1]] / (N[active[-1]] + 5.0 * eps_dep)
                    Qm = taper * (4.0 * math.pi * r_in * r_out / (h_k + h_c_cm)) * lam_eff * dmu_win
                    kL, kR = active[m - 1], active[m + 1]
                    kLL, kRR = active[0], active[-1]
                    thL = (N[kL] / (N[kL] + eps_s)) if (m - 1 > 0) else 1.0
                    thR = (N[kR] / (N[kR] + eps_s)) if (m + 1 < len(active) - 1) else 1.0
                    for aL, wL in ((kL, thL), (kLL, 1.0 - thL)):
                        if wL <= 0.0:
                            continue
                        for aR, wR in ((kR, thR), (kRR, 1.0 - thR)):
                            if wR <= 0.0:
                                continue
                            q_sub = wL * wR * Qm
                            dxL, dxR, dxT = xs[aL] - xs[k], xs[k] - xs[aR], xs[aL] - xs[aR]
                            dN[k] += (dxT / (dxL * dxR)) * q_sub
                            dN[aL] -= (1.0 / dxL) * q_sub
                            dN[aR] -= (1.0 / dxR) * q_sub
                return dN
            return rhs

        if regrind_t is None or gamma_rg >= 1.0:
            sol = solve_ivp(make_rhs(None, 1.0), t_span, N_init, method="Radau", t_eval=t_eval, max_step=60.0, rtol=1e-7, atol=1e-12 * N_tot)
            assert sol.success, f"Ba-Fe-O ODE failed: {sol.message}"
            ts_out, N_traj = sol.t, np.maximum(sol.y, 0.0)
        else:
            t1 = t_eval[t_eval <= regrind_t]
            t2 = t_eval[t_eval >= regrind_t]
            s1 = solve_ivp(make_rhs(None, 1.0), (t_span[0], regrind_t), N_init, method="Radau", t_eval=t1, max_step=60.0, rtol=1e-7, atol=1e-12 * N_tot)
            assert s1.success
            N_mid = np.maximum(s1.y[:, -1], 0.0)
            if regrind_mode == "reset":
                _, _, rin_m, rout_m = get_radii(N_mid)
                h_off = {k: (1.0 - gamma_rg) * (rout_m[k] - rin_m[k]) for k in rin_m}
                s2 = solve_ivp(make_rhs(h_off, 1.0), (regrind_t, t_span[1]), N_mid, method="Radau", t_eval=t2, max_step=60.0, rtol=1e-7, atol=1e-12 * N_tot)
            else:
                s2 = solve_ivp(make_rhs(None, gamma_rg), (regrind_t, t_span[1]), N_mid, method="Radau", t_eval=t2, max_step=60.0, rtol=1e-7, atol=1e-12 * N_tot)
            assert s2.success
            ts_out = np.concatenate([s1.t, s2.t[1:]])
            N_traj = np.maximum(np.hstack([s1.y, s2.y[:, 1:]]), 0.0)

        ba_err = float(np.max(np.abs(xs @ N_traj - xs @ N_init)) / (xs @ N_init))
        mw_cat = np.array([153.33 / 1.0, 466.34 / 4.0, 313.02 / 3.0, 1111.46 / 13.0, 159.69 / 2.0])
        wt = N_traj * mw_cat[:, None]
        wt /= np.sum(wt, axis=0, keepdims=True)
        return ts_out, wt, ba_err

    def T_bfo(t):
        return min(1400.0, 900.0 + (10.0 / 60.0) * t)

    t_bfo_ev = np.linspace(0.0, 7200.0, 181)
    print("\n  [6C. Ba-Fe-O Kinetic First-Phase Selection Across 3 Stoichiometries] (10 K/min 900->1400 K, hold to 120 min):")
    for lbl, xg, target_idx, R0 in [
        ("Ba:Fe=1:1 (target Ba2Fe2O5)", 0.5, 1, 0.5e-4),
        ("Ba:Fe=1:2 (target BaFe2O4)", 1.0 / 3.0, 2, 0.5e-4),
        ("Ba:Fe=1:12 (target BaFe12O19)", 1.0 / 13.0, 3, 1.0e-4),
    ]:
        ts, wf, berr = run_bfo(xg, R0, T_bfo, (0.0, 7200.0), t_bfo_ev)
        first_p = None
        for it in range(len(ts)):
            for k, nm in [(1, "Ba2Fe2O5"), (2, "BaFe2O4"), (3, "BaFe12O19")]:
                if wf[k, it] > 0.05:
                    first_p = (nm, T_bfo(ts[it]))
                    break
            if first_p:
                break
        print(f"    {lbl:32s}: first(>5%)={first_p[0]} @ {first_p[1]:.0f} K | peak BaFe12O19={np.max(wf[3])*100:5.1f}%, BaFe2O4={np.max(wf[2])*100:5.1f}% | final target={wf[target_idx,-1]*100:5.1f}% (err={berr:.1e})")
        assert first_p[0] == "BaFe12O19"
        assert wf[target_idx, -1] > 0.99
        assert berr < 1e-12

    # 6D. Illustrative BaFe12O19 Regrinding Sensitivity & Parabolic sqrt(2) Upper Bound
    t_4h = np.linspace(0.0, 14400.0, 121)
    print("\n  [6D. Illustrative BaFe12O19 Regrinding Sensitivity & Parabolic sqrt(2) Bound] (1:12, assumed R0=5 um, 1100 K, 4 h, regrind @ 2 h):")
    bfo_rg = {}
    for mode in ["reset", "scale"]:
        print(f"    -- Mode: {mode} --")
        for grg in [1.00, 0.50, 0.25, 0.10, 0.05, 0.01]:
            _, wf_r, berr = run_bfo(1.0 / 13.0, 5.0e-4, lambda t: 1100.0, (0.0, 14400.0), t_4h, regrind_t=7200.0, gamma_rg=grg, regrind_mode=mode)
            assert berr < 1e-12
            val = float(wf_r[3, -1] * 100.0)
            bfo_rg[(mode, grg)] = val
            ratio = val / bfo_rg[(mode, 1.00)]
            print(f"      gamma_rg={grg:4.2f}: BaFe12O19={val:5.1f} wt% ({ratio:.2f}x), BaFe2O4={wf_r[2,-1]*100:4.1f} wt%, Fe2O3={wf_r[4,-1]*100:4.1f} wt%")
    reset_boost = bfo_rg[("reset", 0.01)] / bfo_rg[("reset", 1.00)]
    scale_boost_05 = bfo_rg[("scale", 0.05)] / bfo_rg[("scale", 1.00)]
    print(f"  -> Pure shell-reset boost (gamma_rg=0.01): {reset_boost:.3f}x <= sqrt(2) = {math.sqrt(2.0):.3f}x (parabolic bound!)")
    print(f"  -> Permanent thickness-scaling boost (gamma_rg=0.05): {scale_boost_05:.2f}x (requires effective comminution/area multiplication)")
    assert reset_boost <= math.sqrt(2.0) + 0.02
    assert abs(scale_boost_05 - 3.33) < 0.05


def main():
    t0 = time.time()
    audit_onsager_databases()
    bto_arrh = verify_ambipolar_transport_and_ferrite_unification()
    phi_gb, T_f, dH_def, yfo_pair, yig_pair = build_microstructural_bridge()
    verify_nonisothermal_fourier_law(bto_arrh, phi_gb, T_f, dH_def)
    verify_bto_mcdermott_and_scenarios(bto_arrh, phi_gb, T_f, dH_def)
    verify_ferrite_protocols(phi_gb, T_f, dH_def, yfo_pair, yig_pair)
    print("\n" + "=" * 78)
    print(f"ALL MULTISCALE VERIFICATIONS, SENSITIVITY STUDIES & ASSERTIONS PASSED in {time.time() - t0:.2f} s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
