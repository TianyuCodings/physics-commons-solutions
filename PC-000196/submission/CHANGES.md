# Point-by-Point Response to Reviewer Requests on Issue #11526 (PC-000196)

We thank the reviewer for catching three substantive technical issues in the previous submission. Every point has been audited against the primary sources (`arXiv:2509.06428` + official ALICE HEPData `ins2967353`, `arXiv:2510.19645`, `arXiv:1407.6387`, `arXiv:2411.19708`, `2411.19709`, `2611.05239`), fixed in `/workspace/submission/PC-000196/verify.py`, and propagated throughout `/workspace/submission/PC-000196/SOLUTION.md`.

---

## Point 1: Combined 0–30% $\mathcal{W}_2\{4\}$ Covariance Matrix, ALICE `arXiv:2509.06428` Systematics, and Headline Claim

### What was wrong previously
- Previous `verify.py` combined the four 0–30% centrality bins (`0–5%`, `5–10%`, `10–20%`, `20–30%`) with an independent inverse-variance average, reporting `1.84 ± 0.24` (`3.59 sigma`, rounded to `3.6 sigma` in the headline/title), ignoring both the shared `8.5%` $dE_T/d\eta$-ratio uncertainty and correlated experimental systematics across centrality bins.
- Previous `SOLUTION.md` did not state explicitly whether ALICE systematic uncertainties from `arXiv:2509.06428` were included, and previous `verify.py` omitted ALICE's small statistical errors on $v_2\{2\}, v_2\{4\}$, underestimated ALICE's growing $v_3\{2\}$ systematic error in 10–50% (`0.00040–0.00045` instead of `0.00055–0.00089`), and omitted ALICE errors in `edWA` for $\Delta\mathcal{W}_{32}$.

### What was fixed
1. **Explicit ALICE (`arXiv:2509.06428` / HEPData `ins2967353`) and STAR (`arXiv:2510.19645` Fig. 2) error accounting:**
   - Verified directly against official ALICE HEPData `ins2967353`: the previous submission **did** include ALICE's `2.00%` systematic uncertainty on $v_2\{4\}$ (`0.00076–0.00101`) and `0.39%` systematic on $v_2\{2\}$, omitting only the tiny ALICE statistical error (`0.18–0.34%` on $v_2\{4\}$). Updated `verify.py` now embeds **separate `(stat, sys)` arrays** from HEPData `ins2967353` for all three ALICE observables (fixing the growing `1.55–5.34%` ALICE $v_3\{2\}$ systematic across 0–50% and propagating all four experimental uncertainties into `edWA` for $\Delta\mathcal{W}_{32}$, updating 0–5% ALICE $\Delta\mathcal{W}_{32}$ error from `0.28` to `0.29`).
   - Extracted STAR's separate statistical (`0.00122–0.00347`) and systematic (`9.44%`, `0.00206–0.00276`) uncertainties on $v_2\{4\}$ from `arXiv:2510.19645` Fig. 2 (`dauooresub3_v2.tex` explicitly states STAR's systematics are strongly correlated with $N_{\rm ch}$ and dominate the $\mathcal{W}_2\{4\}$ error budget).
   - Explicitly disclosed ALICE's centrality-definition systematic caveat (`arXiv:2509.06428`): defining centrality via midrapidity multiplicity instead of FT0C leaves $v_2\{2\}, v_3\{2\}$ unchanged but lowers $v_2\{4\}$ by `~10%` ($\Delta\mathcal{W}_2\{4\} \approx -0.39$).
