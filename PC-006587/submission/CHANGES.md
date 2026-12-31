# Revision Summary for PC-006587 (Issue #15006)

This document summarizes every change made in response to the two reviewer requests on Physics Commons issue `#15006`, plus a primary-source citation and coupling-convention audit fix discovered in Pillar (B) during revision. Pillar (A) ($\mathcal{O}(\alpha_s^2 C_F T_F)$ perturbative QCD $g^* \to s\bar{s}$) was unaffected and remains unchanged (all assertions re-verified). Pillar (C), the Pillar (B) $a_0(980)$ Flatté inputs, the `Result`, `Claim`, `Which open part`, `Verification`, `Sources`, and `Comparison with known results` sections, and `verify.py` were updated and verified cleanly (`python3 -W error verify.py`, exit 0 in `37.45 s`).

---

## Reviewer Request 1: Withdraw or replace the kaon-veto inversion (and dependent 9.30%, $\gamma_s$ preference, and $|V_{ub}|$ shift claims)

> *Reviewer comment:* "Please withdraw or replace the kaon-veto inversion (SOLUTION.md, end of Pillar C). It reads Belle II's fit-level gamma_s systematics as pure kaon-veto losses and gets a larger PYTHIA KK fraction in Fit 2 (8.8-9.9%, M_X < 1.7 GeV) than in Fit 1 (7.2-8.1%), although Fit 2 is Fit 1 with the M_X > 1.7 GeV region removed, where the KK fraction should be highest; the bin-migration caveat does not show that the inferred value is PYTHIA's fraction. A direct PYTHIA computation of the fraction in each fit region would settle it, and the 9.30% comparison, the gamma_s preference and the |V_ub| shift depend on it."

### Actions Taken
1. **Complete withdrawal of the kaon-veto inversion and all downstream claims:**
   - Removed the inversion of Belle II Table VII $\gamma_s$ systematics ($1.7\%$ Fit 1, $2.1\%$ Fits 2/3) into $f_{K\bar{K}}^{\mathrm{PYTHIA}}(\text{Fit 1}) \in [7.2\%, 8.1\%]$ and $f_{K\bar{K}}^{\mathrm{PYTHIA}}(\text{Fit 2}) \in [8.8\%, 9.9\%]$ (and its $9.30\%$ midpoint and $[13.8\%, 15.6\%]$ open-window inversion).
   - Removed the claim that data favors the lower half of Belle II's $\gamma_s = 0.30 \pm 0.09$ band (Monash $\gamma_s \approx 0.217$).
   - Removed the inferred Fit 2 shifts $\delta(\Delta\mathcal{B})/\Delta\mathcal{B} = -3.20\%$ and $\delta|V_{ub}|/|V_{ub}| = -1.62\%$.
2. **Replacement with a direct PYTHIA 8.319 + EvtGen DFN + Hybrid computation (`run_pythia8_kk.py`, `pythia8_kk_results.json`, and Pillar (C.2) in `verify.py`):**
   - Implemented the exact EvtGen `EvtVub` DFN 3D generator ($N = 10^6$, $m_b^{\mathrm{KN}} = 4.66\,\mathrm{GeV}$, $a^{\mathrm{KN}} = 1.30$, $\alpha_s = 0.22$, $M_X \ge 2 m_\pi$), verified against Horak–Kowalewski–Martinov (`2603.25785` Tables 2–3: $\langle M_X^2 \rangle = 2.816$ vs $2.83$, $\langle q^2 \rangle = 6.661$ vs $6.66$, $\langle E_\ell^B \rangle = 1.618$ vs $1.62$) and Belle II (`2512.08056` Table II acceptances: $86.7\%/56.6\%/31.3\%$ vs $87\%/57\%/31\%$).
   - Constructed both Belle II's exact 3D bin-by-bin hybrid (`2512.08056` Eq. 3 & Table I) and Horak–Kowalewski–Martinov's 2D $(P_+, P_-)$ Optimal-Transport (EMD) hybrid (`2603.25785` Sec. 5).
   - Ran direct PYTHIA 8.319 (`meMode = 42`, matching `belle2/basf2` `DECAY_BELLE2.DEC` `Xu0 -> u anti-u` and `Xu+ -> u anti-d`) for $7.36 \times 10^6$ strings across 46 $M_X$ points and $\gamma_s \in \{0.21, 0.217, 0.30, 0.39\}$, embedding the resulting lookup table in `verify.py` (which uses Python 3 stdlib + `numpy` + `scipy` only).
