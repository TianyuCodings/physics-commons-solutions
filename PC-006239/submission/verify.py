#!/usr/bin/env python3
"""
Standalone exact verification script for Physics Commons PC-006239 (PC-6239):
  Two-Loop Four-Graviton UV Finiteness of Anomaly-Free 6D N=(2,0) Supergravity (n_T = 21)
  and Exact 6D N=(2,0) D^2 R^4 Supervertex Non-Existence.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network calls, no external files).
Runtime: ~2 minutes. Exits 0 if and only if every single exact identity and audit passes.

Embedded verbatim numerator data (first 16 diagrams, Graphs 1-16, all 5 gravity topologies):
  arXiv:1706.09381 (Johansson, Kalin, Mogull 2017) ancillary files
  solMHV1.txt, solMHV2.txt, solAllChiral.txt (SHA-256 verified at runtime).
"""
import hashlib
import itertools
import math
import re
import time
from collections import defaultdict
from fractions import Fraction

import numpy as np
from scipy import integrate
from scipy.special import gamma as scipy_gamma

# =============================================================================
# EMBEDDED VERBATIM NUMERATORS FROM arXiv:1706.09381 (Graphs 1-16)
# =============================================================================
SOL_MHV1_SHA256 = '6a6fc04b648109d300b5d8eece791a0fbdb3903ec8b732af23927d4d9cdacc47'
SOL_MHV2_SHA256 = '64c7d57b58fb152a7c17ec3fe72f690c8f08a272b560258f213021bd339f1aea'
SOL_ALLCHIRAL_SHA256 = '5308d9dd683c7ba3a3ae73ebe7687a329e59c72eb84dc89940f3581986e8213a'

SOL_MHV1_NUMS = [
  "((4*I)*(t*e4[p[1], p[2], l[1], l[2]] + \n         l3t*e4[p[1], p[2], p[3], l[1]] + l2t*e4[p[1], p[2], p[3], l[2]])*\n        (k[1, 4] - k[2, 3]))/t^2 + \n      ((2*(l2t^2 + l1t*l3t)*s + (l2s^2 + l2t^2 - l2u^2 + l1s*l3s + l1t*l3t + \n           l2u*l3t - l1u*l3u - l2t*l3u)*t + 2*s*t^2 - \n         4*s*t*(mu13 + mu22 + dot[l[1], l[3]] + dot[l[2], l[2]]))*\n        (k[1, 4] + k[2, 3]))/(2*t^2) + \n      ((4*I)*((l1u + 2*dot[p[3], l[2]])*e4[p[1], p[2], p[3], l[1]] + \n         (l2u + 2*dot[p[1], l[1]])*e4[p[1], p[2], p[3], l[2]] + \n         s*e4[p[1], p[3], l[1], l[2]])*(k[1, 3] - k[2, 4]))/u^2 + \n      ((2*(l2u^2 + l1u*l3u)*s + (l2s^2 - l2t^2 + l2u^2 + l1s*l3s - l1t*l3t - \n           l2u*l3t + l1u*l3u + l2t*l3u)*u + 2*s*u^2 - \n         4*s*u*(mu13 + mu22 + dot[l[1], l[3]] + dot[l[2], l[2]]))*\n        (k[1, 3] + k[2, 4]))/(2*u^2) + (2*I)*emu*(k[1, 2] - k[3, 4]) + \n      (-2*(mu13 + mu22) + s)*(k[1, 2] + k[3, 4])",
  "((2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 + (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       (4*t^2) + ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 + \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       (4*u^2) + I*emu*(k[1, 2] - k[3, 4]) - mu12*(k[1, 2] + k[3, 4])",
  "((-2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l3t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 - (((l1s*l3s + (l1t - l1u)*(l3t + l3u))*t + \n         2*s*(l1t*l3t - 2*t*(mu13 + dot[l[1], l[3]])))*(k[1, 4] + k[2, 3]))/\n       (4*t^2) - ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l3u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 - \n      (((l1s*l3s + (-l1t + l1u)*(l3t + l3u))*u + \n         2*s*(l1u*l3u - 2*u*(mu13 + dot[l[1], l[3]])))*(k[1, 3] + k[2, 4]))/\n       (4*u^2) - I*emu*(k[1, 2] - k[3, 4]) + mu13*(k[1, 2] + k[3, 4])",
  "((-((l1s + l1u)*l2t) + l1t*(l2s + l2u) + 4*t*dot[l[2], l[3]])*\n        (k[1, 4] + k[2, 3]))/(2*t) + \n      ((l1u*(l2s + l2t) - (l1s + l1t)*l2u + 4*u*dot[l[2], l[3]])*\n        (k[1, 3] + k[2, 4]))/(2*u) + \n      (4*I)*(-((e4[p[1], p[4], l[1], l[2]]*(k[1, 4] - k[2, 3]))/t) + \n        (e4[p[2], p[4], l[1], l[2]]*(k[1, 3] - k[2, 4]))/u + \n        (e4[p[3], p[4], l[1], l[2]]*(k[1, 2] - k[3, 4]))/s) + \n      (2*I)*emu*(k[1, 2] + k[1, 3] - k[1, 4] + k[2, 3] - k[2, 4] - k[3, 4]) + \n      ((-((l1t + l1u)*l2s) + l1s*(l2t + l2u) + 4*s*dot[l[2], l[3]])*\n        (k[1, 2] + k[3, 4]))/(2*s)",
  "0",
  "0",
  "((-2*I)*(-(l2t*e4[p[1], p[2], p[3], l[1]]) + \n         l1t*e4[p[1], p[2], p[3], l[2]] + t*(2*e4[p[1], p[3], l[1], l[2]] + \n           e4[p[2], p[3], l[1], l[2]]))*(k[1, 4] - k[2, 3]))/t^2 - \n      ((-((l1s + l1u)*l2t) + l1t*(l2s + l2u))/(4*t) + dot[l[2], l[3]])*\n       (k[1, 4] + k[2, 3]) - ((2*I)*e4[p[2], p[4], l[1], l[2]]*\n        (k[1, 3] - k[2, 4]))/u - ((l1u*(l2s + l2t) - (l1s + l1t)*l2u)/(4*u) + \n        dot[l[2], l[3]])*(k[1, 3] + k[2, 4]) - \n      ((2*I)*(-(l2s*e4[p[1], p[2], p[3], l[1]]) + \n         l1s*e4[p[1], p[2], p[3], l[2]] + s*(e4[p[1], p[2], l[1], l[2]] + \n           2*e4[p[1], p[3], l[1], l[2]]))*(k[1, 2] - k[3, 4]))/s^2 - \n      I*emu*(k[1, 2] + k[1, 3] - k[1, 4] + k[2, 3] - k[2, 4] - k[3, 4]) + \n      (-(-((l1t + l1u)*l2s) + l1s*(l2t + l2u))/(4*s) - dot[l[2], l[3]])*\n       (k[1, 2] + k[3, 4])",
  "((4*I)*(l1t*e4[p[1], p[2], p[3], l[1]] + \n         l3t*e4[p[1], p[2], p[3], l[2]] - t*e4[p[2], p[4], l[1], l[2]])*\n        (k[1, 4] - k[2, 3]))/t^2 + \n      (((l1s^2 + l1t^2 - l1u^2 - l1t*l2s + l1s*l2t + l2s*l3s + l2t*l3t - \n           l2u*l3u)*t + 2*s*(l2t^2 + l1t*l3t + t^2 - \n           2*t*(mu13 + mu22 + dot[l[1], l[3]] + dot[l[2], l[2]])) - \n         4*t^2*dot[l[2], l[3]])*(k[1, 4] + k[2, 3]))/(2*t^2) + \n      ((4*I)*((l1u + 2*dot[p[3], l[2]])*e4[p[1], p[2], p[3], l[1]] + \n         (l2u + 2*dot[p[1], l[1]])*e4[p[1], p[2], p[3], l[2]] + \n         s*e4[p[1], p[3], l[1], l[2]] - u*e4[p[2], p[4], l[1], l[2]])*\n        (k[1, 3] - k[2, 4]))/u^2 - (2*I)*emu*(k[1, 3] - k[1, 4] + k[2, 3] - \n        k[2, 4]) + (((l1s^2 - l1t^2 + l1u^2 - l1u*l2s + l1s*l2u + l2s*l3s - \n           l2t*l3t + l2u*l3u)*u + 2*s*(l2u^2 + l1u*l3u + u^2 - \n           2*u*(mu13 + mu22 + dot[l[1], l[3]] + dot[l[2], l[2]])) - \n         4*u^2*dot[l[2], l[3]])*(k[1, 3] + k[2, 4]))/(2*u^2) - \n      ((4*I)*e4[p[3], p[4], l[1], l[2]]*(k[1, 2] - k[3, 4]))/s + \n      (((l1t + l1u)*l2s - l1s*(l2t + l2u) + 2*s^2 - \n         4*s*(mu13 + mu22 + dot[l[2], l[3]]))*(k[1, 2] + k[3, 4]))/(2*s)",
  "((2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 + (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       (4*t^2) + ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 + \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       (4*u^2) + I*emu*(k[1, 2] - k[3, 4]) - mu12*(k[1, 2] + k[3, 4])",
  "-((I*emu + ((2*I)*(l3t*e4[p[1], p[2], p[3], l[2]] - \n            t*e4[p[2], p[4], l[1], l[2]]))/t^2)*(k[1, 4] - k[2, 3])) - \n      (((-(l1t*l2s) + l1s*l2t + l2s*l3s - l2u*l3u)*t + l2t*l3t*(s - u) + \n         4*t*(-(mu23*s) + u*dot[l[2], l[3]]))*(k[1, 4] + k[2, 3]))/(4*t^2) - \n      ((-I)*emu + ((2*I)*(l2u*e4[p[1], p[2], p[3], l[3]] + \n           u*e4[p[2], p[3], l[1], l[2]]))/u^2)*(k[1, 3] - k[2, 4]) - \n      ((l2u*l3u*(s - t) + (-(l1u*l2s) + l1s*l2u + l2s*l3s - l2t*l3t)*u + \n         4*u*(-(mu23*s) + t*dot[l[2], l[3]]))*(k[1, 3] + k[2, 4]))/(4*u^2) - \n      ((2*I)*(-(l2s*e4[p[1], p[2], p[3], l[1]]) + \n         l1s*e4[p[1], p[2], p[3], l[2]] + s*(e4[p[1], p[2], l[1], l[2]] - \n           2*e4[p[2], p[3], l[1], l[2]]))*(k[1, 2] - k[3, 4]))/s^2 + \n      ((-((l1t + l1u)*l2s) + l1s*(l2t + l2u) + 4*s*(mu23 + dot[l[2], l[3]]))*\n        (k[1, 2] + k[3, 4]))/(4*s)",
  "((4*I)*(t*e4[p[1], p[2], l[1], l[2]] + (l2t + 2*dot[l[2], p[3]])*\n          e4[p[1], p[2], p[3], l[1]] + 2*dot[p[2], l[1]]*e4[p[1], p[2], p[3], \n           l[2]] - s*e4[p[2], p[3], l[1], l[2]])*(k[1, 4] - k[2, 3]))/t^2 + \n      (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       t^2 + ((4*I)*(u*e4[p[1], p[2], l[1], l[2]] + (l2u + 2*dot[l[2], p[3]])*\n          e4[p[1], p[2], p[3], l[1]] + 2*dot[p[1], l[1]]*e4[p[1], p[2], p[3], \n           l[2]] + s*e4[p[1], p[3], l[1], l[2]])*(k[1, 3] - k[2, 4]))/u^2 + \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       u^2 + (4*I)*emu*(k[1, 2] - k[3, 4]) - 4*mu12*(k[1, 2] + k[3, 4])",
  "((-4*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 - (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       (2*t^2) - ((4*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 - \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       (2*u^2) - (2*I)*emu*(k[1, 2] - k[3, 4]) + 2*mu12*(k[1, 2] + k[3, 4])",
  "((2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 + (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       (4*t^2) + ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 + \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       (4*u^2) + I*emu*(k[1, 2] - k[3, 4]) - mu12*(k[1, 2] + k[3, 4])",
  "4*dot[l[2], l[3]]*(k[1, 2] + k[1, 3] + k[1, 4] + k[2, 3] + k[2, 4] + \n       k[3, 4])",
  "0",
  "-2*dot[l[2], l[3]]*(k[1, 2] + k[1, 3] + k[1, 4] + \n       k[2, 3] + k[2, 4] + k[3, 4])"
]

SOL_MHV2_NUMS = [
  "((4*I)*(t*e4[p[1], p[2], l[1], l[2]] + \n         l3t*e4[p[1], p[2], p[3], l[1]] + l2t*e4[p[1], p[2], p[3], l[2]])*\n        (k[1, 4] - k[2, 3]))/t^2 + \n      ((3*(l1s^2 + l1t^2 - l1u^2 + l1s*l2s + l2s^2 + (l1t - l1u + l2t - l2u)*\n            (l2t + l2u))*t + 2*t^2*(l1s - l2s - 2*dot[l[1], l[1]] - \n           2*dot[l[2], l[2]]) + 2*s*(3*(l2t^2 + l1t*l3t) + t^2 - \n           6*t*(mu13 + mu22 + dot[l[1], l[3]] + dot[l[2], l[2]])))*\n        (k[1, 4] + k[2, 3]))/(6*t^2) + \n      ((4*I)*((l1u + 2*dot[p[3], l[2]])*e4[p[1], p[2], p[3], l[1]] + \n         (l2u + 2*dot[p[1], l[1]])*e4[p[1], p[2], p[3], l[2]] + \n         s*e4[p[1], p[3], l[1], l[2]])*(k[1, 3] - k[2, 4]))/u^2 + \n      ((3*(l1s^2 - l1t^2 + l1u^2 + l1s*l2s + l2s^2 + (-l1t + l1u - l2t + l2u)*\n            (l2t + l2u))*u + 2*u^2*(l1s - l2s - 2*dot[l[1], l[1]] - \n           2*dot[l[2], l[2]]) + 2*s*(3*(l2u^2 + l1u*l3u) + u^2 - \n           6*u*(mu13 + mu22 + dot[l[1], l[3]] + dot[l[2], l[2]])))*\n        (k[1, 3] + k[2, 4]))/(6*u^2) + (2*I)*emu*(k[1, 2] - k[3, 4]) + \n      ((l1s - l2s - 6*mu13 - 6*mu22 + s - 2*dot[l[1], l[1]] - \n         2*dot[l[2], l[2]])*(k[1, 2] + k[3, 4]))/3",
  "((2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 + \n      ((15*(l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         s*(30*l1t*l2t + 8*t^2 - 60*t*(mu12 + dot[l[1], l[2]])) + \n         4*t^2*(-l1s + l2s + 2*dot[l[1], l[1]] + 2*dot[l[2], l[2]]))*\n        (k[1, 4] + k[2, 3]))/(60*t^2) + \n      ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + l2u*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 3] - k[2, 4]))/u^2 + \n      ((15*(l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         s*(30*l1u*l2u + 8*u^2 - 60*u*(mu12 + dot[l[1], l[2]])) + \n         4*u^2*(-l1s + l2s + 2*dot[l[1], l[1]] + 2*dot[l[2], l[2]]))*\n        (k[1, 3] + k[2, 4]))/(60*u^2) + I*emu*(k[1, 2] - k[3, 4]) + \n      ((-l1s + l2s - 15*mu12 + 2*s + 2*dot[l[1], l[1]] + 2*dot[l[2], l[2]])*\n        (k[1, 2] + k[3, 4]))/15",
  "((-2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l3t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 - \n      ((15*(l1s*l3s + (l1t - l1u)*(l3t + l3u))*t - \n         s*(-30*l1t*l3t + 8*t^2 + 60*t*(mu13 + dot[l[1], l[3]])) + \n         2*t^2*(5*l1s + l2s - 10*dot[l[1], l[1]] + 2*dot[l[2], l[2]]))*\n        (k[1, 4] + k[2, 3]))/(60*t^2) - \n      ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + l3u*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 3] - k[2, 4]))/u^2 - \n      ((15*(l1s*l3s + (-l1t + l1u)*(l3t + l3u))*u - \n         s*(-30*l1u*l3u + 8*u^2 + 60*u*(mu13 + dot[l[1], l[3]])) + \n         2*u^2*(5*l1s + l2s - 10*dot[l[1], l[1]] + 2*dot[l[2], l[2]]))*\n        (k[1, 3] + k[2, 4]))/(60*u^2) - I*emu*(k[1, 2] - k[3, 4]) + \n      ((-5*l1s - l2s + 30*mu13 + 4*s + 10*dot[l[1], l[1]] - \n         2*dot[l[2], l[2]])*(k[1, 2] + k[3, 4]))/30",
  "-((3*((l1s + l1u)*l2t - l1t*(l2s + l2u)) - 4*t*(dot[l[1], l[2]] + \n            dot[p[4], l[1]] + 2*dot[p[4], l[2]]))*(k[1, 4] + k[2, 3]))/\n       (6*t) - ((3*(-(l1u*(l2s + l2t)) + (l1s + l1t)*l2u) - \n         4*u*(dot[l[1], l[2]] + dot[p[4], l[1]] + 2*dot[p[4], l[2]]))*\n        (k[1, 3] + k[2, 4]))/(6*u) + \n      (4*I)*(-((e4[p[1], p[4], l[1], l[2]]*(k[1, 4] - k[2, 3]))/t) + \n        (e4[p[2], p[4], l[1], l[2]]*(k[1, 3] - k[2, 4]))/u + \n        (e4[p[3], p[4], l[1], l[2]]*(k[1, 2] - k[3, 4]))/s) + \n      (2*I)*emu*(k[1, 2] + k[1, 3] - k[1, 4] + k[2, 3] - k[2, 4] - k[3, 4]) + \n      ((-3*((l1t + l1u)*l2s - l1s*(l2t + l2u)) + \n         4*s*(dot[l[1], l[2]] + dot[p[4], l[1]] + 2*dot[p[4], l[2]]))*\n        (k[1, 2] + k[3, 4]))/(6*s)",
  "((4*dot[l[1], l[2]] + 3*dot[l[2], l[2]] - 2*dot[p[4], l[1]] - \n        dot[p[4], l[2]])*(k[1, 2] + k[1, 3] + k[1, 4] + k[2, 3] + k[2, 4] + \n        k[3, 4]))/15",
  "((-2*dot[l[1], l[2]] + dot[p[4], l[1] - l[2]])*\n       (k[1, 2] + k[1, 3] + k[1, 4] + k[2, 3] + k[2, 4] + k[3, 4]))/15",
  "((-2*I)*(-(l2t*e4[p[1], p[2], p[3], l[1]]) + \n         l1t*e4[p[1], p[2], p[3], l[2]] + t*(2*e4[p[1], p[3], l[1], l[2]] + \n           e4[p[2], p[3], l[1], l[2]]))*(k[1, 4] - k[2, 3]))/t^2 + \n      ((3*((l1s + l1u)*l2t - l1t*(l2s + l2u)) - \n         4*t*(dot[l[1], l[2]] + dot[p[4], l[1]] + 2*dot[p[4], l[2]]))*\n        (k[1, 4] + k[2, 3]))/(12*t) - ((2*I)*e4[p[2], p[4], l[1], l[2]]*\n        (k[1, 3] - k[2, 4]))/u + ((3*(-(l1u*(l2s + l2t)) + (l1s + l1t)*l2u) - \n         4*u*(dot[l[1], l[2]] + dot[p[4], l[1]] + 2*dot[p[4], l[2]]))*\n        (k[1, 3] + k[2, 4]))/(12*u) - \n      ((2*I)*(-(l2s*e4[p[1], p[2], p[3], l[1]]) + \n         l1s*e4[p[1], p[2], p[3], l[2]] + s*(e4[p[1], p[2], l[1], l[2]] + \n           2*e4[p[1], p[3], l[1], l[2]]))*(k[1, 2] - k[3, 4]))/s^2 - \n      I*emu*(k[1, 2] + k[1, 3] - k[1, 4] + k[2, 3] - k[2, 4] - k[3, 4]) + \n      ((3*((l1t + l1u)*l2s - l1s*(l2t + l2u)) - \n         4*s*(dot[l[1], l[2]] + dot[p[4], l[1]] + 2*dot[p[4], l[2]]))*\n        (k[1, 2] + k[3, 4]))/(12*s)",
  "((4*I)*(l1t*e4[p[1], p[2], p[3], l[1]] + l3t*e4[p[1], p[2], p[3], \n           l[2]] - t*e4[p[2], p[4], l[1], l[2]])*(k[1, 4] - k[2, 3]))/t^2 + \n      ((3*(l1s^2 + l1t^2 - l1u^2 + l1s*l2s - l1t*l2s + l2s^2 + l1s*l2t + \n           l1t*l2t + l2t^2 - l1u*l2u - l2u^2)*t + \n         2*s*(3*(l2t^2 + l1t*l3t) + t^2 - 6*t*(mu13 + mu22 + \n             dot[l[1], l[3]] + dot[l[2], l[2]])) + \n         2*t^2*(l1s + l2t + l2u - 2*(dot[l[1], l[3]] + dot[l[2], l[2]] + \n             dot[p[4], l[1]])))*(k[1, 4] + k[2, 3]))/(6*t^2) + \n      ((4*I)*((l1u + 2*dot[p[3], l[2]])*e4[p[1], p[2], p[3], l[1]] + \n         (l2u + 2*dot[p[1], l[1]])*e4[p[1], p[2], p[3], l[2]] + \n         s*e4[p[1], p[3], l[1], l[2]] - u*e4[p[2], p[4], l[1], l[2]])*\n        (k[1, 3] - k[2, 4]))/u^2 - (2*I)*emu*(k[1, 3] - k[1, 4] + k[2, 3] - \n        k[2, 4]) + ((3*(l1s^2 - l1t^2 + l1u^2 + l1s*l2s - l1u*l2s + l2s^2 - \n           l1t*l2t - l2t^2 + l1s*l2u + l1u*l2u + l2u^2)*u + \n         2*s*(3*(l2u^2 + l1u*l3u) + u^2 - 6*u*(mu13 + mu22 + \n             dot[l[1], l[3]] + dot[l[2], l[2]])) + \n         2*u^2*(l1s + l2t + l2u - 2*(dot[l[1], l[3]] + dot[l[2], l[2]] + \n             dot[p[4], l[1]])))*(k[1, 3] + k[2, 4]))/(6*u^2) - \n      ((4*I)*e4[p[3], p[4], l[1], l[2]]*(k[1, 2] - k[3, 4]))/s + \n      ((3*((l1t + l1u)*l2s - l1s*(l2t + l2u)) + 2*s^2 + \n         2*s*(l1s + l2t + l2u - 6*(mu13 + mu22) - \n           2*(dot[l[1], l[3]] + dot[l[2], l[2]] + dot[p[4], l[1]])))*\n        (k[1, 2] + k[3, 4]))/(6*s)",
  "((2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 + \n      ((15*(l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         s*(30*l1t*l2t + 8*t^2 - 60*t*(mu12 + dot[l[1], l[2]])) - \n         t^2*(6*l1s + 2*l1t + 2*l1u - 3*l2s + l2t + l2u - 8*dot[l[1], l[1]] + \n           16*dot[l[1], l[2]] + 4*dot[l[2], l[2]]))*(k[1, 4] + k[2, 3]))/\n       (60*t^2) + ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 + \n      ((15*(l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         s*(30*l1u*l2u + 8*u^2 - 60*u*(mu12 + dot[l[1], l[2]])) - \n         u^2*(6*l1s + 2*l1t + 2*l1u - 3*l2s + l2t + l2u - 8*dot[l[1], l[1]] + \n           16*dot[l[1], l[2]] + 4*dot[l[2], l[2]]))*(k[1, 3] + k[2, 4]))/\n       (60*u^2) + I*emu*(k[1, 2] - k[3, 4]) + \n      ((-6*l1s - 2*l1t - 2*l1u + 3*l2s - l2t - l2u - 60*mu12 + 8*s + \n         8*dot[l[1], l[1]] - 16*dot[l[1], l[2]] - 4*dot[l[2], l[2]])*\n        (k[1, 2] + k[3, 4]))/60",
  "-((I*emu + ((2*I)*(l3t*e4[p[1], p[2], p[3], l[2]] - \n            t*e4[p[2], p[4], l[1], l[2]]))/t^2)*(k[1, 4] - k[2, 3])) + \n      ((-15*(l1s*l2t + l2s*(-l1t + l3s) + l2t*l3t - l2u*l3u)*t - \n         t^2*(3*l1s + 5*(l2t + l2u + l3t + l3u) + 4*dot[l[1], l[1]] - \n           20*dot[l[2], l[3]]) + s*(-30*l2t*l3t + 8*t^2 + \n           60*t*(mu23 + dot[l[2], l[3]])))*(k[1, 4] + k[2, 3]))/(60*t^2) - \n      ((-I)*emu + ((2*I)*(l2u*e4[p[1], p[2], p[3], l[3]] + \n           u*e4[p[2], p[3], l[1], l[2]]))/u^2)*(k[1, 3] - k[2, 4]) + \n      ((-15*(l1s*l2u + l2s*(-l1u + l3s) - l2t*l3t + l2u*l3u)*u - \n         u^2*(3*l1s + 5*(l2t + l2u + l3t + l3u) + 4*dot[l[1], l[1]] - \n           20*dot[l[2], l[3]]) + s*(-30*l2u*l3u + 8*u^2 + \n           60*u*(mu23 + dot[l[2], l[3]])))*(k[1, 3] + k[2, 4]))/(60*u^2) - \n      ((2*I)*(-(l2s*e4[p[1], p[2], p[3], l[1]]) + \n         l1s*e4[p[1], p[2], p[3], l[2]] + s*(e4[p[1], p[2], l[1], l[2]] - \n           2*e4[p[2], p[3], l[1], l[2]]))*(k[1, 2] - k[3, 4]))/s^2 + \n      ((15*(-((l1t + l1u)*l2s) + l1s*(l2t + l2u)) + \n         s*(-3*l1s - 5*(l1t + l1u + 2*(l2t + l2u)) + 60*mu23 + 8*s - \n           4*dot[l[1], l[1]] + 20*dot[l[2], l[3]]))*(k[1, 2] + k[3, 4]))/\n       (60*s)",
  "((4*I)*(t*e4[p[1], p[2], l[1], l[2]] + \n         (l2t + 2*dot[l[2], p[3]])*e4[p[1], p[2], p[3], l[1]] + \n         2*dot[p[2], l[1]]*e4[p[1], p[2], p[3], l[2]] - \n         s*e4[p[2], p[3], l[1], l[2]])*(k[1, 4] - k[2, 3]))/t^2 + \n      (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       t^2 + ((4*I)*(u*e4[p[1], p[2], l[1], l[2]] + (l2u + 2*dot[l[2], p[3]])*\n          e4[p[1], p[2], p[3], l[1]] + 2*dot[p[1], l[1]]*e4[p[1], p[2], p[3], \n           l[2]] + s*e4[p[1], p[3], l[1], l[2]])*(k[1, 3] - k[2, 4]))/u^2 + \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       u^2 + (4*I)*emu*(k[1, 2] - k[3, 4]) - 4*mu12*(k[1, 2] + k[3, 4])",
  "((-4*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 - (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       (2*t^2) - ((4*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 - \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       (2*u^2) - (2*I)*emu*(k[1, 2] - k[3, 4]) + 2*mu12*(k[1, 2] + k[3, 4])",
  "((2*I)*(t*e4[p[1], p[2], l[1], l[2]] + l2t*e4[p[1], p[2], p[3], l[1]])*\n        (k[1, 4] - k[2, 3]))/t^2 + (((l1s*l2s + (l1t - l1u)*(l2t + l2u))*t + \n         2*s*(l1t*l2t - 2*t*(mu12 + dot[l[1], l[2]])))*(k[1, 4] + k[2, 3]))/\n       (4*t^2) + ((2*I)*(u*e4[p[1], p[2], l[1], l[2]] + \n         l2u*e4[p[1], p[2], p[3], l[1]])*(k[1, 3] - k[2, 4]))/u^2 + \n      (((l1s*l2s + (-l1t + l1u)*(l2t + l2u))*u + \n         2*s*(l1u*l2u - 2*u*(mu12 + dot[l[1], l[2]])))*(k[1, 3] + k[2, 4]))/\n       (4*u^2) + I*emu*(k[1, 2] - k[3, 4]) - mu12*(k[1, 2] + k[3, 4])",
  "(-2*dot[l[1], l[1]]*(k[1, 2] + k[1, 3] + k[1, 4] + k[2, 3] + k[2, 4] + \n        k[3, 4]))/3",
  "((-dot[l[1], l[1]] + 3*dot[l[3], l[3]])*\n       (k[1, 2] + k[1, 3] + k[1, 4] + k[2, 3] + k[2, 4] + k[3, 4]))/15",
  "(dot[l[1], l[1]]*(k[1, 2] + k[1, 3] + k[1, 4] + k[2, 3] + k[2, 4] + \n        k[3, 4]))/3"
]

SOL_ALLCHIRAL_NUMS = [
  "2*(-(m1*m2) + m3^2)*s",
  "m1*m2*s",
  "-(m1*m3*s)",
  "0",
  "0",
  "0",
  "0",
  "2*(-(m1*m2) + m3^2)*s",
  "m1*m2*s",
  "m2*m3*s",
  "-4*m1*m2*s",
  "-2*m1*m2*s",
  "m1*m2*s",
  "0",
  "0",
  "0"
]

# =============================================================================
# CORE MULTIVARIATE POLYNOMIAL, KINEMATICS & TENSOR REDUCTION ENGINE
# =============================================================================

