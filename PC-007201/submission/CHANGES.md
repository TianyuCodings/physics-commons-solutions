# Changes Made in Revision 1 of PC-007201 (Issue #13046)

This revision directly addresses all three reviewer requests from Issue `#13046` on `OpenRSI-Foundation/physics-commons` (`2026-12-29T19:57:12Z`) and updates both `SOLUTION.md` and `verify.py` so that every number is reproduced independently with zero external dependencies and exit code `0`.

---

## Request 1: Restate the headline result to cover all sensitivity variants (`TKE25-NRV`, `NoArt(Q>-15)`, etc.) rather than claiming model-dependent limits or an unconditional resolution

### What was changed
- **Headline framing retracted & restated:** Removed the unconditional claims of "We resolve the $10^4\text{--}10^5\times$ discrepancy", "reconciling microscopic SMF with Langevin ($\le 1\text{ pb}$)", "`>99.999%` artifact fraction", "`<= 1.5 pb` ($Z=104$) / `<= 41 fb` ($Z=105$) limits", and "`>= 4 orders of magnitude` margin below fusion".
- **Ceiling-free vs. model-dependent separation:**
  - **Ceiling-free diagnosis (no phase-space ceiling required):** Added an explicit neutron-number decomposition of the *unmodified* `arXiv:2411.10846` cascade (`Table 1`, verified in `verify.py` Pillar 2), showing that **$96.9\%\text{--}99.4\%$** (`Unm Gem J30`) / **$98.3\%\text{--}99.6\%$** (`Unm Gem J10`) of the published $Z=104\text{--}108$ yield sits at $N < 156$ (and **$99.96\%\text{--}99.999\%$** at $N < 160$ for `J30`), leaving genuine neutron-rich $N \ge 160$ yields at only $3.10\text{ pb}$ (`J30`) / $15.3\text{ pb}$ (`J10`) for $Z=104$ and $2.59\text{ / }1.82\text{ pb}$ for $Z=106$.
  - **Full 11-variant sensitivity envelope (`Table 3`, verified in `verify.py` Pillar 3):** Explicitly included `TKE25-NRV` and `NoArt(Q>-15)` in the headline `## Result` and all summary tables, plus four diagnostic bridge variants (`NoArt(Q>-15, all E*)` at `Gem J10` and `NRV J10`, `PS12+Coul` at `Gem J30` and `NRV J10`, and `TKE25-corr NRV`) that explain *why* `NoArt(Q>-15)` (via the $E^*_2 \ge 15\text{ MeV}$ cut leak) and `TKE25-NRV` (via uncorrelated cold-TKE / hot-variance pairing near $^{208\text{--}210}\mathrm{Pb}$) exceed $1\text{ pb}$ while keeping them inside the reported envelope because `arXiv:2411.10846` lacks the microscopic $(N,Z)$–$\mathrm{TKE}$ covariance matrix.
  - **Updated fusion-evaporation margin (`Table 4`, verified in `verify.py` Pillar 5):** Replaced the single-model `>= 4 orders of magnitude` claim with the full-envelope ratio `[Min .. Max] / Fus` and worst-case margin `Fus / Max` across our directly computed $Z=102\text{--}108$ grid (plus $Z=110$ boundary check and computed SMF primary peaks for $Z=113\text{--}118$ outside the $Z \le 110$ FRDM95 cascade grid), showing that even the highest mitigation variant remains **$32.2\times$ to $141.2\times$ below** experimental cold fusion across $Z=104\text{--}108$, while lower-envelope variants lie $9\times 10^5\times$ to $2\times 10^{12}\times$ below.
  - **High-$N$ tail toward $N = 184$:** Verified explicitly across all 14 tested variants (`Unm30`, `Unm10`, `PS12+C N10`, and all 11 variants in Table 3) that for $Z=104\text{--}108$, all 12 artifact-mitigated variants plus `Unm30` stay at $\le 1.85\text{ fb}$ (`1.845 fb`) at $N \ge 176$ and $\le 0.233\text{ fb}$ (`0.233 fb`) at $N \ge 178$ (and including `Unm10`, all 14 variants stay at $\le 2.89\text{ fb}$ at $N \ge 176$ and $\le 0.388\text{ fb}$ at $N \ge 178$).

