#!/usr/bin/env python3
"""Numerical verification of the one-coherence X-state theorem (PC-268 submission, issue #3916).

State (computational basis 00,01,10,11):  rho = X(a0,b0,d0,e0,w0), coherence w0 between |00> and |11>,
entangled iff w0^2 > b0*d0.  Park, arXiv:1005.4777v1, Eq. (10), is the same family up to the local
unitary 1 (x) sigma_x:  a0=A2, b0=A1, d0=A4, e0=A3, w0=D;  his CSS form (13) maps to X(a,b,d,e,w), w^2=bd.

For each state the script
  1. computes the explicit bracket [D_alg, D_hi] from the two quadratics of the theorem,
  2. checks F(D_alg) < 0 < F(D_hi), counts sign changes of F on a fine grid (uniqueness evidence),
  3. finds the root D*, builds the candidate closest separable state S* = X(a,b,d,e,w) with b=b0+D*,
     d=d0+D*, w=sqrt(bd), a,e from z on the + branch, and
  4. certifies global optimality over ALL two-qubit PPT (= separable) states with the first-order dual bound
     E_R >= D(rho||S*) + (1 - lambda_max(K^Gamma))/ln 2,  K = D log(S*)[rho]   (Frechet derivative),
     reporting gap = (lambda_max(K^Gamma) - 1)/ln 2  (0 up to working precision means S* is optimal).
Also checks z > z0/2 (Park's '+' sign in his Eq. (37)).
Usage: pc268_verify_theorem.py [--random N] [--dps 40]
"""
import argparse, random, sys
import mpmath as mp


def theorem(a0, b0, d0, e0, w0):
    if a0 < e0:                          # X (x) X: a0<->e0, b0<->d0, w0 unchanged
        a0, e0, b0, d0 = e0, a0, d0, b0
    M0, z0, C = (a0 + e0) / 2, (a0 - e0) / 2, b0 + d0 + (a0 + e0) / 2
    wf = lambda D: mp.sqrt((b0 + D) * (d0 + D))
    c = lambda D: b0 * d0 + C * D - w0 * wf(D)

    def quad_root(kappa):
        K = b0 * d0 - kappa
        A, B, Cq = C**2 - w0**2, 2 * K * C - w0**2 * (b0 + d0), K**2 - w0**2 * b0 * d0
        return (-B + mp.sqrt(B**2 - 4 * A * Cq)) / (2 * A)

    D_alg, D_hi = quad_root(0), quad_root(z0**2 / 4)
    out = {"D_alg": D_alg, "D_hi": D_hi, "c_alg": c(D_alg), "c_hi_minus": c(D_hi) - z0**2 / 4}
    if b0 + d0 == 0:
        return out, None
    if z0 == 0:
        Ds, z = D_alg, mp.mpf(0)
        out.update(F_alg=None, F_hi=None, sign_changes=None)
    else:
        def zf(D):
            return (z0 + mp.sqrt(max(z0**2 - 4 * c(D), mp.mpf(0)))) / 2

        def F(D):
            z, M = zf(D), M0 - D
            r = mp.sqrt(z**2 + wf(D)**2)
            L = 2 * r / mp.log((M + r) / (M - r))
            return L - (M - r**2 * (z0 - z) / (D * z))
        Fa, Fh = F(D_alg), F(D_hi)
        grid = [D_alg + (D_hi - D_alg) * k / 400 for k in range(401)]
        vals = [F(x) for x in grid]
        changes = sum(1 for u, v in zip(vals, vals[1:]) if (u < 0) != (v < 0))
        try:
            Ds = mp.findroot(F, (D_alg, D_hi), solver="anderson")
            if not (D_alg < Ds < D_hi):
                raise ValueError("anderson left the bracket")
        except Exception:                      # fall back to plain bisection on the bracket (F(D_alg) < 0 < F(D_hi))
            lo_, hi_ = D_alg, D_hi
            for _ in range(4 * mp.mp.dps):
                mid = (lo_ + hi_) / 2
                if F(mid) < 0:
                    lo_ = mid
                else:
                    hi_ = mid
            Ds = (lo_ + hi_) / 2
        z = zf(Ds)
        out.update(F_alg=Fa, F_hi=Fh, sign_changes=changes)
    M = M0 - Ds
    b, d = b0 + Ds, d0 + Ds
    S = dict(a=M + z, b=b, d=d, e=M - z, w=mp.sqrt(b * d))
    out.update(D_star=Ds, z=z, z0=z0, z_gt_half=(z0 == 0) or (z > z0 / 2), S=S,
               swapped=False)
    # certificate
    R1 = mp.matrix([[a0, w0], [w0, e0]])
    S1 = mp.matrix([[S["a"], S["w"]], [S["w"], S["e"]]])
    ev, V = mp.eigsy(S1)
    Rt = V.T * R1 * V
    K1t = mp.matrix(2, 2)
    for i in range(2):
        for j in range(2):
            li, lj = ev[i], ev[j]
            dd = 1 / li if abs(li - lj) < mp.mpf(10)**(-mp.mp.dps + 5) else (mp.log(li) - mp.log(lj)) / (li - lj)
            K1t[i, j] = Rt[i, j] * dd
    K1 = V * K1t * V.T
    ka, kw, ke = K1[0, 0], K1[0, 1], K1[1, 1]
    kb = b0 / S["b"] if S["b"] > 0 else mp.mpf(0)
    kd = d0 / S["d"] if S["d"] > 0 else mp.mpf(0)
    blk = mp.eigsy(mp.matrix([[kb, kw], [kw, kd]]))[0]
    lam = max(ka, ke, blk[0], blk[1])
    # relative entropy in bits
    ev_r = mp.eigsy(R1)[0]
    lnS1 = V * mp.diag([mp.log(x) for x in ev]) * V.T
    D2 = sum(ev_r[i] * mp.log(ev_r[i]) for i in range(2) if ev_r[i] > 0) - sum((R1 * lnS1)[i, i] for i in range(2))
    for p, s in ((b0, S["b"]), (d0, S["d"])):
        if p > 0:
            D2 += p * mp.log(p / s)
    out.update(lambda_max=lam, gap_bits=(lam - 1) / mp.log(2), E_R_bits=D2 / mp.log(2),
               trace=S["a"] + S["b"] + S["d"] + S["e"], ppt_edge=S["b"] * S["d"] - S["w"]**2,
               min_eig_S=min(ev[0], ev[1], S["b"], S["d"]))
    return out, S


