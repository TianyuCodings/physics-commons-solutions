# Revision Round 2 Summary — Addressing Reviewer Requests on Issue #11668 (PC-001747)

Every numerical value below is reproduced directly by `verify.py` (`python3 -W error verify.py`, Python 3 stdlib + `numpy` + `scipy` only, zero network, multiprocessing auto-capped at $\le 16$ workers [$\le 32$ cores], exit code `0`, runtime `87.3 s`).

---

## Request #1 — Fit the wave amplitude separately for every model and each dataset (36, 68, and 110 observables) in `verify.py` and update all tables

### What changed in `verify.py`, `SOLUTION.md`, and `README.md`
- **Genuine separate amplitude optimization inside `verify.py`:** Replaced hardcoded 36-observable amplitudes with an automated full-resolution (`48x44x32`) global log-spaced scan + outward bracket expansion + parabolic-Brent refinement (`_fit_model_worker`) that fits the free wave amplitude **separately for all 27 parameterized models** (23 cyclotron configurations including newly added `C07-C37-P`, 2 amplitude-boosted stochastic models `M4b`/`M4c`, and 2 isotropic models `M5-C`/`M5-R`, plus the 3 parameter-free nominal stochastic models) across **all 4 dataset objectives**: `36-obs` (Table 1 + Mg X), `68-obs` ($r \ge 2.0\,R_\odot$ + Mg X), `110-obs` replicate-floor ($f_{\rm rep} = [8.1\%, 0.0\%, 6.7\%]$), and `110-obs` published raw errors — totaling **108 separate global fits**, each asserted to be a strict interior minimum ($\chi^2_{\rm left} \ge \chi^2_{\rm opt} \le \chi^2_{\rm right}$).
- **Corrected 68-observable ranking and oblique vs. parallel ordering:** Reproduced and asserted the reviewer's exact rescan findings:
  - `C07-R50-O` ($\eta_O = 3.2$) drops from **$318.3 \to 278.3$** at $0.862\times$ its 36-obs amplitude ($1.786 \times 10^7$), becoming the lowest 68-obs total $\chi^2_{68}$ ($\chi^2/\text{dof} = 4.15$, Birge $s = 2.04$, $f_{\rm misfit} = 11.99\%$).
  - `C07-R50-O4` ($\eta_O = 4.0$) drops from **$326.1 \to 280.2$** ($0.854\times$).
  - `C07-R50-P` ($\eta_P = 1.5$) drops only from **$311.0 \to 283.3$** ($0.877\times$).
  - **Withdrawn inaccurate statement:** Removed the Revision 1 claim that $311.0$ was the lowest 68-obs value and that parallel waves gave the lower total $\chi^2_{68}$ in every damped pair. After separate amplitude fitting, oblique waves give slightly lower total $\chi^2_{68}$ in three damped pairs (`C07-R50`: $278.3\text{--}280.2$ vs. $283.3$; `C07-C25`: $345.6$ vs. $348.5$; `C07-C37`: $368.7$ vs. $375.5$), while parallel waves are slightly lower in `C07-C20` ($323.8$ vs. $324.3$) and `LawC` ($405.8$ vs. $408.3$).
  - **What still holds:** On **O VI alone** (both 28-pt Table 1 and 60-pt $r \ge 2.0\,R_\odot$), parallel waves still yield lower O VI $\chi^2$ in every damped and `LawC` pair (`C07-R50`: $230.1$ vs. $236.0\text{--}239.4$; `C07-C20`: $231.9$ vs. $244.8$; `C07-C25`: $234.0$ vs. $239.9$; `C07-C37`: $304.1$ vs. $316.3$; `LawC`: $274.1$ vs. $286.9$), while oblique waves gain on Mg X. Under Birge rescaling, all paired oblique–parallel gaps remain statistically inconclusive across all three datasets ($|\Delta\chi^2_{\rm Birge}| \le 2.69$ on 36-obs, $\le 1.62$ on 68-obs, $\le 2.97$ on 110-obs $f_{\rm rep}$).

### Old vs. New Summary Table (Request #1 — 68-obs Separately Refitted Optima)

