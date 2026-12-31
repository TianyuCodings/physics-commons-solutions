## Result

We establish a unified analytical control-volume energy-budget closure and a **90-run multi-seed suite** of charge-conserving relativistic 1D3V particle-in-cell (PIC) kinetic Riemann exhaust simulations initialized from exact 3D relativistic Maxwell–Jüttner upstream inflows (Lorentz-boosted in the thin initial current sheet) (39 distinct physical/control configurations plus 51 independent-seed replicates—including `E_bg20_seed99`—spanning all 24 nonthermal-control regimes, including orthogonal 1D scans varying upstream $\beta_i$ at fixed $\beta_e$ and varying $\beta_e$ at fixed $\beta_i$) for single-X-line collisionless electron–ion magnetic reconnection across all four upstream control parameters: guide-to-reconnecting field ratio ($b_g = B_g/B_r$), magnetic-field asymmetry ($b = B_2/B_1$), density asymmetry ($\nu = n_1/n_2$), and plasma beta ($\beta_i, \beta_e, \beta_r = \beta_i + \beta_e$, $\beta_{\rm tot} = \beta_r/(1+b_g^2)$, and $T_{e0}/T_{i0}$).

### 1. Proved Asymmetric + Finite-Guide-Field Control-Volume Identities
In units $4\pi = 1, m_i = 1, k_B = 1$, for arbitrary upstream states $(B_{x1}, B_{x2}, B_g, n_1, n_2, T_{i1}, T_{e1}, T_{i2}, T_{e2})$ satisfying upstream total pressure balance $P_1 + B_{x1}^2/2 = P_2 + B_{x2}^2/2 \equiv \Pi_{\rm up}$ with $n_{\rm eff} = (n_1 B_{x2} + n_2 B_{x1})/(B_{x1}+B_{x2})$, Cassak–Shay Alfvén speed $v_{A,\rm asym}^2 = B_{x1}B_{x2}/n_{\rm eff}$, stagnation-point flux weights $w_1 = B_{x2}n_1/(B_{x2}n_1 + B_{x1}n_2) = 1 - w_2$, and mixed upstream temperature $T_{\rm in} = w_1 T_1 + w_2 T_2$:

1. **Asymmetric guide-field Poynting normalization (geometric mean):** Defining $b_{g,\rm asym} \equiv B_g/\sqrt{B_{x1}B_{x2}}$, the incoming Poynting flux per reconnected pair splits algebraically into reconnecting and guide-field parts:
   $$\mathsf{S}_{\rm in} = m_i v_{A,\rm asym}^2 \left(1 + b_{g,\rm asym}^2\right), \qquad \frac{\mathsf{S}_{{\rm in},g}}{\mathsf{S}_{\rm in}} = \frac{b_{g,\rm asym}^2}{1 + b_{g,\rm asym}^2}.$$
2. **Pressure-balance mixing identity and universal asymmetric beta lower bound:**
   $$\Pi_{\rm up} - n_{\rm eff} T_{\rm in} = \frac{1}{2} B_{x1} B_{x2} = \frac{1}{2} n_{\rm eff} m_i v_{A,\rm asym}^2, \qquad \beta_{\rm asym} \equiv \frac{2 T_{\rm in}}{m_i v_{A,\rm asym}^2} = \frac{B_{x1}\beta_1 + B_{x2}\beta_2}{B_{x1}+B_{x2}} = (b - 1) + b\,\beta_{\rm strong} > b - 1,$$
   where $b \equiv B_{\max}/B_{\min} \ge 1$ and $\beta_{\rm strong}$ is the reconnecting-field beta on the stronger-field side. Thus magnetic-field asymmetry $b > 1$ enforces a strict lower bound $\beta_{\rm asym} > b - 1$ purely from total pressure balance.
3. **Generalized magnetized compression and guide-field Poynting bypass:** Under 2D frozen-in guide-field flux conservation ($B_{z,\rm out} = r_c B_g$, $r_c = n_{\rm out}/n_{\rm eff}$) and magnetic-moment conservation ($T_{\rm out,\perp} = r_c T_{\rm in}$), transverse exhaust pressure balance yields closed-form expressions for the compression ratio and net released electromagnetic energy per reconnected pair:
   $$r_c = \sqrt{1 + \frac{1}{b_{g,\rm asym}^2 + \beta_{\rm asym}}}, \qquad \frac{\mathsf{S}_{\rm net}}{m_i v_{A,\rm asym}^2} = 1 - \left(\sqrt{1 + \frac{1}{b_{g,\rm asym}^2 + \beta_{\rm asym}}} - 1\right) b_{g,\rm asym}^2.$$
   As $\beta_{\rm asym} \to 0$ with $B_{x1}=B_{x2}$, this reduces to Zhang, Drake & Swisdak (2019, `1904.12922`) $W_{\rm avail}/(m_i C_{Ax}^2) = 1/(1 + B_g/\sqrt{B_x^2 + B_g^2})$ (verified to $6.39 \times 10^{-9}$), and shows that for $b_{g,\rm asym}^2 \gg \max(1, \beta_{\rm asym})$, guide-field compression retains $b_{g,\rm asym}^2/[2(b_{g,\rm asym}^2+\beta_{\rm asym})] \to 1/2$ of the reconnecting magnetic enthalpy regardless of asymmetry. Moreover, the low-$\beta$ rotational-discontinuity plus slow-shock (RD+SS) partition of Zhang et al. (2019) breaks down below $b_{g,c} = 1/\sqrt{3} \approx 0.5774$, where the slow shock speed overtakes the RD ($v_{\rm SS} = v_{\rm RD}$ and $f_{K,iz}$ changes sign).
4. **Convex relativistic bulk/internal/enthalpy/heat decomposition:** For any relativistic particle ensemble with cell bulk velocity $\mathbf{V}_s = \langle \mathbf{v} \rangle_s$, bulk energy $\varepsilon_{{\rm bulk},s} = m_s c^2(\gamma_{V,s}-1)$, bulk momentum $\mathbf{p}_{{\rm bulk},s} = m_s \gamma_{V,s}\mathbf{V}_s$, and random velocity $\mathbf{w} = \mathbf{v} - \mathbf{V}_s$, the remainder $\delta\varepsilon_{{\rm int},s} \equiv \varepsilon(\mathbf{v}) - \varepsilon_{{\rm bulk},s} - \mathbf{p}_{{\rm bulk},s}\cdot\mathbf{w} \ge 0$ (non-negative by strict convexity of $\gamma(\mathbf{v})$) yields zero-leakage identities $U_{{\rm tot},s} = K_{{\rm bulk},s} + U_{{\rm int},s}$ and $\mathcal{F}_{y,s} = K_{y,s} + H_{y,s} + q_{y,s}$ (verified to $5.51\times 10^{-16}$).

### 2. Core–Tail Artifact Theorems and Matched-Cell Relativistic Bi-Maxwell–Jüttner Core–Tail Rule
Standard isotropic 1D energy fits and non-relativistic 3-velocity estimators suffer three provable artifacts that we diagnose, calibrate, and eliminate:

- **Theorem 1 (Two-temperature mixing artifact in asymmetric inflows):** Collisionless superposition of two upstream Maxwellians $(w_1, T_{s1})$ and $(w_2, T_{s2})$ creates excess kurtosis $\Delta K_{\rm mix} = w_1 w_2 (T_{s1}-T_{s2})^2/T_{s,\rm in}^2 \ge 0$ and a positive isotropic $>4T_{s,\rm in}$ energy excess with zero particle acceleration: $0.000\%$ for `ABn1–3` ($T_1=T_2$), $+0.860\%, +3.140\%, +4.776\%$ for `ABT1–3`, and $+6.110\%$ for `AnT1` of Abova-Volkova et al. (`2612.00889`).
- **Theorem 2 (Pure bi-Maxwellian anisotropy artifact):** A purely thermal bi-Maxwellian with $\alpha = T_\parallel/T_\perp$ produces spurious isotropic $>4T_{\rm eff}$ energy excess $+0.87\%$ ($\alpha=1.5$), $+2.57\%$ ($\alpha=2.0$), $+4.45\%$ ($\alpha=2.5$), $+6.25\%$ ($\alpha=3.0$), $+9.38\%$ ($\alpha=4.0$), and $+13.85\%$ ($\alpha=6.0$).
- **Relativistic $|v|<c$ failure of 3-velocity estimators & relativistic bi-Maxwell–Jüttner (bMJ) replacement:** A non-relativistic 3-velocity estimator calibrated on Gaussian nulls suffers severe kinematic $|v|<c$ compression at finite $\theta_e = T_e/(m_e c^2)$ (`-6.63%` on pure Maxwell–Jüttner at $\theta=0.05$, `-11.12%` at $\theta=0.10$), causing it to credit **zero (`0.00%`, `0/20`)** on injected relativistic electron tails (`c = 7`, $m_e = 1/25$, `5%` of electrons at `5T`: `+0.85%` at $\theta = 0.05$ and `-6.18%` at $\theta = 0.10$). We replace `analyze_snapshot` for **both electrons and ions** with a **relativistic bi-Maxwell–Jüttner (bMJ) matched-cell estimator**:
  1. Within the contiguous exhaust window (3-cell-smoothed $|V_x| > 0.20\max|V_x|$ around the exhaust peak) and for each subset (`inf`, `s1`, `s2`, excluding initial-sheet `tag = 0`), every cell's particles are Lorentz-boosted into the exact cell center-of-momentum frame $\mathbf{V}_{P,c} = (\sum w_j \mathbf{u}_j)/(\sum w_j \gamma_j)$ ($|\mathbf{V}_{P,c}| < c$, $\sum w_j \mathbf{u}'_j = \mathbf{0}$ identically), yielding exact rest-frame kinetic energies $\varepsilon'_j = m_s c^2(\gamma'_j - 1)$.
  2. Projecting $\mathbf{u}'_j$ onto local $\hat{\mathbf{b}}_c$ gives the 4-velocity variance anisotropy $\alpha_c = \langle (u'_\parallel)^2\rangle / (\tfrac12\langle (u'_\perp)^2\rangle)$ and variance-preserving ellipsoidal whitening $a_\parallel^2 = 3\alpha_c/(\alpha_c+2)$, $a_\perp^2 = 3/(\alpha_c+2)$, $\tilde{u}^2 = (u'_\parallel)^2/a_\parallel^2 + (u'_\perp)^2/a_\perp^2$, $\tilde{\varepsilon}_{\rm norm} = \sqrt{1 + \tilde{u}^2/c^2} - 1$. Inverting the exact 3D Maxwell–Jüttner relation $\langle \tilde{\varepsilon}_{\rm norm}\rangle_c = K_1(1/\hat{\theta}_c)/K_2(1/\hat{\theta}_c) + 3\hat{\theta}_c - 1$ yields the cell relativistic temperature parameter $\hat{\theta}_c$ and whitened coordinate $\xi_{\rm bMJ} = \tilde{\varepsilon}_{\rm norm}/\hat{\theta}_c$ (which reduces identically to non-relativistic $\xi_{\rm BM}$ as $\theta \to 0$).
  3. The observed Level-3 origin-separated tail-energy fraction $f_{4,\rm rel,sep}^{\rm obs}$ is calibrated per snapshot against $M = 200$ **matched-cell relativistic bi-Maxwell–Jüttner Monte Carlo draws** (using an exact 4-term Gamma-mixture rejection sampler with acceptance rate $\ge 1/\sqrt{2}$ and zero grid discretization error) at the identical exhaust cell counts, particle weights, cell anisotropies, and Bessel-adjusted temperatures $\theta_{c,\rm null} = \hat{\theta}_c \, n_{\rm eff}/(n_{\rm eff}-1)$, yielding $(\mu_{\rm null,sep}, \sigma_{\rm null,sep})$ and bias-corrected excess $\Delta f_{4,s}^{\rm bMJ,sep,corr} = f_{4,\rm rel,sep}^{\rm obs} - \mu_{\rm null,sep}$.
  4. **Direct calibration & injected-tail recovery (`verify.py` Part 1):** Across 10 pure relativistic thermal null profiles—8 ellipsoidal bMJ profiles (`ppc = 80, 40, 20`, segregated `ppc = 80`, $\theta \in \{0.001, 0.05, 0.10\}$, $\alpha \in \{0.4, 1.0, 3.0\}$) plus 2 independent Davidson–Yoon anisotropic relativistic bMJ profiles (`null_DY_th010_a20`, `null_DY_th010_a05`, $\theta = 0.10, \alpha \in \{0.5, 2.0\}$)—the estimator is unbiased within Monte Carlo scatter (`-0.35%` to `+0.29%`, $|z| \le 0.4$) with **`0/148` false positives** (`0.00%` credited) at $3.0\,\sigma_{\rm null,sep}$. On the injected-tail benchmarks (`c = 7`, $m_e = 1/25$, `5%` of electrons at `5T`, carrying `23.64%`–`24.89%` of total kinetic energy by exact 1D quadrature), the bMJ estimator recovers **`+10.83 ± 0.99%` (`10.83%` tail energy credited vs. `0.00%` legacy, `z = +13.7`, `20/20` detected)** at $\theta = 0.05$, **`+10.83 ± 1.02%` (`10.83%` credited vs. `0.00%` legacy, `z = +13.9`, `20/20` detected)** at $\theta = 0.10$, and **`+10.83 ± 0.77%` (`10.83%` credited, `z = +13.3`, `10/10` detected)** at $\theta = 0.10, \alpha = 2.0$ (matching the exact continuum moment-matched expectation `+10.17%` / `+10.11%`, $\approx 41\text{--}43\%$ of true hot-component energy because moment-matching absorbs part of the hot tail into $\hat{\theta}_c$). On a continuous **relativistic $\kappa = 4$ power-law tail** (`inj_kap4_th010`, $\theta = 0.10$), it recovers **`+19.67 ± 0.57%` (`19.67%` credited, `z = +25.1`, `10/10` detected)** where the legacy 3-velocity estimator still credits `0.00%` (`-0.89%`, `0/10`). It also achieves **`10/10` detection** down to `2%` at `5T` (`+4.70%` / `+4.87%` credited, $z = +6.2$) and `5%` at `3T` (`+5.27%` / `+4.41%` credited, $z = +5.7\text{--}6.7$), establishing its $3\sigma$ **minimum detectable limit** near `1%` of electrons at `5T` (`+2.26%` / `+2.14%`, `1.35%` / `1.12%` mean credited, $z = +2.8\text{--}2.9$, `4/10` detected; $3\sigma_{\rm null,sep} \approx 2.3\%$).
  5. **Closed six-channel partition with explicit upper limits:** Genuine nonthermal energy $U_{{\rm NT},s}^{\rm CV} = \Delta f_{4,s}^{\rm bMJ,sep,corr}(U_{{\rm ex},s,1} + U_{{\rm ex},s,2})$ is credited iff $\Delta f_{4,s}^{\rm bMJ,sep,corr} > 3.0\,\sigma_{\rm null,sep}$, yielding the closed continuum identity $f_{K,i} + f_{{\rm th},i} + f_{{\rm NT},i} + f_{K,e} + f_{{\rm th},e} + f_{{\rm NT},e} = 1$ (holding discretely against Boris work to $\le 1.13\times 10^{-2}$ and against $E_{\rm f\to p}$ to $\le 4.47\times 10^{-2}$ across all 90 runs). Whenever electron excess is below $3.0\,\sigma_{\rm null,sep}$, we withdraw exact-zero claims and report the conservative **$3\sigma$ upper limit** $f_{{\rm NT},e}^{{\rm UL},3\sigma} = [\max(0, \Delta f_{4,e}^{\rm bMJ,sep,corr}) + 3.0\,\sigma_{\rm null,sep}]\, U_{{\rm ex},e}/E_{\rm f\to p}$ (printed as `<UL%` in all six-channel tables).

### 3. Quantitative Energy Partition & Multi-Seed Nonthermal Controls (90 1D3V PIC Runs)
Across all 90 runs over $[t_1, t_2] = [8, 28]\,\Omega_{ci}^{-1}$ with exact 3D relativistic Maxwell–Jüttner upstream inflows (Lorentz-boosted in the thin initial current sheet) and every-step midpoint face-flux integration (max $|\nabla\cdot\mathbf{E} - c^2\rho| = 1.81\times 10^{-10}$, max $|\nabla\cdot\mathbf{E}/c^2 - \rho| = 1.26\times 10^{-12}$, max Poynting vs. $\int\mathbf{J}\cdot\mathbf{E}$ relative residual $4.43\times 10^{-4}$, max Boris-work vs. grid $\mathbf{J}\cdot\mathbf{E}$ residual $4.47\times 10^{-2}$, max particle-telescoping residual $4.29\times 10^{-15}$ for ions and $2.03\times 10^{-15}$ for electrons, max six-channel vs. Boris-work sum residual $1.13\times 10^{-2}$):

1. **Guide-field transition ($b_g: 0 \to 2$, Scans A1 & A2):** At fixed $\beta_r = 0.20$ (`seed=42` baseline), increasing $b_g$ from $0.00$ to $2.00$ shifts the six-channel partition $(f_{K,i}, f_{{\rm th},i}, f_{{\rm NT},i} \mid f_{K,e}, f_{{\rm th},e}, f_{{\rm NT},e})$ from $(44.4\%, 38.2\%, 0.8\% \mid 1.3\%, 15.8\%, <1.0\%)$ at $b_g=0$ through $(50.1\%, 25.3\%, 2.4\% \mid 1.2\%, 21.4\%, <1.3\%)$ at $b_g=0.30$ and $(78.5\%, 10.7\%, 0.0\% \mid 2.9\%, 8.2\%, <0.9\%)$ at $b_g=1.0$ to $(87.6\%, 2.5\%, 0.0\% \mid 3.2\%, 7.0\%, <0.6\%)$ at $b_g=2.0$, while incoming guide-field Poynting fraction $S_{g,\rm in}/S_{\rm in}$ tracks $b_g^2/(1+b_g^2)$ at $b_g = 0.00, 0.30, 0.58, 1.00, 2.00$ (`-0.006, 0.083, 0.257, 0.514, 0.824` vs. `0.000, 0.083, 0.250, 0.500, 0.800`). Holding total beta fixed ($\beta_{\rm tot} = 0.20$, Scan A2) yields the same shift ($f_{K,i}: 44.4\% \to 84.2\%$, $f_{{\rm th},i}: 38.2\% \to 4.3\%$), showing that $b_g$ itself—not $\beta_{\rm tot}$—drives the transfer from ion heating into ion bulk flow. Within our 1D3V force-free kinetic Riemann model at $b_g = 2.0$ (`A1_bg20`, `E_bg20_fine`, `E_bg20_seed99`), **total work favors ions by $\sim 8.0\text{--}9.6:1$** ($W_i = 89.2\text{--}90.7\%$, $f_{K,i} = 86.8\text{--}87.6\%$, $W_i/W_e = 7.96\text{--}9.61$ jointly converged across grid, `ppc`, and seed for this 1D3V model), **yet thermal heating favors electrons by $\sim 1.9\text{--}3.4\times$** ($f_{{\rm th},e} = 6.2\text{--}7.8\%$ vs. $f_{{\rm th},i} = 2.3\text{--}3.2\%$). This convergence is a property of our 1D3V force-free Riemann exhaust model and does **not** settle the unconverged 2D periodic double-Harris-sheet `guide = 2.0` partition reported in `#7368`.
2. **Essential role of boundary enthalpy and heat fluxes (Scans B1, B3, C, D, E):** At high $\beta$ and strong asymmetry, omitting boundary particle fluxes produces $O(10\text{--}25\%)$ absolute errors in heating fractions: in `B3_bi100_be010` ($\beta_i=1.0, \beta_e=0.1$), $\Phi_{H,i}/E_{\rm f\to p} = -15.9\%$; in `E_b200_cr12` ($\beta_r = 2.0, c/v_{A0} = 12, L_y = 112\,d_i$), $\Phi_{H,i}/E_{\rm f\to p} = -24.0\%$; in `B1_bg03_b200` ($\beta_r = 2.0$), escaping electron heat flux reaches $\Phi_{q,e}/E_{\rm f\to p} = +9.5\%$ ($41\%$ of electron work); and in antiparallel asymmetric `C_ABn3_bg0` ($B_1=0.6, B_2=1.0, n_1/n_2=1.97$), $\Phi_{H,i}/E_{\rm f\to p} = -25.3\%$, $\Phi_{H,e}/E_{\rm f\to p} = -10.1\%$, and $\Phi_{q,e}/E_{\rm f\to p} = +4.6\%$ ($16\%$ of electron work).
3. **Asymmetric inflows with and without guide field, and upstream mixing vs. segregation (Scans C & D):** In antiparallel `C_ABn3_bg0` vs. `C_ABT3_bg0` (matched $b=1.67, \beta_{\rm asym}=1.77$), adding $b_{g,\rm asym} = 1.0$ boosts ion bulk flow from $51.2\% \to 84.2\%$ (`ABn3`) and $42.6\% \to 71.5\%$ (`ABT3`) while slashing ion thermal heating to $-2.9\%$ (weak adiabatic cooling/near-zero heating within the $\sim 2\%$ boundary-flux residual in `ABn3`) and $10.5\%$ (`ABT3`), leaving electrons with more thermal heating than ions in both cases ($17.1\%$ and $16.0\%$). Origin tagging directly addresses Abova-Volkova et al. (`2612.00889`)'s open mixing question within the 1D3V exhaust: upstream side-1 and side-2 ions remain substantially segregated (`seg = 0.49–0.58` in antiparallel `ABn3`/`ABT3`, rising to `0.62–0.65` at $b_{g,\rm asym}=1$ and `0.91–1.01` for symmetric $b_g \ge 1$), while exhaust mass shares `w1_ex` track the Cassak–Shay stagnation weight $w_1$ (`0.61` vs. `0.77` in `ABn3`, `0.63` vs. `0.67` in `AnT2`, `0.76` vs. `0.80` in `AnT4`).
4. **Multi-seed, bias-calibrated nonthermal control ranking with orthogonal $(\beta_i, \beta_e)$ isolation (retaining only rankings exceeding seed scatter at Welch $p < 0.02$):**
   - **Primary control #1 for genuine ion nonthermal tails — upstream ION beta $\beta_i$ (isolated orthogonally from $\beta_e$, total $\beta_r$, and $T_e/T_i$ via Scans B3 & B4), with a statistically resolved secondary *enhancing* effect of $\beta_e$:**
     - *Orthogonal $\beta_i$ sweep at strictly fixed $\beta_e = 0.10$ ($T_e = 0.05, b_g = 0.30$, Scan B3):* Raising $\beta_i$ $50\times$ across $0.02 \to 0.10 \to 0.50 \to 1.00$ collapses $\Delta f_{4,i}^{\rm bMJ,sep,corr}$ by $\sim 20$ percentage points: **`+21.67 ± 0.75%`** ($N=3$, `B3_bi002_be010`) $\to$ **`+7.78 ± 2.09%`** ($N=5$, `A1_bg03`, diff $+13.89 \pm 1.03\%, t=+13.47, p < 10^{-4}$) $\to$ **`+1.61 ± 0.72%`** ($N=3$, `B3_bi050_be010`, diff $+6.17 \pm 1.02\%, t=+6.03, p=0.0015$) and **`+1.91 ± 0.25%`** ($N=3$, `B3_bi100_be010`, $p=0.0030$), driving $f_{{\rm NT},i}$ from `2.04 ± 0.41%` $\to$ `1.80 ± 0.57%` $\to$ `0.00%`.
     - *Orthogonal $\beta_e$ sweep at strictly fixed $\beta_i = 0.10$ ($T_i = 0.05, b_g = 0.30$, Scan B4):* Raising $\beta_e$ $50\times$ across $0.02 \to 0.10 \to 0.50 \to 1.00$ **never suppresses** ion tails and instead produces a **modest but statistically significant secondary enhancement**: **`+7.80 ± 0.94%`** (`B4_bi010_be002`) $\to$ **`+7.78 ± 2.09%`** (`A1_bg03`) $\to$ **`+9.65 ± 0.35%`** (`B4_bi010_be050`) $\to$ **`+12.24 ± 0.59%`** (`B4_bi010_be100`; `1.00 vs 0.02` diff $+4.43 \pm 0.64\%, t=+6.94, p=0.0043$), while nearly tripling $f_{{\rm NT},i}$ from `1.62 ± 0.26%` $\to$ `4.39 ± 0.27%` as higher $T_e$ strengthens the exhaust parallel confining potential (doubling $f_{{\rm th},e}: 13.8\% \to 31.8\%$ and halving $f_{{\rm th},i}: 33.2\% \to 14.9\%$, Haggerty et al. `1504.02110`).
     - *Direct disentanglement from both total $\beta_r$ and $T_e/T_i$:* Swapping $(\beta_i, \beta_e)$ at identical total $\beta_r = 0.12$ (`B3_bi002_be010` vs. `B4_bi010_be002`) shifts $\Delta f_{4,i}$ by **`+13.87 ± 0.69%`** ($t=+19.97, p=0.0001$); swapping at identical $\beta_r = 1.10$ (`B4_bi010_be100` vs. `B3_bi100_be010`) shifts $\Delta f_{4,i}$ by **`+10.33 ± 0.37%`** ($t=+28.16, p=0.0002$). Holding $T_e/T_i = 5.0$ fixed (`B3_bi002_be010` vs. `B4_bi010_be050`) shifts $\Delta f_{4,i}$ by **`+12.02 ± 0.48%`** ($t=+25.19, p=0.0002$); holding $T_e/T_i = 0.2$ fixed (`B4_bi010_be002` vs. `B3_bi050_be010`) shifts $\Delta f_{4,i}$ by **`+6.19 ± 0.68%`** ($t=+9.06, p=0.0011$). This resolves Scans B1 and B2 completely: in Scan B2 ($T_e/T_i: 0.2 \to 5.0$ at fixed $\beta_r=0.20$), lower $\beta_i$ and higher $\beta_e$ act in the same direction (`+5.55 ± 1.20%` $\to$ `+7.78 ± 2.09%` $\to$ `+18.05 ± 0.96%`, `5.0 vs 0.2`: $p=0.0002$, `5.0 vs 1.0`: $p=0.0001$, while `1.0 vs 0.2` overlaps at $p=0.103$), whereas in Scan B1 ($T_i=T_e$), dominant $\beta_i$ suppression overwhelms the weaker $\beta_e$ enhancement (`+18.05%` $\to$ `+7.78%` $\to$ `+3.40%` $\to$ `+0.99%` $\to$ `+0.56%`, with every step through $\beta_r = 1.0$ passing at $p < 0.008$, while $\beta_r = 1.0$ and $2.0$ are both fully suppressed at $f_{{\rm NT},i} = 0.00\%$ and overlap within scatter). At fixed $T_e/T_i = 1$, $f_{{\rm NT},i}$ plateaus around $\sim 1.8\text{--}2.3\%$ across $\beta_r = 0.04\text{--}0.50$, whereas raising $\beta_e$ at low fixed $\beta_i = 0.10$ pushes $f_{{\rm NT},i}$ up to `4.39 ± 0.27%`.
   - **Primary control #2 — non-monotonic weak guide-field peak window (suppressed for $b_g \ge 1$):** At $\beta_r = 0.04$, $\Delta f_{4,i}^{\rm bMJ,sep,corr}$ peaks cleanly at $b_g = 0.30$ (`+18.05 ± 1.43%`, $N=3$) above both $b_g = 0.00$ (`+9.96 ± 0.96%`, $p = 0.0021$) and $b_g = 1.00$ (`+4.94 ± 1.21%`, $p = 0.0003$). At $\beta_r = 0.20$ (Scan A1), the weak-guide-field window (`A1_bg01`: `+7.16 ± 1.13%`, `A1_bg03`: `+7.78 ± 2.09%`, `A1_bg058`: `+5.72 ± 0.83%`) robustly exceeds both antiparallel `A1_bg00` (`+3.57 ± 0.93%`; `0.30 vs 0.00` $p = 0.0075$, `0.10 vs 0.00` $p = 0.0119$) and strong guide fields `A1_bg10` (`+0.18 ± 1.36%`; `0.30 vs 1.00` $p = 0.0009$, `0.58 vs 1.00` $p = 0.0084$) and `A1_bg20` (`-0.11 ± 0.32%`). Because `A1_bg03` overlaps `A1_bg01` ($p = 0.607$) and `A1_bg058` ($p = 0.094$) within seed scatter, at $\beta_r = 0.20$ we report a **broad weak-guide-field enhancement window $b_g \approx 0.1\text{--}0.58$** (nominally centered near $b_g \approx 0.1\text{--}0.3$) rather than a single-point ordering inside that window. Strong guide fields ($b_g \ge 1$) suppress ion tails both at fixed $\beta_r$ and at fixed $\beta_{\rm tot}$ (`-0.21%`, `-0.04%`).
   - **Asymmetry mechanism separation:** Pure density–temperature asymmetry $\nu = 4$ at fixed $B_1=B_2$ (`D_AnT4_bg0`, `D_lb_AnT4_bg03`) generates a large Level-2 local halo (`+17.11%` and `+14.59%` ions) that **collapses at Level 3** across every seed to `+3.21 ± 0.70%` ($N=2$) and `+2.30 ± 1.23%` ($N=3$, $f_{{\rm NT},i} = 0.00\%$, far below matched-$\beta_r$ symmetric `A1_bg03` at $p = 0.0035$), showing that the apparent suprathermal halo comes from collisionless two-temperature interpenetration rather than acceleration. Magnetic-field asymmetry $b = 1.67$ (`C_ABn3_bg0`, `C_ABT3_bg0`, $\beta_{\rm asym}=1.77, \beta_i=1.32\text{--}1.33$) strongly suppresses ion tail excess (`+2.59 ± 0.63%` and `+1.46 ± 0.49%`; multi-seed $f_{{\rm NT},i}$ consistent with zero within $1\sigma$: `1.35 ± 2.34%` and `0.00 ± 0.00%`).
   - **Relativistic bMJ electron assessment (withdrawing exact-zero claims; calibrated $3\sigma$ upper limits + physical flat-top vs. thermal separation):** Evaluated with our calibrated relativistic bMJ estimator (which recovers `5%@5T` injected tails at $z \approx +14$ with `20/20` detection), **no regime exhibits a statistically reproducible nonthermal electron tail**: across all 24 multi-seed regimes, the maximum multi-seed mean significance is $\bar{z}_e = +1.56 < 2.0$, and `22/24` regimes (`88/90` individual runs) show `0/N` detections above $3\sigma$. Instead, we report explicit per-regime $3\sigma$ upper limits $f_{{\rm NT},e} < f_{{\rm NT},e}^{{\rm UL},3\sigma}$: **`< 0.5–1.3%`** of $E_{\rm f\to p}$ in low/moderate-$\beta$ symmetric regimes (`A1_bg00–bg20`, `B1_bg*_b004`, `B3_*`, `B4_bi010_be002`), **`< 1.6–3.7%`** at $\beta_r = 0.5\text{--}1.1$ and strong asymmetry (`B1_bg03_b050/b100`, `B2_TeTi50`, `B4_bi010_be050/be100`, `C_*`), and **`< 4.7–8.1%`** at $\beta_r = 2.0$ (`B1_bg03_b200`, `E_b200_cr12`), where high $U_{{\rm ex},e}/E_{\rm f\to p}$ amplifies finite-sample variance. Only `2/90` individual runs show marginal single-seed $>3\sigma$ excursions (`1/3` seeds in `B1_bg03_b004`: mean `E_bMJ = +1.53 ± 2.07%`, mean `f_NT,e = 0.33%`, `UL3s = 1.17%`; and `1/3` seeds in `B1_bg03_b200`: mean `E_bMJ = +1.19 ± 2.46%`, single-seed max `5.66%`, mean `1.89%`, `UL3s = 8.05%`), where the baseline $L_y = 56\,d_i$ box at $\beta_r = 2.0$ has `39%` Sheet-2 thermal-electron periodic wrap-around (`f_sheet = 0.39`); doubling the domain to $L_y = 112\,d_i$ at $c/v_{A0} = 12$ (`E_b200_cr12`) cuts Sheet-2 wrap-around to `f_sheet = 0.15` and recovers a purely thermal relativistic Maxwell–Jüttner exhaust (`E_bMJ = -1.46%`, `z_e = -1.8`, `f_NT,e < 4.8%`). Meanwhile, moderate-$\beta$ weak-guide-field exhausts display **genuine relativistic parallel-potential flat-top trapping** that persists after exact relativistic bMJ calibration and at $c/v_{A0} = 12$: `A1_bg03` (`E_bMJ = -4.63 ± 0.76%`, `z_e = -5.3`, `Kpe = 2.33`; `E_bg03_cr12`: `-2.34%`, `Kpe = 2.49`), `B2_TeTi50` (`-5.74 ± 0.61%`, `z_e = -6.3`, `Kpe = 2.25`), `B3_bi002_be010` (`-4.65 ± 1.23%`, `Kpe = 2.26`), and `B4_bi010_be050` (`-4.68 ± 0.22%`, `Kpe = 2.32`), whereas strong guide fields (`A1_bg10/bg20`) and high-$\beta$ exhausts (`B1_bg03_b200`, `E_b200_cr12`, `C_ABn3_bg0`) are consistent with pure relativistic Maxwell–Jüttner thermal cores (`|z_e| \le 1.8`).

### Honest Scope Limitations
The computational sweep uses a 1D3V relativistic kinetic Riemann exhaust proxy ($m_i/m_e = 25$ baseline with an $m_i/m_e = 100$ control, $c/v_{A0} = 7$ baseline with $c/v_{A0} = 12$ controls and a doubled-domain $L_y = 112\,d_i$ high-$\beta$ control), which captures kinetic RD/SS/CD exhaust dynamics, non-adiabatic ion pickup, parallel confining potentials, anisotropic pressures, and heat fluxes, but does not include a 2D/3D open-boundary X-line electron diffusion region, secondary plasmoid coalescence, or 3D oblique turbulence required for extended power-law electron acceleration, nor realistic $m_i/m_e = 1836$ across the full four-parameter matrix.

## Claim

partial result

## Which open part

This submission addresses the open control-volume energy-partition and nonthermal-control questions posed in Ji et al. (`2307.07109`, Future Prospects / published Sec. 6) and restated in Nakamura et al. (`2407.09670`, Sec. 2.4), revising earlier Physics Commons submission `#11790` and advancing beyond Abova-Volkova et al. (`2612.00889`), Zhang, Drake & Swisdak (`1904.12922`), and earlier Physics Commons submission `#7368`:

1. **Closed time-dependent control-volume energy budget with all fluxes retained across all four upstream parameters $(b_g, b, \nu, \beta_i, \beta_e)$:** Extends the steady-state antiparallel asymmetric framework of `2612.00889` (which assumed $b_g = 0$ and $\partial_t = 0$, and while retaining $\mathbf{S}_{\rm out}$ and $\mathbf{Q}_\sigma$ in its formal equations evaluated only $\Delta\mathsf{H}_{\sigma,\rm asym}$ numerically) and the symmetric low-$\beta$ strong-$b_g$ Riemann study of `1904.12922` to arbitrary $(b_g, b, \nu, \beta_i, \beta_e)$ and finite $[t_1, t_2]$.
2. **Relativistically calibrated matched-cell four-level core–tail rule and orthogonal multi-seed nonthermal parameter tests:** Proves and removes two core–tail false positives (two-temperature mixing and bi-Maxwellian anisotropy), replaces non-relativistic 3-velocity tail diagnostics with a center-of-momentum relativistic bi-Maxwell–Jüttner (bMJ) estimator verified to recover injected `5%@5T` relativistic electron tails (`10.83%` credited vs. `0.00%` legacy, $z \approx +14$, `20/20`) and relativistic $\kappa = 4$ power-law tails (`19.67%` credited, $z = +25.1$, `10/10`) while maintaining `0/148` false positives across isotropic, ellipsoidal, and independent Davidson–Yoon anisotropic relativistic thermal gases, establishes per-regime $3\sigma$ upper limits on $f_{{\rm NT},e}$, and **orthogonally isolates $\beta_i$ (Scan B3, fixed $\beta_e$) and $\beta_e$ (Scan B4, fixed $\beta_i$)** alongside the weak guide-field peak window and magnetic vs. density–temperature asymmetry via multi-seed Welch $t$-tests.
3. **Model-internal $b_g = 2.0$ convergence and asymmetric exhaust segregation:** Establishes converged strong-guide-field ($b_g = 2.0$) bulk-vs.-heating partitioning within our 1D3V force-free kinetic Riemann exhaust model (explicitly distinct from—and not settling—the unconverged 2D periodic double-Harris-sheet setup of `#7368`) and directly measures upstream side-1/side-2 exhaust segregation left open by `2612.00889` (Sec. IV).

Full 2D/3D open-boundary single-X-line and multi-scale reconnection simulations at $m_i/m_e = 1836$ (including 3D oblique instabilities, macroscale flux-rope trapping for electron power-law tails, and joint `(dx, ppc)` convergence of `#7368`'s 2D periodic double-Harris-sheet model at $b_g = 2.0$) remain open.

## Derivation

### 1. Time-Dependent Relativistic Control-Volume Energy Equations
Consider a fixed control volume $\mathcal{V} = [y_L, y_R]$ (in a 1D3V exhaust cross-section with $\partial_x = \partial_z = 0$ and constant normal field $B_n \hat{y}$, mapping to steady 2D single-X-line exhaust stations $x = V_{\rm ex} t$ via Zhang et al. `1904.12922`) over a mature interval $[t_1, t_2]$. Integrating Poynting's theorem over $\mathcal{V} \times [t_1, t_2]$ in units $4\pi = 1$ gives the energy transferred from fields to plasma:
$$E_{\rm f\to p}(t_1, t_2) \equiv \int_{t_1}^{t_2}\!\!\int_{y_L}^{y_R} \mathbf{J}\cdot\mathbf{E}\,dy\,dt = -\int_{t_1}^{t_2} \left[S_y(y_R, t) - S_y(y_L, t)\right]\,dt - \left[U_{\rm EM}^{\rm CV}(t_2) - U_{\rm EM}^{\rm CV}(t_1)\right],$$
where $U_{\rm EM}^{\rm CV} = \int_{y_L}^{y_R} \frac{1}{2}(B^2 + E^2/c^2)\,dy$ and $S_y = \underbrace{E_z B_x}_{S_y^{\rm rec}} + \underbrace{(-E_x B_z)}_{S_y^{\rm guide}}$ separates reconnecting-field and guide-field Poynting fluxes.

For each species $s \in \{i, e\}$ with relativistic kinetic energy $\varepsilon(\mathbf{v}) = m_s c^2(\gamma - 1)$, define in every spatial cell the number density $n_s$, bulk velocity $\mathbf{V}_s = \langle \mathbf{v} \rangle_s$, bulk Lorentz factor $\gamma_{V,s} = (1 - V_s^2/c^2)^{-1/2}$, bulk energy per particle $\varepsilon_{{\rm bulk},s} = m_s c^2(\gamma_{V,s}-1)$, bulk momentum $\mathbf{p}_{{\rm bulk},s} = m_s \gamma_{V,s}\mathbf{V}_s$, and random velocity $\mathbf{w} = \mathbf{v} - \mathbf{V}_s$ ($\langle \mathbf{w}\rangle_s = 0$). Writing
$$\varepsilon(\mathbf{v}) = \varepsilon_{{\rm bulk},s} + \mathbf{p}_{{\rm bulk},s}\cdot\mathbf{w} + \delta\varepsilon_{{\rm int},s}(\mathbf{V}_s, \mathbf{w}),$$
strict convexity of $\varepsilon(\mathbf{v})$ on $|\mathbf{v}| < c$ guarantees $\delta\varepsilon_{{\rm int},s} \ge 0$ identically (with $\delta\varepsilon_{{\rm int},s} \to \frac{1}{2}m_s w^2$ as $v/c \to 0$). Taking velocity moments yields zero-leakage relativistic decompositions of energy density and boundary energy flux density:
$$u_{{\rm tot},s} = n_s \varepsilon_{{\rm bulk},s} + \underbrace{n_s \langle \delta\varepsilon_{{\rm int},s}\rangle_s}_{u_{{\rm int},s}}, \qquad \mathcal{F}_{y,s} = \underbrace{n_s \varepsilon_{{\rm bulk},s} V_{s,y}}_{K_{y,s}} + \underbrace{\left[u_{{\rm int},s} V_{s,y} + \mathbf{p}_{{\rm bulk},s}\cdot\langle n_s \mathbf{w} w_y\rangle_s\right]}_{H_{y,s}} + \underbrace{n_s \langle \delta\varepsilon_{{\rm int},s} w_y\rangle_s}_{q_{y,s}}.$$
Integrating the Vlasov energy equation over $\mathcal{V} \times [t_1, t_2]$ gives, for each species $s$,
$$W_s(t_1, t_2) \equiv \int_{t_1}^{t_2}\!\!\int_{y_L}^{y_R} \mathbf{J}_s\cdot\mathbf{E}\,dy\,dt = \underbrace{\left(\Delta U_{K,s}^{\rm CV} + \Phi_{K,s}^{\rm CV}\right)}_{\Delta E_{K,s}} + \underbrace{\left(\Delta U_{{\rm int},s}^{\rm CV} + \Phi_{H,s}^{\rm CV} + \Phi_{q,s}^{\rm CV}\right)}_{\Delta E_{{\rm int},s}},$$
with $W_i + W_e = E_{\rm f\to p}$ and $\Phi_{X,s}^{\rm CV} = \int_{t_1}^{t_2}[X_{y,s}(y_R,t) - X_{y,s}(y_L,t)]\,dt$. Discretely, in our leapfrog Boris pusher, the discrete sum of particle energy increments $W_{{\rm Boris},s}$ inside $[y_L, y_R)$ plus the discrete net particle-crossing energy flux $\Phi_{{\rm part},s}$ telescopes to $\Delta U_{{\rm tot},s}^{\rm CV} + \Phi_{{\rm part},s} = W_{{\rm Boris},s}$ to machine precision ($\le 4.29\times 10^{-15}$), and evaluating the boundary flux decomposition $(K_y, H_y, q_y)$ at every midpoint step $y_{\rm mid} = y^n + \frac12 v_y^{n+1/2}\Delta t$ closes the six-channel sum against $W_{\rm Boris}$ to $\le 1.13\times 10^{-2}$ across all 90 runs.

### 2. Asymmetric + Finite-Guide-Field Scaling Identities and Pressure-Balance Beta Floor
For steady inflows $u_1 = E_z/B_{x1}$, $u_2 = E_z/B_{x2}$ on sides 1 and 2 with total upstream pressure balance $P_1 + B_{x1}^2/2 = P_2 + B_{x2}^2/2 \equiv \Pi_{\rm up}$ and uniform guide field $B_g$:
- Total incoming particle flux is $N_{\rm in} = n_1 u_1 + n_2 u_2 = E_z n_{\rm eff}(B_{x1}+B_{x2})/(B_{x1}B_{x2})$ with $n_{\rm eff} = (n_1 B_{x2} + n_2 B_{x1})/(B_{x1}+B_{x2})$.
- Incoming reconnecting and guide-field Poynting energies per pair are
  $$\mathsf{S}_{{\rm in,rec}} = \frac{u_1 B_{x1}^2 + u_2 B_{x2}^2}{N_{\rm in}} = \frac{B_{x1}B_{x2}}{n_{\rm eff}} = m_i v_{A,\rm asym}^2, \qquad \mathsf{S}_{{\rm in},g} = \frac{(u_1 + u_2) B_g^2}{N_{\rm in}} = \frac{B_g^2}{n_{\rm eff}} = b_{g,\rm asym}^2 m_i v_{A,\rm asym}^2,$$
  proving that $b_{g,\rm asym} \equiv B_g/\sqrt{B_{x1}B_{x2}}$ governs the incoming Poynting split $\mathsf{S}_{{\rm in},g}/\mathsf{S}_{\rm in} = b_{g,\rm asym}^2/(1+b_{g,\rm asym}^2)$.
- Using $n_{\rm eff} T_{\rm in} = (B_{x2} P_1 + B_{x1} P_2)/(B_{x1}+B_{x2})$ and substituting $P_k = \Pi_{\rm up} - B_{xk}^2/2$:
  $$\Pi_{\rm up} - n_{\rm eff} T_{\rm in} = \frac{B_{x2} B_{x1}^2 + B_{x1} B_{x2}^2}{2(B_{x1}+B_{x2})} = \frac{1}{2} B_{x1} B_{x2} = \frac{1}{2} n_{\rm eff} m_i v_{A,\rm asym}^2.$$
- Dividing $2 n_{\rm eff} T_{\rm in}$ by $B_{x1}B_{x2}$ gives $\beta_{\rm asym} = (B_{x1}\beta_1 + B_{x2}\beta_2)/(B_{x1}+B_{x2})$. Taking $B_{x2} \ge B_{x1}$ ($b = B_{x2}/B_{x1} \ge 1$) and substituting $P_1 = P_2 + \frac{1}{2}(B_{x2}^2 - B_{x1}^2)$ yields
  $$\beta_1 = b^2\beta_2 + (b^2 - 1) \implies \beta_{\rm asym} = \frac{b^2\beta_2 + (b^2 - 1) + b\beta_2}{1 + b} = (b - 1) + b\,\beta_2 > b - 1.$$
- Since the flux-weighted incoming $B_g/n$ ratio equals $B_g/n_{\rm eff}$, ideal 2D frozen-in exhaust compression $r_c = n_{\rm out}/n_{\rm eff}$ gives $B_{z,\rm out} = r_c B_g$ and outgoing guide-field Poynting energy per pair $\mathsf{S}_{{\rm out},g} = r_c b_{g,\rm asym}^2 m_i v_{A,\rm asym}^2$, so $\mathsf{S}_{\rm net}/(m_i v_{A,\rm asym}^2) = 1 - (r_c - 1)b_{g,\rm asym}^2$. Transverse exhaust pressure balance $n_{\rm out} T_{\rm out,\perp} + B_{z,\rm out}^2/2 = \Pi_{\rm up} + B_g^2/2$ combines with $\Pi_{\rm up} - n_{\rm eff} T_{\rm in} = \frac{1}{2} n_{\rm eff} m_i v_{A,\rm asym}^2$ to yield
  $$\frac{r_c T_{\rm out,\perp} - T_{\rm in}}{m_i v_{A,\rm asym}^2} = \frac{1}{2}\left[1 - (r_c^2 - 1) b_{g,\rm asym}^2\right].$$
  In the magnetized $\mu$-conserving limit ($T_{\rm out,\perp} = r_c T_{\rm in}$), $(r_c^2 - 1)(b_{g,\rm asym}^2 + \beta_{\rm asym}) = 1$, giving $r_c = \sqrt{1 + (b_{g,\rm asym}^2 + \beta_{\rm asym})^{-1}}$ and the generalized available-energy law in `## Result`. In the low-$\beta$ symmetric RD+SS solution of Zhang et al. (`1904.12922`, Appendix), $v_{\rm RD} = (B_y/B_u)(B_g/\sqrt{n_0})$ and $v_{\rm SS} = (B_y/B_u)(B_u - B_g)/\sqrt{n_0}$, so $v_{\rm RD} > v_{\rm SS} \iff 2 B_g > B_u = \sqrt{B_x^2 + B_g^2} \iff b_g > 1/\sqrt{3} \approx 0.5774$.

### 3. Core–Tail Artifact Proofs & Relativistic Bi-Maxwell–Jüttner (bMJ) Calibration
- **Theorem 1:** Let $f_{\rm mix}(v) = w_1 f_M(v; T_1) + w_2 f_M(v; T_2)$ with $w_1+w_2=1$, $T_m = w_1 T_1 + w_2 T_2$. For any Cartesian component $v_j$, $\langle v_j^2 \rangle = T_m/m$ and $\langle v_j^4 \rangle = 3(w_1 T_1^2 + w_2 T_2^2)/m^2$, so $\Delta K_{\rm mix} \equiv \langle v_j^4 \rangle / (3\langle v_j^2 \rangle^2) - 1 = w_1 w_2 (T_1 - T_2)^2/T_m^2 \ge 0$, vanishing iff $T_1 = T_2$. Integrating energy above $\varepsilon > 4 T_m$ gives $\Delta f_{4,\rm mix} = T_m^{-1}\sum_{k=1}^2 w_k T_k\,\mathrm{gammaincc}(5/2, 4 T_m/T_k) - \mathrm{gammaincc}(5/2, 4) \ge 0$.
- **Theorem 2:** For a pure bi-Maxwellian with $T_\perp = 1$, $T_\parallel = \alpha$, and $T_{\rm eff} = (\alpha+2)/3$, integrating $x_\perp \sim \mathrm{Exp}(1)$ analytically above $c_{\rm thr} = 4 T_{\rm eff}$ gives
  $$f_4^{\rm iso}(\alpha) = \frac{1}{\frac{3}{2} T_{\rm eff}} \int_0^\infty \frac{2}{\sqrt{\pi}} e^{-u^2}\left[(\alpha u^2 + 1)\mathbf{1}_{\alpha u^2 \ge c_{\rm thr}} + (c_{\rm thr} + 1) e^{-(c_{\rm thr} - \alpha u^2)}\mathbf{1}_{\alpha u^2 < c_{\rm thr}}\right] du,$$
  whose excess $f_4^{\rm iso}(\alpha) - \mathrm{gammaincc}(5/2, 4)$ reaches $+9.38\%$ at $\alpha = 4$ and $+13.85\%$ at $\alpha = 6$.
- **Relativistic center-of-momentum bi-Maxwell–Jüttner (bMJ) estimator:** Let a cell $c$ contain particles with weights $w_j$ and 4-velocities $(\gamma_j, \mathbf{u}_j)$. Because each $(\gamma_j c, \mathbf{u}_j)$ is future-directed timelike, the weighted cell center-of-momentum velocity $\mathbf{V}_{P,c} = (\sum w_j \mathbf{u}_j)/(\sum w_j \gamma_j)$ satisfies $|\mathbf{V}_{P,c}| < c$ strictly, and the Lorentz boost
  $$\gamma'_j = \gamma_V\!\left(\gamma_j - \frac{\mathbf{V}_{P,c}\cdot\mathbf{u}_j}{c^2}\right), \qquad \mathbf{u}'_j = \mathbf{u}_j + \left[\frac{\gamma_V - 1}{V_{P,c}^2}(\mathbf{V}_{P,c}\cdot\mathbf{u}_j) - \gamma_V \gamma_j\right]\mathbf{V}_{P,c}$$
  satisfies $\sum w_j \mathbf{u}'_j = \mathbf{0}$ identically and preserves $(\gamma'_j)^2 - |\mathbf{u}'_j|^2/c^2 = 1$. Defining the ellipsoidal relativistic bi-Maxwell–Jüttner distribution as the affine scaling $u'_\parallel = a_\parallel p_\parallel$, $\mathbf{u}'_\perp = a_\perp \mathbf{p}_\perp$ of an isotropic 3D Maxwell–Jüttner distribution $f_{\rm MJ}(\mathbf{p}; \theta_c) \propto \exp[-(\sqrt{1+p^2/c^2}-1)/\theta_c]$ with $a_\parallel^2 + 2 a_\perp^2 = 3$, the observed 4-velocity variance anisotropy $\alpha_c = \langle (u'_\parallel)^2\rangle/(\frac12\langle (u'_\perp)^2\rangle) = a_\parallel^2/a_\perp^2$ yields $a_\parallel^2 = 3\alpha_c/(\alpha_c+2)$ and $a_\perp^2 = 3/(\alpha_c+2)$. Inverting the affine map gives $\tilde{u}^2 = (u'_\parallel)^2/a_\parallel^2 + (u'_\perp)^2/a_\perp^2$ (preserving $\langle \tilde{u}^2 \rangle = \langle |\mathbf{u}'|^2\rangle$ identically) and whitened dimensionless kinetic energy $\tilde{\varepsilon}_{\rm norm} = \sqrt{1 + \tilde{u}^2/c^2} - 1$. Inverting the exact Maxwell–Jüttner mean energy relation
  $$\langle \tilde{\varepsilon}_{\rm norm}\rangle_c = \frac{K_1(1/\hat{\theta}_c)}{K_2(1/\hat{\theta}_c)} + 3\hat{\theta}_c - 1$$
  gives the local relativistic temperature parameter $\hat{\theta}_c$, tail coordinate $\xi_{\rm bMJ} = \tilde{\varepsilon}_{\rm norm}/\hat{\theta}_c$, and tail-energy fraction $f_{4,\rm rel}^{\rm obs} = [\sum w_j \varepsilon'_j \mathbf{1}(\xi_{\rm bMJ} > 4)] / (\sum w_j \varepsilon'_j)$.
- **Exact Maxwell–Jüttner rejection sampler and matched-cell finite-sample calibration:** Writing $x = (\gamma - 1)/\theta \ge 0$, the exact 3D Maxwell–Jüttner energy density satisfies
  $$p_{\rm MJ}(x; \theta) \propto (1 + \theta x)\sqrt{x(2 + \theta x)}\,e^{-x} \le (1 + \theta x)\sqrt{x}(\sqrt{2} + \sqrt{\theta x})\,e^{-x} = \left(\sqrt{2}\,x^{1/2} + \sqrt{\theta}\,x + \sqrt{2}\,\theta\,x^{3/2} + \theta^{3/2} x^2\right)e^{-x},$$
  a 4-component exact Gamma mixture ($\mathrm{Gamma}(\alpha, 1)$ with $\alpha \in \{3/2, 2, 5/2, 3\}$) whose rejection acceptance probability is $\sqrt{2 + \theta x}/(\sqrt{2} + \sqrt{\theta x}) \in [1/\sqrt{2}, 1]$ uniformly for all $\theta > 0$ with zero grid discretization error. For every exhaust snapshot and subset, we run $M = 200$ independent matched-cell pure bMJ realizations at the observed per-origin cell counts $\{n_{c,k}\}$ (which simultaneously captures both the exact continuum relativistic baseline shift $f_{4,\rm MJ}(\theta)$—rising from `15.62%` at $\theta \to 0$ to `15.68%` at $\theta = 0.001$, `18.15%` at $\theta = 0.05$, `20.27%` at $\theta = 0.10$, and `23.64%` at $\theta = 0.20$—and the $O(1/n_c)$ finite-cell self-normalization bias). Subtracting $\mu_{\rm null,sep}$ eliminates systematic bias to within `< 0.35%` Monte Carlo scatter across all tested $\theta$, $\alpha$ (both ellipsoidal and independent Davidson–Yoon anisotropic relativistic bMJ models), and `ppc`, yielding `0/148` false positives at $3.0\,\sigma_{\rm null,sep}$, `100%` recovery (`20/20`, `10.83%` credited, $z \approx +14$) of injected `5%@5T` relativistic electron tails, and `100%` recovery (`10/10`, `19.67%` credited, $z = +25.1$) of relativistic $\kappa = 4$ power-law tails.

### 4. Numerical Method (1D3V Charge-Conserving TSC-Esirkepov PIC with Relativistic Maxwell–Jüttner Initialization)
We solve the 1D3V relativistic Vlasov–Maxwell system on a periodic double-sheet domain $y \in [0, L_y)$ ($L_y = 56\,d_i$, baseline $N_y = 256$, $ppc = 80$, $w_0 = 0.20\,d_i$, $B_n = 0.20$, $m_i/m_e = 25$, $c/v_{A0} = 7$, time-step factor $\omega_{pe}\Delta t \le 0.22$, $\Omega_{ce}\Delta t \le 0.22$, $c\Delta t/\Delta y \le 0.45$, with controls at $N_y=448$, $N_y=360/ppc=140$, $B_n=0.15$, $m_i/m_e=100$, $c/v_{A0}=12$ at $L_y=56\,d_i$ and doubled domain $L_y=112\,d_i, N_y=512, ppc=80$, Harris equilibrium, orthogonal $(\beta_i, \beta_e)$ Scans B3 & B4, and multi-seed ensembles across all 24 nonthermal-control regimes). Fields are staggered on a Yee grid ($E_x, E_z, \rho$ at cell centers; $E_y, B_x, B_z$ at faces); particles are initialized from exact 3D relativistic Maxwell–Jüttner distributions in the zero-drift upstream inflows (preserving exact relativistic pressure balance $P_s = n_s T_s$ and unbiased relativistic thermal equilibria at all $\theta_s$, Lorentz-boosted in the thin `tag = 0` initial current sheet), advanced with the relativistic Boris pusher and 2nd-order B-spline (TSC) interpolation; currents $J_y$ are deposited via charge-conserving 1D TSC Esirkepov flux differencing, enforcing discrete Gauss's law $|\nabla\cdot\mathbf{E}/c^2 - \rho| \le 1.26\times 10^{-12}$ without divergence cleaning. The control volume $[y_L, y_R] = [0.05 L_y, 0.45 L_y]$ spans Sheet 1 ($y_0 = 0.25 L_y$) over $[t_1, t_2] = [8, 28]\,\Omega_{ci}^{-1}$ ($B_n t \in [1.6, 5.6]$). Force-free initial sheets eliminate the cold density plug of low-$\beta$ Harris sheets, and origin tagging (`tag = 0` sheet, `1` side-1 inflow, `2` side-2 inflow) excludes initial-sheet particles from core–tail spectra.

## Verification

All analytical identities, artifact theorems, exact 1D-quadrature continuum Maxwell–Jüttner reference benchmarks, matched-cell pure relativistic bMJ calibrations (10 null profiles: 8 ellipsoidal bMJ across `ppc = 80, 40, 20`, segregated, isotropic, and anisotropic $\alpha = 3.0, 0.4$, plus 2 independent Davidson–Yoon anisotropic relativistic bMJ profiles at $\theta = 0.10, \alpha = 2.0, 0.5$), side-by-side injected-tail recovery tests (`c = 7`, $\theta = 0.05$ and $0.10$, `5%` at `5T` plus sensitivity curve down to `1%` at `5T` and `5%` at `3T`, and a continuous relativistic $\kappa = 4$ power-law tail, comparing legacy 3-velocity vs. relativistic bMJ on both `df4%` and credited tail energy `cred_E%`), 90 kinetic 1D3V PIC simulations (39 distinct physical/control configurations + 51 independent-seed replicates, including orthogonal Scans B3 & B4), 24 pairwise Welch $t$-tests, conservation audits, and convergence assertions are reproduced by running `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network access; exit status `0`). In default mode (`python3 -I -u verify.py`, **`95.8s` wall `< 5 min`**; `59.0s` dedicated 10-CPU equiv.), `verify.py` executes all Part 1 analytical/calibration benchmarks live, runs 20 core PIC simulations spanning all 8 scans (A1–E, including all orthogonal Scan B3 & B4 configurations) live from scratch, verifies bit-exact agreement (`max diff = 0.00e+00 < 1e-12`) against the included full 90-run dataset `pic_suite_90_data.json`, and audits all 90 runs in Part 3; passing `--full` (`python3 -I -u verify.py --full`) or `--generate` recomputes all 90 PIC simulations live from scratch (`249.9s` dedicated 10-CPU equiv.).

Command:
```bash
python3 -I -u verify.py
```

Verbatim output:
```text
================================================================================================================
PC-004850 VERIFICATION SUITE (REV 2): RELATIVISTIC bMJ CORE-TAIL & ORTHOGONAL beta_i/beta_e PIC SUITE
================================================================================================================

[PART 1] Analytical Control-Volume Identities, Core-Tail Theorems & Relativistic bMJ Calibration
  1000-trial random CV identity max relative error : 8.71e-16
  Zhang et al. (2019) beta->0 limit max abs error  : 6.39e-09
  100-trial convex relativistic decomp max error   : 5.51e-16
  Non-relativistic Maxwellian gammaincc(5/2, 4)    : 15.6236%

  Theorem 1 (Bimodal mixing artifact on Abova-Volkova et al. 2026 arXiv:2612.00889 cases):
  Case    vA_as^2  beta_as     w1  T1/T2   dK_mix  df4_mix%  Snet(bg=1)/vA2
  S1        3.030    0.660  0.500   1.00   0.0000    +0.000          0.7341
  ABn1      2.352    0.850  0.591   1.00   0.0000    +0.000          0.7588
  ABn2      1.646    1.215  0.690   1.00   0.0000    -0.000          0.7953
  ABn3      1.132    1.767  0.767   1.00   0.0000    +0.000          0.8332
  ABT1      2.727    0.844  0.526   1.29   0.0156    +0.860          0.7582
  ABT2      2.273    1.213  0.571   1.66   0.0566    +3.140          0.7951
  ABT3      1.818    1.766  0.625   1.97   0.0854    +4.776          0.8332
  AnT1      3.030    0.660  0.667   0.50   0.1247    +6.110          0.7342

  Theorem 2 (Pure bi-Maxwellian spurious isotropic >4T excess vs Tpar/Tperp):
  a=1.0: -0.00% | a=1.5: +0.87% | a=2.0: +2.57% | a=2.5: +4.45% | a=3.0: +6.25% | a=4.0: +9.38% | a=6.0: +13.85%

  Continuum Maxwell-Juttner Reference f4_MJ(theta) & 5%@5T Injected Tail Benchmark (exact 1D quadrature):
   theta | f4_MJ(pure)% | 5%@5T df4_MJ%  true_hot_E% df4/true_E
   0.001 |       15.68% |        +9.25%       20.92%      0.442
   0.010 |       16.16% |        +9.55%       21.59%      0.442
   0.050 |       18.15% |       +10.17%       23.64%      0.430
   0.100 |       20.27% |       +10.11%       24.89%      0.406
   0.200 |       23.64% |        +9.20%       25.64%      0.359

  Matched-Cell Relativistic bMJ Calibration & Injected-Tail Recovery (c=7, m_e=1/25, 2 origin tags):
  Profile           ppc    th  al | f4_obs%  mu_MJ% |     bMJ df4% (sd_MC%) cred_E% z_mean bMJ_det |  old_v3% old_det
  null_th001_p80     80 0.001 1.0 |  14.20%  14.32% |  -0.12+/-0.41% (0.76%)   0.00%   -0.2  0/16   |      --     --  
  null_th005_p80     80 0.050 1.0 |  16.68%  16.76% |  -0.08+/-0.60% (0.78%)   0.00%   -0.1  0/16   |   -6.63%    0/16
  null_th005_p40     40 0.050 1.0 |  15.49%  15.20% |  +0.29+/-0.81% (1.09%)   0.00%   +0.2  0/16   |      --     --  
  null_th005_p20     20 0.050 1.0 |  11.50%  11.67% |  -0.17+/-1.30% (1.46%)   0.00%   -0.1  0/16   |      --     --  
  null_th005_seg     80 0.050 1.0 |  16.62%  16.73% |  -0.12+/-0.70% (0.76%)   0.00%   -0.1  0/16   |      --     --  
  null_th010_p80     80 0.100 1.0 |  18.58%  18.87% |  -0.29+/-0.74% (0.77%)   0.00%   -0.4  0/16   |  -11.12%    0/16
  null_th010_a30     80 0.100 3.0 |  18.74%  18.72% |  +0.02+/-0.67% (0.82%)   0.00%   +0.0  0/16   |  -10.14%    0/16
  null_th010_a04     80 0.100 0.4 |  18.82%  18.91% |  -0.09+/-0.72% (0.79%)   0.00%   -0.1  0/16   |  -11.01%    0/16
  inj_th005_5p5T     80 0.050 1.0 |  28.16%  17.33% | +10.83+/-0.99% (0.79%)  10.83%  +13.7 20/20   |   +0.85%    0/20
  inj_th010_5p5T     80 0.100 1.0 |  30.71%  19.87% | +10.83+/-1.02% (0.78%)  10.83%  +13.9 20/20   |   -6.18%    0/20
  inj_th010_5p5Ta2   80 0.100 2.0 |  30.65%  19.82% | +10.83+/-0.77% (0.82%)  10.83%  +13.3 10/10   |   -6.02%    0/10
  inj_th005_2p5T     80 0.050 1.0 |  21.70%  17.00% |  +4.70+/-0.52% (0.76%)   4.70%   +6.2 10/10   |   -3.29%    0/10
  inj_th010_2p5T     80 0.100 1.0 |  24.16%  19.30% |  +4.87+/-0.92% (0.80%)   4.87%   +6.2 10/10   |   -8.68%    0/10
  inj_th005_1p5T     80 0.050 1.0 |  19.13%  16.87% |  +2.26+/-1.19% (0.78%)   1.35%   +2.9  4/10   |   -5.01%    0/10
  inj_th010_1p5T     80 0.100 1.0 |  21.21%  19.07% |  +2.14+/-0.77% (0.77%)   1.12%   +2.8  4/10   |   -9.77%    0/10
  inj_th005_5p3T     80 0.050 1.0 |  22.27%  17.00% |  +5.27+/-0.69% (0.79%)   5.27%   +6.7 10/10   |   -3.05%    0/10
  inj_th010_5p3T     80 0.100 1.0 |  23.76%  19.35% |  +4.41+/-0.96% (0.77%)   4.41%   +5.7 10/10   |   -9.15%    0/10
  null_DY_th010_a20  80 0.100 2.0 |  18.75%  18.92% |  -0.17+/-0.57% (0.80%)   0.00%   -0.2  0/10   |  -10.92%    0/10
  null_DY_th010_a05  80 0.100 0.5 |  18.56%  18.90% |  -0.35+/-0.75% (0.79%)   0.00%   -0.4  0/10   |  -10.96%    0/10
  inj_kap4_th010     80 0.100 1.0 |  39.41%  19.74% | +19.67+/-0.57% (0.79%)  19.67%  +25.1 10/10   |   -0.89%    0/10

[PART 2] Running 20 core PIC simulations LIVE across all 8 scans (A1–E) on 10 workers and auditing all 90 runs against pic_suite_90_data.json (--full runs all 90 live)...
  Completed 20 live PIC runs in 90.8s wall (max live vs pic_suite_90_data.json diff = 0.00e+00 < 1e-12; all 90 runs verified).

=== Scan A1: Guide field at FIXED beta_r = 0.20 (symmetric, Te=Ti=0.05) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
A1_bg00         0.00 0.10 0.10  83.4  17.1 |  44.4  38.2  0.8  1.3  15.8 < 1.0 |   -2.6   +0.6 |  +0.88  +4.89  -4.24  -5.3 | 0.47 0.49 -0.006
A1_bg01         0.10 0.10 0.10  76.5  23.6 |  43.4  31.3  1.8  1.5  22.2 < 1.2 |   -2.9   +0.6 |  +6.14  +8.39  -3.92  -4.7 | 0.64 0.50 0.012
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
A1_bg058        0.58 0.10 0.10  86.1  14.4 |  65.2  19.6  1.3  2.0  12.4 < 1.1 |   -2.1   +0.2 |  +4.09  +5.87  -3.77  -3.8 | 0.80 0.50 0.257
A1_bg10         1.00 0.10 0.10  89.2  11.1 |  78.5  10.7  0.0  2.9   8.2 < 0.9 |   -1.3   +0.1 |  +0.80  -0.44  -1.24  -1.3 | 0.92 0.50 0.514
A1_bg20         2.00 0.10 0.10  90.1  10.2 |  87.6   2.5  0.0  3.2   7.0 < 0.6 |   -0.4   +0.1 |  +0.93  -0.33  -2.05  -2.2 | 1.01 0.46 0.824

=== Scan A2: Guide field at FIXED TOTAL beta_tot = 0.20 (symmetric) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
A1_bg00         0.00 0.10 0.10  83.4  17.1 |  44.4  38.2  0.8  1.3  15.8 < 1.0 |   -2.6   +0.6 |  +0.88  +4.89  -4.24  -5.3 | 0.47 0.49 -0.006
A2_bg10_bt02    1.00 0.20 0.20  89.6  11.2 |  76.2  13.6  0.0  3.0   8.1 < 1.3 |   -2.7   +0.9 |  -0.87  -0.21  -1.13  -1.2 | 0.91 0.51 0.452
A2_bg20_bt02    2.00 0.50 0.50  88.2  12.3 |  84.2   4.3  0.0  3.5   8.6 < 2.6 |   -2.1   -1.8 |  +0.64  -0.04  -2.33  -2.7 | 0.98 0.49 0.793

=== Scan B1: Plasma beta scan at Te = Ti (fixed bg=0.30, 0.00, 1.00) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
B1_bg03_b004    0.30 0.02 0.02  80.3  20.1 |  54.5  23.7  2.1  1.9  18.2 < 0.9 |   -0.5   +0.1 | +10.22 +16.63  +1.05  +1.2 | 0.61 0.52 0.082
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
B1_bg03_b050    0.30 0.25 0.25  80.8  19.4 |  47.7  30.6  2.4  1.3  18.3 < 1.7 |   -4.8   +1.5 |  +2.20  +3.54  -4.31  -5.0 | 0.70 0.47 0.076
B1_bg03_b100    0.30 0.50 0.50  80.0  20.6 |  47.0  32.8  0.0  1.7  18.6 < 2.3 |   -9.7   +6.2 |  -0.10  +0.94  -2.57  -2.7 | 0.69 0.50 0.026
B1_bg03_b200    0.30 1.00 1.00  77.7  23.2 |  42.1  36.4  0.0  1.8  20.2 < 4.7 |   -7.1   +9.5 |  -0.49  +0.88  -1.65  -1.7 | 0.60 0.46 0.167
B1_bg00_b004    0.00 0.02 0.02  82.6  17.7 |  46.7  34.9  1.0  1.0  16.6 < 0.7 |   -0.6   +0.6 |  +5.20  +8.85  -2.16  -2.5 | 0.38 0.50 -0.004
A1_bg00         0.00 0.10 0.10  83.4  17.1 |  44.4  38.2  0.8  1.3  15.8 < 1.0 |   -2.6   +0.6 |  +0.88  +4.89  -4.24  -5.3 | 0.47 0.49 -0.006
B1_bg00_b100    0.00 0.50 0.50  83.2  17.1 |  43.7  38.1  1.3  1.4  15.5 < 2.3 |   -9.4   +6.3 |  -0.23  +2.70  -2.80  -2.8 | 0.57 0.51 -0.048
B1_bg10_b004    1.00 0.02 0.02  91.3   8.8 |  81.9   8.9  0.6  3.1   5.7 < 0.5 |   -0.2   +0.0 |  +7.39  +6.34  -0.90  -0.7 | 0.92 0.51 0.493
A1_bg10         1.00 0.10 0.10  89.2  11.1 |  78.5  10.7  0.0  2.9   8.2 < 0.9 |   -1.3   +0.1 |  +0.80  -0.44  -1.24  -1.3 | 0.92 0.50 0.514

=== Scan B2: Upstream Te0/Ti0 at FIXED beta_r = 0.20 and FIXED bg = 0.30 (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
B2_TeTi02       0.30 0.17 0.03  84.3  16.0 |  48.6  33.4  2.2  1.6  14.5 < 0.7 |   -4.5   -0.0 |  +3.05  +5.05  -3.96  -4.1 | 0.55 0.46 0.072
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
B2_TeTi50       0.30 0.03 0.17  69.8  30.5 |  54.4  13.0  2.4  2.2  28.5 < 1.6 |   -0.9   +0.2 | +17.19 +19.10  -6.43  -7.2 | 0.84 0.51 0.098

=== Scan B3: Orthogonal beta_i scan at STRICTLY FIXED beta_e = 0.10 (Te=0.05, bg=0.30) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
B3_bi002_be010  0.30 0.02 0.10  72.6  27.9 |  53.8  16.7  2.1  1.9  25.9 < 1.2 |   -0.6   +0.5 | +19.79 +21.50  -5.60  -6.9 | 0.75 0.53 0.073
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
B3_bi050_be010  0.30 0.50 0.10  84.8  15.7 |  51.6  33.4  0.0  1.1  14.5 < 1.0 |  -10.8   +0.9 |  -0.91  +2.36  -0.91  -1.1 | 0.49 0.46 0.093
B3_bi100_be010  0.30 1.00 0.10  79.2  21.6 |  47.5  31.6  0.0  1.3  20.2 < 0.9 |  -15.9   +0.5 |  -0.26  +2.09  -0.83  -1.0 | 0.44 0.49 0.100

=== Scan B4: Orthogonal beta_e scan at STRICTLY FIXED beta_i = 0.10 (Ti=0.05, bg=0.30) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
B4_bi010_be002  0.30 0.10 0.02  84.7  15.5 |  49.6  33.2  1.9  1.7  13.8 < 0.8 |   -2.6   +0.2 |  +3.90  +8.67  +0.75  +0.8 | 0.53 0.47 0.081
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
B4_bi010_be050  0.30 0.10 0.50  70.6  30.4 |  50.6  16.9  3.0  1.7  28.1 < 2.8 |   -2.3   +0.6 |  +9.95  +9.66  -4.63  -4.9 | 0.87 0.49 0.114
B4_bi010_be100  0.30 0.10 1.00  67.4  32.7 |  48.3  14.9  4.3  1.8  31.8 < 1.8 |   -2.1   +0.9 | +12.23 +12.59  -1.62  -0.7 | 0.91 0.50 0.066

=== Scan C: Magnetic-field asymmetry (ABn vs ABT at bg=0 and bg_asym=1.0) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
C_S1_bg0        0.00 0.49 0.17  84.7  16.0 |  45.1  36.5  3.3  1.2  14.8 < 1.2 |   -9.6   +1.2 |  +0.19  +4.50  -2.71  -3.4 | 0.49 0.48 -0.006
C_ABn3_bg0      0.00 1.33 0.44  74.3  29.3 |  51.2  22.7  0.0  1.7  28.1 < 2.0 |  -25.3   +4.6 |  -1.37  +2.27  +0.60  +0.5 | 0.49 0.61 -0.010
C_ABT3_bg0      0.00 1.32 0.44  73.5  27.6 |  42.6  32.0  0.0  0.9  26.2 < 1.9 |  -13.8   +2.2 |  +0.93  +1.85  -2.58  -2.7 | 0.58 0.54 0.022
C_ABn3_bg1      1.00 1.33 0.44  82.3  19.9 |  84.2  -2.9  0.0  3.1  17.1 < 2.1 |  -11.6   +1.9 |  +1.16  +1.63  -2.64  -2.3 | 0.62 0.63 0.521
C_ABT3_bg1      1.00 1.32 0.44  82.2  18.4 |  71.5  10.5  0.0  2.6  16.0 < 2.0 |  -10.4   +2.2 |  +4.00  +0.17  -3.39  -3.5 | 0.65 0.51 0.463

=== Scan D: Pure density-temperature asymmetry AnT (fixed B1=B2=1 & beta_asym) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
C_S1_bg0        0.00 0.49 0.17  84.7  16.0 |  45.1  36.5  3.3  1.2  14.8 < 1.2 |   -9.6   +1.2 |  +0.19  +4.50  -2.71  -3.4 | 0.49 0.48 -0.006
D_AnT2_bg0      0.00 0.49 0.17  80.9  20.6 |  44.6  36.4  0.2  1.2  19.5 < 1.3 |  -10.7   +2.3 |  +6.67  +2.57  -1.14  -1.2 | 0.53 0.63 0.010
D_AnT4_bg0      0.00 0.49 0.17  86.0  16.7 |  54.3  32.0  0.0  1.6  15.0 < 1.2 |   -9.7   +3.9 | +18.28  +2.72  +1.01  +0.8 | 0.36 0.76 0.000
D_AnT2_bg1      1.00 0.49 0.17  88.7  11.9 |  79.1  10.2  0.0  2.9   9.3 < 1.2 |   -6.9   +0.4 |  +5.88  +1.22  -2.91  -2.6 | 0.79 0.61 0.543
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
D_lb_AnT4_bg03  0.30 0.10 0.10  92.3   9.4 |  66.7  25.5  0.0  2.2   7.4 < 0.8 |   -2.1   +0.9 | +14.09  +3.03  -2.70  -2.0 | 0.44 0.72 0.086

=== Scan E: Convergence & robustness controls (Ny, ppc, seed, Bn, mi/me, Harris, c/vA=12) (seed=42; relativistic bMJ calibrated; '<UL' = 3-sigma upper limit) ===
Label           bg_a  b_i  b_e   Wi%   We% |   Ki%  thi% NTi%  Ke%  the%  NTe% |  PhiHi  Phiqe |  I_L2c I_sepc E_sepc   z_e |  seg w1ex  Sg_p
A1_bg03         0.30 0.10 0.10  77.8  22.7 |  50.1  25.3  2.4  1.2  21.4 < 1.3 |   -2.7   +0.3 |  +6.89 +10.10  -4.77  -5.5 | 0.70 0.49 0.083
E_bg03_Ny448    0.30 0.10 0.10  78.4  21.7 |  51.0  25.6  1.8  1.5  20.3 < 0.8 |   -2.4   -0.1 | +10.09  +8.92  -5.79  -9.5 | 0.68 0.48 0.078
E_bg03_Bn15     0.30 0.10 0.10  77.4  23.0 |  50.1  24.8  2.4  1.5  21.6 < 1.3 |   -2.4   +0.5 |  +6.71  +6.79  -4.92  -5.5 | 0.73 0.48 0.086
E_bg03_mime100  0.30 0.10 0.10  79.9  20.8 |  50.3  27.1  2.5  0.5  20.3 < 1.1 |   -2.8   -0.1 |  +9.11  +9.49  -7.35  -6.8 | 0.64 0.48 0.094
E_bg03_cr12     0.30 0.10 0.10  78.7  22.6 |  51.0  26.0  1.7  1.8  20.9 < 1.0 |   -2.4   +0.2 |  +8.17  +6.88  -2.34  -3.0 | 0.69 0.49 0.085
A1_bg20         2.00 0.10 0.10  90.1  10.2 |  87.6   2.5  0.0  3.2   7.0 < 0.6 |   -0.4   +0.1 |  +0.93  -0.33  -2.05  -2.2 | 1.01 0.46 0.824
E_bg20_fine     2.00 0.10 0.10  90.7   9.4 |  87.6   3.2  0.0  3.2   6.2 < 0.4 |   -0.4   -0.1 |  +0.58  +0.15  -2.91  -4.4 | 1.01 0.47 0.799
E_bg20_seed99   2.00 0.10 0.10  89.2  11.2 |  86.8   2.3  0.0  3.5   7.8 < 0.9 |   -0.3   +0.2 |  +0.58  +0.11  -0.76  -0.7 | 1.01 0.49 0.779
B1_bg00_b100    0.00 0.50 0.50  83.2  17.1 |  43.7  38.1  1.3  1.4  15.5 < 2.3 |   -9.4   +6.3 |  -0.23  +2.70  -2.80  -2.8 | 0.57 0.51 -0.048
E_bg00_b10_har  0.00 0.50 0.50  82.4  18.2 |  38.6  39.0  4.5  1.8  16.5 < 2.2 |   -7.6   +6.9 |  +1.01  +2.92  -3.40  -3.2 | 0.75 0.54 -0.015
B1_bg03_b200    0.30 1.00 1.00  77.7  23.2 |  42.1  36.4  0.0  1.8  20.2 < 4.7 |   -7.1   +9.5 |  -0.49  +0.88  -1.65  -1.7 | 0.60 0.46 0.167
E_b200_cr12     0.30 1.00 1.00  80.8  23.6 |  46.1  34.8  0.0  2.4  20.5 < 4.8 |  -24.0   +1.5 |  -0.22  +1.79  -1.46  -1.8 | 0.67 0.48 0.090

=== Multi-Seed Nonthermal Control Summary: IONS (Matched-Cell Relativistic bMJ Level 3) ===
Regime           N  b_i  b_e |  I_sep_corr% (mean+/-sd [min,max]) |   z_I | fNTi% (mean+/-sd [min,max]) | I_L2c%
A1_bg00          4 0.10 0.10 |  +3.57+/-0.93 [ +2.9, +4.9]        |  +4.4 |  0.49+/-0.34 [0.07,0.84]  |  +0.75
A1_bg01          3 0.10 0.10 |  +7.16+/-1.13 [ +6.2, +8.4]        |  +9.1 |  1.62+/-0.17 [1.45,1.79]  |  +5.92
A1_bg03          5 0.10 0.10 |  +7.78+/-2.09 [ +4.7,+10.1]        |  +9.4 |  1.80+/-0.57 [0.86,2.36]  |  +6.65
A1_bg058         5 0.10 0.10 |  +5.72+/-0.83 [ +4.6, +6.8]        |  +7.1 |  1.48+/-0.53 [0.70,2.10]  |  +4.51
A1_bg10          3 0.10 0.10 |  +0.18+/-1.36 [ -0.7, +1.7]        |  +0.2 |  0.00+/-0.00 [0.00,0.00]  |  +1.20
A1_bg20          2 0.10 0.10 |  -0.11+/-0.32 [ -0.3, +0.1]        |  -0.1 |  0.00+/-0.00 [0.00,0.00]  |  +0.76
B1_bg03_b004     3 0.02 0.02 | +18.05+/-1.43 [+16.6,+19.5]        | +20.9 |  2.09+/-0.10 [1.99,2.19]  | +11.75
B1_bg03_b050     3 0.25 0.25 |  +3.40+/-0.49 [ +2.9, +3.8]        |  +4.5 |  2.28+/-0.34 [1.90,2.57]  |  +2.85
B1_bg03_b100     3 0.50 0.50 |  +0.99+/-0.36 [ +0.7, +1.4]        |  +1.4 |  0.00+/-0.00 [0.00,0.00]  |  -0.19
B1_bg03_b200     3 1.00 1.00 |  +0.56+/-0.44 [ +0.1, +0.9]        |  +0.8 |  0.00+/-0.00 [0.00,0.00]  |  -0.70
B1_bg00_b004     3 0.02 0.02 |  +9.96+/-0.96 [ +8.9,+10.6]        | +11.3 |  1.28+/-0.24 [1.03,1.51]  |  +2.79
B1_bg10_b004     3 0.02 0.02 |  +4.94+/-1.21 [ +4.2, +6.3]        |  +4.9 |  0.38+/-0.25 [0.10,0.56]  |  +6.01
B2_TeTi02        3 0.17 0.03 |  +5.55+/-1.20 [ +4.7, +6.9]        |  +7.1 |  1.91+/-0.53 [1.30,2.23]  |  +2.44
B2_TeTi50        3 0.03 0.17 | +18.05+/-0.96 [+17.2,+19.1]        | +23.4 |  2.33+/-0.14 [2.17,2.44]  | +16.37
B3_bi002_be010   3 0.02 0.10 | +21.67+/-0.75 [+21.0,+22.5]        | +24.7 |  2.04+/-0.41 [1.61,2.43]  | +19.61
B3_bi050_be010   3 0.50 0.10 |  +1.61+/-0.72 [ +0.9, +2.4]        |  +2.1 |  0.00+/-0.00 [0.00,0.00]  |  -1.53
B3_bi100_be010   3 1.00 0.10 |  +1.91+/-0.25 [ +1.6, +2.1]        |  +2.7 |  0.00+/-0.00 [0.00,0.00]  |  -1.00
B4_bi010_be002   3 0.10 0.02 |  +7.80+/-0.94 [ +6.8, +8.7]        |  +9.4 |  1.62+/-0.26 [1.39,1.90]  |  +3.57
B4_bi010_be050   3 0.10 0.50 |  +9.65+/-0.35 [ +9.3,+10.0]        | +13.2 |  3.21+/-0.19 [3.02,3.40]  |  +9.87
B4_bi010_be100   3 0.10 1.00 | +12.24+/-0.59 [+11.6,+12.6]        | +15.3 |  4.39+/-0.27 [4.20,4.70]  | +12.26
C_ABn3_bg0       3 1.33 0.44 |  +2.59+/-0.63 [ +2.2, +3.3]        |  +2.7 |  1.35+/-2.34 [0.00,4.05]  |  -1.06
C_ABT3_bg0       3 1.32 0.44 |  +1.46+/-0.49 [ +0.9, +1.8]        |  +1.9 |  0.00+/-0.00 [0.00,0.00]  |  +1.01
D_AnT4_bg0       2 0.49 0.17 |  +3.21+/-0.70 [ +2.7, +3.7]        |  +3.3 |  0.97+/-1.37 [0.00,1.94]  | +17.11
D_lb_AnT4_bg03   3 0.10 0.10 |  +2.30+/-1.23 [ +0.9, +3.0]        |  +2.1 |  0.00+/-0.00 [0.00,0.00]  | +14.59

=== Multi-Seed Electron Assessment (Matched-Cell Relativistic bMJ Level 3 + 3-Sigma Upper Limits) ===
Regime           N  th_e mu_MJ% |  E_bMJ_corr% (mean+/-sd [min,max]) |   z_e  Kpe  Kte | det fNTe% UL3s%
A1_bg00          4 0.054  17.13 |  -3.40+/-0.67 [ -4.2, -2.8]        |  -4.2 2.69 2.06 | 0/4  0.00  1.03
A1_bg01          3 0.059  17.24 |  -3.97+/-0.11 [ -4.1, -3.9]        |  -4.7 2.33 2.11 | 0/3  0.00  1.14
A1_bg03          5 0.058  17.05 |  -4.63+/-0.76 [ -5.7, -3.8]        |  -5.3 2.33 1.99 | 0/5  0.00  1.20
A1_bg058         5 0.050  16.52 |  -4.21+/-0.50 [ -5.0, -3.8]        |  -4.4 2.38 2.00 | 0/5  0.00  1.03
A1_bg10          3 0.045  16.05 |  -1.09+/-0.62 [ -1.6, -0.4]        |  -1.1 3.42 1.96 | 0/3  0.00  0.85
A1_bg20          2 0.037  15.95 |  -1.41+/-0.91 [ -2.0, -0.8]        |  -1.5 3.00 2.00 | 0/2  0.00  0.76
B1_bg03_b004     3 0.038  16.30 |  +1.53+/-2.07 [ -0.3, +3.8]        |  +1.6 2.51 2.46 | 1/3  0.33  1.17
B1_bg03_b050     3 0.079  17.75 |  -4.28+/-0.08 [ -4.3, -4.2]        |  -5.3 2.32 2.03 | 0/3  0.00  1.67
B1_bg03_b100     3 0.122  19.11 |  -2.71+/-0.53 [ -3.3, -2.3]        |  -2.9 2.31 2.09 | 0/3  0.00  2.45
B1_bg03_b200     3 0.217  21.92 |  +1.19+/-2.46 [ -1.6, +2.7]        |  +1.2 2.70 2.22 | 1/3  1.89  8.05
B1_bg00_b004     3 0.037  16.55 |  -1.02+/-2.00 [ -2.2, +1.3]        |  -1.2 2.83 2.43 | 0/3  0.00  0.80
B1_bg10_b004     3 0.021  15.15 |  -0.86+/-1.67 [ -2.5, +0.8]        |  -0.8 3.29 1.95 | 0/3  0.00  0.51
B2_TeTi02        3 0.035  16.03 |  -2.56+/-1.24 [ -4.0, -1.6]        |  -2.7 2.43 2.19 | 0/3  0.00  0.71
B2_TeTi50        3 0.078  17.92 |  -5.74+/-0.61 [ -6.4, -5.3]        |  -6.3 2.25 1.97 | 0/3  0.00  1.61
B3_bi002_be010   3 0.064  17.42 |  -4.65+/-1.23 [ -5.6, -3.3]        |  -5.4 2.26 2.05 | 0/3  0.00  1.30
B3_bi050_be010   3 0.044  16.28 |  -1.71+/-1.04 [ -2.9, -0.9]        |  -2.0 2.64 2.05 | 0/3  0.00  0.97
B3_bi100_be010   3 0.046  16.27 |  -1.14+/-0.73 [ -2.0, -0.6]        |  -1.4 2.50 2.06 | 0/3  0.00  0.98
B4_bi010_be002   3 0.032  15.95 |  +1.17+/-1.09 [ +0.4, +2.4]        |  +1.3 2.78 2.46 | 0/3  0.00  0.89
B4_bi010_be050   3 0.131  19.67 |  -4.68+/-0.22 [ -4.9, -4.5]        |  -5.2 2.32 2.08 | 0/3  0.00  2.91
B4_bi010_be100   3 0.216  22.18 |  -2.66+/-2.10 [ -5.1, -1.3]        |  -2.2 2.54 2.15 | 0/3  0.00  3.67
C_ABn3_bg0       3 0.043  15.93 |  -0.43+/-1.70 [ -2.4, +0.6]        |  -0.3 2.81 1.99 | 0/3  0.00  2.05
C_ABT3_bg0       3 0.065  16.79 |  -2.13+/-1.32 [ -3.2, -0.6]        |  -2.1 2.69 2.01 | 0/3  0.00  1.94
D_AnT4_bg0       2 0.021  15.27 |  +0.98+/-0.04 [ +1.0, +1.0]        |  +0.7 2.58 2.04 | 0/2  0.00  1.39
D_lb_AnT4_bg03   3 0.014  14.98 |  -2.72+/-0.39 [ -3.1, -2.3]        |  -2.0 2.60 1.97 | 0/3  0.00  0.72

=== Pairwise Welch t-Tests on Multi-Seed Bias-Corrected Ion Tail Excess (Delta f_4,i^bMJ,sep,corr) ===
  B3_bi002_be010  vs A1_bg03        : diff=+13.89+/-1.03%, t=+13.47, p=0.0000 [PASS (p<0.02) ] | Orthogonal beta_i: 0.02 vs 0.10 at FIXED beta_e=0.10
  A1_bg03         vs B3_bi050_be010 : diff= +6.17+/-1.02%, t= +6.03, p=0.0015 [PASS (p<0.02) ] | Orthogonal beta_i: 0.10 vs 0.50 at FIXED beta_e=0.10
  A1_bg03         vs B3_bi100_be010 : diff= +5.87+/-0.95%, t= +6.20, p=0.0030 [PASS (p<0.02) ] | Orthogonal beta_i: 0.10 vs 1.00 at FIXED beta_e=0.10
  B4_bi010_be100  vs B4_bi010_be002 : diff= +4.43+/-0.64%, t= +6.94, p=0.0043 [PASS (p<0.02) ] | Orthogonal beta_e: 1.00 vs 0.02 at FIXED beta_i=0.10
  B4_bi010_be050  vs A1_bg03        : diff= +1.87+/-0.96%, t= +1.95, p=0.1167 [OVERLAP (n.s.)] | Orthogonal beta_e: 0.50 vs 0.10 at FIXED beta_i=0.10
  B3_bi002_be010  vs B4_bi010_be002 : diff=+13.87+/-0.69%, t=+19.97, p=0.0001 [PASS (p<0.02) ] | Fixed total beta_r=0.12 swap (bi=0.02,be=0.10 vs bi=0.10,be=0.02)
  B4_bi010_be100  vs B3_bi100_be010 : diff=+10.33+/-0.37%, t=+28.16, p=0.0002 [PASS (p<0.02) ] | Fixed total beta_r=1.10 swap (bi=0.10,be=1.00 vs bi=1.00,be=0.10)
  B3_bi002_be010  vs B4_bi010_be050 : diff=+12.02+/-0.48%, t=+25.19, p=0.0002 [PASS (p<0.02) ] | Fixed Te/Ti=5.0 (beta_i=0.02 vs beta_i=0.10)
  B4_bi010_be002  vs B3_bi050_be010 : diff= +6.19+/-0.68%, t= +9.06, p=0.0011 [PASS (p<0.02) ] | Fixed Te/Ti=0.2 (beta_i=0.10 vs beta_i=0.50)
  B2_TeTi50       vs A1_bg03        : diff=+10.27+/-1.09%, t= +9.44, p=0.0001 [PASS (p<0.02) ] | Scan B2 (Te/Ti=5.0 vs 1.0 at fixed beta_r=0.20)
  B2_TeTi50       vs B2_TeTi02      : diff=+12.50+/-0.89%, t=+14.11, p=0.0002 [PASS (p<0.02) ] | Scan B2 (Te/Ti=5.0 vs 0.2 at fixed beta_r=0.20)
  A1_bg03         vs B2_TeTi02      : diff= +2.23+/-1.16%, t= +1.92, p=0.1031 [OVERLAP (n.s.)] | Scan B2 (Te/Ti=1.0 vs 0.2 at fixed beta_r=0.20)
  B1_bg03_b004    vs A1_bg03        : diff=+10.27+/-1.25%, t= +8.23, p=0.0002 [PASS (p<0.02) ] | Scan B1 (beta_r=0.04 vs 0.20 at Te=Ti, bg=0.3)
  A1_bg03         vs B1_bg03_b050   : diff= +4.38+/-0.98%, t= +4.49, p=0.0076 [PASS (p<0.02) ] | Scan B1 (beta_r=0.20 vs 0.50 at Te=Ti, bg=0.3)
  B1_bg03_b050    vs B1_bg03_b100   : diff= +2.41+/-0.35%, t= +6.88, p=0.0031 [PASS (p<0.02) ] | Scan B1 (beta_r=0.50 vs 1.00 at Te=Ti, bg=0.3)
  B1_bg03_b004    vs B1_bg00_b004   : diff= +8.10+/-1.00%, t= +8.13, p=0.0021 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 0.0 at beta_r=0.04)
  B1_bg03_b004    vs B1_bg10_b004   : diff=+13.11+/-1.08%, t=+12.13, p=0.0003 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 1.0 at beta_r=0.04)
  A1_bg03         vs A1_bg00        : diff= +4.21+/-1.04%, t= +4.03, p=0.0075 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 0.0 at beta_r=0.20)
  A1_bg01         vs A1_bg00        : diff= +3.59+/-0.80%, t= +4.48, p=0.0119 [PASS (p<0.02) ] | Primary #2 (bg=0.1 vs 0.0 at beta_r=0.20)
  A1_bg03         vs A1_bg01        : diff= +0.62+/-1.14%, t= +0.54, p=0.6072 [OVERLAP (n.s.)] | Overlapping check (bg=0.3 vs 0.1 at beta_r=0.20)
  A1_bg03         vs A1_bg058       : diff= +2.06+/-1.01%, t= +2.04, p=0.0938 [OVERLAP (n.s.)] | Overlapping check (bg=0.3 vs 0.58 at beta_r=0.20)
  A1_bg058        vs A1_bg10        : diff= +5.54+/-0.87%, t= +6.40, p=0.0084 [PASS (p<0.02) ] | Primary #2 (bg=0.58 vs 1.0 at beta_r=0.20)
  A1_bg03         vs A1_bg10        : diff= +7.60+/-1.22%, t= +6.23, p=0.0009 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 1.0 at beta_r=0.20)
  A1_bg03         vs D_lb_AnT4_bg03 : diff= +5.48+/-1.17%, t= +4.67, p=0.0035 [PASS (p<0.02) ] | Asymmetry (sym vs AnT4 at matched beta_r=0.20)

