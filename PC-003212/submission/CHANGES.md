# Revision Summary for PC-003212 (Issue #11736 — Revision Round 2)

This document summarizes how the Reviewer Request from **Revision Round 2** on Issue #11736 has been addressed in `SOLUTION.md` and `verify.py`. All three Revision Round 1 corrections (Guilet–Ogilvie continuous low-$\beta_0$ BVP and runaway-advection thresholds, withdrawal of the cross-method 3C 120 vs. PG 1229+204 ratio + radio-loudness $R$ coupling, and model-dependent framing of radiation batteries and MRI dynamos) remain completely intact. Every number below is reproduced verbatim by running `python3 -B verify.py` (exit code `0`).

---

## Revision Round 2 — Reviewer Request 1 (Verbatim)

> 1. Please correct the mass-spin statistic (Result item 5, Derivation Section 5 item 3, Comparison; verify.py lo_seyf/hi_mass): the quoted 86.7% versus 30.8% (Fisher p = 0.0037) uses only 28 of the 51 black holes, leaving out M < 1.7e6 (4/14 with a* >= 0.88) and 3e7 to 1e8 solar masses (5/9), whereas all objects split at 1e8 give 22/38 versus 4/13 (one-sided p = 0.085, two-sided p = 0.12). Either justify these bins independently of the outcome and report the full-sample result beside them, or withdraw the significant-drop claim and the conclusions that rest on it.

---

## Audit & Resolution: Withdrawal of the Significant High-Mass Spin-Drop Claim

### 1. Primary-Source Literature Check (No Independent Basis for the 28/51 Bins)
Inspecting the full primary texts of Sisk-Reynés et al. (2026, `arXiv:2605.13949`, source of the 51-SMBH catalog), Reynolds (2021, ARA&A 59, 117, `arXiv:2011.08948`), Mallick et al. (2022, MNRAS 513, 4361, `arXiv:2203.04522`), and Piotrowska et al. (2024, Front. Astron. Space Sci. 11, 1324796, `arXiv:2311.04752`) confirms that:
- Neither the $[1.7\times 10^6, 3\times 10^7)\,M_\odot$ vs. $\ge 10^8\,M_\odot$ bin pair nor the $a_* \ge 0.88$ spin threshold is pre-specified in Sisk-Reynés et al. (2026). Cutting at $1.7\times 10^6\,M_\odot$ excluded all 13 low-mass AGN of Mallick et al. (2022, $M_{\rm BH} \in [0.32, 1.6]\times 10^6\,M_\odot$) plus Mrk 359 ($1.1\times 10^6\,M_\odot, a_* = 0.66$), removing a bin with $4/14 = 28.6\%$ high spin (*lower* than $M_{\rm BH} \ge 10^8\,M_\odot$), while omitting $3\times 10^7 \le M_{\rm BH} < 10^8\,M_\odot$ dropped another 9 sources ($5/9 = 55.6\%$).
- Moreover, Sisk-Reynés et al. (2026) and Piotrowska et al. (2024) explicitly caution that the current archival X-ray reflection catalog—where $29/51$ entries are lower limits ($a_* > a_{\min}$) and only $22/51$ have well-defined upper and lower bounds—is too heterogeneous to support formal correlation tests or statistically decisive population-level mass–spin conclusions.

Accordingly, we **withdraw** the prior significant high-mass spin-drop claim ($86.7\%$ vs. $30.8\%$, Fisher $p = 0.0037$) and all conclusions resting on it, report the complete 51-SMBH breakdown and full-sample tests transparently, and reframe MAD-driven high-mass spin moderation strictly as a theoretical prediction for future uniform X-ray spin surveys (e.g., *NewAthena*).

### 2. Full 51-SMBH Mass–Spin Breakdown (All Four Intervals, Zero Objects Omitted)