| Model | Rev. 1 (36-obs amp) $\chi^2_{68}$ | Rev. 2 (68-obs refit) $\chi^2_{68}$ | $A_{68}/A_{36}$ | 68: O VI (60) | 68: Mg X (8) | $\Delta\chi^2_{\rm Birge}$ |
|---|---:|---:|---:|---:|---:|---:|
| **C07-R50-O** ($\eta_O=3.2$) | 318.3 | **278.3** | `0.862x` | 236.0 | 42.4 | **$+0.00$** |
| **C07-R50-O4** ($\eta_O=4.0$) | 326.1 | **280.2** | `0.854x` | 239.4 | 40.8 | $+0.45$ |
| **C07-R50-P** ($\eta_P=1.5$) | 311.0 *(was lowest)* | **283.3** | `0.877x` | **230.1** | 53.2 | $+1.19$ |
| **C07-C20-O** / **-P** | 355.4 / 347.6 | **324.3 / 323.8** | `0.867 / 0.882x` | 244.8 / **231.9** | 79.5 / 91.9 | $+11.07 / +10.94$ |
| **C07-C25-O** / **-P** | 370.3 / 368.7 | **345.6 / 348.5** | `0.884 / 0.898x` | 239.9 / **234.0** | 105.7 / 114.5 | $+16.19 / +16.88$ |
| **C07-C37-O** / **-P** | 418.6 / — | **368.7 / 375.5** | `0.840 / 0.858x` | 316.3 / **304.1** | 52.5 / 71.4 | $+21.76 / +23.38$ |
| **LawC-O** / **-P** | 482.6 / 467.4 | **408.3 / 405.8** | `0.829 / 0.850x` | 286.9 / **274.1** | 121.4 / 131.7 | $+31.28 / +30.67$ |
| **M1b** / **M3b** (Model C) | 428.0 / 437.4 | **396.7 / 409.0** | `0.886 / 0.900x` | 251.1 / 256.6 | 145.6 / 152.5 | $+28.49 / +31.46$ |
| **M1b-R** / **M3b-R** (Model R) | 443.9 / 449.3 | **415.5 / 415.8** | `0.890 / 0.904x` | 328.6 / **325.2** | 86.9 / 90.7 | $+33.01 / +33.10$ |
| **M4b** / **M4c** (Stoch fit) | 504.3 / — | **498.1 / 600.7** | `0.972 / 0.981x` | 392.0 / 481.3 | 106.1 / 119.3 | $+52.89 / +77.58$ |
| **M5-C** / **M5-R** (Iso fit) | 580.4 / 517.4 | **579.2 / 494.3** | `0.862 / 0.855x` | 423.6 / 394.3 | 155.6 / 99.9 | $+72.42 / +51.97$ |

---

## Request #2 — Revise the low-corona O VI vs. Mg X tension and the strong penalty on `C07-R50`, `C07-C37`, and `LawC` after refitting amplitudes to the 110 observables

### What changed in `verify.py`, `SOLUTION.md`, and `README.md`
- **Withdrawn exaggerated blow-up penalty:** Explicitly revised `## Result`, `## Verification`, and `## Comparison with known results` to acknowledge that **$83\%\text{--}87\%$ of the previously quoted 110-observable gap** on `C07-R50`, `C07-C37`, and `LawC` relative to `C07-C20` ($206.4\text{--}209.4$) came from reusing their 36-observable amplitudes rather than refitting to 110 observables:
  - `C07-R50` (`O4`, `O`, `P`): $\chi^2_{110,\rm rep}$ drops from **$556.9\text{--}587.3 \to 264.7\text{--}270.3$** at $0.637\text{--}0.655\times$ the 36-obs amplitude ($\Delta\chi^2_{\rm sys}$ shrinks from $+198.9\text{--}211.6$ to **$+27.3\text{--}32.0$**), and raw $\chi^2_{110}$ drops from $12{,}134\text{--}13{,}007 \to \mathbf{1643.2\text{--}1760.6}$ ($0.486\text{--}0.496\times$). Refitted `C07-R50` now **outperforms** undamped Model C (`M1a`–`M3b`: $279.2\text{--}292.2$, $\Delta\chi^2_{\rm sys} = +38.2\text{--}47.7$).
  - `C07-C37` (`O`, `P`): $\chi^2_{110,\rm rep}$ drops from **$672.4 \to 286.1\text{--}290.7$** ($0.615\text{--}0.628\times$; $\Delta\chi^2_{\rm sys}$ shrinks from $+253.8$ to **$+50.4\text{--}55.4$**); raw $\chi^2_{110}$ drops from $15{,}231 \to \mathbf{1519.0\text{--}1565.4}$.
  - `LawC` (`O`, `P`): $\chi^2_{110,\rm rep}$ drops from **$800.5\text{--}850.6 \to 286.6\text{--}289.7$** ($0.605\text{--}0.623\times$; $\Delta\chi^2_{\rm sys}$ shrinks from $+326.0\text{--}345.9$ to **$+52.4\text{--}52.6$**); raw $\chi^2_{110}$ drops from $18{,}105\text{--}19{,}541 \to \mathbf{1445.3\text{--}1463.5}$.
