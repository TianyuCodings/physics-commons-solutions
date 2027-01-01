# Revision Summary for PC-007239 (Issue #13059)

This document summarizes every change made to `SOLUTION.md` and `verify.py` in direct response to the three numbered reviewer requests on GitHub Issue `#13059`.

---

## Reviewer Request 1: Refit Section 4.4 Constrained Models with Matching Objective & Multi-Start Optimization, and Update Numbers and Assertions

**Request:**
> "Please refit the constrained models of Section 4.4 using an objective that matches the quoted mean relative RMSE (or quote the fitted objective) with several starting points, and update the numbers and the assertions in verify.py. Within your stated bounds, the 16-parameter Bruggeman and stripe models can reach about 45-46% instead of 73.0% and 74.4% (for example with eps_pin=0, W_dis=0.15 K, alpha_TF=1.2, Delta_wc=0)."

**Root cause identified:**
- The previous `verify.py` minimized equal-curve-weighted **log-residuals** ($\ln \hat{\rho} - \ln \rho$) from a single starting point, yet reported **mean relative RMSE** ($(\hat{\rho}-\rho)/\rho$). For the 14–16-parameter models with free $\rho_{\mathrm{FL}, i}$, optimizing log-residuals places each $\rho_{\mathrm{FL}, i}$ near the curve's geometric mean, yielding $45.45\%\text{--}46.13\%$ mean log-RMSE while inflating mean relative RMSE to $72.92\%\text{--}74.38\%$ (due to overshooting low-$T$ $\rho_{\min}$).
- In addition, single-start optimization had trapped unconstrained `I-pinned` in a poor local minimum ($59.3\%$ vs true global optimum $24.28\%$).

**Changes made in `SOLUTION.md` (Result item 4, Section 4.4, Verification) and `verify.py` (Section 4B):**
1. **Direct multi-start global optimization of exact Mean Rel-RMSE:** Replaced single-start log-residual `least_squares` with deterministic multi-start global optimization (`multistart_fit` combining $40$ uniform random starts, structured boundary/interior/reviewer-point grids, exact 1D variable projection for $\rho_{\mathrm{FL}, i}$, Nelder–Mead + Powell polishing, and final exact `minimize_scalar` polish, cross-checked to $0.00\%$ against global Differential Evolution) across all $10$ models (`I-pinned`, `I-free`, `I-B insul`, `IV-pinned`, `IV-free`, both Constrained and Unconstrained) using cancellation-free/overflow-free Bruggeman evaluation (zero `RuntimeWarning`s).
2. **Direct verification of reviewer's test point:** Verified $\epsilon_{\mathrm{pin}} = 0, W_{\mathrm{dis}} = 0.15\,\mathrm{K}, \Delta_{\mathrm{wc}} = 0, \alpha_{T_F} = 1.2$ directly in `verify.py` and reported it in Section 4.4: `I-free` ($\rho_{\mathrm{wc},0} = 1000\,\mathrm{k}\Omega$) gives **$45.79\%$** mean rel-RMSE ($66.09\%$ log-RMSE) and `IV-free` ($\rho_{\mathrm{wc},0} = 100\,\mathrm{k}\Omega$) gives **$45.47\%$** mean rel-RMSE ($67.31\%$ log-RMSE).
3. **Companion exact Mean Log-RMSE table & trivial zero-microemulsion baselines:**
   - Added exact trivial constant-resistivity ($x_c \equiv 0$) baselines: $B=0$ 11-parameter optimal flat line = **$50.27\%$** mean rel-RMSE (**$50.92\%$** mean log-RMSE); $B=0$ 0-parameter pinned $\rho(T_{\min})$ = **$81.24\%$** rel / **$123.87\%$** log; $B=B^*$ 7-parameter optimal flat line = **$15.01\%$** rel / **$14.90\%$** log; $B=B^*$ 0-parameter pinned = **$25.85\%$** rel / **$28.16\%$** log.
   - Reported both the primary **Mean Rel-RMSE** global optima and the companion **Mean Log-RMSE** constrained global optima (`I-free`: $45.45\%$ log / $72.92\%$ rel; `I-B insul`: $45.46\%$ log / $72.97\%$ rel; `IV-free`: $46.13\%$ log / $74.38\%$ rel), fully reconciling the previous $73.0\% / 74.4\%$ numbers.
4. **Old vs. new Section 4.4 numbers (primary Mean Rel-RMSE global optima):**

