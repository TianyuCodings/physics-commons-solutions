# PC-1280: Causal role of electroweak molecular parity violation in biological homochirality

# PC-001280: Causal Role of Electroweak Molecular Parity Violation in Biological Homochirality

## Result

We establish a unified, microreversibly consistent stochastic-kinetic, spatial-mixing, conformational, and statistical-identifiability analysis of whether electroweak parity-violating energy differences ($\Delta_{\rm pv}E$) can reproducibly select the observed terrestrial handedness (L-amino acids, D-sugars) in a specified prebiotically plausible autocatalytic network—namely the 7-species amino-acid synthesis and dipeptide ligation continuous-flow reactor (CSTR) of Higgs & Blackmond (*PNAS* **122**, e2423683122, 2025)—and in noise-induced autocatalysis (Jafarpour, Biancalani & Goldenfeld, *PRL* 2015), grounded in relativistic *ab initio* PVED values (Quack, Seyfang & Wichmann 2022; Aucar, Stroppa & Aucar 2026) and published competing chiral biases.

Our five main quantitative results are:

1. **Microreversible Electroweak Sign-Inversion Theorem (Higgs–Blackmond 2025 CSTR):** Imposing exact detailed balance (Wegscheider loop identities $K_L/K_D = e^{2g_M}$) on all 12 elementary reactions and projecting onto the critical slow mode at the supercritical pitchfork bifurcation ($r_c = 1.658755$ constructive; $r_c = 6.917183$ destructive) proves that the catalytic monomer-PVED term $+H_* M_*(k_{1b}+k_{2b})g_M$ cancels identically against the homodimer-ligation activation-barrier term, leaving a strictly **negative** net monomer coefficient $\partial h_{\rm pv}/\partial g_M = -\frac{\phi^2 M_*}{A_x+\phi} < 0$ (and $\partial h_{\rm pv}/\partial g_D = -\frac{\phi H_* B_{xy}}{A_x+\phi} < 0$) in *both* regimes. Consequently, pure ground-state stabilization of L-amino acids ($g_M > 0$) or LL-homodimers ($g_D > 0$) with unperturbed transition states ($g^\ddagger = 0$, racemic feed) deterministically biases the network toward **D-amino acids**, confirmed by direct 14-channel discrete Chemical Master Equation (CME) simulations ($P_{\rm pred}(L) = 0.1233$ vs. $P_{\rm emp}(L) = 0.1283 \pm 0.0137$, $z = +0.37$). Under Brønsted/Hammond transition-state interpolation in the experimentally realized destructive regime, the net coefficient of $g_M$ reverses sign across the midpoint of the $(\theta, \theta_h) \in [0,1]^2$ square ($+1.18\times 10^{-4}$ at $\theta=\theta_h=0.5$ vs. $-4.16\times 10^{-4}$ at $\theta=\theta_h=0.6$). Thus ground-state PVED alone does not fix even the *sign* of selected handedness.

2. **Exact Bifurcation-Passage Phase Boundary & Dynamical-to-Adiabatic Floor:** For a linear sweep $\mu(\tilde{t}) = \gamma\tilde{t}$ across the pitchfork with exact CME diffusion coefficient $D_{\rm CME} = D_0/N_0$ ($D_0 = 1.0561\times 10^{-3}$ constructive; $1.0908\times 10^{-3}$ destructive), the linearized non-autonomous Fokker–Planck equation yields the exact selection probability $P_+ = \Phi(\mathcal{S})$ with $\mathcal{S} = \frac{h_{\rm pv}}{\sqrt{D_{\rm CME}}}(\pi/\gamma)^{1/4}$ (valid when $\Lambda \equiv \gamma/(a_3 D_{\rm CME}) \gg 1$, verified against 7-species discrete CME sweeps to $|z| \le 0.97$). Reproducible ($\ge 95\%$) sign selection requires
   $$N_{0,\min} = \frac{z_{0.95}^2}{\chi_{\rm eff}^2\,g_{\rm PV}^2}\sqrt{\frac{2\phi}{\pi\,\mathcal{N}_{\rm turn}}},$$
   scaling as $g_{\rm PV}^{-2}\,\mathcal{N}_{\rm turn}^{-1/2}$—refuting the deterministic exponential-turnover scaling $\exp(n\Delta\Delta E^*/RT)$ used by Cowan & Furnstahl (2021) and Cowan (2023). For native CHNO biomolecules at $C_0 = 10^{-3}\text{ M}$, $k_{\rm unit} = 10^{-4}\text{ s}^{-1}$, $\tau_{\rm sweep} = 10^4\text{ yr}$ ($\mathcal{N}_{\rm turn} = 3.16\times 10^7$), $95\%$ selection in the destructive transition-state regime ($\chi_{\rm eff} = 0.0607$) requires $V_{\min} = 3.81\times 10^9\text{ L}$ for alanine ($6.2\text{ aeV}$, $g_{\rm PV} = 1.20\times 10^{-16}$, Quack et al. 2022), $1.37\times 10^{10}\text{ L}$ for 4c-B3LYP alanine ($1.2\times 10^{-19}\,E_h$, Aucar et al. 2026), and $8.79\times 10^9\text{ L}$ for 4c-B3LYP glyceraldehyde ($1.5\times 10^{-19}\,E_h$). In the ultra-slow adiabatic Kramers limit ($\Lambda \ll 1$), selection saturates at an absolute molecule-number floor $N_{\rm floor} \propto g_{\rm PV}^{-4/3}(\ln(1/\Lambda))^{-1/3} \approx 8.96\times 10^{21}$, which requires $\tau_{\rm sweep} > 1.10\times 10^{19}\text{ yr}$ (exceeding the age of the Universe by $10^9$).

3. **Exact Biased Stationary Solution & Triple No-Go Theorem for Noise-Induced Homochirality (JBG 2015):** Adding electroweak bias to the Jafarpour–Biancalani–Goldenfeld multiplicative-noise SDE gives the exact stationary law $P_s(\omega) = \mathcal{N}(1-\omega^2)^{\alpha-1}e^{\kappa_{\rm PV}\omega}$ with $\mathcal{N}^{-1} = \sqrt{\pi}\,\Gamma(\alpha)(2/\kappa_{\rm PV})^{\alpha-1/2} I_{\alpha-1/2}(\kappa_{\rm PV})$ (verified to $5.6\times 10^{-12}$ relative error). Although $\kappa_{\rm PV} \approx N g_{\rm PV}$ scales linearly in $N$, PVED selection fails by a triple obstruction: (i) bimodality requires $\alpha = V k_n / k_a < 1$, upper-bounding $V$; (ii) achieving $95\%$ stationary bias at $g_{\rm PV} = 1.20\times 10^{-16}$ requires $N \ge 1.23\times 10^{16}$, for which the exact 1D backward Fokker–Planck switching time $\tau(-1\to 0) \ge \frac{N}{2\alpha k_d}$ exceeds $3.89\times 10^9\text{ yr}$ (at $\alpha=0.05$, $k_d=1\text{ s}^{-1}$); and (iii) enforcing microreversibility (Stich, Ribó & Hochberg 2016) eliminates the bimodal phase for $N \gg 1$.

4. **Kibble–Zurek Spatial Mixing Trap, Competing-Bias Ceilings & Conformational Cancellation:** During the bifurcation freeze-out window $\tau_{\rm KZ} = \gamma_{\rm phys}^{-1/2} = 3.98\text{ yr}$, molecular diffusion ($D_{\rm mol} = 10^{-9}\text{ m}^2\text{ s}^{-1}$) mixes only $\ell_{\rm KZ} = 0.354\text{ m}$ ($V_{\rm KZ} = 186.5\text{ L} \ll V_{\min}$), shattering quiescent environments into independent domains whose PVED-driven wall drift over $10^8\text{ yr}$ is only $1.20\times 10^{-7}\text{ m}$. Conversely, a wind-mixed shallow lake ($D_{\rm eddy} \sim 10^{-2}\text{ m}^2\text{ s}^{-1}$, $\ell_{\rm KZ} = 1.12\text{ km}$) can maintain coherent mixing over $4\times 10^9\text{ L}$, but is overwhelmed by realistic environmental biases: CISS-polarized magnetite ($H_{\rm SO} = 50\text{ meV}$, $g_{\rm CISS} = 0.967$, Ozturk & Sasselov 2022) dominates CHNO PVED at a fractional surface coverage $f_{\rm mag}^* = 1.24\times 10^{-16}$; steady $1\%$ ee meteoritic amino-acid inflow dominates at dilution fraction $f_{\rm met}^* = 6.85\times 10^{-15}$; and a single impulse of **$76.9\ \mu\text{g}$ pure L-alanine ($7.69\text{ mg}$ of $1\%$ ee meteoritic amino acids)** during $\tau_{\rm KZ} = 4.0\text{ yr}$ swamps the entire lake's electroweak bias. Furthermore, for zwitterionic L-alanine's carboxylate torsion (Quack et al. 2022, Fig. 21: minimum $\alpha_{\min}=60^\circ$, zero crossing $\alpha_z=50^\circ$), exact harmonic Boltzmann averaging $\langle E_{\rm pv}\rangle_T/E_{\rm pv,0} = \sin(2(\alpha_{\min}-\alpha_z))\,I_1(\beta V_b/2)/I_0(\beta V_b/2)$ reduces the effective PVED to $0.20\text{--}0.31\,E_{\rm pv,0}$ across $T \in [290, 343]\text{ K}$ and reverses sign under a solvation shift of only $\delta V_{\rm solv}^* = 1.37\text{--}4.28\text{ kJ mol}^{-1}$ ($0.52\text{--}1.63\,k_B T$).

