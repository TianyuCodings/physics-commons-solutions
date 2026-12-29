# Revision Summary for PC-004018 (Issue #11759)

This revision updates `/workspace/submission/PC-004018/SOLUTION.md` and `/workspace/submission/PC-004018/verify.py` to address all three reviewer requests from `OpenRSI-Foundation/physics-commons#11759` (`pc-intake:revision-1`, 29 December 2026). All cited sources (20 papers, including both `arXiv:2610.18710v1` and `arXiv:2610.18710v2` and `arXiv:2601.16048v3` Appendix A / `fig9.pdf`) were downloaded directly from arXiv and verified verbatim.

---

## Request 1: Update Theorem 4 and Sirota & Lorimer Comparison to `arXiv:2610.18710v2` (13 Dec 2026)

**Reviewer request:**
> Update Theorem 4 and the comparison with Sirota & Lorimer to `arXiv:2610.18710v2` (13 December 2026): it gives about 175 one-off sources per day instead of the 19 in v1, lists a $\Delta\ln\mathrm{BF}$ of 9.20 rather than 2.87 for `LWO`, and no longer quotes the volumetric rate near $10\ \mathrm{Gpc}^{-3}\ \mathrm{yr}^{-1}$, so the $6{,}605$ discrepancy and its $43.16 \times 153.0$ explanation should be withdrawn or redone (also note that v1 gave 19 per day for the whole CHIME sky, not a strip, and that the factorisation holds by construction because $V_{\mathrm{eff}}$ is defined using the Shin et al. rate that is being compared).

**Changes made:**
1. **Updated all Sirota & Lorimer parameters to `arXiv:2610.18710v2` (13 Dec 2026)** across `## Result`, `## Which open part`, `## Derivation` (Sec. 4A), `## Verification`, `## Sources`, `## Comparison with known results`, and `verify.py`:
   - Re-anchored declination selection function $P_{\mathrm{sel}}(\delta = 89.5^\circ) = 0.99$ ($\langle P_{\mathrm{sel}} \rangle \sim 0.01$) over the CHIME sky ($\delta > -11^\circ$, geometric $f_{\mathrm{sky}} = (1 + \sin 11^\circ)/2 = 0.5954$, area $24{,}562\ \mathrm{deg}^2 \approx 25{,}000\ \mathrm{deg}^2$).
   - Updated `LPO` model selection and parameter estimates: $\Delta\ln\mathrm{BF} = 9.20$ over `LWO` (and $19.93\text{--}142.97$ over all remaining models), random-forest probability $92.1\%$, $r_{\mathrm{oo}} \approx 175\ \mathrm{day}^{-1}$ (95% CI $\log_{10} r_{\mathrm{oo}} \in [2.23, 2.26]$, i.e. $169.8\text{--}182.0\ \mathrm{day}^{-1}$), repeating source count up to $\sim 65{,}000$ ($\log_{10} N \in [3.50, 4.81]$), and Table 4 $N_{\mathrm{anr}} = 105 \pm 22$ among $\sim 3{,}398$ single-detection sources ($\sim 96.9\%$ truly one-off).
2. **Withdrew the v1 $6{,}605 = 43.16 \times 153.0$ discrepancy and factorization completely** (both in `## Derivation` Sec. 4A and `## Comparison with known results`), explicitly noting that:
   - v2 removed v1's Sec. IV.4 volumetric-rate estimate ($\sim 10\ \mathrm{Gpc}^{-3}\ \mathrm{yr}^{-1}$);
   - v1's $19\ \mathrm{day}^{-1}$ already referred to the whole CHIME sky ($\delta > -11^\circ$), not a meridian strip; and
   - defining $V_{\mathrm{eff,obs}} \equiv R_{\mathrm{sky}}/\mathcal{R}_{\mathrm{FRB}}$ from Shin et al.'s rate made the previous factorization hold tautologically by construction.
