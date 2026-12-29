# Revision Log for PC-000806 (Issue #11888)

This document summarizes every change made in response to the three reviewer requests on GitHub Issue `#11888`, comparing old vs. revised numbers, claims, data bundles, and verification checks in [SOLUTION.md](SOLUTION.md), [verify.py](verify.py), and [data/PROVENANCE.md](data/PROVENANCE.md).

---

## Reviewer Request 1: Cryo-ET $g(r)$ Limits & Description of the $2.14\times$ Factor

> *"1. Please derive or withdraw the cryo-ET limits of 1.8-7.2%: the bound |g(r)-1| <= 0.05-0.10 is typed into verify.py and is not stated by Kreysing et al., who report a gradual decay beyond 20 nm, so it needs to come from their g(r) source data with a justified background, and their 2.14X factor should be described as an angular-bin balancing correction rather than a side-view to top-view ratio."*

### How Addressed
1. **Withdrew the ad-hoc `|g(r) - 1| <= 0.05-0.10` threshold and the old `1.8%–7.2%` numbers:** Removed the typed-in `0.05` / `0.10` cutoffs from [verify.py](verify.py) and [SOLUTION.md](SOLUTION.md).
2. **Downloaded, bundled, and analyzed Kreysing et al. (2026)'s official Source Data:** Retrieved `41467_2026_75087_MOESM8_ESM.zip` directly from the official Europe PMC REST API (`PMC13332202/supplementaryFiles`) and bundled `Figure2b.txt`, `Figure2c.txt`, `Figure2d.txt` (all 14 individual tomogram $g(r)$ curves, ensemble mean, and `synthetic_fiber_like_emd2601`), `Figure4c.txt`, `Figure4d.txt`, and `Figure4g.txt` losslessly into `data/kreysing_2026_source_data.npz` (SHA-256 documented in [data/PROVENANCE.md](data/PROVENANCE.md)).
3. **Explicitly modeled the gradual decay beyond $20\text{ nm}$ with justified smooth backgrounds:** Verified directly from `Figure2d.txt` that $g(r)$ decays gradually from $1.270 \pm 0.041$ ($14.78\text{ nm}$) through $1.239 \pm 0.030$ ($20.70\text{ nm}$) and $1.161 \pm 0.022$ ($30.55\text{ nm}$) to $1.083 \pm 0.011$ ($49.28\text{ nm}$, SEM across 14 tomograms). Fit a physical mesoscale exponential background $g_{\text{bg}}(r) = a + b e^{-(r-14)/\xi}$ on $r \in [14, 50]\text{ nm}$ ($a = 1.0026, b = 0.3123, \xi = 23.75\text{ nm}$, $\chi^2_{\text{diag}} = 17.8/36$, RMS residual $= 0.0191$; residuals in the 30-nm fiber peak band $15.5\text{–}20.7\text{ nm}$ lie in $[-0.0297, +0.0010]$), cross-checked against quadratic (`Poly2`, RMS $0.0184$) and cubic (`Poly3`, RMS $0.0145$) backgrounds.
4. **Derived genuine 14-tomogram replicate 95% upper confidence bounds:** Regressed fiber templates (`Kreysing syn EMD-2601`, `EMD-2601 12-mer`, $2.14\times$-bias-thinned `PDB 8XJV 12-mer`, and $2.14\times$-bias-thinned `Scheffer 24-mer / 36-mer`, at both rigid $\sigma = 0\text{ nm}$ and broadened $\sigma = 1.5\text{ nm}$) jointly with the smooth background across all 14 independent tomograms, capturing bin-to-bin covariance via the 14-tomogram replicate standard error and reporting conservative physical-boundary ($f \ge 0$) one-sided 95% upper bounds $\max(\hat{f}, 0) + t_{13,0.95}\,\text{SE}(\hat{f})$. Also used Kreysing et al.'s actual `Figure2b.txt` density ($78{,}743\text{ nuc}/\mu\text{m}^3$ mean detected $\to 168{,}510\text{ nuc}/\mu\text{m}^3$ after $2.14\times$ angular-bin balancing) plus sensitivity at $220{,}000$ and $300{,}000\text{ nuc}/\mu\text{m}^3$, and fixed the previous unit typo (`220 nuc/um^3` $\to$ `220,000 nuc/um^3`).
5. **Corrected the description and calibration of the $2.14\times$ factor everywhere:** Replaced "side-view to top-view ratio" everywhere with Kreysing et al.'s exact Methods definition: a **$2.14\times$ HEALPix angular-bin balancing correction** (assigning orientations to 768 order-3 HEALPix bins and filling bins below $\text{mean} + 1\sigma$ up to that value). Recalibrated all three side-view thinning models (power-law $(1 - |u|)^{2.437}$, Gaussian $s = 0.279$, step $|u| < 0.454$) explicitly to yield an exact $2.14\times$ HEALPix filling factor.

