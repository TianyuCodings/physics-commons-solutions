# Changes Made in Response to Review Round 2 on Issue #11418 (PC-000155)

Every point raised in Review Round 2 on Issue `#11418` (`2026-12-29T15:25:22Z`, `<!-- pc-intake:revision-2 -->`) has been audited directly against the live GitHub issue (`#11418`) and the pinned repository tree at commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` (`TianyuCodings/physics-commons-solutions/tree/0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6/PC-000155`), and addressed in full.

---

## Verbatim Round 2 Reviewer Requests

> Thank you for your submission. Please address the following points, then comment with `/recheck`:
>
> 1. PC-000155/README.md at the pinned commit is still the earlier write-up, whose Result section claims the global-fit recalibrations (for example Z_CLs of 3.27 and 3.54 sigma) and the 18 to 37 year JUNO-only projection and quotes p_IO = 0.0083-0.0121; please replace it with the revised text, or remove it or mark it clearly as superseded by submission/SOLUTION.md.
> 2. Please update the issue title, which still gives p_IO = 0.0083-0.0121, to match the revised result, for example with the title suggested in your CHANGES.md (Gaussian p_IO = 0.0083-0.0125 and toy p_IO = 0.0106-0.0166).

---

## Point-by-Point Response

### Request 1: Replacement of Stale `PC-000155/README.md` at Pinned Commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`

- **Audit finding:** Fetching the live pinned `PC-000155/README.md` (178 lines, 44,035 bytes at SHA `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`) confirmed that the top-level `README.md` was never updated during Round 1 and still contained the entire unrevised Round-0 write-up.
- **Deliverable created:** A complete replacement `README.md` has been written in this submission package (`README.md`, to be copied over top-level `PC-000155/README.md` in `TianyuCodings/physics-commons-solutions`). It:
  - Opens with an explicit **Revision Notice** declaring that it replaces and supersedes the pre-revision Round-0 write-up formerly at `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` and points directly to `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md`.
  - Quotes the exact revised headline results (`Gaussian p_IO = 0.0083–0.0125` and `156-bin multimodal toy p_IO = 0.0106–0.0166`), explicitly credits Parke & Zukanovich Funchal (Phys. Rev. D **111**, 013008 (2025), Eqs. 8–9) and Machado & Pinheiro (`arXiv:2611.13629`, Table 3), and removes 100% of the retracted claims.

#### Complete Line-by-Line Audit of Stale Text Removed from Pinned `PC-000155/README.md` (`0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`)

