# Revision Summary for PC-004027 (Response to Reviewers on Issue `#11762`)

This revision addresses all three numbered reviewer requests on Physics Commons issue `#11762` across both the offline verification script ([verify.py](./verify.py)) and the written solution ([SOLUTION.md](./SOLUTION.md)). All revised numbers are reproduced offline by `cd /tmp && python3 /workspace/submission/PC-004027/verify.py` (exit `0`, runtime `~102 s`).

---

## Request 1: Non-Hardcoded Type II Detection Counts, Object-by-Object Flag Audit, Updated Limits, and Disclosure of Non-Table-4 Type IIn Flags

### What Changed in Code (`verify.py`)
- Replaced the previous `get_y_clean` helper (which filtered on `in_s21_table4`, hardcoding all Bruch+23 Type II detection counts to zero) with a uniform object-level function `get_y_vetted(idx_list, wname, M_lim, excluded_names)` that applies the same $\ge 5\sigma$ matched-filter scan identically to all 317 SNe (S21 and B23 alike), excluding only explicitly vetted objects.
- Added an automated forensic audit of all 8 non-Table-4 $5\sigma$ excursions across $W_{730}$ (5 inside $W_{365}$ at $M \le -14$), computing per-band median and weighted-mean baseline-subtracted SNRs ($dt \le -30\,\mathrm{d}$) and running a negative-flux mirror test ($\mathrm{SNR} \le -5.0$) on S21 vs B23.
- Evaluated and printed all three vetting tiers for `II_nonflash` and `II_flash` across $\tau_V \in \{0.0, 0.2, 0.4, 0.6\}\,\mathrm{mag}$ in both $W_{365}$ and $W_{90}$: `raw-incl` (all unvetted B23 flags counted), `base-sub` (excluding only `SN 2020ykb`, which falls below $5\sigma$ after baseline alignment), and `strict-0` (conditional on excluding unvetted B23 flags).
- Added an explicit Type IIn sensitivity block disclosing the impact of `SN 2019sae` and `SN 2020cxu`.

### Object-by-Object Audit & Before/After Numbers
- **Disclosed non-Table-4 Type IIn flags ($W_{365}, M \le -14$):**
  - `SN 2019sae` (S21, `SNR=5.29`, $M_r=-16.02, t=-16.99\,\mathrm{d}$): confirmed spurious artifact — Strotjohann et al. (2021, Appendix A Fig. 14) show no point source in the coadded difference image ("not real / likely spurious").
  - `SN 2020cxu` (S21, `SNR=5.55`, $M_r=-15.03, t=-40.38\,\mathrm{d}$): confirmed early rising SN light from a $t_0$ offset — its first ZTF alert (`JD 2458849.63`, $g=20.75$) occurred $26.0\,\mathrm{d}$ before nominal TNS $t_0 = 2458875.60$, connecting continuously from forced photometry without returning to baseline. Disclosed sensitivity: counting `SN 2020cxu` shifts flux-limited IIn $W_{365}$ from $46.9\%$ ($13/125$) to $50.4\%$ ($14/125$) at $\tau_V=0$, and $57.2\%$ to $61.3\%$ at $\tau_V=0.4$ (counting both shifts to $53.1\%$ / $64.5\%$).
  - Three out-of-window/fainter flags are also disclosed: `SN 2019njv` (S21 IIn, $M=-11.82$ at $-362.1\,\mathrm{d}$), `SN 2019yzx` (S21 Ia-CSM, $-657.3\,\mathrm{d}$), and `SN 2020ult` (B23 `II_nonflash`, $-725.5\,\mathrm{d}$).
- **Object-by-object Bruch+23 Type II audit ($W_{365}, M \le -14$):**
  - `SN 2020ykb` (`II_nonflash`, raw `g`-band `SNR=5.12`, $M=-16.55, t=-6.08\,\mathrm{d}$): drops below $5\sigma$ after per-band baseline alignment (`4.89` median-sub, `4.57` weighted-mean-sub) and sits immediately adjacent to explosion ($-8$ to $-4\,\mathrm{d}$).
  - `SN 2019ewb` (`II_nonflash`, raw `r`-band `SNR=7.60`, $M=-14.49, t=-349.0\,\mathrm{d}$): survives baseline alignment (`7.02` med-sub, `6.62` wm-sub) during Apr–May 2018 early-ZTF observations with elevated scatter ($\chi^2_\nu=2.21$), but cannot be proven an artifact without difference images.
  - `SN 2019mge` (`II_flash`, raw `r`-band `SNR=12.03`, $M=-16.91, t=-10.61\,\mathrm{d}$; peaks at $M_r=-17.40$ at $-21.6\,\mathrm{d}$ with a $4.1\sigma$ $g$-band excess): coherent multi-week brightening fading before explosion (not early SN light), surviving baseline alignment (`11.88` med-sub), located at a nuclear offset ($0.07\text{–}0.24''$, $W1-W2=0.224$); precursor vs nuclear/AGN flare cannot be separated offline.
  - Negative-flux mirror test in $W_{365}$ finds 4 negative $\mathrm{SNR} \le -5$ excursions in B23 (`SN 2020cvy, 2020rid, 2018cyh, 2019pkh`) vs 3 positive flags.