3. **Replaced with a non-circular purely geometric all-sky check and propagated `LPO` v2 into Theorem 4's volumetric beaming/energy squeeze:**
   - Purely geometrically, v2's $r_{\mathrm{oo}} = 175\ \mathrm{day}^{-1}$ gives $R_{\mathrm{oo,all\text{-}sky}} = 175/0.5954 = 293.9\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ (95% CI $285.2\text{--}305.6\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$), which is **$56.0\%$** ($54.3\text{--}58.2\%$) of CHIME/FRB Catalog 1's **erratum-corrected** all-sky rate of $525 \pm 30^{+140}_{-130}\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ (`ApJS 264, 53`, `arXiv:2106.04352v3`, replacing the 2021 value of $820$).
   - Applied Theorem 4's Schechter + beaming squeeze directly to `LPO` v2's $56.0\%$ burst share ($54.3\%$ 95% CI LB), showing it excludes BNS mergers down to $10^{39}\ \mathrm{erg}$ ($f_b \ge 24.04$ median, $\ge 7.77$ at 90% $\mathcal{R}_{\mathrm{FRB}}$ LB; requiring $E_{\mathrm{split}} \ge 10^{41.10}\ \mathrm{erg}$ isotropically) and pushes magnetars ($f_b \ge 1.123$) and Type Ia SNe ($f_b \ge 1.682$) past isotropy at median rates.

### Before vs. After (Request 1)

| Quantity | Before (previous submission, v1) | After (this revision, v2) |
|---|---|---|
| Sirota & Lorimer version cited | `arXiv:2610.18710` (v1, 13 Oct 2026) | `arXiv:2610.18710v2` (13 Dec 2026) |
| `LPO` vs. `LWO` $\Delta\ln\mathrm{BF}$ | $2.87$ | $9.20$ |
| `LPO` random-forest probability | not cited (v1: $61.4\%$) | $92.1\%$ |
| `LPO` CHIME-sky one-off rate $r_{\mathrm{oo}}$ | $19\ \mathrm{day}^{-1}$ (mislabeled as strip) | $\approx 175\ \mathrm{day}^{-1}$ (95% CI $169.8\text{--}182.0\ \mathrm{day}^{-1}$, $\delta > -11^\circ$) |
| `LPO` repeating source upper bound $N$ | not cited (v1: $36{,}000$) | $\le 65{,}000$ ($\log_{10} N \in [3.50, 4.81]$) |
| CHIME Catalog 1 all-sky rate reference | $820\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ (2021) | $525 \pm 30^{+140}_{-130}\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ (2023 Erratum `ApJS 264, 53`) |
| `LPO` volumetric rate & $6{,}605 = 43.16 \times 153.0$ | Claimed $11.05\ \mathrm{Gpc}^{-3}\ \mathrm{yr}^{-1}$ and $6{,}605\times$ decomposition | **Withdrawn** (removed in v2; circularity & sky-area errors explicitly noted) |
| `LPO` v2 geometric all-sky rate & share | not computed | $293.9\ \mathrm{sky}^{-1}\ \mathrm{day}^{-1}$ ($56.0\%$ of $525$; 95% CI $54.3\text{--}58.2\%$) |
| `LPO` v2 BNS beaming / $E_{\mathrm{split}}$ bound | not computed | $f_b \ge 24.04$ (pt) / $7.77$ (cons); $E_{\mathrm{split}} \ge 10^{41.10}$ (iso) / $10^{41.62}$ ($f_b=0.1$) |

---

## Request 2: Redo Theorem 3 at Source Level (`arXiv:2601.16048` Appendix A) and Propagate to Theorem 4

**Reviewer request:**
> Redo Theorem 3 with source-level inputs or narrow it: Sun et al. (`arXiv:2601.16048`) count each sub-burst as a separate entry, so $1518/3373$ is not a fraction of one-off sources (their Appendix A source-level sample has $3{,}190$ non-repeating sources and places $60$ of $83$ repeaters in the repeater-like cluster), and the $\pi_C$, odds-ratio and dependent Theorem 4 beaming and energy bounds need to be recomputed or labelled as sub-burst-level quantities.

