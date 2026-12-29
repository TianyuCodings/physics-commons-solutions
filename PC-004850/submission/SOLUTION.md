## Result

We establish a unified analytical control-volume energy-budget closure and a 71-run multi-seed suite of charge-conserving relativistic 1D3V particle-in-cell (PIC) kinetic Riemann exhaust simulations (33 distinct physical/control configurations plus 38 independent-seed replicates—including `E_bg20_seed99`—spanning all 18 nonthermal-control regimes) for single-X-line collisionless electron–ion magnetic reconnection across all four upstream control parameters: guide-to-reconnecting field ratio ($b_g = B_g/B_r$), magnetic-field asymmetry ($b = B_2/B_1$), density asymmetry ($\nu = n_1/n_2$), and plasma beta ($\beta = 2P/B_r^2$, along with total beta $\beta_{\rm tot} = \beta/(1+b_g^2)$ and temperature ratio $T_{e0}/T_{i0}$).

### 1. Proved Asymmetric + Finite-Guide-Field Control-Volume Identities
In units $4\pi = 1, m_i = 1, k_B = 1$, for arbitrary upstream states $(B_{x1}, B_{x2}, B_g, n_1, n_2, T_{i1}, T_{e1}, T_{i2}, T_{e2})$ satisfying upstream total pressure balance $P_1 + B_{x1}^2/2 = P_2 + B_{x2}^2/2 \equiv \Pi_{\rm up}$ with $n_{\rm eff} = (n_1 B_{x2} + n_2 B_{x1})/(B_{x1}+B_{x2})$, Cassak–Shay Alfvén speed $v_{A,\rm asym}^2 = B_{x1}B_{x2}/n_{\rm eff}$, stagnation-point flux weights $w_1 = B_{x2}n_1/(B_{x2}n_1 + B_{x1}n_2) = 1 - w_2$, and mixed upstream temperature $T_{\rm in} = w_1 T_1 + w_2 T_2$:

1. **Asymmetric guide-field Poynting normalization (geometric mean):** Defining $b_{g,\rm asym} \equiv B_g/\sqrt{B_{x1}B_{x2}}$, the incoming Poynting flux per reconnected pair splits algebraically into reconnecting and guide-field parts:
   $$\mathsf{S}_{\rm in} = m_i v_{A,\rm asym}^2 \left(1 + b_{g,\rm asym}^2\right), \qquad \frac{\mathsf{S}_{{\rm in},g}}{\mathsf{S}_{\rm in}} = \frac{b_{g,\rm asym}^2}{1 + b_{g,\rm asym}^2}.$$
2. **Pressure-balance mixing identity and universal asymmetric beta lower bound:**
   $$\Pi_{\rm up} - n_{\rm eff} T_{\rm in} = \frac{1}{2} B_{x1} B_{x2} = \frac{1}{2} n_{\rm eff} m_i v_{A,\rm asym}^2, \qquad \beta_{\rm asym} \equiv \frac{2 T_{\rm in}}{m_i v_{A,\rm asym}^2} = \frac{B_{x1}\beta_1 + B_{x2}\beta_2}{B_{x1}+B_{x2}} = (b - 1) + b\,\beta_{\rm strong} > b - 1,$$
   where $b \equiv B_{\max}/B_{\min} \ge 1$ and $\beta_{\rm strong}$ is the reconnecting-field beta on the stronger-field side. Thus magnetic-field asymmetry $b > 1$ enforces a strict lower bound $\beta_{\rm asym} > b - 1$ purely from total pressure balance.
3. **Generalized magnetized compression and guide-field Poynting bypass:** Under 2D frozen-in guide-field flux conservation ($B_{z,\rm out} = r_c B_g$, $r_c = n_{\rm out}/n_{\rm eff}$) and magnetic-moment conservation ($T_{\rm out,\perp} = r_c T_{\rm in}$), transverse exhaust pressure balance yields closed-form expressions for the compression ratio and net released electromagnetic energy per reconnected pair:
   $$r_c = \sqrt{1 + \frac{1}{b_{g,\rm asym}^2 + \beta_{\rm asym}}}, \qquad \frac{\mathsf{S}_{\rm net}}{m_i v_{A,\rm asym}^2} = 1 - \left(\sqrt{1 + \frac{1}{b_{g,\rm asym}^2 + \beta_{\rm asym}}} - 1\right) b_{g,\rm asym}^2.$$
   As $\beta_{\rm asym} \to 0$ with $B_{x1}=B_{x2}$, this reduces to Zhang, Drake & Swisdak (2019, `1904.12922`) $W_{\rm avail}/(m_i C_{Ax}^2) = 1/(1 + B_g/\sqrt{B_x^2 + B_g^2})$ (verified to $6.39 \times 10^{-9}$), and shows that for $b_{g,\rm asym}^2 \gg \max(1, \beta_{\rm asym})$, guide-field compression retains $b_{g,\rm asym}^2/[2(b_{g,\rm asym}^2+\beta_{\rm asym})] \to 1/2$ of the reconnecting magnetic enthalpy regardless of asymmetry. Moreover, the low-$\beta$ rotational-discontinuity plus slow-shock (RD+SS) partition of Zhang et al. (2019) breaks down below the critical guide field $b_{g,c} = 1/\sqrt{3} \approx 0.5774$, where the slow shock speed overtakes the RD ($v_{\rm SS} = v_{\rm RD}$ and $f_{K,iz}$ changes sign).
4. **Convex relativistic bulk/internal/enthalpy/heat decomposition:** For any relativistic particle ensemble with cell bulk velocity $\mathbf{V}_s = \langle \mathbf{v} \rangle_s$, bulk energy $\varepsilon_{{\rm bulk},s} = m_s c^2(\gamma_{V,s}-1)$, bulk momentum $\mathbf{p}_{{\rm bulk},s} = m_s \gamma_{V,s}\mathbf{V}_s$, and random velocity $\mathbf{w} = \mathbf{v} - \mathbf{V}_s$, the remainder $\delta\varepsilon_{{\rm int},s} \equiv \varepsilon(\mathbf{v}) - \varepsilon_{{\rm bulk},s} - \mathbf{p}_{{\rm bulk},s}\cdot\mathbf{w} \ge 0$ (non-negative by strict convexity of $\gamma(\mathbf{v})$) yields zero-leakage identities $U_{{\rm tot},s} = K_{{\rm bulk},s} + U_{{\rm int},s}$ and $\mathcal{F}_{y,s} = K_{y,s} + H_{y,s} + q_{y,s}$ (verified to $5.51\times 10^{-16}$).

### 2. Core–Tail Artifact Theorems and Matched-Cell Calibrated Four-Level Core–Tail Rule
Standard isotropic 1D energy fits to reconnection exhaust distributions suffer two provable false-positive artifacts plus a finite-sample cell-whitening bias that we diagnose and calibrate directly:

- **Theorem 1 (Two-temperature mixing artifact in asymmetric inflows):** Collisionless superposition of two upstream Maxwellians $(w_1, T_{s1})$ and $(w_2, T_{s2})$ creates excess kurtosis $\Delta K_{\rm mix} = w_1 w_2 (T_{s1}-T_{s2})^2/T_{s,\rm in}^2 \ge 0$ and a positive isotropic $>4T_{s,\rm in}$ energy excess with zero particle acceleration: $0.000\%$ for `ABn1–3` ($T_1=T_2$), $+0.860\%, +3.140\%, +4.776\%$ for `ABT1–3`, and $+6.110\%$ for `AnT1` of Abova-Volkova et al. (`2612.00889`).
- **Theorem 2 (Pure bi-Maxwellian anisotropy artifact):** A purely thermal bi-Maxwellian with $\alpha = T_\parallel/T_\perp$ produces spurious isotropic $>4T_{\rm eff}$ energy excess $+0.87\%$ ($\alpha=1.5$), $+2.57\%$ ($\alpha=2.0$), $+4.45\%$ ($\alpha=2.5$), $+6.25\%$ ($\alpha=3.0$), $+9.38\%$ ($\alpha=4.0$), and $+13.85\%$ ($\alpha=6.0$).
- **Matched-cell calibrated four-level core–tail rule:** Within the contiguous exhaust window (3-cell-smoothed $|V_x| > 0.20\max|V_x|$ around the exhaust peak), we evaluate four nested levels of the $>4T$ tail-energy excess relative to $\mathrm{gammaincc}(5/2, 4) = 15.6236\%$ on newly reconnected inflow particles (`tag in {1, 2}`): Level 0 ($\Delta f_{4,s}^{\rm iso}$, exhaust-averaged isotropic), Level 1 ($\Delta f_{4,s}^{\rm loc}$, cell-wise isotropic), Level 2 ($\Delta f_{4,s}^{\rm BM}$, cell-wise bi-Maxwellian-whitened via $\xi_{\rm BM} = m_s w_\parallel^2/(2T_{s\parallel}) + m_s w_\perp^2/(2T_{s\perp})$), and Level 3 ($\Delta f_{4,s}^{\rm BM,sep}$, origin-separated local bi-Maxwellian excess evaluated independently on side-1 and side-2 inflow populations). Because estimating cell-wise $(\mathbf{V}_{s,k}, T_{\parallel,c}, T_{\perp,c})$ from finite per-origin cell counts $n_c$ maps $(\xi_\parallel, \xi_\perp)$ onto bounded Beta-distributed self-normalized coordinates, the raw estimator carries a negative $O(1/n_c)$ finite-sample bias ($-1.50\%$ at total `ppc = 80` / $\sim 40$ per origin, $-2.85\%$ at `ppc = 40`, $-6.38\%$ at `ppc = 20`, and $-1.34\%$ on linearly segregated `ppc = 80` pure Maxwellians). We calibrate the **same** `analyze_snapshot` estimator per snapshot via $M=250$ Monte Carlo pure bi-Maxwellian draws placed in the identical exhaust cells with the observed per-origin cell counts $\{n_{c,k}\}$, particle weights $\{w_j\}$, and Bessel-adjusted cell temperatures $(T_{\parallel,c}, T_{\perp,c})$, obtaining the matched-cell null bias $\mu_{\rm null}$ and standard deviation $\sigma_{\rm null}$. Subtracting $\mu_{\rm null}$ eliminates the finite-sample bias on pure Maxwellians across all tested counts (`-0.157%`, `-0.009%`, `-0.300%`, `+0.010%`, with normalized `std(z) = 0.89–1.05` and `0/320` false positives at $3.0\,\sigma_{\rm null}$). Genuine nonthermal tail energy $U_{{\rm NT},s}^{\rm CV} = \Delta f_{4,s}^{\rm BM,sep,corr}(U_{{\rm ex},s,1} + U_{{\rm ex},s,2})$ is credited only when the bias-corrected Level-3 excess exceeds the matched-cell $3.0\,\sigma_{\rm null,sep}$ floor, defining the closed six-channel partition $f_{K,i} + f_{{\rm th},i} + f_{{\rm NT},i} + f_{K,e} + f_{{\rm th},e} + f_{{\rm NT},e} = 1$ of $E_{\rm f\to p}(t_1, t_2)$.