3. **Old vs. New Numbers (at Belle II nominal $\gamma_s = 0.30$, isospin-averaged):**

| Quantity | Previous submission (withdrawn inversion) | Revised submission (direct PYTHIA 8.319, Belle II Bin-by-Bin Hybrid) | Direct PYTHIA 8.319 (2D OT Hybrid / Raw DFN) |
| :--- | :---: | :---: | :---: |
| Full PS $f_{K\bar{K}}$ ($\mathcal{B}$) | $\sim 11.3\%$ ($2.08 \times 10^{-4}$, Monash scaling) | **$12.25\%$** ($2.27 \times 10^{-4}$) | $12.83\%$ ($2.36 \times 10^{-4}$) / $13.48\%$ ($2.48 \times 10^{-4}$) |
| Fit 1 ($E_\ell^B > 1.0\,\mathrm{GeV}$) | $7.2\text{--}8.1\%$ (inverted, **withdrawn**) | **$11.37\%$** ($[8.38\%, 14.06\%]$ for $\gamma_s = 0.30 \pm 0.09$) | $12.00\%$ / $12.67\%$ |
| Fit 2 ($+M_X < 1.7\,\mathrm{GeV}$) | $8.8\text{--}9.9\%$ ($9.30\%$ mid, **withdrawn**) | **$6.28\%$** ($[4.59\%, 7.91\%]$ for $\gamma_s = 0.30 \pm 0.09$) | $7.19\%$ / $8.22\%$ |
| Fit 3 ($+q^2 > 8\,\mathrm{GeV}^2$) | $8.8\text{--}9.9\%$ (**withdrawn**) | **$4.69\%$** ($[3.42\%, 5.91\%]$ for $\gamma_s = 0.30 \pm 0.09$) | $5.78\%$ / $6.64\%$ |
| High-mass tail ($M_X > 1.7\,\mathrm{GeV}$) | Not computed | **$21.02\%$** ($[15.59\%, 25.74\%]$) | $21.02\%$ / $21.02\%$ |
| Max pure kaon-veto syst ($\eta_V = 100\%$) | Assumed $= 1.7\% / 2.1\% / 2.1\%$ | **$3.09\%$ (Fit 1), $1.73\%$ (Fit 2), $1.28\%$ (Fit 3)** | $3.30\% / 2.01\% / 1.61\%$ (OT) |
| Claimed $\gamma_s$ preference / Fit 2 $|V_{ub}|$ shift | Preferred lower $\gamma_s$; $\delta|V_{ub}| = -1.62\%$ | **Withdrawn** (Fit 2 $6.28\%$ lies inside our $(I, J^{PC})$ $1\sigma$ interval $[3.50\%, 6.75\%]$) | — |

   - As predicted by the reviewer, the direct PYTHIA 8 computation confirms strict monotonicity ($\text{Full} > \text{Fit 1} > \text{Fit 2} > \text{Fit 3}$) and proves quantitatively that pure kaon-veto acceptance loss in Belle II's bin-by-bin hybrid cannot exceed $1.73\%$ in Fit 2 or $1.28\%$ in Fit 3 (strictly below Belle II's $2.1\%$ Table VII systematic). A toy ROE kinematic check confirms that Belle II's pion-mass hypothesis and unreconstructed $K_L^0$ shift $M_X$ downward by $0.51\text{--}0.65\,\mathrm{GeV}$ for $M_X^{\mathrm{gen}} \in [1.7, 2.5]\,\mathrm{GeV}$, migrating $68\text{--}70\%$ of unvetoed kaon events ($100\%$ of $K_L^0 K_L^0$) below $1.7\,\mathrm{GeV}$.

---

## Reviewer Request 2: Justify, with an uncertainty, applying the $\tau$-derived $I=1$ $K\bar{K}$ fraction to inclusive $B \to X_u \ell \nu$ (including $I=0$ in $B^+$ and non-$\tau$ $J^P$ states), or present $5.47\%$ strictly as an illustration and draw no $\gamma_s$ conclusion

> *Reviewer comment:* "Please justify, with an uncertainty, applying the tau-derived I=1 K Kbar fraction to the whole inclusive B -> X_u l nu spectrum (the 5.46e-5 product in Pillar C), which includes the I=0 half of B+ decays and spin-parity states absent in tau decays. Otherwise present the 5.47% as an illustration under that assumption and draw no conclusion about Belle II's gamma_s from it."