**Changes made:**
1. **Redid Theorem 3 strictly at the source level** using Sun et al.'s (`arXiv:2601.16048v3`, 26 Aug 2026) **Appendix A source-level sample** (`sub_num = 0` of each unique source's earliest detected event: $N_{R,\mathrm{src}} = 83$ repeating sources and $N_{1,\mathrm{src}} = 3{,}190$ apparent non-repeating sources; $3{,}273$ independent sources, $f_{\mathrm{rep,src}} = 83/3273 = 2.536\%$):
   - Used Appendix A's published repeater cluster count $k_{R,\mathrm{src}} = 60/83 = 0.7229$ (95% Clopper-Pearson $[0.6138, 0.8155]$).
   - Extracted the exact vector coordinates and strictly convex HDBSCAN cluster hulls from Appendix A's published `fig9.pdf` (matching all 20 red-hull and 24 blue-hull vertices to $< 7 \times 10^{-7}\ \mathrm{pt}$, zero points outside), independently recovering $60$ red / $23$ blue repeaters with zero ambiguity and rigorously bracketing the source-level non-repeater count to $k_{1,\mathrm{src}} \in [1{,}315,\, 1{,}319]/3{,}190$ ($p_{1,\mathrm{src}} \in [0.4122, 0.4135]$: $1{,}313$ red-only, $1{,}871$ blue-only, $2$ red-hull vertices in the overlap wedge, $4$ interior overlap points).
   - Evaluated conservatively at the upper endpoint $k_{1,\mathrm{src}} = 1{,}319$ ($p_{1,\mathrm{src}} = 0.4135$), using exact 1D numerical integration for Jeffreys-Beta 95% lower bounds (zero MC jitter), exact Clopper-Pearson simultaneous bounds, exact Fisher test, and exact conditional odds-ratio 95% CI.
   - Added an **adversarial flux-cut bound** over all $3{,}558$ Catalog 2 apparent one-off sources ($3{,}190/3{,}558 = 89.66\%$ coverage, assuming $0$ of the $368$ flux-excluded sources belong to class $C$), plus a text-only algebraic worst-case sensitivity row ($1518/3190$).
   - Explicitly separated and labelled all main-text $1518/3373$ and $1090/1154$ numbers in `verify.py` and `SOLUTION.md` as **sub-burst-level** quantities (with correlated entries within sources).
2. **Propagated the updated source-level $\pi_{C,\mathrm{src}}$ into Theorem 4's beaming and energy bounds** for both the representative ($f_{\mathrm{cat,burst}} = \frac{3558}{4539}\pi_{C,\mathrm{src}}$) and adversarial flux-cut ($f_{\mathrm{cat,burst}} = \frac{3190}{4539}\pi_{C,\mathrm{src}}$) regimes, using the exact analytical split-lognormal 90% LB on Shin et al.'s $\Phi_0$ ($2.43 \times 10^4\ \mathrm{Gpc}^{-3}\ \mathrm{yr}^{-1}$, cross-checked against $100{,}000$ Schechter MC draws).

### Before vs. After (Request 2: Theorem 3 & Dependent Theorem 4 Bounds)

