# PC-7133: Pair feedback in relativistic magnetic reconnection with strong hadronic losses

## Result

We resolve the upstream magnetization-regulation question of **PC-007133** (`PC-7133`) and quantify the coupled impact of pair feedback and strong hadronic cooling on reconnection dynamics, ion distributions, and neutrino spectra by combining five analytical theorems with a conservative two-zone slab radiative-transfer and kinetic leptohadronic cascade solver benchmarked against published M87* and AGN-corona parameters.

1. **Cascade pairs cannot regulate the upstream hot magnetization $\sigma_h = B_0^2 / (4\pi w_{\rm up})$ down to the transrelativistic $\mathcal{O}(1)$ regime.** Across all physically realizable relativistic hadronic reconnection layers, four coupled barriers prevent Bethe–Heitler (BH) and photomeson ($p\gamma$) cascade pairs from lowering $\sigma_h$ to $\mathcal{O}(1)$, even when homogeneous one-zone calculations predict large pair enrichment ($n_\pm / n_{\pm,0} \sim 560$ or $\tau_T \sim 1\text{--}10$):
   - **Cross-section hierarchy & two-zone slab trapping (Theorem 1):** The peak isotropic Breit–Wheeler cross section ($\sigma_{\gamma\gamma}^{\max} = 0.2123\,\sigma_T = 1.412 \times 10^{-25}\,\mathrm{cm}^2$) exceeds the effective $p\gamma$ cross section ($\langle\sigma\kappa\rangle_{p\gamma} = 62.1\,\mu\mathrm{b}$ at $\eta = 10\eta_0$) by $2.28 \times 10^3$ and the peak BH energy-loss cross section ($\hat{\sigma}_{\rm BH}^{\max} = 0.73\,\mu\mathrm{b}$) by $1.93 \times 10^5$. Any radiation field dense enough for efficient hadronic losses ($f_{p\gamma}$ or $f_{\rm BH} \gtrsim 0.1$) renders the current sheet deeply optically thick ($\tau_{\gamma\gamma}^{\rm in} \gg 1$) to VHE cascade photons, trapping their pairs inside the layer. For an ion-scale layer of full thickness $H \gtrsim y_{\rm cap} = \beta_{\rm in} L$ ($\alpha = \frac{\kappa_{\rm up}}{\kappa_{\rm in}}\frac{y_{\rm cap}}{H} \le 1$), two-zone slab transfer peaks inside a narrow optical-depth window ($\tau_{\rm in} \simeq 0.42\text{--}0.59$) with maximum single-energy deposition efficiency $f_{\rm up,N}^{\rm box} \le 0.3348$ (and $f_{\rm up,N}^{\rm ball} \le 0.3292$ under ballistic field-line capture).
   - **Upstream synchrotron cooling ceiling & self-generated no-go (Theorem 2a–b):** Upstream magnetic synchrotron cooling has no Klein–Nishina (KN) suppression. For a photon of energy $\epsilon = 2\gamma_0$ entering an upstream with Thomson cooling compactness $\ell_{\rm up} = \sigma_T (U_B + U_{\rm rad,up}^{\rm Th}) L / (m_e c^2)$, the hot kinetic enthalpy transfer fraction $\mathcal{E}_{\rm hot}$ is strictly bounded over all $\tau_{\rm in} > 0$ by $\frac{5}{3}\sup_{t>0} \frac{1-e^{-t}}{t}[1 - e^{-Xt} + Xt E_1(Xt)]$ with $X = \frac{3\alpha}{4\gamma_0\ell_{\rm up}}$, falling as $\mathcal{O}\!\left(\frac{\alpha}{\gamma_0\ell_{\rm up}}\ln\frac{\gamma_0\ell_{\rm up}}{\alpha}\right)$ whenever $\gamma_0\ell_{\rm up} \gg \alpha$. For self-generated cascade radiation, both upstream $\gamma\gamma$ conversion $\tau_{\rm up}^{\rm self} \simeq 0.8\,\eta_t f_{\rm diss}\beta_{\rm in}^2 (\gamma_0\ell_B)$ and upstream synchrotron cooling $\gamma_0\xi(y_{\rm cap}) = \frac{4}{3}(\gamma_0\ell_B)$ scale identically with $(\gamma_0\ell_B)$, keeping self-generated hot pair enthalpy at $w_{\rm up,hot}^{\rm self}/(2U_B) \lesssim 10^{-2}$ for all $\ell_B$.
   - **Cold-pair Riccati annihilation floor (Theorem 2c):** Even when upstream pairs cool completely non-relativistic, the 1D steady-state advective-annihilation Riccati comparison theorem yields a spectrum- and cross-section-independent lower bound on upstream cold electron magnetization:
     $$\sigma_{e,\rm up} \ge \sqrt{\frac{3}{8\,f_{\rm cas}}\,\frac{\kappa_{\rm in}}{\kappa_{\rm up}}\,\frac{H}{\beta_{\rm in} L}\,\ell_B},$$
     where $f_{\rm cas} \equiv F_{\rm cas,+}/S_P \le \eta_p$ is the cascade fraction of incoming Poynting flux. In AGN coronae ($\ell_B \sim 10^3\text{--}8\times 10^3$), this floor forces $\sigma_{e,\rm up} \ge 33\text{--}95$, and full kinetic two-zone calculations yield $\sigma_{e,\rm up} = 208.7\text{--}2331$ (with upstream annihilation survival fractions $f_{\rm ann} = 0.266\text{--}0.976$) and pair-only hot magnetizations $\sigma_{h,\rm pair} = 280.8\text{--}2292$.
   - **QED crossing-symmetry barrier in the external-field KN regime (Theorem 3):** Even in the limit $B_0 \to 0$ ($U_{\rm ext} \gg U_B$, $\ell_B \ll 1$), QED crossing symmetry between Breit–Wheeler pair creation and Klein–Nishina Compton energy loss enforces $\mathcal{R}_{\rm QED}(s_0) \equiv \sigma_{\rm IC,loss}(\gamma_0,\epsilon_t)/\sigma_{\gamma\gamma}(2\gamma_0\epsilon_t) \ge 0.6100$ for all $s_0 = 2\gamma_0\epsilon_t > 1$ (attaining its global minimum $0.6100$ at $s_0 = 5.01$ and approaching $1^-$ as $s_0 \to \infty$, with $\mathcal{R}_{\rm QED}(10^6) = 0.9601$). Consequently, $t_{\rm readv}(\lambda_{\gamma\gamma})/t_{\rm IC,KN} \ge 6.10\,(0.1/\beta_{\rm in})$ everywhere. Sweeping an 18-decade parameter cube ($\ell_B \in [10^{-6}, 10^3]$, $\ell_{\rm ext} \in [10^{-3}, 10^3]$, $E_{\rm ext} \in \{0.01\,\mathrm{eV}, 10\,\mathrm{eV}, 10\,\mathrm{keV}\}$) yields a global floor $\sigma_h \ge 70.5$ for ion-scale slabs ($H = y_{\rm cap}$) and $\sigma_h \ge 20.0$ even under an extreme thin-core upper bound ($H = 0.01\,y_{\rm cap}$).

2. **Slab-escaping photomeson neutrons dominate upstream enthalpy over cascade pairs, yet still leave $\sigma_h \gg 1$ and $\beta_{\rm in} \simeq 0.1$.** Photomeson neutrons ($p\gamma \to n\pi^+$) that escape the slab and convert via $n\gamma \to p\pi^-$ in the upstream capture zone inject magnetized relativistic protons that neither synchrotron-cool nor annihilate. In M87* (`arXiv:2602.23435`), Channel III (slab-trapped neutrons) exceeds Channel I (escaping cascade pairs) by $250\times$ (protons-only, $w_{\rm III}/2U_B = 1.27\times 10^{-3}$ vs. $w_{\rm I}/2U_B = 5.04\times 10^{-6}$) to $4.6\times$ (with primary pairs, $3.27\times 10^{-3}$ vs. $7.04\times 10^{-4}$), and also dominates in NGC 1068 (`arXiv:2310.18254`, `arXiv:2410.12638`) and luminous AGN. Because neutrons suffer their own slab self-absorption $P_{{\rm esc},n}(\tau_{n\gamma,\rm in})$ at high compactness, total upstream hot magnetization remains ultrarelativistic: $\sigma_{h,\rm up} = 191.7\text{--}781.9$ (M87*), $90.3\text{--}222.9$ (NGC 1068), and $165.1$ (luminous AGN $\lambda_X = 0.2$), reducing the collisionless reconnection rate $\beta_{\rm in}(\sigma_h)$ by $< 1\%$ ($\beta_{\rm in} = 0.0994\text{--}0.0998$).

