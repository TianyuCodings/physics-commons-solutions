# Weak Sphaleron Bias from a Non-Equilibrium Fermion Momentum Distribution (PC-3393): $W_{\rm pl}(p) \propto 1/|\mathbf{p}|^2$ Weight and Species-Dependent Baryon-Yield Shifts

## Result

In the weak-coupling leading-log Bödeker regime ($g_W \ll 1$) of hot $\mathrm{SU}(2)_L$ gauge theory with chiral fermions, for a small CP-odd perturbation $\delta f_s(\mathbf{p}, z) \equiv f_{L,s}(\mathbf{p}, z) - \bar f_{L,s}(\mathbf{p}, z)$ (per $\mathrm{SU}(2)_L$ fundamental component $s$) varying slowly on the sphaleron length and time scales $R_{\rm sph} \sim (g_W^2 T)^{-1}$ and $\tau_{\rm sph} \sim [g_W^4 T \ln(1/g_W)]^{-1}$, the local weak-sphaleron baryon-production source rate is, to first order in $\delta f$ and leading order in $g_W$,
$$\left.\frac{d\rho_B}{dt}\right|_{\rm source} = -\frac{n_f \Gamma_{\rm sph}}{2T}\,\mu_{\rm eff}^{\rm tot}(z), \qquad \mu_{\rm eff}^{\rm tot}(z) = \sum_{i=1}^{n_f}\left(3\,\mu_{{\rm eff}, q_{L_i}}(z) + \mu_{{\rm eff}, \ell_{L_i}}(z)\right),$$
where for each left-handed $\mathrm{SU}(2)_L$ doublet $d$ (with doublet-averaged CP-odd distribution $\delta f_d = \frac{1}{2}(\delta f_{d,1} + \delta f_{d,2})$), the effective sphaleron chemical potential is
$$\mu_{{\rm eff}, d}(z) = 2\pi^2 \int \frac{d^3p}{(2\pi)^3 E_{\mathbf{p}}}\,\frac{\delta f_d(p, z)}{p\cdot u} \;\stackrel{\text{plasma frame}}{=}\; 2\pi^2 \int \frac{d^3p}{(2\pi)^3}\,\frac{\delta f_d(\mathbf{p}, z)}{|\mathbf{p}|^2} = \int_0^\infty dp\,\langle \delta f_d(\mathbf{p}, z)\rangle_\Omega.$$
Equivalently, writing the local baryon-production rate in terms of the summed distribution $\delta f_{\rm tot} = \sum_{s} \delta f_s$ over all left-handed fermion states $s$ (so that $\delta n_L^{\rm tot} = \int \frac{d^3p}{(2\pi)^3}\delta f_{\rm tot}$ and each doublet contributes $\frac{1}{2}$ per component):
$$\left.\frac{d\rho_B}{dt}\right|_{\rm source} = \int \frac{d^3p}{(2\pi)^3}\,W(p)\,\delta f_{\rm tot}(p, z),$$
with the momentum weight in covariant form and in the plasma rest frame ($u^\mu = (1,\mathbf{0})$, $E_{\mathbf{p}} = |\mathbf{p}|$):
$$W_{\rm cov}(p) = -\frac{n_f \Gamma_{\rm sph}}{2T}\,\frac{\pi^2}{E_{\mathbf{p}}(p\cdot u)}, \qquad W_{\rm pl}(\mathbf{p}) = -\frac{n_f \Gamma_{\rm sph}}{2T}\,\frac{\pi^2}{|\mathbf{p}|^2}.$$
Normalized to the standard constant chemical-potential weight $W_{\rm std} = -\frac{n_f \Gamma_{\rm sph}}{2T}\frac{3}{T^2}$ (where $\mu_d^{\rm std} = \frac{6}{T^2}\delta n_d$ and $\delta n_d = \frac{1}{2}(\delta n_{d,1}+\delta n_{d,2})$), the dimensionless relative weight in the plasma rest frame is
$$\mathcal{W}(p) \equiv \frac{W_{\rm pl}(p)}{W_{\rm std}} = \frac{\pi^2 T^2}{3 p^2}, \qquad \mathcal{W}(p_*) = 1 \;\text{ at }\; p_* = \frac{\pi}{\sqrt{3}}\,T \approx 1.8138\,T.$$

**Answers to the three specific questions:**

