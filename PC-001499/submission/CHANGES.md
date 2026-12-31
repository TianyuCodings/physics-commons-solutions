# Summary of Revisions Addressing Reviewer Requests on Issue #11663

This document records the Revision Round 2 updates (2026-12-30) resolving the reviewer request on Physics Commons Issue `#11663` (`pc-intake:revision-2`, 2026-12-29), together with a summary of the Revision Round 1 updates (`pc-intake:revision-1`, 2026-12-28) for complete provenance.

---

## Revision Round 2 (2026-12-29) — Align All Published Text (`README.md`, Issue `#11663` Body, and Pinned Commit) with Revised `SOLUTION.md`

### Point 1 (Verbatim Reviewer Request)
> 1. Please bring the rest of the published text into line with your revised SOLUTION.md: the table under 'Earlier submissions this builds on' in the issue body and PC-001499/README.md in the materials still report the T^2=10 significances and the CT18FC grid discontinuity or artifact that you have withdrawn (the README also still says all significances are below 3 sigma), so please replace them with the revised text, for example the table under 'Comparison with known results' in SOLUTION.md, and point the issue to the new pinned commit.

### Root-Cause Audit of Every Stale Phrase Found

Auditing live GitHub Issue `#11663` (`https://api.github.com/repos/OpenRSI-Foundation/physics-commons/issues/11663`) and the materials repository at the previously pinned commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` (`TianyuCodings/physics-commons-solutions/tree/0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6/PC-001499`) revealed that while `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and `verify_output.txt` were updated in Revision Round 1, two published surfaces still carried unrevised Round-0 text:

1. **Stale `PC-001499/README.md` at commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` (50,481 bytes — entire unrevised Round-0 write-up):**
   - **Withdrawn `$T^2=10$` significances:**
     - Line 15: `(+1.53\sigma at T^2=1, +0.68\sigma at T^2=10)`
     - Line 16: `pull +1.22\sigma (T^2=1) / +0.58\sigma (T^2=10)`
     - Line 25: `under T^2=1 (and to +1.04\sigma and +0.82\sigma under T^2=10 dynamic tolerance)`
     - Lines 29–31: `(+1.11\sigma under T^2=10)`, `collapsing to \chi^2/5 = 1.49/5 (p = 0.914, 0.11\sigma) at T^2=10`, `(3.70\sigma at T^2=1, 1.17\sigma at T^2=10)`
     - Line 44: `1.53\sigma (T^2=1) / 0.68\sigma (T^2=10)`
     - Line 45: `falling to \le 1.2\sigma under global-fit tolerance T^2=10`
     - Line 134: `\chi^2_{H_0}(T^2) = \bar{\Delta}^T (T^2 C_{pdf} + m m^T)^{-1} \bar{\Delta}`
     - Lines 189–197: `p_{T^2=10}` column (`+0.68, +1.07, +1.04, +0.93, +0.82, +0.61, +0.45\sigma`)
     - Lines 203–208: `T^2=1 / T^2=10` columns (`0.84, 1.18, 1.17, 1.11, 0.04, 0.14, 0.10, 0.11, 0.94, 1.24, 1.16, 1.17\sigma`)
     - Lines 285–286: `at T^2=1 (\le 1.04\sigma at T^2=10)` and `(2.53\sigma at T^2=1, 0.11\sigma at T^2=10)`
   - **Withdrawn "all significances below $3\sigma$" conclusion:**
     - Lines 43–45: `"current scattering and forward charm production data do NOT definitively require a nonperturbative charm component ... all lying below the 3\sigma evidence threshold even at T^2=1 once missing A_{HH} Sudakov and MPI/shower systematics are restored, and falling to \le 1.2\sigma under global-fit tolerance T^2=10"`
   - **Withdrawn `CT18FC` grid discontinuity / artifact / error claim:**
     - Line 34–35: `"CT18FC Grid Discontinuity"`, `"We additionally discover a published LHAPDF6 grid discontinuity in CT18FC ... jumps sharply between knot 0 (1.27 GeV) and knot 1 (1.334159 GeV) ... (+31% at N=4)"`
     - Line 57: `"Identifying two concrete errors in published tools/data (... CT18FC's LHAPDF6 subgrid-1 knot discontinuity at Q = 1.27 -> 1.334 GeV)"`
     - Lines 175–176: old Module 2 rows inverting `CT18FC` at the pre-matching `Q = 1.27 GeV` knot (`-0.0901 / -0.1820`)
     - Line 217 & 224: `"CT18FC Discontinuity"`, `"CT18FC subgrid-1 knot discontinuity"`
     - Line 287: `"has a +31% (N=4) subgrid-1 knot discontinuity at Q=1.27->1.334 GeV ... documents a concrete LHAPDF6 grid artifact in CT18FC"`
   - **Unlabeled LHCb midpoint proxy & stale bibliography:**
     - Line 238: `"Gauld NNLO+MPI midpoint + full scale/shower/MPI unc"` (unlabeled as a proxy; missing standalone `Gauld NLO+Hw7` row)
     - Lines 246, 253, 257, 262: old attributions (`S. Amoroso et al.` on `2209.14872`, `Behring & Blümlein` on `2512.13508`, `Biello & Generet` on `2612.38700`, `I. Majer` on `2302.12844`, missing `2109.02653`).

2. **Stale sections in GitHub Issue `#11663` body:**
   - **`### Earlier submissions this builds on` (lines 15–23 of issue body):** Still carried `None. ` followed by the unrevised, truncated Round-0 comparison table containing:
     - `using pre-2024 KLMV approximate a_{Qg}^{(3)}`
     - `at T^2=1 (\le 1.04\sigma at T^2=10)`
     - `(2.53\sigma at T^2=1, 0.11\sigma at T^2=10)`
     - `Proves CT18FC omits A_{HH}^{(1)} at Q=1.27 GeV and has a +31% (N=4) subgrid-1 knot discontinuity at Q=1.27->1.334 GeV`
     - `documents a concrete LHAPDF6 grid artifact in CT18FC`
     - Mid-word truncation at `Exact 2-lo`.
   - **`### Which open part does this address?` (lines 5–13 of issue body):** Still carried the unrevised, truncated Round-0 text (`used the 2012 5-moment KLMV approximation for a_{Qg}^{(3)}`, cut off mid-sentence at `against CT18FC`, missing Gaps 3–5).
   - **`### Sources used` (lines 60–78 of issue body):** Still carried the unrevised Round-0 bibliography (`S. Amoroso et al.` on `2209.14872`, `Behring & Blümlein` on `2512.13508`, `Biello & Generet` on `2612.38700`, missing `2109.02653`, truncated at item 16).
   - **`### Result` (lines 25–40 of issue body):** Updated in Round 1, but truncated mid-word at `pre-matching 3FNS best-fit valu` due to field length.

### Changes Made in Revision Round 2

1. **Completely rewrote `README.md`** to match the revised `SOLUTION.md` and `verify.py` 100%:
   - Zero occurrences of `$T^2=10$` rescaling, `CT18FC` grid discontinuity/artifact/error claims, or `"all significances below 3\sigma"`.
   - Includes a clean executive summary faithfully reporting every $>3\sigma$ observable alongside those below $3\sigma$, the exact `## Comparison with known results` summary table from `SOLUTION.md`, and clear reproduction commands pointing to `SOLUTION.md`, `verify.py`, `CHANGES.md`, and `verify_output.txt`.
