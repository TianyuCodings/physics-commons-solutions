# PC-60: Astrophysical and cosmological sources of the nanohertz gravitational-wave background

# PC-000060: Population-Agnostic Energetic, Spectral-Slope, Eccentricity, and Shot-Noise Anisotropy Bounds Separating Astrophysical and Cosmological Nanohertz Gravitational-Wave Backgrounds

## Result

We establish four population-agnostic analytical and numerical bounds grounded in leading-order general-relativistic (GR) quadrupole radiation (Peters & Mathews 1963; Peters 1964), Phinney's practical theorem (Phinney 2001), convex geometry, and Poisson point-process large-deviation theory that sharpen and extend the circular energetic ceiling of Mingarelli (2026) and the finite-number SMBHB statistics of Sato-Polito & Zaldarriaga (2024–2026) and Lamb & Taylor (2024):

1. **Eccentricity–Environment Transfer & Spectral-Moment Ceiling (Theorem 1):**
   For any cosmological population of inspiraling supermassive black hole binaries (SMBHBs) in the Newtonian quadrupole regime with arbitrary mass, mass-ratio, and redshift distributions, arbitrary orbital eccentricity trajectory $e(f_{\rm orb}) \in [0, 1)$, and arbitrary dissipative environmental hardening ($\dot{E}_{\rm env} \le 0$, so instantaneous GW energy fraction $\eta_{\rm gw}(f_{\rm orb}) \in [0, 1]$), the emitted spectrum satisfies the exact identity $dE_{\rm gw}/df_r = (dE_{\rm gw}/df_r)_{\rm circ,vac}\,\mathcal{R}(f_r)$ with transfer factor $\mathcal{R}(f_r) = \sum_{n=1}^{\infty} \eta_{\rm gw}(f_r/n)(2/n)^{2/3} g(n, e(f_r/n))/F(e(f_r/n))$.
   - **Integrated spectral-moment ceiling:** Defining $\Psi_\delta(e) \equiv \sum_{n=1}^{\infty} (2/n)^\delta g(n,e)/F(e)$, we prove the exact small-$e$ Taylor expansion $\Psi_\delta(e) = 1 + \bigl[\frac{29}{192}(2^\delta - 1) + \frac{729}{64}((2/3)^\delta - 1)\bigr]e^2 + O(e^4)$, identify the critical exponent $\delta_* = 6.132134\dots$, and verify numerically across $e \in [0, 0.99]$ that $\Psi_\delta(e) \le 1$ for all $\delta \in [0, \delta_*]$ (with $\Phi(e) \equiv \Psi_{2/3}(e)$ strictly decreasing from $1$ to $0$, $\lim_{e\to 1}\Phi(e)/(1-e) = 1.097971$). Consequently, for every $\delta \in [0, 2/3)$ and *any* eccentricity or dissipative hardening history, the weighted spectral moment obeys
     $$\int_0^\infty f^{-\delta}\frac{\Omega_{\rm gw}^{\rm SMBHB}(f)}{f}\,df \;\le\; \int_0^\infty f^{-\delta}\frac{\Omega_{\rm gw}^{\rm circ,vac}(f)}{f}\,df.$$
   - **Refinement of Mingarelli (2026) — pointwise GR periapsis pile-up vs broadband averaging:** Contrary to the circular-inspiral assumption of Mingarelli (2026), GR eccentric circularization (Peters 1964) can exceed the circular energetic ceiling $A_{\rm ceil}$ pointwise via periapsis harmonic pile-up up to a universal pure-GR maximum $\mathcal{R}_{\rm Peters}^{\max} = 1.63294$ ($\sqrt{\mathcal{R}_{\rm Peters}^{\max}} = 1.27787\times$ in strain) at $x_{\rm peak} = f_r/f_c = 7.1027$, accompanied by a falsifiable red-tilted shoulder reaching $\Delta\beta_{\min} = -0.5905$ ($\gamma_{\max} = 4.9238$) at $x = 11.0322$. For completely arbitrary (even non-Peters or discontinuous) eccentricity histories, $\mathcal{R}(f_r) \le \mathcal{R}_{\rm abs} \equiv \sum_{n=1}^{\infty}(2/n)^{2/3}\sup_e [g(n,e)/F(e)] = 2.2154 \pm 0.0002$ ($\sqrt{\mathcal{R}_{\rm abs}} = 1.4884\times$); for monotonically non-decreasing eccentricity ($de/df_{\rm orb} \ge 0$), $\mathcal{R}(f_r) \le 1 + 2^{2/3} M_1 = 1.0119065$ ($\le +0.59\%$ in strain). Across any finite PTA band $[f_1, f_2]$, the logarithmic band average satisfies the exact trajectory-free ceiling $\bar{\mathcal{R}}_{[f_1,f_2]} \le 1 + \frac{3/2^{1/3}}{\ln(f_2/f_1)}$, and on Peters trajectories drops to $\bar{\mathcal{R}}_{\rm Peters}^{\max} = 1.37076$ ($1.1708\times$ strain) across NANOGrav's 5 core bins ($f_2/f_1 = 5$) and $1.23830$ ($1.1128\times$ strain) across 14 bins ($f_2/f_1 = 14$).

2. **Exact Slope-Dependent & Finite-Band Logistic Ceilings, Joint Eccentric–Environmental Convex Hull, and Minimum Cosmological Fraction (Theorem 2):**
   Let $A_{\rm eff}(f) \equiv h_c(f)(f/f_{\rm yr})^{2/3}$ and $\Delta\beta(f) \equiv \frac{13}{3} - \gamma(f) = \frac{d\ln\Omega_{\rm gw}}{d\ln f} - \frac{2}{3}$.
   - **Exact single-frequency and finite-band circular environmental bounds:** For *any* population mixture of circular SMBHBs hardened by dissipative environmental mechanisms $\dot{a}_{\rm env} \propto -a^\nu$ with $\kappa = 2 + \frac{2}{3}\nu \le \kappa_{\max}$ ($\kappa_{\max} = 7/3$ for thin gas disks, $8/3$ for constant hardening time, $10/3$ for Quinlan stellar loss-cone scattering), Cauchy–Schwarz/Jensen concavity yields the exact single-frequency ceiling
     $$\frac{A_{\rm eff}^{\rm SMBHB}(f_*)^2}{A_{\rm ceil}^2} + \frac{\frac{13}{3} - \gamma(f_*)}{\kappa_{\max}} \;\le\; 1$$
     and exact integration of the resulting logistic differential inequality $d\bar{\eta}/d\ln f \le \kappa_{\max}\bar{\eta}(1-\bar{\eta})$ over any band $[f_1, f_2]$ with band-averaged tilt $\overline{\Delta\beta} = \frac{13}{3} - \bar{\gamma}$ yields the sharper, saturated geometric-mean ceiling
     $$\frac{A_{\rm eff,geom}^{\rm SMBHB}(f_1, f_2)^2}{A_{\rm ceil}^2} \;\le\; \left(\frac{f_2}{f_1}\right)^{-\overline{\Delta\beta}/2}\frac{(f_2/f_1)^{\kappa_{\max}} - (f_2/f_1)^{\overline{\Delta\beta}}}{(f_2/f_1)^{\kappa_{\max}} - 1}.$$
     Thus explaining a blue tilt ($\gamma = 3.2$) by environmental hardening *strictly tightens* Mingarelli's (2026) benchmark $A_{\rm ceil} = 1.6 \times 10^{-15}$ to $1.15\times 10^{-15}$ (1-freq) / $0.95\times 10^{-15}$ (5-bin) / $0.74\times 10^{-15}$ (14-bin) for gas disks ($\kappa=7/3$), and to $1.30\times 10^{-15}$ (1-freq) / $1.00\times 10^{-15}$ (5-bin) / $0.76\times 10^{-15}$ (14-bin) for stellar scattering ($\kappa=10/3$).
   - **Joint convex-hull frontier and minimum cosmological energy fraction $f_{\rm cosmo}^{\min}$:** Because $(\bar{\mathcal{R}}, \bar{\mathcal{R}}\,\Delta\beta)$ is linear in the population measure, the achievable region is the 2D convex hull of single-binary tracks. Numerically evaluating the joint hull (Peters + circular environmental hardening + coupled $(\dot{a}, \dot{e})$ ODEs) shows pure Peters trajectories dominate the upper boundary across $\gamma \in [1.83, 4.73]$, with $\sqrt{\mathcal{R}_{\max}}$ dropping from $1.2778$ ($\gamma=13/3$) to $1.1349$ ($\gamma=3.20$) and $0.8580$ ($\gamma=2.33$). For any mixed SMBHB + causal cosmological background ($\beta_c \le 3$), testing against Mingarelli's $A_{\rm ceil} = 1.6 \pm 0.3 \times 10^{-15}$ gives:
     - NANOGrav 15-yr fiducial ($A_{\rm eff}=2.40\times 10^{-15}$, $\gamma=13/3$): $f_{\rm cosmo}^{\min} = 55.6\%$ (circular) or $27.4\%$ (eccentric) at $A_{\rm ceil}=1.6\times 10^{-15}$ ($37.3\%$ circular, $0\%$ eccentric at $+1\sigma$ $A_{\rm ceil}=1.9\times 10^{-15}$).
     - Blue-tilted $A_{\rm eff}=2.40\times 10^{-15}, \gamma=3.20$: $f_{\rm cosmo}^{\min} = 55.6\%$ (circular) or $31.8\%$ (eccentric) at $A_{\rm ceil}=1.6\times 10^{-15}$, remaining $42.2\text{--}43.2\%$ (circular) and $13.3\%$ (eccentric) even at $+1\sigma$ $A_{\rm ceil}=1.9\times 10^{-15}$.
     - Even when revised amplitudes fall *at or below* the circular ceiling ($A_{\rm eff}=1.4\text{--}1.6\times 10^{-15}$ with $\gamma=3.2$), circular environmentally hardened SMBHBs still require $f_{\rm cosmo}^{\min} = 9.1\text{--}28.3\%$, whereas eccentric SMBHBs or $\gamma=13/3$ allow $f_{\rm cosmo}^{\min} = 0$.

