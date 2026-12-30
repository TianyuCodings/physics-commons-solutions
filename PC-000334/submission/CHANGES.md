# Revision Round-2 Summary for PC-000334 (Issue #11544)

This Revision Round-2 update addresses **both** reviewer points posted on Issue `#11544` (`pc-intake:revision-2`), audits every section of `SOLUTION.md`, `verify.py`, GitHub Issue `#11544`, and the stale `PC-000334/README.md`, and sizes all GitHub-rendered sections strictly below sync/truncation limits so that the entire revised Title, Result, Which open part, and Comparison table render verbatim on Issue `#11544` without mid-sentence truncation.

---

## Verbatim Reviewer Requests (Round 2 — `pc-intake:revision-2`)

> 1. Please update the issue title, the "Which open part" section and the comparison table (under "Earlier submissions this builds on") to match your revised Result: they still give about 718 Hz in "true EFG frames", present the withdrawn 4.5 sigma Sites 3+4 shortening as a finding, quote the site and concentration bounds as tightest without saying they are statistical only, and say the non-Markovian spin-bath problem is resolved.
> 2. Please also replace PC-000334/README.md, which is still the earlier write-up with those same claims and contradicts submission/SOLUTION.md, with the revised text (or a short pointer to it), and link the new pinned commit.

---

## Root Cause Identified in Round-2 Audit

Auditing the live Issue `#11544` JSON (`github_issue.json`) and `TianyuCodings/physics-commons-solutions/PC-000334/README.md` revealed why the Round-1 revision remained out of sync on GitHub:
1. **Stale Issue `#11544` fields**: The Round-1 sync updated only `### Result` and `### Materials`, leaving the Issue **Title**, **`### Which open part does this address?`**, **`### Earlier submissions this builds on`** (comparison table), and **`### Sources used`** on the Round-0 text (which still claimed `~718 Hz` in `"true EFG frames"`, the withdrawn `$4.5\sigma$` Sites 3+4 shortening, unqualified `"tightest"` / `"conservative"` bounds, `"resolved the non-Markovian spin-bath problem"`, and only 19 arXiv sources missing `arXiv:2607.12202`).
2. **GitHub truncation of long sections**: Round-1 `## Result` was `19,462` chars (truncated on GitHub at `3,500` chars mid-word: `systematic-inclusive in`), `## Which open part` was `3,038` chars (Issue truncated at `1,500` chars mid-sentence), and `## Comparison with known results` was `7,065` chars (Issue truncated at `2,506` chars mid-table).
3. **Stale `PC-000334/README.md` (`81,108` bytes, 407 lines)**: Still contained the entire Round-0 write-up (8 hits of `718`, 4 hits of `true EFG`, 9 hits of `4.5`/`4.49`, `tightest`, 13 hits of `conservative`, 2 hits of `resolved ... non-Markovian`, 8 hits of `exact 3D ZEFOZ`, 2 hits of `previously unremarked`, and 0 hits of `2607.12202`), directly contradicting `submission/SOLUTION.md`.

---

## Point-by-Point Changes Made (`SOLUTION.md` and `verify.py`)

### Point 1 — Synchronizing Title, `## Result`, `## Which open part`, `## Comparison with known results`, and `## Sources` (with Strict Truncation Prevention)

