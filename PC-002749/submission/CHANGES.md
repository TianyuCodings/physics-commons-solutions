# Revision Summary for PC-002749 (Issue #11720 — Revision Round 2)

This Round 2 revision directly addresses the sole remaining reviewer request from Issue `#11720` (`2026-12-29`), fixes three broken/incorrect DOIs discovered during a full citation audit of `SOLUTION.md`, hardens BLAS thread capping in `verify.py` for bit-for-bit determinism under external `OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS` settings, and preserves all Round 1 numerical and analytical fixes verbatim.

---

## Round 2 — Reviewer Request 1 (Issue Title & Explicit H1 Title in `SOLUTION.md`)

**Reviewer request (`2026-12-29`, `pc-intake:revision-2`):**
> Thank you for your submission. Please address the following points, then comment with `/recheck`:
>
> 1. Thank you for the revision; the text now states the dependence on the scattering length clearly, but the issue title still says without qualification that equilibrium thermal effects give ~90-110% of the contrast gap, so please edit the title itself to state that this holds for a fitted a_s of about 89.6 a0 (for example, with the new title you propose in CHANGES.md).

**Root cause & changes made:**
1. **Added explicit H1 `# Title` at line 1 of `SOLUTION.md`:** In Round 1, `SOLUTION.md` began directly at `## Result` without an H1 `# Title` line, and Issue `#11720`'s GitHub title remained at its unqualified Round 0 wording despite the revised title proposed in Round 1's `CHANGES.md`. Line 1 of `SOLUTION.md` now explicitly carries the qualified H1 title:
   ```markdown
   # Conditional on fitted a_s ≈ 89.6 a_0, equilibrium finite-temperature effects account for ~90–110% of Sohmen et al.'s Dy-164 contrast gap
   ```
2. **Exact GitHub Issue `#11720` title update:**
   - **Old GitHub issue title:** `[PC-2749] Solution: Dipolar supersolid contrast at higher temperature: equilibrium thermal effects give ~90-110% of the Dy-164 Birth/Death contrast gap`
   - **New GitHub issue title:** `[PC-2749] Solution: Conditional on fitted a_s ≈ 89.6 a_0, equilibrium finite-temperature effects account for ~90–110% of Sohmen et al.'s Dy-164 contrast gap`
3. **Full-document qualification audit:** Audited every section of `SOLUTION.md` (`# Title`, `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Sources`, `## Comparison with known results`) to confirm that no stray unqualified claim of the `~90–110%` equilibrium share remains anywhere in the text.
4. **GitHub issue body sync note:** Confirmed via the GitHub API that Issue `#11720`'s `### Result` and `Materials` sections already reflect Round 1, while its `### Which open part does this address?`, `### Best Published Results & Concrete Advances Achieved Here`, and `### Sources used` sections still contain Round 0 text; syncing those issue body sections from the revised `SOLUTION.md` alongside the mandatory title update ensures complete alignment between Issue `#11720` and the pinned repository files.

---

## Additional Audit & Quality Improvements (Round 2)

1. **Citation & DOI verification (`## Sources` in `SOLUTION.md`):** Directly checked all 21 arXiv URLs and CrossRef DOIs and corrected 3 broken/misdirected DOIs plus added 3 verified published DOIs:
   - **Ref. 3** (Bombín et al., *Phys. Rev. Lett.* **135**, 173401, 2025, `arXiv:2506.03071`): replaced broken 404 DOI `10.1103/PhysRevLett.135.173401` with verified APS DOI `10.1103/nkm3-1725`.
   - **Ref. 10** (Öztürk, Aybar & Oktel, `arXiv:2009.02894`): corrected article number and DOI from `Phys. Rev. A 102, 033307` (`10.1103/PhysRevA.102.033307`, which pointed to an unrelated Sr–Li paper) to `Phys. Rev. A 102, 033329 (2020)` (`10.1103/PhysRevA.102.033329`).
   - **Ref. 11** (Hertkorn et al., `arXiv:2009.08910`): corrected journal, volume, article number, and DOI from `Phys. Rev. Research 3, 033125` (`10.1103/PhysRevResearch.3.033125`, a different paper) to `Phys. Rev. X 11, 011037 (2021)` (`10.1103/PhysRevX.11.011037`).
   - Added verified CrossRef DOIs for **Ref. 14** (`10.1103/PhysRevResearch.6.023183`), **Ref. 16** (`10.1103/PhysRevResearch.7.023019`), and **Ref. 17** (Heinen et al., *Phys. Rev. Research* **8**, L042022, 2026, `10.1103/mykx-7nlh`, updating the two in-text citations from 2025 to 2026).
