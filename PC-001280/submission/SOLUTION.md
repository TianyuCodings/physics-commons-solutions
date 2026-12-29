# PC-001280: Causal Role of Electroweak Molecular Parity Violation in Biological Homochirality

## Result

We present a microreversibly consistent stochastic-kinetic, spatial-mixing, conformational, and statistical-identifiability analysis of whether electroweak parity-violating energy differences ($\Delta_{\rm pv}E$) can reproducibly select the observed terrestrial handedness (L-amino acids, D-sugars) in the prebiotically plausible 7-species amino-acid synthesis and dipeptide ligation CSTR of Higgs & Blackmond (*PNAS* **122**, e2423683122, 2025) and in multiplicative-noise autocatalysis (Jafarpour, Biancalani & Goldenfeld, *PRL* **115**, 158101, 2015), using relativistic *ab initio* ground-state PVEDs (Quack, Seyfang & Wichmann 2022; Aucar, Stroppa & Aucar 2026) and published competing chiral biases.

**Conditionality of selected handedness and volume bounds:** All baseline minimum volumes ($3.81\times 10^9\text{--}1.37\times 10^{10}\text{ L}$ destructive; $3.65\times 10^8\text{--}1.32\times 10^9\text{ L}$ constructive) and the predicted **L-amino-acid** selection are **conditional on an assumed, uncalculated transition-state bias**—specifically, applying the computed ground-state molecular PVED magnitude as the catalytic transition-state shift ($g_2^\ddagger = +g_{\rm PV}$ destructive; $g_1^\ddagger = +g_{\rm PV}$ constructive). With **unshifted transition states** ($g_1^\ddagger = g_2^\ddagger = g_{\rm hom}^\ddagger = 0$), applying the same L-stabilizing molecular PVED solely as a monomer ground-state shift ($g_M = +g_{\rm PV} > 0$) instead favors **D-amino acids** and requires **$59.98\times$ ($\approx 60\times$) more volume** in the destructive regime ($2.28\times 10^{11}\text{--}8.23\times 10^{11}\text{ L}$; $21.50\times$ more in the constructive regime), while an LL-stabilizing homodimer ground-state shift ($g_D = +g_{\rm PV} > 0$) **also favors D** ($1.37\times$ more volume destructive; $6.34\times$ constructive). **Thus, this work does not yet determine whether the calculated electroweak bias selects L rather than D**; fixing the selected sign requires relativistic *ab initio* calculations of $\Delta_{\rm pv}G^\ddagger$ for the diastereomeric transition states in aqueous solvent.

Our five quantitative findings are:

1. **Microreversible Electroweak Sign-Inversion Theorem (Higgs–Blackmond 2025 CSTR):** Imposing exact detailed balance ($K_L/K_D = e^{2g_M}$) on all 12 elementary reactions and projecting onto the critical slow mode at the supercritical pitchfork ($r_c = 1.658755$ constructive; $r_c = 6.917183$ destructive) cancels the catalytic $+H_* M_*(k_{1b}+k_{2b})g_M$ term identically against homodimer ligation, leaving strictly negative sensitivities $\partial h_{\rm pv}/\partial g_M = -\frac{\phi^2 M_*}{A_x+\phi} < 0$ and $\partial h_{\rm pv}/\partial g_D = -\frac{\phi H_* B_{xy}}{A_x+\phi} < 0$ in *both* regimes. Pure ground-state L-monomer ($g_M > 0$) or LL-dimer ($g_D > 0$) stabilization with unshifted transition states therefore selects **D-amino acids**, directly confirmed by 14-channel discrete CME sweeps (constructive $g_M=10^{-3}$: $P_{\rm pred}(L)=0.1233$ vs. $P_{\rm emp}(L)=0.1283\pm 0.0137$, $z=+0.37$; destructive $g_M=4\times 10^{-3}$: $0.0822$ vs. $0.0917\pm 0.0118$, $z=+0.81$; destructive $g_D=7.5\times 10^{-4}$: $0.0420$ vs. $0.0467\pm 0.0086$, $z=+0.54$). Under Brønsted/Hammond interpolation in the destructive regime, the net $g_M$ coefficient changes sign across $(\theta,\theta_h)\in[0,1]^2$ ($+1.18\times 10^{-4}$ at $0.5$ vs. $-4.16\times 10^{-4}$ at $0.6$).

2. **Linearized Supercritical Pitchfork Passage Law, Kondepudi–Nelson Correspondence, & Adiabatic Floor:** Projecting the 14-channel CME onto the slow mode gives $D_{\rm CME} = D_0/N_0$ ($D_0 = 1.0561\times 10^{-3}$ constructive; $1.0908\times 10^{-3}$ destructive). For a **linearly ramped supercritical pitchfork passage** $\mu(\tilde{t}) = \gamma\tilde{t}$ ($\tilde{t}_0 \to -\infty$) in the linearized regime $\Lambda \equiv \gamma/(a_3 D_{\rm CME}) \gg 1$, the non-autonomous Fokker–Planck equation yields the **Kondepudi–Nelson slow-passage selection law** $P_+ = \Phi(\mathcal{S}) = \frac{1}{2}[1+\operatorname{erf}(\mathcal{S}/\sqrt{2})]$ with $\mathcal{S} = \frac{h_{\rm eff}}{\sqrt{D_{\rm CME}}}(\pi/\gamma)^{1/4}$ (verified against 7-species discrete CME sweeps to $|z| \le 0.97$; starting at $\tilde{t}_0=0, u(0)=0$ reduces $\mathcal{S}$ by $1/\sqrt{2}$). With $\gamma = \Delta\tilde{\mu}/\mathcal{N}_{\rm turn}$ ($\mathcal{N}_{\rm turn} = k_{\rm unit}\tau_{\rm sweep}$), specifically within this linearized supercritical pitchfork passage ($\Lambda \gg 1$),
   $$N_{0,\min} = \frac{z_{0.95}^2}{\chi_{\rm eff}^2\,g_{\rm PV}^2}\sqrt{\frac{2\phi}{\pi\,\mathcal{N}_{\rm turn}}},$$
   scaling as $g_{\rm PV}^{-2}\,\mathcal{N}_{\rm turn}^{-1/2}$ ($\mathcal{S} \propto \mathcal{N}_{\rm turn}^{1/4}$)—ruling out applying Cowan & Furnstahl's (2021) and Cowan's (2023) deterministic, volume-independent exponential formula $(\exp(\Delta\Delta E^*/RT))^n$ to finite-volume supercritical pitchfork symmetry breaking. At $C_0 = 10^{-3}\text{ M}$, $k_{\rm unit} = 10^{-4}\text{ s}^{-1}$, $\tau_{\rm sweep} = 10^4\text{ yr}$ ($\mathcal{N}_{\rm turn} = 3.16\times 10^7$), **conditional on the assumed transition-state bias $g_2^\ddagger = +g_{\rm PV}$** (destructive, $\chi_{\rm eff}^{g_2^\ddagger}=0.0607$, L-selecting), $95\%$ selection needs $V_{\min} = 3.81\times 10^9\text{ L}$ (Quack 2022 Ala, $6.2\text{ aeV}$, $g_{\rm PV}=1.20\times 10^{-16}$), $1.37\times 10^{10}\text{ L}$ (Aucar 2026 Ala, $1.2\times 10^{-19}\,E_h$), and $8.79\times 10^9\text{ L}$ (Aucar 2026 glyceraldehyde, $1.5\times 10^{-19}\,E_h$); with **unshifted transition states**, pure $g_M=+g_{\rm PV}$ requires **$59.98\times$ more volume** ($2.28\times 10^{11}\text{ L}$, $8.23\times 10^{11}\text{ L}$, $5.27\times 10^{11}\text{ L}$) and selects **D**, while pure $g_D=+g_{\rm PV}$ requires $1.37\times$ more ($5.20\times 10^9\text{--}1.88\times 10^{10}\text{ L}$) and also selects **D**. For ultra-slow adiabatic sweeps ($\Lambda \ll 1$), cubic saturation caps selection at a floor $N_{\rm floor} \propto g_{\rm PV}^{-4/3}(\ln(1/\Lambda))^{-1/3}$: $8.96\times 10^{21}$ ($\tau_{\rm sweep} > 1.10\times 10^{19}\text{ yr}$) under assumed $g_2^\ddagger$, or $1.37\times 10^{23}$ ($\tau_{\rm sweep} > 1.69\times 10^{20}\text{ yr}$, D-selecting) under unshifted-TS $g_M$.

3. **Exact CME-Derived Biased SDE, Stationary Law & Triple No-Go Theorem for JBG (2015):** From the 4-channel discrete CME of Jafarpour, Biancalani & Goldenfeld (2015) with $k_a^{L,D} = k_a(1 \pm g_{\rm PV})$ and fast-variable elimination ($a^* k_a = k_d + O(N_{\rm ch}^{-1})$, chiral population $N_{\rm ch} = N(1 - \frac{k_d}{k_a c})$), the exact biased Itô SDE is $d\omega = [-\frac{2\alpha k_d}{N_{\rm ch}}\omega + \frac{\kappa_{\rm PV} k_d}{N_{\rm ch}}(1-\omega^2)]dt + \sqrt{\frac{2 k_d}{N_{\rm ch}}(1-\omega^2)}\,dW_t$ with $\alpha = V k_n / k_a$ and $\kappa_{\rm PV} = N_{\rm ch} g_{\rm PV}$. Its exact zero-flux stationary density is $P_s(\omega) = \mathcal{N}(1-\omega^2)^{\alpha-1}e^{\kappa_{\rm PV}\omega}$ with $\mathcal{N}^{-1} = \sqrt{\pi}\,\Gamma(\alpha)(2/\kappa_{\rm PV})^{\alpha-1/2} I_{\alpha-1/2}(\kappa_{\rm PV})$ (zero-flux residual $0.00$, Bessel error $5.6\times 10^{-12}$, validated against exact 2D discrete CME null eigenvectors to $0.0019\text{--}0.0059$ across $k_a c \gg k_d$ and $k_a c = 2 k_d, 3 k_d$). PVED selection fails by a triple obstruction: (i) bimodality requires $\alpha = V k_n / k_a < 1$; (ii) $95\%$ stationary bias at $g_{\rm PV} = 1.20\times 10^{-16}$ needs $N_{\rm ch} \ge 1.23\times 10^{16}$ (first-hit from $\omega_0=0$ needs $2\times$: $2.46\times 10^{16}$), giving an exact biased backward-FP switching time $\tau_{\kappa_{95}}(-1\to 0) = 2.17\times 10^9\text{ yr}$ at $\alpha=0.05, k_d=1\text{ s}^{-1}$ (symmetric baseline $4.01\times 10^9\text{ yr}$, lower bound $3.89\times 10^9\text{ yr}$); and (iii) microreversibility (Stich, Ribó & Hochberg 2016) destroys bimodality for $N \gg 1$.

