# PC-5330: Effective pseudo-critical baryon densities and excitation-sensitive signatures separating soft and hard deconfinement

## Result

Within two independent published effective descriptions of low-temperature, fixed-composition baryonic matter above nuclear saturation ($n_0 = 0.16\,\mathrm{fm}^{-3}$)—the finite-$T$ restricted-Fock-space IdylliQ model of Bluhm, Fujimoto, and Nahrgang (`arXiv:2604.00247`, Yukawa quark-saturation kernel) and the finite-$T$ extension of the relativistic Quarkyonic Quark–Meson Coupling (QQMC) model of Saito, Miyatsu, and Cheoun (`arXiv:2512.04505`, `arXiv:2603.19839`, `arXiv:2611.40584`, Gaussian harmonic-oscillator kernel with in-medium nucleon swelling and $\sigma,\omega,\rho$ mean fields)—coupled to either geometric baryon-core overlap (`arXiv:2008.08436`, $r_{\rm hard}\approx 0.45\text{--}0.55\,\mathrm{fm}$, $p_{\rm core}\in[0.34,0.74]$) or perturbative quark Debye screening (`arXiv:2409.12088`, $T_c=158\,\mathrm{MeV}$), **excitation-sensitive observables can separately identify soft deconfinement (nucleon-cloud overlap / quark saturation) and hard deconfinement (short-distance core overlap / valence-quark delocalization), but identifiability is strictly conditional on the observable, temperature regime, infrared saturation-smearing width $w$, and cloud-to-core scale ratio.**

Our principal analytical and computational results are:

1. **Closed-form Sommerfeld temperature-renormalization theorem in finite-$T$ IdylliQ (`2604.00247`):** In the restricted-Fock-space thermodynamics of `2604.00247`, the physical temperature $T=(\partial\varepsilon/\partial s)_{n_B}$ never equals the Fermi–Dirac Lagrange parameter $\hat T$ above quark saturation, even as $T\to 0$. For arbitrary infrared regulator $\alpha_\nu(k_{\rm bu}) = 1 + (w/k_{\rm bu})^\nu$ ($\nu>0$), color number $N_c$, and isospin factor $f_{\rm iso}\in\{1\text{ (SNM)}, 2/3\text{ (PNM)}\}$, the closed-form zero-temperature renormalization ratio within the model is
   $$Z_T(n_B;w,\nu) \equiv \lim_{\hat T\to 0}\frac{T}{\hat T} = 1 - \frac{R_w}{1-R_w}(E_{\rm sh}-E_{\rm bu})\frac{E_{\rm sh}}{k_{\rm sh}}\!\left(\frac{1}{k_{\rm sh}}+\frac{1}{N_c\Lambda}\right),$$
   verified to $\le 1.0\times 10^{-4}$ relative accuracy against the full finite-$T$ Jacobian at $T=0.05\,\mathrm{MeV}$ across $w\in\{0,0.05,0.15\}\,\mathrm{GeV}$. As $n_B\to\infty$ (for any finite $w\ge 0$), $Z_T$ approaches the universal $w$-independent limit (written for SNM; replace $N_c^3\to f_{\rm iso}N_c^3$ for general isospin fraction)
   $$Z_T(\infty) = 1 + (N_c^3 - 1)\ln\!\left(1 - \frac{1}{N_c^3}\right) = \frac{1}{2 N_c^3} + \frac{1}{6 N_c^6} + \cdots \quad (=0.01875147\text{ at }N_c=3),$$
   so confined IdylliQ Sommerfeld entropy $s_{\rm IdylliQ}/T = (d/6) k_{\rm sh} E_{\rm sh}/Z_T$ exceeds deconfined massless quark entropy $s_Q/T$ by $N_c/Z_T(\infty) \simeq 2 N_c^4$ ($159.99$ at $N_c=3$; $1246.66$ at $N_c=5$; $4797.33$ at $N_c=7$). Because the baryon shell's thermal penetration scale is compressed to $T_{\rm sh}(n_B)=Z_T(E_{\rm sh}-E_{\rm bu})$, at $T\sim 5\text{--}20\,\mathrm{MeV}$ the confined entropy becomes sublinear in $T$ ($\alpha_s \equiv c_V/s \approx 0.61\text{--}0.75 < 1$).

2. **Finite-$T$ non-analyticity and $Z_T$ self-regularization theorem for unregularized `2604.00247` ($w=0$):** Contrary to the expectation that smooth finite-$T$ Fermi–Dirac smearing removes the $T=0$ quark-saturation singularity (`2603.19839`), holding physical $T>0$ fixed in unregularized `2604.00247` yields the quadratic onset law $A k_{\rm bu}^2 + (C_T\gamma_0 T)k_{\rm bu} = B_n(n_B - n_{\rm sat}(T))$ with thermal crossover width $\delta n_{\rm cross}(T) = (C_T\gamma_0 T)^2/(4 A B_n) \propto T^4$. For $\delta n_B \gg \delta n_{\rm cross}(T)$ (e.g., $T=1\,\mathrm{MeV}$), $k_{\rm bu}\propto \delta n_B^{1/2}$ and $\partial(s/T)/\partial n_B \propto \delta n_B^{-1/2}$; for $0<\delta n_B\ll\delta n_{\rm cross}(T)$ (e.g., $T=10\,\mathrm{MeV}$), $Z_T$ thermal feedback self-regularizes $\partial(s/T)/\partial n_B$ into a finite $11.4\times$ jump discontinuity ($1.658\to 18.85\,\mathrm{fm}^{-2}$), **while forcing the specific heat $c_V(T,n_B) = c_V^-(T)/[1+\gamma_0 T C_T/(2 A k_{\rm bu})]$ to collapse linearly to $0^+$ at $n_{\rm sat}(T)^+$** ($3.593 \to 0.0110\,\mathrm{fm}^{-2}$ at $\delta n_B = 10^{-5}\,n_0$, slope $+0.987$). Introducing the published infrared regulator $\alpha_\nu(k_{\rm bu})=1+(w/k_{\rm bu})^\nu$ (`2611.40584`, $\nu=1$ for Yukawa, $\nu=2$ for Gaussian) changes the small-$k_{\rm bu}$ scaling of the bulk subtraction to linear in $k_{\rm bu}$, removing the $c_V\to 0$ collapse ($c_V/T=3.682\,\mathrm{fm}^{-2}$ at $w=0.05\,\mathrm{GeV}$) while preserving Maxwell consistency ($6.78\times 10^{-6}$ relative error).

3. **Reproducible derivative-extremum criteria and observable-specific two-stage signatures (benchmark: IdylliQ $\Lambda=0.30\,\mathrm{GeV}$, $w=0.05\,\mathrm{GeV}$ + Core Percolation $r_{\rm hard}=0.50\,\mathrm{fm}$, $T=10\,\mathrm{MeV}$, SNM, causal $c_{s,T}^2\in[0.022,0.722]$):**
   - **Entropy density $s(T,n_B)/T$** distinguishes soft and hard deconfinement by **opposite-sign extrema** of $\partial(s/T)/\partial u$ ($u\equiv n_B/n_0$): a positive maximum at $n_{\rm pc}^{\rm soft} = 1.4\,n_0$ ($+3.707\,\mathrm{fm}^{-2}$) from baryon-shell expulsion and $Z_T<1$, followed by a negative minimum at $n_{\rm pc}^{\rm hard} = 7.6\,n_0$ ($-0.472\,\mathrm{fm}^{-2}$) as the enhanced baryon shell dissolves into $N_c$ quark Fermi surfaces.
   - **Specific heat $c_V(T,n_B)/T$** detects soft deconfinement ($1.4\,n_0$, $+2.549\,\mathrm{fm}^{-2}$) but becomes **blind to hard deconfinement at $T=10\,\mathrm{MeV}$** because sublinear scaling ($\alpha_s=0.61\text{--}0.75$) suppresses $c_{V,\rm conf}=\alpha_s s_{\rm conf}$ down to $c_{V,Q}=s_Q$; opposite-sign two-stage separation in $c_V/T$ is recovered only at $T\lesssim 5\,\mathrm{MeV}$ ($T\ll T_{\rm sh}$).
   - **Thermal conductivity $\kappa(T,n_B)$** (anchored to BHF Av18+UIX nuclear transport `2004.14909` and Landau-damped degenerate quark transport `hep-ph/9401300`, mixed via 3D symmetric Effective Medium Theory) exhibits **three distinct thermal regimes** governed by the sign-reversal temperature $T_{\rm cross}^{(\kappa)}$ where $\kappa_{\rm conf}(T,n_H)=\kappa_Q(T,n_H)$ ($T_{\rm cross}^{(\kappa)}=0.2373, 0.3561, 0.4751\,\mathrm{MeV}$ at $\alpha_s=0.30, 0.45, 0.60$):
     1. $T < T_{\rm cross}^{(\kappa)}$ ($0.05\text{--}0.2\,\mathrm{MeV}$): $\kappa_{\rm conf}\propto T^{-1} > \kappa_Q\propto T^0$ produces **opposite-sign** extrema in $\partial\ln\kappa/\partial u$ ($+1.348$ at $1.2\,n_0$; $-0.330$ at $7.4\,n_0$ at $0.05\,\mathrm{MeV}$).
     2. $T \approx T_{\rm cross}^{(\kappa)}$ ($0.5\,\mathrm{MeV}$): a **thermal blind spot** where the hard-deconfinement extremum in $\partial\ln\kappa/\partial u$ vanishes completely.
     3. $T > T_{\rm cross}^{(\kappa)}$ ($2\text{--}20\,\mathrm{MeV}$): $\kappa_Q \gg \kappa_{\rm conf}$ produces **two positive maxima** in $\partial\ln\kappa/\partial u$ ($1.4\,n_0$ [$+1.160$] and $5.6\,n_0$ [$+1.968$] at $T=10\,\mathrm{MeV}$).
   - **Thermal-conductivity temperature exponent $\alpha_\kappa \equiv -(\partial\ln\kappa/\partial\ln T)_{n_B}$** acts as a **hard-deconfinement-selective filter** driven by the transition from confined Fermi-liquid scattering ($\alpha_\kappa\ge 1$, rising to $1.70$ at $4\,n_0$ from sublinear $c_V$) to transverse-gluon Landau damping ($\alpha_\kappa\to 0$, dropping to $0.007$ at $10\,n_0$). Its negative slope $-\partial\alpha_\kappa/\partial u$ peaks cleanly at $n_{\rm pc}^{\rm hard}=5.6\,n_0$ ($+1.548$ at $10\,\mathrm{MeV}$) and **resolves hard deconfinement even at the $T=0.5\,\mathrm{MeV}$ blind spot of $\kappa$ itself** ($6.2\,n_0$, $+0.197$).
   - **Baryon-number diffusion $D_B(T,n_B)$:** Both relativistic hydrodynamic diffusion $D_B^{\rm hydro} = \frac{c_{s,T}^2}{\varepsilon+P}T\kappa$ and Einstein/Fermi-liquid diffusion $D_B^{\rm Ein} = \frac{3\mu_B c_{s,T}^2}{\langle k v\rangle} D_B^{\rm kin}$ display **two sharp positive maxima** in $\partial\ln D_B/\partial u$ ($1.2\,n_0$ [$+3.635/+4.022$] via quarkyonic stiffening of $c_{s,T}^2$, and $5.6\,n_0$ [$+2.182/+2.310$] via quark conduction), and remain two-stage-separable even at large smearing $w=0.30\,\mathrm{GeV}$ or without $Z_T$ renormalization ($\hat T=T$) where $s/T$ and $\kappa$ lose their soft peak. Conversely, bare kinematic self-diffusion $D_B^{\rm kin}=\frac{1}{3}\langle v^2\rangle\tau_D$ is predominantly hard-deconfinement-selective ($+1.924$ at $5.6\,n_0$ vs $+0.493$ at $1.3\,n_0$), quantifying the baryon-transport order-parameter proposal of `2008.08436`.