2. **`verify.py` runtime optimization, BLAS thread capping & code hygiene (zero numerical changes):**
   - Enforced `os.environ[_v] = "1"` (instead of `setdefault`) for `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, and `NUMEXPR_NUM_THREADS` before importing NumPy/SciPy so worker processes never oversubscribe BLAS threads (e.g., under `OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4`) and remain bit-for-bit deterministic across environments.
   - Replaced the five sequential module-level `ProcessPoolExecutor` barriers with a single cgroup-aware LPT-scheduled worker pool (`_detect_workers()`, capped at 10 workers), split the two serial hysteresis double-sweeps into 4 independent branches, reused Birth #9's self-consistent 3D HF thermal cloud across its 26 ms and 35 ms TOF projections, added an algebraically exact pruned 3D zero-padded dipolar FFT (`dipolar_pot_fast`) for Module 3 BdG and Module 4 SPGPE, and converted `HOProjector3D` projections to real-contiguous BLAS `dgemm`.
   - Fixed a minor stale comment in Module 4 (`4-seed` / `(4, n_t, 5)` $\to$ `3-seed` / `(3, n_t, 5)` to match the actual 3-seed loop).
3. **Re-verification:** Executed `python3 -B verify.py` under both default environment (**`155.21 s`** = 2m 35s, exit code `0`) and `OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4` (**`250.82 s`** = 4m 11s under heavy shared-host contention, exit code `0`). Both runs completed strictly under the 5-minute budget with **0 non-timing diffs** across all 105 stdout lines relative to Round 1 and `SOLUTION.md`.

---

## Summary of Round 1 Changes (Preserved Verbatim)

All three reviewer requests from Revision Round 1 (`2026-12-29`, `pc-intake:revision-1`) remain fully satisfied and verified in `SOLUTION.md` and `verify.py`:
1. **Conditional framing on fitted $a_s = 89.6 \pm 0.5\,a_0$ ($\epsilon_{\mathrm{dd}} = 1.460 \pm 0.008$):** Full 8-point $a_s$-conditionality sweep across Sohmen et al.'s $85(5)\,a_0$ at physical $a_{\mathrm{dd}} = 130.78\,a_0$ in Module 1 (`+0.0499` / `13.8%` PSF30 at central `85 a_0`; `+0.3692` / `87.8–107.1%` PSF30 across 3 $H_{\mathrm{th}}$ prescriptions at fitted `89.58 a_0`; `+0.0046` / `1.1%` at `91.5 a_0`) plus full 3D HFB conditionality in Module 2 (`dM_sub = -0.0418` at `85.0 a_0` vs. `+0.3609` at `89.58 a_0`), explicitly characterizing $a_s = 89.6 \pm 0.5\,a_0$ as a fit to the contrast data.
2. **Withdrawal of periodic-aliasing attribution for Sánchez-Baena et al. (2023):** Removed the aliasing explanation for Decay #21/#22 and added explicit periodic-box (`18×7×7`, `18×10×10`, `18×12×12 μm`) vs. isolated (`18×7×7 μm`) and isolated $\epsilon_{\mathrm{dd}}/Q_5$ sensitivity controls in Module 1.
3. **Self-contained fast-ramp 3D HO-SPGPE & damped real-time loss in `verify.py`:** Implemented 3-seed time-dependent fast-ramp 3D HO-SPGPE (`T: 148 -> 112 nK`, `mu: -1.0 -> +6.8 E_0`, giving `dM = +0.0291 +/- 0.0164` during active growth and `+0.0164 +/- 0.0105` during post-ramp hold) and damped 3-body loss (`gamma = 7.5e-3`, `dM = -0.0001`) directly in Module 4, eliminating all references to missing external files.