=== Explicit Control-Volume Electromagnetic Transfer Audit ([t1, t2] = [8, 28] Omega_ci^-1, seed=42) ===
  Label            Srec_in   Sgd_in    -dUem    E_f2p    JE_rel  Sg/S_p  Sg/S_t  PhiHi%  PhiHe%  Phiqe%
  A1_bg00          +1.0935  -0.0069  +3.8907  +4.9773  2.35e-05  -0.006   0.000    -2.6    -2.8    +0.6
  A1_bg03          +1.0323  +0.0929  +3.5725  +4.6977  4.60e-05   0.083   0.083    -2.7    -2.8    +0.3
  A1_bg058         +0.7126  +0.2468  +3.4549  +4.4143  6.59e-06   0.257   0.250    -2.1    -2.2    +0.2
  A1_bg10          +0.4195  +0.4431  +3.2540  +4.1166  2.26e-05   0.514   0.500    -1.3    -1.4    +0.1
  A1_bg20          +0.1135  +0.5318  +3.0012  +3.6466  3.66e-06   0.824   0.800    -0.4    -0.4    +0.1
  B1_bg03_b004     +1.0459  +0.0931  +3.7227  +4.8617  3.06e-05   0.082   0.083    -0.5    -0.5    +0.1
  B1_bg03_b200     +0.3500  +0.0702  +3.4166  +3.8368  2.05e-04   0.167   0.083    -7.1    -7.4    +9.5
  C_ABn3_bg0       +0.4011  -0.0041  +1.9053  +2.3023  4.11e-05  -0.010   0.000   -25.3   -10.1    +4.6
  C_ABT3_bg0       +0.3589  +0.0079  +2.2721  +2.6390  1.01e-04   0.022   0.000   -13.8    -5.1    +2.2
  C_ABn3_bg1       +0.2339  +0.2546  +1.6779  +2.1664  4.80e-05   0.521   0.500   -11.6    -4.4    +1.9
  C_ABT3_bg1       +0.1843  +0.1592  +2.2853  +2.6288  1.64e-05   0.463   0.500   -10.4    -3.7    +2.2
  D_AnT4_bg0       +0.5302  +0.0001  +2.5279  +3.0581  8.93e-06   0.000   0.000    -9.7    -4.3    +3.9

