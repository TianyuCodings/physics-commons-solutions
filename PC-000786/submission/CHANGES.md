# Summary of Revisions for PC-000786 (Issue `#11883`, Revision 1)

This document lists every numbered reviewer request from GitHub issue `#11883` (`issuecomment-8171907887`) and details the exact mathematical, empirical, and textual revisions implemented in [`SOLUTION.md`](./SOLUTION.md), [`verify.py`](./verify.py), and [`./data/`](./data/).

---

## Reviewer Request 1 — Theorem 4 ATP Collapse Thresholds & Sridharan Fig. 6 `0.291 mM`

> *Reviewer request:* "1. Please withdraw or re-derive the numerical ATP collapse thresholds in Theorem 4 (0.069 mM and 0.75 to 0.95 mM) and the conclusions drawn from them, because 0.291 mM is the median thermal-stabilization EC50 of the annotated ATP-binding proteins stabilized by ATP in Sridharan et al. Fig. 6, not a chaperone ATPase $K_M$, so you would need measured $K_M$ values for the chaperones being modelled, or else present $K_M$ as a free parameter."

### Changes Made
1. **Withdrawn invalid assignment & stale numbers:**
   - Removed the erroneous assignment of Sridharan et al. (2019) Fig. 6's `0.291 mM` as a chaperone ATPase $K_{M,\text{ATP}}$, and **withdrew the resulting numerical thresholds `0.069 mM` and `0.75–0.95 mM`** (and all conclusions based on them) from `SOLUTION.md` and `verify.py`.
   - Also removed `0.291 mM` from Section 5's bistability check in `verify.py`, re-parameterizing it cleanly by the dimensionless Michaelis–Menten saturation factor $\alpha_{\text{ATP}} = [\text{ATP}]/(K_{M,\text{ATP}} + [\text{ATP}])$ (`0.95` vs. `0.40`).
   - Added an explicit audit of `human_sridharan_fig6_pec50.csv` in `verify.py` (Section 2) showing that only 18/297 rows of `stabilized ATP binder` are chaperone-family entries, and their individual 2D-TPP thermal-stabilization $\text{EC}_{50}$ values span **824-fold** between near-identical isoforms (`HSP90AA1 = 0.0028 mM` vs. `HSP90AB1 = 2.290 mM`), proving directly from the data that `0.291 mM` is a heterogeneous lysate melting-shift $\text{EC}_{50}$ and not a chaperone ATPase $K_M$.
2. **Re-derived Theorem 4 BOTH symbolically (free $K_{M,\text{ATP}}$) AND across 20 directly opened primary biochemical $K_M / K_{0.5}$ measurements:**
   - **Exact symbolic form:** $[\text{ATP}]_c^{\text{active}}(T, t;\, K_{M,\text{ATP}}) = K_{M,\text{ATP}} \cdot \Gamma(\rho_{\text{dep}}^\infty, \rho_C^\infty, f_{\text{ox}})$ where $\Gamma \equiv \rho_{\text{dep}}^\infty / (1 - \rho_C^\infty - f_{\text{ox}})$ from exact Eq. (16) ($\rho_C^\infty = \rho_{\text{dep}}^\infty + \rho_{\text{ind}}$, with ATP-independent dwell load $\rho_{\text{ind}} = \sum_i \frac{k_{\text{gr}}+k_{u,i}}{k_{f,i}}\frac{N_i^*}{C_{\text{tot}}}$), giving `0.2292` (young healthy 20°C), `0.2572` (young + basal damage), `0.6963` (Santra 38°C heat stress, where $k_{ce}^{\max}/k_{um} = 2.78$ makes $\rho_{\text{ind}} = 0.4726$), `1.7048` (20°C aging damage $f_{\text{ox}} = 0.70$), and `3.2500` (80% depleted spare capacity at $k_{ce}^{\max} \ll k_{um}$).
   - **Curated primary biochemical table (`./data/chaperone_atpase_km.csv`, documented in `./data/PROVENANCE.md`):** Opened 14 primary biochemical papers and supplementary Source Data files spanning Hsp70/DnaK, GroEL, TRiC/CCT, ClpX, Hsp90, and ClpB.
   - **Old vs. New conclusions:**

