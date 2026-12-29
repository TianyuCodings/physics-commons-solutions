# Summary of Changes for PC-001172 (Issue #11647 Revision 1)

This revision directly addresses all three reviewer requests in comment `8167641478` on Physics Commons issue `#11647`, updates both `SOLUTION.md` and `verify.py` consistently, and tightens several source-attribution statements after re-verifying all cited papers.

---

## Request 1 — Willeit et al. (2026) Fixed-Orbit Zero-Refit Result vs. Variable-Orbit Sensitivity Test

> *Reviewer request:* "Please report the Willeit fixed-orbit score (84/84) as the zero-refit result and the variable-orbit result as a sensitivity test, because 168/168 depends on an orbital warming ramp that you added (the source says only that summers are up to about 1 °C warmer): without it the scores are 67/84 and 151/168, changing only its amplitude to 0.75 or 1.25 °C gives 80/84 on the variable-orbit runs, and at the 1.5 m cutoff the total with the ramp is 155/168."

- **What changed:**
  - **Old (`SOLUTION.md` & `verify.py` Section 2.6):** Lumped `fixorb` and `varorb` together under *"True zero-refit out-of-sample cross-validation on Willeit et al. (2026) ($N=168$)"* and headlined `168/168 (100.0%)` using an added quarter-sine orbital ramp described as Willeit's *"published `+1.0/1.19 °C` GMT-eq boreal-summer orbital warming"*, without an amplitude or shape sweep.
  - **New (`SOLUTION.md` `## Result`, `## Derivation` §3.5, `## Verification` Table V2, `## Comparison`; `verify.py` Sections 2.6 & 2.7):**
    - Designated **fixed-orbit (`fixorb`, $N=84$, zero added orbital parameterization)** as the sole **zero-refit out-of-sample result**: **`84/84` (`100.0%`, `0 FP, 0 FN`)** at `SLR_10k >= 0.5 m` (inside `fixorb`'s exact bimodal gap `[0.361, 0.551] m`) and **`80/84` (`95.2%`, `4 FP, 0 FN`)** at `SLR_10k >= 1.5 m`.
    - Separated **variable-orbit (`varorb`, $N=84$)** and combined (`N=168`) results into an explicit **orbital-ramp sensitivity test** (Section 2.7 in `verify.py`, Table V2 Part B in `SOLUTION.md`), clearly stating that Willeit et al. (2026) say only that Greenland summers are *"up to ~1 °C higher"* while global annual temperatures are almost unchanged, and that the quarter-sine orbital ramp is an **added parameterization**.
    - Added full verified sensitivity sweeps (all asserted in `verify.py`):

| Setting (`Our Asym q=2.84`, $T_c=1.60\,^\circ\text{C}$) | `varorb` ($\ge 0.5\,\text{m}$) | Combined ($\ge 0.5\,\text{m}$) | `varorb` ($\ge 1.5\,\text{m}$) | Combined ($\ge 1.5\,\text{m}$) |
| :--- | :---: | :---: | :---: | :---: |
| **No ramp (`A = 0.00 °C`, raw global $\Delta T$)** | **67/84** (`17 FN`) | **151/168 (89.9%)** | **76/84** (`8 FN`) | **156/168 (92.9%)** |
| Added sine ramp `A = 0.50 °C` | 76/84 (`8 FN`) | 160/168 (95.2%) | 83/84 (`1 FP`) | 163/168 (97.0%) |
| **Added sine ramp `A = 0.75 °C`** | **80/84** (`4 FN`) | **164/168 (97.6%)** | 79/84 (`5 FP`) | 159/168 (94.6%) |
| Added sine ramp `A = 1.00 °C` | 84/84 (`0 FP, 0 FN`) | 168/168 (100.0%; `166/168` at $\ge 0.45\,\text{m}$) | **75/84** (`9 FP`) | **155/168 (92.3%)** |
| **Added sine ramp `A = 1.25 °C`** | **80/84** (`4 FP`) | **164/168 (97.6%)** | 71/84 (`13 FP`) | 151/168 (89.9%) |
| Added sine ramp `A = 1.50 °C` | 76/84 (`8 FP`) | 160/168 (95.2%) | 67/84 (`17 FP`) | 147/168 (87.5%) |
| Added linear 0–8 kyr ramp (`A = 1.00 °C`) | 82/84 (`2 FN`) | 166/168 (98.8%) | 77/84 (`7 FP`) | 157/168 (93.5%) |
| Added constant shift (`A = 1.00 °C`) | 76/84 (`8 FP`) | 160/168 (95.2%) | 67/84 (`17 FP`) | 147/168 (87.5%) |

---

## Request 2 — Strict Separation of Irreversible Commitment vs. Transient and Finite-Time Loss Boundaries

> *Reviewer request:* "Please limit the commitment-boundary and validation claims to tests that separate recovery from committed loss, and relabel the others as transient or finite-time loss boundaries: the PISM fit classifies peak transient loss of at least 4 m (including cases you describe as regrowing) and the Willeit test classifies loss of at least 0.5 m at 10 kyr."

- **What changed:**
  - **Old:** Headlined *"Direct Calibration and Zero-Refit Out-of-Sample Validation on 708 Published 3D Greenland Overshoot/SSP Simulations"* and grouped Yelmo irreversible, Yelmo transient, PISM-dEBM, and Willeit 10-kyr tests under *"commitment boundary"* validation claims.
  - **New:** Replaced with an explicit three-category boundary taxonomy enforced across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison`, and all `verify.py` section headers and assertions:
    1. **Validated Irreversible Commitment Boundary (ONLY Bochow Yelmo-REMBO irreversible band, $N = 164$, $T_{\mathrm{conv,JJA}} \in [1.0, 1.3]\,^\circ\text{C}$):** Explicitly audited and asserted in `verify.py` (`0` regrowing among collapsed runs; recovered `122` runs end at $V_{\mathrm{final}} \in [5.96, 7.06]\,\text{m}$; committed collapse `42/164` active/complete or `40/164` strict $V_{\mathrm{final}} < 3.5\,\text{m}$). Commitment-validation claims (`160/164` / `161/164`, LOO-CV `96.34–98.17%`, RMSE `0.298–0.342 °C`) and commitment envelopes (Table G1A(i), $T_{\mathrm{post}} = 1.40, 1.50\,^\circ\text{C}$) are strictly restricted to this dataset.
    2. **Peak Transient Loss Boundaries (explicitly NOT commitment):**
       - *Bochow Yelmo-REMBO full subcritical set ($N = 246$, $\mathrm{SLR}_{\max} \ge 3.5\,\text{m}$):* Audited and asserted that all `13/13` runs reaching $\mathrm{SLR}_{\max} \ge 3.5\,\text{m}$ at $T_{\mathrm{conv,JJA}} \in \{0.0, 0.5\}\,^\circ\text{C}$ regrow; Table G1A(ii) ($T_{\mathrm{post}} = 0.50, 1.00\,^\circ\text{C}$) explicitly separated and relabeled.
       - *Bochow PISM-dEBM ($N = 294$, $\mathrm{SLR}_{\max} \ge 4.0\,\text{m}$):* Audited and asserted in `verify.py` that **`40/41` runs** reaching $\mathrm{SLR}_{\max} \ge 4.0\,\text{m}$ regrow to $V_{\mathrm{final}} \in [4.97, 7.59]\,\text{m}$ (only `1/41` ends below `4.0 m`, at `3.41 m`); relabeled everywhere (including Table G1B, Table V1, summary table) as a **peak transient loss ($\ge 4.0\,\text{m}$) boundary**.
    3. **10-kyr Finite-Time Ice-Loss Boundary (explicitly NOT proven asymptotic commitment):**
       - *Willeit et al. (2026) (`fixorb` $N=84$ zero-refit + `varorb` $N=84$ sensitivity):* Relabeled everywhere as classifying **10-kyr finite-time ice loss (`SLR_10k >= 0.5 m` and `>= 1.5 m`)**, noting that simulations stop at `10 kyr` and that the 4 borderline `fixorb` runs in `[0.551, 0.648] m` still retain $V_{10\mathrm{k}} = 7.06\text{–}7.11\,\text{m}$.

---

## Request 3 — WAIS Durations as Untested Extrapolations & Non-Monotonic GIA Viscosity Shift

> *Reviewer request:* "Please present the West Antarctic durations as untested extrapolations (no overshoot run tests them, their time scale rests on equating a half-loss time with the normal-form blow-up time, and Mathiot et al. ran only one 55-year perturbation, so it does not confirm the 19 to 49 year values), and correct the claim of a monotonic GIA shift, since your values are 2.32, 3.12 and 2.84 K for 1e21, 1e20 and 1e19 Pa s."

- **What changed — WAIS untested extrapolations:**
  - **Old:** Presented WAIS durations in Tables W1–W2 and the summary table alongside validated Greenland bounds, claimed that `19–49 yr` at $P = 6.0\,^\circ\text{C}$ was *"independently matching Mathiot et al., 2026's observed commitment under a 55-yr SSP5-8.5 ... perturbation"*, and included a `verify.py` assertion (`assert vals[0] < 55.0 and vals[2] < 55.0`) labeled *"Zero-free-parameter consistency with Mathiot et al. (2026)"*.
  - **New:**
    - Relabeled all WAIS overshoot durations everywhere (summary table, `## Result`, `## Which open part`, `## Derivation` §4, Tables W1–W3, `## Comparison`, `verify.py`) strictly as **untested reduced-order extrapolations**.
    - Explicitly stated that **no 3D WAIS overshoot run tests them**, that their timescale rests on an ad hoc anchoring equating constant-forcing $t_{50}(+2.0\,\text{K})$ (from Winkelmann's pre-warmed `equi_2.0K_*` runs) with the saddle-node normal-form blow-up time $t_{\mathrm{blow}}(2.0\,\text{K})$, and that **Mathiot et al. (2026) ran only a single 55-year abrupt ~2300 SSP5-8.5 perturbation (which does NOT confirm the 19–49 yr values)** — removing the old Mathiot confirmation claim and assertion.
    - Added **Table W3** in both `SOLUTION.md` and `verify.py` sweeping the timescale-mapping factor $\gamma = t_{\mathrm{blow}}(2\,\text{K})/t_{50} \in \{0.50, 1.00, t_{90}/t_{50} = 2.66\}$ for `ppq=0.25`:
      - Old: only $\gamma = 1.0$ (`19–49 yr` at $P = 6.0\,^\circ\text{C}$, $T_{\mathrm{post}} = 0.5\,^\circ\text{C}$).
      - New: explicitly shows `P = 6.0 °C` scale-free 1D durations (`boxcar..tri_sym`) shift linearly from **`19–47 yr`** ($\gamma=1.00$) to **`10–23 yr`** ($\gamma=0.50$) and **`51–124 yr`** ($\gamma=2.66$; fixed-50-yr-ramp `exp_tail` gives `19–49 yr` at $\gamma=1.00$ and `51–173 yr` at $\gamma=2.66$, while at $\gamma=0.50$ the 50-yr warming ramp alone already commits before cooling starts, `<42 yr`), while 2D coupled ocean–ice durations shift from **`24–43 yr`** ($\gamma=1.00$) to **`17–30 yr`** ($\gamma=0.50$) and **`42–80 yr`** ($\gamma=2.66$).
- **What changed — Non-monotonic GIA viscosity shift:**
  - **Old (`SOLUTION.md` line 142):** Claimed `T(2 m loss)` *"shifts monotonically with viscoelastic rebound"* and listed `2.32 K` ($10^{21}$), `2.84 K` ($10^{19}$), `3.12 K` ($10^{20}$) out of physical viscosity order.
  - **New (`SOLUTION.md` `## Result`, `## Which open part`, `## Derivation` §2 & §4, `## Verification`, `## Comparison`; `verify.py` Section 3.2):** Corrected everywhere to report the **non-monotonic** shift across decreasing upper-mantle viscosity ($10^{21} \to 10^{20} \to 10^{19}\,\text{Pa s}$):
    - `T(2 m loss)`: **`2.32 K -> 3.12 K -> 2.84 K`** (with `trans_elastic` at `1.64 K`).
    - Peak $-dV/dT$: **`2.32 K` (`8.58 m/K`) `-> 3.04 K` (`8.87 m/K`) `-> 1.80 K` (`4.16 m/K`, broadened)** (with `trans_elastic` at `1.44 K`, `7.96 m/K`).
    - Added explicit non-monotonic assertions in `verify.py` Section 3.2 (`1.64 < 2.32 < 2.84 < 3.12 K`) and contrasted this 3D non-monotonic behavior with the monotonic single-mode 2D GIA ODE of Theorem 4b.

---

## Additional Verification & Citation Hygiene Improvements
- Re-verified every cited source directly from downloaded files and removed two unverified phrases from the previous text (*"Top Priority #1 in the 27-author review of Ritchie et al. (2026)"* replaced with Ritchie et al., 2026's actual call for testing saddle-node overshoot scaling and emulators; *"regularized Coulomb $q_{\mathrm{slide}} \approx 0.2$ in Swierczek-Jereczek et al., 2026"* replaced with qualitative citation of regularized Coulomb sliding in Swierczek-Jereczek et al., 2026).
- Updated status of earlier Physics Commons submission `#8625` to reflect both review rounds (`8094668807` and `8122600177`).
- Verified standalone execution of `verify.py` from `/tmp` with `python3 -W error` (Python 3 stdlib + `numpy` + `scipy` only, zero network/file I/O, SHA-256 verified payload, `94.80 s`, `58` assertions, exit code `0`).