| Pinned `README.md` Lines | Stale / Retracted Round-0 Claim (Removed) | Replacement in Revised `README.md` & `SOLUTION.md` |
| :--- | :--- | :--- |
| Line 5 (`## Result` intro) | Omitted Parke & Zukanovich Funchal (PRD **111**, 013008, Eqs. 8–9) and framed work as calibrating all three Dec 2026 global fits. | Explicitly credits Parke & Zukanovich Funchal (PRD **111**, 013008, Eqs. 8–9) for inserting JUNO's $1.8\times 10^{-5}\,\mathrm{eV}^2$ offset into the disappearance sum rule, and scopes the contribution to NuFIT 7.0's disappearance $p$-values and real-detector 156-bin JUNO analysis. |
| Line 10 (`## Result` item 1) | Cited `Sec. 4.2 & App. D, Fig. 10`; quoted rounded empirical $\delta_{\varphi,\mathrm{eff}} = 19.40\times 10^{-6}\,\mathrm{eV}^2$ ($T_0 = 4.04\,[2.76, 6.87]$); quoted stale Gaussian ranges **`p_IO = 0.0116 [0.0083, 0.0121]`** (`2.51–2.64σ`) and **`0.0121 [0.0096, 0.0121]`** (`2.51–2.59σ`); omitted 156-bin toy headline and Machado & Pinheiro (`2611.13629`, Table 3). | Cites verified `Sec. 5.2, App. D, Fig. 11`; evaluates continuous $R \in [0.25, 0.47]$ giving exact AM–GM Gaussian maximum **$0.0125$** ($2.50\sigma$ two-sided): `0.0116 [0.0083, 0.0125]` (Asimov), `0.0117 [0.0085, 0.0125]` (Parke & ZF Eq. 8), `0.0120 [0.0092, 0.0125]` (empirical `18.27e-6`); promotes primary 156-bin multimodal toy MC **`p_IO^MC = 0.0144 [0.0106, 0.0166]`** (`2.39–2.55σ` two-sided, `Z_CLs^MC = 1.70 [1.60, 1.86]σ`) with 4-stage paired excess decomposition; explicitly credits Machado & Pinheiro (`p_IO = 0.013`). |
| Lines 11, 84 (Theorem 3) | Used rounded empirical $\delta_{\varphi,\mathrm{eff}} = 19.40\times 10^{-6}\,\mathrm{eV}^2$ (`Z_CLs = 1.67–1.71σ` / `2.62–2.70σ`). | Uses exact `reference_fit.json` $\delta_{\varphi,\mathrm{eff}} = 18.27\times 10^{-6}\,\mathrm{eV}^2$ (`Z_CLs = 1.65–1.69σ` / `2.61–2.69σ`). |
| Lines 13–21 (`## Result` item 2) | **Retracted global-fit recalibrations** using hand-entered $T_0$ values: NuFIT 7.0 `ATM-tables` (`T0 = 11.5 [9.5, 13.5]`, `Z_CLs = 3.52σ` Gauss / **`3.27σ`** MC), Bari 2026 (`3.64σ` Gauss / **`3.54σ`** MC), Valencia 2026 (`3.48σ` Gauss), Clean global `9.6` (`2.88σ` Gauss / **`2.75σ`** MC), NuFIT `ATM-IC23` (`2.08σ` Gauss / **`1.89σ`** MC). | **Completely removed.** Theorem 2 universal over-fluctuation bounds are applied strictly to directly grounded disappearance sets with zero hand-entered $T_0$ (`JUNO+DYB+LBL` $4.86$, `R+Accel-DIS` $5.02$, 8-experiment disappearance ANOVA $8.82$). |
| Line 25 (`## Result` item 3) | Used rounded empirical intercepts `24.20e-6` / `26.20e-6`. | Uses exact `reference_fit.json` values `24.30e-6` (JUNO-only) and `26.59e-6` (JUNO+DYB). |
| Line 27 (`## Result` item 3) | **Retracted 18–37 year JUNO-only projection:** 6-yr $\Delta\chi^2_{\mathrm{int}} = 2.06\text{–}3.06$, standalone $3\sigma$ requiring **`6,611–13,608 d (18.1–37.3 yr)`**, crossover $t_* = 5,696\text{–}11,026\,\mathrm{d}$ (**`15.6–30.2 yr`**) extrapolating fixed-fraction 207-day $C_{\mathrm{sys}}$. | **Completely removed.** Retains only 207.2-day real-detector deconvolution, 5-stage Asimov decomposition, spectral separation, and 207.2-day $C_{\mathrm{sys}}$ eigenmodes. |
| Lines 30–31 (`## Result` item 4) | Old 100k–200k-toy numbers (`72×–900×`, `4.1–9.0%` WO vs `0.01–0.10%` true; `JUNO+DYB+LBL` `p_IO = 0.0177`, `CL_s = 0.0388 → 1.76σ`, Type-I/II `16.5%/15.7%`; `Jin et al.` `18.4–19.3%` vs `3.5–3.6%`). | Updated 200k-toy/ordering exact-`config.yaml`-pull results (`40×–350×`, `2.1–10.9%` WO vs `0.02–0.05%` true; `JUNO+DYB+LBL` `p_IO = 0.01784`, `CL_s = 0.03535 → 1.81σ`, Type-I/II `14.7%/13.9%`; `Jin et al.` `18.1–20.1%` vs `3.2–4.2%`). |
| Lines 34, 36 (`## Result` item 5) | **Retracted global-fit bias thresholds:** global `R+LBL+ATM` `-4.43` units/+1%, critical $\vert\varepsilon_\mu\vert = 0.97\%$ (NuFIT ATM-tables), `1.22%` (Bari), `1.43%` / `2.17%` (clean global `9.6`), old `-3.40` and `1.43–1.59%`. | **Global-fit thresholds completely removed.** Reports exact Theorem 1 slope `-3.47` units/+1% (vs direct real-data `-3.42` pure $E_\nu$ / `-2.34` prompt $E_p$) and grounded disappearance zero-crossings (`1.35%` `JUNO+DYB+LBL`, `1.73–1.80%` `R+Accel-DIS`, `2.09%` 8-experiment ANOVA). |
| Lines 46–48 (`## Which open part`) | Claimed global-fit recalibrations (`NuFIT 7.0, Bari, Valencia, clean subsets`) and `live-day trajectory (t_* and standalone 3σ timescale)`. | Replaced with revised scope matching `submission/SOLUTION.md`. |
| Lines 112–133 (`## Verification`) | Listed old runtime (`87.7 s`), retracted `18.1–37.3 yr` / `15.6–30.2 yr` trajectory (line 119), stale `0.0083–0.0121` (line 122), retracted global bias thresholds (`0.97%`, `1.22%`, `1.43%`, `2.17%`, line 126), and retracted global MC recalibrations (`3.27σ`, `3.54σ`, `2.75σ`, `1.89σ`, line 133). | Replaced with pointer to authoritative `submission/SOLUTION.md` and `python3 -I -W error submission/verify.py` (`~51 s`, exit `0`). |
| Lines 139–153 (`## Sources`) | Six misstated arXiv titles (`2206.06688`, `2606.09714`, `2610.12208`, `2611.13629`, `2611.21252`, `2612.31365`), two unused citations (`2510.19888`, `2606.09714`), omitted `Forero et al. (2021)` (`2107.12410`). | Replaced in `submission/SOLUTION.md` and issue metadata below with 17 directly inspected sources carrying verbatim arXiv titles and DOIs. |
| Lines 159–169 (`## Comparison with known results`) | Claimed `0 prior solution submissions` (dated 2026-12-27), omitted Parke & Zukanovich Funchal priority row, and repeated `0.0116–0.0121`, `3.27σ`, `3.54σ`, `2.75σ`, `1.89σ`, `0.97–1.22%`, `18–37 yr`, `16–30 yr`. | Updated in `submission/SOLUTION.md` to 2026-12-30 (acknowledging `#11418` and accepted complementary partial result `#13633`), with Parke & Zukanovich Funchal and Machado & Pinheiro rows and zero retracted claims. |