2. **Audited `SOLUTION.md` and `verify.py` line by line and verified against `python3 -W error verify.py`:**
   - Confirmed **zero** stale references to `$T^2=10$` rescaling, `CT18FC` grid discontinuity/artifact/error, or `"all significances below 3\sigma"` remain anywhere in `SOLUTION.md`, `README.md`, or `verify.py`.
   - Re-ran `python3 -I -W error verify.py` from `/tmp` (clean exit code `0`, zero warnings, ~32 s runtime) and cross-checked every single number in `SOLUTION.md` and `README.md` against its stdout.
   - Applied primary-source precision fixes verified directly from the opened arXiv TeX e-prints:
     - `arXiv:2109.02653`: corrected tolerance comparison citation from `Sec. 5.3` to exact **`Sec. 9.1`** (*PDF luminosities*, `subsec-pdflumis.tex`).
     - `arXiv:2402.18635`: corrected intrinsic charm subsection citation from `Sec. 4.3` to exact **`Sec. 4.4`** (*Implications for intrinsic charm*).
     - `arXiv:2302.12844`: corrected coauthors from `I. Majer` to exact **`A. Rodriguez Garcia, G. Stagnitto`**, and figure numbers from `Figs. 7a and 10c` to exact **`Figs. 5a and 7c`** (`RATIO_INCL_MPI0_FDKT1` and `MPI_EXPTG_INCL_RATIO`, App. A–B).
     - `hep-ph/0501257`: corrected Gardi's two-loop Sudakov exponent equation number from `Eq. (3.18)` to exact **`Eq. (3.23)`** (`\label{MM_vs_KM}` in `Quark_distribution2.tex`).
     - `arXiv:2211.01387`: replaced raw LaTeX label `Eq. (FC-moments)` with rendered appendix equation **`Eq. (A.1)`** (`CT18-FC.tex`).
     - `arXiv:2109.08084`: corrected LHCb table references from `(Table 1, Supp. Table 2)` to exact **`(Table 3, Supp. Table 1)`** (`tab:zcj` and `tab:zcjRatios`).
     - `arXiv:2512.13508` / `hep-ph/0403192`: clarified the exact factor-of-2 Blümlein-vs-MVV anomalous-dimension convention ($\hat{\gamma}_{qq}^{\mathrm{NS,s,(2)}}(3) = 2\times\gamma_{\mathrm{ns}}^{(2)\mathrm{s},\mathrm{MVV}}(3)/n_f = 2\times\frac{1025}{324} = \frac{1025}{162} = +6.327160$), updated the $c-\bar{c}$ ratio to exact `49–337x`, fixed the `9.17 -> 8.91` LHCb $\chi^2/3$ lower-bound typo in `SOLUTION.md` summary item 5, added exact `brentq` pole-root assertions (`N = 11.364`, `9.922`) and `1025/162` assertion to `verify.py`, added body citations for `2202.02338`, `2401.10319`, `2510.09321` for strict 27/27 1-to-1 bibliography alignment, and added verified journal citations (`1510.00009`, `2207.04739`, `2302.12844`, `2407.07944`, `2606.25498`).
     - `arXiv:2407.07944`, `arXiv:2311.00743`, and `arXiv:2510.09321`: harmonized titles verbatim with the live arXiv API records.
     - Fixed the `CT18FC` ($m_c = 1.27\text{ GeV}$, $\alpha_s = 0.3832$) `BACKWARD_EXACT` pole root from `N \approx 9.8` to exact **`N = 9.92 \approx 9.9`**.
     - Replaced hardcoded container path in `## Verification` with clean relative `verify.py`.
3. **Provided clean, drop-in replacement Markdown blocks below** so Issue `#11663`'s `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, `### Sources used`, and `### Materials` (pointing to the new pinned commit) can be updated cleanly without truncation or stale claims.

---

## Exact Clean Replacement Text for GitHub Issue `#11663` Body

*(For updating Issue `#11663` together with pointing `### Materials` to the new pinned commit containing the updated `PC-001499/README.md` and `PC-001499/submission/*`.)*

### Replacement for `### Which open part does this address?`