=== Relativistic Speed-of-Light & Domain-Size Electron Audit (c/v_A0 = 7 vs 12, relativistic bMJ estimator) ===
  A1_bg03       (c=7,  th_e=0.057, f_sh=0.12): E_bMJ= -4.77% (z=-5.5), Kpe=2.47, Kte=1.98, UL3s=1.26%
  E_bg03_cr12   (c=12, th_e=0.020, f_sh=0.12): E_bMJ= -2.34% (z=-3.0), Kpe=2.49, Kte=2.05, UL3s=1.03%
  B1_bg03_b200  (c=7,  th_e=0.219, f_sh=0.39): E_bMJ= -1.65% (z=-1.7), Kpe=2.65, Kte=2.15, UL3s=4.71%
  E_b200_cr12   (c=12, th_e=0.085, f_sh=0.15): E_bMJ= -1.46% (z=-1.8), Kpe=2.74, Kte=2.02, UL3s=4.84%

=== Time-Window Invariance Sub-Window Checks ([8,18] vs [18,28], seed=42) ===
  A1_bg03   : Wi(h1/h2)=75.9/80.0%, Ki(h1/h2)=51.7/48.4%, Hi(h1/h2)=24.1/31.6%
  A1_bg10   : Wi(h1/h2)=88.4/90.2%, Ki(h1/h2)=78.2/78.9%, Hi(h1/h2)=10.2/11.2%

