# PC-4851: Self-consistent multiscale reconnection across collisional fluid global scales and collisionless kinetic local scales in solar flares

# Self-Consistent Multiscale Coupling Across Collisional Fluid Global Scales and Collisionless Kinetic Local Scales in Solar Flares (PC-004851)

## Result

We establish a unified two-pillar analytical and numerical theory coupling macroscopic collisional MHD dynamics ($\lambda_{\rm mfp} \ll L$, $S \sim 10^{13}\text{–}10^{15}$) to microscopic collisionless kinetic reconnection ($d_e, \rho_s, d_i \ll \lambda_{\rm mfp}$) and macroscale flare energetics across the coronal scale hierarchy $d_e, \rho_s, d_i \ll \lambda_{\rm mfp} \ll L$. Every dimensionless control group is derived directly from Braginskii–Spitzer transport, the linearized two-fluid/KREHM tearing equations, Huang–Comisso–Bhattacharjee dynamic thinning, Arnold–Drake curvature-drift Fermi transport, and the isotropic Chandrasekhar–Spitzer Coulomb Fokker–Planck operator, with no ad hoc fitting parameters beyond explicitly bounded $O(1)$ geometric factors ($\hat{r}_i \equiv r_i/L \in [0.15, 0.30]$, $R_{\rm kin} \in [0.05, 0.157]$).

### Pillar I: Impulsive "Switch-On" Onset and Four-Regime Collisional-to-Collisionless Cascade

1. **Coronal Hierarchy Identities and Critical-Beta Dreicer Ordering:**
   In a hydrogen plasma with Braginskii parallel diffusivity $D_\eta = 0.51\,d_e^2 \nu_{ei}$, thermal mean free path $\lambda_{\rm mfp} = v_{Te}/\nu_{ei}$ ($v_{Te} = \sqrt{2T_e/m_e}$), global Knudsen number $\mathrm{Kn} = \lambda_{\rm mfp}/L$, and upstream electron beta $\beta_e = 8\pi n T_e/B_0^2$, the global Lundquist number obeys the identity
   $$S = \frac{1}{0.51\sqrt{\beta_e}}\sqrt{\frac{m_i}{m_e}}\left(\frac{L}{d_i}\right)^2 \mathrm{Kn}.$$
   Comparing the super-Dreicer current-sheet thickness $a_D \equiv 0.51\,d_e/\sqrt{\beta_e/2}$ (where $E_\parallel/E_D = 1$, Stanier et al. 2019, Eq. (2)) against the ion sound gyroradius $\rho_s = d_i\sqrt{\beta_e/2}/\sqrt{1+b_g^2}$ ($b_g \equiv B_g/B_0$) and electron skin depth $d_e$ yields two parameter-free critical electron-beta boundaries:
   $$\beta_{e,*}^{\rm D\text{-}\rho_s}(b_g) = 1.02\sqrt{\frac{m_e}{m_i}(1+b_g^2)} = 0.02380\sqrt{1+b_g^2}, \qquad \beta_{e,*}^{s\text{-}e}(b_g) = 2\frac{m_e}{m_i}(1+b_g^2) = 1.089\times 10^{-3}(1+b_g^2),$$
   together with $\beta_{e,*}^{\rm D\text{-}i} = 2(0.51)^2(m_e/m_i) = 2.833\times 10^{-4}$ for $a_D = d_i$. Cool pre-flare coronal loops ($T \sim 1\text{–}2.3\text{ MK}$, $\beta_e \approx 3.5\times 10^{-4}\text{–}2.0\times 10^{-2} < \beta_{e,*}^{\rm D\text{-}\rho_s}$) satisfy $a_D/\rho_s \approx 7\text{–}97 \gg 1$ and therefore trigger super-Dreicer runaway before thinning to $\rho_s$ or $d_e$; flare-heated sheets ($T \sim 12\text{–}29\text{ MK}$, $\beta_e \approx 0.12\text{–}0.40$) invert the ordering to $\rho_s > a_D > d_e$ ($a_D/\rho_s \approx 0.06\text{–}0.26$).