### 3. Quantitative Energy Partition & Multi-Seed Nonthermal Controls (71 1D3V PIC Runs)
Across all 71 runs over $[t_1, t_2] = [8, 28]\,\Omega_{ci}^{-1}$ (max Gauss error $7.08\times 10^{-11}$, max Poynting vs. $\int\mathbf{J}\cdot\mathbf{E}$ relative residual $1.17\times 10^{-4}$, max momentum-conserving Boris-work vs. grid $\mathbf{J}\cdot\mathbf{E}$ residual $5.14\times 10^{-2}$, max particle-telescoping residual $4.82\times 10^{-15}$ for ions and $1.53\times 10^{-15}$ for electrons, max six-channel vs. Boris-work sum residual $1.30\times 10^{-2}$):

1. **Guide-field transition ($b_g: 0 \to 2$, Scans A1 & A2):** At fixed $\beta_r = 0.20$ (`seed=42` baseline), increasing $b_g$ from $0.00$ to $2.00$ shifts the six-channel partition $(f_{K,i}, f_{{\rm th},i}, f_{{\rm NT},i} \mid f_{K,e}, f_{{\rm th},e}, f_{{\rm NT},e})$ from $(44.6\%, 35.3\%, 1.0\% \mid 1.3\%, 18.3\%, 0.0\%)$ at $b_g=0$ through $(51.1\%, 26.0\%, 1.8\% \mid 1.9\%, 19.7\%, 0.0\%)$ at $b_g=0.30$ and $(78.4\%, 11.8\%, 0.0\% \mid 2.6\%, 7.2\%, 0.0\%)$ at $b_g=1.0$ to $(87.9\%, 2.0\%, 0.0\% \mid 3.4\%, 7.1\%, 0.0\%)$ at $b_g=2.0$, while incoming guide-field Poynting fraction $S_{g,\rm in}/S_{\rm in}$ tracks $b_g^2/(1+b_g^2)$ at $b_g = 0.00, 0.30, 0.58, 1.00, 2.00$ (`-0.005, 0.076, 0.237, 0.466, 0.800` vs. `0.000, 0.083, 0.250, 0.500, 0.800`). Holding total beta fixed ($\beta_{\rm tot} = 0.20$, Scan A2) yields the same shift ($f_{K,i}: 44.6\% \to 83.9\%$, $f_{{\rm th},i}: 35.3\% \to 4.6\%$), showing that $b_g$ itself—not $\beta_{\rm tot}$—drives the transfer from ion heating into ion bulk flow. Within our 1D3V force-free kinetic Riemann model at $b_g = 2.0$ (`A1_bg20`, `E_bg20_fine`, `E_bg20_seed99`), **total work favors ions by $\sim 8.4\text{--}9.6:1$** ($W_i = 89.6\text{--}90.8\%$, $f_{K,i} = 87.2\text{--}88.2\%$, $W_i/W_e = 8.40\text{--}9.60$ jointly converged across grid, `ppc`, and seed for this 1D3V model), **yet thermal heating favors electrons by $\sim 2.5\text{--}3.5\times$** ($f_{{\rm th},e} = 6.5\text{--}7.5\%$ vs. $f_{{\rm th},i} = 2.0\text{--}2.6\%$). This convergence is a property of our 1D3V force-free Riemann exhaust model and does **not** settle the unconverged 2D periodic double-Harris-sheet `guide = 2.0` partition reported in `#7368`.
2. **Essential role of boundary enthalpy and heat fluxes (Scans B1, C, D):** At high $\beta$ and strong asymmetry, omitting boundary particle fluxes produces $O(10\text{--}20\%)$ absolute errors in heating fractions: in `B1_bg03_b200` ($\beta_r=2.0$), inflowing thermal enthalpy reaches $\Phi_{H,i}/E_{\rm f\to p} = -14.4\%$ and $\Phi_{H,e}/E_{\rm f\to p} = -10.2\%$, while escaping electron heat flux carries $\Phi_{q,e}/E_{\rm f\to p} = +7.6\%$. In antiparallel asymmetric `C_ABn3_bg0` ($B_1=0.6, B_2=1.0, n_1/n_2=1.97$), $\Phi_{H,i}/E_{\rm f\to p} = -20.5\%$ and $\Phi_{q,e}/E_{\rm f\to p} = +7.2\%$ ($23\%$ of total electron work).
3. **Asymmetric inflows with and without guide field, and upstream mixing vs. segregation (Scans C & D):** In antiparallel `C_ABn3_bg0` vs. `C_ABT3_bg0` (matched $b=1.67, \beta_{\rm asym}=1.77$), adding $b_{g,\rm asym} = 1.0$ boosts ion bulk flow from $46.4\% \to 81.5\%$ (`ABn3`) and $36.9\% \to 69.9\%$ (`ABT3`) while slashing ion thermal heating to $0.8\%$ (`ABn3`) and $12.8\%$ (`ABT3`), leaving electrons with more thermal heating than ions in both cases ($17.3\%$ and $16.2\%$). Origin tagging directly addresses Abova-Volkova et al. (`2612.00889`)'s open mixing question within the 1D3V exhaust: upstream side-1 and side-2 ions remain substantially segregated (`seg = 0.47–0.52` in antiparallel `ABn3`/`ABT3`, rising to `0.60–0.70` at $b_{g,\rm asym}=1$ and `0.92–1.02` for symmetric $b_g \ge 1$), while exhaust mass shares `w1_ex` track the Cassak–Shay stagnation weight $w_1$ (`0.64` vs. `0.77` in `ABn3`, `0.62` vs. `0.67` in `AnT2`, `0.74` vs. `0.80` in `AnT4`).
4. **Multi-seed, bias-calibrated nonthermal control ranking (retaining only peaks and rankings exceeding seed-to-seed scatter at Welch $p < 0.02$):**
   - **Primary control #1 for genuine ion nonthermal tails — upstream ION beta $\beta_i$ (decoupled from total $\beta_r$ and $\beta_e$):** Holding total $\beta_r = 0.20$ and $b_g = 0.30$ fixed while raising $T_{e0}/T_{i0}$ across $0.2 \to 1.0 \to 5.0$ ($\beta_i: 0.167 \to 0.100 \to 0.033$), the bias-corrected multi-seed ion tail excess $\Delta f_{4,i}^{\rm BM,sep,corr}$ rises cleanly beyond seed scatter: `+4.69% ± 0.13%` ($N=3$) $\to$ `+8.53% ± 1.30%` ($N=5$, Welch $p = 0.0025$) $\to$ `+17.65% ± 1.75%` ($N=3$, $p = 0.0029$), matching `B1_bg03_b004` ($\beta_r=0.04, \beta_i=0.02 \implies +17.32\% \pm 0.76\%$, $N=3$). Simultaneously, electron heating doubles ($14.2\% \to 28.7\%$) while ion thermal heating drops ($34.6\% \to 13.8\%$), confirming Haggerty et al. (`1504.02110`) parallel-potential competition. Increasing $\beta_r$ at fixed $b_g = 0.30$ suppresses $\Delta f_{4,i}^{\rm BM,sep,corr}$ monotonically beyond scatter at every step: `+17.32% ± 0.76%` ($\beta_r=0.04$) $\to$ `+8.53% ± 1.30%` ($0.20$, $p<10^{-4}$) $\to$ `+2.73% ± 0.63%` ($0.50$, $p=0.0002$) $\to$ `-0.07% ± 0.71%` ($1.00$, $p=0.0072$) and `-0.90% ± 0.62%` ($2.00$). **Narrowed claim on $f_{{\rm NT},i}$:** because lowering $\beta_i$ simultaneously enlarges the relative tail distortion $\Delta f_{4,i}^{\rm BM,sep,corr}$ and shrinks the ion internal energy fraction $f_{{\rm int},i}$, the nonthermal fraction of total released energy $f_{{\rm NT},i}$ **plateaus around $\sim 1.9\text{--}2.2\%$ within scatter** across the three lowest-$\beta_i$ runs at $b_g=0.30$ (`A1_bg03`: `1.85% ± 0.53%`, `B1_bg03_b004`: `1.96% ± 0.33%`, `B2_TeTi50`: `2.17% ± 0.25%`), while robustly exceeding `A1_bg00` (`0.67% ± 0.45%`), $\beta_r \ge 1.0$ (`0.00% ± 0.00%`), and $b_g \ge 1.0$ (`0.00% ± 0.00%`).
   - **Primary control #2 — non-monotonic weak guide-field peak window ($b_g \approx 0.1\text{--}0.3$, suppressed for $b_g \ge 1$):** At $\beta_r = 0.04$, $\Delta f_{4,i}^{\rm BM,sep,corr}$ peaks cleanly at $b_g = 0.30$ (`+17.32% ± 0.76%`, $N=3$) above both $b_g = 0.00$ (`+7.34% ± 2.30%`, $p = 0.0110$) and $b_g = 1.00$ (`+3.87% ± 2.30%`, $p = 0.0054$). At $\beta_r = 0.20$ (Scan A1), $b_g = 0.30$ (`+8.53% ± 1.30%`, range `[+6.3%, +9.5%]`, $N=5$) robustly exceeds $b_g = 0.00$ (`+4.31% ± 1.27%`, `[+2.4%, +5.2%]`, $N=4$, $p = 0.0020$), $b_g = 0.58$ (`+5.46% ± 0.92%`, `[+4.3%, +6.7%]`, $N=5$, $p = 0.0033$), and $b_g = 1.00$ (`-0.12% ± 1.30%`, $N=3$, $p = 0.0005$) and $b_g = 2.00$ (`+0.35% ± 0.20%`, $N=2$). However, $b_g = 0.10$ (`+5.99% ± 1.06%`, `[+4.8%, +6.9%]`, $N=3$) overlaps $b_g = 0.30$ within seed scatter ($p = 0.0284$), so we report a **broad weak-guide-field peak window $b_g \approx 0.1\text{--}0.3$** rather than claiming a statistically resolved single-point ordering between $b_g = 0.10$ and $0.30$. Strong guide fields ($b_g \ge 1$) suppress ion tails both at fixed $\beta_r$ and at fixed $\beta_{\rm tot}$ (`-0.53%`, `-0.36%`).
   - **Asymmetry mechanism separation:** Pure density–temperature asymmetry $\nu = 4$ at fixed $B_1=B_2$ (`D_AnT4_bg0`, `D_lb_AnT4_bg03`) generates a large Level-2 local halo (`+16.24%` and `+13.68%` ions) that **collapses at Level 3** across every seed to `+1.11% ± 0.07%` ($N=2$) and `+1.99% ± 0.29%` ($N=3$, $f_{{\rm NT},i} = 0.00\% \pm 0.00\%$, far below matched-$\beta_r$ symmetric `A1_bg03` at $p = 0.0002$), showing that the apparent suprathermal halo comes from collisionless two-temperature interpenetration rather than acceleration. Magnetic-field asymmetry $b = 1.67$ (`C_ABn3_bg0`, `C_ABT3_bg0`, $\beta_{\rm asym}=1.77$) strongly suppresses ion tail excess relative to low-$\beta_i$ runs (`+2.40% ± 0.27%` and `+1.33% ± 1.03%`, mean $z_I = +2.7, +1.7$); because high-$\beta$ exhausts have $U_{\rm ex}/E_{\rm f\to p} \sim 2.5\text{--}3$, occasional single seeds barely crossing $3\sigma$ produce large single-seed scatter in $f_{{\rm NT},i}$ (`0.51% ± 0.89%` for `ABn3`, `2.02% ± 3.50%` for `ABT3`, both consistent with zero within $1\sigma$), underscoring why multi-seed ensembles are essential at high $\beta$.
   - **Re-assessed electrons (withdrawing universal sub-Maxwellianity + relativistic $|v|<c$ audit):** We **withdraw** the earlier claim that exhaust electrons are strictly sub-Maxwellian in every run (`max = -1.47%`). Once matched-cell finite-sample bias (`-0.98%` to `-2.03%`) is removed, `max Ev_corr = +0.37%` across the 71 runs, and low-$\beta$ / strong-$b_g$ regimes are statistically consistent with Maxwellian (`B1_bg10_b004`: `-0.74% ± 0.79% [-1.6%, +0.0%]`; `B2_TeTi02`: `-1.91% ± 2.32% [-4.3%, +0.4%]`; `A1_bg20`: `-1.60% ± 1.40% [-2.6%, -0.6%]`; `B1_bg03_b004`: `-1.72% ± 0.46%`). Furthermore, evaluating the same matched-cell calibrated estimator in 4-velocity ($\mathbf{u} = \gamma\mathbf{v}$) together with parallel/perpendicular kurtoses $(K_{\parallel,u}, K_{\perp,u})$ and $c/v_{A0}=12$ controls (`E_bg03_cr12`, `E_b200_cr12`) separates two distinct effects: (i) at high $\beta_e$ ($\theta_e = T_e/(m_e c^2) \approx 0.08\text{--}0.11$ at $c/v_{A0}=7, m_i/m_e=25$), relativistic $|v|<c$ compression accounts for much of the negative 3-velocity excess (raising $c/v_{A0}: 7 \to 12$ on `B1_bg03_b200` cuts `Ev_corr` nearly in half from `-10.58%` to `-5.94%`, with `Kp_u = 3.30, Kt_u = 2.01`), whereas (ii) moderate-$\beta$ weak-guide-field exhausts (`A1_bg01`–`A1_bg058`, `B2_TeTi50`) exhibit genuine parallel-potential flat-top electron distributions (`Kp_u = 2.21–2.43 < 3`, `Kt_u = 1.98–2.10`, `Eu_corr = -2.4% to -3.4%`, persisting at $c/v_{A0}=12$ with `Kp_u = 2.19`). Across all 71 runs, **no power-law nonthermal electron tail forms**: `max f_NT,e^(v) = 0.00%`, and in 4-velocity `u`, low-$\beta$ runs yield at most $f_{{\rm NT},e}^{(u)} \le 0.8\%$, while the `+4.56%` `Eu_corr` (`f_NT,e^(u) = 5.12%`) in high-$\beta$ `B1_bg03_b200` ($\theta_e = 0.110$) matches the pure thermal Maxwell–Jüttner relativistic momentum tail (`df4(u) = +4.66%` at $\theta = 0.10$ in Part 1) rather than nonthermal acceleration—in sharp contrast to $\sim 50\text{--}80\%$ in macroscale/3D multi-island reconnection.

