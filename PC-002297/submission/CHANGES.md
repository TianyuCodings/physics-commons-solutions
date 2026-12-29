# Summary of Changes for PC-002297 (Revision of Issue #11701)

This revision directly addresses all three reviewer requests on issue #11701, updates `SOLUTION.md` and `verify.py`, and corrects minor citation/parameter inaccuracies identified during verbatim verification of the primary arXiv LaTeX sources.

---

## Response to Reviewer Request 1: Remove the "0 of 12" Headline & Restructure the Candidate Summary

**Reviewer request:** Narrow or remove the "0 of 12" headline (which relied on hand-entered booleans in Section 8 of `verify.py`, had `False` in every row for C3, and mixed non-X-ray objects like $\omega$ Centauri, B023-G078, and GW events into an X-ray count); present the table as a non-exhaustive sourced summary marking undetermined cases explicitly (e.g., HLX-1's origin), and lead with the specific quantitative test of the Yu et al. model.

**Changes made:**
- **Title, `## Result`, `## Which open part`, and `## Comparison with known results` (`SOLUTION.md`):**
  - Removed the "0 of 12" / `0/12` headline and tally completely from the title and every section.
  - Restructured `## Result` to lead directly with the specific quantitative test of Yu, Mummery & Guolo (2026, `arXiv:2609.38694`)'s repeating partial-TDE model for ESO 243-49 HLX-1, followed by our numerical-relativity GW-recoil + VMS wind assembly bounds and the quantitative PC-002297 Discovery Window.
- **Non-exhaustive literature summary (`SOLUTION.md`, Derivation Sec. 4):**
  - Replaced the old single "12-Candidate C1–C4 Audit Matrix" (`0/12`) with two explicitly **non-exhaustive** tables: **Table 4A** (9 representative off-nuclear X-ray candidates) and **Table 4B** (3 non-X-ray dynamical and gravitational-wave IMBH benchmarks: $\omega$ Centauri, M31 B023-G078, and GW190521/GW231123, marked `N/A` for X-ray/companion criteria and never included in an X-ray denominator).
  - Replaced hardcoded binary `Pass`/`Fail` entries with sourced, nuanced status labels (`Supported`, `Not met`, `Disfavored`, `Disputed`, `Undetermined`, `N/A`). In particular, ESO 243-49 HLX-1's host origin (C4) is marked **Undetermined (stripped NSC favored)** (noting Soria et al. 2026's call for JWST/10-m low-state spectroscopy and deep H I mapping), its companion status (C3) is marked **Undetermined (MS rpTDE excluded)**, and M82 X-1, NGC 6099 HLX-1, NGC 2276-3c, NGC 5252 ULX-1, and 4XMM J1605/J1616 have their undetermined/disputed criteria labeled explicitly with source citations.
- **Verification script (`verify.py`, Sections 7–8):**
  - Deleted the hand-entered boolean list `candidates = [(..., True, True, False, False), ...]`, `n_pass_all`, and `assert len(candidates) == 12 and n_pass_all == 0`.
  - Section 7 now performs only genuine numerical comparisons ($M_\bullet / M_{\rm cl}$ mass fractions and excess factors $M_\bullet / 6000\,M_\odot$ and $M_\bullet / 5717\,M_\odot$ against the computed Vink 2018 / Rantala+26 low-$Z$ runaway ceiling) for the five $\ge 10^4\,M_\odot$ systems with published host-cluster masses, explicitly tagged `[X-ray]` vs `[Dynamical]`. Section 8 verifies only the quantitative PC-002297 Discovery Window calculations.

---

## Response to Reviewer Request 2: Correct the 2022 Comparison with Soria et al. (`arXiv:2607.26137`) & Clarify Soft-State Extrapolation