4. **Kibble–Zurek Spatial Mixing, Competing-Bias Ceilings & Conformational Cancellation:** During $\tau_{\rm KZ} = \gamma_{\rm phys}^{-1/2} = 3.98\text{ yr}$, aqueous diffusion ($D_{\rm mol}=10^{-9}\text{ m}^2\text{ s}^{-1}$) mixes only $\ell_{\rm KZ}=0.354\text{ m}$ ($V_{\rm KZ}=186.5\text{ L} \ll V_{\min}$), with wall drift $1.20\times 10^{-7}\text{ m}$ over $10^8\text{ yr}$. A wind-mixed lake ($D_{\rm eddy}=10^{-2}\text{ m}^2\text{ s}^{-1}$, $\ell_{\rm KZ}=1.12\text{ km}$, $4\times 10^9\text{ L}$) is overwhelmed by CISS magnetite ($H_{\rm SO}=50\text{ meV}$, $g_{\rm CISS}=0.967$, Ozturk & Sasselov 2022) at surface fraction $f_{\rm mag}^*=1.24\times 10^{-16}$, steady $1\%$ ee meteoritic inflow at $f_{\rm met}^*=6.85\times 10^{-15}$ (assumed $g_2^\ddagger$) or $8.85\times 10^{-16}$ (unshifted-TS $g_M$), or a single impulse of **$76.9\ \mu\text{g}$ pure L-alanine ($7.69\text{ mg}$ of $1\%$ ee meteoritic aa)** during $\tau_{\rm KZ}=4.0\text{ yr}$ (**$9.93\ \mu\text{g}$ / $0.99\text{ mg}$** for $g_M$). For zwitterionic L-alanine's carboxylate torsion (Quack et al. 2022, Fig. 21: $\alpha_{\min}=60^\circ$, $\alpha_z=50^\circ$), $\langle E_{\rm pv}\rangle_T/E_{\rm pv,0} = \sin(2(\alpha_{\min}-\alpha_z))\,I_1(\beta V_b/2)/I_0(\beta V_b/2)$ reduces $|\langle E_{\rm pv}\rangle_T|$ to $0.20\text{--}0.31\,E_{\rm pv,0}$ ($T\in[290,343]\text{ K}$) and flips sign at solvation shift $\delta V_{\rm solv}^*=1.37\text{--}4.28\text{ kJ mol}^{-1}$ ($0.52\text{--}1.63\,k_B T$).

5. **Quantitative Identifiability Bounds & $5\sigma$ Heavy-Atom Lab Protocol:** Distinguishing $H_{\rm PV}$ ($p=\Phi(\mathcal{S})$) from $H_0$ ($p=1/2$) at $90\%$ power requires $n^* = 5/10/22$ independent biospheres ($\alpha=0.05/3\sigma/5\sigma$) at $p=1$, rising to $16/35/76$ at $\mathcal{S}=1$ and $1372/2911/6230$ at $\mathcal{S}=0.1$. Because terrestrial amino acids and sugars cross-couple ($n_{\rm eff}=1$) and Solar-System concordance is confounded by UV-CPL ($H_{\rm astro}$) and cosmic-ray muons ($H_{\rm CR}$), separation requires depth-shielded vs. surface extraterrestrial chirality profiles or a $5\sigma$ laboratory two-arm heavy-atom ($Z^5$) sign-reversal CSTR ($V=1\text{ L}$, $C_0=0.1\text{ M}$, $\tau_{\rm sweep}=1\text{ day}$, conditional on an $O(g_{\rm PV})$ constructive TS bias $g_1^\ddagger=g_{\rm PV}$): O-alanine ($Z=8$) needs $5.77\times 10^{10}$ trials, whereas Te-alanine ($Z=52$, Aucar et al. 2026) and $Z^5$-scaled Os complexes ($Z=76$) need **$81$ ($41$/arm) and $22$ ($13$/arm) trials** at $\mathrm{ee}^*\lesssim 10^{-12}\text{--}10^{-11}$ once spectroscopy anchors the $\Delta_{\rm pv}E$ sign.

## Claim

improvement of the published record

## Which open part

This work advances the open questions posed in Darquié et al. (2010, Sec. I & Sec. IX) and restated in Quack, Seyfang & Wichmann (2022, `PMC9491092`, Sec. 5–6) and Higgs & Blackmond (2025, `PMC12107090`, Discussion):

1. **Microreversible CME-to-normal-form reduction:** We add exact microreversible electroweak coupling and 14-channel CME noise reduction to the deterministic Higgs–Blackmond (2025) prebiotic network, proving the ground-state Sign-Inversion Theorem, mapping the linearized supercritical pitchfork passage explicitly to Kondepudi–Nelson (1983/1984/1985) plus its nonlinear crossover $\Lambda$ to an adiabatic Kramers floor, and deriving the exact CME-consistent biased SDE, stationary law, and switching-time bounds for JBG (2015).
2. **Environmental & conformational constraints:** We unify Kibble–Zurek freeze-out mixing, CISS magnetite and meteoritic-infall ceilings, and Boltzmann torsional sign-reversal bounds to delimit where CHNO PVED fails.
3. **Quantitative identifiability:** We replace qualitative exoplanet heuristics with exact discrete binomial/KL sample-size curves, a four-hypothesis confounding decomposition ($H_0, H_{\rm PV}, H_{\rm astro}, H_{\rm CR}$), and a $5\sigma$ heavy-atom ($Z^5$) two-arm laboratory protocol.

**What remains open:** (i) Direct spectroscopic observation of molecular $\Delta_{\rm pv}E$ (Darquié et al. 2010; Quack et al. 2022; Fiechter et al. 2022); (ii) 4-component relativistic *ab initio* calculations of $\Delta_{\rm pv}G^\ddagger$ for the diastereomeric transition states of prebiotic amino-acid/peptide catalysis in aqueous solvent—without which even the selected sign (L vs. D) remains undetermined; and (iii) astrobiological sampling of independent biospheres or execution of a heavy-atom ($Z \ge 52$) sign-reversal laboratory experiment.

## Derivation

### 1. Microreversible Electroweak Coupling in the Higgs–Blackmond (2025) 7-Species CSTR

Consider the 7-species amino-acid synthesis and ligation CSTR of Higgs & Blackmond (*PNAS* **122**, e2423683122, 2025, Scheme 2) in volume $V$ with feedstock concentration $C_0$, reference molecule number $N_0 = C_0 N_A V$, dimensionless concentrations $(a, \ell, d, p, q, m_1, m_2) = ([A],[L],[D],[LL],[DD],[LD],[DL])/C_0$, dimensionless time $\tilde{t} = C_0 k_{\rm homo} t$ ($C_0 k_{\rm homo} = 1$), and dilution rate $\phi = \phi_{\rm phys}/(C_0 k_{\rm homo})$:

- **Dimer-catalyzed reversible monomer synthesis/breakdown:**
  $$A + LL \underset{k_{1b}^L}{\overset{k_{1f}^L}{\rightleftharpoons}} L + LL, \qquad A + DD \underset{k_{1b}^D}{\overset{k_{1f}^D}{\rightleftharpoons}} D + DD,$$
  $$A + LL \underset{k_{2b}^{D|LL}}{\overset{k_{2f}^{D|LL}}{\rightleftharpoons}} D + LL, \qquad A + DD \underset{k_{2b}^{L|DD}}{\overset{k_{2f}^{L|DD}}{\rightleftharpoons}} L + DD.$$
- **Irreversible dimer ligation ($R \equiv k_{\rm hetero}/k_{\rm homo}$):**
  $$L + L \xrightarrow{k_{\rm homo}^L} LL, \qquad D + D \xrightarrow{k_{\rm homo}^D} DD, \qquad L + D \xrightarrow{k_{LD}} LD, \qquad D + L \xrightarrow{k_{DL}} DL.$$

In the mirror-symmetric limit, $k_{1f}/k_{1b} = k_{2f}/k_{2b} = K$. In the **constructive** regime ($K \gg 1$, inflow of $A$ at $\phi$, $\phi_{\rm ch} = 0$), $k_{1f} = r k_{2f}$; in the **destructive** regime ($K \ll 1$, experimentally realized by Yu et al. as cited in Higgs & Blackmond 2025; racemic $L, D$ inflow at $\phi_{\rm ch} = \phi/2$ each), $k_{2b} = r k_{1b}$. With the published parameters ($R=4$, $k_{\rm ref}=10$, $\phi=0.1$, $K=100$ constructive, $K=0.01$ destructive), the exact thresholds are $r_c = 1.658755$ (Fig. 2: $\approx 1.6$) and $r_c = 6.917183$ (Fig. 3: $\approx 7$).

