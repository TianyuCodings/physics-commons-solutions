# PC-000997: Potential-Theoretic Gamma-Ray Transport Bounds, Hydrodynamic Burning Regimes, and Multi-Channel Diagnostics in Type Ia Supernovae

## Result

We separate our results into **Tier I (variational potential-theoretic theorems and conservation-law bounds under explicitly stated geometric and energetic hypotheses)** and **Tier II (model-dependent 1D spherical Lagrangian hydrodynamic findings, benchmarked against published multi-isotope 1D/3D explosion grids)**, connecting carbon–oxygen white dwarf (CO WD) ignition and burning propagation to homologous ejecta observables $(M_{^{56}\text{Ni}},\, t_0,\, v_{\rm rms},\, M_{^{58}\text{Ni}}/M_{\rm NSE},\, M_{\rm IME}/M_{\rm IGE})$:

### Tier I — Variational Analytical Theorems and Conservation-Law Bounds

1. **Theorem 1 (3D Potential-Theoretic Riesz-$2$ Variational Lower Bounds on the $\gamma$-Ray Escape Time $t_0$):**
   In homologous expansion ($\mathbf{r}=\mathbf{v}t$), the optically-thin $\gamma$-ray escape time obeys
   $$t_0^2 = \frac{\kappa_\gamma}{4\pi M_{^{56}\text{Ni}}}\iint_{\mathbb{R}^3\times\mathbb{R}^3}\frac{\rho_{^{56}\text{Ni},0}(\mathbf{v})\,\rho_0(\mathbf{v}')}{|\mathbf{v}-\mathbf{v}'|^2}\,d^3\mathbf{v}\,d^3\mathbf{v}' = \frac{\kappa_\gamma M_{\rm ej}^2}{2E_{\rm kin}}\,\mathcal{I}[\tilde{\rho},\tilde{\rho}_{\rm Ni}],$$
   where $\int\tilde{\rho}\,d^3\mathbf{u}=1$ and $\int u^2\tilde{\rho}\,d^3\mathbf{u}=1$. We prove three sharp lower bounds—and emphasize that **Theorem 1 yields only lower bounds on $t_0$; for fixed $(M_{\rm ej},E_{\rm kin})$ and $f_{\rm Ni}<1$, $\mathcal{I}$ is unbounded above**:
   - **(1A — Arbitrary 3D Ejecta, Uniform Mixing or Monotone Central $^{56}\text{Ni}$):** For every non-negative 3D density $\rho_0(\mathbf{v})$ (no spherical symmetry assumed) with uniformly mixed $^{56}\text{Ni}$, or any spherically symmetric non-increasing $\rho_0(v)$ with radially non-increasing $X_{^{56}\text{Ni}}(v)$,
     $$\mathcal{I}[\tilde{\rho},\tilde{\rho}_{\rm Ni}] \;\ge\; \frac{1}{3\pi} \approx 0.106103 \quad\Longrightarrow\quad t_0 \;\ge\; \sqrt{\frac{\kappa_\gamma}{6\pi}}\,\frac{M_{\rm ej}}{\sqrt{E_{\rm kin}}},$$
     uniquely minimized by the Riesz-$2$ equilibrium measure $\tilde{\rho}_*(\mathbf{u})=\frac{1}{\pi^2}\sqrt{2-u^2}\,\mathbf{1}_{u\le\sqrt{2}}$, whose potential evaluates in closed form for all $u\ge 0$ to $\Phi_*(u)=\frac{1}{2\pi}-\frac{u^2}{6\pi}+\frac{(u^2-2)_+^{3/2}}{6\pi u}$, yielding a positive-definite stability identity in $\dot{H}^{-1/2}(\mathbb{R}^3)$.
   - **(1B — Sharp Finite-$f_{\rm Ni}$ Central-Core Bound):** For every spherically symmetric non-increasing $\tilde{\rho}(u)$ and pure central $^{56}\text{Ni}$ core occupying the innermost mass fraction $f_{\rm Ni}\equiv M_{^{56}\text{Ni}}/M_{\rm ej}\in(0,\frac{1}{4}]$ (proved analytically; numerically valid up to $f_*=0.3084$),
     $$\mathcal{I}_{\rm inner}[\tilde{\rho};f_{\rm Ni}] \;\equiv\; \frac{1}{f_{\rm Ni}}\int_{m(u)\le f_{\rm Ni}}\Phi(u)\,\tilde{\rho}(\mathbf{u})\,d^3\mathbf{u} \;\ge\; \frac{9}{40\pi}\,H\!\left(f_{\rm Ni}^{1/3}\right),$$
     where
     $$H(a) \equiv 1 + \frac{3}{2a^3}\left[-\frac{(1-a^2)^2}{4}\ln\frac{1+a}{1-a} + \frac{a}{2} - \frac{a^3}{6}\right] = 2 - \sum_{k=1}^\infty\frac{6\,a^{2k}}{(2k-1)(2k+1)(2k+3)},$$
     with unique equality for the uniform sphere $\tilde{\rho}_{\rm unif}(u)=\frac{3}{4\pi(5/3)^{3/2}}\mathbf{1}_{u\le\sqrt{5/3}}$. As $f_{\rm Ni}\to 0^+$, $H(f_{\rm Ni}^{1/3})\to 2$, recovering the central column-density bound $\Phi(0)\ge\frac{9}{20\pi}\approx 0.143239$. At finite $f_{\rm Ni}=0.08/1.3608=0.05879$, $\mathcal{I}_{\rm inner}\ge 0.138809$ ($3.09\%$ below $\Phi(0)$). For large $f_{\rm Ni}$ (e.g., $f_{\rm Ni}\ge 0.70$, up to $f_{\rm Ni}=1$ where $\tilde{\rho}_*$ gives $\frac{1}{3\pi}<\frac{27}{80\pi}$), two-sphere mixtures beat the uniform sphere and Theorem 1A provides the universal lower bound.
   - **(1C — Central Electron-Capture Hole Extension):** For every spherically symmetric non-increasing $\tilde{\rho}(u)$ in which a neutronized stable iron-group core of mass fraction $f_{\rm EC}=M_{\rm EC}/M_{\rm ej}$ lies interior to the $^{56}\text{Ni}$ shell and the intermediate-mass-element (IME)/CO mantle lies exterior,
     $$\mathcal{I}_{\rm shell}(f_{\rm EC},f_{\rm Ni}) \;\ge\; \frac{(1-f_{\rm EC})(4-f_{\rm EC})}{12\pi}.$$

2. **Theorem 2 (Conditional AME2020 + TOV Energy-Budget Lower Bounds at $M_{\rm Ch}$):**
   Coupling Theorem 1 to relativistic Tolman–Oppenheimer–Volkoff (TOV) + Salpeter-Coulomb CO WD equilibria ($M_{\rm Ch,GR}=1.3819\,M_\odot$, $|E_{\rm bind}|=0.5471\,\text{foe}$ at $\rho_c=2\times 10^{10}\,\text{g cm}^{-3}$; $M_b=1.3608\,M_\odot$, $|E_{\rm bind}|=0.4965\,\text{foe}$ at $\rho_c=3\times 10^9\,\text{g cm}^{-3}$; $1\,\text{foe}\equiv 10^{51}\,\text{erg}$) and official AME2020 nuclear energy releases ($50/50$ C/O: $q_{^{28}\text{Si}}=1.1887$, $q_{\rm IME}=1.2490$ for $50/35/15$ Si/S/Ca, $q_{^{40}\text{Ca}}=1.3874$, $q_{^{56}\text{Ni}}=1.5629$, $q_{^{58}\text{Ni}}=1.7083$, and global AME2020 maximum $q_{^{56}\text{Fe}}=1.7924\,\text{foe}/M_\odot$) yields explicit lower bounds on $t_0$ (at $\kappa_\gamma=0.025\,\text{cm}^2\,\text{g}^{-1}$, $M_b=1.3608\,M_\odot$, $M_{^{56}\text{Ni}}=0.08\,M_\odot$, $f_{\rm Ni}=0.05879$) that depend strongly on the assumed nucleosynthetic energy budget:
   - **Fixed `DDC25`-like $E_{\rm kin}=1.180\,\text{foe}$:** Thm 1A $\ge 33.20\,\text{d}$, Thm 1B (exact finite-$f_{\rm Ni}$) $\ge \mathbf{37.98\,\text{d}}$ ($f_{\rm Ni}\to 0^+$ limit: $38.58\,\text{d}$), Thm 1C ($M_{\rm EC}=0.15\,M_\odot$) $\ge 30.88\,\text{d}$.
   - **Stated $50/35/15$ Si/S/Ca IME mantle (zero unburned C/O):** $E_{\rm kin}=1.228\,\text{foe}$ (no hole) $\Rightarrow$ Thm 1A $\ge 32.54\,\text{d}$, Thm 1B (finite-$f_{\rm Ni}$) $\ge \mathbf{37.22\,\text{d}}$ ($f_{\rm Ni}\to 0^+$: $37.81\,\text{d}$); with $M_{\rm EC}=0.15\,M_\odot$, $E_{\rm kin}=1.275\,\text{foe}$ (at $q_{^{56}\text{Ni}}$) gives Thm 1C $\ge 29.71\,\text{d}$, or $E_{\rm kin}=1.297\,\text{foe}$ (at $q_{^{58}\text{Ni}}$, zero $\nu$-loss) gives Thm 1C $\ge 29.46\,\text{d}$.
   - **Pure $^{40}\text{Ca}$ mantle (maximum $N=Z$ IME energy release, zero unburned C/O):** $E_{\rm kin}=1.405\,\text{foe}$ (no hole) $\Rightarrow$ Thm 1A $\ge 30.42\,\text{d}$, Thm 1B (finite-$f_{\rm Ni}$) $\ge \mathbf{34.80\,\text{d}}$; with $M_{\rm EC}=0.15\,M_\odot$ ($E_{\rm kin}=1.454\,\text{foe}$) $\Rightarrow$ Thm 1C $\ge 27.83\,\text{d}$.
   - **Unconditional AME2020 zero-neutrino-loss ceiling (100% $^{56}\text{Fe}$ outside $^{56}\text{Ni}$, $E_{\rm kin}=1.924\,\text{foe}$ for $50/50$ C/O; $2.079\,\text{foe}$ for $70/30$ C/O):** Thm 1A $\ge 26.00\,\text{d}$ ($25.02\,\text{d}$), Thm 1B $\ge 29.74\,\text{d}$ ($28.61\,\text{d}$), Thm 1C $\ge 24.19\,\text{d}$ ($23.27\,\text{d}$).
   - **Consequence:** Because the Theorem 1C floor ($29.46\text{--}29.71\,\text{d}$ for Si/S/Ca; $27.83\,\text{d}$ for $^{40}\text{Ca}$; $24.19\,\text{d}$ for $^{56}\text{Fe}$) lies inside the observed 91bg-like range ($t_0\approx 26\text{--}34\,\text{d}$, or $30\text{--}35\,\text{d}$ in Wygoda et al. 2019 and Sharon & Kushnir 2020), **Theorems 1–2 alone do not rule out $M_{\rm Ch}$ progenitors for 91bg-like SNe Ia**; they prove instead that reaching $t_0<37.22\,\text{d}$ at $M_{\rm Ch}$ requires either a central stable-IGE hole / outward $^{56}\text{Ni}$ mixing paired with an unusually flat density profile, or mantle burning energetically beyond Si/S toward Ca or iron-group elements. Likewise, **no upper bound on $t_0$ at $M_{\rm Ch}$ follows from Theorem 1**, so 03fg-like events ($t_0\approx 45\text{--}60\,\text{d}$) with $M_{^{56}\text{Ni}}\le 1.0\,M_\odot$ are **not** strictly forced to be super-$M_{\rm Ch}$ by $t_0$ alone (an exponential profile at $M_{\rm Ch,GR}$ with zero IME burning already gives $t_0=50.12\,\text{d}$ for $50/50$ C/O and $53.18\,\text{d}$ for $30/70$ C/O, directly inside $45\text{--}60\,\text{d}$; only events whose inferred $M_{^{56}\text{Ni}}$ or total nucleosynthetic mass exceeds $M_{\rm Ch,GR}=1.382\,M_\odot$ strictly require super-$M_{\rm Ch}$ ejecta under pure $^{56}\text{Ni}$ power).

3. **Theorem 3 (Relativistic-Fermi / Charge-Conservation Electron-Capture Boundary for Stable $^{58}\text{Ni}$):**
   Every hydrostatic TOV + Salpeter-Coulomb CO WD with $M_{\rm WD}<M_{\rm EC,crit}=1.2169\,M_\odot$ satisfies $\rho(r)<2.0\times 10^8\,\text{g cm}^{-3}$ ($E_F<1.9358\,\text{MeV}$) throughout, suppressing in-situ electron capture ($Y_e\equiv Y_{e,0}$ conserved). Baryon and charge conservation then enforce the model-independent upper bound on stable $^{58}\text{Ni}$ from primordial $^{22}\text{Ne}$ (mass fraction $X_{22}\approx 0.015\,(Z/Z_\odot)$):
   $$\frac{M_{^{58}\text{Ni}}}{M_{\rm NSE}} \;\le\; \frac{29}{11}\,X_{22} \;=\; 0.0395\,\left(\frac{X_{22}}{0.015}\right).$$
   Consequently, objects with near-solar metallicity whose stable-Ni yields substantially exceed $0.04\,M_{\rm NSE}$—such as SNR 3C 397 ($\text{Ni/Fe}=0.11\text{--}0.24$ by mass in Yamaguchi et al. 2015, giving $M_{^{58}\text{Ni}}/M_{\rm NSE}\approx 0.099\text{--}0.194$, i.e., $2.5\text{--}4.9\times$ the solar-$Z$ ceiling), SN 2021aefx (model-inferred $\sim 0.06\,M_\odot$ of stable Ni in DerKacy et al. 2023, giving $M_{^{58}\text{Ni}}/M_{\rm NSE}\approx 0.079\text{--}0.091$ for $M_{\rm NSE}\in[0.66,0.76]\,M_\odot$, or $2.0\text{--}2.3\times$ the solar-$Z$ ceiling, subject to nebular ionization/asymmetry modeling uncertainties noted by Blondin et al. 2023), and normal SN 2024gy (compact central stable-Ni core with $5\text{--}10\times$ higher total Ni luminosity than SN 2022xkq in Kwok et al. 2025/2026)—point to high-density electron capture above $M_{\rm EC,crit}=1.217\,M_\odot$ (near-$M_{\rm Ch}$ burning) unless progenitor metallicity is strongly supersolar ($Z\gtrsim 2\text{--}5\,Z_\odot$) or dynamical shock compression exceeds hydrostatic densities.

4. **Identity 4 (Exact Logarithmic-Derivative Identity for $d\ln t_0 / d\ln M_{^{56}\text{Ni}}$):**
   Differentiating $t_0=\sqrt{\kappa_\gamma M_{\rm ej}\mathcal{I}/(2\bar{q}_{\rm eff})}$ with $\bar{q}_{\rm eff}\equiv E_{\rm kin}/M_{\rm ej}$ yields the exact algebraic decomposition
   $$\frac{d\ln t_0}{d\ln M_{^{56}\text{Ni}}} \;=\; +\frac{1}{2}\frac{d\ln M_{\rm ej}}{d\ln M_{^{56}\text{Ni}}} \;-\; \frac{1}{2}\frac{d\ln\bar{q}_{\rm eff}}{d\ln M_{^{56}\text{Ni}}} \;+\; \frac{1}{2}\frac{d\ln\mathcal{I}}{d\ln M_{^{56}\text{Ni}}}.$$

### Tier II — Model-Dependent 1D Hydrodynamic Findings (Benchmarked Against Published Models)

All verdicts below depend on hydrodynamic explosion modeling (our energy-conserving 1D spherical Lagrangian prescribed-burning code, energy error $\le 0.5\%$, homology $\le 2.2\%$, mesh convergence $<0.2\%$ in $t_0$, quantitatively cross-checked in Section 4 against Kushnir, Wygoda, & Sharon 2020; Blondin et al. 2013, 2017, 2018; Shen et al. 2018; Jeffery 1999 / W7; Seitenzahl et al. 2013; Gronow et al. 2021; and Fink et al. 2014) and are **not** theorem-level consequences of Theorems 1–3:

1. **91bg-like $M_{\rm Ch}$ DDT tension (model-dependent):** In our 1D 3-stage $M_{\rm Ch}$ DDT runs ($M_{\rm WD}=1.367\,M_\odot$), deflagration pre-expansion at low transition density ($\rho_{\rm tr}=6\text{--}8\times 10^6\,\text{g cm}^{-3}$, $M_{^{56}\text{Ni}}=0.146\text{--}0.180\,M_\odot$) reduces $E_{\rm kin}$ to $0.863\text{--}0.943\,\text{foe}$ and concentrates $^{56}\text{Ni}$ inside a massive mantle ($\mathcal{I}_{\rm str}=0.2245\text{--}0.2373$), producing $t_0=54.29\text{--}58.34\,\text{d}$ ($43.18\text{--}44.90\,\text{d}$ even if uniformly mixed)—consistent with published 1D `DDC25` ($t_0=54.60\,\text{d}$ at $M_{^{56}\text{Ni}}=0.117\,M_\odot$, Blondin et al. 2017, 2018; Wygoda et al. 2019; Sharon, Kushnir, & Wygoda 2025) and reinforcing Wygoda et al.'s (2019) model-based exclusion of standard $M_{\rm Ch}$ DDT for 91bg-like SNe Ia.
2. **Pure-deflagration / Type Iax velocity separation (model-dependent):** Self-sustaining complete CO detonations in our 1D bare sub-$M_{\rm Ch}$ runs ($M_{\rm WD}\ge 0.835\,M_\odot$, $M_{^{56}\text{Ni}}\ge 0.079\,M_\odot$) burn $\sim 0.46\,M_\odot$ of IMEs and yield $E_{\rm kin}\ge 0.586\,\text{foe}$, $v_{\rm rms}\ge 8{,}400\,\text{km s}^{-1}$ (comparable to Blondin et al. 2017 `SCH1p5`: $E_{\rm kin}=0.759\,\text{foe}$, $v_{\rm rms}=9{,}310\,\text{km s}^{-1}$). Conversely, 1D $M_{\rm Ch}$ pure deflagrations ($\alpha_{\rm def}=0.025\text{--}0.150$) yield $v_{\rm rms}\le 6{,}130\,\text{km s}^{-1}$ (leaving bound remnants $M_{\rm rem}=1.03\text{--}1.05\,M_\odot$ for $\alpha_{\rm def}\le 0.050$), in qualitative agreement with Fink et al.'s (2014) 3D pure deflagrations (`N1def`–`N150def`: $M_{\rm rem}=1.32\to 0.048\,M_\odot$, $v_{\rm rms}=4{,}220\text{--}7{,}080\,\text{km s}^{-1}$), though 1D spherical symmetry suppresses 3D buoyant ash breakout and underpredicts $E_{\rm kin}$ for weak deflagrations.
3. **03fg-like hydrodynamic benchmarks (model- and profile-dependent; super-$M_{\rm Ch}$ claim withdrawn for $t_0$ alone):** Our prompt 1D $M_{\rm Ch}$ DDT run ($\rho_{\rm tr}=10^8\,\text{g cm}^{-3}$, $M_{^{56}\text{Ni}}=0.985\,M_\odot$) gives $E_{\rm kin}=1.507\,\text{foe}$, $\mathcal{I}_{\rm str}=0.1386$, $t_0=33.74\,\text{d}$. Benchmark evaluations at $M_{\rm Ch,GR}=1.3819\,M_\odot$, $M_{^{56}\text{Ni}}=1.00\,M_\odot$ give $36.16\,\text{d}$ (assuming $E_{\rm kin}=1.45\,\text{foe}$, $\mathcal{I}=0.150$), $43.21\,\text{d}$ (zero-IME $E_{\rm kin}=1.016\,\text{foe}$, $\mathcal{I}=0.150$), and **$50.12\,\text{d}$** ($50/50$ C/O) or **$53.18\,\text{d}$** ($30/70$ C/O) for a zero-IME exponential profile ($\mathcal{I}_{\rm exp,inner}(0.7237)=0.201836$), directly inside the observed 03fg-like range $t_0=48\text{--}58\,\text{d}$ (Sharon & Kushnir 2024). Thus standard prompt $M_{\rm Ch}$ hydrodynamic detonations fail to reach $45\text{--}60\,\text{d}$, but $t_0\in[45,60]\,\text{d}$ at $M_{^{56}\text{Ni}}\le 1.0\,M_\odot$ does not strictly force $M_{\rm ej}>M_{\rm Ch,GR}$ without additional profile/burning constraints.
4. **Negative single-regime $t_0$–$M_{^{56}\text{Ni}}$ slopes and critical assessment of the cross-regime split vs. Sharon & Kushnir (2020):** Evaluating Identity 4 on both our 1D hydrodynamic suites and published grids shows strictly negative slopes within every single hydrostatic regime:
   - Bare sub-$M_{\rm Ch}$ ($0.86\to 1.12\,M_\odot$): $+0.0698 - 0.1092 - 0.0072 = \mathbf{-0.0466}$ ($0.85\to 1.10\,M_\odot$: $-0.0469$, matching Kushnir et al. 2020 V1D slopes of $-0.0640$ at $Z=Z_\odot$ and $-0.0487$ at $Z=0$).
   - Surface He-shell double detonations ($M_{\rm He}=0.02\text{--}0.08\,M_\odot$): adding a detonating He shell lowers $t_0$ at every core mass (to $30.94\text{--}33.45\,\text{d}$ at $0.860\,M_\odot$ and $30.28\text{--}31.45\,\text{d}$ at $1.103\,M_\odot$), preserving a negative slope ($-0.0249$ at $M_{\rm He}=0.05\,M_\odot$; consistent with Gronow et al. 2021 3D double detonations). Across $X_C\in[0.30,0.70]$ and $\rho_{\rm NSE}\times[0.6,1.6]$, $dt_0/dM_{^{56}\text{Ni}}<0$ and $t_0\le 34.09\,\text{d}$ for all $M_{^{56}\text{Ni}}\ge 0.50\,M_\odot$.
   - Near-$M_{\rm Ch}$ DDT: $0.0000 - 0.1428 - 0.1308 = \mathbf{-0.2736}$ in our 1D suite ($M_{^{56}\text{Ni}}: 0.146\to 0.655\,M_\odot$) and $0.0000 - 0.0679 - 0.1460 = \mathbf{-0.2139}$ on published Blondin/Dessart `DDC25`$\to$`DDC10` ($0.117\to 0.620\,M_\odot$).
   - **Cross-regime shift and Sharon & Kushnir (2020) objections:** Bridging faint sub-$M_{\rm Ch}$ ($0.860\,M_\odot$, $M_{\rm He}=0.05\,M_\odot$, $t_0=32.30\,\text{d}$) to luminous near-$M_{\rm Ch}$ DDT ($1.367\,M_\odot$, $t_0=38.71\,\text{d}$) yields a positive effective slope $+0.1316 - 0.0414 + 0.0123 = \mathbf{+0.1025}$ ($+0.0644$ between published Kushnir et al. 2020 $0.85\,M_\odot$ and `DDC10`). However, **we explicitly do not claim this two-channel split resolves the observed $t_0$–$M_{^{56}\text{Ni}}$ correlation**: as Sharon & Kushnir (2020, `arXiv:2008.13612`) argued, a clean faint-sub-$M_{\rm Ch}$ / luminous-$M_{\rm Ch}$ split faces four major empirical challenges—(i) a $7.7\text{--}8.2\,\text{d}$ model gap at $M_{^{56}\text{Ni}}\approx 0.40\text{--}0.55\,M_\odot$ where observed normal SNe Ia sit at $t_0=33.1\text{--}37.1\,\text{d}$, (ii) smoothness and low scatter of the Phillips and $L_{30}/L_p$ relations across $M_{^{56}\text{Ni}}\approx 0.5\,M_\odot$, (iii) double-peaked/shifted nebular $^{56}\text{Co}$ profiles in many faint SNe Ia, and (iv) low optical/NIR nebular Ni/Fe ratios in $\sim 85\%$ of normal SNe Ia (Flörs et al. 2020).
5. **Hybrid low-$^{58}\text{Ni}$, high-$t_0$ tension quadrant (Theorem 3 + 1D sub-$M_{\rm Ch}$ hydro):** Combining Theorem 3 ($M_{^{58}\text{Ni}}/M_{\rm NSE}\le 0.0395\,Z/Z_\odot$ below $1.217\,M_\odot$) with the model-dependent 1D sub-$M_{\rm Ch}$ ceiling ($t_0\le 32.3\text{--}34.1\,\text{d}$ for $50/50$–$30/70$ C/O at $M_{^{56}\text{Ni}}\ge 0.50\,M_\odot$) defines a falsifiable diagnostic quadrant: any near-solar-$Z$ luminous SN Ia ($M_{^{56}\text{Ni}}\approx 0.61\,M_\odot$) with both $M_{^{58}\text{Ni}}/M_{\rm NSE}\le 0.03$ and $t_0\ge 40\,\text{d}$ is in tension with both standard 50/50 C/O sub-$M_{\rm Ch}$ detonations and standard near-$M_{\rm Ch}$ DDT, requiring at fixed $(E_{\rm kin},\mathcal{I})$ an additional $\Delta M_{\rm unburned}\ge 0.256\,M_\odot$ of low-density ($\rho<2\times 10^8\,\text{g cm}^{-3}$) mass, or alternatively a substantially heavier initial WD composition (reducing $q_{\rm nuc}$) or dynamical collision geometry.

## Claim

partial result

## Which open part

This work addresses the theoretical structure of PC-000997 as posed by Hillebrandt & Niemeyer (2000) and restated by Ruiter & Seitenzahl (2025), Das et al. (2025), Chen et al. (2026), and Sharon, Kushnir, & Wygoda (2025): establishing rigorous potential-theoretic and conservation-law bounds (Theorems 1–3, Identity 4) and pairing them with benchmarked 1D hydrodynamic explosion grids to clarify which Type Ia supernova observables are bounded model-independently, which separations remain model-dependent hydrodynamic findings, and why the observed positive $t_0$–$M_{^{56}\text{Ni}}$ correlation remains an acute challenge even under multi-channel combinations (Sharon & Kushnir 2020).

The claim is `partial result` rather than `full solution` because: (i) Theorems 1–2 give only lower bounds on $t_0$ and depend on the nucleosynthetic energy budget, so excluding $M_{\rm Ch}$ DDT for 91bg-like events and characterizing Type Iax velocities, 03fg-like $t_0$ values, and the low-$^{58}\text{Ni}$/high-$t_0$ tension quadrant remain model-dependent hydrodynamic findings; (ii) 1D spherical prescribed-burning hydrodynamics cannot model 3D detonation ignition, Rayleigh–Taylor buoyant ash plumes, off-center viewing-angle effects, or full non-LTE radiative transfer (such as late-time He I excitation in SN 2022an, Chen et al. 2026); and (iii) the four objections of Sharon & Kushnir (2020) against a faint-sub-$M_{\rm Ch}$ / luminous-$M_{\rm Ch}$ split—especially the $t_0$ gap around $M_{^{56}\text{Ni}}\approx 0.5\,M_\odot$ and the tension between Flörs et al. (2020) optical Ni/Fe ratios and JWST MIRI detections of high stable Ni—remain genuinely open.

## Derivation

### 1. 3D Potential-Theoretic Representation and Variational Lower Bounds on $t_0$ (Theorem 1)

In homologous expansion ($\mathbf{r}=\mathbf{v}t$, $\rho(\mathbf{r},t)=\rho_0(\mathbf{v})t^{-3}$), the late-time ($t\gg t_0$) optically-thin $\gamma$-ray deposition fraction obeys $f_\gamma(t)=(t_0/t)^2$ with effective gray opacity $\kappa_\gamma\approx 0.025\text{--}0.027\,\text{cm}^2\,\text{g}^{-1}$ for $Y_e\approx 0.5$ (Swartz, Sutherland, & Harkness 1995; Jeffery 1999; Wygoda, Elbaz, & Katz 2019). The $^{56}\text{Ni}$-weighted, direction-averaged column density gives:
$$t_0^2 = \frac{\kappa_\gamma}{M_{^{56}\text{Ni}}}\int_{\mathbb{R}^3}d^3\mathbf{v}\,\rho_{^{56}\text{Ni},0}(\mathbf{v})\int\frac{d\Omega_{\hat{\mathbf{n}}}}{4\pi}\int_0^\infty ds\,\rho_0(\mathbf{v}+s\hat{\mathbf{n}}) = \frac{\kappa_\gamma}{4\pi M_{^{56}\text{Ni}}}\iint_{\mathbb{R}^3\times\mathbb{R}^3}\frac{\rho_{^{56}\text{Ni},0}(\mathbf{v})\,\rho_0(\mathbf{v}')}{|\mathbf{v}-\mathbf{v}'|^2}\,d^3\mathbf{v}\,d^3\mathbf{v}'.$$
Rescaling to dimensionless velocity $\mathbf{u}=\mathbf{v}/v_{\rm rms}$ where $v_{\rm rms}=\sqrt{2E_{\rm kin}/M_{\rm ej}}$, $\tilde{\rho}(\mathbf{u})=(v_{\rm rms}^3/M_{\rm ej})\rho_0(v_{\rm rms}\mathbf{u})$, and $\tilde{\rho}_{\rm Ni}(\mathbf{u})=(v_{\rm rms}^3/M_{\rm ej})\rho_{^{56}\text{Ni},0}(v_{\rm rms}\mathbf{u})$ yields the exact dimensionless factorization:
$$t_0^2 = \frac{\kappa_\gamma M_{\rm ej}^2}{2E_{\rm kin}}\,\mathcal{I}[\tilde{\rho},\tilde{\rho}_{\rm Ni}], \qquad \mathcal{I}[\tilde{\rho},\tilde{\rho}_{\rm Ni}] \equiv \frac{1}{4\pi f_{\rm Ni}}\iint_{\mathbb{R}^3\times\mathbb{R}^3}\frac{\tilde{\rho}_{\rm Ni}(\mathbf{u})\,\tilde{\rho}(\mathbf{u}')}{|\mathbf{u}-\mathbf{u}'|^2}\,d^3\mathbf{u}\,d^3\mathbf{u}',$$
subject to $\int\tilde{\rho}\,d^3\mathbf{u}=1$, $\int u^2\tilde{\rho}\,d^3\mathbf{u}=1$, $\int\tilde{\rho}_{\rm Ni}\,d^3\mathbf{u}=f_{\rm Ni}\equiv M_{^{56}\text{Ni}}/M_{\rm ej}\in(0,1]$, and $0\le\tilde{\rho}_{\rm Ni}(\mathbf{u})\le\tilde{\rho}(\mathbf{u})$.

#### Proof of Theorem 1A (Universal 3D Lower Bound & Stability Identity)

The 3D Fourier transform of the kernel $K(\mathbf{w})=(4\pi|\mathbf{w}|^2)^{-1}$ is strictly positive everywhere:
$$\widehat{K}(\mathbf{k}) = \int_{\mathbb{R}^3}\frac{e^{-i\mathbf{k}\cdot\mathbf{w}}}{4\pi w^2}\,d^3\mathbf{w} = \int_0^\infty\frac{\sin(kw)}{kw}\,dw = \frac{\pi}{2|\mathbf{k}|} > 0,$$
so the self-energy quadratic form $\mathcal{E}[h]\equiv\frac{1}{4\pi}\iint h(\mathbf{u})h(\mathbf{u}')|\mathbf{u}-\mathbf{u}'|^{-2}\,d^3\mathbf{u}\,d^3\mathbf{u}' = \int_{\mathbb{R}^3}\frac{\pi}{2|\mathbf{k}|}|\widehat{h}(\mathbf{k})|^2\frac{d^3\mathbf{k}}{(2\pi)^3}\ge 0$ is strictly positive-definite (squared $\dot{H}^{-1/2}(\mathbb{R}^3)$ seminorm).

Consider the candidate equilibrium density $\tilde{\rho}_*(\mathbf{u}) = \frac{1}{\pi^2}\sqrt{R^2-u^2}\,\mathbf{1}_{u\le R}$ with $R=\sqrt{2}$, which satisfies $\int_0^R 4\pi u^2\tilde{\rho}_*\,du=\frac{R^4}{4}=1$ and $\int_0^R 4\pi u^4\tilde{\rho}_*\,du=\frac{R^6}{8}=1$. Integrating over solid angle $\mu=\cos\theta$ yields
$$\Phi_*(u) = (K*\tilde{\rho}_*)(u) = \frac{1}{2\pi^2 u}\int_0^R s\sqrt{R^2-s^2}\ln\left|\frac{u+s}{u-s}\right|\,ds.$$
Integrating by parts with $dv = s\sqrt{R^2-s^2}\,ds$, $v = -\frac{1}{3}(R^2-s^2)^{3/2}$ (vanishing at $s=0,R$) cancels $2u$:
$$\Phi_*(u) = \frac{1}{3\pi^2}\,\mathrm{P.V.}\int_0^R\frac{(R^2-s^2)^{3/2}}{u^2-s^2}\,ds = \frac{1}{3\pi^2}\left[\int_0^R\sqrt{R^2-s^2}\,ds + (R^2-u^2)\,\mathrm{P.V.}\int_0^R\frac{\sqrt{R^2-s^2}}{u^2-s^2}\,ds\right].$$
Evaluating the first integral ($\frac{\pi R^2}{4}$) and setting $s=R\sin\theta$, $t=\tan\theta$ in the second gives $\mathrm{P.V.}\int_0^R\frac{\sqrt{R^2-s^2}}{u^2-s^2}\,ds = \frac{\pi}{2} + (R^2-u^2)\,\mathrm{P.V.}\int_0^\infty\frac{dt}{u^2+(u^2-R^2)t^2}$, where the final integral vanishes for $0\le u<R$ and equals $\frac{\pi}{2u\sqrt{u^2-R^2}}$ for $u>R$. Setting $R^2=2$ gives the exact closed-form potential for all $u\ge 0$:
$$\Phi_*(u) = \frac{1}{2\pi} - \frac{u^2}{6\pi} + \frac{(u^2-2)_+^{3/2}}{6\pi u}, \qquad \mathcal{I}_{\rm mix}[\tilde{\rho}_*] = \int\Phi_*\tilde{\rho}_*\,d^3\mathbf{u} = \frac{1}{3\pi}.$$
Expanding $\mathcal{I}_{\rm mix}[\tilde{\rho}]$ around $\tilde{\rho}_*$ for any non-negative 3D density $\tilde{\rho}$ with $\int\tilde{\rho}\,d^3\mathbf{u}=\int u^2\tilde{\rho}\,d^3\mathbf{u}=1$ gives the exact stability identity
$$\mathcal{I}_{\rm mix}[\tilde{\rho}] - \frac{1}{3\pi} = \frac{1}{3\pi}\int_{|\mathbf{u}|>\sqrt{2}}\frac{(u^2-2)^{3/2}}{u}\,\tilde{\rho}(\mathbf{u})\,d^3\mathbf{u} + \int_{\mathbb{R}^3}\frac{\pi}{2|\mathbf{k}|}\left|\widehat{\tilde{\rho}}(\mathbf{k})-\widehat{\tilde{\rho}_*}(\mathbf{k})\right|^2\frac{d^3\mathbf{k}}{(2\pi)^3} \;\ge\; 0,$$
with equality if and only if $\tilde{\rho}=\tilde{\rho}_*$ almost everywhere.

Next, for any spherically symmetric non-increasing $\tilde{\rho}(u)$, write its Stieltjes–Choquet representation $\tilde{\rho}(u)=\int_0^\infty\mathbf{1}_{u\le R}\,d\nu(R)$ with $d\nu(R)=-d\tilde{\rho}(R)\ge 0$ and probability measure $dw(R)=\frac{4\pi}{3}R^3\,d\nu(R)$ satisfying $\int_0^\infty dw(R)=1$ and $\int_0^\infty R^2\,dw(R)=\frac{5}{3}$. A single uniform sphere of radius $R$ has potential $\Phi_R(u)=\frac{3}{8\pi R^2}h(u/R)$, where
$$h(x) \equiv 1 + \frac{1-x^2}{2x}\ln\left|\frac{1+x}{1-x}\right|, \qquad h'(x) = -\frac{1+x^2}{2x^2}\ln\left|\frac{1+x}{1-x}\right| + \frac{1}{x} < 0 \quad (\forall x>0),$$
since expanding $\ln\left|\frac{1+x}{1-x}\right|$ in power series on $0<x<1$ and $x>1$ gives $(1+x^2)\ln\left|\frac{1+x}{1-x}\right|>2x$ term by term. By superposition, $\Phi(u)=\int_0^\infty\Phi_R(u)\,dw(R)$ is strictly decreasing in $u$. For any radially non-increasing $X_{^{56}\text{Ni}}(u)=\tilde{\rho}_{\rm Ni}(u)/\tilde{\rho}(u)$, Chebyshev's integral inequality gives $\mathcal{I}[\tilde{\rho},\tilde{\rho}_{\rm Ni}]\ge\mathcal{I}_{\rm mix}[\tilde{\rho}]\ge\frac{1}{3\pi}$. $\square$

#### Proof of Theorem 1B (Sharp Finite-$f_{\rm Ni}$ Central-Core Bound)

Let $\tilde{\rho}(u)$ be any spherically symmetric non-increasing density with Stieltjes–Choquet probability measure $dw(R)$ ($\int_0^\infty dw=1$, $\int_0^\infty R^2\,dw=\frac{5}{3}$), and suppose $^{56}\text{Ni}$ occupies the pure central core $m(u)\le f$ (or is radially non-increasing within $m(u)\le f$, which only increases $\mathcal{I}$ since $\Phi(u)$ is strictly decreasing). Let $u_f>0$ be the unique radius satisfying
$$f = m(u_f) = \int_0^\infty\min\!\left(\frac{u_f}{R},1\right)^3 dw(R) = w_A + \int_{R\ge u_f}\left(\frac{u_f}{R}\right)^3 dw(R),$$
where $w_A\equiv\int_{R<u_f}dw(R)\in[0,f)$ (strict inequality since $f<1$). Decompose $\tilde{\rho}=\rho_A+\rho_B$, where $\rho_A$ comprises all Choquet spheres with $R<u_f$ (supported in $u\le u_f$, total mass $w_A$) and $\rho_B$ comprises all spheres with $R\ge u_f$ (total mass $1-w_A$, constant on $[0,u_f]$ with enclosed mass $f_B=f-w_A>0$). Write $\rho_{B,\rm in}\equiv\rho_B\mathbf{1}_{u\le u_f}$. Then
$$f\,\mathcal{I}_{\rm inner}[\tilde{\rho};f] = \int_{u\le u_f}(\Phi_A+\Phi_B)(\rho_A+\rho_{B,\rm in})\,d^3\mathbf{u} = \Big(\mathcal{E}[\rho_A] + \int_{u\le u_f}\Phi_{B,\rm in}\rho_A\,d^3\mathbf{u}\Big) + \int_{u\le u_f}\Phi_B(u)\,dm(u),$$
where symmetry of the Riesz-$2$ kernel gave $\int\Phi_A\rho_{B,\rm in}=\int\Phi_{B,\rm in}\rho_A$.

1. **Inner-component ($\Phi_A$) bound:** Let $\rho_{A,0}=\frac{3w_A}{4\pi u_f^3}\mathbf{1}_{u\le u_f}$ be the uniform sphere of mass $w_A$ on $[0,u_f]$. Because $\rho_A(u)$ is non-increasing on $[0,u_f]$, the mean density inside $u$ is non-increasing, so $m_A(u)\ge m_{A,0}(u)=w_A(u/u_f)^3$ on $[0,u_f]$ with equality at $0$ and $u_f$. Since $\Phi_{A,0}(u)$ is strictly decreasing on $[0,u_f]$, integration by parts yields $\int\Phi_{A,0}(\rho_A-\rho_{A,0})\,d^3\mathbf{u} = \int_0^{u_f}(-\Phi'_{A,0}(u))(m_A-m_{A,0})\,du\ge 0$. By positive-definiteness of $\mathcal{E}$,
   $$\mathcal{E}[\rho_A] = \mathcal{E}[\rho_{A,0}] + 2\int\Phi_{A,0}(\rho_A-\rho_{A,0})\,d^3\mathbf{u} + \mathcal{E}[\rho_A-\rho_{A,0}] \;\ge\; \mathcal{E}[\rho_{A,0}] = \frac{9w_A^2}{16\pi u_f^2},$$
   using $\mathcal{E}[\mathbf{1}_{u\le u_f}]=\frac{27}{80\pi}\cdot\frac{5}{3u_f^2}\cdot(\frac{4\pi}{3}u_f^3)^2$. Likewise $\Phi_{B,\rm in}(u)=\frac{f_B}{w_A}\Phi_{A,0}(u)$ is strictly decreasing, giving $\int\Phi_{B,\rm in}\rho_A\,d^3\mathbf{u}\ge\int\Phi_{B,\rm in}\rho_{A,0}\,d^3\mathbf{u}=\frac{9w_A f_B}{16\pi u_f^2}$. Adding both and using $w_A+f_B=f$:
   $$\frac{1}{f}\Big(\mathcal{E}[\rho_A]+\int_{u\le u_f}\Phi_{B,\rm in}\rho_A\,d^3\mathbf{u}\Big) \;\ge\; \frac{9w_A(w_A+f_B)}{16\pi f u_f^2} = \frac{3}{8\pi u_f^2}\cdot\frac{3}{2}w_A.$$
2. **Outer-component ($\Phi_B$) bound:** Because $\tilde{\rho}(u)$ is non-increasing on $[0,u_f]$, $m(u)\ge f(u/u_f)^3$ on $[0,u_f]$. For every fixed $R\ge u_f$, $\Phi_R(u)$ is strictly decreasing on $[0,u_f]$, so integration by parts gives
   $$\frac{1}{f}\int_0^{u_f}\Phi_R(u)\,dm(u) \;\ge\; \frac{3}{u_f^3}\int_0^{u_f}u^2\Phi_R(u)\,du = \frac{3}{8\pi R^2}\,H\!\left(\frac{u_f}{R}\right),$$
   where for $a\in(0,1]$ integration by parts on $J(a)\equiv\int_0^a x(1-x^2)\ln\frac{1+x}{1-x}\,dx = -\frac{(1-a^2)^2}{4}\ln\frac{1+a}{1-a}+\frac{a}{2}-\frac{a^3}{6}$ yields
   $$H(a) \equiv \frac{3}{a^3}\int_0^a x^2 h(x)\,dx = 1 + \frac{3}{2a^3}J(a) = 2 - \sum_{k=1}^\infty c_k a^{2k}, \qquad c_k \equiv \frac{6}{(2k-1)(2k+1)(2k+3)} > 0,$$
   with $H(0)=2$ and $H(1)=\frac{3}{2}$.
3. **Eliminating $u_f$ via the second-moment constraint:** Define $y\equiv u_f/R\in(0,1]$ and the normalized probability measure $d\tilde{w}_B(y)\equiv(1-w_A)^{-1}dw(u_f/y)$ on $(0,1]$, whose cubic moment is $\tilde{f}\equiv\int y^3\,d\tilde{w}_B = \frac{f-w_A}{1-w_A}\in(0,f]$. Because $\int_{R\ge u_f}R^2\,dw\le\int_0^\infty R^2\,dw=\frac{5}{3}$, we have $\frac{1}{u_f^2}\ge\frac{3}{5}(1-w_A)\int y^{-2}\,d\tilde{w}_B$. Substituting into the sum of (1) and (2):
   $$\mathcal{I}_{\rm inner}[\tilde{\rho};f] \;\ge\; \frac{9}{40\pi}\left[\frac{3}{2}w_A(1-w_A)\int y^{-2}\,d\tilde{w}_B + (1-w_A)^2\left(\int y^2 H(y)\,d\tilde{w}_B\right)\left(\int y^{-2}\,d\tilde{w}_B\right)\right].$$
4. **Jensen, Cauchy–Schwarz, and supporting tangent line:** Writing $t=y^3\in(0,1]$ and $g(t)\equiv\sqrt{H(t^{1/3})}$:
   - By Jensen's inequality on convex $t\mapsto t^{-2/3}$, $\int y^{-2}\,d\tilde{w}_B = \int t^{-2/3}\,d\tilde{w}_B \ge \tilde{f}^{-2/3}$.
   - By Cauchy–Schwarz, $\left(\int y^2 H(y)\,d\tilde{w}_B\right)\left(\int y^{-2}\,d\tilde{w}_B\right)\ge\left(\int g(t)\,d\tilde{w}_B\right)^2$.
   - Differentiating the exact power series $H(t^{1/3}) = 2 - \sum_{k=1}^\infty c_k t^{2k/3}$ gives $H'(t) = -\sum_{k=1}^\infty\frac{2k}{3}c_k t^{(2k-3)/3}<0$ and $t^{4/3}H''(t) = \frac{4}{45} - \sum_{k=2}^\infty\frac{2k(2k-3)}{9}c_k t^{(2k-2)/3}$, which is strictly decreasing in $t$, whereas $t^{4/3}(H'(t))^2 = \left(\sum_{k=1}^\infty\frac{2k}{3}c_k t^{(2k-1)/3}\right)^2$ is strictly increasing in $t$. Hence on the interval $(0,t_0]$ where $H''\ge 0$, $t^{4/3}(2HH''-(H')^2)$ is strictly decreasing from $+\frac{16}{45}$ to $-(t_0^{2/3}H'(t_0))^2<0$, and for $t\ge t_0$ both $2HH''\le 0$ and $-(H')^2<0$. Therefore $g''(t)=\frac{2HH''-(H')^2}{4H^{3/2}}$ has a unique sign change $t_{\rm infl}\in(0,1)$ ($t_{\rm infl}\approx 0.5485$): $g$ is strictly convex on $(0,t_{\rm infl})$ and strictly concave on $(t_{\rm infl},1)$. Consequently, for any $\tilde{f}\in(0,t_{\rm infl})$, the tangent line $L_{\tilde{f}}(t)=g(\tilde{f})+g'(\tilde{f})(t-\tilde{f})$ satisfies $g(t)\ge L_{\tilde{f}}(t)$ for all $t\in[0,1]$ if and only if $L_{\tilde{f}}(1)\le g(1)=\sqrt{3/2}$. Since $\frac{d}{d\tilde{f}}L_{\tilde{f}}(1)=g''(\tilde{f})(1-\tilde{f})>0$ on $(0,t_{\rm infl})$ and $L_{1/4}(1)=1.218934<\sqrt{3/2}=1.224745$ (holding up to $f_{\rm tang}=0.3268$), we obtain $\int g(t)\,d\tilde{w}_B\ge\int L_{\tilde{f}}(t)\,d\tilde{w}_B = g(\tilde{f}) = \sqrt{H(\tilde{f}^{1/3})}$ for all $\tilde{f}\le f\le f_{\rm tang}$.
   - Thus for all $f\le f_{\rm tang}$,
     $$\mathcal{I}_{\rm inner}[\tilde{\rho};f] \;\ge\; \frac{9}{40\pi}\,\Psi(w_A;f), \qquad \Psi(w_A;f)\equiv\frac{3}{2}w_A(1-w_A)\tilde{f}^{-2/3} + (1-w_A)^2 H(\tilde{f}^{1/3}).$$
5. **Monotonicity in $w_A$:** Differentiating $\Psi(w_A;f)$ with respect to $w_A\in[0,f)$ (using $\frac{\partial\tilde{f}}{\partial w_A}=-\frac{1-f}{(1-w_A)^2}$) yields
   $$\frac{\partial\Psi}{\partial w_A} = \tilde{f}^{-2/3}\left[\frac{3}{2}(1-2w_A) + \frac{(1-f)w_A}{f-w_A}\right] - (1-f)H'(\tilde{f}) - 2(1-w_A)H(\tilde{f}^{1/3}).$$
   For every $f\in(0,\frac{1}{4}]$ and $w_A\in[0,f)$: (i) the derivative of the bracket is $-3+\frac{f(1-f)}{(f-w_A)^2}\ge -3+\frac{1-f}{f}=\frac{1-4f}{f}\ge 0$, so the bracket is at least its $w_A=0$ value $\frac{3}{2}$; (ii) $\tilde{f}\le f$ gives $\tilde{f}^{-2/3}\ge f^{-2/3}$; (iii) keeping the $k=1$ series term gives $-H'(\tilde{f})\ge\frac{4}{15}\tilde{f}^{-1/3}\ge\frac{4}{15}f^{-1/3}$; and (iv) $H\le 2$, $1-w_A\le 1$. Therefore, for all $f\in(0,\frac{1}{4}]$ and $w_A\in[0,f)$,
   $$\frac{\partial\Psi}{\partial w_A} \;\ge\; \frac{3}{2}f^{-2/3} + \frac{4}{15}(1-f)f^{-1/3} - 4 \;\ge\; \frac{3}{2}(4^{2/3}) + \frac{1}{5}(4^{1/3}) - 4 \approx +0.0972 > 0.$$
   (Numerically $\frac{\partial\Psi}{\partial w_A}>0$ on $[0,f)$ up to $f_*=0.3084$.) Hence $\Psi(w_A;f)$ is uniquely minimized at $w_A=0$, giving
   $$\mathcal{I}_{\rm inner}[\tilde{\rho};f] \;\ge\; \frac{9}{40\pi}\,H\!\left(f^{1/3}\right),$$
   with equality if and only if $w_A=0$ and $d\tilde{w}_B(y)=\delta(y-f^{1/3})$, i.e., the uniform sphere $\tilde{\rho}_{\rm unif}$. $\square$

*Remarks on Theorem 1B:*
- Taking $f\to 0^+$ recovers the Choquet–Jensen central column-density bound $\Phi(0)=\frac{3}{4\pi}\int_0^\infty R^{-2}dw(R)\ge\frac{9}{20\pi}$.
- If $^{56}\text{Ni}$ is diluted uniformly inside a larger core $m\le f_{\rm core}\le f_*$ ($X_{^{56}\text{Ni}}=f_{\rm Ni}/f_{\rm core}<1$), the sharp lower bound is $\frac{9}{40\pi}H(f_{\rm core}^{1/3})$; if mixed throughout the ejecta, Theorem 1A ($\frac{1}{3\pi}$) applies.
- At large $f_{\rm Ni}$, the uniform sphere loses global optimality: at $f_{\rm Ni}=0.80$, a two-sphere monotone profile with $w=(0.01,0.99)$, $R_1/R_2=0.50$ gives $\mathcal{I}_{\rm inner}=0.113863 < \mathcal{I}_{\rm inner}[\tilde{\rho}_{\rm unif};0.80]=0.113934$, and at $f_{\rm Ni}=1$, $\tilde{\rho}_*$ achieves $\frac{1}{3\pi}=0.106103 < \frac{27}{80\pi}=0.107430$.

#### Proof of Theorem 1C (Central Electron-Capture Hole) and Non-Existence of Upper Bounds

When an electron-capture stable-IGE core occupies $m\in[0,f_{\rm EC}]$ ($u\le u_1$) interior to a $^{56}\text{Ni}$ shell $m\in[f_{\rm EC},f_{\rm EC}+f_{\rm Ni}]$ inside a spherically symmetric non-increasing $\tilde{\rho}=\tilde{\rho}_{\rm in}+\tilde{\rho}_{\rm out}$, $\Phi(u)=\Phi_{\rm in}(u)+\Phi_{\rm out}(u)$ is strictly decreasing on $[u_1,\infty)$, so averaging $\Phi$ over the inner portion $[f_{\rm EC},f_{\rm EC}+f_{\rm Ni}]$ dominates the average over all of $\tilde{\rho}_{\rm out}$ (mass $1-f_{\rm EC}$, kinetic energy fraction $\varepsilon_{\rm out}\le 1$). Applying Theorem 1A to $\hat{\rho}_{\rm out}=\tilde{\rho}_{\rm out}/(1-f_{\rm EC})$ gives $\frac{1}{1-f_{\rm EC}}\int\Phi_{\rm out}\tilde{\rho}_{\rm out}\ge\frac{(1-f_{\rm EC})^2}{3\pi\varepsilon_{\rm out}}\ge\frac{(1-f_{\rm EC})^2}{3\pi}$, while for every $u'\le u_1\le u$, $\frac{1}{2uu'}\ln\frac{u+u'}{u-u'}\ge u^{-2}$ implies $\Phi_{\rm in}(u)\ge\frac{f_{\rm EC}}{4\pi u^2}$, and Jensen's inequality ($\langle u^{-2}\rangle_{\rm out}\ge\langle u^2\rangle_{\rm out}^{-1}$) gives $\frac{1}{1-f_{\rm EC}}\int\Phi_{\rm in}\tilde{\rho}_{\rm out}\ge\frac{f_{\rm EC}(1-f_{\rm EC})}{4\pi\varepsilon_{\rm out}}\ge\frac{f_{\rm EC}(1-f_{\rm EC})}{4\pi}$. Adding both yields
$$\mathcal{I}_{\rm shell}(f_{\rm EC},f_{\rm Ni}) \;\ge\; \frac{(1-f_{\rm EC})(4-f_{\rm EC})}{12\pi}. \quad \square$$

Finally, **Theorem 1 produces no upper bound on $t_0$**: for any $f_{\rm Ni}<1$, a two-sphere monotone core–halo profile with core mass $w_1\in(f_{\rm Ni},1)$ at radius $R_1$ and outer halo mass $1-w_1$ at radius $R_2$ (normalized to $\langle u^2\rangle=1$) satisfies $\mathcal{I}_{\rm inner}\sim\frac{9w_1}{16\pi R_1^2}\to +\infty$ as $R_1/R_2\to 0$. For example, at $M_{\rm Ch,GR}=1.3819\,M_\odot$, $M_{^{56}\text{Ni}}=1.00\,M_\odot$ ($f_{\rm Ni}=0.7237$), $E_{\rm kin}=1.016\,\text{foe}$, taking $w=(0.75,0.25)$ and $R_1/R_2=0.15$ yields $\mathcal{I}_{\rm inner}=0.9763$ and $t_0=110.23\,\text{d}$.

---

### 2. Relativistic CO WD Equilibria, AME2020 Energy-Budget Hierarchy, and Electron-Capture Ceiling (Theorems 2 & 3)

We integrate the cancellation-free TOV hydrostatic structure equations for zero-temperature CO WDs with the relativistic degenerate Fermi–Dirac electron EOS ($P_e=A_{\rm Ch}[x(2x^2-3)\sqrt{1+x^2}+3\,\mathrm{arsinh}\,x]$) plus Salpeter (1961) bcc Coulomb lattice corrections ($u_C=-0.895929\langle Z^{2/3}\rangle_e(e^2/r_e)n_e$, $P_C=u_C/3$; Hamada & Salpeter 1961). Key $50/50$ C/O equilibria:
- Central NSE onset ($\rho_c=1.0\text{--}1.5\times 10^7\,\text{g cm}^{-3}$): $M_b=0.7858\text{--}0.8595\,M_\odot$, $E_{\rm bind}=-0.0909$ to $-0.1150\,\text{foe}$.
- Electron-capture threshold ($\rho_c=2.0\times 10^8\,\text{g cm}^{-3}$, $E_{F,c}=1.9358\,\text{MeV}$): $M_{\rm EC,crit}=1.2169\,M_\odot$, $E_{\rm bind}=-0.3167\,\text{foe}$.
- Carbon ignition near $M_{\rm Ch}$ ($\rho_c=2.0\text{--}5.0\times 10^9\,\text{g cm}^{-3}$): $M_b=1.3500\text{--}1.3707\,M_\odot$, $E_{\rm bind}=-0.4765$ to $-0.5174\,\text{foe}$ ($M_b=1.3608\,M_\odot$, $|E_{\rm bind}|=0.4965\,\text{foe}$ at $\rho_c=3\times 10^9\,\text{g cm}^{-3}$); GR limiting mass at $\rho_c=2\times 10^{10}\,\text{g cm}^{-3}$: $M_{\rm Ch,GR}=1.3819\,M_\odot$ ($|E_{\rm bind}|=0.5471\,\text{foe}$).

From official AME2020 atomic mass excesses (`mass_1.mas20`, Wang et al. 2021), the nuclear energy releases per unit mass for $50/50$ C/O are:
- IMEs: $q_{^{28}\text{Si}}=1.1887$, $q_{^{32}\text{S}}=1.2758$, $q_{\rm IME}=1.2490$ (50% Si / 35% S / 15% Ca), $q_{^{40}\text{Ca}}=1.3874\,\text{foe}/M_\odot$.
- Iron-group nuclei (atomic mass-excess differences, i.e., zero neutrino energy loss): $q_{^{56}\text{Ni}}=1.5629$, $q_{^{58}\text{Ni}}=1.7083$, $q_{^{54}\text{Fe}}=1.7147$, $q_{^{62}\text{Ni}}=1.7814$, and **$q_{^{56}\text{Fe}}=1.7924\,\text{foe}/M_\odot$** (the global minimum mass-excess per nucleon $\Delta/A=-1082.27\,\text{keV/u}$ across all nuclides in AME2020; at $X_C=0.70$, $q_{^{56}\text{Fe}}=1.9060\,\text{foe}/M_\odot$).
- Helium burning: $q_{^4\text{He}\to^{40}\text{Ca}}=2.8345$, $q_{^4\text{He}\to^{56}\text{Ni}}=3.0100\,\text{foe}/M_\odot$.

#### Theorem 2: Nucleosynthetic Hierarchy of $M_{\rm Ch}$ Lower Bounds at $M_{^{56}\text{Ni}}=0.08\,M_\odot$

For complete disruption of $M_b=1.3608\,M_\odot$ ($|E_{\rm bind}|=0.4965\,\text{foe}$) with $M_{^{56}\text{Ni}}=0.08\,M_\odot$ ($f_{\rm Ni}=0.05879$, exact $\mathcal{I}_{1B}(0.05879)=\frac{9}{40\pi}H(0.05879^{1/3})=0.138809$, $\kappa_\gamma=0.025\,\text{cm}^2\,\text{g}^{-1}$), the kinetic energy $E_{\rm kin}=E_{\rm nuc}-|E_{\rm bind}|$ and resulting Theorem 1 lower bounds depend explicitly on the assumed nucleosynthetic composition of the remaining $1.2808\,M_\odot$:

| Nucleosynthetic $E_{\rm kin}$ Assumption ($M_b=1.3608\,M_\odot$, $M_{^{56}\text{Ni}}=0.08\,M_\odot$) | $E_{\rm kin}$ (no EC) [foe] | Thm 1A (mix) [d] | Thm 1B (exact $f_{\rm Ni}$) [d] | Thm 1B ($f_{\rm Ni}\to 0^+$) [d] | $E_{\rm kin}$ ($M_{\rm EC}=0.15$) [foe] | Thm 1C ($M_{\rm EC}=0.15$) [d] |
|---|---:|---:|---:|---:|---:|---:|
| `DDC25`-like fixed $E_{\rm kin}$ | $1.180$ | $33.20$ | **$37.98$** | $38.58$ | $1.180$ | $30.88$ |
| $50/35/15$ Si/S/Ca IME mantle, zero C/O (EC at $q_{^{56}\text{Ni}}$) | $1.228$ | $32.54$ | **$37.22$** | $37.81$ | $1.275$ | $29.71$ |
| $50/35/15$ Si/S/Ca IME mantle, zero C/O (EC at $q_{^{58}\text{Ni}}$, zero $\nu$-loss) | $1.228$ | $32.54$ | **$37.22$** | $37.81$ | $1.297$ | $29.46$ |
| Pure $^{40}\text{Ca}$ mantle (max $N=Z$ IME), zero C/O | $1.405$ | $30.42$ | **$34.80$** | $35.35$ | $1.454$ | $27.83$ |
| All $^{58}\text{Ni}$ outside $^{56}\text{Ni}$ (zero $\nu$-loss, $50/50$ C/O) | $1.817$ | $26.76$ | **$30.61$** | $31.09$ | $1.817$ | $24.89$ |
| Unconditional $^{56}\text{Fe}$ ceiling (zero $\nu$-loss, $50/50$ C/O) | $1.924$ | $26.00$ | **$29.74$** | $30.21$ | $1.924$ | $24.19$ |
| Unconditional $^{56}\text{Fe}$ ceiling (zero $\nu$-loss, $70/30$ C/O) | $2.079$ | $25.02$ | **$28.61$** | $29.07$ | $2.079$ | $23.27$ |

*(Note: $\kappa_\gamma=0.027\,\text{cm}^2\,\text{g}^{-1}$ scales every $t_0$ floor upward by $\sqrt{0.027/0.025}=1.0392$. For $f_{\rm Ni}=0.05879$, the leading 1-term expansion $\frac{9}{20\pi}(1-\frac{1}{5}f_{\rm Ni}^{2/3})=0.138908$ gives $37.24\,\text{d}$ at $1.228\,\text{foe}$ and $37.99\,\text{d}$ at $1.180\,\text{foe}$, within $0.02\,\text{d}$ of the exact closed-form integral $37.22\,\text{d}$ and $37.98\,\text{d}$.)*

This table makes two rigorous conclusions clear: (1) $E_{\rm kin}=1.228\text{--}1.275\,\text{foe}$ is **not** an unconditional maximum—burning to $^{40}\text{Ca}$ raises $E_{\rm kin}$ to $1.405\text{--}1.454\,\text{foe}$, and ignoring neutrino losses while burning to stable iron-group nuclei reaches $1.924\,\text{foe}$ ($50/50$ C/O); and (2) **Theorems 1–2 alone do not exclude $M_{\rm Ch}$ progenitors for 91bg-like events ($t_0\approx 26\text{--}34\,\text{d}$)**, since even the Si/S/Ca Theorem 1C floor ($29.46\text{--}29.71\,\text{d}$) sits inside $26\text{--}34\,\text{d}$. What Theorem 1B+2 rigorously proves is that *without* a central hole/outward mixing and *with* Si/S-dominated IME energetics ($E_{\rm kin}\le 1.228\,\text{foe}$), no spherically symmetric non-increasing density profile can reach $t_0<37.22\,\text{d}$—quantifying Wygoda et al.'s (2019) observation that even an idealized homogeneous $M_{\rm Ch}$ sphere sits near the boundary of low-luminosity observations.

#### Proof of Theorem 3 (Zero-EC Stable $^{58}\text{Ni}$ Ceiling)

In any hydrostatic CO WD with $M_{\rm WD}<M_{\rm EC,crit}=1.2169\,M_\odot$, $\rho(r)<2.0\times 10^8\,\text{g cm}^{-3}$ ($E_F<1.936\,\text{MeV}$) everywhere and weak electron captures during explosive burning are negligible, conserving the neutron excess $\eta\equiv 1-2Y_e$. Primordial CNO metals converted to $^{22}\text{Ne}$ during core He burning supply $\eta_0=\frac{2}{22}X_{22}=\frac{1}{11}X_{22}$ (Timmes, Brown, & Truran 2003), with $X_{22}\approx 0.015\,(Z/Z_\odot)$. Because $^{58}\text{Ni}$ carries $\eta_{58}=\frac{2}{58}=\frac{1}{29}$ and all other neutron-rich NSE species ($^{54}\text{Fe},^{55}\text{Co},^{57}\text{Ni}$) satisfy $\eta_i>0$, exact conservation $\sum_i X_i\eta_i=\eta_0$ enforces
$$X(^{58}\text{Ni})\cdot\frac{1}{29} \;\le\; \frac{1}{11}X_{22} \quad\Longrightarrow\quad \frac{M_{^{58}\text{Ni}}}{M_{\rm NSE}} \;\le\; \frac{29}{11}\,X_{22} = 0.0395\,\left(\frac{X_{22}}{0.015}\right). \quad \square$$
In real NSE, $\sim 50\text{--}60\%$ of the neutron excess partitions into $^{54}\text{Fe}$ and $^{55}\text{Co}$, so sub-$M_{\rm Ch}$ yields sit even lower (e.g., Blondin et al. 2018 `SCH2p0` yields $M_{^{58}\text{Ni}}=1.36\times 10^{-3}\,M_\odot$, $M_{^{54}\text{Fe}}=0.0188\,M_\odot$, $M_{^{56}\text{Ni}}=0.116\,M_\odot$, giving $M_{^{58}\text{Ni}}/M_{\rm NSE}=0.0100$; Gronow et al. 2021 / Blondin et al. 2023 `M1005_1` gives $M_{\rm Ni,stable}=0.020\,M_\odot$ for $M_{^{56}\text{Ni}}=0.576\,M_\odot$). Against this ceiling:
- **SNR 3C 397** (Yamaguchi et al. 2015): *Suzaku* X-ray spectra measure $\text{Ni/Fe}=0.11\text{--}0.24$ by mass, implying $M_{^{58}\text{Ni}}/M_{\rm NSE}\approx(\text{Ni/Fe})/(1+\text{Ni/Fe})\in[0.0991,0.1935]$ ($2.51\text{--}4.89\times$ the solar-$Z$ zero-EC ceiling).
- **SN 2021aefx** (DerKacy et al. 2023): JWST/MIRI modeling suggests $\sim 0.06\,M_\odot$ of stable Ni; for normal $M_{^{56}\text{Ni}}\approx 0.60\text{--}0.65\,M_\odot$ ($M_{\rm NSE}\in[0.66,0.76]\,M_\odot$ allowing up to $0.05\,M_\odot$ of $^{54}\text{Fe}$), $M_{^{58}\text{Ni}}/M_{\rm NSE}\in[0.0789,0.0909]$ ($2.00\text{--}2.30\times$ the solar-$Z$ ceiling). We note the modeling caveat of Blondin et al. (2023) that no single spherically averaged HESMA model reproduces every MIR/optical line of SN 2021aefx simultaneously.
- **SN 2024gy vs. SN 2022xkq** (Kwok et al. 2025/2026): JWST/MIRI finds an integrated stable-Ni luminosity of $\sim 4.1\times 10^{39}\,\text{erg s}^{-1}$ at $+130\,\text{d}$ for normal SN 2024gy ($5\text{--}10\times$ higher than under-luminous SN 2022xkq's $5.4\times 10^{38}\,\text{erg s}^{-1}$) with a compact central stable-Ni core ($v<1500\,\text{km s}^{-1}$), favoring near-$M_{\rm Ch}$ DDT for SN 2024gy while questioning the near-$M_{\rm Ch}$ DDT fit ($M_{^{58}\text{Ni}}\ge 0.06\,M_\odot$) proposed for SN 2022xkq by DerKacy et al. (2024).

---

### 3. Model-Dependent 1D Spherical Lagrangian Hydrodynamics Across Burning Regimes

To evaluate realized ejecta profiles $\rho_0(v)$, $\mathcal{I}$, $E_{\rm kin}$, and $t_0$ beyond variational bounds, we solve 1D spherical Lagrangian hydrodynamics (staggered work-conserving momentum/energy update with von Neumann–Richtmyer artificial viscosity, Newtonian self-gravity, cold relativistic Fermi + Salpeter Coulomb EOS plus thermal ions and radiation, and smooth density-threshold AME2020 burning calibrated to CO detonation NSE/IME/C-burning transitions) to homologous expansion ($t=25\text{--}35\,\text{s}$; total energy error $|E_{\rm err}|\le 0.5\%$, homology residual $\le 2.2\%$, mesh convergence $<0.2\%$ in $t_0$ between $N=150$ and $N=220$). The $\gamma$-ray escape time is evaluated with the spherical-shell Riesz-$2$ kernel $K(u,s)=\frac{1}{2us}\ln\left|\frac{u+s}{u-s}\right|$ (validated to $1.22\times 10^{-3}$ relative error on $\tilde{\rho}_*$).

1. **Sub-$M_{\rm Ch}$ bare CO detonations ($M_{\rm WD}=0.835\text{--}1.221\,M_\odot$, Block 4A):** Supersonic detonation rarefaction flattens the inner density profile ($\mathcal{I}_{\rm mix}=0.1098\text{--}0.1350$, $\mathcal{I}_{\rm str}=0.1540\text{--}0.1640$), so $t_0$ decreases monotonically from $35.53\,\text{d}$ ($M_{^{56}\text{Ni}}=0.079\,M_\odot$) to $32.02\,\text{d}$ ($M_{^{56}\text{Ni}}=0.877\,M_\odot$), while complete burning enforces $v_{\rm rms}\ge 8{,}400\,\text{km s}^{-1}$ ($E_{\rm kin}\ge 0.586\,\text{foe}$).
2. **Sub-$M_{\rm Ch}$ He-shell double detonations ($M_{\rm He}=0.02\text{--}0.08\,M_\odot$, Block 4B) and sensitivity sweeps (Block 4C):** Because $q_{^4\text{He}\to^{40}\text{Ca}}=2.8345\,\text{foe}/M_\odot$ exceeds $q_{\rm CO\to Ni}$ by $1.81\times$, surface He detonation accelerates the outer mantle and strictly lowers $t_0$ at fixed total mass ($30.94\text{--}33.45\,\text{d}$ at $0.860\,M_\odot$; $30.28\text{--}31.45\,\text{d}$ at $1.103\,M_\odot$). Sweeps across $X_C\in[0.30,0.70]$ and $\rho_{\rm NSE}\times[0.6,1.6]$ preserve $dt_0/dM_{^{56}\text{Ni}}<0$ and yield $t_0\le 34.09\,\text{d}$ for all $M_{^{56}\text{Ni}}\ge 0.50\,M_\odot$.
3. **Near-$M_{\rm Ch}$ 3-stage DDT ($\rho_c=2.5\times 10^9\,\text{g cm}^{-3}$, $M_{\rm WD}=1.367\,M_\odot$, $\rho_{\rm tr}=6\times 10^6\to 4.5\times 10^7\,\text{g cm}^{-3}$, Block 4D):** Subsonic deflagration pre-expands the WD and produces a central electron-capture core ($M_{\rm EC}=0.142\,M_\odot$). High/intermediate $\rho_{\rm tr}=1.3\text{--}4.5\times 10^7\,\text{g cm}^{-3}$ produces normal-to-bright SNe Ia ($M_{^{56}\text{Ni}}=0.383\text{--}0.850\,M_\odot$, $E_{\rm kin}=1.152\text{--}1.435\,\text{foe}$, $t_0=44.53\to 35.69\,\text{d}$). Low $\rho_{\rm tr}=6\text{--}8\times 10^6\,\text{g cm}^{-3}$ ($M_{^{56}\text{Ni}}=0.146\text{--}0.180\,M_\odot$) yields $E_{\rm kin}=0.863\text{--}0.943\,\text{foe}$, $\mathcal{I}_{\rm str}=0.2245\text{--}0.2373$, and $t_0=54.29\text{--}58.34\,\text{d}$. A prompt high-$\rho_{\rm tr}=10^8\,\text{g cm}^{-3}$ run yields $M_{^{56}\text{Ni}}=0.985\,M_\odot$, $E_{\rm kin}=1.507\,\text{foe}$, $\mathcal{I}_{\rm str}=0.1386$, $t_0=33.74\,\text{d}$.
4. **Near-$M_{\rm Ch}$ pure deflagrations (no DDT, Block 4E):** Weak flames ($\alpha_{\rm def}=0.025\text{--}0.050$) release $E_{\rm nuc}=0.244\text{--}0.413\,\text{foe}<|E_{\rm bind}|$ and leave bound remnants ($M_{\rm rem}=1.030\text{--}1.054\,M_\odot$); stronger 1D flames ($\alpha_{\rm def}=0.070\text{--}0.150$) unbind the WD with $v_{\rm rms}=2{,}570\text{--}6{,}130\,\text{km s}^{-1}$, below the $8{,}400\,\text{km s}^{-1}$ complete-detonation floor.

---

### 4. Quantitative Benchmark of Our 1D Prescribed-Burning Code Against Published Explosion Models

Because all Tier II verdicts rest on 1D prescribed-burning hydrodynamics, we benchmark our code directly against published multi-isotope 1D and 3D explosion models (reproduced in `verify.py` Block 4G):

| Model Regime & Reference | Published Model Parameters | Our 1D Code Counterpart | Quantitative Agreement & Systematic Differences |
|---|---|---|---|
| **Sub-$M_{\rm Ch}$ bare CO ($0.85, 0.90, 1.00, 1.10\,M_\odot$):** Kushnir, Wygoda, & Sharon (2020, V1D $Z=Z_\odot$); Blondin et al. (2017, `SCH`); Shen et al. (2018, FLASH) | K20 ($Z=Z_\odot$): $M_{^{56}\text{Ni}}=0.121, 0.259, 0.539, 0.792\,M_\odot$; $t_0=34.4, 33.0, 31.3, 30.5\,\text{d}$; slope $-0.0640$ ($Z=0$: $-0.0487$). B17 (`SCH`, no Coulomb EOS): $M_{^{56}\text{Ni}}=0.12, 0.38, 0.70\,M_\odot$, $E_{\rm kin}=0.814, 1.03, 1.30\,\text{foe}$ at $0.90, 1.00, 1.10\,M_\odot$. S18 (50/50): $M_{^{56}\text{Ni}}=0.30, 0.58\,M_\odot$ at $0.90, 1.00\,M_\odot$. | At matched $0.85, 0.90, 1.00, 1.10\,M_\odot$: $M_{^{56}\text{Ni}}=0.098, 0.181, 0.416, 0.690\,M_\odot$; $E_{\rm kin}=0.623, 0.747, 0.999, 1.233\,\text{foe}$; $t_0=35.20, 34.28, 32.85, 32.12\,\text{d}$; slope $-0.0469$. | Our prescribed $\rho_{\rm NSE}=1.15\times 10^7\,\text{g cm}^{-3}$ underproduces $^{56}\text{Ni}$ by $0.02\text{--}0.12\,M_\odot$ relative to resolved-wave networks (K20, S18) and sits close to B17; consequently our $t_0$ is systematically **$+0.80\text{ to }+1.62\,\text{d}$ ($2.3\%\text{--}5.3\%$) higher** (conservative for our luminous sub-$M_{\rm Ch}$ $t_0$ ceiling), while matching the negative logarithmic slope ($-0.0469$ vs. $-0.0487$ to $-0.0640$). |
| **W7 benchmark ($M_{\rm Ch}$):** Nomoto, Thielemann, & Yokoi (1984); Jeffery (1999) | $M=1.38\,M_\odot$, $E_{\rm kin}=1.222\,\text{foe}$ ($v_e=2724\,\text{km s}^{-1}$), $M_{^{56}\text{Ni}}\approx 0.58\,M_\odot$, $t_0=40.74\,\text{d}$ ($\mathcal{I}_{\rm eff}=0.1608$). | 1D DDT $\rho_{\rm tr}=2.0\times 10^7$: $M_{\rm ej}=1.367\,M_\odot$, $E_{\rm kin}=1.249\,\text{foe}$, $M_{^{56}\text{Ni}}=0.530\,M_\odot$, $t_0=41.05\,\text{d}$ ($\mathcal{I}_{\rm str}=0.1700$). | Agreement within **$0.8\%$ in $t_0$**, **$2.2\%$ in $E_{\rm kin}$**, and **$5.7\%$ in $\mathcal{I}$**. |
| **$M_{\rm Ch}$ 1D DDT (`DDC25`–`DDC0`):** Blondin et al. (2013, 2017, 2018); Dessart et al. (2014); Sharon, Kushnir, & Wygoda (2025, Table 2) | $M_{\rm tot}=1.41\,M_\odot$: `DDC25` ($M_{^{56}\text{Ni}}=0.117$, $E=1.18$, $t_0=54.60\,\text{d}$, $\mathcal{I}_{\rm eff}=0.2672$) $\to$ `DDC15` ($0.510$, $1.47$, $39.04\,\text{d}$, $0.1702$) $\to$ `DDC10` ($0.620$, $1.48$, $38.22\,\text{d}$, $0.1642$) $\to$ `DDC0` ($0.860$, $1.56$, $36.87\,\text{d}$, $0.1611$); slope (`DDC25`$\to$`DDC10`) $-0.2139$. | $M_{\rm WD}=1.367\,M_\odot$: $\rho_{\rm tr}=8\times 10^6$ ($0.180$, $0.943$, $54.29\,\text{d}$, $0.2245$) $\to$ $2.5\times 10^7$ ($0.655$, $1.324$, $38.71\,\text{d}$, $0.1603$) $\to$ $4.5\times 10^7$ ($0.850$, $1.435$, $35.69\,\text{d}$, $0.1477$); slope $-0.2736$. | $t_0$ matches `DDC25`–`DDC0` within $\sim 0.3\text{--}2.0\,\text{d}$ across the sequence. However, our code's $E_{\rm kin}$ is $8\text{--}20\%$ lower (due to lower $M_{\rm WD}=1.367$ vs. $1.41\,M_\odot$, higher $\alpha_{\rm def}=0.045$ vs. $0.03$, and prescribed burning), partially offset at low $\rho_{\rm tr}$ by $16\%$ lower $\mathcal{I}_{\rm str}$ ($0.2245$ vs. $0.2672$), making our DDT slope somewhat steeper ($-0.2736$ vs. $-0.2139$). |
| **$M_{\rm Ch}$ 3D DDT (`N100`):** Seitenzahl et al. (2013a) | `N100` ($1.40\,M_\odot$, $\rho_c=2.9\times 10^9$): $M_{^{56}\text{Ni}}=0.604\,M_\odot$, $M_{^{58}\text{Ni}}=0.0690\,M_\odot$ ($M_{\rm EC}\sim 0.15\text{--}0.20\,M_\odot$). | $\rho_{\rm tr}=2.5\times 10^7$: $M_{^{56}\text{Ni}}=0.655\,M_\odot$, $M_{\rm EC}=0.142\,M_\odot$. | Central neutronized core mass agrees closely; 1D cannot capture 3D deflagration plume mixing of stable IGEs. |
| **3D Pure Deflagrations (`N1def`–`N150def`):** Fink et al. (2014, `arXiv:1308.3257`, Table 1) | `N1def`: $M_{\rm ej}=0.084, M_{\rm rem}=1.32, E_{\rm kin}=0.0149\,\text{foe}, v_{\rm rms}=4{,}220\,\text{km s}^{-1}$; `N5def`: $0.372, 1.03, 0.135\,\text{foe}, 6{,}040\,\text{km s}^{-1}$; `N150def`: $1.40, 0.048, 0.698\,\text{foe}, 7{,}080\,\text{km s}^{-1}$. | $\alpha_{\rm def}=0.025\text{--}0.050$: $M_{\rm ej}=0.313\text{--}0.337, M_{\rm rem}=1.054\text{--}1.030, E_{\rm kin}=0.001\text{--}0.010\,\text{foe}, v_{\rm rms}=610\text{--}1{,}720\,\text{km s}^{-1}$; $\alpha_{\rm def}=0.150$: $v_{\rm rms}=6{,}130\,\text{km s}^{-1}$. | Both 1D and 3D stay well below complete-detonation $v_{\rm rms}\ge 8{,}400\text{--}9{,}310\,\text{km s}^{-1}$ and leave bound remnants for weak ignitions. Crucially, **1D fails to model 3D Rayleigh–Taylor buoyant breakout**, trapping hot ash centrally in weak runs and severely underpredicting $E_{\rm kin}$ ($0.010$ vs. $0.135\,\text{foe}$ at $M_{\rm rem}=1.03\,M_\odot$) while overpredicting $t_0$ ($92\text{--}257\,\text{d}$). |

---

### 5. Identity 4 Slope Analysis, 03fg-like Benchmarks, and Direct Engagement with Sharon & Kushnir (2020)

#### Exact Logarithmic-Derivative Decomposition (Identity 4)

From $t_0=\sqrt{\kappa_\gamma M_{\rm ej}\mathcal{I}/(2\bar{q}_{\rm eff})}$ with $\bar{q}_{\rm eff}\equiv E_{\rm kin}/M_{\rm ej}$, the exact differential identity
$$\frac{d\ln t_0}{d\ln M_{^{56}\text{Ni}}} = +\frac{1}{2}\frac{d\ln M_{\rm ej}}{d\ln M_{^{56}\text{Ni}}} - \frac{1}{2}\frac{d\ln\bar{q}_{\rm eff}}{d\ln M_{^{56}\text{Ni}}} + \frac{1}{2}\frac{d\ln\mathcal{I}}{d\ln M_{^{56}\text{Ni}}}$$
shows that a positive slope requires $\frac{d\ln M_{\rm ej}}{d\ln M_{^{56}\text{Ni}}}>\frac{d\ln\bar{q}_{\rm eff}}{d\ln M_{^{56}\text{Ni}}}-\frac{d\ln\mathcal{I}}{d\ln M_{^{56}\text{Ni}}}$. Evaluating all three terms on both our 1D models and published grids (`verify.py` Block 5) explains the universal single-regime anti-correlation:
- **$M_{\rm Ch}$ DDT (fixed $M_{\rm ej}$):** $\Delta\ln M_{\rm ej}=0$, while both $\bar{q}_{\rm eff}$ rises and $\mathcal{I}$ contracts as $^{56}\text{Ni}$ extends to higher velocities: $0.0000-0.1428-0.1308=-0.2736$ (our 1D suite) and $0.0000-0.0679-0.1460=-0.2139$ (published `DDC25`$\to$`DDC10`).
- **Sub-$M_{\rm Ch}$ detonations:** Relativistic degeneracy causes $\rho_c(M_{\rm WD})$ to rise so steeply that a $6.6\times$ increase in $M_{^{56}\text{Ni}}$ ($0.113\to 0.746\,M_\odot$) needs only a $+30\%$ mass increase ($0.860\to 1.120\,M_\odot$), yielding $+\frac{1}{2}\frac{\Delta\ln M_{\rm WD}}{\Delta\ln M_{^{56}\text{Ni}}}=+0.0698$, which is overwhelmed by specific kinetic-energy growth ($-0.1092$) and $\mathcal{I}$ contraction ($-0.0072$), giving $-0.0466$ (bare) and $-0.0249$ ($M_{\rm He}=0.05\,M_\odot$). Published Kushnir et al. (2020) V1D models ($0.85\to 1.10\,M_\odot$) give $-0.0640$ ($Z=Z_\odot$) and $-0.0487$ ($Z=0$).

#### Critical Engagement with Sharon & Kushnir (2020, `arXiv:2008.13612`)

While switching from faint sub-$M_{\rm Ch}$ double detonations ($0.860\,M_\odot$, $M_{\rm He}=0.05\,M_\odot$, $t_0=32.30\,\text{d}$) to luminous near-$M_{\rm Ch}$ DDT ($1.367\,M_\odot$, $t_0=38.71\,\text{d}$) algebraically produces a positive cross-regime slope ($+0.1316-0.0414+0.0123=+0.1025$; or $+0.0644$ from Kushnir et al. 2020 $0.85\,M_\odot$ to `DDC10`), **Sharon & Kushnir (2020, `arXiv:2008.13612`, pp. 2–3) explicitly evaluated this same two-channel hypothesis and judged it unlikely to explain the observed $t_0$–$M_{^{56}\text{Ni}}$ correlation on four concrete grounds**, which we quantify here:

1. **Unpopulated transition gap at $M_{^{56}\text{Ni}}\approx 0.40\text{--}0.55\,M_\odot$:** In the observational sample compiled by Sharon & Kushnir (2020) and Sharon, Kushnir, & Wygoda (2025, Table 1), normal SNe Ia with $M_{^{56}\text{Ni}}\in[0.41,0.55]\,M_\odot$ occupy $t_0=33.1\text{--}37.1\,\text{d}$ (e.g., SN 2005ki $33.1\,\text{d}$, SN 2005el $33.3\,\text{d}$, SN 2006D $33.3\,\text{d}$, SN 2004gs $33.6\,\text{d}$, SN 2008hv $34.3\,\text{d}$, SN 2007af $36.5\,\text{d}$, SN 2004eo $37.1\,\text{d}$). Yet converged $50/50$ C/O sub-$M_{\rm Ch}$ models sit at $t_0=31.3\,\text{d}$ (Kushnir et al. 2020; $32.85\,\text{d}$ in our 1D code, reaching $34.09\,\text{d}$ only at low $X_C=0.30$) while 1D $M_{\rm Ch}$ DDT models sit at $39.0\text{--}41.6\,\text{d}$ (`DDC15`–`DDC17`; $41.05\,\text{d}$ in our 1D code), leaving a **$7.7\,\text{d}$ gap** in published models ($8.19\,\text{d}$ in ours) right where the two channels would have to merge.
2. **Smoothness and tight scatter of the Phillips and $L_{30}/L_p$ relations:** No photometric or spectroscopic break is observed around $M_{^{56}\text{Ni}}\approx 0.5\,M_\odot$, where the Phillips-relation scatter is small (Burns et al. 2018) and the pre-nebular $L_{30}/L_p$–$L_p$ correlation is continuous (Sharon, Kushnir, & Wygoda 2025); stitching two distinct progenitor channels without creating a step or inflated scatter requires fine-tuning.
3. **Asymmetric / double-peaked nebular profiles in faint SNe Ia:** Many low-luminosity SNe Ia show shifted or double-peaked nebular $^{56}\text{Co}$/Fe emission profiles (Dong et al. 2015, 2018; Vallely et al. 2020), challenging centrally symmetric 1D sub-$M_{\rm Ch}$ detonations (though 2025–2026 observations of SNR 0509-67.5 [Das et al. 2025] and 91bg-like SN 2022an [Chen et al. 2026] provide strong direct evidence that at least some sub-$M_{\rm Ch}$ / 91bg-like SNe Ia arise from He-shell double detonations, whose 3D/off-center or companion-influenced geometries remain under active investigation).
4. **Nebular Ni/Fe ratios in luminous SNe Ia (Flörs et al. 2020 vs. JWST MIRI):** Sharon & Kushnir (2020) point to Flörs et al. (2020, `arXiv:1909.11055`), who inferred sub-$M_{\rm Ch}$ Ni/Fe ratios for $85\%$ of 58 normal SNe Ia and near-$M_{\rm Ch}$ ratios for only $11\%$. Pairing Theorem 3 with our $t_0$ diagnostics makes this tension sharp and testable: while JWST MIRI detections of high stable Ni in SN 2021aefx (DerKacy et al. 2023) and SN 2024gy (Kwok et al. 2025/2026) and X-ray data for SNR 3C 397 (Yamaguchi et al. 2015) confirm that near-$M_{\rm Ch}$ high-density burning occurs in *some* normal/luminous SNe Ia, if the $\sim 85\%$ majority of luminous normal SNe Ia truly combine low stable $^{58}\text{Ni}$ ($M_{^{58}\text{Ni}}/M_{\rm NSE}\le 0.04$) with high $t_0\approx 36\text{--}44\,\text{d}$, they would fall squarely into our **low-$^{58}\text{Ni}$, high-$t_0$ tension quadrant**. That outcome would rule out both standard $50/50$ C/O sub-$M_{\rm Ch}$ detonations and a luminous-$M_{\rm Ch}$ split, pointing instead toward alternatives left open by Sharon & Kushnir (2020, 2025): heavier (O/Ne-enriched) initial WD compositions at $M_{\rm WD}\gtrsim 1.1\,M_\odot$ (lowering $\bar{q}_{\rm eff}$), extra low-density unburned merger/companion ejecta ($\Delta M_{\rm unburned}\ge 0.256\,M_\odot$ at fixed $E_{\rm kin},\mathcal{I}$), or direct WD collisions.

#### 03fg-like Benchmarks at $M_{\rm Ch,GR}=1.3819\,M_\odot$

Sharon & Kushnir (2024, `arXiv:2407.07417`) measure $t_0=48\text{--}58\,\text{d}$ (`45--60 d`) and $M_{^{56}\text{Ni}}=0.72\text{--}1.39\,M_\odot$ across eight 03fg-like events (including SN 2012dn at $M_{^{56}\text{Ni}}=0.72\,M_\odot, t_0=57\pm 4\,\text{d}$ and SN 2009dc at $1.39\,M_\odot, 56\pm 3\,\text{d}$). Evaluating $t_0$ at $M_{\rm Ch,GR}=1.3819\,M_\odot$ ($|E_{\rm bind}|=0.5471\,\text{foe}$) and $M_{^{56}\text{Ni}}=1.00\,M_\odot$ ($f_{\rm Ni}=0.7237$, $E_{\rm kin,min}=1.016\,\text{foe}$ for $50/50$ C/O, $0.902\,\text{foe}$ for $30/70$ C/O):
- **Theorem 1A lower bound (only a lower bound):** $t_0\ge 36.34\,\text{d}$ (at $E_{\rm kin}=1.016\,\text{foe}$).
- **Model-/profile-dependent benchmarks (NOT theorem upper bounds):**
  - Prompt 1D $M_{\rm Ch}$ DDT hydro ($\rho_{\rm tr}=10^8\,\text{g cm}^{-3}$, $M_{^{56}\text{Ni}}=0.985\,M_\odot$, $E_{\rm kin}=1.507\,\text{foe}$, $\mathcal{I}=0.1386$): **$33.74\,\text{d}$**.
  - Assumed hydrodynamic parameters ($E_{\rm kin}=1.45\,\text{foe}$, $\mathcal{I}=0.150$): **$36.16\,\text{d}$**.
  - Assumed zero-IME burning ($E_{\rm kin}=1.016\,\text{foe}$) with hydrodynamic $\mathcal{I}=0.150$: **$43.21\,\text{d}$**.
  - Assumed zero-IME burning with an exponential profile (closed-form $\Phi_{\rm exp}(x)=\frac{3}{4\pi x}[(1+x)e^{-x}\mathrm{Ei}(x)+(1-x)e^x E_1(x)]$, $\mathcal{I}_{\rm exp,inner}(0.7237)=0.201836$): **$50.12\,\text{d}$** ($50/50$ C/O) and **$53.18\,\text{d}$** ($30/70$ C/O)—**both inside the observed $45\text{--}60\,\text{d}$ range**.
  - Monotone core–halo profile ($w=[0.75,0.25]$, $R_1/R_2=0.15$): **$110.23\,\text{d}$**.

Therefore, **we withdraw the claim that $t_0\in[45,60]\,\text{d}$ strictly requires super-$M_{\rm Ch}$ ejecta**: standard prompt $M_{\rm Ch}$ detonations ($33.7\text{--}36.2\,\text{d}$) are strongly inconsistent with $45\text{--}60\,\text{d}$, but achieving $t_0\approx 50\,\text{d}$ at $M_{\rm Ch}$ is mathematically compatible with Theorem 1 under zero-IME exponential or tamped/decelerated ejecta profiles; strict super-$M_{\rm Ch}$ mass requirements follow only when $M_{^{56}\text{Ni}}$ (plus observed IME/C/O mass) exceeds $M_{\rm Ch,GR}=1.382\,M_\odot$ under pure radioactive powering.

---

### 6. Synthesis: Separation of Theorem-Level vs. Model-Dependent Regime Classifications

| Observed Diversity Contrast | Verdict & Evidence Tier | Physical Basis & Explicit Caveats |
|---|---|---|
| **High-$^{58}\text{Ni}$ near-solar-$Z$ objects (SNR 3C 397, SN 2021aefx, SN 2024gy) vs. low-$^{58}\text{Ni}$ sub-$M_{\rm Ch}$ ejecta** | **Theorem-level separation (Tier I, Thm 3)** — requires high-density burning above $M_{\rm EC,crit}=1.217\,M_\odot$ (unless $Z\gtrsim 2\text{--}5\,Z_\odot$ or non-hydrostatic shock compression) | Exact charge/baryon conservation bounds hydrostatic $M_{\rm WD}<1.217\,M_\odot$ to $M_{^{58}\text{Ni}}/M_{\rm NSE}\le 0.0395\,(X_{22}/0.015)$, exceeded by $2.5\text{--}4.9\times$ in SNR 3C 397 and $2.0\text{--}2.3\times$ in DerKacy+2023 SN 2021aefx models (noting Blondin+2023 spectral-modeling caveats). |
| **SNR 0509-67.5 double `[Ca XV]` shells & SN 2022an persistent $1.3\text{--}1.5\times 10^4\,\text{km s}^{-1}$ He I vs. core-ignited $M_{\rm Ch}$ DDT** | **Direct observational/structural fingerprint** of surface He-shell double detonation | Outer Ca-rich / unburned high-$v$ He layer exterior to S is a hallmark of surface He detonation (Das et al. 2025; Chen et al. 2026), not core-ignited $M_{\rm Ch}$ DDT (late-time He I NLTE modeling remains open). |
| **91bg-like ($M_{^{56}\text{Ni}}\approx 0.05\text{--}0.15\,M_\odot$, $t_0\approx 26\text{--}34\,\text{d}$) vs. near-$M_{\rm Ch}$ DDT** | **Model-dependent hydrodynamic exclusion (Tier II)** — NOT excluded by Theorems 1–2 alone | Thm 1C floor ($29.46\text{--}29.71\,\text{d}$ for Si/S/Ca; $27.83\,\text{d}$ for $^{40}\text{Ca}$; $24.19\,\text{d}$ for $^{56}\text{Fe}$) lies inside $26\text{--}34\,\text{d}$ (while Thm 1B requires $t_0\ge 37.22\,\text{d}$ only for no-hole Si/S/Ca energetics). Exclusion rests on 1D DDT hydro ($t_0=54.3\text{--}58.3\,\text{d}$ in our code; $54.6\,\text{d}$ in `DDC25`, as already argued by Wygoda et al. 2019). |
| **Type Iax / 2002cx-like ($v_{\rm ej}\approx 2\text{--}7\times 10^3\,\text{km s}^{-1}$, $E_{\rm kin}\approx 0.01\text{--}0.3\,\text{foe}$) vs. complete CO detonations** | **Model-dependent hydrodynamic separation (Tier II)** — favors pure subsonic deflagration / bound remnant | Complete CO detonations burn $\sim 0.46\,M_\odot$ of IMEs and give $v_{\rm rms}\ge 8{,}400\,\text{km s}^{-1}$ (ours) / $9{,}310\,\text{km s}^{-1}$ (Blondin+2017 `SCH1p5`), whereas pure deflagrations give $v_{\rm rms}\le 6{,}130\,\text{km s}^{-1}$ (1D) and $4{,}220\text{--}7{,}080\,\text{km s}^{-1}$ (3D Fink et al. 2014) with bound remnants for weak ignitions. |
| **03fg-like ($t_0\approx 45\text{--}60\,\text{d}$, $M_{^{56}\text{Ni}}=0.72\text{--}1.39\,M_\odot$) vs. prompt $M_{\rm Ch}$ detonations** | **Model-/profile-dependent tension (Tier II); super-$M_{\rm Ch}$ strictly required ONLY if $M_{^{56}\text{Ni}} + M_{\rm other} > 1.382\,M_\odot$** | Theorem 1 yields no upper bound on $t_0$. Prompt 1D $M_{\rm Ch}$ DDT gives $33.74\,\text{d}$ ($36.16\,\text{d}$ at $E=1.45,\mathcal{I}=0.150$; $43.21\,\text{d}$ at zero-IME $\mathcal{I}=0.150$), but a zero-IME exponential profile at $M_{\rm Ch,GR}$ reaches **$50.12\,\text{d}$** ($50/50$ C/O) and **$53.18\,\text{d}$** ($30/70$ C/O)—inside $45\text{--}60\,\text{d}$. |
| **Positive population $t_0$–$M_{^{56}\text{Ni}}$ slope ($30\to 45\,\text{d}$ across $M_{^{56}\text{Ni}}=0.1\to 0.8\,M_\odot$)** | **Open problem (Tier II + SK2020 critique)** — negative within every single hydrostatic regime; two-channel split faces strong empirical tensions | Single-regime slopes are negative in both our 1D code and published grids (sub-$M_{\rm Ch}$: $-0.047$ to $-0.064$; He double-det: $-0.025$; $M_{\rm Ch}$ DDT: $-0.214$ to $-0.274$). A faint-sub-$M_{\rm Ch}$ / luminous-$M_{\rm Ch}$ split yields $+0.064\text{ to }+0.103$ overall, but leaves a $7.7\text{--}8.2\,\text{d}$ gap at $M_{^{56}\text{Ni}}\approx 0.5\,M_\odot$ and faces all four Sharon & Kushnir (2020) objections. |
| **Falsifiable joint diagnostic: luminous ($M_{^{56}\text{Ni}}\approx 0.6\,M_\odot$) events with BOTH $t_0\ge 40\,\text{d}$ AND $M_{^{58}\text{Ni}}/M_{\rm NSE}\le 0.03$** | **Hybrid tension quadrant (Tier I Thm 3 + Tier II sub-$M_{\rm Ch}$ hydro)** | Violates Thm 3 for near-$M_{\rm Ch}$ EC and our/K20 $50/50$ C/O sub-$M_{\rm Ch}$ hydro ceiling ($30.5\text{--}32.9\,\text{d}$); requires $\Delta M_{\rm unburned}\ge 0.256\,M_\odot$ at fixed $(E_{\rm kin},\mathcal{I})$, or heavier initial WD composition / collision geometry. |

## Verification

`verify.py` is a self-contained Python 3 script (`numpy` and `scipy` only, no network calls, runtime $34.4\text{--}46.1\,\text{s}$) that verifies every theorem, analytical proof step, counterexample, 1D hydrodynamic run, and published-model comparison in this submission:
- **Block 1:** Official AME2020 nuclear energy releases ($^{28}\text{Si}$, $^{32}\text{S}$, $^{40}\text{Ca}$, $^{54}\text{Fe}$, $^{56}\text{Fe}$, $^{56}\text{Ni}$, $^{58}\text{Ni}$, $^{62}\text{Ni}$, $^{4}\text{He}$) and Theorem 3 ceiling vs. SNR 3C 397 and SN 2021aefx.
- **Block 2:** Cancellation-free TOV + Salpeter-Coulomb CO WD structure ($M_{\rm EC,crit}=1.2169\,M_\odot$, $M_{\rm Ch,GR}=1.3819\,M_\odot$).
- **Block 3:** Theorem 1A ($\Phi_*(u)$ max error $3.33\times 10^{-16}$; 500 random 3D clumpy mixtures), Theorem 1B exact finite-$f_{\rm Ni}$ proof ($H(a)$ max error $2.22\times 10^{-15}$; analytic domain $f\le 1/4$ and exact $f_*=0.3084$, $f_{\rm tang}=0.3268$; 250 random Choquet monotone profiles; large-$f_{\rm Ni}$ two-sphere counterexample at $f_{\rm Ni}=0.80$), Theorem 1C (160 random monotone profiles), explicit monotone core–halo divergence ($110.23\,\text{d}$ at $M_{\rm Ch,GR}$ proving no upper bound), and the complete Theorem 2 nucleosynthetic hierarchy table.
- **Block 4 (4A–4G):** 1D spherical Lagrangian hydrodynamic suites (sub-$M_{\rm Ch}$ bare, He-shell double detonations, C/O & $\rho_{\rm NSE}$ sweeps, 3-stage $M_{\rm Ch}$ DDT, pure deflagrations, mesh convergence) plus Block 4G quantitative benchmarks against Kushnir et al. (2020), Blondin et al. (2013, 2017, 2018), Shen et al. (2018), Jeffery (1999) / W7, Seitenzahl et al. (2013a), and Fink et al. (2014).
- **Block 5:** Identity 4 exact decomposition on both 1D hydro and published grids, 03fg-like benchmarks including exact closed-form exponential $\Phi_{\rm exp}(x)$ ($50.12\,\text{d}$ and $53.18\,\text{d}$), Sharon & Kushnir (2020, 2025) transition-region gap ($7.7\,\text{d}$ published, $8.19\,\text{d}$ ours), and the hybrid tension-quadrant mass-excess bound.

Verbatim output of `python3 verify.py`:

```text
====================================================================================
PC-000997 VERIFICATION SUITE (REV 1): THERMONUCLEAR SUPERNOVA EXPLOSION REGIMES
====================================================================================

[BLOCK 1] AME2020 Nuclear Energetics & Zero-EC Charge-Conservation Bound (Theorem 3)
  X_C=0.30: q_Ni56=1.4493, q_Si=1.0751, q_IME=1.1354, q_Ca40=1.2738, q_58Ni=1.5947, q_56Fe=1.6788 foe/Msun
  X_C=0.50: q_Ni56=1.5629, q_Si=1.1887, q_IME=1.2490, q_Ca40=1.3874, q_58Ni=1.7083, q_56Fe=1.7924 foe/Msun
  X_C=0.70: q_Ni56=1.6765, q_Si=1.3023, q_IME=1.3626, q_Ca40=1.5010, q_58Ni=1.8219, q_56Fe=1.9060 foe/Msun
  4He     : q(He->Ca40)=2.8345, q(He->Ni56)=3.0100 foe/Msun
  Stable IGE (X_C=0.50, zero nu-loss): q_54Fe=1.7147, q_58Ni=1.7083, q_56Fe=1.7924, q_62Ni=1.7814 foe/Msun
  Zero-EC ceiling (Theorem 3): M_58Ni/M_NSE <= (29/11)*X_22Ne = 0.0395 at X_22Ne=0.015 (Z=Z_sun)
  SNR 3C 397 (Yamaguchi+2015, Ni/Fe in [0.11, 0.24]): M_58Ni/M_NSE in [0.0991, 0.1935] -> 2.51-4.89x solar-Z zero-EC ceiling
  SN 2021aefx (DerKacy+2023, M_58Ni~0.06, M_NSE in [0.66, 0.76] Msun): M_58Ni/M_NSE in [0.0789, 0.0909] -> requires Z >= 2.00-2.30 Z_sun without EC

[BLOCK 2] TOV + Salpeter-Coulomb CO White Dwarf Structure (X_C=0.50)
  rho_c (g/cm3) M_b (Msun) R (1e8 cm) E_bind (foe) E_F,c (MeV)
       1.00e+07     0.7858     6.9227      -0.0909      0.5079
       1.50e+07     0.8595     6.3858      -0.1150      0.6201
       2.00e+07     0.9098     6.0226      -0.1339      0.7116
       3.00e+07     0.9771     5.5355      -0.1629      0.8592
       5.00e+07     1.0544     4.9624      -0.2025      1.0806
       1.00e+08     1.1445     4.2547      -0.2593      1.4557
       2.00e+08     1.2169     3.6244      -0.3167      1.9358
       5.00e+08     1.2873     2.9028      -0.3881      2.7765
       1.00e+09     1.3243     2.4354      -0.4358      3.6125
       2.00e+09     1.3500     2.0302      -0.4765      4.6694
       3.00e+09     1.3608     1.8199      -0.4965      5.4123
       5.00e+09     1.3707     1.5810      -0.5174      6.5043
       1.00e+10     1.3787     1.2997      -0.5376      8.3190
       2.00e+10     1.3819     1.0629      -0.5471     10.6072
  Verified: M_EC,crit (rho_c=2e8) = 1.2169 Msun (E_F=1.9358 MeV); M_Ch,GR (rho_c=2e10) = 1.3819 Msun

[BLOCK 3] Exact 3D Potential-Theoretic Riesz-2 Variational Theorems (Theorems 1A, 1B, 1C, 2)
  Thm 1A: Phi_*(u) closed-form vs quadrature max abs error (u in [0, 8]): 3.33e-16
  Exact benchmarks: I_min(Riesz*)=0.106103 (1/3pi), I_unif=0.107430 (27/80pi), I_Gauss=0.119366 (3/8pi), I_exp=0.159155 (1/2pi), Phi(0)_min=0.143239 (9/20pi)
  Discrete spherical-shell Riesz-2 kernel check (Riesz*, N=180): 0.105974 (rel err 1.22e-03)
  Thm 1A (500 random 3D asymmetric clumpy ejecta): min I_mix = 0.119140 >= 0.106103
  Thm 1B (exact finite-f_Ni): H(a) closed vs quad max err=2.22e-15; analytic domain f<=1/4 (dPsi/dwA>=+0.0972, L_1/4(1) gap=+0.005811); exact proof thresholds f_*=0.3084, f_tang=0.3268
  Thm 1B verified across 250 random monotone profiles for f_Ni <= 0.308; at f_Ni=0.80, 2-sphere (0.113863) < uniform (0.113934), showing uniform optimality ends at large f_Ni.
  Thm 1C central-hole bound (1-f_ec)(4-f_ec)/(12 pi) verified across 160 random monotone profiles.
  No upper bound from Thm 1: monotone core+halo (w=[0.75,0.25], R_ratio=0.15) at M_Ch,GR, M_Ni=1.00: I_inner=0.9763, t0=110.23 d (diverges as R_ratio -> 0)

  Theorem 2 M_Ch floors at M_b=1.3608 Msun (|E_bind|=0.4965 foe), M_Ni=0.08 Msun (f_Ni=0.05879, kappa=0.025):
    Exact I_1B(f_Ni=0.05879) = 0.138809 (vs f->0 limit Phi(0)=0.143239; 1-term O(f^2/3)=0.138908)
    Nucleosynthetic E_kin assumption               E_noEC 1A(mix) 1B(fin) 1B(f->0) E_EC15 1C(EC15)
    DDC25-like fixed E_kin=1.180 foe                1.180   33.20   37.98    38.58  1.180    30.88
    Si/S/Ca IME (50/35/15), zero CO, EC at q_Ni     1.228   32.54   37.22    37.81  1.275    29.71
    Si/S/Ca IME (50/35/15), zero CO, EC at q_58Ni   1.228   32.54   37.22    37.81  1.297    29.46
    Pure 40Ca mantle (max N=Z IME), zero CO         1.405   30.42   34.80    35.35  1.454    27.83
    All 58Ni (stable IGE, zero nu-loss, 50/50)      1.817   26.76   30.61    31.09  1.817    24.89
    Absolute 56Fe ceiling (zero nu-loss, 50/50)     1.924   26.00   29.74    30.21  1.924    24.19
    Absolute 56Fe ceiling (zero nu-loss, 70/30)     2.079   25.02   28.61    29.07  2.079    23.27
    (Check 1-term O(f^2/3) approximation: 37.24 d at E=1.228 foe, 37.99 d at E=1.180 foe)

[BLOCK 4A] Model-Dependent 1D Hydro: Sub-M_Ch Bare CO WD Detonations (X_C=0.50, N=150)
      rho_c   M_WD   M_Ni  M_IME  E_kin  v_rms  I_str  I_mix  t0_str  t0_mix    E_err  homol
   1.30e+07  0.835  0.079  0.460  0.586   8.40 0.1604 0.1098   35.53   29.41 -1.7e-03  0.022
   1.50e+07  0.860  0.113  0.475  0.649   8.71 0.1622 0.1105   35.01   28.89 -1.8e-03  0.022
   1.80e+07  0.893  0.167  0.482  0.729   9.06 0.1636 0.1114   34.41   28.40 -1.9e-03  0.021
   2.50e+07  0.949  0.286  0.464  0.870   9.61 0.1640 0.1138   33.51   27.91 -2.0e-03  0.019
   3.50e+07  1.003  0.424  0.421  1.006  10.04 0.1627 0.1168   32.82   27.80 -2.2e-03  0.017
   5.00e+07  1.056  0.569  0.364  1.134  10.39 0.1607 0.1204   32.36   28.01 -2.3e-03  0.015
   8.00e+07  1.120  0.746  0.288  1.275  10.70 0.1579 0.1255   32.06   28.59 -2.6e-03  0.013
   1.20e+08  1.168  0.877  0.228  1.372  10.87 0.1557 0.1298   32.02   29.23 -2.9e-03  0.011
   2.00e+08  1.221  1.014  0.165  1.465  10.99 0.1540 0.1350   32.20   30.15 -3.4e-03  0.009

[BLOCK 4B] Model-Dependent 1D Hydro: Sub-M_Ch Double Detonations WITH Surface He Shells (N=140)
   M_tot  M_He     mode   M_Ni  E_kin  I_str  t0_str  t0_mix
   0.860  0.00     bare  0.113  0.649 0.1621   35.00   28.89
   0.860  0.02  Ca_half  0.113  0.678 0.1547   33.45   28.15
   0.860  0.05  Ca_half  0.113  0.721 0.1534   32.30   27.40
   0.860  0.05    Ni_20  0.124  0.767 0.1499   30.94   26.89
   0.860  0.08  Ca_half  0.115  0.765 0.1537   31.37   26.60
   1.003  0.00     bare  0.424  1.006 0.1627   32.82   27.80
   1.003  0.02  Ca_half  0.424  1.035 0.1568   31.77   27.10
   1.003  0.05  Ca_half  0.424  1.076 0.1548   30.95   26.50
   1.003  0.05    Ni_20  0.434  1.121 0.1562   30.46   26.19
   1.003  0.08  Ca_half  0.424  1.116 0.1542   30.33   26.02
   1.103  0.00     bare  0.698  1.238 0.1586   32.11   28.39
   1.103  0.02  Ca_half  0.698  1.264 0.1553   31.45   27.85
   1.103  0.05  Ca_half  0.698  1.307 0.1541   30.81   27.33
   1.103  0.05    Ni_20  0.708  1.351 0.1555   30.44   27.09
   1.103  0.08  Ca_half  0.698  1.342 0.1528   30.28   26.92

[BLOCK 4C] Model-Dependent 1D Hydro: Sub-M_Ch Sensitivity to C/O Ratio & rho_NSE
              case   M_WD   M_Ni  E_kin  I_str  t0_str
          X_C=0.30  0.891  0.166  0.655 0.1635   36.24
          X_C=0.30  1.040  0.526  0.994 0.1614   34.09
          X_C=0.30  1.146  0.820  1.209 0.1569   33.60
          X_C=0.70  0.894  0.167  0.803 0.1635   32.82
          X_C=0.70  1.042  0.528  1.202 0.1611   31.05
          X_C=0.70  1.149  0.821  1.454 0.1562   30.63
      rho_NSE x0.6  0.893  0.331  0.780 0.1504   31.90
      rho_NSE x0.6  1.041  0.685  1.147 0.1492   30.54
      rho_NSE x0.6  1.147  0.933  1.366 0.1482   30.75
      rho_NSE x1.6  0.893  0.060  0.696 0.1750   36.43
      rho_NSE x1.6  1.041  0.357  1.045 0.1753   34.69
      rho_NSE x1.6  1.147  0.685  1.289 0.1671   33.61

[BLOCK 4D] Model-Dependent 1D Hydro: M_Ch 3-Stage DDT (rho_c=2.5e9, M_WD=1.367 Msun, N=180)
     rho_tr   M_ej   M_Ni   M_EC  M_IME  E_kin  v_rms  I_str  t0_str  t0_mix    E_err
   6.00e+06  1.367  0.146  0.142  0.561  0.863   7.97 0.2373   58.34   44.90 +5.0e-03
   8.00e+06  1.367  0.180  0.142  0.610  0.943   8.33 0.2245   54.29   43.18 +4.6e-03
   1.00e+07  1.367  0.262  0.142  0.628  1.050   8.79 0.2029   48.90   41.16 +4.0e-03
   1.30e+07  1.367  0.383  0.142  0.583  1.152   9.20 0.1845   44.53   39.43 +3.6e-03
   2.00e+07  1.367  0.530  0.142  0.498  1.249   9.58 0.1700   41.05   37.92 +3.2e-03
   2.50e+07  1.367  0.655  0.142  0.418  1.324   9.87 0.1603   38.71   36.87 +2.9e-03
   3.20e+07  1.367  0.679  0.142  0.402  1.338   9.92 0.1587   38.31   36.69 +2.8e-03
   4.50e+07  1.367  0.850  0.142  0.285  1.435  10.27 0.1477   35.69   35.45 +2.1e-03

[BLOCK 4E] Model-Dependent 1D Hydro: M_Ch Pure Deflagrations (No DDT, N=150)
  alpha_def   M_ej  M_rem   M_Ni  E_nuc  E_kin  v_rms  t0_str
      0.025  0.313  1.054  0.077  0.244  0.001   0.61  257.05
      0.050  0.337  1.030  0.118  0.413  0.010   1.72   92.05
      0.070  1.367  0.000  0.163  0.562  0.090   2.57  127.67
      0.100  1.367  0.000  0.215  0.740  0.257   4.35   74.29
      0.150  1.367  0.000  0.301  1.005  0.510   6.13   51.72

[BLOCK 4F] Hydrodynamic Mesh-Resolution Convergence Check
  Sub-Ch (rho_c=3.5e7) N=100: M_Ni=0.4237, E_kin=1.0051, t0_str=32.74 d
  Sub-Ch (rho_c=3.5e7) N=150: M_Ni=0.4237, E_kin=1.0059, t0_str=32.82 d
  Sub-Ch (rho_c=3.5e7) N=220: M_Ni=0.4237, E_kin=1.0065, t0_str=32.85 d

[BLOCK 4G] Quantitative Comparison of 1D Hydro Code vs. Published Explosion Models
  Sub-M_Ch bare CO (50/50) vs. Kushnir+2020 (V1D), Blondin+2017 (SCH), Shen+2018 (FLASH):
     M_WD Ours_Ni Ours_E Ours_t0 | K20Z1_Ni K20Z1_t0    dt0 | B17_Ni B17_E | S18_Ni
     0.85   0.098  0.623   35.20 |    0.121    34.40  +0.80 |      -     - |      -
     0.90   0.181  0.747   34.28 |    0.259    33.00  +1.28 |   0.12  0.81 |   0.30
     1.00   0.416  0.999   32.85 |    0.539    31.30  +1.55 |   0.38  1.03 |   0.58
     1.10   0.690  1.233   32.12 |    0.792    30.50  +1.62 |   0.70  1.30 |      -
  M_Ch W7 benchmark (Nomoto+1984; Jeffery 1999): M=1.38, E=1.222 foe, t0=40.74 d -> I_eff=0.1608 (vs our DDT rho_tr=2.0e7: M=1.367, E=1.249 foe, t0=41.05 d, I=0.1700)
  M_Ch DDT vs. Blondin+2013/2017 & Sharon+2025 (DDC series, M_tot=1.41 Msun):
    DDC25 (pub): M_Ni=0.117, E=1.18, t0=54.60 d, I_eff=0.2672 | Ours(rtr=8.0e+06): M_Ni=0.180, E=0.943, t0=54.29 d, I=0.2245
    DDC20 (pub): M_Ni=0.300, E=1.38, t0=44.33 d, I_eff=0.2060 | Ours(rtr=1.3e+07): M_Ni=0.383, E=1.152, t0=44.53 d, I=0.1845
    DDC15 (pub): M_Ni=0.510, E=1.47, t0=39.04 d, I_eff=0.1702 | Ours(rtr=2.0e+07): M_Ni=0.530, E=1.249, t0=41.05 d, I=0.1700
    DDC10 (pub): M_Ni=0.620, E=1.48, t0=38.22 d, I_eff=0.1642 | Ours(rtr=2.5e+07): M_Ni=0.655, E=1.324, t0=38.71 d, I=0.1603
    DDC0  (pub): M_Ni=0.860, E=1.56, t0=36.87 d, I_eff=0.1611 | Ours(rtr=4.5e+07): M_Ni=0.850, E=1.435, t0=35.69 d, I=0.1477
  3D Pure Deflagrations (Fink+2014, arXiv:1308.3257 Table 1) vs. 1D Complete Detonation Floor:
    N1def  : M_ej=0.084, M_rem=1.320, M_Ni=0.0345, E_kin=0.0149 foe, v_rms=4.22e8 cm/s
    N5def  : M_ej=0.372, M_rem=1.030, M_Ni=0.1580, E_kin=0.1350 foe, v_rms=6.04e8 cm/s
    N100def: M_ej=1.310, M_rem=0.090, M_Ni=0.3550, E_kin=0.6110 foe, v_rms=6.85e8 cm/s
    N150def: M_ej=1.400, M_rem=0.048, M_Ni=0.3780, E_kin=0.6980 foe, v_rms=7.08e8 cm/s
    Blondin+2017 SCH1p5 (M=0.88, E=0.759 foe): v_rms=9.31e8 cm/s (vs our 0.835 Msun: 8.40e8 cm/s)

[BLOCK 5] Identity 4 Decomposition (1D Hydro & Published Grids), 03fg-like Benchmarks, & SK2020 Diagnostics
  1D Sub-Ch bare (0.86->1.12 Msun)      : +0.5dlnM=+0.0698, -0.5dlnq=-0.1092, +0.5dlnI=-0.0072 => slope=-0.0466
  1D Sub-Ch He=0.05 (0.86->1.12 Msun)   : +0.5dlnM=+0.0697, -0.5dlnq=-0.0955, +0.5dlnI=+0.0009 => slope=-0.0249
  1D M_Ch DDT (M_Ni 0.15->0.66 Msun)    : +0.5dlnM=+0.0000, -0.5dlnq=-0.1428, +0.5dlnI=-0.1308 => slope=-0.2736
  1D CROSS-REGIME (91bg Sub-Ch->DDT)    : +0.5dlnM=+0.1316, -0.5dlnq=-0.0414, +0.5dlnI=+0.0123 => slope=+0.1025
  Published DDC25->DDC10 (Blondin/SK25) : +0.5dlnM=+0.0000, -0.5dlnq=-0.0679, +0.5dlnI=-0.1460 => slope=-0.2139
  Published Sub-Ch (0.85->1.10 Msun) slopes: K20(Z=Zsun)=-0.0640, K20(Z=0)=-0.0487, Ours=-0.0469
  Published cross-regime (K20 0.85 Msun -> DDC10): dln t0/dln M_Ni = +0.0644

  03fg-like M_Ch,GR=1.3819 Msun benchmarks at M_Ni=1.00 Msun (f_Ni=0.7237, |E_bind|=0.5471 foe):
    Thm 1A lower bound (only a lower bound, E_min=1.016 foe): t0 >= 36.34 d
    Prompt 1D M_Ch DDT hydro (rho_tr=1e8): M_Ni=0.985, E_kin=1.507, I=0.1386, t0=33.74 d
    Model/profile benchmarks (NOT theorem upper bounds; observed 03fg-like t0 = 48-58 d in Sharon+2024):
      Hydro (E=1.45, I=0.150): 36.16 d | Zero-IME hydro-I (E=1.016, I=0.150): 43.21 d
      Zero-IME exponential (exact I_exp=0.201836): 50.12 d (50/50 C/O), 53.18 d (30/70 C/O) -- BOTH INSIDE 45-60 d!

  Sharon & Kushnir (2020, 2025) transition-region gap at M_Ni ~ 0.4-0.55 Msun:
    Observed normal cluster (Sharon+2025 Table 1): t0 = 33.1-37.1 d
    Published models: K20 sCh (31.3 d) vs. DDC15-17 (39.0-41.6 d) -> gap = 7.7 d
    Our 1D models:    sCh 1.0 Msun (32.85 d) vs. DDT rtr=2e7 (41.05 d) -> gap = 8.19 d

  Hybrid tension quadrant (Thm 3 + 1D sub-M_Ch hydro; M_Ni=0.607 Msun, low 58Ni + t0=40 d):
    Bare 50/50 sub-M_Ch gives M_WD=1.070 Msun, t0=32.28 d -> at fixed (E_kin, I) requires M_ej >= 1.326 Msun (Delta M_unburned >= 0.256 Msun)

====================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 46.1 s.
====================================================================================
```

## Sources

1. Hillebrandt, W., & Niemeyer, J. C. (2000), *Type Ia Supernova Explosion Models*, ARAA 38, 191–230 — `arXiv:astro-ph/0006305`, https://arxiv.org/abs/astro-ph/0006305
2. Chen, P., Gal-Yam, A., Dong, S., et al. (2026), *Detection of persistent helium absorption in the 91bg-like type Ia Supernova 2022an* — `arXiv:2605.07827`, https://arxiv.org/abs/2605.07827
3. Das, P., Seitenzahl, I. R., Ruiter, A. J., et al. (2025), *Calcium in a supernova remnant as a fingerprint of a sub-Chandrasekhar-mass explosion*, Nature Astronomy 9, 1356–1365 — DOI: `10.1038/s41550-025-02589-5`, https://www.nature.com/articles/s41550-025-02589-5
4. Ruiter, A. J., & Seitenzahl, I. R. (2025), *Type Ia supernova progenitors: a contemporary view of a long-standing puzzle*, A&ARv 33, 1 — `arXiv:2412.01766`, DOI: `10.1007/s00159-024-00158-9`, https://arxiv.org/abs/2412.01766
5. Wygoda, N., Elbaz, Y., & Katz, B. (2019), *Type Ia supernovae have two physical width-luminosity relations and they favor sub-Chandrasekhar and direct collision models — I. Bolometric*, MNRAS 484, 3941–3950 — `arXiv:1711.00969`, https://arxiv.org/abs/1711.00969
6. Kushnir, D., Wygoda, N., & Sharon, A. (2020), *Sub-Chandrasekhar-mass detonations are in tension with the observed $t_0 - M_{\mathrm{Ni56}}$ relation of type Ia supernovae*, MNRAS 499, 4725–4747 — `arXiv:2008.08592`, https://arxiv.org/abs/2008.08592
7. Sharon, A., & Kushnir, D. (2020), *All known Type Ia supernovae models fail to reproduce the observed $t_0 - M_{\mathrm{Ni56}}$ correlation*, RNAAS — `arXiv:2008.13612`, https://arxiv.org/abs/2008.13612
8. Sharon, A., & Kushnir, D. (2024), *High $\gamma$-ray escape time in 2003fg-like supernovae: A challenge to proposed models* — `arXiv:2407.07417`, https://arxiv.org/abs/2407.07417
9. Sharon, A., Kushnir, D., & Wygoda, N. (2025), *All known Type Ia supernovae models fail to reproduce the observed bolometric luminosity-width correlation*, MNRAS 540, 3247–3262 — `arXiv:2407.06859`, https://arxiv.org/abs/2407.06859
10. Katz, B., Kushnir, D., & Dong, S. (2013), *An exact integral relation between the $^{56}$Ni mass and the bolometric light curve of a type Ia supernova* — `arXiv:1301.6766`, https://arxiv.org/abs/1301.6766
11. Jeffery, D. J. (1999), *The $\gamma$-ray escape time, $t_0$* — `arXiv:astro-ph/9907015`, https://arxiv.org/abs/astro-ph/9907015
12. Swartz, D. A., Sutherland, P. G., & Harkness, R. P. (1995), *Gamma-Ray Transfer and Energy Deposition in Supernovae*, ApJ 446, 766 — DOI: `10.1086/175834`, https://ui.adsabs.harvard.edu/abs/1995ApJ...446..766S/abstract
13. Salpeter, E. E. (1961), *Energy and Pressure of a Zero-Temperature Plasma*, ApJ 134, 669 — DOI: `10.1086/147194`, https://ui.adsabs.harvard.edu/abs/1961ApJ...134..669S/abstract
14. Hamada, T., & Salpeter, E. E. (1961), *Models for Zero-Temperature Stars*, ApJ 134, 683 — DOI: `10.1086/147195`, https://ui.adsabs.harvard.edu/abs/1961ApJ...134..683H/abstract
15. Nomoto, K., Thielemann, F.-K., & Yokoi, K. (1984), *Accreting white dwarf models of Type I supernovae. III — Carbon deflagration supernovae*, ApJ 286, 644 — DOI: `10.1086/162639`, https://ui.adsabs.harvard.edu/abs/1984ApJ...286..644N/abstract
16. Wang, M., Huang, W. J., Kondev, F. G., Audi, G., & Naimi, S. (2021), *The AME 2020 atomic mass evaluation (II). Tables, graphs and references*, Chinese Physics C 45, 030003 (`mass_1.mas20.txt`) — DOI: `10.1088/1674-1137/abddaf`, https://www-nds.iaea.org/amdc/ame2020/mass_1.mas20.txt
17. Blondin, S., Dessart, L., Hillier, D. J., & Khokhlov, A. M. (2013), *One-dimensional delayed-detonation models of Type Ia supernovae: Confrontation to observations at bolometric maximum*, MNRAS 429, 2127 — `arXiv:1211.5892`, https://arxiv.org/abs/1211.5892
18. Blondin, S., Dessart, L., Hillier, D. J., & Khokhlov, A. M. (2017), *Evidence for sub-Chandrasekhar-mass progenitors of Type Ia supernovae at the faint end of the width-luminosity relation*, MNRAS 470, 157–165 — `arXiv:1706.01901`, https://arxiv.org/abs/1706.01901
19. Blondin, S., Dessart, L., & Hillier, D. J. (2018), *The detonation of a sub-Chandrasekhar-mass white dwarf at the origin of the low-luminosity Type Ia supernova 1999by*, MNRAS 474, 3931–3953 — `arXiv:1711.09107`, https://arxiv.org/abs/1711.09107
20. Blondin, S., Bravo, E., Timmes, F. X., Dessart, L., & Hillier, D. J. (2023), *Nebular spectra from Type Ia supernova explosion models compared to JWST observations of SN 2021aefx*, A&A 678, A170 — `arXiv:2306.07116`, https://arxiv.org/abs/2306.07116
21. Shen, K. J., Kasen, D., Miles, B. J., & Townsley, D. M. (2018), *Sub-Chandrasekhar-mass white dwarf detonations revisited*, ApJ 854, 52 — `arXiv:1706.01898`, https://arxiv.org/abs/1706.01898
22. Polin, A., Nugent, P., & Kasen, D. (2019), *Observational Predictions for Sub-Chandrasekhar Mass Explosions: Further Evidence for Multiple Progenitor Systems for Type Ia Supernovae*, ApJ 873, 84 — `arXiv:1811.07127`, https://arxiv.org/abs/1811.07127
23. Gronow, S., Collins, C. E., Sim, S. A., & Röpke, F. K. (2021), *Double detonations of sub-$M_{\rm Ch}$ CO white dwarfs: Can different core and He shell masses explain variations of Type Ia supernovae?*, A&A 649, A155 — `arXiv:2102.06719`, https://arxiv.org/abs/2102.06719
24. Scalzo, R., et al. (2014), *Type Ia supernova bolometric light curves and ejected mass estimates from the Nearby Supernova Factory*, MNRAS 440, 1498–1518 — `arXiv:1402.6842`, https://arxiv.org/abs/1402.6842
25. Seitenzahl, I. R., et al. (2013a), *Three-dimensional delayed-detonation models with nucleosynthesis for Type Ia supernovae*, MNRAS 429, 1156 — `arXiv:1211.3015`, https://arxiv.org/abs/1211.3015
26. Seitenzahl, I. R., et al. (2013b), *Solar abundance of manganese: a case for the existence of near Chandrasekhar-mass Type Ia supernova progenitors*, A&A 559, L5 — `arXiv:1309.2397`, https://arxiv.org/abs/1309.2397
27. Fink, M., et al. (2014), *Three-dimensional pure deflagration models with nucleosynthesis and synthetic observables for Type Ia supernovae*, MNRAS 438, 1762–1783 — `arXiv:1308.3257`, https://arxiv.org/abs/1308.3257
28. Flörs, A., et al. (2020), *Sub-Chandrasekhar progenitors favoured for type Ia supernovae: Evidence from late-time spectroscopy*, MNRAS 491, 2902–2918 — `arXiv:1909.11055`, https://arxiv.org/abs/1909.11055
29. DerKacy, J. M., et al. (2023), *JWST Low-Resolution MIRI Spectral Observations of SN 2021aefx: High-density Burning in a Type Ia Supernova*, ApJL 945, L2 — `arXiv:2301.03647`, https://arxiv.org/abs/2301.03647
30. Kwok, L. A., et al. (2023), *A JWST Near- and Mid-Infrared Nebular Spectrum of the Type Ia Supernova 2021aefx*, ApJL 944, L3 — `arXiv:2211.00038`, https://arxiv.org/abs/2211.00038
31. DerKacy, J. M., et al. (2024), *JWST MIRI/MRS Observations and Spectral Models of the Under-luminous Type Ia Supernova 2022xkq*, ApJ 961, 187 — `arXiv:2310.09153`, https://arxiv.org/abs/2310.09153
32. Kwok, L. A., Liu, C., Jha, S. W., et al. (2025/2026), *JWST Spectroscopy of SN Ia 2022aaiq and 2024gy: Evidence for Enhanced Central Stable Ni Abundance and a Deflagration-to-Detonation Transition* — `arXiv:2510.09760`, https://arxiv.org/abs/2510.09760
33. Yamaguchi, H., et al. (2015), *A Chandrasekhar Mass Progenitor for the Type Ia Supernova Remnant 3C 397 from The Enhanced Abundances of Nickel and Manganese*, ApJL 801, L31 — `arXiv:1502.04255`, https://arxiv.org/abs/1502.04255
34. Timmes, F. X., Brown, E. F., & Truran, J. W. (2003), *On Variations in the Peak Luminosity of Type Ia Supernovae*, ApJ 590, L83–L86 — `arXiv:astro-ph/0305114`, https://arxiv.org/abs/astro-ph/0305114

## Comparison with known results

### Prior Submissions in `OpenRSI-Foundation/physics-commons`
Querying the GitHub API for `PC-997` and `PC-000997` returns only our prior submission, issue [#11627](https://github.com/OpenRSI-Foundation/physics-commons/issues/11627) (`needs-changes`), to which this revision responds point by point (detailed in `CHANGES.md`).

### Published Record and Specific Contributions of This Work
1. **3D Potential-Theoretic Riesz-$2$ Lower Bounds on $t_0$ (Theorems 1A, 1B, 1C, 2):**
   - *Published record:* Jeffery (1999) introduced $t_0$ and evaluated exponential and W7 benchmarks; Wygoda et al. (2019), Kushnir, Wygoda, & Sharon (2020), Sharon & Kushnir (2020, 2024), and Sharon, Kushnir, & Wygoda (2025) extracted $t_0$ from observations and compared it against specific numerical explosion grids, noting qualitatively (Wygoda et al. 2019) that an extreme homogeneous $M_{\rm Ch}$ sphere sits near the boundary of low-luminosity observations.
   - *New here:* We identify the homologous 3D $\gamma$-ray integral as a positive-definite Riesz-$2$ potential energy ($\widehat{K}(k)=\frac{\pi}{2k}$) and prove three sharp variational lower bounds under explicit geometric hypotheses: Theorem 1A ($\mathcal{I}_{\rm mix}\ge\frac{1}{3\pi}$ for arbitrary 3D ejecta with exact closed-form potential $\Phi_*(u)$ and $\dot{H}^{-1/2}$ stability identity), Theorem 1B (exact sharp finite-$f_{\rm Ni}$ central-core bound $\mathcal{I}_{\rm inner}[\tilde{\rho};f_{\rm Ni}]\ge\frac{9}{40\pi}H(f_{\rm Ni}^{1/3})$ for spherically symmetric non-increasing $\tilde{\rho}$ and $f_{\rm Ni}\in(0,\frac{1}{4}]$ proved analytically and numerically up to $f_*=0.3084$, uniquely achieved by the uniform sphere and recovering $\Phi(0)\ge\frac{9}{20\pi}$ as $f_{\rm Ni}\to 0^+$, while establishing that uniform optimality fails at $f_{\rm Ni}\ge 0.70$), and Theorem 1C ($\mathcal{I}_{\rm shell}\ge\frac{(1-f_{\rm EC})(4-f_{\rm EC})}{12\pi}$ for a spherically symmetric non-increasing profile with a central electron-capture hole). Theorem 2 maps these bounds onto the full AME2020 nucleosynthetic hierarchy (Si/S/Ca IME mix, pure $^{40}\text{Ca}$, stable IGE $^{58}\text{Ni}$, and the unconditional $^{56}\text{Fe}$ zero-neutrino-loss ceiling), while explicitly establishing that Theorem 1 provides no upper bound on $t_0$ at $M_{\rm Ch}$.
2. **Hydrodynamic Regimes, Published-Model Benchmarks, and the Sharon & Kushnir (2020) Tension:**
   - *Published record:* Blondin et al. (2017, 2018) and Wygoda et al. (2019) showed that 1D $M_{\rm Ch}$ DDT models (`DDC25`, $t_0=54.6\,\text{d}$) fail at the faint 91bg-like end; Kushnir, Wygoda, & Sharon (2020) and Gronow et al. (2021) established that luminous sub-$M_{\rm Ch}$ bare and double detonations underpredict $t_0$ ($\approx 30\text{--}31\,\text{d}$ vs. $35\text{--}45\,\text{d}$); Sharon & Kushnir (2020) argued against explaining the positive $t_0$–$M_{^{56}\text{Ni}}$ slope via a faint-sub-$M_{\rm Ch}$ / luminous-$M_{\rm Ch}$ split; Sharon & Kushnir (2024) measured $t_0=48\text{--}58\,\text{d}$ in 03fg-like SNe Ia; and Fink et al. (2014) linked Type Iax SNe to 3D pure deflagrations with bound remnants.
   - *New here:* Identity 4 decomposes the logarithmic $t_0$–$M_{^{56}\text{Ni}}$ slope into mass, specific-energy, and structural terms across both our benchmarked 1D hydrodynamic suites and published grids (Kushnir et al. 2020; Blondin/Dessart DDC), clarifying quantitatively why every single hydrostatic burning regime yields $dt_0/dM_{^{56}\text{Ni}}<0$ and why surface He detonation lowers $t_0$ at fixed total mass. Rather than claiming a two-channel split resolves the correlation, we quantify Sharon & Kushnir's (2020) $7.7\text{--}8.2\,\text{d}$ transition gap at $M_{^{56}\text{Ni}}\approx 0.5\,M_\odot$ and pair Theorem 3 ($M_{^{58}\text{Ni}}/M_{\rm NSE}\le\frac{29}{11}X_{22}$ below $M_{\rm EC,crit}=1.217\,M_\odot$) with the sub-$M_{\rm Ch}$ hydrodynamic $t_0$ ceiling to sharpen the confrontation between Flörs et al. (2020) optical Ni/Fe ratios and JWST MIRI stable-Ni measurements into a falsifiable joint $(t_0,\, M_{^{58}\text{Ni}}/M_{\rm NSE})$ diagnostic test.
