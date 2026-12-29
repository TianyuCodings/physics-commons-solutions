# PC-000060: Population-Agnostic Energetic, Spectral-Slope, Curvature, Eccentricity, and Shot-Noise Anisotropy Bounds Separating Astrophysical and Cosmological Nanohertz Gravitational-Wave Backgrounds

## Result

We establish four population-agnostic analytical and numerical bounds grounded in leading-order general-relativistic (GR) quadrupole radiation (Peters & Mathews 1963; Peters 1964), Phinney's practical theorem (Phinney 2001), convex/Stieltjes geometry, and Poisson point-process large-deviation theory that extend the circular energetic ceiling of Mingarelli (2026, `arXiv:2601.18859v2`, 26 August 2026) and the finite-number SMBHB statistics of Sato-Polito & Zaldarriaga (2024–2026) and Lamb & Taylor (2024):

1. **Eccentricity–Environment Transfer, Spectral-Moment Ceiling, and Arbitrary vs Dynamical Eccentricity Bounds (Theorem 1):**
   For any cosmological population of inspiraling supermassive black hole binaries (SMBHBs) in the Newtonian quadrupole regime with arbitrary mass, mass-ratio, and redshift distributions, arbitrary orbital eccentricity history $e(f_{\rm orb}) \in [0, 1)$, and arbitrary dissipative environmental hardening ($\dot{E}_{\rm env} \le 0$, so instantaneous GW energy fraction $\eta_{\rm gw}(f_{\rm orb}) \in [0, 1]$), the emitted spectrum obeys the identity $dE_{\rm gw}/df_r = (dE_{\rm gw}/df_r)_{\rm circ,vac}\,\mathcal{R}(f_r)$ with transfer factor $\mathcal{R}(f_r) = \sum_{n=1}^{\infty} \eta_{\rm gw}(f_r/n)(2/n)^{2/3} g(n, e(f_r/n))/F(e(f_r/n))$.
   - **Integrated spectral-moment ceiling:** Defining $\Psi_\delta(e) \equiv \sum_{n=1}^{\infty} (2/n)^\delta g(n,e)/F(e)$, we prove the small-$e$ Taylor expansion $\Psi_\delta(e) = 1 + \bigl[\frac{29}{192}(2^\delta - 1) + \frac{729}{64}((2/3)^\delta - 1)\bigr]e^2 + O(e^4)$, identify the critical exponent $\delta_* = 6.13213422$, and verify numerically across $e \in [0, 0.99]$ that $\Psi_\delta(e) \le 1$ for all $\delta \in [0, \delta_*]$ (with $\Phi(e) \equiv \Psi_{2/3}(e)$ strictly decreasing from $1$ to $0$, $\lim_{e\to 1}\Phi(e)/(1-e) = 1.09797068$). Consequently, for every $\delta \in [0, 2/3)$ and *any* eccentricity or dissipative hardening history,
     $$\int_0^\infty f^{-\delta}\frac{\Omega_{\rm gw}^{\rm SMBHB}(f)}{f}\,df \;\le\; \int_0^\infty f^{-\delta}\frac{\Omega_{\rm gw}^{\rm circ,vac}(f)}{f}\,df.$$
   - **Pointwise transfer ceilings across four eccentricity classes:**
     - *Pure-GR Peters (1964) circularization:* Periapsis harmonic pile-up exceeds the circular ceiling pointwise up to the universal maximum $\mathcal{R}_{\rm Peters}^{\max} = 1.632940$ ($\sqrt{\mathcal{R}_{\rm Peters}^{\max}} = 1.277865\times$ in strain) at $x_{\rm peak} = f_r/f_c = 7.1027$, followed by a red-tilted post-peak shoulder reaching $\Delta\beta_{\min} = -0.5903$ ($\gamma_{\max} = 4.9236$) at $x = 11.0689$.
     - *Monotone non-decreasing eccentricity ($de/df_{\rm orb} \ge 0$):* $\mathcal{R}(f_*) \le \mathcal{R}_{\rm nondec} = 1 + 2^{2/3}M_1 = 1.0119065$ ($\le +0.59\%$ in strain).
     - *Arbitrary smooth (or even smooth circularizing, $de/df_{\rm orb} \le 0$) eccentricity histories:* The pointwise supremum is $\mathcal{R}_{\rm abs} \equiv \sum_{n=1}^{\infty}(2/n)^{2/3} M_n = 2.215421 \in [2.215228, 2.215613]$ ($\sqrt{\mathcal{R}_{\rm abs}} = 1.488429\times$) for arbitrary $e(f_{\rm orb})$, and $\mathcal{R}_{\rm dec}^{\sup} = \mathcal{R}_{\rm abs} - 2^{2/3}M_1 = 2.203514$ ($\sqrt{\mathcal{R}_{\rm dec}^{\sup}} = 1.484424\times$) for smooth circularizing $de/df_{\rm orb} \le 0$. Because the harmonic maximizers $e_n^* \equiv \arg\max_e [g(n,e)/F(e)]$ are strictly increasing for $n \ge 2$ ($e_2^*=0 < e_3^*=0.2951 < e_4^*=0.4063 < \dots \to 1$) and satisfy $(g/F)'(e_n^*) = 0$ identically, smooth $C^1$ interpolation through $N = 200$ harmonics achieves $\mathcal{R}(f_*) = 2.167122$ (arbitrary) and $2.155215$ (circularizing) with $|\Delta\beta(f_*)| < 5\times 10^{-9}$, and perturbing a single harmonic slope shows that the closure of achievable single-frequency $(\mathcal{R}(f_*), \Delta\beta(f_*))$ fills the entire strip $[0, \mathcal{R}_{\rm abs}] \times \mathbb{R}$ (resp. $[0, \mathcal{R}_{\rm dec}^{\sup}] \times \mathbb{R}$).
   - **Tightened trajectory-free broadband ceiling:** Across any finite PTA band $[f_1, f_2]$, replacing the continuous envelope with the integer-step envelope proves for *arbitrary measurable* $e(f_{\rm orb})$ the tightened logarithmic-average bound
     $$\bar{\mathcal{R}}_{[f_1,f_2]} \;\le\; 1 + \frac{C_{\rm band}}{\ln(f_2/f_1)}, \qquad C_{\rm band} \equiv \sum_{k=2}^{\infty}\left(\frac{2}{k}\right)^{2/3}\ln\!\left(\frac{k}{k-1}\right) = 2.097907,$$
     which drops strictly below $\mathcal{R}_{\rm abs}$ once $f_2/f_1 > 5.619$ (yielding $\bar{\mathcal{R}} \le 1.79495$, $\sqrt{\bar{\mathcal{R}}} \le 1.33976\times$ across 14 bins, $f_2/f_1 = 14$). Along Peters trajectories, $\bar{\mathcal{R}}_{\rm Peters}^{\max} = 1.37073$ ($1.17078\times$ strain) across 5 bins and $1.23828$ ($1.11278\times$) across 14 bins.

2. **Slope-Dependent & Finite-Band Logistic Ceilings, Sampled Dynamical Convex Hull vs Arbitrary-$e$ Bounds, and Updated Mingarelli (2026 v2) Observational Verdict (Theorem 2):**
   Let $A_{\rm eff}(f) \equiv h_c(f)(f/f_{\rm yr})^{2/3} = A_{\rm yr}(f/f_{\rm yr})^{\Delta\beta/2}$ and $\Delta\beta(f) \equiv \frac{13}{3} - \gamma(f)$.
   - **Single-frequency and finite-band circular environmental bounds:** For *any* population mixture of circular SMBHBs hardened by dissipative environments $\dot{a}_{\rm env} \propto -a^\nu$ with $\kappa = 2 + \frac{2}{3}\nu \le \kappa_{\max}$ ($\kappa_{\max} = 7/3$ gas disks, $8/3$ constant $t_{\rm env}$, $10/3$ Quinlan stellar scattering), we prove
     $$\frac{A_{\rm eff}^{\rm SMBHB}(f_*)^2}{A_{\rm ceil}^2} + \frac{\frac{13}{3} - \gamma(f_*)}{\kappa_{\max}} \;\le\; 1, \qquad \frac{A_{\rm eff,geom}^{\rm SMBHB}(f_1, f_2)^2}{A_{\rm ceil}^2} \;\le\; \left(\frac{f_2}{f_1}\right)^{-\overline{\Delta\beta}/2}\frac{(f_2/f_1)^{\kappa_{\max}} - (f_2/f_1)^{\overline{\Delta\beta}}}{(f_2/f_1)^{\kappa_{\max}} - 1}.$$
   - **Updated numbers using Mingarelli (2026, `arXiv:2601.18859v2`)** ($A_{\rm ceil}^{\rm LM24} = 3.76^{+0.76}_{-0.56}\times 10^{-15}$ [90% CI: $3.20\text{--}4.52\times 10^{-15}$]; one-generation benchmark $A_{\rm bench}^{\rm LM24} = 2.11^{+0.43}_{-0.32}\times 10^{-15}$; parallel SZQ24 VDF ceiling $A_{\rm ceil}^{\rm SZQ24} = 2.05\times 10^{-15}$):
     - At $\gamma = 3.20$ (NANOGrav 15-yr DMX free-slope median), circular environmental hardening reduces $A_{\rm ceil}^{\rm LM24} = 3.76\times 10^{-15}$ to $2.70\times 10^{-15}$ (1-freq) / $2.23\times 10^{-15}$ (5-bin) / $1.74\times 10^{-15}$ (14-bin) for gas disks ($\kappa=7/3$), and $3.05$ / $2.35$ / $1.78\times 10^{-15}$ for stellar scattering ($\kappa=10/3$). At $\gamma = 3.51$ (NANOGrav 15-yr CNM median, Agarwal et al. 2026), the stellar ceilings are $3.26$ / $2.68$ / $2.18\times 10^{-15}$.
     - **Single-frequency minimum cosmological fraction $f_{\rm cosmo}^{\min}$ (over all causal $\beta_c \le 3$):** Explicitly specifying the evaluation frequency $f_*$ for every free-slope power law (NANOGrav DMX free-slope $A_{\rm yr} = 6.40\times 10^{-15}, \gamma = 3.20$ equals $A_{\rm eff} = 2.40\times 10^{-15}$ at $f_* = 5.613\,$nHz, $2.11\times 10^{-15}$ at $f_{\rm geom,5bin} = 4.47\,$nHz, $3.33\times 10^{-15}$ at $f_5 = 10.0\,$nHz, and $6.40\times 10^{-15}$ at $f_{\rm yr} = 31.69\,$nHz; NANOGrav CNM free-slope $A_{\rm yr} = 4.68\times 10^{-15}, \gamma = 3.51$ equals $2.10\times 10^{-15}$ at $f_* = 4.530\,$nHz; PPTA DR3 free-slope $A_{\rm yr} = 3.16\times 10^{-15}, \gamma = 3.87$ equals $2.04\times 10^{-15}$ at $f_* = 4.777\,$nHz):
       - **Under $A_{\rm ceil}^{\rm LM24} = 3.76\times 10^{-15}$ at core frequencies ($A_{\rm eff} = 2.40\times 10^{-15}$ for NG15 DMX fixed $\gamma=13/3$ at all $f$ or free-slope $\gamma=3.20$ at $f_* = 5.61\,$nHz; $2.10\times 10^{-15}$ for NG15 CNM; $2.04\times 10^{-15}$ for PPTA DR3; $1.70\times 10^{-15}$ for Dai et al. 2026), ALL single-frequency circular, sampled-dynamical-eccentric, and arbitrary-$e$ minimum cosmological fractions are identically zero ($f_{\rm cosmo}^{\min} = 0$).**
       - **Where nontrivial bounds survive under v2:** (a) If an unbroken $\gamma = 3.20$ power law ($A_{\rm yr} = 6.40\times 10^{-15}$) extends to $f_5 = 10.0\,$nHz ($A_{\rm eff} = 3.33\times 10^{-15}$), circular environmental hardening requires $f_{\rm cosmo}^{\min} = 19.0\%$ (gas) or $10.5\%$ (stellar), and across 14 bins ($[2, 28]\,$nHz, $A_{\rm eff,geom} = 2.82\times 10^{-15}$) violates the circular 14-bin ceiling ($r_{\rm ceil} = 0.564 > 0.215\text{--}0.224$); if extrapolated to $f_{\rm yr} = 31.7\,$nHz ($A_{\rm eff} = 6.40\times 10^{-15}$), even sampled-dynamical and arbitrary-$e$ SMBHBs give $f_{\rm cosmo}^{\min} = 44.0\%$ and $23.5\%$ (though current PTA data do not detect HD power near $f_{\rm yr}$). (b) Relative to the one-generation benchmark $A_{\rm bench}^{\rm LM24} = 2.11\times 10^{-15}$ (fixed LM24 $q,z$ distributions), circular environmental hardening inflates the required merger factor across 5 bins $[2,10]\,$nHz from Mingarelli's circular-vacuum $f_{\rm merge} \approx 1.00\text{--}1.11$ to $f_{\rm merge}^{\min} = 2.55\text{--}2.84$ (NG15 DMX, $\gamma = 3.20$) and $1.93\text{--}2.04$ (NG15 CNM, $\gamma = 3.51$). (c) Against the lower SZQ24 VDF ceiling ($2.05\times 10^{-15}$) or LM24 $f_{\rm merge}=1$ benchmark ($2.11\times 10^{-15}$), NG15 DMX requires $f_{\rm cosmo}^{\min} = 22.7\text{--}38.7\%$ for circular SMBHBs and $0\text{--}4.0\%$ for the sampled dynamical eccentric hull, while arbitrary-$e$ gives $0\%$.
     - **Explicit restriction of the eccentric convex hull:** The numerical frontier $\mathcal{H}_{\rm dyn}$ ($\mathcal{R}_{\max}(0) = 1.6328$, $\mathcal{R}_{\max}(\gamma=3.20) = 1.2876$) applies **specifically to the sampled physical dynamical family** (pure Peters circularization, circular environmental hardening, and coupled $(\dot{a}, \dot{e})$ ODEs with $\kappa \in \{7/3, 10/3\}$ and eccentricity pumping/damping $K_* \in [-2, +1]$); for arbitrary $e(f_{\rm orb})$, the single-frequency bound weakens to $f_{\rm cosmo,arb\text{-}e}^{\min} = \max(0, 1 - \mathcal{R}_{\rm abs}/r_{\rm tot})$ (on the obsolete v1 $A_{\rm ceil}=1.60, A_{\rm eff}=2.40, \gamma=13/3$, this gives $1.5\%$ [$\le 3.7\%$ for $N=200$ smooth $e(f_{\rm orb})$] rather than $27.4\%$).

