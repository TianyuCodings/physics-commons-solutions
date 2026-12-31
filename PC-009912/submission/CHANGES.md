# Revision Summary for PC-009912 (Issue #15211)

This revision responds directly to all three reviewer requests on GitHub Issue `#15211`. Every numerical claim, statistical interval, and diagnostic below is reproduced offline by [`verify.py`](./verify.py) (`OMP_NUM_THREADS=2 python3 -W error`, deterministic, exit code `0`).

---

## Reviewer Request #1

> *The speleothem southern limit (`+0.30°N`, 95% `−0.44°` to `+0.90°`) falls between Santiago (`3.0°S`) and Juxtlahuaca (`17.4°N`), where the fit has no cave, and the interval varies only the ages. Resampling the 13 sites using your printed anomalies gives roughly `5°S` to `11°N`, and the fit still crosses zero near `1.4°N` with all three northern caves removed. Please withdraw this interval and the HS1a-to-HS1b shift, or include site-selection and model-form uncertainty. Please also show that the Temedauí dune ages isolate HS1 drying, or stop calling the bracket that relies on them strict (the 2002 abstract gives ages from 32 to 8 ka and a study location of `0°35′N`).*

### What Changed
1. **Withdrew the age-only speleothem dipole interval and the HS1a$\to$HS1b speleothem shift** (`SOLUTION.md` `Result` §1, `Derivation` §2, `Verification` Table 1; `verify.py` Section 2):
   - Explicitly quantified the **$20.42^\circ$ ($2{,}271\text{ km}$) cave-free equatorial gap** between `Santiago Cave` ($-3.02^\circ\text{S}$) and `Juxtlahuaca Cave` ($+17.40^\circ\text{N}$).
   - Reproduced and reported the **leave-all-3-northern-caves-out** extrapolation check: fitting `tanh` to the 10 southern (all-wet) caves alone yields $\phi_0 = \mathbf{+1.45^\circ\text{N}}$ ($A = 1.14\text{‰}, w = 7.23^\circ$), confirming that $+0.30^\circ\text{N}$ is driven primarily by extrapolating the southern-cluster gradient rather than an equatorial constraint.
   - Replaced the withdrawn $1.34^\circ$-wide age-only CI ($[-0.44^\circ\text{S}, +0.90^\circ\text{N}]$) with full **site-level bootstrap** ($B = 1000$, 4-start: **$[-5.34^\circ\text{S}, +10.27^\circ\text{N}]$**, width $15.62^\circ$), **combined site+age bootstrap** (**$[-5.37^\circ\text{S}, +10.44^\circ\text{N}]$**, width $15.81^\circ$), **OLS linear site-bootstrap** ($[-3.44^\circ\text{S}, +13.45^\circ\text{N}]$), **exact $F$-profile 95% confidence sets** ($[-3.50^\circ\text{S}, +16.90^\circ\text{N}]$ for `tanh`, $[-3.60^\circ\text{S}, +16.70^\circ\text{N}]$ for 4-parameter asymmetric logistic), and a **7-family model-form comparison** (`tanh` $+0.30^\circ\text{N}$, asymmetric logistic $+0.46^\circ\text{N}$, OLS linear $+2.69^\circ\text{N}$, WLS linear $+4.70^\circ\text{N}$, Gaussian kernel $h=3^\circ\text{–}12^\circ$: $+6.75^\circ\text{N}\text{ to }+8.25^\circ\text{N}$, quadratic $+7.49^\circ\text{N}$, and a 2-level step function with identical $\mathrm{RSS} = 2.5960$ across every $\phi_0 \in (-3.02^\circ\text{S}, +17.40^\circ\text{N})$ that is statistically indistinguishable from `tanh`, $F = 1.01, p = 0.338$).
   - **Withdrew the HS1a$\to$HS1b speleothem zero-crossing shift** ($-0.13^\circ \to -0.82^\circ$): paired site-bootstrap on the $n=11$ caves present in both phases gives shift $-1.02^\circ$ ($+0.20^\circ \to -0.82^\circ$) with 95% CI **$[-18.97^\circ, +3.27^\circ]$** ($P(\text{shift}<0) = 0.825$), indistinguishable from zero.