3. **Exact 2D Poisson–Chernoff and 3D Euclidean Pareto-Cone Bounds Closing the Upward-Fluctuation Loophole via Anisotropy (Theorem 3):**
   For a Poisson point process of discrete SMBHBs with ensemble mean squared strain $\mu = \mathbb{E}[X]$ and shot-noise broadband anisotropy $\mathcal{A}_{\rm shot} \equiv \mathbb{E}_{\hat{\Omega}}[C_\ell \mid \{x_i\}]/C_0 = \sum_i x_i^2 / (\sum_i x_i)^2$ (clustering adds $C_\ell^{\rm clust} \ge 0$), we prove:
   - **Exact distribution-free bound (Theorem 3a):** Using the proved tangency inequality $e^{au - bu^2} - 1 \le (R-1)u$ ($a = 2\ln R - 1 + R^{-1}$, $b = \ln R - 1 + R^{-1}$) and zero-loss parabolic interval decomposition $R_{k+1} = R_k \ln R_k / (\ln R_k - 1 + R_k^{-1})$,
     $$\mathbb{P}\bigl(X \ge R\mu \;\text{and}\; \mathcal{A}_{\rm shot} \le \mathcal{A}_{\rm UL}\bigr) \;\le\; \sum_{k=0}^{\infty} \exp\!\left(-\frac{\ln R_k - 1 + R_k^{-1}}{\mathcal{A}_{\rm UL}}\right),$$
     with exponent asymptotically saturated by the extremal single-atom Poisson process.
   - **Mass-function-free 3D Euclidean Pareto-cone bound (Theorem 3b):** Restricting to the convex cone of 3D Euclidean $x^{-5/2}\mathbf{1}_{x\ge x_0}$ strain intensities (valid for any black hole mass function, and verified numerically to bound realistic flat-$\Lambda$CDM merger-rate evolutions) yields critical constant $c_{\rm crit} = 6.186846$ and exponentially sharper bounds: for $R = (2.4/1.6)^2 = 2.25$, $\mathbb{P} \le 6.29\times 10^{-2}$ at NANOGrav's published $\mathcal{A}_{\rm UL} = 0.20$ (Monte Carlo across $N_0 \in [3.3, 333]$ yields $p \le 2.6\times 10^{-3}$), plunging to $\le 3.94\times 10^{-3}$ at $\mathcal{A}_{\rm UL} = 0.10$ and $\le 1.55\times 10^{-5}$ at $\mathcal{A}_{\rm UL} = 0.05$. We also prove the exact sky-position variance identity $\mathrm{Var}_{\hat{\Omega}}[\widehat{\mathcal{A}}_{\rm bb} \mid \{x_i\}] = \frac{2}{M}\frac{Y^2 - Z_4}{X^4}$ ($M = 48$ modes for $\ell=1\dots 6$).

4. **Constructive Spectral-Only Non-Identifiability Inside the Feasible Cone (Theorem 4):**
   Using Euler's reflection formula on the Stieltjes hardening kernel, a truncated scale-free transition-frequency distribution $w(f_t) \propto f_t^{\Delta\beta - 1}$ on $[0, f_{t,\max}]$ reproduces *any* cosmological power law $\Omega_{\rm cosmo}(f) \propto f^{2/3 + \Delta\beta}$ with $0 < \Delta\beta < \kappa_{\max}$ (covering $\gamma = 3.2$ to $0.885\%$ max relative error across a $5\times$ PTA band and causal FOPT $\beta = 3$ to $2.19\%$ for $f_{t,\max} = 20 f_2$)—at the price of heavy energetic suppression ($\sqrt{\bar{\eta}} = 0.283$ for $\gamma=3.2$, $0.0197$ for $\beta=3$). Combined with 2025–2026 noise/prior revisions (Goncharov et al. 2025; Dai et al. 2026) that lower inferred PTA amplitudes toward $A_{\rm ceil}$ and restore $\gamma \approx 13/3$, mean power-law spectral fitting alone *cannot* separate SMBHBs from early-Universe sources inside the feasible cone; robust separation requires pushing $(A_{\rm eff}, \gamma)$ outside the Theorem 2 hull or exploiting non-spectral observables (anisotropy via Theorem 3, non-Gaussianity, or resolved CWs).

## Claim

partial result

## Which open part

This addresses the central open theoretical question restated in Sesana & Figueroa (ARAA 2026, Sec. 4, `arXiv:2512.18822`) and posed in NANOGrav 15-yr (`arXiv:2306.16213`, Sec. VI): given the measured nanohertz GWB amplitude, spectral tilt, and isotropy, **when can the background be attributed solely to inspiraling SMBHBs—accounting for arbitrary mass/redshift distributions, orbital eccentricities, environmental hardening, and finite-number Poisson fluctuations—and when do the measurements mathematically require or constrain a cosmological contribution?**

Specifically, we resolve three previously open model-independent sub-questions:
1. Generalizing the circular energetic ceiling of Mingarelli (2026, `arXiv:2601.18859`) to arbitrary orbital eccentricity and dissipative environmental hardening, determining both when eccentricity *can* exceed the circular ceiling (pointwise periapsis pile-up) and when it *cannot* (integrated spectral moments, broadband averages, non-decreasing eccentricity, and blue-tilted spectra).
2. Deriving exact single-frequency, finite-band, and two-component ($f_{\rm cosmo}^{\min}$) separation boundaries in the $(A_{\rm eff}/A_{\rm ceil}, \gamma)$ plane, alongside an explicit constructive proof of spectral-only non-identifiability inside the feasible cone.
3. Quantitatively closing the heavy-tailed Poisson/Pareto upward-fluctuation escape hatch (Sato-Polito & Zaldarriaga 2024; Lamb & Taylor 2024) by proving exact analytical 2D large-deviation bounds directly coupled to published PTA anisotropy upper limits ($C_{\ell > 0}/C_0 < 0.20$, `arXiv:2306.16221`).

What remains open for a full observational resolution of PC-60 is tighter empirical determination of $(A_{\rm eff}, \gamma, C_{\ell>0}/C_0)$ and the local SMBH mass-energy budget (e.g., via IPTA DR3 and future SKA observations), as well as quantifying non-dissipative gas-disk energy injection ($\dot{E}_{\rm env} > 0$, outspiral/stalling) if realized in nature.

## Derivation

### 1. Setup, Conventions, and Physical Assumptions

Consider a cosmological population of inspiraling SMBHBs characterized by rest-frame orbital frequency $f_{\rm orb}$, eccentricity $e \in [0, 1)$, total mass $M = M_1 + M_2$, mass ratio $q = M_2/M_1 \le 1$, symmetric mass ratio $\eta_s = q/(1+q)^2 \le 1/4$, chirp mass $\mathcal{M} = \eta_s^{3/5} M$, and redshift $z$. We adopt the standard PTA spectral conventions:
$$\Omega_{\rm gw}(f) = \frac{2\pi^2}{3 H_0^2} f^2 h_c^2(f), \qquad h_c(f) = A_{\rm eff}(f) \left(\frac{f}{f_{\rm yr}}\right)^{-2/3}, \qquad \gamma(f) \equiv 3 - 2\frac{d\ln h_c}{d\ln f} = 5 - \frac{d\ln \Omega_{\rm gw}}{d\ln f},$$
where $f_{\rm yr} = 1\,\mathrm{yr}^{-1} = 31.688\,$nHz, and define the spectral tilt excess relative to the canonical circular vacuum inspiral ($\gamma = 13/3$, $\beta = d\ln\Omega_{\rm gw}/d\ln f = 2/3$):
$$\Delta\beta(f) \equiv \frac{d\ln \Omega_{\rm gw}}{d\ln f} - \frac{2}{3} = \frac{13}{3} - \gamma(f).$$

Our derivations rely on three explicitly stated physical assumptions (valid across the nanohertz PTA band $f \sim 2\text{--}30\,$nHz, where orbital velocities satisfy $v/c = (\pi G M f_r / c^3)^{1/3} \lesssim 0.1$ for $M \le 10^{10} M_\odot$):
1. **Keplerian binding energy:** $|E_{\rm orb}| = \frac{G M_1 M_2}{2a} = \frac{1}{2} G^{2/3}\mathcal{M}^{5/3}(2\pi f_{\rm orb})^{2/3}$, independent of eccentricity $e$, so $\left|dE_{\rm orb}/df_{\rm orb}\right| = \frac{2^{2/3}\pi^{2/3}}{3} G^{2/3}\mathcal{M}^{5/3} f_{\rm orb}^{-1/3}$.
2. **Leading-order GR quadrupole radiation (Peters & Mathews 1963):** A binary radiates at harmonics $f_r = n f_{\rm orb}$ ($n \in \mathbb{N}$) with power $\dot{E}_{{\rm gw},n} = \dot{E}_{\rm gw,circ}(f_{\rm orb}) g(n,e)$ and total GW luminosity $\dot{E}_{\rm gw} = \sum_{n=1}^{\infty} \dot{E}_{{\rm gw},n} = \dot{E}_{\rm gw,circ}(f_{\rm orb}) F(e)$, where
   $$F(e) = \frac{1 + \frac{73}{24}e^2 + \frac{37}{96}e^4}{(1 - e^2)^{7/2}},$$
   and $g(n,e) \ge 0$ is Peters & Mathews (1963) Eq. (20).
3. **Dissipative orbital hardening:** Total orbital energy loss is $\dot{E}_{\rm orb} = \dot{E}_{\rm gw} + \dot{E}_{\rm env}$ with $\dot{E}_{\rm env} \le 0$ (no net external energy injection into the orbit; note the explicit caveat that sustained circumbinary-disk outspiral/stalling with $\dot{E}_{\rm env} > 0$ could radiate accretion energy into GWs and evade binding-energy budgets). Thus $\dot{f}_{\rm orb} > 0$ and the instantaneous GW radiative fraction satisfies $\eta_{\rm gw}(f_{\rm orb}) \equiv |\dot{E}_{\rm gw}|/(|\dot{E}_{\rm gw}| + |\dot{E}_{\rm env}|) \in [0, 1]$.