| Quantity | Old (Withdrawn) | New (Revised, Exact Parametric + Primary $K_M$) |
|---|---|---|
| Chaperone ATPase $K_{M,\text{ATP}}$ | `0.291 mM` (Sridharan Fig. 6 TPP $\text{EC}_{50}$, invalid) | Explicit free parameter $K_{M,\text{ATP}}$; evaluated across 20 measured primary values spanning $0.11\,\mu\text{M}$ to $4.3\,\text{mM}$ |
| Healthy $[\text{ATP}]_c^{\text{active}}$ ($\Gamma = 0.229$) | `0.069 mM` (single number) | **Tier 1 (Hsp70/HscA/GroEL-cis, $0.1\text{–}16\,\mu\text{M}$):** `0.00003–0.0037 mM`; **Tier 2 (GroEL-trans/Hsp82/ClpX/human Hsp90, $80\text{–}637\,\mu\text{M}$):** `0.018–0.146 mM` (`0.144–0.146 mM` for human Hsp90$\alpha/\beta$ + hAha1) |
| Stressed / Depleted $[\text{ATP}]_c^{\text{active}}$ ($\Gamma = 0.696$ at 38°C; $\Gamma = 1.70\text{–}3.25$ aging / 80%-depleted) | `0.75–0.95 mM` (claimed generic foldase collision with hydrotropy) | **Tier 1 (core Hsp70/GroEL-cis):** `0.00008–0.011 mM` (38°C) and `0.00019–0.052 mM` (aging/80%-depleted; remains ATP-saturated across mM drops and fails by titration $\rho_C^\infty + f_{\text{ox}} \to 1$, NOT mM ATP starvation); **Tier 2 (human Hsp90$\alpha/\beta$, $0.50\text{–}0.64\,\text{mM}$):** `0.35–0.44 mM` (38°C), shifting to `0.85–2.07 mM` under aging / 80%-depleted spare capacity at $k_{ce}^{\max}\ll k_{um}$ (enters mM physiological/hydrotropic band); **Tier 3 (ClpB disaggregase $K_{0.5} = 1.4\text{–}4.3\,\text{mM}$ in Theorem 3 $k_{\text{dis}}$, hydrotropy $\text{EC}_{50,s} = 16.52\,\text{mM}$):** unsaturated even at physiological $2\text{–}5\,\text{mM}$ ATP |

---

## Reviewer Request 2 — Empirical Validation Claims & Assay-Proxy Labeling of the Budget

> *Reviewer request:* "2. Please remove or restate the empirical validation claims and the intact-cell reading of the budget: a regression on growth rate alone gives nearly the same 42 °C ratios (about 2.05 for DnaK and 2.12 for GroEL), your C. elegans model rises about 90-fold from day 6 to day 12 while the data rise about 1.6-fold, and solubility in cell-free or detergent-lysate assays does not show how much mass 'strictly requires' chaperones in living cells, so the budget should be labelled as a proxy."

### Changes Made
1. ***E. coli* 22-condition scaling & 42°C ratio (empirical validation claim withdrawn):**
   - Added a direct collinearity and baseline regression audit in `verify.py` (Section 6) comparing **growth rate $\mu$ alone** vs. client flux $J_{\text{client}}$ across all 17 exponential 37°C conditions and 8 chaperone/co-chaperone species.
   - Explicitly reported that because client pool concentrations vary little ($\text{CV}(P_{<30}) = 6.5\%$, $\text{CV}(P_{<70}) = 10.4\%$) while $\mu$ spans 15.8-fold, $r(\mu, J_{<70}) = 0.9979$ and $r(\mu, J_{<30}) = 0.9941$.
   - Explicitly reported the **growth-rate-only baseline** side-by-side in `SOLUTION.md` and `verify.py`: **DnaK** $R^2 = 0.924$, 42°C ratio **$2.05\times$** (vs. $J_{<70}$: $R^2 = 0.926$, $2.07\times$); **GroEL$_{14}$** $R^2 = 0.749$, 42°C ratio **$2.12\times$** (vs. $J_{<30}$: $R^2 = 0.777$, $2.16\times$); **TF** $R^2 = 0.865$, **$0.91\times$** (vs. $0.92\times$), along with the broader $\sigma^{32}$ regulon induction at 42°C (`1.99×` GrpE, `2.17×` DnaJ, `2.47×` GroES$_7$, `2.73×` HtpG, `3.25×` ClpB$_6$).
   - **Removed** all claims that the 22-condition dataset empirically validates Theorem 2's client-flux demand law or provides a zero-free-parameter Arrhenius validation at 42°C.
