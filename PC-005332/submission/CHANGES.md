# Revision Summary (Addressing Reviewer Requests on Issue `#12921`)

This document provides an itemized response to all three reviewer requests on Physics Commons issue `#12921` for **PC-5332**, referencing the exact changes in `submission/PC-005332/SOLUTION.md` and `submission/PC-005332/verify.py`.

---

## Request 1 — Correct Theorem 2 Asymmetry Explanation & Report All 13 Runs in the Asymmetry Test

**Reviewer request:**
> Please correct the asymmetry explanation in Theorem 2: under a rectangular window the abrupt turn-on gives a $1/(f-f_0)^2$ power tail, so the variance diverges and the third central moment is not defined (with a symmetric frequency cutoff it is negative for an upward chirp and grows with the cutoff), and even under Hann tapering your check 3 table has negative $\mu_3$ for five of the seven positive-chirp runs. Please also report all 13 runs in the asymmetry test, since four of the six negative-chirp runs also have $W_R/W_L$ below 1 under the rectangular window, while your one-segment model gives $W_R/W_L$ above 1 for all six.

**Changes made:**

1. **Removed the erroneous rectangular-window "$\mu_3 > 0$ vs $W_R/W_L < 1$" paradox explanation (`SOLUTION.md`, Result item 2, Theorem 2.2–2.3, Comparison table):**
   - **Old:** Claimed under a rectangular window that for an upward-chirping remnant ($\dot{f}>0$), "the global skewness is positive ($\mu_3 > 0$), yet the sharp post-merger turn-on Fresnel overshoot locks the half-maximum ratio below unity at $W_R/W_L \in [0.646, 0.74]$ (confirmed in 7/7 positive-chirp NR runs under rectangular windows, with 6/7 shifting upward under Hann)."
   - **New (`SOLUTION.md` Theorem 2.3; `verify.py` `check_2_chirp_master_curves`):**
     - Proved explicitly from the large-$|x|$ asymptotic expansion $|F(x;\chi)|^2 = x^{-2} - x^{-4} + 8\chi x^{-5} + O(x^{-6})$ (verified to relative error $1.27\times 10^{-9}$ at $x = \pm 500$) that the abrupt rectangular turn-on produces a $1/(f-f_0)^2$ power tail, causing the variance to diverge linearly ($\sigma_x^2(X) = \frac{2X}{\pi} + O(1)$) and rendering the third central moment $\mu_3$ **undefined**.
     - Derived and numerically verified the exact symmetric-cutoff divergence on $[x_c - X, x_c + X]$:
       $$\mu_{3,x}(X; x_c) = \frac{2(x_c - 3\chi)}{\pi}\,X + O(1),$$
       which is **negative** for an upward chirp ($\chi > 0$) and grows linearly with $X$ for both standard cutoffs ($-\frac{6\chi}{\pi}X$ around $f_0$, $-\frac{4\chi}{\pi}X$ around $\bar{f}$): e.g. at $\chi = 0.82, X = 5000$, $\sigma_x^2 = 3183.18$ (vs $3183.10$), $\mu_{3,x}(c=0) = -7826.39$ (vs $-7830.42$), and $\mu_{3,x}(c=\bar{x}) = -5216.91$ (vs $-5220.28$); at finite $T = 20\,\mathrm{ms}, \Delta F = 200\,\mathrm{kHz}, \dot{f} = +0.04\,\mathrm{kHz/ms}$, $\mu_{3,\mathrm{num}} = -1.1879$ vs analytic $-1.1916$ (ratio $0.9969$).
     - Derived and verified the **smooth-taper ($\alpha > 0$) third-moment sign competition** via Theorem 3 ($\mu_3 = \mu_{3,\mathrm{frq}} + \mu_{3,\mathrm{env}} + \mu_{3,\mathrm{curv}}$): even for a pure linear upward chirp ($\ddot{f}=0$), the positive cubic term $\mu_{3,\mathrm{frq}} \propto +\dot{f}^3$ competes against the negative linear turn-on envelope-gradient term $\mu_{3,\mathrm{env}} \propto -\dot{f}$, which diverges as $\mu_3(\alpha) \sim \frac{3 A_0^2}{32 E T_1}[(f_0-\bar{f})+e^{-2\gamma T}(f_T-\bar{f})] \propto -\dot{f}/(\alpha T) \to -\infty$ as $\alpha \to 0^+$ (verified to $1.5\%$ at $\alpha = 0.005$: $-3.6031\times 10^{-2}$ vs $-3.6565\times 10^{-2}$). Even under Hann tapering ($\alpha=1$), $\dot{f} = +0.02\,\mathrm{kHz/ms}$ ($\gamma=0.15\,\mathrm{ms}^{-1}$) gives $\mu_3 = -3.030\times 10^{-5} < 0$, turning positive only at stronger chirp ($\dot{f} = +0.05 \implies \mu_3 = +5.240\times 10^{-4}$).
     - Fixed a minor intermediate sign typo in the derivation of Theorem 3.2 ($\frac{-i}{(2\pi)^3 E}\int (g_c')^* g_c''\,\mathrm{d}t$).

2. **Explained why 5 of 7 positive-chirp runs have $\mu_{3,F} < 0$ under Hann tapering (`SOLUTION.md` Check 3 table; `verify.py` `check_3_parseval_and_zero_skewness`):**
   - Added the full 13-run Check 3 table with post-bounce $\chi_1$ and the 3-term Parseval decomposition ($\mu_{3,\mathrm{frq}}, \mu_{3,\mathrm{env}}, \mu_{3,\mathrm{curv}}$).
   - Explicitly reported and asserted that **11/13** total runs have $\mu_{3,F} < 0$ under Hann tapering, including **5/7** positive-$\chi_1$ runs (`DD2_M135135_HR`, `LS220_M135135_HR`, `LS220_M135135_SR`, `LS220_M1365125_HR`, `SFHo_M140120_HR`), and verified the exact same 5/7 count on the post-bounce Hann interval $[t_1, T]$. Only the two rapidly chirping near-collapse runs (`LS220_M144139_HR`, $\mu_{3,F}=+0.08434$; `SFHo_M135135_HR`, $\mu_{3,F}=+0.01351$) have $+\mu_{3,\mathrm{frq}}$ large enough to overcome curvature ($\mu_{3,\mathrm{curv}} = -0.00179$ on `DD2_M135135_HR`), $\mu_{3,\mathrm{env}}$, and early sideband/bounce asymmetry.

3. **Reported ALL 13 runs in the asymmetry test & withdrew the NR Fresnel-sign-confirmation claim (`SOLUTION.md` Check 6 table; `verify.py` `check_6_zero_fit_f2_and_windows`):**
   - **Old:** `SOLUTION.md` reported only the 7/7 positive-chirp subset in prose, omitting the 6 negative-chirp runs.
   - **New:** Included the full 13-run table (`NR / 1s / 2s` across Rect, Tuk25, Hann) in both `SOLUTION.md` and `verify.py`. Explicitly documented that under Rect, **11/13** NR runs have $W_R/W_L < 1$: **7/7** of the $\chi_1 > 0$ runs **and 4/6** of the $\chi_1 < 0$ runs (`DD2_M135135_SR: 0.352`, `DD2_M140120_HR: 0.899`, `LS220_M140120_HR: 0.588`, `SFHo_M1365125_HR: 0.877`), whereas the 1-segment model gives $W_R/W_L > 1$ for **6/6** negative-$\chi_1$ runs (`1.021–1.632`). Overall $\operatorname{sgn}(W_R/W_L - 1)$ matches NR in only `9/13` (1s) and `8/13` (2s) under Rect, `9/13` (1s) and `7/13` (2s) under Tuk25, and `5/13` (1s) and `8/13` (2s) under Hann.
   - Added a phase-vs-amplitude ablation in `verify.py` on those 4 negative-$\chi_1$ runs: keeping exact NR amplitude with linear chirp stays $> 1$ in 4/4 (`1.017, 2.333, 1.043, 1.054`), while keeping pure exponential amplitude with exact NR phase flips all 4/4 to $< 1$ (`0.794, 0.835, 0.444, 0.792`), proving that nonlinear/non-monotonic NR phase trajectories and FM modulation override the single-chirp asymmetry sign.

---

## Request 2 — Add Constant-Frequency Baseline to Check 6 & Limit Validation Claim

**Reviewer request:**
> Please add a constant-frequency baseline to check 6 and limit the validation claim to what it shows. With the drift set to zero and the same time-domain extraction, median overlap is 0.879/0.871/0.843 (rectangular/Tukey/Hann) against 0.932/0.938/0.957 for the two-segment chirp, so the chirp does help there and for Hann widths. However, the rectangular width error is similar (28.5% against 29.6%), and the median peak-frequency error (11/15/21 Hz against 33/32/52 Hz) and Tukey-to-rectangular peak-power ratio error (6.3% against 9.9%) are smaller without the chirp.

**Changes made (`SOLUTION.md` Result item 5, Claim item 2, Check 6, Comparison table; `verify.py` `check_6_zero_fit_f2_and_windows`):**

- Added the **0-drift constant-frequency baseline (`0s`, $\dot{f}=0$, $f_0 = \bar{f}_g$)** using the exact same strictly time-domain parameter extraction (`extract_postbounce_f2_params`) alongside the 1-segment (`1s`) and 2-segment (`2s`) chirp models across all 13 runs and all 3 windows (Rect, Tuk25, Hann).
- Exact reproduced side-by-side medians now printed by `verify.py` and tabulated in `SOLUTION.md`:

| Metric (13-run median) | Old reported (2-seg only / no baseline) | New `0s` baseline ($\dot{f}=0$) | New `1s` chirp | New `2s` chirp |
|---|---|---|---|---|
| Local overlap (Rect / Tuk25 / Hann) | `0.932` (Rect only) | `0.879 / 0.871 / 0.843` | `0.893 / 0.874 / 0.939` | **`0.932 / 0.938 / 0.957`** |
| $|$FWHM err$|$ (Rect / Tuk25 / Hann) | `29.6% / 36.2% / 15.0%` | **`28.5%`** / `28.0%` / `18.4%` | `29.2%` / **`23.2%`** / **`13.3%`** | `29.6%` / `36.2%` / `15.0%` |
| $|\Delta f_{\mathrm{pk}}|$ (Rect / Tuk25 / Hann) | *(not reported)* | **`11.0 / 15.0 / 21.0 Hz`** | `34.0 / 32.0 / 41.0 Hz` | `33.0 / 32.0 / 52.0 Hz` |
| Peak-power ratio err (`Tuk25/Rect` \| `Hann/Rect`) | `9.9%` \| `19.2%` | **`6.3%`** \| `20.7%` | `12.0%` \| `44.7%` | `9.9%` \| **`19.2%`** |

- Scoped the validation claim strictly to what this comparison shows: piecewise chirp improves local spectral overlap across all three windows and reduces Hann FWHM error, whereas rectangular FWHM error is virtually identical (`28.5%` vs `29.6%`), and the constant-frequency baseline outperforms both chirped models on peak-frequency accuracy (`11/15/21 Hz` vs `33/32/52 Hz`) and `Tuk25/Rect` peak-power ratio (`6.3%` vs `9.9%`).

---

## Request 3 — Test or Withdraw Untested Virial Contraction Claim & Unsupported $f_3$ Broadening Claim

**Reviewer request:**
> Please test or withdraw two physical claims: `verify.py` never evaluates the virial contraction law of Theorem 5 (no values of $\kappa_s$, $x_{\mathrm{rot}}$ or $\xi_\Omega$ are used), so it is not shown to explain the drift sign in the 13 runs, and the predicted broader sidebands do not hold for $f_3$, since your check 7 table has numerical-relativity $W_3$ larger than $W_2$ in only 6 of 13 runs.

**Changes made:**

1. **Withdrew the Theorem 5 virial contraction law claim (`SOLUTION.md` Result item 5, Claim item 1, Theorem 5.3, Check 5, Comparison table; `verify.py` `check_5_energetics_amfm_and_drift_diagnostics`):**
   - **Old:** Theorem 5.2 claimed the compressible virial contraction formula $\frac{\dot{f}_2/f_2}{-\dot{J}/J} = (\frac{3}{2}+\frac{1}{2}x_{\mathrm{rot}})\frac{\kappa_s\xi_\Omega^2}{2}(f_2/f_0)^2 - x_{\mathrm{rot}}$ explained the drift sign flip across all 13 NR runs, even though `verify.py` never evaluated $\kappa_s, x_{\mathrm{rot}}, \xi_\Omega$.
   - **New:** **Withdrew** the virial contraction law from Theorem 5. Explained explicitly that (a) $\kappa_s, x_{\mathrm{rot}}, \xi_\Omega$ are not available in the public GW waveform dataset (`arXiv:1512.06397`, Zenodo `57844`), and (b) the empirical Check 5 table itself shows $(\dot{f}_2/f_2)/(-\dot{J}/J) = -2.05$ (`DD2_M1365125_HR`) and $-2.59$ (`DD2_M140120_HR`), strictly below $-1$, violating the hard lower bound $> -x_{\mathrm{rot}} > -1$ of any purely GW-$J$-driven virial sequence with $x_{\mathrm{rot}} \in (0, 1)$. Theorem 5 now retains only what is proved and verified directly across all 13 runs: GW energetics–damping balance ($E_{22}/E_{\mathrm{PM}} \in [84.4\%, 92.7\%]$) and universal anti-phase AM–FM coupling (13/13 runs, $\operatorname{corr} \in [-0.761, -0.470]$), while Check 5 clearly labels the late-time drift table as empirical diagnostics.

2. **Withdrew the claim that broader sidebands hold for $f_3$ (`SOLUTION.md` Result item 4, Claim item 3, Theorem 4.2 item 2, Check 7 table, Comparison table; `verify.py` `check_7_three_peak_amfm`):**
   - **Old:** Theorem 4 claimed $\gamma_{1,3} = \gamma_2 + \gamma_0 > \gamma_2$ directly predicts broader secondary peaks $W_{1,3} > W_2$, and Check 7 prose highlighted only $W_1 > W_2$.
   - **New:** Restricted $W_{1,3}^{\mathrm{Lor}} = (\gamma_2+\gamma_0)/\pi > \gamma_2/\pi$ strictly to the zero-chirp isolated-peak limit and withdrew any claim of broader $f_3$ peaks. Reported the full 13-run Check 7 table including both NR and Theory $W_2, W_1, W_3$, asserting and highlighting the exact counts:
     - $W_1 > W_2$: holds in **11/13** NR runs and **11/13** Theory runs.
     - $W_3 > W_2$: holds in only **6/13** NR runs and **7/13** Theory runs.
   - Diagnosed both quantitative causes: (i) in strongly chirping near-collapse runs (`LS220_M144139_HR`, `SFHo_M135135_HR`), carrier chirp broadening gives $W_2 > W_3$ (even in the analytical AM–FM spectrum); and (ii) destructive anti-phase AM–FM interference suppresses $P_3/P_2$ to $7\times 10^{-4}$–$1.2\times 10^{-2}$ in 11/13 runs, leaving $f_3$ contaminated by $f_2$'s high-frequency wing and sidelobes (with 6/13 NR $f_3$ peaks lying within $25\,\mathrm{Hz}$ of the $\pm 250\,\mathrm{Hz}$ search-window boundary).