3. **2D Poisson–Chernoff and 3D Euclidean Pareto-Cone Anisotropy Bounds (Theorem 3):**
   For a Poisson point process of discrete SMBHBs with ensemble mean squared strain $\mu = \mathbb{E}[X]$ and shot-noise broadband anisotropy $\mathcal{A}_{\rm shot} \equiv \mathbb{E}_{\hat{\Omega}}[C_\ell \mid \{x_i\}]/C_0 = \sum_i x_i^2 / (\sum_i x_i)^2$ ($C_\ell^{\rm clust} \ge 0$), we prove:
   - **Distribution-free bound (Theorem 3a):** Using the proved tangency inequality $e^{au - bu^2} - 1 \le (R-1)u$ ($a = 2\ln R - 1 + R^{-1}$, $b = \ln R - 1 + R^{-1}$) and zero-loss parabolic interval decomposition $R_{k+1} = R_k \ln R_k / (\ln R_k - 1 + R_k^{-1})$,
     $$\mathbb{P}\bigl(X \ge R\mu \;\text{and}\; \mathcal{A}_{\rm shot} \le \mathcal{A}_{\rm UL}\bigr) \;\le\; \sum_{k=0}^{\infty} \exp\!\left(-\frac{\ln R_k - 1 + R_k^{-1}}{\mathcal{A}_{\rm UL}}\right),$$
     with exponent asymptotically saturated by the extremal single-atom Poisson process.
   - **Mass-function-free 3D Euclidean Pareto-cone bound (Theorem 3b):** Restricting to the convex cone of 3D Euclidean $x^{-5/2}\mathbf{1}_{x\ge x_0}$ strain intensities (verified to bound flat-$\Lambda$CDM merger-rate evolutions) yields critical constant $c_{\rm crit} = 6.186846$. Under Mingarelli v2's LM24 ceiling ($3.76\times 10^{-15}$), $R < 1$ at core PTA frequencies so no upward fluctuation is required; Theorem 3 instead constrains excursions above the LM24 one-generation benchmark ($R = (2.40/2.11)^2 = 1.294$: $\mathbb{P} \le 0.663$ at $\mathcal{A}_{\rm UL}=0.20$, $\le 0.194$ at $\mathcal{A}_{\rm UL}=0.05$), the SZQ24 VDF ceiling ($R = (2.40/2.05)^2 = 1.371$: $\mathbb{P} \le 0.555$ analytically and $\le 5.0\times 10^{-2}$ in Monte Carlo at $\mathcal{A}_{\rm UL}=0.20$, dropping to $\le 9.49\times 10^{-2}$ analytically at $\mathcal{A}_{\rm UL}=0.05$), or environmentally suppressed/high-frequency regimes ($R = 2.25$: $\mathbb{P} \le 6.29\times 10^{-2}$ at $\mathcal{A}_{\rm UL}=0.20$, $3.94\times 10^{-3}$ at $0.10$, and $1.55\times 10^{-5}$ at $0.05$). We also prove the sky-position variance identity $\mathrm{Var}_{\hat{\Omega}}[\widehat{\mathcal{A}}_{\rm bb} \mid \{x_i\}] = \frac{2}{M}\frac{Y^2 - Z_4}{X^4}$ ($M = 48$ for $\ell=1\dots 6$).

