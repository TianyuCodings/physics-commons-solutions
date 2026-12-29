# PC-1905: Traceable Microscopic Derivation of Elastoplastic Model Parameters and Post-Rearrangement Partial-Memory Renewal via Schur-Complement Harmonic-Matrix Probing

## Result

We construct and verify a fully traceable, zero-bulk-refit micro-to-meso mapping that extracts every parameter of a spatially coupled 2D compressible anharmonic Eshelby elastoplastic model (EPM)—local elastic moduli, coarse-graining block length $\ell$, initial residual stresses and yield thresholds, threshold-correlated plastic dipole moments $M_p$, saddle-node anharmonic basin softening, and the **post-rearrangement partial-memory renewal kernel**—directly from **static, unsheared** atomistic glass configurations, with **zero fitting to bulk stress–strain curves**.

All atomistic configurations, Swap Monte Carlo equilibration proofs, static cavity probes, and held-out athermal quasistatic shear (AQS) trajectories are generated deterministically by the bundled script `generate_data.py` and stored in `data/` (`configs_n1024.npz`, `configs_n400.npz`, `equilibration_evidence.json`, `benchmark_n1024.json.gz`, `benchmark_n400.json.gz`), covering **176 strictly certified inherent structures** across four parent temperatures $T_p \in \{0.500, 0.160, 0.100, 0.065\}$ of the canonical 2D continuously polydisperse soft-sphere glass former ($\rho = 1.0$, $r_c = 1.25\sigma_{ij}$, $\epsilon = 0.2$, $\sigma_{\min}/\sigma_{\max} = 0.45$): **96 glasses at $N = 1024$** ($L = 32\sigma$: 32 independent static extraction glasses + 64 held-out AQS test glasses, 16 per $T_p$, spanning ductile overshoot $\sigma_{\text{peak}}/\sigma_{\text{ss}} = 1.133\text{–}1.178$ to brittle-like yielding $\sigma_{\text{peak}}/\sigma_{\text{ss}} = 1.955$) and **80 glasses at $N = 400$** ($L = 20\sigma$: 16 independent static extraction glasses + 64 held-out AQS test glasses, plus pre-quench thermal liquid configurations).

1. **Traceable Swap MC Equilibration and Certified Strict Local Minima (Both $N = 1024$ and $N = 400$):**
   - Exact detailed-balance rank-window Swap Monte Carlo ($p_{\text{swap}} = 0.25$, symmetric rank window $K = N/4$; cross-checked against pure translational Standard MC at $T_p = 0.500$ [$e_{\text{IS}} = 0.22588 \pm 0.00122$ vs. $0.22690 \pm 0.00097$] and $T_p = 0.400$ [$0.24427 \pm 0.00077$ vs. $0.24534 \pm 0.00086$]) equilibrates every glass for $18.2\times\text{–}136.5\times \tau_\alpha^{\text{swap}}$ ($20{,}000$ to $240{,}000$ sweeps).
   - Across all four $T_p$, production self-intermediate scattering functions decay to $|F_s(k^*, t_{\text{prod}})| \le 0.024$, test-chain snapshot separations satisfy $|F_s(k^*, \Delta t_{\text{sep}})| \le 0.015$, inherent-structure energies are stationary and agree between $N = 1024$ and $N = 400$ ($e_{\text{IS}} = 0.2292/0.2261$ at $T_p = 0.500$, $0.2008/0.2005$ at $0.160$, $0.1778/0.1757$ at $0.100$, and $0.1567/0.1599$ at $0.065$), and structural checks confirm amorphous non-demixed liquids ($\langle|\Psi_6|\rangle \in [0.475, 0.529]$, low-$k$ partial structure factor $S_{\text{small}}(k_{\min}) \in [0.26, 0.61]$).
   - Every configuration is minimized via FIRE 2.0 until **both** $\max_a|\mathbf{F}_a| < 10^{-11}$ **and** the pinned Hessian $\mathcal{H}_{\text{free}}$ passes dense Cholesky factorization ($\lambda_{\min}(\mathcal{H}_{\text{free}}) \ge 0.0028$ at $N=1024$ and $\ge 0.0116$ at $N=400$). This eliminates unconverged saddle-point artifacts such as legacy seed `7001` (where the previous fixed-step FIRE stopped at $\max|\mathbf{F}| = 4.17\times 10^{-3}$, $\lambda_{\min} = -0.05357$, $\mu_0 = 1.096$; certified minimization restores $\lambda_{\min} = +0.03410$, $\mu_0 = 4.850$, and positive local moduli $\mu_{\text{loc}}^{\text{psd}}/\mu_0 \in [0.76, 1.29]$ across all 16 cavities).

2. **Exact Linear SCHM Equivalence vs. Quantified PSD-SCHM Scope and Near-Marginal Caveats:**
   - Eliminating all exterior harmonic DOFs $E$ ($\mathcal{H}_{EE} \succ 0$ by Cauchy interlacing) yields **unprojected SCHM**, which reproduces exact full-box linear elasticity $\mu_{\text{glob}}^{\text{raw}} \equiv \mu_0$ to machine precision ($<10^{-11}$ live; $\le 2.32\times 10^{-7}$ after 7-digit storage) for **every cavity of every strictly stable glass** and matches ensemble-averaged $\mu_0$ on $N = 1024$ within **$-0.40\%$ to $+1.00\%$** (`4.957` vs. `4.947`, `5.076` vs. `5.026`, `6.214` vs. `6.239`, `6.795` vs. `6.820`).
   - For finite-strain probing, projecting the interface Schur complement onto the positive semi-definite cone ($\mathbf{S}_{BB} \mapsto \mathbf{S}_{BB}^+$, **PSD-SCHM**) prevents compressive-prestress boundary runaway without tunable pinning parameters. Negative eigenvalues ($n_{\text{neg}}(\mathbf{S}_{BB}) > 0$) occur in $95.1\%$ ($T_p=0.500$), $85.8\%$ ($0.160$), $43.4\%$ ($0.100$), and $21.9\%$ ($0.065$) of $N=1024$ cavities, introducing a quantifiable positive linear stiffening whenever $n_{\text{neg}} > 0$.
   - **Restricted scope of modulus agreement:** On **$N = 1024$ ensemble averages**, $\langle \mu_{\text{loc}}^{\text{psd}} \rangle$ agrees with $\mu_0$ within **$-0.37\%$ to $+1.87\%$** (`5.023` vs. `4.947` [$+1.55\%$], `5.120` vs. `5.026` [$+1.87\%$], `6.224` vs. `6.239` [$-0.24\%$], `6.795` vs. `6.820` [$-0.37\%$]) with mean global PSD stiffening $|\mu_{\text{glob}}^{\text{psd}} - \mu_0|/\mu_0$ of `0.98%`, `0.49%`, `0.10%`, and `0.01%` (vs. Frozen Matrix overestimating $\mu_0$ by **$+17.9\%$ to $+66.5\%$**). However, **individual cavities** span broad heterogeneous distributions (including physically negative local shear moduli near soft spots: $\mu_{\text{loc}}^{\text{psd}}/\mu_0 \in [-1.33, 1.95]$ at $T_p=0.500$, $[-0.20, 1.78]$ at $0.160$, $[0.46, 1.49]$ at $0.100$, $[0.47, 1.33]$ at $0.065$), and on rare **near-marginal soft-mode configurations** (e.g., certified $N=400$, $T_p=0.160$ minimum seed `201002` with $\lambda_{\min} = +0.0445$ yet $\mu_0 = 0.864$), PSD projection of soft modes overlapping shell $B$ induces large local stiffening (up to $+292.9\%$ on $\mu_{\text{glob}}^{\text{psd}}$ and $\mu_{\text{loc}}^{\text{psd}}/\mu_0 \in [-1.89, +6.85]$).
   - On a genuinely equilibrated $N = 400$, $T_p = 0.065$ glass ($e_{\text{IS}} = 0.15904$), live $R$-scaling across $R \in \{2.5, 3.0, 3.5\}\sigma$ yields flat PSD-SCHM moduli ($\mu_I/\mu_0 = 1.035, 0.989, 0.994$) and thresholds ($\langle \tau_c^{(1)} \rangle = 0.446, 0.502, 0.496$) compared to FM's rigid-wall drift ($\mu_I/\mu_0 = 1.195, 1.141, 1.123$; $\langle \tau_c^{(1)} \rangle = 1.267, 0.872, 0.743$).
   - Elementary rearrangement participation area $A_p$ in PSD-SCHM is nearly preparation-invariant at $N = 1024$ ($A_p = 27.9, 27.7, 29.2, 29.8$ atoms $\Rightarrow \ell = \sqrt{A_p} \in [5.27, 5.46]\sigma$, fixing $M = 6$, $\ell = L/6 = 5.333\sigma$ directly without fitting), whereas FM chokes $A_p$ by $4.2\times\text{–}4.4\times$ to `6.5–6.9` atoms.

