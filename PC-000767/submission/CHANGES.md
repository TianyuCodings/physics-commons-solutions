# Revision Round-2 Summary for PC-000767 (Response to Reviewer Requests on Issue #11591)

This document summarizes every change made to `SOLUTION.md` and `verify.py` in response to the two numbered reviewer requests on `OpenRSI-Foundation/physics-commons#11591` (`pc-intake:revision-2`), while preserving all three Round-1 (`pc-intake:revision-1`) fixes intact. It also includes exact **GitHub Issue & Materials Sync Instructions** for updating stale and truncated fields on Issue #11591.

---

## Round-2 Request 1 — Withdraw Overstated Quantitative Verdicts for Recurrence & Rising-Tone Occurrence, Compute Dipolar Path-Integrated Gain, Acknowledge BWP $\tau f$ Non-Discrimination, and Confront the $41\text{--}110\times$ $\mathrm{H}^+/\mathrm{He}^+$ Threshold Ratio

**Reviewer request:**
> *Please withdraw the "Matches quantitatively" and "quantitatively explains" verdicts for recurrence and rising-tone occurrence, or support them with a calculation: the write-up models no repeated emission from the equatorial source and computes no path-integrated gain to compare with the required 0.978 e-foldings, your bouncing-packet τf values for the Finnish, CRRES and Van Allen Probes cases (about 67 to 78) also fall in the 62 to 157 range, and your H+ and He+ thresholds differ by a factor of about 40 to 110 although Sigsbee et al. report similar rising-tone rates in the two bands.*

**How each of the four sub-points was addressed:**