### Old vs. new numbers (Request 1)
| Quantity | Previous `SOLUTION.md` | Revised `SOLUTION.md` (Full 11-Variant Envelope) |
|---|---|---|
| $Z=104$ (Rf) mitigated yield | `1.46 pb` (`PS12 Gem J30`), `0.172 pb` (`PS12 NRV`), claimed `<= 1.5 pb` | **`0.011 pb` (`PS12-NRV(-1)`) to `0.311 nb` (`TKE25-NRV`)**, including `0.180 nb` (`NoArt(Q>-15)`), `32.5 pb` (`NoArt(all)G10`), `13.9 pb` (`PS12-Gem J10`), `7.78 pb` (`PS12+Coul G30`), `1.46 pb` (`PS12-Gem J30`), `0.400 pb` (`TKE25-corr`), `0.259 pb` (`NoArt(all)N10`), `0.172 pb` (`PS12-NRV(0)`) |
| $Z=105$ (Db) mitigated yield | `40.8 fb` (`PS12 Gem J30`), `1.23 fb` (`PS12 NRV`), claimed `<= 41 fb` | **`0.242 fb` (`PS12-NRV(-1)`) to `56.7 pb` (`NoArt(Q>-15)`)**, including `2.53 pb` (`NoArt(all)G10`), `2.52 pb` (`TKE25-NRV`), `2.27 pb` (`PS12-Gem J10`), `0.256 pb` (`PS12+Coul G30`), `40.8 fb` (`PS12-Gem J30`), `11.4 fb` (`TKE25-corr`), `1.23 fb` (`PS12-NRV(0)` & `NoArt(all)N10`) |
| $Z=106$ (Sg) mitigated yield | `14.4 fb` (`PS12 Gem J30`), `0.053 fb` (`PS12 NRV`) | **`2.32×10⁻³ fb` (`NoArt(all)N10`) to `13.5 pb` (`NoArt(Q>-15)`)**, including `4.03 pb` (`TKE25-NRV`), `0.212 pb` (`PS12-Gem J10`), `0.187 pb` (`NoArt(all)G10`), `14.6 fb` (`PS12+Coul G30`), `14.4 fb` (`PS12-Gem J30`), `0.918 fb` (`TKE25-corr`), `0.053 fb` (`PS12-NRV(0)`) |
| $Z=108$ (Hs) mitigated yield | `0.135 fb` (`PS12 Gem J30`), `4.45×10⁻⁴ fb` (`PS12 NRV`) | **`2.70×10⁻⁵ fb` (`NoArt(all)N10`) to `0.717 pb` (`NoArt(Q>-15)`)**, including `29.6 fb` (`TKE25-NRV`), `2.95 fb` (`PS12-Gem J10`), `0.135 fb` (`PS12-Gem J30`) |
| $Z \ge 104$ artifact / reduction fraction | Unconditional `>99.999%` (`4.4×10^4×` to `>10^7×`) | **`99.57%` to `>99.999%`** matching-$J$ total-yield reduction (`209×` to `5.8×10^6×` peak reduction relative to `Unm Gem J30` at $Z=104$; `440×` to `1.0×10^8×` at $Z=105$; `815×` to `4.7×10^9×` at $Z=106$); ceiling-free unmodified $N < 156$ fraction is `96.9%–99.4%` (`J30`) / `98.3%–99.6%` (`J10`) |
| Comparison to `1 pb` Langevin bound | Claimed reconciliation `<= 1 pb` | **Narrowed to a model-dependent band straddling `1 pb`** (not uniquely resolved without coupled $(N, Z, \mathrm{TKE}, J)$ transport) |
| Margin below cold fusion ($Z=104\text{--}108$) | Claimed $\ge 4$ orders of magnitude ($10^{-4}$ to $10^{-9}$) | **$32.2\times$ to $141.2\times$ below** at upper envelope (`TKE25-NRV` / `NoArt(Q>-15)`), down to **$9\times 10^5\times$ to $2\times 10^{12}\times$ below** at lower envelope (`PS12-NRV(-1)` / `NoArt(all)N10`) |
| `P2/Eq` orientation sensitivity ($Z=98\text{--}106$) | Checked on `Pri`, `Unm`, `PS12-Gem J30` (`0.78–1.35×`) | Verified $O(1)$ across **all** model classes: **`0.675–1.350×`** (`Pri`, `Unm30`, `NoArt`, `TKE25-NRV`, `PS12-Gem J30`, `PS12-NRV`) |

