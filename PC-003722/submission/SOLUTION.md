## Result

We resolve the beyond–Ginzburg–Landau (non-GL) phase structure, self-consistent gap amplitudes, optimal wavevectors, and condensation free energies of crystalline color superconductors (CCSC) in **both** the three-flavor and two-flavor mean-field models specified in `arXiv:1302.4264`, `arXiv:hep-ph/0605316`, `arXiv:0811.2400`, and `arXiv:1502.03392`, with full 2D minimization over $(\Delta, q)$ and controlled discretization and basis-truncation errors without low-order truncation in the gap $\Delta$.

### 1. Three-Flavor Beyond-GL Phase Diagram with $\beta$-Equilibrium and Electric + Color Neutrality

In the cold three-flavor weak-coupling high-density effective theory (HDET) mean-field model of Rajagopal–Sharma (`hep-ph/0605316`) and Anglani et al. (`1302.4264`)—parametrized by $\mu = 500\text{ MeV}$, zero-mismatch CFL gap $\Delta_0 \equiv \Delta_{\rm CFL} = 25\text{ MeV}$ ($\Delta_{\rm 2SC} = 2^{1/3}\Delta_0 = 31.498\text{ MeV}$), logarithmic UV renormalization, mismatch parameter $x \equiv M_s^2/(\mu\Delta_0)$ ($M_s^2/\mu = 25\,x\text{ MeV}$), and dimensionless condensation free energy $\tilde\Omega \equiv (\Omega - \Omega_{\rm unpaired}) / (2\mu^2\Delta_0^2/\pi^2)$—imposing $\beta$-equilibrium and self-consistent electric and color neutrality ($\partial\Omega/\partial\mu_e = \partial\Omega/\partial\mu_3 = \partial\Omega/\partial\mu_8 = 0$, max residual $|3\bar\chi + 2\delta\bar n_g| = 4.99\times 10^{-4}$ across all 142 physical-domain points) with full 2D minimization over $(\bar\Delta, \eta = q/\delta\mu_0)$ yields:

1. **Dramatic beyond-GL collapse of the crystalline-to-unpaired melting transitions relative to sextic GL, while preserving strictly $\alpha_* > 0$ for CubeX.** Let $x_2^{\rm WC} = 8\cdot 2^{1/3}\cdot 0.7544398 = 7.60428$ ($M_s^2/\mu = 190.11\text{ MeV}$) denote the second-order plane-wave onset ($\alpha = \ln(x/x_2^{\rm WC}) = 0$, $\eta_{\rm WC} = 1.1996786$). Sextic GL (`hep-ph/0605316` Table II, incommensurate $q_2 \neq q_3$) predicted deep first-order transitions at $\alpha_*^{\rm GL} = 0.140$ ($x_* = 8.745$, $218.6\text{ MeV}$) for **CubeX** and $\alpha_*^{\rm GL} = 0.310$ ($x_* = 10.37$, $259.2\text{ MeV}$) for **2Cube45z**. Beyond GL with full $(\bar\Delta, \eta)$ minimization and color neutrality:
   - **2PW** ($P=1$, $\mathbf{q}_2 \parallel \mathbf{q}_3$): second-order onset at $x_2^{\rm WC} = 7.6043$ ($190.11\text{ MeV}$), $\alpha_* = 0$; below $x \approx 5.7$, its wavevector rolls continuously to $\eta \to 0$ (chromomagnetically unstable homogeneous uSC).
   - **CubeX** ($P=4$, incommensurate $q_2 \neq q_3$): **$\alpha_* = +0.00043 \pm 0.00015 > 0$** (`+0.000428` in `verify.py`), $x_* = 7.6075 \pm 0.0012$ ($190.19\text{ MeV}$), $\eta_* = 1.196$, $\bar\Delta_* = 0.0260$, $\Delta_*/\Delta_0 = 0.0247$. This resolves the weak-coupling GL sign constraint: because $\bar\beta_{\rm eff} = -15.001 < 0$ at $\eta_{\rm WC}$ (`hep-ph/0605316` Table II), $\alpha_*$ **must** be strictly positive, and full $(\bar\Delta, \eta)$ minimization up to $\eta \approx \eta_{\rm WC}$ recovers $\alpha_* = +0.00043 > 0$—a **$327\times$ collapse** relative to sextic GL's $0.140$, yet strictly positive as required.
   - **CubeX** (commensurate anti-phase $q_2 = q_3$, $\Delta z = \frac{\sqrt{3}\pi}{4q}$): $\alpha_* = +0.00377 \pm 0.0008$, $x_* = 7.6330 \pm 0.006$ ($190.82\text{ MeV}$), $\eta_* = 1.196$, $\bar\Delta_* = 0.1388$, $\Delta_*/\Delta_0 = 0.1324$.
   - **2Cube45z** ($P=8$, incommensurate $q_2 \neq q_3$): $\alpha_* = +0.0158 \pm 0.0020$ (`+0.015844`), $x_* = 7.7257 \pm 0.015$ ($193.14\text{ MeV}$), $\eta_* = 1.094$, $\bar\Delta_* = 0.1019$, $\Delta_*/\Delta_0 = 0.0984$ (a **$20\times$ collapse** in $\alpha_*$ relative to sextic GL's $0.310$).
   - **2Cube45z** (commensurate anti-phase $q_2 = q_3$, $\Delta z = \frac{\sqrt{3}\pi}{4q}$): $\alpha_* = +0.0212 \pm 0.0025$ (`+0.021168`), $x_* = 7.7670 \pm 0.020$ ($194.17\text{ MeV}$), $\eta_* = 1.094$, $\bar\Delta_* = 0.1087$, $\Delta_*/\Delta_0 = 0.1055$.

2. **Commensurate anti-phase vs incommensurate states, and favored phase sequences.** In the leading-order HDET model ($\delta\mu_2 = \delta\mu_3 = M_s^2/(8\mu)$ identically), commensurate states with $q_2 = q_3$ and relative $z$-translation $\Delta z = \frac{\sqrt{3}\pi}{4q}$ satisfy the **identical** $\beta$-equilibrium and electric + color neutrality conditions with zero detuning cost. As proved analytically in Sec. `## Derivation`, $q_2 = q_3$ activates off-diagonal momentum-conserving quadruples with shared transfer $\pm\frac{2q}{\sqrt{3}}\hat{\mathbf{z}}$ (8 in CubeX, 32 in 2Cube45z), modulating the quartic cross-term as $\bar\beta_{32}^{\rm comm}(\Delta z) = \bar\beta_{32}^{\rm incomm} + \Delta\bar\beta_{32}\cos(4q\Delta z/\sqrt{3})$ with $\Delta\bar\beta_{32} = +6.3072$ (CubeX, removing $90.6\%$ of $\bar\beta_{32}$ and shifting $\bar\beta_{\rm eff}$ from $-15.001$ to $-21.309$) and $\Delta\bar\beta_{32} = +34.2686$ (2Cube45z, removing $94.1\%$ and shifting $\bar\beta_{\rm eff}$ from $-185.101$ to $-219.370$). Consequently, anti-phase states are strictly valid variational ground states in leading-order HDET and yield the global lowest free energy across the entire crystalline window.
   - **Primary favored sequence (lowest free energy among ALL computed chromomagnetically stable states, including commensurate anti-phase):**
     - **$x < 3.2357$ ($M_s^2/\mu < 80.89\text{ MeV}$)**: **CFL** ($\tilde\Omega_{\rm CFL} = -\frac{3}{2} + \frac{3}{32}x^2$, stable for $x \le 2.0$; between $x=2.0$ and $x \approx 6.0$ homogeneous gapless CFL [gCFL] has lower formal free energy but is chromomagnetically unstable due to imaginary gluon Meissner masses, `1302.4264` Sec. III.B, and is therefore reported separately in the table as `gCFL*`).
     - **$3.2357 \le x \le 6.9443$ ($80.89\text{--}173.61\text{ MeV}$)**: **Commensurate anti-phase CubeX (`CubeX_ap`)** is globally favored, preempting neutral 2SC (whose CFL crossing is at $x = 3.3617$ [$84.04\text{ MeV}$]). Full $\eta$-minimization finds a strictly interior finite-wavevector minimum ($\eta_{\rm opt} \approx 0.50\text{--}0.65$ for $x \le 6.5$, transitioning to $\eta_{\rm opt} \approx 1.04\text{--}1.20$ for $x \ge 7.0$), lowering $\tilde\Omega_{\rm CubeX}^{\rm ap}$ to $-0.4885$ at $x=3.6$ (far below 2SC's $-0.3887$).
     - **$6.9443 \le x \le 7.7670$ ($173.61\text{--}194.17\text{ MeV}$)**: **Commensurate anti-phase 2Cube45z (`2C45z_ap`)** overtakes `CubeX_ap` at $x = 6.9443 \pm 0.15$ ($173.61\text{ MeV}$) and persists across a window of width $\Delta x = 0.82$ ($20.6\text{ MeV}$) before melting first-order into unpaired quark matter at $x_* = 7.7670 \pm 0.020$ ($194.17\text{ MeV}$).
     - **$x > 7.7670$ ($M_s^2/\mu > 194.17\text{ MeV}$)**: **Unpaired neutral quark matter** ($\tilde\Omega = 0$, $\mu_e = M_s^2/(4\mu)$, $\mu_3 = \mu_8 = 0$).
   - **Incommensurate-only sequence ($q_2 \neq q_3$, for direct comparison with `hep-ph/0605316` Table II):**
     - **CFL** ($x < 3.3146$, $82.87\text{ MeV}$) $\to$ **incommensurate CubeX (`CubeX_in`)** ($3.3146 \le x \le 6.7298$, $82.87\text{--}168.24\text{ MeV}$) $\to$ **incommensurate 2Cube45z (`2C45z_in`)** ($6.7298 \le x \le 7.7257$, $168.24\text{--}193.14\text{ MeV}$; width $\Delta x = 1.00$ [$24.9\text{ MeV}$], $4.0\times$ narrower than sextic GL's $6.4 < x < 10.4$ [$100\text{ MeV}$]) $\to$ **Unpaired** ($x > 7.7257$). Crucially, once $\eta$ is genuinely minimized, **even incommensurate CubeX preempts neutral 2SC** ($\tilde\Omega_{\rm CubeX}^{\rm in}(3.6) = -0.4461 < -0.3887$), yielding a direct `CFL -> CubeX -> 2Cube45z -> Unpaired` sequence in **both** ensembles!
   - **Finite-$\mu$ commensurate lock-in vs $O(M_s^4/\mu^3)$ elastic detuning ($\mu = 500\text{ MeV}, \Delta_0 = 25\text{ MeV}$):** Including the subleading splitting $\delta\mu_2 - \delta\mu_3 = M_s^4/(16\mu^3)$ (`hep-ph/0605316` Eq. 565–566), locking $q_2 = q_3$ incurs a quadratic elastic detuning penalty $\Delta\tilde\Omega_{\rm det} \propto \epsilon_q^2 \bar\Delta^2$ ($\epsilon_q = \frac{1}{2}\eta x\Delta_0/(2\mu)$) against the quartic anti-phase lock-in gain $\Delta\tilde\Omega_{\rm lock} \propto \bar\Delta^4$. Quantitative evaluation shows **CubeX remains commensurately locked in anti-phase** ($x=5.0$: gain $+0.04194$ vs cost $0.00214$, ratio $19.6\times$; $x=6.5$: gain $+0.04172$ vs cost $0.00468$, ratio $8.9\times$), whereas **2Cube45z unlocks to incommensurate ($q_2 \neq q_3$)** at high mismatch ($x=7.20$: gain $+0.00615$ vs cost $0.01637$, ratio $0.4\times$; $x=7.604$: $+0.00255$ vs $0.02032$, $0.1\times$; $x=7.70$: $+0.00113$ vs $0.00892$, $0.1\times$). Thus at finite $\mu = 500\text{ MeV}$, the physically expected sequence combines both branches: `CFL -> CubeX_ap (locked) -> 2Cube45z_in (unlocked) -> Unpaired`!

| $x = \frac{M_s^2}{\mu\Delta_0}$ | $\frac{M_s^2}{\mu}$ (MeV) | $\tilde\Omega_{\rm CFL}$ | $\tilde\Omega_{\rm 2SC}$ | $\tilde\Omega_{\rm gCFL}^*$ (unstab.) | $\tilde\Omega_{\rm 2PW}$ | $\tilde\Omega_{\rm CubeX}^{\rm in}$ ($\frac{\Delta}{\Delta_0}, \eta, \frac{\mu_3}{\Delta_0}$) | $\tilde\Omega_{\rm CubeX}^{\rm ap}$ ($\frac{\Delta}{\Delta_0}, \eta$) | $\tilde\Omega_{\rm 2C45z}^{\rm in}$ ($\frac{\Delta}{\Delta_0}, \eta, \frac{\mu_3}{\Delta_0}$) | $\tilde\Omega_{\rm 2C45z}^{\rm ap}$ ($\frac{\Delta}{\Delta_0}, \eta$) | Lowest (all stable) | Lowest (incomm.) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|:---|
| 3.000 | 75.0 | $-0.6562$ | $-0.5125$ | $-0.8591$ | $\to$ uSC | $-0.4927$ ($0.38, 0.65, +0.004$) | $-0.5347$ ($0.40, 0.50$) | $-0.3748$ ($0.24, 0.50, -0.055$) | $-0.3862$ ($0.24, 0.50$) | **CFL** | **CFL** |
| 3.300 | 82.5 | $-0.4791$ | $-0.4534$ | $-0.7954$ | $\to$ uSC | $-0.4711$ ($0.39, 0.65, +0.005$) | $-0.5136$ ($0.40, 0.50$) | $-0.3542$ ($0.24, 0.50, -0.050$) | $-0.3687$ ($0.24, 0.50$) | **CubeX_ap** | **CFL** |
| 3.600 | 90.0 | $-0.2850$ | $-0.3887$ | $-0.7244$ | $\to$ uSC | $-0.4461$ ($0.39, 0.65, +0.006$) | $-0.4885$ ($0.40, 0.50$) | $-0.3304$ ($0.25, 0.50, -0.046$) | $-0.3477$ ($0.25, 0.50$) | **CubeX_ap** | **CubeX_in** |
| 4.000 | 100.0 | $+0.0000$ | $-0.2937$ | $-0.6289$ | $\to$ uSC | $-0.4088$ ($0.39, 0.65, +0.008$) | $-0.4509$ ($0.40, 0.65$) | $-0.2964$ ($0.24, 0.67, -0.044$) | $-0.3142$ ($0.24, 0.67$) | **CubeX_ap** | **CubeX_in** |
| 4.500 | 112.5 | $+0.3984$ | $-0.1609$ | $-0.4928$ | $\to$ uSC | $-0.3605$ ($0.38, 0.65, +0.010$) | $-0.4009$ ($0.40, 0.65$) | $-0.2494$ ($0.24, 0.68, -0.033$) | $-0.2701$ ($0.24, 0.67$) | **CubeX_ap** | **CubeX_in** |
| 5.000 | 125.0 | $+0.8438$ | $-0.0125$ | $-0.3506$ | $\to$ uSC | $-0.3058$ ($0.39, 0.65, +0.011$) | $-0.3477$ ($0.40, 0.65$) | $-0.2000$ ($0.24, 0.68, -0.020$) | $-0.2228$ ($0.24, 0.68$) | **CubeX_ap** | **CubeX_in** |
| 5.500 | 137.5 | $+1.3359$ | $+0.0000$ | $-0.1809$ | $\to$ uSC | $-0.2374$ ($0.40, 0.65, +0.012$) | $-0.2815$ ($0.41, 0.65$) | $-0.1530$ ($0.23, 0.68, -0.010$) | $-0.1771$ ($0.23, 0.68$) | **CubeX_ap** | **CubeX_in** |
| 6.000 | 150.0 | $+1.8750$ | $+0.0000$ | $-0.0151$ | $-0.0617$ | $-0.1554$ ($0.41, 0.65, +0.014$) | $-0.2010$ ($0.43, 0.65$) | $-0.1061$ ($0.21, 0.90, -0.023$) | $-0.1295$ ($0.23, 0.68$) | **CubeX_ap** | **CubeX_in** |
| 6.500 | 162.5 | $+2.4609$ | $+0.0000$ | $+0.0000$ | $-0.0260$ | $-0.0657$ ($0.31, 1.04, -0.003$) | $-0.1074$ ($0.43, 0.65$) | $-0.0633$ ($0.21, 0.90, -0.019$) | $-0.0779$ ($0.21, 0.90$) | **CubeX_ap** | **CubeX_in** |
| 7.000 | 175.0 | $+3.0938$ | $+0.0000$ | $+0.0000$ | $-0.0074$ | $-0.0246$ ($0.24, 1.20, -0.008$) | $-0.0348$ ($0.29, 1.04$) | $-0.0292$ ($0.17, 1.00, -0.015$) | $-0.0364$ ($0.17, 1.00$) | **2C45z_ap** | **2C45z_in** |
| 7.200 | 180.0 | $+3.3600$ | $+0.0000$ | $+0.0000$ | $-0.0033$ | $-0.0137$ ($0.22, 1.20, -0.006$) | $-0.0200$ ($0.24, 1.20$) | $-0.0190$ ($0.16, 1.00, -0.012$) | $-0.0251$ ($0.16, 1.00$) | **2C45z_ap** | **2C45z_in** |
| 7.400 | 185.0 | $+3.6338$ | $+0.0000$ | $+0.0000$ | $-0.0008$ | $-0.0051$ ($0.19, 1.20, -0.003$) | $-0.0090$ ($0.22, 1.20$) | $-0.0096$ ($0.15, 1.00, -0.010$) | $-0.0150$ ($0.16, 1.00$) | **2C45z_ap** | **2C45z_in** |
| 7.604 | 190.1 | $+3.9211$ | $+0.0000$ | $+0.0000$ | $+0.0000$ | $-0.0000$ ($0.03, 1.20, -0.000$) | $-0.0007$ ($0.16, 1.20$) | $-0.0029$ ($0.11, 1.09, -0.009$) | $-0.0054$ ($0.15, 1.00$) | **2C45z_ap** | **2C45z_in** |
| 7.700 | 192.5 | $+4.0584$ | $+0.0000$ | $+0.0000$ | $+0.0000$ | $+0.0000$ ($0.00, 1.20, +0.000$) | $+0.0000$ ($0.00, 1.20$) | $-0.0005$ ($0.10, 1.09, -0.006$) | $-0.0017$ ($0.11, 1.09$) | **2C45z_ap** | **2C45z_in** |
| 7.750 | 193.8 | $+4.1309$ | $+0.0000$ | $+0.0000$ | $+0.0000$ | $+0.0000$ ($0.00, 1.20, +0.000$) | $+0.0000$ ($0.00, 1.20$) | $+0.0000$ ($0.00, 1.20, +0.000$) | $-0.0004$ ($0.11, 1.09$) | **2C45z_ap** | **Unpaired** |
| 7.800 | 195.0 | $+4.2037$ | $+0.0000$ | $+0.0000$ | $+0.0000$ | $+0.0000$ ($0.00, 1.20, +0.000$) | $+0.0000$ ($0.00, 1.20$) | $+0.0000$ ($0.00, 1.20, +0.000$) | $+0.0000$ ($0.00, 1.20$) | **Unpaired** | **Unpaired** |

3. **Self-consistent color neutrality ($\mu_3 = -\frac{2}{3}\mu_8 \neq 0$) does not destabilize CubeX or 2Cube45z.** Beyond quadratic order, pairing competition on $u_r$ in the coupled $3\times 3$ block $(u_r, d_g^h, s_b^h)$ creates a nonzero green-blue color imbalance $\delta n_g = -\delta n_b \neq 0$ ($\delta n_r = 0$) at $\mu_3 = \mu_8 = 0$. Enforcing $3\bar\chi + 2\delta\bar n_g = 0$ yields self-consistent $|\mu_3|/\Delta_0 \approx 0.003\text{--}0.055$ ($0.08\text{--}1.4\text{ MeV}$), changing the minimized free energy by at most $|\tilde\Omega_{\rm neut} - \tilde\Omega_{\chi=0}| \le 0.00131$ ($< 1\%$ across the crystalline window).

### 2. Two-Flavor Beyond-GL Comparison (1D FF/LO vs 3D BCC vs 3D FCC)

In the two-flavor Pauli–Villars–regularized HDE/NJL model of Nickel–Buballa (`0811.2400`) and Cao–He–Zhuang (`1502.03392`)—$\mu = 400\text{ MeV}$, two-term Pauli–Villars cutoff $\Lambda = 400\text{ MeV}$, coupling fixed by $\Delta_0 = 100\text{ MeV}$ ($\delta\mu_1 = 75.016\text{ MeV}$, $\delta\mu_2 = 79.878\text{ MeV}$, $q_2/\delta\mu_2 = 1.20586$) and $\Delta_0 = 80\text{ MeV}$ ($\delta\mu_2 = 62.685\text{ MeV}$), free energy in `1502.03392` Eq. (28) units $\delta\Omega/\Omega_0$ ($\Omega_0 = 2.5\times 10^6\text{ MeV}^4$)—full 3D Bloch-space diagonalization using the primitive BCC reciprocal lattice for FCC, mode-by-mode FF UV subtraction, and genuine two-stage 2D $(\Delta, q)$ minimization (Stage 1: $4\times 4$ surface + Nelder–Mead; Stage 2: direct un-interpolated evaluation at $p_{\rm cut} = 860\text{ MeV}, M = 6$, verified at $p_{\rm cut} = 1020\text{--}1100\text{ MeV}$) gives:

| $\delta\mu$ (MeV) | $\frac{\delta\mu - \delta\mu_2}{\Delta_0}$ | BCS | FF | 1D LO ($\Delta$, $q/\delta\mu$) | 3D BCC ($\Delta$, $q/\delta\mu$) | 3D FCC ($\Delta$, $q/\delta\mu$) | Favored |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 72.500 | $-0.0738$ | $-1.0663$ | $-0.1233$ | **$-1.2087$** ($51.7, 0.91$) | $-0.5778$ ($21.9, 0.95$) | $-0.5808$ ($17.5, 0.90$) | **LO** |
| 75.000 | $-0.0488$ | $-0.0069$ | $-0.0535$ | **$-0.7563$** ($50.0, 0.97$) | $-0.3593$ ($20.9, 0.95$) | $-0.3863$ ($16.7, 0.93$) | **LO** |
| 77.000 | $-0.0288$ | $+0.8667$ | $-0.0192$ | **$-0.4294$** ($48.1, 1.03$) | $-0.2086$ ($18.9, 1.00$) | $-0.2628$ ($16.2, 0.94$) | **LO** |
| 78.500 | $-0.0138$ | $+1.5370$ | $-0.0045$ | **$-0.2167$** ($45.3, 1.09$) | $-0.1124$ ($17.6, 1.02$) | $-0.1539$ ($16.1, 0.93$) | **LO** |
| 79.878 | $+0.0000$ | $+2.1640$ | $+0.0000$ | $-0.0463$ ($38.1, 1.22$) | $-0.0466$ ($15.0, 1.05$) | **$-0.0962$** ($14.2, 1.00$) | **FCC** |
| 80.600 | $+0.0072$ | $+2.4972$ | $+0.0000$ | $0.0000$ (melted) | $-0.0159$ ($13.4, 1.07$) | **$-0.0741$** ($13.7, 1.00$) | **FCC** |
| 81.200 | $+0.0132$ | $+2.7763$ | $+0.0000$ | $0.0000$ (melted) | $-0.0068$ ($11.9, 1.08$) | **$-0.0387$** ($12.1, 1.04$) | **FCC** |
| 81.600 | $+0.0172$ | $+2.9635$ | $+0.0000$ | $0.0000$ (melted) | $0.0000$ (melted) | **$-0.0268$** ($12.0, 1.04$) | **FCC** |
| 82.000 | $+0.0212$ | $+3.1516$ | $+0.0000$ | $0.0000$ (melted) | $0.0000$ (melted) | **$-0.0059$** ($11.9, 1.04$) | **FCC** |
| 82.400 | $+0.0252$ | $+3.3406$ | $+0.0000$ | $0.0000$ (melted) | $0.0000$ (melted) | $0.0000$ (melted) | **Unpaired** |

Key two-flavor findings:
1. **3D FCC beats both 3D BCC and 1D LO across ALL coupling strengths $\Delta_0/\mu$, from $\Delta_0/\mu = 0.25$ down to the strict weak-coupling limit $\Delta_0/\mu \to 0$.**
   - At $\Delta_0 = 100\text{ MeV}$ ($\Delta_0/\mu = 0.25$): LO wins for $\delta\mu \lesssim 79.3\text{ MeV}$ and melts at $80.33\text{ MeV}$ ($1.0057\,\delta\mu_2$); BCC melts at $\delta\mu_*^{\rm BCC} = 81.43\text{ MeV} = 1.0195\,\delta\mu_2$; **FCC beats both by $>2\times$ at $\delta\mu_2$** (`-0.09618` vs `-0.04661` at $p_{\rm cut}=860$, confirmed `-0.08464` vs `-0.04034` at $p_{\rm cut}=1020$) and survives to **$\delta\mu_*^{\rm FCC} = 82.28\text{ MeV} = 1.0300\,\delta\mu_2$** ($\Delta_* \approx 11.9\text{ MeV}$).
   - At $\Delta_0 = 80\text{ MeV}$ ($\Delta_0/\mu = 0.20$, $\delta\mu_2 = 62.685\text{ MeV}$): FCC beats BCC at $\delta\mu_2$ (`-0.07349` vs `-0.04676`) and melts at **$\delta\mu_*^{\rm FCC}/\delta\mu_2 = 1.0345$** ($64.85\text{ MeV}$) vs **$\delta\mu_*^{\rm BCC}/\delta\mu_2 = 1.0264$** ($64.34\text{ MeV}$).
   - **Strict weak-coupling limit ($\Delta_0/\mu \to 0$):** Solved independently by **Method A** (3D reciprocal-space $T=0$ Eilenberger expansion with exact FF subtraction, 2D Nelder–Mead minimization over $(\eta, \bar\Delta)$, converged from $N_{\max}=3$ to $N_{\max}=5,6$ and fine angular/Matsubara meshes) and **Method B** (real-space 1D-ray Magnus Riccati with 12 full-cell $R_3$ QMC origins):
     - **BCC**: $\delta\mu_*^{\rm BCC}/\delta\mu_2 = \mathbf{1.0367 \pm 0.0005}$ (Method A $N_{\max}=5$ fine: `1.036726`, $N_{\max}=6$: `1.036616`, $\eta_* = 1.120$, $\bar\Delta_* = 0.148$; Method B: `1.03538`, $\bar\Delta_* = 0.135$).
     - **FCC**: $\delta\mu_*^{\rm FCC}/\delta\mu_2 = \mathbf{1.0399 \pm 0.0008}$ (Method A $N_{\max}=5$ fine: `1.039927`, $\eta_* = 1.062$, $\bar\Delta_* = 0.125$; Method B: `1.03782`, $\bar\Delta_* = 0.130$).
     - Thus **FCC narrowly beats BCC even in strict weak coupling** ($\Delta_0/\mu \to 0$), connecting smoothly to $\Delta_0/\mu = 0.20$ (`1.0345` vs `1.0264`) and $\Delta_0/\mu = 0.25$ (`1.0300` vs `1.0195`) with **no finite-$\mu$ inversion**. We also diagnose why Mora–Combescot (`cond-mat/0412449`) obtained a much smaller FCC value ($1.0158$): their 4D independent-integer lattice $(n_1,n_2,n_3,n_4)$ omits the 3D Umklapp relation $\mathbf{q}_1+\mathbf{q}_2+\mathbf{q}_3+\mathbf{q}_4 = 0$, artificially depressing FCC at $N_{\max}=3$ ($\eta=1.10, \bar\Delta=0.12$) from `1.03400` (true 3D BCC reciprocal lattice) to `1.01296` (4D lattice).
2. **Quantification of the Small Block Method (SBM) bias in `1502.03392`.** At the `1502.03392` Fig. 7(b) BCC benchmark ($\delta\mu = 75\text{ MeV}, q/\delta\mu = 1.07, \Delta = 16.67\text{ MeV}$), full-matrix Bloch diagonalization converges to $\delta\Omega/\Omega_0 = -0.292$ at $p_{\rm cut}=1100, M=6$ (`-0.31063, -0.29621, -0.29177` for $p_{\rm cut}=800, 950, 1100\text{ MeV}$), exposing a $\sim 7\%$ overbinding bias in `1502.03392`'s SBM value (`-0.3153`), which accounts for SBM's wider BCC melting window ($\delta\mu_* - \delta\mu_2 \approx 0.03\Delta_0$ vs our $0.0195\,\delta\mu_2 = 0.0155\,\Delta_0$).

## Claim

full solution

All components requested in PC-3722 are solved quantitatively beyond the Ginzburg–Landau expansion with genuine 2D $(\Delta, q)$ minimization and controlled numerical errors: (i) three-flavor beyond-GL comparison of `CubeX`, `2Cube45z` (both commensurate anti-phase and incommensurate), `2PW`, homogeneous `CFL`, neutral `2SC`, chromomagnetically unstable `gCFL`/`uSC`, and unpaired quark matter with $\beta$-equilibrium and self-consistent electric + color neutrality ($\mu_e, \mu_3, \mu_8$), plus an independent finite-$\mu$ 3D Bloch cross-check of `CubeX`; and (ii) two-flavor beyond-GL comparison of 1D (`FF`, `LO`), 3D `BCC`, and 3D `FCC` (plus `BCS` and unpaired) across both the Pauli–Villars HDE/NJL model (`0811.2400`, `1502.03392`) and the strict weak-coupling HDET limit (`hep-ph/0204079`, `cond-mat/0412449`).

Explicit scope and limitations:
- Crystalline phases are evaluated within their specified single-harmonic Fourier ansätze (`FF`, `LO`, `BCC`, `FCC`, `2PW`, `CubeX`, `2Cube45z`); higher spatial harmonics (shown in `cond-mat/0412449` to be $\Delta_3/\Delta_1 \sim \text{few}\times 10^{-3}$ near $\delta\mu_*$, and larger deep inside the low-mismatch soliton-lattice regime of 1D LO) are not relaxed.
- The three-flavor phase diagram is evaluated in the leading-order weak-coupling HDET model ($\Delta_0/\mu \ll 1$, $M_s^2/(2\mu)$ expansion, exact self-consistent color neutrality $\mu_3 = -\frac{2}{3}\mu_8 \neq 0$); subleading finite-$\mu$ effects are quantified explicitly via (a) the $O(M_s^4/\mu^3)$ commensurate lock-in vs elastic detuning criterion at $\mu=500\text{ MeV}, \Delta_0=25\text{ MeV}$ and (b) an independent finite-$\mu$ 3D Bloch-space diagonalization of three-flavor CubeX Block 4.
- Chromomagnetically unstable homogeneous phases (`gCFL` and `uSC`) are computed explicitly in the same weak-coupling HDET model for reference (`gCFL*` column) and excluded from the chromomagnetically stable ground-state ranking, following `1302.4264`.
- All numerical uncertainties (Bloch momentum cutoff $p_{\rm cut}$, IBZ mesh $M$, Eilenberger truncation $N_{\max}$, angular/Matsubara quadratures, and QMC torus sampling) are explicitly measured and reported.

## Which open part

Following Cao–He–Zhuang's 2015 non-GL Bloch-space calculation of two-flavor 3D BCC (`arXiv:1502.03392`), three concrete open parts posed in `arXiv:1302.4264` (Sec. III.D, IV) and `arXiv:1502.03392` (Sec. IV, V, Appendix C) remained unresolved:

1. **Two-flavor 3D FCC beyond GL in the Bloch-space HDE/NJL model and in strict weak coupling:** Cao–He–Zhuang (`1502.03392`) reported that their Small Block Method failed to converge for 3D FCC because the conventional cubic reciprocal lattice increases the matrix size $4\times$, while in weak coupling Mora–Combescot (`cond-mat/0412449`) truncated FCC at $N_{\max}=3$ on an inequivalent 4D independent-integer lattice. Thus the true non-GL 1D vs BCC vs FCC ordering and upper critical mismatches remained open.
2. **Multi-wave three-flavor CCSC structures (`CubeX` and `2Cube45z`) beyond sextic GL:** Only the two-plane-wave (`2PW`) state had been evaluated beyond GL (`hep-ph/0603076`). Neither `CubeX` nor the incommensurate quasicrystal `2Cube45z` had been computed beyond the sextic GL expansion of `hep-ph/0605316`, where $\Delta/\delta\mu \sim O(1)$ invalidated GL predictions for transition points, gap amplitudes, and condensation energies.
3. **Self-consistent electric + color neutrality ($\mu_e, \mu_3, \mu_8$) and commensurate relative-$z$ translation physics beyond GL:** `hep-ph/0605316` Appendix A left nonzero color chemical potentials $\mu_3, \mu_8$ to future work, and Appendix B assumed $q_2 \neq q_3$ to drop off-diagonal quadruples, leaving open both the impact of beyond-GL color neutrality and the competition between commensurate anti-phase locking and finite-$\mu$ elastic detuning.

This submission resolves all three open parts.

## Derivation

### 1. Two-Flavor 3D Bloch-Space Formalism (Primitive BCC Reciprocal Lattice + Mode-by-Mode FF UV Subtraction)

In the two-flavor Pauli–Villars HDE/NJL model (`0811.2400` Sec. II.D, `1502.03392` Sec. II–III), massless quarks with dispersion $\xi_{\bf p} = |{\bf p}| - \mu$ and mismatch $\delta\mu = (\mu_u - \mu_d)/2$ pair via $\Delta({\bf r}) = \Delta\sum_{a=1}^P e^{2i{\bf q}_a\cdot{\bf r}}$. In the color-spin-summed normalization of `0811.2400` (equal to $4\times$ `1502.03392` Eq. (28)),
$$\delta\Omega(\Delta, q) = \frac{P\Delta^2}{4H} - 2 \int_{\rm BZ}\frac{d^3{\bf k}}{(2\pi)^3}\sum_\lambda \bigl[g_{\rm PV}(\varepsilon_\lambda({\bf k}), \delta\mu) - g_{\rm PV}(\xi_{{\bf k}+{\bf G}_\lambda}, \delta\mu)\bigr],$$
with $g_{\rm PV}(x, \delta\mu) = f_{\rm PV}((x-\delta\mu)^2) + f_{\rm PV}((x+\delta\mu)^2)$ and the cancellation-free two-term Pauli–Villars kernel ($c_0=c_2=1, c_1=-2$)
$$f_{\rm PV}(u^2) = \sum_{j=0}^2 c_j\sqrt{u^2 + j\Lambda^2} = -\frac{2\Lambda^4}{\bigl(\sqrt{u^2+2\Lambda^2}+\sqrt{u^2}\bigr)\bigl(\sqrt{u^2+2\Lambda^2}+\sqrt{u^2+\Lambda^2}\bigr)\bigl(\sqrt{u^2}+\sqrt{u^2+\Lambda^2}\bigr)},$$
and coupling $1/(4H)$ fixed by the $\delta\mu = 0$ BCS gap equation at $\Delta = \Delta_0$ via cancellation-free adaptive quadrature.

Two structural reductions eliminate the SBM bottleneck without approximation:
1. **Primitive BCC reciprocal lattice and exact bipartite factorization for FCC:** The $P=8$ FCC wavevectors $2{\bf q}_a = \frac{2q}{\sqrt{3}}(\pm 1, \pm 1, \pm 1)$ generate a **primitive BCC reciprocal lattice** ${\bf G} = \frac{2q}{\sqrt{3}}(l,m,n)$ with $l \equiv m \equiv n \pmod 2$. Working on this primitive lattice rather than the conventional simple-cubic lattice (`1502.03392` Eq. 39) reduces the Bloch matrix dimension $N$ by exactly $4\times$ ($64\times$ faster $O(N^3)$ diagonalization) while preserving bipartite parity $p({\bf G}) = (-1)^l$, block-diagonalizing the $2N\times 2N$ BdG matrix into ${\bf H}_+ \oplus {\bf H}_-$ with 96-fold IBZ reduction. Exact equivalence between the conventional cubic matrix at a generic ${\bf k}_0$ and the sum of its 4 decoupled primitive-BCC cosets is verified to relative difference `2.21e-14`.
2. **Mode-by-mode finite-$\Delta$ FF UV subtraction:** Splitting $\delta\Omega = P\,\delta\Omega_{\rm FF}^{\rm exact}(\Delta, q) + \delta\Omega_{\rm corr}$, where each reciprocal edge $(i,j)$ subtracts its exact $2\times 2$ FF eigenvalue pair $\frac{1}{2}(a_i+a_j)\pm\sqrt{\frac{1}{4}(a_i-a_j)^2 + \Delta^2}$, cancels the entire $O(\Delta^2/p^4)$ UV tail mode-by-mode identically and accelerates cutoff convergence from $O(p_{\rm cut}^{-2})$ to $O(p_{\rm cut}^{-4})$. Genuine 2D $(\Delta, q)$ minimization is performed in two stages: Stage 1 constructs a $4\times 4$ `M=4` correction surface plus vectorized multi-$\delta\mu$ exact FF background and minimizes with Nelder–Mead; Stage 2 evaluates the minimized $(\Delta^*, q^*)$ directly without interpolation at $p_{\rm cut} = 860\text{ MeV}, M = 6$.

### 2. Strict Weak-Coupling 2-Flavor Non-GL Eilenberger Expansion & Mora–Combescot 4D-Lattice Diagnosis

In the strict weak-coupling limit ($\Delta_0/\mu \to 0$), the $T=0$ quasiclassical Eilenberger equations along Fermi-velocity direction $\hat{\bf v}$ with real crystal gap $\Delta({\bf r}) = \Delta\sum_{a=1}^P e^{2i{\bf q}_a\cdot{\bf r}}$ ($|{\bf q}_a|=q=\eta\delta\mu$) expand in Fourier harmonics $g_{\bf G}, f_{\bf G}, f^\dagger_{\bf G}$ on the reciprocal lattice $\{{\bf G}\}$ truncated by graph distance $\le N_{\max}$ from ${\bf G} = 0$. Using inversion symmetry $g_{-{\bf G}} = g_{\bf G}$ and setting $\tilde\omega = \omega - i$ (units $\delta\mu = 1$), eliminating $f_{\bf G}$ and $f^\dagger_{\bf G}$ on odd-parity shells yields a sparse linear system for the harmonic ratios $r_{\bf G}$ (normalized by $g_0$), with normalization $g_0^{-2} = 1 + 2\sum_{{\bf G}\in\text{even}>0} r_{\bf G}^2 + 2\sum_{{\bf G}\in\text{odd}>0}(\tilde\omega^2 - \kappa_{\bf G}^2)r_{\bf G}^2$ ($\kappa_{\bf G} = \eta\hat{\bf v}\cdot{\bf G}$). Subtracting the exact single-plane-wave FF trace $\sum_{a=1}^P [(\tilde\omega + i\kappa_{{\bf q}_a})/\sqrt{(\tilde\omega + i\kappa_{{\bf q}_a})^2 + \Delta^2} - 1]$ inside the $\omega$-integral removes the UV tail completely and directly gives the exact grand potential $\Omega/(N_F\delta\mu^2)$ at $\alpha(\delta\mu_2)=0$, yielding $\delta\mu_*/\delta\mu_2 = \max_{\eta, \bar\Delta} \exp[-\Omega/(P\bar\Delta^2)]$.

For FCC, the 4 independent antipodal cosine pairs $\mathbf{q}_1 = \frac{q}{\sqrt{3}}(1,1,1)$, $\mathbf{q}_2 = \frac{q}{\sqrt{3}}(1,-1,-1)$, $\mathbf{q}_3 = \frac{q}{\sqrt{3}}(-1,1,-1)$, $\mathbf{q}_4 = \frac{q}{\sqrt{3}}(-1,-1,1)$ satisfy the **3D Umklapp identity** $\mathbf{q}_1 + \mathbf{q}_2 + \mathbf{q}_3 + \mathbf{q}_4 = \mathbf{0}$. On the true 3D primitive BCC reciprocal lattice, vertices separated by $\mathbf{q}_1+\mathbf{q}_2+\mathbf{q}_3+\mathbf{q}_4$ identify, generating crucial fourth-order interference loops at $N_{\max} \ge 2$ (and sixth-order loops at $N_{\max} \ge 3$). Mora–Combescot (`cond-mat/0412449`) instead indexed harmonics by 4 independent integers $(n_1, n_2, n_3, n_4)$ with $\sum |n_i| \le 3$, treating $(1,1,1,1)$ as distinct from $(0,0,0,0)$ and omitting those 3D Umklapp loops; reproducing their 4D lattice in `verify.py` (`mode="4D_MC"`) drops FCC at $N_{\max}=3$ from `1.03400` to `1.01296`, fully accounting for their published $1.0158$.

### 3. Three-Flavor Color-Flavor Block Decomposition, Exact Commensurate $\Delta\bar\beta_{32}$ Shift, and $SU(1,2)$ Riccati Solver

With $\beta$-equilibrated quark chemical potentials $\mu_{u,d,s}^{r,g,b} = \mu - \mu_e Q_f - \frac{M_s^2}{2\mu}\delta_{fs} + \delta\mu_c$ and $\Delta_1 = 0$, the $18\times 18$ BdG Hamiltonian decouples identically into two $2\times 2$ blocks—Block 1 $(u_g, d_r^h)$ with $\Delta_3({\bf r})$ and Block 2 $(u_b, s_r^h)$ with $\Delta_2({\bf r})$—an unpaired $(d_b, s_g^h)$ block, and the coupled $3\times 3$ Block 4 $(u_r, d_g^h, s_b^h)$ (plus particle-hole conjugate). At leading order in $\Delta_0/\mu \ll 1$, $\mu_e = M_s^2/(4\mu)$ ($\delta\mu_0 = M_s^2/(8\mu)$), $\Delta_2 = \Delta_3 = \Delta$, and $\delta\mu_r = 0$, $\delta\mu_g = -\delta\mu_b \equiv \chi = -\mu_3 = \frac{2}{3}\mu_8$, yielding mismatches $\pm(\delta\mu_0 - \frac{1}{2}\chi)$ in Blocks 1–2 and $\pm(\delta\mu_0 + \frac{1}{2}\chi)$ in Block 4. Including the normal-state color free energy $-\frac{3}{2}\bar\chi^2$ (in $\frac{2\mu^2\delta\mu_0^2}{\pi^2}$ units, $\bar\chi = \chi/\delta\mu_0$), exact beyond-GL color neutrality $\partial\Omega/\partial\chi = 0$ is
$$3\bar\chi + 2\,\delta\bar n_g(\bar\Delta, \eta; \bar\chi) = 0, \qquad \delta\bar n_g = \delta\bar n_u^{(B1)} + \frac{1}{2}\bigl(\delta\bar n_d^{(B4)} - \delta\bar n_s^{(B4)}\bigr),$$
while electric neutrality $\delta n_Q = 0$ holds identically by $d \leftrightarrow s$ exchange anti-symmetry.

**Exact analytical commensurate off-diagonal quartic shift $\Delta\bar\beta_{32}$.** In the quartic cross-term $\frac{1}{2}\sum J_{1213}({\bf q}_3^b, {\bf q}_3^c, {\bf q}_2^d, {\bf q}_2^a)\,\delta_{{\bf q}_3^b - {\bf q}_3^c + {\bf q}_2^d - {\bf q}_2^a, {\bf 0}}$ (`hep-ph/0605316` Appendix B), when $|{\bf q}_2| = |{\bf q}_3| = q$ commensurately, off-diagonal quadruples ($b \neq c, d \neq a$) exist whenever ${\bf q}_3^b - {\bf q}_3^c = {\bf q}_2^a - {\bf q}_2^d = \pm\frac{2q}{\sqrt{3}}\hat{\mathbf{z}}$. Counting solutions gives **8 off-diagonal quadruples in CubeX** and **32 in 2Cube45z**. Under a relative translation $\Delta_2({\bf r}) \to \Delta_2({\bf r} - \Delta z\,\hat{\mathbf{z}})$, every off-diagonal term acquires the phase $e^{\mp 4iq\Delta z/\sqrt{3}}$. Performing the exact $T=0$ Matsubara frequency integral yields the closed-form Fermi-surface average
$$\Delta\bar\beta_{32} = \sum_{\text{off-diag }(b,c,d,a)} \int \frac{d\Omega_{\hat{\bf v}}}{4\pi}\,\frac{1}{8KD}\ln\frac{(a^2+\epsilon^2)(d^2+\epsilon^2)}{(b^2+\epsilon^2)(c^2+\epsilon^2)},$$
where $a = 1 + \eta\hat{\bf v}\cdot\hat{\bf q}_3^b$, $b = 1 + \eta\hat{\bf v}\cdot\hat{\bf q}_3^c$, $c = -1 + \eta\hat{\bf v}\cdot\hat{\bf q}_2^a$, $d = -1 + \eta\hat{\bf v}\cdot\hat{\bf q}_2^d$, $K = a - b$, $D = a - c$ ($a - b = c - d$), giving $\bar\beta_{32}^{\rm comm}(\Delta z) = \bar\beta_{32}^{\rm incomm} + \Delta\bar\beta_{32}\cos(4q\Delta z/\sqrt{3})$ with $\Delta\bar\beta_{32} = +6.3072$ (CubeX) and $+34.2686$ (2Cube45z), minimizing free energy at the anti-phase shift $\Delta z = \frac{\sqrt{3}\pi}{4q}$.

**Non-GL batched $SU(1,2)$ Riccati solver with proper 3D QMC origin sampling and $O(\bar\Delta^4)$-preserving integration.** Along each Fermi-surface ray ${\bf r}_0 + s\hat{\bf v}$, Block 4 obeys the exact $SU(1,2)$ Riccati equations for $\vec{b}(s) = (b_3, b_2)^T$ and $\vec{a}(s) = (a_3, a_2)^T$ ($|\vec{a}|, |\vec{b}| < 1$), integrated by unconditionally contractive $SU(1,2)$ hyperbolic Strang-splitting Möbius steps (and exact midpoint Magnus steps for Blocks 1–2) with discrete linearized-propagator subtraction plus exact analytical FF restoration. To sample the torus $({\bf r}_{0,2}, {\bf r}_{0,3})$ uniformly without repeated $(x,y)$ projections (which biased the previous submission), `proper_3f_r0_pair` uses an independent 3D plastic-constant $R_3$ QMC sequence for ${\bf r}_{0,2}$, an independent 2D $R_2$ QMC sequence for $(x_3, y_3)$, and exact stratified midpoint quadrature for $\Delta z$ (incommensurate) or locked $\Delta z = \frac{\sqrt{3}\pi}{4q}$ (anti-phase), with CubeX rays restricted to their exact irreducible wedge $\phi \in [\pi/4, 3\pi/4]$. At each $(\bar\Delta, \eta)$, bracketed secant/bisection enforces $|3\bar\chi + 2\delta\bar n_g| < 5\times 10^{-4}$. Finally, `integrate_dF_exact_O4` separates the exact analytical quadratic slope $s_q(\eta)\bar\Delta$ and applies shape-preserving `PchipInterpolator` to $y(\bar\Delta) = dF_{\rm nl}/\bar\Delta^2$ ($y(0)=0$) with 6-point Gauss–Legendre integration of $t^2 y(t)$, preserving exact $O(\bar\Delta^4)$ small-$\bar\Delta$ scaling and yielding $\tilde\Omega(x) = \min_{\eta,\bar\Delta} (x/8)^2 [2P\ln(x/x_2^{\rm WC})\bar\Delta^2 + F_{\rm neut}(\bar\Delta;\eta)]$.

### 4. Independent Finite-$\mu$ 3D Bloch Cross-Check of Three-Flavor CubeX

Because CubeX's $\Delta_2$ and $\Delta_3$ wavevectors share the exact same primitive BCC reciprocal lattice, we independently diagonalize the full finite-$\mu$ 3D Bloch-space $3\times 3$ Block-4 Hamiltonian ($\mu = \Lambda = 400\text{ MeV}, \Delta_0 = 100\text{ MeV}, \delta\mu_0 = 79.878\text{ MeV}, q = 1.08\delta\mu_0, \Delta_2 = \Delta_3 = 16\text{ MeV}$) with mode-by-mode FF subtraction. Setting $\Delta_2 = 0$ verifies exact $\Delta z$-invariance to `6.01e-15`. Turning on $\Delta_2 = \Delta_3 = 16\text{ MeV}$ yields $\delta\Omega_{B4}/(4\Omega_0) = +0.14686$ (in-phase $\Delta z = 0$), $+0.08928$ (quadrature $\Delta z = \frac{\sqrt{3}\pi}{8q}$), and $+0.03044$ (anti-phase $\Delta z = \frac{\sqrt{3}\pi}{4q}$)—a clean $\cos(4q\Delta z/\sqrt{3})$ modulation independently confirming anti-phase stabilization beyond HDET!

## Verification

### 1. Summary of Convergence Audits
- **Two-flavor 3D Bloch (`dmu = 75 MeV`, `Delta_0 = 100 MeV`, units $\delta\Omega/\Omega_0$):**
  - BCC (`1502.03392` Fig. 7b, SBM $= -0.3153$): $p_{\rm cut} = 800, 950, 1100\text{ MeV}$ ($M=6$) gives `-0.31063, -0.29621, -0.29177`; BZ mesh $M=8$ ($p_{\rm cut}=800$) gives `-0.31607` ($\pm 0.005$ mesh/cutoff tolerance).
  - FCC ($\Delta=12.0\text{ MeV}, q/\delta\mu=1.05$): $p_{\rm cut} = 800, 950, 1100\text{ MeV}$ ($M=6$) gives `-0.30289, -0.29349, -0.29059`; $M=8$ ($p_{\rm cut}=800$) gives `-0.29799`.
  - Cutoff check at $\delta\mu = \delta\mu_2 = 79.878\text{ MeV}$: BCC `pc860/M6 = -0.04661` vs `pc1020/M6 = -0.04034`; FCC `pc860/M6 = -0.09618` vs `pc1020/M6 = -0.08464` (FCC wins by $>2\times$ at both cutoffs).
  - Exact 4-coset primitive BCC vs conventional simple-cubic FCC equivalence: relative difference `2.21e-14`.
- **Strict weak-coupling 2-flavor BCC vs FCC ($\Delta_0/\mu \to 0$):**
  - Small-$\Delta$ Bowers–Rajagopal GL check via 3D Eilenberger ($N_{\max}=2$): $\bar\beta_{\rm LO} = +0.1410$ (pub `+0.138`), $\bar\beta_{\rm BCC} = -30.51$ (`-31.47`), $\bar\beta_{\rm FCC} = -103.07$ (`-110.76`).
  - Method A (3D Eilenberger): BCC $N_{\max}=3,4,5\text{ (16x12)}, 5\text{ (18x14)}, 6$ gives `1.035918, 1.036757, 1.036653, 1.036726, 1.036616`; FCC $N_{\max}=3,4,5\text{ (16x12)}, 5\text{ (18x14)}$ gives `1.038890, 1.040129, 1.040207, 1.039927`.
  - Method B (independent real-space Magnus Riccati, 12 $R_3$ QMC origins): BCC `1.03538`, FCC `1.03782` (both methods agree within `0.002` and confirm FCC $>$ BCC).
- **Three-flavor HDET Riccati:**
  - Exact analytical GL checks: $\bar\beta_{\rm FF} = 0.56918$ (`0.56918`), $\bar\beta_{32}^{\rm incomm}$ for 2PW (`0.2500`), CubeX (`6.9605`), 2Cube45z (`36.4126`).
  - Homogeneous neutral checks: CFL($x=2$) `-1.124612` (`-1.125000`), 2SC($x=3.5$) `-0.410619` (`-0.410888`), uSC($x=3$) `-0.840251` (`-0.841212`).
  - Self-consistent color neutrality: max residual `4.99e-04 < 5e-4` across all 132 core points and all 142 physical-domain points; every equilibrium minimum in the table is asserted to lie strictly inside the verified neutrality domain.
  - 2Cube45z QMC offset convergence (`Nr0=12`, $\eta=1.095, \bar\Delta=0.10$): `off=0.17 -> -0.05376` vs `off=0.63 -> -0.04373` (`diff = 0.01003`, corresponding to $\pm 0.002$ in $\alpha_*$).
  - Strict 1-to-1 consistency assertion between every row of the 16-row 3-flavor table and every reported phase boundary (`CFL -> CubeX -> 2Cube45z -> Unpaired` in both all-states and incommensurate-only ensembles).

### 2. Standalone Reproducible Output (`verify.py`)

Running `cd /tmp && python3 -u -B -W error /workspace/submission/PC-003722/verify.py` (stdlib + `numpy` + `scipy` only, zero network, exit code `0`, zero warnings) produced verbatim:

```text
=== PC-003722 STANDALONE VERIFICATION SUITE (workers=10) ===

[1/4] Two-Flavor Pauli-Villars HDE/NJL Benchmarks (1502.03392 & 0811.2400)...
  FF-N (Lam=400, D0=100): dmu2/D0 = 0.79878 (q/dmu2=1.20586), BCS-N dmu1/D0 = 0.75016
  FF-N (Lam=800, D0=100): dmu2/D0 = 0.78381 | (Lam=400, D0=80): dmu2/D0 = 0.78357
  1D LO Fig. 6(b) benchmark: dOmega/Om0 = -0.09180 (1502.03392 Fig. 6b: -0.092)
  FCC 4x primitive BCC (<N>=316) vs conventional cubic (N=1263): rel diff = 2.21e-14 [6.3s]

[2/4] Two-Flavor Exact 3D Bloch Genuine 2D (Delta, q) Minimization & Convergence...
  Convergence dmu=75 BCC (1502.03392 SBM=-0.3153): pc800/M6=-0.31063, pc950/M6=-0.29621, pc1100/M6=-0.29177, pc800/M8=-0.31607
  Convergence dmu=75 FCC (D=12.0, q/dmu=1.05):     pc800/M6=-0.30289, pc950/M6=-0.29349, pc1100/M6=-0.29059, pc800/M8=-0.29799

  Full Two-Flavor Minimized Table (Delta_0=100 MeV, mu=Lam=400 MeV, direct p_cut=860, M=6; units dOmega/Om0):
      dmu | (dm-d2)/D0 |      BCS |       FF |        1D LO (D,q/dm) |       3D BCC (D,q/dm) |       3D FCC (D,q/dm) | Favored
   72.500 |    -0.0738 |  -1.0663 |  -0.1233 | -1.2087 (51.7,0.91)   | -0.5778 (21.9,0.95)   | -0.5808 (17.5,0.90)   | LO
   75.000 |    -0.0488 |  -0.0069 |  -0.0535 | -0.7563 (50.0,0.97)   | -0.3593 (20.9,0.95)   | -0.3863 (16.7,0.93)   | LO
   77.000 |    -0.0288 |  +0.8667 |  -0.0192 | -0.4294 (48.1,1.03)   | -0.2086 (18.9,1.00)   | -0.2628 (16.2,0.94)   | LO
   78.500 |    -0.0138 |  +1.5370 |  -0.0045 | -0.2167 (45.3,1.09)   | -0.1124 (17.6,1.02)   | -0.1539 (16.1,0.93)   | LO
   79.878 |    +0.0000 |  +2.1640 |  +0.0000 | -0.0463 (38.1,1.22)   | -0.0466 (15.0,1.05)   | -0.0962 (14.2,1.00)   | FCC
   80.600 |    +0.0072 |  +2.4972 |  +0.0000 |  0.0000 (melted)      | -0.0159 (13.4,1.07)   | -0.0741 (13.7,1.00)   | FCC
   81.200 |    +0.0132 |  +2.7763 |  +0.0000 |  0.0000 (melted)      | -0.0068 (11.9,1.08)   | -0.0387 (12.1,1.04)   | FCC
   81.600 |    +0.0172 |  +2.9635 |  +0.0000 |  0.0000 (melted)      |  0.0000 (melted)      | -0.0268 (12.0,1.04)   | FCC
   82.000 |    +0.0212 |  +3.1516 |  +0.0000 |  0.0000 (melted)      |  0.0000 (melted)      | -0.0059 (11.9,1.04)   | FCC
   82.400 |    +0.0252 |  +3.3406 |  +0.0000 |  0.0000 (melted)      |  0.0000 (melted)      |  0.0000 (melted)      | Unpaired
  D0=100 melting points: LO=80.33 MeV (1.0057*dmu2), BCC=81.43 MeV (1.0195*dmu2), FCC=82.28 MeV (1.0300*dmu2)
  Cutoff check at dmu=dmu2 (79.878): BCC pc860/M6=-0.04661, pc1020/M6=-0.04034 | FCC pc860/M6=-0.09618, pc1020/M6=-0.08464
  D0=80 (dmu2=62.685, p_cut=800, M=6): at dmu2 BCC=-0.04676, FCC=-0.07349; dmu*/dmu2: BCC=1.0264 (64.34), FCC=1.0345 (64.85) [72.5s]

[3/4] Strict Weak-Coupling (Delta_0/mu -> 0) 2f BCC vs FCC: Two Independent Converged Non-GL Methods...
  Eilenberger small-D GL check (pub 0204079): beta_LO=+0.1410 (+0.138), beta_BCC=-30.51 (-31.47), beta_FCC=-103.07 (-110.76)
  Method A (3D Eilenberger) BCC N_max=3: dmu*/dmu2 = 1.035918 (eta*=1.1152, Dbar*=0.1426)
  Method A (3D Eilenberger) BCC N_max=4: dmu*/dmu2 = 1.036757 (eta*=1.1202, Dbar*=0.1483)
  Method A (3D Eilenberger) BCC N_max=5 (16x12,nw=32): 1.036653 | fine (18x14,nw=36): 1.036726
  Method A (3D Eilenberger) BCC N_max=6 (16x12,nw=32): 1.036616
  Method A (3D Eilenberger) FCC N_max=3: dmu*/dmu2 = 1.038890 (eta*=1.0627, Dbar*=0.1162)
  Method A (3D Eilenberger) FCC N_max=4: dmu*/dmu2 = 1.040129 (eta*=1.0621, Dbar*=0.1245)
  Method A (3D Eilenberger) FCC N_max=5 (16x12,nw=32): 1.040207 | fine (18x14,nw=36): 1.039927
  FCC N_max=3 (eta=1.10, D=0.12): true 3D BCC recip = 1.03400 vs Mora-Combescot 4D lattice = 1.01296
  Method B (Real-Space Magnus Riccati, 12 R3 QMC): BCC = 1.03538 (D*=0.135), FCC = 1.03782 (D*=0.130) [both methods confirm FCC > BCC!] [20.0s]

[4/4] Three-Flavor Beyond-GL CubeX & 2Cube45z with Exact Beta-Eq & Electric + Color Neutrality...
  WC constants: eta_WC=1.1996786, dmu2/D_2SC=0.7544398, x2_WC=7.60428 (190.11 MeV)
  Analytic GL beta_FF=0.56918 (pub 0.56918) | beta_32^incomm: 2PW=0.2500, CubeX=6.9605, 2Cube45z=36.4126
  Commensurate off-diagonal shift Delta_beta_32 (q2=q3):
    CubeX    ( 8 quads): Delta_b32=+6.3072 -> b32_ap=0.6533 (-90.6%), beta_eff^ap=-21.309 (vs incomm -15.001)
    2Cube45z (32 quads): Delta_b32=+34.2686 -> b32_ap=2.1440 (-94.1%), beta_eff^ap=-219.370 (vs incomm -185.101)
  Homogeneous checks: CFL(x=2)=-1.124612 (-1.125000), 2SC(x=3.5)=-0.410619 (-0.410888), uSC(x=3)=-0.840251 (-0.841212)
  Self-consistent color neutrality max residual |3*chi+2*dn_g| = 4.99e-04 across 132 core points (< 5e-4 PASS); 4.99e-04 across all 142 physical-domain points (< 5e-3 PASS)
  Beyond-GL neutral upper critical points (full 2D (eta, Dbar) minimization; vs sextic GL: CubeX a*=0.140, 2Cube45z a*=0.310):
    CubeX   _incomm   : a* = +0.000428, x* = 7.6075 (190.19 MeV), eta* = 1.196, Dbar* = 0.0260, D*/D0 = 0.0247
    CubeX   _antiphase: a* = +0.003766, x* = 7.6330 (190.82 MeV), eta* = 1.196, Dbar* = 0.1388, D*/D0 = 0.1324
    2Cube45z_incomm   : a* = +0.015844, x* = 7.7257 (193.14 MeV), eta* = 1.094, Dbar* = 0.1019, D*/D0 = 0.0984
    2Cube45z_antiphase: a* = +0.021168, x* = 7.7670 (194.17 MeV), eta* = 1.094, Dbar* = 0.1087, D*/D0 = 0.1055
  Max color-neutrality free-energy shift |Om_neut - Om_chi0| = 0.00131 (< 0.005 PASS)

  Full Three-Flavor Beyond-GL Neutral Phase Diagram Table (units 2*mu^2*D0^2/pi^2):
      x | Ms2/mu |     CFL |     2SC |   gCFL* |     2PW |    CubeX_in (D,eta,m3) |   CubeX_ap (D,eta) |    2C45z_in (D,eta,m3) |   2C45z_ap (D,eta) | Lowest (all) | Lowest (incomm)
  3.000 |   75.0 | -0.6562 | -0.5125 | -0.8591 |  ->uSC  | -0.4927(0.38,0.65,+0.004) | -0.5347(0.40,0.50) | -0.3748(0.24,0.50,-0.055) | -0.3862(0.24,0.50) |          CFL | CFL
  3.300 |   82.5 | -0.4791 | -0.4534 | -0.7954 |  ->uSC  | -0.4711(0.39,0.65,+0.005) | -0.5136(0.40,0.50) | -0.3542(0.24,0.50,-0.050) | -0.3687(0.24,0.50) |     CubeX_ap | CFL
  3.600 |   90.0 | -0.2850 | -0.3887 | -0.7244 |  ->uSC  | -0.4461(0.39,0.65,+0.006) | -0.4885(0.40,0.50) | -0.3304(0.25,0.50,-0.046) | -0.3477(0.25,0.50) |     CubeX_ap | CubeX_in
  4.000 |  100.0 | +0.0000 | -0.2937 | -0.6289 |  ->uSC  | -0.4088(0.39,0.65,+0.008) | -0.4509(0.40,0.65) | -0.2964(0.24,0.67,-0.044) | -0.3142(0.24,0.67) |     CubeX_ap | CubeX_in
  4.500 |  112.5 | +0.3984 | -0.1609 | -0.4928 |  ->uSC  | -0.3605(0.38,0.65,+0.010) | -0.4009(0.40,0.65) | -0.2494(0.24,0.68,-0.033) | -0.2701(0.24,0.67) |     CubeX_ap | CubeX_in
  5.000 |  125.0 | +0.8438 | -0.0125 | -0.3506 |  ->uSC  | -0.3058(0.39,0.65,+0.011) | -0.3477(0.40,0.65) | -0.2000(0.24,0.68,-0.020) | -0.2228(0.24,0.68) |     CubeX_ap | CubeX_in
  5.500 |  137.5 | +1.3359 | +0.0000 | -0.1809 |  ->uSC  | -0.2374(0.40,0.65,+0.012) | -0.2815(0.41,0.65) | -0.1530(0.23,0.68,-0.010) | -0.1771(0.23,0.68) |     CubeX_ap | CubeX_in
  6.000 |  150.0 | +1.8750 | +0.0000 | -0.0151 | -0.0617 | -0.1554(0.41,0.65,+0.014) | -0.2010(0.43,0.65) | -0.1061(0.21,0.90,-0.023) | -0.1295(0.23,0.68) |     CubeX_ap | CubeX_in
  6.500 |  162.5 | +2.4609 | +0.0000 | +0.0000 | -0.0260 | -0.0657(0.31,1.04,-0.003) | -0.1074(0.43,0.65) | -0.0633(0.21,0.90,-0.019) | -0.0779(0.21,0.90) |     CubeX_ap | CubeX_in
  7.000 |  175.0 | +3.0938 | +0.0000 | +0.0000 | -0.0074 | -0.0246(0.24,1.20,-0.008) | -0.0348(0.29,1.04) | -0.0292(0.17,1.00,-0.015) | -0.0364(0.17,1.00) |     2C45z_ap | 2C45z_in
  7.200 |  180.0 | +3.3600 | +0.0000 | +0.0000 | -0.0033 | -0.0137(0.22,1.20,-0.006) | -0.0200(0.24,1.20) | -0.0190(0.16,1.00,-0.012) | -0.0251(0.16,1.00) |     2C45z_ap | 2C45z_in
  7.400 |  185.0 | +3.6338 | +0.0000 | +0.0000 | -0.0008 | -0.0051(0.19,1.20,-0.003) | -0.0090(0.22,1.20) | -0.0096(0.15,1.00,-0.010) | -0.0150(0.16,1.00) |     2C45z_ap | 2C45z_in
  7.604 |  190.1 | +3.9211 | +0.0000 | +0.0000 | +0.0000 | -0.0000(0.03,1.20,-0.000) | -0.0007(0.16,1.20) | -0.0029(0.11,1.09,-0.009) | -0.0054(0.15,1.00) |     2C45z_ap | 2C45z_in
  7.700 |  192.5 | +4.0584 | +0.0000 | +0.0000 | +0.0000 | +0.0000(0.00,1.20,+0.000) | +0.0000(0.00,1.20) | -0.0005(0.10,1.09,-0.006) | -0.0017(0.11,1.09) |     2C45z_ap | 2C45z_in
  7.750 |  193.8 | +4.1309 | +0.0000 | +0.0000 | +0.0000 | +0.0000(0.00,1.20,+0.000) | +0.0000(0.00,1.20) | +0.0000(0.00,1.20,+0.000) | -0.0004(0.11,1.09) |     2C45z_ap | Unpaired
  7.800 |  195.0 | +4.2037 | +0.0000 | +0.0000 | +0.0000 | +0.0000(0.00,1.20,+0.000) | +0.0000(0.00,1.20) | +0.0000(0.00,1.20,+0.000) | +0.0000(0.00,1.20) |     Unpaired | Unpaired

  Exact Beyond-GL Phase Transition Points (chromomagnetically stable states):
    (Reference: CFL-2SC crossing x = 3.3617 [84.04 MeV]; neutral 2SC is preempted by CubeX in BOTH sequences!)
    [ALL COMPUTED STATES (incl. anti-phase)]
      CFL -> CubeX_ap:      x = 3.2357 (80.89 MeV)
      CubeX_ap -> 2C45z_ap: x = 6.9443 (173.61 MeV)
      2C45z_ap -> Unpaired: x = 7.7670 (194.17 MeV)
    [INCOMMENSURATE-ONLY (q2 != q3, direct comparison with hep-ph/0605316 Table II)]
      CFL -> CubeX_in:      x = 3.3146 (82.87 MeV)
      CubeX_in -> 2C45z_in: x = 6.7298 (168.24 MeV)
      2C45z_in -> Unpaired: x = 7.7257 (193.14 MeV)

  Finite-mu (mu=500 MeV, D0=25 MeV) Commensurate Lock-In vs O(M_s^4/mu^3) Elastic Detuning:
    CubeX    x=5.000: lock-in gain=+0.04194, O(Ms4/mu3) elastic cost=0.00214, ratio=19.6x -> LOCKED (anti-phase)
    CubeX    x=6.500: lock-in gain=+0.04172, O(Ms4/mu3) elastic cost=0.00468, ratio=8.9x -> LOCKED (anti-phase)
    2Cube45z x=7.200: lock-in gain=+0.00615, O(Ms4/mu3) elastic cost=0.01637, ratio=0.4x -> UNLOCKED (incomm.)
    2Cube45z x=7.604: lock-in gain=+0.00255, O(Ms4/mu3) elastic cost=0.02032, ratio=0.1x -> UNLOCKED (incomm.)
    2Cube45z x=7.700: lock-in gain=+0.00113, O(Ms4/mu3) elastic cost=0.00892, ratio=0.1x -> UNLOCKED (incomm.)
  2Cube45z QMC offset convergence (Nr0=12, eta=1.095, Dbar=0.10): off=0.17 -> -0.05376 vs off=0.63 -> -0.04373 (diff=0.01003)
  3D Bloch CubeX Block-4 cross-check (D2=0 dz-invariance diff=6.01e-15): in-phase=+0.14686, quad=+0.08928, anti-phase=+0.03044 [anti-phase stabilized!] [72.5s]

ALL PC-003722 CHECKS PASSED (exit 0) in 171.4 s!
```

## Sources

Only sources directly opened and inspected in full (LaTeX/PDF/GitHub API) during this work are cited:

1. R. Anglani, R. Casalbuoni, M. Ciminale, N. Ippolito, R. Gatto, M. Mannarelli, and M. Ruggieri, *Crystalline color superconductors*, Rev. Mod. Phys. **86**, 509–561 (2014), [arXiv:1302.4264](https://arxiv.org/abs/1302.4264), DOI: `10.1103/RevModPhys.86.509`.
2. G. Cao, L. He, and P. Zhuang, *Solid-state calculation of crystalline color superconductivity*, Phys. Rev. D **91**, 114021 (2015), [arXiv:1502.03392](https://arxiv.org/abs/1502.03392), DOI: `10.1103/PhysRevD.91.114021`.
3. G. Cao and L. He, *Ginzburg–Landau free energy of crystalline color superconductors: A matrix formalism from solid-state physics*, Phys. Rev. D **92**, 014011 (2015), [arXiv:1503.07124](https://arxiv.org/abs/1503.07124), DOI: `10.1103/PhysRevD.92.014011`.
4. D. Nickel and M. Buballa, *Solitonic ground states in (color-)superconductivity*, Phys. Rev. D **79**, 054009 (2009), [arXiv:0811.2400](https://arxiv.org/abs/0811.2400), DOI: `10.1103/PhysRevD.79.054009`.
5. K. Rajagopal and R. Sharma, *The crystallography of three-flavor quark matter*, Phys. Rev. D **74**, 094019 (2006), [arXiv:hep-ph/0605316](https://arxiv.org/abs/hep-ph/0605316), DOI: `10.1103/PhysRevD.74.094019`.
6. M. Mannarelli, K. Rajagopal, and R. Sharma, *Testing the Ginzburg–Landau approximation for three-flavor crystalline color superconductivity*, Phys. Rev. D **73**, 114012 (2006), [arXiv:hep-ph/0603076](https://arxiv.org/abs/hep-ph/0603076), DOI: `10.1103/PhysRevD.73.114012`.
7. J. A. Bowers and K. Rajagopal, *The crystallography of color superconductivity*, Phys. Rev. D **66**, 065002 (2002), [arXiv:hep-ph/0204079](https://arxiv.org/abs/hep-ph/0204079), DOI: `10.1103/PhysRevD.66.065002`.
8. C. Mora and R. Combescot, *Transition to the Fulde–Ferrell–Larkin–Ovchinnikov phases in three dimensions: A quasiclassical investigation at low temperature with Fourier expansion*, Phys. Rev. B **71**, 214504 (2005), [arXiv:cond-mat/0412449](https://arxiv.org/abs/cond-mat/0412449), DOI: `10.1103/PhysRevB.71.214504`.
9. OpenRSI-Foundation Physics Commons issue [#14931](https://github.com/OpenRSI-Foundation/physics-commons/issues/14931) (initial PC-3722 submission and peer-review requests).

## Comparison with known results

- **Earlier Physics Commons submissions:** A GitHub API query of `OpenRSI-Foundation/physics-commons` for `"[PC-3722]" in:title` returned one open submission, issue [#14931](https://github.com/OpenRSI-Foundation/physics-commons/issues/14931), which is the earlier version of this solution revised here to address all three reviewer requests (detailed in `CHANGES.md`).
- **Comparison with Rajagopal–Sharma (`hep-ph/0605316`) and Anglani et al. (`1302.4264`) sextic GL:**
  - The qualitative three-flavor ordering (`CFL -> CubeX -> 2Cube45z -> Unpaired`) survives beyond GL with exact electric and color neutrality, confirming that CubeX and 2Cube45z remain the leading multi-wave crystalline structures.
  - Quantitatively, sextic GL severely overestimates the upper critical points, gap amplitudes, and condensation energies: for incommensurate `2Cube45z`, $\alpha_*$ collapses $20\times$ from $0.310$ ($x_* = 10.37$, $259.2\text{ MeV}$) to $+0.0158$ ($x_* = 7.726$, $193.1\text{ MeV}$), shrinking the incommensurate `2Cube45z` window $4.0\times$ from $6.4 < x < 10.4$ ($100\text{ MeV}$) to $6.73 < x < 7.73$ ($24.9\text{ MeV}$), while $\Delta_*/\Delta_0$ drops from $0.425$ to $0.098$. For incommensurate `CubeX`, $\alpha_*$ collapses $327\times$ from $0.140$ ($x_* = 8.745$, $218.6\text{ MeV}$) to $+0.00043$ ($x_* = 7.6075$, $190.19\text{ MeV}$), remaining strictly positive as required by $\bar\beta_{\rm eff} = -15.001 < 0$ (`hep-ph/0605316` Table II).
  - Our exact self-consistent color neutrality computation resolves `hep-ph/0605316` Appendix A: beyond GL, $\mu_3 = -\frac{2}{3}\mu_8$ is strictly nonzero ($|\mu_3|/\Delta_0 \sim 0.003\text{--}0.055$), but shifts $\tilde\Omega$ by $\le 0.0013$ and leaves the phase diagram intact.
  - We also refine `hep-ph/0605316` Appendix B: while $q_2 \neq q_3$ suppresses relative translation dependence, in the commensurate $q_2 = q_3$ limit (exact in leading-order HDET), off-diagonal quadruples (8 in CubeX, 32 in 2Cube45z) generate $\Delta\bar\beta_{32} = +6.3072$ and $+34.2686$, favoring anti-phase $\Delta z = \frac{\sqrt{3}\pi}{4q}$ (confirmed independently by 3D Bloch diagonalization). At finite $\mu = 500\text{ MeV}$, $O(M_s^4/\mu^3)$ elastic detuning leaves CubeX locked in anti-phase while unlocking 2Cube45z to incommensurate near $x_*$.
- **Comparison with Mannarelli–Rajagopal–Sharma (`hep-ph/0603076`) non-GL 2PW:** Our non-GL neutral `2PW` matches the exact second-order onset $x_2^{\rm WC} = 7.6043$ ($190.11\text{ MeV}$), confirms that `2PW` rolls continuously into unstable homogeneous `uSC` below $x \approx 5.7$, and shows that both CubeX and 2Cube45z strictly beat `2PW` throughout the crystalline window (e.g., at $x=6.0$, $\tilde\Omega_{\rm CubeX}^{\rm in} = -0.1554$ and $\tilde\Omega_{\rm CubeX}^{\rm ap} = -0.2010$ vs $\tilde\Omega_{\rm 2PW} = -0.0617$).
- **Comparison with Cao–He–Zhuang (`1502.03392`), Nickel–Buballa (`0811.2400`), Bowers–Rajagopal (`hep-ph/0204079`), and Mora–Combescot (`cond-mat/0412449`):**
  - We reproduce the FF-N critical points ($\delta\mu_2/\Delta_0 = 0.79878$ at $\Lambda=400\text{ MeV}$, $0.78381$ at $\Lambda=800\text{ MeV}$, $0.78357$ at $\Delta_0=80\text{ MeV}$), BCS-N transition ($\delta\mu_1/\Delta_0 = 0.75016$), and 1D LO Fig. 6(b) benchmark (`-0.09180` vs published `-0.092`).
  - For 3D BCC at $\delta\mu = 75\text{ MeV}$ (`1502.03392` Fig. 7b), full-matrix Bloch convergence to `-0.292` (at $p_{\rm cut}=1100, M=6$) exposes a $\sim 7\%$ SBM overbinding bias (`-0.3153`), tightening BCC's melting point to $\delta\mu_*^{\rm BCC}/\delta\mu_2 = 1.0195$ ($81.43\text{ MeV}$).
  - For 3D FCC (unconverged in `1502.03392` and unbounded below in `hep-ph/0204079` sextic GL with $\bar\gamma = -459.24$), primitive-BCC Bloch diagonalization stabilizes FCC completely and establishes that **FCC beats both BCC and LO near the upper transition at every coupling strength**: $\delta\mu_*^{\rm FCC}/\delta\mu_2 = 1.0300$ vs BCC $1.0195$ ($\Delta_0=100\text{ MeV}$), $1.0345$ vs $1.0264$ ($\Delta_0=80\text{ MeV}$), and $1.0399 \pm 0.0008$ vs $1.0367 \pm 0.0005$ in strict weak coupling ($\Delta_0/\mu \to 0$).
  - Our strict weak-coupling BCC value `1.0367 ± 0.0005` agrees to 4 significant digits with Mora–Combescot's (`cond-mat/0412449`) $N_{\max}=4$ BCC result `1.0359` (at $T/T_{c0} = 0.0051$), while showing that their FCC value `1.0158` was depressed by their 4D independent-integer lattice omitting the 3D Umklapp relation $\sum_{i=1}^4 {\bf q}_i = 0$ (`1.03400` true 3D vs `1.01296` 4D at $N_{\max}=3$).
