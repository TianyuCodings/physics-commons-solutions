# Summary of Revisions to Issue #11573 (PC-000497 / PC-497)

This revision addresses every reviewer request raised on Physics Commons Issue #11573 (2026-12-28), removes hand-typed $R^2$ tables in favor of direct offline computation from verbatim Zenodo raw spectra, fixes the erroneous pooling of `SuppFig11b`, narrows overstated claims in Theorems 1, 2, and 4, and corrects bibliographic metadata verified from primary sources. All updated numbers are reproduced offline by `verify.py` (exit code `0`, zero warnings under `python3 -W error -I -B`, runtime `~44.4–44.8 s`).

---

## Reviewer Request 1 — Curvature Analysis in Theorem 2 (`SuppFig11b`, Single-Geometry `Fig1e`, and Pooling Dependence)

### Reviewer Objection
`SuppFig11b.xlsx` labels 35 rows as `OD1` and 23 rows as `OD2` in its `run` column, whereas previous `verify.py` pooled all 58 points as one `OD=1` series (giving slope `-1.953`). Fitted separately they give slopes of about `-2.36` and `-2.73` with no significant curvature. Among single-geometry `Fig1e` series, only toroidal `OD=1` is clearly concave-up (`UV OD=1` is concave-down). Request: report per-series results and narrow/justify `">9 sigma across all datasets"` and the widened closure interval, including how far they depend on pooling different anvil geometries.

### Changes Made (Data, Code, and Claims)
1. **Fixed `SuppFig11b` splitting in `data_tables.json` and `verify.py`**:
   - Replaced the erroneously merged 58-row `hilberer2026_SuppFig11b` array with `hilberer2026_SuppFig11b_by_run`, explicitly split by the Zenodo `run` column into `OD1_compression` (20 rows), `OD1_decompression` (15 rows), `OD2_compression` (13 rows), and `OD2_decompression` (10 rows). `verify.py` never pools `OD=1` and `OD=2` together.
   - **Old vs. New (`SuppFig11b`)**:
     - Old (erroneous pooled 58-point series): slope `-1.953 eV/(g/cm^3)`.
     - New `SuppFig11b OD=1` ($N=35$, $265\text{–}446\text{ GPa}$): slope **$-2.3641 \pm 0.0286$**, $c_2 = -0.1375$, $F(1,32) = 0.44$, $p = 0.510$ (deduplicated at turnaround $446\text{ GPa}$, $N=34$: $-2.3743 \pm 0.0289$, $F = 1.32$, $p = 0.259$) — **flat**.
     - New `SuppFig11b OD=2` ($N=23$, $333\text{–}446\text{ GPa}$): slope **$-2.7346 \pm 0.0874$**, $c_2 = +0.7189$, $F(1,20) = 0.46$, $p = 0.506$ (deduplicated $N=22$: $-2.7560 \pm 0.0924$, $F = 0.19$, $p = 0.667$) — **flat**.
2. **Added complete per-series single-geometry audit (Suite 2b in `verify.py` & Table in `SOLUTION.md`)**:
   - `Run 1 Fig1e UV OD=1` ($N=17$, $26\text{–}150\text{ GPa}$): slope $-2.7897 \pm 0.0485$, $c_2 = -0.7377$, $F(1,14) = 6.56$, $t = -2.56$, $p = 2.27 \times 10^{-2}$ (**concave-down**; `Fig3c UV OD=1` $N=19$, $26\text{–}160\text{ GPa}$: $c_2 = -1.8239$, $F(1,16) = 13.47$, $t = -3.67$, $p = 2.07 \times 10^{-3}$).
   - `Run 1 UV OD=2` ($N=12, p=0.339$), `Run 1 UV Eg` ($N=17, p=0.356$), `Run 2 BEV OD=1` ($N=8, p=0.581$), `Run 2 BEV Eg` ($N=8, p=0.830$), and `Run 3 TOR OD=2` ($N=17, p=0.422$) show **no statistically significant curvature** (`Run 2 BEV OD=2` has $N=1$).
   - Only `Run 3 Fig1e TOR OD=1` ($N=19$, $286\text{–}513\text{ GPa}$) is clearly concave-up ($c_2 = +1.4087$, $F(1,16) = 31.49$, $t = +5.61$, $p = 3.90 \times 10^{-5}$)—and restricting it to its Raman-calibrated interior $307\text{–}461\text{ GPa}$ ($N=14$, removing the $286\text{ GPa}$ entry point and the four membrane-extrapolated points at $474\text{–}513\text{ GPa}$ documented in Hilberer SI Fig. 9) renders it statistically flat ($F(1,11) = 1.59, p = 0.234$).
