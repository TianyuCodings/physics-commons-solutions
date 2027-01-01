# Revision Summary for PC-003429 (Issue #12805)

This revision addresses every reviewer request on issue `#12805`, withdraws two unsupported claims (`"parameter-free / zero assumed parameters"` and `"quantitatively closing the gap"` to Sato & Takai's experiment), replaces misattributed correlations with primary-sourced DFT interstitial X–H correlations, redoes the Schuler et al. P–H audit strictly without unstable `PH4` under both single-H and multi-H occupancy models, and updates `SOLUTION.md` and `verify.py` to be fully self-consistent.

---

## 1. Reviewer Request 1: Correct Correlation Inputs & Drop `"parameter-free / zero assumed parameters"`

### Claims Dropped / Narrowed
- **Dropped all `"parameter-free"` and `"zero assumed parameters"` wording** throughout `SOLUTION.md` and `verify.py`.
- Explicitly separated: (i) exact algebraic theorems conditional on stated model hypotheses (e.g., pure steric exclusion $J_{XH}=0$, bivariate Gaussian site spectra), (ii) primary-sourced DFT/MLIP inputs, and (iii) user-chosen illustrative operating/scan parameters ($\bar\theta_H^{(0)} = 0.20$, $\tau_X = 0.15$, $\tau_H = 0.25$, $f_{\rm OCT}^{\rm cl} \in \{0.10, 0.25, 0.50, 0.75\}$, and the Wagih–Schuh Pd(H) blocked semi-OCT fractions $10\%, 25\%$ and correlations $\rho_{\rm oct} \in \{0.00, 0.50, 0.75, 0.85\}$).

### Corrected Literature Attribution (`arXiv:2611.32701` Sec. 3.3) & Primary-Sourced DFT X–H Correlations
- Verified directly from the opened LaTeX source of Boakye & Deng (`arXiv:2611.32701`, Sec. 3.3) that `0.90` is the **C–N** correlation (not C/N–H), `0.78` is the **MLIP mean over all light-element pairs**, and `0.56` is the **DFT mean over all light-element pairs** (not an individual X–H correlation). All three are now strictly labeled as illustrative scan benchmarks rather than X–H values.
- Extracted and embedded **primary-sourced pairwise DFT interstitial X–H correlations** directly from the open DFT dataset of Mai et al. (`arXiv:2605.01181`, `04_df_KP_voronoi.pkl.gz`, `GB_int`, 6 bcc-Fe CSL GBs, 3,624 converged site calculations across 547 unique interstitial starting sites):
  - $\rho_{\rm B,H}^{\rm int} = +0.2208$ ($N=535$), $\rho_{\rm P,H}^{\rm int} = +0.2394$ ($N=489$), $\rho_{\rm S,H}^{\rm int} = +0.2603$ ($N=472$), $\rho_{\rm C,H}^{\rm int} = +0.4901$ ($N=532$), $\rho_{\rm O,H}^{\rm int} = +0.4930$ ($N=518$), $\rho_{\rm N,H}^{\rm int} = +0.5775$ ($N=531$); all-21-pair `GB_int` mean $= +0.4648$, `C–N` $= +0.7303$, `P–S` $= +0.7559$.
  - Extracted primary DFT interstitial widths: $\sigma_H^{\rm DFT} = 0.1533\text{ eV}$ ($N=545$; deduplicated unique-site `07_df_KP_filtered.pkl.gz`: $\sigma_H^{\rm uniq} = 0.1162\text{ eV}$, $N=38$) and $\sigma_C^{\rm DFT} = 0.5271\text{ eV}$ ($N=532$).

### Old vs. New Theorem 1 Numbers (at illustrative $\bar\theta_X = 0.20, \bar\theta_H^{(0)} = 0.20, \tau_X = 0.15, \tau_H = 0.25$)

| Case | Previous Submission (Issue `#12805`) | Revised Submission |
|:---|:---|:---|
| **B–H / P–H / S–H** | Only illustrative `P/S–interstitial` $\rho = 0.37$: $R_H(\text{sh}) = 0.6345$, $R_H(\text{FD}) = 0.6567$, $\Delta\bar E/\sigma_H(\text{FD}) = -0.0755$ | Primary DFT `GB_int` (Mai 2026): **B–H** ($\rho=0.2208$): $R_H = 0.7065$ sh / $0.7185$ FD ($-0.0368$); **P–H** ($\rho=0.2394$): $0.6979$ / $0.7111$ ($-0.0409$); **S–H** ($\rho=0.2603$): $0.6882$ / $0.7027$ ($-0.0458$) |
| **C–H / O–H / N–H** | Misattributed `Fe polycrystal int.` ($\rho = 0.78$): $R_H = 0.3723$ sh / $0.4442$ FD ($-0.2895$); misattributed `C/N–H strong int.` ($\rho = 0.90$): $R_H = 0.2503$ sh / $0.3595$ FD ($-0.4231$) | Primary DFT `GB_int` (Mai 2026): **C–H** ($\rho=0.4901$): $R_H = 0.5699$ sh / $0.6022$ FD ($-0.1177$; at Mai-derived $\tau_C(873\text{ K})=0.1427, \tau_H(300\text{ K})=0.1686$: $R_H = 0.5901$, $\Delta\bar E = -0.0152\text{ eV}$); **O–H** ($\rho=0.4930$): $0.5683$ / $0.6008$ ($-0.1188$); **N–H** ($\rho=0.5775$): $0.5180$ / $0.5591$ ($-0.1566$) |
| **Illustrative scan (`2611.32701` Sec. 3.3 benchmarks)** | `0.56` omitted; `0.78` & `0.90` labeled as X–H correlations | Explicit illustrative scan: **DFT mean** ($\rho=0.56$): $R_H(\text{sh}) = 0.5288$, $R_H(\text{FD}) = 0.5680$ (matching reviewer's $\approx 0.57$ check), $\Delta\bar E/\sigma_H(\text{FD}) = -0.1482$; **MLIP mean** ($\rho=0.78$): $0.4442$; **C–N upper-bound scan** ($\rho=0.90$): $0.3595$ |
| **Wagih–Schuh bimodal Pd(H) (`2304.07343`)** | Single `25%` / $\rho=0.85$ result presented under "parameter-free" framing | Explicitly framed as an illustrative parametric scan over user-chosen blocked fractions ($10\%, 25\%$) and $\rho_{\rm oct} \in \{0.00, 0.50, 0.75, 0.85\}$: at $300\text{ K}, X_{\rm tot}=0.10\%, 25\%$ blocking, $\Delta E_{\rm trap} = -0.24, -2.86, -5.72, -7.33\text{ kJ/mol}$ |

---

## 2. Reviewer Request 2: Withdraw `"quantitatively closing the gap"`, Credit Ito (`arXiv:2608.16652`), Convert Shift to eV, and Check Predicted Areal Density

### Claim Explicitly Withdrawn & Prior Credit Added
- **Withdrew the claim of `"quantitatively closing the gap between pure-Fe NQC-PACE (~0.48–0.50 eV) and experiment (~0.45 eV)"`**.
- **Explicitly credited Ito (`arXiv:2608.16652`, pp. 19–20, 28)** in `## Result`, `## Derivation`, and `## Comparison with known results` for already proposing that 10 wt ppm trace carbon in Sato & Takai's nominally pure Fe competes for OCT-type GB sites and lowers the experimental TDS trapping energy.
- Scanned the user-chosen classical OCT fraction over $f_{\rm OCT}^{\rm cl} \in \{0.10, 0.25, 0.50, 0.75\}$ (sensitivity amplification $3.01\text{–}4.06\times$, $2.25\text{–}2.69\times$, $1.59\text{–}1.72\times$, and $1.23\text{–}1.26\times$; quantum-surplus-only shift at $\bar\theta_C(873\text{ K})=0.621$ spans $-0.0035$ to $-0.0110\text{ eV}$, and $-0.0070$ to $-0.0151\text{ eV}$ at $f_{\rm OCT}^{\rm cl}=0.50$ across $873\text{–}800\text{ K}$), explicitly noting that this quantum-only shift is smaller than the $\approx 0.02\text{–}0.05\text{ eV}$ gap.

### New Joint Shift (eV) vs. Areal-Density Audit (Converting $\Delta\bar E/\sigma_H$ with Primary-Sourced $\sigma_H^{\rm DFT}$ and Checking Against Sato & Takai's $\Gamma_H^{\rm exp} = 2.3\text{–}2.9\text{ atom nm}^{-2}$)
Using Mai et al.'s primary-sourced DFT interstitial H width $\sigma_H^{\rm DFT} = 0.1533\text{ eV}$ (and unique-site $\sigma_H^{\rm uniq} = 0.1162\text{ eV}$) alongside Ito's carbon-free NQC-PACE Middle areal density $\Gamma_H^{(0)} = 2.40\text{ atom nm}^{-2}$ ($E_{\rm trap} \approx 0.48\text{ eV}$) vs. Sato & Takai's measured $\Gamma_H^{\rm exp} = 2.3\text{–}2.9\text{ atom nm}^{-2}$ ($E_{\rm trap}^{\rm exp} \approx 0.45\text{ eV}$):

| Ensemble & Inputs | Previous Submission | Revised Joint Audit | Consistency Check vs. Experiment |
|:---|:---|:---|:---|
| **Fixed $\mu_H$, $\bar\theta_C=0.621$, $\rho=0.78$** | Reported $R_H=0.0536$ and $\Delta\bar E/\sigma_H = -0.6186$ without eV conversion or $\Gamma_H$ check | $\Gamma_H = 0.129\text{ atom nm}^{-2}$ ($94.6\%$ of trapped H removed); $\Delta\bar E = -0.0948\text{ eV}$ ($-0.0719\text{ eV}$ at $\sigma_H^{\rm uniq}$) | **Inconsistent**: collapses $\Gamma_H$ by $\sim 18\text{–}22\times$ below $2.3\text{–}2.9\text{ nm}^{-2}$ |
| **Fixed $\mu_H$, $\bar\theta_C=0.621$, sourced $\rho_{\rm C,H}^{\rm int}=0.4901$** | Not evaluated | $R_H = 0.1620 \implies \Gamma_H = 0.389\text{ atom nm}^{-2}$ ($83.8\%$ removed); $\Delta\bar E = -0.0402\text{ eV}$ ($-0.0304\text{ eV}$ at $\sigma_H^{\rm uniq}$) | **Inconsistent**: shift magnitude is right, but $\Gamma_H$ is still $6\text{–}7.5\times$ below $2.3\text{–}2.9\text{ nm}^{-2}$ |
| **Matched $\Gamma_H = 2.40\text{ nm}^{-2}$, $\bar\theta_C=0.621$, $\rho_{\rm C,H}^{\rm int}=0.4901$** | Not evaluated | Requires $\Delta\mu_H/\sigma_H = +1.464$ ($c_H \times 5.9\times 10^3$); $\Delta\bar E = -0.1728\text{ eV}$ ($-0.1310\text{ eV}$ at $\sigma_H^{\rm uniq}$) | **Overshoots shift** by $3\text{–}6\times$ |
| **Matched $\Gamma_H = 2.40\text{ nm}^{-2}$, $\bar\theta_C=0.100$, $\rho_{\rm C,H}^{\rm int}=0.4901$** | Not evaluated | Requires $\Delta\mu_H/\sigma_H = +0.197$ ($c_H \times 3.2$); $\Delta\bar E = -0.0305\text{ eV}$ ($-0.0231\text{ eV}$ at $\sigma_H^{\rm uniq}$) | Compatible in magnitude with both $\Gamma_H^{\rm exp}$ and $E_{\rm trap}^{\rm exp}$, but requires lower $\bar\theta_C$ and uncalibrated $\mu_H$ |

Because Sato & Takai's quenched GB carbon coverage, electrochemical $\mu_H$, 300 K NQC-PACE general-GB $\sigma_H$, and TDS kinetic offset are not independently fixed in `2608.16652`, we withdraw the quantitative-closure claim and present Theorem 2 together with this explicit shift-vs-areal-density constraint.

---

## 3. Reviewer Request 3: Redo Schuler et al. (`arXiv:1903.08406`) P–H Audit Strictly Without Unstable `PH4` and Address Multi-H Occupancy

### Removal of Unstable `PH4` & Consistent 18-Site Clean Reference
- Verified directly in the opened LaTeX source of Schuler et al. (`arXiv:1903.08406`, Table 2 discussion & Appendix D Eq. D.6) that `PH4` is dynamically unstable (first-order saddle point with an imaginary frequency) and excluded from their thermodynamic model.
- **Removed `PH4` completely** from `SCHULER_SHELLS_18` in `verify.py` and from all calculations in `SOLUTION.md`, retaining only the 4 vibrationally stable shells $\{\mathrm{PH}_1, \mathrm{PH}_2, \mathrm{PH}_3, \mathrm{PH}_5\}$ ($g_{\rm tot} = 3 + 6 + 3 + 6 = 18$ sites) with a **consistent 18-site clean reference** (replacing the previous 21-site sum).
- Added an automated sensitivity check in `verify.py` comparing Schuler Table 2's $\Delta E$ columns vs. $E_{\rm PH}-E_{\rm P}$ columns ($\le 0.01\text{ eV}$ rounding); all headline sign reversals survive both conventions.

### Model A (Saturated 1-H-per-P-Cluster, $\sum_k n_k \le 1$): Old (21-Site w/ `PH4`) vs. New (18-Site w/o `PH4`)
- Explicitly stated in `SOLUTION.md` that the $+17.38\%$ fast ($-0.3100 \to -0.3639\text{ eV}$) and $+26.43\%$ slow ($-0.3100 \to -0.3919\text{ eV}$) amplifications at $300\text{ K}, 1.0\text{ appm}$ come specifically from this **saturated one-H-per-P-cluster limit** ($N_H^{(0)} = N_H^{(P)} = 1.000$, which forces Channel 2 displacement to zero).
- All four fast-vs-slow thermodynamic sign reversals survive removing `PH4`, with updated 18-site values:

| $(T, c_H)$ | Old 21-Site (w/ `PH4`): $N_H^{(0)}\to N_H^{(P)}$ | Old $\Delta\Delta W_H^{\rm fast}$ / $\Delta\Delta W_H^{\rm slow}$ (eV) | **New 18-Site (no `PH4`)**: $N_H^{(0)}\to N_H^{(P)}$ | **New $\Delta\Delta W_H^{\rm fast}$ / $\Delta\Delta W_H^{\rm slow}$ (eV)** | Sign Flip? |
|:---|:---:|:---:|:---:|:---:|:---:|
| $300\text{ K}, 10^{-4}\text{ appm}$ | $0.952 \to 0.800$ | $+0.0040$ / $-0.0775$ | **$0.944 \to 0.800$** | **$+0.0016$ / $-0.0776$** | **YES** (survives) |
| $300\text{ K}, 1.0\text{ appm}$ | $1.000 \to 1.000$ | $-0.0539$ / $-0.0819$ | **$1.000 \to 1.000$** | **$-0.0539$ / $-0.0819$** (sat. 1-H: $+17.4\%$ / $+26.4\%$) | no (saturated 1-H) |
| $450\text{ K}, 0.01\text{ appm}$ | $0.340 \to 0.126$ | $+0.0606$ / $-0.0313$ | **$0.306 \to 0.126$** | **$+0.0501$ / $-0.0353$** | **YES** (survives) |
| $600\text{ K}, 1.0\text{ appm}$ | $0.454 \to 0.217$ | $+0.0642$ / $-0.0232$ | **$0.416 \to 0.216$** | **$+0.0525$ / $-0.0276$** | **YES** (survives) |
| $600\text{ K}, 10.0\text{ appm}$ | $0.893 \to 0.734$ | $+0.0173$ / $-0.0514$ | **$0.877 \to 0.734$** | **$+0.0125$ / $-0.0523$** | **YES** (survives) |

### New Model B (Multi-H Independent-Site Grand-Canonical Lattice Gas, $0 \le N_H \le 18$, $J_{HH}=0$, $2^{18}$ Microstates, Without `PH4`)
- Because Schuler et al. did not compute H–H pair interactions, we paired Model A (single-H exclusion bound) with exact Model B (independent multi-H occupancy across the 18 stable sites), verifying both the three-channel identity and the many-body Gibbs–Bogoliubov–KL identity to $< 10^{-12}\text{ eV}$.
- Allowing multiple H atoms per P cluster **shifts the fast-vs-slow thermodynamic sign reversal directly to room temperature ($300\text{ K}$) and realistic $c_H = 0.5\text{–}5.0\text{ appm}$**:
  - **$300\text{ K}, 0.5\text{ appm}$:** $N_H: 18.00 \to 13.82$; fast $+0.9126\text{ eV}$ mitigation vs. slow $-0.1152\text{ eV}$ worsening (KL $= 1.0290\text{ eV}$) — **SIGN FLIP**.
  - **$300\text{ K}, 1.0\text{ appm}$:** $N_H: 18.00 \to 14.79$ ($3.20\text{ H}$ expelled primarily from the 6 repulsive $\mathrm{PH}_2$ sites); fast **$-11.28\%$ mitigation** ($+0.6294\text{ eV}$: Ch. 2 $+0.9933$ beats Ch. 3 $-0.3639\text{ eV}$) vs. slow **$+3.26\%$ worsening** ($-0.1816\text{ eV}$, KL $= 0.8115\text{ eV}$) — **SIGN FLIP**.
  - **$300\text{ K}, 5.0\text{ appm}$:** $N_H: 18.00 \to 16.88$; fast $+0.0242\text{ eV}$ vs. slow $-0.2680\text{ eV}$ (KL $= 0.2923\text{ eV}$) — **SIGN FLIP**.
  - **$300\text{ K}, 10.0\text{ appm}$:** $N_H: 18.00 \to 17.38$; both turn embrittling ($+2.17\%$ fast / $+5.08\%$ slow), approaching the exact 18-H saturation asymptote $+5.38\%$ ($-0.3000\text{ eV}$).
  - Additional sign flips occur at $450\text{ K}, 100\text{ appm}$ ($+0.8719$ vs. $-0.0442\text{ eV}$) and $600\text{ K}, 0.01\text{ appm}$ ($+0.0012$ vs. $-0.0083\text{ eV}$).

---

## 4. Additional Citation & Verification Hygiene Fixes
- **Removed unopened citation (Yuasa et al. 2015, ISIJ Int.):** J-STAGE returned a maintenance page (`メンテナンス中です`), preventing direct PDF verification. Dropped Yuasa et al. (2015) from `SOLUTION.md` and `verify.py` (Azócar Guzmán & Janisch 2024, `arXiv:2403.04741`, directly opened, already documents $\alpha$-Fe V/Cr/Mn+H Channel-3 recovery).
- **Fixed citation metadata:** Corrected `M. Azócar Guzmán` $\to$ `A. Azócar Guzmán` (`arXiv:2403.04741`), verified exact author lists and bibliographic details for `arXiv:2404.07736`, `PMC12851023`, and `PMC13126107`, and removed unreferenced background entries (`arXiv:2407.03763`, `arXiv:2302.06317`) so every source in `## Sources` was directly opened and verified.
- **Self-contained `verify.py`:** Embedded both `MAI2025_SUB20` (955 substitutional DFT sites) and `MAI2026_INT_LIGHT` (547 interstitial starting sites, 3,624 converged calculations), replaced `SCHULER_SHELLS` with `SCHULER_SHELLS_18` (strictly without `PH4`), and added assertions covering all updated tables and theorems. Runs with Python 3 stdlib + `numpy` + `scipy` only, zero network/file I/O, exiting `0` in `< 0.5 s`.

---

## 5. Round-2 Strengthening & Citation Bijection
- **Exact interacting $N_{\max}/J_{HH}$ bridge between Model A and Model B (`verify.py` Section 3D, `SOLUTION.md` Table 3C):** Evaluated the exact 784-shell-state ($\equiv 2^{18}$ microstate) grand-canonical ensemble at $300\text{ K}, 1.0\text{ appm}$ across both hard occupancy caps $N_{\max} \in \{1,2,4,6,12,18\}$ ($J_{HH}=0$) and soft H–H pair repulsion $\tfrac{1}{2}J_{HH}N_H(N_H-1)$ ($J_{HH} \in [0.02, 0.25]\text{ eV}$), proving that (i) any hard cap $N_{\max} \le 12$ at $J_{HH}=0$ saturates the 12 non-repulsive $\{\mathrm{PH}_1,\mathrm{PH}_3,\mathrm{PH}_5\}$ sites and eliminates Channel 2 displacement, while (ii) soft H–H repulsion unsaturates the cluster cleanly and restores the $300\text{ K}, 1.0\text{ appm}$ fast-vs-slow sign reversal at realistic occupancies ($N_H \approx 1.5\text{–}5.7$), with the many-body Gibbs–Bogoliubov–KL identity verified to $<10^{-11}\text{ eV}$ throughout.
- **Exact 14/14 citation bijection:** Added explicit `arXiv:2503.05640` and `arXiv:1512.00746` tags in the body text and removed the two uncited background references (`Huang & Janisch 2019`, `Kholtobina et al. 2020`) from `## Sources`.
- **Direct non-Gaussian empirical 547-site DFT validation of Theorem 1 (`verify.py` Sec. 1C-emp, `SOLUTION.md` Table 1B):** Evaluated exact site-by-site Fermi–Dirac steric blocking directly on all 6 light-element pairs in the embedded Mai et al. (`2605.01181`) `GB_int` dataset (both standardized $\tau=(0.15,0.25)$ and physical $873\text{ K}/300\text{ K}$), confirming bivariate Gaussian Theorem 1 predicts $R_H^{\rm emp}$ within $0.011\text{–}0.038$ for C/N/O/S–H while quantifying non-Gaussian lower-tail copula effects (platykurtic H floor $\kappa_H=-1.30$ reducing C/N/O–H $|\Delta\bar E/\sigma_H|$ by $2\text{–}6\times$, and opposite B–H [$0.8249$] vs P–H [$0.6177$] deep-tail overlap).
- **Direct empirical 955-site validation of weakest-decile self-focusing (`verify.py` Sec. 5, `SOLUTION.md` Sec. 4 Table):** Computed the direct empirical top-decile Boltzmann odds $\mathcal{F}_{90}^{\rm emp} = \exp[-(\bar E_{\rm top10}-\bar E_{\rm all})/k_B T]$ and actual McLean top-decile occupancy $\bar\theta_{\rm top10}$ across all 20 substitutional solutes in `MAI2025_SUB20`, verifying $r(\ln\mathcal{F}_{90}^{\rm Gauss}, \ln\mathcal{F}_{90}^{\rm emp}) = 0.9977$ (Spearman $0.9970$) and showing that right-skewed $V_u$ ($\mathrm{skew} \approx +1.5$) makes $\mathcal{F}_{90}^{\rm Gauss}$ a conservative lower bound on actual top-decile Boltzmann self-focusing, lifting Re/W/Mo top-decile McLean coverages by $4.23\text{–}5.19\times$ ($34.8\%, 71.2\%, 73.0\%$) while saturating Zr/Sn/Sb/Pb/Bi to $100.0\%$.
