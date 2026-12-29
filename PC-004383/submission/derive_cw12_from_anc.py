#!/usr/bin/env python3
"""
Exact programmatic derivation of the compact 73-term z_W = M_W^2/m_t^2 series
(CW12_UD_TERMS and CW12_TB_TERMS) for the three-loop O(alpha alpha_s^2) universal
oblique W-decay combination C_{W,q}^{(1,2)} = delta c_{W,q}^{(1,2)} - Delta r_q^{(1,2)}
directly from the ancillary Mathematica files of Pati, Rana & Vicini (arXiv:2604.18516).

Ancillary files used (original paths inside https://arxiv.org/src/2604.18516):
  1. anc/src/result/deltagW-ud-mu-N3LO.m  (27 KB, light-quark (u,d) delta c_W^(2))
  2. anc/src/result/deltar-ud-mu-N3LO.m   (29 KB, light-quark (u,d) Delta r^(2))
  3. anc/src/result/deltagW-tb-mu-N3LO.m  (83 KB, heavy-quark (t,b) delta c_W^(2))
  4. anc/src/result/deltar-tb-mu-N3LO.m   (71 KB, heavy-quark (t,b) Delta r^(2))
Plus the corresponding NLO and NNLO files (anc/src/result/delta{gW,r}-{ud,tb}-mu-{NLO,NNLO}.m)
when present, to verify master.nb Out[46..48], Out[52..54] and Tables 2 & 4 of arXiv:2604.18516.

Exact combination (from arXiv:2604.18516 Secs. 2.2-2.3, 3.3, 3.5 & anc/master.nb):
  Delta r_s   = -(3 alpha m_t^2) / (16 pi m_Z^2 s_W^4)       * Re[ dR_s  ]
  delta c_W,s = -(3 alpha m_t^2) / (16 pi c_W^2 m_Z^2 s_W^4) * Re[ dcW_s ]
  => C_{W,s}^{(1,2)} = delta c_{W,s}^{(1,2)} - Delta r_s^{(1,2)}
                     = -(3 alpha) / (16 pi s_W^4 z_W) * Re[ dcW2_s - (1 - s_W^2) dR2_s ]
                     = (alpha / (4 pi s_W^2)) * (alpha_s^(6)(mu) / pi)^2 * f_s^{(2)}(z_W, L_W, L_mu),
where z_W = m_W^2/m_t^2 = (1 - s_W^2) * mZmt, L_W = ln(z_W), L_mu = ln(mu^2/m_t^2),
alpSb4Pi = alpha_s^(6)(mu)/(4 pi) = (1/4) * (alpha_s^(6)(mu)/pi), and nf = 6.

Dependencies: Python 3 stdlib + scipy ONLY. Zero network calls.
Usage:
  python3 derive_cw12_from_anc.py [--anc-dir DIR] [--print-tables] [--print-exact]
"""
import argparse
import ast
import cmath
import hashlib
import math
import os
import re
import time
from fractions import Fraction
from scipy import integrate, special as sp

PI = math.pi
ZETA3 = float(sp.zeta(3))
ZETA5 = float(sp.zeta(5))
SQRT3 = math.sqrt(3.0)
LOG2 = math.log(2.0)
LI4_HALF = sum((0.5 ** k) / (k ** 4) for k in range(1, 200))


def _compute_cl2_pi3():
    """Cl_2(pi/3) = Im Li_2(e^{i pi/3}) to full float64 precision."""
    theta = PI / 3.0
    val, _ = integrate.quad(
        lambda u: -math.log(2.0 * math.sin(0.5 * u) / u) if u > 1e-12 else 0.0,
        0.0, theta, epsabs=1e-15, epsrel=1e-14, limit=200,
    )
    return val - theta * (math.log(theta) - 1.0)


CL2_PI3 = _compute_cl2_pi3()

# Canonical SHA-256 checksums of the unmodified arXiv:2604.18516 anc/src/result/*.m files
EXPECTED_SHA256 = {
    "deltagW-ud-mu-N3LO.m": "890b625a76667b7a5262d22cf83d32b281a65cc840f10f153e15631e7b0a2d3b",
    "deltar-ud-mu-N3LO.m":  "2c290b11bb91aba2c33c5acc51ea57881299b3d5629cca98aacd36ee464c0a78",
    "deltagW-tb-mu-N3LO.m": "0b2a36408c0590d39f62f73da18e1835317189a285314cfa60bc101591d488fb",
    "deltar-tb-mu-N3LO.m":  "58c622178aecebbf8cff41fdaeb11bc4bcdc1d9ed225ae5a0382a225faa4bd2d",
    "deltagW-ud-mu-NLO.m":  "548fd554b955e5b2221ff3946aa18f21fe1af2ceedf96eb4a7de9f69cfcfd420",
    "deltar-ud-mu-NLO.m":   "03b7580fe0f734dfbc3e0fe7d00c7f5526f413e0c89a07ae5b62ec94c8e6ab08",
    "deltagW-tb-mu-NLO.m":  "c0f1e2698abc057f43a2170d6ac841dccdc4ebad41e05091a4392ce074824db5",
    "deltar-tb-mu-NLO.m":   "d9cce16bfddff126568d1fe55322575f0b4143fdc653583646d20159970310e5",
    "deltagW-ud-mu-NNLO.m": "d7f4581b83c00dcc588a963a094faa54c38176333d22f5eaee62707c558cb0a7",
    "deltar-ud-mu-NNLO.m":  "12ac3d13e4c8bf6e14ce2a6c85e21cab74850cba78a3c8afcd5fea1a5254faac",
    "deltagW-tb-mu-NNLO.m": "12011387f340b0c18241d9d6b3dcdaedacff41597ce3b18de67ee79fc2ce2924",
    "deltar-tb-mu-NNLO.m":  "5d69e694f18365c8f8311ef70539b9a406da89f4f757cb69608f596e5a92a975",
}