| Subtype & Window ($M_{\rm int} \le -14$) | Previous `#11762` (Hardcoded $k=0$) | Revised Candidate-Inclusive (`raw-incl`) | Revised Baseline-Aligned (`base-sub`) | Revised Strictly Vetted (`strict-0`, conditional) |
|---|---|---|---|---|
| `II_nonflash` $W_{365}$ ($\tau_V=0 \to 0.4$) | $<4.2\% \to <5.0\%$ | **$k=2$: $4.7\% \to 5.6\%$, UL95 $<11.8\% \to <13.9\%$** | **$k=1$: $2.6\% \to 3.1\%$, UL95 $<8.5\% \to <10.0\%$** | $k=0$: $<4.2\% \to <5.0\%$ (b $<7.4\% \to <10.7\%$) |
| `II_nonflash` $W_{90}$ ($\tau_V=0 \to 0.4$) | $<3.1\% \to <3.6\%$ | **$k=1$: $1.9\% \to 2.2\%$, UL95 $<6.1\% \to <7.1\%$** | $k=0$: $<3.1\% \to <3.6\%$ | $k=0$: $<3.1\% \to <3.6\%$ |
| `II_flash` $W_{365}$ ($\tau_V=0 \to 0.4$) | $<12.0\% \to <13.8\%$ | **$k=1$: $7.4\% \to 8.6\%$, UL95 $<23.2\% \to <26.7\%$** | **$k=1$: $7.4\% \to 8.6\%$, UL95 $<23.2\% \to <26.7\%$** | $k=0$: $<12.0\% \to <13.8\%$ (b $<17.9\% \to <23.0\%$) |
| `II_flash` $W_{90}$ ($\tau_V=0 \to 0.4$) | $<7.5\% \to <8.5\%$ | **$k=1$: $4.7\% \to 5.3\%$, UL95 $<14.7\% \to <16.5\%$** | **$k=1$: $4.7\% \to 5.3\%$, UL95 $<14.7\% \to <16.5\%$** | $k=0$: $<7.5\% \to <8.5\%$ |

---

## Request 2: Restated Type IIn Statistical Claims, Nested Tests, Split-Choice LEE, `SN 2020iq` Sensitivity, Nearby Gap, Explicit Duration Censoring, and Attribution to Strotjohann+21

