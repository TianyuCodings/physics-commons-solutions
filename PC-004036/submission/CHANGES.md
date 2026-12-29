# Revision Summary for PC-004036 (Issue #11918)

This revision addresses all three reviewer requests from Issue #11918 quantitatively and updates both `/workspace/submission/PC-004036/SOLUTION.md` and `/workspace/submission/PC-004036/verify.py`.

---

## Request 1 — Off-Nuclear Census, Zou et al. Fit Quality, BH Mass Tracking, $\xi_{\rm sink,\min}$ Sensitivity, and Globular-Cluster IMBHs

> **Reviewer request:** *"The off-nuclear census needs repair or withdrawal: your merger model misses the Zou et al. occupation curve (wet_aligned, escape factor 0.4: 0.38 vs 0.22 at log M* = 8 and 0.61 vs 0.87 at 10; RMS about 0.10-0.22 across your seven variants), it tracks no black-hole mass (so the counts are not a 10^2-10^5 Msun census), and refitting with xi_sink_min = 0.03 or 0.3 instead of 0.1 moves the off-to-nuclear ratio from about 15 to about 6 or 138, so please report the fit, fix these points and state that globular-cluster IMBHs are not included, or withdraw the census, the 10-18x ratio and the conclusions that rest on them."*

### Changes Made
- **Full withdrawal of the 1D merger-ODE off-nuclear census and every dependent claim:**
  - Removed the previous off-nuclear census numbers ($n_{\rm wand,DF} = 0.33\text{--}0.56\,\mathrm{cMpc}^{-3}$, $n_{\rm wand,rec} = (2.1\text{--}3.4)\times 10^{-2}\,\mathrm{cMpc}^{-3}$, $n_{\rm ej} = (0.28\text{--}1.30)\times 10^{-2}\,\mathrm{cMpc}^{-3}$), the $10\text{--}18\times$ off-to-nuclear ratio, the $5.5\text{--}7.9$ Milky-Way wanderer comparison against Romulus25/ASTRID, the poorly fitted master-equation seed densities ($n_{\rm seed} = 0.25\text{--}0.56\,\mathrm{cMpc}^{-3}$), and the master-equation Pop III grown-seed fractions ($0.54\%\text{--}0.97\%$) from `## Result`, the Feasibility Matrix, `## Claim`, `## Derivation` (Part II.C), and `## Comparison with known results`.
  - Added an explicit quantitative withdrawal audit in **`## Derivation` (Part II.C)** and **`verify.py` (`run_part2` section `[C]`)** reporting:
    1. The Zou et al. (2025) misfit across all seven $(\eta_{\rm esc}, \text{spin})$ variants: $\mathrm{RMS} = 0.096\text{--}0.219$ (specifically $0.378$ vs. $0.219$ at $\log M_\star = 8$ and $0.614$ vs. $0.870$ at $\log M_\star = 10$ for `wet_aligned`, $\eta_{\rm esc}=0.4$, $\mathrm{RMS}=0.144$);
    2. The absence of black-hole mass tracking (so counts do not isolate $10^2\text{--}10^5\,M_\odot$);
    3. The $25\times$ swing across $\xi_{\rm sink,\min} \in [0.03, 0.30]$ (and $35\times$ across $[0.01, 0.30]$): $\mathrm{off/cen} = 3.9\times$ ($\xi_{\rm sink,\min}=0.01$), $5.6\times$ ($0.03$), $15.1\times$ ($0.10$), $37.6\times$ ($0.20$), and $137.6\times$ ($0.30$);
    4. The explicit omission of globular-cluster IMBHs (and dissolved-cluster wanderers), noting the published empirical bracket of Greene, Strader & Ho (2020, `arXiv:1911.09678`, Sec. 2.4.1: $\sim 0.06\text{--}0.3\,\mathrm{cMpc}^{-3}$ from disrupted satellites plus $\sim 0.31\,\mathrm{cMpc}^{-3}$ if $10\%$ of massive GCs $>10^6\,M_\odot$ retain IMBHs).
- **Retention and strengthening of the two $\xi_{\rm sink,\min}$-independent Part II results:**
  - **Pure-EPS progenitor-consumption lower bounds (`Part II.A`):** Updated against Zou et al. (2025)'s Fig. 6 pointwise median and 2.3rd-percentile curve ($\mathrm{RMS} = 0.029\text{--}0.043$ for $z_s = 10\text{--}15$ ACHs; $2\sigma$ zero-recoil floor $n_{\rm seed} \ge 0.123\text{--}0.221\,\mathrm{cMpc}^{-3}$, conservative $0.114\text{--}0.206\,\mathrm{cMpc}^{-3}$; Pop III $2\sigma$ floor $f_{\rm grow} \ge 0.46\%$).
  - **Recoil-Reseeding Floor Theorem (`Part II.B`):** Now verified numerically in `verify.py` (`run_part2` `[B]`) across **all** $\xi_{\rm sink,\min} \in \{0.03, 0.10, 0.30\}$, $\eta_{\rm esc} \in \{0.4, 1.0\}$, and all three spin regimes ($f_{\rm cen} > 0.50$ everywhere; `dry_iso` gives $f_{\rm cen}(10^{11}\,M_\odot) = 0.572\text{--}0.900 < 0.93$ everywhere), with explicit scope statement distinguishing binary-coalescence GW recoil from non-recoil tidal/dynamical displacement in shallow dwarfs (e.g., ASTRID `arXiv:2607.09853`) and three-body slingshots.

| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| 1D ODE off-nuclear census ($n_{\rm wand,DF}, n_{\rm wand,rec}, n_{\rm ej}$) | $0.33\text{--}0.56$, $(2.1\text{--}3.4)\times 10^{-2}$, $(0.28\text{--}1.30)\times 10^{-2}\,\mathrm{cMpc}^{-3}$ | **Withdrawn** (audit in Part II.C) |
| Off-to-nuclear ratio | $10\text{--}18\times$ | **Withdrawn** ($5.6\times\text{--}137.6\times$ across $\xi_{\rm sink,\min}=0.03\text{--}0.30$) |
| Master-equation inverted $n_{\rm seed}$ / Pop III $f_{\rm grow}$ | $0.25\text{--}0.56\,\mathrm{cMpc}^{-3}$ / $0.54\%\text{--}0.97\%$ | **Withdrawn**; replaced solely by pure-EPS zero-recoil lower bounds ($\ge 0.123\text{--}0.221\,\mathrm{cMpc}^{-3}$ / $\ge 0.46\%$) |

---

## Request 2 — $z = 8 \to 5$ Soltan Continuity Analysis, Break-Even $\mathrm{BHAD}(5)/\mathrm{BHAD}(8)$ Ratio, and Measured BHAD($z$) Baselines

> **Reviewer request:** *"The z = 8 to 5 Soltan result depends on an assumed BHAD(5)/BHAD(8) = 10, and with your own inputs the deficit disappears at a ratio of about 50 (eta_LRD = 0.1) to 80 (eta_LRD = 1), so please either base the accretion history on measurements with their uncertainties or present it as a conditional scenario rather than proof of obscured, inefficient or heavy-seed growth."*

### Changes Made
- **Reframed completely as a conditional continuity constraint** (never "proof") in `## Result` (Item 3), `## Derivation` (Part III.C & Table 3), `## Claim`, and `## Comparison with known results`.
- **Explicit break-even calculation (`verify.py` `run_part3` `[C]`):**
  - Anchored to Taylor et al. (2026)'s measured $\mathrm{BHAD}(z\sim 8) = 4.8^{+5.8}_{-2.6}\times 10^{-7}\,M_\odot\,\mathrm{yr}^{-1}\,\mathrm{cMpc}^{-3}$ ($\epsilon_r = 0.1$) over $\Delta t(8\to 5) = 532.1\,\mathrm{Myr}$, the deficit vanishes ($f_{\rm duty}=1, \epsilon_r=0.1$) at **$R_{\rm eq} = 50.2$** ($\mathrm{BHAD}(5) = 2.41\times 10^{-5}$) for $\eta_{\rm LRD}=0.1$ and **$R_{\rm eq} = 78.7$** ($\mathrm{BHAD}(5) = 3.78\times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}\,\mathrm{cMpc}^{-3}$) for $\eta_{\rm LRD}=1.0$.
  - Propagated full $1\sigma$ uncertainties on both $\mathrm{BHAD}(z\sim 8)$ and $\Delta\rho_{\rm act}(8\to 5)$ ($4,546^{+1,039}_{-864}$ for $\eta_{\rm LRD}=1$; $3,208^{+731}_{-628}\,M_\odot\,\mathrm{cMpc}^{-3}$ for $\eta_{\rm LRD}=0.1$), yielding joint $1\sigma$ break-even intervals $R_{\rm eq} \in [12.6, 174.7]$ ($\eta_{\rm LRD}=0.1$) and $[20.8, 267.7]$ ($\eta_{\rm LRD}=1.0$), plus sensitivity to $\Delta t(8.25\to 4.75) = 634.6\,\mathrm{Myr}$ ($R_{\rm eq} = 39.8\text{--}62.8$).
