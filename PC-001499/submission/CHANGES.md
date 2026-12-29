# Summary of Revisions Addressing Reviewer Requests on Issue #11663

This document details how each of the three numbered reviewer requests on Physics Commons Issue `#11663` (2026-12-28) has been resolved in the revised `SOLUTION.md` and `verify.py`.

---

## Point 1 — Align Overall Conclusion with All $>3\sigma$ Results, Clarify $A_{HH}$-Independence of 4FNS Test, and Label LHCb Midpoint as a Proxy

**Reviewer request:**
> The overall conclusion says that all significances are below 3 sigma even at $T^2=1$, but your `verify_output.txt` shows otherwise: the integrated large-$x$ excess is 3.66 to 3.93 sigma and the peak pull 3.5 to 3.7 sigma for the aN3LO, aN3LO+MHOU and NNLO+MHOU ensembles, the $N=3$ moment pulls are 3.00 to 3.06 sigma, and one LHCb bin-3 scenario is at 3.15 sigma. The 4FNS test is independent of $A_{HH}$, so restoring the $A_{HH}$ Sudakov terms cannot lower it; please rewrite the conclusion to match all of these results, and label the LHCb 'NNLO+MPI' row as a proxy, since the code computes it as the average of the Pythia8 and Herwig7 NLO+PS numbers.

**Changes made in `SOLUTION.md` and `verify.py`:**
1. **Rewrote `## Result`, `### Overall Quantitative Conclusion on PC-001499`, `## Claim`, `## Verification`, and `## Comparison with known results`** to remove the false claim that "all significances lie below $3\sigma$" and to report every $>3\sigma$ significance explicitly and faithfully:
   - **Exact $A_{HH}$-independent 4FNS null test ($H_0: c_{\mathrm{3FNS}}^+ \equiv 0$, Module 4):** Explicitly stated that because $H_0$ has **zero $A_{HH}$ dependence**, restoring $A_{HH}$ Sudakov terms cannot lower it. All $>3\sigma$ outputs are now highlighted directly in the summary and conclusion:
     - Integrated large-$x$ 4FNS excess $\int_{0.20}^{0.70}(x c_4^+ - x c_{\mathrm{pert}}^{\mathrm{3L}})\,dx$: **`+0.643 ± 0.163 ± 0.009%` (`3.93σ`)** on `NNPDF40_nnlo_as_01180_mhou`, **`+0.638 ± 0.174 ± 0.007%` (`3.66σ`)** on `NNPDF40_an3lo_as_01180`, and **`+0.625 ± 0.169 ± 0.008%` (`3.70σ`)** on `NNPDF40_an3lo_as_01180_mhou` (vs. `+0.573 ± 0.194 ± 0.008%`, `2.96σ`, on baseline `NNPDF40_nnlo_as_01180`).
     - Pointwise 4FNS peak pull: **`+3.70σ`** ($x=0.30$, `nnlo_mhou`), **`+3.71σ`** ($x=0.40$, `an3lo`), **`+3.51σ`** ($x=0.35$, `an3lo_mhou`) (vs. `+2.65σ` at $x=0.45$ on baseline `nnlo`).
     - Multi-point correlated $\chi^2$: 5-point $\chi^2/5$ ($x \in \{0.2, 0.3, 0.4, 0.5, 0.6\}$) is `16.68/5` (`2.80σ`, `nnlo_mhou`), `14.43/5` (`2.48σ`, `an3lo`), `14.80/5` (`2.53σ`, `an3lo_mhou`), `8.84/5` (`1.57σ`, `nnlo`); additionally, `verify.py` now explicitly prints the $p$-value and $\sigma$-equivalent of the 7-point $H_0$ $\chi^2/7$ (`22.54/7`, $p = 2.05\times 10^{-3}$, **`3.08σ`** on `nnlo_mhou`; `17.18/7`, $p = 1.63\times 10^{-2}$, `2.40σ` on `an3lo_mhou`).
   - **3FNS Mellin moments after restoring `dSud` (Module 3):** Explicitly stated that the **$N=3$ pull remains right at $3.0\sigma$ (`+3.06σ` `nnlo_mhou`, `+3.04σ` `an3lo`, `+3.00σ` `an3lo_mhou`)** even after restoring `dSud`, whereas **$N=2$ (`+1.22–1.53σ`)** and **$N \ge 4$ (`+2.66–2.71σ` at $N=4$, `+2.25–2.31σ` at $N=5$, `+1.94–2.02σ` at $N=6$)** lie below $3\sigma$. Also added `sNNLL` ($\sigma_{\mathrm{NNLL}}$) alongside `sEKO3` ($\sigma_{\mathrm{EKO3}}$) in both `verify.py` and `SOLUTION.md` (and fixed the `NNPDF40_an3lo_as_01180_mhou` NNLL equation from `0.272_pdf` to the exact `0.2933_pdf` so `+0.6683 / sqrt(0.2933^2 + 0.3203^2 + 0.0542^2) = +1.53σ` is directly verifiable by hand).
   - **LHCb 13 TeV $Z+c$ reassessment (Module 7):**
     - Relabeled row 4 in both `verify.py` and `SOLUTION.md` from `"Gauld NNLO+MPI midpoint + full scale/shower/MPI unc"` to **`"Gauld NLO+PS (Py8/Hw7 midpoint, w/ MPI) proxy for NNLO+MPI + full unc"`**, with an explicit note explaining that LHCb's experimental jet-flavour tag is IRC-unsafe (`arXiv:2302.12844` App. A), so no fixed-order massless NNLO prediction exists for the measured bins, and `0.5 * (NLO+Py8 + NLO+Hw7)` with MPI from Fig. 10c serves purely as a proxy motivated by Fig. 7a (where IRC-safe NNLO lies between Pythia8 and Herwig7).
     - Explicitly reported in both the summary and conclusion that this proxy scenario retains a **`+3.15σ`** bin-3 pull (above $3\sigma$), and added the standalone `"Gauld NLO+Hw7 (w/ MPI) + scale + Py8/Hw7 shower/IRC unc"` row (`bin-3 pull = +3.49σ`, 3-bin $\chi^2/3 = 13.40\text{--}15.44$, `2.89–3.18σ`) to bracket the full Pythia8–Herwig7 shower envelope transparently.
   - Added explicit assertions in `verify.py` checking $p_{\mathrm{Sud}}(N=3) \in [2.995, 3.10]$, $p_{\mathrm{Sud}}(N \ge 4) < 2.80$, peak 4FNS pull $> 3.50\sigma$, and integrated 4FNS excess $> 3.65\sigma$ for the three modern NNPDF4.0 ensembles.

