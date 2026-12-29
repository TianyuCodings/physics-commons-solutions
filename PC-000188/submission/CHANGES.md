# Revision Summary for PC-000188 (Issue #11522)

This revision completely addresses all three points requested by the reviewer on [Issue #11522 (`comment #8165457373`)](https://github.com/OpenRSI-Foundation/physics-commons/issues/11522#issuecomment-8165457373), and also corrects minor bibliographic/precision details discovered during a full end-to-end verification against opened primary sources.

---

## Point-by-Point Response to Reviewer Requests

### 1. Removal of `3.90 sigma` J-PARC Background Floor Significance; Replacement with Two-Point Linear Interval `[0.80%, 1.70%]`

- **Reviewer request:** Remove the `3.90 sigma` significance for the J-PARC pressure-independent background floor in `SOLUTION.md`, `verify.py`, its output, and the issue text, because `arXiv:2412.19519` quotes ranges (`4.9–5.4%` at 100 kPa and `3.1–3.3%` at 50 kPa) rather than standard errors; replace with an interval of about `0.8–1.7%` stated explicitly as resting on a two-point linear extrapolation.
- **Verification against source (`arXiv:2412.19519`, p. 3):** Verbatim quote: *"A larger background than predicted by MC simulations was observed, amounting to 4.9–5.4% of $S_\beta$ at 100 kPa (vs. 1.2–1.3% predicted) and 3.1–3.3% at 50 kPa (vs. 0.65–0.67%)."*
- **Changes made:**
  - **Old (`SOLUTION.md` & `verify.py`):** Treated the ranges as Gaussian values $5.15 \pm 0.25\%$ and $3.20 \pm 0.10\%$, reporting $b_1 = (0.0390 \pm 0.0054)\%/\text{kPa}$ and *"a $3.90\sigma$ zero-pressure floor $B_0 = (1.25 \pm 0.32)\%$ of $S_\beta$."*
  - **New (`SOLUTION.md`, `verify.py`, and verbatim stdout):** Completely removed `3.90 sigma`, `± 0.25`, `± 0.10`, and `± 0.32` everywhere. Replaced with exact interval arithmetic on Fuwa *et al.*'s quoted ranges under an explicit **two-point linear extrapolation** $B(P) = B_0 + b_1 P$ between $50\text{ kPa}$ and $100\text{ kPa}$:
    - Observed $B(100)/B(50) \in [1.485, 1.742]$ (midpoint $1.609$) vs. MC $[1.791, 2.000]$ (midpoint $1.894$);
    - Linear slope $b_1 \in [0.0320, 0.0460]\%/\text{kPa}$ (midpoint $0.0390\%/\text{kPa}$; MC $[0.0106, 0.0130]\%/\text{kPa}$);
    - Zero-pressure intercept $B_0 = 2B(50) - B(100) \in [0.80\%, 1.70\%]$ of $S_\beta$ (midpoint $1.25\%$; MC $[0.00\%, 0.14\%]$).
    - Explicitly noted that no Gaussian significance is assigned and that measurements at two pressures alone cannot separate a constant background floor from a sublinear pressure dependence.
  - **Recommended update to GitHub Issue #11522 text:** Replace the `3.90 sigma` phrasing in the `### Earlier submissions this builds on` (`Versus Desai...` bullet) and `### Result` sections of Issue #11522 with the updated text from `SOLUTION.md` (`## Result` item 2 and `## Comparison with known results` bullet 3; see exact replacement block below).

### 2. Correction of Fuwa *et al.* $^{14}\text{N}$ vs. Mass-Spectrometer Calibration Statement

- **Reviewer request:** Correct the statement that Fuwa *et al.* report a `$3\times$` discrepancy between $^{14}\text{N}$ and mass-spectrometer calibrations at 50 kPa: the paper says these two methods give lifetime uncertainties of `0.5 s` and `1.5 s`, not results that disagree by a factor of three, so it does not support a single-cell offset at 50 kPa with the new chopper.
- **Verification against source (`arXiv:2412.19519`, pp. 2 & 4):** Verbatim quote (p. 4): *"The uncertainties in introduced $^3$He and G1He-contained $^3$He were incorporated into $\rho$. For 50 kPa operations, $^{14}$N-based measurements limited the uncertainty to 0.5 s, while mass spectrometer data increased it to 1.5 s."* Moreover, the $^{14}\text{N}$ method was adopted since 2019 (covering the 2021–2023 `50 kPa / new SFC` runs).
- **Changes made:**
  - **Old (`SOLUTION.md` §2.1 item 2):** Described `M5` as *"an isolated systematic in `50 kPa / new SFC` (`M5`, e.g., $^3$He density assay where Fuwa et al. note a $3\times$ discrepancy between $^{14}$N and mass-spectrometer calibrations at 50 kPa)"*.
  - **New (`SOLUTION.md` §2.1 item 2, `## Result`, and `## Comparison with known results`):** Removed the erroneous "$3\times$ discrepancy" claim completely. Presented `M5` strictly as an empirical single-cell offset parameterization of the localized outlier in Table II, and explicitly noted that it is **not** supported by Fuwa *et al.*'s p. 4 $^3\text{He}$ calibration statement (which reports a factor-of-3 difference in calibration *uncertainty*—$0.5\text{ s}$ for $^{14}\text{N}$ since 2019 vs. $1.5\text{ s}$ for mass-spectrometer data—not a discrepancy between central values).

### 3. Reattribution of Linear-in-Pressure Fit (`M1`, `896.60 s`) as Our Own Empirical Test & Explicit Disclosure of Desai (2026) Abstract/Metadata-Only Access

- **Reviewer request:** Present the linear-in-pressure fit and its `896.6 s` zero-pressure intercept as our own test rather than as Desai's model or an audit of Desai (2026), and state that only limited metadata or the abstract was available unless the full article was read and cited.
- **Accessibility verification:** Checked SpringerLink (`10.1140/epja/s10050-026-01929-x`, paywalled), OpenAlex (`is_oa: false`, `oa_status: "closed"`, `any_repository_has_fulltext: false`), Crossref (Springer TDM-only license), arXiv API (no preprint), and INSPIRE-HEP (retrieved full bibliographic metadata and the verbatim Springer abstract). The abstract notes J-PARC's large $\chi^2$ and gas-pressure dependence and investigates pressure-dependent detector response and background contributions, but does **not** specify a linear-in-pressure functional form $\tau(P) = \tau_0 + c P$ or a zero-pressure intercept.
- **Changes made across `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` §2.1 & §3.3, `## Verification`, `## Sources`, `## Comparison with known results`) and `verify.py`:**
  - **Old:** Labeled `M1` as *"`M1`: Linear $P$ $[1, P]$ (Desai 2026)"*, titled §2.1 *"J-PARC $2\times 2$ Factorial Audit and Test of Desai (2026)"*, titled Part 2 *"BEAM SYSTEMATICS AUDIT (J-PARC / DESAI 2026 & NIST BL1)"*, and referred to *"Zero-pressure overshoot of Desai (2026)"* and *"Desai's linear $P \to 0$ extrapolation ($896.6\text{ s}$)"*.
  - **New:** Scrubbed all attributions of `M1` / `896.6 s` to Desai (2026) from `SOLUTION.md` and `verify.py`. Explicitly disclosed in `## Result`, `## Which open part`, `## Derivation` §2.1, `## Sources`, and `## Comparison with known results` that Desai (2026) is closed-access with no open preprint and that only bibliographic metadata and the published Springer abstract (via INSPIRE-HEP) were accessible. Presented `M1` ($\tau(P) = \tau_0 + c P$, $\tau_0 = 896.60 \pm 5.85_{\rm stat+cut}\text{ s}$ / $\pm 6.98\text{ s}$ T3) strictly as **our own empirical linear-in-pressure test** on Fuwa *et al.* Table II.