1. **Equilibrium recovery:** For a kinetic-equilibrium chemical-potential shift $\delta f_d^{\rm eq}(p) = n_F(p\cdot u - \mu_d) - n_F(p\cdot u + \mu_d)$ (both at linear order $-2\mu_d f_0'(p\cdot u)$ and to all orders in $\mu_d/T$), $\mu_{{\rm eff}, d} = \int_0^\infty dp\,[n_F(p-\mu_d) - n_F(p+\mu_d)] = \mu_d$ identically, reproducing the standard rate $\frac{d\rho_B}{dt}\big|_{\rm source} = -\frac{n_f\Gamma_{\rm sph}}{2T}\sum_i(3\mu_{q_{L_i}} + \mu_{\ell_{L_i}})$ and the Standard Model ($n_f=3$) washout rate $\mathcal{R} = \frac{45}{4}\frac{\Gamma_{\rm sph}}{T^3}$. All anisotropic plasma-frame multipoles ($\ell \ge 1$) vanish identically in linear response by $\mathrm{SO}(3)$ symmetry of the unperturbed thermal $\mathrm{SU}(2)$ bath, whereas in the boosted bubble-wall rest frame $W_{\rm wall}(\mathbf{p}_w) \propto [|\mathbf{p}_w|\gamma_w(|\mathbf{p}_w|+v_w p_{zw})]^{-1}$ is anisotropic and couples to wall-frame velocity moments $u_\ell$.
2. **Equal-density perturbations:** **Yes.** Two perturbations with identical left-handed number density $\delta n_L$ but different momentum shapes produce markedly different sphaleron bias and baryon yields. Soft fermions ($p < 1.814\,T$) bias weak sphalerons more strongly per particle than in equilibrium, while hard fermions ($p > 1.814\,T$) bias more weakly. In the extended fluid Ansatz basis $\delta f = -2 f_0'(p\cdot u/T)\sum_{m,r} w_{[m,r]}(p\cdot u/T)^m(p\cdot \bar u/T)^r$ of Dorsch, Huber, and Konstandin (`arXiv:2106.06547`), the coupling ratios $R_{m+r} = v^{\rm sph}_{[m,r]}/v^{\rm std}_{[m,r]} = \frac{\pi^2}{3}\frac{c_{m+r}^f}{c_{m+r+2}^f}$ (for even $r$, zero for odd $r$) drop rapidly with polynomial degree: $R_0 = 1$, $R_1 = \frac{2\pi^2\ln 2}{27\zeta(3)} = 0.4216$ ($-57.8\%$), $R_2 = \frac{5}{21} = 0.2381$ ($-76.2\%$), $R_3 = 0.1526$ ($-84.7\%$). A perturbation with **zero** left-handed number density, $\delta f(p) = -2 A f_0'(p)[1 - \frac{\pi^2}{27\zeta(3)}\frac{p}{T}]$, still generates a nonzero sphaleron bias $\mu_{\rm eff} = +0.5784\,A$.
3. **Quantitative size for realistic bubble wall speeds ($v_w \in [0.05, 0.90]$, highlighting $v_w \in [0.20, 0.60]$):** Solving the 2D momentum-space $(p, \cos\theta)$ CP-violating Boltzmann equation with the leading-log 3D Fokker-Planck scattering operator (proved algebraically identical to Dorsch et al. `arXiv:2106.06547`, Appendix B.3, Eq. (67)) and number-conserving CP-odd annihilation yields two competing effects: IR-peaked semiclassical injection ($S^{\rm CPV} \propto 1/\omega_{0z}^2$) enhances $\eta_B$ at small $v_w$, while momentum-dependent diffusive filtering ahead of fast walls ($\ell_{\rm mfp}(p) \propto p^2$) populates the symmetric phase with hard fermions ($p \gtrsim 4T$) and suppresses $\eta_B$ at moderate-to-supersonic $v_w$. Across the fiducial benchmark (`dim5`, $L_w T = 5$, physical sphaleron turn-on $f_{\rm sph}(z)=e^{-37 h(z)/T}$), the signed yield shift $\Delta\eta_B/\eta_B \equiv (Y_{\rm sph} - Y_{\rm std})/Y_{\rm std}$ depends strongly on both species and transport model:
   - **Single-species quark (QCD, $D_q T = 4.43$):** Over $v_w \in [0.20, 0.60]$, $\Delta\eta_B/\eta_B$ runs from **$+0.44\%$** ($v_w = 0.20$) through zero near $v_w \approx 0.215$ to **$-3.40\%$** ($0.30$), **$-9.52\%$** ($0.40$), **$-18.21\%$** ($0.50$), and **$-29.99\%$** ($0.60$). Across the wider scan $v_w \in [0.05, 0.80]$, it starts at $+2.98\%$ ($0.05$) and $+2.45\%$ ($0.10$), and reaches $-47.03\%$ ($0.70$) and $-87.50\%$ ($0.80$) before $Y_{\rm sph}$ ($v_w \approx 0.813$) and $Y_{\rm std}$ ($v_w \approx 0.881$) cross zero (giving $+329.48\%$ at $v_w = 0.90$ where both yields are negative).
   - **Single-species lepton (EW, $D_\ell T = 60.86$):** Over $v_w \in [0.20, 0.60]$, $\Delta\eta_B/\eta_B$ remains **positive** throughout, moving from **$+26.01\%$** ($v_w = 0.20$) and a peak of **$+26.16\%$** ($0.30$) down through **$+21.96\%$** ($0.40$) and **$+14.05\%$** ($0.50$) to **$+2.45\%$** ($0.60$). Across the wider scan $v_w \in [0.05, 0.90]$, it rises from $+16.35\%$ ($0.05$) and $+20.59\%$ ($0.10$), crosses zero near $v_w \approx 0.618$, and turns negative at supersonic wall speeds: $-13.42\%$ ($0.70$), $-34.56\%$ ($0.80$), and $-63.44\%$ ($0.90$).
   - **Coupled 5-species top-bottom-light-quark-Higgs EWBG network:** Partial cancellation inside the third-generation doublet $q_3 = t_L + b_L$ between the directly sourced, UV-hard $t_L$ and the Yukawa/Higgs-fed, softer $b_L$ shifts the zero crossing to lower wall speeds ($v_w \lesssim 0.09$ for thermalizing/momentum-preserving Yukawa, and below $v_w = 0.05$ for $1/p$-weighted Yukawa and $1/p^2$ strong sphalerons). Across all four collision-kernel variants (thermalizing, momentum-preserving, $1/p$-weighted Yukawa, and $1/p^2$-weighted strong sphalerons), the signed shifts over $v_w \in [0.20, 0.60]$ are strictly **negative**, spanning **$-4.69\%$ to $-90.39\%$** overall:
     - $v_w = 0.20$: **$-4.69\%$ to $-12.00\%$** (opposite in sign to single-species quark $+0.44\%$, and smaller in magnitude than single-species lepton $+26.01\%$),
     - $v_w = 0.30$: **$-13.18\%$ to $-22.88\%$** ($3.87\times$–$6.72\times$ the $-3.40\%$ single-species quark suppression; still smaller in magnitude than single-species lepton $+26.16\%$),
     - $v_w = 0.40$: **$-27.16\%$ to $-37.47\%$** ($2.85\times$–$3.94\times$ the $-9.52\%$ quark suppression; larger in magnitude than single-species lepton $+21.96\%$),
     - $v_w = 0.50$: **$-44.69\%$ to $-61.57\%$** ($2.45\times$–$3.38\times$ the $-18.21\%$ quark suppression),
     - $v_w = 0.60$: **$-61.98\%$ to $-90.39\%$** ($2.07\times$–$3.01\times$ the $-29.99\%$ quark suppression).
     - Outside $[0.20, 0.60]$: at $v_w = 0.05$ the network gives $+1.46\%$ (therm.) and $+1.26\%$ (mom.-pres.) — smaller positive shifts ($0.49\times$ and $0.42\times$) than single-species quark $+2.98\%$ — alongside $-3.99\%$ ($1/p$ Yukawa) and $-2.81\%$ ($1/p^2$ SS); at $v_w = 0.10$ all four variants are negative ($-0.25\%$ to $-5.80\%$, vs quark $+2.45\%$); and at $v_w = 0.70$ the shifts reach $-76.38\%$ to $-122.68\%$ ($1.62\times$–$2.61\times$ the $-47.03\%$ quark suppression, crossing a sign reversal of $Y_{\rm sph}$ relative to $Y_{\rm std}$ for the thermalizing and $1/p^2$ SS variants).
     - **$z$-dependent broken-phase damping robustness (`verify.py` Sec. 5g):** Replacing constant proxy damping $(\Gamma_{\rm hf}, \Gamma_h)$ with exact $z$-dependent broken-phase profiles $\Gamma_{\rm hf,h}(z) = \Gamma_{{\rm hf,h},0}\,[h(z)/v_n]^2$ (vanishing in the symmetric phase $z \to +\infty$, solved to machine precision via an exact step-matched Green's function + exponentially-localized rank-2 Lippmann–Schwinger solver; $|B_3|/|B_L| \le 6.1\times 10^{-11}$, regulator invariance $0.0029\text{ pp}$) confirms that the large negative network shifts are robust: turning off symmetric-phase damping at $(\Gamma_{\rm hf,0}, \Gamma_{h,0}) = (10^{-3}, 10^{-3})\,T$ strengthens the $q_3 = t_L + b_L$ cancellation and amplifies the shift to **$-6.54\%$ ($0.20$), $-51.95\%$ ($0.40$), and $-114.98\%$ ($0.60$)**, while larger physical broken-phase rates $(5\times 10^{-3}, 2\times 10^{-3})\,T$ give **$-5.35\%$, $-30.53\%$, and $-82.21\%$** (tracking the constant-rate thermalizing baseline $-5.74\%$, $-35.60\%$, $-90.39\%$ closely).
     - **Exact leading-log $2\to 2$ SM top-Yukawa collision operator (`verify.py` Sec. 5h):** Replacing the heuristic Yukawa proxies by the exact soft-fermion-exchange leading-log $2\to 2$ SM top-Yukawa bilinear form (combining $t_L+g \leftrightarrow t_R+\bar H$, $t_L+H \leftrightarrow t_R+g$, $t_L+\bar t_R \leftrightarrow g+\bar H$, and the $b_L$ doublet partner with exact measure $\tilde w(p) = p/(2\sinh p)$ giving $\gamma_y(p) \propto \frac{1}{p}\coth(p/2)$; verified positive semidefinite $\lambda_{\min} = +5.32\times 10^{-20}$, chemical equilibrium residual $8.07\times 10^{-19}$, microscopic baryon conservation $1.77\times 10^{-18}$) confirms strong suppression: **$-15.62\%$ ($v_w = 0.20$), $-36.60\%$ ($0.40$), and $-60.57\%$ ($0.60$)** including $\ell \ge 1$ collinear quark–Higgs momentum transfer (and **$-18.31\%$, $-44.65\%$, $-68.98\%$** for $\ell = 0$ only; grid convergence from `(12,8)` to `(16,10)` within $0.01\text{--}0.10\text{ pp}$). Moreover, because $t_R$ has twice as many Yukawa channels ($t_L H^0$ and $b_L H^+$) as $t_L$ ($D_{t_L} > D_{t_R}$), exact baryon-current conservation ($J_{B_3}/J_{B_L} \propto \epsilon_B \to 0$) coexists with a regulator-independent $+6.7\%\text{--}+8.9\%$ symmetric-phase baryon-number dipole $n_{B_3}/Y_{B_L}$.
   - **IR thermal-mass sensitivity:** Regulating $1/p^2 \to c/(p^2 + m_{f,\rm th}^2)$ at $m_{q,\rm th}=0.49\,T$ shifts the single-species quark percentages by $0.05\text{--}5.73$ percentage points across $v_w \in [0.05, 0.70]$ ($12.6$ pp at $v_w = 0.80$), while $m_{\ell,\rm th}=0.21\,T$ shifts the single-species lepton percentages by $0.41\text{--}2.90$ percentage points across $v_w \in [0.05, 0.70]$ (and up to $4.35$ pp at $v_w = 0.90$).

## Claim

partial result

## Which open part

This work addresses the open problem posed in van de Vis, de Vries, and Postma (`arXiv:2508.09989`, Secs. 4.2, 4.2.4, 4.3, 5.1, 5.5) and flagged in Dorsch, Huber, and Konstandin (`arXiv:2106.06547`, Sec. 4) and Kainulainen and Venkatesan (`arXiv:2407.13639`, Sec. 4): how a general non-equilibrium CP-odd fermion distribution $\delta f(\mathbf{p}, z)$ couples to hot $\mathrm{SU}(2)_L$ sphaleron transitions, and how large the resulting baryon-yield difference $\Delta\eta_B/\eta_B$ is across realistic wall speeds.

**What is resolved here:**
- Derivation of the leading-order weak-coupling ($g_W \ll 1$) momentum weight $W_{\rm cov}(p) \propto [E_{\mathbf{p}}(p\cdot u)]^{-1}$ (plasma frame $1/|\mathbf{p}|^2$) from real-time hot $\mathrm{SU}(2)$ gauge dynamics (1-loop Schwinger-Keldysh retarded and Keldysh self-energies, non-Abelian chiral kinetic theory, Bödeker chiral Langevin effective theory, and non-perturbative Onsager-Machlup linear response in the $g_W^2 T$ magnetic sector), including the $\omega/k$ order-of-limits analysis, Bloch's theorem bypass, $\mathcal{O}(g_W^2)$ suppression of non-equilibrium parity-odd noise/friction, and $\mathrm{SO}(3)$ cancellation of plasma-frame $\ell \ge 1$ multipoles.
- Closed-form coupling vectors for the extended fluid Ansatz and converged 2D momentum-space $(p, \cos\theta)$ Boltzmann predictions for $\Delta\eta_B/\eta_B$ across $v_w \in [0.05, 0.90]$ for single-species quarks, single-species leptons, and a coupled 5-species top-bottom-light-quark-Higgs network, together with IR thermal-mass, wall-width, operator (`dim5` vs `dim6`), and collision-kernel (3D Fokker-Planck vs BGK) sensitivity studies.

**What remains open (justifying the `partial result` classification):**
- Beyond leading order in $g_W$, the soft-fermion region $p \lesssim m_{f,\rm th} \sim gT$ receives $\mathcal{O}(g)$ HTL-resummed self-energy and thermal-dispersion corrections (here bounded via a parametric IR-regulated weight $c/(p^2+m_{f,\rm th}^2)$ rather than derived from a 2-loop HTL-resummed calculation).
- Next-to-leading-log $1/\ln(1/g_W)$ corrections to Bödeker's effective theory and non-perturbative real-time lattice verification (extending the symmetric-phase Higgs+gauge lattice simulations of Moore `hep-ph/0001216` and Annala & Rummukainen `arXiv:2301.08626` and chiral-Langevin lattice simulations of Akamatsu, Rothkopf, and Yamamoto `arXiv:1512.02374`) at the physical electroweak coupling $g_W \approx 0.65$ with explicitly non-equilibrium fermion momentum distributions remain to be performed.
- In the multi-species transport network, subleading non-logarithmic $2\to 2$ and collinear $1\leftrightarrow 2$ Yukawa/Higgs splitting integrals remain to be implemented (here we solve both the three limiting Yukawa kernels in Sec. 5e, the exact $z$-dependent broken-phase damping profiles $\Gamma_{\rm hf,h}(z) = \Gamma_{{\rm hf,h},0}[h(z)/v_n]^2$ in Sec. 5g, and the exact leading-log soft-fermion-exchange $2\to 2$ SM top-Yukawa collision operator in Sec. 5h).

## Derivation

### 1. Scale Separation and Real-Time Effective Theory of Hot $\mathrm{SU}(2)_L$ Sphalerons

In the symmetric phase of hot $\mathrm{SU}(2)_L$ gauge theory at weak coupling ($g \equiv g_W \ll 1$), the dynamics governing Chern-Simons number diffusion separates into three hierarchical momentum scales (Arnold, Son, and Yaffe `hep-ph/9609481`, `hep-ph/9810216`; Bödeker `hep-ph/9801430`, `hep-ph/9903478`, `hep-ph/9905239`; lattice implementations with dynamical Higgs fields in Moore `hep-ph/0001216` and Annala & Rummukainen `arXiv:2301.08626`):
1. **Hard plasma excitations:** $p \sim T$, carrying the thermal energy density and the CP-odd fermion asymmetry $\delta f_d(\mathbf{p}, z)$.
2. **Semihard (Debye) gauge fluctuations:** $k \sim m_D \sim g T$, mediating small-angle gauge scattering with color-relaxation rate $\gamma \sim N_c \frac{g^2 T}{4\pi}\ln(1/g)$ (with $N_c = 2$ for $\mathrm{SU}(2)_L$).
3. **Soft (magnetic / sphaleron) non-perturbative fields:** $k_{\rm sph} \sim g^2 T$, $A \sim g T$, $B \sim g^3 T^2$, evolving over the overdamped timescale $\tau_{\rm sph}^{-1} \sim \omega_{\rm sph} \sim g^4 T \ln(1/g)$ with $E \sim \omega_{\rm sph} A \sim g^5 T^2 \ln(1/g)$.

Integrating out hard ($T$) and semihard ($gT$) modes to leading-log accuracy in $A_0^a = 0$ gauge yields Bödeker's local Langevin equation for the soft $\mathrm{SU}(2)_L$ gauge field $\mathbf{A}^a(t, \mathbf{x})$:
$$\sigma_c\,\partial_t \mathbf{A}^a = -(\mathbf{D}\times\mathbf{B})^a + \mathbf{j}_{\rm anom}^a[\mathbf{A}; \delta f] + \bm{\zeta}^a, \qquad \langle \zeta_i^a(x)\zeta_j^b(x')\rangle = 2\sigma_c T\,\delta^{ab}\delta_{ij}\,\delta^{(4)}(x-x'),$$
where $\sigma_c = m_D^2/(3\gamma) \sim T/\ln(1/g)$ is the color conductivity and $\mathbf{j}_{\rm anom}^a$ is the parity-odd (CP-odd) current induced in the soft magnetic gauge sector by the non-equilibrium left-handed fermion distribution $\delta f(\mathbf{p})$. Because EWBG perturbations satisfy $\delta f \ll 1$ (typical $\mu/T \sim 10^{-4} \ll g_W^2$), the system operates deep in the linear-response regime, far below the chiral plasma instability threshold $\mu \sim g^2 T$ of Akamatsu and Yamamoto (`arXiv:1302.2125`, `arXiv:1402.4174`).

### 2. 1-Loop Schwinger-Keldysh Parity-Odd Self-Energy for Arbitrary Anisotropic $\delta f(\mathbf{p})$

We work in Minkowski signature $\eta^{\mu\nu} = \mathrm{diag}(+,-,-,-)$ with $\epsilon^{0123} = +1$, Fourier convention $e^{-i K\cdot x} = e^{-i\omega t + i\mathbf{k}\cdot\mathbf{x}}$, $\gamma_5 = i\gamma^0\gamma^1\gamma^2\gamma^3$, $P_L = \frac{1-\gamma_5}{2}$, and covariant derivative $D_\mu = \partial_\mu + i g A_\mu^a T^a$ (so $\mathcal{L}_{\rm int} = -j^{\mu,a} A_\mu^a$). We compute the linear response $\delta j_{\rm ind}^{\mu, a}(K) = -\Pi_R^{\mu\nu, ab}(K) A_\nu^b(K)$ (for which static Debye screening gives $\delta j^0 = -\Pi_R^{00} A_0 = -m_D^2 A_0 \implies \Pi_R^{00}(0,\mathbf{k}\to 0) = +m_D^2$, while spatial components obey $\delta j^i = -\Pi_R^{ij} A_j = +\Pi_R^{ij} A^j$ since $A_j = -A^j$) of a single massless left-handed Weyl $\mathrm{SU}(2)_L$ doublet $d$ (fundamental representation, $\mathrm{Tr}[T^a T^b] = T_F\delta^{ab} = \frac{1}{2}\delta^{ab}$) in an arbitrary spatially homogeneous, generally anisotropic non-equilibrium state with particle and antiparticle occupations $f_L(\mathbf{p})$ and $\bar f_L(\mathbf{p})$ (averaged over the two $\mathrm{SU}(2)$ doublet components when $\delta f_{d,1} \neq \delta f_{d,2}$, since $\mathrm{Tr}[T^a T^b \operatorname{diag}(\delta f_{d,1},\delta f_{d,2})] = \frac{1}{2}\delta^{ab}\frac{\delta f_{d,1}+\delta f_{d,2}}{2}$).

In the Keldysh $(R, A, K)$ representation, the 1-loop retarded gluon polarization tensor is
$$\Pi_R^{\mu\nu, ab}(K) = -\frac{i g^2}{2}\mathrm{Tr}[T^a T^b]\int\frac{d^4P}{(2\pi)^4}\,\mathrm{Tr}\!\left[\gamma^\mu P_L S_R(P)\gamma^\nu P_L S_K(P-K) + \gamma^\mu P_L S_K(P)\gamma^\nu P_L S_A(P-K)\right],$$
with free massless propagators $S_{R/A}(P) = \frac{i\not{P}}{(p^0 \pm i0^+)^2 - |\mathbf{p}|^2}$ (satisfying $S_R(P) - S_A(P) = +2\pi\not{P}\operatorname{sgn}(p^0)\delta(P^2)$) and Keldysh propagator $S_K(P) = (S_R - S_A)[1 - 2 n_F(p^0)]$, which in terms of particle and antiparticle occupations (using $1 - 2 n_F(-p) = -(1 - 2\bar f_L)$ and $\operatorname{sgn}(-p) = -1$) reads
$$S_K(P) = +2\pi\not{P}\,\delta(P^2)\Big[\theta(p^0)(1 - 2 f_L(\mathbf{p})) + \theta(-p^0)(1 - 2\bar f_L(-\mathbf{p}))\Big].$$
Crucially, at $p^0 = -|\mathbf{p}|$ the physical antiparticle 3-momentum is $-\mathbf{p}$, so $\bar f_L$ is evaluated at $-\mathbf{p}$. Extracting the parity-odd Dirac trace (pushing $P_L$ through gives $\frac{1}{2}\mathrm{Tr}[\gamma^\mu\not{P}\gamma^\nu(\not{P}-\not{K})\gamma_5]$, and using $\mathrm{Tr}[\gamma^\mu\gamma^\alpha\gamma^\nu\gamma^\beta\gamma_5] = -4i\epsilon^{\mu\alpha\nu\beta}$),
$$\mathrm{Tr}\!\left[\gamma^\mu P_L \not{P}\gamma^\nu P_L (\not{P}-\not{K})\right]_{\rm odd} = -2i\,\epsilon^{\mu\nu\alpha\beta} P_\alpha K_\beta,$$
we integrate over $p^0$ using $\delta(P^2) = \frac{1}{2p}[\delta(p^0-p)+\delta(p^0+p)]$, change variables $\mathbf{p}\to -\mathbf{p}$ on the negative-energy branch so that $P_\alpha = (-p, +\mathbf{p}) \to -p(1, -\hat{\mathbf{p}}) \equiv -p v_\alpha$ (where $v^\alpha = (1, \hat{\mathbf{p}})$ is the lightlike 4-velocity), and combine the $S_R S_K$ and $S_K S_A$ terms via $P \to P+K$ in the first term. The vacuum terms cancel, the CP-even sum $f_L + \bar f_L$ builds the parity-even Debye mass $\Pi_R^{00}(0,\mathbf{k}\to 0) = +m_D^2$, and the parity-odd trace picks up purely the CP-odd difference $\delta f_d(\mathbf{p}) \equiv f_{L,d}(\mathbf{p}) - \bar f_{L,d}(\mathbf{p})$:
$$\Pi_{R,-}^{\mu\nu, ab}(K) = -i g^2 T_F \delta^{ab}\,K^2\,\epsilon^{\mu\nu\alpha\beta} K_\alpha \int\frac{d^3p}{(2\pi)^3}\,\delta f_d(\mathbf{p})\,\frac{2 p v_\beta}{K^4 - 4 p^2 (v\cdot K_R)^2}\cdot\frac{1}{2p},$$
that is, without any small-$K/p$ approximation:
$$\Pi_{R,-}^{\mu\nu, ab}(K) = -i g^2 T_F \delta^{ab}\,\epsilon^{\mu\nu\alpha\beta}\,K^2 K_\alpha \int\frac{d^3p}{(2\pi)^3}\,\delta f_d(\mathbf{p})\,\frac{v_\beta}{K^4 - 4 p^2 (v\cdot K_R)^2}, \qquad K_R \equiv (\omega + i0^+, \mathbf{k}).$$
This expression satisfies the Ward identity $K_\mu \Pi_{R,-}^{\mu\nu, ab}(K) = 0$ and antisymmetry $\Pi_{R,-}^{\mu\nu} = -\Pi_{R,-}^{\nu\mu}$ **identically** for an arbitrary anisotropic $\delta f_d(\mathbf{p})$ because $\epsilon^{\mu\nu\alpha\beta} K_\mu K_\alpha = 0$.

For soft sphaleron gauge momenta $|K| \sim g^2 T \ll p \sim T$, dropping $K^4$ relative to $4 p^2 (v\cdot K_R)^2$ yields the anomalous HTL-limit polarization tensor for arbitrary non-equilibrium $\delta f_d(\mathbf{p})$:
$$\Pi_{R,-}^{\mu\nu, ab}(K) = +\frac{i g^2}{8}\,\delta^{ab}\,\epsilon^{\mu\nu\alpha\beta}\,K^2 K_\alpha \int\frac{d^3p}{(2\pi)^3}\,\frac{\delta f_d(\mathbf{p})}{|\mathbf{p}|^2}\,\frac{v_\beta}{(v\cdot K_R)^2},$$
where we substituted $T_F = \frac{1}{2}$. Notice that the radial and angular integrals **factorize** for arbitrary $\delta f_d(\mathbf{p})$! Defining the angular profile
$$g_d(\hat{\mathbf{v}}) \equiv \int_0^\infty dp\,\delta f_d(p\hat{\mathbf{v}}) = \sum_{\ell=0}^\infty \mu_{d,\ell}\,P_\ell(\hat{\mathbf{v}}\cdot\hat{\mathbf{z}}), \qquad \mu_{{\rm eff}, d} \equiv \mu_{d,0} = \int\frac{d\Omega_{\mathbf{v}}}{4\pi}\int_0^\infty dp\,\delta f_d(p\hat{\mathbf{v}}) = 2\pi^2\int\frac{d^3p}{(2\pi)^3}\frac{\delta f_d(\mathbf{p})}{|\mathbf{p}|^2},$$
we obtain
$$\Pi_{R,-}^{\mu\nu, ab}(K) = +\frac{i g^2}{8\pi^2}\,\delta^{ab}\,\epsilon^{\mu\nu\alpha\beta}\,K^2 K_\alpha \int\frac{d\Omega_{\mathbf{v}}}{4\pi}\,\frac{g_d(\hat{\mathbf{v}})\,v_\beta}{(v\cdot K_R)^2}.$$
In Lorentz-covariant notation with plasma 4-velocity $u^\mu$, writing $p^2 dp = E_{\mathbf{p}}(p\cdot u)\,d(p\cdot u)\big|_{\rm pl}$, the isotropic harmonic $\mu_{{\rm eff}, d}$ is the manifestly Lorentz-invariant scalar
$$\mu_{{\rm eff}, d} = 2\pi^2 \int \frac{d^3p}{(2\pi)^3 E_{\mathbf{p}}}\,\frac{\delta f_d(p)}{p\cdot u}.$$

### 3. Order of Limits ($\omega/k$), Collisions, Bloch's Theorem, and Non-Abelian Gauge Covariance

**Isotropic sector ($\ell = 0$) and order of limits:** For $g_d(\hat{\mathbf{v}}) = \mu_{{\rm eff}, d}$, evaluating the angular integrals over $x = \hat{\mathbf{v}}\cdot\hat{\mathbf{k}}$ with $w \equiv (\omega + i0^+)/k$ gives
$$\Pi_{R,-}^{ij, ab}(\omega, \mathbf{k}) = +\frac{i g^2 \mu_{{\rm eff}, d}}{8\pi^2}\,\delta^{ab}\,\epsilon^{ijl} k^l\,F\!\left(\frac{\omega + i0^+}{k}\right), \qquad F(w) = (1 - w^2)\left[1 - \frac{w}{2}\ln\frac{w+1}{w-1}\right].$$
This displays the well-known non-commutativity of the $\omega\to 0$ and $k\to 0$ limits:
- **Quasistatic / sphaleron regime ($\omega \ll k$):** At the sphaleron scale $\omega_{\rm sph}/k_{\rm sph} \sim g^2\ln(1/g) \ll 1$, $F(w) = 1 - \frac{i\pi}{2} w + \mathcal{O}(w^2) \to 1$, yielding the full chiral magnetic conductivity $\sigma_{\rm anom, d} = \frac{g^2 \mu_{{\rm eff}, d}}{8\pi^2}$ (for one left-handed doublet).
- **Homogeneous dynamical limit ($k \ll \omega$):** $F(w) \to \frac{1}{3}$ (matching the structure of Laine `hep-ph/0508195` Eq. (3.10) & Eq. (A.8), Son and Yamamoto `arXiv:1210.8158` Sec. IV.A, Manuel and Torres-Rincon `arXiv:1312.1158`, `arXiv:1404.6409`, and Satow and Yee `arXiv:1406.1150`).
- **Collisional Bödeker regime ($\omega \ll k \ll \gamma_{\rm coll}$):** Including small-angle gauge scattering ($\gamma_{\rm coll} \sim g^2 T\ln(1/g) \gg k_{\rm sph} \sim g^2 T \gg \omega_{\rm sph}$) modifies the propagator denominator $v\cdot K_R \to v\cdot K + i\gamma_{\rm coll}$ in chiral kinetic theory (Akamatsu and Yamamoto `arXiv:1402.4174`; Satow and Yee `arXiv:1406.1150`). As shown in both works, in the static limit $\omega\to 0$ at fixed finite $k$ (and specifically $\omega \ll D_{\rm diff} k^2$ or $\omega \ll k \ll \gamma_{\rm coll}$), collisions preserve the unit anomaly coefficient $F \to 1$ while suppressing the dissipative $\mathcal{O}(\omega)$ correction by $k/\gamma_{\rm coll} \sim 1/\ln(1/g)$.
- **Resolution of Bloch's theorem:** Yamamoto (`arXiv:1502.01547`) proved a generalized Bloch theorem showing that a static background gauge potential $A_0^5$ in true thermodynamic equilibrium cannot sustain a steady CME current ($F = 0$ if $\mu_5$ is introduced as a static vector potential shift coupled to a strictly conserved charge). Here, Bloch's theorem is bypassed for two independent physical reasons: (i) left-handed fermion number is anomalously non-conserved in $\mathrm{SU}(2)_L$ (so a chemical-potential shift $\delta f_d$ is a dynamical nonequilibrium occupation imbalance, not a pure-gauge $A_0^5$ shift), and (ii) the sphaleron background evolves at finite nonzero frequency $\omega_{\rm sph} \neq 0$ (well above the weak-sphaleron chemical-potential relaxation rate $\Gamma_{\rm sph}/T^3 \sim g^{10} T \ll \omega_{\rm sph} \sim g^4 T\ln(1/g)$), placing the response squarely in the quasistatic CME window $\Gamma_{\rm rel} \ll \omega_{\rm sph} \ll k_{\rm sph}$ of Satow and Yee (`arXiv:1406.1150`).

**Non-Abelian gauge covariance and $A^3$ completion:** In the static limit $\omega \to 0$, using $\delta j_{\rm anom}^{i,a}(0,\mathbf{k}) = -\Pi_{R,-}^{ij,ab} A_j^b = +\Pi_{R,-}^{ij,ab} A^{j,b}$ and $(\nabla\times\mathbf{A}^a)^i \to i\epsilon^{ilj} k^l A^{j,a} = -i\epsilon^{ijl} k^l A^{j,a}$, the quadratic response gives $\mathbf{j}_{\rm anom, lin}^a = -\frac{g^2 \mu_{{\rm eff}, d}}{8\pi^2}(\nabla\times\mathbf{A}^a)$. Non-Abelian gauge invariance requires the anomalous current to transform covariantly in the adjoint representation and obey covariant conservation $(\mathbf{D}\cdot\mathbf{j}_{\rm anom})^a = 0$ at $\omega = 0$ (matching the static non-Abelian Chern-Simons density recalled in Laine `hep-ph/0508195`, Sec. 2 Eq. (2.2), and derived microscopically from non-Abelian chiral kinetic theory in Akamatsu and Yamamoto `arXiv:1402.4174`, Sec. III). By the Bianchi identity $\mathbf{D}\cdot\mathbf{B} = 0$, the unique local gauge-covariant completion at $\mathcal{O}(k)$ is
$$\mathbf{j}_{\rm anom}^a[\mathbf{A}] = -\frac{g^2 \mu_{\rm eff}^{\rm tot}}{8\pi^2}\,\mathbf{B}^a = -\mu_{\rm eff}^{\rm tot}\,\frac{\delta N_{\rm CS}[\mathbf{A}]}{\delta \mathbf{A}^a}, \qquad N_{\rm CS}[\mathbf{A}] = \frac{g^2}{32\pi^2}\int d^3x\,\epsilon^{ijk}\left(A_i^a F_{jk}^a - \frac{g}{3}f^{abc}A_i^a A_j^b A_k^c\right),$$
where $\mu_{\rm eff}^{\rm tot} = \sum_{i=1}^{n_f}(3\mu_{{\rm eff}, q_{L_i}} + \mu_{{\rm eff}, \ell_{L_i}})$ sums over all $3n_f$ left-handed quark doublets and $n_f$ left-handed lepton doublets (with the overall minus sign reflecting that left-handed Weyl fermions have Berry curvature $\bm{\Omega}_{\mathbf{p}} = -\hat{\mathbf{p}}/(2p^2)$ and $\Delta n_L = +N_d \Delta N_{\rm CS}$, so positive $\mu_{\rm eff}^{\rm tot}$ biases $N_{\rm CS}$ downward to lower the free energy).

### 4. Non-Equilibrium Noise $\Pi_{K,-}^{ij}$, Onsager-Machlup Linear Response, and $\mathrm{SO}(3)$ Cancellation of $\ell \ge 1$

**1. Non-equilibrium Keldysh noise and friction are $\mathcal{O}(g_W^2)$-suppressed:**
Because $\delta f(\mathbf{p})$ is out of kinetic equilibrium, the parity-odd Keldysh (noise) self-energy $\Pi_{K,-}^{ij}(\omega, \mathbf{k})$ violates the equilibrium fluctuation-dissipation theorem (FDT) relative to the dissipative anti-Hermitian part $\operatorname{Im}_H \Pi_{R,-}^{ij} \equiv \frac{1}{2i}(\Pi_{R,-}^{ij} - (\Pi_{R,-}^{ji})^*)$. Evaluating the 1-loop Landau-cut ($|\omega| < k$) integrals for general isotropic $\delta f(p) = 2 w(p)\chi(p)$ (with $w(p) = f_0(p)(1-f_0(p))$) in the limit $\omega \ll k \ll T$:
$$\operatorname{Im}_H \Pi_{R,-}^{ij} \propto 2\omega \int_0^\infty dp\,\delta f(p) = 2\omega\,\mu_{\rm eff}, \qquad \Pi_{K,-}^{ij} \propto 4\int_0^\infty dp\,p\tanh\!\left(\frac{p}{2T}\right)\delta f(p) = 8\int_0^\infty dp\,w(p)\frac{d}{dp}\big[p\chi(p)\big].$$
For equilibrium $\chi(p) = \mu$, $\frac{\omega}{2T}\frac{\Pi_{K,-}^{ij}}{\operatorname{Im}_H \Pi_{R,-}^{ij}} = 1$ (satisfying the equilibrium KMS/FDT identity); for non-equilibrium $\chi(p) \propto p^n$, the ratio is $n+1 \neq 1$. However, comparing this parity-odd friction/noise perturbation $\delta\gamma_\pm \sim g^2\mu_{\rm eff}/(16\pi)$ to Bödeker's parity-even conductivity $\sigma_c \sim T/\ln(1/g)$ (and $\delta\Xi_\pm \sim g^2 T \mu_{\rm eff}$ to $2\sigma_c T$) gives
$$\frac{\delta\gamma_\pm}{\sigma_c} \sim \frac{\delta\Xi_\pm}{2\sigma_c T} \sim g^2\,\frac{\mu_{\rm eff}}{T} \quad (\text{numerically } \lesssim 9.4\times 10^{-4}\,\mu_{\rm eff}/T \text{ at } g_W = 0.65),$$
whereas the conservative CME drift compares to $\mathbf{D}\times\mathbf{B}$ at $k_{\rm sph} \sim g^2 T$ as
$$\frac{|\mathbf{j}_{\rm anom}|}{|\mathbf{D}\times\mathbf{B}|} \sim \frac{g^2 \mu_{\rm eff} B}{g^2 T B} = \mathcal{O}(g^0)\,\frac{\mu_{\rm eff}}{T}.$$
Likewise, semihard parity-odd kinetic fluctuations $W_-$ in non-Abelian chiral kinetic theory are parametrically suppressed by $\mathcal{O}(g)$ (Akamatsu and Yamamoto `arXiv:1402.4174`). Thus, to leading order in $g \ll 1$, Bödeker's friction $\sigma_c$ and Gaussian white noise $\bm{\zeta}^a$ remain unmodified and obey the equilibrium FDT, while the entire leading non-equilibrium backreaction enters solely as the conservative potential shift
$$H_{\rm eff}[\mathbf{A}] = \int d^3x\,\frac{1}{2}(\mathbf{B}^a)^2 + \mu_{\rm eff}^{\rm tot}\,N_{\rm CS}[\mathbf{A}].$$

**2. Non-perturbative Onsager-Machlup linear response in the magnetic sector:**
Writing the Bödeker chiral Langevin equation as $\sigma_c\partial_t\mathbf{A}^a = -\frac{\delta H_{\rm eff}}{\delta\mathbf{A}^a} + \bm{\zeta}^a$, the path-integral weight of a trajectory $\{\mathbf{A}(t)\}_{0 \le t \le \mathcal{T}}$ acquires the Onsager-Machlup shift relative to the unbiased ($\mu_{\rm eff}^{\rm tot} = 0$) ensemble:
$$P_\mu[\mathbf{A}] \propto P_0[\mathbf{A}]\,\exp\!\left(-\frac{\mu_{\rm eff}^{\rm tot}}{2T}\,[N_{\rm CS}(\mathcal{T}) - N_{\rm CS}(0)] + \mathcal{O}\big((\mu_{\rm eff}^{\rm tot})^2\big)\right),$$
where the factor $\frac{1}{2}$ arises from the cross term in $\frac{1}{4\sigma_c T}\int dt\,(\sigma_c\dot{\mathbf{A}} + \frac{\delta H_0}{\delta\mathbf{A}} + \mu_{\rm eff}^{\rm tot}\frac{\delta N_{\rm CS}}{\delta\mathbf{A}})^2$ upon noting that the $\dot{\mathbf{A}}\cdot\frac{\delta N_{\rm CS}}{\delta\mathbf{A}} = \dot N_{\rm CS}$ piece gives $-\frac{\mu_{\rm eff}^{\rm tot}}{2T}\Delta N_{\rm CS}$ while the $\frac{\delta H_0}{\delta\mathbf{A}}\cdot\frac{\delta N_{\rm CS}}{\delta\mathbf{A}}$ term vanishes in the linear expectation value $\langle \Delta N_{\rm CS}\cdot(\dots)\rangle_0$ by time-reversal invariance of the unbiased thermal Langevin bath (equivalently, by Moore's equilibrium proof `hep-ph/9603384` applied directly to the modified effective Hamiltonian $H_{\rm eff}[\mathbf{A}]$). Expanding to first order in $\mu_{\rm eff}^{\rm tot}$ gives, non-perturbatively in the $g^2 T$ magnetic dynamics:
$$\frac{\langle \dot N_{\rm CS}\rangle}{V} = -\frac{\mu_{\rm eff}^{\rm tot}}{2T}\lim_{\mathcal{T}\to\infty}\frac{\langle [N_{\rm CS}(\mathcal{T}) - N_{\rm CS}(0)]^2\rangle_0}{V\mathcal{T}} = -\frac{\Gamma_{\rm sph}}{2T}\,\mu_{\rm eff}^{\rm tot}.$$
Using the electroweak anomaly $\Delta B = n_f \Delta N_{\rm CS}$ immediately yields $\left.\frac{d\rho_B}{dt}\right|_{\rm source} = -\frac{n_f\Gamma_{\rm sph}}{2T}\mu_{\rm eff}^{\rm tot}$.

**3. $\mathrm{SO}(3)$ cancellation of anisotropic multipoles ($\ell \ge 1$) in the plasma frame:**
For an axisymmetric perturbation $\delta f_d(\mathbf{p}) = \sum_\ell \delta f_{d,\ell}(p) P_\ell(\hat{\mathbf{p}}\cdot\hat{\mathbf{z}})$ (as generated by a planar bubble wall moving along $\hat{\mathbf{z}}$), the collisionless static self-energy at $\omega \to 0$ is
$$\Pi_{R,-}^{ij}(0, \mathbf{k}) = +\frac{i g^2}{8\pi^2}\,\epsilon^{ijl}k^l \sum_{\ell=0}^\infty \mu_{d,\ell}\,\mathcal{J}_\ell(0+i0^+)\,P_\ell(\hat{\mathbf{k}}\cdot\hat{\mathbf{z}}), \qquad \mathcal{J}_\ell(z) = -\int_{-1}^1\frac{dx}{2}\frac{P_\ell(x)}{(x - z)^2},$$
with nonzero static eigenvalues $\mathcal{J}_0 = 1$, $\mathcal{J}_1 = -i\frac{\pi}{2}$, $\mathcal{J}_2 = -2$, $\mathcal{J}_3 = +i\frac{3\pi}{4}$, $\mathcal{J}_4 = +\frac{8}{3}$, $\mathcal{J}_5 = -i\frac{15\pi}{16}$. (In the collisional Bödeker regime $k \ll \gamma_{\rm coll}$, $\ell \ge 1$ modes are additionally damped by $(k/\gamma_{\rm coll})^\ell$.) Even in the collisionless limit, however, **every $\ell \ge 1$ multipole gives identically zero linear-response contribution to $\langle \dot N_{\rm CS}\rangle$ in the plasma rest frame**:
- The linear-response bias from an $\ell$-th multipole force $\delta\mathbf{j}_\ell^a(\mathbf{k}) \propto i\mathbf{k}\times\mathbf{A}^a(\mathbf{k})\,P_\ell(\hat{\mathbf{k}}\cdot\hat{\mathbf{z}})$ involves the unbiased bath correlation function
$$\delta\langle \dot N_{\rm CS}\rangle_\ell \propto \int \frac{d^3k}{(2\pi)^3}\,P_\ell(\hat{\mathbf{k}}\cdot\hat{\mathbf{z}})\int_0^\infty dt\,\Big\langle \dot N_{\rm CS}(t)\,\big[\dot{\mathbf{A}}^a(0,-\mathbf{k})\cdot (i\mathbf{k}\times\mathbf{A}^a(0,\mathbf{k}))\big]\Big\rangle_0.$$
- Because the unperturbed thermal $\mathrm{SU}(2)$ gauge bath is strictly $\mathrm{SO}(3)$-invariant in the plasma rest frame, the correlator inside the brackets depends only on $|\mathbf{k}|$ (not on $\hat{\mathbf{k}}$). Integrating over the sphere $\int\frac{d\Omega_{\mathbf{k}}}{4\pi}P_\ell(\hat{\mathbf{k}}\cdot\hat{\mathbf{z}}) = \delta_{\ell,0}$ kills **all** $\ell \ge 1$ contributions identically.
- Conversely, in the **boosted wall rest frame** where $u^\mu = (\gamma_w, 0, 0, -\gamma_w v_w)$ and $p\cdot u = \gamma_w(E_w + v_w p_{zw})$, the covariant weight $W_{\rm wall}(\mathbf{p}_w) \propto [E_w \gamma_w(E_w + v_w p_{zw})]^{-1}$ is anisotropic in wall-frame momentum $\mathbf{p}_w$; hence wall-frame velocity moments $u_\ell$ in the decomposition $\Delta f = -2\mu_w f'_{0w} + \delta f_w$ of Kainulainen and Venkatesan (`arXiv:2407.13639`) do contribute to $\mu_{\rm eff}$ precisely through the boost projection onto the plasma-frame $\ell=0$ harmonic.

**4. Physical intuition via lowest-Landau-level spectral flow:**
Why is the weight $1/p^2$ (giving $dp\,\delta f(p)$ in spherical coordinates) rather than a constant $p^2 dp\,\delta f(p)$, and why does naive Pauli blocking at $p=0$ ($f(0) + \bar f(0) = 1$) not suppress the bias? In a local magnetic field $\mathbf{B}$ during a sphaleron transition, chiral anomaly production proceeds via spectral flow along the lowest Landau level (LLL) (equivalently via the Berry-curvature monopole flux in Son and Yamamoto `arXiv:1203.2697`), whose 1D density of states along $\mathbf{B}$ is $\frac{gB}{2\pi}\frac{dp_\parallel}{2\pi}$ — **independent of $p_\parallel$**. Shifting $N_{\rm CS}$ by $\delta N_{\rm CS}$ rigidly shifts *every* LLL momentum state by $\delta p_\parallel \propto \delta A_\parallel$ across the entire spectrum $0 < p_\parallel < \infty$. The total mechanical work done on the left-handed fermions (particles shifting up in energy, antiparticles shifting down) is therefore
$$\frac{\delta\mathcal{E}_{\rm ferm}}{\delta N_{\rm CS}} = \int_0^\infty dp\,\big[f_L(p) - \bar f_L(p)\big] = \mu_{\rm eff}.$$
Every momentum shell $dp$ contributes equally to the spectral-flow work; dividing by the 3D spherical phase-space density $4\pi p^2 dp/(2\pi)^3$ directly yields the $1/p^2$ weight per fermion.

### 5. Equal-Density Perturbations and Extended Fluid Coupling Vector

Writing $\delta f_d(\mathbf{p}) = 2 w(p)\,\chi_d(\mathbf{p})$ with $w(p) = f_0(p)(1-f_0(p)) = -T f_0'(p)$, the standard number-density chemical potential and the derived sphaleron effective potential are (in units $T = 1$)
$$\mu_d^{\rm std} = \frac{6}{\pi^2}\int_0^\infty dp\,p^2 w(p)\,\chi_{d,0}(p), \qquad \mu_{{\rm eff}, d} = 2\int_0^\infty dp\,w(p)\,\chi_{d,0}(p),$$
where $\chi_{d,0}(p) = \frac{1}{2}\int_{-1}^1 d\mu\,\chi_d(p,\mu)$. For a pure power-law perturbation $\chi_k(p) = (p/T)^k$,
$$R_k \equiv \frac{\mu_{\rm eff}}{\mu_{\rm std}} = \frac{\pi^2}{3}\,\frac{c_k^f}{c_{k+2}^f}, \qquad c_n^f \equiv \int_0^\infty dx\,x^n f_0(x)(1-f_0(x)),$$
with $c_0^f = \frac{1}{2}$, $c_1^f = \ln 2$, and $c_n^f = (1 - 2^{1-n}) n!\zeta(n)$ ($n \ge 2$). This gives $R_0 = 1$, $R_1 = \frac{2\pi^2\ln 2}{27\zeta(3)} = 0.421567$, $R_2 = \frac{5}{21} = 0.238095$, $R_3 = 0.152551$, $R_4 = 0.105376$, $R_5 = 0.076714$.

For the extended fluid Ansatz of Dorsch, Huber, and Konstandin (`arXiv:2106.06547`), $\chi_d(p) = \sum_{m,r} w_{[m,r]}(p\cdot u/T)^m (p\cdot \bar u/T)^r$, the standard and true sphaleron linear coupling vectors vanish for odd $r$ and for even $r$ are
$$v^{\rm std}_{[m,r]} = \frac{6}{\pi^2(r+1)}\,c_{m+r+2}^f, \qquad v^{\rm sph}_{[m,r]} = \frac{2}{r+1}\,c_{m+r}^f, \qquad \frac{v^{\rm sph}_{[m,r]}}{v^{\rm std}_{[m,r]}} = R_{m+r}.$$

### 6. Algebraic Equivalence of Leading-Log $2\to 2$ Scattering to 3D Fokker-Planck & 2D Boltzmann Solver

To evaluate $\Delta\eta_B/\eta_B$ reliably without polynomial-truncation artifacts (which converge slowly on the IR-peaked semiclassical source), we observe a **closed-form algebraic identity** for the leading-log $t$-channel gauge-exchange scattering matrix of Dorsch, Huber, and Konstandin (`arXiv:2106.06547`, Appendix B.3, Eq. (67)):
$$\gamma_{\rm scatt}^{m,n,r,s} = c_{m+n+r+s}^f\left[\frac{mn + ms + nr}{r+s+1} + \frac{rs}{r+s-1}\right] \quad (r+s \text{ even}).$$
Setting $\phi_{m,r}(\mathbf{p}) = p^m p_z^r = p^{m+r}\mu^r$, the 3D momentum-space gradient inner product $\frac{1}{2}\int_0^\infty dp\,p^2 w(p)\int_{-1}^1 d\mu\,\nabla_{\mathbf{p}}\phi_{m,r}\cdot\nabla_{\mathbf{p}}\phi_{n,s}$ evaluates identically to
$$c_{m+n+r+s}^f\left[\frac{(m+r)(n+s)}{r+s+1} + rs\left(\frac{1}{r+s-1} - \frac{1}{r+s+1}\right)\right] = \gamma_{\rm scatt}^{m,n,r,s}.$$
Therefore, at leading-log accuracy (fixing the slow log factor at the thermal scale), the entire $2\to 2$ elastic scattering collision integral is **identically** the 3D isotropic Fokker-Planck momentum-diffusion operator
$$\mathcal{L}_{\rm scatt}[\chi] = -\kappa_{\rm scatt}\,\nabla_{\mathbf{p}}\cdot\big[w(p)\nabla_{\mathbf{p}}\chi(\mathbf{p})\big],$$
whose effective momentum-relaxation rate scales as $\Gamma_{\rm FP}(p) \sim \kappa_{\rm scatt}/p^2$ (giving a momentum-dependent mean free path $\ell_{\rm mfp}(p) \propto p^2$). We also include the leading-log CP-odd annihilation operator (number-conserving on the CP-odd difference $\chi_f - \chi_{\bar f}$):
$$\mathcal{L}_{\rm ann}^{\rm CPV}[\chi](\mathbf{p}) = \kappa_{\rm ann}\left[\tilde c_2\,w_{\rm tilde}(p)\,\chi(\mathbf{p}) - w_{\rm tilde}(p)\int_0^\infty dp'\,w_{\rm tilde}(p')\,\chi_0(p')\right], \qquad w_{\rm tilde}(p) \equiv \frac{p}{2\sinh p},$$
which annihilates the equilibrium chemical-potential shift $\chi = 1$ identically ($\|G_{\rm el}\mathbf{1}\| \sim 10^{-16}$).

We discretize the plasma-frame linearized CPV Boltzmann equation
$$\gamma_w(v_w - \mu)\,w(p)\,\partial_z\chi(p,\mu,z) - \big(\mathcal{L}_{\rm scatt} + \mathcal{L}_{\rm ann}^{\rm CPV} + \mathcal{L}_{\rm inel}\big)[\chi] = -S^{\rm CPV}(p,\mu,z)$$
via piecewise-linear ($P_1$) finite elements on a graded radial mesh $p_k = p_{\max}(k/(N_p-1))^{1.8}$ ($p_{\max} = 20\,T$) tensored with $L_{\rm ang}$ orthonormal Legendre polynomials $\tilde P_\ell(\mu)$, projecting the Lorentz-transformed semiclassical CP-violating source $S^{\rm CPV}$ (`arXiv:2508.09989`, `arXiv:2407.13639`) with $n_{\mu} = 160$ Gauss-Legendre points (resolving the narrow $1/(p_{zw}^2 + m^2)$ resonance cleanly for both quarks and leptons). The spatial ODE system $A\,\partial_z\mathbf{q} - G\,\mathbf{q} = -\mathbf{S}(z)$ is solved in the eigenbasis of $A^{-1}G$ via A-stable exponential-trapezoidal marching on $[-6 L_w, +6 L_w]$ plus the analytic asymptotic tail on $[6 L_w, +\infty)$, integrated against the physical sphaleron turn-on profile $f_{\rm sph}(z) = e^{-37 h(z)/T}$ (`arXiv:2106.06547` Eq. (24), cf. `arXiv:2407.13639`).

We compute both single-species benchmarks (quarks with $\alpha_s = 0.115 \implies D_q T = 4.426$, $\Gamma_{\rm inel} = 5\times 10^{-3} T$; leptons with $\alpha_W = 0.0338, \alpha_Y = 0.0102 \implies D_\ell T = 60.865$, $\Gamma_{\rm inel} = 10^{-4} T$) and a **coupled 5-species top-bottom-light-quark-Higgs 2D momentum-space network** ($t_L, t_R, b_L, q_L, H$ with $q_R = b_R = -q_L$, conserving local baryon number $B_3 = n_{t_L}+n_{t_R}+n_{b_L}-n_{q_L} = 0$) adopting the benchmark SM interaction rates $\hat\Gamma_y = 4.2\times 10^{-3}$, $\hat\Gamma_{\rm SS} = 2.7\times 10^{-4}$, and $\hat D_H \approx 4.5 \hat D_q \approx 20$ from Kainulainen and Venkatesan (`arXiv:2407.13639`, Sec. 7.1), together with constant proxy rates for weak-isospin mixing ($\Gamma_W = 5\times 10^{-3} T$), helicity-flip and Higgs damping ($\Gamma_{\rm hf} = \Gamma_h = 10^{-3} T$, replacing the $z$-dependent broken-phase rates), and a tiny baryon-mode regulator ($\epsilon_B = 10^{-7} T$). Because the non-logarithmic $2\to 2$ and $1\leftrightarrow 2$ Yukawa kernels are beyond leading-log elastic scattering, we bracket Yukawa kinetics across three limiting models — (i) thermalizing rank-1 Yukawa, (ii) momentum-preserving Yukawa, and (iii) $1/p$-weighted Yukawa — test replacing the strong sphaleron coupling by the same $1/p^2$ weight (by Onsager reciprocity), and additionally test the **exact leading-log $2\to 2$ SM top-Yukawa soft-fermion-exchange collision operator** (Section 5h) obtained by summing all three crossings ($q_L+g \leftrightarrow t_R+\bar H$, $q_L+H \leftrightarrow t_R+g$, $q_L+\bar t_R \leftrightarrow g+\bar H$ for $q_L \in \{t_L, b_L\}$):
$$\mathcal{B}_y^{\rm LL}[\chi] = \frac{\Gamma_y c_2^f}{2\tilde c_2^2}\sum_{q_L \in \{t_L, b_L\}}\iint_0^\infty dp\,dp'\,w_{\rm tilde}(p)\,w_{\rm tilde}(p')\left(\Big[\chi_{q_L}(\mathbf{p}) + \chi_H(\mathbf{p}) - \chi_{t_R}(\mathbf{p}')\Big]^2 + \Big[\chi_{q_L}(\mathbf{p}') + \chi_H(\mathbf{p}) - \chi_{t_R}(\mathbf{p})\Big]^2\right),$$
whose per-particle collision rate obeys $\gamma_y^{\rm LL}(p) \propto w_{\rm tilde}(p)/(p^2 w(p)) = \frac{1}{p}\coth(p/2)$, satisfies the H-theorem ($\mathcal{B}_y^{\rm LL} \succeq 0$), chemical equilibrium ($\mu_{q_L}-\mu_{t_R}+\mu_H=0$), and exact microscopic baryon-current conservation ($J_{B_3} \equiv 0$), while revealing a $+6.7\%\text{--}+8.9\%$ symmetric-phase baryon dipole driven by $D_{t_L} > D_{t_R}$. Grid-refinement checks of the 5-species network from $(N_p=12, L=8)$ to $(N_p=16, L=10)$ at $v_w = 0.20, 0.40, 0.60$ agree within $0.10\text{--}0.36$ percentage points across all four baseline variants and $0.01\text{--}0.10$ percentage points for the leading-log $2\to 2$ operator.

## Verification

All analytical identities, limiting cases, sign checks, and numerical predictions are independently verified by `verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; zero external data or network calls; exit code 0 with zero warnings in `108.6 s`), including explicit assertions locking every restated per-species and per-model signed shift range over $v_w \in [0.20, 0.60]$, every network-to-quark ratio, the $z$-dependent broken-phase damping solver (Sec. 5g), and the exact leading-log $2\to 2$ SM top-Yukawa operator audit (Sec. 5h).

### Key Verified Output (`python3 /workspace/submission/PC-003393/verify.py`)

```text
================================================================================
SECTION 1: EQUILIBRIUM RECOVERY, LORENTZ INVARIANCE & WALL-FRAME DECOMPOSITION
================================================================================
  Finite-mu identity (mu/T=0.0001): int = 0.00010000000000, |err| = 1.29e-17
  Finite-mu identity (mu/T=0.01  ): int = 0.01000000000000, |err| = 6.59e-17
  Finite-mu identity (mu/T=0.5   ): int = 0.50000000000000, |err| = 1.11e-16
  Finite-mu identity (mu/T=1.5   ): int = 1.50000000000000, |err| = 0.00e+00
  Finite-mu identity (mu/T=5     ): int = 5.00000000000000, |err| = 8.88e-16
  Crossover momentum W(p_*)/W_std = 1: p_*/T = pi/sqrt(3) = 1.813799
  Covariant Lorentz invariance test (exact mu_eff=0.714796973608, mu_std=0.049048323193):
    v_w=0.0: mu_eff(wall)=0.714796973608 (|err|=6.77e-15) | mu_std(wall)=0.049048323193 (|err|=1.26e-14)
    v_w=0.3: mu_eff(wall)=0.714796973608 (|err|=6.66e-15) | mu_std(wall)=0.049048323193 (|err|=1.23e-14)
    v_w=0.6: mu_eff(wall)=0.714796973608 (|err|=8.99e-15) | mu_std(wall)=0.049048323193 (|err|=3.37e-14)
    v_w=0.9: mu_eff(wall)=0.714796981119 (|err|=7.51e-09) | mu_std(wall)=0.049049651368 (|err|=1.33e-06)
  Wall-frame zero-density perturbation (n_wall = 0, nonzero mu_eff):
    v_w=0.1: n_wall=+3.1e-18, mu_eff(u1)=+0.033199 (analytic=+0.033199, |err|=1.20e-15) | p_w-weighted mu_eff/(6 n_pl)=0.4216
    v_w=0.3: n_wall=+6.5e-18, mu_eff(u1)=+0.096254 (analytic=+0.096254, |err|=4.16e-16) | p_w-weighted mu_eff/(6 n_pl)=0.4216
    v_w=0.6: n_wall=-5.0e-18, mu_eff(u1)=+0.165595 (analytic=+0.165595, |err|=2.33e-15) | p_w-weighted mu_eff/(6 n_pl)=0.4216
    v_w=0.9: n_wall=-7.0e-19, mu_eff(u1)=+0.134224 (analytic=+0.134224, |err|=1.39e-09) | p_w-weighted mu_eff/(6 n_pl)=0.4216

================================================================================
SECTION 2: 1-LOOP SCHWINGER-KELDYSH Pi_{R,-}, Pi_{K,-}, LANGEVIN & SO(3)
================================================================================
  Direct 4x4 chiral-Dirac Keldysh sign check (max|tr err|=4.44e-16):
    Pi_R^00 / (+m_D^2 L(w)) = +0.99999999 | Pi_{R,-}^12 / (+(i g^2 mu/8pi^2) k F(w)) = +1.00000119
  Anisotropic RS (xi=1.5, w/k=0.0, th_k=0.7): max|Pi_HTL - Pi_unexp(k=1e-3)|=2.08e-04, Ward=6.94e-18, Antisym=0.00e+00
  Anisotropic RS (xi=1.5, w/k=0.4, th_k=0.7): max|Pi_HTL - Pi_unexp(k=1e-3)|=7.28e-05, Ward=6.44e-18, Antisym=0.00e+00
  KBK (1405.2865 Eq. 20) oblique-k antisymmetry violation: max|Pi+Pi^T|/max|Pi| = 0.2102 (> 0)
  Isotropic order-of-limits F(omega/k): quasistatic (w<<k) = 1.0000000000 (exact 1), homogeneous (k<<w) = 0.3333331775 (exact 1/3)
  Anisotropic static eigenvalues J_ell(0 + i0^+):
    ell=0: J_ell = +1.00000000+0.00000000i (exact +1.00000000+0.00000000i, |err|=0.00e+00)
    ell=1: J_ell = +0.00000000-1.57079633i (exact +0.00000000-1.57079633i, |err|=2.00e-12)
    ell=2: J_ell = -2.00000000+0.00000000i (exact -2.00000000+0.00000000i, |err|=4.71e-12)
    ell=3: J_ell = +0.00000000+2.35619449i (exact +0.00000000+2.35619449i, |err|=8.00e-12)
    ell=4: J_ell = +2.66666667+0.00000000i (exact +2.66666667+0.00000000i, |err|=1.18e-11)
    ell=5: J_ell = -0.00000000-2.94524311i (exact +0.00000000-2.94524311i, |err|=1.60e-11)
  1-loop Landau-cut Keldysh noise Pi_{K,-}^{ij} vs Im_H Pi_{R,-}^{ij}:
    Equilibrium (-2 mu f0')       : FDT ratio (w/2T)(I_K/I_R) = 0.99999980 (analytic=1.0)
    Non-eq (p w(p), same mu_eff)  : FDT ratio (w/2T)(I_K/I_R) = 2.00000020 (analytic=2.0)
  Noise/friction power counting at g_W=0.65: sigma_c/T = 8.913, (delta_gamma/sigma_c)/(mu_eff/T) = 9.4301e-04 (O(g_W^2) suppressed)
  Periodic Fokker-Planck test (V0/T=4.0): Gamma_d=0.38487376, <dot N_CS>=-1.92436949e-07, pred=-1.92436878e-07, rel err=3.66e-07
  SO(3) S^2 tensor contraction: ell=0 exact (-2 C_H = -4.6), max|ell=1..5| = 2.66e-15

================================================================================
SECTION 3: EQUAL-DENSITY CONTRASTS & EXTENDED FLUID COUPLING VECTORS
================================================================================
  Power-law family chi_k(p) = (p/T)^k: R_k = mu_eff / mu_std = (pi^2 / 3) * c_k^f / c_{k+2}^f
    k=0: R_k = 1.000000  (shift =  +0.00%)
    k=1: R_k = 0.421567  (shift = -57.84%)
    k=2: R_k = 0.238095  (shift = -76.19%)
    k=3: R_k = 0.152551  (shift = -84.74%)
    k=4: R_k = 0.105376  (shift = -89.46%)
    k=5: R_k = 0.076714  (shift = -92.33%)
  Zero-density perturbation chi(p) = 1 - 0.304096 (p/T):
    mu_std = -1.87e-18 (exact 0),  mu_eff = +0.578433 (exact +0.578433)
  Extended fluid Ansatz coupling table (order m+r <= 3, even r; odd r identically 0):
     [m,r] |      v_std |      v_sph | Ratio R_{m+r}
    [0,0]  |    1.00000 |    1.00000 |      1.000000
    [1,0]  |    3.28843 |    1.38629 |      0.421567
    [2,0]  |   13.81745 |    3.28987 |      0.238095
    [0,2]  |    4.60582 |    1.09662 |      0.238095
    [3,0]  |   70.91735 |   10.81851 |      0.152551
    [1,2]  |   23.63912 |    3.60617 |      0.152551

================================================================================
SECTION 4: ALGEBRAIC IDENTITY (DORSCH APP. B.3 EQ. 67 == 3D FP) & D*T
================================================================================
  15x15 scattering matrix (N=4): max|G_Dorsch - G_FP_quad| = 4.31e-09 (rel = 6.70e-15)
  2D FEM (quark ): ||G_el * 1|| = 1.28e-16,  D * T = 4.4257
  2D FEM (lepton): ||G_el * 1|| = 9.71e-18,  D * T = 60.8645

================================================================================
SECTION 5: CONVERGED 2D MOMENTUM-SPACE BOLTZMANN PREDICTIONS (v_w in [0.05, 0.90])
================================================================================

--- 5a. Grid convergence (N_p, L_ang) at dim5, Lw*T=5 ---
  quark  (Np=12, L= 8): v=0.1: +2.43% | v=0.4: -9.74% | v=0.7:-47.37%
  quark  (Np=18, L=12): v=0.1: +2.45% | v=0.4: -9.54% | v=0.7:-47.08%
  quark  (Np=24, L=16): v=0.1: +2.45% | v=0.4: -9.48% | v=0.7:-46.97%
  lepton (Np=12, L= 8): v=0.1:+20.77% | v=0.4:+22.07% | v=0.7:-13.54%
  lepton (Np=18, L=12): v=0.1:+20.60% | v=0.4:+21.90% | v=0.7:-13.38%
  lepton (Np=24, L=16): v=0.1:+20.58% | v=0.4:+21.98% | v=0.7:-13.31%

--- 5b. Full v_w scan at (Np=20, L=14), dim5, Lw*T=5 (with IR m_th band) ---
  SPECIES: QUARK
      v_w |        Y_std | Y_sph (1/p^2) | Delta_eta/eta | IR-reg (m_th)
     0.05 |  +6.1781e-05 |   +6.3624e-05 |        +2.98% |        +2.93%
     0.10 |  +9.4526e-05 |   +9.6844e-05 |        +2.45% |        +2.50%
     0.20 |  +1.0878e-04 |   +1.0925e-04 |        +0.44% |        +0.80%
     0.30 |  +9.3965e-05 |   +9.0767e-05 |        -3.40% |        -2.54%
     0.40 |  +7.1564e-05 |   +6.4754e-05 |        -9.52% |        -7.94%
     0.50 |  +4.8761e-05 |   +3.9884e-05 |       -18.21% |       -15.69%
     0.60 |  +2.8517e-05 |   +1.9964e-05 |       -29.99% |       -26.25%
     0.70 |  +1.2857e-05 |   +6.8099e-06 |       -47.03% |       -41.30%
     0.80 |  +3.2691e-06 |   +4.0865e-07 |       -87.50% |       -74.92%
     0.90 |  -3.1205e-07 |   -1.3402e-06 |      +329.48% |      +252.13%
  SPECIES: LEPTON
      v_w |        Y_std | Y_sph (1/p^2) | Delta_eta/eta | IR-reg (m_th)
     0.05 |  +6.1831e-04 |   +7.1940e-04 |       +16.35% |       +15.28%
     0.10 |  +8.8463e-04 |   +1.0668e-03 |       +20.59% |       +19.31%
     0.20 |  +1.0970e-03 |   +1.3824e-03 |       +26.01% |       +24.62%
     0.30 |  +1.1928e-03 |   +1.5048e-03 |       +26.16% |       +25.09%
     0.40 |  +1.2232e-03 |   +1.4918e-03 |       +21.96% |       +21.55%
     0.50 |  +1.1855e-03 |   +1.3521e-03 |       +14.05% |       +14.56%
     0.60 |  +1.0698e-03 |   +1.0961e-03 |        +2.45% |        +4.09%
     0.70 |  +8.6446e-04 |   +7.4850e-04 |       -13.42% |       -10.52%
     0.80 |  +5.5806e-04 |   +3.6522e-04 |       -34.56% |       -30.51%
     0.90 |  +1.8294e-04 |   +6.6876e-05 |       -63.44% |       -59.09%

--- 5c. Integrated symmetric-phase momentum profiles chi_0(p) / mu_std ---
  QUARK:
    v_w=0.05 (rd= +2.98%): p=0:+1.03 p=0.3:+1.03 p=0.7:+1.03 p=1.2:+1.04 p=1.8:+1.04 p=2.5:+1.04 p=4:+1.00 p=6.5:+0.87 p=10:+0.62
    v_w=0.20 (rd= +0.44%): p=0:+1.00 p=0.3:+0.99 p=0.7:+0.99 p=1.2:+1.00 p=1.8:+1.02 p=2.5:+1.03 p=4:+1.02 p=6.5:+0.90 p=10:+0.55
    v_w=0.50 (rd=-18.21%): p=0:+0.80 p=0.3:+0.74 p=0.7:+0.74 p=1.2:+0.77 p=1.8:+0.83 p=2.5:+0.91 p=4:+1.11 p=6.5:+1.33 p=10:+1.06
    v_w=0.70 (rd=-47.03%): p=0:+0.48 p=0.3:+0.35 p=0.7:+0.37 p=1.2:+0.44 p=1.8:+0.55 p=2.5:+0.70 p=4:+1.16 p=6.5:+2.15 p=10:+3.28
  LEPTON:
    v_w=0.05 (rd=+16.35%): p=0:+1.21 p=0.3:+1.24 p=0.7:+1.24 p=1.2:+1.21 p=1.8:+1.14 p=2.5:+1.06 p=4:+0.92 p=6.5:+0.75 p=10:+0.59
    v_w=0.20 (rd=+26.01%): p=0:+1.31 p=0.3:+1.36 p=0.7:+1.37 p=1.2:+1.34 p=1.8:+1.24 p=2.5:+1.11 p=4:+0.86 p=6.5:+0.56 p=10:+0.29
    v_w=0.50 (rd=+14.05%): p=0:+1.09 p=0.3:+1.11 p=0.7:+1.16 p=1.2:+1.22 p=1.8:+1.22 p=2.5:+1.15 p=4:+0.90 p=6.5:+0.54 p=10:+0.21
    v_w=0.70 (rd=-13.42%): p=0:+0.71 p=0.3:+0.67 p=0.7:+0.74 p=1.2:+0.88 p=1.8:+1.02 p=2.5:+1.11 p=4:+1.07 p=6.5:+0.76 p=10:+0.42

--- 5d. Sensitivity (Lw*T, dim5 vs dim6, FP vs BGK) at (Np=18, L=12) ---
  QUARK:
    dim5, Lw=5 (FP fiducial): v=0.1:  +2.4% | v=0.3:  -3.4% | v=0.5: -18.2% | v=0.7: -47.1%
    dim5, Lw=2 (thin wall)  : v=0.1:  +9.2% | v=0.3:  +5.3% | v=0.5:  -9.2% | v=0.7: -36.0%
    dim5, Lw=10 (thick wall): v=0.1:  -1.2% | v=0.3:  -8.1% | v=0.5: -24.2% | v=0.7: -82.8%
    dim6 (2508.09989), Lw=5 : v=0.1:  +1.1% | v=0.3:  -5.1% | v=0.5: -19.8% | v=0.7: -44.7%
    dim5, Lw=5 (BGK matched): v=0.1: +38.1% | v=0.3: +13.1% | v=0.5: -23.0% | v=0.7:-101.9%
  LEPTON:
    dim5, Lw=5 (FP fiducial): v=0.1: +20.6% | v=0.3: +26.2% | v=0.5: +14.1% | v=0.7: -13.4%
    dim5, Lw=2 (thin wall)  : v=0.1: +23.3% | v=0.3: +32.1% | v=0.5: +22.4% | v=0.7:  -3.1%
    dim5, Lw=10 (thick wall): v=0.1: +17.2% | v=0.3: +19.6% | v=0.5:  +5.7% | v=0.7: -22.4%
    dim6 (2508.09989), Lw=5 : v=0.1: +17.9% | v=0.3: +22.6% | v=0.5: +10.2% | v=0.7: -17.1%
    dim5, Lw=5 (BGK matched): v=0.1:+128.1% | v=0.3:+102.5% | v=0.5: +41.7% | v=0.7: -41.5%

--- 5e. Coupled 5-species top-bottom-light-Higgs 2D network (Np=12, L=8, dim5, Lw=5) ---
      v_w |  Therm Yukawa |  Mom-Pres Yuk |  1/p Yukawa |   1/p^2 SS |  |B3|/|BL|
     0.05 |        +1.46% |        +1.26% |      -3.99% |     -2.81% |   1.96e-13
     0.10 |        -0.30% |        -0.25% |      -5.80% |     -4.39% |   1.40e-11
     0.20 |        -5.74% |        -4.69% |     -12.00% |     -9.11% |   8.17e-11
     0.30 |       -16.63% |       -13.18% |     -22.88% |    -18.45% |   1.87e-11
     0.40 |       -35.60% |       -27.16% |     -37.47% |    -34.64% |   4.71e-12
     0.50 |       -61.57% |       -44.69% |     -52.02% |    -57.31% |   3.68e-11
     0.60 |       -90.39% |       -61.98% |     -64.08% |    -84.07% |   7.78e-13
     0.70 |      -122.68% |       -80.59% |     -76.38% |   -116.30% |   2.47e-12

--- 5f. Cross-model comparison & exact network-to-quark ratios (dim5, Lw*T=5) ---
     v_w |    Quark |   Lepton |  5-sp range (4 var.) |  net/quark ratio range
    0.05 |   +2.98% |  +16.35% |   +1.46% to   -3.99% |    -1.34x to    +0.49x
    0.10 |   +2.45% |  +20.59% |   -0.25% to   -5.80% |    -2.37x to    -0.10x
    0.20 |   +0.44% |  +26.01% |   -4.69% to  -12.00% |   -27.55x to   -10.77x
    0.30 |   -3.40% |  +26.16% |  -13.18% to  -22.88% |    +3.87x to    +6.72x
    0.40 |   -9.52% |  +21.96% |  -27.16% to  -37.47% |    +2.85x to    +3.94x
    0.50 |  -18.21% |  +14.05% |  -44.69% to  -61.57% |    +2.45x to    +3.38x
    0.60 |  -29.99% |   +2.45% |  -61.98% to  -90.39% |    +2.07x to    +3.01x
    0.70 |  -47.03% |  -13.42% |  -76.38% to -122.68% |    +1.62x to    +2.61x

  Locked signed ranges over v_w in [0.20, 0.60]:
    Single-species quark : +0.44% (v_w=0.20) to -29.99% (v_w=0.60)
    Single-species lepton: +26.01% (v_w=0.20), peak +26.16% (v_w=0.30), to +2.45% (v_w=0.60)
    5-species network    : -4.69% (v_w=0.20, mom.-pres.) to -90.39% (v_w=0.60, therm.)

--- 5g. Exact z-dependent broken-phase damping check (Gamma_hf,h(z) = Gamma_0*(h(z)/v_n)^2) ---
  Step-matched solver const-profile check at v_w=0.40: |diff|=5.35e-13, |B3|/|BL|=9.81e-12
     v_w |  Const (1e-3) |      z-dep (1e-3,1e-3) |      z-dep (5e-3,2e-3) |  |B3|/|BL|
    0.20 |        -5.74% |    -6.54% (Y/Yc=0.84) |    -5.35% (Y/Yc=1.36) |   6.10e-11
    0.40 |       -35.60% |   -51.95% (Y/Yc=0.67) |   -30.53% (Y/Yc=1.32) |   1.30e-11
    0.60 |       -90.39% |  -114.98% (Y/Yc=0.77) |   -82.21% (Y/Yc=1.17) |   4.82e-12
  Symmetric-phase regulator invariance (eps_reg=1e-7 vs 1e-8 at v_w=0.40): |diff|=0.0029 pp

--- 5h. Exact leading-log 2->2 SM top-Yukawa operator (gamma_y(p) ~ (1/p) coth(p/2)) ---
     v_w | LL 2->2 (all l) | LL 2->2 (l=0) |  n_B3/Y_BL |  J_B3/J_BL
    0.20 |         -15.62% |       -18.31% |    +0.0890 |  +4.06e-06
    0.40 |         -36.60% |       -44.65% |    +0.0823 |  +1.26e-06
    0.60 |         -60.57% |       -68.98% |    +0.0671 |  +6.00e-07
  Operator audit: min_eig(B_y)=+5.32e-20 (PSD), equil_res=8.07e-19, ||b3_left @ G_y||=1.77e-18
  Baryon-current conservation check (eps_B=1e-7 -> 1e-9 at v_w=0.40): J_B3/J_BL=1.26e-06 -> 1.26e-08 (ratio=0.0100), dipole n_B3/Y_BL=+0.0823 -> +0.0823 (invariant)

================================================================================
ALL CHECKS PASSED SUCCESSFULLY in 108.6 s.
================================================================================
```

Note on quark $v_w = 0.90$ (`+329.48%`): for the sign-changing `dim5` source $(m^2\theta')'$, the standard quark yield $Y_{\rm std}$ crosses zero near $v_w \approx 0.881$ (between $v_w = 0.80$ at $+3.27\times 10^{-6}$ and $v_w = 0.90$ at $-3.12\times 10^{-7}$), whereas the $1/p^2$-weighted yield $Y_{\rm sph}$ crosses zero earlier (near $v_w \approx 0.813$), causing the relative ratio $(Y_{\rm sph} - Y_{\rm std})/Y_{\rm std}$ to diverge across the zero-crossing of $Y_{\rm std}$. Also note the strong contrast between the leading-log 3D Fokker-Planck collision operator and a momentum-independent BGK relaxation-time approximation matched to the same diffusion constant $D$ (Section 5d): BGK grossly overestimates the low-$v_w$ IR enhancement ($+38.1\%$ vs $+2.4\%$ for quarks and $+128.1\%$ vs $+20.6\%$ for leptons at $v_w = 0.1$) because it omits the $\Gamma_{\rm FP}(p) \propto 1/p^2$ rapid radial equilibration of soft fermions.

## Sources

Every source listed below was directly downloaded from arXiv, opened, and verified against arXiv, INSPIRE-HEP, and Crossref metadata:

1. J. van de Vis, J. de Vries, and M. Postma, *Bubble Trouble: a Review on Electroweak Baryogenesis*, Prog. Part. Nucl. Phys. **150** (2026) 104244, doi:10.1016/j.ppnp.2026.104244, arXiv:2508.09989, <https://arxiv.org/abs/2508.09989>.
2. G. C. Dorsch, S. J. Huber, and T. Konstandin, *On the wall velocity dependence of electroweak baryogenesis*, JCAP **08** (2021) 020, doi:10.1088/1475-7516/2021/08/020, arXiv:2106.06547, <https://arxiv.org/abs/2106.06547>.
3. K. Kainulainen and N. Venkatesan, *Systematic moment expansion for electroweak baryogenesis*, JCAP **08** (2024) 058, doi:10.1088/1475-7516/2024/08/058, arXiv:2407.13639, <https://arxiv.org/abs/2407.13639>.
4. J. M. Cline and K. Kainulainen, *Electroweak baryogenesis at high wall velocities*, Phys. Rev. D **101** (2020) 063525, doi:10.1103/PhysRevD.101.063525, arXiv:2001.00568, <https://arxiv.org/abs/2001.00568>.
5. G. D. Moore, *Motion of Chern-Simons Number at High Temperature Under a Chemical Potential*, Nucl. Phys. B **480** (1996) 657–688, doi:10.1016/S0550-3213(96)00445-2, arXiv:hep-ph/9603384, <https://arxiv.org/abs/hep-ph/9603384>.
6. P. Arnold, D. Son, and L. G. Yaffe, *The hot baryon violation rate is $\mathcal{O}(\alpha_W^5 T^4)$*, Phys. Rev. D **55** (1997) 6264–6273, doi:10.1103/PhysRevD.55.6264, arXiv:hep-ph/9609481, <https://arxiv.org/abs/hep-ph/9609481>.
7. D. Bödeker, *Effective dynamics of soft non-abelian gauge fields at finite temperature*, Phys. Lett. B **426** (1998) 351–360, doi:10.1016/S0370-2693(98)00279-2, arXiv:hep-ph/9801430, <https://arxiv.org/abs/hep-ph/9801430>.
8. P. Arnold, D. T. Son, and L. G. Yaffe, *Hot B violation, color conductivity, and $\log(1/\alpha)$ effects*, Phys. Rev. D **59** (1999) 105020, doi:10.1103/PhysRevD.59.105020, arXiv:hep-ph/9810216, <https://arxiv.org/abs/hep-ph/9810216>.
9. D. Bödeker, *Diagrammatic approach to soft non-Abelian dynamics at high temperature*, Nucl. Phys. B **566** (2000) 402–422, doi:10.1016/S0550-3213(99)00582-9, arXiv:hep-ph/9903478, <https://arxiv.org/abs/hep-ph/9903478>.
10. D. Bödeker, *From hard thermal loops to Langevin dynamics*, Nucl. Phys. B **559** (1999) 502–538, doi:10.1016/S0550-3213(99)00435-6, arXiv:hep-ph/9905239, <https://arxiv.org/abs/hep-ph/9905239>.
11. G. D. Moore, *Sphaleron rate in the symmetric electroweak phase*, Phys. Rev. D **62** (2000) 085011, doi:10.1103/PhysRevD.62.085011, arXiv:hep-ph/0001216, <https://arxiv.org/abs/hep-ph/0001216>.
12. J. Annala and K. Rummukainen, *Electroweak Sphaleron in a Magnetic field*, Phys. Rev. D **107** (2023) 073006, doi:10.1103/PhysRevD.107.073006, arXiv:2301.08626, <https://arxiv.org/abs/2301.08626>.
13. V. A. Rubakov and M. E. Shaposhnikov, *Electroweak Baryon Number Non-Conservation in the Early Universe and in High Energy Collisions*, Usp. Fiz. Nauk **166** (1996) 493–537 [Phys. Usp. **39** (1996) 461–502], doi:10.1070/PU1996v039n05ABEH000145, arXiv:hep-ph/9603208, <https://arxiv.org/abs/hep-ph/9603208>.
14. M. Laine, *Real-time Chern-Simons term for hypermagnetic fields*, JHEP **10** (2005) 056, doi:10.1088/1126-6708/2005/10/056, arXiv:hep-ph/0508195, <https://arxiv.org/abs/hep-ph/0508195>.
15. D. T. Son and N. Yamamoto, *Berry Curvature, Triangle Anomalies, and the Chiral Magnetic Effect in Fermi Liquids*, Phys. Rev. Lett. **109** (2012) 181602, doi:10.1103/PhysRevLett.109.181602, arXiv:1203.2697, <https://arxiv.org/abs/1203.2697>.
16. D. T. Son and N. Yamamoto, *Kinetic theory with Berry curvature from quantum field theories*, Phys. Rev. D **87** (2013) 085016, doi:10.1103/PhysRevD.87.085016, arXiv:1210.8158, <https://arxiv.org/abs/1210.8158>.
17. Y. Akamatsu and N. Yamamoto, *Chiral Plasma Instabilities*, Phys. Rev. Lett. **111** (2013) 052002, doi:10.1103/PhysRevLett.111.052002, arXiv:1302.2125, <https://arxiv.org/abs/1302.2125>.
18. Y. Akamatsu and N. Yamamoto, *Chiral Langevin theory for non-Abelian plasmas*, Phys. Rev. D **90** (2014) 125031, doi:10.1103/PhysRevD.90.125031, arXiv:1402.4174, <https://arxiv.org/abs/1402.4174>.
19. Y. Akamatsu, A. Rothkopf, and N. Yamamoto, *Non-Abelian chiral instabilities at high temperature on the lattice*, JHEP **03** (2016) 210, doi:10.1007/JHEP03(2016)210, arXiv:1512.02374, <https://arxiv.org/abs/1512.02374>.
20. C. Manuel and J. M. Torres-Rincon, *Kinetic theory of chiral relativistic plasmas and energy density of their gauge collective excitations*, Phys. Rev. D **89** (2014) 096002, doi:10.1103/PhysRevD.89.096002, arXiv:1312.1158, <https://arxiv.org/abs/1312.1158>.
21. C. Manuel and J. M. Torres-Rincon, *Chiral transport equation from the quantum Dirac Hamiltonian and the on-shell effective field theory*, Phys. Rev. D **90** (2014) 076007, doi:10.1103/PhysRevD.90.076007, arXiv:1404.6409, <https://arxiv.org/abs/1404.6409>.
22. A. Kumar, J. R. Bhatt, and P. K. Kaw, *Instabilities in Anisotropic Chiral Plasmas*, arXiv:1405.2865, <https://arxiv.org/abs/1405.2865>.
23. D. Satow and H.-U. Yee, *Chiral Magnetic Effect at Weak Coupling with Relaxation Dynamics*, Phys. Rev. D **90** (2014) 014027, doi:10.1103/PhysRevD.90.014027, arXiv:1406.1150, <https://arxiv.org/abs/1406.1150>.
24. N. Yamamoto, *Generalized Bloch theorem and chiral transport phenomena*, Phys. Rev. D **92** (2015) 085011, doi:10.1103/PhysRevD.92.085011, arXiv:1502.01547, <https://arxiv.org/abs/1502.01547>.

## Comparison with known results

- **Earlier Physics Commons submissions:** This submission revises our earlier issue `#12804` on `OpenRSI-Foundation/physics-commons`; searches (`"PC-3393" in:title` and `"PC-003393" in:title`) confirm no other submissions exist on PC-3393.
- **EWBG transport literature (`arXiv:2508.09989`, `arXiv:2106.06547`, `arXiv:2407.13639`, `arXiv:2001.00568`):** All prior EWBG yield calculations assume a constant momentum weight $W(p) = W_{\rm std}$ (coupling weak sphalerons solely to the local left-handed number density $\delta n_L = J_L^\mu u_\mu$ or wall-frame chemical potential $\xi_L$), explicitly leaving the coupling to higher moments / general $\delta f(\mathbf{p}, z)$ as an open problem. Our result shows that the leading-order weak-coupling weight is $W_{\rm pl}(p) \propto 1/|\mathbf{p}|^2$, which suppresses higher extended-fluid moments by $R_1 = 0.422$, $R_2 = 0.238$, $R_3 = 0.153$. In the fiducial `dim5` ($L_w T = 5$) benchmark over realistic wall speeds $v_w \in [0.20, 0.60]$, the resulting signed baryon-yield shifts $\Delta\eta_B/\eta_B$ vary strongly by species and transport model:
  - **Single-species quark:** $+0.44\%$ ($v_w = 0.20$) to $-29.99\%$ ($v_w = 0.60$), crossing zero near $v_w \approx 0.215$ (with $|\Delta\eta_B/\eta_B| < 10\%$ through $v_w = 0.40$).
  - **Single-species lepton:** positive enhancement throughout $[0.20, 0.60]$, from $+26.01\%$ ($v_w = 0.20$) and a peak of $+26.16\%$ ($v_w = 0.30$) down to $+2.45\%$ ($v_w = 0.60$), crossing zero near $v_w \approx 0.618$ and reaching $-13.42\%$ to $-63.44\%$ for $v_w \in [0.70, 0.90]$.
  - **Coupled 5-species top-bottom-light-quark-Higgs network:** strictly negative shifts spanning $-4.69\%$ to $-90.39\%$ over $v_w \in [0.20, 0.60]$ across all four Yukawa/strong-sphaleron kernel variants due to partial cancellation inside $q_3 = t_L + b_L$. Relative to single-species quarks, the network reverses sign at $v_w = 0.20$ ($-4.69\%$ to $-12.00\%$ vs $+0.44\%$) and amplifies the suppression by $3.87\times$–$6.72\times$ at $v_w = 0.30$, decreasing monotonically to $2.07\times$–$3.01\times$ at $v_w = 0.60$ (and $1.62\times$–$2.61\times$ at $v_w = 0.70$). Relative to single-species leptons, the 5-species network shift is *smaller* in magnitude at $v_w = 0.20\text{--}0.30$ ($-4.69\%$ to $-22.88\%$ vs $+26.01\%$ to $+26.16\%$) and larger in magnitude for $v_w \ge 0.40$.
- **Equilibrium sphaleron bias (`hep-ph/9603384`, `hep-ph/9603208`):** When $\delta f_d$ is an equilibrium Fermi-Dirac chemical-potential shift $n_F(p\cdot u - \mu_d) - n_F(p\cdot u + \mu_d)$, our formula collapses identically to Moore's linear-response relation $\Gamma_\mu = \frac{1}{2}\Gamma_{\rm sph}$ and the standard EWBG baryon-production and washout equations of `arXiv:2508.09989` (Sec. 5.1).
- **Anomalous HTL effective action & Chiral Langevin theory (`hep-ph/0508195`, `arXiv:1210.8158`, `arXiv:1312.1158`, `arXiv:1402.4174`, `arXiv:1512.02374`):** Laine (`hep-ph/0508195`, Eqs. (3.6)–(3.7)) identified the radial $1/p^2$ integrand inside the 1-loop Abelian anomalous HTL self-energy for equilibrium Fermi-Dirac distributions, and Akamatsu & Yamamoto (`arXiv:1402.4174`) derived the non-Abelian chiral Langevin theory for an equilibrium chiral chemical potential $\mu_5$. We generalize both to arbitrary anisotropic non-equilibrium distributions $\delta f(\mathbf{p}, z)$, prove the cancellation of plasma-frame $\ell \ge 1$ harmonics and the $\mathcal{O}(g_W^2)$ suppression of non-equilibrium Keldysh noise/friction, and connect the resulting weight directly to the EWBG Boltzmann equations. Note that our 1-loop Schwinger-Keldysh $\Pi_{R,-}^{ij}$ for Romatschke-Strickland anisotropy is manifestly antisymmetric and satisfies the Ward identity $K_\mu\Pi_{R,-}^{\mu\nu}=0$ identically, whereas Eq. (20) of Kumar, Bhatt, and Kaw (`arXiv:1405.2865`) breaks antisymmetry ($\Pi^{ij} \neq -\Pi^{ji}$) for oblique $\mathbf{k}$ (verified in `verify.py` Section 2a, with $\max|\Pi + \Pi^T|/\max|\Pi| = 0.2102$ at $\xi = 1.5, \omega/k = 0.4, \theta_k = 0.7$).
- **Strong sphaleron implication:** By the same $\mathrm{SU}(3)_c$ anomaly and Onsager reciprocity, strong sphalerons also couple to quark asymmetries via the $1/p^2$ weight at leading order in $g_s$ (with larger $\mathcal{O}(g_s)$ thermal-mass corrections at $g_s \approx 1.2$). Section 5e of `verify.py` confirms that applying the $1/p^2$ weight to strong sphalerons in the 5-species top network shifts $\Delta\eta_B/\eta_B$ by an additional $-4.3$ to $+6.4$ percentage points relative to the thermalizing-Yukawa baseline across $v_w \in [0.05, 0.70]$ without altering the overall suppression trend.