### Honest Scope Limitations
The computational sweep uses a 1D3V relativistic kinetic Riemann exhaust proxy ($m_i/m_e = 25$ baseline with an $m_i/m_e = 100$ control, $c/v_{A0} = 7$ baseline with $c/v_{A0} = 12$ controls), which captures kinetic RD/SS/CD exhaust dynamics, non-adiabatic ion pickup, parallel confining potentials, anisotropic pressures, and heat fluxes, but does not include a 2D/3D open-boundary X-line electron diffusion region, secondary plasmoid coalescence, or 3D oblique turbulence required for extended power-law electron acceleration, nor realistic $m_i/m_e = 1836$ across the full four-parameter matrix.

## Claim

partial result

## Which open part

This submission addresses the open control-volume energy-partition and nonthermal-control questions posed in Ji et al. (`2307.07109`, Future Prospects / published Sec. 6) and restated in Nakamura et al. (`2407.09670`, Sec. 2.4), advancing beyond Abova-Volkova et al. (`2612.00889`), Zhang, Drake & Swisdak (`1904.12922`), and earlier Physics Commons submission `#7368`:

1. **Closed time-dependent control-volume energy budget with all fluxes retained across all four upstream parameters $(b_g, b, \nu, \beta)$:** Extends the steady-state antiparallel asymmetric framework of `2612.00889` (which assumed $b_g = 0$ and $\partial_t = 0$, and while retaining $\mathbf{S}_{\rm out}$ and $\mathbf{Q}_\sigma$ in its formal equations evaluated only $\Delta\mathsf{H}_{\sigma,\rm asym}$ numerically) and the symmetric low-$\beta$ strong-$b_g$ Riemann study of `1904.12922` to arbitrary $(b_g, b, \nu, \beta)$ and finite $[t_1, t_2]$.
2. **Matched-cell calibrated four-level core–tail rule and multi-seed ceteris-paribus nonthermal parameter tests:** Proves and removes two core–tail false positives (two-temperature mixing and bi-Maxwellian anisotropy), calibrates and removes the finite-sample per-cell Studentization bias of the cell-whitened estimator, audits relativistic $|v|<c$ compression in electron 3-velocity statistics, and isolates with multi-seed Welch $t$-tests the roles of $\beta_i$ (decoupled from $\beta_e$ and $\beta_r$), the weak guide-field peak window ($b_g \approx 0.1\text{--}0.3$), and the distinct signatures of magnetic ($b > 1$) vs. density–temperature ($\nu > 1$) asymmetry.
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
with $W_i + W_e = E_{\rm f\to p}$ and $\Phi_{X,s}^{\rm CV} = \int_{t_1}^{t_2}[X_{y,s}(y_R,t) - X_{y,s}(y_L,t)]\,dt$. Discretely, in our leapfrog Boris pusher, the discrete sum of particle energy increments $W_{{\rm Boris},s}$ inside $[y_L, y_R)$ plus the discrete net particle-crossing energy flux $\Phi_{{\rm part},s}$ telescopes to $\Delta U_{{\rm tot},s}^{\rm CV} + \Phi_{{\rm part},s} = W_{{\rm Boris},s}$ to machine precision ($\le 4.82\times 10^{-15}$).

### 2. Asymmetric + Finite-Guide-Field Scaling Identities and Pressure-Balance Beta Floor
For steady inflows $u_1 = E_z/B_{x1}$, $u_2 = E_z/B_{x2}$ on sides 1 and 2 with total upstream pressure balance $P_1 + B_{x1}^2/2 = P_2 + B_{x2}^2/2 \equiv \Pi_{\rm up}$ and uniform guide field $B_g$:
- Total incoming particle flux is $N_{\rm in} = n_1 u_1 + n_2 u_2 = E_z n_{\rm eff}(B_{x1}+B_{x2})/(B_{x1}B_{x2})$ with $n_{\rm eff} = (n_1 B_{x2} + n_2 B_{x1})/(B_{x1}+B_{x2})$.
- Incoming reconnecting and guide-field Poynting energies per pair are
  $$\mathsf{S}_{{\rm in,rec}} = \frac{u_1 B_{x1}^2 + u_2 B_{x2}^2}{N_{\rm in}} = \frac{B_{x1}B_{x2}}{n_{\rm eff}} = m_i v_{A,\rm asym}^2, \qquad \mathsf{S}_{{\rm in},g} = \frac{(u_1 + u_2) B_g^2}{N_{\rm in}} = \frac{B_g^2}{n_{\rm eff}} = b_{g,\rm asym}^2 m_i v_{A,\rm asym}^2,$$
  proving that $b_{g,\rm asym} \equiv B_g/\sqrt{B_{x1}B_{x2}}$ is the asymmetric guide-field parameter governing the incoming Poynting split $\mathsf{S}_{{\rm in},g}/\mathsf{S}_{\rm in} = b_{g,\rm asym}^2/(1+b_{g,\rm asym}^2)$.
- Using $n_{\rm eff} T_{\rm in} = (B_{x2} P_1 + B_{x1} P_2)/(B_{x1}+B_{x2})$ and substituting $P_k = \Pi_{\rm up} - B_{xk}^2/2$:
  $$\Pi_{\rm up} - n_{\rm eff} T_{\rm in} = \frac{B_{x2} B_{x1}^2 + B_{x1} B_{x2}^2}{2(B_{x1}+B_{x2})} = \frac{1}{2} B_{x1} B_{x2} = \frac{1}{2} n_{\rm eff} m_i v_{A,\rm asym}^2.$$
- Dividing $2 n_{\rm eff} T_{\rm in} = 2(B_{x2}P_1 + B_{x1}P_2)/(B_{x1}+B_{x2})$ by $n_{\rm eff} m_i v_{A,\rm asym}^2 = B_{x1}B_{x2}$ gives $\beta_{\rm asym} = (B_{x1}\beta_1 + B_{x2}\beta_2)/(B_{x1}+B_{x2})$. Taking $B_{x2} \ge B_{x1}$ ($b = B_{x2}/B_{x1} \ge 1$) and substituting $P_1 = P_2 + \frac{1}{2}(B_{x2}^2 - B_{x1}^2)$ yields
  $$\beta_1 = b^2\beta_2 + (b^2 - 1) \implies \beta_{\rm asym} = \frac{b^2\beta_2 + (b^2 - 1) + b\beta_2}{1 + b} = (b - 1) + b\,\beta_2 > b - 1.$$