- **Revised physical interpretation of the genuine residual tension:** Updated height-by-height low- and outer-corona profiles (`Check 6C` & `SOLUTION.md` Verification Sec. 4) at the refitted 110-rep optima:
  - What remains after refitting is a **moderate inner-vs-outer radial-profile tradeoff** ($\Delta\chi^2_{110,\rm rep} = +58\text{ to }+84$, $\Delta\chi^2_{\rm sys} = +27\text{ to }+55$): cutting $P_{\rm ref}$ by $34\%\text{--}40\%$ removes the severe $1.50\text{--}1.80\,R_\odot$ blow-up (`C07-R50-O4` falls from $110.0\text{--}267.9$ to $97.4\text{--}214.0\text{ km s}^{-1}$ vs. observed $83.2\text{--}197.9\text{ km s}^{-1}$), leaving a milder inner excess (`LowV = 82.4–89.8` vs. `30.2–30.7` for `C07-C20`) in `C07-R50` or starving outer-corona $2.1\text{--}3.6\,R_\odot$ O VI widths in `C07-C37` (`HiV = 122.6–126.7`, $V_{1/e}(3.63) = 380\text{--}381\text{ km s}^{-1}$) and `LawC` (`HiV = 99.5–102.2`).
  - Meanwhile, the **universal low-corona Mg X deficit** survives refitting unchanged: although refitted `C07-R50` fits Mg X best overall ($\chi^2_{\rm rep,M} = 22.7\text{--}26.0$), every single one of the 27 refitted 1D models still underpredicts $1.35\,R_\odot$ Mg X ($43.1\text{--}71.9\text{ km s}^{-1}$ vs. observed $90.0 \pm 12.5$ and $100.5 \pm 6.9\text{ km s}^{-1}$).
- **Robust exclusions verified after refitting:** Isotropic heating (`M5-C`: $\chi^2_{110,\rm rep} = 442.6$, $\Delta\chi^2_{\rm sys} = +126.8$; `M5-R`: $427.9$, $+111.2$) and stochastic heating (`M4b`: $344.6$, $+60.0$; `M4c`: $413.0$, $+100.0$) remain clearly disfavored across all 3 datasets and all error models.

### Old vs. New Summary Table (Request #2 — 110-obs Separately Refitted Optima)