Introducing antisymmetric electroweak free-energy shifts ($g > 0$ stabilizes L/LL-associated states or transition states):
$$G^\circ(L,D) = G_M^\circ \mp k_B T\, g_M, \qquad G^\circ(LL,DD) = G_D^\circ \mp k_B T\, g_D,$$
$$G_1^{\ddagger,(L,D)} = G_1^\ddagger \mp k_B T\, g_1^\ddagger, \qquad G_2^{\ddagger,(D|LL,\,L|DD)} = G_2^\ddagger \mp k_B T\, g_2^\ddagger, \qquad G_{\rm hom}^{\ddagger,(L,D)} = G_{\rm hom}^\ddagger \mp k_B T\, g_{\rm hom}^\ddagger,$$
plus inflow asymmetry $\phi_{L,D}^{\rm in} = \phi_{\rm ch}(1 \pm g_{\rm in})$, Eyring transition-state theory fixes all rates microreversibly:
$$k_{1f}^{L,D} = k_{1f} e^{\pm(g_1^\ddagger - g_D)}, \quad k_{1b}^{L,D} = k_{1b} e^{\pm(g_1^\ddagger - g_M - g_D)},$$
$$k_{2f}^{D|LL,\,L|DD} = k_{2f} e^{\pm(g_2^\ddagger - g_D)}, \quad k_{2b}^{D|LL,\,L|DD} = k_{2b} e^{\pm(g_2^\ddagger + g_M - g_D)}, \quad k_{\rm homo}^{L,D} = k_{\rm homo} e^{\pm(g_{\rm hom}^\ddagger - 2 g_M)}.$$
Wegscheider loop identities hold identically: $k_{1f}^L/k_{1b}^L = k_{2f}^{L|DD}/k_{2b}^{L|DD} = K e^{+g_M}$ and $K_L/K_D = e^{2g_M} = \exp(\Delta_{\rm pv} G_M / k_B T)$, while $L+D \to LD, DL$ cancels from $x \equiv (\ell - d)/2$.

#### Exact Center-Manifold Projection & Sign-Inversion Theorem (Theorem 1)

At the racemic steady state $(a_*, M_*, H_*)$ with $H_* = k_{\rm homo} M_*^2/\phi$ and net driving flux $J_{\rm net} \equiv a_* - M_*/K$ ($>0$ constructive, $<0$ destructive), linearizing $\mathbf{z} = (x, y)^T = (\frac{\ell-d}{2}, \frac{p-q}{2})^T$ yields $\dot{\mathbf{z}} = \mathbf{J}\mathbf{z} + \mathbf{b}_{\rm pv}$ with
$$\mathbf{J} = \begin{pmatrix} -A_x & B_{xy} \\ B_{yx} & -\phi \end{pmatrix}, \quad A_x = (k_{1b}+k_{2b})H_* + 4k_{\rm homo}M_* + \phi, \quad B_{xy} = (k_{1f}-k_{2f})J_{\rm net}, \quad B_{yx} = 2k_{\rm homo}M_*,$$
$$b_x = \phi_{\rm ch} g_{\rm in} + H_* J_{\rm net}\big[k_{1f}(g_1^\ddagger - g_D) - k_{2f}(g_2^\ddagger - g_D)\big] + H_* M_*(k_{1b}+k_{2b})g_M - 2k_{\rm homo}M_*^2(g_{\rm hom}^\ddagger - 2g_M), \quad b_y = k_{\rm homo}M_*^2(g_{\rm hom}^\ddagger - 2g_M).$$
At criticality ($\det\mathbf{J} = 0 \iff B_{xy} B_{yx} = A_x \phi$), the biorthogonal critical eigenvectors are $\mathbf{v}_R = (1, B_{yx}/\phi)^T$ and $\mathbf{w}_L^T = \frac{1}{A_x+\phi}(\phi, B_{xy})$ ($\lambda_+=0$, $\lambda_-=-(A_x+\phi)<0$). Projecting $u \equiv \mathbf{w}_L^T \mathbf{z}$ gives $h_{\rm pv} = \mathbf{w}_L^T \mathbf{b}_{\rm pv}$. Because $B_{xy} = \frac{A_x\phi}{2 k_{\rm homo} M_*}$, the $4k_{\rm homo}M_*$ term in $A_x$ cancels $-2\phi$ in $B_{xy}-2\phi$, leaving $\mathbf{w}_L^T(-2k_{\rm homo}M_*^2, k_{\rm homo}M_*^2)^T = \frac{\phi M_*[(k_{1b}+k_{2b})H_* + \phi]}{2(A_x+\phi)}$. The $(k_{1b}+k_{2b})H_* M_* g_M$ contributions from catalysis and ligation cancel identically, proving:

$$\boxed{h_{\rm pv} = \frac{\phi}{A_x + \phi}\!\left[\phi_{\rm ch} g_{\rm in} + H_* J_{\rm net}\big(k_{1f} g_1^\ddagger - k_{2f} g_2^\ddagger\big) - H_* B_{xy}\,g_D + \frac{M_*\big((k_{1b}+k_{2b})H_* + \phi\big)}{2}\,g_{\rm hom}^\ddagger - \phi M_*\,g_M\right].}$$

**Physical corollaries & unshifted-TS volume penalties:**
- With unshifted transition states ($g_1^\ddagger = g_2^\ddagger = g_{\rm hom}^\ddagger = 0$), pure L-monomer ($g_M > 0$) or LL-dimer ($g_D > 0$) stabilization yields $h_{\rm pv} < 0$ (**selecting D-amino acids**) in *both* regimes, because lowering a reactant ground state raises the activation barrier to form/operate the $LL$ catalyst.
- Because $c_{g_M}$ suffers exact catalytic–ligation cancellation, required reactor volumes ($V_{\min} \propto c_h^{-2}$) increase by $V_{\min}(g_M)/V_{\min}(g_2^\ddagger) = \mathbf{59.98\times}$ and $V_{\min}(g_D)/V_{\min}(g_2^\ddagger) = \mathbf{1.37\times}$ in the destructive regime (and $21.50\times$, $6.34\times$ vs. $g_1^\ddagger$ in the constructive regime).
- Under Hammond/Brønsted interpolation ($g_1^\ddagger = g_D + \theta g_M$, $g_2^\ddagger = g_D - \theta g_M$, $g_{\rm hom}^\ddagger = 2(1-\theta_h)g_M + \theta_h g_D$), the destructive-regime $g_M$ bracket flips sign across $(\theta,\theta_h)\in[0,1]^2$ ($+1.18\times 10^{-4}$ at $0.5$ vs. $-4.16\times 10^{-4}$ at $0.6$).

#### Exact Kramers–Moyal CME Diffusion Matrix

Summing propensity-weighted stoichiometric jumps over all 14 channels at the racemic steady state (heterodimerization contributes zero to $\Delta x, \Delta y$; homodimerization $2L\to LL$ contributes $S_{xy}=-k_{\rm homo}M_*^2$), the scaled diffusion matrix $\mathbf{S} = N_0\mathbf{\Sigma}$ is
$$S_{xx} = \frac{H_*}{2}\big[(k_{1f}+k_{2f})a_* + (k_{1b}+k_{2b})M_*\big] + 2k_{\rm homo}M_*^2 + \frac{\phi}{2}M_* + \frac{\phi_{\rm ch}}{2}, \qquad S_{xy} = -k_{\rm homo}M_*^2, \qquad S_{yy} = \frac{k_{\rm homo}}{2}M_*^2 + \frac{\phi}{2}H_*.$$
Projecting onto $u = \mathbf{w}_L^T\mathbf{z}$ gives the 1D slow-mode Itô SDE near the supercritical pitchfork:
$$du = \big(\mu(\tilde{t})\,u - a_3 u^3 + h_{\rm pv}\big)\,d\tilde{t} + \sqrt{2 D_{\rm CME}}\,dW_{\tilde{t}}, \qquad D_{\rm CME} = \frac{D_0}{N_0}, \qquad D_0 \equiv \frac{1}{2}\mathbf{w}_L^T \mathbf{S} \mathbf{w}_L.$$
Critical constants: **constructive** ($r_c=1.658755$, $\lambda_-=-0.4683$, $d\mu/dr=0.08900$, $a_3=28.65$, $D_0=1.0561\times 10^{-3}$, $\chi_{\rm eff}^{g_1^\ddagger}=0.1960$ L, $\chi_{\rm eff}^{g_M}=0.04226$ D, $\chi_{\rm eff}^{g_D}=0.07782$ D); **destructive** ($r_c=6.917183$, $\lambda_-=-1.4250$, $d\mu/dr=0.004330$, $a_3=47.32$, $D_0=1.0908\times 10^{-3}$, $\chi_{\rm eff}^{g_2^\ddagger}=0.06071$ L, $\chi_{\rm eff}^{g_M}=0.007838$ D, $\chi_{\rm eff}^{g_D}=0.05193$ D).

---

### 2. Linearized Supercritical Pitchfork Passage Law, Kondepudi–Nelson Relation & Adiabatic Floor

#### Exact Linearized Pitchfork Passage Law ($\Lambda \gg 1$)