4. **Systematic dependence on physical inputs, observable-ordering hierarchy, and merger boundaries:**
   - **Observable ordering (both IdylliQ and QQMC):** $n_{\rm pc}^{\rm soft}(D_B) \le n_{\rm pc}^{\rm soft}(\kappa) \le n_{\rm pc}^{\rm soft}(s/T)$, whereas $n_{\rm pc}^{\rm hard}(\kappa_{\rm EMT}, \alpha_\kappa, D_B) < n_{\rm H}^{\rm geo} < n_{\rm pc}^{\rm hard}(\kappa_{\rm Mat}, s/T)$, producing a $\sim 2.0\,n_0$ systematic spread across observables and kinetic mixing rules ($\kappa_{\rm par}$ vs $\kappa_{\rm EMT}$ vs $\kappa_{\rm Mat}$) at fixed $r_{\rm hard}=0.50\,\mathrm{fm}$.
   - **Smearing-width merger boundary:** Increasing $w$ delays and weakens soft deconfinement: in Yukawa IdylliQ ($\Lambda=0.30\,\mathrm{GeV}, T=10\,\mathrm{MeV}$), $\partial(s/T)/\partial u$ loses its negative hard minimum for $w\ge 0.10\,\mathrm{GeV}$, loses its soft peak completely by $w=0.30\,\mathrm{GeV}$ (where $\kappa_{\rm EMT}$ also loses its soft peak), while $D_B^{\rm hydro}$ and $D_B^{\rm Ein}$ still resolve both peaks ($1.4, 5.4\,n_0$). In relativistic QQMC (`2603.19839`/`2611.40584`, $r_p=0.7\,\mathrm{fm}$), $w=0.2\text{--}0.3\,\mathrm{GeV}$ cleanly separates both stages across $s/T$, $\kappa$, $D_B$, and $-\partial\alpha_\kappa/\partial u$, whereas the heavy-ion flow-favored width $w=0.4\,\mathrm{GeV}$ (`2611.40584`) **merges soft and hard deconfinement into a single broad peak at $5.52\text{--}5.77\,n_0$** in $s/T$, $c_V/T$, $\kappa_{\rm EMT}$, and $D_B^{\rm hydro}$ (only $D_B^{\rm Ein}$ retains a weak shoulder at $2.29\,n_0$).
   - **Opposite thermal drift under Debye screening (H2):** Increasing $T=5\to 30\,\mathrm{MeV}$ shifts $n_{\rm pc}^{\rm soft}$ upward ($1.3\to 1.9\,n_0$ in $\kappa_{\rm EMT}$) via Fermi-surface thermal smearing while shifting $n_{\rm pc}^{\rm hard}$ downward ($11.4\to 10.4\,n_0$ in $s/T$; $8.8\to 8.4\,n_0$ in $-\partial\alpha_\kappa/\partial u$) via $m_D^2(T,\mu_q)$, narrowing the intermediate quarkyonic window.
   - **Composition (PNM vs SNM), scale ratios ($\Lambda, r_p, r_{\rm hard}$), and large-$N_c$ scaling:** Pure neutron matter widens the soft–hard separation relative to SNM by $\sim 5\text{--}10\%$ in Yukawa IdylliQ (analytic leading ratio $\frac{1}{2}(3/2)^{3/2}=0.919$) and by $\sim 25\text{--}35\%$ in Gaussian QQMC (analytic leading ratio $\frac{3}{4}=0.750$; $n_{\rm pc}^{\rm soft}$ drops from $2.79\to 2.04\,n_0$ in $s/T$ and $2.29\to 1.79\,n_0$ in $\kappa_{\rm EMT}$ at $r_p=0.7\,\mathrm{fm}, w=0.2\,\mathrm{GeV}$). Increasing $\Lambda=0.30\to 0.40\,\mathrm{GeV}$ or shrinking $r_p=0.8\to 0.6\,\mathrm{fm}$ shifts $n_{\rm pc}^{\rm soft}$ upward ($1.4\to 3.0\,n_0$ and $2.29\to 3.78\,n_0$ in $\kappa_{\rm EMT}$), while shrinking $r_{\rm hard}=0.55\to 0.45\,\mathrm{fm}$ shifts $n_{\rm pc}^{\rm hard}$ from $4.2\to 7.8\,n_0$ ($\kappa_{\rm EMT}$) and $5.8\to 10.4\,n_0$ ($s/T$). Parametrically in $N_c$, $n_{\rm hard}^{\rm Debye}/n_{\rm soft} \propto N_c^3$ ($9.5, 44.4, 119.4$ for $N_c=3,5,7$).
   - **Single-stage falsification control:** The excluded-volume finite-$T$ quarkyonic model of Sen & Warrington (`2002.11133`, $n_{\rm hc}=2.5\,n_0, T=10\,\mathrm{MeV}$) produces strictly a single onset peak in $\partial(s/T)/\partial u$ ($+11.568\,\mathrm{fm}^{-2}$ at $2.20\,n_0$) preceded by a pre-onset dip ($-2.011$ at $2.00\,n_0$) and monotone decay thereafter, confirming that our derivative criteria generate no false-positive two-stage signatures.

## Claim

partial result

## Which open part

This work directly addresses the remaining open question of **PC-5330** (*"Can excitation-sensitive observables such as entropy density $s(T,n_B)$, thermal conductivity or baryon-number diffusion distinguish these two crossovers? Calculate the density dependence of at least one such observable and state a reproducible criterion, such as a maximum in its density derivative, for assigning an effective crossover density. Determine whether the two changes are separately identifiable and report the dependence of any inferred densities on the observable and physical inputs"*):

- **What was previously settled:** Fukushima, Kojo, and Weise (`2008.08436`) proposed the two-stage scenario from nucleon cloud/core radii and geometric/quantum percolation, conjecturing qualitatively that $s(T,n_B)$, $\kappa$, and $D_B$ might distinguish the stages without performing a finite-$T$ calculation. Fujimoto, Kojo, and McLerran (`2306.04304`), Kojo (`2412.20442`), and Saito, Miyatsu, and Cheoun (`2512.04505`, `2603.19839`, `2611.40584`) constructed $T=0$ soft-deconfinement EoS models; Bluhm, Fujimoto, and Nahrgang (`2604.00247`) formulated finite-$T$ IdylliQ statistical mechanics in Lagrange-multiplier variables $(\hat T,\hat\mu)$ while deferring $s(T,n_B)$ at fixed physical $T$, susceptibilities, transport coefficients, and hard deconfinement to future work.
- **What this submission resolves:** We prove two closed-form analytical theorems within `2604.00247`, construct thermodynamically consistent, causal two-stage models anchored to both `2604.00247` and `2603.19839`/`2611.40584` coupled to `2008.08436` / `2409.12088` hard deconfinement and `2004.14909` / `hep-ph/9401300` transport, compute all four excitation-sensitive observables ($s/T$, $c_V/T$, $\kappa$ & $\alpha_\kappa$, and $D_B$), formulate explicit reproducible derivative-extremum criteria, map the parameter-space boundaries under which soft and hard deconfinement are separately identifiable vs merged, and quantify the dependence of inferred pseudo-critical densities on observable, $T$, $\Lambda$, $r_p$, $w$, $r_{\rm hard}$, $\alpha_s$, $N_c$, composition, kinetic mixing, and relaxation-time assumptions.
- **Why claimed as `partial result`:** Because QCD at baryon densities $n_B\sim 1\text{--}10\,n_0$ and low $T$ lacks a direct lattice QCD solution due to the sign problem, our quantitative predictions are anchored to published effective models rather than non-perturbative QCD directly, and omit color-superconducting (2SC/CFL) pairing gaps $\Delta(n_B)$ (which exponentially suppress quark contributions to $s$ and $\kappa$ for $T\ll\Delta$, cf. `hep-ph/0204132`) and non-equilibrium kinetic fluctuation corrections beyond the relaxation-time approximation and effective-medium mixing.

## Derivation

### 1. Finite-$T$ Restricted-Fock-Space Thermodynamics and Closed-Form Theorems (`2604.00247`)

