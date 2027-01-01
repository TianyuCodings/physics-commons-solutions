# Changes in Revision of PC-008641 (Issue #15182)

This revision addresses both reviewer requests on Physics Commons issue `#15182` in full, updates `SOLUTION.md` and `verify.py` accordingly, and corrects bibliographic, equation-number, quadrature, and grid-boundary omissions. Every number below is reproduced verbatim by `python3 -W error verify.py` (executed cold from `/tmp`, exit code `0`, runtime `151.80 s`).

---

## Reviewer Request 1: Reconcile the 7-species network with `arXiv:2503.10361` Fig. 1 and re-establish the $N=7$ shift and quoted ranges

> *"Please reconcile the 7-species network with arXiv:2503.10361 Fig. 1. That paper says, and shows at $g_s = 0.04$, that the 7-string model gives smaller $\xi_2$ and $\xi_3$ than the 3-string model (about $0.3$ for both), but `solve_vos_1scale(0.04, 1.0, n_spec=7)` in `verify.py` gives $\xi_2 = 0.456, \xi_3 = 0.600$, larger than its 3-species $0.441, 0.576$; so the `$+0.8\%$` $N = 7$ shift and the quoted ranges of $(1/p)/E$ and shape error need to be re-established with a network that reproduces the figure."*

### Diagnosis & Reconciliation (added in `SOLUTION.md` Result 2, Derivation Sec. 3, Verification Item 2; `verify.py` Section 3A & 3B `[3a-7sp]`)

1. **Missing non-coprime (`gcd > 1`) 21-pair channels in old `verify.py` & quantitative reproduction of `1012.5014` Fig. 1:**
   - Old `verify.py` only included the 18 coprime ($g=1$) channels among the 7 species (`(1,0),(0,1),(1,1),(2,1),(1,2),(3,1),(1,3)`), giving $\xi = (0.0289, 0.4562, 0.5998)$ at $g_s = 0.04, w = 1$.
   - Including all 21 interacting pairs with non-coprime multi-string channels ($g = \gcd(|p_i \pm p_j|, |q_i \pm q_j|) > 1$, 37 channels total, following Avgoustidis & Copeland `0912.4004` Fig. 4 and Pourtsidou et al. `1012.5014`—notably $(0,1)+(2,1)\to 2(1,0)$, $(0,1)+(3,1)\to 3(1,0)$, and $(1,1)+(3,1)\to 2(1,0)$) gives **$\xi = (0.0285, 0.5473, 0.7161)$ at $g_s = 0.04$** and **$(0.1877, 0.2870, 1.4818)$ at $g_s = 0.90$**, reproducing **Pourtsidou et al. (`1012.5014`) Fig. 1** (`fig1.eps`, 7 species, $w=1, B=0$, calibrated by linear regression on major y-ticks: $(0.0278, 0.5500, 0.7183)$ at $g_s=0.04$ and $(0.1921, 0.2879, 1.4877)$ at $g_s=0.90$) to **`0.492%` ($\xi_2$), `0.301%` ($\xi_3$)** at $g_s = 0.04$ and **`0.325%` ($\xi_2$), `0.396%` ($\xi_3$)** at $g_s = 0.90$.
   - Crucially, `1012.5014` Fig. 1 (sharing two co-authors, Avgoustidis and Copeland, with `2503.10361`) already gives 7-species $\xi_2, \xi_3$ **+24% larger** than 3-species $(0.0286, 0.4414, 0.5758)$ at $g_s = 0.04$—directly opposite in sign to `2503.10361` Fig. 1!

