# Revision Changelog for PC-002829 (Response to Issue #12778 Review)

This revision addresses all three reviewer requests on Issue #12778, removes all artificial numerical cutoffs in `verify.py`, sources all published MICROSCOPE / T-SAGE hardware dimensions against primary mission papers, and audits every dominance range, crossover, and table entry programmatically via `brentq` directly in `/workspace/submission/PC-002829/verify.py`.

---

## Request 1: Correct Dominance Statements, Broken-Symmetry Boundaries, and Crossovers

### Old Claims (Unsupported by Previous Code)
1. Claimed MICROSCOPE dominates all probes for $M_s \in [3\times 10^5,\, 3\times 10^7]\,\mathrm{GeV}$ across $\mu \in [10^{-20},\, 2.5\times 10^{-12}]\,\mathrm{eV}$.
2. Omitted $M_s = 3\times 10^5\,\mathrm{GeV}$ and $M_s = 3\times 10^7\,\mathrm{GeV}$ from the `verify.py` contour tables and failed to state the broken-symmetry boundary $M_{s,\mathrm{SSB}}(\mu) = \sqrt{\rho_\infty}/\mu$.
3. Claimed LLR overtakes fit-level LAGEOS-2 for $M_s \ge 3\times 10^{14}\,\mathrm{GeV}$ across the cislunar gap (without qualifying the $\mu$ dependence), contradicting $\mu = 10^{-16}\,\mathrm{eV}, M_s = 3\times 10^{14}\,\mathrm{GeV}$.

### New Verified Statements & Exact Numbers (Directly Computed & Asserted in `verify.py` Checks 4–5)
1. **Exact broken-symmetry boundary $M_s > M_{s,\mathrm{SSB}}(\mu) \equiv \sqrt{\rho_\infty}/\mu = 10^{-12}\,\mathrm{GeV}/(\mu/\mathrm{eV})$** (for Galactic $\rho_\infty = 10^{-6}\,\mathrm{eV}^4$), enforced with an exact guard $M_s \mu > \sqrt{\rho_\infty}(1 + 10^{-12})$ against float64 roundoff:
   - At $\mu = 10^{-22}\,\mathrm{eV}$: no broken symmetry for $M_s \le 1.00\times 10^{10}\,\mathrm{GeV}$.
   - At $\mu = 10^{-20}\,\mathrm{eV}$: **no broken symmetry for $M_s \le 1.00\times 10^8\,\mathrm{GeV}$**; across the entire broken phase ($M_s > 10^8\,\mathrm{GeV}$), LAGEOS-2 beats MICROSCOPE everywhere (`MIC_C > LAG_fit: NONE`, `MIC_C > LAG_2%: NONE`).
   - At $\mu = 10^{-19}\,\mathrm{eV}$: no broken symmetry for $M_s \le 1.00\times 10^7\,\mathrm{GeV}$; LAGEOS-2 fit beats MICROSCOPE everywhere (`MIC_C > LAG_fit: NONE`), while MICROSCOPE beats LAGEOS-2 $2\%$ only on $(1.00\times 10^7,\, 2.05\times 10^7]\,\mathrm{GeV}$.
   - At $\mu = 10^{-18}\,\mathrm{eV}$: no broken symmetry for $M_s \le 1.00\times 10^6\,\mathrm{GeV}$ (fixing a float64 cancellation bug where $10^{-18} \times 10^{15} - 10^{-3}$ was marginally nonzero); $M_s = 3\times 10^5\,\mathrm{GeV}$ enters the broken phase only for $\mu > 3.33\times 10^{-18}\,\mathrm{eV}$.
