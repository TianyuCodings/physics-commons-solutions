# Summary of Revisions for PC-002646 (Issue #11409, Revision Round 2)

This revision addresses Reviewer Request #1 on `OpenRSI-Foundation/physics-commons#11409` (revision round 2) in full, audits **every single one of the 16 sources** in `SOLUTION.md` directly against its arXiv source page (`arxiv.org/abs/<id>` and arXiv API) and published DOI metadata (`doi.org` CSL JSON and publisher redirects), fixes all additional bibliographic and inline equation-number errors uncovered during the audit, updates `verify.py` comments accordingly, and syncs `README.md` cleanly to the revised `SOLUTION.md`. All physics, derivations, and numerical results from Revision Round 1 are preserved intact and re-verified (`verify.py` exits `0` in `0.70 s`).

---

## Response to Reviewer Request 1 (Revision Round 2)

> *1. Please correct two reference titles in SOLUTION.md: arXiv:2409.16575, one of your five benchmarks, is "Impact of the Out-of-Plane Flow Shear on Magnetic Reconnection at the Flanks of Earth's Magnetopause" (the shear is out of plane, not in plane as your title says), and arXiv:2612.00889 is "Electron and ion heating and the energy partition in asymmetric antiparallel magnetic reconnection" (please also check the journal you give for it), then check the other entries against their source pages.*

### Primary Corrections Directly Requested
1. **Ref. 13 — Liang et al. (2024, `arXiv:2409.16575`):**
   - **Old:** `Liang, H., Chen, L.-J., Bessho, N., & Ng, J. (2024), *Asymmetric Magnetic Reconnection with In-Plane Flow Shear*, [arXiv:2409.16575]`
   - **New:** `Liang, H., Chen, L.-J., Bessho, N., & Ng, J. (2024), *Impact of the Out-of-Plane Flow Shear on Magnetic Reconnection at the Flanks of Earth's Magnetopause*, J. Geophys. Res. Space Physics 129, e2024JA033154, DOI: 10.1029/2024JA033154, [arXiv:2409.16575]`
   - **Content & benchmark verification:** Re-read the full 20-page PDF of `arXiv:2409.16575` (Secs. 2, 3.1, 3.2, Figs. 3b, 4, 6f). Confirmed that the paper studies **out-of-plane** flow shear ($u_{\rm msh} = u_z$), that the benchmark run $M_A = 0$ used in `SOLUTION.md` and `verify.py` has $u_1 = u_2 = u_{\rm msh} = 0$ (strictly zero shear flow of any kind, $B_g = 0$, $b=1/3, \nu=2, \beta_2=8/9, \beta_1=16.0, f_i=2/3, m_i/m_e=25$, box $51.2\times 25.6\,d_i$, steady Cassak–Shay rate $0.026$, peak $\sim 0.031$, measured IDR aspect ratio $\delta/L \approx 0.10$), and that no body text in `SOLUTION.md` or `verify.py` misdescribed Liang et al. (2024) as in-plane shear. Added an explicit parenthetical clarification in `## Sources` #13 (`$M_A = 0$ zero-out-of-plane-flow-shear baseline`).
2. **Ref. 16 — Abova-Volkova et al. (2026, `arXiv:2612.00889`):**
   - **Old:** `Abova-Volkova, M., Cassak, P. A., Haggerty, C. C., & Shay, M. A. (2026), *Energy Partition in Asymmetric Collisionless Magnetic Reconnection*, Phys. Plasmas, [arXiv:2612.00889]`
   - **New:** `Abova-Volkova, A., Cassak, P. A., Haggerty, C. C., & Shay, M. A. (2026), *Electron and ion heating and the energy partition in asymmetric antiparallel magnetic reconnection*, Phys. Plasmas 33, 122111, DOI: 10.1063/5.0354821, [arXiv:2612.00889]`
   - **Verification:** Corrected three errors in this entry: (i) wrong first-author initial (`M.` $\to$ `A.`, Alexandra Abova-Volkova); (ii) wrong title; (iii) bare `Phys. Plasmas` without volume/article/DOI — checked both `arXiv:2612.00889` (which states `accepted for publication in Physics of Plasmas`) and the published record via `https://doi.org/10.1063/5.0354821` (which resolves to `https://pubs.aip.org/pop/article/33/12/122111/3410512/Electron-and-ion-heating-and-the-energy-partition`, *Physics of Plasmas* Vol. 33, Issue 12, article 122111, Dec 2026).

### Additional Bibliographic Discrepancies Found & Fixed Across All 16 References