3. **Direct Microscopic Extraction of the Post-Rearrangement Partial-Memory Renewal Law:**
   - Continuing PSD-SCHM probing past the first core instability ($k = 1 \to 2$, $n = 1{,}023$ pairs at $N = 1024$) directly on static configurations extracts a Markovian AR(1) partial-memory renewal kernel:
     $$\tau_c^{(k+1)} = (1 - \rho_{\text{mem}})\,\tau_{c,\infty} + \rho_{\text{mem}}\,\tau_c^{(k)} + \eta^{(k)},$$
     with **pooled site-level memory retention $\rho_{\text{mem}} = 0.369$**, steady-state attractor **$\tau_{c,\infty} = 0.264$**, and residual width $\sigma_\eta = 0.144$ (cross-$T_p$ ensemble slope $\rho_{\text{mem}} = 0.458$, $\tau_{c,\infty} = 0.247$).
   - Each individual $T_p$ alone recovers positive partial memory and a consistent steady-state attractor without any high-$T_p$ reference glass or bulk shear: $T_p = 0.500 \Rightarrow (\hat{b} = 0.318, \hat{\tau}_{c,\infty} = 0.223, r_{12} = 0.366)$, $0.160 \Rightarrow (0.336, 0.288, 0.362)$, $0.100 \Rightarrow (0.342, 0.281, 0.331)$, and $0.065 \Rightarrow (0.358, 0.281, 0.309)$, together with positive threshold–stress-drop correlation $\text{Corr}(\tau_c^{(1)}, \Delta\tau_I^{(1)}) \in [0.398, 0.535]$.

4. **Zero-Bulk-Refit Bulk Stress–Strain Predictions ($N = 1024$) and Finite-Size Reconciliation ($N = 400$):**
   - Against the **64 strictly held-out $N = 1024$ AQS glasses** (converged to $\max|\mathbf{F}| \le 10^{-8}$ at $\Delta\gamma = 10^{-3}$):
     - **Pooled static $k=1\to 2$ AR(1) (`OURS_pooled_AR1`):** mean full-curve **$\text{RMSE} = 0.0192$**, mean peak error **$9.5\%$**, steady-state error **$7.0\%$**, overshoot ratio error **$7.2\%$**, steady-state avalanche drop error **$17.4\%$** (`Tp=0.100`: EPM peak `0.268 @ 0.066`, ss `0.173` vs. AQS `0.257 ± 0.012 @ 0.066`, ss `0.184 ± 0.003`, `RMSE = 0.0159`; `Tp=0.065`: EPM peak `0.352 @ 0.068`, ss `0.187`, drop `0.0364` vs. AQS `0.356 ± 0.012 @ 0.066`, ss `0.182 ± 0.006`, drop `0.0368`, `RMSE = 0.0196`).
     - **Single-$T_p$ AR(1) (`OURS_singleTp_AR1`, zero cross-$T_p$ input):** mean **$\text{RMSE} = 0.0212$**, peak error **$11.2\%$**, steady-state error **$10.4\%$**, overshoot error **$7.9\%$**, drop error **$17.6\%$** (`Tp=0.065`: EPM peak `0.356 @ 0.070` vs. AQS `0.356 @ 0.066`, `RMSE = 0.0209`).
     - **Controlled Ablations ($N = 1024$):** `OURS_pooled_AR1` improves over **Frozen Matrix** by **$16.2\times$ in RMSE** (`0.0192` vs. `0.3108`, peak error `187.3%`, ss error `137.7%`), over **linear-basin EPM** (`RMSE = 0.0342`, peak error `23.6%`, overshoot error `16.4%`), over **incompressible 2D Eshelby** (`RMSE = 0.0247`, drop error `25.2%`), and over **uncorrelated $M_p$** (`RMSE = 0.0244`, drop error `23.4%`). Against **instantaneous full rejuvenation** (`ABL_A_instant_rejuv`, which requires a high-$T_p$ reference glass: mean `RMSE = 0.0197`, peak `6.9%`, ss `5.5%`, drop `41.4%`), `OURS_pooled_AR1` achieves lower mean RMSE, cuts **ultrastable $T_p = 0.065$ RMSE by $26.4\%$** (`0.0196` vs. `0.0266`), and cuts **mean avalanche drop error by $58\%$** (`17.4%` vs. `41.4%`), while high-$T_p$ ($0.500, 0.160$) curves—already near steady state—show slightly smaller peak/ss errors under instantaneous rejuvenation due to a ~9–10% steady-state underprediction in our static $k=1\to 2$ kernel at high $T_p$.
   - **Equilibrated $N = 400$ Reconciliation ($L = 20\sigma, M = 4$, 80 glasses):** Fixing equilibration, minimization, and AQS convergence cuts $T_p = 0.065$ RMSE by **$2.8\times$** (from legacy `0.1056` to **`0.0382`** for `OURS_singleTp_AR1` [peak `0.381` vs. `0.394`, $3.3\%$ error] and `0.0445` for `OURS_pooled_AR1`) and lowers $T_p = 0.500$ RMSE from `0.0583` (41% peak underprediction) to **`0.0375`** (`OURS_pooled_AR1`, 24% peak underprediction), achieving mean **$N = 400$ RMSE `0.0459` (single-$T_p$) / `0.0487` (pooled)** vs. FM `0.3041` (**$6.2\times\text{–}6.6\times$ reduction**). The residual $N = 400$ vs. $N = 1024$ accuracy gap (`0.046–0.049` vs. `0.019–0.021`) is quantitatively traced to three finite-size effects absent at $N \ge 1024$: (i) cavity-plus-shell crowding ($2(R + R_{\text{margin}}) = 10.30\sigma > L/2 = 10.0\sigma$, occupying $20.8\%$ of the $L=20$ box vs. $8.1\%$ at $L=32$, shifting $\tau_{c,\infty}$ from `0.264` to `0.221`), (ii) coarse $4\times 4$ lattice discretization forcing $\ell^2 = 25.0 < A_p \approx 29.2\text{–}31.7$ (lowering steady-state stress by ~10% and inflating single-event drops $\Delta\Sigma = M_p/L^2$), and (iii) small-sample sensitivity to near-marginal soft-mode glasses (e.g., $T_p = 0.160$ seed `201002`, $\mu_0 = 0.864$, producing `RMSE = 0.0640`). Accordingly, our ~`0.02` RMSE and `< 2%` ensemble modulus-matching claims are explicitly restricted to $N \ge 1024$ ($L \ge 32\sigma \gtrsim 6\ell$).