2. ***C. elegans* 10-decile ODE vs. Vecchi et al. aging data (empirical validation / reconciliation claim withdrawn):**
   - Explicitly computed and reported the exact quantitative mismatch in both `SOLUTION.md` and `verify.py` (Section 7): from day 6 to day 12, the 10-decile Santra-rate ODE rises **$89.4\times$** in total aggregate mass (**$89.5\times$** in Decile 10, `0.0061%` $\to$ `0.544%`), whereas Vecchi et al.'s empirical aggregate data (`sd02_aggregate.csv`) rise only **$1.60\times$** (`1.0506` $\to$ `1.6776`, a **56-fold overshoot**); from day 12 to day 17, the ODE continues rising **$3.48\times$** (`0.544%` $\to$ `1.894%`) while the data plateau at **$1.03\times$** (`1.6776` $\to$ `1.7234`).
   - Diagnosed the three physical causes of this overshoot (unmodeled ~`3.74%` day-1–6 basal pellet mass vs. `0.0061%` ODE baseline—adding `3.74%` basal pellet to the model's `+0.54%` increment compresses the ratio to `1.14×`; $c_{\text{sat}} = 0$ and uniform rates across deciles; omission of active disaggregation/autophagy).
   - **Removed** all claims that the 10-decile ODE validates or quantitatively reconciles Vecchi et al.'s aging kinetics; reframed it strictly as an illustrative numerical demonstration of Theorem 3's abundance-tail onset and sequestration-domino mechanisms.
3. **Budget explicitly relabeled everywhere as an assay-derived proxy:**
   - Updated the title, Section 1, table headers, synthesis, `## Which open part`, `## Verification`, and `## Comparison with known results` in `SOLUTION.md` (and all section headers/labels in `verify.py`) to label the *E. coli* eSOL budget, human Jurkat NP40/SDS SPP budget, and *C. elegans* post-lysis budget explicitly as **assay-derived solubility proxy budgets**.
   - **Removed** all claims that `eSOL < 30%` (~9–10% mass) *"strictly requires"* active chaperones in intact living cells, explicitly explaining that native hetero-complexes, cofactors, co-translational ribosome/Trigger Factor shielding, and passive endogenous RNA also stabilize low-eSOL proteins in vivo, and distinguishing lysate/cell-free proxies from acute intact-cell perturbation assays.

---

## Reviewer Request 3 — Theorem 3 Stability Statement When $c_{\text{sat}} < M^* < c_{\text{sat}} + k_{\text{cl}}/k_g$ and $k_a > 0$

> *Reviewer request:* "3. Please correct the stability statement in Theorem 3: when $c_{\text{sat}} < M^* < c_{\text{sat}} + k_{\text{cl}}/k_g$ and primary nucleation is present ($k_a > 0$), $\mathcal{R}_i < 1$ but $A = 0$ is not a steady state, since $dA/dt = 2 k_a (M^* - c_{\text{sat}})^2 > 0$ there, so the claim needs to be limited to $M^* \le c_{\text{sat}}$ (or $k_a = 0$) or replaced by a description of the small positive aggregate level."

### Changes Made
1. **Corrected statement and complete proof of Theorem 3 (`SOLUTION.md` Result §2.3 & Derivation §4):**
   - Derived the exact coupled steady-state mass-balance identity $M_i(A_i) = M_i^*(1 - \frac{1 + c_{A,i}}{P_i} A_i)$ (Eqs. 21–23) and partitioned species $i$ cleanly into **three exact regimes**:
     - **Regime I ($M_i^* \le c_{\text{sat},i}^{\text{eff}}$, or $k_{a,i} = 0$ with $\mathcal{R}_i < 1$):** $A_i = 0$ is an **exact** steady state (unique and locally asymptotically stable, with small seeds / QSSA clearing at rate $\ge k_{\text{cl},i}$, for $M_i^* \le c_{\text{sat},i}^{\text{eff}}$; locally asymptotically stable for $k_{a,i} = 0$, $\mathcal{R}_i < 1$).
     - **Regime II ($c_{\text{sat},i}^{\text{eff}} < M_i^* < M_{\text{pin},i} \equiv c_{\text{sat},i}^{\text{eff}} + k_{\text{cl},i}/k_{g,i}$, i.e., $c_{\text{sat},i}^{\text{eff}}/M_{\text{pin},i} < \mathcal{R}_i < 1$, with $k_{a,i} > 0$):** Explicitly stated that **$A_i = 0$ is NOT a steady state** ($\left.dA_i/dt\right|_{A_i=0} = 2 k_{a,i}(M_i^* - c_{\text{sat},i}^{\text{eff}})^2 > 0$); proved existence and uniqueness of the small, asymptotically stable, nucleation-limited positive steady state $A_i^{\text{buf}} = \frac{2 k_{a,i}(M_i^* - c_{\text{sat},i}^{\text{eff}})^2}{k_{\text{cl},i} - k_{g,i}(M_i^* - c_{\text{sat},i}^{\text{eff}})} = O(k_{a,i}) \ll P_i$ (Eq. 25).
     - **Regime III ($M_i^* > M_{\text{pin},i}$, i.e., $\mathcal{R}_i > 1$):** Proved the imperfect transcritical transition at $\mathcal{R}_i = 1$ (boundary-layer scaling $A_i(\mathcal{R}_i = 1) \approx \sqrt{\frac{2 k_{a,i} P_i}{(1+c_{A,i})k_{g,i} M_{\text{pin},i}}}(M_{\text{pin},i} - c_{\text{sat},i}^{\text{eff}})$, Eq. 27) into the exact macroscopic precipitated branch $A_i^{\text{macro}} = \frac{P_i(1 - 1/\mathcal{R}_i)}{1 + c_{A,i}}$ (Eq. 26).
2. **Numerical ODE verification added to `verify.py` (Section 5):**
   - Verified all three regimes plus the $\mathcal{R}_i = 1$ boundary layer against `Radau` ODE integration for both active disaggregation clearance ($k_{\text{cl}} = 2 \times 10^{-3}\,\text{s}^{-1}$) and growth-only clearance ($k_{\text{cl}} = k_{\text{gr}}$):
     - Regime I ($M^* \le c_{\text{sat}}$, and $k_a = 0, \mathcal{R} = 0.80$): exact $A_{\text{ODE}} < 10^{-35}\,\mu\text{M}$ ($dA/dt|_0 = 0$).
     - Regime II ($\mathcal{R} = 0.533, 0.800$, and growth-only midpoint $\mathcal{R} = 0.9934$): confirmed $dA/dt|_{A=0} > 0$ and matched $A^{\text{buf}}$ to relative error **$7.20 \times 10^{-7}$** to **$1.12 \times 10^{-5}$**.
     - Boundary ($\mathcal{R} = 1.000$): matched $A_{\text{bdy}} = 0.3801\,\mu\text{M}$ vs. $A_{\text{ODE}} = 0.3797\,\mu\text{M}$ (`rel_err = 1.05e-3`).
     - Regime III ($\mathcal{R} = 1.5, 3.0$): matched $A^{\text{macro}}$ to relative error **$1.66 \times 10^{-10}$** (growth-only) and **$1.23 \times 10^{-7}$**–**$1.97 \times 10^{-6}$** (active clearance).