---

## Request 2: Derive or validate the phase-space ceiling `min(P_SMF, P_peak exp[dS])` against Table 4 measured peaks of `arXiv:2411.10846`, or demote it to a heuristic sensitivity test

### What was changed
- **Direct Table 4 experimental calibration audit (`Table 2`, verified in `verify.py` Pillar 3):** Added a dedicated benchmark comparing all models directly against the measured peak cross sections in Table 4 of `arXiv:2411.10846` ($^{251}\mathrm{Cf}$ $1.87\text{ mb}$, $^{252}\mathrm{Es}$ $0.02\text{ mb}$, $^{254}\mathrm{Fm}$ $0.002\text{ mb}$, $^{257}\mathrm{Md}$ $0.0002\text{ mb}$).
- **Explicit demotion to heuristic lower-envelope sensitivity test:** Because `PS12` fails experimental validation on Table 4 — undershooting measured Cf–Md peaks by **`2.7–48.8×`** (`PS12 Gem J30`) and **`9.6–483×`** (`PS12 NRV J10`) — and because it relies on an unvalidated global compound-nucleus thermalization assumption at fixed $\overline{\mathrm{TKE}}(\ell)$ (which omits exit-channel Coulomb shifts $\Delta V_C$, pairing attenuation, and non-equilibrium transfer temperatures), we **explicitly classify `min(P_SMF, P_peak exp[dS])` as an unvalidated heuristic lower-envelope sensitivity test** rather than a proof or resolution.
- **Coulomb-shift diagnostic (`PS12+Coul`):** Also tested adding an exit-channel Coulomb-energy shift $\Delta V_C = e^2(Z_1 Z_2 - \overline{Z}_1\overline{Z}_2)/R_{\mathrm{scis}}$ ($R_{\mathrm{scis}} = 16.5\text{ fm}$), showing that while `PS12+Coul Gem J30` moves Es, Fm, Md within `0.57–2.0×` of Table 4, it still undershoots Cf by `6.7×` (`PS12+Coul NRV J10` still undershoots all four by `2.7–138×`) and pushes $Z=104$ Rf to `7.78 pb` ($> 1\text{ pb}$), reinforcing that post-hoc ceilings cannot uniquely validate a sub-pb resolution.