In the finite-$T$ IdylliQ model (`2604.00247`, Eqs. (2), (100)–(101), (103), (105)–(106), and Appendix B Eqs. (B1), (B9), (B15)) with nucleon degeneracy $d$ ($4$ for SNM, $2$ for PNM), isospin quark-saturation factor $f_{\rm iso}\in\{1, 2/3\}$, nucleon dispersion $E_B(k)=\sqrt{k^2+M_N^2}$, and Yukawa duality kernel $\varphi(\mathbf q)=\frac{2\pi^2}{\Lambda^3}\frac{e^{-q/\Lambda}}{q/\Lambda}$, the KKT-optimal baryon momentum distribution is
$$f_B(k) = \frac{1}{f_{\rm iso}N_c^3}\Theta(k_{\rm bu}-k) + f_{\rm FD}(k)\Theta(k-k_{\rm bu}), \qquad f_{\rm FD}(k) = \left[e^{(E_B(k)-\hat\mu)/\hat T}+1\right]^{-1}.$$
Introducing the infrared saturation regulator $\alpha_\nu(k_{\rm bu}) = 1 + (w/k_{\rm bu})^\nu$ (`2611.40584`, with $\nu=1$ for the Yukawa kernel whose bulk integral scales as $k_{\rm bu}^2$, and $\nu=2$ for the Gaussian QQMC kernel whose bulk integral scales as $k_{\rm bu}^3$), the bulk cutoff $k_{\rm bu}=N_c q_{\rm bu}$ is fixed by
$$F(q_{\rm bu},\hat T,\hat\mu) \equiv g_{\rm all}(\hat T,\hat\mu) - \alpha_\nu(k_{\rm bu})\,\Delta_{\rm bu}(q_{\rm bu},\hat T,\hat\mu) - 1 = 0,$$
where $g_{\rm all} = \frac{f_{\rm iso}N_c^3}{\Lambda^2}\int_0^\infty dp\, p e^{-p/\Lambda} f_{\rm FD}(N_c p)$ and $\Delta_{\rm bu} = \frac{f_{\rm iso}N_c^3}{\Lambda^2}\int_0^{q_{\rm bu}} dp\, p e^{-p/\Lambda} f_{\rm FD}(N_c p) - \big[1 - e^{-q_{\rm bu}/\Lambda}(1+q_{\rm bu}/\Lambda)\big]$. (For $w>0$, $\alpha_1(k_{\rm bu})\Delta_{\rm bu}$ is strictly increasing across the entire hadronic/quarkyonic regime $q_{\rm bu}/\Lambda < 1.79$, corresponding to $n_B \lesssim 40\,n_0$.)

The density $n_B$, energy density $\varepsilon$, and consistent entropy density $s$ (`2604.00247`, Appendix B, Eqs. (B1), (B9), and (B15)) are
$$n_B = \frac{d}{6\pi^2 f_{\rm iso}N_c^3}k_{\rm bu}^3 + \frac{d}{2\pi^2}\int_{k_{\rm bu}}^\infty dk\,k^2 f_{\rm FD}(k), \qquad \varepsilon = \frac{d}{2\pi^2 f_{\rm iso}N_c^3}\int_0^{k_{\rm bu}} dk\,k^2 E_B(k) + \frac{d}{2\pi^2}\int_{k_{\rm bu}}^\infty dk\,k^2 E_B(k) f_{\rm FD}(k),$$
$$s = -\frac{d}{2\pi^2 f_{\rm iso}N_c^3}\int_0^{k_{\rm bu}} dk\,k^2\left[\ln f_{\rm FD}+\left(\frac{1}{f_{\rm FD}}-1\right)\ln(1-f_{\rm FD})\right] - \frac{d}{2\pi^2}\int_{k_{\rm bu}}^\infty dk\,k^2\big[f_{\rm FD}\ln f_{\rm FD}+(1-f_{\rm FD})\ln(1-f_{\rm FD})\big].$$
Physical $(T,\mu_B)$ follow from the thermodynamic Jacobians (`2604.00247`, Sec. VI, Eqs. (105)–(106), and Appendix B):
$$T = \left(\frac{\partial\varepsilon}{\partial s}\right)_{n_B} = \frac{\partial(\varepsilon,n_B)/\partial(\hat T,\hat\mu)}{\partial(s,n_B)/\partial(\hat T,\hat\mu)}, \qquad \mu_B = \left(\frac{\partial\varepsilon}{\partial n_B}\right)_s = \frac{\partial(\varepsilon,s)/\partial(\hat T,\hat\mu)}{\partial(n_B,s)/\partial(\hat T,\hat\mu)}, \qquad f = \varepsilon - T s.$$
Generalizing Appendix B to arbitrary $w\ge 0$ yields closed-form analytical derivatives $\partial k_{\rm bu}/\partial\hat T = -N_c(\partial F/\partial\hat T)/(\partial F/\partial q_{\rm bu})$ and $\partial k_{\rm bu}/\partial\hat\mu = -N_c(\partial F/\partial\hat\mu)/(\partial F/\partial q_{\rm bu})$, verified against central finite differences to $|\delta T|=3.33\times 10^{-11}\,\mathrm{GeV}$ and $|\delta\mu_B|=1.46\times 10^{-11}\,\mathrm{GeV}$.

#### Theorem 1 (Closed-Form Sommerfeld Renormalization $Z_T$ and Large-$N_c$ Entropy Enhancement)
In the degenerate limit $\hat T\to 0$ with $k_{\rm bu}<k_{\rm sh}=\sqrt{\hat\mu^2-M_N^2}$, all bulk integrals of $f_{\rm FD}(1-f_{\rm FD})$ and $\partial s_{\rm bu}/\partial k_{\rm bu}$ are exponentially suppressed as $O(e^{-(E_{\rm sh}-E_{\rm bu})/\hat T})$. Expanding the shell integrals to $O(\hat T^2)$ via the Sommerfeld lemma gives:
- $n_M \equiv (\partial n_B/\partial\hat\mu)_{\rm ex} = \frac{d}{2\pi^2}k_{\rm sh}E_{\rm sh}$, $\quad n_T/n_M = \frac{\pi^2}{3}\hat T\!\left(\frac{E_{\rm sh}}{k_{\rm sh}^2}+\frac{1}{E_{\rm sh}}\right)$,
- $e_M = E_{\rm sh} n_M$, $\quad e_T - E_{\rm sh}n_T = \hat T s_T = \frac{d}{6}k_{\rm sh}E_{\rm sh}\hat T$,
- $F_M = \frac{f_{\rm iso}N_c^2}{\Lambda^2} q_{\rm sh} e^{-q_{\rm sh}/\Lambda}\frac{E_{\rm sh}}{k_{\rm sh}} = \frac{f_{\rm iso}N_c}{\Lambda^2} E_{\rm sh} e^{-k_{\rm sh}/(N_c\Lambda)}$, $\quad F_T/F_M = \frac{\pi^2}{3}\hat T\!\left(\frac{1}{E_{\rm sh}}-\frac{E_{\rm sh}}{k_{\rm sh} N_c\Lambda}\right)$,
- $C_n \equiv \partial n_B/\partial k_{\rm bu} = -\frac{d}{2\pi^2}(1 - (f_{\rm iso}N_c^3)^{-1})k_{\rm bu}^2$, $\quad C_e = E_{\rm bu} C_n$, $\quad C_s = 0$.

Substituting into $J_{\varepsilon n}/(\hat T J_{sn})$ yields exact cancellation of the $1/E_{\rm sh}$ terms in $(n_T/n_M - F_T/F_M)$ and exact cancellation of $(1-(f_{\rm iso}N_c^3)^{-1})\cdot\frac{f_{\rm iso}N_c^3}{f_{\rm iso}N_c^3-1}=1$, producing the closed-form identity
$$Z_T(n_B;w,\nu) \equiv \lim_{\hat T\to 0}\frac{T}{\hat T} = 1 - \frac{R_w}{1-R_w}(E_{\rm sh}-E_{\rm bu})\frac{E_{\rm sh}}{k_{\rm sh}}\!\left(\frac{1}{k_{\rm sh}}+\frac{1}{N_c\Lambda}\right),$$
where
$$R_w = \frac{k_{\rm bu}}{k_{\rm sh}} e^{-(q_{\rm sh}-q_{\rm bu})/\Lambda}\left[\alpha_\nu(k_{\rm bu}) - \frac{\nu\Lambda^2}{q_{\rm bu}^2}\left(\frac{w}{k_{\rm bu}}\right)^\nu e^{q_{\rm bu}/\Lambda} g_{\rm Yuk}(q_{\rm bu})\right]^{-1}, \qquad g_{\rm Yuk}(q) \equiv 1 - e^{-q/\Lambda}\!\left(1+\frac{q}{\Lambda}\right).$$
As $n_B\to\infty$, $(w/k_{\rm bu})^\nu\to 0$, $q_{\rm sh}-q_{\rm bu}\to -\Lambda\ln(1-(f_{\rm iso}N_c^3)^{-1})$, $R_w\to 1-(f_{\rm iso}N_c^3)^{-1}$, and $(E_{\rm sh}-E_{\rm bu})/(N_c\Lambda)\to -\ln(1-(f_{\rm iso}N_c^3)^{-1})$, giving the universal asymptotic limit (for SNM, $f_{\rm iso}=1$; replace $N_c^3\to f_{\rm iso}N_c^3$ in general)
$$Z_T(\infty) = 1 + (N_c^3-1)\ln\!\left(1-\frac{1}{N_c^3}\right) = \frac{1}{2N_c^3} + \frac{1}{6N_c^6} + \cdots.$$
Hence $s_{\rm IdylliQ}(T,n_B)/T = \frac{d}{6}k_{\rm sh}E_{\rm sh}/Z_T(n_B)$ exceeds deconfined massless quark matter $s_Q/T = \frac{d N_c}{6}q_F^2$ (with $k_{\rm sh}\to N_c q_F$) by $s_{\rm IdylliQ}/s_Q \to N_c/Z_T(\infty) \simeq 2 N_c^4$. Even in a naive quasiparticle control without $Z_T$ ($\hat T=T$), the shell push $k_{\rm sh}\to N_c q_F$ still gives $s_{\rm conf}/s_Q\to N_c=3$ asymptotically, though the low-density enhancement at $n_B\sim 2\text{--}7\,n_0$ is driven predominantly by $1/Z_T(n_B)$.