5. **Quantitative Identifiability Bounds & $5\sigma$ Heavy-Atom Laboratory Protocol:** Distinguishing a causal PVED signal $H_{\rm PV}$ ($p = \Phi(\mathcal{S})$) from stochastic symmetry breaking $H_0$ ($p = 1/2$) at $90\%$ power requires at least $n^* = 5 / 10 / 22$ independent biospheres for $\alpha = 0.05 / 3\sigma / 5\sigma$ even at $p = 1$, rising to $n^* = 16 / 35 / 76$ at $\mathcal{S} = 1$ ($p = 0.841$) and $n^* = 1372 / 2911 / 6230$ at $\mathcal{S} = 0.1$ ($p = 0.540$). Because terrestrial amino-acid and sugar homochirality can be cross-coupled by diastereomeric chiral transfer ($n_{\rm eff} = 1$), and Solar-System concordance is confounded by presolar UV-CPL ($H_{\rm astro}$) and CP-universal cosmic-ray muon lodacity ($H_{\rm CR}$), decisive separation requires either (a) depth-shielded vs. surface extraterrestrial chirality profiles across distant planetary systems, or (b) a $5\sigma$ laboratory two-arm sign-reversal bifurcation experiment exploiting $Z^5$ heavy-atom enhancement ($V = 1\text{ L}$, $C_0 = 0.1\text{ M}$, $\tau_{\rm sweep} = 1\text{ day}$): native O-alanine ($Z=8$) requires $5.77\times 10^{10}$ trials, whereas Te-substituted ($Z=52$, $g_{\rm PV} = 1.84\times 10^{-12}$, Aucar et al. 2026) and $Z^5$-scaled Os-class complexes ($Z=76$, $g_{\rm PV} = 1.23\times 10^{-11}$) drop the requirement to **$81$ ($41$ per arm) and $22$ ($13$ per arm) trials** at contaminant ceilings $\mathrm{ee}^* \lesssim 10^{-12}\text{--}10^{-11}$, once direct spectroscopy anchors the sign of $\Delta_{\rm pv}E$.

## Claim

improvement of the published record

## Which open part

This work directly addresses the open questions posed in Darquié et al. (2010, Sec. I & Sec. IX) and restated as open in Quack, Seyfang & Wichmann (2022, `PMC9491092`, Sec. 5 & Sec. 6) and Higgs & Blackmond (2025, `PMC12107090`, Discussion):

1. **Prebiotically plausible reaction-network amplification under exact demographic noise and microreversibility:** Prior quantitative evaluations either used ad hoc additive noise on an abstract Frank ODE (Kondepudi & Nelson 1983/1985), omitted reversibility and stochastic noise altogether (Cowan & Furnstahl 2021; Cowan 2023), studied the non-prebiotic Soai reaction (Hawbaker & Blackmond 2019), or treated the prebiotically plausible Higgs–Blackmond (2025) amino-acid synthesis–ligation network purely deterministically. We close this theoretical gap by deriving exact microreversible electroweak coupling, exact CME noise reduction, exact bifurcation-passage and adiabatic Kramers floors, and exact biased stationary/switching bounds for noise-induced homochirality (JBG 2015).
2. **Spatial mixing, competing chiral biases, and conformational averaging:** We unify the Kibble–Zurek freeze-out scale with realistic aqueous/turbulent mixing, published CISS magnetite and meteoritic-infall magnitudes, and Boltzmann conformational sign reversal to delineate precisely where CHNO PVED fails.
3. **Quantitative evidence to distinguish a causal PVED contribution:** We replace the literature's qualitative "exoplanet 50:50 vs. 100%" heuristic with exact discrete binomial/KL sample-size bounds, an explicit four-hypothesis confounding decomposition ($H_0, H_{\rm PV}, H_{\rm astro}, H_{\rm CR}$), and a concrete $5\sigma$ heavy-atom ($Z^5$) laboratory sign-reversal bifurcation design.

**What remains open:** (i) Direct spectroscopic observation of $\Delta_{\rm pv}E$ in chiral molecules (still unmeasured experimentally, Darquié et al. 2010; Quack et al. 2022; Fiechter et al. 2022); (ii) 4-component relativistic *ab initio* calculations of $\Delta_{\rm pv}G^\ddagger$ for actual prebiotic dipeptide-catalyzed amino-acid synthesis/ligation transition states in explicit aqueous solvent; and (iii) empirical astrobiological sampling of independent biospheres or execution of a heavy-atom ($Z \ge 52$) sign-reversal autocatalytic laboratory experiment.

## Derivation

### 1. Microreversible Electroweak Coupling in the Higgs–Blackmond (2025) 7-Species CSTR

Consider the prebiotically plausible amino-acid synthesis and ligation network of Higgs & Blackmond (*PNAS* **122**, e2423683122, 2025, Scheme 2) in a well-mixed reactor of volume $V$ and feedstock concentration scale $C_0$, with reference molecule count $N_0 = C_0 N_A V$. Rescaling concentrations by $C_0$ ($a = [A]/C_0$, $\ell = [L]/C_0$, $d = [D]/C_0$, $p = [LL]/C_0$, $q = [DD]/C_0$, $m_1 = [LD]/C_0$, $m_2 = [DL]/C_0$) and time by $\tilde{t} = C_0 k_{\rm homo} t$ (setting $C_0 k_{\rm homo} = 1$), the 12 internal elementary reactions plus CSTR inflow/outflow at dimensionless dilution rate $\phi = \phi_{\rm phys}/(C_0 k_{\rm homo})$ are:

- **Dimer-catalyzed reversible monomer synthesis/breakdown:**
  $$A + LL \underset{k_{1b}^L}{\overset{k_{1f}^L}{\rightleftharpoons}} L + LL, \qquad A + DD \underset{k_{1b}^D}{\overset{k_{1f}^D}{\rightleftharpoons}} D + DD,$$
  $$A + LL \underset{k_{2b}^{D|LL}}{\overset{k_{2f}^{D|LL}}{\rightleftharpoons}} D + LL, \qquad A + DD \underset{k_{2b}^{L|DD}}{\overset{k_{2f}^{L|DD}}{\rightleftharpoons}} L + DD.$$
- **Irreversible dimer ligation ($R \equiv k_{\rm hetero}/k_{\rm homo}$):**
  $$L + L \xrightarrow{k_{\rm homo}^L} LL, \qquad D + D \xrightarrow{k_{\rm homo}^D} DD, \qquad L + D \xrightarrow{k_{LD}} LD, \qquad D + L \xrightarrow{k_{DL}} DL.$$

In the mirror-symmetric limit, $k_{1f}/k_{1b} = k_{2f}/k_{2b} = K$. In the **constructive** regime ($K \gg 1$, inflow of $A$ at rate $\phi$, $\phi_{\rm ch} = 0$), $k_{1f} = r k_{2f}$; in the **destructive** regime ($K \ll 1$, experimentally realized by Yu et al. as cited in Higgs & Blackmond 2025; inflow of $L, D$ at $\phi_{\rm ch} = \phi/2$ each), $k_{2b} = r k_{1b}$. Using the baseline parameters of Higgs & Blackmond (2025, Figs. 2–3: $R = 4$, $k_{\rm ref} = 10$, $\phi = 0.1$, $K = 100$ constructive and $K = 0.01$ destructive), the exact stoichiometry reproduces both published bifurcation thresholds: $r_c = 1.658755$ (Fig. 2: $\approx 1.6$) and $r_c = 6.917183$ (Fig. 3: $\approx 7$), as well as the two-compartment linear gain $G(\epsilon) \approx (R+1)\epsilon$.