---

## Point 2 — Remove Ad Hoc $T^2 = 10$ Inflation on NNPDF Monte Carlo Replicas

**Reviewer request:**
> The $T^2=10$ results multiply the variance of NNPDF Monte Carlo replicas by 10. Tolerance is a prescription for Hessian fits such as CT18 and MSHT20, and the NNPDF4.0 paper (`arXiv:2109.02653`) states that those tolerance-inflated uncertainties are directly comparable to NNPDF's own. Please justify this extra factor specifically for NNPDF, or remove it and the conclusions that rest on it (including 'at most 1.2 sigma').

**Changes made in `SOLUTION.md` and `verify.py`:**
1. **Removed all $T^2 = 10$ rescaling of NNPDF4.0 Monte Carlo replica variances** from `verify.py` (`p_t10` column removed from Module 3; `pT10`, `chi2_T10`, `pv10`, `s10`, and `T10` outputs removed from Module 4; `T1` labels replaced by native NNPDF MC labels).
2. **Removed every conclusion and number in `SOLUTION.md` resting on $T^2 = 10$**, including all `$T^2=10$` table entries, `$+0.68\sigma$`, `$+1.04\sigma$`, `$+0.82\sigma$`, `$+1.11\sigma$`, `$0.11\sigma$`, `$+1.17\sigma$`, and the claim `"falling to <= 1.2 sigma under global-fit tolerance T^2=10"`.
3. **Added exact citation and discussion of `arXiv:2109.02653` (Sec. 5.3)** in `## Derivation` (Sec. 3), `## Result`, and `## Sources`, stating explicitly that tolerance inflation is a prescription for fixed-parametrization Hessian fits (`CT18`, `MSHT20`) intended to make their uncertainties comparable to NNPDF's neural-network Monte Carlo ensemble, so no extra $T^2$ factor is applied to NNPDF4.0.
4. **Contrasted native NNPDF4.0 results transparently with published Hessian/sampling studies** without rescaling NNPDF: specifically `CT18FC`'s own $\Delta\chi^2 = 10$ and $\Delta\chi^2 = 30$ intervals (`arXiv:2211.01387` Eq. `(FC-moments)`, e.g., BHPS3 $0.48^{+0.63}_{-0.43}\%$ at $\Delta\chi^2=10$ and $0.48^{+0.90}_{-0.48}\%$ at $\Delta\chi^2=30$, consistent with zero), `arXiv:2205.10444` (hopscotch sampling audit), and `arXiv:2407.07944` (like-for-like MSHT-parametrization stress test on the NNPDF4.0 dataset).