#### Theorem 2 (Finite-$T$ Non-Analyticity and $Z_T$ Self-Regularization at $w=0$)
For unregularized `2604.00247` ($w=0$) near $n_{\rm sat}(T)^+$, $\Delta_{\rm bu}(k_{\rm bu}) = A k_{\rm bu}^2 + O(k_{\rm bu}^3)$ with $A=(f_{\rm iso}N_c^3 f_{\rm FD}(0)-1)/(2 N_c^2\Lambda^2)>0$, while expanding $g_{\rm all}(\hat T, n_B)-1 = B_n\delta n_B - C_T\delta\hat T$ with $B_n=(\partial g_{\rm all}/\partial n_B)_{\hat T}>0$ and $C_T=-(\partial g_{\rm all}/\partial\hat T)_{n_B}>0$ (since $n_{\rm sat}(T)$ increases with $T$, `2409.12088` Eq. (13), with $C_T\propto T$ at low $T$). Because the implicit Jacobian terms scale as $(\partial X/\partial k_{\rm bu})(\partial k_{\rm bu}/\partial\hat T)\propto k_{\rm bu}^2\cdot k_{\rm bu}^{-1}=O(k_{\rm bu})$, $T = \hat T(1 - \gamma_0(T) k_{\rm bu} + O(k_{\rm bu}^2))$ for every $T>0$, where $\gamma_0(T)>0$ reduces at low $T$ to the Theorem 1 value $\gamma_0 = \frac{e^{-q_{\rm sh}/\Lambda}}{k_{\rm sh}}(E_{\rm sh}-M_N)\frac{E_{\rm sh}}{k_{\rm sh}}(\frac{1}{k_{\rm sh}}+\frac{1}{N_c\Lambda})>0$; fixing physical $T$ enforces $\delta\hat T = +\gamma_0 T k_{\rm bu} + O(k_{\rm bu}^2)$. Substituting into $A k_{\rm bu}^2 = B_n\delta n_B - C_T\delta\hat T$ yields
$$A k_{\rm bu}^2 + (C_T\gamma_0 T)k_{\rm bu} = B_n\delta n_B \implies k_{\rm bu}(\delta n_B, T) = \frac{-C_T\gamma_0 T + \sqrt{(C_T\gamma_0 T)^2 + 4 A B_n\delta n_B}}{2 A}, \qquad \delta n_{\rm cross}(T) \equiv \frac{(C_T\gamma_0 T)^2}{4 A B_n}\propto T^4.$$
Two consequences follow immediately:
1. For $\delta n_B \gg \delta n_{\rm cross}(T)$, $k_{\rm bu}\propto \delta n_B^{1/2}$ and $\partial(s/T)/\partial n_B \propto \delta n_B^{-1/2}$; for $0<\delta n_B \ll \delta n_{\rm cross}(T)$, $k_{\rm bu}\simeq \frac{B_n}{C_T\gamma_0 T}\delta n_B$ produces a finite jump discontinuity in $\partial(s/T)/\partial n_B$ scaling as $T^{-2}$.
2. Differentiating $A k_{\rm bu}^2 = g_{\rm all}(\hat T, n_B)-1$ with respect to $\hat T$ at fixed $n_B$ gives $\left(\frac{\partial T}{\partial\hat T}\right)_{n_B} = 1 - \gamma_0\hat T\left(\frac{\partial k_{\rm bu}}{\partial\hat T}\right)_{n_B} = 1 + \frac{\gamma_0\hat T C_T}{2 A k_{\rm bu}} \to +\infty$, forcing
   $$c_V(T,n_B) = T\frac{(\partial s/\partial\hat T)_{n_B}}{(\partial T/\partial\hat T)_{n_B}} = \frac{c_V(T,n_{\rm sat}^-)}{1 + \frac{\gamma_0 T C_T}{2 A k_{\rm bu}}} \xrightarrow{n_B\to n_{\rm sat}(T)^+} 0^+$$
   identically for every $T>0$. When $w>0$ ($\nu=1$ Yukawa or $\nu=2$ Gaussian), $\alpha_\nu(k_{\rm bu})\Delta_{\rm bu} = O(w\,k_{\rm bu})$ becomes linear in $k_{\rm bu}$, keeping $(\partial k_{\rm bu}/\partial\hat T)_{n_B}$ finite and restoring $c_V(T,n_{\rm sat}^+)>0$.

### 2. Finite-$T$ Relativistic QQMC Cross-Check (`2512.04505`, `2603.19839`, `2611.40584`)

To test robustness against nuclear interactions and wave-function shape, we extend the relativistic QQMC model (`2512.04505`, `2603.19839`) to $T>0$ with its published parameters ($m=300\,\mathrm{MeV}$, $M_N=939\,\mathrm{MeV}$, $m_\sigma=550\,\mathrm{MeV}$, $m_\omega=783\,\mathrm{MeV}$, $m_\rho=770\,\mathrm{MeV}$; $r_p\in\{0.6,0.7,0.8\}\,\mathrm{fm}$; $(g_\sigma, g_\omega, g_\rho, g_2)$ from Tables 1–3; $\nu=2$ regulator $\alpha_2(k_b)=1+(w/k_b)^2$ with $w\in\{0.2,0.3,0.4\}\,\mathrm{GeV}$ from `2611.40584`). At fixed $(n_B,\hat T)$, we simultaneously solve the self-consistent scalar-field gap equation $(m_\sigma^2 + g_2\bar\sigma)\bar\sigma = g_\sigma G_\sigma(\bar\sigma)\rho_s$, baryon density $n_B$, and Gaussian quark-saturation condition $f_{\rm iso}\int_0^\infty dk\,\phi_{\rm Gauss}(k; a^*, \lambda^*) f_B(k) = 1$ using the in-medium swollen nucleon mass $M_N^*(\bar\sigma)$ and size $a^*(\bar\sigma)$, and invert $T = (\partial\varepsilon/\partial\hat T)_{n_B}/(\partial s/\partial\hat T)_{n_B}$. Because QMC couples $\omega$ and $\rho$ directly to quarks ($g_\omega^q = g_\omega/3$), carrying the identical quark-level vector energy density $\varepsilon_{\rm vec} = \frac{1}{2}(g_\omega/m_\omega)^2 n_B^2 + \frac{1}{2}(g_\rho/m_\rho)^2 (n_n-n_p)^2$ into the deconfined quark phase introduces zero new parameters, leaves $s_Q, c_{V,Q}, \kappa_Q$ invariant, and maintains thermodynamic stability ($c_{s,T}^2 > 0$) across the hard crossover.

### 3. Hard-Deconfinement Interpolation and Microscopic Transport Anchors

We couple the confined (soft-deconfined) Helmholtz free energy $f_{\rm conf}(T,n_B)$ to two-flavor deconfined quark matter $f_Q(T,n_B)$ ($m_q=5\,\mathrm{MeV}$ baseline; constituent $m_q=M_N/3=313\,\mathrm{MeV}$ control) via a smooth crossover weight $w_H(T,n_B)\in[0,1]$:
$$f(T,n_B) = [1 - w_H(T,n_B)] f_{\rm conf}(T,n_B) + w_H(T,n_B) f_Q(T,n_B),$$
$$s(T,n_B) = -\left(\frac{\partial f}{\partial T}\right)_{n_B} = (1-w_H)s_{\rm conf} + w_H s_Q - \left(\frac{\partial w_H}{\partial T}\right)_{n_B}(f_Q - f_{\rm conf}),$$
with the vacuum bag shift $B$ fixed uniquely by $f_Q(T,n_{\rm mid}) = f_{\rm conf}(T,n_{\rm mid})$ at the hard-deconfinement midpoint $w_H=1/2$, preserving thermodynamic consistency ($\mu_B = (\partial f/\partial n_B)_T$, $P = n_B\mu_B - f$, $c_{s,T}^2 = \frac{n_B}{\mu_B}(\partial\mu_B/\partial n_B)_T$). Two published hard-deconfinement mechanisms are tested:
- **H1 (Geometric hard-core overlap, `2008.08436`):** $w_H^{\rm core}(n_B) = \frac{1}{2}\big[1 + \tanh((p_{\rm core} - p_{\rm mid})/\Delta p)\big]$ with $p_{\rm core} = n_B\frac{4}{3}\pi r_{\rm hard}^3$, $p_{\rm low}=0.34$ (3D site percolation), $p_{\rm high}=0.74$ (hcp/fcc close packing), $p_{\rm mid}=0.54$ ($n_{\rm mid}=6.45\,n_0$ for $r_{\rm hard}=0.50\,\mathrm{fm}$), and natural half-width $\Delta p = \frac{1}{2}(p_{\rm high}-p_{\rm low}) = 0.20$ (so $w_H=0.119$ at $p_{\rm low}$ and $0.881$ at $p_{\rm high}$; $\Delta p=0.24$ where required for $c_{s,T}^2<1$ at $w\ge 0.25\,\mathrm{GeV}$ or $m_q=313\,\mathrm{MeV}$).
- **H2 (Quark Debye screening, `2409.12088` Sec. IV, Eqs. (22)–(23)):** $w_H^{\rm Debye}(T,\mu_q) = \frac{1}{2}\big[1+\tanh((x_D-1)/\delta_D)\big]$ with $x_D = \sqrt{(T/T_c)^2 + \frac{3N_f}{\pi^2(2N_c+N_f)}(\mu_q/T_c)^2}$ (inserting the 1-loop HTL perturbative ratio $c_\mu/(c_T N_c) = \frac{3N_f}{\pi^2(2N_c+N_f)}$ into Eqs. (22)–(23)), $T_c=158\,\mathrm{MeV}$, $\delta_D=0.15$, and analytical $\partial w_H/\partial T$ retained in $s(T,n_B)$.

Microscopic transport relaxation rates are anchored directly to published calculations:
- **Confined baryonic excitations (`2004.14909`, Shternin & Baldo Eqs. (1), (11), (15), (30)–(31), and Appendix A Table II Av18+UIX fit):**
  $$\kappa_{\rm conf} = \frac{1}{3}c_{V,\rm conf}\langle v^2\rangle_{\rm th}\tau_{\kappa,\rm conf}, \qquad \tau_{\kappa,\rm conf}^{-1} = \frac{8}{15}\langle E\rangle_{\rm th} T^2\sigma_{\rm eff}, \qquad \tau_{D,\rm conf}^{-1} = \frac{2}{9}\langle E\rangle_{\rm th} T^2\sigma_{\rm eff},$$
  with $\sigma_{\rm eff}=874.91\,\mathrm{GeV}^{-2}$ ($340.7\,\mathrm{mb}$, SNM) and $544.11\,\mathrm{GeV}^{-2}$ ($211.9\,\mathrm{mb}$, near-PNM, $x_p=0.05$) reproducing the variational-level Eq. (1) Av18+UIX conductivity $\kappa_N(n_0,10\,\mathrm{MeV}) = 9.10\times 10^{-4}\,\mathrm{GeV}^2 = 9.67\times 10^{18}\,\mathrm{erg\,s^{-1}\,cm^{-1}\,K^{-1}}$ (without the optional $C_\kappa=1.2$ full-collision-operator rescaling of Eq. (32)), and using Fermi-surface thermal averages $\langle v^2\rangle_{\rm th},\langle E\rangle_{\rm th},\langle k v\rangle_{\rm th}$ weighted by $k^2 f_{\rm FD}(1-f_{\rm FD})$ over $k\ge k_{\rm bu}$.
