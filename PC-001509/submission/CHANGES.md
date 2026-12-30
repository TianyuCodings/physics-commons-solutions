# Revision Summary — Round 2 (Addressing Reviewer Requests on Issue #11665)

This document lists both Round-2 reviewer requests on Issue `#11665` (`PC-1509` / `PC-001509`) and specifies every change made across `SOLUTION.md`, `verify.py`, and `README.md`, including old vs. new bounds, equations, numerical values, and public-issue section lengths.

---

## Round-2 Request 1: Synchronize All Public Issue Sections with Revised Wording, Cite `arXiv:2505.21118`, `arXiv:2108.13245`, `arXiv:2210.11330` in Issue Sources, and Eliminate Mid-Sentence Truncation

- **Root cause identified in Issue `#11665`:** When Round 1 was posted, only `### Result` and `### Materials` were refreshed on the GitHub issue, and the Round-1 `SOLUTION.md` sections exceeded the intake pipeline's public-issue section length limits (`## Result` > 3400 chars, `## Which open part` > 1400 chars, `## Comparison with known results` > 2400 chars, `## Sources` > 2600 chars), causing mid-sentence truncation while leaving stale Round-0 claims in `"Earlier submissions this builds on"` and `"Which open part"` and omitting `arXiv:2505.21118`, `arXiv:2108.13245`, and `arXiv:2210.11330` from `"Sources used"`.
- **What was fixed in `SOLUTION.md` and `README.md`:**
  1. Rewrote all four public-issue-facing sections of `SOLUTION.md` to sit strictly and cleanly within the non-truncating length budgets with complete sentences and comfortable headroom (verified programmatically):
     - `## Result`: **3,324 chars** (limit `<= 3400`)
     - `## Which open part`: **1,335 chars** (limit `<= 1400`)
     - `## Comparison with known results` (feeds `"Earlier submissions this builds on"`): **2,285 chars** (limit `<= 2400`)
     - `## Sources` (feeds `"Sources used"`): **2,415 chars** (limit `<= 2600`)
  2. Verified **zero stale claims** in `SOLUTION.md`, `README.md`, and `verify.py`:
     - No claim of priority on resolving the even-parity throat singularity (explicitly crediting Marolf & Missoni, `arXiv:2505.21118` Secs. 3–4, across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`).
     - No claim of a "first complete stability proof" (strictly separating the analytic $V=0$ Concave-$\ln F$ $n=1$ theorem from selected-point fixed-topology numerical checks).
     - No claim of refuting the instability concern in `arXiv:2410.12741` Sec. I.2 (explicitly stating that fixed-topology linear checks address `Hertog:2018kbz` and do **not** refute `2410.12741` Sec. I.2 regarding small perturbations of wormhole topology).
  3. Included **all 15 directly downloaded and inspected sources** in compact format inside `## Sources` (2,415 chars total, well under 2,600 chars so every entry renders cleanly without truncation), explicitly including **`arXiv:2108.13245`**, **`arXiv:2210.11330`**, and **`arXiv:2505.21118`** with exact arXiv titles and URLs.
  4. Corrected two inherited minor equation-number references verified against the downloaded papers: the $1/(2a^2)$ printed typo in `2505.21118v3` is in **Eq. (3.9)** (Eq. (A.1) has the correct $a^2/2$ factor), and the UV/IR operator matching and extremal/scalaron discussions in `2310.11260` are in **Secs. 3.1.1 and 3.2.1–3.2.2** (removing stale text-line labels).

---

## Round-2 Request 2: Correct the `a0 * m_r >= 0.6224` Quadratic-Radion Bound Across Both Branches (Including `m_r^2 N = 3.6`), Update EFT Validity, Comparison Section, and `verify.py` Summary

- **What was incorrect previously:**
  - Round 1 stated in `## Result`, `## Comparison with known results`, and `verify.py` Section `[4c]` that *"Every existent quadratic-radion 4D wormhole obeys ... $a_0 m_r \ge 0.6224$"*, even though its own Table D upper-branch rows had $a_0 m_r = 0.6081$ ($m_r^2 N = 3.046$) and $0.5500$ ($m_r^2 N = 4.000$). Moreover, `0.6224` was computed at the sample point $m_r^2 N = (m_r^2 N)_{\min} + 10^{-3} = 3.0461$ rather than at the exact saddle-node fold $(m_r^2 N)_{\min} = 3.04512448$.
- **Complete two-branch resolution (`SOLUTION.md` Sec. 4 & Sec. D, `README.md`, `verify.py` Section 4):**
  - Parameterized the entire single-throat quadratic-radion family ($\mathcal{H}'(0) \ge 0$, $\beta_c = 2\sqrt{2/3}$) globally and without cubic-root ambiguity by $z \equiv V(\varphi_0) a_0^2 = 2 - \mathcal{H}'(0) \in (0, 2]$, yielding exact closed-form relations:
    $$a_0 m_r = \frac{\sqrt{2z}}{\varphi_0}, \qquad m_r^2 N = \frac{2 z\sqrt{3-z}\,e^{\frac{1}{2}\beta_c\varphi_0}}{\varphi_0^2}, \qquad Q_2 = \frac{z}{3}\left(\frac{\sqrt{6}}{\varphi_0}-1\right)\left(4 - \frac{5}{3}z - \frac{2z}{\sqrt{6}\varphi_0}\right),$$
    together with an analytic proof that no multi-node ($\varphi$-oscillating) solution exists and that $Q_2 > 0 \iff \varphi_0 < \sqrt{6} \approx 2.449490\,M_P$.
  - **Old vs. new exact bounds (verified end-to-end in `verify.py` Section 4):**
    - *Old claim:* "$a_0 m_r \ge 0.6224$ for every existent quadratic-radion wormhole; $S_{\rm half} \ge 0.80383\,S_{\rm GS} \ge 131.46\,(M_P/m_r)^2$."
    - *New exact fold ($z = 0.814936$, $(m_r^2 N)_{\min} = 3.04512448$, $\varphi_{0,\rm crit} = 2.075613\,M_P$, $\lambda_0^{(n=1)} = +0.0001 \approx 0$):* $a_0 m_r = 0.615078$, $S_{\rm half}/S_{\rm GS} = 0.803793$.
    - *New **lower (stable, lower-action) branch** ($0 < z \le 0.814936$, $m_r^2 N \ge 3.04512448$):* $a_0 m_r$ increases strictly monotonically with $m_r^2 N$, obeying the exact lower-branch floor **$a_0 m_r \ge 0.6151$** ($0.615078$ at the fold; $0.875587$ at $m_r^2 N = 3.600$).
    - *New **upper (unstable, higher-action) single-throat branch** ($0.814936 < z \le 2$, $3.04512448 < m_r^2 N \le 5.005415$):* $a_0 m_r$ dips non-monotonically below the fold value to its **global minimum $(a_0 m_r)_{\min} = 0.537241$** at $z = 1.011002$, $\varphi_0 = 2.646803\,M_P$, $m_r^2 N = 3.533558$, passing through **$a_0 m_r = 0.537576 \approx 0.54$ at $m_r^2 N = 3.600$** ($\varphi_0 = 2.675260\,M_P$, confirming the reviewer's independent solver), then rises monotonically through $\varphi_{0,\max} = 2.882306\,M_P$ ($m_r^2 N = 4.723354$, $a_0 m_r = 0.610285$) and $(m_r^2 N)_{\max,\rm upper} = 5.005415$ ($a_0 m_r = 0.700764$) to the quartic-throat boundary $z = 2$ ($m_r^2 N = 4.988980$, $a_0 m_r = 0.731005$).
    - *New **combined single-throat bound & updated EFT-validity conclusion**:* **Both** branches obey **$a_0 m_r \ge 0.5372$** ($0.6151$ on the stable lower branch), so the 4D EFT hierarchy $a_0 \gg L > L_{\rm phys}(0)$ holds on both branches whenever $m_r L \ll 0.54$ (with $L_{\rm phys}(0) \gg M_5^{-1}$); quantitatively, the upper branch dips up to $12.7\%$ below the lower-branch floor and reaches larger super-Planckian excursions $\varphi_0 \le 2.882\,M_P$ (shrinking $L_{\rm phys}(0)/L$ down to $0.095$), increasing sensitivity to anharmonic UV corrections in $V(\varphi)$.
    - *Updated universal Euclidean action bound (both branches):* Minimized across both single-throat branches at the exact fold: $S_{\rm half} \ge 0.80379\,S_{\rm GS} \ge 131.45\,(M_P/m_r)^2$ ($\ge 203.40$ for all $m_r \le 0.8039\,M_P$).
    - *Updated `verify.py` Section 4 summary `[4a]`–`[4c]` and `SOLUTION.md` (`## Result`, `## Derivation`, `## Verification`, `## Comparison with known results`):* All printouts, tables, and prose now state the exact branch-resolved bounds and explicitly include the fold, the global upper-branch minimum ($m_r^2 N = 3.5336$), $m_r^2 N = 3.600$ (both branches), $\varphi_{0,\max}$, $(m_r^2 N)_{\max,\rm upper}$, and $z = 2.0$. `python3 -W error verify.py` completes in `75.2 s` with exit code `0` and zero warnings.

---

## Updated Public Issue Metadata

- **Revised Issue Title (recommended):** `[PC-1509] Partial result: General-(F,V) fixed-topology wormhole perturbations, refined non-minimal PQ quality bounds, and two-branch 5D critical-radion wormholes`
- **Public Issue Section Sync & Length Audit (Zero Mid-Sentence Truncation):**
  - `### Result` (from `SOLUTION.md` `## Result`): **3,324 / 3,400 chars** — complete sentences, zero truncation.
  - `### Which open part does this address?` (from `SOLUTION.md` `## Which open part`): **1,335 / 1,400 chars** — replaces stale Round-0 text completely; zero truncation.
  - `### Earlier submissions this builds on` (from `SOLUTION.md` `## Comparison with known results`): **2,285 / 2,400 chars** — replaces stale Round-0 text completely (credits `2505.21118`, removes "first complete stability proof" and `2410.12741` refutation claims, gives branch-resolved `a0*m_r` bounds); zero truncation.
  - `### Sources used` (from `SOLUTION.md` `## Sources`): **2,415 / 2,600 chars** — includes all 15 verified references including `arXiv:2108.13245`, `arXiv:2210.11330`, and `arXiv:2505.21118` with exact arXiv titles and URLs; zero truncation.
- **Submission Deliverables in `/workspace/submission/PC-001509/`:** `SOLUTION.md`, `verify.py`, `CHANGES.md`, `README.md`.