```markdown
PC-001499 asks two coupled open questions (posed in Snowmass 2021 `arXiv:2209.14872` Sec. VI.4.2, claimed at $\sim 2.5\text{--}3\sigma$ by NNPDF4.0 `arXiv:2208.08372` / `arXiv:2402.18635`, and restated as open by CT18FC `arXiv:2211.01387` and MSHT `arXiv:2407.07944`):
1. **Do current scattering and forward charm data require a nonperturbative charm component at $x \gtrsim 0.1$ once perturbative heavy-quark matching and its uncertainties are properly accounted for?**
2. **If so, what is its momentum fraction $\langle x\rangle_{c^+}$ in a specified factorization scheme and scale?**

Within this open problem, our work directly resolves five concrete theoretical and quantitative gaps left open in the 2022–2026 literature:
- **Gap 1 (Pre-2024 approximate 3-loop matching):** Both `arXiv:2208.08372` (NNPDF4.0 Nature) and `arXiv:2402.18635` (NNPDF4.0 aN3LO, submitted two days before exact $A_{Qg}^{(3)}$ in `arXiv:2403.00513`) used approximate pre-2024 $A_{Qg}^{(3)}$ matching conditions and did not tabulate updated 3FNS momentum fractions; `MSHT20an3lo` (`arXiv:2207.04739`; phenomenological updates in `arXiv:2510.09321`) fitted an effective nuisance parameter $a_{Hg}^{(3)}$ to data prior to the exact calculation.
- **Gap 2 (Omitted large-$x$ $A_{HH}$ Sudakov corrections and scheme mismatch):** Every published NNPDF 3FNS extraction (`arXiv:2208.08372`, `arXiv:2311.00743`, `arXiv:2402.18635`) relied on `EKO`'s truncation $A_{HH}^{(2)} = A_{HH}^{(3)} = 0$, leaving its large-$x$ MHOU blind to the dominant two-loop Sudakov logarithms while creating an unacknowledged $\mathcal{O}(\alpha_s)$ matching mismatch against `CT18FC` (which omits $A_{HH}^{(1)}$ at threshold).
- **Gap 3 (Unchecked $Q_c$ matching-scale invariance and `CT18FC` threshold-grid convention):** No prior study audited whether the extracted scale-independent 3FNS charm distribution is invariant under varying the matching scale $Q_c \in [m_c, m_b]$, nor quantitatively verified `CT18FC`'s pre-matching $Q = m_c$ boundary-knot + small-$x$ positivity-clipping convention.
- **Gap 4 (Perturbative three-loop $c-\bar{c}$ background):** Behring et al. (`arXiv:2512.13508`) computed $A_{Qq}^{(3),\mathrm{PS,s}}$ in December 2025, but its exact Mellin-moment size relative to `CT18FC` meson-baryon models and NNPDF valence charm (`arXiv:2311.00743`) had not been quantified (and `anc/Nspace.m` carried a factor-of-3 header error).
- **Gap 5 (Quantitative LHCb $Z+c$ significance after NLO+PS/MPI/shower systematics):** Gauld et al. (`arXiv:2302.12844`) demonstrated large NNLO, MPI, and IRC-unsafety effects on LHCb $R_j^c$ (`arXiv:2109.08084`) but explicitly refrained from computing the resulting correlated $\chi^2$ and residual significance.
```

### Replacement for `### Earlier submissions this builds on`

```markdown
None. (Issue `#11663` is the only Physics Commons submission for PC-001499.)

#### Comparison with Known Results (matching `SOLUTION.md` and `README.md`)