2. **Algebraic impossibility of `2503.10361` Fig. 1's 7-string curves under Eqs. (2.2)–(2.5):**
   - Vector extraction of all 18 curves of `2503.10361` Fig. 1 (`3vs7new.pdf`) verifies $\xi_i = k(v_i)/v_i$ to `<2.75%` (confirming $B=0$) and confirms its dashed 3-string curves (`(0.0274, 0.458, 0.592)` at $g_s=0.04$, `(0.101, 0.342, 0.996)` at $g_s=0.30$, `(0.170, 0.292, 1.405)` at $g_s=0.70$) match Eq. (2.2) to $\sim 1\%$.
   - However, under `2503.10361` Eqs. (2.2)–(2.5) ($\tilde{c}_i = 0.23 P_{ii}^{1/3}$, $\tilde{d}_{ij}^k = P_{ij}^{1/3} S_{ij}^k$, either MS00 or MS02 $k(v)$, and arbitrary $B \ge 0$, using exact velocity-dependent $\tilde{c}_i(\sqrt{2}v_i)$), summing Eq. (2.2) in radiation scaling over $i \in \{3, 4, 5, 6, 7\}$ cancels every F-ladder and D-ladder step identically and proves two airtight impossibility bounds at `2503.10361` Fig. 1's 7-string $g_s = 0.04$ point $(0.0268, 0.318, 0.294)$ (confirmed by 2D verification over $(\xi_i > 0, v_i \ge v_i^{(B=0)}(\xi_i))$):
     - **(A) Unit creation weight (literally printed Eq. 2.2, $g=1$):** $f_3(\xi_3, v_3) + \sum_{i=4}^7 f_i(\xi_i, v_i) \ge D_{13}^2 - D_{12}^3 + D_{23}^1$ yields global upper bound **`15.789` (MS00) / `15.895` (MS02)** vs. species-1–3 RHS **`23.408`** (`23.404` Fig. 1 $v$; `23.056` Table III) / **`23.382`** (MS02; `23.035` Table III)—a **48.3% (MS00) / 47.1% (MS02) contradiction** for arbitrary $(\xi_4,\dots,\xi_7) > 0$, all $\tilde{d}_{i\ge 4} \ge 0$, and all $B \ge 0$.
     - **(B) Multiplicity-weighted creation ($-g_{ab}^c D_{ab}^c$, $g \ge 1$, physical final-state tension $g\mu_c$ in $S_{ab}^{gc}$, all 37 two-sign and 47 four-sign channels):** Integer weights $w = (1, 1, 2, 1, 2)$ on $i = 3\text{--}7$ cancel every $O(1)$ $g > 1$ channel and bound the 5 remaining kinematically suppressed channels ($\max S \le 1.66\times 10^{-6}$) via AM-GM, yielding **`20.860` (MS00) / `21.008` (MS02) `< 23.408 / 23.382`** (**12.2% / 11.3% contradiction**) for all $(\xi_4,\dots,\xi_7) > 0$ and all $B \ge 0$.
   - Clamping $(\xi_1, \xi_2, \xi_3)$ at Fig. 1's 7-string point and solving Eqs. (2.2)$_{4\text{--}7} = 0$ confirms for **both** 18-channel coprime and 37-channel 21-pair `gcd` that species 4–7 act as a net **sink** on species 3 (`+4.30` coprime, `+6.32` `gcd`) and species 2 (`+0.00` coprime, `+2.20` `gcd`), leaving positive residual $R_3 = +24.37$ / $+26.39$ (driving $\xi_3$ upward, not downward) because $S_{23}^5 = 2.31\times 10^{-11}$ suppresses $(1,2)$ production while $(2,1)$ drains species 3 and annihilates with heavy strings. At $g_s = 0.70$, Eq. (2.2) gives $\xi_4 = 32.4, \xi_5 = 133.6$ ($\Delta\xi_3/\xi_3 = +0.038\%$) vs. Fig. 1's $-8.9\%$.

3. **Re-established $N=7$ shift and full iso-$P_{11} \in [0.001, 0.007]$ manifold ranges (old vs. new):**
   Because `2503.10361` Fig. 1's 7-string curves cannot arise from Eq. (2.2), we dropped the unqualified `$+0.8\%$` $N=7$ shift claim and re-established ALL quoted ranges across **three** realizations (and extended the iso-$P_{11}$ survey to the true $w \le 1$ boundary $g_s = 0.05, w = 0.9503$ at $P_{11} = 0.001$, previously clipped at $g_s = 0.06$):