3. **Quantified pooling dependence and run-to-run systematics (Suites 2b–2e)**:
   - **Withdrawn claim**: Removed `">9 sigma concave-up deviation across all datasets"`.
   - Explicitly showed that beveled-only pooled data ($P \le 328\text{ GPa}$) show **no concave-up curvature** (`UV+BEV Eg` $F = 2.33, p = 0.142$; `UV+BEV OD=1` $F = 2.82, p = 0.107$; exact-integral $N=63$ bends slightly concave-down, $P_{\rm close} = 500.7\text{–}548.1\text{ GPa}$).
   - Explicitly showed that pooling `UV` with `Run 4 SuppFig11b` ($P \le 446\text{ GPa}$) weakens `OD=1` curvature ($c_2 = +0.1938, F = 41.20$) and **eliminates `OD=2` curvature completely** ($c_2 = +0.0141, F(1,31) = 0.01, p = 0.920$).
   - Documented the large run-to-run discrepancy between nominally identical $24\,\mu\text{m}$ toroidal Runs 3 and 4 (`+0.021 to +0.256 eV` in `OD=1`, `+0.124 to +0.604 eV` in `OD=2`, slopes `-1.83/-1.77` vs. `-2.36/-2.73`), and tested free per-geometry intercepts (`Fig1e OD=1` $F=154.22$, `OD=2` $F=55.93$) plus per-geometry $C$ (`GEOM_C`), all-4-runs pooled ($N=155$: single-$C$ BIC-competitive $550.7\text{–}655.8\text{ GPa}$), `UV + Run 4` ($N=102$: $525.7\text{–}562.8\text{ GPa}$ free-$C$ / $597.7\text{–}681.8\text{ GPa}$ fixed-$C=5000$), and unanchored single-geometry linear inversions (`Run 3` alone: $599.7 / 691.9\text{ GPa}$; `Run 4` alone: $486.5 / 635.7\text{ GPa}$).
   - **Narrowed conclusion**: Stated clearly that concave-up curvature is **not** universal in single-geometry series and that the widened pooled closure range ($553.5\text{–}641.6\text{ GPa}$ on `Runs 1–3`, $550.7\text{–}655.8\text{ GPa}$ on `Runs 1–4`, full subset/single-geometry envelope $486.5\text{–}691.9\text{ GPa}$) reflects pooling steep `Run 1 UV` with flatter `Run 3 TOR` and substantial run-to-run systematics ($\gtrsim \pm 50\text{ GPa}$, an order of magnitude wider than $\pm 6\text{ GPa}$).

---

## Reviewer Request 2 — Reproducible Spectral $R^2$ Computation & Withdrawal of `28/28` ($p = 2^{-28}$)

### Reviewer Objection
Previous `verify.py` only compared hand-typed $R^2$ numbers in `data_tables.json` without stating the fit window or computing $R^2$ from raw spectra; the reviewer's reconstruction from Zenodo `Fig1b` and `Fig1d` gave `23/28` at the closest window and never `28/28`. Request: include code computing $R^2$ directly from raw spectra, state window and smoothing explicitly, show sensitivity, and make `28/28` reproducible or remove it (with $p = 2^{-28}$).

### Changes Made (Data, Code, and Claims)
1. **Removed all hand-typed $R^2$ arrays and packaged verbatim raw spectra offline**:
   - Deleted `hilberer2026_R2_UV_88_150` and `hilberer2026_R2_TOR_307_513` from `data_tables.json`.
   - Packaged the complete verbatim Zenodo `Fig1b` (17 UV spectra), `Fig1c` (16 VIS beveled spectra), and `Fig1d` (24 VIS toroidal spectra) into `hilberer2026_spectra.npz` (804 KB, SHA-256 verified by `verify.py`; `float32` vs. `float64` max $|\Delta R^2| = 1.49 \times 10^{-8}$).
   - Implemented explicit contiguous rising-edge selection (`extract_rising_edge` in `verify.py`) and direct Pearson $r^2$ computation across a full **54-row sensitivity grid** (9 absorbance windows `[0.15, 1.50]` to `[0.50, 3.00]` $\times$ 3 Savitzky–Golay order-2 smoothing widths `0`, `21`, `51` pts [UV capped at `11`] $\times$ 2 baseline modes `none` vs. `floor_med`) plus direct free-baseline nonlinear power-law fits $A(E) = b + K(E-E_g)_+^p$ and checks on low-pressure UV (`26–80 GPa`) and `Fig1c` beveled (`284–328 GPa`).
