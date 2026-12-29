# Revision Summary for PC-000095 (Issue #11853)

This revision addresses both reviewer requests on issue `#11853` in full across `/workspace/submission/PC-000095/SOLUTION.md` and `/workspace/submission/PC-000095/verify.py`, and trims `## Sources` to only sources directly opened and verified during this revision.

---

## Reviewer Request 1: Correct the first-pass test (EPOXI II & III repeat passes) and all dependent subsets, tables, text, and assertions

- **Root error identified**: Confirmed directly from the NASA/JPL Horizons mission record for NAIF ID `-140` (Deep Impact Flyby / EPOXI) that **EPOXI I (2007-12-31)**, **EPOXI II (2008-12-29)**, and **EPOXI III (2010-06-27)** are three Earth flybys of the **same** spacecraft. Previously, `verify.py` flagged `is_repeat = False` for EPOXI II and EPOXI III and excluded only Galileo II, Rosetta II, and Rosetta III from the first-pass subsets.
- **Correction adopted**: Adopted the strict, pre-specified spacecraft-level first-pass exclusion rule as the primary analysis—excluding **all 5 repeat Earth passes** (`Galileo II`, `Rosetta II`, `Rosetta III`, `EPOXI II`, `EPOXI III`) programmatically via `is_repeat` in `EARTH_CATALOG`—so there are **10 first-pass Earth flybys** (`4` positive vs `6` non-positive). Added a transparent caveat in Sec. 3.3 noting why we do not adopt a post-hoc "post-intense-dayside" exclusion rule (which would keep distant EPOXI II/III and give $N=12$, $p=1/495$).
- **Updated numbers (old vs. new)** across `## Result`, `## Claim`, `## Derivation` (Sec. 3.2–3.3), `## Verification`, `## Comparison with known results`, and `verify.py` (`[3C]` & `[3D]` assertions):

| Subset / Quantity | Previous (misclassified EPOXI II/III) | Revised (all 5 repeat passes excluded) |
|---|---|---|
| `EARTH_CATALOG` `is_repeat` flags for EPOXI II & III | `False`, `False` | **`True`, `True`** |
| Table `[3C]` class labels for EPOXI I / II / III | `DISTANT` / `DISTANT` / `DISTANT` | **`DISTANT-1st` / `REPEAT (dist)` / `REPEAT (dist)`** |
| **All first-pass Earth flybys** | 12 flybys: `[[4,0],[0,8]]`, Fisher 1-sided $p = 1/495 = 0.0020$, MW $p = 0.0020$, Spearman $\rho = +0.806\ (p = 0.0015)$ | **10 flybys: `[[4,0],[0,6]]`, Fisher 1-sided $p = 1/210 = 0.0048$, Fisher 2-sided $p = 0.0048$, MW $p = 0.0048$, Spearman $\rho = +0.850\ (p = 0.0018)$** |
| **Clean first-pass (excl. Cassini RCS)** | 11 flybys: `[[4,0],[0,7]]`, Fisher 1-sided $p = 1/330 = 0.0030$, MW $p = 0.0030$, Spearman $\rho = +0.744\ (p = 0.0087)$ | **9 flybys: `[[4,0],[0,5]]`, Fisher 1-sided $p = 1/126 = 0.0079$, Fisher 2-sided $p = 0.0079$, MW $p = 0.0079$, Spearman $\rho = +0.792\ (p = 0.0109)$** |
| **First-pass excl. JUICE I** | 11 flybys: `[[3,0],[0,8]]`, Fisher 1-sided $p = 1/165 = 0.0061$, MW $p = 0.0061$, Spearman $\rho = +0.773\ (p = 0.0052)$ | **9 flybys: `[[3,0],[0,6]]`, Fisher 1-sided $p = 1/84 = 0.0119$, Fisher 2-sided $p = 0.0119$, MW $p = 0.0119$, Spearman $\rho = +0.844\ (p = 0.0042)$** |
| First-pass with $h_p < 15{,}000\text{ km}$ | 9 flybys: `[[4,0],[0,5]]`, $p = 1/126 = 0.0079$ | Unchanged (EPOXI II/III already $>15{,}000\text{ km}$): 9 flybys, $p = 1/126 = 0.0079$ |
| Close first-pass with $h_p < 7{,}000\text{ km}$ | 8 flybys: `[[4,0],[0,4]]`, 1-sided $p = 1/70 = 0.0143$ | Unchanged: 8 flybys, 1-sided $p = 1/70 = 0.0143$ |
| `verify.py` assertions | Asserted `1/495` and `1/165` | Asserts `len(first_10) == 10`, exact repeat set, `1/210`, `1/126` (excl. Cassini), `1/126` ($<15{,}000\text{ km}$), `1/70`, and `1/84` (excl. JUICE I) |

---

## Reviewer Request 2: Narrow the outgassing result to an untested screening hypothesis, state proxy limits (Rosetta III, OSIRIS-REx, JUICE Earth-2), and state the actual prediction rule

