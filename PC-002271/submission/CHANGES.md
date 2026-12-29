# Changes Addressing Reviewers' Requests on Issue #11901 (PC-002271)

All three reviewer requests on issue `#11901` have been addressed in full in [SOLUTION.md](file:///workspace/submission/PC-002271/SOLUTION.md) and verified programmatically in [verify.py](file:///workspace/submission/PC-002271/verify.py) (which exits `0` in **22.07 s** using only Python stdlib + `numpy` + `scipy`, with zero network access).

---

## Reviewer Point 1: Two-Gap Exclusion, Rate Selection Mismatches (`55`, `5.0`, `0.38`), and Mass-Dependent Cross-Gap Sensitivity

**Reviewer's critique:** `55` (used as $R_{LL}$) is the early-O4a rate of `GW230529`-like mergers with $m_2 \approx 1.4\,M_\odot \notin [2, 5]\,M_\odot$ (`arXiv:2404.04248`); `0.38` (used as $R_{UU}$) is selected by primary mass only (`arXiv:2605.27226`), not both masses in $[60, 120]\,M_\odot$; every quoted cross-gap expected count used `55` or its reweighted `5.0`; and widening the lower interval to include $1.4\,M_\odot$ requires cross-gap sensitivity across those pairs and the whole mass distribution rather than only the point $(60, 5)\,M_\odot$.

**Exact resolution (withdrawn exclusion + repaired audit & observed-event frontier):**
1. **Withdrawn claim:** We **withdraw** the claim that GWTC-5.0 cross-gap null detections exclude a unified two-gap PBH population, and remove all invalid expected cross-gap counts (`<N_UL> >= 12.8–29.2`, `6.6–8.8`) based on plugging `55`, `5.0`, and `0.38` into $\langle VT \rangle(60, 5) = 1.3\,\mathrm{Gpc}^3\,\mathrm{yr}$. We also withdraw the claim in Theorem 2 that applying the point limit $R_{UL}(60, 5) \le 2.304$ universally closes the CMB-free and mass-filtered escape hatches across arbitrary extended mass functions.
2. **Direct audit of GWTC-5.0 events and official O1–O4b cumulative injections (`doi:10.5281/zenodo.19500052`):**
   - **Canonical lower gap $[2, 5]^2\,M_\odot$:** **Zero** O1–O4b detections have both components in $[2, 5]\,M_\odot$, giving only a 95% Poisson *upper limit* $R_{LL} < 5.23\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ at $(5, 5)\,M_\odot$ ($4.74$ with PBH $(t/t_0)^{-34/37}$ redshift evolution; up to $44.1$ at $(2, 2)\,M_\odot$), rather than a lower bound of $55$.
   - **Asymmetric `GW230529` box $[2.5, 4.5] \times [1.2, 2.0]\,M_\odot$:** From `zenodo.19500052`, $\langle VT \rangle_{\rm O1\text{--}O4b}(3.6, 1.4) = 0.0756 \pm 0.0036\,\mathrm{Gpc}^3\,\mathrm{yr}$ (const) / $0.0795$ (PBH $z$-evol), updating the single-event Jeffreys-prior rate from early-O4a `55` to **$15.65^{+36.03}_{-13.32}$ [const] / $14.88^{+34.27}_{-12.67}\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ [PBH $z$-evol]** (5th percentile $2.33 / 2.21$).
   - **Canonical upper gap $[60, 120]^2\,M_\odot$:** Replacing the primary-mass-only `0.38` with the actual two O1–O4b detections having both medians in $[60, 120]\,M_\odot$ (`GW190521` $(85, 66)$ and `GW231028_153006` $(91, 63)$ over $\langle VT \rangle = 73.40, 69.36$ [const] / $123.02, 115.66$ [PBH $z$-evol] $\mathrm{Gpc}^3\,\mathrm{yr}$) gives **$R_{UU}^{\rm O1\text{--}O4b}([60, 120]^2) = 0.0305^{+0.0470}_{-0.0225}$ [const] / $0.0182^{+0.0282}_{-0.0134}\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ [PBH $z$-evol]** (consistent with `arXiv:2605.27226`'s 99.9th percentile of $m_2$ at $57.9\,M_\odot$, i.e. $\sim 0.024\text{--}0.037\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$; or $0.0491 / 0.0298$ for 3 events in $[60, 150]^2$ including `GW231123`).
   - **Full cross-gap injection coverage (`zenodo.19500052`):** Out of $1.568\times 10^9$ generated ($1.578\times 10^6$ found) injections, **only 9** detected injections fall in $[60, 120] \times [1, 5]\,M_\odot$, all inside $[60, 80] \times [2, 5]\,M_\odot$ (**0** in $[60, 120] \times [1, 2]\,M_\odot$ and **0** in $[80, 120] \times [1, 5]\,M_\odot$). Box-averaged sensitivities are $0.380 \pm 0.189$ ($[60, 80] \times [3.5, 5]$), $0.413 \pm 0.272$ ($[60, 80] \times [2, 3.5]$), $0.166 \pm 0.075$ ($[60, 120] \times [2, 5]$), and $0.107 \pm 0.048\,\mathrm{Gpc}^3\,\mathrm{yr}$ ($[60, 120] \times [1.2, 5]$). Therefore, current O1–O4b cross-gap null detections do **not** exclude a unified two-gap PBH population across the full mass plane.
3. **New constructive results replacing the withdrawn exclusion:**
   - **Three-interval Theorem 1 extension:** For $I_a = [2.5, 4.5], I_b = [1.2, 2.0], I_U = [60, 120]\,M_\odot$, we prove $\sqrt{R_{Ua} R_{Ub}} \ge 3.1322\sqrt{R_{ab} R_{UU}}$ and $R_{Ua} + R_{Ub} \ge 6.2644\sqrt{R_{ab} R_{UU}}$ (early 2-body; $4.5452 / 9.0905$ late capture), setting a quantitative O5/3G target $R_{Ua} + R_{Ub} \ge 3.26$ [E2] / $4.73$ [cap] $\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ for median O1–O4b `GW230529` + $[60, 120]^2$ PBH rates.
   - **Observed-event Theorem 2 Pareto frontier:** Optimizing globally across 23 mass bins in $[1.2, 1000]\,M_\odot$ for the actual `GW230529` box $[2.5, 4.5] \times [1.2, 2.0]$ vs $[60, 120]^2$ under standard $S_1 S_2$ + Carr et al. (2026) non-GW constraints (incl. CMB) gives $R_{UU}^{\max} = 2.434\times 10^{-4}\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ at the O1–O4b median $R_{230529} = 14.9$ ($75\times$ below $0.0182$, $20\times$ below the 5th percentile $4.8\times 10^{-3}$; and $4.522\times 10^{-6}$ for $[75, 120]^2$), while explicitly identifying the surviving corners: the low-rate 5th-percentile tail ($R_{230529} = 2.21 \implies R_{UU}^{\max} = 0.0190$ at $[60, 120]^2$, though still $\le 1.074\times 10^{-3}$ at $[75, 120]^2$), CMB-free scenarios ($R_{UU}^{\max} = 1.278$ at $2.21$, $9.320\times 10^{-3}$ at $14.9$), and suppressed light-on-heavy disruption.

| Quantity | Old submission (`#11901`) | Revised submission |
|---|---|---|
| Lower-gap rate used | $R_{LL} = 55$ (and $5.0$) assigned to $[2, 5]^2$ | $[2, 5]^2$ has $0$ events ($95\%$ UL $< 5.23$ at $(5,5)$); `GW230529` $[2.5,4.5]\times[1.2,2.0]$ updated O1–O4b rate $= 15.65$ [const] / $14.88$ [PBH $z$] |
| Upper-gap rate used | $R_{UU} = 0.38$ ($m_1$-only) | $[60, 120]^2$ (2 events: `GW190521` + `GW231028`) O1–O4b rate $= 0.0305$ [const] / $0.0182$ [PBH $z$] |
| Cross-gap sensitivity | Single point $\langle VT \rangle(60, 5) = 1.3$ | Full `zenodo.19500052` audit: only $9$ found injections in $[60,120]\times[1,5]$ ($0$ in $[60,120]\times[1,2]$ and $[80,120]\times[1,5]$); box-avg $0.166 \pm 0.075$ |
| Cross-gap two-gap exclusion | Claimed ruled out ($\langle N_{UL}\rangle \ge 6.6\text{--}29.2$) | **Withdrawn** (not excluded by O1–O4b cross-gap null detections; reframed as O5/3G target $R_{Ua}+R_{Ub} \ge 3.26$ [E2] / $4.73$ [cap]) |

---

## Reviewer Point 2: Mass-Filtered Disruption Breakdown for General Mass Functions

**Reviewer's critique:** The claim that mass-filtered disruption strengthens Theorem 1 for any mass function is false: for $\kappa = 0.1$, $f_{10} = 0.01, f_5 = f_{60} = 10^{-5}$ gives $R_{UL}/\sqrt{R_{LL} R_{UU}} \approx 0.085 \ll 3.69$ because $10\,M_\odot$ PBHs disrupt $(60, 5)$ binaries but not $(60, 60)$ ones; `verify.py` only tested masses inside the two gaps.

**Exact resolution:**
1. **Withdrawn claim & exact dichotomy proof:** We **withdraw** the false claim that mass-filtered disruption strengthens Theorem 1 for arbitrary mass functions. Instead, in Derivation Step 2.3 (Eq. (17)), we derive the exact five-regime indicator decomposition $\Delta_m$ and prove that mass-filtered disruption ($\bar{N}_{\rm eff}(M) = \frac{M}{f+\sigma_M}\int_{m \ge \kappa M} m^{-1}\mathrm{d}f$) strengthens Theorem 1 **only** when $\mathrm{supp}(\psi) \cap [\kappa(a+c), 2\kappa d) = \emptyset$ ($[6.2, 24)\,M_\odot$ for $\kappa = 0.1$), and **breaks** Theorem 1 whenever mass lies in $[\kappa(a+c), 2\kappa d)$.
2. **Exact counterexamples verified in `verify.py`:**
   - Reviewer's exact counterexample ($\kappa = 0.1$, $f_{10} = 0.01, f_5 = f_{60} = 10^{-5}$): $R_{UL}/\sqrt{R_{LL} R_{UU}} = \mathbf{0.084658}$ (using $S_1(\bar{N}_{\rm eff})$) and $\mathbf{0.051129}$ (using $S_{E,\max} e^{-\bar{N}_{\rm eff}}$), both far below $3.6895$.
   - Physically LVK-rate-compatible counterexample ($f_{10} = 2\times 10^{-3}, f_5 = 5\times 10^{-4}, f_{60} = 4\times 10^{-4}$, giving $R(10, 10) = 19.65 / 15.56\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$): ratio $= \mathbf{0.8341 / 0.6969} \ll 3.6895$.
3. **Upgraded full-spectrum Monte Carlo test in `verify.py`:** All 500 random multi-modal tests for standard $S_1 S_2$ (2-interval and 3-interval), late-time capture, and 50 tests for the exact Raidal et al. (2024) Bessel integral $S_E(M)$ now explicitly sample masses **outside and between the two gaps** ($[0.3, 1.1]$, $[5.5, 59]$, and $[125, 300]\,M_\odot$, plus the exact `[5, 10, 60]` counterexample masses where exact Bessel $g_E(65)/\sqrt{g_E(10)g_E(120)} = 1.1434 > 1$), confirming zero violations for standard $S_1 S_2$, late capture, and $S_E(M)$ across arbitrary full-spectrum mass functions.

---

## Reviewer Point 3: `GW241011` Joint Posterior Analysis and Withdrawal of Binary-Bondi Exclusion

**Reviewer's critique:** Combining edges of separate 1D marginal credible intervals does not give $>90\%$ joint confidence, and the secondary spin of `GW241011` is poorly constrained (`arXiv:2510.26931`); the probability of the allowed region must be computed from the joint posterior samples for each waveform model.

**Exact resolution (withdrawn exclusion + exact joint posterior audit across all 7 LVK datasets):**
1. **Withdrawn claim:** We **withdraw** the claim that `GW241011_233834` excludes binary-Bondi accreting PBHs at $>90\%$ joint confidence, remove all marginal-edge exclusion tests, and correct the erroneous `NRSur7dq4` entry (which was a GWTC-5.0 LaTeX macro fallback to `IMRPhenomXPHM-SpinTaylor`; `NRSur7dq4` was not run on `GW241011`).
2. **Exact joint posterior calculation on official LVK HDF5 samples:** We downloaded and evaluated the exact joint posterior samples $(q, \chi_1, \chi_2)$ from **both** `arXiv:2510.26931` (`doi:10.5281/zenodo.17343574`: `SEOBNRv5PHM`, `IMRPhenomXPHM-SpinTaylor`, `IMRPhenomXO4a`, `Mixed`) and `GWTC-5.0` (`doi:10.5281/zenodo.20276105`: `SEOBNRv5PHM`, `IMRPhenomXPHM-SpinTaylor`, `IMRPhenomXPNR`), computing the exact posterior probability $P_{\rm post}(\chi_2 \ge \chi_2^{\min}(q, \chi_1) \mid d)$, conditional uniform-$\chi_2$ prior volume $P_{\rm unif}$, fraction clipped above LVK's $\chi_2 \le 0.99$ sampling prior ceiling (`clip_c`), and data-only Bayes factor $\mathcal{B} = P_{\rm post}/P_{\rm unif}$:

| Release & Waveform | $P_{\rm post}$ (univ) | $P_{\rm unif}$ (univ) | $\mathcal{B}_{\rm univ}$ | $P_{\rm post}$ (comp) | $\mathcal{B}_{\rm comp}$ | $\chi_2^{\rm comp} \ge 0.99$ | $\mathcal{B}_{\rm univ}$ ($\chi_{\max}=0.90$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `2510.26931`: `SEOBNRv5PHM` | $1.83\%$ | $4.03\%$ | $0.453$ | $0.25\%$ | $0.301$ | $64.9\%$ | $0.505$ |
| `2510.26931`: `IMRPhenomXPHM-ST` | $5.88\%$ | $7.86\%$ | $0.748$ | $1.71\%$ | $0.716$ | $17.2\%$ | $0.722$ |
| `2510.26931`: `IMRPhenomXO4a` | $3.23\%$ | $6.17\%$ | $0.524$ | $0.68\%$ | $0.368$ | $35.5\%$ | $0.696$ |
| `2510.26931`: `Mixed` | $3.64\%$ | $6.03\%$ | $0.604$ | $0.88\%$ | $0.517$ | $39.1\%$ | $0.643$ |
| `GWTC-5.0`: `SEOBNRv5PHM` | $0.42\%$ | $3.52\%$ | $0.119$ | $0.03\%$ | $0.052$ | $69.8\%$ | $0.168$ |
| `GWTC-5.0`: `IMRPhenomXPHM-ST` | $3.50\%$ | $7.22\%$ | $0.485$ | $0.87\%$ | $0.429$ | $21.4\%$ | $0.460$ |
| `GWTC-5.0`: `IMRPhenomXPNR` | $6.37\%$ | $6.27\%$ | $1.017$ | $1.75\%$ | $0.909$ | $38.5\%$ | $1.203$ |

3. **Why no exclusion holds:** The small raw $P_{\rm post}$ is dominated by the tiny uniform-$\chi_2$ prior volume above $\chi_2^{\min} \sim 0.92\text{--}0.98$ and by LVK's $\chi_2 \le 0.99$ prior truncation ($17.2\%\text{--}69.8\%$ clipped in the compact limit). The data-only Bayes factor is only $0.453\text{--}0.748$ across `arXiv:2510.26931` ($0.604$ in `Mixed`) and reaches $1.017$ ($1.203$ at $\chi_{\max}=0.90$) in GWTC-5.0's `IMRPhenomXPNR`, confirming `arXiv:2510.26931`'s statement that $\chi_2$ is poorly constrained.
4. **Offline reproducibility in `verify.py`:** Compact compressed 3D empirical `(q, a1, a2)` joint histograms ($20 \times 18 \times 33$ bins, $\approx 22\,\mathrm{kB}$ total compressed) for all 7 datasets are embedded directly in `verify.py`, which independently evaluates Theorem 3's `chi2_univ` and `chi2_comp` bounds across the histogram bins and verifies agreement with the exact unbinned HDF5 probabilities to within $< 0.15\%$.

---

## Additional Corrections Caught During Self-Audit

- **Theorem 2 intermediate-mass dilution effect:** Extending the global SLSQP optimization to 23 mass bins over $[1.2, 1000]\,M_\odot$ revealed that while exact two-point collapse to $\{5, 60\}\,M_\odot$ holds for $R_{LL} \le 20$, at high $R_{LL}$ with CMB ($R_{LL} = 55$, or `GW230529` $R_{230529} \ge 10$) an intermediate-mass dilution component near $32\,M_\odot$ raises $f + \sigma_M$ in the denominator of $\bar{N}_{UU}$ faster than $I_{-1}$, lifting canonical $R_{UU}^{\max}(55)$ from $1.143\times 10^{-4}$ to $1.477\times 10^{-4}\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$ ($+29\%$) and observed-event $R_{UU}^{\max}(14.9)$ from $1.433\times 10^{-4}$ to $2.434\times 10^{-4}\,\mathrm{Gpc}^{-3}\,\mathrm{yr}^{-1}$. Both two-point and 23-bin global optima are now reported transparently.
- **Citation & equation-number cleanup:** Fixed the `arXiv:2112.10660` vs `arXiv:2105.03349` mismatch flagged automatically on `#11901`; separated `GW190521` discovery (`arXiv:2009.01075`) and properties (`arXiv:2009.01190`); corrected the title of `arXiv:2610.32935` (Hussain et al. 2026) and `arXiv:2605.27225` (GWTC-5.0); replaced LaTeX line numbers mistakenly cited as equation numbers (`Carr et al. (2026) Eq. (466)` $\to$ `Sec. V`, and `Raidal et al. (2024)` line numbers in `verify.py`); and ensured every entry in `Sources` was directly opened and verified.