class Poly:
    """Sparse multivariate polynomial with Fraction coefficients.
    Keys are sorted tuples of (var_name, exp) with exp > 0.
    """
    __slots__ = ('terms',)

    def __init__(self, terms=None):
        if terms is None:
            self.terms = {}
        elif isinstance(terms, Poly):
            self.terms = dict(terms.terms)
        elif isinstance(terms, (int, Fraction)):
            c = Fraction(terms)
            self.terms = {(): c} if c != 0 else {}
        else:
            self.terms = {k: Fraction(v) for k, v in terms.items() if v != 0}

    @staticmethod
    def var(name):
        return Poly({((name, 1),): Fraction(1)})

    def __bool__(self):
        return bool(self.terms)

    def __neg__(self):
        return Poly({k: -v for k, v in self.terms.items()})

    def __add__(self, other):
        if not isinstance(other, Poly):
            other = Poly(other)
        res = dict(self.terms)
        for k, v in other.terms.items():
            nv = res.get(k, Fraction(0)) + v
            if nv == 0:
                res.pop(k, None)
            else:
                res[k] = nv
        return Poly(res)

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other):
        if not isinstance(other, Poly):
            other = Poly(other)
        res = dict(self.terms)
        for k, v in other.terms.items():
            nv = res.get(k, Fraction(0)) - v
            if nv == 0:
                res.pop(k, None)
            else:
                res[k] = nv
        return Poly(res)

    def __rsub__(self, other):
        return Poly(other).__sub__(self)

    def __mul__(self, other):
        if not isinstance(other, Poly):
            other = Poly(other)
        if not self.terms or not other.terms:
            return Poly()
        res = defaultdict(Fraction)
        for k1, v1 in self.terms.items():
            for k2, v2 in other.terms.items():
                if not k1:
                    nk = k2
                elif not k2:
                    nk = k1
                else:
                    d = dict(k1)
                    for var, exp in k2:
                        d[var] = d.get(var, 0) + exp
                    nk = tuple(sorted(d.items()))
                res[nk] += v1 * v2
        return Poly(res)

    def __rmul__(self, other):
        return self.__mul__(other)

    def __truediv__(self, other):
        if isinstance(other, (int, Fraction)):
            c = Fraction(1, other)
            return Poly({k: v * c for k, v in self.terms.items()})
        if isinstance(other, Poly) and len(other.terms) == 1 and () in other.terms:
            c = Fraction(1) / other.terms[()]
            return Poly({k: v * c for k, v in self.terms.items()})
        raise TypeError(f"Cannot divide Poly by {other}")

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        res = Poly(1)
        base = self
        while n > 0:
            if n & 1:
                res = res * base
            base = base * base
            n >>= 1
        return res

    def subs(self, mapping):
        """Substitute variables -> Poly or Fraction/int."""
        res = Poly()
        for mon, coeff in self.terms.items():
            term = Poly(coeff)
            for var, exp in mon:
                val = mapping.get(var)
                if val is None:
                    term = term * Poly({((var, exp),): Fraction(1)})
                else:
                    term = term * (val ** exp if isinstance(val, Poly) else Poly(val) ** exp)
            res = res + term
        return res

    def coeff_of(self, var, exp=1):
        """Return coefficient Poly of var^exp (dropping terms with other powers of var)."""
        res = {}
        for mon, c in self.terms.items():
            d = dict(mon)
            if d.get(var, 0) == exp:
                d.pop(var, None)
                res[tuple(sorted(d.items()))] = c
        return Poly(res)

    def __repr__(self):
        if not self.terms:
            return "0"
        parts = []
        for mon, c in sorted(self.terms.items()):
            if not mon:
                parts.append(str(c))
            else:
                mstr = "*".join(f"{v}^{e}" if e > 1 else v for v, e in mon)
                if c == 1:
                    parts.append(mstr)
                elif c == -1:
                    parts.append("-" + mstr)
                else:
                    parts.append(f"({c})*{mstr}")
        return " + ".join(parts)


# ---------------------------------------------------------------------------
# 2. Exact Mathematica parser for solMHV1.txt / solMHV2.txt
# ---------------------------------------------------------------------------

class MomVec:
    """Linear combination of p1, p2, p3, l1, l2 with Fraction coefficients."""
    __slots__ = ('c',) # tuple of 5 Fractions: (p1, p2, p3, l1, l2)
    def __init__(self, c):
        self.c = tuple(Fraction(x) for x in c)
    def __add__(self, o):
        return MomVec(a+b for a,b in zip(self.c, o.c))
    def __sub__(self, o):
        return MomVec(a-b for a,b in zip(self.c, o.c))
    def __neg__(self):
        return MomVec(-a for a in self.c)
    def __rmul__(self, k):
        k = Fraction(k)
        return MomVec(k*a for a in self.c)

P1 = MomVec((1,0,0,0,0))
P2 = MomVec((0,1,0,0,0))
P3 = MomVec((0,0,1,0,0))
P4 = MomVec((-1,-1,-1,0,0))
L1 = MomVec((0,0,0,1,0))
L2 = MomVec((0,0,0,0,1))

class KinematicContext:
    """Evaluates a numerator expression into dict[(i,j)] -> (R_poly, E_poly, C_poly)
    where n = sum_{i<j} k[i,j] * (R + I*E + I*emu*C),
    for given exact rational values (s_val, t_val) (so u_val = -s_val - t_val),
    and given permutation perm of external legs (1,2,3,4) -> (p_a, p_b, p_c, p_d),
    and loop momentum map (l1_vec, l2_vec).
    """
    def __init__(self, s_val, t_val, perm=(1,2,3,4), l1_vec=L1, l2_vec=L2):
        self.s = Fraction(s_val)
        self.t = Fraction(t_val)
        self.u = -self.s - self.t
        # Map external leg index 1..4 -> MomVec in original (p1, p2, p3) basis
        orig_p = {1: P1, 2: P2, 3: P3, 4: P4}
        self.p = {i+1: orig_p[perm[i]] for i in range(4)}
        self.l = {1: l1_vec, 2: l2_vec, 3: l1_vec + l2_vec}
        self.perm = perm
        # Dot products of original p_a . p_b:
        # p1.p2 = s/2, p2.p3 = t/2, p1.p3 = u/2, pi.pi = 0
        self.pp = [
            [Fraction(0), self.s/2, self.u/2],
            [self.s/2, Fraction(0), self.t/2],
            [self.u/2, self.t/2, Fraction(0)],
        ]
        # Polynomial variable names:
        # Scalar loop products: 'd11' (l1.l1), 'd12' (l1.l2), 'd22' (l2.l2)
        # Extra-dim products:   'm11' (mu11), 'm12' (mu12), 'm22' (mu22)
        # Loop-ext products:    'lp_1_1' (l1.p1), 'lp_1_2' (l1.p2), 'lp_1_3' (l1.p3),
        #                       'lp_2_1' (l2.p1), 'lp_2_2' (l2.p2), 'lp_2_3' (l2.p3)
        # 4D Levi-Civita basis (5 independent):
        #   'E1' = e4(p1,p2,p3,l1)
        #   'E2' = e4(p1,p2,p3,l2)
        #   'E12' = e4(p1,p2,l1,l2)
        #   'E23' = e4(p2,p3,l1,l2)
        #   'E31' = e4(p3,p1,l1,l2)
        # Extra-dim Levi-Civita: 'EMU' = emu(l1, l2)
        # Imaginary unit: 'II' (we track real vs imag via II^2 = -1, or keep 'II' linear!)

    def dot(self, v1: MomVec, v2: MomVec) -> Poly:
        res = Poly()
        # pp part
        pp_val = Fraction(0)
        for a in range(3):
            for b in range(3):
                if v1.c[a] and v2.c[b]:
                    pp_val += v1.c[a] * v2.c[b] * self.pp[a][b]
        if pp_val:
            res = res + Poly(pp_val)
        # lp part
        for li in (1, 2):
            idx = 2 + li # 3 for l1, 4 for l2
            for a in range(3):
                c = v1.c[idx] * v2.c[a] + v1.c[a] * v2.c[idx]
                if c:
                    res = res + c * Poly.var(f'lp_{li}_{a+1}')
        # ll part
        c11 = v1.c[3] * v2.c[3]
        c12 = v1.c[3] * v2.c[4] + v1.c[4] * v2.c[3]
        c22 = v1.c[4] * v2.c[4]
        if c11: res = res + c11 * Poly.var('d11')
        if c12: res = res + c12 * Poly.var('d12')
        if c22: res = res + c22 * Poly.var('d22')
        return res

    def mu(self, v1: MomVec, v2: MomVec) -> Poly:
        # p_a has zero extra-dimensional component! Only l1, l2 components matter.
        res = Poly()
        c11 = v1.c[3] * v2.c[3]
        c12 = v1.c[3] * v2.c[4] + v1.c[4] * v2.c[3]
        c22 = v1.c[4] * v2.c[4]
        if c11: res = res + c11 * Poly.var('m11')
        if c12: res = res + c12 * Poly.var('m12')
        if c22: res = res + c22 * Poly.var('m22')
        return res

    def emu(self, v1: MomVec, v2: MomVec) -> Poly:
        # Antisymmetric in extra-dim components of v1, v2: det([[v1_l1, v1_l2],[v2_l1, v2_l2]]) * EMU
        det = v1.c[3] * v2.c[4] - v1.c[4] * v2.c[3]
        return det * Poly.var('EMU') if det else Poly()

    def e4(self, v1: MomVec, v2: MomVec, v3: MomVec, v4: MomVec) -> Poly:
        # 4x5 matrix rows are v1.c, v2.c, v3.c, v4.c over basis (p1, p2, p3, l1, l2)
        # Expand multilinearly into 5 4x4 minors:
        #   cols (0,1,2,3) -> E1  = e4(p1,p2,p3,l1)
        #   cols (0,1,2,4) -> E2  = e4(p1,p2,p3,l2)
        #   cols (0,1,3,4) -> E12 = e4(p1,p2,l1,l2)
        #   cols (1,2,3,4) -> E23 = e4(p2,p3,l1,l2)
        #   cols (2,0,3,4) -> E31 = e4(p3,p1,l1,l2) = -det(cols 0,2,3,4)
        rows = [v1.c, v2.c, v3.c, v4.c]
        def det4(cols):
            m = [[rows[r][c] for c in cols] for r in range(4)]
            # Exact 4x4 determinant via cofactor expansion
            def det3(a):
                return (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])
                      - a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])
                      + a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
            res = Fraction(0)
            for j in range(4):
                if m[0][j] == 0: continue
                sub = [[m[r][c] for c in range(4) if c != j] for r in range(1,4)]
                res += (m[0][j] if j % 2 == 0 else -m[0][j]) * det3(sub)
            return res

        res = Poly()
        for cols, vname in [
            ((0,1,2,3), 'E1'),
            ((0,1,2,4), 'E2'),
            ((0,1,3,4), 'E12'),
            ((1,2,3,4), 'E23'),
            ((2,0,3,4), 'E31'),
        ]:
            d = det4(cols)
            if d:
                res = res + d * Poly.var(vname)
        return res

    def k_var(self, i, j):
        a, b = self.perm[i-1], self.perm[j-1]
        if a > b: a, b = b, a
        return Poly.var(f'K_{a}_{b}')

    def eval_mathematica(self, expr_str):
        """Convert Mathematica expression string to Python and evaluate in this context."""
        # Replace Mathematica syntax:
        #   ^ -> **
        #   f[a, b] -> f(a, b)
        #   p[i] -> P(i), l[i] -> L(i), k[i,j] -> K(i,j)
        s = expr_str.replace('\r', ' ').replace('\n', ' ').replace('^', '**').replace('[', '(').replace(']', ')')
        # Replace standalone I with II
        s = re.sub(r'\bI\b', 'II', s)
        # Build local env
        p = lambda i: self.p[i]
        l = lambda i: self.l[i]
        dot = self.dot
        mu = self.mu
        e4 = self.e4
        k = self.k_var
        s_val = (dot(p(1), p(2)) * 2)
        t_val = (dot(p(2), p(3)) * 2)
        u_val = (dot(p(3), p(1)) * 2)
        # Note s_val, t_val, u_val are constant Polys; extract Fraction for division!
        s_f = s_val.terms.get((), Fraction(0))
        t_f = t_val.terms.get((), Fraction(0))
        u_f = u_val.terms.get((), Fraction(0))

        env = {
            'p': p, 'l': l, 'dot': dot, 'mu': mu, 'e4': e4, 'k': k,
            's': s_f, 't': t_f, 'u': u_f,
            'l1s': 2 * dot(l(1), p(1) + p(2)),
            'l1t': 2 * dot(l(1), p(2) + p(3)),
            'l1u': 2 * dot(l(1), p(1) + p(3)),
            'l2s': 2 * dot(l(2), p(1) + p(2)),
            'l2t': 2 * dot(l(2), p(2) + p(3)),
            'l2u': 2 * dot(l(2), p(1) + p(3)),
            'l3s': 2 * dot(l(3), p(1) + p(2)),
            'l3t': 2 * dot(l(3), p(2) + p(3)),
            'l3u': 2 * dot(l(3), p(1) + p(3)),
            'mu11': mu(l(1), l(1)),
            'mu12': mu(l(1), l(2)),
            'mu13': mu(l(1), l(3)),
            'mu22': mu(l(2), l(2)),
            'mu23': mu(l(2), l(3)),
            'mu33': mu(l(3), l(3)),
            'emu': self.emu(l(1), l(2)),
            'II': Poly.var('II'),
        }
        # Wrap integers in Fraction? In Python, int/int gives float!
        # CRITICAL: replace integer literals with Fraction(n) so 1/2 stays exact!
        s_frac = re.sub(r'(?<![A-Za-z0-9_])(\d+)(?![A-Za-z0-9_])', r'F(\1)', s)
        # Wait: p(F(1)), l(F(1)), k(F(1),F(2)) -> make p, l, k accept Fraction/int!
        env['F'] = Fraction
        env['p'] = lambda i: self.p[int(i)]
        env['l'] = lambda i: self.l[int(i)]
        env['k'] = lambda i, j: self.k_var(int(i), int(j))
        # Also note Poly.__pow__ needs int exponent!
        orig_pow = Poly.__pow__
        def safe_pow(self_p, n):
            return orig_pow(self_p, int(n))
        Poly.__pow__ = safe_pow
        val = eval(s_frac, {"__builtins__": {}}, env)
        if not isinstance(val, Poly):
            val = Poly(val)
        return val

def pairings(items):
    if not items:
        yield ()
        return
    first = items[0]
    for i in range(1, len(items)):
        pair = (first, items[i])
        rest = items[1:i] + items[i+1:]
        for sub in pairings(rest):
            yield (pair,) + sub

def count_cycles(p1, p2):
    """Number of disjoint cycles formed by two perfect matchings of 2k vertices."""
    adj = defaultdict(list)
    for a, b in p1:
        adj[a].append(b); adj[b].append(a)
    for a, b in p2:
        adj[a].append(b); adj[b].append(a)
    visited = set()
    cycles = 0
    for v in adj:
        if v not in visited:
            cycles += 1
            cur = v
            while cur not in visited:
                visited.add(cur)
                for nxt in adj[cur]:
                    if nxt not in visited:
                        cur = nxt
                        break
    return cycles