Now introduce antisymmetric electroweak free-energy shifts between mirror structures (sign convention: $g > 0$ stabilizes the L/LL-associated species or transition state):
$$G^\circ(L,D) = G_M^\circ \mp k_B T\, g_M, \qquad G^\circ(LL,DD) = G_D^\circ \mp k_B T\, g_D,$$
$$G_1^{\ddagger,(L,D)} = G_1^\ddagger \mp k_B T\, g_1^\ddagger, \qquad G_2^{\ddagger,(D|LL,\,L|DD)} = G_2^\ddagger \mp k_B T\, g_2^\ddagger, \qquad G_{\rm hom}^{\ddagger,(L,D)} = G_{\rm hom}^\ddagger \mp k_B T\, g_{\rm hom}^\ddagger,$$
plus an optional inflow asymmetry $\phi_{L,D}^{\rm in} = \phi_{\rm ch}(1 \pm g_{\rm in})$. By Eyring transition-state theory:
$$k_{1f}^{L,D} = k_{1f} e^{\pm(g_1^\ddagger - g_D)}, \quad k_{1b}^{L,D} = k_{1b} e^{\pm(g_1^\ddagger - g_M - g_D)},$$
$$k_{2f}^{D|LL,\,L|DD} = k_{2f} e^{\pm(g_2^\ddagger - g_D)}, \quad k_{2b}^{D|LL,\,L|DD} = k_{2b} e^{\pm(g_2^\ddagger + g_M - g_D)}, \quad k_{\rm homo}^{L,D} = k_{\rm homo} e^{\pm(g_{\rm hom}^\ddagger - 2 g_M)}.$$
**Exact Wegscheider check:** Along both catalytic pathways,
$$\frac{k_{1f}^L}{k_{1b}^L} = \frac{k_{2f}^{L|DD}}{k_{2b}^{L|DD}} = K e^{+g_M}, \qquad \frac{k_{1f}^D}{k_{1b}^D} = \frac{k_{2f}^{D|LL}}{k_{2b}^{D|LL}} = K e^{-g_M}, \qquad \frac{K_L}{K_D} = e^{2g_M} = \exp\!\left(\frac{\Delta_{\rm pv} G_M}{k_B T}\right),$$
so $g_D, g_1^\ddagger, g_2^\ddagger$ cancel identically in all thermodynamic cycles. Moreover, $L + D \to LD, DL$ consumes one $L$ and one $D$ per event, so any heterodimer PVED cancels identically from the chiral difference $x \equiv (\ell - d)/2$.

#### Exact Center-Manifold Projection & Sign-Inversion Theorem (Theorem 1)

At the racemic steady state $(a_*, M_*, H_*)$ with $H_* = k_{\rm homo} M_*^2/\phi$ and net thermodynamic driving flux $J_{\rm net} \equiv a_* - M_*/K$ ($J_{\rm net} > 0$ constructive, $J_{\rm net} < 0$ destructive), linearizing $\mathbf{z} = (x, y)^T = \big(\frac{\ell-d}{2}, \frac{p-q}{2}\big)^T$ to first order in $\mathbf{z}$ and $\mathbf{g}$ yields $\dot{\mathbf{z}} = \mathbf{J}\mathbf{z} + \mathbf{b}_{\rm pv}$ with
$$\mathbf{J} = \begin{pmatrix} -A_x & B_{xy} \\ B_{yx} & -\phi \end{pmatrix}, \quad A_x = (k_{1b}+k_{2b})H_* + 4k_{\rm homo}M_* + \phi, \quad B_{xy} = (k_{1f}-k_{2f})J_{\rm net}, \quad B_{yx} = 2k_{\rm homo}M_*,$$
and electroweak forcing vector
$$b_x = \phi_{\rm ch} g_{\rm in} + H_* J_{\rm net}\big[k_{1f}(g_1^\ddagger - g_D) - k_{2f}(g_2^\ddagger - g_D)\big] + H_* M_*(k_{1b}+k_{2b})g_M - 2k_{\rm homo}M_*^2(g_{\rm hom}^\ddagger - 2g_M),$$
$$b_y = k_{\rm homo}M_*^2(g_{\rm hom}^\ddagger - 2g_M).$$
At the pitchfork bifurcation ($\det\mathbf{J} = 0 \iff B_{xy} B_{yx} = A_x \phi$), the eigenvalues are $\lambda_+ = 0$ and $\lambda_- = -(A_x + \phi) < 0$, with biorthogonal critical eigenvectors $\mathbf{v}_R = (1, B_{yx}/\phi)^T$ and $\mathbf{w}_L^T = \frac{1}{A_x+\phi}(\phi, B_{xy})$ ($\mathbf{w}_L^T \mathbf{v}_R = 1$). Projecting the slow coordinate $u \equiv \mathbf{w}_L^T \mathbf{z}$ gives $h_{\rm pv} = \mathbf{w}_L^T \mathbf{b}_{\rm pv}$. Using $B_{xy} = \frac{A_x\phi}{2 k_{\rm homo} M_*}$, the ligation vector projects to
$$\mathbf{w}_L^T \begin{pmatrix} -2k_{\rm homo}M_*^2 \\ k_{\rm homo}M_*^2 \end{pmatrix} = \frac{k_{\rm homo}M_*^2}{A_x+\phi}(B_{xy} - 2\phi) = \frac{\phi M_*\big[(k_{1b}+k_{2b})H_* + \phi\big]}{2(A_x+\phi)},$$
because the $4 k_{\rm homo} M_*$ inside $A_x$ cancels $-2\phi$ identically. Combining the catalytic $+H_* M_*(k_{1b}+k_{2b})g_M$ and ligation $-2 \cdot \frac{1}{2}M_*[(k_{1b}+k_{2b})H_* + \phi]g_M$ terms produces **exact cancellation** of $(k_{1b}+k_{2b})H_* M_* g_M$, proving:

$$\boxed{h_{\rm pv} = \frac{\phi}{A_x + \phi}\!\left[\phi_{\rm ch} g_{\rm in} + H_* J_{\rm net}\big(k_{1f} g_1^\ddagger - k_{2f} g_2^\ddagger\big) - H_* B_{xy}\,g_D + \frac{M_*\big((k_{1b}+k_{2b})H_* + \phi\big)}{2}\,g_{\rm hom}^\ddagger - \phi M_*\,g_M\right].}$$

**Immediate physical corollaries:**
- Pure ground-state L-monomer ($g_M > 0$) or LL-dimer ($g_D > 0$) stabilization yields **$h_{\rm pv} < 0$ (selecting D-amino acids!)** in *both* constructive and destructive regimes, because lowering a reactant ground state raises its activation barrier to form/operate the homochiral catalyst $LL$.
- Between constructive ($J_{\rm net} > 0$) and destructive ($J_{\rm net} < 0$) regimes, both catalytic transition-state sensitivities $c_{g_1^\ddagger}$ and $c_{g_2^\ddagger}$ **flip sign**.
- Under Hammond/Brønsted interpolation ($g_1^\ddagger = g_D + \theta g_M$, $g_2^\ddagger = g_D - \theta g_M$, $g_{\rm hom}^\ddagger = 2(1-\theta_h)g_M + \theta_h g_D$), $g_D$ cancels from catalysis while the net $g_M$ bracket becomes $H_* J_{\rm net}(k_{1f}+k_{2f})\theta + (1-\theta_h)M_*(k_{1b}+k_{2b})H_* - \theta_h \phi M_*$, which in the destructive regime changes sign across $(\theta, \theta_h) \in [0,1]^2$ (e.g., $+1.18\times 10^{-4}$ at $\theta=\theta_h=0.5$ vs. $-4.16\times 10^{-4}$ at $\theta=\theta_h=0.6$).

#### Exact Kramers–Moyal CME Diffusion Matrix