| Axis of Comparison | Published 2022–2026 Record | This Work (Verified in `verify.py`) | Quantitative Advance / Resolution |
|---|---|---|---|
| **NNPDF4.0 NNLO 3FNS $\langle x\rangle_{c^+}$ & 3L shift** | `2208.08372` Table S1: $0.62 \pm 0.28_{\mathrm{pdf}} \pm 0.54_{\mathrm{mhou}}\%$ using pre-2024 approximate $A_{Qg}^{(3)}$ | Exact `2510.02175` 3L matching: $+0.6368\%$ (NNLO) $\to +0.2722\%$ (N$^3$LO); shift **$-0.3647\%$** (ex) / **$-0.3295\%$** (exp) | Replaces pre-2024 approx. MHOU with exact 3L shift (**32–39% smaller**); provides exact 3L $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ across all 8 ensembles |
| **NNPDF4.0 aN3LO+MHOU 3FNS moments & large-$x$ pulls** | `2402.18635` Sec. 4.4: claimed $>3\sigma$ local pull with $A_{HH}^{(2)}=A_{HH}^{(3)}=0$ and no reported $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ | Native NNPDF MC: $\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6683\%$ (NNLL, $1.53\sigma$); `dSud` is **$17.2\times$ ($N=4$) and $4.8\times$ ($N=6$)** larger than `dEKO23`, leaving $N=3$ at **`+3.00–3.06\sigma`** while dropping $N=4$ (**$3.43\to 2.68\sigma$**) and $N=6$ (**$2.64\to 1.95\sigma$**) below $3\sigma$ | Exposes why `EKO`'s 2L-vs-3L MHOU missed large-$x$ $A_{HH}$ uncertainty and shows `BACKWARD_EXACT` hits a spurious pole at $N\approx 11.4$; preserves exact native NNPDF MC errors without ad hoc tolerance inflation |
| **Existence test independent of unknown $A_{HH}^{(2)}$** | Prior studies relied on 3FNS backward inversion (entangling existence with $A_{HH}$ truncation and IR renormalons) | Direct $x$-space exact 3L 4FNS null test ($H_0$, strictly $A_{HH}$-independent): native NNPDF integrated excess **$3.66\text{--}3.93\sigma$** and peak pull **$3.51\text{--}3.71\sigma$** (`nnlo_mhou`, `an3lo`, `an3lo_mhou`); 5-pt $\chi^2/5 = 2.48\text{--}2.80\sigma$ (7-pt $\chi^2/7 = 3.08\sigma$ `nnlo_mhou`, $2.40\sigma$ `an3lo_mhou`) | Cleanly decouples the existence test from unknown space-like $A_{HH}^{(2)}$; shows $>3.5\sigma$ large-$x$ 4FNS excess persists in native NNPDF4.0 even after exact 3L matching |
| **`CT18FC` vs. `NNPDF4.0` comparison & threshold convention** | `2211.01387` Eq. (A.1): $0.41\text{--}0.61\%$ best fits consistent with zero under $\Delta\chi^2 = 10, 30$; noted hard NNPDF peak ($x\gtrsim 0.4$) vs. BHPS ($x\sim 0.3$) | Quantitatively confirms `CT18FC` stores pre-matching $n_f=3$ at $Q=1.27\text{ GeV}$ and applies $\mathcal{O}(\alpha_s^2)$ no-$A_{HH}$ matching + evolution + small-$x$ clipping by $Q=1.334\text{ GeV}$ (residual $<0.006\%$ at $N=2$, $<0.0002\%$ at $N=4,6$); explains peak tension via $A_{HH}$ scheme mismatch (`no_ahh` $x_{\mathrm{pk}}=0.309$ vs. `exp_nnll` $x_{\mathrm{pk}}=0.419$) | Resolves both the $A_{HH}$ scheme mismatch and the `CT18FC` threshold convention without attributing a false error to the published LHAPDF6 grid |
| **Matching-scale ($Q_c$) invariance** | Unaudited in `2208.08372`, `2402.18635`, `2211.01387` | Exact 2-loop RGE $\Delta\mathbf{A}_{\cdot H}^{(2)}(L)$ collapses $Q_c \in [1.51, 4\text{ GeV}]$ spread by **$15.3\times$ ($N=4$)** and **$105.0\times$ ($N=6$)**, while proving an irreducible $+0.23\text{--}0.37\%$ $\mathcal{O}(\alpha_s^4)$ $N=2$ drift | Establishes quantitative scale-invariance benchmark for VFNS $\to$ 3FNS heavy-quark matching |
| **`MSHT20an3lo` threshold charm** | `2207.04739` fitted pre-2024 nuisance $a_{Hg}^{(3)}$ to data assuming zero intrinsic charm | Exact 3L inversion leaves $+0.1332 \pm 0.0254\%$ (ex) / $+0.2020 \pm 0.0258\%$ (exp) positive 3FNS charm momentum | Quantifies the positive charm momentum absorbed by MSHT20aN3LO's fitted $a_{Hg}^{(3)}$ beyond exact 3-loop matching |
| **3-loop perturbative $c - \bar{c}$ asymmetry** | `2512.13508` published $A_{Qq}^{(3),\mathrm{PS,s}}$ (`anc/Nspace.m` carried `40/9` header typo); no moment benchmark vs. MBM/NNPDF | Corrected $d_{abc}d^{abc} = 40/3$ gives $\lvert\langle x^2\rangle_{c^-}^{\mathrm{pert,3L}}\rvert \le 7.3\times 10^{-6}$, **$49\text{--}337\times$ below** `CT18FC` MBMC/MCME and NNPDF `2311.00743` | Corrects `Nspace.m` comment erratum and quantitatively proves perturbative $c-\bar{c}$ is negligible relative to nonperturbative models |
| **LHCb 13 TeV $Z+c$ excess** | `2109.08084` reported bin-3 data/no-IC $= 1.85\pm 0.25$ ($3.40\sigma$); `2302.12844` quantified NNLO/MPI/IRC effects without a $\chi^2$ reassessment | Correlated 3-bin $\chi^2/3$ drops from $14.41$ ($3.04\sigma$) to **$8.91\text{--}11.93$ ($2.16\text{--}2.67\sigma$)** across Py8 and the Py8/Hw7 midpoint proxy ($13.40\text{--}15.44$, $2.89\text{--}3.18\sigma$ for Hw7); bin-3 pull drops to $2.81\text{--}2.94\sigma$ (Py8) while remaining **$3.15\sigma$** for the Py8/Hw7 midpoint proxy ($3.49\sigma$ for Hw7); $r_j^c(\text{hi/mid})$ drops from $2.96\sigma$ to **$2.52\text{--}2.83\sigma$** | Correlated statistical reassessment of LHCb $Z+c$ under NLO+PS/MPI/shower systematics without NNLO double-counting, transparently bracketing Pythia8, Herwig7, and their midpoint proxy |
```

### Replacement for `### Sources used`

