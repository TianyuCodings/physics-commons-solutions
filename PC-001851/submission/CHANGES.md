# Revision Summary for PC-001851 (Revision Round 2, Issue #11680)

This document summarizes every change made in **Revision 2** of `SOLUTION.md`, `README.md`, `verify.py`, and public issue metadata in direct response to the two numbered reviewer requests in Comment #4 of [Issue #11680](https://github.com/OpenRSI-Foundation/physics-commons/issues/11680).

---

## Updated Public Issue Metadata

To bring the entire public GitHub issue and pinned materials folder into 100% alignment with the revised `SOLUTION.md` (and prevent any mid-sentence truncation by the issue updater), please update the public issue fields and pin this new commit as follows:

- **Updated Issue Title (narrowed to the actual conclusion):**
  `[PC-1851] Partial result: Front-pinning/melting dichotomy in postulated bounded monotone quenched-disorder MCT and hard-sphere benchmark of a Chong-type MCT+ECNLE hopping closure`
  *(Replaces the stale Round-0 title `[PC-1851] Solution: Bounded-correlator re-arrest argument against fluctuation-induced ergodicity restoration in spatially coupled MCT for hard spheres`.)*
- **Updated Issue Sections (verified below updater truncation limits so zero sentences truncate):**
  - `Which open part` (from `SOLUTION.md` `## Which open part`): **1,362 chars** ($\le 1,400$) — removes Round-0 "parameter-free" and "mathematically unavoidable" wording; explicitly scopes Result 1 to the postulated bounded monotone model and Result 2 to the phenomenological Chong-type MCT+ECNLE benchmark.
  - `Result` (from `SOLUTION.md` `## Result`): **3,382 chars** ($\le 3,400$) — complete, non-truncated summary of Theorems 1A–1B (with $\alpha = -1$ melting and Eq. 597 non-monotonicity witnesses), Theorem 2, Chong (`arXiv:0807.4274`, Eqs. 3b, 14, 15) credit + $1/f_k^s$ comparison, published hard-sphere benchmarks, and 9-ansatz sensitivity audit.
  - `Earlier submissions / Comparison with known results` (from `SOLUTION.md` `## Comparison with known results`): **2,324 chars** ($\le 2,400$) — removes all stale Round-0 claims calling Laudicina–Janssen–Szamel (`arXiv:2512.13082`) an "artifact" or the closure "free of parameters"; explicitly credits S.-H. Chong (`arXiv:0807.4274`, Eqs. 3b, 14, 15) with exact differences and $1/f_k^s$ comparison.
  - `Sources` (from `SOLUTION.md` `## Sources`): **2,409 chars** ($\le 2,700$) — lists all 11 directly opened primary arXiv papers (with exact arXiv titles and DOIs, now including S.-H. Chong, Phys. Rev. E **78**, 041501 (2008), `arXiv:0807.4274`, `10.1103/PhysRevE.78.041501`) plus Issues #545 and #11680.
- **Pinned `README.md` Sync Confirmation:** `/workspace/submission/PC-001851/README.md` has been completely rewritten to mirror the revised `SOLUTION.md` verbatim (plus a concise `## Reproduce` block). Programmatic audit confirms **0 occurrences** of stale Round-0 statements (`parameter-free`, `free of parameters`, `artifact`, `mathematically necessary`, `mathematically unavoidable`, `any monotone nonlocal`, `any monotone spatially`) across `SOLUTION.md`, `README.md`, and `verify.py`.
- **Pin New Commit:** Please pin the new commit containing these updated `SOLUTION.md`, `README.md`, `verify.py`, and `CHANGES.md` files in the Issue #11680 `Materials` link.

---

## Reviewer Request 1 (Revision Round 2)
> *Please bring the whole submission in line with the revised SOLUTION.md: the README.md in the pinned folder is still the earlier write-up (re-arrest for any monotone nonlocal bounded MCT kernel, activated rearrangements mathematically necessary, a parameter-free closure), and the issue's comparison text still calls the Laudicina-Janssen-Szamel restoration an artifact and the closure free of parameters, so please update or remove these statements, adjust the title to the narrower conclusion, and pin the new commit.*