| Quantity ($G\mu_1 = 1.48\times 10^{-12}, \nu = 1/3$) | Previous Submission | Revised: 3-sp Eq. (2.2) | Revised: 7-sp 21-pair `gcd` (`1012.5014` Fig. 1) | Revised: 7-sp `2503.10361` Fig. 1-matched bracket |
|---|---|---|---|---|
| $g_s=0.04, w=1$: $(\xi_1, \xi_2, \xi_3)$ | 7-sp coprime $(0.0289, 0.456, 0.600)$ | $(0.0286, 0.4414, 0.5758)$ | **$(0.0285, 0.5473, 0.7161)$** (`<0.5%` vs `1012.5014`) | $(0.0268, 0.318, 0.294)$ (digitized Fig. 1 ratios) |
| Benchmark $N=7$ shift (`gs=0.08, P11=0.00234, alphaL`) | `1.719 -> 1.732 (+0.8%)` | `1.719` (`+0.0%`) | **`1.620` (`-5.7%`)**, hvy `0.65` | **`2.160` (`+25.7%`)**, hvy `0.83` |
| Iso-$P_{11}$ $(1/p)/E$ (`alphaL_0.37`, `5f`) | $[6.08, 45.96]$ | $[6.08, 45.96]$ | **$[6.44, 46.50]$** | **$[3.89, 40.51]$** (still no sign switch) |
| Iso-$P_{11}$ $\varepsilon_{\rm shape}$ (`alphaL_0.37`, `5f` / max `NG15`) | $[1.017, 1.757]$ / `1.511` | $[1.017, 1.952]$ / `1.629` | **$[1.017, 1.725]$ / `1.486`** | **$[1.016, 2.821]$ / `2.112`** |
| Iso-$P_{11}$ $(1/p)/E$ (`fixed_0.1`, `5f`) | $[4.99, 16.76]$ | $[4.99, 16.76]$ | **$[5.23, 16.89]$** | **$[3.34, 14.94]$** |
| Iso-$P_{11}$ $\varepsilon_{\rm shape}$ (`fixed_0.1`, `5f` / max `NG15`) | $[1.012, 1.276]$ / `1.195` | $[1.012, 1.332]$ / `1.225` | **$[1.012, 1.253]$ / `1.178`** | **$[1.011, 1.883]$ / `1.586`** |
| $g_s = 0.04, w = 1$ (`alphaL_0.37`, `5f`) | 3-sp `2.085`; Fig. 1 `3.287` | `2.085`, $[12.81, 55.71]$ | **`1.774`**, $[18.18, 57.23]$ | **`3.278`**, $[4.12, 44.24]$ |

---

## Reviewer Request 2: Report the per-bin mismatch in the inverse dictionary and replace unsupported wording with a shape- and uncertainty-aware NG15 fit

> *"Please report the mismatch in the inverse dictionary (result 4, Section 5): `verify.py` section `[6b]` matches only the mean log amplitude over the 14 bins, and at fixed $P_{11}$ the matched spectra still differ from the target by up to a factor $1.8$ to $3.8$ in a bin. Either state this and drop the wording that these tensions 'match' the NG15 amplitude and 'quantitatively account' for the $+0.83$ dex shift, or justify those statements with a fit that includes the spectral shape and data uncertainties."*

### Changes Made (`SOLUTION.md` Result 5, Derivation Sec. 6 Table 3, Verification Item 4, Comparison table; `verify.py` Section `[6b]`)

1. **Withdrew unsupported wording & explicitly reported the factor `1.814–3.830×` per-bin mismatch:**
   - Removed all claims that fixed-$P_{11} = 0.00234$ tension boosts "match" the NG15 spectrum or "quantitatively account for" the $+0.83\text{ dex}$ shift between `2307.02399` and `2503.10361`.
   - Explicitly tabulated the bin-1 overshoot (`1.81–3.83×`), bin-14 undershoot (`0.50–0.71×`), and worst-bin factor (`maxerr = 1.814–3.830×`) for every fixed-$P_{11}$ mean-amplitude match in both `SOLUTION.md` (Result 5 and Derivation Sec. 6 Table 3) and `verify.py` Section `[6b](i)`.