---

## Additional Minor Corrections from Full Source Audit

1. **Nov–Dec 2026 QED citation dates:** Corrected the date of Cao *et al.* (`arXiv:2611.34804`) from `"Dec 5, 2026"` to **Nov 2026** (submitted 25 Nov 2026; Crosas & Mereghetti `2612.02397` was submitted 1 Dec 2026, so the combined update is now labeled `Nov–Dec 2026` / `end-2026`).
2. **Caylor *et al.* (`arXiv:2506.01682`) title & date:** Corrected title from `"Detection of Molecular Hydrogen in a Proton Trap"` to exact arXiv title `"Detection of molecular hydrogen in a neutron beam lifetime experiment"` and date from `"May 2025"` to **Jun 2025** (v1: 2 Jun 2025; v2: 12 Dec 2025).
3. **Bibliographic completeness:** Added `*Phys. Rev. D* **112**, 113006 (2025)` for Cao *et al.* (`2508.05741`), completed the full author list for He *et al.* (`2605.13985`: B. He, M. Gorchtein, M. Heinz, B. Ohayon, L. Platter, & C.-Y. Seng), and explicitly credited Dubbers *et al.* (2019, `1812.00626`, Eq. 6) in `## Comparison with known results`.
4. **Novario *et al.* (`arXiv:2611.18830`) single-nucleon error:** Updated the removed single-nucleon uncertainty from `0.00013` to Table I's exact `(12)_{g_V}` (`0.00012`), changing $M_{\rm EFT}$ from $5168.47 \pm 6.22\text{ s}$ to $5168.47 \pm 6.24\text{ s}$, $\tau_\beta^{\rm SM}(\text{PERKEO III})$ from $877.85 \pm 1.23\text{ s}$ to $877.85 \pm 1.24\text{ s}$, and required $|\lambda|$ from $1.26759(195)$ to $1.26759(196)$ (all 95% CL $\text{BR}_{\rm exo}$ bounds unchanged).
5. **Post-2002 polarized-neutron asymmetry label:** Clarified that the 4-entry PDG 2026 post-2002 polarized-neutron asymmetry subset includes `SCHUMANN 08` (proton asymmetry $C$) alongside `MAERKISCH 19`, `BROWN 18`, and `MUND 13` ($A$), and verified in `verify.py` that omitting `SCHUMANN 08` leaves $\lambda = -1.27623(50)$ unchanged to 5 decimal places ($\chi^2/\text{DOF} = 1.51/2$ vs. $1.52/3$).

---

## Recommended Issue #11522 Text Updates (for Coordinator / `rsi-submit`)

When updating the GitHub Issue #11522 body alongside the revised `SOLUTION.md` and `verify.py`, the following sections of the issue body should be synced directly from the new `SOLUTION.md`:
- `### Which open part does this address?` $\leftarrow$ copy revised `## Which open part` (explicitly noting Desai 2026 closed-access / abstract-only availability and framing J-PARC analysis as our empirical $2\times 2$ factorial test).
- `### Earlier submissions this builds on` $\leftarrow$ copy revised `## Comparison with known results` (removes `3.90 sigma` and `audit of Desai (2026)`, adds `[0.80%, 1.70%]` two-point linear interval and Desai abstract-only disclosure).
- `### Result` $\leftarrow$ copy revised `## Result` (removes `3.90 sigma`, attributes `M1`/`896.60 s` strictly as our own empirical linear-in-pressure test, notes Desai 2026 abstract/metadata-only availability, and gives `[0.80%, 1.70%]` two-point linear background interval).
- `### Sources used` $\leftarrow$ copy revised `## Sources` (adds Desai 2026 closed-access/abstract-only note and fixes `2506.01682`, `2611.34804`, `2508.05741`, and `2605.13985` citations).