- **Deconfined degenerate quarks (`hep-ph/9401300`, Heiselberg & Pethick PRD 48, 2916 (1993)):** With $q_D^2 = (2N_f\alpha_s/\pi)\mu_q^2$ and $\alpha_s=0.45$ (varied over $[0.30,0.60]$), transverse-gluon Landau damping yields
  $$\tau_{\kappa,Q}^{-1} = \frac{4\zeta(3)}{\pi^2}\alpha_s T \implies \kappa_Q = \frac{1}{3}c_{V,Q}v_q^2\tau_{\kappa,Q} \propto T^0 \quad (\kappa_Q(5\,n_0)=0.6152\,\mathrm{GeV}^2),$$
  $$\tau_{D,Q}^{-1} = \frac{8 N_f}{3\pi}\alpha_s^2 T\left[1.81\left(\frac{T}{q_D}\right)^{2/3} + \frac{\pi^3}{12}\frac{T}{q_D}\right], \qquad D_{B,Q}^{\rm kin} = \frac{1}{3}v_q^2\tau_{D,Q}.$$
- **Kinetic mixing rules & baryon diffusion definitions:** Our baseline combines $\kappa_{\rm conf}$ and $\kappa_Q$ (and $D_{B,\rm conf}^{\rm kin}, D_{B,Q}^{\rm kin}$) via 3D symmetric Bruggeman/Landauer Effective Medium Theory ($\kappa_{\rm EMT} = \frac{1}{4}[b+\sqrt{b^2+8\kappa_{\rm conf}\kappa_Q}]$, $b=(2-3w_H)\kappa_{\rm conf}+(3w_H-1)\kappa_Q$, percolation threshold $w_H=1/3$), bracketed by parallel mixing $\kappa_{\rm par}=(1-w_H)\kappa_{\rm conf}+w_H\kappa_Q$ and Matthiessen rate-averaging $\kappa_{\rm Mat}$. Baryon-number diffusion is evaluated in three standard forms: relativistic hydrodynamic $D_B^{\rm hydro} = \frac{c_{s,T}^2}{\varepsilon+P}T\kappa_{\rm EMT}$, Einstein/Fermi-liquid $D_B^{\rm Ein} = \frac{3\mu_B c_{s,T}^2}{(1-w_H)\langle kv\rangle_{\rm th}+w_H q_F v_q} D_B^{\rm kin}$, and bare kinematic $D_B^{\rm kin}$. The temperature exponent $\alpha_\kappa = -(\partial\ln\kappa_{\rm EMT}/\partial\ln T)_{n_B}$ is computed via a second-order central stencil including the full $(\partial c_V/\partial T)_{n_B}$ derivative.

### 4. Reproducible Crossover-Assignment Criteria

For a fixed temperature $T$, composition, and parameter set, we assign effective pseudo-critical densities $(n_{\rm pc}^{\rm soft}, n_{\rm pc}^{\rm hard})$ on $u=n_B/n_0 > 1.05$ by the following reproducible local-extremum rules:
- **$s(T,n_B)/T$ (and $c_V/T$):** $n_{\rm pc}^{\rm soft}$ = lowest local maximum of $\partial(s/T)/\partial u$; $n_{\rm pc}^{\rm hard}$ = high-density local minimum of $\partial(s/T)/\partial u$ (separately identified cleanly when negative, i.e., $s/T$ non-monotonic, and still detectable as a positive dip up to $w_{\rm crit}^{\rm hard}$).
- **$\kappa(T,n_B)$:** For $T > T_{\rm cross}^{(\kappa)}$, $(n_{\rm pc}^{\rm soft}, n_{\rm pc}^{\rm hard})$ = two positive local maxima of $\partial\ln\kappa/\partial u$ separated by an interior minimum; for $T < T_{\rm cross}^{(\kappa)}$, $n_{\rm pc}^{\rm soft}$ = positive local maximum and $n_{\rm pc}^{\rm hard}$ = negative local minimum.
- **$\alpha_\kappa(T,n_B)$:** $n_{\rm pc}^{\rm hard}$ = global maximum of $-\partial\alpha_\kappa/\partial u$ (dropping from confined $\ge 1$ to Landau-damped $\to 0$); at $T\sim 10\text{--}30\,\mathrm{MeV}$, $n_{\rm pc}^{\rm soft}$ also appears as the negative minimum of $-\partial\alpha_\kappa/\partial u$ (rise of $\alpha_\kappa$ from sublinear $c_V$).
- **$D_B^{\rm hydro}$ and $D_B^{\rm Ein}$:** $(n_{\rm pc}^{\rm soft}, n_{\rm pc}^{\rm hard})$ = two positive local maxima of $\partial\ln D_B/\partial u$ separated by an interior minimum.

### 5. Quantitative Benchmark and Sensitivity Tables

#### Table 1: Benchmark Two-Stage Density Profile (IdylliQ $\Lambda=0.30\,\mathrm{GeV}, w=0.05\,\mathrm{GeV}$ + Core H1 $r_{\rm hard}=0.50\,\mathrm{fm}$, $T=10\,\mathrm{MeV}$, SNM)

| $u=n_B/n_0$ | $T/\hat T$ | $s/T$ ($\mathrm{fm}^{-2}$) | $c_V/T$ ($\mathrm{fm}^{-2}$) | $\alpha_s$ | $\kappa_{\rm EMT}$ ($\mathrm{GeV}^2$) | $\kappa_{\rm par}$ ($\mathrm{GeV}^2$) | $\kappa_{\rm Mat}$ ($\mathrm{GeV}^2$) | $\alpha_\kappa$ | $D_B^{\rm hydro}$ ($\mathrm{fm}$) | $D_B^{\rm Ein}$ ($\mathrm{fm}$) | $D_B^{\rm kin}$ ($\mathrm{fm}$) | $c_{s,T}^2$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.8 | 1.000 | 3.59 | 2.83 | 0.787 | 0.00058 | 0.00213 | 0.00063 | 1.357 | 0.00003 | 0.2163 | 0.2486 | 0.021 |
| 1.0 | 1.000 | 4.00 | 3.30 | 0.825 | 0.00075 | 0.00288 | 0.00083 | 1.334 | 0.00003 | 0.2328 | 0.2779 | 0.023 |
| 1.2 | 1.000 | 4.36 | 3.73 | 0.855 | 0.00094 | 0.00377 | 0.00103 | 1.306 | 0.00005 | 0.4124 | 0.3059 | 0.040 |
| 1.4 | 0.912 | 5.07 | 3.79 | 0.748 | 0.00105 | 0.00475 | 0.00116 | 1.570 | 0.00009 | 0.7218 | 0.3376 | 0.070 |
| 2.0 | 0.748 | 7.26 | 5.13 | 0.706 | 0.00186 | 0.00951 | 0.00207 | 1.596 | 0.00014 | 1.0071 | 0.4410 | 0.096 |
| 3.0 | 0.620 | 10.76 | 6.90 | 0.641 | 0.00368 | 0.02596 | 0.00415 | 1.657 | 0.00025 | 1.5214 | 0.6500 | 0.136 |
| 4.0 | 0.551 | 13.97 | 8.51 | 0.610 | 0.00700 | 0.06447 | 0.00755 | 1.699 | 0.00052 | 2.7932 | 1.0060 | 0.206 |
| 5.0 | 0.505 | 16.48 | 10.09 | 0.612 | 0.01803 | 0.14572 | 0.01399 | 1.583 | 0.00187 | 9.5249 | 2.1984 | 0.385 |
| 5.8 | 0.478 | 17.65 | 11.32 | 0.641 | 0.07464 | 0.25425 | 0.02389 | 0.646 | 0.00962 | 52.1946 | 8.5425 | 0.596 |
| 6.4 | 0.461 | 17.97 | 12.20 | 0.679 | 0.19012 | 0.35942 | 0.03661 | 0.176 | 0.02468 | 148.0084 | 21.3089 | 0.706 |
| 7.2 | 0.441 | 17.83 | 13.29 | 0.746 | 0.38621 | 0.51473 | 0.06604 | 0.055 | 0.04011 | 274.1828 | 41.5259 | 0.690 |
| 8.0 | 0.425 | 17.46 | 14.29 | 0.818 | 0.57717 | 0.66285 | 0.11931 | 0.025 | 0.03987 | 305.2702 | 59.5512 | 0.544 |
| 10.0 | 0.394 | 17.48 | 16.53 | 0.946 | 0.90575 | 0.92835 | 0.43005 | 0.007 | 0.02534 | 235.1746 | 85.3799 | 0.301 |

#### Table 2: Inferred Pseudo-Critical Densities $(n_{\rm pc}^{\rm soft}, n_{\rm pc}^{\rm hard})$ in units of $n_0 = 0.16\,\mathrm{fm}^{-3}$ across Temperature, Mechanism, Physical Inputs, Controls, and QQMC

