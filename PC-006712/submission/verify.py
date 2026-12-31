#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-006712 (PC-6712, revision of #15032):
  "Upscaling sediment abrasion and bed cover in bedrock rivers"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no numba, no network).
Reproduces every theorem, numerical table, 2x2 {Exner, E-D} x {linear, exponential}
factorial comparison (1-D step, 1-D periodic, 100-km network, bedrock canyon CPW),
exact quasi-static variance exceedance criterion + counterexample, grid/timestep
convergence checks, equilibrium profile inversions, and 6-river diagnostics reported
in SOLUTION.md, with explicit assertions.
"""

import time
import warnings
import numpy as np
from scipy.special import gamma, gammainc, gammaincc, i0e
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.signal import lfilter

# Enforce strict warning check (no overflow / divide-by-zero / invalid warnings)
warnings.simplefilter("error", RuntimeWarning)

t_start_total = time.perf_counter()

# Physical constants shared across cited literature
G_ACC = 9.81      # m/s^2
RHO_W = 1000.0    # kg/m^3
RHO_S = 2650.0    # kg/m^3
R_SUB = (RHO_S - RHO_W) / RHO_W  # 1.65

# ==============================================================================
# PART 1: STOCHASTIC UPSCALING, CORRECTION OF TUROWSKI (2021) NEGATIVE-FQs
#         BAND, AND DERIVATION OF alpha_eff & DELISLE-YANITES UPPER THRESHOLD
# ==============================================================================
print("=" * 80)
print("PART 1: STOCHASTIC TOOLS-AND-COVER UPSCALING (TUROWSKI 2021 & DELISLE-YANITES 2023)")
print("=" * 80)

def invgamma_pdf(Q, k):
    """Inverse-gamma PDF with E[Q*]=1 (Crave & Davy 2001; Turowski 2021 Eq. 1)."""
    return (k**(k + 1.0) / gamma(k + 1.0)) * np.exp(-k / Q) * (Q**(-(2.0 + k)))

def F_Qs_exact(k, m, q_wa, Qct, Qmax=np.inf):
    """
    Closed-form evaluation of Turowski (2021) Eq. (11):
      F_Qs = int_{Qct}^{Qmax} Q^{q_wa} (Q^m - Qct^m) pdf(Q) dQ.
    For Qmax = inf: converges iff k > m + q_wa - 1 (s1 = k + 1 - q_wa - m > 0),
    equaling Eq. (13) with unregularized upper incomplete gamma Gamma(a, c).
    For finite Qmax: converges for ALL k > 0 via substitution z = k / Q.
    """
    s1 = k + 1.0 - q_wa - m
    s2 = k + 1.0 - q_wa
    c_hi = k / Qct
    if np.isinf(Qmax):
        if s1 <= 0.0:
            return np.inf
        I1 = (k**m) * gamma(s1) * gammainc(s1, c_hi)
        I2 = (Qct**m) * gamma(s2) * gammainc(s2, c_hi)
        return (k**q_wa / gamma(k + 1.0)) * (I1 - I2)
    c_lo = k / Qmax
    I1, _ = quad(lambda z: np.exp(-z) * (z**(s1 - 1.0)), c_lo, c_hi, limit=200)
    I2, _ = quad(lambda z: np.exp(-z) * (z**(s2 - 1.0)), c_lo, c_hi, limit=200)
    return (k**q_wa / gamma(k + 1.0)) * ((k**m) * I1 - (Qct**m) * I2)

max_rel_err_1a = 0.0
for m, q_wa, Qct in [(1.0, 0.0, 0.15), (1.0, 0.4, 0.15), (1.0, 1.0, 0.15), (1.0, 0.0, 1.0)]:
    for k in [0.5, 1.2, 1.8, 2.5, 3.0]:
        if k > m + q_wa - 1.0:
            f_cf = F_Qs_exact(k, m, q_wa, Qct, np.inf)
            f_num, _ = quad(lambda Q: (Q**q_wa) * (Q**m - Qct**m) * invgamma_pdf(Q, k),
                            Qct, np.inf, limit=300)
            rel_err = abs(f_cf - f_num) / f_num
            max_rel_err_1a = max(max_rel_err_1a, rel_err)
            assert f_cf > 0.0 and rel_err < 1e-9, f"1A mismatch: {f_cf} vs {f_num}"
        else:
            assert np.isinf(F_Qs_exact(k, m, q_wa, Qct, np.inf))
            assert F_Qs_exact(k, m, q_wa, Qct, 100.0) > 0.0
print(f"[Theorem 1A] Verified F_Qs > 0 on k > m + q*wa - 1 (max rel err vs quad = {max_rel_err_1a:.2e})")

print("\nTable 1A: Closed-Form F_Qs (Liwu Table 2: m=1, wa=0.4, Qct*=0.15; Qmax=inf vs Qmax=100):")
print(f"  {'q':>3} {'k_crit':>6} | {'k=0.5':>14} | {'k=1.2':>14} | {'k=1.8':>14} | {'k=3.0':>14}")
for q in [0.0, 1.0, 2.5]:
    q_wa = q * 0.4
    kc = 1.0 + q_wa - 1.0
    cells = []
    for k in [0.5, 1.2, 1.8, 3.0]:
        vi = F_Qs_exact(k, 1.0, q_wa, 0.15, np.inf)
        vt = F_Qs_exact(k, 1.0, q_wa, 0.15, 100.0)
        s_inf = "inf" if np.isinf(vi) else f"{vi:.3f}"
        cells.append(f"{s_inf:>5} ({vt:5.3f})")
    print(f"  {q:3.1f} {kc:6.2f} | " + " | ".join(cells))

def find_spurious_neg_band_FQs(q_wa, Qct=0.15, m=1.0):
    ks = np.linspace(0.01, 5.0, 5000)
    neg = []
    for k in ks:
        a1 = k + 1.0 - q_wa - m
        a2 = k + 1.0 - q_wa
        if a1 <= 0.0:
            continue
        c = k / Qct
        val = (k**m) * (gamma(a1) - gammainc(a1, c)) - (Qct**m) * (gamma(a2) - gammainc(a2, c))
        if val <= 0.0:
            neg.append(k)
    return neg[0], neg[-1]

print("\nForensic check of Gamma(a) - P(a, c) artifact (Table 2: m=1, wa=0.4, Qct*=0.15):")
for q, q_wa, exp_lo, exp_hi in [(0.0, 0.0, 1.00, 2.19), (1.0, 0.4, 1.40, 2.55), (2.5, 1.0, 2.00, 3.12)]:
    lo, hi = find_spurious_neg_band_FQs(q_wa)
    assert abs(lo - exp_lo) < 0.02 and abs(hi - exp_hi) < 0.02
    print(f"  F_Qs (q={q:3.1f}, q*wa={q_wa:.1f}): spurious negative band k in [{lo:.3f}, {hi:.3f}] (matches Figs. 3 & 4A)")

ks_sp = np.linspace(0.05, 5.0, 2000)
spim_bug = []
for k in ks_sp:
    a1 = k + 0.5
    a2 = k + 1.0
    c = k / 0.15
    v = ((k**0.5) * (gamma(a1) - gammainc(a1, c)) - (0.15**0.5) * (gamma(a2) - gammainc(a2, c))) / gamma(k + 1.0)
    spim_bug.append(v)
spim_bug = np.array(spim_bug)
neg_sp = ks_sp[(ks_sp > 0.2) & (spim_bug <= 0.0)]
assert 0.58 < neg_sp[0] < 0.63 and 1.85 < neg_sp[-1] < 1.90
print(f"  SPIM Eq. (E3) (m'=0.5, Qce*=0.15): spurious negative band k in [{neg_sp[0]:.3f}, {neg_sp[-1]:.3f}], "
      f"v(5.0)={spim_bug[-1]:.3f} (matches Fig. 7A)")

def analyze_coupled_qs(k, eta, r_bar, m=1.0, q_wa=0.0, wa=0.4, Qct=0.15, Qmax=100.0):
    Z = gammaincc(k + 1.0, k / Qmax)
    s_eta = k + 1.0 - eta
    num_m, _ = quad(lambda z: np.exp(-z) * (z**(s_eta - 1.0)), k / Qmax, np.inf, limit=200)
    M_eta = (k**eta / gamma(k + 1.0)) * num_m / Z
    F_Qs = F_Qs_exact(k, m, q_wa, Qct, Qmax) / Z
    A_r = r_bar * F_Qs / M_eta
    alpha_eff = eta - (m + q_wa)

    def r_fn(Q):
        return np.inf if Q <= Qct else A_r * (Q**(eta - q_wa)) / (Q**m - Qct**m)

    if alpha_eff > 0.0:
        Q_opt = Qct * ((eta - q_wa) / alpha_eff)**(1.0 / m)
        r_min = r_fn(Q_opt)
        if r_min < 1.0:
            Q_low = brentq(lambda Q: r_fn(Q) - 1.0, Qct * (1.0 + 1e-12), Q_opt)
            Q_high = brentq(lambda Q: r_fn(Q) - 1.0, Q_opt, Qmax) if r_fn(Qmax) > 1.0 else Qmax
        else:
            Q_low, Q_high = np.nan, np.nan
    else:
        r_min = r_fn(Qmax)
        Q_low = brentq(lambda Q: r_fn(Q) - 1.0, Qct * (1.0 + 1e-12), Qmax) if r_min < 1.0 else np.nan
        Q_high = Qmax if r_min < 1.0 else np.nan

    pts = sorted(set(p for p in [Qct, Q_low, Q_high] if np.isfinite(p) and 0.0 < p < Qmax))
    edges = [0.0] + pts + [Qmax]

    def integ(fn):
        tot = 0.0
        for a, b in zip(edges[:-1], edges[1:]):
            v, _ = quad(lambda Q: fn(Q) * invgamma_pdf(Q, k) / Z, a, b, limit=200, epsabs=1e-11, epsrel=1e-10)
            tot += v
        return tot

    C_fn = lambda Q: 1.0 if Q <= Qct else min(1.0, r_fn(Q))
    q_eff = integ(lambda Q: (Q**(eta - wa)) / M_eta)
    C_bar = integ(C_fn)
    I_qs = integ(lambda Q: ((Q**(eta - wa)) / M_eta) * (1.0 - C_fn(Q)))
    cov_qC = q_eff * (1.0 - C_bar) - I_qs
    r_at_mean = r_bar * F_Qs / (1.0 - Qct**m)
    I_mean = max(0.0, 1.0 - r_at_mean)
    I_hom = q_eff * max(0.0, 1.0 - r_bar)
    assert abs(I_qs - (q_eff * (1.0 - C_bar) - cov_qC)) < 1e-12
    return dict(alpha_eff=alpha_eff, Q_low=Q_low, Q_high=Q_high, r_min=r_min,
                C_bar=C_bar, I_qs=I_qs, I_mean=I_mean, I_hom=I_hom, cov=cov_qC)

print("\nTable 1B: Coupled Supply-Discharge Quasi-Static Upscaling (m=1, q=0, wa=0.4, Qct*=0.15, r_bar=0.50, Qmax=100):")
print(f"  {'k':>3} {'eta':>3} {'a_eff':>5} | {'Q_low':>6} {'Q_high':>7} {'r_min':>5} | {'C_bar':>5} {'I_qs':>6} {'I_mean':>6} {'Cov':>8}")
for k, eta in [(0.5, 0.0), (0.5, 1.0), (0.5, 2.0), (0.5, 2.5), (3.0, 0.0), (3.0, 1.0), (3.0, 2.0), (3.0, 2.5)]:
    r = analyze_coupled_qs(k, eta, 0.50)
    print(f"  {k:3.1f} {eta:3.1f} {r['alpha_eff']:+5.1f} | {r['Q_low']:6.2f} {r['Q_high']:7.2f} {r['r_min']:5.3f} | "
          f"{r['C_bar']:5.3f} {r['I_qs']:6.4f} {r['I_mean']:6.4f} {r['cov']:+8.4f}")
    if (k, eta) == (0.5, 2.5):
        assert r["C_bar"] < 0.11 and (r["I_mean"] / r["I_qs"]) > 9.0

r_ex = analyze_coupled_qs(3.0, 2.0, 0.50, Qct=0.15)
r_bur_crit = 0.50 / r_ex["r_min"]
assert r_ex["r_min"] < 0.50 and r_bur_crit > 1.0
r_bur_above = analyze_coupled_qs(3.0, 2.0, r_bur_crit * 1.02, Qct=0.15)
assert r_bur_above["r_min"] > 1.0 and r_bur_above["I_qs"] == 0.0
print(f"[Theorem 1B] Proved r_min <= r_bar: at k=3.0, eta=2.0, Qct*=0.15, Local-QS shuts off only at super-grade "
      f"r_bar_bur={r_bur_crit:.3f} > 1 (vs mass-conserving aggradation cutoff r_bar=1)")


# ==============================================================================
# PART 2: UNIVERSAL MASS-CONSERVING CAPACITY-WEIGHTED COVER-VARIANCE THEOREM,
#         NECESSARY & SUFFICIENT QS EXCEEDANCE CRITERION, LINDLEY QUEUE LIMIT
# ==============================================================================
print("\n" + "=" * 80)
print("PART 2: UNIVERSAL MASS-CONSERVING COVER-VARIANCE THEOREM & DYNAMIC STORAGE")
print("=" * 80)

def verify_local_qs_bound_violation(k, eta, r_bar, Qct=0.15, Qmax=100.0):
    """
    Verify identity:
      E_qs/(beta*qac_bar) - r_bar*(1 - r_bar) = Delta_loss*(2*r_bar - 1 - Delta_loss) - Var_Q(C_qs),
    where Delta_loss = r_bar - mu_Q = (r_bar - r_act) + f_exc.
    """
    Z = gammaincc(k + 1.0, k / Qmax)
    qac_bar, _ = quad(lambda Q: (Q - Qct) * invgamma_pdf(Q, k) / Z, Qct, Qmax, limit=200)
    qs_bar, _ = quad(lambda Q: (Q**eta) * invgamma_pdf(Q, k) / Z, 0.0, Qmax, limit=200)
    A_r = r_bar * (qac_bar / qs_bar)
    r_fn = lambda Q: np.inf if Q <= Qct else A_r * (Q**eta) / (Q - Qct)
    C_fn = lambda Q: min(1.0, r_fn(Q))

    pts = []
    if eta > 1.0:
        Q_opt = Qct * eta / (eta - 1.0)
        if r_fn(Q_opt) < 1.0:
            pts.append(brentq(lambda Q: r_fn(Q) - 1.0, Qct * (1.0 + 1e-12), Q_opt))
            if r_fn(Qmax) > 1.0:
                pts.append(brentq(lambda Q: r_fn(Q) - 1.0, Q_opt, Qmax))
    elif r_fn(Qmax) < 1.0:
        pts.append(brentq(lambda Q: r_fn(Q) - 1.0, Qct * (1.0 + 1e-12), Qmax))
    edges = sorted(set([Qct] + [p for p in pts if Qct < p < Qmax] + [Qmax]))

    def E_Q(fn):
        return sum(quad(lambda Q: fn(Q) * ((Q - Qct) / qac_bar) * invgamma_pdf(Q, k) / Z,
                        a, b, limit=200, epsabs=1e-12, epsrel=1e-11)[0]
                   for a, b in zip(edges[:-1], edges[1:]))

    r_act, _ = quad(lambda Q: r_bar * ((Q**eta) / qs_bar) * invgamma_pdf(Q, k) / Z, Qct, Qmax, limit=200)
    mu_Q = E_Q(C_fn)
    var_Q = E_Q(lambda Q: (C_fn(Q) - mu_Q)**2)
    f_exc = r_act - mu_Q
    d_loss = r_bar - mu_Q
    E_qs = E_Q(lambda Q: C_fn(Q) * (1.0 - C_fn(Q)))
    E_ceil = r_bar * (1.0 - r_bar)
    gain = d_loss * (2.0 * r_bar - 1.0 - d_loss)
    assert abs(E_qs - (mu_Q * (1.0 - mu_Q) - var_Q)) < 1e-10
    assert abs((E_qs - E_ceil) - (gain - var_Q)) < 1e-10
    return E_qs, E_ceil, mu_Q, f_exc, d_loss, gain, var_Q

print("Table 2A: Local-QS Mass-Loss Criterion E_qs - r(1-r) = Delta_loss*(2r-1-Delta_loss) - Var_Q(C):")
print(f"  {'k':>3} {'r_bar':>5} {'eta':>3} | {'E_qs':>7} {'Ceiling':>7} {'QS/Ceil':>7} | {'mu_Q':>5} {'f_exc':>5} {'D_loss':>6} {'Gain':>8} {'Var_Q(C)':>8}")
for r_bar, k, eta in [(0.50, 0.5, 0.0), (0.50, 0.5, 2.0), (0.90, 0.5, 0.0), (0.90, 0.5, 2.0), (0.90, 3.0, 0.0), (0.90, 3.0, 2.0)]:
    eqs, ec, mq, fex, dl, gn, vq = verify_local_qs_bound_violation(k, eta, r_bar)
    print(f"  {k:3.1f} {r_bar:5.2f} {eta:3.1f} | {eqs:7.5f} {ec:7.5f} {eqs/ec:7.3f} | {mq:5.3f} {fex:5.3f} {dl:6.3f} {gn:+8.5f} {vq:8.5f}")
    if r_bar == 0.90 and k == 0.5 and eta == 0.0:
        assert eqs > 1.15 * ec and vq < gn
    if r_bar == 0.90 and k == 3.0 and eta == 2.0:
        assert eqs > 1.35 * ec and vq < gn

# Explicit verification of Reviewer Point 2 counterexample (q_ac=1, q_in in {1.8, 0} w.p. 1/2):
q_in_ce = np.array([1.8, 0.0])
q_ac_ce = np.array([1.0, 1.0])
r_ce = float(np.mean(q_in_ce))
C_qs_ce = np.minimum(1.0, q_in_ce / q_ac_ce)
mu_Q_ce = float(np.mean(q_ac_ce * C_qs_ce))
var_Q_ce = float(np.mean(q_ac_ce * (C_qs_ce - mu_Q_ce)**2))
f_exc_ce = float(np.mean(np.maximum(0.0, q_in_ce - q_ac_ce)))
d_loss_ce = r_ce - mu_Q_ce
E_qs_ce = float(np.mean(q_ac_ce * C_qs_ce * (1.0 - C_qs_ce)))
ceil_ce = r_ce * (1.0 - r_ce)
gain_ce = d_loss_ce * (2.0 * r_ce - 1.0 - d_loss_ce)
assert abs(r_ce - 0.9) < 1e-15 and abs(f_exc_ce - 0.4) < 1e-15 and abs(E_qs_ce) < 1e-15
assert abs((E_qs_ce - ceil_ce) - (gain_ce - var_Q_ce)) < 1e-15
assert var_Q_ce > gain_ce  # Variance penalty 0.25 outweighs mean-shift gain 0.16!
print(f"[Theorem 2 / Point 2 Counterexample] q_ac=1, q_in in {{1.8,0}} (p=1/2): r={r_ce:.2f}, f_exc={f_exc_ce:.2f}, "
      f"mu_Q={mu_Q_ce:.2f}, Gain={gain_ce:.4f} < Var_Q={var_Q_ce:.4f} => E_qs={E_qs_ce:.4f} < Ceil={ceil_ce:.4f} "
      f"(diff={E_qs_ce-ceil_ce:+.4f})")
print("[Theorem 2] Necessary & sufficient criterion E_qs > r(1-r) <=> Var_Q(C_qs) < Delta_loss*(2r-1-Delta_loss) verified to <1e-10!")

# Overflow-free analytical step integrators for dynamic storage ODE:
#   De_C * d(chi)/dt = qin - qcap * C(chi)
def exp_cover_step_exact(chi0, qin, qcap, De_C):
    if qcap <= 0.0:
        chi1 = chi0 + qin / De_C
        a = qin / De_C
        J1 = np.exp(-min(700.0, chi0)) * ((-np.expm1(-min(700.0, a))) / a if a > 1e-12 else 1.0)
        return chi1, 1.0 - J1, 0.0
    a = (qin - qcap) / De_C
    b = qcap / De_C
    e0 = np.exp(-min(700.0, chi0))
    if abs(a) < 1e-10:
        dchi = np.log1p(b * e0)
        chi1 = chi0 + dchi
        J1 = dchi / b
    elif a > 0.0:
        log_corr = np.log1p((b / a) * e0 * (-np.expm1(-min(700.0, a))))
        chi1 = chi0 + a + log_corr
        J1 = log_corr / b
    else:
        c = -a
        t1 = chi0 - c
        t2 = np.log(b / c) + np.log(-np.expm1(-min(700.0, c)))
        chi1 = max(0.0, float(np.logaddexp(t1, t2)))
        J1 = (np.log1p(np.exp(t2 - t1)) if t1 > t2 + 20.0 else max(0.0, chi1 - t1)) / b
    e1 = np.exp(-min(700.0, chi1))
    E_step = max(0.0, qin * J1 - De_C * (e0 - e1))
    return chi1, 1.0 - J1, E_step

def lin_cover_step_exact(chi0, qin, qcap, De_C):
    if qcap <= 0.0:
        chi1 = chi0 + qin / De_C
        if chi0 >= 1.0:
            c_avg = 1.0
        elif chi1 <= 1.0:
            c_avg = 0.5 * (chi0 + chi1)
        else:
            t1 = (1.0 - chi0) * De_C / qin
            c_avg = 0.5 * (chi0 + 1.0) * t1 + (1.0 - t1)
        return chi1, c_avg, 0.0
    t_rem = 1.0
    ch = chi0
    ic1 = 0.0
    ic2 = 0.0
    rate = qcap / De_C
    cheq = qin / qcap
    for _ in range(2):
        if t_rem <= 1e-13:
            break
        if ch >= 1.0 and (qin >= qcap or ch > 1.0):
            drift = (qin - qcap) / De_C
            if drift >= 0.0:
                ch += drift * t_rem
                ic1 += t_rem
                ic2 += t_rem
                t_rem = 0.0
            else:
                th = (1.0 - ch) / drift
                du = min(t_rem, th)
                ch += drift * du
                ic1 += du
                ic2 += du
                t_rem -= du
                if du == th:
                    ch = 1.0 - 1e-14
        else:
            if cheq > 1.0:
                th = -np.log(max(1e-300, (1.0 - cheq) / (ch - cheq))) / rate
                du = min(t_rem, th)
            else:
                du = t_rem
            ac = cheq
            bc = ch - cheq
            e1 = np.exp(-min(700.0, rate * du))
            e2 = e1 * e1
            ic1 += ac * du + bc * (1.0 - e1) / rate
            ic2 += (ac * ac) * du + 2.0 * ac * bc * (1.0 - e1) / rate + (bc * bc) * (1.0 - e2) / (2.0 * rate)
            ch = ac + bc * e1
            if cheq > 1.0 and du < t_rem:
                ch = 1.0 + 1e-14
            t_rem -= du
    return ch, ic1, qcap * max(0.0, ic1 - ic2)

for (c0_t, qi_t, qc_t, de_t) in [(0.5, 0.2, 1.0, 1.0), (2.0, 3.0, 1.0, 0.1), (500.0, 0.1, 1.0, 1e-3)]:
    c1, cav, est = exp_cover_step_exact(c0_t, qi_t, qc_t, de_t)
    assert np.isfinite(c1) and np.isfinite(est) and est >= 0.0
    if de_t >= 0.1:
        dt_r = 1.0 / 2000; ch_r = c0_t; e_r = 0.0
        for _ in range(2000):
            k1 = (qi_t - qc_t * (1.0 - np.exp(-ch_r))) / de_t
            cm = 1.0 - np.exp(-(ch_r + 0.5 * dt_r * k1))
            e_r += dt_r * qc_t * cm * (1.0 - cm)
            ch_r += dt_r * (qi_t - qc_t * cm) / de_t
        assert abs(c1 - ch_r) < 1e-6 and abs(est - e_r) < 1e-6

rng_mc = np.random.default_rng(42)
N_mc = 45000
burn_mc = 10000
k_mc = 0.8
Qct_mc = 0.15
G_mc = rng_mc.gamma(k_mc + 1.0, 1.0, int(N_mc * 1.15))
Q_mc = k_mc / G_mc[G_mc >= k_mc / 100.0][:N_mc]
qac_mc = np.maximum(0.0, Q_mc - Qct_mc)
qac_hat_mc = qac_mc / np.mean(qac_mc)

def run_mc_storage(De_C, r_bar, eta, cover_type="linear", phi_arr=None):
    qs_hat = (Q_mc**eta) / np.mean(Q_mc**eta)
    chi = r_bar if cover_type == "linear" else -np.log(1.0 - r_bar)
    step_fn = lin_cover_step_exact if cover_type == "linear" else exp_cover_step_exact
    n_eff = N_mc - burn_mc
    E_tot = 0.0; E_phi_tot = 0.0; C_w_tot = 0.0; C_phi_tot = 0.0; q_w_tot = 0.0; q_phi_tot = 0.0
    for i in range(N_mc):
        chi, c_avg, e_st = step_fn(chi, r_bar * qs_hat[i], qac_hat_mc[i], De_C)
        if i >= burn_mc:
            E_tot += e_st; q_w_tot += qac_hat_mc[i]; C_w_tot += qac_hat_mc[i] * c_avg
            if phi_arr is not None:
                pw = phi_arr[i] * qac_hat_mc[i]
                q_phi_tot += pw; C_phi_tot += pw * c_avg; E_phi_tot += phi_arr[i] * e_st
    E_mean = E_tot / n_eff
    mu_Q = C_w_tot / q_w_tot
    if phi_arr is not None:
        return E_phi_tot / q_phi_tot, mu_Q, C_phi_tot / q_phi_tot
    return E_mean, mu_Q

print(f"\nTable 2B: Dynamic Storage Transition across De_C ({N_mc-burn_mc} floods, k={k_mc}, Qct*={Qct_mc}):")
print(f"  {'r_bar':>5} {'eta':>3} | {'E_qs':>7} | {'De=1e-3':>8} {'De=1':>8} {'De=10':>8} {'De=1e3':>8} | {'EXP(De=1)':>9} {'Ceil':>7}")
for r_bar in [0.50, 0.90]:
    ceil = r_bar * (1.0 - r_bar)
    for eta in [0.0, 2.0]:
        qs_h = (Q_mc**eta) / np.mean(Q_mc**eta)
        c_qs_mc = np.minimum(1.0, r_bar * qs_h / np.maximum(1e-30, qac_hat_mc))
        e_qs_mc = float(np.mean(qac_hat_mc * c_qs_mc * (1.0 - c_qs_mc)))
        e_lin = [run_mc_storage(de, r_bar, eta, "linear")[0] for de in [1e-3, 1.0, 10.0, 1e3]]
        e_exp1 = run_mc_storage(1.0, r_bar, eta, "exp")[0]
        assert e_lin[0] < e_lin[1] < e_lin[2] < e_lin[3] <= ceil * 1.04
        assert e_exp1 > e_lin[1]
        print(f"  {r_bar:5.2f} {eta:3.1f} | {e_qs_mc:7.5f} | {e_lin[0]:8.5f} {e_lin[1]:8.5f} {e_lin[2]:8.5f} {e_lin[3]:8.5f} | {e_exp1:9.5f} {ceil:7.5f}")

phi_wa = Q_mc**(-0.4)
print("\nTable 2C: Variable-Width Generalization (W ~ Q^{0.4}, r_bar=0.80, ceiling=0.16000):")
for eta in [0.0, 2.0]:
    ep_lo, mq_lo, mp_lo = run_mc_storage(0.01, 0.80, eta, "exp", phi_wa)
    ep_hi, mq_hi, mp_hi = run_mc_storage(1e3, 0.80, eta, "exp", phi_wa)
    if eta == 0.0:
        assert mp_lo - mq_lo > 0.05
    else:
        assert mp_lo - mq_lo < -0.02
    assert abs(mp_hi - mq_hi) < 0.005
    print(f"  eta={eta:3.1f} | De=0.01: E_phi={ep_lo:.5f}, Delta_phi={mp_lo-mq_lo:+.4f} | De=1e3: E_phi={ep_hi:.5f}, Delta_phi={mp_hi-mq_hi:+.4f}")


# ==============================================================================
# PART 3: EXNER vs. E-D DISPERSION, BESSEL STEP RESPONSE & 2x2 SHIMANTO 1-D PDEs
# ==============================================================================
print("\n" + "=" * 80)
print("PART 3: EXNER vs. E-D (SAME-COVER & 2x2 FACTORIAL) DISPERSION, BESSEL & 1-D PDEs")
print("=" * 80)

Cz_sh, Q_sh, B_sh, D_sh, I_fl_sh, lam_sh, Hstar_sh, L_sh, S_sh = 10.0, 300.0, 100.0, 0.02, 0.05, 0.35, 1.0, 20000.0, 0.0026
tau_star_sh = ((Q_sh**2 / (Cz_sh**2 * G_ACC * B_sh**2))**(1.0 / 3.0)) * (S_sh**(2.0 / 3.0)) / (R_SUB * D_sh)
qac_sh = 4.0 * np.sqrt(R_SUB * G_ACC * D_sh) * D_sh * ((tau_star_sh - 0.0495)**1.5)
Qac_yr_sh = I_fl_sh * qac_sh * B_sh * RHO_S * 365.25 * 86400.0 / 1e3
T_exner_sh_days = ((1.0 - lam_sh) * L_sh * Hstar_sh / qac_sh) / 86400.0
T_exner_sh_yr = T_exner_sh_days / (I_fl_sh * 365.25)
assert abs(tau_star_sh - 0.120) < 0.002 and abs(Qac_yr_sh - 3.56e5) < 0.1e5
print(f"Shimanto verification (Zhang 2015): tau*={tau_star_sh:.4f} (pub: 0.12), Qac={Qac_yr_sh:.2e} t/yr (pub: 3.5e5), "
      f"T_Exner_lin={T_exner_sh_days:.1f} flood-days ({T_exner_sh_yr:.2f} yr)")

def ed_cover_step_exact(t_hat, alpha_0, Da):
    tau = Da * alpha_0 * t_hat
    if tau <= 0.0:
        return 0.0
    v, _ = quad(lambda u: 2.0 * u * np.exp(-((u - np.sqrt(Da))**2)) * i0e(2.0 * np.sqrt(Da) * u),
                0.0, np.sqrt(tau), limit=200)
    return v

max_tmean_err = 0.0
for a0, Da in [(1.0, 0.5), (1.0, 1.0), (0.50, 1.0), (0.10, 1.0), (0.05, 0.5), (0.05, 5.0)]:
    tm_num, _ = quad(lambda t: 1.0 - ed_cover_step_exact(t, a0, Da), 0.0, 100.0 / (a0 * min(1.0, Da)), limit=200)
    tm_ex = (1.0 + 1.0 / Da) / a0
    err = abs(tm_num - tm_ex) / tm_ex
    max_tmean_err = max(max_tmean_err, err)
    assert err < 1e-12
print(f"[Theorem 3] Verified T_mean^ED(C)/T_mean^Exner(C) = 1 + 1/Da (same cover) and "
      f"T_mean^ED(exp)/T_mean^Exner(lin) = (1 + 1/Da)/(1 - C0) vs Bessel quad to {max_tmean_err:.2e}")

print("\nTable 3A-i: Conservation-Scheme Ratio ALONE (Same Cover Law — Linear OR Exponential; independent of C0):")
print(f"  {'Da_xi':>6} {'xi/L':>6} | {'T_mean^ED/T_Ex':>14} | {'T_90^ED/T_Ex':>12}")
t90_same_map = {}
for Da in [0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0]:
    hi = 5.0 * (1.0 + 1.0 / Da)
    while ed_cover_step_exact(hi, 1.0, Da) < 0.90:
        hi *= 2.0
    t90_s = brentq(lambda t: ed_cover_step_exact(t, 1.0, Da) - 0.90, 0.0, hi)
    t90_same_map[Da] = t90_s
    print(f"  {Da:6.2f} {1.0/Da:6.2f} | {1.0+1.0/Da:13.2f}x | {t90_s:11.3f}x")
assert abs(t90_same_map[0.5] - 6.770) < 0.01 and abs(t90_same_map[1.0] - 4.338) < 0.01 and abs(t90_same_map[0.1] - 25.307) < 0.02

print("\nTable 3A-ii: Cover-Law Ratio ALONE 1/(1-C0) (Exp vs Lin, same scheme) & Combined ED_exp/Exner_lin:")
print(f"  {'C0':>4} | {'Cover 1/(1-C0)':>14} | {'ED_exp/Ex_lin (T_90)':>30}")
print(f"  {'':>4} | {'(Ex_exp/Ex_lin)':>14} | {'Da=0.5':>9} {'Da=1.0':>9} {'Da=5.0':>9}")
for C0 in [0.50, 0.80, 0.90, 0.95, 0.98]:
    fac = 1.0 / (1.0 - C0)
    print(f"  {C0:4.2f} | {fac:13.1f}x | {fac*t90_same_map[0.5]:9.2f} {fac*t90_same_map[1.0]:9.2f} {fac*t90_same_map[5.0]:9.2f}")

def solve_1d_step(scheme, C0, delta_frac, Da=1.0, Nx=100, t_end_hat=250.0):
    dx = 1.0 / Nx
    is_lin = scheme.endswith("_lin")
    is_ed = scheme.startswith("ed_")
    chi = np.full(Nx, C0 if is_lin else -np.log(1.0 - C0), dtype=float)
    q_in = C0 * (1.0 + delta_frac)
    denom_C = min(1.0, q_in) - C0
    if is_ed:
        dt = min(0.05 / max(Da, 0.2), 0.02) if is_lin else min(0.25 / max(Da, 0.2), 0.1)
    else:
        dt = 0.4 * dx
    n_steps = int(np.ceil(t_end_hat / dt))
    dt = t_end_hat / n_steps
    e_da = np.exp(-Da * dx)
    b_f, a_f = np.array([1.0 - e_da]), np.array([1.0, -e_da])
    T_mean = 0.0
    T_90 = np.nan
    for s in range(1, n_steps + 1):
        Cv = np.minimum(1.0, chi) if is_lin else (1.0 - np.exp(-np.minimum(700.0, chi)))
        if is_ed:
            qo, _ = lfilter(b_f, a_f, Cv, zi=np.array([e_da * q_in]))
            qi = np.empty_like(qo); qi[0] = q_in; qi[1:] = qo[:-1]
            chm = np.maximum(0.0, chi + 0.5 * dt * (qi - qo) / dx)
            cm = np.minimum(1.0, chm) if is_lin else (1.0 - np.exp(-np.minimum(700.0, chm)))
            qo2, _ = lfilter(b_f, a_f, cm, zi=np.array([e_da * q_in]))
            qi2 = np.empty_like(qo2); qi2[0] = q_in; qi2[1:] = qo2[:-1]
            chi = np.maximum(0.0, chi + dt * (qi2 - qo2) / dx)
        else:
            qi = np.empty_like(Cv); qi[0] = q_in; qi[1:] = Cv[:-1]
            chm = np.maximum(0.0, chi + 0.5 * dt * (qi - Cv) / dx)
            cm = np.minimum(1.0, chm) if is_lin else (1.0 - np.exp(-np.minimum(700.0, chm)))
            qi2 = np.empty_like(cm); qi2[0] = q_in; qi2[1:] = cm[:-1]
            chi = np.maximum(0.0, chi + dt * (qi2 - cm) / dx)
        C_end = min(1.0, chi[-1]) if is_lin else (1.0 - np.exp(-min(700.0, chi[-1])))
        R_C = (C_end - C0) / denom_C
        T_mean += (1.0 - R_C) * dt
        if np.isnan(T_90) and R_C >= 0.90:
            T_90 = s * dt
    return T_mean, T_90

print("\nTable 3B: Nonlinear 1-D PDE Step Verification Across All 4 Schemes (Nx=100):")
for sch, C0, Da, t_end in [
    ("exner_lin", 0.90, 1.0, 15.0),
    ("ed_lin",    0.90, 1.0, 35.0),
    ("ed_lin",    0.90, 0.5, 55.0),
    ("exner_exp", 0.90, 1.0, 60.0),
    ("ed_exp",    0.90, 1.0, 260.0),
    ("exner_exp", 0.95, 1.0, 120.0),
    ("ed_exp",    0.95, 1.0, 520.0),
    ("ed_exp",    0.95, 0.5, 800.0),
]:
    a0 = 1.0 if sch.endswith("_lin") else (1.0 - C0)
    tm_an = ((1.0 + 1.0 / Da) if sch.startswith("ed_") else 1.0) / a0
    tm_inf, t90_inf = solve_1d_step(sch, C0, +1e-4, Da=Da, Nx=100, t_end_hat=t_end)
    tm_pos, _ = solve_1d_step(sch, C0, +0.02, Da=Da, Nx=100, t_end_hat=t_end * 1.5)
    tm_neg, _ = solve_1d_step(sch, C0, -0.02, Da=Da, Nx=100, t_end_hat=t_end)
    assert abs(tm_inf - tm_an) / tm_an < 0.008, f"{sch} err too big: {tm_inf} vs {tm_an}"
    if sch.endswith("_lin"):
        assert abs(tm_pos / tm_neg - 1.0) < 1e-4  # Linear cover has ZERO +/-2% asymmetry!
    print(f"  {sch:9s} C0={C0:.2f} Da={Da:.1f} | Analytic={tm_an:5.2f} | PDE(+0.01%)={tm_inf:5.2f} "
          f"(err {abs(tm_inf-tm_an)/tm_an:.2%}), T90={t90_inf:6.2f} | Asym(+2%/-2%): {tm_pos:5.2f}/{tm_neg:5.2f} ({tm_pos/tm_neg:.2f}x)")

def solve_1d_periodic(scheme, C0, amp, period_hat, Da=1.0, Nx=60, n_cycles_avg=3, dt_scale=1.0):
    dx = 1.0 / Nx
    is_lin = scheme.endswith("_lin")
    is_ed = scheme.startswith("ed_")
    chi = np.full(Nx, C0 if is_lin else -np.log(1.0 - C0), dtype=float)
    dt_base = min(0.25 / max(Da, 0.2), period_hat / 80.0) if is_ed else min(0.4 * dx, period_hat / 80.0)
    steps_per_cycle = max(40, int(np.ceil(period_hat / (dt_base * dt_scale))))
    dt = period_hat / steps_per_cycle
    a0 = 1.0 if is_lin else (1.0 - C0)
    T_eq = ((1.0 + 1.0 / Da) if is_ed else 1.0) / a0
    n_burn = min(400, max(4, int(np.ceil(3.0 * T_eq / period_hat))))
    e_da = np.exp(-Da * dx)
    b_f, a_f = np.array([1.0 - e_da]), np.array([1.0, -e_da])
    E_prof = np.zeros(Nx)
    burn_steps = n_burn * steps_per_cycle
    for s in range((n_burn + n_cycles_avg) * steps_per_cycle):
        q0 = C0 * (1.0 + amp * np.sin(2.0 * np.pi * (s * dt) / period_hat))
        qm = C0 * (1.0 + amp * np.sin(2.0 * np.pi * ((s + 0.5) * dt) / period_hat))
        Cv = np.minimum(1.0, chi) if is_lin else (1.0 - np.exp(-np.minimum(700.0, chi)))
        if is_ed:
            qo, _ = lfilter(b_f, a_f, Cv, zi=np.array([e_da * q0]))
            qi = np.empty_like(qo); qi[0] = q0; qi[1:] = qo[:-1]
            chm = np.maximum(0.0, chi + 0.5 * dt * (qi - qo) / dx)
            cm = np.minimum(1.0, chm) if is_lin else (1.0 - np.exp(-np.minimum(700.0, chm)))
            qo2, _ = lfilter(b_f, a_f, cm, zi=np.array([e_da * qm]))
            qi2 = np.empty_like(qo2); qi2[0] = qm; qi2[1:] = qo2[:-1]
            k2 = (qi2 - qo2) / dx
            chi = np.maximum(0.0, chi + dt * k2)
            q_avg = cm + k2 / Da
            C_m = cm
        else:
            qi = np.empty_like(Cv); qi[0] = q0; qi[1:] = Cv[:-1]
            chm = np.maximum(0.0, chi + 0.5 * dt * (qi - Cv) / dx)
            cm = np.minimum(1.0, chm) if is_lin else (1.0 - np.exp(-np.minimum(700.0, chm)))
            qi2 = np.empty_like(cm); qi2[0] = qm; qi2[1:] = cm[:-1]
            chi = np.maximum(0.0, chi + dt * (qi2 - cm) / dx)
            q_avg = cm
            C_m = cm
        if s >= burn_steps:
            E_prof += q_avg * (1.0 - C_m)
    E_prof /= (n_cycles_avg * steps_per_cycle)
    return float(np.mean(E_prof))

th_g = np.linspace(0, 2.0 * np.pi, 10000, endpoint=False)
C_qs_p = np.minimum(1.0, 0.85 * (1.0 + 0.60 * np.sin(th_g)))
E_qs_p = float(np.mean(C_qs_p * (1.0 - C_qs_p)))
print(f"\nTable 3C: Full 2x2 Periodic-Forcing Incision Comparison (C0=0.85, A=0.60; Local QS={E_qs_p:.5f}, Ceiling=0.12750):")
print(f"  {'P/T_Ex':>6} | {'Ex_Lin':>8} {'ED1_Lin':>8} {'ED5_Lin':>8} {'ED1/ExL':>7} | {'Ex_Exp':>8} {'ED1_Exp':>8} {'ED5_Exp':>8} {'ED1/ExE':>7} | {'ExE/ExL':>7} {'ED1E/ExL':>8}")
for P_h in [0.5, 2.0, 10.0, 40.0, 150.0]:
    el  = solve_1d_periodic("exner_lin", 0.85, 0.60, P_h, Nx=60)
    dl1 = solve_1d_periodic("ed_lin",    0.85, 0.60, P_h, Da=1.0, Nx=60)
    dl5 = solve_1d_periodic("ed_lin",    0.85, 0.60, P_h, Da=5.0, Nx=60)
    ee  = solve_1d_periodic("exner_exp", 0.85, 0.60, P_h, Nx=60)
    de1 = solve_1d_periodic("ed_exp",    0.85, 0.60, P_h, Da=1.0, Nx=60)
    de5 = solve_1d_periodic("ed_exp",    0.85, 0.60, P_h, Da=5.0, Nx=60)
    print(f"  {P_h:6.1f} | {el:8.5f} {dl1:8.5f} {dl5:8.5f} {dl1/el:7.3f} | {ee:8.5f} {de1:8.5f} {de5:8.5f} {de1/ee:7.3f} | {ee/el:7.3f} {de1/el:8.3f}")
    if P_h == 10.0:
        assert abs(de1 / ee - 1.122) < 0.01   # Same-cover (exp) scheme effect = +12.2%
        assert abs(dl1 / el - 1.352) < 0.01   # Same-cover (lin) scheme effect = +35.2%
        assert abs(ee / el - 1.555) < 0.01    # Cover-law effect alone = +55.5%
        el_2x  = solve_1d_periodic("exner_lin", 0.85, 0.60, P_h, Nx=120, dt_scale=0.5)
        dl1_2x = solve_1d_periodic("ed_lin",    0.85, 0.60, P_h, Da=1.0, Nx=120, dt_scale=0.5)
        ee_2x  = solve_1d_periodic("exner_exp", 0.85, 0.60, P_h, Nx=120, dt_scale=0.5)
        de1_2x = solve_1d_periodic("ed_exp",    0.85, 0.60, P_h, Da=1.0, Nx=120, dt_scale=0.5)
        assert abs(el_2x - el) / el < 0.015 and abs(dl1_2x - dl1) / dl1 < 0.01
        assert abs(ee_2x - ee) / ee < 0.01 and abs(de1_2x - de1) / de1 < 0.005
        print(f"  [Grid/dt convergence P=10, Nx=120, dt/2]: Ex_Lin={abs(el_2x-el)/el:.2%}, ED1_Lin={abs(dl1_2x-dl1)/dl1:.2%}, "
              f"Ex_Exp={abs(ee_2x-ee)/ee:.2%}, ED1_Exp={abs(de1_2x-de1)/de1:.3%}")
    if P_h == 150.0:
        assert el < 0.60 * E_qs_p

print("  [Long transport length Da=0.2 (xi=5L) — conservation scheme alone]:")
for P_h in [2.0, 10.0, 40.0]:
    el   = solve_1d_periodic("exner_lin", 0.85, 0.60, P_h, Nx=60)
    dl02 = solve_1d_periodic("ed_lin",    0.85, 0.60, P_h, Da=0.2, Nx=60)
    ee   = solve_1d_periodic("exner_exp", 0.85, 0.60, P_h, Nx=60)
    de02 = solve_1d_periodic("ed_exp",    0.85, 0.60, P_h, Da=0.2, Nx=60)
    print(f"    P={P_h:4.1f} | ED02_Lin={dl02:.5f} ({dl02/el:.3f}x Ex_Lin) | ED02_Exp={de02:.5f} ({de02/ee:.3f}x Ex_Exp)")


# ==============================================================================
# PART 4: CATCHMENT-SCALE DRAINAGE NETWORK (2x2), EQUILIBRIUM PROFILE DISTORTION,
#         CANYON CPW STAGING (2x2), AND 6-RIVER FIELD DIAGNOSTIC TABLE
# ==============================================================================
print("\n" + "=" * 80)
print("PART 4: CATCHMENT NETWORK (2x2), PROFILE DISTORTION, CANYON STAGING (2x2) & RIVERS")
print("=" * 80)

n_man, tau_c_ot, tau_f_day = 0.04, 0.04, 86400.0

def build_otterpy_net(Nx=60):
    x = np.linspace(5000.0, 105000.0, Nx)
    dx = x[1] - x[0]
    A = x**1.8598
    Q_bar = 1e-8 * A
    W = 5.0 * (Q_bar**0.3)
    D = np.maximum(0.001, 0.3 * np.exp(-5e-5 * x))
    H_star = 3.0 * D
    lam = 0.2
    beta_bl = 0.3
    U = 1e-3 / (365.25 * 86400.0)
    Qs_bar = beta_bl * U * A
    return dict(x=x, dx=dx, A=A, Q_bar=Q_bar, W=W, D=D, H_star=H_star, lam=lam, beta_bl=beta_bl, Qs_bar=Qs_bar)

def compute_graded_hydraulics(net, k_invg=0.8, r_bar0=0.85, Qmax=100.0):
    Nx = len(net["x"])
    Q_grid = np.geomspace(1e-3, Qmax, 400)
    Z_n = gammaincc(k_invg + 1.0, k_invg / Qmax)
    pdf_Q = invgamma_pdf(Q_grid, k_invg) / Z_n
    w_Q = pdf_Q * np.gradient(Q_grid)
    w_Q /= np.sum(w_Q)
    S0, Qt_bar, Qct_s = np.empty(Nx), np.empty(Nx), np.empty(Nx)
    for i in range(Nx):
        pt = ((n_man * net["Q_bar"][i] / net["W"][i])**0.6) / (R_SUB * net["D"][i])
        pq = net["W"][i] * 3.97 * np.sqrt(R_SUB * G_ACC * net["D"][i]) * net["D"][i]
        tgt = net["Qs_bar"][i] / r_bar0
        mQt = lambda S: float(np.sum(w_Q * pq * np.maximum(0.0, pt * (Q_grid**0.6) * (S**0.7) - tau_c_ot)**1.5))
        S_sol = brentq(lambda S: mQt(S) - tgt, 1e-6, 1.0)
        S0[i] = S_sol
        Qt_bar[i] = mQt(S_sol)
        Qct_s[i] = (tau_c_ot / (pt * (S_sol**0.7)))**(5.0 / 3.0)
    qac_bar = Qt_bar / net["W"]
    c_a = qac_bar / ((1.0 - net["lam"]) * net["H_star"])
    l_wave = c_a * tau_f_day
    T_route = np.cumsum(net["dx"] / c_a)
    De_x = net["x"] / l_wave
    return dict(S0=S0, Qt_bar=Qt_bar, qac_bar=qac_bar, Qct_star=Qct_s, l_wave=l_wave, T_route=T_route, De_x=De_x)

def simulate_network(net, hyd, k_invg=0.8, eta=2.0, r_bar0=0.85, n_days=5500, burn_days=1500,
                     async_tribs=False, scheme="exner_lin", xi_km=5.0, n_sub=2, seed=123):
    rng_l = np.random.default_rng(seed)
    Nx, dx, W, H_star, lam = len(net["x"]), net["dx"], net["W"], net["H_star"], net["lam"]
    dA = np.empty(Nx); dA[0] = net["A"][0]; dA[1:] = np.diff(net["A"])
    dQs_bar = np.empty(Nx); dQs_bar[0] = net["Qs_bar"][0]; dQs_bar[1:] = np.diff(net["Qs_bar"])
    sub_id = np.digitize(net["x"] / 1e3, [20.0, 35.0, 55.0, 75.0, 90.0])

    def samp_ig(n):
        g_s = rng_l.gamma(k_invg + 1.0, 1.0, int(n * 1.15))
        return k_invg / g_s[g_s >= k_invg / 100.0][:n]

    Q_m = samp_ig(n_days)
    if not async_tribs:
        Q_sub = np.tile(Q_m, (6, 1))
    else:
        Q_sub = np.vstack([Q_m] + [samp_ig(n_days) for _ in range(5)])
        rm = np.mean(Q_m)
        for b in range(1, 6):
            Q_sub[b] *= (rm / np.mean(Q_sub[b]))
    S_sub = np.empty_like(Q_sub)
    for b in range(6):
        rs = Q_sub[b]**eta
        S_sub[b] = rs / np.mean(rs)

    pref_tau = ((n_man * net["Q_bar"] / W)**0.6) / (R_SUB * net["D"]) * (hyd["S0"]**0.7)
    pref_Qt = W * 3.97 * np.sqrt(R_SUB * G_ACC * net["D"]) * net["D"]
    V_star = (1.0 - lam) * W * H_star * dx
    frac_A = np.zeros((6, Nx))
    for b in range(6):
        frac_A[b] = np.cumsum(np.where(sub_id == b, dA, 0.0)) / net["A"]

    is_lin = scheme.endswith("_lin")
    is_ed = scheme.startswith("ed_")
    step_fn = lin_cover_step_exact if is_lin else exp_cover_step_exact
    chi = np.full(Nx, r_bar0 if is_lin else -np.log(1.0 - r_bar0), dtype=float)
    xi_m = xi_km * 1000.0
    da_cell = dx / xi_m
    e_da = np.exp(-da_cell)
    one_m_e = 1.0 - e_da
    lat_dep = 1.0 - one_m_e / da_cell
    dt_sub = tau_f_day / n_sub

    E_dyn_s, E_qs_s, Qt_s, Cw_s, C2w_s, Qs_out_s = (np.zeros(Nx) for _ in range(6))
    for day in range(n_days):
        Q_sc = Q_sub[:, day] @ frac_A
        Qt_c = pref_Qt * np.maximum(0.0, pref_tau * (Q_sc**0.6) - tau_c_ot)**1.5
        Qs_lat = dQs_bar * S_sub[sub_id, day]
        if day >= burn_days:
            Qs_cum = np.cumsum(Qs_lat)
            C_qs = np.minimum(1.0, np.where(Qt_c > 0.0, Qs_cum / np.maximum(1e-30, Qt_c), 1.0))
            E_qs_s += (Qt_c * C_qs / W) * (1.0 - C_qs)
        E_d, C_d, C2_d, Qso_d = np.zeros(Nx), np.zeros(Nx), np.zeros(Nx), np.zeros(Nx)
        for _ in range(n_sub):
            q_up = 0.0
            for i in range(Nx):
                De_c = V_star[i] / dt_sub
                if not is_ed:
                    q_in = q_up + Qs_lat[i]
                    q_cap = Qt_c[i]
                    ch1, c_avg, e_raw = step_fn(chi[i], q_in, q_cap, De_c)
                    chi[i] = ch1
                    q_out = q_cap * c_avg if q_cap > 0.0 else 0.0
                    c2_avg = max(0.0, c_avg - e_raw / q_cap) if q_cap > 0.0 else c_avg
                    e_sub = e_raw / W[i]
                else:
                    q_in_bed = one_m_e * q_up + lat_dep * Qs_lat[i]
                    q_cap_bed = one_m_e * Qt_c[i]
                    ch0 = chi[i]
                    ch1, c_avg, e_bed = step_fn(ch0, q_in_bed, q_cap_bed, De_c)
                    chi[i] = ch1
                    q_out = max(0.0, q_up + Qs_lat[i] - De_c * (ch1 - ch0))
                    c_1mc = e_bed / q_cap_bed if q_cap_bed > 0.0 else 0.0
                    c2_avg = max(0.0, c_avg - c_1mc)
                    q_byp = (one_m_e / da_cell) * q_up + (lat_dep / da_cell) * Qs_lat[i]
                    e_sub = ((Qt_c[i] * (1.0 - one_m_e / da_cell)) * c_1mc + q_byp * (1.0 - c_avg)) / W[i] if Qt_c[i] > 0.0 else 0.0
                q_up = q_out
                E_d[i] += e_sub / n_sub
                C_d[i] += c_avg / n_sub
                C2_d[i] += c2_avg / n_sub
                Qso_d[i] += q_out / n_sub
        if day >= burn_days:
            E_dyn_s += E_d; Qt_s += Qt_c; Cw_s += Qt_c * C_d; C2w_s += Qt_c * C2_d; Qs_out_s += Qso_d
    n_eff = n_days - burn_days
    E_dyn = E_dyn_s / n_eff
    E_qs = E_qs_s / n_eff
    Qt_mean = Qt_s / n_eff
    E_hom = (Qt_mean / W) * r_bar0 * (1.0 - r_bar0)
    mu_Q = Cw_s / np.maximum(1e-30, Qt_s)
    var_Q = np.maximum(0.0, C2w_s / np.maximum(1e-30, Qt_s) - mu_Q**2)
    return dict(E_dyn=E_dyn, E_qs=E_qs, E_hom=E_hom, Qt_mean=Qt_mean, mu_Q=mu_Q, var_Q=var_Q,
                mass_bal=(Qs_out_s / n_eff) / net["Qs_bar"])

net60 = build_otterpy_net(60)
hyd60 = compute_graded_hydraulics(net60, k_invg=0.8, r_bar0=0.85)
print("Table 4A: 100-km OTTERPy Graded Hydraulic & Wave-Routing Scales (k=0.8, r_bar=0.85, U=1 mm/yr):")
for idx in [0, 10, 22, 40, 59]:
    print(f"  x={net60['x'][idx]/1e3:5.1f} km | A={net60['A'][idx]/1e6:6.1f} km2 | D={net60['D'][idx]*1e3:5.1f} mm | "
          f"S0={hyd60['S0'][idx]:.4f} | Qct*={hyd60['Qct_star'][idx]:.3f} | "
          f"l_wave={hyd60['l_wave'][idx]:7.1f} m/d | T_route={hyd60['T_route'][idx]/86400:6.1f} d | De_x={hyd60['De_x'][idx]:5.1f}")

net_res = {}
for mode, aflag in [("Sync", False), ("Asyn", True)]:
    for sch in ["exner_lin", "ed_lin", "exner_exp", "ed_exp"]:
        net_res[(mode, sch)] = simulate_network(net60, hyd60, eta=2.0, async_tribs=aflag, scheme=sch, xi_km=5.0, seed=123)

print("\nTable 4B: Full 2x2 100-km Network Routing (eta=2.0, k=0.8, r_bar=0.85, xi=5 km; Sync vs 5-Trib Async):")
print(f"  {'Mode':>4} {'x(km)':>5} | {'ExL/Hm':>6} {'EDL/Hm':>6} {'EDL/ExL':>7} | {'ExE/Hm':>6} {'EDE/Hm':>6} {'EDE/ExE':>7} | {'ExE/ExL':>7} {'VarQ_ExL':>8} {'Qt_As/Sy':>8}")
for mode in ["Sync", "Asyn"]:
    for x_t in [7.0, 25.0, 50.0, 75.0, 100.0]:
        i = int(np.argmin(np.abs(net60["x"] / 1e3 - x_t)))
        el = net_res[(mode, "exner_lin")]["E_dyn"][i]
        dl = net_res[(mode, "ed_lin")]["E_dyn"][i]
        ee = net_res[(mode, "exner_exp")]["E_dyn"][i]
        de = net_res[(mode, "ed_exp")]["E_dyn"][i]
        hm = net_res[(mode, "exner_lin")]["E_hom"][i]
        vq = net_res[(mode, "exner_lin")]["var_Q"][i]
        qt_r = net_res[(mode, "exner_lin")]["Qt_mean"][i] / net_res[("Sync", "exner_lin")]["Qt_mean"][i]
        s_rl = f"{dl/el:7.3f}" if el > 1e-12 else "    n/a"
        s_re = f"{de/ee:7.3f}" if ee > 1e-12 else "    n/a"
        s_rc = f"{ee/el:7.3f}" if el > 1e-12 else "    n/a"
        print(f"  {mode:>4} {net60['x'][i]/1e3:5.1f} | {el/hm:6.3f} {dl/hm:6.3f} {s_rl} | {ee/hm:6.3f} {de/hm:6.3f} {s_re} | {s_rc} {vq:8.4f} {qt_r:8.3f}")

i25 = int(np.argmin(np.abs(net60["x"] / 1e3 - 25.0)))
i100 = int(np.argmin(np.abs(net60["x"] / 1e3 - 100.0)))
assert abs(net_res[("Asyn", "exner_lin")]["Qt_mean"][0] - net_res[("Sync", "exner_lin")]["Qt_mean"][0]) < 1e-12
assert net_res[("Asyn", "exner_lin")]["Qt_mean"][i25] < 0.85 * net_res[("Sync", "exner_lin")]["Qt_mean"][i25]
for sch in ["exner_lin", "ed_lin", "exner_exp", "ed_exp"]:
    assert net_res[("Asyn", sch)]["E_dyn"][i25] < 0.05 * net_res[("Sync", sch)]["E_dyn"][i25]
    assert net_res[("Asyn", sch)]["E_dyn"][i100] / net_res[("Asyn", sch)]["E_hom"][i100] > \
           net_res[("Sync", sch)]["E_dyn"][i100] / net_res[("Sync", sch)]["E_hom"][i100]
assert net_res[("Asyn", "exner_lin")]["Qt_mean"][i100] > net_res[("Sync", "exner_lin")]["Qt_mean"][i100]
assert net_res[("Asyn", "exner_lin")]["var_Q"][i100] < 0.65 * net_res[("Sync", "exner_lin")]["var_Q"][i100]
# Mainstem (100 km, Da_xi=20) same-cover scheme difference is <= 2%!
assert abs(net_res[("Sync", "ed_lin")]["E_dyn"][i100] / net_res[("Sync", "exner_lin")]["E_dyn"][i100] - 1.0) < 0.02
assert abs(net_res[("Sync", "ed_exp")]["E_dyn"][i100] / net_res[("Sync", "exner_exp")]["E_dyn"][i100] - 1.0) < 0.02

net120 = build_otterpy_net(120)
hyd120 = compute_graded_hydraulics(net120, k_invg=0.8, r_bar0=0.85)
res_asyn_120 = simulate_network(net120, hyd120, eta=2.0, async_tribs=True, scheme="exner_lin", n_sub=4, seed=123)
diffs_4b = []
for x_t in [50.0, 75.0, 100.0]:
    i1 = int(np.argmin(np.abs(net60["x"] / 1e3 - x_t)))
    i2 = int(np.argmin(np.abs(net120["x"] / 1e3 - x_t)))
    v1 = net_res[("Asyn", "exner_lin")]["E_dyn"][i1] / net_res[("Asyn", "exner_lin")]["E_hom"][i1]
    v2 = res_asyn_120["E_dyn"][i2] / res_asyn_120["E_hom"][i2]
    diffs_4b.append(abs(v1 - v2) / v2)
assert max(diffs_4b) < 0.03
print(f"  [Network grid/substep convergence Nx=60/sub=2 vs Nx=120/sub=4 at 50,75,100 km]: max rel diff = {max(diffs_4b):.2%}")

# 4B. Equilibrium River Profile Distortion
k_e_liwu = G_ACC * 5e10 / (230.0 * 1e6 * (10e6)**2) * R_SUB
rng_eq = np.random.default_rng(7)
N_eq, burn_eq = 15000, 3000
G_eq = rng_eq.gamma(1.8, 1.0, int(N_eq * 1.15))
Q_eq = 0.8 / G_eq[G_eq >= 0.8 / 100.0][:N_eq]

def solve_profile_eq(sigma_MPa, eta, De_val=1.0):
    beta_vol = RHO_S * k_e_liwu * (10.0 / sigma_MPa)**2
    qs_mult = (Q_eq**eta) / np.mean(Q_eq**eta)
    x_km_pts = np.array([10.0, 20.0, 35.0, 55.0, 80.0, 105.0])
    S_hom, S_dyn, S_qs, vp_arr = [], [], [], []
    for xkm in x_km_pts:
        x_m = xkm * 1e3
        A = x_m**1.8598; Qb = 1e-8 * A; W = 5.0 * (Qb**0.3)
        D = max(0.001, 0.3 * np.exp(-5e-5 * x_m))
        U = 1e-3 / (365.25 * 86400.0); Qsb = 0.3 * U * A
        vp = U * W / (beta_vol * Qsb); vp_arr.append(vp)
        pt = ((n_man * Qb / W)**0.6) / (R_SUB * D)
        pq = W * 3.97 * np.sqrt(R_SUB * G_ACC * D) * D
        mQt = lambda S: float(np.mean(pq * np.maximum(0.0, pt * (Q_eq**0.6) * (S**0.7) - tau_c_ot)**1.5))
        S_min = brentq(lambda S: mQt(S) - 1.001 * Qsb, 1e-6, 2.0)
        S_hom.append(brentq(lambda S: mQt(S) - Qsb / (1.0 - vp), S_min, 2.0))
        Qt_min = pq * np.maximum(0.0, pt * (Q_eq**0.6) * (S_min**0.7) - tau_c_ot)**1.5
        C_qsm = np.minimum(1.0, np.where(Qt_min > 0, (Qsb * qs_mult) / np.maximum(1e-30, Qt_min), 1.0))
        E_qsm = beta_vol * float(np.mean((Qt_min * C_qsm / W) * (1.0 - C_qsm)))
        if E_qsm > U:
            S_qs.append(np.nan)
        else:
            def eval_qs(S):
                Qt_s = pq * np.maximum(0.0, pt * (Q_eq**0.6) * (S**0.7) - tau_c_ot)**1.5
                Cq = np.minimum(1.0, np.where(Qt_s > 0, (Qsb * qs_mult) / np.maximum(1e-30, Qt_s), 1.0))
                return beta_vol * float(np.mean((Qt_s * Cq / W) * (1.0 - Cq))) - U
            S_qs.append(brentq(eval_qs, S_min, 2.0, rtol=1e-4))

        def eval_dyn(S):
            Qt_s = pq * np.maximum(0.0, pt * (Q_eq**0.6) * (S**0.7) - tau_c_ot)**1.5
            Qtb = float(np.mean(Qt_s)); rb = Qsb / Qtb
            if rb >= 0.9999:
                return -U
            qah = Qt_s / Qtb; ch = rb; Es = 0.0
            for idx_d in range(N_eq):
                ch, _, es = lin_cover_step_exact(ch, rb * qs_mult[idx_d], qah[idx_d], De_val)
                if idx_d >= burn_eq:
                    Es += es
            return beta_vol * (Qtb / W) * (Es / (N_eq - burn_eq)) - U

        Sg = S_min * np.geomspace(1.001, 20.0, 18)
        S_d = np.nan
        prev_v = eval_dyn(Sg[0])
        for j in range(1, len(Sg)):
            cur_v = eval_dyn(Sg[j])
            if prev_v <= 0.0 and cur_v > 0.0:
                S_d = brentq(eval_dyn, Sg[j - 1], Sg[j], rtol=1e-3)
                break
            prev_v = cur_v
        S_dyn.append(S_d)
    S_hom, S_dyn, S_qs = np.array(S_hom), np.array(S_dyn), np.array(S_qs)
    xs = x_km_pts * 1e3
    zh = float(np.trapezoid(S_hom, xs))
    zd = float(np.trapezoid(S_dyn, xs))
    th_h = float(-np.polyfit(np.log(xs**1.8598), np.log(S_hom), 1)[0])
    th_d = float(-np.polyfit(np.log(xs**1.8598), np.log(S_dyn), 1)[0])
    return x_km_pts, np.array(vp_arr), S_hom, S_dyn, S_qs, zh, zd, th_h, th_d

print("\nTable 4C: Equilibrium River Profile Distortion (10-105 km OTTERPy, sigma_T=3.5 MPa, De_C=1.0, k=0.8):")
for eta_p in [0.0, 2.0]:
    xkp, vpa, sh, sd, sq, zh, zd, thh, thd = solve_profile_eq(3.5, eta_p, De_val=1.0)
    print(f"  eta={eta_p:.1f} | Relief: z_hom={zh:.0f} m, z_dyn={zd:.0f} m ({zd/zh:.3f}x) | Concavity: th_hom={thh:.3f}, th_dyn={thd:.3f} ({thd-thh:+.3f})")
    print(f"    x=10 km (vp={vpa[0]:.3f}): S_hom={sh[0]:.5f}, S_dyn={sd[0]:.5f} ({sd[0]/sh[0]:.2f}x), S_qs={'sub-grade' if np.isnan(sq[0]) else f'{sq[0]:.5f}'}")
    print(f"    x=55 km (vp={vpa[3]:.3f}): S_hom={sh[3]:.5f}, S_dyn={sd[3]:.5f} ({sd[3]/sh[3]:.2f}x), S_qs={'sub-grade' if np.isnan(sq[3]) else f'{sq[3]:.5f}'}")
    print(f"    x=105km (vp={vpa[5]:.3f}): S_hom={sh[5]:.5f}, S_dyn={sd[5]:.5f} ({sd[5]/sh[5]:.2f}x), S_qs={'sub-grade' if np.isnan(sq[5]) else f'{sq[5]:.5f}'}")
    if eta_p == 0.0:
        assert zd / zh > 1.75 and (thd - thh) > 0.18 and np.isnan(sq[5])
    else:
        assert 1.08 < zd / zh < 1.15 and np.all(np.isnan(sq[3:]))

# 4C. Full 2x2 Bedrock Canyon CPW Width-Constriction Staging
def simulate_cpw(W_min_ratio=0.65, r_bar=0.80, scheme="exner_lin", Da=2.0, Nx=60, n_cycles=7):
    L = 20000.0; dx = L / Nx; x = (np.arange(Nx) + 0.5) * dx
    W0 = 100.0
    W = W0 * (1.0 - 0.5 * (1.0 - W_min_ratio) * (1.0 - np.cos(6.0 * np.pi * x / L)))
    t_yr = np.linspace(0.0, 1.0, 365, endpoint=False)
    A_f = 3.12 - 0.37
    sigma_f = (1.0 - 0.37) / (A_f * np.sqrt(np.pi))
    Q_s_yr = 0.37 + A_f * np.exp(-((t_yr - 0.45) / sigma_f)**2)
    Q_s_yr /= np.mean(Q_s_yr)

    pref_tau = ((Q_sh**2 / (Cz_sh**2 * G_ACC * W**2))**(1.0 / 3.0)) * (S_sh**(2.0 / 3.0)) / (R_SUB * D_sh)
    pref_Qt = W * 4.0 * np.sqrt(R_SUB * G_ACC * D_sh) * D_sh
    tau_w0 = ((Q_sh**2 / (Cz_sh**2 * G_ACC * W0**2))**(1.0 / 3.0)) * (S_sh**(2.0 / 3.0)) / (R_SUB * D_sh) * (Q_s_yr**(2.0 / 3.0))
    Qt_w0_bar = float(np.mean(W0 * 4.0 * np.sqrt(R_SUB * G_ACC * D_sh) * D_sh * np.maximum(0.0, tau_w0 - 0.0495)**1.5))
    Qs_in_yr = r_bar * Qt_w0_bar * Q_s_yr

    V_star = (1.0 - lam_sh) * W * Hstar_sh * dx
    is_lin = scheme.endswith("_lin")
    is_ed = scheme.startswith("ed_")
    step_fn = lin_cover_step_exact if is_lin else exp_cover_step_exact
    chi = np.full(Nx, r_bar if is_lin else -np.log(1.0 - r_bar), dtype=float)
    xi_m = L / Da; da_c = dx / xi_m; e_da = np.exp(-da_c); one_m_e = 1.0 - e_da
    n_burn = 4
    E_dyn_p, E_qs_p, C_p = np.zeros(Nx), np.zeros(Nx), np.zeros(Nx)
    H_min_p, H_max_p = np.full(Nx, np.inf), np.zeros(Nx)

    for cyc in range(n_cycles):
        for d_i in range(365):
            Qt_c = pref_Qt * np.maximum(0.0, pref_tau * (Q_s_yr[d_i]**(2.0 / 3.0)) - 0.0495)**1.5
            q_top = Qs_in_yr[d_i]
            if cyc >= n_burn:
                C_q = np.minimum(1.0, q_top / np.maximum(1e-30, Qt_c))
                E_qs_p += (Qt_c * C_q / W) * (1.0 - C_q)
            for _sub in range(2):
                dt_s = 0.5 * 86400.0
                q_up = q_top
                for i in range(Nx):
                    De_c = V_star[i] / dt_s
                    if not is_ed:
                        ch1, c_av, e_raw = step_fn(chi[i], q_up, Qt_c[i], De_c)
                        chi[i] = ch1
                        q_up = Qt_c[i] * c_av if Qt_c[i] > 0.0 else 0.0
                        e_s = e_raw / W[i]
                    else:
                        ch0 = chi[i]
                        q_ib, q_cb = one_m_e * q_up, one_m_e * Qt_c[i]
                        ch1, c_av, e_bed = step_fn(ch0, q_ib, q_cb, De_c)
                        chi[i] = ch1
                        q_out = max(0.0, q_up - De_c * (ch1 - ch0))
                        c_1mc = e_bed / q_cb if q_cb > 0.0 else 0.0
                        e_s = ((Qt_c[i] * (1.0 - one_m_e / da_c)) * c_1mc + (one_m_e / da_c) * q_up * (1.0 - c_av)) / W[i] if Qt_c[i] > 0.0 else 0.0
                        q_up = q_out
                    if cyc >= n_burn:
                        E_dyn_p[i] += 0.5 * e_s
                        C_p[i] += 0.5 * c_av
            if cyc >= n_burn:
                H_min_p = np.minimum(H_min_p, chi * Hstar_sh)
                H_max_p = np.maximum(H_max_p, chi * Hstar_sh)
    den = (n_cycles - n_burn) * 365.0
    E_dyn_p /= den; E_qs_p /= den; C_p /= den; dH = H_max_p - H_min_p
    m_con = W < 0.5 * (1.0 + W_min_ratio) * W0
    m_wid = ~m_con
    return dict(E_mean=float(np.mean(E_dyn_p)), E_qs=float(np.mean(E_qs_p)),
                E_con=float(np.mean(E_dyn_p[m_con])) if np.any(m_con) else float(np.mean(E_dyn_p)),
                E_wid=float(np.mean(E_dyn_p[m_wid])),
                C_con=float(np.mean(C_p[m_con])) if np.any(m_con) else float(np.mean(C_p)),
                C_wid=float(np.mean(C_p[m_wid])),
                dH_con=float(np.mean(dH[m_con])) if np.any(m_con) else 0.0,
                dH_wid=float(np.mean(dH[m_wid])))

cpw = {}
for wmin in [1.00, 0.80, 0.65, 0.55]:
    for sch in ["exner_lin", "ed_lin", "exner_exp", "ed_exp"]:
        cpw[(wmin, sch)] = simulate_cpw(wmin, 0.80, sch, Da=2.0)

print("\nTable 4D: Full 2x2 Bedrock Canyon CPW Width-Constriction Staging (r_bar=0.80, Da=2.0, Fraser + Shimanto):")
print(f"  {'Wmin/W0':>7} {'Scheme':>9} | {'E/E_uOwn':>8} {'E/E_uExL':>8} {'E_dyn/QS':>8} {'E_con/wid':>9} | {'C_con':>5} {'C_wid':>5} | {'dH_con':>6} {'dH_wid':>6}")
for wmin in [1.00, 0.80, 0.65, 0.55]:
    for sch in ["exner_lin", "ed_lin", "exner_exp", "ed_exp"]:
        rc = cpw[(wmin, sch)]
        e_u_own = cpw[(1.00, sch)]["E_mean"]
        e_u_exl = cpw[(1.00, "exner_lin")]["E_mean"]
        print(f"  {wmin:7.2f} {sch:>9} | {rc['E_mean']/e_u_own:8.3f} {rc['E_mean']/e_u_exl:8.3f} "
              f"{rc['E_mean']/rc['E_qs']:8.3f} {rc['E_con']/rc['E_wid']:9.3f} | "
              f"{rc['C_con']:5.3f} {rc['C_wid']:5.3f} | {rc['dH_con']:6.3f} {rc['dH_wid']:6.3f}")
    r_sl = cpw[(wmin, "ed_lin")]["E_mean"] / cpw[(wmin, "exner_lin")]["E_mean"]
    r_se = cpw[(wmin, "ed_exp")]["E_mean"] / cpw[(wmin, "exner_exp")]["E_mean"]
    r_cv = cpw[(wmin, "exner_exp")]["E_mean"] / cpw[(wmin, "exner_lin")]["E_mean"]
    print(f"    [Same-cover scheme ratios at Wmin={wmin:.2f}]: ED_Lin/Ex_Lin={r_sl:.3f} ({r_sl-1:+.1%}), "
          f"ED_Exp/Ex_Exp={r_se:.3f} ({r_se-1:+.1%}) | Cover alone Ex_Exp/Ex_Lin={r_cv:.3f} ({r_cv-1:+.1%})")

assert cpw[(0.65, "exner_lin")]["E_mean"] / cpw[(1.00, "exner_lin")]["E_mean"] > 1.75
assert cpw[(0.65, "ed_exp")]["E_mean"] / cpw[(1.00, "ed_exp")]["E_mean"] > 1.65
assert cpw[(0.55, "ed_exp")]["E_mean"] / cpw[(1.00, "ed_exp")]["E_mean"] > 1.95
assert 1.03 < cpw[(0.65, "ed_exp")]["E_mean"] / cpw[(0.65, "exner_exp")]["E_mean"] < 1.10
assert 1.10 < cpw[(0.65, "ed_lin")]["E_mean"] / cpw[(0.65, "exner_lin")]["E_mean"] < 1.16

# 4D. 6-River Field Diagnostic Phase Diagram (separating scheme factor vs cover-law factor)
print("\nTable 4E: Unified Upscaling Diagnostic Phase Diagram Across 6 Published Field Rivers:")
M0_liwu = np.pi * RHO_S * 0.04 / (3.0 * np.sqrt(3.0))
T_C_liwu_d = (10000.0 * M0_liwu * 40.0 / (11000.0 * 60.0 * 0.02**2)) / 86400.0
T_C_abuk_d = ((1.0 - 0.3) * 5200.0 * 1.0 / ((0.14 * (375e-6 / (365.25 * 86400.0)) * 7.4e6 / 10.0) / 0.85 * 100.0)) / 86400.0

field_rivers = [
    ("Erlenbach (50 m reach)",       0.05, 0.07, 1000.0 / 38940.0,     1.0, "Starved; Local QS valid"),
    ("Liwu at Lushui (10 km)",      10.00, 0.76, T_C_liwu_d / 1.0,     2.0, "Transitional (De_C~1; scheme+cover sensitive)"),
    ("Shimanto at Tokawa (20 km)",  20.00, 0.95, T_exner_sh_days/18.0, 1.0, "High-cover buffered (scheme 2x, cover 20x)"),
    ("Abukuma Takinosawa (5.2 km)",  5.20, 0.85, T_C_abuk_d / 1.0,     1.0, "Coarse buffered (De_C>>1 -> hom limit)"),
    ("OTTERPy headwater (5 km)",     5.00, 0.85, hyd60["De_x"][0],     1.0, "High-threshold coarse headwater"),
    ("OTTERPy mainstem (105 km)",  105.00, 0.85, hyd60["De_x"][-1],   20.0, "Fine mainstem (Da>>1; scheme ~1.05x)"),
    ("Fraser Canyon (5 km CPW)",     5.00, 0.80, 250.0 / 90.0,         2.0, "CPW canyon staging (lateral traps)"),
]
print(f"  {'River / Reach':<28} | {'L(km)':>6} {'r_bar':>5} {'De_C':>7} {'Da_xi':>5} {'Sch(1+1/Da)':>11} {'Cov 1/(1-r)':>11} | {'Upscaling Regime'}")
for name, Lkm, rb, dec, da, reg in field_rivers:
    r_sch = 1.0 + 1.0 / da
    r_cov = 1.0 / (1.0 - rb)
    print(f"  {name:<28} | {Lkm:6.2f} {rb:5.2f} {dec:7.2f} {da:5.1f} {r_sch:10.2f}x {r_cov:10.1f}x | {reg}")

elapsed_total = time.perf_counter() - t_start_total
assert elapsed_total < 300.0, f"Exceeded 5-minute runtime limit: {elapsed_total:.1f}s"
print(f"\nALL ASSERTIONS PASSED WITH ZERO WARNINGS. Total runtime: {elapsed_total:.2f} s")
