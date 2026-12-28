# PC-753: Langmuir’s paradox near the boundary of a low-pressure discharge

# PC-000753 (PC-753): Kinematic Obstruction of Ion-Acoustic Tail Thermalization, Kinetic Presheath WKB Audit, Fokker–Planck Regime Boundaries, and Probe-Masking Bounds for Langmuir's Paradox

## Result

We establish four rigorous analytical and numerical results resolving the theoretical dispute over presheath ion-acoustic scattering in Langmuir's paradox and determining quantitative discharge and diagnostic conditions for high-energy electron-tail replenishment near an absorbing wall sheath:

1. **Kinematic Obstruction, Drag Cancellation, and Resonant Dead Cone of Instability-Enhanced Ion-Acoustic Scattering:**
   Analyzing the full velocity-space tensor structure of the Baalrud–Callen–Hegna instability-enhanced collision operator $C_{\text{IE}}(f_e) = \sum_{s'=e,i} C_{\text{IE}}(f_e, f_{s'})$ (Baalrud, Callen & Hegna 2008, 2009, 2010) for presheath ion-acoustic instabilities yields four exact structural results:
   - *(a) Mode-by-mode drag cancellation and non-Maxwellian total operator:* At every unstable root $\hat{\varepsilon}(\mathbf{k}, \omega_j) = 0$, the electron–ion drag equals the negative of the electron–electron drag identically ($\mathbf{D}_{\text{IE,drag}}^{e,i}(\mathbf{k}) / \mathbf{D}_{\text{IE,drag}}^{e,e}(\mathbf{k}) = -1$, verified to $10^{-12}$), while the electron–ion fluctuation diffusion source is $\mathcal{O}(0.02\text{--}0.10)$ of the electron–electron source. Thus there is no timescale separation justifying retaining $C_{\text{IE}}(f_e, f_e)$ alone; the total operator $C_{\text{IE}}(f_e) = \nabla_{\mathbf{v}}\cdot(\mathcal{D}_{\text{IE}}(\mathbf{v})\cdot\nabla_{\mathbf{v}} f_e)$ has identically zero drag, does **not** vanish on a Maxwellian, and drives quasilinear flattening/heating ($\dot{K}_e > 0$) rather than Maxwellian equilibration.
   - *(b) Regularization of the marginal-stability divergence:* Retaining the exact $(1 - e^{-i(\omega_1+\omega_2)t}) = -(e^{2\gamma_j t} - 1)$ factor in Baalrud et al. (2010) Eq. (24) replaces the non-integrable $e^{2\gamma_j t}/\gamma_j$ pole at $\gamma_j \to 0^+$ with the smooth regular kernel $(e^{2\gamma_j t} - 1)/\gamma_j$, which vanishes at $t = 0$ and suppresses linear weak-gain scattering by an additional factor $(e^G - 1)/e^G \approx G$.
   - *(c) Exact velocity-space resonant dead cone covering the normal-incidence wall loss region:* Because finite-$T_e/T_i$ kinetic ion Landau damping restricts unstable ion-acoustic wavevectors to the cone $\cos\theta_k > M_{\min}(T_e/T_i, m_i/m_e)/M$ (where $M = V_i/c_s \le 1$ and $M_{\min}$ is the exact Penrose threshold Mach number), resonant wave–particle scattering ($\mathbf{k}\cdot\mathbf{v} = \omega_{R,j}$) vanishes identically inside the double cone $\theta_v < \theta_{v,\min} \approx \arcsin(M_{\min}/M)$ around the wall normal $\pm\hat{\mathbf{x}}$ (invariant even under specular sheath wave reflection). The wall loss cone $\theta_v \le \arccos\sqrt{\varepsilon_w/\varepsilon}$ lies strictly inside this dead cone for all energies $\varepsilon_w \le \varepsilon < \varepsilon_{\text{touch}} \equiv \varepsilon_w / [1 - (M_{\min}/M)^2]$. At the sheath edge ($M=1$):
     - **Langmuir (1925) Hg** ($T_e=2.0\,\text{eV}, T_i=0.03\,\text{eV}, \varepsilon_w = 5.2\,T_e$): $M_{\min} = 0.7183$, $\theta_{v,\min} = 45.91^\circ$, $\varepsilon_{\text{touch}} = 2.07\,\varepsilon_w$, covering **$99.81\%$** of the escaping Maxwellian wall flux.
     - **Lim & Ghim (2024) Ar 7 A** ($T_e=2.8\,\text{eV}, T_i=0.03\,\text{eV}, \varepsilon_w = 4.4\,T_e$): $M_{\min} = 0.6013$, $\theta_{v,\min} = 36.96^\circ$, $\varepsilon_{\text{touch}} = 1.57\,\varepsilon_w$, covering **$94.72\%$** of the escaping flux ($100.00\%$ at their low-density $T_e = 1.0\,\text{eV}$ point).
     - **Beving et al. (2022) He locked near threshold** ($T_e/T_i = 35$, threshold $27.315$): $M_{\min} = 0.8963$, $\theta_{v,\min} = 63.68^\circ$, $\varepsilon_{\text{touch}} = 5.09\,\varepsilon_w$, covering **$100.00\%$** of escaping flux.
     Inside the dead cone ($\theta_v \le 42^\circ$ in Hg, where $\theta_{v,\min} = 45.91^\circ$), only the non-resonant Lorentzian wing survives, giving $D_{\theta\theta}^{\text{IE}}/D_{\theta\theta}^{\text{LB}} \le 1.86\times 10^{-11}$ ($G=0.04$) and $\le 2.73\times 10^{-7}$ even if artificially boosted to $G = 9.0$.
   - *(d) Exact $(v_\phi/v)^2 \sim m_e/m_i$ energy-diffusion suppression, nonlinear-saturation ceiling, and amplitude-independent ion-heating self-quenching bound:* Everywhere in velocity space ($\theta_v \in [0^\circ, 90^\circ]$, including outside the dead cone where pitch-angle diffusion jumps by $10^7\text{--}10^8$), ion-acoustic energy diffusion is kinematically suppressed by $(\omega_{R,j}/(kv))^2 \le (v_{\phi,\max}/v)^2 \ll m_e/(2 m_i)(v_{Te}/v)^2$ (with $v_{\phi,\max}/c_s = 0.363$ in Hg, $0.476$ in Ar, $0.195$ in He). Relative to classical Chandrasekhar/Lenard–Balescu $e\text{--}e$ energy diffusion $D_{vv}^{\text{LB}}(v_c)$, $D_{vv}^{\text{IE}}/D_{vv}^{\text{LB}} \le 1.33\times 10^{-10}$ (Hg, $G=0.04$) and $\le 5.28\times 10^{-6}$ even at hypothetical $G = 9.0$. Even at **nonlinear ion-trapping saturation** ($W_E = n_e T_e / 36$), the tail-slope energy-relaxation mean free path satisfies $\lambda_{\varepsilon,\text{tail}}^{\text{sat}}(v_c) \ge 3.28\times 10^8\,\lambda_{De}$ ($10.9\,\text{km}$ in Hg), $\ge 5.62\times 10^7\,\lambda_{De}$ ($4.4\,\text{km}$ in Ar), and $\ge 5.98\times 10^6\,\lambda_{De}$ (He) across all pitch angles $\theta_v \in [0^\circ, 90^\circ]$. Independently of wave amplitude $\tilde{W}$ and presheath length $L_{\text{ps}}$, the steady-state ion-heating energy balance ($T_i \le T_i^{\text{th}}$, Beving et al. 2022) enforces the presheath-transit ceiling $N_{\varepsilon,\text{transit}} \equiv \nu_{\varepsilon,\text{tail}}^{\text{IE}}(v_c)\,L_{\text{ps}}/v_c \le (\nu_{\varepsilon,\text{tail}}^{\text{IE}}/\nu_{Ti}^{\text{IE}})(c_s/v_c) \le 8.67\times 10^{-6}$ (Hg, $G=0.04$; $\le 1.69\times 10^{-5}$ at $G=9.0$), $1.95\times 10^{-5}$ (Ar), and $1.04\times 10^{-4}$ (He), while dead-cone pitch-angle scattering ($\theta_v \le 30^\circ$) satisfies $N_{\theta,\text{transit}} \le 1.85\times 10^{-8}$ (Hg), $5.71\times 10^{-8}$ (Ar), and $3.52\times 10^{-7}$ (He).

