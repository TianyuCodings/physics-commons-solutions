# Changes Made in Response to Reviewers' Requests (Issue #11610 — PC-000815, Revision Round 2)

Every numbered request from the Revision Round 2 review (`<!-- pc-intake:revision-2 -->`, 2026-12-29) on [issue #11610](https://github.com/OpenRSI-Foundation/physics-commons/issues/11610) has been addressed in full across `SOLUTION.md`, `verify.py`, `README.md`, and the non-truncating Ready-to-Apply GitHub issue replacement blocks below. All Revision Round 1 fixes (withdrawal of combined AR6+CMIP6 bounds, removal of unscreened phase-validation claims and unverified citations, Chao et al. 2024 `+0.06 ± 0.02` discussion, reclassification of Myers et al. 2021 as a parametric sensitivity test, full Supporting Check C sweep distribution, and narrowing `## Claim` to `partial result`) remain fully intact.

---

## Request 1: Bring the whole submission (issue Title, `Which open part`, `Earlier submissions`, and pinned `PC-000815/README.md`) in line with the revised Result

**Reviewer request (verbatim):**
> "Please bring the whole submission in line with the revised Result: the issue fields 'Which open part does this address?' and 'Earlier submissions this builds on' still claim Theorems 1 to 3 and the harmonized bounds, and PC-000815/README.md in the pinned materials is still the earlier write-up (claiming to resolve the problem, with the AR6 plus CMIP6 bounds, the 'CALIPSO-T50-validated' label and the sigma-level exclusions), so update or remove these."

**How addressed:**
1. **Replaced stale `PC-000815/README.md`:** Wrote a completely clean, 100%-consistent [`README.md`](README.md) that replaces the stale Round-0 write-up pinned at `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6/PC-000815/README.md`. The revised `README.md` states `Claim: partial result`, points cleanly to `SOLUTION.md`, `CHANGES.md`, and `verify.py`, summarizes the revised diagnostic and Supporting Checks A–C, and contains zero references to Theorems 1–3, harmonized/combined AR6+CMIP6 bounds, resolving PC-000815, `CALIPSO-T50-validated`, Wall et al. (2025), or sigma-level exclusions.
2. **Audited and updated `SOLUTION.md` and `verify.py` end-to-end:** Added a clean revised `# Title` to `SOLUTION.md`, kept strictly the 7 required `##` sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`), removed every residual reference to combined/harmonized bounds, `CALIPSO-T50-validated`, Theorems 1–3, problem resolution, or sigma-level exclusions across `SOLUTION.md`, `README.md`, and `verify.py`, updated Tan et al. (2025)'s printed CMIP6 mean $T_{50}$ to `$-21^\circ\text{C}$`, and verified all 1,105 embedded Zelinka et al. (2022) archive values against the official GitHub JSONs (0 mismatches) and `python3 -I -W error verify.py` (exit code `0` in `0.52 s`).
3. **Provided complete, untruncated, form-cap-safe drop-in GitHub issue replacement blocks below** (strictly within the live GitHub form caps: Title `< 200`, `Which open part` `< 1,500`, `Earlier submissions` `< 2,500`, `Result` `< 3,500` chars; matching the corresponding sections in `SOLUTION.md` so no field is cut off mid-sentence):
   - **Issue Title** (replacing the stale Round-0 title),
   - **`### Which open part does this address?`** (removing Theorems 1–3 and harmonized bounds, aligning fully with the revised Result),
   - **`### Earlier submissions this builds on`** (confirming 0 other submissions besides #11610 via live GitHub API search and replacing the stale, truncated Round-0 comparison table), and
   - **`### Result`** (complete, untruncated revised Result incorporating Request 2 in full).

---

## Request 2: Credit Zhou et al. (2026)'s own mid- to high-level cloud attribution & all-level scope in `Result`, frame our high-vs-low regression as a quantification (with omitted LW compensation as the distinct added point), and note the non-like-for-like mid- to low-latitude ocean domain of `r = -0.96`

**Reviewer request (verbatim):**
> "Please state in the Result that Zhou et al. (2026) already report that the global SW optical-depth feedback is driven primarily by mid- to high-level clouds (Results, citing fig. S5) and describe their constraint as covering clouds at all levels, so present your high-cloud versus low-cloud regression as a quantification of their statement rather than a new diagnosis (with the omitted longwave compensation as the distinct added point), and note that their r = -0.96 is for mid- to low-latitude oceans and so is not a like-for-like match with your global value."

**How addressed:**
Directly re-verified Zhou et al. (2026, *Science Advances* 12(23), eaea0731, `PMC13240212`) verbatim:
- **Introduction:** *"This study aims to fill that gap by providing observational constraint on $\tau$ feedback for clouds at all levels globally."*
- **Results (citing fig. S5):** *"Further analysis shows that the global SW $\tau$ feedback is driven primarily by mid- to high-level clouds (fig. S5). In particular, the underestimation of $R_{\text{CI2W}}$ over mid- to low-latitude oceans—where $R_{\text{CI2W}}$ exhibits a strong negative correlation with the feedback from these cloud levels ($r = -0.96$, $P < 0.001$)—propagates to influence the global $\tau$ feedback estimate."*
- **Longwave omission:** Full-text verification confirms zero mentions of longwave optical-depth feedback or infrared emissivity compensation in Zhou et al. (2026).

Accordingly, we updated `## Result` (and consistently `# Title`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, `README.md`, and `verify.py`) to state all three points explicitly:
1. **Explicit credit to Zhou et al. (2026) upfront in `## Result`:** States immediately that Zhou et al. (2026) explicitly describe their constraint as covering clouds at all levels globally (Introduction) and already report in their Results (citing fig. S5) that the global SW optical-depth feedback is driven primarily by mid- to high-level clouds.
2. **High-cloud vs. low-cloud regression reframed as a quantification, with omitted LW compensation as the distinct added point:** Presents the `HI680` vs. `LO680` inter-model regression and LOOCV analysis on Zelinka et al. (2022)'s archive explicitly as a **quantification of Zhou et al.'s statement** (quantifying the 68.1% tropical / 31.9% extratropical `HI680` slope shares and demonstrating zero negative correlation or LOOCV skill for unobscured `LO680` SW $\tau$), and identifies the **omitted 50–59% compensating free-tropospheric (`HI680`) LW emissivity thickening** (collapsing `ALL` Net $\tau$ significance to $p = 0.055$, LOOCV skill to $r = +0.333$, and leave-`GFDL-CM4`-out $r$ to $-0.295$, and returning total net cloud feedback from $+0.30$ to $+0.417\text{--}+0.440\text{ W m}^{-2}\text{ K}^{-1}$) as the **distinct added point**.
3. **Explicit non-like-for-like domain caveat everywhere `r = -0.96` appears:** Removed the earlier phrase *"matching Zhou et al.'s note of $r = -0.96$ for $\text{CTP} < 680\text{ hPa}$"* and explicitly stated in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, `README.md`, and `verify.py` that Zhou et al.'s $r = -0.96$ ($P < 0.001$) is computed over **mid- to low-latitude oceans** and is therefore **not a like-for-like match** with our global all-surface `HI680` SW $\tau$ vs. global-mean $R_{\text{CI2W}}$ correlation ($r = -0.9595$, $p = 1.61\times 10^{-4}$; Table S3 provides only global-mean $R_{\text{CI2W}}$).

---

## Ready-to-Apply GitHub Issue & README Updates

> **Note on `PC-000815/README.md`:** Replace the stale pinned `PC-000815/README.md` directly with the new [`README.md`](README.md) in this submission directory. Each GitHub issue block below is complete, untruncated, and sized strictly under the live GitHub form caps.

### Replacement Issue Title (150 chars)

```text
[PC-815] Solution: Inter-model diagnostic of omitted longwave compensation and vertical attribution in global cloud optical-depth feedback constraints
```

### Replacement `### Which open part does this address?`

```markdown
### Which open part does this address?

PC-000815 (Ceppi et al., 2017; Gordon & Klein, 2014; Zelinka et al., 2016; IPCC AR6, 2021) leaves open (a) the true global/extratropical low-cloud ($\text{CTP} > 680\text{ hPa}$) SW $\tau$ feedback, and (b) how near-zero low-cloud assessments (AR6 $-0.03 \pm 0.05$ Net; Sherwood et al., 2020 $0.00 \pm 0.10$) relate to all-level global SW $\tau$ constraints such as Zhou et al. (2026, $-0.43 \pm 0.12\text{ W m}^{-2}\text{ K}^{-1}$), who cover all levels globally and already report mid- to high-level dominance (Results, fig. S5).

We address **part (b)** via an inter-model regression/LOOCV diagnostic on Zelinka et al. (2022)'s CMIP5/CMIP6 archive plus three supporting checks (Zelinka et al., 2016, 2025; two-stream adding): (1) **quantifying** Zhou et al.'s vertical attribution (global `HI680` SW $\tau$ vs. global $R_{\text{CI2W}}$: $r = -0.960$, 68.1% tropical—noting Zhou et al.'s $r = -0.96$ is for mid- to low-latitude oceans and not like-for-like—vs. zero skill for unobscured `LO680`, $r = +0.306$, LOOCV $-0.099$); and (2) as the **distinct added point**, showing omitted `HI680` LW emissivity thickening cancels **50–59%** of the SW $\tau$ shift, collapsing `ALL` Net $\tau$ significance ($p = 0.055$), LOOCV ($+0.333$), and no-`GFDL-CM4` $r$ ($-0.295$) and shifting implied net cloud feedback back to $+0.417\text{--}+0.440$. Part (a) remains open (Myers et al., 2021; Chao et al., 2024; Tan et al., 2025; Mülmenstädt et al., 2021).
```

### Replacement `### Earlier submissions this builds on`

```markdown
### Earlier submissions this builds on

None. Live GitHub search (`"[PC-815]"`) on `OpenRSI-Foundation/physics-commons` confirms **0 other submissions** besides #11610.

Common-basis comparison ($\text{W m}^{-2}\text{ K}^{-1}$; $1\sigma$ unless 90% CI):

| Study | Layer & Domain | Value | Relation & Caveats |
| :--- | :--- | :---: | :--- |
| **Terai (2016)** | `LO680`, $40\text{--}70^\circ$ | $+0.24$ loc. | $+0.071$ global (Sherwood 2020). |
| **Ceppi (2016b)** | All-CTP, $45\text{--}60^\circ\text{S}$ | $-0.91\pm 0.82$ | Adj. $-0.059$ ($40\text{--}70^\circ$); incl. `HI680`. |
| **Sherwood (2020)** | `LO680` Net, $40\text{--}70^\circ$ | $0.00\pm 0.10$ | SW ($\div 0.891$): $0.000\pm 0.112$. |
| **IPCC AR6 (2021)** | `LO680` Net, $40\text{--}70^\circ$ | $-0.03\pm 0.05$ | SW: $-0.034\pm 0.056$ (all-sky $-0.046$/$-0.051$/$-0.055$); kept separate. |
| **Myers (2021)** | `LO680`, $60^\circ\text{S--}60^\circ\text{N}$ ocn | $+0.19\pm 0.12$ (90%) | $f_\tau\in[0.35,0.50]$ + comp. ($-0.035$) $\to$ sensitivity test $+0.032\text{ to }+0.060$ (not bound). |
| **Chao (2024)** | `LO680` short-term | $40\text{--}70$: $+0.05\pm 0.04$; $30\text{--}40/70\text{--}90$: $+0.06\pm 0.02$ | Positive short-term vs. CMIP6 $-0.005$ in $30\text{--}40/70\text{--}90$. |
| **Mülmenstädt (2021)** | ECHAM-HAMMOZ | $\lambda_\ell: -0.059\to-0.171$ | Warm-rain sensitivity ($\Delta\lambda_\ell\in[-0.112,-0.018]$). |
| **Tan (2025)** | $T_{50}$ ($>60^\circ$, 61 GCMs) | GOCCP $-19.7^\circ\text{C}$; CMIP5 $-15.8^\circ\text{C}$; CMIP6 $-21^\circ\text{C}$ | CMIP6 averages 18 too-liquid & 17 too-icy GCMs; unscreened. |
| **CMIP5/6 (Zelinka 2022)** | `LO680` SW $\tau$ ($40\text{--}70$/$50\text{--}90$/Gl.) | CMIP5 $-0.095$/$-0.084$/$-0.102$; CMIP6 $-0.061$/$-0.057$/$-0.061$ | Unscreened (Zelinka 2020); 17/17 $<0$ in $50\text{--}90^\circ$. |
| **Zelinka (2016, 2025)** | Kernel method | $680\text{ hPa}$ split; obscuration = amount | Verified by Checks A & B ($\Delta_{\text{obsc}}\le 0.012$; alias $+0.066\pm 0.090$). |
| **Zhou (2026)** | All-level SW $\tau$ (8 GCMs; $r=-0.96$ mid- to low-lat oceans, fig. S5) | $-0.18\to-0.43\pm 0.12$; Net $+0.54\to+0.30$ | Already reports mid- to high-level dominance & all-level scope. We quantify global `HI680` ($r=-0.960$, not like-for-like w/ ocean $r=-0.96$) vs. `LO680` ($+0.306$, LOOCV $-0.099$), and add 50.3–58.8% LW cancellation (Net $\tau$ LOOCV $+0.333$, no-`GFDL-CM4` $-0.295$; net $+0.417\text{--}+0.440$). |
```

### Replacement `### Result`

```markdown
### Result

This submission presents an **inter-model regression and LOOCV diagnostic** of Zhou et al. (2026) on Zelinka et al. (2022)'s CMIP5/CMIP6 ISCCP kernel archive ($N=17$, including Zhou et al.'s 8 CMIP6 models), plus **three supporting checks** of established theory (Zelinka et al., 2016, 2025; two-stream adding) and a **separate common-basis comparison** of low-cloud ($\text{CTP}>680\text{ hPa}$, `LO680`) SW $\tau$ feedback estimates ($\text{W m}^{-2}\text{ K}^{-1}$). It does **not** claim a new observational constraint or a resolution of PC-000815.

Zhou et al. (2026) describe their constraint ($-0.43\pm 0.12$) as covering **clouds at all levels globally** (Introduction) and **already report (Results, citing fig. S5) that global SW $\tau$ feedback is driven primarily by mid- to high-level clouds** (Fig. 2: $\text{CTP}<680\text{ hPa}$). Our `HI680` vs. `LO680` regression is thus a **quantification of Zhou et al.'s statement**, while **omitted 50–59% compensating free-tropospheric (`HI680`) longwave (LW) emissivity thickening** is the **distinct added point**:

- **Quantifying Zhou et al.'s vertical attribution (non-like-for-like $r=-0.96$):** Reproducing global `ALL` SW $\tau$ vs. Table S3 global $R_{\text{CI2W}}$ ($r=-0.931$, LOOCV $+0.893$, $-0.428$ at $0.41$) shows global all-surface `HI680` SW $\tau$ tracks global $R_{\text{CI2W}}$ at $r=-0.9595$ ($p=1.61\times 10^{-4}$, slope $-1.864\pm 0.223$, LOOCV $+0.939$; 68.1% tropical $0\text{--}30^\circ$, 31.9% extratropical $30\text{--}90^\circ$). **Domain caveat:** Zhou et al.'s $r=-0.96$ ($P<0.001$, Results, fig. S5) is for **mid- to low-latitude oceans** and is **not like-for-like** with our global all-surface value. Global $R_{\text{CI2W}}$ has zero negative correlation or LOOCV skill for unobscured `LO680` SW $\tau$ globally ($r=+0.306$, $p=0.461$, LOOCV $-0.099$), in $40\text{--}70^\circ$ ($+0.198$, $-0.360$), $30\text{--}90^\circ$ ($+0.232$, $-0.253$), or $50\text{--}90^\circ$ ($+0.044$, $-0.742$).
- **Distinct added point — omitted LW compensation:** Propagating $-0.25$ SW $\tau$ into net cloud feedback ($+0.54\to+0.30$) omits LW $\tau$. Across the 8 models, `ALL` LW $\tau$ tracks $R_{\text{CI2W}}$ ($r=+0.829$, $p=0.011$, slope $+0.910\pm 0.251$, LOOCV $+0.715$; `HI680` LW $+0.854$), cancelling **58.8%** of the `ALL` SW $\tau$ slope (**50.3–56.5%** via LW–SW regression in Zhou-8/CMIP6-10). Thus `ALL` Net $\tau$ vs. $R_{\text{CI2W}}$ fails $p<0.05$ ($r=-0.697$, $p=0.055$), loses LOOCV skill ($+0.333$, $p=0.420$), and collapses without `GFDL-CM4` ($r=-0.295$, $p=0.521$). Restoring 50.3–58.8% LW cancellation returns implied net cloud feedback from $+0.30$ to **$+0.417\text{--}+0.440$** (matching AR6 $+0.42$; model sensitivity, not a new constraint).
- **Checks A–C & comparison:** Checks confirm (A) dynamic obscuration shifts `LO680` SW $\tau$ by $\le 0.0118$ (Zelinka et al., 2025), (B) unsplit aliasing adds $+0.066\pm 0.090$ uncorrelated with $R_{\text{CI2W}}$ ($r=+0.128$; Zelinka et al., 2016), and (C) two-stream overlap $\eta_{\text{ov}}$ has median $0.366$ ($\times 1.37$), 10th–90th $[0.262,0.501]$ ($\times 1.26\text{--}1.50$), max $0.632$ ($\times 1.63$), $S=1$ ceiling $0.818$ ($\times 1.82$). AR6 ($-0.034\pm 0.056$ SW) and unscreened CMIP6-10 ($-0.061$; Tan et al., 2025) stay separate alongside Chao et al. (2024)'s $+0.06\pm 0.02$ and Myers et al. (2021) sensitivity test. Full tables in `SOLUTION.md`, reproduced by `verify.py`.
```