2. **Proved the baseline-convexity confound analytically and numerically**:
   - Proved $\frac{d^2}{dE^2}\sqrt{b + K(E-E_g)^2} = bK/(b+K(E-E_g)^2)^{3/2} > 0$, showing an unsubtracted positive baseline $b > 0$ artificially makes $A_{\rm raw}^{1/2}$ convex and biases linear $R^2$ toward $A^{3/7}$ even for pure $p = 2$ (verified: $b = 0.25 \implies R^2(A^{1/2}) = 0.996993 < R^2(A^{3/7}) = 0.998485$).
3. **Withdrew `28/28` ($p = 2^{-28}$) and replaced with honest sensitivity results**:
   - **Old**: Claimed `28/28` wins (`10/10` UV + `18/18` TOR, $p = 2^{-28} = 3.725 \times 10^{-9}$) from unstated window / hand-typed arrays.
   - **New**:
     - `bg=none, smooth=0` (raw unsmoothed): **22/28 to 27/28** (`23/28` at `[0.15, 1.50]` and `[0.50, 2.00]`; `25/28` at `[0.25, 2.00]` and `[0.30, 2.00]`; `27/28` at `[0.20, 2.00]`) — **never 28/28** without smoothing. Reaches `28/28` **only** under heavy `smooth=51` filtering without baseline subtraction at `[0.20, 2.00]`/`[0.25, 2.00]`, where unsubtracted baselines inflate median exponents to $p_{\rm med} \approx 3.5\text{–}4.6$.
     - `bg=floor_med, smooth=0` (transparent-floor baseline subtracted, unsmoothed): **15/28 to 18/28** (`15/28` to `20/28` across all smoothing levels). **UV ($88\text{–}150\text{ GPa}$)** still consistently favors $A^{3/7}$ (`10/10` on `[0.15, 1.50]`–`[0.25, 2.00]`, `8/10` on `[0.30, 2.00]`, `9/10` free-baseline nonlinear fit with median $p = 2.531$), whereas **TOR ($307\text{–}513\text{ GPa}$)** is inconclusive (`5/18–15/18` across windows, `8/18` at `[0.20, 2.00]`/`[0.25, 2.00]`, and `8/18` free-baseline nonlinear fit with median $p = 1.911$).
     - Analytical Theorem 1 (exact $(E - E_g)^{7/3}$ scaling and Tauc-bias proof within the Timoshenko–Goodier model) stands intact; the empirical `28/28` / $p = 2^{-28}$ claim is completely removed.

---

## Reviewer Request 3 — Narrowing the 555/577 GPa Optical-Blinding Claim in Theorem 4

### Reviewer Objection
Previous `verify.py` itself yielded $\min_E \mathrm{OD}_{\rm tot}(577\text{ GPa}) = 1.33$ (clean) and $0.95$ (weak-metal), both below the blinding threshold $\mathrm{OD} = 2$, so at $577\text{ GPa}$ only the nominal parameter set closes the window, although all three close by $600\text{ GPa}$. Request: narrow the statement that Hilberer et al.'s $555\text{ GPa}$ closure and IR outlook are mutually inconsistent (and that all optical probes are blinded by $574\text{–}589\text{ GPa}$).