| Case (SNM unless noted) | $c_{s,T}^2$ range | $\partial(s/T)/\partial u$ (max / min) | $\partial\ln\kappa_{\rm EMT}/\partial u$ (soft / hard) | $-\partial\alpha_\kappa/\partial u$ (hard) | $\partial\ln D_B^{\rm hydro}/\partial u$ (soft / hard) | $\partial\ln D_B^{\rm Ein}/\partial u$ (soft / hard) |
|---|---|---:|---:|---:|---:|---:|
| **IdylliQ Benchmark** ($T=10\,\mathrm{MeV}, \Lambda=0.30, w=0.05, r_H=0.50$) | $[0.022,0.722]$ | **1.4** ($+3.71$) / **7.6** ($-0.47$) | **1.4** ($+1.16$) / **5.6** ($+1.97$) | **5.6** ($+1.55$) | **1.2** ($+3.64$) / **5.6** ($+2.18$) | **1.2** ($+4.02$) / **5.6** ($+2.31$) |
| Core H1 $T=0.05\,\mathrm{MeV}$ ($<T_{\rm cross}^{(\kappa)}$) | $[0.020,0.709]$ | 2.8 ($+4.94$) / 7.6 ($-1.99$) | 1.2 ($+1.35$) / **7.4** ($-0.33$, min!) | 7.2 ($+0.31$) | 1.1 ($+4.35$) / 4.4 ($+0.61$) | 1.1 ($+4.14$) / 5.4 ($+1.33$) |
| Core H1 $T=0.2\,\mathrm{MeV}$ ($\lesssim T_{\rm cross}^{(\kappa)}$) | $[0.020,0.709]$ | 2.8 ($+4.94$) / 7.6 ($-1.99$) | 1.2 ($+1.36$) / 8.0 ($-0.007$) | 6.8 ($+0.21$) | 1.1 ($+4.36$) / 4.4 ($+0.70$) | 1.1 ($+4.14$) / 5.6 ($+1.54$) |
| Core H1 $T=0.5\,\mathrm{MeV}$ ($\approx T_{\rm cross}^{(\kappa)}$ blind spot) | $[0.020,0.709]$ | 2.8 ($+4.94$) / 7.6 ($-1.99$) | 1.2 ($+1.38$) / **none** (blind!) | **6.2** ($+0.20$) | 1.1 ($+4.37$) / 4.6 ($+0.81$) | 1.1 ($+4.14$) / 5.6 ($+1.70$) |
| Core H1 $T=2.0\,\mathrm{MeV}$ | $[0.020,0.710]$ | 2.8 ($+4.98$) / 7.6 ($-2.03$) | 1.2 ($+1.39$) / 5.0 ($+0.67$) | 5.8 ($+0.28$) | 1.1 ($+4.38$) / 4.8 ($+1.04$) | 1.1 ($+4.17$) / 5.6 ($+1.97$) |
| Core H1 $T=5.0\,\mathrm{MeV}$ | $[0.020,0.714]$ | 2.5 ($+4.67$) / 7.6 ($-1.59$) | 1.3 ($+1.36$) / 5.6 ($+1.13$) | 5.6 ($+0.89$) | 1.1 ($+4.24$) / 5.4 ($+1.38$) | 1.1 ($+4.21$) / 5.6 ($+2.16$) |
| Core H1 $T=20.0\,\mathrm{MeV}$ | $[0.029,0.742]$ | 1.6 ($+2.80$) / 8.0 ($+0.60$) | 1.6 ($+1.04$) / 5.6 ($+3.25$) | 5.6 ($+2.09$) | 1.4 ($+2.53$) / 5.6 ($+3.46$) | 1.4 ($+3.60$) / 5.6 ($+2.45$) |
| Debye H2 $T=5\,\mathrm{MeV}$ ($T_c=158$) | $[0.020,0.726]$ | 4.0 ($+5.37$) / 11.4 ($-2.11$) | **1.3** ($+1.33$) / 8.6 ($+0.56$) | 8.8 ($+0.46$) | 1.1 ($+4.20$) / 7.4 ($+0.67$) | 1.1 ($+4.18$) / 8.6 ($+1.14$) |
| Debye H2 $T=10\,\mathrm{MeV}$ | $[0.022,0.728]$ | 1.4 ($+3.84$) / 11.2 ($-1.27$) | **1.4** ($+1.13$) / 8.8 ($+1.00$) | 8.8 ($+0.83$) | 1.2 ($+3.59$) / 8.6 ($+1.02$) | 1.2 ($+3.99$) / 8.6 ($+1.22$) |
| Debye H2 $T=20\,\mathrm{MeV}$ | $[0.029,0.738]$ | 1.6 ($+2.95$) / 10.8 ($-0.51$) | **1.6** ($+1.01$) / 8.6 ($+1.74$) | 8.6 ($+1.39$) | 1.4 ($+2.49$) / 8.6 ($+1.74$) | 1.4 ($+3.58$) / 8.6 ($+1.31$) |
| Debye H2 $T=30\,\mathrm{MeV}$ | $[0.037,0.748]$ | 1.9 ($+2.46$) / **10.4** ($-0.19$) | **1.9** ($+0.94$) / 8.6 ($+2.34$) | **8.4** ($+2.10$) | 1.6 ($+2.40$) / 8.6 ($+2.33$) | 1.7 ($+3.72$) / 8.4 ($+1.35$) |
| $\Lambda=0.35\,\mathrm{GeV}$ (SNM) | $[0.021,0.812]$ | 2.0 ($+3.22$) / 7.8 ($-0.05$) | 2.0 ($+0.90$) / 5.6 ($+2.00$) | 5.6 ($+1.55$) | 1.8 ($+4.36$) / 5.6 ($+2.23$) | 1.8 ($+4.68$) / 5.6 ($+2.41$) |
| $\Lambda=0.35\,\mathrm{GeV}$ (**PNM**) | $[0.033,0.632]$ | 1.9 ($+2.42$) / 8.2 ($+0.53$) | 1.9 ($+1.01$) / 5.6 ($+1.48$) | 5.6 ($+1.12$) | 1.7 ($+3.97$) / 5.6 ($+1.59$) | 1.7 ($+4.16$) / 5.6 ($+1.73$) |
| $\Lambda=0.40\,\mathrm{GeV}$ (SNM) | $[0.020,0.903]$ | 3.0 ($+2.76$) / 8.2 ($+0.44$) | 3.0 ($+0.74$) / 5.6 ($+2.07$) | 5.6 ($+1.46$) | 2.6 ($+4.59$) / 5.6 ($+2.32$) | 2.6 ($+4.60$) / 5.6 ($+2.51$) |
| $w=0.10\,\mathrm{GeV}$ | $[0.021,0.835]$ | 1.6 ($+2.78$) / 7.8 ($+0.24$) | 1.4 ($+0.97$) / 5.6 ($+2.05$) | 5.6 ($+1.59$) | 1.2 ($+2.66$) / 5.6 ($+2.33$) | 1.2 ($+2.77$) / 5.6 ($+2.46$) |
| $w=0.15\,\mathrm{GeV}$ | $[0.020,0.905]$ | 1.7 ($+2.27$) / 7.8 ($+0.65$) | 1.4 ($+0.88$) / 5.6 ($+2.10$) | 5.6 ($+1.56$) | 1.3 ($+2.00$) / 5.6 ($+2.42$) | 1.3 ($+2.00$) / 5.6 ($+2.55$) |
| $w=0.25\,\mathrm{GeV}$ ($\Delta p=0.24$) | $[0.018,0.878]$ | 1.5 ($+1.77$) / **none** | **none** / 5.4 ($+1.89$) | 5.4 ($+1.20$) | 1.3 ($+1.19$) / 5.4 ($+2.19$) | 1.3 ($+1.10$) / 5.4 ($+2.26$) |
| $w=0.30\,\mathrm{GeV}$ ($\Delta p=0.24$) | $[0.018,0.899]$ | **none** / **none** | **none** / 5.4 ($+1.92$) | 5.4 ($+1.14$) | **1.4** ($+0.90$) / **5.4** ($+2.24$) | **1.4** ($+0.77$) / **5.4** ($+2.29$) |
| $r_{\rm hard}=0.45\,\mathrm{fm}$ | $[0.023,0.797]$ | 1.4 ($+3.72$) / 10.4 ($-0.81$) | 1.4 ($+1.14$) / 7.8 ($+1.31$) | 7.8 ($+1.07$) | 1.2 ($+3.56$) / 7.6 ($+1.43$) | 1.2 ($+3.96$) / 7.8 ($+1.63$) |
| $r_{\rm hard}=0.55\,\mathrm{fm}$ | $[0.021,0.632]$ | 1.4 ($+3.69$) / 5.8 ($-0.14$) | 1.4 ($+1.20$) / 4.2 ($+2.83$) | 4.2 ($+2.06$) | 1.2 ($+3.71$) / 4.2 ($+3.19$) | 1.2 ($+4.08$) / 4.2 ($+3.16$) |
| $\alpha_s=0.30$ / $0.60$ | $[0.022,0.722]$ | 1.4 / 7.6 (invariant) | 1.4 / 5.6 ($+2.35$ / $+1.73$) | 5.6 ($+1.84$/$+1.36$) | 1.2 / 5.6 ($+2.57$ / $+1.95$) | 1.2 / 5.6 ($+2.99$ / $+1.93$) |
| Control A: No-$Z_T$ ($\hat T=T$) | $[0.022,0.715]$ | **flat** / **none** | **none** / 5.6 ($+2.01$) | 5.6 ($+1.08$) | **1.2** ($+4.33$) / **5.6** ($+2.22$) | **1.2** ($+4.23$) / **5.6** ($+2.30$) |
| Control B: $m_q=313\,\mathrm{MeV}$ ($\Delta p=0.24$) | $[0.015,0.965]$ | 1.4 ($+3.72$) / 8.2 ($+0.13$) | 1.4 ($+1.19$) / 5.4 ($+1.57$) | 5.4 ($+1.20$) | 1.2 ($+4.68$) / 5.4 ($+1.67$) | 1.2 ($+5.05$) / 5.4 ($+1.86$) |
| Control C: $\tau_{\rm conf}(\hat T)$ variant | $[0.022,0.722]$ | 1.4 ($+3.71$) / 7.6 ($-0.47$) | **dip 1.3** ($-0.35$) / 5.6 ($+3.61$) | 5.6 ($+1.72$) | 1.2 ($+3.19$) / 5.6 ($+3.83$) | 1.2 ($+3.58$) / 5.6 ($+4.00$) |
| **QQMC** ($r_p=0.8\,\mathrm{fm}, w=0.2$, SNM) | $[0.150,0.753]$ | 2.79 ($+4.88$) / 7.76 ($-1.37$) | 2.29 ($+0.85$) / 5.77 ($+1.43$) | 5.52 ($+1.07$) | none / 5.77 ($+1.35$) | 1.30 ($+4.83$) / 5.77 ($+1.44$) |
| **QQMC** ($r_p=0.7\,\mathrm{fm}, w=0.2$, SNM) | $[0.069,0.952]$ | **2.79** ($+5.41$) / **7.76** ($-0.99$) | **2.29** ($+0.93$) / **5.77** ($+1.41$) | **5.52** ($+1.06$) | **2.04** ($+3.28$) / **5.77** ($+1.25$) | **2.04** ($+3.48$) / **5.77** ($+1.32$) |
| **QQMC** ($r_p=0.7\,\mathrm{fm}, w=0.3$, SNM) | $[0.058,0.970]$ | 4.28 ($+3.47$) / 8.51 ($+0.25$) | 3.04 ($+0.77$) / 5.77 ($+1.45$) | 5.52 ($+1.17$) | 2.29 ($+1.89$) / 5.52 ($+1.23$) | 2.29 ($+2.02$) / 5.77 ($+1.32$) |
| **QQMC** ($r_p=0.7\,\mathrm{fm}, w=0.4$, SNM) | $[0.051,1.316]$ | **5.77 merged** / none | **5.52 merged** | 5.77 ($+0.83$) | **5.52 merged** | 2.29 ($+1.33$) / 5.52 ($+1.48$) |
| **QQMC** ($r_p=0.6\,\mathrm{fm}, w=0.2$, SNM) | $[0.063,1.623]$ | 4.03 ($+6.79$) / 8.01 ($-0.43$) | 3.78 ($+1.19$) / 5.77 ($+1.42$) | 5.52 ($+1.07$) | 3.29 ($+2.71$) / 5.77 ($+1.03$) | 3.29 ($+3.01$) / 5.77 ($+1.04$) |
| **QQMC** ($r_p=0.7\,\mathrm{fm}, w=0.2$, **PNM**) | $[0.172,0.931]$ | **2.04** ($+7.00$) / **7.51** ($-1.36$) | **1.79** ($+1.34$) / **5.77** ($+1.17$) | **5.77** ($+0.88$) | **1.30** ($+3.50$) / **5.77** ($+0.97$) | **1.30** ($+3.71$) / **6.02** ($+1.11$) |

