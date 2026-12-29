# Revision Log for PC-005519 (Addressing Reviewers' Requests on Issue #11811)

This revision directly addresses all three reviewer requests from the 2026-12-29 review on issue `#11811`, updating both `submission/PC-005519/SOLUTION.md` and `submission/PC-005519/verify.py` (all numbers below reproduced cleanly by `verify.py`, exit code `0` in `66.98 s` under `python3 -W error` with zero warning suppressions).

---

## Reviewer Request 1 — Withdraw "$D \le 0.55$ Excluded at $\ge 96.4\%$ Confidence" & Report Calibrated Non-Detection Near $R = 10$ with Power

**Reviewer's point:**
> Please withdraw or restate the statement that valleys with D <= 0.55 are excluded at 96.4% confidence or more: your own output gives only 0.207 detection power at the 5% level, and only one family of alternatives (second component at log R = 2.0, valley near 1.6) was tested; in a rerun with your code, a second component at log R = 1.5 (valley near 1.2, D = 0.55) gave P(G2 > observed) of about 0.80, so report a non-detection near R = 10 with its power unless a calibrated test covering valleys near log R = 1 supports a bound.

**Actions taken:**
1. **Withdrew the uncalibrated exclusion claim everywhere** (`## Result`, `## Which open part`, `## Derivation`, `## Scope and Limitations`, `## Comparison with known results`) and removed the invalid `assert p_ex >= 0.95` check from `verify.py`.
2. **Explained both statistical flaws explicitly:**
   - Equating raw $P(G^2_{\mathrm{sim}} > G^2_{\mathrm{obs}} \mid H_1)$ with an exclusion confidence level is invalid when $G^2_{\mathrm{obs}} = 0.09$ is a downward fluctuation ($P(G^2_{\mathrm{sim}} > 0.09 \mid H_0) = 0.9051$, $CL_b = 0.101$, $\alpha = 0.05$ threshold $G^2_{0.95} = 5.89$).
   - Testing only a minor-shoulder alternative ($w = 0.032$) at $\mu_2 = 2.00$ ($x_{\min} = +1.58$) left valleys near $R = 10$ ($\log_{10} R = 1.0$) untested, and `#11811`'s mocks omitted flux measurement noise and spectral-index scatter.
3. **Reported a non-detection near $R = 10$ backed by a full 2D calibrated detection-power ($\alpha = 0.05$) and $CL_s$ grid** (`Table 1b` in `SOLUTION.md`, `[Pillar 1b]` in `verify.py`) incorporating per-source flux noise, 5–6% calibration uncertainty, $5\sigma$ catalog cuts, and empirical GHz spectral-index scatter ($\sigma_\alpha = 0.28$), plus an **unbinned shape-flexible bimodal log-spline profile** on the full $N = 1{,}746$ Tier-1 kernel:

| Metric / Alternative | Old (`#11811`) | New (Revised `verify.py` & `SOLUTION.md`) |
| :--- | :--- | :--- |
| Headline claim near $R = 10$ | "excludes any valley with $D \le 0.55$ near $\log_{10} R \approx 1.6$ at $\ge 96.4\%$ confidence" | **Withdrawn.** Reports **non-detection of bimodality near $R = 10$** with calibrated 5%-level detection power and $CL_s$ across $(x_{\min}, D)$. |
| Tier-1 Fam. A ($w=0.032$), $\mu_2=2.00, D=0.55$ ($x_{\min}=+1.58$) | $P(G^2>G^2_{\mathrm{obs}})=0.964$, 5%-power `0.207` (noiseless only; no $CL_s$) | Noiseless: $P(>G^2_{\mathrm{obs}})=0.965$, $\mathrm{Pwr}_{5\%}=0.211$. Noise+$\alpha$: $P(>G^2_{\mathrm{obs}})=0.946$, **$\mathrm{Pwr}_{5\%}=0.160$**, **$CL_s=0.532$** (not excluded). |
| Tier-1 Fam. A ($w=0.032$), $\mu_2=1.50, D=0.55$ ($x_{\min}=+1.23$) | *Not tested* | Reproduces reviewer rerun: noiseless $P(>G^2_{\mathrm{obs}})=0.795$, $\mathrm{Pwr}_{5\%}=0.054$; noise+$\alpha$: $P(>G^2_{\mathrm{obs}})=0.782$, **$\mathrm{Pwr}_{5\%}=0.053$**, **$CL_s=2.159$**. |
| Tier-1 Fam. B (classical $w_2=0.075, \mu_1=-0.35, \sigma_1=0.58$), valley $x_{\min}=+1.03\text{--}1.28$ | *Not tested* | Noise+$\alpha$: at $D=0.55$, $\mathrm{Pwr}_{5\%} = 0.268\text{--}0.514$ (modest power, not generally excluded); only deep valleys $D \le 0.25$ reach **$\mathrm{Pwr}_{5\%} = 0.943\text{--}0.976$** ($CL_s < 0.001$). |
| Combined All-Direct-GHz (+ Stripe 82, $N_{\mathrm{comp}}=2{,}191, N_{[0.5,3.5)}=315, G^2=0.00, p=1.000$) | *Not computed* | Fam. A ($\mu_2=1.50, D=0.55$): $\mathrm{Pwr}_{5\%}=0.227, CL_s=0.390$; Fam. A ($\mu_2 \ge 2.00, D \le 0.25$): $\mathrm{Pwr}_{5\%}=0.906\text{--}0.970, CL_s \le 0.002$; Fam. B ($x_{\min}=1.03\text{--}1.28$): $D \le 0.40$ reaches $\mathrm{Pwr}_{5\%}=0.906\text{--}0.973, CL_s < 0.001$ (while $D=0.55$ at $\mu_2=1.50$ has $\mathrm{Pwr}_{5\%}=0.563$). |
| Unbinned Tier-1 ($N=1{,}746$) shape-flexible bimodal spline profile | *Not computed* | Pooled unimodal fit: $\Delta\mathrm{BIC}_{\mathrm{skt}-M_2}=-8.87, M_2\ 2\Delta\ln\mathcal{L}=0.00, \mathrm{NP\ 2dObj}=0.00$. Forcing $D \le 0.55$ at $x_v = +1.10$ ($R=12.6$) costs only $2\Delta\ln\mathcal{L} = +2.65$ ($< 3.84$), independently confirming non-exclusion of moderate dips near $R=10$. |

---

## Reviewer Request 2 — Correct Headline Sample Size, Frequencies, and Sensitivities

**Reviewer's point:**
> Please correct the headline sample and depth: only the Kellermann, COSMOS and MIGHTEE data (with the White et al. subset) reach the quoted 2.3 to 6 microjansky depth at GHz frequencies, whereas Stripe 82 (13,188 objects) has a median rms of 65 microjansky, Bootes (2,586 objects) uses LoTSS 144 MHz data extrapolated to 5 GHz, and the total of 17,756 also counts the 84 PG quasars in which you find a strong gap.

**Actions taken:**
1. **Removed the misleading bundled headline ("17,756 ... anchored by 2.3–6 uJy")** across the entire manuscript and added an explicit **Tiered Dataset Inventory Table (`Table 0`)** in `SOLUTION.md` plus a verified `[Dataset Audit]` block with exact assertions in `verify.py`.
2. **Separated every observational tier and excluded the 84 PG quasars from all unimodal totals:**

