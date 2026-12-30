# Changes in Revision Round 2 of PC-000057 (Issue `#11468`)

This Revision Round 2 addresses every point requested in the Round 2 peer review (`<!-- pc-intake:revision-2 -->`) on [Physics Commons Issue `#11468`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11468) across `SOLUTION.md`, `verify.py`, and a fully synchronized `README.md`.

---

## Reviewer Request 1 — Issue `#11468` Text & Pinned `README.md` Synchronization

> *Reviewer request:* "1. Please bring the issue text, in particular the comparison under 'Earlier submissions this builds on', into line with your revision: it still gives the withdrawn whole-disc times of 2058 to 2091 Myr, says that z = 20 seeding and p_al = 0.4 are ruled out, and says you prove that alignment is eliminated at l_E = 1."

### Audit of stale items found in live issue `#11468` and pinned `README.md`
Inspecting the live GitHub issue `#11468` and the pinned `PC-000057/README.md` (`0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`) revealed that Revision 1 had only partially updated `### Result` while leaving other issue sections and the pinned `README.md` at Revision 0:
1. **Live issue `### Earlier submissions this builds on` (maps to `## Comparison with known results`):** Remained entirely at Revision 0 — still claimed "eliminates diffusive Bardeen–Petterson alignment at $l_E = 1$ ($\mathcal{R}_{\rm diff}^{\max} \le 0.0613$)", cited withdrawn whole-disc `W1` (`2058–2091 Myr`), old `W2_bw` (`802–1326 Myr`), old `W2_tq` (`454–530 Myr`, "ruling out $z = 20$ seeding and $p_{\rm al} = 0.4$"), old `Alpha Dyn50` (`637 Myr`), and truncated mid-word at `$4.94\times 10^4\,M_\odot$ for Dún Aonghas`.
2. **Live issue `### Which open part does this address?` (maps to `## Which open part`):** Remained at Revision 0 wording and truncated mid-sentence at the 1500-character issue field cap (`...fixes $a = 0.7$ in slim`).
3. **Live issue `### Result` (maps to `## Result`):** Truncated mid-word at the 3500-character issue field cap (`...while rem`) and still contained Requests 2 and 3 errors ("All 15 massive...", "417×").
4. **Live issue `### Sources used`:** Carried an automatic arXiv title-mismatch notice for `arXiv:2410.18763`.
5. **Pinned `PC-000057/README.md`:** Remained 100% Revision 0 (old "Model-Independent" claim, "fails even from $10^5$–$10^6\,M_\odot$ for every luminous $z > 7.5$ SMBH", `Theorem 2 & Theorem 3`, `W1` `2057.7–2090.7 Myr`, "rules out $z = 20$ seeding", $N = 60/45/45$, 28 sources).

### How addressed
- **Complete removal of withdrawn numbers and stale claims from active text:** Removed all mentions of withdrawn `2058`–`2091 Myr` whole-disc times, all claims that $z = 20$ seeding or $p_{\rm al} = 0.4$ are ruled out, and all claims that alignment is eliminated at $l_E = 1$ across `SOLUTION.md`, `README.md`, and `verify.py`. Theorem 1 is explicitly confined to the controlled radiatively cooled thin-disc domain ($l_E \le 0.30, H_{\max}/R \le 0.20$), while $H_{\rm rad}^{\max}/R = 0.560\text{--}0.654$ at $l_E = 1$ is stated as an internal inconsistency of extrapolating that wind-free thin-disc closure.
- **Exact drop-in replacements sized for issue `#11468` without truncation:**
  - `## Which open part` in `SOLUTION.md`: **1,427 characters** ($\le 1500$) — drop-in replacement for `### Which open part does this address?`.
  - `## Result` in `SOLUTION.md`: **3,486 characters** ($\le 3500$) — drop-in replacement for `### Result` covering all four results completely without mid-word truncation.
  - `## Comparison with known results` in `SOLUTION.md`: **2,483 characters** ($\le 2500$) — drop-in replacement for `### Earlier submissions this builds on` with zero withdrawn `W1` numbers, zero "ruled out" claims, and updated Request 2 & 3 figures.
- **Synchronized Revision 2 `README.md`:** Generated `README.md` directly from Revision 2 `SOLUTION.md` (with the `# PC-57` header and `## Reproduce` footer), replacing the stale Revision 0 pinned `README.md`.

---

## Reviewer Request 2 — Complete $z > 7.5$ Catalog & Distinct Objects vs. Table Rows