2. **Full $4 \times 4$ correlated covariance calculation (`verify.py` Section 5):**
   - **Model A** (correlating total experimental uncertainty at $\rho_{\rm exp}$ plus shared `8.5%` $E_T$-ratio error, fixed positive inverse-variance weights; directly reproducing the reviewer's benchmark):
     | Correlation assumption | Previous | Revised (Model A, IV-wt) |
     |---|---|---|
     | Naive independent (retracted) | `1.84 ± 0.24` (`3.6 sigma`) | `1.844 ± 0.235` (`3.59 sigma`, retracted) |
     | Shared 8.5% $E_T$ only ($\rho_{\rm exp}=0.00$) | — | `1.844 ± 0.266` (**`3.18 sigma`**) |
     | $\rho_{\rm exp}=0.25$ | — | `1.844 ± 0.328` (`2.58 sigma`) |
     | $\rho_{\rm exp}=0.50$ | — | `1.844 ± 0.379` (**`2.23 sigma`**) |
     | $\rho_{\rm exp}=0.75$ | — | `1.844 ± 0.425` (`1.99 sigma`) |
     | Full correlation ($\rho_{\rm exp}=1.00$) | — | `1.844 ± 0.466` (**`1.81 sigma`**) |
   - **Model B** (physical stat/sys separation — uncorrelated ALICE+STAR statistical errors + bin-correlated ALICE `sys` and STAR `sys` with correlation $\rho_{\rm sys}$ + shared `8.5%` $E_T$-ratio error; exact GLS/BLUE stays strictly positive-definite with all positive weights $w_i \ge +0.04$):
     - $\rho_{\rm sys} = 0.00$: BLUE `1.842 ± 0.266` (**`3.17 sigma`**) | IV-wt `1.844 ± 0.266` (`3.18 sigma`)
     - $\rho_{\rm sys} = 0.50$: BLUE `1.832 ± 0.341` (**`2.44 sigma`**) | IV-wt `1.844 ± 0.342` (`2.47 sigma`)
     - $\rho_{\rm sys} = 0.75$: BLUE `1.822 ± 0.372` (**`2.21 sigma`**) | IV-wt `1.844 ± 0.375` (`2.25 sigma`)
     - $\rho_{\rm sys} = 1.00$: BLUE `1.798 ± 0.398` (**`2.01 sigma`**) | IV-wt `1.844 ± 0.404` (`2.09 sigma`)
   - For completeness, also computed correlated 0–30% combined $\mathcal{W}_2\{2\} = 1.74 \pm 0.17\text{--}0.23$ (`3.2–4.5 sigma` above `1.0` across $\rho_{\rm exp}\in[0,1]$) and $\Delta\mathcal{W}_{32} = +0.37 \pm 0.17\text{--}0.34$.
3. **Updated headline claims:** Scrubbed `3.6 sigma` completely from `SOLUTION.md`. All headline claims in `Result`, `Claim`, `Derivation`, `Verification`, and `Comparison with known results` now report $\mathcal{W}_2\{4\}$ as providing a **moderate `2.0–2.5 sigma` excess under realistic strong systematic correlation (`1.8–3.2 sigma` across the full correlation sweep)**, corroborated by `3.2–4.5 sigma` in $\mathcal{W}_2\{2\}$ across ALICE/ATLAS$_{\rm sub}$/CMS$_{\rm sub}$.

---

## Point 2: Exact Published HotQCD EoS Eq. (16) (`arXiv:1407.6387`) & Propagation

### What was wrong previously
- `hotqcd_pT4(T)` in previous `verify.py` silently added an undisclosed ad-hoc term `+(1 - sw) * p_hrg` to Eq. (16) of Bazavov et al. (`arXiv:1407.6387`), double-counting HRG pressure near $T_c$ (HotQCD `sec4_thermo.tex` explicitly confirms Eq. (16) with $c_n = c_d = 0$ already matches HRG down to $T = 100\text{ MeV}$). This artificially inflated $p/T^4(155\text{ MeV})$ from `0.73` to `0.98`, stiffened $c_s^2(155\text{ MeV})$ from `0.147` to `0.1805`, raised $e(155\text{ MeV})$ from `0.3486` to `0.355 GeV/fm^3`, and underestimated the Section 3 EoS softening shift.

### What was fixed
- Removed `(1 - sw) * p_hrg` completely and implemented **Eq. (16) of `arXiv:1407.6387` strictly as published** with exact analytical derivatives (`hotqcd_eq16_thermo(T)`), verified directly against HotQCD Table I (`tab_fin.tex`):

| Quantity | Previous (with ad-hoc `p_hrg`) | Revised (exact Eq. (16)) | HotQCD Table I (`1407.6387`) |
|---|---|---|---|
| $p/T^4$ at $155\text{ MeV}$ | `0.98` | **`0.7306`** | `0.726(-93)(+97)` |
| $e/T^4$ at $155\text{ MeV}$ | — | **`4.6402`** | `4.61(-54)(+56)` |
| $s/T^3$ at $155\text{ MeV}$ | — | **`5.3708`** | `5.34(-62)(+65)` |
| $e(T_c = 155\text{ MeV})$ | `0.355 GeV/fm^3` | **`0.3486 GeV/fm^3`** | `0.346 GeV/fm^3` |
| $c_s^2(155\text{ MeV})$ | `0.1805` | **`0.1473`** (min `0.1443` at `147.4 MeV`) | `0.148(-7)(+7)` |
| $c_s^2(300\text{ MeV})$ | `0.2818` | **`0.2823`** | `0.282` |
| O+O 0–5% $\mathcal{W}_2^{\rm EoS}, \mathcal{W}_3^{\rm EoS}$ (old $\Lambda_{\rm fo}=5.9\to 19.7$, $/\Delta\ln\Lambda$) | `+0.311, +0.331` | **`+0.456, +0.447`** ($\Delta=-0.009$) | — |
| O+O 0–5% $\mathcal{W}_2^{\rm EoS}, \mathcal{W}_3^{\rm EoS}$ (Phase Map $8.59\to 24.01$, $/\Delta\ln E_T$) | — | **`+0.490, +0.432`** ($\Delta=-0.058$) | — |
| O+O 30–40% $\mathcal{W}_2^{\rm EoS}, \mathcal{W}_3^{\rm EoS}$ (Phase Map $5.73\to 13.40$, $/\Delta\ln E_T$) | `+0.240, +0.288` | **`+0.355, +0.369`** ($\Delta=+0.014$) | — |
| Pb+Pb 2.76 vs Au+Au 200 $\mathcal{W}_2^{\rm EoS}, \mathcal{W}_3^{\rm EoS}$ ($/\Delta\ln E_T$) | `+0.396, +0.203` | **`+0.570, +0.454`** ($\Delta=-0.116$) | — |

- Propagated the exact $e(T_c) = 0.3486\text{ GeV/fm}^3$ consistently through **every** section: Section 2 freeze-out scan, Section 3 hydro table, Section 5 reconciled budget, and all 15 systems in Section 7's Phase Map (e.g., RHIC O+O 0–5% $\Lambda_{\rm fo}: 8.4 \to 8.6$, LHC O+O 0–5% $\Lambda_{\rm fo}: 23.6 \to 24.0$, Pb+Pb 5.02 TeV $\Lambda_{\rm fo}: 39.4 \to 40.1$).

---

## Point 3: Honest Boltzmann Solver Benchmark, Reconciled Non-Parameter-Free Budget, and $\Delta\mathcal{W}_{32}$ Tension

### 3A. Boltzmann Solver Benchmark (`0.1–6%` claim retracted & solver refined)
- **What was wrong previously:** `SOLUTION.md` claimed `0.1–6%` agreement with ASW/AGW Padé fits across $\hat{\gamma} \in [0.5, 8]$, contradicting `verify.py`'s actual output (`+12.4%` in $\kappa_2$ and `+41.4%` in $\kappa_3$ at $\hat{\gamma}=0.5$; `+7.8%` and `+17.4%` at $\hat{\gamma}=1.0$).
- **Root-cause diagnosis & fix:** We traced the large low-opacity discrepancy mainly to outer-boundary leakage of the free-streaming tail on the previous `Rmax = 6.5, Nr = 26, Na = 24, Nz = 10` grid (which created spurious free-streaming anisotropy $\kappa_2(0)=0.0089, \kappa_3(0)=0.0099$). Expanding to a refined joint-$(n=2,3)$ solver on `Rmax = 9.0, Nr = 32, Na = 32, Nz = 12, tmax = 4.8` reduces spurious free-streaming flow to $\kappa_2(0)=0.0028, \kappa_3(0)=0.0021$, tightens universal freeze-out factorization to $|S_2(2.0,\Lambda)-S_2(3.5,\Lambda)|_{\max} = 0.0012$ (from `0.0037`), and prints **exact percentage deviations at every opacity**:
  | $\hat{\gamma}$ | Previous $\kappa_2$ / $\kappa_3$ diff | Revised $\kappa_2$ / $\kappa_3$ diff | Revised $f_{\rm work}$ diff |
  |---|---|---|---|
  | `0.5` | `+12.4% / +41.4%` | **`+3.5% / +13.6%`** | `+0.5%` |
  | `1.0` | `+7.8% / +17.4%` | **`+1.6% / +3.7%`** | `-0.2%` |
  | `2.0` | `+5.2% / +6.5%` | **`+0.1% / -1.3%`** | `-0.7%` |
  | `4.0` | `+3.0% / +0.7%` | **`-1.7% / -4.4%`** | `-0.2%` |
  | `8.0` | `+0.1% / -4.7%` | **`-4.2% / -8.4%`** | `+1.4%` |
- We also verified on a finer `(48, 9.0, 48, 16, 5.0)` grid ($\kappa_3(0) = 0.0003$) that $\kappa_3(0.5)$ converges to `+10.4%` above the AGW `TRENTo`+PGCM Padé fit, confirming the residual low-opacity $n=3$ difference is genuine smooth-Gaussian vs event-by-event `TRENTo`+PGCM profile geometry (and $-8.4\%$ at $\hat{\gamma}=8$ reflects slower late-time acoustic saturation beyond $\tilde{\tau}_{\max}=4.8$). All `0.1–6%` claims have been removed.

### 3B. Reconciled Model-Dependent Budget, Viscosity-Jump Scan, and $\Delta\mathcal{W}_{32}$ Tension
- **What was wrong previously:** `SOLUTION.md` described the budget as "zero-free-parameter" / "closes without a single free parameter", used hardcoded `ghat = 2 -> 3` and `Lam_fo = 6 -> 20` (contradicting Section 7's Phase Map `2.49 -> 3.37` and `8.4 -> 23.6`), divided each term by a different denominator (`1.484`, `1.204`, `1.206`, `1.081`), fixed $\eta_{\rm rat} = 5\times$ without scanning it, and did not discuss its $\Delta\mathcal{W}_{32} = +1.02$ overshoot against ALICE's measured $+0.53 \pm 0.28$.
- **What was fixed:**
  1. Removed every "parameter-free" / "zero-free-parameter" claim and explicitly enumerated all six model inputs ($\eta/s = 0.16 \in [0.12, 0.20]$, exact HotQCD Eq. (16) $e(T_c)=0.3486\text{ GeV/fm}^3$, MC-Glauber parameters, Gaussian vs Woods–Saxon profile, switch width $0.30\,e_{\rm fo}$, and hadronic viscosity jump $\eta_{\rm rat}$).
  2. Reconciled Sections 2, 3, 5, and 7 to use the **exact same self-consistent Phase-Map endpoints** ($\hat{\gamma}: 2.49 \to 3.37$, $\Lambda_{\rm fo}: 8.59 \to 24.01$) and the **exact same common observable denominator** $\Delta\ln(dE_\perp^{\rm fin}/d\eta) = 1.0815$ for all four budget terms.
  3. Added a complete **hadronic viscosity-jump sensitivity scan** $\eta_{\rm rat} \in \{1\text{ (no freeze-out)}, 2\times, 3\times, 5\times, 10\times, \infty\}$ plus $\eta/s \in [0.12, 0.20]$ sensitivity in `verify.py` and `SOLUTION.md`:
     - Non-freeze-out baseline ($\eta_{\rm rat}=1$): $\mathcal{W}_2^{\rm op}(+0.531) + \mathcal{W}_2^{\rm EoS}(+0.490) + \mathcal{W}_2^{\rm geom}(-0.301) = +0.720$, $\mathcal{W}_3 = +1.039$, $\Delta\mathcal{W}_{32} = +0.320$ (proving freeze-out decoupling is required to reach $\mathcal{W}_2 > 1$).
     - $\eta_{\rm rat} = 2\times$: $\mathcal{W}_2 = +1.044$, $\mathcal{W}_3 = +1.684$, $\Delta\mathcal{W}_{32} = +0.639$ (`+0.39 sigma` vs ALICE `+0.53 ± 0.29`).
     - $\eta_{\rm rat} = 3\times$: $\mathcal{W}_2 = +1.222$, $\mathcal{W}_3 = +2.062$, $\Delta\mathcal{W}_{32} = +0.840$ (`+1.09 sigma`).
     - $\eta_{\rm rat} = 5\times$: $\mathcal{W}_2 = +1.412$ (`[+1.26, +1.53]` for $\eta/s \in [0.12, 0.20]$), $\mathcal{W}_3 = +2.493$ (`[+2.26, +2.65]`), $\Delta\mathcal{W}_{32} = +1.081$ (`+1.93 sigma` vs ALICE `+0.53 ± 0.29`; `+0.41/+0.44` above ATLAS `+0.67` / CMS `+0.64`).
     - $\eta_{\rm rat} = 10\times$: $\mathcal{W}_2 = +1.595$, $\mathcal{W}_3 = +2.945$, $\Delta\mathcal{W}_{32} = +1.350$ (`+2.87 sigma`).
     - $\eta_{\rm rat} = \infty$: $\mathcal{W}_2 = +1.830$, $\mathcal{W}_3 = +3.600$, $\Delta\mathcal{W}_{32} = +1.770$ (`+4.34 sigma`).
  4. **Explicitly discussed the $\Delta\mathcal{W}_{32}$ tension in `SOLUTION.md` (`Result`, `Derivation §4`, `Comparison with known results`):** Highlighted plainly that no single $\eta_{\rm rat}$ in the smooth 1-component Gaussian RTA freeze-out model simultaneously matches both $\mathcal{W}_2^E = 1.54\text{--}1.83$ and $\Delta\mathcal{W}_{32}^E = +0.53\text{--}+0.67$, and identified the concrete physical reasons (stronger $r^3 e^{-r^2}$ outer-corona truncation in a smooth Gaussian vs fluctuating/subnucleonic $^{16}\text{O}$ geometry—already partially seen in the Gaussian-to-Woods–Saxon reduction of $\Delta\mathcal{W}_{32}^{\rm fo}$ from `+0.761` to `+0.708`—nonlinear harmonic couplings, bulk viscosity near $T_c$, multi-species hadronic afterburners, and unmeasured RHIC O+O $v_n(p_T)$ shapes).