4. **Sharp Spectral Curvature Ceiling, Stieltjes Analyticity Obstruction, and Primal–Dual LP Power-Law Mimicry Frontier (Theorem 4):**
   Rather than claiming spectral non-identifiability throughout Theorem 2's feasible region, we prove a **two-sided separation boundary** dividing the feasible region into a spectrally identifiable upper band and a spectrally degenerate lower band:
   - **Theorem 4a (Proved Variable-$\kappa$ Curvature Ceiling & Zero-Curvature Bound):** For *any* population mixture of circular environmentally hardened SMBHBs with variable hardening exponents $\kappa(\theta) \in [0, \kappa_{\max}]$ and transition frequencies $f_t(\theta) \in [0, \infty]$, Cauchy–Schwarz proves the sharp local curvature ceiling (with $s \equiv \Delta\beta/\kappa_{\max} \in (0, 1)$):
     $$\frac{d^2\ln \Omega_{\rm gw}^{\rm SMBHB}}{d(\ln f)^2}\bigg|_{f_*} \;=\; \frac{d^2\ln \bar{\eta}}{d(\ln f)^2}\bigg|_{f_*} \;\le\; \kappa_{\max}\,\Delta\beta\,\frac{1 - s - (1 + s)\,\bar{\eta}}{1 - \bar{\eta}},$$
     saturated for every $\bar{\eta} \in (0, 1-s]$ by an explicit two-component population. Consequently, **zero local spectral curvature is strictly impossible** whenever $\bar{\eta}(f_*) > \bar{\eta}_{\max}^{\rm zc} \equiv \frac{1-s}{1+s} = \frac{\kappa_{\max}-\Delta\beta}{\kappa_{\max}+\Delta\beta}$. For $\gamma = 3.20, \kappa_{\max} = 10/3$, this narrows the power-law-compatible ceiling from Theorem 2's $\bar{\eta} \le 0.6600$ to $\bar{\eta}_{\max}^{\rm zc} = 0.4925$ ($\sqrt{\bar{\eta}} = 0.7018 \Rightarrow 2.64\times 10^{-15}$ at $A_{\rm ceil}=3.76\times 10^{-15}$), and for gas disks ($\kappa_{\max}=7/3$) from $0.5143$ to $0.3462$ ($2.21\times 10^{-15}$): every circular environmentally hardened population in the upper feasible strip $\bar{\eta} \in (\bar{\eta}_{\max}^{\rm zc}, 1-s]$ MUST bend strictly downward ($\frac{d^2\ln\Omega_{\rm gw}}{d(\ln f)^2} < 0$) and is spectrally separable from a pure power law.
   - **Theorem 4b (Stieltjes Analyticity Obstruction, Variable-$\kappa$ Subordination, & Primal–Dual LP Finite-Band Frontier):** On any non-degenerate interval $[f_1, f_2]$, Stieltjes/Pick analytic continuation proves that *exact* ($\varepsilon = 0$) power-law mimicry $\bar{\eta}(f) \equiv C f^{\Delta\beta}$ ($\Delta\beta > 0$) by a finite-budget circular environmentally hardened SMBHB population is strictly impossible. Furthermore, an exact Stieltjes probability representation shows that every $\kappa' \in (0, \kappa_{\max}]$ kernel lies in the convex hull of $\kappa_{\max}$ kernels. For any finite fractional power tolerance $\varepsilon > 0$ ($\max_{f\in[f_1,f_2]} |\bar{\eta}(f) - C(f/f_{\rm geom})^{\Delta\beta}| / [C(f/f_{\rm geom})^{\Delta\beta}] \le \varepsilon$ with exact endpoint slope $\bar{\eta}(f_2)/\bar{\eta}(f_1) = (f_2/f_1)^{\Delta\beta}$), primal–dual linear programming yields BOTH explicit sparse populations ($4\text{--}8$ discrete $f_t$ values) AND continuum-verified dual upper-bound certificates (duality gap $< 2\times 10^{-4}$ over all measurable distributions on $f_t \in [0,\infty)$). For $\gamma = 3.20, \kappa_{\max} = 10/3$ across NANOGrav's 5 core bins ($f_2/f_1 = 5$, Theorem 2 ceiling $0.3919$), optimal discrete mixtures reach $\bar{\eta}_{\rm geom}^{\rm PL} = 0.2736$ ($3.42\times$ higher in power than the closed-form Euler-reflection truncation $\bar{\eta} = 0.0801$) at $\varepsilon = 1\%$ ($A_{\rm eff,geom} = 1.97\times 10^{-15}$ at $A_{\rm ceil}=3.76\times 10^{-15}$) and $\bar{\eta}_{\rm geom}^{\rm PL} = 0.3285$ at $\varepsilon = 5\%$ ($2.16\times 10^{-15}$, exceeding NANOGrav's 5-bin $2.11\times 10^{-15}$, $r_{\rm geom} = 0.3149$); Peters (1964) eccentric mixtures reach $\mathcal{R}_{\rm geom}^{\rm PL} = 0.4953$ ($2.65\times 10^{-15}$) at $\varepsilon = 1\%$ and $0.5885$ ($2.88\times 10^{-15}$) at $\varepsilon = 5\%$. Conversely, across 14 bins ($\gamma=3.20$: circular $\bar{\eta}_{\rm geom}^{\rm PL} \le 0.1836 \Rightarrow 1.61\times 10^{-15}$ at $\varepsilon=5\%$) or for causal FOPTs ($\beta = 3$, 5-bin circular $\le 0.0758 \Rightarrow 1.03\times 10^{-15}$, Peters $\le 0.1389 \Rightarrow 1.40\times 10^{-15}$ at $\varepsilon=5\%$), spectral shape combined with the energetic ceiling strongly separates pure power-law cosmological backgrounds from SMBHBs.

## Claim

partial result

## Which open part

This addresses the central open theoretical question restated in Sesana & Figueroa (ARAA 2026, Sec. 4–5, `arXiv:2512.18822`) and posed in NANOGrav 15-yr (`arXiv:2306.16213`, Sec. VI): given the measured nanohertz GWB amplitude, spectral slope, curvature, and isotropy, **when can the background be attributed solely to inspiraling SMBHBs—accounting for arbitrary mass/redshift distributions, orbital eccentricities, dissipative environmental hardening, and finite-number Poisson fluctuations—and when do the measurements mathematically require or constrain a cosmological contribution?**

Specifically, we resolve four model-independent theoretical sub-questions:
1. Generalizing the circular energetic ceiling of Mingarelli (2026, `arXiv:2601.18859v2`) to arbitrary orbital eccentricity and dissipative environmental hardening, establishing when eccentricity cannot exceed the circular ceiling (integrated spectral moments, non-decreasing eccentricity, broad-band averages for $f_2/f_1 \gg 1$) and contrasting the pointwise periapsis pile-up of physically evolved dynamical trajectories ($\le 1.6329$) against arbitrary smooth or circularizing eccentricity histories (up to $\mathcal{R}_{\rm abs} = 2.2154$ or $\mathcal{R}_{\rm dec}^{\sup} = 2.2035$ at any local tilt).
2. Deriving single-frequency and finite-band circular logistic ceilings, sampled-dynamical vs arbitrary-$e$ minimum cosmological fractions $f_{\rm cosmo}^{\min}$ evaluated consistently at explicit frequencies against Mingarelli v2 ($3.76\times 10^{-15}$ ceiling, $2.11\times 10^{-15}$ benchmark) and SZQ24 ($2.05\times 10^{-15}$ ceiling), and showing how environmental hardening inflates the inferred merger factor $f_{\rm merge}$.
3. Proving analytical 2D large-deviation bounds coupling heavy-tailed Poisson/Pareto upward amplitude fluctuations (Sato-Polito & Zaldarriaga 2025; Lamb & Taylor 2024) directly to broadband shot-noise anisotropy limits ($C_{\ell > 0}/C_0 < 0.20$, `arXiv:2306.16221`).
4. Establishing the sharp boundary between spectral separability and power-law non-identifiability inside the circular environmental feasible region via a proved variable-$\kappa$ curvature ceiling ($\bar{\eta}_{\max}^{\rm zc} = \frac{1-s}{1+s}$), Stieltjes analyticity obstruction at $\varepsilon = 0$, and continuum-certified primal–dual LP power-law mimicry frontiers for finite tolerance $\varepsilon > 0$.

What remains open for a full observational resolution of PC-60 is tighter empirical determination of $(A_{\rm eff}(f), \gamma(f), d^2\ln\Omega_{\rm gw}/d(\ln f)^2, C_{\ell>0}/C_0)$ across a wider frequency band (e.g., via IPTA DR3 and SKA), resolving the factor-of-four discrepancy between the stellar-mass (LM24) and velocity-dispersion (SZQ24) local SMBH censuses, and quantifying non-dissipative gas-disk energy injection ($\dot{E}_{\rm env} > 0$, outspiral/stalling) if realized in nature.

## Derivation

### 1. Setup, Conventions, and Physical Assumptions

Consider a cosmological population of inspiraling SMBHBs characterized by rest-frame orbital frequency $f_{\rm orb}$, eccentricity $e \in [0, 1)$, total mass $M = M_1 + M_2$, mass ratio $q = M_2/M_1 \le 1$, symmetric mass ratio $\eta_s = q/(1+q)^2 \le 1/4$, chirp mass $\mathcal{M} = \eta_s^{3/5} M$, and redshift $z$. Adopting standard PTA spectral conventions with $f_{\rm yr} = 1\,\mathrm{yr}^{-1} = 31.6881\,$nHz:
$$\Omega_{\rm gw}(f) = \frac{2\pi^2}{3 H_0^2} f^2 h_c^2(f), \qquad A_{\rm eff}(f) \equiv h_c(f)\left(\frac{f}{f_{\rm yr}}\right)^{2/3}, \qquad \gamma(f) \equiv 3 - 2\frac{d\ln h_c}{d\ln f} = 5 - \frac{d\ln \Omega_{\rm gw}}{d\ln f}.$$
For any power-law fit $h_c(f) = A_{\rm yr}(f/f_{\rm yr})^{(3-\gamma)/2}$ with spectral tilt excess $\Delta\beta \equiv \frac{d\ln\Omega_{\rm gw}}{d\ln f} - \frac{2}{3} = \frac{13}{3} - \gamma$, the effective circular-inspiral amplitude varies with frequency as
$$A_{\rm eff}(f) = A_{\rm yr}\left(\frac{f}{f_{\rm yr}}\right)^{\Delta\beta / 2},$$
which is frequency-independent only when $\gamma = 13/3$ ($\Delta\beta = 0$). Every blue-tilted ($\gamma < 13/3$) observational comparison must therefore state the exact frequency $f_*$ (or band $[f_1, f_2]$ with geometric mean $f_{\rm geom} = \sqrt{f_1 f_2}$) at which $A_{\rm eff}$ is evaluated.

Our derivations rest on three explicitly stated physical assumptions (valid across the nanohertz PTA band $f \sim 2\text{--}30\,$nHz, where $v/c = (\pi G M f_r / c^3)^{1/3} \lesssim 0.1$ for $M \le 10^{10} M_\odot$):
1. **Keplerian binding energy:** $|E_{\rm orb}| = \frac{G M_1 M_2}{2a} = \frac{1}{2} G^{2/3}\mathcal{M}^{5/3}(2\pi f_{\rm orb})^{2/3}$, independent of $e$, so $\left|dE_{\rm orb}/df_{\rm orb}\right| = \frac{2^{2/3}\pi^{2/3}}{3} G^{2/3}\mathcal{M}^{5/3} f_{\rm orb}^{-1/3}$.
2. **Leading-order GR quadrupole radiation (Peters & Mathews 1963):** A binary radiates at harmonics $f_r = n f_{\rm orb}$ ($n \in \mathbb{N}$) with power $\dot{E}_{{\rm gw},n} = \dot{E}_{\rm gw,circ}(f_{\rm orb}) g(n,e)$ and total luminosity $\dot{E}_{\rm gw} = \sum_{n=1}^{\infty} \dot{E}_{{\rm gw},n} = \dot{E}_{\rm gw,circ}(f_{\rm orb}) F(e)$, where
   $$F(e) = \frac{1 + \frac{73}{24}e^2 + \frac{37}{96}e^4}{(1 - e^2)^{7/2}},$$
   and $g(n,e) \ge 0$ is Peters & Mathews (1963) Eq. (20).
3. **Dissipative orbital hardening:** Total orbital energy loss is $\dot{E}_{\rm orb} = \dot{E}_{\rm gw} + \dot{E}_{\rm env}$ with $\dot{E}_{\rm env} \le 0$ (no net external energy injection into the orbit; sustained circumbinary-disk outspiral/stalling with $\dot{E}_{\rm env} > 0$ is explicitly excluded from the binding-energy budget). Thus $\dot{f}_{\rm orb} > 0$ and $\eta_{\rm gw}(f_{\rm orb}) \equiv |\dot{E}_{\rm gw}|/(|\dot{E}_{\rm gw}| + |\dot{E}_{\rm env}|) \in [0, 1]$.

Under Phinney's practical theorem (Phinney 2001) and Mingarelli (2026, `arXiv:2601.18859v2`, Sec. II–III.A.1 & Appendix A), anchoring to the Liepold & Ma (2024 + 2026 Erratum) local SMBH census $\rho_\bullet = (1.8^{+0.8}_{-0.5})\times 10^6\,M_\odot\,\mathrm{Mpc}^{-3}$ (90% CI) gives:
- One-generation benchmark ($f_{\rm merge}=1$, $p(q)\propto q^2$ on $[0.1,1]$, $p(z)\propto z e^{-(z/0.5)^2}$): $A_{\rm bench}^{\rm LM24} = 2.11^{+0.43}_{-0.32}\times 10^{-15}$.
- One-generation maximum ($q=1, z\to 0$, boosting $h_c^2$ by $1.05\times 1.12 = 1.176$): $A_{\rm 1gen,\max}^{\rm LM24} = 2.29^{+0.46}_{-0.34}\times 10^{-15}$.
- Physical SMBHB ceiling (adding the Sato-Polito, Zaldarriaga & Quataert 2024 infinite mass-conserving merger hierarchy boost of $2.70$ in $h_c^2$, total factor $3.18$): $A_{\rm ceil}^{\rm LM24} = 3.76^{+0.76}_{-0.56}\times 10^{-15}$ (90% CI $[3.20, 4.52]\times 10^{-15}$).
- Parallel SZQ24 velocity-dispersion-function (VDF) census ($\rho_\bullet = 4.54\times 10^5\,M_\odot\,\mathrm{Mpc}^{-3}$, Table IV of `arXiv:2601.18859v2`): fiducial $0.99\times 10^{-15}$, one-generation maximum $1.25\times 10^{-15}$, mass-conserving hierarchy ceiling $A_{\rm ceil}^{\rm SZQ24} = 2.05\times 10^{-15}$.

In all cases, for a circular vacuum inspiral with normalized population weight $w(\theta)\,d\theta \propto \frac{dn}{d\theta}\mathcal{M}^{5/3}(1+z)^{-1/3}\,d\theta$, the population-averaged transfer factor $\bar{\mathcal{R}}(f) = \int w(\theta)\,\mathcal{R}(f(1+z);\theta)\,d\theta$ satisfies $A_{\rm eff}^{\rm SMBHB}(f)^2 = \bar{\mathcal{R}}(f)\,A_\infty^2 \le \bar{\mathcal{R}}(f)\,A_{\rm ceil}^2$, where $A_\infty \le A_{\rm ceil}$ is the circular-vacuum asymptote of the population.

---

### 2. Proof of Theorem 1 (Eccentricity–Environment Transfer, Spectral-Moment Ceiling, Arbitrary vs Dynamical Eccentricity, and Broadband Averages)

#### 2.1 Master Transfer Representation
During $df_{\rm orb} > 0$, harmonic $n$ radiates $dE_{{\rm gw},n} = \eta_{\rm gw}(f_{\rm orb})\frac{g(n,e)}{F(e)}\left|\frac{dE_{\rm orb}}{df_{\rm orb}}\right| df_{\rm orb}$. Changing variables to $f_r = n f_{\rm orb}$ ($df_{\rm orb} = df_r/n$) and summing over $n \ge 1$ yields the identity
$$\frac{dE_{\rm gw}}{df_r} = \left(\frac{\pi^{2/3}}{3} G^{2/3}\mathcal{M}^{5/3} f_r^{-1/3}\right)\mathcal{R}(f_r), \qquad \mathcal{R}(f_r) \equiv \sum_{n=1}^{\infty} \eta_{\rm gw}(f_r/n)\left(\frac{2}{n}\right)^{2/3} p_n\bigl(e(f_r/n)\bigr),$$
where $p_n(e) \equiv g(n,e)/F(e) \ge 0$ satisfies $\sum_{n=1}^\infty p_n(e) = 1$ for every $e \in [0, 1)$.

#### 2.2 Harmonic Moment Function $\Psi_\delta(e) \le 1$ and Spectral-Moment Energy Theorem
Define $\Psi_\delta(e) \equiv \sum_{n=1}^\infty (2/n)^\delta p_n(e)$. Expanding Bessel functions $J_k(ne)$ in Peters & Mathews (1963) Eq. (20) as $e \to 0$ gives $p_1(e) = \frac{29}{192}e^2 + O(e^4)$, $p_3(e) = \frac{729}{64}e^2 + O(e^4)$, $p_{n \ge 4}(e) = O(e^4)$, and $p_2(e) = 1 - \frac{277}{24}e^2 + O(e^4)$, yielding the exact small-$e$ expansion
$$\Psi_\delta(e) = 1 + \left[\frac{29}{192}\left(2^\delta - 1\right) + \frac{729}{64}\left(\left(\frac{2}{3}\right)^\delta - 1\right)\right] e^2 + O(e^4).$$
The $O(e^2)$ coefficient is strictly negative for $\delta \in (0, \delta_*)$ with $\delta_* = 6.13213422$; at $\delta = 2/3$, $\Phi(e) \equiv \Psi_{2/3}(e) = 1 - 2.609229 e^2 + O(e^4)$. Numerical evaluation over $e \in (0, 0.99]$ verifies $\Psi_\delta(e) \le 1$ for all $\delta \in [0, \delta_*]$ and strict monotonicity of $\Phi(e)$.

In the parabolic limit $\varepsilon \equiv 1-e \to 0$ ($\delta_p = 2\varepsilon$, $z = \frac{n}{3}\delta_p^{3/2}$ fixed), Watson's asymptotics $J_n(ne) \sim \frac{\sqrt{\delta_p}}{\pi\sqrt{3}}K_{1/3}(z)$, $J'_n(ne) \sim \frac{\delta_p}{\pi\sqrt{3}}K_{2/3}(z)$, and $F(e) \sim \frac{425}{96}\delta_p^{-7/2}$ give $p_n(e) \sim \delta_p^{3/2} P(z)$ with
$$P(z) = \frac{1296}{425\pi^2}\,z^4\left[\left(K_{2/3}(z) - \frac{1}{6z}K_{1/3}(z)\right)^2 + \left(1 + \frac{1}{108 z^2}\right)K_{1/3}^2(z)\right], \qquad \int_0^\infty 3P(z)\,dz = 1,$$
yielding $\lim_{e\to 1^-} \Phi(e)/(1-e) = 2^{5/3}3^{1/3}\int_0^\infty z^{-2/3}P(z)\,dz = 1.09797068$ and $\lim_{n\to\infty} n M_n = \max_{z>0} 3z P(z) = 0.79738837$ ($z_{\max} = 2.03315386$), where $M_n \equiv \sup_{e\in [0,1)} p_n(e)$.

Applying Tonelli's theorem with $u = f_r/n$ to any trajectory terminating at $f_{\rm orb,max} = f_{\rm max}/2$ gives, for every $\delta \in [0, 2/3)$,
$$\int_0^\infty f_r^{-\delta}\frac{dE_{\rm gw}}{df_r}\,df_r = \frac{\pi^{2/3}}{3}G^{2/3}\mathcal{M}^{5/3}\int_0^{f_{\rm max}/2}\eta_{\rm gw}(u)\,\Psi_\delta(e(u))\,(2u)^{-1/3-\delta}\,2\,du \;\le\; \int_0^{f_{\rm max}} f_r^{-\delta}\left(\frac{dE_{\rm gw}}{df_r}\right)_{\rm circ,vac} df_r.$$
Integrating over any nonnegative population measure $w(\theta)\,d\theta$ proves the spectral-moment ceiling.

#### 2.3 Pointwise Ceilings: Peters GR Circularization vs Arbitrary Smooth & Circularizing $e(f_{\rm orb})$
1. **Universal Peters (1964) GR circularization ceiling:** Along a vacuum GW-driven Peters track, $f_{\rm orb}(e)/f_c = \sigma(e)^{-3/2}$ with $\sigma(e) = \frac{e^{12/19}}{1-e^2}(1 + \frac{121}{304}e^2)^{870/2299}$ defines a unique curve $e_{\rm P}(u)$ with $1 - e_{\rm P}(u) \sim C_\infty u^{2/3}$ ($C_\infty = \frac{1}{2}(1 + \frac{121}{304})^{870/2299}$). Finite initial eccentricity $e_0 < 1$ or $\eta_{\rm gw} \le 1$ strictly reduces $\mathcal{R}$ below $\mathcal{R}_{\rm Peters}(x) = \sum_{n=1}^\infty (2/n)^{2/3} p_n(e_{\rm P}(x/n))$. As $n \to \infty$ at fixed $x$, $z_n \to z_\infty(x) = \frac{1}{3}(2C_\infty)^{3/2}x$ independently of $n$, giving a Hurwitz-zeta tail $2^{2/3}\cdot 3z_\infty P(z_\infty)\zeta(5/3, N+1)$. Summing exact Bessel terms to $N=8000$ with $O(N^{-4/3})$ Richardson extrapolation gives $\mathcal{R}_{\rm Peters}^{\max} = 1.632940$ ($\sqrt{\mathcal{R}_{\rm Peters}^{\max}} = 1.277865$) at $x_{\rm peak} = 7.1027$, a reddest post-peak shoulder $\Delta\beta_{\min} = -0.5903$ ($\gamma_{\max} = 4.9236$) at $x = 11.0689$, and a bluest rising edge $\Delta\beta_{\max} = +3.1581$ ($\gamma_{\min} = 1.1752$) at $x = 1.2617$.
2. **Absolute trajectory-free ceiling and arbitrary/circularizing smooth realizations:** Taking the termwise supremum gives $\mathcal{R}(f_*) \le \mathcal{R}_{\rm abs} \equiv \sum_{n=1}^\infty (2/n)^{2/3} M_n = 2.215421$ (tail bracket $[2.215228, 2.215613]$ from $N=300$ exact $M_n$ and $c_\infty = 0.79738837$). Crucially, let $e_n^* \equiv \arg\max_{e\in [0,1)} p_n(e)$. Direct optimization verifies:
   - $e_1^* = 0.368392$, $e_2^* = 0$, $e_3^* = 0.295108$, $e_4^* = 0.406333$, and $e_n^*$ is **strictly increasing** for all $n \ge 2$ (approaching $1 - \frac{1}{2}(3z_{\max}/n)^{2/3}$ as $n \to \infty$);
   - $p_n'(e_n^*) = 0$ identically for *every* $n \ge 1$ (interior maximum for $n \ne 2$, and $p_2(e) = 1 - \frac{277}{24}e^2 + O(e^4) \implies p_2'(0) = 0$).

   Since the sampling frequencies $u_n = f_*/n$ are strictly decreasing in $n$, we deduce two sharp structural results for single-frequency bounds:
   - **Zero-tilt realizability up to $\mathcal{R}_{\rm abs}$ (arbitrary) and $\mathcal{R}_{\rm dec}^{\sup}$ (circularizing):** Choosing any smooth ($C^1$ or $C^\infty$) interpolant $e(u)$ passing through $e(f_*/n) = e_n^*$ for $n = 1 \dots N$ (and constant for $u \le f_*/N$) yields $\mathcal{R}(f_*) \ge \sum_{n=1}^N (2/n)^{2/3} M_n \to \mathcal{R}_{\rm abs}$ as $N \to \infty$, while EVERY term in $\frac{d\mathcal{R}}{d\ln f}(f_*) = \sum_{n=1}^\infty (2/n)^{2/3} p_n'(e(f_*/n))\cdot (f_*/n)e'(f_*/n)$ vanishes identically ($\Delta\beta(f_*) = 0$)! Omitting only $n=1$ (setting $e(u) = 0$ for $u \ge f_*/2$) makes $e(u)$ **monotonically non-increasing ($de/df_{\rm orb} \le 0$, pure circularization)** everywhere while still achieving $\mathcal{R}(f_*) \to \mathcal{R}_{\rm dec}^{\sup} \equiv \mathcal{R}_{\rm abs} - 2^{2/3}M_1 = 2.203514$ with $\Delta\beta(f_*) = 0$. In `verify.py`, a $C^1$ PCHIP interpolant with $N = 200$ yields $\mathcal{R}(f_*) = 2.167122$ (arbitrary) and $2.155215$ (circularizing), both with $|\Delta\beta(f_*)| < 5\times 10^{-9}$.
   - **Arbitrary local tilt without amplitude penalty:** Perturbing only $e(f_*/3) = e_3^* \pm \delta$ (losing only $O(\delta^2)$ in $\mathcal{R}(f_*)$ while staying strictly inside $(e_2^*, e_4^*) = (0, 0.4063)$) and inserting a smooth monotone transition of slope $e'(f_*/3) < 0$ inside $(f_*/4, f_*/2)$ sets $\frac{d\mathcal{R}}{d\ln f}(f_*) = (2/3)^{2/3} p_3'(e_3^* \pm \delta)\frac{f_*}{3}e'(f_*/3)$ to **any desired real number** (positive for $+\delta$ where $p_3' < 0$, negative for $-\delta$ where $p_3' > 0$). Thus the closure of single-frequency achievable $(\mathcal{R}(f_*), \Delta\beta(f_*))$ over arbitrary smooth (or smooth circularizing) $e(f_{\rm orb})$ is the entire strip $[0, \mathcal{R}_{\rm abs}] \times \mathbb{R}$ (resp. $[0, \mathcal{R}_{\rm dec}^{\sup}] \times \mathbb{R}$). In `verify.py`, explicit smooth circularizing trajectories achieve $\mathcal{R}(f_*) = 2.1526$ at $\gamma = 3.20$ ($\Delta\beta = +1.1333$) and $\mathcal{R}(f_*) = 2.1525$ at $\gamma = 5.33$ ($\Delta\beta = -1.0000$).
