# Revision Log for PC-000156 (Addressing Reviewer Requests on Issue #11514)

**Proposed Revised Issue Title:**
`[PC-156] Solution: Upper-octant decomposition of the Dec 2026 global-fit CP-conservation split, non-Wilks S^1 asymptotics, cubic matter elimination, and primary-calibrated post-JUNO discovery map`
*(Replaces the withdrawn title claiming "Octant-switching explains the factor 4.5 split...")*

---

## Reviewer Request 1 — Fix $\Delta\chi^2_{\rm crit} = t_0 + t_0/(4\kappa^2)$ & Qualify Toy Feldman–Cousins Values

**Reviewer critique:**
> In Result 2 and Section 2.1 the threshold should read $\Delta\chi^2_{\rm crit} = t_0 + t_0/(4\kappa^2)$, not $t_0 + t_0/(2\kappa^2)$: your own probability correction $\sqrt{t}\,e^{-t/2}/(4\sqrt{2\pi}\,\kappa^2)$ divided by the density $e^{-t/2}/\sqrt{2\pi t}$ gives $t/(4\kappa^2)$, as your table ($9.100$ at $\kappa=5$, $9.023$ at $\kappa=10$) also shows; please also present the $0.80\sigma$ and $1.63\sigma$ Feldman–Cousins values as illustrative toy numbers rather than a recalibration of the global fits, since they depend on hand-set inputs (raising the octant penalty from $0.2$ to $2$ in your code gives about $0.65\sigma$ and $1.38\sigma$).

**Changes made:**
1. **Algebraic correction everywhere (`SOLUTION.md` Result 2, Which open part, Section 2.1, Verification; `verify.py` Pillar 2):**
   - Corrected $\Delta\chi^2_{\rm crit}(\alpha; \kappa) = t_0 + \frac{t_0}{2\kappa^2} + \mathcal{O}(\kappa^{-4})$ to **$\Delta\chi^2_{\rm crit}(\alpha; \kappa) = t_0 + \frac{t_0}{4\kappa^2} + \mathcal{O}(\kappa^{-4})$**, explicitly writing out the division $[\sqrt{t_0}e^{-t_0/2}/(4\sqrt{2\pi}\,\kappa^2)] / [e^{-t_0/2}/\sqrt{2\pi t_0}] = t_0/(4\kappa^2)$.
   - Added an asymptotic $3\sigma$ column ($9 + 9/(4\kappa^2)$) to the Section 2.1 table ($9.090$ vs exact $9.100$ at $\kappa=5$; $9.023$ vs exact $9.023$ at $\kappa=10$) and added explicit numerical assertions in `verify.py` checking $\Delta\chi^2_{\rm crit} - t_0$ against $t_0/(4\kappa^2)$ across $t_0 \in \{1, 4, 9\}$ and $\kappa \in \{10, 20, 40\}$:
     - $t_0=9, \kappa=10$: exact shift $0.023028$ vs $t_0/(4\kappa^2) = 0.022500$ ($2.35\%$ rel diff; old $t_0/(2\kappa^2) = 0.045000$ was off by $2\times$).
     - $t_0=9, \kappa=20$: exact shift $0.005657$ vs $0.005625$ ($0.57\%$ rel diff).
     - $t_0=9, \kappa=40$: exact shift $0.001408$ vs $0.001406$ ($0.14\%$ rel diff).