Under Phinney's practical theorem (Phinney 2001), for any circular vacuum inspiral up to Schwarzschild ISCO $f_{\rm ISCO}(M) = c^3/(6^{3/2}\pi G M)$, the total Newtonian binding energy radiated is $E_{\rm gw,ISCO} = \frac{1}{12}\eta_s M c^2$ (giving radiative efficiency $\varepsilon_{\rm gw} = 1/48 \approx 0.02083$ for $q = 1$), and $H_0$ cancels identically from Mingarelli's (2026) scaling law via $\rho_c = 3H_0^2/(8\pi G)$:
$$A_{\rm circ,vac}^2 = \frac{H_0^2}{\pi^2} f_{\rm yr}^{-4/3} f_{\rm max}^{-2/3} \frac{\varepsilon_{\rm gw}\rho_{\rm src}}{\rho_c} = \frac{8 G}{3\pi} f_{\rm yr}^{-4/3} f_{\rm max}^{-2/3} \varepsilon_{\rm gw}\rho_{\rm src}.$$
For any general mass, mass-ratio, and redshift distribution, redshift enters through $\frac{1}{1+z}\left.\frac{dE_{\rm gw}}{df_r}\right|_{f_r=f(1+z)}(1+z) = \left.\frac{dE_{\rm gw}}{df_r}\right|_{f_r=f(1+z)} \propto (1+z)^{-1/3} \le 1$, which enters multiplicatively into the nonnegative population weight $w(\theta)\,d\theta \propto \frac{dn}{d\theta} \mathcal{M}^{5/3}(1+z)^{-1/3} d\theta$.

---

### 2. Proof of Theorem 1 (Eccentricity–Environment Transfer & Spectral-Moment Ceilings)

#### 2.1 Master Transfer Representation
During an orbital frequency increment $df_{\rm orb} > 0$, harmonic $n$ radiates energy $dE_{{\rm gw},n} = \dot{E}_{{\rm gw},n}\,dt = \eta_{\rm gw}(f_{\rm orb}) \frac{g(n,e)}{F(e)} \left|\frac{dE_{\rm orb}}{df_{\rm orb}}\right| df_{\rm orb}$. Transforming to rest-frame GW frequency $f_r = n f_{\rm orb}$ ($df_{\rm orb} = df_r/n$) and summing over all harmonics yields the exact representation:
$$\frac{dE_{\rm gw}}{df_r} = \left(\frac{\pi^{2/3}}{3} G^{2/3}\mathcal{M}^{5/3} f_r^{-1/3}\right) \mathcal{R}(f_r), \qquad \mathcal{R}(f_r) \equiv \sum_{n=1}^{\infty} \eta_{\rm gw}(f_r/n) \left(\frac{2}{n}\right)^{2/3} \frac{g\bigl(n, e(f_r/n)\bigr)}{F\bigl(e(f_r/n)\bigr)}.$$
The prefactor is identically $(dE_{\rm gw}/df_r)_{\rm circ,vac}$, so $\mathcal{R}(f_r) = h_c^2(f_r)/h_{c,\rm circ,vac}^2(f_r)$ for a single binary, and for any population with normalized weight $w(\theta)$, the population-averaged transfer factor is $\bar{\mathcal{R}}(f) = \int w(\theta)\,\mathcal{R}(f(1+z);\theta)\,d\theta$.

#### 2.2 Harmonic Moment Bound $\Psi_\delta(e) \le 1$ and Spectral-Moment Energy Theorem
Define the instantaneous harmonic moment function $\Psi_\delta(e) \equiv \sum_{n=1}^{\infty} (2/n)^\delta \frac{g(n,e)}{F(e)}$. Because $p_n(e) \equiv g(n,e)/F(e)$ is a probability mass function on $\mathbb{N}$ ($\sum_n p_n(e) = 1$), $\delta \mapsto \ln \Psi_\delta(e)$ is convex on $\mathbb{R}$ by Hölder's inequality, with $\Psi_0(e) \equiv 1$.

Expanding the Bessel functions $J_k(z) = \frac{(z/2)^k}{k!}(1 + O(z^2))$ in Peters & Mathews (1963) Eq. (20) at $e \to 0$:
- For $n = 1$: $J_{-1}(e) - 2e J_0(e) + 2 J_1(e) + O(e^3) = -\frac{3}{2}e$, $J_{-1}(e) - 2 J_1(e) + O(e^3) = -\frac{3}{2}e$, and $\frac{4}{3}J_1^2(e) = \frac{1}{3}e^2$, giving $g(1,e) = \frac{1}{32}\left(\frac{9}{4} + \frac{9}{4} + \frac{1}{3}\right)e^2 + O(e^4) = \frac{29}{192}e^2 + O(e^4)$.
- For $n = 3$: $J_1(3e) = \frac{3}{2}e$ dominates both $t_1$ and $t_2$, giving $g(3,e) = \frac{81}{32}\left(\frac{9}{4} + \frac{9}{4}\right)e^2 + O(e^4) = \frac{729}{64}e^2 + O(e^4)$.
- For $n \ge 4$: $g(n,e) = O(e^{2(n-2)}) = O(e^4)$. Since $\sum_n g(n,e)/F(e) = 1$, $g(2,e)/F(e) = 1 - (\frac{29}{192} + \frac{729}{64})e^2 + O(e^4) = 1 - \frac{277}{24}e^2 + O(e^4)$.

Hence we obtain the exact small-$e$ expansion
$$\Psi_\delta(e) = 1 + \left[\frac{29}{192}\left(2^\delta - 1\right) + \frac{729}{64}\left(\left(\frac{2}{3}\right)^\delta - 1\right)\right] e^2 + O(e^4).$$
The $O(e^2)$ coefficient is strictly negative for $\delta \in (0, \delta_*)$ where $\delta_* = 6.13213422\dots$ is the unique positive root. In particular, at $\delta = 2/3$, $\Phi(e) \equiv \Psi_{2/3}(e) = 1 - 2.609229\,e^2 + O(e^4)$. Numerical evaluation across $e \in (0, 0.99]$ confirms $\Psi_\delta(e) \le 1$ for all $\delta \in [0, \delta_*]$ and strict monotonicity of $\Phi(e)$.

In the parabolic limit $e \to 1$ ($\varepsilon \equiv 1 - e \to 0$, $\delta_p \equiv 2\varepsilon$, $z \equiv \frac{n}{3}\delta_p^{3/2}$ fixed), exact Bessel recurrences rewrite the bracketed combinations in $g(n,e)$ purely in terms of $J_n(ne)$ and $J'_n(ne)$:
$$t_1 = 4\left(\frac{1}{e} - e\right)J'_n(ne) - \left(\frac{4}{ne^2} - \frac{2}{n}\right)J_n(ne), \qquad t_2 = 4\left(\frac{1}{e^2} - 1\right)J_n(ne) - \frac{4}{ne}J'_n(ne).$$
Applying Watson's parabolic asymptotics $J_n(ne) \sim \frac{\sqrt{\delta_p}}{\pi\sqrt{3}} K_{1/3}(z)$, $J'_n(ne) \sim \frac{\delta_p}{\pi\sqrt{3}} K_{2/3}(z)$ and $F(e) \sim \frac{425}{96}\delta_p^{-7/2}$ gives the exact parabolic spectral density $g(n,e)/F(e) \sim \delta_p^{3/2} P(z)$:
$$P(z) = \frac{1296}{425\pi^2}\, z^4 \left[\left(K_{2/3}(z) - \frac{1}{6z}K_{1/3}(z)\right)^2 + \left(1 + \frac{1}{108 z^2}\right)K_{1/3}^2(z)\right], \qquad \int_0^\infty 3 P(z)\,dz = 1.$$
From this follow two exact asymptotic limits:
$$\lim_{e\to 1^-} \frac{\Phi(e)}{1 - e} = 2^{5/3} 3^{1/3}\int_0^\infty z^{-2/3} P(z)\,dz = 1.09797068\dots, \qquad \lim_{n\to\infty} n\sup_{e\in [0,1)}\frac{g(n,e)}{F(e)} = \max_{z > 0} 3z P(z) = 0.79738837\dots \quad (z_{\max} = 2.033154).$$

Now apply Tonelli's theorem to the weighted spectral moment for any $\delta \in [0, 2/3)$ and any trajectory $(e(u), \eta_{\rm gw}(u))$ terminating at $f_{\rm orb,max} = f_{\rm max}/2$: changing variables $u = f_r/n$ ($df_r = n\,du$, $f_r^{-1/3-\delta} df_r = n^{2/3-\delta} u^{-1/3-\delta} du$),
$$\int_0^\infty f_r^{-\delta}\frac{dE_{\rm gw}}{df_r}\,df_r = \frac{\pi^{2/3}}{3} G^{2/3}\mathcal{M}^{5/3} \int_0^{f_{\rm max}/2} \eta_{\rm gw}(u)\,\Psi_\delta\bigl(e(u)\bigr)\,(2u)^{-1/3-\delta}\,2\,du \;\le\; \frac{\pi^{2/3}}{3} G^{2/3}\mathcal{M}^{5/3} \frac{f_{\rm max}^{2/3-\delta}}{\frac{2}{3}-\delta} = \int_0^{f_{\rm max}} f_r^{-\delta}\left(\frac{dE_{\rm gw}}{df_r}\right)_{\rm circ,vac} df_r.$$
Integrating over any nonnegative population measure $w(\theta)\,d\theta$ yields the exact population-agnostic spectral-moment ceiling stated in Theorem 1.