3. **Monotone non-decreasing eccentricity ($de/df_{\rm orb} \ge 0$):** Here $e_1 \ge e_2 \ge e_3 \ge \dots \ge 0$. Dynamic programming over $n = 1 \dots 250$ with conservative infinite-tail upper bound verifies $\mathcal{R}_{\rm nondec} = 1 + 2^{2/3}M_1 = 1.0119065$ ($\sqrt{\mathcal{R}_{\rm nondec}} = 1.005936$).
4. **Tightened trajectory-free broadband average bound:** By Tonelli's theorem on $u = f_r/n$ ($d\ln f_r = d\ln u$),
   $$\int_{f_1}^{f_2} \mathcal{R}(f_r)\,d\ln f_r = \int_0^{f_2} \eta_{\rm gw}(u)\left[\sum_{f_1/u \le n \le f_2/u}\left(\frac{2}{n}\right)^{2/3} p_n(e(u))\right]\frac{du}{u}.$$
   For $u \in [f_1, f_2]$, the bracket is bounded by $\Phi(e(u)) \le 1$, contributing at most $\ln(f_2/f_1)$. For $u \in (0, f_1)$, partitioning into intervals $u \in [f_1/k, f_1/(k-1))$ ($k = 2, 3, \dots$) guarantees $n \ge k$, so $(2/n)^{2/3} \le (2/k)^{2/3}$ while $\sum_{n \ge k} p_n(e) \le 1$, contributing at most $\int_{f_1/k}^{f_1/(k-1)} (2/k)^{2/3} du/u = (2/k)^{2/3}\ln\frac{k}{k-1}$. Summing over $k \ge 2$ proves for *arbitrary measurable* $e(f_{\rm orb})$ the tightened bound
   $$\frac{1}{\ln(f_2/f_1)}\int_{f_1}^{f_2}\mathcal{R}(f)\,d\ln f \;\le\; 1 + \frac{C_{\rm band}}{\ln(f_2/f_1)}, \qquad C_{\rm band} \equiv \sum_{k=2}^{\infty}\left(\frac{2}{k}\right)^{2/3}\ln\!\left(\frac{k}{k-1}\right) = 2.097907,$$
   improving over the coarser continuous envelope $3/2^{1/3} = 2.381102$ and falling strictly below $\mathcal{R}_{\rm abs} = 2.215421$ whenever $f_2/f_1 > e^{C_{\rm band}/(\mathcal{R}_{\rm abs}-1)} = 5.619$.

---

### 3. Proof of Theorem 2 (Slope-Dependent & Finite-Band Logistic Ceilings, Sampled Dynamical Convex Hull vs Arbitrary-$e$ Bounds, and Mingarelli v2 Analysis)

#### 3.1 Single-Frequency and Finite-Band Circular Environmental Bounds
For circular binaries hardened by $\dot{a}_{\rm env} \propto -a^\nu$ alongside $\dot{a}_{\rm gw} \propto -a^{-3}$, $\eta_{\rm gw}(f;\theta) = [1 + (f_t(\theta)/f)^{\kappa(\theta)}]^{-1}$ with $\kappa = 2 + \frac{2}{3}\nu > 0$ satisfies $\frac{d\eta_{\rm gw}}{d\ln f} = \kappa(\theta)\eta_{\rm gw}(1 - \eta_{\rm gw})$. For any normalized population mixture $w(\theta)$ with $\kappa(\theta) \le \kappa_{\max}$, concavity of $\eta(1-\eta)$ gives
$$\bar{\eta}(f)\,\Delta\beta(f) = \frac{d\bar{\eta}}{d\ln f} = \int w(\theta)\kappa(\theta)\eta_{\rm gw}(1-\eta_{\rm gw})\,d\theta \;\le\; \kappa_{\max}\bar{\eta}(f)\bigl(1 - \bar{\eta}(f)\bigr),$$
proving $\bar{\eta}(f_*) \le 1 - \Delta\beta(f_*)/\kappa_{\max}$. Integrating $d\ln\bigl(\frac{\bar{\eta}}{1-\bar{\eta}}\bigr) \le \kappa_{\max}\,d\ln f$ over $[f_1, f_2]$ with $q \equiv (f_2/f_1)^{\overline{\Delta\beta}} = \bar{\eta}(f_2)/\bar{\eta}(f_1)$ and $q_{\max} \equiv (f_2/f_1)^{\kappa_{\max}}$ gives the sharp finite-band logistic ceiling (requiring *no* constant-$\gamma$ assumption inside $[f_1, f_2]$ and saturated by a monochromatic $f_t = f_1[(q-1)/(1-q/q_{\max})]^{1/\kappa_{\max}}$):
$$\bar{\eta}_{\rm geom}(f_1, f_2) \equiv \sqrt{\bar{\eta}(f_1)\bar{\eta}(f_2)} \;\le\; q^{-1/2}\frac{q_{\max} - q}{q_{\max} - 1}.$$
For any fixed-census benchmark amplitude $A_{\rm bench}$ ($f_{\rm merge} = 1$, holding the benchmark $q, z$ distributions fixed), circular environmental hardening therefore inflates the minimum required merger factor to
$$f_{\rm merge}^{\min} = \frac{A_{\rm eff,geom}(f_1, f_2)^2}{A_{\rm bench}^2\,\bar{\eta}_{\rm geom}^{\max}(f_2/f_1, \overline{\Delta\beta}, \kappa_{\max})}$$
(setting $q = 1, z \to 0$ divides $f_{\rm merge}^{\min}$ by $1.05\times 1.12 = 1.176$ for LM24).

#### 3.2 Sampled Dynamical Convex-Hull Frontier $\mathcal{H}_{\rm dyn}$ vs Arbitrary-$e$ Bound, and Two-Component $f_{\rm cosmo}^{\min}$
Because $(\bar{\mathcal{R}}, \bar{\mathcal{R}}\Delta\beta)$ is linear in $w(\theta)$, the achievable set for any *specified* family of binary trajectories is the 2D convex hull of its single-binary tracks together with $(0,0)$ and $(1,0)$. We emphasize the sharp distinction established in Sec. 2.3:
- **Sampled physical dynamical family $\mathcal{H}_{\rm dyn}$:** Constructed numerically from the universal Peters (1964) track, the circular environmental parabola $(\eta, \kappa_{\max}\eta(1-\eta))$, and coupled $(\dot{a}, \dot{e})$ ODE integrations combining Peters GW decay with environmental hardening ($\kappa \in \{7/3, 10/3\}$) and eccentricity evolution $de/d\ln(1/a) = K_* e(1-e^2)$ across both damping and pumping ($K_* \in \{-2.0, -0.5, 0.0, 0.2, 0.4, 1.0\}$). Even strong environmental circularization ($K_* < 0$) never exceeds $\mathcal{R}_{\rm Peters}^{\max} = 1.63294$ because environmental damping acts only where $\eta_{\rm gw}$ is small. Across $\Delta\beta \in [-0.40, +2.50]$ ($\gamma \in [1.83, 4.73]$), the pure Peters hull coincides with $\mathcal{H}_{\rm dyn}$ to $< 2\times 10^{-3}$ ($\mathcal{R}_{\max}(0) = 1.63275$, $\mathcal{R}_{\max}(\gamma=3.51) = 1.44029$, $\mathcal{R}_{\max}(\gamma=3.20) = 1.28756$). **All `DynHull` bounds below are explicitly restricted to this sampled dynamical family.**
- **Arbitrary smooth eccentricity $e(f_{\rm orb})$:** By Sec. 2.3, there is no single-frequency slope restriction beyond $\mathcal{R}(f_*) \le \mathcal{R}_{\rm abs} = 2.215421$ (or $\mathcal{R}_{\rm dec}^{\sup} = 2.203514$ for $de/df_{\rm orb} \le 0$).