- **Anchored directly to four published observational BHAD($z$) measurements with uncertainties (Table 3):**
  1. **Shen et al. (2020, `arXiv:2001.02696`, Table 4 Global Fits A & B):** numerical integration gives $\int_8^5 \mathrm{BHAD}\,dt = 1,414$ (Fit A) and $694\,M_\odot\,\mathrm{cMpc}^{-3}$ (Fit B) ($2.27\text{--}6.55/f_{\rm duty}\times$ below $\Delta\rho_{\rm act}$).
  2. **Deep X-ray surveys at $z=5$ (Pouliasis et al. 2024 `arXiv:2401.13515` PDE & Aird et al. 2015 `arXiv:1503.01120`)** linked to Taylor et al. (2026) $z\sim 8$: $\int_8^5 \mathrm{BHAD}\,dt = 531\,[291, 953]$ and $651\,[324, 1266]\,M_\odot\,\mathrm{cMpc}^{-3}$ ($4.93\text{--}8.55/f_{\rm duty}\times$ below $\Delta\rho_{\rm act}$).
  3. **Umeda et al. (2026, `arXiv:2512.04208`) BHE-LRDs** ($z\sim 8, 6$ extrapolated to $z=5$): $\int_8^5 \mathrm{BHAD}\,dt = 1,596\,[1114, 2286]\,M_\odot\,\mathrm{cMpc}^{-3}$ ($2.01\text{--}2.85/f_{\rm duty}\times$ below $\Delta\rho_{\rm act}$).
  4. **Yang et al. (2023, `arXiv:2303.11736`) JWST/MIRI obscured AGN ($N_H \gtrsim 2\times 10^{24}\,\mathrm{cm}^{-2}$) at $z=4\text{--}5$** ($\mathrm{BHAD}_{\rm MIRI} = 3.59^{+1.24}_{-1.27}\times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}\,\mathrm{cMpc}^{-3}$): linked to Taylor et al. (2026) $z\sim 8$ gives $R_{\rm BHAD} = 74.8$ and $\int_8^5 \mathrm{BHAD}\,dt = 4,368\,[2625, 6582]\,M_\odot\,\mathrm{cMpc}^{-3}$, **closing the $z=8\to 5$ continuity budget at standard $\epsilon_r = 0.1$** ($\Delta\rho_{\rm act}/\int\mathrm{BHAD}\,dt = 0.73\text{--}1.04$).

| Quantity | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Framing of $z=8\to 5$ Soltan test | Presented at fixed $R_{\rm BHAD}=10$ as "proving" obscured/inefficient/heavy-seed growth | **Conditional continuity analysis** anchored to 4 published BHAD($z$) histories + explicit break-even ratios |
| Break-even $R_{\rm eq} = \mathrm{BHAD}(5)/\mathrm{BHAD}(8)$ | Not reported | **$50.2$** ($\eta_{\rm LRD}=0.1$, joint $1\sigma$: $[12.6, 174.7]$) to **$78.7$** ($\eta_{\rm LRD}=1.0$, $[20.8, 267.7]$) |
| Published BHAD($z$) integrals ($\int_8^5 \mathrm{BHAD}\,dt$, $\epsilon_r=0.1$) | None (only assumed $R=1,5,10,20$) | Shen+20 ($694\text{--}1,414$), X-ray ($531\text{--}651$), Umeda+26 BHE ($1,596$), Yang+23 MIRI ($4,368\,M_\odot\,\mathrm{cMpc}^{-3}$, closes budget) |

---

## Request 3 — Nuclear IMBH Abundance: Occupation-Fraction Uncertainty, Low-Mass Extrapolation Fraction, and Model-Extrapolation Framing

> **Reviewer request:** *"The headline nuclear range (1.7-2.9)e-2 cMpc^-3 reflects only the choice of mass scaling: shifting the Zou half-occupation mass by its quoted +0.2/-0.4 dex gives about (1.5-3.9)e-2, and counting only galaxies above 10^8 rather than 10^6 Msun gives about (0.6-1.1)e-2, so please include the occupation-fraction uncertainty in the quoted range, state how much of the total rests on extrapolating to low-mass galaxies, and describe the number as a model extrapolation."*

### Changes Made
- **Explicitly framed as a model extrapolation** throughout `## Result` (Item 1), `## Claim`, `## Derivation` (Part I & Table 1), and `## Comparison with known results`, noting that Zou et al. (2025)'s 50MGC sample is mass-complete for $M_\star > 10^8\,M_\odot$ (with only 3 detections down to $10^{7.1}\,M_\odot$ and zero data below $10^7\,M_\odot$) and Driver et al. (2022)'s GAMA DR4 GSMF stops at $10^{6.75}\,M_\odot$.
- **Propagated full Zou et al. (2025) occupation-fraction uncertainties** in `verify.py` (`run_part1`) under **both** methods:
  1. Shifting $\log M_{\star,1/2}$ by Zou et al. (2025)'s quoted $+0.2/-0.4\,\mathrm{dex}$ at fixed shape $(\delta, \theta)$;
  2. Using Zou et al. (2025)'s pointwise MCMC 16th–84th percentile posterior curves (Table 2 & Fig. 6), which also propagate low-mass slope $\theta$ uncertainty and reproduce Table 2 at $\log M_\star = 7.0$ ($0.046, 0.106, 0.218$) and both published bin intervals ($33^{+13}_{-9}\%$, $66^{+8}_{-7}\%$).