2. **Constant-$\omega$ Kinetic WKB Convective-Gain Audit Across Benchmark Experiments:**
   Solving the full kinetic dielectric function ($Z'(\xi_e), Z'(\xi_i)$ with particle-conserving BGK ion–neutral collisions) and integrating $G(\omega) = 2\int_{x_0}^{x_{\text{se}}} (\gamma/v_g)\,dx$ along constant-$\omega$ WKB rays in Riemann's 1D presheath (proving parallel modes $\theta_k = 0$ strictly maximize $2\gamma/v_{gx}$) reveals that Baalrud et al. (2009)'s uniform-supersonic cold-ion estimate $\exp(\eta x/l)$ overestimates the local growth rate by $\ge 2.20\times$ even at $M=1$ ($\max[2\gamma/v_g] = 0.4554\,\eta/l$) and overestimates the integrated gain by $10^2\times$:
   - **Langmuir (1925) Hg** ($l/\lambda_{De} = 3308.7$, exact $\eta = 2.425$ vs. quoted $4.5$): ion-neutral collisions damp all modes everywhere ($\gamma_{\text{cBGK}}/\omega_{pi} = -7.09\times 10^{-5} < 0$, $G_{\text{cBGK}} = 0$); even collisionless, $G_{\text{collis}} = 0.0400$ ($\text{const }\nu_{i/n}$) to $0.0476$ ($\text{const }\lambda_{i/n}$). Reaching $G = 1$ requires $l/\lambda_{De} \ge 1.00\times 10^5$ (with BGK), and $G = 9$ requires $l/\lambda_{De} \ge 7.43\times 10^5$ ($225\times$ larger than Langmuir's presheath).
   - **Godyak & Alexandrovich (2015) Ar positive column** (all 6 Fig. 1 conditions, $1$ and $3\,\text{mTorr}$, $0.3\text{--}3.0\,\text{A}$): strongly damped everywhere ($G_{\text{cBGK}} = 0$, $G_{\text{collis}} \le 0.0418$).
   - **Lim & Ghim (2024) Ar multidipole test** ($0.1\,\text{mTorr}$, up to $7\,\text{A}$, $l/\lambda_{De} = 3948.9$): true gain is only $G_{\text{cBGK}} = 0.0159$ ($\text{const }\nu$) to $0.0338$ ($\text{const }\lambda$, $e^G \le 1.034$), quantitatively resolving their unexplained null observation against Baalrud (2009)'s predicted $\lambda_{De}/\lambda_{e-e}^{\text{LB+IE}} \sim 10^2$.

3. **Positive Tail-Replenishment Regime Boundaries (Classical Coulomb Fokker–Planck vs. High-Phase-Velocity Waves):**
   - Solving the steady-state isotropic $e\text{--}e$ Fokker–Planck loss-cone BVP for $u = \varepsilon/T_e \ge u_w = e\Delta\phi_s/T_e$ yields the closed-form Airy tail depletion law (matching the full Chandrasekhar numerical BVP to $< 5.5\times 10^{-3}$):
     $$\frac{f_0(u)}{f_M(u)} = g(u_w)\,e^{(u-u_w)/2}\frac{\operatorname{Ai}\!\left(\Lambda_c^{1/3}(u-u_w) + \frac{1}{4\Lambda_c^{2/3}}\right)}{\operatorname{Ai}\!\left(\frac{1}{4\Lambda_c^{2/3}}\right)}, \qquad \Lambda_c \equiv \frac{\lambda_c}{L_{\text{eff}}},\quad \lambda_c = \frac{v_{Te}}{\nu_c},\quad L_{\text{eff}} = \frac{4V}{S},$$
     separating **bulk Maxwellianization** ($\mathcal{B} \equiv \sqrt{2 m_i/m_e}/\Lambda_c \gg 1$, satisfied in Langmuir 1925 with $\mathcal{B} = 65.9$ and Lim & Ghim 7 A with $\mathcal{B} = 124.0$, but violated in Godyak 1 mTorr 1 A with $\mathcal{B} = 0.9$) from **classical tail preservation** ($\Lambda_c \lesssim 1$; violated in Langmuir 1925 with $\Lambda_c = 12.97$, giving $f_0/f_M = 0.431, 0.0382, 6.4\times 10^{-4}$ at $u_w, u_w+1, u_w+2$).
   - By the general electrostatic-wave kinematic bound, rapid wave-driven energy replenishment over discharge radius $R$ requires high phase speeds $v_\phi \sim v_c$ (electron-scale modes $\omega \sim \omega_{pe}$ such as cathode-beam-driven Langmuir waves, or localized oscillating-sheath heating), which eliminate both the dead cone and the $m_i/m_e$ penalty and require only $\tilde{W}_{\min}^{\text{EPW}} \approx (2\sqrt{u_w}\,R/\lambda_{De})^{-1} = 4.86\times 10^{-4}$ in Langmuir's Hg arc (versus the unphysical $\tilde{W}_{\min}^{\text{IA}} = 2.02\times 10^4$ for ion-acoustic waves).

4. **Quantitative Probe-Integration Masking Bounds (Langmuir $\ln I_e(V)$ vs. Druyvesteyn $d^2 I_e/dV^2$):**
   Even with $100\%$ collisionless wall loss of $|v_x| > v_c$, an omnidirectional probe measures $f_0(u) = f_M(u)\min(1, \sqrt{u_w/u})$ (slab) or $f_M(u)\min(1, 1 - \sqrt{1-u_w/u})$ (cylinder), whose double-integrated Langmuir current $\ln I_e(V)$ fits a straight line across 3 full decades with $T_{\text{fit}}/T_e = 0.9647$, RMS $= 0.0112\text{ dex}$, max deviation $4.7\%$ (slab, $u_w=5.2$) and $T_{\text{fit}}/T_e = 0.8393$, RMS $= 0.0384\text{ dex}$ (cylinder, $u_w=4.4$, matching the radial-vs-axial anisotropy observed in Godyak & Alexandrovich 2015 Fig. 1). When isotropic pitch-angle scattering drains the shell $u > u_w$ (Fokker–Planck tail), $I_e^{\text{FP}}(V)/I_i(V_f)$ drops to $6.1\times 10^{-4}$ at $eV = eV_f + T_e$, requiring ion-current subtraction accuracy $< 1.2\times 10^{-4}$ to resolve the depleted tail in $\ln[I(V) - I_i(V)]$, explaining why historical Langmuir traces appeared near-Maxwellian while modern $d^2I_e/dV^2$ diagnostics (Godyak & Alexandrovich 2015) expose strong non-Maxwellian depletion and anisotropy.

## Claim

partial result

## Which open part

PC-753 asks: *(i)* in which low-pressure discharge conditions the wall-depleted high-energy electron tail is genuinely replenished, *(ii)* what physical mechanism redistributes electron energy quickly enough to explain it, and *(iii)* when the originally reported near-Maxwellian shape persists under more sensitive measurements.

This result rigorously settles two core open components of the published dispute and establishes sharp regime boundaries for the third:
- **Refutes the leading published wave-scattering resolution** (presheath ion-acoustic instability-enhanced collisions, Baalrud, Callen & Hegna 2009/2010/2016/2020) via exact velocity-space tensor, dead-cone, WKB convective-gain, nonlinear-saturation, and ion-heating self-quenching theorems, simultaneously explaining the unexplained experimental null result of Lim & Ghim (2024) and connecting Beving, Hopkins & Baalrud (2022) to electron kinetics.
- **Establishes sharp necessary kinematic, energetic, collisional, and diagnostic conditions** separating genuine electron-tail replenishment (classical $e\text{--}e$ Fokker–Planck threshold $\Lambda_c \lesssim 1$, or electron-scale $\omega \sim \omega_{pe}$ / oscillating-sheath mechanisms with $\tilde{W} \gtrsim \lambda_{De}/(2\sqrt{u_w}R)$) from apparent near-Maxwellian probe traces caused by loss-cone angular averaging and double-integration/ion-subtraction masking.

What remains open (and why this is a `partial result` rather than a `full solution`): we do not perform new laboratory measurements (such as direct Thomson scattering of near-sheath EVDFs proposed by Lim & Ghim 2024) or full 2D/3D self-consistent kinetic PIC simulations of stratified positive columns (noted as missing by Godyak & Alexandrovich 2015) or hot-cathode mercury arcs with concurrent beam-plasma waves and oscillating sheaths.

## Derivation

### 1. Exact Kinetic-Operator Structure of $C_{\text{IE}}(f_e)$: Drag Cancellation, BBGKY Regularization, Energy-vs-Pitch-Angle Suppression, and Resonant Dead Cone

Starting from the BBGKY/dressed-particle instability-enhanced collision operator derived by Baalrud, Callen & Hegna (2008 PoP **15**, 092111 Eqs. 35–36; 2009 PRL **102**, 245005 Eqs. 1–2; 2010 PoP **17**, 055704 Eqs. 24, 28–38, 41, 44), the total instability-enhanced collision operator acting on species $s$ is
$$C_{\text{IE}}(f_s) = \sum_{s'} C_{\text{IE}}(f_s, f_{s'}) = -\frac{\partial}{\partial \mathbf{v}} \cdot \sum_{s'} \int d^3v'\, \mathcal{Q}_{\text{IE}}^{s,s'}(\mathbf{v}, \mathbf{v}') \cdot \left(\frac{1}{m_{s'}}\frac{\partial}{\partial \mathbf{v}'} - \frac{1}{m_s}\frac{\partial}{\partial \mathbf{v}}\right) f_s(\mathbf{v}) f_{s'}(\mathbf{v}'). \tag{1}$$
Before discarding the constant term in Eq. (24) of Baalrud et al. (2010), the factor $(1 - e^{-i(\omega_1 + \omega_2)t})$ evaluated at the instability poles $\omega_1 = \omega_j = \omega_{R,j} + i\gamma_j$ and $\omega_2 = -\omega_j^*$ yields $-(e^{2\gamma_j t} - 1)$, giving the **regularized** kernel
$$\mathcal{Q}_{\text{IE}}^{s,s'}(\mathbf{v}, \mathbf{v}') = \frac{2 q_s^2 q_{s'}^2}{\pi m_s} \int d^3k\,\frac{\mathbf{k}\mathbf{k}}{k^4} \sum_j \frac{\gamma_j\,(e^{2\gamma_j t} - 1)}{\left[(\omega_{R,j}-\mathbf{k}\cdot\mathbf{v})^2 + \gamma_j^2\right]\left[(\omega_{R,j}-\mathbf{k}\cdot\mathbf{v}')^2 + \gamma_j^2\right]\left|\partial\hat{\varepsilon}/\partial\omega\right|^2_{\omega_j}}. \tag{2}$$
*(Note on regularization:)* Dropping the $-1$ in $(e^{2\gamma_j t} - 1)$ (Baalrud et al. 2010 p. 9, Eqs. 30 and 44) leaves $\int d^3v'\,f_{s'}/[(\omega_R - \mathbf{k}\cdot\mathbf{v}')^2 + \gamma_j^2] \propto 1/\gamma_j$, producing a non-integrable logarithmic divergence $\int_{\gamma_j > 0} d^3k/\gamma_j(\mathbf{k}) = \infty$ along the marginal-stability surface $\gamma_j(\mathbf{k}) = 0$ and a nonzero kernel at $t = 0$. Retaining $(e^{2\gamma_j t} - 1)$ makes the 3D $\mathbf{k}$-integral regular ($\lim_{\gamma_j\to 0^+} (e^{2\gamma_j t}-1)/\gamma_j = 2t$), guarantees $\mathcal{Q}_{\text{IE}}(t=0) = 0$, and reduces the linear amplitude by $(e^G - 1)/e^G \approx G$ when $G = 2\gamma_j t \ll 1$.

#### Proposition 1A (Mode-by-Mode Drag Cancellation and Failure of Maxwellian $\mathcal{H}$-Theorem Scale Separation)
Splitting Eq. (1) into diffusion and drag terms, $C_{\text{IE}}(f_e) = \partial_{\mathbf{v}}\cdot(\mathcal{D}_{\text{IE,diff}}\cdot\partial_{\mathbf{v}} f_e) - \partial_{\mathbf{v}}\cdot(\mathbf{D}_{\text{IE,drag}} f_e)$, the drag contribution of field species $s' \in \{e, i\}$ at wavevector $\mathbf{k}$ and root $\omega_j(\mathbf{k})$ is proportional to
$$\mathcal{I}_{s'}(\mathbf{k}, \omega_j) \equiv \frac{4\pi q_{s'}^2}{k^2 m_{s'}} \int d^3v'\, \frac{(-\gamma_j)\,\mathbf{k}\cdot\partial f_{s'}/\partial\mathbf{v}'}{(\omega_{R,j}-\mathbf{k}\cdot\mathbf{v}')^2 + \gamma_j^2} = \operatorname{Im}\chi_{s'}(\mathbf{k}, \omega_j). \tag{3}$$
At every root of $\hat{\varepsilon}(\mathbf{k}, \omega_j) = 1 + \chi_e(\mathbf{k}, \omega_j) + \chi_i(\mathbf{k}, \omega_j) = 0$, $\operatorname{Im}\chi_i(\mathbf{k}, \omega_j) = -\operatorname{Im}\chi_e(\mathbf{k}, \omega_j)$ holds **identically mode-by-mode**, hence
$$\mathbf{D}_{\text{IE,drag}}^{e,i}(\mathbf{v}; \mathbf{k}) = -\mathbf{D}_{\text{IE,drag}}^{e,e}(\mathbf{v}; \mathbf{k}) \qquad \forall (\mathbf{v}, \mathbf{k}) \tag{4}$$
(verified to $|\mathbf{D}_{\text{drag}}^{e,i}/\mathbf{D}_{\text{drag}}^{e,e} + 1| < 10^{-12}$ in `verify.py` Check 2). For drifting Maxwellian ions ($\mathbf{V}_i$) and stationary Maxwellian electrons, evaluating the exact 1D Lorentzian integral via the plasma dispersion function $Z(w) = i\sqrt{\pi}\operatorname{wofz}(w)$ (exact for $\operatorname{Im}w > 0$),
$$I_{0,s'} \equiv \int d^3v'\,\frac{f_{s'}(\mathbf{v}')}{(\omega_R - \mathbf{k}\cdot\mathbf{v}')^2 + \gamma^2} = \frac{n_{s'}}{k^2 c_s^2}\,\frac{\operatorname{Im} Z(w_{s'})}{g\, \tilde{v}_{Ts'}}, \qquad w_{s'} = \frac{u_r - \tilde{u}_{s'} + i g}{\tilde{v}_{Ts'}}, \tag{5}$$
(where $u_r = \omega_R/(k c_s)$, $g = \gamma/(k c_s)$, $\tilde{v}_{Ts'} = v_{Ts'}/c_s$, $\tilde{u}_e = 0$, $\tilde{u}_i = M_{\text{eff}} = \hat{\mathbf{k}}\cdot\mathbf{V}_i/c_s$), shows that the ratio of ion-to-electron diffusion sources is $\mathcal{D}_{\text{IE,diff}}^{e,i}/\mathcal{D}_{\text{IE,diff}}^{e,e} = I_{0,i}/I_{0,e} \approx \frac{g \tilde{v}_{Te}}{\sqrt{\pi}(u_r - M_{\text{eff}})^2} \in [0.02, 0.10]$ across unstable modes (the $\sqrt{m_e/m_i}$ in $g$ cancels $\tilde{v}_{Te} = \sqrt{2 m_i/m_e}$). Thus $C_{\text{IE}}(f_e, f_i)$ acts on the **exact same timescale** as $C_{\text{IE}}(f_e, f_e)$: dropping $C_{\text{IE}}(f_e, f_i)$ (Baalrud et al. 2009; 2010 Secs. IV.f and V.A) is invalid. The total electron operator is purely diffusive,
$$C_{\text{IE}}(f_e) = \frac{\partial}{\partial \mathbf{v}} \cdot \left(\mathcal{D}_{\text{IE}}(\mathbf{v}) \cdot \frac{\partial f_e}{\partial \mathbf{v}}\right), \qquad \mathcal{D}_{\text{IE}}(\mathbf{v}) = \frac{8\pi e^2}{m_e^2}\sum_j \int d^3k\,\frac{\mathbf{k}\mathbf{k}}{k^4}\frac{\gamma_j\,\mathcal{E}_j^{\text{kin}}(\mathbf{k})}{(\omega_{R,j} - \mathbf{k}\cdot\mathbf{v})^2 + \gamma_j^2}, \tag{6}$$
where $\mathcal{E}_j^{\text{kin}}(\mathbf{k}) = \sum_{s'}\frac{q_{s'}^2(e^{2\gamma_j t}-1)}{4\pi^2|\partial\hat{\varepsilon}/\partial\omega|^2_{\omega_j}} I_{0,s'}$. For a stationary Maxwellian $f_{Me}$, $\mathcal{D}_{\text{IE}}\cdot\partial_{\mathbf{v}} f_{Me} \neq 0$, and the electron energy moment is strictly positive (heating, not Maxwellianization):
$$\dot{K}_e \equiv \int d^3v\,\frac{1}{2}m_e v^2 C_{\text{IE}}(f_{Me}) = \int d^3v\,\frac{2 m_e}{v_{Te}^2} f_{Me}(\mathbf{v})\,\mathbf{v}\cdot\mathcal{D}_{\text{IE}}(\mathbf{v})\cdot\mathbf{v} > 0, \tag{7}$$
reflecting electron Landau absorption from the negative-energy slow ion-acoustic mode $\omega_- = \mathbf{k}\cdot\mathbf{V}_i - k c_s/\sqrt{1+k^2\lambda_{De}^2}$ ($\partial\operatorname{Re}\hat{\varepsilon}/\partial\omega|_{\omega_-} < 0$).

#### Proposition 1B (Exact Velocity-Space Resonant Dead Cone for Normal-Incidence Wall-Tail Electrons)
Let the wall normal (and ion flow direction) be $\hat{\mathbf{x}}$, with polar angle $\theta_k = \angle(\mathbf{k}, \hat{\mathbf{x}})$ and electron pitch angle $\theta_v = \angle(\mathbf{v}, \hat{\mathbf{x}})$. In a plasma with finite $T_e/T_i$, the exact Penrose stability criterion (Baalrud 2016 Eqs. 2–4) gives a minimum effective drift Mach number $M_{\min}(T_e/T_i, m_i/m_e)$ below which no wavenumber is unstable. Since the drift along $\hat{\mathbf{k}}$ is $M_{\text{eff}} = M\cos\theta_k$, all unstable wavevectors lie inside the cone
$$|\cos\theta_k| > \frac{M_{\min}}{M} \quad \Longleftrightarrow \quad 0 \le \theta_k < \theta_{k,\max} \equiv \arccos\!\left(\frac{M_{\min}}{M}\right) < \frac{\pi}{2} \tag{8}$$
(for the $\cos\theta_k > 0$ hemisphere; the $\cos\theta_k < 0$ hemisphere is its exact $\mathbf{k}\to-\mathbf{k}$ mirror). For an electron of speed $v \gg V_i$, writing $\mathbf{k}\cdot\mathbf{v} = k v(\cos\theta_k\cos\theta_v + \sin\theta_k\sin\theta_v\cos\varphi)$, exact Cherenkov resonance $\mathbf{k}\cdot\mathbf{v} = \omega_{R,j}(\mathbf{k}) \in (0, k V_i \cos\theta_k)$ requires
$$|\omega_{R,j}(\mathbf{k}) - k v \cos\theta_k\cos\theta_v| \le k v \sin\theta_k\sin\theta_v \iff \theta_v + \theta_k \ge \arccos\!\left(\frac{\omega_{R,j}}{k v}\right) = \frac{\pi}{2} - \mathcal{O}\!\left(\frac{c_s}{v}\right). \tag{9}$$
Therefore, **for every electron inside the double cone around $\pm\hat{\mathbf{x}}$**,
$$\theta_v < \theta_{v,\min} \equiv \frac{\pi}{2} - \theta_{k,\max} = \arcsin\!\left(\frac{M_{\min}}{M}\right) \qquad \text{or} \qquad \pi - \theta_v < \theta_{v,\min} \tag{10}$$
(up to $\mathcal{O}(c_s/v) \sim 10^{-3}$), **resonant wave–particle scattering vanishes identically** ($\delta(\omega_{R,j} - \mathbf{k}\cdot\mathbf{v}) \equiv 0$ for all $\mathbf{k} \in \mathcal{K}_u$). Specular sheath reflection of ion-acoustic waves ($k_x \to -k_x, \mathbf{k}_\perp \to \mathbf{k}_\perp$; Beving et al. 2022 and references therein) preserves $|\cos\theta_k| > M_{\min}/M$ and leaves the dead cone (10) unchanged.

At energy $\varepsilon = \frac{1}{2}m_e v^2 > \varepsilon_w = e\Delta\phi_s$, the wall loss cone is $\theta_v \le \theta_{\text{loss}}(\varepsilon) = \arccos\sqrt{\varepsilon_w/\varepsilon}$. Thus the loss cone is **completely disjoint** from the resonant scattering zone until $\theta_{\text{loss}}(\varepsilon) = \theta_{v,\min}$, defining the exact touching energy
$$\frac{\varepsilon_{\text{touch}}}{\varepsilon_w} = \frac{1}{\cos^2\theta_{v,\min}} = \frac{1}{1 - (M_{\min}/M)^2}. \tag{11}$$
For a Maxwellian flux escaping to the wall ($v_x > v_c = \sqrt{2\varepsilon_w/m_e}$), integrating over $v_\perp < v_x\cot\theta_{k,\max}$ yields the exact closed-form fractions lying inside the resonant dead cone:
$$f_{\text{dead}}(v_c) = 1 - \exp\!\left(-u_w\frac{M_{\min}^2}{M^2 - M_{\min}^2}\right), \qquad F_{\text{dead,flux}} = 1 - \left(1 - \frac{M_{\min}^2}{M^2}\right)\exp\!\left(-u_w\frac{M_{\min}^2}{M^2 - M_{\min}^2}\right), \tag{12}$$
where $u_w = \varepsilon_w/T_e$. Evaluating Eqs. (8)–(12) at the sheath edge ($M = 1$) gives $F_{\text{dead,flux}} = 99.81\%$ ($\varepsilon_{\text{touch}} = 2.07\,\varepsilon_w$) in Langmuir (1925) Hg, $94.72\%$ ($1.57\,\varepsilon_w$) in Lim & Ghim (2024) Ar 7 A ($100.00\%$ at $1\,\text{eV}$), and $100.00\%$ ($5.09\,\varepsilon_w$) in Beving et al. (2022) He at $T_e/T_i = 35$.

#### Proposition 1C (Distinction Between Pitch-Angle Isotropization and Energy Diffusion: Exact $(v_\phi/v)^2$ Suppression, Saturation Ceiling, and Self-Quenching Bound)
Projecting $\mathcal{D}_{\text{IE}}(\mathbf{v})$ in Eq. (6) onto spherical velocity unit vectors $(\hat{\mathbf{e}}_v, \hat{\mathbf{e}}_\theta, \hat{\mathbf{e}}_\phi)$ separates the two physical channels of tail replenishment:
- **Channel (a) — Pitch-angle isotropization** ($D_{\theta\theta}^{\text{IE}} = \hat{\mathbf{e}}_\theta\cdot\mathcal{D}_{\text{IE}}\cdot\hat{\mathbf{e}}_\theta$, moving trapped high-energy electrons $|v_x|<v_c, v>v_c$ into the loss cone $|v_x|>v_c$ at fixed energy): Outside the dead cone ($\theta_v > \theta_{v,\min}$), resonant scattering gives $D_{\theta\theta,\text{res}}^{\text{IE}} \propto v^{-1}$ ($\nu_\theta^{\text{IE}} \propto v^{-3}$). Inside the dead cone ($\theta_v < \theta_{v,\min}$), $D_{\theta\theta,\text{res}}^{\text{IE}} \equiv 0$, and only the non-resonant Lorentzian wing survives, suppressed by $\mathcal{O}(\gamma/(kv)) \sim (m_e/m_i)(v_{Te}/v)$: exact 3D integration using the closed-form residue integrals $J_n(a,b,g) = \int_0^{2\pi} \frac{\cos^n\varphi\,g}{(a - b\cos\varphi)^2 + g^2}\,d\varphi = \operatorname{Im}\left[\int_0^{2\pi}\frac{\cos^n\varphi\,d\varphi}{a - i g - b\cos\varphi}\right]$ (verified to $6.29\times 10^{-16}$ against 32,000-point quadrature) gives $D_{\theta\theta}^{\text{lor}}/D_{\theta\theta}^{\text{LB}} = 9.40\times 10^{-13}$ at $\theta_v = 0^\circ$ ($\le 1.86\times 10^{-11}$ for $\theta_v \le 42^\circ$, $G = 0.04$) and $8.40\times 10^{-9}$ at $\theta_v = 0^\circ$ ($\le 2.73\times 10^{-7}$ for $\theta_v \le 42^\circ$) even at hypothetical $G = 9.0$ in Langmuir's Hg plasma.
- **Channel (b) — Energy-space refilling** ($D_{vv}^{\text{IE}} = \hat{\mathbf{e}}_v\cdot\mathcal{D}_{\text{IE}}\cdot\hat{\mathbf{e}}_v$, diffusing electrons across $\varepsilon = \varepsilon_w$): On every resonant surface $\mathbf{k}\cdot\mathbf{v} = \omega_{R,j}$, $(\hat{\mathbf{k}}\cdot\hat{\mathbf{e}}_v)^2 = (\omega_{R,j}/(kv))^2 \le (v_{\phi,\max}/v)^2$, giving the **exact** ratio bound
$$\frac{D_{vv,\text{res}}^{\text{IE}}(\mathbf{v})}{D_{\theta\theta,\text{res}}^{\text{IE}}(\mathbf{v}) + D_{\phi\phi,\text{res}}^{\text{IE}}(\mathbf{v})} \le \frac{v_{\phi,\max}^2}{v^2 - v_{\phi,\max}^2} < \frac{c_s^2}{v^2 - c_s^2} \approx \frac{m_e}{2 m_i}\left(\frac{v_{Te}}{v}\right)^2. \tag{13}$$
Furthermore, the exact subsonic Doppler-shifted phase speed satisfies $v_{\phi,\max}/c_s = \max_{\mathcal{K}_u}[\operatorname{Re}\Omega] < 1$ ($0.363$ in Hg at $T_e/T_i=66.7$, $0.476$ in Ar at $93.3$, $0.195$ in He at $35$), adding another order-of-magnitude suppression ($v_{\phi,\max}^2/v_c^2 = 3.4\times 10^{-8}$ in Hg). The non-resonant Lorentzian wing in $D_{vv}^{\text{IE}}$ (exact elementary integral $\int_{-1}^1 \mu^2\beta/[(\mu-\alpha)^2+\beta^2]\,d\mu = 2\beta + \mathcal{O}(\alpha^2)$) is likewise $\mathcal{O}(\gamma/(kv)) \sim (m_e/m_i)(v_{Te}/v)$ (and represents reversible adiabatic quiver energy). Compared with classical Chandrasekhar/Lenard–Balescu $e\text{--}e$ energy diffusion $D_{vv}^{\text{LB}}(v) = (4\pi n_e e^4\ln\Lambda / m_e^2)\,G(v/v_{Te})/v \sim v_{Te}^2/v^3$, both scale identically with $v$ in the resonant tail, leaving $D_{vv}^{\text{IE}}/D_{vv}^{\text{LB}} \sim (v_{\phi,\max}/v_{Te})^2 (\nu_{\perp,\text{IE}}/\nu_{\perp,\text{LB}})$: in Hg at $v = v_c$, $D_{vv}^{\text{lor}}/D_{vv}^{\text{LB}} = 4.74\times 10^{-11}\text{--}1.33\times 10^{-10}$ ($G=0.04$) and $\le 5.28\times 10^{-6}$ even at hypothetical $G = 9.0$ across all $\theta_v \in [0^\circ, 90^\circ]$.

Normalizing the electrostatic field energy $W_E = \int d^3k\,\mathcal{E}^{\text{kin}}(\mathbf{k})/k^2 = \tilde{W}\,n_e T_e$ to the **nonlinear ion-trapping saturation ceiling** $\tilde{W}_{\text{sat}} = 1/36$ (Lafleur et al. 2016, cited in Beving et al. 2022) removes all $n\lambda_{De}^3$ and $G$ dependence via
$$\frac{D_{vv}^{\text{IE}}(\mathbf{v})}{\omega_{pe} v_{Te}^2} = \frac{\tilde{W}}{\sqrt{2}}\,\frac{v_{Te}}{c_s}\,\frac{\mathcal{S}_{vv}(\mathbf{v})}{\mathcal{S}_E}, \qquad \nu_{\varepsilon,\text{tail}}^{\text{IE}}(v_c) \equiv 4 u_w \frac{D_{vv}^{\text{IE}}(v_c)}{v_{Te}^2}, \qquad \frac{\lambda_{\varepsilon,\text{tail}}^{\text{sat}}(v_c)}{\lambda_{De}} = \frac{\sqrt{2}}{4\sqrt{u_w}\,[D_{vv}^{\text{IE}}(v_c)/(\omega_{pe} v_{Te}^2)]_{\tilde{W}=1/36}}, \tag{14}$$
where $\nu_{\varepsilon,\text{tail}}$ is the exact Fokker–Planck relaxation rate for a tail scale $\Delta\varepsilon = T_e$ ($\Delta v = v_{Te}^2/(2v_c)$). Exact 3D graded Gauss–Legendre evaluation (checked against the analytical $Z'(\omega_e)$ 3D velocity-moment identity to $5.56\times 10^{-10}$ and converged to $0.47\%$ at $\theta_v = 90^\circ$ between $44\times 26$ and $64\times 40$ grids) gives $\lambda_{\varepsilon,\text{tail}}^{\text{sat}}(v_c)/\lambda_{De} \ge 3.28\times 10^8$ ($10.9\,\text{km}$ in Hg; $9.18\times 10^8$ inside dead cone; $\ge 1.21\times 10^8$ even for the narrowed $G=9.0$ spectrum), $\ge 5.62\times 10^7$ ($4.4\,\text{km}$ in Ar), and $\ge 5.98\times 10^6$ (He).

Finally, computing the exact rest-frame ion heating rate $\nu_{Ti}^{\text{IE}} = Q_{i,\text{rest}}/(\frac{3}{2} n_i T_i)$ from Eq. (52) of Baalrud et al. (2010),
$$\frac{\nu_{Ti}^{\text{IE}}}{\omega_{pe}\tilde{W}} = \frac{4}{3\sqrt{m_i/m_e}}\frac{T_e}{T_i}\left\langle \kappa g B_{i,\text{rest}}(\mathbf{k}) \right\rangle_W, \qquad B_{i,\text{rest}} = -\frac{T_e/T_i}{2\kappa^2}\left[\frac{u_r - M_{\text{eff}}}{g}\operatorname{Im}Z'(w_i) + \operatorname{Re}Z'(w_i)\right], \tag{15}$$
(verified to satisfy total energy conservation $B_{e,\text{lab}} + B_{i,\text{lab}} = -1$ to $< 2.3\times 10^{-12}$), yields $\nu_{Ti}^{\text{IE}}/\nu_{Te}^{\text{IE}} \approx 71\text{--}103$. Since steady-state ion heating in a presheath of length $L_{\text{ps}}$ locks $T_i$ to marginal stability $T_i^{\text{th}} \approx T_e/30$ (Beving et al. 2022), $\int_0^{L_{\text{ps}}} \nu_{Ti}^{\text{IE}}\,dx/c_s \lesssim 1$, which implies the **amplitude- and length-independent presheath-transit ceiling** across all $\theta_v \in [0^\circ, 90^\circ]$:
$$N_{\varepsilon,\text{transit}}(v_c, \theta_v) \equiv \int_0^{L_{\text{ps}}} \nu_{\varepsilon,\text{tail}}^{\text{IE}}(v_c, \theta_v)\,\frac{dx}{v_c} \lesssim \frac{\nu_{\varepsilon,\text{tail}}^{\text{IE}}(v_c, \theta_v)}{\nu_{Ti}^{\text{IE}}}\,\frac{c_s}{v_c} \le \begin{cases} 8.67\times 10^{-6} & (\text{Hg, } G=0.04;\; 1.69\times 10^{-5}\text{ at } G=9.0),\\ 1.95\times 10^{-5} & (\text{Ar, } T_e/T_i=93.3),\\ 1.04\times 10^{-4} & (\text{He, } T_e/T_i=35.0), \end{cases} \tag{16}$$
while for pitch-angle scattering $N_{\theta,\text{transit}} \lesssim (\nu_\theta^{\text{IE}}/\nu_{Ti}^{\text{IE}})(c_s/v_c)$ reaches $1.34\text{--}5.69$ outside the dead cone ($\theta_v = 90^\circ$) but remains $\le 1.85\times 10^{-8}$ (Hg), $5.71\times 10^{-8}$ (Ar), and $3.52\times 10^{-7}$ (He) inside the dead cone ($\theta_v \le 30^\circ$).

---

### 2. Full Kinetic Dispersion and Constant-$\omega$ WKB Convective-Gain Audit in Riemann's Presheath

In Baalrud et al. (2009) Eqs. (7)–(9), the convective amplification exponent $2\gamma t \approx \eta x/l$ with $\eta \equiv (l/\lambda_{De})\sqrt{\pi m_e/(16 M_i)}$ was adapted from Baalrud et al. (2008) Sec. V, where a **uniform supersonic** ion flow $u \approx 2 c_s$ was assumed. In an inhomogeneous subsonic presheath ($M(x) = V_i(x)/c_s \le 1$), three exact corrections enter:
1. **Subsonic $2\gamma/v_{gx}$ ceiling and strict parallel optimality:** From the cold-ion collisionless dispersion $\omega_r = k V_i \cos\theta_k - k c_s/\sqrt{1+\kappa^2}$, $v_{gx} = c_s[M - \cos\theta_k/(1+\kappa^2)^{3/2}] > 0$ for all unstable modes ($M\cos\theta_k > (1+\kappa^2)^{-1/2}$). Because increasing $\theta_k$ simultaneously decreases $\gamma$ (via $M_{\text{eff}} = M\cos\theta_k$) and increases $v_{gx}$, parallel waves ($\theta_k = 0$) strictly maximize $2\gamma/v_{gx}$ at every $x$. Even at the sheath edge ($M = 1, \theta_k = 0$),
$$\max_{\kappa > 0}\frac{2\gamma(\kappa, M=1)/v_g(\kappa, M=1)}{\eta/l} = \max_{\kappa > 0}\frac{2\sqrt{2}\,\kappa\,(1 - (1+\kappa^2)^{-1/2})}{(1+\kappa^2)^{3/2}\,(1 - (1+\kappa^2)^{-3/2})} = 0.4554 < 1. \tag{17}$$
Moreover, for Langmuir's Hg parameters stated in Baalrud et al. (2009) pp. 4, 7 ($n_e = 10^{11}\,\text{cm}^{-3}, T_e = 2\,\text{eV}, l = 11\,\text{cm}, M_{\text{Hg}}/m_e = 365{,}657$), $\lambda_{De} = 3.323\times 10^{-3}\,\text{cm}$ gives $\eta = 2.425$ ($2\eta = 4.849$), not the quoted $\eta \approx 4.5$.
2. **Exact constant-$\omega$ WKB ray tracing with kinetic $Z'$ and particle-conserving BGK collisions:** In a steady 1D presheath (Riemann Eq. 10 of Baalrud 2009: $e\phi/T_e = \ln(c_s/V_i)$, $n_e(x) = n_{\text{se}}/M(x)$, $\lambda_{De}(x) = \lambda_{De,\text{se}}\sqrt{M(x)}$, $dx/l = (1-M^2)M^{-2}dM$ for constant $\nu_{i/n}=c_s/l$ or $(1-M^2)M^{-3}dM$ for constant $\lambda_{i/n}=l$, integrated from $x_s - 2l$ to $x_s$), the physical angular frequency $\omega = \text{const}$ is conserved along rays. Solving the exact kinetic dielectric equation
$$\hat{\varepsilon}(\kappa, \Omega) = 1 - \frac{1}{2\kappa^2} Z'\!\left(\frac{\Omega}{\sqrt{2 m_i/m_e}}\right) - \frac{T_e/T_i}{2\kappa^2}\frac{Z'\!\left(\frac{\Omega - M + i\tilde{\nu}}{\sqrt{2 T_i/T_e}}\right)}{1 + \frac{i\tilde{\nu}}{\sqrt{2 T_i/T_e}}\,Z\!\left(\frac{\Omega - M + i\tilde{\nu}}{\sqrt{2 T_i/T_e}}\right)} = 0, \qquad \tilde{\nu} = \frac{\nu_{i/n}}{k c_s}, \tag{18}$$
and integrating $G_{\max} = \max_\omega 2\int_{x_0(\omega)}^{x_{\text{se}}} [\gamma(\omega, x)/v_g(\omega, x)]\,dx$ yields (Check 6 of `verify.py`):
- **Langmuir (1925) Hg:** $\gamma_{\text{cBGK}}/\omega_{pi} = -7.09\times 10^{-5}$ at $M=1$ (damped everywhere, $G_{\text{cBGK}} = 0$ for both constant-$\nu$ and constant-$\lambda$, both conserving and simple BGK); even collisionless, $G_{\text{collis}} = 0.0400$ ($\text{const }\nu$) / $0.0476$ ($\text{const }\lambda$). Reaching $G = 1$ requires $l/\lambda_{De} \ge 100{,}121$ (with cBGK; $82{,}551$ collisionless), and $G = 9$ requires $l/\lambda_{De} \ge 742{,}960$.
- **Godyak & Alexandrovich (2015) Ar** (all 6 Fig. 1 conditions, $\sigma_{\text{in}} = 10^{-14}\,\text{cm}^2$): $G_{\text{cBGK}} = 0$ everywhere ($\gamma_{\text{cBGK}}/\omega_{pi} \in [-1.40\times 10^{-2}, -1.82\times 10^{-3}]$), $G_{\text{collis}} \le 0.0418$.
- **Lim & Ghim (2024) Ar 0.1 mTorr 7 A** ($n_e = 2.5\times 10^{10}\,\text{cm}^{-3}, T_e = 2.8\,\text{eV}, l/\lambda_{De} = 3948.9$): $G_{\text{cBGK}} = 0.0159$ ($\text{const }\nu$) / $0.0338$ ($\text{const }\lambda$, $e^G = 1.034$), $G_{\text{collis}} = 0.2584\text{--}0.3360$. Reaching $G = 1$ requires $l/\lambda_{De} \ge 21{,}873$, and $G = 9$ requires $l/\lambda_{De} \ge 137{,}610$. This quantitatively resolves the experimental null result of Lim & Ghim (2024).
- **Beving et al. (2022) He 0.01 mTorr 6 eV** ($L/2 = 25\,\text{cm}, l/\lambda_{De} = 354.5$, ion-neutral charge-exchange length $10\,\text{m}$): single-pass $G_{\text{collis}} = 0.2086$, $G_{\text{cBGK}} = 0.1693$ ($e^G = 1.18\text{--}1.23$, consistent with their observed excess right-moving wave growth $(1+1.22)/(1+0.71) = 1.30$ and their finding that sheath wave reflection sustains presheath/bulk ion heating).

---

### 3. Positive Regime Boundaries: Exact Steady-State $e\text{--}e$ Fokker–Planck Loss-Cone BVP and General Wave Criterion

#### Closed-Form Airy Fokker–Planck Tail Depletion Law (Classical $e\text{--}e$ Collisions)
In dimensionless energy $u = \varepsilon/T_e = (v/v_{Te})^2$, the isotropic Chandrasekhar/Landau $e\text{--}e$ collision operator acting on $f_0(u) = f_M(u)\,g(u)$ (where $f_M(u) \propto e^{-u}$ and $g(u) = f_0/f_M$ is the depletion factor) is
$$C_{ee}(f_0) = \frac{\nu_c}{\sqrt{u}}\frac{d}{du}\!\left[\mu(u)\,e^{-u}\,g'(u)\right], \qquad \nu_c = \frac{n_e e^4\ln\Lambda}{2\pi\varepsilon_0^2 m_e^2 v_{Te}^3} = \sqrt{2}\,\frac{\omega_{pe}\ln\Lambda}{8\pi N_D}, \qquad \mu(u) = \operatorname{erf}(\sqrt{u}) - \frac{2}{\sqrt{\pi}}\sqrt{u}\,e^{-u}. \tag{19}$$
In a bounded discharge of volume $V$ and wall area $S$ (mean chord $L_{\text{eff}} = 4V/S = \frac{4}{3}R$ for a sphere, $2R$ for a cylinder), the wall-escape loss rate for an isotropized energy shell $u > u_w$ is $\nu_{\text{loss}}(u) = (v/L_{\text{eff}})(1 - u_w/u)$. Setting $\Lambda_c \equiv \lambda_c / L_{\text{eff}}$ (with $\lambda_c = v_{Te}/\nu_c$), the steady-state Fokker–Planck equation for $u \ge u_w$ is
$$\mu(u) g''(u) + (\mu'(u) - \mu(u)) g'(u) - \Lambda_c (u - u_w) g(u) = 0, \qquad g(u_w) - \alpha_{\text{match}} g'(u_w^+) = 1, \tag{20}$$
where $\alpha_{\text{match}} = \mu(u_w)e^{-u_w}\int_1^{u_w} e^{u'}/\mu(u')\,du' \approx 1.03\text{--}1.04$ enforces flux continuity with the trapped bulk $1 \le u \le u_w$. Since $1 - \mu(u) \lesssim 10^{-2}$ for $u \ge u_w \ge 4.4$, setting $\mu = 1$ and $g(u) = e^{(u-u_w)/2} y(u)$ reduces Eq. (20) to the exact Airy equation $y'' - [\frac{1}{4} + \Lambda_c(u-u_w)]y = 0$, giving the closed-form solution
$$g(u) = g(u_w)\,e^{(u-u_w)/2}\frac{\operatorname{Ai}\!\left(\Lambda_c^{1/3}(u-u_w) + \frac{1}{4\Lambda_c^{2/3}}\right)}{\operatorname{Ai}\!\left(\frac{1}{4\Lambda_c^{2/3}}\right)}, \qquad g(u_w) = \left[1 - \alpha_{\text{match}}\!\left(\frac{1}{2} + \Lambda_c^{1/3}\frac{\operatorname{Ai}'(z_0)}{\operatorname{Ai}(z_0)}\right)\right]^{-1}, \tag{21}$$
with $z_0 = (4\Lambda_c^{2/3})^{-1}$. Equation (21) matches the full numerical Chandrasekhar BVP (20) to $\max|g_{\text{BVP}} - g_{\text{Airy}}| \le 5.44\times 10^{-3}$ across all four experimental regimes (Check 7). This yields two sharp Coulomb thresholds:
1. **Bulk Maxwellianization** ($u < u_w$, trapped residence time $\tau_{\text{conf}} \sim L_{\text{eff}}/c_s$): $\mathcal{B} \equiv \nu_c\tau_{\text{conf}} = \sqrt{2 m_i/m_e}/\Lambda_c \gtrsim 1$. This is strongly satisfied in Langmuir (1925) Hg ($\mathcal{B} = 65.9$) and Lim & Ghim (2024) Ar 7 A ($\mathcal{B} = 124.0$), marginal in Godyak (2015) Ar 3 mTorr 3 A ($\mathcal{B} = 5.4$), and **violated** in Godyak (2015) Ar 1 mTorr 1 A ($\mathcal{B} = 0.9$), explaining why Godyak observed non-Maxwellian bulk EEPFs even below $\varepsilon^* = 11.8\,\text{eV}$.
2. **Tail preservation** ($u > u_w$): requires $\Lambda_c \lesssim 1$; for $\Lambda_c \gg 1$, $f_0/f_M$ decays on the energy scale $\Delta\varepsilon_{\text{dep}} = T_e\,\Lambda_c^{-1/3}$. In Langmuir (1925) Hg ($\Lambda_c = 12.97$), classical $e\text{--}e$ collisions alone deplete the tail to $g(u_w) = 0.431$, $g(u_w+1) = 0.0382$, $g(u_w+2) = 6.4\times 10^{-4}$.

#### General Electrostatic-Wave Kinematic Criterion
For an electrostatic wave band of phase speed $v_\phi = \omega_R/k$ and normalized field energy density $\tilde{W} = \langle\delta E^2\rangle/(8\pi n_e T_e)$ to replenish the escaping tail ($v_x \ge v_c$) over radius $R$, both the dead cone and energy-diffusion bottleneck must be overcome. For electron-scale plasma waves ($\omega \approx \omega_{pe}, v_\phi \approx v_c, \Delta k \sim \omega_{pe}/v_c$, e.g. primary cathode-beam-driven Langmuir waves observed by Merrill & Webb 1939, cited in Godyak & Alexandrovich 2015 and Wikipedia), $(\hat{\mathbf{k}}\cdot\hat{\mathbf{e}}_v)^2 \sim 1$ for normal-incidence tail electrons (no dead cone, no $m_e/m_i$ penalty), yielding $D_{vv}^{\text{EPW}}(v_c) \sim \omega_{pe}\tilde{W} v_{Te}^2$, $\nu_{\varepsilon,\text{tail}}^{\text{EPW}}(v_c) \sim 4 u_w \omega_{pe}\tilde{W}$, and $\lambda_{\varepsilon,\text{tail}}^{\text{EPW}} \le R$ for
$$\tilde{W} \ge \tilde{W}_{\min}^{\text{EPW}} \approx \frac{1}{2\sqrt{u_w}}\,\frac{\lambda_{De}}{R}. \tag{22}$$
This gives $\tilde{W}_{\min}^{\text{EPW}} = 4.86\times 10^{-4}$ in Langmuir (1925) Hg (easily reached by hot-filament primary electron beams, and absent in Godyak's quiescent plasma-cathode positive column and Lim & Ghim's bulk-far-from-filament probe sheath), whereas ion-acoustic waves require the unphysical $\tilde{W}_{\min}^{\text{IA}} = \frac{1}{36}(\lambda_{\varepsilon,\text{tail}}^{\text{sat}}/R) = 2.02\times 10^4$ (Hg) and $4.10\times 10^2$ (Lim & Ghim Ar 7 A). Similarly, localized oscillating sheaths at $\omega \gtrsim v_c/s$ (Gabor, Ash & Dracott 1955, cited in Baalrud et al. 2009 and Godyak & Alexandrovich 2015; RF sheaths) evade the homogeneous Cherenkov dead cone via localized boundary reflection kicks $\Delta v_x \sim 2 u_{\text{sheath}}$.

---

### 4. Probe-Integration Masking Theorem: Langmuir $\ln I_e(V)$ vs. Druyvesteyn $d^2 I_e/dV^2$

For an isotropic EEPF $f_0(u)$, the retarded electron current to an omnidirectional probe at $eV/T_e = \eta$ is $I_e(\eta) = \int_\eta^\infty (u - \eta) f_0(u)\,du$, so $I_e'(\eta) = -\int_\eta^\infty f_0(u)\,du$ and $I_e''(\eta) = f_0(\eta)$ (Druyvesteyn formula). The apparent local Langmuir temperature is $T_{\text{app}}^I(\eta)/T_e = -I_e(\eta)/I_e'(\eta) = \langle u - \eta \rangle_{u \ge \eta}$.
1. **Collisionless loss-cone angular averaging:** If wall loss removes $|v_x| > v_c$ without isotropizing the trapped shell $|v_x| < v_c$, the omnidirectional EEPF is $f_0(u) = f_M(u)\min(1, \sqrt{u_w/u})$ (planar slab) or $f_M(u)\min(1, 1 - \sqrt{1 - u_w/u})$ (cylinder, $v_\perp < v_c$). Even with $100\%$ collisionless wall depletion, double integration smooths the mild algebraic prefactor so that $\ln I_e(\eta)$ across 3 full decades fits a straight line with $T_{\text{fit}}/T_e = 0.9647$, RMS $= 0.0112\text{ dex}$, max deviation $4.7\%$ (slab, $u_w = 5.2$), and $T_{\text{fit}}/T_e = 0.8393$, RMS $= 0.0384\text{ dex}$ (cylinder, $u_w = 4.4$). In a cylinder, axially directed electrons survive while radially directed electrons escape, directly matching the rotatable-probe anisotropy at $\varepsilon > 20\text{--}25\,\text{eV} \approx eV_f$ in Godyak & Alexandrovich (2015) Fig. 1.
2. **Ion-current subtraction masking:** When pitch-angle scattering drains the shell $u > u_w$ into the exact Fokker–Planck tail (Eq. 21, Langmuir Hg $\Lambda_c = 12.97$), the retarded electron current relative to the ion saturation current $I_i \approx I_M(u_w) = e^{-u_w}$ falls to $I_e^{\text{FP}}(u_w)/I_i = 0.04186$, $I_e^{\text{FP}}(u_w+1)/I_i = 6.1\times 10^{-4}$, and $I_e^{\text{FP}}(u_w+2)/I_i = 2\times 10^{-6}$. Resolving the depleted tail above $V_f + T_e/e$ via $\ln[I(V) - I_i(V)]$ therefore requires ion-current subtraction accuracy $< 1.2\times 10^{-4}$ (impossible graphically, whereas $d^2 I/dV^2$ annihilates any linear ion-current component identically).

## Verification

The self-contained script `verify.py` (stdlib + `numpy` + `scipy`, zero network) runs 7 automated verification checks covering all Penrose thresholds and dead-cone integrals, mode-by-mode drag cancellation and energy conservation, exact azimuthal residue and 3D velocity-moment normalization identities, regularized BBGKY 3D diffusion tensor with grid-convergence audit (including the global $\theta_v = 90^\circ$ extremum), ion-heating self-quenching ceilings, kinetic constant-$\omega$ WKB presheath gains across 10 benchmark cases, and the Fokker–Planck BVP vs. Airy law and probe-masking metrics.

Exact output of `python3 verify.py` (exit code 0, 62.48 s):

```text
========================================================================================
CHECK 1: EXACT PENROSE INSTABILITY THRESHOLDS & VELOCITY-SPACE RESONANT DEAD CONE
========================================================================================
  H  (m_i/m_e=  1837.2): (T_e/T_i)_th [M=1] = 25.604 | [M=sqrt(1+3Ti/Te)] = 22.126
  He (m_i/m_e=  7296.3): (T_e/T_i)_th [M=1] = 27.315 | [M=sqrt(1+3Ti/Te)] = 23.877
  Ar (m_i/m_e= 72820.7): (T_e/T_i)_th [M=1] = 30.115 | [M=sqrt(1+3Ti/Te)] = 26.730
  Xe (m_i/m_e=239332.5): (T_e/T_i)_th [M=1] = 31.542 | [M=sqrt(1+3Ti/Te)] = 28.179
  Hg (m_i/m_e=365656.8): (T_e/T_i)_th [M=1] = 32.047 | [M=sqrt(1+3Ti/Te)] = 28.691

  Exact dead cone at sheath edge (M = 1.0):
    Langmuir 1925 Hg (Te=2.0, Ti=0.03)        : M_min=0.7183, th_kmax=44.09 deg, th_vmin=45.91 deg, eps_touch/eps_w= 2.07, f_dead(vc)= 99.61%, F_dead_flux= 99.81%
    Godyak 2015 Ar 1mT (Te=6.2, Ti=0.03)      : M_min=0.4190, th_kmax=65.23 deg, th_vmin=24.77 deg, eps_touch/eps_w= 1.21, f_dead(vc)= 60.82%, F_dead_flux= 67.70%
    Lim & Ghim 2024 Ar 7A (Te=2.8, Ti=0.03)   : M_min=0.6013, th_kmax=53.04 deg, th_vmin=36.96 deg, eps_touch/eps_w= 1.57, f_dead(vc)= 91.73%, F_dead_flux= 94.72%
    Lim & Ghim 2024 Ar lo (Te=1.0, Ti=0.03)   : M_min=0.9557, th_kmax=17.13 deg, th_vmin=72.87 deg, eps_touch/eps_w=11.53, f_dead(vc)=100.00%, F_dead_flux=100.00%
    Beving 2022 He locked (Te/Ti=35.0)        : M_min=0.8963, th_kmax=26.32 deg, th_vmin=63.68 deg, eps_touch/eps_w= 5.09, f_dead(vc)=100.00%, F_dead_flux=100.00%

========================================================================================
CHECK 2: EXACT DRAG CANCELLATION (D_drag^{e,i}/D_drag^{e,e} = -1) & E-CONSERVATION
========================================================================================
  Langmuir Hg (Te/Ti=66.7), M_eff = 1.0:
    k=0.4: g/wpi=1.507e-05 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0211 (fluid:0.0200) | nu_Ti/nu_Te=  76.9 | cons_err=9.2e-13
    k=0.7: g/wpi=5.855e-05 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0601 (fluid:0.0562) | nu_Ti/nu_Te=  72.5 | cons_err=4.0e-14
    k=1.0: g/wpi=8.920e-05 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0861 (fluid:0.0785) | nu_Ti/nu_Te=  64.1 | cons_err=8.4e-14
    k=1.2: g/wpi=8.286e-05 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0824 (fluid:0.0726) | nu_Ti/nu_Te=  66.6 | cons_err=2.8e-14
  Lim & Ghim Ar (Te/Ti=93.3), M_eff = 1.0:
    k=0.4: g/wpi=3.930e-05 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0245 (fluid:0.0236) | nu_Ti/nu_Te= 102.6 | cons_err=2.3e-12
    k=0.7: g/wpi=1.400e-04 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0641 (fluid:0.0611) | nu_Ti/nu_Te=  95.8 | cons_err=5.9e-13
    k=1.0: g/wpi=2.134e-04 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.0919 (fluid:0.0861) | nu_Ti/nu_Te=  82.6 | cons_err=0.0e+00
    k=1.2: g/wpi=2.331e-04 | drag_i/drag_e=-1.000000000000 | D_diff_i/D_diff_e=0.1020 (fluid:0.0942) | nu_Ti/nu_Te=  73.3 | cons_err=5.6e-14

========================================================================================
CHECK 3: AZIMUTHAL LORENTZIAN RESIDUE & 3D VELOCITY-MOMENT NORMALIZATION IDENTITIES
========================================================================================
  [PASS] Analytical azimuthal Lorentzian integrals vs 32k-pt quadrature: max rel err = 6.29e-16
  [PASS] 3D velocity-moment identity vs analytical Z'(w_e): analytic=1.396870615267e-06, 3D=1.396870616044e-06, rel_err=5.56e-10

========================================================================================
CHECK 4 & 5: REGULARIZED BBGKY 3D DIFFUSION TENSOR, SATURATION & SELF-QUENCHING
========================================================================================

  Langmuir Hg (Te/Ti=66.7, G=0.04) | E_sum=5.3521e-02 | max(v_phi/cs)=0.363 | nu_Ti/nu_Te=93.7
   th_v | Dth_res/LB | Dth_lor/LB | Dvv_lor/LB | lam_eps_sat | N_eps_tr<= |  N_th_tr<=
    0.0 |  0.000e+00 |  9.400e-13 |  4.744e-11 |   9.178e+08 |  3.097e-06 |  2.709e-09
   30.0 |  0.000e+00 |  6.422e-12 |  4.745e-11 |   9.177e+08 |  3.098e-06 |  1.851e-08
   42.0 |  0.000e+00 |  1.861e-11 |  4.745e-11 |   9.177e+08 |  3.098e-06 |  5.363e-08
   48.0 |  1.504e-04 |  1.504e-04 |  4.777e-11 |   9.115e+08 |  3.119e-06 |  4.334e-01
   60.0 |  8.423e-04 |  8.423e-04 |  6.374e-11 |   6.831e+08 |  4.161e-06 |  2.428e+00
   85.0 |  1.337e-03 |  1.337e-03 |  1.294e-10 |   3.366e+08 |  8.445e-06 |  3.854e+00
   90.0 |  1.354e-03 |  1.354e-03 |  1.328e-10 |   3.279e+08 |  8.671e-06 |  3.903e+00

  Langmuir Hg (hypothetical G=9.0) | E_sum=7.8553e+02 | max(v_phi/cs)=0.363 | nu_Ti/nu_Te=70.8
   th_v | Dth_res/LB | Dth_lor/LB | Dvv_lor/LB | lam_eps_sat | N_eps_tr<= |  N_th_tr<=
    0.0 |  0.000e+00 |  8.397e-09 |  1.226e-06 |   5.215e+08 |  3.931e-06 |  1.189e-09
   30.0 |  0.000e+00 |  1.100e-07 |  1.226e-06 |   5.214e+08 |  3.931e-06 |  1.558e-08
   42.0 |  0.000e+00 |  2.730e-07 |  1.226e-06 |   5.214e+08 |  3.932e-06 |  3.867e-08
   48.0 |  4.167e-02 |  4.167e-02 |  1.226e-06 |   5.213e+08 |  3.932e-06 |  5.901e-03
   60.0 |  1.299e+00 |  1.299e+00 |  1.258e-06 |   5.079e+08 |  4.036e-06 |  1.839e-01
   85.0 |  4.062e+01 |  4.062e+01 |  4.723e-06 |   1.353e+08 |  1.515e-05 |  5.752e+00
   90.0 |  4.570e+01 |  4.570e+01 |  5.275e-06 |   1.212e+08 |  1.692e-05 |  6.471e+00

  Lim & Ghim Ar (Te/Ti=93.3, G=0.02) | E_sum=5.6182e-02 | max(v_phi/cs)=0.476 | nu_Ti/nu_Te=98.3
   th_v | Dth_res/LB | Dth_lor/LB | Dvv_lor/LB | lam_eps_sat | N_eps_tr<= |  N_th_tr<=
    0.0 |  0.000e+00 |  5.681e-12 |  1.630e-10 |   2.191e+08 |  4.996e-06 |  9.065e-09
   30.0 |  0.000e+00 |  3.578e-11 |  1.631e-10 |   2.191e+08 |  4.997e-06 |  5.709e-08
   42.0 |  1.892e-04 |  1.893e-04 |  1.684e-10 |   2.121e+08 |  5.161e-06 |  3.020e-01
   48.0 |  3.749e-04 |  3.749e-04 |  1.924e-10 |   1.856e+08 |  5.897e-06 |  5.981e-01
   60.0 |  6.373e-04 |  6.374e-04 |  3.160e-10 |   1.130e+08 |  9.684e-06 |  1.017e+00
   85.0 |  8.358e-04 |  8.365e-04 |  6.258e-10 |   5.708e+07 |  1.918e-05 |  1.335e+00
   90.0 |  8.396e-04 |  8.396e-04 |  6.354e-10 |   5.622e+07 |  1.947e-05 |  1.340e+00

  Beving He (Te/Ti=35.0, G->0+) | E_sum=2.7155e-01 | max(v_phi/cs)=0.195 | nu_Ti/nu_Te=102.7
   th_v | Dth_res/LB | Dth_lor/LB | Dvv_lor/LB | lam_eps_sat | N_eps_tr<= |  N_th_tr<=
    0.0 |  0.000e+00 |  8.461e-11 |  7.940e-09 |   1.835e+07 |  3.398e-05 |  2.644e-08
   30.0 |  0.000e+00 |  1.125e-09 |  7.941e-09 |   1.835e+07 |  3.398e-05 |  3.515e-07
   42.0 |  0.000e+00 |  2.757e-09 |  7.942e-09 |   1.835e+07 |  3.399e-05 |  8.614e-07
   48.0 |  0.000e+00 |  4.371e-09 |  7.944e-09 |   1.834e+07 |  3.399e-05 |  1.366e-06
   60.0 |  0.000e+00 |  1.416e-08 |  7.949e-09 |   1.833e+07 |  3.401e-05 |  4.425e-06
   85.0 |  1.762e-02 |  1.762e-02 |  2.326e-08 |   6.265e+06 |  9.952e-05 |  5.505e+00
   90.0 |  1.822e-02 |  1.822e-02 |  2.438e-08 |   5.978e+06 |  1.043e-04 |  5.693e+00

  [PASS] Regularized BBGKY 3D convergence (44x26 vs 64x40, Hg): E_sum diff=0.68%, lam_eps_sat(90) diff=0.47%

========================================================================================
CHECK 6: EXACT KINETIC CONSTANT-OMEGA WKB CONVECTIVE GAIN IN RIEMANN PRESHEATH
========================================================================================
  [PASS] Exact cold-ion sheath-edge (M=1, th_k=0) ceiling: max [2*gamma/v_g] / (eta_09/l) = 0.4554

  Case                           | l/lamDe |  eta09 |   g_0/wpi |    g_cBGK | G_collis |   G_cBGK | 2*eta09
  Langmuir 1925 Hg (Baalrud09)   |  3308.7 |  2.425 |  9.13e-05 | -7.09e-05 |   0.0400 |   0.0000 |   4.849
  Godyak 2015 Ar 1mT 0.3A        |    79.1 |  0.130 |  2.55e-04 | -6.21e-03 |   0.0147 |   0.0000 |   0.260
  Godyak 2015 Ar 1mT 1.0A        |   163.6 |  0.269 |  2.54e-04 | -2.88e-03 |   0.0284 |   0.0000 |   0.537
  Godyak 2015 Ar 1mT 3.0A        |   247.2 |  0.406 |  2.53e-04 | -1.82e-03 |   0.0418 |   0.0000 |   0.812
  Godyak 2015 Ar 3mT 0.3A        |    35.8 |  0.059 |  2.52e-04 | -1.40e-02 |   0.0057 |   0.0000 |   0.118
  Godyak 2015 Ar 3mT 1.0A        |    68.3 |  0.112 |  2.52e-04 | -7.26e-03 |   0.0105 |   0.0000 |   0.224
  Godyak 2015 Ar 3mT 3.0A        |   124.9 |  0.205 |  2.51e-04 | -3.87e-03 |   0.0181 |   0.0000 |   0.410
  Lim & Ghim 2024 Ar 0.1mT lo    |  1321.5 |  2.170 |  3.57e-05 | -3.79e-04 |   0.0002 |   0.0000 |   4.340
  Lim & Ghim 2024 Ar 0.1mT 7A    |  3948.9 |  6.484 |  2.35e-04 |  1.01e-04 |   0.2584 |   0.0159 |  12.969
  Beving 2022 He 0.01mT 6eV      |   354.5 |  1.839 |  8.02e-04 |  7.66e-04 |   0.2086 |   0.1693 |   3.678

  const_mfp cross-check: Langmuir Hg G_collis=0.0476, G_cBGK=0.0000 | Lim & Ghim 7A G_collis=0.3360, G_cBGK=0.0338

  Required l/lamDe for true convective gain G = 1 and G = 9 (exact Z' + conserving BGK):
    Hg (Te/Ti= 66.7): onset~   5477 | G=1:   82551 (collis) /  100121 (cBGK) | G=9: >= 742960
    Ar (Te/Ti= 93.3): onset~   2125 | G=1:   15290 (collis) /   21873 (cBGK) | G=9: >= 137610
    H  (Te/Ti=100.0): onset~    333 | G=1:    1761 (collis) /    2826 (cBGK) | G=9: >=  15850

========================================================================================
CHECK 7: EXACT e-e FOKKER-PLANCK BVP vs AIRY, WAVE CRITERION & PROBE MASKING
========================================================================================
  Langmuir 1925 Hg sphere (R=1.5cm) : Lambda_c= 12.97 | B_bulk= 65.9 | Airy_err=2.64e-03 | g(u_w)=0.431, g(u_w+1)=0.0382, g(u_w+2)=0.00064 | W_min^EPW=4.86e-04 | W_min^IA=2.02e+04
  Godyak 2015 Ar 1mT 1A (R=2.5cm)   : Lambda_c=422.19 | B_bulk=  0.9 | Airy_err=5.34e-03 | g(u_w)=0.159, g(u_w+1)=0.0000, g(u_w+2)=0.00000 | W_min^EPW=1.81e-03 | W_min^IA=1.19e+04
  Godyak 2015 Ar 3mT 3A (R=2.5cm)   : Lambda_c= 71.14 | B_bulk=  5.4 | Airy_err=5.44e-03 | g(u_w)=0.270, g(u_w+1)=0.0008, g(u_w+2)=0.00000 | W_min^EPW=7.91e-04 | W_min^IA=5.18e+03
  Lim & Ghim 2024 Ar 7A (R=30cm)    : Lambda_c=  3.08 | B_bulk=124.0 | Airy_err=5.36e-03 | g(u_w)=0.591, g(u_w+1)=0.1920, g(u_w+2)=0.03029 | W_min^EPW=6.25e-05 | W_min^IA=4.10e+02

  Probe-masking 3-decade semi-log linearity:
    100% collisionless slab loss-cone (u_w=5.2): T_fit/Te=0.9647, RMS=0.0112 dex, max dev=4.7%
    100% collisionless cyl  loss-cone (u_w=4.4): T_fit/Te=0.8393, RMS=0.0384 dex, max dev=17.0%
    Exact FP Coulomb tail (Langmuir Hg, u_w=5.2): I_e^FP(u_w)/I_i=0.04186, I_e^FP(u_w+1)/I_i=0.00061, I_e^FP(u_w+2)/I_i=0.000002

========================================================================================
ALL 7 VERIFICATION CHECKS PASSED CLEANLY in 62.48 s.
========================================================================================
```

## Sources

Only sources directly downloaded and read in full (or metadata/abstract verified where publisher PDF is paywalled):

1. S. D. Baalrud, J. D. Callen, and C. C. Hegna, *A kinetic equation for unstable plasmas in a finite space-time domain*, Phys. Plasmas **15**, 092111 (2008), DOI: `10.1063/1.2979689`; open-access report `UW-CPTC 08-4 (rev.)`: <https://www.cptc.wisc.edu/wp-content/uploads/sites/1521/2017/09/UW-CPTC_08-4_rev.pdf>.
2. S. D. Baalrud, J. D. Callen, and C. C. Hegna, *Instability-Enhanced Collisional Effects and Langmuir's Paradox*, Phys. Rev. Lett. **102**, 245005 (2009), DOI: `10.1103/PhysRevLett.102.245005`; open-access report `UW-CPTC 09-4`: <https://www.cptc.wisc.edu/wp-content/uploads/sites/1521/2017/09/UW-CPTC_09-4.pdf>. *(Also provides the Langmuir 1925 Hg discharge parameters cited on pp. 2, 4, 7; Langmuir 1925 itself, Phys. Rev. **26**, 585, DOI: `10.1103/PhysRev.26.585`, is paywalled.)*
3. S. D. Baalrud, J. D. Callen, and C. C. Hegna, *Kinetic theory of instability-enhanced collisional effects*, Phys. Plasmas **17**, 055704 (2010), DOI: `10.1063/1.3346448`; open-access report `UW-CPTC 09-12 (rev.)`: <https://www.cptc.wisc.edu/wp-content/uploads/sites/1521/2017/09/UW-CPTC_09-12_rev.pdf>.
4. S. D. Baalrud and C. C. Hegna, *Kinetic Theory of the Presheath and the Bohm Criterion*, Plasma Sources Sci. Technol. **20**, 025013 (2011), arXiv: `1301.5700`, <https://arxiv.org/abs/1301.5700>.
5. V. A. Godyak and B. Alexandrovich, *Langmuir paradox revisited*, Plasma Sources Sci. Technol. **24**, 052001 (2015), DOI: `10.1088/0963-0252/24/5/052001`; open-access PDF: <http://www.plasmasensors.com/publications/2015paradox.pdf>.
6. S. D. Baalrud, *Influence of Ion Streaming Instabilities on Transport Near Plasma Boundaries*, Plasma Sources Sci. Technol. **25**, 025008 (2016), arXiv: `1510.00991`, <https://arxiv.org/abs/1510.00991>.
7. S. D. Baalrud, B. Scheiner, B. T. Yee, M. M. Hopkins, and E. Barnat, *Interaction of biased electrodes and plasmas: sheaths, double layers, and fireballs*, Plasma Sources Sci. Technol. **29**, 053001 (2020), DOI: `10.1088/1361-6595/ab8177`, arXiv: `1911.06424`, <https://arxiv.org/abs/1911.06424>.
8. L. P. Beving, M. M. Hopkins, and S. D. Baalrud, *Simulations of ion heating due to ion-acoustic instabilities in presheaths*, Phys. Plasmas **29**, 033501 (2022), arXiv: `2112.11311`, <https://arxiv.org/abs/2112.11311>.
9. Y. Lim and Y.-c. Ghim, *Will shifted and truncated Maxwellian EVDF near the wall exhibit different electron currents?*, arXiv: `2406.17170` (2024), <https://arxiv.org/abs/2406.17170>.
10. Wikipedia contributors, *Langmuir's paradox*, <https://en.wikipedia.org/wiki/Langmuir%27s_paradox>.

## Comparison with known results

- **Earlier Physics Commons submissions:** 0 earlier issues/submissions for PC-753 / PC-000753 exist on `OpenRSI-Foundation/physics-commons` (verified via GitHub Search API).
- **Comparison with Baalrud, Callen & Hegna (2009 PRL 102, 245005; 2010 PoP 17, 055704; 2016 PSST 25, 025008; 2020 PSST 29, 053001):**
  - *Published claim:* Ion-acoustic instabilities in the presheath yield $2\eta \approx 9$ ($\eta \approx 4.5$) in Langmuir's Hg discharge, enhancing $e\text{--}e$ scattering by $\sim 100\times$ with a $v^{-3}$ tail scaling and driving $f_e$ to a unique Maxwellian via an $\mathcal{H}$-theorem on $C_{\text{IE}}(f_e, f_e)$.
  - *What is new here:* We prove that (i) $C_{\text{IE}}(f_e, f_i)$ cancels $100\%$ of the $e\text{--}e$ drag identically mode-by-mode and contributes $2\text{--}10\%$ of the diffusion source, so $C_{\text{IE}}(f_e)$ is purely diffusive and does not have a Maxwellian equilibrium; (ii) Baalrud et al. (2010) Eq. (30)/(44) dropped $-1$ from $(e^{2\gamma_j t}-1)/\gamma_j$, creating a marginal-stability divergence; (iii) finite-$T_e/T_i$ ion Landau damping creates a velocity-space resonant dead cone $\theta_v < \arcsin(M_{\min}/M)$ excluding $99.81\%$ of escaping wall-tail flux in Langmuir's Hg arc ($94.72\text{--}100\%$ in Lim & Ghim 2024), where pitch-angle scattering is suppressed to $\le 1.86\times 10^{-11}\,D_{\theta\theta}^{\text{LB}}$ (at $\theta_v \le 42^\circ$); (iv) energy diffusion is kinematically suppressed everywhere ($\theta_v \in [0^\circ, 90^\circ]$) by $(v_\phi/v)^2 \le 3.4\times 10^{-8}$ (Hg), giving $\lambda_{\varepsilon,\text{tail}}^{\text{sat}} \ge 10.9\,\text{km}$ even at nonlinear saturation $W_E = n_e T_e/36$ and an amplitude-independent transit ceiling $N_{\varepsilon,\text{transit}} \le 8.67\times 10^{-6}$ ($1.69\times 10^{-5}$ at $G=9.0$) from ion-heating self-quenching (Beving et al. 2022); and (v) exact constant-$\omega$ kinetic WKB gain in Riemann's presheath is $G_{\text{cBGK}} = 0$ ($G_{\text{collis}} = 0.040\text{--}0.048$), not $2\eta \approx 9$ (which would require $l/\lambda_{De} \ge 7.43\times 10^5$).
- **Comparison with Lim & Ghim (2024, arXiv:2406.17170):**
  - *Published puzzle:* Evaluated Baalrud (2009)'s formula up to $\lambda_{De}/\lambda_{e-e}^{\text{LB+IE}} \sim 10^2$ in $0.1\,\text{mTorr}$ Ar, yet observed purely collisionless truncated-Maxwellian probe characteristics and left the contradiction unresolved.
  - *What is new here:* Our exact kinetic WKB audit yields $G_{\text{cBGK}} = 0.0159\text{--}0.0338$ ($e^G \le 1.034$) at their $7\,\text{A}$ peak density, which combined with the $94.72\%$ dead cone and $(v_\phi/v)^2$ energy suppression ($D_{vv}^{\text{IE}}/D_{vv}^{\text{LB}} \le 6.35\times 10^{-10}$) quantitatively predicts their null result.
- **Comparison with Godyak & Alexandrovich (2015, PSST 24, 052001) and nonlocal kinetic theory (Kudryavtsev & Tsendin 1999; Tsendin 2003, 2009, cited in Godyak & Alexandrovich 2015):**
  - *Published result:* Godyak & Alexandrovich demonstrated experimentally that $1\text{--}3\,\text{mTorr}$ Ar EEPFs are strongly non-Maxwellian and anisotropic above $eV_f$ while $\ln J_e(V)$ still fits a straight line up to $36\,\text{eV}$; Baalrud (2016) qualitatively noted neutral damping at mTorr pressures.
  - *What is new here:* We quantify all 6 Fig. 1 operating points ($G_{\text{cBGK}} = 0$ everywhere), derive the exact Airy Fokker–Planck tail depletion law (Eq. 21) showing why bulk Maxwellianization fails at $1\,\text{mTorr}, 1\,\text{A}$ ($\mathcal{B} = 0.9 < 1$) while holding in Langmuir's Hg arc ($\mathcal{B} = 65.9$), establish the minimum high-phase-speed wave energy density $\tilde{W}_{\min}^{\text{EPW}} = (2\sqrt{u_w}R/\lambda_{De})^{-1} = 4.86\times 10^{-4}$ for genuine wave-driven tail replenishment, and prove exact 3-decade semi-log linearity and ion-current-subtraction bounds ($< 1.2\times 10^{-4}$ at $V_f + T_e/e$) explaining why historical $\ln I_e(V)$ traces masked severe tail depletion.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-076 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