2. **Explicitly tabulated $M_s = 3\times 10^5$ and $3\times 10^7\,\mathrm{GeV}$ rows and exact `brentq` MICROSCOPE (Model C) vs. LAGEOS-2 dominance intervals**:
   - At $\mu = 10^{-16}\,\mathrm{eV}$, $M_s = 3\times 10^5\,\mathrm{GeV}$: `LAG_fit = -42.87`, `LAG_2% = -43.84` vs. `MIC_C = -44.10`, `MIC_D = -46.33` (LAGEOS-2 beats Models C and D under **both** fit and $2\%$ budgets; `MIC_Cth = -43.80` sits between `LAG_fit` and `LAG_2%`, while bare `MIC_A = -39.06` beats LAGEOS-2).
   - At $\mu = 10^{-16}\,\mathrm{eV}$, $M_s = 3\times 10^7\,\mathrm{GeV}$: `LAG_fit = -44.74`, `LAG_2% = -45.71` vs. `MIC_C = -46.04` (`MIC_Cth = -46.04`, `MIC_D = -46.04`, `MIC_A = -46.14`) — LAGEOS-2 beats MICROSCOPE across **all** models and budgets.
   - Exact Model C dominance intervals on $M_s \in [3\times 10^5, 10^{16}]\,\mathrm{GeV}$:
     - $\mu = 10^{-18}\,\mathrm{eV}$: $(1.00\times 10^6,\, 7.10\times 10^6]\,\mathrm{GeV}$ (fit) / $(1.00\times 10^6,\, 2.05\times 10^7]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 10^{-16}\,\mathrm{eV}$: $[4.59\times 10^5,\, 7.10\times 10^6]\,\mathrm{GeV}$ (fit) / $[3.24\times 10^5,\, 2.05\times 10^7]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 10^{-15}\,\mathrm{eV}$: $[4.59\times 10^5,\, 7.11\times 10^6]\,\mathrm{GeV}$ (fit) / $[3.24\times 10^5,\, 2.06\times 10^7]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 10^{-14}\,\mathrm{eV}$: $[4.35\times 10^5,\, 8.22\times 10^6]\,\mathrm{GeV}$ (fit) / $[3.12\times 10^5,\, 2.41\times 10^7]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 2.25\times 10^{-14}\,\mathrm{eV}$ (near notch): $[3.02\times 10^5,\, 4.42\times 10^7]\,\mathrm{GeV}$ (fit) / $[3.00\times 10^5,\, 1.58\times 10^8]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 1.0\times 10^{-13}\,\mathrm{eV}$: $[3.79\times 10^5,\, 1.22\times 10^7]\,\mathrm{GeV}$ (fit) / $[3.00\times 10^5,\, 3.67\times 10^7]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 3.0\times 10^{-13}\,\mathrm{eV}$: $[3.00\times 10^5,\, 3.99\times 10^8]\,\mathrm{GeV}$ (fit) / $[3.00\times 10^5,\, 1.24\times 10^9]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 6.0\times 10^{-13}\,\mathrm{eV}$: $[3.00\times 10^5,\, 8.37\times 10^{10}]\,\mathrm{GeV}$ (fit) / $[3.00\times 10^5,\, 2.57\times 10^{11}]\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 1.0\times 10^{-12}\,\mathrm{eV}$: $[3.00\times 10^5,\, 9.35\times 10^{13}]\,\mathrm{GeV}$ (fit) / $[3.00\times 10^5,\, 2.86\times 10^{14}]\,\mathrm{GeV}$ ($2\%$).
3. **Exact $\mu$-dependent LLR overtaking thresholds against LAGEOS-2**:
   - At $\mu = 1.0\times 10^{-16}\,\mathrm{eV}, M_s = 3\times 10^{14}\,\mathrm{GeV}$: `LAG_fit = -60.92 > LLR = -61.64 > LAG_2% = -61.89` (LLR does **not** overtake fit-level LAGEOS-2 here).
   - Exact `brentq` overtaking thresholds:
     - $\mu = 3.0\times 10^{-17}\,\mathrm{eV}$: $M_s \ge 2.18\times 10^{15}\,\mathrm{GeV}$ (fit) / $7.18\times 10^{14}\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 1.0\times 10^{-16}\,\mathrm{eV}$: $M_s \ge 7.09\times 10^{14}\,\mathrm{GeV}$ (fit) / $2.17\times 10^{14}\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 3.0\times 10^{-16}\,\mathrm{eV}$: $M_s \ge 2.96\times 10^{14}\,\mathrm{GeV}$ (fit) / $5.13\times 10^{13}\,\mathrm{GeV}$ ($2\%$);
     - $\mu = 1.0\times 10^{-15}\,\mathrm{eV}$: $M_s \ge 2.14\times 10^{14}\,\mathrm{GeV}$ (fit) / $2.76\times 10^{13}\,\mathrm{GeV}$ ($2\%$) (confirming LLR beats `LAG_fit` by $+0.29\,\mathrm{dex}$ at $3\times 10^{14}$ and $+1.43\,\mathrm{dex}$ at $10^{15}\,\mathrm{GeV}$);
     - $\mu = 3.0\times 10^{-15}\,\mathrm{eV}$: only in the narrow LAGEOS-2 sign-flip notch window $[2.68\times 10^{14}, 2.84\times 10^{14}]\,\mathrm{GeV}$ (fit) / $[2.20\times 10^{14}, 3.90\times 10^{14}]\,\mathrm{GeV}$ ($2\%$).

