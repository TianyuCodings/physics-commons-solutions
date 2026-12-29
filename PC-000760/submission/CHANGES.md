# Revision Log (`CHANGES.md`) — PC-000760 (Issue #11590)

This document details every revision made to `SOLUTION.md` and `verify.py` in direct response to the three expert reviewer requests on [Physics Commons Issue #11590](https://github.com/OpenRSI-Foundation/physics-commons/issues/11590). All updated numbers below are reproduced by `python3 verify.py` (stdlib, `numpy`, and `scipy` only; no network calls).

---

## Reviewer Request 1 — Amplitude-Cap Dependence of Theorem 2, `'FREE'` Rows, and Theorem 3

> **Reviewer request (verbatim):** *"1. Please correct or withdraw the statements that hold 'even for unconstrained a' or 'regardless of p(a)' (Theorem 2 and the 'FREE' rows), because they depend on the amplitude cap: rerunning your code with a cap of 1000 instead of 100 lowers the envelope ratio from 2.07 to 0.90 (LWFA 1 GeV, a0=25) and from 1.54 to 0.81 (2 GeV), and raising the Theorem 3 cap from 60 to 300 lowers the joint separation from 2.76 to 1.77 sigma (1 GeV) and from 7.49 to 5.67 sigma (2 GeV), so each result should state a physically justified cap and how it depends on it."*

### Actions Taken
1. **Withdrawn claims:** Every claim that Theorem 2, Theorem 3, or the arbitrary-chirp bounds hold *"even for unconstrained $a$"*, *"regardless of $p(a)$"*, or for *"FREE"* overlaps has been **withdrawn** from `SOLUTION.md` and `verify.py`. All `'FREE'` labels have been replaced with explicit finite upper bounds $a_{\max}$ tied to physical laser-facility hardware/focus ceilings. (The only remaining unconstrained statement is the *negative* Theorem 1(a) electron-only non-identifiability theorem, where allowing unconstrained $p\in\mathcal{P}([0,\infty))$ breaks identifiability.)
2. **Physical explanation of unconstrained hull breakdown:** Added an explicit derivation explaining *why* the unconstrained 2D concave envelope breaks down at ultra-high $a_{\max}$: although leading-edge cooling slows QC's peak quantum parameter to $\chi_{\max}^{\rm QC}(a)\propto (\ln a)^{3/4}$, this still diverges slowly as $a\to\infty$ while fractional energy loss saturates ($\Delta E_{\rm QC}(a)\le 1$). Consequently, a two-point mixture $(1-\epsilon)\delta_0 + \epsilon\delta_{a_{\max}}$ matching $\Delta E_{\rm QS}$ achieves hard-gamma yield $\Delta E_{\rm QS}\cdot Y_{\rm QC}(a_{\max})/\Delta E_{\rm QC}(a_{\max})$, whose slope eventually overtakes $Y_{\rm QS}/\Delta E_{\rm QS}$ above a finite crossover $a_{\rm crit}$ ($a_{\rm crit} \approx 652$ at LWFA $1\text{ GeV}, a_0=25$ and $a_{\rm crit}\approx 379$ at LWFA $2\text{ GeV}, a_0=15$, corresponding to unphysical intensities $I\approx 3\text{–}9\times 10^{23}\text{ W cm}^{-2}$, $>600\times$ nominal petawatt focus and deep into Breit–Wheeler pair cascades).
3. **Extended LCFA interpolation grid & converged quadrature:** Extended `LCFAEngine.chi_g` from $100$ to $1000$ (eliminating clipping at $a=1000$ / $16.5\text{ GeV}$) and increased Theorem 2 QC phase resolution from `n_phi=70` to converged `n_phi=240`.
4. **Physically justified facility caps:** Every facility row now specifies a physically motivated cap alongside wide sensitivity caps:
   - **Astra-Gemini (Los et al. 2026):** measured peak focus $a_0=21.4\pm 1.8$; published uniform prior ceiling $a_{\max}=35$ (and $10\%$-calibrated $a_{\max}=11$).
   - **PW LWFA $1\text{–}2\text{ GeV}$ ($a_0=15$):** physical focus-energy/spot ceiling $a_{\max}=30$ ($2a_0$) and conservative wide cap $a_{\max}=60$ ($4a_0$), plus sensitivity rows at $a_{\max}=100, 300$.
   - **SLAC FACET-II E-320 ($10\text{ GeV}, a_0=6$):** $10\text{–}20\text{ TW}$ hardware peak $\approx 7.3$, conservative cap $a_{\max}=15$ ($2.5a_0$), plus wide sensitivity caps $a_{\max}=30, 100$.
   - **DESY LUXE ($16.5\text{ GeV}, a_0=6$):** Phase-0 peak $\xi\approx 7.9$, Phase-1 peak $\xi\approx 23.6$, conservative cap $a_{\max}=25$, plus wide sensitivity cap $a_{\max}=100$.

### Old vs. New Numbers (Reviewer Point 1)
- **Theorem 2 — Cap-Dependent 2D Concave Envelope $Y_{\rm QS}/\mathcal{U}_{\rm QC}(\Delta E; a_{\max})$** (`verify.py` Section `[3/7]`):

| Benchmark | $\chi_0$ | Old `'FREE'` ($a\le 100\text{–}200$) | $1.1a_0$ | $1.5a_0$ | $2.0a_0$ | $3.0a_0$ | $a\le 100$ | $a\le 300$ | $a\le 1000$ | $a_{\rm crit}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| LWFA $1\text{ GeV}$ ($a_0=15, s_c=0.45$) | 0.18 | $0.57\times$ | $1.92\times$ | $1.19\times$ | $0.93\times$ | $0.75\times$ | $0.56\times$ | $0.39\times$ | $0.29\times$ | $27$ |
| LWFA $1\text{ GeV}$ ($a_0=25, s_c=0.50$) | 0.30 | $2.07\times$ | $4.39\times$ | $3.41\times$ | $2.87\times$ | $2.33\times$ | $2.02\times$ | $1.27\times$ | **$0.90\times$** | $652$ |
| LWFA $2\text{ GeV}$ ($a_0=15, s_c=0.55$) | 0.36 | $1.54\times$ | $3.45\times$ | $2.69\times$ | $2.34\times$ | $2.01\times$ | $1.51\times$ | $1.06\times$ | **$0.81\times$** | $379$ |
| E-320 $10\text{ GeV}$ ($a_0=6, s_c=0.60$) | 0.71 | $1.68\times$ | $2.40\times$ | $2.18\times$ | $2.14\times$ | $2.12\times$ | $1.66\times$ | $1.38\times$ | $1.20\times$ | $>1000$ |
| LUXE $16.5\text{ GeV}$ ($a_0=6, s_c=0.60$) | 1.18 | $1.61\times$ | $1.67\times$ | $1.61\times$ | $1.61\times$ | $1.61\times$ | $1.61\times$ | $1.61\times$ | $1.51\times$ | $>1000$ |

  *(Reproduces the reviewer's exact checks: $a_{\max}=100\to 1000$ lowers LWFA $1\text{ GeV}, a_0=25$ to $0.90\times$ and LWFA $2\text{ GeV}$ to $0.81\times$; small $2.07\to 2.02$ / $1.54\to 1.51$ shift at $a\le 100$ reflects converged `n_phi=240` and extended `chi_g<=1000`.)*

- **Theorem 3 — Cap Sensitivity (Legacy QS-cov vs. Revised Heteroscedastic+Common-Sys IPM)** (`verify.py` Sections `[4A]`–`[4B]`):
  - **LWFA $1\text{ GeV}$ ($a_0=15$):** Legacy QS-cov drops $2.70\sigma\to 1.73\sigma$ from $a_{\max}=60\to 300$ (matching the reviewer's $2.76\to 1.77\sigma$). Under Revised Theorem 3 (Model I), $Z^\star(1)$ / $Z^\star(2000)$ / $N_{5\sigma}^{\rm I}$ are: $a\le 30$: $5.48\sigma$ / $235.1\sigma$ / $N=1$; $a\le 60$: $0.91\sigma$ / $6.48\sigma$ / $N=373$; $a\le 100$: $0.85\sigma$ / $3.79\sigma$ / $N=\infty$; $a\le 300$: $0.79\sigma$ / $2.71\sigma$ / $N=\infty$.
  - **LWFA $2\text{ GeV}$ ($a_0=15$):** Legacy QS-cov drops $7.39\sigma\to 5.59\sigma$ from $a_{\max}=60\to 300$ (matching the reviewer's $7.49\to 5.67\sigma$). Under Revised Theorem 3 (Model I), $Z^\star(1)$ / $Z^\star(2000)$ / $N_{5\sigma}^{\rm I}$ are: $a\le 30$: $8.68\sigma$ / $254.3\sigma$ / $N=1$; $a\le 60$: $3.12\sigma$ / $18.17\sigma$ / $N=9$; $a\le 100$: $2.88\sigma$ / $11.99\sigma$ / $N=11$; $a\le 300$: $2.59\sigma$ / $9.49\sigma$ / $N=15$.

---

## Reviewer Request 2 — Worst-Case Type-I Control, QC Null Variance Heterogeneity, and Campaign-Common Systematics

> **Reviewer request (verbatim):** *"2. Please fix the claim of exact worst-case Type-I control and the shot counts that follow from it: your witness has unit variance only for the covariance built from the QS prediction, while some QC amplitudes with zero mean T have statistical variance about 7 (1 GeV case), and the calibration and theory errors are redrawn independently on every shot, although a common error does not average down with N (with these held common, the Los CsI witness at N=7 gives about 2.8 sigma rather than 5)."*

### Actions Taken
1. **Explicit quantitative audit of both defects (`verify.py` Sections `[4A]` and `[7A-1]`):**
   - Verified on the old LWFA $1\text{ GeV}$ ($a\le 60$) witness that while $\mathrm{Var}_{\rm stat}^{\rm QS}(T)=0.94$, at the zero-mean QC vertex $a=60.0$ ($\mathbb{E}_{\rm QC}[T]=-1.7\times 10^{-8}$) the true statistical variance is **$\mathrm{Var}_{\rm stat}^{\rm QC}(T)=7.87$** (reproducing the reviewer's $\sim 7$) and common systematic variance is $416.4$, causing 20,000-trial Poisson+Multinomial+common-sys MC at $N=4$ to suffer an empirical false-positive rate of **$44.96\%$** ($\mathrm{std}(Z)=41.83$) rather than nominal $2.87\times 10^{-7}$.
   - Verified on the old Los 2026 CsI witness ($\Delta_1 = 1.949$) that $v_{\rm shot}=0.598$ and $v_{\rm com}=0.402$; holding calibration and theory errors common across $N=7$ shots drops the SNR from $5.16\sigma$ to **$2.79\sigma$** (reproducing the reviewer's $\approx 2.8\sigma$), saturating at $3.07\sigma$ as $N\to\infty$.
2. **New Revised Theorem 3 (Heteroscedastic & Common-Systematic Minimax Witness):**
   - Replaced the single QS-covariance Hilbert projection with a conservative heteroscedastic **per-vertex $N$-shot covariance model** $\Sigma_{N,k}$ separating:
     - per-shot statistical variance ($\propto 1/N$) using a **Poisson-safe conservative envelope** $\Sigma_{\rm stat}^{\rm env}(\boldsymbol{\mu}_k) = \mathrm{diag}(\max(\mathbf{e}_k,\mathbf{e}_{\rm QS},\epsilon_e)/N_{{\rm eff},e},\,\max(\mathbf{g}_k,\mathbf{g}_{\rm QS},g_{\min})/(N_e\varepsilon_\gamma))$ (strictly dominating both $\Sigma_{\rm stat}(\boldsymbol{\mu}_k)$ and $\Sigma_{\rm stat}(\boldsymbol{\mu}_{\rm QS})$, eliminating zero-count Gaussian variance collapse while preserving conservative Type-I control),
     - per-shot random beam jitter ($\delta\mu_0,\delta\sigma_0$), treated as $\propto 1/N$ in **Model I** and as a fixed campaign-common bias ($\propto 1$) in the ultra-conservative **Model II**, and
     - campaign-common calibration & theory systematics ($C_e$, $\delta_{\gamma,\rm norm}$, $\delta_{\gamma,E}$, Blackburn 2025 NLO LCFA), held **fixed across all $N$ shots** (never scaling as $1/N$).
   - Proved by statistical linearity + Jensen's inequality on rank-1 systematic squares that for *any* shot-varying overlap sequence $\{p_t\}_{t=1}^N$ with campaign average $\bar{p}\in\Delta_K$, $\mathrm{Var}_{H_0}(\mathbf{w}^\top\bar{\mathbf{y}}_N \mid \{p_t\}) \le \mathbf{w}^\top \Sigma_N(\bar{p})\mathbf{w}$ where $\Sigma_N(p)=\sum_k p_k\Sigma_{N,k}$.
   - Proved exact convex minimax duality:
     $$Q_N^\star = \min_{p\in\Delta_K} (\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p)^\top \Sigma_N(p)^{-1}(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}_p) = \max_{\mathbf{w}\in\mathbb{R}^d}\left[2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS} - \max_{1\le k\le K}\left(2\mathbf{w}^\top\boldsymbol{\mu}_k + \mathbf{w}^\top\Sigma_{N,k}\mathbf{w}\right)\right],$$
     solved globally to certified relative primal–dual gap $<10^{-6}$ via a Nesterov–Nemirovskii self-concordant log-barrier interior-point method. By AM–GM, any dual-feasible $\mathbf{w}$ with $Q_d(\mathbf{w})>0$ guarantees worst-case Gaussian null significance $\inf_{\{p_t\}} (\mathbf{w}^\top(\boldsymbol{\mu}_{\rm QS}-\boldsymbol{\mu}[\bar{p}]))/\sqrt{\mathbf{w}^\top\Sigma_N(\bar{p})\mathbf{w}} \ge \sqrt{Q_d(\mathbf{w})}$.
   - Computed exact worst-case Gaussian critical thresholds $\tau_5(\mathbf{w}; N) = \inf_{\eta>0}[\frac{5}{2\eta}+\max_k(\mathbf{w}^\top\boldsymbol{\mu}_k + \frac{5\eta}{2}\mathbf{w}^\top\Sigma_{N,k}\mathbf{w})]$ and $90\%$-power shot counts $N_{5\sigma,90\%}^{\rm I}$ incorporating QS's own signal covariance $\Sigma_{N,{\rm QS}}$.
   - Extended the same heteroscedastic + common-systematic dual to **arbitrary energy-position chirps $\pi(\gamma_0, a)$** via a $J$-slice self-concordant IPM, and upgraded **Sweeps A–D** and **Section 7** (20,000-trial true Poisson+Multinomial+common-sys campaign MC and carrier-resolved $\sin(\phi)$ transfer test) to the revised witness.
3. **Calibration / common-systematic precision floor scan (`verify.py` Section `[4C]`):** Quantified the systematic reduction factor $s_{\rm com}$ needed to break $5\sigma$ on Los 2026 CsI ($s_{\rm com}\le 0.18$, i.e. $\gtrsim 5.5\times$ tighter calibration; $s_{\rm com}=0.15\implies N_{5\sigma}^{\rm I}=207$), Los + hard-$\gamma$ ($s_{\rm com}\le 0.30$, i.e. $\gtrsim 3.3\times$ tighter; $s_{\rm com}=0.25\implies N_{5\sigma}^{\rm I}=184$), and LWFA $1\text{ GeV}$ $a\le 60$ ($s_{\rm com}=1.0\to 0.5\to 0.25\implies N_{5\sigma}^{\rm I}=373\to 119\to 51$).

### Old vs. New Shot Counts & Narrowed/Withdrawn Claims (Reviewer Point 2)

| Facility & Explicit Cap | Old $\Delta_{\min}$ | Old $N_{5\sigma}$ | New $Z^\star(1)$ | New $Z^\star(2000)$ (I) | New $N_{5\sigma}^{\rm I}$ (50%) | New $N_{5\sigma,90\%}^{\rm I}$ | New $N_{5\sigma}^{\rm II}$ (all common) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Los 2026 Gemini CsI ($a\le 35$) | 1.948 | 7 | 0.524 | 0.934 | **$\infty$** | **$\infty$** | **$\infty$** |
| Los 2026 Gemini + hard-$\gamma$ ($a\le 35$) | 3.833 | 2 | 0.629 | 1.569 | **$\infty$** | **$\infty$** | **$\infty$** |
| Los 2026 Gemini + cal $10\%$ ($a\le 11$) | 10.562 | 1 | 8.667 | 304.87 | 1 | 2 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, cal $10\%$ $a\le 16.5$) | 26.479 | 1 | 40.713 | 1584.0 | 1 | 1 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 30$ [$2a_0$]) | — | — | 5.483 | 235.15 | 1 | 2 | 1 |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 60$ [$4a_0$]) | 2.760 | 4 | 0.913 | 6.482 | **373** | **$\infty$** ($>2000$) | **$\infty$** |
| LWFA $1\text{ GeV}$ ($a_0=15$, $a\le 300$) | — | — | 0.791 | 2.705 | **$\infty$** | **$\infty$** | **$\infty$** |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 30$ [$2a_0$]) | — | — | 8.680 | 254.34 | 1 | 1 | 1 |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 60$ [$4a_0$]) | 7.489 | 1 | 3.119 | 18.171 | **9** | **94** | **57** |
| LWFA $2\text{ GeV}$ ($a_0=15$, $a\le 300$) | — | — | 2.587 | 9.488 | **15** | **165** | **$\infty$** |
| SLAC E-320 $10\text{ GeV}$ ($a_0=6$, $a\le 15$) | — | — | 10.737 | 435.48 | 1 | 1 | 1 |
| SLAC E-320 $10\text{ GeV}$ ($a_0=6$, $a\le 30$) | 9.702 | 1 | 4.417 | 27.442 | **3** | **5** | **4** |
| DESY LUXE $16.5\text{ GeV}$ ($a_0=6$, $a\le 25$) | — | — | 8.511 | 269.10 | 1 | 1 | 1 |
| DESY LUXE $16.5\text{ GeV}$ ($a_0=6$, $a\le 100$) | 11.414 | 1 | 5.121 | 11.311 | **1** | **6** | **1** |