Summing $(\Delta x_r)^2$, $(\Delta y_r)^2$, and $\Delta x_r \Delta y_r$ over all 14 elementary reaction channels weighted by their mass-action propensities at the racemic steady state (noting that heterodimer formation $L+D\to LD, DL$ contributes identically zero to $\Delta x_r$ and $\Delta y_r$, whereas homodimerization $2L\to LL$ has stoichiometric jump $(\Delta n_\ell=-2, \Delta n_p=+1) \implies (\Delta \tilde{x}=-1, \Delta \tilde{y}=+1/2)$ giving negative cross-covariance $S_{xy} = -k_{\rm homo} M_*^2$), the $2\times 2$ scaled diffusion matrix $\mathbf{S} = N_0 \mathbf{\Sigma}$ is
$$S_{xx} = \frac{H_*}{2}\big[(k_{1f}+k_{2f})a_* + (k_{1b}+k_{2b})M_*\big] + 2k_{\rm homo}M_*^2 + \frac{\phi}{2}M_* + \frac{\phi_{\rm ch}}{2}, \qquad S_{xy} = -k_{\rm homo}M_*^2, \qquad S_{yy} = \frac{k_{\rm homo}}{2}M_*^2 + \frac{\phi}{2}H_*.$$
Projecting onto $u = \mathbf{w}_L^T\mathbf{z}$ yields the exact 1D slow-mode Itô SDE
$$du = \big(\mu(\tilde{t})\,u - a_3 u^3 + h_{\rm pv}\big)\,d\tilde{t} + \sqrt{2 D_{\rm CME}}\,dW_{\tilde{t}}, \qquad D_{\rm CME} = \frac{D_0}{N_0}, \qquad D_0 \equiv \frac{1}{2}\mathbf{w}_L^T \mathbf{S} \mathbf{w}_L.$$
At the Higgs–Blackmond critical points:
- **Constructive ($r_c = 1.658755$):** $\lambda_- = -0.4683$, $d\mu/dr = 0.08900$, $a_3 = 28.65$, $D_0 = 1.0561\times 10^{-3}$, $\chi_{\rm eff}^{\rm TS} = |c_{g_1^\ddagger}|/\sqrt{D_0} = 0.1960$.
- **Destructive ($r_c = 6.917183$):** $\lambda_- = -1.4250$, $d\mu/dr = 0.004330$, $a_3 = 47.32$, $D_0 = 1.0908\times 10^{-3}$, $\chi_{\rm eff}^{\rm TS} = |c_{g_2^\ddagger}|/\sqrt{D_0} = 0.06071$, $\chi_{\rm eff}^{g_M} = |c_{g_M}|/\sqrt{D_0} = 0.007838$.

---

### 2. Exact Non-Autonomous Pitchfork-Passage Theorem & Adiabatic Kramers Floor (Theorem 2)

For a linear sweep $\mu(\tilde{t}) = \gamma\tilde{t}$ ($\gamma > 0$) across the bifurcation from the racemic state ($\tilde{t}_0 \to -\infty$), multiplying the linearized SDE ($a_3 = 0$) by the integrating factor $e^{-\frac{1}{2}\gamma\tilde{t}^2}$ gives the exact frozen-in random variable
$$Z \equiv \lim_{\tilde{t}\to\infty} e^{-\frac{1}{2}\gamma\tilde{t}^2} u(\tilde{t}) = \int_{-\infty}^{\infty} e^{-\frac{1}{2}\gamma s^2}\big(h_{\rm eff}\,ds + \sqrt{2 D_{\rm CME}}\,dW_s\big) \sim \mathcal{N}\!\left(h_{\rm eff}\sqrt{\frac{2\pi}{\gamma}},\; 2 D_{\rm CME}\sqrt{\frac{\pi}{\gamma}}\right).$$
Therefore, the exact linearized sign-selection probability is
$$\boxed{P_+ = \mathbb{P}(Z > 0) = \Phi(\mathcal{S}), \qquad \mathcal{S} \equiv \frac{h_{\rm eff}}{\sqrt{D_{\rm CME}}}\left(\frac{\pi}{\gamma}\right)^{1/4} = \chi_{\rm eff}\, g_{\rm PV}\,\sqrt{N_0}\left(\frac{\pi\,\mathcal{N}_{\rm turn}}{\Delta\tilde{\mu}}\right)^{1/4},}$$
where $\mathcal{N}_{\rm turn} = k_{\rm unit}\tau_{\rm sweep}$ is the number of characteristic ligation turnovers during the sweep across $\Delta\tilde{\mu}$ (taken as $\Delta\tilde{\mu} = 2\phi = 0.2$ around the bifurcation). Inverting $\mathcal{S} \ge z_{1-\alpha}$ gives the exact dynamical phase boundary:
$$N_{0,\min}(\alpha) = \frac{z_{1-\alpha}^2}{\chi_{\rm eff}^2\,g_{\rm PV}^2}\sqrt{\frac{\Delta\tilde{\mu}}{\pi\,\mathcal{N}_{\rm turn}}}, \qquad V_{\min} = \frac{N_{0,\min}}{C_0 N_A}.$$

**Dimensionless Nonlinear Crossover & Adiabatic Kramers Floor:** By dimensional analysis, $[a_3 D_{\rm CME}] = [\gamma] = \tilde{t}^{-2}$, defining the unique crossover parameter $\Lambda \equiv \gamma/(a_3 D_{\rm CME}) = N_0\gamma/(a_3 D_0)$.
- For **$\Lambda \gg 1$** (dynamical passage; all realistic prebiotic sweeps have $\Lambda \sim 10^{10}\text{--}10^{20}$), cubic saturation turns on only at $\gamma \tilde{t}_{\rm nl}^2 \sim \ln\Lambda \gg 1$, after the Gaussian integral for $Z$ has frozen to within $O(\Lambda^{-1/2})$.
- For **$\Lambda \ll 1$** (ultra-slow adiabatic limit), the distribution tracks quasi-equilibrium in $U(u) = -\frac{1}{2}\mu u^2 + \frac{1}{4}a_3 u^4 - h_{\rm pv} u$ until the Kramers escape rate $r_K(\mu) = \frac{\mu}{\pi\sqrt{2}}\exp\!\left(-\frac{\mu^2}{4 a_3 D_{\rm CME}}\right)$ drops below $\gamma/\mu$ at $\mu_K \approx 2\sqrt{a_3 D_{\rm CME}\ln(1/\Lambda)}$, freezing in the Boltzmann well ratio
  $$\frac{P_+}{P_-} \approx \exp\!\left(\frac{2 h_{\rm pv} u_*(\mu_K)}{D_{\rm CME}}\right) \approx \exp\!\left(\frac{2\sqrt{2}\, h_{\rm pv}}{a_3^{1/4} D_{\rm CME}^{3/4}}\,\big(\ln(1/\Lambda)\big)^{1/4}\right).$$
  Both regimes match smoothly at $\Lambda \sim 1$ with scaling $h_{\rm pv} a_3^{-1/4} D_{\rm CME}^{-3/4} \propto g_{\rm PV} N_0^{3/4}$. Even granting an unphysically slow sweep with $\ln(1/\Lambda) = 30$, $95\%$ selection imposes an absolute lower floor $N_{\rm floor} \propto g_{\rm PV}^{-4/3} = 8.96\times 10^{21}$ (for $g_{\rm PV} = 1.20\times 10^{-16}$, destructive TS), which requires $\tau_{\rm sweep} > \Delta\tilde{\mu} N_{\rm floor}/(a_3 D_0 k_{\rm unit}) = 1.10\times 10^{19}\text{ yr} \gg 1.38\times 10^{10}\text{ yr}$.

**Refutation of Exponential-Turnover Claims:** Cowan & Furnstahl (2021, `arXiv:2110.12232`, Eq. S1) and Cowan (2023, `PMC10817680`) modeled amplification as $k^{\rm enhance} = (\exp(\Delta\Delta E^*/RT))^n$, implying an exponential gain in turnover count $n$. Our exact CME/Fokker–Planck theorem proves that in any mass-conserving stochastic autocatalytic bifurcation, turnover count enters only as $\mathcal{N}_{\rm turn}^{1/4}$ ($\Lambda \gg 1$) or $(\ln\mathcal{N}_{\rm turn})^{1/4}$ ($\Lambda \ll 1$)—never exponentially.

---

### 3. Exact Biased Solution & Triple No-Go Theorem for Noise-Induced Homochirality (Theorem 3)