---

## Request 2: Remove Artificial Numerical Cuts & Revise the High-$\mu$ 'Sole Probe' Range

### Old Claim & Code
- Claimed MICROSCOPE is the "sole probe" over $\mu \in [6\times 10^{-13},\, 2.5\times 10^{-12}]\,\mathrm{eV}$.
- Previous `verify.py` imposed artificial numerical cuts `m_inf * (A_LAGEOS - R_EARTH) < 35.0 and w_lag > 1e-16` (and `m_inf * A_LLR < 22.0`), artificially zeroing out LAGEOS-2 at $\mu = 10^{-12}\,\mathrm{eV}$ where it still lay above the EFT floor (`-57.26` coarse BVP / `-57.32` exact log-space vs. `-63.30` EFT floor at $M_s = 10^{11}\,\mathrm{GeV}$), while at $\mu = 6\times 10^{-13}\,\mathrm{eV}, M_s = 10^{11}\,\mathrm{GeV}$, LAGEOS-2 fit (`-51.04`) was still stronger than MICROSCOPE (`-51.20`).

### New Implementation, Physics Analysis & Exact Revised Thresholds
1. **All artificial numerical cutoffs removed**: Replaced direct finite-grid evaluation in the far exponential tail ($m_\infty(a - r_{\mathrm{atm}}) > 12$) with **exact log-space analytical Yukawa continuation** (`log_yukawa_pericenter_precession`), verified in Check 2 to match refined direct BVP integration to $1.4\times 10^{-4}\,\mathrm{dex}$ (LAGEOS-2) and $1.1\times 10^{-4}\,\mathrm{dex}$ (LLR) with zero underflow even at $m_\infty(a - R_\oplus) > 100$.
2. **Exact revised high-$\mu$ boundaries (cutoff-free vacuum-exterior model)**:
   - **$\mu = 6.0\times 10^{-13}\,\mathrm{eV}$**: Complementary regime. MICROSCOPE (Model C) beats LAGEOS-2 fit for $M_s \le 8.37\times 10^{10}\,\mathrm{GeV}$ (and $2\%$ up to $2.57\times 10^{11}\,\mathrm{GeV}$), whereas at $M_s = 10^{11}\,\mathrm{GeV}$, `LAG_fit = -51.04 > MIC_C = -51.20 > LAG_2% = -52.01`.
   - **$\mu = 1.0\times 10^{-12}\,\mathrm{eV}$**: Cutoff-free vacuum-exterior LAGEOS-2 is explicitly retained (`-57.32` fit / `-58.29` $2\%$ at $M_s = 10^{11}\,\mathrm{GeV}$, above EFT `-63.30`). MICROSCOPE (`-51.38` at $10^{11}\,\mathrm{GeV}$) beats LAGEOS-2 fit by $+5.94\,\mathrm{dex}$ at $10^{11}\,\mathrm{GeV}$ and dominates up to $M_s = 9.35\times 10^{13}\,\mathrm{GeV}$ ($2.86\times 10^{14}\,\mathrm{GeV}$ vs. $2\%$), while vacuum-exterior LAGEOS-2 fit still marginally overtakes MICROSCOPE above $9.35\times 10^{13}\,\mathrm{GeV}$ up to $\sim 1.2\times 10^{15}\,\mathrm{GeV}$.
   - **Universal MICROSCOPE dominance ($\mu \ge 1.07\times 10^{-12}\,\mathrm{eV}$ fit; $\ge 1.01\times 10^{-12}\,\mathrm{eV}$ vs. $2\%$)**: Above this threshold, MICROSCOPE beats LAGEOS-2 at **every** valid $M_s$.
   - **Unconditional sole-probe frontier ($\mu \in [1.37\times 10^{-12},\, 2.5\times 10^{-12}]\,\mathrm{eV}$)**: Even ignoring plasmaspheric density completely, vacuum-exterior LAGEOS-2 falls below $\lambda_{\mathrm{EFT,min}}$ at **every $M_s$** above $\mu_{\mathrm{EFT,LAG}}^{\mathrm{fit}} = 1.370\times 10^{-12}\,\mathrm{eV}$ ($\mu_{\mathrm{EFT,LAG}}^{2\%} = 1.312\times 10^{-12}\,\mathrm{eV}$).
