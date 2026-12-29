# PC-004205: Energy-Budget & Sheet-Length Bounds, Conditional Transrelativistic Kinetic Classification, Lorentz Symmetry-Breaking Analysis, and Published 2D PIC Benchmarks for Semirelativistic Proton Reconnection Spectra

## Result

Working under the upheld Physics Commons Challenge `#4549` definition—where the downstream proton kinetic-energy spectrum $f_E(E) \equiv dN_p/dE$ with $E = (\gamma_p - 1)m_p c^2$ ($x \equiv E/(m_p c^2)$, $u \equiv p/(m_p c) = \sqrt{x(x+2)}$, $\beta_p = u/(x+1)$) is a **simultaneous downstream proton-number census in the initial upstream rest frame** using a common downstream selection protocol across sheet lengths $L/d_i$—we establish four rigorously scoped analytical and computational results for two-dimensional antiparallel ($B_g = 0$), low-$\beta$, physical-mass-ratio ($\mu = m_p/m_e = 1836$) electron–proton reconnection in the semirelativistic regime $\mu^{-1} \ll \sigma_i \lesssim 1$, while demonstrating that **neither a persistent proton power law below $m_p c^2$ nor the $\sigma_i$-dependence of any slope change $\Delta p$ near $m_p c^2$ is established by existing published PIC simulations or reduced transport models**:

1. **Exact Energy-Conservation Bounds & Dual-Regime Sheet-Length Criterion $L_{\rm crit}(\sigma_i)$ (Theorem 1):**
   - Because the cold upstream Poynting inflow per $e$–$p$ pair is $\sigma_i m_p c^2$, the downstream mean proton kinetic energy satisfies $\langle x \rangle_{\rm ds} = \eta_p(\sigma_i)\sigma_i$ with $\eta_p = f_{\rm conv}(1 - q_e) < 1$ (typically $0.25\text{--}0.55$). Consequently, any persistent ($L$-independent fraction $\phi_1 > 0$) nonthermal power law extending to the Hillas/plasmoid confinement momentum $u_{\rm cut}(L) \propto \sqrt{\sigma_i}(L/d_i) \to \infty$ **must satisfy $p_{\rm UR}(\sigma_i) > 2$** (Proposition 1.1). Any test-particle steady-state solution with $p_{\rm UR} \le 2$ is **energetically inadmissible** as a large-$L$ persistent spectrum.
   - Any hard $p_< = 1$ injection shelf on $[\kappa_1\sigma_i, x_0]$ carrying number fraction $\phi_<$ obeys the $\sigma_i$-independent bound $(R - 1)/\ln R \le \eta_p/(\phi_<\kappa_1)$ ($R = x_0/(\kappa_1\sigma_i)$), forcing $x_0 \propto \sigma_i$ (e.g., $x_0 \le 2.29\,\sigma_i$ for $\eta_p = 0.35, \phi_< = 0.50, \kappa_1 = 0.10$, and $x_0 \le 3.43\,\sigma_i$ for $\eta_p = 0.40, \phi_< = 0.50, \kappa_1 = 0.05$). This explains why the $p \approx 1$ shelf noted by Werner et al. (2018, `1612.04493`) terminates near $E \approx 10^3\,\mathrm{MeV}$ at $\sigma_i = 3$: that break is the Alfvénic injection scale $x_{\rm inj} \sim 0.4\text{--}0.5\,\sigma_i$, not a rest-mass break. Above $x_{\rm inj}$, a nonrelativistic power law $f_E \propto x^{-p_{\rm NR}}$ on a finite span $[x_{\rm inj}, x_{\rm top}]$ ($R_{\rm NR} \equiv x_{\rm top}/x_{\rm inj}$) **admits $p_{\rm NR} \le 2$** whenever $R_{\rm NR} \le R_{\rm crit}$ (e.g., at $\eta_p = 0.40, \phi_{\rm nt} = 0.20, \kappa_{\rm inj} = 0.50$, $R_{\rm crit} = 50.44$ and $p_{\rm NR,\min}(R_{\rm NR}) = 0.943, 1.655, 1.998$ for $R_{\rm NR} = 10, 20, 50$); **only for an extended nonrelativistic tail with $x_{\rm top} \gg x_{\rm inj}$** ($R_{\rm NR} > R_{\rm crit}$, approaching $R_{\rm NR} \to \infty$) does energy conservation force $p_{\rm NR} \ge 2 + [\eta_p/(\phi_{\rm nt}\kappa_{\rm inj}) - 1]^{-1} > 2$ (e.g., $2.117$ at $R_{\rm NR} = 100$, $2.266$ at $10^3$, $2.333$ as $R_{\rm NR} \to \infty$) (Proposition 1.2).
   - Simultaneously resolving $\ge 1$ decade below $m_p c^2$ (above $x_{\rm inj} \approx 0.5\,\sigma_i$) **and** $\ge 1$ decade above $m_p c^2$ ($u_{\rm cut} \ge \sqrt{10 \times 12} = 10.954$) requires **both** $\sigma_i \le 0.20$ and $L/d_i \ge 10.954/(f_c\sqrt{\sigma_i})$ (Proposition 1.3). Benchmarking 9 published 2D $\mu = 1836, B_g = 0$ PIC runs spanning $\sigma_i \in [0.03, 30]$ yields a confinement fraction (under the `M1` cutoff fit) $f_c = r_L(u_c)/L_x \in [0.0291, 0.0722]$ (median $0.0462$ for a $\nu = 2$ super-exponential cutoff; $f_{c,1} \in [0.0081, 0.0177]$, median $0.0114$, for an exponential $\nu = 1$ break). At $\sigma_i = 0.10$, this requires $L_{\rm crit} \approx 770\,d_i$ ($\nu = 2, f_c = 0.045$) to $3464\,d_i$ ($\nu = 1, f_{c,1} = 0.010$), quantitatively explaining why **zero** published 2D $\mu = 1836, B_g = 0$ low-$\beta$ PIC simulations (`1612.04493`: $38\,d_i$; `2507.12509`: $17.4\,d_i$; `1803.05556`: $125\text{--}233\,d_i$; `#7390`: $51.2\,d_i$) have resolved both sides of $E = m_p c^2$.

2. **Exact Census Slope Identity, Conditional Steepening/Monotonicity, `#4549` Reconciliation, and Breakdown of Lorentz Charge-Conjugation Symmetry (Theorem 2):**
   - For any isotropic momentum-space distribution $f_u(u) \equiv dN_p/du$ with local momentum index $\delta_u(u) \equiv -d\ln f_u/d\ln u$, the simultaneous upstream-rest-frame census $f_E(x) = f_u(u)/\beta_p$ has exact local kinetic-energy slope
     $$p(x) \equiv -\frac{d\ln f_E}{d\ln x} = \delta_u(u(x))\frac{x+1}{x+2} + \frac{1}{(x+1)(x+2)}.$$
   - Passing to the planar crossing flux $j(E) = \frac{1}{4}\beta_p c\,f_E(E)$ subtracts $1/[(x+1)(x+2)]$ (recovering Challenge `#4549` identically) and increases the asymptotic transition jump by exactly $+1/2$ ($\Delta p_{\rm flux} = \delta_u/2$ vs $\Delta p_{\rm census} = (\delta_u - 1)/2$).
   - **Conditional steepening and monotonicity for constant $\delta_u$:** For a pure momentum power law $f_u \propto u^{-\delta_u}$, $p_{\rm NR} = (\delta_u + 1)/2$, $p_{\rm UR} = \delta_u$, and $\Delta p = (\delta_u - 1)/2 = p_{\rm NR} - 1 = (p_{\rm UR} - 1)/2$. Proposition 1.1 alone yields **only $\delta_u > 2$**, which gives **only $\Delta p > 1/2$** ($p_{\rm NR} > 3/2$) and does **not** guarantee monotonicity or $\Delta p \ge 1$: for $2 < \delta_u < 3$, $p(x)$ is **non-monotonic**, dipping below $p_{\rm NR}$ at $x_{\min}(\delta_u) = [\sqrt{1+\delta_u} - (\delta_u - 1)]/\delta_u$ before rising to $\delta_u$ (e.g., $\delta_u = 2.50$ gives $\Delta p = +0.75$ and a dip of $-0.0083$ at $x_{\min} = 0.148$). Strict monotonicity ($dp/dx > 0\;\forall x > 0$) and $\Delta p \ge 1$ hold **if and only if $\delta_u \ge 3$ ($p_{\rm NR} \ge 2$)**—which requires the additional extended-NR-tail condition ($x_{\rm top} \gg x_{\rm inj}$) of Proposition 1.2 rather than Proposition 1.1 alone. Whenever $\delta_u \ge 3$, the transition is broad and shifted above $m_p c^2$: $\Phi(1;\delta_u) = (\delta_u - 2)/[3(\delta_u - 1)] \in [1/6, 1/3)$, $x_{50}(\delta_u) \in (2.00, 3.562]$, and $x_{90} \in [21.82, 27.65]$ (for $\delta_u \in [3, 6]$).
   - **Withdrawal of universal proton–electron ultrarelativistic slope equality (exact symmetry-breaking result):** The 3D relativistic Lorentz force in 2D antiparallel reconnection fields is invariant under $(q, z, p_z) \mapsto (-q, -z, -p_z)$ **only in the special zero-in-plane-electric-field case $E_x = E_y = B_z = 0$** (where Boris integration confirms `0.000e+00` same-mass error and `5.868e-07` proton-vs-electron energy difference at $E_0 = 20\,m_p c^2$). At **fixed nonzero $E_x$ or $E_y$** (which are generically nonzero in real 2D electron–proton reconnection due to Hall, ambipolar/charge-separation, and in-plane motional electric fields), the $q E_x$ and $q E_y$ forces **change sign** and break trajectory invariance at $O(1)$: adding a constant $E_x = 0.05$ produces `max|diff| = 2.071` and a `70.9%` mismatch in energy gain (`E_+ = 21.28809` vs `E_- = 20.37499`; electron `E_e = 20.38243`, `70.3%` energy-gain mismatch), while $E_y = 0.05$ produces `max|diff| = 1.729` and an `82.1%` energy-gain mismatch. Accordingly, we **do not claim** that protons and electrons must share the same ultrarelativistic spectral slope ($p_{p,\rm UR} = p_{e,\rm UR}$).

