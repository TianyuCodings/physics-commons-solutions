# Revision Round 2 Summary for Issue #11540 (PC-000239)

This Round-2 revision addresses all three reviewer points on Issue `#11540`, eliminates every remaining stale or unconditional phrase across `SOLUTION.md` and `verify.py`, trims the GitHub-issue-synced sections strictly below their truncation limits so no conditional caveat or converged number is cut off, and provides an explicit **GitHub Issue #11540 & Repo Sync Guide** below so `PC-000239/README.md`, the issue title, and every issue section are updated in lockstep with `submission/SOLUTION.md` and `submission/verify.py`.

All 7 verification suites pass cleanly from `/tmp` under strict isolated warning checks (`python3 -I -W error verify.py`, exit code `0` in ~27 s), including explicit CPTP / trace-preservation Choi-matrix assertions in Suite 4 and independent `DOP853` (`rtol=1e-12`) + ultra-dense phase-resolved confirmation of all converged adiabatic optima in Suite 5.

---

## Point-by-Point Response to Round-2 Reviewer Requests

### Point 1: Update `PC-000239/README.md` Theorem 2A vanishing condition (outer coupling must vanish too)

**Reviewer request (verbatim):**
> 1. Please update PC-000239/README.md, which still says in the Theorem 2A summary that q_lock vanishes whenever either wire has E0 = 0, although your revised SOLUTION.md and verify.py show that the outer coupling must vanish too (q_lock = 0.674 at E0 = 0 with E12 = E34 = 5 µeV); replacing the old text with the revised write-up would be enough.

