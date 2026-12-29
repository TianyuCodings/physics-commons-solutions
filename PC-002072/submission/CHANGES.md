# Summary of Changes for PC-002072 (Revision Addressing Issue #11693 Review)

This document details how each of the three numbered reviewer requests on issue #11693 (plus the bibliographic title discrepancies flagged by the automatic arXiv check) has been addressed in `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1 — Withdrawing the Claimed 1L Refutation & Adding Synthetic Free-1L Identifiability Tests

> **Reviewer point:** The claimed refutation of the single-lifetime (1L) model does not fit that model to data, since it inserts the pair-breaking width from the two-lifetime fit (Bi-2212) or a width estimated from the nodal FWHM plus an assumed $d$-wave gap (Bi-2223) into the 1L criterion; either fit 1L with its own free gap and width (including resolution and background) to the published spectra and compare residuals with the two-lifetime fit, or withdraw the word "refuted" and present these as model-dependent illustrations.

**Changes made:**
1. **Verified raw-data availability:** Direct inspection of Kondo et al. (2015, `PMC4510699`), Herman et al. (2026, `arXiv:2602.02097`), and Ideta et al. (2025, `PMC12559703` / `arXiv:2502.16013`, whose Data Availability section states *"The data that support the findings of this study are available from the corresponding author upon request"* with no published Source Data file) confirmed that tabulated raw EDC spectra with uncertainties are not publicly released.
2. **Withdrew all claims of "refuted" / "ruling out" / "smoking-gun" for the 1L model:**
   - Removed every claim that the 1L model is "refuted" or "ruled out" by Bi-2212 OP92 or Bi-2223 UD75/UD80 IP across `## Result` (table Regime I), `## Claim`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
   - Reframed both Bi-2212 OP92 (Kondo 2015 / Herman 2026 Figs. 13–14) and Bi-2223 UD75/UD80 IP (Ideta 2025 Figs. 2b, 4a, S4c) explicitly as **model-dependent cross-consistency illustrations** that test compatibility of the 1L threshold with externally fixed parameters (MRDP-fitted $(\Delta, \Gamma)$ for Bi-2212; deconvolved nodal FWHM $\Gamma_{\mathrm{tot}}$ plus an assumed $d$-wave gap $\Delta(\phi) = \Delta_0\sin 2\phi$ for Bi-2223), rather than unconstrained raw-EDC fits.
3. **Added quantitative synthetic free-1L identifiability fits (`verify.py` Sec. 6a-ii; `SOLUTION.md` Result, Claim, and Derivation):**
   - Fitted the resolution-convolved 1L model $A_0 S_{\sigma_R}^{\mathrm{1L}}(\omega; \Delta_{\mathrm{1L}}, \Gamma_{\mathrm{1L}}) + B$ with **free** $(\Delta_{\mathrm{1L}}, \Gamma_{\mathrm{1L}}, A_0)$ and optional constant background $B \ge 0$ to the resolution-convolved MRDP spectra:
     - **Bi-2212 OP92 $\theta = 4.4^\circ, 92$ K ($|\omega| \le 35$ meV):** free 1L achieves relative $L^2$ error $2.41\%$ ($B = 0$: $\Delta_{\mathrm{1L}} = 3.95, \Gamma_{\mathrm{1L}} = 10.66$ meV) and $1.94\%$ (free $B \ge 0$, $b = 3.4\%$: $\Delta_{\mathrm{1L}} = 4.43, \Gamma_{\mathrm{1L}} = 9.36$ meV), vs. MRDP $\Delta = 1.60, \Gamma = 3.60, \Gamma_s = 8.00$ meV.
     - **Bi-2212 OP92 $\theta = 10.0^\circ, 94$ K ($|\omega| \le 35$ meV):** free 1L achieves $2.80\%$ ($B = 0$) and $1.82\%$ (free $B \ge 0$, $b = 9.2\%$: $\Delta_{\mathrm{1L}} = 7.17, \Gamma_{\mathrm{1L}} = 11.31$ meV, $0.4\%$ dip), vs. MRDP $\Delta = 3.10, \Gamma = 6.00, \Gamma_s = 10.50$ meV.
     - **Bi-2223 UD75 IP $\phi = 3.3^\circ, 150$ K ($|\omega| \le 80$ meV):** free 1L achieves $8.57\%$ ($B = 0$, $8.9\%$ dip) and $5.88\%$ (free $B \ge 0$, $b = 10.7\%$: $\Delta_{\mathrm{1L}} = 15.93, \Gamma_{\mathrm{1L}} = 14.30$ meV, $18.6\%$ dip), vs. MRDP $\Delta = 8.62, \Gamma = 7.76, \Gamma_s = 19.39$ meV ($31.1\%$ dip).
   - This directly demonstrates why unconstrained 1L fits can partially mimic MRDP $k_F$-EDCs via gap inflation ($1.8\times\text{--}2.8\times$) and background trade-off, confirming that raw-data model selection requires published numerical spectra or multi-observable ARPES constraints.

---

## Reviewer Request 2 — Narrowing Regime II & Overall Conclusions, Full Bound Ranges, and Origin of the 3% Threshold