#### 2.3 Pointwise Periapsis Pile-Up, Trajectory-Free Ceiling, and Broadband Averaging
1. **Universal Peters (1964) GR circularization ceiling:** Along a purely GW-driven Peters trajectory, $a(e) = a_*\,\sigma(e)$ with $\sigma(e) = \frac{e^{12/19}}{1-e^2}(1 + \frac{121}{304}e^2)^{870/2299}$, so $f_{\rm orb}(e)/f_c = \sigma(e)^{-3/2}$ defines a single universal dimensionless track $e_{\rm P}(u)$ with $1 - e_{\rm P}(u) \sim C_\infty u^{2/3}$ as $u \to 0$ ($C_\infty = \frac{1}{2}(1 + \frac{121}{304})^{870/2299}$). Because every term in $\mathcal{R}(f_r)$ is nonnegative, any finite initial eccentricity $e_0 < 1$ (truncating $u \ge u_0$) or dissipative environment ($\eta_{\rm gw} \le 1$) strictly reduces $\mathcal{R}$ below the universal $e_0 \to 1$ curve $\mathcal{R}_{\rm Peters}(x) = \sum_{n=1}^{\infty} (2/n)^{2/3} g(n, e_{\rm P}(x/n))/F(e_{\rm P}(x/n))$. As $n \to \infty$ at fixed $x$, $z_n = \frac{n}{3}(2(1-e_{\rm P}(x/n)))^{3/2} \to z_\infty(x) \equiv \frac{1}{3}(2C_\infty)^{3/2} x$ is *independent of $n$*—reflecting near-constancy of the periapsis distance $r_p = a(1-e)$ during circularization—so the tail decays as $2^{2/3}\cdot 3 z_\infty(x) P(z_\infty(x)) n^{-5/3}$, summable via the Hurwitz zeta function $\zeta(5/3, N+1)$. Summing exact Bessel terms to $N = 8000$ with $O(N^{-4/3})$ Richardson extrapolation yields the converged numerical maximum $\mathcal{R}_{\rm Peters}^{\max} = 1.632940$ ($\sqrt{\mathcal{R}_{\rm Peters}^{\max}} = 1.277865$) at $x_{\rm peak} = 7.1027$, a red-tilted post-peak shoulder reaching $\Delta\beta_{\min} = -0.5905$ ($\gamma_{\max} = 4.9238$) at $x = 11.0322$, a bluest rising edge $\Delta\beta_{\max} = +3.1570$ at $x = 1.2504$, and exact small-$x$ parabolic scaling $\mathcal{R}_{\rm Peters}(x) \propto z_\infty P(z_\infty) \propto x^{7/3}$ ($\Delta\beta \to 7/3$, $\Omega_{\rm gw} \propto f^3$).
2. **Absolute trajectory-free ceiling:** For completely arbitrary measurable $e: (0,\infty) \to [0,1)$ and $\eta_{\rm gw} \in [0,1]$, taking the termwise supremum gives the convergent bound
   $$\mathcal{R}(f_r) \;\le\; \mathcal{R}_{\rm abs} \equiv \sum_{n=1}^{\infty} \left(\frac{2}{n}\right)^{2/3} M_n, \qquad M_n \equiv \sup_{e\in [0,1)} \frac{g(n,e)}{F(e)} \sim \frac{0.797388}{n}.$$
   Summing $M_1, \dots, M_{300}$ numerically and bracketing the tail via $c_\infty = 0.797388$ and $300 M_{300} = 0.804641$ gives $\mathcal{R}_{\rm abs} \in [2.21523, 2.21561]$ ($\sqrt{\mathcal{R}_{\rm abs}} = 1.4884$).
3. **Monotone non-decreasing eccentricity ($de/df_{\rm orb} \ge 0$):** Here $u_n = f_r/n$ decreases with $n$, enforcing $e_1 \ge e_2 \ge e_3 \ge \dots \ge 0$. Dynamic programming over $n = 1 \dots 250$ augmented by the conservative infinite-tail bound yields $\mathcal{R}_{\rm nondec} = 1 + 2^{2/3} M_1 = 1.0119065$ ($\sqrt{\mathcal{R}_{\rm nondec}} = 1.005936$), attained at $e_1 = 0.368392, e_{n \ge 2} = 0$.
4. **Exact broadband logarithmic average bound:** By Tonelli's theorem on $u = f_r/n$ ($d\ln f_r = d\ln u$),
   $$\int_{f_1}^{f_2} \mathcal{R}(f_r)\,d\ln f_r = \int_0^{f_2} \eta_{\rm gw}(u) \left[\sum_{f_1/u \le n \le f_2/u} \left(\frac{2}{n}\right)^{2/3}\frac{g(n, e(u))}{F(e(u))}\right] \frac{du}{u}.$$
   For $u \in (0, f_1]$, every term has $n \ge f_1/u \implies (2/n)^{2/3} \le (2u/f_1)^{2/3}$ while $\sum_n g(n,e)/F(e) = 1$, giving $\int_0^{f_1} (2u/f_1)^{2/3} du/u = 3/2^{1/3} \approx 2.3811$. For $u \in [f_1, f_2]$, the bracket is bounded by $\Phi(e(u)) \le 1$, contributing $\ln(f_2/f_1)$. Dividing by $\ln(f_2/f_1)$ proves the exact trajectory-free broadband bound
   $$\frac{1}{\ln(f_2/f_1)} \int_{f_1}^{f_2} \mathcal{R}(f)\,d\ln f \;\le\; 1 + \frac{3/2^{1/3}}{\ln(f_2/f_1)},$$
   which converges to $1$ as $f_2/f_1 \to \infty$. Maximizing the logarithmic average of $\mathcal{R}_{\rm Peters}(x)$ directly yields the tighter Peters band ceilings $\bar{\mathcal{R}}_{\rm Peters}^{\max} = 1.37076$ ($f_2/f_1 = 5$) and $1.23830$ ($f_2/f_1 = 14$).

---

### 3. Proof of Theorem 2 (Slope-Dependent & Finite-Band Logistic Ceilings, Convex Hull, and $f_{\rm cosmo}^{\min}$)

#### 3.1 Exact Single-Frequency and Finite-Band Circular Environmental Bounds
For circular binaries hardened by an environmental mechanism $\dot{a}_{\rm env} \propto -a^\nu$ alongside $\dot{a}_{\rm gw} \propto -a^{-3}$, Kepler's law $f_{\rm orb} \propto a^{-3/2}$ gives $\dot{f}_{\rm env}/\dot{f}_{\rm gw} = (f_t/f)^\kappa$ with $\kappa = 2 + \frac{2}{3}\nu > 0$ ($\nu = 1/2 \Rightarrow \kappa = 7/3$ for gas-dominated thin disks; $\nu = 1 \Rightarrow \kappa = 8/3$ for constant hardening time; $\nu = 2 \Rightarrow \kappa = 10/3$ for Quinlan stellar loss-cone scattering). Thus $\eta_{\rm gw}(f;\theta) = \bigl[1 + (f_t(\theta)/f)^{\kappa(\theta)}\bigr]^{-1}$, which satisfies the exact logistic identity
$$\frac{d\eta_{\rm gw}}{d\ln f} = \kappa(\theta)\,\eta_{\rm gw}\bigl(1 - \eta_{\rm gw}\bigr).$$
For any population mixture with normalized weight $w(\theta)$ and $\kappa(\theta) \le \kappa_{\max}$, the population-averaged attenuation $\bar{\eta}(f) = \int w(\theta)\eta_{\rm gw}(f;\theta)\,d\theta$ obeys, by concavity of $\eta \mapsto \eta(1-\eta)$ (equivalently Cauchy–Schwarz $\int w\eta^2 \ge (\int w\eta)^2$):
$$\bar{\eta}(f)\,\Delta\beta(f) = \frac{d\bar{\eta}}{d\ln f} = \int w(\theta)\,\kappa(\theta)\,\eta_{\rm gw}(1 - \eta_{\rm gw})\,d\theta \;\le\; \kappa_{\max}\,\bar{\eta}(f)\,\bigl(1 - \bar{\eta}(f)\bigr).$$
Dividing by $\bar{\eta}(f) > 0$ gives the exact single-frequency ceiling $\bar{\eta}(f) \le 1 - \Delta\beta(f)/\kappa_{\max}$. Since $A_{\rm eff}^{\rm SMBHB}(f)^2 = \bar{\eta}(f) A_\infty^2 \le \bar{\eta}(f) A_{\rm ceil}^2$, this yields $\frac{A_{\rm eff}^{\rm SMBHB}(f)^2}{A_{\rm ceil}^2} + \frac{13/3 - \gamma(f)}{\kappa_{\max}} \le 1$.

Moreover, rewriting the differential inequality as $d\ln\bigl(\frac{\bar{\eta}}{1-\bar{\eta}}\bigr) \le \kappa_{\max}\,d\ln f$ and integrating from $f_1$ to $f_2$ gives the exact finite-band logistic inequality
$$\frac{\bar{\eta}(f_2)}{1 - \bar{\eta}(f_2)} \;\le\; \left(\frac{f_2}{f_1}\right)^{\kappa_{\max}} \frac{\bar{\eta}(f_1)}{1 - \bar{\eta}(f_1)}.$$
Substituting $\bar{\eta}(f_2) = q\,\bar{\eta}(f_1)$ where $q \equiv (f_2/f_1)^{\overline{\Delta\beta}}$ and $\overline{\Delta\beta} \equiv \frac{1}{\ln(f_2/f_1)}\int_{f_1}^{f_2}\Delta\beta(f)\,d\ln f = \frac{13}{3} - \bar{\gamma}$ is the band-averaged tilt (with *no* assumption that $\gamma(f)$ is constant inside $[f_1, f_2]$!), and solving linearly for $\bar{\eta}(f_1)$ yields:
$$\bar{\eta}(f_1) \;\le\; \frac{q_{\max} - q}{q(q_{\max} - 1)}, \qquad \bar{\eta}(f_2) \;\le\; \frac{q_{\max} - q}{q_{\max} - 1}, \qquad \bar{\eta}_{\rm geom} \equiv \sqrt{\bar{\eta}(f_1)\bar{\eta}(f_2)} \;\le\; q^{-1/2}\frac{q_{\max} - q}{q_{\max} - 1}, \qquad q_{\max} \equiv \left(\frac{f_2}{f_1}\right)^{\kappa_{\max}}.$$
As $f_2 \to f_1$, this reduces identically to $1 - \Delta\beta/\kappa_{\max}$; for any $f_2 > f_1$ it is strictly sharper and is saturated exactly by a monochromatic transition frequency $f_t = f_1 [(q-1)/(1 - q/q_{\max})]^{1/\kappa_{\max}}$.

