# Summary of Revisions Addressing Reviewer Requests on Issue #13069 (PC-7940 / PC-007940)

This revision responds point-by-point to both reviewer requests posted on `OpenRSI-Foundation/physics-commons#13069` (`needs-changes`).

---

## Reviewer Request 1

> *1. Please reconcile the headline claim (title and Result item 1, 'sub-percent to few-percent') with your own classical-to-quantum values in verify.py Section [6] Part B at 4.93 M: ion pairing gives -5.1% to -8.5% from the bulk-dielectric channel, and with the TTM2.1-F model you call an upper bound it gives -40% (p=3 including the size term still gives -9.6%). Either restrict the claim to the cases for which it holds, or show the total values, including any offsetting terms, that bring these within it.*

### How Addressed

1. **Removed the blanket "sub-percent to few-percent" headline claim in both the title and `## Result` item 1:**
   - **Old title / Issue #13069 title:** `[PC-7940] Solution: Nuclear quantum shift of screening length in 1-5 M NaCl bounded to sub-percent to few percent; H2O/D2O shift -0.24% at 0.1 M`
   - **New `SOLUTION.md` title:** `# PC-7940: Multi-Channel Nuclear Quantum Contribution to the Long-Distance Screening Length in Concentrated Aqueous NaCl (1–5 M)` (recommended revised issue title: `[PC-7940] Revised partial result: Multi-channel nuclear quantum and H2O/D2O screening-length shifts in 1-5 M NaCl (undetermined concentrated sign; dielectric-channel and model-dependent sensitivity ranges)`).
   - **Old `## Result` item 1 wording:** Claimed universally across all five bulk screening frameworks that *"the equilibrium nuclear quantum shift in real water is bounded to the sub-percent to few-percent level."*
   - **New `## Result` item 1 wording:** Explicitly restricts the "sub-percent to few-percent" statement strictly to the regimes where it holds:
     - Dilute DH $\mathrm{H}_2\mathrm{O} \to \mathrm{D}_2\mathrm{O}$ ($-0.243\%$, $[-0.27\%, -0.21\%]$ at $0.10\text{ M}$);
     - Concentrated ($2.00\text{–}4.93\text{ M}$) $\mathrm{H}_2\mathrm{O} \to \mathrm{D}_2\mathrm{O}$ bulk-dielectric + direct-FK channel alone (Scenario S0: $[+0.10\%, +0.69\%]$ MSA, $[+0.48\%, +0.59\%]$ $p=3$, $[+0.65\%, +2.94\%]$ Härtel pairing);
     - Isotope-anchored classical $\to$ quantum ($\delta\varepsilon_w^{\mathrm{QM-cl}} = +0.94\%$ Wigner to $+1.60\%$ ZPE) in MSA ($-0.23\%$ to $-0.48\%$ diel; $+0.09\%$ to $+0.31\%$ with $+0.30\%$ size) and $p=3$ ($-1.03\%$ to $-1.83\%$ diel; $-0.66\%$ to $+0.34\%$ with $+0.30\%$ size).
   - Simultaneously reports **up front in `## Result` items 1 & 3** all larger classical $\to$ quantum values that exceed "few-percent", showing both dielectric-only and exact nonlinear multi-channel totals, while keeping the robust qualitative conclusion that real/polarizable bulk-dielectric NQEs have the *opposite* sign ($\lambda_{\mathrm{QM}} < \lambda_{\mathrm{cl}}$) and cannot generate the factor-of-10 anomalous underscreening enhancement.