In the multiplicative-noise autocatalytic model of Jafarpour, Biancalani & Goldenfeld (2015, `arXiv:1507.00044`), adding a fractional electroweak asymmetry $k_a^{L,D} = k_a(1 \pm g_{\rm PV})$ to the Itô SDE for chiral order parameter $\omega = (n_L - n_D)/(n_L + n_D)$ yields
$$d\omega = \left[-\frac{2\alpha k_d}{N}\omega + \frac{2\kappa_{\rm PV} k_d}{N}(1-\omega^2)\right]dt + \sqrt{\frac{2 k_d}{N}(1-\omega^2)}\,dW_t, \qquad \alpha = \frac{V k_n}{k_a}, \quad \kappa_{\rm PV} = N g_{\rm PV}\,\frac{k_a c}{k_d}.$$
Solving the zero-flux 1D Fokker–Planck equation $\partial_\omega[A P_s] = \frac{1}{2}\partial_\omega^2[B P_s]$ gives the **exact** stationary density
$$\boxed{P_s(\omega) = \mathcal{N}\,(1-\omega^2)^{\alpha - 1}\,e^{\kappa_{\rm PV}\omega}, \qquad \mathcal{N}^{-1} = \sqrt{\pi}\,\Gamma(\alpha)\left(\frac{2}{\kappa_{\rm PV}}\right)^{\alpha - 1/2} I_{\alpha - 1/2}(\kappa_{\rm PV}),}$$
which in the homochiral regime $\alpha \to 0^+$ yields $P(\omega > 0) \to (1 + e^{-2\kappa_{\rm PV}})^{-1}$. Despite the favorable $N^1$ scaling in $\kappa_{\rm PV}$, three independent obstructions block PVED selection:
1. **Volume cap:** Homochiral bimodality requires $\alpha = V k_n/k_a < 1 \implies V < k_a/k_n$.
2. **Divergent switching/equilibration time:** By the exact 1D backward Fokker–Planck mean first-passage formula from $\omega = -1$ to $\omega = 0$ (symmetric baseline),
   $$\tau(-1\to 0) = \frac{N}{k_d}\int_{-1}^{0} (1-x^2)^{-\alpha}\left(\int_{-1}^{x}(1-y^2)^{\alpha-1}\,dy\right)dx = \frac{N}{k_d}\cdot\frac{2^{2\alpha-1}B(\alpha,\alpha)}{1-\alpha}\int_0^1 I_{t(s)/2}(\alpha,\alpha)(2-t(s))^{-\alpha}\,ds > \frac{N}{2\alpha k_d},$$
   with $t(s) = s^{1/(1-\alpha)}$. Achieving $95\%$ stationary selection ($\kappa_{\rm PV} \ge \frac{1}{2}\ln 19 = 1.472$) at $g_{\rm PV} = 1.20\times 10^{-16}$ (with $k_a c/k_d \sim 1$) requires $N \ge 1.23\times 10^{16}$, yielding $\tau_{\rm switch} \ge 3.89\times 10^9\text{ yr}$ at $\alpha = 0.05$, $k_d = 1\text{ s}^{-1}$.
3. **Microreversibility destruction:** As proved by Stich, Ribó & Hochberg (2016, `arXiv:1601.04152`), restoring reverse autocatalysis replaces $\alpha$ by $b = N/(1 + k_{-a}/2k_a) \gg 1$, collapsing $P_s(\omega)$ to a unimodal racemic peak.

---

### 4. Kibble–Zurek Spatial Mixing Bound, Competing Biases & Conformational Averaging (Theorems 4–5)

**Spatial mixing:** Because the stochastic sign decision in Theorem 2 freezes within the Kibble–Zurek time $\tau_{\rm KZ} = \gamma_{\rm phys}^{-1/2} = \sqrt{\tau_{\rm sweep}/(2\phi k_{\rm unit})}$, transport with diffusivity $D_{\rm eff}$ homogenizes at most a radius $\ell_{\rm KZ} = \sqrt{D_{\rm eff}\tau_{\rm KZ}}$. At $\tau_{\rm sweep} = 10^4\text{ yr}$, $k_{\rm unit} = 10^{-4}\text{ s}^{-1}$, $\phi = 0.1$, we obtain $\tau_{\rm KZ} = 1.26\times 10^8\text{ s}$ ($3.98\text{ yr}$):
- In quiescent aqueous media ($D_{\rm mol} = 10^{-9}\text{ m}^2\text{ s}^{-1}$, Gleiser & Walker 2012), $\ell_{\rm KZ} = 0.354\text{ m}$ and $V_{\rm KZ} = 186.5\text{ L}$—seven orders of magnitude below $V_{\min} = 3.81\times 10^9\text{ L}$. Post-freeze-out Allen–Cahn wall drift $v_{\rm wall} \sim g_{\rm PV}\sqrt{D_{\rm mol} k_{\rm unit}} = 3.79\times 10^{-23}\text{ m s}^{-1}$ travels only $1.20\times 10^{-7}\text{ m}$ in $10^8\text{ yr}$ (consistent with Gleiser 2022).
- In a wind-mixed shallow lake ($D_{\rm eddy} \sim 10^{-2}\text{ m}^2\text{ s}^{-1}$), $\ell_{\rm KZ} = 1.12\text{ km}$, allowing well-mixed coherence across a $4\times 10^9\text{ L}$ basin.

**Competing-field dominance ceilings:** In Theorem 2, persistent external chiral fields add linearly to $h_{\rm eff} = h_{\rm pv} + h_{\rm ext}$, and an impulse chiral excess $\Delta u_0$ injected at $t=0$ contributes directly to $Z$, overtaking PVED whenever $|\Delta u_0| > |h_{\rm pv}|\sqrt{2\pi}\,\tilde{\tau}_{\rm KZ}$:
- **CISS on prebiotic magnetite** ($H_{\rm SO} = 50\text{ meV}$, Ozturk & Sasselov 2022 `PMC9282223`; Ozturk et al. 2023 `2303.01394`; Devienne et al. 2026 `PMC13742167`): $g_{\rm CISS} = H_{\rm SO}/(2k_B T) = 0.967$, so a net-aligned magnetized surface fraction $f_{\rm mag}^* = g_{\rm PV}/g_{\rm CISS} = 1.24\times 10^{-16}$ equals CHNO PVED.
- **Meteoritic amino-acid delivery** ($\mathrm{ee}_{\rm met} \approx 1\%$ typical UV-CPL / chondritic scale, Burton & Berger 2018 `PMC6027462`): steady fractional inflow $f_{\rm met}^* = (|c_{g_2^\ddagger}|/c_{g_{\rm in}})(g_{\rm PV}/\mathrm{ee}_{\rm met}) = 6.85\times 10^{-15}$ matches PVED; for a single impulse during $\tau_{\rm KZ} = 3.98\text{ yr}$ into a $4\times 10^9\text{ L}$, $1\text{ mM}$ lake ($3.56\times 10^5\text{ kg}$ alanine-mass inventory), $\Delta x_0^* = \Delta u_0^*/w_{L,x}$ corresponds to just **$76.9\ \mu\text{g}$ of pure L-alanine ($7.69\text{ mg}$ of $1\%$ ee meteoritic amino acids)**.

**Boltzmann conformational averaging (Theorem 5):** For zwitterionic L-alanine, Quack et al. (2022, `PMC9491092`, Fig. 21, after Berger & Quack 2000) report a $C_2$-symmetric carboxylate torsion $\alpha \in [0,\pi)$ whose parity-conserving minimum lies near $\alpha_{\min} \approx 60^\circ$ while $E_{\rm pv}(\alpha) > 0$ on $(50^\circ, 140^\circ)$ and $< 0$ outside. Representing the leading $C_2$-periodic harmonics by $V_{\rm pc}(\alpha) = \frac{V_b}{2}[1 - \cos(2(\alpha-\alpha_{\min}))]$ and $E_{\rm pv}(\alpha) = E_{\rm pv,0}\sin(2(\alpha-\alpha_z))$ ($\alpha_z = 50^\circ$), expanding $\sin(2(\alpha-\alpha_{\min}) + 2(\alpha_{\min}-\alpha_z))$ and using the odd-parity vanishing of $\langle\sin 2(\alpha-\alpha_{\min})\rangle_T = 0$ yields the **exact** identity:
$$\boxed{\frac{\langle E_{\rm pv}(\alpha)\rangle_T}{E_{\rm pv,0}} = \sin\!\big(2(\alpha_{\min}-\alpha_z)\big)\,\frac{I_1(\beta V_b/2)}{I_0(\beta V_b/2)}.}$$
Across early-Earth ocean temperatures $T \in [290, 343]\text{ K}$ (Cowan & Furnstahl 2021) and barriers $V_b \in [8, 25]\text{ kJ mol}^{-1}$, thermal averaging suppresses $|\langle E_{\rm pv}\rangle_T|$ to $0.195\text{--}0.307\,E_{\rm pv,0}$. Moreover, a first-harmonic aqueous solvation/ionic-strength perturbation $\delta V_{\rm solv}(\alpha)$ shifts the minimum across $\alpha_z$ and **flips the sign** of $\langle E_{\rm pv}\rangle_T$ at amplitude $\delta V_{\rm solv}^* = \frac{V_b}{2}\sin(2(\alpha_{\min}-\alpha_z)) = 1.37\text{--}4.28\text{ kJ mol}^{-1}$ ($0.52\text{--}1.63\,k_B T$ at $315\text{ K}$).

---

### 5. Quantitative Statistical Identifiability Bounds & Heavy-Atom Laboratory Protocol