#### 3.2 Joint Convex-Hull Frontier and Two-Component Minimum Cosmological Fraction
For general eccentric and environmentally hardened populations, both $\bar{\mathcal{R}}(f) = \int w(\theta)\mathcal{R}(f;\theta)\,d\theta$ and $\frac{d\bar{\mathcal{R}}}{d\ln f} = \bar{\mathcal{R}}(f)\Delta\beta(f) = \int w(\theta)\frac{d\mathcal{R}(f;\theta)}{d\ln f}\,d\theta$ are linear functionals of $w(\theta)$. Therefore, the set of all achievable pairs $(\bar{\mathcal{R}}, \bar{\mathcal{R}}\,\Delta\beta)$ is precisely the 2D convex hull $\mathcal{H}_{\rm SMBHB}$ of the single-binary curves $\bigl\{(\mathcal{R}, d\mathcal{R}/d\ln f)\bigr\}$ together with $(0,0)$ and $(1,0)$. We construct $\mathcal{H}_{\rm joint}$ numerically from the universal Peters track, the circular environmental parabola $(\eta, \kappa_{\max}\eta(1-\eta))$, and coupled $(\dot{a}, \dot{e})$ ODE integrations combining Peters (1964) GW decay with stellar/gas hardening ($\kappa \in \{7/3, 10/3\}$) and Quinlan eccentricity pumping $de/d\ln(1/a) = K_* e(1-e^2)$ ($K_* \in \{0, 0.2, 0.4\}$). Across $\Delta\beta \in [-0.40, +2.50]$ ($\gamma \in [1.83, 4.73]$), the pure Peters hull coincides with the joint hull to $< 10^{-3}$; only near $\Delta\beta = 3.0$ ($\gamma = 1.33$) do coupled trajectories widen $\mathcal{R}_{\max}$ slightly from $0.14605$ to $0.14991$.

For a two-component background $h_{c,\rm tot}^2 = h_{c,\rm SMBHB}^2 + h_{c,\rm cosmo}^2$ with normalized total squared amplitude $r_{\rm tot} \equiv A_{\rm eff,tot}^2/A_{\rm ceil}^2$, cosmological energy fraction $f_c \equiv h_{c,\rm cosmo}^2/h_{c,\rm tot}^2$, and cosmological tilt $\beta_c \le \beta_{c,\max}$ ($\Delta\beta_c \le \Delta\beta_{c,\max} = 7/3$ for causal sub-horizon early-Universe sources obeying $\Omega_{\rm cosmo} \propto f^{\le 3}$), the SMBHB component supplies $(x, y) = \bigl((1-f_c)r_{\rm tot},\; r_{\rm tot}(\Delta\beta_{\rm tot} - f_c \Delta\beta_c)\bigr) \in s\mathcal{H}_{\rm SMBHB} \subseteq \mathcal{H}_{\rm SMBHB}$ for $s = A_\infty^2/A_{\rm ceil}^2 \in [0, 1]$ (since $(0,0)\in\mathcal{H}_{\rm SMBHB}$ and $\mathcal{H}_{\rm SMBHB}$ is convex). For circular SMBHBs, feasibility over all $\beta_c \le 3$ holds iff $u \equiv 1 - f_c \le \min(1, 1/r_{\rm tot})$ and
$$\kappa_{\max} r_{\rm tot}\, u^2 - (\kappa_{\max} - \Delta\beta_{c,\max})\,u + (\Delta\beta_{\rm tot} - \Delta\beta_{c,\max}) \;\le\; 0,$$
yielding a closed-form quadratic formula for $f_{\rm cosmo}^{\min} = 1 - u_{\max}$; for $\mathcal{H}_{\rm joint}$, $f_{\rm cosmo}^{\min}$ is determined directly from the hull facet inequalities $A_j x + B_j y + C_j \le 0$.

---

### 4. Proof of Theorem 3 (Poisson–Chernoff and 3D Euclidean Pareto-Cone Anisotropy Bounds)

#### 4.1 Exact Coupling Between Realization Fluctuations and Shot-Noise Anisotropy
Consider a Poisson point process of discrete SMBHBs on $(0,\infty) \times S^2$ with squared-strain contributions $\{x_i\}$ (either in a single frequency bin $\Delta f$ or as a broadband frequency-weighted estimator $X = \sum_k w_k \sum_{i\in k} x_{k,i}$, which remains a Poisson process on $(0,\infty)\times S^2$ because disjoint frequency bins of circular binaries are independent) and intensity measure $\Lambda(dx)$ of finite mean $\mu = \int_0^\infty x\,\Lambda(dx)$. Without loss of generality rescale units so $\mu = 1$, and define $X \equiv \sum_i x_i$ and $Y \equiv \sum_i x_i^2$.

For statistically independent isotropic sky positions $\{\hat{\Omega}_i\}$, spherical harmonic coefficients $a_{\ell m} = \sum_i x_i Y_{\ell m}^*(\hat{\Omega}_i)$ satisfy $C_0 = |a_{00}|^2 = X^2/(4\pi)$ and, by the spherical harmonic addition theorem,
$$\frac{C_\ell}{C_0} = \frac{Y + 2\sum_{i < j} x_i x_j P_\ell(\hat{\Omega}_i\cdot\hat{\Omega}_j)}{X^2} \quad (\ell \ge 1).$$
Taking expectation over $\{\hat{\Omega}_i\}$ gives the exact shot-noise anisotropy floor $\mathcal{A}_{\rm shot} \equiv \mathbb{E}_{\hat{\Omega}}[C_\ell \mid \{x_i\}]/C_0 = Y/X^2$ for every $\ell \ge 1$ (any large-scale galaxy clustering adds strictly nonnegative power $C_\ell^{\rm clust} \ge 0$). Moreover, by Legendre orthogonality $\mathbb{E}[P_\ell(\hat{\Omega}_i\cdot\hat{\Omega}_j) P_{\ell'}(\hat{\Omega}_i\cdot\hat{\Omega}_j)] = \frac{\delta_{\ell\ell'}}{2\ell+1}$ and pairwise uncorrelation of distinct source pairs, the mode-weighted broadband estimator $\widehat{\mathcal{A}}_{\rm bb} \equiv \frac{1}{M}\sum_{\ell=1}^{\ell_{\max}}(2\ell+1)C_\ell/C_0$ ($M = \ell_{\max}(\ell_{\max}+2)$; $M = 48$ for $\ell_{\max}=6$) satisfies the exact identity
$$\mathbb{E}_{\hat{\Omega}}\bigl[\widehat{\mathcal{A}}_{\rm bb} \mid \{x_i\}\bigr] = \mathcal{A}_{\rm shot}, \qquad \mathrm{Var}_{\hat{\Omega}}\bigl[\widehat{\mathcal{A}}_{\rm bb} \mid \{x_i\}\bigr] = \frac{2}{M}\frac{Y^2 - Z_4}{X^4} \;\le\; \frac{2}{M}\mathcal{A}_{\rm shot}^2, \qquad Z_4 \equiv \sum_i x_i^4.$$
In the single-dominant-source ("big-jump") limit $x_1 \approx X$, $Z_4 \to Y^2$ and the sky variance vanishes identically.

#### 4.2 Exact Distribution-Free 2D Poisson–Chernoff Bound (Theorem 3a)
**Lemma (Tangency Inequality):** For every $R > 1$, let $a = 2\ln R - 1 + R^{-1} > 0$ and $b = \ln R - 1 + R^{-1} > 0$. Then $g(u) \equiv e^{au - bu^2} - 1 - (R - 1)u \le 0$ for all $u \ge 0$, with equality at $u = 0$ and $u = 1$.

*Proof:* Direct evaluation gives $g(0) = 0$, $g(1) = e^{\ln R} - R = 0$, and $g'(1) = (a - 2b)e^{a-b} - (R-1) = (1 - R^{-1})R - (R-1) = 0$. The second derivative $g''(u) = [(a-2bu)^2 - 2b]e^{au-bu^2}$ has exactly two zeros $u_\pm = (a \pm \sqrt{2b})/(2b)$, so $g$ is convex on $[0, u_-]$, concave on $[u_-, u_+]$, and convex on $[u_+, \infty)$. Evaluating at $u = 1$: $(a - 2b)^2 - 2b = (1 - R^{-1})^2 - 2(\ln R - 1 + R^{-1}) \equiv q(R)$ satisfies $q(1) = 0$ and $q'(R) = -2(R-1)^2/R^3 < 0$ for all $R > 1$, so $g''(1) < 0$ and $1 \in (u_-, u_+)$. On $[u_-, u_+]$, concavity and $g(1) = g'(1) = 0$ imply $g(u) \le 0$ (in particular $g(u_-) \le 0$ and $g(u_+) \le 0$). On $[0, u_-]$, convexity with $g(0) = 0$ and $g(u_-) \le 0$ forces $g(u) \le 0$. On $[u_+, \infty)$, $a - 2bu \le -\sqrt{2b} < 0$, so $g'(u) < -(R-1) < 0$ and $g(u)$ strictly decreases from $g(u_+) \le 0$. $\square$

