# Anisotropic Joule-Cone Analysis and Two-Regime Closure of the Low-Pm Fluctuation Dynamo

## Result

We establish an analytical, anisotropic spectral-closure, and well-resolved sub-resistive QSMHD characterization of saturation balance, spectral structure, dissipation partitioning, and sub-resistive increment scaling for the homogeneous, isotropic, incompressible nonhelical fluctuation dynamo at fixed $\mathrm{Pm} = \nu/\eta \ll 1$ and $\mathrm{Rm} = UL/\eta \gg \mathrm{Rm}_c$. We explicitly distinguish **parameter-free exact results** (Theorems 1, 2(a), 3, and 4(2)) from **closure-dependent numerical results** whose scaling exponents depend on chosen closure constants $(c_\theta, c_\perp)$:

1. **Parameter-free linear-MHD sub-resistive branch structure, cone continuity at $k_\eta$, and diagnosis of isotropic EDQNM failure (Theorem 1 + Module 2):**
   - For small-scale fluctuations ($k \gg k_M$) in a locally smooth saturated dynamo field $v_A = \sqrt{2E_M} = \sqrt{\chi}\,U$ ($\mu = \hat{\bm{k}}\cdot\hat{\bm{b}}_0$), the linearized incompressible MHD dispersion relation splits sharply at the branch cosine $\mu_*(k) = \frac{1-\mathrm{Pm}}{2}\frac{k}{k_A}$ ($k_A \equiv v_A/\eta$): propagating Alfvén waves ($|\mu| > \mu_*$) obey exact equipartition $|\bm{b}_{\bm{k}}|^2/|\bm{u}_{\bm{k}}|^2 \equiv 1$ and viscous-to-resistive dissipation ratio $D_\nu/D_\eta \equiv \mathrm{Pm}$, whereas non-propagating slow-Joule modes ($|\mu| < \mu_*$, $r = \mu/\mu_*$) obey $R_{\text{slow}}(r) = \frac{1-\sqrt{1-r^2}}{1+\sqrt{1-r^2}} < 1$, amplitude damping $\Gamma_{\text{slow}} = \nu k^2 + \frac{\gamma_J\mu^2}{1-\mathrm{Pm}}\frac{2}{1+\sqrt{1-r^2}}$ ($\gamma_J \equiv v_A^2/\eta$), and $D_{\nu,\text{slow}}/D_{\eta,\text{slow}} = \mathrm{Pm}/R_{\text{slow}} \gg \mathrm{Pm}$ as $|\mu|\to 0$ (verified to $\le 2.62\times 10^{-15}$).
   - At the resistive cutoff $k_\eta = (\varepsilon_T/\eta^3)^{1/4}$, three characteristic cone angles coincide identically: the Goldreich–Sridhar critical-balance angle $\mu_{\text{CB}}(k_\eta) = \gamma_{\text{nl}}(k_\eta)/(k_\eta v_A)$, the sub-resistive Joule-escape angle $\mu_{\text{esc}}(k_\eta) = \sqrt{\gamma_{\text{nl}}(k_\eta)/\gamma_J}$, and $\frac{2}{1-\mathrm{Pm}}\mu_*(k_\eta)$ all equal $k_\eta/k_A = \chi^{-1/2}\mathrm{Rm}^{-1/4}$ (verified to $3.90\times 10^{-16}$), while the field-line curvature floor $\mu_{\min}(k_\eta) \sim k_M/k_\eta \sim \mathrm{Rm}^{-3/4} \ll \mu_{\text{esc}}(k_\eta)$ does not close the cone. Simultaneously, the magnetic Taylor wavenumber obeys the exact identity $k_{\lambda,B} \equiv (\langle J^2\rangle/\langle B^2\rangle)^{1/2} = f_M^{1/2} k_{\parallel,\eta}$ ($f_M = \varepsilon_M/\varepsilon_T$, verified to $4.92\times 10^{-16}$).
   - We prove analytically and verify numerically via vectorized isotropic MHD EDQNM (Module 2) that the truncation of $E(k)$ at $k_\eta$ and the linear scaling $\varepsilon_K/\varepsilon_M \approx \mathrm{Pm}$ in isotropic EDQNM (Irshad, Subramanian & Bhat 2026) are caused fundamentally by **angular isotropization** ($\mu^2 \to 1/3$), not merely the symmetric $(\nu+\eta)k^2$ triad damping in Eq. (20) of Irshad et al. (2026). Even after replacing $(\nu+\eta)k^2$ by separate viscous/resistive damping (`SEP`) and removing Alfvén damping from $T^V_{VV}$ (`SEP+noAlfVVV`), isotropic EDQNM at $\mathrm{Pm}=10^{-3}, \mathrm{Rm}\approx 759\text{--}971$ still locks $E(k)\approx M(k)$ across $k_\eta < k < k_A/(2\sqrt{3})$ ($M/E = 0.790\text{--}0.925$ at $k = 512$ with $E$ suppressed to $10^{-13}\text{--}10^{-8}$) and enforces $\varepsilon_K/\varepsilon_M = (0.984\text{--}1.109)\,\mathrm{Pm}$.

2. **Sub-resistive differential identities, angular Fokker–Planck two-regime structure, and closure-constant sensitivity (Theorem 2 + Module 3 + Module 4):**
   - **Parameter-free sub-resistive identities (Theorem 2(a)):** For $k_\eta \ll k \ll k_\nu$, steady sub-resistive balance gives $-T_u(k) = 2\eta k^2 M(k) = 2\gamma_J\langle\mu^2\rangle_k E_K(k) = -d\Pi_K/dk > 0$ and $M(k) = \frac{1}{2\eta k^3}(-d\Pi_K/d\ln k)$, establishing strictly negative spectral Lorentz work $T_u(k) < 0$ at all $k > k_\eta$ (consistent with the absence of a small-scale reversed dynamo at $\mathrm{Pm} < 0.1$ in Brandenburg & Rempel 2019).
   - **Conditional two-regime structure (Theorem 2(b)):** Modeling triad-conserving angular diffusion inside a narrow sub-resistive cone via $D_\mu = c_\theta \langle\mu^2\rangle_k \gamma_{\text{nl}}(k)$ (with an unclosed dimensionless angular-scattering constant $c_\theta$) gives a self-consistent Sturm–Liouville ground state at $N(k) = \gamma_J/\gamma_{\text{nl}}(k) \gg 1$ with $\langle\mu^2\rangle_k = \frac{c_\theta}{2}N(k)^{-1}$ and $\Lambda_0 = 2\gamma_J\langle\mu^2\rangle_k = c_\theta\gamma_{\text{nl}}(k)$ (verified numerically to $\le 0.05\%$ across $c_\theta \in \{0.175, 0.35, 0.70\}$ at $N=2500$). For a constant sub-resistive flux-decay exponent $\sigma_J = -d\ln\Pi_K/d\ln k$ (which scales with $c_\theta$ and is therefore **not** fixed from first principles), this yields $\Pi_K \propto (k/k_\eta)^{-\sigma_J}$, $E_K \propto k^{-(5+2\sigma_J)/3}$, $M \propto k^{-(3+\sigma_J)}$ for $k_\eta \ll k \ll \min(k_J, k_\nu)$, and separates two asymptotic low-$\mathrm{Pm}$ regimes across $\Lambda_J(\sigma_J) \equiv \mathrm{Pm}^{\frac{2-\sigma_J}{4+\sigma_J}}\chi\mathrm{Rm}^{1/2} = 1$:
     - **Regime I ($\Lambda_J \ll 1$, $k_\eta \ll k_J \ll k_\nu$):** turbulence re-isotropizes above $k_J$, restoring Kolmogorov $E_K \propto k^{-5/3}$ and isotropic Golitsyn $M(k) \propto (v_A^2/\eta^2)\varepsilon_K^{2/3}k^{-11/3}$ for $k_J < k < k_\nu$, while $f_K \equiv \varepsilon_K/\varepsilon_T$ approaches an $\mathrm{Rm}$-dependent floor $\sim (\chi\mathrm{Rm}^{1/2})^{-3\sigma_J/(2-\sigma_J)}$.
     - **Regime II ($\Lambda_J \gg 1$, $k_\eta \ll k_\nu \ll k_J$, the fixed-$\mathrm{Pm}\ll 1, \mathrm{Rm}\to\infty$ limit):** the sub-resistive range stays inside the anisotropic Joule cone, giving the conditional closure law
       $$f_K \equiv \frac{\varepsilon_K}{\varepsilon_T} \propto \begin{cases} \mathrm{Pm}^{\frac{3\sigma_J}{4+\sigma_J}}, & 0 < \sigma_J < 2, \\ \mathrm{Pm}\ln(\mathrm{Pm}^{-1}), & \sigma_J = 2, \\ \mathrm{Pm}, & \sigma_J > 2, \end{cases}$$
       where $\varepsilon_K/\varepsilon_M = f_K/(1 - f_K)$ shares the same exponent asymptotically only when $f_K \ll 1$, and is steeper over finite $\mathrm{Pm}$ where $f_K$ is not negligible.
   - **2D $(k,\mu)$ anisotropic closure results with chosen constants and full sensitivity map (Module 3):** Integrating the unsplit, strictly energy-conserving ($\le 10^{-14}$), steady-state ($\text{res} < 2\times 10^{-6}$) 2D $(k,\mu)$ closure demonstrates two key findings:
     1. **Matched-$c_\theta$ ablation ($\mathrm{Rm}\approx 840$, fixed $c_\theta = 0.35$ across all anisotropic runs):** At $\mathrm{Pm} = 10^{-3}$, isotropic closure (`ISO`, $N_\mu = 1$) gives $\varepsilon_K/\varepsilon_M = 0.00111$; angular resolution alone (`ANISO-noGS`, $c_\perp = 0$, $c_\theta = 0.35$) raises this $4.3\times$ to **`0.00474`** ($f_K = 0.00472$); adding inertial-range perpendicular-cascade focusing (`GS-ANISO`, $c_\perp = 2.0$, $c_\theta = 0.35$) raises it a further $16.0\times$ to **`0.07607`** ($f_K = 0.07070$, $68.5\times$ larger than `ISO`). At $\mathrm{Pm} = 10^{-4}$, the matched-$c_\theta=0.35$ values are `0.00011` (`ISO`), `0.00214` (`ANISO-noGS`, $19.4\times$ `ISO`), and `0.05480` (`GS-ANISO`, $25.6\times$ `ANISO-noGS`, $498\times$ `ISO`).
     2. **Closure-constant dependence (NOT a parameter-free prediction):** At $\eta = 10^{-5}$ ($\mathrm{Rm} \approx 8.5\times 10^4$) over $\mathrm{Pm} \in [0.002, 0.2]$, the fitted dissipation exponents vary strongly with both the angular-scattering constant $c_\theta$ and the inertial perpendicular-focusing constant $c_\perp$:
        - Fixed $c_\perp = 2.0$, varying $c_\theta \in \{0.175, 0.35, 0.70\}$: $\varepsilon_K/\varepsilon_T$ scales as $\mathrm{Pm}^{\mathbf{0.188}}$, $\mathrm{Pm}^{\mathbf{0.302}}$, $\mathrm{Pm}^{\mathbf{0.634}}$, while $\varepsilon_K/\varepsilon_M$ from the same runs scales as $\mathrm{Pm}^{\mathbf{0.242}}$, $\mathrm{Pm}^{\mathbf{0.360}}$, $\mathrm{Pm}^{\mathbf{0.684}}$.
        - Fixed $c_\theta = 0.35$, varying $c_\perp \in \{1.0, 2.0, 4.0\}$: $\varepsilon_K/\varepsilon_T$ scales as $\mathrm{Pm}^{\mathbf{0.732}}$, $\mathrm{Pm}^{\mathbf{0.302}}$, $\mathrm{Pm}^{\mathbf{0.152}}$, while $\varepsilon_K/\varepsilon_M$ scales as $\mathrm{Pm}^{\mathbf{0.777}}$, $\mathrm{Pm}^{\mathbf{0.360}}$, $\mathrm{Pm}^{\mathbf{0.210}}$.
        - Over the deeper window $\mathrm{Pm} \in [10^{-4}, 10^{-2}]$ (where $f_K \ll 1$, so $\varepsilon_K/\varepsilon_T$ and $\varepsilon_K/\varepsilon_M$ nearly coincide and $k$-cascade advection further resists cone re-opening), the baseline $(c_\theta=0.35, c_\perp=2.0)$ exponents flatten to $f_K \propto \mathrm{Pm}^{0.178}$ and $\varepsilon_K/\varepsilon_M \propto \mathrm{Pm}^{0.192}$.
        - The baseline pair $(c_\theta = 0.35, c_\perp = 2.0)$ is a **calibrated closure choice** (selected so the MHD inertial cone follows Goldreich–Sridhar scaling $\langle\mu^2\rangle_{\text{MHD}} \propto k^{-0.69}$ and the normalized $\varepsilon_K/\varepsilon_M$ drop from $\mathrm{Pm}=1$ to $0.5$ matches Brandenburg 2014 resolved Run Y6 within $3.7\%$: $0.659$ vs. $0.684$); at these chosen constants it yields $\chi \to 0.258$, $k_M/k_V \approx 2.27\text{--}2.30$, sub-resistive $E_K \propto k^{-1.97}$, $M \propto k^{-3.95}$, and strictly negative $T_u(k) \le 0$ at all $k$.
   - **Well-resolved 3D sub-resistive QSMHD DNS (Module 4, $48^3$, $k_{\max} = 16$, $k_\nu \in [4.28, 8.76]$, $k_{\max}/k_\nu \in [1.83, 3.74]$):** Demonstrates a sharp topological contrast in sub-resistive Joule damping: in a uniform-$\bm{B}_0$ periodic box, $k_z=0$ modes form a Joule-free 2D3C manifold in which $u_\parallel$ cascades forward as a passive scalar ($E_{k_z=0}/E = 0.811$, $E_{\parallel,\text{hi}}/E_{\text{hi}} = 0.906$, $f_K = 0.1857$ at $N_f = 12.65$), whereas forbidding $k_z=0$ (mimicking curved dynamo field lines with nonzero magnetic shear $k_{\lambda,B} = f_M^{1/2}k_{\parallel,\eta}$) suppresses $f_K$ by $3.74\times$ to $0.0497$ while preserving strong parallel polarization ($E_{\parallel,\text{hi}}/E_{\text{hi}} = 0.553$). *(Note: Previously included under-resolved $36^3$ 3D fluctuation-dynamo runs, which had $k_{\max}=12 < k_\eta \approx 16\text{--}18 < k_\nu \approx 18\text{--}45$, have been completely withdrawn from verification and results.)*