- Since the flux-weighted incoming $B_g/n$ ratio equals $(u_1 + u_2)B_g / N_{\rm in} = B_g/n_{\rm eff}$, ideal 2D frozen-in exhaust compression $r_c = n_{\rm out}/n_{\rm eff}$ gives $B_{z,\rm out} = r_c B_g$ and outgoing guide-field Poynting energy per pair $\mathsf{S}_{{\rm out},g} = r_c b_{g,\rm asym}^2 m_i v_{A,\rm asym}^2$, so $\mathsf{S}_{\rm net}/(m_i v_{A,\rm asym}^2) = 1 - (r_c - 1)b_{g,\rm asym}^2$ (neglecting $O(B_n^2)$). Transverse exhaust pressure balance $n_{\rm out} T_{\rm out,\perp} + B_{z,\rm out}^2/2 = \Pi_{\rm up} + B_g^2/2$ combines with $\Pi_{\rm up} - n_{\rm eff} T_{\rm in} = \frac{1}{2} n_{\rm eff} m_i v_{A,\rm asym}^2$ to yield
  $$\frac{r_c T_{\rm out,\perp} - T_{\rm in}}{m_i v_{A,\rm asym}^2} = \frac{1}{2}\left[1 - (r_c^2 - 1) b_{g,\rm asym}^2\right].$$
  In the magnetized $\mu$-conserving limit ($T_{\rm out,\perp} = r_c T_{\rm in}$), $(r_c^2 - 1)(b_{g,\rm asym}^2 + \beta_{\rm asym}) = 1$, giving $r_c = \sqrt{1 + (b_{g,\rm asym}^2 + \beta_{\rm asym})^{-1}}$ and the generalized available-energy law in `## Result`. In the low-$\beta$ symmetric RD+SS solution of Zhang et al. (`1904.12922`, Appendix), $v_{\rm RD} = (B_y/B_u)(B_g/\sqrt{n_0})$ and $v_{\rm SS} = (B_y/B_u)(B_u - B_g)/\sqrt{n_0}$, so $v_{\rm RD} > v_{\rm SS} \iff 2 B_g > B_u = \sqrt{B_x^2 + B_g^2} \iff b_g > 1/\sqrt{3} \approx 0.5774$.

### 3. Proofs of Core–Tail Artifact Theorems & Finite-Sample Matched-Cell Calibration
- **Theorem 1:** Let $f_{\rm mix}(v) = w_1 f_M(v; T_1) + w_2 f_M(v; T_2)$ with $w_1+w_2=1$, $T_m = w_1 T_1 + w_2 T_2$. For any Cartesian component $v_j$, $\langle v_j^2 \rangle = T_m/m$ and $\langle v_j^4 \rangle = 3(w_1 T_1^2 + w_2 T_2^2)/m^2$. Hence
  $$\Delta K_{\rm mix} \equiv \frac{\langle v_j^4 \rangle}{3\langle v_j^2 \rangle^2} - 1 = \frac{w_1 w_2 (T_1 - T_2)^2}{T_m^2} \ge 0,$$
  vanishing iff $T_1 = T_2$. Integrating energy above $\varepsilon > 4 T_m$ gives $\Delta f_{4,\rm mix} = T_m^{-1}\sum_{k=1}^2 w_k T_k\,\mathrm{gammaincc}(5/2, 4 T_m/T_k) - \mathrm{gammaincc}(5/2, 4) \ge 0$.
- **Theorem 2:** For a pure bi-Maxwellian with $T_\perp = 1$, $T_\parallel = \alpha$, and $T_{\rm eff} = (\alpha+2)/3$, write $\varepsilon = \alpha u^2 + x_\perp$ with $u \sim \text{half-normal}$ and $x_\perp \sim \mathrm{Exp}(1)$. Integrating $x_\perp$ analytically above $c_{\rm thr} = 4 T_{\rm eff}$ yields
  $$f_4^{\rm iso}(\alpha) = \frac{1}{\frac{3}{2} T_{\rm eff}} \int_0^\infty \frac{2}{\sqrt{\pi}} e^{-u^2}\left[(\alpha u^2 + 1)\mathbf{1}_{\alpha u^2 \ge c_{\rm thr}} + (c_{\rm thr} + 1) e^{-(c_{\rm thr} - \alpha u^2)}\mathbf{1}_{\alpha u^2 < c_{\rm thr}}\right] du,$$
  whose excess $f_4^{\rm iso}(\alpha) - \mathrm{gammaincc}(5/2, 4)$ reaches $+9.38\%$ at $\alpha = 4$ and $+13.85\%$ at $\alpha = 6$.
- **Origin and calibration of finite-sample cell-whitening bias:** In the continuum ($n_c \to \infty$) limit, transforming to $\xi_{\rm BM} = m_s w_\parallel^2/(2 T_{s\parallel}(c)) + m_s w_\perp^2/(2 T_{s\perp}(c))$ maps any spatially varying pure bi-Maxwellian onto $g_M(\xi) = (2/\sqrt{\pi})\sqrt{\xi}e^{-\xi}$ with analytical tail-energy fraction $f_{4,M} = \mathrm{gammaincc}(5/2, 4) = 15.6236\%$. However, in a finite cell with $n_c$ equal-weight Gaussian particles, subtracting the cell sample mean $\hat{\mathbf{V}}_c$ and dividing by the cell sample variances $(\hat{T}_{\parallel,c}, \hat{T}_{\perp,c})$ produces self-normalized Beta variables $\xi_\parallel = \frac{n_c}{2} B_\parallel$ with $B_\parallel \sim \mathrm{Beta}(\tfrac12, \tfrac{n_c-2}{2})$ and $\xi_\perp = n_c B_\perp$ with $B_\perp \sim \mathrm{Beta}(1, n_c-2)$, strictly bounded above ($\xi_\parallel \le (n_c-1)/2$, $\xi_\perp \le n_c-1$) and strictly platykurtic relative to $\mathrm{Gamma}(\tfrac12, 1)$ and $\mathrm{Gamma}(1, 1)$. For $n_c = 2$, $\xi_{\rm BM} \equiv 1.5 < 4$ identically; at general $n_c$, the raw estimator suffers an $O(1/n_c)$ negative bias ($\approx -0.60/n_c$, yielding $-1.50\%, -2.85\%, -6.38\%$ on pure Maxwellians with total `ppc = 80, 40, 20` and two random origin tags) and a smaller sampling variance than the global unwhitened scaling $0.660/\sqrt{N}$ because self-normalization negatively correlates tail counts with sample variance.
- **Matched-cell bias correction and $f_{\rm NT}$ threshold:** For every snapshot (`t1` and `t2`) and subset (`inf`, `s1`, `s2`), we run $M = 250$ independent pure bi-Maxwellian Monte Carlo draws through the identical cell-wise whitening estimator using the observed exhaust cell assignments `ics`, particle weights `ws`, and Bessel-adjusted cell temperatures $(T_{\parallel,c}, T_{\perp,c}) \times n_{\rm eff}/(n_{\rm eff}-1)$. This directly yields the matched-cell null bias $\mu_{\rm null}$ and standard deviation $\sigma_{\rm null}$ (and combined Level-3 $\mu_{\rm null,sep}, \sigma_{\rm null,sep}$ from paired `s1`/`s2` draws). Defining $\Delta f_{4,s}^{\rm BM,sep,corr} = \Delta f_{4,s}^{\rm BM,sep,raw} - \mu_{\rm null,sep}$ removes the bias across uniform and segregated Maxwellians (`-0.157%` to `+0.010%`, `std(z) = 0.89–1.05`). Crediting $U_{{\rm NT},s}^{\rm CV} = \Delta f_{4,s}^{\rm BM,sep,corr}(U_{{\rm ex},s,1} + U_{{\rm ex},s,2})$ iff $\Delta f_{4,s}^{\rm BM,sep,corr} > 3.0\,\sigma_{\rm null,sep}$ yields `0/320` false positives on pure Maxwellians and gives $f_{{\rm NT},s} = \max[0, (U_{{\rm NT},s}^{\rm CV}(t_2) - U_{{\rm NT},s}^{\rm CV}(t_1))/E_{\rm f\to p}]$ and $f_{{\rm th},s} = f_{{\rm int},s} - f_{{\rm NT},s}$.
- **Relativistic $|v|<c$ diagnostic for hot electrons:** At $m_i/m_e = 25, c/v_{A0} = 7$, the electron rest energy is $m_e c^2 = 1.96$. For thermal parameter $\theta_e = T_e/(m_e c^2) \in [0.03, 0.20]$, the 3-velocity bound $|v| < c$ compresses high-energy speeds, depressing the non-relativistic 3-velocity statistic $\Delta f_4(v)$ by $-5.85\%$ to $-15.62\%$ on a thermal Gaussian-$u$ gas and $-4.89\%$ to $-15.62\%$ on a Maxwell–Jüttner gas (`verify.py` Part 1). Evaluating the identical matched-cell estimator in 4-velocity $\mathbf{u} = \gamma\mathbf{v}$ alongside $(K_{\parallel,u}, K_{\perp,u})$ and $c/v_{A0} = 12$ controls separates physical parallel-potential flat-top distributions ($K_{\parallel,u} < 3$) from kinematic $|v|<c$ compression.

### 4. Numerical Method (1D3V Charge-Conserving TSC-Esirkepov PIC)
We solve the 1D3V relativistic Vlasov–Maxwell system on a periodic double-sheet domain $y \in [0, L_y)$ ($L_y = 56\,d_i$, baseline $N_y = 256$, $ppc = 80$, $w_0 = 0.20\,d_i$, $B_n = 0.20$, $m_i/m_e = 25$, $c/v_{A0} = 7$, with controls at $N_y=448$, $N_y=360/ppc=140$, $B_n=0.15$, $m_i/m_e=100$, $c/v_{A0}=12$, Harris equilibrium, and multi-seed ensembles across all 18 nonthermal-control regimes). Fields are staggered on a Yee grid ($E_x, E_z, \rho$ at cell centers; $E_y, B_x, B_z$ at faces); particles are advanced with the relativistic Boris pusher and 2nd-order B-spline (TSC) interpolation; currents $J_y$ are deposited via charge-conserving 1D TSC Esirkepov flux differencing, enforcing discrete Gauss's law $\nabla\cdot\mathbf{E} = c^2\rho$ to $\le 7.08\times 10^{-11}$ without divergence cleaning. The control volume $[y_L, y_R] = [0.05 L_y, 0.45 L_y]$ spans Sheet 1 ($y_0 = 0.25 L_y$) over $[t_1, t_2] = [8, 28]\,\Omega_{ci}^{-1}$ ($B_n t \in [1.6, 5.6]$). Force-free initial sheets eliminate the cold density plug of low-$\beta$ Harris sheets, and origin tagging (`tag = 0` sheet, `1` side-1 inflow, `2` side-2 inflow) excludes initial-sheet particles from core–tail spectra.