3. **Cold pair loading alters reconnection microphysics via X-point energy-partition quenching rather than $\sigma_h$ collapse, creating a baryon-loading window in AGN coronae and an unconditionally stable steady state under realistic spatial transfer (Theorem 5).**
   - Although $\sigma_h \gg 1$, upstream cold pair loading drives $\sigma_{e,\rm up} \ll \gamma_{e,\rm rad}$ in M87* with primary pairs ($\sigma_{e,\rm up} = 1.84\times 10^3 \ll \gamma_{e,\rm rad} = 3.7\times 10^6$) and in NGC 1068 ($\sigma_{e,\rm up} = 249\text{--}2331 \ll \gamma_{e,\rm rad} \simeq 1.2\times 10^5$, placing $\sigma_{e,\rm up}/\mu \in [0.14, 1.27]$ inside the non-relativistic ion-escape regime of Mancini, Comisso & Sironi 2026, `arXiv:2609.21118`). Since $t_{\rm acc}/t_{\rm syn} = (\alpha_e\sigma_e^*/\gamma_{e,\rm rad})^2 \ll 1$ inside X-points, pairs become non-radiative at X-points, invalidating the strong-pair-cooling decoupling assumption of Hakobyan et al. (2025, `arXiv:2507.14002`) unless 3D post-X-point free-particle acceleration overrides X-point partition.
   - Bracketing the unsimulated radiative-transition physics between **Mode A** (H25 fixed $\eta_p$) and **Mode B** (X-point cooling-gated `arXiv:2609.21118` closure): under Mode B, M87* with primary pairs locks into a permanently pair-quenched steady state ($\sigma_e^* = 4.11\times 10^3$, $\eta_p^* = 2.59\times 10^{-7}$, $L_\nu^* = 7.35\times 10^{35}\,\mathrm{erg\,s^{-1}}$), while NGC 1068 exhibits a **non-monotonic baryon-loading optimum** peaking near $\sigma_p \simeq 30$ ($L_\nu = 1.53\times 10^{41}\,\mathrm{erg\,s^{-1}}$, $\eta_p^* = 0.221$) and suffering $30\times$ neutrino quenching at $\sigma_p = 10^5$ ($L_\nu = 3.84\times 10^{40}\,\mathrm{erg\,s^{-1}}$ vs. $1.16\times 10^{42}\,\mathrm{erg\,s^{-1}}$ in Mode A).
   - **Pólya–Nyquist distributed-delay stabilization (Theorem 5):** In a lumped single-delay readvection map, NGC 1068 ($\sigma_p = 10^5$, Mode B) has a fixed-point Jacobian $\Psi'(\sigma_e^*) = -2.897$, exceeding both the discrete period-doubling threshold ($-1$) and the single-delay continuous DDE Hopf threshold ($-2.262$). However, we prove that for any planar slab radiative-transfer deposition profile $q_{\rm cap}(y)$ with ballistic capture, the delay kernel $K(t)$ is positive, decreasing, and convex on $[0,\infty)$, so by Pólya's theorem $\mathrm{Re}[\hat{K}(i\omega)] > 0$ and $\arg[\hat{K}(i\omega)] \in (-\pi/2, 0)$ for all $\omega > 0$; even cascaded with a first-order sheet transit lag $(1+i\omega\tau_{\rm layer})^{-1}$, the open-loop phase remains strictly in $(-\pi, 0)$, rendering the fixed point linearly stable for arbitrarily large gain. Direct integration of the 1D spatial advective-annihilation PDE confirms damping to a unique steady state ($\sigma_e^* = 6.16\times 10^4$, ratio $1.000$), whereas introducing a spatial dead zone ($y_{\min} = 2.0\,y_{\rm cap}$) breaks convexity and immediately triggers a $16.2\times$ Hopf limit cycle.

4. **Strong ion cooling produces a two-stage free/trapped proton distribution governed by an exact critical pileup exponent $\nu_{\rm pile} = (p_> - 1)/\alpha_c - 1$ (Theorem 4), with opposite neutrino signatures in M87* vs. NGC 1068.** Solving the coupled 3D free-accelerating and downstream trapped-cooling ion equations gives a closed-form solution for power-law cooling $\dot{\gamma}_{\rm cool}/\dot{\gamma}_{\rm acc} = (\gamma/\gamma_{p,\rm eq})^{\alpha_c}$: free ions pile up near $\gamma_{p,\rm eq}$ as $(1 - (\gamma/\gamma_{p,\rm eq})^{\alpha_c})^{\nu_{\rm pile}}$ iff $p_> < 1 + \alpha_c$, dominating over trapped ions above $\gamma_{p,\rm eq}/\sqrt{2}$ when $p_> = \alpha_c = 2$ with total cooled spectrum $n_{p,\rm tot}(\gamma) \propto \gamma^{-3}[1 - (\gamma/\gamma_{p,\rm eq})^2]^{-1/2}$.
   - In **M87*** ($B = 100\,\mathrm{G}$, weak pion/muon cooling, $s=2.0$), BH + $p\gamma$ cooling on self-generated cascade photons lowers $\gamma_{p,\rm eq}$ by $38\%$ ($6.77\times 10^9 \to 4.18\times 10^9$), while the $\nu_{\rm pile} = -1/2$ free-proton pileup radiates $12.9\%$ of proton power during active acceleration, boosting $L_\nu$ by $3.9\times$ ($3.49\times 10^{41} \to 1.35\times 10^{42}\,\mathrm{erg\,s^{-1}}$), raising $E_{\nu,\rm pk}$ from $26$ to $67\,\mathrm{PeV}$, and boosting $> 100\,\mathrm{PeV}$ neutrino output by $5.2\times$.
   - In **NGC 1068** ($B = 7.85\times 10^4\,\mathrm{G}$, $s=2.0$), trapped protons cool above $\gamma_{p,\rm cool} \sim 10^4\text{--}3\times 10^4$ to form the $14.5\,\mathrm{TeV}$ IceCube peak, while free protons reach $\gamma_{p,\rm eq} = 4.90\times 10^7$ ($f_{\rm free} = 0.130$). Because muon/pion synchrotron cooling sets in at $E_{\mu,\rm syn} \sim 0.8\,\mathrm{PeV} \ll 0.05\,\gamma_{p,\rm eq} m_p c^2$, pion/muon synchrotron radiation intercepts the free-proton pileup ($L_\nu(>1\,\mathrm{PeV}) = 0.64\%$) and diverts its energy back into the electromagnetic pair cascade.

---

## Claim

partial result

*(Rationale: The upstream hot-magnetization regulation question is resolved analytically and kinetically across an 18-decade parameter space via Theorems 1–3, and the coupled dynamical, stability, and cooled-ion/neutrino responses are derived and verified within a self-consistent two-zone slab and 3D free+trapped transport framework via Theorems 4–5. The result is classified as a `partial result` rather than a `full solution` because 3D radiative QED-hadronic PIC simulations at realistic mass ratio $\mu = 1836$ in the regime $\gamma_{e,\rm cool} \ll \sigma_e \ll \gamma_{e,\rm rad}$ are still required to determine whether post-X-point 3D free-particle ion acceleration can bypass the non-radiative X-point energy-partition law of `arXiv:2609.21118`, which we therefore bracket explicitly via Modes A and B.)*

---

## Which open part

This contribution addresses the specific open problem posed in Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 6.2.2 item v and Sec. 8.1 item 3) and clarified in Physics Commons GitHub Issue `#10207`:

1. **Upstream magnetization self-regulation by hadronic cascade pairs:** Previous hadronic reconnection cascade studies (`arXiv:2310.18254`, `arXiv:2410.12638`, `arXiv:2602.23435`, `arXiv:2605.10559`) are homogeneous one-zone calculations that count all pairs produced inside the layer, use only cold rest-mass magnetization $\sigma_e$, and neglect spatial escape into the inflowing upstream plasma, upstream radiative cooling during readvection, upstream $e^+e^-$ annihilation, and slab trapping at $\tau_{\gamma\gamma}^{\rm in} \gg 1$. Conversely, spatial pair-regulated reconnection theories (`arXiv:1809.10772`, `arXiv:2107.01297`, `arXiv:2209.03249`, `arXiv:2306.14261`, `arXiv:2612.31554`) treat purely leptonic plasmas without BH, $p\gamma$, or photomeson neutrons. We bridge this gap with a two-zone slab radiative-transfer and upstream-advection theory establishing universal bounds on $\sigma_h$ and $\sigma_{e,\rm up}$.
2. **Coupled feedback on reconnection dynamics, ion energy partition, stability, and cooled neutrino-producing ion spectra:** Prior studies prescribe fixed broken power-law proton injection (`arXiv:2602.23435`, `arXiv:2410.12638`), decouple MHD/reconnection dynamics from pair loading (`arXiv:2605.24083`), or model turbulent stochastic acceleration rather than relativistic current sheets (`arXiv:2508.08233`). Moreover, Mancini, Comisso & Sironi (2026, `arXiv:2609.21118`) explicitly left open how radiative cooling and pair loading interact with ion–lepton energy partition, and Ambrosone & Fiorillo (2026, `arXiv:2611.21047`) modeled neutron escape only in a one-zone corona without upstream readvection feedback. We self-consistently couple two-zone upstream loading (cascade pairs, meandering free protons, and slab-trapped photomeson neutrons), $\beta_{\rm in}(\sigma_h)$, $p_>(\sigma_h)$, X-point cooling-gated pair-ion partition, and two-stage free+trapped cooled ion kinetic transport.

---

## Derivation

### 1. Geometry, Magnetization Definitions, and Upstream Capture Probability

Following Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 2.3), consider a planar relativistic current sheet of length $L$, area $S$ per side, and full thickness $H = 2\delta_s$ in the $y$ direction, separating antiparallel upstream magnetic fields $\pm B_0 \hat{x}$ (optional guide field $B_g = b_g B_0 \hat{z}$, magnetic energy density $U_B = B_0^2/(8\pi)$, magnetic compactness $\ell_B = \sigma_T U_B L / (m_e c^2)$). The upstream hot magnetization is
$$\sigma_h = \frac{B_0^2}{4\pi w_{\rm up}} = \frac{2 U_B}{w_{\rm up}},$$
where $w_{\rm up}$ is the total relativistic enthalpy density arriving at the sheet boundary $y = \pm H/2$. The upstream Alfvén speed and collisionless reconnection inflow rate are (`arXiv:2506.02101`, Eqs. 4–5):
$$\beta_A(\sigma_h) = \sqrt{\frac{\sigma_h}{1 + \sigma_h(1 + b_g^2)}}, \qquad \beta_{\rm in}(\sigma_h) = \beta_0\,\beta_A(\sigma_h) \quad (\beta_0 \simeq 0.1),$$
with motional electric field $E_{\rm rec} = \beta_{\rm in} B_0$ and incoming Poynting flux per side $S_P = \beta_{\rm in} c (2 U_B)$.