3. **Conditional Transrelativistic Kinetic Classification Across Four Reduced 2D Reconnection Mechanisms, Hardening vs. Steepening, and Theorem 1 Admissibility (Theorems 3–4):**
   Solving the steady-state relativistic momentum-space Fokker–Planck and jump-transport equations across $x = 1$ (verified to `2.5e-5–1.3e-4` by a conservative finite-volume PDE solver, symplectic Boris integration, and Gillespie CTMC) shows that reduced transport mechanisms produce **qualitatively different** subrelativistic functional forms and opposite signs of $\Delta p$:
   - **Class I (Dual power law below and above $m_p c^2$ under pure advective/adiabatic transport):**
     - *Class I-a (Guiding-center 1st-order Fermi + advective escape):* $f_E(x) \propto (x+1)[x(x+2)]^{-(\delta_u+1)/2}$, $\Delta p = (\delta_u - 1)/2$ (admissible for $L \to \infty$ iff $\delta_u > 2$; strictly monotonic with $\Delta p \ge 1$ iff $\delta_u \ge 3$).
     - *Class I-b (Discrete relativistic head-on mirror reflections):* Exact Cramér–Lundberg UR jump eigenvalue $\int_0^1 (\mu+\beta_A)[K(\mu)^{\delta_{\rm UR}-1}-1]\,d\mu = \eta_{\rm esc}\beta_A$ (verified by 180,000-particle CTMC to `< 0.07`). Finite-$\beta_A$ jump hardening lowers $\delta_{\rm UR}(\sigma_i)$ as $\sigma_i$ rises; at $\eta_{\rm esc} = 2.0$, $\sigma_i = 0.03$ ($\delta_{\rm UR} = 2.658$) and $\sigma_i = 0.10$ ($2.189$) are admissible ($p_{\rm UR} > 2$), whereas **$\sigma_i = 0.30$ yields $\delta_{\rm UR} = 1.809 < 2$ (MC `1.751`), which is energetically inadmissible under Theorem 1** as a large-$L$ persistent spectrum (admissibility requires $\eta_{\rm esc} > \eta_{\rm esc,\min}(0.30) = 2.716$; at $\eta_{\rm esc} = 4.0$, $\delta_{\rm UR} = 2.278$, MC `2.232`, restoring admissibility).
     - *Class I-c (Generalized semirelativistic compressing-plasmoid betatron acceleration, extending Hakobyan et al. 2021 `2006.12530`):* Exact cylindrical force balance + Faraday's law gives a $\kappa$-independent momentum power law $\delta_u^{\rm comp}(\sigma_i) = 1 + 4\beta_{\rm sh}(\sigma_i)$ ($p_{\rm UR} > 2$ for all $\beta_{\rm sh} > 1/4$). Two-species Synge/Maxwell–Jüttner thermodynamics stiffens $\hat{\gamma}_{\rm eff}(\sigma_i)$ monotonically from $4/3$ ($\sigma_i \gg 1$) to $19/12 = 1.5833$ ($\sigma_i \ll 1$), giving $\Delta p_{\rm comp} = 2\beta_{\rm sh} \in [1.019, 1.738]$ at $\chi_{\rm eq} = 1.5$ (all $\delta_u > 3$) and $[0.679, 1.158]$ at $\chi_{\rm eq} = 1.0$ (where $\sigma_i \ge 1$ has $2 < \delta_u < 3$), directly verified across $x = 1$ by symplectic 3D Boris integration (`max |p_E err| = 0.0019–0.0146`).
   - **Class II (No power law below $m_p c^2$ — velocity-exponential for $x \ll 1$, power law only for $x \gg 1$):**
     - *Class II-a (Transrelativistic direct $E_{\rm rec}$ + $B_1$ magnetization, extending Uzdensky 2022 `2007.09533`):* $f_E^{\rm (dir)}(x) \propto \beta_p^{-1}\exp[-(\kappa_1/\beta_A)\operatorname{arccosh}(1+x)]$, velocity-exponential $x^{-1/2}e^{-\kappa_1 v_p/V_A}$ at $x \ll 1$; UR power law $p_{\rm UR} = \kappa_1/\beta_A$ only for $x \gg 1$ (admissible for $L \to \infty$ iff $\kappa_1/\beta_A > 2$).
     - *Class II-b (Transrelativistic 2nd-order stochastic Fermi + ballistic trapping at $\alpha = 2$):* $f_E^{\rm (F2,\alpha=2)}(x) \propto (x+1)\exp[-\nu\operatorname{arccosh}(1+x)]$ with $\nu = \sqrt{1 + c_{\rm tr}/(c_D\sigma_i)}$, velocity-exponential $e^{-\nu v_p/c}$ at $x \ll 1$; UR power law $p_{\rm UR} = \nu - 1$ only for $x \gg 1$ (admissible for $L \to \infty$ iff $\nu > 3$, i.e. $c_{\rm tr}/(c_D\sigma_i) > 8$).
   - **Coupled Transport (Theorem 4): Both Steepening and Hardening Occur Depending on Unfixed Transport Ratios:**
     - *Master Advective + Ballistic 1st-Order Fermi:* $f_E(x) \propto (x+1)[x(x+2)]^{-(\delta_0+1)/2}\exp[-\lambda_{\rm bal}(\sigma_i)\operatorname{arccosh}(1+x)]$ steepens from $p_{\rm NR} = (\delta_0 + 1)/2$ to $p_{\rm UR} = \delta_0 + \lambda_{\rm bal}(\sigma_i)$ (admissible iff $\delta_0 + \lambda_{\rm bal} > 2$), with $\Delta p = (\delta_0 - 1)/2 + \lambda_{\rm bal}(\sigma_i)$ growing as $\sigma_i$ decreases.
     - *Coupled 1st-Order + 2nd-Order Fermi (advective escape):* Exact UR root $(p_{\rm UR}-1)[a + d_0(p_{\rm UR}+2)] = \varepsilon$ steepens iff $d_0/a < (p_{\rm NR}+2)^{-1}$ and is energetically admissible ($p_{\rm UR} > 2$) iff $\varepsilon > a + 4 d_0$. In the equal-coefficient benchmark ($c_{\rm F1} = c_{\rm F2} = 0.25, \eta_{\rm adv} = 1.0$), the crossover occurs at $\sigma_{i,\rm cross} = 0.04314$ and the Theorem 1 admissibility limit is exact at $\sigma_{i,\rm adm} = 1/3$: thus the model steepens only at $\sigma_i = 0.01, 0.03$ ($\Delta p = +0.571, +0.138$), **hardens rather than steepens across $\sigma_i = 0.10, 0.30, 1.00, 3.00$** ($\Delta p = -0.282, -0.493, -0.432, -0.239$), and the solutions at **$\sigma_i = 1.00$ ($p_{\rm UR} = 1.568$, PDE `1.562`) and $\sigma_i = 3.00$ ($p_{\rm UR} = 1.261$, PDE `1.256`) are energetically inadmissible under Theorem 1** as large-$L$ persistent spectra.

4. **Quantitative Benchmark Against 9 Vector-Extracted Published 2D $\mu = 1836, B_g = 0$ PIC Proton Spectra — Class II-b (`M3`) Wins 8 of 9 Runs:**
   - Extracting exact vector coordinates from `1612.04493` Fig. 21c–21i ($\sigma_i = 0.03\text{--}30$, calibrated to `0.000` against all 7 printed electron slopes), `1803.05556` Fig. 3 Run B1 ($\sigma_i = 0.3, \beta = 3\times 10^{-4}, L_x = 134\,d_i$), and `1906.03297` Fig. 9 Run A8 ($\sigma_i = 1, \kappa = 1, \Theta_e = 1, L/\rho_{L,i} = 245.2$) and comparing equal-complexity 3-parameter models (`M0` unbroken energy PL, `M1` Class I dual PL, `M2` Class II-a direct rapidity law, `M3` Class II-b 2nd-order Fermi rapidity law) plus thermal Maxwell–Jüttner (`MJ`) shows:
     - **(a) Class II-b (`M3`) — which has NO power law below $m_p c^2$ — achieves the lowest log-RMSE in 8 of 9 runs** (all 7 `Werner+2018` runs `W18_s0.03`–`W18_s30` plus `P19_s1.0`; every run except `B18_s0.3`, where `M1` is lowest at `0.0376` vs `0.0626` for `M3`, `0.0507` for `M2`, and `0.0531` for `M0`). In particular, on the low-$\sigma_i$ subrelativistic runs `W18_s0.03` and `W18_s0.1`, `M3` beats `M1` by `0.2386` vs `0.3244` and `0.0171` vs `0.0600` ($3.5\times$ lower RMSE).
     - **(b) Nonthermality and confinement scaling:** All 9/9 late-time ($t > t_A$) published spectra are decisively nonthermal (best 3-parameter transport model beats `MJ` by $3.7\times\text{--}35.1\times$ in log-RMSE), and 7/7 runs with $\sigma_i \ge 0.3$ favor curved momentum-space `M1` over unbroken energy PL `M0` (yet 6 of those 7 are even better fit by `M3`).
     - **(c) Revised conclusion:** Because existing published boxes fall well below $L_{\rm crit}(\sigma_i)$ (Theorem 1), because **8 of 9** benchmarked published spectra are best fit by `M3` (which has **no power law below $m_p c^2$**), and because reduced kinetic models can yield either steepening, hardening (e.g., equal-coefficient F1+F2 for $\sigma_i \in [0.1, 3]$), or no subrelativistic power law at all (Class II), **neither the existence of a persistent proton power law below $m_p c^2$ nor the dependence of $\Delta p$ on $\sigma_i$ is established**.

## Claim

**`partial result`**

**What is established here:**
- **Exact energy-conservation and sheet-length constraints (Theorem 1):** $p_{\rm UR} > 2$ for any persistent large-$L$ UR power law (Proposition 1.1); $\sigma_i$-independent termination $x_0 \propto \sigma_i$ of any hard $p_< = 1$ shelf and the exact finite-span vs. extended-tail ($x_{\rm top} \gg x_{\rm inj}$) lower bound $p_{\rm NR,\min}(R_{\rm NR})$ showing that $p_{\rm NR} > 2$ requires $R_{\rm NR} > R_{\rm crit}$ (Proposition 1.2); and the PIC-calibrated dual-decade sheet-length criterion $L_{\rm crit}(\sigma_i)$ (Proposition 1.3), proving why no existing 2D $\mu = 1836, B_g = 0$ PIC simulation resolves both sides of $E = m_p c^2$.
- **Exact `#4549`-compliant simultaneous-census kinematics and negative symmetry result (Theorem 2):** Exact local slope identity $p(x) = \delta_u(u)\frac{x+1}{x+2} + \frac{1}{(x+1)(x+2)}$, exact `#4549` crossing-flux reconciliation, exact conditional steepening/monotonicity criteria for constant $\delta_u$ (Proposition 1.1 alone yields only $\delta_u > 2 \Rightarrow \Delta p > 1/2$ with a non-monotonic low-$x$ dip for $2 < \delta_u < 3$; strict monotonicity and $\Delta p \ge 1$ hold iff $\delta_u \ge 3$), broad shifted transition midpoint $x_{50} \in (2.00, 3.562]$, and an explicit **negative symmetry proof and Boris counterexample** showing that $(q, z, p_z) \to (-q, -z, -p_z)$ holds only when $E_x = E_y = B_z = 0$ and fails at $O(1)$ for nonzero $E_x$ or $E_y$—withdrawing any symmetry-based claim that $p_{p,\rm UR} = p_{e,\rm UR}$.
- **Conditional transrelativistic transport classification and energetic admissibility boundaries (Theorems 3–4):** Exact closed-form and numerical solutions across four reduced 2D acceleration mechanisms (Class I-a/b/c, Class II-a/b, Master advective+ballistic, and coupled F1+F2), including the semirelativistic compressing-plasmoid betatron model (`Class I-c`, extending `2006.12530`) with exact Synge two-species EOS $\hat{\gamma}_{\rm eff}(\sigma_i) \in (4/3, 19/12]$; explicit Theorem 1 admissibility conditions flagging $p_{\rm UR} < 2$ test-particle solutions (`1.809` at $\sigma_i = 0.30, \eta_{\rm esc} = 2.0$ in Class I-b; `1.568` and `1.261` at $\sigma_i = 1.0, 3.0$ in equal-coefficient F1+F2) as energetically inadmissible; and demonstration that equal-coefficient F1+F2 hardens ($\Delta p < 0$) across $\sigma_i = 0.10\text{--}3.00$.
- **Quantitative 9-run published 2D PIC benchmark:** Vector-extracted and calibrated comparison across 9 published 2D $\mu = 1836, B_g = 0$ PIC runs showing universal plasmoid confinement scaling $u_c = f_c\sqrt{\sigma_i}(L_x/d_i)$ ($f_c \in [0.0291, 0.0722]$, median `0.0462`), decisive nonthermality vs. thermal `MJ` in 9/9 runs ($3.7\times\text{--}35.1\times$ lower RMSE), and **that the Class II-b model (`M3`)—which has no power law below $m_p c^2$—achieves the lowest RMSE in 8 of 9 runs (all except `B18_s0.3`)**.

**What is explicitly NOT established (what remains open):**
- **Neither a persistent proton power law below $m_p c^2$ nor the $\sigma_i$-dependence of $\Delta p$ is established.** In our own 9-run published PIC benchmark, the Class II-b model (`M3`, which has no subrelativistic power law) has the lowest RMSE in 8 of 9 runs (every run except `B18_s0.3`), and our reduced transport theory shows that different physically motivated mechanisms yield qualitatively incompatible outcomes—dual power law with steepening (Class I-a/c, Master F1+ballistic), hardening across $\sigma_i = 0.1\text{--}3$ (equal-coefficient F1+F2), or no power law below $m_p c^2$ at all (Class II-a/b).
- Because no first-principles 2D $\mu = 1836, B_g = 0$ low-$\beta$ PIC simulation has yet been run at $\sigma_i \le 0.2$ with $L/d_i \gtrsim 10^3\text{--}10^4$ and $t \gtrsim 2\,t_A$ (the minimum box size required by Proposition 1.3 and $x_{50} \approx 2.6\text{--}3.6$), and because reduced kinetic models do not determine from first principles the nonlinear transport weights ($\eta_{\rm adv}, \eta_{\rm bal}, c_{\rm F2}/c_{\rm F1}, \chi_{\rm eq}$) or the net effect of macroscopic in-plane electric fields $E_x, E_y$ on high-energy proton vs. electron slopes, establishing the true $L/d_i \to \infty$ functional form below $m_p c^2$, the sign and $\sigma_i$-dependence of $\Delta p$, and whether $p_{p,\rm UR}$ approaches $p_{e,\rm UR}$ remains open for future multi-thousand-$d_i$ physical-mass-ratio PIC simulations.

## Which open part

PC-004205 poses two intertwined open questions for 2D antiparallel ($B_g = 0$), low-$\beta$, $\mu = 1836$ semirelativistic ($\mu^{-1} \ll \sigma_i \lesssim 1$) reconnection under the `#4549` simultaneous downstream rest-frame census convention:
1. **Large-sheet-length existence and functional form of $dN_p/dE$ as $L/d_i \to \infty$:** Does a nonthermal proton power-law interval persist as $L/d_i$ grows, and what is its functional form across $E \sim m_p c^2$?
2. **Steepening near $E = m_p c^2$ and $\sigma_i$-dependence:** If $dN_p/dE$ steepens near $E = m_p c^2$, what is the slope change $\Delta p$ and how does it depend on $\sigma_i$?