### Request 2: Update of GitHub Issue `#11418` Title (and Full Issue Metadata Audit)

- **Audit finding:** Inspecting live GitHub Issue `#11418` via the GitHub API revealed **five** stale or corrupted fields on the issue itself (beyond the stale `PC-000155/README.md`):
  1. **Issue Title** still quotes the stale Round-0 headline `giving p_IO=0.0083-0.0121`.
  2. **`### Result`** in the live issue body is **truncated mid-LaTeX** at `raises $T_0^{\mathrm{MBL}}(R) = (2R\Delta m^2_{21} + \delta_{\varphi,\mathrm{eff}})^2/\sigma_{\mathrm{tot}}^2$ across $T_{\ma`, omitting all revised $p_{\mathrm{IO}}$ numbers and Results 2–5!
  3. **`### Which open part does this address?`** still shows the stale 2-line Round-0 text.
  4. **`### Sources used`** still shows the stale Round-0 list (6 misstated titles, 2 removed papers `2510.19888` and `2606.09714`) and is **truncated mid-URL** at `<https://arxiv.org/abs/he`.
  5. **`### Notes`** still shows the stale Round-0 notes citing `Z_CLs = 3.27 sigma`, `3.54 sigma`, `2.75 sigma`, `clean global 9.6`, `T0 = 11.5`, `18-37 yr`, and the old misstated titles.