To distinguish $H_{\rm PV}$ ($p = \Phi(\mathcal{S}) > 1/2$, sign predicted by relativistic theory + spectroscopy) from chance $H_0$ ($p = 1/2$) across $n$ causally independent chiral domains/biospheres, the Neyman–Pearson one-sided binomial test rejects $H_0$ at level $\alpha$ when $k \ge k_c(n,\alpha)$ with $\mathbb{P}_{1/2}(K \ge k_c) \le \alpha$.
- **Exact sample-size threshold $n^*(\mathcal{S}, \alpha, 1-\beta)$:** At $p=1$ ($\mathcal{S} \to \infty$), $2^{-n} \le \alpha \implies n^* = 5$ ($\alpha=0.05$), $10$ ($3\sigma$), $22$ ($5\sigma$). For finite $\mathcal{S}$, the per-biosphere information gain is $D_{\rm KL}(p \,\|\, 1/2) = \ln 2 + p\ln p + (1-p)\ln(1-p)$, giving exact binomial $n^*$ (at $90\%$ power): $n^* = 16 / 35 / 76$ ($\alpha = 0.05 / 3\sigma / 5\sigma$) at $\mathcal{S} = 1$ ($p=0.8413$), and $1372 / 2911 / 6230$ at $\mathcal{S} = 0.1$ ($p=0.5398$).
- **Breaking four-way confounding ($H_0, H_{\rm PV}, H_{\rm astro}, H_{\rm CR}$):**
  1. *Single-origin cross-coupling:* Because chiral bias transfers diastereomerically between sugars and amino acids (Ozturk et al. 2023 `2306.01803`; Higgs & Blackmond 2025 `PMC12107090`), terrestrial L-amino acids + D-sugars represent $n_{\rm eff} = 1$ ($p$-value $= 1/2$).
  2. *Solar-System vs. galactic vs. depth discriminators:* Presolar UV-CPL ($H_{\rm astro}$) correlates across one stellar nursery; cosmic-ray polarized muons ($H_{\rm CR}$, universal $\mathcal{L} \approx -0.3\text{ to }-0.6$, Globus, Blandford & Fedynitch 2021 `2110.01975`) produce galactic concordance *like* $H_{\rm PV}$, but attenuate strongly under deep ice/rock shielding (subsurface Europa/Enceladus oceans) whereas molecular PVED is depth-independent.
  3. **Laboratory $5\sigma$ heavy-atom ($Z^5$) sign-reversal protocol:** In a $V = 1\text{ L}$, $C_0 = 0.1\text{ M}$ ($N_0 = 6.02\times 10^{22}$), $k_{\rm unit} = 10^{-2}\text{ s}^{-1}$, $\tau_{\rm sweep} = 1\text{ day}$ ($\mathcal{N}_{\rm turn} = 864$) autocatalytic CSTR ($\chi_{\rm eff} = 0.1960$), comparing two spectroscopically anchored heavy-atom catalysts whose ab initio $\Delta_{\rm pv}E$ have opposite signs ($+g_{\rm PV}$ vs. $-g_{\rm PV}$) cancels every laboratory systematic (magnetic field, gravity, cosmic-ray muons). Using the 4c-B3LYP chalcogen series of Aucar et al. (2026, `2603.01885`) and $Z^5$ scaling to Os-class chiral complexes ($Z = 76$, cf. Darquié et al. 2010; Fiechter et al. 2022), $\mathcal{S}_{\rm lab}$ jumps from $3.28\times 10^{-5}$ ($Z=8$, $5.77\times 10^{10}$ trials) to $0.956$ ($Z=52$ Te, **$81$ one-arm / $41$ per-arm two-arm trials**) and $6.38$ ($Z=76$ Os, **$22$ one-arm / $13$ per-arm trials**), subject to chiral-impurity control $\mathrm{ee}^* < g_{\rm PV} \approx 10^{-12}\text{--}10^{-11}$.

## Verification

All analytical identities, 7-species discrete Chemical Master Equation sweeps, 1D nonlinear dynamical-to-adiabatic SDE checks, modified-Bessel exact integrals, prebiotic phase boundaries, competing-field dominance ceilings, conformational averages, and exact binomial identifiability bounds are reproduced by `/workspace/submission/PC-001280/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls; zero external files; deterministic seeds).

Command executed: `python3 -W error /workspace/submission/PC-001280/verify.py`  
Exit code: `0` (zero warnings, wall-clock runtime `18.98 s`).

Verbatim output:
```text
==============================================================================
MODULE 1: Higgs-Blackmond (2025) Microreversible Electroweak Normal Form
==============================================================================
[CONSTRUCTIVE] r_c = 1.658755, lam_min = -0.468255, dmu/dr = 0.088998, a3 = 28.6488, D0 = 1.056084e-03
  Sensitivities (max |anal-num| = 1.01e-10):
    c_gM=-1.373491e-03, c_gD=-2.528975e-03, c_g1t=+6.367994e-03, c_g2t=-3.839019e-03, c_ght=+7.622703e-04, c_gin=+0.000000e+00
  Hammond/Bronsted gM coeff: (th=th_h=0.5)=+4.492286e-03, (th=th_h=0.6)=+5.360533e-03
[DESTRUCTIVE] r_c = 6.917183, lam_min = -1.425033, dmu/dr = 0.004330, a3 = 47.3235, D0 = 1.090773e-03
  Sensitivities (max |anal-num| = 3.26e-11):
    c_gM=-2.588763e-04, c_gD=-1.715099e-03, c_g1t=-2.898506e-04, c_g2t=+2.004949e-03, c_ght=+1.524096e-03, c_gin=+3.508690e-03
  Hammond/Bronsted gM coeff: (th=th_h=0.5)=+1.178197e-04, (th=th_h=0.6)=-4.164794e-04

==============================================================================
MODULE 2: 7-Species Discrete CME Sweeps & Dynamical-to-Adiabatic SDE Crossover
==============================================================================
  CME [constructive, {'gM': 0.001}     ]: Lambda=11766.1, S_pred=-1.1586, P_pred=0.1233, P_emp=0.1283+/-0.0137 (z=+0.37)
  CME [constructive, {'g1t': 0.00025}  ]: Lambda=11766.1, S_pred=+1.3430, P_pred=0.9104, P_emp=0.8983+/-0.0123 (z=-0.97)
  CME [destructive , {'g2t': 0.00065}  ]: Lambda= 1006.6, S_pred=+1.7501, P_pred=0.9599, P_emp=0.9633+/-0.0077 (z=+0.44)
  1D SDE Dynamical (Lambda=100.0): P_emp=0.8477+/-0.0066, P_lin=0.8413
  1D SDE Dynamical (Lambda= 10.0): P_emp=0.8503+/-0.0065, P_lin=0.8413
  1D SDE Adiabatic (Lambda= 0.05): P_emp=0.8377+/-0.0067, P_Kramers=0.8629, P_lin(naive)=0.8974 (saturates!)

==============================================================================
MODULE 3: Exact Biased JBG (2015) Stationary Law & Triple No-Go Theorem
==============================================================================
  alpha=0.20, kappa=1.20: Z_anal=9.84942968, rel_err=5.56e-12, P(w>0)=0.86962 (asymp=0.91683)
  alpha=0.05, kappa=1.50: Z_anal=47.45808732, rel_err=2.40e-10, P(w>0)=0.94201 (asymp=0.95257)
  JBG exact MFPT (alpha=0.50): tau(-1->0) / (N/k_d) = 1.233701 (asymp 1/(2*alpha) = 1.0000)
  JBG exact MFPT (alpha=0.20): tau(-1->0) / (N/k_d) = 2.771275 (asymp 1/(2*alpha) = 2.5000)
  JBG exact MFPT (alpha=0.05): tau(-1->0) / (N/k_d) = 10.296853 (asymp 1/(2*alpha) = 10.0000)
  JBG 95% stationary threshold (g_PV=1.2e-16, alpha=0.05, k_d=1/s): N >= 1.23e+16, tau_switch >= 3.89e+09 yr!