> **Reviewer point:** Narrow the Regime II and overall conclusions: quote the full bound range consistently (including Bi-2212 OP93 at 180 K: 64.9% of the $d$-wave gap and width ratio 1.55 at 3%, and about 64%–85% across cases at 5%); explicitly state these bounds do not decide between gap closure and a finite gap; drop claims of true closure and of resolving all four parts; explain where the 3% threshold comes from.

**Changes made:**
1. **Consistent full-range reporting across ALL sections (`SOLUTION.md` Result, Claim, Which open part, Derivation, Comparison with known results; `verify.py` Sec. 6d):**
   - **Old numbers quoted in `## Claim` and `## Comparison (iv)`:** `49–56%` of $\Delta_d$ and `>= 1.80–2.07` (omitting Bi-2212 OP93 at $180$ K and omitting the $\epsilon = 5\%$ percentages).
   - **New full ranges across ALL 5 evaluated Kondo (2013) cases (computed and asserted in `verify.py` Sec. 6d):**
     - At $\epsilon = 2\%$: $\Delta_{\max}/\Delta_d = \mathbf{39.5\%\text{--}52.6\%}$, required $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge \mathbf{1.91\text{--}2.55}$.
     - At $\epsilon = 3\%$: $\Delta_{\max}/\Delta_d = \mathbf{48.8\%\text{--}64.9\%}$ (including **$64.9\%$** for Bi-2212 OP93 at $180$ K), required $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge \mathbf{1.55\text{--}2.07}$ (including **$1.55$** at $180$ K).
     - At $\epsilon = 5\%$: $\Delta_{\max}/\Delta_d = \mathbf{64.0\%\text{--}85.1\%}$ (including **$85.1\%$** at $180$ K), required $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge \mathbf{1.18\text{--}1.57}$.
     - At $\epsilon = 8\%$: $\Delta_{\max}/\Delta_d = \mathbf{82.8\%\text{--}110.3\%}$, required $\Gamma_{\mathrm{arc}}/\Gamma_{\mathrm{AN}} \ge \mathbf{0.91\text{--}1.21}$.
   - Added a $\Delta_0$ scale-invariance check ($\Delta_0 = 34, 38, 42$ meV for Bi-2212 OP93 $165$ K: $\Delta_{\max}(3\%)/\Delta_d = 48.83\%, 48.79\%, 48.75\%$, spread $< 0.1$ percentage points).
2. **Dropped all claims of "true gap closure" in Regime II:**
   - Replaced `"True near-nodal gap closure or strong non-d-wave suppression"` in the Regime II table and text with `"Departure from an unmodified isotropically damped d-wave gap (does NOT decide between Delta = 0 and a suppressed finite gap 0 < Delta <= Delta_max)"`.
   - Explicitly stated in `## Result`, `## Claim`, `## Which open part`, `## Derivation`, and `## Comparison with known results` that these upper bounds **do not decide between true gap closure ($\Delta = 0$) and a reduced finite near-nodal gap**.
3. **Dropped the claim of "resolving all four parts":**
   - Removed `"We directly resolve all four parts within the phenomenological ARPES line-shape framework."` from `## Which open part`.
   - Explicitly separated Parts 1–3 (proved mathematically within the stated spectral models) from Part 4 (only partially addressed, explicitly listing the open questions of $\Delta = 0$ vs. reduced finite $\Delta$ in Regime II and raw-EDC model comparison).
4. **Explained the origin of the 3% threshold (`SOLUTION.md` Result table & Derivation):**
   - Documented directly from Kondo et al. (2013, `arXiv:1208.3448`) that no numerical per-point error bars are published on $D_{\mathrm{MDC}}(E_F, T)$ (only on $T^*$ and $T_{\mathrm{arc}}$ in Fig. 3), and that $\epsilon = 3\%$ is an estimated visual plateau-flatness floor derived from the $\sim \pm 2\text{--}3\%$ point-to-point scatter on the gapless nodal plateau (Fig. 1b: $\sim \pm 2\text{--}2.5$ out of $\sim 83$ arb. units) and high-$T$ arc plateaus (Fig. 2e: $\sim \pm 1.5\text{--}2$ out of $\sim 60$ units; Fig. 2n: $\sim \pm 1.5\text{--}2$ out of $\sim 55\text{--}60$ units), together with the $\sim 2\text{--}3\%$ normalization-scheme difference in Fig. S1f. Because this is a visual estimate rather than a formal $1\sigma$ error bar, full sensitivity across $\epsilon \in \{2\%, 3\%, 5\%, 8\%\}$ is reported.

---

## Reviewer Request 3 — Fixing Corollary (ii) of Theorem 3 & Verifying the Counterexample

> **Reviewer point:** Corollary (ii) of Theorem 3 is false as stated, because mirror symmetry does not guarantee two peaks with a dip after resolution broadening (for a 5 meV gap, 5 meV width, 20 meV resolution, and 80 K the spectral function has two peaks but the Fermi-divided curve has a single maximum, consistent with your own 9.1 meV threshold); restrict it to cases where the convolved curve is itself two-peaked.