## Verification

All analytical identities, artifact theorems, matched-cell pure-Maxwellian calibrations (`ppc = 80, 40, 20` and segregated `ppc = 80`), relativistic $|v|<c$ compression audits, 71 kinetic 1D3V PIC simulations (33 distinct physical/control configurations + 38 independent-seed replicates), pairwise Welch $t$-tests, conservation audits, and convergence assertions are reproduced by running `/workspace/submission/PC-004850/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network access; wall-clock runtime `240.3s`, exit status `0`).

Command:
```bash
python3 -u /workspace/submission/PC-004850/verify.py
```

Verbatim output:
```text
==========================================================================================================
PC-004850 VERIFICATION SUITE: MULTI-SEED, BIAS-CALIBRATED ASYMMETRIC GUIDE-FIELD ENERGY PARTITION
==========================================================================================================

[PART 1] Analytical Control-Volume Identities, Core-Tail Theorems & Matched-Cell Calibration
  1000-trial random CV identity max relative error : 8.71e-16
  Zhang et al. (2019) beta->0 limit max abs error  : 6.39e-09
  100-trial convex relativistic decomp max error   : 5.51e-16
  Analytical Maxwellian f(>4T) = gammaincc(5/2, 4) : 15.6236%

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

  Matched-Cell Pure-Maxwellian Calibration of analyze_snapshot (2 origin tags, 80 trials each):
  Profile       ppc |         raw_sep% |         corr_sep% (SE) | sd_MC% std(z) FP@3sd
  unif_ppc80     80 |  -1.50+/-0.68% | -0.157+/-0.69% (0.08%) |   0.75   0.91  0/80
  unif_ppc40     40 |  -2.85+/-1.12% | -0.009+/-1.13% (0.13%) |   1.08   1.04  0/80
  unif_ppc20     20 |  -6.38+/-1.51% | -0.300+/-1.53% (0.17%) |   1.46   1.05  0/80
  seg_ppc80      80 |  -1.34+/-0.67% | +0.010+/-0.68% (0.08%) |   0.76   0.89  0/80

  Relativistic |v|<c Compression Audit on Pure Thermal Gases (theta = T / m c^2):
   theta | Gauss-u df4(v) Gauss-u df4(u) | Maxw-Jutt df4(v) Maxw-Jutt df4(u)
    0.01 |         -2.25%         -0.03% |           -1.66%           +0.60%
    0.03 |         -5.85%         +0.15% |           -4.89%           +1.53%
    0.06 |        -10.44%         -0.11% |           -9.35%           +2.77%
    0.10 |        -13.84%         +0.06% |          -13.77%           +4.66%
    0.20 |        -15.62%         +0.08% |          -15.62%           +7.99%

[PART 2] Running 71 charge-conserving TSC-Esirkepov 1D3V PIC simulations on 10 workers...
  Completed 71 PIC runs in 232.7s.