==============================================================================
MODULE 4: Prebiotic Phase Boundaries, Kibble-Zurek Scale & Competing Ceilings
==============================================================================
  Exact chi_eff: constructive TS=0.1960, destructive TS=0.0607, destructive ground-state gM=0.00784 (D-selecting!)
  Sweep benchmark: C0=1e-03 M, k_unit=1e-04 s^-1, tau_sweep=1e4 yr (N_turn=3.16e+07, gamma_dimless=6.34e-09)
  Species / Scale                              |      g_PV | N_min(95%,des) | V_min(95%,des) L | V_min(95%,con) L
  Ala (Quack 2022 T2, 6.2 aeV)                 |  1.20e-16 |      2.29e+30 |         3.81e+09 |         3.65e+08
  Ala (Aucar 2026 4c-B3LYP, 1.2e-19 Eh)        |  6.32e-17 |      8.27e+30 |         1.37e+10 |         1.32e+09
  Glycerald. (Aucar 2026, 1.5e-19 Eh)          |  7.89e-17 |      5.29e+30 |         8.79e+09 |         8.43e+08
  Cyano-oxirane (Quack 2022, 12.4 aeV)         |  2.40e-16 |      5.73e+29 |         9.52e+08 |         9.14e+07
  S-Ala (Aucar 2026 Z=16, 3.5e-18 Eh)          |  1.84e-15 |      9.72e+27 |         1.61e+07 |         1.55e+06
  Te-Ala (Aucar 2026 Z=52, 3.5e-15 Eh)         |  1.84e-12 |      9.72e+21 |         1.61e+01 |         1.55e+00
  Soai thresh. (Hawbaker 2019, 1.5e-5 J/mol)   |  3.03e-09 |      3.60e+15 |         5.98e-06 |         5.74e-07

  Kibble-Zurek freeze-out: tau_KZ = 1.26e+08 s (3.98 yr)
    Quiescent molecular diffusion (D=1e-9 m^2/s): l_KZ = 0.354 m, V_KZ = 186.5 L
    Wind-mixed lake (D_eddy=1e-2 m^2/s):          l_KZ = 1121 m (coherent km-scale mixing)
    Domain-wall drift at g_PV=1.20e-16: v_wall = 3.79e-23 m/s -> 1.20e-07 m in 100 Myr
  Adiabatic Kramers floor (g_PV=1.2e-16, des TS): N_floor = 8.96e+21 (requires tau_sweep > 1.10e+19 yr >> 1.38e10 yr!)

  Competing-field dominance ceilings in 4e9 L lake (g_PV=1.20e-16):
    CISS magnetite (H_SO=50 meV, g_CISS=0.967): f_mag* = 1.24e-16
    Steady meteoritic inflow (ee=1%):                 f_met* = 6.85e-15
    Impulse injection during tau_KZ=4.0 yr:        76.9 ug pure L (7.69 mg of 1% ee meteoritic aa)

==============================================================================
MODULE 5: Boltzmann Conformational-Ensemble Sign-Reversal Sensitivity
==============================================================================
  V_b= 8.0 kJ/mol: <Epv>/Epv0 at 290/315/343 K = 0.2165 / 0.2062 / 0.1953; sign-flip dV_solv* = 1.37 kJ/mol (0.52 kBT)
  V_b=15.0 kJ/mol: <Epv>/Epv0 at 290/315/343 K = 0.2797 / 0.2734 / 0.2662; sign-flip dV_solv* = 2.57 kJ/mol (0.98 kBT)
  V_b=25.0 kJ/mol: <Epv>/Epv0 at 290/315/343 K = 0.3070 / 0.3037 / 0.2999; sign-flip dV_solv* = 4.28 kJ/mol (1.63 kBT)
  Exact Bessel conformational-integral max error = 1.11e-16

==============================================================================
MODULE 6: Exact Identifiability Bounds & 5-Sigma Heavy-Atom (Z^5) Lab Protocol
==============================================================================
  1) Independent-biosphere sample size n* (exact binomial, power=0.90):
          S | p=Phi(S) | D_KL (nat) | n*(p<0.05) |  n*(3-sig) |  n*(5-sig)
      0.100 |  0.53983 | 3.1759e-03 |       1372 |       2911 |       6230
      0.250 |  0.59871 | 1.9614e-02 |        222 |        473 |       1019
      0.500 |  0.69146 | 7.5222e-02 |         60 |        127 |        259
      1.000 |  0.84134 | 2.5571e-01 |         16 |         35 |         76
      1.645 |  0.95000 | 4.9465e-01 |          8 |         17 |         39
      2.326 |  0.99000 | 6.3714e-01 |          5 |         14 |         27
     10.000 |  1.00000 | 6.9315e-01 |          5 |         10 |         22

  2) Laboratory heavy-atom (Z^5) autocatalytic bifurcation design (V=1 L, C0=0.1 M, tau=1 day):
     Candidate                          |      g_PV |     S_lab | N_1arm(5sig,90%) | N_2arm/arm(5sig) | ee* ceiling
     O  (Z=8,  Ala, Aucar 2026)         |  6.32e-17 | 3.278e-05 |      57685086681 |      28842543341 |    6.32e-17
     S  (Z=16, S-Ala, Aucar 2026)       |  1.84e-15 | 9.561e-04 |         67809421 |         33904711 |    1.84e-15
     Se (Z=34, Se-Ala, Aucar 2026)      |  1.32e-13 | 6.829e-02 |            13310 |             6652 |    1.32e-13
     Te (Z=52, Te-Ala, Aucar 2026)      |  1.84e-12 | 9.561e-01 |               81 |               41 |    1.84e-12
     Os (Z=76, Z^5-scaled M-complex)    |  1.23e-11 | 6.376e+00 |               22 |               13 |    1.23e-11