For a two-component background $h_{c,\rm tot}^2 = h_{c,\rm SMBHB}^2 + h_{c,\rm cosmo}^2$ with $r_{\rm tot} \equiv A_{\rm eff,tot}(f_*)^2/A_{\rm ref}^2$, cosmological energy fraction $f_c$, and causal cosmological tilt $\beta_c \le 3$ ($\Delta\beta_c \le \Delta\beta_{c,\max} = 7/3$), circular SMBHBs satisfy feasibility iff $u \equiv 1 - f_c \le \min(1, 1/r_{\rm tot})$ and $\kappa_{\max} r_{\rm tot} u^2 - (\kappa_{\max} - \Delta\beta_{c,\max})u + (\Delta\beta_{\rm tot} - \Delta\beta_{c,\max}) \le 0$; $\mathcal{H}_{\rm dyn}$ feasibility is evaluated directly from hull facet inequalities; and arbitrary-$e$ feasibility reduces to $f_{\rm cosmo,arb\text{-}e}^{\min} = \max(0, 1 - \mathcal{R}_{\rm abs}/r_{\rm tot})$. All updated results against Mingarelli v2 ($A_{\rm ceil}^{\rm LM24} = 3.76\times 10^{-15}$, lower 90% CI $3.20\times 10^{-15}$, benchmark $2.11\times 10^{-15}$) and SZQ24 ($2.05\times 10^{-15}$) are tabulated with explicit evaluation frequencies in the Verification output below.

---

### 4. Proof of Theorem 3 (Poisson–Chernoff and 3D Euclidean Pareto-Cone Anisotropy Bounds)

#### 4.1 Exact Coupling Between Realization Fluctuations and Shot-Noise Anisotropy
For a Poisson point process of discrete SMBHBs on $(0,\infty) \times S^2$ with squared-strain contributions $\{x_i\}$ and unit-rescaled mean $\mu = \int_0^\infty x\,\Lambda(dx) = 1$, define $X = \sum_i x_i$, $Y = \sum_i x_i^2$, $Z_4 = \sum_i x_i^4$. For isotropic independent sky positions $\{\hat{\Omega}_i\}$, the spherical-harmonic addition theorem gives $C_\ell / C_0 = [Y + 2\sum_{i<j} x_i x_j P_\ell(\hat{\Omega}_i\cdot\hat{\Omega}_j)]/X^2$ ($\ell \ge 1$), so $\mathcal{A}_{\rm shot} \equiv \mathbb{E}_{\hat{\Omega}}[C_\ell \mid \{x_i\}]/C_0 = Y/X^2$ (clustering adds $C_\ell^{\rm clust} \ge 0$), and the mode-weighted estimator $\widehat{\mathcal{A}}_{\rm bb} \equiv \frac{1}{M}\sum_{\ell=1}^{\ell_{\max}}(2\ell+1)C_\ell/C_0$ ($M = \ell_{\max}(\ell_{\max}+2) = 48$ for $\ell_{\max}=6$) satisfies
$$\mathbb{E}_{\hat{\Omega}}[\widehat{\mathcal{A}}_{\rm bb} \mid \{x_i\}] = \mathcal{A}_{\rm shot}, \qquad \mathrm{Var}_{\hat{\Omega}}[\widehat{\mathcal{A}}_{\rm bb} \mid \{x_i\}] = \frac{2}{M}\frac{Y^2 - Z_4}{X^4} \;\le\; \frac{2}{M}\mathcal{A}_{\rm shot}^2.$$

#### 4.2 Distribution-Free 2D Poisson–Chernoff Bound (Theorem 3a)
**Lemma (Tangency Inequality):** For every $R > 1$, let $a = 2\ln R - 1 + R^{-1} > 0$ and $b = \ln R - 1 + R^{-1} > 0$. Then $g(u) \equiv e^{au - bu^2} - 1 - (R-1)u \le 0$ for all $u \ge 0$, with $g(0)=g(1)=g'(1)=0$.

*Proof:* Direct evaluation gives $g(0) = g(1) = g'(1) = 0$. The second derivative $g''(u) = [(a-2bu)^2 - 2b]e^{au-bu^2}$ changes sign at $u_\pm = (a \pm \sqrt{2b})/(2b)$, so $g$ is convex on $[0, u_-]$, concave on $[u_-, u_+]$, and convex on $[u_+, \infty)$. At $u=1$, $(a-2b)^2 - 2b = (1-R^{-1})^2 - 2(\ln R - 1 + R^{-1}) \equiv q(R)$ has $q(1)=0$ and $q'(R) = -2(R-1)^2/R^3 < 0$, so $1 \in (u_-, u_+)$. Concavity on $[u_-, u_+]$ forces $g \le 0$ there (hence $g(u_\pm) \le 0$); convexity on $[0, u_-]$ with $g(0)=0, g(u_-)\le 0$ forces $g \le 0$ on $[0, u_-]$; and on $[u_+, \infty)$, $a - 2bu \le -\sqrt{2b} < 0$ gives $g'(u) < -(R-1) < 0$, so $g$ strictly decreases from $g(u_+) \le 0$. $\square$

Setting $x_* = \mathcal{A}_{\rm UL} r$, $\theta = a(r)/x_*$, $\phi = b(r)/x_*^2$ in Campbell's theorem gives $\ln\mathbb{E}[e^{\theta X - \phi Y}] \le (1 - r^{-1})/\mathcal{A}_{\rm UL}$ for *any* unit-mean Poisson intensity $\Lambda$. On $\mathcal{E}(r, r_{\rm next}) = \{X \in [r, r_{\rm next}], Y \le \mathcal{A}_{\rm UL} X^2\}$, the concave parabola $P(X) = \theta X - \phi\mathcal{A}_{\rm UL}X^2$ satisfies $P(X) \ge P(r) = (\ln r)/\mathcal{A}_{\rm UL}$ up to $r_{\rm next} = r\ln r / (\ln r - 1 + r^{-1}) > r$. Markov's inequality yields $\mathbb{P}(\mathcal{E}(r, r_{\rm next})) \le \exp(-(\ln r - 1 + r^{-1})/\mathcal{A}_{\rm UL})$; iterating $R_0 = R, R_{k+1} = r_{\rm next}(R_k)$ and summing proves Theorem 3a. A single-atom Poisson process at $x_* = \mathcal{A}_{\rm UL}R$ with rate $1/(\mathcal{A}_{\rm UL}R)$ asymptotically saturates the exponent.

#### 4.3 Mass-Function-Free 3D Euclidean Pareto-Cone Bound (Theorem 3b)
In homogeneous 3D Euclidean space, any chirp-mass subpopulation generates the unit-mean Pareto intensity $\frac{\sqrt{x_0}}{2}x^{-5/2}\mathbf{1}_{x\ge x_0}$, so any SMBH mass function lies in its convex cone. Writing $\phi = \theta^2/c$ ($c>0$) and $x=(c/\theta)w$ yields $\ln\mathbb{E}[e^{\theta X - \phi Y}] \le \theta H_{\rm eucl}(c)$ where $H_{\rm eucl}(c) \equiv \sup_{w_0>0} \frac{\sqrt{w_0}}{2c}\int_{w_0}^\infty (e^{c(w-w^2)}-1)w^{-5/2}\,dw \ge 1$, with $H_{\rm eucl}(c) \equiv 1$ for $c \le c_{\rm crit} = 6.186846$. Optimizing $\theta(r - H) - \frac{\theta^2}{c}\mathcal{A}_{\rm UL}r^2$ gives $\theta^* = \frac{c(r-H)}{2\mathcal{A}_{\rm UL}r^2}$, interval endpoint $r_{\rm next} = r\frac{r+H}{r-H}$, and interval bound $\exp(-\frac{c(1-H/r)^2}{4\mathcal{A}_{\rm UL}})$. Iterating and summing proves Theorem 3b (which also bounds realistic flat-$\Lambda$CDM merger-rate evolutions, verified in `verify.py`).

---

### 5. Proof of Theorem 4 (Exact Spectral Curvature Ceiling, Stieltjes Analyticity Obstruction, Variable-$\kappa$ Subordination, and Primal–Dual LP Power-Law Frontier)

#### 5.1 Theorem 4a: Exact Variable-$\kappa$ Curvature Ceiling and Zero-Curvature Bound
Consider *any* population mixture of circular environmentally hardened SMBHBs with arbitrary transition frequencies $f_t(\theta) \in [0, \infty]$ and arbitrary variable hardening exponents $\kappa(\theta) \in [0, \kappa_{\max}]$. At fixed frequency $f_*$, denote $\eta \equiv \eta_{\rm gw}(f_*;\theta) \in [0, 1]$, $\tilde{\kappa} \equiv \kappa(\theta)/\kappa_{\max} \in [0, 1]$, $\bar{\eta} \equiv \mathbb{E}[\eta]$, and $s \equiv \Delta\beta(f_*)/\kappa_{\max} \in (0, 1)$, so that $\mathbb{E}[\tilde{\kappa}\eta(1-\eta)] = s\bar{\eta}$. Differentiating $\frac{d\eta}{d\ln f} = \kappa_{\max}\tilde{\kappa}\eta(1-\eta)$ once more yields
$$\frac{1}{\kappa_{\max}^2}\frac{d^2\bar{\eta}}{d(\ln f)^2} = \mathbb{E}\bigl[\tilde{\kappa}^2\eta(1-\eta)(1-2\eta)\bigr].$$
Using the exact pointwise decomposition (since $\tilde{\kappa}(1-\tilde{\kappa})\eta(1-\eta) \ge 0$ everywhere on $[0,1]^2$)
$$\tilde{\kappa}^2\eta(1-\eta)(1-2\eta) = \tilde{\kappa}\eta(1-\eta) - \tilde{\kappa}(1-\tilde{\kappa})\eta(1-\eta) - 2\tilde{\kappa}^2\eta^2(1-\eta) \;\le\; \tilde{\kappa}\eta(1-\eta) - 2\tilde{\kappa}^2\eta^2(1-\eta)$$
and applying the Cauchy–Schwarz inequality to $X = \tilde{\kappa}\eta\sqrt{1-\eta}$ and $Y = \sqrt{1-\eta}$,
$$\mathbb{E}\bigl[\tilde{\kappa}^2\eta^2(1-\eta)\bigr] \;\ge\; \frac{\bigl(\mathbb{E}[\tilde{\kappa}\eta(1-\eta)]\bigr)^2}{\mathbb{E}[1 - \eta]} = \frac{s^2\bar{\eta}^2}{1 - \bar{\eta}},$$
we obtain
$$\frac{1}{\kappa_{\max}^2}\frac{d^2\ln\bar{\eta}}{d(\ln f)^2} = \frac{1}{\kappa_{\max}^2\bar{\eta}}\frac{d^2\bar{\eta}}{d(\ln f)^2} - s^2 \;\le\; s - \frac{2s^2\bar{\eta}}{1-\bar{\eta}} - s^2 = s\,\frac{1 - s - (1 + s)\bar{\eta}}{1 - \bar{\eta}}.$$
Multiplying by $\kappa_{\max}^2$ proves the sharp curvature ceiling
$$\frac{d^2\ln\Omega_{\rm gw}^{\rm SMBHB}}{d(\ln f)^2}\bigg|_{f_*} \;=\; \frac{d^2\ln\bar{\eta}}{d(\ln f)^2}\bigg|_{f_*} \;\le\; \kappa_{\max}\,\Delta\beta\,\frac{1 - s - (1+s)\bar{\eta}}{1 - \bar{\eta}}.$$
Equality is attained for *every* $\bar{\eta} \in (0, 1-s]$ by a two-component population placing weight $w_0 = 1 - \frac{1-\bar{\eta}}{1-\eta_*} \in [0, 1)$ in vacuum binaries ($\eta = 1$) and weight $1 - w_0$ in binaries with $\kappa = \kappa_{\max}$ at $\eta_* = \frac{s\bar{\eta}}{1-\bar{\eta}} \in (0, 1-s]$ (for which both $\tilde{\kappa}(1-\tilde{\kappa})\eta(1-\eta) = 0$ and Cauchy–Schwarz equality hold identically). Setting the numerator to zero proves the **zero-curvature ceiling**:
$$\bar{\eta}(f_*) \;>\; \bar{\eta}_{\max}^{\rm zc}(\Delta\beta, \kappa_{\max}) \;\equiv\; \frac{1 - s}{1 + s} \;=\; \frac{\kappa_{\max} - \Delta\beta}{\kappa_{\max} + \Delta\beta} \quad\Longrightarrow\quad \frac{d^2\ln\Omega_{\rm gw}^{\rm SMBHB}}{d(\ln f)^2}\bigg|_{f_*} \;<\; 0.$$
At $\bar{\eta} = \bar{\eta}_{\max}^{\rm zc}$, zero local curvature is realized by $w_0 = \bigl(\frac{1-s}{1+s}\bigr)^2$ and $\eta_* = \frac{1-s}{2}$. Thus, contrary to an unrestricted non-identifiability claim, the upper band $\bar{\eta} \in (\frac{1-s}{1+s}, 1-s]$ of Theorem 2's feasible region is **spectrally separable** from any pure power law by its mandatory downward curvature.