Prior work left **four specific gaps** addressed by this partial result:
- **Gap 1 (Werner et al. 2018 `1612.04493`, Secs. 4.2 & 6; Guo et al. 2025 `2506.19938`, Sec. 5):** Werner et al. left low-$\sigma_i$ proton spectra uncharacterized, noting a $p \approx 1$ shelf terminating near $10^3\,\mathrm{MeV}$ at $\sigma_i = 3$ and asking whether a break occurs near $m_p c^2$ at large $L$. Existing analytical models (`2006.12530`, `2007.09533`, `2302.12737`) assumed $v = c$, while `2404.12276` and `2407.10933` assumed $E \ll m_p c^2$. Here we supply exact energy-budget bounds and a transrelativistic transport classification across $E = m_p c^2$, explicitly separating what is forced by energy conservation from what depends on unfixed transport weights.
- **Gap 2 (Bacchini et al. 2025 `2507.12509`, §III.4 & Fig. 5):** Bacchini et al. showed 2D proton power laws ($p \approx 2\text{--}2.5$) at $\sigma_{i,0} = 5, 10$, while their $\sigma_{i,0} \le 1$ runs ($L = 55\sqrt{\sigma_{i,0}}\,d_i$, i.e., $17.4\,d_i$ at $\sigma_{i,0} = 0.1$) truncated near or below $m_p c^2$. Here we derive the calibrated dual-decade sheet-length requirement $L_{\rm crit}(\sigma_i)$ explaining why all existing runs fall short.
- **Gap 3 (Upheld Challenge `#4549`):** Challenge `#4549` isolated the kinematic census-vs-crossing-flux shift $-1/[(x+1)(x+2)]$, without deriving the census spectrum $f_E(x)$ or conditional steepening/monotonicity criteria.
- **Gap 4 (Accepted Partial Result `#7390`):** Issue `#7390` audited a reduced-mass ($m_i/m_e = 64$, controls up to $256$), small-box ($L_x \le 51.2\,d_i$, $L_y \le 12.8\,d_i$), early-time ($t < t_A$) pilot PIC archive whose dynamic range ($0.750\text{--}0.875$ dec, $E/\sigma_i \le 0.754 \ll m_p c^2$) could not test for a power law or probe $E \sim m_p c^2$. Here we benchmark 9 late-time ($t > t_A$) physical-mass-ratio ($\mu = 1836$) published PIC spectra and show that even in those larger runs, Class II-b (`M3`, no power law below $m_p c^2$) beats Class I (`M1`) in 8 of 9 runs.

## Derivation

Throughout, we normalize proton kinetic energy and dimensionless four-momentum to $m_p c^2$ and $m_p c$:
$$x \equiv \frac{E}{m_p c^2} = \gamma_p - 1, \qquad u \equiv \frac{p}{m_p c} = \sqrt{x(x+2)}, \qquad \beta_p = \frac{v_p}{c} = \frac{u}{x+1}, \qquad \eta \equiv \operatorname{arccosh}(1+x) = \operatorname{arcsinh}(u).$$
In Gaussian units with cold upstream ion magnetization $\sigma_i = B_0^2/(4\pi n_i m_p c^2)$ and ion skin depth $d_i = c/\omega_{pi} = \sqrt{m_p c^2/(4\pi n_i e^2)}$, the relativistic ion Larmor unit is $\rho_{i0} \equiv m_p c^2/(e B_0) = d_i/\sqrt{\sigma_i}$, the characteristic Larmor radius of a proton with momentum $u$ is $r_L(u) = u\,\rho_{i0} = (u/\sqrt{\sigma_i})d_i$, and the cold Alfvén speed is $\beta_A = V_A/c = \sqrt{\sigma_i/(1+\sigma_i)}$ (with $\Gamma_A^2 = 1 + \sigma_i$).

### 1. Theorem 1: Exact Energy-Conservation Bounds & Dual-Regime Sheet-Length Criterion

In cold ($\beta \ll 1$) antiparallel reconnection, the upstream electromagnetic energy per incoming $e$–$p$ pair is $2\,(B_0^2/8\pi)/n_i = \sigma_i m_p c^2$. If a fraction $f_{\rm conv}(\sigma_i) \in (0, 1)$ of magnetic energy converts into downstream particle kinetic energy (`1612.04493` measures $\approx 29\%$ at $\sigma_i = 0.03$, $35\%$ at $\sigma_i = 1$, rising to $\approx 41\%$ as $\sigma_i \to \infty$) and electrons receive a fraction $q_e(\sigma_i)$ (`1612.04493` fits $q_e(\sigma_i) = \frac{1}{4}[1 + \sqrt{(\sigma_i/5)/(2+\sigma_i/5)}] \in (0.25, 0.50)$), then downstream energy conservation requires the simultaneous downstream census $f_E(x)$ ($\int_0^\infty f_E(x)\,dx = 1$) to satisfy
$$\langle x \rangle_{\rm ds} = \int_0^\infty x\,f_E(x)\,dx = \eta_p(\sigma_i)\,\sigma_i, \qquad \eta_p(\sigma_i) \equiv f_{\rm conv}(\sigma_i)\,[1 - q_e(\sigma_i)] < 1.$$

**Proposition 1.1 (Asymptotic UR Index Bound & Energetic Admissibility).** Suppose that as $L/d_i \to \infty$, a non-vanishing fraction $\phi_1 > 0$ of downstream protons populates a power law $f_E(x) = C x^{-p_{\rm UR}}$ over $[x_1, x_{\rm cut}(L)]$ with fixed $x_1 > 0$ and $x_{\rm cut}(L) \to \infty$. Because $\phi_1 \langle x \rangle_{\rm tail} \le \eta_p \sigma_i < \infty$ uniformly in $L$:
- If $p_{\rm UR} < 2$: $\langle x \rangle_{\rm tail} = \frac{p_{\rm UR}-1}{2-p_{\rm UR}} x_1 \frac{(x_{\rm cut}/x_1)^{2-p_{\rm UR}} - 1}{1 - (x_{\rm cut}/x_1)^{-(p_{\rm UR}-1)}} \to \infty$, contradicting $\phi_1 \langle x \rangle_{\rm tail} \le \eta_p \sigma_i$.
- If $p_{\rm UR} = 2$: $\langle x \rangle_{\rm tail} = x_1 \frac{\ln(x_{\rm cut}/x_1)}{1 - x_1/x_{\rm cut}} \to \infty$, again contradicting $\phi_1 \langle x \rangle_{\rm tail} \le \eta_p \sigma_i$.

Hence **any persistent ($L$-independent $\phi_1 > 0$) nonthermal power law extending to $x_{\rm cut}(L) \to \infty$ must satisfy $p_{\rm UR}(\sigma_i) > 2$**. Any reduced-model steady-state solution yielding $p_{\rm UR} \le 2$ is **energetically inadmissible** as a large-$L$ persistent spectrum: in a finite-energy-budget plasma, nonlinear feedback must either steepen the tail to $p_{\rm UR} > 2$ or cap $x_{\rm cut}$ strictly below $\infty$ (independent of $L$, or with $\phi_1(L) \to 0$). Note that Proposition 1.1 constrains **only** the asymptotic ultrarelativistic slope $p_{\rm UR} > 2$ (for constant $\delta_u$, only $\delta_u > 2$); it does **not** by itself force $p_{\rm NR} \ge 2$ or $\delta_u \ge 3$.

**Proposition 1.2 (Shelf Termination Bound & Finite-Span vs. Extended-Tail Nonrelativistic Slope Bound).**
1. *Hard $p_< = 1$ shelf:* Suppose $f_E(x) \propto x^{-1}$ carries number fraction $\phi_<$ across $[\kappa_1 \sigma_i, x_0]$ with ratio $R \equiv x_0/(\kappa_1 \sigma_i) > 1$. Its exact contribution to $\langle x \rangle_{\rm ds}$ is $\phi_< \kappa_1 \sigma_i (R - 1)/\ln R \le \eta_p \sigma_i$. Canceling $\sigma_i > 0$ yields the $\sigma_i$-independent transcendental bound
   $$\frac{R - 1}{\ln R} \le \frac{\eta_p}{\phi_< \kappa_1} \implies x_0 \le R_{\max}\!\left(\frac{\eta_p}{\phi_<\kappa_1}\right)\,\kappa_1\sigma_i \propto \sigma_i.$$
   For representative budgets ($\eta_p = 0.35, \phi_< = 0.50, \kappa_1 = 0.10$), $R_{\max} = 22.93$ and $x_0 \le 2.29\,\sigma_i$ (or $x_0 \le 3.43\,\sigma_i$ for $\eta_p = 0.40, \phi_< = 0.50, \kappa_1 = 0.05$; $7.24\,\sigma_i$ for $\eta_p = 0.50, \phi_< = 0.30, \kappa_1 = 0.10$). Thus a hard $p \approx 1$ shelf cannot extend to $x = O(1)$ when $\sigma_i \ll 1$; its upper break scales linearly with $\sigma_i$ (the Alfvénic injection scale $x_{\rm inj} = \kappa_{\rm inj}\sigma_i \sim 0.5\,\sigma_i$).
2. *Nonrelativistic power-law tail on $[x_{\rm inj}, x_{\rm top}]$:* Suppose a nonrelativistic power-law tail $f_E \propto x^{-p_{\rm NR}}$ carries fraction $\phi_{\rm nt}$ over $[x_{\rm inj}, x_{\rm top}]$ with finite dynamic span $R_{\rm NR} \equiv x_{\rm top}/x_{\rm inj} > 1$ (note that because the nonrelativistic regime ends near $x_{\rm top} \lesssim 1$, $R_{\rm NR} \lesssim 1/x_{\rm inj} \sim 2/\sigma_i$ is strictly finite at any fixed $\sigma_i > 0$). Its exact energy budget condition is
   $$\phi_{\rm nt}\,\kappa_{\rm inj}\,\mathcal{M}(p_{\rm NR}; R_{\rm NR}) \le \eta_p, \qquad \mathcal{M}(p; R) \equiv \begin{cases} \dfrac{p - 1}{p - 2}\,\dfrac{1 - R^{-(p-2)}}{1 - R^{-(p-1)}}, & p \neq 1, 2, \\[8pt] \dfrac{\ln R}{1 - R^{-1}}, & p = 2, \end{cases}$$
   defining the exact finite-span lower bound $p_{\rm NR} \ge p_{\rm NR,\min}(R_{\rm NR})$. Crucially, $p_{\rm NR,\min}(R_{\rm NR}) > 2$ holds **if and only if $R_{\rm NR} > R_{\rm crit}$**, where $R_{\rm crit}$ solves $\ln R_{\rm crit}/(1 - R_{\rm crit}^{-1}) = \eta_p/(\phi_{\rm nt}\kappa_{\rm inj})$. For $\eta_p = 0.40, \phi_{\rm nt} = 0.20, \kappa_{\rm inj} = 0.50$ ($\eta_p/(\phi_{\rm nt}\kappa_{\rm inj}) = 4.00$), we find $R_{\rm crit} = 50.44$: on moderate spans $R_{\rm NR} = 10, 20, 50$ (corresponding to $\sigma_i \sim 0.04\text{--}0.2$ for $x_{\rm top} \sim 1$), the exact lower bound is $p_{\rm NR,\min}(R_{\rm NR}) = 0.943, 1.655, 1.998 \le 2$, so **$p_{\rm NR} \le 2$ IS energetically admissible on finite spans**. **Only for an extended nonrelativistic tail with $x_{\rm top} \gg x_{\rm inj}$** ($R_{\rm NR} > R_{\rm crit}$, requiring $\sigma_i \ll 1$ if $x_{\rm top} \lesssim 1$) does Proposition 1.2 force $p_{\rm NR} > 2$, converging monotonically as $R_{\rm NR} \to \infty$ to
   $$p_{\rm NR,\min}(\infty) = 2 + \frac{1}{\frac{\eta_p}{\phi_{\rm nt}\kappa_{\rm inj}} - 1} > 2$$
   (giving $2.117$ at $R_{\rm NR} = 100$, $2.266$ at $10^3$, and $2.333$ as $R_{\rm NR} \to \infty$; similarly $R_{\rm crit} = 143.32, p_{\rm NR,\min}(\infty) = 2.250$ for $\eta_p = 0.50, \phi_{\rm nt} = 0.20$; $R_{\rm crit} = 13.33, p_{\rm NR,\min}(\infty) = 2.556$ for $\eta_p = 0.35, \phi_{\rm nt} = 0.25$).

**Proposition 1.3 (Dual-Decade Sheet-Length Criterion $L_{\rm crit}(\sigma_i)$).** Resolving both $\ge 1$ decade below $x = 1$ (above $x_{\rm inj} \approx 0.5\,\sigma_i$) and $\ge 1$ decade above $x = 1$ ($x_{\rm cut} \ge 10$, i.e., $u_{\rm cut} = \sqrt{10 \times 12} = 10.9545$) requires simultaneously:
1. $x_{\rm inj} \le 0.1 \implies \sigma_i \le 0.20$;
2. Since plasmoid confinement sets the spectral cutoff at $r_L(u_{\rm cut}) = f_c L_x \implies u_{\rm cut} = f_c \sqrt{\sigma_i}(L_x/d_i)$,
   $$\frac{L_x}{d_i} \ge L_{\rm crit}(\sigma_i) = \frac{\sqrt{120}}{f_c\sqrt{\sigma_i}} = \frac{10.9545}{f_c\sqrt{\sigma_i}}.$$
Using the PIC-calibrated `M1` confinement fractions from Section 5 ($f_c \approx 0.045$ for a $\nu = 2$ cutoff; $f_{c,1} \approx 0.010$ for a $\nu = 1$ onset break), at $\sigma_i = 0.10$ this demands $L_{\rm crit} = 770\,d_i$ ($\nu = 2$) to $3464\,d_i$ ($\nu = 1$), and at $\sigma_i = 0.03$ it demands $1405\text{--}6325\,d_i$.

### 2. Theorem 2: Exact Census Slope Identity, Conditional Steepening & Monotonicity, `#4549` Reconciliation, and Breakdown of Charge-Conjugation Symmetry

