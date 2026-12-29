# Revision Changes for PC-002294 (Issue #11699)

**Recommended restated issue title (addressing Request 1):**
- **Old title:** `[PC-2294] Solution: Standard 2D nuclear-pasta braking alone overpredicts magnetars at P > 12 s (53.8 expected); decomposition of the P ~ 12-20 s drop`
- **New title:** `[PC-2294] Partial result: Refitted 2D nuclear-pasta braking still overpredicts P > 12 s magnetars (6.8–7.0 expected); quantitative 4-factor decomposition of the P ~ 12–20 s drop`

---

## Response to Reviewer Request 1
> *Please restate the title and result 1 so that the 53.8 excess above 12 s is not attributed to the braking law alone: your own M1 refit keeps the same braking law and detection rule and gives 6.97, with birth-field values inside the Ronchi et al. 95% intervals, and at that refit your outburst-free binomial test gives a joint p of about 0.007 (our rerun of a copy of verify.py) instead of 9.8e-7, so please report the refit values as the test of the braking law and note that Ronchi et al. already report that their best fit struggles to explain the lack of long-period X-ray sources.*

**How addressed:**
- **Restated headline and Result 1 (`SOLUTION.md`, `## Result` item 1 & `## Derivation` Sec. 3):**
  - Removed all attribution of the $53.84$ excess (`M1_pub`) to the braking law alone.
  - Explicitly cited **Ronchi et al. (2026, `arXiv:2609.00962`, Secs. V.2, VI.1, and VII)** as already reporting that their best-fit model struggles to explain the absence of X-ray sources above $\sim 20\text{ s}$ and overpredicts $10\text{--}100\text{ s}$ X-ray sources.
  - Elevated the **refitted** standard dipolar nuclear-pasta models (`M1` refit and `M2` refit) as the primary test of the braking law, explicitly verifying in `verify.py` (Part 2) that all three refitted birth-field parameters lie well inside Ronchi et al.'s (2026) Table 2 col. 2 95% credible intervals ($\mu_{\log B,2} \in [13.60, 14.64]$, $\sigma_{\log B,2} \in [0.17, 0.84]$, $w_B \in [0.49, 0.95]$):
    - **`M1` refit** (same standard dipolar pasta + naive 100% bursts; birth $(14.086, 0.296, 0.702)$): predicts **$6.97$** magnetars at $P > 12\text{ s}$ ($2.49$ at $P > 20\text{ s}$), down from $53.84$ at the fixed Ronchi et al. median `M1_pub`. Its binomial test gives **$p_{\rm joint} = 7.21\times 10^{-3}$ ($2.69\sigma$)** on `0/9` flux-selected persistent + `0/8` XDINS (reproducing the reviewer's $\approx 0.007$), and **$p_{\rm joint} = 0.0158$ ($2.41\sigma$)** when excluding the 3 burst-triggered SGRs (`0/6 + 0/8`, Request 2).
    - **`M2` refit** (same standard dipolar pasta + calibrated GBM/BAT selection; birth $(14.141, 0.285, 0.687)$): predicts **$6.81$** magnetars at $P > 12\text{ s}$ ($2.29$ at $P > 20\text{ s}$), with binomial $p_{\rm joint} = 3.54\times 10^{-3}$ ($2.92\sigma$) on `0/9 + 0/8` and **$8.51\times 10^{-3}$ ($2.63\sigma$)** on `0/6 + 0/8`.
  - Clearly distinguished that the 1D binomial tail test on the refitted braking law provides **moderate** ($2.4\text{--}2.6\sigma$) evidence, while the **strong** rejection of refitted standard dipolar pasta comes from the full 2D $(P, \dot{P}, \text{channel})$ likelihood ($\Delta\ln\mathcal{L} = +14.68$, $p = 4.20\times 10^{-7}$ for `M3a` vs. `M2`; $\Delta\ln\mathcal{L} = +12.21$, $p = 5.00\times 10^{-6}$ for `M3b_DGP` vs. `M2`) and posterior predictive $P_{\max}(24\text{ mag})$ ($31.56\text{ s}$ for `M1` [$P(\le 12\text{ s}) = 0.1\%$], $30.63\text{ s}$ for `M2` [$P(\le 12\text{ s}) = 0.0\%$], KS $p = 0.037 / 0.029$).
- **Old vs. new headline braking-law numbers (`verify.py` Part 2 & Part 5):**
  - Expected $N_{\rm mag}(>12\text{ s})$ for standard pasta test: **old** $53.84$ (`M1_pub` fixed) $\to$ **new** **$6.97$** (`M1` refit) and **$6.81$** (`M2` refit), with `M1_pub` ($53.84$) and `M1_allpop` ($1.65$) clearly relegated to fixed-point benchmark rows.
  - Binomial null test $p_{\rm joint}$ for standard pasta test: **old** $9.78\times 10^{-7}$ ($4.90\sigma$, `M1_pub`, `0/9 + 0/8`) $\to$ **new** **$0.0158$ ($2.41\sigma$, `M1` refit, burst-free `0/6 + 0/8`)** and **$8.51\times 10^{-3}$ ($2.63\sigma$, `M2` refit, burst-free `0/6 + 0/8`)**, alongside $7.21\times 10^{-3}$ (`M1` refit, `0/9 + 0/8`) and $3.54\times 10^{-3}$ (`M2` refit, `0/9 + 0/8`).

---

## Response to Reviewer Request 2
> *Please either support or withdraw the statement that this test is free of outburst selection: the flux-selected persistent sample includes SGR 1806-20, SGR 1900+14 and SGR 0501+4516, which verify.py itself flags as burst-triggered, so it needs evidence that X-ray discovery at that flux is complete without bursts, or a test that excludes burst-discovered sources (dropping those three changes the joint p of the fixed-parameter model from 9.8e-7 to about 1.6e-5).*

**How addressed:**
- **Explicitly withdrew the unqualified "outburst-free" claim (`SOLUTION.md`, `## Result` item 1, `## Which open part`, `## Derivation` Secs. 3–4):**
  - Removed all claims that the 9-source flux-selected persistent channel (`P1`, $S_{X,\rm abs,q} \ge 10^{-12}\text{ erg cm}^{-2}\text{ s}^{-1}$) or `ll_P = ll_P1 + ll_P2` (formerly `ll_OF`) is free of outburst selection.
  - Explicitly documented (citing Olausen & Kaspi 2014, `arXiv:1309.4167`, and `verify.py` Part 2) that **SGR 1806$-$20**, **SGR 1900+14**, and **SGR 0501+4516** were discovered via burst triggers (`is_burst_trig = True`; SGR 0501+4516 was present in archival *ROSAT* data yet unrecognized as a magnetar until its 2008 *Swift*-BAT outburst), and that blind persistent X-ray identification in the absorbed Galactic plane is not proven to be complete at $10^{-12}\text{ erg cm}^{-2}\text{ s}^{-1}$.
- **Added explicit tests excluding the three burst-discovered SGRs (`verify.py` Parts 2, 3, and 6; `SOLUTION.md`, `## Result` items 1 & 3, `## Derivation` Secs. 3, 4, & 6):**
  1. **Burst-free binomial tail test (`0/6` persistent-X-ray-discovered magnetars $>12\text{ s}$ + `0/8` thermally discovered XDINSs $>13\text{ s}$)** (and ultra-bright $S_{X,\rm abs} \ge 10^{-11}\text{ erg cm}^{-2}\text{ s}^{-1}$ tier `0/4` + `0/8`, where all 4 sources are persistent-X-ray-discovered):
     - `M1_pub` (fixed benchmark): `0/9 + 0/8` $p_{\rm joint} = 9.78\times 10^{-7}$ ($4.90\sigma$) $\to$ **burst-free `0/6 + 0/8` $p_{\rm joint} = 1.61\times 10^{-5}$ ($4.31\sigma$)** (matching the reviewer's $\approx 1.6\times 10^{-5}$).
     - `M1` refit (braking-law test): `0/9 + 0/8` $p_{\rm joint} = 7.21\times 10^{-3}$ ($2.69\sigma$) $\to$ **burst-free `0/6 + 0/8` $p_{\rm joint} = 0.0158$ ($2.41\sigma$)**; `0/4 + 0/8` gives $0.0338$ ($2.12\sigma$).
     - `M2` refit (braking-law test): `0/9 + 0/8` $p_{\rm joint} = 3.54\times 10^{-3}$ ($2.92\sigma$) $\to$ **burst-free `0/6 + 0/8` $p_{\rm joint} = 8.51\times 10^{-3}$ ($2.63\sigma$)**; `0/4 + 0/8` gives $0.0195$ ($2.34\sigma$).
     - `M3b_DGP` and `M3a`: pass cleanly with burst-free `0/6 + 0/8` $p_{\rm joint} = 0.570$ and $0.746$.
  2. **Strictly burst-free 14-source conditional 2D $(P, \dot{P})$ shape log-likelihood (`BF14_shape`, `verify.py` Part 3):** Evaluates $\sum \ln(\lambda_c / \Lambda_c)$ solely on the 6 persistent-X-ray-discovered magnetars + 8 XDINSs (invariant to any constant persistent identification completeness $c_{\rm pers} \le 1$). Improves from $-17.64$ (`M2`) to $-12.70$ (`M3a`, $+4.94$) and $-11.06$ (`M3b_DGP`, $+6.58$).
  3. **Robustness Variant 10 (`OBS_NOBT_P1`, `verify.py` Part 6):** Excludes SGR 1806$-$20, SGR 1900+14, and SGR 0501+4516 from `P1` and places them in `T` (`6 P1 + 8 P2 + 18 T`). `M3a` still beats `M2` by $\Delta\ln\mathcal{L} = +14.82$ ($\ln\mathcal{L} = -4.46$ vs. $-19.28$, $\delta = 2.26$, $N(>12\text{ s}) = 0.51$ vs. $6.62$), and `M3b_DGP` beats `M2` by $\Delta\ln\mathcal{L} = +12.27$ ($-7.01$ vs. $-19.28$).

---

## Response to Reviewer Request 3
> *Please credit the earlier work on field-dependent decay and state what is new beyond it: Dall'Osso, Granot and Piran (arXiv:1110.2498) already infer a decay index of about 1.5 to 1.8 and give the asymptotic period scaling as B to the power (2 minus index)/2 in their Eq. 11, and Colpi, Geppert and Page (2000, arXiv:astro-ph/9912066) explain the period clustering by magnetar field decay.*

**How addressed:**
- **Full credit added across `## Result`, `## Which open part`, `## Derivation` (Secs. 1 & 4), `## Sources` (entries 1–2), and `## Comparison with known results`:**
  - Credited **Colpi, Geppert & Page (2000, `arXiv:astro-ph/9912066`, ApJ 529, L29)** for introducing $\dot{B} = -a B^{1+\alpha}$, noting $P_\infty \propto B_0^{(2-\alpha)/2}$, and first explaining the $6\text{--}12\text{ s}$ AXP period clustering via $\sim 10^4\text{ yr}$ magnetar field decay (Avenue C, $\alpha = 1$).
  - Credited **Dall'Osso, Granot & Piran (2012, `arXiv:1110.2498`, MNRAS 422, 2878)** for explicitly deriving $P_\infty \propto B_{\rm dip,i}^{(2-\alpha)/2}$ in **Eq. (11)** and the spread-compression identity $\log\Delta_P = \frac{2-\alpha}{2}\log\Delta_B$ in **Eq. (17)**, and inferring $1.5 \lesssim \alpha \lesssim 1.8$ ($\tau_{d,i} \sim 10^3\,B_{i,15}^{-\alpha}\text{ yr}$) across SGRs, AXPs, transients (including SGR 0418+5729), and XDINSs.
- **Direct quantitative test of Colpi et al. (2000) and Dall'Osso et al. (2012) inside our unified framework (`verify.py` Parts 3, 4, 5, 6; `SOLUTION.md`):**
  - Added the exact Colpi/Dall'Osso single-exponent ODE (`M3b_DGP`, $k=5$, $\delta \equiv \alpha$) as a first-class model in the nested comparison table, profile likelihood, Shapley decomposition, and posterior predictive checks.
  - Quantitatively confirmed Dall'Osso et al.'s (2012) inferred range inside full Galactic population synthesis + calibrated GBM/BAT selection: `M3b_DGP` peaks at **$\alpha = \delta = 1.745$** with $\tau_B(10^{15}\text{ G}) = 1.22\text{ kyr}$, reaching $\ln\mathcal{L} = -8.04$ ($\text{BIC} = 33.41$; beating `M2` by $\Delta\ln\mathcal{L} = +12.21, \Delta\text{BIC} = -17.48$; beating Colpi et al.'s $\alpha = 1.00$ by $2\Delta\ln\text{post} = 9.24, p = 2.36\times 10^{-3}$; achieving the highest KS $p$-values $0.792 / 0.872$ and best burst-free 14-source conditional 2D shape likelihood $-11.06$).
  - Also updated `M3b` ($k=6$) to its verified global optimum ($\delta = 1.684, \alpha = 1.798$, $\ln\mathcal{L} = -7.98$, $\text{BIC} = 36.76$; previously a local ridge point at $\ln\mathcal{L} = -8.20$), showing that freeing $\alpha \ne \delta$ inside a single power law gains only $\Delta\ln\mathcal{L} = +0.06$ ($\Delta\text{BIC} = +3.35$) over `M3b_DGP`.
- **Explicit statement of what is genuinely new beyond Colpi et al. (2000) and Dall'Osso et al. (2012) (`SOLUTION.md`, `## Which open part` & `## Comparison with known results`):**
  1. Empirical 17-yr *Fermi*-GBM burst-selection calibration (`2609.02809`: fluence floor, duty cycle, distance–$B_p$ segregation, Tobit $E_{\max,\rm out}(B_p)$ visibility horizon).
  2. Full Galactic magneto-thermal population synthesis (BSk24, RCS + ISM radiative transfer, radio-pulsar birth-rate anchor $3.2\text{ century}^{-1}$, 2026 24-magnetar + 8-XDINS census) and formal 2D $(P, \dot{P}, \text{channel})$ likelihood/AIC/BIC comparison against calibrated selection alone (`M2`) and temporary wind braking (`M4`) — fulfilling the population-synthesis step Dall'Osso et al. (2012, Sec. 5) explicitly noted was still required.
  3. Testing the decoupled broken-power-law pasta knee `M3a` ($k=5$, $a_2 = -3$, $\delta = 2.264$), which avoids the $\alpha \to 2$ logarithmic spin divergence of the single-exponent ODE and improves the joint likelihood over `M3b_DGP` by $\Delta\ln\mathcal{L} = +2.48$ ($\Delta\text{BIC} = -4.95$ at equal $k=5$).
  4. Exact 16-corner ($2^4$) counterfactual Shapley attribution separating braking/field decay ($69.8\%$ of $f_{>12}$ steepening in `M3a`, $47.0\%$ in `M3b_DGP`, $46.3\%$ in `M3b`), quiescent thermal cooling ($23.5\%$ in `M3a`, $48.2\%\text{--}48.3\%$ in `M3b_DGP`/`M3b`), outburst-rate fading ($6.3\%\text{--}7.2\%$), and GBM/BAT survey selection ($-1.7\%\text{ to }-0.5\%$ on shape; $+1.3\%\text{ to }+1.5\%$ on counts).

---

## Additional Primary-Source Audit Corrections
While verifying every cited paper locally from arXiv TeX/metadata:
- Corrected Coti Zelati et al. (2018, `arXiv:1710.04671`, Sec. 5.3) $E_{\rm out}$–$B_{p,{\rm dip}}$ Spearman correlation significance from $3.7\sigma$ to **$3.4\sigma$**.
- Corrected `M. Sautron` first initial (was `A. Sautron`), exact `Perera, Zackay & Venumadhav (2026)` title (*A Coherent Search for New Galactic Magnetars using Fermi/GBM and follow-up Swift/BAT: 7 Candidates and a Large Burst Catalog*), and `Godwin et al. (2026)` author list in `## Sources`, and added `Olausen & Kaspi (2014, arXiv:1309.4167)`.