Now fix $r > 1$, set $x_* \equiv \mathcal{A}_{\rm UL} r$, $\theta = a(r)/x_*$, and $\phi = b(r)/x_*^2$. By Campbell's theorem and the Lemma ($u = x/x_*$), for *any* Poisson intensity $\Lambda$ of unit mean:
$$\ln \mathbb{E}\bigl[e^{\theta X - \phi Y}\bigr] = \int_0^\infty \left(e^{\theta x - \phi x^2} - 1\right)\Lambda(dx) \;\le\; \frac{r - 1}{x_*}\int_0^\infty x\,\Lambda(dx) = \frac{1 - r^{-1}}{\mathcal{A}_{\rm UL}}.$$
On the interval event $\mathcal{E}(r, r_{\rm next}) \equiv \{X \in [r, r_{\rm next}] \text{ and } Y \le \mathcal{A}_{\rm UL} X^2\}$, we have $\theta X - \phi Y \ge P(X) \equiv \theta X - \phi \mathcal{A}_{\rm UL} X^2$. Since $P(X)$ is a concave parabola, it is bounded below by $P(r) = (\ln r)/\mathcal{A}_{\rm UL}$ on the entire interval $[r, r_{\rm next}]$ where $P(r_{\rm next}) = P(r)$, i.e.
$$r_{\rm next} = \frac{\theta}{\phi \mathcal{A}_{\rm UL}} - r = r\,\frac{\ln r}{\ln r - 1 + r^{-1}} > r.$$
Markov's inequality gives $\mathbb{P}(\mathcal{E}(r, r_{\rm next})) \le \exp\bigl(\ln\mathbb{E}[e^{\theta X - \phi Y}] - P(r)\bigr) \le \exp\bigl(-(\ln r - 1 + r^{-1})/\mathcal{A}_{\rm UL}\bigr)$ with *zero exponent loss*. Iterating $R_0 = R$, $R_{k+1} = R_k \ln R_k / (\ln R_k - 1 + R_k^{-1})$ partitions $[R, \infty)$ completely (since $R_{k+1}/R_k > 1$ and $R_k \to \infty$), proving Theorem 3a by countable subadditivity. For a single-atom Poisson process placing rate $\lambda = 1/(\mathcal{A}_{\rm UL} R)$ at $x_* = \mathcal{A}_{\rm UL} R$, $\{X \ge R, Y \le \mathcal{A}_{\rm UL} X^2\} = \{K \ge \lceil 1/\mathcal{A}_{\rm UL} \rceil\}$ has exact Chernoff rate $(\ln R - 1 + R^{-1})/\mathcal{A}_{\rm UL}$, establishing asymptotic sharpness of the exponent.

#### 4.3 Mass-Function-Free 3D Euclidean Pareto-Cone Bound (Theorem 3b)
In a homogeneous 3D Euclidean universe, any SMBHB subpopulation of chirp mass $\mathcal{M}$ and horizon cutoff $D_{\max}$ contributes $x \propto D^{-2}$ over $dV = 4\pi D^2 dD$, producing the universal Pareto intensity $\Lambda(x) = \frac{\sqrt{x_0}}{2} x^{-5/2}\mathbf{1}_{x \ge x_0}$ (normalized to unit mean). Consequently, *any* black hole mass function $\Phi(\mathcal{M})$ generates an intensity in the convex cone $\Lambda(x) = \int \frac{\sqrt{x_0}}{2} x^{-5/2}\mathbf{1}_{x \ge x_0}\,d\nu(x_0)$ with $\int d\nu(x_0) = 1$. Writing $\phi = \theta^2/c$ ($c > 0$) and changing variables $x = (c/\theta)w$, $x_0 = (c/\theta)w_0$ yields
$$\ln \mathbb{E}\bigl[e^{\theta X - \phi Y}\bigr] \;\le\; \theta\, H_{\rm eucl}(c), \qquad H_{\rm eucl}(c) \equiv \sup_{w_0 > 0} \frac{\sqrt{w_0}}{2c}\int_{w_0}^{\infty}\bigl(e^{c(w - w^2)} - 1\bigr) w^{-5/2}\,dw.$$
As $w_0 \to 0^+$, $e^{c(w-w^2)} - 1 \sim c w$ yields $\lim_{w_0\to 0^+} \frac{\sqrt{w_0}}{2c}\int_{w_0}^\infty (e^{c(w-w^2)}-1)w^{-5/2}\,dw = 1$, so $H_{\rm eucl}(c) \ge 1$ for all $c > 0$. Numerically, $H_{\rm eucl}(c) = 1$ identically for $c \le c_{\rm crit} = 6.186846$ and rises smoothly above $1$ for $c > c_{\rm crit}$. Optimizing $\theta(r - H_{\rm eucl}(c)) - \frac{\theta^2}{c}\mathcal{A}_{\rm UL} r^2$ over $\theta > 0$ for any $c$ with $H_{\rm eucl}(c) < r$ gives $\theta^* = \frac{c(r - H)}{2\mathcal{A}_{\rm UL} r^2}$, zero-loss parabolic interval endpoint $r_{\rm next} = \frac{c}{\theta^*\mathcal{A}_{\rm UL}} - r = r\frac{r + H}{r - H} > r$, and interval bound $\exp\bigl(-\frac{c(1 - H/r)^2}{4\mathcal{A}_{\rm UL}}\bigr)$. Iterating $R_k \to R_{k+1}$ and summing gives Theorem 3b (which also strictly bounds flat-$\Lambda$CDM merger-rate populations $(1+z)^{\beta_z} e^{-z/z_0}$, verified in `verify.py`).

In a hybrid background with cosmological energy fraction $f_c$, $\mathcal{A}_{\rm shot} = (1 - f_c)^2 Y_{\rm astro}/X_{\rm astro}^2$, so an isotropic cosmological component dilutes shot-noise anisotropy by $(1 - f_c)^2$.

---

### 5. Proof of Theorem 4 (Constructive Spectral-Only Non-Identifiability)

For circular environmentally hardened SMBHBs with hardening exponent $\kappa > 0$ ($\kappa = 10/3$ for stellar loss-cone scattering, $7/3$ for gas disks) and a target blue spectral tilt $0 < \Delta\beta < \kappa$ (corresponding to any smooth cosmological power law $\Omega_{\rm cosmo}(f) \propto f^{2/3 + \Delta\beta}$, including $\gamma = 3.2 \Leftrightarrow \Delta\beta = 1.133$ and causal FOPTs $\beta = 3 \Leftrightarrow \Delta\beta = 7/3$), consider the normalized scale-free transition-frequency distribution $w(f_t) = \frac{\Delta\beta}{f_{t,\max}^{\Delta\beta}} f_t^{\Delta\beta - 1}$ on $[0, f_{t,\max}]$. Substituting $u = f_t/f$ gives
$$\bar{\eta}(f) = \Delta\beta \left(\frac{f}{f_{t,\max}}\right)^{\Delta\beta} \int_0^{f_{t,\max}/f} \frac{u^{\Delta\beta - 1}}{1 + u^\kappa}\,du.$$
In the limit $f_{t,\max}/f \to \infty$, Euler's reflection formula evaluates the integral in closed form:
$$\int_0^\infty \frac{u^{\Delta\beta - 1}}{1 + u^\kappa}\,du = \frac{\pi}{\kappa\sin(\pi\Delta\beta/\kappa)}, \qquad \bar{\eta}(f) \;\sim\; \frac{\pi\Delta\beta/\kappa}{\sin(\pi\Delta\beta/\kappa)} \left(\frac{f}{f_{t,\max}}\right)^{\Delta\beta},$$
asymptotically reproducing a pure power law $\Omega_{\rm SMBHB}(f) \propto f^{2/3 + \Delta\beta}$ across any finite PTA band $[f_1, f_2]$ with fractional residual $O\bigl((f_2/f_{t,\max})^{\kappa - \Delta\beta}\bigr) \to 0$ as $f_{t,\max}/f_2$ increases—at the energetic cost $\bar{\eta}(f_{\rm mid}) \propto (f_{\rm mid}/f_{t,\max})^{\Delta\beta}$, which remains physically realizable whenever $A_{\rm eff}(f_{\rm mid}) \le \sqrt{\bar{\eta}(f_{\rm mid})}\,A_{\rm ceil}$.

## Verification