N3LO_FILES = (
    "deltagW-ud-mu-N3LO.m",
    "deltar-ud-mu-N3LO.m",
    "deltagW-tb-mu-N3LO.m",
    "deltar-tb-mu-N3LO.m",
)


def resolve_anc_dir(anc_dir=None):
    """Locate the directory containing the arXiv:2604.18516 .m result files."""
    if anc_dir is None:
        base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "anc_2604_18516")
    else:
        base = os.path.abspath(anc_dir)
    candidates = [
        base,
        os.path.join(base, "result"),
        os.path.join(base, "src", "result"),
        os.path.join(base, "anc", "src", "result"),
    ]
    for cand in candidates:
        if all(os.path.isfile(os.path.join(cand, fn)) for fn in N3LO_FILES):
            return cand
    raise FileNotFoundError(
        f"Could not find {N3LO_FILES} under {base} (checked {candidates}). "
        "Download https://arxiv.org/src/2604.18516 and pass --anc-dir <extracted>/anc/src/result."
    )


def verify_file_checksums(anc_dir):
    """Return {filename: (sha256, matches_canonical)} for present .m files."""
    out = {}
    for fn, exp in EXPECTED_SHA256.items():
        fp = os.path.join(anc_dir, fn)
        if os.path.isfile(fp):
            h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
            out[fn] = (h, h == exp)
    return out


def _mathematica_to_python_expr(text):
    """Translate the Mathematica algebraic expression in a 2604.18516 .m file to Python syntax."""
    s = re.sub(r"\(\*.*?\*\)", "", text, flags=re.S)
    s = re.sub(r"\\\s*\r?\n\s*", "", s)
    s = s.replace("\n", " ").replace("\r", " ")
    s = s.replace("PolyLog[4, 1/2]", "LI4_HALF")
    s = s.replace("Sqrt[3]", "SQRT3")
    s = s.replace("Zeta[3]", "ZETA3")
    s = s.replace("Zeta[5]", "ZETA5")
    s = s.replace("Log[2]", "LOG2")
    s = s.replace("Log[mu2/mt2]", "L_mu")
    s = s.replace("Log[mWmt]", "L_W")
    s = s.replace("Log[mZmt]", "L_Z")
    s = s.replace("Log[-(mW2/mt2)]", "L_mW")
    s = s.replace("Log[-(mZ2/mt2)]", "L_mZ")
    s = s.replace("^", "**")
    return s.strip()


# =============================================================================
# 1. Exact rational-arithmetic multivariate polynomial ring over Q[i]
# =============================================================================

# Transcendental basis exponent tuple: (p_Pi, p_Cl2, p_Sqrt3, p_Log2, p_Li4, p_Z3, p_Z5)
UNIT_TRANS = (0, 0, 0, 0, 0, 0, 0)
TRANS_FLOAT_VALS = (PI, CL2_PI3, SQRT3, LOG2, LI4_HALF, ZETA3, ZETA5)
TRANS_NAMES = ("pi", "Cl2(pi/3)", "sqrt(3)", "ln(2)", "Li4(1/2)", "zeta(3)", "zeta(5)")


def eval_trans_monomial(t):
    val = 1.0
    for base, p in zip(TRANS_FLOAT_VALS, t):
        if p != 0:
            val *= base ** p
    return val


def format_trans_dict(td):
    """Format {trans_tuple: Fraction} as a readable exact analytic expression."""
    parts = []
    for t in sorted(td.keys()):
        frac = td[t]
        if frac == 0:
            continue
        factors = []
        for name, p in zip(TRANS_NAMES, t):
            if p == 1:
                factors.append(name)
            elif p > 1:
                factors.append(f"{name}^{p}")
            elif p == -1:
                factors.append(f"1/{name}")
            elif p < -1:
                factors.append(f"1/{name}^{-p}")
        num_str = f"{frac.numerator}/{frac.denominator}" if frac.denominator != 1 else str(frac.numerator)
        if factors:
            parts.append(f"({num_str})*{'*'.join(factors)}")
        else:
            parts.append(num_str)
    return " + ".join(parts) if parts else "0"