| Quantity | Before (sub-burst $1518/3373$ + Jensen $p_R$) | After (Appendix A source-level, $k_{1,\mathrm{src}} = 1{,}319/3{,}190$) | After (adversarial flux-cut, all $3{,}558$ Cat 2 non-rep) |
|---|---|---|---|
| Repeater cluster prob $p_R$ | $0.6811$ (Jensen bound on sub-bursts) | **$60/83 = 0.7229$** (exact App. A source) | $60/83 = 0.7229$ |
| Non-repeater cluster prob $p_1$ | $1518/3373 = 0.4500$ (**sub-burst**) | **$1319/3190 = 0.4135$** ($[0.4122, 0.4135]$) | — (0 cataclysmic assumed in 368 excluded) |
| Exact Fisher $p$-value | $5.07 \times 10^{-5}$ | **$2.55 \times 10^{-8}$** ($2.45 \times 10^{-8}$ at $k_1=1315$) | — |
| Branch-1 cataclysmic fraction $\pi_C$ (pt) | $\ge 33.92\%$ | **$\ge 42.80\%$** ($42.98\%$ at $k_1=1315$) | **$\ge 38.38\%$** |
| Branch-1 $\pi_C$ (95% Jeffreys-Beta LB) | $\ge 23.94\%$ | **$\ge 34.82\%$** | **$\ge 31.22\%$** |
| Branch-1 $\pi_C$ (95% simult. CP LB) | $\ge 18.02\%$ | **$\ge 29.81\%$** | $\ge 26.73\%$ |
| Branch-2 source odds ratio $\mathrm{OR}$ | $\ge 2.61$ (95% B LB: $1.78$) | **$3.70$** (95% B LB: **$2.48$**; 95% CI $[2.24, 6.30]$) | — |
| Branch-2 $f_{\mathrm{rep}}$ contrast | $3.41\% / 1.33\%$ ($2.56\times$) | **$4.35\% / 1.21\%$ ($3.58\times$)** (Cat 2: $3.92\% / 1.09\%$, $3.59\times$) | — |
| Branch-2 mutual info $I(M; \mathbf{1}_{K\ge 2})$ | $0.00349\ \mathrm{bits}$ | **$0.00699\ \mathrm{bits}$** (Cat 2: $0.00630\ \mathrm{bits}$) | — |
| Thm 4 $f_{\mathrm{cat,burst}}$ (pt / 95% LB) | $26.59\%$ / $18.76\%$ | **$33.55\%$ / $27.30\%$** (rep. $3558/4539$) | **$30.08\%$ / $24.47\%$** ($3190/4539$) |
| Thm 4 $\mathcal{R}_{\mathrm{FRB}}(>10^{39})$ 90% LB | $2.46 \times 10^4$ (20k MC) | **$2.43 \times 10^4$** (exact split-lognormal; 100k MC $2.41 \times 10^4$) | $2.43 \times 10^4$ |
| Thm 4 CCSN $f_b$ (pt / cons) | $0.213$ / $0.051$ | **$0.269$ / $0.073$** | **$0.241$ / $0.065$** |
| Thm 4 Magnetar ($0.4\times$CCSN) $f_b$ (pt / cons) | $0.533$ / $0.127$ | **$0.673$ / $0.182$** | **$0.603$ / $0.163$** |
| Thm 4 Type Ia SN $f_b$ (pt / cons) | $0.799$ / $0.190$ | **$1.008$ / $0.273$** ($E_{\mathrm{split}} = 10^{39.01}$ iso) | **$0.904$ / $0.245$** |
| Thm 4 BNS $f_b$ (pt / cons) | $11.419$ / $2.714$ | **$14.407$ / $3.903$** | **$12.917$ / $3.500$** |
| Thm 4 BNS $E_{\mathrm{split}}$ (iso / $f_b=0.1$) | $10^{40.82}$ / $10^{41.49}\ \mathrm{erg}$ | **$10^{40.91}$ / $10^{41.53}\ \mathrm{erg}$** | **$10^{40.87}$ / $10^{41.51}\ \mathrm{erg}$** |
| Thm 4 NSBH $f_b$ (pt / cons) | $138.658$ / $32.961$ | **$174.946$ / $47.398$** | **$156.852$ / $42.496$** |
| Thm 4 BBH $f_b$ (pt / cons) | $441.186$ / $104.877$ | **$556.647$ / $150.812$** | **$499.074$ / $135.213$** |