Given a simultaneous downstream momentum census $f_u(u) \equiv dN_p/du$, the Jacobian $du/dx = (x+1)/u = \beta_p^{-1}$ yields $f_E(x) = f_u(u(x))/\beta_p$. Differentiating $-\ln f_E(x)$ with respect to $\ln x$, using $d\ln u/d\ln x = (x+1)/(x+2)$ and $d\ln\beta_p/d\ln x = 1/[(x+1)(x+2)]$, gives the **exact simultaneous-census slope identity**:
$$p(x) \equiv -\frac{d\ln f_E}{d\ln x} = \delta_u(u(x))\frac{x+1}{x+2} + \frac{1}{(x+1)(x+2)}, \qquad \delta_u(u) \equiv -\frac{d\ln f_u}{d\ln u}.$$

**Reconciliation with Challenge `#4549`:** An isotropic planar crossing flux $j(E) = \frac{1}{4}\beta_p c\,f_E(E)$ has slope $p_{\rm flux}(x) = p(x) - \frac{d\ln\beta_p}{d\ln x} = \delta_u(u(x))\frac{x+1}{x+2}$, canceling the Jacobian term $1/[(x+1)(x+2)]$ identically and making the crossing-flux asymptotic jump larger by exactly $+1/2$ ($\Delta p_{\rm flux} = \delta_u/2$ vs $\Delta p_{\rm census} = (\delta_u - 1)/2$).

**Conditional Steepening, Monotonicity Criterion, and Broad Shifted Midpoint (Constant $\delta_u$):** For a pure momentum-space power law $f_u(u) \propto u^{-\delta_u}$:
$$f_E(x) \propto (x+1)\,[x(x+2)]^{-(\delta_u+1)/2}, \qquad p_{\rm NR} = \lim_{x\to 0^+} p(x) = \frac{\delta_u + 1}{2}, \qquad p_{\rm UR} = \lim_{x\to\infty} p(x) = \delta_u,$$
giving total asymptotic census slope change
$$\Delta p \equiv p_{\rm UR} - p_{\rm NR} = \frac{\delta_u - 1}{2} = p_{\rm NR} - 1 = \frac{p_{\rm UR} - 1}{2}.$$
Differentiating $p(x)$ gives
$$\frac{dp}{dx} = \frac{\delta_u (x+1)^2 - (2x + 3)}{(x+1)^2(x+2)^2} = \frac{\delta_u x^2 + 2(\delta_u - 1)x + (\delta_u - 3)}{(x+1)^2(x+2)^2}.$$
Therefore, the exact logical dependencies on Theorem 1 are:
1. **Under Proposition 1.1 alone ($\delta_u = p_{\rm UR} > 2$):** One obtains **only** $p_{\rm NR} > 3/2$ and **$\Delta p > 1/2$**, NOT $\Delta p \ge 1$ and NOT monotonicity! For $2 < \delta_u < 3$, $dp/dx|_{x=0^+} = (\delta_u - 3)/4 < 0$, so $p(x)$ is **non-monotonic**: it first dips below $p_{\rm NR}$ to a minimum at
   $$x_{\min}(\delta_u) = \frac{\sqrt{1 + \delta_u} - (\delta_u - 1)}{\delta_u} > 0$$
   (e.g., $\delta_u = 2.10 \Rightarrow \Delta p = +0.55$, dip $-0.0286$ at $x_{\min} = 0.315$; $\delta_u = 2.50 \Rightarrow \Delta p = +0.75$, dip $-0.0083$ at $x_{\min} = 0.148$; $\delta_u = 2.80 \Rightarrow \Delta p = +0.90$, dip $-0.0013$ at $x_{\min} = 0.053$) before rising monotonically to $\delta_u$.
2. **Strict monotonicity and $\Delta p \ge 1$:** $dp/dx > 0\;\forall x > 0$ AND $\Delta p \ge 1$ hold **if and only if $\delta_u \ge 3$ ($p_{\rm NR} \ge 2$)**—which requires the stronger extended-nonrelativistic-tail assumption ($x_{\rm top} \gg x_{\rm inj}$, $R_{\rm NR} > R_{\rm crit}$) of Proposition 1.2 in addition to a constant $\delta_u$.
3. **Broad shifted transition:** Defining $\Phi(x;\delta_u) \equiv [p(x) - p_{\rm NR}]/\Delta p$ gives $\Phi(1;\delta_u) = (\delta_u - 2)/[3(\delta_u - 1)]$ and exact 50%-midpoint
   $$x_{50}(\delta_u) = \frac{(\delta_u + 3) + \sqrt{(\delta_u + 3)^2 + 8(\delta_u - 1)^2}}{2(\delta_u - 1)}.$$
   For $\delta_u \in [3, 6]$, $\Phi(1) \in [0.167, 0.267]$, $x_{50} \in [2.576, 3.562]$, and $x_{90} \in [21.82, 27.65]$ (for $\delta_u = 2.1\text{--}2.8$, $x_{50}$ is even higher: $3.755\text{--}5.034$).

**Exact Domain and Breakdown of Lorentz Charge-Conjugation Symmetry (Withdrawal of Universal $p_{p,\rm UR} = p_{e,\rm UR}$):** Consider the 3D relativistic Lorentz equations in general 2D antiparallel reconnection fields $\mathbf{E}(x,y) = (E_x, E_y, E_z)$ and $\mathbf{B}(x,y) = (B_x, B_y, B_z)$:
$$\frac{dp_x}{dt} = q(E_x + v_y B_z - v_z B_y), \qquad \frac{dp_y}{dt} = q(E_y + v_z B_x - v_x B_z), \qquad \frac{dp_z}{dt} = q(E_z + v_x B_y - v_y B_x),$$
with $\mathbf{v} = c\mathbf{p}/\sqrt{m^2 c^2 + p^2}$. Under the charge-conjugation / $z$-reflection map $(q, z, p_z) \mapsto (-q, -z, -p_z)$ at fixed $(x, y, p_x, p_y)$ and fixed fields:
- $v_x \mapsto +v_x$, $v_y \mapsto +v_y$, $v_z \mapsto -v_z$, so the terms $(-q v_z B_y, +q v_z B_x)$ and $q(E_z + v_x B_y - v_y B_x)$ transform covariantly.
- **By contrast, the in-plane electric forces $q E_x$ and $q E_y$ (as well as the Hall magnetic terms $q v_y B_z$ and $-q v_x B_z$) CHANGE SIGN!**

Therefore, $(q, z, p_z) \mapsto (-q, -z, -p_z)$ is an exact symmetry of the Lorentz equations **if and only if $E_x = E_y = B_z = 0$** (purely in-plane $\mathbf{B}$ and purely out-of-plane $\mathbf{E}$). In actual 2D antiparallel electron–proton reconnection, **in-plane electric fields $E_x, E_y$ are generically nonzero even on macroscopic scales** (arising from Hall physics, electron–proton pressure/inertia charge separation along separatrices and plasmoids, and $-\mathbf{v}\times\mathbf{B}/c$ motional fields). As directly demonstrated by our 3D relativistic Boris test in Section 2.2 of `verify.py` at $E_0 = 20\,m_p c^2$:
- In the idealized special case $E_x = E_y = B_z = 0$: equal-mass opposite-charge trajectories agree to machine precision (`max|diff| = 0.000e+00`, $E_+ = E_- = 20.81267$, $\Delta E = +0.81267$), and a physical-mass electron ($m_p/1836$) matches to `|E_p - E_e|/E_p = 5.868e-07`.
- Adding a constant in-plane field **$E_x = 0.05$** (the same amplitude as $E_z = 0.05$) immediately destroys invariance at **$O(1)$**: equal-mass opposite-charge trajectories diverge by `max|diff| = 2.071` with $E_+ = 21.28809$ ($\Delta E_+ = +1.28809$) vs. $E_- = 20.37499$ ($\Delta E_- = +0.37499$), a **`70.9%` mismatch in energy gain** (`|dE_+ - dE_-|/max = 0.709`), and the physical-mass electron reaches $E_e = 20.38243$ (`|E_p - E_e|/E_p = 4.254e-02`, **`70.3%` mismatch in energy gain**).
- Similarly, adding **$E_y = 0.05$** ($E_x = 0$) produces `max|diff| = 1.729`, $E_+ = 20.25180$ ($\Delta E_+ = +0.25180$) vs. $E_- = 21.40354$ ($\Delta E_- = +1.40354$, **`82.1%` energy-gain mismatch**), and $E_e = 21.40815$ (`|E_p - E_e|/E_p = 5.710e-02`, **`82.1%` energy-gain mismatch**).

Consequently, single-particle Lorentz-force symmetry **does NOT establish** $p_{p,\rm UR}(\sigma_i) = p_{e,\rm UR}(\sigma_i)$, and we explicitly **withdraw** that claim. Any asymptotic equality of $p_{p,\rm UR}$ and $p_{e,\rm UR}$ as $L/d_i \to \infty$ would require a separate, unproved transport-level demonstration that at $E \gg m_p c^2$ and $r_L(E) \gg d_i$, the net momentum-space transport coefficients are dominated by charge-symmetric inductive fields $(B_x, B_y, E_z)$ while in-plane electrostatic/motional work $q\mathbf{E}_\perp\cdot\mathbf{v}_\perp$ averages out or is negligible relative to $E$.

### 3. Theorem 3: Conditional Transrelativistic Classification Across Four Reduced 2D Reconnection Transport Mechanisms

Consider the steady-state isotropic relativistic momentum-space Fokker–Planck equation in $d = 3$ momentum dimensions for $f_u(u) = 4\pi u^2 F(u)$ above an Alfvénic injection source $S(u)$ localized near $u_{\rm inj} \sim \sqrt{\sigma_i}$:
$$\frac{\partial}{\partial u}\!\left[A(u)f_u - u^2 D(u)\frac{\partial}{\partial u}\!\left(\frac{f_u}{u^2}\right)\right] + \frac{f_u}{\tau_{\rm esc}(u)} = S(u).$$
Evaluating four canonical reduced 2D reconnection mechanisms without restricting to $v \ll c$ or $v = c$—and applying Theorem 1's energetic admissibility test ($p_{\rm UR} > 2$) to each—divides them into **Class I** and **Class II**:

#### Class I-a: Guiding-Center 1st-Order Fermi (Curvature Drift) with Advective Escape
Curvature drift yields $\dot{u} = A_{\rm F1}(u) = \alpha_{\rm F1} u$ across all energies, and constant advective escape $\tau_{\rm adv}^{-1} = \eta_{\rm adv} V_A / L_O$ gives $f_u(u) \propto u^{-\delta_u}$ with $\delta_u = 1 + (\alpha_{\rm F1}\tau_{\rm adv})^{-1}$:
$$f_E^{\rm (I-a)}(x) \propto (x+1)\,[x(x+2)]^{-(\delta_u+1)/2}, \qquad p_{\rm NR} = \frac{\delta_u + 1}{2}, \qquad p_{\rm UR} = \delta_u, \qquad \Delta p = \frac{\delta_u - 1}{2}.$$
*Admissibility & monotonicity:* Admissible as a large-$L$ persistent spectrum iff $\delta_u > 2$ ($\alpha_{\rm F1}\tau_{\rm adv} < 1$, giving $\Delta p > 1/2$); strictly monotonic with $\Delta p \ge 1$ iff $\delta_u \ge 3$ ($\alpha_{\rm F1}\tau_{\rm adv} \le 1/2$).

#### Class I-b: Discrete Relativistic Mirror-Reflection 1st-Order Fermi
For isotropic head-on reflections off outflows at $\beta_{\rm out} = \beta_A = \sqrt{\sigma_i/(1+\sigma_i)}$ ($\Gamma_A = \sqrt{1+\sigma_i}$) with encounter rate $R(\mu; u) = (\beta_p \mu + \beta_A) c/L_O$ ($\mu \in [0, 1]$) and escape rate $\nu_{\rm esc} = \eta_{\rm esc}\beta_A c/L_O$, the ultrarelativistic ($u \gg 1$) multiplicative jump factor $K(\mu) = \sqrt{[\Gamma_A^2((1+\beta_A^2)\mu + 2\beta_A)]^2 + 1 - \mu^2}$ yields the exact Cramér–Lundberg eigenvalue equation
$$\int_0^1 (\mu + \beta_A)\left[K(\mu)^{\delta_{\rm UR}-1} - 1\right]\,d\mu = \eta_{\rm esc}\beta_A.$$
*Energetic admissibility boundary:* Because the left-hand side is strictly increasing in $\delta_{\rm UR} > 1$, Theorem 1's requirement $p_{\rm UR} = \delta_{\rm UR} > 2$ holds **if and only if**
$$\eta_{\rm esc} > \eta_{\rm esc,\min}(\sigma_i) \equiv \frac{1}{\beta_A}\int_0^1 (\mu + \beta_A)\left[K(\mu) - 1\right]\,d\mu,$$
which evaluates to $\eta_{\rm esc,\min} = 1.098$ ($\sigma_i = 0.03$), $1.597$ ($\sigma_i = 0.10$), and $2.716$ ($\sigma_i = 0.30$). At fixed test-particle escape rate $\eta_{\rm esc} = 2.0$ (whose $\sigma_i \to 0$ limit is $\delta_{\rm UR}(0) = 1 + \frac{3}{2}\eta_{\rm esc} = 4.000$), $\sigma_i = 0.03$ ($\delta_{\rm UR} = 2.658$) and $\sigma_i = 0.10$ ($\delta_{\rm UR} = 2.189$) are admissible, whereas **$\sigma_i = 0.30$ yields $\delta_{\rm UR} = 1.809 < 2$ (CTMC `1.751`) and is energetically inadmissible under Theorem 1** as a large-$L$ persistent spectrum (requiring $\eta_{\rm esc} > 2.716$; e.g., at $\eta_{\rm esc} = 4.0$, $\delta_{\rm UR} = 2.278$, CTMC `2.232`, which is admissible).