### Actions Taken
1. **Explicit labeling of the raw $\tau$ convolution:** The $5.46 \times 10^{-5}$ ($4.37\%$ of $M_X < 1.732\,\mathrm{GeV}$; $6.86\%$ of $[1.0, 1.732]\,\mathrm{GeV}$) product is now explicitly presented as an **illustrative $I=1$ $(V+A)$ baseline** under the assumption that all $(I, J^{PC})$ channels share the pointlike $\tau$ $I=1$ $(V+A)$ spectral fraction.
2. **Removal of denominator double-counting and full $(I, J^{PC})$ partition with justified uncertainties (Pillar C.1):**
   - Replaced the previous uncertaintiless $5.47\%$ sum (which added $+1.38 \times 10^{-5}$ of two-body $0^+/2^+$ modes on top of $100\%$ of the open-window rate, double-counting their share of the denominator) with the exact non-double-counted partition of the open window $[1.0, 1.732]\,\mathrm{GeV}$:
     $$f_{K\bar{K}}^{\mathrm{open}} = w_{I=1}\big[(1 - \xi_{\mathrm{non}\text{-}\tau}) f_{K\bar{K}}^{(I=1, V+A)} + \xi_{\mathrm{non}\text{-}\tau} f_{K\bar{K}}^{(I=1, \mathrm{non}\text{-}\tau)}\big] + w_{I=0} f_{K\bar{K}}^{(I=0)},$$
     with exact isospin weights $w_{I=1} = 74.0\%$ ($100\%$ of $B^0$ + $50\%$ of $B^+$) and $w_{I=0} = 26.0\%$ ($50\%$ of $B^+$ only).
   - Quantified each sector from PDG 2024 light-meson branching fractions (`rpp2024-tab-mesons-light`), Pillar (B), K.-C. Yang LCSR (`0807.1171` Table VII, with corrected $1/2$ isospin normalization for $a_1^0, b_1^0$), BaBar $e^+e^- \to K\bar{K}\pi$ (`0710.4451`), and explicit ALEPH $V/A$ and sub-bin $B$-kernel checks (`Check C.4`):
     - $f_{K\bar{K}}^{(I=1, V+A)} = 6.86\%$, range $[5.0\%, 9.5\%]$ (including $\tau$ stat/norm, 4-body $M_{\mathrm{eff}}$ + 95% CL upper limit, and $\pm 25\%$ relative $\tau \to B$ transfer uncertainty for $q^2$-dependence, spectator effects, and $V/A$ weighting);
     - $\xi_{\mathrm{non}\text{-}\tau} = 0.40 \pm 0.15$ ($[0.25, 0.55]$, anchored to $a_0(980) + a_2(1320) + b_1(1235)$ giving $\approx 43\%$ of the $B^0$ open window) and $f_{K\bar{K}}^{(I=1, \mathrm{non}\text{-}\tau)} = 7.9\%$, range $[4.0\%, 12.5\%]$ (anchored to PDG 2024 $a_0(980), a_2(1320), b_1(1235), a_0(1450), \pi(1300), \pi_2(1670), \rho_3(1690), a_2(1700)$);
     - $f_{K\bar{K}}^{(I=0)} = 7.5\%$, range $[3.0\%, 18.0\%]$ (anchored to known ground-state $n\bar{n}$ $I=0$ resonances $f_0 + f_2 + f_1(1285) + h_1(1170) + \phi$ giving $5.10\%$, up to $18.0\%$ allowing $+1\sigma$ non-ideal mixing of $s\bar{s}$-dominated $f_1(1420) + h_1(1415)$ in `0807.1171`).
3. **Old vs. New Numbers ($M_X < 1.732\,\mathrm{GeV}$, $E_\ell^B > 1.0\,\mathrm{GeV}$):**

