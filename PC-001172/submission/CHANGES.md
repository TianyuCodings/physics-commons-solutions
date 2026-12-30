# Summary of Changes for PC-001172 (Issue #11647 Revision 2)

This Round-2 revision directly addresses the single reviewer request in comment `8187933594` (`pc-intake:revision-2`) on Physics Commons issue `#11647`, synchronizes the issue metadata sections and repository `README.md` instructions with the revised `SOLUTION.md`, and confirms that `verify.py` and all numerical results remain unchanged and passing.

---

## Round-2 Request 1 — Synchronize Issue `#11647` Metadata Sections (and `PC-001172/README.md`) with Revised `SOLUTION.md`

> *Reviewer request (`8187933594`):* "1. Please update the issue's "Which open part does this address?" and "Earlier submissions this builds on" sections to match your revised SOLUTION.md: they still say the Greenland envelopes are validated across four 3D model configurations (although your PISM fit is a transient-loss boundary and the CLIMBER-X runs test 10-kyr loss), still give 160/168 to 168/168 with the orbital proxy as an advance, and still cite a "Top Priority #1" ranking in Ritchie et al. (2026) that your revision removed. No change to the code or results is needed for this."

### 1. Root Cause & Full Audit of Every Stale Item Found

During Revision Round 1 (`8183791709`), `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md` were updated and pinned at commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`, and issue `#11647`'s `### Result` and `### Materials` sections were updated. However, three other surfaces still carried unrevised Round-0 text:

#### A. Stale Items Currently in Issue `#11647` — `### Which open part does this address?` (1,500 chars, truncated mid-sentence)
1. **Removed Ritchie et al. (2026) ranking still present:** Still says *"identified as Top Priority #1 in the 27-author review of Ritchie et al. (2026)"* (removed in Round 1; direct inspection of Ritchie et al., 2026 confirms zero occurrences of `"Top Priority"`).
2. **Blanket commitment wording still present:** Still describes all outputs as *"conditional $(P_{\mathrm{peak}}, t_{\mathrm{over}}, T_{\mathrm{post}})$ commitment envelopes for Greenland and West Antarctica"*, without separating irreversible commitment from peak transient loss, 10-kyr finite-time loss, and untested WAIS extrapolations.
3. **Stale four-3D-model validation claim still present:** Still says *"While our Greenland envelopes are directly calibrated and out-of-sample validated across four 3D model configurations (Yelmo-REMBO, PISM-dEBM, CLIMBER-X+Yelmo 8 km, CLIMBER-X+SICOPOLIS)"* — whereas revised `SOLUTION.md` restricts irreversible-commitment validation solely to Bochow Yelmo-REMBO ($N=164$), relabels Bochow PISM-dEBM ($N=294$, 40/41 regrow) as a peak transient loss ($\ge 4.0\,\text{m}$) boundary, and relabels Willeit CLIMBER-X+Yelmo/SICOPOLIS runs as 10-kyr finite-time ice-loss tests (`fixorb` $N=84$ zero-refit; `varorb` $N=84$ sensitivity test).
4. **Stale WAIS framing + mid-sentence cutoff:** Still calls WAIS envelopes *"our WAIS commitment envelopes"* anchored on constant-forcing rates *"and the single coupled"* (truncated mid-sentence at 1,500 chars), omitting the untested-extrapolation label, the $\gamma = t_{\mathrm{blow}}(2\,\text{K})/t_{50}$ mapping assumption, the Mathiot et al. (2026) single-55-yr non-confirmation caveat, and the non-monotonic 3D PISM GIA shift (`2.32, 3.12, 2.84 K`).