### What Changed in Code (`verify.py`) and Prose (`SOLUTION.md`)
- **Properly nested LRTs only + 500-simulation parametric bootstrap with look-elsewhere correction:** Removed the invalid non-nested `H3 vs H0` ($\mathrm{df}=3$) likelihood-ratio test (comparing non-nested `H0` strictly by AIC/BIC) and implemented analytic log-likelihood gradients (verified $<10^{-5}$ against finite differences) to run all nested Gaussian LRTs against `H2_null` plus a 500-simulation parametric bootstrap under `H2_null` accounting for trying 3 split thresholds $\{-19.0, -19.2, -19.5\}$. Also changed the full 125-SN latent-$M_{\rm SN}$ validation to nested `H3 vs H2_null` (`2*dLL = 9.07`, `+0.5m` shift: `8.05`) and ran converged 6000-step ensemble MCMCs on both `H3(-19.2)` ($\max|z_{\rm diff}|=0.050$) and split-free `H2b` ($\max|z_{\rm diff}|=0.103$).
- **Leave-one-out `SN 2020iq` & coupling without the split:** Explicitly reported `H2 vs H2_null` without luminous suppression ($2\Delta\ln\mathcal{L}=2.47, \mathrm{df}=1, p=0.116$), leave-one-out sensitivity dropping `SN 2020iq` (sole precursor host among the 40 SNe with $M_{\rm SN} \le -19.2$: `H2` $p=0.358$, `H2b` $p=2.07\times 10^{-3}$, `H3` $p=9.04\times 10^{-4}$ with $0/39$ luminous detections), and within-normal-branch coupling ($M_{\rm SN}>-19.2, N=44, k=15$: $2\Delta\ln\mathcal{L}=10.95, p=9.35\times 10^{-4}$).
- **Attribution to Strotjohann+21:** Removed all "discovery" phrasing; framed Pillar A's bivariate Poisson model explicitly as a parametric quantification of the $M_{\rm prec}\text{–}M_{\rm SN}$ correlation already identified in Strotjohann et al. (2021, Secs. 4.3 & 5.2, partial Spearman $r_s=0.84, p=0.001$).
- **Honest assessment of the `#10300` nearby gap:** Withdrew the claim that the nearby gap is closed. Directly computed Poisson-binomial $P(k \le 1)$ on the 17 nearby ($\epsilon(-14)\ge 0.25$) SNe IIn: observed $11.1\%$ ($k=1/17$, 95% CI $[1.0, 39.2]\%$) vs volume-limited `H3` $24.8\%$ ($E[k]=2.67, P(k\le 1)=0.227$) and split-free `H2b` $23.2\%$ ($E[k]=2.49, P(k\le 1)=0.264$) — narrowed from tension under the flux-limited rate ($46.9\%, E[k]=5.04, P(k\le 1)=0.0195$) into compatibility within wide 1-event Poisson scatter, while leaving a factor-of-$2.1\text{–}2.2$ point-estimate gap unclosed.
- **Explicit right-censored duration analysis (all 84 clean BTS SNe IIn retained):** Retained all 32 right-censored SNe with lower limits $<60\,\mathrm{d}$ (including 9 of 16 precursor hosts), adding Kaplan–Meier survival curves ($37.4\,\mathrm{d}$ vs $97.8\,\mathrm{d}$), unstratified and $M_{\rm SN}$/$z$-stratified Log-Rank tests, Manski extremal bounds (`All->Fast`, `All->Slow`, `Adversarial`), and 500-draw KM-imputed bounds at both $M \le -15$ and $M \le -14$.

| Type IIn Quantity | Previous `#11762` | Revised Submission |
|---|---|---|
| Primary bivariate significance test | Non-nested `H3 vs H0` $2\Delta\ln\mathcal{L}=11.79$ ($\mathrm{df}=3, p=0.0081$) | **Nested `H3(-19.2) vs H2_null`**: $2\Delta\ln\mathcal{L}=9.62$ ($\mathrm{df}=2$, asymp $p=0.00816$, fixed $p_{\rm boot}=0.0279$, **3-split LEE $p_{\rm boot,LEE}=0.0379$**); split-free `H2b vs H2_null`: $2\Delta\ln\mathcal{L}=7.39$ ($p_{\rm asymp}=0.0249, p_{\rm boot}=0.0539$); `H2 vs H2_null` (no split): $2\Delta\ln\mathcal{L}=2.47, p=0.116$ |
| Volume-limited $W_{365}, M_r \le -14$ (BTS $z\le 0.025$) | `H3` only: $25.8\%\,[20.1, 31.0]\%$ (claimed `#10300` gap reconciled) | **`H3`: $24.8\%\,[19.3, 31.0]\%$**; **split-free `H2b`: $23.2\%\,[17.5, 28.7]\%$**; explicitly noted as **narrowing but not closing** the $11.1\%$ nearby point-estimate gap ($E[k]=2.49\text{–}2.90, P(k\le 1)=0.177\text{–}0.264$) |
| Duration split (84 BTS SNe IIn) | Dropped 32 censored SNe (`18` fast vs `34` slow; $M\le -15$: $45.4\%$ vs $<19.5\%$, $\ln B_{10}=+2.03$) | **All 84 retained**: KM medians $37.4\,\mathrm{d}$ vs $97.8\,\mathrm{d}$, stratified Log-Rank $p=1.44\text{–}1.91\times 10^{-4}$; $M\le -15$ Manski/KM bounds: `All->Fast` $+1.08$, `All->Slow` $+1.14$, KM-imputed $+0.78$ ($40.0\%$ vs $10.5\%$), `Adversarial` $-1.14$; $M\le -14$ KM-imputed $-0.46$ (no strong Bayesian split) |
| Pillar C IIn $M_{\rm int} \le -14$ rate vs `RSG+BH` | `H3` only: $1.40\%$ CCSNe ($f_{\rm trig}=4.82$ MW / $1.57$ R19) | **`H3`: $1.36\%$** ($f_{\rm trig}=4.69$ MW / $1.53$ R19); **split-free `H2b`: $1.26\%$** ($f_{\rm trig}=4.30$ MW / $1.41$ R19) |

---