**Reviewer request:** Withdraw the claim of a demonstrated 2022 X-ray over-prediction (since `1.06e40 erg/s` lies inside the published upper errors of Soria et al.'s `diskbb` fit `6.9 (+6.1, -3.5) e39` and power-law fit `8.6 (+8.4, -3.9) e39`, and is only slightly above the blackbody upper value `1.0e40`; `8.6e39` is a best fit, not an upper limit). Because Yu et al. restrict their thin-disk model to the soft state, justify applying it to the 2022 low state or present the 2022 UV and color mismatches as conditional on that extrapolation.

**Changes made:**
- **2022 Chandra X-ray comparison corrected (`SOLUTION.md` Result, Sec. 2.5, Verification, Comparison; `verify.py` Sec. 5):**
  - **Old claim (removed):** Claimed $L_X = 1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$ was a "2022 Chandra X-ray over-prediction" and asserted `Lx_2022 > 8.6e39` as exceeding an upper bound.
  - **New result:** Verified verbatim against Soria et al. (`arXiv:2607.26137`, Sec. 3.2, 90% CIs) that $1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$ lies **inside** both the `diskbb` interval $[3.40 \times 10^{39},\, 1.30 \times 10^{40}]\,\mathrm{erg\,s^{-1}}$ and the baseline power-law interval $[4.70 \times 10^{39},\, 1.70 \times 10^{40}]\,\mathrm{erg\,s^{-1}}$ (explicitly noting $8.6 \times 10^{39}$ is a best fit, not an upper limit), and is only $1.06\times$ the single-temperature blackbody upper bound ($1.00 \times 10^{40}\,\mathrm{erg\,s^{-1}}$). `verify.py` Sec. 5 now asserts `3.4e39 <= Lx_22 <= 1.30e40` and `4.7e39 <= Lx_22 <= 1.70e40`.
  - Added spectral-state diagnostics ($L_{\rm bol}/L_{\rm Edd} = 0.615 \to 0.016$ from 2010 to 2022; 2022 thin-disk $kT_{\rm col,max} = 0.068\,\mathrm{keV}$ with only $0.03\%$ of flux in $1\text{--}10\,\mathrm{keV}$ vs. Chandra's hard $\Gamma = 0.8^{+0.9}_{-1.0}$), confirming Yu et al. Sec. 4.2's statement that the inner disk exited the soft state below $L_{\rm bol}/L_{\rm Edd} \sim 0.2$.
- **Conditional framing & inner-disk truncation test for 2022 HST UV/color mismatch (`SOLUTION.md` Result, Sec. 2.5, Sec. 6; `verify.py` Sec. 5):**
  - Explicitly separated unconditional soft-state internal tests (Sections 2.1–2.2 and 2.4) from the 2022 low-state HST comparison, presenting the 2022 UV flux deficit ($2.51\times$ Yu+26 extinction, $2.81\times$ Soria+26, $2.18\times$ with 2004+2008) and UV color reversal explicitly as **conditional on extrapolating Yu et al.'s viscously cooling outer disk into the post-2017 low state** (justified by citing Yu et al.'s own Sec. 4.5 expectation that the outer disk remains luminous after the inner X-ray disk fades).
  - Added an **exact 2010 split-MJD check** matching Soria+26 Table 1 (F140LP at MJD `55452.28`, F300X at MJD `55462.60`), which improves the 2010 soft-state match to `obs/mod = 0.97` (`F140/F300 = 1.86` vs. observed `1.84`) and strengthens the conditional 2010$\to$2022 reddening discrepancy from $+0.106\,\mathrm{mag}$ ($3.74\sigma$; $+0.145\,\mathrm{mag}$ / $4.08\sigma$ with old cluster) to $+0.185\,\mathrm{mag}$ ($4.42\sigma$; $+0.224\,\mathrm{mag}$ / $4.75\sigma$ with old cluster).
  - Added a **canonical low/hard-state inner-disk truncation sensitivity test** ($r_{\rm trunc} = 6.6, 50, 200, 500, 1000, 2000\,r_g$; `verify.py` Sec. 5), demonstrating that replacing the inner thin disk with an optically thin ADAF/corona monotonically **worsens** the 2022 F140LP deficit ($2.51\times \to 2.53\times \to 2.75\times \to 5.27\times \to 23.76\times \to 421.9\times$) and UV reddening ($3.74\sigma \to 3.82\sigma \to 4.36\sigma \to 8.26\sigma \to 16.22\sigma \to 30.82\sigma$).

---

## Response to Reviewer Request 3: Credit `arXiv:2609.38694` Sec. 4.3 & Test / Condition on Its Timing Explanations

**Reviewer request:** Revise the claim that the orbital-energy problem was missed by `arXiv:2609.38694`, crediting Sec. 4.3 (Eqs. 23–25 and Fig. 9) for already computing the orbit-to-orbit energy changes, noting the difficulty of the last step, and proposing varying disk-formation delays or a missed/failed-disk return; state only what we add, and either rule out those explanations or make the conclusion conditional on them.

**Changes made:**
- **Explicit credit & withdrawal of "missed" claim (`SOLUTION.md` Result, Sec. 2.3, Comparison):**
  - Removed all claims that `arXiv:2609.38694` missed the orbital-energy problem.
  - Explicitly credited Yu et al. (`arXiv:2609.38694`, Sec. 4.3, Eqs. 23–25 & Fig. 9) for computing $\Delta\epsilon_{\rm orb}/(GM_\star/R_\star)$ for their $0.5\,M_\odot$ MS donor, stating that the E7$\to$E8 jump is difficult to reconcile with shallow partial stripping or tidal heating, and proposing varying disk-formation delays $\tau_{\rm form}$ (Eq. 24) or a failed-disk pericenter return between E7 and E8.
- **Exact delineation of our quantitative additions (`SOLUTION.md` Sec. 2.3; `verify.py` Sec. 3):**
  - Stated clearly what our analysis adds beyond Sec. 4.3: (i) coupling to the evolved-donor requirement ($R_\star \ge 3.07\,R_\odot (M_\star/M_\odot)^{1/3}$ from Sec. 2.1), which reduces $GM_\star/R_\star$ by $3.30\text{--}9.43\times$ and inflates E6$\to$E7 and E7$\to$E8 energy jumps to $0.719, 2.051\,GM_\star/R_\star$ ($3.5\,R_\odot$ subgiant) and $2.055, 5.859\,GM_\star/R_\star$ ($10\,R_\odot$ RGB); (ii) explicit GR apsidal precession ($\Delta\phi_{\rm GR} = 3.189 \times 10^{-3}\,\mathrm{rad} = 0.183^\circ$, $R_{\rm SI} = 64.68\,\mathrm{AU} = 0.99996\,r_{\rm ap}$) and Peters (1964) GW drift ($\Delta P_{\rm GW} = -4.003 \times 10^{-8}\,\mathrm{d\,orbit^{-1}}$); and (iii) quantitative tests of both Sec. 4.3 escape hatches.
- **Quantitative tests and conditional statement (`SOLUTION.md` Result, Sec. 2.3, Sec. 6; `verify.py` Sec. 3):**
  - **Escape hatch A (missed/failed-disk return between E7 and E8):** Demonstrated that $2 P_{\rm E6\to E7} = 2 \times 474 = 948\,\mathrm{d} > 809\,\mathrm{d}$ (a $139\,\mathrm{d}$ deficit), so splitting E7$\to$E8 into two orbits cannot preserve monotonic expansion with constant $\tau_{\rm form}$: an equal $404.5\,\mathrm{d}$ split requires a *negative* jump $\Delta\epsilon(474 \to 404.5\,\mathrm{d}) = -4.157 \times 10^{14}\,\mathrm{erg\,g^{-1}}$ ($-0.763\,GM_\star/R_\star$ for $3.5\,R_\odot$ SG, $-2.179\,GM_\star/R_\star$ for $10\,R_\odot$ RGB), or a sudden $\ge 139\,\mathrm{d}$ drop in $\tau_{\rm form}$; and it leaves the preceding E5$\to$E6$\to$E7 evolved-donor step ($0.72\text{--}2.06\,GM_\star/R_\star$) untouched.
  - **Escape hatch B (varying $\tau_{\rm form}$, Eq. 24):** Quantified that maintaining constant $P_{\rm orb} = 380\,\mathrm{d}$ ($386\,\mathrm{d}$) requires cumulative E4$\to$E8 delay growth of $+557\,\mathrm{d} = 1.47\,P_{\rm orb}$ ($+533\,\mathrm{d} = 1.38\,P_{\rm orb}$).
  - **Explicit conditionality:** Stated explicitly that because $\tau_{\rm form}$ is unobserved, the evolved-donor orbital-energy contradiction is **conditional** on flare intervals tracking orbital periods without large non-monotonic $\tau_{\rm form}$ variations.

---

## Additional Verification Fixes Caught from Primary LaTeX Sources

- **Yu et al. (`2609.38694`, Sec. 3.2 & Fig. 3) shared posterior intervals:** Corrected spin and inclination citations from the erroneous $a = -0.2^{+0.4}_{-0.3}$, $i = 54^\circ \pm 16^\circ$ in the previous `SOLUTION.md` to the exact published 68% credible intervals $a_\bullet = -0.2^{+0.6}_{-0.6}$ and $\iota = 54^{+19}_{-23}\deg$.
- **Exact Soria et al. (`2607.26137`, Table 1) HST MJDs:** Updated `verify.py` Sec. 5 to use Table 1's exact WFC3-UVIS F300X MJDs (`55462.60`, `56250.76`, `56478.80`, `58422.00`, `59721.64`) and F140LP MJDs (specifically `55452.28` in 2010), updating minor rounded table digits (`2013 L_X = 1.19e41`, `2012 T(r_0) = 8527 K`, `2013 T(r_0) = 6709 K`) to match `verify.py` exactly.
- **Hydrodynamic partial-disruption kick citations (`2001.03503`, `2503.19018`):** Refined Sec. 2.3 to report Ryu et al. Paper III Table 1 (all shallow-stripping cases $M_{\rm rem}/M_\star \ge 0.81$ yield *bound* negative-$\Delta\epsilon$ remnants) and Coughlin & Nixon (`2503.19018`, $\Delta\epsilon_{\rm kick} \sim 0.32\text{--}0.49\,GM_\star/R_\star$ only at deep $M_c/M_\star \lesssim 0.5$) verbatim.
- **Cleaned `## Sources`:** Removed uncited references (`2007.10996`, `2406.06772`) and unreferenced background papers so that every entry in `## Sources` corresponds 1-to-1 to a paper genuinely downloaded, verified, and cited in `SOLUTION.md`.