Every single entry in `## Sources` was checked against both `https://arxiv.org/abs/<id>` (and the arXiv Atom API) and `https://doi.org/<doi>` (CSL JSON metadata + HTTP 302 publisher redirect). This exhaustive audit uncovered and fixed **four additional major bibliographic errors** plus **seven inline equation-number citations** (`.tex` line numbers mistaken for equation numbers):

| Ref # | Citation / arXiv ID | Old Entry in `SOLUTION.md` (v2) | Verified & Corrected Entry (v3) | Audit Finding |
|---|---|---|---|---|
| 1 | Liu et al. (2025), `2406.00875` | `Liu, Y.-H., Cassak, P. A., Eastwood, J. P., Hesse, M., Ji, H., Norgren, C., et al. (2025)`, *Space Science Reviews* (no vol/article/DOI) | Full 15-author list in published order: `Liu, Y.-H., Hesse, M., Genestreti, K., Nakamura, R., Burch, J. L., Cassak, P. A., Bessho, N., Eastwood, J. P., Phan, T., Swisdak, M., Toledo-Redondo, S., Hoshino, M., Norgren, C., Ji, H., & Nakamura, T. K. M. (2025)`, *Space Science Reviews* **221, 16**, DOI `10.1007/s11214-025-01142-0` | **Fixed:** Scrambled alphabetical author list omitting 2nd–5th authors; missing volume, article number, and DOI. |
| 2 | Heuer et al. (2025), `2503.07905` | `Heuer, S. V., ... & Burch, J. L. (2025)`, *GRL* 52, e2025GL118895, DOI `10.1029/2025GL118895` `(Secs. 1–5 and Appendix A ...)` | Same verified metadata; refined note to `(main text, Eq. 1, and Appendix A ...)` | **Verified exact** (arXiv v2 has 7 numbered sections + Appendix A). |
| 3 | Liu et al. (2017), `1611.07859` | *Why Does Steady-State Magnetic Reconnection Have a Maximum Local Rate of Order 0.1?*, *PRL* 118, 085101 | Matched exact PRL casing (*Why does Steady-State Magnetic Reconnection have a Maximum Local Rate of Order 0.1?*) and added DOI `10.1103/PhysRevLett.118.085101` | **Verified exact** (added DOI). |
| 4 | Liu et al. (2018), `1711.06708` | *On the Collisionless Asymmetric Magnetic Reconnection Rate*, *GRL* 45, 3311–3318 | Same + DOI `10.1002/2017GL076460` | **Verified exact** (added DOI). |
| 5 | Li & Liu (2021), `2104.00173` | *The Effect of Thermal Pressure on Collisionless Magnetic Reconnection Rate*, *ApJ* 912, 152 | Same + DOI `10.3847/1538-4357/abf48c` | **Verified exact** (added DOI). |
| 6 | Liu et al. (2022), `2203.14268` | *First-Principles Theory of the Rate of Magnetic Reconnection in Magnetospheric and Solar Plasmas*, *Commun. Phys.* 5, 97 | Matched exact published casing + DOI `10.1038/s42005-022-00854-x` | **Verified exact** (added DOI). |
| 7 | Cassak et al. (2017), `1708.03449` | *A Review of the 0.1 Reconnection Rate Problem*, *J. Plasma Phys.* 83, 715830501 | Matched exact published casing + DOI `10.1017/S0022377817000666` | **Verified exact** (added DOI). |
| 8 | Malakit et al. (2013), `1309.3008` | *A New Electric Field in Asymmetric Magnetic Reconnection*, *PRL* 111, 135001 | *New Electric Field in Asymmetric Magnetic Reconnection*, *PRL* 111, 135001, DOI `10.1103/PhysRevLett.111.135001` (noting arXiv preprint title *A New Electric Field...*) | **Fixed minor title discrepancy:** Published PRL omits leading `A`. |
| 9 | Haggerty et al. (2018), `1804.09805` | **`Phys. Rev. Lett. 120, 215101`** (WRONG!) | **`Phys. Plasmas 25, 102120`**, DOI `10.1063/1.5050530` | **MAJOR FIX:** Wrong journal, volume, and article number (`10.1063/1.5050530` resolves to `pubs.aip.org/pop/article/25/10/102120/...`). |
| 10 | Doss et al. (2016), `1607.05611` | `Phys. Plasmas 23,` **`092108`** (WRONG!) | `Phys. Plasmas 23,` **`082107`**, DOI `10.1063/1.4960324` | **MAJOR FIX:** Wrong article number (`10.1063/1.4960324` resolves to `pubs.aip.org/pop/article/23/8/082107/...`). |
| 11 | Aunai et al. (2013), `1302.0506` | *Comparison Between Hybrid and Fully Kinetic Models...*, *Phys. Plasmas* 20, 022902 | Matched exact published casing + DOI `10.1063/1.4792250` | **Verified exact** (added DOI). |
| 12 | Zenitani et al. (2017), `1702.07244` | *J. Geophys. Res.* 122, 7396–7413 | *J. Geophys. Res. Space Physics* 122, 7396–7413, DOI `10.1002/2017JA023969` | **Verified exact** (added full JGR section name & DOI). |
| 13 | Liang et al. (2024), `2409.16575` | *Asymmetric Magnetic Reconnection with In-Plane Flow Shear* (no journal/DOI) | *Impact of the Out-of-Plane Flow Shear on Magnetic Reconnection at the Flanks of Earth's Magnetopause*, *J. Geophys. Res. Space Physics* **129, e2024JA033154**, DOI `10.1029/2024JA033154` | **REVIEWER REQUEST #1 FIX:** Wrong title (out-of-plane vs in-plane); added published journal & DOI. |
| 14 | Hesse et al. (2021), `2007.03379` | *J. Geophys. Res.* 126, e2020JA028456 | *J. Geophys. Res. Space Physics* 126, e2020JA028456, DOI `10.1029/2020JA028456` | **Verified exact** (added full JGR section name & DOI). |
| 15 | Shay et al. (2016), `1602.00779` | *Kinetic Signatures of the Region Surrounding the X Line...*, *GRL* 43, 4145–4154 | Matched exact published casing + DOI `10.1002/2016GL069034` | **Verified exact** (added DOI). |
| 16 | Abova-Volkova et al. (2026), `2612.00889` | `Abova-Volkova, M.`, *Energy Partition in Asymmetric Collisionless Magnetic Reconnection*, *Phys. Plasmas* (no vol/article/DOI) | `Abova-Volkova, A.`, *Electron and ion heating and the energy partition in asymmetric antiparallel magnetic reconnection*, *Phys. Plasmas* **33, 122111**, DOI `10.1063/5.0354821` | **REVIEWER REQUEST #1 + AUDIT FIX:** Wrong author initial (`M.` $\to$ `A.`), wrong title, added verified published volume, article number, and DOI. |