| Category | Old (`#11811`) | New (Revised `SOLUTION.md` & `verify.py`) |
| :--- | :--- | :--- |
| Headline sample count | Bundled **17,756** across 7 datasets (incorrectly counting the 84 PG quasars alongside Stripe 82 and Boötes under a $2.3\text{--}6\,\mu\mathrm{Jy}$ GHz framing) | Explicitly tiered: **1,795** optically selected (+ **103** $K_s$-selected `White+25` subset = **1,898** rows) in Tier-1 deep $\mu\mathrm{Jy}$ GHz; **13,188** in Tier-2 moderate-depth GHz; **2,586** in Tier-3 144 MHz extrapolated (**17,672** non-PG survey rows total; **15,086** GHz-band). |
| Deep $\mu\mathrm{Jy}$ GHz tier ($\sigma \approx 2.3\text{--}6.2\,\mu\mathrm{Jy}$) | Conflated with full 17,756 | Strictly restricted to `Kellermann+16` 6 GHz ($N=178$, faint-target median $\sigma=6.15\,\mu\mathrm{Jy}$; $11.45\,\mu\mathrm{Jy}$ overall incl. 3% cal), `COSMOS` 3 GHz ($N=803$, $\sigma_{\mathrm{med}}=2.44\,\mu\mathrm{Jy}$), `MIGHTEE XMM-LSS` 1.31 GHz ($N=814$, $\sigma_{\mathrm{med}}=6.20\,\mu\mathrm{Jy}$), and `White+25` $K_s$-subset 1.3 GHz ($N=103$, $\sigma_{\mathrm{med}}=2.29\,\mu\mathrm{Jy}$, overlapping COSMOS/XMM footprints). |
| Stripe 82 1.4 GHz ($N=13{,}188$) | Grouped under microjansky headline | Explicitly labeled **Tier 2 (Moderate-depth GHz)** with median rms **$65.0\,\mu\mathrm{Jy\ beam}^{-1}$** (5.0% detected). |
| Boötes 144 MHz ($N=2{,}586$) | Grouped under GHz-anchored headline | Explicitly labeled **Tier 3 (144 MHz extrapolated to 5 GHz via $\alpha_r = -0.7$)**, $S_{\lim,144} = 208.1\,\mu\mathrm{Jy}$ ($\sigma \approx 41.6\,\mu\mathrm{Jy}$), separated from GHz results. |
| PG/BQS ($N=84$, strong gap) | Counted inside the 17,756 total | **Explicitly excluded** from the unimodal survey total and placed in **Separate Benchmarks** alongside `SDSS DR7Q Uni==1` ($N=5{,}653$). |
| Pooled complete-tail count bookkeeping | Wrote `$N_{\ge 0.5} = 201$` without noting 1 source above bin edge `3.50` | Explicitly reports $N_{\mathrm{comp}}=1{,}196$, $N_{[0.5,3.5)}=201$ plus 1 object at $\log_{10} R = 3.75$ ($N_{\ge 0.5}=202$, $N_{\ge 1.0}=86$). |

---

## Reviewer Request 3 — Withdraw Claims to Have Resolved the PG/BQS Gap and Overturned Kellermann et al. (2016)

**Reviewer's point:**
> Please withdraw the claims to have resolved the PG/BQS gap and overturned Kellermann et al. (2016): your selection-matched resampling gives a joint probability of 0.00000 (a non-rejection with five radio-loud objects, two of them inside the gap, does not explain it), and that paper states that the radio flux distribution it discusses is not bimodal, its two categories being a classification by emission origin.

**Actions taken:**
1. **Kellermann et al. (2016, `arXiv:1608.04586`) — Withdrew all "overturn" claims:**
   - Directly read the full LaTeX source of Kellermann et al. (2016) (`src_1608.04586/RLRQv5.3.tex`), verifying Sec. 2's explicit statement: *"This distribution is not bimodal, but neither is it featureless, so it still suggests two populations of QSOs---those in the radio-quiet bump and those in the radio-loud tail"*, and Abstract/Sec. 2/Sec. 5 showing that their two categories are a physical classification by dominant emission origin (host-galaxy star formation vs. AGN/SMBH).
   - Reframed our rest-frame $R_{5\,\mathrm{GHz}/4400\,\text{\AA}}$ analysis of the $N=178$ sample everywhere as **formally corroborating and quantifying** Kellermann et al.'s (2016) non-bimodal bump-plus-tail description ($\Delta\mathrm{BIC}_{M_1-M_2} = +49.1$ SED / $+48.0$ spec-$L_{5100}$ yet strictly unimodal: $M_2\ 2\Delta\ln\mathcal{L} = 0.02/0.00$, $p_{\mathrm{boot}} = 0.615$, `NP 2dObj = 0.20/0.00`, PAV $p = 0.7708$).