3. **Parameter-free saturation stretching identity, scale-separated production–dissipation balance, and tearing threshold (Theorem 3):**
   - From exact steady-state incompressible MHD identities ($\varepsilon_K = 2\nu S_{\text{rms}}^2$, verified to $5.21\times 10^{-16}$ on our well-resolved $48^3$ QSMHD flow, and $\varepsilon_M = 2E_M\Gamma_{\text{str}}^{\text{sat}}$), we prove the parameter-free identity
     $$\alpha_{\text{str}}^{\text{sat}} \equiv \frac{\Gamma_{\text{str}}^{\text{sat}}}{S_{\text{rms}}} = \frac{f_M}{\chi\sqrt{f_K}}\,\mathrm{Re}_\varepsilon^{-1/2} = \frac{f_M}{\chi\sqrt{f_K}}\,\mathrm{Pm}^{1/2}\,\mathrm{Rm}_\varepsilon^{-1/2}, \qquad \mathrm{Re}_\varepsilon \equiv \frac{2E_K^2}{\nu\varepsilon_T}.$$
     Evaluated directly on Brandenburg (2014) $512^3$ nonhelical dynamo DNS Table 1, this gives $\alpha_{\text{str}}^{\text{sat}} = 0.0430$ (resolved Run Y5, $\mathrm{Pm}=1.0$) and $0.0364$ (resolved Run Y6, $\mathrm{Pm}=0.5$). Because sub-resistive stretching ($k > k_\eta$) burns locally into Ohmic heat and $\Gamma_{\text{str}}^{\text{sat}}/S_{\text{rms}}(k\le k_\eta) \sim (f_M/\chi)\mathrm{Rm}^{-1/2} \to 0$, saturation at $\mathrm{Pm}\ll 1$ involves a scale-separated combination: (i) Lorentz suppression and Alfvénization of inertial-range stretching ($k_M < k < k_\eta$) shifting net dynamo production to outer scales $k \lesssim k_M$; (ii) sub-resistive anisotropic Joule braking ($k_\eta < k < k_\nu$) dissipating kinetic flux locally into Ohmic heat without amplifying $\bm{B}_{<k_\eta}$; and (iii) secondary tearing disruption inside the MHD inertial range ($k_R \sim L^{-1}\mathrm{Rm}^{1/3}$ to $k_D \sim L^{-1}\mathrm{Rm}^{41/63}$) only at asymptotically high $\mathrm{Rm} \gtrsim 10^4\text{--}10^5$ (Schekochihin 2022 Sec. 13.3 island number $N \sim \mathrm{Rm}^{1/6} \gg 1$).

4. **Low-$\mathrm{Pm}$ sub-resistive increment scaling and intermittency reversal (Theorem 4, corrected):**
   - **(1) Space-filling outer-scale field:** Absence of a sub-viscous smooth-flow stretching band ($\ell_\eta > \ell_\nu$) with outer-scale saturation $k_M \sim O(k_f)$ yields $K_B = \langle B^4\rangle/\langle B^2\rangle^2 = O(1)$ and $f_V = P(B^2 > \langle B^2\rangle) = O(0.3\text{--}0.4)$.
   - **(2) Exact sub-resistive increment locality & non-suppression (corrected; previous ordinary-increment $\zeta_p^b = p + \zeta_p^u$ and factor-of-4 suppression claims withdrawn):** For any steep sub-resistive magnetic spectrum $E_M(k) \propto k^{-s}$ with $s > 3$ (both Golitsyn $s = 11/3$ and strong-Joule $s = 3 + \sigma_J$), **ordinary first-order increments** $\delta\bm{b}_r = \bm{b}(\bm{x}+\bm{r}) - \bm{b}(\bm{x})$ at $\ell_\nu \ll r \ll \ell_\eta$ are UV-insensitive and dominated by smooth resistive-scale gradients ($\delta\bm{b}_r \simeq (\bm{r}\cdot\nabla)\bm{b}_{\le k_\eta}$), giving $\zeta_p^{(1),b} = p$ and scale-independent flatnesses $F_{2n}^{(1),b}(r) = O(1)$ (NOT $p + \zeta_p^u$). To probe local sub-resistive fluctuations when $3 < s < 5$, one must cancel the linear gradient via **second-order increments** $\delta^{(2)}\bm{b}_r = \bm{b}(\bm{x}+\bm{r}) - 2\bm{b}(\bm{x}) + \bm{b}(\bm{x}-\bm{r})$ (kernel $K_2(kr) = \frac{1}{5}(kr)^4 + O((kr)^6)$) or **magnetic-gradient/current increments** $\delta(\nabla\bm{b})_r$ (spectrum $k^2 E_M(k) \propto k^{-(s-2)}$). Under Golitsyn slaving ($\nabla\bm{b} = \eta^{-1}\nabla(-\nabla^2)^{-1}(\bm{B}_0\cdot\nabla)\bm{u}$, an order-$0$ Calderón–Zygmund operator on $\bm{u}$), these local observables satisfy $\zeta_p^{(\nabla b)} = \zeta_p^u$ and $\zeta_p^{(2),b} = p + \zeta_p^u$, and in **both** cases the scale-dependent flatness and hyperflatness ratios $F_{2n}^{(2),b}(r) \propto F_{2n}^{(\nabla b)}(r) \propto r^{\zeta_{2n}^u - n\zeta_2^u} \propto F_{2n}^u(r)$ inherit the **same** intermittency anomaly as the sub-resistive velocity field—with **no** factor-of-4 intermittency suppression (verified via exact Parseval quadrature and a synthetic intermittent Golitsyn ensemble in Module 1).
   - **(3) Current-vs.-vorticity flatness reversal:** Because $k^2 E_M(k)$ terminates at $k_\eta$ whereas $k^2 E_K(k)$ continues across the sub-resistive cascade $[k_\eta, k_\nu]$, vorticity flatness accumulates over an additional scale factor $k_\nu/k_\eta$ ($\sim \mathrm{Pm}^{-3/(4+\sigma_J)}$ in Regime II, or $\mathrm{Pm}^{-3/4} f_K^{1/4}$ in Regime I), yielding $F_\omega / F_J \gg 1$ at $\mathrm{Pm}\ll 1$ and explaining the intermittency crossover observed by Sahoo, Perlekar & Pandit (2011).

## Claim

partial result

## Which open part

PC-005918 asks, for a nonhelically forced incompressible fluctuation dynamo at fixed $\mathrm{Pm} \ll 1$ and $\mathrm{Rm} \gg \mathrm{Rm}_c$: (i) which nonlinear processes set the saturation level, (ii) how saturated $E_K(k)$, $E_M(k)$, $k_M$, and field intermittency scale asymptotically, and (iii) whether inertial-range Lorentz suppression of stretching, disruption of magnetic structures, or other processes account for the production–dissipation balance.