def park(A1, A2, A3, A4, D):
    """Park's Eq. (10) parameters -> our X(a0,b0,d0,e0,w0) (apply 1 (x) sigma_x)."""
    return A2, A1, A4, A3, D


def park_sign_check(name, A1, A2, A3, A4, D):
    """Park's Theorem 3 fixes '+sqrt(Gamma)' in Eq. (37). Evaluate his Eqs. (37)-(38) at the r1 of the
    certified CSS and show which sign reproduces it (r2 from the CSS)."""
    o, S = theorem(*park(A1, A2, A3, A4, D))
    a, b, d, e, w = (S[k] for k in "abdew")
    if A2 < A3:                       # theorem() applied X (x) X internally; undo it
        a, e, b, d = e, a, d, b
    r1, r2, r3, r4, y = b, a, e, d, w  # Park's labels
    G = 16 * D * mp.sqrt(r1 * r4) - 8 * (2 * A1 + A2 + A3 + 2 * A4) * r1 + ((A2 - A3)**2 + 8 * A1 * (2 * A1 + A2 + A3))
    plus = ((4 * A1 + 3 * A2 + A3) - 4 * r1 + mp.sqrt(G)) / 4
    minus = ((4 * A1 + 3 * A2 + A3) - 4 * r1 - mp.sqrt(G)) / 4
    print(f"{name}: certified CSS in Park's labels r1={mp.nstr(r1, 9)} r2={mp.nstr(r2, 9)} r3={mp.nstr(r3, 9)} "
          f"r4={mp.nstr(r4, 9)} y={mp.nstr(y, 9)}; r4-(r1-(A1-A4))={mp.nstr(r4 - (r1 - (A1 - A4)), 3)}; Gamma={mp.nstr(G, 9)}; "
          f"Eq.(37) '+' gives r2={mp.nstr(plus, 9)}, '-' gives r2={mp.nstr(minus, 9)} -> sign that matches: "
          f"{'+' if abs(plus - r2) < abs(minus - r2) else '-'} (A2-A3={mp.nstr(A2 - A3, 3)})")