| Quantity | Previous Submission (`#11888`) | Revised Submission |
| :--- | :--- | :--- |
| Residual bound input | Typed-in `\|g(r)-1\| <= 0.05-0.10` | Derived from Kreysing `Figure2d.txt` (14 tomograms) with Exp/Poly2/Poly3 decaying backgrounds |
| Description of `2.14x` | "side-view over top-view ratio" | **HEALPix angular-bin balancing correction** (768 bins filled to $\text{mean} + 1\sigma$) |
| Nucleosome density units | Typo `220 nuc/um^3` | Exact `Figure2b.txt`: $168{,}510\text{ nuc}/\mu\text{m}^3$ ($2.14\times$ bal.), plus $220{,}000\text{–}300{,}000\text{ nuc}/\mu\text{m}^3$ sensitivity |
| Cryo-ET $g(r)$ 95% upper bound | `1.8%–3.7%` (Scheffer), `3.6%–7.2%` (8XJV) | **$\le 0.51\%\text{–}1.35\%$** ($\sigma=0\text{ nm}$) or **$\le 1.44\%\text{–}2.91\%$** ($\sigma=1.5\text{ nm}$) at $168.5\text{k nuc}/\mu\text{m}^3$; **$\le 1.88\%\text{–}3.80\%$** at $220\text{k}$; **$\le 2.56\%\text{–}5.18\%$** at $300\text{k nuc}/\mu\text{m}^3$ (Exp bg) |

---

## Reviewer Request 2: Density Discrepancy & MINFLUX vs. Cryo-ET Claim

> *"2. Please withdraw or restate the claimed quantitative density match and the conclusion that MINFLUX and cryo-ET see the same zigzag segments: your model gives 18.8-21.2 Mbp/um^3 for stacking fractions 0.25-0.45 against the 34 Mbp/um^3 of Xie et al., and reaches 35.3 only at a stacking fraction of 1, outside the range below 0.5 that you adopt."*

### How Addressed
1. **Explicitly withdrew both the claimed quantitative density match and the conclusion that MINFLUX and cryo-ET observe the same isolated zigzag segments** across `Result`, `Which open part`, `Derivation` (Section 1.4), `Verification`, and `Comparison with known results`.
2. **Highlighted the exact $1.6\text{–}1.9\times$ shortfall transparently:** Reported isolated single-chain relaxed-zigzag densities at Kreysing's empirical stacking fraction ($p_{\text{stack}} = 0.20$: $18.3 \pm 1.4\text{ Mbp}/\mu\text{m}^3$, $1.85\times$ below $34$) and across $p_{\text{stack}} = 0.25\text{–}0.45$ ($18.8\text{–}21.1\text{ Mbp}/\mu\text{m}^3$, $1.61\text{–}1.80\times$ below $34$), noting explicitly that $35.2 \pm 2.6\text{ Mbp}/\mu\text{m}^3$ occurs only at an unphysical $p_{\text{stack}} = 1.00$ outside the supported $p_{\text{stack}} < 0.50$ range. Added explicit assertions in [verify.py](verify.py) Part 1E verifying this shortfall.
3. **Provided an honest physical and methodological analysis of the gap:** Showed from Kreysing et al.'s `Figure2b.txt` that bulk peripheral heterochromatin density after the $2.14\times$ angular-bin balancing correction is $29.1\text{–}33.7\text{ Mbp}/\mu\text{m}^3$ ($13.6\text{–}15.7\text{ Mbp}/\mu\text{m}^3$ uncorrected)—also higher than an isolated single zigzag chain—demonstrating that in situ chromatin densities require multi-chain interdigitation / compact globular clutches rather than isolated single zigzag rods, compounded by compartment/cell-type differences (interior AT-rich U2OS vs. peripheral resting T-cell heterochromatin) and probe-to-DNA calibration assumptions (indeed, applying Xie et al.'s $15\text{ bp/loc}$ conversion to their 35 saved Fig. 2A cylinders gives median $22.0\text{–}25.6\text{ Mbp}/\mu\text{m}^3$). Retained only the valid negative comparison against canonical periodic 30-nm helices ($92.4\text{–}155.8\text{ Mbp}/\mu\text{m}^3$, $2.7\text{–}4.6\times$ above $34\text{ Mbp}/\mu\text{m}^3$).