2. **Added a full shape- and data-uncertainty-aware 14-bin NG15 HD free-spectrum PDF likelihood analysis:**
   - Embedded the 14 unclipped NG15 Hellings–Downs free-spectrum posterior KDEs extracted from `2503.10361` Fig. 6 (`bestfitsFixedAlpha.pdf`) directly into `verify.py` (`ng15_m2lnL`, zero external I/O) and validated them against both `2307.02399` ($p \ge 10^{-3}$ gauge template MLE: $\log_{10} G\mu = -11.709, \log_{10} p = -2.646, -2\ln\mathcal{L} = 51.16$ vs. unconstrained $-12.000, -3.202, -2\ln\mathcal{L}_0 = 51.07$; ordinary gauge string $p=1$: $\log_{10} G\mu = -9.387, \Delta(-2\ln\mathcal{L}) = +6.34$) and `2503.10361` Sec. 4.3.
   - Summary of old vs. new inverse-dictionary findings:

| Inverse-Dictionary Case | Previous Submission (`SOL.md` / `verify.py` [6b]) | Revised Submission (Explicit Mismatch + 14-Bin NG15 PDF Likelihood) |
|---|---|---|
| Fixed $P_{11}=0.00234$, $\nu=1/3, g_s=0.08, \alpha=0.1$ | Quoted $G\mu_1 = 8.03\times 10^{-12}$ (`+0.73 dex`) as "matching NG15" (omitted `maxerr = 2.240` from `SOLUTION.md`) | Mean-amp: `bin1/tgt = 2.24×`, `bin14/tgt = 0.63×`, `maxerr = 2.240×`, $\Delta(-2\ln\mathcal{L}) = +1.43$; direct NG15 MLE: $\log_{10} G\mu_1 = -11.082$ (`+0.75 dex`), `maxerr = 2.353×`, $\Delta = +1.39$ (PASS LVK `2.36e-9`) |
| Fixed $P_{11}=0.00234$, $\nu=1/3, g_s=0.08, \alpha_L\xi_i$ | Quoted $G\mu_1 = 1.80\times 10^{-11}$ (`+1.08 dex`) as "matching NG15" (omitted `maxerr = 3.830`) | Mean-amp: `bin1/tgt = 3.83×`, `bin14/tgt = 0.50×`, `maxerr = 3.830×`, $\Delta = +3.14$; direct NG15 MLE: $\log_{10} G\mu_1 = -10.834$ (`+1.00 dex`), `maxerr = 2.893×`, $\Delta = +2.51$ (PASS LVK `1.32e-9`) |
| Fixed $P_{11}=0.00234$, $\nu=1/3, g_s=0.25, \alpha_L\xi_i$ | Quoted $G\mu_1 = 1.80\times 10^{-11}$ (`+1.08 dex`) (omitted `maxerr = 3.502`) | Mean-amp: `bin1/tgt = 3.50×`, `bin14/tgt = 0.51×`, `maxerr = 3.502×`, $\Delta = +2.81$; direct NG15 MLE: $\log_{10} G\mu_1 = -10.828$ (`+1.00 dex`), `maxerr = 2.631×`, $\Delta = +2.26$ (PASS LVK `1.35e-9`) |
| Fixed $P_{11}=0.00234$, $\nu=1/2, g_s=0.08, \alpha_L\xi_i$ | Quoted $G\mu_1 = 5.03\times 10^{-12}$ (`+0.53 dex`) (omitted `maxerr = 1.814`) | Mean-amp: `bin1/tgt = 1.81×`, `bin14/tgt = 0.71×`, `maxerr = 1.814×`, $\Delta = +1.64$; direct NG15 MLE: $\log_{10} G\mu_1 = -11.244$ (`+0.59 dex`), `maxerr = 2.246×`, $\Delta = +0.96$ (PASS LVK `3.64e-9`) |
| Joint $(G\mu_1, g_s, w)$ 14-bin NG15 fit ($\nu=1/3, \alpha_L\xi_i$) | Not performed | Free-$w$ recovers steep slope ($\Delta = +0.01\text{--}+0.02$ at $P_{11} = 10^{-7}, \log_{10} G\mu_1 \approx -12.07$) **but fails LVK O3 by `6.5×`** (`5.0–5.1e-8`). Under `2503.10361`'s $w \in [0.01, 1]$ prior: LVK-passing MLE sits at $g_s=0.05, w=0.03, \log_{10} G\mu_1 = -11.40$ ($\Delta = +0.61$, `5.80e-9`), and **trapezoidal log-prior marginalization gives $\log_{10}(G\mu_1) = -11.01^{+0.33}_{-0.29}$**, reproducing `2503.10361` Sec. 4.3's $-11.0^{+0.4}_{-0.2}$ within `0.01 dex` via the $w \ge 0.01$ prior floor + NG15 bin uncertainties + $(g_s, w)$ prior volume (not a shape-preserving match at fixed $P_{11} = 0.00234$). |