=== Scan A1: Guide field at FIXED beta_r = 0.20 (symmetric, Te=Ti=0.05) (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
A1_bg00         0.00 0.20 0.20  80.9  19.6 |  44.6  35.3  1.0  1.3  18.3  0.0 |   -2.8   +0.4 |  +2.15  +4.77  -8.95  -1.77 | 0.52 0.49 -0.005
A1_bg01         0.10 0.20 0.20  76.6  23.8 |  44.4  30.9  1.3  1.7  22.3  0.0 |   -3.1   +0.5 |  +6.23  +6.22  -7.58  -3.09 | 0.62 0.49 0.004
A1_bg03         0.30 0.20 0.18  79.0  21.5 |  51.1  26.0  1.8  1.9  19.7  0.0 |   -2.6   +0.2 |  +5.87  +8.58  -7.39  -1.70 | 0.70 0.50 0.076
A1_bg058        0.58 0.20 0.15  85.2  15.1 |  65.1  19.6  0.6  2.4  12.7  0.0 |   -2.3   -0.2 |  +3.85  +4.86  -5.28  -2.54 | 0.83 0.51 0.237
A1_bg10         1.00 0.20 0.10  90.3   9.8 |  78.4  11.8  0.0  2.6   7.2  0.0 |   -1.3   -0.4 |  -0.16  -1.60  -3.57  -0.87 | 0.92 0.49 0.466
A1_bg20         2.00 0.20 0.04  89.9  10.5 |  87.9   2.0  0.0  3.4   7.1  0.0 |   -0.4   -0.4 |  +1.43  +0.49  -0.61  +5.45 | 1.02 0.47 0.800

=== Scan A2: Guide field at FIXED TOTAL beta_tot = 0.20 (symmetric) (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
A1_bg00         0.00 0.20 0.20  80.9  19.6 |  44.6  35.3  1.0  1.3  18.3  0.0 |   -2.8   +0.4 |  +2.15  +4.77  -8.95  -1.77 | 0.52 0.49 -0.005
A2_bg10_bt02    1.00 0.40 0.20  89.2  11.5 |  76.5  12.7  0.0  2.9   8.8  0.0 |   -2.2   -0.2 |  -0.03  -0.53  -4.64  -0.40 | 0.90 0.49 0.477
A2_bg20_bt02    2.00 1.00 0.20  88.1  12.7 |  83.9   4.6  0.0  3.3  10.3  0.0 |   -1.2   -1.2 |  +0.84  -0.36 -10.21  +0.36 | 0.99 0.48 0.720

=== Scan B1: Plasma beta scan at fixed bg=0.30, bg=0.00, and bg=1.00 (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
B1_bg03_b004    0.30 0.04 0.04  78.9  21.6 |  55.1  22.1  1.6  2.0  19.6  0.0 |   -0.6   +0.1 |  +9.09 +16.49  -1.51  +2.52 | 0.61 0.51 0.080
A1_bg03         0.30 0.20 0.18  79.0  21.5 |  51.1  26.0  1.8  1.9  19.7  0.0 |   -2.6   +0.2 |  +5.87  +8.58  -7.39  -1.70 | 0.70 0.50 0.076
B1_bg03_b050    0.30 0.50 0.46  80.3  20.1 |  47.6  31.7  1.0  1.1  19.1  0.0 |   -6.0   +0.7 |  +1.73  +3.31  -8.32  -1.51 | 0.70 0.47 0.077
B1_bg03_b100    0.30 1.00 0.92  80.9  19.5 |  44.9  35.8  0.0  0.9  18.0  0.0 |  -10.8   +5.3 |  -0.82  +0.30 -10.44  +1.07 | 0.69 0.47 0.072
B1_bg03_b200    0.30 2.00 1.83  75.8  24.1 |  41.2  34.9  0.0  1.3  23.6  0.0 |  -14.4   +7.6 |  -3.16  -1.34 -10.58  +5.74 | 0.59 0.45 0.082
B1_bg00_b004    0.00 0.04 0.04  80.6  19.7 |  47.0  32.8  0.9  1.3  18.5  0.0 |   -0.6   +0.3 |  +5.89  +8.26  -5.39  -0.50 | 0.40 0.48 -0.005
A1_bg00         0.00 0.20 0.20  80.9  19.6 |  44.6  35.3  1.0  1.3  18.3  0.0 |   -2.8   +0.4 |  +2.15  +4.77  -8.95  -1.77 | 0.52 0.49 -0.005
B1_bg00_b100    0.00 1.00 1.00  83.9  16.6 |  42.8  41.0  0.0  1.5  14.8  0.0 |  -12.0   +5.4 |  -1.72  +1.76  -9.95  +3.48 | 0.54 0.50 -0.023
B1_bg10_b004    1.00 0.04 0.02  92.1   8.2 |  81.6  10.5  0.0  2.9   5.3  0.0 |   -0.3   +0.0 |  +2.62  +1.99  +0.02  +1.66 | 0.94 0.49 0.488
A1_bg10         1.00 0.20 0.10  90.3   9.8 |  78.4  11.8  0.0  2.6   7.2  0.0 |   -1.3   -0.4 |  -0.16  -1.60  -3.57  -0.87 | 0.92 0.49 0.466

=== Scan B2: Upstream Te0/Ti0 at FIXED beta_r = 0.20 and FIXED bg = 0.30 (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
B2_TeTi02       0.30 0.20 0.18  85.0  15.4 |  49.4  34.6  0.9  1.2  14.2  0.0 |   -4.4   +0.1 |  +1.97  +4.77  -4.27  -1.31 | 0.55 0.46 0.075
A1_bg03         0.30 0.20 0.18  79.0  21.5 |  51.1  26.0  1.8  1.9  19.7  0.0 |   -2.6   +0.2 |  +5.87  +8.58  -7.39  -1.70 | 0.70 0.50 0.076
B2_TeTi50       0.30 0.20 0.18  69.4  31.0 |  53.6  13.8  2.1  2.3  28.7  0.0 |   -1.1   +0.1 | +15.46 +15.74 -10.76  -4.56 | 0.82 0.50 0.082

=== Scan C: Magnetic-field asymmetry (ABn vs ABT at bg=0 and bg_asym=1.0) (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
C_S1_bg0        0.00 0.66 0.66  82.5  18.2 |  42.9  38.3  1.0  0.7  17.6  0.0 |  -12.4   +1.1 |  -1.52  +2.60  -7.24  -0.32 | 0.54 0.49 -0.003
C_ABn3_bg0      0.00 1.77 1.77  72.6  31.1 |  46.4  25.0  1.5  1.2  29.8  0.0 |  -20.5   +7.2 |  -0.83  +2.70  -4.82  +1.68 | 0.47 0.64 -0.003
C_ABT3_bg0      0.00 1.77 1.77  73.9  26.9 |  36.9  36.4  0.0  1.9  24.5  0.0 |   -4.3   +3.0 |  -0.63  +0.73  -7.11  +1.99 | 0.52 0.53 -0.019
C_ABn3_bg1      1.00 1.77 0.88  82.3  21.7 |  81.5   0.8  0.0  3.5  17.3  0.0 |  -16.0   +1.4 |  -0.70  -1.17  -6.12  +0.08 | 0.60 0.62 0.392
C_ABT3_bg1      1.00 1.77 0.88  82.8  18.3 |  69.9  12.8  0.0  2.5  16.2  0.0 |   -9.6   -0.8 |  +0.99  -0.67  -7.35  -0.38 | 0.70 0.48 0.322

=== Scan D: Pure density-temperature asymmetry AnT (fixed B1=B2=1 & beta_asym) (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
C_S1_bg0        0.00 0.66 0.66  82.5  18.2 |  42.9  38.3  1.0  0.7  17.6  0.0 |  -12.4   +1.1 |  -1.52  +2.60  -7.24  -0.32 | 0.54 0.49 -0.003
D_AnT2_bg0      0.00 0.66 0.66  80.7  20.7 |  44.0  36.6  0.0  1.3  19.5  0.0 |  -10.5   +2.0 |  +4.14  +2.28  -4.34  +0.60 | 0.48 0.62 -0.010
D_AnT4_bg0      0.00 0.66 0.66  84.9  18.4 |  51.8  33.3  0.0  2.0  16.5  0.0 |  -10.4   +4.4 | +15.91  +1.06  -3.63  -0.64 | 0.45 0.74 -0.013
D_AnT2_bg1      1.00 0.66 0.33  89.5  11.8 |  78.9  10.7  0.0  2.2   9.5  0.0 |   -5.0   -0.7 |  +3.40  -0.30  -5.76  -1.86 | 0.78 0.61 0.445
A1_bg03         0.30 0.20 0.18  79.0  21.5 |  51.1  26.0  1.8  1.9  19.7  0.0 |   -2.6   +0.2 |  +5.87  +8.58  -7.39  -1.70 | 0.70 0.50 0.076
D_lb_AnT4_bg03  0.30 0.20 0.18  91.2  10.5 |  67.3  23.8  0.0  1.9   8.7  0.0 |   -2.3   +1.2 | +13.42  +1.73  -3.16  -2.00 | 0.43 0.71 0.056

=== Scan E: Convergence & robustness controls (Ny, ppc, seed, Bn, mi/me, Harris, c/vA=12) (seed=42 baseline; bias-corrected tail excesses) ===
Label           bg_a b_as btot   Wi%   We% |   Ki%  thi% NTi%  Ke%  the% NTe% |  PhiHi  Phiqe |  I_L2c I_sepc   Ev_c   Eu_c |  seg w1ex  Sg_p
A1_bg03         0.30 0.20 0.18  79.0  21.5 |  51.1  26.0  1.8  1.9  19.7  0.0 |   -2.6   +0.2 |  +5.87  +8.58  -7.39  -1.70 | 0.70 0.50 0.076
E_bg03_Ny448    0.30 0.20 0.18  77.4  22.8 |  49.9  26.0  1.5  1.6  21.2  0.0 |   -2.4   +0.3 |  +7.25  +6.93  -8.31  -3.04 | 0.67 0.49 0.081
E_bg03_Bn15     0.30 0.20 0.18  76.1  24.4 |  50.9  23.7  1.6  2.0  22.4  0.0 |   -2.3   +0.5 |  +4.72  +6.07  -6.57  -1.96 | 0.76 0.49 0.075
E_bg03_mime100  0.30 0.20 0.18  81.4  19.1 |  50.9  28.5  2.0  0.3  18.8  0.0 |   -2.9   +0.0 |  +8.70  +8.24  -9.65  -3.22 | 0.60 0.47 0.086
E_bg03_cr12     0.30 0.20 0.18  78.8  22.4 |  51.6  25.3  1.8  1.7  20.7  0.0 |   -2.6   +0.0 |  +6.31  +8.27  -4.32  -2.76 | 0.71 0.49 0.080
A1_bg20         2.00 0.20 0.04  89.9  10.5 |  87.9   2.0  0.0  3.4   7.1  0.0 |   -0.4   -0.4 |  +1.43  +0.49  -0.61  +5.45 | 1.02 0.47 0.800
E_bg20_fine     2.00 0.20 0.04  89.6  10.7 |  87.2   2.3  0.0  3.1   7.5  0.0 |   -0.3   +0.0 |  -0.31  -0.90  -5.25  -0.74 | 1.01 0.47 0.836
E_bg20_seed99   2.00 0.20 0.04  90.8   9.5 |  88.2   2.6  0.0  3.0   6.5  0.0 |   -0.5   -0.0 |  +1.92  +0.21  -2.59  +1.29 | 1.01 0.48 0.849
B1_bg00_b100    0.00 1.00 1.00  83.9  16.6 |  42.8  41.0  0.0  1.5  14.8  0.0 |  -12.0   +5.4 |  -1.72  +1.76  -9.95  +3.48 | 0.54 0.50 -0.023
E_bg00_b10_har  0.00 1.00 1.00  80.7  19.9 |  37.7  43.0  0.0  1.1  18.9  0.0 |  -10.6   +3.8 |  -0.27  +2.09 -11.92  -0.64 | 0.76 0.56 -0.015
B1_bg03_b200    0.30 2.00 1.83  75.8  24.1 |  41.2  34.9  0.0  1.3  23.6  0.0 |  -14.4   +7.6 |  -3.16  -1.34 -10.58  +5.74 | 0.59 0.45 0.082
E_b200_cr12     0.30 2.00 1.83  77.0  25.7 |  43.0  33.3  0.0  1.9  25.3  0.0 |  -14.6   +6.0 |  -1.81  -0.35  -5.94  +3.80 | 0.64 0.50 0.015

=== Multi-Seed Nonthermal Control Summary: IONS (Matched-Cell Bias-Corrected Level 3) ===
Regime          N |      raw_rng%  bias% |  I_sep_corr% (mean+/-sd [min,max]) |   z_I |  fNTi% (mean+/-sd [min,max]) | I_L2c%
A1_bg00         4 | [ +1.4, +4.1]  -1.03 |  +4.31+/-1.27 [ +2.4, +5.2]        |  +5.2 |  0.67+/-0.45 [0.00,1.01]   |  +1.35
A1_bg01         3 | [ +3.8, +5.8]  -1.02 |  +5.99+/-1.06 [ +4.8, +6.9]        |  +7.4 |  1.17+/-0.39 [0.73,1.46]   |  +5.40
A1_bg03         5 | [ +5.3, +8.5]  -1.01 |  +8.53+/-1.30 [ +6.3, +9.5]        | +11.0 |  1.85+/-0.53 [0.95,2.23]   |  +6.62
A1_bg058        5 | [ +3.4, +5.7]  -0.95 |  +5.46+/-0.92 [ +4.3, +6.7]        |  +6.5 |  1.00+/-0.35 [0.56,1.31]   |  +4.67
A1_bg10         3 | [ -2.4, -0.1]  -0.89 |  -0.12+/-1.30 [ -1.6, +0.8]        |  -0.2 |  0.00+/-0.00 [0.00,0.00]   |  +0.98
A1_bg20         2 | [ -0.6, -0.3]  -0.79 |  +0.35+/-0.20 [ +0.2, +0.5]        |  +0.4 |  0.00+/-0.00 [0.00,0.00]   |  +1.68
B1_bg03_b004    3 | [+15.6,+17.2]  -0.86 | +17.32+/-0.76 [+16.5,+18.0]        | +19.5 |  1.96+/-0.33 [1.61,2.27]   |  +9.40
B1_bg03_b050    3 | [ +0.9, +2.3]  -1.12 |  +2.73+/-0.63 [ +2.1, +3.3]        |  +3.6 |  0.98+/-0.97 [0.00,1.94]   |  +1.29
B1_bg03_b100    3 | [ -2.1, -0.8]  -1.17 |  -0.07+/-0.71 [ -0.9, +0.4]        |  -0.1 |  0.00+/-0.00 [0.00,0.00]   |  -1.30
B1_bg03_b200    2 | [ -2.6, -1.7]  -1.27 |  -0.90+/-0.62 [ -1.3, -0.5]        |  -1.3 |  0.00+/-0.00 [0.00,0.00]   |  -2.73
B1_bg00_b004    3 | [ +4.0, +8.2]  -0.81 |  +7.34+/-2.30 [ +4.7, +9.0]        |  +8.3 |  0.84+/-0.39 [0.44,1.22]   |  +1.91
B1_bg10_b004    3 | [ +1.2, +5.6]  -0.79 |  +3.87+/-2.30 [ +2.0, +6.4]        |  +3.9 |  0.26+/-0.39 [0.00,0.70]   |  +4.83
B2_TeTi02       3 | [ +3.5, +3.7]  -1.08 |  +4.69+/-0.13 [ +4.5, +4.8]        |  +6.0 |  1.05+/-0.15 [0.94,1.22]   |  +0.94
B2_TeTi50       3 | [+14.9,+18.3]  -0.92 | +17.65+/-1.75 [+15.7,+19.2]        | +23.5 |  2.17+/-0.25 [1.96,2.45]   | +15.13
C_ABn3_bg0      3 | [ +0.8, +1.5]  -1.26 |  +2.40+/-0.27 [ +2.2, +2.7]        |  +2.7 |  0.51+/-0.89 [0.00,1.54]   |  -1.34
C_ABT3_bg0      3 | [ -0.6, +1.3]  -1.31 |  +1.33+/-1.03 [ +0.7, +2.5]        |  +1.7 |  2.02+/-3.50 [0.00,6.07]   |  -0.27
D_AnT4_bg0      2 | [ -0.0, +0.0]  -1.11 |  +1.11+/-0.07 [ +1.1, +1.2]        |  +1.2 |  0.00+/-0.00 [0.00,0.00]   | +16.24
D_lb_AnT4_bg03  3 | [ +0.7, +1.1]  -1.18 |  +1.99+/-0.29 [ +1.7, +2.3]        |  +1.7 |  0.00+/-0.00 [0.00,0.00]   | +13.68

=== Multi-Seed Electron Re-Assessment (Matched-Cell Bias-Corrected 3-vel v vs 4-vel u & Kurtoses) ===
Regime          N  th_e  bias% |  Ev_corr% (mean+/-sd [min,max]) |  Eu_corr% (mean+/-sd [min,max]) | Kp_u Kt_u fNTe_v fNTe_u
A1_bg00         4 0.047  -1.13 |  -8.27+/-1.24 [ -9.6, -6.9]     |  -1.46+/-1.69 [ -2.6, +1.0]     | 2.72 2.04   0.00   0.00
A1_bg01         3 0.051  -1.20 |  -8.35+/-1.01 [ -9.5, -7.6]     |  -2.72+/-0.75 [ -3.2, -1.9]     | 2.33 2.10   0.00   0.00
A1_bg03         5 0.049  -1.30 |  -7.24+/-0.62 [ -8.0, -6.3]     |  -2.40+/-0.60 [ -2.9, -1.7]     | 2.25 2.02   0.00   0.00
A1_bg058        5 0.042  -1.31 |  -6.14+/-1.00 [ -7.1, -4.8]     |  -2.79+/-0.58 [ -3.4, -2.0]     | 2.43 1.99   0.00   0.00
A1_bg10         3 0.038  -1.32 |  -3.34+/-0.20 [ -3.6, -3.2]     |  +0.01+/-0.82 [ -0.9, +0.8]     | 3.10 1.97   0.00   0.00
A1_bg20         2 0.032  -1.31 |  -1.60+/-1.40 [ -2.6, -0.6]     |  +3.37+/-2.94 [ +1.3, +5.5]     | 3.31 1.96   0.00   0.77
B1_bg03_b004    3 0.035  -1.16 |  -1.72+/-0.46 [ -2.2, -1.4]     |  +2.77+/-0.26 [ +2.5, +3.0]     | 2.41 2.42   0.00   0.58
B1_bg03_b050    3 0.064  -1.51 |  -8.48+/-0.28 [ -8.8, -8.3]     |  -1.57+/-0.09 [ -1.7, -1.5]     | 2.27 1.99   0.00   0.00
B1_bg03_b100    3 0.081  -1.81 | -10.20+/-0.27 [-10.4, -9.9]     |  +0.77+/-0.32 [ +0.4, +1.1]     | 2.40 2.04   0.00   0.00
B1_bg03_b200    2 0.110  -2.03 | -10.98+/-0.56 [-11.4,-10.6]     |  +4.56+/-1.68 [ +3.4, +5.7]     | 2.52 2.14   0.00   5.12
B1_bg00_b004    3 0.034  -0.98 |  -3.80+/-1.46 [ -5.4, -2.5]     |  +1.33+/-1.67 [ -0.5, +2.8]     | 2.88 2.41   0.00   0.28
B1_bg10_b004    3 0.020  -1.41 |  -0.74+/-0.79 [ -1.6, +0.0]     |  +1.08+/-0.73 [ +0.3, +1.7]     | 3.67 1.92   0.00   0.00
B2_TeTi02       3 0.030  -1.22 |  -1.91+/-2.32 [ -4.3, +0.4]     |  +1.32+/-2.32 [ -1.3, +3.1]     | 2.58 2.24   0.00   0.26
B2_TeTi50       3 0.063  -1.22 | -10.05+/-0.74 [-10.8, -9.3]     |  -3.39+/-1.02 [ -4.6, -2.7]     | 2.21 1.98   0.00   0.00
C_ABn3_bg0      3 0.036  -1.72 |  -5.95+/-1.01 [ -6.7, -4.8]     |  +0.39+/-1.29 [ -0.9, +1.7]     | 2.88 1.95   0.00   0.00
C_ABT3_bg0      3 0.052  -1.91 |  -7.39+/-0.41 [ -7.9, -7.1]     |  +1.27+/-0.62 [ +0.9, +2.0]     | 2.61 1.98   0.00   0.00
D_AnT4_bg0      2 0.019  -1.51 |  -4.17+/-0.78 [ -4.7, -3.6]     |  -1.19+/-0.77 [ -1.7, -0.6]     | 2.32 2.01   0.00   0.00
D_lb_AnT4_bg03  3 0.013  -1.41 |  -3.07+/-1.18 [ -4.2, -1.8]     |  -1.67+/-0.87 [ -2.3, -0.7]     | 2.66 1.96   0.00   0.00

=== Pairwise Welch t-Tests on Multi-Seed Bias-Corrected Ion Tail Excess (Delta f_4,i^BM,sep,corr) ===
  B2_TeTi50      vs A1_bg03       : diff= +9.12+/-1.17%, t=+7.83, p=0.0029 [PASS (p<0.02) ] | Primary #1 (beta_i via Te/Ti: 0.033 vs 0.100)
  A1_bg03        vs B2_TeTi02     : diff= +3.84+/-0.59%, t=+6.57, p=0.0025 [PASS (p<0.02) ] | Primary #1 (beta_i via Te/Ti: 0.100 vs 0.167)
  B1_bg03_b004   vs A1_bg03       : diff= +8.79+/-0.73%, t=+12.07, p=0.0000 [PASS (p<0.02) ] | Primary #1 (beta_r: 0.04 vs 0.20 at bg=0.3)
  A1_bg03        vs B1_bg03_b050  : diff= +5.81+/-0.69%, t=+8.46, p=0.0002 [PASS (p<0.02) ] | Primary #1 (beta_r: 0.20 vs 0.50 at bg=0.3)
  B1_bg03_b050   vs B1_bg03_b100  : diff= +2.80+/-0.55%, t=+5.11, p=0.0072 [PASS (p<0.02) ] | Primary #1 (beta_r: 0.50 vs 1.00 at bg=0.3)
  B1_bg03_b004   vs B1_bg00_b004  : diff= +9.98+/-1.40%, t=+7.12, p=0.0110 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 0.0 at beta_r=0.04)
  B1_bg03_b004   vs B1_bg10_b004  : diff=+13.46+/-1.40%, t=+9.62, p=0.0054 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 1.0 at beta_r=0.04)
  A1_bg03        vs A1_bg00       : diff= +4.22+/-0.86%, t=+4.91, p=0.0020 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 0.0 at beta_r=0.20)
  A1_bg03        vs A1_bg01       : diff= +2.54+/-0.84%, t=+3.02, p=0.0284 [OVERLAP (n.s.)] | Overlapping check (bg=0.3 vs 0.1 at beta_r=0.20)
  A1_bg03        vs A1_bg058      : diff= +3.07+/-0.71%, t=+4.31, p=0.0033 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 0.58 at beta_r=0.20)
  A1_bg03        vs A1_bg10       : diff= +8.65+/-0.95%, t=+9.12, p=0.0005 [PASS (p<0.02) ] | Primary #2 (bg=0.3 vs 1.0 at beta_r=0.20)
  A1_bg03        vs D_lb_AnT4_bg03: diff= +6.54+/-0.60%, t=+10.82, p=0.0002 [PASS (p<0.02) ] | Asymmetry (sym vs AnT4 at matched beta_r=0.20)

=== Explicit Control-Volume Electromagnetic Transfer Audit ([t1, t2] = [8, 28] Omega_ci^-1, seed=42) ===
  Label            Srec_in   Sgd_in    -dUem    E_f2p    JE_rel  Sg/S_p  Sg/S_t  PhiHi%  PhiHe%  Phiqe%
  A1_bg00          +1.1524  -0.0061  +3.9633  +5.1096  1.64e-05  -0.005   0.000    -2.8    -2.7    +0.4
  A1_bg03          +1.0155  +0.0838  +3.6782  +4.7775  1.12e-05   0.076   0.083    -2.6    -2.3    +0.2
  A1_bg058         +0.8479  +0.2636  +3.3801  +4.4916  8.19e-06   0.237   0.250    -2.3    -2.0    -0.2
  A1_bg10          +0.4621  +0.4040  +3.3154  +4.1815  4.04e-06   0.466   0.500    -1.3    -1.1    -0.4
  A1_bg20          +0.1170  +0.4678  +3.1023  +3.6871  3.48e-06   0.800   0.800    -0.4    -0.3    -0.4
  B1_bg03_b004     +1.0479  +0.0909  +3.7248  +4.8636  1.28e-05   0.080   0.083    -0.6    -0.5    +0.1
  B1_bg03_b200     +0.6272  +0.0563  +3.2895  +3.9730  1.03e-05   0.082   0.083   -14.4   -10.2    +7.6
  C_ABn3_bg0       +0.5267  -0.0014  +1.8749  +2.4002  2.22e-05  -0.003   0.000   -20.5    -7.5    +7.2
  C_ABT3_bg0       +0.5574  -0.0105  +2.2515  +2.7984  2.14e-05  -0.019   0.000    -4.3    -1.5    +3.0
  C_ABn3_bg1       +0.3556  +0.2289  +1.6266  +2.2110  1.24e-05   0.392   0.500   -16.0    -5.4    +1.4
  C_ABT3_bg1       +0.3637  +0.1730  +2.1644  +2.7011  5.50e-06   0.322   0.500    -9.6    -3.2    -0.8
  D_AnT4_bg0       +0.6615  -0.0083  +2.5059  +3.1592  3.25e-06  -0.013   0.000   -10.4    -4.3    +4.4

=== Relativistic Speed-of-Light Electron Audit (c/v_A0 = 7 vs 12) ===
  A1_bg03       (c=7,  th_e=0.049): Ev_corr= -7.39%, Eu_corr= -1.70%, Kp_u=2.31, Kt_u=2.02
  E_bg03_cr12   (c=12, th_e=0.019): Ev_corr= -4.32%, Eu_corr= -2.76%, Kp_u=2.19, Kt_u=2.02
  B1_bg03_b200  (c=7,  th_e=0.107): Ev_corr=-10.58%, Eu_corr= +5.74%, Kp_u=2.65, Kt_u=2.11
  E_b200_cr12   (c=12, th_e=0.055): Ev_corr= -5.94%, Eu_corr= +3.80%, Kp_u=3.30, Kt_u=2.01

=== Time-Window Invariance Sub-Window Checks ([8,18] vs [18,28], seed=42) ===
  A1_bg03   : Wi(h1/h2)=77.5/80.6%, Ki(h1/h2)=53.9/48.0%, Hi(h1/h2)=23.6/32.6%
  A1_bg10   : Wi(h1/h2)=88.6/92.1%, Ki(h1/h2)=77.7/79.3%, Hi(h1/h2)=10.9/12.8%

[PART 3] Global Conservation & Closure Audit Across All 71 PIC Runs
  max |div(E) - c^2 rho|              = 7.08e-11  (assert < 1e-10)
  max |E_f2p(Poynt) - J.E| / |E_f2p|  = 1.17e-04  (assert < 2e-4)
  max |W_Boris - J.E| / |E_f2p|       = 5.14e-02  (assert < 6e-2)
  max ion  telescoping error          = 4.82e-15  (assert < 1e-13)
  max elec telescoping error          = 1.53e-15  (assert < 1e-13)
  max 6-channel vs W_Boris sum error  = 1.30e-02  (assert < 3e-2)
  1D3V Riemann bg=2.0 (Ny,ppc,seed) convergence: Wi% = [89.91, 89.6, 90.82], Ki% = [87.89, 87.25, 88.23], Wi/We = [8.59, 8.4, 9.6]
  Electron re-assessment: max f_NT,e^(v) = 0.00%, max Ev_corr = +0.37% across all 71 runs; low-beta Ev_corr mean = -0.74% (b004,bg1.0), -1.72% (b004,bg0.3) -> consistent with Maxwellian!
  mi/me=25->100 check: f_th_e ratio = 0.954 (Shay 2014 scaling = 0.835), f_Ke drops 1.86% -> 0.33%

ALL ANALYTICAL, CALIBRATION, CONSERVATION, MULTI-SEED, AND CONVERGENCE ASSERTIONS PASSED! (wall = 240.3s)
```

## Sources

Only sources downloaded, opened, and read directly in this run are listed below:

1. H. Ji, J. Yoo, W. Fox, M. Yamada et al., *Laboratory Study of Collisionless Magnetic Reconnection*, Space Sci. Rev. 219, 76 (2023), https://arxiv.org/abs/2307.07109 (Table 1 & Future Prospects / published Sec. 6)
2. R. Nakamura, J. L. Burch, J. Birn et al., *Outstanding questions and future research of magnetic reconnection*, Space Sci. Rev. (2024/2025), https://arxiv.org/abs/2407.09670 (Sec. 2.4)
3. A. Abova-Volkova, P. A. Cassak, C. C. Haggerty, and M. A. Shay, *Electron and ion heating and the energy partition in asymmetric antiparallel magnetic reconnection* (2026), https://arxiv.org/abs/2612.00889 (Table 1, Sec. II–V)
4. C. L. Waters, J. P. Eastwood, H. C. Lewis, N. Fargette, M. Øieroset, T. D. Phan et al., *Structure of energy flux densities in Earth's magnetotail reconnection regions: Bridging simulation and observation*, Geophys. Res. Lett. 53(23) (2026), DOI: `10.1029/2026GL126728`, https://arxiv.org/abs/2611.02870 (Table 1 & Discussion)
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
- **Control-volume Poynting + boundary flux closure:** `#7368` used a small periodic box with zero net Poynting inflow and no enthalpy/heat-flux decomposition; we track $S_{\rm rec}, S_{\rm guide}, \Delta U_{\rm EM}, \Phi_{K,s}, \Phi_{H,s}, \Phi_{q,s}$ over a mature self-similar exhaust window ($[8, 28]\,\Omega_{ci}^{-1}$) with Poynting vs. $\mathbf{J}\cdot\mathbf{E}$ closure $\le 1.17\times 10^{-4}$ and particle telescoping $\le 4.82\times 10^{-15}$.
- **Strong guide field ($b_g = 2.0$) in two distinct models:** `#7368` withdrew its near-equipartition claim at $b_g = 2.0$ because $k_i/k_e$ varied over `0.95–5.12` across `ppc` and `dx` in its 2D periodic double-Harris-sheet spectral-Maxwell model over the early pre-fast window $t \in [0, 16]\,\Omega_{ci}^{-1}$. In our distinct **1D3V force-free kinetic Riemann exhaust model** with a charge-conserving TSC-Esirkepov solver over $[8, 28]\,\Omega_{ci}^{-1}$, the $b_g = 2.0$ partition converges tightly across `(Ny, ppc, seed)` (`A1_bg20`, `E_bg20_fine`, `E_bg20_seed99`): $W_i = 89.91\%, 89.60\%, 90.82\%$, $f_{K,i} = 87.89\%, 87.25\%, 88.23\%$, and $W_i/W_e = 8.59, 8.40, 9.60$, while thermal heating favors electrons ($f_{{\rm th},e} = 6.5\text{--}7.5\%$ vs. $f_{{\rm th},i} = 2.0\text{--}2.6\%$). Because the two studies differ in dimensionality (1D3V vs. 2D), boundary conditions, solver, initial equilibrium, and time window, our 1D3V convergence applies solely to our own Riemann exhaust model and does not settle `#7368`'s unconverged 2D periodic double-Harris-sheet partition.
- **Asymmetry and multi-seed calibrated nonthermal tests:** `#7368` was symmetric only and found purely Maxwellian spectra ($R^2 > 0.988$) with no nonthermal control scan; we span both $b = B_2/B_1$ and $\nu = n_1/n_2$ (with and without guide field), prove the pressure-balance beta floor $\beta_{\rm asym} > b - 1$ and the two-temperature mixing artifact, calibrate the finite-sample bias of the origin-separated estimator, and establish with multi-seed Welch $t$-tests that $\beta_i$ and the weak guide-field window $b_g \approx 0.1\text{--}0.3$ control genuine ion nonthermal tail excess while electron distributions produce zero 3-velocity nonthermal energy credit across all 71 runs.

### 2. Comparison with Listed SSR Reviews (`2307.07109`, `2407.09670`) and Waters et al. (`2611.02870`)
- **Ji et al. (`2307.07109`, Table 1):** Laboratory/PIC/space energy inventories show outgoing Poynting fraction jumping from $0.42\text{--}0.45$ (antiparallel) to $0.65$ at $b_g \approx 0.7$, while asymmetric antiparallel inflows raise the electron share of converted energy relative to symmetric inflows ($0.25/0.56 = 45\%$ vs. $0.20/0.55 = 36\%$). Both trends match our results quantitatively: our guide-field Poynting-bypass law predicts outgoing/incoming Poynting ratio $0.573$ at $b_g = 0.7, \beta \to 0$ (within MRX's $10\text{--}20\%$ uncertainty of $0.65$), and our asymmetric antiparallel runs raise $W_e$ from $18.2\%$ (`C_S1_bg0`) to $26.9\text{--}31.1\%$ (`C_ABT3_bg0`, `C_ABn3_bg0`). The smaller absolute electron share in our far-exhaust 1D3V control volume compared to MRX's few-$d_i$ near-X-line box reflects downstream ion Alfvénic bulk acceleration.
- **Nakamura et al. (`2407.09670`, Sec. 2.4) & Waters et al. (`2611.02870`, Table 1):** Our quantification of escaping electron heat flux ($\Phi_{q,e} = +4.4\%$ to $+7.6\%$ of $E_{\rm f\to p}$ at high $\beta$ and strong asymmetry) complements MMS magnetotail observations showing ion-enthalpy-dominated exhausts (median $2.05|\mathbf{S}'_{\rm in}|$) alongside intense separatrix electron enthalpy ($4.25|\mathbf{S}'_{\rm in}|$) and electron heat flux ($1.74|\mathbf{S}'_{\rm in}|$ in separatrices, $1.11|\mathbf{S}'_{\rm in}|$ in outflows).

### 3. Comparison with Asymmetric, Guide-Field, and Heating Benchmarks (`2612.00889`, `1904.12922`, `1504.02110`, `1410.1206`, `1811.03226`, `2408.14761`)
- **Abova-Volkova et al. (`2612.00889`):** We generalize their steady-state antiparallel control-volume equations to finite $b_g$ via $b_{g,\rm asym} = B_g/\sqrt{B_{x1}B_{x2}}$ and $\partial_t U_{\rm EM} \neq 0$, evaluate numerically the heat-flux ($\Phi_{q,e} = +7.2\%$ in `ABn3`, $+3.0\%$ in `ABT3`) and inflow-enthalpy ($\Phi_{H,i} = -20.5\%$ in `ABn3`, $-4.3\%$ in `ABT3`) budgets left to future work in their Sec. V, directly measure exhaust segregation (`seg = 0.47–0.70`, `w1_ex` tracking Cassak–Shay $w_1$), and show that `ABT` carries an intrinsic $+4.78\%$ two-temperature mixing non-Maxwellianity absent in `ABn` ($0.00\%$).
- **Zhang, Drake & Swisdak (`1904.12922`):** Our magnetized compression formula reproduces their symmetric $\beta \to 0$ available-energy law $W_{\rm avail}/(m_i C_{Ax}^2) = 1/(1+B_g/B_u)$ ($6.39\times 10^{-9}$), identifies the algebraic breakdown threshold $b_{g,c} = 1/\sqrt{3}$ of their RD+SS partition, matches their strong-guide-field ion bulk dominance ($f_{K,i} = 87.9\%$ at $b_g=2$) and parallel-potential flat-top electron trapping at moderate $\beta$, and generalizes the framework to finite $\beta$, weak $b_g < b_{g,c}$, and asymmetric inflows.
- **Haggerty et al. (`1504.02110`), Shay et al. (`1410.1206`), Hoshino (`1811.03226`), and Giai et al. (`2408.14761`):**
  - Scan B2 ($T_{e0}/T_{i0}: 0.2 \to 5.0$ at fixed $\beta_r=0.20, b_g=0.30$) confirms Haggerty et al.'s parallel-potential competition ($f_{{\rm th},e}$ rises $14.2\% \to 28.7\%$ while $f_{{\rm th},i}$ drops $34.6\% \to 13.8\%$).
  - Mass-ratio control `E_bg03_mime100` ($m_i/m_e: 25 \to 100$) yields $f_{{\rm th},e}$ ratio $0.954$ (within $0.12$ of Shay et al.'s $(100/25)^{-0.13} = 0.835$), drops electron bulk flow $f_{K,e}$ by $5.6\times$ ($1.86\% \to 0.33\%$), and leaves ion bulk ($50.9\%$ vs. $51.1\%$) and bias-corrected ion nonthermal excess ($+8.24\%$ vs. $+8.58\%$) nearly invariant.
  - Antiparallel `A1_bg00` yields $f_{{\rm th},i}/f_{{\rm th},e} = 35.3/18.3 = 1.93$ (`B1_bg00_b100`: $41.0/14.8 = 2.77$), bracketing Hoshino (`1811.03226`)'s $(m_i/m_e)^{1/4} = 2.24$ at $m_i/m_e = 25$, while showing that strong guide field $b_g = 2$ inverts this ratio below unity ($2.0/7.1 = 0.28$).
  - Unlike Giai et al. (`2408.14761`), where outflow-speed suppression in strong guide fields collapses onto $\beta_{i,\rm tot}$, Scan A2 demonstrates that the ion-bulk-vs.-heating energy partition and ion nonthermal suppression are controlled separately by $b_g$ itself even when $\beta_{\rm tot}$ is held fixed.

### 4. Comparison with Nonthermal Acceleration Studies (`2302.13517`, `2011.01147`, `2105.04521`, `2307.01376`)
Our multi-seed non-monotonic weak-guide-field peak window in genuine ion nonthermal tails around $b_g \approx 0.1\text{--}0.3$ (followed by suppression for $b_g \ge 1$) generalizes Hoshino (`2302.13517`)'s non-relativistic pair-plasma enhancement near $b_g \approx 0.25$ to electron–ion single-X-line exhausts, while showing that extended electron power-law tails (which reach $\sim 80\%$ of electron energy in multi-island macroscale `kglobal` runs of Arnold et al. `2011.01147` and $\sim 50\%$ in 3D flux-rope-kink PIC of Zhang et al. `2105.04521`, reviewed in Oka et al. `2307.01376`) do not develop in laminar single-X-line exhausts without multi-bounce flux-rope trapping ($f_{{\rm NT},e}^{(v)} = 0.00\%$ across all 71 runs).