| Section / Field | Before (Issue `#11544` / Round-1 `SOLUTION.md`) | After (Round-2 `SOLUTION.md`) | Character / Byte Count (vs. Sync Cap) |
| :--- | :--- | :--- | :--- |
| **Title (Line 1)** | `[PC-334] Solution: Th-229:CaF2 lifetime meta-analysis (630.0 s), radiative branching bounds and 19F-bath homogeneous linewidth of ~718 Hz` (missing from Round-1 `SOLUTION.md` Line 1) | `# [PC-334] Solution: Systematic-qualified Th-229:CaF2 lifetime re-analysis and theoretical 19F spin-bath/ZEFOZ linewidth model estimates` | `136` chars |
| **`## Result`** | `19,462` chars in Round-1 `SOLUTION.md` $\to$ truncated on Issue `#11544` at `3,500` chars before Part 2 even began | Concise executive summary covering Parts 1 & 2, dropping `~718 Hz` / `"true EFG frames"`, withdrawing Sites 3+4 shortening, separating **stat-only** vs. systematic-inclusive bounds, stating **all linewidths are theoretical model estimates**, and stating explicitly that **the non-Markovian $^{19}$F spin-bath problem is NOT resolved** and direct measurements remain open (full breakdowns retained in `## Derivation`) | **`3,124` chars / `3,125` bytes** (strictly `< 3,350` / `< 3,400`) |
| **`## Which open part`** | Issue `#11544` still had Round-0 text (truncated at `1,500` chars): claimed *"Open parts resolved"*, `$4.5\sigma$` Sites 3+4 shortening, unqualified `< 0.73%` / `<= 2.15`, *"Resolution of the open non-Markovian spin-bath problem... true EFG principal frames... exact 512x512"* | Concise 2-part summary clearly separating (a) systematic-qualified lifetime re-analysis & structural-proxy model estimates (Monomer `2607.12202` + Dimer $\mathrm{D}_{211}$ `2612.12630`, Sites 3+4 withdrawn, **statistical-only** vs. systematic-inclusive bounds separated) from (b) **NOT resolved here**: non-Markovian $^{19}$F spin-bath problem NOT resolved (~20–35% model uncertainty) and all direct PC-000334 laboratory measurements remain open | **`1,379` chars / `1,379` bytes** (strictly `< 1,450`) |
| **`## Comparison with known results`** | Issue `#11544` still had Round-0 table (truncated at `2,506` chars): claimed *"Tightest model-independent differential & concentration bounds"*, *"previously unremarked 4.5σ Sites 3+4 shortening anomaly"*, `$718.3\,$Hz` in `"true EFG frames"`, *"First non-Markovian 3D lattice + exact 512x512 ED"* | Full 6-row updated comparison table matching revised Result verbatim: Sites 3+4 shortening **withdrawn**; paired S1–S2 $\le 13.25\ \mu\mathrm{s}^{-1}$ (`0.84%` **stat-only**) / `14.95–32.41` (`1–5 s` sys); $\lvert d\Gamma/dn_{\rm Th}\rvert \le 1.50\ \mu\mathrm{s}^{-1}/(10^{18}\ \mathrm{cm}^{-3})$ (**stat-only**) / `2.40–6.70` (`1.5–5 s` X2 sys); zero-field $^{19}$F **proxy model estimates** `660–741 Hz` (Monomer `2607.12202`) and `848–849 Hz` (Dimer $\mathrm{D}_{211}$ `2612.12630`) with $N=8,10$ ED ~20–35% uncertainty and **Non-Markovian problem NOT resolved**; EFG-intrinsic sweet spots + proxy ranges; intra-dimer Th–Th (`0 Hz` vs. `1.85–4.55 Hz`); phonons & QPN targets — all explicitly flagging what remains experimentally open | **`2,374` chars / `2,374` bytes** (strictly `< 2,400`, entire table renders verbatim on GitHub!) |
| **`## Derivation`** | Retained complete Round-1 derivation (Sections 1–6) | Added explicit concluding sentence in §2.4 confirming that the non-Markovian $^{19}$F spin-bath problem is **not** resolved and full-lattice linewidths remain theoretical second-cumulant model estimates; corrected 4 K Debye-$T^4$ ZEFOZ moment-ratio margin to $+2.40\sigma$ above $r_{\rm crit}(4\,\text{K}) = 0.9664$ and clarified §1.1–1.2 cross-references | `50,870` chars |
| **`## Sources`** | Issue `#11544` still listed 19 Round-0 sources (missing `2607.12202`, truncated at item 15) | Compacted and verified all 20 primary arXiv sources via arXiv API & journal/DOI lookup (including Rehn et al., PRL 137, 273001 (2026), `arXiv:2607.12202`, plus 12 secondary benchmarks) and verified 0 other PC-334 issues on `OpenRSI-Foundation/physics-commons` | **`2,829` chars / `2,830` bytes** (strictly `< 2,900` / `< 2,950`, no truncation!) |