*(Note: Rescaling Frohmaier+19/21 SN rates from $h_{70}=1$ to Planck18 $H_0 = 67.4\ \mathrm{km\ s^{-1}\ Mpc^{-1}}$ [$h_{70}^3 = 0.8927$] tightens all SN $f_b$ lower bounds by a further $12.0\%$.)*

---

## Request 3: Narrow Two Statements in Theorems 1 and 2

**Reviewer request:**
> Narrow two statements in Theorems 1 and 2: the same-transit and 101-day p-values assume near-uniform exposure over time and do not hold for arbitrary global time-warping (concentrating exposure in a few transits makes same-transit pairs very likely), and $R \ge 59.7$ is a minimum only within your two-state hyperexponential family, since regular Gamma renewal in your own table ($a = 10$ or $100$) also gives $p_2 < 1/2$ and passes the 95% fit test without two time scales.

**Changes made:**
1. **Theorem 1 (strictly separated global time-warping invariance from exposure-uniformity-dependent timing bounds):**
   - **Part 1A (flow identities & binomial-thinning LP):** Explicitly scoped global time-warping invariance $\tau(t)$ solely to Part 1A when expressed in cumulative effective exposure $\tau$ or source count $N_{\mathrm{tot}}$.
   - **Part 1B (same-transit Chebyshev bound):** Removed the overbroad claim of invariance to arbitrary global time-warping. Explicitly stated the requirement of bounded peak single-transit weight $w_{\max} = \kappa / D_{\mathrm{op}}$, added and verified an explicit concentrated-exposure counterexample ($4$ equal transits, $w_{\max} = 0.25 \implies P_{\mathrm{same}}(2) = 0.25$), and solved for the exact peak-transit concentration tolerances: rejection of $\mathcal{M}_{\mathrm{Pois}}$ holds at $p \le 10^{-3}$ for $\kappa \le 3.65$, $p \le 0.01$ for $\kappa \le 5.85$, and $p \le 0.05$ for $\kappa \le 8.52$ ($D_{\mathrm{eff}} \ge 163.9$ transits).
   - **Part 1C (101-day median bound):** Proved and numerically verified (across 5 non-uniform $\tau(t)$ profiles) the generalized non-uniform exposure inequality $P(\Delta t_{12,i} \le \Delta t \mid m_i) \le 1 - (1 - u_{\max})^{m_i}$, where $u_{\max} = \sup_t [\tau(t + \Delta t) - \tau(t)]/\tau(T)$, showing equality holds under uniform exposure ($u_{\max} = u_0 = 101/1837$) and quantifying its exact sensitivity to window concentration: the $p = 0.05$ threshold is reached at $\eta = u_{\max}/u_0 = 1.091\times$ (Hoeffding) and $1.189\times$ (exact Poisson-binomial).