| Mass range ($M_\odot$) | $N$ (well-def / LL) | $a_* \ge 0.88$ | $a_* \ge 0.90$ | Median $a_*$ |
| :--- | :--- | :--- | :--- | :--- |
| $M_{\rm BH} < 1.7\times 10^6$ | 14 (13 / 1) | $4/14$ ($28.6\%$) | $4/14$ ($28.6\%$) | $0.765$ |
| $1.7\times 10^6 \le M_{\rm BH} < 3\times 10^7$ | 15 (2 / 13) | $13/15$ ($86.7\%$) | $11/15$ ($73.3\%$) | $0.920$ |
| $3\times 10^7 \le M_{\rm BH} < 10^8$ | 9 (1 / 8) | $5/9$ ($55.6\%$) | $5/9$ ($55.6\%$) | $0.900$ |
| $M_{\rm BH} \ge 10^8$ | 13 (6 / 7) | $4/13$ ($30.8\%$) | $4/13$ ($30.8\%$) | $0.760$ |
| **All 51 SMBHs** | **51 (22 / 29)** | **$26/51$ ($51.0\%$)** | **$24/51$ ($47.1\%$)** | **$0.880$** |

### 3. Before vs. After Statistical Numbers (`verify.py` Section 1D)

| Quantity / Test | Previous Submission (Revision 1) | Revised Submission (Revision 2) |
| :--- | :--- | :--- |
| Primary mass–spin claim | "Significant drop" $13/15$ ($86.7\%$) vs. $4/13$ ($30.8\%$), Fisher $p = 0.0037$ (28/51 BHs; `lo_seyf`/`hi_mass`) | **Withdrawn.** No statistically significant high-mass drop in the full 51-SMBH catalog |
| Full sample ($N=51$), split at $10^8\,M_\odot$, $a_* \ge 0.88$ | Not reported | **$22/38$ ($57.9\%$) vs. $4/13$ ($30.8\%$)**; Fisher $p_{\rm 1s} = 0.0853$, $p_{\rm 2s} = 0.1164$ |
| Full sample ($N=51$), split at $10^8\,M_\odot$, $a_* \ge 0.90$ | Not reported | **$20/38$ ($52.6\%$) vs. $4/13$ ($30.8\%$)**; Fisher $p_{\rm 1s} = 0.1489$, $p_{\rm 2s} = 0.2111$ |
| Full sample ($N=51$), split at $3\times 10^7\,M_\odot$, $a_* \ge 0.88$ | Not reported | **$17/29$ ($58.6\%$) vs. $9/22$ ($40.9\%$)**; Fisher $p_{\rm 1s} = 0.1660$, $p_{\rm 2s} = 0.2640$ |
| Full sample ($N=51$), split at $3\times 10^7\,M_\odot$, $a_* \ge 0.90$ | Not reported | **$15/29$ ($51.7\%$) vs. $9/22$ ($40.9\%$)**; Fisher $p_{\rm 1s} = 0.3150$, $p_{\rm 2s} = 0.5730$ |
| Full sample ($N=51$) rank correlation | Not reported | **Spearman $\rho = -0.0160$ ($p = 0.9111$)**; **Kendall $\tau = -0.0159$ ($p = 0.8707$)** |
| Full sample ($N=51$) Mann–Whitney U ($<10^8$ vs. $\ge 10^8\,M_\odot$) | Not reported | Median $0.900$ vs. $0.760$; **$p_{\rm 1s} = 0.1734$, $p_{\rm 2s} = 0.3468$** |
| RQ-only ($N=48$) at $10^8\,M_\odot$ | Not reported | $a_* \ge 0.88$: $20/36$ ($55.6\%$) vs. $3/12$ ($25.0\%$), $p_{\rm 1s} = 0.0653, p_{\rm 2s} = 0.0978$ ($a_* \ge 0.90$: $18/36$ vs. $3/12$, $p_{\rm 1s} = 0.1191, p_{\rm 2s} = 0.1846$; Spearman $\rho = -0.0439, p = 0.7671$) |
| Well-constrained only ($N=22$, no lower limits) at $10^8\,M_\odot$ | Not reported | **$5/16$ ($31.2\%$) vs. $1/6$ ($16.7\%$)**; $p_{\rm 1s} = 0.4586, p_{\rm 2s} = 0.6341$ (Spearman $\rho = +0.1855, p = 0.4086$) |
| Known-status wrt $a_* \ge 0.88$ ($N=42$, dropping 9 LLs $<0.88$) | Not reported | **$22/33$ ($66.7\%$) vs. $4/9$ ($44.4\%$)**; $p_{\rm 1s} = 0.2023, p_{\rm 2s} = 0.2653$ |
| Reynolds/Bambi subset ($N=38$, excl. 13 Mallick+22), $a_* \ge 0.90$ | Not reported | $10^8\,M_\odot$: $16/25$ vs. $4/13$ ($p_{\rm 1s} = 0.0539, p_{\rm 2s} = 0.0869$); $3\times 10^7\,M_\odot$: $11/16$ vs. $9/22$ ($p_{\rm 1s} = 0.0852, p_{\rm 2s} = 0.1119$); MWU $p_{\rm 1s} = 0.0926, p_{\rm 2s} = 0.1852$ |
| High-spin RQ count (spin paradox basis; retained) | $21/48$ ($43.8\%$) RQ AGN with $a_* \ge 0.90$ | **$21/48$ ($43.8\%$) RQ AGN with $a_* \ge 0.90$** ($23/48 = 47.9\%$ with $a_* \ge 0.88$), noting flux-limited radiative-efficiency selection bias |
| `verify.py` assertion | `assert n_rq_hi90 == 21 and p_spin_mass < 0.01` (on `lo_seyf`/`hi_mass`) | Deleted `lo_seyf`/`hi_mass` test; asserts full 51-BH partition (`14+15+9+13=51`), `22/38` vs. `4/13` with `p_1s > 0.05, p_2s > 0.10`, flat Spearman `abs(rho) < 0.05`, and non-significant well-constrained 22-BH split |