## Request 3: Softening "Falsification" of de Wet et al. (2026), Verbatim Wave-Cap Provenance, Leung+21 H-Poor Outliers & Timings, and `N/40` Sensitivity Matrix

### What Changed in Code (`verify.py`) and Prose (`SOLUTION.md`)
- Replaced "falsification" of de Wet et al. (2026) with a **cap- and timing-conditioned quantitative energy–timing tension against published 1D H-poor wave-heating simulations**, explicitly acknowledging factor-of-several to order-of-magnitude uncertainties in 1D wave-transport prescriptions and 3D convective shell mergers (Wu & Fuller 2021 Sec. 4.3; 2022 Sec. 4.1).
- Documented verbatim the source of every wave-heating cap from the opened primary papers: Wu & Fuller (2021, ApJ 906, 3), Wu & Fuller (2022, ApJ 930, 119), and Leung, Wu & Fuller (2021, ApJ 923, 41, Table 1 & Figs. 5–6).
- Tabulated in both `verify.py` and `SOLUTION.md` all Leung, Wu & Fuller (2021) H-poor outlier models and their exact energy-release times ($t_{\rm exp}-t_{\rm dep}$), explicitly highlighting the **$38\,M_\odot, Z=0.02$** outlier inside de Wet+26's favored $30\text{–}40\,M_\odot$ range ($E_{\rm esc}=7.8\times 10^{46}\,\mathrm{erg}$ on Figs. 5–6, quoted as $\sim 10^{47}\,\mathrm{erg}$ in text, at **$t_{\rm dep}=2.7\,\mathrm{d}$**), the global H-poor maximum **$20\,M_\odot, Z=0.007$** ($1.8\times 10^{47}\,\mathrm{erg}$ at **$4.0\,\mathrm{d}$**, $M_{\rm CSM}=0.007\,M_\odot$), and the sole H-poor model beyond $36.5\,\mathrm{d}$ ($30\,M_\odot, Z=0.02$: $1.7\times 10^{45}\,\mathrm{erg}$ at $73\,\mathrm{d}$).
- Computed a full 6-regime $\times$ 4-efficiency ($\epsilon_{\rm rad} \in \{0.10, 0.30, 0.50, 1.00\}$) cap-sensitivity matrix showing exactly how the wave-heating count ($N/40$), the shock-ODE median trigger gap, and the `SN 2025kzr` energy ratio change across cap assumptions:

| Wave-Cap Regime | `N/40` Pass ($\epsilon_{\rm rad}=0.30 \to 1.00$) | `SN 2025kzr` $E_{\rm rad}/(0.3 E_{\rm cap})$ | Timing Offset ($55\,\mathrm{d}/t_{\rm dep}$) | M3 Median Trigger Gap |
|---|---:|---:|---:|---:|
| Previous `#11762` (single regime `R1`, called "falsification") | $0/40 \to 3/40$ | $66.7\times$ | $\ge 5\times$ | $17.3\times$ |
| **Revised `R1`** (timing-consistent bulk: H-rich $10^{47}$; H-poor Leung+21 Fig. 6 $\le 10^{46}$ at $>35\,\mathrm{d}$) | **$0/40 \to 3/40$** | **$66.7\times$** ($20.0\times$ at $\epsilon=1$) | Matches $>35\,\mathrm{d}$ | $17.3\times$ |
| **Revised `R2a`** (outlier caps, timing relaxed: H-rich $2.5\times 10^{47}$; H-poor $1.0\times 10^{47}$ [$38\,M_\odot$ text] / $7.8\times 10^{46}$ [Fig. 5–6]) | **$2/40 \to 6/40$** | **$6.7\times$ / $8.5\times$** ($2.0\text{–}2.6\times$ at $\epsilon=1$) | **$20.4\times$** ($2.7\,\mathrm{d}$ vs $55\,\mathrm{d}$) | $6.9\times$ |
| **Revised `R2b`** (global H-poor outlier max $1.8\times 10^{47}$ [$20\,M_\odot, Z=0.007$], timing relaxed) | **$3/40 \to 7/40$** | **$3.7\times$** ($1.1\times$ at $\epsilon=1$) | **$13.8\times$** ($4.0\,\mathrm{d}$ vs $55\,\mathrm{d}$) | — |
| **Revised `R3` / `R4`** (unrestricted H-rich shell mergers $7.2\times 10^{47}$ [Wu+21 $44\,M_\odot$] / $1.5\times 10^{48}$ [Leung+21 $45\,M_\odot$] applied universally) | **$7/40\text{–}13/40 \to 17/40\text{–}25/40$** | $0.93\times$ / $0.44\times$ | Ignores C-shell trapping & causality | — |