- Complete, non-truncated replacement text for every one of these fields is provided in **`## Issue & Repository Metadata Updates`** below.

---

## Verification of `SOLUTION.md`, `verify.py`, and Primary Sources (Round 2)

1. **Direct arXiv primary-source verification (all 17 cited papers opened from arXiv e-print `.tex` sources and `export.arxiv.org` API on 2026-12-30):**
   - Verified verbatim titles, authors, DOIs, equations, tables, and numerical values across all 17 cited papers (`hep-ph/0112074v2`, `2206.06688v2`, `2609.37895v2`, `2404.08733v1`, `2107.12410v1`, `2611.13629v1`, `2612.27390v1`, `2612.34662v1`, `2612.18488v1`, `2610.12208v2`, `2611.21252v2`, `2612.31365v1`, `hep-ph/0503283v1`, `1601.07464v1`, `1210.3651v3`, `1305.5150v4`, `1311.1822v2`).
   - **Citation accuracy fixes applied to `SOLUTION.md` and `verify.py`:**
     - Corrected NuFIT 7.0 (`arXiv:2612.27390v1`) section/figure citations from `Sec. 4.2, App. D, Fig. 10` to **`Sec. 5.2, App. D, Fig. 11`** (`\label{sec:reaclbl}`, `\label{fig:eemm-acc}`, `plot-mm-ee.pdf`), verified directly in both `paper-v9.tex` (where Figs. 1–2 use `\newenvironment{pagefigure}{\begin{figure}[!p]}...`, incrementing the figure counter) and the official arXiv HTML (and visually checked all 12 panel numbers in `Figures/plot-mm-ee.pdf`).
     - Updated `Jin et al.` (`arXiv:2610.12208v2`) table citation from `Table 1` to **`Tables 1–2`** (`Table 1` gives the combined ATM profile; `Table 2` gives the joint fit with JUNO jumping IO to $-2.16\times 10^{-3}\,\mathrm{eV}^2$).
     - Fixed minor comments in `verify.py` (`5-step` $\to$ `4-stage`, `# 18.29e-6` $\to$ `# 18.27e-6`, `# 19.03e-6` $\to$ `# 19.01e-6`, `Fig. 10` $\to$ `Fig. 11`, `Sec. 4.2` $\to$ `Sec. 5.2`) without altering any mathematical code, inputs, or RNG seeds.
     - Completed final polish on `SOLUTION.md` and `README.md`: replaced unescaped `|` pipes in GFM comparison-table math cells with `\vert`, explicitly distinguished JUNO-only vs. JUNO+DYB offsets in the Parke & Zukanovich Funchal comparison row, clarified that $K$'s deconvolved $3.434\text{–}3.896\%\sqrt{\mathrm{MeV}}$ effective resolution folds in JUNO's $\approx 3.5\%$ $^{68}\mathrm{Ge}$ center resolution plus radial averaging, positron non-linearity, and $\sim 5\%$ $^{14}\mathrm{C}$ pile-up (`2609.37895v2`), reconciled Stage-0 MC mean ($-3.671 = -(T_0^{\mathrm{MBL}}(0.33) + V_{\mathrm{within}}^R)$), softened empirical `proves` wording to `decomposes` / `shows`, and cited all 17 `## Sources` entries explicitly in the body text.
     - Updated `SOLUTION.md` `## Comparison with known results -> ### Prior Physics Commons Submissions` to 2026-12-30, documenting both Issue `#11418` (opened 2026-12-28) and the subsequent independent accepted partial result Issue `#13633` (opened 2026-12-29, accepted 2026-12-30, complementary scope).
     - Verified zero residual occurrences of retracted strings (`0.0083-0.0121`, `3.27`, `3.54`, `18-37`, `18 to 37`, `9.6`, `11.5`) across `SOLUTION.md`, `README.md`, and `verify.py`.