A secondary particle created in the upstream at height $\Delta y = |y| - H/2 > 0$ at uniform position $x \in [0, L]$ drifts toward the sheet in time $t_{\rm readv}(\Delta y) = \Delta y / (\beta_{\rm in} c)$ while streaming along the upstream magnetic field at parallel speed $v_\parallel = c\mu_\parallel$ ($\mu_\parallel = |\cos\alpha|$ uniform on $[0, 1]$ for isotropic birth pitch angles). It crosses $\Delta x = c\mu_\parallel t_{\rm readv} = L \zeta \mu_\parallel$ along the field line, where $\zeta \equiv \Delta y / y_{\rm cap}$ and $y_{\rm cap} \equiv \beta_{\rm in} L$ is the upstream capture scale (cf. Chen, Uzdensky & Dexter 2023, `arXiv:2209.03249`). Staying within $[0, L]$ has probability $\max(0, 1 - \zeta\mu_\parallel)$; averaging over isotropic $\mu_\parallel \in [0, 1]$ yields the closed-form ballistic capture probability:
$$P_{\rm cap}(\zeta) = \int_0^1 \max(0, 1 - \zeta\mu_\parallel)\,d\mu_\parallel = \begin{cases} 1 - \dfrac{\zeta}{2}, & 0 \le \zeta \le 1, \\[6pt] \dfrac{1}{2\zeta}, & \zeta > 1, \end{cases}$$
which is continuous, $C^1$-smooth at $\zeta = 1$, positive, strictly decreasing, and convex on $[0,\infty)$ (with $P_{\rm cap}''(\zeta) = \frac{1}{2}\delta(\zeta - 1) + \zeta^{-3}\mathbf{1}_{\zeta>1} \ge 0$).

---

### 2. Theorem 1: Two-Zone Slab Optical-Depth Window and Cross-Section Hierarchy

Consider photons of dimensionless energy $\epsilon = E_\gamma/(m_e c^2)$ emitted uniformly and isotropically throughout the slab $|y'| \le H/2$ with internal $\gamma\gamma$ absorption coefficient $\kappa_{\rm in}(\epsilon)$ (transverse slab optical depth $\tau_{\rm in} = \kappa_{\rm in} H$) and upstream absorption coefficient $\kappa_{\rm up}(\epsilon)$ (capture-zone optical depth $\tau_{\rm up} = \kappa_{\rm up} y_{\rm cap} \equiv \alpha \tau_{\rm in}$, where $\alpha = \frac{\kappa_{\rm up}}{\kappa_{\rm in}}\frac{y_{\rm cap}}{H}$).