2. **Illustrative toy-model qualification & sensitivity sweep (`SOLUTION.md` Result 2, Section 2.2; `verify.py` Pillar 2):**
   - Explicitly reframed Section 2.2 as an **illustrative two-branch Gaussian toy-model sensitivity study** (and explicitly stated it is *not* a full Feldman–Cousins recalibration of the published global fits).
   - Updated the Bari test value from `1.9024` to the exact Table 1.1 value `1.890` (NuFIT `0.416` unchanged) and added a full 10-configuration sweep over $\Delta\chi^2_{\rm oct} \in \{0.0, 0.2, 0.5, 1.0, 2.0\}$ and $\Delta s \in \{0.5, 1.0, 1.5\}$:
     - $\Delta\chi^2_{\rm oct} = 0.2, \Delta s = 1.0$: crits $[0.585, 1.930, 3.056, 7.550]$, illustrative $Z(0.416) = 0.80\sigma$, $Z(1.890) = 1.63\sigma$.
     - $\Delta\chi^2_{\rm oct} = 0.5, \Delta s = 1.0$: crits $[0.698, 1.910, 3.021, 7.550]$, illustrative $Z = 0.67\sigma, 1.64\sigma$.
     - $\Delta\chi^2_{\rm oct} = 1.0, \Delta s = 1.0$: crits $[0.946, 2.011, 3.070, 7.553]$, illustrative $Z = 0.65\sigma, 1.59\sigma$.
     - **$\Delta\chi^2_{\rm oct} = 2.0, \Delta s = 1.0$:** crits $[0.988, 2.498, 3.414, 7.643]$, illustrative **$Z(0.416) = 0.65\sigma$, $Z(1.890) = 1.38\sigma$** (confirming the reviewer's check and recovering Wilks' $0.64\sigma / 1.37\sigma$).

---

## Reviewer Request 2 — Fix DUNE Normalization & Audit All Experiments' Rates and Backgrounds

**Reviewer critique:**
> Please fix the DUNE normalization in `verify.py`, which uses $2200$ neutrino-mode and $1100$ antineutrino-mode signal events, whereas Table 6 of `arXiv:2006.16043` (normal ordering, $\delta=-\pi/2$) scaled from $336$ to $624\text{ kt}\cdot\text{MW}\cdot\text{yr}$ gives about $2620$ and $480$; rerunning your code with these rates lowers DUNE at $213.5^\circ$ from $5.02\sigma$ to $4.20\sigma$, its $5\sigma$ coverage from $66\%$ to $60\%$, and HK+DUNE at $194^\circ$ from $3.02\sigma$ to $2.77\sigma$ (no longer above $3\sigma$), so Section 4 and its conclusions need updating, ideally after checking the backgrounds and other experiments' rates too.

**Changes made:**
1. **Isolated diagnostic check reproduced in `verify.py` (Block 4B):**
   - Verified directly on the legacy builder that changing only DUNE's `(2200, 1100)` to `(2620, 480)` reproduces the reviewer's exact diagnostic numbers: DUNE $Z(213.5^\circ): 5.02\sigma \to \mathbf{4.20\sigma}$, DUNE $f_{5\sigma}: 66.2\% \to \mathbf{60.0\%}$, HK+DUNE $Z(194^\circ): 3.02\sigma \to \mathbf{2.77\sigma}$.