2. **Palomar–Green (PG/BQS) gap ($N = 84$) — Withdrew all "resolution" claims & added exact analytic multinomial test:**
   - Replaced all claims of "Quantitative Resolution of the 37-Year PG/BQS Paradox" with an honest statement that **while the PG/BQS $R \in [3, 180)$ gap is absent from complete low-$z$ SDSS/JVLA samples** (`K16` Fisher $p = 8.48 \times 10^{-6}$, uniform SDSS $M_i < -24.5$ Fisher $p = 2.42 \times 10^{-6}$) and intermediate-RL quasars are $+0.15\,$mag redder in $(g-i)_0$ ($p = 1.03 \times 10^{-4}$), **simple $B < 16.2$ + UVX ($u-g < 0.35$) selection matching does NOT resolve the PG/BQS gap**.
   - Added exact analytic multinomial computation and $B < 16.5, 17.0$ sensitivity checks in `verify.py` and `SOLUTION.md`:

| PG/BQS Diagnostic | Old (`#11811`) | New (Revised `SOLUTION.md` & `verify.py`) |
| :--- | :--- | :--- |
| Headline claim | "Quantitative Resolution of the 37-Year PG/BQS Paradox" | **Withdrawn.** Gap is falsified as a universal property of complete $0.2 \le z < 0.5$ samples, but **remains unresolved** by optical $B$/UVX selection matching. |
| `SDSS B<16.2 & u-g<0.35` ($N=16$, `5` RL, `2` in `[10, 180)`, `3` $\ge 180$) | Cited Fisher $p=0.332$ (RLF) and $p=0.074$ (gap) as rendering PG "statistically compatible" while glossing over `P(joint) = 0.00000` | Explicitly states that non-rejection with only `5` RLQs (`2` inside the gap) reflects low power, NOT resolution; computes **exact analytic multinomial $P_{\mathrm{joint}}(\mathrm{RL}\ge 12 \text{ and } N_{[10,180)}=0) = 7.50 \times 10^{-5}$** (10k MC `0.00010`; `#11811` seed `0.00000`; exact $P(\text{gap}=0 \mid \mathrm{RL}=12) = (3/5)^{12} = 2.18 \times 10^{-3}$). |
| Flux-limit sensitivity ($u-g < 0.35$) | *Not reported* | $B < 16.5$ ($N=33$, `5` RL, `2` mid, `3` hi): exact $P_{\mathrm{joint}} = 1.33 \times 10^{-7}$; $B < 17.0$ ($N=98$, `15` RL, `10` mid, `5` hi): exact $P_{\mathrm{joint}} = 1.21 \times 10^{-10}$. |
| Assertion in `verify.py` | Asserted `p_f_buvx_rlf > 0.25 and p_f_buvx_gap > 0.05` as resolution check | Replaced with `assert p_joint_exact < 1e-4 and mid_buvx == 2 and rl_buvx == 5` verifying non-resolution. |

---

## Additional Technical Fixes Caught During Audit

1. **Beaming formula consistency (`Derivation §7`):** Corrected the displayed `Core+Lobe` Doppler factor formula from $1 - f_{c,5} + \frac{1}{2}f_{c,5}(\delta_+^{p_r} + \delta_-^{p_r})$ to match `verify.py` identically: $B_{\mathrm{rad}} = [1 + f_{c,5}(\delta_+^{p_r} + \delta_-^{p_r})]/(1 + 2 f_{c,5})$ (unbeamed core fraction $2f_{c,5}/(1+2f_{c,5}) = 0.231$ at $f_{c,5} = 0.15$).
2. **Zero warning suppressions in `verify.py`:** Removed `warnings.filterwarnings("ignore", category=RuntimeWarning)`, guarded `np.log10` arguments cleanly against zero fluxes, and upgraded the importance-MC verification to $10^6$ draws (`max_err = 3.28e-03`), passing `python3 -W error verify.py` cleanly in `66.98 s`.
3. **Verified bibliography (`## Sources`):** Verified every cited paper directly from downloaded LaTeX sources or the arXiv API and separated full-source reads from metadata/catalog references.