Prior literature left four specific open gaps (Schekochihin 2022 Sec. 13.1 & 13.3–13.4; Warnecke et al. 2023; Irshad et al. 2026 and Challenge #10212; Jiang et al. 2026 Sec. 4.2 item 2):
1. **Resolved here (exact proof + numerical isolation):** Why isotropic EDQNM (Irshad et al. 2026) truncates $E_K(k)$ at $k_\eta$ and yields $\varepsilon_K/\varepsilon_M \approx \mathrm{Pm}$, contradicting 3D DNS.
2. **Partially resolved here (exact linear/differential identities + two-regime closure framework with explicit constant sensitivity):** How anisotropic Goldreich–Sridhar inertial-range focusing connects continuously to a sub-resistive Joule-escape cone at $k_\eta$, separating finite-$\mathrm{Rm}$ Regime I ($\Lambda_J \ll 1$) from asymptotic fixed-$\mathrm{Pm}\ll 1, \mathrm{Rm}\to\infty$ Regime II ($\Lambda_J \gg 1$), and expressing the closure spectral/dissipation exponents conditionally in terms of $\sigma_J$ (with full sensitivity to chosen closure constants $(c_\theta, c_\perp)$ mapped explicitly).
3. **Partially resolved here (exact steady-state stretching identity + scale-hierarchy analysis):** The exact scale-separated production–dissipation balance ($\alpha_{\text{str}}^{\text{sat}} \propto \mathrm{Pm}^{1/2}\mathrm{Rm}_\varepsilon^{-1/2}$, sub-resistive local Ohmic cancellation, and $\mathrm{Rm} \gtrsim 10^4\text{--}10^5$ threshold for secondary tearing).
4. **Partially resolved here (exact increment-locality theorem + multifractal flatness-reversal scaling):** Rigorous explanation of why ordinary first-order magnetic increments below $\ell_\eta$ are smooth ($\zeta_p^{(1),b} = p$), why local second-order and gradient increments inherit the full velocity intermittency without suppression, and why $F_\omega/F_J \gg 1$ at $\mathrm{Pm} \ll 1$.

**Remaining genuinely open parts** (why this is claimed as a `partial result`):
- (a) Determining the sub-resistive angular-scattering rate $c_\theta$ (hence $\sigma_J$), the inertial-range focusing rate $c_\perp$, the resulting asymptotic dissipation-ratio exponent, and the exact asymptotic saturation ratio $\chi_\infty$ from first principles without closure constants.
- (b) Directly reaching and fully resolving both $k_\eta$ and $k_\nu$ in 3D incompressible nonhelical fluctuation-dynamo DNS at low $\mathrm{Pm} \ll 0.01$ and high $\mathrm{Rm} \gg \mathrm{Rm}_c$ (especially Regime II, $\Lambda_J \gg 1$ with $\mathrm{Rm} \gtrsim 10^5$, where grids $N \gtrsim (k_\nu/k_f)^3 \sim (\mathrm{Rm}/\mathrm{Pm})^{9/4}$ remain far beyond available computing resources).

## Derivation

### 1. Theorem 1: Linear-MHD Sub-Resistive Branch Structure, Exact Cone Continuity, and Diagnosis of Isotropic EDQNM

Consider small-scale fluctuations $(\bm{u}_{\bm{k}}, \bm{b}_{\bm{k}})$ at wavenumber $k \gg k_M$ in a locally smooth saturated dynamo magnetic field $\bm{B}_0 = B_0\hat{\bm{b}}_0$ (in Alfvén units, $v_A = \sqrt{2E_M} = \sqrt{\chi}\,U$), with direction cosine $\mu \equiv \hat{\bm{k}}\cdot\hat{\bm{b}}_0 \in [-1, 1]$. Linearizing the incompressible MHD equations about $\bm{B}_0$ gives the $2\times 2$ normal-mode system for each solenoidal polarization:
$$\frac{\partial}{\partial t}\begin{pmatrix}\bm{u}_{\bm{k}} \\ \bm{b}_{\bm{k}}\end{pmatrix} = \begin{pmatrix}-\nu k^2 & i k\mu v_A \\ i k\mu v_A & -\eta k^2\end{pmatrix}\begin{pmatrix}\bm{u}_{\bm{k}} \\ \bm{b}_{\bm{k}}\end{pmatrix}.$$
Its exact eigenvalues are
$$s_\pm(k,\mu) = -\frac{\nu+\eta}{2}k^2 \pm \sqrt{\left(\frac{\eta-\nu}{2}k^2\right)^2 - k^2\mu^2 v_A^2}.$$
Defining the Alfvén-resistive wavenumber $k_A \equiv v_A/\eta$, Joule damping rate $\gamma_J \equiv v_A^2/\eta = \eta k_A^2$, and exact branch-boundary cosine (for $\mathrm{Pm} = \nu/\eta < 1$)
$$\mu_*(k) \equiv \frac{1-\mathrm{Pm}}{2}\,\frac{k}{k_A},$$
the eigenmode spectrum partitions into two disjoint angular regions:

- **Propagating Alfvén branch ($|\mu| > \mu_*(k)$):** The radical is purely imaginary, so $\mathrm{Re}(s_\pm) = -\frac{\nu+\eta}{2}k^2$ and $(s_\pm + \eta k^2)\bm{b}_{\bm{k}} = ik\mu v_A \bm{u}_{\bm{k}}$ gives $|s_\pm + \eta k^2|^2 = k^2\mu^2 v_A^2$. Every propagating mode therefore obeys exact energy equipartition and dissipation ratio:
  $$R_{\text{Alf}}(k,\mu) \equiv \frac{|\bm{b}_{\bm{k}}|^2}{|\bm{u}_{\bm{k}}|^2} \equiv 1, \qquad \frac{D_{\nu,\text{Alf}}}{D_{\eta,\text{Alf}}} = \frac{\nu k^2 |\bm{u}_{\bm{k}}|^2}{\eta k^2 |\bm{b}_{\bm{k}}|^2} \equiv \mathrm{Pm}.$$
- **Non-propagating slow-Joule / fast-resistive branch ($|\mu| < \mu_*(k)$):** Let $r \equiv \mu/\mu_*(k) \in (-1, 1)$ and $\Delta \equiv \frac{\eta-\nu}{2}k^2$. The slow (least-damped, kinetic-dominated) eigenmode $s_+ = -\frac{\nu+\eta}{2}k^2 + \Delta\sqrt{1-r^2}$ has exact amplitude damping rate
  $$\Gamma_{\text{slow}}(k,\mu) = -s_+ = \nu k^2 + \Delta(1 - \sqrt{1-r^2}) = \nu k^2 + \frac{\gamma_J \mu^2}{1-\mathrm{Pm}}\,\frac{2}{1+\sqrt{1-r^2}},$$
  exact magnetic-to-kinetic energy ratio
  $$R_{\text{slow}}(k,\mu) = \frac{k^2\mu^2 v_A^2}{\Delta^2(1+\sqrt{1-r^2})^2} = \frac{r^2}{(1+\sqrt{1-r^2})^2} = \frac{1-\sqrt{1-r^2}}{1+\sqrt{1-r^2}} \in [0, 1),$$
  and exact viscous-to-resistive dissipation ratio
  $$\frac{D_{\nu,\text{slow}}}{D_{\eta,\text{slow}}} = \frac{\mathrm{Pm}}{R_{\text{slow}}(k,\mu)} = \mathrm{Pm}\,\frac{1+\sqrt{1-r^2}}{1-\sqrt{1-r^2}} > \mathrm{Pm}.$$
  In the small-cone limit $r \ll 1$, $\Gamma_{\text{slow}} \to \nu k^2 + \gamma_J\mu^2/(1-\mathrm{Pm})$ (quasi-static Joule damping), $R_{\text{slow}} \to \frac{v_A^2\mu^2}{(1-\mathrm{Pm})^2\eta^2 k^2} \ll 1$ (Golitsyn induction ratio), and $D_{\nu,\text{slow}}/D_{\eta,\text{slow}} \sim \mathrm{Pm}\,\eta^2 k^2/(v_A^2\mu^2) \gg \mathrm{Pm}$.

**Exact cone continuity and Magnetic Taylor identity at $k_\eta$:** Define $k_\eta \equiv (\varepsilon_T/\eta^3)^{1/4}$ so $\eta k_\eta^2 = \varepsilon_T^{1/3}k_\eta^{2/3} \equiv \gamma_{\text{nl}}(k_\eta)$. Then at $k = k_\eta$:
$$\mu_{\text{CB}}(k_\eta) \equiv \frac{\gamma_{\text{nl}}(k_\eta)}{k_\eta v_A} = \frac{\eta k_\eta^2}{k_\eta v_A} = \frac{k_\eta}{k_A} = \sqrt{\frac{\eta k_\eta^2}{v_A^2/\eta}} = \sqrt{\frac{\gamma_{\text{nl}}(k_\eta)}{\gamma_J}} \equiv \mu_{\text{esc}}(k_\eta) = \frac{2}{1-\mathrm{Pm}}\,\mu_*(k_\eta).$$
All three angular scales coincide identically at $k_\eta$ with scaling $\mu_{\text{CB}}(k_\eta) = \mu_{\text{esc}}(k_\eta) \sim \chi^{-1/2}\mathrm{Rm}^{-1/4}$. Above $k_\eta$, $\mu_*(k) \propto k$ opens linearly while the Joule-escape cone $\mu_{\text{esc}}(k) = \sqrt{\gamma_{\text{nl}}(k)/\gamma_J} \propto k^{1/3}\Pi_K(k)^{1/6}$ lies strictly inside the slow-Joule region ($\mu_{\text{esc}}(k)/\mu_*(k) \propto (k_\eta/k)^{2/3} \ll 1$), and the curvature floor $\mu_{\min}(k) \sim k_M/k \sim \mathrm{Rm}^{-3/4}(k_\eta/k)$ satisfies $\mu_{\min}(k_\eta)/\mu_{\text{esc}}(k_\eta) \sim \chi^{1/2}\mathrm{Rm}^{-1/2} \ll 1$. Furthermore, using $\eta = \varepsilon_T^{1/3} k_\eta^{-4/3}$ and $\varepsilon_M = f_M\varepsilon_T = \eta\langle J^2\rangle$, the magnetic Taylor wavenumber obeys the exact identity
$$k_{\lambda,B} \equiv \sqrt{\frac{\langle J^2\rangle}{\langle B^2\rangle}} = \sqrt{\frac{\varepsilon_M}{\eta v_A^2}} = f_M^{1/2}\,\frac{\varepsilon_T^{1/3}}{v_A}\,k_\eta^{2/3} \equiv f_M^{1/2}\,k_{\parallel,\eta}.$$

**Exact proof of isotropic EDQNM failure:** In the isotropic MHD EDQNM equations (Irshad, Subramanian & Bhat 2026 Eqs. (9)–(10) and (12)–(20), following Pouquet, Frisch & Léorat 1976 as cited therein), evaluate the nonlocal ($q \ll k \approx p$) integral of $T^V_{VM}(k) + T^V_{MM}(k)$. Writing $p = k + q\mu$ ($\mu \in [-1,1]$, $dp = q\,d\mu$, $y \simeq -\mu$, $z \simeq 1$, $c_{kpq} \simeq 1-\mu^2$) and $\int_0^k M(q)\,dq = \frac{1}{2}v_A(k)^2$:
$$\int_{k-q}^{k+q}\frac{kp}{q} c_{kpq}\,dp \simeq k^2 \int_{-1}^1(1-\mu^2)\,d\mu = \frac{4}{3}k^2 \implies \big(T^V_{VM} + T^V_{MM}\big)\Big|_{q\ll k} = -\Gamma_{\text{ex}}^{\text{iso}}(k)\big[E(k)-M(k)\big],$$
with isotropic exchange rate $\Gamma_{\text{ex}}^{\text{iso}}(k) = \frac{2}{3}\frac{k^2 v_A(k)^2}{\mu_u(k) + \mu_b(k)}$. Across the entire band $k_\eta < k < k_A/(2\sqrt{3})$ (whose width grows as $k_A/k_\eta \sim \chi^{1/2}\mathrm{Rm}^{1/4} \to \infty$), $\mu_u + \mu_b \simeq \frac{2}{\sqrt{3}}k v_A$ yields $\Gamma_{\text{ex}}^{\text{iso}}(k) \simeq \frac{1}{\sqrt{3}}k v_A \gg 2\eta k^2 \gg \gamma_{\text{nl}}(k)$ — regardless of whether $\mu_k$ uses symmetric $(\nu+\eta)k^2$ (Irshad et al. 2026 Eq. 20) or separate $(\nu k^2, \eta k^2)$ damping. Steady magnetic balance $2\eta k^2 M(k) \simeq \Gamma_{\text{ex}}^{\text{iso}}[E(k)-M(k)]$ therefore forces $M(k) \simeq E(k)$ and damps $E(k)$ exponentially at rate $\eta k^2$ at $k_\eta$, enforcing $\varepsilon_K/\varepsilon_M = \mathrm{Pm}\,\frac{\int k^2 E\,dk}{\int k^2 M\,dk} \approx \mathrm{Pm}$.

---

### 2. Theorem 2: Exact Sub-Resistive Balance, Angular Fokker–Planck Two-Regime Structure, and 2D $(k,\mu)$ Closure

**Theorem 2(a) — Parameter-free sub-resistive differential identities:** In the sub-resistive range ($k_\eta \ll k \ll k_\nu$), viscous dissipation $2\nu k^2 E_K(k)$ and local magnetic cascade $\partial_k\Pi_M(k)$ are negligible compared to resistive dissipation $2\eta k^2 M(k)$ and nonlocal Joule induction from the locally smooth field $\bm{B}_0$. From the exact 3-moment linear-MHD + eddy-damped system for $E_{\bm{k}} = \frac{1}{2}|\bm{u}_{\bm{k}}|^2$, $M_{\bm{k}} = \frac{1}{2}|\bm{b}_{\bm{k}}|^2$, and $C_{\bm{k}} = \mathrm{Im}(\bm{u}_{\bm{k}}^*\cdot\bm{b}_{\bm{k}})$,
$$\partial_t C_{\bm{k}} = 2k\mu v_A(E_{\bm{k}} - M_{\bm{k}}) - \big[(\nu+\eta)k^2 + 2\gamma_{\text{nl}}(k)\big]C_{\bm{k}},$$
Markovianization yields the angular exchange rate
$$\Gamma_{\text{ex}}(k,\mu) = \frac{2k^2\mu^2 v_A(k)^2}{(\nu+\eta)k^2 + 2\gamma_{\text{nl}}(k)}.$$
For $k \gg k_\eta$ inside $|\mu| < \mu_*(k)$, $\Gamma_{\text{ex}}(k,\mu) \to 2\gamma_J\mu^2$ and $M(k,\mu) \to \frac{v_A^2\mu^2}{\eta^2 k^2}E(k,\mu) \ll E(k,\mu)$, yielding the shell-integrated sub-resistive identities
$$-T_u(k) = 2\eta k^2 M(k) = 2\gamma_J\langle\mu^2\rangle_k E_K(k) = -\frac{d\Pi_K(k)}{dk} > 0, \qquad M(k) = \frac{1}{2\eta k^3}\!\left(-\frac{d\Pi_K}{d\ln k}\right).$$
In particular, $T_u(k) < 0$ holds strictly throughout $k > k_\eta$.

**Theorem 2(b) — Angular Fokker–Planck eigenproblem and conditional two-regime phase diagram:** For energy confined to a narrow cone $|\mu| \lesssim \Delta\mu \ll 1$, triad momentum conservation ($k_\parallel = p_\parallel + q_\parallel$) restricts the parallel wavenumber step per local interaction to $\delta\mu \sim \Delta\mu$. Parameterizing this angular scattering by an unclosed dimensionless constant $c_\theta$ as $D_\mu(k) = c_\theta \langle\mu^2\rangle_k \gamma_{\text{nl}}(k)$ on $\mu \in [0, 1]$, the steady angular eigenproblem balancing spherical diffusion against Joule damping is
$$-D_\mu(k)\frac{d}{d\mu}\!\left[(1-\mu^2)\frac{d\psi}{d\mu}\right] + 2\gamma_J\mu^2 \psi = \Lambda_0 \psi, \qquad \psi'(0)=0, \quad \psi(1)<\infty.$$
For $N(k) \equiv \gamma_J/\gamma_{\text{nl}}(k) \gg 1$ ($\mu \ll 1$), replacing $1-\mu^2 \simeq 1$ gives the Gaussian ground state $\psi(\mu) = \exp(-\mu^2/(2\sigma^2))$ with $\sigma^4 = D_\mu/(2\gamma_J)$ and $\Lambda_0 = 2\gamma_J\sigma^2$. Because $\psi(\mu)$ is the energy density itself, $\langle\mu^2\rangle_k = \sigma^2$, so substituting $D_\mu = c_\theta \sigma^2 \gamma_{\text{nl}}(k)$ gives the exact self-consistent fixed point
$$\langle\mu^2\rangle_k = \frac{c_\theta}{2}\,N(k)^{-1} = \frac{c_\theta}{2}\,\frac{\gamma_{\text{nl}}(k)}{\gamma_J}, \qquad \Lambda_0(k) = 2\gamma_J\langle\mu^2\rangle_k = c_\theta\,\gamma_{\text{nl}}(k).$$
Thus $N(k)$ cancels from $\Lambda_0/\gamma_{\text{nl}}(k)$, while the proportionality constant $c_\theta$ remains unclosed. In the local-balance approximation where kinetic flux decays at a constant logarithmic rate $\sigma_J \equiv -d\ln\Pi_K/d\ln k \propto c_\theta$ across the strong-Joule band ($k_\eta < k < \min(k_J, k_\nu)$):
$$\Pi_K(k) = \Pi_K(k_\eta^+)\left(\frac{k}{k_\eta}\right)^{-\sigma_J}, \qquad E_K(k) \propto \Pi_K^{2/3}k^{-5/3} \propto k^{-\frac{5+2\sigma_J}{3}},$$
$$M(k) = \frac{\sigma_J}{2\eta}\Pi_K(k)k^{-3} \propto k^{-(3+\sigma_J)}, \qquad \langle\mu^2\rangle_k \propto N(k)^{-1} \propto \Pi_K^{1/3}k^{2/3} \propto k^{\frac{2-\sigma_J}{3}}.$$

Conditional on $\sigma_J$, this yields two distinct asymptotic regimes separated by $k_J = k_\nu$, where $k_J/k_\eta = N(k_\eta)^{3/(2-\sigma_J)} = (\chi\mathrm{Rm}^{1/2})^{3/(2-\sigma_J)}$ (for $\sigma_J < 2$) and $k_\nu = (\varepsilon_K/\nu^3)^{1/4} = k_\eta\,\mathrm{Pm}^{-3/4} f_K^{1/4}$:
- **Regime I ($k_J < k_\nu$, i.e. $\Lambda_J(\sigma_J) \equiv \mathrm{Pm}^{\frac{2-\sigma_J}{4+\sigma_J}}\chi\mathrm{Rm}^{1/2} < 1$):** Joule flux depletion ends at $k_J$, above which $N(k) < 1$, turbulence re-isotropizes ($\langle\mu^2\rangle_k \to 1/3$), Kolmogorov $E_K \propto k^{-5/3}$ and isotropic Golitsyn $M(k) \propto (v_A^2/\eta^2)\varepsilon_K^{2/3}k^{-11/3}$ are restored for $k_J < k < k_\nu$, and $f_K = \varepsilon_K/\varepsilon_T \sim (\chi\mathrm{Rm}^{1/2})^{-3\sigma_J/(2-\sigma_J)}$ becomes $\mathrm{Pm}$-independent at fixed $\mathrm{Rm}$.
- **Regime II ($k_\nu < k_J$, i.e. $\Lambda_J(\sigma_J) > 1$ — the fixed-$\mathrm{Pm}\ll 1, \mathrm{Rm}\to\infty$ asymptote):** Matching $f_K = (k_\nu/k_\eta)^{-\sigma_J} = \mathrm{Pm}^{\frac{3}{4}\sigma_J} f_K^{-\sigma_J/4}$ yields $f_K \propto \mathrm{Pm}^{\frac{3\sigma_J}{4+\sigma_J}}$ for $0 < \sigma_J < 2$; at $\sigma_J = 2$ ($E_K \propto k^{-3}$), $k^2 E_K \propto k^{-1}$ gives $f_K \propto \mathrm{Pm}\ln(\mathrm{Pm}^{-1})$; and for $\sigma_J > 2$ the viscous integral is IR-dominated at $k_\eta$, yielding $f_K \propto \mathrm{Pm}$. Note that $f_K^{(\text{I})} = f_K^{(\text{II})}$ and $k_J = k_\nu$ coincide identically on $\Lambda_J(\sigma_J) = 1$, and that $\varepsilon_K/\varepsilon_M = f_K/(1 - f_K)$ approaches the same power law as $f_K$ only when $f_K \ll 1$.

**2D $(k,\mu)$ anisotropic spectral closure and origin of $(c_\theta, c_\perp)$ sensitivity:** To model the transition across $k_\eta$ dynamically, we integrate the coupled conservative equations for $E(k,\mu)$ and $M(k,\mu)$ on a stretched grid resolving $\mu \in [10^{-4}, 1]$:
$$\partial_t E = F(k) - 2\nu k^2 E - \partial_k\Pi_K - \partial_\mu F_{\mu,E} - \Gamma_{\text{ex}}(E-M) - \Gamma_{\text{dyn}}E,$$
$$\partial_t M = -2\eta k^2 M - \partial_k\Pi_M - \partial_\mu F_{\mu,M} + \Gamma_{\text{ex}}(E-M) + \Gamma_{\text{dyn}}E,$$
with conservative Leith cascade $\Pi_{K,M} = -C_L k^{11/2}(E(k)+M(k))^{1/2}\partial_k(E,M/k^2)$ ($C_L = \frac{3}{11}C_K^{-3/2}$, $C_K = 1.6$), Markovianized $\Gamma_{\text{ex}}(k,\mu)$, saturated Kazantsev dynamo transfer $\Gamma_{\text{dyn}}(k) = c_{\text{dyn}}\gamma_{\text{nl}}(k)\frac{M(k)}{E(k)+M(k)}\max(1-M(k)/E(k), 0)$, and conservative angular flux $F_\mu = -D_\mu(1-\mu^2)\partial_\mu E - v_\perp(k,\mu)E$, where $v_\perp = c_\perp \frac{\omega_A^2}{\omega_A^2 + \gamma_{\text{nl}}^2 + (\eta k^2)^2}\mu(1-\mu^2)\gamma_{\text{nl}}$ models perpendicular MHD cascade focusing ($\dot{k}_\parallel = 0 \Rightarrow \dot{\mu} = -\frac{\mu}{k}\dot{k}$) inside the propagating Alfvén range and turns off smoothly in the slow-Joule cone ($\omega_A \ll \eta k^2$).

Crucially, in the full 2D closure, the fitted dissipation-ratio exponent depends strongly on **both** closure constants $(c_\theta, c_\perp)$ for transparent physical reasons:
1. $c_\theta$ directly sets the sub-resistive angular scattering rate ($\Lambda_0 \propto c_\theta \gamma_{\text{nl}}$, hence $\sigma_J$ increases with $c_\theta$).
2. $c_\perp$ controls the MHD inertial-range focusing slope ($s_{\mu^2,\text{MHD}} = -0.28, -0.69, -0.91$ for $c_\perp = 1, 2, 4$ at $c_\theta = 0.35$) and therefore sets the cone width $\langle\mu^2\rangle(k_\eta)$ entering the resistive transition: weak focusing ($c_\perp = 1$) injects a cone much wider than $\mu_{\text{esc}}(k_\eta)$, causing severe transient Joule depletion across $k_\eta \lesssim k \lesssim 10\,k_\eta$ and steepening the $\mathrm{Pm}$ exponent to $0.732$ ($f_K$) / $0.777$ ($\varepsilon_K/\varepsilon_M$); strong focusing ($c_\perp = 4$) pre-collimates the cone below $\mu_{\text{esc}}(k_\eta)$ and flattens the exponent to $0.152$ ($f_K$) / $0.210$ ($\varepsilon_K/\varepsilon_M$).
3. Moreover, in the sub-resistive cone where $\langle\mu^2\rangle_k$ re-opens with $k$ ($\alpha_\mu \equiv d\ln\langle\mu^2\rangle_k/d\ln k > 0$), $k$-cascade advection of narrower lower-$k$ packets opposes angular diffusion in the $\langle\mu^2\rangle_k$ moment budget, reducing the effective damping rate below the local 1D Sturm–Liouville eigenvalue $c_\theta\gamma_{\text{nl}}$ and flattening the local $\mathrm{Pm}$ slope over deeper ranges ($\mathrm{Pm} \in [10^{-4}, 10^{-2}]$).

Therefore, the numerical exponents from Module 3 are **closure results evaluated at chosen constants**, not universal first-principles predictions.

---

### 3. Theorem 3: Exact Saturation Stretching Identity, Scale-Separated Balance, and Secondary Tearing Threshold

In statistically steady homogeneous incompressible MHD ($\nabla\cdot\bm{u} = 0$), exact integration by parts gives $\langle S_{ij}S_{ij}\rangle = \frac{1}{2}\langle|\nabla\bm{u}|^2\rangle$, hence $\varepsilon_K = \nu\langle|\nabla\bm{u}|^2\rangle = 2\nu S_{\text{rms}}^2$ identically, while the magnetic energy budget gives $\varepsilon_M = \eta\langle J^2\rangle = \langle B_i B_j S_{ij}\rangle = 2E_M\Gamma_{\text{str}}^{\text{sat}}$. Dividing $\Gamma_{\text{str}}^{\text{sat}} = \varepsilon_M/(2E_M)$ by $S_{\text{rms}} = (\varepsilon_K/(2\nu))^{1/2}$ yields the exact, parameter-free identity:
$$\alpha_{\text{str}}^{\text{sat}} \equiv \frac{\Gamma_{\text{str}}^{\text{sat}}}{S_{\text{rms}}} = \frac{f_M}{\chi\sqrt{f_K}}\,\mathrm{Re}_\varepsilon^{-1/2} = \frac{f_M}{\chi\sqrt{f_K}}\,\mathrm{Pm}^{1/2}\,\mathrm{Rm}_\varepsilon^{-1/2}, \qquad \mathrm{Re}_\varepsilon \equiv \frac{2E_K^2}{\nu\varepsilon_T}.$$
Splitting velocity strain at $k_\eta$: (i) for $k > k_\eta$, the slaved sub-resistive induction balance $\langle\bm{b}_{>k_\eta}\cdot(\bm{B}_0\cdot\nabla)\bm{u}_{>k_\eta}\rangle = \varepsilon_{M,>k_\eta}$ shows that fast sub-resistive eddies ($S_{\text{rms}} \sim \mathrm{Re}^{1/2}U/L$) convert their stretching work locally into Ohmic heat without amplifying $\bm{B}_{<k_\eta}$; (ii) even relative to inertial-range strain at $k_\eta$ ($S_{\text{rms}}(k\le k_\eta) \sim \mathrm{Rm}^{1/2}U/L$), $\Gamma_{\text{str}}^{\text{sat}}/S_{\text{rms}}(k\le k_\eta) \sim (f_M/\chi)\mathrm{Rm}^{-1/2} \to 0$. Consequently, Lorentz back-reaction must suppress inertial-range stretching via Alfvénization and reduced alignment with the extensional strain eigenvector, pushing net dynamo work to outer scales $k \lesssim k_M$ where $\Gamma_{\text{str}} \sim U/L$ matches $\varepsilon_M/(2E_M)$ at $\chi = O(0.2\text{--}0.4)$ and $k_M \sim (2\text{--}3)k_f$.

**Role of tearing disruption at $\mathrm{Pm} \ll 1$:** Applying Schekochihin (2022, Sec. 13.3, Eqs. 211–218) in the $\mathrm{Pm}\ll 1$ limit ($(1+\mathrm{Pm}) \to 1$), tearing of outer-scale folds sets the reversal scale $\lambda_R \sim L\,\mathrm{Rm}_L^{-1/3}$, island count $N \sim \mathrm{Rm}_L^{1/6}$, disruption scale $\lambda_D \sim L\,\mathrm{Rm}_L^{-41/63}$, and resistive scale $\lambda_\eta \sim L\,\mathrm{Rm}_L^{-3/4}$, obeying the strict scale hierarchy
$$\ell_\nu \ll \lambda_\eta \ll \lambda_D \ll \lambda_B = k_{\lambda,B}^{-1} \sim L\,\mathrm{Rm}_L^{-1/2} \ll \lambda_R \ll L.$$
Unlike $\mathrm{Pm}\gg 1$ (where $N \sim \mathrm{Rm}_L^{1/6}\mathrm{Pm}^{1/3}$ triggers tearing early), at $\mathrm{Pm}\ll 1$ tearing onset requires $\mathrm{Rm}_L^{1/6} \gg 1$ ($\mathrm{Rm}_L \gtrsim 10^4\text{--}10^5$) and operates strictly inside the MHD inertial range ($k_R < k < k_D < k_\eta$), leaving both the outer-scale balance and the sub-resistive anisotropic Joule cascade ($k_\eta < k < k_\nu$) governed by Theorems 1–2.

---

### 4. Theorem 4: Low-$\mathrm{Pm}$ Field Intermittency, Corrected Sub-Resistive Increment Locality, and Flatness Reversal

At $\mathrm{Pm} \ll 1$, $\ell_\eta \gg \ell_\nu$ removes the sub-viscous smooth-flow multiplicative stretching range responsible for extreme folded-field intermittency at $\mathrm{Pm} \gg 1$. Consequently:

1. **Outer-scale space-filling field:** With $k_M \sim (2\text{--}3)k_f$ independent of $\mathrm{Rm}$ and $\mathrm{Pm}$, single-point statistics are controlled by $O(1)$-correlation-time outer eddies, giving $K_B = \langle B^4\rangle/\langle B^2\rangle^2 = O(1)$ and $f_V = P(B^2 > \langle B^2\rangle) = O(0.3\text{--}0.4)$.

2. **Sub-resistive increment locality and non-suppression (corrected; previous ordinary-increment $\zeta_p^b = p + \zeta_p^u$ and $4\times$ suppression claims withdrawn):** Consider a statistically homogeneous magnetic field whose sub-resistive energy spectrum obeys $E_M(k) \propto k^{-s}$ for $k > k_\eta$ with $s > 3$ (covering both isotropic Golitsyn $s = 11/3$ and strong-Joule $s = 3 + \sigma_J$ with $0 < \sigma_J < 2$).
   - **Ordinary first-order increments** $\delta\bm{b}(\bm{x},\bm{r}) \equiv \bm{b}(\bm{x}+\bm{r}) - \bm{b}(\bm{x})$ at $\ell_\nu \ll r \ll \ell_\eta$ have exact second-order structure function
     $$S_2^{(1),b}(r) = 4\int_0^\infty E_M(k)\,K_1(kr)\,dk, \qquad K_1(x) \equiv 1 - \frac{\sin x}{x} = \frac{x^2}{6} - \frac{x^4}{120} + O(x^6).$$
     For $s > 3$, the infrared integrand $k^2 E_M(k) \propto k^{2-s}$ is integrable at $k \to \infty$ ($\int_0^\infty k^2 E_M(k)\,dk = \frac{1}{2}\langle|\nabla\bm{b}|^2\rangle < \infty$), so $S_2^{(1),b}(r) = \frac{1}{3}r^2\langle|\nabla\bm{b}|^2\rangle + O(r^{s-1})$ is **IR-dominated by scales $k \sim k_\eta$**. In real space, $\delta\bm{b}(\bm{x},\bm{r}) = (\bm{r}\cdot\nabla)\bm{b}_{\le k_\eta}(\bm{x}) + O(r^{(s-1)/2})$, where $r^{(s-1)/2} \ll r$, so for all orders $p > 0$ with finite $\langle|\nabla\bm{b}|^p\rangle$:
     $$S_p^{(1),b}(r) \equiv \langle|\delta\bm{b}(\bm{r})|^p\rangle = r^p\langle|(\hat{\bm{r}}\cdot\nabla)\bm{b}|^p\rangle\big(1 + o(1)\big) \implies \zeta_p^{(1),b} = p,$$
     with scale-independent flatnesses $F_{2n}^{(1),b}(r) \equiv S_{2n}^{(1),b}/[S_2^{(1),b}]^n \to \text{const}$ (zero anomalous scaling below $\ell_\eta$, NOT $\zeta_p^b = p + \zeta_p^u$).
   - **Local sub-resistive observables ($3 < s < 5$):** To cancel the smooth linear gradient and isolate local fluctuations at $k \sim r^{-1} \gg k_\eta$, use either **second-order increments** $\delta^{(2)}\bm{b}(\bm{x},\bm{r}) \equiv \bm{b}(\bm{x}+\bm{r}) - 2\bm{b}(\bm{x}) + \bm{b}(\bm{x}-\bm{r})$ or **magnetic-gradient/current increments** $\delta(\nabla\bm{b})(\bm{x},\bm{r}) \equiv \nabla\bm{b}(\bm{x}+\bm{r}) - \nabla\bm{b}(\bm{x})$. For $\delta^{(2)}\bm{b}$, the spherical Parseval kernel is
     $$S_2^{(2),b}(r) = 2\int_0^\infty E_M(k)\,K_2(kr)\,dk, \qquad K_2(x) \equiv 6 - 8\frac{\sin x}{x} + 2\frac{\sin(2x)}{2x} = \frac{x^4}{5} + O(x^6),$$
     whose infrared integrand $k^4 E_M(k) \propto k^{4-s}$ diverges at large $k$ whenever $s < 5$, making $\delta^{(2)}\bm{b}$ strictly local at $k \sim r^{-1}$ ($S_2^{(2),b}(r) \propto r^{s-1}$). Likewise, $\nabla\bm{b}$ has spectrum $k^2 E_M(k) \propto k^{-(s-2)}$ with $1 < s - 2 < 3$, making $\delta(\nabla\bm{b})_r$ directly local. Under quasi-static Golitsyn slaving ($-\eta\nabla^2\bm{b} \simeq (\bm{B}_0\cdot\nabla)\bm{u}$ with locally smooth $\bm{B}_0$), $\nabla\bm{b} = \eta^{-1}\nabla(-\nabla^2)^{-1}(\bm{B}_0\cdot\nabla)\bm{u}$ is a Calderón–Zygmund (order-$0$) pseudodifferential operator on $\bm{u}$, while $\delta^{(2)}\bm{b}_r = \int_0^r [\partial_{\hat{\bm{r}}}\bm{b}(\bm{x}+s\hat{\bm{r}}) - \partial_{\hat{\bm{r}}}\bm{b}(\bm{x}-s\hat{\bm{r}})]\,ds \sim \frac{B_0}{\eta}r\,\delta u_r$ dominates the $O(r^2)$ smooth curvature term whenever $\zeta_p^u < p$ (true for all $p > 0$ in 3D turbulence). Consequently,
     $$\zeta_p^{(\nabla b)} = \zeta_p^u, \qquad \zeta_p^{(2),b} = p + \zeta_p^u.$$
   - **Absence of any factor-of-4 intermittency suppression:** Crucially, adding a linear shift $+p$ to $\zeta_p^{(2),b}$ cancels identically from every absolute anomalous exponent and every scale-dependent flatness or hyperflatness ratio:
     $$\zeta_{2n}^{(2),b} - n\zeta_2^{(2),b} = (2n + \zeta_{2n}^u) - n(2 + \zeta_2^u) = \zeta_{2n}^u - n\zeta_2^u \implies F_{2n}^{(2),b}(r) \propto F_{2n}^{(\nabla b)}(r) \propto F_{2n}^u(r).$$
     Thus the previous "factor-of-4 suppression" of $2 - \zeta_6/\zeta_3$ was merely an arithmetic rescaling of the denominator ($\zeta_3 = 4$ vs. $1$) applied erroneously to ordinary increments; physically, local sub-resistive magnetic fluctuations inherit the full intermittency of the driving sub-resistive velocity field, while ordinary first-order magnetic increments exhibit trivial smooth scaling $\zeta_p^{(1),b} = p$.

3. **Current-vs.-vorticity flatness reversal:** In multifractal phenomenology, current flatness accumulates only over $[k_M, k_\eta]$ ($F_J \sim (k_\eta/k_M)^{\mu_b^{\text{MHD}}}$) because $k^2 M(k) \propto k^{-(1+\sigma_J)}$ to $k^{-5/3}$ decays above $k_\eta$, whereas vorticity flatness accumulates over both $[k_f, k_\eta]$ and the sub-resistive kinetic cascade $[k_\eta, k_\nu]$ ($k_\nu/k_\eta \sim \mathrm{Pm}^{-3/(4+\sigma_J)}$ in Regime II, or $\mathrm{Pm}^{-3/4}f_K^{1/4}$ in Regime I), yielding
   $$\frac{F_\omega}{F_J} \sim \mathrm{Rm}^{\frac{3}{4}(\mu_u^{\text{MHD}} - \mu_b^{\text{MHD}})}\left(\frac{k_\nu}{k_\eta}\right)^{\mu_u^{\text{sub}}} \gg 1 \quad (\mathrm{Pm} \ll 1),$$
   explaining why magnetic intermittency falls below velocity intermittency at $\mathrm{Pm} \ll 1$ (Sahoo, Perlekar & Pandit 2011).

## Verification

All analytical theorems (including revised Theorem 4(2) Parseval quadrature and synthetic intermittent Golitsyn increment tests), isotropic EDQNM artifact isolations, unsplit 2D $(k,\mu)$ closure matched-$c_\theta$ ablations and $(c_\theta, c_\perp)$ sensitivity sweeps, and well-resolved $48^3$ QSMHD DNS checks are independently verified by `verify.py` (Python 3 + stdlib + NumPy + SciPy only; no `numba`; no network or file I/O; single-threaded BLAS/OMP guards; runs from `/tmp` under `python3 -W error -u` with exit code `0` in **65.77 s wall / 64.44 s CPU**).

### Summary of Key Verified Tables

1. **Module 3(a) — Matched $c_\theta = 0.35$ ablation at $\eta = 10^{-3}$ ($\mathrm{Rm} \approx 840$, unsplit residual $< 2\times 10^{-6}$, transfer conservation $< 10^{-14}$):**

   | $\mathrm{Pm}$ | `ISO` ($N_\mu=1$) $\varepsilon_K/\varepsilon_M$ | `ANISO-noGS` ($c_\perp=0, c_\theta=0.35$) $\varepsilon_K/\varepsilon_M$ | `GS-ANISO` ($c_\perp=2, c_\theta=0.35$) $\varepsilon_K/\varepsilon_M$ | `GS-ANISO` $f_K = \varepsilon_K/\varepsilon_T$ | `GS-ANISO` / `noGS` | `GS-ANISO` / `ISO` |
   |---:|---:|---:|---:|---:|---:|---:|
   | $1.0000$ | $1.04193$ | $1.11341$ | $1.23655$ | $0.55288$ | $1.11\times$ | $1.19\times$ |
   | $0.1000$ | $0.10962$ | $0.14658$ | $0.33542$ | $0.25117$ | $2.29\times$ | $3.06\times$ |
   | $0.0100$ | $0.01106$ | $0.02119$ | $0.13248$ | $0.11698$ | $6.25\times$ | $12.0\times$ |
   | $0.0010$ | $0.00111$ | $0.00474$ | $0.07607$ | $0.07070$ | $16.0\times$ | $68.5\times$ |
   | $0.0001$ | $0.00011$ | $0.00214$ | $0.05480$ | $0.05196$ | $25.6\times$ | $498\times$ |

2. **Module 3(b) — Closure-constant sensitivity at $\eta = 10^{-5}$ ($\mathrm{Rm} \approx 8.5\times 10^4$):**

   | $c_\theta$ | $c_\perp$ | $f_K = \varepsilon_K/\varepsilon_T$ exp. ($\mathrm{Pm}\in[0.002, 0.2]$) | $\varepsilon_K/\varepsilon_M$ exp. ($\mathrm{Pm}\in[0.002, 0.2]$) | $f_K$ exp. ($\mathrm{Pm}\in[10^{-4}, 10^{-2}]$) | $\varepsilon_K/\varepsilon_M$ exp. ($\mathrm{Pm}\in[10^{-4}, 10^{-2}]$) | $s_{\mu^2,\text{MHD}}$ | $s_E$ (sub-res) | $s_M$ (sub-res) | $\sigma_J$ |
   |---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
   | $0.175$ | $2.0$ | $0.188$ | $0.242$ | $0.086$ | $0.101$ | $-0.80$ | $-1.87$ | $-3.86$ | $0.30$ |
   | $0.350$ | $2.0$ | $0.302$ | $0.360$ | $0.178$ | $0.192$ | $-0.69$ | $-1.97$ | $-3.95$ | $0.45$ |
   | $0.700$ | $2.0$ | $0.634$ | $0.684$ | $0.473$ | $0.479$ | $-0.43$ | $-2.30$ | $-4.66$ | $0.96$ |
   | $0.350$ | $1.0$ | $0.732$ | $0.777$ | $0.476$ | $0.480$ | $-0.28$ | $-2.26$ | $-5.06$ | $0.89$ |
   | $0.350$ | $4.0$ | $0.152$ | $0.210$ | $0.109$ | $0.133$ | $-0.91$ | $-1.88$ | $-3.60$ | $0.32$ |

3. **Module 4 — Direct 3D well-resolved sub-resistive QSMHD DNS ($48^3$, $\nu = 0.055$, $k_{\max} = 16$, $k_{\max}/k_\nu \in [1.83, 3.74]$):**
   - Uniform $\bm{B}_0$ ($k_z=0$ allowed) at $\gamma_J = 0, 3, 20$ ($N_f = 0, 1.95, 12.65$): $E_{k_z=0}/E = 0.233 \to 0.481 \to 0.811$, $E_{\parallel,\text{hi}}/E_{\text{hi}} = 0.354 \to 0.580 \to 0.906$, $f_K = 1.0000 \to 0.3646 \to 0.1857$.
   - Curved-field floor ($k_z=0$ forbidden) at $\gamma_J = 0, 3, 20$ ($N_f = 0, 1.81, 12.11$): $E_{k_z=0}/E = 0$, $E_{\parallel,\text{hi}}/E_{\text{hi}} = 0.219 \to 0.417 \to 0.553$, $f_K = 1.0000 \to 0.2373 \to 0.0497$ ($3.74\times$ suppression vs. uniform $\bm{B}_0$ at $\gamma_J = 20$).
   - Exact Theorem 3 prerequisite $\varepsilon_K = 2\nu S_{\text{rms}}^2$ verified on the resolved $48^3$ flow to relative error `5.21e-16`.

### Verbatim Output of `verify.py`

```text
==============================================================================
MODULE 1: EXACT ANALYTICAL THEOREMS 1-4, STURM-LIOUVILLE & INCREMENT SCALING
==============================================================================
[PASS] Thm 1(a) Linear MHD eigenmodes: max rel err Alf(R=1.89e-15, D=1.91e-15), Slow(G=1.55e-15, R=2.54e-15, D=2.62e-15)
[PASS] Thm 1(b) Cone continuity & Magnetic Taylor identity: cone_err=3.90e-16, taylor_err=4.92e-16
[PASS] Thm 2 Self-consistent angular Fokker-Planck Sturm-Liouville (c_theta-dependence):
       c_theta=0.175 N=2500.0: <mu^2>=3.498816e-05 (asymp 3.500000e-05, ratio=0.99966) | Lam0/gnl=0.17494 (asymp 0.17500) | gauss_err=2.86e-04
       c_theta=0.350 N=  20.0: <mu^2>=8.635260e-03 (asymp 8.750000e-03, ratio=0.98689) | Lam0/gnl=0.34541 (asymp 0.35000) | gauss_err=3.52e-03
       c_theta=0.350 N= 100.0: <mu^2>=1.744915e-03 (asymp 1.750000e-03, ratio=0.99709) | Lam0/gnl=0.34898 (asymp 0.35000) | gauss_err=7.73e-04
       c_theta=0.350 N= 500.0: <mu^2>=3.497163e-04 (asymp 3.500000e-04, ratio=0.99919) | Lam0/gnl=0.34972 (asymp 0.35000) | gauss_err=2.86e-04
       c_theta=0.350 N=2500.0: <mu^2>=6.997265e-05 (asymp 7.000000e-05, ratio=0.99961) | Lam0/gnl=0.34986 (asymp 0.35000) | gauss_err=2.86e-04
       c_theta=0.700 N=2500.0: <mu^2>=1.399306e-04 (asymp 1.400000e-04, ratio=0.99950) | Lam0/gnl=0.69965 (asymp 0.70000) | gauss_err=2.86e-04
[PASS] Thm 2(b) Exact Regime I / II continuity at Lambda_J(sigma_J)=1 verified to <1e-12
[PASS] Thm 3 Exact identity alpha_str^sat = (f_M / (chi*sqrt(f_K))) * Re_eps^(-1/2) on published DNS:
       B14 Y5 (512^3, resolved: k_nu=135, k_eta=171 < 256) | Pm=1.00 chi=0.409 Re_eps= 5996.4 -> alpha_str^sat=0.0430
       B14 Y6 (512^3, resolved: k_nu=210, k_eta=173 < 256) | Pm=0.50 chi=0.440 Re_eps=11571.6 -> alpha_str^sat=0.0364
       B14 Y7 (512^3, k_nu=356 > 256, k_eta=174)          | Pm=0.20 chi=0.378 Re_eps=32648.4 -> alpha_str^sat=0.0372
[PASS] Thm 4(2) (Revised) Parseval S2 scaling for steep sub-resistive E_M(k) ~ k^(-s) (3 < s < 5):
       s=3.5000: 1st-ord S2^(1) ~ r^1.9854 (IR smooth r^2) | 2nd-ord S2^(2) ~ r^2.4998 (local r^(s-1)=2.5000)
       s=3.6667: 1st-ord S2^(1) ~ r^1.9937 (IR smooth r^2) | 2nd-ord S2^(2) ~ r^2.6662 (local r^(s-1)=2.6667)
       s=4.0000: 1st-ord S2^(1) ~ r^1.9988 (IR smooth r^2) | 2nd-ord S2^(2) ~ r^2.9980 (local r^(s-1)=3.0000)
[PASS] Thm 4(2) (Revised) Synthetic intermittent Golitsyn ensemble (E_u~k^-1.64, E_b~k^-3.64):
       p=1: zeta_u=0.374 | 1st-ord b=0.986 (IR smooth p=1) | 2nd-ord b=1.336 (p+zeta_u=1.374) | grad db=0.372 (zeta_u=0.374)
       p=2: zeta_u=0.725 | 1st-ord b=1.969 (IR smooth p=2) | 2nd-ord b=2.646 (p+zeta_u=2.725) | grad db=0.721 (zeta_u=0.725)
       p=3: zeta_u=1.047 | 1st-ord b=2.948 (IR smooth p=3) | 2nd-ord b=3.926 (p+zeta_u=4.047) | grad db=1.041 (zeta_u=1.047)
       p=4: zeta_u=1.335 | 1st-ord b=3.924 (IR smooth p=4) | 2nd-ord b=5.174 (p+zeta_u=5.335) | grad db=1.328 (zeta_u=1.335)
       p=6: zeta_u=1.813 | 1st-ord b=5.855 (IR smooth p=6) | 2nd-ord b=7.586 (p+zeta_u=7.813) | grad db=1.800 (zeta_u=1.813)
       Flatness slopes (d ln F_4,6 / d ln r): u=(-0.114, -0.361) | 1st-ord b=(-0.013, -0.051) | 2nd-ord b=(-0.117, -0.352) | grad db=(-0.113, -0.362)

==============================================================================
MODULE 2: ISOTROPIC MHD EDQNM ARTIFACT ISOLATION (IRSHAD+ 2026 vs PFL76)
==============================================================================
  SYM (Irshad26 Eq.20)     Pm=1.0000 | Rm= 957.1 chi=0.454 kM/kV=2.60 eK/eM=0.88681 (eK/eM)/Pm=0.887 cons=8.0e-15 res=1.1e-05
  SYM (Irshad26 Eq.20)     Pm=0.1000 | Rm= 969.0 chi=0.448 kM/kV=2.70 eK/eM=0.09715 (eK/eM)/Pm=0.971 cons=4.9e-15 res=1.4e-05
  SYM (Irshad26 Eq.20)     Pm=0.0100 | Rm= 970.4 chi=0.448 kM/kV=2.71 eK/eM=0.00983 (eK/eM)/Pm=0.983 cons=3.6e-15 res=1.3e-05
  SYM (Irshad26 Eq.20)     Pm=0.0010 | Rm= 970.6 chi=0.448 kM/kV=2.71 eK/eM=0.00098 (eK/eM)/Pm=0.984 cons=1.2e-14 res=1.3e-05
  SEP (PFL76 sep nu/eta)   Pm=0.0100 | Rm= 968.5 chi=0.445 kM/kV=2.71 eK/eM=0.00984 (eK/eM)/Pm=0.984 cons=1.2e-15 res=5.2e-06
  SEP (PFL76 sep nu/eta)   Pm=0.0010 | Rm= 968.7 chi=0.445 kM/kV=2.71 eK/eM=0.00099 (eK/eM)/Pm=0.985 cons=1.2e-14 res=4.8e-06
  SEP+noAlfVVV             Pm=0.0010 | Rm= 759.1 chi=0.432 kM/kV=2.75 eK/eM=0.00111 (eK/eM)/Pm=1.109 cons=2.3e-14 res=2.8e-04
  Sub-resistive locking at Pm=1e-3, k=512.0 (k_eta~100, k_nu~2e4):
    SYM:       E=1.60e-13, M=1.48e-13, M/E=0.922
    SEP:       E=3.21e-13, M=2.97e-13, M/E=0.925
    SEP+noAlf: E=3.58e-08, M=2.83e-08, M/E=0.790
[PASS] Module 2: Isotropic EDQNM locks E(k)~M(k) and forces eK/eM ~ Pm in ALL 3 variants.

==============================================================================
MODULE 3: UNSPLIT 2D (k, mu) ANISOTROPIC CLOSURE — ABLATION & SENSITIVITY
==============================================================================
  (3a) Matched c_theta=0.35 ablation at Rm~840: ISO (N_mu=1) vs ANISO-noGS (c_perp=0) vs GS-ANISO (c_perp=2):
    Pm= 1.0000 | ISO eK/eM=1.04193 | noGS(c_th=0.35)=1.11341 (f_K=0.52683) | GS(0.35,2.0)=1.23655 (f_K=0.55288, chi=0.213, kM/kV=2.30)
    Pm= 0.1000 | ISO eK/eM=0.10962 | noGS(c_th=0.35)=0.14658 (f_K=0.12784) | GS(0.35,2.0)=0.33542 (f_K=0.25117, chi=0.214, kM/kV=2.29)
    Pm= 0.0100 | ISO eK/eM=0.01106 | noGS(c_th=0.35)=0.02119 (f_K=0.02075) | GS(0.35,2.0)=0.13248 (f_K=0.11698, chi=0.213, kM/kV=2.28)
    Pm= 0.0010 | ISO eK/eM=0.00111 | noGS(c_th=0.35)=0.00474 (f_K=0.00472) | GS(0.35,2.0)=0.07607 (f_K=0.07070, chi=0.213, kM/kV=2.27)
    Pm= 0.0001 | ISO eK/eM=0.00011 | noGS(c_th=0.35)=0.00214 (f_K=0.00214) | GS(0.35,2.0)=0.05480 (f_K=0.05196, chi=0.213, kM/kV=2.27)

  (3b) Closure-constant sensitivity at eta=1e-5 (Rm~8.5e4): f_K=eps_K/eps_T vs eps_K/eps_M exponents:
    c_th=0.175, c_p=2.0 | [0.002..0.2]: f_K~Pm^0.188, eK/eM~Pm^0.242 | [1e-4..1e-2]: f_K~Pm^0.086, eK/eM~Pm^0.101 | smu_MHD=-0.80 sE=-1.87 sM=-3.86 sigJ=0.30
    c_th=0.350, c_p=2.0 | [0.002..0.2]: f_K~Pm^0.302, eK/eM~Pm^0.360 | [1e-4..1e-2]: f_K~Pm^0.178, eK/eM~Pm^0.192 | smu_MHD=-0.69 sE=-1.97 sM=-3.95 sigJ=0.45
    c_th=0.700, c_p=2.0 | [0.002..0.2]: f_K~Pm^0.634, eK/eM~Pm^0.684 | [1e-4..1e-2]: f_K~Pm^0.473, eK/eM~Pm^0.479 | smu_MHD=-0.43 sE=-2.30 sM=-4.66 sigJ=0.96
    c_th=0.350, c_p=1.0 | [0.002..0.2]: f_K~Pm^0.732, eK/eM~Pm^0.777 | [1e-4..1e-2]: f_K~Pm^0.476, eK/eM~Pm^0.480 | smu_MHD=-0.28 sE=-2.26 sM=-5.06 sigJ=0.89
    c_th=0.350, c_p=4.0 | [0.002..0.2]: f_K~Pm^0.152, eK/eM~Pm^0.210 | [1e-4..1e-2]: f_K~Pm^0.109, eK/eM~Pm^0.133 | smu_MHD=-0.91 sE=-1.88 sM=-3.60 sigJ=0.32

  (3c) Baseline (c_theta=0.35, c_perp=2.0) Rm sweep at Pm=1e-3 (Regime I -> II):
    eta=3e-03 Rm=   283.3 LamJ0= 0.09 chi=0.176 f_K=0.08973 eK/eM=0.09857 | smu_MHD=  nan | sE=-1.99 sM=-4.03 smu_sub=-0.03
    eta=1e-03 Rm=   848.8 LamJ0= 0.20 chi=0.213 f_K=0.07070 eK/eM=0.07607 | smu_MHD=-0.57 | sE=-2.01 sM=-4.08 smu_sub=-0.07
    eta=1e-04 Rm=  8518.8 LamJ0= 0.72 chi=0.247 f_K=0.06241 eK/eM=0.06656 | smu_MHD=-0.64 | sE=-2.02 sM=-4.09 smu_sub=-0.07
    eta=1e-05 Rm= 85364.9 LamJ0= 2.38 chi=0.258 f_K=0.06511 eK/eM=0.06965 | smu_MHD=-0.69 | sE=-2.01 sM=-4.07 smu_sub=-0.05

  (3d) Baseline (c_theta=0.35, c_perp=2.0) detailed Pm sweep at eta=1e-5 (Rm~8.5e4):
    Pm= 1.0000 Rm= 85172.0 LamJ0= 75.4 LamJ(sig)= 75.4 chi=0.258 f_K=0.50216 eK/eM=1.00867 | smu_MHD=-0.68 sE=  nan sM=  nan smu_sub= +nan Tu<=0:True
    Pm= 0.2000 Rm= 85291.8 LamJ0= 33.7 LamJ(sig)= 43.1 chi=0.258 f_K=0.29641 eK/eM=0.42129 | smu_MHD=-0.69 sE=  nan sM=  nan smu_sub= +nan Tu<=0:True
    Pm= 0.0500 Rm= 85334.3 LamJ0= 16.9 LamJ(sig)= 26.6 chi=0.258 f_K=0.17949 eK/eM=0.21876 | smu_MHD=-0.69 sE=  nan sM=  nan smu_sub= +nan Tu<=0:True
    Pm= 0.0100 Rm= 85355.0 LamJ0=  7.5 LamJ(sig)= 15.2 chi=0.258 f_K=0.10794 eK/eM=0.12100 | smu_MHD=-0.69 sE=  nan sM=  nan smu_sub= +nan Tu<=0:True
    Pm= 0.0020 Rm= 85363.1 LamJ0=  3.4 LamJ(sig)=  8.7 chi=0.258 f_K=0.07392 eK/eM=0.07982 | smu_MHD=-0.69 sE=-2.07 sM=-4.21 smu_sub=-0.13 Tu<=0:True
    Pm= 0.0005 Rm= 85366.1 LamJ0=  1.7 LamJ(sig)=  5.4 chi=0.258 f_K=0.05835 eK/eM=0.06197 | smu_MHD=-0.69 sE=-1.97 sM=-3.95 smu_sub=+0.02 Tu<=0:True
    Pm= 0.0001 Rm= 85367.7 LamJ0=  0.8 LamJ(sig)=  3.1 chi=0.258 f_K=0.04751 eK/eM=0.04988 | smu_MHD=-0.69 sE=-1.90 sM=-3.76 smu_sub=+0.14 Tu<=0:True

  (3e) Calibration check of baseline (c_theta=0.35, c_perp=2.0) vs Brandenburg (2014) Y5-Y7 (Rm~1280):
    (eK/eM)/(eK/eM)_Pm=1 at Rm~1290:
      Pm=0.5: DNS(B14 Y6, resolved)=0.684 | GS-ANISO(0.35,2.0)=0.659 | ISO=0.510
      Pm=0.2: DNS(B14 Y7, k_nu=356>256)=0.351 | GS-ANISO(0.35,2.0)=0.392 | ISO=0.207
[PASS] Module 3: 2D closure matched-c_theta ablation, (c_theta, c_perp) sensitivity, and calibration verified.

==============================================================================
MODULE 4: DIRECT 3D WELL-RESOLVED SUB-RESISTIVE QSMHD DNS (48^3, k_max/k_nu>=1.8)
==============================================================================
  A_uniformB0_kz0  gJ= 0.0 N_f= 0.00 k_nu=8.28/16 (kmax/k_nu=1.93) | E=1.125 Ekz0/E=0.233 Epar_hi/Ehi=0.354 f_K=1.0000
  A_uniformB0_kz0  gJ= 3.0 N_f= 1.95 k_nu=6.69/16 (kmax/k_nu=2.39) | E=0.564 Ekz0/E=0.481 Epar_hi/Ehi=0.580 f_K=0.3646
  A_uniformB0_kz0  gJ=20.0 N_f=12.65 k_nu=5.76/16 (kmax/k_nu=2.78) | E=0.349 Ekz0/E=0.811 Epar_hi/Ehi=0.906 f_K=0.1857
  B_curved_nokz0   gJ= 0.0 N_f= 0.00 k_nu=8.76/16 (kmax/k_nu=1.83) | E=1.261 Ekz0/E=0.000 Epar_hi/Ehi=0.219 f_K=1.0000
  B_curved_nokz0   gJ= 3.0 N_f= 1.81 k_nu=6.36/16 (kmax/k_nu=2.52) | E=0.442 Ekz0/E=0.000 Epar_hi/Ehi=0.417 f_K=0.2373
  B_curved_nokz0   gJ=20.0 N_f=12.11 k_nu=4.28/16 (kmax/k_nu=3.74) | E=0.096 Ekz0/E=0.000 Epar_hi/Ehi=0.553 f_K=0.0497
  Exact Thm 3 prerequisite eps_K == 2*nu*S_rms^2 on 48^3 flow: max rel err = 5.21e-16
[PASS] Module 4: Well-resolved 48^3 QSMHD DNS (k_max/k_nu >= 1.83) verified.
       (Note: Previous under-resolved 36^3 3D dynamo runs were removed per Reviewer Request 3.)

==============================================================================
ALL VERIFICATIONS PASSED | Wall: 65.77s | CPU: 64.44s
==============================================================================
```

## Sources

All sources listed below were downloaded and read directly from their arXiv HTML/PDF files:

1. A. A. Schekochihin (2022), *MHD Turbulence: A Biased Review*, J. Plasma Phys. 88, 905880501, Sec. 13.1, 13.3, 13.4. https://arxiv.org/abs/2010.00699 (arXiv DOI: `10.48550/arXiv.2010.00699`).
2. J. Warnecke, M. J. Korpi-Lagg, F. A. Gent & M. Rheinhardt (2023), *Numerical evidence for a small-scale dynamo approaching solar magnetic Prandtl numbers*, Nature Astronomy 7, 662–668. https://arxiv.org/abs/2306.03991 (DOI: `10.1038/s41550-023-01975-1`).
3. M. Irshad, K. Subramanian & P. Bhat (2026), *Small-scale dynamo saturation across magnetic Prandtl numbers using the EDQNM closure*, Eqs. (9)–(20), Sec. V.4, Fig. 19. https://arxiv.org/abs/2607.02743 (arXiv DOI: `10.48550/arXiv.2607.02743`).
4. W.-J. Jiang, L. Ni, C.-L. Jin, Z. Xu & M. Zhang (2026), *Research Progress on Solar Small-Scale Dynamo*, Sec. 3.3 and 4.2. https://arxiv.org/abs/2607.02009 (DOI: `10.1088/1674-4527/ae8426`).
5. A. B. Iskakov, A. A. Schekochihin, S. C. Cowley, J. C. McWilliams & M. R. E. Proctor (2007), *Numerical demonstration of fluctuation dynamo at low magnetic Prandtl numbers*, Phys. Rev. Lett. 98, 208501. https://arxiv.org/abs/astro-ph/0702291 (DOI: `10.1103/PhysRevLett.98.208501`).
6. A. A. Schekochihin, A. B. Iskakov, S. C. Cowley, J. C. McWilliams, M. R. E. Proctor & T. A. Yousef (2007), *Fluctuation dynamo and turbulent induction at low magnetic Prandtl numbers*, New J. Phys. 9, 300. https://arxiv.org/abs/0704.2002 (DOI: `10.1088/1367-2630/9/8/300`).
7. G. Sahoo, P. Perlekar & R. Pandit (2011), *Systematics of the magnetic-Prandtl-number dependence of homogeneous, isotropic magnetohydrodynamic turbulence*, New J. Phys. 13, 013036, Table 6. https://arxiv.org/abs/1006.5585 (DOI: `10.1088/1367-2630/13/1/013036`).
8. A. Brandenburg (2011), *Nonlinear small-scale dynamos at low magnetic Prandtl numbers*, ApJ 741, 92, Table 1–2. https://arxiv.org/abs/1106.5777 (DOI: `10.1088/0004-637X/741/2/92`).
9. A. Brandenburg (2014), *Magnetic Prandtl number dependence of kinetic-to-magnetic dissipation ratio*, ApJ 791, 12, Table 1 (Runs Y5–Y7). https://arxiv.org/abs/1404.6964 (DOI: `10.1088/0004-637X/791/1/12`).
10. J. Schober, D. R. G. Schleicher, C. Federrath, S. Bovino & R. S. Klessen (2015), *Saturation of the Turbulent Dynamo*, Phys. Rev. E 92, 023010, Table 1. https://arxiv.org/abs/1506.02182 (DOI: `10.1103/PhysRevE.92.023010`).
11. M. E. McKay, A. Berera & R. D. J. G. Ho (2019), *Fully-resolved array of simulations investigating the influence of the magnetic Prandtl number on MHD turbulence*, Phys. Rev. E 99, 013101. https://arxiv.org/abs/1806.10202 (DOI: `10.1103/PhysRevE.99.013101`).
12. F. Rincon (2019), *Dynamo theories*, J. Plasma Phys. 85, 205850401. https://arxiv.org/abs/1903.07829 (DOI: `10.1017/S0022377819000539`).
13. A. Brandenburg & M. Rempel (2019), *Reversed dynamo at small scales and large magnetic Prandtl number*, ApJ 879, 57, Table 1–2. https://arxiv.org/abs/1903.11869 (DOI: `10.3847/1538-4357/ab24bd`).
14. A. Seta, P. J. Bushby, A. Shukurov & T. S. Wood (2020), *On the saturation mechanism of the fluctuation dynamo at $\mathrm{Pm} \ge 1$*, Phys. Rev. Fluids 5, 043702. https://arxiv.org/abs/2003.07997 (arXiv DOI: `10.48550/arXiv.2003.07997`).
15. A. K. Galishnikova, M. W. Kunz & A. A. Schekochihin (2022), *Tearing Instability and Current-Sheet Disruption in the Turbulent Dynamo*, Phys. Rev. X 12, 041027. https://arxiv.org/abs/2201.07757 (arXiv DOI: `10.48550/arXiv.2201.07757`).

## Comparison with known results

- **Earlier Physics Commons submissions on PC-005918:** There are **0 earlier accepted solutions** on PC-005918 (this revises open Issue #11956). One partly-upheld Challenge (**Issue #10212**) noted that Irshad, Subramanian & Bhat (2026, `2607.02743`) relies on an isotropic EDQNM closure incapable of capturing intermittency and that its low-$\mathrm{Pm}$ Fig. 19 spectrum is evaluated at $\mathrm{Rm} = 520$ rather than $\mathrm{Rm} \ge 10^6$. Our work identifies the underlying physical artifact of isotropic EDQNM and extends the analysis into an anisotropic two-regime framework:
  1. **Beyond Irshad, Subramanian & Bhat (2026) (`2607.02743`):** Whereas Irshad et al. conclude that saturated low-$\mathrm{Pm}$ dynamos enter an *"effective $\mathrm{Pm}=1$ regime"* with $E(k)$ truncating on top of $M(k)$ at $k_\eta$ and $\varepsilon_K/\varepsilon_M \approx \mathrm{Pm}$, Theorem 1 and Module 2 prove that this locking is a structural consequence of angular isotropization ($\mu^2 \to 1/3$), persisting even when symmetric $(\nu+\eta)k^2$ damping is replaced by separate $(\nu k^2, \eta k^2)$ damping. Restoring angular resolution and inertial-range perpendicular focusing (Theorem 2 & Module 3) recovers an extended sub-resistive kinetic cascade ($k_\eta < k < k_\nu$) with $E_K \gg E_M$, strictly negative $T_u(k)$, and a shallower-than-linear dissipation ratio ($68.5\times$ to $498\times$ larger than isotropic closure at $\mathrm{Pm}=10^{-3}\text{--}10^{-4}$ at baseline constants $c_\theta=0.35, c_\perp=2.0$, with closure-dependent exponent ranging across $0.15\text{--}0.73$ for $\varepsilon_K/\varepsilon_T$ and $0.21\text{--}0.78$ for $\varepsilon_K/\varepsilon_M$ over the tested $(c_\theta, c_\perp)$ grid).
  2. **Comparison with published 3D DNS (Brandenburg 2011, 2014; Sahoo et al. 2011; McKay et al. 2019; Brandenburg & Rempel 2019):** Our two-regime boundary $\Lambda_J(\sigma_J)=1$ provides a framework for interpreting the variation of empirical low-$\mathrm{Pm}$ exponents across finite-$\mathrm{Rm}$ DNS (Brandenburg 2011 at $\mathrm{Rm} \approx 220$ reporting $\mathrm{Pm}^{0.5}\text{--}\mathrm{Pm}^{0.6}$, Brandenburg 2014 at $\mathrm{Rm} \approx 1280$ reporting $\approx 0.4\,\mathrm{Pm}^{1/3}$, and McKay et al. 2019 demonstrating that under-resolved DNS systematically overestimates the steepness of $\varepsilon_K/\varepsilon_M$ vs. $\mathrm{Pm}$). Theorem 2(a) explains why $T_u(k) < 0$ across small scales at $\mathrm{Pm} \lesssim 0.1$ (Brandenburg & Rempel 2019), and our closure saturation ratio ($\chi \approx 0.21\text{--}0.26$) sits in the range of 3D DNS ($0.12\text{--}0.44$) rather than the low value ($0.0238$) of the Schober et al. (2015) ambipolar-drift model.
  3. **Comparison with Sahoo et al. (2011), Schekochihin (2022), Seta et al. (2020), Galishnikova et al. (2022), and Warnecke et al. (2023):** Warnecke et al. (2023) probed $\mathrm{Pm}$ down to $0.0031$ strictly in the kinematic stage, while Seta et al. (2020) and Galishnikova et al. (2022) focused on $\mathrm{Pm} \ge 1$. Theorem 3 extends the exact stretching-to-strain saturation identity to arbitrary $\mathrm{Pm}$ and evaluates it directly on Brandenburg (2014) $512^3$ DNS ($\alpha_{\text{str}}^{\text{sat}} = 0.036\text{--}0.043$), while revised Theorem 4 shows why ordinary first-order magnetic increments below $\ell_\eta$ approach smooth linear scaling $\zeta_p^{(1),b} = p$ (consistent with Sahoo et al. 2011 Table 6 showing $\zeta_6^b/\zeta_3^b = 1.80 \pm 0.10$ approaching $2.0$ at $\mathrm{Pm}=0.01$), why local sub-resistive magnetic fluctuations require second-order or gradient increments and carry no factor-of-4 intermittency suppression, and why vorticity flatness outpaces current flatness ($F_\omega/F_J \gg 1$) at $\mathrm{Pm} \ll 1$.