- **Separated directly constrained ($M_\star \ge 10^8\,M_\odot$) from extrapolated ($M_\star \ge 10^6\,M_\odot$) budgets and reported explicit extrapolated fractions** (total and decade-by-decade, for both $n$ and $\rho$):

| Quantity ($10^2\text{--}10^5\,M_\odot$, 4 scalings) | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Directly constrained $n_{\rm IMBH,nuc}(M_\star \ge 10^8)$ | Not reported | **$(0.48\text{--}1.57)\times 10^{-2}\,\mathrm{cMpc}^{-3}$** [full Zou+25 $16\text{--}84\%$; median $(0.66\text{--}1.20)\times 10^{-2}$, parametric median $(0.61\text{--}1.12)\times 10^{-2}$, $\Delta\log M_{1/2}$ shift $(0.52\text{--}1.50)\times 10^{-2}$] |
| Extrapolated $n_{\rm IMBH,nuc}(M_\star \ge 10^6)$ | $(1.72\text{--}2.86)\times 10^{-2}\,\mathrm{cMpc}^{-3}$ (scaling only) | **$(1.28\text{--}5.88)\times 10^{-2}\,\mathrm{cMpc}^{-3}$** [full Zou+25 $16\text{--}84\%$; **$(1.47\text{--}3.92)\times 10^{-2}$** under $\Delta\log M_{\star,1/2}={}^{+0.2}_{-0.4}\,\mathrm{dex}$; 3 limit-aware full $1\sigma$: $(1.28\text{--}3.82)\times 10^{-2}$] |
| Extrapolated $\rho_{\rm IMBH,nuc}(M_\star \ge 10^6)$ | $182\text{--}313\,M_\odot\,\mathrm{cMpc}^{-3}$ (scaling only) | **$156\text{--}513\,M_\odot\,\mathrm{cMpc}^{-3}$** [full Zou+25 $16\text{--}84\%$; $158\text{--}426$ under $\Delta\log M_{1/2}$ shift; $M_\star \ge 10^8$: $153\text{--}276\,M_\odot\,\mathrm{cMpc}^{-3}$] |
| Fraction from extrapolating $M_\star < 10^8\,M_\odot$ | Not reported | **$35.7\%\text{--}78.8\%$** of $n$ ($68.5\text{--}98.3\%$ in $10^2\text{--}10^3$, $18.1\text{--}83.5\%$ in $10^3\text{--}10^4$, $1.2\text{--}41.8\%$ in $10^4\text{--}10^5\,M_\odot$; $1.6\text{--}35.3\%$ from $<10^7\,M_\odot$); **$2.9\%\text{--}39.4\%$** of $\rho$ |

---

## Additional Primary-Source Accuracy Corrections

During our full literature re-verification (`/workspace/work/PC-004036/literature.md`), we also corrected minor reference/uncertainty items:
1. **Corrected table and equation labels** verified directly against primary arXiv sources: Driver et al. (2022) **Table 7** and **Table 9** (previously cited as Tables 2 and 3), Greene, Strader & Ho (2020) **Supplemental Table 9** (previously cited as Supplemental Table 6), and Zou et al. (2025) **Eq. (42)** (previously cited as Eq. 21).
2. **Propagated Zou et al. (2025) $1\sigma$ uncertainties downstream:** updated Part III.B's $z\sim 5.7 \to 0$ GLIMPSE vs. Zou+25 ratio (including Fei et al. 2025 Table 3 $\pm 50\%$ statistical uncertainty and Zou+25 $1\sigma$ occupation uncertainty) and Part IV.A's LVK Waste-to-Seed dwarf-fraction cap using $n_{\rm occ,dwarf} = 1.66^{+0.44}_{-0.34}\times 10^7\,\mathrm{Gpc}^{-3}$ ($2.23\%\,[1.76\text{--}2.80\%]$ to $5.56\%\,[4.39\text{--}7.00\%]$ at $v_{\rm esc} = 200\,\mathrm{km\,s^{-1}}$).
3. **Added $z_{\rm form}=30$ sensitivity check** in Part III.A confirming QSO1a still requires $\langle f_d\lambda_{\rm Edd}\rangle \ge 1.00$ for $10^2\,M_\odot$ thin-disk seeds even if formed at $z=30$ ($t=98.7\,\mathrm{Myr}$).
4. **Cleaned citation list:** `## Sources` contains exclusively the 32 papers directly opened and verified from arXiv during this revision.