#### 5.2 Theorem 4b: Stieltjes Analyticity Obstruction, Variable-$\kappa$ Subordination, and Primal–Dual LP Finite-Band Frontier
1. **Stieltjes analyticity obstruction ($\varepsilon = 0$):** For any finite-budget circular environmentally hardened population with variable $\kappa(\theta) \in (0, \kappa_{\max}]$, first set $z = f^{\kappa_{\max}} > 0$ and $\alpha = \kappa'/\kappa_{\max} \in (0, 1)$. Cauchy's Stieltjes inversion along the negative real axis yields the exact probability-measure representation
   $$\frac{1}{1 + (f_t/f)^{\kappa'}} = \frac{z^\alpha}{z^\alpha + c} = \int_0^\infty \frac{z}{z + t}\,\frac{c\sin(\pi\alpha)}{\pi}\frac{t^{\alpha - 1}}{t^{2\alpha} + 2c t^\alpha\cos(\pi\alpha) + c^2}\,dt \qquad (c \equiv f_t^{\kappa'}),$$
   where the density is strictly positive and integrates to $1$ on $(0, \infty)$. Hence *every* variable-$\kappa$ mixture with $\kappa(\theta) \in (0, \kappa_{\max}]$ is equivalently a nonnegative Stieltjes mixture of $\kappa = \kappa_{\max}$ kernels: $\bar{\eta}(f) = \int_0^\infty \frac{z}{z + t}\,d\mu(t)$ with $\int d\mu \le 1$. This function extends holomorphically to $\mathbb{C} \setminus (-\infty, 0]$ and satisfies $0 \le \bar{\eta}(f) \le 1$ on $(0, \infty)$. If $\bar{\eta}(f) = C f^{\Delta\beta} = C z^{\Delta\beta/\kappa_{\max}}$ ($C > 0, \Delta\beta > 0$) on any non-degenerate interval $[f_1, f_2]$, the identity theorem forces $\bar{\eta}(f) = C f^{\Delta\beta}$ for all $f > 0$, contradicting $\bar{\eta}(f) \le 1$ as $f \to \infty$. Thus **exact ($\varepsilon = 0$) power-law mimicry is impossible on any finite band**.
2. **Primal–dual LP frontier ($\varepsilon > 0$):** For any tolerance $\varepsilon > 0$ on $[f_1, f_2]$ ($\rho = f_2/f_1$), maximizing $\bar{\eta}_{\rm geom} = \rho^{\Delta\beta/2}\bar{\eta}(f_1)$ subject to $\int d\mu \le 1$, $\bar{\eta}(f_2) = \rho^{\Delta\beta}\bar{\eta}(f_1)$, and $(1-\varepsilon)C(f_i/f_{\rm geom})^{\Delta\beta} \le \bar{\eta}(f_i) \le (1+\varepsilon)C(f_i/f_{\rm geom})^{\Delta\beta}$ on a frequency grid $\{f_i\}_{i=1}^{n_f}$ is a linear program. Its primal solution gives an explicit sparse population ($4\text{--}8$ discrete $f_t$ atoms) verified across 400 frequencies in $[f_1, f_2]$. Crucially, by LP duality, any nonnegative dual multipliers $(y_u, y_l)$ and free multiplier $\mu_{\rm eq}$ satisfying $\sum_i [(1-\varepsilon)y_{l,i} - (1+\varepsilon)y_{u,i}](f_i/f_{\rm geom})^{\Delta\beta} = 0$ produce a rigorous **continuum upper bound** valid for *every* measurable population on $f_t \in [0, \infty)$ (and by Stieltjes subordination, every $\kappa(\theta) \in (0, \kappa_{\max}]$):
   $$\bar{\eta}_{\rm geom} \;\le\; \sup_{f_t \ge 0}\left[\rho^{\Delta\beta/2}K(f_1, f_t) + \sum_{i=1}^{n_f}(y_{l,i} - y_{u,i})K(f_i, f_t) - \mu_{\rm eq}\bigl(K(f_2, f_t) - \rho^{\Delta\beta}K(f_1, f_t)\bigr)\right],$$
   which we evaluate on 20,000 points across $f_t \in [0, \infty)$ in `verify.py` and verify matches the primal optimum to $< 2\times 10^{-4}$ in every case.
3. **Closed-form Euler-reflection lower bound & Peters eccentric LP:** As a closed-form analytical baseline for $\varepsilon \to 0$, the truncated scale-free distribution $w(f_t) = \Delta\beta f_t^{\Delta\beta-1}/f_{t,\max}^{\Delta\beta}$ on $[0, f_{t,\max}]$ yields $\bar{\eta}(f) \sim \frac{\pi\Delta\beta/\kappa}{\sin(\pi\Delta\beta/\kappa)}(f/f_{t,\max})^{\Delta\beta}$ via Euler's reflection formula ($\bar{\eta} = 0.0801$ at $\varepsilon = 0.885\%$ for $\gamma = 3.20, \kappa = 10/3, \rho = 5$). The LP-optimal sparse construction improves this by $3.42\times$ in power at $\varepsilon = 1\%$ ($\bar{\eta}_{\rm geom}^{\rm PL} = 0.2736$) and reaches $0.3285$ at $\varepsilon = 5\%$ ($2.16\times 10^{-15}$ at $A_{\rm ceil}=3.76\times 10^{-15}$). Applying the same primal LP to mixtures of universal Peters (1964) tracks over characteristic frequency $f_c$ yields the even higher eccentric power-law mimicry frontier $\mathcal{R}_{\rm geom}^{\rm PL}$ tabulated below.

## Verification

`/workspace/submission/PC-000060/verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; deterministic fixed seeds; no network) independently verifies every analytical identity, numerical bound, dual certificate, and table in `SOLUTION.md` via explicit assertions:
- **Theorem 1:** Exact small-$e$ coefficients ($29/192$, $729/64$, $-277/24$), $\delta_* = 6.13213422$, $\Psi_\delta(e) \le 1$, monotonicity of $\Phi(e)$, parabolic normalization ($10^{-10}$) and asymptotics, Richardson-extrapolated Peters peak ($1.632940$), spectral-moment inequality at $\delta=0.25$, $\mathcal{R}_{\rm abs} = 2.215421$, $\mathcal{R}_{\rm dec}^{\sup} = 2.203514$, explicit smooth $C^1$ PCHIP arbitrary ($2.1671$) and circularizing ($2.1552$) zero-tilt constructions, explicit tilted circularizing constructions at $\gamma=3.20$ and $\gamma=5.33$, DP non-decreasing bound ($1.0119065$), tightened step-envelope broadband constant $C_{\rm band} = 2.097907$, and Phinney–Mingarelli v2 scaling checks.
- **Theorem 2:** 1,500 random multi-component mixtures + exact saturation for single-freq and finite-band logistic bounds; updated Mingarelli v2 ceilings; sampled dynamical convex hull $\mathcal{H}_{\rm dyn}$ including coupled $(\dot{a}, \dot{e})$ ODEs across $K_* \in [-2, +1]$; 22-scenario $f_{\rm cosmo}^{\min}$ table with explicit frequencies comparing `Circ(7/3)`, `Circ(10/3)`, `DynHull`, and `Arb-e` (plus historical v1 diagnostic); and finite-band merger-factor inflation $f_{\rm merge}^{\min}$.
- **Theorem 3:** Tangency lemma, $c_{\rm crit} = 6.186846$, Theorems 3a & 3b across $\mathcal{A}_{\rm UL} \in \{0.20, 0.10, 0.05\}$ and $R \in \{1.294, 1.371, 1.50, 2.00, 2.25, 3.00, 4.00\}$, flat-$\Lambda$CDM merger-rate checks, 100,000-draw Monte Carlo at $R = 1.371$ and $R = 2.25$, and sky-variance identity ($M = 48$).
- **Theorem 4:** Variable-$\kappa$ curvature ceiling across 5,000 random mixtures + 2-atom saturation; Stieltjes probability subordination ($< 10^{-12}$); primal–dual LP power-law frontiers with 20,000-point continuum dual certificates (gap $< 2\times 10^{-4}$) and 400-point primal verification across 5-bin and 14-bin bands; Peters eccentric LP frontiers; and Euler-reflection baseline.

Exact verbatim output of `python3 /workspace/submission/PC-000060/verify.py`:

```text
==============================================================================
THEOREM 1: ECCENTRICITY-ENVIRONMENT TRANSFER & SPECTRAL-MOMENT CEILINGS
==============================================================================
Exact small-e coefficients: c1 = 29/192 = 0.15104167, c3 = 729/64 = 11.39062500, c2 = -277/24 = -11.54166667
Phi(e) = 1 + (-2.609229) e^2 + O(e^4)
Critical spectral-moment exponent delta_* = 6.13213422
Phi(e) check: Phi(0.00)=1.00000, Phi(0.10)=0.97450, Phi(0.30)=0.80451, Phi(0.70)=0.33577, Phi(0.95)=0.05502
Parabolic P(z) norm = 1.0000000000; lim_{e->1} Phi(e)/(1-e) = 1.09797068
Parabolic harmonic peak: lim_{n->inf} n*M_n = 0.79738837 at z_max = 2.03315386
Universal Peters peak: R_Peters^max = 1.632940 (sqrt = 1.277865) at x_peak = 7.1027
Reddest Peters shoulder: dbeta_min = -0.5903 (gamma_max = 4.9236) at x = 11.0689
Bluest Peters rising edge: dbeta_max = +3.1581 (gamma_min = 1.1752) at x = 1.2617
Spectral-moment check (delta=0.25, X=60): Peters=11.23104 <= CircVac=13.21623 (ratio=0.84979)
Absolute trajectory-free ceiling: R_abs = 2.215421 (sqrt = 1.488429; tail bracket [2.215228, 2.215613])
Circularizing (de/df_orb <= 0) supremum: R_dec^sup = R_abs - 2^(2/3)*M_1 = 2.203514 (sqrt = 1.484424)
Smooth C^1 arbitrary e(f_orb) (N=200):       R(f*) = 2.167122, dbeta(f*) = -4.59e-09
Smooth C^1 circularizing (de/df<=0, N=200): R(f*) = 2.155215, dbeta(f*) = -4.62e-09
Smooth circularizing blue tilt (gamma=3.20):    R(f*) = 2.152596, dbeta(f*) = +1.1333
Smooth circularizing red tilt  (gamma=5.33):    R(f*) = 2.152499, dbeta(f*) = -1.0000
Monotone non-decreasing e(f_orb) ceiling (DP + tail): R_nondec = 1 + 2^(2/3)*M_1 = 1.0119065 (sqrt = 1.0059357)
Tightened trajectory-free broadband constant: C_band = 2.097907 (beats R_abs=2.2154 for f2/f1 > 5.619)
Broadband logarithmic-average Peters ceiling vs tightened trajectory-free bound:
  f2/f1= 2.0: R_bar_Peters^max = 1.56106 (sqrt=1.24943), trajectory-free <= 4.02664 (sqrt=2.00665)
  f2/f1= 5.0: R_bar_Peters^max = 1.37073 (sqrt=1.17078), trajectory-free <= 2.30350 (sqrt=1.51773)
  f2/f1=10.0: R_bar_Peters^max = 1.27127 (sqrt=1.12751), trajectory-free <= 1.91111 (sqrt=1.38243)
  f2/f1=14.0: R_bar_Peters^max = 1.23828 (sqrt=1.11278), trajectory-free <= 1.79495 (sqrt=1.33976)
  f2/f1=30.0: R_bar_Peters^max = 1.18574 (sqrt=1.08892), trajectory-free <= 1.61681 (sqrt=1.27154)
Phinney-Mingarelli exact identity (M=1e9 Msun, q=1, eps=1/48): A = 2.311412e-15 (rel diff = 2.73e-15)
Mingarelli v2 (arXiv:2601.18859v2) consistency: bench=2.11e-15, 1-gen max=2.29e-15, ceiling=3.76e-15

==============================================================================
THEOREM 2: SLOPE-DEPENDENT CEILINGS, DYNAMICAL HULL vs ARB-e, MINGARELLI v2
==============================================================================
Verified single-freq and finite-band logistic bounds across 1,500 random mixtures + exact saturation.

Circular environmentally hardened strain ceiling at gamma = 3.20 (NG15 DMX median) [A_ceil=3.76e-15 | A_bench=2.11e-15]:
  Gas disk (kappa=7/3)            : 1-freq=0.7171 (2.70/1.51), 5-bin=0.5931 (2.23/1.25), 14-bin=0.4638 (1.74/0.98)
  Const t_env (kappa=8/3)         : 1-freq=0.7583 (2.85/1.60), 5-bin=0.6105 (2.30/1.29), 14-bin=0.4695 (1.77/0.99)
  Stellar scattering (kappa=10/3) : 1-freq=0.8124 (3.05/1.71), 5-bin=0.6260 (2.35/1.32), 14-bin=0.4728 (1.78/1.00)

Circular environmentally hardened strain ceiling at gamma = 3.51 (NG15 CNM median) [A_ceil=3.76e-15 | A_bench=2.11e-15]:
  Gas disk (kappa=7/3)            : 1-freq=0.8045 (3.02/1.70), 5-bin=0.6938 (2.61/1.46), 14-bin=0.5761 (2.17/1.22)
  Const t_env (kappa=8/3)         : 1-freq=0.8314 (3.13/1.75), 5-bin=0.7041 (2.65/1.49), 14-bin=0.5789 (2.18/1.22)
  Stellar scattering (kappa=10/3) : 1-freq=0.8678 (3.26/1.83), 5-bin=0.7133 (2.68/1.51), 14-bin=0.5805 (2.18/1.22)