#### Class I-c: Generalized Semirelativistic Compressing-Plasmoid Betatron Acceleration (Extending `2006.12530`)
Extending Petropoulou & Sironi (2018, `1808.00966`) and Hakobyan et al. (2021, `2006.12530`) to arbitrary semirelativistic electron–proton plasmoids and all particle energies, consider a growing axisymmetric 2D plasmoid of outer radius $r_0(t) = R_0(t/t_0)^\kappa$ ($\kappa > 0$), azimuthal field $B_\phi(r, t) = B_0 (r/r_0(t))^{-\zeta}$, and polytropic pressure $P(r, t) = P_0 (r/r_0(t))^{-\Gamma_s\xi}$ with constant outer-shell plasma beta $\beta_{\rm sh} \equiv 8\pi P_0/B_0^2$:
1. **Radial force balance:** $-\frac{B_\phi^2}{4\pi r} = \frac{\partial}{\partial r}(P + \frac{B_\phi^2}{8\pi})$ gives $\Gamma_s\xi = 2\zeta$ and $\zeta = (1 + \beta_{\rm sh})^{-1}$ (recovering $\zeta = 2/3$ at $\beta_{\rm sh} = 1/2$).
2. **Faraday's law & $\mathbf{E}\times\mathbf{B}$ compression:** $\partial_t B_\phi = c\,\partial_r E_z$ with $E_z(0, t) = 0$ yields $E_z = \beta_{\rm sh}^{-1}(\dot{r}_0/(c r_0)) r B_\phi$, drift $v_E = -c E_z/B_\phi = -\beta_{\rm sh}^{-1}(\dot{r}_0/r_0) r$, Lagrangian compression $r(t)/r_{\rm inj} = [r_0(t)/r_{\rm inj}]^{-1/\beta_{\rm sh}}$, and $\mathcal{B}(t)/B_0 = [r_0(t)/r_{\rm inj}]^{1/\beta_{\rm sh}}$.
3. **Transrelativistic adiabatic invariant:** Because $\mu_{\rm ad} = p_\perp^2/(2 m_p \mathcal{B})$ is exact at all energies, $u_\perp = u_{\perp,0}[r_0(t)/r_{\rm inj}]^{1/(2\beta_{\rm sh})}$. Area accretion $N(r_{\rm inj}) \propto r_{\rm inj}^2 \propto u_\perp^{-4\beta_{\rm sh}}$ yields the **$\kappa$-independent** momentum power law
   $$\delta_u^{\rm comp}(\sigma_i) = 1 + 4\beta_{\rm sh}(\sigma_i), \qquad p_{\rm NR}^{\rm comp} = 1 + 2\beta_{\rm sh}, \qquad p_{\rm UR}^{\rm comp} = 1 + 4\beta_{\rm sh}, \qquad \Delta p_{\rm comp} = 2\beta_{\rm sh}.$$
4. **Two-species Synge/Maxwell–Jüttner EOS $\beta_{\rm sh}(\sigma_i)$:** Writing $\beta_{\rm sh}(\sigma_i) = (\hat{\gamma}_{\rm eff}(\sigma_i) - 1)\chi_{\rm eq}$ where $\chi_{\rm eq} \equiv U_{\rm th}/U_B$ and $\hat{\gamma}_{\rm eff} = 1 + \frac{1}{3}q_e(\sigma_i) + [\hat{\gamma}_i(\sigma_i) - 1][1 - q_e(\sigma_i)]$ (with exact Synge ion $\hat{\gamma}_i = 1 + \theta_p/\langle x_p \rangle$ at $\langle x_p \rangle = \frac{1}{2}(1-q_e)\sigma_i$), the two-species EOS stiffens monotonically from $\hat{\gamma}_{\rm eff}(\infty) = 4/3$ to $\hat{\gamma}_{\rm eff}(0) = 19/12 = 1.5833$. Every tabulated row ($\sigma_i \in [0.01, 100]$) satisfies $p_{\rm UR} > 2$ for both $\chi_{\rm eq} = 1.0$ ($p_{\rm UR} \in [2.359, 3.317]$, $\Delta p \in [0.679, 1.158]$; note $2 < \delta_u < 3$ at $\sigma_i \ge 1.0$, where $x_{\rm inj} \gtrsim 0.5$ is already transrelativistic) and $\chi_{\rm eq} = 1.5$ ($p_{\rm UR} \in [3.038, 4.475]$, $\Delta p \in [1.019, 1.738]$, all $\delta_u > 3$).

#### Class II-a: Transrelativistic Direct $E_{\rm rec}$ Acceleration + $B_1$ Magnetization (Extending `2007.09533`)
With $A_{\rm dir}(u) = \beta_{\rm rec}\omega_{ci}$ and relativistic gyrofrequency magnetization rate $\tau_{\rm magn}^{-1}(u) = \kappa_1\beta_{\rm rec}\omega_{ci}/(\beta_A\sqrt{1+u^2})$,
$$f_u^{\rm (dir)}(u) \propto \exp\!\left(-\frac{\kappa_1}{\beta_A}\operatorname{arcsinh} u\right), \qquad f_E^{\rm (dir)}(x) \propto \frac{1}{\beta_p}\exp\!\left[-\frac{\kappa_1}{\beta_A}\operatorname{arccosh}(1+x)\right],$$
with $p^{\rm (dir)}(x) = \frac{1}{(x+1)(x+2)} + \frac{\kappa_1}{\beta_A}\sqrt{\frac{x}{x+2}}$. For $x \ll 1$, $f_E^{\rm (dir)} \propto x^{-1/2}\exp(-\kappa_1 v_p/V_A)$ has **no nonrelativistic power law**; it approaches a power law $p_{\rm UR} = \kappa_1/\beta_A = \kappa_1\sqrt{1+1/\sigma_i}$ only for $x \gg 1$ (energetically admissible for $L \to \infty$ iff $\kappa_1/\beta_A > 2$).

#### Class II-b: Transrelativistic 2nd-Order Stochastic Fermi + Ballistic Trapping at $\alpha = 2$
With Uzdensky's (2022) $\alpha = 2$ ballistic trapping $\tau_{\rm tr}^{-1}(u) \propto 1/\gamma_p$ and 2nd-order diffusion $D_{uu}(u) = D_0\gamma_p$ ($D_0 \propto \sigma_i$), changing variables to rapidity $\eta = \operatorname{arcsinh} u$ converts the 3D Fokker–Planck operator for $h(\eta) \equiv \sinh\eta\,(f_u/u^2)$ to $h''(\eta) - (1 + \kappa_0^2)h(\eta) = 0$ ($\kappa_0^2 = c_{\rm tr}/(c_D\sigma_i)$, $\nu = \sqrt{1+\kappa_0^2}$), giving the exact closed form
$$f_u^{\rm (F2,\alpha=2)}(u) \propto u\,e^{-\nu\operatorname{arcsinh} u}, \qquad f_E^{\rm (F2,\alpha=2)}(x) \propto (x+1)\exp\!\left[-\nu\operatorname{arccosh}(1+x)\right],$$
with $p^{\rm (F2)}(x) = -\frac{x}{x+1} + \nu\sqrt{\frac{x}{x+2}}$. Again, for $x \ll 1$, $f_E \propto e^{-\nu v_p/c}$ is **velocity-exponential with no power law below $m_p c^2$**, approaching an UR power law $p_{\rm UR} = \nu - 1$ only for $x \gg 1$ (energetically admissible for $L \to \infty$ iff $\nu > 3$, i.e., $c_{\rm tr}/(c_D\sigma_i) > 8$).

### 4. Theorem 4: Coupled Transrelativistic Transport, Hardening vs. Steepening, and $L/d_i \to \infty$ Convergence

**4.1 Master Advective + Ballistic 1st-Order Fermi:** Combining curvature-drift acceleration $A(u) = c_{\rm F1}\Gamma_A^2\beta_A u\,(c/L_O)$ with advective escape ($\eta_{\rm adv}\beta_A c/L_O$), ballistic streaming escape ($\eta_{\rm bal}\beta_p c/L_O$), and finite-box confinement escape $2(u/u_c(L))^2 A(u)/u$ ($u_c(L) = f_c\sqrt{\sigma_i}(L/d_i)$) integrates in exact closed form:
$$f_E(x; L) \propto (x+1)\,[x(x+2)]^{-(\delta_0+1)/2}\exp\!\left[-\lambda_{\rm bal}(\sigma_i)\operatorname{arccosh}(1+x) - \left(\frac{u(x)}{u_c(L)}\right)^2\right],$$
where $\delta_0 \equiv 1 + \eta_{\rm adv}/(c_{\rm F1}\Gamma_A^2)$ and $\lambda_{\rm bal}(\sigma_i) \equiv \eta_{\rm bal}/[c_{\rm F1}\sqrt{\sigma_i(1+\sigma_i)}]$. As $L/d_i \to \infty$, $p(x) = \delta_0\frac{x+1}{x+2} + \frac{1}{(x+1)(x+2)} + \lambda_{\rm bal}(\sigma_i)\sqrt{\frac{x}{x+2}}$ transitions from $p_{\rm NR} = (\delta_0+1)/2$ to $p_{\rm UR}(\sigma_i) = \delta_0 + \lambda_{\rm bal}(\sigma_i)$ (admissible for $L \to \infty$ iff $\delta_0 + \lambda_{\rm bal} > 2$), with $\Delta p(\sigma_i) = (\delta_0 - 1)/2 + \lambda_{\rm bal}(\sigma_i)$. Phenomenologically, $\delta_0 + \lambda_{\rm bal}(\sigma_i) \sim p_0 + C/\sqrt{\sigma_i}$ resembles the empirical electron slope scaling $p_e \approx 1.9 + 0.7/\sqrt{\sigma_i}$ (`1612.04493`, `1803.05556`), though by Theorem 2 this resemblance is **not** forced by Lorentz symmetry. (In Section 6 Case B, $\delta_0 = 2.0, \lambda_{\rm bal} = 2.11$ yields $p_{\rm UR} = 4.11 > 2$; its $x \to 0^+$ limit $p_{\rm NR} = 1.50$ is admissible because $x_{\rm inj} = 0.05$ is finite and $\lambda_{\rm bal}\sqrt{x/(x+2)}$ already raises $p(0.15) = 2.03$.)

**4.2 Coupled 1st-Order + 2nd-Order Fermi (Macroscopic Advective Escape) — Hardening Across $\sigma_i = 0.1\text{--}3$ and Admissibility Boundary:** Taking $A(u) = a u$ ($a = c_{\rm F1}\Gamma_A^2\beta_A$), $D(u) = d_0 u\sqrt{1+u^2}$ ($d_0 = c_{\rm F2}\Gamma_A^2\beta_A^2$), and $\tau_{\rm esc}^{-1} = \varepsilon = \eta_{\rm adv}\beta_A$:
- For $u_* \ll u \ll 1$ ($u_* \sim 3 d_0/a = 3(c_{\rm F2}/c_{\rm F1})\beta_A$), advection dominates and $p_{\rm NR} = 1 + \varepsilon/(2a)$.
- For $u \gg 1$, substituting $f_u \propto u^{-p_{\rm UR}}$ yields the exact Euler root
  $$(p_{\rm UR} - 1)\,[a + d_0(p_{\rm UR} + 2)] = \varepsilon \implies p_{\rm UR} = \frac{-(a+d_0) + \sqrt{(a+3d_0)^2 + 4 d_0\varepsilon}}{2 d_0}.$$
- **Exact steepening-vs-hardening criterion:** $p_{\rm UR} > p_{\rm NR}$ holds iff
  $$\frac{d_0}{a} < \frac{1}{p_{\rm NR} + 2}, \qquad \text{i.e.,} \qquad \frac{c_{\rm F2}}{c_{\rm F1}}\sqrt{\frac{\sigma_i}{1+\sigma_i}} < \frac{1}{p_{\rm NR} + 2}.$$
- **Exact Theorem 1 admissibility criterion ($p_{\rm UR} > 2$):** Since the LHS of the Euler equation strictly increases with $p_{\rm UR} > 1$, $p_{\rm UR} > 2$ holds **if and only if**
  $$\varepsilon > a + 4 d_0 \iff \eta_{\rm adv} > (1 + \sigma_i)\left(c_{\rm F1} + 4 c_{\rm F2}\sqrt{\frac{\sigma_i}{1+\sigma_i}}\right).$$