| Claim / Number | Previous Submission (`#11888`) | Revised Submission |
| :--- | :--- | :--- |
| Isolated zigzag vs. Xie $34\text{ Mbp}/\mu\text{m}^3$ | Claimed "quantitatively matching ... $34\text{ Mbp}/\mu\text{m}^3$" | **Withdrawn:** explicitly reported $1.6\text{–}1.9\times$ shortfall ($18.3\text{–}21.1$ at $p_{\text{stack}} = 0.20\text{–}0.45$; $35.2$ only at unphysical $p_{\text{stack}} = 1.00$) |
| MINFLUX & cryo-ET equivalence | Concluded both "observe the same TSA-sensitive relaxed zigzag segments" | **Withdrawn:** cannot equate to identical isolated zigzag segments; points to interdigitated clutches + probe/compartment differences while still ruling out canonical $92\text{–}156\text{ Mbp}/\mu\text{m}^3$ 30-nm helices |

---

## Reviewer Request 3: Conditional Markov & SAXS Estimates, Chen et al. Quote, and Mitotic Table Consistency

> *"3. Please present the Markov and SAXS fractions as conditional estimates or support their inputs: Chen et al. report no ordered trinucleosome class but do see rare unordered stacks of three and four, so q11 <= 0.30 does not follow; the mitotic table entry below 2e-4 conflicts with your own value of 2.0e-3 at p_s = 0.45; and the SAXS peak heights (0.35-0.40 and 0.03-0.05 dex) need the underlying data or digitisation."*

### How Addressed
1. **Corrected Chen et al. (2025) quotation and withdrew $q_{11} \le 0.30$:** Opened `PMC12048539` full XML and quoted Chen et al. accurately: while dedicated tubular-mask 3D classification yields no ordered tri- or tetranucleosome class averages, rare unordered stacks of 3 and 4 nucleosomes ARE observed in cryotomographic slices and remapped models. Explicitly withdrew the invalid inference $q_{11} \le 0.30$ from Chen et al. (2025).
2. **Presented all Markov fractions as conditional estimates + added direct empirical $(p_s, q_{11})$ from Kreysing `Figure4g.txt`:**
   - Reframed the bulk G1/mitotic Markov table as a **conditional parametric sensitivity grid** over $(p_s, q_{11}) \in \{0.25, 0.35, 0.45\} \times \{p_s, 0.50, 0.65\}$.
   - Extracted empirical $(p_s, q_{11})$ directly from the 1,611 connected triplets ($373$ consecutive overlapping triplet pairs across 14 tomograms) in Kreysing et al. (2026) `Figure4g.txt`: $p_s = 0.179\text{–}0.231$, $q_{11}^{\text{emp}} = 0.438\text{–}0.573$ (positive cooperativity $2.15\text{–}2.89\times$; tomogram-cluster bootstrap 95% UB $0.515\text{–}0.656$), yielding a conditional stationary-Markov 12-mer extrapolation of $0.070\%\text{–}0.679\%$ (boot 95% UB $0.27\%\text{–}2.06\%$).