def report(name, args):
    o, S = theorem(*args)
    f = lambda x: mp.nstr(x, 15) if x is not None else "-"
    print(f"{name}: E_R={f(o.get('E_R_bits'))} bits  D*={f(o.get('D_star'))}  bracket=[{f(o['D_alg'])}, {f(o['D_hi'])}]"
          f"  F(alg)={f(o.get('F_alg'))} F(hi)={f(o.get('F_hi'))} sign_changes={o.get('sign_changes')}"
          f"  z>z0/2={o.get('z_gt_half')}  lambda_max(K^G)-1={mp.nstr(o['lambda_max'] - 1, 5)}  gap={mp.nstr(o['gap_bits'], 5)}")
    if S:
        print("    S* (a,b,d,e,w) =", ", ".join(mp.nstr(S[k], 12) for k in "abdew"),
              f" trace-1={mp.nstr(o['trace'] - 1, 3)} bd-w^2={mp.nstr(o['ppt_edge'], 3)} min_eig={mp.nstr(o['min_eig_S'], 6)}")
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--random", type=int, default=2000)
    ap.add_argument("--dps", type=int, default=40)
    ap.add_argument("--seed", type=int, default=20261220)
    a = ap.parse_args()
    mp.mp.dps = a.dps
    F = mp.mpf
    print("== PC-268 registered probes (b0=0, a0=1-x, d0=e0=x/2, w0=sqrt(49x(1-x)/200))")
    for t, x in (("3/4", F(1683) / 6691), ("1", F(187) / 500), ("4/3", F(2992) / 5809)):
        report(f"probe t={t}", (1 - x, F(0), x / 2, x / 2, mp.sqrt(49 * x * (1 - x) / 200)))
    print("== Park arXiv:1005.4777v1 examples (Park's (r1,r2,r3,r4,y) = our (b,a,e,d,w))")
    xi = 1 / mp.log(F(73) / 23)
    report("Park Eq.(46) Rains state [Park's CSS Eq.(47): r1=r4=y=1/6, r2=55/144, r3=41/144]",
           park(F(1) / 12, F(45907) / 90000 - 7 * xi / 150, F(29093) / 90000 + 7 * xi / 150, F(1) / 12, F(1201) / 3750 + 49 * xi / 3600))
    p, q1, q2, q3, q4 = F("0.66"), F("0.16"), F("0.03"), F("0.06"), F("0.09")
    report("Park Eq.(48) p=.66,q=(.16,.03,.06,.09) [Park's CSS Eq.(49): r1=.139198 r4=.169198 r2=.4059 r3=.2857 y=.1534665]",
           park(q3, p / 2 + q1, p / 2 + q2, q4, p / 2))
    p, q1, q2, q3, q4 = F("0.66"), F("0.05"), F("0.07"), F("0.04"), F("0.18")
    report("Park Eq.(48) p=.66,q=(.05,.07,.04,.18) [Park: CSS NOT of form (13)]",
           park(q3, p / 2 + q1, p / 2 + q2, q4, p / 2))
    print("== Park's sign in Eq. (37)")
    park_sign_check("Park Eq.(48) set 1 (A2>A3)", F("0.06"), F("0.33") + F("0.16"), F("0.33") + F("0.03"), F("0.09"), F("0.33"))
    park_sign_check("Park Eq.(48) set 2 (A2<A3, Park's exception)", F("0.04"), F("0.33") + F("0.05"), F("0.33") + F("0.07"), F("0.18"), F("0.33"))
    print(f"== {a.random} random entangled one-coherence X-states (seed {a.seed})")
    rng = random.Random(a.seed)
    worst_gap, worst_lam, bad, n = mp.mpf(0), mp.mpf(0), [], 0
    multi, noroot, branch = 0, 0, 0
    while n < a.random:
        kind = n % 4
        g = [rng.expovariate(1) for _ in range(4)]
        if kind == 1:   # strongly asymmetric
            g = [g[0] * 20, g[1] * 0.02, g[2] * 3, g[3] * 0.2]
        if kind == 2:   # one of b0, d0 zero
            g[1] = 0
        s = sum(g)
        a0, b0, d0, e0 = [F(x) / s for x in g]
        lo, hi = mp.sqrt(b0 * d0), mp.sqrt(a0 * e0)
        if hi <= lo or b0 + d0 == 0:
            continue
        u = rng.random() if kind != 3 else rng.random()**8   # kind 3: close to the separability edge
        w0 = lo + (hi - lo) * F(u)
        if not (lo < w0 < hi):
            continue
        n += 1
        try:
            o, S = theorem(a0, b0, d0, e0, w0)
        except Exception as ex:
            noroot += 1
            bad.append(("exception", [mp.nstr(x, 8) for x in (a0, b0, d0, e0, w0)], str(ex)[:80]))
            continue
        if o.get("sign_changes") not in (None, 1):
            multi += 1
        if not o["z_gt_half"]:
            branch += 1
        if o.get("F_alg") is not None and not (o["F_alg"] < 0 < o["F_hi"]):
            bad.append(("bracket sign", [mp.nstr(x, 8) for x in (a0, b0, d0, e0, w0)]))
        worst_gap = max(worst_gap, abs(o["gap_bits"]))
        worst_lam = max(worst_lam, o["lambda_max"] - 1)
        if o["lambda_max"] - 1 > mp.mpf(10)**(-a.dps + 10) or o["min_eig_S"] <= 0:
            bad.append(("certificate", [mp.nstr(x, 8) for x in (a0, b0, d0, e0, w0)], mp.nstr(o["lambda_max"] - 1, 5)))
    print(f"tested {n}: max |gap| = {mp.nstr(worst_gap, 5)} bits, max (lambda_max-1) = {mp.nstr(worst_lam, 5)}, "
          f"exceptions={noroot}, F with !=1 sign change on grid={multi}, z<=z0/2 cases={branch}, problems={len(bad)}")
    for x in bad[:20]:
        print("  PROBLEM", x)


if __name__ == "__main__":
    main()