*(Matches `## Sources` in `SOLUTION.md`, with all 27 cited arXiv identifiers verified live.)*

```markdown
1. M. Begel, S. Hoeche, M. Schmitt, H.-W. Lin, P. M. Nadolsky, C. Royon et al., *Precision QCD, Hadronic Structure & Forward QCD, Heavy Ions: Report of Energy Frontier Topical Groups 5, 6, 7 submitted to Snowmass 2021* (2022), Sec. VI.4.2, `https://arxiv.org/abs/2209.14872`.
2. R. D. Ball et al. (NNPDF Collaboration), *Evidence for intrinsic charm quarks in the proton*, Nature **608** (2022) 483 (Table S1), `https://arxiv.org/abs/2208.08372`.
3. M. Guzzi, T. J. Hobbs, K. Xie, J. Huston, P. Nadolsky, C.-P. Yuan, *The persistent nonperturbative charm enigma*, Phys. Lett. B **843** (2023) 137975 (Eq. (A.1)), `https://arxiv.org/abs/2211.01387`.
4. R. D. Ball et al. (NNPDF Collaboration), *The Path to Proton Structure at One-Percent Accuracy*, Eur. Phys. J. C **82** (2022) 428 (Sec. 9.1), `https://arxiv.org/abs/2109.02653`.
5. R. D. Ball et al. (NNPDF Collaboration), *The intrinsic charm quark valence distribution of the proton*, Phys. Rev. Lett. **132** (2024) 171901, `https://arxiv.org/abs/2311.00743`.
6. R. D. Ball et al. (NNPDF Collaboration), *Determination of the theory uncertainties from missing higher orders on NNLO parton distributions with percent accuracy* (2024), `https://arxiv.org/abs/2401.10319`.
7. R. D. Ball et al. (NNPDF Collaboration), *The Path to N$^3$LO Parton Distributions*, Eur. Phys. J. C **84** (2024) 659 (Sec. 4.4), `https://arxiv.org/abs/2402.18635`.
8. L. A. Harland-Lang, T. Cridge, R. S. Thorne, *A Stress Test of Global PDF Fits: Closure Testing the MSHT PDFs and a First Direct Comparison to the Neural Net Approach*, Eur. Phys. J. C **85** (2025) 316, `https://arxiv.org/abs/2407.07944`.
9. J. McGowan, T. Cridge, L. A. Harland-Lang, R. S. Thorne, *Approximate N$^3$LO Parton Distribution Functions with Theoretical Uncertainties: MSHT20aN$^3$LO PDFs*, Eur. Phys. J. C **83** (2023) 185, `https://arxiv.org/abs/2207.04739`; and T. Cridge, L. A. Harland-Lang, R. S. Thorne, *MSHT Approximate N3LO PDFs: Updates and Consequences for Phenomenology* (2025), `https://arxiv.org/abs/2510.09321`.
10. A. Courtoy, J. Huston, P. Nadolsky, K. Xie, M. Yan, C.-P. Yuan, *Parton distributions need representative sampling*, Phys. Rev. D **107** (2023) 034008, `https://arxiv.org/abs/2205.10444`.
11. J. Ablinger, A. Behring, J. Blümlein, A. De Freitas, A. von Manteuffel, C. Schneider, K. Schönwald, *The non-first-order-factorizable contributions to the three-loop single-mass operator matrix elements $A_{Qg}^{(3)}$ and $\Delta A_{Qg}^{(3)}$*, Phys. Lett. B **854** (2024) 138713, `https://arxiv.org/abs/2403.00513`; *The Single-Mass Variable Flavor Number Scheme at Three-Loop Order* (2025, `libome`, Tables 2 and 4), `https://arxiv.org/abs/2510.02175`.
12. A. Behring, J. Blümlein, A. De Freitas, A. von Manteuffel, C. Schneider, K. Schönwald, *The heavy quark-antiquark asymmetry in the variable flavor number scheme* (2025, `PAPER.tex`, `anc/Nspace.m`, `anc/OME.f`), `https://arxiv.org/abs/2512.13508`.
13. R. D. Ball, V. Bertone, M. Bonvini, S. Forte, P. Groth Merrild, J. Rojo, L. Rottoli, *Intrinsic charm in a matched general-mass scheme*, Phys. Lett. B **754** (2016) 49, `https://arxiv.org/abs/1510.00009`; and R. D. Ball, M. Bonvini, L. Rottoli, *Charm in Deep-Inelastic Scattering*, JHEP **11** (2015) 122, `https://arxiv.org/abs/1510.02491`.
14. E. Gardi, *On the quark distribution in an on-shell heavy quark and its all-order relations with the perturbative fragmentation function*, JHEP **02** (2005) 053 (Eq. (3.23)), `https://arxiv.org/abs/hep-ph/0501257`.
15. K. Melnikov and A. Mitov, *Perturbative heavy quark fragmentation function through $\mathcal{O}(\alpha_s^2)$*, Phys. Rev. D **70** (2004) 034027, `https://arxiv.org/abs/hep-ph/0404143`.
16. C. Biello, T. Generet, M. Niggetiedt, *Heavy-quark perturbative fragmentation functions and time-like matching equations at NNLO QCD* (2026, `anc/order2/heavy2heavy.m`, `anc/order2/heavy2antiheavy.m`), `https://arxiv.org/abs/2612.38700`.
17. K. Kudashkin, *Heavy-quark initiated charged-current deep-inelastic scattering coefficient functions through $\mathcal{O}(\alpha_s^2)$* (2026), `https://arxiv.org/abs/2601.02916`.
18. S. Moch, J. A. M. Vermaseren, A. Vogt, *The Three-Loop Splitting Functions in QCD: The Non-Singlet Case*, Nucl. Phys. B **688** (2004) 101 (Eq. (3.7)), `https://arxiv.org/abs/hep-ph/0403192`; A. Vogt, S. Moch, J. A. M. Vermaseren, *The Singlet Case*, Nucl. Phys. B **691** (2004) 129, `https://arxiv.org/abs/hep-ph/0404111`.
19. A. Candido, F. Hekhorn, G. Magni, *EKO: Evolution Kernel Operators*, Eur. Phys. J. C **82** (2022) 976, `https://arxiv.org/abs/2202.02338`.
20. LHCb Collaboration (R. Aaij et al.), *Study of $Z$ bosons produced in association with charm in the forward region*, Phys. Rev. Lett. **128** (2022) 082001 (Table 3, Supp. Table 1), `https://arxiv.org/abs/2109.08084`.
21. R. Gauld, A. Gehrmann-De Ridder, E. W. N. Glover, A. Huss, A. Rodriguez Garcia, G. Stagnitto, *NNLO QCD predictions for Z-boson production in association with a charm jet within the LHCb fiducial region*, Eur. Phys. J. C **83** (2023) 336 (Figs. 5a and 7c, App. A–B), `https://arxiv.org/abs/2302.12844`.
22. J. Ablinger et al., *The three-loop single-mass heavy-flavor corrections to the structure functions $F_2(x,Q^2)$ and $g_1(x,Q^2)$* (2025), `https://arxiv.org/abs/2509.16124`; A. Barontini, M. Bonvini, N. Laurenti, *Implementation of DIS at N$^3$LO for PDF determination*, Eur. Phys. J. C **86** (2026) 1395, `https://arxiv.org/abs/2606.25498`.
```

### Pinned Commit Update (`### Materials`)