### Old vs. new numbers (Request 2)
| Element ($Z$) | Table 4 Measured (`2411`) | `PS12 Gem J30` (`Exp/Model`) | `PS12 NRV(0) J10` (`Exp/Model`) | `PS12+Coul Gem J30` (`Exp/Model`) | `TKE25-NRV` (`Exp/Model`) |
|---|---:|---:|---:|---:|---:|
| Cf ($Z=98$) | $^{251}$ $1.87\text{ mb}$ | $^{252}$ $0.308\text{ mb}$ (**`6.1×` low**) | $^{252}$ $8.51\times 10^{-2}\text{ mb}$ (**`22.0×` low**) | $^{252}$ $0.279\text{ mb}$ (`6.7×` low) | $^{252}$ $0.140\text{ mb}$ (`13.3×` low) |
| Es ($Z=99$) | $^{252}$ $0.02\text{ mb}$ | $^{255}$ $2.67\times 10^{-3}\text{ mb}$ (**`7.5×` low**) | $^{253}$ $2.53\times 10^{-4}\text{ mb}$ (**`79.1×` low**) | $^{255}$ $1.49\times 10^{-2}\text{ mb}$ (`1.3×` low) | $^{253}$ $1.80\times 10^{-4}\text{ mb}$ (`111×` low) |
| Fm ($Z=100$) | $^{254}$ $0.002\text{ mb}$ | $^{256}$ $7.34\times 10^{-4}\text{ mb}$ (**`2.7×` low**) | $^{256}$ $2.09\times 10^{-4}\text{ mb}$ (**`9.6×` low**) | $^{254}$ $3.52\times 10^{-3}\text{ mb}$ (`0.57×`) | $^{256}$ $1.61\times 10^{-4}\text{ mb}$ (`12.4×` low) |
| Md ($Z=101$) | $^{257}$ $0.0002\text{ mb}$ | $^{259}$ $4.10\times 10^{-6}\text{ mb}$ (**`48.8×` low**) | $^{259}$ $4.14\times 10^{-7}\text{ mb}$ (**`483×` low**) | $^{257}$ $1.02\times 10^{-4}\text{ mb}$ (`2.0×` low) | $^{261}$ $7.82\times 10^{-7}\text{ mb}$ (`256×` low) |
| Methodological status | — | Previous: "resolves the discrepancy" | **Revised: unvalidated heuristic lower-envelope sensitivity test** | Diagnostic Coulomb-shifted test (`Rf = 7.78 pb`) | Also fails Table 4 (`12–256×` low) |

---

## Request 3: Correct the statement that the unmodified cascade reproduces the published `arXiv:2411.10846` peaks within `1.0–1.6×` for $Z=98\text{--}108$

### What was changed
- **Corrected reproduction statement:** Replaced "within $1.0\text{--}1.6\times$" with the computed range **`0.64–2.87×`** (factor magnitude $1.0\text{--}2.9\times$) for `Unm Gem J30` across $Z = 98\text{--}108$, explicitly highlighting **Es ($1.93\times$: $0.154$ vs. $0.08\text{ mb}$)** and **Md ($2.87\times$: $2.87\times 10^{-3}$ vs. $1.0\times 10^{-3}\text{ mb}$)** against the 1-significant-digit Table 4 entries, and **$0.64\text{--}1.10\times$** against Figs. 10–11 for $Z=102\text{--}108$.
- **Added `Unm Gem J10` side-by-side in `Table 1` and `verify.py` Pillar 2:** Showed that `Unm Gem J10` reproduces Table 4 within **`0.54–1.52×`** (Cf $0.92\times$, Es $1.28\times$, Fm $0.54\times$, Md $1.52\times$) and Figs. 10–11 within **`0.31–0.64×`**, explaining the physical reason for the $J$-dependence in terms of $\ell$-dependent angular-momentum transfer (lower spin $J_2$ at quasi-elastic waves feeding Cf–Md vs. $J_2 \sim 30\hbar$ at $\ell = 440\text{--}520\hbar$ feeding $Z=102\text{--}108$).