2. **Expanded `verify.py` Section [6] Part B (Parts B1 and B2) to show BOTH dielectric-only values AND full exact-nonlinear multi-channel totals (including offsetting size feedback on $a_{\mathrm{diel}}$/$a_{\mathrm{eff}}$ and pair-desolvation scenario ranges) for ALL models:**

   | Classical $\to$ Quantum Model ($4.93\text{ M}$ NaCl) | Previous Part B Output | Revised Part B1/B2 Output (Dielectric-only $\to$ +Size / S1 Range / S2 Range) |
   |---|---|---|
   | Real water Wigner ($+0.94\%$) — MSA | `-0.28%` (diel only) | `-0.28%` diel $\to$ `+0.31%` (+size); S1 `[-0.3%, +1.0%]`, S2 `[-2.2%, +3.1%]` |
   | Real water Wigner ($+0.94\%$) — $p=3$ | `-1.08%` diel / `+0.34%` (+size) | `-1.08%` diel $\to$ `+0.34%` (+size); S1 `[-1.1%, +2.0%]`, S2 `[-5.6%, +7.2%]` |
   | Real water Wigner ($+0.94\%$) — Härtel Pair | `-5.12%` (diel only; total omitted) | `-5.12%` diel $\to$ `-2.70%` (+size); S1 `[-8.6%, +4.0%]`, S2 `[-22.8%, +24.7%]` |
   | Real water ZPE ($+1.60\%$) — MSA | `-0.48%` (diel only) | `-0.48%` diel $\to$ `+0.11%` (+size); S1 `[-0.5%, +0.8%]`, S2 `[-2.4%, +2.9%]` |
   | Real water ZPE ($+1.60\%$) — $p=3$ | `-1.83%` diel / `-0.42%` (+size) | `-1.83%` diel $\to$ `-0.42%` (+size); S1 `[-1.8%, +1.2%]`, S2 `[-6.4%, +6.4%]` |
   | Real water ZPE ($+1.60\%$) — Härtel Pair | `-8.50%` (diel only; total omitted) | `-8.50%` diel $\to$ `-6.20%` (+size); S1 `[-11.9%, +0.2%]`, S2 `[-25.5%, +20.0%]` |
   | Polarizable TTM2.1-F ($+10.45\%$) — MSA | `-2.95%` (diel only) | `-2.95%` diel $\to$ `-2.38%` (+size); S1 `[-2.9%, -1.7%]`, S2 `[-4.8%, +0.3%]` |
   | Polarizable TTM2.1-F ($+10.45\%$) — $p=3$ | `-10.90%` diel / `-9.63%` (+size) | `-10.90%` diel $\to$ `-9.63%` (+size); S1 `[-10.9%, -8.2%]`, S2 `[-15.0%, -3.4%]` |
   | Polarizable TTM2.1-F ($+10.45\%$) — Härtel Pair | `-40.15%` (diel only; total omitted) | `-40.15%` diel $\to$ `-38.87%` (+size); S1 `[-42.3%, -35.0%]`, S2 `[-50.6%, -23.2%]` |

   - As verified explicitly by assertions in `verify.py`, offsetting hydration/desolvation terms do **not** bring TTM2.1-F's $p=3$ (`-9.63%`) or Härtel pairing (`-38.87%`, S1 `[-42.3%, -35.0%]`, S2 `[-50.6%, -23.2%]`) within "few-percent," nor do they keep ZPE Härtel pairing (`-6.20%`, S1 `[-11.9%, +0.2%]`) within a few percent — demonstrating why restricting the headline claim was required. TTM2.1-F is also relabeled accurately as a **large-$\delta\varepsilon_w$ stress-test model** ($6.5\text{–}11\times$ above Wigner/ZPE isotope extrapolations) rather than an "upper-bound model" consistent with a few-percent claim.

---

## Reviewer Request 2

> *2. Please justify the 'Rigorous Bound' column of verify.py Section [6] (Result item 2): the hydration-diameter range (especially the H2O-to-D2O range, and its transfer from single-ion Cl-, Li+ and F- data to concentrated NaCl) and the +/-0.05 pair-desolvation limit are assumed rather than derived. Otherwise please present these as assumption-dependent scenario ranges and say that the sign in the concentrated regime is not determined.*

### How Addressed