3. **Resolved the mitotic table contradiction completely:** Replaced `< 2e-4 (uncooperative Markov)` in the summary table with the exact `verify.py`-verified conditional range: **$7.4 \times 10^{-6}\text{–}2.0 \times 10^{-3}$** (uncooperative $q_{11} = p_s \in [0.25, 0.45]$) and **$0.27\%\text{–}3.87\%$** (cooperative $q_{11} \in [0.50, 0.65]$), locked with explicit `assert`s in [verify.py](verify.py) Part 2C.
4. **Reframed SAXS bundled-fiber bounds as conditional parametric sensitivity estimates:** Directly inspected Joti et al. (2012) Fig. 3A/3C (`PMC3474659`) and confirmed that the SPring-8 SAXS plots use `log(I × S^2) (A.U.)` with unlabeled vertical axis ticks and no released raw scattering tables. Withdrew `0.35–0.40 dex` / `0.03–0.05 dex` (and the resulting `4.7%–9.9%` empirical ceiling) as measured values; retained the first-principles coherence-length scaling $A(L_{\text{coh}})/A(40\text{ nm}) = 0.783\text{–}1.291$ and first-principles Debye 11-nm/6-nm ratio ($6.26$ vs. $0.80$), and tabulated $f_{\text{bundled}}^{\max}(L_{\text{coh}};\,R_c)$ strictly as a **conditional sensitivity table** over excess-scattering contrast ratio $R_c = \epsilon_{\text{HeLa}}/\epsilon_{\text{CE}} \in \{0.05, 0.10, 0.15, 0.20\}$ ($5.00\%\text{–}20.00\%$ at $L_{\text{coh}} = 40\text{ nm}$).

| Quantity / Input | Previous Submission (`#11888`) | Revised Submission |
| :--- | :--- | :--- |
| Chen et al. (2025) $q_{11}$ claim | Claimed `q11 <= 0.30` from "zero detectable 3/4-stacks" | **Withdrawn:** accurately cites rare unordered 3/4-stacks; bulk Markov bounds labeled **conditional** |
| Mitotic table Markov entry | `< 2e-4` (conflicted with `2.0e-3` at $p_s = 0.45$) | **$7.4 \times 10^{-6}\text{–}2.0 \times 10^{-3}$** ($q_{11}=p_s \in [0.25, 0.45]$), **$0.27\%\text{–}3.87\%$** ($q_{11} \in [0.50, 0.65]$); asserted consistent |
| Heterochromatin Markov $(p_s, q_{11})$ | Assumed $p_s \in [0.25, 0.45]$ | Directly measured from Kreysing `Figure4g.txt` ($p_s = 0.179\text{–}0.231, q_{11} = 0.438\text{–}0.573$) $\to$ conditional $0.07\%\text{–}0.68\%$ (boot 95% UB $0.27\%\text{–}2.06\%$) |
| SAXS bundled-fiber fraction | Empirical ceiling `4.7%–9.9%` from uncalibrated `0.35–0.40 / 0.03–0.05 dex` | **Conditional sensitivity table** over contrast ratio $R_c = 0.05\text{–}0.20$ ($\le 5\%\text{–}20\%$ at $L_{\text{coh}} = 40\text{ nm}$), noting unlabeled `A.U.` axes |

---

## Additional Minor Quality & Hygiene Fixes
- Updated `N_min` in [verify.py](verify.py) Part 1D to match the exact written formula $1 + 8/|F_n(q)|^2$ ($79\text{–}138$ vs. previous $78\text{–}137$).
- Updated live-cell nucleosome MSD citation from Maeshima (2025, Figs. 5D, 7B–C) to exact values read directly from the published PDF ($\text{MSD}(0.5\text{ s}) \approx 0.006\text{–}0.013\,\mu\text{m}^2$, $\sigma_{\text{1D}} \approx 55\text{–}81\text{ nm}$).
- Updated human heterochromatin $\sigma_L$ in Part 2B to $14.5\text{ bp}$ directly measured from Kreysing et al. (2026) `Figure4c.txt` ($n = 7{,}163$ linkers: $52.73 \pm 14.52\text{ bp}$).
- Audited `## Sources` in [SOLUTION.md](SOLUTION.md) so that **every** listed source was directly opened and verified during this revision, with URL/DOI provided.