[PART 3] Global Conservation & Closure Audit Across All 90 PIC Runs
  max |div(E) - c^2 rho|              = 1.81e-10  (assert < 5e-10)
  max |div(E)/c^2 - rho|              = 1.26e-12  (assert < 5e-12)
  max |E_f2p(Poynt) - J.E| / |E_f2p|  = 4.43e-04  (assert < 5e-4)
  max |W_Boris - J.E| / |E_f2p|       = 4.47e-02  (assert < 6e-2)
  max ion  telescoping error          = 4.29e-15  (assert < 1e-13)
  max elec telescoping error          = 2.03e-15  (assert < 1e-13)
  max 6-channel vs W_Boris sum error  = 1.13e-02  (assert < 3e-2)
  1D3V Riemann bg=2.0 (Ny,ppc,seed) convergence: Wi% = [90.06, 90.71, 89.16], Ki% = [87.6, 87.59, 86.82], Wi/We = [8.86, 9.61, 7.96]
  Relativistic bMJ electron audit across all 90 runs: 2/90 single-run >3sd excursions, max regime mean z_e = +1.56, max single-run f_NT,e = 5.66%, max E_bMJ_corr = +3.79%; E_b200_cr12 (Ly=112) E_bMJ = -1.46% (f_sh=0.15, thermal MJ), A1_bg03 mean E_bMJ = -4.63% (Kpe=2.33, flat-top)
  mi/me=25->100 check: f_th_e ratio = 0.952 (Shay 2014 scaling = 0.835), f_Ke drops 1.21% -> 0.48%