2. **Full primary-table audit of ALL FIVE experiments (signal, wrong-sign, backgrounds, reference parameters, systematics):**
   - Replaced ad-hoc normalizations with component-by-component calibration (`make_exp_calibrated`) directly to primary published tables at each paper's exact reference oscillation parameters:
     - **DUNE** (`arXiv:2006.16043` Tables 5, 6, 8; $L=1285\text{ km}, \rho=2.848$, scaled $336 \to 624\text{ kt}\cdot\text{MW}\cdot\text{yr}$): FHC `2200` + `450` bkg $\to$ **`2590.7` RS + `26.0` WS (`2616.7` osc) + `672.3` bkg**; RHC `1100` + `350` bkg $\to$ **`304.6` RS + `176.4` WS (`481.0` osc, $36.7\%$ WS dilution) + `401.1` bkg** (at Table 8 $s_{23}^2=0.580$). Validated to **$2.16\%$ RMS** across all 8 Table 6 NO/IO rates and against all five Table 11 CPV milestones (`3.08σ` vs `3.0σ` at `100`, `52.8%` vs `50%` at `197`, `4.83σ` vs `5.0σ` at `334`, `49.3%` vs `50%` at `646`, `75.4%` vs `75%` at `936` kt·MW·yr). Also added 15-yr (`1104 kt·MW·yr`) DUNE row.
     - **Hyper-K** (`arXiv:2505.15019` Tables 1–3; $27\times 10^{21}$ POT, 1:3 FHC:RHC): FHC `2100` + `500` bkg $\to$ **`2262.8` RS + `11.9` WS + `510.6` bkg**; RHC `1200` + `500` bkg $\to$ **`793.2` RS + `229.2` WS + `520.3` bkg**; $\sigma_{\rm ratio} = 2.7\%$. Validated against Sec. 4 known-MO benchmark (`76.9%` / `59.7%` vs `~80%` / `~60%`).
     - **ESS$\nu$SB-360** (`arXiv:2206.01208` CDR Tables 7.1–7.2; $5+5\text{ yr}$ at $\delta=0^\circ$): FHC `550` + `160` bkg $\to$ **`2893.1` RS + `9.7` WS + `1300.7` bkg**; RHC `350` + `140` bkg $\to$ **`505.9` RS + `32.4` WS + `164.5` bkg**; $5\%$ uncorrelated norm syst. Validated against CDR Sec. 7.3 (`71.2%` vs published `71%` at $5\sigma$).
     - **T2K** (`arXiv:2611.32106` Tables 1, 3): FHC `95` + `22` $\to$ **`100.1` RS + `0.5` WS + `22.6` bkg** (`123.2` tot at A22 $-\pi/2$); RHC `14` + `7` $\to$ **`9.0` RS + `2.6` WS + `5.9` bkg** (`17.6` tot). Validated across all four $\delta_{\rm CP}\in\{-\pi/2, 0, \pi/2, \pi\}$ Table 3 rows.
     - **NOvA** (`arXiv:2509.04361` Table 2): FHC `130` + `45` $\to$ **`128.7` RS + `1.9` WS + `60.6` bkg**; RHC `40` + `22` $\to$ **`18.9` RS + `2.1` WS + `10.1` bkg** (at NOvA NO BF $0.87\pi$).
3. **Old vs Intermediate vs Final Pillar 4 Numbers (Dec 2026 NO, $s_{23}^2 = 0.480$, $3\%$ $\rho$ unless noted):**