2. **Offline isolated verification run:**
   - Executed `cd /tmp && python3 -I -W error /path/to/PC-000155/submission/verify.py`: exited with code **`0`**, zero warnings, in **`~51–58 s`**, matching every single number reported in `SOLUTION.md` and `README.md` (`Gaussian p_IO = 0.0083–0.0125`, `toy p_IO = 0.0106–0.0166`, all 6 `reference_fit.json` benchmarks, 5-stage Asimov decomposition, 4-stage paired excess decomposition, 8-experiment ANOVA, Theorems 1–3, and direct 15-parameter real-data JUNO perturbations).

---

## Issue & Repository Metadata Updates

Before commenting `/recheck` on Issue `#11418`, apply the following repository updates and GitHub issue edits in order:

### 1. Repository Updates (`TianyuCodings/physics-commons-solutions`, directory `PC-000155/`)

1. Replace top-level `PC-000155/README.md` with the revised `README.md` from this submission package (overwriting the stale 178-line Round-0 file at `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`).
2. Update `PC-000155/submission/SOLUTION.md`, `PC-000155/submission/verify.py`, and `PC-000155/submission/CHANGES.md` with the files in this submission package.
3. Regenerate `PC-000155/verify_output.txt` by running `cd /tmp && python3 -I -W error /path/to/PC-000155/submission/verify.py > /path/to/PC-000155/verify_output.txt`.
4. Commit and push to `TianyuCodings/physics-commons-solutions`, record the new full 40-character commit SHA `<NEW_COMMIT_SHA>`, and update the `### Materials` URL on Issue `#11418` from `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` to:
   `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-000155`

### 2. Replacement Issue Title for `#11418`

```text
[PC-155] Solution: Propagating JUNO's medium-baseline offset into NuFIT 7.0's disappearance test gives Gaussian p_IO=0.0083-0.0125 and 156-bin multimodal toy p_IO=0.0106-0.0166
```

### 3. Replacement `### Which open part does this address?` for `#11418`

```markdown
PC-000155 asks to determine the sign of $\Delta m^2_{31} = m_3^2 - m_1^2$ (normal vs. inverted ordering) using reactor spectral interference and Earth matter effects. Because the physical sign remains an open experimental question not yet settled at $5\sigma$ discovery significance as of December 2026 — and exhibits a $9.2$-unit split between NuFIT 7.0 `ATM-IC23` ($\Delta\chi^2 = 5.0$) and `ATM-tables` ($\Delta\chi^2 = 14.2$) — this partial result addresses three open statistical, analytical, and real-detector problems:

1. Propagating JUNO's medium-baseline ordering-dependent offset (already incorporated into the reactor–LBL disappearance sum rule by Parke & Zukanovich Funchal, Phys. Rev. D **111**, 013008 (2025), Eqs. 8–9) into NuFIT 7.0's Fig. 11 binary-hypothesis $p_{\mathrm{IO}}$ calibration (`arXiv:2612.27390`, Sec. 5.2 & App. D), deriving the exact Gaussian maximum over continuous $R \in [0.25, 0.47]$, reconciling it with a real-detector 156-bin JUNO multimodal toy Monte Carlo (complementing Machado & Pinheiro's `arXiv:2611.13629` Table 3 pseudo-experiment result $p_{\mathrm{IO}} = 0.013$ for `JUNO+DYB+Acc+IC`), and deriving the closed-form 3-regime profiled $\cos\delta_{\mathrm{CP}}^{\mathrm{WO}}$ distribution.
2. Proving exact multi-experiment intercept-synergy ANOVA (Theorem 1), exact strict monotonicity and $T_0$-free universal over-fluctuation bounds of Gaussian $\mathrm{CL}_s$ (Theorem 2), and the closed-form energy-scale bias law on directly grounded disappearance datasets.
3. Generalizing the wrong-ordering intercept and internal-vs.-external NMO information decomposition to JUNO's official released 207.2-day 156-bin detector response $K$, 11-core geometry, 9 backgrounds, and $156\times 156$ systematic covariance $C_{\mathrm{sys}}$, quantifying the 207.2-day spectral/eigenmode structure, asymmetric wrong-ordering side-minimum escape, and direct 15-parameter real-data calibration perturbations.
```