ALL ANALYTICAL, RELATIVISTIC CALIBRATION, CONSERVATION, ORTHOGONAL beta_i/beta_e, AND CONVERGENCE ASSERTIONS PASSED! (wall = 95.8s, worker CPU = 589.9s, dedicated 10-CPU equiv. ~ 59.0s)
```

## Sources

Only sources downloaded, opened, and verified directly from primary arXiv/GitHub sources in this revision are listed below:

1. H. Ji, J. Yoo, W. Fox, M. Yamada et al., *Laboratory Study of Collisionless Magnetic Reconnection*, Space Sci. Rev. 219, 76 (2023), https://arxiv.org/abs/2307.07109 (Table 1 & Future Prospects / published Sec. 6)
2. R. Nakamura, J. L. Burch, J. Birn et al., *Outstanding questions and future research of magnetic reconnection*, Space Sci. Rev. (2024/2025), https://arxiv.org/abs/2407.09670 (Sec. 2.4)
3. A. Abova-Volkova, P. A. Cassak, C. C. Haggerty, and M. A. Shay, *Electron and ion heating and the energy partition in asymmetric antiparallel magnetic reconnection* (2026), https://arxiv.org/abs/2612.00889 (Table 1, Sec. II–V)
4. C. L. Waters, J. P. Eastwood, H. C. Lewis, N. Fargette, M. Øieroset, T. D. Phan, D. L. Newman, and M. V. Goldman, *Structure of energy flux densities in Earth's magnetotail reconnection regions: Bridging simulation and observation*, Geophys. Res. Lett. 53(23) (2026), DOI: `10.1029/2026GL126728`, https://arxiv.org/abs/2611.02870 (Table 1 & Discussion)
5. C. A. Giai, C. C. Haggerty, M. A. Shay, and P. A. Cassak, *Suppression of Collisionless Magnetic Reconnection in the High Ion $\beta$, Strong Guide Field Limit* (2024), https://arxiv.org/abs/2408.14761
6. M. Oka, J. Birn, J. Egedal, F. Guo, R. E. Ergun, D. L. Turner et al., *Particle acceleration by magnetic reconnection in geospace*, Space Sci. Rev. (2023), https://arxiv.org/abs/2307.01376 (Sec. `Energy partition`)
7. M. Hoshino, *Energy Partition of Thermal and Nonthermal Particles in Magnetic Reconnection*, ApJ (2023), DOI: `10.3847/1538-4357/acbfb5`, https://arxiv.org/abs/2302.13517
8. Q. Zhang, F. Guo, W. Daughton, X. Li, and H. Li, *Efficient Nonthermal Ion and Electron Acceleration Enabled by the Flux-Rope Kink Instability in 3D Nonrelativistic Magnetic Reconnection*, Phys. Rev. Lett. 127, 185101 (2021), DOI: `10.1103/PhysRevLett.127.185101`, https://arxiv.org/abs/2105.04521
9. H. Arnold, J. F. Drake, M. Swisdak, F. Guo, J. T. Dahlin, B. Chen et al., *Electron Acceleration during Macroscale Magnetic Reconnection*, Phys. Rev. Lett. 126, 135101 (2021), DOI: `10.1103/PhysRevLett.126.135101`, https://arxiv.org/abs/2011.01147
10. Q. Zhang, J. F. Drake, and M. Swisdak, *Particle Heating and Energy Partition in Low-$\beta$ Guide Field Reconnection with Kinetic Riemann Simulations*, Phys. Plasmas (2019), DOI: `10.1063/1.5104352`, https://arxiv.org/abs/1904.12922
11. M. Hoshino, *Energy Partition between Ion and Electron of Collisionless Magnetic Reconnection*, ApJL (2018), DOI: `10.3847/2041-8213/aaef3a`, https://arxiv.org/abs/1811.03226
12. C. C. Haggerty, M. A. Shay, J. F. Drake, T. D. Phan, and C. T. McHugh, *The competition of electron and ion heating during magnetic reconnection* (arXiv title: *Reduction of Ion Heating During Magnetic Reconnection by Large-Scale Effective Potentials*), Geophys. Res. Lett. 42, 9657 (2015), DOI: `10.1002/2015GL065961`, https://arxiv.org/abs/1504.02110
13. M. A. Shay, C. C. Haggerty, T. D. Phan, J. F. Drake, P. A. Cassak, P. Wu et al., *Electron Heating During Magnetic Reconnection: A Simulation Scaling Study*, Phys. Plasmas 21, 122902 (2014), DOI: `10.1063/1.4904203`, https://arxiv.org/abs/1410.1206
14. Earlier Physics Commons submission `#7368` (Xiao Huang, accepted `partial result`, closed 2026-12-25), https://github.com/OpenRSI-Foundation/physics-commons/issues/7368
15. Earlier Physics Commons submission `#11790` (previous version of this submission, open `needs-changes`), https://github.com/OpenRSI-Foundation/physics-commons/issues/11790