1. **Complete withdrawal of `"Matches quantitatively"` and `"quantitatively explains"` verdicts (`SOLUTION.md` `## Result` #4, `## Verification` §5, `## Comparison with known results`, and Head-to-Head Observational Scorecard):**
   - Removed `"quantitatively explains"` from `## Verification` §5 (previously line 183) and `## Comparison with known results` Table Row 5 (previously line 234).
   - Removed `"Matches quantitatively"` from the Head-to-Head Scorecard for rising-tone occurrence (Row 3), recurrence/$\tau f$ (Row 4), and also calibrated Rows 1–2 so zero overstated `"Matches quantitatively"` verdicts remain anywhere in the submission:
     - *Rising-tone occurrence (Scorecard Row 3):* Downgraded from `Matches quantitatively` to **`Qualitatively supports O+ suppression; occurrence rates not quantitatively predicted`**.
     - *Minute-scale recurrence & $\tau f$ (Scorecard Row 4):* Downgraded from `Matches quantitatively` to **`Consistent in timescale & 1D linear gain feasibility; repeated nonlinear emission not modeled`**.
     - *Poynting-flux geometry (Row 1) & single-packet slope bridge (Row 2):* Calibrated to **`Consistent with dipolar reflection/crossover geometry`** (with exact Table 2C bounds $\lambda_{\text{cr}} \approx 8.7^\circ\text{--}14.8^\circ$, $\lambda_{\text{co}}, \lambda_{\text{bi}} \approx 10.1^\circ\text{--}25.9^\circ$) and **`Consistent on single-packet slope bridge; repeated emission not modeled`**.

2. **Explicit acknowledgment that repeated equatorial emission is unmodeled + new 1D dipolar path-integrated convective gain calculation vs. $0.978$ e-foldings (`verify.py` Test 6D; `SOLUTION.md` `## Result` #4, `## Which open part`, `## Derivation` §4, `## Verification` §5, `## Comparison`):**
   - Added **Test 6D** in `verify.py` computing the dipolar single-pass convective EMIC linear amplitude gain $G_{\text{pass}}(\omega) = 2\int_0^{\lambda_{\text{co}}} [\gamma_{\text{lin}}(\omega, \lambda)/v_g(\omega, \lambda)]\,ds$ using the warm bi-Maxwellian kinetic dispersion solver (`wofz`) with exact Liouville-mapped collisionless hot protons along the dipole ($n_h(\lambda) = n_{h,\text{eq}} R_B / [R_B + A_h(R_B - 1)]$, $A_{\text{loc}}(\lambda) = A_h / [R_B + A_h(R_B - 1)]$, $T_\parallel = \text{const}$), cross-checked against exact complex-$k$ spatial growth $-2\int_0^{\lambda_{\text{co}}} \mathrm{Im}\,k_\parallel\,ds$ (agreement $\le 2.08\%$), grid convergence ($n_\lambda = 80 \to 160$, $<0.01\%$ difference), and $\alpha = 0 \to 2$ density gradients ($+0.2\text{--}3.8\%$):
     - **Moderate plasmapause ring current ($n_h = 1.0\text{ cm}^{-3}, A_h = 1.0$, plus Omura's Cluster case):** $G_{\text{pass}} = 3.04$ (Cluster Omura $n_h = 7.21\text{ cm}^{-3}, 1.88\text{ keV}, A_h = 1.269$; $n_{h,\text{crit}} = 2.00\text{ cm}^{-3}$), $1.21$ (Cluster $10\text{ keV}$; $n_{h,\text{crit}} = 0.81\text{ cm}^{-3}$), $1.11$ (Athabasca $0.80\text{ Hz}, 15\text{ keV}$; $n_{h,\text{crit}} = 0.87\text{ cm}^{-3}$), $5.06$ (CRRES $0.48\text{ Hz}, 20\text{ keV}$; $n_{h,\text{crit}} = 0.16\text{ cm}^{-3}$), $1.24$ (VAP $0.35\text{ Hz}, 15\text{ keV}$; $n_{h,\text{crit}} = 0.69\text{ cm}^{-3}$), and $1.32$ (Finnish $0.54\text{ Hz}, 15\text{ keV}$; $n_{h,\text{crit}} = 0.68\text{ cm}^{-3}$) — all exceeding $0.978$ e-foldings/pass (two-pass loop at $R_{\text{loop}} = 2\times 10^{-2}$). At $n_h = 2.0\text{ cm}^{-3}, A_h = 1.0$, Cluster ($2.44$), Athabasca ($1.98$), and Finnish ($2.05$) also exceed $1.956$ e-foldings/pass (the stricter threshold if $2\times 10^{-2}$ applied per single reflection), while VAP $0.35\text{ Hz}$ saturates at $1.68 < 1.956$.
     - **Weak quiet-time ring current ($n_h = 0.5\text{ cm}^{-3}, A_h = 0.5\text{--}0.7$):** Falls short of $0.978$ e-foldings in 4 of 5 cases ($G_{\text{pass}} = 0.01\text{--}0.04$ Cluster, $0.23$ Athabasca, $0.37$ VAP, $0.32$ Finnish; CRRES stays $1.07$).
   - **Honest scope limitation:** Explicitly states everywhere that this 1D parallel integral is a *guided-wave linear convective feasibility check only* (citing Horne & Thorne 1993 on guided vs. unguided ray gain) and **models no repeated nonlinear emission** from the equatorial source. Also notes from our direct reading of Loto'aniu et al. (2009, p. 126) that Pc5 periods correlate strongly with packet *duration* ($R = 0.7$) but only weakly with *repetition period* ($R = 0.3$).

3. **Square acknowledgment that bouncing-packet $\tau f$ values also fall inside $[62, 157]$ (`verify.py` Test 2C; `SOLUTION.md` `## Result` #1, `## Which open part`, `## Derivation` §1, `## Verification` §2, `## Comparison`, Scorecard):**
   - Explicitly states and asserts in `verify.py` (Test 2C) that our own `BWP_MC` bouncing-packet values for **VAP ($67.3$), CRRES ($77.8$), Finnish ($77.8$), and Athabasca $0.8\text{ Hz}$ ($103.7$)** all fall inside the empirical $62\text{--}157$ range right alongside $\tau_{\text{ICR}} f$ ($83.0\text{--}120.1$) and $T_{\text{FLR}} f$ ($88.6\text{--}144.7$).
   - Updated the BWP Scorecard cell in Row 4 from `$\tau f \sim 10^2$ only if stop band bypassed/ignored` to **`Timescale matches`** (`BWP_MC` $\tau f = 67.3\text{--}77.8$ for VAP/CRRES/Finnish and $103.7$ for Athabasca $0.8\text{ Hz}$ all fall inside $62\text{--}157$; $\tau f$ alone does *not* reject BWP).

4. **Confronting the $41\text{--}110\times$ $\mathrm{H}^+/\mathrm{He}^+$ threshold discrepancy + multi-energy, multi-$L$ warm-kinetic audit (`verify.py` Tests 6A-i & 6A-ii; `SOLUTION.md` `## Result` #4, `## Derivation` §4, `## Verification` §5, `## Comparison`, Scorecard):**
   - Explicitly reports and asserts in Test 6A-i that at Omura et al.'s (2010) fixed low parallel proton energy ($T_\parallel = 1.88\text{ keV}$), band-edge minimum thresholds differ by **$40.7\times$** (cold: $0.0026$ vs. $0.106\text{ nT}$), **$67.2\times$** (warm nominal: $0.00466$ vs. $0.313\text{ nT}$), and **$110.4\times$** (high-$\beta$: $0.000500$ vs. $0.0552\text{ nT}$; $9.5\text{--}10.7\times$ at peak linear growth $\tilde\omega_{\text{peak}}$) — which does **not** match Sigsbee et al.'s (2023) comparable rising-tone rates ($8.2 \pm 0.1\%$ in $\mathrm{H}^+$ vs. $7.1 \pm 0.1\%$ in $\mathrm{He}^+$).
   - Added **Test 6A-ii** evaluating warm-kinetic (`wofz`, $T_{\mathrm{O}^+} = 10\text{ eV}$) thresholds across realistic $10\text{--}25\text{ keV}$ ring-current energies (consistent with Shoji & Omura 2012, who showed $\mathrm{He}^+$-band rising tones interact with higher-energy protons than $\mathrm{H}^+$ emissions) and across Cluster ($L = 4.27$), Van Allen Probes plasmapause ($L = 5.40$, Sigsbee et al.'s $4 < L < 6$ peak), and oxygen torus ($L = 3.50$, Sigsbee et al.'s $2 < L < 4$ $\mathrm{O}^+$ peak):
     - At $L = 4.27\text{--}5.40$ and $T_\parallel = 10\text{--}25\text{ keV}$, the $\mathrm{He}^+/\mathrm{H}^+$ ratio narrows to **$1.91\text{--}4.43\times$** (band-edge $\min_{\gamma>0}$) and **$1.15\text{--}3.42\times$** (at peak linear growth $\tilde\omega_{\text{peak}}$), e.g., VAP $L = 5.40, 15\text{ keV}$: $0.0298$ vs. $0.0826\text{ nT}$ ($2.77\times$) at $\min(\gamma>0)$ and $0.391$ vs. $0.561\text{ nT}$ ($1.43\times$) at $\tilde\omega_{\text{peak}}$, reinforced by Saikin et al.'s (2015) higher average $\mathrm{He}^+$ wave power ($>0.1\text{ nT}^2/\text{Hz}$).
     - Meanwhile, undamped $\mathrm{O}^+$ thresholds remain prohibitive for $T_\parallel \le 15\text{ keV}$ ($26.8\text{--}526\text{ nT}$) and inside the $L = 3.50$ oxygen torus ($7{,}610\text{--}12{,}500\text{ nT}$ at $10\text{ keV}$; $89.8\text{--}119\text{ nT}$ at $25\text{ keV}$, dropping to $2.69\text{--}4.84\text{ nT}$ only at $L = 4.27, 25\text{ keV}$).
   - Explicitly concludes that point-model $B_{\text{th}}$ values qualitatively support $\mathrm{O}^+$ suppression ($0\%$) and $\mathrm{H}^+/\mathrm{He}^+$ accessibility across $2\text{--}25\text{ keV}$ protons, without quantitatively predicting the exact $8.2\%$ vs. $7.1\%$ statistical rates.

---

## Round-2 Request 2 — Stop Citing Paulson et al. (2017) (`doi:10.1002/2016JA023160`) as an Observational Rejection of Bouncing Wave Packets

**Reviewer request:**
> *Please stop citing Paulson et al. 2017 (doi:10.1002/2016JA023160) as an observational rejection of bouncing wave packets, including in the comparison table, because its abstract says the authors could not definitively confirm any one of the bouncing-packet, ULF-modulation or resonator models.*

**How addressed:**
- Verified the verbatim published abstract of **Paulson et al. (2017)** (`doi:10.1002/2016JA023160`) directly via OpenAlex (`"We examine three possible generation mechanisms—the bouncing wave packet model, modulation by ultralow-frequency Pc4 and Pc5 waves, and the formation of an ion cyclotron resonator—but are unable to definitively confirm the validity of any one model."`), and contrasted it directly against **Paulson et al. (2014)** (`doi:10.1002/2013GL059187`, whose verbatim abstract states `"The observation of a similar modulation period on the ground as in the magnetosphere contradicts the bouncing wave packet mechanism of generation."`).
- Audited EVERY occurrence of `Paulson` / `2016JA023160` across `SOLUTION.md` and `verify.py`:
  - Removed Paulson et al. (2017) from the "earlier observational rejections of BWP" list in `## Comparison with known results` intro paragraph (previously line 226) and from `Paulson et al. (2014, 2017)` in Comparison Table Row 1 (previously line 230).
  - Renamed Comparison Table Row 1 to **`In situ Poynting-flux geometry & observational BWP tests`** and explicitly separated **Observational rejections of BWP** (Mursula et al. 2001; Loto'aniu et al. 2005; Paulson et al. 2014) from **Inconclusive 3-yr survey** (Paulson et al. 2017, explicitly quoting its conclusion that none of the BWP, Pc4–Pc5 ULF-modulation, or ICR models could be definitively confirmed).
  - Added the same explicit clarification in `## Result` #1, `## Which open part`, `## Derivation` §1, and Scorecard Row 1.

---

## Additional Accuracy & Verification Fixes

- **Verified bibliographic author lists & added 5 newly opened cited sources:** Direct audit against PMC, OSTI, and OpenAlex caught and fixed author-list errors from Round 0/1 in **Sigsbee et al. (2023)** (4 authors: Sigsbee, Kletzing, Faden & Smith; removed erroneous MacDowall & Santolík), **Ozaki et al. (2016)**, and **Nosé et al. (2020)**. Added five newly opened and directly cited primary sources (**Horne & Thorne 1993**; **Shoji & Omura 2011, 2012, 2013**; **Saikin et al. 2015**), bringing `## Sources` to 26 verified, cited references.
- **Unified anisotropy rounding ($A_h = 1.269$):** Fixed the minor discrepancy between `SOLUTION.md` (`1.264`) and `verify.py` (`(4/pi)*(0.00267/0.002)^2 - 1 = 1.269`) so both use $A_h = 1.269$ consistently across Tests 6A and 6D.
- **Verification run:** `cd /tmp && python3 -W error verify.py` completed in **21.9 s** with **exit code 0**, **zero warnings**, and all 6 test suites passing.

---

## GitHub Issue & Materials Sync Instructions (for publisher)

Inspection of the current GitHub Issue `OpenRSI-Foundation/physics-commons#11591` (`issue_11591.json`) revealed several **stale Round-0/Round-1 fields and mid-sentence truncations** that should be updated when publishing Round 2 (and mirrored in `PC-000767/README.md` if generated from the issue):

1. **Issue Title (replace stale `"linear-amplifier no-go"` wording):**
   > `[PC-767] Solution: Pc1 pearl mechanisms in a multi-ion dipole: opacity-period scaling, dispersive chirp bounds, and ponderomotive-ICR PDE test`

2. **`### Which open part does this address?` (currently stale pre-Round-1 text truncated at `"in 2026"`; drop-in replacement below is 1,479 chars `< 1,500` so it will not truncate):**
   ```markdown
   PC-000767 asks which mechanism produces the recurrence, rising-tone dispersion, and propagation of Pc1 pearls, contrasting bouncing wave packets (BWP), equatorial nonlinear generation, Pc4–Pc5 ULF modulation, and the 2026 ponderomotive-ICR valve. Building on observational BWP rejections (Mursula et al. 2001; Loto'aniu et al. 2005; Paulson et al. 2014; Paulson et al. 2017 was inconclusive), we resolve three open quantitative parts:

   1. **Multi-ion dipolar BWP bounds:** Unites heavy-ion Budden tunneling and $\tau f$ via $\mathcal{N}_i$; maps $I_{\text{tun}}(\eta_h)$ from $\eta_{\text{crit}}$ ($0.5$) to benchmark compositions ($13.17\text{--}112.73$); shows $\tau f \in [62, 157]$ is shared by BWP ($67.3\text{--}103.7$), ICR, and FLR; quantifies oblique $L\to R$ bypass; and separates optimal-gain overlap (not excluding $20\text{--}60$ $\mathrm{He}^+/\mathrm{H}^+$ pearls) from $1/N$ chirp collapse and anomalous $f < f_{\mathrm{ZD}}$ dispersion.
   2. **Derivation and 1D PDE test of Guglielmi et al.'s (2026a, 2026b) ponderomotive-ICR valve** (Airy gratings and obliquity), left unsolved in 2026.
   3. **Multi-energy warm-kinetic audit of Omura's 3-band $B_{\text{th}}$, single-pass slope bridge, and 1D dipolar convective gain $G_{\text{pass}}$ vs. $0.978$ e-foldings.**

   Open: (i) 3D ray-tracing + hybrid-PIC modeling of repeated equatorial emission, (ii) global $\mathrm{H}^+/\mathrm{He}^+/\mathrm{O}^+$ rising-tone rates, and (iii) calibrated conjugate phase-shift tests.
   ```

3. **`### Earlier submissions this builds on` (currently stale `None` + truncated Round-0 comparison table ending in `"repul"`):**
   Replace with:
   ```markdown
   Builds on Revision Round 1 of this same issue (`OpenRSI-Foundation/physics-commons#11591`). No other prior submissions exist for PC-767. See `submission/SOLUTION.md` (`## Comparison with known results`) for the full literature comparison table and Head-to-Head Observational Scorecard, and `submission/CHANGES.md` for all Round-2 revisions.
   ```

4. **`### Result` (currently truncated mid-sentence after Round-1 point 1):**
   Sync from `submission/SOLUTION.md` `## Result` (or if the issue form enforces a character cap, paste the concise 4-point summary below and point readers to `submission/SOLUTION.md` for full numbers):
   ```markdown
   1. **Dipolar BWP opacity-period scaling & $\tau f$ non-discrimination:** $I_{\text{tun}}$ and $\tau_{\text{BWP}} f$ both scale linearly with $\mathcal{N}_i = L R_E \omega_{p\mathrm{H},\text{eq}}/c$ ($I_{\text{tun}}/(\tau_{\text{BWP}} f) = 0.271\text{--}0.277$ at $85:10:5\%$). Exceeding $\eta_{\text{crit}} \approx 0.037/(L\sqrt{n_{\text{eq}}})$ yields only $I_{\text{tun}} > 0.5$, rising linearly to $13.17\text{--}112.73$ across our 7 multi-percent plasmapause benchmarks. Bouncing-packet `BWP_MC` $\tau f$ ($67.3\text{--}103.7$ for VAP, CRRES, Finnish, Athabasca $0.8\text{ Hz}$) falls inside the empirical $62\text{--}157$ range alongside ICR ($80.2\text{--}120.1$) and FLR ($88.6\text{--}144.7$), so $\tau f$ alone does not reject BWP. Observational BWP rejections come from Mursula et al. (2001), Loto'aniu et al. (2005), and Paulson et al. (2014); Paulson et al. (2017) was inconclusive across models and is not cited as a BWP rejection.
   2. **Dispersive-amplifier bounds & conjugate audit:** Optimal-gain pulse overlap ($N_{\text{merge}}^{\text{opt}} = 79.7$ in $\mathrm{He}^+$, $338.9$ in $\mathrm{H}^+$) does not exclude $20\text{--}60$ pearls (it excludes $\mathrm{O}^+$ at $14.2$), whereas $1/N$ chirp collapse ($>18\times$ by $N = 20$) and anomalous dispersion ($D_1 < 0$) below $f_{\mathrm{ZD}}$ hold for any linear gain. Conjugate reciprocity locks static-line BWP to $180.0^\circ$; the uncalibrated Sogra–Kerguelen match remains withdrawn ($L = 3.60$ audit gives $186.1^\circ\text{--}192.0^\circ$ at $1\text{--}2\text{ Hz}$ and $225.7^\circ$ at $0.6\text{ Hz}$).
   3. **1D PDE test of the 2026 ponderomotive-ICR valve:** Inside the ICR ($\omega > \Omega_2$), $\Psi_2^{\text{eff}} > 0$ is repulsive across $\theta_{kB} = 0^\circ\text{--}45^\circ$ (3D Lorentz verified), thickening the barrier ($+2.7\text{--}8.5\%$ smooth; $+18.8\text{--}59.9\%$ with Langer–Airy gratings) and delaying/blocking breach ($>530\text{--}2000\text{ s}$ in plasmapause; trough invariant $B_{w,\text{ana}} t_{\text{refill}} = 205\text{ nT}\cdot\mathrm{s}$).
   4. **Omura 3-band audit & dipolar convective gain (quantitative rate/recurrence claims withdrawn):** Fixed $T_\parallel = 1.88\text{ keV}$ gives a $40.7\text{--}110.4\times$ $\mathrm{He}^+/\mathrm{H}^+$ threshold ratio; realistic $10\text{--}25\text{ keV}$ protons narrow $\mathrm{He}^+/\mathrm{H}^+$ to $1.15\text{--}4.43\times$ at $L = 4.27\text{--}5.40$ while keeping $\mathrm{O}^+$ high ($27\text{--}12{,}500\text{ nT}$ for $T_\parallel \le 15\text{ keV}$ and in the $L = 3.5$ torus), qualitatively supporting $0\%$ $\mathrm{O}^+$ without predicting exact $8.2\%$ vs. $7.1\%$ rates. Guided 1D dipolar convective gain reaches $G_{\text{pass}} = 1.11\text{--}5.06 > 0.978$ e-foldings for moderate RC ($n_{h,\text{crit}} = 0.16\text{--}0.87\text{ cm}^{-3}$) but fails ($0.01\text{--}0.37$) in weak quiet RC, and models no repeated nonlinear emission. Full details: `submission/SOLUTION.md`.
   ```

5. **`### Sources used` (currently stale Round-0 list with Rodger caveat, removed Yahnina 2003, and truncated at #11 Pickett):**
   Sync directly from `submission/SOLUTION.md` `## Sources` (all 26 verified, cited references, with corrected author lists for Sigsbee et al. 2023, Ozaki et al. 2016, and Nosé et al. 2020).

6. **`### Materials` & `PC-000767/README.md`:**
   Update the pinned commit URL to the new Round-2 commit containing `submission/SOLUTION.md`, `submission/verify.py`, `submission/CHANGES.md`, and fresh `verify_output.txt`, and regenerate `PC-000767/README.md` from the updated Round-2 `SOLUTION.md` so no stale Round-0/Round-1 wording persists.
