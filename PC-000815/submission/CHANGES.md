# Changes Made in Response to Reviewers' Requests (Issue #11610 — PC-000815)

Every numbered point from the review on [issue #11610](https://github.com/OpenRSI-Foundation/physics-commons/issues/11610) has been addressed in full in `SOLUTION.md` and `verify.py`.

---

## Request 1: Withdraw or rebuild harmonized bounds, remove `CALIPSO-T50-validated` label, reclassify Myers (2021) as a sensitivity test, and discuss Chao et al. (2024) `+0.06 ± 0.02`

**Reviewer request:**
> "Please withdraw or rebuild the harmonized bounds: they combine the AR6 value with a CMIP6 mean as two lines of evidence with an assumed correlation of 0 to 0.5, although AR6 (Section 7.4.2.4, p. 974) already rests its value on observational estimates and improved model-observation agreement, and your 10 CMIP6 models are not screened by phase partitioning (Tan et al. 2025 find the CMIP6 mean T50 agrees with observations by averaging too-liquid and too-icy models), so neither the narrower interval nor the label 'CALIPSO-T50-validated' is supported. Likewise, the global values up to +0.133 rest on an assumed 0.35 to 0.50 optical-depth share of Myers et al.'s net amount-plus-optical-depth feedback, so they are a sensitivity test rather than a bound. Chao et al.'s positive short-term value for the 30-40/70-90 bands (+0.06 +/- 0.02) should be discussed where your 30-90 bound uses a near-zero model value."

**How addressed:**
1. **Complete withdrawal of combined AR6 + CMIP6 harmonized bounds (`GLS` and `Gaussian Mixture`) and removal of `CALIPSO-T50-validated`:**
   - **Old:** Combined IPCC AR6 SW-converted ($-0.034 \pm 0.056$) with the unscreened CMIP6-10 mean ($-0.061 \pm 0.051$, mislabeled *"CALIPSO-$T_{50}$-validated"*) via GLS ($\rho \in \{0, 0.25, 0.50\}$) and Gaussian mixture to claim narrower harmonized bounds: $40^\circ\text{–}70^\circ$ $-0.049 \pm 0.042$ (GLS) / $-0.047 \pm 0.055$ (Mix), $30^\circ\text{–}90^\circ$ $-0.055 \pm 0.056$ (GLS) / $-0.053 \pm 0.069$ (Mix), Global Case C1 $-0.050 \pm 0.067$ (GLS) / $-0.048 \pm 0.079$ (Mix), and unified 90% envelope $[-0.177, +0.133]$ with $2.66\text{–}3.68\sigma$ exclusion claims.
   - **New:** All AR6+CMIP6 GLS/Mixture combinations, the unified $[-0.177, +0.133]$ envelope, the $2.66\text{–}3.68\sigma$ exclusion assertions, and the label `"CALIPSO-T50-validated"` have been **completely removed** from `SOLUTION.md` and `verify.py`. Both published assessments and unscreened model ensembles are now reported **separately** side by side on a common SW basis:
     - IPCC AR6 (2021) $40^\circ\text{–}70^\circ$ SW-converted ($\div 0.8910$): **$-0.034 \pm 0.056$** (90% CI $[-0.126, +0.059]$; explicitly noting AR6 Section 7.4.2.4, p. 974 already rests on observational estimates and improved CMIP6 model-observation agreement).
     - Sherwood et al. (2020) $40^\circ\text{–}70^\circ$ SW-converted: **$0.000 \pm 0.112$** (90% CI $[-0.185, +0.185]$).
     - Unscreened CMIP6-10 `amip-p4K`: $40^\circ\text{–}70^\circ$ **$-0.061 \pm 0.048$** (median $-0.046$, range $[-0.178, -0.007]$), $50^\circ\text{–}90^\circ$ **$-0.057 \pm 0.030$** (17/17 CMIP5+6 $<0$), $30^\circ\text{–}90^\circ$ **$-0.067 \pm 0.061$** (Net $-0.059 \pm 0.055$), Global **$-0.061 \pm 0.071$** (explicitly caveated via Tan et al., 2025: CMIP6 mean $T_{50} = -21.0^\circ\text{C}$ matches CALIPSO-GOCCP $-19.7^\circ\text{C}$ by averaging 18 models that overestimate supercooled liquid water and 17 models that underestimate it, and the 10 models are not screened by $T_{50}$).
     - Unscreened CMIP5-7 `amip4K`: $40^\circ\text{–}70^\circ$ $-0.095 \pm 0.057$, $50^\circ\text{–}90^\circ$ $-0.084 \pm 0.047$, $30^\circ\text{–}90^\circ$ $-0.107 \pm 0.064$, Global $-0.102 \pm 0.067$.
2. **Myers et al. (2021) calculation explicitly reclassified as a parametric sensitivity test (not a bound):**
   - **Old:** Presented Case C2 ($+0.032$ to $+0.060$, 90% CI up to $+0.133$) inside the "Harmonized Quantitative Bounds" table and merged it into a "Unified 90% structural envelope $[-0.177, +0.133]$".
   - **New:** Removed from the main comparison table and explicitly presented as a **parametric sensitivity test (not a bound)** resting on an assumed optical-depth share $f_\tau \in [0.35, 0.50]$ ($\sigma_f = 0.10$) applied to Myers et al.'s $+0.19 \pm 0.12$ (90% CI) $60^\circ\text{S–}60^\circ\text{N}$ marine low-cloud total (amount + $\tau$) feedback plus the excluded CMIP6-10 complement ($-0.0350 \pm 0.0151$), yielding $+0.032 \pm 0.036$ ($[-0.028, +0.091]$) at $f_\tau = 0.35$ and $+0.060 \pm 0.045$ ($[-0.014, +0.133]$) at $f_\tau = 0.50$.
3. **Explicit discussion of Chao et al. (2024)'s positive short-term value for $30^\circ\text{–}40^\circ / 70^\circ\text{–}90^\circ$ (`+0.06 ± 0.02`):**
   - **Old:** Constructed a $30^\circ\text{–}90^\circ$ bound by adding the near-zero CMIP6 $30^\circ\text{–}40^\circ / 70^\circ\text{–}90^\circ$ sum ($-0.006 \pm 0.018$ SW) without mentioning Chao et al. (2024)'s positive short-term $30^\circ\text{–}40^\circ / 70^\circ\text{–}90^\circ$ result.
   - **New:** Directly compares CMIP6-10's near-zero long-term $30^\circ\text{–}40^\circ / 70^\circ\text{–}90^\circ$ Net value ($-0.0050 \pm 0.0161$; SW $-0.0060 \pm 0.0176$) against Chao et al. (2024, Table 2) short-term observed Net unobscured `LO680` $\tau$: **$+0.06 \pm 0.02$** (2002–2022, 90% CI) and **$+0.09 \pm 0.05$** (2002–2014; 15/17 CMIP6 AMIP models biased low at 90% CI, 16/17 at 66% CI), alongside $40^\circ\text{–}70^\circ$ **$+0.05 \pm 0.04$** (2002–2022) / $+0.09 \pm 0.08$ (2002–2014; sum $+0.11$ / $+0.18$ across $30^\circ\text{–}90^\circ$ vs. CMIP6 long-term $-0.059$ Net). Discusses both the systematic short-term low bias of CMIP6 models and Chao et al. Section 3.8's finding that short-term interannual feedbacks are uncorrelated across models with long-term $4\times\text{CO}_2$ feedbacks.

---

## Request 2: Correct the statement that overlap ratio `0.366` (factor `1.37`) is an upper bound and update all-sky numbers and wording

**Reviewer request:**
> "Please correct the statement that the overlap ratio 0.366 (factor 1.37) is a conservative upper-magnitude bound, since verify.py shows it is the median of your parameter sweep, with a 90th percentile of 0.501 and a maximum of 0.632 (absorption lowering the ratio does not turn a median into an upper bound), and update the all-sky numbers and wording to match."

**How addressed:**
- **Old:** Called $\eta_{\text{ov}} = 0.366$ (multiplier $\times 1.37$) a *"conservative upper-magnitude bound"* (and asserted *"amplifies unobscured `LO680` SW $\tau$ by at most $\sim 1.37$"*) based on non-conservative Delta-Eddington absorption lowering $\eta_{\text{ov}}$ relative to $\omega_0 = 1$, and tabulated all-sky numbers using only $\times 1.37$.
- **New:** Removed the erroneous "conservative upper-magnitude bound" and "at most $\sim 1.37$" wording everywhere (including the `verify.py` assertion comment). Now reports the **full 162-configuration conservative sweep distribution** explicitly in `Result`, `Derivation`, `Verification`, and `verify.py`:
  - **Median:** $\eta_{\text{ov}} = \mathbf{0.366}$ (multiplier $\mathbf{\times 1.366}$, i.e., $\times 1.37$),
  - **10th–90th percentile:** $\eta_{\text{ov}} \in \mathbf{[0.262, 0.501]}$ ($\mathbf{\times 1.262\text{–}1.501}$),
  - **Full sweep min–max:** $\eta_{\text{ov}} \in \mathbf{[0.204, 0.632]}$ ($\mathbf{\times 1.204\text{–}1.632}$),
  - **Strict transparent-upper-cloud ceiling ($S = 1, \bar{U} = 0.45$):** $\eta_{\text{ov}} \le \mathbf{0.818}$ ($\mathbf{\times 1.818}$).
- Explicitly states that while Delta-Eddington cloud absorption ($\omega_0 < 1$) strictly reduces $\eta_{\text{ov}}$ at every fixed configuration ($\omega_0 = 1.000$: median $0.353$, 90th $0.498$, max $0.614$; $\omega_0 = 0.990$: median $0.269$, 90th $0.387$, max $0.478$; $\omega_0 = 0.980$: median $0.229$, 90th $0.341$, max $0.418$), this does **not** make the conservative median ($0.366$) an upper bound.
- **Updated all-sky illustrative numbers** now report **median ($\times 1.37$, sweep-spread propagated) | 90th percentile ($\times 1.50$) | sweep maximum ($\times 1.63$) | strict $S=1$ ceiling ($\times 1.82$)** side by side for every benchmark:
  - IPCC AR6 SW-converted ($40^\circ\text{–}70^\circ$, unobscured $-0.034 \pm 0.056$): **$-0.046 \pm 0.077$** (med) | **$-0.051 \pm 0.084$** (90th) | **$-0.055 \pm 0.092$** (max) | $-0.061$ ($S=1$ ceiling).
  - Unscreened CMIP6-10 ($40^\circ\text{–}70^\circ$, unobscured $-0.061 \pm 0.048$): **$-0.083 \pm 0.066$** (med) | **$-0.091 \pm 0.072$** (90th) | **$-0.099 \pm 0.079$** (max) | $-0.110$ ($S=1$).
  - Unscreened CMIP6-10 ($50^\circ\text{–}90^\circ$, unobscured $-0.057 \pm 0.030$): **$-0.078 \pm 0.041$** (med) | **$-0.086 \pm 0.045$** (90th) | **$-0.093 \pm 0.049$** (max) | $-0.104$ ($S=1$).
  - Unscreened CMIP6-10 ($30^\circ\text{–}90^\circ$, unobscured $-0.067 \pm 0.061$): **$-0.091 \pm 0.084$** (med) | **$-0.100 \pm 0.092$** (90th) | **$-0.109 \pm 0.100$** (max) | $-0.121$ ($S=1$).
  - Unscreened CMIP6-10 (Global, unobscured $-0.061 \pm 0.071$): **$-0.084 \pm 0.098$** (med) | **$-0.092 \pm 0.107$** (90th) | **$-0.100 \pm 0.116$** (max) | $-0.112$ ($S=1$).

---

## Request 3: Narrow claim to what is genuinely new; frame kernel/two-stream identities as supporting checks and Zhou et al. (2026) re-analysis as an inter-model regression diagnostic

**Reviewer request:**
> "Please narrow the claim to what is new: Zelinka et al. 2025 (ACP 25, 1477) already states that the obscuration-induced term is by definition solely an amount component, Zelinka et al. 2016 introduced the low/free-troposphere split to avoid ambiguities and low-cloud aliasing in the unsplit decomposition, and the shielding formula is standard two-stream layer adding, so present these as supporting checks, and if the re-analysis of Zhou et al. 2026 is the main result, present it as an inter-model regression diagnostic rather than a new observational constraint or a resolution of PC-815."

**How addressed:**
1. **Claim narrowed:** Changed `## Claim` from `improvement of the published record` to **`partial result`**, and removed all claims of "resolving PC-815" or establishing a new observational constraint.
2. **Established theory explicitly framed as Supporting Checks A, B, and C (no longer called "Theorems 1–3"):**
   - **Supporting Check A** prominently cites Zelinka et al. (2025, *ACP* 25, 1477, Section 2, p. 1480) upfront for establishing that the obscuration-induced term is by definition solely an amount component, presenting the machine-precision verification and finite-amplitude scaling $\gamma_{\text{LO}}$ ($|\Delta_{\text{obsc}}\lambda^{\text{LO}}_{\text{SW},\tau}| \le 0.0118$) as a supporting check.
   - **Supporting Check B** prominently cites Zelinka et al. (2016, Section 5) upfront for introducing the $680\text{ hPa}$ split to avoid unsplit ambiguities and low-cloud aliasing, presenting the 17-model aliasing quantification ($+0.0656 \pm 0.0896$; Zhou-8 $+0.0772 \pm 0.0725$, uncorrelated with $R_{\text{CI2W}}$ at $r = +0.128$) as a supporting check.
   - **Supporting Check C** explicitly describes the multilayer shielding formula as standard two-stream layer adding used as a supporting check to estimate static overlap magnitudes across its full distribution.
3. **Main result strengthened and explicitly framed as an inter-model regression & LOOCV diagnostic of Zhou et al. (2026):**
   - Directly incorporated Zhou et al. (2026)'s exact per-model $R_{\text{CI2W}}$ values from **Table S3** of their Supplementary Materials (`sciadv.aea0731_sm.pdf`, p. 15) alongside Zelinka et al. (2022)'s official JSONs.
   - Reproduces Zhou et al.'s baseline (`-0.1802 ± 0.1416`, $r = -0.9306$, $R^2 = 0.866$, LOOCV $r = +0.893$, $\text{RMSE} = 0.064$) and directly demonstrates against $R_{\text{CI2W}}$ that:
     - $R_{\text{CI2W}}$ tracks `HI680` SW $\tau$ ($r = -0.9595$, LOOCV $r = +0.939$; 68.1% tropical, 31.9% extratropical) and has zero negative correlation or LOOCV skill for unobscured `LO680` SW $\tau$ (global $r = +0.306$, LOOCV $-0.099$; $40^\circ\text{–}70^\circ$ $r = +0.198$, LOOCV $-0.360$; $50^\circ\text{–}90^\circ$ $r = +0.044$, LOOCV $-0.742$).
     - `ALL` LW $\tau$ correlates strongly and positively with $R_{\text{CI2W}}$ ($r = +0.8288$, $p = 0.011$, LOOCV $r = +0.715$, slope $+0.910 \pm 0.251$), cancelling **58.8%** of the `ALL` SW $\tau$ vs. $R_{\text{CI2W}}$ slope (and 56.5% in Zhou-8 / 50.3% in CMIP6-10 via LW–SW regression), causing `ALL` Net $\tau$ vs. $R_{\text{CI2W}}$ to lose statistical significance ($r = -0.6967$, $p = 0.0548$), lose LOOCV skill ($r = +0.333$, $p = 0.420$), and collapse to $r = -0.295$ ($p = 0.521$) upon excluding the single leverage model `GFDL-CM4`.
     - Propagating LW compensation moves Zhou et al.'s revised total net cloud feedback from $+0.30$ to $+0.417\text{–}+0.440\text{ W m}^{-2}\text{ K}^{-1}$ (consistent with IPCC AR6 $+0.42$), explicitly presented as a diagnostic sensitivity rather than a new observational constraint.

---

## Additional Integrity Fix

- **Removed unverified citation (Wall et al., 2025):** Inspection of `/workspace/work/PC-000815/papers/wall2025.pdf` showed it was a 919-byte HTTP 403 error page rather than the article PDF. In accordance with strict source-verification standards (cite only directly opened sources), Wall et al. (2025) and its numbers were removed from `SOLUTION.md` and `verify.py`. Every remaining source (19 references) was directly downloaded, opened, and verified.