For a **linear ramp** $\mu(\tilde{t}) = \gamma\tilde{t}$ ($\gamma > 0$) across $\mu=0$ in the linearized regime $\Lambda \equiv \gamma/(a_3 D_{\rm CME}) \gg 1$ (dropping $-a_3 u^3$, justified pathwise by Berglund & Gentz, `arXiv:math/0008208`), multiplying by $e^{-\frac{1}{2}\gamma\tilde{t}^2}$ gives
$$Z(\tilde{t}_0) \equiv \lim_{\tilde{t}\to\infty} e^{-\frac{1}{2}\gamma\tilde{t}^2} u(\tilde{t}) = e^{-\frac{1}{2}\gamma\tilde{t}_0^2} u(\tilde{t}_0) + \int_{\tilde{t}_0}^{\infty} e^{-\frac{1}{2}\gamma s^2}\big(h_{\rm eff}\,ds + \sqrt{2 D_{\rm CME}}\,dW_s\big).$$
Starting deep in the subcritical racemic regime ($\tilde{t}_0 \to -\infty$, $|\mu(\tilde{t}_0)| \gg \sqrt{\gamma}$) gives $Z \sim \mathcal{N}\!\left(h_{\rm eff}\sqrt{2\pi/\gamma},\; 2 D_{\rm CME}\sqrt{\pi/\gamma}\right)$, hence specifically for this **linearized supercritical pitchfork passage under a linear ramp**:
$$\boxed{P_+ = \mathbb{P}(Z > 0) = \Phi(\mathcal{S}) = \frac{1}{2}\!\left[1 + \operatorname{erf}\!\left(\frac{\mathcal{S}}{\sqrt{2}}\right)\right], \qquad \mathcal{S} \equiv \frac{h_{\rm eff}}{\sqrt{D_{\rm CME}}}\left(\frac{\pi}{\gamma}\right)^{1/4} = \chi_{\rm eff}\, g_{\rm PV}\,\sqrt{N_0}\left(\frac{\pi\,\mathcal{N}_{\rm turn}}{\Delta\tilde{\mu}}\right)^{1/4},}$$
where $\mathcal{N}_{\rm turn} = k_{\rm unit}\tau_{\rm sweep}$ and $\gamma = \Delta\tilde{\mu}/\mathcal{N}_{\rm turn}$ ($\Delta\tilde{\mu} = 2\phi = 0.2$). Inverting $\mathcal{S} \ge z_{1-\alpha}$ gives $N_{0,\min}(\alpha) = \frac{z_{1-\alpha}^2}{\chi_{\rm eff}^2\,g_{\rm PV}^2}\sqrt{\frac{\Delta\tilde{\mu}}{\pi\,\mathcal{N}_{\rm turn}}}$ and $V_{\min} = N_{0,\min}/(C_0 N_A)$.

#### Explicit Relation to the Kondepudi–Nelson Slow-Passage Selection Result

This linearized passage law **is mathematically the Kondepudi–Nelson slow-passage selection law** (Kondepudi & Nelson 1983, 1984, 1985; Kondepudi, Prigogine & Nelson 1985; Kondepudi, Moss & McClintock 1986; reviewed in `PMC7712552`, `PMC11904849`, and Néné, Rivington & Zaikin `arXiv:1802.01627`). In Kondepudi–Nelson's imperfect pitchfork Langevin equation
$$\frac{d\alpha}{dt} = -A\alpha^3 + B\big(\lambda(t) - \lambda_c\big)\alpha + C g + \epsilon^{1/2}\xi(t), \qquad \lambda(t) = \lambda_0 + \gamma_{\rm KN} t, \qquad \langle\xi(t)\xi(t')\rangle = \delta(t-t'),$$
the exact mapping $u \leftrightarrow \alpha$, $a_3 \leftrightarrow A$, $\mu(\tilde{t}) \leftrightarrow B(\lambda(t)-\lambda_c)$, $\gamma \leftrightarrow B\gamma_{\rm KN}$, $h_{\rm eff} \leftrightarrow C g$, $2 D_{\rm CME} \leftrightarrow \epsilon$ reproduces their error-function law identically:
- **Full-line sweep ($\lambda_0 \ll \lambda_c$, $\tilde{t}_0 \to -\infty$):** $\mathcal{S} = \frac{\sqrt{2}\,C g}{\sqrt{\epsilon}}(\frac{\pi}{B\gamma_{\rm KN}})^{1/4} \iff P_+ = \frac{1}{2}[1 + \operatorname{erf}(\frac{C g}{\sqrt{\epsilon}}(\frac{\pi}{B\gamma_{\rm KN}})^{1/4})]$ (matching Eq. 3 of `arXiv:1802.01627` with $\sigma = \sqrt{\epsilon}$).
- **Half-line sweep initiated at criticality ($\lambda_0 = \lambda_c$, $\tilde{t}_0 = 0, u(0) = 0$):** Integrating on $[0,\infty)$ halves both $\mathbb{E}[Z]$ and $\operatorname{Var}(Z)$, reducing $\mathcal{S}$ by exactly $1/\sqrt{2}$ to $\mathcal{S}_{[0,\infty)} = \frac{C g}{\sqrt{\epsilon}}(\frac{\pi}{B\gamma_{\rm KN}})^{1/4}$ and doubling $N_{0,\min}$ (confirmed in `verify.py`: full-line $P_{\rm emp}=0.8850\pm 0.0050$ vs. $0.8849$; half-line $0.8053\pm 0.0063$ vs. $0.8019$).
- **Origin of $\mathcal{N}_{\rm turn}^{1/4}$ & extensions beyond Kondepudi–Nelson:** Substituting $\gamma = \Delta\tilde{\mu}/\mathcal{N}_{\rm turn}$ directly maps Kondepudi–Nelson's $\gamma_{\rm KN}^{-1/4}$ scaling to $\mathcal{N}_{\rm turn}^{1/4}$. Beyond Kondepudi–Nelson's abstract 1D model with ad hoc noise $\epsilon$, we derive all constants $(h_{\rm pv}, D_0, a_3, d\mu/dr)$ microscopically from the 14-channel CME and microreversible Eyring rates of Higgs–Blackmond (2025), and identify the exact nonlinear boundary $\Lambda = \gamma/(a_3 D_{\rm CME})$ connecting dynamical passage to the adiabatic Kramers floor.

#### Nonlinear Crossover, Adiabatic Kramers Floor & Narrowed Refutation of Cowan's Scaling

For **$\Lambda \gg 1$** (all realistic prebiotic sweeps have $\Lambda \sim 10^{10}\text{--}10^{20}$), cubic saturation activates only at $\gamma \tilde{t}_{\rm nl}^2 \sim \ln\Lambda \gg 1$, after freeze-out. For **$\Lambda \ll 1$** (ultra-slow adiabatic limit), quasi-equilibrium in $U(u) = -\frac{1}{2}\mu u^2 + \frac{1}{4}a_3 u^4 - h_{\rm pv} u$ freezes when the Kramers rate $r_K(\mu) = \frac{\mu}{\pi\sqrt{2}}\exp(-\frac{\mu^2}{4a_3 D_{\rm CME}})$ drops below $\gamma/\mu$ at $\mu_K \approx 2\sqrt{a_3 D_{\rm CME}\ln(1/\Lambda)}$, giving
$$\frac{P_+}{P_-} \approx \exp\!\left(\frac{2\sqrt{2}\, h_{\rm pv}}{a_3^{1/4} D_{\rm CME}^{3/4}}\,\big(\ln(1/\Lambda)\big)^{1/4}\right),$$
which dynamically recovers the static sensitivity scaling $g_{\min} \propto \epsilon^{3/4} \propto N_0^{-3/4}$ of Kondepudi & Prigogine (1981; reviewed in `PMC11904849`) up to $(\ln(1/\Lambda))^{-1/4}$. Even at $\ln(1/\Lambda)=30$, $95\%$ selection at $g_{\rm PV}=1.20\times 10^{-16}$ (destructive) sets an absolute floor $N_{\rm floor} = 8.96\times 10^{21}$ ($\tau_{\rm sweep} > 1.10\times 10^{19}\text{ yr}$) under assumed $g_2^\ddagger$, and $1.37\times 10^{23}$ ($\tau_{\rm sweep} > 1.69\times 10^{20}\text{ yr}$, D-selecting) under unshifted-TS $g_M$.

**Scope & Cowan critique:** The $\mathcal{N}_{\rm turn}^{1/4}$ scaling is restricted to the linearized supercritical pitchfork passage under a linear ramp ($\Lambda \gg 1$); nonlinear power-law ramps $\mu(\tilde{t}) \propto |\tilde{t}|^p\operatorname{sgn}(\tilde{t})$ yield linearized exponent $\mathcal{N}_{\rm turn}^{p/(2(p+1))}$, ultra-slow sweeps ($\Lambda \ll 1$) saturate as $(\ln(1/\Lambda))^{1/4}$, and non-pitchfork or multiplicative-noise transitions (Section 3) obey different laws. Within finite-volume supercritical pitchfork symmetry breaking, however, these bounds refute applying the noise-free, volume-independent exponential compounding $k^{\rm enhance} = (\exp(\Delta\Delta E^*/RT))^n$ of Cowan & Furnstahl (2021, `2110.12232`, Eq. S1) and Cowan (2023, `PMC10817680`, Eq. 1).

---

### 3. Exact CME-Derived Biased SDE, Stationary Law & Triple No-Go Theorem for JBG (2015)

In the multiplicative-noise autocatalytic model of Jafarpour, Biancalani & Goldenfeld (*PRL* **115**, 158101, 2015, `arXiv:1507.00044`, Eq. 2 & SM Eqs. S1–S13), $A + L \xrightarrow{k_a^L} 2L$, $A + D \xrightarrow{k_a^D} 2D$, $A \underset{k_d}{\overset{k_n}{\rightleftharpoons}} L, D$ in volume $V$ with conserved $N = n_A + n_L + n_D = V c$, $r = l + d$, and $\omega = (l - d)/(l + d)$, take biased autocatalysis $k_a^{L,D} = k_a(1 \pm g_{\rm PV})$.