---

## Point 3 — Withdraw `CT18FC` "Grid Discontinuity / Error" Claim and Quantitatively Verify $\mathcal{O}(\alpha_s^2)$ Matching + Evolution + Positivity Clipping

**Reviewer request:**
> The reported `CT18FC` 'grid discontinuity' between 1.27 and 1.334 GeV looks like the expected $\mathcal{O}(\alpha_s^2)$ heavy-quark threshold matching: the charm momentum rises by the same 0.37% for the BHPS3, MBMC and MCME central sets, and your own $N=2$ matching coefficients with the grid's gluon and light-quark momentum give about 0.20%, which with roughly 0.08% of evolution accounts for most of it. Please remove the claim of an error in the published grid, or show that a step remains after matching and evolution are subtracted.

**Changes made in `SOLUTION.md` and `verify.py`:**
1. **Completely removed the claim of a published LHAPDF6 grid error/discontinuity in `CT18FC`** across `## Result`, `## Claim`, `## Verification`, `## Comparison with known results`, and `verify.py`.
2. **Embedded exact `Q = 1.270000` and `Q = 1.334159 GeV` slices from verified `CT18FC.tar.gz`** (SHA-256 `70593ea11b7b4db0c90a08496a5342e2bd9a6b371ec213043be28fea5f5b50ab`) into `verify.py` (`PDF_DATA_B64["ct18fc_threshold_audit"]`) and performed a full quantitative decomposition in **Module 5** across all four central sets (`BHPS3(d0)`, `MBMC(d0)`, `MCME(d0)`, `CT18X(d0)`) at $N = 2, 4, 6$:
   - Confirmed that subgrid 1's lower boundary knot $Q = 1.270000\text{ GeV}$ stores the **pre-matching ($n_f=3$)** boundary PDF (continuous with subgrid 0, mirroring the $b$-quark threshold at $Q = 4.75\text{ GeV}$), while the first strictly above-threshold knot $Q = 1.334159\text{ GeV}$ stores the post-matching ($n_f=4$) evolved PDF.
   - Decomposed the observed jump $\Delta M_N(1.27 \to 1.334159\text{ GeV})$ into:
     1. Exact $\mathcal{O}(a_s^2)$ light-to-heavy matching ($A_{Qg}^{(2)}, A_{Qq}^{\mathrm{PS},(2)}$, with $A_{HH}^{(1)} = 0$),
     2. Exact 2-loop 4FNS DGLAP evolution ($Q = 1.27 \to 1.334159\text{ GeV}$), and
     3. CTEQ's standard small-$x$ positivity clipping ($xc^+ \ge 0$ where $A_{Qg}^{(2)} \otimes g < 0$ for $x \lesssim 0.015$, independently confirmed by the $+0.052\text{--}0.058\%$ total momentum-sum uptick $100.014\% \to 100.072\%$).
   - **Old vs. new interpretation and exact numbers (BHPS3(d0) representative; all 4 models tabulated in `SOLUTION.md` and asserted in `verify.py`):**
     - **Old claim:** `"published LHAPDF6 grid discontinuity in CT18FC ... jumps sharply between knot 0 (1.27 GeV) and knot 1 (1.334159 GeV) to M2 = 0.8436%, M4 = 0.0773%, M6 = 0.0153% (+31% at N=4)"`.
     - **New exact accounting (`BHPS3(d0)`):**
       - $N=2$: observed `+0.36888%` vs. $\mathcal{O}(a_s^2)$ matching (`+0.20134%`) $+$ 2-loop DGLAP (`+0.10234%`) $+$ small-$x$ positivity clip (`+0.05940%`) $= +0.36307\%$, residual **`+0.00581%`** (consistent with $\mathcal{O}(\alpha_s^3)$ NNLO DGLAP evolution; total momentum sum rises by `+0.0580%`, matching the `+0.0594%` clip).
       - $N=4$: observed `+0.01840%` vs. `+0.01857% - 0.00004% + 0.00000% = +0.01853%`, residual **`-0.00013%`**.
       - $N=6$: observed `+0.00345%` vs. `+0.00377% - 0.00028% + 0.00000% = +0.00348%`, residual **`-0.00004%`**.
     - Across `MBMC(d0)`, `MCME(d0)`, and `CT18X(d0)`, residuals are identically `+0.00573–0.00587%` ($N=2$) and `< 0.0002%` ($N=4, 6$), asserted in `verify.py` (`abs(resid) < 0.010%` at $N=2$, `< 0.0003%` at $N=4, 6$).