| Model & Regime | Old Rel-RMSE (from log fit) | New Global Rel-RMSE (exact rel fit) | New Log-RMSE at Rel Optimum | Key Updated Parameters & Diagnosis |
| :--- | ---: | ---: | ---: | :--- |
| `I-pinned` Constrained (5p) | $61.4\%$ ($B^*=56.9\%$) | **$57.80\%$** ($B^*=94.5\%$) | $111.76\%$ | $\epsilon_{\mathrm{pin}}=0.1023, W_{\mathrm{dis}}=0.0322, \rho_{\mathrm{wc},0}=33.03, \Delta_{\mathrm{wc}}=0.1110, \alpha_{T_F}=1.2000$; $x_c^{\max}=0.000$ for $n_s \ge 2.09$ |
| `I-pinned` Unconstrained (5p) | $59.3\%$ ($B^*=110.9\%$) | **$24.28\%$** ($B^*=16.3\%$) | $30.02\%$ | Previously trapped in local minimum; true optimum hits $W_{\mathrm{dis}}=5.00\,\mathrm{K}$ ($33\,T_D$), $\alpha_{T_F}=2.406$, $\mu_{\mathrm{FL}}(3.01)=784\,\mathrm{m^2/Vs}$, $x_c\in[0.438,0.506]$ |
| `I-free` Constrained (16p) | $73.0\%$ | **$45.79\%$** | $66.09\%$ | Only $4.5\,\mathrm{pts}$ below $50.27\%$ flat line; hits $\epsilon_{\mathrm{pin}}=0, \Delta_{\mathrm{wc}}=0, \alpha_{T_F}=1.20$; $x_c^{\max}=0.013, 0.003$ and flat $\rho_{\max}=0.83, 0.40$ vs $4.12, 2.44\,\mathrm{k}\Omega$ at $2.64, 3.01$ |
| `I-free` Unconstrained (16p) | $18.3\%$ | **$17.01\%$** | $18.29\%$ | $W_{\mathrm{dis}}=19.82\,\mathrm{K}$ ($132\,T_D$), $\alpha_{T_F}=2.738$, $\mu_{\mathrm{FL}}(3.01)=1860\,\mathrm{m^2/Vs}$ ($7.8\,\mu_{\max}$), $x_c\in[0.482,0.500]$ |
| `I-B insul` Constrained (14p) | *(not listed)* | **$45.83\%$** | $66.15\%$ | Only $4.4\,\mathrm{pts}$ below $50.27\%$ flat line; $\epsilon_{\mathrm{pin}}=0, W_{\mathrm{dis}}=0.1327, \alpha_{T_F}=1.2000$ |
| `I-B insul` Unconstrained (14p) | $29.4\%$ | **$26.17\%$** | $29.41\%$ | $W_{\mathrm{dis}}=20.00\,\mathrm{K}$, $\alpha_{T_F}=2.539$, $\mu_{\mathrm{FL}}(3.01)=1367\,\mathrm{m^2/Vs}$, $x_c\in[0.480,0.497]$ |
| `IV-pinned` Constrained (5p) | *(not listed)* | **$56.60\%$** ($B^*=27.2\%$) | $131.24\%$ | Hits $4/5$ bounds; $B^*$ ($27.2\%$) worse than 0-param pinned flat line ($25.85\%$) |
| `IV-pinned` Unconstrained (5p) | *(not listed)* | **$28.90\%$** ($B^*=20.2\%$) | $30.31\%$ | $\epsilon_{\mathrm{pin}}=0.862$ forces $x_c\in[0.621,1.000]$ everywhere; $\alpha_{T_F}=2.196$, $\mu_{\mathrm{FL}}(3.01)=1136\,\mathrm{m^2/Vs}$ |
| `IV-free` Constrained (16p) | $74.4\%$ | **$44.95\%$** | $68.27\%$ | Only $5.3\,\mathrm{pts}$ below $50.27\%$ flat line; hits $4/5$ bounds ($\epsilon_{\mathrm{pin}}=W_{\mathrm{dis}}=0.15, \Delta_{\mathrm{wc}}=0, \alpha_{T_F}=1.20$); unphysical $x_c(T_{\min})=0.608$ at $0.92$; misses $\rho_{\max}$ ($1.67, 0.73$ vs $4.12, 2.44\,\mathrm{k}\Omega$) and $T_{\max}$ ($1.8\text{--}2.0\times$) |
| `IV-free` Unconstrained (16p) | $15.7\%$ | **$14.95\%$** | $16.73\%$ | Wrong-sign $\epsilon_{\mathrm{pin}}=-0.3842\,\mathrm{K}$, $\alpha_{T_F}=2.334$, $\Delta_{\mathrm{wc}}=0$, percolating stripes at $x_c\le 0.124$ |

5. **Complete parameter disclosure & updated assertions:** Added a table listing all $11$ fitted $\rho_{\mathrm{FL}, i}$ values for every 14–16-parameter model, added a representative curve-level peak-height / peak-temperature diagnostic table for the constrained models, and updated all assertions in `verify.py` (lines 1018–1044) to match the refitted global optima and companion log-RMSE optima.

---