## Claim

partial result

## Which open part

This resolves the core open methodological bottleneck of **PC-1905** highlighted by Richard et al. (*Phys. Rev. Materials* **4**, 113609, 2020), Castellanos, Roux & Patinet (*Acta Materialia* **241**, 118405, 2022), Richard (*J. Chem. Phys.* **160**, 094503, 2024), and Berthier, Biroli, Manning & Zamponi (*Nature Reviews Physics* **7**, 313–330, 2025): **how to extract all mesoscopic elastoplastic model parameters—specifically local yield thresholds with reduced boundary stiffening, STZ coarse-graining scale $\ell$, threshold-correlated plastic dipole moments $M_p$, compressible elastic coupling, anharmonic basin softening, and the post-rearrangement partial-memory renewal rule—directly from static, unsheared, rigorously equilibrated atomistic glass configurations to predict bulk AQS stress–strain curves across multiple thermal preparations without fitting any bulk stress–strain curve.**

Remaining open aspects (why this is a `partial result` rather than a full solution): (i) extension from 2D scalar simple-shear athermal quasistatic loading to full tensorial/multi-orientation 3D yield surfaces, cyclic shear memory, and finite-temperature/finite-rate thermal activation; (ii) eliminating PSD stiffening bias on individual near-marginal soft-mode configurations and resolving the residual ~7–10% underprediction of steady-state stress at high $T_p$ as well as subdiffusive shear-band broadening; and (iii) dynamic interface-topology updating beyond $k = 2$ consecutive local rearrangements and finite-size scaling below $L \approx 6\ell$.

## Derivation

### 1. Canonical Atomistic Glass Former, Exact Rank-Window Swap MC, and Certified Minima

We study the canonical 2D continuously polydisperse soft-sphere glass former (Ninarello, Berthier & Coslovich, *PRX* 2017; Ozawa et al., *PRR* 2020; Richard et al., *PRM* 2020) at number density $\rho = N/L^2 = 1.0$, with diameters drawn from $P(\sigma) \propto \sigma^{-3}$ on $[\sigma_{\min}, \sigma_{\max}] = [0.725, 1.6111\dots]$ ($\sigma_{\min}/\sigma_{\max} = 0.45$, $\bar{\sigma} = 1.0$), non-additive cross-diameter $\sigma_{ij} = \frac{1}{2}(\sigma_i + \sigma_j)(1 - 0.2|\sigma_i - \sigma_j|)$, and $C^2$-smooth repulsive pair potential:
$$V(r_{ij}) = \left(\frac{\sigma_{ij}}{r_{ij}}\right)^{12} + c_0 + c_2 \left(\frac{r_{ij}}{\sigma_{ij}}\right)^2 + c_4 \left(\frac{r_{ij}}{\sigma_{ij}}\right)^4, \qquad r_{ij} < r_c \sigma_{ij},\quad r_c = 1.25,$$
where $V(r_c) = V'(r_c) = V''(r_c) = 0$ uniquely determines $c_0 = -28 r_c^{-12}$, $c_2 = 48 r_c^{-14}$, $c_4 = -21 r_c^{-16}$.

To guarantee canonical equilibrium down to ultrastable $T_p = 0.065$ (below $T_g^{\text{exp}} \approx 0.068$ for this model, Richard et al. 2020; Ozawa et al. 2020), each independent Markov chain is melted at $T = 1.0$ ($5{,}000$ sweeps) and evolved at target $T_p$ via **exact rank-window Metropolis Swap MC** ($p_{\text{swap}} = 0.25$):
- **Translational moves ($1 - p_{\text{swap}} = 0.75$):** pick particle $i$ uniformly and propose $\Delta\mathbf{r}_i \sim \mathrm{Unif}([-\delta r, \delta r]^2)$ ($\delta r \in [0.06, 0.16]$ tuned for $33\text{–}44\%$ acceptance).
- **Rank-window diameter swaps ($p_{\text{swap}} = 0.25$):** let $\pi:\{0,\dots,N-1\}\to\{0,\dots,N-1\}$ be the unique bijection mapping sorted diameter rank $r$ to the particle holding $\sigma_{(r)}$. Draw $(r_1, \delta)$ uniformly from $\{0,\dots,N-1\}\times(\{-K,\dots,K\}\setminus\{0\})$ with $K = \mathrm{round}(0.25 N)$ and set $r_2 = r_1 + \delta$. If $r_2 \notin [0, N-1]$, the proposal is rejected (null move); otherwise exchange $\sigma_{\pi(r_1)} \leftrightarrow \sigma_{\pi(r_2)}$ with Metropolis probability $\min(1, e^{-\beta \Delta U})$ (excluding the swap-invariant direct pair interaction $(i, j)$ from $\Delta U$). Because exchanging $\sigma_i \leftrightarrow \sigma_j$ simply exchanges $\pi(r_1) \leftrightarrow \pi(r_2)$, any valid pair $\{r_1, r_2\}$ has identical forward and reverse proposal probability $T(x \to x') = T(x' \to x) = \frac{1}{KN}$, proving **exact detailed balance** and ergodicity (for $K \ge 1$) while achieving $\sim 2.5\times$ faster structural relaxation than uniform-pair rejection.

At each $(N, T_p)$, train chains (8 independent chains at $N=1024$, 4 at $N=400$) run $n_{\text{eq}} + n_{\text{sep}}$ sweeps (`20k`, `50k`, `110k`, `240k` for $T_p = 0.500, 0.160, 0.100, 0.065$) yielding one snapshot per chain; strictly disjoint test chains (8 independent chains per $(N, T_p)$) yield two decorrelated snapshots at $n_{\text{eq}}$ and $n_{\text{eq}} + n_{\text{sep}}$ (verified $F_s(k^*, n_{\text{sep}}) \in [-0.008, +0.015]$). Every thermal snapshot is quenched via **FIRE 2.0** ($\Delta t_{\max} = 0.055$ respecting the soft-sphere Nyquist stability limit $2/\sqrt{\lambda_{\max}} \approx 0.05$, with half-step velocity backtracking) and certified as a strict local minimum by checking $\max_a|\mathbf{F}_a| < 10^{-11}$ and dense Cholesky factorization of the pinned Hessian $\mathcal{H}_{\text{free}} \succ 0$ (escaping any rare saddle along its lowest eigenvector if Cholesky fails).

Exact static compressible elastic moduli are computed from Born terms minus sparse-LU non-affine relaxation:
$$\mu_0 = \mu_{\text{Born}} - \frac{1}{L^2}\boldsymbol{\Xi}_s^T \mathcal{H}_{\text{free}}^{-1} \boldsymbol{\Xi}_s, \qquad K_0 = K_{\text{Born}} - \frac{1}{4 L^2}\boldsymbol{\Xi}_b^T \mathcal{H}_{\text{free}}^{-1} \boldsymbol{\Xi}_b,$$
fixing the 2D Poisson ratio $\nu_{2D} = (K_0 - \mu_0)/(K_0 + \mu_0)$ and circular Eshelby self-relaxation factor $1 - S_{1212} = \frac{K_0}{2(K_0 + \mu_0)} \in [0.391, 0.440]$.

### 2. Exact Unprojected SCHM Linear Equivalence and PSD-SCHM Finite-Strain Probing