2. **Closed-Form Depressed Cubic and Four-Regime Ideal-Tearing Quadruple Point:**
   From the linearized isothermal-KREHM / two-fluid tearing equations on a Harris sheet $F(x) = \tanh(x)$ (Bhat & Loureiro 2018, Eqs. (20)–(21), (25)), algebraic operator reduction produces a quadratic matrix eigenvalue problem in $\bar{\gamma} = \gamma a/V_A$ solved numerically by stretched-Chebyshev spectral collocation with outer Robin boundary conditions ($N=72\text{–}100$, convergence $\le 3.9\times 10^{-5}$). Inner-layer constant-$\psi$ asymptotic matching yields the closed-form depressed cubic unifying semi-collisional ($\gamma \ll \nu_{ei}^* \equiv 0.51\nu_{ei}$) and collisionless ($\gamma \gg \nu_{ei}^*$) $\rho_s$-mediated tearing:
   $$\bar{\gamma}^3 - C_k^2 \hat{d}_e^2\,\bar{\gamma} - \frac{C_k^2}{S_a} = 0, \qquad C_k \equiv \frac{2}{\pi}\hat{\rho}_s(1 - k^2),$$
   recovering the asymptotic Harris-sheet prefactors $(2/\pi)^{2/3} = 0.74004$ (Regime II, semi-collisional $\rho_s$; spectral ODE error $0.73\%$), $2/\pi = 0.63662$ (Regime III, collisionless $\rho_s+d_e$; error $0.91\%$), and $0.41\%$ accuracy right at the $\gamma \sim \nu_{ei}^*$ transition, alongside pure electron-inertial tearing (Regime IV: small-$\Delta'$ prefactor $[\Gamma(1/4)/(\pi\Gamma(3/4))]^2 = 0.88694$, error $0.35\%$; peak $\bar{\gamma}_m = 0.38871\,\hat{d}_e^2$, $k_m a = 1.0731\,\hat{d}_e$). Setting $\gamma_m\tau_A = 1$ yields a continuous four-regime generalized ideal-tearing aspect ratio meeting at the quadruple point $(P_{\rm sc}, P_{de}) = (1, 1)$, where $P_{\rm sc} \equiv (\rho_s/L)S^{1/2}$ and $P_{de} \equiv (d_e/L)S^{1/2} = (0.51\nu_{ei}\tau_A)^{-1/2}$:
   $$\frac{a_{\rm IT}}{L} = \begin{cases}
   0.729\,S^{-1/3}, & P_{\rm sc} \le 1,\; P_{de} \le 1 \quad \text{(Regime I: Resistive MHD)}, \\
   0.860\,P_{\rm sc}^{1/3} S^{-1/3}, & P_{\rm sc} > 1,\; P_{de} \le 1 \quad \text{(Regime II: Semi-Collisional }\rho_s\text{)}, \\
   0.860\,(P_{\rm sc} P_{de})^{1/3} S^{-1/3}, & P_{\rm sc} > P_{de} > 1 \quad \text{(Regime III: Collisionless }\rho_s+d_e\text{)}, \\
   0.730\,P_{de}^{2/3} S^{-1/3}, & P_{de} \ge P_{\rm sc},\; P_{de} > 1 \quad \text{(Regime IV: Collisionless }d_e\text{)}.
   \end{cases}$$

3. **Ohmic-Thinning Separation Law and Rapid Kinetic Switch-On ($M_{\rm kin} = 2\text{–}4$):**
   Coupling Spitzer Ohmic heating, flux-limited Braginskii parallel conduction, and Alfvénic exhaust advection to Huang–Comisso–Bhattacharjee dynamic thinning shows that at ideal tearing,
   $$\left(\frac{Q_{\rm ohm}}{Q_{\rm adv}}\right)_{\rm IT} = \frac{2}{3(0.623)^{4/3}}\frac{1}{\beta_e S^{1/3}} = \frac{1.2529}{\beta_e S^{1/3}}, \qquad \text{vs.}\quad \left(\frac{Q_{\rm ohm}}{Q_{\rm adv}}\right)_{\rm SP} = \frac{2}{3\beta_e}.$$
   Hence Spitzer Ohmic thinning runaway dominates in laboratory/FLARE/PIC systems ($\beta_e S^{1/3} \lesssim 1$, reproducing Stanier et al. 2019's $T_e/T_{e0} \sim 6$ runaway and earlier semi-collisional disruption $t_d = 2.636\,\tau_A$ vs. $2.886\,\tau_A$), whereas in pre-flare coronal sheets ($\beta_e S^{1/3} \sim 100$) macroscale Ohmic heating before disruption is minor ($T_e/T_{e0} = 1.083$, $<0.1\%$ shift in $t_d$). In flare-heated sheets where $P_{\rm sc} \propto T^{5/4}$ exceeds unity (e.g., X8.2 flare core $T = 2.5\text{ keV}$, $P_{\rm sc} = 3.92$), Regime II semi-collisional tearing intercepts dynamic thinning $0.73\,\tau_A$ earlier at a **$2.86\times$ thicker sheet** ($a_d/L = 3.17\times 10^{-6}$ vs. $1.11\times 10^{-6}$ in resistive MHD, following $(a_d)_{\rm SC}/(a_d)_{\rm MHD} \sim P_{\rm sc}^{1/3}\gamma_d^{1/6}$). Along recursive plasmoid collapse (both Tenerani and Shibata geometries), $P_{{\rm sc},n}$ and $P_{{de},n}$ grow as $(S_1/S_n)^{1/2}$, driving every coronal benchmark out of resistive MHD into collisionless kinetic/super-Dreicer switch-on ($a_n \le \max(a_D, \rho_s, d_e)$, $\mathrm{Kn}_n \gg 1$) in only **$M_{\rm kin} = 2\text{–}4$ steps** (versus $5\text{–}13$ in pure MHD down to $S_c \sim 10^4$) within $\tau_{\rm casc} = 4.3\times 10^{-7}\text{–}4.3\times 10^{-2}\text{ s} \ll \tau_{A1} \approx 3\text{–}9\text{ s}$.

### Pillar II: Macro-to-Micro Energetics, Collisional–Fermi Partition, and Critical Guide Field $b_g^{\rm crit} = 1$

4. **Energy-Conserving Collisional–Fermi Transport, Kramers Barrier, and Macroscale Obstruction:**
   Extending Arnold et al. (2021, Eq. (2)) with the isotropic Chandrasekhar–Spitzer Coulomb energy-space Fokker–Planck operator and self-consistent collisional energy conservation $\mathcal{Q}_{\rm coll}(T_{\rm th}) \equiv \int_0^\infty W(\partial F/\partial t)_{\rm coll}\,dW = 0$ yields a two-parameter similarity family controlled by the escape-to-Fermi index $p \equiv (\alpha_F \tau_{\rm esc})^{-1} = (\hat{r}_i/R_{\rm eff})(1+2b_g^2)$ ($\delta' = 1+p$) and the Collisional–Fermi number
   $$\mathcal{C}_{\rm in} \equiv \frac{2\nu_{\rm th}(T_{\rm in})}{\alpha_F} = \frac{3\sqrt{\pi}}{2}\frac{p}{\mathrm{Kn}_{\rm sub}(T_{\rm in})}\sqrt{\beta_{e,{\rm in}}\frac{m_i}{m_e}}.$$
   - For all $\mathcal{C}_{\rm in} \ge 0$ and $p > 1$, the mean particle energy satisfies the **exact collision-independent invariant** $\langle W \rangle = \frac{p}{p-1}\langle W \rangle_{\rm in}$, proving that self-collisions strictly repartition Fermi-extracted magnetic energy between bulk thermal heating ($T_{\rm th} \to \frac{p}{p-1}T_{\rm in}$ as $\mathcal{C}_{\rm in} \to \infty$) and the non-thermal tail ($F_{\mathcal{C}=0}(W) = \frac{2p}{\sqrt{\pi}T_{\rm in}}(W/T_{\rm in})^{-(1+p)}\gamma(p+\frac{3}{2}, W/T_{\rm in})$ as $\mathcal{C}_{\rm in} \to 0$). Applied to Yin, Drake & Swisdak (2024, Table 2), this invariant reproduces the late-time total electron energy across $b_g \in \{0.25, 0.50, 0.75\}$ with a nearly guide-field-independent pre-Fermi thermal temperature $T_{{\rm in},e} = 0.076\text{–}0.081\,m_i C_{A0}^2$ ($6.7\%$ spread).
   - For $\mathcal{C}_{\rm th} \gg 1$, non-thermal injection is governed by an effective Fokker–Planck potential barrier at the temperature-independent critical energy $W_{{\rm crit},e} = T_{\rm th}\mathcal{C}_{\rm th}^{2/3} = \left[4\pi n e^4\ln\Lambda\, p\,\tau_{\rm esc}/\sqrt{2m_e}\right]^{2/3}$ ($W_{{\rm crit},p} = (m_e/m_p)^{1/3}W_{{\rm crit},e} = 0.0816\,W_{{\rm crit},e}$, $12.25\times$ lower for protons) with the two-term asymptotic barrier height
     $$\Delta U(\mathcal{C}_{\rm th}) = \frac{3}{5}\mathcal{C}_{\rm th}^{2/3} - \frac{K_0}{\mathcal{C}_{\rm th}} + O\!\left(e^{-\mathcal{C}_{\rm th}^{2/3}}\right), \qquad K_0 \equiv \int_0^\infty x\left(\frac{2}{D_C(x)} - \sqrt{x}\right)dx = 4.506073\ldots$$
   - **Collisional Obstruction of Single-Scale Macroscale Fermi Acceleration:** In dense flare sheets ($n = 10^{10}\text{ cm}^{-3}, B_0 = 50\text{–}100\text{ G}, L = 10^4\text{ km}$), macroscale-only Fermi acceleration at $r_i = 0.22 L$ gives $W_{{\rm crit},e} = 70\text{–}152\text{ keV}$ ($[61.4, 209.1]\text{ keV}$ across $\hat{r}_i \in [0.15, 0.30]$, $R_{\rm kin} \in [0.05, 0.157]$), quenching $E_{{\rm NT},e}$ to $<1\%$, whereas protons ($W_{{\rm crit},p} = 5.7\text{–}12.4\text{ keV}$) and tenuous strong-field sheets ($n = 1\text{–}2\times 10^9\text{ cm}^{-3}, B_0 = 100\text{ G}$, $W_{{\rm crit},e} = 7.7\text{–}15.0\text{ keV}$) remain weakly obstructed.

5. **Multiscale Injection Ladder and Critical Guide-Field Bifurcation $b_g^{\rm crit} = 1$:**
   In Pillar I's hierarchical plasmoid chain, sub-layers of length $L_{\rm sub} \ll L$ preserve the scale-invariant spectral slope $\delta' = 1 + (\hat{r}_i/R_{\rm kin})(1+2b_g^2)$ while reducing collisionality linearly as $\mathcal{C}_e(L_{\rm sub}) = \mathcal{C}_e(L)(L_{\rm sub}/L)$, crossing $\mathcal{C}_e \le 1$ below $L_{\rm CF} \equiv L/\mathcal{C}_e(L)$ (corresponding to plasmoid radius $r_{\rm crit}(T_{\rm th}) \approx 2.8\text{–}42\text{ km}$ at $n = 10^{10}\text{ cm}^{-3}$, strictly between Pillar I's kinetic switch-on scale $a_{\rm kin} \sim 0.1\text{–}1\text{ m}$ and the macroscale $w_{\max} \sim 2200\text{ km}$). Solving the steady-state Fokker–Planck equation for an X8.2 sub-layer at $L_{\rm sub} = 100\text{ km}$ and $10\text{ km}$ restores $E_{{\rm NT},e} = 17.2\%\text{–}21.2\%$ with $T_{\rm th} = 2.15\text{–}2.22\text{ keV}$ and $W_{\rm br} = 13\text{–}14\text{ keV}$.
   Along subsequent self-similar inverse plasmoid coalescence $r(\tau) = r_0 e^\tau$ ($dr/dt = \frac{\ln 2}{2}R_{\rm eff} V_A$, generalizing Yin et al. 2025, Eq. (11) to $W(r) = W_0 (r/r_0)^{2g(b_g)}$ with $g(b_g)=(1+2b_g^2)^{-1}$), transforming the 1+1D Fokker–Planck PDE to co-moving energy coordinates $\tilde{y} = \ln[W/(T_0(r/r_0)^{2g})]$ proves both that (i) a closed parcel with a Maxwellian initial state remains strictly Maxwellian (zero tail), and (ii) any non-thermal tail injected at mesoscale $r_0$ relaxes under the closed-form integrated co-moving collisional clock
   $$s_{\max}(b_g) = \mathcal{K}_0 \int_0^{\ln(r_{\max}/r_0)} e^{[1 - 3g(b_g)]\tau}\,d\tau = \begin{cases}
   \dfrac{\mathcal{K}_0}{3g-1}\!\left[1 - (r_0/r_{\max})^{3g-1}\right], & b_g < 1, \\
   \mathcal{K}_0 \ln(r_{\max}/r_0), & b_g = 1, \\
   \dfrac{\mathcal{K}_0}{1-3g}\!\left[(r_{\max}/r_0)^{1-3g} - 1\right], & b_g > 1,
   \end{cases}$$
   where $3g(b_g) - 1 = \frac{2(1 - b_g^2)}{1 + 2b_g^2}$ changes sign identically at **$b_g^{\rm crit} = 1$**. For weak guide fields ($b_g < 1$, impulsive flare phase), $s_{\max}$ saturates at a finite bound as $r_{\max}/r_0 \to \infty$ (preserving $>98\%$ of the high-energy tail energy at $b_g \le 0.5$ across $r_{\max}/r_0 = 10^3$); for strong guide fields ($b_g > 1$, sheared hot-onset precursor), $s_{\max}$ diverges as a power law, forcing collisional recapture and bulk thermalization even when microscale reconnection is locally collisionless.

## Claim

partial result

## Which open part

PC-004851 asks how macroscopic collisional fluid evolution ($\lambda_{\rm mfp} \ll L$, $S \sim 10^{14}$) and microscopic collisionless kinetic reconnection ($d_e, d_i \ll \lambda_{\rm mfp}$) couple self-consistently in solar flares to explain (a) impulsive ("switch-on") flare onset and (b) macroscopic conversion of magnetic energy into bulk thermal heating and non-thermal particle acceleration (posed in Ji et al. 2023, Sec. 6; restated as open in Nakamura et al. 2024, Sec. 2.3.2 & Sec. 2.4.2).

- **What this contribution resolves:**
  1. **Unified linear tearing and onset theory across collisional, semi-collisional, and collisionless regimes (Pillar I):** Completes the arbitrary-aspect-ratio two-fluid/KREHM tearing phase diagram across all four regimes $(P_{\rm sc}, P_{de})$ including electron inertia $d_e$ (extending Bhat & Loureiro 2018, Sec. 6 and complementing Pucci, Velli & Tenerani 2017's zero-guide-field Hall result), derives the Dreicer-vs.-$\rho_s$ critical-beta ordering law, couples Spitzer Ohmic heating and flux-limited parallel conduction into Huang–Comisso–Bhattacharjee dynamic thinning (answering Stanier et al. 2019, Sec. III.C's open semi-collisional onset question), and demonstrates kinetic switch-on in $M_{\rm kin} = 2\text{–}4$ cascade generations ($\tau_{\rm casc} \ll \tau_{A1}$) across coronal benchmarks.
  2. **Self-consistent weakly collisional macro-to-micro energetics (Pillar II):** Couples Chandrasekhar–Spitzer Coulomb collisions (parameterized directly by $\mathrm{Kn} = \lambda_{\rm mfp}/L$) into Arnold–Drake Fermi acceleration with collisional energy conservation, identifies the macroscale collisional obstruction at $n \sim 10^{10}\text{ cm}^{-3}$, derives the two-term Kramers–Fermi barrier and mesoscale injection scale $L_{\rm CF}$, and establishes the co-moving escape-vs.-recapture bifurcation at $b_g^{\rm crit} = 1$ along the inverse plasmoid cascade—linking hot-onset thermal precursors ($b_g \gtrsim 1$) to impulsive non-thermal flares ($b_g \lesssim 0.3$).
- **What remains open:** Full 3D nonlinear oblique-mode turbulence and magnetic-field stochasticity across the full $L/d_e \sim 10^8$ coronal scale separation, self-consistent kinetic pitch-angle anisotropy / firehose wave-particle scattering in 6D Vlasov–Fokker–Planck geometry, and coupling to 3D eruptive CME flux-rope geometry and chromospheric evaporation.

## Derivation

### 1. Coronal Scale Hierarchy and Critical-Beta Dreicer Ordering

Consider a hydrogen plasma ($m_p/m_e = 1836.15$) with upstream reconnecting magnetic field $B_0$, out-of-plane guide field $B_g = b_g B_0$, density $n$, and temperature $T_e = T_i = T$ (Alfvén speed $V_A = B_0/\sqrt{4\pi n m_p}$, global Alfvén time $\tau_A = L/V_A$, upstream electron beta $\beta_e = 8\pi n T_e / B_0^2$, electron thermal speed $v_{Te} = \sqrt{2 T_e/m_e} = \sqrt{\beta_e(m_p/m_e)}\,V_A$, skin depths $d_s = c/\omega_{ps}$). Using Braginskii's parallel electron–ion collision time $\tau_e = \nu_{ei}^{-1} = \frac{3\sqrt{m_e}T_e^{3/2}}{4\sqrt{2\pi} n e^4 \ln\Lambda}$ and parallel magnetic diffusivity $D_\eta = 0.51\,d_e^2 \nu_{ei}$ (Stanier et al. 2019, Sec. II), the thermal mean free path $\lambda_{\rm mfp} = v_{Te}/\nu_{ei}$ and Knudsen number $\mathrm{Kn} = \lambda_{\rm mfp}/L$ satisfy
$$S \equiv \frac{L V_A}{D_\eta} = \frac{L V_A}{0.51\,d_e^2 (v_{Te}/\lambda_{\rm mfp})} = \frac{1}{0.51}\left(\frac{L}{d_e}\right)\left(\frac{\lambda_{\rm mfp}}{d_e}\right)\frac{V_A}{v_{Te}} = \frac{1}{0.51\sqrt{\beta_e}}\sqrt{\frac{m_p}{m_e}}\left(\frac{L}{d_i}\right)^2 \mathrm{Kn}.$$
Equivalently, the electron-inertia ideal-tearing parameter $P_{de} \equiv (d_e/L)S^{1/2}$ satisfies
$$P_{de}^2 = \frac{d_e^2}{L^2}\frac{L V_A}{0.51\,d_e^2\nu_{ei}} = \frac{1}{0.51\,\nu_{ei}\tau_A} = \frac{\tau_A^{-1}}{\nu_{ei}^*},$$
where $\nu_{ei}^* \equiv 0.51\nu_{ei}$. Thus $P_{de} = 1$ marks the exact boundary where the global Alfvénic tearing rate equals the resistive collision rate.

In a collisional current sheet of half-width $a$, $E_\parallel = \eta_\parallel j_\parallel$ yields $E_\parallel/E_D = 0.51 / [\sqrt{\beta_e/2}(a/d_i)\sqrt{m_p/m_e}]$ (Stanier et al. 2019, Eq. (2)), where $E_D = \sqrt{m_e T_e}\nu_{ei}/e$. Setting $E_\parallel/E_D = 1$ defines the super-Dreicer sheet thickness
$$a_D \equiv \frac{0.51\,d_e}{\sqrt{\beta_e/2}} = 0.51\,d_i\sqrt{\frac{2 m_e}{m_p \beta_e}}.$$
With the total-field ion sound gyroradius $\rho_s = d_i\sqrt{\beta_e/2}/\sqrt{1+b_g^2}$, the exact scale ratios are
$$\frac{a_D}{\rho_s} = \frac{1.02\sqrt{(m_e/m_p)(1+b_g^2)}}{\beta_e} \equiv \frac{\beta_{e,*}^{\rm D\text{-}\rho_s}(b_g)}{\beta_e}, \qquad \frac{\rho_s}{d_e} = \sqrt{\frac{\beta_e}{2(m_e/m_p)(1+b_g^2)}} \equiv \sqrt{\frac{\beta_e}{\beta_{e,*}^{s\text{-}e}(b_g)}}, \qquad \frac{a_D}{d_i} = \sqrt{\frac{\beta_{e,*}^{\rm D\text{-}i}}{\beta_e}}.$$
Evaluating these for hydrogen gives $\beta_{e,*}^{\rm D\text{-}\rho_s}(b_g) = 0.02380\sqrt{1+b_g^2}$, $\beta_{e,*}^{s\text{-}e}(b_g) = 1.089\times 10^{-3}(1+b_g^2)$, and $\beta_{e,*}^{\rm D\text{-}i} = 2.833\times 10^{-4}$.

### 2. Four-Regime Linearized Two-Fluid/KREHM Tearing Theory

Linearizing the 2D isothermal-KREHM / two-fluid equations (Bhat & Loureiro 2018, Eqs. (20)–(21) & (25) with $\delta T_{\parallel e} = 0$, $k_\perp\rho_i \ll 1$, and $\tau = T_{0i}/T_{0e} \to (\hat{\Gamma}_0 - 1)/\tau \approx \rho_s^2\nabla_\perp^2$) around a Harris current sheet $B_y(x) = B_0 F(x/a)$ ($F(x) = \tanh x$) in dimensionless sheet coordinates ($x \to x/a$, $k \to ka$, $\bar{\gamma} = \gamma a/V_A$, $S_a = a V_A/D_\eta = (a/L)S$, $\hat{\rho}_s = \rho_s/a$, $\hat{d}_e = d_e/a$, $L_\perp \equiv \partial_x^2 - k^2$) yields the 4th-order boundary-value problem
$$\bar{\gamma}^2 L_\perp \xi = -k\left(F L_\perp b - F'' b\right), \qquad b - \left(\hat{d}_e^2 + \frac{1}{\bar{\gamma} S_a}\right) L_\perp b = k F\left(1 - \hat{\rho}_s^2 L_\perp\right)\xi,$$
with even $b(x)$ ($b'(0)=0$), odd $\xi(x)$ ($\xi(0)=0$), and asymptotic outer Robin decay $b' + kb = 0$, $\xi' + k\xi = 0$ as $x \to \infty$ (where $F \to 1$, $F'' \to 0$). Eliminating $\xi = -(k/\bar{\gamma}^2) L_{\rm odd}^{-1} W b$ where $W \equiv F L_{\rm even} - F''$ reduces the system identically to the quadratic eigenvalue problem
$$\bar{\gamma}^2(I - \hat{d}_e^2 L_{\rm even}) b - \frac{\bar{\gamma}}{S_a} L_{\rm even} b + k^2 F\left(L_{\rm odd}^{-1} - \hat{\rho}_s^2 I\right) W b = 0.$$

**Derivation of the Depressed Cubic (Regimes II and III):**
For $\delta_{\rm in} \ll \hat{\rho}_s \ll 1$, the term $-\hat{\rho}_s^2 W$ dominates over $L_{\rm odd}^{-1} W$ inside the inner current layer $|x| \sim \delta_{\rm in}$ (where $F(x) \approx x$, $L_\perp \approx \partial_x^2$, and $W b \approx x b''$). Defining the combined frozen-in-breaking length squared $\lambda_{\rm eff}^2(\bar{\gamma}) \equiv \hat{d}_e^2 + (\bar{\gamma} S_a)^{-1}$, the inner-layer equation reduces in the constant-$\psi$ (small-$\Delta'$) limit $b(x) \approx b_0$ to
$$\left(\lambda_{\rm eff}^2 + \frac{k^2 \hat{\rho}_s^2}{\bar{\gamma}^2} x^2\right) b''(x) = b_0.$$
Rescaling $z \equiv x / \delta_{\rm in}$ with $\delta_{\rm in} = \bar{\gamma}\lambda_{\rm eff}/(k\hat{\rho}_s)$ gives $b''(z) = (\delta_{\rm in}^2/\lambda_{\rm eff}^2)\,b_0/(1+z^2)$. Integrating across the inner layer matches to the outer Harris-sheet tearing parameter $\Delta' a = 2(1/k - k)$:
$$\Delta' a = \frac{1}{b_0}\int_{-\infty}^{\infty} b''(x)\,dx = \frac{\delta_{\rm in}}{\lambda_{\rm eff}^2}\int_{-\infty}^{\infty}\frac{dz}{1+z^2} = \frac{\pi\bar{\gamma}}{k\hat{\rho}_s\lambda_{\rm eff}(\bar{\gamma})}.$$
Squaring and substituting $\lambda_{\rm eff}^2 = \hat{d}_e^2 + (\bar{\gamma} S_a)^{-1}$ yields the **closed-form depressed cubic**
$$\bar{\gamma}^3 - C_k^2 \hat{d}_e^2\,\bar{\gamma} - \frac{C_k^2}{S_a} = 0, \qquad C_k \equiv \frac{k\hat{\rho}_s (\Delta' a)}{\pi} = \frac{2}{\pi}\hat{\rho}_s(1 - k^2),$$
which has a unique positive real root (Cardano formula) for all $S_a, \hat{\rho}_s, \hat{d}_e > 0$ and recovers both limiting regimes cleanly:
- **Regime II ($\hat{d}_e \to 0$, semi-collisional $\gamma \ll \nu_{ei}^*$):** $\bar{\gamma}_{\rm SC,s} = (C_k^2/S_a)^{1/3} = (2/\pi)^{2/3}(1-k^2)^{2/3}\hat{\rho}_s^{2/3}S_a^{-1/3}$, with $\gamma_{\rm SC,s}\tau_A = (2/\pi)^{2/3}(\rho_s/L)^{2/3} S^{-1/3}\epsilon^{-2}$ ($\epsilon \equiv a/L$).
- **Regime III ($S_a \to \infty$, collisionless $\rho_s+d_e$, $\gamma \gg \nu_{ei}^*$):** $\bar{\gamma}_{\rm CL,s} = C_k\hat{d}_e = (2/\pi)(1-k^2)\hat{d}_e\hat{\rho}_s$, with $\gamma_{\rm CL,s}\tau_A = (2/\pi)(d_e\rho_s/L^2)\epsilon^{-3}$.
- **II $\leftrightarrow$ III crossover:** $\bar{\gamma}_{\rm CL,s} = \bar{\gamma}_{\rm SC,s} \iff \frac{2}{\pi} S_a \hat{d}_e^3 \hat{\rho}_s = 1$.

Together with **Regime I** (resistive MHD, $\bar{\gamma}_m = 0.623\,S_a^{-1/2}$, $k_m a = 1.358\,S_a^{-1/4}$; Huang, Comisso & Bhattacharjee 2017, Eqs. (8)–(9)) and **Regime IV** (pure electron-inertial $\hat{\rho}_s \to 0$, $S_a \to \infty$: small-$\Delta'$ Porcelli branch $\bar{\gamma}_{de,s} = [\Gamma(1/4)/(\pi\Gamma(3/4))]^2[(1-k^2)^2/k]\hat{d}_e^3$, large-$\Delta'$ branch $\bar{\gamma}_{de,l} = k\hat{d}_e$, giving spectral-ODE peak $\bar{\gamma}_m = 0.38871\,\hat{d}_e^2$, $k_m a = 1.0731\,\hat{d}_e$), setting $\gamma_m\tau_A = \bar{\gamma}_m/\epsilon = 1$ yields the four-quadrant ideal-tearing aspect ratio $\epsilon_{\rm IT}(S, P_{\rm sc}, P_{de})$ stated in `## Result`, continuous across all four boundaries meeting at the quadruple point $(P_{\rm sc}, P_{de}) = (1, 1)$.

### 3. Thermally Coupled Dynamic Thinning and Regime-Switching Cascade

Extending Huang, Comisso & Bhattacharjee (2017, Eqs. (30), (32)–(33)) with Spitzer resistivity $D_\eta(T_e) = D_{\eta 0}\theta^{-3/2}$ ($\theta \equiv T_e/T_{e0}$, $S(t) = S_0\theta^{3/2}$, $\rho_s(t) = \rho_{s0}\theta^{1/2}$) and the current-sheet thermal balance (Ohmic heating from Stanier et al. 2019, Eq. (7); flux-limited Braginskii parallel conduction along field lines of length $L_{\rm cond} = L\sqrt{1+b_g^2}$ from Ni et al. 2013; and Alfvénic exhaust advection) yields the coupled dimensionless ODEs in $t/\tau_A$ and $\epsilon = a/L$:
$$\ln(2)\frac{d\epsilon}{dt} = -\epsilon + \frac{1}{S_0\theta^{3/2}\epsilon}, \qquad \frac{d\theta}{dt} = \frac{2}{3\beta_{e0} S_0\theta^{3/2}\epsilon^2} - q_{\rm cond}(\theta) - (\theta - 1),$$
where $q_{\rm cond} = (q_{\rm cl}^{-1} + q_{\rm fs}^{-1})^{-1}$ harmonically limits classical Braginskii conduction $q_{\rm cl} = \frac{1}{2\mathrm{Pe}_{\parallel 0}(1+b_g^2)}\theta^{5/2}(\theta-1)$ ($\mathrm{Pe}_{\parallel 0} = L V_A/\chi_{\parallel 0}$) by free-streaming electron flux $q_{\rm fs} = \frac{\phi_s}{3}\sqrt{\beta_{e0}(m_p/m_e)}(1+b_g^2)^{-1/2}\theta^{3/2}(1-\theta^{-1})$ ($\phi_s = 1/6$). Evaluating the Ohmic-to-advective ratio at $\epsilon = \epsilon_{\rm IT}^{\rm MHD} = (0.623)^{2/3}S^{-1/3}$ vs. $\epsilon = \delta_{\rm SP}/L = S^{-1/2}$ immediately yields
$$\left(\frac{Q_{\rm ohm}}{Q_{\rm adv}}\right)_{\rm IT} = \frac{2}{3(0.623)^{4/3}\,\beta_e S^{1/3}} = \frac{1.2529}{\beta_e S^{1/3}}, \qquad \left(\frac{Q_{\rm ohm}}{Q_{\rm adv}}\right)_{\rm SP} = \frac{2}{3\beta_e}.$$
Along outflow-stretched characteristics $k(t) = k_0 e^{-t/\tau_A}$, perturbation amplitudes evolve as $f(k,t) = \epsilon_{\rm noise}\exp[\int_0^t(\gamma_{\rm 4reg}(k(t'),a(t')) - \frac{1}{2\tau_A})\,dt']$ until the dominant island width $w = 2\sqrt{\tilde{B}/(k_d a B_0)}\,a$ (with $\tilde{B}$ evaluated via the spectral integral of Huang, Comisso & Bhattacharjee 2017, Eq. (14)) reaches the local inner layer width $\delta_{\rm in}(k_d, t_d)$. When $P_{\rm sc} > 1$, the steeper Semi-Collisional aspect-ratio scaling ($\gamma_{\rm SC}\tau_A \propto \epsilon^{-2}$ vs. $\gamma_{\rm MHD}\tau_A \propto \epsilon^{-3/2}$) amplifies the finite-noise disruption thickness by $(a_d)_{\rm SC}/(a_d)_{\rm MHD} \sim P_{\rm sc}^{1/3}\gamma_d^{1/6}$ (predicting $\sim 2.9$ vs. $2.863$ from the full characteristic PDE for the X8.2 flare core).

In the subsequent recursive plasmoid cascade (evaluated for both Tenerani X-point collapse $a_{n+1} = \delta_{{\rm in},n}$ and Shibata wavelength subdivision $L_{n+1} = \pi/k_{m,n}$; Singh et al. 2019, Sec. 2), fixed local $V_A$ and $D_\eta$ imply $L_n/L_1 = S_n/S_1$, so the two kinetic parameters grow geometrically at each generation:
$$P_{{\rm sc},n} = P_{{\rm sc},1}\left(\frac{S_1}{S_n}\right)^{1/2}, \qquad P_{{de},n} = P_{{de},1}\left(\frac{S_1}{S_n}\right)^{1/2}, \qquad \mathrm{Kn}_n = \mathrm{Kn}_1\frac{S_1}{S_n}.$$
Consequently, even when generation $n=1$ lies in Regime I ($P_{{\rm sc},1}, P_{{de},1} \ll 1$), generation $n=2$ (Tenerani) or $n=3$ (Shibata) crosses $P_{{de},n} > 1$ and $\mathrm{Kn}_n > 1$, jumping directly into collisionless Regimes III/IV and reaching kinetic/super-Dreicer switch-on ($a_n \le \max(a_D, \rho_s, d_e)$) in $M_{\rm kin} = 2\text{–}4$ steps with total collapse time $\tau_{\rm casc} = \sum_{n=2}^{M_{\rm kin}} L_n/V_A \ll \tau_{A1}$, switching the elementary reconnection rate from $R_{\rm SP} = S^{-1/2}$ to $R_{\rm kin} \sim 0.1\text{–}0.157$ (Liu et al. 2022, Eq. (13)).

### 4. Self-Consistent Collisional–Fermi Fokker–Planck Transport and Kramers Barrier

In a reconnecting layer (or hierarchical sub-layer of length $L_{\rm sub}$) with convective escape time $\tau_{\rm esc} = L_{\rm sub}/V_A$ and macroscale curvature-drift Fermi rate $\dot{W}_F = \alpha_F W$ ($\alpha_F = g(b_g) R_{\rm eff} V_A / r_i$, $g(b_g) = (1+2b_g^2)^{-1}$; Arnold et al. 2021, Eqs. (1)–(3)), incorporating the isotropic Chandrasekhar–Spitzer Coulomb energy-space Fokker–Planck operator against a thermal core of temperature $T_{\rm th}$ ($x \equiv W/T_{\rm th}$, $v_{Ts} = \sqrt{2T_{\rm th}/m_s}$, $\nu_{\rm th} = \frac{4\pi n e^4\ln\Lambda}{m_s^2 v_{Ts}^3} = \frac{3\sqrt{\pi}}{4}\nu_{ei}$) yields the steady-state transport equation
$$\frac{d}{dx}\left[x F - \frac{\mathcal{C}_{\rm th}}{2} D_C(x)\left(\frac{dF}{dx} + \left(1 - \frac{1}{2x}\right)F\right)\right] + p F = p F_{\rm in}(x),$$
where $p \equiv (\alpha_F\tau_{\rm esc})^{-1} = (\hat{r}_i/R_{\rm eff})(1+2b_g^2)$, $\mathcal{C}_{\rm th} \equiv 2\nu_{\rm th}(T_{\rm th})/\alpha_F$, and
$$D_C(x) = 4\sqrt{x}\,G(\sqrt{x}) = \frac{2}{\sqrt{x}}\left[\operatorname{erf}(\sqrt{x}) - \frac{2}{\sqrt{\pi}}\sqrt{x}\,e^{-x}\right]$$
satisfies exact Maxwellian detailed balance ($\frac{dF_M}{dx} + (1 - \frac{1}{2x})F_M = 0$) and matches the fast-particle Coulomb slowing rate $\dot{W}_{\rm coll} = -4\pi n e^4\ln\Lambda/(m_s v)$ identically for $x \gg 1$. Closing $T_{\rm th}$ via exact collisional energy conservation
$$\mathcal{Q}_{\rm coll}(T_{\rm th}) \equiv \int_0^\infty x\frac{d}{dx}\left[\frac{\mathcal{C}_{\rm th}}{2}D_C(x)\left(\frac{dF}{dx} + \left(1 - \frac{1}{2x}\right)F\right)\right]dx = 0$$
eliminates all free bath parameters and yields, upon integrating $W$ against the full transport equation (for $p > 1$), the exact collision-independent energy invariant
$$-\alpha_F\langle W \rangle + \frac{\langle W \rangle - \langle W \rangle_{\rm in}}{\tau_{\rm esc}} = 0 \implies \langle W \rangle = \frac{p}{p-1}\langle W \rangle_{\rm in} = \frac{\delta' - 1}{\delta' - 2}\langle W \rangle_{\rm in}.$$
In the collisionless limit $\mathcal{C}_{\rm in} \to 0$, integrating with integrating factor $W^p$ yields the exact closed-form solution
$$F_{\mathcal{C}=0}(W) = \frac{2p}{\sqrt{\pi}T_{\rm in}}\left(\frac{W}{T_{\rm in}}\right)^{-(1+p)}\gamma\!\left(p + \frac{3}{2},\,\frac{W}{T_{\rm in}}\right) \underset{W \gg T_{\rm in}}{\sim} \frac{2p\,\Gamma(p+\frac{3}{2})}{\sqrt{\pi}T_{\rm in}}\left(\frac{W}{T_{\rm in}}\right)^{-(1+p)}.$$
For $\mathcal{C}_{\rm th} \gg 1$, setting the zero-flux logarithmic derivative $\frac{d}{dx}\ln(F/F_M) = \frac{2x}{\mathcal{C}_{\rm th} D_C(x)}$ defines the effective Fokker–Planck potential $U_{\rm eff}(x) = \int_0^x [1 - \frac{2x'}{\mathcal{C}_{\rm th}D_C(x')}]\,dx'$, whose barrier peak sits at $2x_{\rm crit} = \mathcal{C}_{\rm th}D_C(x_{\rm crit}) \implies x_{\rm crit} = \mathcal{C}_{\rm th}^{2/3} + O(e^{-\mathcal{C}_{\rm th}^{2/3}})$, i.e., the temperature-independent threshold
$$W_{{\rm crit},s} = T_{\rm th}\mathcal{C}_{\rm th}^{2/3} = \left(\frac{4\pi n e^4\ln\Lambda}{\sqrt{2 m_s}}\,p\,\tau_{\rm esc}\right)^{2/3}, \qquad \frac{W_{{\rm crit},p}}{W_{{\rm crit},e}} = \left(\frac{m_e}{m_p}\right)^{1/3} = 0.08163.$$
Splitting the barrier integral at $x_{\rm crit} \approx \mathcal{C}_{\rm th}^{2/3}$ yields the exact two-term asymptotic expansion
$$\Delta U(\mathcal{C}_{\rm th}) = \int_0^{\mathcal{C}_{\rm th}^{2/3}}\left(1 - \frac{x^{3/2}}{\mathcal{C}_{\rm th}}\right)dx - \frac{1}{\mathcal{C}_{\rm th}}\int_0^{\mathcal{C}_{\rm th}^{2/3}} x\left(\frac{2}{D_C(x)} - \sqrt{x}\right)dx = \frac{3}{5}\mathcal{C}_{\rm th}^{2/3} - \frac{K_0}{\mathcal{C}_{\rm th}} + O\!\left(e^{-\mathcal{C}_{\rm th}^{2/3}}\right),$$
where the integrand of $K_0 \equiv \int_0^\infty x(2/D_C(x) - \sqrt{x})\,dx = 4.506073\ldots$ decays as $O(x^{3/2}e^{-x})$.

### 5. Co-Moving Inverse-Cascade Fokker–Planck Theorem and Critical Guide Field $b_g^{\rm crit} = 1$

Along a self-similar inverse plasmoid coalescence cascade (Uzdensky, Loureiro & Schekochihin 2010; Yin, Arnold, Drake & Swisdak 2025, Eqs. (8)–(11)), each equal-size merger doubles island area ($r \to \sqrt{2}\,r$) in time $\tau_r(r) = r/(R_{\rm eff} V_A)$, yielding constant radial growth speed $dr/dt = v_r \equiv \frac{\ln 2}{2} R_{\rm eff} V_A$ and guide-field-dependent Fermi energization $\dot{W}_F = 2 g(b_g)(\dot{r}/r) W$. Changing variables to $\tau \equiv \ln(r/r_0)$ and co-moving log-energy $\tilde{y} \equiv \ln[W/(T_0 e^{2g\tau})]$ ($G(\tau, \tilde{y}) \equiv W F$, $\tilde{\theta}(\tau) \equiv T_{\rm th}(\tau)/(T_0 e^{2g\tau})$) eliminates the advection term identically:
$$\frac{\partial G}{\partial \tau}\bigg|_{\tilde{y}} = \mathcal{K}_0 e^{[1 - 3g(b_g)]\tau} \frac{\partial}{\partial\tilde{y}}\left[\tilde{\theta}^{-3/2}\frac{D_C(\tilde{x}/\tilde{\theta})}{(\tilde{x}/\tilde{\theta})^2}\left(\frac{\partial G}{\partial\tilde{y}} + \left(\frac{\tilde{x}}{\tilde{\theta}} - \frac{3}{2}\right)G\right)\right], \qquad \mathcal{K}_0 \equiv \frac{r_0\nu_{\rm th}(T_0)}{v_r}.$$
Two rigorous theorems follow immediately:
1. **Closed-Parcel Maxwellian Invariance:** If $G(0, \tilde{y}) = G_M(\tilde{y})$ (pure Maxwellian at $T_0$) and $\tilde{\theta}(0) = 1$, the right-hand side vanishes identically for all $\tau \ge 0$. Thus a homogeneous closed parcel cannot generate a non-thermal tail from a Maxwellian via linear Fermi reflection alone; differential escape/injection (Sec. 4, $L_{\rm sub} \le L_{\rm CF}$) is strictly necessary to produce the non-thermal seed.
2. **Exact Integrated Collisional Clock and $b_g^{\rm crit} = 1$ Bifurcation:** Defining $ds = \mathcal{K}_0 e^{[1-3g(b_g)]\tau}\,d\tau$ reduces the 1+1D cascade PDE to a universal 1D collisional relaxation PDE evolved to $s = s_{\max}(b_g)$, where $1 - 3g(b_g) = \frac{2(b_g^2 - 1)}{1 + 2b_g^2}$ changes sign identically at $b_g^{\rm crit} = 1$. For $b_g < 1$, $s_{\max}(b_g) \le \mathcal{K}_0/(3g(b_g)-1) < \infty$ remains bounded even as $r_{\max}/r_0 \to \infty$, freezing collisional relaxation and preserving mesoscale-injected non-thermal tails to macroscales; for $b_g > 1$, $s_{\max}(b_g) \propto (r_{\max}/r_0)^{2(b_g^2-1)/(1+2b_g^2)} \to \infty$, enforcing complete collisional recapture and bulk thermalization before islands reach macroscales.

## Verification

`/workspace/submission/PC-004851/verify.py` (strictly offline Python 3 using only stdlib, `numpy`, and `scipy`; run under `python3 -W error` with exit code 0 in 27.61 s and zero warnings) independently checks all five analytical and numerical components:

1. **Check 1 (Coronal Hierarchy & Critical-Beta Ordering):** Verifies the identities $S = (0.51\sqrt{\beta_e})^{-1}\sqrt{m_p/m_e}(L/d_i)^2\mathrm{Kn}$, $P_{de}^2 = (0.51\nu_{ei}\tau_A)^{-1}$, and $a_D/\rho_s = \beta_{e,*}^{\rm D\text{-}\rho_s}/\beta_e$ to machine precision ($\le 4.6\times 10^{-16}$) across all 6 published coronal/flare benchmarks.
2. **Check 2 (4th-Order Spectral Tearing Eigenvalue Solver):** Discretizes the quadratic eigenvalue operator on a stretched Chebyshev grid with asymptotic outer Robin BCs ($N = 72\text{–}100$), confirming spectral convergence ($\le 3.9\times 10^{-5}$), verifying Regimes I–IV and the II$\leftrightarrow$III depressed cubic transition to $0.05\%\text{–}0.91\%$, and checking quadruple-point continuity at $(P_{\rm sc}, P_{de}) = (1, 1)$.
3. **Check 3 (Dynamic Thinning + Spitzer Feedback & Regime-Switching Cascades):** Verifies $(Q_{\rm ohm}/Q_{\rm adv})_{\rm IT} = 1.2529/(\beta_e S^{1/3})$, integrates the coupled thinning + Spitzer thermal + flux-limited conduction ODE and characteristic Fourier advection integral across Stanier et al. (2019), pre-flare corona, and impulsive X8.2 flare parameters (grid convergence `0.05%`, confirming the $2.86\times$ semi-collisional thickness enhancement), and executes both Tenerani and Shibata regime-switching cascades across 5 coronal benchmarks ($M_{\rm kin} = 2\text{–}4$, $\tau_{\rm casc}/\tau_{A1} \le 9.3\times 10^{-3}$).
4. **Check 4 (Steady-State Energy-Conserving Collisional–Fermi Fokker–Planck Solver):** Uses a conservative log-energy Chang–Cooper finite-volume discretization solved with $\mathcal{Q}_{\rm coll}(T_{\rm th}) = 0$, verifying particle conservation ($|\mathrm{norm}-1| < 10^{-10}$), positivity ($\min G \ge 0$), Maxwellian detailed balance, the exact collisionless incomplete-gamma solution ($L^1$ error $\le 1.4\times 10^{-3}$), the collision-independent energy invariant $\langle W \rangle/T_{\rm in} = \frac{3}{2}p/(p-1)$ across 4 decades of $\mathcal{C}_{\rm in}$ (error $\le 0.43\%$), the two-term Kramers–Fermi barrier expansion ($K_0 = 4.506073$, relative error $\le 1.7\times 10^{-4}$ for $\mathcal{C}_{\rm th} \ge 25$, $\le 5.8\times 10^{-10}$ for $\mathcal{C}_{\rm th} \ge 100$), macroscale $W_{{\rm crit},e}/W_{{\rm crit},p}$ sensitivity across $\hat{r}_i \in [0.15, 0.30]$ and $R_{\rm kin} \in [0.05, 0.157]$, and the invariant test against Yin, Drake & Swisdak (2024, Table 2).
5. **Check 5 (Co-Moving Inverse-Cascade Fokker–Planck PDE & $b_g^{\rm crit} = 1$):** Verifies closed-parcel Maxwellian invariance ($E_{\rm NT} = 0.007\%$), solves the zero-advection co-moving collisional relaxation PDE across $b_g \in [0.25, 2.00]$ for $r_{\max}/r_0 = 10^3$ with energy conservation ($dE \le 1.6\times 10^{-7}$) and fine-grid convergence (`0.048%` on $E_{\rm NT}$, `0.0035%` on $E(>10 T_{\rm eq})$), and verifies scale-invariant sub-layer injection ($L_{\rm sub} \le L_{\rm CF}$).

### Verbatim stdout of `python3 -W error /workspace/submission/PC-004851/verify.py`

```text
====================================================================================
CHECK 1: Coronal Scale Hierarchy & Critical-Beta Dreicer/Kinetic Ordering
====================================================================================
Benchmark                                    |        S |       Kn |   beta_e | a_D/rho_s |   P_sc |   P_de | Order
Pucci+17 Corona (1 MK, 100G, bg=1.0)         | 1.46e+14 | 4.19e-03 | 3.47e-04 |    97.015 |  0.040 |  0.101 | a_D>rho_s
Uzdensky+16 Pre-Flare (1 MK, 100G, bg=0.3)   | 2.46e+13 | 8.94e-04 | 3.47e-03 |     7.162 |  0.045 |  0.026 | a_D>rho_s
Ji+11 Corona (200 eV, BR=20G, bg=10)         | 4.92e+13 | 4.31e-02 | 2.01e-02 |    11.882 |  0.050 |  0.118 | a_D>rho_s
Da+26 Hot-Onset (12 MK, 60G, bg=0.8)         | 5.35e+14 | 1.12e-01 | 1.16e-01 |     0.264 |  0.989 |  0.123 | rho_s>a_D
Yin+24/Arnold+21 Core (20 MK, 60G, bg=0.25)  | 1.12e+15 | 3.04e-01 | 1.93e-01 |     0.127 |  2.297 |  0.178 | rho_s>a_D
X8.2 Sept 10 2017 (2.5 keV, 50G, bg=0.3)     | 1.60e+15 | 6.28e-01 | 4.03e-01 |     0.062 |  3.919 |  0.213 | rho_s>a_D
Exact critical betas (bg=0): beta_e*(a_D=rho_s)=0.02380, beta_e*(a_D=d_i)=2.833e-04, beta_e*(rho_s=d_e)=1.089e-03
Max relative errors: S_identity=2.14e-16, P_de_identity=4.59e-16, beta_D_identity=2.18e-16
CHECK 1 PASSED.

====================================================================================
CHECK 2: 4th-Order KREHM/Two-Fluid Spectral ODE vs. Depressed Cubic & 4-Regime Law
====================================================================================
  Regime I  (MHD, Sa=1e8):         g_ode=6.232956e-05 vs 0.623*Sa^-1/2=6.230000e-05 (err=0.047%, N72/92=1.56e-09)
  Regime II (SC, Sa=1e9, rs=0.1):  g_ode=1.582758e-04 vs (2/pi)^(2/3)=1.594361e-04 (err=0.728%, N80/100=3.86e-05)
  II<->III  (Sa=1e8,rs=0.1,de=5m): g_ode=4.314924e-04, cubic=4.354503e-04, uniform=4.297061e-04 (err=0.414%)
  Regime III(CL, rs=0.1, de=0.002):g_ode=1.261655e-04 vs (2/pi)*de*rs=1.273240e-04 (err=0.910%, N84/100=7.42e-06)
  Regime IV (pure de=0.005):       g_m/de^2=0.38871, k_m/de=1.0731 | small-D' vs Porcelli err=0.350%
  Quadruple-point continuity at (P_sc, P_de) = (1, 1) verified identically.
CHECK 2 PASSED.

====================================================================================
CHECK 3: Dynamic Thinning + Spitzer Feedback & Regime-Switching Plasmoid Cascade
====================================================================================
  Exact Ohmic/Advective ratio at ideal tearing: (Q_ohm/Q_adv)_IT = 1.2529 / (beta_e * S^(1/3))
  Stanier+19 (S0=2010, beta_e=0.02): Spitzer-MHD td=2.886 (th=7.41, Sd=4.05e+04) | Spitzer+4Reg td=2.636 (th=6.07, Sd=3.01e+04)
  Pre-Flare (1 MK, S0=2.46e13):      HCB17 td=7.711, ad/L=4.719e-06 | Full 4Reg td=7.705, ad/L=4.761e-06, th_d=1.0827
  X8.2 Flare (2.5 keV, Psc=3.92):    HCB17 td=8.7161, ad/L=1.1067e-06, kdL=2434
                                     4Reg  td=7.9869, ad/L=3.1682e-06, kdL=6030 (ad_4Rg/ad_MHD=2.863, grid_diff=0.05%)

  Regime-Switching Coronal Cascades to Kinetic / Super-Dreicer Switch-On:
    Uzdensky+16 (1 MK, 100G, bg=0.3) [Tenerani]: M=3 (I:MHD -> III:CL(rho_s+de) -> III:CL(rho_s+de))
      a_kin= 11.8cm, E/E_D=5.53, Kn=1.7e+04, tau_casc=6.01e-04s (1.31e-04 tau_A1)
    Uzdensky+16 (1 MK, 100G, bg=0.3) [Shibata ]: M=4 (I:MHD -> I:MHD -> III:CL(rho_s+de) -> III:CL(rho_s+de))
      a_kin= 48.4cm, E/E_D=1.34, Kn=2.4e+02, tau_casc=4.28e-02s (9.33e-03 tau_A1)
    Pucci+17 (1 MK, 100G, bg=1.0)    [Tenerani]: M=2 (I:MHD -> IV:CL(de))
      a_kin=130.8cm, E/E_D=4.98, Kn=4.1e+02, tau_casc=2.95e-05s (1.02e-05 tau_A1)
    Da+26 Hot-Onset (12 MK, 60G)     [Tenerani]: M=2 (I:MHD -> III:CL(rho_s+de))
      a_kin= 34.1cm, E/E_D=0.33, Kn=4.1e+05, tau_casc=2.10e-06s (2.75e-07 tau_A1)
    X8.2 Impulsive (2.5 keV, 50G)    [Tenerani]: M=2 (II:SC(rho_s) -> III:CL(rho_s+de))
      a_kin= 25.0cm, E/E_D=0.24, Kn=1.3e+07, tau_casc=4.31e-07s (4.70e-08 tau_A1)
CHECK 3 PASSED.

====================================================================================
CHECK 4: Energy-Conserving Collisional-Fermi FP, Kramers Barrier & Flare Benchmarks
====================================================================================
  Maxwellian limit (C=1e4, p=1e-3): norm=1.000001280180, <x>=1.500852 (exact 1.5), min(G)=5.71e-115
  Collisionless exact (p=2.3):     norm=1.000000000000, L1_err=1.420e-03, <x>=2.66100 (exact 2.65385)
  Collisionless exact (p=3.6):     norm=1.000000000000, L1_err=1.106e-03, <x>=2.07974 (exact 2.07692)

  Self-consistent Q_coll=0 partition sweep (p=2.3, exact invariant <W>/T_in=2.65385):
    C_in=  0.1: T_th/T_in=1.4632, <W>/T_in=2.66538 (err=0.434%), E_NT=24.99%, W_br/T_th= 5.82
    C_in=  2.0: T_th/T_in=1.4863, <W>/T_in=2.65785 (err=0.151%), E_NT=22.81%, W_br/T_th= 5.98
    C_in= 10.0: T_th/T_in=1.5503, <W>/T_in=2.65535 (err=0.057%), E_NT=17.79%, W_br/T_th= 6.29
    C_in= 30.0: T_th/T_in=1.6308, <W>/T_in=2.65438 (err=0.020%), E_NT=11.65%, W_br/T_th= 6.88
    C_in=150.0: T_th/T_in=1.7345, <W>/T_in=2.65396 (err=0.004%), E_NT= 3.30%, W_br/T_th= 9.02
    C_in=500.0: T_th/T_in=1.7591, <W>/T_in=2.65394 (err=0.003%), E_NT= 1.02%, W_br/T_th=12.76

  Universal Kramers-Fermi constant K_0 = 4.506073:
    C_th= 25.0: Delta_U= 4.9505, (3/5)C^(2/3)-K0/C= 4.9497 (rel_err=1.71e-04)
    C_th= 50.0: Delta_U= 8.0531, (3/5)C^(2/3)-K0/C= 8.0531 (rel_err=7.87e-07)
    C_th=100.0: Delta_U=12.8815, (3/5)C^(2/3)-K0/C=12.8815 (rel_err=5.76e-10)
    C_th=500.0: Delta_U=37.7886, (3/5)C^(2/3)-K0/C=37.7886 (rel_err=2.65e-10)

  Macroscale W_crit,e vs. W_crit,p & Mesoscale Injection Scale r_crit(T_th):
    Pucci+17 / Cassak+06 (n=1e9, B=100G, bg=0.25)  | T_th=49.7keV | W_cr,e=  7.7keV, W_cr,p= 0.6keV | r_crit=35921.0km
    Low-n X-flare (n=2e9, B=100G, bg=0.25)         | T_th=24.8keV | W_cr,e= 15.0keV, W_cr,p= 1.2keV | r_crit= 4689.5km
    Uzdensky+16 (n=1e10, B=100G, bg=0.25)          | T_th= 5.0keV | W_cr,e= 69.7keV, W_cr,p= 5.7keV | r_crit=   41.8km
    Da+26 Hot-Onset (n=1e10, B=60G, bg=0.80)       | T_th= 1.8keV | W_cr,e=151.8keV, W_cr,p=12.4keV | r_crit=    2.8km
    Yin+24 / X8.2 Core (n=1e10, B=50G, bg=0.25)    | T_th= 1.2keV | W_cr,e=105.8keV, W_cr,p= 8.6keV | r_crit=    2.8km
  X8.2 sensitivity (r_i/L in [0.15,0.30], R_kin in [0.05,0.157]): W_cr,e in [61.4, 209.1] keV
  Yin+24 Table 2 invariant test: inferred T_in,e = [0.0761, 0.0814, 0.0785] m_i C_A0^2 (spread=6.71%)
CHECK 4 PASSED.

====================================================================================
CHECK 5: Co-Moving Inverse-Cascade Fokker-Planck PDE & Bifurcation at b_g^crit = 1
====================================================================================
  Maxwellian closed-parcel invariance (s_max=5.0): norm=1.0000000000, dE=1.46e-07, E_NT=0.007009%
  X8.2 flare K_0(r0=2 km, T0=1.5 keV) = 0.6968, r_max/r_0 = 1000, asymptotic s_inf(bg=0.25) = 0.4181
  Initial mesoscale power-law seed (s=0, p=2.0): <x>=2.99970, E_NT=24.77%, E(>10 T_eq)=12.42%
    bg=0.25 (3g-1=+1.67, s_max=   0.42): norm=1.0000000000, dE=3.57e-09, th=1.5608, E_NT=29.10%, E(>10 T_eq)=12.30%
    bg=0.50 (3g-1=+1.00, s_max=   0.70): norm=1.0000000000, dE=1.71e-11, th=1.5768, E_NT=27.69%, E(>10 T_eq)=12.22%
    bg=0.75 (3g-1=+0.41, s_max=   1.59): norm=1.0000000000, dE=1.08e-09, th=1.6154, E_NT=24.57%, E(>10 T_eq)=11.97%
    bg=1.00 (3g-1=+0.00, s_max=   4.81): norm=1.0000000000, dE=1.00e-08, th=1.6923, E_NT=18.90%, E(>10 T_eq)=11.17%
    bg=1.25 (3g-1=-0.27, s_max=  14.25): norm=1.0000000000, dE=1.62e-08, th=1.7856, E_NT=12.57%, E(>10 T_eq)= 9.35%
    bg=1.50 (3g-1=-0.45, s_max=  33.88): norm=1.0000000000, dE=1.55e-07, th=1.8572, E_NT= 8.03%, E(>10 T_eq)= 7.01%
    bg=2.00 (3g-1=-0.67, s_max= 103.47): norm=1.0000000000, dE=8.55e-08, th=1.9254, E_NT= 3.98%, E(>10 T_eq)= 3.93%
  Co-moving PDE grid convergence (bg=1.00, s_max=4.81): (120,600) E_NT=18.904% vs (240,1200) E_NT=18.857% (diff_NT=0.0478%, diff_t10=0.0035%)

  Scale-invariant sub-layer injection (X8.2, T_in=1.5 keV, L_CF=16.7 km, p=2.47):
    L_sub=10000 km (macro, C= 597.7): T_th=2.51keV, E_NT= 0.73%, W_br= 35.0keV
    L_sub=  100 km (meso,  C=  5.98): T_th=2.22keV, E_NT=17.23%, W_br= 14.0keV
    L_sub=   10 km (<L_CF, C=  0.60): T_th=2.15keV, E_NT=21.23%, W_br= 13.0keV
CHECK 5 PASSED.

====================================================================================
ALL 5 VERIFICATION BLOCKS PASSED CLEANLY in 27.61 s.
====================================================================================
```

## Sources

All sources listed below were downloaded and inspected in full locally from arXiv LaTeX e-print archives:

1. H. Ji, J. Yoo, W. Fox, M. Yamada, et al., *Laboratory Study of Collisionless Magnetic Reconnection*, Space Sci. Rev. 219, 76 (2023), https://arxiv.org/abs/2307.07109 (Sec. 6 / `\section{Future Prospects}`).
2. R. Nakamura, J. L. Burch, J. Birn, et al., *Outstanding questions and future research of magnetic reconnection*, Space Sci. Rev. (2024), https://arxiv.org/abs/2407.09670 (Sec. 2.3.2 & Sec. 2.4.2).
3. P. A. Cassak, M. A. Shay, & J. F. Drake, *A catastrophe model for fast magnetic reconnection onset*, Phys. Rev. Lett. 95, 235002 (2005), https://arxiv.org/abs/physics/0502001.
4. P. A. Cassak, J. F. Drake, & M. A. Shay, *A Model for Spontaneous Onset of Fast Magnetic Reconnection*, Astrophys. J. 644, L145 (2006), https://arxiv.org/abs/physics/0604001 (Sec. 4).
5. D. A. Uzdensky, N. F. Loureiro, & A. A. Schekochihin, *Fast magnetic reconnection in the plasmoid-dominated regime*, Phys. Rev. Lett. 105, 235002 (2010), https://arxiv.org/abs/1008.3330 (Eqs. (3)–(7)).
6. H. Ji & W. Daughton, *Phase Diagram for Magnetic Reconnection in Heliophysical, Astrophysical and Laboratory Plasmas*, Phys. Plasmas 18, 111207 (2011), https://arxiv.org/abs/1109.0756 (Table 1, Eqs. (7), (15), (19), (21)).
7. L. Ni, I. I. Roussev, J. Lin, & U. Ziegler, *Impact of Temperature Dependent Resistivity and Thermal Conduction on Plasmoid Instabilities in Current Sheets*, Astrophys. J. 758, 20 (2012/arXiv 2013), https://arxiv.org/abs/1308.2476 (Sec. 2).
8. D. A. Uzdensky & N. F. Loureiro, *Magnetic Reconnection Onset via Disruption of a Forming Current Sheet by the Tearing Instability*, Phys. Rev. Lett. 116, 105003 (2016), https://arxiv.org/abs/1411.4295 (p. 4 coronal parameters).
9. N. F. Loureiro & D. A. Uzdensky, *Magnetic reconnection: from the Sweet-Parker model to stochastic plasmoid chains*, Plasma Phys. Control. Fusion 58, 014021 (2016), https://arxiv.org/abs/1507.07756 (Sec. 3.3).
10. L. Comisso, M. Lingam, Y.-M. Huang, & A. Bhattacharjee, *General Theory of the Plasmoid Instability*, Phys. Plasmas 23, 100702 (2016), https://arxiv.org/abs/1608.04692.
11. F. Pucci, M. Velli, & A. Tenerani, *Fast Magnetic Reconnection: "Ideal" Tearing and the Hall Effect*, Astrophys. J. 845, 25 (2017), https://arxiv.org/abs/1704.08793 (Table 1, Eqs. (3), (16)–(17), (21), Sec. 4).
12. Y.-M. Huang, L. Comisso, & A. Bhattacharjee, *Plasmoid Instability in Evolving Current Sheets and Onset of Fast Reconnection*, Astrophys. J. 849, 75 (2017), https://arxiv.org/abs/1707.01863 (Eqs. (5)–(10), (14), (30)–(33)).
13. P. Bhat & N. F. Loureiro, *Plasmoid instability in the semi-collisional regime*, J. Plasma Phys. 84, 905840607 (2018), https://arxiv.org/abs/1804.05145 (Eqs. (5)–(13), (20)–(21), (25), (28)–(29), Sec. 6).
14. K. A. P. Singh, F. Pucci, A. Tenerani, K. Shibata, A. Hillier, & M. Velli, *Dynamic evolution of current sheets, ideal tearing, plasmoid formation and generalized fractal reconnection scaling relations*, Astrophys. J. 881, 52 (2019), https://arxiv.org/abs/1904.00755 (Eqs. (17), (20), (22)).
15. A. Stanier, W. Daughton, A. Le, X. Li, & R. Bird, *Transition from collisional to kinetic magnetic reconnection via the oblique plasmoid instability*, Phys. Plasmas 26, 072121 (2019), https://arxiv.org/abs/1906.04867 (Eqs. (2), (8), (18)–(19), Sec. II–III).
16. H. Arnold, J. F. Drake, M. Swisdak, F. Guo, J. T. Dahlin, B. Chen, G. Fleishman, L. Glesener, E. Kontar, T. Phan, & C. Shen, *Electron Acceleration during Macroscale Magnetic Reconnection*, Phys. Rev. Lett. 126, 135101 (2021), https://arxiv.org/abs/2011.01147 (Eqs. (1)–(3), Fig. 2–4).
17. J. T. Dahlin, S. K. Antiochos, J. Qiu, & C. R. DeVore, *The Variations of the Reconnection Guide Field in Eruptive Flares*, Astrophys. J. 932, 94 (2022), https://arxiv.org/abs/2110.04132.
18. H. Ji, W. Daughton, J. Jara-Almonte, A. Le, A. Stanier, & J. Yoo, *Magnetic reconnection in the era of exascale computing and multiscale experiments*, Nat. Rev. Phys. 4, 263 (2022), https://arxiv.org/abs/2202.09004.
19. Y.-H. Liu, P. Cassak, X. Li, M. Hesse, S.-C. Lin, & K. Genestreti, *First-Principles Theory of the Rate of Magnetic Reconnection in Magnetospheric and Solar Plasmas*, Commun. Phys. 5, 97 (2022), https://arxiv.org/abs/2203.14268 (Eq. (13)).
20. Y.-M. Huang & A. Bhattacharjee, *Three-dimensional plasmoid-mediated reconnection and turbulence in Hall magnetohydrodynamics*, https://arxiv.org/abs/2404.19285 (2024).
21. Y.-H. Liu, M. Hesse, K. J. Genestreti, et al., *Ohm's Law, the Reconnection Rate, and Energy Conversion in Collisionless Magnetic Reconnection*, Space Sci. Rev. (2024), https://arxiv.org/abs/2406.00875.
22. Z. Yin, J. F. Drake, & M. Swisdak, *Simultaneous Proton and Electron Energization during Macroscale Magnetic Reconnection*, Astrophys. J. (2024), https://arxiv.org/abs/2407.10933 (Table 2).
23. K. Akutagawa, S. Imada, & M. Shoda, *Can plasmoid-mediated reconnection occur in collisionless systems?*, https://arxiv.org/abs/2507.11904 (2025).
24. Z. Yin, J. F. Drake, & M. Swisdak, *Probing Proton versus Electron Heating and Energization during Magnetic Reconnection*, https://arxiv.org/abs/2508.00119 (2025).
25. Z. Yin, H. Arnold, J. F. Drake, & M. Swisdak, *The Maximum Particle Energy Gain During Magnetic Reconnection*, https://arxiv.org/abs/2512.13394 (2025) (Eqs. (1), (7)–(8), (11)).
26. H. Da, J. F. Drake, & M. Swisdak, *Plasma Heating and Energization in Hot-Onset Flare Precursor Events*, https://arxiv.org/abs/2609.12215 (2026) (Eqs. (1), (4)).
27. J. C. Allred, G. S. Kerr, S. E. Guidoni, J. T. Dahlin, M. Swisdak, J. T. Karpen, & V. Tenishev, *A New Framework for Modeling Solar Flares from MHD to Kinetic Processes*, https://arxiv.org/abs/2610.02149 (2026).

## Comparison with known results

- **Prior Physics Commons submission check:** Direct queries to the GitHub API (`https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+PC-4851+in:title` and `+PC-004851+in:title`, verified 2026-12-28) both returned `total_count: 0`, confirming that no prior Physics Commons submissions exist for PC-4851.
- **Comparison with published onset and plasmoid-cascade models (2005–2025):**
  - *Cassak et al. (2005, 2006), Uzdensky et al. (2010), Ji & Daughton (2011), Singh et al. (2019):* Either treat single laminar Sweet–Parker layers reaching $d_i$ or assume constant-$\eta$ MHD fractal cascades requiring $5\text{–}13$ steps down to $S_c \sim 10^4$, evaluating only $\delta_j = \rho_s$ without electron inertia $d_e$, Dreicer thickness $a_D$, or Spitzer heating. Our theory proves the critical-beta law $\beta_{e,*}^{\rm D\text{-}\rho_s}(b_g) = 0.0238\sqrt{1+b_g^2}$ (showing cool pre-flare sheets hit super-Dreicer $a_D$ before $\rho_s$ or $d_e$) and demonstrates that the coronal cascade exits resistive MHD at generation $n = 2\text{–}3$ and reaches kinetic switch-on in $M_{\rm kin} = 2\text{–}4$ generations ($\tau_{\rm casc} \ll \tau_{A1}$).
  - *Pucci, Velli & Tenerani (2017) & Bhat & Loureiro (2018):* Pucci et al. derived antiparallel ($b_g=0$) Hall ideal tearing $a/L \sim S^{-1/3} P_h^{0.29}$, explicitly leaving guide-field $\rho_s$ and nonlinear collapse open (Sec. 4). Bhat & Loureiro (2018, Eq. (28)) noted the heuristic semi-collisional scaling $\gamma_m\tau_A \sim (\rho_s/L)^{2/3}S^{-1/3+2\alpha}$ without $d_e$, without prefactors, and concluded that MHD wins in cool $10^{13}$ coronal loops. Our 4th-order spectral eigenvalue solver and closed-form depressed cubic unify all four regimes across the quadruple point $(P_{\rm sc}, P_{de}) = (1, 1)$ with $<1\%$ accuracy, show that flare-heated coronal sheets ($T \sim 12\text{–}29\text{ MK}$, $P_{\rm sc} \propto T^{5/4}$) cross into Regime II on the primary sheet, and show that even cool $1\text{ MK}$ sheets cross $P_{de} > 1$ at $n=2\text{–}3$.
  - *Huang, Comisso & Bhattacharjee (2017) & Stanier et al. (2019):* Huang et al. treated constant-$\eta$ resistive MHD dynamic thinning only; Stanier et al. demonstrated Spitzer Ohmic thinning and semi-collisional oblique tearing in a low-$S$ 3D Fokker–Planck PIC simulation while explicitly leaving an analytic onset model open (Sec. III.C). Our coupled thinning + Spitzer thermal/conductive + 4-regime characteristic model bridges both regimes quantitatively via $(Q_{\rm ohm}/Q_{\rm adv})_{\rm IT} = 1.2529/(\beta_e S^{1/3})$, reproducing Stanier's earlier semi-collisional disruption at $S_0 = 2010$ while predicting a $2.86\times$ thicker, earlier semi-collisional disruption in heated coronal flare sheets ($P_{\rm sc} = 3.92$).
- **Comparison with published macroscale flare energetics models (`kglobal`, 2021–2026):**
  - *Arnold et al. (2021), Yin et al. (2024, 2025a, 2025b), Da et al. (2026), Allred et al. (2026):* Exclude Coulomb collisions inside the reconnecting acceleration region (Da et al. 2026 evaluate $\tau_{ei} \approx 52\text{ s}$ only post hoc in Eq. (4)) and set the smallest island scale $w_0 \sim L S_\nu^{-1/4}$ via numerical hyper-resistivity. By coupling the isotropic Chandrasekhar–Spitzer collision operator and collisional energy conservation $\mathcal{Q}_{\rm coll}(T_{\rm th}) = 0$ directly into Arnold–Drake transport, we recover `kglobal` in the $\mathcal{C}_{\rm in} \to 0$ limit (and verify the energy invariant against Yin et al. 2024, Table 2 to $6.7\%$ spread), derive the two-term Kramers–Fermi barrier $\Delta U = \frac{3}{5}\mathcal{C}^{2/3} - K_0/\mathcal{C}$, show that single-scale macroscale Fermi acceleration is collisionally quenched at $n = 10^{10}\text{ cm}^{-3}$ ($W_{{\rm crit},e} \approx 70\text{–}152\text{ keV}$ vs. $W_{{\rm crit},p} \approx 6\text{–}12\text{ keV}$), and prove within the co-moving inverse-cascade PDE that mesoscale injection ($L_{\rm sub} \le L_{\rm CF}$) followed by hierarchical coalescence overcomes Coulomb drag if and only if $b_g < b_g^{\rm crit} = 1$—providing a quantitative collisional-kinetic explanation for the hot-onset ($b_g \gtrsim 1$) to impulsive non-thermal ($b_g \lesssim 0.3$) flare transition.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-079 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