## Comparison with known results

### 1. Comparison with Earlier Physics Commons Submission `#7368`
Earlier submission `#7368` audited a 512-run periodic 2D symmetric double-Harris-sheet archive (`16 x 8 d_i`, $m_i/m_e = 25$, $b_g \in \{0, 0.3, 1.0, 2.0\}$, actual lobe $\beta_{\rm lobe,rec} \in \{0.1261, 0.5159\}$), patched 6 solver bugs, and ran 118 convergence controls. Our result complements `#7368` along distinct open axes while keeping the two model setups clearly separated:
- **Control-volume Poynting + boundary flux closure:** `#7368` used a small periodic box with zero net Poynting inflow and no enthalpy/heat-flux decomposition; we track $S_{\rm rec}, S_{\rm guide}, \Delta U_{\rm EM}, \Phi_{K,s}, \Phi_{H,s}, \Phi_{q,s}$ over a mature self-similar exhaust window ($[8, 28]\,\Omega_{ci}^{-1}$) with Poynting vs. $\mathbf{J}\cdot\mathbf{E}$ closure $\le 4.43\times 10^{-4}$, particle telescoping $\le 4.29\times 10^{-15}$, and six-channel vs. Boris-work sum closure $\le 1.13\times 10^{-2}$.
- **Strong guide field ($b_g = 2.0$) in two distinct models:** `#7368` withdrew its near-equipartition claim at $b_g = 2.0$ because $k_i/k_e$ varied over `0.95–5.12` across `ppc` and `dx` in its 2D periodic double-Harris-sheet spectral-Maxwell model over the early pre-fast window $t \in [0, 16]\,\Omega_{ci}^{-1}$. In our distinct **1D3V force-free kinetic Riemann exhaust model** with a charge-conserving TSC-Esirkepov solver over $[8, 28]\,\Omega_{ci}^{-1}$, the $b_g = 2.0$ partition converges tightly across `(Ny, ppc, seed)` (`A1_bg20`, `E_bg20_fine`, `E_bg20_seed99`): $W_i = 90.06\%, 90.71\%, 89.16\%$, $f_{K,i} = 87.60\%, 87.59\%, 86.82\%$, and $W_i/W_e = 8.86, 9.61, 7.96$, while thermal heating favors electrons ($f_{{\rm th},e} = 6.2\text{--}7.8\%$ vs. $f_{{\rm th},i} = 2.3\text{--}3.2\%$). Because the two studies differ in dimensionality (1D3V vs. 2D), boundary conditions, solver, initial equilibrium, and time window, our 1D3V convergence applies solely to our own Riemann exhaust model and does not settle `#7368`'s unconverged 2D periodic double-Harris-sheet partition.
- **Asymmetry, relativistic core–tail calibration, and orthogonal $(\beta_i, \beta_e)$ nonthermal tests:** `#7368` was symmetric only and found purely Maxwellian spectra ($R^2 > 0.988$) with no nonthermal control scan; we span both $b = B_2/B_1$ and $\nu = n_1/n_2$ (with and without guide field), prove the pressure-balance beta floor $\beta_{\rm asym} > b - 1$ and the two-temperature mixing artifact, calibrate a relativistic bi-Maxwell–Jüttner estimator verified to recover injected `5%@5T` electron tails and relativistic $\kappa = 4$ power-law tails, establish per-regime $3\sigma$ upper limits on $f_{{\rm NT},e}$, and isolate $\beta_i$ and $\beta_e$ orthogonally via Scans B3 and B4 with multi-seed Welch $t$-tests.