- **Explicit behavior of the equal-coefficient benchmark ($c_{\rm F1} = c_{\rm F2} = 0.25, \eta_{\rm adv} = 1.0$):** Here the steepening-to-hardening crossover occurs already at **$\sigma_{i,\rm cross} = 0.04314$**, and the Theorem 1 admissibility limit occurs at **$\sigma_{i,\rm adm} = 1/3$ exactly** (since $(4/3)(0.25 + 4\times 0.25 \times 0.5) = 1.00$). Consequently:
  - Only at $\sigma_i = 0.01, 0.03$ does the spectrum steepen ($\Delta p = +0.571, +0.138$; admissible).
  - Across **$\sigma_i = 0.10, 0.30, 1.00, 3.00$, the model HARDENS rather than steepens** ($\Delta p = -0.282, -0.493, -0.432, -0.239$), because $1/(p_{\rm NR}+2) \approx 0.21\text{--}0.29$ is already exceeded by $\beta_A = 0.3015\text{--}0.8660$.
  - At **$\sigma_i = 1.00$ ($p_{\rm UR} = 1.568$, PDE `1.562`) and $\sigma_i = 3.00$ ($p_{\rm UR} = 1.261$, PDE `1.256`), the solutions have $p_{\rm UR} < 2$ and are energetically inadmissible under Theorem 1** as large-$L$ persistent spectra.
  Thus even within standard Fokker–Planck models, whether a proton tail steepens or hardens across $m_p c^2$ in the semirelativistic regime depends sensitively on the unfixed transport ratio $c_{\rm F2}/c_{\rm F1}$ (requiring $c_{\rm F2} \ll c_{\rm F1}$ for steepening throughout $\sigma_i \sim 0.1\text{--}1$).

### 5. Vector-PDF Extraction & 9-Run Benchmark Protocol on Published 2D $\mu = 1836, B_g = 0$ PIC Spectra

We extracted exact floating-point vector polyline coordinates directly from the arXiv PDF figures of:
- **Werner et al. (2018, `1612.04493`), Fig. 21c–21i:** 7 runs at $\sigma_i \in \{0.03, 0.1, 0.3, 1.0, 3.0, 10, 30\}$, $L_x = 120\,\rho_c = 120\sqrt{\sigma_i}\,d_i$, $\beta_{\rm up} = 0.02$. Axis transforms were calibrated against all 7 printed electron reference slopes (`5.2, 4.0, 3.3, 2.8, 2.4, 2.0, 2.0`), matching to `0.000`.
- **Ball, Sironi & Özel (2018, `1803.05556`), Fig. 3 (bottom, Run B1):** $\sigma_i = 0.3$, $\beta = 3\times 10^{-4}$, $L_x = 134\,d_i$, $t = 1.89\,t_A$.
- **Petropoulou et al. (2019, `1906.03297`), Fig. 9 (Run A8):** pure $e$–$p$ ($\kappa = 1$), $\sigma = 1$, $\Theta_e = 1$ ($\beta_e \approx 1.1\times 10^{-3}$), $L/\rho_{L,i} = 245.2$, $ct/L = 5.5$.

On the nonthermal tail $x \ge 1.8\,x_{\rm pk}$ and $x f_E(x) / [x_{\rm pk} f_E(x_{\rm pk})] \ge 3\times 10^{-5}$ of each run, we compare four **equal-complexity 3-parameter** transport models with the confinement cutoff $\exp[-(u/u_c)^2]$:
- `M0`: Unbroken kinetic-energy power law, $A x^{-p} e^{-(u/u_c)^2}$;
- `M1`: Class I dual momentum power law, $A(x+1)[x(x+2)]^{-(\delta+1)/2} e^{-(u/u_c)^2}$;
- `M2`: Class II-a direct-acceleration rapidity law (no NR PL), $A\beta_p^{-1}e^{-\kappa\eta - (u/u_c)^2}$;
- `M3`: Class II-b 2nd-order Fermi rapidity law (no NR PL), $A(x+1)e^{-\nu\eta - (u/u_c)^2}$;
plus a 2-parameter relativistic Maxwell–Jüttner thermal baseline `MJ` and a $\nu = 1$ exponential-cutoff variant of `M1` to cross-check $f_{c,1}$. As verified in Section 7 below, **`M3` (no power law below $m_p c^2$) achieves the lowest RMSE in 8 of 9 runs** (every run except `B18_s0.3`, where `M1` wins).

## Verification

All analytical identities, inequalities, Lorentz symmetry-breaking counterexamples, closed-form PDE solutions, F1+F2 hardening/admissibility boundaries, two-species Synge thermodynamics, symplectic 3D Boris orbits, discrete relativistic Gillespie CTMC simulations (with admissibility flags), finite-$L/d_i$ convergence tables, and 9-run published PIC benchmarks (including the `8/9` `M3` lowest-RMSE assertion) are reproduced and asserted by the standalone script `/workspace/submission/PC-004205/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network or external file dependencies).

Summary of the 7 automated verification modules in `verify.py`:
1. **Section 1 (Theorem 1):** Verifies the $p_< = 1$ shelf bound $x_{0,\max}/\sigma_i$ by quadrature to `< 1e-10`; verifies the exact Proposition 1.2 finite-span bound $p_{\rm NR,\min}(R_{\rm NR})$ (`0.943, 1.655, 1.998 <= 2` at $R_{\rm NR} = 10, 20, 50$ vs. `2.117, 2.266, 2.333 > 2` at $R_{\rm NR} = 100, 1000, \infty$, $R_{\rm crit} = 50.44$); and verifies $L_{\rm crit}(\sigma_i)$ against all published PIC box sizes.
2. **Section 2 (Theorem 2):** Verifies the exact census slope identity and `#4549` crossing-flux shift across 4000 log-spaced grid points ($x \in [10^{-3}, 10^3]$) to `< 1e-5` (numerical) / `< 1e-14` (analytic); explicitly verifies non-monotonicity and $\Delta p \in (0.5, 1.0)$ for $2 < \delta_u < 3$ ($\delta_u = 2.1, 2.5, 2.8$) vs. strict monotonicity and $\Delta p \ge 1$ for $\delta_u \ge 3$; and runs the 3D Boris symmetry test at $E_0 = 20\,m_p c^2$ verifying exact invariance ONLY at $E_x = E_y = 0$ (`0.000e+00`) and $O(1)$ symmetry breaking at $E_x = 0.05$ (`max|diff| = 2.071`, `70.9%` energy-gain mismatch) and $E_y = 0.05$ (`max|diff| = 1.729`, `82.1%` energy-gain mismatch).
3. **Section 3 (Theorem 3 & 4.2):** Solves the steady-state 3D relativistic Fokker–Planck PDE via a 2nd-order conservative finite-volume scheme reproducing Class I (`1.260e-04`), Class II-a (`5.353e-05`), Class II-b (`2.469e-05`), and Master F1+ballistic (`8.248e-05`); verifies the coupled F1+F2 Euler UR root across $\sigma_i \in [0.01, 3.0]$ (`err <= 0.0145`), exact crossover $\sigma_{i,\rm cross} = 0.04314$, exact admissibility limit $\sigma_{i,\rm adm} = 1/3$, hardening across $\sigma_i = 0.10\text{--}3.00$, and energetic inadmissibility ($p_{\rm UR} < 2$) at $\sigma_i = 1.00, 3.00$.
4. **Section 4 (Class I-c Synge EOS & Symplectic Boris):** Confirms monotonic Synge EOS stiffening $\hat{\gamma}_{\rm eff}: 4/3 \to 19/12$ and pushes ensembles of relativistic protons across $x = 1$ via fixed-step symplectic 3D Boris integration, verifying $\kappa$-independence and $p_E(x)$ matching $\delta_u = 1 + 4\beta_{\rm sh}$ to `0.0019–0.0146`.
5. **Section 5 (Class I-b Gillespie CTMC & Admissibility):** Computes exact admissibility threshold $\eta_{\rm esc,\min}(\sigma_i) = 1.098, 1.597, 2.716$; simulates $N = 180{,}000$ protons at $\eta_{\rm esc} = 2.0$ ($\sigma_i = 0.03, 0.10, 0.30$) and admissible control $\eta_{\rm esc} = 4.0$ ($\sigma_i = 0.30$), matching the exact jump eigenvalue to `0.028–0.069` and explicitly flagging $\sigma_i = 0.30, \eta_{\rm esc} = 2.0$ ($p_{\rm UR} = 1.809 < 2$) as energetically inadmissible.
6. **Section 6 (Theorem 4 Sheet-Length Convergence):** Solves the finite-$L/d_i$ conservative Fokker–Planck PDE at $\sigma_i = 0.10$ for $L/d_i \in \{38, 134, 300, 1000, 3000, 10000, \infty\}$, demonstrating cutoff masking at $L/d_i \le 300$ and convergence at $L/d_i \sim 3000\text{--}10000$.
7. **Section 7 (9-Run Published 2D $\mu = 1836$ PIC Benchmark):** Verifies calibration to `< 0.005` on all 7 `Werner+2018` reference slopes, fits all 5 models across all 9 embedded vector-extracted spectra, and explicitly asserts that Class II-b (`M3`, no power law below $m_p c^2$) achieves the lowest RMSE in **8 of 9 runs** (all except `B18_s0.3`), while all 9 runs beat thermal `MJ` by $3.7\times\text{--}35.1\times$.

### Verbatim Output of `cd /tmp && PYTHONDONTWRITEBYTECODE=1 python3 /workspace/submission/PC-004205/verify.py`