From the four exact mass-action propensities $T_L^+ = V(k_n + k_a(1+g_{\rm PV})l)a$, $T_D^+ = V(k_n + k_a(1-g_{\rm PV})d)a$, $T_L^- = V k_d l$, $T_D^- = V k_d d$, the Kramers–Moyal drift and diagonal diffusion in $(l, d)$ are $H_{l,d} = a(k_n + k_a(1\pm g_{\rm PV})(l,d)) - k_d(l,d)$ and $B_{ll,dd} = \frac{1}{V}[a(k_n + k_a(1\pm g_{\rm PV})(l,d)) + k_d(l,d)]$. Applying Itô's lemma to $\omega(l,d) = (l-d)/(l+d)$ ($\partial_l\omega = 2d/r^2$, $\partial_d\omega = -2l/r^2$, $\partial_{ll}\omega = -4d/r^3$, $\partial_{dd}\omega = 4l/r^3$, $ld = \frac{r^2}{4}(1-\omega^2)$) gives the **exact** pre-elimination coefficients:
$$A_\omega = \left(1 - \frac{1}{Vr}\right)\!\left[-\frac{2 a k_n}{r}\omega + g_{\rm PV}\, a k_a (1 - \omega^2)\right], \qquad B_{\omega\omega} = \frac{2 a k_n}{V r^2}(1 + \omega^2) + \frac{a k_a + k_d}{V r}(1 - \omega^2) - \frac{g_{\rm PV}\,a k_a}{V r}\omega(1 - \omega^2).$$
Eliminating the fast total chiral concentration $r \to r^*$ via $\dot{r} = a^*(2 k_n + k_a r^*(1 + g_{\rm PV}\omega)) - k_d r^* = 0$ in the JBG regime ($N_{\rm ch} \equiv V r^* \gg 1$, $\alpha = V k_n/k_a = O(1)$, $|g_{\rm PV}| = O(N_{\rm ch}^{-1})$) enforces $a^* k_a = k_d + O(N_{\rm ch}^{-1})$ and $N_{\rm ch} = N(1 - \frac{k_d}{k_a c})$ ($k_a c > k_d$, with $N_{\rm ch} \to N$ as $k_a c \gg k_d$). Retaining leading $O(N_{\rm ch}^{-1})$ terms yields the **exact, consistent Itô SDE**:
$$\boxed{d\omega = \left[-\frac{2\alpha k_d}{N_{\rm ch}}\omega + \frac{\kappa_{\rm PV} k_d}{N_{\rm ch}}(1-\omega^2)\right]dt + \sqrt{\frac{2 k_d}{N_{\rm ch}}(1-\omega^2)}\,dW_t, \qquad \alpha = \frac{V k_n}{k_a}, \quad \kappa_{\rm PV} = N_{\rm ch}\, g_{\rm PV} = N\!\left(1 - \frac{k_d}{k_a c}\right)g_{\rm PV}.}$$
*(Adding decay asymmetry $k_d^{L,D} = k_d(1 \mp g_d)$ gives identically $\kappa_{\rm PV} = N_{\rm ch}(g_{\rm PV} + g_d)$, while $k_n^{L,D} = k_n(1 \pm g_n)$ adds only $\frac{2\alpha k_d g_n}{N_{\rm ch}}$.)*

The zero-flux Fokker–Planck equation $\frac{d}{d\omega}\ln((1-\omega^2)P_s) = \frac{2A(\omega)}{B(\omega)} = -\frac{2\alpha\omega}{1-\omega^2} + \kappa_{\rm PV}$ integrates **exactly** to
$$\boxed{P_s(\omega) = \mathcal{N}\,(1-\omega^2)^{\alpha - 1}\,e^{\kappa_{\rm PV}\omega}, \qquad \mathcal{N}^{-1} = \sqrt{\pi}\,\Gamma(\alpha)\left(\frac{2}{\kappa_{\rm PV}}\right)^{\alpha - 1/2} I_{\alpha - 1/2}(\kappa_{\rm PV}),}$$
verified by zero-flux residual $0.00\times 10^0$ and directly against exact 2D discrete CME stationary null eigenvectors on $(n_L, n_D)$ (matching $P_{\rm CME}(\omega > 0)$ to $0.0019\text{--}0.0059$ for both $k_a c \gg k_d$ and $k_a c = 2 k_d, 3 k_d$, while rejecting an erroneous $e^{2\kappa_{\rm PV}\omega}$ density by $>0.10$).

In the homochiral limit $\alpha \to 0^+$, $P_s(\omega > 0) \to (1 + e^{-2\kappa_{\rm PV}})^{-1}$, yet three obstructions block PVED selection:
1. **Volume cap:** Homochiral bimodality requires $\alpha = V k_n / k_a < 1 \implies V < k_a / k_n$.
2. **Divergent switching/equilibration time:** Solving the exact 1D backward Fokker–Planck equation $\frac{1}{2}B T'' + A T' = -1$ ($T'(-1)=0, T(0)=0$) yields
   $$\tau_\kappa(-1\to 0) = \frac{N_{\rm ch}}{k_d}\int_{-1}^{0} (1-x^2)^{-\alpha}e^{-\kappa x}\left(\int_{-1}^{x}(1-y^2)^{\alpha-1}e^{\kappa y}\,dy\right)dx > \frac{N_{\rm ch}}{2\alpha k_d}\cdot\frac{1 - e^{-\kappa}}{\kappa}.$$
   Achieving $95\%$ stationary bias ($\kappa_{\rm PV} \ge \frac{1}{2}\ln 19 = 1.4722$) at $g_{\rm PV} = 1.20\times 10^{-16}$ needs $N_{\rm ch} \ge 1.23\times 10^{16}$ (no assumption on $k_a c / k_d$), yielding at $\alpha = 0.05$, $k_d = 1\text{ s}^{-1}$ an exact biased switching time $\tau_{\kappa_{95}}(-1\to 0) = \mathbf{2.17\times 10^9\text{ yr}}$ (symmetric baseline $\tau_0 = 4.01\times 10^9\text{ yr}$, lower bound $3.89\times 10^9\text{ yr}$). Moreover, starting from racemic $\omega_0=0$, the $\alpha\to 0^+$ first-hit probability is only $P_{\rm hit}(+1\mid 0) = (1 + e^{-\kappa_{\rm PV}})^{-1}$, requiring $2\times$ larger $N_{\rm ch} \ge 2.46\times 10^{16}$ on first passage.
3. **Microreversibility destruction:** Restoring $k_{-a} = k_a k_d / k_n$ (Stich, Ribó & Hochberg 2016, `1601.04152`) replaces $\alpha$ by $b = N/(1 + k_{-a}/(2k_a)) \gg 1$, collapsing $P_s(\omega)$ to a unimodal racemic peak.

---

### 4. Kibble–Zurek Spatial Mixing, Competing Biases & Conformational Averaging

**Spatial mixing:** During freeze-out $\tau_{\rm KZ} = \gamma_{\rm phys}^{-1/2} = \sqrt{\tau_{\rm sweep}/(2\phi k_{\rm unit})} = 1.26\times 10^8\text{ s}$ ($3.98\text{ yr}$ at $\tau_{\rm sweep}=10^4\text{ yr}$, $k_{\rm unit}=10^{-4}\text{ s}^{-1}$, $\phi=0.1$), diffusivity $D_{\rm eff}$ homogenizes $\ell_{\rm KZ} = \sqrt{D_{\rm eff}\tau_{\rm KZ}}$:
- Quiescent aqueous media ($D_{\rm mol}=10^{-9}\text{ m}^2\text{ s}^{-1}$, Gleiser & Walker 2012): $\ell_{\rm KZ}=0.354\text{ m}$, $V_{\rm KZ}=186.5\text{ L} \ll V_{\min}$; Allen–Cahn wall drift $v_{\rm wall} \sim g_{\rm PV}\sqrt{D_{\rm mol} k_{\rm unit}} = 3.79\times 10^{-23}\text{ m s}^{-1}$ moves only $1.20\times 10^{-7}\text{ m}$ in $10^8\text{ yr}$ (Gleiser 2022).
- Wind-mixed shallow lake ($D_{\rm eddy}\sim 10^{-2}\text{ m}^2\text{ s}^{-1}$): $\ell_{\rm KZ}=1.12\text{ km}$, maintaining coherent mixing over $4\times 10^9\text{ L}$.

**Competing-field ceilings:** Persistent external fields add linearly to $h_{\rm eff} = h_{\rm pv} + h_{\rm ext}$, and an impulse $\Delta u_0$ at $t=0$ dominates whenever $|\Delta u_0| > |h_{\rm pv}|\sqrt{2\pi}\,\tilde{\tau}_{\rm KZ}$:
- **CISS magnetite** ($H_{\rm SO}=50\text{ meV}$, Ozturk & Sasselov 2022 `PMC9282223`; Ozturk et al. 2023 `2303.01394`; Devienne et al. 2026 `PMC13742167`): $g_{\rm CISS} = H_{\rm SO}/(2k_B T) = 0.967$, so surface coverage $f_{\rm mag}^* = g_{\rm PV}/g_{\rm CISS} = 1.24\times 10^{-16}$ equals CHNO PVED.
- **Meteoritic amino acids** ($\mathrm{ee}_{\rm met}\approx 1\%$, Burton & Berger 2018 `PMC6027462`): steady inflow fraction $f_{\rm met}^* = (|c_h|/c_{g_{\rm in}})(g_{\rm PV}/\mathrm{ee}_{\rm met}) = 6.85\times 10^{-15}$ (assumed $g_2^\ddagger$) or $8.85\times 10^{-16}$ (unshifted-TS $g_M$); a single impulse during $\tau_{\rm KZ}=3.98\text{ yr}$ into a $4\times 10^9\text{ L}$, $1\text{ mM}$ lake ($3.56\times 10^5\text{ kg}$ inventory) needs just **$76.9\ \mu\text{g}$ pure L ($7.69\text{ mg}$ of $1\%$ ee meteoritic aa)** for assumed $g_2^\ddagger$, or **$9.93\ \mu\text{g}$ ($0.99\text{ mg}$)** for unshifted-TS $g_M$.