## Reviewer Request 2: Justify or Remove the $\eta \propto 1/T$ Claim Above $T_m^{\mathrm{cl}}$ in Obstruction 2

**Request:**
> "Please justify or remove the statement in obstruction 2 that resistivity must fall above T_m^cl because eta ~ 1/T. Spivak and Kivelson (Eq. 22) give that law for E_F < T, whereas your T_m^cl of 0.17-0.30 K lies below your measured T_F at those densities."

**Changes made in `SOLUTION.md` (Result item 2, Section 2, Comparison with known results) and `verify.py` (Pillar 2):**
1. **Removed** the erroneous statement in Obstruction 2 that post-melting viscosity $\eta \propto 1/T$ forces $d\rho/dT < 0$ above $T_m^{\mathrm{cl}}$.
2. **Explicit temperature hierarchy verified across all $11$ densities:** Verified directly in `verify.py` and stated in `SOLUTION.md`:
   $$T_m^{\mathrm{cl}}(\Gamma_m = 137) = 0.165\text{--}0.298\,\mathrm{K} \;<\; T_F^{\mathrm{exp}} = 0.272\text{--}1.093\,\mathrm{K} \;\lesssim\; T_{\max} = 0.085\text{--}1.224\,\mathrm{K} \;<\; \sqrt{T_F^{\mathrm{exp}} V_C} = 2.47\text{--}6.68\,\mathrm{K} \;<\; V_C = 22.5\text{--}40.8\,\mathrm{K}$$
   (and $T_m^{\mathrm{cl}}(\Gamma_m = 120) = 0.188\text{--}0.340\,\mathrm{K} < T_F^{\mathrm{exp}}$ at every density).
3. **Accurate regime separation from Spivak & Kivelson [arXiv:cond-mat/0510422]:** Explicitly distinguished the nondegenerate semiquantum regime $E_F < T < \sqrt{E_F V}$ where Eq. (22) ($\eta \propto 1/T$) applies (which begins only above $T_F^{\mathrm{exp}}$, near or above $T_{\max}$) from the intervening degenerate liquid window $T_m^{\mathrm{cl}} < T < T_F^{\mathrm{exp}}$, where hydrodynamic FL viscosity obeys $\eta_{\mathrm{FL}} \propto 1/T^2$ [Eqs. (19)–(20)] and non-WC liquid mechanisms are not barred from producing $d\rho/dT > 0$. Clarified what Obstruction 2 actually proves: because bulk 2D Wigner crystals are thermally melted above $T_m^{\mathrm{cl}}$ (and quantum zero-point fluctuations further lower melting below $T_m^{\mathrm{cl}}$, Clark et al. [arXiv:0905.4515]), the Pomeranchuk crystal-growth mechanism ($dx_c/dT > 0$) cannot drive the $48.5\%\text{--}86.5\%$ of the resistivity rise occurring above $T_m^{\mathrm{cl}}(\Gamma_m = 137)$ (and still $40.3\%\text{--}83.2\%$ at $\Gamma_m = 125$, $36.6\%\text{--}81.5\%$ at $\Gamma_m = 120$).
4. **Citation fix:** Corrected the Stokes drag citation in Section 4.3 from Eq. (15) to **Eq. (16)** of Spivak & Kivelson [arXiv:cond-mat/0510422].

---

## Reviewer Request 3: Narrow Headline Claim and/or Derive/Test Hard-Disk Droplet and Density-Fluctuation Assumptions

**Request:**
> "Please narrow the headline claim (title, Result) to the specific models and assumptions tested, or derive the assumptions it depends on. These include hard-disk droplets with N_el >= 10 and x_c <= 0.35, and the use near 1e10 cm^-2 of a density-fluctuation bound obtained from oscillations at about 1.7e11 cm^-2."

**Changes made (both narrowing the claim explicitly AND deriving/sensitivity-testing both assumptions):**
1. **Narrowed title, `## Result`, `## Claim`, and `## Which open part`:**
   - Old title: *Quantitative Analysis of Resistivity in a 2D Electron Liquid–Crystal Microemulsion (PC-007239)*
   - New title: *Quantitative Test of QMC-Anchored Pomeranchuk Microemulsion Transport Models Against 2D Silicon Resistivity Maxima (PC-007239)*
   - Explicitly enumerated in `## Result` and `## Claim` the exact four tested transport models and underlying assumptions, and added an explicit **Scope boundary** paragraph delineating mechanisms outside scope (sub-mesoscopic spin droplets $N_{\mathrm{el}} \sim 1\text{--}4$, resonant non-hard-disk scatterers, strongly nonlinear depletion-regime disorder near $n_c$, and uniform strongly correlated FL / Wigner–Mott / band-flattening theories).