### 4. Replacement `### Result` for `#11418` (Replaces Truncated Live Text; `< 3,500` Chars)

> **Warning:** On live Issue `#11418`, `### Result` was truncated at exactly `3,500` characters (mid-LaTeX at `across $T_{\ma`). The replacement below is `3,353` characters (`3,359` CRLF, `< 3,500`) so it fits intact under the 3,500-character poster limit while stating every revised headline number cleanly:

```markdown
The sign of $\Delta m^2_{31}=m_3^2-m_1^2$ remains open at $5\sigma$ through Dec 2026 (NuFIT 7.0 splits by $9.2$ units: $\Delta\chi^2_{\rm IO-NO}=5.0$ `ATM-IC23` vs. $14.2$ `ATM-tables`; Bari $15.3$; Valencia $14.1$). Building on JUNO's 207.2d release (`2609.37895v2`) and crediting Parke & Zukanovich Funchal (PRD **111**, 013008, Eqs. 8–9) — who put JUNO's $1.8\times10^{-5}\,{\rm eV}^2$ ordering-dependent offset into the disappearance sum rule — we quantify its effect on NuFIT 7.0 Fig. 11 $p$-values, reconcile the Gaussian formula with a 156-bin JUNO toy MC, and establish five results:

1. **NuFIT 7.0 Fig. 11 (`R+Accel-DIS`, $T_{\rm obs}=5.02$) MBL Correction & Toy Reconciliation:** JUNO's shift $\delta_{\varphi,{\rm eff}}$ pushes $T_0^{\rm MBL}(R)$ across $5.02$ on $R\in[0.25,0.47]$ for all intercepts — Asimov ($15.54\times10^{-6}\,{\rm eV}^2$, $T_0=3.60\,[2.39,6.29]$), P&ZF Eq. 8 ($16.13\times10^{-6}$, $3.66\,[2.45,6.37]$), empirical ($18.27\times10^{-6}$, $3.91\,[2.65,6.70]$) — peaking at exact ceiling $\bar\Phi(\sqrt{5.02})=0.0125$ ($2.50\sigma$ 2s): **$p_{\rm IO}^{\rm Gauss}=0.0116\,[0.0083,0.0125]$** (Asimov), **$0.0117\,[0.0085,0.0125]$** (P&ZF), **$0.0120\,[0.0092,0.0125]$** (emp.), vs. SBL $0.0069\,[0.0022,0.0120]$. Our 156-bin JUNO toy MC ($200\text{k}$/ord) exceeds this bound on all $R\in[0.25,0.47]$ ($>0.0125$ for $R\ge0.30$): **$p_{\rm IO}^{\rm MC}=0.0144\,[0.0106,0.0166]$** (**$2.39\text{–}2.55\sigma$** 2s, **$2.13\text{–}2.30\sigma$** 1s, **$Z_{{\rm CL}_s}^{\rm MC}=1.70\,[1.60,1.86]\sigma$**), complementing Machado & Pinheiro (`2611.13629`, Table 3, $p_{\rm IO}=0.013$). 4-stage decomposition ($R=0.33$): `0.01146`$\to$`0.01248`$\to$`0.01401`$\to$`0.01444`. Theorem 3 gives 3-regime profiled $\cos\delta_{\rm CP}^{\rm WO}$ ($2.24\text{–}2.91\sigma$).
2. **Theorems 1 & 2 (ANOVA & ${\rm CL}_s$ Monotonicity):** $T=V_b-2\sum_k w_k(b_k-\bar b)(\hat x_k^{\rm NO}-\bar x_{\rm NO})$ on 8 disappearance sets gives $T_{\rm obs}=8.819$, $V_b=7.306$ ($93.4\%$ R–$\mu$; LOO JUNO $-6.07$, DeepCore $-4.68$, T2K $+1.19$). Strict ${\rm CL}_s(T_{\rm obs};T_0)$ monotonicity bounds over-fluctuating $Z_{{\rm CL}_s}$ to $(1.35,1.92]\sigma$ (`JUNO+DYB+LBL`), $(1.40,1.96]\sigma$ (`R+Accel-DIS`), $(2.25,2.75]\sigma$ (ANOVA).
3. **JUNO 207.2d Dissection:** Reproduces all 6 `reference_fit.json` fits ($\le0.0025$ $\chi^2$); $K$ resolution $3.43\text{–}3.90\%\sqrt{\rm MeV}$; 5-stage Asimov $b_{\rm JUNO}^{\rm full}=27.516\times10^{-6}\,{\rm eV}^2$ ($-2.079\times10^{-6}$ matter shift); $67.4\%$ $\Delta\chi^2_{\rm int}$ at $E_p<3\,{\rm MeV}$ vs. $63.9\%$ Fisher in $[3,5)\,{\rm MeV}$; leading $C_{\rm sys}$ mode causes $73.8\%$ loss.
4. **WO Side-Minimum Escape:** $40\times\text{–}350\times$ with Daya Bay (`2.1–10.9%` WO vs. `0.02–0.05%` true; `JUNO+DYB+LBL` $p_{\rm IO}=0.01784$, $Z_{{\rm CL}_s}=1.81\sigma$); `18.1–20.1%` without DYB (explaining Jin et al.'s $-2.16\times10^{-3}\,{\rm eV}^2$ jump).
5. **Energy-Scale Bias Law & Real-Data Refits:** Analytic slope $-3.47$/$+1\%$ matches pure $E_\nu$ refits ($-3.42$/$+1\%$; prompt $E_p$ $-2.34$/$+1\%$); JUNO's $\pm0.5\%$ scale ($[3.76,6.12]$) and $\pm0.6\%$ NL ($[4.56,5.19]$) cannot erase NO; coherent $\varepsilon_R-\varepsilon_\mu$ erases $T_{\rm obs}$ at $1.35\%$ (`JUNO+DYB+LBL`), $1.73\text{–}1.80\%$ (`R+Accel-DIS`), $2.09\%$ (ANOVA). Full text: `submission/SOLUTION.md`.
```