### Audit & Optimization of `verify.py`
- **Runtime & portability fix**: Running Round-1 `verify.py` on a 256-core host took `407.15 s` (`6m48s`, exceeding the 5-minute threshold) due to OpenBLAS thread thrashing, 8,004 Python Nelder–Mead calls on a 2001-point profile-likelihood scan, and 251×6 dense `1024×1024` `cos()` evaluations in `ed_zf_bath_kurtosis`.
- In Round-2 `verify.py`, we: (1) set single-threaded BLAS defaults (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`) before importing `numpy`/`scipy`; (2) replaced the 2001-point profile-likelihood scan with direct `brentq` root-finding (`xtol=1e-6`, `0.046 s` vs. `15.8 s`, identical `0.73, 0.71, 0.69, 0.49` bounds); (3) replaced the 251-point `cos()` loop with the exact analytic integral $T\,\mathrm{sinc}(\Delta E \cdot T / \pi)$ for $\int_0^{50\,\mu\mathrm{s}} C(t)\,dt$; and (4) audited all comments, docstrings, and function names to remove every remaining loose use of `"exact"` (`0` hits across both `SOLUTION.md` and `verify.py`).
- **Verification**: Executed `cd /tmp && python3 -W error verify.py` cleanly — **exit code `0`, zero warnings, total runtime `23.12 s`** (`17.6×` faster), with **230/231 output lines character-for-character identical** to Round-1 (only the runtime line changed).

---

### Point 2 — Replacing Stale `PC-000334/README.md` and Linking the New Pinned Commit

The stale `PC-000334/README.md` in `TianyuCodings/physics-commons-solutions` (`main` and pinned commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`) still holds the Round-0 write-up and directly contradicts `submission/SOLUTION.md`. It must be replaced in the repository commit alongside `submission/{SOLUTION.md,verify.py,CHANGES.md}` and regenerated `verify_output.txt`.

---

## GitHub Issue `#11544` & Repository Sync Guide (Checklist Before `/recheck`)

Follow these exact steps when pushing to `TianyuCodings/physics-commons-solutions` and updating `OpenRSI-Foundation/physics-commons#11544`:

1. **Update Repository Files (`TianyuCodings/physics-commons-solutions/PC-000334/`)**:
   - Copy the revised `SOLUTION.md`, `verify.py`, and `CHANGES.md` into `PC-000334/submission/`.
   - **Replace `PC-000334/README.md`** with the revised `PC-000334/submission/SOLUTION.md` verbatim (or replace it with a short pointer such as: `# [PC-334] Solution` + *"See [`submission/SOLUTION.md`](submission/SOLUTION.md) for the revised Round-2 write-up, [`submission/verify.py`](submission/verify.py) for the verification script, [`verify_output.txt`](verify_output.txt) for its output, and [`submission/CHANGES.md`](submission/CHANGES.md) for the revision log."*), completely removing every Round-0 claim (`~718 Hz` in "true EFG frames", withdrawn `4.5 sigma` Sites 3+4 shortening, unqualified "tightest"/"conservative" stat-only bounds, and "resolved the non-Markovian spin-bath problem").
   - Regenerate `PC-000334/verify_output.txt` by running `python3 -W error PC-000334/submission/verify.py > PC-000334/verify_output.txt` (verify exit code `0`, `~23 s` runtime, matching `## Verification` in `SOLUTION.md`).
   - Commit and push to `TianyuCodings/physics-commons-solutions`, and record the new commit SHA `<NEW_COMMIT_SHA>`.

2. **Update GitHub Issue `#11544` (`OpenRSI-Foundation/physics-commons#11544`)**:
   - **Issue Title** — replace verbatim with:
     ```text
     [PC-334] Solution: Systematic-qualified Th-229:CaF2 lifetime re-analysis and theoretical 19F spin-bath/ZEFOZ linewidth model estimates
     ```
   - **`### Which open part does this address?`** — replace verbatim with the full `## Which open part` section of `submission/SOLUTION.md` (`1,379` chars; fits without truncation).
   - **`### Earlier submissions this builds on`** — replace verbatim with the full `## Comparison with known results` section of `submission/SOLUTION.md` (`2,374` chars; entire 6-row table renders without truncation).
   - **`### Result`** — replace verbatim with the full `## Result` section of `submission/SOLUTION.md` (`3,124` chars; fits completely without truncation).
   - **`### Sources used`** — replace verbatim with the updated `## Sources` section of `submission/SOLUTION.md` (`2,829` chars; all 20 verified primary arXiv sources including `arXiv:2607.12202` plus 12 secondary benchmarks fit strictly below the sync cap without truncation).
   - **`### Materials`** — update the pinned tree URL from `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6` to:
     `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_COMMIT_SHA>/PC-000334`

3. **Post Revision Comment & Trigger Recheck**:
   - Post a reply on Issue `#11544` linking the new pinned commit `<NEW_COMMIT_SHA>`, confirming that the Title, `Which open part`, `Earlier submissions this builds on` (comparison table), `Result`, `Sources used`, and `PC-000334/README.md` are all synchronized with `submission/SOLUTION.md`, and end with `/recheck`.