*(Note on QQMC $c_{s,T}^2$: $r_p=0.7\text{--}0.8\,\mathrm{fm}, w=0.2\text{--}0.3\,\mathrm{GeV}$ in both SNM and PNM are strictly causal throughout. Pure confined QQMC at $r_p=0.7\,\mathrm{fm}, w=0.4\,\mathrm{GeV}$ also stays strictly causal ($\max c_{s,T}^2=0.707$ at $6.52\,n_0$, consistent with `2611.40584`), with $c_{s,T}^2=1.316$ at $6.27\,n_0$ arising only from the fixed-width $\Delta p=0.20$ hard-deconfinement crossover ($B=-295.5\,\mathrm{MeV/fm}^3$); by contrast, pure confined QQMC at $r_p=0.6\,\mathrm{fm}, w=0.2\,\mathrm{GeV}$ itself exceeds $c_{s,T}^2=1$ ($1.638$ at $3.78\,n_0$) because $w=0.2\,\mathrm{GeV}$ is too narrow for the compressed $r_p=0.6\,\mathrm{fm}$ nucleon.)*

## Verification

All analytical identities, published literature reproductions, thermodynamic consistency checks, two-stage sweeps, controls, and QQMC cross-checks are reproduced by the standalone script `verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network calls or external data paths). Executed cleanly from `/tmp` with warnings elevated to errors (`python3 -W error verify.py`), it passed every assertion with zero warnings and exited with code `0` in `49.88 s`. Concise verbatim excerpt of stdout:

```text
SECTION 1: PUBLISHED LITERATURE BENCHMARKS & MICROSCOPIC TRANSPORT ANCHORS
[2008.08436] r_soft=0.70 fm: rho_soft^cl=0.237 fm^-3 (1.39 rho0), quantum(1.3x)=0.308 fm^-3 (1.81 rho0)
[2008.08436] r_hard=0.50 fm: p=0.34 -> 0.649 fm^-3 (4.06 n0), p=0.54 -> 1.031 fm^-3 (6.45 n0), p=0.74 -> 1.413 fm^-3 (8.31 rho0 / 8.83 n0)
[2604.00247] Fig.1: mu_sat(That=10 MeV)=0.978393 GeV (paper: 0.9784), T_sat(muhat=MN)=0.062127 GeV (paper: 0.0621)
[2604.00247] Analytical Jacobian err: |dT|=3.33e-11, |dmuB|=1.46e-11; Maxwell rel err at (10 MeV, 3 n0)=6.78e-06
[2512.04505/2603.19839] QQMC/GQ Tables 1-3 reproduction (rho0=0.15 fm^-3):
  rp=0.6 fm: MN*(rho0)=776.6 MeV (paper:776.5), GQ rho_sat/rho0=4.175(SNM)/3.219(PNM), QQMC rho_sat*/rho0=3.595(SNM; paper:3.594)/2.826(PNM)
  rp=0.7 fm: MN*(rho0)=773.7 MeV (paper:773.8), GQ rho_sat/rho0=2.526(SNM)/1.947(PNM), QQMC rho_sat*/rho0=2.212(SNM; paper:2.212)/1.740(PNM)
  rp=0.8 fm: MN*(rho0)=771.1 MeV (paper:771.1), GQ rho_sat/rho0=1.634(SNM)/1.260(PNM), QQMC rho_sat*/rho0=1.459(SNM; paper:1.459)/1.146(PNM)
[2004.14909] SNM kappa_N(n0, 10 MeV)=0.000910 GeV^2 = 9.67e+18 erg/(s cm K) (sigma_eff=874.91 GeV^-2 = 340.7 mb)
[hep-ph/9401300] Massless 2-flavor quark kappa_Q(5 n0, alpha_s=0.45)=0.6152 GeV^2 = 6.54e+21 erg/(s cm K) (T-independent for T << q_D)

SECTION 2: ANALYTICAL FINITE-T IDYLLIQ THEOREMS (Z_T RENORMALIZATION, Nc SCALING, NON-ANALYTICITY)
Theorem 1: Generalized Sommerfeld temperature renormalization Z_T(n_B; w, nu=1) at T=0.05 MeV:
  w=0.00 GeV: u=1.5: num=0.677738 vs thm=0.677739 (rel=1.3e-06), u=3.0: num=0.336908 vs thm=0.336917 (rel=2.4e-05), u=6.0: num=0.171938 vs thm=0.171956 (rel=1.0e-04)
  w=0.05 GeV: u=1.5: num=0.825456 vs thm=0.825456 (rel=1.5e-07), u=3.0: num=0.542620 vs thm=0.542622 (rel=3.6e-06), u=6.0: num=0.364765 vs thm=0.364768 (rel=7.2e-06)
  w=0.15 GeV: u=1.5: num=0.942822 vs thm=0.942822 (rel=2.3e-07), u=3.0: num=0.763569 vs thm=0.763569 (rel=5.1e-07), u=6.0: num=0.602459 vs thm=0.602460 (rel=8.8e-07)
Theorem 1 (Asymptotic limit & Large-Nc separation scaling, Lam=0.30 GeV, Tc=158 MeV):
  Nc=3: ZT(inf)=0.01875147 (num@kF=1000:0.01876266), s_Id/s_Q(inf)= 159.99 (~2Nc^4=162), n_sat=1.0864 n0, n_deb=10.35 n0, ratio=  9.5 (ratio/Nc^3=0.353)
  Nc=5: ZT(inf)=0.00401071 (num@kF=1000:0.00401311), s_Id/s_Q(inf)=1246.66 (~2Nc^4=1250), n_sat=0.4280 n0, n_deb=19.01 n0, ratio= 44.4 (ratio/Nc^3=0.355)
  Nc=7: ZT(inf)=0.00145914 (num@kF=1000:0.00146002), s_Id/s_Q(inf)=4797.33 (~2Nc^4=4802), n_sat=0.2450 n0, n_deb=29.26 n0, ratio=119.4 (ratio/Nc^3=0.348)
Theorem 2 (Finite-T non-analyticity & Z_T self-regularization of unregularized 2604.00247):
  T=10 MeV (n_sat=1.20692 n0, dn << dn_cross ~ T^4): d(s/T)/du jumps 1.658 -> 18.85 fm^-2;
    k_bu ~ dn^+0.990 (theory +1), c_V/T drops 3.593 -> 0.0110 (at 1e-5 n0) ~ dn^+0.987 -> 0+ (theory +1)
  T=1 MeV  (n_sat=1.08764 n0, dn=1e-4..1e-2 >> dn_cross): k_bu ~ dn^+0.513 (theory +0.5), d(s/T)/du ~ dn^-0.421 (theory -0.5)
  IR regulator w=0.05 GeV restores strictly positive c_V/T=3.682 fm^-2 at n_sat+1e-3 n0 (no c_V -> 0 collapse)

SECTION 3: BENCHMARK TWO-STAGE PROFILES (IDYLLIQ + CORE PERCOLATION, T=10 MeV)
[BENCHMARK Core H1 T=10 MeV (Lam=0.30, w=0.05, rH=0.50, ws=0.50, SNM)] cs2_T=[0.022, 0.722] B=-8.0 MeV/fm^3
  d(s/T)/du     MAX=[(1.4, 3.707)]  MIN=[(1.1, 1.78), (7.6, -0.472)]
  d(cV/T)/du    MAX=[(1.4, 2.549)]  MIN=[(1.2, 0.044)]
  dlnk(EMT)/du  MAX=[(1.4, 1.16), (5.6, 1.968)]  MIN=[(1.2, 0.483), (3.2, 0.62)]
  dlnk(par/Mat) parMAX=[(1.4, 1.265)]  MatMAX=[(1.4, 1.17), (7.2, 0.744)]
  -d(a_k)/du    MAX=[(5.6, 1.548), (1.1, 0.138)]  MIN=[(1.3, -1.32)]
  dln(DBh)/du   MAX=[(1.2, 3.635), (5.6, 2.182), (10.0, -0.114)]  MIN=[(2.6, 0.55), (8.6, -0.278)]
  dln(DBEin)/du MAX=[(1.2, 4.022), (5.6, 2.31), (10.0, -0.036)]
  dln(DBkin)/du MAX=[(1.3, 0.493), (5.6, 1.924)]
Thermal-conductivity sign-reversal blind spot T_cross^(kappa) at n_H=6.45 n0:
  alpha_s=0.30 -> 0.2373 MeV | alpha_s=0.45 -> 0.3561 MeV | alpha_s=0.60 -> 0.4751 MeV