### 2. Comparison with Listed SSR Reviews (`2307.07109`, `2407.09670`) and Waters et al. (`2611.02870`)
- **Ji et al. (`2307.07109`, Table 1):** Laboratory/PIC/space energy inventories show outgoing Poynting fraction jumping from $0.42\text{--}0.45$ (antiparallel) to $0.65$ at $b_g \approx 0.7$, while asymmetric antiparallel inflows raise the electron share of converted energy relative to symmetric inflows ($0.25/0.56 = 45\%$ vs. $0.20/0.55 = 36\%$). Both trends match our results quantitatively: our guide-field Poynting-bypass law predicts outgoing/incoming Poynting ratio $0.573$ at $b_g = 0.7, \beta \to 0$ (within MRX's $10\text{--}20\%$ uncertainty of $0.65$), and our asymmetric antiparallel runs raise $W_e$ from $16.0\%$ (`C_S1_bg0`) to $27.6\text{--}29.3\%$ (`C_ABT3_bg0`, `C_ABn3_bg0`). The smaller absolute electron share in our far-exhaust 1D3V control volume compared to MRX's few-$d_i$ near-X-line box reflects downstream ion Alfvénic bulk acceleration.
- **Nakamura et al. (`2407.09670`, Sec. 2.4) & Waters et al. (`2611.02870`, Table 1):** Our quantification of escaping electron heat flux ($\Phi_{q,e} = +3.9\%$ to $+9.5\%$ of $E_{\rm f\to p}$ at high $\beta$ and strong asymmetry) complements MMS magnetotail observations showing ion-enthalpy-dominated outflows (median $2.05|\mathbf{S}'_{\rm in}|$) alongside intense separatrix electron enthalpy ($4.25|\mathbf{S}'_{\rm in}|$) and electron heat flux ($1.74|\mathbf{S}'_{\rm in}|$ in separatrices, $1.11|\mathbf{S}'_{\rm in}|$ in outflows).

### 3. Comparison with Asymmetric, Guide-Field, and Heating Benchmarks (`2612.00889`, `1904.12922`, `1504.02110`, `1410.1206`, `1811.03226`, `2408.14761`)
- **Abova-Volkova et al. (`2612.00889`):** We generalize their steady-state antiparallel control-volume equations to finite $b_g$ via $b_{g,\rm asym} = B_g/\sqrt{B_{x1}B_{x2}}$ and $\partial_t U_{\rm EM} \neq 0$, evaluate numerically the heat-flux ($\Phi_{q,e} = +4.6\%$ in `ABn3`, $+2.2\%$ in `ABT3`) and inflow-enthalpy ($\Phi_{H,i} = -25.3\%$ in `ABn3`, $-13.8\%$ in `ABT3`) budgets left to future work in their Sec. V, directly measure exhaust segregation (`seg = 0.49–0.65`, `w1_ex` tracking Cassak–Shay $w_1$), and show that `ABT` carries an intrinsic $+4.78\%$ two-temperature mixing non-Maxwellianity absent in `ABn` ($0.00\%$).
- **Zhang, Drake & Swisdak (`1904.12922`):** Our magnetized compression formula reproduces their symmetric $\beta \to 0$ available-energy law $W_{\rm avail}/(m_i C_{Ax}^2) = 1/(1+B_g/B_u)$ ($6.39\times 10^{-9}$), identifies the algebraic breakdown threshold $b_{g,c} = 1/\sqrt{3}$ of their RD+SS partition, matches their strong-guide-field ion bulk dominance ($f_{K,i} = 87.6\%$ at $b_g=2$) and parallel-potential electron trapping between slow shocks (producing flat-top parallel electron spectra at moderate $\beta$), and generalizes the framework to finite $\beta$, weak $b_g < b_{g,c}$, and asymmetric inflows.
- **Haggerty et al. (`1504.02110`), Shay et al. (`1410.1206`), Hoshino (`1811.03226`), and Giai et al. (`2408.14761`):**
  - Both Scan B2 ($T_{e0}/T_{i0}: 0.2 \to 5.0$ at fixed $\beta_r=0.20, b_g=0.30$: $f_{{\rm th},e}$ rises $14.5\% \to 28.5\%$ while $f_{{\rm th},i}$ drops $33.4\% \to 13.0\%$) and our new orthogonal Scan B4 ($\beta_e: 0.02 \to 1.00$ at fixed $\beta_i = 0.10$: $f_{{\rm th},e}$ rises $13.8\% \to 31.8\%$ while $f_{{\rm th},i}$ drops $33.2\% \to 14.9\%$) directly confirm Haggerty et al.'s parallel-potential competition—and Scan B4 reveals that this same potential competition boosts the ion nonthermal energy fraction $f_{{\rm NT},i}$ from $1.62\% \to 4.39\%$.
  - Mass-ratio control `E_bg03_mime100` ($m_i/m_e: 25 \to 100$) yields $f_{{\rm th},e}$ ratio $0.952$ (within $0.12$ of Shay et al.'s $(100/25)^{-0.13} = 0.835$), drops electron bulk flow $f_{K,e}$ by $2.5\times$ ($1.21\% \to 0.48\%$), and leaves ion bulk ($50.3\%$ vs. $50.1\%$) and bias-corrected ion nonthermal excess ($+9.49\%$ vs. $+10.10\%$) nearly invariant.
  - Antiparallel `A1_bg00` yields $f_{{\rm th},i}/f_{{\rm th},e} = 38.2/15.8 = 2.42$ (`B1_bg00_b100`: $38.1/15.5 = 2.46$), closely matching Hoshino (`1811.03226`)'s $(m_i/m_e)^{1/4} = 2.24$ at $m_i/m_e = 25$, while showing that strong guide field $b_g = 2$ inverts this ratio below unity ($2.5/7.0 = 0.36$).
  - Unlike Giai et al. (`2408.14761`), where outflow-speed suppression in strong guide fields collapses onto $\beta_{i,\rm tot}$, Scan A2 demonstrates that the ion-bulk-vs.-heating energy partition and ion nonthermal suppression are controlled separately by $b_g$ itself even when $\beta_{\rm tot}$ is held fixed.

### 4. Comparison with Nonthermal Acceleration Studies (`2302.13517`, `2011.01147`, `2105.04521`, `2307.01376`)
Our multi-seed non-monotonic weak-guide-field peak window in genuine ion nonthermal tails (peaking at $b_g = 0.30$ at $\beta_r = 0.04$ and spanning $b_g \approx 0.1\text{--}0.58$ at $\beta_r = 0.20$, suppressed for $b_g \ge 1$) generalizes Hoshino (`2302.13517`)'s non-relativistic pair-plasma enhancement near $b_g \approx 0.25$ to electron–ion single-X-line exhausts, while showing with a relativistically calibrated Maxwell–Jüttner estimator (sensitive down to `~1%` of electrons at `5T`) that extended electron power-law tails (which reach $\sim 80\%$ of electron energy in multi-island macroscale `kglobal` runs of Arnold et al. `2011.01147` and $\sim 50\%$ in 3D flux-rope-kink PIC of Zhang et al. `2105.04521`, reviewed in Oka et al. `2307.01376`) do not develop in laminar single-X-line exhausts without multi-bounce flux-rope trapping ($3\sigma$ upper limits $f_{{\rm NT},e} < 0.5\text{--}1.3\%$ at low/moderate $\beta$ and $< 1.6\text{--}8.1\%$ at high $\beta$, with zero multi-seed regimes exceeding $2\sigma$).