---

## Additional Errata & Verification Improvements

1. **Primary-source citation, equation, and factual corrections:** Corrected `M. Raidal` $\to$ **`J. Raidal`** (Juhan Raidal) in `## Sources`; fixed `2503.10361` $B$-parameter note (`B=0` in Sec. 3.1/Fig. 1, `B=1` in Sec. 3.2.4/Sec. 4 NG15 fits) and co-author overlap with `1012.5014` (two shared authors: Avgoustidis and Copeland); corrected primary-source equation/table/figure citations (`2307.02399` main text / Fig. 1(D) combined NG15+EPTA DR2new fit rather than Table I; `1012.5014` Eqs. 10–11; `0912.4004` Eq. 8 and Fig. 4; `2503.10361` Eq. 2.8, Eqs. 2.15–2.16, and Sec. 3.2.2; `astro-ph/0512582` Eqs. 2, 5–6; `2512.16821` Eqs. 4.1–4.12, 4.16, and 5.17–5.18).
2. **Numerical quadrature & solver hardening in `verify.py`:** Replaced unweighted marginalization sum and biased `np.cumsum` CDF with explicit trapezoidal quadrature in $(\ln g_s, \ln w)$ and trapezoidal CDF on $\log_{10}(G\mu_1)$; added defensive $v \le 1 - 10^{-9}$ clipping in `solve_vos_1scale`, `compute_omega_gw`, and `compute_omega_25hz` (preventing latent `sqrt(1-v^2)` warnings at $B=1, w=0.01$); upgraded Section `[3A.2]` to exact velocity-dependent $\tilde{c}_i(\sqrt{2}v_i)$ with 2D $B \ge 0$ verification and $g \ge 1$ weighted AM-GM bounds.
3. **True $w \le 1$ boundary included at $P_{11} = 0.001$:** Added $g_s = 0.05, w = 0.9503$ (just above $g_{s,\min}(w=1) = 0.0487$) to the iso-$P_{11}$ survey, updating the 3-species worst-case $\varepsilon_{\rm shape}$ from `1.757` (at $g_s = 0.06$) to `1.952` (`NG15`: `1.629`; 68% CL bracket `1.784–2.014`).
4. **Expanded verified `## Sources`:** Opened and added `arXiv:1603.01275` (Charnock et al.), `arXiv:2306.16213`, and `arXiv:2306.16219` (NANOGrav 15-yr papers), added the PRD publication details and DOI for `arXiv:2306.17147`, and verified strict 1-to-1 bijection between body citations and all 16 `## Sources` entries.
5. **Clean `verify.py` entrypoint & runtime:** Wrapped top-level execution in `if __name__ == "__main__": main()`, added `NUMEXPR_NUM_THREADS=1`, and verified cold execution from `/tmp` under `python3 -W error` in `151.80 s` (exit code `0`, zero warnings, zero network or file I/O).