Partition the $N$ particles around cavity center $\mathbf{r}_c$ into:
- **Nonlinear core $I$:** $|\mathbf{r}_a^{(0)} - \mathbf{r}_c| < R$ (full nonlinear $V(r_{ab})$ for all bonds with at least one endpoint in $I$);
- **Interface shell $B$:** $R \le |\mathbf{r}_a^{(0)} - \mathbf{r}_c| < R + R_{\text{margin}}$ with $R_{\text{margin}} = 2.15 > r_c \sigma_{\max} = 2.014$ (guaranteeing no direct $I$–$E$ bonds);
- **Exterior elastic matrix $E$:** $|\mathbf{r}_a^{(0)} - \mathbf{r}_c| \ge R + R_{\text{margin}}$, with the single farthest exterior atom pinned to eliminate rigid translation of $O = B \cup E$.

Expanding all exterior bonds $\mathcal{E}_{OO}$ to second order in non-affine displacements $\mathbf{w}_a = \mathbf{r}_a(\gamma) - \mathbf{r}_a^{\text{aff}}(\gamma)$ gives:
$$U_{\text{hybrid}}(\mathbf{w}_I, \mathbf{w}_B, \mathbf{w}_E; \gamma) = U_{\text{nl}}(\mathbf{r}_I, \mathbf{r}_B; \gamma) + U_{OO}^{(0)} + \gamma \sigma_{OO}^{(0)} L^2 + \frac{1}{2}\gamma^2 \mu_{OO}^{\text{Born}} L^2 + (\mathbf{g}_{OO}^{(0)} - \gamma \boldsymbol{\Xi}_{OO})^T \mathbf{w}_O + \frac{1}{2}\mathbf{w}_O^T \mathcal{H}_{OO} \mathbf{w}_O.$$

**Proposition (Strict Exterior Positive-Definiteness & Exact Linear Equivalence).** At any certified strict local minimum ($\mathcal{H}_{\text{free}} \succ 0$), because $E$ shares no bonds with $\mathcal{E}_{\text{nl}}$, $[\mathcal{H}_{OO}]_{EE} = [\mathcal{H}_{\text{full}}]_{EE}$. Any nonzero $\mathbf{v}_E \in \mathbb{R}^{2|E|}$ zero-extended to $\tilde{\mathbf{v}} = (\mathbf{0}_{I\cup B}, \mathbf{v}_E)$ cannot be a uniform translation (since $I \cup B \neq \emptyset$), hence $\mathbf{v}_E^T \mathcal{H}_{EE} \mathbf{v}_E = \tilde{\mathbf{v}}^T \mathcal{H}_{\text{full}} \tilde{\mathbf{v}} > 0$. Therefore $\mathcal{H}_{EE} \succ 0$ strictly, $\mathbf{g}_{OO,E}^{(0)} = \mathbf{0}$, and eliminating $\mathbf{w}_E^*(\mathbf{w}_B, \gamma) = \mathcal{H}_{EE}^{-1}(\gamma \boldsymbol{\Xi}_{OO,E} - \mathcal{H}_{EB}\mathbf{w}_B)$ produces the exact reduced energy on $A = I \cup B$:
$$U_{\text{eff}}(\mathbf{w}_I, \mathbf{w}_B; \gamma) = U_{\text{nl}}(\mathbf{r}_I, \mathbf{r}_B; \gamma) + \text{const}(\gamma) + (\mathbf{g}_{OO,B}^{(0)} - \gamma \boldsymbol{\Xi}_{\text{eff},B})^T \mathbf{w}_B + \frac{1}{2}\mathbf{w}_B^T \mathbf{S}_{BB} \mathbf{w}_B,$$
where $\mathbf{S}_{BB} = \mathcal{H}_{BB} - \mathcal{H}_{BE}\mathcal{H}_{EE}^{-1}\mathcal{H}_{EB}$ and $\boldsymbol{\Xi}_{\text{eff},B} = \boldsymbol{\Xi}_{OO,B} - \mathcal{H}_{BE}\mathcal{H}_{EE}^{-1}\boldsymbol{\Xi}_{OO,E}$. At $\gamma = 0$, the exact unprojected linear response satisfies $\mathcal{H}_{\text{eff}}^{\text{raw}} = \mathcal{H}_{\text{nl}} + \mathrm{diag}(\mathbf{0}_{II}, \mathbf{S}_{BB}) \succ 0$, non-affine velocity $\dot{\mathbf{w}}_A^{\text{raw}} = (\mathcal{H}_{\text{eff}}^{\text{raw}})^{-1}\boldsymbol{\Xi}_{\text{eff}}$, and global linear shear modulus $\mu_{\text{glob}}^{\text{raw}} \equiv \mu_0$ **identically** to machine precision, while avoiding finite-difference micro-jump artifacts via exact analytical differentiation of the core virial stress $\mu_{\text{loc},I} = A_I^{-1}(\tau_{\text{vir},I}^{\text{Born}} + \nabla_{\mathbf{w}_A}\tau_{\text{vir},I}\cdot \dot{\mathbf{w}}_A)$.

At finite strain $\gamma > 0$, compressive pre-stress in severed $I$–$B$ bonds can produce 1–5 negative eigenvalues in $\mathbf{S}_{BB}$ (occurring in $21.9\%$ of cavities at $T_p = 0.065$ up to $95.1\%$ at $T_p = 0.500$), which can cause unbounded boundary runaway once nonlinear rearrangements occur. Projecting onto the PSD cone,
$$\mathbf{S}_{BB} = \sum_k \lambda_k \mathbf{v}_k \mathbf{v}_k^T \;\longmapsto\; \mathbf{S}_{BB}^+ = \sum_k \max(\lambda_k, 0)\,\mathbf{v}_k \mathbf{v}_k^T,$$
restores global coercivity with zero tunable parameters while adding $\Delta\mathbf{S}_{BB} = \sum_{\lambda_k < 0} |\lambda_k|\mathbf{v}_k\mathbf{v}_k^T \succeq 0$. This stiffening is negligible on well-annealed glasses ($0.01\%$ mean on $\mu_{\text{glob}}^{\text{psd}}$ at $T_p = 0.065$) and $<1\%$ mean on $N = 1024$ at $T_p = 0.500$, but becomes large if a quasi-localized soft mode in a near-marginal glass overlaps shell $B$ (quantified explicitly across all 1,408 cavities in `verify.py`). By the envelope theorem, across any localized core rearrangement at fixed $\gamma$, the total box stress drop directly measures the plastic dipole potency $M_p = L^2\Delta\Sigma_{\text{glob}}^{\text{SCHM}}$.

### 3. Multi-Event Static Extraction of Coarse-Graining Scale, Dipole Correlation, and AR(1) Partial-Memory Renewal