2. **Hard-disk droplets ($N_{\mathrm{el}} \ge 10$, $x_c \le 0.35$) grounded and sensitivity-tested (Section 4.2 & `verify.py` [4A-ii]):**
   - Grounded $N_{\mathrm{el}} \gg 1$ directly in Spivak & Kivelson [arXiv:cond-mat/0510422] Section IV, which explicitly restricts the bubble liquid to $n_s L_B^2 \gg 1$.
   - Added a full sensitivity table across $N_{\mathrm{el}} \in \{4, 7, 10, 19, 37\}$ and $x_c \in \{0.20, 0.35, 0.50\}$ (up to the 2D percolation threshold) plus the 2D $s$-wave unitarity check ($0.575\,\mathrm{k}\Omega$ at $N_{\mathrm{el}}=10, x_c=0.35$): all $11/11$ measured curves still exceed the hard-disk bound at $N_{\mathrm{el}}=7, x_c=0.35$ ($1.741\,\mathrm{k}\Omega$) and at $N_{\mathrm{el}}=10, x_c=0.50$ ($2.019\,\mathrm{k}\Omega$), and $10/11$ exceed it even at $N_{\mathrm{el}}=4, x_c=0.50$ ($3.484\,\mathrm{k}\Omega$).
3. **Lower-density SdH bounds, explicit linear-screening transfer derivation, and puddle sensitivity sweep (Section 3 & `verify.py` [3A]):**
   - Fixed a minor rounding typo in the $\nu = 72$ Dingle exponent (`4.44` $\to$ `4.41`).
   - Added two direct lower-density SdH inhomogeneous-broadening bounds from Melnikov et al. [arXiv:1604.08527] Fig. 3 on the exact same device: $n_s = 9.10\times 10^{10}\,\mathrm{cm^{-2}}$ ($\nu = 24 \implies \delta n_{\mathrm{LR}} \le 0.572\times 10^{10}\,\mathrm{cm^{-2}}$) and $n_s = 4.30\times 10^{10}\,\mathrm{cm^{-2}}$ ($\nu = 10$, only $1.4\times$ above $3.01\times 10^{10} \implies \delta n_{\mathrm{LR}} \le \mathbf{0.783\times 10^{10}\,\mathrm{cm^{-2}}}$).
   - Derived the linear electrostatic screening transfer of a quenched remote-impurity layer ($z_i = 150\,\mathrm{nm}$, gate $d_{\mathrm{eff}} = 1110\,\mathrm{nm}$) including the full negative QMC inverse compressibility $\alpha_{\mathrm{FL}}(r_s)$: because $V_C(q_{\mathrm{typ}}) = 537.1\,\mathrm{Ha}^* a_B^2 \gg |\alpha_{\mathrm{FL}}(r_s)| = 4.15\text{--}30.84\,\mathrm{Ha}^* a_B^2$, linear screening amplifies $\delta n_{\mathrm{LR}}$ from $17.41\times 10^{10}$ to $3.01\times 10^{10}\,\mathrm{cm^{-2}}$ by only $+4.5\%$ ($\le 0.478\times 10^{10}$) and to $0.92\times 10^{10}\,\mathrm{cm^{-2}}$ by $+13.0\%$ ($\le 0.517\times 10^{10}$), while explicitly noting that nonlinear screening/depletion can enter near $n_c \approx 0.88\times 10^{10}\,\mathrm{cm^{-2}}$.
   - Added a Gaussian puddle sensitivity sweep over $\sigma_n = 0.457\text{--}2.00\times 10^{10}\,\mathrm{cm^{-2}}$, showing that even at the direct $4.30\times 10^{10}$ SdH bound ($0.783\times 10^{10}$) or $\mu_q$ bound ($0.837\times 10^{10}$), $x_c(2.64) \le 2.71\times 10^{-3}$ ($4.63\times 10^{-3}$) and $x_c(3.01) \le 5.71\times 10^{-4}$ ($1.17\times 10^{-3}$), whereas achieving $x_c \approx 0.10$ at $3.01\times 10^{10}$ requires $\sigma_n \approx 2.0\times 10^{10}\,\mathrm{cm^{-2}}$, which would deplete $33.0\%$ of the sample at $n_c^{\mathrm{exp}} = 0.88\times 10^{10}\,\mathrm{cm^{-2}}$.

---

## Additional Housekeeping & Integrity Checks
- Verified every single cited reference in `SOLUTION.md` directly from downloaded primary arXiv PDFs/LaTeX sources (trimmed two unused references from the prior list, keeping 18 directly inspected primary sources).
- Updated `Comparison with known results` to reference Issue `#13059` accurately.
- Confirmed `/workspace/submission/PC-007239/verify.py` uses Python 3 standard library, `numpy`, and `scipy` only (no `numba`, no network), runs cleanly from `/tmp` with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` in **$86.1\,\mathrm{s}$** ($< 5\,\mathrm{min}$), produces zero warnings, and passes all assertions with exit code `0`.