### How Addressed
1. **Rewrote `README.md` to be 100% synced with revised `SOLUTION.md`:** Eliminated the stale Round-0 write-up from the materials folder; `README.md` now matches `SOLUTION.md` verbatim across all 7 sections plus a clean reproduction footer.
2. **Removed all stale Round-0 claims across every deliverable:** Verified programmatically (0 hits) that none of `SOLUTION.md`, `README.md`, or `verify.py` claim re-arrest for any monotone nonlocal bounded MCT kernel, that activated rearrangements are mathematically necessary in hard spheres, that the Laudicina–Janssen–Szamel (`arXiv:2512.13082`) restoration is an artifact, or that the hopping closure is parameter-free / free of parameters.
3. **Narrowed the title and sized all issue-synced sections to prevent truncation:** Updated the title in `SOLUTION.md`, `README.md`, and `## Updated Public Issue Metadata` above, and tightened `## Result` (3,382 chars), `## Which open part` (1,362 chars), `## Comparison with known results` (2,324 chars), and `## Sources` (2,409 chars) so every section updates cleanly in full on Issue #11680 without mid-sentence truncation.

---

## Reviewer Request 2 (Revision Round 2)
> *Please cite S.-H. Chong, arXiv:0807.4274 (Phys. Rev. E 78, 041501), for the hopping closure in SOLUTION.md and say what differs: its Eqs. (3b), (14) and (15) already use the same continued-fraction memory kernel with a collective hopping term proportional to [1 - sin(qa)/(qa)]/(f_q^s S_q), whereas your version takes the rate and jump length from ECNLE and omits the factor 1/f_q^s.*

### How Addressed
1. **Opened and verified S.-H. Chong (`arXiv:0807.4274`, Phys. Rev. E 78, 041501 (2008), DOI `10.1103/PhysRevE.78.041501`) directly from its full arXiv LaTeX source (`paper.tex`):**
   - Verified the exact algebraic equivalence of Chong's **Eq. (3b)**, $m_q(z) = m_q^{\mathrm{id}}(z)/[1 - \delta_q(z)m_q^{\mathrm{id}}(z)]$ (under Götze's convention $f(z) = i\int_0^\infty e^{izt}f(t)\,dt$, $\delta_q(z) = i\delta_q$), with our real-Laplace continued-fraction kernel $\hat{m}_k^{\mathrm{eff}}(s) = \hat{m}_k(s)/[1 + \delta_k \hat{m}_k(s)]$ ($s = -iz$).
   - Verified Chong's **Eqs. (7), (9)–(15)** deriving the self hopping kernel $\delta_q^s(z) = i\,w_{\mathrm{hop}} N_c [1 - \sin(qa)/(qa)] / f_q^s$ (Eq. 14) and collective hopping kernel $\delta_q(z) = \delta_q^s(z)/S_q = i\,w_{\mathrm{hop}} N_c [1 - \sin(qa)/(qa)]/(f_q^s S_q)$ (Eq. 15, neglecting distinct correlated jumps $\delta_q^{\mathrm{dist}}$), as well as Chong's **Eqs. (5)–(6)** (Flynn crystal phonon-assisted jump rate using the MCT longitudinal modulus $M_L[f_k]$ and empirical $\Delta^2 = 0.10$, with first-shell spacing $a$ and coordination number $N_c$, applied to Newtonian Lennard-Jones) and **Sec. IV** (already noting that homogeneous $\delta_q$ yields non-enhanced low-$T$ stretching $\beta_q \approx 0.76\text{--}0.80$).
2. **Explicitly credited S.-H. Chong (`arXiv:0807.4274`, Eqs. 3b, 14, 15) in `## Result`, `## Derivation` (§3.1–3.3), `## Comparison with known results`, and `## Sources`, stating every exact difference:**
   - Continued-fraction memory kernel (Eq. 3b) and collective Chudley–Elliott / de Gennes form (Eqs. 14–15) are Chong's (2008).
   - Our closure replaces Chong's Flynn crystal-phonon rate $w_{\mathrm{hop}} N_c$ and first-shell distance $a$ with Mirigian–Schweizer (2014, `arXiv:1402.5124`) ECNLE rate $\Gamma_{\mathrm{hop}}(\phi)$ (local cage barrier $F_B$ + collective elastic barrier $F_{\mathrm{el}}$, 1D Kramers MFPT, $g_{\mathrm{CS}}(1)$) and jump length $\Delta r(\phi) = r_B(\phi) - r_L(\phi)$, solved for Brownian and Newtonian 3D hard spheres (PY & VW).
   - Our baseline omits Chong's $1/f_q^s$ Lamb–Mössbauer factor (keeping $\delta_k(\phi)$ smooth below $\phi_c^{\mathrm{MCT}}$ where ideal-MCT $f_q^s$ vanishes).