> *Reviewer request:* "2. Please correct the z > 7.5 catalogue statements wherever they appear: the '15 massive objects' are 15 table rows covering 8 distinct objects, and Table 1 of arXiv:2610.07947 also lists objects you omit, for example JADES GS-20057765, JADES GS-20030333 and C3D-z7AGN-1, so GN-z11 and CEERS_1019 are not the only lower-mass virial AGN (by your own formula JADES GS-20057765 needs more than 10^6 solar masses)."

### How addressed
- **Complete extraction of `arXiv:2610.07947` Table A.1 (`aa58523-25.tex`):** Extracted **every single $z > 7.5$ row** of Table A.1 (all **43 rows**: 32 virial, 7 UV/SED, 4 X-ray) plus the boundary $z = 7.50$ quasar `EUCL J052209.82-512709.2` (`arXiv:2607.03432`), and combined them with the 5 calibrations of Dún Aonghasa (`arXiv:2611.31385`) and the spectroscopic-$z$ variant of `UHZ1` ($z_{\rm spec} = 10.073$) = **49 $z > 7.5$ rows covering 19 distinct physical objects** (13 virial, 2 X-ray-only, 4 UV/SED-only).
- **Primary-source deduplication & redshift audit:**
  - Verified from primary sky coordinates that `UNCOVER DR1 13556` (Ananna et al. 2024, `arXiv:2404.19010`, $\mathrm{RA}=3.640410^\circ, \mathrm{Dec}=-30.386436^\circ$, $z=8.50$, X-ray upper limit $\log M < 7.20$) and `UNCOVER_20466` (Kokorev et al. 2023, `arXiv:2308.11610`, $\mathrm{RA}=3.640408^\circ, \mathrm{Dec}=-30.386438^\circ$, $z_{\rm spec}=8.502\pm 0.003$, 5 virial rows) are the **exact same physical object** (angular separation $0.0095'' < 0.01''$).
  - Programmatically verified in `verify.py` that using exact primary-source spectroscopic redshifts vs. Table A.1's 2-decimal rounded redshifts changes $M_{\rm seed}^{\min,\mathrm{coh}}$ by at most **`0.327%`** ($< 0.5\%$).
- **Explicit per-row and per-distinct-object tables & programmatic assertions:** Replaced the Revision 1 table and "15 massive objects" wording everywhere (`## Result`, `## Claim`, Section 1.1, `## Verification`, `## Comparison with known results`, `README.md`, and `verify.py`) with the full 49-row (+ 1 boundary row) table and the rigorous 4-way classification across all **19 distinct $z > 7.5$ objects**:

| Catalog Statement / Object | Revision 1 (Incorrect / Omitted) | Revision 2 (Complete Table A.1 + Wolf+26; Primordial $t_{\rm Edd} = 394.855\,\mathrm{Myr}$, $a_0 = 0$) |
| :--- | :--- | :--- |
| Total $z > 7.5$ coverage | 19 table rows covering 10 distinct objects; called 15 rows "15 massive objects" (actually 8 distinct objects) | **49 $z > 7.5$ table rows covering 19 distinct physical objects** (13 virial) + 1 boundary $z = 7.50$ object (`EUCL J052209.82-512709.2`: $1.01\times 10^6\,M_\odot$ central, $4.04\times 10^5$ at $-1\sigma$) |
| Objects always $> 10^6\,M_\odot$ (incl. $-1\sigma$) | Conflated as "15 massive objects" | **12 distinct objects** (7 virial: `J1504+6252`, `J0313-1806`, `PSO J1007+2115`, `ULAS J1342+0928`, **`C3D-z7AGN-1`**, `CANUCS-LRD-z8.6`, `CAPERS-LRD-z9`; 2 X-ray: `UHZ1`, `GHZ9`; 3 UV/SED: `COSW-106725`, `GHZ2`, `MoM-z14`); 9 with Gaussian $\sigma$ span $2.45\times 10^6\text{--}8.83\times 10^7\,M_\odot$ ($-1\sigma \ge 1.72\times 10^6\,M_\odot$) |
| **`C3D-z7AGN-1`** ($z=7.65$, $\log M = 8.60^{+0.35}_{-0.33}$) | Omitted | Included & asserted: **$1.12\times 10^7\,M_\odot$** ($z=30$), $1.71\times 10^7\,M_\odot$ ($z=20$), $-1\sigma = 5.22\times 10^6\,M_\odot$ (always $> 10^6\,M_\odot$) |
| **`JADES GS-20057765`** ($z=8.91$, $\log M = 7.33^{+0.62}_{-0.70}$) | Omitted | Included & asserted: **$1.17\times 10^6\,M_\odot > 10^6\,M_\odot$** centrally at $z=30$ (**$1.79\times 10^6\,M_\odot$** at $z=20$), crossing below at $-1\sigma$ ($2.34\times 10^5\,M_\odot$) |
| **`UNCOVER_20466` $\equiv$ `13556`** ($z=8.502$, 5 virial + 1 X-ray uplim) | Omitted | Included & deduplicated: central virial **$1.27\text{--}6.68\times 10^6\,M_\odot$** ($z=30$), Jones+26 $-1\sigma$ down to $5.07\times 10^5\,M_\odot$, X-ray upper limit $< 7.16\times 10^5\,M_\odot$ |
| **`RUBIES-EGS-966323`** ($z=8.35$, 3 templates) | Omitted | Included: **SED-template dependent** — $4.48\times 10^4\,M_\odot$ (low template, $\log M = 6.03$) vs. $1.03\text{--}1.18\times 10^7\,M_\odot$ (mid/high, $\log M = 8.39, 8.45$) |
| Lower-mass $z > 7.5$ objects compatible with $\le 10^6\,M_\odot$ at $z=30$ | Claimed only 2 lower-mass virial AGN (`GN-z11`, `CEERS_1019`) | **4 distinct objects** (3 virial + 1 UV): `GN-z11` virial ($1.62\times 10^5$), `CEERS_1019` ($4.39\times 10^5$), **`JADES GS-20030333`** ($z=7.89$, $\log M = 7.42^{+0.65}_{-0.48}$: **$8.54\times 10^5\,M_\odot$** at $z=30$, rising to **$1.30\times 10^6\,M_\odot > 10^6\,M_\odot$** at $z=20$, $-1\sigma = 2.83\times 10^5$), and UV-fit **`JADES GS-z14-1`** ($5.30\times 10^5\,M_\odot$) |