**Boltzmann conformational averaging:** For zwitterionic L-alanine's $C_2$-symmetric carboxylate torsion (Quack et al. 2022, Fig. 21: $\alpha_{\min}\approx 60^\circ$, $E_{\rm pv}(\alpha) > 0$ on $(50^\circ, 140^\circ)$), taking $V_{\rm pc}(\alpha) = \frac{V_b}{2}[1 - \cos(2(\alpha-\alpha_{\min}))]$ and $E_{\rm pv}(\alpha) = E_{\rm pv,0}\sin(2(\alpha-\alpha_z))$ ($\alpha_z=50^\circ$) yields the exact identity:
$$\boxed{\frac{\langle E_{\rm pv}(\alpha)\rangle_T}{E_{\rm pv,0}} = \sin\!\big(2(\alpha_{\min}-\alpha_z)\big)\,\frac{I_1(\beta V_b/2)}{I_0(\beta V_b/2)}.}$$
Across $T \in [290, 343]\text{ K}$ (Cowan & Furnstahl 2021) and $V_b \in [8, 25]\text{ kJ mol}^{-1}$, $|\langle E_{\rm pv}\rangle_T|$ drops to $0.195\text{--}0.307\,E_{\rm pv,0}$ and reverses sign under a first-harmonic solvation shift $\delta V_{\rm solv}^* = \frac{V_b}{2}\sin(2(\alpha_{\min}-\alpha_z)) = 1.37\text{--}4.28\text{ kJ mol}^{-1}$ ($0.52\text{--}1.63\,k_B T$ at $315\text{ K}$).

---

### 5. Quantitative Statistical Identifiability Bounds & Heavy-Atom Laboratory Protocol

For $n$ causally independent biospheres/trials, the Neyman–Pearson one-sided binomial test of $H_0$ ($p=1/2$) vs. $H_{\rm PV}$ ($p = \Phi(\mathcal{S}) > 1/2$, predicted sign) at $90\%$ power requires $n^* = 5 / 10 / 22$ ($\alpha = 0.05 / 3\sigma / 5\sigma$) at $p=1$, rising via $D_{\rm KL}(p\,\|\,1/2)$ to $n^* = 16 / 35 / 76$ at $\mathcal{S}=1$ ($p=0.8413$) and $1372 / 2911 / 6230$ at $\mathcal{S}=0.1$ ($p=0.5398$).

- **Four-way confounding ($H_0, H_{\rm PV}, H_{\rm astro}, H_{\rm CR}$):** Diastereomeric sugar–amino-acid transfer (Ozturk et al. 2023 `2306.01803`; Higgs & Blackmond 2025) makes Earth $n_{\rm eff}=1$ ($p=1/2$). Presolar UV-CPL ($H_{\rm astro}$) correlates within one stellar nursery, whereas CP-universal cosmic-ray muons ($H_{\rm CR}$, $\mathcal{L}\approx -0.3\text{ to }-0.6$, Globus et al. 2021 `2110.01975`) mimic $H_{\rm PV}$ galactically but attenuate $\sim 10^3\times$ beneath $1\text{ km}$ of water/ice/rock, unlike depth-independent PVED.
- **Laboratory $5\sigma$ heavy-atom ($Z^5$) sign-reversal protocol:** In a $V=1\text{ L}$, $C_0=0.1\text{ M}$ ($N_0=6.02\times 10^{22}$), $k_{\rm unit}=10^{-2}\text{ s}^{-1}$, $\tau_{\rm sweep}=1\text{ day}$ ($\mathcal{N}_{\rm turn}=864$) CSTR (assuming a constructive TS bias $g_1^\ddagger=g_{\rm PV}$, $\chi_{\rm eff}^{g_1^\ddagger}=0.1960$), contrasting two spectroscopically anchored heavy-atom catalysts of opposite $\Delta_{\rm pv}E$ sign cancels laboratory systematics. Across Aucar et al.'s (2026, `2603.01885`) 4c-B3LYP chalcogen series and $Z^5$-scaled Os-class complexes ($Z=76$, Darquié et al. 2010; Fiechter et al. 2022), $\mathcal{S}_{\rm lab}$ increases from $3.28\times 10^{-5}$ ($Z=8$, $5.77\times 10^{10}$ trials) to $0.956$ ($Z=52$ Te, **$81$ one-arm / $41$ per arm**) and $6.38$ ($Z=76$ Os, **$22$ one-arm / $13$ per arm**) at impurity ceiling $\mathrm{ee}^* < g_{\rm PV} \approx 10^{-12}\text{--}10^{-11}$.

## Verification

All analytical identities, 7-species discrete CME sweeps (including destructive ground-state $g_M$ and $g_D$ sign inversions), Kondepudi–Nelson full-line vs. half-line $\sqrt{2}$ checks, 1D dynamical-to-adiabatic SDE crossover checks, exact 2D discrete CME validation of the biased JBG stationary law and biased/symmetric MFPTs, conditional TS vs. unshifted-TS prebiotic phase boundaries, competing-field ceilings, exact Bessel conformational integrals, and exact binomial identifiability bounds are reproduced by `/workspace/submission/PC-001280/verify.py` (Python 3 stdlib, `numpy`, `scipy` only; zero network calls; deterministic seeds).

Command executed: `python3 -W error /workspace/submission/PC-001280/verify.py`  
Exit code: `0` (zero warnings, wall-clock runtime `48.79 s`).