3. **Added a direct quantitative comparison of omitting vs. restoring Chong's $1/f_k^s$ factor in `verify.py` (§3A–3C) and `SOLUTION.md`:**
   - Implemented an exact sub-cell $q$-integrated self-MCT solver `solve_self_mct_fs_exact` for the Lamb–Mössbauer factor $f_k^s(\phi)$ (preserving exact $f_k^s = 1 - k^2 r_s^2 + O(k^4)$ as $k \to 0$; held at critical $f_k^{s,c}$ for $\phi \le \phi_c^{\mathrm{MCT}}$) and evaluated $\delta_k^{\mathrm{Chong}-f^s} = \delta_k^{\mathrm{base}}/f_k^s(\phi)$ across the full crossover $\phi \in [0.44, 0.60]$:

| Metric (PY 3D hard spheres, $M=100$, $k^*=7.0$) | Baseline (no $1/f_k^s$) | Restoring Chong's $1/f_k^s$ |
|---|---:|---:|
| $\tau_{\mathrm{full}}(\phi_c^{\mathrm{MCT}} = 0.51591)$ | $5.22\,\tau_0$ | $3.42\,\tau_0$ ($0.6545\times$) |
| $\tau_{\mathrm{full}}(0.580)$ | $9.92\times 10^3\,\tau_0$ | $9.39\times 10^3\,\tau_0$ ($0.9466\times$) |
| $\tau_{\mathrm{full}}(0.600)$ | $2.32\times 10^6\,\tau_0$ | $2.24\times 10^6\,\tau_0$ ($0.9649\times$) |
| $\phi_{\mathrm{act},50}$ (ansatz-sensitive) | $0.4836$ | $0.4761$ |
| $\phi_{\mathrm{el},50}$ (barrier-driven invariant) | $0.5456$ | $0.5456$ |
| $\phi_c^{\mathrm{app}}$ ($R^2$) | $0.5695$ ($0.9622$) | $0.5680$ ($0.9477$) |
| Brambilla Exp / MC unshifted $\log_{10}$ RMS | $0.878$ / $0.775$ dec | $0.953$ / $0.852$ dec |
| Brambilla Exp / MC shifted $\log_{10}$ RMS ($\Delta\phi$) | $0.524$ ($+0.0215$) / $0.410$ ($+0.0190$) | $0.505$ ($+0.0225$) / $0.395$ ($+0.0210$) |
| High-$\phi$ steepness $\tau(0.595)/\tau(0.580)$ | $45.9\times$ | $46.6\times$ (Exp $565\times$, MC $255\times$) |
| Weysser $F(7.4,t)$ RMS at $\phi=0.585$ ($\beta_K$) | $0.1151$ ($\beta_K = 0.986$) | $0.1145$ ($\beta_K = 0.984$; Weysser $0.638$) |
| High-$q$ dispersion $\tau_{18.2}/\tau_{7.4}$ at $\phi=0.585$ | $0.0816$ | $0.0708$ (Weysser $0.1257$) |

---

## Verification & Runtime Hygiene (Revision 2)
- `verify.py` (Python 3 stdlib + `numpy` + `scipy` ONLY; no network, no `numba`) was executed from `/tmp` with `python3 -W error -u /workspace/submission/PC-001851/verify.py`: **exit code 0**, **zero warnings**, wall time **102.46s** (323 CPU-s across 10 workers; ~35–45s on an unloaded 10-vCPU judge container, well inside the 300s timeout).
- Added Anderson(1) per-step fixed-point acceleration and 10-worker task unpacking without altering any discretization or convergence tolerance (all baseline Section 1–3 numbers match Revision 1 to all printed digits).
- All Revision 1 resolutions (Theorem 1B exact $p_{++}^\ge$ dichotomy with $\alpha = -1$ lattice/continuum melting counterexample, Eq. 597 non-monotonicity witnesses, restatement of Result 1 strictly for the postulated bounded model, published hard-sphere benchmarks against Brambilla 2009 / El Masri 2009 / Berthier–Witten 2009 / Weysser 2010 / Mirigian–Schweizer 2014, and sensitivity audit now expanded to 9 ansätze) remain intact and verified.