For a ray leaving into $+y$ at angle $\mu = \cos\theta \in (0, 1]$, the exact slab escape probability is
$$P_{\rm esc}(\tau_{\rm in}, \mu) = \frac{1}{H}\int_0^H e^{-\kappa_{\rm in} y' / \mu}\,dy' = \frac{1 - e^{-\tau_{\rm in}/\mu}}{\tau_{\rm in}/\mu}.$$
For spatially uniform upstream opacity $\kappa_{\rm up}$ (exact for an external radiation field; upper bound for geometrically diluted layer photons), the probability density for pair conversion at height $\Delta y$ is $(\kappa_{\rm up}/\mu)e^{-\kappa_{\rm up}\Delta y/\mu}$. Integrating over $\Delta y \in [0, y_{\rm cap}]$ (box capture $P_{\rm cap}^{\rm box} = \mathbf{1}_{\zeta \le 1}$) and over $\mu \in (0, 1]$ using $\int_0^1 \mu e^{-a/\mu}\,d\mu = E_3(a)$ yields the closed-form identity:
$$f_{\rm up, N}^{\rm box}(\tau_{\rm in}; \alpha) = \int_0^1 \frac{1 - e^{-\tau_{\rm in}/\mu}}{\tau_{\rm in}/\mu}\!\left(1 - e^{-\alpha\tau_{\rm in}/\mu}\right)d\mu = \frac{1}{\tau_{\rm in}}\!\left[\frac{1}{2} - E_3(\tau_{\rm in}) - E_3(\alpha\tau_{\rm in}) + E_3\!\big((1+\alpha)\tau_{\rm in}\big)\right].$$
For ballistic capture $P_{\rm cap}(\zeta)$, integrating over $\zeta \in [0, \infty)$ at fixed $z = \alpha\tau_{\rm in}/\mu$ yields:
$$f_{\rm up, N}^{\rm ball}(\tau_{\rm in}; \alpha) = \int_0^1 P_{\rm esc}\!\left(\frac{\tau_{\rm in}}{\mu}\right)\!\left[1 - \frac{1 - e^{-z}}{2z} - \frac{e^{-z}}{2} + \frac{z}{2}E_1(z)\right]d\mu.$$
In both cases:
- For $\tau_{\rm in} \ll 1$: $f_{\rm up, N} = \mathcal{O}(\alpha\tau_{\rm in}\ln(1/\tau_{\rm in})) \to 0$ (photons escape beyond $y_{\rm cap}$).
- For $\tau_{\rm in} \gg 1$: $f_{\rm up, N} \sim (2\tau_{\rm in})^{-1} \to 0$ (photons convert deep inside the slab and are swept out downstream).
- In hadronic reconnection, ions occupy the macroscopic plasmoid/Larmor envelope $H \gtrsim \beta_{\rm in} L = y_{\rm cap}$ (`arXiv:2507.14002`), and $\kappa_{\rm up} \le \kappa_{\rm in}$, so $\alpha \le 1$. Evaluating the global maximum at $\alpha = 1$ gives:
  $$\max_{\tau_{\rm in} > 0} f_{\rm up, N}^{\rm box}(\tau_{\rm in}; 1) = 0.3348 \quad (\tau_{\rm in} = 0.59), \qquad \max_{\tau_{\rm in} > 0} f_{\rm up, N}^{\rm ball}(\tau_{\rm in}; 1) = 0.3292 \quad (\tau_{\rm in} = 0.42).$$
Crucially, from the Gould–Schréder isotropic cross section (`arXiv:2306.14261` Eq. 28), Kelner–Aharonian photomeson tables (`arXiv:0803.0688`), and Chodorowski–Zdziarski–Sikora BH loss function (`arXiv:2312.13371` App. A), the cross-section ratios are:
$$\frac{\sigma_{\gamma\gamma}^{\max}}{\langle\sigma\kappa\rangle_{p\gamma}(\eta=10\eta_0)} = \frac{1.412\times 10^{-25}\,\mathrm{cm}^2}{6.21\times 10^{-29}\,\mathrm{cm}^2} = 2275, \qquad \frac{\sigma_{\gamma\gamma}^{\max}}{\hat{\sigma}_{\rm BH}^{\max}} = \frac{1.412\times 10^{-25}\,\mathrm{cm}^2}{7.30\times 10^{-31}\,\mathrm{cm}^2} = 1.93\times 10^5.$$
Therefore, whenever a target photon field is dense enough to cause substantial hadronic cooling across $L$ ($f_{p\gamma} \gtrsim 0.1$ or $f_{\rm BH} \gtrsim 0.1$), near-threshold VHE cascade photons automatically experience $\tau_{\gamma\gamma}^{\rm in} \sim \beta_{\rm in}(\sigma_{\gamma\gamma}^{\max}/\hat{\sigma}_{\rm had}) f_{\rm had} \sim 20\text{--}10^4 \gg 1$, forcing them deep into the slab-trapped $(2\tau_{\rm in})^{-1}$ tail.

---

### 3. Theorem 2: Upstream Synchrotron Cooling Ceiling, Self-Generated No-Go, and Cold-Pair Riccati Annihilation Floor

A lepton born at upstream height $\Delta y$ with Lorentz factor $\gamma_0 = \epsilon/2 > 1$ cools via synchrotron (and Thomson IC) radiation at rate $d\gamma/dt = -b_{\rm up}(\gamma^2 - 1)$ with $b_{\rm up} = \frac{4}{3}\frac{c}{L}\ell_{\rm up}$ during readvection time $t_{\rm readv}(\Delta y) = \Delta y / (\beta_{\rm in} c)$. Separating variables yields the exact arrival Lorentz factor:
$$\gamma_{\rm arr}(\gamma_0, \Delta y) = \frac{\gamma_0 + \tanh\xi}{1 + \gamma_0\tanh\xi}, \qquad \xi(\Delta y) \equiv b_{\rm up}\,t_{\rm readv}(\Delta y) = \frac{4}{3}\frac{\ell_{\rm up}}{\beta_{\rm in}}\frac{\Delta y}{L} = \frac{4}{3}\ell_{\rm up}\,\zeta,$$
where $\beta_{\rm in}$ cancels identically at $\Delta y = y_{\rm cap}$ ($\zeta = 1$). The arriving single-particle relativistic enthalpy in units of $m_e c^2$ is $H(\gamma) = \gamma + \frac{\gamma^2 - 1}{3\gamma} = \frac{4\gamma^2 - 1}{3\gamma} = 1 + \frac{(4\gamma + 1)(\gamma - 1)}{3\gamma}$, separating cold rest mass ($1$) from hot kinetic enthalpy ($H(\gamma) - 1$).

#### (a) Rigorous Hot-Enthalpy Upper Bound
For all $\gamma_0 > 1$ and $\xi > 0$:
$$\gamma_{\rm arr} - 1 = \frac{(\gamma_0 - 1)(1 - \tanh\xi)}{1 + \gamma_0\tanh\xi} < \frac{1 - \tanh\xi}{\tanh\xi} = \frac{2}{e^{2\xi} - 1} < \frac{1}{\xi},$$
and since $H(\gamma) - 1 \le \frac{5}{3}(\gamma - 1)$ for all $\gamma \ge 1$, we have $H(\gamma_{\rm arr}) - 1 \le \frac{5}{3}\min(\gamma_0, 1/\xi(\Delta y))$. Substituting into the dimensionless hot-enthalpy transfer kernel $\mathcal{E}_{\rm hot}(\tau_{\rm in}, \gamma_0)$ (with $P_{\rm cap} \le 1$) and integrating over $u = \kappa_{\rm up}\Delta y/\mu$ with breakpoint $u_0 = \frac{\kappa_{\rm up}}{\mu \gamma_0 (4\ell_{\rm up}/(3\beta_{\rm in} L))} = X (\tau_{\rm in}/\mu)$, where $X \equiv \frac{3\alpha}{4\gamma_0\ell_{\rm up}}$, gives the closed-form bound:
$$\mathcal{E}_{\rm hot}(\tau_{\rm in}, \gamma_0; \ell_{\rm up}, \alpha) \le \frac{5}{3} \int_0^1 \frac{1 - e^{-t}}{t}\!\left[1 - e^{-Xt} + Xt\,E_1(Xt)\right]d\mu \le \frac{5}{3} \sup_{t > 0}\!\left\{\frac{1 - e^{-t}}{t}\!\left[1 - e^{-Xt} + Xt\,E_1(Xt)\right]\right\},$$
where $t = \tau_{\rm in}/\mu$. Because the bracket depends only on the single product $X = \frac{3\alpha}{4\gamma_0\ell_{\rm up}}$, optimizing over all $\tau_{\rm in} \in (0,\infty)$ yields $\sup_{\tau_{\rm in}} \mathcal{E}_{\rm hot} = \mathcal{O}(X \ln(1/X))$ whenever $\gamma_0\ell_{\rm up} \gg \alpha$. Thus, at high magnetic compactness $\ell_B \gg 1$, hot pair enthalpy is universally suppressed as $\frac{\ln(\gamma_0\ell_B)}{\gamma_0\ell_B}$.

#### (b) Self-Generated Radiation No-Go
For photons of energy $\epsilon_\gamma = 2\gamma_0$ interacting near threshold with self-generated cascade target photons of energy $\epsilon_t \sim 1/\gamma_0$ carrying fraction $\eta_t f_{\rm diss}$ of incoming Poynting flux ($u_{t,\rm up} \lesssim 4\eta_t f_{\rm diss}\beta_{\rm in} U_B$), the upstream capture-zone optical depth is
$$\tau_{\rm up}^{\rm self}(\epsilon_\gamma) \simeq 0.2\,\sigma_T \frac{u_{t,\rm up}}{\epsilon_t m_e c^2}(\beta_{\rm in} L) \simeq 0.8\,\eta_t f_{\rm diss}\beta_{\rm in}^2\,(\gamma_0\ell_B),$$
while the upstream synchrotron cooling number across $y_{\rm cap}$ is $\gamma_0\xi(y_{\rm cap}) = \frac{4}{3}(\gamma_0\ell_B)$. Because both depend linearly on the exact same product $(\gamma_0\ell_B)$ with ratio $\frac{\gamma_0\xi}{\tau_{\rm up}^{\rm self}} \simeq \frac{5}{3\eta_t f_{\rm diss}\beta_{\rm in}^2} \gtrsim 10^3$, self-generated hot pair enthalpy is bounded independently of $\ell_B$ by
$$\frac{w_{\rm up, hot}^{\rm self}}{2 U_B} \lesssim f_{\rm cas} \min\!\left(\tau_{\rm up}^{\rm self},\, \frac{1}{\gamma_0\ell_B}\right) \le f_{\rm cas}\beta_{\rm in}\sqrt{0.8\,\eta_t f_{\rm diss}} \lesssim 10^{-2}.$$

#### (c) Exact 1D Riccati Comparison Floor on Cold Upstream Pairs
When upstream pairs cool cold ($\gamma_{\rm arr} \to 1$), total lepton number density $n = n_{e^-} + n_{e^+}$ ($n_+ = n_- = n/2$) obeys the 1D steady-state advective-annihilation Riccati equation toward the sheet:
$$-\beta_{\rm in} c \frac{dn}{dy} = q_{\rm up}(y) - a_{\rm ann} n(y)^2, \qquad a_{\rm ann} = \frac{3}{16}\sigma_T c, \qquad n(\infty) = 0.$$
For arbitrary photon injection flux $F_0(\epsilon)$ per side, the volumetric upstream pair deposition rate satisfies, for every $y \ge 0$,
$$q_{\rm up}(y) = 2\int d\epsilon\, F_0(\epsilon) \int_0^1 d\mu\, \frac{1 - e^{-\kappa_{\rm in} H/\mu}}{\kappa_{\rm in} H/\mu}\,\frac{\kappa_{\rm up}}{\mu} e^{-\kappa_{\rm up} y/\mu} P_{\rm cap}\!\left(\frac{y}{y_{\rm cap}}\right) \le \frac{1}{H}\int d\epsilon\,\frac{\kappa_{\rm up}}{\kappa_{\rm in}}\,2 F_0(\epsilon) \le \sup_\epsilon\!\left(\frac{\kappa_{\rm up}}{\kappa_{\rm in}}\right) \frac{F_{\rm cas,+}}{H m_e c^2},$$
where we used $1 - e^{-x} \le 1$, $e^{-\kappa_{\rm up} y/\mu} \le 1$, $P_{\rm cap} \le 1$, and $2 m_e c^2 \le \epsilon m_e c^2$ for pair-creating photons. Writing $F_{\rm cas,+} = f_{\rm cas}\,\beta_{\rm in} c (2 U_B)$, the ODE comparison theorem guarantees $n(y) \le \sqrt{q_{\max}/a_{\rm ann}}$ everywhere on $[0, \infty)$, yielding:
$$n_{\pm,\rm up}(0) \le \frac{1}{\sigma_T L}\sqrt{\frac{32}{3}\,f_{\rm cas}\,\frac{\kappa_{\rm up}}{\kappa_{\rm in}}\,\frac{\beta_{\rm in} L}{H}\,\ell_B} \quad \Longrightarrow \quad \sigma_{e,\rm up} = \frac{2\ell_B}{\sigma_T n_{\pm,\rm up}(0) L} \ge \sqrt{\frac{3}{8\,f_{\rm cas}}\,\frac{\kappa_{\rm in}}{\kappa_{\rm up}}\,\frac{H}{\beta_{\rm in} L}\,\ell_B}.$$
This bound holds for any photon spectrum and any optical depth profile. For $\ell_B \gg 1$, cold pair rest mass alone cannot bring $\sigma_{e,\rm up}$ (and hence $\sigma_h$) down to $\mathcal{O}(1)$.

---

### 4. Theorem 3: QED Crossing-Symmetry Barrier in the External-Field Klein–Nishina Regime

To test whether an external-radiation-dominated layer ($U_{\rm ext} \gg U_B$, $\ell_B \ll 1$) can evade Theorem 2 via Klein–Nishina suppression of upstream IC cooling (analogous to purely leptonic KN reconnection in Mehlhaff et al. 2021, `arXiv:2107.01297`), consider a photon of energy $\epsilon_\gamma = 2\gamma_0$ converting on external photons of energy $\epsilon_t$ with $s_0 = \epsilon_\gamma\epsilon_t = 2\gamma_0\epsilon_t > 1$.

The upstream pair-production mean free path is $\lambda_{\gamma\gamma} = [n_{\rm ext}\sigma_{\gamma\gamma}(s_0)]^{-1}$, giving readvection time $t_{\rm readv}(\lambda_{\gamma\gamma}) = [\beta_{\rm in} c n_{\rm ext} \sigma_{\gamma\gamma}(s_0)]^{-1}$. Meanwhile, the newborn pair ($\gamma_0$) loses energy via IC scattering on the exact same external photon field at rate $t_{\rm IC,KN}^{-1}(\gamma_0) = c n_{\rm ext} \sigma_{\rm IC,loss}(\gamma_0,\epsilon_t)$, where from Jones (1968) / Blumenthal & Gould (1970):
$$\sigma_{\rm IC,loss}(\gamma_0,\epsilon_t) = \frac{4}{3}\sigma_T (\gamma_0\epsilon_t)\,f_{\rm KN}(4\gamma_0\epsilon_t) = \frac{2}{3}\sigma_T s_0\,f_{\rm KN}(2 s_0).$$
In the ratio $t_{\rm readv}(\lambda_{\gamma\gamma})/t_{\rm IC,KN}(\gamma_0)$, $n_{\rm ext}$, $\epsilon_t$, $\gamma_0$, and $L$ cancel identically:
$$\frac{t_{\rm readv}(\lambda_{\gamma\gamma})}{t_{\rm IC,KN}(\gamma_0)} = \frac{\mathcal{R}_{\rm QED}(s_0)}{\beta_{\rm in}}, \qquad \mathcal{R}_{\rm QED}(s_0) \equiv \frac{\frac{2}{3} s_0\,f_{\rm KN}(2 s_0)}{\sigma_{\gamma\gamma}(s_0)/\sigma_T}.$$
Because $e\gamma \to e\gamma$ and $\gamma\gamma \to e^+e^-$ are related by QED crossing symmetry, both numerator and denominator share the exact same high-energy asymptote $\frac{3}{4}\frac{\ln s_0}{s_0}$ as $s_0 \to \infty$, so $\lim_{s_0\to\infty}\mathcal{R}_{\rm QED}(s_0) = 1^-$. Evaluating $\mathcal{R}_{\rm QED}(s_0)$ across all $s_0 > 1$ yields a strict positive global minimum:
$$\inf_{s_0 > 1} \mathcal{R}_{\rm QED}(s_0) = 0.6100 \quad (\text{at } s_0 = 5.013), \qquad \Longrightarrow \qquad \frac{t_{\rm readv}(\lambda_{\gamma\gamma})}{t_{\rm IC,KN}(\gamma_0)} \ge \frac{0.6100}{\beta_{\rm in}} = 6.10\,\left(\frac{0.1}{\beta_{\rm in}}\right).$$
Unlike a thin pure-pair X-point sheet ($\delta_s \ll \lambda_{\gamma\gamma}$, $\mathcal{F} \sim 1$) where the $\sim \beta_{\rm in}$ fraction of pairs born within $\Delta y \lesssim \beta_{\rm in}\lambda_{\gamma\gamma}$ retains enough enthalpy to regulate $\sigma_h$ (`arXiv:2107.01297`), in a hadronic layer Theorem 1's cross-section mismatch forces $\tau_{\rm in}(s_0 \sim 5) \gg 1$ whenever $f_{p\gamma} \sim 1$, while photons in the deep KN tail ($\tau_{\rm in} \sim 1$) suffer both $\mathcal{R}_{\rm QED} \to 1$ IC cooling and synchrotron cooling at even tiny $\ell_B$. Direct evaluation of the full synchrotron + KN-IC upstream cooling integral across the 18-decade parameter cube $\ell_B \in [10^{-6}, 10^3]$, $\ell_{\rm ext} \in [10^{-3}, 10^3]$, $E_{\rm ext} \in \{0.01\,\mathrm{eV}, 10\,\mathrm{eV}, 10\,\mathrm{keV}\}$ confirms $\sigma_h \ge 70.5$ for macroscopic ion slabs ($H = y_{\rm cap}$) and $\sigma_h \ge 20.0$ even for a $100\times$ thinner sheet ($H = 0.01\,y_{\rm cap}$).

---

### 5. Theorem 4: Exact Closed-Form 3D Free–Trapped Cooled Ion Distribution and Critical Pileup Exponent

Following Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 5.2.2; Zhang et al. 2021, 2023), ions above the break Lorentz factor $\gamma_{\rm br}$ evolve through two phases:
1. **Free accelerating phase** ($n_{\rm free}(\gamma)$): Meandering ions accelerate continuously along $E_{\rm rec}$ at $\dot{\gamma}_{\rm acc} = a_0 = e\beta_{\rm in} B_0/(m_p c)$, cool radiatively/hadronically at $\dot{\gamma}_{\rm cool}(\gamma) = \gamma(t_{p,\rm syn}^{-1} + t_{\rm BH}^{-1} + t_{p\gamma}^{-1})$, and are trapped into downstream flux ropes at rate $\Gamma_{\rm cap}(\gamma) = (p_> - 1)a_0/\gamma$ (recovering $n_{\rm free} \propto \gamma^{-1}$ and trapped injection $Q_{\rm trap} = \Gamma_{\rm cap} n_{\rm free} \propto \gamma^{-2}$ when $p_> = 2$ and $\dot{\gamma}_{\rm cool} = 0$).
2. **Trapped downstream phase** ($n_{\rm trap}(\gamma)$): Trapped ions undergo no further acceleration ($\dot{\gamma}_{\rm acc} = 0$), cooling at $\dot{\gamma}_{\rm cool}(\gamma)$ while advecting out on $t_{\rm adv} \sim L/c$.