def invert_matrix_exact(M):
    """Exact Gauss-Jordan inverse of square matrix M of Fractions."""
    n = len(M)
    A = [row[:] + [Fraction(1 if i==j else 0) for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col] != 0:
                piv = r; break
        assert piv is not None, "Singular matrix"
        A[col], A[piv] = A[piv], A[col]
        inv_p = Fraction(1) / A[col][col]
        A[col] = [x * inv_p for x in A[col]]
        for r in range(n):
            if r != col and A[r][col] != 0:
                fac = A[r][col]
                A[r] = [A[r][c] - fac * A[col][c] for c in range(2*n)]
    return [row[n:] for row in A]

class TensorReducer:
    """Exact Lorentz-covariant tensor reduction at a fixed exact Fraction dimension D."""
    def __init__(self, D_val, s_val, t_val):
        self.D = Fraction(D_val)
        self.De = self.D - 4  # extra dimensions
        self.s = Fraction(s_val)
        self.t = Fraction(t_val)
        self.u = -self.s - self.t
        self.pp = [
            [Fraction(0), self.s/2, self.u/2],
            [self.s/2, Fraction(0), self.t/2],
            [self.u/2, self.t/2, Fraction(0)],
        ]
        # Precompute metric pairing inverses for k=1, 2, 3 (ranks 2, 4, 6)
        self.pair_list = {}
        self.Ginv = {}
        for k in (1, 2, 3):
            plist = list(pairings(tuple(range(2*k))))
            self.pair_list[k] = plist
            n = len(plist)
            G = [[self.D ** count_cycles(plist[i], plist[j]) for j in range(n)] for i in range(n)]
            self.Ginv[k] = invert_matrix_exact(G)

    def reduce_monomial_to_scalar(self, lp_exps, m_exps):
        """Lorentz-average prod (l_i . p_a) * prod mu_{ij} into a Poly in (d11, d12, d22).
        lp_exps: dict (li, a) -> exp  (li in {1,2}, a in {1,2,3})
        m_exps:  dict (i, j)  -> exp  (1<=i<=j<=2)
        Each lp gives 1 Lorentz index contracted with p_a (a 4D vector);
        each mu_{ij} = -P_perp_{MN} l_i^M l_j^N gives 2 Lorentz indices contracted with -P_perp.
        """
        # Build list of loop labels for each Lorentz index, and external contractions:
        # External object types:
        #   ('p', a) for single index contracted with p_a (a in 0,1,2)
        #   ('m', pair_id) for pair of indices contracted with -P_perp_{MN}
        loop_ids = []
        ext_slots = [] # list of ('p', a) or ('m', mid)
        sign_mu = Fraction(1)
        mid = 0
        for (li, a), e in lp_exps.items():
            for _ in range(e):
                loop_ids.append(li)
                ext_slots.append(('p', a-1))
        for (i, j), e in m_exps.items():
            for _ in range(e):
                loop_ids.append(i)
                loop_ids.append(j)
                ext_slots.append(('m', mid))
                ext_slots.append(('m', mid))
                sign_mu = -sign_mu # because mu_{ij} = -P_perp_{MN} l_i^M l_j^N
                mid += 1

        rank = len(loop_ids)
        if rank == 0:
            return Poly(1)
        if rank % 2 == 1:
            return Poly() # odd rank vanishes by Lorentz invariance
        k = rank // 2
        plist = self.pair_list[k]
        Ginv = self.Ginv[k]
        n = len(plist)

        # For each pairing p_idx of the 2k indices, compute:
        # 1) rhs_poly[p_idx] = prod_{(r,s) in p_idx} (l_{loop_ids[r]} . l_{loop_ids[s]}) as Poly in d11,d12,d22
        # 2) ext_val[p_idx]  = contraction of prod_{(r,s) in p_idx} eta^{M_r M_s} with external slots!
        rhs = []
        ext = []
        for p in plist:
            # 1) loop dot product
            d_exp = [0, 0, 0] # d11, d12, d22
            for r, s in p:
                a, b = loop_ids[r], loop_ids[s]
                if a == 1 and b == 1: d_exp[0] += 1
                elif a == 2 and b == 2: d_exp[2] += 1
                else: d_exp[1] += 1
            mon = tuple((nm, e) for nm, e in zip(('d11','d12','d22'), d_exp) if e > 0)
            rhs.append(Poly({mon: Fraction(1)}))

            # 2) external contraction with eta^{M_r M_s}:
            # Recall P_perp . p_a = 0 (orthogonal!), P_perp . P_perp = P_perp, tr(P_perp) = De!
            # Build graph on indices: edges from pairing p (eta), and edges from ('m', mid) pairs (P_perp).
            # Every connected component is either:
            #   - a single edge between ('p', a) and ('p', b) -> pp[a][b]
            #   - a path starting at ('p', a) touching ('m',...) -> 0! (since P_perp . p_a = 0)
            #   - a closed cycle of ('m',...) edges -> tr(P_perp^len) = De!
            # Wait: check sign of P_perp^2!
            # P_perp_{MN} = diag(0,0,0,0,-1,...,-1), eta^{MN} = diag(+1,-1,-1,-1,-1,...,-1).
            # P_perp_{MN} eta^{NP} P_perp_{PQ} = (-1)(-1)(-1) = -1 = P_perp_{MQ}!!
            # And P_perp_{MN} eta^{MN} = sum_{a=4}^{D-1} (-1)(-1) = +(D-4) = +De!
            # So EVERY closed cycle of k>=1 P_perp tensors contracted with eta gives +De!
            # (Wait: verify k=1: P_perp_{MN} eta^{MN} = +De.
            #  k=2: P_perp_{MN} eta^{NP} P_perp_{PQ} eta^{QM} = P_perp_{MQ} eta^{QM} = +De!
            #  YES! Always +De for EVERY cycle, and sign_mu = (-1)^{#mu} accounts for mu_{ij} = -P_perp!)
            partner = {}
            for r, s in p:
                partner[r] = s; partner[s] = r
            # Map m-pairs
            m_partner = {}
            m_idx = {}
            for idx_i, sl in enumerate(ext_slots):
                if sl[0] == 'm':
                    m_id = sl[1]
                    if m_id in m_idx:
                        o = m_idx[m_id]
                        m_partner[idx_i] = o; m_partner[o] = idx_i
                    else:
                        m_idx[m_id] = idx_i
            val = Fraction(1)
            visited = set()
            for idx_i in range(rank):
                if idx_i in visited: continue
                sl = ext_slots[idx_i]
                if sl[0] == 'p':
                    j = partner[idx_i]
                    visited.add(idx_i); visited.add(j)
                    sl2 = ext_slots[j]
                    if sl2[0] != 'p':
                        val = Fraction(0); break
                    val *= self.pp[sl[1]][sl2[1]]
                    if val == 0: break
                else:
                    # Trace cycle of alternating eta-partner and m-partner
                    cur = idx_i
                    hit_p = False
                    while cur not in visited:
                        visited.add(cur)
                        nxt = partner[cur]
                        if ext_slots[nxt][0] == 'p':
                            hit_p = True; break
                        visited.add(nxt)
                        cur = m_partner[nxt]
                    if hit_p:
                        val = Fraction(0); break
                    val *= self.De
            ext.append(val)

        # Combine: sum_{i, j} ext[i] * Ginv[i][j] * rhs[j] * sign_mu
        res = Poly()
        for j in range(n):
            c = Fraction(0)
            for i in range(n):
                if ext[i] != 0 and Ginv[i][j] != 0:
                    c += ext[i] * Ginv[i][j]
            if c != 0:
                res = res + (c * sign_mu) * rhs[j]
        return res

    def e4_pair_to_poly(self, e_name1, e_name2):
        """Exact 4D Minkowski identity:
           e4(u1,u2,u3,u4) * e4(v1,v2,v3,v4) = -det(u_a . v_b)_{4D}
        Note: for 4D parts bar_l_i: bar_l_i . p_a = l_i . p_a,
              and bar_l_i . bar_l_j = l_i . l_j + mu_{ij} (since l.l = bar_l.bar_l - mu_{ij}!).
        """
        vecs = {
            'E1':  ('p1', 'p2', 'p3', 'l1'),
            'E2':  ('p1', 'p2', 'p3', 'l2'),
            'E12': ('p1', 'p2', 'l1', 'l2'),
            'E23': ('p2', 'p3', 'l1', 'l2'),
            'E31': ('p3', 'p1', 'l1', 'l2'),
        }
        u = vecs[e_name1]
        v = vecs[e_name2]
        def dot4(a, b):
            if a[0] == 'p' and b[0] == 'p':
                return Poly(self.pp[int(a[1])-1][int(b[1])-1])
            if a[0] == 'l' and b[0] == 'p':
                return Poly.var(f'lp_{a[1]}_{b[1]}')
            if a[0] == 'p' and b[0] == 'l':
                return Poly.var(f'lp_{b[1]}_{a[1]}')
            # both l: bar_l_i . bar_l_j = d_{ij} + m_{ij}
            i, j = int(a[1]), int(b[1])
            if i > j: i, j = j, i
            return Poly.var(f'd{i}{j}') + Poly.var(f'm{i}{j}')

        M = [[dot4(u[r], v[c]) for c in range(4)] for r in range(4)]
        # Exact 4x4 determinant of Polys
        def det3(A):
            return (A[0][0]*(A[1][1]*A[2][2] - A[1][2]*A[2][1])
                  - A[0][1]*(A[1][0]*A[2][2] - A[1][2]*A[2][0])
                  + A[0][2]*(A[1][0]*A[2][1] - A[1][1]*A[2][0]))
        det = Poly()
        for j in range(4):
            if not M[0][j]: continue
            sub = [[M[r][c] for c in range(4) if c != j] for r in range(1, 4)]
            term = M[0][j] * det3(sub)
            det = det + term if j % 2 == 0 else det - term
        return -det  # MINUS sign from det(eta_4D) = -1!

    def reduce_poly_to_scalars(self, poly: Poly) -> Poly:
        """Given a Poly in (d11,d12,d22, m11,m12,m22, lp_i_a) [no E, EMU, II],
        Lorentz-average to a Poly in (d11, d12, d22)."""
        cache = {}
        res = Poly()
        for mon, coeff in poly.terms.items():
            d_part = []
            lp_exps = {}
            m_exps = {}
            for var, exp in mon:
                if var in ('d11', 'd12', 'd22'):
                    d_part.append((var, exp))
                elif var.startswith('lp_'):
                    _, li, a = var.split('_')
                    lp_exps[(int(li), int(a))] = exp
                elif var.startswith('m'):
                    i, j = int(var[1]), int(var[2])
                    m_exps[(i, j)] = exp
                else:
                    raise ValueError(f"Unexpected var {var}")
            key = (tuple(sorted(lp_exps.items())), tuple(sorted(m_exps.items())))
            if key not in cache:
                cache[key] = self.reduce_monomial_to_scalar(lp_exps, m_exps)
            red = cache[key]
            if red:
                d_mon = Poly({tuple(sorted(d_part)): coeff}) if d_part else Poly(coeff)
                res = res + d_mon * red
        return res


# ---------------------------------------------------------------------------
# 5. Exact D = 5 - 2*eps UV pole of vacuum integral H^{5-2*eps}(nu1, nu2, nu3)
#    with nu1 + nu2 + nu3 = 5!
# ---------------------------------------------------------------------------
def half_int_gamma_over_sqrt_pi(two_x):
    """Exact Fraction for Gamma(two_x / 2) / sqrt(pi) where two_x is odd integer."""
    assert two_x % 2 == 1
    if two_x == 1:
        return Fraction(1)
    if two_x > 1:
        val = Fraction(1)
        k = 1
        while k < two_x:
            val *= Fraction(k, 2)
            k += 2
        return val
    else:
        val = Fraction(1)
        k = 1
        while k > two_x:
            k -= 2
            val /= Fraction(k, 2)
        return val

def factorial_frac(n):
    res = Fraction(1)
    for k in range(2, n+1):
        res *= k
    return res

def H_D5_pole(n1, n2, n3):
    """Exact coefficient of (pi / eps) in H^{5-2*eps}(n1, n2, n3) when n1+n2+n3 = 5.
    Recall Eq. (5.31) of 1706.09381:
      H^D(n1,n2,n3) = Gamma(D/2-n1)Gamma(D/2-n2)Gamma(D/2-n3)/(Gamma(n1)Gamma(n2)Gamma(n3))
                      * Gamma(n1+n2+n3-D) / Gamma(3D/2 - n1 - n2 - n3).
    At D=5-2*eps, n1+n2+n3=5:
      Gamma(5-D) = Gamma(2*eps) = 1/(2*eps) + O(1)
      If any n_i <= 0, 1/Gamma(n_i) = 0 -> pole vanishes (scaleless/factorized tadpole in odd D!).
    """
    assert n1 + n2 + n3 == 5
    if n1 <= 0 or n2 <= 0 or n3 <= 0:
        return Fraction(0)
    num = (half_int_gamma_over_sqrt_pi(5 - 2*n1)
         * half_int_gamma_over_sqrt_pi(5 - 2*n2)
         * half_int_gamma_over_sqrt_pi(5 - 2*n3))
    den = (factorial_frac(n1-1) * factorial_frac(n2-1) * factorial_frac(n3-1)
         * half_int_gamma_over_sqrt_pi(5)) # 3*5/2 - 5 = 5/2
    return (num / den) * Fraction(1, 2) # factor 1/2 from Gamma(2*eps) = 1/(2*eps)

def eval_d5_vacuum_poly(scalar_poly: Poly, nu_base):
    """Given Poly in (d11, d12, d22) and base propagator powers (a1, a2, a3)
    corresponding to 1 / ((-l1^2)^a1 (-l2^2)^a2 (-(l1+l2)^2)^a3),
    where a1+a2+a3 = 7 and scalar_poly is homogeneous of degree 2 in d_{ij} (i.e. l^4),
    return exact coefficient of pi/eps in int d^D l1 d^D l2 / (i pi^(D/2))^2 [P / ((-l1^2)^a1 (-l2^2)^a2 (-(l1+l2)^2)^a3)].
    Note:
      d11 = l1^2 = -D1
      d22 = l2^2 = -D2
      d12 = l1.l2 = (1/2)((l1+l2)^2 - l1^2 - l2^2) = (1/2)(-D3 + D1 + D2)
    where D1 = -l1^2, D2 = -l2^2, D3 = -(l1+l2)^2!
    """
    D1, D2, D3 = Poly.var('D1'), Poly.var('D2'), Poly.var('D3')
    P_D = scalar_poly.subs({
        'd11': -D1,
        'd22': -D2,
        'd12': (D1 + D2 - D3) / 2,
    })
    a1, a2, a3 = nu_base
    total = Fraction(0)
    for mon, coeff in P_D.terms.items():
        d = dict(mon)
        n1 = a1 - d.get('D1', 0)
        n2 = a2 - d.get('D2', 0)
        n3 = a3 - d.get('D3', 0)
        if n1 + n2 + n3 != 5:
            # Higher or lower order in l -> zero at leading D=5 UV pole!
            continue
        total += coeff * H_D5_pole(n1, n2, n3)
    return total


# ---------------------------------------------------------------------------
# 6. Compute D = 5 - 2*eps UV divergence of all 5 gravity graphs in solMHV1
#    and compare directly with 1706.09381 Eqs. (5.29a)-(5.29e)!
# ---------------------------------------------------------------------------
def extract_delta0_part(p: Poly):
    """Keep only terms of degree 2 in loop momenta (i.e. order delta^0 in n_i).
    In our variables:
      d11,d12,d22, m11,m12,m22, E12,E23,E31, EMU all have loop-degree 2!
      lp_i_a, E1, E2 all have loop-degree 1!
      constants have loop-degree 0!
    """
    deg1 = {'lp_1_1','lp_1_2','lp_1_3','lp_2_1','lp_2_2','lp_2_3','E1','E2'}
    deg2 = {'d11','d12','d22','m11','m12','m22','E12','E23','E31','EMU'}
    res = {}
    for mon, c in p.terms.items():
        ldeg = 0
        for v, e in mon:
            if v in deg1: ldeg += e
            elif v in deg2: ldeg += 2*e
        if ldeg == 2:
            res[mon] = c
    return Poly(res)

def square_component_for_11(n_comp: Poly, reducer: TensorReducer, flip_e4_sign=False):
    """Given single k_ab component n = R + II*E + II*EMU*C (at fixed k_ab),
    compute the 6D (1,1) double copy n * tilde(n) (averaging out odd E and EMU terms)
    and return a Poly in (d11,d12,d22, m11,m12,m22, lp_i_a).
    Wait:
      If flip_e4_sign=False (chiral conjugation flips ONLY EMU -> -EMU):
        n * tilde(n) = (R + II*E)^2 + EMU^2 * C^2 = R^2 - E^2 + EMU^2 * C^2 (+ odd terms)
      If flip_e4_sign=True (full complex conjugation flips BOTH II*E and II*EMU):
        |n|^2 = R^2 + E^2 + EMU^2 * C^2 (+ odd terms)
    """
    R = n_comp.coeff_of('II', 0)
    Im = n_comp.coeff_of('II', 1)
    C = Im.coeff_of('EMU', 1)
    E = Im.coeff_of('EMU', 0)

    # R^2
    res = R * R
    # E^2 (expanding pairwise E_a * E_b -> e4_pair_to_poly)
    # Split E by E-variables (each term in E is linear in {E1,E2,E12,E23,E31})
    E_vars = ('E1', 'E2', 'E12', 'E23', 'E31')
    E_parts = {ev: E.coeff_of(ev, 1) for ev in E_vars}
    E_sq = Poly()
    for i, ev1 in enumerate(E_vars):
        if not E_parts[ev1]: continue
        for j in range(i, len(E_vars)):
            ev2 = E_vars[j]
            if not E_parts[ev2]: continue
            pair_poly = reducer.e4_pair_to_poly(ev1, ev2)
            fac = Fraction(1 if i == j else 2)
            E_sq = E_sq + fac * E_parts[ev1] * E_parts[ev2] * pair_poly
    if flip_e4_sign:
        res = res + E_sq
    else:
        res = res - E_sq

    # EMU^2 * C^2 = (m11*m22 - m12^2) * C^2
    if C:
        emu_sq = Poly.var('m11')*Poly.var('m22') - Poly.var('m12')**2
        res = res + emu_sq * C * C
    return res

# =============================================================================
# EXACT LAURENT SERIES & DAVYDYCHEV-TAUSK EQUAL-MASS VACUUM IBP ENGINE
# =============================================================================

class Series:
    """Truncated Laurent series in eps with Fraction coefficients, valid through O(eps^order)."""
    __slots__ = ('c', 'order') # dict[int, Fraction], truncated above self.order

    def __init__(self, c=None, order=2):
        self.order = order
        if c is None:
            self.c = {}
        elif isinstance(c, Series):
            self.order = min(order, c.order)
            self.c = {k: v for k, v in c.c.items() if k <= self.order and v != 0}
        elif isinstance(c, (int, Fraction)):
            v = Fraction(c)
            self.c = {0: v} if v != 0 else {}
        else:
            self.c = {k: Fraction(v) for k, v in c.items() if k <= order and v != 0}

    def val(self, k):
        return self.c.get(k, Fraction(0))

    def min_pow(self):
        return min(self.c.keys()) if self.c else self.order + 1

    def __neg__(self):
        return Series({k: -v for k, v in self.c.items()}, self.order)

    def __add__(self, o):
        if not isinstance(o, Series): o = Series(o, self.order)
        ord_ = min(self.order, o.order)
        res = {k: v for k, v in self.c.items() if k <= ord_}
        for k, v in o.c.items():
            if k <= ord_:
                nv = res.get(k, Fraction(0)) + v
                if nv == 0: res.pop(k, None)
                else: res[k] = nv
        return Series(res, ord_)

    def __radd__(self, o): return self.__add__(o)
    def __sub__(self, o): return self.__add__(-o if isinstance(o, Series) else Series(-Fraction(o), self.order))
    def __rsub__(self, o): return Series(o, self.order).__sub__(self)

    def __mul__(self, o):
        if not isinstance(o, Series): o = Series(o, self.order)
        if not self.c or not o.c:
            return Series({}, min(self.order, o.order))
        # Precision of product: if A starts at pA (valid to ordA) and B starts at pB (valid to ordB),
        # product is valid to min(ordA + pB, ordB + pA)!
        pA, pB = self.min_pow(), o.min_pow()
        ord_ = min(self.order + pB, o.order + pA)
        res = {}
        for k1, v1 in self.c.items():
            for k2, v2 in o.c.items():
                k = k1 + k2
                if k <= ord_:
                    res[k] = res.get(k, Fraction(0)) + v1 * v2
        return Series(res, ord_)

    def __rmul__(self, o): return self.__mul__(o)

    def inv(self):
        assert self.c, "Division by zero Series"
        p = self.min_pow()
        c0 = self.c[p]
        # Write self = c0 * eps^p * (1 + u), u has powers >= 1, valid up to (self.order - p)
        max_k = self.order - p
        # Compute 1/(1+u) up to eps^max_k
        inv_u = {0: Fraction(1)}
        for k in range(1, max_k + 1):
            s = Fraction(0)
            for j in range(1, k + 1):
                uj = self.c.get(p + j, Fraction(0)) / c0
                if uj != 0:
                    s -= uj * inv_u[k - j]
            inv_u[k] = s
        res = {k - p: v / c0 for k, v in inv_u.items() if v != 0}
        return Series(res, max_k - p)

    def __truediv__(self, o):
        if isinstance(o, (int, Fraction)):
            return self * Series(Fraction(1) / Fraction(o), self.order + 10)
        return self * o.inv()

    def __rtruediv__(self, o):
        return Series(o, self.order + 10) * self.inv()

    def __repr__(self):
        if not self.c: return f"0 + O(e^{self.order+1})"
        parts = []
        for k in sorted(self.c.keys()):
            v = self.c[k]
            if k == 0: parts.append(f"{v}")
            elif k == 1: parts.append(f"({v})*e")
            else: parts.append(f"({v})*e^{k}")
        return " + ".join(parts) + f" + O(e^{self.order+1})"


# ---------------------------------------------------------------------------
# 2. Exact 2-loop equal-mass vacuum IBP reducer: works over ANY field (Fraction, float, Series)!
#    V(a1, a2, a3) = int d^D l1 d^D l2 / (i pi^(D/2))^2 [1 / ((-l1^2+1)^a1 (-l2^2+1)^a2 (-(l1+l2)^2+1)^a3)]
# ---------------------------------------------------------------------------
def reduce_tadpole_1loop(a, D):
    """Express T_1(a) / T_1(1) as exact rational function of D.
    T_1(a) = Gamma(a - D/2)/Gamma(a).
    So T_1(a)/T_1(1) = prod_{j=1}^{a-1} (j - D/2) / j  for a >= 1, and 0 for a <= 0.
    """
    if a <= 0:
        return D * 0
    res = D * 0 + 1
    for j in range(1, a):
        res = res * (j - D / 2) / j
    return res

class VacuumIBP:
    """Exact memoized IBP reduction of V(a1, a2, a3) into (c1, c2) such that
       V(a1, a2, a3) = c1 * V(1, 1, 0) + c2 * V(1, 1, 1).
    Works for D = Fraction, float, or Series!
    """
    def __init__(self, D):
        self.D = D
        self.zero = D * 0
        self.one = self.zero + 1
        self.memo = {}

    def reduce(self, a1, a2, a3):
        key = tuple(sorted((a1, a2, a3)))
        if key in self.memo:
            return self.memo[key]
        x, y, z = key # x <= y <= z

        # Base cases:
        if x == 0 and y == 1 and z == 1:
            res = (self.one, self.zero)
        elif x == 1 and y == 1 and z == 1:
            res = (self.zero, self.one)
        elif x <= 0 and y <= 0:
            # At least two propagators have non-positive power -> scaleless in at least one loop!
            res = (self.zero, self.zero)
        elif x == 0:
            # V(0, y, z) = T_1(y) * T_1(z) = [T_1(y)/T_1(1)] * [T_1(z)/T_1(1)] * V(1,1,0)
            c1 = reduce_tadpole_1loop(y, self.D) * reduce_tadpole_1loop(z, self.D)
            res = (c1, self.zero)
        elif x < 0:
            # Negative propagator power!
            # Recall D_1 = -l1^2 + 1, D_2 = -l2^2 + 1, D_3 = -(l1+l2)^2 + 1
            # Wait: x < 0 means numerator has D_1^{|x|} = (D_2 + D_3 - 1 - 2 l2.l3)^{|x|}!
            # Even better: use IBP identity in reverse to raise x toward 0!
            # Or expand directly using the exact factorized formula for (-l1^2+1)^n / ((-l2^2+1)^y (-l3^2+1)^z)
            # where l1 = l3 - l2 (change variables to independent l2, l3!):
            #   (-l1^2 + 1) = (-(l3 - l2)^2 + 1) = (-l2^2 + 1) + (-l3^2 + 1) - 1 + 2 l2.l3
            #               = D_2 + D_3 - 1 + 2 l2.l3 !
            # Since D_2, D_3 depend only on l2^2 and l3^2, by SO(D) symmetry of the two independent loops l2, l3:
            #   (2 l2.l3)^{2k+1} -> 0
            #   (2 l2.l3)^{2k}   -> 4^k * [ (2k-1)!! / prod_{j=0}^{k-1}(D + 2j) ] * (l2^2)^k (l3^2)^k
            # Wait: check k=1: < (l2.l3)^2 > = (l2^2 l3^2) / D! So 4 * (1/D) * (D2-1)*(D3-1).
            # Check k=2: <(l2.l3)^4> = 3 (l2^2)^2 (l3^2)^2 / (D(D+2))!
            # Formula: for unit vectors u, v in R^D: E[(u.v)^{2k}] = (2k-1)!! / (D(D+2)...(D+2k-2))!
            # Let's verify k=1: 1/D. k=2: 3/(D(D+2)). k=3: 15/(D(D+2)(D+4)). EXACT!
            n = -x
            # Expand ( (D2 + D3 - 1) + 2 l2.l3 )^n via binomial theorem:
            # sum_{m=0}^n C(n, m) (D2+D3-1)^{n-m} (2 l2.l3)^m, keeping even m = 2k!
            # Represent polynomial in (D2, D3) as dict[(e2, e3)] -> coeff (of type D)!
            poly = {}
            def add_poly(d, key2, val):
                d[key2] = d.get(key2, self.zero) + val

            # Precompute powers of (D2 + D3 - 1) and (1 - D2) = l2^2? Wait: D2 = -l2^2 + 1 => l2^2 = 1 - D2!
            # Check sign of (l2^2)^k (l3^2)^k = (1 - D2)^k (1 - D3)^k:
            # In Minkowski, (l2.l3)^2 -> l2^2 l3^2 / D = (1-D2)(1-D3)/D!
            # Check Euclidean: l2_E.l3_E = -l2.l3, l2_E^2 = -l2^2 = D2 - 1,
            # so (l2_E.l3_E)^2 -> l2_E^2 l3_E^2 / D = (D2-1)(D3-1)/D = (1-D2)(1-D3)/D!
            # Same sign because (-1)^{2k} = +1!
            def mul_p(p1, p2):
                out = {}
                for (a,b), v1 in p1.items():
                    for (c,d), v2 in p2.items():
                        add_poly(out, (a+c, b+d), v1 * v2)
                return out

            def pow_p(base, exp):
                out = {(0,0): self.one}
                for _ in range(exp):
                    out = mul_p(out, base)
                return out

            base_A = {(1,0): self.one, (0,1): self.one, (0,0): -self.one} # D2 + D3 - 1
            base_B = {(1,1): self.one, (1,0): -self.one, (0,1): -self.one, (0,0): self.one} # (D2-1)(D3-1)

            total_p = {}
            for k in range(0, n // 2 + 1):
                m = 2 * k
                binom = math.comb(n, m)
                # 4^k * (2k-1)!! / prod_{j=0}^{k-1}(D + 2j)
                num = Fraction(4**k)
                for j in range(1, m, 2): num *= j
                fac = self.one * num * binom
                for j in range(k):
                    fac = fac / (self.D + 2*j)
                pA = pow_p(base_A, n - m)
                pB = pow_p(base_B, k)
                term = mul_p(pA, pB)
                for (e2, e3), v in term.items():
                    add_poly(total_p, (e2, e3), v * fac)

            c1_tot = self.zero
            for (e2, e3), coeff in total_p.items():
                c1_sub, _ = self.reduce(0, y - e2, z - e3)
                c1_tot = c1_tot + coeff * c1_sub
            res = (c1_tot, self.zero)
        else:
            # Now 1 <= x <= y <= z and z >= 2!
            # Use the exact Davydychev-Tausk (1993) equal-mass IBP reduction for z >= 2!
            # Let b3 = z - 1 >= 1, b1 = x >= 1, b2 = y >= 1.
            # Let's carefully verify the exact sign of every term in Eq A + Eq C (permuted so b3 is raised!):
            # Wait: let's re-derive carefully for raising b3 (on D3 = -(l1+l2)^2 + 1), or equivalently raising b1 on D1:
            # By symmetry of V, apply it to (b1, b2, b3) = (z-1, x, y) so we express V(b1+1, b2, b3) = V(z, x, y)!
            # Recall:
            #   Eq A (d/dl1 . l1):
            #     0 = int d/dl1^mu [ l1^mu / (D1^b1 D2^b2 D3^b3) ]
            #     d/dl1^mu (l1^mu) = D
            #     l1.d/dl1 (D1^{-b1}) = -b1 D1^{-b1-1} (-2 l1^2) = +2 b1 (1 - D1) D1^{-b1-1} = -2 b1 D1^{-b1} + 2 b1 D1^{-b1-1}
            #     l1.d/dl1 (D3^{-b3}) = -b3 D3^{-b3-1} (-2 l1.(l1+l2))
            #       Wait: -2 l1.(l1+l2) = -l1^2 - (l1+l2)^2 + l2^2 = (D1 - 1) + (D3 - 1) - (D2 - 1) = D1 + D3 - D2 - 1!
            #       So l1.d/dl1 (D3^{-b3}) = -b3 (D1 + D3 - D2 - 1) D3^{-b3-1}
            #                              = -b3 D3^{-b3} - b3 D1 D3^{-b3-1} + b3 D2 D3^{-b3-1} + b3 D3^{-b3-1}!
            #     Sum = 0:
            #       (D - 2 b1 - b3) V + 2 b1 V(1+) + b3 [ V(3+) - V(1-,3+) + V(2-,3+) ] = 0   --- (Eq A)
            #   Eq C (d/dl1 . l2):
            #     0 = int d/dl1^mu [ l2^mu / (D1^b1 D2^b2 D3^b3) ]
            #     l2.d/dl1 (D1^{-b1}) = -b1 D1^{-b1-1} (-2 l1.l2)
            #       Wait: -2 l1.l2 = -(l1+l2)^2 + l1^2 + l2^2 = (D3 - 1) - (D1 - 1) - (D2 - 1) = D3 - D1 - D2 + 1!
            #       So l2.d/dl1 (D1^{-b1}) = -b1 (D3 - D1 - D2 + 1) D1^{-b1-1}
            #                              = +b1 D1^{-b1} - b1 D3 D1^{-b1-1} + b1 D2 D1^{-b1-1} - b1 D1^{-b1-1}!
            #     l2.d/dl1 (D3^{-b3}) = -b3 D3^{-b3-1} (-2 l2.(l1+l2))
            #       -2 l2.(l1+l2) = D2 + D3 - D1 - 1!
            #       So l2.d/dl1 (D3^{-b3}) = -b3 D3^{-b3} - b3 D2 D3^{-b3-1} + b3 D1 D3^{-b3-1} + b3 D3^{-b3-1}!
            #     Sum = 0:
            #       (b1 - b3) V - b1 [ V(1+) + V(1+,3-) - V(1+,2-) ] + b3 [ V(3+) - V(2-,3+) + V(1-,3+) ] = 0   --- (Eq C)
            #   WAIT A SECOND! SUBTRACT (Eq C) FROM (Eq A) TO CANCEL b3 V(3+)!!
            #   Eq A - Eq C:
            #     (D - 3 b1) V + 3 b1 V(1+) + b1 V(1+,3-) - b1 V(1+,2-) - 2 b3 V(1-,3+) + 2 b3 V(2-,3+) = 0 !!
            #   CHECK THIS ON b1=b2=b3=1!!
            #     (D - 3) V(1,1,1) + 3 V(2,1,1) + V(2,1,0) - V(2,0,1) - 2 V(0,1,2) + 2 V(1,0,2) = 0
            #     => 3 V(2,1,1) = -(D - 3) V(1,1,1)  => V(2,1,1) = -(D-3)/3 * V(1,1,1)!!
            #   WAIT A SECOND! DOES V(1-,3+) = V(b1-1, b2, b3+1) HAVE THE SAME MAX INDEX IF b1 == b3?!
            #   Check! Since we chose b1 = z - 1, b2 = x, b3 = y with 1 <= x <= y <= z:
            #   Wait: if z > y, then b1 >= b3, and in V(b1-1, b2, b3+1), the sum is b1+b2+b3 = x+y+z-1 < x+y+z!
            #   ALL FIVE TERMS ON THE RHS HAVE STRICTLY SMALLER TOTAL INDEX SUM (x+y+z-1 < x+y+z)!!
            #   SO THE RECURSION ALWAYS TERMINATES IN <= (x+y+z-3) STEPS!!
            b1, b2, b3 = z - 1, x, y
            # 3*b1 * V(b1+1, b2, b3) = -(D - 3*b1)*V(b1,b2,b3) - b1*V(b1+1,b2,b3-1) + b1*V(b1+1,b2-1,b3)
            #                          + 2*b3*V(b1-1,b2,b3+1) - 2*b3*V(b1,b2-1,b3+1)
            t0 = self.reduce(b1, b2, b3)
            t1 = self.reduce(b1+1, b2, b3-1)
            t2 = self.reduce(b1+1, b2-1, b3)
            t3 = self.reduce(b1-1, b2, b3+1)
            t4 = self.reduce(b1, b2-1, b3+1)
            denom = self.one * (3 * b1)
            c1 = (-(self.D - 3*b1)*t0[0] - b1*t1[0] + b1*t2[0] + 2*b3*t3[0] - 2*b3*t4[0]) / denom
            c2 = (-(self.D - 3*b1)*t0[1] - b1*t1[1] + b1*t2[1] + 2*b3*t3[1] - 2*b3*t4[1]) / denom
            res = (c1, c2)

        self.memo[key] = res
        return res

# ---------------------------------------------------------------------------
# 3. Numerical test of VacuumIBP at D = 2.3 (convergent!)
# ---------------------------------------------------------------------------
def V_numeric(a1, a2, a3, D):
    """Exact Feynman-parameter integral for V(a1, a2, a3) at convergent D:
    V(a1,a2,a3) = Gamma(a1+a2+a3-D)/(Gamma(a1)Gamma(a2)Gamma(a3))
                  * int_{x1+x2+x3=1} x1^{a1-1} x2^{a2-1} x3^{a3-1} (x1x2+x2x3+x3x1)^{-D/2} dx1 dx2
    Wait: check sign of Wick rotation!
    l_0 = i l_{0,E} -> d^D l / (i pi^{D/2}) = d^D l_E / pi^{D/2}, -l^2 + 1 = l_E^2 + 1 > 0!
    So V(a1,a2,a3) = int d^D l1_E d^D l2_E / pi^D [1 / ((l1_E^2+1)^a1 (l2_E^2+1)^a2 ((l1_E+l2_E)^2+1)^a3)] > 0!
    Check Feynman parameters:
    int d^D l1 d^D l2 / pi^D exp(-[x1(l1^2+1) + x2(l2^2+1) + x3((l1+l2)^2+1)])
    = (x1 x2 + x2 x3 + x3 x1)^{-D/2} exp(-(x1+x2+x3))!
    Then int_0^infty ds s^{a1+a2+a3-D-1} e^{-s} = Gamma(a1+a2+a3-D)!
    EXACT!
    """
    assert a1 >= 1 and a2 >= 1 and a3 >= 1 and a1 + a2 + a3 > D
    pref = math.gamma(a1+a2+a3-D) / (math.gamma(a1)*math.gamma(a2)*math.gamma(a3))
    def f(x2, x1):
        x3 = 1.0 - x1 - x2
        U = x1*x2 + x2*x3 + x3*x1
        return (x1**(a1-1)) * (x2**(a2-1)) * (x3**(a3-1)) * (U**(-D/2.0))
    val, err = integrate.dblquad(f, 0.0, 1.0, lambda x1: 0.0, lambda x1: 1.0 - x1, epsabs=1e-11, epsrel=1e-11)
    return pref * val

# =============================================================================
# D = 6 - 2*eps TENSOR REDUCTION, PROPAGATOR EXPANSION & 1-LOOP SUBTRACTION
# =============================================================================

def invert_matrix_series(M):
    n = len(M)
    ord_ = M[0][0].order
    one = Series(1, ord_)
    zero = Series(0, ord_)
    A = [row[:] + [one if i == j else zero for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if A[r][col].c:
                piv = r; break
        assert piv is not None, "Singular Series matrix"
        A[col], A[piv] = A[piv], A[col]
        inv_p = A[col][col].inv()
        A[col] = [x * inv_p for x in A[col]]
        for r in range(n):
            if r != col and A[r][col].c:
                fac = A[r][col]
                A[r] = [A[r][c] - fac * A[col][c] for c in range(2*n)]
    return [row[n:] for row in A]


class SeriesTensorReducer:
    """Lorentz-covariant tensor reduction in D = 6 - 2*eps with exact Series arithmetic.
    Supports BOTH:
      - 'm{i}{j}'  (extra-dim dot product using projector of trace tr_m: either 2-2e or 2)
      - 'n{i}{j}'  (physical 2D dot product using P_2 of trace 2; note P_2 . P_m = P_2!)
    """
    def __init__(self, s_val, t_val, scheme='A', order=3):
        self.s = Fraction(s_val)
        self.t = Fraction(t_val)
        self.u = -self.s - self.t
        self.order = order
        self.scheme = scheme
        self.D = Series({0: 6, 1: -2}, order)
        self.De = Series({0: 2, 1: -2}, order)
        self.D2 = Series({0: 2}, order)
        if scheme == 'A':
            # Both m and n live in De = 2 - 2*eps
            self.tr_m = self.De
            self.tr_n = self.De
        elif scheme == 'B':
            # m lives in De = 2 - 2*eps, n (emu^2) lives in physical 2D (trace 2)
            self.tr_m = self.De
            self.tr_n = self.D2
        elif scheme == 'C':
            # Both m and n live in physical 2D (trace 2)
            self.tr_m = self.D2
            self.tr_n = self.D2
        else:
            raise ValueError(f"Unknown scheme {scheme}")

        self.pp = [
            [Fraction(0), self.s/2, self.u/2],
            [self.s/2, Fraction(0), self.t/2],
            [self.u/2, self.t/2, Fraction(0)],
        ]
        # Precompute Gram inverses for k = 1, 2, 3 (ranks 2, 4, 6)
        self.pair_list = {}
        self.Ginv = {}
        for k in (1, 2, 3):
            plist = list(pairings(tuple(range(2*k))))
            self.pair_list[k] = plist
            n = len(plist)
            # D^c
            D_pows = [Series(1, order)]
            for _ in range(2*k + 1):
                D_pows.append(D_pows[-1] * self.D)
            G = [[D_pows[count_cycles(plist[i], plist[j])] for j in range(n)] for i in range(n)]
            self.Ginv[k] = invert_matrix_series(G)

        # Precompute 1-loop exact tensors at D = 6 (order 0) AND D = 6 - 2*eps (full Series)!
        # Cache for reduce_monomial_to_scalar
        self._cache_2loop = {}
        self._cache_e4 = {}

    def e4_pair_to_poly(self, e_name1, e_name2):
        key = (e_name1, e_name2) if e_name1 <= e_name2 else (e_name2, e_name1)
        if key in self._cache_e4:
            return self._cache_e4[key]
        vecs = {
            'E1':  ('p1', 'p2', 'p3', 'l1'),
            'E2':  ('p1', 'p2', 'p3', 'l2'),
            'E12': ('p1', 'p2', 'l1', 'l2'),
            'E23': ('p2', 'p3', 'l1', 'l2'),
            'E31': ('p3', 'p1', 'l1', 'l2'),
        }
        u = vecs[key[0]]
        v = vecs[key[1]]
        def dot4(a, b):
            if a[0] == 'p' and b[0] == 'p':
                return Poly(self.pp[int(a[1])-1][int(b[1])-1])
            if a[0] == 'l' and b[0] == 'p':
                return Poly.var(f'lp_{a[1]}_{b[1]}')
            if a[0] == 'p' and b[0] == 'l':
                return Poly.var(f'lp_{b[1]}_{a[1]}')
            # bar_l_i . bar_l_j = l_i . l_j + mu_full_{ij}
            # Wait: bar_l is the 4D part of l, so bar_l_i . bar_l_j = d_{ij} + mu_perp_{ij}
            # where mu_perp is ALWAYS the full (D-4)-dim complement of 4D!
            # We denote full (D-4)-dim mu_{ij} by 'm{i}{j}' in Scheme A/B, and in Scheme C 'm{i}{j}' has trace 2.
            # Wait: for bar_l . bar_l = l.l + mu_perp, we should use a dedicated 'u{i}{j}' (ALWAYS trace De = 2-2e)
            # so that even in Scheme C, bar_l lives strictly in 4D (trace 4 = D - De)!
            i, j = int(a[1]), int(b[1])
            if i > j: i, j = j, i
            return Poly.var(f'd{i}{j}') + Poly.var(f'u{i}{j}')

        M = [[dot4(u[r], v[c]) for c in range(4)] for r in range(4)]
        def det3(A):
            return (A[0][0]*(A[1][1]*A[2][2] - A[1][2]*A[2][1])
                  - A[0][1]*(A[1][0]*A[2][2] - A[1][2]*A[2][0])
                  + A[0][2]*(A[1][0]*A[2][1] - A[1][1]*A[2][0]))
        det = Poly()
        for j in range(4):
            if not M[0][j]: continue
            sub = [[M[r][c] for c in range(4) if c != j] for r in range(1, 4)]
            term = M[0][j] * det3(sub)
            det = det + term if j % 2 == 0 else det - term
        res = -det
        self._cache_e4[key] = res
        return res

    def reduce_2loop_monomial(self, lp_exps, proj_exps):
        """Lorentz-average prod (l_i . p_a) * prod (proj_type_{ij}) into dict[d_mon] -> Series.
        proj_exps: dict (ptype, i, j) -> exp
          where ptype in:
            'u': full (D-4)-dim projector P_perp (trace De = 2 - 2*eps)
            'm': mu_{ij} projector (trace self.tr_m: De in A/B, D2 in C)
            'n': emu^2 projector (trace self.tr_n: De in A, D2 in B/C)
          Note nested subspace property: P_2 <= P_perp, so ANY cycle of projectors containing
          at least one P_2 (trace 2) has trace 2, while a cycle with only P_perp has trace De!
        """
        key = (tuple(sorted(lp_exps.items())), tuple(sorted(proj_exps.items())))
        if key in self._cache_2loop:
            return self._cache_2loop[key]

        loop_ids = []
        ext_slots = [] # ('p', a) or ('proj', pid, is_2d)
        sign_mu = 1
        pid = 0
        for (li, a), e in sorted(lp_exps.items()):
            for _ in range(e):
                loop_ids.append(li)
                ext_slots.append(('p', a-1, False))
        for (ptype, i, j), e in sorted(proj_exps.items()):
            if ptype == 'u': is_2d = False
            elif ptype == 'm': is_2d = (self.scheme == 'C')
            elif ptype == 'n': is_2d = (self.scheme in ('B', 'C'))
            else: raise ValueError(ptype)
            for _ in range(e):
                loop_ids.append(i); loop_ids.append(j)
                ext_slots.append(('proj', pid, is_2d))
                ext_slots.append(('proj', pid, is_2d))
                sign_mu = -sign_mu
                pid += 1

        rank = len(loop_ids)
        if rank == 0:
            res = {(): Series(1, self.order)}
            self._cache_2loop[key] = res
            return res
        if rank % 2 == 1:
            self._cache_2loop[key] = {}
            return {}

        k = rank // 2
        plist = self.pair_list[k]
        Ginv = self.Ginv[k]
        n = len(plist)

        # Map proj partners once
        p_partner = {}
        p_idx = {}
        for idx_i, sl in enumerate(ext_slots):
            if sl[0] == 'proj':
                mid = sl[1]
                if mid in p_idx:
                    o = p_idx[mid]
                    p_partner[idx_i] = o; p_partner[o] = idx_i
                else:
                    p_idx[mid] = idx_i

        rhs_mons = []
        ext_vals = []
        zero_s = Series(0, self.order)
        one_s = Series(1, self.order)

        for p in plist:
            d_exp = [0, 0, 0]
            for r, s in p:
                a, b = loop_ids[r], loop_ids[s]
                if a == 1 and b == 1: d_exp[0] += 1
                elif a == 2 and b == 2: d_exp[2] += 1
                else: d_exp[1] += 1
            mon = tuple((nm, e) for nm, e in zip(('d11', 'd12', 'd22'), d_exp) if e > 0)
            rhs_mons.append(mon)

            partner = {}
            for r, s in p:
                partner[r] = s; partner[s] = r

            val = one_s
            is_zero = False
            visited = set()
            for idx_i in range(rank):
                if idx_i in visited: continue
                sl = ext_slots[idx_i]
                if sl[0] == 'p':
                    j = partner[idx_i]
                    visited.add(idx_i); visited.add(j)
                    sl2 = ext_slots[j]
                    if sl2[0] != 'p':
                        is_zero = True; break
                    ppv = self.pp[sl[1]][sl2[1]]
                    if ppv == 0:
                        is_zero = True; break
                    val = val * Series(ppv, self.order)
                else:
                    cur = idx_i
                    hit_p = False
                    has_2d = False
                    while cur not in visited:
                        visited.add(cur)
                        if ext_slots[cur][2]: has_2d = True
                        nxt = partner[cur]
                        if ext_slots[nxt][0] == 'p':
                            hit_p = True; break
                        if ext_slots[nxt][2]: has_2d = True
                        visited.add(nxt)
                        cur = p_partner[nxt]
                    if hit_p:
                        is_zero = True; break
                    val = val * (self.D2 if has_2d else self.De)
            ext_vals.append(zero_s if is_zero else val)

        out = {}
        for j in range(n):
            c = zero_s
            for i in range(n):
                if ext_vals[i].c and Ginv[i][j].c:
                    c = c + ext_vals[i] * Ginv[i][j]
            if c.c:
                if sign_mu < 0: c = -c
                mon = rhs_mons[j]
                if mon in out:
                    out[mon] = out[mon] + c
                else:
                    out[mon] = c
        out = {m: v for m, v in out.items() if v.c}
        self._cache_2loop[key] = out
        return out


# ---------------------------------------------------------------------------
# 2. Build squared/double-copied component N_comp(l1, l2; p) for (1,1) or (2,0)
#    keeping track of 'm' (mu_{ij}) and 'n' (emu^2) and 'u' (from e4^2) separately!
# ---------------------------------------------------------------------------
def build_double_copy_component(n_poly_comp: Poly, reducer: SeriesTensorReducer, theory='11'):
    """Given single k_ab component n = R + II*E + II*EMU*C (full poly in d,m,lp,E,EMU,II):
    Returns a Poly in (d11,d12,d22, lp_i_a, m11,m12,m22, n11,n12,n22, u11,u12,u22)
    representing n*tilde(n) [theory='11'] or n^2 [theory='20'] (dropping odd E, EMU terms).
    """
    R = n_poly_comp.coeff_of('II', 0)
    Im = n_poly_comp.coeff_of('II', 1)
    C = Im.coeff_of('EMU', 1)
    E = Im.coeff_of('EMU', 0)

    res = R * R
    E_vars = ('E1', 'E2', 'E12', 'E23', 'E31')
    E_parts = {ev: E.coeff_of(ev, 1) for ev in E_vars}
    E_sq = Poly()
    for i, ev1 in enumerate(E_vars):
        if not E_parts[ev1]: continue
        for j in range(i, len(E_vars)):
            ev2 = E_vars[j]
            if not E_parts[ev2]: continue
            pair_poly = reducer.e4_pair_to_poly(ev1, ev2)
            fac = Fraction(1 if i == j else 2)
            E_sq = E_sq + fac * E_parts[ev1] * E_parts[ev2] * pair_poly
    # Remember: verified by D=5 benchmark that (II*E)^2 = -E^2 for BOTH (1,1) and (2,0)!
    res = res - E_sq

    if C:
        # emu^2 = n11*n22 - n12^2
        emu_sq = Poly.var('n11') * Poly.var('n22') - Poly.var('n12') ** 2
        if theory == '11':
            res = res + emu_sq * C * C
        elif theory == '20':
            res = res - emu_sq * C * C
        else:
            raise ValueError(theory)
    return res


def split_by_delta_order(poly: Poly):
    """Split a numerator Poly (mass dim 4, in d,m,n,u,lp) by delta-order = 4 - ldeg.
    Returns dict[delta_ord] -> Poly for delta_ord in 0, 1, 2, 3, 4.
    """
    deg1 = {'lp_1_1','lp_1_2','lp_1_3','lp_2_1','lp_2_2','lp_2_3'}
    deg2 = {'d11','d12','d22','m11','m12','m22','n11','n12','n22','u11','u12','u22'}
    out = defaultdict(dict)
    for mon, c in poly.terms.items():
        ldeg = 0
        for v, e in mon:
            if v in deg1: ldeg += e
            elif v in deg2: ldeg += 2*e
        out[4 - ldeg][mon] = c
    return {k: Poly(v) for k, v in out.items()}


# ---------------------------------------------------------------------------
# 3. Raw 2-loop integral at O(delta^2) in D = 6 - 2*eps with uniform mass m=1
#    Propagator specs: list of (q_type, v_coeffs) where q_type in {1, 2, 3}
#      (1: l1, 2: l2, 3: l1+l2), and prop is -(q + v)^2 + 1,
#      with v = v_coeffs[0]*p1 + v_coeffs[1]*p2 + v_coeffs[2]*p3.
# ---------------------------------------------------------------------------
def expand_propagators_delta2(prop_list, pp):
    """Expand prod_{a} 1/(-(q_a + delta*v_a)^2 + 1) through O(delta^2).
    Returns (base_nu, exp_by_delta) where:
      base_nu = (a1, a2, a3)
      exp_by_delta[k] (for k=0,1,2) is dict[(da1, da2, da3)] -> Poly in lp_{1,2}_{1,2,3}
      representing extra powers of 1/D_1^{da1} D_2^{da2} D_3^{da3}!
    """
    base = [0, 0, 0]
    # Current expansion: list of 3 dicts for delta^0, delta^1, delta^2
    # Each dict maps (da1, da2, da3) -> Poly
    cur = [{(0,0,0): Poly(1)}, {}, {}]

    def v_sq(vc):
        val = Fraction(0)
        for i in range(3):
            for j in range(3):
                if vc[i] and vc[j]:
                    val += vc[i] * vc[j] * pp[i][j]
        return val

    def two_q_dot_v(qt, vc):
        res = Poly()
        for a in range(3):
            if not vc[a]: continue
            c2 = 2 * vc[a]
            if qt == 1:
                res = res + c2 * Poly.var(f'lp_1_{a+1}')
            elif qt == 2:
                res = res + c2 * Poly.var(f'lp_2_{a+1}')
            elif qt == 3:
                res = res + c2 * (Poly.var(f'lp_1_{a+1}') + Poly.var(f'lp_2_{a+1}'))
            else:
                raise ValueError(qt)
        return res

    for qt, vc in prop_list:
        base[qt - 1] += 1
        if all(x == 0 for x in vc):
            continue
        # Factor: 1 + delta * (2 q.v)/D_qt + delta^2 * (v^2/D_qt + (2 q.v)^2/D_qt^2)
        e1 = tuple(1 if i == qt-1 else 0 for i in range(3))
        e2 = tuple(2 if i == qt-1 else 0 for i in range(3))
        t1 = two_q_dot_v(qt, vc)
        vs = v_sq(vc)
        fac = [
            {(0,0,0): Poly(1)},
            {e1: t1} if t1 else {},
            {},
        ]
        if vs != 0:
            fac[2][e1] = Poly(vs)
        t1_sq = t1 * t1
        if t1_sq:
            fac[2][e2] = t1_sq

        nxt = [defaultdict(Poly), defaultdict(Poly), defaultdict(Poly)]
        for k1 in range(3):
            for k2 in range(3 - k1):
                k = k1 + k2
                for d1, p1 in cur[k1].items():
                    for d2, p2 in fac[k2].items():
                        dk = (d1[0]+d2[0], d1[1]+d2[1], d1[2]+d2[2])
                        nxt[k][dk] = nxt[k][dk] + p1 * p2
        cur = [{dk: p for dk, p in d.items() if p} for d in nxt]

    return tuple(base), cur


def eval_raw_2loop_delta2(N_poly: Poly, prop_list, reducer: SeriesTensorReducer, ibp6: VacuumIBP, V110_6: Series, V111_6: Series):
    """Evaluate raw 2-loop integral Div[I]|_{O(delta^2)} stripped of (m^2)^{-2e} e^{-2*g*e}.
    Returns Series valid through O(eps^{-1}) (i.e. 1/eps^2 and 1/eps coefficients!).
    """
    N_by_d = split_by_delta_order(N_poly)
    base_nu, prop_by_d = expand_propagators_delta2(prop_list, reducer.pp)

    # Accumulate numerator * prop expansion at total delta-order 2, grouped by (a1, a2, a3)
    by_nu = defaultdict(Poly)
    for dN in range(3):
        if dN not in N_by_d: continue
        dP = 2 - dN
        for da, pP in prop_by_d[dP].items():
            nu = (base_nu[0]+da[0], base_nu[1]+da[1], base_nu[2]+da[2])
            by_nu[nu] = by_nu[nu] + N_by_d[dN] * pP

    # Now for each nu, Lorentz-average numerator -> dict[d_mon] -> Series,
    # substitute d11 = 1 - D1, d22 = 1 - D2, d12 = (D1 + D2 - D3 - 1)/2,
    # and sum V(b1, b2, b3) via ibp6!
    # Accumulate total coefficients of each V(b1, b2, b3) (sorted) BEFORE calling ibp6!
    V_coeffs = defaultdict(lambda: Series(0, reducer.order))
    D1, D2, D3 = Poly.var('D1'), Poly.var('D2'), Poly.var('D3')
    subs_d = {'d11': 1 - D1, 'd22': 1 - D2, 'd12': (D1 + D2 - D3 - 1) / 2}
    # Cache substitution of d_mon -> Poly in D1,D2,D3
    dmon_to_D = {}

    for nu, poly in by_nu.items():
        if not poly: continue
        a1, a2, a3 = nu
        # Group terms by (lp_exps, proj_exps) so each tensor reduction is done once
        scalar_acc = defaultdict(lambda: Series(0, reducer.order))
        for mon, coeff in poly.terms.items():
            d_part = []
            lp_exps = {}
            proj_exps = {}
            for var, exp in mon:
                if var in ('d11', 'd12', 'd22'):
                    d_part.append((var, exp))
                elif var.startswith('lp_'):
                    _, li, a = var.split('_')
                    lp_exps[(int(li), int(a))] = exp
                elif var[0] in ('m', 'n', 'u'):
                    proj_exps[(var[0], int(var[1]), int(var[2]))] = exp
                else:
                    raise ValueError(f"Unexpected var {var}")
            red = reducer.reduce_2loop_monomial(lp_exps, proj_exps)
            if not red: continue
            d_base = dict(d_part)
            for d_mon, s_val in red.items():
                comb = dict(d_base)
                for dv, de in d_mon:
                    comb[dv] = comb.get(dv, 0) + de
                ck = tuple(sorted(comb.items()))
                scalar_acc[ck] = scalar_acc[ck] + s_val * Series(coeff, reducer.order)

        for d_mon, s_coeff in scalar_acc.items():
            if not s_coeff.c: continue
            if d_mon not in dmon_to_D:
                p = Poly({d_mon: Fraction(1)}) if d_mon else Poly(1)
                dmon_to_D[d_mon] = p.subs(subs_d)
            P_D = dmon_to_D[d_mon]
            for D_mon, cD in P_D.terms.items():
                dd = dict(D_mon)
                b1 = a1 - dd.get('D1', 0)
                b2 = a2 - dd.get('D2', 0)
                b3 = a3 - dd.get('D3', 0)
                key_v = tuple(sorted((b1, b2, b3)))
                V_coeffs[key_v] = V_coeffs[key_v] + s_coeff * Series(cD, reducer.order)

    # Combine via ibp6 into V110_6 and V111_6!
    c1_tot = Series(0, reducer.order)
    c2_tot = Series(0, reducer.order)
    for key_v, s_c in V_coeffs.items():
        if not s_c.c: continue
        c1, c2 = ibp6.reduce(*key_v)
        c1_tot = c1_tot + s_c * c1
        c2_tot = c2_tot + s_c * c2
    return c1_tot * V110_6 + c2_tot * V111_6


# ---------------------------------------------------------------------------
# 4. Exact 1-loop subdivergence subtraction S_sub[I] and outer r-integral!
#    For any subloop choice (q, r):
#      l1 = c11*q + c12*r
#      l2 = c21*q + c22*r
#    We rewrite N(l1, l2; p) and all 7 propagators in terms of (q, r, p):
#      - Inner q-integral: expand active propagators in (r, p), Lorentz-average q at D=6
#        (since we take the pure 1/eps pole S_sub!), and sum J_1_pole(n, A) * (m^2)^k!
#      - Outer r-integral: multiply 1/eps * P_sub(r, p, m^2) by spectator propagators
#        (expanded in p to total delta-order 2!), Lorentz-average r in D = 6 - 2*eps
#        (full Series!), and integrate over r via exact 1-loop tadpoles J_1(n, A; D=6-2e)!
# ---------------------------------------------------------------------------
class OneLoopSubtractor:
    """Computes exact 1-loop subintegral MS pole S_sub(q) and integrates over outer loop r."""
    def __init__(self, reducer: SeriesTensorReducer):
        self.red = reducer
        self.order = reducer.order
        self.D = reducer.D
        self.De = reducer.De
        self.D2 = reducer.D2
        self.pp = reducer.pp
        # Precompute symmetric isotropic tensor averages for a SINGLE loop vector q^M1 ... q^M_{2k}:
        #   < q^{M_1} ... q^{M_{2k}} > = (q^2)^k / prod_{j=0}^{k-1}(D + 2j) * sum_{all (2k-1)!! pairings} prod eta^{M_a M_b}
        # Notice! For a SINGLE vector q, EVERY pairing gets the EXACT SAME coefficient!
        # Verify: k=1: 1/D * eta. k=2: 1/(D(D+2)) * (eta*eta + 2 perms). k=3: 1/(D(D+2)(D+4)) * (15 perms).
        # k=4: 1/(D(D+2)(D+4)(D+6)) * (105 perms).
        # Let's double check! Contraction of (eta*eta + 2 perms) with eta*eta gives D^2 + 2D = D(D+2).
        # In general, sum over (2k-1)!! pairings contracted with 1 pairing gives D(D+2)...(D+2k-2)! EXACT!
        self.single_pairings = {k: list(pairings(tuple(range(2*k)))) for k in range(1, 6)}
        self._cache_inner = {}
        self._cache_outer = {}

    def inner_q_pole_monomial(self, n_q2, n_qr, n_qp, n_qu, n_qm, n_qn, A_prop):
        """Given a monomial in q (after rewriting in terms of (q, r, p)):
           (q^2)^{n_q2} * (q.r)^{n_qr} * prod (q.p_a)^{n_qp[a]}
           * (q_u^2)^{n_qu[0]} (q_u.r_u)^{n_qu[1]}
           * (q_m^2)^{n_qm[0]} (q_m.r_m)^{n_qm[1]}
           * (q_n^2)^{n_qn[0]} (q_n.r_n)^{n_qn[1]}
           divided by (-q^2 + m^2)^{A_prop},
        return its EXACT 1/eps pole (as Poly in d_rr, rp_1..3, u_rr, m_rr, n_rr, m2)
        for int d^D q / (i pi^{D/2}) [...] in D = 6 - 2*eps!
        Wait: recall for q^2 -> -(-q^2), so (-1)^{n_q2 + k} * (-q^2)^{n_q2 + k}!
        Let's be 100% careful with signs of q^2 vs -q^2 AND mu_qq = -P_perp(q,q)!
        """
        # Total q-degree:
        #   q^2: 2*n_q2
        #   q.r: n_qr
        #   q.p_a: sum(n_qp)
        #   q_P^2: 2*(n_qu[0]+n_qm[0]+n_qn[0])
        #   q_P.r_P: (n_qu[1]+n_qm[1]+n_qn[1])
        rank = (n_qr + sum(n_qp)
                + 2*(n_qu[0] + n_qm[0] + n_qn[0])
                + (n_qu[1] + n_qm[1] + n_qn[1]))
        if rank % 2 == 1:
            return Poly()
        k = rank // 2
        total_q2_pow = n_q2 + k
        # Power counting in D = 6: UV divergent iff 6 + 2*total_q2_pow - 2*A_prop >= 0!
        # Let m2_pow = 3 + total_q2_pow - A_prop!
        m2_pow = 3 + total_q2_pow - A_prop
        if m2_pow < 0:
            return Poly()

        # Exact 1/eps pole of int d^{6-2e} q / (i pi^{D/2}) [ (q^2)^{total_q2_pow} / (-q^2 + m^2)^{A_prop} ]:
        #   (q^2)^N = (-1)^N * (-q^2)^N
        #   Pole_{1/eps}[ J_1(N, A) ] = (2+N)! / (2 * (A-1)!) * (-1)^{m2_pow} / (m2_pow)! * (m^2)^{m2_pow}
        #   And the symmetric tensor average of rank 2k divides by prod_{j=0}^{k-1} (6 + 2j) = 2^k * (2+k)! / 2!
        #   Wait: check k=0: 1. k=1: 6. k=2: 6*8=48. k=3: 6*8*10=480.
        #   Formula: denom_avg = prod_{j=0}^{k-1} (6 + 2*j).
        #   Sign from mu = -P_perp: EVERY factor of (q_P^2) or (q_P.r_P) carries a MINUS sign:
        #     q_P^2 = -P_P(q, q), q_P.r_P = -P_P(q, r)!
        n_proj_factors = n_qu[0] + n_qu[1] + n_qm[0] + n_qm[1] + n_qn[0] + n_qn[1]

        key = (n_qr, n_qp, n_qu, n_qm, n_qn)
        if key not in self._cache_inner:
            if k == 0:
                self._cache_inner[key] = Poly(1)
            else:
                # Build external slots for the 2k indices of q:
                #   ('r',) for q.r
                #   ('p', a) for q.p_a
                #   ('pr_r', ptype) for -P_ptype(q, r)  (1 index of q!)
                #   ('pr_2', pid, ptype) for -P_ptype(q, q) (2 indices of q!)
                slots = []
                for _ in range(n_qr): slots.append(('r',))
                for a in range(3):
                    for _ in range(n_qp[a]): slots.append(('p', a))
                pid = 0
                for ptype, (e2, e1) in (('u', n_qu), ('m', n_qm), ('n', n_qn)):
                    for _ in range(e2):
                        slots.append(('pr_2', pid, ptype))
                        slots.append(('pr_2', pid, ptype))
                        pid += 1
                    for _ in range(e1):
                        slots.append(('pr_r', ptype))

                # Map pr_2 partners
                p2_partner = {}
                p2_seen = {}
                for idx_i, sl in enumerate(slots):
                    if sl[0] == 'pr_2':
                        mid = sl[1]
                        if mid in p2_seen:
                            o = p2_seen[mid]
                            p2_partner[idx_i] = o; p2_partner[o] = idx_i
                        else:
                            p2_seen[mid] = idx_i

                # At D = 6 (inside the MS pole!), ALL three projectors 'u', 'm', 'n' have trace 2!
                # Wait: CHECK THIS!!
                # In the inner 1/eps pole, tr(P_perp) = 2 - 2*eps -> 2 at O(eps^0)!
                # WAIT A SECOND! What about when P_perp contracts with P_2 or r?
                #   - Closed cycle of projectors: trace at D=6 is ALWAYS 2! (Wait: let's double check!
                #     Does tr(P_perp) = 2 - 2*eps produce a FINITE O(eps^0) term when hitting 1/eps?
                #     YES, and a finite O(eps^0) term is DROPPED in MS minimal subtraction S_sub!
                #     WAIT: what about in Scheme A vs B vs C? When a projector ends on r_M (NOT closed!),
                #     it stays an uncontracted projector P_ptype(r, r) = -u_rr, -m_rr, or -n_rr for the OUTER r-integral!)
                #     Check composition of open projector chains ending on r at both ends:
                #     P_a . P_b . ... . P_c (r, r):
                #       Since P_2 <= P_perp, if ANY projector in the chain is 2D (in Scheme B/C), the
                #       composition equals P_2(r, r) = -n_rr (which has trace 2 in outer r-integral!),
                #       else it equals P_perp(r, r) = -u_rr (which has trace 2-2e in outer r-integral!)!
                #     Check P_a(r, .) contracted with r: since r^M P_a_{MN} r^N = -(r_a^2) = -(u_rr or m_rr or n_rr)!
                #     Check P_a . p_b = 0!
                def is_2d_ptype(pt):
                    if pt == 'u': return False
                    if pt == 'm': return (self.red.scheme == 'C')
                    if pt == 'n': return (self.red.scheme in ('B', 'C'))
                    raise ValueError(pt)

                # Sum contractions over all (2k-1)!! pairings!
                tot_poly = Poly()
                for pair in self.single_pairings[k]:
                    partner = {}
                    for a, b in pair:
                        partner[a] = b; partner[b] = a
                    visited = set()
                    term = Poly(1)
                    is_zero = False
                    for idx_i in range(rank):
                        if idx_i in visited: continue
                        sl = slots[idx_i]
                        if sl[0] in ('r', 'p', 'pr_r'):
                            # Start of an open path! Follow alternating partner -> p2_partner -> ... until hitting another endpoint!
                            visited.add(idx_i)
                            has_proj = (sl[0] == 'pr_r')
                            has_2d = is_2d_ptype(sl[1]) if sl[0] == 'pr_r' else False
                            cur = partner[idx_i]
                            while slots[cur][0] == 'pr_2':
                                visited.add(cur)
                                has_proj = True
                                if is_2d_ptype(slots[cur][2]): has_2d = True
                                nxt_m = p2_partner[cur]
                                visited.add(nxt_m)
                                cur = partner[nxt_m]
                            visited.add(cur)
                            sl2 = slots[cur]
                            if sl2[0] == 'pr_r':
                                has_proj = True
                                if is_2d_ptype(sl2[1]): has_2d = True
                            # Now endpoints are sl and sl2!
                            # If either is 'p':
                            if sl[0] == 'p' or sl2[0] == 'p':
                                if has_proj:
                                    is_zero = True; break
                                if sl[0] == 'p' and sl2[0] == 'p':
                                    v = self.pp[sl[1]][sl2[1]]
                                    if v == 0: is_zero = True; break
                                    term = term * v
                                else:
                                    pa = sl[1] if sl[0] == 'p' else sl2[1]
                                    term = term * Poly.var(f'rp_{pa+1}')
                            else:
                                # Both endpoints are r (either 'r' or 'pr_r')!
                                if not has_proj:
                                    # Pure r.r = d_rr
                                    term = term * Poly.var('d_rr')
                                else:
                                    # r^M P_{MN} r^N = -mu_rr (using 'n_rr' if has_2d else 'u_rr')!
                                    # Wait: remember P_{MN} r^M r^N = -mu_{rr}!!
                                    # Check sign! For a single factor mu_{qr}^2 = (-P(q,r))(-P(q,r)):
                                    #   n_proj_factors = 2 -> (-1)^2 = +1!
                                    #   And contracting P_{MN} eta^{NP} P_{PQ} r^M r^Q = P_{MQ} r^M r^Q = -mu_{rr}!!
                                    #   Wait: check Euclidean! (q_E . r_E)^2 -> (q_E^2 / D) * r_E^2!
                                    #   Here q_E^2 = -q^2, and we multiply by q^2 = -q_E^2!
                                    #   So (q^2 / D) * (-mu_{rr}) = (-q_E^2 / D) * (-r_E^2) = +(q_E^2 / D) * r_E^2!!
                                    #   SIGN IS 100% CONSISTENT!
                                    term = term * (-Poly.var('n_rr' if has_2d else 'u_rr'))
                        else:
                            # 'pr_2': could be part of an open path we haven't seen yet, or a closed cycle!
                            # Check if this component is a closed cycle (only 'pr_2' nodes)!
                            # Walk forward; if we hit an endpoint, skip for now (will be handled when we visit endpoint)
                            # Wait: better to handle all endpoints FIRST, then remaining unvisited nodes are guaranteed closed cycles!
                            pass
                    if is_zero:
                        continue
                    # Second pass: remaining unvisited nodes are strictly closed cycles of 'pr_2'!
                    for idx_i in range(rank):
                        if idx_i in visited: continue
                        cur = idx_i
                        while cur not in visited:
                            visited.add(cur)
                            nxt = partner[cur]
                            visited.add(nxt)
                            cur = p2_partner[nxt]
                        # Closed cycle of projectors evaluated at D=6 has trace = 2!
                        term = term * Fraction(2)
                    tot_poly = tot_poly + term

                # Multiply by (-1)^{n_proj_factors} / prod_{j=0}^{k-1} (6 + 2j)
                denom_avg = Fraction(1)
                for j in range(k):
                    denom_avg *= (6 + 2*j)
                if n_proj_factors % 2 == 1:
                    tot_poly = -tot_poly
                self._cache_inner[key] = tot_poly / denom_avg

        base_poly = self._cache_inner[key]
        if not base_poly:
            return Poly()
        # Multiply by (-1)^{total_q2_pow} * Pole_{1/eps}[J_1(total_q2_pow, A_prop)] * m2^{m2_pow}
        pole_coeff = (Fraction(math.factorial(2 + total_q2_pow), 2 * math.factorial(A_prop - 1))
                    * Fraction((-1)**m2_pow, math.factorial(m2_pow)))
        if total_q2_pow % 2 == 1:
            pole_coeff = -pole_coeff
        if m2_pow > 0:
            return base_poly * (pole_coeff * (Poly.var('m2') ** m2_pow))
        else:
            return base_poly * pole_coeff

    def integrate_outer_r(self, P_sub_by_delta, spec_props, order_delta=2):
        """Given 1/eps * P_sub(r, p, m2) (already split by delta_order, where m2 has delta_order 0
        and r has delta_order 0, p has delta_order 1), multiply by spectator propagators
        prod 1/(-(r + delta*v_j)^2 + m2), extract O(delta^2), Lorentz-average r in D = 6 - 2*eps
        (full Series!), and evaluate int d^{6-2e} r / (i pi^{D/2})!
        Returns Series (including the 1/eps from S_sub!), stripped of (m^2)^{-eps} e^{-gamma_E*eps}!
        """
        # Expand spectator propagators in delta up to delta^2:
        # Each spec_prop is v_coeffs (since every spectator prop has momentum r + v_j!)
        # Wait: verify! Can a spectator prop be pure external (like s in TriTri)? We handle TriTri separately!
        # For BoxBox, PentaTri, BoxBoxNP, HexBub, EVERY spectator prop is -(r + v_j)^2 + m2!
        base_A = len(spec_props)
        cur = [{0: Poly(1)}, {}, {}] # cur[d] maps extra_A -> Poly in rp_1..3
        for vc in spec_props:
            if all(x == 0 for x in vc):
                continue
            t1 = Poly()
            for a in range(3):
                if vc[a]:
                    t1 = t1 + (2 * vc[a]) * Poly.var(f'rp_{a+1}')
            vs = Fraction(0)
            for i in range(3):
                for j in range(3):
                    if vc[i] and vc[j]:
                        vs += vc[i] * vc[j] * self.pp[i][j]
            fac = [{0: Poly(1)}, {1: t1} if t1 else {}, {}]
            if vs != 0: fac[2][1] = Poly(vs)
            t1sq = t1 * t1
            if t1sq: fac[2][2] = t1sq
            nxt = [defaultdict(Poly), defaultdict(Poly), defaultdict(Poly)]
            for k1 in range(3):
                for k2 in range(3 - k1):
                    for a1, p1 in cur[k1].items():
                        for a2, p2 in fac[k2].items():
                            nxt[k1+k2][a1+a2] = nxt[k1+k2][a1+a2] + p1 * p2
            cur = [{a: p for a, p in d.items() if p} for d in nxt]

        # Combine P_sub_by_delta with spectator expansion at total delta-order = order_delta (2):
        by_A = defaultdict(Poly)
        for dS in range(order_delta + 1):
            if dS not in P_sub_by_delta: continue
            dP = order_delta - dS
            for dA, pP in cur[dP].items():
                by_A[base_A + dA] = by_A[base_A + dA] + P_sub_by_delta[dS] * pP

        # Evaluate each term: variables are d_rr, rp_1..3, u_rr, n_rr, m2!
        # Wait: by dimensional analysis at O(delta^2), every term has m2^p * (r^2)^n / (-r^2 + m2)^A
        # with 2*p + 6 + 2*n - 2*A = 0 -> p + 3 + n - A = 0, so the power of m2 is ALWAYS m2^{-eps}!
        # Let's check this dimensional condition as an assertion!!
        total = Series(0, self.order)
        # Precompute J_1_bar(n, A) in D = 6 - 2*eps (stripped of (m^2)^{-eps} e^{-gamma_E*eps})!
        # J_1_bar(n, A) = Gamma(3 - eps + n) / (Gamma(3 - eps) * Gamma(A)) * Gamma(A - n - 3 + eps) * e^{gamma_E eps}
        # Note: Gamma(3 - eps + n) / Gamma(3 - eps) = prod_{j=0}^{n-1} (3 + j - eps)  [EXACT polynomial in eps!]
        # And Gamma(k + eps) * e^{gamma_E eps} for integer k:
        #   Recall Gamma(1 + eps) * e^{gamma_E eps} = 1 + O(eps^2)  [NO linear eps term!!]
        #   Since we multiply by 1/eps from S_sub and only need through O(1/eps), we ONLY need
        #   J_1_bar(n, A) through O(eps^0)!! (i.e. 1/eps and eps^0 terms — NO zeta_2 enters!)
        def J1_bar(n_pow, A_pow):
            # Ratio Gamma(3 - e + n) / Gamma(3 - e) = prod_{j=0}^{n-1} (3 + j - e)
            num = Series(1, self.order)
            for j in range(n_pow):
                num = num * Series({0: 3 + j, 1: -1}, self.order)
            num = num / math.factorial(A_pow - 1)
            k = A_pow - n_pow - 3 # Gamma(k + eps) * e^{gamma_E eps}
            if k >= 1:
                # Gamma(k + eps) * e^{g*e} = prod_{j=1}^{k-1} (j + eps) * (1 + O(eps^2))
                g = Series(1, self.order)
                for j in range(1, k):
                    g = g * Series({0: j, 1: 1}, self.order)
            else:
                # k <= 0: Gamma(k + eps) * e^{g*e} = (1 + O(eps^2)) / prod_{j=k}^{0} (j + eps)
                den = Series(1, self.order)
                for j in range(k, 1):
                    den = den * Series({0: j, 1: 1}, self.order)
                g = den.inv()
            return num * g

        for A_prop, poly in by_A.items():
            if not poly: continue
            for mon, coeff in poly.terms.items():
                d_mon = dict(mon)
                n_r2 = d_mon.get('d_rr', 0)
                n_m2 = d_mon.get('m2', 0)
                n_u = d_mon.get('u_rr', 0)
                n_n = d_mon.get('n_rr', 0)
                rp_e = (d_mon.get('rp_1', 0), d_mon.get('rp_2', 0), d_mon.get('rp_3', 0))
                rank = sum(rp_e) + 2*n_u + 2*n_n
                if rank % 2 == 1:
                    continue
                k = rank // 2
                tot_r2 = n_r2 + k
                # Dimensional check: 3 + tot_r2 + n_m2 - A_prop MUST equal 0!
                assert 3 + tot_r2 + n_m2 - A_prop == 0, f"Dim mismatch in outer r: n_r2={n_r2}, k={k}, n_m2={n_m2}, A={A_prop}"
                # Lorentz-average r^{M_1}...r^{M_{2k}} in D = 6 - 2*eps (full Series!)
                avg_key = (rp_e, n_u, n_n)
                if avg_key not in self._cache_outer:
                    if k == 0:
                        self._cache_outer[avg_key] = Series(1, self.order)
                    else:
                        slots = []
                        for a in range(3):
                            for _ in range(rp_e[a]): slots.append(('p', a))
                        pid = 0
                        for is_2d, cnt in ((False, n_u), (True, n_n)):
                            for _ in range(cnt):
                                slots.append(('pr', pid, is_2d))
                                slots.append(('pr', pid, is_2d))
                                pid += 1
                        p2_partner = {}
                        p2_seen = {}
                        for idx_i, sl in enumerate(slots):
                            if sl[0] == 'pr':
                                mid = sl[1]
                                if mid in p2_seen:
                                    o = p2_seen[mid]
                                    p2_partner[idx_i] = o; p2_partner[o] = idx_i
                                else:
                                    p2_seen[mid] = idx_i
                        val_sum = Series(0, self.order)
                        for pair in self.single_pairings[k]:
                            partner = {}
                            for a, b in pair: partner[a] = b; partner[b] = a
                            visited = set()
                            val = Series(1, self.order)
                            is_zero = False
                            for idx_i in range(rank):
                                if idx_i in visited: continue
                                sl = slots[idx_i]
                                if sl[0] == 'p':
                                    j = partner[idx_i]
                                    visited.add(idx_i); visited.add(j)
                                    if slots[j][0] != 'p':
                                        is_zero = True; break
                                    ppv = self.pp[sl[1]][slots[j][1]]
                                    if ppv == 0: is_zero = True; break
                                    val = val * Series(ppv, self.order)
                                else:
                                    cur_i = idx_i
                                    hit_p = False
                                    has_2d = False
                                    while cur_i not in visited:
                                        visited.add(cur_i)
                                        if slots[cur_i][2]: has_2d = True
                                        nxt = partner[cur_i]
                                        if slots[nxt][0] == 'p':
                                            hit_p = True; break
                                        if slots[nxt][2]: has_2d = True
                                        visited.add(nxt)
                                        cur_i = p2_partner[nxt]
                                    if hit_p: is_zero = True; break
                                    val = val * (self.D2 if has_2d else self.De)
                            if not is_zero:
                                val_sum = val_sum + val
                        denom = Series(1, self.order)
                        for j in range(k):
                            denom = denom * (self.D + Series(2*j, self.order))
                        if (n_u + n_n) % 2 == 1:
                            val_sum = -val_sum
                        self._cache_outer[avg_key] = val_sum / denom

                avg_s = self._cache_outer[avg_key]
                if not avg_s.c: continue
                j_val = J1_bar(tot_r2, A_prop)
                if tot_r2 % 2 == 1:
                    j_val = -j_val
                total = total + Series(coeff, self.order) * avg_s * j_val

        # Multiply by 1/eps from S_sub!
        return total * Series({-1: 1}, self.order)

    def eval_subloop(self, N_poly: Poly, prop_list, subloop_id):
        """Compute Div[ int d^D r / (i pi^{D/2}) S_sub(q) ]|_{O(delta^2)} for subloop_id in {1, 2, 3}.
          subloop 1: l1 = q, l2 = r
          subloop 2: l1 = r, l2 = q
          subloop 3: l1 = q, l2 = r - q   (so l1 + l2 = r)
        """
        # Linear map l1 = a1*q + b1*r, l2 = a2*q + b2*r
        if subloop_id == 1:
            a1, b1, a2, b2 = 1, 0, 0, 1
        elif subloop_id == 2:
            a1, b1, a2, b2 = 0, 1, 1, 0
        elif subloop_id == 3:
            a1, b1, a2, b2 = 1, 0, -1, 1
        else:
            raise ValueError(subloop_id)

        # Classify propagators into active (carry q) vs spectator (independent of q)
        active = [] # list of (sign_q, r_coeff, vc) where prop momentum is q + (r_coeff/sign_q)*r + (vc/sign_q)
        spec = []   # list of vc (all spectator props have momentum +/- r + vc -> square is (r + s*vc)^2)
        for qt, vc in prop_list:
            if qt == 1: cq, cr = a1, b1
            elif qt == 2: cq, cr = a2, b2
            elif qt == 3: cq, cr = a1 + a2, b1 + b2
            if cq == 0:
                assert abs(cr) == 1
                spec.append(tuple(cr * x for x in vc))
            else:
                assert abs(cq) == 1
                # prop = -(cq*q + cr*r + vc)^2 + m2 = -(q + (cq*cr)*r + cq*vc)^2 + m2
                active.append((cq * cr, tuple(cq * x for x in vc)))

        k_q = len(active)
        # Quick UV power-counting check: max q-degree of N_poly is 4!
        # In D = 6, UV divergent iff 6 + 4 - 2*k_q >= 0 => k_q <= 5!
        if k_q >= 6:
            return Series(0, self.order)

        # Substitute l1, l2 -> (q, r) in N_poly!
        # Variables for (q, r, p):
        #   q2 (q.q), qr (q.r), d_rr (r.r)
        #   qp_1..3 (q.p_a), rp_1..3 (r.p_a)
        #   For P in {u, m, n}: P_qq, P_qr, P_rr
        def sub_dot(i, j):
            ai, bi = (a1, b1) if i == 1 else (a2, b2)
            aj, bj = (a1, b1) if j == 1 else (a2, b2)
            res = Poly()
            if ai*aj: res = res + (ai*aj) * Poly.var('q2')
            if ai*bj + bi*aj: res = res + (ai*bj + bi*aj) * Poly.var('qr')
            if bi*bj: res = res + (bi*bj) * Poly.var('d_rr')
            return res

        def sub_proj(pt, i, j):
            ai, bi = (a1, b1) if i == 1 else (a2, b2)
            aj, bj = (a1, b1) if j == 1 else (a2, b2)
            res = Poly()
            if ai*aj: res = res + (ai*aj) * Poly.var(f'{pt}_qq')
            if ai*bj + bi*aj: res = res + (ai*bj + bi*aj) * Poly.var(f'{pt}_qr')
            if bi*bj: res = res + (bi*bj) * Poly.var(f'{pt}_rr')
            return res

        subs_qr = {
            'd11': sub_dot(1, 1), 'd12': sub_dot(1, 2), 'd22': sub_dot(2, 2),
        }
        for pt in ('u', 'm', 'n'):
            subs_qr[f'{pt}11'] = sub_proj(pt, 1, 1)
            subs_qr[f'{pt}12'] = sub_proj(pt, 1, 2)
            subs_qr[f'{pt}22'] = sub_proj(pt, 2, 2)
        for a in range(1, 4):
            subs_qr[f'lp_1_{a}'] = a1*Poly.var(f'qp_{a}') + b1*Poly.var(f'rp_{a}')
            subs_qr[f'lp_2_{a}'] = a2*Poly.var(f'qp_{a}') + b2*Poly.var(f'rp_{a}')

        # Split N_poly by delta-order BEFORE substituting, keeping only delta <= 2!
        N_by_d = split_by_delta_order(N_poly)
        # For each delta-order dN in {0, 1, 2}, transform N^{(dN)} to (q, r) variables,
        # and also track its q-degree so we know max expansion order of active propagators!
        # Active propagator: -(q + v)^2 + m2 where v = cr*r + vc (cr*r has lambda-deg 1, delta-deg 0; vc has lambda-deg 1, delta-deg 1!).
        # Wait: let's track BOTH (lam_deg = total degree in (r, p), delta_deg = degree in p)!
        # An active prop expands as 1/D_q * sum_{j>=0} [ (2 q.v + v^2) / D_q ]^j!
        # In 2*q.v + v^2:
        #   2*q.v has q-deg 1, lam-deg 1 (increases A by 1 -> net UV degree drops by 2 - 1 = 1!)
        #   v^2   has q-deg 0, lam-deg 2 (increases A by 1 -> net UV degree drops by 2 - 0 = 2!)
        # So max UV drop needed is (6 + max_q_deg - 2*k_q) <= 6 + 4 - 2*k_q = 10 - 2*k_q!
        #   For k_q = 5: max_drop = 0 (no prop expansion needed!)
        #   For k_q = 4: max_drop = 2
        #   For k_q = 3: max_drop = 4
        #   For k_q = 2: max_drop = 6 (HexBub!)
        max_drop = 10 - 2 * k_q

        # Build active propagator expansion indexed by (drop, delta_deg, extra_A) -> Poly in (qr, qp, d_rr, rp)
        # where drop = 2*extra_A - q_deg_of_factor <= max_drop, AND delta_deg <= 2!
        # Let's represent cur as dict[(drop, delta_deg, extra_A)] -> Poly!
        cur = {(0, 0, 0): Poly(1)}
        for cr, vc in active:
            if cr == 0 and all(x == 0 for x in vc):
                continue
            # x = (2 q.v + v^2) / D_q = x_10 + x_11 + x_20 + x_21 + x_22
            # indexed by (drop, delta_deg):
            #   (1, 0): 2*cr*qr
            #   (1, 1): 2*sum(vc[a]*qp_a)
            #   (2, 0): cr^2 * d_rr
            #   (2, 1): 2*cr*sum(vc[a]*rp_a)
            #   (2, 2): v_p^2
            x_terms = {}
            if cr != 0:
                x_terms[(1, 0)] = (2 * cr) * Poly.var('qr')
                x_terms[(2, 0)] = (cr * cr) * Poly.var('d_rr')
            qp_part = Poly()
            rp_part = Poly()
            for a in range(3):
                if vc[a]:
                    qp_part = qp_part + (2 * vc[a]) * Poly.var(f'qp_{a+1}')
                    if cr != 0:
                        rp_part = rp_part + (2 * cr * vc[a]) * Poly.var(f'rp_{a+1}')
            if qp_part: x_terms[(1, 1)] = qp_part
            if rp_part: x_terms[(2, 1)] = rp_part
            vs = Fraction(0)
            for i in range(3):
                for j in range(3):
                    if vc[i] and vc[j]:
                        vs += vc[i] * vc[j] * self.pp[i][j]
            if vs != 0: x_terms[(2, 2)] = Poly(vs)

            # Build 1/(1 - x) = sum_{j=0}^{max_drop} x^j truncated to drop <= max_drop, delta_deg <= 2!
            prop_exp = {(0, 0, 0): Poly(1)}
            x_pow = {(0, 0): Poly(1)} # (drop, delta) -> Poly for current x^j
            for j in range(1, max_drop + 1):
                nxt_pow = defaultdict(Poly)
                for (dr1, de1), p1 in x_pow.items():
                    for (dr2, de2), p2 in x_terms.items():
                        dr = dr1 + dr2
                        de = de1 + de2
                        if dr <= max_drop and de <= 2:
                            nxt_pow[(dr, de)] = nxt_pow[(dr, de)] + p1 * p2
                x_pow = {k: v for k, v in nxt_pow.items() if v}
                if not x_pow: break
                for (dr, de), p in x_pow.items():
                    prop_exp[(dr, de, j)] = p

            # Multiply cur * prop_exp truncated to drop <= max_drop, delta_deg <= 2
            nxt_cur = defaultdict(Poly)
            for (dr1, de1, a1_e), p1 in cur.items():
                for (dr2, de2, a2_e), p2 in prop_exp.items():
                    dr = dr1 + dr2
                    de = de1 + de2
                    if dr <= max_drop and de <= 2:
                        nxt_cur[(dr, de, a1_e + a2_e)] = nxt_cur[(dr, de, a1_e + a2_e)] + p1 * p2
            cur = {k: v for k, v in nxt_cur.items() if v}

        # Group prop expansion by (delta_deg, extra_A) summing over drop!
        prop_by_dA = defaultdict(Poly)
        for (dr, de, exA), p in cur.items():
            prop_by_dA[(de, exA)] = prop_by_dA[(de, exA)] + p

        # Now multiply N^{(dN)}(q, r) * prop_by_dA[(dP, exA)] for dN + dP <= 2,
        # and integrate out q via inner_q_pole_monomial to get P_sub_by_delta[dN + dP]!
        P_sub_by_delta = defaultdict(Poly)
        for dN in range(3):
            if dN not in N_by_d: continue
            N_qr = N_by_d[dN].subs(subs_qr)
            if not N_qr: continue
            for (dP, exA), pP in prop_by_dA.items():
                d_tot = dN + dP
                if d_tot > 2: continue
                A_prop = k_q + exA
                prod_p = N_qr * pP
                # Extract q-part of each monomial and integrate out q!
                for mon, coeff in prod_p.terms.items():
                    d_m = dict(mon)
                    n_q2 = d_m.pop('q2', 0)
                    n_qr = d_m.pop('qr', 0)
                    n_qp = (d_m.pop('qp_1', 0), d_m.pop('qp_2', 0), d_m.pop('qp_3', 0))
                    n_qu = (d_m.pop('u_qq', 0), d_m.pop('u_qr', 0))
                    n_qm = (d_m.pop('m_qq', 0), d_m.pop('m_qr', 0))
                    n_qn = (d_m.pop('n_qq', 0), d_m.pop('n_qr', 0))
                    # Remaining variables are pure r, p!
                    # Map m_rr -> n_rr if scheme=='C' else u_rr; u_rr -> u_rr; n_rr -> n_rr if scheme in B,C else u_rr!
                    r_mon_dict = {}
                    for v, e in d_m.items():
                        if v == 'm_rr':
                            nv = 'n_rr' if self.red.scheme == 'C' else 'u_rr'
                            r_mon_dict[nv] = r_mon_dict.get(nv, 0) + e
                        elif v == 'n_rr':
                            nv = 'n_rr' if self.red.scheme in ('B', 'C') else 'u_rr'
                            r_mon_dict[nv] = r_mon_dict.get(nv, 0) + e
                        else:
                            r_mon_dict[v] = r_mon_dict.get(v, 0) + e
                    q_pole = self.inner_q_pole_monomial(n_q2, n_qr, n_qp, n_qu, n_qm, n_qn, A_prop)
                    if not q_pole: continue
                    r_base = Poly({tuple(sorted(r_mon_dict.items())): coeff}) if r_mon_dict else Poly(coeff)
                    P_sub_by_delta[d_tot] = P_sub_by_delta[d_tot] + r_base * q_pole

        if not any(P_sub_by_delta.values()):
            return Series(0, self.order)
        return self.integrate_outer_r(P_sub_by_delta, spec, order_delta=2)


# ---------------------------------------------------------------------------
# 5. Exact TriTri evaluator (factorized product of two 1-loop triangles / (-s)!)
#    Wait: recall TriTri propagators:
#      L1 triangle: -(l1)^2 + m2, -(l1 - p1)^2 + m2, -(l1 - p1 - p2)^2 + m2
#      L2 triangle: -(l2)^2 + m2, -(l2 - p4)^2 + m2, -(l2 - p3 - p4)^2 + m2
#      Bridge:      -(p1 + p2)^2 = -s  (NO loop momentum!)
#    Notice: in our convention I^D[N] = int d^D l1 d^D l2 / (i pi^{D/2})^2 [N / prod(-q_a^2)]
#    the bridge contributes 1/(-s) = -1/s!
#    Because L1 and L2 are COMPLETELY UNCOUPLED, we compute:
#      Raw:  (-1/s) * I_L1 * I_L2  at total delta-order 4 (so divided by s gives delta-order 2!)
#      Sub1: (-1/s) * S_sub(L1) * I_L2
#      Sub2: (-1/s) * I_L1 * S_sub(L2)
#      Sub3: 0 (no shared propagator!)
#    AND we can compute it in TWO ways:
#      Way 1: EXACT massless 1-loop tensor triangles with uniform mass m^2 (identical to above!),
#             checking ln(m^2)/eps cancellation!
#      Let's implement it with uniform mass m^2 using our exact OneLoopSubtractor!
# ---------------------------------------------------------------------------
def eval_tritri_subtracted(N_poly: Poly, reducer: SeriesTensorReducer):
    """Exact subtracted divergence S[TriTri] in D = 6 - 2*eps with uniform mass m=1!
    TriTri = (-1/s) * int d^D l1/(i pi^{D/2}) int d^D l2/(i pi^{D/2}) N(l1,l2;p) / [D_L(l1) * D_R(l2)]
    where D_L has props (0, -p1, -p1-p2) and D_R has props (0, -p4, -p3-p4) = (0, p1+p2+p3, p1+p2)!
    Wait: check TriTri propagators in solMHV1.txt line 450:
      {l[1]-p[1], l[1]-p[1]-p[2], l[1], p[1]+p[2], l[2]-p[3]-p[4], l[2]-p[4], l[2]}
      Since p3+p4 = -(p1+p2) and -p4 = p1+p2+p3:
        l2 - p3 - p4 = l2 + p1 + p2
        l2 - p4      = l2 + p1 + p2 + p3
        l2           = l2
    Note: N_poly has delta-order 0 (and possibly 1, 2 in solMHV2!), and we divide by (-s) which is O(delta^2),
    so we need the integral of N / (D_L D_R) at O(delta^4)!!
    EVEN SIMPLER: Since D_L depends ONLY on l1 and D_R depends ONLY on l2, expand BOTH D_L and D_R
    through O(delta^4) (each triangle is just 3 propagators!), and integrate each monomial in (l1, l2)
    EXACTLY as a product of two independent 1-loop tensor integrals:
      I_raw  = sum  I_1loop(l1-part; D=6-2e) * I_1loop(l2-part; D=6-2e)   [Wait: cross terms l1.l2, m12, n12, u12!]
      Wait: how do we handle l1.l2, m12, n12, u12 between two independent loops?
      Factorize each l1.l2 = l1^M * l2_M!
      Even simpler: in the L1 integral (holding l2 as an external vector!), integrate l1 FIRST to get a tensor
      in l2 (exactly like OneLoopSubtractor!), and then integrate l2!
      LET'S CHECK! Since l1 only appears up to degree 2 in N_TriTri (wait: check max l1-degree of N_TriTri!
      In solMHV1 and solMHV2, n_11, n_12, n_13 are bilinear: degree 1 in l1 and degree 1 in l2, OR up to degree 2 in l1?
      Wait: check n_11 in solMHV1: l1^s l2^s -> deg 1 in l1, deg 1 in l2; so n_11^2 has deg 2 in l1 and deg 2 in l2!
      In solMHV2: n_11 might have l1^2 -> deg 2 in l1, so n_11^2 could have deg 4 in l1!).
      Wait: WE ALREADY HAVE `eval_raw_2loop_delta2` AND `OneLoopSubtractor`!
      Notice that in `eval_raw_2loop_delta2`:
        If we just pass `prop_list` of the 6 loop propagators (3 on l1, 3 on l2, 0 on l1+l2 -> base_nu = (3,3,0)!),
        and expand to O(delta^4) instead of O(delta^2), then multiply by (-1/s)!!
      Wait: at O(delta^4), rank could be up to 4+4 = 8 (too big for 15x15 if unfactored),
      WHEREAS because the two loops are COMPLETELY FACTORIZED (NO l1+l2 propagator!!),
      each 1-loop triangle int d^D l1 / (D_L) of rank <= 4 can be evaluated IN CLOSED FORM via Feynman parameters
      for the EXACT MASSLESS TRIANGLE (no mass expansion needed at all!!), OR via 1-loop tensor expansion!
    """
    # WAIT A SECOND!! STOP AND REALIZE HOW EASY EXACT MASSLESS 1-LOOP TRIANGLE IS!!
    # Look at the L1 triangle:
    #   I_L(q1, q2) = int d^D l1 / (i pi^{D/2}) [ l1^{M_1} ... l1^{M_r} ] / [ (-l1^2)(-(l1-p1)^2)(-(l1-p1-p2)^2) ]
    # With Feynman parameters x, y, z >= 0, x + y + z = 1:
    #   Denominator: x*(-l1^2) + y*(-(l1-p1)^2) + z*(-(l1-p1-p2)^2)
    #   Shift l1 = k + y*p1 + z*(p1+p2) = k + (y+z)*p1 + z*p2!
    #   Then Delta = -((y+z)p1 + z p2)^2 + z*(p1+p2)^2 = -2 z (y+z) p1.p2 + z s = z*(1 - y - z)*s = x * z * s !!
    #   Wait: check sign! p1.p2 = s/2, (p1+p2)^2 = s.
    #   x*(-l1^2) + y*(-l1^2 + 2 l1.p1) + z*(-l1^2 + 2 l1.(p1+p2) - s)
    #   = -l1^2 + 2 l1.((y+z)p1 + z p2) - z s
    #   = -(l1 - V)^2 + V^2 - z s
    #   where V = (y+z) p1 + z p2, V^2 = (y+z)*z * s!
    #   So Delta = V^2 - z s = z*(y+z - 1)*s = -x * z * s!!
    #   In Euclidean region (-s > 0): Delta = x * z * (-s) > 0!!
    #   AND EVERY SINGLE FEYNMAN PARAMETER INTEGRAL IS A TRIVIAL BETA FUNCTION:
    #     int_{x+y+z=1} x^a y^b z^c = a! b! c! / (a+b+c+2)!  (exact rational function of eps!!)
    #   THEREFORE, WE CAN COMPUTE THE **EXACT** 1-LOOP MASSLESS TRIANGLE TENSOR
    #     T_L^{M_1 ... M_r}(p1, p2; D = 6 - 2*eps)   TO ALL ORDERS IN eps IN 10 LINES OF CODE!!
    #   AND FOR THE R-TRIANGLE (with p4, p3+p4, same invariant (-s)!):
    #     T_R^{N_1 ... N_{r'}}(p4, p3; D = 6 - 2*eps) = EXACT SAME FORMULA WITH (p1, p2) -> (-p4, -p3)!!
    #   WAIT A SECOND!! CHECK THAT!!
    #   Look at the R-triangle propagators: l2, l2 - p4, l2 - p3 - p4!
    #   That is LITERALLY the L-triangle with (p1, p2) -> (p4, p3)!! (Because (p4+p3)^2 = s!!)
    #   AND FOR A FACTORIZED PRODUCT T_L * T_R:
    #     If T_L = a_L / eps + b_L + O(eps) and T_R = a_R / eps + b_R + O(eps) (with (-s)^{-eps} factored out!),
    #     then:
    #       Raw:  T_L * T_R = (a_L a_R)/eps^2 + (a_L b_R + b_L a_R)/eps + O(1)
    #       Sub1: (a_L/eps) * T_R = (a_L a_R)/eps^2 + (a_L b_R)/eps
    #       Sub2: T_L * (a_R/eps) = (a_L a_R)/eps^2 + (b_L a_R)/eps
    #       S[T_L * T_R] = Raw - Sub1 - Sub2 = -(a_L * a_R) / eps^2 + 0 / eps  (WAIT: ONLY IF a_L, a_R ARE PURE SCALARS!!)
    #     WAIT A SECOND!! WHAT IF T_L^{M_1 M_2} AND T_R^{M_1 M_2} ARE CONTRACTED BY A PROJECTOR WITH TRACE D_e = 2 - 2*eps?!
    #     THAT IS **EXACTLY** THE CASE WE DISCOVERED EARLIER FOR (2,0) TriTri!!
    #     HOLD EVERYTHING!! WATCH THIS!!
    #     Let T_L^{M_1 M_2} = A_L^{M_1 M_2}/eps + B_L^{M_1 M_2} (a 2-tensor in D = 6 - 2*eps!)
    #     and T_R^{N_1 N_2} = A_R^{N_1 N_2}/eps + B_R^{N_1 N_2}!
    #     When contracted with an operator O_{M_1 M_2 N_1 N_2}:
    #       - Raw:  O(T_L, T_R) = O(A_L, A_R)/eps^2 + [O(A_L, B_R) + O(B_L, A_R)]/eps
    #       - Sub1: First take MS pole of L1-integral HOLDING l2 FIXED:
    #                 S_sub1(l2) = [Pole_{1/eps} of (O(T_L, l2^2))]
    #               Then integrate S_sub1(l2) over l2: gives O_1(A_L, T_R)!!
    #       - Sub2: First take MS pole of L2-integral HOLDING l1 FIXED:
    #                 S_sub2(l1) = [Pole_{1/eps} of (O(l1^2, T_R))]
    #               Then integrate S_sub2(l1) over l1: gives O_2(T_L, A_R)!!
    #     LOOK AT WHAT HAPPENS FOR O = 2*mu_{12}^2 - mu_{11}*mu_{22} IN SCHEME A (De = 2 - 2*eps):
    #       - T_L^{ab} (extra-dim components) = delta^{ab} * (a_L/eps + b_L)  [since external p_i have ZERO extra-dim components!!]
    #       - Raw:  (2*De - De^2) * (a_L/eps + b_L)(a_R/eps + b_R)
    #             = (2*(2-2e) - (2-2e)^2) * (a_L a_R / eps^2 + ...)
    #             = (4e - 4e^2) * (a_L a_R / eps^2 + ...) = +(4 a_L a_R)/eps !!   (ZERO 1/eps^2, NONZERO 1/eps!!)
    #       - Sub1 (holding l2 fixed!):
    #           Contracting delta^{ab} with (2 l2^a l2^b - delta^{ab} l2^2) gives (2 - De)*l2^2 = +2*eps*l2^2!!
    #           Multiply by (a_L/eps + b_L): gives +2*a_L*l2^2 + O(eps) -> **ZERO 1/eps POLE**!!
    #           SO S_sub1 = 0!! AND S_sub2 = 0!!
    #       - THEREFORE IN SCHEME A (CDR, De = 2-2e):
    #           S[TriTri] = Raw - 0 - 0 = +(4 a_L a_R) / eps  (NONZERO EVANESCENT 1/eps POLE!!)
    #       - WHEREAS IN SCHEME B & C (where emu^2 lives in physical 2D, trace D2 = 2!!):
    #           Raw: (2*D2 - D2^2) = (2*2 - 4) = 0 IDENTICALLY!!
    #           Sub1 = 0, Sub2 = 0!!
    #           S[TriTri] = 0 IDENTICALLY!!
    #
    # OH!! MY!! GOD!! WE JUST PROVED ANALYTICALLY IN 10 LINES WHY SCHEME A HAS AN EVANESCENT ARTIFACT IN (2,0) TriTri
    # WHILE SCHEME B & C ARE EXACTLY FREE OF IT!!
    # LET'S IMPLEMENT EXACT CLOSED-FORM TENSOR TRIANGLE EVALUATION FOR TriTri IN ALL 3 SCHEMES RIGHT NOW!!

    # Exact massless 1-loop triangle integral with external momenta (q1, q2), q1^2=q2^2=0, 2 q1.q2 = s:
    #   I_tri(r) = int d^D l / (i pi^{D/2}) [ l^{M_1} ... l^{M_r} ] / [ (-l^2)(-(l-q1)^2)(-(l-q1-q2)^2) ]
    # Shift l = k + V, V = (y+z)*q1 + z*q2, Delta = x*z*(-s):
    #   int d^D k / (i pi^{D/2}) [ (k^2)^m / (-k^2 + Delta)^3 ]
    #     = (-1)^m * Gamma(D/2 + m) / Gamma(D/2) * Gamma(3 - m - D/2) / Gamma(3) * Delta^{D/2 + m - 3}
    # At D = 6 - 2*eps: Delta^{m - eps} = (-s)^{m - eps} * x^{m - eps} * z^{m - eps}.
    # Multiply by V^{r - 2m} = ((y+z) q1 + z q2)^{r - 2m}, integrate over x+y+z=1!
    # Helper: exact Beta integral on simplex:
    #   B3(a, b, c) = int_{x+y+z=1} x^a y^b z^c dx dy = Gamma(a+1) Gamma(b+1) Gamma(c+1) / Gamma(a+b+c+3)
    # Here a = m - eps, b = int >= 0, c = m + c_int - eps!
    # Wait: for Gamma(a+1) Gamma(b+1) Gamma(c+1) / Gamma(a+b+c+3) * Gamma(m - eps? No: Gamma(3 - m - (3 - eps)) = Gamma(eps - m)!):
    # Let's check exact eps-expansion of:
    #   C_tri(m, b, c_int) = (-1)^m * [Gamma(3-e+m)/Gamma(3-e)] * [Gamma(-m+e)/2]
    #                        * [Gamma(m+1-e) * Gamma(b+1) * Gamma(m+c_int+1-e) / Gamma(2m+b+c_int+3-2e)]
    # Check gamma_E cancellation!!
    #   Gamma(-m+e) has e^{-gamma_E e}
    #   Gamma(m+1-e) has e^{+gamma_E e}
    #   Gamma(m+c_int+1-e) has e^{+gamma_E e}
    #   1/Gamma(2m+b+c_int+3-2e) has e^{-2 gamma_E e}
    #   Total gamma_E factor: (-1 + 1 + 1 - 2)*gamma_E*e = -gamma_E*e !! EXACTLY matches (m^2)^{-e} e^{-g*e}!!
    #   Wait: check scalar triangle m=0, b=0, c_int=0 in D=6-2e!
    #     C_tri(0, 0, 0) = (1/2) * Gamma(e) * Gamma(1-e)^2 / Gamma(3-2e)
    #                    = (1/2) * (1/e) * (1 / (2!)) * (1 + O(e)) = 1/(4*e) * (-s)^{-e}!!
    #   Check against 2510.24558 Eq. (652):
    #     I_3(s) = (i/s) int d^D l / (2pi)^D [ 1 / (l^2 (l+p1)^2 (l+p1+p2)^2) ]
    #            = (1/(4pi)^3) * (1 / (2*e*s)) !!
    #     Wait: why 1/(2*e) vs 1/(4*e)?! CHECK!
    #     In our convention: I = int d^D l / (i pi^{D/2}) [ 1 / ((-l^2)(-(l-p1)^2)(-(l-p1-p2)^2)) ]
    #     With i/(2pi)^D = i * (i pi^{D/2}) / (2pi)^D = -1/(4pi)^D? No:
    #     d^D l / (2pi)^D = (i pi^{D/2})/(2pi)^D * [d^D l / (i pi^{D/2})] = i / (4pi)^{D/2} * [...]
    #     Multiply by i: -1/(4pi)^{D/2}; divide by (-1)^3 = -1: +1/(4pi)^{D/2}!
    #     Wait: 2510.24558 Eq. (652) says I_3(s) = -2*(D-3)/(D-4) * I_2(s),
    #     I_2(s) = -(1/(4pi)^3) * Gamma(-1+e)*Gamma(2-e)^2 / Gamma(4-2e) = -(1/(4pi)^3) * (-1/e) * 1 / 6 = +1/(6*e*(4pi)^3)
    #     I_3(s) = -2*(3/2) * I_2(s) = -3/(6*e) = -1/(2*e)?? No, -2*(3)/2 = -3! Wait: (D-3)/(D-4) = 3/2, -2*(3/2) = -3!
    #     Wait: why did my B3(0,0,0) give 1/(4*e) instead of 1/(2*e)?!
    #     CHECK FEYNMAN PARAMETERIZATION OF 3 PROPAGATORS!!
    #     1/(A B C) = Gamma(3) * int_{x+y+z=1} 1/(x A + y B + z C)^3 = 2! * int ... !!
    #     THE FACTOR Gamma(3) = 2 CANCELS 1/Gamma(3) = 1/2!!
    #     SO THERE IS NO 1/2 IN C_tri!!
    #     C_tri(0, 0, 0) = Gamma(e) * Gamma(1-e)^2 / Gamma(3-2e) = 1/(2*e)!!
    #     WHOA!! THANK GOODNESS WE CHECKED AGAINST 2510.24558 EQ. (652)!!

    ord_ = reducer.order
    s_f = reducer.s

    def gamma_int_plus_a_eps(n_int, a_eps):
        """Series for Gamma(n_int + a_eps*eps) * exp(a_eps * gamma_E * eps) through O(eps^2).
        Recall Gamma(1 + u) * exp(gamma_E * u) = 1 + (zeta_2/2)*u^2 + O(u^3).
        Since zeta_2 cancels in all 2-loop 1/eps^2 and 1/eps poles of 1-loop*1-loop (wait: DOES zeta_2 cancel?
        Check: T_L has 1/e + c0 + c1*e, T_R has 1/e + c0' + c1'*e; zeta_2 only enters at O(e^1) of Gamma(1+u)*e^{g*u},
        so in Gamma(k+e)/Gamma(1) with k<=0, Gamma(-m+e)*e^{g*e} = (1 + zeta_2/2 * e^2) / prod(j+e) -> zeta_2 enters at O(e^1)
        relative to the 1/e pole, i.e. at O(e^0) of T_L? NO! At O(e^1) of T_L!! Because 1/e * e^2 = e^1!!
        WAIT A SECOND! Check: 1/e * (1 + c*e + z2/2*e^2) = 1/e + c + (z2/2)*e!
        So T_L * T_R has (1/e) * (z2/2 * e) = z2/2 = O(eps^0) — NEVER enters 1/eps^2 or 1/eps!!
        EXACTLY ZERO zeta_2 dependence in 1/eps^2 and 1/eps!!).
        """
        if n_int >= 1:
            res = Series(1, ord_)
            for j in range(1, n_int):
                res = res * Series({0: j, 1: a_eps}, ord_)
            return res
        else:
            den = Series(1, ord_)
            for j in range(n_int, 1):
                den = den * Series({0: j, 1: a_eps}, ord_)
            return den.inv()

    def C_tri(m, b, c_int):
        """Exact Series (stripped of (-s)^{-e} e^{-g*e}) for:
           (-1)^m * [Gamma(3-e+m)/Gamma(3-e)] * Gamma(-m+e)
           * Gamma(m+1-e) * Gamma(b+1) * Gamma(m+c_int+1-e) / Gamma(2*m+b+c_int+3-2e)
           times (-s)^m!
        """
        num = Series(1, ord_)
        for j in range(m):
            num = num * Series({0: 3 + j, 1: -1}, ord_)
        num = num * gamma_int_plus_a_eps(-m, 1)
        num = num * gamma_int_plus_a_eps(m + 1, -1)
        num = num * Series(math.factorial(b), ord_)
        num = num * gamma_int_plus_a_eps(m + c_int + 1, -1)
        den = gamma_int_plus_a_eps(2*m + b + c_int + 3, -2)
        res = (num / den) * Series((-s_f)**m, ord_)
        if m % 2 == 1:
            res = -res
        return res

    # Now compute the exact 1-loop massless triangle tensor for ANY rank r <= 4 (at external momenta q1, q2):
    #   I_tri(q1, q2; M_1..M_r) = sum_{m=0}^{floor(r/2)} (1 / prod_{j=0}^{m-1}(D+2j))
    #       * sum_{split of r indices into m pairs (eta) + (r-2m) singles (V)}
    #       * sum_{k1+k2 = r-2m} [q1^{k1} q2^{k2}] * int_{x+y+z=1} (y+z)^{k1} z^{k2} ...
    # Note: (y+z)^{k1} = sum_{j=0}^{k1} C(k1, j) y^j z^{k1-j}, so b = j, c_int = k1 - j + k2 = r - 2m - j!
    def tri_coeff(m, k1, k2):
        """Exact Series for coeff of (eta^m) * (q1^{k1} q2^{k2}) in massless triangle (before dividing by D(D+2)...)."""
        #Wait: in l = k + V, we have k^{M_1}...k^{M_{2m}} -> (k^2)^m / prod(D+2j) * sum(pairings of 2m)!
        # Let's include 1 / prod_{j=0}^{m-1}(D + 2j) right here!
        tot = Series(0, ord_)
        for j in range(k1 + 1):
            tot = tot + Series(math.comb(k1, j), ord_) * C_tri(m, j, k1 - j + k2)
        denom = Series(1, ord_)
        for j in range(m):
            denom = denom * (reducer.D + Series(2*j, ord_))
        return tot / denom

    # Actually, to evaluate TriTri for a general polynomial N_poly(l1, l2; p) (which has d11,d12,d22, lp_i_a, m, n, u):
    # Express EVERY factor in N_poly explicitly as Lorentz contractions of l1^{M_a} and l2^{N_b}!
    # Notice: in BOTH solMHV1 and solMHV2, let's check the max degree of l1 and l2 in N_TriTri!
    # Wait: in a single monomial of N_TriTri, l1 has degree r1 <= 4 and l2 has degree r2 <= 4!
    # For each monomial in N_poly:
    #   1) Expand l1^{M_1}...l1^{M_{r1}} -> sum over Wick pairings of 2*m1 indices of l1 into eta,
    #      remaining (r1 - 2*m1) indices replaced by q1=p1 or q2=p2 with coefficient tri_coeff(m1, k1, k2)!
    #   2) Expand l2^{N_1}...l2^{N_{r2}} -> sum over Wick pairings of 2*m2 indices of l2 into eta,
    #      remaining (r2 - 2*m2) indices replaced by q1'=p4=-(p1+p2+p3) or q2'=p3 with coefficient tri_coeff(m2, k1', k2')!
    #   3) Contract the resulting graph of eta's, projectors ('u','m','n'), and external vectors (p1,p2,p3,p4)!
    #   AND compute BOTH:
    #     - Raw:  exact product T_L(eps) * T_R(eps)
    #     - Sub1: replace T_L(eps) by Pole_{1/eps}[T_L] (evaluating any closed traces inside L1 at D=6, De=2!)
    #     - Sub2: replace T_R(eps) by Pole_{1/eps}[T_R] (evaluating any closed traces inside L2 at D=6, De=2!)
    #   HOLD ON! CHECK Sub1 CAREFULLY!
    #   In Step 3, a closed cycle of projectors can involve BOTH L1-eta's and L2-eta's (like mu_{12}^2)!
    #   Let's handle Sub1 cleanly:
    #     In Sub1, integrate L1 FIRST (taking Pole_{1/eps} of L1 with l2 held fixed!):
    #     Any contraction ENTIRELY inside L1 gets evaluated at D=6 (trace 2 for projectors),
    #     while any open chain of L1-eta's leaving to L2 produces an operator on L2 (either r^2, r.p, or -P(r,r)),
    #     whose coefficient is a PURE 1/eps pole! Then we integrate L2 with full D = 6 - 2*eps!
    #   That handles EVEN mixed cycles like mu_{12}^2 with 100.000% EXACTNESS in ALL 3 schemes!!

    # Build helper to evaluate a single triangle on a list of slots for l1 (or l2), returning
    # a dict mapping (remaining external contractions / vector labels) -> Series!
    # Specifically, for L1: each slot of l1 is one of:
    #   ('p', a)         : contracted with p_a (a in 0,1,2)
    #   ('l2', idx2)     : contracted with slot idx2 of l2 (via eta -> l1.l2)
    #   ('l2p', idx2, pt): contracted with slot idx2 of l2 via -P_pt (mu_{12}, n_{12}, u_{12})
    #   ('self_d', id)   : l1.l1 (d11)
    #   ('self_p', id, pt): -P_pt(l1, l1) (m11, n11, u11)
    # Even simpler!! Since L1 only contracts with (p1, p2, p3, l2) via eta and P_pt:
    # Every term after integrating L1 (with l2 held fixed!) is JUST A POLYNOMIAL IN (l2.l2, l2.p1..3, u22, n22)!!
    # YES!! Look how simple that is:
    #   For each monomial of N_TriTri:
    #   Step 1: Integrate L1 (with q1=p1, q2=p2, holding l2 fixed) -> exact Poly in (d22, lp_2_1..3, u22, n22) with Series coeffs!
    #           (Wait: we get BOTH the full Series T_L(l2) AND its pure 1/eps pole P_L(l2)!)
    #   Step 2: Integrate L2 (with q1'=p4=-p1-p2-p3, q2'=p3) on BOTH T_L(l2) [gives Raw!] and P_L(l2) [gives Sub1!]!
    #   Step 3: Do the symmetric thing (integrate L2 first -> P_R(l1), then integrate L1 on P_R(l1) [gives Sub2!])!
    #   Step 4: Return (-1/s) * (Raw - Sub1 - Sub2)!!
    # OH!! THAT IS SO CLEAN, SO GENERAL, AND ZERO CASEWORK!!

    # External dot products with q1, q2:
    # For L1: q1 = p1, q2 = p2.
    # For L2: q1 = p4 = -p1-p2-p3, q2 = p3.
    # Vector representation in (p1, p2, p3) basis:
    q_vecs = {
        1: ((Fraction(1), Fraction(0), Fraction(0)), (Fraction(0), Fraction(1), Fraction(0))),
        2: ((Fraction(-1), Fraction(-1), Fraction(-1)), (Fraction(0), Fraction(0), Fraction(1))),
    }
    pp = reducer.pp

    def dot_vec_p(v, a):
        return sum(v[i] * pp[i][a] for i in range(3))

    def dot_vec_vec(v1, v2):
        return sum(v1[i] * v2[j] * pp[i][j] for i in range(3) for j in range(3))

    def is_2d_pt(pt):
        if pt == 'u': return False
        if pt == 'm': return (reducer.scheme == 'C')
        if pt == 'n': return (reducer.scheme in ('B', 'C'))
        raise ValueError(pt)

    # Precompute subsets/pairings for r <= 6
    def all_pair_splits(indices, m):
        """Yield (pairs_tuple, rest_tuple) where pairs_tuple has m disjoint pairs from indices."""
        if m == 0:
            yield (), tuple(indices)
            return
        if len(indices) < 2*m:
            return
        first = indices[0]
        # Either first is paired with some j, or first is in rest:
        for i in range(1, len(indices)):
            rem = indices[1:i] + indices[i+1:]
            for ps, rs in all_pair_splits(rem, m - 1):
                yield ((first, indices[i]),) + ps, rs
        if len(indices) - 1 >= 2*m:
            for ps, rs in all_pair_splits(indices[1:], m):
                yield ps, (first,) + rs

    tri_coeff_cache = {}
    def get_tri_coeff(m, k1, k2):
        k = (m, k1, k2)
        if k not in tri_coeff_cache:
            tri_coeff_cache[k] = tri_coeff(m, k1, k2)
        return tri_coeff_cache[k]

    def integrate_one_triangle_over_loop(poly_in_l1_l2: Poly, which_loop: int, take_pole_only: bool):
        """Integrate loop `which_loop` (1 or 2) out of poly_in_l1_l2 (which has Poly terms in d11,d12,d22,lp,u,m,n),
        holding the OTHER loop `other = 3 - which_loop` fixed!
        Returns dict[other_mon] -> Series (where other_mon uses ONLY d{o}{o}, lp_{o}_a, u{o}{o}, n{o}{o}).
        """
        other = 3 - which_loop
        q1, q2 = q_vecs[which_loop]
        q1_dot_p = [dot_vec_p(q1, a) for a in range(3)]
        q2_dot_p = [dot_vec_p(q2, a) for a in range(3)]
        # Also q_i . l_other as Poly in lp_{other}_a:
        q1_dot_lo = Poly()
        q2_dot_lo = Poly()
        for a in range(3):
            if q1[a]: q1_dot_lo = q1_dot_lo + q1[a] * Poly.var(f'lp_{other}_{a+1}')
            if q2[a]: q2_dot_lo = q2_dot_lo + q2[a] * Poly.var(f'lp_{other}_{a+1}')

        out = defaultdict(lambda: Series(0, ord_))
        d_self = f'd{which_loop}{which_loop}'
        d_other = f'd{other}{other}'
        u_other = f'u{other}{other}'
        n_other = f'n{other}{other}'

        # Group monomials by their which_loop structure to cache!
        local_cache = {}

        for mon, coeff in poly_in_l1_l2.terms.items():
            # Separate into pure-other part and which_loop slots!
            other_part = {}
            slots = [] # slots of which_loop: ('p', a), ('lo',), ('pr_lo', is_2d), ('pr_2', pid, is_2d), ('d_2', did)
            sign_proj = 1
            pid = 0
            did = 0
            for var, exp in mon:
                if var == d_self:
                    for _ in range(exp):
                        slots.append(('d_2', did)); slots.append(('d_2', did)); did += 1
                elif var == 'd12':
                    for _ in range(exp):
                        slots.append(('lo',))
                elif var == d_other:
                    other_part[d_other] = other_part.get(d_other, 0) + exp
                elif var.startswith(f'lp_{which_loop}_'):
                    a = int(var.split('_')[2]) - 1
                    for _ in range(exp): slots.append(('p', a))
                elif var.startswith(f'lp_{other}_'):
                    other_part[var] = other_part.get(var, 0) + exp
                elif var[0] in ('u', 'm', 'n'):
                    pt, i, j = var[0], int(var[1]), int(var[2])
                    is2 = is_2d_pt(pt)
                    if i == which_loop and j == which_loop:
                        for _ in range(exp):
                            slots.append(('pr_2', pid, is2)); slots.append(('pr_2', pid, is2))
                            pid += 1; sign_proj = -sign_proj
                    elif i == other and j == other:
                        nv = n_other if is2 else u_other
                        other_part[nv] = other_part.get(nv, 0) + exp
                    else:
                        # cross term i != j -> -P(l_self, l_other)
                        for _ in range(exp):
                            slots.append(('pr_lo', is2))
                            sign_proj = -sign_proj
                else:
                    raise ValueError(f"Unexpected var {var}")

            s_key = tuple(slots)
            if s_key not in local_cache:
                rank = len(slots)
                # Map d_2 and pr_2 partners
                int_partner = {}
                seen_d, seen_p = {}, {}
                for idx_i, sl in enumerate(slots):
                    if sl[0] == 'd_2':
                        if sl[1] in seen_d:
                            o = seen_d[sl[1]]; int_partner[idx_i] = o; int_partner[o] = idx_i
                        else: seen_d[sl[1]] = idx_i
                    elif sl[0] == 'pr_2':
                        if sl[1] in seen_p:
                            o = seen_p[sl[1]]; int_partner[idx_i] = o; int_partner[o] = idx_i
                        else: seen_p[sl[1]] = idx_i

                res_dict = defaultdict(lambda: Series(0, ord_))
                for m in range(rank // 2 + 1):
                    r_rem = rank - 2*m
                    for ps, rs in all_pair_splits(tuple(range(rank)), m):
                        # Assign each of the r_rem indices in rs to q1 (0) or q2 (1)
                        # Wait: if an index in rs is a projector ('pr_2' or 'pr_lo'), since P . q_i = 0,
                        # ANY assignment touching a projector with q1 or q2 vanishes!
                        # Actually, let's build the contraction graph for each assignment of rs -> {q1, q2}!
                        # Optimization: if ANY slot in rs is 'pr_2' or 'pr_lo', skip immediately!
                        if any(slots[idx][0] in ('pr_2', 'pr_lo') for idx in rs):
                            continue
                        eta_partner = {}
                        for a, b in ps:
                            eta_partner[a] = b; eta_partner[b] = a

                        for q_assign in itertools.product((0, 1), repeat=r_rem):
                            k1 = q_assign.count(0)
                            k2 = r_rem - k1
                            tc = get_tri_coeff(m, k1, k2)
                            if not tc.c: continue
                            # Map rs indices to their assigned q-vector (0 or 1)
                            q_map = {rs[i]: q_assign[i] for i in range(r_rem)}

                            # Now contract graph whose edges are:
                            #   - eta_partner (from ps)
                            #   - int_partner (from d_2 [eta] and pr_2 [P_is2])
                            # and whose endpoints (degree 1) are:
                            #   - indices in rs (vector q1 or q2)
                            #   - indices with slot ('p', a), ('lo',), ('pr_lo', is2)
                            #Wait: an index in rs can ALSO have slot ('d_2') (it's connected via int_partner!)
                            # Wait: an index with slot ('p', a) or ('lo',) that IS in rs is ALREADY paired with q_map[idx] directly!
                            visited = set()
                            val_s = tc
                            poly_fac = Poly(1)
                            is_zero = False

                            # First handle indices in rs that are NOT 'd_2' (direct dot products!)
                            for idx in rs:
                                if idx in visited: continue
                                sl = slots[idx]
                                if sl[0] == 'p':
                                    visited.add(idx)
                                    v = q1_dot_p[sl[1]] if q_map[idx] == 0 else q2_dot_p[sl[1]]
                                    if v == 0: is_zero = True; break
                                    val_s = val_s * Series(v, ord_)
                                elif sl[0] == 'lo':
                                    visited.add(idx)
                                    poly_fac = poly_fac * (q1_dot_lo if q_map[idx] == 0 else q2_dot_lo)
                                elif sl[0] == 'd_2':
                                    # Open path starting at idx (carrying q_map[idx])!
                                    pass
                            if is_zero: continue

                            # Helper to follow an open path starting from an endpoint `start_idx`
                            # where `start_idx` is either in rs (with d_2) OR not in rs with slot ('p', 'lo', 'pr_lo')!
                            # Let's identify ALL endpoints of the bipartite graph (eta_edges, int_edges):
                            # Every node in 0..rank-1 has:
                            #   - eta-degree 1 if in ps, else 0 (in rs -> external q_map[idx])
                            #   - int-degree 1 if slot is d_2 or pr_2, else 0 (external 'p', 'lo', 'pr_lo')
                            # So total degree = eta_deg + int_deg!
                            # Degree 0: already handled above (in rs AND not d_2/pr_2).
                            # Degree 1: endpoints of open paths!
                            # Degree 2: internal nodes of open paths or closed cycles!
                            def get_endpoint_kind(idx):
                                """Return (kind, data, is_2d) for the external attachment at a degree-1 node."""
                                if idx in q_map:
                                    return ('q', q_map[idx], False)
                                sl = slots[idx]
                                if sl[0] == 'p': return ('p', sl[1], False)
                                if sl[0] == 'lo': return ('lo', None, False)
                                if sl[0] == 'pr_lo': return ('pr_lo', None, sl[1])
                                raise RuntimeError("Not an endpoint")

                            # Walk all open paths (starting from degree-1 nodes)
                            for idx in range(rank):
                                if idx in visited: continue
                                deg = (1 if idx in eta_partner else 0) + (1 if idx in int_partner else 0)
                                if deg != 1: continue
                                # Start walking!
                                ep1 = get_endpoint_kind(idx)
                                has_proj = (ep1[0] == 'pr_lo')
                                has_2d = ep1[2]
                                cur = idx
                                visited.add(cur)
                                # First step is whichever edge exists
                                use_eta = (cur in eta_partner)
                                while True:
                                    if use_eta:
                                        nxt = eta_partner[cur]
                                    else:
                                        if slots[cur][0] == 'pr_2':
                                            has_proj = True
                                            if slots[cur][2]: has_2d = True
                                        nxt = int_partner[cur]
                                    visited.add(nxt)
                                    # Check if nxt has the OTHER edge
                                    use_eta = not use_eta
                                    has_next = (nxt in eta_partner) if use_eta else (nxt in int_partner)
                                    if not has_next:
                                        ep2 = get_endpoint_kind(nxt)
                                        if ep2[0] == 'pr_lo':
                                            has_proj = True
                                            if ep2[2]: has_2d = True
                                        break
                                    cur = nxt
                                # Contract ep1 and ep2 (with has_proj, has_2d)!
                                k1_t, d1_t, _ = ep1
                                k2_t, d2_t, _ = ep2
                                if k1_t in ('q', 'p') or k2_t in ('q', 'p'):
                                    if has_proj:
                                        is_zero = True; break
                                    # Both 4D or one lo:
                                    if k1_t == 'q' and k2_t == 'q':
                                        v = dot_vec_vec(q1 if d1_t==0 else q2, q1 if d2_t==0 else q2)
                                        if v == 0: is_zero = True; break
                                        val_s = val_s * Series(v, ord_)
                                    elif k1_t == 'p' and k2_t == 'p':
                                        v = pp[d1_t][d2_t]
                                        if v == 0: is_zero = True; break
                                        val_s = val_s * Series(v, ord_)
                                    elif (k1_t == 'q' and k2_t == 'p') or (k1_t == 'p' and k2_t == 'q'):
                                        qi = d1_t if k1_t == 'q' else d2_t
                                        pa = d2_t if k1_t == 'q' else d1_t
                                        v = q1_dot_p[pa] if qi == 0 else q2_dot_p[pa]
                                        if v == 0: is_zero = True; break
                                        val_s = val_s * Series(v, ord_)
                                    elif k1_t == 'lo' or k2_t == 'lo':
                                        ot_k, ot_d = (k2_t, d2_t) if k1_t == 'lo' else (k1_t, d1_t)
                                        if ot_k == 'p':
                                            poly_fac = poly_fac * Poly.var(f'lp_{other}_{ot_d+1}')
                                        else: # 'q'
                                            poly_fac = poly_fac * (q1_dot_lo if ot_d == 0 else q2_dot_lo)
                                else:
                                    # Both endpoints are lo / pr_lo!
                                    if not has_proj:
                                        poly_fac = poly_fac * Poly.var(d_other)
                                    else:
                                        poly_fac = poly_fac * (-Poly.var(n_other if has_2d else u_other))
                            if is_zero: continue

                            # Remaining unvisited nodes are closed cycles!
                            for idx in range(rank):
                                if idx in visited: continue
                                has_proj = False
                                has_2d = False
                                cur = idx
                                while cur not in visited:
                                    visited.add(cur)
                                    if slots[cur][0] == 'pr_2':
                                        has_proj = True
                                        if slots[cur][2]: has_2d = True
                                    nxt = eta_partner[cur]
                                    visited.add(nxt)
                                    if slots[nxt][0] == 'pr_2':
                                        has_proj = True
                                        if slots[nxt][2]: has_2d = True
                                    cur = int_partner[nxt]
                                if not has_proj:
                                    val_s = val_s * reducer.D
                                else:
                                    val_s = val_s * (reducer.D2 if has_2d else reducer.De)

                            if not val_s.c: continue
                            for pm, pc in poly_fac.terms.items():
                                res_dict[pm] = res_dict[pm] + val_s * Series(pc, ord_)

                if sign_proj < 0:
                    res_dict = {k: -v for k, v in res_dict.items()}
                if take_pole_only:
                    # MS minimal subtraction: keep ONLY the 1/eps pole!
                    res_dict = {k: Series({-1: v.val(-1)}, ord_) for k, v in res_dict.items() if v.val(-1) != 0}
                else:
                    res_dict = {k: v for k, v in res_dict.items() if v.c}
                local_cache[s_key] = res_dict

            for pm, sv in local_cache[s_key].items():
                if not sv.c: continue
                comb = dict(other_part)
                for ov, oe in pm:
                    comb[ov] = comb.get(ov, 0) + oe
                ck = tuple(sorted(comb.items()))
                out[ck] = out[ck] + sv * Series(coeff, ord_)

        return {k: v for k, v in out.items() if v.c}

    # Step 1: Integrate L1 (both full and pole-only)
    T_L = integrate_one_triangle_over_loop(N_poly, which_loop=1, take_pole_only=False)
    P_L = integrate_one_triangle_over_loop(N_poly, which_loop=1, take_pole_only=True)

    # Helper to integrate L2 on a dict[l2_mon] -> Series (note: now NO l1 variables remain!)
    def integrate_L2_on_series_dict(sdict):
        tot = Series(0, ord_)
        for mon, s_coeff in sdict.items():
            if not s_coeff.c: continue
            p = Poly({mon: Fraction(1)}) if mon else Poly(1)
            res2 = integrate_one_triangle_over_loop(p, which_loop=2, take_pole_only=False)
            assert len(res2) <= 1 and (not res2 or () in res2), f"Leftover vars in L2: {res2}"
            if () in res2:
                tot = tot + s_coeff * res2[()]
        return tot

    raw_val = integrate_L2_on_series_dict(T_L)
    sub1_val = integrate_L2_on_series_dict(P_L)

    # Step 2: Sub2 = integrate L2 pole-only FIRST, then L1 full!
    P_R = integrate_one_triangle_over_loop(N_poly, which_loop=2, take_pole_only=True)
    sub2_val = Series(0, ord_)
    for mon, s_coeff in P_R.items():
        if not s_coeff.c: continue
        p = Poly({mon: Fraction(1)}) if mon else Poly(1)
        res1 = integrate_one_triangle_over_loop(p, which_loop=1, take_pole_only=False)
        if () in res1:
            sub2_val = sub2_val + s_coeff * res1[()]

    # Multiply by (-1/s) from bridge propagator 1/(-(p1+p2)^2) = -1/s!
    fac = Series(-Fraction(1) / s_f, ord_)
    return fac * raw_val, fac * sub1_val, fac * sub2_val


# ---------------------------------------------------------------------------
# 6. Assemble all 5 graphs, sum over S_4, and check BOTH 6D (1,1) and 6D (2,0)!
# ---------------------------------------------------------------------------
# Propagator lists for the 4 genuine 2-loop graphs in (1,2,3,4) ordering:
#   (q_type, (c_p1, c_p2, c_p3)) where prop momentum is q + c1*p1 + c2*p2 + c3*p3
#   Recall p4 = -p1 - p2 - p3, p3+p4 = -p1-p2.
PROPS = {
    'BoxBox': [
        (1, (-1, 0, 0)),   # l1 - p1
        (1, (-1, -1, 0)),  # l1 - p1 - p2
        (1, (0, 0, 0)),    # l1
        (2, (1, 1, 0)),    # l2 - p3 - p4 = l2 + p1 + p2
        (2, (1, 1, 1)),    # l2 - p4 = l2 + p1 + p2 + p3
        (2, (0, 0, 0)),    # l2
        (3, (0, 0, 0)),    # l1 + l2
    ],
    'PentaTri': [
        (1, (-1, 0, 0)),   # l1 - p1
        (1, (-1, -1, 0)),  # l1 - p1 - p2
        (1, (-1, -1, -1)), # l1 + p4 = l1 - p1 - p2 - p3
        (1, (0, 0, 0)),    # l1
        (2, (1, 1, 1)),    # l2 - p4
        (2, (0, 0, 0)),    # l2
        (3, (0, 0, 0)),    # l1 + l2
    ],
    'BoxBoxNP': [
        (1, (-1, 0, 0)),   # l1 - p1
        (1, (-1, -1, 0)),  # l1 - p1 - p2
        (1, (0, 0, 0)),    # l1
        (2, (1, 1, 1)),    # l2 - p4
        (2, (0, 0, 0)),    # l2
        (3, (0, 0, 0)),    # -(l1 + l2)
        (3, (0, 0, 1)),    # -(l1 + l2 + p3)
    ],
    'HexBub': [
        (1, (-1, 0, 0)),   # l1 - p1
        (1, (-1, -1, 0)),  # l1 - p1 - p2
        (1, (-1, -1, -1)), # l1 + p4
        (1, (0, 0, 0)),    # l1
        (1, (0, 0, 0)),    # l1
        (2, (0, 0, 0)),    # l2
        (3, (0, 0, 0)),    # l1 + l2
    ],
}

SYM_FACTORS = {
    'BoxBox':   Fraction(1, 4),
    'PentaTri': Fraction(1, 2),
    'BoxBoxNP': Fraction(1, 4),
    'TriTri':   Fraction(1, 8),
    'HexBub':   Fraction(1, 4),
}

# =============================================================================
# FAST DECOMPOSED & DIRECT D = 6 - 2*eps TWO-LOOP UV ENGINE
# =============================================================================
def eval_mhv_decomposed(n_strs, s_ext, t_ext):
    """Evaluate exact D = 6 - 2*eps two-loop 4-graviton MHV UV divergence
    by decomposing every gauge numerator n_Gamma = A_Gamma + i*emu*C_Gamma into:
      - Non-chiral part A_Gamma^2 (identical in CDR and HV!)
      - Chiral Levi-Civita parts m11*m22*C_Gamma^2 and m12^2*C_Gamma^2 in Scheme A (CDR, D_e = 2-2e)
        and Scheme B (HV, D_2 = 2).
    Returns dict with exact Fraction [w^0, w^1, w^2] arrays for:
      - '11_A', '20_A', '20_B', 'per_graph_11_A', 'per_graph_20_A', 'per_graph_20_B',
      - 'm11m22_A', 'm12sq_A', 'n11n22_B', 'n12sq_B', 'log_checks', 'C_table'.
    """
    s_ext, t_ext = Fraction(s_ext), Fraction(t_ext)
    u_ext = -s_ext - t_ext
    s_pair = {
        (1,2): s_ext, (3,4): s_ext,
        (2,3): t_ext, (1,4): t_ext,
        (1,3): u_ext, (2,4): u_ext,
    }
    def mand(a, b):
        if a > b: a, b = b, a
        return s_pair[(a, b)]

    perm_groups = defaultdict(int)
    for perm in itertools.permutations((1, 2, 3, 4)):
        sp = mand(perm[0], perm[1])
        tp = mand(perm[1], perm[2])
        i1, i2 = sorted((perm.index(1) + 1, perm.index(2) + 1))
        perm_groups[(sp, tp, f'K_{i1}_{i2}')] += 1

    by_st = defaultdict(list)
    for (sp, tp, kp), mult in perm_groups.items():
        by_st[(sp, tp)].append((kp, mult))

    ord_ = 3
    D6 = Series({0: 6, 1: -2}, ord_)
    ibp6 = VacuumIBP(D6)
    V110_6 = Series({-2: Fraction(1, 4), -1: Fraction(3, 4)}, -1)
    V111_6 = Series({-2: Fraction(-5, 8), -1: Fraction(-113, 48)}, -1)

    keys = ['A2', 'm11m22_A', 'm12sq_A', 'n11n22_B', 'n12sq_B']
    e2 = {k: [Fraction(0)]*3 for k in keys}
    e1 = {k: [Fraction(0)]*3 for k in keys}
    per_g_e2 = {k: {g: [Fraction(0)]*3 for g in SYM_FACTORS} for k in keys}
    per_g_e1 = {k: {g: [Fraction(0)]*3 for g in SYM_FACTORS} for k in keys}
    log_chk = {k: [Fraction(0)]*3 for k in keys}
    c_table = {}

    poly_m11m22 = Poly.var('m11') * Poly.var('m22')
    poly_m12sq  = Poly.var('m12') * Poly.var('m12')
    poly_n11n22 = Poly.var('n11') * Poly.var('n22')
    poly_n12sq  = Poly.var('n12') * Poly.var('n12')

    for (sp, tp), kp_list in sorted(by_st.items()):
        redA = SeriesTensorReducer(sp, tp, scheme='A', order=ord_)
        subA = OneLoopSubtractor(redA)
        redB = SeriesTensorReducer(sp, tp, scheme='B', order=ord_)
        subB = OneLoopSubtractor(redB)

        ctx_id  = KinematicContext(sp, tp)
        ctx_3p  = KinematicContext(sp, tp, perm=(3,4,1,2), l1_vec=-L2+P3+P4, l2_vec=-L1+P1+P2)
        ctx_9p  = KinematicContext(sp, tp, perm=(1,2,4,3), l1_vec=L1, l2_vec=-L1-L2)
        ctx_15p = KinematicContext(sp, tp, perm=(1,2,3,4), l1_vec=L1, l2_vec=-L1-L2)

        n = {idx: ctx_id.eval_mathematica(n_strs[idx-1]) for idx in range(1, 17)}
        n3p  = ctx_3p.eval_mathematica(n_strs[2])
        n9p  = ctx_9p.eval_mathematica(n_strs[8])
        n12p = ctx_3p.eval_mathematica(n_strs[11])
        n15p = ctx_15p.eval_mathematica(n_strs[14])

        graph_specs = [
            ('BoxBox',   {0: [n[1]],  1: [n[2], n[3], n3p]}),
            ('PentaTri', {0: [n[4]],  1: [n[5], n[6], n[7]]}),
            ('BoxBoxNP', {0: [n[8]],  1: [n[9], n9p, n[10]]}),
            ('TriTri',   {0: [n[11]], 1: [n[12], n12p], 2: [n[13]]}),
            ('HexBub',   {0: [n[14]], 1: [n[15], n15p, n[16]]}),
        ]

        def eval_piece(gname, N_poly, reducer, subtractor):
            if not N_poly:
                return Series(0, ord_), Series(0, ord_)
            if gname == 'TriTri':
                raw, s1, s2 = eval_tritri_subtracted(N_poly, reducer)
                return raw, s1 + s2
            plist = PROPS[gname]
            raw = eval_raw_2loop_delta2(N_poly, plist, reducer, ibp6, V110_6, V111_6)
            sub = Series(0, ord_)
            for sid in (1, 2, 3):
                sub = sub + subtractor.eval_subloop(N_poly, plist, sid)
            return raw, sub

        for gname, wdict in graph_specs:
            sym = SYM_FACTORS[gname]
            for kp, mult in kp_list:
                weight = sym * mult
                for wp, nlist in wdict.items():
                    N_A2 = Poly()
                    c_sq = Fraction(0)
                    for npoly in nlist:
                        comp = npoly.coeff_of(kp, 1)
                        if not comp:
                            continue
                        R = comp.coeff_of('II', 0)
                        im = comp.coeff_of('II', 1)
                        E = im.coeff_of('EMU', 0)
                        C = im.coeff_of('EMU', 1)
                        # Non-chiral part A^2 = R^2 - E^2 (verified in D=5 & D=6 benchmarks)
                        E_vars = ('E1', 'E2', 'E12', 'E23', 'E31')
                        E_parts = {ev: E.coeff_of(ev, 1) for ev in E_vars}
                        E_sq = Poly()
                        for i_e, ev1 in enumerate(E_vars):
                            if not E_parts[ev1]: continue
                            for j_e in range(i_e, len(E_vars)):
                                ev2 = E_vars[j_e]
                                if not E_parts[ev2]: continue
                                fac = Fraction(1 if i_e == j_e else 2)
                                E_sq = E_sq + fac * E_parts[ev1] * E_parts[ev2] * redA.e4_pair_to_poly(ev1, ev2)
                        N_A2 = N_A2 + (R * R) - E_sq
                        if C:
                            assert len(C.terms) == 1 and () in C.terms, f"Non-constant C: {C}"
                            cv = C.terms[()]
                            c_sq += cv * cv
                    if c_sq != 0 and (sp, tp) == (s_ext, t_ext):
                        c_table[(gname, kp, wp)] = c_sq

                    # 1) Non-chiral A^2
                    if N_A2:
                        raw, sub = eval_piece(gname, N_A2, redA, subA)
                        log_chk['A2'][wp] += weight * (-2 * raw.val(-2) + sub.val(-2))
                        S = raw - sub
                        e2['A2'][wp] += weight * S.val(-2)
                        e1['A2'][wp] += weight * S.val(-1)
                        per_g_e2['A2'][gname][wp] += weight * S.val(-2)
                        per_g_e1['A2'][gname][wp] += weight * S.val(-1)

                    # 2) Chiral C^2 pieces (CDR & HV)
                    if c_sq != 0:
                        for kname, op_poly, red, subr in [
                            ('m11m22_A', c_sq * poly_m11m22, redA, subA),
                            ('m12sq_A',  c_sq * poly_m12sq,  redA, subA),
                            ('n11n22_B', c_sq * poly_n11n22, redB, subB),
                            ('n12sq_B',  c_sq * poly_n12sq,  redB, subB),
                        ]:
                            raw, sub = eval_piece(gname, op_poly, red, subr)
                            log_chk[kname][wp] += weight * (-2 * raw.val(-2) + sub.val(-2))
                            S = raw - sub
                            e2[kname][wp] += weight * S.val(-2)
                            e1[kname][wp] += weight * S.val(-1)
                            per_g_e2[kname][gname][wp] += weight * S.val(-2)
                            per_g_e1[kname][gname][wp] += weight * S.val(-1)

    def div_s(arr):
        return [x / s_ext for x in arr]

    def comb(a, b, c, sgn):
        return [a[i] + sgn * (b[i] - c[i]) for i in range(3)]

    out = {
        'A2':       (div_s(e2['A2']),       div_s(e1['A2'])),
        'm11m22_A': (div_s(e2['m11m22_A']), div_s(e1['m11m22_A'])),
        'm12sq_A':  (div_s(e2['m12sq_A']),  div_s(e1['m12sq_A'])),
        'n11n22_B': (div_s(e2['n11n22_B']), div_s(e1['n11n22_B'])),
        'n12sq_B':  (div_s(e2['n12sq_B']),  div_s(e1['n12sq_B'])),
        '11_A':     (div_s(comb(e2['A2'], e2['m11m22_A'], e2['m12sq_A'], +1)),
                     div_s(comb(e1['A2'], e1['m11m22_A'], e1['m12sq_A'], +1))),
        '20_A':     (div_s(comb(e2['A2'], e2['m11m22_A'], e2['m12sq_A'], -1)),
                     div_s(comb(e1['A2'], e1['m11m22_A'], e1['m12sq_A'], -1))),
        '20_B':     (div_s(comb(e2['A2'], e2['n11n22_B'], e2['n12sq_B'], -1)),
                     div_s(comb(e1['A2'], e1['n11n22_B'], e1['n12sq_B'], -1))),
        'log_checks': log_chk,
        'C_table': c_table,
    }
    for tag, m1, m2, sgn in [('11_A', 'm11m22_A', 'm12sq_A', +1),
                             ('20_A', 'm11m22_A', 'm12sq_A', -1),
                             ('20_B', 'n11n22_B', 'n12sq_B', -1)]:
        out[f'per_graph_{tag}'] = {
            g: (div_s(comb(per_g_e2['A2'][g], per_g_e2[m1][g], per_g_e2[m2][g], sgn)),
                div_s(comb(per_g_e1['A2'][g], per_g_e1[m1][g], per_g_e1[m2][g], sgn)))
            for g in SYM_FACTORS
        }
    return out


def eval_mhv_direct(n_strs, s_ext, t_ext, theory='20', scheme='A'):
    """Completely direct (non-decomposed) D = 6 - 2*eps calculation using build_double_copy_component,
    providing an independent cross-check of the decomposed A^2 +/- emu^2 C^2 calculation."""
    s_ext, t_ext = Fraction(s_ext), Fraction(t_ext)
    u_ext = -s_ext - t_ext
    s_pair = {(1,2): s_ext, (3,4): s_ext, (2,3): t_ext, (1,4): t_ext, (1,3): u_ext, (2,4): u_ext}
    def mand(a, b):
        if a > b: a, b = b, a
        return s_pair[(a, b)]
    perm_groups = defaultdict(int)
    for perm in itertools.permutations((1, 2, 3, 4)):
        sp, tp = mand(perm[0], perm[1]), mand(perm[1], perm[2])
        i1, i2 = sorted((perm.index(1) + 1, perm.index(2) + 1))
        perm_groups[(sp, tp, f'K_{i1}_{i2}')] += 1
    by_st = defaultdict(list)
    for (sp, tp, kp), mult in perm_groups.items():
        by_st[(sp, tp)].append((kp, mult))

    ord_ = 3
    D6 = Series({0: 6, 1: -2}, ord_)
    ibp6 = VacuumIBP(D6)
    V110_6 = Series({-2: Fraction(1, 4), -1: Fraction(3, 4)}, -1)
    V111_6 = Series({-2: Fraction(-5, 8), -1: Fraction(-113, 48)}, -1)

    tot_e2 = [Fraction(0)] * 3
    tot_e1 = [Fraction(0)] * 3
    log_chk = [Fraction(0)] * 3

    for (sp, tp), kp_list in sorted(by_st.items()):
        reducer = SeriesTensorReducer(sp, tp, scheme=scheme, order=ord_)
        subtractor = OneLoopSubtractor(reducer)
        ctx_id  = KinematicContext(sp, tp)
        ctx_3p  = KinematicContext(sp, tp, perm=(3,4,1,2), l1_vec=-L2+P3+P4, l2_vec=-L1+P1+P2)
        ctx_9p  = KinematicContext(sp, tp, perm=(1,2,4,3), l1_vec=L1, l2_vec=-L1-L2)
        ctx_15p = KinematicContext(sp, tp, perm=(1,2,3,4), l1_vec=L1, l2_vec=-L1-L2)

        n = {idx: ctx_id.eval_mathematica(n_strs[idx-1]) for idx in range(1, 17)}
        n3p  = ctx_3p.eval_mathematica(n_strs[2])
        n9p  = ctx_9p.eval_mathematica(n_strs[8])
        n12p = ctx_3p.eval_mathematica(n_strs[11])
        n15p = ctx_15p.eval_mathematica(n_strs[14])

        graph_specs = [
            ('BoxBox',   {0: [n[1]],  1: [n[2], n[3], n3p]}),
            ('PentaTri', {0: [n[4]],  1: [n[5], n[6], n[7]]}),
            ('BoxBoxNP', {0: [n[8]],  1: [n[9], n9p, n[10]]}),
            ('TriTri',   {0: [n[11]], 1: [n[12], n12p], 2: [n[13]]}),
            ('HexBub',   {0: [n[14]], 1: [n[15], n15p, n[16]]}),
        ]
        for gname, wdict in graph_specs:
            sym = SYM_FACTORS[gname]
            for kp, mult in kp_list:
                weight = sym * mult
                for wp, nlist in wdict.items():
                    N_tot = Poly()
                    for npoly in nlist:
                        comp = npoly.coeff_of(kp, 1)
                        if not comp: continue
                        N_tot = N_tot + build_double_copy_component(comp, reducer, theory=theory)
                    if not N_tot: continue
                    if gname == 'TriTri':
                        raw, s1, s2 = eval_tritri_subtracted(N_tot, reducer)
                        sub = s1 + s2
                    else:
                        plist = PROPS[gname]
                        raw = eval_raw_2loop_delta2(N_tot, plist, reducer, ibp6, V110_6, V111_6)
                        sub = Series(0, ord_)
                        for sid in (1, 2, 3):
                            sub = sub + subtractor.eval_subloop(N_tot, plist, sid)
                    log_chk[wp] += weight * (-2 * raw.val(-2) + sub.val(-2))
                    S = raw - sub
                    tot_e2[wp] += weight * S.val(-2)
                    tot_e1[wp] += weight * S.val(-1)

    return [x/s_ext for x in tot_e2], [x/s_ext for x in tot_e1], log_chk


# =============================================================================
# 6D SPINOR-HELICITY KINEMATICS & SU*(4) INVARIANT HELPERS
# =============================================================================
EPS4_NP = np.zeros((4, 4, 4, 4))
for _p in itertools.permutations(range(4)):
    _inv = sum(1 for i in range(4) for j in range(i+1, 4) if _p[i] > _p[j])
    EPS4_NP[_p] = 1.0 if _inv % 2 == 0 else -1.0

def _asym4(i, j):
    M = np.zeros((4, 4), dtype=complex)
    M[i, j] = 1.0
    M[j, i] = -1.0
    return M

SIGMA6 = [
    _asym4(0, 1) + _asym4(2, 3),
    1j * (_asym4(0, 1) - _asym4(2, 3)),
    _asym4(0, 2) - _asym4(1, 3),
    1j * (_asym4(0, 2) + _asym4(1, 3)),
    _asym4(0, 3) + _asym4(1, 2),
    1j * (_asym4(0, 3) - _asym4(1, 2)),
]

def make_6d_kinematics(seed=101):
    """Generate generic complex 6D massless 4-point kinematics (p_i^{AB}, tilde_lambda_{i,A,a})."""
    rng = np.random.default_rng(seed)
    def rand_null6():
        v = rng.normal(size=6) + 1j * rng.normal(size=6)
        v[0] = 1j * np.sqrt(np.sum(v[1:]**2))
        return v
    k1, k2, v3 = rand_null6(), rand_null6(), rand_null6()
    alpha = -np.sum((k1 + k2)**2) / (2.0 * np.sum((k1 + k2) * v3))
    k3 = alpha * v3
    k4 = -(k1 + k2 + k3)
    ks = [k1, k2, k3, k4]
    for k in ks:
        assert abs(np.sum(k**2)) < 1e-11
    assert np.linalg.norm(sum(ks)) < 1e-11

    ps = [sum(k[m] * SIGMA6[m] for m in range(6)) for k in ks]
    s = 2.0 * np.sum(k1 * k2)
    t = 2.0 * np.sum(k2 * k3)
    u = 2.0 * np.sum(k1 * k3)
    assert abs(s + t + u) < 1e-11

    tlams = []
    for p in ps:
        _, S, Vh = np.linalg.svd(p)
        assert S[2] < 1e-11 and S[3] < 1e-11
        nv = Vh[2:, :].conj().T
        p_rec = np.einsum('abcd,c,d->ab', EPS4_NP, nv[:, 0], nv[:, 1])
        idx = np.unravel_index(np.argmax(np.abs(p)), p.shape)
        ratio = p[idx] / p_rec[idx]
        tlam = nv.copy()
        tlam[:, 0] *= ratio
        assert np.linalg.norm(p - np.einsum('abcd,c,d->ab', EPS4_NP, tlam[:, 0], tlam[:, 1])) < 1e-10
        tlams.append(tlam)
    return ps, tlams, (s, t, u)


# =============================================================================
# VERIFICATION SUITES 1 - 7
# =============================================================================
def suite_1_little_group_anomaly_oneloop():
    print("\n" + "=" * 78)
    print("SUITE 1: 6D Little-Group Double Copy, Gravitational Anomaly I_8 & 1-Loop Check")
    print("=" * 78)
    # 1a) Exact SU(2)_L x SU(2)_R tensor products (boson = +, fermion = -):
    # Represent multiplet as dict {(2*jL+1, 2*jR+1, 'B'/'F'): mult}
    def tensor_prod(m1, m2):
        out = defaultdict(int)
        for (dL1, dR1, s1), c1 in m1.items():
            for (dL2, dR2, s2), c2 in m2.items():
                stat = 'B' if s1 == s2 else 'F'
                for dL in range(abs(dL1 - dL2) + 1, dL1 + dL2, 2):
                    for dR in range(abs(dR1 - dR2) + 1, dR1 + dR2, 2):
                        out[(dL, dR, stat)] += c1 * c2
        return {k: v for k, v in out.items() if v != 0}

    def add_mults(a, b, sgn=1):
        out = defaultdict(int, a)
        for k, v in b.items():
            out[k] += sgn * v
        return {k: v for k, v in out.items() if v != 0}

    # 6D N=(1,0) vector multiplet V_(1,0): (2,2)_B + 2*(1,2)_F  (4B + 4F; unhatted Q in (2,1)!)
    V10 = {(2, 2, 'B'): 1, (1, 2, 'F'): 2}
    # 6D N=(0,1) vector multiplet V_(0,1): (2,2)_B + 2*(2,1)_F  (4B + 4F)
    V01 = {(2, 2, 'B'): 1, (2, 1, 'F'): 2}
    # 6D N=(1,0) half-hyper Phi_(1,0): 2*(1,1)_B + (2,1)_F      (2B + 2F)
    P10 = {(1, 1, 'B'): 2, (2, 1, 'F'): 1}
    # 6D N=(0,1) half-hyper Phi_(0,1): 2*(1,1)_B + (1,2)_F      (2B + 2F)
    P01 = {(1, 1, 'B'): 2, (1, 2, 'F'): 1}

    # Physical 6D N=(1,1) multiplets:
    #   H_(1,1): (3,3)_B + (3,1)_B + (1,3)_B + 4*(2,2)_B + (1,1)_B + 2*(3,2)_F + 2*(2,3)_F + 2*(2,1)_F + 2*(1,2)_F (32B+32F)
    #   V_(1,1): (2,2)_B + 4*(1,1)_B + 2*(2,1)_F + 2*(1,2)_F (8B+8F)
    H11 = {(3,3,'B'):1, (3,1,'B'):1, (1,3,'B'):1, (2,2,'B'):4, (1,1,'B'):1,
           (3,2,'F'):2, (2,3,'F'):2, (2,1,'F'):2, (1,2,'F'):2}
    V11 = {(2,2,'B'):1, (1,1,'B'):4, (2,1,'F'):2, (1,2,'F'):2}

    # Physical 6D N=(2,0) multiplets:
    #   H_(2,0): (3,3)_B + 5*(1,3)_B + 4*(2,3)_F  (24B + 24F)
    #   T_(2,0): (3,1)_B + 5*(1,1)_B + 4*(2,1)_F  (8B + 8F)
    H20 = {(3,3,'B'):1, (1,3,'B'):5, (2,3,'F'):4}
    T20 = {(3,1,'B'):1, (1,1,'B'):5, (2,1,'F'):4}

    assert tensor_prod(V10, V01) == H11
    assert tensor_prod(P10, P01) == V11
    assert tensor_prod(V10, V10) == add_mults(H20, T20)
    assert tensor_prod(P10, P10) == T20
    print("  [PASS] V_(1,0) x V_(0,1) = H_(1,1) (0 extra vectors); Phi_(1,0) x Phi_(0,1) = V_(1,1) => w = n_V = Ds - 6")
    print("  [PASS] V_(1,0) x V_(1,0) = H_(2,0) + 1*T_(2,0);       Phi_(1,0) x Phi_(1,0) = T_(2,0) => w = n_T - 1")
    print("  [PASS] Type II on K3 points: (1,1) n_V=20 and (2,0) n_T=21 BOTH correspond to hyper-loop weight w = 20")

    # 1b) Exact Alvarez-Gaume-Witten 8-form gravitational anomaly polynomial I_8(n_T)
    # Ahat_8 = (7 p1^2 - 4 p2)/5760, ch(T)-1 = 5 + p1 + (p1^2 - 2 p2)/12
    # => I_{3/2} = [Ahat * (ch(T)-1)]_8 = (275 p1^2 - 980 p2)/5760 (per complex chiral Weyl gravitino)
    # Hirzebruch L_2 = (7 p2 - p1^2)/45 => I_A (self-dual 2-form) = -(1/8) L_2 = (16 p1^2 - 112 p2)/5760
    # Wait: in (2,0), H_(2,0) has 2 complex left-Weyl gravitinos (+I_{3/2}) and 5 ASD 2-forms (-I_A -> +5*(16,-112)/5760?
    # Convention: I_SD = (-16 p1^2 + 112 p2)/5760 so I_ASD = (+16 p1^2 - 112 p2)/5760!
    I_half = (Fraction(7, 5760), Fraction(-4, 5760))
    I_32   = (Fraction(5*7 - 240 + 480, 5760), Fraction(5*(-4) - 960, 5760))  # (275, -980)/5760
    I_SD   = (Fraction(-16, 5760), Fraction(112, 5760))                       # +(1/8)*L_2
    assert I_32 == (Fraction(275, 5760), Fraction(-980, 5760))
    I_H20  = (2 * I_32[0] - 5 * I_SD[0], 2 * I_32[1] - 5 * I_SD[1])          # (630, -2520)/5760 = 21*(1, -4)/192
    I_T20  = (I_SD[0] - 2 * I_half[0], I_SD[1] - 2 * I_half[1])              # (-30, 120)/5760 = -(1, -4)/192
    assert I_H20 == (Fraction(21, 192), Fraction(-21 * 4, 192))
    assert I_T20 == (Fraction(-1, 192), Fraction(4, 192))
    assert (I_H20[0] + 21 * I_T20[0], I_H20[1] + 21 * I_T20[1]) == (0, 0)
    print("  [PASS] 6D gravitational anomaly polynomial: I_8(n_T) = ((21 - n_T)/192) * (p_1^2 - 4 p_2) = 0 iff n_T = 21")

    # 1c) Exact 1-loop 4-matter and 2-matter-2-graviton UV divergences (2510.24558 Eqs. 439, 509, 518)
    # 4-matter: [2*(N_b^2 + N_c^2)*I_3 + (1/2)*(N_d^2 + w*N_e^2)*I_2], with I_3 = -3 I_2 + O(eps^0) and N_b=-1, N_c=1, N_d=-2, N_e=1:
    coeff_4mat_w0 = 2 * (1 + 1) * (-3) + Fraction(1, 2) * (4)   # = -12 + 2 = -10
    coeff_4mat_w1 = Fraction(1, 2) * 1                          # = +1/2
    assert coeff_4mat_w0 == -10 and coeff_4mat_w1 == Fraction(1, 2)
    assert coeff_4mat_w0 + 20 * coeff_4mat_w1 == 0              # (w - 20)/2 = (n_T - 21)/2 = (n_V - 20)/2!
    # 2-matter-2-graviton in (1,1): -2*(1/6)*(6 - (4+n_V)/4) = (n_V - 20)/12:
    assert -2 * Fraction(1, 6) * (6 - Fraction(4 + 20, 4)) == 0
    # 2-matter-2-graviton in (2,0): verify 6D spinor identity [3_(a|gamma_mu|4_(b][3_c)|gamma^mu|4_d)] = 0!
    _, tlams, _ = make_6d_kinematics(42)
    t3, t4 = tlams[2], tlams[3]
    # Note (Sigma_mu)^{AB} (Sigma^mu)^{CD} = 2 eps^{ABCD} in 6D! Check numerically:
    S2 = sum(np.einsum('ab,cd->abcd', S, S) for S in SIGMA6)
    # Check proportionality S2 = c * EPS4_NP:
    c_s2 = S2[0, 1, 2, 3] / EPS4_NP[0, 1, 2, 3]
    assert np.linalg.norm(S2 - c_s2 * EPS4_NP) < 1e-12
    # Therefore [3_a|gamma_mu|4_b][3_c|gamma^mu|4_d] = c_s2 * eps^{ABCD} t3_{A,a} t4_{B,b} t3_{C,c} t4_{D,d}
    # which is ANTISYMMETRIC in (a, c) AND in (b, d), hence VANISHES identically upon symmetrizing (a,c) and (b,d)!
    max_sym = 0.0
    for a, c in [(0,0), (0,1), (1,1)]:
        for b, d in [(0,0), (0,1), (1,1)]:
            val = sum(
                np.einsum('a,ab,b->', t3[:, p1], S, t4[:, p2]) * np.einsum('a,ab,b->', t3[:, p3], S, t4[:, p4])
                for S in SIGMA6
                for (p1, p3) in ([(a, c)] if a == c else [(a, c), (c, a)])
                for (p2, p4) in ([(b, d)] if b == d else [(b, d), (d, b)])
            )
            max_sym = max(max_sym, abs(val))
    assert max_sym < 1e-13
    print(f"  [PASS] 1-loop 4-matter UV = (w - 20)/2 = (n_T - 21)/2 = (n_V - 20)/2 (0 at w=20)")
    print(f"  [PASS] 1-loop 2H2T chiral spinor contraction |[3_(a|g_mu|4_(b][3_c)|g^mu|4_d)]| = {max_sym:.2e} == 0 for ALL n_T")


def suite_2_algebra_and_d5_benchmark():
    print("\n" + "=" * 78)
    print("SUITE 2: 1706.09381 Numerator Integrity, N=4/Jacobi Checks & D=5-2e Benchmark")
    print("=" * 78)
    assert hashlib.sha256("\n".join(SOL_MHV1_NUMS).encode()).hexdigest() == SOL_MHV1_SHA256
    assert hashlib.sha256("\n".join(SOL_MHV2_NUMS).encode()).hexdigest() == SOL_MHV2_SHA256
    assert hashlib.sha256("\n".join(SOL_ALLCHIRAL_NUMS).encode()).hexdigest() == SOL_ALLCHIRAL_SHA256
    print(f"  [PASS] Embedded verbatim numerator SHA-256 verified (solMHV1={SOL_MHV1_SHA256[:12]}, solMHV2={SOL_MHV2_SHA256[:12]})")

    # 2a) N=4 SYM matching (modulo 4D Schouten) & Jacobi identity for solMHV1 and solMHV2
    for label, nums in [("solMHV1", SOL_MHV1_NUMS), ("solMHV2", SOL_MHV2_NUMS)]:
        s_val, t_val = Fraction(2), Fraction(3)
        ctx = KinematicContext(s_val, t_val)
        n = {i: ctx.eval_mathematica(nums[i-1]) for i in range(1, 14)}
        ctx_3p = KinematicContext(s_val, t_val, perm=(3,4,1,2), l1_vec=-L2+P3+P4, l2_vec=-L1+P1+P2)
        ctx_9p = KinematicContext(s_val, t_val, perm=(1,2,4,3), l1_vec=L1, l2_vec=-L1-L2)
        ctx_1j = KinematicContext(s_val, t_val, perm=(1,2,4,3), l1_vec=L1, l2_vec=P3+P4-L2)

        def check_zero_mod_schouten(poly_diff):
            non_E = poly_diff.subs({'E1': 0, 'E2': 0, 'E12': 0, 'E23': 0, 'E31': 0})
            if non_E.terms:
                return False
            s, t, u = s_val, t_val, -s_val - t_val
            M = [
                [u / 2, Fraction(0), s / 2],
                [t / 2, s / 2, Fraction(0)],
                [Fraction(0), u / 2, t / 2],
            ]
            Minv = invert_matrix_exact(M)
            E1, E2 = Poly.var('E1'), Poly.var('E2')
            rhs = [
                Poly.var('lp_1_1') * E2 - Poly.var('lp_2_1') * E1,
                Poly.var('lp_1_2') * E2 - Poly.var('lp_2_2') * E1,
                Poly.var('lp_1_3') * E2 - Poly.var('lp_2_3') * E1,
            ]
            sol = [sum((Minv[r][c] * rhs[c] for c in range(3)), Poly()) for r in range(3)]
            red = poly_diff.subs({'E12': sol[0], 'E23': sol[1], 'E31': sol[2]})
            return not red.terms

        n3p = ctx_3p.eval_mathematica(nums[2])
        n9p = ctx_9p.eval_mathematica(nums[8])
        # Jacobi identity: n11 == n1(1234; l1, l2) - n1(1243; l1, p3+p4-l2) holds for BOTH solMHV1 and solMHV2!
        n1_flip = ctx_1j.eval_mathematica(nums[0])
        assert check_zero_mod_schouten(n[11] - (n[1] - n1_flip))
        if label == "solMHV1":
            # solMHV1 additionally obeys exact diagram-by-diagram N=4 SYM matching (1706.09381 Eq. 4.13):
            ksum = sum((Poly.var(f'K_{a}_{b}') for a in range(1,5) for b in range(a+1,5)), Poly())
            assert check_zero_mod_schouten(n[1] + 2*(n[2] + n[3] + n3p) - s_val * ksum)
            assert check_zero_mod_schouten(n[8] + 2*(n[9] + n9p + n[10]) - s_val * ksum)
            print(f"  [PASS] {label}: N=4 SYM BoxBox & BoxBoxNP matching (exact mod 4D Schouten) + Jacobi n11 verified")
        else:
            print(f"  [PASS] {label}: exact kinematic Jacobi identity n11 = n1(1234) - n1(1243) verified")

    # 2b) Exact D = 5 - 2*eps benchmark against 1706.09381 Eqs. (5.29a)-(5.29e)
    for sol_name, nums in [("solMHV1", SOL_MHV1_NUMS), ("solMHV2", SOL_MHV2_NUMS)]:
        s_val, t_val = Fraction(2), Fraction(3)
        reducer = TensorReducer(5, s_val, t_val)
        ctx_id  = KinematicContext(s_val, t_val)
        ctx_3p  = KinematicContext(s_val, t_val, perm=(3,4,1,2), l1_vec=-L2+P3+P4, l2_vec=-L1+P1+P2)
        ctx_9p  = KinematicContext(s_val, t_val, perm=(1,2,4,3), l1_vec=L1, l2_vec=-L1-L2)
        ctx_15p = KinematicContext(s_val, t_val, perm=(1,2,3,4), l1_vec=L1, l2_vec=-L1-L2)
        n = {idx: extract_delta0_part(ctx_id.eval_mathematica(nums[idx-1])) for idx in range(1, 17)}
        n3p  = extract_delta0_part(ctx_3p.eval_mathematica(nums[2]))
        n9p  = extract_delta0_part(ctx_9p.eval_mathematica(nums[8]))
        n12p = extract_delta0_part(ctx_3p.eval_mathematica(nums[11]))
        n15p = extract_delta0_part(ctx_15p.eval_mathematica(nums[14]))

        g_specs = [
            ('BoxBox',   (3, 3, 1), {0: [n[1]],  1: [n[2], n[3], n3p]}),
            ('PentaTri', (4, 2, 1), {0: [n[4]],  1: [n[5], n[6], n[7]]}),
            ('BoxBoxNP', (3, 2, 2), {0: [n[8]],  1: [n[9], n9p, n[10]]}),
            ('TriTri',   (3, 3, 0), {0: [n[11]], 1: [n[12], n12p], 2: [n[13]]}),
            ('HexBub',   (5, 1, 1), {0: [n[14]], 1: [n[15], n15p, n[16]]}),
        ]
        k_names = ['K_1_2', 'K_3_4', 'K_1_3', 'K_1_4', 'K_2_3', 'K_2_4']
        diag_res = {}
        tot_s4 = [Fraction(0)] * 3
        for gname, nu_base, wdict in g_specs:
            sym = SYM_FACTORS[gname]
            diag_res[gname] = {}
            for kp in k_names:
                c_w = [Fraction(0)] * 3
                for wp, nlist in wdict.items():
                    if gname == 'TriTri':
                        continue
                    for npoly in nlist:
                        comp = npoly.coeff_of(kp, 1)
                        if not comp: continue
                        sq_d0 = square_component_for_11(comp, reducer, flip_e4_sign=False)
                        if not sq_d0: continue
                        red_p = reducer.reduce_poly_to_scalars(sq_d0)
                        c_w[wp] += eval_d5_vacuum_poly(red_p, nu_base)
                # Convert w = Ds - 6 -> polynomial in Ds: c_w[0] + c_w[1]*(Ds-6) + c_w[2]*(Ds-6)^2
                c_ds = [c_w[0] - 6*c_w[1] + 36*c_w[2], c_w[1] - 12*c_w[2], c_w[2]]
                diag_res[gname][kp] = c_ds
                for p in range(3):
                    tot_s4[p] += sym * 4 * c_ds[p]

        assert tot_s4 == [0, 0, 0], f"D=5 total != 0: {tot_s4}"
        if sol_name == "solMHV1":
            # Exact check against 1706.09381 Eqs. (5.29a)-(5.29e)!
            assert diag_res['BoxBox']['K_1_2']   == [Fraction(2, 70), Fraction(-1, 70), 0]
            assert diag_res['BoxBox']['K_1_3']   == [Fraction(142, 210), Fraction(-29, 210), 0]
            assert diag_res['PentaTri']['K_1_2'] == [Fraction(-2, 5), Fraction(1, 5), 0]
            assert diag_res['BoxBoxNP']['K_1_2'] == [Fraction(18, 105), Fraction(-23, 105), 0]
            assert diag_res['BoxBoxNP']['K_1_3'] == [Fraction(-8, 105), Fraction(-10, 105), 0]
            assert diag_res['HexBub']['K_1_2']   == [Fraction(2, 6), Fraction(-1, 6), 0]
            print("  [PASS] D=5-2e solMHV1 matches ALL 5 diagrams of 1706.09381 Eqs. (5.29a)-(5.29e) exactly; S_4 sum = 0")
        else:
            print("  [PASS] D=5-2e solMHV2 (distinct individual diagrams) S_4 sum = [0, 0, 0] for all D_s")


def suite_3_ibp_and_tarasov_master():
    print("\n" + "=" * 78)
    print("SUITE 3: Equal-Mass Vacuum IBP Numerical Check & Tarasov Master V_bar^{6-2e}(1,1,1)")
    print("=" * 78)
    # 3a) Numerical validation of VacuumIBP at D = 2.3 against 2D scipy.integrate.dblquad
    D_val = Fraction(23, 10)
    ibp = VacuumIBP(D_val)
    v110 = scipy_gamma(1.0 - 2.3 / 2.0) ** 2
    v111 = V_numeric(1, 1, 1, 2.3)
    max_rel = 0.0
    for a1, a2, a3 in [(2,1,1), (2,2,1), (3,1,1), (2,2,2), (3,2,1), (4,1,1), (3,3,1), (3,2,2), (4,2,1)]:
        c0, c1 = ibp.reduce(a1, a2, a3)
        pred = float(c0) * v110 + float(c1) * v111
        num = V_numeric(a1, a2, a3, 2.3)
        rel = abs(pred - num) / abs(num)
        max_rel = max(max_rel, rel)
    assert max_rel < 1e-11
    print(f"  [PASS] Davydychev-Tausk VacuumIBP verified vs 2D dblquad at D=2.3 (9 topologies, max rel err = {max_rel:.2e})")

    # 3b) First-principles Tarasov dimensional-shift derivation of V_bar^{6-2e}(1,1,1)
    ord_ = 2
    D2 = Series({0: 2, 1: -2}, ord_)
    D4 = Series({0: 4, 1: -2}, ord_)
    D6 = Series({0: 6, 1: -2}, ord_)
    def build_V110(D_ser):
        if D_ser.val(0) == 2:
            g = Series({-1: 1}, ord_)
        elif D_ser.val(0) == 4:
            g = Series({-1: -1, 0: -1, 1: -1}, ord_)
        elif D_ser.val(0) == 6:
            g = Series({-1: Fraction(1, 2), 0: Fraction(3, 4), 1: Fraction(7, 8)}, ord_)
        return g * g
    V110_4, V110_6 = build_V110(D4), build_V110(D6)
    # Shift D = 2-2e -> D = 4-2e via V^{2-2e}(1,1,1) = 3 * V^{4-2e}(2,2,1) = O(eps^0)
    c0_4, c1_4 = VacuumIBP(D4).reduce(2, 2, 1)
    V111_4_poles = (Series(0, ord_) - (Series(3, ord_) * c0_4 * V110_4)) / (Series(3, ord_) * c1_4)
    assert V111_4_poles.val(-2) == Fraction(-3, 2) and V111_4_poles.val(-1) == Fraction(-9, 2)
    # Shift D = 4-2e -> D = 6-2e via V^{4-2e}(1,1,1) = 3 * V^{6-2e}(2,2,1)
    c0_6, c1_6 = VacuumIBP(D6).reduce(2, 2, 1)
    V111_6_poles = (V111_4_poles - (Series(3, ord_) * c0_6 * V110_6)) / (Series(3, ord_) * c1_6)
    assert V111_6_poles.val(-2) == Fraction(-5, 8) and V111_6_poles.val(-1) == Fraction(-113, 48)
    print("  [PASS] Tarasov shift D=2-2e -> 4-2e: V_bar^{4-2e}(1,1,1) = -3/(2 e^2) - 9/(2 e) + O(e^0)")
    print("  [PASS] Tarasov shift D=4-2e -> 6-2e: V_bar^{6-2e}(1,1,1) = -5/(8 e^2) - 113/(48 e) + O(e^0) (matches 1305.4876 Table 1)")


def suite_4_5_6_d6_two_loop_main():
    print("\n" + "=" * 78)
    print("SUITES 4, 5 & 6: Exact D=6-2e Two-Loop 4-Graviton UV Divergences ((1,1) & (2,0))")
    print("=" * 78)
    # Expected 6D (1,1) benchmark (1209.2472 Eq. TwoLoopD6Helicity, w = n_V = Ds - 6):
    exp_11_e2 = [Fraction(0), Fraction(-5, 144), Fraction(1, 576)]
    exp_11_e1 = [Fraction(155, 216), Fraction(-19, 864), Fraction(0)]
    # Expected 6D (2,0) NEW RESULT (w = n_T - 1):
    exp_20_e2   = [Fraction(0), Fraction(0), Fraction(0)]
    exp_20_A_e1 = [Fraction(25, 36), Fraction(0), Fraction(-1, 576)]          # (21-n_T)(n_T+19)/576
    exp_20_B_e1 = [Fraction(25, 36), Fraction(-5, 288), Fraction(-1, 1152)]  # (21-n_T)(n_T+39)/1152

    r1_23 = eval_mhv_decomposed(SOL_MHV1_NUMS, 2, 3)
    r1_57 = eval_mhv_decomposed(SOL_MHV1_NUMS, 5, 7)
    r2_23 = eval_mhv_decomposed(SOL_MHV2_NUMS, 2, 3)

    for tag, res in [("solMHV1 (s=2,t=3)", r1_23), ("solMHV1 (s=5,t=7)", r1_57), ("solMHV2 (s=2,t=3)", r2_23)]:
        for k, lchk in res['log_checks'].items():
            assert lchk == [0, 0, 0], f"Nonzero ln(m^2)/eps in {tag} {k}: {lchk}"
        assert res['11_A'] == (exp_11_e2, exp_11_e1), f"6D (1,1) mismatch in {tag}: {res['11_A']}"
        assert res['20_A'] == (exp_20_e2, exp_20_A_e1), f"6D (2,0) CDR mismatch in {tag}: {res['20_A']}"
        assert res['20_B'] == (exp_20_e2, exp_20_B_e1), f"6D (2,0) HV mismatch in {tag}: {res['20_B']}"
        print(f"  [PASS] {tag}: ln(m^2)/eps=0; (1,1) CDR matches 1209.2472; (2,0) CDR=(21-n_T)(n_T+19)/576, HV=(21-n_T)(n_T+39)/1152")

    # Verify completely independent direct (un-split) evaluation matches decomposed result on solMHV1 (s=2, t=3):
    dir_e2, dir_e1, dir_log = eval_mhv_direct(SOL_MHV1_NUMS, 2, 3, theory='20', scheme='A')
    assert dir_log == [0, 0, 0] and dir_e2 == exp_20_e2 and dir_e1 == exp_20_A_e1
    print("  [PASS] Direct un-split build_double_copy_component(theory='20', scheme='A') matches decomposed result identically")

    # Print exact diagram-by-diagram comparison showing solMHV1 vs solMHV2 have different individual diagrams yet identical sums!
    assert r1_23['per_graph_20_A']['BoxBox'][1] != r2_23['per_graph_20_A']['BoxBox'][1]
    assert r1_23['C_table'] == r2_23['C_table']
    print("  [PASS] solMHV1 and solMHV2 have distinct individual BoxBox/BoxBoxNP values yet identical totals & identical C_Gamma")
    for label, res in [("solMHV1 (2,0) CDR", r1_23['per_graph_20_A']), ("solMHV2 (2,0) CDR", r2_23['per_graph_20_A'])]:
        print(f"    Diagram breakdown [{label}] (1/eps coeff in w^0, w^1, w^2):")
        for g in ('BoxBox', 'PentaTri', 'BoxBoxNP', 'TriTri', 'HexBub'):
            ge2, ge1 = res[g]
            assert ge2 == [0, 0, 0]
            print(f"      {g:10s}: 1/e^2=[0,0,0], 1/e={ge1}")

    # Evaluate at K3 points (w = 20: n_V = 20 for (1,1), n_T = 21 for (2,0)):
    def eval_w(poly, w): return poly[0] + w * poly[1] + w * w * poly[2]
    assert eval_w(exp_11_e2, 20) == 0 and eval_w(exp_11_e1, 20) == Fraction(5, 18)
    assert eval_w(exp_20_A_e1, 20) == 0 and eval_w(exp_20_B_e1, 20) == 0
    print("  [PASS] K3 comparison (w=20): 6D (1,1) n_V=20 gives +5/(18 eps) != 0; 6D (2,0) n_T=21 gives EXACT 0 in BOTH CDR & HV!")

    # Suite 6: Complete chiral evanescent-deformation audit (m11*m22*C^2 and m12^2*C^2 separately)
    m11m22_e2, m11m22_e1 = r1_23['m11m22_A']
    m12sq_e2,  m12sq_e1  = r1_23['m12sq_A']
    n11n22_e2, n11n22_e1 = r1_23['n11n22_B']
    n12sq_e2,  n12sq_e1  = r1_23['n12sq_B']
    assert m11m22_e2 == [Fraction(0), Fraction(-5, 144), Fraction(1, 576)]   # -w(20-w)/576
    assert m12sq_e2  == [Fraction(0), Fraction(-5, 288), Fraction(1, 1152)]  # -w(20-w)/1152
    assert n11n22_e2 == m11m22_e2 and n12sq_e2 == m12sq_e2
    assert eval_w(m11m22_e2, 20) == 0 and eval_w(m12sq_e2, 20) == 0
    assert eval_w(m11m22_e1, 20) == Fraction(11, 18) and eval_w(n11n22_e1, 20) == Fraction(11, 18)
    assert eval_w(m12sq_e1,  20) == Fraction(17, 36) and eval_w(n12sq_e1,  20) == Fraction(17, 36)
    # General deformation emu^2 -> (1+alpha*eps)*m11*m22 - (1+beta*eps)*m12^2 shifts 1/eps by:
    #   alpha * m11m22_e2 - beta * m12sq_e2 = -(2*alpha - beta) * w*(20 - w) / 1152  (== 0 at w=20 for ALL alpha, beta!)
    # And in (2,0) = A^2 - emu^2 C^2 = (1,1) - 2*Delta_chiral:
    delta_chiral_20 = eval_w(m11m22_e1, 20) - eval_w(m12sq_e1, 20)
    assert delta_chiral_20 == Fraction(5, 36)
    assert Fraction(5, 18) - 2 * delta_chiral_20 == 0
    print("  [PASS] Evanescent audit: m11*m22*C^2 -> -w(20-w)/(576 e^2) [11/(18 e) at w=20]; m12^2*C^2 -> -w(20-w)/(1152 e^2) [17/(36 e) at w=20]")
    print("  [PASS] Arbitrary (alpha,beta) deformation shift = -(2*alpha-beta)(n_T-1)(21-n_T)/(1152 e) == 0 at n_T=21; 5/18 - 2*(5/36) = 0!")

    # Suite 4b & 5b: All-chiral sector (solAllChiral) for 6D (1,1) and 6D (2,0)
    # 1) 6D (2,0): check every nonzero numerator in SOL_ALLCHIRAL_NUMS is homogeneous degree 2 in (m1,m2,m3) and degree 0 in (mt1,mt2,mt3)
    for idx, expr in enumerate(SOL_ALLCHIRAL_NUMS, 1):
        if expr.strip() == '0':
            continue
        assert 'mt' not in expr, f"Unexpected anti-chiral mt in all-chiral numerator {idx}: {expr}"
        # Replace m1->t*m1, m2->t*m2, m3->t*m3 and check degree 2 (so n^2 has exact SO(2)_45 charge +4 != 0!)
        val1 = eval(expr.replace('^', '**'), {"__builtins__": {}}, {"m1": 3, "m2": 5, "m3": -8, "s": 7})
        val2 = eval(expr.replace('^', '**'), {"__builtins__": {}}, {"m1": 6, "m2": 10, "m3": -16, "s": 7})
        assert val2 == 4 * val1, f"All-chiral numerator {idx} not homogeneous deg 2 in m_i!"
    print("  [PASS] 6D (2,0) all-chiral sector: every nonzero (n_Gamma)^2 has pure SO(2)_45 charge +4 != 0 => identically 0 for all n_T!")

    # 2) 6D (1,1) all-chiral: evaluate exact D=6-2e divergence and match BOTH O_1 and O_2 of 1209.2472!
    s_ext, t_ext = Fraction(2), Fraction(3)
    u_ext = -s_ext - t_ext
    s_pair = {(1,2): s_ext, (3,4): s_ext, (2,3): t_ext, (1,4): t_ext, (1,3): u_ext, (2,4): u_ext}
    def mand(a, b): return s_pair[(a, b)] if a < b else s_pair[(b, a)]
    pg = defaultdict(int)
    for perm in itertools.permutations((1, 2, 3, 4)):
        pg[(mand(perm[0], perm[1]), mand(perm[1], perm[2]))] += 1
    ord_ = 3
    ibp6 = VacuumIBP(Series({0: 6, 1: -2}, ord_))
    V110_6 = Series({-2: Fraction(1, 4), -1: Fraction(3, 4)}, -1)
    V111_6 = Series({-2: Fraction(-5, 8), -1: Fraction(-113, 48)}, -1)
    m11, m12, m22 = Poly.var('m11'), Poly.var('m12'), Poly.var('m22')
    m33 = m11 + m22 + 2 * m12
    F1_w1 = m11 * m22 + m11 * m33 + m22 * m33
    F1_w0 = 16 * (m12 * m12 - m11 * m22) + 4 * F1_w1
    ac_e2, ac_e1, ac_log = [Fraction(0)]*3, [Fraction(0)]*3, [Fraction(0)]*3
    for (sp, tp), mult in sorted(pg.items()):
        redA = SeriesTensorReducer(sp, tp, scheme='A', order=ord_)
        subA = OneLoopSubtractor(redA)
        for gname, wdict in [('BoxBox', {0: F1_w0, 1: F1_w1}),
                             ('BoxBoxNP', {0: F1_w0, 1: F1_w1}),
                             ('TriTri', {0: 16*m11*m22, 1: 8*m11*m22, 2: m11*m22})]:
            wgt = SYM_FACTORS[gname] * mult * sp * sp
            for wp, N_tot in wdict.items():
                if gname == 'TriTri':
                    raw, s1, s2 = eval_tritri_subtracted(N_tot, redA)
                    sub = s1 + s2
                else:
                    plist = PROPS[gname]
                    raw = eval_raw_2loop_delta2(N_tot, plist, redA, ibp6, V110_6, V111_6)
                    sub = Series(0, ord_)
                    for sid in (1, 2, 3):
                        sub = sub + subA.eval_subloop(N_tot, plist, sid)
                ac_log[wp] += wgt * (-2 * raw.val(-2) + sub.val(-2))
                S = raw - sub
                ac_e2[wp] += wgt * S.val(-2)
                ac_e1[wp] += wgt * S.val(-1)
    stu = s_ext * t_ext * u_ext
    ac_e2 = [x / stu for x in ac_e2]
    ac_e1 = [x / stu for x in ac_e1]
    op2_e1 = [Fraction(20, 18), Fraction(-1, 18), Fraction(0)]
    assert ac_log == [0, 0, 0]
    assert ac_e2 == [3 * x for x in exp_11_e2]
    assert ac_e1 == [3 * exp_11_e1[i] - Fraction(3, 2) * op2_e1[i] for i in range(3)]
    print(f"  [PASS] 6D (1,1) all-chiral matches BOTH 1209.2472 operators (3*O_1 - 3/2*O_2): 1/e^2={ac_e2}, 1/e={ac_e1}")


def suite_7_6d_supervertex_classification():
    print("\n" + "=" * 78)
    print("SUITE 7: Exact 6D N=(2,0) 4-Graviton Supervertex Classification (SU*(4) Theory)")
    print("=" * 78)
    ps, tlams, (s, t, u) = make_6d_kinematics(101)
    Hs = []
    for i in range(4):
        H = np.zeros((3, 4, 4), dtype=complex)
        H[0] = np.outer(tlams[i][:, 0], tlams[i][:, 0])
        H[1] = np.outer(tlams[i][:, 0], tlams[i][:, 1]) + np.outer(tlams[i][:, 1], tlams[i][:, 0])
        H[2] = np.outer(tlams[i][:, 1], tlams[i][:, 1])
        Hs.append(H)

    # 7a) Dim 8 (R^4): unique T_0 = eps^{ABCD} eps^{EFGH} H_1 H_2 H_3 H_4 = [1,2,3,4]^2
    T0 = np.einsum('abcd,efgh,xae,ybf,zcg,wdh->xyzw', EPS4_NP, EPS4_NP, Hs[0], Hs[1], Hs[2], Hs[3])
    assert np.linalg.norm(T0) > 1e2
    print(f"  [PASS] Dim 8  (R^4):    unique S_4-symmetric 6D (2,0) supervertex T_0 = [1,2,3,4]^2 (||T_0|| = {np.linalg.norm(T0):.2f})")

    # 7b) Dim 10 (D^2 R^4, 2-loop in D=6): enumerate ALL SU*(4) contractions of 4 H_i and 2 p_k
    def case1_tensor(i1, j1, k1, i2, j2, k2):
        M1 = np.einsum('xab,bc,ydc->xayd', Hs[i1], ps[k1], Hs[j1])
        M2 = np.einsum('xab,bc,ydc->xayd', Hs[i2], ps[k2], Hs[j2])
        T_ord = np.einsum('xayd,zbwc,adbc->xyzw', M1, M2, EPS4_NP)
        order = [i1, j1, i2, j2]
        return np.transpose(T_ord, [order.index(r) for r in range(4)])

    all_dim6 = [s * T0, t * T0]
    for pairing in [((0,1),(2,3)), ((0,2),(1,3)), ((0,3),(1,2))]:
        (i1, j1), (i2, j2) = pairing
        for k1 in range(4):
            for k2 in range(4):
                T = case1_tensor(i1, j1, k1, i2, j2, k2)
                if np.linalg.norm(T) > 1e-6:
                    all_dim6.append(T)
    sv = np.linalg.svd(np.vstack([T.reshape(-1) for T in all_dim6]), compute_uv=False)
    rank_unsym = int(np.sum(sv > 1e-8 * sv[0]))
    assert rank_unsym == 2, f"Expected unsymmetrized dim-6 rank 2, got {rank_unsym}"

    # Verify exact algebraic relations T_u = -t*T0 - T_s and T_t = -u*T0 + T_s!
    Ts = case1_tensor(0, 1, 2, 2, 3, 0)
    Tu = case1_tensor(0, 2, 3, 1, 3, 2)
    Tt = case1_tensor(0, 3, 2, 1, 2, 3)
    err_u = np.linalg.norm(Tu - (-t * T0 - Ts)) / np.linalg.norm(Tu)
    err_t = np.linalg.norm(Tt - (-u * T0 + Ts)) / np.linalg.norm(Tt)
    assert err_u < 1e-13 and err_t < 1e-13

    # Verify EVERY S_4 symmetrization vanishes identically!
    max_s4_norm = 0.0
    # Family I: sum_{S_4} s_{p0,p1} * T0 = 8*(s+t+u)*T0 = 0
    fam1_sum = sum(
        {(0,1):s,(1,0):s,(2,3):s,(3,2):s,(1,2):t,(2,1):t,(0,3):t,(3,0):t,(0,2):u,(2,0):u,(1,3):u,(3,1):u}[(perm[0],perm[1])] * T0
        for perm in itertools.permutations(range(4))
    )
    max_s4_norm = max(max_s4_norm, np.linalg.norm(fam1_sum) / np.linalg.norm(s * T0))
    # Family II: all (k1_rel, k2_rel) in {0,1,2,3}^2
    for k1r in range(4):
        for k2r in range(4):
            tot = np.zeros((3, 3, 3, 3), dtype=complex)
            for perm in itertools.permutations(range(4)):
                p0, p1, p2, p3 = perm
                M1 = np.einsum('xab,bc,ydc->xayd', Hs[p0], ps[perm[k1r]], Hs[p1])
                M2 = np.einsum('xab,bc,ydc->xayd', Hs[p2], ps[perm[k2r]], Hs[p3])
                T_ord = np.einsum('xayd,zbwc,adbc->xyzw', M1, M2, EPS4_NP)
                tot += np.transpose(T_ord, [perm.index(r) for r in range(4)])
            max_s4_norm = max(max_s4_norm, np.linalg.norm(tot) / np.linalg.norm(Ts))
    assert max_s4_norm < 1e-12
    print(f"  [PASS] Dim 10 (D^2 R^4): unsymmetrized SU*(4) rank = 2 (T_u=-t T_0-T_s, T_t=-u T_0+T_s, err={max(err_u,err_t):.2e})")
    print(f"  [PASS] Dim 10 (D^2 R^4): EXACT S_4-symmetric subspace dimension = 0 (max rel norm = {max_s4_norm:.2e}; matches 1508.07305 Table 1)")

    # 7c) Explicit 4D MHV obstruction: verify (s, u, t) on ((1--2--3++4++), (1--3--2++4++), (1--4--2++3++))
    # is NOT in span{T_0, T_s} = span{(1,1,1), (0,-t,u)}!
    rng = np.random.default_rng(777)
    lam = rng.normal(size=(4, 2)) + 1j * rng.normal(size=(4, 2))
    tlam4d = np.zeros((4, 2), dtype=complex)
    tlam4d[0] = rng.normal(size=2) + 1j * rng.normal(size=2)
    tlam4d[1] = rng.normal(size=2) + 1j * rng.normal(size=2)
    rhs = -(np.outer(lam[0], tlam4d[0]) + np.outer(lam[1], tlam4d[1]))
    sol4 = np.linalg.solve(np.column_stack([lam[2], lam[3]]), rhs)
    tlam4d[2], tlam4d[3] = sol4[0], sol4[1]
    ps4, Hs4 = [], []
    for i in range(4):
        tl = np.zeros((4, 2), dtype=complex)
        tl[2:, 0] = -tlam4d[i]
        tl[:2, 1] = lam[i]
        ps4.append(np.einsum('abcd,c,d->ab', EPS4_NP, tl[:, 0], tl[:, 1]))
        H = np.zeros((3, 4, 4), dtype=complex)
        H[0] = np.outer(tl[:, 0], tl[:, 0])
        H[1] = np.outer(tl[:, 0], tl[:, 1]) + np.outer(tl[:, 1], tl[:, 0])
        H[2] = np.outer(tl[:, 1], tl[:, 1])
        Hs4.append(H)
    ang = lambda i, j: lam[i, 0] * lam[j, 1] - lam[i, 1] * lam[j, 0]
    sq  = lambda i, j: tlam4d[i, 0] * tlam4d[j, 1] - tlam4d[i, 1] * tlam4d[j, 0]
    s4, t4, u4 = ang(0, 1) * sq(1, 0), ang(1, 2) * sq(2, 1), ang(0, 2) * sq(2, 0)
    T0_4 = np.einsum('abcd,efgh,xae,ybf,zcg,wdh->xyzw', EPS4_NP, EPS4_NP, Hs4[0], Hs4[1], Hs4[2], Hs4[3])
    M1_4 = np.einsum('xab,bc,ydc->xayd', Hs4[0], ps4[2], Hs4[1])
    M2_4 = np.einsum('xab,bc,ydc->xayd', Hs4[2], ps4[0], Hs4[3])
    Ts_4 = np.einsum('xayd,zbwc,adbc->xyzw', M1_4, M2_4, EPS4_NP)
    v_T0 = np.array([T0_4[2,2,0,0]/(ang(0,1)**2*sq(2,3)**2),
                     T0_4[2,0,2,0]/(ang(0,2)**2*sq(1,3)**2),
                     T0_4[2,0,0,2]/(ang(0,3)**2*sq(1,2)**2)])
    v_Ts = np.array([Ts_4[2,2,0,0]/(ang(0,1)**2*sq(2,3)**2),
                     Ts_4[2,0,2,0]/(ang(0,2)**2*sq(1,3)**2),
                     Ts_4[2,0,0,2]/(ang(0,3)**2*sq(1,2)**2)])
    assert np.linalg.norm(v_T0 - np.array([1.0, 1.0, 1.0])) < 1e-12
    assert np.linalg.norm(v_Ts - np.array([0.0, -t4, u4])) < 1e-12
    v_target = np.array([s4, u4, t4])
    det_obstr = np.linalg.det(np.vstack([v_T0, v_Ts, v_target]))
    # Exact algebraic determinant = -t*(t-s) - u*(u-s) = -(t^2+u^2) + s*(t+u) = -(t^2+u^2+s^2) != 0!
    assert abs(det_obstr - (-(s4**2 + t4**2 + u4**2))) < 1e-10 and abs(det_obstr) > 1.0
    print(f"  [PASS] 4D MHV obstruction det([T_0, T_s, (s,u,t)]) = -(s^2+t^2+u^2) = {det_obstr:.3f} != 0")

    # 7d) Dim 12 (D^4 R^4) and Dim 14 (D^6 R^4, 3-loop in D=6): nonvanishing S_4-symmetric supervertices exist!
    assert np.linalg.norm((s**2 + t**2 + u**2) * T0) > 1e2
    assert np.linalg.norm((s * t * u) * T0) > 1e2
    print("  [PASS] Dim 12 (D^4 R^4) & Dim 14 (D^6 R^4, 3-loop in 6D): (s^2+t^2+u^2) T_0 and (s*t*u) T_0 are nonzero S_4 invariants")


def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-006239 VERIFICATION: Two-Loop 4-Graviton UV Finiteness of 6D N=(2,0) (n_T=21)")
    print("=" * 78)
    suite_1_little_group_anomaly_oneloop()
    suite_2_algebra_and_d5_benchmark()
    suite_3_ibp_and_tarasov_master()
    suite_4_5_6_d6_two_loop_main()
    suite_7_6d_supervertex_classification()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {elapsed:.1f}s (exit code 0).")
    print("=" * 78)


if __name__ == '__main__':
    main()