1. **Removed all `'Rigorous Bound'` / `"tight physical bounds"` labels for concentrated totals across `verify.py` and `SOLUTION.md`:**
   - Renamed the column in `verify.py` Section [6] Part A1 from `Rigorous Bound` to **`Scenario S1 Range`**, with an explicit note distinguishing the single experimentally constrained row (`DH (0.10 M, expt-anch.)`, interval `[-0.27%, -0.21%]` from Malmberg's $\pm 0.038\%$ permittivity uncertainty) from all concentrated rows (`2.00 M` and `4.93 M`), which are **assumption-dependent scenario ranges** rather than derived bounds.
   - Removed ad-hoc `+/-0.0005` and `+/-0.001` padding in Part A1; both Part A1 (`Scenario S1 Range`) and Part A2 (`S1 (Baseline NL)`) now evaluate the exact same nonlinear model over the explicit S1 parameter box plus Malmberg's $\pm 0.038\%$ experimental permittivity error:

   | $\mathrm{H}_2\mathrm{O} \to \mathrm{D}_2\mathrm{O}$ Model ($298.15\text{ K}$) | Old `Rigorous Bound` (Linearized + Padding) | New `S0` (Diel+FK Only, Zero Free Params) | New `S1` (Baseline Assumed, Exact NL) | New `S2` (Wide NaCl Transfer, Exact NL) |
   |---|---|---|---|---|
   | DH ($0.10\text{ M}$, expt-anch.) | `[-0.27%, -0.21%]` | `[-0.27%, -0.21%]` (expt) | `[-0.27%, -0.21%]` (expt) | — |
   | Exact RPM MSA ($2.00\text{ M}$) | `[-0.44%, +0.72%]` | `[+0.10%, +0.69%]` | `[-0.40%, +0.69%]` | `[-1.24%, +1.49%]` |
   | Anomalous $p=3$ ($2.00\text{ M}$) | `[-0.75%, +0.89%]` | `[+0.48%, +0.58%]` | `[-0.69%, +0.83%]` | `[-2.62%, +2.70%]` |
   | Härtel Pairing ($2.00\text{ M}$) | `[-0.76%, +2.26%]` | `[+0.65%, +0.78%]` | `[-0.83%, +2.35%]` | `[-5.88%, +7.88%]` |
   | Exact RPM MSA ($4.93\text{ M}$) | `[-0.54%, +0.39%]` | `[+0.13%, +0.36%]` | `[-0.50%, +0.36%]` | `[-1.54%, +1.37%]` |
   | Anomalous $p=3$ ($4.93\text{ M}$) | `[-1.07%, +0.67%]` | `[+0.50%, +0.59%]` | `[-1.01%, +0.61%]` | `[-3.46%, +3.03%]` |
   | Härtel Pairing ($4.93\text{ M}$) | `[-1.25%, +4.08%]` | `[+2.49%, +2.94%]` | `[-1.49%, +4.35%]` | `[-10.33%, +14.58%]` |

2. **Explicitly stated that the net sign in the concentrated regime is NOT determined:**
   - Added explicit statements in `## Result` (item 2), `## Which open part`, `## Derivation` Sec. 4, `## Comparison with known results`, and `verify.py` Section [6] (enforced via `assert lo < 0 < hi` across all concentrated S1 and S2 rows for both $\mathrm{H}_2\mathrm{O} \to \mathrm{D}_2\mathrm{O}$ and isotope-anchored classical $\to$ quantum shifts) that **the net sign of the equilibrium nuclear quantum shift in the concentrated underscreening regime ($1\text{–}5\text{ M}$ NaCl) is not determined**; only the dilute DH shift ($<0$) and the isolated bulk-dielectric + FK channel S0 ($>0$ for $\mathrm{D}_2\mathrm{O}-\mathrm{H}_2\mathrm{O}$, $<0$ for real/polarizable QM–cl) have fixed signs.

3. **Added direct NaCl AI-PIMD and H/D fractionation literature (Wang, Ceriotti & Markland 2020, `arXiv:2001.07265`) and explicit S0/S1/S2 sensitivity analysis:**
   - Incorporated Wang et al. (2020) BLYP AI-PIMD results for dilute ($0.43\text{ M}$) $\mathrm{Na}^+$ and $\mathrm{Cl}^-$ (Na–O first peak $+1.68\%$, Cl–H first peak $-2.29\%$) alongside Xu et al. (2021) and Wilkins et al. (2015) to show concretely *why* single-ion RDF shifts are ion-, coordinate-, and functional-dependent and cannot be transferred rigorously to overlapping $2\text{–}5\text{ M}$ NaCl hydration shells or $\mathrm{D}_2\mathrm{O}$.
   - Used Wang et al. (2020, Table IV & Fig. 4; citing Horita & Cole 2004 experimental NaCl H/D fractionation slope $-2.11\text{ M}^{-1}$ up to $5\text{ M}$) to quantify the first-shell H/D transfer free energies ($-0.034\,k_B T$/water for $\mathrm{Na}^+$, $+0.056\,k_B T$/H-bond for $\mathrm{Cl}^-$, sum $+0.110\,k_B T$) and full-pair transfer free-energy scale ($+0.234\,k_B T$), motivating both the baseline assumption S1 ($|\delta(\beta\Delta G_{\mathrm{bind}}^{\mathrm{D-H}})| \le 0.05$) and the wide sensitivity scenario S2 ($\delta a_{\mathrm{eff}}^{\mathrm{D-H}}/a_{\mathrm{eff}} \in [-0.85\%, +0.50\%]$, $|\delta(\beta\Delta G_{\mathrm{bind}}^{\mathrm{D-H}})| \le 0.25$) while explicitly labeling both as assumed scenarios.

---

## Additional Cleanups & Citation Hygiene

- **Removed 4 unused/unopened 2025 arXiv citations** (`2509.09462`, `2505.05995`, `2508.04628`, `2505.11101`) from `## Sources` (and removed the passing mention of Ryzhov et al. 2025 in Derivation Sec. 5), adding **Wang, Ceriotti & Markland (2020, `arXiv:2001.07265`)** so that all 21 listed sources in `## Sources` were directly downloaded, opened, and verified.
- **Updated `## Comparison with known results`** to reference Issue #13069 explicitly as the prior submission being revised, and updated the detectability statement in `## Result` item 5 so it is consistent with the wide S2 Härtel pairing range ($[-10.33\%, +14.58\%]$).
