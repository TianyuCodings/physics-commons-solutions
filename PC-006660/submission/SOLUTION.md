## Result

At fixed dimensionless upstream parameters $(\beta_{e0}, \beta_{i0}, T_i/T_e, b_g \equiv B_g/B_0)$ and fixed macroscopic geometry in ion inertial units $d_i$ (or electron inertial units $d_e$ for isolated diffusion-region layers), reducing the proton-to-electron mass ratio $\mu \equiv m_i/m_e$ (physical reference $\mu_{\mathrm{phys}} = 1836.15$) and/or the electron plasma-to-cyclotron frequency ratio $\tau \equiv \omega_{pe}/\Omega_{ce}$ (physical references $\tau_{\mathrm{phys}} = 46.88$ for the MMS magnetopause sheath, $55.56$ for the Khotyaintsev et al. 2020 guide-field EDR, $11.71$ for Earth's magnetotail, and $125$ for MRX) separates kinetic reconnection observables into quantitatively distinct convergence tiers in the $(\mu, \tau)$ plane, after independently controlling grid ($\Delta x/\lambda_{De}$), time-step ($\omega_{pe}\Delta t$), macroparticle ($N_{\mathrm{ppc}}$), and domain-size ($L_x/\lambda_{De}$) errors:

1. **Separated 2D $(\mu, \tau)$ tolerance maps (computed thresholds strictly separated from literature/unvalidated estimates):**

   **Table 1 — Thresholds determined directly by this work (exact identities, linear kinetic dispersion, and independently converged mobile-ion 1D3V ES-PIC on dense grids):**
   | Observable & Scope | Tol $\epsilon$ | $\mu_{\min}$ | $\tau_{\min}$ | Method / Provenance |
   |---|---:|---:|---:|---|
   | Ion Alfvénic outflow $v_{i,\mathrm{out}}/v_{Ai}$ ($\tau \ge 1$) | 2% | $23.9$ | $1.00$ (fixed) | Exact relativistic identity |
   | Thermal electron relativity $\langle\gamma_e\rangle - 1$ (MP $\beta_e=0.24$) | 10% | N/A (indep.) | $1.39$ | Exact Maxwell–Jüttner |
   | Laminar electron jet $u_e/v_{Ae0}$ ($\alpha_e = 0.8$) | 10% | N/A (indep.) | $1.65$ | Exact Lorentz factor |
   | Ion-normalized electron jet $u_e/v_{Ai0} \propto \sqrt{\mu}$ | 10% | $1487$ | N/A (NR) | Exact scale ratio |
   | 1D local linear LHDI dispersion ($k_M\rho_e$, $\gamma/\Omega_{ci0}$, MRX ref) | 10% | $296.7$ | $4.13$ | 1D EM + $\nabla B$ linear disp. |
   | Crescent-UH linear growth rate $\gamma/\omega_{pe}$ (ref $\tau=46$) | 10% | N/A (e-only) | $3.47$ | Magnetized-core linear disp. |
   | Crescent-UH Model 3A $W_E/W_{B0}$ (meandering beam, mobile ions) | 20% | $\le 25$ (tested) | $6.0$ | Converged 1D3V PIC (dense grid) |
   | Crescent-UH Model 3A $W_E/W_{B0}$ (meandering beam, mobile ions) | 10% | $\le 25$ (tested) | $14.0$ | Converged 1D3V PIC (dense grid) |
   | Parallel Buneman continuum $W_E/W_{B0}$ ($L_x = 256\,\lambda_{De}$) | 20% | $1200$ | $1.5$ | Converged 1D3V PIC ($L_x=256$) |
   | Parallel Buneman continuum $W_E/W_{B0}$ ($L_x = 256\,\lambda_{De}$) | 10% | $1500$ | $4.0$ | Converged 1D3V PIC ($L_x=256$) |
   | Parallel Buneman finite EDR $W_E/W_{B0}$ ($L_{\mathrm{EDR}}=4\,d_e, \mu=1836$) | 10% | $1836$ (tested) | $8.0$ | Converged PIC (cutoff $\tau \le 1.06$) |
   | Debye power $\langle\delta E^2\rangle/(B_0 v_{A0})^2$ ($\mu=1836.15$, ref $\tau=46$) | 10% | $1836.2$ | $43.64$ | Exact identity $\mu\tau^2$ |
   | Debye power $\langle\delta E^2\rangle/(B_0 v_{A0})^2$ ($\tau=46$, ref $\mu=1836.15$) | 10% | $1652.5$ | $46.00$ | Exact identity $\mu\tau^2$ |

   *(For $20\%$ tolerance on the exact identities: $u_e/v_{Ai0}$ requires $\mu \ge 1175$; laminar jet $\alpha_e=0.8$ requires $\tau \ge 1.07$; Maxwell–Jüttner thermal pressure requires $\tau \ge 1.01$ at the magnetopause and $0.51$ in the tail; $5\%$ ion Alfvénic outflow requires $\mu \ge 9.2$.)*

   **Table 2 — Literature-derived thresholds, analytical inversions of cited scalings, and unvalidated 1D model estimates (NOT validated by PIC in this work):**
   | Observable & Scope | Tol $\epsilon$ | $\mu_{\min}$ | $\tau_{\min}$ | Source / Validation Status |
   |---|---:|---:|---:|---|
   | Ion exhaust opening $S_{\mathrm{lope}}$ & Hall rate $R_{\mathrm{Hall}}$ | 20% | $83.7$ | N/A | Analytical inversion of Liu et al. (2022) |
   | Ion exhaust opening $S_{\mathrm{lope}}$ & Hall rate $R_{\mathrm{Hall}}$ | 10% | $363.9$ | N/A | Analytical inversion of Liu et al. (2022) |
   | X-line Hall pressure drop $\Delta P_{zz}$ | 10% | $653.7$ | N/A | Analytical inversion of Liu et al. (2022) |
   | Exhaust bulk electron heating $M_{Te} \approx 0.055\,\mu^{-0.13}$ | 10% | $882.1$ | N/A | Inversion of Shay et al. (2014, tentative fit) |
   | Laminar EDR CGL trapping & structure ($\beta_{e\infty}=0.0625, \tau_0=2$) | regime | $400$ (lit.) | $2$ (fixed) | Literature: Egedal et al. (2023) VPIC |
   | LHDI anomalous drag $D_{\mathrm{anom}}$ **[UNVALIDATED]** | 10% | $941.6$ | $4.02$ | **Unvalidated** 1D QL+WL (fails Ng et al. Table I) |
   | LHDI Winske–Liewer power $P_{E,\mathrm{WL}}/(B_0 v_{A0})^2$ **[UNVALIDATED]** | 10% | $1652.5$ | $3.77$ | **Unvalidated** cold Winske–Liewer ansatz |

2. **Transparent audit of 1D local kinetic LHDI theory against Ng et al. (2024) Table I:** Evaluating the finite-$\beta$ electromagnetic + $\nabla B$ local Vlasov–Maxwell dispersion relation coupled to Davidson–Gladd quasilinear drag and the cold Winske–Liewer saturation ansatz **does not reproduce Ng et al. (2024) Table I** across the 15-run $(\mu, \tau_0)$ scan. Model/data ratios span **`0.41` to `2.30`** in the non-relativistic model (and **`0.62` to `2.38`** when Maxwell–Jüttner relativistic electron enthalpy $h_{\mathrm{rel}}(\theta_e)$ is included). Specifically, at $\mu = 1836$, Ng et al. Table I **peaks at $\tau_0 = 1$ (`0.044`) and falls to `0.030–0.031` at $\tau_0 = 4, 8$**, whereas both the non-relativistic (`0.0138 -> 0.0234 -> 0.0301 -> 0.0314 -> 0.0310`) and relativistic-$h_{\mathrm{rel}}$ (`0.0254 -> 0.0271 -> 0.0310 -> 0.0316 -> 0.0311`) 1D models rise from $\tau_0 = 0.5$ to $4$ and miss the $\tau_0 = 1$ peak. Regime diagnostics identify two distinct physical breakdowns of the 1D local theory: (i) at $\mu = 100$, $\gamma/\Omega_{ci,\mathrm{loc}} = 0.20\text{--}0.63 < 1$, $V_d/v_{thi} = 0.819 < 1$, and $L_n/\rho_i = 1.553 > 1$, violating the unmagnetized-ion strong-drift regime (causing $2.1\text{--}2.3\times$ overprediction at $\tau_0 \ge 2$ and predicting $|\delta n_e|/n_e$ varying $2.7\times$ with $\mu$, contrary to Ng et al.'s simulation finding); (ii) at $\mu = 1836, \tau_0 \le 1$, Ng et al. Fig. 4 shows simulated $\delta E_{\mathrm{rms}}$ exceeds cold Winske–Liewer Eq. (1) by $\sim 1.4\text{--}1.8\times$ (where finite-$T_e$, electromagnetic, relativistic, ion-trapping at $V_d/v_{thi} = 3.511$, and 2D current-layer breakup act). Consequently, Table 1 retains only the **exact 1D local linear dispersion** convergence bounds ($k_M\rho_e$, $\gamma/\Omega_{ci0}$: $\mu \ge 296.7$, $\tau_0 \ge 4.13$ at $10\%$), while nonlinear LHDI drag and Winske–Liewer power thresholds are segregated into Table 2 as **unvalidated model estimates**.

3. **Converged Debye-scale EDR fluctuation power (exact normalization identity, mobile-ion crescent-UH, and stop-time-independent saturated Buneman):**
   - **Exact normalization identity:**
     $$\frac{\langle \delta E^2 \rangle}{(B_0 v_{A0})^2} = \beta_e\,(\mu\tau^2)\,\frac{W_E}{n T_e} = \beta_e \left(\frac{c}{v_{Ai}}\right)^2 \frac{W_E}{n T_e}, \qquad \frac{W_E}{W_{B0}} = \beta_e\,\frac{W_E}{n T_e}.$$
     Debye-scale fluctuation power expressed in reconnection units $(B_0 v_{A0})^2$ scales linearly with $\mu\tau^2$ and **never saturates** in either $\mu$ or $\tau$.
   - **Parallel guide-field Buneman (converged nonlinear saturation & finite-EDR geometric cutoff):** Evolving noise-seeded 1D3V relativistic ES-PIC simulations cleanly past nonlinear saturation ($t_{\mathrm{end}} \gg t_{\mathrm{sat}}$, explicitly verified in $\Delta x$, $\Delta t$, $N_{\mathrm{ppc}}$, and box length $L_x$) shows:
     1. In a continuum periodic box ($L_x = 256\,\lambda_{De}$, $\mu = 1836$), relativistic electron drift slowing ($\gamma_0 = \sqrt{1+(0.8/\tau)^2}$) suppresses $W_{E,\mathrm{pk}}/(nT_e)$ by $-57.8\%$ at $\tau = 0.5$ and $-35.5\%$ at $\tau = 1.0$, with both peak ($-1.9\%$) and post-saturation mean ($+9.5\%$) converged within $10\%$ by **$\tau \ge 4.0$** ($W_{E,\mathrm{pk}} = 0.535 \pm 0.033$ vs $0.546 \pm 0.017$ at $\tau = 46$). Across mass ratios at $\tau = 46$, converged $W_{E,\mathrm{pk}}/(nT_e)$ exhibits a **weak warm-kinetic dependence** ($W_{E,\mathrm{pk}} \propto \mu^{-0.107}$ for $\mu \ge 100$, non-monotonic at $\mu = 25$ due to ion thermal damping, much softer than the cold-trapping $\mu^{-1/3}$ scaling), entering $20\%$ tolerance at $\mu = 1200$ ($+14.6\%$) and $10\%$ tolerance at $\mu = 1500$ ($-0.4\%$).
     2. In a physical finite-length EDR ($L_{\mathrm{EDR}} = 4\,d_e \Rightarrow L_x = \min(20\tau, 256)\,\lambda_{De}$ at $\beta_e = 0.08, \mu = 1836$), an **$N_{\mathrm{ppc}}$-independent, stop-time-independent geometric wavelength cutoff** occurs below $\tau_{\mathrm{geom}} = 1.064$ ($L_{\mathrm{EDR}} < \lambda_{\min} = 22.1\,\lambda_{De}$), collapsing wave energy by $96.2\text{--}99.3\%$ at $\tau \le 1.0$; intermediate $\tau = 1.25\text{--}6.0$ ($1\text{--}5$ modes) produces a $+20.7\%$ to $+135.4\%$ coherent few-mode box-resonance overshoot, converging within $10\%$ of the multi-mode continuum for **$\tau \ge 8.0$** ($+8.9\%$ at $\tau = 8$, $+8.6\%$ at $\tau = 10$, $+3.2\%$ at $\tau = 12$).
     3. We also explicitly audit and refute stop-time-truncated periodic noise-seeded runs: stopping at $t = 61.2$ at $(\mu = 1836, \tau = 4)$ samples an unconverged $1/N_{\mathrm{ppc}}$ shot-noise tail ($0.0185 \to 0.0091 \to 0.0032$ for $N_{\mathrm{ppc}} = 64, 128, 512$), and exact kinetic dispersion gives wave-packet group velocity $v_g/u_{\mathrm{eff}} = 0.241$ ($4.1\times$ slower than the electron drift speed $u_{\mathrm{eff}}$).
   - **Mobile-ion crescent-beam upper-hybrid / electron Bernstein waves (Model 3A):** Magnetized-core linear dispersion ($\gamma/\omega_{pe}$ within $10\%$ for $\tau \ge 3.47$) and dense-grid 6-seed **mobile-ion** 1D3V ES-PIC simulations (Model 3A, meandering unmagnetized crescent beam through a magnetized core, $L_x = 128\,\lambda_{De}$, evolved past saturation for every $\tau \in [0.5, 46]$) show an upshifted-$\omega_{\mathrm{UH}}$ overshoot ($+13.8\%$ to $+26.6\%$ for $\tau = 0.5\text{--}1.5$, with $\omega_r \approx 2.17\,\omega_{pe}$ and slow growth at $\tau = 0.5$) followed by a deep electron-Bernstein cyclotron-coupling trough ($-29.9\%$ at $\tau = 3.0$, $-24.1\%$ at $\tau = 4.0$, $-18.4\%$ at $\tau = 8.0$, $-10.1\%$ at $\tau = 12.0$), converging monotonically within $20\%$ for **$\tau \ge 6.0$** and within $10\%$ for **$\tau \ge 14.0$** ($-8.2\%$ at $\tau=14$, $-6.4\%$ at $\tau=16$, $-4.4\%$ at $\tau=24$, $-3.1\%$ at $\tau=32$, paired seed std $2.9\text{--}4.2\%$). Explicit mobile-ion scans across $\mu \in \{25, 100, 400, 1836\}$ confirm $W_E/(nT_e)$ varies by $\le 3.8\%$ down to $\mu = 25$ (and $\le 0.63\%$ for $\mu \ge 100$). We explicitly verify and withdraw the previous noise-seeded magnetized-beam Model 3B threshold because stopping a rotating beam at $t \le \frac{\pi}{2}\tau$ fails $N_{\mathrm{ppc}}$ convergence.

4. **$D$-dimensional 2-species CIC particle-noise floor and band-filtering reduction:** Linear thermal-equilibrium fluctuation–dissipation theory gives $W_{E,\mathrm{noise}}^{(D)}/(nT_e) = \mathcal{I}_D(r_\Delta, T_i/T_e)/(2 N_{\mathrm{ppc}})$ (verified in 1D neutral-pair PIC to $2.7\text{--}12\%$ for $N_{\mathrm{ppc}} \in \{50, 200, 800\}$). Using the Winske–Liewer analytical saturation estimate $W_{E,\mathrm{WL}}/(nT_e) \propto (1+\tau_{\mathrm{loc}}^2)^{-1}$ (which Ng et al. Fig. 4 approaches at $\tau_0 \ge 2$), keeping unfiltered 2D thermal noise below $10\%$ of LHDI energy at $\Delta x = \lambda_{De}$ forces $N_{\mathrm{ppc},\min}^{\mathrm{unfilt}} \propto (1+\tau_{\mathrm{loc}}^2)$ ($389$ at $\tau_0=1$, $9871$ at $\tau_0=8$, $2.35\times 10^6$ at MRX $\tau_0=125$), whereas band-pass filtering to $k\rho_e \le 3$ cancels the $\tau_{\mathrm{loc}}^2$ growth and caps $N_{\mathrm{ppc},\min}^{\mathrm{band}} \le 853$ ($2756\times$ reduction).

5. **Exact explicit-EM-PIC cost-invariance identity:** For explicit electromagnetic PIC resolving $\Delta x = r_\Delta \lambda_{De}$ and $\Delta t = C_{\mathrm{CFL}}\Delta x/c$ across an ion-scale box $\mathcal{L} d_i$ and duration $\mathcal{T}\Omega_{ci}^{-1}$ with fixed (or band-filtered) $N_{\mathrm{ppc}}$, total particle-step cost scales as $\mathcal{C}_D^{\mathrm{EM,filt}} \propto (\mu\tau^2)^{1+D/2}$ ($\mu^2\tau^4$ in 2D, $\mu^{5/2}\tau^5$ in 3D)—controlled by the **identical invariant** $\mu\tau^2 = (c/v_{Ai})^2$ governing Debye-scale power in reconnection units. Along the constant-error boundary $\mu\tau^2 = (1-\epsilon)\mu_{\mathrm{phys}}\tau_{\mathrm{phys}}^2$, every valid $(\mu, \tau)$ choice incurs the exact same cost fraction $\mathcal{C}_D^{\mathrm{EM,filt}}/\mathcal{C}_{D,\mathrm{phys}}^{\mathrm{EM,filt}} = (1-\epsilon)^{1+D/2}$ ($0.8100$ in 2D, $0.7684$ in 3D at $\epsilon=10\%$): no reduced-$(\mu, \tau)$ trade-off yields substantial explicit-EM-PIC savings if Debye-scale reconnection-unit power must be reproduced.

## Claim

partial result

## Which open part

Nakamura et al. (2025, `arXiv:2407.09670` §3.3) and Norgren et al. (2025, `10.1007/s11214-025-01197-z`) highlight the absence of quantitative convergence criteria in the 2D $(\mu, \tau) = (m_i/m_e, \omega_{pe}/\Omega_{ce})$ plane spanning ion exhausts, electron exhausts, electron-kinetic waves (LHDI), and Debye-scale EDR turbulence, while Ng et al. (2024) document order-of-magnitude LHDI drag underestimates at reduced $\mu$ and non-trivial $\tau_0$-trends across $\mu = 100\text{--}1836$ without extending to Debye scales or particle-noise scaling.

**What this contribution resolves:**
- Constructs strictly separated 2D $(\mu, \tau)$ tolerance maps at fixed dimensionless upstream conditions anchored to published MMS magnetopause, magnetotail, and MRX benchmarks, distinguishing directly computed bounds (Table 1) from literature-derived / unvalidated model estimates (Table 2).
- Solves the finite-$\beta$ electromagnetic + $\nabla B$ kinetic LHDI dispersion relation across $(\mu, \tau)$ to determine exact 1D local linear dispersion thresholds ($k_M\rho_e, \gamma/\Omega_{ci0}$), and conducts a rigorous audit of the 1D quasilinear + Winske–Liewer drag model against all 15 runs of Ng et al. (2024) Table I, exposing where and why the 1D local model fails.
- Establishes, via exact kinetic dispersion and independently $(\Delta x, \Delta t, N_{\mathrm{ppc}}, L_x)$-converged, stop-time-independent 1D3V mobile-ion relativistic/magnetized ES-PIC simulations, the convergence boundaries for Debye-scale parallel Buneman (both continuum and finite-EDR geometric cutoff) and meandering crescent-beam upper-hybrid/Bernstein waves in both magnetic-energy ($W_E/W_{B0}$) and reconnection-field ($\langle\delta E^2\rangle/(B_0 v_{A0})^2$) normalizations.
- Derives and verifies the $D$-dimensional 2-species CIC particle-noise floor $N_{\mathrm{ppc},\min}(\tau)$, its collapse under $k\rho_e$-band filtering, and the explicit-EM-PIC cost-invariance identity $\mathcal{C}_D/\mathcal{C}_{D,\mathrm{phys}} = (1-\epsilon)^{1+D/2}$.

**What remains open:**
- Full 3D global full-kinetic reconnection PIC simulations simultaneously at physical $\mu = 1836.15$ and $\tau_{\mathrm{phys}} \sim 46\text{--}125$ remain computationally out of reach. Consequently, 2D/3D nonlinear LHDI anomalous drag saturation (including magnetized-ion effects at low $\mu$, ion trapping at $V_d/v_{thi} \gtrsim 3$, and current-layer breakup) and nonlinear 3D cross-scale feedback between Debye-scale turbulence, oblique LHDI, and global reconnection dynamics are not closed by 1D local kinetic theory and local 1D3V EDR PIC alone.

## Derivation

### 1. Fixed-Upstream Dimensionless Parameterization, Scale Ratios, and Relativistic Distortion

Fix the dimensionless upstream plasma betas $\beta_{e0} \equiv 2\mu_0 n_0 T_{e0}/B_0^2$, $\beta_{i0} = (T_{i0}/T_{e0})\beta_{e0}$, guide field $b_g \equiv B_g/B_0$, and macroscopic geometry in ion inertial lengths $d_i = c/\omega_{pi}$ (or electron inertial lengths $d_e = c/\omega_{pe}$ for isolated EDR/LHDI layers). Varying $\mu \equiv m_i/m_e$ and $\tau \equiv \omega_{pe}/\Omega_{ce}$ uniquely determines every scale and velocity ratio:
$$\frac{d_i}{d_e} = \sqrt{\mu}, \qquad \frac{d_e}{\lambda_{De}} = \frac{c}{v_{te0}} = \tau\sqrt{\frac{2}{\beta_{e0}}}, \qquad \frac{\rho_{e,\mathrm{th}}}{\lambda_{De}} = \tau,$$
$$\frac{v_{Ae0}}{v_{Ai0}} = \sqrt{\mu}, \qquad \frac{v_{Ae0}}{c} = \frac{1}{\tau}, \qquad \frac{v_{Ai0}}{c} = \frac{1}{\tau\sqrt{\mu}}, \qquad \frac{v_{te0}}{c} = \frac{\sqrt{\beta_{e0}}}{\tau},$$
where $v_{te0} \equiv \sqrt{2T_{e0}/m_e}$, $\lambda_{De} \equiv \sqrt{\epsilon_0 T_{e0}/(n_0 e^2)}$, and $\rho_{e,\mathrm{th}} \equiv \sqrt{T_{e0}/m_e}/\Omega_{ce}$.

Lowering $\tau$ at fixed $\beta_{e0}$ forces the thermal electron relativity parameter $\theta_e \equiv T_{e0}/(m_e c^2) = \beta_{e0}/(2\tau^2)$ toward $O(1)$. For a 3D Maxwell–Jüttner electron distribution, the dimensionless enthalpy per particle is $h_{\mathrm{rel}}(\theta_e) = K_3(\theta_e^{-1})/K_2(\theta_e^{-1}) \simeq 1 + \frac{5}{2}\theta_e$, with mean Lorentz factor $\langle\gamma_e\rangle = h_{\mathrm{rel}} - \theta_e \simeq 1 + \frac{3}{2}\theta_e$. In Config A (Ng et al. 2024 MRX slab, $\beta_{e0} = 0.16$), $\tau_0 = 0.5$ yields $\theta_e = 0.320$, $v_{te0}/c = 0.800$, $\langle\gamma_e\rangle = 1.6224$, and $h_{\mathrm{rel}} = 1.9424$, boosting the effective polarization factor $\tau_{\mathrm{rel}}/\sqrt{1+\tau_{\mathrm{rel}}^2}$ (with $\tau_{\mathrm{rel}} = \sqrt{h_{\mathrm{rel}}}\,\tau_{\mathrm{loc}}$) by $+31.19\%$ at $\tau_0 = 0.5$ and $+5.81\%$ at $\tau_0 = 1.0$, dropping to $+0.69\%$ at $\tau_0 = 2.0$. Solving the exact Maxwell–Jüttner condition $\langle\gamma_e\rangle(\theta_e) - 1 \le \epsilon$ yields $\tau \ge 1.39$ ($10\%$) and $1.01$ ($20\%$) at the MMS magnetosheath ($\beta_{e0} = 0.24$), and $\tau \ge 0.71$ ($10\%$) and $0.51$ ($20\%$) in the magnetotail ($\beta_{e0} = 0.0625$).

For Config A (Ng et al. 2024 Hewett–Nielson–Winske confinement profile $n(x) = [1+\epsilon_n-\tanh(\alpha(x^2/a^2-1))]/[1+\epsilon_n+\tanh\alpha]$ with $\alpha=5$, $a=20\,d_{e0}$, $n_\infty=0.4$, $\beta_{e0}=0.16$, $T_i/T_e=1.25$), pressure balance $B(x)/B_0 = [1+(\beta_{e0}+\beta_{i0})(1-n(x))]^{1/2}$ at the inflection point $x=a$ yields $n_{\mathrm{loc}}=0.7000$, $B_{\mathrm{loc}}=1.0526\,B_0$ (matching Ng et al. Fig. 4: $0.7, 1.05$), $L_n = n/|\partial_x n| = 4.6665\,d_{e0}$, $V_d/v_{Ae0} = 0.03665$, and $V_d/v_{thi}(\mu=1836) = 3.511$ (matching Ng et al. p. 4: $\approx 3.5$).

### 2. Exact Exhaust Scale Identities and Literature Scaling Inversions

We separate exact algebraic/relativistic identities (Table 1) from analytical inversions of cited reconnection scaling laws (Table 2):

- **Exact scale & relativistic identities (Table 1):**
  1. Relativistic and electron-inertia-corrected ion Alfvénic outflow speed:
     $$\frac{v_{i,\mathrm{out}}}{v_{Ai}} = \left[\left(1+\frac{1}{\mu}\right)\left(1+\frac{1}{\mu\tau^2}\right)\right]^{-1/2},$$
     requiring $\mu \ge 23.9$ ($2\%$) and $\mu \ge 9.2$ ($5\%$) for $\tau \ge 1$.
  2. Laminar electron exhaust outflow $u_e \sim \alpha_e v_{Ae0}$ ($\alpha_e \in [0.5, 0.8]$): in ion Alfvén units, $u_e/v_{Ai0} = \alpha_e\sqrt{\mu}$ requires $\mu \ge \mu_{\mathrm{phys}}(1-\epsilon)^2 = 1487$ ($10\%$) or $1175$ ($20\%$); in electron Alfvén units, relativistic jet slowing $u_e/v_{Ae0} = \alpha_e/\sqrt{1+\alpha_e^2/\tau^2}$ stays within $\epsilon$ of $\alpha_e$ for $\tau \ge \alpha_e/\sqrt{(1-\epsilon)^{-2}-1}$, giving $\tau \ge 1.65$ ($10\%$) and $1.07$ ($20\%$) for $\alpha_e = 0.8$ ($1.03$ and $0.67$ for $\alpha_e = 0.5$).
- **Analytical inversions of cited literature scalings (Table 2):**
  1. *Liu et al. (2022, `arXiv:2203.14268` Eqs. 6, 9, 12, 13):* With $r_B = \mu^{-1/4}$, $S_{\mathrm{lope}} = \sqrt{\frac{1}{3}(1-r_B)/(1+r_B)}$, $R_{\mathrm{Hall}} = S_{\mathrm{lope}}[(1-S_{\mathrm{lope}}^2)/(1+S_{\mathrm{lope}}^2)]^2\sqrt{1-S_{\mathrm{lope}}^2}$, and $\Delta P_{zz} = [\frac{2}{3} + (\frac{1}{3}-S_{\mathrm{lope}}^2)r_B^2][(1-S_{\mathrm{lope}}^2)/(1+S_{\mathrm{lope}}^2)]^2$. Inverting $|Q(\mu)/Q(\mu_{\mathrm{phys}})-1| \le \epsilon$ against the physical reference ($S_{\mathrm{lope}} = 0.4950$, $R_{\mathrm{Hall}} = 0.1582$, $\Delta P_{zz} = 0.2459$) gives $\mu \ge 241.5$ ($S_{\mathrm{lope}}$), $363.9$ ($R_{\mathrm{Hall}}$), and $653.7$ ($\Delta P_{zz}$) at $10\%$ tolerance ($59.4$, $83.7$, and $294.0$ at $20\%$).
  2. *Shay et al. (2014, `arXiv:1410.1206` §VII):* Inverting the authors' explicitly tentative empirical scaling $M_{Te} = \Delta T_e/(m_i v_{Ai}^2) \approx 0.055\,\mu^{-0.13}$ (whose $\mu=400$ point is a single run) gives $\mu \ge 882.1$ ($10\%$) and $451.7$ ($20\%$).
  3. *Egedal et al. (2023, `arXiv:2211.16734`):* 35 VPIC runs at fixed $\tau_0 = 2$ show double-adiabatic CGL upstream electron trapping requires $\mu \ge \beta_{e\infty}^{-2}$ ($256$ at magnetotail $\beta_{e\infty} = 0.0625$), with realistic laminar EDR geometry ($l_z \simeq 3.2\rho_{B_H}$, $\partial p_{exy}/\partial x < 0$) reported for $\mu \ge 400$. This threshold is cited directly from the literature in Table 2 rather than derived by our PIC code.

### 3. 1D Local EM + $\nabla B$ Kinetic LHDI Dispersion and Audit Against Ng et al. (2024) Table I

For perpendicular flute modes ($\mathbf{k} = k\hat{\mathbf{y}}$, $\mathbf{k}\cdot\mathbf{B} = 0$, unmagnetized Maxwellian ions, magnetized drifting electrons with equilibrium $E\times B$ drift $V_E$, electron diamagnetic drift $V_{de}$, and $\nabla B$ drift $v_B(v_\perp^2) = \kappa_B v_\perp^2/(2\Omega_{ce})$) in the Config A slab equilibrium, the coupled finite-$\beta$ electromagnetic Vlasov–Maxwell dispersion relation in normalized units $\tilde{\omega} = \omega/\Omega_{ce,\mathrm{loc}}$, $\tilde{k} = k\rho_{e,\mathrm{th}}$ reads
$$\mathcal{D}_{\mathrm{EM}}(\tilde{\omega}, \tilde{k}) \equiv D_{yy} - \frac{C_{12} C_{21}}{D_{xx}} = 0,$$
with $\tilde{k}^2\lambda_{De}^2 = \tilde{k}^2/\tau_{\mathrm{loc}}^2$, $\tau_{\mathrm{loc}} = \tau_0\sqrt{n_{\mathrm{loc}}}/B_{\mathrm{loc}}$, $\zeta_i = \tilde{\omega}/[\tilde{k}\sqrt{2(T_i/T_e)/\mu}]$, $\bar{\omega} = \tilde{\omega} - \tilde{k}\tilde{V}_E$, and Gauss–Laguerre velocity integrals $I_{mn} = \int_0^\infty e^{-u} (2u)^{(m+n)/2} J_m(\tilde{k}\sqrt{2u}) J_n(\tilde{k}\sqrt{2u}) / (\bar{\omega} + \tilde{k}\tilde{v}_{B0} u)\,du$:
$$D_{yy} = 1 + \frac{\tau_{\mathrm{loc}}^2}{\tilde{k}^2(T_i/T_e)}[1 + \zeta_i Z(\zeta_i)] + \frac{\tau_{\mathrm{loc}}^2}{\tilde{k}^2}[1 - (\bar{\omega} - \tilde{k}\tilde{V}_{de})I_{00}],$$
$$D_{xx} = 1 - \frac{\beta_{e,\mathrm{loc}}}{2\tau_{\mathrm{loc}}^2}\left(\frac{\tilde{\omega}}{\tilde{k}}\right)^2 + \frac{\beta_{e,\mathrm{loc}}}{2\tilde{k}^2}(\bar{\omega} - \tilde{k}\tilde{V}_{de})I_{11} + \frac{\beta_{e,\mathrm{loc}}}{2\tilde{k}^2\mu},$$
$$C_{12} = \frac{\tau_{\mathrm{loc}}^2}{\tilde{k}^3}(\bar{\omega} - \tilde{k}\tilde{V}_{de})I_{01}, \qquad C_{21} = -\frac{\beta_{e,\mathrm{loc}}}{2\tilde{k}}(\bar{\omega} - \tilde{k}\tilde{V}_{de})I_{01}.$$

- **Exact 1D local linear dispersion thresholds (Table 1):** Relative to the physical MRX Config A reference ($\mu_{\mathrm{phys}} = 1836.15, \tau_0 = 125$, where $\tilde{k}_M = 1.0267$ and $\gamma/\Omega_{ci0} = 31.12$), converging the local linear fastest-growing mode to $10\%$ ($20\%$) tolerance requires $\tau_0 \ge 4.02$ ($2.38$) and $\mu \ge 296.7$ ($61.3$) for $k_M\rho_e$, and $\tau_0 \ge 4.13$ ($2.59$) for $\gamma/\Omega_{ci0}$. These bounds are exact properties of $\mathcal{D}_{\mathrm{EM}} = 0$ in the unmagnetized-ion regime ($\gamma/\Omega_{ci,\mathrm{loc}} \gg 1$), but linear eigenmode convergence does not guarantee nonlinear saturation or drag convergence.
- **Quantitative failure of 1D quasilinear + Winske–Liewer drag against Ng et al. (2024) Table I:** Combining the cold electrostatic Winske–Liewer saturation ansatz $\mathcal{E}_{\mathrm{WL}} = \frac{1}{4} n m_e V_d^2 / (1 + \tau_{\mathrm{loc}}^2)$ (Ng et al. Eq. 1) with the Davidson–Gladd quasilinear drag expression (Ng et al. Eq. 5) yields
  $$D_{\mathrm{anom}} = \frac{B_{\mathrm{loc}}}{2(T_i/T_e)\tilde{k}_M}\frac{\tau_{\mathrm{loc}}^2}{1+\tau_{\mathrm{loc}}^2}\left(\frac{V_d}{v_{te,\mathrm{th}}}\right)^2\frac{v_{te,\mathrm{th}}}{v_{Ae0}}\sqrt{\mu}\,\mathrm{Im}[\zeta_i Z(\zeta_i)].$$
  Evaluating this across all 15 runs of Ng et al. Table I—both non-relativistically and with Maxwell–Jüttner relativistic electron enthalpy $h_{\mathrm{rel}}(\theta_e)$ entering effective mass $h_{\mathrm{rel}} m_e$—reveals substantial systematic disagreement:
  1. Model/data ratios span **`0.41` to `2.30`** (NR) and **`0.62` to `2.38`** (Rel-$h$).
  2. At $\mu = 1836$, Ng et al. Table I peaks at $\tau_0 = 1$ (`0.044`) and falls to `0.038, 0.030, 0.031` at $\tau_0 = 2, 4, 8$, whereas the NR model rises `0.0138 -> 0.0234 -> 0.0301 -> 0.0314 -> 0.0310` and the Rel-$h$ model also rises `0.0254 -> 0.0271 -> 0.0310 -> 0.0316 -> 0.0311`, matching Table I only at $\tau_0 = 4, 8$ (`1.05x, 1.00x`).
  3. **Physical diagnosis of the disagreement:** (a) At $\mu = 100$, our equilibrium diagnostics give $V_d/v_{thi} = 0.819 < 1$, $L_n/\rho_i = 1.553 > 1$, and $\gamma/\Omega_{ci,\mathrm{loc}} = 0.20\text{--}0.63 < 1$: ions complete gyro-orbits during linear growth, violating the unmagnetized-ion ($\gamma \gg \Omega_{ci}$) and strong-drift assumptions of Davidson–Gladd / Winske–Liewer theory, overpredicting Table I by $2.13\text{--}2.30\times$ at $\tau_0 \ge 2$, and predicting $|\delta n_e|/n_e$ varying $2.7\times$ with $\mu$ (`0.077 -> 0.028`), directly contradicting Ng et al.'s simulation observation that $\delta n_e$ does not vary with $\mu$. (b) At $\mu = 1836$, our linear phase-and-wavenumber factor $\mathrm{Im}[\zeta_i Z(\zeta_i)]/\tilde{k}_M$ decreases monotonically from $1.185$ ($\tau_0=0.5$) to $0.704$ ($\tau_0=1$) to $0.371$ ($\tau_0=8$); the failure to peak at $\tau_0 = 1$ stems from the cold Winske–Liewer ansatz Eq. (1), which underpredicts Ng et al.'s Fig. 4 simulated $\delta E_{\mathrm{rms}}$ at $\tau_0 = 0.5, 1.0$ by $\sim 1.4\text{--}1.8\times$ (where finite-$T_e$, electromagnetic, relativistic, ion trapping near $V_d/v_{thi} = 3.511$, and 2D current-layer breakup act).
  - Accordingly, the Winske–Liewer power and 1D QL drag thresholds ($\mu \ge 1652.5, \tau_0 \ge 3.77$ and $\mu \ge 941.6, \tau_0 \ge 4.02$ at $10\%$) are explicitly labeled as **unvalidated model estimates** in Table 2.

### 4. Debye-Scale EDR Fluctuation Power: Exact Normalization Identity, Mobile-Ion Crescent-UH, and Converged Saturated Buneman

Let $W_E \equiv \frac{1}{2}\epsilon_0 \langle\delta E^2\rangle$ be the electrostatic wave energy density and $W_{B0} \equiv B_0^2/(2\mu_0)$ the upstream magnetic energy density. Since $v_{A0}^2/c^2 = B_0^2/(\mu_0 n_0 m_i c^2) = (\mu\tau^2)^{-1}$ and $n_0 T_{e0} = \beta_{e0} W_{B0}$,
$$\frac{1}{2}\epsilon_0 (B_0 v_{A0})^2 = \frac{1}{\mu\tau^2} W_{B0} = \frac{1}{\beta_{e0}\mu\tau^2} n_0 T_{e0} \quad\Longrightarrow\quad \frac{\langle\delta E^2\rangle}{(B_0 v_{A0})^2} = \beta_{e0}\,(\mu\tau^2)\,\frac{W_E}{n_0 T_{e0}}, \qquad \frac{W_E}{W_{B0}} = \beta_{e0}\,\frac{W_E}{n_0 T_{e0}}.$$
Hence even when $W_E/(n_0 T_{e0})$ (and $W_E/W_{B0}$) has converged, Debye-scale fluctuation power in reconnection units $(B_0 v_{A0})^2$ is underestimated by the exact factor $(\mu\tau^2)/(\mu_{\mathrm{phys}}\tau_{\mathrm{phys}}^2)$, requiring $\mu\tau^2 \ge (1-\epsilon)\mu_{\mathrm{phys}}\tau_{\mathrm{phys}}^2$ (i.e. $\tau \ge 43.64$ at $\mu = \mu_{\mathrm{phys}}$ or $\mu \ge 1652.5$ at $\tau = 46$ for $\epsilon = 10\%$).

Beyond this exact normalization factor, our kinetic dispersion and converged 1D3V ES-PIC simulations quantify how $(\mu, \tau)$ modify the intrinsic nonlinear saturation $W_E/(n_0 T_{e0})$:

1. **Crescent-beam upper-hybrid / electron Bernstein waves (magnetopause EDR, Model 3A):** Following MMS magnetopause EDR observations (Graham et al. 2025), consider a magnetized Maxwellian core ($1-f_b = 0.85$, $v_{tc} = 1$) streaming through a perpendicular unmagnetized meandering crescent beam ($f_b = 0.15$, $v_b = 4.5\,v_{tc}$, $v_{tb} = 0.5\,v_{tc}$, $\mathbf{k}\perp\mathbf{B}_0$). The linear electrostatic dispersion relation in units $(\omega/\omega_{pe}, k\lambda_{De}, \Omega_{ce}/\omega_{pe} = \tau^{-1})$ is
   $$1 + \frac{1-f_b}{k^2}\left[1 - \sum_{n=-\infty}^{\infty} e^{-b} I_{|n|}(b)\frac{\omega}{\omega - n/\tau}\right] + \frac{f_b}{k^2 v_{tb}^2}\left[1 + \zeta_b Z(\zeta_b)\right] = 0, \qquad b = k^2\tau^2, \quad \zeta_b = \frac{\omega - k v_b}{\sqrt{2}\,k v_{tb}}.$$
   Linear $\gamma/\omega_{pe}$ drops from $0.2298$ at $\tau = 46$ to $0.1905$ at $\tau = 2.0$ and $0.1027$ at $\tau = 0.5$ ($\omega_r/\omega_{pe} = 2.168$), converging within $10\%$ for $\tau \ge 3.47$. Nonlinearly, our 6-seed **mobile-ion** 1D3V ES-PIC runs ($L_x = 128\,\lambda_{De}$, evolved past saturation at every $\tau$ on a 15-point grid $\tau \in [0.5, 46]$) exhibit: (i) an upshifted-$\omega_{\mathrm{UH}}$ overshoot at $\tau = 0.5\text{--}1.5$ ($+13.8\%$ to $+26.6\%$; at $\tau = 0.5$, growth is $2.24\times$ slower, peaking at $t_{\mathrm{pk}} = 163.0\,\omega_{pe}^{-1}$ rather than being suppressed when evolved past saturation); (ii) an electron-Bernstein cyclotron-harmonic trough at $\tau = 3\text{--}12$ ($-29.9\%$ at $\tau = 3.0$, $-24.1\%$ at $\tau = 4.0$, $-18.4\%$ at $\tau = 8.0$, $-10.1\%$ at $\tau = 12.0$); and (iii) monotonic convergence within $20\%$ for **$\tau \ge 6.0$** and within $10\%$ for **$\tau \ge 14.0$** ($-8.18\%$ at $\tau = 14$, $-6.44\%$ at $\tau = 16$, $-4.39\%$ at $\tau = 24$, $-3.08\%$ at $\tau = 32$, with paired-seed std $2.89\text{--}4.23\%$). Explicit mobile-ion runs across $\mu \in \{25, 100, 400, 1836\}$ confirm $W_E/(nT_e)$ varies by $\le 3.83\%$ down to $\mu = 25$ (and $\le 0.63\%$ for $\mu \ge 100$).
   *(Note on withdrawn magnetized-beam Model 3B:* Although linear theory gives $N_e^{\mathrm{UH}}(\tau) = \frac{\pi}{2}(\gamma/\omega_{pe})\tau$ e-foldings over one quarter gyroperiod, our Section 5B audit proves that evolving a rotating magnetized beam from PIC shot noise over $t \le \frac{\pi}{2}\tau$ fails $N_{\mathrm{ppc}}$ convergence—dropping $9.0\times$ at $\tau=16$ and $1.83\times$ at $\tau=32$ across $N_{\mathrm{ppc}} = 64 \to 512$, while continuing to grow to $0.021\text{--}0.045$ by $t=64$—so the earlier `41.96` threshold is withdrawn.)*

2. **Parallel guide-field Buneman instability (relativistic saturation, warm-kinetic $\mu$-scaling, and finite-EDR geometric cutoff):** For a guide-field EDR current layer ($\beta_e = 0.08$, $T_i/T_e = 1.25$, fixed dimensionless drift momentum $p_e/(m_e v_{Ae0}) = 0.8 \Rightarrow u_{d,\mathrm{NR}}/v_{te,\mathrm{th}} = 4.0$, Khotyaintsev et al. 2020 strong-drift regime), finite $\tau$ gives $\gamma_0(\tau) = \sqrt{1 + (0.8/\tau)^2}$ and $u_{\mathrm{eff}} = u_{d,\mathrm{NR}}/\gamma_0$, with relativistic kinetic parallel dispersion relation
   $$1 + \frac{\gamma_0}{k^2}[1 + \zeta_e Z(\zeta_e)] + \frac{1}{k^2(T_i/T_e)}[1 + \zeta_i Z(\zeta_i)] = 0, \qquad \zeta_e = \frac{\omega - k u_{\mathrm{eff}}}{\sqrt{2}\,k/\gamma_0^2}, \quad \zeta_i = \frac{\omega}{\sqrt{2}\,k\sqrt{(T_i/T_e)/\mu}}.$$
   - **Exact group velocity & audit of withdrawn stop-time truncation:** Differentiating this dispersion relation numerically at the fastest-growing wavenumber $k_M$ shows that the Buneman wave-packet group velocity is $v_g = \partial\omega_r/\partial k = 0.232\text{--}0.356\,u_{\mathrm{eff}}$ at $\mu = 1836$ (specifically $v_g/u_{\mathrm{eff}} = 0.241$ at $\tau = 4$, consistent with the cold theoretical limit $v_g/u_d = 1/3$ reduced further by thermal dispersion). Thus a Buneman wave packet spends $4.1\times$ longer inside an EDR of length $L_{\mathrm{EDR}}$ than a drifting electron ($N_{e,\mathrm{wp}} = \gamma L_{\mathrm{EDR}}/v_g = 11.85$ at $\mu=1836, \tau=4, L_{\mathrm{EDR}}=12\,d_e$, not $2.86$). Moreover, our Section 5B audit directly confirms that stopping a noise-seeded periodic box at $t = 61.2$ samples an unconverged $1/N_{\mathrm{ppc}}$ shot-noise tail ($0.0185 \to 0.0091 \to 0.0032$ for $N_{\mathrm{ppc}} = 64, 128, 512$), whereas evolving to $t = 250$ saturates across all $N_{\mathrm{ppc}}$ at $W_{E,\mathrm{pk}} \approx 0.62\text{--}0.97$ (and $0.53 \pm 0.04$ in the continuum $L_x = 256\,\lambda_{De}$ box). The earlier "mass-ratio suppression paradox" and stop-time onset boundaries are therefore withdrawn.
   - **Converged continuum relativistic $\tau$-scaling and warm-kinetic $\mu$-scaling ($L_x = 256\,\lambda_{De}$, $t_{\mathrm{end}} \gg t_{\mathrm{sat}}$):** At $\mu = 1836$, relativistic drift slowing suppresses $W_{E,\mathrm{pk}}/(nT_e)$ by $-57.8\%$ at $\tau = 0.5$ and $-35.5\%$ at $\tau = 1.0$, with $W_{E,\mathrm{post60}}$ still $-15.0\%$ to $-14.5\%$ at $\tau = 1.5\text{--}2.0$, converging within $10\%$ in both peak ($-1.9\%$) and post-saturation average ($+9.5\%$) for **$\tau \ge 4.0$** ($20\%$ tolerance at $\tau \ge 1.5$). At $\tau = 46$, directly measured converged $W_{E,\mathrm{pk}}/(nT_e)$ decreases smoothly from $0.738 \pm 0.014$ ($\mu = 100$) through $0.721$ ($400$), $0.661$ ($800$), $0.625$ ($1200$), and $0.543$ ($1500$) to $0.546 \pm 0.017$ ($1836$)—a weak warm-kinetic scaling $W_{E,\mathrm{pk}} \propto \mu^{-0.107}$ for $\mu \ge 100$ (with ion thermal damping lowering $\mu = 25$ to $0.658$), entering $20\%$ tolerance at **$\mu = 1200$** ($+14.6\%$) and $10\%$ tolerance at **$\mu = 1500$** ($-0.4\%$).
   - **Converged finite-EDR geometric cutoff & continuum threshold ($L_{\mathrm{EDR}} = 4\,d_e \Rightarrow L_x = \min(20\tau, 256)\,\lambda_{De}$, $\mu = 1836$):** Because $L_{\mathrm{EDR}}/\lambda_{De} = L_0\sqrt{2/\beta_e}\,\tau$, reducing $\tau$ shrinks the physical EDR below the shortest unstable Buneman wavelength $\lambda_{\min}(\mu,\tau) = 2\pi/k_{\mathrm{cut}}$ ($22.1\,\lambda_{De}$ at $\mu=1836, \tau=1.0$), causing an exact **$N_{\mathrm{ppc}}$-independent, stop-time-independent geometric cutoff** at $\tau_{\mathrm{geom}} = 1.064$ ($99.3\%$ collapse at $\tau=0.5$, $96.2\%$ collapse at $\tau=1.0$). Immediately above cutoff ($\tau = 1.25\text{--}6.0$, $1\text{--}5$ modes), coherent few-mode trapping produces a $+20.7\%$ to $+135.4\%$ box-resonance overshoot, converging within $10\%$ of the multi-mode continuum ($L_x = 256\,\lambda_{De}$) for **$\tau \ge 8.0$** ($+8.9\%$ at $\tau=8$, $+8.6\%$ at $\tau=10$, $+3.2\%$ at $\tau=12$). For general EDR length $L_0 d_e$ and $\beta_e$, this continuum condition scales as $\tau \ge 8\,(4/L_0)\sqrt{\beta_e/0.08}$ (with cutoff $\tau_{\mathrm{geom}} \approx 1.06\,(4/L_0)\sqrt{\beta_e/0.08}$).

### 5. $D$-Dimensional CIC Particle-Noise Floor and Explicit-PIC Cost-Invariance Identity

For a 2-species thermal Cloud-in-Cell (CIC) PIC plasma with cell size $\Delta x = r_\Delta \lambda_{De}$, $N_{\mathrm{ppc}}$ macroparticles per cell per species, temperature ratio $\Theta = T_i/T_e$, and CIC shape factor $S(\mathbf{k}) = \prod_{j=1}^D \mathrm{sinc}^2(k_j \Delta x/2)$, the 2-species linear fluctuation–dissipation theorem gives
$$\frac{W_{E,\mathrm{noise}}^{(D)}}{n_0 T_e} = \frac{\mathcal{I}_D(r_\Delta, \Theta)}{2 N_{\mathrm{ppc}}}, \qquad \mathcal{I}_D(r_\Delta, \Theta) \equiv \int_{[0,\pi]^D} \frac{d^D q}{\pi^D}\left[\frac{1}{1+k_s^2} + \frac{\Theta k_s^2}{(1+k_s^2)(1+\Theta(1+k_s^2))}\right],$$
with $k_s^2 \equiv (k\lambda_{De})^2/S(\mathbf{k})^2$. For $\Theta = 1.25$: $\mathcal{I}_{1,2,3}(0.5) = (0.2701, 0.0878, 0.0336)$ and $\mathcal{I}_{1,2,3}(1.0) = (0.4376, 0.2000, 0.0953)$.

Using the Winske–Liewer analytical estimate $W_{E,\mathrm{WL}}/(n_0 T_e) = \frac{1}{4}(V_d/v_{te,\mathrm{th}})^2/(1+\tau_{\mathrm{loc}}^2)$ (which Ng et al. Fig. 4 approaches at $\tau_0 \ge 2$), requiring $W_{E,\mathrm{noise}}^{(2)} \le \epsilon_{\mathrm{noise}} W_{E,\mathrm{WL}}$ ($\epsilon_{\mathrm{noise}} = 10\%, \Delta x = \lambda_{De}$) yields $N_{\mathrm{ppc},\min}^{\mathrm{unfilt}}(\tau_0) \propto 1 + \tau_{\mathrm{loc}}^2$, climbing from $388.8$ at $\tau_0 = 1$ to $9871.4$ at $\tau_0 = 8$ and $2.35\times 10^6$ at MRX $\tau_0 = 125$. Restricting the Brillouin-zone integral to the LHDI spectral band $k\rho_{e,\mathrm{th}} \le 3$ ($q \le 3 r_\Delta/\tau_{\mathrm{loc}}$) cancels the $(1+\tau_{\mathrm{loc}}^2)$ growth and caps $N_{\mathrm{ppc},\min}^{\mathrm{band}} \le 853.3$ ($2756\times$ reduction at $\tau_0 = 125$).

For a $D$-dimensional explicit electromagnetic PIC resolving $\Delta x = r_\Delta \lambda_{De}$ and $\Delta t = C_{\mathrm{CFL}}\Delta x/c$ over an ion-scale box $\mathcal{L} d_i$ and duration $\mathcal{T}\Omega_{ci}^{-1}$, $N_{\mathrm{cells}} \propto (\mu\tau^2)^{D/2}$ and $N_t^{\mathrm{EM}} \propto \mu\tau^2$, so total particle-step cost with fixed or band-filtered $N_{\mathrm{ppc}}$ obeys
$$\mathcal{C}_D^{\mathrm{EM,filt}}(\mu, \tau) \propto \mu^{1+D/2}\,\tau^{2+D} = (\mu\tau^2)^{1+D/2}$$
(with unfiltered LHDI noise control adding $\tau^2$ to give $\mu^{5/2}\tau^7$ in 3D). Because $\mathcal{C}_D^{\mathrm{EM,filt}}$ depends strictly on $\mu\tau^2$, any $(\mu, \tau)$ pair satisfying the Debye reconnection-unit power tolerance $\mu\tau^2 \ge (1-\epsilon)\mu_{\mathrm{phys}}\tau_{\mathrm{phys}}^2$ incurs the exact cost fraction
$$\frac{\mathcal{C}_D^{\mathrm{EM,filt}}(\mu, \tau)}{\mathcal{C}_{D,\mathrm{phys}}^{\mathrm{EM,filt}}} = \left(\frac{\mu\tau^2}{\mu_{\mathrm{phys}}\tau_{\mathrm{phys}}^2}\right)^{1+D/2} \ge (1-\epsilon)^{1+D/2} = \begin{cases} 0.8100 & (D=2,\;\epsilon=10\%), \\ 0.7684 & (D=3,\;\epsilon=10\%). \end{cases}$$

## Verification

All analytical identities, dispersion roots, LHDI Table I disagreement audits, $D$-dimensional CIC FDT integrals, stop-time/noise-seeding audits, independently converged 1D3V mobile-ion magnetized/relativistic electrostatic PIC simulations, and separated tolerance/cost tables are verified by `/workspace/submission/PC-006660/verify.py` using Python 3 standard library, `numpy`, and `scipy` only (zero network access, no `numba`, runtime `96.07 s` with 8 stdlib workers, exit code `0`; deterministic per-job RNG yields bit-for-bit identical results regardless of worker count).

Independent numerical convergence is verified in Section 5C on both (i) the deterministic single-mode Buneman benchmark ($L_x=24\,\lambda_{De}, m=1$: errors `0.03%` grid, `1.46%` step, `0.14%` $N_{\mathrm{ppc}}$), (ii) noise-seeded saturated Buneman at the actual operating box $L_x = 256\,\lambda_{De}, \mu = 1836, \tau = 4$ (comparing $\Delta x \in \{1.0, 0.5, 0.25\}$, $\Delta t \in \{0.20, 0.10\}$, $N_{\mathrm{ppc}} \in \{96, 192\}$ and box size $L_x \in \{64, 128, 256, 320\}$, confirming $L_x = 256$ agrees with $L_x = 320$ to `1.9%` in $W_{E,\mathrm{pk}}$), and (iii) noise-seeded mobile-ion Crescent-UH Model 3A at $L_x = 128\,\lambda_{De}, \mu = 1836, \tau = 4$ ($\Delta x \in \{1.0, 0.5, 0.25\}$, $\Delta t \in \{0.10, 0.05\}$ agreeing to `0.10%`, $N_{\mathrm{ppc}} \in \{128, 512\}$ agreeing to `3.0%`).

Verbatim output of `python3 /workspace/submission/PC-006660/verify.py`:

```text
==============================================================================
SECTION 1: BENCHMARK UPSTREAM CONFIGURATIONS & RELATIVISTIC DISTORTION
==============================================================================
Config A [Ng24 MRX LHDI]: beta_e0=0.16, Ti/Te=1.25, tau_phys=125
  At x=a=20 d_e0: n_loc=0.7000, B_loc=1.0526 B0 (Ng24 Fig.4: 0.7, 1.05)
  L_n=4.6665 d_e0, Vd/v_Ae0=0.03665, |Jy|(tau0=2)=0.0128
  Vd/v_thi (mu=1836) = 3.511 (Ng24 p.4 reports ~3.5)
Config B [MMS Magnetopause]:
  Burch2016/Swisdak2018 sheath (11.3 cm^-3, 23 nT): tau_phys=46.88 (Shay24: ~46)
  Burch2016/Swisdak2018 sphere (0.68 cm^-3, 39.1 nT): tau_phys=6.75 (Shay24: ~7)
  Khotyaintsev2020 guide-field EDR (12 cm^-3, 20 nT): tau_phys=55.56
Config C [MMS Magnetotail, Egedal2023]: beta_e=0.0625, Ti/Te=5, tau_phys~11.71 (0.3 cm^-3, 15 nT)

Relativistic electron distortion theta_e = beta_e/(2*tau^2) for Config A (beta_e=0.16):
   tau0 |  theta_e  v_te/c  <gamma>   h_rel |   f_NR  f_rel  boost%
    0.5 |   0.3200   0.800   1.6224  1.9424 |  0.369  0.485  +31.19
    1.0 |   0.0800   0.400   1.1311  1.2111 |  0.622  0.658   +5.81
    2.0 |   0.0200   0.200   1.0307  1.0507 |  0.846  0.852   +0.69
    4.0 |   0.0050   0.100   1.0075  1.0125 |  0.954  0.954   +0.06
    8.0 |   0.0013   0.050   1.0019  1.0031 |  0.988  0.988   +0.00
   46.0 |   0.0000   0.009   1.0001  1.0001 |  1.000  1.000   +0.00

==============================================================================
SECTION 2: EXACT SCALE IDENTITIES & LITERATURE EXHAUST SCALING INVERSIONS
==============================================================================
Physical ref (mu=1836.15, tau=46): S_lope=0.4950, R_Hall=0.1582, v_iout/vAi=0.99973, dPzz=0.2459, M_Te=0.0207
       mu |  S_lope    err% |  R_Hall    err% |    dPzz    err% |    M_Te    err% |   v_i%
    25.00 |  0.3568  -27.91 |  0.1998  +26.29 |  0.4242  +72.48 |  0.0362  +74.81 |  -1.92
    64.00 |  0.3990  -19.39 |  0.1925  +21.69 |  0.3622  +47.27 |  0.0320  +54.71 |  -0.75
   100.00 |  0.4161  -15.93 |  0.1880  +18.83 |  0.3391  +37.88 |  0.0302  +45.98 |  -0.47
   200.00 |  0.4397  -11.17 |  0.1805  +14.10 |  0.3092  +25.72 |  0.0276  +33.41 |  -0.22
   400.00 |  0.4599   -7.08 |  0.1730   +9.37 |  0.2850  +15.87 |  0.0252  +21.91 |  -0.10
   800.00 |  0.4773   -3.57 |  0.1659   +4.88 |  0.2652   +7.81 |  0.0231  +11.41 |  -0.04
  1836.15 |  0.4950   +0.00 |  0.1582   +0.00 |  0.2459   +0.00 |  0.0207   +0.00 |  +0.00

[Exact identities] Ion Alfvenic outflow v_iout/v_Ai: mu_min(2%)=23.9, mu_min(5%)=9.2 (at tau>=1)
Tol 10% [Exact]: mu_min(u_e/v_Ai)=1487, tau_min(jet a=0.5)=1.03, tau_min(jet a=0.8)=1.65, tau_min(MJ-th tail)=0.71, tau_min(MJ-th MP)=1.39
Tol 10% [Lit. inv.]: mu_min(S_lope)=241.5, mu_min(R_Hall)=363.9, mu_min(dPzz)=653.7 [Liu22]; mu_min(M_Te)=882.1 [Shay14 tentative]
Tol 20% [Exact]: mu_min(u_e/v_Ai)=1175, tau_min(jet a=0.5)=0.67, tau_min(jet a=0.8)=1.07, tau_min(MJ-th tail)=0.51, tau_min(MJ-th MP)=1.01
Tol 20% [Lit. inv.]: mu_min(S_lope)=59.4, mu_min(R_Hall)=83.7, mu_min(dPzz)=294.0 [Liu22]; mu_min(M_Te)=451.7 [Shay14 tentative]

[Literature regime boundary] Egedal et al. (2023) CGL trapping mu_CGL = beta_e^(-2):
  MMS sheath     (beta_e=0.2400): mu_CGL =   17.4 (Egedal23 VPIC laminar EDR threshold: mu>=400 at tau0=2)
  Ng24 MRX       (beta_e=0.1600): mu_CGL =   39.1 (Egedal23 VPIC laminar EDR threshold: mu>=400 at tau0=2)
  Khot20 EDR     (beta_e=0.0800): mu_CGL =  156.2 (Egedal23 VPIC laminar EDR threshold: mu>=400 at tau0=2)
  Egedal23 tail  (beta_e=0.0625): mu_CGL =  256.0 (Egedal23 VPIC laminar EDR threshold: mu>=400 at tau0=2)

==============================================================================
SECTION 3: 1D LOCAL EM + GRAD-B KINETIC LHDI DISPERSION & AUDIT VS NG24 TABLE I
==============================================================================
Local regime diagnostics at x=a=20 d_e0 (unmagnetized-ion QL requires gamma/Oci_loc >> 1, Vd/v_thi >= 1):
  mu= 100: Vd/v_thi=0.819, L_n/rho_i=1.553, gam/Oci_loc(tau0=0.5..8)=0.20..0.63, QL |dn/n|(tau0=8)=0.077
  mu= 400: Vd/v_thi=1.639, L_n/rho_i=0.777, gam/Oci_loc(tau0=0.5..8)=1.37..4.67, QL |dn/n|(tau0=8)=0.054
  mu=1836: Vd/v_thi=3.511, L_n/rho_i=0.363, gam/Oci_loc(tau0=0.5..8)=8.08..28.64, QL |dn/n|(tau0=8)=0.028

1D Local QL + Winske-Liewer Model vs Ng et al. (2024) Table I (reporting full disagreement):
    mu tau0 |  kM*re gm/Oci Im(zZ)/kM |  Drg_NR Drg_Rel Ng24_T1 |  r_NR r_Rel
   100  0.5 |  0.325   0.20     1.027 |  0.0028  0.0053  0.0033 |  0.85  1.62
   100  1.0 |  0.525   0.35     0.670 |  0.0052  0.0061  0.0041 |  1.26  1.49
   100  2.0 |  0.705   0.51     0.530 |  0.0076  0.0078  0.0033 |  2.30  2.38
   100  4.0 |  0.801   0.60     0.480 |  0.0087  0.0088  0.0041 |  2.13  2.15
   100  8.0 |  0.836   0.63     0.466 |  0.0091  0.0091  0.0042 |  2.16  2.17
   400  0.5 |  0.339   1.37     1.383 |  0.0075  0.0142  0.0090 |  0.84  1.58
   400  1.0 |  0.549   2.42     0.873 |  0.0135  0.0159  0.0089 |  1.52  1.78
   400  2.0 |  0.748   3.59     0.661 |  0.0189  0.0196  0.0130 |  1.46  1.50
   400  4.0 |  0.874   4.37     0.580 |  0.0211  0.0212  0.0130 |  1.62  1.63
   400  8.0 |  0.928   4.67     0.553 |  0.0216  0.0216  0.0160 |  1.35  1.35
  1836  0.5 |  0.349   8.08     1.185 |  0.0138  0.0254  0.0340 |  0.41  0.75
  1836  1.0 |  0.566  14.27     0.704 |  0.0234  0.0271  0.0440 |  0.53  0.62
  1836  2.0 |  0.777  21.40     0.491 |  0.0301  0.0310  0.0380 |  0.79  0.82
  1836  4.0 |  0.923  26.45     0.403 |  0.0314  0.0316  0.0300 |  1.05  1.05
  1836  8.0 |  0.994  28.64     0.371 |  0.0310  0.0311  0.0310 |  1.00  1.00
  DISAGREEMENT SUMMARY:
    Model/data ratio range: NR = [0.41, 2.30], Rel-h = [0.62, 2.38]
    At mu=1836 (tau0=0.5..8): Ng24 peaks at tau0=1 (0.044) then falls to 0.030-0.031;
      NR model rises 0.0138->0.0234->0.0301->0.0314->0.0310 (misses tau0=1 peak);
      Rel-h model rises 0.0254->0.0271->0.0310->0.0316->0.0311 (also misses tau0=1 peak).
    Conclusion: 1D local QL + Winske-Liewer DOES NOT reproduce Ng24 Table I across (mu, tau0);
      WL/QL drag and power tolerances are therefore labeled UNVALIDATED MODEL ESTIMATES.

Physical MRX ref (1836.15, 125) [1D local linear dispersion]:
  kM*re=1.0267, gam/Oci0=31.12 | [Unvalidated WL/QL]: dE=1.1687, P_E=1.3659, drag=0.03069
  Tol 10% [Linear dispersion]: tau_min(kM=4.02, gam/Oci=4.13), mu_min(kM=296.7)
  Tol 10% [Unvalidated WL/QL]: tau_min(P_WL=3.77), mu_min(P_WL=1652.5, drag_QL=941.6)
  Tol 20% [Linear dispersion]: tau_min(kM=2.38, gam/Oci=2.59), mu_min(kM=61.3)
  Tol 20% [Unvalidated WL/QL]: tau_min(P_WL=2.52), mu_min(P_WL=1468.9, drag_QL=568.6)
  [Section 3 runtime: 0.95 s]

==============================================================================
SECTION 4: KINETIC DEBYE-SCALE DISPERSION (CRESCENT-UH & REL. BUNEMAN)
==============================================================================
4A. Crescent-Beam Upper-Hybrid / Bernstein Linear Dispersion (f_b=0.15, v_b=4.5, v_tb=0.5):
     tau | w_uh/wpe  kM*lDe  wr/wpe  gam/wpe gam_err% | N_e(pi*tau/2)
     0.5 |   2.2361  0.6136  2.1682  0.10265   -55.33 |         0.081
     1.0 |   1.4142  0.3703  1.2382  0.18153   -21.00 |         0.285
     1.5 |   1.2019  0.2845  0.9324  0.19765   -13.99 |         0.466
     2.0 |   1.1180  0.2366  0.7740  0.19051   -17.10 |         0.598
     3.0 |   1.0541  0.2628  0.8571  0.20485   -10.86 |         0.965
     4.0 |   1.0308  0.2699  0.8767  0.21309    -7.27 |         1.339
     8.0 |   1.0078  0.2765  0.8924  0.22483    -2.16 |         2.825
    16.0 |   1.0020  0.2749  0.8876  0.22851    -0.56 |         5.743
    46.0 |   1.0002  0.2745  0.8861  0.22979    +0.00 |        16.604
  Linear dispersion 10% convergence threshold in gam/wpe: tau_min = 3.47

4B. Relativistic Parallel Buneman Dispersion: Group Velocity v_g & Geometric Cutoff (beta_e=0.08):
    mu  tau |  gam0  gam/wpe kM*lDe  lamM lam_min | vg/vte vg/u_eff | N_e(wp,12de)
    25  0.5 | 1.887  0.12462 0.2527  24.9    14.6 |  0.991    0.468 |         3.77
    25  1.0 | 1.281  0.15612 0.2739  22.9    13.9 |  1.214    0.389 |         7.71
    25  2.0 | 1.077  0.16615 0.2916  21.5    12.8 |  1.275    0.343 |        15.64
    25  4.0 | 1.020  0.16778 0.2982  21.1    12.5 |  1.281    0.327 |        31.43
    25 46.0 | 1.000  0.16810 0.3007  20.9    12.3 |  1.282    0.321 |       361.94
   100  0.5 | 1.887  0.08828 0.2156  29.1    19.5 |  0.879    0.414 |         3.01
   100  1.0 | 1.281  0.10850 0.2529  24.8    16.8 |  1.097    0.351 |         5.94
   100  2.0 | 1.077  0.11464 0.2775  22.6    15.0 |  1.140    0.307 |        12.07
   100  4.0 | 1.020  0.11527 0.2864  21.9    14.3 |  1.135    0.289 |        24.38
   100 46.0 | 1.000  0.11526 0.2897  21.7    14.2 |  1.130    0.283 |       281.48
   400  0.5 | 1.887  0.05962 0.1992  31.5    23.5 |  0.806    0.380 |         2.22
   400  1.0 | 1.281  0.07245 0.2434  25.8    19.2 |  1.022    0.327 |         4.25
   400  2.0 | 1.077  0.07604 0.2713  23.2    16.3 |  1.051    0.283 |         8.68
   400  4.0 | 1.020  0.07604 0.2814  22.3    15.5 |  1.033    0.263 |        17.66
   400 46.0 | 1.000  0.07582 0.2851  22.0    15.1 |  1.022    0.256 |       204.72
  1836  0.5 | 1.887  0.03760 0.1917  32.8    27.1 |  0.754    0.356 |         1.50
  1836  1.0 | 1.281  0.04532 0.2391  26.3    22.1 |  0.970    0.311 |         2.80
  1836  2.0 | 1.077  0.04715 0.2687  23.4    17.2 |  0.982    0.264 |         5.76
  1836  4.0 | 1.020  0.04672 0.2795  22.5    16.3 |  0.946    0.241 |        11.85
  1836 46.0 | 1.000  0.04638 0.2836  22.2    15.8 |  0.927    0.232 |       138.13
  Exact wave-packet group velocity at (1836, tau=4): v_g/u_eff = 0.241 (4.1x slower than u_eff => N_e_wp = 11.85 vs old 2.86 for L_EDR=12 d_e)
  Exact geometric wavelength cutoff (L_EDR = 4 d_e = 20*tau lDe < lam_min) at mu=1836: tau_geom = 1.064
  [Section 4 runtime: 0.65 s]

==============================================================================
SECTION 5: CONVERGED 1D3V ES-PIC BENCHMARKS & PIC NOISE FLOOR (workers=8)
==============================================================================
5A. 1D/2D/3D Exact CIC Thermal Noise Integrals I_D(r_Delta, Ti/Te=1.25):
  dx/lDe=0.5: I_1=0.2701, I_2=0.0878, I_3=0.0336
  dx/lDe=1.0: I_1=0.4376, I_2=0.2000, I_3=0.0953

1D Neutral-Pair Thermal PIC vs Exact 2-Species FDT (dx=0.5 lDe, dt=0.125, Ti/Te=1.25):
  Nppc=  50: PIC=0.002310, Exact_FDT=0.002622, ratio=0.8810
  Nppc= 200: PIC=0.000673, Exact_FDT=0.000655, ratio=1.0271
  Nppc= 800: PIC=0.000155, Exact_FDT=0.000164, ratio=0.9481

2D LHDI Minimum N_ppc (eps_noise=10%, dx=lDe, Config A, using Winske-Liewer saturation estimate):
   tau0 tau_loc |   WE_WL/nTe |  Nppc_unfilt  Nppc_band3
    0.5   0.397 |   3.624e-03 |        275.9       275.9
    1.0   0.795 |   2.572e-03 |        388.8       388.1
    2.0   1.590 |   1.190e-03 |        840.3       610.7
    4.0   3.179 |   3.778e-04 |       2646.5       772.7
    8.0   6.359 |   1.013e-04 |       9871.4       832.2
   46.0  36.563 |   3.137e-06 |     318733.3       852.7
  125.0  99.355 |   4.251e-07 |    2352074.7       853.3

5B. Audit of Withdrawn Stop-Time & Noise-Seeding Artifacts (proving why both are withdrawn):
  [Audit 1] Buneman mu=1836, tau=4 (Lx=64 lDe, seeds 7,17,27): truncated t<=61.2 vs saturated t<=250
    Nppc=  64: WE(t<=61.2)=0.01854 (range 0.00595..0.02902) | WE(t<=250)=0.9723+/-0.0555
    Nppc= 128: WE(t<=61.2)=0.00912 (range 0.00312..0.01574) | WE(t<=250)=0.7481+/-0.2042
    Nppc= 512: WE(t<=61.2)=0.00321 (range 0.00168..0.00438) | WE(t<=250)=0.6239+/-0.0287
  [Audit 2] Magnetized-beam Crescent Model 3B (Lx=64, seeds 11,22,33): Nppc collapse at t<=pi*tau/2 vs t<=64
    tau=16.0 Nppc=  64: WE(t<=25.1)=0.00975+/-0.00373 | WE(t<=64)=0.02147+/-0.00764
    tau=16.0 Nppc= 128: WE(t<=25.1)=0.00406+/-0.00190 | WE(t<=64)=0.02564+/-0.00257
    tau=16.0 Nppc= 512: WE(t<=25.1)=0.00108+/-0.00025 | WE(t<=64)=0.04502+/-0.01119
    tau=32.0 Nppc=  64: WE(t<=34.0)=0.04247+/-0.00622 | WE(t<=64)=0.04247+/-0.00622
    tau=32.0 Nppc= 128: WE(t<=34.0)=0.03810+/-0.00800 | WE(t<=64)=0.03810+/-0.00800
    tau=32.0 Nppc= 512: WE(t<=34.0)=0.02318+/-0.00496 | WE(t<=64)=0.02385+/-0.00408

5C. Independent Numerical Convergence (grid dx, step dt, particle count Nppc, box Lx):
  [5C-1] Deterministic single-mode Buneman (mu=100, Lx=24 lDe, m=1, seed_amp=0.15):
    dx=1.0:1.5545, dx=0.5:1.4511, dx=0.25:1.4507 (err=0.03%)
    dt=0.25:1.4271, dt=0.125:1.4511, dt=0.0625:1.4303 (err=1.46%)
    Np=64:1.5018, Np=128:1.4511, Np=512:1.4491 (err=0.14%)
  [5C-2] Noise-seeded saturated Buneman at operating Lx=256 lDe (mu=1836, tau=4, t_end=290, 3 seeds):
    dx=1.0              : WE_pk=0.4905+/-0.0619 | WE_post60=0.3445+/-0.0502
    base(0.5,0.20,96)   : WE_pk=0.5284+/-0.0354 | WE_post60=0.3851+/-0.0509
    dx=0.25             : WE_pk=0.5035+/-0.0236 | WE_post60=0.3740+/-0.0483
    dt=0.10             : WE_pk=0.5316+/-0.0636 | WE_post60=0.3091+/-0.0530
    Nppc=192            : WE_pk=0.4711+/-0.0610 | WE_post60=0.3489+/-0.0711
  [5C-3] Noise-seeded mobile-ion Crescent-UH 3A (mu=1836, tau=4, Lx=128 lDe, t_end=44, 3 seeds):
    dx=1.0              : WE_pk=0.05442+/-0.00668
    base(0.5,0.10,128)  : WE_pk=0.05241+/-0.00320
    dx=0.25             : WE_pk=0.05703+/-0.00343
    dt=0.05             : WE_pk=0.05236+/-0.00325
    Nppc=512            : WE_pk=0.05087+/-0.00312
  [5C-4] Buneman box-size convergence to multi-mode continuum (mu=1836, tau=46, Nppc=96, 4 seeds):
    Lx= 64.0 lDe: WE_pk=0.8029+/-0.1356 | WE_post60=0.4980+/-0.1304
    Lx=128.0 lDe: WE_pk=0.6563+/-0.1183 | WE_post60=0.4621+/-0.0880
    Lx=256.0 lDe: WE_pk=0.5456+/-0.0173 | WE_post60=0.3528+/-0.0291
    Lx=320.0 lDe: WE_pk=0.5564+/-0.0845 | WE_post60=0.4270+/-0.0573

5D. Converged Mobile-Ion Crescent-UH Model 3A (Lx=128 lDe, dx=0.5, dt=0.10, Nppc=128, 6 seeds):
  [Dense tau scan at mu=1836]:
    tau |   WE_pk mean +/- std |    err% paired_std% |  t_pk
    0.5 |  0.07876 +/- 0.00724 |  +13.75       14.41 | 163.0
    1.0 |  0.08705 +/- 0.00906 |  +25.74       13.82 |  47.3
    1.5 |  0.08767 +/- 0.00760 |  +26.63       14.02 |  30.1
    2.0 |  0.06659 +/- 0.00794 |   -3.82        6.69 |  37.2
    3.0 |  0.04853 +/- 0.00333 |  -29.90        6.87 |  29.4
    4.0 |  0.05253 +/- 0.00350 |  -24.13        9.63 |  22.3
    6.0 |  0.05705 +/- 0.00598 |  -17.60        4.37 |  21.2
    8.0 |  0.05653 +/- 0.00674 |  -18.35        3.53 |  20.9
   10.0 |  0.05979 +/- 0.00759 |  -13.63        3.62 |  20.9
   12.0 |  0.06224 +/- 0.00681 |  -10.10        3.02 |  21.0
   14.0 |  0.06357 +/- 0.00528 |   -8.18        3.45 |  20.9
   16.0 |  0.06477 +/- 0.00557 |   -6.44        4.23 |  21.1
   24.0 |  0.06619 +/- 0.00481 |   -4.39        3.54 |  21.3
   32.0 |  0.06710 +/- 0.00496 |   -3.08        2.89 |  21.2
   46.0 |  0.06923 +/- 0.00643 |   +0.00        0.00 |  21.6
  [Explicit mobile-ion mass-ratio scan at tau=4.0 and tau=46.0]:
    tau= 4.0: mu=25: 0.05454 (+3.83%) | mu=100: 0.05286 (+0.63%) | mu=400: 0.05267 (+0.27%) | mu=1836: 0.05253 (+0.00%)
    tau=46.0: mu=25: 0.07140 (+3.13%) | mu=100: 0.06962 (+0.56%) | mu=400: 0.06917 (-0.09%) | mu=1836: 0.06923 (+0.00%)

5E. Converged Saturated Relativistic Parallel Buneman PIC (dx=0.5, dt=0.20, Nppc=96, 4 seeds, t_end >> t_sat):
  [5E-1] Continuum relativistic tau-scan (mu=1836, Lx=256 lDe):
    tau |   WE_pk mean +/- std    err% |  WE_post60    err% |  t_pk | P/(B0vA0)^2
    0.5 |   0.2303 +/-  0.0070  -57.79 |     0.1513  -57.11 | 354.2 |    8.46e+00
    1.0 |   0.3517 +/-  0.0283  -35.53 |     0.2658  -24.66 | 205.8 |    5.17e+01
    1.5 |   0.5022 +/-  0.0558   -7.95 |     0.2998  -15.01 | 140.8 |    1.66e+02
    2.0 |   0.4990 +/-  0.0819   -8.54 |     0.3016  -14.52 | 139.0 |    2.93e+02
    4.0 |   0.5351 +/-  0.0327   -1.91 |     0.3862   +9.47 | 172.6 |    1.26e+03
    8.0 |   0.5233 +/-  0.0356   -4.09 |     0.3496   -0.91 | 165.6 |    4.92e+03
   46.0 |   0.5456 +/-  0.0173   +0.00 |     0.3528   +0.00 | 194.0 |    1.70e+05

  [5E-2] Continuum mass-ratio scan (tau=46, Lx=256 lDe; fitted WE_pk ~ mu^(-0.107) for mu>=100):
     mu |   WE_pk mean +/- std    err% |  WE_post60 |  t_pk | P/(B0vA0)^2
     25 |   0.6576 +/-  0.0418  +20.53 |     0.2795 |  39.2 |    2.78e+03
    100 |   0.7383 +/-  0.0141  +35.33 |     0.4870 |  65.4 |    1.25e+04
    400 |   0.7210 +/-  0.0526  +32.16 |     0.5014 | 113.0 |    4.88e+04
    800 |   0.6614 +/-  0.0540  +21.23 |     0.4439 | 166.4 |    8.96e+04
   1200 |   0.6253 +/-  0.0620  +14.62 |     0.3906 | 149.6 |    1.27e+05
   1500 |   0.5434 +/-  0.0230   -0.39 |     0.3771 | 195.6 |    1.38e+05
   1836 |   0.5456 +/-  0.0173   +0.00 |     0.3528 | 194.0 |    1.70e+05

  [5E-3] Finite-EDR geometric cutoff & continuum scan (L_EDR = 4 d_e => Lx=min(20*tau,256) lDe, mu=1836):
    tau    Lx |   WE_pk mean +/- std    err% |  WE_post60 |  t_pk
   0.50  10.0 |   0.0036 +/-  0.0009  -99.34 |     0.0015 | 203.6
   1.00  20.0 |   0.0208 +/-  0.0220  -96.18 |     0.0177 | 314.0
   1.25  25.0 |   0.9834 +/-  0.0327  +80.26 |     0.4143 | 390.4
   1.50  30.0 |   1.2844 +/-  0.0661 +135.43 |     0.5236 | 209.8
   2.00  40.0 |   1.1747 +/-  0.3563 +115.33 |     0.5164 | 309.8
   3.00  60.0 |   0.8632 +/-  0.0313  +58.23 |     0.5301 | 241.2
   4.00  80.0 |   0.7911 +/-  0.0144  +45.02 |     0.4856 | 209.8
   6.00 120.0 |   0.6582 +/-  0.0555  +20.66 |     0.3837 | 187.4
   8.00 160.0 |   0.5941 +/-  0.0706   +8.89 |     0.3522 | 190.0
  10.00 200.0 |   0.5923 +/-  0.0588   +8.57 |     0.3343 | 194.2
  12.00 240.0 |   0.5632 +/-  0.0732   +3.23 |     0.3342 | 159.4
  46.00 256.0 |   0.5456 +/-  0.0173   +0.00 |     0.3528 | 194.0
  [Section 5 runtime: 94.46 s]

==============================================================================
SECTION 6: SEPARATED 2D (mu, tau) TOLERANCE TABLES & 3D EXPLICIT-PIC COST
==============================================================================
TABLE 1: THRESHOLDS DETERMINED DIRECTLY BY THIS WORK (EXACT IDENTITIES, DISPERSION, CONVERGED PIC)
  Observable & Scope (Tol)                   |        mu_min |    tau_min | Method / Provenance           
  Ion outflow v_i/v_Ai (2%, tau>=1)          |          23.9 | 1.00 (fix) | Exact relativistic identity   
  Thermal electron <gamma>-1 (10%, MP)       |   N/A (indep) |       1.39 | Exact Maxwell-Juttner         
  Laminar jet u_e/v_Ae0 (10%, a_e=0.8)       |   N/A (indep) |       1.65 | Exact Lorentz factor          
  Ion-norm jet u_e/v_Ai0 (10%)               |          1487 |   N/A (NR) | Exact scale ratio sqrt(mu)    
  LHDI linear kM*re, gam/Oci (10%, MRX)      |         296.7 |       4.13 | 1D EM+gradB linear disp.      
  Crescent-UH linear gam/wpe (10%)           |  N/A (e-only) |       3.47 | Mag-core linear disp.         
  Crescent-UH 3A W_E/W_B0 (20%, mobile i)    | <=25 (tested) |        6.0 | Converged 1D3V PIC (grid)     
  Crescent-UH 3A W_E/W_B0 (10%, mobile i)    | <=25 (tested) |       14.0 | Converged 1D3V PIC (grid)     
  Buneman continuum W_E/W_B0 (20%)           |          1200 |        1.5 | Converged 1D3V PIC (Lx=256)   
  Buneman continuum W_E/W_B0 (10%)           |          1500 |        4.0 | Converged 1D3V PIC (Lx=256)   
  Buneman L_EDR=4de W_E/W_B0 (10%, mu=1836)  | 1836 (tested) |        8.0 | Converged PIC (cut<=1.06)     
  Debye <dE^2>/(BvA)^2 (10%, mu=1836)        |        1836.2 |      43.64 | Exact identity mu*tau^2       
  Debye <dE^2>/(BvA)^2 (10%, tau=46)         |        1652.5 |      46.00 | Exact identity mu*tau^2       

TABLE 2: LITERATURE-DERIVED THRESHOLDS, INVERSIONS OF CITED SCALINGS & UNVALIDATED MODEL ESTIMATES
  Observable & Scope (Tol)                   |        mu_min |    tau_min | Source / Validation Status        
  Ion exhaust S_lope, R_Hall (20%)           |          83.7 |        N/A | Inversion of Liu et al. (2022)    
  Ion exhaust S_lope, R_Hall (10%)           |         363.9 |        N/A | Inversion of Liu et al. (2022)    
  X-line pressure drop dPzz (10%)            |         653.7 |        N/A | Inversion of Liu et al. (2022)    
  Exhaust heating M_Te (10%)                 |         882.1 |        N/A | Inversion of Shay14 (tentative)   
  Laminar EDR CGL/structure (tail, tau0=2)   |    400 (lit.) |  2 (fixed) | Literature: Egedal et al. (2023)  
  LHDI drag D_anom [UNVALIDATED] (10%)       |         941.6 |       4.02 | UNVALIDATED 1D QL+WL (fails Ng24) 
  LHDI WL power P_E [UNVALIDATED] (10%)      |        1652.5 |       3.77 | UNVALIDATED cold WL ansatz        

3D Explicit-EM-PIC Cost Ratio C_3D/C_phys (MMS MP ref mu=1836.15, tau=46):
  Ion outflow (2%, mu=23.9, tau=1.0)                       | filt= 9.42e-14 | unfilt= 4.45e-17
  Ion exhaust R_Hall [Liu22] (10%, mu=363.9, tau=1.39)     | filt= 4.40e-10 | unfilt= 4.02e-13
  LHDI linear disp. (10%, mu=296.7, tau=4.13)              | filt= 6.14e-08 | unfilt= 4.95e-10
  Crescent-UH 3A W_E/W_B0 (10%, mu=25, tau=14.0)           | filt= 5.65e-08 | unfilt= 5.23e-09
  Buneman continuum W_E/W_B0 (10%, mu=1500, tau=4.0)       | filt= 3.00e-06 | unfilt= 2.27e-08
  Buneman L_EDR=4de W_E/W_B0 (10%, mu=1836, tau=8.0)       | filt= 1.59e-04 | unfilt= 4.81e-06
  Debye <dE^2>/(BvA)^2 (10%, mu=1836, tau=43.64)           | filt= 7.68e-01 | unfilt= 6.92e-01
  Debye <dE^2>/(BvA)^2 (10%, mu=1652.5, tau=46.0)          | filt= 7.68e-01 | unfilt= 7.68e-01

Exact Explicit-EM-PIC Cost-Invariance Identity along mu*tau^2 = (1-eps)*mu_phys*tau_phys^2 (eps=10%):
  2D filtered: C_2D/C_phys = (1-eps)^2   = 0.8100
  3D filtered: C_3D/C_phys = (1-eps)^2.5 = 0.7684

ALL CHECKS PASSED.
Total verification runtime: 96.07 s
```

## Sources

All sources listed below were directly downloaded and opened during this work (note: the problem catalog's link `10.1007/s11214-025-01197-z` resolves to Norgren et al. 2025 while Nakamura et al. `arXiv:2407.09670` carries published DOI `10.1007/s11214-025-01143-z`; the publisher host for Arshad, Chen & Tóth 2026, `10.1029/2026JA035547`, presented an anti-bot challenge and its full PDF was therefore neither accessed nor relied upon for any quantitative number):

1. R. Nakamura et al., *Outstanding questions and future research of magnetic reconnection*, Space Sci. Rev. **221**, 17 (2025), `https://arxiv.org/abs/2407.09670` (DOI: `10.1007/s11214-025-01143-z`).
2. C. Norgren et al., *Electron and Ion Dynamics in Reconnection Diffusion Regions*, Space Sci. Rev. **221**, 73 (2025), `https://doi.org/10.1007/s11214-025-01197-z`.
3. J. Ng, J. Yoo, L.-J. Chen, N. Bessho, and H. Ji, *Kinetic simulations underestimate the effects of waves during magnetic reconnection*, Phys. Rev. Research **6**, L042072 (2024), `https://w3.pppl.gov/~hji/paper/Ng24.pdf` (DOI: `10.1103/PhysRevResearch.6.L042072`).
4. K. Akutagawa, S. Imada, and M. Shoda, *Influence of kinetic effects in large-scale magnetic reconnection with multi-hierarchy simulation code KAMMUY*, PASJ (2025), `https://arxiv.org/abs/2510.14521`.
5. M. A. Shay et al., *Simulation Models for Exploring Magnetic Reconnection*, Space Sci. Rev. (2024), `https://arxiv.org/abs/2406.05901`.
6. D. B. Graham et al., *The Role of Kinetic Instabilities and Waves in Collisionless Magnetic Reconnection*, Space Sci. Rev. **221**, 20 (2025), `https://doi.org/10.1007/s11214-024-01133-7`.
7. Yu. V. Khotyaintsev et al., *Electron Heating by Debye-Scale Turbulence in Guide-Field Reconnection*, Phys. Rev. Lett. **124**, 045101 (2020), `https://arxiv.org/abs/1908.09724` (DOI: `10.1103/PhysRevLett.124.045101`).
8. J. Egedal, H. Gurram, S. Greess, W. Daughton, and A. Le, *The Force Balance of Electrons During Kinetic Anti-parallel Magnetic Reconnection*, Phys. Plasmas **30**, 062106 (2023), `https://arxiv.org/abs/2211.16734` (DOI: `10.1063/5.0130417`).
9. Y.-H. Liu, P. Cassak, X. Li, M. Hesse, S.-C. Lin, and K. Genestreti, *First-Principles Theory of the Rate of Magnetic Reconnection in Magnetospheric and Solar Plasmas*, Commun. Phys. **5**, 97 (2022), `https://arxiv.org/abs/2203.14268` (DOI: `10.1038/s42005-022-00854-x`).
10. M. A. Shay, C. C. Haggerty, T. D. Phan, J. F. Drake, P. A. Cassak, P. Wu, M. Oieroset, M. Swisdak, and K. Malakit, *Electron Heating During Magnetic Reconnection: A Simulation Scaling Study*, Phys. Plasmas **21**, 122902 (2014), `https://arxiv.org/abs/1410.1206` (DOI: `10.1063/1.4904203`).
11. OpenRSI Physics Commons Issue #14675 (accepted AI-checked submission for PC-6660 by Qingyun Qian, 2026-12-30), `https://github.com/OpenRSI-Foundation/physics-commons/issues/14675`.

## Comparison with known results

- **Versus Physics Commons Issue #14675 (accepted earlier submission for PC-6660, Qingyun Qian, 2026-12-30):** Issue #14675 (`https://github.com/OpenRSI-Foundation/physics-commons/issues/14675`) presents a four-class convergence framework supported by a 116-run C++17 PIC campaign spanning global 2D3V GEM reconnection ($\mu \le 100, \tau \le 8$), 2D3V LHDI layers ($\mu \le 1836$), and 1D3V EDR streaming turbulence ($\mu \le 1836, \tau \le 50$). Our independent Python/NumPy/SciPy analysis agrees quantitatively on the exact electric-field normalization bridge ($\langle\delta E^2\rangle/(B_0 v_{A0})^2 = \beta_e \mu\tau^2 W_E/(nT_e)$), on the $N_{\mathrm{ppc}}/(1+\tau^2)$ unfiltered LHDI signal-to-noise wall, and on the finite-$L_{\mathrm{EDR}} = 4\,d_e$ Buneman geometric cutoff below $\tau \sim 1.1$, intermediate few-mode box-resonance overshoot at $\tau \approx 1.25\text{--}6$, and continuum recovery at $\tau \ge 8\text{--}12$. Beyond #14675, our work (i) adds mobile-ion magnetized-core crescent-beam upper-hybrid/Bernstein dispersion and nonlinear 1D3V PIC convergence ($\tau \ge 14.0$ at $10\%$, $\mu$-insensitive down to $\mu = 25$), (ii) audits 1D local EM + $\nabla B$ quasilinear LHDI theory directly against all 15 entries of Ng et al. (2024) Table I and diagnoses the exact physical breakdown regimes ($\gamma/\Omega_{ci} < 1$ at $\mu=100$; cold Winske–Liewer shortfall at $\mu=1836, \tau_0 \le 1$), (iii) derives the $D$-dimensional 2-species CIC FDT noise integral and $k\rho_e$-band-filtering collapse ($2756\times$ reduction at MRX $\tau_0 = 125$), and (iv) proves the exact explicit-EM-PIC cost-invariance identity $\mathcal{C}_D^{\mathrm{EM,filt}}/\mathcal{C}_{D,\mathrm{phys}}^{\mathrm{EM,filt}} = (1-\epsilon)^{1+D/2}$ along the reconnection-unit Debye power boundary. Conversely, #14675 includes global 2D3V GEM and 2D3V nonlinear LHDI PIC runs that our 1D3V local ES-PIC and 1D linear dispersion suite does not perform.
- **Versus Ng et al. (2024, `Ng24.pdf`):** Ng et al. showed via 15 2D isolated LHDI PIC runs ($\mu \in \{100, 400, 1836\} \times \tau_0 \in \{0.5, 1, 2, 4, 8\}$) that reduced $\mu$ underestimates LHDI electric fields ($\propto \mu^{0.56}$) and anomalous drag by an order of magnitude, while noting no clear $\tau_0$-trend across $\mu$ (rising at $\mu=400$, peaking at $\tau_0=1$ then falling at $\mu=1836$) and empirically raising $N_{\mathrm{ppc}}$ from $400$ to $3200$ at $\tau_0 = 8$. Our Section 3 solves the finite-$\beta$ EM + $\nabla B$ linear dispersion relation to quantify linear convergence ($\tau_0 \ge 4.13$, $\mu \ge 296.7$) and demonstrates quantitatively why 1D local unmagnetized-ion QL + cold Winske–Liewer theory fails to reproduce Table I (ratios `0.41–2.30`, missing the $\mu=1836, \tau_0=1$ peak due to $\gamma/\Omega_{ci} < 1$ at $\mu=100$ and elevated low-$\tau_0$ $\delta E_{\mathrm{rms}}$ in Fig. 4). Our Section 5A CIC FDT scaling $N_{\mathrm{ppc},\min}^{\mathrm{unfilt}} \propto (1+\tau_{\mathrm{loc}}^2)$ explains Ng et al.'s need to increase $N_{\mathrm{ppc}}$ at $\tau_0 = 8$ and shows $k\rho_e \le 3$ band filtering caps $N_{\mathrm{ppc},\min} \le 853$.
- **Versus Nakamura et al. (2025, `2407.09670`), Norgren et al. (2025, `10.1007/s11214-025-01197-z`), and Graham et al. (2025, `10.1007/s11214-024-01133-7`):** These reviews note that laminar reconnection rates and crescent VDFs are insensitive to moderate reductions in $(\mu, \tau)$ while flagging Debye-scale Buneman and upper-hybrid turbulence as sensitive to $d_e/\lambda_{De}$ (i.e. $\tau$). Our converged mobile-ion 1D3V PIC runs supply explicit quantitative thresholds for both mechanisms: $\tau \ge 14.0$ ($\mu \le 25$) for meandering crescent-UH $W_E/W_{B0}$, $\tau \ge 4.0$ and $\mu \ge 1500$ for continuum Buneman $W_E/W_{B0}$, $\tau \ge 8.0$ (with cutoff $\tau \le 1.06$) for finite-$L_{\mathrm{EDR}} = 4\,d_e$ Buneman $W_E/W_{B0}$, and the non-saturating $\mu\tau^2$ requirement for reconnection-unit Debye power.
- **Versus Liu et al. (2022, `2203.14268`), Egedal et al. (2023, `2211.16734`), and Shay et al. (2014, `1410.1206`):** We invert the Liu et al. and Shay et al. scaling formulas into explicit $10\%$ and $20\%$ $\mu$-thresholds and report Egedal et al.'s $\mu \ge \beta_{e\infty}^{-2}$ and $\mu \ge 400$ VPIC bounds in Table 2, strictly segregated from our own directly computed Table 1 bounds.
- **Versus Akutagawa et al. (2025, `2510.14521`, KAMMUY) and Shay et al. (2024, `2406.05901`, FLEKS/MHD-AEPIC):** KAMMUY documents the explicit-PIC subcycling bottleneck at realistic $(\mu, \tau)$, while semi-implicit MHD-AEPIC/FLEKS (documented in Shay et al. `2406.05901` §6) steps over $\lambda_{De}$ and light-wave CFL to capture laminar kinetic onset. Our explicit-EM-PIC cost-invariance identity $\mathcal{C}_D^{\mathrm{EM,filt}}/\mathcal{C}_{D,\mathrm{phys}}^{\mathrm{EM,filt}} = (1-\epsilon)^{1+D/2}$ proves quantitatively why laminar exhausts, linear LHDI, and magnetic-energy-normalized Debye waves permit $10^4\text{--}10^{10}\times$ 3D explicit-PIC cost savings, whereas reproducing Debye-scale fluctuation power in reconnection units forbids significant explicit-EM-PIC savings ($\ge 76.8\%$ of full physical-ratio cost in 3D at $\epsilon = 10\%$).