`/workspace/submission/PC-000060/verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; deterministic fixed seeds; no network) independently verifies every analytical identity, numerical bound, and table in `SOLUTION.md` via explicit assertions:
- **Theorem 1:** Verifies exact small-$e$ rational coefficients ($29/192$, $729/64$, $-277/24$), $\delta_* = 6.13213422$, $\Psi_\delta(e) \le 1$ across $e \in [0, 0.99]$ and $\delta \in [0, \delta_*]$, strict monotonicity of $\Phi(e)$, parabolic normalization $\int_0^\infty 3 P(z)\,dz = 1$ to $10^{-10}$, asymptotic constants $\lim_{e\to 1}\Phi(e)/(1-e) = 1.09797068$ and $\lim_{n\to\infty} n M_n = 0.79738837$, $O(N^{-4/3})$ Richardson convergence of $\mathcal{R}_{\rm Peters}^{\max} = 1.632940$, spectral-moment inequality at $\delta=0.25$, trajectory-free ceiling $\mathcal{R}_{\rm abs}$, dynamic-programming monotone non-decreasing bound $\mathcal{R}_{\rm nondec} = 1 + 2^{2/3} M_1$, broadband averages, and Phinney–Mingarelli identity ($2.73\times 10^{-15}$ relative diff).
- **Theorem 2:** Stress-tests both the single-frequency and finite-band logistic inequalities across $1{,}500$ random multi-component binary mixtures plus exact saturation; constructs the numerical joint convex hull including coupled $(\dot{a},\dot{e})$ ODEs ($\kappa \in \{7/3, 10/3\}$, $K_* \in \{0, 0.2, 0.4\}$); and tabulates $f_{\rm cosmo}^{\min}$ across 10 observational scenarios.
- **Theorem 3:** Verifies the tangency lemma $g(u) \le 0$ and $g(1)=g'(1)=0$, evaluates Theorems 3a and 3b across $\mathcal{A}_{\rm UL} \in \{0.20, 0.10, 0.05\}$ and $R \in [1.5, 4.0]$, checks three flat-$\Lambda$CDM merger-rate populations against $H_{\rm eucl}(c)$, validates Theorem 3b against $100{,}000$ Monte Carlo draws of the 3D Euclidean Pareto process, and verifies the exact sky-position variance identity for $\ell = 1\dots 6$ ($M=48$ modes).
- **Theorem 4:** Verifies Euler's reflection identity to $10^{-10}$ and computes explicit power-law mimicry errors and energetic attenuation factors across a $5\times$ PTA band.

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
Reddest Peters shoulder: dbeta_min = -0.5905 (gamma_max = 4.9238) at x = 11.0322
Bluest Peters rising edge: dbeta_max = +3.1570 (gamma_min = 1.1764) at x = 1.2504
Spectral-moment check (delta=0.25, X=60): Peters=11.23104 <= CircVac=13.21623 (ratio=0.84979)
Absolute trajectory-free ceiling: R_abs = 2.215421 (sqrt = 1.488429; tail bracket [2.215228, 2.215613])
Monotone non-decreasing e(f_orb) ceiling (DP + tail bound): R_nondec = 1 + 2^(2/3)*M_1 = 1.0119065 (sqrt = 1.0059357)
Broadband logarithmic-average Peters ceiling vs analytic trajectory-free bound:
  f2/f1= 2.0: R_bar_Peters^max = 1.56113 (sqrt=1.24945), trajectory-free <= 4.43520
  f2/f1= 5.0: R_bar_Peters^max = 1.37076 (sqrt=1.17079), trajectory-free <= 2.47946
  f2/f1=10.0: R_bar_Peters^max = 1.27129 (sqrt=1.12752), trajectory-free <= 2.03410
  f2/f1=14.0: R_bar_Peters^max = 1.23830 (sqrt=1.11279), trajectory-free <= 1.90225
  f2/f1=30.0: R_bar_Peters^max = 1.18512 (sqrt=1.08863), trajectory-free <= 1.70008
Phinney-Mingarelli exact identity check (M=1e9 Msun, q=1, eps=1/48): A = 2.311412e-15 (rel diff = 2.73e-15)

==============================================================================
THEOREM 2: SLOPE-DEPENDENT CEILINGS, CONVEX HULL & MINIMUM COSMO FRACTION
==============================================================================
Verified single-freq and finite-band logistic bounds across 1,500 random mixtures + exact saturation!

Circular environmentally hardened strain ceiling factor sqrt(eta_bar_max) at gamma = 3.2:
  Gas disk (kappa=7/3)            : 1-freq=0.7171 (1.15e-15), 5-bin=0.5931 (0.95e-15), 14-bin=0.4638 (0.74e-15)
  Const t_env (kappa=8/3)         : 1-freq=0.7583 (1.21e-15), 5-bin=0.6105 (0.98e-15), 14-bin=0.4695 (0.75e-15)
  Stellar scattering (kappa=10/3) : 1-freq=0.8124 (1.30e-15), 5-bin=0.6260 (1.00e-15), 14-bin=0.4728 (0.76e-15)

Convex-Hull Frontier R_max(dbeta) [numerical; gamma = 13/3 - dbeta]:
  dbeta  | gamma | Circ(7/3) | Circ(10/3) | PurePeters | Joint(P+Env) | sqrt(Joint)
  -0.400 |  4.73 |       --- |        --- |    1.56480 |      1.56480 |     1.25092
  +0.000 |  4.33 |   1.00000 |    1.00000 |    1.63273 |      1.63273 |     1.27778
  +0.500 |  3.83 |   0.78571 |    0.85000 |    1.55761 |      1.55761 |     1.24804
  +1.000 |  3.33 |   0.57143 |    0.70000 |    1.35793 |      1.35793 |     1.16530
  +1.133 |  3.20 |   0.51429 |    0.66000 |    1.28805 |      1.28805 |     1.13492
  +1.500 |  2.83 |   0.35714 |    0.55000 |    1.06912 |      1.06912 |     1.03398
  +2.000 |  2.33 |   0.14286 |    0.40000 |    0.73622 |      0.73622 |     0.85803
  +2.500 |  1.83 |   0.00000 |    0.25000 |    0.41346 |      0.41346 |     0.64301
  +3.000 |  1.33 |   0.00000 |    0.10000 |    0.14605 |      0.14991 |     0.38718

Minimum Cosmological Energy Fraction f_cosmo^min (over ALL causal spectra beta_c <= 3):
  Scenario                 | A_eff | gamma | A_ceil | r_tot | Circ(7/3) | Circ(10/3) | Ecc(Joint)
  NG15 fid (gamma=13/3)    |  2.40 |  4.33 |   1.60 |  2.25 |     0.556 |      0.556 |      0.274
  NG15 fid (+1sig ceil)    |  2.40 |  4.33 |   1.90 |  1.60 |     0.373 |      0.373 |      0.000
  NG15 free-g (med)        |  2.40 |  3.20 |   1.60 |  2.25 |     0.556 |      0.556 |      0.318
  NG15 free-g (+1s ceil)   |  2.40 |  3.20 |   1.90 |  1.60 |     0.432 |      0.422 |      0.133
  PPTA DR3 (gamma=13/3)    |  2.04 |  4.33 |   1.60 |  1.63 |     0.385 |      0.385 |      0.000
  PPTA DR3 (gamma=3.87)    |  2.04 |  3.87 |   1.60 |  1.63 |     0.385 |      0.385 |      0.027
  Revised A=1.8, g=3.2     |  1.80 |  3.20 |   1.60 |  1.27 |     0.363 |      0.335 |      0.000
  Revised A=1.6, g=3.2     |  1.60 |  3.20 |   1.60 |  1.00 |     0.283 |      0.232 |      0.000
  Revised A=1.4, g=3.2     |  1.40 |  3.20 |   1.60 |  0.77 |     0.180 |      0.091 |      0.000
  Revised A=1.6, g=13/3    |  1.60 |  4.33 |   1.60 |  1.00 |     0.000 |      0.000 |      0.000

==============================================================================
THEOREM 3: POISSON-CHERNOFF & 3D EUCLIDEAN PARETO-CONE ANISOTROPY BOUNDS
==============================================================================
Verified exact tangency lemma g(u) <= 0, g(1) = g'(1) = 0 for all tested R > 1.
3D Euclidean Pareto-cone critical constant (numerical): c_crit = 6.186846

Joint Upward-Fluctuation & Anisotropy Tail Bounds P(X >= R*mu & A_shot <= A_UL):
  A_UL |   R  | sqrt(R) | WorstAtom(Exact) | Thm3a(GenPois) | Thm3b(3D-Eucl)
  0.20 | 1.50 |   1.225 |       2.4351e-01 |     6.9934e-01 |     4.0295e-01
  0.20 | 2.00 |   1.414 |       1.0882e-01 |     3.8493e-01 |     1.1330e-01
  0.20 | 2.25 |   1.500 |       7.4921e-02 |     2.8321e-01 |     6.2931e-02
  0.20 | 3.00 |   1.732 |       2.7543e-02 |     1.1862e-01 |     1.3707e-02
  0.20 | 4.00 |   2.000 |       9.1243e-03 |     4.3365e-02 |     2.8008e-03
  0.10 | 1.50 |   1.225 |       1.3737e-01 |     4.8611e-01 |     1.6232e-01
  0.10 | 2.00 |   1.414 |       3.1828e-02 |     1.4495e-01 |     1.2796e-02
  0.10 | 2.25 |   1.500 |       1.5841e-02 |     7.7805e-02 |     3.9359e-03
  0.10 | 3.00 |   1.732 |       2.3564e-03 |     1.3316e-02 |     1.8410e-04
  0.10 | 4.00 |   2.000 |       2.7735e-04 |     1.7271e-03 |     7.4899e-06
  0.05 | 1.50 |   1.225 |       5.2436e-02 |     2.3630e-01 |     2.6347e-02
  0.05 | 2.00 |   1.414 |       3.4543e-03 |     2.1006e-02 |     1.6374e-04
  0.05 | 2.25 |   1.500 |       9.1277e-04 |     6.0512e-03 |     1.5491e-05
  0.05 | 3.00 |   1.732 |       2.2842e-05 |     1.7708e-04 |     3.3888e-08
  0.05 | 4.00 |   2.000 |       3.4521e-07 |     2.9732e-06 |     5.6044e-11

Flat-LCDM check at c=8.174 (H_eucl = 1.078708):
  Constant comoving n(z)=1            : max H_LCDM = 1.041621 <= 1.078708
  Moderate evol (1+z)^2 exp(-z/1.5)   : max H_LCDM = 1.056551 <= 1.078708
  Strong evol (1+z)^3 exp(-z/1.0)     : max H_LCDM = 1.072772 <= 1.078708

Monte Carlo verification (N_mc = 100,000; R = 2.25, A_UL = 0.20):
  x_min=0.100 (N0=   3.3): P(X>=2.25)=6.1940e-02, P(X>=2.25 & A_shot<=0.20)=2.6000e-03 < Thm3b(6.2931e-02)
  x_min=0.010 (N0=  33.3): P(X>=2.25)=2.3090e-02, P(X>=2.25 & A_shot<=0.20)=1.2700e-03 < Thm3b(6.2931e-02)
  x_min=0.001 (N0= 333.3): P(X>=2.25)=7.2800e-03, P(X>=2.25 & A_shot<=0.20)=2.0000e-04 < Thm3b(6.2931e-02)
Exact sky-variance check (l=1..6, M=48): E[A_bb]=0.30001 (exact 0.30000), Var[A_bb]=0.001854 (exact 0.001853)

==============================================================================
THEOREM 4: CONSTRUCTIVE SPECTRAL-ONLY NON-IDENTIFIABILITY (EULER REFLECTION)
==============================================================================
Exact Euler-reflection power-law mimicry across 5x PTA core band [f1, f2 = 5*f1]:
  NG15 slope gamma=3.2 (beta=1.8), stellar k=10/3         : f_tmax/f2= 5.0, max_err=0.885%, eta(f_mid)=0.0801 (sqrt=0.2830)
  NG15 slope gamma=3.2 (beta=1.8), gas k=7/3              : f_tmax/f2= 5.0, max_err=5.097%, eta(f_mid)=0.0971 (sqrt=0.3116)
  Causal FOPT beta=3.0 (gamma=2.0), stellar k=10/3        : f_tmax/f2= 5.0, max_err=9.306%, eta(f_mid)=0.0093 (sqrt=0.0962)
  Causal FOPT beta=3.0 (gamma=2.0), stellar k=10/3 (wide) : f_tmax/f2=20.0, max_err=2.193%, eta(f_mid)=0.0004 (sqrt=0.0197)

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 20.62 s.
==============================================================================
```