2. **Theorem 2 (narrowed $R \ge 59.7$ to the two-state hyperexponential family & explicitly addressed regular single-scale renewal):**
   - Explicitly removed the overbroad claim that breaking $p_2 < 1/2$ at $\alpha = 2$ within stationary renewal requires two timescales.
   - Explicitly highlighted that **single-scale regular ($\mathrm{CV} < 1$, increasing-hazard) renewal** achieves $p_2 < 1/2$ and passes the 95% goodness-of-fit test ($G^2 \le 5.991$) on $(25, 21, 31)$ without two timescales: specifically $\mathrm{Gamma}(a)$ for **all $a \ge 2.545$** ($a = 10$: $p_2 = 0.4241$, $G^2 = 3.76$, $p = 0.153$; $a = 100$: $p_2 = 0.4160$, $G^2 = 3.17$, $p = 0.205$; periodic limit $a \to \infty$: $p_2 = 0.41504$, $G^2 = 3.11$, $p = 0.212$) and $\mathrm{Weibull}(k > 1)$ ($k = 2.0$: $G^2 = 5.82$, $p = 0.055$; $k = 5.0$: $G^2 = 3.55$, $p = 0.170$).
   - Quantified the clean physical and statistical distinction separating regular renewal from clustered models on Catalog 2 timing: exact quadrature proves regular $\mathrm{Gamma}(a > 1)$ is anti-clustered and suppresses single-transit pair probability strictly below Poisson across $0 < rw < 1.325$ ($a = 2.545$), $1.393$ ($a = 10$), and $1.412$ ($a = 100$)—at the upper end of CHIME's probed rate range ($r = 1.5\ \mathrm{hr}^{-1}$, $rw = 0.0792$), suppression ratios relative to Poisson are $3.26 \times 10^{-2}$ ($a = 2.545$), $3.36 \times 10^{-8}$ ($a = 10$), and $8.99 \times 10^{-73}$ ($a = 100$), ruling out regular renewal via $F_{\mathrm{same}} = 6/77$.
   - Explicitly qualified $R \ge 59.7$ (95% GoF), $R \ge 171.6$ (95% profile CL), and $R \ge 354.1$ (90% profile CL) as **family-specific minimum rate-contrast bounds within the two-state hyperexponential ($\mathrm{CV} > 1$) family**.

### Before vs. After (Request 3: Scope & Verification Additions)

| Item | Before (previous submission) | After (this revision) |
|---|---|---|
| Theorem 1 preamble claim | Claimed all three parts (1A, 1B, 1C) held independent of any monotone global time-warping $\tau(t)$ | Scoped $\tau(t)$ invariance strictly to **1A**; stated explicit exposure-uniformity conditions for **1B** and **1C** |
| Theorem 1B concentration analysis | Fixed $\kappa \in \{1, 2, 3\}$ only; no counterexample or breakdown limit | Added 4-transit counterexample ($P_{\mathrm{same}}(2) = 0.25$) + breakdown limits $\kappa \le 3.65$ ($p \le 10^{-3}$), $5.85$ ($0.01$), $8.52$ ($0.05$) |
| Theorem 1C non-uniform generalization | Uniform $\mathrm{Beta}(1, m)$ only | Proved $P(\Delta t_{12} \le \Delta t \mid m) \le 1 - (1 - u_{\max})^m$ (verified on 5 profiles) + breakdown at $\eta = 1.091\times$ (Hoeffding) / $1.189\times$ (PB) |
| Theorem 2 two-scale necessity claim | Claimed breaking $p_2 < 1/2$ within stationary renewal required a two-scale/episodic law with $R \ge 59.7$ | Explicitly scoped $R \ge 59.7$ (GoF) / $171.6$ (profile) to **within the two-state hyperexponential family**; explicitly highlighted single-scale regular $\mathrm{Gamma}(a \ge 2.545)$ and $\mathrm{Weibull}(k > 1)$ pass 95% GoF on $(25, 21, 31)$ |
| Theorem 2 timing test of regular renewal | Not computed | Proved anti-clustering suppression below Poisson across $0 < rw < 1.325\text{--}1.412$ (suppression $3.26\times 10^{-2}$, $3.36\times 10^{-8}$, $8.99\times 10^{-73}$ at $r = 1.5\ \mathrm{hr}^{-1}$ for $a = 2.545, 10, 100$) |

---

## Verification

- `python3 /workspace/submission/PC-004018/verify.py` uses only Python stdlib (`math`), `numpy`, and `scipy`, makes zero network requests, completes in $\approx 5.5\ \mathrm{s}$ CPU time, exits with status `0`, and passes all assertions (`ALL ASSERTIONS PASSED SUCCESSFULLY.`).
- The verbatim output in `## Verification` of `/workspace/submission/PC-004018/SOLUTION.md` matches the actual execution output of `verify.py` byte-for-byte.
- `/workspace/submission/PC-004018/SOLUTION.md` contains the exact 7 required `##` headings: `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`.