2. **Stopped calling the Temedauí paleodune bracket "strict" and introduced a 3-tier chronological hierarchy** (`SOLUTION.md` `Result` §1, `Derivation` §3, `Verification` Table 1; `verify.py` Section 3):
   - Verified directly from the verbatim Carneiro Filho et al. (2002, *Quat. Res.* 58, 205–209, `10.1006/qres.2002.2345`) abstract that the Rio Negro paleodunes have **TL ages spanning $32{,}000\text{–}8{,}000\text{ yr BP}$** (stabilization after $8{,}000\text{ yr BP}$) and a study-region location of **$00^\circ 35'\text{N}, 63^\circ 14'\text{W}$ ($+0.58^\circ\text{N}$)** (contrasting with Grigolato et al. 2025 Table 2's Site 04 coordinate $-0.38^\circ\text{S}, -64.55^\circ\text{W}$). Because broad $32\text{–}8\text{ ka}$ TL ages do not isolate HS1 relative to the LGM, Temedauí is reclassified exclusively as a **non-strict late-glacial-inclusive sensitivity case (Tier 3)**.
   - Widened the binary 1D profile-likelihood grid from $[-8^\circ, +12^\circ]$ to $[-12^\circ, +22^\circ]$ so wide Tier 1 intervals are never clipped.

| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Pure speleothem dipole CI ($n=13$) | $+0.30^\circ\text{N}$, age-only 95% $[-0.44^\circ, +0.90^\circ]$ ($1.34^\circ$) | **Withdrawn**; site-boot $[-5.34^\circ, +10.27^\circ]$ ($15.62^\circ$); site+age $[-5.37^\circ, +10.44^\circ]$; $F$-profile $[-3.50^\circ, +16.90^\circ]$ ($20.40^\circ$); leave-north-out $+1.45^\circ\text{N}$ |
| Speleothem HS1a$\to$HS1b shift | Claimed southward shift $-0.13^\circ \to -0.82^\circ$ | **Withdrawn**; paired site-boot ($n=11$) shift $-1.02^\circ$, 95% CI $[-18.97^\circ, +3.27^\circ]$ |
| Continental hydroclimate bracket | "Strict" $[-3.02^\circ\text{S}, -0.38^\circ\text{S}]$ relying on Temedauí | **Tier 1** (continuous only, $n=17$): $[-3.02^\circ\text{S}, +17.40^\circ\text{N}]$ (non-plume $n=22$: $[-3.02^\circ\text{S}, +10.66^\circ\text{N}]$ / $[+0.33^\circ\text{N}, +10.66^\circ\text{N}]$)<br>**Tier 2** (+ OSL/$^{14}\mathrm{C}$ Boa Vista, $n=18$, no Temedauí): $[-3.02^\circ\text{S}, +2.51^\circ\text{N}]$ west / $[-4.07^\circ\text{S}, +2.51^\circ\text{N}]$ central-east (1D $-0.19^\circ\text{S}$, prof $[-3.70^\circ, +6.60^\circ]$)<br>**Tier 3** (non-strict late-glacial sensitivity w/ Temedauí): $[-3.02^\circ\text{S}, +0.58^\circ\text{N}]$ (2002 abstract) or $[-3.02^\circ\text{S}, -0.38^\circ\text{S}]$ (Grigolato Table 2) |
| 2D longitudinal dipole tilt | Significant on $n=24$ ($\mathrm{LRT}=4.11, p=0.043$) | **Not established**: Tier 1 $p \ge 0.949$; Tier 2 (no Temedauí) $p = 0.720$; even Tier 3d w/ Temedauí at $+0.58^\circ\text{N}$ drops to $\mathrm{LRT}=1.90, p = 0.168$ |

---

## Reviewer Request #2

> *The statement that more than half (`53–85%`) of northern Amazon canopy persisted rests on an assumed northern export weight of `0.15–0.30` and on the drought-adjusted `δ13C` row alone, while your own HS1b pollen interval allows up to `69.7%` conversion (only about `30%` persisting), so please either justify the weight from transport data and report a range covering both proxies and lower weights, or drop the persistence bound.*

### What Changed
1. **Dropped the unsupported $>50\%$ ($53\text{–}85\%$) northern Amazon canopy persistence bound** everywhere in `SOLUTION.md` and `verify.py`.
2. **Grounded the northern export weight $w_N$ directly in Amazon river sediment, organic carbon, and leaf-wax transport data** (`SOLUTION.md` `Result` §2, `Derivation` §4, `Sources`; `verify.py` Section 5b, embedding the full 53-row Häggi et al. 2016 Table 2 riverbed dataset from `PANGAEA.863917`, SHA-256 `fdf2a3d7d8628093...`):
   - All shield areas combined contribute only $\sim 7\%$ of Amazon suspended sediment (Filizola & Guyot 2009; Wittmann et al. 2011: $45/610\text{ Mt yr}^{-1} = 7.4\%$); marine endmember unmixing at $5^\circ\text{N}$ and $9^\circ\text{N}$ gives $72\text{–}77\%$ Andean vs. $23\text{–}28\%$ for *all* lowlands combined (Govin et al. 2014).
   - Rio Negro modern TSS flux is only $1.47\text{–}2.97\text{ Mt yr}^{-1}$ ($0.15\text{–}0.49\%$ of Amazon TSS; Marinho et al. 2020); even multiplying by Rio Negro's $3.55\times$ $n\text{-C}_{29\text{--}31}$ concentration enrichment relative to the Amazon estuary ($693.8 \pm 332.1$ vs. $195.4 \pm 122.3\text{ ng g}^{-1}$; Häggi et al. 2016 Table 2; echoed by $3.3\times$ TOC/lignin enrichment in Sun et al. 2017) gives only **$0.52\text{–}1.73\%$** ($5.82\%$ at an upper-bound $10\text{ Mt yr}^{-1}$). Two-endmember $\delta\mathrm{D}$ unmixing gives $38.6\%$ for *all* lowlands combined, and Häggi et al. (2016) explicitly state that riverbed variability precludes quantitative relative apportionment. Glacial ria incision (Sawakuchi et al. 2022; Grigolato et al. 2025) and HS1 northern drying act in opposing directions on $w_N$.
3. **Reported full parametric conversion curves across both proxies (`δ13C` pure, `δ13C` stress-adjusted, and marine `AP%`) and lower transport weights $w_N \in [0.05, 0.30]$** (`SOLUTION.md` `Verification` Table 2; `verify.py` Section 5c):
   - Basin-integrated conversion remains tightly bounded: peak HS1b $+7.03\%$ [$+5.42\%, +8.87\%$] pure $\delta^{13}\mathrm{C}$ ($+6.44\%$ [$+4.10\%, +8.58\%$] stress-adjusted) and $+7.16\%$ [$+0.88\%, +13.79\%$] marine $\mathrm{AP}\%$ (strictly ruling out *basin-wide* savanna replacement).
   - Implied local northern-sector conversion at peak HS1b spans **$21.7\%\text{–}100.0\%$** (pure $\delta^{13}\mathrm{C}$), **$15.6\%\text{–}100.0\%$** (stress-adjusted $\delta^{13}\mathrm{C}$), and **$4.7\%\text{–}100.0\%$** ($\mathrm{AP}\%$) over $w_N \in [0.05, 0.30]$; for $w_N \le 0.10$, all three proxies exceed $50\%$ and permit up to $100\%$ local conversion (and even under the previous $w_N \in [0.15, 0.30]$, HS1b $\mathrm{AP}\%$ reaches $71.5\%$, i.e., $\sim 28.5\%$ persistence).
   - Derived the stress-independent mass-balance floor **$w_{N,\min} = 7.03\%$ [$5.42\%, 8.87\%$]** required if the northern dried sector were the sole source of the HS1b $\delta^{13}\mathrm{C}$ anomaly ($f_{\mathrm{C4}}^{\mathrm{north}} \le 100\%$).

| Quantity (Peak HS1b, `GeoB16224-1`) | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Headline northern canopy persistence | Claimed "$>50\%$ ($53\text{–}85\%$) persisted" | **Withdrawn** (basin-wide bounds retained; northern local persistence unconstrained down to $0\%$ at $w_N \le 0.10$) |
| Export weight $w_N$ treatment | Fixed assumed $w_N \in [0.15, 0.30]$ | Grounded in transport data (`PANGAEA.863917`, Filizola & Guyot 2009, Wittmann 2011, Govin 2014, Marinho 2020); parametric table $w_N \in \{0.05, 0.08, 0.10, 0.15, 0.20, 0.25, 0.30\}$ + broad prior $[0.05, 0.30]$ |
| Local N.Am conversion ($\delta^{13}\mathrm{C}$ pure / adj / $\mathrm{AP}\%$) | Headline quoted stress-adj $\delta^{13}\mathrm{C}$ only: $27.4\%$ [$14.5\%, 47.1\%$] | Broad $w_N \in [0.05, 0.30]$: **$40.1\%$ [$21.7, 100.0$]** / **$36.5\%$ [$15.6, 100.0$]** / **$40.8\%$ [$4.7, 100.0$]**<br>(At old $w_N \in [0.15, 0.30]$: $31.4\%$ [$20.9, 50.0$] / $27.4\%$ [$14.4, 47.3$] / $32.1\%$ [$3.8, 71.5$]) |
| Mass-balance export floor $w_{N,\min}$ | Not computed | **$7.03\%$ [$5.42\%, 8.87\%$]** (stress-independent at $f_{\mathrm{C4}}^{\mathrm{north}} = 100\%$) |

---

## Reviewer Request #3

> *Please state that Häggi et al. 2017 already concluded from the same core's `δ13C` record that savanna or more open vegetation intruded into the northern rainforest during Heinrich stadials, say what your result adds to that and to Akabane et al. 2024, and reconcile your wording of a shift toward seasonal forest with your own seasonal-forest change of `−0.26` percentage points (`p = 0.81`).*

### What Changed
1. **Explicit prior attribution to Häggi et al. (2017)** (`SOLUTION.md` `Result` §2, `Which open part`, `Comparison with known results`):
   - Explicitly quoted and credited Häggi et al. (2017, *EPSL* 479, 50–59; `PANGAEA.881516`) for already concluding from `GeoB16224-1`'s plant-wax $\delta^{13}\mathrm{C}$ record that *"the Amazon rainforest was affected by intrusions of savannah or more open vegetation types in its northern sector during Heinrich Stadials, while it was resilient to glacial drying."*
2. **Explicit statement of what our work adds beyond Häggi et al. (2017) and Akabane et al. (2024)** (`SOLUTION.md` `Which open part`, `Comparison with known results`):
   - *Beyond Häggi et al. (2017):* (i) formal HS1a ($+0.022\text{‰}, p = 0.7991$) vs. HS1b ($+0.913\text{‰}, p < 10^{-5}$) sub-stadial statistical separation; (ii) quantitative two-endmember mass-balance bounds with C3 drought-stress sensitivity ($+6.44\text{–}7.03\%$ basin C4 in HS1b); and (iii) direct integration with Häggi et al.'s (2016) riverbed $n$-alkane transport data (`PANGAEA.863917`) yielding the parametric $\Delta f^{\mathrm{north}}(w_N)$ sensitivity table and stress-independent floor $w_{N,\min} = 7.03\%$ [$5.42\%, 8.87\%$].
   - *Beyond Akabane et al. (2024):* (i) quantitative HS1a/HS1b cross-calibration of marine $\mathrm{AP}\%$ against $\delta^{13}\mathrm{C}$ (showing HS1b concordance at $+7.16\%$ open vs. $+6.44\text{–}7.03\%$ C4); (ii) exact deconvolution of their SVI ratio rise showing denominator contraction from $-15.27\text{ pp}$ montane retreat; and (iii) integrated hydroclimate + continental pollen spatial identifiability auditing (including Paraíso Cave).
3. **Withdrew "shift toward seasonal forest" wording and reconciled $-0.26\text{ pp}$ ($p = 0.81$) with SVI** (`SOLUTION.md` `Result` §2, `Derivation` §4, `Verification`; `verify.py` Section 5a):
   - Removed all wording claiming an absolute shift toward seasonal forest.
   - Verified and reported explicitly that in `GeoB16224-1` (`PANGAEA.968664`), absolute `seasonal_forest` pollen is flat ($6.21\% \to 5.96\%$, **$-0.26\text{ pp}$, Welch $p = 0.8113$**; HS1a $-0.80\text{ pp}, p = 0.4503$; HS1b $+0.05\text{ pp}, p = 0.9718$), and `seasonal_forest + savannah` changes by only $+0.87\text{ pp}$ ($p = 0.5573$).
   - Demonstrated quantitatively that Akabane et al.'s (2024, Fig. 2n) rising **Seasonal Vegetation Index** ($\mathrm{SVI} = (\text{seasonal\_forest} + \text{savannah}) / \text{defined\_5grp}$: $21.76\% \to 29.27\%, \mathbf{+7.51\text{ pp}, p = 0.0361}$; HS1b $30.83\%, p = 0.0451$) is driven by **denominator contraction** ($52.89\% \to 42.53\%, \mathbf{-10.36\text{ pp}, p = 0.0001}$; HS1b $40.83\%, p < 10^{-4}$) caused by the **$-15.27\text{ pp}$ ($p < 10^{-4}$) collapse of cold-affinity montane forest** (`Podocarpus`, `Hedyosmum`), alongside rising lowland `rainforest` ($+3.39\text{ pp}, p = 0.0008$), `Asteraceae` ($+1.80\text{ pp}, p = 0.0356$), and wide/unclassified taxa ($+7.36\text{ pp}, p = 0.0010$).

| `GeoB16224-1` Pollen Metric (`PANGAEA.968664`) | LGM ($n=16$) | HS1 ($n=11$) | $\Delta_{\mathrm{HS1}-\mathrm{LGM}}$ | Welch $p$ | HS1b ($n=7$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `seasonal_forest` (abs %) | $6.21\%$ | $5.96\%$ | **$-0.26\text{ pp}$** | **$0.8113$** | $6.27\%$ ($+0.05\text{ pp}, p=0.9718$) |
| `savannah` (abs %) | $5.17\%$ | $6.30\%$ | $+1.13\text{ pp}$ | $0.3162$ | $6.24\%$ ($+1.06\text{ pp}, p=0.4370$) |
| `seasonal_forest + savannah` (abs %) | $11.39\%$ | $12.26\%$ | $+0.87\text{ pp}$ | $0.5573$ | $12.50\%$ ($p=0.5308$) |
| `montane` cold-affinity (abs %) | $27.85\%$ | $12.59\%$ | **$-15.27\text{ pp}$** | **$<10^{-4}$** | $11.51\%$ ($-16.35\text{ pp}, p=0.0001$) |
| `rainforest` lowland warm (abs %) | $8.84\%$ | $12.23\%$ | $+3.39\text{ pp}$ | $0.0008$ | $11.91\%$ ($+3.07\text{ pp}, p=0.0040$) |
| `defined_5grp` denominator (abs %) | $52.89\%$ | $42.53\%$ | **$-10.36\text{ pp}$** | **$0.0001$** | $40.83\%$ ($p<10^{-4}$) |
| `unclassified/wide` residual (abs %) | $29.64\%$ | $37.00\%$ | $+7.36\text{ pp}$ | $0.0010$ | $37.97\%$ ($p=0.0016$) |
| **SVI** $= (\text{SF}+\text{Sav}) / \text{defined\_5grp}$ | $21.76\%$ | $29.27\%$ | **$+7.51\text{ pp}$** | **$0.0361$** | $30.83\%$ ($p=0.0451$) |

---

## Referee Audit Precision Fixes
1. **`SOLUTION.md` `Which open part`:** Updated the unresolved local northern-sector canopy persistence range from `0–85%` to `0–84% (δ13C) or 0–95% (AP%)`, matching the exact broad-prior (`w_N ∈ [0.05, 0.30]`) Table 2 bounds across both proxies (`15.6–100.0%` and `4.7–100.0%` conversion).
2. **`SOLUTION.md` `Derivation` §3:** Clarified `18-block spatial-block bootstraps (B = 2000)` to `spatial-block bootstraps (up to 18 spatial blocks depending on tier, B = 2000)`, matching exact per-tier block counts (`14–18` blocks across Tiers 1–3).