| Quantity | Previous submission | Revised submission |
| :--- | :---: | :---: |
| Illustrative $\tau$ $I=1$ $(V+A)$ convolution | $5.46 \times 10^{-5}$ ($4.37\%$) | $5.46 \times 10^{-5}$ ($4.37\%$, explicitly labeled illustrative) |
| Combined $M_X < 1.732\,\mathrm{GeV}$ inclusive estimate (isospin avg) | $5.47\%$ (no $I=0$/non-$\tau$ uncertainty; denominator double-counted) | **$4.67^{+2.08}_{-1.17}\%$** (conservative envelope **$[2.59\%, 8.23\%]$**; $\Delta\mathcal{B} = (5.83^{+2.60}_{-1.47}) \times 10^{-5}$, env. $[3.24, 10.28] \times 10^{-5}$) |
| Pure-$I=1$ $B^0 \to X_u^- \ell^+ \nu$ alone ($M_X < 1.732\,\mathrm{GeV}$) | Not separated | **$4.63^{+1.55}_{-1.23}\%$** (conservative envelope **$[2.83\%, 7.10\%]$**) |
| Conclusion on Belle II $\gamma_s = 0.30 \pm 0.09$ | Claimed preference for lower $\gamma_s \approx 0.22$ | **No conclusion preferring a lower $\gamma_s$** (direct PYTHIA 8 Fit 2 $= 6.28\%$ lies inside $1\sigma$ interval $[3.50\%, 6.75\%]$) |

---

## Additional Primary-Source Audit Fix in Pillar (B) ($a_0(980)$ Flatté Inputs)

During our full arXiv-ID and primary-source audit of the previous submission, we caught and fixed two inherited errors in Pillar (B) Channel 2 ($a_0(980) \to K\bar{K}$):
1. **Incorrect BESIII arXiv ID:** The previous submission cited `BESIII (1611.01317)` (which is BESIII's $e^+e^- \to \pi^+\pi^- J/\psi$ cross section, not $a_0(980)$) with couplings `(0.990, 2.80, 3.10)`. We replaced it with the actual BESIII $\chi_{c1} \to \eta\pi^+\pi^-$ $a_0(980)$ measurement, `arXiv:1610.02479` (Phys. Rev. D **95**, 032002 (2017), Table IV $R_{31} \equiv 0$: $m_0 = 0.990\,\mathrm{GeV}$, $g_{\eta\pi}^2 = 0.341\,\mathrm{GeV}^2$, $g_{K\bar{K}}^2/g_{\eta\pi}^2 = 0.892$, converted via $g = \sqrt{16\pi}\,g_{\mathrm{BESIII}}$).
2. **Missing $\sqrt{2}$ isospin factor in KLOE `0904.2539`:** KLOE `0904.2539` Table 3 & Eq. (10) report $g_{a_0 K^+K^-}$ (`2.15 GeV` KL, `2.01 GeV` NS) with $\Gamma_{K\bar{K}} = \Gamma_{K^+K^-} + \Gamma_{K^0\bar{K}^0}$, so total $g_{a_0 K\bar{K}} = \sqrt{2}\,g_{a_0 K^+K^-}$. Restoring this factor and using exact Crystal Barrel entries (`Abele98`, `Bugg94`) from Baru et al. (`nucl-th/0410099` Table 1 & Eq. 1) brings all five experimental Flatté fits into tight agreement ($R_B^{a_0} \in [0.2414, 0.3174]$, midpoint $0.2794 \pm 0.0380$, vs previous $[0.1203, 0.2826]$):
   - $\mathcal{B}(B^0 \to a_0^-(\to K^- K^0)\ell^+\nu)$: $(1.21 \pm 0.51) \times 10^{-5} \to \mathbf{(1.68 \pm 0.30) \times 10^{-5}}$ ($B^+$: $(6.53 \pm 2.74) \times 10^{-6} \to \mathbf{(9.05 \pm 1.62) \times 10^{-6}}$).
   - Total two-body $B \to K\bar{K}\ell\nu$ ($M_{K\bar{K}} < 1.7\,\mathrm{GeV}$): isospin average $(1.79 \pm 0.44) \times 10^{-5} \to \mathbf{(2.15 \pm 0.31) \times 10^{-5}}$ ($B^+ = (1.83 \pm 0.26)\times 10^{-5}$, $B^0 = (2.47 \pm 0.38)\times 10^{-5}$, $B^0/B^+ = 1.35$; $1.17\%$ of inclusive $B \to X_u \ell \nu$).
   - Also added single-threaded BLAS/OpenMP environment guards and `method='highs-ipm'` in `verify.py` to prevent HiGHS/OpenBLAS thread oversubscription on many-core hosts (`verify.py` runs deterministically in `37.45 s` with 1 thread and `-W error`).