| Metric | Old (#11514) | Isolated DUNE 2620/480 | Final Primary-Calibrated |
|---|---:|---:|---:|
| HK alone $(f_{3\sigma}, f_{5\sigma})$ | $(56.2\%, 34.9\%)$ | — | **$(59.2\%, 36.5\%)$** |
| HK+JUNO $(f_{3\sigma}, f_{5\sigma})$ | $(76.7\%, 59.7\%)$ | — | **$(78.1\%, 61.9\%)$** |
| DUNE 10-yr $(f_{3\sigma}, f_{5\sigma})$ ($3\%$) | $(80.1\%, 66.2\%)$ | $(77.1\%, 60.0\%)$ | **$(72.4\%, 51.0\%)$** |
| DUNE 10-yr $Z(211^\circ / 213.5^\circ)$ ($3\%$) | $4.70\sigma / 5.02\sigma$ | $3.94\sigma / 4.20\sigma$ | **$3.18\sigma / 3.39\sigma$** |
| DUNE 10-yr $Z(213.5^\circ)$ ($0\% / 10\%$) | $5.16\sigma / 4.46\sigma$ | — | **$3.45\sigma / 3.10\sigma$** |
| DUNE 15-yr ($1104$) $Z(211^\circ / 213.5^\circ)$ | — | — | **$4.00\sigma / 4.27\sigma$** |
| ESS$\nu$SB-360 $(f_{3\sigma}, f_{5\sigma})$ | $(82.8\%, 70.7\%)$ | — | **$(84.0\%, 72.9\%)$** |
| HK+DUNE 10-yr $(f_{3\sigma}, f_{5\sigma})$ | $(85.3\%, 74.7\%)$ | $(84.2\%, 72.8\%)$ | **$(83.3\%, 71.1\%)$** |
| HK+DUNE 10-yr $Z(194^\circ)$ ($s_{23}^2=0.480$ / $0.546$) | $3.02\sigma$ / — | $2.77\sigma$ / — | **$2.61\sigma$ / $2.50\sigma$** *(below $3\sigma$!)* |
| HK+DUNE 10-yr $Z(207^\circ / 211^\circ / 213.5^\circ)$ | $5.56\sigma / 6.27\sigma / 6.70\sigma$ | $5.09\sigma / 5.75\sigma / 6.14\sigma$ | **$4.81\sigma / 5.44\sigma / 5.81\sigma$** |
| HK+DUNE+ESS$\nu$SB $Z(194^\circ)$ ($0.480$ / $0.546$) | $4.19\sigma$ / — | — | **$4.04\sigma$ / $3.88\sigma$** |

4. **Updated Section 4, Result 4, and Section 3.4 conclusions:** Removed every claim that DUNE 10-yr reaches $5\sigma$ at $213.5^\circ$, that HK+DUNE reaches $5\sigma$ at $207^\circ$, or that HK+DUNE reaches $3\sigma$ at $194^\circ$; updated the Section 3.4 cross-reference to match the revised DUNE density-sensitivity numbers ($52.1\% \to 45.8\%$ $5\sigma$ coverage; $3.24\sigma \to 2.90\sigma$ at $211^\circ$).

---

## Reviewer Request 3 — Withdraw "Octant-Switching Explains the Split" Claim & Explain Why the Upper Octant Is Penalized Differently

**Reviewer critique:**
> Please restate the headline claim (including the title) that octant switching explains the factor $4.5$ split between NuFIT 7.0 and Bari 2026: by your own table the $\delta=\pi$ minimum lies in the upper octant in both fits, and the disagreement ($0.416$ versus $1.890$) is exactly that upper-octant value, so restricting to the lower octant removes the quantity that differs instead of explaining it; either show why the two analyses penalize the upper octant differently, or claim only that the split is located there.

**Changes made:**
1. **Complete withdrawal of the "octant-switching explains" claim (`SOLUTION.md` Result 1, Which open part, Section 1.1, Verification, Comparison with known results, plus revised issue title above):**
   - Explicitly stated that in **both** NuFIT 7.0 (`0.416` at $s_{23}^2 = 0.545$) and Bari 2026 (`1.890` at $s_{23}^2 = 0.5265$), the $\delta_{\rm CP} = \pi$ minimum lies in the **upper octant**, so conditioning on the lower octant (`2.343` vs `2.363`, difference `0.020`) **locates** the entire $4.54\times$ ($1.474$-unit) split in the upper octant rather than explaining it by octant switching.
2. **Exact quantitative upper-octant decomposition & primary-source dataset attribution (`SOLUTION.md` Result 1, Section 1.1; `verify.py` Pillar 1B):**
   - Added the exact additive decomposition $\Delta\chi^2_{\rm NO}(s_{23}^2, \pi) = \Delta\chi^2_{\rm 1D}(s_{23}^2) + \Delta\chi^2_{\rm CP}(\pi \mid s_{23}^2)$ across all four official 2D grids (both atmospheric-off `NuFIT TBoff` & `Bari SolRea+JUNO+AC` and atmospheric-on `NuFIT TByes` & `Bari ALL`):
     - **NuFIT 7.0 `TBoff` (IC23 only):** barrier $\Delta\chi^2_{\rm 1D}(0.515) = 0.970$; at $s_{23}^2 = 0.545$: $0.284\text{ (1D)} + 0.058\text{ (CP)} = 0.342$ ($\delta_{\rm bf}=184.5^\circ$).
     - **NuFIT 7.0 `TByes` (+SK/IC24/ORCA):** barrier $\Delta\chi^2_{\rm 1D}(0.515) = 1.071$; at $s_{23}^2 = 0.545$: $0.204\text{ (1D)} + 0.212\text{ (CP)} = \mathbf{0.416}$ ($\delta_{\rm bf}=189.0^\circ$).
     - **Bari `SolRea+JUNO+AC` (no Atmos):** monotonic $\Delta\chi^2_{\rm 1D}(0.515) = 0.467$; at $s_{23}^2 = 0.545$: $1.062\text{ (1D)} + 0.533\text{ (CP)} = 1.594$ ($\delta_{\rm bf}=195.3^\circ$); $\delta=\pi$ min at $s_{23}^2=0.5360$: $0.737 + 0.703 = 1.440$.
     - **Bari 2026 `ALL` (+SK/IC24/ORCA-6):** monotonic $\Delta\chi^2_{\rm 1D}(0.515) = 0.298$; at $s_{23}^2 = 0.545$: $1.543\text{ (1D)} + 0.938\text{ (CP)} = 2.481$ ($\delta_{\rm bf}=200.3^\circ$); $\delta=\pi$ min shifted inward to $s_{23}^2 = 0.5265$: $0.541\text{ (1D)} + 1.349\text{ (CP)} = \mathbf{1.890}$ ($\delta_{\rm bf}=204.0^\circ$).
   - Matched both numerical terms at $s_{23}^2 = 0.545$ ($+1.338$ in 1D $\theta_{23}$ penalty, $+0.726$ in fixed-$s_{23}^2$ CP penalty, $+2.065$ total) directly to the documented dataset differences in `arXiv:2612.27390`, `arXiv:2612.34662`, and `arXiv:2612.18488`:
     1. **MINOS/MINOS+ non-maximality barrier:** NuFIT 7.0 and Valencia 2026 upgraded to MINOS/MINOS+ $16.36\times 10^{20}$ POT (`MINOS:2017cae`, disfavoring $\sin^2\theta_{23}=0.5$ by $\Delta\chi^2 \approx 6.6$ with reactors, creating the $s_{23}^2=0.515$ barrier and deep $s_{23}^2=0.545$ UO well already in `TBoff`), whereas Bari 2026 explicitly kept weaker MINOS 2014 constraints (`MINOS:2014rjg`), giving a monotonic rise through $s_{23}^2=0.545$.
     2. **Accelerator appearance updates + atmospheric pull:** Already before atmospheric tables (`Bari AC` vs `NuFIT TBoff`), Bari's updated T2K 2026 Gd (`arXiv:2611.32106`) + NOvA 2026 inputs produce a $+0.475$ larger fixed-$s_{23}^2$ CP penalty at $s_{23}^2=0.545$ ($0.533$ vs $0.058$, shallower ridge $-262.9^\circ$ vs $-344.8^\circ/s_{23}^2$); adding atmospheric tables adds $+0.481$ (1D) and $+0.406$ (CP) in Bari `ALL - AC` (SK I–V + IC24 + public ORCA-6) versus $-0.079$ (1D) and $+0.154$ (CP) in NuFIT `TByes - TBoff` (replacing IC23 with SK I–V + IC24 + private ORCA 1.4 Mton-yr).

---

## Additional Audit Fixes

- **Prior submissions audit (`SOLUTION.md` Comparison with known results):** Updated the GitHub audit to document accepted PC-156 issue `#11182` (accepted 2026-12-28) and `#11514` (previously reported as 0 prior submissions before `#11182` was listed).
- **Sources hygiene (`SOLUTION.md` Sources):** Removed `arXiv:2611.08690` (not opened in this revision) and added all primary experimental calibration papers opened and read (`arXiv:2006.16043`, `arXiv:2505.15019`, `arXiv:1805.04163`, `arXiv:2206.01208`, `arXiv:2509.04361`, `arXiv:2303.03222`).
- **IO $\Delta m^2_{31}$ prior alignment (`verify.py` Pillar 4):** Ensured unknown-MO fits anchor IO to `PARS_IO["dm31"]` (`-2.431e-3 eV^2`, NuFIT 7.0 Table 1) and `DUNE_REF_IO["dm31"]` (`-2.438e-3 eV^2`, DUNE Table 8).