#### B. Stale Items Currently in Issue `#11647` — `### Earlier submissions this builds on` (2,523 chars, broken heading + truncated mid-word)
1. **Broken heading & missing `#8625` table:** Fuses `Earlier issues: #8625.` onto `### 1. Comparison Against Published 2019–2026 Literature` on a single line and truncates at 2,500 chars before the `#8625` comparison subsection.
2. **Stale Ritchie et al. row (`160/168` to `168/168` with orbital proxy claimed as an advance):** Still reads *"raises Willeit zero-refit OOS from `76/84` to **`84/84`** on `fixorb` (`160/168` to **`168/168`** total with orbital proxy)"* instead of restricting the zero-refit OOS claim to `fixorb` 10-kyr finite-time loss (`76/84` to **`84/84`** at $\ge 0.5\,\text{m}$; `72/84` to **`80/84`** at $\ge 1.5\,\text{m}$) and separating `varorb` as an orbital-ramp sensitivity test.
3. **Stale Enache et al. row:** Does not distinguish Yelmo irreversible-commitment RMSE (`2.002 -> 0.298 °C`) from PISM peak-transient-loss log-loss (`27.76 -> 1.24`).
4. **Stale Lux-Gottschalk & Ritchie (2025) row:** Still claims *"direct calibration across 5 published 3D ice-sheet model configurations"* instead of *"direct calibration against 3D Greenland archives"*.
5. **Stale Bochow et al. (2023) row:** Still writes *"fits exact continuous $(P,t_{\mathrm{over}},T_{\mathrm{post}})$ surfaces (`97.6–98.2%` Yelmo, `100.0%` PISM)"* without stating that Yelmo ($N=164$) is irreversible commitment whereas PISM ($N=294$, 40/41 regrow) is peak transient loss $\ge 4.0\,\text{m}$.
6. **Truncated Willeit et al. (2026) row & missing WAIS row:** Cuts off mid-word at *"from Bochow's idealized ramps to re"*, omitting the Willeit `varorb` sensitivity test (`67/84` / `151/168` without ramp; `80/84` at `0.75/1.25 °C`; `156/168` without ramp and `155/168` with ramp at $\ge 1.5\,\text{m}$), the Winkelmann/Mathiot/WAIS row (including the non-monotonic GIA shift and untested-extrapolation framing), and the `#8625` comparison table.

#### C. Stale Repository File — `PC-001172/README.md` (`TianyuCodings/physics-commons-solutions/main/PC-001172/README.md`)
Direct inspection of `PC-001172/README.md` (278 lines, 62,864 bytes) confirms it was **not regenerated during Revision Round 1** and still contains the entire unrevised Round-0 write-up, contradicting `submission/SOLUTION.md` on every Round-1 and Round-2 point:
- Still claims *"Direct Calibration and Zero-Refit Out-of-Sample Validation on 708 Published 3D Greenland Overshoot/SSP Simulations"* (L15).
- Still headlines `168/168 (100.0%)` as *"True zero-refit out-of-sample cross-validation"* using *"published `+1.0/1.19 °C`"* orbital warming and lists `160/168` to `168/168` with orbital proxy in the comparison table (L21, L133, L198, L252, L256, L269).
- Still cites *"Top Priority #1 in the 27-author review of Ritchie et al. (2026)"* (L44) and *"validated across four 3D model configurations"* (L46) and *"5 published 3D ice-sheet model configurations"* (L254, L265).
- Still claims WAIS `19–49 yr` durations are *"Irreversible Commitment Duration"* *"independently matching Mathiot et al., 2026"* as a *"zero-free-parameter check"* (L25, L145, L215, L257), omits Table W3 ($\gamma$ sweep), still claims GIA `T(2 m loss)` *"shifts monotonically with viscoelastic rebound"* (L144), still cites `"q_slide ≈ 0.2"` (L143), and still cites the old `82.44 s` runtime (L149, L168).

> **Required deployment action for `PC-001172/README.md`:** Regenerate `PC-001172/README.md` directly from the revised `submission/PC-001172/SOLUTION.md` (adding only the `# PC-1172: ...` title header and updated `## Reproduce` / `## Provenance` footer) so that `README.md`, `submission/SOLUTION.md`, and GitHub issue `#11647` match verbatim with zero contradictions.

---

### 2. Code, Verification, and Minor `SOLUTION.md` Hygiene Updates