---

## Reviewer Request 3 — Attribution of Wolf et al. (`arXiv:2611.31385`) & Matched-$t_{\rm Edd}$ Comparison

> *Reviewer request:* "3. Please correct the attribution behind the 417 times comparison: Wolf et al. (arXiv:2611.31385) state a seed of about 10^5 solar masses for z_seed = 20 and efficiency 0.10, while 4.94 × 10^4 solar masses is your own recalculation, so label it as such or compare with their figure (and note that your floor also uses a different Eddington time from that recalculation)."

### How addressed
- **Direct verification of Wolf et al. (`arXiv:2611.31385`, `aa62243-26.tex` & Fig. 7):** Confirmed that Wolf et al. adopt flat $\Lambda$CDM ($H_0 = 67.66, \Omega_m = 0.3111, \Omega_\Lambda = 0.6889, \Omega_r = 0$, giving $\Delta t_{20} = 446.45\,\mathrm{Myr}$), $t_{\rm Edd} = 0.45\,\mathrm{Gyr} = 450.0\,\mathrm{Myr}$, and fixed $\epsilon = 0.10$, and explicitly state in Sec. 5 (line 1118) that continuous Eddington-limited accretion from $z_{\rm seed} = 20$ requires a seed mass of **$\sim 10^5\,M_\odot$**.
- **Removed the misattributed & mismatched-`t_Edd` `417x` ratio everywhere:** The old `417x` ratio both misattributed our own recalculation (`4.94 × 10^4 M_sun`) to Wolf et al. and divided our primordial $t_{\rm Edd} = 394.855\,\mathrm{Myr}$ relativistic floor ($2.063\times 10^7\,M_\odot$) by a pure-H $t_{\rm Edd} = 450.490\,\mathrm{Myr}$ constant-$\epsilon = 0.10$ recalculation ($4.942\times 10^4\,M_\odot$), conflating two different Eddington times.
- **Added explicit attribution and matched-$t_{\rm Edd}$ comparisons in `SOLUTION.md` (Section 1.2, `## Result`, `## Comparison with known results`), `README.md`, and `verify.py` (with automated assertions):**