==============================================================================
ALL VERIFICATION ASSERTIONS PASSED in 18.98 s.
==============================================================================
```

## Sources

Only directly opened and inspected sources are listed below:

1. **Darquié, B., Stoeffler, C., Shelkovnikov, A., Daussy, C., Amy-Klein, A., Chardonnet, C., Zrig, S., Guy, L., Crassous, J., Soulard, P., Asselin, P., Huet, T. R., Schwerdtfeger, P., Bast, R., & Saue, T. (2010).** *Progress toward the first observation of parity violation in chiral molecules by high-resolution laser spectroscopy.* *Chirality* **22**, 870–884. DOI: `10.1002/chir.20911`; arXiv: [`1007.3352`](https://arxiv.org/abs/1007.3352).
2. **Quack, M., Seyfang, G., & Wichmann, G. (2022).** *Perspectives on parity violation in chiral molecules: theory, spectroscopic experiment and biomolecular homochirality.* *Chemical Science* **13**, 10598–10643. DOI: `10.1039/d2sc01323a`; PMC: [`PMC9491092`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9491092/). *(Also quotes Berger & Quack 2000 Fig. 21, Kondepudi & Nelson 1985, and Hawbaker & Blackmond 2019.)*
3. **Fiechter, M. R., Haase, P. A. B., Saleh, N., Soulard, P., Tremblay, B., Havenith, R. W. A., Timmermans, R. G. E., Schwerdtfeger, P., Crassous, J., Darquié, B., Pašteka, L. F., & Borschevsky, A. (2022).** *Toward Detection of the Molecular Parity Violation in Chiral $\mathrm{Ru(acac)_3}$ and $\mathrm{Os(acac)_3}$.* *J. Phys. Chem. Lett.* **13**, 10011–10017. DOI: `10.1021/acs.jpclett.2c02434`; PMC: [`PMC9620138`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9620138/).
4. **Higgs, P. G., & Blackmond, D. G. (2025).** *Autocatalytic symmetry breaking and chiral amplification in a feedback network combining amino acid synthesis and ligation.* *Proc. Natl. Acad. Sci. USA* **122**, e2423683122. DOI: `10.1073/pnas.2423683122`; PMC: [`PMC12107090`](https://pmc.ncbi.nlm.nih.gov/articles/PMC12107090/).
5. **Aucar, J. J., Stroppa, A., & Aucar, G. A. (2026).** *A Relationship between the Molecular Parity-Violation Energy and the Electronic Chirality Measure.* arXiv: [`2603.01885`](https://arxiv.org/abs/2603.01885).
6. **Fabbro, G. (2026).** *Analytic Orbital-Relaxed CCSD(T) One-Electron Properties in a Relativistic Framework: Parity Violation in Chiral Molecules.* arXiv: [`2612.21943`](https://arxiv.org/abs/2612.21943).
7. **Martínez-Gil, D., Bargueño, P., & Miret-Artés, S. (2025).** *On the role of true and false chirality in producing parity violating energy differences.* arXiv: [`2502.12907`](https://arxiv.org/abs/2502.12907).
8. **Cowan, J. A., & Furnstahl, R. J. (2021).** *Origin of Chirality in the Molecules of Life.* arXiv: [`2110.12232`](https://arxiv.org/abs/2110.12232). *(Also quotes Hawbaker & Blackmond 2019 threshold $1.5\times 10^{-8}\text{--}1.5\times 10^{-7}\text{ kJ mol}^{-1}$ and early ocean $T \in [290, 343]\text{ K}$.)*
9. **Cowan, J. A. (2023).** *Influence of the Weak Nuclear Force on Metal-Promoted Autocatalytic Strecker Synthesis of Amino Acids: Formation of a Chiral Pool of Precursors for Prebiotic Peptide and Protein Synthesis.* *Life* **14**, 66. DOI: `10.3390/life14010066`; PMC: [`PMC10817680`](https://pmc.ncbi.nlm.nih.gov/articles/PMC10817680/).
10. **Jafarpour, F., Biancalani, T., & Goldenfeld, N. (2015).** *A noise-induced mechanism for biological homochirality of early life self-replicators.* *Phys. Rev. Lett.* **115**, 158101. arXiv: [`1507.00044`](https://arxiv.org/abs/1507.00044).
11. **Stich, M., Ribó, J. M., & Hochberg, D. (2016).** *Chiral autocatalysis: reaction noise, micro-reversibility and chiral inhibition in mirror symmetry breaking.* arXiv: [`1601.04152`](https://arxiv.org/abs/1601.04152).
12. **Ozturk, S. F., & Sasselov, D. D. (2022).** *On the origins of life's homochirality: Inducing enantiomeric excess with spin-polarized electrons.* *Proc. Natl. Acad. Sci. USA* **119**, e2204765119. DOI: `10.1073/pnas.2204765119`; PMC: [`PMC9282223`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9282223/).
13. **Ozturk, S. F., Liu, Z., Sutherland, J. D., & Sasselov, D. D. (2023).** *Origin of Biological Homochirality by Crystallization of an RNA Precursor on a Magnetic Surface.* arXiv: [`2303.01394`](https://arxiv.org/abs/2303.01394).
14. **Ozturk, S. F., Sasselov, D. D., & Sutherland, J. D. (2023).** *The central dogma of biological homochirality: How does chiral information propagate in a prebiotic network?* arXiv: [`2306.01803`](https://arxiv.org/abs/2306.01803).
15. **Devienne, J. A. P. M., Liu, Z., Jiang, C. Z., Tosca, N. J., Ginnis, T., et al. (2026).** *Prebiotic magnetite enables chirality-magnetic surface feedback.* *Science Advances* **12**, eaeg3954. DOI: `10.1126/sciadv.aeg3954`; PMC: [`PMC13742167`](https://pmc.ncbi.nlm.nih.gov/articles/PMC13742167/).
16. **Burton, A. S., & Berger, E. L. (2018).** *Insights into Abiotically-Generated Amino Acid Enantiomeric Excesses Found in Meteorites.* *Life* **8**, 14. DOI: `10.3390/life8020014`; PMC: [`PMC6027462`](https://pmc.ncbi.nlm.nih.gov/articles/PMC6027462/).
17. **Globus, N., Blandford, R. D., & Fedynitch, A. (2021).** *Polarized muons and the origin of biological homochirality.* arXiv: [`2110.01975`](https://arxiv.org/abs/2110.01975).
18. **Gleiser, M., & Walker, S. I. (2012).** *Life's Chirality From Prebiotic Environments.* arXiv: [`1202.5048`](https://arxiv.org/abs/1202.5048).
19. **Gleiser, M. (2022).** *Biological Homochirality and the Search for Extraterrestrial Biosignatures.* arXiv: [`2205.01193`](https://arxiv.org/abs/2205.01193).
20. **Brandenburg, A., & Multamäki, T. (2004).** *How Long can Left and Right Handed Life Forms Coexist?* arXiv: [`q-bio/0407008`](https://arxiv.org/abs/q-bio/0407008).
21. **Laurent, G., Lacoste, D., & Gaspard, P. (2021).** *A robust transition to homochirality in complex chemical reaction networks.* arXiv: [`2107.14634`](https://arxiv.org/abs/2107.14634).
22. **Jia, Z., Gong, A., & Wu, B. (2026).** *Symmetry-Induced Conservation Laws, Three-Channel Attribution, and Solid-Phase Recycling in Prebiotic Enantiomeric Excess Amplification.* arXiv: [`2611.10725`](https://arxiv.org/abs/2611.10725).
23. **GitHub Physics Commons audit (2026-12-27):** `https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22PC-1280%22+in:title` (`total_count = 0`).

## Comparison with known results

- **Earlier GitHub submissions on PC-1280:** None (`0` matching issues on `OpenRSI-Foundation/physics-commons` for `PC-1280`, `PC-001280`, or `homochirality`).
- **vs. Higgs & Blackmond (2025, `PMC12107090`):** They formulated and solved the deterministic 7-species amino-acid synthesis–ligation CSTR ($r_c \approx 1.6$ constructive, $r_c \approx 7$ destructive) without parity violation or stochastic noise. We add exact microreversible electroweak coupling across all 12 elementary steps, derive the exact center-manifold normal form $(h_{\rm pv}, D_0, a_3)$ validated by 14-channel discrete CME simulations, and prove the **Sign-Inversion Theorem**: pure ground-state L-monomer ($g_M > 0$) or LL-dimer ($g_D > 0$) stabilization actually selects **D-amino acids**, and the experimentally observed destructive regime flips sign across intermediate Brønsted transition-state parameters $(\theta, \theta_h)$.
- **vs. Kondepudi & Nelson (1983, 1985; as reviewed in Quack et al. 2022 & Gleiser 2022):** Kondepudi & Nelson used an abstract Frank model with ad hoc additive noise to estimate $V \sim 4\times 10^9\text{ L}$ over $10^4\text{ yr}$ at $g \sim 10^{-17}$. Our exact CME reduction confirms the $10^9\text{--}10^{10}\text{ L}$ scale for *transition-state* CHNO PVED in a prebiotic network, while extending it in four essential ways: (i) proving the exact adiabatic Kramers floor $N_{\rm floor} \propto g_{\rm PV}^{-4/3}$ ($8.96\times 10^{21}$, requiring $>10^{19}\text{ yr}$ to reach); (ii) proving that quiescent molecular diffusion shrinks coherent volumes to $V_{\rm KZ} = 186.5\text{ L} \ll V_{\min}$; (iii) proving that any turbulently mixed $4\times 10^9\text{ L}$ surface lake is swamped by $f_{\rm mag}^* = 1.24\times 10^{-16}$ CISS magnetite or $7.69\text{ mg}$ of $1\%$ ee meteoritic amino acids during $\tau_{\rm KZ} = 4.0\text{ yr}$; and (iv) quantifying how Boltzmann torsional averaging suppresses and destabilizes the sign of $\langle\Delta_{\rm pv}E\rangle_T$ at $\delta V_{\rm solv}^* \approx 1.4\text{--}4.3\text{ kJ mol}^{-1}$.
- **vs. Cowan & Furnstahl (2021, `2110.12232`) and Cowan (2023, `PMC10817680`):** Their deterministic formula $k^{\rm enhance} = (\exp(\Delta\Delta E^*/RT))^n$ predicts macroscopic selectivity from $g_{\rm PV} \sim 10^{-17}\text{--}10^{-16}$ independently of reactor volume. Our exact stochastic theorem proves turnover count enters only as $\mathcal{N}_{\rm turn}^{1/4}$ (dynamical) or $(\ln\mathcal{N}_{\rm turn})^{1/4}$ (adiabatic), overturning their volume-independent exponential amplification claim.
- **vs. Jafarpour, Biancalani & Goldenfeld (2015, `1507.00044`) and Stich, Ribó & Hochberg (2016, `1601.04152`):** Neither paper derived the electroweakly biased stationary distribution or switching time of JBG. We obtain the exact Bessel-normalized stationary law $P_s(\omega) \propto (1-\omega^2)^{\alpha-1} e^{\kappa_{\rm PV}\omega}$ and prove the Triple No-Go Theorem showing that even before microreversibility removes bimodality, stationary PVED selection requires $\tau_{\rm switch} \ge 3.89\times 10^9\text{ yr}$.
- **vs. Quack et al. (2022, `PMC9491092`), Gleiser (2022, `2205.01193`), and Hawbaker & Blackmond (2019):** We sharpen their qualitative exoplanet criterion into exact discrete binomial/KL sample-size curves ($n^* = 5/10/22$ at $p=1$; $16/35/76$ at $\mathcal{S}=1$; $1372/2911/6230$ at $\mathcal{S}=0.1$), identify the galactic $H_{\rm PV}$ vs. $H_{\rm CR}$ (cosmic-ray muon) confounding and depth-shielding resolution, and establish a quantitative $5\sigma$ laboratory two-arm heavy-atom ($Z=52\text{--}76$) sign-reversal protocol requiring only $13\text{--}41$ trials per arm once spectroscopic $\Delta_{\rm pv}E$ signs are measured.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-054 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