**Changes made:**
1. **Corrected Corollary (ii) of Theorem 3 (`SOLUTION.md` Result §1.3 & Derivation Proof of Theorem 3):**
   - Replaced the false unrestricted statement (*"every bimodal symmetric superconductor has identical occupied and unoccupied peak heights ($h_+ \equiv h_-$) in $g_{\mathrm{conv}}$, with dip minimum at $+\omega_s$ and rigid peak-position offset $\omega_+ - |\omega_-| \equiv 2\omega_s$"*) with the exact restricted statement:
     - Mirror symmetry $g_{\mathrm{conv}}(\omega_s + \delta) \equiv g_{\mathrm{conv}}(\omega_s - \delta)$ does **not** guarantee that a bimodal bare $A(u)$ remains two-peaked after resolution convolution; whenever $g_{\mathrm{conv}}''(\omega_s) \le 0$ ($\Delta \le \Delta_c^{\mathrm{FD\text{-}conv}}$), $g_{\mathrm{conv}}(\omega)$ merges into a single maximum at $+\omega_s$.
     - **Restricted strictly to cases where the convolved curve $g_{\mathrm{conv}}(\omega)$ is itself two-peaked** (local dip minimum at $+\omega_s$ and symmetric maxima $\omega_\pm = \omega_s \pm \Omega_p$ with $\Omega_p > 0$, i.e. $\Delta > \Delta_c^{\mathrm{FD\text{-}conv}}$ for 1L/NF/MRDP), mirror symmetry guarantees $h_+ \equiv h_-$, dip minimum at $+\omega_s$, and peak midpoint $\frac{1}{2}(\omega_+ + \omega_-) \equiv +\omega_s$; additionally, $\omega_+ - |\omega_-| \equiv 2\omega_s = \sigma_R^2/(k_B T)$ holds specifically when $\Omega_p > \omega_s$ (so the lower peak remains on the occupied side $\omega_- < 0 < \omega_+$).
   - Also supplied an exact monotone-likelihood-ratio proof of Corollary (i) for every even $A(u)$ strictly decreasing in $|u|$.
2. **Added explicit counterexample & bimodal checks in `verify.py` (Secs. 3e–3f):**
   - **Sec. 3e (reviewer's exact counterexample):** $\Delta = 5$ meV, $\Gamma = 5$ meV, $\Delta E_{\mathrm{FWHM}} = 20$ meV ($\sigma_R = 8.493$ meV), $T = 80$ K. Asserts that bare $A_{\mathrm{1L}}$ is strictly bimodal ($\Delta > \Delta_c^{\mathrm{1L}}(\sigma_R = 0) = 2.887$ meV, peaks at $\pm 4.551$ meV, bare dip $L_{\mathrm{bare}} = 17.16\%$), whereas $g_{\mathrm{conv}}(\omega)$ is **strictly unimodal** with $g_{\mathrm{conv}}''(\omega_s) = -1.273 \times 10^{-4}\text{ meV}^{-3} < 0$ and a single maximum at $\omega = +\omega_s = +5.232$ meV (consistent with $\Delta = 5 < \Delta_c^{\mathrm{FD\text{-}conv}} = 9.105$ meV).
   - **Sec. 3f (restricted Corollary (ii) above $\Delta_c^{\mathrm{FD\text{-}conv}}$):** Verifies $h_+ \equiv h_-$ and $\frac{1}{2}(\omega_+ + \omega_-) \equiv \omega_s$ at $\Delta = 9.3, 10.0, 15.0$ meV, demonstrating both the edge case $0 < \Omega_p = 3.720 < \omega_s$ ($\Delta = 9.3$ meV, both peaks positive at $+1.511$ and $+8.952$ meV, $\omega_+ - |\omega_-| = 7.441 \neq 2\omega_s$) and the standard case $\Omega_p > \omega_s$ ($\Delta = 10.0, 15.0$ meV, $\omega_- < 0 < \omega_+$, $\omega_+ - |\omega_-| \equiv 2\omega_s = 10.464$ meV).

---

## Additional Verification & Bibliographic Corrections

1. **Fixed unverified `g_bare` asymmetry number at Bi-2223 $200$ K:** Previous `SOLUTION.md` table line 46 quoted `"-0.38% opposite-sign (g_bare)"` (not printed by previous `verify.py`). `verify.py` Sec. 3g now computes the exact value at $T = 200$ K, $\Delta E = 6$ meV, $\Omega_p = 24.7$ meV: $h_+/h_- = 1.00674$ (**$+0.67\%$** opposite-sign unoccupied-peak amplification; asymptotic tail $+1.10\%$), now consistent across all sections of `SOLUTION.md`.
2. **Corrected arXiv bibliographic metadata in `## Sources`:** Directly verified all 23 arXiv records and fixed the title/author discrepancies flagged by the automatic check on issue #11693 (`arXiv:1508.06252` Reber et al. 2015; `arXiv:1701.04430` Herman & Hlubina 2017) as well as Sobota et al. (`arXiv:2008.02378`), Chubukov et al. (`arXiv:0709.1650`), and N. K. Shah et al. (`arXiv:2509.12568`).