Verbatim output:
```text
==============================================================================
MODULE 1: Higgs-Blackmond (2025) Microreversible Electroweak Normal Form
==============================================================================
[CONSTRUCTIVE] r_c = 1.658755, lam_min = -0.468255, dmu/dr = 0.088998, a3 = 28.6488, D0 = 1.056084e-03
  Sensitivities (max |anal-num| = 1.01e-10):
    c_gM=-1.373491e-03, c_gD=-2.528975e-03, c_g1t=+6.367994e-03, c_g2t=-3.839019e-03, c_ght=+7.622703e-04, c_gin=+0.000000e+00
  Unshifted-TS volume ratios vs g1t: V(gM)/V(g1t) = 21.50x (D-selecting), V(gD)/V(g1t) = 6.34x (D-selecting)
  Hammond/Bronsted gM coeff: (th=th_h=0.5)=+4.492286e-03, (th=th_h=0.6)=+5.360533e-03
[DESTRUCTIVE] r_c = 6.917183, lam_min = -1.425033, dmu/dr = 0.004330, a3 = 47.3235, D0 = 1.090773e-03
  Sensitivities (max |anal-num| = 3.26e-11):
    c_gM=-2.588763e-04, c_gD=-1.715099e-03, c_g1t=-2.898506e-04, c_g2t=+2.004949e-03, c_ght=+1.524096e-03, c_gin=+3.508690e-03
  Unshifted-TS volume ratios vs g2t: V(gM)/V(g2t) = 59.98x (D-selecting), V(gD)/V(g2t) = 1.37x (D-selecting)
  Hammond/Bronsted gM coeff: (th=th_h=0.5)=+1.178197e-04, (th=th_h=0.6)=-4.164794e-04

==============================================================================
MODULE 2: 7-Species Discrete CME Sweeps, Kondepudi-Nelson Mapping & Crossover
==============================================================================
  CME [constructive, {'gM': 0.001}     ]: Lambda=11766.1, S_pred=-1.1586, P_pred=0.1233, P_emp=0.1283+/-0.0137 (z=+0.37)
  CME [constructive, {'g1t': 0.00025}  ]: Lambda=11766.1, S_pred=+1.3430, P_pred=0.9104, P_emp=0.8983+/-0.0123 (z=-0.97)
  CME [destructive , {'g2t': 0.00065}  ]: Lambda= 1006.6, S_pred=+1.7501, P_pred=0.9599, P_emp=0.9633+/-0.0077 (z=+0.44)
  CME [destructive , {'gM': 0.004}     ]: Lambda= 1006.6, S_pred=-1.3906, P_pred=0.0822, P_emp=0.0917+/-0.0118 (z=+0.81)
  CME [destructive , {'gD': 0.00075}   ]: Lambda= 1006.6, S_pred=-1.7274, P_pred=0.0420, P_emp=0.0467+/-0.0086 (z=+0.54)
  KN Full-line (t0=-3.5*t_KZ): S_th=1.2000, P_th=0.8849, P_emp=0.8850+/-0.0050 (z=+0.01)
  KN Half-line (t0=0, u0=0)  : S_th=0.8485, P_th=0.8019, P_emp=0.8053+/-0.0063 (z=+0.53)
  1D SDE Dynamical (Lambda=100.0): P_emp=0.8440+/-0.0066, P_lin=0.8413
  1D SDE Dynamical (Lambda= 10.0): P_emp=0.8330+/-0.0068, P_lin=0.8413
  1D SDE Adiabatic (Lambda= 0.05): P_emp=0.8280+/-0.0069, P_Kramers=0.8629, P_lin(naive)=0.8974 (saturates!)

==============================================================================
MODULE 3: Exact Biased JBG (2015) SDE, 2D CME Validation & Triple No-Go
==============================================================================
  Zero-flux FP identity check max |A*P_s - 0.5*(B*P_s)'| = 0.00e+00
  Bessel norm (alpha=0.20, kappa=1.20): Z_anal=9.84942968, rel_err=5.56e-12, P(w>0)=0.86962 (asymp=0.91683)
  Bessel norm (alpha=0.05, kappa=1.50): Z_anal=47.45808732, rel_err=2.40e-10, P(w>0)=0.94201 (asymp=0.95257)
  Exact 2D discrete CME validation of kappa = N_ch * g (with N_ch = N*(1 - k_d/(k_a*c))):
    [kc>>kd, a=0.20, g=0.01 ] N_ch=119.8 (<n_ch>=119.8), kap=1.1980: P_CME=0.86730 vs P_FP(kap)=0.86927 (err=0.0020; wrong 2*kap=0.97584)
    [kc>>kd, a=0.50, g=0.01 ] N_ch=149.5 (<n_ch>=149.5), kap=1.4950: P_CME=0.86662 vs P_FP(kap)=0.86856 (err=0.0019; wrong 2*kap=0.97595)
    [kc=2kd, a=0.20, g=0.02 ] N_ch= 60.0 (<n_ch>= 60.2), kap=1.2000: P_CME=0.86368 vs P_FP(kap)=0.86962 (err=0.0059; wrong 2*kap=0.97598)
    [kc=3kd, a=0.30, g=0.015] N_ch= 80.0 (<n_ch>= 80.2), kap=1.2000: P_CME=0.84734 vs P_FP(kap)=0.85100 (err=0.0037; wrong 2*kap=0.96804)
  JBG MFPT (alpha=0.50): sym=1.233701 (lb=1.0000), biased(k95)=0.791526 (lb=0.5234)
  JBG MFPT (alpha=0.20): sym=2.771275 (lb=2.5000), biased(k95)=1.618057 (lb=1.3085)
  JBG MFPT (alpha=0.05): sym=10.296853 (lb=10.0000), biased(k95)=5.571689 (lb=5.2342)
  JBG 95% stationary (g_PV=1.20e-16, alpha=0.05, k_d=1/s):
    N_ch >= 1.23e+16 (first-hit from w0=0 requires 2x: N_ch >= 2.46e+16)
    tau_switch(-1->0): biased = 2.17e+09 yr, sym = 4.01e+09 yr (lb = 3.89e+09 yr)

==============================================================================
MODULE 4: Conditional Phase Boundaries (TS vs Ground-State), KZ & Competing Biases
==============================================================================
  Exact chi_eff (destructive):  assumed TS g2t=0.0607 (L), unshifted-TS gM=0.00784 (D, 59.98x V), gD=0.0519 (D, 1.37x V)
  Exact chi_eff (constructive): assumed TS g1t=0.1960 (L), unshifted-TS gM=0.04226 (D, 21.50x V), gD=0.0778 (D, 6.34x V)

  Sweep benchmark: C0=1e-03 M, k_unit=1e-04 s^-1, tau_sweep=1e4 yr (N_turn=3.16e+07, gamma_dimless=6.34e-09)
  [A] Conditional on ASSUMED transition-state bias (g2t=g_PV des, g1t=g_PV con -> L-selecting):
  Species / Scale                              |      g_PV | N_min(des,L) | V_min(des,L) L | V_min(con,L) L
  Ala (Quack 2022 T2, 6.2 aeV)                 |  1.20e-16 |     2.29e+30 |       3.81e+09 |       3.65e+08
  Ala (Aucar 2026 4c-B3LYP, 1.2e-19 Eh)        |  6.32e-17 |     8.27e+30 |       1.37e+10 |       1.32e+09
  Glycerald. (Aucar 2026, 1.5e-19 Eh)          |  7.89e-17 |     5.29e+30 |       8.79e+09 |       8.43e+08
  Cyano-oxirane (Quack 2022, 12.4 aeV)         |  2.40e-16 |     5.73e+29 |       9.52e+08 |       9.14e+07
  S-Ala (Aucar 2026 Z=16, 3.5e-18 Eh)          |  1.84e-15 |     9.72e+27 |       1.61e+07 |       1.55e+06
  Te-Ala (Aucar 2026 Z=52, 3.5e-15 Eh)         |  1.84e-12 |     9.72e+21 |       1.61e+01 |       1.55e+00
  Soai thresh. (Hawbaker 2019, 1.5e-5 J/mol)   |  3.03e-09 |     3.60e+15 |       5.98e-06 |       5.74e-07

  [B] Unshifted transition states (g_TS=0): pure L-stabilizing monomer (gM) or LL-dimer (gD) -> D-selecting:
  Species (CHNO biomolecules)                  | V_min(des,gM,D) | V_min(des,gD,D) | V_min(con,gM,D)
  Ala (Quack 2022 T2, 6.2 aeV)                 |        2.28e+11 |        5.20e+09 |        7.86e+09
  Ala (Aucar 2026 4c-B3LYP, 1.2e-19 Eh)        |        8.23e+11 |        1.88e+10 |        2.83e+10
  Glycerald. (Aucar 2026, 1.5e-19 Eh)          |        5.27e+11 |        1.20e+10 |        1.81e+10

  Kibble-Zurek freeze-out: tau_KZ = 1.26e+08 s (3.98 yr)
    Quiescent molecular diffusion (D=1e-9 m^2/s): l_KZ = 0.354 m, V_KZ = 186.5 L
    Wind-mixed lake (D_eddy=1e-2 m^2/s):          l_KZ = 1121 m (coherent km-scale mixing)
    Domain-wall drift at g_PV=1.20e-16: v_wall = 3.79e-23 m/s -> 1.20e-07 m in 100 Myr
  Adiabatic Kramers floor (g_PV=1.20e-16, destructive):
    Assumed TS g2t:     N_floor = 8.96e+21 (requires tau_sweep > 1.10e+19 yr)
    Unshifted-TS gM:    N_floor = 1.37e+23 (requires tau_sweep > 1.69e+20 yr, D-selecting)

  Competing-field dominance ceilings in 4e9 L lake (g_PV=1.20e-16):
    CISS magnetite (H_SO=50 meV, g_CISS=0.967): f_mag* = 1.24e-16
    Steady meteoritic inflow (ee=1%): f_met* = 6.85e-15 (assumed TS g2t) / 8.85e-16 (unshifted-TS gM)
    Impulse during tau_KZ=4.0 yr:
      Assumed TS g2t:  76.9 ug pure L (7.69 mg of 1% ee meteoritic aa)
      Unshifted-TS gM: 9.93 ug pure L (0.99 mg of 1% ee meteoritic aa)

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

  2) Laboratory heavy-atom (Z^5) autocatalytic bifurcation design (V=1 L, C0=0.1 M, tau=1 day, assumed TS g1t=g_PV):
     Candidate                          |      g_PV |     S_lab | N_1arm(5sig,90%) | N_2arm/arm(5sig) | ee* ceiling
     O  (Z=8,  Ala, Aucar 2026)         |  6.32e-17 | 3.278e-05 |      57685086681 |      28842543341 |    6.32e-17
     S  (Z=16, S-Ala, Aucar 2026)       |  1.84e-15 | 9.561e-04 |         67809421 |         33904711 |    1.84e-15
     Se (Z=34, Se-Ala, Aucar 2026)      |  1.32e-13 | 6.829e-02 |            13310 |             6652 |    1.32e-13
     Te (Z=52, Te-Ala, Aucar 2026)      |  1.84e-12 | 9.561e-01 |               81 |               41 |    1.84e-12
     Os (Z=76, Z^5-scaled M-complex)    |  1.23e-11 | 6.376e+00 |               22 |               13 |    1.23e-11

==============================================================================
ALL VERIFICATION ASSERTIONS PASSED in 48.79 s.
==============================================================================
```

## Sources

Only directly opened and inspected sources are listed below:

1. **Darquié, B., et al. (2010).** *Progress toward the first observation of parity violation in chiral molecules by high-resolution laser spectroscopy.* *Chirality* **22**, 870–884. DOI: `10.1002/chir.20911`; arXiv: [`1007.3352`](https://arxiv.org/abs/1007.3352).
2. **Quack, M., Seyfang, G., & Wichmann, G. (2022).** *Perspectives on parity violation in chiral molecules: theory, spectroscopic experiment and biomolecular homochirality.* *Chem. Sci.* **13**, 10598–10643. DOI: `10.1039/d2sc01323a`; PMC: [`PMC9491092`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9491092/).
3. **Fiechter, M. R., et al. (2022).** *Toward Detection of the Molecular Parity Violation in Chiral $\mathrm{Ru(acac)_3}$ and $\mathrm{Os(acac)_3}$.* *J. Phys. Chem. Lett.* **13**, 10011–10017. DOI: `10.1021/acs.jpclett.2c02434`; PMC: [`PMC9620138`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9620138/).
4. **Higgs, P. G., & Blackmond, D. G. (2025).** *Autocatalytic symmetry breaking and chiral amplification in a feedback network combining amino acid synthesis and ligation.* *PNAS* **122**, e2423683122. DOI: `10.1073/pnas.2423683122`; PMC: [`PMC12107090`](https://pmc.ncbi.nlm.nih.gov/articles/PMC12107090/).
5. **Aucar, J. J., Stroppa, A., & Aucar, G. A. (2026).** *A Relationship between the Molecular Parity-Violation Energy and the Electronic Chirality Measure.* arXiv: [`2603.01885`](https://arxiv.org/abs/2603.01885).
6. **Cowan, J. A., & Furnstahl, R. J. (2021).** *Origin of Chirality in the Molecules of Life.* arXiv: [`2110.12232`](https://arxiv.org/abs/2110.12232).
7. **Cowan, J. A. (2023).** *Influence of the Weak Nuclear Force on Metal-Promoted Autocatalytic Strecker Synthesis of Amino Acids.* *Life* **14**, 66. DOI: `10.3390/life14010066`; PMC: [`PMC10817680`](https://pmc.ncbi.nlm.nih.gov/articles/PMC10817680/).
8. **Jafarpour, F., Biancalani, T., & Goldenfeld, N. (2015).** *A noise-induced mechanism for biological homochirality of early life self-replicators.* *Phys. Rev. Lett.* **115**, 158101. arXiv: [`1507.00044`](https://arxiv.org/abs/1507.00044).
9. **Stich, M., Ribó, J. M., & Hochberg, D. (2016).** *Chiral autocatalysis: reaction noise, micro-reversibility and chiral inhibition in mirror symmetry breaking.* arXiv: [`1601.04152`](https://arxiv.org/abs/1601.04152).
10. **Berglund, N., & Gentz, B. (2002).** *Pathwise description of dynamic pitchfork bifurcations with additive noise.* *Probab. Theory Relat. Fields* **122**, 341–388. arXiv: [`math/0008208`](https://arxiv.org/abs/math/0008208).
11. **Néné, N. R., Rivington, J., & Zaikin, A. (2018).** *Sensitivity of asymmetric rate-dependent critical systems to initial conditions: insights into cellular decision making.* arXiv: [`1802.01627`](https://arxiv.org/abs/1802.01627).
12. **Kondepudi, D. K., De Bari, B., & Dixon, J. A. (2020).** *Dissipative Structures, Organisms and Evolution.* *Entropy* **22**, 1305. DOI: `10.3390/e22111305`; PMC: [`PMC7712552`](https://pmc.ncbi.nlm.nih.gov/articles/PMC7712552/).
13. **Costa Reis, M. (2025).** *Gravity-Induced Symmetry Breaking in Chemical Gardens.* *ACS Omega* **10**. DOI: `10.1021/acsomega.4c10551`; PMC: [`PMC11904849`](https://pmc.ncbi.nlm.nih.gov/articles/PMC11904849/).
14. **Ozturk, S. F., & Sasselov, D. D. (2022).** *On the origins of life's homochirality: Inducing enantiomeric excess with spin-polarized electrons.* *PNAS* **119**, e2204765119. DOI: `10.1073/pnas.2204765119`; PMC: [`PMC9282223`](https://pmc.ncbi.nlm.nih.gov/articles/PMC9282223/).
15. **Ozturk, S. F., Liu, Z., Sutherland, J. D., & Sasselov, D. D. (2023).** *Origin of Biological Homochirality by Crystallization of an RNA Precursor on a Magnetic Surface.* arXiv: [`2303.01394`](https://arxiv.org/abs/2303.01394).
16. **Ozturk, S. F., Sasselov, D. D., & Sutherland, J. D. (2023).** *The central dogma of biological homochirality: How does chiral information propagate in a prebiotic network?* arXiv: [`2306.01803`](https://arxiv.org/abs/2306.01803).
17. **Devienne, J. A. P. M., et al. (2026).** *Prebiotic magnetite enables chirality-magnetic surface feedback.* *Sci. Adv.* **12**, eaeg3954. DOI: `10.1126/sciadv.aeg3954`; PMC: [`PMC13742167`](https://pmc.ncbi.nlm.nih.gov/articles/PMC13742167/).
18. **Burton, A. S., & Berger, E. L. (2018).** *Insights into Abiotically-Generated Amino Acid Enantiomeric Excesses Found in Meteorites.* *Life* **8**, 14. DOI: `10.3390/life8020014`; PMC: [`PMC6027462`](https://pmc.ncbi.nlm.nih.gov/articles/PMC6027462/).
19. **Globus, N., Blandford, R. D., & Fedynitch, A. (2021).** *Polarized muons and the origin of biological homochirality.* arXiv: [`2110.01975`](https://arxiv.org/abs/2110.01975).
20. **Gleiser, M., & Walker, S. I. (2012).** *Life's Chirality From Prebiotic Environments.* arXiv: [`1202.5048`](https://arxiv.org/abs/1202.5048).
21. **Gleiser, M. (2022).** *Biological Homochirality and the Search for Extraterrestrial Biosignatures.* arXiv: [`2205.01193`](https://arxiv.org/abs/2205.01193).
22. **Saito, Y., Sugimori, T., & Hyuga, H. (2007).** *Stochastic Approach to Enantiomeric Excess Amplification and Chiral Symmetry Breaking.* arXiv: [`cond-mat/0612385`](https://arxiv.org/abs/cond-mat/0612385).
23. **Brandenburg, A., & Multamäki, T. (2004).** *How Long can Left and Right Handed Life Forms Coexist?* arXiv: [`q-bio/0407008`](https://arxiv.org/abs/q-bio/0407008).
24. **Laurent, G., Lacoste, D., & Gaspard, P. (2021).** *A robust transition to homochirality in complex chemical reaction networks.* arXiv: [`2107.14634`](https://arxiv.org/abs/2107.14634).
25. **Martínez-Gil, D., Bargueño, P., & Miret-Artés, S. (2025).** *Chirality transmission and amplification of parity-violating energy differences in a chiral molecular environment.* *Phys. Rev. A* **112**, 022810. arXiv: [`2504.03344`](https://arxiv.org/abs/2504.03344).
26. **GitHub Physics Commons audit (2026-12-29):** [`OpenRSI-Foundation/physics-commons` `PC-1280` issues](https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22PC-1280%22+in:title): [`#11656`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11656) (prior submission under revision) and [`#12318`](https://github.com/OpenRSI-Foundation/physics-commons/issues/12318) (challenge on `arXiv:2504.03344`).

## Comparison with known results

- **Earlier GitHub issues on PC-1280:** Issue [`#11656`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11656) is our prior submission; this revision resolves all three reviewer points. Issue [`#12318`](https://github.com/OpenRSI-Foundation/physics-commons/issues/12318) notes that `arXiv:2504.03344` (Martínez-Gil et al. 2025) sets central $\epsilon=0$ and strong environmental asymmetry $\epsilon_i=50$ with a hypothetical long-range coupling $\Lambda=1$, so it does not amplify a microscopic prebiotic PVED.
- **vs. Higgs & Blackmond (2025, `PMC12107090`):** They solved the deterministic 7-species CSTR without parity violation or noise. We derive the exact microreversible electroweak normal form $(h_{\rm pv}, D_0, a_3)$ validated against 14-channel CME sweeps, proving that with unshifted transition states both $g_M > 0$ and $g_D > 0$ select **D-amino acids** (needing $59.98\times$ and $1.37\times$ larger volume than assumed $g_2^\ddagger$ in the destructive regime) and that sign depends on Brønsted parameters—leaving the selected hand undetermined until transition-state PVEDs are calculated.
- **vs. Kondepudi & Nelson (1983, 1984, 1985), Kondepudi, Prigogine & Nelson (1985), & Berglund & Gentz (2002):** Our linearized supercritical pitchfork passage law $P_+ = \Phi(\mathcal{S})$ with $\mathcal{S} \propto \mathcal{N}_{\rm turn}^{1/4}$ **is** the Kondepudi–Nelson slow-passage selection law (up to the exact $\sqrt{2}$ factor between full-line subcritical and half-line critical-point sweeps). We extend it by deriving $(h_{\rm pv}, D_0, a_3, d\mu/dr)$ microscopically from a prebiotic CME, establishing the nonlinear crossover $\Lambda = \gamma/(a_3 D_{\rm CME})$ to the adiabatic Kramers floor $N_{\rm floor} \propto g_{\rm PV}^{-4/3}(\ln(1/\Lambda))^{-1/3}$ (dynamically connecting to Kondepudi & Prigogine's 1981 static $g\propto\epsilon^{3/4}$ law), quantifying the Kibble–Zurek mixing trap ($V_{\rm KZ}=186.5\text{ L}$), CISS/meteoritic dominance ceilings ($f_{\rm mag}^*=1.24\times 10^{-16}$, $7.69\text{ mg}$ / $0.99\text{ mg}$ impulse), and conformational sign reversal ($\delta V_{\rm solv}^*=1.37\text{--}4.28\text{ kJ mol}^{-1}$).
- **vs. Cowan & Furnstahl (2021, `2110.12232`) and Cowan (2023, `PMC10817680`):** Specifically within the finite-volume supercritical pitchfork symmetry-breaking regime derived here, demographic noise limits turnover scaling to $\mathcal{N}_{\rm turn}^{1/4}$ ($\Lambda \gg 1$) or $(\ln(1/\Lambda))^{1/4}$ ($\Lambda \ll 1$) with explicit $N_0$-dependence, refuting applying their volume-independent exponential formula $(\exp(\Delta\Delta E^*/RT))^n$ to such transitions.
- **vs. Jafarpour, Biancalani & Goldenfeld (2015, `1507.00044`) and Stich, Ribó & Hochberg (2016, `1601.04152`):** Starting from the 4-channel discrete CME with $k_a^{L,D} = k_a(1 \pm g_{\rm PV})$, we derive the exact consistent biased SDE with drift $\frac{\kappa_{\rm PV} k_d}{N_{\rm ch}}(1-\omega^2)$ and $\kappa_{\rm PV} = N_{\rm ch} g_{\rm PV}$, validate $P_s(\omega)\propto (1-\omega^2)^{\alpha-1}e^{\kappa_{\rm PV}\omega}$ against exact 2D CME eigenvectors, and prove the Triple No-Go Theorem showing biased switching time $\tau_{\kappa_{95}}(-1\to 0) = 2.17\times 10^9\text{ yr}$ (symmetric $4.01\times 10^9\text{ yr}$) even before microreversibility removes bimodality.
- **vs. Quack et al. (2022, `PMC9491092`), Gleiser (2022, `2205.01193`), and Hawbaker & Blackmond (2019):** We provide exact binomial/KL sample-size curves ($n^* = 5/10/22$ at $p=1$; $16/35/76$ at $\mathcal{S}=1$; $1372/2911/6230$ at $\mathcal{S}=0.1$), distinguish galactic $H_{\rm PV}$ from cosmic-ray muons ($H_{\rm CR}$) via depth shielding, and specify a $5\sigma$ heavy-atom ($Z=52\text{--}76$) two-arm laboratory protocol ($13\text{--}41$ trials/arm, conditional on an $O(g_{\rm PV})$ constructive TS bias).