Sampled Dynamical Convex-Hull Frontier R_max(dbeta) vs Arbitrary-e Ceiling R_abs:
  dbeta  | gamma | Circ(7/3) | Circ(10/3) | PurePeters | DynHull(ODE) | Arb-e(R_abs)
  -0.400 |  4.73 |       --- |        --- |    1.56419 |      1.56419 |      2.21542
  +0.000 |  4.33 |   1.00000 |    1.00000 |    1.63275 |      1.63275 |      2.21542
  +0.500 |  3.83 |   0.78571 |    0.85000 |    1.55732 |      1.55732 |      2.21542
  +0.823 |  3.51 |   0.64714 |    0.75300 |    1.44029 |      1.44029 |      2.21542
  +1.000 |  3.33 |   0.57143 |    0.70000 |    1.35786 |      1.35786 |      2.21542
  +1.133 |  3.20 |   0.51429 |    0.66000 |    1.28756 |      1.28756 |      2.21542
  +1.500 |  2.83 |   0.35714 |    0.55000 |    1.06866 |      1.06866 |      2.21542
  +2.000 |  2.33 |   0.14286 |    0.40000 |    0.73582 |      0.73582 |      2.21542
  +2.500 |  1.83 |   0.00000 |    0.25000 |    0.41317 |      0.41317 |      2.21542
  +3.000 |  1.33 |   0.00000 |    0.10000 |    0.14652 |      0.15876 |      2.21542

Exact pivot frequencies: NG15 DMX (A_yr=6.40, g=3.20) -> A_eff=2.40 at f=5.613 nHz; NG15 CNM (A_yr=4.68, g=3.51) -> A_eff=2.10 at f=4.530 nHz; PPTA DR3 (A_yr=3.16, g=3.87) -> A_eff=2.04 at f=4.777 nHz

Single-Frequency f_cosmo^min (ALL causal beta_c <= 3) — UPDATED TO MINGARELLI v2:
  Scenario                               |   f_*   | A_eff | gamma | A_ref | r_tot | C(7/3) | C(10/3) | DynHull | Arb-e
  NG15 DMX fixed (LM24 ceil)             | all f   |  2.40 |  4.33 |  3.76 |  0.41 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 DMX free (LM24 ceil)              | 5.61nHz |  2.40 |  3.20 |  3.76 |  0.41 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 DMX free (LM24 ceil, 5b-geom)     | 4.47nHz |  2.11 |  3.20 |  3.76 |  0.31 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 DMX free (LM24 ceil, f5)          | 10.0nHz |  3.33 |  3.20 |  3.76 |  0.78 |  0.190 |   0.105 |   0.000 | 0.000
  NG15 DMX free (LM24 ceil, f_yr)        | 31.7nHz |  6.40 |  3.20 |  3.76 |  2.90 |  0.655 |   0.655 |   0.440 | 0.235
  NG15 DMX fixed (LM24 -90% ceil)        | all f   |  2.40 |  4.33 |  3.20 |  0.56 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 DMX free (LM24 -90% ceil)         | 5.61nHz |  2.40 |  3.20 |  3.20 |  0.56 |  0.044 |   0.000 |   0.000 | 0.000
  NG15 CNM fixed (LM24 ceil)             | all f   |  2.10 |  4.33 |  3.76 |  0.31 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 CNM free (LM24 ceil)              | 4.53nHz |  2.10 |  3.51 |  3.76 |  0.31 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 CNM free (LM24 ceil, f5)          | 10.0nHz |  2.91 |  3.51 |  3.76 |  0.60 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 CNM free (LM24 ceil, f_yr)        | 31.7nHz |  4.68 |  3.51 |  3.76 |  1.55 |  0.354 |   0.354 |   0.048 | 0.000
  PPTA DR3 fixed (LM24 ceil)             | all f   |  2.04 |  4.33 |  3.76 |  0.29 |  0.000 |   0.000 |   0.000 | 0.000
  PPTA DR3 free (LM24 ceil)              | 4.78nHz |  2.04 |  3.87 |  3.76 |  0.29 |  0.000 |   0.000 |   0.000 | 0.000
  Dai+26 unif-A^2 fixed (LM24 ceil)      | all f   |  1.70 |  4.33 |  3.76 |  0.20 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 DMX fixed (LM24 bench, fm=1)      | all f   |  2.40 |  4.33 |  2.11 |  1.29 |  0.227 |   0.227 |   0.000 | 0.000
  NG15 DMX free (LM24 bench, fm=1)       | 5.61nHz |  2.40 |  3.20 |  2.11 |  1.29 |  0.370 |   0.344 |   0.003 | 0.000
  NG15 CNM fixed (LM24 bench, fm=1)      | all f   |  2.10 |  4.33 |  2.11 |  0.99 |  0.000 |   0.000 |   0.000 | 0.000
  NG15 CNM free (LM24 bench, fm=1)       | 4.53nHz |  2.10 |  3.51 |  2.11 |  0.99 |  0.192 |   0.156 |   0.000 | 0.000
  NG15 DMX fixed (SZQ24 VDF ceil)        | all f   |  2.40 |  4.33 |  2.05 |  1.37 |  0.270 |   0.270 |   0.000 | 0.000
  NG15 DMX free (SZQ24 VDF ceil)         | 5.61nHz |  2.40 |  3.20 |  2.05 |  1.37 |  0.387 |   0.367 |   0.040 | 0.000
  NG15 CNM fixed (SZQ24 VDF ceil)        | all f   |  2.10 |  4.33 |  2.05 |  1.05 |  0.047 |   0.047 |   0.000 | 0.000
  NG15 CNM free (SZQ24 VDF ceil)         | 4.53nHz |  2.10 |  3.51 |  2.05 |  1.05 |  0.215 |   0.185 |   0.000 | 0.000

Historical v1 diagnostic check (A_ceil=1.60, A_eff=2.40, g=13/3): DynHull=0.274, SmoothArb(N=200)=0.037, Arb-e(R_abs)=0.015

Finite-Band Circular Analysis & Merger-Factor Inflation (relative to LM24 A_bench=2.11e-15):
  NG15 DMX 5-bin [2,10] nHz (g=3.20)    : f_geom=4.47nHz, A_geom=2.11e-15, r_ceil=0.315 vs eta_max(7/3,10/3)=(0.352,0.392) [viol=(False,False)], f_merge^min=(2.84,2.55)
  NG15 DMX 14-bin [2,28] nHz (g=3.20)   : f_geom=7.48nHz, A_geom=2.82e-15, r_ceil=0.564 vs eta_max(7/3,10/3)=(0.215,0.224) [viol=(True,True)], f_merge^min=(8.33,8.02)
  NG15 CNM 5-bin [2,10] nHz (g=3.51)    : f_geom=4.47nHz, A_geom=2.09e-15, r_ceil=0.309 vs eta_max(7/3,10/3)=(0.481,0.509) [viol=(False,False)], f_merge^min=(2.04,1.93)
  NG15 CNM 14-bin [2,28] nHz (g=3.51)   : f_geom=7.48nHz, A_geom=2.58e-15, r_ceil=0.472 vs eta_max(7/3,10/3)=(0.332,0.337) [viol=(True,True)], f_merge^min=(4.51,4.44)

==============================================================================
THEOREM 3: POISSON-CHERNOFF & 3D EUCLIDEAN PARETO-CONE ANISOTROPY BOUNDS
==============================================================================
Verified exact tangency lemma g(u) <= 0, g(1) = g'(1) = 0 for all tested R > 1.
3D Euclidean Pareto-cone critical constant (numerical): c_crit = 6.186846

Joint Upward-Fluctuation & Anisotropy Tail Bounds P(X >= R*mu & A_shot <= A_UL):
  [Note: R=1.294 = (2.40/2.11)^2 (LM24 bench); R=1.371 = (2.40/2.05)^2 (SZQ24 ceil);
         R=2.25-4.00 = environmentally suppressed or high-f blue-tilted regimes]
  A_UL |    R  | sqrt(R) | WorstAtom(Exact) | Thm3a(GenPois) | Thm3b(3D-Eucl)
  0.20 | 1.294 |   1.138 |       3.4461e-01 |     8.5909e-01 |     6.6339e-01
  0.20 | 1.371 |   1.171 |       3.0257e-01 |     7.9997e-01 |     5.5509e-01
  0.20 | 1.500 |   1.225 |       2.4351e-01 |     6.9934e-01 |     4.0295e-01
  0.20 | 2.000 |   1.414 |       1.0882e-01 |     3.8493e-01 |     1.1330e-01
  0.20 | 2.250 |   1.500 |       7.4921e-02 |     2.8321e-01 |     6.2931e-02
  0.20 | 3.000 |   1.732 |       2.7543e-02 |     1.1862e-01 |     1.3707e-02
  0.20 | 4.000 |   2.000 |       9.1243e-03 |     4.3365e-02 |     2.8008e-03
  0.10 | 1.294 |   1.138 |       2.5025e-01 |     7.3686e-01 |     4.4007e-01
  0.10 | 1.371 |   1.171 |       2.0052e-01 |     6.3804e-01 |     3.0809e-01
  0.10 | 1.500 |   1.225 |       1.3737e-01 |     4.8611e-01 |     1.6232e-01
  0.10 | 2.000 |   1.414 |       3.1828e-02 |     1.4495e-01 |     1.2796e-02
  0.10 | 2.250 |   1.500 |       1.5841e-02 |     7.7805e-02 |     3.9359e-03
  0.10 | 3.000 |   1.732 |       2.3564e-03 |     1.3316e-02 |     1.8410e-04
  0.10 | 4.000 |   2.000 |       2.7735e-04 |     1.7271e-03 |     7.4899e-06
  0.05 | 1.294 |   1.138 |       1.5173e-01 |     5.4296e-01 |     1.9366e-01
  0.05 | 1.371 |   1.171 |       1.0308e-01 |     4.0710e-01 |     9.4922e-02
  0.05 | 1.500 |   1.225 |       5.2436e-02 |     2.3630e-01 |     2.6347e-02
  0.05 | 2.000 |   1.414 |       3.4543e-03 |     2.1006e-02 |     1.6374e-04
  0.05 | 2.250 |   1.500 |       9.1277e-04 |     6.0512e-03 |     1.5491e-05
  0.05 | 3.000 |   1.732 |       2.2842e-05 |     1.7708e-04 |     3.3888e-08
  0.05 | 4.000 |   2.000 |       3.4521e-07 |     2.9732e-06 |     5.6044e-11

Flat-LCDM check at c=8.174 (H_eucl = 1.078708):
  Constant comoving n(z)=1            : max H_LCDM = 1.041621 <= 1.078708
  Moderate evol (1+z)^2 exp(-z/1.5)   : max H_LCDM = 1.056551 <= 1.078708
  Strong evol (1+z)^3 exp(-z/1.0)     : max H_LCDM = 1.072772 <= 1.078708

Monte Carlo verification (N_mc = 100,000; R = 1.371 [SZQ24], A_UL = 0.20):
  x_min=0.100 (N0=   3.3): P(X>=1.371)=1.7181e-01, P(joint)=2.0580e-02 < Thm3b(5.5509e-01)
  x_min=0.010 (N0=  33.3): P(X>=1.371)=1.0543e-01, P(joint)=4.9980e-02 < Thm3b(5.5509e-01)
  x_min=0.001 (N0= 333.3): P(X>=1.371)=4.2970e-02, P(joint)=2.7160e-02 < Thm3b(5.5509e-01)

Monte Carlo verification (N_mc = 100,000; R = 2.250 [Env/Suppr], A_UL = 0.20):
  x_min=0.100 (N0=   3.3): P(X>=2.250)=6.1700e-02, P(joint)=2.8400e-03 < Thm3b(6.2931e-02)
  x_min=0.010 (N0=  33.3): P(X>=2.250)=2.3160e-02, P(joint)=1.2200e-03 < Thm3b(6.2931e-02)
  x_min=0.001 (N0= 333.3): P(X>=2.250)=7.8700e-03, P(joint)=2.2000e-04 < Thm3b(6.2931e-02)

Exact sky-variance check (l=1..6, M=48): E[A_bb]=0.29960 (exact 0.30000), Var[A_bb]=0.001812 (exact 0.001853)

==============================================================================
THEOREM 4: EXACT CURVATURE CEILING & PRIMAL-DUAL LP POWER-LAW FRONTIER
==============================================================================
Verified exact variable-kappa curvature bound across 5,000 random mixtures.

Exact Single-Frequency Zero-Curvature Ceiling eta_max^zc = (1-s)/(1+s) vs Thm 2 (1-s):
  Case                              | Thm2 (1-s) | ZeroCurv | sqrt(ZC) | A_zc (3.76) | Curv_max(mid)
  NG15 CNM g=3.51, stellar k=10/3   |     0.7530 |   0.6038 |   0.7771 |    2.92e-15 |       -0.7937
  NG15 DMX g=3.20, stellar k=10/3   |     0.6600 |   0.4925 |   0.7018 |    2.64e-15 |       -1.0003
  NG15 DMX g=3.20, gas k=7/3        |     0.5143 |   0.3462 |   0.5883 |    2.21e-15 |       -0.5797
  Causal FOPT b=3.0, stellar 10/3   |     0.3000 |   0.1765 |   0.4201 |    1.58e-15 |       -1.0721
Verified exact Stieltjes probability subordination for variable kappa in (0, kappa_max] (< 1e-12).