- **`verify.py` (UNCHANGED):** Byte-for-byte identical to Revision Round 1 (SHA-256 `cd5887b1e641aa4fe1673d70b3ed790235e290e66304a4884a70f726f4a98991`; embedded 3D Zenodo JSON payload SHA-256 `c2d8c415c61855a3df32c4add3d03feef78f15f7bc6fc1837a313811481d7d0e`). Re-executed standalone from `/tmp` with `python3 -W error` (Python 3 stdlib + `numpy` + `scipy` only, zero network/file I/O): exited `0` in `90.41 s`, passing all 58 assertions with identical results.
- **`SOLUTION.md` (no change to any mathematical derivation, code, or numerical result; four minor text sync & citation refinements):**
  1. Tightened `## Which open part` to **1,494 characters** (preserving every dataset count, boundary distinction, non-monotonic GIA value, and caveat) while correcting Armstrong McKay et al. (2022)'s Discussion page reference from `p. 8` (PDF page) to `p. 7 of 10` (journal article page, verified directly from the PDF). Because it is under 1,500 characters, it will not truncate even if an automated issue-sync script enforces a 1,500-character ceiling.
  2. Replaced the lone negated phrase *"no orbital proxy"* on line 135 (`## Derivation` §3.5) with *"no added orbital parameterization"* for uniform terminology across the document.
  3. Clarified in `## Comparison with known results` (Willeit and Winkelmann/Mathiot rows) both the no-ramp (`156/168`) and with-ramp (`155/168`) combined `>= 1.5 m` scores and the explicit caveat that Mathiot et al. (2026)'s single 55-yr run does not confirm the 19–49 yr extrapolated WAIS values.
  4. Updated the verified `verify.py` runtime stamp in `## Verification` to match this Round-2 clean run (`90.41 s`, byte-for-byte unchanged script, identical numerical outputs).

---

## 3. Verbatim Copy-Paste-Ready Replacement Blocks for Issue `#11647`

### A. Issue Title *(Optional Refinement — Reviewer Request 1 did not require changing the title)*

Current title:
```text
[PC-1172] Solution: Overshoot commitment boundary (peak, duration, post-overshoot temperature) for Greenland and West Antarctic ice sheets
```

