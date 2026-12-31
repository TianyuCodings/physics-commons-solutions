#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons submission PC-001015 (PC-1015):
  "Nonperturbative ultraviolet fixed point in the SU(5), 28-flavor gauge-Yukawa model"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
Self-contained: embeds the verbatim official arXiv:2312.12128 ancillary file
  anc/RG_functions_beyond_VL.m (verified by SHA-256 and cross-checked against
  arXiv:2307.08747 App. B), the 144 interior complex Kantorovich root witnesses,
  and the 44 Yukawa-scalar (alpha_g = 0) boundary Kantorovich root witnesses.

Verifies and reproduces EVERY theorem, identity, and number in SOLUTION.md & CHANGES.md:
  [Theorem 1] Global Newton-Kantorovich & Bezout exclusion in MS-bar 433 at (5,28):
              144/144 interior roots + full boundary systems:
              (a) alpha_g = 0 Yukawa-scalar system (origin mult 4 + 44/44 Kantorovich = 48/48 Bezout),
              (b) alpha_y = 0 decoupled pure-scalar (u,v) system (origin mult 4 + 12/12 Kantorovich
                  = 16/16 Bezout + degree-10 Sylvester resultant Sturm check) & 4-loop pure QCD.
  [Theorem 2] Codimension-2 cusp bifurcation in continuous Nc (Nc^cusp = 5.50979637)
              between SU(5) and SU(6), triple-fold S-curve at SU(5) & SU(4) (Folds 2 and 3
              beyond accepted submission #11330), and cross-check of #11330's colliding
              UV/IR pair at SU(5), eps = 0.07219.
  [Theorem 3] Quantitative multi-coupling scheme-dependence theorem (pure gauge c_g1, c_g2
              and coupled 1-loop Martin-Vaughn MS-bar -> DR-bar matching (c_g1, c_yg) per
              hep-ph/9308222 Eqs. (2.4),(2.8),(2.11)), exact 433 conformal invariance,
              stability diagnostics at restored points, and critical thresholds.
  [Theorem 4] Exact finite-(Nc, Nf) two-loop effective potential alpha_w^(0,1,2) from Martin (2002):
              direct Nf=3,4 tensor contraction check, exact Veneziano match to Steudtner (2402.16950
              Eqs. (3.23)-(3.25)), exact finite-(Nc, Nf) 1-loop & 2-loop Callan-Symanzik invariance,
              correction of #11330 Theorem 3's m_S^2=m_R^2 claim, finite-Nc=5 O(eps^3) conformal
              expansion, and multi-direction rank-k (k=1..28) 1-loop stability theorem.
  [Theorem 5] Unfitted 14-digit finite-Nc=5 conformal spectrum (including dim-3 operators g3, g4,
              EOM identities, unitarity bounds), natural tilde_eps = eps/(1 - 110/(19 Nc^2)) analysis,
              Borel-Pade [1/1] resummation with Cauchy PV + Borel ambiguity, and proof of the
              erratum in 2307.08747 Eq. (29) / 2312.12128 Eq. (40).
  [Theorem 6] Exact finite-Nc 3-loop O(eps^3) a-theorem Delta a (verified to 1e-17 against
              1712.05388 Eq. (63) and to 1e-14 by 3-2-1 Osborn curl integrability), 4-loop O(eps^4)
              structure & pure-QCD B_gg0 = -647/4 - 66 zeta_3 from 1703.01239 Eq. (60), exact
              finite-(Nc, Nf) 2-loop c-anomaly (1603.07307 Eq. (6.4)) & Hofman-Maldacena bounds,
              and proof of the erratum in 1712.05388 Eqs. (61)-(62).

Exit status: 0 if and only if ALL assertions pass.
"""

import ast
import base64
import hashlib
import math
import os
import re
import sys
import time
import zlib
from fractions import Fraction

for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import expi, spence, zeta

T_START = time.time()
ZETA3 = float(zeta(3))

# EMBEDDED OFFICIAL DATA (arXiv:2312.12128 anc/RG_functions_beyond_VL.m)
# ==============================================================================
RG_FILE_SHA256 = "9f5d4166e10c9ba42344e3c7b103145de178a9488c871706d11a3aba054a6364"
RG_FILE_B64 = """\
eNrtXUtvHbeSXtu/4iyTowin+Ww2gtkNkF1mgLsaXFwDiiIpxtiWr+w+E/ki/32aZJGsVx85nllGKzXJZvNZ9X1VRZ7vjofX
r347XB/efvj17e3N57tPh3ePjx8Pj0+/3j29fvX61d3Hw78dfv7p9PPtVsiYk339+lX5/8P6/pe7p8Pj/eH28d3j06fDVvjn
n0jGw92Hu6ebz28fP3w6fHd/9/Q+//d9rvXm3cNW7c3D8efbH/PTc356bk9rflqPP/9Uns756bw9vbE/5nc//fPpc33jb9t/
fz/k///x49asm1znwxt7+s7Ew3++fWO3T93kcs8sLde/kpT8jTNKef3q6XZLMlu339jt4b4/bIW2QThcHe4+fv8mD8bvbx+2
Tj/crA931/dvf3/74eHw8ebp5v3d520Aj1tV3x2Px8Mvd59vru/XD7d1NLakklPf20Zw/fguv7l+PHx+PPgyB1uprUx+8e/b
cP1ja8F3h9evD/Xv6vDb4bgl+JM73n08bgXe2MP3OHt7zgXyrNmtxbXIMQ/W1cGG8ujKlNZ/j095Uq3NtbVaDgfyUhzfym/a
/gDvbs9v8Hdoc1xpTpzCKLE18frgbJxPCSqqX3LR4RTUnu1DV4d5MqdYsj30Dp5qO7b58f35TZ4qY73b0kY1bcR6I+wyn1B/
oBmOpR3L50c1wY0R8VtOCCeTegK0ZtTR2xMcaQsetNqa2hhI780RiVt9o57Sc3uy8yiU27SNxoJSahdyq0sV/auoHjptvq+i
KaR562BEr7mtSPLzyeAeuDYN06i0Z5/r52oz0Gvn+rKajpfjVuK+1h/jNty+F1z76IXAE/m8+URKnMeXt5U3svrKR+1Z8VCN
9+Zk09zGxkFTton2PrDU2vhRh7HLNoDQIl8+uC0AP83LyfqRWF/LG8NElIp3Rum88bMzp7k2OOQeTdNWf0uA8V2ica36wCvJ
4qHtv/xC2ez5y/b4xcl5zkP2xTGZMYYAstkIbG2Y0tIyWreLKBgVWZI/XjuJDJj3qaUHMt1uiT0D1mZcPE6quy7kz8cjEQ4O
bYxtmmckbvEg2Aknn/FUm2TCyerCZyxaQyog69Y4O/LwMI8Fav0ciKSqYi94lsg3gkvzUhZHl1B1InyY/cLTYbqzJBU6gkyE
sW5bhSdn++fzfMxmjoEkUvF1lYXwtvC2GcYl6oKEj5IlGctUiaVHhVAdO7oAx5jSdLSxqzBYIirUxiYsnqe2XZVqBhN7dGzS
lIpAxkvVhsnTRC7Zgw9RlCgVLikyvVukcl2obMHwwYmBvrqO8SHKXF902+tLmRasksrbSUvns50mszUyYt1UB9iY5KnOGouP
aXFWom5jE5a0CTc3aijLzy9hpNJRAbEYt2WG1WcfY2ikkH5U+VpSyomx1KTg1n/WH77a/FEkw3JLNEeopSoUY1sIaL0Zm9oA
U7noU0LyVxYBUTVx+OCaBOupZMn0obAIeIwB4kkwNJsGNAn1qhfrCyWairfeOL5QbJzaZHP5EKpkHNlYL5g6Wp70bSMI3/9Y
0Pp/rf998z83HK47Cdefd+C6cV3iFzUOW6n/X7sOcvd5H9K7FIqGrpvd412dEtZA9yUbj0BHWvfw5kgo7fKeKCb8iJHCfZEA
FEG1GoeMQE+QveSu0rVav7O0MWiK03HWYubxyGGUw2W7KOgAHpYoKHc0Ott4bWmkPaPvoIhWPJhNOfFCDxSmDpjDEEPZKSwN
MwWOL8v6kzzKzH6DcLHOfKFBsS5XQPh+rAIH+8lNdB20zPsCIHDxe1iG4YSgeRuAZQoEo9ECdS5LomuzXuARTqliJLJl2XPz
kg429ZHPz3EajzCyMZQkOuyuLbMJL82+E7xMrivFC4mF9smmZftKx5ulD9HayRtGV3mkSC4suLEpzuMLLrJUvNdgoeUCrmPl
8VhriGgLlSFzTtlrffRG2YayylZ/4PsDUuXSsWOhWHhxbB2e1AsSYUw3l/YWkL2N5M+DerKdlhe3wWQWOJk1lK3a1tHos8lA
YSxlJWz7ylhO+iNNAcW+nLxWTUWoGUBW5fncjQEbRCQooqyhedlDsSAJk2Fv9RY4Cisos2SZHUyHJePwJhiz8LCpP0F3J6J4
j0xcANlgkiGJZLaGr4qUQjK1DNJEUmpVFWP0vSpEa/kcKYK2c28f3palcVTO022ZqbrFwr1oVpEoYOzIFWpFpINshqwdrePH
m2TzaOml4XyqtA2Ulkzpmd1rE+Y71HLorzCL98Y2Wion0ddfapSFbSXreGKtrbObvAqJya9Ix8F9LLKvyOTGulUuxnpgPWeB
VRewRGkh2ZiP6dTluRraOmVaB+AYNIbrqUIYRy6mZfNR2ASveuqumMh2UUJfWn+0ZDG+p46jc28G4v3bBnPf3V1/frq5vTv8
c715+vz29ivw7wr49xUHwM3iXDvVsWWDIHUvA9Bi1rZhct4DxpuWQDuX78iiDtE2SwI+IHU8gEJ/vSOS88ANpmltMru5dLBI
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
qg==
"""

# 144 Kantorovich root witnesses in C^4 for reduced MS-bar 433 at (Nc=5, Nf=28)
# (independently certified below by rigorous Newton-Kantorovich ball theorem!)
BEZOUT144_B64 = """\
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
"""

# ==============================================================================
# PART 0: EXACT RATIONAL POLYNOMIAL PARSER FOR ALL 22 FINITE-N RG FUNCTIONS
# ==============================================================================
VAR_NAMES = ("alg", "aly", "alu", "alv", "ep", "rc", "rf", "h", "xig", "z3")
VAR_IDX = {v: i for i, v in enumerate(VAR_NAMES)}
ZERO_KEY = (0,) * len(VAR_NAMES)
IH = VAR_IDX["h"]


def poly_add(p, q, sign=1):
    res = dict(p)
    for k, v in q.items():
        nv = res.get(k, Fraction(0)) + sign * v
        if nv == 0:
            res.pop(k, None)
        else:
            res[k] = nv
    return res


def poly_mul(p, q):
    res = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(a + b for a, b in zip(k1, k2))
            nv = res.get(k, Fraction(0)) + v1 * v2
            if nv == 0:
                res.pop(k, None)
            else:
                res[k] = nv
    return res


def poly_pow(p, n):
    res = {ZERO_KEY: Fraction(1)}
    base = p
    while n > 0:
        if n & 1:
            res = poly_mul(res, base)
        base = poly_mul(base, base)
        n >>= 1
    return res


def parse_expr_to_poly(expr_str):
    s = expr_str.replace("^", "**").replace("\n", " ").replace("\r", " ")
    tree = ast.parse(s, mode="eval").body

    def _eval(node):
        if isinstance(node, ast.Constant):
            return {ZERO_KEY: Fraction(node.value)}
        if isinstance(node, ast.Name):
            k = [0] * len(VAR_NAMES)
            k[VAR_IDX[node.id]] = 1
            return {tuple(k): Fraction(1)}
        if isinstance(node, ast.UnaryOp):
            val = _eval(node.operand)
            return val if isinstance(node.op, ast.UAdd) else {k: -v for k, v in val.items()}
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Add):
                return poly_add(_eval(node.left), _eval(node.right), +1)
            if isinstance(node.op, ast.Sub):
                return poly_add(_eval(node.left), _eval(node.right), -1)
            if isinstance(node.op, ast.Mult):
                return poly_mul(_eval(node.left), _eval(node.right))
            if isinstance(node.op, ast.Div):
                num = _eval(node.left)
                den = _eval(node.right)
                assert len(den) == 1 and ZERO_KEY in den
                d = den[ZERO_KEY]
                return {k: v / d for k, v in num.items()}
            if isinstance(node.op, ast.Pow):
                base = _eval(node.left)
                ep = _eval(node.right)
                assert len(ep) == 1 and ZERO_KEY in ep
                return poly_pow(base, int(ep[ZERO_KEY]))
        raise ValueError(f"Unsupported AST: {ast.dump(node)}")

    return _eval(tree)


def poly_divide_var(p, var_name, power=1):
    idx = VAR_IDX[var_name]
    res = {}
    for k, v in p.items():
        assert k[idx] >= power
        nk = list(k)
        nk[idx] -= power
        res[tuple(nk)] = v
    return res


def poly_diff(p, var_name):
    idx = VAR_IDX[var_name]
    res = {}
    for k, v in p.items():
        if k[idx] > 0:
            nk = list(k)
            nk[idx] -= 1
            res[tuple(nk)] = v * k[idx]
    return res


def poly_filter_loops(p, max_loop):
    return {k: v for k, v in p.items() if k[IH] <= max_loop}


def poly_to_fast_arrays(p):
    n = len(p)
    exps = np.zeros((n, 9), dtype=np.int32)
    coeffs = np.zeros(n, dtype=np.float64)
    for i, (k, v) in enumerate(p.items()):
        exps[i, :] = k[:9]
        coeffs[i] = float(v) * (ZETA3 ** k[9])
    return exps, coeffs


def eval_fast(arr, alg, aly, alu, alv, ep, rc, rf, h=1.0, xig=0.0):
    exps, coeffs = arr
    if len(coeffs) == 0:
        return 0.0
    vals = np.array([alg, aly, alu, alv, ep, rc, rf, h, xig], dtype=np.float64)
    return float(np.dot(coeffs, np.prod(vals ** exps, axis=1)))


class ExactRGSystem:
    def __init__(self):
        raw = zlib.decompress(base64.b64decode(RG_FILE_B64))
        assert hashlib.sha256(raw).hexdigest() == RG_FILE_SHA256, "RG payload SHA-256 mismatch!"
        txt = re.sub(r"\(\*.*?\*\)", "", raw.decode("utf-8"), flags=re.S)
        keys = [
            "beta[alg]", "beta[aly]", "beta[alu]", "beta[alv]",
            "anom[gluon]", "anom[ghost]", "anom[scalar]", "anom[fermion]", "anom[mm]",
            "gamma11", "gamma12", "gamma13", "gamma14",
            "gamma21", "gamma22", "gamma23", "gamma24",
            "gamma31", "gamma32", "gamma33", "gamma34", "gamma44",
        ]
        self.polys = {}
        self.sqrtaly_pow = {}
        for k in keys:
            m = re.search(r"(?:^|\n)\s*" + re.escape(k) + r"\s*=\s*(.*?);", txt, flags=re.S)
            assert m, f"Missing {k}"
            s = m.group(1).strip()
            p_sqrt = 0
            if "sqrtaly" in s:
                if re.search(r"sqrtaly\^3", s):
                    s = re.sub(r"sqrtaly\^3", "1", s)
                    p_sqrt = 3
                else:
                    s = re.sub(r"sqrtaly", "1", s)
                    p_sqrt = 1
                assert "sqrtaly" not in s
            self.sqrtaly_pow[k] = p_sqrt
            self.polys[k] = parse_expr_to_poly(s)

        self.beta_keys = ["beta[alg]", "beta[aly]", "beta[alu]", "beta[alv]"]
        self.red_polys = [
            poly_divide_var(self.polys["beta[alg]"], "alg", 2),
            poly_divide_var(self.polys["beta[aly]"], "aly", 1),
            self.polys["beta[alu]"],
            self.polys["beta[alv]"],
        ]
        # Cross-check exact 4-loop pure-gauge finite-N coefficients against arXiv:2307.08747 App. B
        bg4_check = {
            (3, 0, 0, 0, 0, 0, 0, 4, 0, 0): Fraction(-14731, 72),
            (3, 0, 0, 0, 0, 0, 0, 4, 0, 1): Fraction(-550, 1),
            (3, 0, 0, 0, 0, 1, 0, 4, 0, 0): Fraction(30047, 72),
            (3, 0, 0, 0, 0, 1, 0, 4, 0, 1): Fraction(396, 1),
            (3, 0, 0, 0, 1, 1, 0, 4, 0, 0): Fraction(71765, 324),
            (3, 0, 0, 0, 1, 1, 0, 4, 0, 1): Fraction(2504, 9),
            (3, 0, 0, 0, 2, 2, 0, 4, 0, 0): Fraction(623, 27),
            (3, 0, 0, 0, 2, 2, 0, 4, 0, 1): Fraction(-488, 9),
            (3, 0, 0, 0, 3, 1, 0, 4, 0, 0): Fraction(154, 243),
        }
        for k, exp_v in bg4_check.items():
            assert self.red_polys[0].get(k) == exp_v, f"2307 App. B mismatch at {k}"

        self._cache = {}
        self._get_compiled((4, 3, 3, 3))

    def _get_compiled(self, loops):
        if loops in self._cache:
            return self._cache[loops]
        b_p = [poly_filter_loops(self.polys[k], L) for k, L in zip(self.beta_keys, loops)]
        r_p = [poly_filter_loops(p, L) for p, L in zip(self.red_polys, loops)]
        b_arr = [poly_to_fast_arrays(p) for p in b_p]
        r_arr = [poly_to_fast_arrays(p) for p in r_p]
        cvars = ("alg", "aly", "alu", "alv")
        Jb_arr = [[poly_to_fast_arrays(poly_diff(p, v)) for v in cvars] for p in b_p]
        Jr_arr = [[poly_to_fast_arrays(poly_diff(p, v)) for v in cvars] for p in r_p]
        Hr_arr = [[[poly_to_fast_arrays(poly_diff(poly_diff(p, v1), v2)) for v2 in cvars] for v1 in cvars] for p in r_p]
        dr_dep = [poly_to_fast_arrays(poly_diff(p, "ep")) for p in r_p]
        dr_drf = [poly_to_fast_arrays(poly_diff(p, "rf")) for p in r_p]
        self._cache[loops] = (b_arr, r_arr, Jb_arr, Jr_arr, dr_dep, dr_drf, Hr_arr)
        return self._cache[loops]

    @staticmethod
    def rc_rf(Nc, ep):
        if Nc is None or math.isinf(Nc):
            return 0.0, 0.0
        return 1.0 / (Nc * Nc), 1.0 / ((Nc * (5.5 + ep)) ** 2)

    def red_betas(self, a, ep, Nc, loops=(4, 3, 3, 3)):
        r_arr = self._get_compiled(loops)[1]
        rc, rf = self.rc_rf(Nc, ep)
        return np.array([eval_fast(arr, a[0], a[1], a[2], a[3], ep, rc, rf) for arr in r_arr])

    def jacobian(self, a, ep, Nc, loops=(4, 3, 3, 3)):
        Jb_arr = self._get_compiled(loops)[2]
        rc, rf = self.rc_rf(Nc, ep)
        return np.array([[eval_fast(Jb_arr[i][j], a[0], a[1], a[2], a[3], ep, rc, rf) for j in range(4)] for i in range(4)])

    def red_jacobian(self, a, ep, Nc, loops=(4, 3, 3, 3)):
        Jr_arr = self._get_compiled(loops)[3]
        rc, rf = self.rc_rf(Nc, ep)
        return np.array([[eval_fast(Jr_arr[i][j], a[0], a[1], a[2], a[3], ep, rc, rf) for j in range(4)] for i in range(4)])

    def red_hessian_vv(self, a, ep, Nc, v, loops=(4, 3, 3, 3)):
        Hr_arr = self._get_compiled(loops)[6]
        rc, rf = self.rc_rf(Nc, ep)
        out = np.zeros(4)
        for i in range(4):
            s = 0.0
            for j in range(4):
                for m in range(4):
                    s += eval_fast(Hr_arr[i][j][m], a[0], a[1], a[2], a[3], ep, rc, rf) * v[j] * v[m]
            out[i] = s
        return out

    def red_d_dep(self, a, ep, Nc, loops=(4, 3, 3, 3)):
        _, _, _, _, dr_dep, dr_drf, _ = self._get_compiled(loops)
        rc, rf = self.rc_rf(Nc, ep)
        drf = 0.0 if rf == 0.0 else -2.0 * rf / (5.5 + ep)
        return np.array([
            eval_fast(dr_dep[i], a[0], a[1], a[2], a[3], ep, rc, rf)
            + drf * eval_fast(dr_drf[i], a[0], a[1], a[2], a[3], ep, rc, rf)
            for i in range(4)
        ])


rg = ExactRGSystem()
print("=" * 78)
print("PC-001015 STANDALONE VERIFICATION SUITE")
print("  Parsed 22 exact finite-N RG polynomials (SHA-256 & 2307 App. B verified)")
print("=" * 78)


# Helper: exact perturbative conformal series solver at fixed Nc (including exact rf(ep))
def solve_conformal_series(Nc, max_order=4):
    N = max_order + 2

    def s_mul(a, b):
        out = np.zeros(N + 1)
        for i in range(N + 1):
            if a[i] != 0.0:
                out[i:] += a[i] * b[:N + 1 - i]
        return out

    def s_pow(a, p):
        res = np.zeros(N + 1)
        res[0] = 1.0
        base = a.copy()
        while p > 0:
            if p & 1:
                res = s_mul(res, base)
            base = s_mul(base, base)
            p >>= 1
        return res

    ep_s = np.zeros(N + 1)
    ep_s[1] = 1.0
    if Nc is None or np.isinf(Nc):
        rc_s = np.zeros(N + 1)
        rf_s = np.zeros(N + 1)
    else:
        rc_s = np.zeros(N + 1)
        rc_s[0] = 1.0 / (Nc * Nc)
        rf_s = np.zeros(N + 1)
        rf0 = 4.0 / (121.0 * Nc * Nc)
        for k in range(N + 1):
            rf_s[k] = rf0 * ((-2.0 / 11.0) ** k) * (k + 1)

    def eval_ps(poly, a_s):
        vs = [a_s[0], a_s[1], a_s[2], a_s[3], ep_s, rc_s, rf_s]
        max_e = [0] * 7
        for k in poly:
            for j in range(7):
                if k[j] > max_e[j]:
                    max_e[j] = k[j]
        pows = [[s_pow(vs[j], e) for e in range(max_e[j] + 1)] for j in range(7)]
        tot = np.zeros(N + 1)
        for k, v in poly.items():
            if k[8] != 0:
                continue
            c = float(v) * (ZETA3 ** k[9])
            term = np.zeros(N + 1)
            term[0] = c
            for j in range(7):
                if k[j] > 0:
                    term = s_mul(term, pows[j][k[j]])
            tot += term
        return tot

    red_p = rg.red_polys

    def f1(c1):
        a_s = [np.zeros(N + 1) for _ in range(4)]
        for i in range(4):
            a_s[i][1] = c1[i]
        r = [eval_ps(red_p[i], a_s) for i in range(4)]
        return np.array([r[0][1], r[1][1], r[2][2], r[3][2]])

    c1 = np.array([0.45614, 0.21053, 0.1998, -0.1373])
    for _ in range(25):
        F = f1(c1)
        if np.linalg.norm(F) < 1e-15:
            break
        J = np.zeros((4, 4))
        h = 1e-7
        for j in range(4):
            cp = c1.copy(); cp[j] += h
            cm = c1.copy(); cm[j] -= h
            J[:, j] = (f1(cp) - f1(cm)) / (2 * h)
        c1 -= np.linalg.solve(J, F)
    assert np.linalg.norm(f1(c1)) < 1e-13

    a_s = [np.zeros(N + 1) for _ in range(4)]
    for i in range(4):
        a_s[i][1] = c1[i]
    J1 = np.zeros((4, 4))
    r_base = [eval_ps(red_p[i], a_s) for i in range(4)]
    for j in range(4):
        da_s = [s.copy() for s in a_s]
        da_s[j][2] = 1.0
        r_plus = [eval_ps(red_p[i], da_s) for i in range(4)]
        J1[:, j] = [
            r_plus[0][2] - r_base[0][2],
            r_plus[1][2] - r_base[1][2],
            r_plus[2][3] - r_base[2][3],
            r_plus[3][3] - r_base[3][3],
        ]

    for n in range(2, max_order + 1):
        r = [eval_ps(red_p[i], a_s) for i in range(4)]
        rhs = np.array([r[0][n], r[1][n], r[2][n + 1], r[3][n + 1]])
        cn = -np.linalg.solve(J1, rhs)
        for i in range(4):
            a_s[i][n] = cn[i]

    r = [eval_ps(red_p[i], a_s) for i in range(4)]
    max_res = max(max(abs(r[0][n]), abs(r[1][n]), abs(r[2][n + 1]), abs(r[3][n + 1])) for n in range(1, max_order + 1))
    assert max_res < 1e-11
    gH_s = eval_ps(rg.polys["anom[scalar]"], a_s)
    return a_s, gH_s



# 44 Kantorovich nonzero root witnesses in C^3 for the alpha_g = 0 boundary system
# (beta_y/alpha_y, beta_u, beta_v)|_(alpha_g=0) = 0 at (Nc=5, Nf=28)
# (origin has exact intersection multiplicity 4; 4 + 44 = 48 = 3*4*4 Bezout bound!)
BEZOUT44_AG0_B64 = """\
eNpd0ldU0wcUgHH2RgRcFFSqsQx3qaMVvWGc47FSjzJLKyPKtJpQsUojCgKCcmyQUAXUhgAKKCCgCRpB7x+UlgCSsGxFRSWU
RkRBiNa4Ul9733/ne/r8B/g+k+tLkfnR6kXPLCmu6gVHv5hW8L8U2XfdvghV9r+UvRWV4O6HVuHL8gvB//8eiAfiMaR542/L
PUtQyDKsth2R4KyyJaV35K0QX/fh9CWOGO0YYShPX4XaGrlzgFEfEA/EA/GY6WVq0WxbhLvOCvYoKpux5eyUgqhBhOv6Bn21
EdH4pN2yPGDLB3ASrjJI3K+jHogH4kHv4vED7hnpOOOhNtNLK0S7UeX3X4zKMW+5y0L+17dwjdCCs2HOMLxp13M3ElmwiQfi
gXgmIMlh79+ab+Fft7Z4dWEuHtBOTzJTdoONlYsra6IFqp81bDDxncTpLxN/nutmQj0Qj8Sz7ZSR5Q+Kw0DMeRLt+liB9gmt
Jqu16Sgaz+rz9jgO/XcDv7o+MYedPP/1O6aqB4gH4pF41IllR9PjIiDy6WNVw/tSjLXeMofdG4C2udLtcUwUOPC4xizWNbhR
Wmus3mzHJh6IR+KZsKwqSw/xEQjkhAp6eWl4LNeyyeFYPVxL221/YHU7xD9yNtQcewEKhaQi6sJdIB6IR+LxcIypwxq/HFi8
8PyU6slGFPDh5dUQhE1bC4Prm+rxebKpJv2VCg9ZVhnNfaPPJh6IB+KZJX8+97opOg7nzUuCHs2rxnsGlvPDpnVBDVfSFbG2
GRWHglmtFeM4leXboQwzYhMPxAPxjCJz18Fi11zgQGCO60whSpw9zbCqCYJYE/qeGiXIRD57g9X92HUu0rIo5B8kHohH4mHx
YVMrdfRpqLVYyY6uTMItN54ay46egIzxed6NsZ04c8R+Rm/sBJ7JqcytiX6PxAPxQDzAgrZ4v7FzEL9DNHRh22U0X6ZbanOx
EcykglP3n3Zg+x6P1W9P9OB39RWaH4YHqQfigXhMabpyMyW1DORpsvc6we/I9/yj09vvAvzkIf5mZ0w+NnM2ivtT5Rjg/sJ2
xOEeEA/EA/GYrds/Yl1QBpukMoH/x76m+fPtyS3lsClqvjxvUIB9qiJ1o0E3NAbl9LtM6KgH4oF4+LKgqcupoALUHdJwwzEJ
rhTntOhiL8OpvIrRab5yHPpsPZaHT8B6GXe/sKQOiQfigXj4dSDEJsW7DhoM1ulvr2Jw/D4/z3asGHw689dtda1EzuBU1R5f
Q6bWzmZYO6nPEA/EA/FsJ/MjtsKsy/D6puLgc2kNpk3eS07ginDw9p1JbkwbfpoZV5yXqMLpY0N1qhN6DPFAPBDPfuDyzHWx
WgKdeg3ZU48wqAhaksqrzIJKx52ZC2efRZN9L5eH84wZfmnfAi8nU4Z4IB6IZ+f85e0W1FUPofmvBzM8ytEgsGN3alUdZpqd
2ZewWYndVkVeazky4NeN6QQ8NRAPxAPx6KjNW+kzfhWuMIzfbU0JrljkZ/ohUYJDdm/Tg7lKlO4Ycxxd9Ap7Enk6s6ND1APx
QDx0l5c1crNvQZvjsFu3dSCaJ0V2LmV1o8TCOmKFYw9um1V48uS8dx8/G5ht9MkMNvFAPBDP/AfobTHn
"""

# ==============================================================================
# THEOREM 1: GLOBAL KANTOROVICH-CERTIFIED BEZOUT EXCLUSION (INTERIOR + BOUNDARIES)
# ==============================================================================
print("\n[THEOREM 1] Global Kantorovich-Certified Bezout Exclusion at SU(5), Nf=28 (Interior + Boundaries)")


def kantorovich_certify_system(polys, dim, raw_roots, require_nonzero=False):
    degs = [max(sum(mk) for mk in p) for p in polys]

    def to_arr(p):
        if not p:
            return np.zeros((0, dim), dtype=np.int32), np.zeros(0, dtype=np.float64)
        return np.array(list(p.keys()), dtype=np.int32), np.array(list(p.values()), dtype=np.float64)

    def diff_p(p, j):
        out = {}
        for mk, c in p.items():
            if mk[j] > 0:
                nmk = list(mk)
                nmk[j] -= 1
                out[tuple(nmk)] = c * mk[j]
        return out

    F_arr = [to_arr(p) for p in polys]
    J_arr = [[to_arr(diff_p(polys[i], j)) for j in range(dim)] for i in range(dim)]
    H_arr = [[[to_arr(diff_p(diff_p(polys[i], j), k)) for k in range(dim)] for j in range(dim)] for i in range(dim)]

    def eval_p(arr, z):
        exps, coeffs = arr
        if len(coeffs) == 0:
            return 0.0 + 0.0j
        val = np.ones(len(coeffs), dtype=np.complex128)
        for j in range(dim):
            e = exps[:, j]
            if np.any(e):
                val *= z[j] ** e
        return complex(np.dot(coeffs, val))

    def eval_F(z):
        return np.array([eval_p(F_arr[i], z) for i in range(dim)], dtype=np.complex128)

    def eval_J(z):
        return np.array([[eval_p(J_arr[i][j], z) for j in range(dim)] for i in range(dim)], dtype=np.complex128)

    def bound_D2F(z0, r):
        zm = np.abs(z0) + r
        frob2 = 0.0
        for i in range(dim):
            for j in range(dim):
                for k in range(dim):
                    exps, coeffs = H_arr[i][j][k]
                    if len(coeffs) == 0:
                        continue
                    val = np.ones(len(coeffs), dtype=np.float64)
                    for m in range(dim):
                        e = exps[:, m]
                        if np.any(e):
                            val *= zm[m] ** e
                    ub = float(np.dot(np.abs(coeffs), val))
                    frob2 += ub * ub
        return math.sqrt(frob2)

    unique = []
    for z in raw_roots:
        z = np.array(z, dtype=np.complex128)
        if np.max(np.abs(z.imag)) < 1e-12:
            z = z.real.astype(np.complex128)
        for _ in range(10):
            z = z - np.linalg.solve(eval_J(z), eval_F(z))
            if np.max(np.abs(z.imag)) < 1e-12:
                z = z.real.astype(np.complex128)
        unique.append(z)

    radii, h_vals = [], []
    max_F, min_smin = 0.0, 1e9
    for z in unique:
        Fv = eval_F(z)
        Jv = eval_J(z)
        max_F = max(max_F, float(np.linalg.norm(Fv)))
        smin = float(np.linalg.svd(Jv, compute_uv=False)[-1])
        min_smin = min(min_smin, smin)
        beta = 1.0 / smin
        eta = float(np.linalg.norm(np.linalg.solve(Jv, Fv)))
        K0 = bound_D2F(z, max(4.0 * eta, 1e-11))
        # Conservative float64 rounding cushion in eta_safe
        eta_safe = eta + 1e-13 * (1.0 + float(np.linalg.norm(z))) * beta * (1.0 + K0)
        r_safe = max(4.0 * eta_safe, 1e-10)
        K_safe = bound_D2F(z, r_safe)
        h_safe = beta * K_safe * eta_safe
        assert h_safe < 0.5, f"Kantorovich failed: h={h_safe}"
        r_cert = ((1.0 - math.sqrt(1.0 - 2.0 * h_safe)) / h_safe) * eta_safe if h_safe > 1e-15 else eta_safe
        assert r_cert <= r_safe
        radii.append(r_cert)
        h_vals.append(h_safe)

    n = len(unique)
    min_gap = 1e9
    for i in range(n):
        for j in range(i + 1, n):
            gap = float(np.linalg.norm(unique[i] - unique[j])) - radii[i] - radii[j]
            assert gap > 0.0, f"Overlapping Kantorovich balls ({i}, {j})"
            min_gap = min(min_gap, gap)

    min_orig_gap = min(float(np.linalg.norm(z)) - r for z, r in zip(unique, radii))
    if require_nonzero:
        assert min_orig_gap > 0.0, "Certified ball intersects origin!"

    real_roots, complex_roots = [], []
    min_im_margin = 1e9
    for z, rcrt in zip(unique, radii):
        if float(np.linalg.norm(z.imag)) == 0.0:
            real_roots.append((z.real, rcrt))
        else:
            margin = float(np.linalg.norm(z.imag)) - rcrt
            assert margin > 0.0
            min_im_margin = min(min_im_margin, margin)
            complex_roots.append((z, rcrt))

    return {
        "degs": degs, "bezout": int(np.prod(degs)), "unique": unique, "radii": radii,
        "max_F": max_F, "min_smin": min_smin, "max_h": max(h_vals), "max_r": max(radii),
        "min_gap": min_gap, "min_orig_gap": min_orig_gap, "min_im_margin": min_im_margin,
        "real_roots": real_roots, "complex_roots": complex_roots,
    }


def specialize_433_at_5_28(poly, max_loop):
    ep5 = 0.1
    rc5, rf5 = rg.rc_rf(5, ep5)
    p4 = {}
    for k, v in poly_filter_loops(poly, max_loop).items():
        if k[8] != 0:
            continue
        c = float(v) * (ZETA3 ** k[9]) * (ep5 ** k[4]) * (rc5 ** k[5]) * (rf5 ** k[6])
        mk = k[:4]
        p4[mk] = p4.get(mk, 0.0) + c
    return {mk: c for mk, c in p4.items() if abs(c) > 1e-18}


# 1a. Interior reduced system (Pg, Py, bu, bv) = 0 in C^4: 144/144 Bezout
polys_int = [specialize_433_at_5_28(rg.red_polys[i], L) for i, L in enumerate((4, 3, 3, 3))]
raw_roots_144 = np.frombuffer(zlib.decompress(base64.b64decode(BEZOUT144_B64)), dtype=np.complex128).reshape(144, 4)
cert_int = kantorovich_certify_system(polys_int, 4, raw_roots_144, require_nonzero=True)
assert cert_int["degs"] == [3, 3, 4, 4] and cert_int["bezout"] == 144
assert len(cert_int["real_roots"]) == 2 and len(cert_int["complex_roots"]) == 142
for rr, rcrt in cert_int["real_roots"]:
    assert rr[0] + rcrt < -0.141  # Strictly negative alpha_g!
min_ag_int = min(abs(z[0]) - r for z, r in zip(cert_int["unique"], cert_int["radii"]))
min_ay_int = min(abs(z[1]) - r for z, r in zip(cert_int["unique"], cert_int["radii"]))
assert min_ag_int > 0.035 and min_ay_int > 0.015

print(f"  [1a Interior] Degrees = {cert_int['degs']}, Bezout = {cert_int['bezout']}, certified simple roots = 144/144")
print(f"    max|F| = {cert_int['max_F']:.2e}, min smin(JF) = {cert_int['min_smin']:.5f}, max h_Kant = {cert_int['max_h']:.2e} (<< 0.5)")
print(f"    max r_cert = {cert_int['max_r']:.2e}, min pairwise gap = {cert_int['min_gap']:.5f}, min |Im z|-r_cert = {cert_int['min_im_margin']:.5f}")
print(f"    min |ag|-r_cert = {min_ag_int:.5f}, min |ay|-r_cert = {min_ay_int:.5f}")
for idx, (rr, rcrt) in enumerate(sorted(cert_int["real_roots"], key=lambda t: t[0][0])):
    print(f"    Real root R{idx+1}: a = [{rr[0]:+.8f}, {rr[1]:+.8f}, {rr[2]:+.8f}, {rr[3]:+.8f}] (r_cert={rcrt:.2e}, ag < 0)")
c_uv = sorted(cert_int["complex_roots"], key=lambda t: np.linalg.norm(t[0] - np.array([0.075, 0.035, 0.034, -0.020])))[:2]
for zc, _ in c_uv:
    print(f"    Complexified UVFP: [{zc[0].real:+.6f}{zc[0].imag:+.6f}i, {zc[1].real:+.6f}{zc[1].imag:+.6f}i, {zc[2].real:+.6f}{zc[2].imag:+.6f}i, {zc[3].real:+.6f}{zc[3].imag:+.6f}i]")

# 1b. Exact rational verification of origin initial forms for BOTH boundary systems (ag=0 and ay=0)
ep_q, rc_q, rf_q = Fraction(1, 10), Fraction(1, 25), Fraction(1, 784)


def spec_rat_1L(poly):
    out = {}
    for k, v in poly.items():
        if k[7] == 1 and k[8] == 0:
            assert k[9] == 0
            c = v * (ep_q ** k[4]) * (rc_q ** k[5]) * (rf_q ** k[6])
            out[k[:4]] = out.get(k[:4], Fraction(0)) + c
    return {mk: c for mk, c in out.items() if c != 0}


Py1_q = spec_rat_1L(rg.red_polys[1])
bu1_q = spec_rat_1L(rg.red_polys[2])
bv1_q = spec_rat_1L(rg.red_polys[3])
# Exhaustively verify exact minimum total degrees on ag=0 are (1, 2, 2) and Py_1|_{ag=0} is purely linear in ay
Py_ag0_all = [sum(k[:4]) for k in rg.red_polys[1] if k[0] == 0 and k[7] <= 3 and k[8] == 0]
bu_ag0_all = [sum(k[:4]) for k in rg.red_polys[2] if k[0] == 0 and k[7] <= 3 and k[8] == 0]
bv_ag0_all = [sum(k[:4]) for k in rg.red_polys[3] if k[0] == 0 and k[7] <= 3 and k[8] == 0]
assert min(Py_ag0_all) == 1 and min(bu_ag0_all) == 2 and min(bv_ag0_all) == 2
assert {mk: c for mk, c in Py1_q.items() if mk[0] == 0} == {(0, 1, 0, 0): Fraction(66, 5)}
assert {mk: c for mk, c in bu1_q.items() if mk[0] == 0 and mk[1] == 0} == {(0, 0, 2, 0): Fraction(8, 1), (0, 0, 1, 1): Fraction(3, 98)}
assert {mk: c for mk, c in bv1_q.items() if mk[0] == 0 and mk[1] == 0} == {(0, 0, 2, 0): Fraction(12, 1), (0, 0, 1, 1): Fraction(16, 1), (0, 0, 0, 2): Fraction(197, 49)}
cy1_q = Py1_q[(0, 1, 0, 0)]
au2_q, auv_q = bu1_q[(0, 0, 2, 0)], bu1_q[(0, 0, 1, 1)]
bu2_q, buv_q, bv2_q = bv1_q[(0, 0, 2, 0)], bv1_q[(0, 0, 1, 1)], bv1_q[(0, 0, 0, 2)]
res_init_q = bu2_q * auv_q**2 - buv_q * au2_q * auv_q + bv2_q * au2_q**2
assert res_init_q == Fraction(608411, 2401) and res_init_q != 0
print(f"  [1b Origin initial forms] Exact rational check: Py_1|_{{g=0}}=({cy1_q})ay, bu_2|_{{g=y=0}}={au2_q}u^2+({auv_q})uv, bv_2|_{{g=y=0}}={bu2_q}u^2+{buv_q}uv+({bv2_q})v^2")
print(f"    Branch u=0 -> bv2={bv2_q}!=0; branch 8u+(3/98)v=0 -> resultant={res_init_q}!=0 => isolated origin mult = 4 (both boundaries)")

# 1c. Full Yukawa-scalar boundary alpha_g = 0: (Py, bu, bv)|_(ag=0) = 0 in C^3 (4 origin + 44/44 Kantorovich = 48/48 Bezout)
polys_ag0 = [{mk[1:]: c for mk, c in polys_int[i].items() if mk[0] == 0} for i in (1, 2, 3)]
raw_roots_44 = np.frombuffer(zlib.decompress(base64.b64decode(BEZOUT44_AG0_B64)), dtype=np.complex128).reshape(44, 3)
cert_ag0 = kantorovich_certify_system(polys_ag0, 3, raw_roots_44, require_nonzero=True)
assert cert_ag0["degs"] == [3, 4, 4] and cert_ag0["bezout"] == 48
assert 4 + len(cert_ag0["unique"]) == 48
assert len(cert_ag0["real_roots"]) == 0 and len(cert_ag0["complex_roots"]) == 44
min_ay_ag0 = min(abs(z[0]) - r for z, r in zip(cert_ag0["unique"], cert_ag0["radii"]))
assert min_ay_ag0 > 0.015
print(f"  [1c Boundary ag=0 (Yukawa-scalar)] Degrees = {cert_ag0['degs']}, Bezout = 48, origin mult 4 + 44/44 certified simple nonzero roots = 48/48")
print(f"    max|F| = {cert_ag0['max_F']:.2e}, min smin(JF) = {cert_ag0['min_smin']:.5f}, max h_Kant = {cert_ag0['max_h']:.2e} (<< 0.5)")
print(f"    max r_cert = {cert_ag0['max_r']:.2e}, min pairwise gap = {cert_ag0['min_gap']:.5f}, min origin gap = {cert_ag0['min_orig_gap']:.5f}")
print(f"    min |Im z|-r_cert = {cert_ag0['min_im_margin']:.5f} (> 0 => ZERO real nonzero roots; min |ay|-r_cert = {min_ay_ag0:.5f})")

# 1d. Full alpha_y = 0 boundary: exact symbolic decoupling + 3-loop pure-scalar (u,v) system (4 + 12/12 = 16/16 Bezout) + 4L pure QCD
assert not any(mk[2] > 0 or mk[3] > 0 for mk in polys_int[0] if mk[1] == 0), "Pg(ay=0) must decouple from (u,v)"
assert not any(mk[0] > 0 for mk in polys_int[2] if mk[1] == 0), "bu(ay=0) must decouple from ag"
assert not any(mk[0] > 0 for mk in polys_int[3] if mk[1] == 0), "bv(ay=0) must decouple from ag"

bu_s = {(mk[2], mk[3]): c for mk, c in polys_int[2].items() if mk[0] == 0 and mk[1] == 0}
bv_s = {(mk[2], mk[3]): c for mk, c in polys_int[3].items() if mk[0] == 0 and mk[1] == 0}
assert all(eu >= 1 for (eu, ev) in bu_s), "bu(0,0,0,v) vanishes identically"

# Subcase u = 0: quadratic in v after dividing by v^2
cv_u0 = [0.0] * 5
for (eu, ev), c in bv_s.items():
    if eu == 0:
        cv_u0[ev] = c
disc_v_u0 = cv_u0[3] ** 2 - 4.0 * cv_u0[4] * cv_u0[2]
assert disc_v_u0 < 0.0
uv_raw = [(0.0j, r) for r in np.roots([cv_u0[4], cv_u0[3], cv_u0[2]])]

# Subcase u != 0: set v = t*u -> Sylvester resultant R(t) of two quadratics in u
def _t_polys(d):
    out = []
    for tot in (2, 3, 4):
        arr = np.zeros(tot + 1)
        for (eu, ev), c in d.items():
            if eu + ev == tot:
                arr[ev] += c
        out.append(np.poly1d(arr[::-1]))
    return out


a2_t, a3_t, a4_t = _t_polys(bu_s)
b2_t, b3_t, b4_t = _t_polys(bv_s)
R_t = (a4_t * b2_t - a2_t * b4_t) ** 2 - (a4_t * b3_t - a3_t * b4_t) * (a3_t * b2_t - a2_t * b3_t)
assert R_t.order == 10


def _sturm_real_roots(coeffs_desc):
    def _trim(p):
        i = 0
        scale = max(1.0, float(np.max(np.abs(p))))
        while i < len(p) - 1 and abs(p[i]) < 1e-12 * scale:
            i += 1
        return p[i:]
    p0 = _trim(np.array(coeffs_desc, dtype=np.float64))
    p0 = p0 / abs(p0[0])
    p1 = np.polyder(p0)
    p1 = p1 / abs(p1[0])
    seq = [p0, p1]
    while len(seq[-1]) > 1:
        _, rem = np.polydiv(seq[-2], seq[-1])
        rem = _trim(rem)
        if len(rem) == 1 and abs(rem[0]) < 1e-12:
            break
        seq.append(-rem / np.max(np.abs(rem)))
    s_pos = [1 if p[0] > 0 else -1 for p in seq]
    s_neg = [1 if (p[0] * ((-1) ** (len(p) - 1))) > 0 else -1 for p in seq]
    var = lambda s: sum(1 for i in range(len(s) - 1) if s[i] * s[i + 1] < 0)
    return var(s_neg) - var(s_pos), len(seq)


n_real_Rt, sturm_len = _sturm_real_roots(R_t.coeffs)
assert n_real_Rt == 0 and sturm_len == 11
for t_r in np.roots(R_t.coeffs):
    for u_r in np.roots([a4_t(t_r), a3_t(t_r), a2_t(t_r)]):
        if abs(b4_t(t_r) * u_r**2 + b3_t(t_r) * u_r + b2_t(t_r)) < 1e-5:
            uv_raw.append((u_r, t_r * u_r))
assert len(uv_raw) == 12

cert_uv = kantorovich_certify_system([bu_s, bv_s], 2, uv_raw, require_nonzero=True)
assert cert_uv["degs"] == [4, 4] and cert_uv["bezout"] == 16
assert 4 + len(cert_uv["unique"]) == 16
assert len(cert_uv["real_roots"]) == 0 and len(cert_uv["complex_roots"]) == 12

rc5, rf5 = rg.rc_rf(5, 0.1)
p_qcd = [0.0] * 4
for k, v in rg.red_polys[0].items():
    if k[1] == 0 and k[2] == 0 and k[3] == 0 and k[8] == 0:
        p_qcd[k[0]] += float(v) * (ZETA3 ** k[9]) * (0.1 ** k[4]) * (rc5 ** k[5]) * (rf5 ** k[6])
r_qcd = sorted(np.roots(p_qcd[::-1]).real)
assert abs(r_qcd[-1] - 0.24869753) < 1e-6

print(f"  [1d Boundary ay=0 (exact decoupling)] Pure-scalar (u,v): Degrees = {cert_uv['degs']}, Bezout = 16, origin mult 4 + 12/12 certified simple nonzero roots = 16/16")
print(f"    u=0 quadratic disc = {disc_v_u0:.6f} (< 0); u!=0 deg-10 Sylvester resultant R(t) Sturm real roots = {n_real_Rt} (chain len={sturm_len})")
print(f"    max|F| = {cert_uv['max_F']:.2e}, min smin(JF) = {cert_uv['min_smin']:.5f}, max h_Kant = {cert_uv['max_h']:.2e}, max r_cert = {cert_uv['max_r']:.2e}")
print(f"    min pairwise gap = {cert_uv['min_gap']:.5f}, min origin gap = {cert_uv['min_orig_gap']:.5f}, min |Im z|-r_cert = {cert_uv['min_im_margin']:.5f} (> 0 => ONLY real scalar root is (0,0))")
print(f"    Decoupled 4L pure QCD: Pg(ag,0,0,0) = {p_qcd[0]:.6f} {p_qcd[1]:+.6f}*ag {p_qcd[2]:+.6f}*ag^2 {p_qcd[3]:+.6f}*ag^3")
print(f"    Decoupled 4L pure QCD real roots (paired only with ay=au=av=0): ag = {[round(float(x), 6) for x in r_qcd]} (4L artifact at +0.248698)")
# THEOREM 2: CODIMENSION-2 CUSP BIFURCATION & TRIPLE-FOLD S-CURVE AT SU(5)
# ==============================================================================
print("\n[THEOREM 2] Codimension-2 Cusp Bifurcation in Continuous Nc & Triple-Fold S-Curve in MS-bar 433")


def find_all_folds(Nc):
    a_s, _ = solve_conformal_series(Nc, max_order=3)
    e0 = 0.005
    a0 = np.array([a_s[i][1] * e0 + a_s[i][2] * e0**2 + a_s[i][3] * e0**3 for i in range(4)])
    for _ in range(15):
        a0 -= np.linalg.solve(rg.red_jacobian(a0, e0, Nc), rg.red_betas(a0, e0, Nc))
    x = np.append(a0, e0)

    def aug_J(xv):
        M = np.zeros((4, 5))
        M[:, :4] = rg.red_jacobian(xv[:4], xv[4], Nc)
        M[:, 4] = rg.red_d_dep(xv[:4], xv[4], Nc)
        return M

    def get_t(xv, tp):
        _, _, Vt = np.linalg.svd(aug_J(xv), full_matrices=True)
        t = Vt[-1]
        return -t if np.dot(t, tp) < 0 else t

    t_vec = get_t(x, np.array([0.0, 0.0, 0.0, 0.0, 1.0]))
    ds = 0.002
    folds = []
    prev_x, prev_te = x.copy(), t_vec[4]
    for step in range(800):
        x_pred = x + ds * t_vec
        xc = x_pred.copy()
        for _ in range(12):
            F5 = np.append(rg.red_betas(xc[:4], xc[4], Nc), np.dot(t_vec, xc - x_pred))
            if np.linalg.norm(F5) < 1e-13:
                break
            xc -= np.linalg.solve(np.vstack([aug_J(xc), t_vec]), F5)
        t_new = get_t(xc, t_vec)
        if prev_te * t_new[4] < 0:
            af, ef = 0.5 * (prev_x[:4] + xc[:4]), 0.5 * (prev_x[4] + xc[4])
            _, _, Vt_j = np.linalg.svd(rg.red_jacobian(af, ef, Nc))
            y9 = np.concatenate([af, [ef], Vt_j[-1]])

            def fres(y):
                return np.concatenate([rg.red_betas(y[:4], y[4], Nc), rg.red_jacobian(y[:4], y[4], Nc) @ y[5:], [np.dot(y[5:], y[5:]) - 1.0]])

            for _ in range(25):
                R = fres(y9)
                if np.linalg.norm(R) < 1e-13:
                    break
                J9 = np.zeros((9, 9))
                h = 1e-7
                for j in range(9):
                    yp = y9.copy(); yp[j] += h
                    ym = y9.copy(); ym[j] -= h
                    J9[:, j] = (fres(yp) - fres(ym)) / (2 * h)
                y9 -= np.linalg.solve(J9, R)
            assert np.linalg.norm(fres(y9)) < 1e-11
            n1 = int(np.sum(np.linalg.eigvals(rg.jacobian(prev_x[:4], prev_x[4], Nc)).real < 0))
            n2 = int(np.sum(np.linalg.eigvals(rg.jacobian(xc[:4], xc[4], Nc)).real < 0))
            eigs = np.sort(np.linalg.eigvals(rg.jacobian(y9[:4], y9[4], Nc)).real)
            folds.append((y9[4], y9[:4], eigs, n1, n2))
        prev_x, prev_te, x, t_vec = xc.copy(), t_new[4], xc, t_new
        if x[4] < 0.004 and step > 20:
            break
    return folds


folds_map = {}
for Nc in [np.inf, 10, 7, 6, 5, 4]:
    folds = find_all_folds(Nc)
    folds_map[Nc] = folds
    lbl = "inf" if np.isinf(Nc) else str(int(Nc))
    f_str = ", ".join(f"F{k+1}({n1}->{n2})={ef:.8f}" for k, (ef, _, _, n1, n2) in enumerate(folds))
    print(f"  Nc={lbl:>3}: {len(folds)} fold(s): {f_str}")

assert len(folds_map[np.inf]) == 1 and len(folds_map[6]) == 1
assert len(folds_map[5]) == 3 and len(folds_map[4]) == 3
assert abs(folds_map[5][0][0] - 0.0721962650) < 1e-8
assert abs(folds_map[5][1][0] - 0.0696002276) < 1e-8
assert abs(folds_map[5][2][0] - 0.0722364426) < 1e-8
for fk, (ef, af, ef_eigs, n1, n2) in enumerate(folds_map[5], 1):
    print(f"    SU(5) Fold {fk} ({n1}->{n2}): eps={ef:.8f}, a=[{af[0]:+.8f}, {af[1]:+.8f}, {af[2]:+.8f}, {af[3]:+.8f}], eigs={np.round(ef_eigs, 6)}")

# Codimension-2 cusp bifurcation (10D Newton with analytic Hessian D^2 F[v,v])
f55 = find_all_folds(5.505)
a0, e0 = f55[0][1], f55[0][0]
_, _, Vt = np.linalg.svd(rg.red_jacobian(a0, e0, 5.505))
y10 = np.concatenate([a0, [e0, 5.505], Vt[-1]])


def cusp_res(y):
    a, ep, Nc, v = y[:4], y[4], y[5], y[6:]
    r1 = rg.red_betas(a, ep, Nc)
    J = rg.red_jacobian(a, ep, Nc)
    r2 = J @ v
    r3 = np.array([np.dot(v, v) - 1.0])
    U, _, _ = np.linalg.svd(J)
    w = U[:, -1]
    if w[3] < 0:
        w = -w
    d2F_vv = rg.red_hessian_vv(a, ep, Nc, v)
    return np.concatenate([r1, r2, r3, [np.dot(w, d2F_vv)]])


for _ in range(30):
    R = cusp_res(y10)
    if np.linalg.norm(R) < 1e-14:
        break
    J10 = np.zeros((10, 10))
    h = 1e-7
    for j in range(10):
        yp = y10.copy(); yp[j] += h
        ym = y10.copy(); ym[j] -= h
        J10[:, j] = (cusp_res(yp) - cusp_res(ym)) / (2 * h)
    y10 -= np.linalg.solve(J10, R)

assert np.linalg.norm(cusp_res(y10)) < 1e-12
ac, ec, Ncc = y10[:4], y10[4], y10[5]
assert 5.0 < Ncc < 6.0 and abs(Ncc - 5.50979637) < 1e-6
eigs_c = np.sort(np.linalg.eigvals(rg.jacobian(ac, ec, Ncc)).real)
cusp_norm = float(np.linalg.norm(cusp_res(y10)))
print(f"  Codimension-2 cusp: Nc^cusp = {Ncc:.8f}, eps^cusp = {ec:.8f} (residual={cusp_norm:.2e})")
print(f"    a^cusp = [{ac[0]:+.8f}, {ac[1]:+.8f}, {ac[2]:+.8f}, {ac[3]:+.8f}], eigs = {np.round(eigs_c, 6)}")

# Fully IR-attractive interacting FP at SU(5), eps = 0.071
a_ir = 0.5 * (folds_map[5][0][1] + folds_map[5][1][1])
for _ in range(25):
    a_ir -= np.linalg.solve(rg.red_jacobian(a_ir, 0.071, 5), rg.red_betas(a_ir, 0.071, 5))
eigs_ir = np.sort(np.linalg.eigvals(rg.jacobian(a_ir, 0.071, 5)).real)
assert np.linalg.norm(rg.red_betas(a_ir, 0.071, 5)) < 1e-14 and np.all(eigs_ir > 0.0)
print(f"  Fully IR-attractive FP at SU(5), eps=0.071: a = {np.round(a_ir, 8)}, eigs = {np.round(eigs_ir, 6)} (ALL > 0)")

# ==============================================================================

# Cross-check accepted submission #11330 colliding UV/IR pair at SU(5), eps = 0.07219
a_uv7219 = np.array([0.0868, 0.0418, 0.0371, -0.0468])
a_ir7219 = np.array([0.0886, 0.0427, 0.0380, -0.0482])
for _ in range(25):
    a_uv7219 -= np.linalg.solve(rg.red_jacobian(a_uv7219, 0.07219, 5), rg.red_betas(a_uv7219, 0.07219, 5))
    a_ir7219 -= np.linalg.solve(rg.red_jacobian(a_ir7219, 0.07219, 5), rg.red_betas(a_ir7219, 0.07219, 5))
e_uv7219 = np.sort(np.linalg.eigvals(rg.jacobian(a_uv7219, 0.07219, 5)).real)
e_ir7219 = np.sort(np.linalg.eigvals(rg.jacobian(a_ir7219, 0.07219, 5)).real)
assert e_uv7219[0] < 0 < e_uv7219[1] and e_ir7219[0] > 0
assert abs(e_uv7219[0] - (-1.236e-4)) < 5e-7 and abs(e_ir7219[0] - (+1.291e-4)) < 5e-7
print(f"  Cross-check #11330 at SU(5), eps=0.07219: UVFP th1={e_uv7219[0]:+.6e} (n_neg=1), IRFP th1={e_ir7219[0]:+.6e} (n_neg=0), |dag|={abs(a_uv7219[0]-a_ir7219[0]):.5e}")
# PART OF THEOREM 4 INFRASTRUCTURE: EXACT FINITE-(Nc, Nf) 2-LOOP EFFECTIVE POTENTIAL
# ==============================================================================
def Cl2_exact(theta):
    theta = float(theta)
    if theta == 0.0 or abs(theta - 2.0 * math.pi) < 1e-15:
        return 0.0
    if theta > math.pi:
        return -Cl2_exact(2.0 * math.pi - theta)

    def smooth(t):
        return 0.0 if t < 1e-12 else -math.log(2.0 * math.sin(0.5 * t) / t)

    val, _ = quad(smooth, 0.0, theta, epsabs=1e-14, epsrel=1e-14)
    return theta * (1.0 - math.log(theta)) + val


S2_EXACT = (4.0 / (9.0 * math.sqrt(3.0))) * Cl2_exact(math.pi / 3.0)


def Phi_exact(z):
    z = float(z)
    if z == 0.0:
        return 0.0
    if abs(z - 1.0) < 1e-11:
        d = z - 1.0
        return 8.0 * math.log(2.0) + (8.0 - 4.0 * math.log(2.0)) * d
    if z < 1.0:
        return (4.0 / math.sqrt(1.0 / z - 1.0)) * Cl2_exact(2.0 * math.asin(math.sqrt(z)))
    s = math.sqrt(1.0 - 1.0 / z)
    w = 0.5 * (1.0 - s)
    return (1.0 / s) * (math.pi**2 / 3.0 - math.log(4.0 * z)**2 + 2.0 * math.log(w)**2 - 4.0 * float(spence(1.0 - w)))


def Ihat0_eq(x, y, z0):
    Lx, Ly = math.log(x / z0), math.log(y / z0)
    return 0.5 * (x - 2.0 * y) * Ly * Ly - x * Lx * Ly + 2.0 * x * Lx + 4.0 * y * Ly - 2.5 * (x + 2.0 * y) - 0.5 * (x - 4.0 * y) * Phi_exact(x / (4.0 * y))


def Jhat0(x, y, z0):
    return x * y * (math.log(x / z0) - 1.0) * (math.log(y / z0) - 1.0)


def alpha_w_exact(ag, ay, au, av, eps, rc, rf, z0):
    c = 5.5 + eps
    aF, aR, aI, aS = c * ay, 2.0 * (3.0 * au + av), 2.0 * (au + av), 6.0 * (au + av)
    LF, LR, LI, LS = math.log(aF / z0), math.log(aR / z0), math.log(aI / z0), math.log(aS / z0)
    aw0 = au + av
    aw1 = (1.0 - rf) * (3.0 * au + av)**2 * (LR - 1.5) + (au + av)**2 * (LI - 1.5) + 9.0 * rf * (au + av)**2 * (LS - 1.5) - c * ay**2 * (LF - 1.5)
    aw2_V = (1.0 - rc) * c * ay**2 * ag * (9.0 - 8.0 * LF + 3.0 * LF**2)

    def FS(f, s):
        return Jhat0(f, f, z0) - 2.0 * Jhat0(f, s, z0) + (4.0 * f - s) * Ihat0_eq(s, f, z0)

    def FP(f, p):
        return Jhat0(f, f, z0) - 2.0 * Jhat0(f, p, z0) - p * Ihat0_eq(p, f, z0)

    aw2_Y = 0.5 * ay * ((1.0 - rf) * FS(aF, aR) + rf * FS(aF, aS) + FP(aF, aI))
    aw2_SSS = -(
        3.0 * (1.0 - rf) * (1.0 - 4.0 * rf) * au**2 * Ihat0_eq(aR, aR, z0)
        + (1.0 - rf) * au**2 * Ihat0_eq(aR, aI, z0)
        + 2.0 * rf * (1.0 - rf) * (3.0 * au + av)**2 * Ihat0_eq(aS, aR, z0)
        + 2.0 * rf * (au + av)**2 * Ihat0_eq(aS, aI, z0)
        + 6.0 * rf**2 * (au + av)**2 * Ihat0_eq(aS, aS, z0)
    )
    aw2_SS = (
        (0.25 * (1.0 - rf) * (2.0 - 3.0 * rf) * au + 0.25 * (1.0 - rf) * (1.0 + rf) * av) * Jhat0(aR, aR, z0)
        + (0.25 * (2.0 + rf) * au + 0.25 * (1.0 + 2.0 * rf) * av) * Jhat0(aI, aI, z0)
        + 0.5 * (1.0 - rf) * (2.0 * au + av) * Jhat0(aR, aI, z0)
        + 0.5 * rf * (1.0 - rf) * (3.0 * au + av) * Jhat0(aR, aS, z0)
        + 0.5 * rf * (au + av) * Jhat0(aI, aS, z0)
        + 0.75 * rf**2 * (au + av) * Jhat0(aS, aS, z0)
    )
    return aw0, aw1, aw2_V + aw2_Y + aw2_SSS + aw2_SS


def alpha_w_exact_softened(ag, ay, au, av, eps, rc, rf, z0):
    c = 5.5 + eps
    aF, aR, aI = c * ay, 2.0 * (3.0 * au + av), 2.0 * (au + av)
    if aF <= 0 or aR <= 0 or z0 <= 0:
        return np.nan, np.nan, np.nan
    LF, LR = math.log(aF / z0), math.log(aR / z0)
    PhiRF = Phi_exact(aR / (4.0 * aF))
    dI1 = 2.0 * c * ay**2 * (1.0 - LF)
    dI2 = 2.0 * c * (1.0 - rc) * ag * ay**2 * (5.0 - 5.0 * LF + 3.0 * LF**2) - 2.0 * c**2 * ay**3 * (6.0 - 5.0 * LF + LF**2 - 4.0 * PhiRF)
    aI_eff = aI + dI1 + dI2
    if aI_eff <= 0:
        return np.nan, np.nan, np.nan
    aS, aS_eff = 3.0 * aI, 3.0 * aI_eff
    LI, LS = math.log(aI_eff / z0), math.log(aS_eff / z0)
    aw0 = au + av
    aw1 = (1.0 - rf) * (3.0 * au + av)**2 * (LR - 1.5) + (au + av)**2 * (LI - 1.5) + 9.0 * rf * (au + av)**2 * (LS - 1.5) - c * ay**2 * (LF - 1.5)

    def Ih(x, y, Lx, Ly, phi_v):
        return 0.5 * (x - 2.0 * y) * Ly * Ly - x * Lx * Ly + 2.0 * x * Lx + 4.0 * y * Ly - 2.5 * (x + 2.0 * y) - 0.5 * (x - 4.0 * y) * phi_v

    def Jh(x, y, Lx, Ly):
        return x * y * (Lx - 1.0) * (Ly - 1.0)

    PhiIF, PhiSF = Phi_exact(aI_eff / (4.0 * aF)), Phi_exact(aS_eff / (4.0 * aF))
    PhiRI, PhiSR = Phi_exact(aR / (4.0 * aI_eff)), Phi_exact(aS_eff / (4.0 * aR))
    aw2_V = (1.0 - rc) * c * ay**2 * ag * (9.0 - 8.0 * LF + 3.0 * LF**2)
    JFF = Jh(aF, aF, LF, LF)
    aw2_Y = 0.5 * ay * (
        (1.0 - rf) * (JFF - 2.0 * Jh(aF, aR, LF, LR) + (4.0 * aF - aR) * Ih(aR, aF, LR, LF, PhiRF))
        + rf * (JFF - 2.0 * Jh(aF, aS, LF, LS) + (4.0 * aF - aS) * Ih(aS, aF, LS, LF, PhiSF))
        + (JFF - 2.0 * Jh(aF, aI, LF, LI) - aI * Ih(aI, aF, LI, LF, PhiIF))
    )
    aw2_SSS = -(
        3.0 * (1.0 - rf) * (1.0 - 4.0 * rf) * au**2 * Ih(aR, aR, LR, LR, 9.0 * S2_EXACT)
        + (1.0 - rf) * au**2 * Ih(aR, aI, LR, LI, PhiRI)
        + 2.0 * rf * (1.0 - rf) * (3.0 * au + av)**2 * Ih(aS, aR, LS, LR, PhiSR)
        + 2.0 * rf * (au + av)**2 * Ih(aS, aI, LS, LI, 18.0 * S2_EXACT)
        + 6.0 * rf**2 * (au + av)**2 * Ih(aS, aS, LS, LS, 9.0 * S2_EXACT)
    )
    aw2_SS = (
        (0.25 * (1.0 - rf) * (2.0 - 3.0 * rf) * au + 0.25 * (1.0 - rf) * (1.0 + rf) * av) * Jh(aR, aR, LR, LR)
        + (0.25 * (2.0 + rf) * au + 0.25 * (1.0 + 2.0 * rf) * av) * Jh(aI, aI, LI, LI)
        + 0.5 * (1.0 - rf) * (2.0 * au + av) * Jh(aR, aI, LR, LI)
        + 0.5 * rf * (1.0 - rf) * (3.0 * au + av) * Jh(aR, aS, LR, LS)
        + 0.5 * rf * (au + av) * Jh(aI, aS, LI, LS)
        + 0.75 * rf**2 * (au + av) * Jh(aS, aS, LS, LS)
    )
    dc = -0.5 * (1.0 + 9.0 * rf) * (au + av) * dI1
    return aw0, aw1, aw2_V + aw2_Y + aw2_SSS + aw2_SS + dc


# ==============================================================================

# ==============================================================================
# THEOREM 3: QUANTITATIVE MULTI-COUPLING SCHEME-DEPENDENCE THEOREM AT SU(5)
# ==============================================================================
print("\n[THEOREM 3] Quantitative Multi-Coupling Scheme-Dependence Theorem at SU(5), Nf=28")


def build_scheme_system(c1=0.0, c2=0.0, cyg=0.0):
    """
    Finite coupling redefinition truncated strictly to 433 order:
      alpha_g = tg * (1 + h*c1*tg + h^2*c2*tg^2)
      alpha_y = ty * (1 + h*cyg*tg)
      alpha_u = tu, alpha_v = tv
    """
    def mul_d(p, q, hmax):
        out = {}
        for k1, v1 in p.items():
            for k2, v2 in q.items():
                nh = k1[7] + k2[7]
                if nh > hmax:
                    continue
                nk = tuple(a + b for a, b in zip(k1, k2))
                out[nk] = out.get(nk, 0.0) + v1 * v2
        return {k: v for k, v in out.items() if abs(v) > 1e-18}

    def add_d(p, q, sign=1.0):
        out = dict(p)
        for k, v in q.items():
            nv = out.get(k, 0.0) + sign * v
            if abs(nv) > 1e-18:
                out[k] = nv
            else:
                out.pop(k, None)
        return out

    def sub_ag_ay(poly, hmax):
        Sg = {k: v for k, v in [((1,0,0,0,0,0,0,0), 1.0), ((2,0,0,0,0,0,0,1), float(c1)), ((3,0,0,0,0,0,0,2), float(c2))] if abs(v) > 1e-18}
        Sy = {k: v for k, v in [((0,1,0,0,0,0,0,0), 1.0), ((1,1,0,0,0,0,0,1), float(cyg))] if abs(v) > 1e-18}
        Sgp = [{(0,0,0,0,0,0,0,0): 1.0}]
        Syp = [{(0,0,0,0,0,0,0,0): 1.0}]
        max_ag = max((k[0] for k in poly), default=0)
        max_ay = max((k[1] for k in poly), default=0)
        for _ in range(max_ag):
            Sgp.append(mul_d(Sgp[-1], Sg, hmax))
        for _ in range(max_ay):
            Syp.append(mul_d(Syp[-1], Sy, hmax))
        out = {}
        for k, v in poly.items():
            if k[8] != 0 or k[7] > hmax:
                continue
            c = float(v) * (ZETA3 ** k[9])
            rem = (0, 0, k[2], k[3], k[4], k[5], k[6], k[7])
            rem_h = hmax - rem[7]
            if rem_h < 0:
                continue
            prod_gy = mul_d(Sgp[k[0]], Syp[k[1]], rem_h)
            for sk, sv in prod_gy.items():
                nk = tuple(a + b for a, b in zip(rem, sk))
                out[nk] = out.get(nk, 0.0) + c * sv
        return {k: v for k, v in out.items() if abs(v) > 1e-18}

    bg_sub = sub_ag_ay(rg.polys["beta[alg]"], 4)
    u = {k: v for k, v in [((1,0,0,0,0,0,0,1), 2.0 * c1), ((2,0,0,0,0,0,0,2), 3.0 * c2)] if abs(v) > 1e-18}
    inv_J = {(0,0,0,0,0,0,0,0): 1.0}
    up = {(0,0,0,0,0,0,0,0): 1.0}
    for n in range(1, 4):
        up = mul_d(up, u, 3)
        inv_J = add_d(inv_J, up, (-1.0) ** n)
    bg_t = mul_d(bg_sub, inv_J, 4)

    by_sub = sub_ag_ay(rg.polys["beta[aly]"], 3)
    if abs(cyg) > 1e-18:
        corr_y = mul_d({(0,1,0,0,0,0,0,1): float(cyg)}, bg_t, 3)
        num_y = add_d(by_sub, corr_y, -1.0)
        uy = {(1,0,0,0,0,0,0,1): float(cyg)}
        inv_Jy = {(0,0,0,0,0,0,0,0): 1.0}
        up = {(0,0,0,0,0,0,0,0): 1.0}
        for n in range(1, 3):
            up = mul_d(up, uy, 2)
            inv_Jy = add_d(inv_Jy, up, (-1.0) ** n)
        by_t = mul_d(num_y, inv_Jy, 3)
    else:
        by_t = by_sub

    bu_t = sub_ag_ay(rg.polys["beta[alu]"], 3)
    bv_t = sub_ag_ay(rg.polys["beta[alv]"], 3)

    def div_v(p, idx, pw):
        return {tuple(k[m] - (pw if m == idx else 0) for m in range(8)): v for k, v in p.items()}

    def diff_v(p, idx):
        return {tuple(k[m] - (1 if m == idx else 0) for m in range(8)): v * k[idx] for k, v in p.items() if k[idx] > 0}

    def to_arr(p):
        if not p:
            return np.zeros((0, 7), dtype=np.int32), np.zeros(0)
        return np.array([k[:7] for k in p.keys()], dtype=np.int32), np.array(list(p.values()), dtype=np.float64)

    bp = [bg_t, by_t, bu_t, bv_t]
    rp = [div_v(bg_t, 0, 2), div_v(by_t, 1, 1), bu_t, bv_t]
    r_arr = [to_arr(p) for p in rp]
    Jb_arr = [[to_arr(diff_v(p, j)) for j in range(4)] for p in bp]
    Jr_arr = [[to_arr(diff_v(p, j)) for j in range(4)] for p in rp]
    Hr_arr = [[[to_arr(diff_v(diff_v(p, j), m)) for m in range(4)] for j in range(4)] for p in rp]
    dr_dep = [to_arr(diff_v(p, 4)) for p in rp]
    dr_drf = [to_arr(diff_v(p, 6)) for p in rp]

    def ev(arr, a, ep, rc, rf):
        exps, coeffs = arr
        if len(coeffs) == 0:
            return 0.0
        vals = np.array([a[0], a[1], a[2], a[3], ep, rc, rf], dtype=np.float64)
        return float(np.dot(coeffs, np.prod(vals ** exps, axis=1)))

    def rb(a, ep, Nc):
        rc, rf = rg.rc_rf(Nc, ep)
        return np.array([ev(r_arr[i], a, ep, rc, rf) for i in range(4)])

    def rJ(a, ep, Nc):
        rc, rf = rg.rc_rf(Nc, ep)
        return np.array([[ev(Jr_arr[i][j], a, ep, rc, rf) for j in range(4)] for i in range(4)])

    def fJ(a, ep, Nc):
        rc, rf = rg.rc_rf(Nc, ep)
        return np.array([[ev(Jb_arr[i][j], a, ep, rc, rf) for j in range(4)] for i in range(4)])

    def rd(a, ep, Nc):
        rc, rf = rg.rc_rf(Nc, ep)
        drf = 0.0 if rf == 0.0 else -2.0 * rf / (5.5 + ep)
        return np.array([ev(dr_dep[i], a, ep, rc, rf) + drf * ev(dr_drf[i], a, ep, rc, rf) for i in range(4)])

    def rHvv(a, ep, Nc, v):
        rc, rf = rg.rc_rf(Nc, ep)
        return np.array([sum(ev(Hr_arr[i][j][m], a, ep, rc, rf) * v[j] * v[m] for j in range(4) for m in range(4)) for i in range(4)])

    rb._by_t = by_t
    rb._rHvv = rHvv
    return rb, rJ, fJ, rd


a_s5, gH_s5 = solve_conformal_series(5, max_order=4)
a_sVL, _ = solve_conformal_series(np.inf, max_order=4)

# Exact 2-loop DR-bar quark-mass anomalous dimension cross-check of Martin-Vaughn (c_g1=-1/3, c_yg=1-rc):
# MS-bar: 2*gamma_m^(2) = (1-rc)*(-3/2*(1-rc) - 97/3 + 10/3*(11/2+ep)) * ag^2
# DR-bar: 2*gamma_m^(2) = (1-rc)*(-3/2*(1-rc) - 23   + 2*(11/2+ep))    * ag^2  (exact integers -23, +2!)
for rc_chk in (0.0, 1.0 / 25.0, 1.0 / 9.0):
    rb_dr, _, _, _ = build_scheme_system(-1.0 / 3.0, 0.0, 1.0 - rc_chk)
    c_ep0 = sum(v * (rc_chk ** k[5]) for k, v in rb_dr._by_t.items() if k[0] == 2 and k[1] == 1 and k[2] == 0 and k[3] == 0 and k[7] == 2 and k[4] == 0)
    c_ep1 = sum(v * (rc_chk ** k[5]) for k, v in rb_dr._by_t.items() if k[0] == 2 and k[1] == 1 and k[2] == 0 and k[3] == 0 and k[7] == 2 and k[4] == 1)
    assert abs(c_ep0 - (1.0 - rc_chk) * (-13.5 + 1.5 * rc_chk)) < 1e-13
    assert abs(c_ep1 - 2.0 * (1.0 - rc_chk)) < 1e-13
print("  Martin-Vaughn 1L DR-bar match (c_g1=-1/3, c_yg=1-rc) verified against 2L DR-bar gamma_m^(2) = -3 C_F^2 - 23 C_F C_A + 4 C_F T_F N_f")

# Verify scheme invariance of theta_1 to O(eps^4) and theta_2..4 to O(eps^3)
# for BOTH pure gauge (c_g1=1, c_yg=0) AND coupled Martin-Vaughn 1-loop DR-bar match (c_g1=-1/3, c_yg=+24/25)
rb0, rJ0, fJ0, _ = build_scheme_system(0.0, 0.0, 0.0)
for label_inv, c1_t, cyg_t, lo_b, hi_b in [
    ("c_g1=1, c_yg=0", 1.0, 0.0, 160.0, 180.0),
    ("MV 1L DR-bar c_g1=-1/3, c_yg=+24/25", -1.0 / 3.0, 24.0 / 25.0, 155.0, 175.0),
]:
    rbt, rJt, fJt, _ = build_scheme_system(c1_t, 0.0, cyg_t)
    ratios_th1 = []
    for ep in [0.004, 0.002, 0.001]:
        a0 = np.array([a_s5[i][1] * ep + a_s5[i][2] * ep**2 + a_s5[i][3] * ep**3 for i in range(4)])
        for _ in range(15):
            a0 -= np.linalg.solve(rJ0(a0, ep, 5), rb0(a0, ep, 5))
        a1 = a0.copy()
        a1[0] /= (1.0 + c1_t * a0[0])
        a1[1] /= (1.0 + cyg_t * a1[0])
        for _ in range(15):
            a1 -= np.linalg.solve(rJt(a1, ep, 5), rbt(a1, ep, 5))
        e0 = np.sort(np.linalg.eigvals(fJ0(a0, ep, 5)).real)
        e1 = np.sort(np.linalg.eigvals(fJt(a1, ep, 5)).real)
        ratios_th1.append(abs(e1[0] - e0[0]) / ep**5)
    assert lo_b < ratios_th1[-1] < hi_b
    print(f"  Scheme invariance verified ({label_inv}): |dth1|/ep^5 = {[round(float(x), 2) for x in ratios_th1]} (O(ep^5)!)")


def track_scheme_merger(c1=0.0, c2=0.0, cyg=0.0, Nc=5, stop_at_01=False):
    rb, rJ, fJ, rd = build_scheme_system(c1, c2, cyg)
    e0 = 0.005
    a0 = np.array([a_s5[i][1] * e0 + a_s5[i][2] * e0**2 + a_s5[i][3] * e0**3 for i in range(4)])
    a0[0] /= (1.0 + c1 * a0[0] + c2 * a0[0]**2)
    a0[1] /= (1.0 + cyg * a0[0])
    for _ in range(20):
        a0 -= np.linalg.solve(rJ(a0, e0, Nc), rb(a0, e0, Nc))
    x = np.append(a0, e0)

    def augJ(xv):
        M = np.zeros((4, 5))
        M[:, :4] = rJ(xv[:4], xv[4], Nc)
        M[:, 4] = rd(xv[:4], xv[4], Nc)
        return M

    def get_t(xv, tp):
        _, _, Vt = np.linalg.svd(augJ(xv), full_matrices=True)
        t = Vt[-1]
        return -t if np.dot(t, tp) < 0 else t

    t_vec = get_t(x, np.array([0.0, 0.0, 0.0, 0.0, 1.0]))
    ds, fp01 = 0.0025, None
    prev_x, prev_te = x.copy(), t_vec[4]
    for _ in range(450):
        x_pred = x + ds * t_vec
        xc = x_pred.copy()
        for _ in range(12):
            F5 = np.append(rb(xc[:4], xc[4], Nc), np.dot(t_vec, xc - x_pred))
            if np.linalg.norm(F5) < 1e-13:
                break
            xc -= np.linalg.solve(np.vstack([augJ(xc), t_vec]), F5)
        t_new = get_t(xc, t_vec)
        if fp01 is None and prev_x[4] <= 0.1 <= xc[4]:
            a_01 = 0.5 * (prev_x[:4] + xc[:4])
            for _ in range(20):
                a_01 -= np.linalg.solve(rJ(a_01, 0.1, Nc), rb(a_01, 0.1, Nc))
            eigs_01 = np.sort(np.linalg.eigvals(fJ(a_01, 0.1, Nc)).real)
            fp01 = (a_01, eigs_01)
            if stop_at_01:
                return np.nan, "none", fp01, None
        if prev_te * t_new[4] < 0:
            af, ef = 0.5 * (prev_x[:4] + xc[:4]), 0.5 * (prev_x[4] + xc[4])
            _, _, Vt = np.linalg.svd(rJ(af, ef, Nc))
            y9 = np.concatenate([af, [ef], Vt[-1]])

            def fres(y):
                return np.concatenate([rb(y[:4], y[4], Nc), rJ(y[:4], y[4], Nc) @ y[5:], [np.dot(y[5:], y[5:]) - 1.0]])

            for _ in range(20):
                R = fres(y9)
                if np.linalg.norm(R) < 1e-12:
                    break
                J9 = np.zeros((9, 9))
                h = 1e-7
                for j in range(9):
                    yp = y9.copy(); yp[j] += h
                    ym = y9.copy(); ym[j] -= h
                    J9[:, j] = (fres(yp) - fres(ym)) / (2 * h)
                y9 -= np.linalg.solve(J9, R)
            n_post = int(np.sum(np.linalg.eigvals(fJ(xc[:4], xc[4], Nc)).real < 0))
            return y9[4], ("ST" if n_post == 0 else "DT"), fp01, y9[:4]
        prev_x, prev_te, x, t_vec = xc.copy(), t_new[4], xc, t_new
        if x[4] > 0.25:
            break
    return np.nan, "none", fp01, None


def softened_aI_eff(a, z0):
    ag, ay, au, av = a
    c = 5.6
    aF, aR, aI = c * ay, 2.0 * (3.0 * au + av), 2.0 * (au + av)
    LF = math.log(aF / z0)
    PhiRF = Phi_exact(aR / (4.0 * aF))
    dI1 = 2.0 * c * ay**2 * (1.0 - LF)
    dI2 = 2.0 * c * (1.0 - 1.0 / 25.0) * ag * ay**2 * (5.0 - 5.0 * LF + 3.0 * LF**2) - 2.0 * c**2 * ay**3 * (6.0 - 5.0 * LF + LF**2 - 4.0 * PhiRF)
    return aI + dI1 + dI2


for c1_val, c2_val, cyg_val, tag in [
    (-1.0 / 3.0, 0.0, 24.0 / 25.0, "MV 1L DR-bar(-1/3,+24/25)"),
    (0.0, 0.0, 24.0 / 25.0, "c_yg=+24/25 (Yukawa only)"),
    (-1.0 / 3.0, 0.0, 0.0, "c_g1=-1/3 (gauge only)   "),
    (0.0, 0.0, 0.0, "MS-bar (0, 0, 0)         "),
    (0.20, 0.0, 0.0, "c_g1=+0.20 (gauge only)  "),
    (0.0, 2.20, 0.0, "c_g2=+2.20 (2L gauge)    "),
    (1.00, 0.0, 0.0, "c_g1=+1.00 (gauge only)  "),
    (1.50, 0.0, 0.0, "c_g1=+1.50 (gauge only)  "),
]:
    em, ft, fp01, _ = track_scheme_merger(c1_val, c2_val, cyg_val, 5)
    if fp01 is not None:
        a, eigs = fp01
        zR, zF = 2.0 * (3.0 * a[2] + a[3]), 5.6 * a[1]
        aIeR, aIeF = softened_aI_eff(a, zR), softened_aI_eff(a, zF)
        aw0_R, aw1_R, aw2_R = alpha_w_exact_softened(a[0], a[1], a[2], a[3], 0.1, 1 / 25, 1 / 784, zR)
        aw0_F, aw1_F, aw2_F = alpha_w_exact_softened(a[0], a[1], a[2], a[3], 0.1, 1 / 25, 1 / 784, zF)
        em_s = f"{em:.6f}" if np.isfinite(em) else ">0.25   "
        if np.isfinite(aw2_R) and np.isfinite(aw2_F):
            stab_s = f"aw2L=[{aw0_R+aw1_R+aw2_R:+.5f},{aw0_F+aw1_F+aw2_F:+.5f}]"
        else:
            stab_s = f"UNSTABLE (aI_eff=[{aIeR:+.5f},{aIeF:+.5f}] < 0)"
        print(f"  {tag}: e_mer={em_s} [{ft}] | UVFP(5,28) a={np.round(a,5)}, th1={eigs[0]:+.5f}, aw0={a[2]+a[3]:+.5f}, {stab_s}")
    else:
        print(f"  {tag}: e_mer={em:.6f} [{ft}] | NO real UVFP at (5,28)")

em_mv = track_scheme_merger(-1.0 / 3.0, 0.0, 24.0 / 25.0, 5)[0]
assert abs(em_mv - 0.055244) < 1e-5
def _stab2_val(c, mode):
    a_ = track_scheme_merger(c, 0.0, 0.0, 5, stop_at_01=True)[2][0]
    z0_ = 2.0 * (3.0 * a_[2] + a_[3]) if mode == "R" else 5.6 * a_[1]
    return sum(alpha_w_exact_softened(a_[0], a_[1], a_[2], a_[3], 0.1, 1 / 25, 1 / 784, z0_))


# Solve 10D analytic-Hessian codimension-2 cusp directly in c_g1 at Nc=5 (avoiding coarse step misclassification)
def _cusp_c1_res(y10):
    a_, ep_, c1_, v_ = y10[:4], y10[4], y10[5], y10[6:]
    rb_, rJ_, _, _ = build_scheme_system(c1_, 0.0, 0.0)
    Jm = rJ_(a_, ep_, 5)
    U, _, _ = np.linalg.svd(Jm)
    w = U[:, -1]
    if w[3] < 0:
        w = -w
    return np.concatenate([rb_(a_, ep_, 5), Jm @ v_, [np.dot(v_, v_) - 1.0], [np.dot(w, rb_._rHvv(a_, ep_, 5, v_))]])


y10_c1 = np.array([0.105146, 0.051519, 0.044961, -0.075707, 0.076422, 0.05301, 0.0, 0.0, 0.0, 1.0])
_, _, Vt_c1 = np.linalg.svd(build_scheme_system(0.05301, 0.0, 0.0)[1](y10_c1[:4], y10_c1[4], 5))
y10_c1[6:] = Vt_c1[-1]
for _ in range(25):
    Rc1 = _cusp_c1_res(y10_c1)
    if np.linalg.norm(Rc1) < 1e-13:
        break
    Jc1 = np.zeros((10, 10))
    hc1 = 1e-7
    for j in range(10):
        yp = y10_c1.copy(); yp[j] += hc1
        ym = y10_c1.copy(); ym[j] -= hc1
        Jc1[:, j] = (_cusp_c1_res(yp) - _cusp_c1_res(ym)) / (2.0 * hc1)
    y10_c1 -= np.linalg.solve(Jc1, Rc1)
assert np.linalg.norm(_cusp_c1_res(y10_c1)) < 1e-12
c1_cusp = float(y10_c1[5])
c1_mer = brentq(lambda c: track_scheme_merger(c, 0.0, 0.0, 5)[0] - 0.1, 0.15, 0.22, xtol=1e-7)
c1_stab2R = brentq(lambda c: _stab2_val(c, "R"), 0.65, 0.80, xtol=1e-6)
c1_stab2F = brentq(lambda c: _stab2_val(c, "F"), 0.90, 1.05, xtol=1e-6)
c1_stab0 = brentq(lambda c: sum(track_scheme_merger(c, 0.0, 0.0, 5, stop_at_01=True)[2][0][2:4]), 1.00, 1.15, xtol=1e-6)
def _c2_mer_fn(c):
    em_ = track_scheme_merger(0.0, c, 0.0, 5)[0]
    return (0.3 if np.isnan(em_) else em_) - 0.1
c2_mer = brentq(_c2_mer_fn, 1.5, 3.0, xtol=1e-6)

a_c1m = track_scheme_merger(c1_mer, 0.0, 0.0, 5)[3]
a_c1s2R = track_scheme_merger(c1_stab2R, 0.0, 0.0, 5, stop_at_01=True)[2][0]
a_c1s2F = track_scheme_merger(c1_stab2F, 0.0, 0.0, 5, stop_at_01=True)[2][0]
a_c1s0 = track_scheme_merger(c1_stab0, 0.0, 0.0, 5, stop_at_01=True)[2][0]
a_c2m = track_scheme_merger(0.0, c2_mer, 0.0, 5)[3]
assert abs(c1_mer - 0.188156) < 1e-5 and abs(c1_cusp - 0.053011) < 1e-5 and abs(c2_mer - 2.129075) < 1e-5
print(f"  Thresholds: c_g1^cusp={c1_cusp:+.6f} (10D res={np.linalg.norm(_cusp_c1_res(y10_c1)):.1e}), c_g1^mer={c1_mer:+.6f} ({c1_mer*a_c1m[0]*100:.2f}%), c_g1^(stab,2L)=[{c1_stab2R:+.6f},{c1_stab2F:+.6f}] ({c1_stab2R*a_c1s2R[0]*100:.2f}%..{c1_stab2F*a_c1s2F[0]*100:.2f}%), c_g1^(stab,0)={c1_stab0:+.6f} ({c1_stab0*a_c1s0[0]*100:.2f}%), c_g2^mer={c2_mer:+.6f} ({c2_mer*a_c2m[0]**2*100:.2f}%)")
# THEOREM 4: FINITE-(Nc, Nf) 2-LOOP EFFECTIVE POTENTIAL & RANK-k STABILITY
# ==============================================================================
print("\n[THEOREM 4] Closed-Form Finite-(Nc, Nf) 2-Loop Effective Potential & Multi-Direction Stability")

# 4a. Direct Nf=3 and Nf=4 first-principles Martin tensor contraction verification (fast, <0.5s!)
def verify_martin_contractions(Nf):
    basis = [np.eye(Nf, dtype=np.complex128) / math.sqrt(2.0 * Nf)]
    for i in range(Nf):
        for j in range(i + 1, Nf):
            M = np.zeros((Nf, Nf), dtype=np.complex128); M[i, j] = M[j, i] = 0.5; basis.append(M)
            M2 = np.zeros((Nf, Nf), dtype=np.complex128); M2[i, j] = -0.5j; M2[j, i] = 0.5j; basis.append(M2)
    for k in range(1, Nf):
        M = np.zeros((Nf, Nf), dtype=np.complex128)
        for i in range(k): M[i, i] = 1.0
        M[k, k] = -k; M /= math.sqrt(2.0 * k * (k + 1.0)); basis.append(M)
    N2 = Nf * Nf
    E = basis + [1j * T for T in basis]
    Edag = [m.conj().T for m in E]
    H = [E[p] + Edag[p] for p in range(2 * N2)]
    trH0 = np.trace(H[0]).real
    EE = [[Edag[q] @ E[r] for r in range(2 * N2)] for q in range(2 * N2)]
    trEE = np.array([[np.trace(EE[q][r]) for r in range(2 * N2)] for q in range(2 * N2)])
    trHEE = np.array([[[np.trace(H[a] @ EE[b][c]).real for c in range(2 * N2)] for b in range(2 * N2)] for a in range(N2)])
    gtype = lambda idx: "S" if idx == 0 else ("R" if idx < N2 else "I")
    perms3 = [(0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)]
    c3_uu, c3_uv, c3_vv, c4_u, c4_v = {}, {}, {}, {}, {}
    for i in range(2 * N2):
        for j in range(2 * N2):
            lu = 4.0 * (2*np.trace(EE[i][i]@EE[j][j]).real + np.trace(EE[i][j]@EE[i][j]).real + np.trace(EE[j][i]@EE[j][i]).real + 2*np.trace(EE[i][j]@EE[j][i]).real)
            lv = 4.0 * (2*(trEE[i,i]*trEE[j,j]).real + (trEE[i,j]*trEE[i,j]).real + (trEE[j,i]*trEE[j,i]).real + 2*(trEE[i,j]*trEE[j,i]).real)
            k2 = tuple(sorted([gtype(i), gtype(j)]))
            c4_u[k2] = c4_u.get(k2, 0.0) + lu
            c4_v[k2] = c4_v.get(k2, 0.0) + lv
            for k in range(2 * N2):
                tu = tv = 0.0
                trp = (i, j, k)
                for p0, p1, p2 in perms3:
                    a, b, c = trp[p0], trp[p1], trp[p2]
                    if a < N2:
                        tu += trHEE[a, b, c]
                        if a == 0: tv += trH0 * trEE[b, c].real
                tu *= 2.0; tv *= 2.0
                k3 = tuple(sorted([gtype(i), gtype(j), gtype(k)]))
                c3_uu[k3] = c3_uu.get(k3, 0.0) + tu * tu
                c3_uv[k3] = c3_uv.get(k3, 0.0) + 2 * tu * tv
                c3_vv[k3] = c3_vv.get(k3, 0.0) + tv * tv
    exp_c3 = {
        ("R","R","R"): (3*(Nf**2-1)*(Nf**2-4)/Nf, 0, 0),
        ("I","I","R"): (Nf*(Nf**2-1), 0, 0),
        ("R","R","S"): (18*(Nf**2-1)/Nf, 12*(Nf**2-1), 2*Nf*(Nf**2-1)),
        ("I","I","S"): (2*Nf, 4*Nf**2, 2*Nf**3),
        ("S","S","S"): (6/Nf, 12, 6*Nf),
    }
    exp_c4 = {
        ("R","R"): ((Nf**2-1)*(2*Nf**2-3)/(4*Nf), (Nf**2-1)*(Nf**2+1)/4),
        ("I","I"): (Nf*(2*Nf**2+1)/4, Nf**2*(Nf**2+2)/4),
        ("I","R"): (Nf*(Nf**2-1), Nf**2*(Nf**2-1)/2),
        ("R","S"): (3*(Nf**2-1)/(2*Nf), (Nf**2-1)/2),
        ("I","S"): (Nf/2, Nf**2/2),
        ("S","S"): (3/(4*Nf), 3/4),
    }
    e3 = max(max(abs(c3_uu.get(k,0)/12 - a), abs(c3_uv.get(k,0)/12 - b), abs(c3_vv.get(k,0)/12 - c)) for k, (a,b,c) in exp_c3.items())
    e4 = max(max(abs(c4_u.get(k,0)/8 - a), abs(c4_v.get(k,0)/8 - b)) for k, (a,b) in exp_c4.items())
    return e3, e4


e3_3, e4_3 = verify_martin_contractions(3)
e3_4, e4_4 = verify_martin_contractions(4)
assert max(e3_3, e4_3, e3_4, e4_4) < 1e-11
print(f"  Direct Martin tensor contractions verified (Nf=3,4): max_err = {max(e3_3, e4_3, e3_4, e4_4):.2e}")

# 4b. Veneziano limit match against Steudtner (2402.16950) Eqs. (3.23)-(3.25)
def aw_steudtner_vl(ag, ay, au, av, eps, z0):
    c = 5.5 + eps
    aF, aI, aR = c * ay, 2 * (au + av), 2 * (3 * au + av)
    LF, LI, LR = math.log(aF / z0), math.log(aI / z0), math.log(aR / z0)
    PRF, PIF, PRI = Phi_exact(aR / (4 * aF)), Phi_exact(aI / (4 * aF)), Phi_exact(aR / (4 * aI))
    aw0 = au + av
    aw1 = (au + av)**2 * (LI - 1.5) + (3 * au + av)**2 * (LR - 1.5) - c * ay**2 * (LF - 1.5)
    aw2 = (
        c**2 * (4 * PRF - (3 - LF)**2) * ay**3 + c * (9 - 8 * LF + 3 * LF**2) * ay**2 * ag
        - 2 * c * (9 + 4 * LF - LI - 15 * LR + LF * (LI + 9 * LR - 5 * LF)) * ay**2 * au
        - 2 * c * (2 + 2 * LF - LI - 5 * LR + LF * (LI + 3 * LR - 2 * LF)) * ay**2 * av
        - 2 * c * ((au + av) * PIF + 2 * (3 * au + av) * PRF) * ay**2
        + (50 - 10 * LF**2 + 2 * (LF - 2) * (9 * LR + LI) + PIF + 9 * PRF) * ay * au**2
        + (10 - 2 * LF**2 + 2 * (LF - 2) * (LR + LI) + PIF + PRF) * ay * av**2
        + (40 - 8 * LF**2 + 4 * (LF - 2) * (3 * LR + LI) + 2 * PIF + 6 * PRF) * ay * au * av
        + (192 - 243 * S2_EXACT - PRI - 24 * LI - 168 * LR + LI**2 + 18 * LI * LR + 45 * LR**2) * au**3
        + (108 - 81 * S2_EXACT - 3 * PRI - 40 * LI - 104 * LR + 6 * LI**2 + 24 * LI * LR + 30 * LR**2) * au**2 * av
        + 4 * (2 - LI - LR) * (3 - LI - 2 * LR) * au * av**2 + (2 - LI - LR)**2 * av**3
    )
    return aw0, aw1, aw2


vl_diff = max(abs(a - b) for a, b in zip(alpha_w_exact(0.07, 0.04, 0.03, -0.01, 0.1, 0.0, 0.0, 0.2), aw_steudtner_vl(0.07, 0.04, 0.03, -0.01, 0.1, 0.2)))
assert vl_diff < 1e-14
print(f"  Veneziano limit vs Steudtner (2402.16950) Eqs. (3.23)-(3.25): max|diff| = {vl_diff:.2e}")

# 4c. Exact finite-(Nc, Nf) 1-loop & 2-loop Callan-Symanzik invariance check!
loop_arrs = {(key, L): poly_to_fast_arrays({k: v for k, v in rg.polys[key].items() if k[IH] == L})
             for key in rg.beta_keys + ["anom[scalar]"] for L in (1, 2)}


def rich_d(f, h=1e-4):
    d1 = (f(h) - f(-h)) / (2 * h)
    d2 = (f(h / 2) - f(-h / 2)) / h
    return (4 * d2 - d1) / 3.0


max_cs1 = max_cs2 = 0.0
for Nc, Nf in [(2, 1), (3, 2), (2, 3), (3, 5), (5, 28), (7, 39), (100, 555)]:
    ep, rc, rf = Nf / Nc - 5.5, 1.0 / (Nc * Nc), 1.0 / (Nf * Nf)
    ag, ay, au, av, z0 = 0.08, 0.05, 0.04, -0.015, 0.17
    aw0, aw1, aw2 = alpha_w_exact(ag, ay, au, av, ep, rc, rf, z0)
    daw1_z = rich_d(lambda t: alpha_w_exact(ag, ay, au, av, ep, rc, rf, z0 * math.exp(t))[1])
    daw2_z = rich_d(lambda t: alpha_w_exact(ag, ay, au, av, ep, rc, rf, z0 * math.exp(t))[2])
    vals = [ag, ay, au, av]
    daw1_a = [rich_d(lambda d, k=k: alpha_w_exact(*[vals[m] + (d if m == k else 0.0) for m in range(4)], ep, rc, rf, z0)[1], h=1e-5) for k in range(4)]
    b1 = [eval_fast(loop_arrs[(k, 1)], ag, ay, au, av, ep, rc, rf) for k in rg.beta_keys]
    b2 = [eval_fast(loop_arrs[(k, 2)], ag, ay, au, av, ep, rc, rf) for k in rg.beta_keys]
    g1 = eval_fast(loop_arrs[("anom[scalar]", 1)], ag, ay, au, av, ep, rc, rf)
    g2 = eval_fast(loop_arrs[("anom[scalar]", 2)], ag, ay, au, av, ep, rc, rf)
    cs1 = -2 * g1 * aw0 + daw1_z + 0.5 * (b1[2] + b1[3])
    cs2 = -2 * g2 * aw0 - 2 * g1 * aw1 + daw2_z + g1 * daw1_z + 0.5 * sum(b1[k] * daw1_a[k] for k in range(4)) + 0.5 * (b2[2] + b2[3])
    max_cs1, max_cs2 = max(max_cs1, abs(cs1)), max(max_cs2, abs(cs2))
assert max_cs1 < 1e-13 and max_cs2 < 1e-13
print(f"  Finite-(Nc, Nf) 1L & 2L Callan-Symanzik (7 pairs incl. (2,1)..(5,28)): max|CS1|={max_cs1:.2e}, max|CS2|={max_cs2:.2e}")

# 4d. Exact O(eps^3) conformal expansion of 2-loop effective potential at Nc=inf, 7, 6, 5
def extract_aw_series(Nc):
    a_s, gH_s = solve_conformal_series(Nc, max_order=3)
    rc = 0.0 if np.isinf(Nc) else 1.0 / (Nc * Nc)
    c1 = a_s[2][1] + a_s[3][1]
    eg = np.array([2e-4, 4e-4, 6e-4, 8e-4, 10e-4, 12e-4])
    V = np.vander(eg, increasing=True)
    Lp = np.array([-1.0, 0.0, 1.0])
    VL = np.vander(Lp, increasing=True)
    res = {}
    for mL in (0, 1, 2):
        Av, Bv = [], []
        for Lez in Lp:
            y = []
            for e in eg:
                z0 = e * math.exp(-Lez)
                ag, ay, au, av = [a_s[i][1]*e + a_s[i][2]*e**2 + a_s[i][3]*e**3 for i in range(4)]
                rf = 0.0 if rc == 0.0 else 1.0 / ((Nc * (5.5 + e)) ** 2)
                w0, w1, w2 = alpha_w_exact(ag, ay, au, av, e, rc, rf, z0)
                val = w0 if mL == 0 else (w0 + w1 if mL == 1 else w0 + w1 + w2)
                y.append((val - c1 * e) / (e * e))
            coef = np.linalg.solve(V, y)
            Av.append(coef[0]); Bv.append(coef[1])
        ac, bc = np.linalg.solve(VL, Av), np.linalg.solve(VL, Bv)
        res[mL] = (c1, ac[0], ac[1], bc[0], bc[1], bc[2])
    c1_, a0, a1, b0, b1, b2 = res[2]
    g1, g2 = gH_s[1], gH_s[2]
    cs_err = max(abs(a1 + 2*g1*c1_), abs(b1 + 2*g1*a0 + 2*(g2 - g1**2)*c1_), abs(b2 - 2*g1**2*c1_))
    assert cs_err < 1e-8
    return res, a_s, cs_err


def first_pos_zero(fn, e_max=0.45):
    g = np.linspace(1e-4, e_max, 1500)
    v = [fn(x) for x in g]
    for i in range(len(g) - 1):
        if np.isfinite(v[i]) and np.isfinite(v[i + 1]) and v[i] > 0 and v[i + 1] <= 0 and abs(v[i] - v[i + 1]) < 1.0:
            return brentq(fn, g[i], g[i + 1])
    return np.nan


aw_series_map = {}
for Nc in [np.inf, 7, 6, 5]:
    res, a_s, cs_err = extract_aw_series(Nc)
    aw_series_map[Nc] = (res, a_s)
    c1_, a0, a1, b0, b1, b2 = res[2]
    aR_f = lambda e, a_s=a_s: 2.0 * (3.0 * (a_s[2][1]*e + a_s[2][2]*e**2 + a_s[2][3]*e**3) + (a_s[3][1]*e + a_s[3][2]*e**2 + a_s[3][3]*e**3))
    aF_f = lambda e, a_s=a_s: (5.5 + e) * (a_s[1][1]*e + a_s[1][2]*e**2 + a_s[1][3]*e**3)
    e0_cl = first_pos_zero(lambda e, r=res[0]: r[0]*e + r[1]*e**2 + r[3]*e**3)
    e2_R = first_pos_zero(lambda e: c1_*e + (a0 + a1*math.log(e/aR_f(e)))*e**2 + (b0 + b1*math.log(e/aR_f(e)) + b2*math.log(e/aR_f(e))**2)*e**3)
    e2_F = first_pos_zero(lambda e: c1_*e + (a0 + a1*math.log(e/aF_f(e)))*e**2 + (b0 + b1*math.log(e/aF_f(e)) + b2*math.log(e/aF_f(e))**2)*e**3)
    p21_R = first_pos_zero(lambda e: c1_*e + ((a0+a1*math.log(e/aR_f(e)))**2 * e**2)/((a0+a1*math.log(e/aR_f(e))) - (b0+b1*math.log(e/aR_f(e))+b2*math.log(e/aR_f(e))**2)*e))
    p21_F = first_pos_zero(lambda e: c1_*e + ((a0+a1*math.log(e/aF_f(e)))**2 * e**2)/((a0+a1*math.log(e/aF_f(e))) - (b0+b1*math.log(e/aF_f(e))+b2*math.log(e/aF_f(e))**2)*e))
    # [1/2]-Pade on couplings -> exact finite-(Nc, Nf) 2-loop Veff
    rc = 0.0 if np.isinf(Nc) else 1.0 / (Nc * Nc)
    def p12_val(e, mode, a_s=a_s, rc=rc, Nc=Nc):
        ag, ay, au, av = [(a_s[i][1]**3 * e)/(a_s[i][1]**2 + a_s[i][2]**2*e**2 - a_s[i][1]*e*(a_s[i][2]+a_s[i][3]*e)) for i in range(4)]
        rf = 0.0 if rc == 0.0 else 1.0 / ((Nc * (5.5 + e)) ** 2)
        z0 = 2*(3*au+av) if mode == "R" else (5.5+e)*ay
        return sum(alpha_w_exact_softened(ag, ay, au, av, e, rc, rf, z0))
    p12_R = first_pos_zero(lambda e: p12_val(e, "R"), 0.14)
    p12_F = first_pos_zero(lambda e: p12_val(e, "F"), 0.14)
    lbl = "inf" if np.isinf(Nc) else str(int(Nc))
    print(f"  Nc={lbl:>3} (CS log err={cs_err:.1e}): tree={e0_cl:.6f}, 2L exp=[{min(e2_R,e2_F):.6f},{max(e2_R,e2_F):.6f}], 2L [2/1]=[{min(p21_R,p21_F):.6f},{max(p21_R,p21_F):.6f}], [1/2]-couplings=[{min(p12_R,p12_F):.6f},{max(p12_R,p12_F):.6f}]")

res5, _ = aw_series_map[5]
c1_5, a0_5, a1_5, b0_5, b1_5, b2_5 = res5[2]
print(f"  Nc=5 2L conformal series: {c1_5:+.8f}*e + ({a0_5:+.8f} {a1_5:+.8f}*L)*e^2 + ({b0_5:+.8f} {b1_5:+.8f}*L {b2_5:+.8f}*L^2)*e^3")
# Conformal alpha_w^(0,1,2) evaluated at SU(5), Nf=28 (eps=0.1) across z0 in [aR*, aF*]
ag5_c, ay5_c, au5_c, av5_c = [a_s5[i][1]*0.1 + a_s5[i][2]*0.01 + a_s5[i][3]*0.001 for i in range(4)]
aR5_c, aF5_c = 2*(3*au5_c+av5_c), 5.6*ay5_c
LR5_c, LF5_c = math.log(0.1/aR5_c), math.log(0.1/aF5_c)
ev_aw_c = lambda tup, L: tup[0]*0.1 + (tup[1]+tup[2]*L)*0.01 + (tup[3]+tup[4]*L+tup[5]*L**2)*0.001
aw0_5c = ev_aw_c(res5[0], 0.0)
aw1_5c = (ev_aw_c(res5[1], LR5_c), ev_aw_c(res5[1], LF5_c))
aw2_5c = (ev_aw_c(res5[2], LR5_c), ev_aw_c(res5[2], LF5_c))
assert aw2_5c[0] > aw0_5c > 0.0 and aw2_5c[1] > aw1_5c[0] and aw2_5c[1] < aw1_5c[1]
assert (aw2_5c[1] - aw2_5c[0]) < 0.25 * (aw1_5c[1] - aw1_5c[0])
_, w1_ex, w2_ex = alpha_w_exact(ag5_c, ay5_c, au5_c, av5_c, 0.1, 1/25, 1/784, 0.1)
_, w1_vl, w2_vl = alpha_w_exact(ag5_c, ay5_c, au5_c, av5_c, 0.1, 0.0, 0.0, 0.1)
print(f"  Conformal aw(5,28) for z0 in [aR*={aR5_c:.5f}, aF*={aF5_c:.5f}]: 0L={aw0_5c:+.6f}, 1L=[{aw1_5c[0]:+.6f},{aw1_5c[1]:+.6f}], 2L=[{aw2_5c[0]:+.6f},{aw2_5c[1]:+.6f}]")
print(f"  Direct finite-N Veff shift at (5,28), z0=0.1 (correcting #11330 Thm 3 m_S^2=m_R^2 claim): 1L={100*(w1_ex-w1_vl)/abs(w1_vl):+.2f}%, 2L={100*(w2_ex-w2_vl)/abs(w2_vl):+.2f}%")
# Direct MS-bar 433 2-loop stability bound across Nc = inf, 7, 6, 5 (refined by bracketed brentq!)
for Nc in [np.inf, 7, 6, 5]:
    a_s_n, _ = solve_conformal_series(Nc, max_order=3)
    rc = 0.0 if np.isinf(Nc) else 1.0 / (Nc * Nc)
    e0 = 0.002
    a = np.array([a_s_n[i][1]*e0 + a_s_n[i][2]*e0**2 + a_s_n[i][3]*e0**3 for i in range(4)])
    pts = []
    for e in np.linspace(e0, 0.12, 400):
        ok = True
        for _ in range(15):
            F = rg.red_betas(a, e, Nc)
            if np.linalg.norm(F) < 1e-13: break
            try: da = np.linalg.solve(rg.red_jacobian(a, e, Nc), F)
            except np.linalg.LinAlgError: ok = False; break
            a = a - da
            if np.linalg.norm(da) > 0.2: ok = False; break
        if not ok or np.linalg.norm(rg.red_betas(a, e, Nc)) > 1e-10: break
        eigs = np.linalg.eigvals(rg.jacobian(a, e, Nc))
        if np.any(np.abs(eigs.imag) > 1e-8) or np.sum(eigs.real < 0) != 1: break
        pts.append((e, a.copy()))
    def cross_433(mode, L):
        vals = []
        for e, av_ in pts:
            rf = 0.0 if rc == 0.0 else 1.0/((Nc*(5.5+e))**2)
            z0 = 2*(3*av_[2]+av_[3]) if mode=="R" else (5.5+e)*av_[1]
            w0, w1, w2 = alpha_w_exact_softened(av_[0], av_[1], av_[2], av_[3], e, rc, rf, z0)
            vals.append(w0 if L==0 else (w0+w1 if L==1 else w0+w1+w2))
        for i in range(len(pts)-1):
            if np.isfinite(vals[i]) and np.isfinite(vals[i+1]) and vals[i] > 0 and vals[i+1] <= 0:
                a_seed = pts[i][1].copy()
                def _eval_at_e(e_val):
                    av_l = a_seed.copy()
                    for _ in range(15):
                        Fv = rg.red_betas(av_l, e_val, Nc)
                        if np.linalg.norm(Fv) < 1e-14: break
                        av_l -= np.linalg.solve(rg.red_jacobian(av_l, e_val, Nc), Fv)
                    rf_l = 0.0 if rc == 0.0 else 1.0/((Nc*(5.5+e_val))**2)
                    z0_l = 2*(3*av_l[2]+av_l[3]) if mode=="R" else (5.5+e_val)*av_l[1]
                    w0_l, w1_l, w2_l = alpha_w_exact_softened(av_l[0], av_l[1], av_l[2], av_l[3], e_val, rc, rf_l, z0_l)
                    return w0_l if L==0 else (w0_l+w1_l if L==1 else w0_l+w1_l+w2_l)
                return brentq(_eval_at_e, pts[i][0], pts[i+1][0], xtol=1e-9)
        return np.nan
    r0, r2R, r2F = cross_433("R", 0), cross_433("R", 2), cross_433("F", 2)
    lbl = "inf" if np.isinf(Nc) else str(int(Nc))
    print(f"  Direct MS-bar 433 stability (Nc={lbl:>3}): tree={r0:.5f}, 2L=[{min(r2R,r2F):.5f}, {max(r2R,r2F):.5f}]")
    if Nc == 5:
        assert abs(0.5*(r2R+r2F) - 0.06840) < 2e-4
    if np.isinf(Nc):
        assert abs(0.5*(r2R+r2F) - 0.10114) < 2e-4

# 4e. Exact multi-direction rank-k (k=1..28) 1-loop stability at SU(5), Nf=28
ag5, ay5, au5, av5 = [a_s5[i][1]*0.1 + a_s5[i][2]*0.01 + a_s5[i][3]*0.001 for i in range(4)]
bu1_v = eval_fast(loop_arrs[("beta[alu]", 1)], ag5, ay5, au5, av5, 0.1, 1/25, 1/784)
bv1_v = eval_fast(loop_arrs[("beta[alv]", 1)], ag5, ay5, au5, av5, 0.1, 1/25, 1/784)
gH1_v = eval_fast(loop_arrs[("anom[scalar]", 1)], ag5, ay5, au5, av5, 0.1, 1/25, 1/784)


def aw_rank_k_1L(k, z0=0.1):
    Nf, Nc = 28, 5
    x, c = k / float(Nf), float(Nf) / float(Nc)
    aw0 = au5 / x + av5
    f1 = lambda m2: 0j if abs(m2) < 1e-15 else (m2*m2*(math.log(m2/z0)-1.5) if m2 > 0 else m2*m2*(math.log(abs(m2)/z0)-1.5 - 1j*math.pi))
    S = f1(6*(au5+x*av5)/x) + (k*k-1)*f1(2*(3*au5+x*av5)/x) + (k*k+4*k*(Nf-k))*f1(2*(au5+x*av5)/x) + 2*(Nf-k)**2*f1(2*av5)
    F = 2 * Nc * k * f1(c * ay5 / x)
    return aw0, (0.25 / (Nf * Nf)) * S - (0.5 / (Nf * Nf)) * F


rk_vals = []
max_rk_cs = 0.0
for k in range(1, 29):
    w0, w1 = aw_rank_k_1L(k, 0.1)
    _, w1p = aw_rank_k_1L(k, 0.1 * math.exp(1e-6))
    _, w1m = aw_rank_k_1L(k, 0.1 * math.exp(-1e-6))
    cs1_k = -2 * gH1_v * w0 + (w1p.real - w1m.real) / 2e-6 + 0.5 * (bu1_v / (k / 28.0) + bv1_v)
    max_rk_cs = max(max_rk_cs, abs(cs1_k))
    rk_vals.append((k, w0, w0 + w1.real, w1.imag))
assert max_rk_cs < 1e-9
assert all(rk_vals[i][2] > rk_vals[i + 1][2] for i in range(27))
assert rk_vals[-1][2] > 0 and abs(rk_vals[-1][3]) == 0.0
print(f"  Multi-direction rank-k (k=1..28) 1L stability: max|CS1_k|={max_rk_cs:.2e}, strictly decreasing to unique global min k=28 (aw1L={rk_vals[-1][2]:+.6f}, k=1={rk_vals[0][2]:+.6f})")

# ==============================================================================
# THEOREM 5: UNFITTED Nc=5 SPECTRUM, DIM-3 OPERATORS, BOREL-PADE & ERRATUM
# ==============================================================================
print("\n[THEOREM 5] Unfitted Nc=5 Spectrum (Cauchy-FFT), Borel-Pade & 2307/2312 Erratum")


# Exact symbolic inversion over Q(sqrt(23))[zeta_3] (zero floating-point approximation!)
class _QS23:
    def __init__(self, a, b=0, c=0, d=0):
        self.a, self.b, self.c, self.d = Fraction(a), Fraction(b), Fraction(c), Fraction(d)
    def __add__(self, o):
        return _QS23(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)
    def __sub__(self, o):
        return _QS23(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)
    def __neg__(self):
        return _QS23(-self.a, -self.b, -self.c, -self.d)
    def __mul__(self, o):
        assert (self.c == 0 and self.d == 0) or (o.c == 0 and o.d == 0)
        return _QS23(
            self.a * o.a + 23 * self.b * o.b, self.a * o.b + self.b * o.a,
            self.a * o.c + 23 * self.b * o.d + self.c * o.a + 23 * self.d * o.b,
            self.a * o.d + self.b * o.c + self.c * o.b + self.d * o.a,
        )
    def inv_noz3(self):
        assert self.c == 0 and self.d == 0
        den = self.a * self.a - 23 * self.b * self.b
        return _QS23(self.a / den, -self.b / den)


def _exact_vl_ay3():
    N = 5
    def smul(x, y):
        out = [_QS23(0)] * (N + 1)
        for i in range(N + 1):
            for j in range(N + 1 - i):
                out[i + j] = out[i + j] + x[i] * y[j]
        return out
    def spow(x, n):
        r = [_QS23(1)] + [_QS23(0)] * N; b = list(x)
        while n > 0:
            if n & 1: r = smul(r, b)
            b = smul(b, b); n >>= 1
        return r
    ep_s = [_QS23(0), _QS23(1)] + [_QS23(0)] * (N - 1)
    rp_vl = []
    for idx in (0, 1, 2):
        d = {}
        for k, v in rg.red_polys[idx].items():
            if k[5] == 0 and k[6] == 0 and k[8] == 0:
                mk = (k[0], k[1], k[2], k[4])
                d[mk] = d.get(mk, _QS23(0)) + (_QS23(v) if k[9] == 0 else _QS23(0, 0, v, 0))
        rp_vl.append(d)
    def ev_ps(poly, a_s):
        vs = [a_s[0], a_s[1], a_s[2], ep_s]
        pows = [[spow(vs[j], e) for e in range(5)] for j in range(4)]
        tot = [_QS23(0)] * (N + 1)
        for mk, c in poly.items():
            t = [c] + [_QS23(0)] * N
            for j in range(4):
                if mk[j] > 0: t = smul(t, pows[j][mk[j]])
            tot = [tot[i] + t[i] for i in range(N + 1)]
        return tot
    a_s = [[_QS23(0)] * (N + 1) for _ in range(3)]
    a_s[0][1], a_s[1][1], a_s[2][1] = _QS23(Fraction(26, 57)), _QS23(Fraction(4, 19)), _QS23(Fraction(-1, 19), Fraction(1, 19))
    r0 = [ev_ps(rp_vl[i], a_s) for i in range(3)]
    J1 = [[_QS23(0)] * 3 for _ in range(3)]
    for j in range(3):
        da = [list(s) for s in a_s]; da[j][2] = _QS23(1)
        rp = [ev_ps(rp_vl[i], da) for i in range(3)]
        J1[0][j], J1[1][j], J1[2][j] = rp[0][2] - r0[0][2], rp[1][2] - r0[1][2], rp[2][3] - r0[2][3]
    def solve3(M, rhs):
        A = [[M[i][j] for j in range(3)] + [rhs[i]] for i in range(3)]
        for col in range(3):
            invp = A[col][col].inv_noz3()
            for r_ in range(col + 1, 3):
                fac = A[r_][col] * invp
                for c_ in range(col, 4): A[r_][c_] = A[r_][c_] - fac * A[col][c_]
        x = [_QS23(0)] * 3
        for r_ in range(2, -1, -1):
            s = A[r_][3]
            for c_ in range(r_ + 1, 3): s = s - A[r_][c_] * x[c_]
            x[r_] = s * A[r_][r_].inv_noz3()
        return x
    for n in (2, 3):
        rv = [ev_ps(rp_vl[i], a_s) for i in range(3)]
        cn = solve3(J1, [-rv[0][n], -rv[1][n], -rv[2][n + 1]])
        for i in range(3): a_s[i][n] = cn[i]
    return a_s[1][3]


ay3_sym = _exact_vl_ay3()
assert ay3_sym.a == Fraction(2893213181, 44569782) and ay3_sym.b == Fraction(-580847448, 44569782)
assert ay3_sym.c == Fraction(29734848, 44569782) and ay3_sym.d == 0
ay3_exact = (2893213181.0 - 580847448.0 * math.sqrt(23.0) + 29734848.0 * ZETA3) / 44569782.0
assert abs(a_sVL[1][3] - ay3_exact) < 1e-12
print(f"  2307 Eq.(29) / 2312 Eq.(40) erratum: exact symbolic VL ay^(3) = {ay3_exact:.12f} (float diff={abs(a_sVL[1][3]-ay3_exact):.2e}, printed 3.322!)")

# Cauchy-FFT exact 14-digit series for th1..th4, gH, gm2, dim3[0..3] at Nc=5
def cauchy_fft_spectrum(Nc, a_s):
    r, M = 0.004, 64
    rc = 0.0 if np.isinf(Nc) else 1.0 / (Nc * Nc)
    cvars = ("alg", "aly", "alu", "alv")
    Jb_p = [[poly_diff(rg.polys[k], v) for v in cvars] for k in rg.beta_keys]
    Jr_p = [[poly_diff(rg.red_polys[i], v) for v in cvars] for i in range(4)]
    gmat_p = {(i, j): (rg.polys[f"gamma{i}{j}"], rg.sqrtaly_pow[f"gamma{i}{j}"]) for i in range(1, 5) for j in range(1, 5) if f"gamma{i}{j}" in rg.polys}

    def ev_c(poly, a, ep, rc, rf):
        s = 0.0j
        for k, v in poly.items():
            if k[8] != 0: continue
            s += float(v) * (ZETA3 ** k[9]) * (a[0]**k[0]) * (a[1]**k[1]) * (a[2]**k[2]) * (a[3]**k[3]) * (ep**k[4]) * (rc**k[5]) * (rf**k[6])
        return s

    thetas = np.linspace(0, 2 * math.pi, M, endpoint=False)
    th_v = np.zeros((M, 4), dtype=np.complex128)
    gH_v = np.zeros(M, dtype=np.complex128)
    gm2_v = np.zeros(M, dtype=np.complex128)
    d3_v = np.zeros((M, 4), dtype=np.complex128)
    prev_th = prev_d3 = None
    for m, phi in enumerate(thetas):
        ep = r * np.exp(1j * phi)
        rf = 0.0 if rc == 0.0 else 1.0 / ((Nc * (5.5 + ep)) ** 2)
        a = np.array([sum(a_s[i][n] * (ep**n) for n in range(1, 5)) for i in range(4)], dtype=np.complex128)
        for _ in range(12):
            F = np.array([ev_c(rg.red_polys[i], a, ep, rc, rf) for i in range(4)])
            if np.linalg.norm(F) < 1e-15: break
            Jr = np.array([[ev_c(Jr_p[i][j], a, ep, rc, rf) for j in range(4)] for i in range(4)])
            a -= np.linalg.solve(Jr, F)
        J = np.array([[ev_c(Jb_p[i][j], a, ep, rc, rf) for j in range(4)] for i in range(4)])
        eigs = np.linalg.eigvals(J) / ep
        if prev_th is None:
            eigs = eigs[np.argsort(eigs.real)]
        else:
            matched, used = np.zeros(4, dtype=np.complex128), set()
            for idx_p in range(4):
                best = min((k for k in range(4) if k not in used), key=lambda k: abs(eigs[k] - prev_th[idx_p]))
                matched[idx_p] = eigs[best]; used.add(best)
            eigs = matched
        prev_th = eigs; th_v[m] = eigs * ep
        gH_v[m] = ev_c(rg.polys["anom[scalar]"], a, ep, rc, rf)
        gm2_v[m] = ev_c(rg.polys["anom[mm]"], a, ep, rc, rf)
        Md3 = np.zeros((4, 4), dtype=np.complex128)
        for (i, j), (p, psq) in gmat_p.items():
            Md3[i - 1, j - 1] = ev_c(p, a, ep, rc, rf) * (a[1] ** (0.5 * psq))
        d3e = np.linalg.eigvals(Md3) / ep
        if prev_d3 is None:
            d3e = d3e[np.argsort(d3e.real)]
        else:
            matched, used = np.zeros(4, dtype=np.complex128), set()
            for idx_p in range(4):
                best = min((k for k in range(4) if k not in used), key=lambda k: abs(d3e[k] - prev_d3[idx_p]))
                matched[idx_p] = d3e[best]; used.add(best)
            d3e = matched
        prev_d3 = d3e; d3_v[m] = d3e * ep
    cf = lambda arr, nm: [float(np.mean(arr * np.exp(-1j * n * thetas)).real) / (r ** n) for n in range(nm + 1)]
    return [cf(th_v[:, i], 4) for i in range(4)], cf(gH_v, 3), cf(gm2_v, 3), [cf(d3_v[:, i], 3) for i in range(4)]


th5, gH5, gm2_5, d3_5 = cauchy_fft_spectrum(5, a_s5)
assert max(abs(d3_5[0][k] + gH5[k]) for k in (1, 2, 3)) < 1e-10
assert max(abs(d3_5[1][k] - gH5[k]) for k in (1, 2, 3)) < 1e-10
print(f"  ag*(Nc=5) = {a_s5[0][1]:+.10f}*e + {a_s5[0][2]:+.10f}*e^2 + {a_s5[0][3]:+.10f}*e^3")
print(f"  ay*(Nc=5) = {a_s5[1][1]:+.10f}*e + {a_s5[1][2]:+.10f}*e^2 + {a_s5[1][3]:+.10f}*e^3")
print(f"  au*(Nc=5) = {a_s5[2][1]:+.10f}*e + {a_s5[2][2]:+.10f}*e^2 + {a_s5[2][3]:+.10f}*e^3")
print(f"  av*(Nc=5) = {a_s5[3][1]:+.10f}*e + {a_s5[3][2]:+.10f}*e^2 + {a_s5[3][3]:+.10f}*e^3")
print(f"  th1(Nc=5) = {th5[0][2]:+.10f}*e^2 + {th5[0][3]:+.10f}*e^3 + {th5[0][4]:+.10f}*e^4")
print(f"  th2,3,4   = {[round(th5[i][1],6) for i in (1,2,3)]}*e + {[round(th5[i][2],6) for i in (1,2,3)]}*e^2 + {[round(th5[i][3],6) for i in (1,2,3)]}*e^3")
print(f"  gH*, gm2* = ({gH5[1]:.7f}, {gH5[2]:.7f}, {gH5[3]:.7f}) | ({gm2_5[1]:.7f}, {gm2_5[2]:.7f}, {gm2_5[3]:.7f})")
print(f"  dim-3 g4*, g3* = ({d3_5[2][1]:.7f}, {d3_5[2][2]:.7f}, {d3_5[2][3]:.7f}) | ({d3_5[3][1]:.7f}, {d3_5[3][2]:.7f}, {d3_5[3][3]:.7f})  (EOM residual < 1e-10)")

# Scaling dimensions & Borel-Pade [1/1] at SU(5), Nf=28 (eps=0.1)
ep = 0.1
dH = 1.0 + gH5[1]*ep + gH5[2]*ep**2 + gH5[3]*ep**3
dm2 = 2.0 + gm2_5[1]*ep + gm2_5[2]*ep**2 + gm2_5[3]*ep**3
dO3a = 3.0 + d3_5[2][1]*ep + d3_5[2][2]*ep**2 + d3_5[2][3]*ep**3
dO3b = 3.0 + d3_5[3][1]*ep + d3_5[3][2]*ep**2 + d3_5[3][3]*ep**3
th1_01 = th5[0][2]*ep**2 + th5[0][3]*ep**3 + th5[0][4]*ep**4
eps_mer_exp = (-th5[0][3] + math.sqrt(th5[0][3]**2 - 4*th5[0][2]*th5[0][4])) / (2 * th5[0][4])
eps_mer_p31 = th5[0][2]*th5[0][3] / (th5[0][2]*th5[0][4] - th5[0][3]**2)
assert dH > 1.0 and dm2 > 1.0 and dO3a > 1.0 and dO3b > 1.0 and th1_01 < 0.0
print(f"  Unitarity & scaling dims at (5,28): Delta_H={dH:.6f}, Delta_HdagH={dm2:.6f}, Delta_O3=({dO3a:.6f}, {dO3b:.6f}), th1={th1_01:+.6f}")
print(f"  th1 zeros: strict exp = {eps_mer_exp:.6f}, [3/1] Pade = {eps_mer_p31:.6f} (pole={th5[0][3]/th5[0][4]:.6f})")

def borel_pade_11(c1, c2, c3, e):
    p = c3 / (2.0 * c2)
    R = 2.0 * c2 * c2 / c3
    A = c1 - R
    z = 1.0 / (p * e)
    val = A * e + R * e * (z * math.exp(-z) * float(expi(z)))
    amb = math.pi * abs(R / p) * math.exp(-z) if p > 0 else 0.0
    return val, amb, 1.0 / p

aR5, aF5 = 2*(3*au5+av5), 5.6*ay5
LR5, LF5 = math.log(0.1 / aR5), math.log(0.1 / aF5)
for nm, (c1, c2, c3), fac in [
    ("aw0(5,28)", (a_s5[2][1]+a_s5[3][1], a_s5[2][2]+a_s5[3][2], a_s5[2][3]+a_s5[3][3]), 1.0),
    ("aw2L(z0=aR*)", (c1_5, a0_5+a1_5*LR5, b0_5+b1_5*LR5+b2_5*LR5**2), 1.0),
    ("aw2L(z0=aF*)", (c1_5, a0_5+a1_5*LF5, b0_5+b1_5*LF5+b2_5*LF5**2), 1.0),
    ("th1(5,28)", (th5[0][2], th5[0][3], th5[0][4]), 0.1),
]:
    v, amb, tp = borel_pade_11(c1, c2, c3, 0.1)
    print(f"  Borel-Pade [1/1] {nm:13s}: {v*fac:+.6e} +- {amb*fac:.2e} (t_pole={tp:+.5f})")
lam5 = 73.0 / 95.0
print(f"  Natural tilde_eps = eps/(1 - 110/(19 Nc^2)): at Nc=5 factor=95/73={1/lam5:.6f}, tilde_eps(5,28)={0.1/lam5:.6f}")
print(f"    ag*(Nc=5) in tilde_eps: {a_s5[0][1]*lam5:.6f}*te + {a_s5[0][2]*lam5**2:.6f}*te^2 + {a_s5[0][3]*lam5**3:.6f}*te^3 (VL: {a_sVL[0][1]:.6f}, {a_sVL[0][2]:.6f}, {a_sVL[0][3]:.6f})")

# ==============================================================================
# THEOREM 6: EXACT FINITE-Nc 3-LOOP a-THEOREM, 2-LOOP c-ANOMALY & COLLIDER BOUNDS
# ==============================================================================
print("\n[THEOREM 6] Finite-Nc 3-Loop Delta a, 3-2-1 Osborn Integrability & 2-Loop c-Anomaly")


def delta_a_O3(Nc):
    a_s, _ = solve_conformal_series(Nc, max_order=3)
    rc = 0.0 if np.isinf(Nc) else 1.0 / (Nc * Nc)
    g1, g2, y1, y2 = a_s[0][1], a_s[0][2], a_s[1][1], a_s[1][2]
    cg = (1.0 - rc) / 8.0
    B10, B11, By0, By1, C10, C11, cy0, cy1, A0 = 25 - 11*rc, 26/3 - 2*rc, -60.5, -22.0, 13.0, 2.0, 121/96, 11/24, -4/3
    a1_e2, a1_e3 = cg * (4/3) * g1, cg * (4/3) * g2
    a2_e2 = 0.5*cg*B10*g1**2 + cg*By0*g1*y1 + 0.5*cy0*C10*y1**2
    a2_e3 = 0.5*cg*(A0*(4/3)+B11)*g1**2 + cg*B10*g1*g2 + cg*By1*g1*y1 + cg*By0*(g1*y2+g2*y1) + 0.5*(cy0*C11+cy1*C10)*y1**2 + cy0*C10*y1*y2
    assert abs(a1_e2 + 2*a2_e2) < 1e-14
    d2, d3 = (2/3)*a1_e2 + (1/3)*a2_e2, (2/3)*a1_e3 + (1/3)*a2_e3
    # Verify exact closed form d2(Nc) = 13*(1 - rc)/(342*(1 - 110/19 * rc))
    assert abs(d2 - 13*(1 - rc)/(342*(1 - (110/19)*rc))) < 1e-15
    return d2, d3


d2_vl, d3_vl = delta_a_O3(np.inf)
assert abs(d2_vl - 13/342) < 1e-15 and abs(d3_vl - (65201 - 11132*math.sqrt(23))/246924) < 1e-15
print(f"  VL Delta a vs 1712.05388 Eq.(63): d2={d2_vl:.12f} (err={abs(d2_vl-13/342):.1e}), d3={d3_vl:.12f} (err={abs(d3_vl-(65201-11132*math.sqrt(23))/246924):.1e})")

for Nc, Nf in [(5, 28), (7, 39), (6, 34), (10, 56)]:
    d2, d3 = delta_a_O3(Nc)
    ep_n = Nf / Nc - 5.5
    nv, nW, ns = Nc*Nc - 1, 2*Nc*Nf, 2*Nf*Nf
    a_free = (ns + 5.5*nW + 62*nv) / 360.0
    c_free = (ns + 3.0*nW + 12*nv) / 120.0
    da2, da3 = Nc*Nc * d2 * ep_n**2, Nc*Nc * (d2 * ep_n**2 + d3 * ep_n**3)
    a_s_n, _ = solve_conformal_series(Nc, max_order=1)
    c1_LO = -(2/9)*(1 - (7/16)*(Nf/Nc))*nv*(a_s_n[0][1]*ep_n) - (1/24)*(Nf*Nf)*(a_s_n[1][1]*ep_n)
    c_star = c_free + c1_LO
    ratio = (a_free + da3) / c_star
    assert da3 > 0 and (1/3) < ratio < (31/18)
    print(f"  SU({Nc}), Nf={Nf} (ep={ep_n:.5f}): d2={d2:.8f}, d3={d3:.8f} | (4pi)^2 Delta a (2L={da2:+.6e}, 3L={da3:+.6e}) | a_free={a_free:.5f}, c_free={c_free:.5f}, c_1={c1_LO:+.5f}, c*={c_star:.5f}, a*/c*={ratio:.6f} in [1/3, 31/18]")

# Verify 2-loop c-anomaly against Anselmi N=1 SQCD & Gross-Neveu, and prove 1712.05388 Eqs. (61)-(62) erratum
assert abs((-(2/9)*(1 - 7/4 - 3/2)*(1/6) - (1/48)*(4*3*(1/6))) - 1/24) < 1e-15
c1_vl_exact = -Fraction(2, 9)*(1 - Fraction(7, 16)*Fraction(11, 2))*Fraction(26, 57) - Fraction(1, 24)*Fraction(11, 2)**2*Fraction(12, 57)
assert c1_vl_exact == Fraction(-7, 57)
a_over_c_vl_1 = (Fraction(11, 120)*Fraction(211, 240) - Fraction(61, 120)*(Fraction(7, 30) + c1_vl_exact)) / Fraction(211, 240)**2
assert a_over_c_vl_1 == Fraction(26710, 845899)
print(f"  1712.05388 Eqs.(61)-(62) erratum: exact VL c_1/Nc^2 = {c1_vl_exact}*e (not +31/68), a*/c* = 122/211 + {a_over_c_vl_1}*e")

# Verify 3-2-1 Osborn curl integrability at Nc=5 & pure-QCD B_gg0 = -647/4 - 66*zeta(3)
def check_321_osborn(Nc):
    rc, rf0 = (0.0, 0.0) if np.isinf(Nc) else (1/(Nc*Nc), 4/(121*Nc*Nc))
    cg, cy0, A0 = (1-rc)/8, 121/96, -4/3
    def gp(key, L):
        out = {}
        for k, v in rg.polys[key].items():
            if k[IH]==L and k[4]==0 and k[8]==0:
                out[k[:4]] = out.get(k[:4], 0.0) + float(v)*(ZETA3**k[9])*(rc**k[5])*(rf0**k[6])
        return {k: v for k, v in out.items() if abs(v) > 1e-15}
    dv = lambda p, i, pw: {tuple(k[m]-(pw if m==i else 0) for m in range(4)): v for k, v in p.items()}
    df = lambda p, i: {tuple(k[m]-(1 if m==i else 0) for m in range(4)): v*k[i] for k, v in p.items() if k[i]>0}
    bg3, bg2, by2, by1, bu1, bv1 = gp("beta[alg]",3), gp("beta[alg]",2), gp("beta[aly]",2), gp("beta[aly]",1), gp("beta[alu]",1), gp("beta[alv]",1)
    Fg0 = {k: v*cg for k, v in dv(bg3,0,2).items()}
    for k, v in dv(bg2,0,1).items(): Fg0[k] = Fg0.get(k,0.0) + cg*A0*v
    Fy0 = {k: v*cy0 for k, v in dv(by2,1,1).items()}
    F0 = [Fg0, Fy0, {}, {}]
    ag_by1_y = {(k[0]+1,k[1],k[2],k[3]): v for k, v in dv(by1,1,1).items()}
    Pb = [[by1,{},{},{}], [{},{k:cy0*v for k,v in by1.items()},{},{}], [{},{k:cy0*v for k,v in ag_by1_y.items()},{},{}],
          [{},{},bu1,{}], [{},{},bv1,{}], [{},{},{},bu1], [{},{},{},bv1]]
    rows, rhs = [], []
    for I in range(4):
        for J in range(I+1, 4):
            dIFJ, dJFI = df(F0[J], I), df(F0[I], J)
            allk = set(dIFJ) | set(dJFI)
            for pi in range(7): allk |= set(df(Pb[pi][J], I)) | set(df(Pb[pi][I], J))
            for mk in sorted(allk):
                rhs.append(-(dIFJ.get(mk,0.0) - dJFI.get(mk,0.0)))
                rows.append([df(Pb[pi][J],I).get(mk,0.0) - df(Pb[pi][I],J).get(mk,0.0) for pi in range(7)])
    A_m, b_v = np.array(rows), np.array(rhs)
    sol, _, rank, _ = np.linalg.lstsq(A_m, b_v, rcond=None)
    res = float(np.max(np.abs(A_m @ sol - b_v)))
    assert res < 1e-12 and rank == 6
    assert abs(sol[4] - sol[5]) < 1e-12  # Automatic symmetry T_uv == T_vu!
    return res, sol[3], sol[4]

res_os5, tuu5, tuv5 = check_321_osborn(5)
res_osVL, tuuVL, _ = check_321_osborn(np.inf)
assert abs(tuuVL - 121/48) < 1e-12 and abs(tuv5 - 1/150) < 1e-12
print(f"  3-2-1 Osborn integrability (11 curl eqs): max_res(Nc=5)={res_os5:.2e}, T_uv=T_vu={tuv5:.8f} (=1/150), T_uu(VL)={tuuVL:.8f} (=121/48)")

# Verify pure-QCD 3-loop metric B_gg0 = -647/4 - 66*zeta(3) against Prochazka-Zwicky (1703.01239 Eq. (60))
B10, B11, B20, B21, B30 = 25.0, -26/3, 701/6, -53/3, -(14731/72 + 550*ZETA3)
q1 = (4/3)/B10
q2 = -(B11*q1 + B20*q1**2)/B10
q3 = -(B11*q2 + B21*q1**2 + 2*B20*q1*q2 + B30*q1**3)/B10
ag_s = np.array([0.0, q1, q2, q3, 0.0])
def sm5(x, y):
    o = np.zeros(5)
    for i in range(5):
        for j in range(5-i): o[i+j] += x[i]*y[j]
    return o
ag2_s, ag3_s = sm5(ag_s, ag_s), sm5(sm5(ag_s, ag_s), ag_s)
Bgg0_exact = -647/4 - 66*ZETA3
a1_q = (1/8)*sm5(np.array([0,-4/3,0,0,0]), ag_s)
a2_q = (1/16)*sm5(np.array([B10,B11,0,0,0]) + sm5(np.array([-4/3,10/3,0,0,0]), np.array([0,-4/3,0,0,0])), ag2_s)
a3_q = (1/24)*sm5(np.array([B20,B21,0,0,0]) + sm5(np.array([-4/3,10/3,0,0,0]), np.array([B10,B11,0,0,0])) + Bgg0_exact*np.array([0,-4/3,0,0,0]), ag3_s)
da_q = -((3/4)*a1_q + 0.5*a2_q + 0.25*a3_q)
pz4 = (1/225)*(53*4231)/(27*25**4)
assert abs(da_q[4] - pz4) < 1e-15
print(f"  Pure-QCD 3-loop metric B_gg0 = -647/4 - 66*zeta(3) = {Bgg0_exact:.10f} matches 1703.01239 Eq.(60) O(k^4) to {abs(da_q[4]-pz4):.2e}")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED (runtime: {time.time() - T_START:.2f}s)")
print("=" * 78)
