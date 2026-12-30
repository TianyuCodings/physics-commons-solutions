# Revision Summary for Physics Commons PC-001265 (Issue #11411 — Revision Round 2)

This Round-2 revision addresses all three reviewer requests posted in [Issue #11411, Comment 4](https://github.com/OpenRSI-Foundation/physics-commons/issues/11411) (`<!-- pc-intake:revision-2 -->`), updating `README.md`, `SOLUTION.md`, `verify.py`, and the exact GitHub issue metadata (Title, `Which open part`, and `Result`).

---

## Ready-to-Apply GitHub Issue #11411 Updates

- **Revised Issue Title (159 chars):**
  `[PC-1265] Solution: CNS dipole moment under matched filters: PINT all-material 58–81 ZAm² (1.0–1.4× 0–66 Ma), Borok–Munich (no RSE≤5%) 53–59 ZAm² (0.84–1.04×)`
- **Revised `### Which open part does this address?`:** Exact body of `## Which open part` in `SOLUTION.md` (1,425 chars; presents the whole-rock vs. non-whole-rock contrast explicitly as tentative and cluster-limited, noting the `0.88×` baked-sediment result under `Prio` vs. 5–66 Ma and the single-crystal dependence).
- **Revised `### Result`:** Exact body of `## Result` in `SOLUTION.md` (**3,085 chars** — cleanly below Issue #11411's 3,500-char truncation cap, never cut off).
- **Revised `### Sources used`:** Exact body of `## Sources` in `SOLUTION.md` (**2,900 chars** — cleanly below Issue #11411's 3,000-char truncation cap).

---

## Point 1: Synchronize `PC-001265/README.md` With the Revised `SOLUTION.md`

**Reviewer Request:**
> 1. Please update or replace PC-001265/README.md in the linked materials so that it matches the revised SOLUTION.md, because it still states that the single-crystal offset is seen within the reversing Cenozoic, that the rise from QPI>=3 to QPI>=5 is due solely to single crystals, and that both CNS populations have zero intercepts.

**Changes Made:**
- Replaced the stale Rev. 0 `PC-001265/README.md` completely with a new `README.md` generated directly from the revised Round-2 `SOLUTION.md` so all seven core sections (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`) match `SOLUTION.md` **byte-for-byte**, headed by the corrected issue title.
- Verified via automated audit (`audit_docs.py`) that **zero** stale Rev. 0 statements remain in either `README.md` or `SOLUTION.md`:
  - Removed the claim that the $1.90\text{–}2.61\times$ single-crystal offset is seen within the reversing Cenozoic (replaced with the complete single-crystal coverage table and Split-SC / No-SC LMM showing $0/0\text{c}$ Cenozoic SC under PINT $Q_{\text{PI},\text{noSTAT}} \ge 4$ and BM `RSE<=5%`, and only $C=1$ Paleocene study `REF 510`/`245` at $1.13\text{–}1.22\times$ WR under PINT `Prio`/`QPI>=3`).
  - Removed the claim that the $Q_{\text{PI}} \ge 3 \to 5$ CNS rise is due solely to single crystals (replaced with the full material-by-material decomposition showing the `no-SC` CNS site mean still rises from **$59.5 \to 65.2\,\text{ZAm}^2$** via `QSTAT` volcanic-glass inflation and whole-rock attrition).
  - Removed the claim that both CNS populations have zero GAD intercepts ($p \ge 0.116$) (replaced with the complete 25-subset GAD $B = g\,a(I)$ audit documenting `PINT QnoS4 CNS_nonSC` $N=85, C=13$ with intercept $+16.7 \pm 8.0\,\mu\text{T}$ [$p=0.040$] and $R=+0.165$ [$p=0.130$], the 19 `IN+BS` sites with $R=+0.024$ [$p=0.923$] and intercept $+33.4 \pm 14.9\,\mu\text{T}$ [$p=0.039$], 51 missing-inclination sites including all 39 volcanic glasses, and `BM N>=5, RSE<=10% WR` negative intercept $-34.9 \pm 14.8\,\mu\text{T}$ [$p=0.027$]).

---

## Point 2: Correct the Issue Title to Distinguish PINT All-Material vs. Borok–Munich (Without `RSE <= 5%`)

**Reviewer Request:**
> 2. Please correct the issue title so that 58-81 ZAm2 and 1.0-1.4x are labelled as PINT all-material results, or widen them to cover Borok-Munich, where your output without the RSE<=5% filter gives about 53-59 ZAm2 and 0.84-1.04x relative to 0-66 Ma.

**Changes Made:**
- **Before (Issue #11411 title):**
  `[PC-1265] Solution: CNS dipole moment from PINT v8.2.0 and Borok–Munich under matched filters: 58–81 ZAm², 1.0–1.4× the 0–66 Ma Cenozoic, most CIs including 1`
- **After (corrected title, recorded at the top of `README.md` and above):**
  `[PC-1265] Solution: CNS dipole moment under matched filters: PINT all-material 58–81 ZAm² (1.0–1.4× 0–66 Ma), Borok–Munich (no RSE≤5%) 53–59 ZAm² (0.84–1.04×)`
- Explicitly labels `58–81 ZAm²` (`58.1–81.4 ZAm²`) and `1.0–1.4×` (`1.01–1.43×` vs. 0–66 Ma, all 12 95% CIs including `1.0`) as **PINT all-material** results AND states the exact **Borok–Munich (without `RSE <= 5%`)** all-material results: **`53–59 ZAm²`** (`52.6–59.1 ZAm²`: cluster `52.9–56.5`, 5-Myr bin `52.6–59.1`) and **`0.84–1.04×`** relative to 0–66 Ma (cluster `0.86–0.96×`, 5-Myr bin `0.84–1.04×`; all 8 95% CIs including `1.0`), as well as the `no-SC` Borok–Munich drop to `45–50 ZAm²` (`45.4–50.4`, `0.75–0.97×`).
- Added a dedicated Borok–Munich declustered summary table (with exact CNS 95% CIs) in `SOLUTION.md` (`## Derivation` §4.2) and `README.md`, and added explicit formal `assert` checks in `verify.py` (Section E, Check #7) verifying both the PINT all-material (`58.1–81.4 ZAm²`, `1.01–1.43×`, all 12 CIs incl. 1) and Borok–Munich without `RSE <= 5%` (`52.6–59.1 ZAm²`, `0.84–1.04×`, all 8 CIs incl. 1; `no-SC` `45.4–50.4 ZAm²`, `0.75–0.97×`) bounds directly.

---

## Point 3: Present WR vs. Non-WR Contrast as Tentative in Issue Text & Shorten `## Result` to Prevent Truncation

**Reviewer Request:**
> 3. Please update the issue text to present the whole-rock versus non-whole-rock contrast as tentative (your table gives 0.88x for baked sediments under Prio against 5-66 Ma, outside the stated 1.1-2.1), and shorten the Result field so it is not cut off and states that the all-material excess depends strongly on the single-crystal sites.

**Changes Made:**
1. **Updated `## Which open part` and `## Result` to present the WR vs. non-WR contrast explicitly as tentative:**
   - **Before (Issue #11411 `### Which open part`):** Stated unconditionally that *"whole-rock lavas (CNS/Cenozoic 0.63–0.91 within material) and glasses, single crystals and baked sediments (1.1–2.1) disagree"*, omitting both cluster sparsity and sub-1.0 non-WR exceptions.
   - **After (`SOLUTION.md` & `README.md`, `## Result`, `## Which open part`, `## Derivation` §3.3):** Explicitly presents the whole-rock vs. non-whole-rock contrast as **tentative and cluster-limited**, removing the unqualifed `1.1–2.1` range and explicitly noting that: (i) glass, single-crystal, and baked-sediment ratios rest on only $C = 1\text{–}3$ CNS and $C = 0\text{–}4$ Cenozoic clusters; (ii) **baked sediments under `Prio` give `0.88×` vs. 5–66 Ma** ($7/2\text{c}$ vs. $1/1\text{c}$; BM `T+ N>=5` gives `0.94×`, $5/2\text{c}$ vs. $1/1\text{c}$); (iii) intrusives give `0.87–0.89×` in PINT `QPI >= 3` and `0.38–0.50×` in Borok–Munich `T+`; and (iv) Borok–Munich shows no significant `CNS × non-WR` interaction without `RSE <= 5%` ($p = 0.19\text{–}0.57$).
2. **Shortened `## Result` so it will never be truncated on GitHub Issue #11411 (3,500-char cap):**
   - **Before (Rev. 1 `SOLUTION.md`):** `## Result` was **14,501 characters** and began with an 18-row table, causing GitHub Issue #11411's `### Result` field to truncate mid-table at exactly **3,500 characters** (`... | **53.8** [48.3, 61.7`), cutting off all ratio rows, Borok–Munich results, and the single-crystal dependence statement.
   - **After (Rev. 2 `SOLUTION.md` & `README.md`):** `## Result` is shortened to **3,085 characters** (415 chars below the 3,500-char limit), presenting right up front:
     - PINT all-material bounds (`58–81 ZAm²`, `1.0–1.4×` vs. 0–66 Ma, all 12 CIs incl. 1),
     - Borok–Munich `T+` without `RSE <= 5%` (`53–59 ZAm²`, `0.84–1.04×` vs. 0–66 Ma, all 8 CIs incl. 1),
     - Explicit statement and compact 4-row table showing that **PINT's all-material excess depends strongly on the 16–17 CNS single-crystal sites ($C=3$ clusters)**, dropping without them (`no-SC`) to `50–67 ZAm²` and **`0.92–1.04×` (cluster) / `1.13–1.19×` (5-Myr bin)** (CR-Sens `0.87–0.99×` / `1.06–1.12×`, all CIs spanning 1.0) in PINT and `45–50 ZAm²` (`0.76–0.87×` / `0.75–0.97×`) in Borok–Munich,
     - The tentative WR vs. non-WR caveat citing `0.88×` for baked sediments under `Prio` vs. 5–66 Ma, and
     - All four methodological diagnoses.
   - The full 18-row PINT Nominal/CR-Sens table and full 10-row Borok–Munich table are preserved intact in `## Derivation` §4 so zero quantitative detail is lost. `## Sources` was also tightened from 4,511 to **2,900 characters** (below Issue #11411's 3,000-char `### Sources used` cap) so all 9 citations display without truncation (with full verified Kulakov et al. 2019 title).

---

## Verification Status

`python3 -I verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls) reproduces every number and table in `SOLUTION.md`, `README.md`, and `CHANGES.md` and passes all formal assertions in **25.89 s** (exit code `0`).