Optional updated title (aligns title with Round 1's strict commitment vs. transient/finite-time/extrapolated boundary taxonomy):
```text
[PC-1172] Solution: Overshoot boundaries (peak, duration, post-overshoot temperature) for Greenland and West Antarctic ice sheets
```

---

### B. Exact Replacement for `### Which open part does this address?` (1,494 chars — verbatim match to `SOLUTION.md`, safe under 1,500-char cap)

```markdown
### Which open part does this address?

This work addresses the open problem in Armstrong McKay et al. (2022, Discussion, p. 7 of 10) and Ritchie et al. (2026) — testing how saddle-node overshoot theory scales with ice-sheet complexity and deriving dynamically simple emulators calibrated to 3D simulations. We extend linear fold scaling (Ritchie et al., 2019, 2021; Enache et al., 2025) to asymmetric baselines, super-linear forcing ($q>1$), ramp/CDR separatrices, and 2D ocean–ice and GIA–ice models; calibrate and cross-validate against Bochow et al. (2023) 3D Greenland irreversible commitment ($N=164$ Yelmo-REMBO) and peak transient loss ($N=246$ Yelmo; $N=294$ PISM-dEBM); test zero-refit transfer on Willeit et al. (2026) fixed-orbit 10-kyr SSPs (`fixorb`, $N=84$) plus variable-orbit sensitivity (`varorb`, $N=84$); and reconcile the 21.3× `ppq` spread in Winkelmann et al. (2026) 3D WAIS constant-forcing runs.

**What remains open:** (1) **No 3D WAIS overshoot sweep:** WAIS durations are **untested extrapolations** anchored by $t_{\mathrm{blow}}(2\,\text{K})=\gamma\,t_{50}$; Mathiot et al. (2026)'s single 55-yr run does not confirm 19–49 yr. (2) **3D GrIS commitment with GIA & multi-100-kyr SSPs:** in Bochow PISM-dEBM, 40/41 runs with $\mathrm{SLR}_{\max}\ge 4.0\,\text{m}$ regrow (peak transient loss, not commitment); Willeit CLIMBER-X runs end at 10 kyr (10-kyr loss) and omit summer orbital $T$. (3) **Non-monotonic 3D GIA** (`2.32, 3.12, 2.84 K` for `1e21, 1e20, 1e19 Pa s`) and calving/AMOC/sub-shelf feedbacks.
```

---

### C. Exact Replacement for `### Earlier submissions this builds on`

#### Option C1 — Full Untruncated Block *(Preferred when editing issue `#11647` directly; matches revised `SOLUTION.md` `## Comparison with known results` verbatim)*

```markdown
### Earlier submissions this builds on

Earlier issues: #8625.

#### 1. Comparison Against Published 2019–2026 Literature

| Prior Work | Scope & Method | Limitation / Open Gap | Our Quantitative Advance & Strict Scope |
| :--- | :--- | :--- | :--- |
| **Ritchie et al. (2019, 2021, 2025)** | Asymptotic shallow-overshoot inverse-square law $(P-T_c)t_e^2 \le C_R$ on conceptual 1D fold models | Breaks down at high peaks (`4.73 °C` RMSE on 3D Yelmo-REMBO irreversible commitment); single timescale; ignores $T_{\mathrm{post}}$ asymmetry and melt super-linearity ($q>1$) | Asymmetric super-linear Prüfer/Airy/Bessel theory cuts Yelmo irreversible-commitment RMSE by **15.9×** (`4.731 -> 0.298 °C`) and raises Willeit zero-refit `fixorb` 10-kyr loss score from `76/84` to **`84/84`** (`72/84` to **`80/84`** at $\ge 1.5\,\text{m}$) |
| **Enache et al. (2025)** | Symmetric-baseline ($T_{\mathrm{init}}=T_{\mathrm{post}}$) linear ($q=1$) rectangular bounds; crossover $\beta: 0.5 \to 1.0$ | Symmetric baseline forces $t_e^* \to 0$ as $T_{\mathrm{post}} \to T_c^-$; linear forcing caps $\beta \le 1$, causing `2.002 °C` RMSE (`1.807 °C` bracket violation) on 3D Yelmo commitment | Theorem 1 yields strictly positive floor $\tfrac{1}{2}t_e^*(P,T_{\mathrm{init}})$; super-linear $\Phi(T)$ yields $\beta \to q > 1$, cutting Yelmo commitment RMSE by **6.7×** (`2.002 -> 0.298 °C`) and PISM peak-transient-loss log-loss by **22.4×** (`27.76 -> 1.24`) |
| **Lux-Gottschalk & Ritchie (2025)** | Parametric UQ via parabolic approximation on conceptual Stommel–Cessi AMOC | Restricted to conceptual 1D box model; no 3D ice-sheet calibration | Closed-form Airy/Bessel separatrices, symmetry-breaking theorem, and direct calibration against 3D Greenland archives |
| **Bochow et al. (2023)** | 3D Yelmo-REMBO & PISM-dEBM Greenland overshoot grids | Discrete heatmaps at 5 $\Delta t_{\mathrm{conv}}$; 90–100 kyr window missed $T_{\mathrm{conv,JJA}}=1.4\,^\circ\text{C}$ drift; no continuous analytical boundary law | Extracts *a priori* $q_{\mathrm{melt}}$ (`2.84`, `1.71`), constrains $T_c \in (1.59,1.68)\,^\circ\text{C}$ via 150-kyr audit, fits continuous $(P,t_{\mathrm{over}},T_{\mathrm{post}})$ surfaces for Yelmo irreversible commitment (`97.6–98.2%`) and PISM peak transient loss $\ge 4.0\,\text{m}$ (`100.0%`, noting 40/41 regrow) |
| **Willeit et al. (2026)** | 10-kyr coupled CLIMBER-X + 3D Yelmo & SICOPOLIS SSP ensemble (`fixorb` & `varorb`) | Empirical linear 10-kyr SLR vs. peak warming fit specific to natural carbon-drawdown SSPs; Zenodo archive omits Greenland summer orbital trajectories | Demonstrates **zero-refit cross-model transferability** on `fixorb` 10-kyr finite-time loss (**`84/84`** at $\ge 0.5\,\text{m}$, **`80/84`** at $\ge 1.5\,\text{m}$), plus full `varorb` orbital-ramp sensitivity (`67/84` / `151/168` without ramp; `80/84` at `0.75/1.25 °C`; `84/84` at `1.00 °C`; `156/168` without ramp and `155/168` with `A = 1.00 °C` sine ramp at $\ge 1.5\,\text{m}$) |
| **Winkelmann et al. (2026), Mathiot et al. (2026), van den Akker et al. (2025), Swierczek-Jereczek et al. (2026), Feldmann et al. (2025)** | 3D equilibrium/transient WAIS thresholds ($1.0$–$1.7\,^\circ\text{C}$), single 55-yr/40-yr coupled reversal, CISM2 ~200-yr collapse, GIA R-tipping (`15–57%` ratio) | 20× unexplained WAIS timescale spread across models; no 3D WAIS overshoot sweep | Reconciles 21.3× `t50` spread via `ppq` (`0.75 -> 0.25`) in Winkelmann's 3D PISM ensemble; documents non-monotonic 3D PISM GIA viscosity shift (`2.32, 3.12, 2.84 K` for `1e21, 1e20, 1e19 Pa s`); provides **untested** 1D/2D WAIS extrapolations with explicit $\gamma = t_{\mathrm{blow}}/t_{50}$ sensitivity (noting Mathiot et al., 2026's single 55-yr run does not confirm 19–49 yr, leaving 3D WAIS overshoot validation open) |

#### 2. Direct Comparison Against Earlier Physics Commons Submission #8625

Earlier submission **#8625** (`OpenRSI-Foundation/physics-commons#8625`, currently open with `needs-changes` after two review rounds: `8094668807` and `8122600177`) constructed idealized 1D SIA (GrIS) and 1D moving-grounding-line MISI (WAIS) PDE flowline models without accessing the Zenodo 3D archives. Our contribution advances beyond #8625 as follows:

| Dimension | Earlier Submission #8625 | This Submission |
| :--- | :--- | :--- |
| **3D Data Anchoring & Boundary Taxonomy** | Idealized 1D flowline PDEs (`G1`/`G2`, `W1`/`W2`); zero published 3D datasets accessed | Directly extracts and audits three open Zenodo 3D archives (Bochow Yelmo-REMBO & PISM-dEBM, Willeit CLIMBER-X + Yelmo & SICOPOLIS, Winkelmann PISM Antarctica), strictly separating validated GrIS irreversible commitment (`N=164`), GrIS peak transient loss (`N=246`, `N=294`), 10-kyr finite-time loss (`N=84` `fixorb` zero-refit + `N=84` `varorb` sensitivity), and untested WAIS extrapolations |
| **WAIS Dynamics & Uncertainty** | Round-1 review (`8094668807`) flagged a grounding-line mass-conservation bug (`h_g dx_g/dt`); round-2 (`8122600177`) flagged a trajectory jump for $T_{\mathrm{post}} > T_{\mathrm{ref}}$ | Anchors WAIS constant-forcing collapse rates on Winkelmann (2026)'s 3D PISM `ppq` sweep (21.3× spread) and explicitly presents all WAIS overshoot durations as **untested extrapolations** with a full $\gamma = t_{\mathrm{blow}}/t_{50}$ sensitivity sweep |
| **Trajectory-Shape & Peak-SLR Non-Invariance** | Pre-revision #8625 claimed peak transient SLR was nearly invariant across shapes (later revised after critique `8094668807`) | **Theorem 3b** proves high-peak near-invariance holds for nonlinear forcing impulse $\int \Phi(T)\,dt$, not peak state excursion (`x_max@0.9D/gap` spans `0.822`–`0.897`) and not linear degree-years (`plateau` cuts $D_{T_c}$ by `51.3%` and $I_{T_c}$ by `11.7%` under $q=2.50$) |
| **Duration-Definition Exponent Shift** | Pre-revision #8625 reported flat/negative near-threshold exponents (`+0.115`, `-0.042`) from converting $t(T>T_{\mathrm{ref}})$ to $t(T>T_c)$ | **Theorem 3c** derives $\beta_{T_c}(P) = \beta_{T_{\mathrm{ref}}}(P) - (T_c - T_{\mathrm{ref}})/(P - T_{\mathrm{ref}})$ for triangular ramps, reproducing the round-1 #8625 critique numbers (`+0.126` vs. `+0.115`; `-0.040` vs. `-0.042`), while Theorem 1 shows the physical steepening occurs at high peaks ($\beta \to q > 1$) |
| **Analytical Theory & Out-of-Sample Testing** | Purely numerical 1D PDE sweeps; no closed-form separatrices; no out-of-sample 3D tests | Closed-form Boxcar/Airy/Bessel theorems (verified to `10^-11`–`10^-16` against ODE integration), LOO-$\Delta t_{\mathrm{conv}}$ CV of `96.3–98.2%` on Bochow Yelmo irreversible commitment (`99.3%` on PISM peak transient loss), and **zero-refit `84/84` (`80/84` at $\ge 1.5\,\text{m}$)** on Willeit `fixorb` 10-kyr finite-time loss |
```

#### Option C2 — Compact Fallback Block (2,424 chars — ONLY if an automated form sync enforces a 2,500-char limit)

```markdown
### Earlier submissions this builds on

Earlier issues: #8625.

Builds on **#8625** (1D SIA/MISI PDEs; open with `needs-changes` after comments `8094668807`, `8122600177`) by replacing toy 1D flowlines with closed-form Prüfer/Airy/Bessel theorems ($10^{-11}$–$10^{-16}$), resolving #8625's shape non-invariance and exponent-shift critiques (Theorem 3b–c: `+0.126` vs `+0.115`; `-0.040` vs `-0.042`), and calibrating directly to 3D Zenodo archives with strict boundary separation:

| Prior Work | Limitation / Gap | Our Advance & Strict Scope |
| :--- | :--- | :--- |
| **Ritchie et al. (2019, 2021, 2025)** | Shallow linear inverse-square law (`4.73 °C` RMSE on Yelmo commitment); ignores $T_{\mathrm{post}}$ & $q>1$ | Cuts Yelmo irreversible-commitment RMSE **15.9×** (`4.731 -> 0.298 °C`); raises Willeit zero-refit `fixorb` 10-kyr loss `76/84 -> 84/84` (`72/84 -> 80/84` at $\ge 1.5\,\text{m}$) |
| **Enache et al. (2025)** | Symmetric baseline ($t_e^*\to 0$ as $T_{\mathrm{post}}\to T_c^-$); linear $q=1$ (`2.002 °C` Yelmo RMSE) | Theorem 1 proves $\tfrac{1}{2}t_e^*(P,T_{\mathrm{init}})$ floor; $q>1$ gives $\beta\to q$, cutting Yelmo commitment RMSE **6.7×** (`2.002 -> 0.298 °C`) & PISM transient log-loss **22.4×** (`27.76 -> 1.24`) |
| **Lux-Gottschalk & Ritchie (2025)** | Conceptual 1D box model; no 3D calibration | Airy/Bessel separatrices, symmetry-breaking theorem, and calibration to 3D Greenland archives |
| **Bochow et al. (2023)** | Discrete grids; 90–100 kyr window missed $T_{\mathrm{conv,JJA}}=1.4\,^\circ\text{C}$ drift | *A priori* $q_{\mathrm{melt}}$ (`2.84`, `1.71`), 150-kyr $T_c\in(1.59,1.68)\,^\circ\text{C}$ audit; continuous surfaces for Yelmo irreversible commitment (`97.6–98.2%`) & PISM peak transient loss $\ge 4.0\,\text{m}$ (`100%`; 40/41 regrow) |
| **Willeit et al. (2026)** | 10-kyr SSPs; archive omits summer orbital $T$ | Zero-refit `fixorb` 10-kyr loss **`84/84`** ($\ge 0.5\,\text{m}$), **`80/84`** ($\ge 1.5\,\text{m}$); `varorb` sensitivity (`67/84`, `151/168` no ramp; `80/84` at `0.75/1.25 °C`; `84/84` at `1.00 °C`; `156/168` no ramp & `155/168` w/ ramp at $\ge 1.5\,\text{m}$) |
| **Winkelmann (2026), Mathiot (2026), van den Akker (2025), Feldmann (2025)** | 20× WAIS timescale spread; no 3D WAIS overshoot sweep | Reconciles 21.3× `t50` spread (`ppq` `0.75->0.25`); non-monotonic 3D GIA (`2.32, 3.12, 2.84 K`); **untested** WAIS extrapolations w/ $\gamma$ sweep (Mathiot's 55-yr run does not confirm 19–49 yr) |
```

---

### D. Optional Truncation-Safe Replacement for `### Result` (`< 3,450` chars; avoids the 3,500-char mid-word cutoff currently in Issue `#11647`)

```markdown
We derive closed-form asymmetric, super-linear reduced-order overshoot boundary laws, calibrate and cross-validate them against published 3D Greenland Zenodo archives with strict boundary separation, and construct untested reduced-order extrapolations for West Antarctica (full tables and derivations in `submission/SOLUTION.md`; verified offline in `verify.py`, 58 assertions, exit 0):

1. **Exact Asymmetric Super-Linear Fold Theory (Theorems 1–4):** Generalizing Ritchie et al. (2019, 2021) and Enache et al. (2025) to asymmetric baselines ($T_{\mathrm{init}} \neq T_{\mathrm{post}}$) and super-linear forcing $\Phi(T)$ ($q > 1$) yields exact Prüfer/Airy/Bessel separatrices ($10^{-11}$–$10^{-16}$ ODE verification), proves a strictly positive duration floor $\tfrac{1}{2}t_e^*(P, T_{\mathrm{init}})$ as $T_{\mathrm{post}} \to T_c^-$, proves high-peak steepening $\beta \to q > 1$, resolves #8625's shape non-invariance and duration-definition exponent shift (`+0.126` vs `+0.115`; `-0.040` vs `-0.042`), and adds 2D ocean–ice and GIA–ice reduced models.
2. **Greenland 3D Calibration & Zero-Refit Testing (Strict Three-Category Taxonomy):**
   - **Validated Irreversible Commitment — Bochow Yelmo-REMBO ($N=164$, $T_{\mathrm{post}} \in [1.34, 1.59)\,^\circ\text{C}$, $T_c \in (1.59, 1.68)\,^\circ\text{C}$):** With *a priori* $q_{\mathrm{melt}} = 2.84$, achieves `97.56–98.17%` (`LOO-CV 96.34–98.17%`) and boundary RMSE **`0.298–0.342 °C`** (**6.7×–15.9×** lower than Enache `2.002–2.484 °C` and Ritchie `4.731–4.738 °C`). At $T_{\mathrm{post}} = 1.4\,^\circ\text{C}$, $t_{\mathrm{over}}^*$ (`boxcar/tri/exp`): `15,716/22,526/32,879 yr` (`2 °C`), `3,302/7,032/11,371 yr` (`3 °C`), `1,349/3,365/6,099 yr` (`4 °C`), `410/1,187/2,522 yr` (`6 °C`).
   - **Peak Transient Loss (NOT commitment — regrowing):** Bochow Yelmo full ($N=246$: `242/246`, all `13/13` at $T_{\mathrm{conv,JJA}}\le 0.5\,^\circ\text{C}$ regrow) and Bochow PISM-dEBM ($N=294$, $\mathrm{SLR}_{\max}\ge 4.0\,\text{m}$: `294/294`, `LOO-CV 292/294`, RMSE `0.310 °C`, `40/41` regrow).
   - **10-kyr Finite-Time Ice Loss — Willeit CLIMBER-X+Yelmo/SICOPOLIS:** **Zero-refit out-of-sample (`fixorb`, $N=84$, zero added orbital parameterization):** **`84/84`** (`100%`) at $\ge 0.5\,\text{m}$ and **`80/84`** (`95.2%`) at $\ge 1.5\,\text{m}$. **Variable-orbit (`varorb`, $N=84$) orbital-ramp sensitivity test:** without ramp `67/84` (`151/168` combined at $\ge 0.5\,\text{m}$; `156/168` at $\ge 1.5\,\text{m}$); added quarter-sine ramp gives `80/84` (`A=0.75/1.25 °C`), `84/84` (`A=1.00 °C`, `155/168` at $\ge 1.5\,\text{m}$).
3. **West Antarctica 3D Constant-Forcing Diagnostics & Untested Extrapolations:** Reconciles Winkelmann et al. (2026)'s **21.3×** `t50` spread (`ppq = 0.75 -> 0.25`: `6,401 -> 301 yr`) and documents non-monotonic 3D transient GIA (`2.32 -> 3.12 -> 2.84 K` at `1e21, 1e20, 1e19 Pa s`). All WAIS overshoot durations (e.g. `19–49 yr` at $P=6\,^\circ\text{C}$, `ppq=0.25`, $\gamma=1.0$; shifting to `10–23` to `51–173 yr` across $\gamma \in [0.50, 2.66]$) are **untested extrapolations**; Mathiot et al. (2026)'s single 55-yr run does not confirm them.
```

---

### E. Compact Truncation-Safe Replacement for `### Sources used` (all 16 verified sources, `< 1,300` chars)

```markdown
All 16 sources (plus 3 open Zenodo 3D archives) were directly opened and audited (full bibliographic entries in `submission/SOLUTION.md`):
1. Armstrong McKay et al. (2022): `doi:10.1126/science.abn7950`
2. Bochow et al. (2023): `doi:10.1038/s41586-023-06503-9` (`PMC10584691`; `doi:10.5281/zenodo.8155423`)
3. Mathiot et al. (2026): `doi:10.5194/tc-20-6241-2026`
4. Winkelmann et al. (2026): `doi:10.1038/s41558-025-02554-0` (`PMC12975511`; `doi:10.5281/zenodo.17466786`)
5. Willeit et al. (2026): `doi:10.31223/x5nn2m` (`doi:10.5281/zenodo.17510554`)
6. Swierczek-Jereczek et al. (2026): `doi:10.5194/egusphere-2025-6566`
7. Feldmann et al. (2025): `doi:10.5194/egusphere-2025-5859`
8. van den Akker et al. (2025): `doi:10.5194/tc-19-283-2025`
9. Klose et al. (2024): `doi:10.5194/tc-18-4463-2024`
10. Ritchie, Karabacak & Sieber (2019): `arXiv:1709.02645`
11. Ritchie et al. (2021): `doi:10.1038/s41586-021-03263-2`
12. Enache et al. (2025): `arXiv:2401.07712`; `doi:10.1063/5.0197940`
13. Lux-Gottschalk & Ritchie (2025): `doi:10.5194/esd-16-1153-2025`
14. Ritchie, Huntingford & Cox (2025): `doi:10.5194/esd-16-1523-2025`
15. Ritchie et al. (2026): `doi:10.1088/1748-9326/ae3cad`
16. Physics Commons Submission #8625 (2026): `https://github.com/OpenRSI-Foundation/physics-commons/issues/8625`
```