1. **Narrowed claim and framing throughout**:
   - Replaced all claims of *"demonstrated compatibility with the entire 1990–2024 catalog"* and *"validated"* multi-mission outgassing in `## Result`, `## Claim`, `## Which open part`, `## Derivation` (Sec. 3), `## Verification`, and `## Comparison with known results` with an explicitly scoped **untested geometric/radiative screening hypothesis and order-of-magnitude thermodynamic feasibility check** (while preserving the rigorously proved Pillar 1 GR/formula refutations and Pillar 2 Jouannic SRP artifact resolution).
   - Explicitly stated in `## Result`, `## Claim`, and Sec. 3.3 & 3.5 that the anti-Sun-face metric ($E_{\rm alb}$) and the screening thresholds ($E_{\rm alb} > 50\text{ kJ/m}^2$ and $I_{\rm alb,peak} > 50\text{ W/m}^2$) are **in-sample exploratory criteria** formulated on the 1990–2024 historical catalog and **have not been tested on independent out-of-sample data**.
2. **Explicit quantitative analysis of the Rosetta III proxy limitation vs. Hoffmann & Budnik (2026)**:
   - Added a dedicated limitation analysis in `## Result`, `## Claim`, Sec. 3.2, and a programmatic check (`[Proxy Limit Check - Rosetta III]`) in `verify.py` (`[3C]`): our idealized fixed $-\hat{\mathbf{s}}$ proxy assigns Rosetta III $E_{\rm alb} = +86.3\text{ kJ/m}^2$ (exceeding $50\text{ kJ/m}^2$) and peak albedo $117.6\text{ W/m}^2$ (only $1.55\times$ below Rosetta I's $182.7\text{ W/m}^2$), whereas Hoffmann & Budnik (2026, Sec. VI.D, Figs. 8 & 11)'s actual attitude reconstruction shows Rosetta pointed its $+Z$ instrument deck toward Earth during Rosetta II/III, yielding **$>4\times$ less `-X` and `-Z` illumination** than on Rosetta I (`-X` peak $\lesssim 1.7\times 10^{-7}\text{ N/m}^2$ vs $\sim 8\times 10^{-7}\text{ N/m}^2$, `-Z` near zero).
   - Explicitly acknowledged that the un-oriented $-\hat{\mathbf{s}}$ proxy ignores spacecraft-specific attitude slews/science pointing and therefore cannot account for Rosetta III by geometry alone without invoking either repeat-pass volatile depletion or reconstructed attitude quaternions (which are unavailable publicly for NEAR, Galileo I/II, and other historical flybys).
3. **Explicit disclosure of OSIRIS-REx & JUICE Earth-2 exceeding $50\text{ kJ/m}^2$ and explicit statement of the prediction rule**:
   - Explicitly documented in `## Result`, Sec. 3.5, and `verify.py` (`[3G]`, `[Threshold Divergence Check]`) that **OSIRIS-REx** ($E_{\rm alb} = +63.8\text{ kJ/m}^2$, first pass) and **JUICE Earth-2** ($E_{\rm alb} = +64.5\text{ kJ/m}^2$, repeat pass) **both exceed the single $50\text{ kJ/m}^2$ fluence cutoff** because integrating low irradiance over $\pm 3\text{ h}$ on high-altitude passes builds fluence even while surfaces remain cryogenically cold ($T_{\rm MLI} = 137.3\text{ K}$ and $165.9\text{ K}$, suppressing Hertz-Knudsen sublimation flux by $2.08 \times 10^9\times$ and $1.04 \times 10^6\times$ relative to NEAR).
   - Stated the **exact 3-condition joint screening rule actually used for predictions**: predict a prograde outgassing boost only when **(C1)** first Earth pass (`not is_repeat`), **AND (C2)** $E_{\rm alb} > 50\text{ kJ/m}^2$, **AND (C3)** peak anti-Sun irradiance $I_{\rm alb,peak} > 50\text{ W/m}^2$ ($T_{\rm MLI} \gtrsim 200\text{ K}$).
   - Verified programmatically in `verify.py` that adding C3 leaves every historical contingency table across all 15 flybys and all 8 subsets unchanged, and displayed both `C1 & C2` (which flags OSIRIS-REx as `POS`) and `C1 & C2 & C3` (which predicts `NULL` for all 5 unanalyzed flybys, listing the exact failing condition(s) for each) side by side in Table 3.5 and `[3G]`.
   - Noted explicitly that confirming nulls on the 5 unanalyzed flybys tests false-positive suppression (and distinguishes `C1 & C2` vs `C1 & C2 & C3` on OSIRIS-REx), whereas an out-of-sample test of true-positive prediction requires a future independent first-pass, low-altitude dayside night-to-day Earth flyby with reconstructed attitude.

---

## Additional Cleanups
- Trimmed `## Sources` from 21 to 12 entries so that **every listed source** was directly opened and verified during this revision (removed uncited/unopened background papers and explicitly attributed secondary references such as De Filippis et al. 2025, Thompson et al. 2014, and Syndercombe et al. 2025 to opened source `arXiv:2609.23482`).
- Updated `## Comparison with known results` to record issue `#11853` as our own prior submission under revision (`0` independent third-party prior submissions for PC-95).