Define the dimensionless cooling-to-acceleration ratio $\psi(\gamma) \equiv \dot{\gamma}_{\rm cool}(\gamma)/a_0$ and the cooling barrier $\gamma_{p,\rm eq}$ where $\psi(\gamma_{p,\rm eq}) = 1$. The steady-state free-phase continuity equation $\frac{d}{d\gamma}\big[a_0(1-\psi)n_{\rm free}\big] + \frac{(p_>-1)a_0}{\gamma} n_{\rm free} = 0$ integrates exactly on $\gamma_{\rm br} \le \gamma < \gamma_{p,\rm eq}$:
$$n_{\rm free}(\gamma) = \frac{n_{\rm free}(\gamma_{\rm br})}{1 - \psi(\gamma)} \exp\!\left(-(p_> - 1)\int_{\gamma_{\rm br}}^\gamma \frac{d\gamma'}{\gamma'\,[1 - \psi(\gamma')]}\right).$$
For power-law cooling $\psi(\gamma) = (\gamma/\gamma_{p,\rm eq})^{\alpha_c}$ (e.g., $\alpha_c = 2$ for proton synchrotron or $p\gamma$ on an $\alpha = 2$ coronal X-ray spectrum; $\alpha_c = 1$ for constant-rate BH/$p\gamma$ plateaus), substituting $u = (\gamma/\gamma_{p,\rm eq})^{\alpha_c}$ yields the closed-form solution:
$$n_{\rm free}(\gamma) = n_{\rm free}(\gamma_{\rm br}) \left(\frac{\gamma}{\gamma_{\rm br}}\right)^{-(p_>-1)} \left[1 - \left(\frac{\gamma}{\gamma_{p,\rm eq}}\right)^{\alpha_c}\right]^{\nu_{\rm pile}} \left[1 - \left(\frac{\gamma_{\rm br}}{\gamma_{p,\rm eq}}\right)^{\alpha_c}\right]^{-\frac{p_>-1}{\alpha_c}}, \qquad \nu_{\rm pile} \equiv \frac{p_> - 1}{\alpha_c} - 1,$$
with trapped injection $Q_{\rm trap}(\gamma) = (p_> - 1)(a_0/\gamma)n_{\rm free}(\gamma)$ satisfying exact particle-flux conservation $\int_{\gamma_{\rm br}}^{\gamma_{p,\rm eq}} Q_{\rm trap}(\gamma)\,d\gamma \equiv a_0 n_{\rm free}(\gamma_{\rm br})$.

Two immediate consequences follow:
- **Critical pileup threshold:** Free ions develop an integrable pileup singularity at $\gamma_{p,\rm eq}$ if and only if $\nu_{\rm pile} < 0$, i.e., $p_> < 1 + \alpha_c$. For weak-guide-field reconnection ($p_> = 2$) with synchrotron or $\alpha=2$ X-ray $p\gamma$ cooling ($\alpha_c = 2$), $\nu_{\rm pile} = -1/2$, whereas strong guide fields ($p_> \ge 3$) give $\nu_{\rm pile} \ge 0$ and eliminate the pileup.
- **Free-to-trapped crossover:** In the fast-cooling trapped range $\gamma_{p,\rm cool} \ll \gamma < \gamma_{p,\rm eq}$ ($t_{\rm cool} \ll t_{\rm adv}$) for $p_> = \alpha_c = 2$, integrating $n_{\rm trap}(\gamma) = \dot{\gamma}_{\rm cool}^{-1}\int_\gamma^{\gamma_{p,\rm eq}} Q_{\rm trap}(\gamma')\,d\gamma'$ gives $n_{\rm trap}(\gamma) = C (\gamma_{p,\rm eq}^2/\gamma^3)\sqrt{1 - (\gamma/\gamma_{p,\rm eq})^2}$, so the free-to-trapped ratio and total cooled spectrum simplify to exact closed forms:
  $$\frac{n_{\rm free}(\gamma)}{n_{\rm trap}(\gamma)} = \frac{(\gamma/\gamma_{p,\rm eq})^2}{1 - (\gamma/\gamma_{p,\rm eq})^2}, \qquad n_{p,\rm tot}(\gamma) = n_{\rm free}(\gamma) + n_{\rm trap}(\gamma) = C\frac{\gamma_{p,\rm eq}^2}{\gamma^3}\!\left[1 - \left(\frac{\gamma}{\gamma_{p,\rm eq}}\right)^2\right]^{-1/2}.$$
  Free accelerating ions dominate the cooled ion population above $\gamma = \gamma_{p,\rm eq}/\sqrt{2}$.

---

### 6. Coupled X-Point Partition Quenching and Theorem 5 (Pólya–Nyquist Distributed-Delay Stabilization)

When upstream pair loading lowers $\sigma_{e,\rm up}$ below $\gamma_{e,\rm rad}$, the ratio of X-point lepton acceleration time to synchrotron cooling time at the non-radiative X-point energy $\alpha_e\sigma_e^*$ ($\alpha_e = 0.37$, `arXiv:2609.21118`) becomes $\mathcal{C}_X \equiv (\alpha_e\sigma_e^*/\gamma_{e,\rm rad})^2 \ll 1$. We bracket the unknown radiative 3D transition between:
- **Mode A (H25 decoupled limit):** Fixed $\eta_p = \eta_{p,\rm base}$, with only $\sigma_h$ feeding back onto $\beta_{\rm in}(\sigma_h)$ and $p_>(\sigma_h) = p_\infty + 1.2\,\sigma_h^{-1/2}$.
- **Mode B (Cooling-gated MCS26 X-point closure):**
  $$\eta_p = (1 - w_{\rm cool}) f_i^{\rm MCS}(r, \sigma_e^*) + w_{\rm cool}\max(\eta_{p,\rm base}, f_i^{\rm MCS}), \qquad w_{\rm cool} = \frac{\mathcal{C}_X}{1 + \mathcal{C}_X},$$
  where $f_i^{\rm MCS} = \Lambda/(1+\Lambda)$ with $\Lambda = r\,[1 + \max(A_{\rm 3D}(\sigma_e^*/\mu)^{-1/3} - 1, 0)/(1 + (\sigma_e^*/(3.5\mu))^2)]$, $A_{\rm 3D} = 4$, and $r = n_p / n_\pm$ (`arXiv:2609.21118` Eqs. 2–3).

Under Mode B, the upstream pair density enters the sheet with distributed readvection delay $t = y/v_{\rm in}$ governed by the 1D advective-annihilation PDE:
$$\frac{\partial n}{\partial t} - v_{\rm in}\frac{\partial n}{\partial y} = q_{\rm cap}\!\big(y;\,\sigma_e(0, t)\big) - a_{\rm ann} n(y, t)^2.$$
Linearizing around the steady-state fixed point $\sigma_e^*$ yields the characteristic equation $1 + \mathcal{G}\,\hat{K}(s)/(1 + s\tau_{\rm layer}) = 0$, where $\mathcal{G} = -\Psi'(\sigma_e^*) > 0$ is the static negative-feedback gain and $K(t) \propto q_{\rm cap}(v_{\rm in} t; \sigma_e^*)$ is the normalized readvection delay kernel ($\int_0^\infty K(t)\,dt = 1$).

**Theorem 5 (Pólya–Nyquist Distributed-Delay Stabilization):** *For any planar slab photon spectrum $F_0(\epsilon) \ge 0$ and any $\kappa_{\rm in}(\epsilon), \kappa_{\rm up}(\epsilon) > 0$, the upstream deposition kernel $K(t)$ under ballistic capture $P_{\rm cap}(v_{\rm in} t / y_{\rm cap})$ is positive, strictly decreasing, and convex on $[0,\infty)$ (being a positive integral over $(\epsilon, \mu)$ of products of two positive decreasing convex functions, $e^{-\kappa_{\rm up} v_{\rm in} t/\mu}$ and $P_{\rm cap}$, whose second derivative satisfies $(fg)'' = f''g + 2f'g' + fg'' \ge 0$). By Pólya's theorem, $\mathrm{Re}[\hat{K}(i\omega)] = \int_0^\infty \cos(\omega t) K(t)\,dt > 0$, and because $K$ is decreasing, $\mathrm{Im}[\hat{K}(i\omega)] = -\int_0^\infty \sin(\omega t) K(t)\,dt < 0$ for all $\omega > 0$. Hence $\arg[\hat{K}(i\omega)] \in (-\pi/2, 0)$ for all $\omega > 0$. Cascading with a first-order sheet transit lag $(1 + i\omega\tau_{\rm layer})^{-1}$ (whose phase also lies in $(-\pi/2, 0)$) keeps the total open-loop phase strictly inside $(-\pi, 0)$ for every $\omega > 0$. By the Nyquist stability criterion, the open-loop locus never crosses the negative real axis, so the fixed point is linearly stable for arbitrarily large feedback gain $\mathcal{G} > 0$.*

**Corollary (Dead-Zone Destabilization):** Introducing a spatial exclusion zone $q_{\rm cap}(y) = 0$ for $0 \le y < y_{\min}$ multiplies $\hat{K}(i\omega)$ by $e^{-i\omega y_{\min}/v_{\rm in}}$, breaking monotonicity/convexity, pushing the phase past $-\pi$ at finite $\omega_c$, and restoring a Hopf limit cycle once $\mathcal{G}|\mathrm{Re}[\hat{H}(i\omega_c)]| > 1$.

---

## Verification

All five analytical theorems, microphysical kernels, published benchmarks, the 18-decade phase cube, coupled Mode A/B fixed points, the NGC 1068 baryon-loading window, and the 1D advective-annihilation PDE stability theorem (plus dead-zone corollary) are independently reproduced and asserted by the self-contained script [`verify.py`](verify.py) (Python 3 stdlib + `numpy` + `scipy` only, no network, single-threaded BLAS set before `import numpy`).

### What `verify.py` checks
1. **Suite 1 (Microphysical kernels & cross-section hierarchy):** Checks $\int_0^\infty R_{\rm syn}(x)\,dx = 8\pi/(27\sqrt{3})$ to $< 10^{-6}$, continuity of CZS92 BH $\phi(\kappa)$ at $\kappa=25$, M87* $f_{\rm BH}(\gamma_p = 10^9) = 0.0603$ vs. `arXiv:2602.23435` Eq. A6 ($\sim 0.06$), Kelner–Aharonian $\langle\sigma\kappa\rangle_{p\gamma}(\rho=10) = 62.1\,\mu\mathrm{b}$, and cross-section ratios $\sigma_{\gamma\gamma}^{\max}/\langle\sigma\kappa\rangle_{p\gamma} = 2275$ and $\sigma_{\gamma\gamma}^{\max}/\hat{\sigma}_{\rm BH}^{\max} = 1.93\times 10^5$.
2. **Suite 2 (Theorems 1–3 & 18-decade phase cube):** Verifies the closed-form $E_3$ formula of Theorem 1 against direct quadrature to $< 10^{-10}$, confirms $\max f_{\rm box}(1) = 0.3348$ and $\max f_{\rm ball}(1) = 0.3292$, verifies Theorem 2a's analytical hot-enthalpy bound against numerical maxima across $\ell_{\rm up} \in [0.01, 1000]$, confirms Theorem 3's QED crossing-symmetry minimum $\mathcal{R}_{\rm QED}^{\min} = 0.6100$ at $s_0 = 5.01$ and high-energy limit $\mathcal{R}_{\rm QED}(10^6) = 0.9601$, and sweeps all 96 grid points of the 18-decade $(\ell_B, \ell_{\rm ext}, E_{\rm ext}, H/y_{\rm cap})$ phase cube confirming $\sigma_h \ge 70.5$ ($H = y_{\rm cap}$) and $\sigma_h \ge 20.0$ ($H = 0.01\,y_{\rm cap}$).
3. **Suite 3 (Theorem 4):** Verifies finite-volume free+trapped proton solutions against analytical $\gamma_{p,\rm eq} = 6.774\times 10^9$ ($< 1\%$), free-to-trapped ratio $n_{\rm free}/n_{\rm trap}$ at $0.5\,\gamma_{p,\rm eq}$ and $\gamma_{p,\rm eq}/\sqrt{2}$, and pileup collapse across $p_> \in \{2.0, 2.5, 3.0, 3.5\}$ ($f_{\rm free,rad}$ dropping from $0.1138$ at $p_>=2.0$ to $0.0006$ at $p_>=3.0$).
4. **Suite 4 (Astrophysical benchmarks & energy conservation):** Runs full self-consistent cascades + two-zone slab transfer + combined Channel I+II 1D Riccati annihilation + slab-trapped Channel III neutrons on M87* (fixed-$Q_p$ protons-only, fixed-$Q_p$ protons+primary pairs, and free+trapped $s=2.0, 2.5$), NGC 1068 (`arXiv:2310.18254` $s=3$ and `arXiv:2410.12638` $s=2$), and a luminous AGN ($\lambda_X = 0.2$). Verifies energy conservation ($0.99999\text{--}1.00029$ on M87*; $0.9415\text{--}0.9994$ on AGN coronae), Theorem 2c Riccati floor compliance on every AGN case, neutron dominance over cascade pairs in $w_{\rm up}$, the $3.9\times$ M87* $L_\nu$ pileup boost, and pion/muon synchrotron interception of the NGC 1068 PeV pileup ($< 0.7\%$ above $1\,\mathrm{PeV}$).
5. **Suite 5 (Coupled Mode A vs. Mode B fixed points & baryon-loading window):** Solves `brentq` fixed points for M87* (p-only and p+prim) and scans NGC 1068 over $\sigma_p \in [10, 10^5]$, asserting the non-monotonic Mode B peak at $\sigma_p = 30$ ($L_\nu = 1.53\times 10^{41}\,\mathrm{erg\,s^{-1}}$) and $> 20\times$ quenching at $\sigma_p = 10^5$ ($30\times$ actual: $B/A = 0.033$).
6. **Suite 6 (Theorem 5 & 1D advective-annihilation PDE):** Confirms that NGC 1068 Mode B has lumped-map Jacobian $\Psi'(\sigma_e^*) = -2.897 < -2.262$, verifies $\min\mathrm{Re}[\hat{K}(i\omega)] \ge 0$ and $\max\mathrm{Im}[\hat{K}(i\omega)] \le 0$ for the physical slab kernel, confirms unconditional damping to steady state ($\sigma_e^* = 6.16\times 10^4$, ratio $1.000$) in the 1D spatial PDE for both $\tau_{\rm layer} = 0$ and $\tau_{\rm layer} = R_{\rm sp}/c$, and verifies that inserting a dead zone $y_{\min} = 2.0\,y_{\rm cap}$ (at fixed column flux and gain) triggers a sustained $16.2\times$ Hopf limit cycle ($\sigma_e \in [8.92\times 10^3, 1.45\times 10^5]$).

### Actual output and runtime (`python3 /workspace/submission/PC-007133/verify.py`)
```text
PC-007133 VERIFICATION SUITE
==============================================================================
SUITE 1: MICROPHYSICAL KERNELS & CROSS-SECTION HIERARCHY
==============================================================================
  int R_syn(x)dx = 0.537422 (exact 0.537422); BH continuity at k=25: 1.0034
  M87* f_BH(gp=1e9, mono 0.01 eV) = 0.0603 (2602.23435 Eq. A6: ~0.06)
  sig_gg^max = 0.2123 sigma_T = 1.412e-25 cm^2
  <sigma*kappa>_pg(rho=10) = 62.1 ub; hat_sigma_BH^max = 0.73 ub
  Cross-section hierarchy: sig_gg^max / sig_pg = 2275, sig_gg^max / sig_BH = 193347
  [PASS] Suite 1

==============================================================================
SUITE 2: THEOREMS 1, 2, & 3 (UNIVERSAL NO-GO BOUNDS & 18-DECADE PHASE DIAGRAM)
==============================================================================
  Theorem 1 (alpha=1): max f_box = 0.3348 (tau=0.59), max f_ball = 0.3292 (tau=0.42)
  Theorem 2a [ell_up=  0.01, g0=  10.0, X=7.50e+00]: max E_hot=3.723e-01 <= bound=1.410e+00
  Theorem 2a [ell_up=  1.00, g0=  10.0, X=7.50e-02]: max E_hot=8.669e-02 <= bound=2.600e-01
  Theorem 2a [ell_up=  3.00, g0=2500.0, X=1.00e-04]: max E_hot=8.074e-04 <= bound=1.355e-03
  Theorem 2a [ell_up=1000.00, g0=   3.0, X=2.50e-04]: max E_hot=2.617e-04 <= bound=3.019e-03
  Theorem 2a [ell_up=1000.00, g0= 100.0, X=7.50e-06]: max E_hot=4.055e-05 <= bound=1.331e-04
  Theorem 3 (QED crossing symmetry): min R_QED = 0.6100 (at s0=5.01), R_QED(1e6) = 0.9601
    => t_readv(lambda_gg)/t_IC_KN >= 6.10 * (0.1/beta_in) for ALL s0 > 1!
  Phase cube [E_ext=   0.01 eV, H/y_cap=1.00]: global min sigma_h >= 4903.7
  Phase cube [E_ext=   0.01 eV, H/y_cap=0.01]: global min sigma_h >= 148.6
  Phase cube [E_ext=     10 eV, H/y_cap=1.00]: global min sigma_h >= 579.0
  Phase cube [E_ext=     10 eV, H/y_cap=0.01]: global min sigma_h >= 46.9
  Phase cube [E_ext=  10000 eV, H/y_cap=1.00]: global min sigma_h >= 70.5
  Phase cube [E_ext=  10000 eV, H/y_cap=0.01]: global min sigma_h >= 20.0
  Global phase-cube floor: ion-slab (H=y_cap) sigma_h >= 70.5; thin-core (H=0.01 y_cap) sigma_h >= 20.0
  [PASS] Suite 2

==============================================================================
SUITE 3: THEOREM 4 (EXACT 3D FREE+TRAPPED COOLED ION PILEUP EXPONENT)
==============================================================================
  p_>=2.0 (nu_pile=-0.50): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.1138, n_free/n_trap(0.5)=0.345, (1/sqrt2)=0.827
  p_>=2.5 (nu_pile=-0.25): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.0092, n_free/n_trap(0.5)=0.325, (1/sqrt2)=0.765
  p_>=3.0 (nu_pile=+0.00): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.0006, n_free/n_trap(0.5)=0.307, (1/sqrt2)=0.711
  p_>=3.5 (nu_pile=+0.25): gp_eq=6.764e+09 (ana 6.774e+09), f_free_rad=0.0001, n_free/n_trap(0.5)=0.291, (1/sqrt2)=0.664
  [PASS] Suite 3

==============================================================================
SUITE 4: ASTROPHYSICAL BENCHMARKS (M87*, NGC 1068, LUMINOUS AGN)
==============================================================================
  [M87* fixed-Qp p-only] E_cons=1.00001, 1z sig_e'=7.24e+05 (3.4x prim)
    Upstr: w_I/2U_B=5.04e-06, w_III/2U_B=1.27e-03, sig_e,up=4.74e+05, sig_h,up=781.9
    L_nu=3.49e+41 erg/s (>100PeV: 17.8%, E_pk=26 PeV)
  [M87* fixed-Qp p+prim] E_cons=0.99999, 1z sig_e'=4.47e+03 (707.1x prim)
    Upstr: w_I/2U_B=7.04e-04, w_III/2U_B=3.27e-03, sig_e,up=1.84e+03, sig_h,up=251.5
    L_nu=9.79e+41 erg/s (>100PeV: 14.6%, E_pk=26 PeV)
  [M87* free+trap s=2.0] E_cons=1.00029, 1z sig_e'=2.18e+05 (13.5x prim)
    Upstr: w_I/2U_B=1.79e-05, w_III/2U_B=5.19e-03, sig_e,up=1.40e+05, sig_h,up=191.7
    L_nu=1.35e+42 erg/s (>100PeV: 23.8%, E_pk=67 PeV), gp_eq=4.18e+09, f_free=0.129
  [M87* free+trap s=2.5] E_cons=1.00002, 1z sig_e'=2.21e+06 (0.4x prim)
    Upstr: w_I/2U_B=7.67e-07, w_III/2U_B=1.33e-04, sig_e,up=1.64e+06, sig_h,up=7435.1
    L_nu=3.73e+40 erg/s (>100PeV: 22.8%, E_pk=233 PeV), gp_eq=5.88e+09, f_free=0.014
  [NGC 1068 (Fiorillo+24 s=3, sig_p=1e5)] B=9.25e+04 G, ell_B=1370, E_cons=0.9994, 1z tau_T=0.67
    Upstr: f_ann=0.976, sig_e,up=2331.0 (>= Riccati floor 71.7), sig_h,pair=2291.5, sig_h,tot=222.9
    L_nu=1.29e+42 erg/s (E_pk=5.7 TeV, >1PeV=0.01%, gp_eq=8.88e+07, f_free=0.001)
  [NGC 1068 (Karavola+25 s=2, sig_p=1e5)] B=7.85e+04 G, ell_B=986, E_cons=0.9735, 1z tau_T=4.07
    Upstr: f_ann=0.637, sig_e,up=249.4 (>= Riccati floor 33.3), sig_h,pair=280.8, sig_h,tot=90.3
    L_nu=2.32e+42 erg/s (E_pk=14.5 TeV, >1PeV=0.64%, gp_eq=4.90e+07, f_free=0.130)
  [Luminous AGN (lam_X=0.2, s=2, sig_p=1e6)] B=2.36e+05 G, ell_B=7954, E_cons=0.9415, 1z tau_T=27.34
    Upstr: f_ann=0.266, sig_e,up=208.7 (>= Riccati floor 94.6), sig_h,pair=321.9, sig_h,tot=165.1
    L_nu=1.24e+43 erg/s (E_pk=27.0 TeV, >1PeV=0.12%, gp_eq=2.51e+07, f_free=0.188)
  [PASS] Suite 4

==============================================================================
SUITE 5: SELF-CONSISTENT FIXED POINTS (MODE A vs MODE B) & BARYON WINDOW
==============================================================================
  [M87* p-only Mode B] sig_e*=3.15e+06, sig_h*=12995, eta_p*=4.543e-02, L_nu*=5.54e+39 erg/s
  [M87* p+prim Mode B] sig_e*=4.11e+03, sig_h*=3225, eta_p*=2.592e-07, L_nu*=7.35e+35 erg/s
  NGC1068 sig_p=    10: [A] sh*= 10.0, se*=14347.8, L_nu=6.64e+40 | [B] se*=11864.2, eta_p*=5.205e-01, L_nu=1.04e+41 (B/A=1.571)
  NGC1068 sig_p=    30: [A] sh*= 29.0, se*=6252.9, L_nu=2.34e+41 | [B] se*=10692.8, eta_p*=2.211e-01, L_nu=1.53e+41 (B/A=0.655)
  NGC1068 sig_p=   100: [A] sh*= 81.7, se*=2157.3, L_nu=4.48e+41 | [B] se*=15270.3, eta_p*=8.953e-02, L_nu=1.09e+41 (B/A=0.244)
  NGC1068 sig_p=  1000: [A] sh*=220.2, se*=1082.1, L_nu=6.93e+41 | [B] se*=50637.7, eta_p*=3.277e-02, L_nu=5.01e+40 (B/A=0.072)
  NGC1068 sig_p= 10000: [A] sh*=214.9, se*= 811.0, L_nu=8.83e+41 | [B] se*=80669.1, eta_p*=2.038e-02, L_nu=3.77e+40 (B/A=0.043)
  NGC1068 sig_p=100000: [A] sh*=169.1, se*= 608.0, L_nu=1.16e+42 | [B] se*=78859.5, eta_p*=1.605e-02, L_nu=3.84e+40 (B/A=0.033)
  [PASS] Suite 5

==============================================================================
SUITE 6: THEOREM 5 (POLYA-NYQUIST DISTRIBUTED-DELAY STABILIZATION & 1D PDE)
==============================================================================
  Lumped map fixed point: sig_e*=7.06e+04, Psi'(sig_e*)=-2.897 (< -2.262 single-delay Hopf!)
  Physical slab kernel Polya-Nyquist check: min Re[K_hat(iw)]=+0.0000, max Im[K_hat(iw)]=+0.0000
  1D PDE [physical kernel, tau_layer=0]:      sig_e in [6.16e+04, 6.16e+04] (ratio 1.000) -> STABLE
  1D PDE [physical kernel, tau_layer=R_sp/c]: sig_e in [6.16e+04, 6.16e+04] (ratio 1.000) -> STABLE
  1D PDE [dead-zone y_min=2.0 y_cap]:         sig_e in [8.92e+03, 1.45e+05] (ratio 16.2x, <L_nu>=3.01e+40) -> HOPF LIMIT CYCLE!
  [PASS] Suite 6

==============================================================================
ALL 6 VERIFICATION SUITES PASSED IN 37.92 s
==============================================================================
```
Exit status: `0`; total runtime: `37.92 s`.

---

## Sources

All sources listed below were opened and verified directly from their LaTeX source archives:

1. Sironi, L., Uzdensky, D. A., & Giannios, D. (2025), *Relativistic Magnetic Reconnection in Astrophysical Plasmas: A Powerful Mechanism of Nonthermal Emission*, ARA&A 63, 127 — https://arxiv.org/abs/2506.02101
2. Petropoulou, M., Karavola, D., & Sironi, L. (2026), *The role of Bethe-Heitler pair production in reconnection-driven flares in M87**, ApJL 1000, L28 — https://arxiv.org/abs/2602.23435
3. Hakobyan, H., Levinson, A., Sironi, L., Philippov, A., & Ripperda, B. (2025), *Reconnection-driven Flares in M87*: Proton-Synchrotron-powered GeV Emission*, ApJL 995, L73 — https://arxiv.org/abs/2507.14002
4. Mancini, N., Comisso, L., & Sironi, L. (2026), *Energy Partition in Relativistic Electron–Positron–Ion Reconnection* — https://arxiv.org/abs/2609.21118
5. Fiorillo, D. F. G., Petropoulou, M., Comisso, L., Peretti, E., & Sironi, L. (2024), *TeV neutrinos and hard X-rays from relativistic reconnection in the corona of NGC 1068*, ApJL 961, L14 — https://arxiv.org/abs/2310.18254
6. Karavola, D., Petropoulou, M., Fiorillo, D. F. G., Comisso, L., & Sironi, L. (2025), *Neutrino and pair creation in reconnection-powered coronae of accreting black holes*, JCAP — https://arxiv.org/abs/2410.12638
7. French, O., Werner, G. R., & Begelman, M. C. (2026), *Can magnetic reconnection power neutrino emission from AGN coronae?* — https://arxiv.org/abs/2605.10559
8. Mbarek, R., Wu, J., & Most, E. R. (2026), *Hadronic Processes and the Plasma Evolution in the Magnetized Towers of Binary Neutron Star Mergers* — https://arxiv.org/abs/2605.24083
9. Yuan, C., Fiorillo, D. F. G., Petropoulou, M., & Liu, Q. (2025/2026), *Coupled Time-Dependent Proton Acceleration and Leptonic-Hadronic Radiation in Turbulent Supermassive Black Hole Coronae* — https://arxiv.org/abs/2508.08233
10. Ambrosone, A., & Fiorillo, D. F. G. (2026), *The imprint of neutron escape on non-thermal protons in AGN coronae* — https://arxiv.org/abs/2611.21047
11. Sanchez Zaballa, J. M., Karavola, D., & Petropoulou, M. (2026), *Neutrinos from magnetized Seyfert coronae: Probing magnetic reconnection with IceCube* — https://arxiv.org/abs/2612.39446
12. Argyropoulos, K. X., Petropoulou, M., & Bacchini, F. (2026), *A dynamical-system approach to relativistic magnetic reconnection with pair production* — https://arxiv.org/abs/2612.31554
13. Mehlhaff, J. M., Werner, G. R., Uzdensky, D. A., & Begelman, M. C. (2021), *Pair-Regulated Klein-Nishina Relativistic Magnetic Reconnection with Applications to Blazars and Accreting Black Holes*, MNRAS 508, 4532 — https://arxiv.org/abs/2107.01297
14. Mehlhaff, J. M., Werner, G. R., Uzdensky, D. A., & Begelman, M. C. (2024), *Kinetic simulations and gamma-ray signatures of Klein-Nishina relativistic magnetic reconnection* — https://arxiv.org/abs/2306.14261
15. Chen, A. Y., Uzdensky, D. A., & Dexter, J. (2023), *Synchrotron Pair Production Equilibrium in Relativistic Magnetic Reconnection*, ApJ 944, 173 — https://arxiv.org/abs/2209.03249
16. Hakobyan, H., Philippov, A., & Spitkovsky, A. (2019), *Effects of synchrotron cooling and pair production on collisionless relativistic reconnection*, ApJ 877, 53 — https://arxiv.org/abs/1809.10772
17. Kelner, S. R., & Aharonian, F. A. (2008), *Energy spectra of gamma-rays, electrons and neutrinos produced at interactions of relativistic protons with low energy radiation*, Phys. Rev. D 78, 034013 — https://arxiv.org/abs/0803.0688
18. Klinger, M., Rudolph, A., Rodrigues, X., Yuan, C., Fichet de Clairfontaine, G., et al. (2024), *AM$^3$: An Open-Source Tool for Time-Dependent Lepto-Hadronic Modeling of Astrophysical Sources*, ApJS — https://arxiv.org/abs/2312.13371
19. Karavola, D., & Petropoulou, M. (2024), *A closer look at the electromagnetic signatures of Bethe-Heitler pair production process in blazars*, JCAP 07, 006 — https://arxiv.org/abs/2401.05534

---

## Comparison with known results

- **Physics Commons GitHub Issue `#10207` and prior submissions:** No prior solution submissions exist for `PC-7133` / `PC-007133` on `OpenRSI-Foundation/physics-commons`. Issue `#10207` (challenge upheld 2026-12-27) established that the hot-magnetization feedback question originates in Sironi, Uzdensky & Giannios (2025, `arXiv:2506.02101`, Sec. 8.1 and Sec. 6.2.2 item v), rather than `arXiv:2602.23435`. Our Theorems 1–5 directly resolve the physical gap identified in `#10207` and `arXiv:2506.02101`.
- **M87* magnetospheric flares (`arXiv:2602.23435`, `arXiv:2507.14002`):** Petropoulou, Karavola & Sironi (`arXiv:2602.23435`) used a one-zone spherical ATHE$\nu$A model with fixed proton injection ($s = 2, \eta_p = 0.5$) and found local cold enrichment $n_\pm^{\rm(prim+sec)} \simeq 560\,n_\pm^{\rm(prim)}$ ($\sigma_e' \simeq 10^{3.8} = 6.3\times 10^3$), asserting that proton acceleration remains unaltered under `arXiv:2507.14002` (H25). Our one-zone limit with primary pairs closely reproduces their benchmark ($\sigma_e' = 4.47\times 10^3$, $707\times$ primary), while our two-zone slab transfer and kinetic feedback model yields three corrections: (i) upstream pair enthalpy is tiny ($w_{\rm I}/2U_B = 5.04\times 10^{-6}$ protons-only, $7.04\times 10^{-4}$ with primary pairs), whereas slab-escaping photomeson neutrons dominate upstream enthalpy ($w_{\rm III}/2U_B = 1.27\text{--}5.19\times 10^{-3}$), leaving $\sigma_{h,\rm up} = 192\text{--}782 \gg 1$ ($\beta_{\rm in} \ge 0.0997$); (ii) driving $\sigma_{e,\rm up} = 1.84\times 10^3 \ll \gamma_{e,\rm rad} = 3.7\times 10^6$ invalidates the strong-cooling X-point assumption of H25 and activates the non-radiative `arXiv:2609.21118` partition, collapsing $\eta_p^*$ to $2.59\times 10^{-7}$ in Mode B unless 3D post-X-point acceleration overrides X-point partition; and (iii) solving the coupled free+trapped cooled proton kinetics (Theorem 4) reveals a $\nu_{\rm pile} = -1/2$ free-proton pileup at $\gamma_{p,\rm eq} = 4.18\times 10^9$ ($38\%$ below $\gamma_{p,\rm rad}$) that enhances $L_\nu$ by $3.9\times$ and $> 100\,\mathrm{PeV}$ neutrino power by $5.2\times$.
- **AGN coronae and NGC 1068 (`arXiv:2310.18254`, `arXiv:2410.12638`, `arXiv:2605.10559`, `arXiv:2611.21047`, `arXiv:2612.39446`):** Fiorillo et al. (`arXiv:2310.18254`, $s=3, \sigma_p \sim 10^5$) and Karavola et al. (`arXiv:2410.12638`, $s=2,3$) found one-zone coronal $\tau_T \sim 0.1\text{--}10$ without spatial upstream transfer or dynamical feedback; our one-zone limit reproduces $\tau_T = 0.67$ (`2310.18254`) and $4.07$ (`2410.12638`). Extending to two-zone upstream loading with 1D Riccati annihilation shows that upstream pair enrichment is strictly bounded by Theorem 2c ($\sigma_{e,\rm up} = 249.4\text{--}2331 \ge \sigma_{e,\rm floor} = 33.3\text{--}71.7$; $\sigma_{h,\rm tot} = 90.3\text{--}222.9$), extending Ambrosone & Fiorillo (`arXiv:2611.21047`) by proving slab-trapped neutrons dominate upstream enthalpy yet still preserve $\sigma_h \gg 1$. Crucially, French, Werner & Begelman (`arXiv:2605.10559`) operated in a transrelativistic $\sigma_p \in [0.18, 0.70]$ regime without relativistic pair feedback, whereas Sanchez Zaballa et al. (`arXiv:2612.39446`) empirically constrained $\sigma_p \lesssim 10^4$ in BASS Seyferts from IceCube data. Our Mode B coupling of `arXiv:2609.21118` independently identifies a plasma-physics baryon-loading optimum near $\sigma_p \simeq 30$ (with $30\times$ quenching at $\sigma_p = 10^5$) and demonstrates that strong coronal $B \sim 8\times 10^4\,\mathrm{G}$ diverts the $s=2$ free-proton pileup energy via pion/muon synchrotron cooling into the pair cascade rather than PeV neutrinos.
- **Turbulent coronae & magnetar towers (`arXiv:2508.08233`, `arXiv:2605.24083`):** Yuan et al. (`arXiv:2508.08233`) coupled cascade-photon cooling to stochastic Fokker–Planck proton acceleration in turbulent coronae without sheet geometry or upstream magnetization feedback; Mbarek, Wu & Most (`arXiv:2605.24083`) studied calorimetric $pp$ cascades in $B \sim 10^{15}\text{--}10^{16}\,\mathrm{G}$ magnetar towers ($\ell_B \gg 10^6$) without upstream $\sigma_h$ regulation. Theorem 2c immediately proves that at $\ell_B \gg 10^6$ upstream cold pair loading is annihilation-capped at $\sigma_{e,\rm up} \gtrsim 10^3$, confirming that pair feedback cannot reduce $\sigma_h$ to $\mathcal{O}(1)$ in magnetar reconnection layers either.
- **Purely leptonic pair-regulated reconnection (`arXiv:1809.10772`, `arXiv:2107.01297`, `arXiv:2209.03249`, `arXiv:2306.14261`, `arXiv:2612.31554`):** Mehlhaff et al. (`arXiv:2107.01297`, `arXiv:2306.14261`) found hot-enthalpy $\sigma_h$ regulation to $\mathcal{O}(1\text{--}10)$ and period-doubling swing cycles in a thin pure-pair KN layer, and Argyropoulos, Petropoulou & Bacchini (`arXiv:2612.31554`) analyzed cold monoenergetic one-zone leptonic bifurcations. Our Theorems 1–3 establish why hadronic layers cannot replicate Mehlhaff-type hot-enthalpy $\sigma_h$ collapse (cross-section mismatch + ion-slab thickness + synchrotron/QED crossing-symmetry cooling), while Theorem 5 generalizes delay-stability analysis beyond lumped maps (`arXiv:2107.01297`) by proving via Pólya's theorem that monotone-convex radiative-transfer kernels unconditionally stabilize arbitrarily strong negative pair feedback unless a spatial dead zone breaks convexity.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-124 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