```text
====================================================================================
SECTION 1: EXACT ENERGY-CONSERVATION & DUAL-REGIME SHEET-LENGTH BOUNDS (THM 1)
====================================================================================
1.1 Hard p_< = 1 shelf break bound x_0 <= R_max * kap1 * sigma_i:
  eta_p=0.35, phi_<=0.50, kap1=0.10 -> RHS= 7.00, R_max= 22.93, x0_max/sigma_i= 2.29 (sigma_i-independent)
  eta_p=0.40, phi_<=0.50, kap1=0.05 -> RHS=16.00, R_max= 68.67, x0_max/sigma_i= 3.43 (sigma_i-independent)
  eta_p=0.50, phi_<=0.30, kap1=0.10 -> RHS=16.67, R_max= 72.36, x0_max/sigma_i= 7.24 (sigma_i-independent)

1.2 Prop. 1.2 nonrelativistic tail bound (p_NR > 2 requires extended tail x_top >> x_inj):
  Asymptotic (R_NR = x_top/x_inj -> inf) limit p_NR,min(inf) = 2 + 1/(eta_p/(phi_nt*kap_inj) - 1):
    eta_p=0.40, phi_nt=0.20, kap_inj=0.50 -> ratio=4.00, R_crit(p_NR=2)= 50.44, p_NR,min(inf)=2.333
    eta_p=0.50, phi_nt=0.20, kap_inj=0.50 -> ratio=5.00, R_crit(p_NR=2)=143.32, p_NR,min(inf)=2.250
    eta_p=0.35, phi_nt=0.25, kap_inj=0.50 -> ratio=2.80, R_crit(p_NR=2)= 13.33, p_NR,min(inf)=2.556
  Finite-span p_NR,min(R_NR) at eta_p=0.40, phi_nt=0.20, kap_inj=0.50 (ratio=4.00, R_crit=50.44):
    R_NR =   10.0 -> p_NR,min(R_NR) = 0.943 (p_NR <= 2 admissible)
    R_NR =   20.0 -> p_NR,min(R_NR) = 1.655 (p_NR <= 2 admissible)
    R_NR =   50.0 -> p_NR,min(R_NR) = 1.998 (p_NR <= 2 admissible)
    R_NR =  100.0 -> p_NR,min(R_NR) = 2.117 (forces p_NR > 2)
    R_NR = 1000.0 -> p_NR,min(R_NR) = 2.266 (forces p_NR > 2)

1.3 Dual-decade criterion (x_inj=0.5*sigma_i <= 0.1 => sigma_i <= 0.20; u_cut >= 10.954):
  sigma_i=0.03: NR span=+1.82 dec | L_crit(f_c=0.045)=  1405 d_i | L_crit(f_c1=0.010)=   6325 d_i
  sigma_i=0.10: NR span=+1.30 dec | L_crit(f_c=0.045)=   770 d_i | L_crit(f_c1=0.010)=   3464 d_i
  sigma_i=0.20: NR span=+1.00 dec | L_crit(f_c=0.045)=   544 d_i | L_crit(f_c1=0.010)=   2449 d_i
  sigma_i=0.30: NR span=+0.82 dec | L_crit(f_c=0.045)=   444 d_i | L_crit(f_c1=0.010)=   2000 d_i
  sigma_i=1.00: NR span=+0.30 dec | L_crit(f_c=0.045)=   243 d_i | L_crit(f_c1=0.010)=   1095 d_i
  [PASS] All Section 1 energy-conservation and L_crit assertions passed.

====================================================================================
SECTION 2: EXACT CENSUS SLOPE IDENTITY, MONOTONICITY, #4549 & SYMMETRY BREAKING (THM 2)
====================================================================================
2.1 Exact census slope p(x) = del_u*(x+1)/(x+2) + 1/[(x+1)(x+2)] (constant del_u):
    Prop. 1.1 alone gives only del_u > 2 (dp > 1/2); monotonicity & dp >= 1 require del_u >= 3.
  del_u  p_NR  p_UR     dp | p(0.3) p(1.0) Phi(1)   x_50   x_90 |          Monotonic / dip |  max_err
   2.10  1.55  2.10  +0.55 |  1.521  1.567  0.030  5.034  35.69 | NO (x_min=0.315, -0.0286) | 2.29e-07
   2.50  1.75  2.50  +0.75 |  1.747  1.833  0.111  4.149  30.92 | NO (x_min=0.148, -0.0083) | 2.58e-07
   2.80  1.90  2.80  +0.90 |  1.917  2.033  0.148  3.755  28.74 | NO (x_min=0.053, -0.0013) | 2.81e-07
   3.00  2.00  3.00  +1.00 |  2.030  2.167  0.167  3.562  27.65 |    YES (strictly rising) | 2.97e-07
   3.50  2.25  3.50  +1.25 |  2.313  2.500  0.200  3.221  25.70 |    YES (strictly rising) | 3.38e-07
   4.00  2.50  4.00  +1.50 |  2.595  2.833  0.222  3.000  24.40 |    YES (strictly rising) | 3.80e-07
   4.50  2.75  4.50  +1.75 |  2.878  3.167  0.238  2.846  23.48 |    YES (strictly rising) | 4.24e-07
   5.00  3.00  5.00  +2.00 |  3.161  3.500  0.250  2.732  22.79 |    YES (strictly rising) | 4.68e-07
   6.00  3.50  6.00  +2.50 |  3.726  4.167  0.267  2.576  21.82 |    YES (strictly rising) | 5.59e-07

2.2 Lorentz symmetry test under (q, z, p_z) -> (-q, -z, -p_z) at E0 = 20 m_p c^2:
    (Holds ONLY when E_x = E_y = B_z = 0; broken at O(1) by nonzero E_x or E_y!)
  Special case Ex=0.00, Ey=0.00 (no in-plane E):
    same-mass max|diff|=0.000e+00 | E_+=20.81267 (dE=+0.81267), E_-=20.81267 (dE=+0.81267), |dE_+-dE_-|/max=0.000
    p vs e (m_p/1836): E_e=20.81268 (dE=+0.81268), |E_p-E_e|/E_p=5.868e-07, |dE_p-dE_e|/max=0.000
  Broken case  Ex=0.05, Ey=0.00 (constant E_x) :
    same-mass max|diff|=2.071e+00 | E_+=21.28809 (dE=+1.28809), E_-=20.37499 (dE=+0.37499), |dE_+-dE_-|/max=0.709
    p vs e (m_p/1836): E_e=20.38243 (dE=+0.38243), |E_p-E_e|/E_p=4.254e-02, |dE_p-dE_e|/max=0.703
  Broken case  Ex=0.00, Ey=0.05 (constant E_y) :
    same-mass max|diff|=1.729e+00 | E_+=20.25180 (dE=+0.25180), E_-=21.40354 (dE=+1.40354), |dE_+-dE_-|/max=0.821
    p vs e (m_p/1836): E_e=21.40815 (dE=+1.40815), |E_p-E_e|/E_p=5.710e-02, |dE_p-dE_e|/max=0.821
  [PASS] All Section 2 kinematic, monotonicity, and symmetry-breaking assertions passed.

====================================================================================
SECTION 3: CONSERVATIVE FV FOKKER-PLANCK PDE, F1+F2 HARDENING & ADMISSIBILITY (THM 3)
====================================================================================
  Class I    (Guiding-center F1, del_u=4.0):            max rel err = 1.260e-04
  Class II-a (Direct E_rec + B_1 magn, sig=0.3):        max rel err = 5.353e-05
  Class II-b (2nd-order Fermi alpha=2, sig=0.3):        max rel err = 2.469e-05
  Master F1  (Advective + Ballistic escape, sig=0.1):   max rel err = 8.248e-05

3.5 Coupled 1st-order + 2nd-order Fermi (F1+F2, c_F1=c_F2=0.25, eta_adv=1.0):
    Steepen->Harden crossover: sigma_i = 0.04314; Thm 1 admissibility (p_UR>2): sigma_i < 0.33333 (= 1/3 exact)
    sig_i   d0/a 1/(pNR+2)   p_NR   p_UR pUR_PDE      dp |  Regime | Thm 1 Status (large-L)
     0.01 0.0995    0.2008  2.980  3.551   3.537  +0.571 | STEEPEN | ADMISSIBLE
     0.03 0.1707    0.2024  2.942  3.080   3.068  +0.138 | STEEPEN | ADMISSIBLE
     0.10 0.3015    0.2075  2.818  2.536   2.526  -0.282 |  HARDEN | ADMISSIBLE
     0.30 0.4804    0.2203  2.538  2.045   2.037  -0.493 |  HARDEN | ADMISSIBLE
     1.00 0.7071    0.2500  2.000  1.568   1.562  -0.432 |  HARDEN | INADMISSIBLE (p_UR < 2)
     3.00 0.8660    0.2857  1.500  1.261   1.256  -0.239 |  HARDEN | INADMISSIBLE (p_UR < 2)
  [PASS] All Section 3 Fokker-Planck PDE, hardening, and admissibility assertions passed.

====================================================================================
SECTION 4: SEMIRELATIVISTIC PLASMOID EOS & SYMPLECTIC BORIS VERIFICATION (CLASS I-c)
====================================================================================
4.1 Exact Synge two-species EOS gamma_hat_eff(sigma_i) & Faraday betatron slopes:
    (All rows have p_UR > 2; at chi_eq=1.0, sig_i>=1 gives 2 < del_u < 3 so non-monotonic at x<<1)
   sig_i    q_e  g_hat_i    g_eff | b_sh(1.0) pNR(1.0) pUR(1.0) dp(1.0) | b_sh(1.5) pNR(1.5) pUR(1.5) dp(1.5)
    0.01  0.258   1.6646   1.5792 |    0.5792    2.158    3.317  +1.158 |    0.8688    2.738    4.475  +1.738
    0.03  0.264   1.6607   1.5744 |    0.5744    2.149    3.297  +1.149 |    0.8616    2.723    4.446  +1.723
    0.10  0.275   1.6481   1.5616 |    0.5616    2.123    3.246  +1.123 |    0.8423    2.685    4.369  +1.685
    0.30  0.293   1.6190   1.5354 |    0.5354    2.071    3.142  +1.071 |    0.8031    2.606    4.213  +1.606
    1.00  0.325   1.5574   1.4845 |    0.4845    1.969    2.938  +0.969 |    0.7268    2.454    3.907  +1.454
    3.00  0.370   1.4834   1.4279 |    0.4279    1.856    2.711  +0.856 |    0.6418    2.284    3.567  +1.284
   10.00  0.427   1.4112   1.3780 |    0.3780    1.756    2.512  +0.756 |    0.5669    2.134    3.268  +1.134
  100.00  0.488   1.3456   1.3396 |    0.3396    1.679    2.359  +0.679 |    0.5094    2.019    3.038  +1.019

4.2 Symplectic Relativistic Boris Pusher Verification (crossing x = 1):
  Pair-like (Gamma=4/3, kappa=1.5): x=[0.118, 2.097], del_th=3.000, max|u/u_pred-1|=2.12e-03, max|del_u err|=0.0200, max|p_E err|=0.0146
    Sample x -> p_E(Boris) vs p_E(Exact): x=0.18:2.013/2.013, x=0.36:2.041/2.041, x=0.69:2.105/2.104, x=1.23:2.212/2.210
  Pair-like (Gamma=4/3, kappa=0.75, kappa-indep check): x=[0.118, 1.463], del_th=3.000, max|u/u_pred-1|=2.69e-04, max|del_u err|=0.0026, max|p_E err|=0.0019
    Sample x -> p_E(Boris) vs p_E(Exact): x=0.17:2.011/2.011, x=0.31:2.031/2.031, x=0.54:2.074/2.074, x=0.91:2.150/2.148
  Semirel e-p (g_eff=19/12, chi=1.5, kappa=1.5): x=[0.108, 1.191], del_th=4.500, max|u/u_pred-1|=4.67e-04, max|del_u err|=0.0028, max|p_E err|=0.0022
    Sample x -> p_E(Boris) vs p_E(Exact): x=0.15:2.813/2.813, x=0.27:2.864/2.863, x=0.46:2.949/2.947, x=0.75:3.072/3.071
  [PASS] All Section 4 Synge EOS and symplectic Boris assertions passed.

====================================================================================
SECTION 5: DISCRETE RELATIVISTIC 1ST-ORDER FERMI CTMC & ADMISSIBILITY (CLASS I-b)
====================================================================================
  Isotropic relativistic head-on reflections (N=180,000; Thm 1 requires p_UR = del_UR > 2 => eta_esc > eta_min):
  sig_i beta_A eta_esc eta_min | MC del_UR ExactJump     err   n_UR | Thm 1 Status (large-L)
   0.03 0.1707    2.00   1.098 |     2.589     2.658  -0.069   1048 | ADMISSIBLE
   0.10 0.3015    2.00   1.597 |     2.162     2.189  -0.028   5047 | ADMISSIBLE
   0.30 0.4804    2.00   2.716 |     1.751     1.809  -0.059  14461 | INADMISSIBLE (p_UR < 2)
   0.30 0.4804    4.00   2.716 |     2.232     2.278  -0.046   4330 | ADMISSIBLE
  [PASS] All Section 5 relativistic Gillespie CTMC and admissibility assertions passed.

====================================================================================
SECTION 6: SHEET-LENGTH (L/d_i -> inf) CONVERGENCE AT sigma_i = 0.1 (THM 4)
====================================================================================
  Case A: Class I pure advective (del_0=4.5, p_NR=2.75, p_UR=4.50 > 2)
      L/d_i  u_c(L)  x_c(L) | p(0.15) p(0.30) p(1.00) p(3.00) p(10.00) p(30.00)
         38    0.54    0.14 |    3.99    5.56   16.91     ---     ---     ---
        134    1.91    1.15 |    2.91    3.09    4.27   10.26     ---     ---
        300    4.27    3.38 |    2.83    2.92    3.39    4.97   16.22     ---
       1000   14.23   13.27 |    2.81    2.88    3.19    3.77    5.22   13.56
       3000   42.69   41.70 |    2.81    2.88    3.17    3.66    4.25    5.38
      10000  142.30  141.31 |    2.81    2.88    3.17    3.65    4.14    4.45
        inf     inf     inf |    2.81    2.88    3.17    3.65    4.13    4.36
  Case B: Master advective+ballistic (del_0=2.0, lam_bal=2.11, p_UR=4.11 > 2; finite x_inj=0.05)
      L/d_i  u_c(L)  x_c(L) | p(0.15) p(0.30) p(1.00) p(3.00) p(10.00) p(30.00)
         38    0.54    0.14 |    3.21    4.91   16.46     ---     ---     ---
        134    1.91    1.15 |    2.13    2.44    3.83    9.90     ---     ---
        300    4.27    3.38 |    2.05    2.27    2.94    4.60   15.86     ---
       1000   14.23   13.27 |    2.03    2.23    2.74    3.40    4.86   13.18
       3000   42.69   41.70 |    2.03    2.23    2.72    3.30    3.89    5.00
      10000  142.30  141.31 |    2.03    2.23    2.72    3.29    3.78    4.07
        inf     inf     inf |    2.03    2.23    2.72    3.29    3.77    3.98
  [PASS] All Section 6 L/d_i convergence assertions passed.

====================================================================================
SECTION 7: QUANTITATIVE BENCHMARK AGAINST 9 PUBLISHED 2D mu=1836 PIC SPECTRA
====================================================================================
  Models (3p with exp(-(u/u_c)^2) confinement cutoff + 2p thermal MJ; plus nu=1 f_c1 check):
    M0=Unbroken PL in E | M1=Class I (PL in u) | M2=Class II-a (Direct eta) | M3=Class II-b (F2 eta, NO NR PL)
  Run          sig L/di        u_rng  n |     M0     M1     M2     M3     MJ Best  MJ/B | del1    uc1  fc(n2) fc1(n1)   nu3
  W18_s0.03   0.03   21 [0.13, 0.63] 10 | 0.3242 0.3244 0.2594 0.2386 0.8902   M3  3.7x | 2.61   0.26  0.0722  0.0158 23.77
  W18_s0.1    0.10   38 [0.33, 1.22] 11 | 0.0590 0.0600 0.0266 0.0171 0.3765   M3 22.0x | 2.20   0.44  0.0370  0.0082  9.08
  W18_s0.3    0.30   66 [0.64, 3.44] 15 | 0.1843 0.1687 0.0937 0.0786 0.7518   M3  9.6x | 4.41   1.66  0.0462  0.0103  7.95
  W18_s1.0    1.00  120 [1.14,11.35] 21 | 0.2143 0.1635 0.1167 0.1051 0.9750   M3  9.3x | 3.77   5.32  0.0443  0.0114  5.29
  W18_s3.0    3.00  208 [1.78,38.57] 29 | 0.3568 0.2889 0.2672 0.2607 1.4885   M3  5.7x | 3.24  17.79  0.0494  0.0142  4.37
  W18_s10    10.00  379 [2.75,138.40] 40 | 0.2861 0.2282 0.2193 0.2157 1.9976   M3  9.3x | 2.45  63.92  0.0533  0.0177  3.48
  W18_s30    30.00  657 [7.07,428.23] 45 | 0.2220 0.1970 0.1958 0.1953 2.0930   M3 10.7x | 2.37 187.63  0.0521  0.0172  3.37
  B18_s0.3    0.30  134 [0.73, 3.61] 18 | 0.0531 0.0376 0.0507 0.0626 0.8147   M1 21.7x | 4.88   2.14  0.0291  0.0081  8.25
  P19_s1.0    1.00  245 [1.38,15.58] 29 | 0.1052 0.0550 0.0320 0.0315 1.1048   M3 35.1x | 3.71   7.80  0.0318  0.0092  5.03
  Summary: Class II-b (M3, NO power law below m_p c^2) achieves lowest RMSE in 8/9 runs (all except B18_s0.3, where M1 wins);
           9/9 runs beat thermal MJ by 3.7x-35.1x; 7/7 runs with sig_i>=0.3 have M1 < M0;
           universal confinement scaling (M1): f_c(nu=2) in [0.0291, 0.0722] (median 0.0462), f_c1(nu=1) in [0.0081, 0.0177] (median 0.0114).
  [PASS] All Section 7 published PIC benchmark assertions passed.

====================================================================================
ALL VERIFICATION CHECKS PASSED (exit 0) in 7.02 s.
====================================================================================
```