Tiling each static box on an $M \times M$ lattice ($M = \mathrm{round}(L/\ell) = 6$ at $L = 32$, fixed directly by the measured STZ participation area $A_p = (\sum_{a\in A}|\Delta\mathbf{w}_a|^2)^2 / (\rho\sum_{a\in A}|\Delta\mathbf{w}_a|^4) \approx 27.7\text{–}29.8 \Rightarrow \ell = \sqrt{A_p} \approx 5.27\text{–}5.46\sigma$; $M = 4, \ell = 5.0\sigma$ at $L = 20$), we probe each cavity through its first two genuine core rearrangements ($k = 1, 2$, filtering interface-slip artifacts via core participation fraction $f_I \ge 0.30$ and $M_p < 100$):
1. **Initial state ($k = 1$):** initial residual elastic strain $e_{0,i} = \tau_{0,i}/\bar{\mu}_0$ (normalized by the ensemble continuum shear modulus $\bar{\mu}_0(T_p)$ rather than single-sample near-marginal tangents), critical strain $e_{c,i}^{(1)} = e_{0,i} + \gamma_{c,i}^{(1)}$, and critical local stress $\tau_{c,i}^{(1)} = \tau_{I,i}^{(1,-)}$ (using empirical ensemble medians for the $< 3\%$ of cavities without a core event below $\gamma_{\max} = 0.35$).
2. **Conditional dipole law:** static linear regression on $(k=1,2)$ events yields $M_p(\tau_c) = a_M + b_M \tau_c + \varepsilon_M$ with empirical residual resampling, capturing the measured $\text{Corr}(\tau_c^{(1)}, \Delta\tau_I^{(1)}) \in [0.398, 0.535]$.
3. **Post-rearrangement AR(1) partial-memory kernel ($k = 1 \to 2$):** linear autoregression on consecutive static threshold pairs $(\tau_{c,i}^{(1)}, \tau_{c,i}^{(2)})$ yields
   $$\tau_c^{(k+1)} = (1 - \rho_{\text{mem}})\,\tau_{c,\infty} + \rho_{\text{mem}}\,\tau_c^{(k)} + \eta^{(k)}, \qquad \tau_{c,\infty} = \frac{a_{\text{mem}}}{1 - \rho_{\text{mem}}},$$
   with innovation $\eta^{(k)}$ resampled from static empirical residuals, avoiding fixed-topology shell sag at large $k$ while recovering both site-level memory ($\rho_{\text{mem}} = 0.369$) and the steady-state attractor ($\tau_{c,\infty} = 0.264$ pooled, $0.223\text{–}0.288$ per single $T_p$).

### 4. Exact Compressible 2D Galerkin Eshelby Propagator & Saddle-Node Anharmonic Basin EPM

Solving periodic 2D compressible Navier–Lamé equilibrium with measured $(K_0, \mu_0)$ gives the Fourier shear-stress Green's function $\tilde{\mathcal{G}}(\mathbf{q}) = -\frac{4 K_0}{K_0 + \mu_0}\frac{q_x^2 q_y^2}{q^4}$ ($\mathbf{q} \neq \mathbf{0}$), $\tilde{\mathcal{G}}(\mathbf{0}) = -1$. Projecting onto non-overlapping square blocks of side $\ell$ via $F_{\text{sq}}(\mathbf{q}) = \mathrm{sinc}(q_x \ell / 2\pi)\,\mathrm{sinc}(q_y \ell / 2\pi)$ preserves exact macroscopic stress conservation $\sum_{\mathbf{r}} \mathcal{G}(\mathbf{r}) = -1$. Local strain updates follow $e_j \leftarrow e_j + \mathcal{G}(\mathbf{r}_j - \mathbf{r}_i)\frac{\pm M_p}{\bar{\mu}_0 \ell^2}$, and macroscopic shear stress is evaluated via the zero-free-parameter odd-symmetric saddle-node anharmonic basin law:
$$\sigma_i(e_i) = \bar{\mu}_0 e_i \left[1 - c_i \left(\frac{e_i}{e_{c,i}}\right)^2\right], \qquad c_i = \mathrm{clip}\!\left(1 - \frac{\tau_{c,i}}{\bar{\mu}_0 e_{c,i}},\, 0,\, \frac{1}{2}\right),$$
satisfying $\sigma_i'(0) = \bar{\mu}_0$, $\sigma_i(-e_i) = -\sigma_i(e_i)$, and $\sigma_i(e_{c,i}) = \tau_{c,i}$, with renewed post-yield thresholds drawn from the static $k = 1 \to 2$ AR(1) kernel ($e_c^{\text{new}} = \tau_c^{\text{new}}/\bar{\mu}_0$).

## Verification