### 5. Replacement `### Sources used` for `#11418` (Replaces Stale Truncated List; `< 3,000` Chars)

> **Warning:** On live Issue `#11418`, `### Sources used` was truncated at exactly `3,000` characters (`<https://arxiv.org/abs/he`). The compact verified list below contains all 17 directly inspected sources with verbatim arXiv titles in `< 2,900` characters:

```markdown
All 17 sources below were opened and verified directly from arXiv `.tex` sources (2026-12-30):

- S. T. Petcov & M. Piai, *The LMA MSW Solution of the Solar Neutrino Problem, Inverted Neutrino Mass Hierarchy and Reactor Neutrino Experiments*, PLB **533**, 94 (2002), `hep-ph/0112074`.
- G.-y. Huang & N. Nath, *Inference of neutrino nature and Majorana CP phases from $0\nu\beta\beta$ decays with inverted mass ordering*, EPJC **82**, 838 (2022), `2206.06688`.
- JUNO Collaboration, *Measurement of Neutrino Oscillation Parameters at JUNO and Indication of the Neutrino Mass Ordering*, `2609.37895v2` (+ `supplementary_material.tar.gz`).
- S. J. Parke & R. Zukanovich Funchal, *A Mass Ordering Sum Rule for the Neutrino Disappearance Channels in T2K, NOvA and JUNO*, PRD **111**, 013008 (2025), `2404.08733`.
- D. V. Forero et al., *JUNO's prospects for determining the neutrino mass ordering*, PRD **104**, 113004 (2021), `2107.12410`.
- P. A. N. Machado & J. P. Pinheiro, *Where does the neutrino Mass Ordering preference come from?*, `2611.13629`.
- I. Esteban et al., *NuFit 7.0: global analysis of three-flavor neutrino oscillations: robustness or fragility of the mass ordering determination*, `2612.27390`.
- F. Capozzi et al., *Global analysis of neutrino oscillations and mass ordering in the light of JUNO*, `2612.34662`.
- M. Beccaria et al., *Global fit analysis of neutrino oscillations in the JUNO era*, `2612.18488`.
- M. Jin et al., *Evidence for Normal Neutrino Ordering with Combined Atmospheric Neutrino Experiments*, `2610.12208v2`.
- V. Cerrone & M. Grassi, *Phenomenology of neutrino mass ordering synergies in reactor, accelerator, and atmospheric neutrino experiments, and the role of the detector response*, `2611.21252v2`.
- J. Li & J. Liu, *Neutrino Mass Ordering Without Prior Hypothesis Testing*, `2612.31365`.
- H. Nunokawa, S. Parke & R. Zukanovich Funchal, *Another possible way to determine the Neutrino Mass Hierarchy*, PRD **72**, 013009 (2005), `hep-ph/0503283`.
- S. Parke, *What is $\Delta m^2_{ee}$?*, PRD **93**, 053008 (2016), `1601.07464`.
- X. Qian et al., *Statistical Evaluation of Experimental Determinations of Neutrino Mass Hierarchy*, PRD **86**, 113011 (2012), `1210.3651`.
- E. Ciuffoli, J. Evslin & X. Zhang, *Sensitivity to the Neutrino Mass Hierarchy*, JHEP **01**, 095 (2014), `1305.5150`.
- M. Blennow et al., *Quantifying the sensitivity of oscillation experiments to the neutrino mass ordering*, JHEP **03**, 028 (2014), `1311.1822`.
```