- **Additional narrowed claims from Sweeps B, C, and Arbitrary Chirp:**
  - **Sweep B (3D transverse size & misalignment at $2\text{ GeV}, a\le 60$):** Withdrew the claim that $R/w_0=1.5$ and $r_d/w_0=1.0$ reach $5\sigma$ in $1\text{–}2$ shots; under Revised Theorem 3, $R/w_0=0.6$ takes $N_{5\sigma}^{\rm I}=30$, $r_d/w_0=0.5$ takes $N_{5\sigma}^{\rm I}=23$, $R/w_0=1.0$ takes $N_{5\sigma}^{\rm I}=1738$, and $R/w_0=1.5$ ($Z^\star(2000)=4.11\sigma$) and $r_d/w_0=1.0$ ($4.02\sigma$) saturate below $5\sigma$.
  - **Sweep C (Gamma-spectrometer upper reach at $2\text{ GeV}, a\le 60$):** Revised from $\omega_{\max}/E_0\approx 0.55\text{–}0.65$ to **$\omega_{\max}/E_0 \gtrsim 0.70\text{–}0.85$**; under common systematics, truncating the spectrometer below $0.65 E_0$ caps $Z^\star(2000)\le 4.78\sigma$ ($N_{5\sigma}^{\rm I}=\infty$), whereas including the kinematically QC-forbidden straggling zone $[0.65,0.85]E_0$ raises $Z^\star(2000)$ to $18.17\sigma$ ($N_{5\sigma}^{\rm I}=9$).
  - **Arbitrary chirp $\pi(\gamma_0, a)$:** Withdrew the claim that uncalibrated LWFA $1\text{ GeV}$ ($\sigma_0=2\%$) and LWFA $2\text{ GeV}$ ($\sigma_0=5\%$) reach $5\sigma$ against arbitrary chirp; under exact heteroscedastic + common-$\gamma$-sys multi-slice IPM (fixed marginal $f_0$ and $T$, $R/w_0=0.3$), they saturate at $Z^\star(500)=1.06\sigma$ and $2.24\sigma$ ($N_{5\sigma}=\infty$). Only calibrated LWFA ($a\le 16.5$: $35.06\sigma$), SLAC E-320 ($a\le 30$: $6.13\sigma$), and DESY LUXE ($a\le 100$: $Z^\star(1)=4.54\sigma, Z^\star(10)=6.06\sigma$) exceed $5\sigma$ against arbitrary chirp.

