# Revision Summary for PC-004086 (Issue #12881)

This document summarizes point-by-point how every reviewer request on Issue `#12881` (`<!-- pc-intake:revision-1 -->`) has been addressed in `SOLUTION.md` and `verify.py`.

---

## Request 1 — Citations, Novelty Boundary of Theorem 1, and Open-Question Attribution

**Reviewer request:**
> *Please cite the known result behind the Step 1 lemma of Theorem 1B (Polyanskiy and Wu, arXiv:1508.06025, Theorem 21 and its proof for binary inputs, together with Ordentlich and Polyanskiy, arXiv:2010.01987, for the reduction from general to binary inputs), state which part of Theorem 1 is new relative to it, and attribute the quoted open question to the Physics Commons problem statement, since that wording does not appear in the Tkačik and Bialek or Panzeri et al. texts we checked.*

**Changes made:**
1. **Downloaded, opened, and cited both papers (`## Result`, `## Derivation` Sec. 2 & 4, `## Sources` #3–4, `## Comparison with known results`, and `verify.py` Sec. 1A):**
   - Cited **Y. Polyanskiy and Y. Wu**, *Strong data-processing inequalities for channels and Bayesian networks*, `arXiv:1508.06025v4` (2016; Springer 2017), specifically Theorems 3 & 4 (Appendices A.2–A.3: $\eta_I = \eta_{\mathrm{KL}} = \eta_{\chi^2}$ on general spaces), Theorem 1 & Remark 8 (Dobrushin TV bound), and **Theorem 21 & Appendix B** ($\frac{1}{2}H^2(P, Q) \le \eta(\{P, Q\}) \le H^2(P, Q) - \frac{1}{4}H^4(P, Q) = 1 - BC(P, Q)^2$ via Cauchy–Schwarz on the Le Cam divergence $\mathrm{LC}_\beta$, noting the typographical `/2` in Eq. (85) vs. the proof on p. 28).
   - Cited **O. Ordentlich and Y. Polyanskiy**, *Strong Data Processing Constant is Achieved by Binary Inputs*, `arXiv:2010.01987v2` (2021), specifically **Theorems 1–2 and Corollary Eq. (2)** reducing $\eta_{\mathrm{KL}}$ (and all $\eta_f$) on countable input alphabets to binary inputs and yielding $\frac{1}{2}\mathrm{diam}_{H^2}(K) \le \eta_{\mathrm{KL}}(K) \le 1 - \inf_{r_1, r_2} BC(K_{r_1}, K_{r_2})^2$.
   - Reframed Steps 1–2 of Theorem 1B explicitly as recalling this known Polyanskiy–Wu / Ordentlich–Polyanskiy channel inequality, with our 4-line variance-decomposition + refining-partition check serving only as a self-contained standard-Borel verification on uncountable spike-train path spaces.
2. **Stated the novelty boundary of Theorem 1 (`## Derivation` Sec. 4 & `## Comparison with known results`):**
   - Explicitly separated what is **known** (the abstract channel SDPI $\eta_{\mathrm{KL}}(K) \le 1 - \inf BC^2$, stationary Poisson capacity, and continuous-time AWGN feedback identity) from what is **new** here:
     - **Theorem 1A:** Stagewise biophysical loss decomposition $\Delta_{\mathrm{proj}} + \Delta_{\mathrm{filt}} + \Delta_{\mathrm{spk}}$.
     - **Theorem 1B Step 3:** Path-space Doléans–Dade / Jacod–Brémaud Hellinger-martingale lower bound $BC(P_{Y|r}, P_{Y|r'})^2 \ge \exp(-MT(\sqrt{\lambda_{\max}} - \sqrt{\lambda_{\min}})^2)$ for causal, history-dependent multivariate SRM/GLM point processes with arbitrary predictable multiplicative refractoriness/lateral inhibition $a_m(t; Y_{<t}) \in [0, 1]$ (including zero-intensity dead times $a_m = 0$ and the $\lambda_{\min} = 0$ boundary via Poisson thinning).
     - **Theorem 1C:** Explicit finite-$T$ 1D capacity upper bound $C_{\mathrm{Pois}}^{\mathrm{ref}}(\bar{\lambda}; \lambda_{\min}, \lambda_{\max}, \tau_{\mathrm{ref}}, T)$ under combined absolute and predictable multiplicative refractoriness.
     - **Theorem 1D:** Girsanov–Hellinger SDPI and Duncan–Kadota feedback-capacity bounds for diffusive LIF/ExpIF/AdEx readouts invariant to deterministic threshold resets, refractory clamps $A_m(t)$, and causal nonlinear ionic/adaptation currents $\psi_m(V_m, Y_{<t})$.
   - Added a dedicated top row for Polyanskiy & Wu (2016/2017) + Ordentlich & Polyanskiy (2021) in `## Comparison with known results`.
3. **Corrected open-question attribution (`## Which open part`):**
   - Attributed the block-quoted question verbatim to the **Physics Commons problem statement (`PC-004086` / `PC-4086`)**.
   - Separately quoted verbatim what **Tkačik & Bialek (`arXiv:1412.8752`, Sec. II)** actually wrote (*"the relationship between the total information and the component which is accessible in simple form is an issue in neural coding that needs to be explored more fully"*) and what **Panzeri et al. (*Nat. Rev. Neurosci.* 23, 2022, p. 559 & Box 2)** actually wrote (*"little is known about whether downstream networks can use all the encoded information they receive"*; *"it is therefore important to study the form of the readout, the features of the downstream biological circuitry that introduce readout suboptimalities and how readout suboptimalities are affected by noise correlations"*).
   - Also cleaned `## Sources` so every single entry was directly downloaded, opened, and inspected (removing three unreferenced/unopened entries from the prior list and adding Polyanskiy & Wu and Ordentlich & Polyanskiy).

---

## Request 2 — Withdrawal of Invalid Lower-Bound & LIF-Ceiling Claims; Transparent Bounds vs. Estimates

**Reviewer request:**
> *Please withdraw or correct the claims of constructive lower bounds on the maximum fraction and of a rate-matched LIF ceiling: a ratio of two cross-validated information lower bounds is not a lower bound (your output reaches 1.039 and 1.059), one fitted LIF readout is not a maximum (the observed spike-budget-matched value 0.658 that you set against the 0.629 ceiling already exceeds it), and the proven Theorem 1 bounds print as 1.00 for 20 or more readout neurons, so the comparisons with downstream areas should be presented as estimates for particular readouts unless valid bounds are supplied.*

**Changes made:**
1. **Withdrew all claims that $\hat{I}_{\mathrm{CV}}(S; Y) / \hat{I}_{\mathrm{up}}^{\mathrm{ref}}$ is a "constructive lower bound on $\eta^*(\mathcal{F})$" (`## Result`, `## Which open part`, `## Derivation` Sec. 7, `## Verification`, `verify.py`):**
   - Explicitly explained why a ratio of two variational lower-bound estimates is neither a lower nor an upper bound on $I(S; Y)/I(S; R)$ (which is why point estimates reach `1.039`, `1.033`, and `1.059` when the low-dimensional readout decoder suffers less regularization loss than the high-dimensional upstream decoder).
   - Reframed every $\hat{\eta}_{\mathrm{CV}}$ value strictly as a **cross-validated decoder-based ratio estimate for a particular fitted readout**, reporting paired trial-level bootstrap 95% CIs on `eta_app`, `eta_med`, `PSP`, `LIF`, and `SRM` across all 4 sessions (Table B).
2. **Withdrew all "rate-matched LIF ceiling" claims (`## Result`, `## Derivation` Sec. 7, `## Verification`, `verify.py`):**
   - Removed every occurrence of "rate-matched causal LIF ceiling" / "LIF ceiling" and framed our LIF readout accurately as **one particular fitted causal LIF readout instance** (heuristic nested count-based weights, fixed $\sigma_{\max}=0.35, \sigma_V=0.20, \tau_{\mathrm{ref}}=2\text{ ms}$).
   - Explicitly highlighted Session 7 (`VISp -> VISa`), where the observed spike-budget-matched downstream estimate (`0.658`) exceeds the particular fitted LIF estimate (`0.629 [0.51, 0.75]`), directly confirming that one fitted LIF readout is not a maximum over $\mathcal{F}_{\mathrm{LIF}}$ (and asserted this transparently in `verify.py`).
3. **Supplied a valid conservative entropy-normalized lower-bound estimator (`## Derivation` Sec. 7, `## Verification` Table B, `verify.py` `eval_valid_entropy_lb`):**
   - Using the deterministic upper bound $I(S; R) \le H(S) \le \log_2 4 = 2.000\text{ bits}$ and the Barber–Agakov plug-in lower-bound estimator $\hat{I}_{\mathrm{LB}}(q; Y) = \hat{H}(S) + \frac{1}{K}\sum_k \log_2 q^{(f(k))}(s_k \mid y_k)$ (where concavity gives $\mathbb{E}[\hat{H}(S)] \le H(S)$, avoiding the $+D_{\mathrm{KL}}(P_S \| p_{\mathrm{tr}})$ prior-mismatch bias), we compute the finite-sample conservative lower-bound estimate $\hat{\eta}_{\mathrm{LB}}^{(2\mathrm{b})}(F) = \hat{I}_{\mathrm{LB}} / 2.0$ (satisfying $\mathbb{E}[\hat{\eta}_{\mathrm{LB}}^{(2\mathrm{b})}] \le I(S; F(R))/\log_2 4 \le \eta^*(\mathcal{F})$ under i.i.d. trials and strictly $\le 1$ sample-wise, with sampling uncertainty quantified by trial-level bootstrap 95% CIs):

| Session (`M = M_dn`) | Old (misnamed "constructive LB" / "LIF ceiling") | New CV Ratio Est [95% CI] (particular readout, NOT a bound) | New Conservative LB Est $\hat{\eta}_{\mathrm{LB}}^{(2\mathrm{b})}$ [95% CI] (`/H_emp`) |
|---|---:|---:|---:|
| Sess 2 (`M=114`) LIF / SRM | 0.932 / 0.618 | 0.932 [0.85, 1.01] / 0.618 [0.49, 0.74] | **0.552** [0.49, 0.60] (0.624) / **0.366** [0.28, 0.44] (0.414) |
| Sess 7 (`M=63`) LIF / SRM | 0.629 ("ceiling" < obs 0.658) / 0.209 | 0.629 [0.51, 0.75] / 0.209 [0.05, 0.35] | **0.197** [0.14, 0.24] (0.208) / **0.065** [0.01, 0.11] (0.069) |
| Sess 11 (`M=79`) LIF / SRM | 0.949 / 0.460 | 0.949 [0.88, 1.03] / 0.460 [0.37, 0.56] | **0.557** [0.51, 0.60] (0.622) / **0.270** [0.21, 0.32] (0.301) |
| Sess 19 (`M=78`) LIF / SRM | 0.829 / 0.259 | 0.829 [0.69, 0.96] / 0.259 [0.17, 0.36] | **0.331** [0.25, 0.40] (0.344) / **0.104** [0.06, 0.13] (0.107) |

4. **Clarified the tightness regime of Theorem 1 upper bounds (`## Verification` Table A & `verify.py` Sec. B3–B4):**
   - Explicitly displayed Theorem 1B/1C bounds across $M = 1, 4, 20, M_{\mathrm{dn}}$ alongside **Polyanskiy & Wu Theorem 21's lower bound** `PW21_LB = 1 - BC`:
     - At $T = 200\text{ ms}$, Theorem 1B/1C gives sharp $< 1$ upper bounds at $M = 1$ (`0.136–0.360` class-level using $\bar{\lambda}_{\mathrm{dn}}$, or `0.147–0.391` using the lower 95% CI of $\hat{I}_{\mathrm{up}}^{\mathrm{ref}}$) and $M = 4$ (`0.543–0.916`), while saturating to `0.990–1.000` at $M = 20$ and `1.000` at $M = M_{\mathrm{dn}}$ — matching `PW21_LB = 0.898–0.998` ($M=20$) and `0.9999–1.0000` ($M = M_{\mathrm{dn}}$), which proves independent spiking stochasticity alone does not cap $\eta^*(\mathcal{F}_{\mathrm{SRM}})$ below $1$ at $M \ge 20, T = 200\text{ ms}$.
     - On short cortical windows ($T = 20\text{ ms}$), Theorem 1B stays strictly below $1$ even at $M = 20$ (`0.366–0.710`) and at $M = M_{\mathrm{dn}}$ in Sessions 7, 11, 19 (`0.835–0.854`).
   - Also added a brief biophysical clarification explaining why a single diffusive LIF neuron (`M=1`, `0.286–0.637`) is not bounded by the trial-averaged PSTH-range SRM class (`0.136–0.360`), because threshold crossings create transient suprathreshold hazard surges governed instead by Theorem 1D (which already permits $\ge 5.52\text{ bits} > H(S)$ at $M=1$ even if the unfiltered synaptic input current itself were capped at $\sigma_{u,\max}=0.35$, and even more for our raw 1 ms spike-sum drive normalized to filtered potential SD $\sigma_{\max}=0.35$).

---

## Request 3 — Exact Poisson Total Variation Distance for Dobrushin's Bound Comparison

**Reviewer request:**
> *Please correct the comparison with Dobrushin's bound: the column computed as sqrt(1 - BC^2) is not the total variation distance, and with the exact Poisson total variation for your table rows the improvement is about 2.1 to 3.8 times when the minimum rate is positive (not 2.5 to 4.7 times), with no improvement at zero minimum rate.*

**Changes made (`## Result`, `## Derivation` Sec. 2, `## Verification` Sec. 1, `## Comparison with known results`, `verify.py` `exact_pois_tv` & Sec. 1B):**
- Replaced `np.sqrt(1 - BC^2)` (which is only the Le Cam / Fuchs–van de Graaf upper bound on $d_{\mathrm{TV}}$, not $d_{\mathrm{TV}}$ itself) with the **exact Poisson total variation distance**
  $$d_{\mathrm{TV}}(\mathrm{Pois}(\lambda_{\min}), \mathrm{Pois}(\lambda_{\max})) \;=\; \frac{1}{2}\sum_{k=0}^\infty |p_{\lambda_{\max}}(k) - p_{\lambda_{\min}}(k)| \;=\; \begin{cases} 1 - e^{-\lambda_{\max}}, & \lambda_{\min} = 0, \\ \mathbb{P}(\mathrm{Pois}(\lambda_{\min}) \le k^*) - \mathbb{P}(\mathrm{Pois}(\lambda_{\max}) \le k^*), & \lambda_{\min} > 0, \end{cases}$$
  where $k^* = \lfloor(\lambda_{\max} - \lambda_{\min})/\ln(\lambda_{\max}/\lambda_{\min})\rfloor$, cross-verified between the closed-form CDF formula and direct PMF summation to $< 10^{-13}$ in `verify.py`.
- Updated every table and prose statement with old vs. new numbers:

| $[\lambda_{\min}, \lambda_{\max}]$ | Thm 1B ($1 - BC^2$) | Old Column ($\sqrt{1 - BC^2}$, Le Cam UB) | Old Ratio | New Exact Dobrushin $d_{\mathrm{TV}}$ | New Exact Improvement $d_{\mathrm{TV}}/(1 - BC^2)$ |
|---|---:|---:|---:|---:|---:|
| $[0.0, 0.5]$ | 0.3935 | 0.6273 | 1.59× | **0.3935** | **1.00× (no improvement)** |
| $[0.5, 1.0]$ | 0.0822 | 0.2867 | 3.49× | **0.2387** | **2.90×** |
| $[1.0, 2.0]$ | 0.1577 | 0.3971 | 2.52× | **0.3298** | **2.09×** |
| $[5.0, 6.0]$ | 0.0445 | 0.2110 | 4.74× | **0.1703** | **3.82×** |
| $[10.0, 12.0]$ | 0.0871 | 0.2951 | 3.39× | **0.2358** | **2.71×** |

- Updated prose everywhere from *"2.5–4.7×"* to **"$2.09\text{--}3.82\times$ ($2.1\text{--}3.8\times$) when $\lambda_{\min} > 0$, with no improvement ($1.00\times$) at $\lambda_{\min} = 0$"**.

---

## Verification of Final Submission

Executed from both the submission directory and `/tmp` under a clean environment (`env -i PATH="$PATH" python3 -B -W error verify.py`, offline, `OPENBLAS_NUM_THREADS=1`, stdlib + `numpy` + `scipy` only, reading bundled `steinmetz_visual_4sess.npz`):
- `python3 -B -W error -u verify.py` $\to$ **Exit code `0`**, zero warnings, all assertions passed in **`~40 s`**.