### 6. Replacement `### Notes` for `#11418`

```markdown
- **Round 1 & Round 2 revision summary:** The earlier hand-entered global-fit recalibrations and fixed-covariance multi-decade JUNO-only projection have been completely removed from `submission/SOLUTION.md`, `submission/verify.py`, top-level `README.md`, and this issue description. Priority credit to Parke & Zukanovich Funchal (Phys. Rev. D **111**, 013008 (2025), Eqs. 8–9) and Machado & Pinheiro (`arXiv:2611.13629`, Table 3) is stated upfront; the NuFIT 7.0 `R+Accel-DIS` Gaussian range has been corrected to its continuous-$R$ maximum `0.0083–0.0125` and reconciled against the 156-bin real-detector multimodal JUNO toy MC (`0.0106–0.0166`); all 17 bibliographic titles and section/figure labels (including NuFIT 7.0 `Sec. 5.2, App. D, Fig. 11`, `\label{fig:eemm-acc}`) have been verified directly against the arXiv `.tex` sources.
- **Reproducibility:** `cd /tmp && python3 -I -W error /path/to/PC-000155/submission/verify.py` (Python 3 standard library, `numpy`, `scipy` only; no network or external file dependencies) runs in `~51–58 s` with exit code `0` and zero warnings; full output is recorded in `verify_output.txt`.
- **Full write-up:** `submission/SOLUTION.md` (mirrored in top-level `README.md`, with complete revision log in `submission/CHANGES.md`).
```