---

## Reviewer Request 3 — Los et al. (2026) `1067x` Electron $\Delta\chi^2$ Suppression Claim

> **Reviewer request (verbatim):** *"3. Please either support or remove the statement that the two likelihood defects suppress the electron delta chi-squared of Los et al. by 1067 times, since verify.py obtains it from a synthetic spectrum with an assumed 8% noise term and multiplies the per-bin factor by a hard-coded 20, which does not show the effect on the published inference."*

### Actions Taken
1. **Complete withdrawal:** The **`1067x` suppression claim**, the synthetic Shot-2 spectrum with assumed $8\%$ neural-network noise, and the hard-coded factor of $20$ have been **completely removed** from both `SOLUTION.md` and `verify.py`.
2. **Exact, transparent replacement (`verify.py` Section `[6/7]`):**
   - Retained the exact, verifiable audit of Los et al.'s published primary artifacts:
     - Exact 10-shot log-evidences from `Model_evidences.csv` ($\sum\ln Z_{\rm CL}=52.632088$, $\sum\ln Z_{\rm QC}=55.472467$, $\sum\ln Z_{\rm QS}=55.500702 \implies B_{\rm QS/CL}=17.613$, $B_{\rm QC/CL}=17.122$, $B_{\rm QS/QC}=1.029$).
     - Exact 10-shot posterior $\sigma_{a_0}$ comparison verbatim from `arXiv:2407.12071` Supplementary captions (QC inflates $\sigma_{a_0}$ by $\ge 1.5\times$ on 4/10 shots: Shot 5 $3.1\times$, Shot 9 $3.0\times$, Shot 6 $1.8\times$, Shot 1 $1.6\times$, and agrees within $1\sigma$ on 6/10 shots).
     - Exact code/equation citations of the two implementation defects (`arXiv:2406.19420v1` Eq. (9) and `ELos385/RadiationReaction/code/Bayesian_inference/Bayesian_Inference_RR2021.py` L718 `(measured_signal_up + measured_signal_down)/2.0` and L749 `np.mean`), with analytic Taylor verification ($\frac{1}{2}[f(E+\sigma_E)+f(E-\sigma_E)] = f(E)+\frac{1}{2}f''(E)\sigma_E^2 \approx 100\%$ of signal vs true $|f'(E)|\sigma_E$).
   - Replaced the withdrawn synthetic calculation with an **explicitly labelled parametric per-bin variance-inflation table** $R_{\rm var}(\delta_{\rm NN}, \delta_{\rm disp}) = (1+\delta_{\rm NN}^2)/(\delta_{\rm disp}^2+\delta_{\rm NN}^2)$ over $\delta_{\rm NN}\in\{5\%,10\%,20\%,30\%\}$ and $\delta_{\rm disp}\in\{2\%,5\%,10\%\}$ (giving $10.9\times$ to $345.7\times$ per bin from Defect 1 alone, with Defect 2 separately dividing by the undocumented effective independent bin count $N_{\rm eff}$), while explicitly stating that quantifying the exact shift in the published MCMC Bayes factor $B_{\rm QS/QC}=1.029$ would require re-running Los et al.'s full 3-model MCMC with their 4D interpolation grids and neural-network covariance ensemble.
   - Connected directly to our Revised Theorem 3 result: even with a **defect-free** likelihood and minimax-optimal test, Los et al.'s Gemini CsI apparatus ($a\le 35$, $\omega_{\max}\approx 0.20 E_0$, current common systematics) is already physically capped at $Z^\star(2000)=0.934\sigma$ ($N_{5\sigma}=\infty$).

---

## Additional Accuracy Fixes Discovered During Revision
- Corrected the misstated title of Source #9 (`arXiv:2007.02841`, M. Tamburini) to its true title (*On-shot diagnostic of electron beam-laser pulse interaction based on stochastic quantum radiation reaction*) and corrected the author attribution of Source #16 (`arXiv:2607.12439`) from `A. Sikorski et al.` to `P. Sikorski and D. Seipt`.
- Added verified URLs, arXiv IDs, and DOIs for every directly opened source in `## Sources` (strictly excluding unopened secondary references), and documented prior issue `#11590` in `## Comparison with known results`.
- Verified `verify.py` exit status `0`, runtime `126.97s` (< 5 min), zero network calls, stdlib/`numpy`/`scipy` only, carrier-resolved $\sin(\phi)$ transfer check on the revised heteroscedastic witness (`+2.3418 +/- 0.3105 sigma` 300k carrier-MC QS vs `+1.9314 sigma` design; `+0.00295 sigma` RK2 worst-case QC bias), and 100% numerical consistency across `SOLUTION.md`, `CHANGES.md`, and `verify.py`.