### Additional Inline Equation-Number Corrections (`SOLUTION.md` and `verify.py`)

Direct inspection of the downloaded arXiv `.tex` source files revealed six citation sites (nine `.tex` file line numbers) where `.tex` line numbers had been mistakenly cited as equation numbers in `SOLUTION.md`, plus one in `verify.py` (seven citation sites total):

- `SOLUTION.md` Sec. 4: `Liu et al. 2017, 2022 Eqs. 191, 207, 215` $\to$ `Liu et al. 2017; Liu et al. 2022, Eqs. 7, 10, and 11` (lines 191, 207, 215 of `Hall_localization_final_arXiv.tex`).
- `SOLUTION.md` Sec. 4: `Liu et al. (2022, Eq. 164)` $\to$ `Liu et al. (2022, Eq. 4)` (line 164 of `Hall_localization_final_arXiv.tex`).
- `SOLUTION.md` Sec. 5.1 & `verify.py` docstring: `Li & Liu (2021, Eqs. 278, 294)` / `Eq. 278` $\to$ `Li & Liu (2021, Eqs. 5 and 7)` / `Eqs. 5 & 7` (lines 278, 294 of `rate_high_beta_arxiv.tex`).
- `SOLUTION.md` Sec. 5.1: `Li & Liu 2021, Eq. 300` $\to$ `Li & Liu 2021, Eq. 8` (line 300 of `rate_high_beta_arxiv.tex`).
- `SOLUTION.md` Sec. 5.1: `Li & Liu (2021, Eq. 326)` $\to$ `Li & Liu (2021, Eq. 12)` (line 326 of `rate_high_beta_arxiv.tex`).
- `SOLUTION.md` Sec. 5.1: `Liu et al. (2018, Eq. 172)` $\to$ `Liu et al. (2018, Eq. 7)` (line 172 of `asym_rate_arXiv.tex`).

### `README.md` Synchronization
- Updated `README.md` (which previously still carried the unrevised round-1 text in the repository root) so that it is 100% synced to the revised `SOLUTION.md` with all corrected references, DOIs, and equation numbers.

### Verification Re-check
- Replaced the hardcoded `(+68.6%)` print in `verify.py` L496 with dynamic computation and corrected the unrounded Zenitani et al. (2017) X-line percentage offset (`+4.3%` $\to$ `+4.2%`, exact `+4.23%`) in `SOLUTION.md` and `README.md`.
- Re-ran `python3 -I verify.py` from `/tmp` (no network, stdlib + `numpy` + `scipy`): all assertions passed in `< 1.2 s` with exit status `0` and bit-for-bit identical numerical output.