| Comparison Basis (Dún Aonghasa VP06 $3.631\times 10^8\,M_\odot$, $z_{\rm seed} = 20$, $a_0 = 0 \to 0.998$) | Revision 1 | Revision 2 (Properly Attributed & Matched-$t_{\rm Edd}$) |
| :--- | :--- | :--- |
| **Direct vs. Wolf et al.'s stated $\sim 10^5\,M_\odot$** (primordial floor, $t_{\rm Edd} = 394.855\,\mathrm{Myr}$) | Misattributed $4.94\times 10^4\,M_\odot$ as Wolf+26's figure ($417\times$) | $2.06\times 10^7\,M_\odot$ vs. Wolf+26's stated $\sim 10^5\,M_\odot$ = **$\sim 206\times$** (explicitly noting different $t_{\rm Edd}$) |
| **Direct vs. Wolf et al.'s stated $\sim 10^5\,M_\odot$** (Wolf+26 convention floor, $t_{\rm Edd} = 450.0\,\mathrm{Myr}, \Omega_r = 0$) | Not reported | $2.75\times 10^7\,M_\odot$ vs. Wolf+26's stated $\sim 10^5\,M_\odot$ = **$\sim 275\times$** |
| **Matched-$t_{\rm Edd}$ spin-up factor** (Wolf+26 convention: $t_{\rm Edd} = 450.0\,\mathrm{Myr}, \Omega_r = 0$) | Not reported | $2.75\times 10^7\,M_\odot$ vs. **our recalculation** $4.81\times 10^4\,M_\odot$ (span $2.83\times 10^4\text{--}1.03\times 10^5\,M_\odot$ across $\log M = 8.33\text{--}8.89$) = **$572\times$** |
| **Matched-$t_{\rm Edd}$ spin-up factor** (exact pure-H: $t_{\rm Edd} = 450.490\,\mathrm{Myr}, \Omega_r = 9.2\times 10^{-5}$) | Mixed $t_{\rm Edd}$ ($2.06\times 10^7 / 4.94\times 10^4 = 417\times$) | $2.77\times 10^7\,M_\odot$ vs. **our recalculation** $4.94\times 10^4\,M_\odot$ = **$561\times$** |
| **Matched-$t_{\rm Edd}$ spin-up factor** (primordial BBN: $t_{\rm Edd} = 394.855\,\mathrm{Myr}, \Omega_r = 9.2\times 10^{-5}$) | Not reported | $2.06\times 10^7\,M_\odot$ vs. **our recalculation** $1.41\times 10^4\,M_\odot$ = **$1463\times$** |

---

## Additional Audit & Source-Hygiene Improvements

1. **Resolved arXiv title-mismatch notice on issue `#11468` (`arXiv:2410.18763`) and verified all 27 titles:** Opened `2410.18763_src/main.tex` and confirmed its active arXiv/ApJ title is *The Dual Nature of GHZ9: Coexisting Active Galactic Nuclei and Star Formation Activity in a Remote X-ray Source at $z = 10.145$* (ApJ 989, 75; the older preprint title was commented out). Also verified every other arXiv identifier against downloaded primary `.tex` and official arXiv API XML metadata (tightening exact titles for `arXiv:2607.03432`, `arXiv:1712.00023`, `arXiv:2601.14395`, and `arXiv:2308.11610`).
2. **Tightened source list to 100% opened & body-cited references:** Added opened primary papers `arXiv:2308.11610` (Kokorev+23, `UNCOVER_20466`), `arXiv:2404.19010` (Ananna+24, `UNCOVER DR1 13556`), and `arXiv:2607.03432` (Yang+26, `EUCL J052209.82-512709.2`), removed uncited `arXiv:0907.3742` (Perego+09), corrected the $t_{\rm Edd} = 0.45\,\mathrm{Gyr}$ citation in Section 1 from `arXiv:2305.15458` to `arXiv:2611.31385` (Eqs. 7–8), `arXiv:1003.4404`, and `arXiv:2405.17975` (Eq. 1), and ensured every one of the 27 listed sources is cited in the text.
3. **Final adversarial referee audit & precision fixes:** Verified every table cell, equation number, and ODE substep directly against primary `.tex` sources and `verify.py`: corrected `EUCL J0522-5127`'s boundary $\tau_{\max}(z=30/20)$ to `46.17`/`40.03` Myr (and added automated printing/assertion in `verify.py`); corrected `UNCOVER_20466`/`13556` angular separation to `0.0095"` and harmonized its spectroscopic redshift to `8.502` across all 6 rows; aligned primary equation/figure/section citations (`arXiv:2611.31385` Eqs. 7–8, `arXiv:2502.17559` Eqs. 4–5/21–22/30–32 & Fig. 8, `arXiv:0801.1564` Sec. 4 Eqs. 12–14, `arXiv:1712.00023` Sec. 2.3, `arXiv:2610.07947` Sec. 4.1 $f_{\rm LRD} < 2.5\times 10^{-4}$ & $f_{\rm LRD-q} \sim 10^{-4}\text{--}10^{-3}$); fixed retrograde zero-crossing spin integration and 3D $e_\perp$ re-orthogonalization in `dynamic_lop02_step` (with an automated Bardeen RK2 spin-flip unit check); and formatted `## Claim` line 1 as clean plain text (`improvement of the published record`).
4. **Clean isolated verification run:** Executed `python3 -W error -I verify.py` from an independent working directory with zero network access: **exit code `0`**, zero warnings, all assertions passed, runtime **`< 150 s`** (`< 5 min`).