### 4. Sections & Files Updated
- **`SOLUTION.md`:**
  - `## Result` (item 5): Retitled from *"Two-Way Resolution of the Spin Paradox"* to *"Spin-Evolution Implications"*, removed the $86.7\%$ vs. $30.8\%$ ($p = 0.0037$) drop claim, reported the full 51-SMBH statistics ($22/38$ vs. $4/13$, $p_{\rm 1s} = 0.0853, p_{\rm 2s} = 0.1164$, non-monotonic $4/14$ low-mass and $5/9$ intermediate bins, Spearman $\rho = -0.0160$, well-constrained $5/16$ vs. $1/6$), and reframed high-mass MAD spin moderation as a theoretical prediction.
  - `## Which open part`: Added an explicit open-item bullet explaining that testing population-level high-mass spin moderation awaits uniform future X-ray spin surveys (*NewAthena*) + hierarchical Bayesian population modeling.
  - `## Derivation` (Section 5 heading & item 3): Retitled Section 5, added the full 4-bin 51-SMBH table, reported all full-sample Fisher/Spearman/Kendall/Mann–Whitney tests plus censoring and sub-sample sensitivity checks, and explicitly withdrew the prior significant-drop claim.
  - `## Verification`: Updated Section 1 summary to reflect the new full-sample 51-SMBH output and assertions.
  - `## Sources`: Added Mallick et al. (2022, `arXiv:2203.04522`) and Piotrowska et al. (2024, `arXiv:2311.04752`), updated Vyas & Pe'er (2026) to its published ApJ citation (`ApJ 1006, 120`), and removed the local scratch-directory path reference.
  - `## Comparison with known results`: Updated the prior-submission note to Revision 2, added comparison with Sisk-Reynés et al. (2026), Mallick et al. (2022), and Piotrowska et al. (2024) on the non-significant full-sample mass–spin plane, and removed the withdrawn $86.7\% \to 30.8\%$ ($p = 0.0037$) claim from the closing synthesis.
- **`verify.py`:**
  - Updated header to Revision 2 and imported `kendalltau`.
  - Replaced `lo_seyf`/`hi_mass` and `assert p_spin_mass < 0.01` in Section 1D with the complete 4-bin 51-SMBH table, full-sample Fisher/Spearman/Kendall/Mann–Whitney tests, RQ-only/censoring/Reynolds38 sensitivity checks, and honest full-sample assertions.