class ExactPoly:
    """
    Exact multivariate polynomial in (X = s_W^2, Z, L_W, L_Z, L_mu) with exact
    Q[i] coefficients over the transcendental basis (Pi, Cl2, sqrt(3), ln(2), Li4(1/2), zeta3, zeta5).
    Optional truncation in X degree via max_x (None = untruncated exact polynomial).
    Key format: (deg_X, deg_Z, deg_LW, deg_LZ, deg_Lmu, trans_tuple) -> (re_Fraction, im_Fraction).
    """
    __slots__ = ("d", "max_x")

    def __init__(self, d=None, max_x=None):
        self.d = d if d is not None else {}
        self.max_x = max_x

    @staticmethod
    def rat(r, im=0, max_x=None):
        rf, imf = Fraction(r), Fraction(im)
        if rf == 0 and imf == 0:
            return ExactPoly({}, max_x=max_x)
        return ExactPoly({(0, 0, 0, 0, 0, UNIT_TRANS): (rf, imf)}, max_x=max_x)

    @staticmethod
    def atom(dx=0, kz=0, plw=0, plz=0, qm=0, trans=UNIT_TRANS, re_v=1, im_v=0, max_x=None):
        return ExactPoly({(dx, kz, plw, plz, qm, trans): (Fraction(re_v), Fraction(im_v))}, max_x=max_x)

    def __add__(self, o):
        res = dict(self.d)
        mx = self.max_x if self.max_x is not None else o.max_x
        for k, (r2, i2) in o.d.items():
            if k in res:
                nr, ni = res[k][0] + r2, res[k][1] + i2
                if nr or ni:
                    res[k] = (nr, ni)
                else:
                    del res[k]
            else:
                res[k] = (r2, i2)
        return ExactPoly(res, max_x=mx)

    def __neg__(self):
        return ExactPoly({k: (-r, -i) for k, (r, i) in self.d.items()}, max_x=self.max_x)

    def __sub__(self, o):
        return self + (-o)

    def __mul__(self, o):
        mx = self.max_x if self.max_x is not None else o.max_x
        res = {}
        for (x1, z1, w1, lz1, m1, t1), (r1, i1) in self.d.items():
            for (x2, z2, w2, lz2, m2, t2), (r2, i2) in o.d.items():
                nx = x1 + x2
                if mx is not None and nx > mx:
                    continue
                t = (t1[0]+t2[0], t1[1]+t2[1], t1[2]+t2[2], t1[3]+t2[3],
                     t1[4]+t2[4], t1[5]+t2[5], t1[6]+t2[6])
                fac = 1
                if t[2] >= 2:
                    fac = 3 ** (t[2] // 2)
                    t = (t[0], t[1], t[2] % 2, t[3], t[4], t[5], t[6])
                elif t[2] <= -2:
                    k2 = (-t[2]) // 2
                    fac = Fraction(1, 3 ** k2)
                    t = (t[0], t[1], t[2] + 2 * k2, t[3], t[4], t[5], t[6])
                nr = (r1 * r2 - i1 * i2) * fac
                ni = (r1 * i2 + i1 * r2) * fac
                key = (nx, z1 + z2, w1 + w2, lz1 + lz2, m1 + m2, t)
                if key in res:
                    sr, si = res[key][0] + nr, res[key][1] + ni
                    if sr or si:
                        res[key] = (sr, si)
                    else:
                        del res[key]
                elif nr or ni:
                    res[key] = (nr, ni)
        return ExactPoly(res, max_x=mx)

    def __truediv__(self, o):
        assert len(o.d) == 1, f"Expected scalar monomial divisor, got {len(o.d)} terms"
        (x2, z2, w2, lz2, m2, t2), (r2, i2) = next(iter(o.d.items()))
        assert (x2, z2, w2, lz2, m2) == (0, 0, 0, 0, 0) and i2 == 0
        inv_t = tuple(-c for c in t2)
        return self * ExactPoly({(0, 0, 0, 0, 0, inv_t): (Fraction(1, r2), Fraction(0))}, max_x=self.max_x)

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        res = ExactPoly.rat(1, max_x=self.max_x)
        base = self
        e = n
        while e > 0:
            if e & 1:
                res = res * base
            base = base * base
            e >>= 1
        return res

    def real_part(self):
        return ExactPoly({k: (r, Fraction(0)) for k, (r, _im) in self.d.items() if r != 0}, max_x=self.max_x)


def _eval_m_file_exact(filepath, mode, max_x=None):
    """
    Parse a 2604.18516 .m file via Python AST into an ExactPoly with alpSb4Pi = 1/4, nf = 6.
      mode == "series_zW": Z = z_W = m_W^2/m_t^2, mZmt = Z / (1 - X) truncated at X^{max_x},
                           L_Z = L_W - ln(1 - X) truncated at X^{max_x}.
      mode == "untruncated_mZmt": Z = z_t = m_Z^2/m_t^2, mWmt = Z * (1 - X), NO truncation in X.
    """
    txt = open(filepath, "r", encoding="utf-8").read()
    expr = _mathematica_to_python_expr(txt)
    # All powers of sw in the .m files are even -> substitute sw**(2m) -> X**m
    def _repl_sw(m):
        p = int(m.group(1))
        assert p % 2 == 0, f"Unexpected odd power sw^{p} in {filepath}"
        return f"(X**{p // 2})"
    expr = re.sub(r"\bsw\*\*(\d+)", _repl_sw, expr)
    assert "sw" not in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", expr), f"Bare sw left in {filepath}"

    tree = ast.parse(expr, mode="eval")
    X = ExactPoly.atom(dx=1, max_x=max_x)
    Z = ExactPoly.atom(kz=1, max_x=max_x)
    LW = ExactPoly.atom(plw=1, max_x=max_x)
    LZ = ExactPoly.atom(plz=1, max_x=max_x)
    LM = ExactPoly.atom(qm=1, max_x=max_x)
    PI_E = ExactPoly.atom(trans=(1, 0, 0, 0, 0, 0, 0), max_x=max_x)
    IPI = ExactPoly.atom(trans=(1, 0, 0, 0, 0, 0, 0), re_v=0, im_v=1, max_x=max_x)

    if mode == "series_zW":
        assert max_x is not None and max_x >= 1
        M_W = Z
        M_Z = ExactPoly({(j, 1, 0, 0, 0, UNIT_TRANS): (Fraction(1), Fraction(0))
                         for j in range(max_x + 1)}, max_x=max_x)
        L_W_e = LW
        L_Z_e = LW + ExactPoly({(j, 0, 0, 0, 0, UNIT_TRANS): (Fraction(1, j), Fraction(0))
                                for j in range(1, max_x + 1)}, max_x=max_x)
    elif mode == "untruncated_mZmt":
        assert max_x is None
        M_Z = Z
        M_W = Z * (ExactPoly.rat(1) - X)
        L_W_e = LW
        L_Z_e = LZ
    else:
        raise ValueError(f"Unknown mode: {mode}")

    syms = {
        "X": X, "mZmt": M_Z, "mWmt": M_W, "nf": ExactPoly.rat(6, max_x=max_x),
        "L_W": L_W_e, "L_Z": L_Z_e, "L_mW": L_W_e + IPI, "L_mZ": L_Z_e + IPI,
        "L_mu": LM,
        "Pi": PI_E,
        "Cl2": ExactPoly.atom(trans=(0, 1, 0, 0, 0, 0, 0), max_x=max_x),
        "SQRT3": ExactPoly.atom(trans=(0, 0, 1, 0, 0, 0, 0), max_x=max_x),
        "LOG2": ExactPoly.atom(trans=(0, 0, 0, 1, 0, 0, 0), max_x=max_x),
        "LI4_HALF": ExactPoly.atom(trans=(0, 0, 0, 0, 1, 0, 0), max_x=max_x),
        "ZETA3": ExactPoly.atom(trans=(0, 0, 0, 0, 0, 1, 0), max_x=max_x),
        "ZETA5": ExactPoly.atom(trans=(0, 0, 0, 0, 0, 0, 1), max_x=max_x),
        "alpSb4Pi": ExactPoly.rat(Fraction(1, 4), max_x=max_x),
        "alphSb4Pi": ExactPoly.rat(Fraction(1, 4), max_x=max_x),
    }

    def _ev(node):
        if isinstance(node, ast.Expression):
            return _ev(node.body)
        if isinstance(node, ast.Constant):
            return ExactPoly.rat(node.value, max_x=max_x)
        if isinstance(node, ast.Name):
            return syms[node.id]
        if isinstance(node, ast.UnaryOp):
            v = _ev(node.operand)
            if isinstance(node.op, ast.USub):
                return -v
            if isinstance(node.op, ast.UAdd):
                return v
            raise ValueError(f"Unsupported unary op: {node.op}")
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                assert isinstance(node.right, ast.Constant) and isinstance(node.right.value, int)
                return _ev(node.left) ** node.right.value
            lv = _ev(node.left)
            rv = _ev(node.right)
            if isinstance(node.op, ast.Add):
                return lv + rv
            if isinstance(node.op, ast.Sub):
                return lv - rv
            if isinstance(node.op, ast.Mult):
                return lv * rv
            if isinstance(node.op, ast.Div):
                return lv / rv
            raise ValueError(f"Unsupported binary op: {node.op}")
        raise ValueError(f"Unsupported AST node: {type(node)}")

    return _ev(tree)


def derive_cw12_tables(anc_dir=None, verify_untruncated=True):
    """
    Programmatically derive CW12_UD_TERMS (45 terms) and CW12_TB_TERMS (28 terms)
    in exact rational arithmetic from arXiv:2604.18516 anc/src/result/delta{gW,r}-{ud,tb}-mu-N3LO.m.

    Also proves (when verify_untruncated=True) the exact untruncated algebraic identity
    in (m_Z^2/m_t^2, s_W^2) up to s_W^32 with ZERO nonzero remainder monomials.
    """
    anc = resolve_anc_dir(anc_dir)
    out = {"anc_dir": anc, "sectors": {}}

    for sec in ("ud", "tb"):
        fp_gW = os.path.join(anc, f"deltagW-{sec}-mu-N3LO.m")
        fp_r = os.path.join(anc, f"deltar-{sec}-mu-N3LO.m")

        # Step 1: Extract f_sec^(2)(z_W, L_W, L_mu) in series_zW mode (check X^0, X^2, X^3 == 0 exactly!)
        dcW_s = _eval_m_file_exact(fp_gW, mode="series_zW", max_x=3)
        dR_s = _eval_m_file_exact(fp_r, mode="series_zW", max_x=3)
        one_m_X_s = ExactPoly.rat(1, max_x=3) - ExactPoly.atom(dx=1, max_x=3)
        comb_s = (dcW_s - one_m_X_s * dR_s).real_part()

        # Verify exact vanishing of X^0, X^2, X^3 in Re[dcW2 - (1-X) dR2]
        for bad_dx in (0, 2, 3):
            bad = [k for k in comb_s.d if k[0] == bad_dx]
            assert len(bad) == 0, f"Sector {sec}: unexpected nonzero X^{bad_dx} terms: {bad[:5]}"

        # Collect exact rational-transcendental coefficients of f_sec^(2) = -(3/4) * coeff(X^1) / z_W
        exact_coeffs = {}  # (k_zW, p_LW, q_Lmu) -> {trans_tuple: Fraction}
        for (dx, kz, plw, plz, qm, trans), (r_frac, _im) in comb_s.d.items():
            assert dx == 1 and plz == 0 and kz >= 1
            key = (kz - 1, plw, qm)
            bucket = exact_coeffs.setdefault(key, {})
            bucket[trans] = bucket.get(trans, Fraction(0)) - Fraction(3, 4) * r_frac

        # Convert exact symbolic coefficients to sorted (k, p, q, float64) table
        terms = []
        for (k, p, q) in sorted(exact_coeffs.keys()):
            val = sum(float(frac) * eval_trans_monomial(t) for t, frac in exact_coeffs[(k, p, q)].items())
            terms.append((k, p, q, val))

        sec_info = {
            "files": (f"deltagW-{sec}-mu-N3LO.m", f"deltar-{sec}-mu-N3LO.m"),
            "terms": terms,
            "exact_coeffs": exact_coeffs,
            "n_terms": len(terms),
            "untruncated_checked": False,
        }

        # Step 2: Prove exact UNTRUNCATED algebraic equivalence in (mZmt, sw^2) up to sw^32!
        if verify_untruncated:
            dcW_full = _eval_m_file_exact(fp_gW, mode="untruncated_mZmt", max_x=None)
            dR_full = _eval_m_file_exact(fp_r, mode="untruncated_mZmt", max_x=None)
            one_m_X = ExactPoly.rat(1) - ExactPoly.atom(dx=1)
            comb_full_re = (dcW_full - one_m_X * dR_full).real_part()

            n_lz = sum(1 for k in comb_full_re.d if k[3] != 0)
            assert n_lz == 0, f"Sector {sec}: Log[mZmt] failed to cancel ({n_lz} terms remain)"

            # Reconstruct Re[dcW2 - (1-X) dR2] = -(4/3) * X * z_W * f_sec^(2)(z_W, L_W, L_mu)
            # with z_W = mZmt * (1 - X), keeping ALL powers of X up to X^16 (sw^32)!
            X = ExactPoly.atom(dx=1)
            ZW = ExactPoly.atom(kz=1) * one_m_X
            ZW_pows = [ExactPoly.rat(1)]
            for _ in range(15):
                ZW_pows.append(ZW_pows[-1] * ZW)
            recon = ExactPoly()
            for (k, p, q), td in exact_coeffs.items():
                # -(4/3) * (-3/4) restores original comb_s coefficient
                c_poly = ExactPoly({(0, 0, p, 0, q, t): (-Fraction(4, 3) * frac, Fraction(0))
                                    for t, frac in td.items() if frac != 0})
                recon = recon + X * ZW_pows[k + 1] * c_poly

            diff_full = comb_full_re - recon
            assert len(diff_full.d) == 0, (
                f"Sector {sec}: untruncated algebraic check failed with {len(diff_full.d)} nonzero monomials!"
            )
            sec_info["untruncated_checked"] = True
            sec_info["full_re_monomials"] = len(comb_full_re.d)
            sec_info["remaining_log_mZmt"] = n_lz
            sec_info["exact_remainder_monomials"] = len(diff_full.d)

        out["sectors"][sec] = sec_info

    out["CW12_UD_TERMS"] = out["sectors"]["ud"]["terms"]
    out["CW12_TB_TERMS"] = out["sectors"]["tb"]["terms"]
    return out


# =============================================================================
# 2. Verbatim float64 evaluator of full unreduced .m files (matching master.nb)
# =============================================================================

_COMPILED_M_CACHE = {}


def eval_anc_file_float(anc_dir, filename, mW, mZ, mt, mu, alpha_s, nf=6):
    """Evaluate an unmodified 2604.18516 .m file verbatim in double precision."""
    fp = os.path.join(anc_dir, filename)
    if fp not in _COMPILED_M_CACHE:
        txt = open(fp, "r", encoding="utf-8").read()
        py_expr = _mathematica_to_python_expr(txt)
        _COMPILED_M_CACHE[fp] = compile(py_expr, fp, "eval")
    sw2 = 1.0 - (mW / mZ) ** 2
    sw = math.sqrt(sw2)
    zW = (mW / mt) ** 2
    zZ = (mZ / mt) ** 2
    env = {
        "__builtins__": {},
        "Pi": PI, "ZETA3": ZETA3, "ZETA5": ZETA5,
        "LI4_HALF": LI4_HALF, "SQRT3": SQRT3, "Cl2": CL2_PI3, "LOG2": LOG2,
        "L_mu": math.log((mu / mt) ** 2),
        "L_W": math.log(zW),
        "L_Z": math.log(zZ),
        "L_mW": cmath.log(-zW),
        "L_mZ": cmath.log(-zZ),
        "sw": sw, "mZmt": zZ, "mWmt": zW, "nf": nf,
        "alpSb4Pi": alpha_s / (4.0 * PI),
        "alphSb4Pi": alpha_s / (4.0 * PI),
    }
    return complex(eval(_COMPILED_M_CACHE[fp], env))


def eval_deltar_n3lo_from_anc(mW, mZ, mt, alpha, as6, mu, anc_dir=None):
    """Evaluate O(alpha alpha_s^2) Delta r_q directly from deltar-{ud,tb}-mu-N3LO.m."""
    anc = resolve_anc_dir(anc_dir)
    sw2 = 1.0 - (mW / mZ) ** 2
    pref_dr = -3.0 * alpha * (mt ** 2) / (16.0 * (mZ ** 2) * PI * (sw2 ** 2))
    dR_tb = eval_anc_file_float(anc, "deltar-tb-mu-N3LO.m", mW, mZ, mt, mu, as6).real
    dR_ud = eval_anc_file_float(anc, "deltar-ud-mu-N3LO.m", mW, mZ, mt, mu, as6).real
    return {
        "dr_tb": pref_dr * dR_tb,
        "dr_lq": pref_dr * (2.0 * dR_ud),
        "dr_tot": pref_dr * (dR_tb + 2.0 * dR_ud),
    }


def eval_cw12_full_from_anc(mW, mZ, mt, alpha, as6, mu, anc_dir=None):
    """Evaluate C_{W,q}^{(1,2)} directly from the full 210 KB N3LO .m expressions."""
    anc = resolve_anc_dir(anc_dir)
    cw2 = (mW / mZ) ** 2
    sw2 = 1.0 - cw2
    pref_dr = -3.0 * alpha * (mt ** 2) / (16.0 * (mZ ** 2) * PI * (sw2 ** 2))
    pref_dcW = pref_dr / cw2
    dcW_ud = eval_anc_file_float(anc, "deltagW-ud-mu-N3LO.m", mW, mZ, mt, mu, as6).real
    dR_ud = eval_anc_file_float(anc, "deltar-ud-mu-N3LO.m", mW, mZ, mt, mu, as6).real
    dcW_tb = eval_anc_file_float(anc, "deltagW-tb-mu-N3LO.m", mW, mZ, mt, mu, as6).real
    dR_tb = eval_anc_file_float(anc, "deltar-tb-mu-N3LO.m", mW, mZ, mt, mu, as6).real
    cw_ud_1 = pref_dcW * dcW_ud - pref_dr * dR_ud
    cw_tb = pref_dcW * dcW_tb - pref_dr * dR_tb
    return {
        "CW_ud_1": cw_ud_1,
        "CW_lq": 2.0 * cw_ud_1,
        "CW_tb": cw_tb,
        "CW_tot": 2.0 * cw_ud_1 + cw_tb,
    }


def eval_cw12_from_terms(ud_terms, tb_terms, mW, mZ, mt, alpha, as6, mu):
    """Evaluate C_{W,q}^{(1,2)} using the derived compact 73-term z_W series."""
    cw2 = (mW / mZ) ** 2
    sw2 = 1.0 - cw2
    zW = (mW / mt) ** 2
    lw = math.log(zW)
    lmu = math.log((mu / mt) ** 2)
    f_ud = sum(c * (zW ** k) * (lw ** p) * (lmu ** q) for k, p, q, c in ud_terms)
    f_tb = sum(c * (zW ** k) * (lw ** p) * (lmu ** q) for k, p, q, c in tb_terms)
    pref = (alpha / (4.0 * PI * sw2)) * ((as6 / PI) ** 2)
    return {
        "CW_ud_1": pref * f_ud,
        "CW_lq": 2.0 * pref * f_ud,
        "CW_tb": pref * f_tb,
        "CW_tot": pref * (2.0 * f_ud + f_tb),
        "f_ud": f_ud,
        "f_tb": f_tb,
    }


def run_full_validation(anc_dir=None, verbose=True):
    """
    Derive CW12_UD_TERMS & CW12_TB_TERMS from scratch, prove the exact untruncated
    algebraic identity, verify master.nb + Tables 2 & 4 of arXiv:2604.18516, and
    benchmark the derived 73-term series against full double-precision .m evaluations.
    """
    t0 = time.time()
    anc = resolve_anc_dir(anc_dir)
    checksums = verify_file_checksums(anc)
    for fn in N3LO_FILES:
        assert fn in checksums and checksums[fn][1], f"SHA-256 mismatch for {fn}"

    derived = derive_cw12_tables(anc, verify_untruncated=True)
    ud_terms = derived["CW12_UD_TERMS"]
    tb_terms = derived["CW12_TB_TERMS"]
    assert len(ud_terms) == 45, f"Expected 45 ud terms, got {len(ud_terms)}"
    assert len(tb_terms) == 28, f"Expected 28 tb terms, got {len(tb_terms)}"

    # Exact rational checks on leading analytic coefficients
    ud_ex = derived["sectors"]["ud"]["exact_coeffs"]
    tb_ex = derived["sectors"]["tb"]["exact_coeffs"]
    assert ud_ex[(0, 0, 0)] == {UNIT_TRANS: Fraction(85, 8), (0, 0, 0, 0, 0, 1, 0): Fraction(-23, 3)}
    assert ud_ex[(0, 0, 1)] == {UNIT_TRANS: Fraction(7, 4)}
    assert ud_ex[(0, 1, 0)] == {UNIT_TRANS: Fraction(-23, 12)}
    assert ud_ex[(1, 2, 0)] == {UNIT_TRANS: Fraction(-1, 135)}
    assert ud_ex[(1, 1, 0)] == {UNIT_TRANS: Fraction(34, 675)}
    assert ud_ex[(1, 0, 0)] == {UNIT_TRANS: Fraction(-2183, 20250), (2, 0, 0, 0, 0, 0, 0): Fraction(1, 135)}
    assert all(k >= 1 for k, _p, _q in tb_ex.keys())  # z_W^0 cancels identically in (t,b)
    assert tb_ex[(1, 0, 1)] == {UNIT_TRANS: Fraction(-175, 192), (2, 0, 0, 0, 0, 0, 0): Fraction(-7, 48)}

    # Check master.nb Out[46..48], Out[52..54] and Tables 2 & 4 of arXiv:2604.18516
    mW_m, mZ_m, mt_m, alp_m, as_m = 80.385, 91.1876, 173.2, 1.0 / 137.035999, 0.1075
    cw2_m = (mW_m / mZ_m) ** 2
    sw2_m = 1.0 - cw2_m
    pref_dr = -3.0 * alp_m * (mt_m ** 2) / (16.0 * (mZ_m ** 2) * PI * (sw2_m ** 2))
    pref_dcW = pref_dr / cw2_m
    a4p = as_m / (4.0 * PI)
    master_checks = []
    for m_ord, tag, dr_pub, dcW_pub, tab2_tb, tab2_lq, tab4_tb, tab4_lq in [
        (0, "NLO",  -0.034945737942680404, -0.029973667256809475,   1.2083, -0.1033,    0.9448, -0.2083),
        (1, "NNLO", +0.0035415539947252646, +0.003689150679057251, -12.6775, -0.4132,   -9.7635, -0.8332),
        (2, "N3LO", +0.0006919750241751594, +0.00042824806334830777, -292.2481, -6.7453, -137.1795, -6.6159),
    ]:
        if all(os.path.isfile(os.path.join(anc, f"delta{p}-{s}-mu-{tag}.m"))
               for p in ("r", "gW") for s in ("ud", "tb")):
            r_tb = eval_anc_file_float(anc, f"deltar-tb-mu-{tag}.m", mW_m, mZ_m, mt_m, mt_m, as_m).real
            r_ud = eval_anc_file_float(anc, f"deltar-ud-mu-{tag}.m", mW_m, mZ_m, mt_m, mt_m, as_m).real
            c_tb = eval_anc_file_float(anc, f"deltagW-tb-mu-{tag}.m", mW_m, mZ_m, mt_m, mZ_m, as_m).real
            c_ud = eval_anc_file_float(anc, f"deltagW-ud-mu-{tag}.m", mW_m, mZ_m, mt_m, mZ_m, as_m).real
            dr_val = pref_dr * (r_tb + 2.0 * r_ud)
            dcW_val = pref_dcW * (c_tb + 2.0 * c_ud)
            assert abs(dr_val - dr_pub) < 1e-15, f"master.nb {tag} dr diff={abs(dr_val-dr_pub)}"
            assert abs(dcW_val - dcW_pub) < 1e-15, f"master.nb {tag} dcW diff={abs(dcW_val-dcW_pub)}"
            assert abs(r_tb / (a4p ** m_ord) - tab2_tb) < 1e-4
            assert abs(2.0 * r_ud / (a4p ** m_ord) - tab2_lq) < 1e-4
            assert abs(c_tb / (a4p ** m_ord) - tab4_tb) < 1e-4
            assert abs(2.0 * c_ud / (a4p ** m_ord) - tab4_lq) < 1e-4
            master_checks.append((tag, dr_val, abs(dr_val - dr_pub), dcW_val, abs(dcW_val - dcW_pub)))

    # Direct float64 comparison: derived 73-term series vs full 210 KB .m expressions
    alp_pdg = 1.0 / 137.035999084
    phys_grid = [
        ("PDG24",     80.3692, 91.1880, 172.57, 0.118969),
        ("d'EJ20",    80.3790, 91.1876, 172.90, 0.118862),
        ("master.nb", 80.3850, 91.1876, 173.20, 0.107500),
    ]
    sw2_grid = [
        ("sw2-low (mZ=88)",  80.3850, 88.0000, 173.20, 0.107500),
        ("sw2-high (mZ=95)", 80.3850, 95.0000, 173.20, 0.107500),
    ]

    max_phys_ud = max_phys_tb = 0.0
    max_all_ud = max_all_tb = 0.0
    comp_rows = []
    for is_phys, grid in [(True, phys_grid), (False, sw2_grid)]:
        for lbl, mW, mZ, mt, as6 in grid:
            for s_lbl, mu in [("MW/2", mW / 2.0), ("MW", mW), ("MZ", mZ), ("mt", mt), ("2mt", 2.0 * mt)]:
                full = eval_cw12_full_from_anc(mW, mZ, mt, alp_pdg, as6, mu, anc)
                comp = eval_cw12_from_terms(ud_terms, tb_terms, mW, mZ, mt, alp_pdg, as6, mu)
                rel_ud = abs(full["CW_ud_1"] - comp["CW_ud_1"]) / abs(full["CW_ud_1"])
                rel_tb = abs(full["CW_tb"] - comp["CW_tb"]) / abs(full["CW_tb"])
                max_all_ud = max(max_all_ud, rel_ud)
                max_all_tb = max(max_all_tb, rel_tb)
                if is_phys:
                    max_phys_ud = max(max_phys_ud, rel_ud)
                    max_phys_tb = max(max_phys_tb, rel_tb)
                comp_rows.append((lbl, s_lbl, mW, mZ, mu, rel_ud, rel_tb))

    assert max_phys_ud < 1e-13 and max_phys_tb < 1e-13
    assert max_all_ud < 1e-13 and max_all_tb < 2e-13

    # Verify strict M_Z / s_W^2 independence of 4 s_W^2 C_{W,q}^{(1,2)} directly from the full .m files!
    mW_t, mt_t, as_t, mu_t = 80.3692, 172.57, 0.118969, 80.3692
    vals_4sw2_full = []
    for mZ_v in (85.0, 91.1880, 100.0):
        sw2_v = 1.0 - (mW_t / mZ_v) ** 2
        f_v = eval_cw12_full_from_anc(mW_t, mZ_v, mt_t, alp_pdg, as_t, mu_t, anc)
        vals_4sw2_full.append(4.0 * sw2_v * f_v["CW_tot"])
    sw2_indep_rel = (max(vals_4sw2_full) - min(vals_4sw2_full)) / abs(vals_4sw2_full[1])
    assert sw2_indep_rel < 1e-13

    derived["checksums"] = checksums
    derived["master_checks"] = master_checks
    derived["max_phys_ud"] = max_phys_ud
    derived["max_phys_tb"] = max_phys_tb
    derived["max_all_ud"] = max_all_ud
    derived["max_all_tb"] = max_all_tb
    derived["sw2_indep_rel"] = sw2_indep_rel
    derived["comp_rows"] = comp_rows
    derived["elapsed"] = time.time() - t0

    if verbose:
        print("=" * 90)
        print("DERIVATION OF CW12_UD_TERMS & CW12_TB_TERMS FROM arXiv:2604.18516 ANCILLARY FILES")
        print("=" * 90)
        print(f"Ancillary directory: {anc}")
        print("Input N3LO files (exact SHA-256 verified against arXiv:2604.18516 anc/src/result/):")
        for fn in N3LO_FILES:
            h, ok = checksums[fn]
            print(f"  {fn:24s}  sha256={h}  [{'OK' if ok else 'MISMATCH'}]")
        print("\nCombination formed for each sector s in {ud, tb}:")
        print("  C_{W,s}^{(1,2)} = delta c_{W,s}^{(1,2)} - Delta r_s^{(1,2)}")
        print("                  = -(3 alpha) / (16 pi s_W^4 z_W) * Re[ dcW2_s - (1 - s_W^2) dR2_s ]")
        print("                  = (alpha / (4 pi s_W^2)) * (alpha_s^(6)(mu) / pi)^2 * f_s^{(2)}(z_W, L_W, L_mu)")
        print("\n[1] Exact rational-arithmetic derivation & untruncated identity proof (up to s_W^32):")
        for sec in ("ud", "tb"):
            si = derived["sectors"][sec]
            print(
                f"  Sector {sec}: {si['full_re_monomials']:4d} untruncated Re monomials -> "
                f"{si['n_terms']:2d} exact (z_W^k L_W^p L_mu^q) terms | "
                f"remaining Log[mZmt]={si['remaining_log_mZmt']}, "
                f"exact remainder monomials={si['exact_remainder_monomials']} [EXACT IDENTITY]"
            )
        print("  Exact leading symbolic coefficients derived:")
        for key in [(0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 0), (1, 2, 0)]:
            print(f"    f_ud^(2)[z_W^{key[0]} L_W^{key[1]} L_mu^{key[2]}] = {format_trans_dict(ud_ex[key])}")
        for key in [(1, 0, 0), (1, 0, 1)]:
            print(f"    f_tb^(2)[z_W^{key[0]} L_W^{key[1]} L_mu^{key[2]}] = {format_trans_dict(tb_ex[key])}")

        print("\n[2] Direct reproduction of arXiv:2604.18516 master.nb Out[46..48], Out[52..54] & Tables 2, 4:")
        for tag, drv, drd, cw, cwd in master_checks:
            print(f"  {tag:4s}: Delta r = {drv:+.16f} (|diff|={drd:.2e}), delta c_W = {cw:+.16f} (|diff|={cwd:.2e}) [PASS]")

        print("\n[3] Direct float64 comparison: derived 73-term series vs full 210 KB .m expressions:")
        print(f"  Physical benchmark grid (PDG24, d'EJ20, master.nb; 5 scales each, 15 pts):")
        print(f"    max rel diff (ud) = {max_phys_ud:.3e}, max rel diff (tb) = {max_phys_tb:.3e} [PASS]")
        print(f"  Extended s_W^2 grid (incl. m_Z = 88, 95 GeV; 25 pts):")
        print(f"    max rel diff (ud) = {max_all_ud:.3e}, max rel diff (tb) = {max_all_tb:.3e} [PASS]")
        print(f"  Direct s_W^2-independence of 4 s_W^2 C_{{W,q}}^{{(1,2)}} in full .m files (m_Z in [85, 100] GeV): rel spread = {sw2_indep_rel:.3e} [PASS]")
        print(f"\nCompleted in {derived['elapsed']:.2f} s.")

    return derived


def main():
    parser = argparse.ArgumentParser(description="Derive CW12_UD_TERMS & CW12_TB_TERMS from arXiv:2604.18516 anc files.")
    parser.add_argument("--anc-dir", default=None, help="Path to arXiv:2604.18516 anc/src/result/ directory")
    parser.add_argument("--print-tables", action="store_true", help="Print Python CW12_UD_TERMS and CW12_TB_TERMS tables")
    parser.add_argument("--print-exact", action="store_true", help="Print exact rational-transcendental coefficients for all 73 terms")
    args = parser.parse_args()

    res = run_full_validation(args.anc_dir, verbose=True)

    if args.print_tables:
        print("\nCW12_UD_TERMS = [")
        for k, p, q, c in res["CW12_UD_TERMS"]:
            print(f"    ({k}, {p}, {q}, {c!r}),")
        print("]")
        print("\nCW12_TB_TERMS = [")
        for k, p, q, c in res["CW12_TB_TERMS"]:
            print(f"    ({k}, {p}, {q}, {c!r}),")
        print("]")

    if args.print_exact:
        for sec in ("ud", "tb"):
            print(f"\nExact analytic coefficients for f_{sec}^(2):")
            ex = res["sectors"][sec]["exact_coeffs"]
            for key in sorted(ex.keys()):
                print(f"  z_W^{key[0]:2d} L_W^{key[1]} L_mu^{key[2]} : {format_trans_dict(ex[key])}")


if __name__ == "__main__":
    main()