**Audit & Fixes:**
- **Root cause found:** The repository's `PC-000239/README.md` was never updated during Round 1 and still contained the superseded Round-0 text (including line 10 claiming `$q_{\text{lock}} = 0$` whenever `$E_{0,\alpha} = 0$`). In addition, `## Result` in Round-1 `SOLUTION.md` was 14,868 chars, causing GitHub issue sync to truncate `### Result` at 3,500 chars mid-sentence inside item 2.
- **Fixes in `SOLUTION.md` & `verify.py`:**
  - Every summary and proof of Theorem 2A (`## Result`, `## Which open part`, `## Derivation` §1 & §3, `## Verification` Suite 2, `## Comparison with known results`) states precisely that $q_{\text{lock}}^{(M)} \equiv 0$ identically whenever either wire has **both** vanishing inner coupling and vanishing outer coupling ($E_{0,\text{top}} = E_{12} = 0$ or $E_{0,\text{bot}} = E_{34} = 0$), and explicitly notes that $E_0 = 0$ alone does **not** suffice: at $E_0 = 0, E_{12} = E_{34} = 5\,\mu\text{eV}$ ($u_k = 0.01\,\mu\text{eV}, T = 50\text{ mK}$), $q_{\text{lock}}^{(\pm 1)} = \mathbf{0.674345}$ ($\mathbf{0.99999992}$ at $50\,\mu\text{eV}$), and for a hybrid wire ($E_{0,\text{top}} = 30\,\mu\text{eV}, E_{0,\text{bot}} = 0, E_{34} = 5\,\mu\text{eV}$), $q_{\text{lock}}^{(+1/-1)} = \mathbf{0.03626 / 0.03949}$ ($E_{12} = 0.2\,\mu\text{eV}$) or $\mathbf{0.674347}$ ($E_{12} = 5\,\mu\text{eV}$).
  - Strengthened `verify.py` Suite 2c to assert both total-parity sectors $M = +1$ and $M = -1$ for $E_{12} = E_{34} = 5\,\mu\text{eV}$ (`0.674345`) and $50\,\mu\text{eV}$ (`0.99999992`).
  - Shortened `## Result` to **< 3,150 chars** (below GitHub's 3,500-char limit) so all five results render completely without truncation.
  - **Repo sync action (see Sync Guide below):** Replace `PC-000239/README.md` in full with the revised `submission/SOLUTION.md`.

---

### Point 2: Make the four-mode claim strictly conditional everywhere (title, `README.md`, `Which open part`, `Earlier submissions`)

**Reviewer request (verbatim):**
> 2. Please make the four-mode claim conditional everywhere it appears, namely in the title, in the README ("Loophole Closure" and falsification of "all trivial ps-ABS mimics", including post-selected ones) and in the issue's "Which open part" and "Earlier submissions" sections, because your own bulk-coupled trivial example reaches F = 0.89 and D_min = 0.48 and your post-selected fine-tuned case also survives.

**Audit & Fixes:**
- **Root cause found:** In Round 1, Issue `#11540`'s title (`...but not four-mode parity-locked braiding`), `### Which open part does this address?`, `### Earlier submissions this builds on`, and `PC-000239/README.md` were not updated (and `Which open part` / `Earlier submissions` were truncated at 1,500 / 2,500 chars), leaving stale claims of `"Active Post-Selection Loophole Closure"`, `"exact, gauge-invariant, loophole-closed certification witness"`, `"exact topological obstruction"`, `"universal F <= 2/3 ceiling"`, and falsification of `"all trivial ps-ABS mimics"`.
- **Before vs. After wording across all files/sections:**
  - **Title (line 1 of `SOLUTION.md` and Issue `#11540` title):**
    - *Before:* `[PC-239] Solution: Trivial partially separated Andreev states spoof three-mode braiding (F = 0.990) but not four-mode parity-locked braiding`
    - *After:* `[PC-239] Solution: Trivial partially separated Andreev states spoof three-mode braiding (F = 0.990); thermally initialized decoupled-end mimics (not bulk-coupled or post-selected) fail four-mode parity-locked braiding`
  - **`## Which open part` (now < 1,450 chars, zero truncation):** Explicitly states that $F_{[\mathcal{SH}]}, F_{[\mathcal{HS}]} \le 2/3, D_{\min} = 0$ is proved **strictly conditional on thermally initialized decoupled-end mimics** ($E_{0,\alpha} = E_{\text{ov},\alpha} = 0$ on at least one wire), explicitly citing both out-of-class survivors—bulk-coupled wires ($E_0 = 5\,\mu\text{eV} \implies q_{\text{lock}} = 0.674345, F = 0.8914, D_{\min} = 0.4768$) and post-selected fine-tuned mimics ($u_k \to 0, \eta = 0.003 \implies \Lambda_{\text{back}} = 0.99998200, \Lambda_{\text{back}}^5 = 0.999910$).
  - **`## Comparison with known results` / `### Earlier submissions this builds on` (now < 2,400 chars, zero truncation):** Accurately documents prior Issues `#11292` (`not-accepted`) and `#11540` (`needs-changes`), removes `"exact topological obstruction"` and `"universal ceiling"`, explicitly states the conditional four-mode ceiling and both out-of-class survivors (bulk-coupled `F = 0.8914, D_min = 0.4768` and post-selected `Lambda_back^5 = 0.99991`), and specifies the required auxiliary physical checks (thermal initialization, local barrier perturbations $\delta V_{\text{loc}}$, and wire-length scaling).
  - **`SOLUTION.md` & `verify.py` sweep:** Verified zero occurrences of `"Loophole Closure"`, `"all trivial ps-ABS mimics"`, `"exact topological obstruction"`, or `"universal ceiling"` anywhere in `SOLUTION.md` or `verify.py` (including Suite 7e's table labels, which now read `DECOUPLED-END CEILING (2/3)` and `ABOVE 2/3 (OUT OF CLASS)`).

---

### Point 3: Replace superseded adiabatic "hard global" ceilings (`0.2513`, `0.1086`, `0.0900`, `11x`, `W_2spd <= 0.090`) with converged numerical findings (`0.33093`, `0.12045`, `0.17126`, `5.80x`)

**Reviewer request (verbatim):**
> 3. Please replace the superseded adiabatic "hard global" ceilings in the README (0.2513, 0.1086, 0.0900 and the 11x separation) and the bound W_2spd <= 0.090 in the issue text with your converged values (0.33093, 0.12045, 0.17126 and 5.8x), described as numerical findings rather than proven bounds.

**Audit & Fixes:**
- **Before vs. After adiabatic values** (equal-$u$, $E_0 = E_{\text{ov}} = 0$, $\eta = 0.003$, `run_braid_so10` + `cov_init` over $[0, 50]\,\mu\text{eV} \times [0.030, 1.524]\text{ ns}$, verified under time-step refinement `n_steps = 64, 128, 256` with $|\Delta_{256-128}| < 10^{-5}$):

| Quantity | Superseded Round-0 claim (stale README / issue) | Converged Round-2 numerical finding (`ns=256`) | Framing |
|---|---:|---:|---|
| $\max \min(F_{\text{ord}}, W_{\text{comp}}^{\text{chiral}})$ | `0.2513` ("hard global Pareto ceiling") | **`0.33093`** at `(16.7764 µeV, 0.03356 ns)` [slow-ramp $T\ge 0.15$ ns: **`0.30501`**] | Converged numerical finding (not a proven bound) |
| $\max(F_{\text{ord}} \cdot W_{\text{comp}}^{\text{chiral}})$ | `0.1086` ("hard global Pareto ceiling") | **`0.12045`** at `(16.4845 µeV, 0.03378 ns)` [slow-ramp: **`0.11390`**] | Converged numerical finding (not a proven bound) |
| $\max W_{2\text{spd}}(T, 2T)$ | `0.0900` / `$W_{2\text{spd}} \le 0.090$` ("proven bound") | **`0.17126`** at `(6.9621 µeV, 0.04063 ns)` [slow-ramp $T\ge 0.10$ ns: **`0.10555`**] | Converged numerical finding (not a proven bound) |
| Separation vs. Topo MZM (`0.9935`) | `11x` | **`5.80x`** (`0.9935 / 0.17126`) | Numerical comparison (not a proven bound) |

- **Additional phrasing fix caught during Round-2 audit:** In Round-1 `SOLUTION.md` line 303, `## Comparison with known results` still wrote `$W_{2\text{spd}} \le 0.17126$` (inequality notation resembling a bound). Replaced with `$\max W_{2\text{spd}} = 0.17126$` and explicitly labeled **converged numerical findings (not proven bounds)** across `## Result`, `## Which open part`, `## Derivation` (§6), `## Verification` (Suite 5), `## Comparison with known results`, and `verify.py` printouts.
- Confirmed zero occurrences of `0.2513`, `0.1086`, `0.0900`, `0.090`, `11x`/`11×`, `hard global`, or `Pareto` anywhere in `SOLUTION.md` or `verify.py`.

---

## Independent Adversarial Audit Fixes (Primary Citations, Equations, Covariance & Sync Caps)

- **Primary-source PDF equation-number & attribution fixes (`SOLUTION.md`, `verify.py`):**
  - Replaced arXiv LaTeXML sequential numbering with exact published PDF equation labels: `arXiv:2502.12252` App. B **Eqs. (B1)–(B6)** (Eq. B3 for $\mathcal{P}^{(2)}[p_2]$, Eq. B4 for $\mathcal{E}^{(0)}[p_1]$, replacing Eqs. 25–30 / 27 / 28) and `arXiv:2507.08795` App. A **Eqs. (A4) & (A7)** (replacing `App. A, Eqs. 2 & 19`).
  - Corrected attribution of InAs–Pb $\tau_X \approx 180\,\mu\text{s}$ in Suite 7e (`SOLUTION.md`): reported as unpublished in `arXiv:2610.07169` §I (consistent with `arXiv:2606.03884` §5's qualitative order-of-magnitude projection, which does not state `180 µs`).
  - Updated `arXiv:2512.23336` in `## Sources` with its Crossref-verified Physics Reports volume (`Phys. Rep. 1218, 1 (2026)`) and verified all 20 arXiv identifiers and titles live against the arXiv API and Crossref.
- **Adiabatic extended-domain & covariance-matrix precision (`SOLUTION.md` §6):**
  - Corrected the extended-domain ($T_{\text{leg}} \le 1.524\text{ ns}, 2T_{\text{leg}} \le 3.048\text{ ns}$) slow-ramp $W_{2\text{spd}}$ value from `0.10612` to the converged **`0.11124`** at $(u = 0.6237\,\mu\text{eV}, T_{\text{leg}} = 1.1876\text{ ns})$ (verified at `n_steps = 128, 256, 512`), while independently confirming all 6 primary-domain optima (`0.33093`, `0.30501`, `0.12045`, `0.11390`, `0.17126`, `0.10555`) via `DOP853` (`rtol=1e-12`) and an ultra-dense phase-resolved scan.
  - Clarified `cov_init`'s exact parity-sector relation at $u \gg k_B T$: hidden-pair correlation is $-\tanh^2(u/k_B T)$ unconstrained, $-2\tanh^2/(1+\tanh^4)$ at fixed even island parity $M=+1$, and $0$ at fixed odd parity $M=-1$ (with reduced spectator polarization $-\tanh/(1+\tanh^2)$).
- **CPTP verification (`verify.py` Suite 4):** Added explicit Choi-matrix positivity and trace-preservation assertions across all three wirings for noisy $[\mathcal{SH}]$ and $[\mathcal{HS}]$ channels.
- **GitHub sync cap trim (`SOLUTION.md` `## Sources`):** Trimmed `## Sources` cleanly from `2,981` chars to **`2,855` chars / `2,857` bytes** (`0 ###`, strictly `< 2,900c / < 2,950b`) while retaining all 20 opened primary sources and exact titles.

---

## GitHub Issue #11540 & Repository Sync Guide

To ensure the reviewers see every fix consistently across the repository and GitHub Issue `#11540` with zero stale text and zero truncation, apply the following three sync steps before commenting `/recheck`:

### 1. Update Repository Files & Pin New Commit
- Copy `submission/SOLUTION.md`, `submission/verify.py`, and `submission/CHANGES.md` into `PC-000239/submission/`.
- **Replace `PC-000239/README.md` in full with `submission/SOLUTION.md`** (optionally appending only the standard `## Reproduce` and `## Provenance` footer, or replacing `PC-000239/README.md` with a short pointer to `submission/SOLUTION.md` that contains none of the superseded Round-0 text). This guarantees all stale Theorem 2A (`E0 = 0` alone), `"Loophole Closure"`, `"all trivial ps-ABS mimics"`, and superseded `0.2513 / 0.1086 / 0.0900 / 11x` claims are completely eliminated from `README.md`.
- Regenerate `PC-000239/verify_output.txt` by running `python3 -I -W error submission/verify.py` from `/tmp`.
- Commit and push to `TianyuCodings/physics-commons-solutions`, and record the new commit SHA for `### Materials` in Issue `#11540`.

### 2. Update GitHub Issue `#11540` Title
Replace the current unconditional title with the exact conditional title from line 1 of `submission/SOLUTION.md`:
```text
[PC-239] Solution: Trivial partially separated Andreev states spoof three-mode braiding (F = 0.990); thermally initialized decoupled-end mimics (not bulk-coupled or post-selected) fail four-mode parity-locked braiding
```

### 3. Sync ALL Sections of GitHub Issue `#11540` Body from `submission/SOLUTION.md`
Because Round-1 only partially synced `### Result` (which was also truncated at 3,500 chars), update **all four** body sections below directly from `submission/SOLUTION.md` — every sync-limited section is now strictly below GitHub's truncation threshold so it renders in full:
1. **`### Which open part does this address?`** ← exact body of `## Which open part` in `submission/SOLUTION.md` (`1,422` chars / `1,429` bytes, `0 ###`; strictly `< 1,450c / < 1,480b`, GitHub limit `1,500`).
2. **`### Earlier submissions this builds on`** ← exact body of `## Comparison with known results` in `submission/SOLUTION.md` (`2,354` chars / `2,364` bytes, `0 ###`; strictly `< 2,400c / < 2,450b`, GitHub limit `2,500`).
3. **`### Result`** ← exact body of `## Result` in `submission/SOLUTION.md` (`3,129` chars / `3,151` bytes, `0 ###`; strictly `< 3,350c / < 3,400b`, GitHub limit `3,500`).
4. **`### Sources used`** ← exact body of `## Sources` in `submission/SOLUTION.md` (`2,855` chars / `2,857` bytes, `0 ###`; strictly `< 2,900c / < 2,950b`, GitHub limit `3,000`, so all 20 arXiv identifiers and verified exact titles appear in full without mid-list truncation).
5. **`### Materials`** ← update the tree URL to the new pinned commit SHA containing the updated `PC-000239/README.md`, `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and `verify_output.txt`.

After pushing and updating Issue `#11540`, post a reply referencing `submission/CHANGES.md` and end with `/recheck`.