| Model | Rev. 1 $\chi^2_{110,\rm rep}$ ($\Delta\chi^2_{\rm sys}$) | Rev. 2 Refit $\chi^2_{110,\rm rep}$ ($\Delta\chi^2_{\rm sys}$) | $A_{110,\rm rep}/A_{36}$ | Rev. 1 Raw $\chi^2_{110}$ | Rev. 2 Refit Raw $\chi^2_{110}$ | `LowV` / `HiV` / `MgX` (110-rep) |
|---|---:|---:|---:|---:|---:|---|
| **C07-C20-P** / **-O** | 207.1 / 210.1 ($0.0 / -0.3$) | **206.4 / 209.4** ($0.0 / -0.3$) | `0.814 / 0.802x` | 1445 / 1478 | **865.8 / 863.5** | `30.2 / 56.5 / 54.3` vs `30.7 / 57.9 / 45.3` |
| **C07-C25-O** / **-P** | 229.9 / 229.4 ($+5.1 / +7.7$) | **228.8 / 229.3** ($+8.1 / +10.1$) | `0.948 / 0.952x` | 993 / 999 | **936.4 / 934.0** | `26.4 / 60.7 / 62.2` vs `25.6 / 61.1 / 71.2` |
| **M3b-R** / **M1b-R** | 285.1 / 279.7 ($+53.9 / +47.7$) | **247.4 / 251.0** ($+21.3 / +22.8$) | `0.868 / 0.867x` | 2274 / 2170 | **900.0 / 894.8** | `21.9 / 92.0 / 52.8` vs `22.5 / 93.6 / 49.3` |
| **C07-R50-O4** | 587.3 ($+211.6$) | **264.7** (**$+27.3$**) | `0.637x` | 13,007.4 | **1643.2** | `82.4 / 65.9 / 22.9` |
| **C07-R50-O** | 573.6 ($+204.9$) | **266.0** (**$+27.7$**) | `0.643x` | 12,681.9 | **1677.5** | `84.3 / 67.5 / 22.7` |
| **C07-R50-P** | 556.9 ($+198.9$) | **270.3** (**$+32.0$**) | `0.655x` | 12,133.6 | **1760.6** | `89.8 / 71.8 / 26.0` |
| **M1c** / **M1b** / **M3b** | 279.8 / 282.9 / 291.6 | **279.2 / 282.6 / 291.3** ($+38.2\text{--}47.0$) | `1.000x` | 1554 / 1517 / 1486 | **1429.9–1451.0** | `44.6 / 75.7 / 85.7` (`M1b`) |
| **C07-C37-O** / **-P** | 672.4 ($+253.8$) / — | **286.1 / 290.7** (**$+50.4 / +55.4$**) | `0.615 / 0.628x` | 15,231.4 / — | **1519.0 / 1565.4** | `72.5 / 122.6 / 26.4` vs `72.7 / 126.7 / 33.8` |
| **LawC-P** / **-O** | 800.5 / 850.6 ($+326 / +346$) | **286.6 / 289.7** (**$+52.6 / +52.4$**) | `0.623 / 0.605x` | 18,105 / 19,541 | **1463.5 / 1445.3** | `54.6 / 102.2 / 72.2` vs `55.3 / 99.5 / 69.6` |
| **M4b** / **M4c** (Stoch) | 345.7 ($+62.0$) / — | **344.6 / 413.0** ($+60.0 / +100.0$) | `0.984 / 1.010x` | 1246.7 / — | **1010.0 / 1085.3** | `21.8 / 122.0 / 65.1` (`M4b`) |
| **M5-R** / **M5-C** (Iso) | 470.3 / 477.4 ($+122 / +152$) | **427.9 / 442.6** ($+111.2 / +126.8$) | `0.583 / 0.742x` | 1623 / 3776 | **1582.3 / 1704.9** | `HiR = 210.9 / 220.0` (fails $\mathcal{R}$) |

---

## Request #3 — Update the issue's "Which open part" section (remove "resolves" and "all 36", restrict to parameterized models tested, state none fits acceptably)

### What changed
- Replaced the outdated public issue text (`"This work resolves the quantitative height-dependent confrontation ... for all 36 O VI (1032/1037 Å) + Mg X (625 Å) observables"`, which had also been truncated on GitHub) with a concise, untruncated `## Which open part` section (**1,334 characters**, strictly below the 1,400-character GitHub limit).
- Explicitly restricts scope to the parameterized 1D-$r \times$ 2V Fokker–Planck + 3D LOS model family tested, covers all three observational cuts (`36-obs`, `68-obs`, and `110-obs`), removes both `"resolves"` and `"all 36"`, corrects the Erdélyi et al. (2022) section pointer to `Sec. 2.4, p. 12`, and states plainly that **none of the tested parameterized models fits acceptably** under published errors ($\chi^2_{36}/\text{dof} \ge 4.36$, $\chi^2_{68}/\text{dof} \ge 4.15$, $\chi^2_{110,\rm raw}/\text{dof} \ge 7.92$, $\chi^2_{110,\rm rep}/\text{dof} \ge 1.89$).
- All GitHub-displayed sections in `SOLUTION.md` were tightened below platform truncation limits (`## Result`: 3,317 / 3,400 chars; `## Which open part`: 1,334 / 1,400 chars; `## Comparison with known results`: 2,266 / 2,400 chars; `## Sources`: 2,326 / 2,700 chars).

---

## Updated Public Issue Metadata

- **Revised Issue Title (replacing outdated `"36"`-only title on Issue #11668):**
  `[PC-1747] Solution: Multi-ion Fokker-Planck test of parameterized heating models against 36-, 68-, and 110-observable SOHO/UVCS polar coronal-hole datasets`
- **Public Issue Body Synchronization:** Update GitHub Issue #11668's `### Which open part does this address?`, `### Result`, `### Comparison with known results`, and `### Sources` blocks directly from the revised `SOLUTION.md` (all verified below GitHub truncation limits, removing `"resolves"` and `"all 36"`).
- **Synced `README.md`:** Created/updated `README.md` in `submission/PC-001747/` so that all headline numbers, dataset scopes (`36/68/110` observables), refitted rankings, caveats, and verification commands are 100% synchronized with `SOLUTION.md`, `CHANGES.md`, and `verify.py`.