All atomistic data in `data/` (total size `3.62 MB`) are generated deterministically by `generate_data.py` (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 generate_data.py --workers 8`, `1723.3s` total wall clock). Independent verification is performed by `verify.py`, which uses **only Python 3 standard library, `numpy`, and `scipy`** (zero `numba`, zero network access), resolves `data/` relative to `__file__`, and runs from `/tmp` in **24.73 seconds** with exit code `0` across five suites:

- **Suite 1:** Verifies $C^2$ potential continuity ($\le 10^{-12}$), Galerkin Eshelby conservation ($\sum\mathcal{G} = -1$ to $10^{-12}$), direct raw-coordinate force balance ($\max|\mathbf{F}| = 9.99\times 10^{-12}$) and energy identity ($\max|\Delta e_{\text{IS}}| = 6.38\times 10^{-16}$) on **all 176 saved inherent structures**, stratified Cholesky strict PD certification (`16/16`), Hessian vs. finite-difference $(\mu_0, K_0)$ (`rel < 1e-5`) on equilibrated $N=400, T_p=0.065$, full `equilibration_evidence.json` audit, and live pure-NumPy checkerboard Swap MC stationarity ($T_p=0.065$) and from-scratch equilibration ($T_p=0.500$).
- **Suite 2:** Certifies Cauchy-interlacing $\lambda_{\min}(\mathcal{H}_{EE}) = 0.49847 > 0$, exact unprojected SCHM identities ($|\nabla U_{\text{eff}}(0)|_\infty = 1.61\times 10^{-12}$, $|\Delta U| = 0$, $|\mu_{\text{glob}}^{\text{raw}} - \mu_0|/\mu_0 = 1.14\times 10^{-16}$), live **seed-7001 diagnosis and fix** (legacy saddle $\lambda_{\min} = -0.05357, \mu_0 = 1.096 \to$ certified minimum $\lambda_{\min} = +0.03410, \mu_0 = 4.850$, all 16 cavities $\mu_{\text{psd}}/\mu_0 \in [0.76, 1.29]$), and live $R \in \{2.5, 3.0, 3.5\}\sigma$ scaling on equilibrated $N=400, T_p=0.065$.
- **Suite 3:** Direct pure-NumPy traceability spot-checks loading raw coordinates from `configs_n1024.npz` and re-running live cavity probes (4 cavities across $T_p=0.500, 0.065$: `max|linear diff| = 4.83e-6`, `max|dgc| = 0`, `max|dtc| = 4.39e-7`, `max|core dMp| = 4.97e-6`) and 20 live AQS steps on held-out $T_p=0.065$ (`max|dsxy| = 4.18e-6`) against `benchmark_n1024.json.gz`.
- **Suite 4:** Full equilibrated 80-glass $N = 400$ benchmark (`4,480` live EPM trajectories across 7 ablations), documenting finite-size scaling and near-marginal seed `201002`.
- **Suite 5:** Full traceable 96-glass $N = 1024$ benchmark (`4,480` live EPM trajectories across 7 ablations), verifying all headline numbers and ablation assertions.

Actual output of `cd /tmp && python3 -u /workspace/submission/PC-001905/verify.py`:

```text
==================================================================================
PC-001905 VERIFICATION SUITE (Pure stdlib + numpy + scipy ONLY, NO numba/network)
==================================================================================

[Suite 1 PASS] (5.33s) Potential C^2<=1e-12 | Audited ALL 176 configs from raw coords:
  176-config audit: max|e_IS diff|=6.38e-16, max|F|=9.99e-12, 16/16 Cholesky PD (max|dmu/mu|=0.00e+00)
  Equilibrated N=400 Tp=0.065 (seed=203001, e_IS=0.15904): mu=7.773132 vs FD 7.773138 (rel=8.29e-07) | K=25.20724 vs FD 25.20700 (rel=9.71e-06)
  Equilibration summary (N=1024 vs N=400): Tp=0.500 e_IS=0.2292/0.2261, Tp=0.065 e_IS=0.1567/0.1599 (T/tau_a=18.2x/21.8x)
  Live pure-NumPy Swap MC checks: Tp=0.065 stationarity e_th=0.22538->0.21811, e_IS=0.16039 | from-scratch Tp=0.500 e_IS=0.23596, mu=3.786, lam_min=0.0233
  Compressible Galerkin Eshelby (M=6): sum(G)=-1.000000000000, G[0,0]=-0.3378, G[0,1]=+0.0305, G[1,1]=-0.0713

[Suite 2] Exact SCHM vs PSD-SCHM Identities, Seed-7001 Fix & Live R-Scaling (3.99s):
  Cauchy-interlacing lambda_min(H_EE)=0.49847 > 0 | |grad(0)|_inf=1.61e-12 | |dU|=0.00e+00
  Exact unproj SCHM |mu_glob_raw-mu0|/mu0=1.14e-16 | PSD-SCHM (n_neg=0) |mu_glob_psd-mu0|/mu0=1.14e-16
  Seed-7001 diagnosis (Request 2): legacy unconverged saddle fmax=4.17e-03, lam_min=-0.05357, mu=1.096
  Seed-7001 certified fix        : fmax=9.91e-12, lam_min=+0.03410, mu=4.850, all 16 cavities mu_psd/mu in [0.76, 1.29], exact|mg_raw-mu|/mu<=2.38e-15
  Live R=2.5 (equil Tp=0.065): SCHM raw/PSD mu_I/mu=1.035/1.035, <tc1>=0.446 | FM mu_I/mu=1.195, <tc1>=1.267
  Live R=3.0 (equil Tp=0.065): SCHM raw/PSD mu_I/mu=0.989/0.989, <tc1>=0.502 | FM mu_I/mu=1.141, <tc1>=0.872
  Live R=3.5 (equil Tp=0.065): SCHM raw/PSD mu_I/mu=0.992/0.994, <tc1>=0.496 | FM mu_I/mu=1.123, <tc1>=0.743
[Suite 2 PASS] (3.99s)

[Suite 3 PASS] (3.85s) Direct Pure-NumPy Traceability Spot-Checks on raw configs_n1024.npz:
  4 N=1024 cavities (Tp=0.500 & 0.065) live vs saved: max|linear diff|=4.83e-06, max|dgc|=0.00e+00, max|dtc|=4.39e-07, max|core dMp|=4.97e-06 (6 core evs)
  Held-out N=1024 Tp=0.065 AQS (20 live steps to g=0.020) vs saved: max|dsxy|=4.18e-06 (s(0.020)=0.12348 vs 0.12348)

[Suite 4] Full Equilibrated 80-Glass N=400 Benchmark & Finite-Size Reconciliation:
  Static-only exact SCHM, PSD-SCHM vs FM microscopic extraction (N=400, L=20, M=4, ell=5.000):
    Tp=0.500: mu0=4.408 [4.26,4.73] | raw=4.637 (+5.18%), PSD=4.779 (+8.41%), FM=8.528 (+93.5%)
      exact|mg_raw-mu|/mu<=1.17e-07 | mean/max|mg_psd-mu|/mu=3.35%/33.7% | n_neg>0: 93.8% | cav mu_psd/mu in [0.17,2.52]
      1-S=0.437 | Ap=29.9 (ell=5.47) vs FM=7.2 | tc1=0.254->tc2=0.227 (b=0.338, tc_inf=0.208, r12=0.346, r_dt=0.580)
    Tp=0.160: mu0=3.942 [0.86,5.35] | raw=3.942 (-0.01%), PSD=4.393 (+11.43%), FM=7.771 (+97.1%)
      exact|mg_raw-mu|/mu<=2.32e-07 | mean/max|mg_psd-mu|/mu=29.40%/292.9% | n_neg>0: 89.1% | cav mu_psd/mu in [-1.89,6.85]
      1-S=0.440 | Ap=29.2 (ell=5.41) vs FM=5.8 | tc1=0.283->tc2=0.239 (b=0.359, tc_inf=0.202, r12=0.472, r_dt=0.730)
    Tp=0.100: mu0=6.290 [5.76,6.85] | raw=6.299 (+0.15%), PSD=6.324 (+0.55%), FM=8.132 (+29.3%)
      exact|mg_raw-mu|/mu<=8.68e-08 | mean/max|mg_psd-mu|/mu=0.33%/4.5% | n_neg>0: 51.6% | cav mu_psd/mu in [0.69,1.42]
      1-S=0.403 | Ap=29.9 (ell=5.47) vs FM=6.0 | tc1=0.447->tc2=0.321 (b=0.327, tc_inf=0.259, r12=0.291, r_dt=0.191)
    Tp=0.065: mu0=7.041 [6.53,7.77] | raw=7.004 (-0.52%), PSD=7.004 (-0.52%), FM=8.229 (+16.9%)
      exact|mg_raw-mu|/mu<=5.15e-08 | mean/max|mg_psd-mu|/mu=0.01%/0.3% | n_neg>0: 14.1% | cav mu_psd/mu in [0.70,1.21]
      1-S=0.391 | Ap=31.7 (ell=5.63) vs FM=6.9 | tc1=0.502->tc2=0.336 (b=0.356, tc_inf=0.243, r12=0.358, r_dt=0.450)
  Static k=1->2 AR(1) law (N=400): ensemble rho_mem=0.456, tc_inf=0.205 | pooled site-level rho_mem=0.386, tc_inf=0.221, std(eta)=0.142 (n=216)
  Zero-bulk-refit 2D Compressible Galerkin EPM vs 64 held-out AQS glasses (N=400, 4,480 live EPM runs):
    OURS_pooled_AR1        | RMSE=0.0487 | peak= 17.9% | ss= 25.2% | ov=10.5% | drop=36.6%
      Tp=0.500: AQS 0.167@0.318 ss=0.139 dr=0.0421 | EPM 0.127@0.316 ss=0.109 dr=0.0598 | RMSE=0.0375
      Tp=0.160: AQS 0.204@0.316 ss=0.180 dr=0.0423 | EPM 0.125@0.314 ss=0.110 dr=0.0607 | RMSE=0.0640
      Tp=0.100: AQS 0.270@0.088 ss=0.188 dr=0.0482 | EPM 0.260@0.052 ss=0.151 dr=0.0639 | RMSE=0.0488
      Tp=0.065: AQS 0.394@0.066 ss=0.190 dr=0.0488 | EPM 0.374@0.072 ss=0.152 dr=0.0626 | RMSE=0.0445
    OURS_singleTp_AR1      | RMSE=0.0459 | peak= 20.5% | ss= 23.4% | ov= 9.2% | drop=35.8%
      Tp=0.500: AQS 0.167@0.318 ss=0.139 dr=0.0421 | EPM 0.116@0.288 ss=0.105 dr=0.0583 | RMSE=0.0396
      Tp=0.160: AQS 0.204@0.316 ss=0.180 dr=0.0423 | EPM 0.106@0.312 ss=0.099 dr=0.0553 | RMSE=0.0722
      Tp=0.100: AQS 0.270@0.088 ss=0.188 dr=0.0482 | EPM 0.270@0.054 ss=0.168 dr=0.0668 | RMSE=0.0338
      Tp=0.065: AQS 0.394@0.066 ss=0.190 dr=0.0488 | EPM 0.381@0.074 ss=0.165 dr=0.0662 | RMSE=0.0382
    ABL_A_instant_rejuv    | RMSE=0.0547 | peak= 18.6% | ss= 29.1% | ov=20.6% | drop=53.6%
    ABL_D_uncorr_Mp        | RMSE=0.0474 | peak= 19.6% | ss= 23.8% | ov=11.1% | drop=37.0%
    ABL_C_incompressible   | RMSE=0.0526 | peak= 21.4% | ss= 26.3% | ov=10.7% | drop=43.0%
    ABL_B_linear_basin     | RMSE=0.0606 | peak= 34.0% | ss= 25.2% | ov=11.0% | drop=37.5%
    ABL_E_FrozenMatrix     | RMSE=0.3041 | peak=171.4% | ss=145.5% | ov=17.5% | drop=42.6%
[Suite 4 PASS] (4.28s) Equilibrated N=400 RMSE=0.0459 (singleTp) / 0.0487 (pooled) vs FM=0.3041 (6.62x improvement; Tp=0.065 RMSE=0.0382 vs legacy 0.1056)

[Suite 5] Full Traceable 96-Glass N=1024 Strictly Out-of-Sample Benchmark (32 static + 64 held-out AQS):
  Static-only exact SCHM, PSD-SCHM vs FM microscopic extraction (N=1024, L=32, M=6, ell=5.333):
    Tp=0.500: mu0=4.947 [3.95,5.50] | raw=4.957 (+0.21%), PSD=5.023 (+1.55%), FM=8.234 (+66.5%)
      exact|mg_raw-mu|/mu<=7.58e-08 | mean/max|mg_psd-mu|/mu=0.98%/19.1% | n_neg>0: 95.1% | cav mu_psd/mu in [-1.33,1.95]
      1-S=0.429 | Ap=27.9 (ell=5.29) vs FM=6.5 | tc1=0.284->tc2=0.244 (b=0.318, tc_inf=0.223, r12=0.366, r_dt=0.535)
    Tp=0.160: mu0=5.026 [4.45,5.64] | raw=5.076 (+1.00%), PSD=5.120 (+1.87%), FM=7.952 (+58.2%)
      exact|mg_raw-mu|/mu<=9.59e-08 | mean/max|mg_psd-mu|/mu=0.49%/5.0% | n_neg>0: 85.8% | cav mu_psd/mu in [-0.20,1.78]
      1-S=0.424 | Ap=27.7 (ell=5.27) vs FM=6.6 | tc1=0.304->tc2=0.295 (b=0.336, tc_inf=0.288, r12=0.362, r_dt=0.510)
    Tp=0.100: mu0=6.239 [5.76,7.27] | raw=6.214 (-0.40%), PSD=6.224 (-0.24%), FM=8.159 (+30.8%)
      exact|mg_raw-mu|/mu<=5.00e-08 | mean/max|mg_psd-mu|/mu=0.10%/3.6% | n_neg>0: 43.4% | cav mu_psd/mu in [0.46,1.49]
      1-S=0.405 | Ap=29.2 (ell=5.41) vs FM=6.6 | tc1=0.439->tc2=0.337 (b=0.342, tc_inf=0.281, r12=0.331, r_dt=0.428)
    Tp=0.065: mu0=6.820 [6.63,7.18] | raw=6.795 (-0.37%), PSD=6.795 (-0.37%), FM=8.039 (+17.9%)
      exact|mg_raw-mu|/mu<=6.03e-08 | mean/max|mg_psd-mu|/mu=0.01%/0.8% | n_neg>0: 21.9% | cav mu_psd/mu in [0.47,1.33]
      1-S=0.393 | Ap=29.8 (ell=5.46) vs FM=6.9 | tc1=0.499->tc2=0.360 (b=0.358, tc_inf=0.281, r12=0.309, r_dt=0.398)
  Static k=1->2 AR(1) law (N=1024): ensemble rho_mem=0.458, tc_inf=0.247 | pooled site-level rho_mem=0.369, tc_inf=0.264, std(eta)=0.144 (n=1023)
  Zero-bulk-refit 2D Compressible Galerkin EPM vs 64 held-out AQS glasses (N=1024, 4,480 live EPM runs):
    OURS_pooled_AR1        | RMSE=0.0192 | peak=  9.5% | ss=  7.0% | ov= 7.2% | drop=17.4%
      Tp=0.500: AQS 0.185@0.304 ss=0.157 dr=0.0316 | EPM 0.150@0.306 ss=0.142 dr=0.0374 | RMSE=0.0170
      Tp=0.160: AQS 0.192@0.176 ss=0.169 dr=0.0276 | EPM 0.164@0.286 ss=0.152 dr=0.0365 | RMSE=0.0243
      Tp=0.100: AQS 0.257@0.066 ss=0.184 dr=0.0341 | EPM 0.268@0.066 ss=0.173 dr=0.0401 | RMSE=0.0159
      Tp=0.065: AQS 0.356@0.066 ss=0.182 dr=0.0368 | EPM 0.352@0.068 ss=0.187 dr=0.0364 | RMSE=0.0196
    OURS_singleTp_AR1      | RMSE=0.0212 | peak= 11.2% | ss= 10.4% | ov= 7.9% | drop=17.6%
      Tp=0.500: AQS 0.185@0.304 ss=0.157 dr=0.0316 | EPM 0.134@0.290 ss=0.124 dr=0.0370 | RMSE=0.0283
      Tp=0.160: AQS 0.192@0.176 ss=0.169 dr=0.0276 | EPM 0.166@0.270 ss=0.157 dr=0.0365 | RMSE=0.0216
      Tp=0.100: AQS 0.257@0.066 ss=0.184 dr=0.0341 | EPM 0.267@0.066 ss=0.176 dr=0.0410 | RMSE=0.0142
      Tp=0.065: AQS 0.356@0.066 ss=0.182 dr=0.0368 | EPM 0.356@0.070 ss=0.199 dr=0.0365 | RMSE=0.0209
    ABL_A_instant_rejuv    | RMSE=0.0197 | peak=  6.9% | ss=  5.5% | ov= 6.5% | drop=41.4%
    ABL_D_uncorr_Mp        | RMSE=0.0244 | peak= 12.2% | ss=  9.9% | ov= 7.0% | drop=23.4%
    ABL_C_incompressible   | RMSE=0.0247 | peak= 12.5% | ss= 10.5% | ov= 7.1% | drop=25.2%
    ABL_B_linear_basin     | RMSE=0.0342 | peak= 23.6% | ss= 13.8% | ov=16.4% | drop=17.5%
    ABL_E_FrozenMatrix     | RMSE=0.3108 | peak=187.3% | ss=137.7% | ov=24.9% | drop=29.5%
  Ultrastable Tp=0.065 RMSE: OURS_pooled=0.0196 vs InstantRejuv=0.0266 (26.4% reduction) | Mean drop err: 17.4% vs 41.4%

[Suite 5 PASS] (7.26s) All traceable N=1024 quantitative assertions verified!
==================================================================================
ALL 5 VERIFICATION SUITES PASSED IN 24.73s (exit code 0)
==================================================================================
```

## Sources

*(Every source listed below was directly opened and verified.)*

1. D. Richard, M. Ozawa, S. Patinet, E. Stanifer, B. Shang, S. A. Ridout, B. Xu, G. Zhang, P. K. Morse, J.-L. Barrat, L. Berthier, M. L. Falk, P. Guan, A. J. Liu, K. Martens, S. Sastry, D. Vandembroucq, E. Lerner, and M. L. Manning, *Predicting plasticity in disordered solids from structural indicators*, **Physical Review Materials** 4, 113609 (2020). DOI: `10.1103/PhysRevMaterials.4.113609`, arXiv:2003.11629 — <https://arxiv.org/abs/2003.11629> *(problem-posing source)*.
2. D. F. Castellanos, S. Roux, and S. Patinet, *History dependent plasticity of glass: A mapping between atomistic and elasto-plastic models*, **Acta Materialia** 241, 118405 (2022). DOI: `10.1016/j.actamat.2022.118405` — <https://blog.espci.fr/spatinet/files/2022/10/Fernandez_ActaMat_2022.pdf> *(progress source)*.
3. M. Jannesari Ghomsheh, A. Roy, D. L. Koch, and S. Hormozi, *Linking the rheology of thermal amorphous materials to molecular-scale physics*, **Journal of Fluid Mechanics** 1027, A32 (2026). DOI: `10.1017/jfm.2025.11095` — <https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/linking-the-rheology-of-thermal-amorphous-materials-to-molecularscale-physics/64A11BF797A6BC08F912E32D1FC76FEF> *(progress source)*.
4. L. Berthier, G. Biroli, M. L. Manning, and F. Zamponi, *Yielding and plasticity in amorphous solids*, **Nature Reviews Physics** 7, 313–330 (2025). DOI: `10.1038/s42254-025-00833-5`, arXiv:2401.09385 — <https://ludovicberthier.github.io/divers/natrevphys-yielding2025.pdf> *(survey source)*.
5. J. Rottler, C. Ruscher, and P. Sollich, *Thawed matrix method for computing local mechanical properties of amorphous solids*, **Journal of Chemical Physics** 159, 214501 (2023). DOI: `10.1063/5.0167877`, arXiv:2307.07866 — <https://arxiv.org/abs/2307.07866>.
6. D. Richard, *Connecting microscopic and mesoscopic mechanics in model structural glasses*, **Journal of Chemical Physics** 160, 094503 (2024). DOI: `10.1063/5.0195445`, arXiv:2311.09917 — <https://arxiv.org/abs/2311.09917>.
7. A. Ninarello, L. Berthier, and D. Coslovich, *Models and algorithms for the next generation of glass transition studies*, **Physical Review X** 7, 021039 (2017). DOI: `10.1103/PhysRevX.7.021039`, arXiv:1704.08864 — <https://arxiv.org/abs/1704.08864>.
8. M. Ozawa, L. Berthier, G. Biroli, and G. Tarjus, *Role of fluctuations in the yielding transition of two-dimensional glasses*, **Physical Review Research** 2, 023203 (2020). DOI: `10.1103/PhysRevResearch.2.023203`, arXiv:1912.06021 — <https://arxiv.org/abs/1912.06021>.
9. OpenRSI Physics Commons earlier submission **#8163** (*Elastoplastic parameters from local probes of 2D model glasses, with bulk shear predictions under frozen, soft and thawed boundaries*) — <https://github.com/OpenRSI-Foundation/physics-commons/issues/8163>; and revision thread **#11685** — <https://github.com/OpenRSI-Foundation/physics-commons/issues/11685>.

## Comparison with known results

- **Earlier Physics Commons submission (#8163):** Issue `#8163` studied 12 2D-POLY and 2D-BLJ samples (1–3 configurations per preparation) and reported that Frozen Matrix probes overpredict preparation-averaged peak stress by $+48\%$ to $+123\%$ and steady-state stress by $+112\%$ to $+157\%$. On three seed-1 2D-POLY samples, `#8163` introduced empirically chosen buffered boundaries (Soft $k/G_0 = 0.10$, Thawed $h/G_0 = 0.01$), noting explicitly that those stiffness ratios and renewal rules were not derived from first principles and that variants were compared against bulk curves (`-2% to +15%` peak and `+32% to +74%` steady-state errors under the core drop rule; `-13% to -8%` peak and `+4% to +45%` steady state under the full-domain drop rule for Soft Matrix). Our construction replaces ad-hoc buffer stiffnesses with an **exact parameter-free Schur complement** of the exterior harmonic matrix (with PSD projection for finite-strain stability), derives the $k=1 \to 2$ partial-memory renewal kernel directly from static cavities without consulting bulk curves, and evaluates on a strictly held-out 64-glass AQS test set at both $N = 1024$ (`RMSE = 0.0192`, mean peak error `9.5%`, steady-state error `7.0%`) and $N = 400$ (`RMSE = 0.0459–0.0487`).
- **Frozen Matrix and Thawed Matrix (Rottler, Ruscher & Sollich, *JCP* 2023):** Rigid affine constraints outside $R$ overestimate local moduli by $+17.9\%$ to $+66.5\%$ in our $N = 1024$ benchmark, choke STZ participation area $4.2\times\text{–}4.4\times$ (`6.5–6.9` vs. `27.7–29.8`) and plastic dipoles $3\times$ (`6.6–7.4` vs. `21.1–26.1`), and produce severe zero-fit EPM errors (`RMSE = 0.3108`, peak `187.3%`, steady state `137.7%`). Thawed Matrix relaxes rigid boundaries using a tunable non-affine penalty $h \in [1, 100]$ without closing the renewal law or predicting bulk curves. Unprojected SCHM reproduces exact full-glass linear elasticity to machine precision, and PSD-SCHM eliminates FM's $O(1)$ rigid-wall artifacts on ensemble-averaged moduli ($<1.9\%$ at $N = 1024$) and cuts EPM RMSE by **$16.2\times$** (`0.0192` vs. `0.3108`), subject to the explicitly documented PSD stiffening on individual near-marginal soft-mode configurations.
- **Castellanos, Roux & Patinet (*Acta Materialia* 241, 118405, 2022):** Showed that reproducing $T_p$-dependent transient yielding requires gradual local memory relaxation, but calibrated the stationary EPM parameters from steady state and globally fitted the memory parameters ($\bar{\gamma}_t = 0.2, \beta = -3.3$) to bulk stress–strain curves across $T_p$ while noting (Sec. 6) that rigid FM boundaries should ideally be replaced by flexible elastic boundaries. Our construction directly implements that flexible harmonic exterior boundary via Schur elimination and measures the local partial-memory renewal kernel ($\rho_{\text{mem}} = 0.369$, $\tau_{c,\infty} = 0.264$) directly from static unsheared configurations with zero bulk-curve fitting.
- **Richard (*J. Chem. Phys.* 160, 094503, 2024):** Extracted $P(\sigma_Y, T_p)$ from FM bond micromechanics and mapped it to an incompressible 2D FFT-Eshelby EPM by assuming instantaneous complete rejuvenation ($P_{\text{renewal}} \equiv P_{\text{init}}(T_{\text{high}})$) and fitting a free plastic strain scale $\epsilon_{\text{pl}} \simeq 0.065$ to steady state. Our framework determines $M_p$, compressible $K_0/\mu_0$, anharmonic basin softening, and partial-memory renewal solely from static probes; in our controlled $N = 1024$ ablation, replacing static AR(1) partial memory with instantaneous rejuvenation degrades ultrastable $T_p = 0.065$ RMSE by $26.4\%$ (`0.0196` vs. `0.0266`) and worsens steady-state avalanche drop error from `17.4%` to `41.4%`.
- **Thermal DFT-EPM (Jannesari Ghomsheh et al., *JFM* 1027, A32, 2026) & Swap-Equilibrated 2D Yielding (Ninarello et al., *PRX* 2017; Ozawa et al., *PRR* 2020):** Ghomsheh et al. link classical DFT of polymer-grafted nanoparticles to a thermally activated mean-field rheology model rather than spatially disordered athermal yield-threshold fields and discrete STZ renewal rules. Our Swap MC equilibration diagnostics follow the Ninarello et al. (2017) stationarity/decorrelation criteria and reproduce the expected 2D ductile-to-brittle yielding crossover and $N = 400$ vs. $N = 1024$ finite-size peak elevation documented by Ozawa et al. (2020).