Primal-Dual LP Finite-Band Power-Law Mimicry Frontier (Circular Env; exact endpoint slope):
  Case                              | Thm2  | eps=1% (dual UB, A@3.76) | eps=5% (dual UB, A@3.76) | eps=10% (A@3.76)
  NG15 g=3.20, k=10/3, 5-bin        | 0.392 | 0.2736 (0.2737, 1.97) | 0.3285 (0.3286, 2.16) | 0.3552 (2.24)
  NG15 g=3.20, k=7/3,  5-bin        | 0.352 | 0.2151 (0.2152, 1.74) | 0.2779 (0.2780, 1.98) | 0.3152 (2.11)
  NG15 g=3.20, k=10/3, 14-bin       | 0.224 | 0.1527 (0.1528, 1.47) | 0.1835 (0.1836, 1.61) | 0.1985 (1.68)
  NG15 CNM g=3.51, k=10/3, 5-bin    | 0.509 | 0.4022 (0.4023, 2.38) | 0.4588 (0.4588, 2.55) | 0.4837 (2.62)
  FOPT b=3.0 (g=2.0), k=10/3, 5b    | 0.123 | 0.0509 (0.0510, 0.85) | 0.0757 (0.0758, 1.03) | 0.0918 (1.14)

Key observational comparison (5-bin [2,10] nHz, gamma=3.20, A_ceil=3.76e-15):
  NG15 5-bin r_geom = 0.3149 (A_geom = 2.11e-15) < LP circular stellar 5%-mimic = 0.3285 (2.16e-15)

Peters (1964) Eccentric Mixture Power-Law Mimicry Frontier R_geom^PL (A@3.76e-15):
  NG15 g=3.20, 5-bin          : eps=1%: 0.4953 (2.65), eps=5%: 0.5885 (2.88), eps=10%: 0.6207 (2.96)
  NG15 g=3.20, 14-bin         : eps=1%: 0.2759 (1.98), eps=5%: 0.3260 (2.15), eps=10%: 0.3444 (2.21)
  NG15 CNM g=3.51, 5-bin      : eps=1%: 0.6745 (3.09), eps=5%: 0.7582 (3.27), eps=10%: 0.7756 (3.31)
  FOPT b=3.0 (g=2.0), 5-bin   : eps=1%: 0.0887 (1.12), eps=5%: 0.1389 (1.40), eps=10%: 0.1731 (1.56)

Closed-form Euler-reflection baseline (g=3.20, k=10/3, 5-bin, f_tmax/f2=5): max_err=0.885%, eta_mid=0.0801 (sqrt=0.2830) [vs LP-optimal 0.2736 at 1%: 3.42x higher in power]

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 42.78 s.
==============================================================================
```

## Sources

1. G. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Evidence for a Gravitational-Wave Background*, ApJL 951, L8 (2023), `arXiv:2306.16213v1` (https://arxiv.org/abs/2306.16213).
2. A. Afzal et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Search for Signals from New Physics*, ApJL 951, L11 (2023), `arXiv:2306.16219v1` (https://arxiv.org/abs/2306.16219).
3. G. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Constraints on Supermassive Black Hole Binaries from the Gravitational Wave Background*, ApJL 952, L37 (2023), `arXiv:2306.16220v2` (https://arxiv.org/abs/2306.16220).
4. G. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Search for Anisotropy in the Gravitational-Wave Background*, ApJL 956, L3 (2023), `arXiv:2306.16221v1` (https://arxiv.org/abs/2306.16221).
5. J. Antoniadis et al. (EPTA & InPTA Collaborations), *The second data release from the European Pulsar Timing Array III. Search for gravitational wave signals*, A&A 678, A50 (2023), `arXiv:2306.16214v1` (https://arxiv.org/abs/2306.16214).
6. D. J. Reardon et al. (PPTA Collaboration), *Search for an isotropic gravitational-wave background with the Parkes Pulsar Timing Array*, ApJL 951, L6 (2023), `arXiv:2306.16215v1` (https://arxiv.org/abs/2306.16215).
7. H. Xu et al. (CPTA Collaboration), *Searching for the nano-Hertz stochastic gravitational wave background with the Chinese Pulsar Timing Array Data Release I*, RAA 23, 075024 (2023), `arXiv:2306.16216v1` (https://arxiv.org/abs/2306.16216).
8. M. T. Miles et al. (MPTA Collaboration), *The MeerKAT Pulsar Timing Array: The first search for gravitational waves with the MeerKAT radio telescope*, MNRAS 536, 1489 (2025), `arXiv:2412.01153v1` (https://arxiv.org/abs/2412.01153).
9. B. Goncharov, S. Sardana, A. Sesana et al., *Reading signatures of supermassive binary black holes in pulsar timing array observations*, Nature Communications 16, 9692 (2025), DOI: `10.1038/s41467-025-65450-3`, `arXiv:2409.03627v3` (https://arxiv.org/abs/2409.03627).
10. A. Sesana & D. G. Figueroa, *Nanohertz Gravitational Waves*, Annual Review of Astronomy and Astrophysics 64 (2026), DOI: `10.1146/annurev-astro-122325-025132`, `arXiv:2512.18822v2` (https://arxiv.org/abs/2512.18822).
11. C. M. F. Mingarelli, *Energetic Ceilings and Benchmarks of Astrophysical Gravitational-Wave Backgrounds* (v2, 26 Aug 2026), `arXiv:2601.18859v2` (https://arxiv.org/abs/2601.18859).
12. N. Agarwal et al. (NANOGrav Collaboration), *The NANOGrav 15 yr Data Set: Impacts of Customized Chromatic Noise Models on Gravitational Wave Analyses* (June 2026), `arXiv:2606.28554v1` (https://arxiv.org/abs/2606.28554).
13. B. Dai, M. Zaldarriaga & Y. Ali-Haïmoud, *Prior volume effect inflates the gravitational-wave background in pulsar timing arrays* (Oct 2026), `arXiv:2610.28739v1` (https://arxiv.org/abs/2610.28739).
14. G. Sato-Polito, M. Zaldarriaga & E. Quataert, *Where are NANOGrav's big black holes?*, Phys. Rev. D 110, 063020 (2024), `arXiv:2312.06756v1` (https://arxiv.org/abs/2312.06756).
15. G. Sato-Polito & M. Zaldarriaga, *The distribution of the gravitational-wave background from supermassive black holes*, Phys. Rev. D 111, 023043 (2025), `arXiv:2406.17010v1` (https://arxiv.org/abs/2406.17010).
16. B. Goncharov, G. Sato-Polito, X. Bi & M. Zaldarriaga, *A Joint Optimal Search for Gravitational Waves from Resolved and Unresolved Supermassive Binary Black Holes with Pulsar Timing Arrays* (June 2026), `arXiv:2606.18241v2` (https://arxiv.org/abs/2606.18241).
17. W. G. Lamb & S. R. Taylor, *Spectral Variance in a Stochastic Gravitational-Wave Background From a Binary Population*, ApJL 971, L10 (2024), `arXiv:2407.06270v3` (https://arxiv.org/abs/2407.06270).
18. E. R. Liepold & C.-P. Ma, *Big Galaxies and Big Black Holes: The Massive Ends of the Local Stellar and Black Hole Mass Functions and the Implications for Nanohertz Gravitational Waves*, ApJL 971, L29 (2024), `arXiv:2407.14595v2` (https://arxiv.org/abs/2407.14595), and Erratum, ApJL 1004, L20 (2026), DOI: `10.3847/2041-8213/ae5f96`.
19. J. Ellis, M. Fairbairn, G. Franciolini et al., *What is the source of the PTA GW signal?*, Phys. Rev. D 109, 023522 (2024), `arXiv:2308.08546v2` (https://arxiv.org/abs/2308.08546).
20. E. S. Phinney, *A Practical Theorem on Gravitational Wave Backgrounds* (2001), `astro-ph/0108028v1` (https://arxiv.org/abs/astro-ph/0108028); P. C. Peters & J. Mathews, *Gravitational Radiation from Point Masses in a Keplerian Orbit*, Phys. Rev. 131, 435 (1963), DOI: `10.1103/PhysRev.131.435`; P. C. Peters, *Gravitational Radiation and the Motion of Two Point Masses*, Phys. Rev. 136, B1224 (1964), DOI: `10.1103/PhysRev.136.B1224`.

## Comparison with known results

### Earlier Submissions Audit (`OpenRSI-Foundation/physics-commons`)
GitHub API query (`repo:OpenRSI-Foundation/physics-commons "[PC-60]" in:title` and `PC-000060`) returned only issue `#11470` (the previous version of this submission currently under revision). No other submissions for PC-60 exist in the repository.

### Advances Beyond the 2023–2026 Published Literature
- **Beyond Mingarelli (2026 v2, `arXiv:2601.18859v2`):** Mingarelli v2 derives an LM24 circular-vacuum SMBHB benchmark $A_{\rm bench}^{\rm LM24} = 2.11^{+0.43}_{-0.32}\times 10^{-15}$ and physical ceiling $A_{\rm ceil}^{\rm LM24} = 3.76^{+0.76}_{-0.56}\times 10^{-15}$ (plus parallel SZQ24 VDF ceiling $2.05\times 10^{-15}$), concluding that all published PTA amplitudes fit comfortably under $A_{\rm ceil}^{\rm LM24}$ and inverting NG15 CNM to $f_{\rm merge} = 1.11^{+1.35}_{-0.63}$ assuming $\gamma = 13/3$. Theorem 1 generalizes this circular ceiling to arbitrary eccentricity and dissipative hardening—proving it remains valid for all spectral moments $\delta \in [0, 2/3)$ while quantifying pointwise periapsis pile-up ($\le 1.6329$ on Peters tracks; up to $\mathcal{R}_{\rm abs} = 2.2154$ or $\mathcal{R}_{\rm dec}^{\sup} = 2.2035$ for arbitrary smooth or circularizing $e(f_{\rm orb})$) and proving the tightened trajectory-free broadband bound $1 + 2.0979/\ln(f_2/f_1)$. Theorem 2 confirms that under $A_{\rm ceil}^{\rm LM24} = 3.76\times 10^{-15}$ no single-frequency core-band PTA measurement requires a cosmological component ($f_{\rm cosmo}^{\min} = 0$), while demonstrating that invoking circular environmental hardening to explain a blue tilt ($\gamma = 3.20$ or $3.51$) strictly inflates Mingarelli v2's inferred merger factor $f_{\rm merge}^{\min}$ across 5 bins to $2.55\text{--}2.84$ (NG15 DMX) or $1.93\text{--}2.04$ (NG15 CNM) and clashes with $A_{\rm ceil}^{\rm LM24}$ if an unbroken $\gamma = 3.20$ power law persists to $f \ge 10\,$nHz or across 14 bins.
- **Beyond NANOGrav SMBHB / New Physics (`arXiv:2306.16220`, `2306.16219`, `2606.28554`), Ellis et al. (`arXiv:2308.08546`), Goncharov et al. (`arXiv:2409.03627`), and Dai et al. (`arXiv:2610.28739`):** Prior spectral discrimination relied on parameterized population synthesis (`holodeck`) or prior-sensitive Bayesian odds. Theorems 2 and 4 establish population-agnostic, prior-free boundaries in $(A_{\rm eff}/A_{\rm ceil}, \gamma, d^2\ln\Omega_{\rm gw}/d(\ln f)^2)$: proving analytically that circular environmentally hardened populations MUST bend strictly downward above $\bar{\eta}_{\max}^{\rm zc} = \frac{\kappa_{\max}-\Delta\beta}{\kappa_{\max}+\Delta\beta}$ (e.g. $\bar{\eta} > 0.4925$ at $\gamma = 3.20, \kappa_{\max}=10/3$) and cannot mimic an exact power law on any finite interval, while establishing via continuum-certified primal–dual LP the sharp amplitude frontier $\bar{\eta}_{\rm geom}^{\rm PL}(\varepsilon)$ below which pure-SMBHB mixtures mimic a power law within tolerance $\varepsilon$ (reaching $2.16\times 10^{-15}$ at $\varepsilon=5\%$ for 5-bin circular stellar hardening and $2.88\times 10^{-15}$ for Peters eccentric mixtures, matching NG15's 5-bin $2.11\times 10^{-15}$, whereas 14-bin $\gamma=3.20$ and causal FOPTs $\beta=3$ remain strongly restricted).
- **Beyond Sato-Polito & Zaldarriaga (`arXiv:2406.17010`, `2606.18241`) and Lamb & Taylor (`arXiv:2407.06270`):** Theorem 3 derives the first analytical 2D large-deviation bounds directly coupling heavy-tailed upward Poisson/Pareto amplitude fluctuations $X \ge R\mu$ to broadband shot-noise anisotropy limits $\mathcal{A}_{\rm shot} \le \mathcal{A}_{\rm UL}$, providing a universal dimensionless tool across both current ($\mathcal{A}_{\rm UL} = 0.20$, `arXiv:2306.16221`) and future IPTA DR3 / SKA ($\mathcal{A}_{\rm UL} = 0.10\text{--}0.05$) anisotropy limits whenever a proposed SMBHB mean lies below the observed signal (e.g., against the SZQ24 VDF ceiling at $R = 1.37$, the LM24 one-generation benchmark at $R = 1.29$, or environmentally attenuated circular models at $R \ge 2.25$).