Update `### Materials` in the Issue `#11663` body (and in the `/recheck` comment) to point to the new pinned commit SHA in `TianyuCodings/physics-commons-solutions` containing both the rewritten `PC-001499/README.md` and updated `PC-001499/submission/{SOLUTION.md,verify.py,CHANGES.md}` + `verify_output.txt`.

---

## Summary of Revision Round 1 (2026-12-28, Preserved in Current Submission)

1. **Point 1 (Aligned overall conclusion with all $>3\sigma$ results, clarified $A_{HH}$-independence of 4FNS test, labeled LHCb midpoint as proxy):** Removed the false `"all significances below 3\sigma"` claim; explicitly highlighted native NNPDF4.0 4FNS integrated excess (`3.66–3.93σ`), pointwise peak pulls (`3.51–3.71σ`), 7-pt `nnlo_mhou` $\chi^2/7$ (`3.08σ`), 3FNS $N=3$ pulls (`+3.00–3.06σ`), and LHCb bin-3 pull (`+3.15σ` under the explicitly labeled **Pythia8/Herwig7 midpoint (w/ MPI) proxy for NNLO+MPI**, plus standalone Herwig7 `+3.49σ`).
2. **Point 2 (Removed ad hoc $T^2 = 10$ inflation on NNPDF MC replicas):** Stripped all `$T^2=10$` rescaling from `verify.py`, `SOLUTION.md`, and now `README.md` and the issue-body replacements, evaluating NNPDF4.0 strictly with native Monte Carlo uncertainties (`arXiv:2109.02653` Sec. 9.1) and contrasting directly with `CT18FC`'s published $\Delta\chi^2 = 10, 30$ intervals (`arXiv:2211.01387` Eq. (A.1)).
3. **Point 3 (Withdrew `CT18FC` grid discontinuity/error claim and quantified threshold matching + evolution + positivity clipping):** Removed the grid-error claim across all files and verified across `BHPS3(d0)`, `MBMC(d0)`, `MCME(d0)`, and `CT18X(d0)` that the $Q = 1.27 \to 1.334159\text{ GeV}$ step is completely explained by exact $\mathcal{O}(\alpha_s^2)$ matching + 2-loop 4FNS DGLAP evolution + small-$x$ positivity clipping (residuals $<0.006\%$ at $N=2$, $<0.0002\%$ at $N=4, 6$).