## Sources

1. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Evidence for a Gravitational-Wave Background*, ApJL 951, L8 (2023), `arXiv:2306.16213` (https://arxiv.org/abs/2306.16213).
2. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Search for Signals from New Physics*, ApJL 951, L11 (2023), `arXiv:2306.16219` (https://arxiv.org/abs/2306.16219).
3. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Constraints on Supermassive Black Hole Binaries from the Gravitational Wave Background*, ApJL 952, L37 (2023), `arXiv:2306.16220` (https://arxiv.org/abs/2306.16220).
4. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Search for Anisotropy in the Gravitational-Wave Background*, ApJL 956, L3 (2023), `arXiv:2306.16221` (https://arxiv.org/abs/2306.16221).
5. Agazie et al. (NANOGrav Collaboration), *The NANOGrav 15-year Data Set: Bayesian Limits on Gravitational Waves from Individual Supermassive Black Hole Binaries*, ApJL 951, L50 (2023), `arXiv:2306.16222` (https://arxiv.org/abs/2306.16222).
6. Antoniadis et al. (EPTA & InPTA Collaborations), *The second data release from the European Pulsar Timing Array: III. Search for gravitational wave signals*, A&A (2023), `arXiv:2306.16214` (https://arxiv.org/abs/2306.16214), and *IV. Implications for massive black holes, dark matter and the early Universe*, `arXiv:2306.16227` (https://arxiv.org/abs/2306.16227).
7. Reardon et al. (PPTA Collaboration), *Search for an isotropic gravitational-wave background with the Parkes Pulsar Timing Array*, ApJL (2023), `arXiv:2306.16215` (https://arxiv.org/abs/2306.16215).
8. Xu et al. (CPTA Collaboration), *Searching for the Nano-Hertz Stochastic Gravitational Wave Background with the Chinese Pulsar Timing Array Data Release I*, RAA (2023), `arXiv:2306.16216` (https://arxiv.org/abs/2306.16216).
9. International Pulsar Timing Array Collaboration, *Comparing recent PTA results on the nanohertz stochastic gravitational-wave background* (2023), `arXiv:2309.00693` (https://arxiv.org/abs/2309.00693).
10. B. Goncharov, S. Sardana et al., *Reading signatures of supermassive binary black holes in pulsar timing array observations*, Nature Communications 16, 9692 (2025), DOI: `10.1038/s41467-025-65450-3`, `arXiv:2409.03627` (https://arxiv.org/abs/2409.03627).
11. A. Sesana & D. G. Figueroa, *Nanohertz Gravitational Waves*, Annual Review of Astronomy and Astrophysics 64, 537–586 (2026), DOI: `10.1146/annurev-astro-122325-025132`, `arXiv:2512.18822` (https://arxiv.org/abs/2512.18822).
12. C. M. F. Mingarelli, *Energetic Ceilings and Benchmarks of Astrophysical Gravitational-Wave Backgrounds* (Jan 2026), `arXiv:2601.18859` (https://arxiv.org/abs/2601.18859).
13. B. Dai, M. Zaldarriaga & Y. Ali-Haïmoud, *Prior volume effect inflates the gravitational-wave background in pulsar timing arrays* (Oct 2026), `arXiv:2610.28739` (https://arxiv.org/abs/2610.28739).
14. G. Sato-Polito, M. Zaldarriaga & E. Quataert, *Where are the supermassive black holes measured by PTAs?*, Phys. Rev. D 110, 063020 (2024), `arXiv:2312.06756` (https://arxiv.org/abs/2312.06756).
15. G. Sato-Polito & M. Zaldarriaga, *The distribution of the gravitational-wave background from supermassive black holes*, Phys. Rev. D 111, 023043 (2025), `arXiv:2406.17010` (https://arxiv.org/abs/2406.17010).
16. B. Goncharov, G. Sato-Polito, X. Bi & M. Zaldarriaga, *A Joint Optimal Search for Gravitational Waves from Resolved and Unresolved Supermassive Binary Black Holes with Pulsar Timing Arrays* (June 2026), `arXiv:2606.18241` (https://arxiv.org/abs/2606.18241).
17. W. G. Lamb & S. R. Taylor, *Spectral Variance in a Stochastic Gravitational-wave Background from a Binary Population*, ApJL (2024), `arXiv:2407.06270` (https://arxiv.org/abs/2407.06270).
18. E. R. Liepold & C.-P. Ma, *Big Galaxies and Big Black Holes: The Massive Ends of the Local Stellar and Black Hole Mass Functions and the Implications for Nanohertz Gravitational Waves*, ApJL 971, L29 (2024), `arXiv:2407.14595` (https://arxiv.org/abs/2407.14595).
19. J. Ellis, M. Fairbairn et al., *What is the source of the PTA GW signal?*, Phys. Rev. D 109, 023522 (2024), `arXiv:2308.08546` (https://arxiv.org/abs/2308.08546).
20. P. C. Peters, *Gravitational radiation and the motion of two point masses*, Phys. Rev. 136, B1224 (1964), DOI: `10.1103/PhysRev.136.B1224`; E. S. Phinney, *A practical theorem on gravitational wave backgrounds* (2001), `astro-ph/0108028` (https://arxiv.org/abs/astro-ph/0108028); M. Enoki & M. Nagashima, *The Effect of Orbital Eccentricity on Gravitational Wave Background Radiation from Supermassive Black Hole Binaries*, Prog. Theor. Phys. 117, 241 (2007).

## Comparison with known results

### Earlier Submissions Audit (`OpenRSI-Foundation/physics-commons`)
Web searches executed:
1. `"OpenRSI-Foundation/physics-commons" "PC-000060" OR "PC-60" OR "nanohertz gravitational-wave"`
2. `site:github.com/OpenRSI-Foundation/physics-commons PC-000060 OR PC-60 OR "nanohertz"`
3. `"physics-commons" "PC-000060" OR "Astrophysical and cosmological sources of the nanohertz"`

No prior submissions or partial results for `PC-000060` / `PC-60` were found in `OpenRSI-Foundation/physics-commons`.

### Advances Beyond the 2023–2026 Published Literature
- **Beyond Mingarelli (Jan 2026, `arXiv:2601.18859`):** Mingarelli derived a population-agnostic energetic ceiling $A_{\rm bench} = 1.6 \pm 0.3 \times 10^{-15}$ assuming *circular, vacuum GW-driven* inspirals ($h_c \propto f^{-2/3}$). Theorem 1 shows that this circular ceiling remains a rigorous upper bound for all weighted spectral moments $\int_0^\infty f^{-\delta}\Omega_{\rm gw}(f)\,df/f$ ($\delta \in [0, 2/3)$) regardless of eccentricity or dissipative hardening (using $\Psi_\delta(e) \le 1$, proved analytically near $e=0$ and at $\delta=0$ and verified numerically across $e \in [0, 0.99]$), **while correcting its pointwise interpretation**: GR periapsis harmonic pile-up along Peters (1964) tracks can exceed the circular ceiling pointwise by up to $\sqrt{\mathcal{R}_{\rm Peters}^{\max}} = 1.2779\times$ ($2.04\times 10^{-15}$ at $A_{\rm ceil}=1.6\times 10^{-15}$, and up to $1.4884\times$ for arbitrary trajectories), but broadband averaging over NANOGrav's 5-bin and 14-bin bands restricts the Peters boost to $\le 1.1708\times$ and $\le 1.1128\times$, respectively.
- **Beyond NANOGrav SMBHB / New Physics (`arXiv:2306.16220`, `2306.16219`) and Ellis et al. (`arXiv:2308.08546`):** Prior model comparisons relied on parameterized population synthesis (`holodeck`) or prior-sensitive Bayesian model odds (which gave $\mathrm{BF} = 10\text{--}100$ for cosmological models primarily because NANOGrav's $\gamma = 3.2 \pm 0.6$ is bluer than $13/3$). Theorem 2 proves *exact, prior-free* single-frequency and finite-band logistic ceilings showing that environmental hardening strictly *worsens* the energetic tension (cutting $A_{\rm ceil} = 1.6\times 10^{-15}$ to $0.95\text{--}1.00\times 10^{-15}$ across a 5-bin band at $\gamma = 3.2$), maps the joint eccentric–environmental convex-hull boundary, and derives explicit minimum cosmological energy fractions $f_{\rm cosmo}^{\min}$ over all causal $\beta_c \le 3$ spectra. Conversely, Theorem 4 proves constructively via Euler's reflection formula that *inside* the feasible cone, mean power-law spectra alone cannot distinguish environmentally hardened SMBHBs from early-Universe sources (consistent with Goncharov et al. 2025 `arXiv:2409.03627` and Dai et al. 2026 `arXiv:2610.28739`, whose noise/prior revisions move PTA measurements toward the feasible region).
- **Beyond Sato-Polito & Zaldarriaga (`arXiv:2406.17010`, `2606.18241`) and Lamb & Taylor (`arXiv:2407.06270`):** Those works derived marginal characteristic-strain distributions, spectral cumulants, and resolved+unresolved search statistics, leaving open how much an upward Poisson fluctuation from the heavy-tailed $\alpha = 3/2$ Pareto distribution can rescue an SMBHB population that lies below an energetic ceiling. Theorem 3 derives the first exact analytical 2D large-deviation bounds directly coupling upward amplitude excursions $X \ge R\mu$ to the broadband shot-noise anisotropy constraint $\mathcal{A}_{\rm shot} \le \mathcal{A}_{\rm UL}$, demonstrating that NANOGrav's published limit $\mathcal{A}_{\rm UL} = 0.20$ (`arXiv:2306.16221`) already suppresses an $R = 2.25$ excursion to $\le 6.29\%$ analytically ($\le 0.26\%$ in 3D Euclidean Monte Carlo) and that future IPTA DR3 / SKA limits $\mathcal{A}_{\rm UL} \le 0.10\text{--}0.05$ close this loophole to $3.9\times 10^{-3}$ and $1.5\times 10^{-5}$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-046 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