Opposite thermal drift confirmed (Debye H2, T=5->30 MeV): soft 1.3->1.9 n0 (UP), hard(s/T) 11.4->10.4 n0 (DOWN)
[...]
[QQMC(rp=0.7 fm, w=0.2 GeV, SNM) + Core(rH=0.5) T=10 MeV] cs2_T=[0.069, 0.952] B=-54.2 MeV/fm^3
  d(s/T)/du     MAX=[(2.79, 5.405)]  MIN=[(1.79, 0.654), (7.76, -0.993)]
  d(cV/T)/du    MAX=[(2.29, 1.617), (6.27, 1.933)]  MIN=[(1.79, 0.837), (2.79, 0.464)]
  dlnk(EMT)/du  MAX=[(2.29, 0.927), (5.77, 1.413)]  MIN=[(2.04, 0.792), (3.04, 0.675)]
  -d(a_k)/du    MAX=[(5.52, 1.057), (3.29, 0.085)]
  dln(DBh)/du   MAX=[(2.04, 3.276), (5.77, 1.248)]  MIN=[(1.55, 1.887), (3.04, -0.428)]
  dln(DBEin)/du MAX=[(2.04, 3.482), (5.77, 1.315)]
[...]
[QQMC(rp=0.7 fm, w=0.4 GeV, SNM) + Core(rH=0.5) T=10 MeV] cs2_T=[0.051, 1.316] B=-295.5 MeV/fm^3
  d(s/T)/du     MAX=[(5.77, 2.528)]  MIN=[(2.04, 0.615)]
  d(cV/T)/du    MAX=[(5.52, 2.061)]  MIN=[(2.29, 0.719)]
  dlnk(EMT)/du  MAX=[(5.52, 1.485)]  MIN=[(2.79, 0.616)]
  -d(a_k)/du    MAX=[(5.77, 0.834), (4.53, 0.021)]
  dln(DBh)/du   MAX=[(5.52, 1.334)]  MIN=[(3.78, 0.859), (8.51, -0.257)]
  dln(DBEin)/du MAX=[(2.29, 1.33), (5.52, 1.482)]
[...]
[2002.11133] n_hc=2.5 n0, T=10 MeV: quark onset u_on=2.20 n0 (paper: ~0.863*2.5=2.16 n0), s/T dip=1.915 fm^-2 at u=2.10 n0
  d(s/T)/du MAX=[(2.2, 11.568)]  MIN=[(2.0, -2.011)] (strictly ONE onset peak, zero false-positive second peak)

ALL ASSERTIONS PASSED. Total verification runtime: 49.88 s
```

## Sources

Every source below was directly downloaded, opened, and inspected from its LaTeX source:

1. K. Fukushima, T. Kojo, and W. Weise, *Hard-core deconfinement and soft-surface delocalization from nuclear to quark matter*, Phys. Rev. D **102**, 096017 (2020), https://arxiv.org/abs/2008.08436, DOI: https://doi.org/10.1103/PhysRevD.102.096017.
2. M. Bluhm, Y. Fujimoto, and M. Nahrgang, *Statistical Mechanics of Quarkyonic Matter* (2026), https://arxiv.org/abs/2604.00247.
3. M. Bluhm, Y. Fujimoto, L. McLerran, and M. Nahrgang, *Quark saturation in the QCD phase diagram* (2024), https://arxiv.org/abs/2409.12088.
4. Y. Fujimoto, T. Kojo, and L. D. McLerran, *Momentum Shell in Quarkyonic Matter from Explicit Duality: A Dual Model for Cold, Dense QCD*, Phys. Rev. Lett. **132**, 112701 (2024), https://arxiv.org/abs/2306.04304, DOI: https://doi.org/10.1103/PhysRevLett.132.112701.
5. T. Kojo, *Stiffening of matter in quark-hadron continuity: a mini-review* (2024/2025), https://arxiv.org/abs/2412.20442.
6. T. Kojo, *A quarkyonic matter model* (2026), https://arxiv.org/abs/2606.00943.
7. K. Saito, T. Miyatsu, and M.-K. Cheoun, *Quarkyonic Quark-Meson Coupling Model for Nuclear and Neutron Matter* (2025), https://arxiv.org/abs/2512.04505.
8. T. Miyatsu, M.-K. Cheoun, and K. Saito, *A dual description of quarks and baryons: Quarkyonic matter within a relativistic quark model* (2026), https://arxiv.org/abs/2603.19839.
9. T. Miyatsu, M.-K. Cheoun, and K. Saito, *Sound velocity in quarkyonic matter within the quark-meson coupling model* (2026), https://arxiv.org/abs/2611.40584.
10. S. Sen and N. C. Warrington, *Finite-Temperature Quarkyonic Matter with an Excluded Volume Model*, Nucl. Phys. A **1006**, 122059 (2021), https://arxiv.org/abs/2002.11133, DOI: https://doi.org/10.1016/j.nuclphysa.2020.122059.
11. P. S. Shternin and M. Baldo, *Transport coefficients of nucleon neutron star cores for various nuclear interactions within the Brueckner-Hartree-Fock approach*, Phys. Rev. D **102**, 063010 (2020), https://arxiv.org/abs/2004.14909, DOI: https://doi.org/10.1103/PhysRevD.102.063010.
12. H. Heiselberg, *Transport Properties of Quark and Gluon Plasmas* (1994; summarizing H. Heiselberg and C. J. Pethick, Phys. Rev. D **48**, 2916 (1993)), https://arxiv.org/abs/hep-ph/9401300.
13. I. A. Shovkovy and P. J. Ellis, *Thermal conductivity of dense quark matter and cooling of stars*, Phys. Rev. C **66**, 015802 (2002), https://arxiv.org/abs/hep-ph/0204132, DOI: https://doi.org/10.1103/PhysRevC.66.015802.
14. Y. Fujimoto, K. Fukushima, Y. Hidaka, and L. McLerran, *A New State of Matter between the Hadronic Phase and the Quark-Gluon Plasma?* (2025), https://arxiv.org/abs/2506.00237.
15. A. Folias and Ch. C. Moustakidis, *Thermal Quarkyonic Matter and Its Implications for Neutron Star Structure* (2025), https://arxiv.org/abs/2511.12669.

## Comparison with known results

A GitHub search of `OpenRSI-Foundation/physics-commons` found zero earlier submissions for `PC-5330` (`PC-005330`). Relative to the published literature through December 2026:

1. **Versus Fukushima, Kojo, and Weise (`2008.08436`):** We reproduce their geometric and quantum percolation scales ($1.39\text{--}1.81\,\rho_0$ soft, $4.06\text{--}8.83\,n_0$ hard) and turn their qualitative conjecture into quantitative finite-$T$ predictions for $s/T$, $c_V/T$, $\kappa$, $\alpha_\kappa$, and $D_B$. Our results confirm their baryon-transport insight—bare kinematic baryon diffusion $D_B^{\rm kin}$ surges predominantly at hard deconfinement—while uncovering three effects absent from `2008.08436`: (i) $s/T$ separates the two crossovers with *opposite-sign* derivative extrema only when $Z_T$ renormalization is present and $w$ is small, (ii) $\kappa$ reverses the sign of its hard-deconfinement signature across $T_{\rm cross}^{(\kappa)}\approx 0.24\text{--}0.48\,\mathrm{MeV}$ with a thermal blind spot resolved by $\alpha_\kappa$, and (iii) $D_B^{\rm hydro}$ and $D_B^{\rm Ein}$ gain a robust *soft-deconfinement* peak via quarkyonic stiffening of $c_{s,T}^2$.
2. **Versus Bluhm, Fujimoto, and Nahrgang (`2604.00247`) and Bluhm et al. (`2409.12088`):** We reproduce Fig. 1 of `2604.00247` to all published digits ($\mu_{\rm sat}=0.9784\,\mathrm{GeV}$, $T_{\rm sat}=0.0621\,\mathrm{GeV}$) and resolve three deferred questions: (i) mapping $(\hat T,\hat\mu)\mapsto(T,n_B)$ reveals the closed-form Sommerfeld renormalization $Z_T(n_B;w,\nu)$ and $2N_c^4$ entropy enhancement (Theorem 1); (ii) unregularized `2604.00247` exhibits a proved $c_V\to 0^+$ collapse and $Z_T$-self-regularized jump in $\partial(s/T)/\partial n_B$ at $n_{\rm sat}(T)^+$ for all $T>0$ (Theorem 2); and (iii) coupling to `2409.12088`'s Debye-screening boundary quantifies the opposite thermal drift of soft ($1.3\to 1.9\,n_0$) vs hard ($11.4\to 10.4\,n_0$) pseudo-critical densities across $T=5\text{--}30\,\mathrm{MeV}$.
3. **Versus Saito, Miyatsu, and Cheoun (`2512.04505`, `2603.19839`, `2611.40584`):** We reproduce their $T=0$ QQMC/GQ saturation tables (Tables I–III of `2512.04505`) for $r_p\in\{0.6,0.7,0.8\}\,\mathrm{fm}$ to $\le 0.1\,\mathrm{MeV}$ in $M_N^*(\rho_0)$ and $\le 0.03\%$ in $\rho_{\rm sat}/\rho_0$ and $\rho_{\rm sat}^*/\rho_0$ (matching all published digits for $r_p=0.7,0.8\,\mathrm{fm}$ and differing by $1$ in the last digit at $r_p=0.6\,\mathrm{fm}$ from Table II coupling rounding), extend regulated QQMC to finite $T$ and two-stage deconfinement with consistent quark-level vector coupling, and show that while $w=0.2\text{--}0.3\,\mathrm{GeV}$ cleanly separates soft and hard deconfinement (with PNM widening the window by $\sim 25\text{--}35\%$), their heavy-ion flow-favored width $w=0.4\,\mathrm{GeV}$ (`2611.40584`) merges both crossovers into a single peak across $s/T$, $c_V/T$, $\kappa_{\rm EMT}$, and $D_B^{\rm hydro}$.
4. **Versus Sen and Warrington (`2002.11133`):** Reproducing their single-mechanism excluded-volume quark onset ($u_{\rm on}=2.20\,n_0$ vs $2.16\,n_0$ at $n_{\rm hc}=2.5\,n_0$) confirms that single-stage models yield only one positive peak in $\partial(s/T)/\partial u$ preceded by a dip, establishing a clean negative control against false-positive two-stage assignments.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-146 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
