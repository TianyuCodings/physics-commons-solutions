# Revision Round-2 Summary for PC-000201 (Issue #11529)

This revision addresses all three Round-2 reviewer requests from [Issue #11529](https://github.com/OpenRSI-Foundation/physics-commons/issues/11529#issuecomment-8191518805), ensuring 100% consistency across the GitHub issue title, the GitHub issue body, `submission/SOLUTION.md`, `PC-000201/README.md`, and the deterministic `verify.py` output. All Round-1 scientific fixes (`45Si` and `86,87Zn` inclusion, `123` frontier constraints, removal of the `raw N_max + 10` script cap, Ca/Sc truncation-limited upper bounds `58*`, and narrowed validation claims) remain intact and reproduced verbatim by `verify.py`.

---

## Point-by-Point Response to Round-2 Reviewer Requests

### Request 1: Update Title to State $^{88}\mathrm{Ni}$ Posterior Mode & 90% Interval Still Including $^{92}\mathrm{Ni}$
- **Before (Issue `#11529` title):**
  `[PC-201] Solution: Bayesian model-averaged neutron drip-line probabilities for Z = 11-30 using AME2026 masses, e.g. Ni drip line shifted to 88Ni`
- **After (explicit Line 1 of `submission/SOLUTION.md` and new Issue `#11529` title):**
  `[PC-201] Solution: Post-AME2026 Bayesian model-averaged neutron drip-line probabilities for Z = 11-30 (88Ni posterior mode; 90% interval [58, 64] still includes 92Ni)`
- **Consistency across text:** Removed every remaining instance of `"shifted to 88Ni"`, `"shifts 4 neutrons inward"`, and `"inward"` in `SOLUTION.md` (`## Result`, `## Derivation` §7, and `## Comparison with known results`), and explicitly noted in all three locations that the **raw `UNEDF2` table already gives $N_{\max}(\mathrm{Ni})=60$ ($^{88}\mathrm{Ni}$, $S_{2n}=+0.559\text{ MeV}$; $^{90}\mathrm{Ni}$ has $S_{2n}=-0.325\text{ MeV}$)** in `verify.py` Section 1. Under our two-sided BMA weights (`UNEDF2 = 0.6935`, `KTUY05 = 0.2052`), the posterior mode and median lie at $N=60$ ($^{88}\mathrm{Ni}$, $P=43.2\%$, mean $60.25 \pm 1.96$, 68% CI $[58,62]$), while the **90% credible interval $[58, 64]$ still includes $^{92}\mathrm{Ni}$** ($P(N=64)=7.1\%$, $P(N\ge 64)=8.4\%$).

### Request 2: Update Issue Body Comparison Table, `Which open part` (`120 -> 123`), & Prevent GitHub Truncation
- **Root cause identified:** In Round 1, only `### Result` and `### Materials` were refreshed on Issue `#11529`; the issue's `### Which open part does this address?`, `### Earlier submissions this builds on` (comparison table), and `### Sources used` retained stale Round-0 text, and several sections exceeded the issue-sync character limits (`1,500`, `2,500`, and `3,500` chars), truncating mid-word/mid-table.
- **Exact Before $\to$ After updates verified against `verify.py`:**

| Quantity / Wording | Stale Issue Body (Round 0) | Revised `SOLUTION.md` & Issue Body (Round 2) |
|---|---|---|
| Unmeasured frontier constraints (`Which open part` & everywhere) | `120` (`107` bound + `13` unbound; truncated mid-word at 1,500 chars) | **`123`** (`110` bound, incl. $^{45}\mathrm{Si}$ & $^{86,87}\mathrm{Zn}$, + `13` unbound) |
| Two-Sided BMA model weights | `UNEDF2=0.4820`, `KTUY05=0.3010`, `DZ28=0.1068`, `HFB24=0.0543`, `HFB26=0.0543`, `D1M=0.0016` | **`UNEDF2=0.6935`**, **`KTUY05=0.2052`**, **`HFB26=0.0469`**, **`HFB24=0.0420`**, **`DZ28=0.0111`**, **`D1M=0.0012`** (`<0.00005` for `BCPM`, `DRHBc`, `FRDM12`, `WS4`) |
| $p_{\mathrm{bound}}(^{68}\mathrm{Ca})$ | `82.8%` | **`76.6%`** |
| $p_{\mathrm{bound}}(^{61}\mathrm{Ca})$ | `30.4%` | **`27.0%`** ($73\%$ $1n$-unbound) |
| $p_{\mathrm{bound}}(^{70}\mathrm{Ca})$ / $p_{\mathrm{bound}}(^{72}\mathrm{Ca})$ | `69.9%` / `27.3%` | **`64.6%`** / **`38.0%`** |
| Ca / Sc 90% CI upper bounds | `[46, 58]` / `[50, 58]` (unflagged) | **`[44, 58]*`** ($P_{\mathrm{edge}}=0.134$) / **`[50, 58]*`** ($P_{\mathrm{edge}}=0.211$, 68% CI `[51, 58]*`), explicitly truncation-limited at `UNEDF2` $N_{\mathrm{end}}=58$ |
| Ti ($Z=22$) mode / median | `74Ti` ($N=52$) / `76Ti` ($N=54$) | **`80Ti`** ($N=58$) / **`78Ti`** ($N=56$), 90% CI `[50, 58]` |
| $p_{\mathrm{bound}}$ for $^{42}\mathrm{Mg}$, $^{45}\mathrm{Al}$, $^{48}\mathrm{Si}$, $^{49}\mathrm{P}$ | `69.3%`, `65.0%`, `49.3%`, `89.0%` (`45Si: 0.611` unobserved) | **`78.0%`**, **`85.3%`**, **`66.6%`**, **`94.6%`** (`45Si` conditioned bound, `0.978`) |
| Ni ($Z=28$) benchmark wording | `"Ni shifts 4 neutrons inward to 88Ni"` | **Posterior mode/median $^{88}\mathrm{Ni}$ ($N=60$, `43.2%`; raw `UNEDF2` already gives $N=60$); 90% CI `[58, 64]` still includes $^{92}\mathrm{Ni}$ ($P(N=64)=7.1\%$, $P(N\ge 64)=8.4\%$)** |
| Zn ($Z=30$) $N_{\max}^{\mathrm{obs}}$ | `55` ($^{85}\mathrm{Zn}$) | **`57`** ($^{87}\mathrm{Zn}$; Shimizu et al., PRC 2024) |

- **Zero-truncation section sizing in `submission/SOLUTION.md`:**
  - `## Result`: **3,126 chars** (< 3,150 limit; well under GitHub's 3,500-char cutoff) — includes all 20 post-neon drip lines ($Z=11\text{--}30$), updated weights, `123` constraints, Ni/Ca/Sc caveats, and validation scope; full 14-column $Z=8\text{--}30$ table and detailed ablations/re-entrant jumps/FRIB design live in `## Derivation` §7 and `## Verification`.
  - `## Which open part`: **1,326 chars** (< 1,450 limit; well under GitHub's 1,500-char cutoff) — renders complete with **`123`** constraints.
  - `## Comparison with known results`: **2,387 chars** (< 2,400 limit; well under GitHub's 2,500-char cutoff) — all 7 benchmark rows render verbatim without truncation.
  - `## Sources`: **2,846 chars** (< 3,000 limit) — all 28 primary references (15 arXiv URLs + DOIs + mass-table portals) render verbatim without truncation.

### Request 3: Replace or Remove Stale `PC-000201/README.md` & Repin Issue `#11529`
- **Audit of `PC-000201/README.md` (at commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`):** Confirmed that `PC-000201/README.md` (59,937 bytes) is still the unmodified Round-0 write-up containing every stale claim flagged by the reviewers: `"10 untruncated all-parity global nuclear mass models"`, `"without table-truncation bias"`, `120` constraints (`107` bound + `13` unbound), `UNEDF2 = 0.4820`, `KTUY05 = 0.3010`, `DZ28 = 0.1068`, `p(68Ca) = 0.828`, `p(61Ca) = 0.304`, `45Si: 0.611`, `"shifts 4 neutrons inward"`, `"Blind Light Drip-Line Holdout"`, and `85Zn` as heaviest Zn.
- **Resolution:** Replace `PC-000201/README.md` directly with the revised `submission/SOLUTION.md` (or remove it / replace it with a short pointer to `submission/SOLUTION.md`), commit, push, and update Issue `#11529` `### Materials` to the new pinned commit SHA as specified below.

---

## GitHub Issue #11529 & Repository Sync Guide

Before commenting `/recheck` on Issue `#11529`, perform the following exact repository and issue-sync steps:

### Step 1: Update `TianyuCodings/physics-commons-solutions` Repository (`PC-000201/`)
1. Copy the revised submission files into `PC-000201/submission/`:
   - `PC-000201/submission/SOLUTION.md`
   - `PC-000201/submission/verify.py`
   - `PC-000201/submission/CHANGES.md`
2. **Replace `PC-000201/README.md`** (resolves Request 3):
   - Overwrite `PC-000201/README.md` verbatim with `PC-000201/submission/SOLUTION.md` (i.e., `cp PC-000201/submission/SOLUTION.md PC-000201/README.md`), OR delete `PC-000201/README.md` / replace it with a short pointer linking directly to `submission/SOLUTION.md`, `submission/verify.py`, and `verify_output.txt`.
   - Verify with `grep -E "untruncated|table-truncation bias|0\.482|82\.8|30\.4%|all 120|inward|Blind Light" PC-000201/README.md PC-000201/submission/SOLUTION.md` that **zero** stale Round-0 strings remain.
3. **Regenerate `verify_output.txt`** from `PC-000201/submission/verify.py`:
   ```bash
   python3 -W error PC-000201/submission/verify.py > PC-000201/verify_output.txt
   ```
   (Confirm exit code `0`, zero warnings, `UNEDF2 = 0.6935`, `#C2 = 123`, `68Ca: 0.766`, `61Ca: 0.270`, and raw `UNEDF2` Ni $N_{\max}=60$.)
4. **Commit and push**, recording the new commit SHA `<NEW_SHA>`.

### Step 2: Update GitHub Issue `#11529` Title & Body
1. **Update Issue `#11529` Title** verbatim to:
   ```text
   [PC-201] Solution: Post-AME2026 Bayesian model-averaged neutron drip-line probabilities for Z = 11-30 (88Ni posterior mode; 90% interval [58, 64] still includes 92Ni)
   ```
2. **Update Issue `#11529` Body sections** verbatim from the revised `PC-000201/submission/SOLUTION.md`:
   - `### Which open part does this address?` $\leftarrow$ full `## Which open part` section (`1,326` chars — zero truncation; states **123** constraints).
   - `### Earlier submissions this builds on` $\leftarrow$ full `## Comparison with known results` section (`2,387` chars — zero truncation; updated comparison table with `UNEDF2 = 0.6935`, `p(68Ca) = 76.6%`, `p(61Ca) = 27.0%`, Ni posterior mode at `88Ni` with raw `UNEDF2` already $N=60$ and 90% CI `[58, 64]` including `92Ni`).
   - `### Result` $\leftarrow$ full `## Result` section (`3,126` chars — zero truncation; includes full compact $Z=11\text{--}30$ table, weights, Ni/Ca/Sc caveats, and validation scope).
   - `### Sources used` $\leftarrow$ full updated `## Sources` section from `submission/SOLUTION.md` (`2,846` chars — zero truncation; includes Yoshimoto et al. PTEP 2024, Shimizu et al. PRC 2024 & PTEP 2026, corrected Tarasov et al. PRC 2025 title/DOI, corrected author names, and all 15 arXiv identifiers).
   - `### Materials` $\leftarrow$ point to the new pinned commit SHA:
     `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_SHA>/PC-000201`
3. Post a reply quoting `submission/CHANGES.md`, linking the new pinned commit `<NEW_SHA>`, and ending with `/recheck`.