### Changes Made (Code and Claims)
1. **Withdrew unqualified mutual-inconsistency claim and narrowed Theorem 4 & Result 5**:
   - **Old**: Claimed Hilberer et al.'s $555\text{ GPa}$ closure and $577\text{–}600\text{ GPa}$ IR outlook were "mutually inconsistent" and that Regime I "blinds all optical probes by $574\text{–}589\text{ GPa}$" without flagging that two of three parameter sets remain below $\mathrm{OD} = 2$ at $577\text{ GPa}$.
   - **New**: Explicitly reports exact $P(\mathrm{OD}=1)$, $P_{\rm pinch}(\mathrm{OD}=2)$, $\min_E \mathrm{OD}_{\rm tot}(577\text{ GPa})$, $\min_E \mathrm{OD}_{\rm tot}(600\text{ GPa})$, and reflectance contrasts ($\Delta R_{\rm skin}$ and $\Delta R_{\rm tot}$) for **all three** parameter sets in Suite 4 of `verify.py` and in `SOLUTION.md` (on a finer 120-point energy grid in $[0.05, 1.80]\text{ eV}$):
     - **Nominal** ($m_{\rm red}=0.45, m_{\rm opt}=0.25, \gamma=0.20\text{ eV}$): $P(\mathrm{OD}=1) = 565.49\text{ GPa}$, $P_{\rm pinch}(\mathrm{OD}=2) = \mathbf{573.82\text{ GPa}}$, $\min\mathrm{OD}(577) = \mathbf{2.41}$ at $0.63\text{ eV}$ (**CLOSED** at $577\text{ GPa}$), $\min\mathrm{OD}(600) = \mathbf{3.99}$ at $1.37\text{ eV}$.
     - **Clean** ($\gamma=0.05\text{ eV}$): $P(\mathrm{OD}=1) = 572.38\text{ GPa}$, $P_{\rm pinch}(\mathrm{OD}=2) = \mathbf{585.73\text{ GPa}}$, $\min\mathrm{OD}(577) = \mathbf{1.33}$ at $0.48\text{ eV}$ (**OPEN $<2$** at $577\text{ GPa}$, though $2\Delta_0 = 0.122\text{ eV}$ is still blinded at $\mathrm{OD} = 14.76$), $\min\mathrm{OD}(600) = \mathbf{2.93}$ at $0.90\text{ eV}$ (**CLOSED**).
     - **Weak-metal** ($m_{\rm red}=0.25, m_{\rm opt}=0.50, \gamma=0.50\text{ eV}$): $P(\mathrm{OD}=1) = 577.71\text{ GPa}$, $P_{\rm pinch}(\mathrm{OD}=2) = \mathbf{589.03\text{ GPa}}$, $\min\mathrm{OD}(577) = \mathbf{0.95}$ at $0.05\text{ eV}$ (**OPEN $<2$** at $577\text{ GPa}$), $\min\mathrm{OD}(600) = \mathbf{3.04}$ at $0.49\text{ eV}$ (**CLOSED**).
   - Stated clearly that under $P_{\rm close}^{\rm dia} = 555.18\text{ GPa}$, **at $577\text{ GPa}$ only the nominal parameter set closes the $\mathrm{OD}=2$ window**, whereas clean and weak-metal leave a strongly attenuated mid/near-IR window at $577\text{ GPa}$, and **all three sets close by $600\text{ GPa}$** ($\min\mathrm{OD} \ge 2.93$, $\Delta R_{\rm tot} \le +0.001$), quantitatively supporting Hilberer et al.'s Discussion remark that X-ray diagnostics will be needed above $600\text{ GPa}$. Updated the Observability Bifurcation Matrix in Result 5 accordingly.

---

## Additional Primary-Source Audit Corrections

- **Corrected author lists verified from primary records**:
  - Hilberer et al. (*Nat. Commun.* **17**, 2644, 2026; verified from PMC XML `PMC13004883` and SI PDF): corrected from `Hilberer, Loubeyre, Dewaele, Occelli, Garbarino & Mezouar` to **A. Hilberer, P. Loubeyre, C. Pépin, F. Occelli, G. Weck, R. André & P. Dumas** (in both `SOLUTION.md` and `data_tables.json`).
  - Ji et al. (*Nature* **641**, 904–909, 2025; verified via Crossref & PubMed `40369082`): corrected from Ji et al.'s 2019 author list to **C. Ji, B. Li, J. Luo, Y. Zhao, Y. Liu, K. Glazyrin, A. Björling, L. A. B. Marçal, M. Kahnt, S. Kalbfleisch, W. Liu, Y. Gao, J. Wang, W. L. Mao, H. Liu, Y. Ma, Y. Ding, W. Yang & H.-K. Mao**.
- **Cleaned `## Sources`**: Retained strictly the 13 sources directly opened and audited during this revision, removing unopened/uncited secondary references (`Dewaele 2018`, `Eremets 2021`, `Silvera & Dias 2019`, `Drummond 2015`, `Gorelov 2020`, `Bonitz 2024`, `Ye 2025`).
- **Direct raw-spectrum cross-check in Suite 3**: Added an explicit verification in `verify.py` checking the $499\text{ GPa}$ passivity optical densities at $642.6\text{ nm}$ and $660.0\text{ nm}$ directly against the verbatim raw `Fig1d` spectrum in `hilberer2026_spectra.npz`.