3. **Physical plasmasphere source-purity diagnostic at LAGEOS-2 ($h = 5791\,\mathrm{km}, L = 1.91\,R_\oplus$)**: Using Carpenter & Anderson (1992, `10.1029/91JA01548`) equatorial plasma density $n_e(L = 2) = 2850\,\mathrm{cm}^{-3}$ ($\rho_{\mathrm{pl}} = 2.05\times 10^{-2}\,\mathrm{eV}^4$), $w_{\mathrm{pl}}/w_{\mathrm{Earth}}$ reaches $1.13$ at $(\mu = 10^{-12}\,\mathrm{eV}, M_s = 10^{11}\,\mathrm{GeV})$ and exceeds $5\%$ ($100\%$) above $\mu = 1.05\times 10^{-12}\,\mathrm{eV}$ ($1.12\times 10^{-12}\,\mathrm{eV}$) even at its $M_s$-independent unscreened-Earth floor ($M_s \ge 10^{13}\,\mathrm{GeV}$). Applying the same $w_{\mathrm{loc}}/w < 0.05$ source-purity standard symmetrically to both satellites makes MICROSCOPE the sole source-pure probe over $\mu \in [1.07\times 10^{-12},\, 2.5\times 10^{-12}]\,\mathrm{eV}$, while $\mu \in [1.37\times 10^{-12},\, 2.5\times 10^{-12}]\,\mathrm{eV}$ holds unconditionally even without any plasmasphere cut.

---

## Request 3: Source T-SAGE Hardware Geometry & Label Low-$M_s$ MICROSCOPE Reach as Housing-Model-Dependent

### Old Treatment
- Assumed a $1\,\mathrm{cm}$ Invar tight housing (`Model C`) vs. $2\,\mathrm{cm}$ Invar (`Model D`) without citing published T-SAGE housing dimensions/constraints or stating which parameters are unpublished CAD inputs, and stated low-$M_s$ reach down to $3\times 10^5\,\mathrm{GeV}$ without flagging the strong housing-model dependence.

### New Sourced Audit & 5-Model Bracketing
1. **Direct audit of primary MICROSCOPE papers** (`2012.11232` Liorzou *et al.* 2022, `2012.06479` Robert *et al.* 2022, `1909.10598` Touboul *et al.* 2019, `2102.00022` Bergé *et al.* 2022, `2102.00023` Pernot-Borràs *et al.* 2021, `2209.15487`/`2209.15488` Touboul *et al.* 2022):
   - **Published & sourced**: Exact PTB test-mass radii ($D/2$), lengths, masses, densities, and inertias (`2012.11232` Tab. 1); $600\,\mu\mathrm{m}$ inter-cylinder radial gaps (`2102.00023` Sec. III) and Suprasil 2® silica material (`2012.11232` Sec. 2.3), which strictly bound the two middle silica cylinders plus clearance to $\le 9.506\,\mathrm{mm}$ total; two-shell enclosure architecture (titanium inner housing + hermetic Invar outer tight housing, `2012.11232` Sec. 2.3 & Fig. 6); twin-SU outer envelope **$360 \times 348 \times 180\,\mathrm{mm}^3$** and total mass **$25\,\mathrm{kg}$** ($\le 12.5\,\mathrm{kg}$/SU, $r_{\mathrm{out}} \le 90\,\mathrm{mm}$, `2012.11232` Fig. 1); spacecraft launch mass **$301.6\,\mathrm{kg}$** / dry mass **$285.1\,\mathrm{kg}$** (`2012.06479` Sec. 2.1).
   - **Explicitly marked as unpublished proprietary CAD**: Exact wall thicknesses and heights of the 4 silica cylinders, Ti inner housing, and Invar outer housing are not numerically tabulated in public MICROSCOPE publications.