3. **Corrected `CT18FC` handling in Module 2 and Module 5 (`scale_qc`):**
   - Previously, Module 2 and Module 5 applied 4FNS$\to$3FNS backward matching directly to the pre-matching ($n_f=3$) knot $Q = 1.27\text{ GeV}$ (giving spurious `NNLO_e = +0.3576%` and an artificial `0.7590%` $Q_c$-spread across $[1.27, 4.00\text{ GeV}]$).
   - Now Module 2 reports `CT18FC`'s pre-matching 3FNS inputs at $Q = 1.27\text{ GeV}$ cleanly alongside backward-matched 3FNS values from the first post-matching 4FNS knot $Q = 1.334159\text{ GeV}$ (`BHPS3(d0)`: `4F(1.334) = +0.8436%` $\to$ `NNLO_noAHH = +0.5449%` [recovering `0.4748% + 0.0594%` clip $+ \sim 0.01\%$ 3L evol], `N3LO_noAHH = +0.1332%`, `N3LO_RGE_wAHH = +0.1578%`), and Module 5 evaluates `CT18FC` scale stability strictly over its post-matching 4FNS knots $Q_c \in [1.334, 4.00\text{ GeV}]$ (`N3LO_noAHH` spread `0.3222%` at $N=2$, `0.0075%` at $N=4$, `0.0008%` at $N=6$).

---

## Additional Primary-Source Bibliography Corrections

While verifying all primary sources directly from arXiv e-prints, we also corrected three bibliographic attributions carried over from the earlier draft:
- `arXiv:2209.14872`: corrected author/title to M. Begel, S. Hoeche, M. Schmitt, H.-W. Lin, P. M. Nadolsky, C. Royon et al., *Precision QCD, Hadronic Structure & Forward QCD, Heavy Ions: Report of Energy Frontier Topical Groups 5, 6, 7 submitted to Snowmass 2021* (previously attributed to S. Amoroso et al.).
- `arXiv:2612.38700`: corrected authors/title to C. Biello, T. Generet, M. Niggetiedt, *Heavy-quark perturbative fragmentation functions and time-like matching equations at NNLO QCD*.
- `arXiv:2512.13508` and `arXiv:1510.00009`: restored full author lists from the opened arXiv TeX headers, and ensured every single entry in `## Sources` corresponds to an opened source with URL/arXiv link.