### Old vs. new numbers (Request 3)
| Element ($Z$) | Published `2411` Sec (mb) | `Unm Gem J30` (mb) | `J30 / Pub` | `Unm Gem J10` (mb) | `J10 / Pub` |
|---|---:|---:|---:|---:|---:|
| 98 (Cf) | $6.00\times 10^{-1}$ (T4) | $8.64\times 10^{-1}$ | **`1.44×`** | $5.51\times 10^{-1}$ | `0.92×` |
| 99 (Es) | $8.00\times 10^{-2}$ (T4) | $1.54\times 10^{-1}$ | **`1.93×`** *(prev. missed in `1.0–1.6×`)* | $1.02\times 10^{-1}$ | `1.28×` |
| 100 (Fm) | $2.00\times 10^{-2}$ (T4) | $1.66\times 10^{-2}$ | **`0.83×`** (`1.20×` low) | $1.08\times 10^{-2}$ | `0.54×` |
| 101 (Md) | $1.00\times 10^{-3}$ (T4) | $2.87\times 10^{-3}$ | **`2.87×`** *(prev. missed in `1.0–1.6×`)* | $1.52\times 10^{-3}$ | `1.52×` |
| 102 (No) | $\sim 6.0\times 10^{-4}$ (Fig. 11) | $5.91\times 10^{-4}$ | **`0.98×`** | $2.33\times 10^{-4}$ | `0.39×` |
| 103 (Lr) | $\sim 3.0\times 10^{-4}$ (Fig. 11) | $1.91\times 10^{-4}$ | **`0.64×`** (`1.57×` low) | $9.26\times 10^{-5}$ | `0.31×` |
| 104 (Rf) | $\sim 8.5\times 10^{-5}$ (Fig. 11) | $6.48\times 10^{-5}$ | **`0.76×`** (`1.31×` low) | $3.02\times 10^{-5}$ | `0.36×` |
| 105 (Db) | $\sim 3.8\times 10^{-5}$ (Fig. 11) | $2.49\times 10^{-5}$ | **`0.66×`** (`1.53×` low) | $1.31\times 10^{-5}$ | `0.34×` |
| 106 (Sg) | $\sim 1.0\times 10^{-5}$ (Fig. 10) | $1.10\times 10^{-5}$ | **`1.10×`** | $4.68\times 10^{-6}$ | `0.47×` |
| 108 (Hs) | $\sim 2.0\times 10^{-6}$ (Fig. 10) | $2.17\times 10^{-6}$ | **`1.09×`** | $1.29\times 10^{-6}$ | `0.64×` |
| **Overall $Z=98\text{--}108$** | — | Previous claim: `1.0–1.6×` | **Revised: `0.64–2.87×` (factor `1.0–2.9×`)** | — | `0.54–1.52×` (T4), `0.31–0.64×` (Figs. 10–11) |

---

## Additional Verification & Citation Hygiene Improvements
- **Direct source-line & physics fidelity:** Corrected GEMINI++ line numbers (`Yrast.cpp` L1287–1290; `Yrast.cpp` L871–874 & L904–916; `Nucleus.cpp` L1402–1407), aligned `verify.py` `LevelDensity.cpp` parameters (`JCRIT = 14.0` and `U + shiftP <= 0` early return in `getU_vec`), fixed the kinematic prefactor rounding (`6.016×10⁻³ mb`) and `Z=105` `Frac(N<160)` rounding (`99.9985%`), distinguished $E^* \ge 174.4\text{ MeV}$ from $\overline{\mathrm{TKEL}} \ge 175.1\text{ MeV}$ in $^{250}\mathrm{Cf}+{}^{232}\mathrm{Th}$ while verifying multi-spin survival across $J = 0, 10, 30\hbar$, and replaced uncomputed `Z=113–118` Table 4 placeholders with explicit `Z <= 110` grid-boundary values plus computed `P2` SMF primary peaks.
- **100% opened-source citation hygiene:** Trimmed `## Sources` strictly to the 12 sources downloaded, opened, and audited locally, corrected the authors of `arXiv:2405.08098` (P.-H. Chen, C. Geng, Z.-X. Yang, X.-H. Zeng, and Z.-Q. Feng), corrected the title/metadata of `arXiv:2102.08793v2` (F. P. Heßberger, "Aspects on Identification, Decay Properties and Nuclear Structure of the Heaviest Nuclei") and added the title of `arXiv:2609.25621`, ensured all 12 listed sources are explicitly cited in the body (including `arXiv:1003.1791` and `arXiv:1605.07393`), and audited all 84 rows of `TABLE_UCM_RAW` and 52 rows of `TABLE_CFTH_RAW` programmatically against the downloaded LaTeX sources of `arXiv:2411.10846` and `arXiv:2210.09106` (`OSTI 1908335`).
- **End-to-end verification:** `python3 verify.py` (verified from `/tmp`) executes cleanly with exit code `0` in `20.28 s` (`~21 s` wall time), verifying every number in `SOLUTION.md` and `CHANGES.md`.