2. **Added mass-budget Ti+Invar Model $\mathrm{C}_{\mathrm{thin}}$ alongside Models A, B, C, and D** and explicitly labeled **$M_s \lesssim 3\times 10^6\,\mathrm{GeV}$ as housing-model-dependent**:
   - **Model A** (bare flight TMs, SU $= 0.70\,\mathrm{kg}$): $\Delta Q_X^{\mathrm{SUEP}}(3\times 10^5) = 2.556\times 10^{-1}$, $\log_{10}\lambda_{\max}(10^{-16}, 3\times 10^5) = -39.06$.
   - **Model B** (silica + $10\,\mathrm{mm}$ Invar, no bus, SU $= 12.90\,\mathrm{kg}$): $\Delta Q_X^{\mathrm{SUEP}}(3\times 10^5) = 2.899\times 10^{-3}$ (proving the $280\,\mathrm{kg}$ bus alone accounts for $3.11\,\mathrm{dex}$ of suppression at $3\times 10^5\,\mathrm{GeV}$!).
   - **Model $\mathrm{C}_{\mathrm{thin}}$** ($3.5\,\mathrm{mm}$ Ti inner + $5.0\,\mathrm{mm}$ Invar outer housing, SU $= 7.74\,\mathrm{kg} \le 12.5\,\mathrm{kg}$, $+280\,\mathrm{kg}$ bus): $\Delta Q_X^{\mathrm{SUEP}}(3\times 10^5) = 4.435\times 10^{-6}$, $\log_{10}\lambda_{\max}(10^{-16}, 3\times 10^5) = -43.80$.
   - **Model C** ($10\,\mathrm{mm}$ Invar, SU $= 12.90\,\mathrm{kg}$, $+280\,\mathrm{kg}$ bus): $\Delta Q_X^{\mathrm{SUEP}}(3\times 10^5) = 2.226\times 10^{-6}$, $\log_{10}\lambda_{\max}(10^{-16}, 3\times 10^5) = -44.10$.
   - **Model D** ($20\,\mathrm{mm}$ Invar, SU $= 27.57\,\mathrm{kg} > 25\,\mathrm{kg}$ twin-SU total, $+450\,\mathrm{kg}$ compact bus): $\Delta Q_X^{\mathrm{SUEP}}(3\times 10^5) = 1.326\times 10^{-8}$, $\log_{10}\lambda_{\max}(10^{-16}, 3\times 10^5) = -46.33$ (**$2.225\,\mathrm{dex}$ below Model C** and **$2.524\,\mathrm{dex}$ below Model $\mathrm{C}_{\mathrm{thin}}$**).
   - Lower MICROSCOPE = LAGEOS-2 fit crossover at $\mu = 10^{-16}\,\mathrm{eV}$ shifts across housing models from $< 3\times 10^5\,\mathrm{GeV}$ (bare Model A) to $4.10\times 10^5$ ($\mathrm{C}_{\mathrm{thin}}$), $4.59\times 10^5$ (C), and $8.36\times 10^5\,\mathrm{GeV}$ (D).
   - For **$M_s \ge 10^7\,\mathrm{GeV}$**, all enclosed models ($\mathrm{C}_{\mathrm{thin}}$, C, D) converge to **$\le 0.018\,\mathrm{dex}$** ($0.008\,\mathrm{dex}$ at $3\times 10^7\,\mathrm{GeV}$), making the $M_s \ge 10^7\,\mathrm{GeV}$ contours housing-model-independent.

---

## Additional Precision & Citation Fixes
- **Author corrections verified from downloaded sources**: Corrected `T. M. de Graaf` $\to$ `W. M. de Graaf` (Welmoed Marit de Graaf, `2511.08448` / `881c-mqjr`) and `J. Dvorak, M. Obigane` $\to$ `A. Dvorak, K. Obigane` (`2606.03440`); noted `1711.02071` resolves to an unrelated asteroid paper while Burrage & Sakstein (2018) is `1709.09071`.
- **Sources hygiene**: Every entry in `## Sources` was downloaded and opened directly in this revision; unopened secondary citations from the previous draft were removed.
- **Code hygiene**: Fixed stale inline comments on `R_MIC`, `H_MIC`, `G_MIC` in `verify.py` (actual values `7093.77 km`, `722.77 km`, `7.9211 m/s^2`), added exact symmetry-breaking boundary guard `is_symmetry_broken`, and verified clean standalone execution (`exit 0`, runtime `43.20 s`).