## Sources

Every reference below was directly opened and inspected in full (arXiv LaTeX/abstract sources and Physics Commons issue records):

1. G. R. Werner, D. A. Uzdensky, M. C. Begelman, B. Cerutti, and K. Nalewajko (2018), *Non-thermal particle acceleration in collisionless relativistic electron–proton reconnection*, MNRAS 473(4), 4840–4861. arXiv:1612.04493, https://arxiv.org/abs/1612.04493
2. F. Bacchini, G. R. Werner, C. Granier, and J. Vos (2025), *Three-dimensional Dynamics of Strongly Magnetized Ion–Electron Relativistic Reconnection*, ApJL (2025). arXiv:2507.12509, https://arxiv.org/abs/2507.12509
3. F. Guo, O. French, Q. Zhang, X. Li, and J. Seo (2025), *Particle Injection Problem in Magnetic Reconnection and Turbulence*, Space Science Reviews (2025). arXiv:2506.19938, https://arxiv.org/abs/2506.19938
4. D. Ball, L. Sironi, and F. Özel (2018), *Electron and Proton Acceleration in Trans-Relativistic Magnetic Reconnection: Dependence on Plasma Beta and Magnetization*, ApJ 862, 80. arXiv:1803.05556, https://arxiv.org/abs/1803.05556
5. M. Petropoulou and L. Sironi (2018), *The Steady Growth of the High-Energy Spectral Cutoff in Relativistic Magnetic Reconnection*, MNRAS 481, 5687–5701. arXiv:1808.00966, https://arxiv.org/abs/1808.00966
6. M. Petropoulou, L. Sironi, A. Spitkovsky, and D. Giannios (2019), *Relativistic Magnetic Reconnection in Electron-Positron-Proton Plasmas: Implications for Jets of Active Galactic Nuclei*, ApJ 880, 37. arXiv:1906.03297, https://arxiv.org/abs/1906.03297
7. H. Hakobyan, M. Petropoulou, A. Spitkovsky, and L. Sironi (2021), *Secondary Energization in Compressing Plasmoids during Magnetic Reconnection*, ApJ 912, 48. arXiv:2006.12530, https://arxiv.org/abs/2006.12530
8. D. A. Uzdensky (2022), *Relativistic Nonthermal Particle Acceleration in Two-Dimensional Collisionless Magnetic Reconnection*, J. Plasma Phys. 88, 905880114. arXiv:2007.09533, https://arxiv.org/abs/2007.09533
9. X. Li, F. Guo, Y.-H. Liu, and H. Li (2023), *A Model for Nonthermal Particle Acceleration in Relativistic Magnetic Reconnection*, ApJ 954, 37. arXiv:2302.12737, https://arxiv.org/abs/2302.12737
10. J. Seo, F. Guo, X. Li, and H. Li (2024), *Proton Acceleration in Low-$\beta$ Magnetic Reconnection with Energetic Particle Feedback*, ApJ (2024). arXiv:2404.12276, https://arxiv.org/abs/2404.12276
11. L. Comisso (2024), *Concurrent Particle Acceleration and Pitch-Angle Anisotropy Driven by Magnetic Reconnection: Ion-Electron Plasmas*, ApJ 972, 9. arXiv:2405.18227, https://arxiv.org/abs/2405.18227
12. Z. Yin, J. F. Drake, and M. Swisdak (2024), *Simultaneous Proton and Electron Energization during Macroscale Magnetic Reconnection*, ApJ (2024). arXiv:2407.10933, https://arxiv.org/abs/2407.10933
13. Q. Qian and X. Hao (2026), *Physics Commons Issue `#4549`: [Challenge] PC-4205: A downstream census and a crossing spectrum shift the inferred proton slope near rest energy* (upheld). https://github.com/OpenRSI-Foundation/physics-commons/issues/4549
14. X. Huang (2026), *Physics Commons Issue `#7390`: [PC-4205] Partial result: Audited 512-run semirelativistic reconnection PIC archive, fixed 6 `!wave` defects, verified 104 controls & `#4549`* (accepted). https://github.com/OpenRSI-Foundation/physics-commons/issues/7390

## Comparison with known results

| Prior work / Submission | Regime & Scope | Quantitative Result Reported | How This Submission Advances / Scopes It |
|---|---|---|---|
| **Werner et al. (2018)** [`1612.04493`] *(posed)* | 2D PIC ($\mu = 1836, B_g = 0, \beta_{\rm up} = 0.02, L_x = 120\sqrt{\sigma_i}\,d_i$), $\sigma_i \in [0.03, 10^4]$ | $p_e \approx 1.9 + 0.7/\sqrt{\sigma_i}$, $q_e(\sigma_i) \in (0.25, 0.50)$; $f_{\rm conv} \approx 0.29\text{--}0.41$; proton $p \approx 1$ shelf stops near $10^3\,\mathrm{MeV}$ ($\sigma_i = 3$); low-$\sigma_i$ proton spectra left uncharacterized (Secs. 4.2 & 6). | Proves any $p_< = 1$ shelf must terminate at $x_0 \propto \sigma_i$ (e.g., $\le 2.29\text{--}3.43\,\sigma_i$, Alfvénic injection break, not $m_p c^2$). Benchmarks all 7 Fig. 21c–21i proton spectra (calibrated to `0.000`): all 7 beat thermal `MJ` ($3.7\times\text{--}22.0\times$ lower RMSE), **all 7/7 are best fit by Class II-b (`M3`, no power law below $m_p c^2$)** rather than Class I (`M1`), and $L_x = 38\,d_i$ at $\sigma_i = 0.1$ truncates at $u_c = 0.44 \ll 10.95$. |
| **Bacchini et al. (2025)** [`2507.12509`] *(progress)* | 2D & 3D semi-implicit PIC ($\mu = 1836, B_g = 0, \theta_{i,0} = 0.01$), $\sigma_{i,0} \in [0.1, 10]$, $L = 55\sqrt{\sigma_{i,0}}\,d_i$ | 2D Fig. 5 shows proton power laws ($\gamma^{-2}$ to $\gamma^{-2.5}$) at $\sigma_{i,0} = 5, 10$, while $\sigma_{i,0} \le 1$ runs ($17.4\,d_i$ at $\sigma_{i,0} = 0.1$) truncate near/below $m_p c^2$. | Explains quantitatively via Theorem 1 why $L = 55\sqrt{\sigma_i}\,d_i$ truncates at $u_c \approx 0.25$ for $\sigma_i = 0.1$, and establishes the dual-decade target box $L/d_i \ge 770\text{--}3464$ at $\sigma_i = 0.10$ needed to resolve both sides of $x = 1$ and $x_{50} \approx 2.6\text{--}3.6$. |
| **Guo et al. (2025)** [`2506.19938`] *(restated open)* | SSR review of particle injection; Sec. 5 restates proton spectrum in transrelativistic reconnection as open. | Qualitative synthesis of injection vs. Fermi acceleration; no transrelativistic analytical spectrum across $E = m_p c^2$. | Supplies a conditional transrelativistic classification across four reduced transport models (Class I vs. Class II + coupled F1+F2 & F1+ballistic), explicitly showing that steepening, hardening (equal-coefficient F1+F2 for $\sigma_i \in [0.1, 3]$), or no subrelativistic power law (Class II) can all occur—leaving the true large-$L$ proton form open. |
| **Issue `#4549`** *(Challenge upheld)* | Kinematic relation between simultaneous downstream census $n(E)$ and planar crossing flux $j(E) = \frac{1}{4}v(E)n(E)$. | Proved $\Delta p_{\rm flux}(x) = -d\ln\beta_p/d\ln x = -1/[(x+1)(x+2)]$, shifting crossing slope by $-1/2$ at $x \ll 1$ relative to $x \gg 1$. | Embeds `#4549` into Theorem 2's exact census slope identity $p(x) = \delta_u(x+1)/(x+2) + 1/[(x+1)(x+2)]$, showing $\Delta p_{\rm census} = (\delta_u-1)/2$ vs. $\Delta p_{\rm flux} = \delta_u/2$, and delimiting exact monotonicity ($\delta_u \ge 3$) vs. non-monotonic dip ($2 < \delta_u < 3$). |
| **Issue `#7390`** *(Partial result accepted)* | Audit of 512-run small-box pilot PIC archive ($m_i/m_e = 64$, controls up to $256$, $L_x \le 51.2\,d_i$, $t < t_A$). | Fixed 6 `!wave` defects; proved archive lacked dynamic range ($0.750\text{--}0.875$ dec, $E/\sigma_i \le 0.754 \ll m_p c^2$) to test for a power law or probe $E \sim m_p c^2$. | Explains via Theorem 1 why `#7390`'s $t < t_A, L_x \le 51.2\,d_i$ boxes sit far below $L_{\rm crit} \approx 770\text{--}3464\,d_i$; extends empirical analysis to 9 late-time ($t > t_A$) $\mu = 1836$ published PIC runs and finds that even there, **8 of 9 runs** favor Class II-b (`M3`, no power law below $m_p c^2$). |
| **Ball et al. (2018)** [`1803.05556`] & **Petropoulou et al. (2019)** [`1906.03297`] | 2D triggered PIC ($\mu = 1836, B_g = 0$): `B18` Run B1 ($\sigma = 0.3, \beta = 3\times 10^{-4}, L_x = 134\,d_i$) & `P19` Run A8 ($\sigma = 1, \kappa = 1, \Theta_e = 1, L/\rho_{L,i} = 245.2$). | `B18`: $p_e \approx 2.9$, proton tail develops after $t \approx 0.8\,t_A$; `P19`: $p_e = 2.5$, proton tail above $10\,m_p c^2$. | Benchmarks exact vector proton curves: `B18_s0.3` is the **sole run (1/9)** where Class I (`M1`, `RMSE = 0.0376`) beats `M3` (`0.0626`), whereas on `P19_s1.0` Class II-b (`M3`, `0.0315`) beats `M1` (`0.0550`) and `M0` (`0.1052`), consistent with the 7 `W18` runs; both follow the same confinement scaling ($f_c = 0.0291\text{--}0.0318$). |
| **Hakobyan et al. (2021)** [`2006.12530`] & **Petropoulou & Sironi (2018)** [`1808.00966`] | Ultrarelativistic pair ($\mu = 1, \Gamma = 4/3$) compressing plasmoids. | Derived $f(\gamma) \propto \gamma^{-3}$ ($\beta_{\rm sh} = 1/2, \zeta = 2/3$) for $v = c$ pairs only. | Generalizes to transrelativistic $e$–$p$ compressing plasmoids crossing $x = 1$: $\delta_u^{\rm comp} = 1 + 4\beta_{\rm sh}(\sigma_i)$ ($\kappa$-independent), exact Synge stiffening $\hat{\gamma}_{\rm eff}: 4/3 \to 19/12$, verified by symplectic 3D Boris integration (`max |p_E err| = 0.0019–0.0146`), while noting $\chi_{\rm eq}(\sigma_i)$ is not fixed by first principles. |
| **Uzdensky (2022)** [`2007.09533`] & **Li et al. (2023)** [`2302.12737`] | Ultrarelativistic ($v = c$) 2D kinetic models ($B_g = 0$). | `2007.09533`: direct $E_{\rm rec}+B_1$ and $\alpha = 2$ trapping/F2 models; `2302.12737`: $p \approx 2.1 + (\sigma_x+0.2)^{-1}$ and $\rho_b/L = 0.007(1-e^{-0.6\sigma_x})$. | Extends both Uzdensky models across $E = m_p c^2$, proving both become velocity-exponential (no NR power law) below $m_p c^2$ (Class II)—with Class II-b (`M3`) giving the best fit in **8/9** published PIC runs—and notes Li et al.'s $\rho_b/L \approx 0.007$ matches our $\nu = 1$ proton break $f_{c,1} \in [0.0081, 0.0177]$ (median `0.0114`). |
| **Comisso (2024)** [`2405.18227`], **Seo et al. (2024)** [`2404.12276`], & **Yin et al. (2024)** [`2407.10933`] | `2405.18227`: 2D PIC ($\mu = 100$); `2404.12276` & `2407.10933`: macroscale nonrelativistic ($E \ll m_p c^2$) MHD-SDE / `kglobal`. | `2405.18227`: ion break $\varepsilon_0 \simeq 0.5\sigma_{0,i}m_i c^2$ for $B_g/B_0 \ll 1$; `2404.12276`/`2407.10933`: nonrelativistic proton tails ($p \approx 2.8\text{--}4.3$) rolling into thermal cores. | Corroborates the Theorem 1 injection scale $x_{\rm inj} \sim 0.5\,\sigma_i$ and shows via Proposition 1.2 that extended multi-decade nonrelativistic tails require $p_{\rm NR} > 2$, while noting that finite-box semirelativistic 2D PIC data have not yet established whether such Class I tails persist into the transrelativistic regime or whether Class II velocity-exponential curvature dominates below $m_p c^2$. |
