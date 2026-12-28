# PC-4781: Physical origin and progenitor dependence of radio pulsar and magnetar magnetic fields

## Result

Combining spherical-shell turbulent induction theory, coupled electromagnetic–gravitational-wave spin-down, trapped-radiation ejecta dynamics, and published 2020–2025 calibrated proto-neutron star (PNS) dynamo scalings yields four quantitative results governing the relative contributions of inherited pre-collapse magnetic flux versus post-bounce amplification to the birth dipole ($\ell=1$) and higher multipoles ($\ell \ge 2$) of radio pulsars and magnetars:

1. **Spherical-shell convective erasure, Laplace multipole shielding, and seed-field survival threshold.**
   During homologous collapse of an iron core of radius $R_{\rm Fe}$ ($1500\text{ km}$ benchmark) to a convective PNS of radius $R_{\rm PNS}$ and cold neutron star radius $R_{\rm NS} = 12\text{ km}$ (flux compression $(R_{\rm Fe}/R_{\rm NS})^2 = 1.5625\times 10^4$), inherited fields resist turbulent shredding in the PNS convective shell ($r_i \le r \le r_o$, convective luminosity $\Phi_0$, density $\rho_c$) only above the dynamical survival threshold
   $$B_{\rm seed,surv} = \sqrt{4\pi}\,\rho_c^{1/6}\left(\frac{\Phi_0}{4\pi r_c^2}\right)^{1/3}\left(\frac{R_{\rm PNS}}{R_{\rm Fe}}\right)^2 \approx (3.0\text{--}10.9)\times 10^{11}\text{ G}$$
   across $\Phi_0 = 10^{51}\text{--}2\times 10^{52}\text{ erg s}^{-1}$ and $R_{\rm PNS} = 12\text{--}20\text{ km}$ (specifically $9.18\times 10^{11}\text{ G}$ at $R_{\rm PNS}=20\text{ km}, \Phi_0=10^{52}\text{ erg s}^{-1}$ and $3.84\times 10^{11}\text{ G}$ at $R_{\rm PNS}=12\text{ km}, \Phi_0=4\times 10^{51}\text{ erg s}^{-1}$).
   For $B_{\rm seed} < B_{\rm seed,surv}$, the exact solution of the spherical-shell mean-field poloidal induction boundary-value problem with a frozen Ledoux-stable inner core ($r \le r_i$) and exterior potential matching at $r_o$ proves that every shell multipole $\ell \ge 1$ relaxes to the steady-state potential continuation on timescale $\tau_{\rm erase}(\ell) = r_o^2 / (\eta_{\rm turb} x_{\ell,1}^2)$, where $x_{\ell,1}$ is the smallest positive root of $j_{\ell-1}(x)y_\ell(f_{\rm shell} x) - y_{\ell-1}(x)j_\ell(f_{\rm shell} x) = 0$ ($f_{\rm shell} \equiv r_i/r_o$). At $f_{\rm shell} = 0.5$, $x_{1,1} = 4.05752$, $x_{2,1} = 5.05284$, $x_{3,1} = 6.10406$, $x_{10,1} = 13.92189$, giving $\tau_{\rm erase}(\ell=1) \approx 7.1\text{--}19.7\text{ ms} \ll \tau_{\rm conv} \sim 10\text{--}30\text{ s}$. The surviving passive surface $\ell$-pole is strictly bounded above by the exact Laplace shielding transfer function
   $$T_{\rm fossil}(\ell) \equiv \frac{B_{r,\ell,\infty}(R_{\rm NS})}{B_{r,\ell}(r_i)} \le f_i^{\ell+2}, \qquad f_i \equiv \frac{r_i}{R_{\rm NS}}.$$
   Consequently, for $f_i = 0.5$:
   - Higher inherited multipoles ($\ell \ge 2$) are strongly low-pass filtered ($T_{\rm fossil} = 0.0625$ for $\ell=2$, $0.03125$ for $\ell=3$, $2.44\times 10^{-4}$ for $\ell=10$); birth multipoles $\ell \ge 2$ of both radio pulsars and magnetars are overwhelmingly post-bounce dynamo-generated unless $B_{\rm seed} \ge B_{\rm seed,surv}$.
   - Standard pre-collapse poloidal core fields ($B_r \le 10^8\text{ G}$; Heger, Woosley & Spruit 2005) yield $B_{\rm dip,fossil} \le 1.95\times 10^{11}\text{ G}$ at $f_i = 0.5$ ($1.00\times 10^{11}\text{--}3.37\times 10^{11}\text{ G}$ for $f_i \in [0.4,0.6]$), which is exceeded by **$99.55\%$** ($98.09\text{--}99.95\%$) of SNR-paired radio pulsars (Igoshev et al. 2022) and **$99.33\%$** ($97.93\text{--}99.87\%$) of isolated radio pulsars (Faucher-Giguère & Kaspi 2006). Thus post-bounce amplification is required for $>98\text{--}99.5\%$ of ordinary radio pulsars as well as magnetars.
   - Producing a classical magnetar dipole $B_{\rm dip} \ge 3\times 10^{14}\text{ G}$ from shielded inner-core flux at $f_i = 0.5$ requires $B_{\rm seed,1} \ge 1.54\times 10^{11}\text{ G}$ ($8\times$ above naive full-star flux freezing, equivalent to main-sequence surface fields $B_* \ge 28.6\text{ kG}$ even if $100\%$ of a $5\,R_\odot$ star's flux collapsed into the core, or $\ge 317.4\text{ kG}$ for a $1.5\,R_\odot$ collapsing core). Below $B_{\rm seed,surv}$, pre-collapse seed fields retain indirect branch-selection memory via viscous deep-PNS MRI onset ($B_{\rm seed} \gtrsim 1.78\times 10^8\text{--}1.78\times 10^{10}\text{ G}$; Guilet, Müller & Janka 2015), convective dynamo bistability, and subcritical Tayler–Spruit ignition.

2. **Coupled EM+GW spin-down and trapped-radiation SNR energy-injection no-go bound for millisecond dynamos.**
   For simultaneous magnetic-dipole braking (Spitkovsky 2006 force-free or vacuum) and biaxial prolate toroidal-field gravitational-wave (GW) emission (Cutler 2002; Dall'Osso, Shore & Stella 2009), $L_{\rm GW}/L_{\rm EM}$ is strictly increasing in $\sin^2\chi \in (0, 1]$ and globally maximized at orthogonal inclination $\chi = \pi/2$, yielding an exact lower bound on total electromagnetic energy released for all inclinations:
   $$E_{\rm EM,inj}(P_0, \chi) \ge E_{\rm EM,inj}^{\min} = E_{\rm eq}\ln\!\left(1 + \frac{E_{\rm rot}(P_0)}{E_{\rm eq}}\right), \qquad E_{\rm eq} = \frac{5 f_{\rm mag}(\pi/2)\,c^2 R_{\rm NS}^6}{64 G I}\frac{B_{\rm eq}^2}{\epsilon_B^2}.$$
   With normal-fluid magnetic ellipticity $\epsilon_B = \kappa_\epsilon (B_{\rm tor}/10^{15}\text{ G})^2$ ($\kappa_\epsilon = 10^{-6}$, $R_{\rm NS}=12\text{ km}$, $I=1.5\times 10^{45}\text{ g cm}^2$), $E_{\rm eq} = E_0 (B_{\rm eq}/10^{15}\text{ G})^{-2} (\eta_B/10)^{-4}$ where $\eta_B \equiv B_{\rm tor}/B_{\rm eq}$ and $E_0 = 4.188\times 10^{56}\text{ erg}$ (force-free, $f_{\rm mag}=2$) or $1.396\times 10^{56}\text{ erg}$ (vacuum, $f_{\rm mag}=2/3$). Furthermore, integrating the Arnett–Kasen–Bildsten trapped-radiation equation gives the exact closed-form SNR kinetic trapping integral $f_{\rm kin}(x) = 1 - \int_0^\infty \sqrt{\pi/2}\,x s\,\mathrm{erfcx}(x s/\sqrt{2})(1+s)^{-2}\,ds$ ($x \equiv t_p/t_{\rm diff}$), which exceeds **$94.97\%\text{--}99.81\%$** across $B_{\rm eq} \in [3\times 10^{14}, 10^{15}]\text{ G}$ and $P_0 \in [1.5, 5.0]\text{ ms}$ ($t_{\rm diff}=25\text{ days}$).
   Inverting $E_{\rm EM,inj}^{\min} \le E_{\rm SNR}$ proves that GW emission cannot prevent millisecond magnetars ($P_0 \le 2.26\text{ ms}$) from over-energizing canonical $E_{\rm SNR} = 10^{51}\text{ erg}$ remnants: keeping $E_{\rm EM,inj}^{\min} \le 10^{51}\text{ erg}$ requires $B_{\rm tor,\min} = 1.81\times 10^{17}\text{--}3.31\times 10^{17}\text{ G}$ for canonical force-free braking ($B_{\rm eq} = 3\times 10^{14}\text{--}10^{15}\text{ G}$), whose internal magnetic energy exceeds $E_{\rm rot}$ itself ($\mathcal{E}_{\rm mag}/E_{\rm rot} = 1.64\text{--}5.45$), and still requires $B_{\rm tor,\min} \ge 6.13\times 10^{16}\text{--}1.58\times 10^{17}\text{ G}$ under maximally favorable vacuum/compact assumptions ($R=10\text{ km}, I=10^{45}\text{ g cm}^2, \kappa_\epsilon=1.6\times 10^{-6}$, even if $B_p = 3\times 10^{14}\text{ G}$ is polar). At the actual toroidal ceilings of 2020–2025 3D PNS dynamo simulations ($10^{16}\text{ G}$ convective; $3\times 10^{16}\text{ G}$ Tayler–Spruit), GWs remove at most $0.0007\text{--}0.0077\%$ (at $10^{16}\text{ G}$) or $0.06\text{--}0.62\%$ (at $3\times 10^{16}\text{ G}$) of $E_{\rm rot}$ in canonical force-free spin-down.

3. **Channel-by-channel allowed spin/fallback windows and progenitor-structure dependence.**
   Because neither GWs nor optical escape hide excess spin energy above $E_{\rm SNR}$, the rotational ceiling $P_0 \ge P_{\rm SNR,\min} = \sqrt{2\pi^2 I / E_{\rm SNR}}$ ($5.44\text{ ms}$ for $10^{51}\text{ erg}$, $17.21\text{ ms}$ for RCW 103 at $10^{50}\text{ erg}$, with $I=1.5\times 10^{45}\text{ g cm}^2$; $4.44\text{ ms}$ and $14.05\text{ ms}$ for $I=10^{45}\text{ g cm}^2$) yields sharp channel windows when intersected with published dynamo limits:
   - **Early bloated convective dynamo** (Raynaud et al. 2020, $j > 4\times 10^{15}\text{ cm}^2\text{ s}^{-1} \Rightarrow P_{\rm NS} \le 2.26\text{ ms}$) and **MRI dynamo** (Reboul-Salze et al. 2021, 2022, $f_{\rm dip} = 4.3\text{--}5.0\% \Rightarrow B_{\rm rms} \ge (6.00\text{--}6.98)\times 10^{15}\text{ G}$ for $B_{\rm dip} \ge 3\times 10^{14}\text{ G}$, $P_0 \lesssim 2.5\text{ ms}$): **closed** for all Galactic magnetar SNRs ($10^{50}\text{--}2\times 10^{51}\text{ erg}$); restricted to hyper-energetic SLSN/GRB engines ($\sim 0.03\text{--}0.1\%$ of CCSNe; tight-binary tidal spin-up, Fuller & Lu 2022).
   - **Late contracted convective dynamo** (Raynaud et al. 2020, $t=5\text{ s}, j > 9\times 10^{14}\text{ cm}^2\text{ s}^{-1} \Rightarrow P_{\rm NS} \le 10.05\text{ ms}$): **closed** for RCW 103 ($10^{50}\text{ erg}$); **narrowly open** ($[5.44, 10.05]\text{ ms}$, $0.27\text{ dex}$) for $10^{51}\text{ erg}$ SNRs, but severely bottlenecked by single-star angular momentum transport ($P_0 \sim 50\text{--}200\text{ ms}$, Ma & Fuller 2019; only $3.54\%$ of Igoshev et al. 2022 radio pulsars have $P_0 < 10.05\text{ ms}$). Higher PNS mass/compactness raises $\Phi_0$, which increases saturated $B_{\rm dip} \propto (M^2 R \Phi_0)^{1/6}$ (by $1.42\times$ at $M=1.8\,M_\odot, \Phi_0=2\times 10^{52}\text{ erg s}^{-1}$) while tightening the Rossby spin threshold $j_{\rm crit} \propto (\Phi_0/M)^{1/3} R^{4/3}$ ($P_{\max}$ shrinks from $15.37\text{ ms}$ at $1.25\,M_\odot$ to $6.39\text{ ms}$ at $1.8\,M_\odot$).
   - **Fallback-spun-up Tayler–Spruit dynamo** (Barrère et al. 2022, 2023, 2025; operating on negative shear $d\Omega/dr > 0$, linearly MRI-stable, with $j_{\rm fb} \approx 1.51\times 10^{16}\text{ cm}^2\text{ s}^{-1}$): the Fuller-calibrated dipolar branch ($M_{\rm fb} \ge 1.1\times 10^{-2}\,M_\odot$, $P_{\rm fin} \le 28\text{ ms}$) has a wide **$[5.44, 28.0]\text{ ms}$ ($0.71\text{ dex}$; $M_{\rm fb} \in [1.10, 5.77]\times 10^{-2}\,M_\odot$)** window for canonical $10^{51}\text{ erg}$ SNRs and is the **only dynamo channel remaining open for RCW 103** ($[17.21, 28.0]\text{ ms}$, $0.21\text{ dex}$; $M_{\rm fb} \in [1.10, 1.82]\times 10^{-2}\,M_\odot$), while its $P < 28\text{ ms}$ reach ($16.66\%$ of the Igoshev et al. 2022 period distribution) and hemispherical/multipolar branch simultaneously match the $\ge 10\text{--}40\%$ magnetar birth fraction (Beniamini et al. 2019) and low-field magnetars (Igoshev et al. 2025).

4. **Unified four-mechanism relative-contribution map across neutron star classes.**
   Synthesizing Results 1–3 separates the progenitor $(B_{\rm seed}, \ell_{\rm seed}, P_{\rm core}, M_{\rm fb}, \Phi_0)$ space into distinct regimes specifying the relative inherited versus post-bounce contributions to both $\ell = 1$ and $\ell \ge 2$ fields for ordinary radio pulsars, classical Galactic magnetars, low-field magnetars, and SLSN/GRB millisecond magnetars (Table in `## Derivation`).

## Claim

partial result

## Which open part

This contribution addresses the quantitative regime structure, seed-field erasure/shielding thresholds, spin–energetics exclusion bounds, and relative inherited-versus-dynamo contributions asked by PC-4781 (PC-004781). It establishes exact analytical bounds for passive convective-shell multipole erasure, coupled EM+GW spin-down energy injection, and trapped-radiation kinetic conversion, and integrates published 2020–2025 calibrated PNS convective, MRI, and Tayler–Spruit dynamo thresholds into a unified progenitor regime map.

What remains open and is **not** solved here:
1. Full 3D general-relativistic neutrino-radiation MHD simulations from 3D magnetized, rotating progenitors through $t \gtrsim 30\text{ s}$ of PNS cooling, fallback, and crust solidification to determine the exact nonlinear dynamo saturation prefactors, weak-branch sub-equipartition dipole level ($E_B/E_K$ and shut-off flux $\Phi_{\rm end}$ for ordinary radio pulsars), and exact subcritical Tayler–Spruit / bistable convective switching thresholds as functions of seed field geometry.
2. Self-consistent multidimensional calculation of the Galactic fallback-mass and fallback-angular-momentum distribution $p(M_{\rm fb}, j_{\rm fb})$ across the full progenitor metallicity, binary-interaction, and compactness landscape.
3. Coupled post-birth Hall–Ohmic crustal relaxation and fallback submergence/re-emergence (relevant to CCOs and the evolution from $t \sim 30\text{ s}$ to observed pulsar ages $\gtrsim 10^3\text{ yr}$).

## Derivation

### 1. Homologous Flux Compression, Dynamical Survival Threshold, and Spherical-Shell Convective Erasure

#### 1.1 Dynamical survival boundary $B_{\rm seed,surv}$
During core collapse ($\mathrm{Rm} = v_{\rm ff} R_{\rm Fe} / \eta_{\rm micro} \gg 10^{15}$), magnetic flux conservation amplifies any pre-collapse poloidal multipole of spherical degree $\ell$ and amplitude $B_{\rm seed,\ell}$ across an iron core of radius $R_{\rm Fe}$ to
$$B_{\rm comp,\ell}(R_{\rm PNS}) = B_{\rm seed,\ell}\left(\frac{R_{\rm Fe}}{R_{\rm PNS}}\right)^2, \qquad B_{\rm fossil,naive}^{(\ell)} = B_{\rm seed,\ell}\left(\frac{R_{\rm Fe}}{R_{\rm NS}}\right)^2.$$
For canonical $R_{\rm Fe} = 1500\text{ km}$ and $R_{\rm NS} = 12\text{ km}$, $(R_{\rm Fe}/R_{\rm NS})^2 = 15625$ (and $(R_{\rm Fe}/20\text{ km})^2 = 5625$).

Inside the post-bounce PNS convective shell $r_i \le r \le r_o$ (outer boundary $r_o \approx 0.9\,R_{\rm PNS}$, thickness $D = r_o - r_i$, midpoint $r_c = (r_i+r_o)/2$, mean density $\rho_c$, convective luminosity $\Phi_0$), mixing-length balance $4\pi r_c^2 \rho_c v_c^3 = \Phi_0$ (Thompson & Duncan 1993; Raynaud et al. 2020) gives convective velocity $v_c = [\Phi_0/(4\pi r_c^2 \rho_c)]^{1/3}$ and kinetic equipartition field
$$B_{\rm eq,conv} = \sqrt{4\pi\rho_c}\,v_c = \sqrt{4\pi}\,\rho_c^{1/6}\left(\frac{\Phi_0}{4\pi r_c^2}\right)^{1/3}.$$
Inherited flux resists turbulent shredding and reconnection only if magnetic tension suppresses overturning convection ($v_A \gtrsim v_c \Leftrightarrow B_{\rm comp}(R_{\rm PNS}) \gtrsim B_{\rm eq,conv}$), defining the dynamical survival threshold
$$B_{\rm seed,surv}(\Phi_0, \rho_c, R_{\rm PNS}, R_{\rm Fe}) = B_{\rm eq,conv}\left(\frac{R_{\rm PNS}}{R_{\rm Fe}}\right)^2 = \sqrt{4\pi}\,\rho_c^{1/6}\left(\frac{\Phi_0}{4\pi r_c^2}\right)^{1/3}\left(\frac{R_{\rm PNS}}{R_{\rm Fe}}\right)^2.$$
Evaluating across published PNS convective regimes (Nagakura et al. 2020; Raynaud et al. 2020; White et al. 2022) at $R_{\rm Fe}=1500\text{ km}$ and $r_i/r_o = 0.5$:
- Early PNS ($t \sim 0.5\text{--}1\text{ s}, R_{\rm PNS}=20\text{ km}, \Phi_0=10^{52}\text{ erg s}^{-1}, \rho_c=5\times 10^{13}\text{ g cm}^{-3}$): $v_c = 2.06\times 10^8\text{ cm s}^{-1}$, $B_{\rm eq,conv} = 5.16\times 10^{15}\text{ G}$, $B_{\rm seed,surv} = 9.18\times 10^{11}\text{ G}$.
- Late PNS ($t \sim 5\text{ s}, R_{\rm PNS}=12\text{ km}, \Phi_0=4\times 10^{51}\text{ erg s}^{-1}, \rho_c=10^{14}\text{ g cm}^{-3}$): $v_c = 1.69\times 10^8\text{ cm s}^{-1}$, $B_{\rm eq,conv} = 6.00\times 10^{15}\text{ G}$, $B_{\rm seed,surv} = 3.84\times 10^{11}\text{ G}$.
- Progenitor-mass span ($9\,M_\odot, \Phi_0=10^{51}\text{ erg s}^{-1}$ to $25\,M_\odot, \Phi_0=2\times 10^{52}\text{ erg s}^{-1}$): $B_{\rm seed,surv}$ increases with PNS mass/compactness from $2.99\times 10^{11}\text{ G}$ to $1.09\times 10^{12}\text{ G}$.

This analytically explains the 3D MHD result of Varma, Müller & Schneider (2023): their strong-field non-rotating model used a twisted-torus seed peaking at $10^{12}\text{ G}$ centrally (lower shell-averaged amplitude, below $B_{\rm seed,surv}$), so post-bounce turbulence and reconnection rapidly erased initial field memory in the surface/convective layers.

#### 1.2 Exact spherical-shell turbulent induction BVP and Laplace multipole shielding
For $B_{\rm seed} < B_{\rm seed,surv}$, consider the passive mean-field poloidal magnetic field $\mathbf{B}_p = \nabla \times \nabla \times [S(r,\theta,\phi,t)\,\hat{\mathbf{r}}]$ with spherical harmonic expansion $S = \sum_{\ell,m} S_\ell(r,t) Y_{\ell m}(\theta,\phi)$ and radial component $B_{r,\ell}(r,t) = \ell(\ell+1) r^{-2} S_\ell(r,t)$. In the convective shell $r_i \le r \le r_o$ with effective isotropic turbulent diffusivity $\eta_{\rm turb} \simeq \frac{1}{3} v_c \ell_c \sim 10^{13}\text{ cm}^2\text{ s}^{-1}$, the radial induction equation is
$$\frac{\partial S_\ell}{\partial t} = \eta_{\rm turb}\left(\frac{\partial^2 S_\ell}{\partial r^2} - \frac{\ell(\ell+1)}{r^2} S_\ell\right).$$
Inside the Ledoux-stable inner core ($r \le r_i$), microscopic resistivity $\eta_{\rm micro} \ll \eta_{\rm turb}$ ($\mathrm{Rm}_{\rm core} \gg 10^{12}$) freezes the compressed flux on the $\sim 10\text{--}30\text{ s}$ PNS timescale, enforcing the inner boundary condition $S_\ell(r_i, t) = S_{\ell,0} = \text{const}$ (continuity of $B_r$). Outside $r_o$, matching continuously to a current-free exterior multipole $S_\ell(r) \propto r^{-\ell}$ enforces
$$\left.\frac{\partial S_\ell}{\partial r}\right|_{r_o} + \frac{\ell}{r_o} S_\ell(r_o, t) = 0.$$

1. **Exact steady-state solution and Laplace shielding factor:** Setting $\partial_t S_\ell = 0$ yields $S_{\ell,\infty}(r) = C_1 r^{\ell+1} + C_2 r^{-\ell}$. The outer boundary condition forces $(2\ell+1) C_1 r_o^\ell = 0 \Rightarrow C_1 = 0$, and $S_{\ell,\infty}(r_i) = S_{\ell,0}$ gives $C_2 = S_{\ell,0} r_i^\ell$. Hence
   $$S_{\ell,\infty}(r) = S_{\ell,0}\left(\frac{r_i}{r}\right)^\ell \implies B_{r,\ell,\infty}(R_{\rm NS}) = \frac{\ell(\ell+1)}{R_{\rm NS}^2} S_{\ell,0}\left(\frac{r_i}{R_{\rm NS}}\right)^\ell = B_{r,\ell}(r_i)\left(\frac{r_i}{R_{\rm NS}}\right)^{\ell+2}.$$
   If turbulent diamagnetic pumping / convective flux expulsion (Weiss 1966) additionally expels flux downward into $r < r_i$, the surface field is reduced further; thus $T_{\rm fossil}(\ell) = f_i^{\ell+2}$ ($f_i \equiv r_i/R_{\rm NS}$) is an analytical upper bound on passive inherited surface multipoles.

2. **Exact transient erasure eigenvalues:** Writing $S_\ell(r,t) = S_{\ell,\infty}(r) + \tilde{S}_\ell(r,t)$, the transient $\tilde{S}_\ell$ satisfies the homogeneous BVP $\tilde{S}_\ell(r_i, t) = 0$ and $\partial_r \tilde{S}_\ell(r_o,t) + (\ell/r_o)\tilde{S}_\ell(r_o,t) = 0$. Separating $\tilde{S}_\ell(r,t) = \sum_{n=1}^\infty a_{\ell,n} e^{-\eta_{\rm turb} k_{\ell,n}^2 t} \phi_{\ell,n}(r)$ gives $\phi_{\ell,n}(r) = r[j_\ell(k_{\ell,n} r)y_\ell(k_{\ell,n} r_i) - y_\ell(k_{\ell,n} r)j_\ell(k_{\ell,n} r_i)]$, which vanishes identically at $r_i$. Using the exact spherical Bessel recurrence $x z_\ell'(x) + (\ell+1)z_\ell(x) = x z_{\ell-1}(x)$, the outer boundary condition $[r z_\ell(kr)]' + (\ell/r)[r z_\ell(kr)] = kr z_{\ell-1}(kr)$ reduces identically to the secular equation
   $$j_{\ell-1}(x)\, y_\ell(f_{\rm shell} x) - y_{\ell-1}(x)\, j_\ell(f_{\rm shell} x) = 0, \qquad x \equiv k r_o, \quad f_{\rm shell} \equiv \frac{r_i}{r_o}.$$
   The slowest relaxation time is $\tau_{\rm erase}(\ell) = r_o^2 / (\eta_{\rm turb} x_{\ell,1}^2)$. Numerical root-finding (verified against a $250$-point finite-difference PDE discretization to $2.03\times 10^{-6}$ relative error) yields $x_{1,1} = 3.62438, 4.05752, 4.76773$ for $f_{\rm shell} = 0.4, 0.5, 0.6$, rising monotonically with $\ell$ ($x_{10,1} = 13.92189$ at $f_{\rm shell}=0.5$). With $\ell_c = 0.3 D$ ($\eta_{\rm turb} = (0.74\text{--}1.93)\times 10^{13}\text{ cm}^2\text{ s}^{-1}$) or benchmark $\eta_{\rm turb} = 10^{13}\text{ cm}^2\text{ s}^{-1}$, $\tau_{\rm erase}(\ell=1) = 7.1\text{--}19.7\text{ ms} \ll \tau_{\rm conv} \sim 10\text{--}30\text{ s}$ (remaining $< 0.2\text{ s}$ even if $\eta_{\rm turb}$ were an order of magnitude smaller, matching the few-hundred-millisecond memory loss seen by Varma, Müller & Schneider 2023).

#### 1.3 Quantitative population shortfalls and indirect branch-selection gates
- **Ordinary radio pulsars:** Pre-collapse iron cores evolved with magnetic torques have poloidal fields $B_r \lesssim 10^8\text{ G}$ (Heger, Woosley & Spruit 2005). With $(R_{\rm Fe}/R_{\rm NS})^2 = 15625$ and inner-core shielding $f_i^3$, the maximum passive inherited dipole is $1.00\times 10^{11}\text{ G}$ ($f_i=0.4$), $1.95\times 10^{11}\text{ G}$ ($f_i=0.5$), or $3.37\times 10^{11}\text{ G}$ ($f_i=0.6$). Integrating above these ceilings against the Igoshev et al. (2022) birth distribution ($\log_{10}(B_0/\mathrm{G}) \sim \mathcal{N}(12.44, 0.44^2)$) and Faucher-Giguère & Kaspi (2006) ($\mathcal{N}(12.65, 0.55^2)$) shows that **$99.55\%$** ($98.09\text{--}99.95\%$) and **$99.33\%$** ($97.93\text{--}99.87\%$) of radio pulsars exceed standard inherited fossil flux. Even without shielding ($f_i=1$, $1.56\times 10^{12}\text{ G}$), $71.21\%$ (Igoshev et al. 2022) and $79.66\%$ (Faucher-Giguère & Kaspi 2006) still exceed $B_r = 10^8\text{ G}$ compression.
- **Classical magnetars:** Reaching $B_{\rm dip} \ge 3\times 10^{14}\text{ G}$ (Beniamini et al. 2019) from shielded inner-core flux at $f_i=0.5$ requires $B_{\rm seed,1} \ge 1.54\times 10^{11}\text{ G}$ ($\Phi_{\rm Fe} = \pi R_{\rm Fe}^2 B_{\rm seed,1} \ge 1.09\times 10^{28}\text{ G cm}^2$). Even if $100\%$ of the entire surface flux of a $5\,R_\odot$ OB star collapsed into the core, this demands $B_* \ge 28.6\text{ kG}$ (or $\ge 317.4\text{ kG}$ if only the inner $1.5\,R_\odot$ collapsing Lagrangian core contributes)—far exceeding the typical $0.3\text{--}10\text{ kG}$ dipoles of the $\sim 7\%$ MiMeS magnetic OB stars (Grunhut et al. 2017) and sharply reinforcing Makarenko, Igoshev & Kholtygin (2021).
- **Indirect branch-selection gates ($B_{\rm seed} < B_{\rm seed,surv}$):** Pre-collapse seed fields still influence birth fields indirectly through: (i) the deep-PNS neutrino-viscosity MRI threshold $B_{\rm comp} \gtrsim 10^{12}\text{--}10^{14}\text{ G}$ (Guilet, Müller & Janka 2015), translating at $R_{\rm PNS}=20\text{ km}$ ($(R_{\rm Fe}/R_{\rm PNS})^2=5625$) to $B_{\rm seed} \gtrsim 1.78\times 10^8\text{--}1.78\times 10^{10}\text{ G}$; (ii) hysteresis branch selection in the bistable convective dynamo (Gastine, Duarte & Wicht 2012; Raynaud et al. 2020), where finite seed fields comparable to convective equipartition tip intermediate-$\mathrm{Ro}$ cores onto the strong dipolar branch; and (iii) subcritical ignition of the Tayler–Spruit dynamo (Barrère et al. 2023, 2025).

---

### 2. Coupled EM+GW Spin-Down and Trapped-Radiation SNR Energy-Injection Bounds

#### 2.1 Inclination-angle monotonicity lemma and closed-form EM energy lower bound
Consider a newborn neutron star with moment of inertia $I$, radius $R_{\rm NS}$, initial spin $\Omega_0 = 2\pi/P_0$, equatorial dipole field $B_{\rm eq}$ ($\mu = B_{\rm eq} R_{\rm NS}^3$), and biaxial prolate toroidal-field ellipticity $\epsilon_B = \kappa_\epsilon (B_{\rm tor}/10^{15}\text{ G})^2$ (Cutler 2002; Lander & Jones 2009 confirm perturbative $\epsilon_B \propto B_{\rm tor}^2$ to $\sim 10\%$ up to $10^{17}\text{ G}$; during minutes-to-hours spin-down, $T \gtrsim 10^{10}\text{ K} > T_{cp}$ so protons are normal fluid). The electromagnetic dipole and gravitational-wave luminosities at inclination angle $\chi \in (0, \pi/2]$ are (Spitkovsky 2006; Dall'Osso, Shore & Stella 2009):
$$L_{\rm EM}(\Omega, \chi) = \frac{f_{\rm mag}(\chi)\,B_{\rm eq}^2 R_{\rm NS}^6}{c^3}\,\Omega^4, \qquad L_{\rm GW}(\Omega, \chi) = \frac{2 G}{5 c^5}\,I^2 \epsilon_B^2 \Omega^6 \sin^2\chi\,(1 + 15\sin^2\chi),$$
where $f_{\rm mag}(\chi) = 1 + \sin^2\chi$ (force-free magnetosphere) or $\frac{2}{3}\sin^2\chi$ (vacuum dipole). Setting $u = \sin^2\chi \in (0,1]$, the ratio $L_{\rm GW}/L_{\rm EM}$ is proportional to $g_{\rm FF}(u) = u(1+15u)/(1+u)$ (force-free) or $g_{\rm vac}(u) = 1+15u$ (vacuum). Since
$$\frac{dg_{\rm FF}}{du} = \frac{1 + 30u + 15u^2}{(1+u)^2} > 0, \qquad \frac{dg_{\rm vac}}{du} = 15 > 0 \qquad \forall u \in (0,1],$$
$L_{\rm GW}/L_{\rm EM}$ attains its strict global maximum at $\chi = \pi/2$ (where $L_{\rm GW} = \frac{32 G}{5 c^5} I^2 \epsilon_B^2 \Omega^6$ and $f_{\rm mag}(\pi/2) = 2$ force-free or $2/3$ vacuum).

Integrating the coupled spin-down ODE $I\Omega\dot{\Omega} = -(A_{\rm EM}\Omega^4 + A_{\rm GW}\Omega^6)$ from $\Omega_0$ to $0$ yields the exact total electromagnetic energy released, bounded strictly below by the $\chi = \pi/2$ integral:
$$E_{\rm EM,inj}(\Omega_0, \chi) = \int_0^{\Omega_0}\frac{I\Omega\,d\Omega}{1 + (A_{\rm GW}/A_{\rm EM})\Omega^2} \ge E_{\rm EM,inj}^{\min} = E_{\rm eq}\ln\!\left(1 + \frac{E_{\rm rot}(\Omega_0)}{E_{\rm eq}}\right),$$
where $E_{\rm rot}(\Omega_0) = \frac{1}{2} I \Omega_0^2$ and the GW–EM crossover energy at $\chi = \pi/2$ is
$$E_{\rm eq} \equiv \frac{1}{2} I \frac{A_{\rm EM}(\pi/2)}{A_{\rm GW}(\pi/2)} = \frac{5 f_{\rm mag}(\pi/2)\,c^2 R_{\rm NS}^6}{64 G I}\frac{B_{\rm eq}^2}{\epsilon_B^2} = E_0\left(\frac{B_{\rm eq}}{10^{15}\text{ G}}\right)^{-2}\left(\frac{\eta_B}{10}\right)^{-4}, \qquad \eta_B \equiv \frac{B_{\rm tor}}{B_{\rm eq}}.$$
At $R_{\rm NS} = 12\text{ km}$, $I = 1.5\times 10^{45}\text{ g cm}^2$, and $\kappa_\epsilon = 10^{-6}$, $E_0 = 4.188\times 10^{56}\text{ erg}$ (force-free) and $E_0 = 1.396\times 10^{56}\text{ erg}$ (vacuum).

#### 2.2 Exact Arnett–Kasen–Bildsten SNR kinetic trapping fraction
To verify that $E_{\rm EM,inj}$ accelerates the supernova remnant rather than escaping radiatively, consider the trapped-radiation energy balance in homologously expanding ejecta of diffusion time $t_{\rm diff} = \sqrt{3\kappa M_{\rm ej}/(4\pi c v_{\rm ej})}$ (Kasen & Bildsten 2010):
$$\frac{dE_{\rm int}}{dt} = L_{\rm EM}(t) - \frac{E_{\rm int}}{t} - \frac{t}{t_{\rm diff}^2} E_{\rm int},$$
where $\dot{E}_{\rm kin,inj} = E_{\rm int}/t$ is $P\,dV$ acceleration of the SNR and $L_{\rm rad}(t) = (t/t_{\rm diff}^2)E_{\rm int}$ escapes as light. Multiplying by the integrating factor $t e^{t^2/(2 t_{\rm diff}^2)}$, solving for $E_{\rm int}(t)$, and integrating $L_{\rm rad}(t)$ over $t \in [0,\infty)$ by Fubini's theorem yields the exact radiated energy for any $L_{\rm EM}(t)$:
$$E_{\rm rad} = \int_0^\infty L_{\rm EM}(t')\,\sqrt{\frac{\pi}{2}}\,\frac{t'}{t_{\rm diff}}\,\mathrm{erfcx}\!\left(\frac{t'}{\sqrt{2}\,t_{\rm diff}}\right)\,dt'.$$
For dipole braking $L_{\rm EM}(t) = (E_{\rm rot}/t_p)(1 + t/t_p)^{-2}$ with spin-down timescale $t_p = E_{\rm rot}/L_{\rm EM}(\Omega_0)$ and dimensionless ratio $x \equiv t_p/t_{\rm diff}$, the exact fraction converted into SNR kinetic energy is
$$f_{\rm kin}(x) = 1 - \int_0^\infty \frac{\sqrt{\pi/2}\,x s\,\mathrm{erfcx}(x s/\sqrt{2})}{(1+s)^2}\,ds.$$
For canonical ejecta ($t_{\rm diff} = 25\text{ days} = 2.16\times 10^6\text{ s}$) and force-free braking ($R_{\rm NS}=12\text{ km}, I=1.5\times 10^{45}\text{ g cm}^2$), classical magnetar births ($B_{\rm eq} \in [3\times 10^{14}, 10^{15}]\text{ G}, P_0 \in [1.5, 5.0]\text{ ms}$) have $t_p \in [4.39\times 10^2, 2.38\times 10^4]\text{ s}$, giving $x \in [2.03\times 10^{-4}, 1.10\times 10^{-2}]$ and **$f_{\rm kin} = 94.97\%\text{--}99.81\%$**. (Conversely, weaker dipoles $B_{\rm eq} \sim 5\times 10^{13}\text{ G}$ at $P_0 = 2\text{ ms}$ radiate $16.71\%$ as an SLSN—matching the ultra-rare $\sim 0.03\%$ SLSN/CCSN fraction of Frohmaier et al. 2021.) Early neutrino-driven magnetocentrifugal winds likewise deposit spin energy directly into the ejecta (Thompson, Chang & Quataert 2004), and strong magnetic fields damp $r$-mode GW instabilities (Rezzolla, Lamb & Shapiro 2000).

#### 2.3 GW-escape no-go bound against calibrated 2020–2025 PNS dynamos
Solving $E_{\rm eq}\ln(1 + E_{\rm rot}/E_{\rm eq}) = E_{\rm SNR}$ numerically yields the unique minimum toroidal field $B_{\rm tor,\min}(P_0, B_{\rm eq}, E_{\rm SNR})$ and its internal magnetic energy $\mathcal{E}_{\rm mag} = \frac{1}{6} B_{\rm tor,\min}^2 R_{\rm NS}^3$:

| Convention | $P_0$ [ms] | $B_{\rm eq}$ [G] | $E_{\rm SNR}$ [erg] | $B_{\rm tor,\min}$ [G] | $\mathcal{E}_{\rm mag}/E_{\rm rot}$ | Max $f_{\rm GW}(10^{16}\text{ G})$ | Max $f_{\rm GW}(3\times 10^{16}\text{ G})$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Canonical FF ($R=12\text{ km}, I=1.5\times 10^{45}, \kappa_\epsilon=10^{-6}$) | $2.26$ | $1.5\times 10^{14}$ | $10^{51}$ | $1.28\times 10^{17}$ | $0.82$ | $0.0307\%$ | $2.41\%$ |
| Canonical FF | $2.26$ | $3.0\times 10^{14}$ | $10^{51}$ | $1.81\times 10^{17}$ | $1.64$ | $0.0077\%$ | $0.62\%$ |
| Canonical FF | $2.26$ | $5.0\times 10^{14}$ | $10^{51}$ | $2.34\times 10^{17}$ | $2.73$ | $0.0028\%$ | $0.22\%$ |
| Canonical FF | $2.26$ | $1.0\times 10^{15}$ | $10^{51}$ | $3.31\times 10^{17}$ | $5.45$ | $0.0007\%$ | $0.06\%$ |
| Canonical FF | $2.00$ | $3.0\times 10^{14}$ | $10^{51}$ | $1.86\times 10^{17}$ | $1.35$ | $0.0098\%$ | $0.79\%$ |
| Canonical FF (RCW 103) | $5.00$ | $3.0\times 10^{14}$ | $10^{50}$ | $3.47\times 10^{17}$ | $29.25$ | $0.0016\%$ | $0.13\%$ |
| Favorable Vac ($R=10\text{ km}, I=1.0\times 10^{45}, \kappa_\epsilon=1.6\times 10^{-6}$) | $2.26$ | $1.5\times 10^{14}$ | $10^{51}$ | $6.13\times 10^{16}$ | $0.16$ | $0.3116\%$ | $19.11\%$ |
| Favorable Vac | $2.26$ | $3.0\times 10^{14}$ | $10^{51}$ | $8.66\times 10^{16}$ | $0.32$ | $0.0782\%$ | $5.85\%$ |
| Favorable Vac | $2.26$ | $1.0\times 10^{15}$ | $10^{51}$ | $1.58\times 10^{17}$ | $1.08$ | $0.0070\%$ | $0.57\%$ |
| Favorable Vac (RCW 103) | $5.00$ | $3.0\times 10^{14}$ | $10^{50}$ | $1.69\times 10^{17}$ | $6.02$ | $0.0160\%$ | $1.27\%$ |

Even under maximally favorable vacuum/compact assumptions and interpreting $3\times 10^{14}\text{ G}$ as a polar field ($B_{\rm eq} = 1.5\times 10^{14}\text{ G}$), GW escape requires $B_{\rm tor,\min} \ge 6.13\times 10^{16}\text{ G}$—exceeding the $10^{16}\text{ G}$ convective-dynamo ceiling (Raynaud et al. 2020) by $>6\times$ and the $3\times 10^{16}\text{ G}$ Tayler–Spruit ceiling (Barrère et al. 2022, 2025) by $>2\times$. Under canonical force-free braking and standard equatorial dipoles ($B_{\rm eq} \ge 3\times 10^{14}\text{ G}$), $\mathcal{E}_{\rm mag}(B_{\rm tor,\min}) > E_{\rm rot}$ violates energy conservation for any rotation-powered dynamo.

---

### 3. Unified Four-Mechanism Regime Windows, Core-Structure Dependence, and Relative Contributions

#### 3.1 Channel-by-channel allowed spin and fallback windows
With GW and radiative escape ruled out for classical magnetar parameters, $E_{\rm rot}(P_0) \le E_{\rm SNR}$ enforces $P_0 \ge P_{\rm SNR,\min} = \sqrt{2\pi^2 I/E_{\rm SNR}}$: $17.21\text{ ms}$ ($14.05\text{ ms}$ for $I=10^{45}$) for RCW 103 ($10^{50}\text{ erg}$; Zhou et al. 2019), $5.44\text{ ms}$ ($4.44\text{ ms}$) for Kes 73 / CTB 109 ($10^{51}\text{ erg}$; Vink & Kuiper 2006), and $3.85\text{ ms}$ ($3.14\text{ ms}$) for the N49 upper bound ($2\times 10^{51}\text{ erg}$; Zhou et al. 2019). Intersecting with calibrated 2020–2025 dynamo upper period bounds:

- **Early bloated convective dynamo** (Raynaud et al. 2020: $j > 4\times 10^{15}\text{ cm}^2\text{ s}^{-1}$ at $R=20\text{ km}, P\approx 6\text{ ms}$): conserving $j = \Omega R^2$ to $R_{\rm NS} = 12\text{ km}$ gives $P_{\rm NS} \le 2\pi R_{\rm NS}^2/j = 2.26\text{ ms}$ (or $\sim 2.5\text{--}2.6\text{ ms}$ allowing $10\text{--}15\%$ neutrino angular momentum loss). **Closed** for all Galactic magnetar SNRs ($2.26 < 3.14\text{--}17.21\text{ ms}$).
- **MRI $\alpha\Omega$ dynamo** (Reboul-Salze et al. 2021, 2022: non-dominant equatorial dipole $f_{\rm dip} = B_{\rm dip}/B_{\rm rms} = 4.3\text{--}5.0\%$): achieving $B_{\rm dip} \ge 3\times 10^{14}\text{ G}$ requires $B_{\rm rms} \ge (6.00\text{--}6.98)\times 10^{15}\text{ G}$ (cf. $B_{\rm rms} \gtrsim 2\times 10^{15}\text{ G}$ at $P \sim 1.5\text{--}2\text{ ms}$), restricting MRI-generated classical magnetars to $P_0 \lesssim 2.5\text{ ms}$. **Closed** for Galactic magnetar SNRs; operates only on negative angular-velocity gradients ($d\Omega/dr < 0$, linearly stable under fallback spin-up).
- **Late contracted convective dynamo** (Raynaud et al. 2020: $t=5\text{ s}, R=12\text{ km}, \Phi_0=4\times 10^{51}\text{ erg s}^{-1}, j > 9\times 10^{14}\text{ cm}^2\text{ s}^{-1} \Rightarrow P_{\rm NS} \le 10.05\text{ ms}$): **closed** for RCW 103; **narrowly open** ($[5.44, 10.05]\text{ ms}$, $0.27\text{ dex}$) for $10^{51}\text{ erg}$ SNRs. Anchoring the Rossby threshold $j_{\rm crit} \propto v_c R \propto (\Phi_0/M)^{1/3} R^{4/3}$ and strong-branch flux scaling $R^2 B_{\rm dip} \propto (M^2 R \Phi_0)^{1/6} j^{1/2}$ (Raynaud et al. 2020) to $M=1.4\,M_\odot, \Phi_0=4\times 10^{51}\text{ erg s}^{-1}$ reveals a competing core-structure effect: increasing PNS mass/compactness from $(1.25\,M_\odot, 10^{51}\text{ erg s}^{-1})$ to $(1.80\,M_\odot, 2\times 10^{52}\text{ erg s}^{-1})$ boosts fixed-$j$ dipole strength by $1.86\times$ ($0.764 \to 1.422$, consistent with White et al. 2022) while tightening $j_{\rm crit}$ from $5.89\times 10^{14}$ to $1.42\times 10^{15}\text{ cm}^2\text{ s}^{-1}$, shrinking $P_{\max}$ from $15.37\text{ ms}$ to $6.39\text{ ms}$ (leaving only a $0.07\text{ dex}$ canonical-SNR window at high mass).
- **Fallback-spun-up Tayler–Spruit dynamo** (Barrère et al. 2022, 2023, 2025; Janka, Wongwathanarat & Kramer 2022): fallback accretion with $J_{\rm fb} = M_{\rm fb} j_{\rm fb}$ onto a slowly rotating core ($d\Omega/dr > 0$, linearly MRI-stable) implies $j_{\rm fb} = I\Omega_{\rm fin}/M_{\rm fb} = 1.54\times 10^{16}\text{ cm}^2\text{ s}^{-1}$ (Fuller threshold: $1.1\times 10^{-2}\,M_\odot \to 28\text{ ms}$) and $1.48\times 10^{16}\text{ cm}^2\text{ s}^{-1}$ (Spruit threshold: $4.0\times 10^{-2}\,M_\odot \to 8\text{ ms}$), consistent with Janka, Wongwathanarat & Kramer (2022) ($10^{16}\text{--}10^{17}\text{ cm}^2\text{ s}^{-1}$). The Fuller-calibrated dipolar branch has an open window of **$[5.44, 28.0]\text{ ms}$ ($0.71\text{ dex}$; $M_{\rm fb} \in [1.10, 5.77]\times 10^{-2}\,M_\odot$)** for $10^{51}\text{ erg}$ SNRs and is the **only open dynamo channel for RCW 103** (**$[17.21, 28.0]\text{ ms}$, $0.21\text{ dex}$; $M_{\rm fb} \in [1.10, 1.82]\times 10^{-2}\,M_\odot$**), matching Zhou et al. (2019)'s independent X-ray evidence for fallback in RCW 103. Moreover, in the Igoshev et al. (2022) birth-period distribution, only $3.54\%$ of NSs lie below $10.05\text{ ms}$ (and $1.04\%$ below $5.44\text{ ms}$), whereas $16.66\%$ lie below $28.0\text{ ms}$—compatible with the $12\text{--}100\%$ ($1\sigma$, conservative $\ge 10\%$) magnetar birth fraction of Beniamini et al. (2019).

#### 3.2 Relative inherited vs. post-bounce contribution matrix
| Remnant Class | Progenitor Regime $(B_{\rm seed}, P_{\rm core}, M_{\rm fb})$ | Birth Dipole ($\ell=1$) Origin | Birth Multipoles ($\ell\ge 2$) & Internal $B_\phi$ |
|---|---|---|---|
| **Ordinary radio pulsars** ($B_0 \sim 10^{11.5\text{--}13.2}\text{ G}$, $P_0 \sim 30\text{--}300\text{ ms}$) | $B_{\rm seed} \ll B_{\rm seed,surv}$, slow core ($\mathrm{Ro} > 0.2$), low fallback ($M_{\rm fb} < 1.1\times 10^{-2}\,M_\odot$) | **Post-bounce weak/multipolar convective dynamo** dominates for $>98\text{--}99.5\%$ of pulsars; standard inherited flux contributes $\le 0.07\text{--}7\%$ of median $B_0$ (shielded fossil comparable only in the rare $\sim 7\%$ magnetic OB-star tail with $B_{\rm seed,1} \sim 10^9\text{--}10^{10}\text{ G}$) | Overwhelmingly **post-bounce convective dynamo** ($B_{\ell\ge 2} \gg B_{\rm dip}$); inherited $\ell \ge 2$ suppressed by $T_{\rm fossil}(\ell) \le f_i^{\ell+2}$ |
| **Classical Galactic magnetars** ($B_0 \sim 3\times 10^{14}\text{--}10^{15}\text{ G}$, $E_{\rm SNR} \sim 10^{50}\text{--}2\times 10^{51}\text{ erg}$, $f_{\rm mag} \gtrsim 10\text{--}40\%$) | Slowly rotating single stars ($P_{\rm core} \sim 50\text{--}200\text{ ms}$) + fallback $M_{\rm fb} \in [1.1, 5.8]\times 10^{-2}\,M_\odot$ (primary); subdominant late convective ($P_0 \in [5.4, 10.1]\text{ ms}$, $10^{51}\text{ erg}$ only) & rare mergers ($B_{\rm seed,1} \ge 1.5\times 10^{11}\text{--}10^{12}\text{ G}$) | **Post-bounce fallback Tayler–Spruit dynamo** (Fuller-calibrated dipolar branch, $P_{\rm fin} \in [5.4, 28]\text{ ms}$; sole open dynamo for RCW 103); direct fossil flux contributes $<1\%$ typically (acts mainly as subcritical ignition gate) | **Post-bounce Tayler–Spruit toroidal/multipolar field** ($B_\phi / B_{\rm dip} \sim 10\text{--}100$, up to $3\times 10^{16}\text{ G}$) |
| **Low-field magnetars** ($B_{\rm dip} \lesssim 10^{13}\text{ G}$, internal $B_\phi \sim 10^{15}\text{ G}$) | Fallback-spun slowly rotating cores landing on hemispherical/multipolar TS branch (Igoshev et al. 2025), or moderate-rotation MRI ($d\Omega/dr < 0$, $P_0 \sim 5\text{--}20\text{ ms}$) | **Post-bounce non-dipolar TS / MRI dynamo** ($\sim 100\%$) | **Post-bounce TS / MRI small-scale & toroidal fields** ($10\text{--}100\times B_{\rm dip}$) |
| **SLSN / GRB millisecond magnetars** ($E_{\rm SNR} \gtrsim 3\times 10^{51}\text{--}10^{52}\text{ erg}$, rate $\sim 0.03\text{--}0.1\%$ of CCSNe) | Rare tidally spun-up massive He stars in tight binaries ($P_{\rm orb} \lesssim 1\text{ day} \to P_0 \lesssim 5\text{ ms}$; Fuller & Lu 2022) | **Early strong-branch convective dynamo** ($j > 4\times 10^{15}\text{ cm}^2\text{ s}^{-1}$, $P_{\rm NS} \lesssim 2.3\text{ ms}$) dominates $\ell=1$; fossil flux erased unless $B_{\rm seed} \ge B_{\rm seed,surv}$ (but $B_{\rm seed} \gtrsim 1.8\times 10^8\text{--}1.8\times 10^{10}\text{ G}$ gates deep viscous MRI) | **Strong-branch convective toroidal ($B_{\rm tor} \le 10^{16}\text{ G}$) + MRI equatorial small-scale multipoles** ($B_{\rm rms} \gtrsim 2\text{--}7\times 10^{15}\text{ G}$, $f_{\rm dip} = 4.3\text{--}5.0\%$) |

## Verification

The self-contained script `submission/PC-004781/verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; no network; runtime $3.24\text{ s}$ with `python3 -W error`) independently checks:
1. Spherical Bessel outer-BC recurrence identity ($< 10^{-13}$ relative error) and $250$-point finite-difference PDE discretization of the spherical-shell turbulent induction BVP (steady-state agreement $1.09\times 10^{-5}$, lowest eigenvalue agreement $2.03\times 10^{-6}$ for $\ell=1,2,3,5$).
2. All dynamical survival thresholds $B_{\rm seed,surv}$, erasure timescales $\tau_{\rm erase}$, radio pulsar / magnetar fossil shortfalls, and viscous MRI seed-field gates.
3. Inclination-angle monotonicity of $L_{\rm GW}/L_{\rm EM}$ and agreement of the closed-form $E_{\rm EM,inj}^{\min}$ formula against numerical quadrature ($1.19\times 10^{-16}$ relative error) and dimensionless time-domain `Radau` ODE integration ($1.37\times 10^{-13}$ relative error).
4. Agreement of the Arnett–Kasen–Bildsten kinetic trapping integral $f_{\rm kin}(x)$ against log-time `Radau` ODE integration ($8.32\times 10^{-9}$ maximum error across $x \in \{0.01, 0.05, 0.2\}$).
5. All GW-escape no-go bounds $B_{\rm tor,\min}$, energy ratios $\mathcal{E}_{\rm mag}/E_{\rm rot}$, channel-by-channel spin/fallback windows, birth-period cumulative fractions, and core-structure scalings, asserting every headline claim.

Actual output of `python3 -W error /workspace/submission/PC-004781/verify.py` (exit code 0):

```text
=============================================================================
PC-004781 VERIFICATION SUITE
=============================================================================
[PASS] Spherical-shell BVP verified (max FD steady-state err=1.09e-05, eig err=2.03e-06)

1. Spherical-Shell Eigenvalues x_{l,1} = k_{l,1} r_o and Laplace Shielding T_fossil(l) = f_i^(l+2):
ell |    x(0.4) |    x(0.5) |    x(0.6) |     T(0.4) |     T(0.5) |     T(0.6)
  1 |   3.62438 |   4.05752 |   4.76773 | 6.4000e-02 | 1.2500e-01 | 2.1600e-01
  2 |   4.72184 |   5.05284 |   5.67064 | 2.5600e-02 | 6.2500e-02 | 1.2960e-01
  3 |   5.86792 |   6.10406 |   6.62376 | 1.0240e-02 | 3.1250e-02 | 7.7760e-02
  4 |   7.03357 |   7.19213 |   7.61651 | 4.0960e-03 | 1.5625e-02 | 4.6656e-02
  5 |   8.20160 |   8.30251 |   8.63984 | 1.6384e-03 | 7.8125e-03 | 2.7994e-02
 10 |  13.91597 |  13.92189 |  13.99843 | 1.6777e-05 | 2.4414e-04 | 2.1768e-03

2. Dynamical Fossil-Survival Threshold B_seed,surv and Erasure Timescale tau_erase(ell=1):
  Early PNS  (t~0.5-1s, R=20km, Phi0=1e52, rho=5e13)
    v_c=2.06e8 cm/s | B_eq,conv=5.16e+15 G | B_seed,surv=9.18e+11 G | eta_turb=1.85e+13 cm^2/s | tau_erase=10.6 ms (eta=1e13: 19.7 ms)
  Mid PNS    (t~2s,     R=15km, Phi0=6e51, rho=8e13)
    v_c=1.80e8 cm/s | B_eq,conv=5.70e+15 G | B_seed,surv=5.70e+11 G | eta_turb=1.21e+13 cm^2/s | tau_erase=9.1 ms (eta=1e13: 11.1 ms)
  Late PNS   (t~5s,     R=12km, Phi0=4e51, rho=1e14)
    v_c=1.69e8 cm/s | B_eq,conv=6.00e+15 G | B_seed,surv=3.84e+11 G | eta_turb=9.14e+12 cm^2/s | tau_erase=7.8 ms (eta=1e13: 7.1 ms)
  Low-M PNS  (9 Msun,   R=15km, Phi0=1e51, rho=6e13)
    v_c=1.09e8 cm/s | B_eq,conv=2.99e+15 G | B_seed,surv=2.99e+11 G | eta_turb=7.36e+12 cm^2/s | tau_erase=15.1 ms (eta=1e13: 11.1 ms)
  High-M PNS (25 Msun,  R=18km, Phi0=2e52, rho=8e13)
    v_c=2.38e8 cm/s | B_eq,conv=7.55e+15 G | B_seed,surv=1.09e+12 G | eta_turb=1.93e+13 cm^2/s | tau_erase=8.3 ms (eta=1e13: 15.9 ms)

3. Radio Pulsar & Magnetar Fossil-Flux Shortfalls (R_Fe=1500 km -> R_NS=12 km):
  f_i=0.4: B_dip(B_r=1e8G)=1.00e+11 G | Exceeds fossil: 99.95% (I22), 99.87% (FK06) | 3e14G mag req B_seed=3.00e+11 G (MS B*>=55.8 kG full / 619.8 kG core)
  f_i=0.5: B_dip(B_r=1e8G)=1.95e+11 G | Exceeds fossil: 99.55% (I22), 99.33% (FK06) | 3e14G mag req B_seed=1.54e+11 G (MS B*>=28.6 kG full / 317.4 kG core)
  f_i=0.6: B_dip(B_r=1e8G)=3.37e+11 G | Exceeds fossil: 98.09% (I22), 97.93% (FK06) | 3e14G mag req B_seed=8.89e+10 G (MS B*>=16.5 kG full / 183.7 kG core)
  f_i=1.0: B_dip(B_r=1e8G)=1.56e+12 G | Exceeds fossil: 71.21% (I22), 79.66% (FK06) | 3e14G mag req B_seed=1.92e+10 G (MS B*>=3.6 kG full / 39.7 kG core)
  Viscous MRI seed-field gate (R_PNS=20km, comp=5625): B_comp=1e12..1e14 G => B_seed=1.78e+08..1.78e+10 G

[PASS] Coupled EM+GW spin-down theorem verified (quad err=1.19e-16, ODE err=1.37e-13)
[PASS] Arnett-Kasen-Bildsten trapping integral verified vs ODE (max err=8.32e-09)

4. GW-EM Crossover Prefactor E_0 at B_eq=1e15 G, B_tor=1e16 G (R=12km, I=1.5e45, kappa_eps=1e-6):
  Force-free Spitkovsky (f_mag=2): E_0 = 4.188e+56 erg
  Vacuum dipole (f_mag=2/3):       E_0 = 1.396e+56 erg

5. Arnett-Kasen-Bildsten Kinetic Trapping f_kin (t_diff = 25 days = 2.16e6 s, force-free f_mag=2):
  P0=1.500 ms, B_eq=3.0e+14 G: t_p=2.14e+03 s, x=9.920e-04 => f_kin= 99.26%, f_rad= 0.74%, E_kin,inj=1.31e+52 erg
  P0=2.262 ms, B_eq=3.0e+14 G: t_p=4.87e+03 s, x=2.256e-03 => f_kin= 98.54%, f_rad= 1.46%, E_kin,inj=5.70e+51 erg
  P0=2.262 ms, B_eq=5.0e+14 G: t_p=1.75e+03 s, x=8.122e-04 => f_kin= 99.37%, f_rad= 0.63%, E_kin,inj=5.75e+51 erg
  P0=2.262 ms, B_eq=1.0e+15 G: t_p=4.39e+02 s, x=2.030e-04 => f_kin= 99.81%, f_rad= 0.19%, E_kin,inj=5.78e+51 erg
  P0=5.000 ms, B_eq=3.0e+14 G: t_p=2.38e+04 s, x=1.102e-02 => f_kin= 94.97%, f_rad= 5.03%, E_kin,inj=1.12e+51 erg
  P0=5.000 ms, B_eq=1.0e+15 G: t_p=2.14e+03 s, x=9.920e-04 => f_kin= 99.26%, f_rad= 0.74%, E_kin,inj=1.18e+51 erg
  P0=2.000 ms, B_eq=5.0e+13 G: t_p=1.37e+05 s, x=6.349e-02 => f_kin= 83.29%, f_rad=16.71%, E_kin,inj=6.17e+51 erg

6. GW-Escape No-Go Bounds B_tor,min and Energy-Conservation Ratio E_mag(B_tor,min) / E_rot:

  [Canonical FF (R=12km, I=1.5e45, ke=1.0e-6)]
    P0= 2.26ms, B_eq=1.5e+14, E_SNR=1e+51: B_tor,min=1.28e+17 G (E_mag/E_rot= 0.82) | max f_GW(1e16G)=0.0307%, max f_GW(3e16G)= 2.41%
    P0= 2.26ms, B_eq=3.0e+14, E_SNR=1e+51: B_tor,min=1.81e+17 G (E_mag/E_rot= 1.64) | max f_GW(1e16G)=0.0077%, max f_GW(3e16G)= 0.62%
    P0= 2.26ms, B_eq=5.0e+14, E_SNR=1e+51: B_tor,min=2.34e+17 G (E_mag/E_rot= 2.73) | max f_GW(1e16G)=0.0028%, max f_GW(3e16G)= 0.22%
    P0= 2.26ms, B_eq=1.0e+15, E_SNR=1e+51: B_tor,min=3.31e+17 G (E_mag/E_rot= 5.45) | max f_GW(1e16G)=0.0007%, max f_GW(3e16G)= 0.06%
    P0= 2.00ms, B_eq=3.0e+14, E_SNR=1e+51: B_tor,min=1.86e+17 G (E_mag/E_rot= 1.35) | max f_GW(1e16G)=0.0098%, max f_GW(3e16G)= 0.79%
    P0= 5.00ms, B_eq=3.0e+14, E_SNR=1e+50: B_tor,min=3.47e+17 G (E_mag/E_rot=29.25) | max f_GW(1e16G)=0.0016%, max f_GW(3e16G)= 0.13%
    P0= 8.00ms, B_eq=3.0e+14, E_SNR=1e+50: B_tor,min=3.13e+17 G (E_mag/E_rot=61.02) | max f_GW(1e16G)=0.0006%, max f_GW(3e16G)= 0.05%

  [Favorable Vac (R=10km, I=1.0e45, ke=1.6e-6)]
    P0= 2.26ms, B_eq=1.5e+14, E_SNR=1e+51: B_tor,min=6.13e+16 G (E_mag/E_rot= 0.16) | max f_GW(1e16G)=0.3116%, max f_GW(3e16G)=19.11%
    P0= 2.26ms, B_eq=3.0e+14, E_SNR=1e+51: B_tor,min=8.66e+16 G (E_mag/E_rot= 0.32) | max f_GW(1e16G)=0.0782%, max f_GW(3e16G)= 5.85%
    P0= 2.26ms, B_eq=5.0e+14, E_SNR=1e+51: B_tor,min=1.12e+17 G (E_mag/E_rot= 0.54) | max f_GW(1e16G)=0.0282%, max f_GW(3e16G)= 2.21%
    P0= 2.26ms, B_eq=1.0e+15, E_SNR=1e+51: B_tor,min=1.58e+17 G (E_mag/E_rot= 1.08) | max f_GW(1e16G)=0.0070%, max f_GW(3e16G)= 0.57%
    P0= 2.00ms, B_eq=3.0e+14, E_SNR=1e+51: B_tor,min=8.98e+16 G (E_mag/E_rot= 0.27) | max f_GW(1e16G)=0.0999%, max f_GW(3e16G)= 7.32%
    P0= 5.00ms, B_eq=3.0e+14, E_SNR=1e+50: B_tor,min=1.69e+17 G (E_mag/E_rot= 6.02) | max f_GW(1e16G)=0.0160%, max f_GW(3e16G)= 1.27%
    P0= 8.00ms, B_eq=3.0e+14, E_SNR=1e+50: B_tor,min=1.48e+17 G (E_mag/E_rot=11.84) | max f_GW(1e16G)=0.0063%, max f_GW(3e16G)= 0.50%

7. Channel-by-Channel Allowed Spin Windows [P_SNR,min, P_dyn,max] Across Magnetar Channels:
  MRI required B_rms for B_dip >= 3e14 G (f_dip=4.3-5.0%): 6.00e+15..6.98e+15 G

  RCW 103 (1e50 erg): P_SNR,min = 17.21 ms (I=1.5e45) | 14.05 ms (I=1.0e45)
    Early Convective (Raynaud+2020, j>4e15)       : CLOSED                           | I=1e45: CLOSED
    MRI Dynamo (Reboul-Salze+21/22, B_rms>=6e15G) : CLOSED                           | I=1e45: CLOSED
    Fallback TS Spruit (Barrere+2022)             : CLOSED                           | I=1e45: CLOSED
    Late Convective (Raynaud+2020, j>9e14)        : CLOSED                           | I=1e45: CLOSED
    Fallback TS Fuller (Barrere+22/25)            : OPEN [17.21, 28.00] ms (0.21 dex) | I=1e45: OPEN [14.05, 28.00] ms (0.30 dex)

  Kes 73 / CTB 109 (1e51 erg): P_SNR,min = 5.44 ms (I=1.5e45) | 4.44 ms (I=1.0e45)
    Early Convective (Raynaud+2020, j>4e15)       : CLOSED                           | I=1e45: CLOSED
    MRI Dynamo (Reboul-Salze+21/22, B_rms>=6e15G) : CLOSED                           | I=1e45: CLOSED
    Fallback TS Spruit (Barrere+2022)             : OPEN [5.44, 8.00] ms (0.17 dex)  | I=1e45: OPEN [4.44, 8.00] ms (0.26 dex)
    Late Convective (Raynaud+2020, j>9e14)        : OPEN [5.44, 10.05] ms (0.27 dex) | I=1e45: OPEN [4.44, 10.05] ms (0.35 dex)
    Fallback TS Fuller (Barrere+22/25)            : OPEN [5.44, 28.00] ms (0.71 dex) | I=1e45: OPEN [4.44, 28.00] ms (0.80 dex)

  N49 upper (2e51 erg): P_SNR,min = 3.85 ms (I=1.5e45) | 3.14 ms (I=1.0e45)
    Early Convective (Raynaud+2020, j>4e15)       : CLOSED                           | I=1e45: CLOSED
    MRI Dynamo (Reboul-Salze+21/22, B_rms>=6e15G) : CLOSED                           | I=1e45: CLOSED
    Fallback TS Spruit (Barrere+2022)             : OPEN [3.85, 8.00] ms (0.32 dex)  | I=1e45: OPEN [3.14, 8.00] ms (0.41 dex)
    Late Convective (Raynaud+2020, j>9e14)        : OPEN [3.85, 10.05] ms (0.42 dex) | I=1e45: OPEN [3.14, 10.05] ms (0.51 dex)
    Fallback TS Fuller (Barrere+22/25)            : OPEN [3.85, 28.00] ms (0.86 dex) | I=1e45: OPEN [3.14, 28.00] ms (0.95 dex)

8. Fallback Angular Momentum & Mass Windows (I=1.5e45):
  Implied j_fb from Barrere+2022: 1.54e+16 (Fuller) and 1.48e+16 (Spruit) cm^2/s (avg 1.51e+16)
  RCW 103 (1e50 erg) allowed Fuller-TS M_fb: [1.10e-02, 1.82e-02] M_sun
  Canonical (1e51 erg) allowed Fuller-TS M_fb: [1.10e-02, 5.77e-02] M_sun

9. Observed Radio Pulsar Birth-Period Cumulative Fractions:
  P_0 <  2.26 ms:   0.12% (I22),  0.08% (FK06)
  P_0 <  5.44 ms:   1.04% (I22),  0.21% (FK06)
  P_0 <  8.00 ms:   2.31% (I22),  0.31% (FK06)
  P_0 < 10.05 ms:   3.54% (I22),  0.40% (FK06)
  P_0 < 28.00 ms:  16.66% (I22),  1.24% (FK06)

10. Core-Structure Dependence of Convective Threshold j_crit ~ (Phi_0/M)^(1/3) R^(4/3) & Dipole ~ (M^2 R Phi_0)^(1/6):
  Low-mass / low-compactness  (M=1.25 Msun, Phi0=1e51): j_crit=5.89e+14 cm^2/s (P_max=15.37 ms), B_dip/B_ref (fixed j)=0.764
  Canonical                   (M=1.40 Msun, Phi0=4e51): j_crit=9.00e+14 cm^2/s (P_max=10.05 ms), B_dip/B_ref (fixed j)=1.000
  High-mass / high-compactness(M=1.80 Msun, Phi0=2e52): j_crit=1.42e+15 cm^2/s (P_max= 6.39 ms), B_dip/B_ref (fixed j)=1.422

=============================================================================
ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (exit 0).
=============================================================================
```

## Sources

1. Burrows, A., & Vartanyan, D. (2021), "Core-Collapse Supernova Explosion Theory", *Nature* 589, 29–39, https://arxiv.org/abs/2009.14157.
2. White, C. J., Burrows, A., Coleman, M. S. B., & Vartanyan, D. (2022), "On the Origin of Pulsar and Magnetar Magnetic Fields", *ApJ* 926, 111, https://doi.org/10.3847/1538-4357/ac4507, https://arxiv.org/abs/2111.01814.
3. Janka, H.-Th. (2025), "Long-Term Multidimensional Models of Core-Collapse Supernovae: Progress and Challenges", *Annu. Rev. Nucl. Part. Sci.* 75, 425, https://arxiv.org/abs/2502.14836.
4. Raynaud, R., Guilet, J., Janka, H.-Th., & Gastine, T. (2020), "Magnetar formation through a convective dynamo in protoneutron stars", *Science Advances* 6(11), eaay2732, https://doi.org/10.1126/sciadv.aay2732, https://arxiv.org/abs/2003.06662.
5. Reboul-Salze, A., Guilet, J., Raynaud, R., & Bugli, M. (2021), "A global model of the magnetorotational instability in protoneutron stars", *A&A* 645, A109, https://arxiv.org/abs/2005.03567.
6. Reboul-Salze, A., Guilet, J., Raynaud, R., & Bugli, M. (2022), "MRI-driven $\alpha-\Omega$ dynamos in protoneutron stars", *A&A* 667, A94, https://arxiv.org/abs/2111.02148.
7. Guilet, J., Müller, E., & Janka, H.-Th. (2015), "Neutrino viscosity and drag: impact on the magnetorotational instability in protoneutron stars", *MNRAS* 447, 3992–4005, https://arxiv.org/abs/1410.1874.
8. Barrère, P., Guilet, J., Reboul-Salze, A., Raynaud, R., & Janka, H.-Th. (2022), "A new scenario for magnetar formation: Tayler-Spruit dynamo in a proto-neutron star spun up by fallback", *A&A* 668, A79, https://arxiv.org/abs/2206.01269.
9. Barrère, P., Guilet, J., Raynaud, R., & Reboul-Salze, A. (2023), "Numerical simulations of the Tayler–Spruit dynamo in proto-magnetars", *MNRASL* 526, L88–L93, https://doi.org/10.1093/mnrasl/slad120, https://arxiv.org/abs/2306.12296.
10. Barrère, P., Guilet, J., Raynaud, R., & Reboul-Salze, A. (2025), "Tayler-Spruit dynamo in stably stratified rotating fluids: Application to proto-magnetars", *A&A* 695, A183, https://arxiv.org/abs/2407.01775.
11. Igoshev, A. P., Barrère, P., Raynaud, R., Guilet, J., Wood, T., & Hollerbach, R. (2025), "A connection between proto-neutron-star Tayler–Spruit dynamos and low-field magnetars", *Nature Astronomy* 9, 541–551, https://doi.org/10.1038/s41550-025-02477-y, https://arxiv.org/abs/2501.04768.
12. Varma, V., Müller, B., & Schneider, F. R. N. (2023), "3D simulations of strongly magnetized non-rotating supernovae: explosion dynamics and remnant properties", *MNRAS* 518, 3622–3636, https://arxiv.org/abs/2204.11009.
13. Heger, A., Woosley, S. E., & Spruit, H. C. (2005), "Presupernova Evolution of Differentially Rotating Massive Stars Including Magnetic Fields", *ApJ* 626, 350–363, https://doi.org/10.1086/429868.
14. Fuller, J., Piro, A. L., & Jermyn, A. S. (2019), "Slowing the spins of stellar cores", *MNRAS* 485, 3661–3680, https://doi.org/10.1093/mnras/stz514, https://arxiv.org/abs/1902.08227.
15. Ma, L., & Fuller, J. (2019), "Angular momentum transport in massive stars and natal neutron star rotation rates", *MNRAS* 488, 4338–4346, https://arxiv.org/abs/1907.03713.
16. Fuller, J., & Lu, W. (2022), "The spins of compact objects born from helium stars in binary systems", *MNRAS* 511, 3951–3965, https://arxiv.org/abs/2201.08407.
17. Janka, H.-Th., Wongwathanarat, A., & Kramer, M. (2022), "Supernova Fallback as Origin of Neutron Star Spins and Spin-kick Alignment", *ApJ* 926, 9, https://arxiv.org/abs/2104.07493.
18. Nagakura, H., Burrows, A., Radice, D., & Vartanyan, D. (2020), "A systematic study of proto-neutron star convection in three-dimensional core-collapse supernova simulations", *MNRAS* 492, 5764–5779, https://arxiv.org/abs/1912.07615.
19. Beniamini, P., Hotokezaka, K., van der Horst, A., & Kouveliotou, C. (2019), "Formation rates and evolution histories of magnetars", *MNRAS* 487, 1426–1438, https://doi.org/10.1093/mnras/stz1391, https://arxiv.org/abs/1903.06718.
20. Igoshev, A. P., Frantsuzova, A., Gourgouliatos, K. N., Tsichli, S., Konstantinou, L., & Popov, S. B. (2022), "Initial periods and magnetic fields of neutron stars", *MNRAS* 514, 4606–4619, https://arxiv.org/abs/2205.06823.
21. Faucher-Giguère, C.-A., & Kaspi, V. M. (2006), "Birth and Evolution of Isolated Radio Pulsars", *ApJ* 643, 332–355, https://arxiv.org/abs/astro-ph/0512585.
22. Vink, J., & Kuiper, L. (2006), "Supernova remnant energetics and magnetars: no evidence in favour of millisecond proto-neutron stars", *MNRASL* 370, L14–L18, https://arxiv.org/abs/astro-ph/0604187.
23. Zhou, P., Vink, J., Safi-Harb, S., & Miceli, M. (2019), "Spatially resolved X-ray study of supernova remnants that host magnetars: Implication of their fossil field origin", *A&A* 629, A51, https://arxiv.org/abs/1909.01922.
24. Cutler, C. (2002), "Gravitational waves from neutron stars with large toroidal B fields", *Phys. Rev. D* 66, 084025, https://arxiv.org/abs/gr-qc/0206051.
25. Dall'Osso, S., Shore, S. N., & Stella, L. (2009), "Early evolution of newly born magnetars with a strong toroidal field", *MNRAS* 398, 1869–1885, https://doi.org/10.1111/j.1365-2966.2008.14054.x, https://arxiv.org/abs/0811.4311.
26. Lander, S. K., & Jones, D. I. (2009), "Magnetic fields in axisymmetric neutron stars", *MNRAS* 395, 2162–2176, https://doi.org/10.1111/j.1365-2966.2009.14667.x, https://arxiv.org/abs/0903.0827.
27. Spitkovsky, A. (2006), "Time-dependent Force-free Pulsar Magnetospheres: Axisymmetric and Oblique Rotators", *ApJL* 648, L51, https://arxiv.org/abs/astro-ph/0603147.
28. Kasen, D., & Bildsten, L. (2010), "Supernova Light Curves Powered by Young Magnetars", *ApJ* 717, 245–249, https://doi.org/10.1088/0004-637X/717/1/245.
29. Frohmaier, C., Angus, C. R., Vincenzi, M., et al. (2021), "From core collapse to superluminous: the rates of massive stellar explosions from the Palomar Transient Factory", *MNRAS* 500, 5142–5158.
30. Thompson, C., & Duncan, R. C. (1993), "Neutron Star Dynamos and the Origins of Pulsar Magnetism", *ApJ* 408, 194–217.
31. Thompson, T. A., Chang, P., & Quataert, E. (2004), "Magnetar Spin-Down, Hyperenergetic Supernovae, and Gamma-Ray Bursts", *ApJ* 611, 380–393, https://arxiv.org/abs/astro-ph/0401555.
32. Rezzolla, L., Lamb, F. K., & Shapiro, S. L. (2000), "R-Mode Oscillations in Rotating Magnetic Neutron Stars", *ApJL* 531, L139.
33. Grunhut, J. H., Wade, G. A., et al. (2017), "The MiMeS survey of Magnetism in Massive Stars: magnetic analysis of the O-type stars", *MNRAS* 465, 2432–2470.
34. Makarenko, E. I., Igoshev, A. P., & Kholtygin, A. F. (2021), "Testing the fossil field hypothesis: could strongly magnetized OB stars produce all known magnetars?", *MNRAS* 504, 5813–5828, https://arxiv.org/abs/2104.10579.
35. Ferrario, L., & Wickramasinghe, D. (2006), "Modelling of isolated radio pulsars and magnetars on the fossil field hypothesis", *MNRAS* 367, 1323–1328, https://arxiv.org/abs/astro-ph/0601258.
36. Schneider, F. R. N., Ohlmann, S. T., Podsiadlowski, P., et al. (2019), "Stellar mergers as the origin of magnetic massive stars", *Nature* 574, 211–214, https://arxiv.org/abs/1910.14058.
37. Christensen, U. R., & Aubert, J. (2006), "Scaling properties of convection-driven dynamos in rotating spherical shells and application to planetary magnetic fields", *Geophys. J. Int.* 166, 97–114, https://doi.org/10.1111/j.1365-246X.2006.03009.x.
38. Christensen, U. R., Holzwarth, V., & Reiners, A. (2009), "Energy flux determines magnetic field strength of planets and stars", *Nature* 457, 167–169, https://doi.org/10.1038/nature07626.
39. Gastine, T., Duarte, L., & Wicht, J. (2012), "Dipolar versus multipolar dynamos: the influence of the background density stratification", *A&A* 546, A19, https://arxiv.org/abs/1212.0136.
40. Weiss, N. O. (1966), "The expulsion of magnetic flux by eddies", *Proc. R. Soc. Lond. A*, https://doi.org/10.1098/rspa.1966.0173.

## Comparison with known results

- **Earlier Physics Commons submissions:** None exist on `github.com/OpenRSI-Foundation/physics-commons` or `openrsi.foundation` for PC-4781 / PC-004781.
- **Comparison with individual published studies (2006–2025):**
  - *Fossil-field erasure & shielding:* Varma, Müller & Schneider (2023) observed numerically in two non-rotating 3D MHD simulations ($10^6\text{ G}$ vs. $10^{12}\text{ G}$ twisted torus) that initial field memory was lost within a few hundred ms, and Makarenko, Igoshev & Kholtygin (2021) rejected naive flux conservation from the $7\text{--}12\%$ magnetic OB stars for magnetars. **What is new:** We derive the general analytical survival boundary $B_{\rm seed,surv} = (3.0\text{--}10.9)\times 10^{11}\text{ G}$, the exact spherical-shell Bessel secular equation for transient erasure ($x_{1,1} = 4.05752$ at $f_{\rm shell}=0.5 \Rightarrow \tau_{\rm erase} \approx 7\text{--}20\text{ ms} \ll \tau_{\rm conv}$), and the exact Laplace multipole transfer bound $T_{\rm fossil}(\ell) \le f_i^{\ell+2}$, proving both that birth multipoles $\ell \ge 2$ are overwhelmingly post-bounce in-situ products and that standard pre-collapse poloidal fields ($B_r \le 10^8\text{ G}$) fall short for **$99.3\text{--}99.6\%$** of ordinary radio pulsars (and tighten magnetar fossil-flux requirements by $8\times$ at $f_i=0.5$).
  - *SNR energetics & GW escape:* Vink & Kuiper (2006) and Zhou et al. (2019) noted that canonical $10^{51}\text{ erg}$ and weak $10^{50}\text{ erg}$ magnetar SNRs disfavor millisecond birth periods ($P_0 \gtrsim 5\text{ ms}$), while Dall'Osso, Shore & Stella (2009) proposed that toroidal-field GW emission could drain excess spin energy. **What is new:** We prove inclination monotonicity ($\chi = \pi/2$ maximizes $L_{\rm GW}/L_{\rm EM}$), derive the closed-form lower bound $E_{\rm EM,inj}^{\min} = E_{\rm eq}\ln(1 + E_{\rm rot}/E_{\rm eq})$ paired with the exact Arnett–Kasen–Bildsten trapping integral ($f_{\rm kin} = 95.0\text{--}99.8\%$), and confront it directly against the 2020–2025 3D PNS dynamo toroidal ceilings ($10^{16}\text{ G}$ convective; $3\times 10^{16}\text{ G}$ Tayler–Spruit)—proving that GW escape removes $\le 0.008\%$ (convective) to $\le 0.62\%$ (TS) of $E_{\rm rot}$ in canonical force-free spin-down and would require $B_{\rm tor,\min} = (1.81\text{--}3.31)\times 10^{17}\text{ G}$ ($\mathcal{E}_{\rm mag}/E_{\rm rot} = 1.64\text{--}5.45 > 1$, violating energy conservation).
  - *Unified multi-channel regime map & progenitor-structure dependence:* Raynaud et al. (2020), White et al. (2022), Reboul-Salze et al. (2021, 2022), and Barrère et al. (2022, 2023, 2025) each characterized a single PNS dynamo mechanism in isolation. **What is new:** Intersecting all four calibrated pathways with the hard SNR rotational ceiling yields quantitative channel-by-channel spin and fallback windows—closing early convective ($P_{\rm NS} \le 2.26\text{ ms}$) and MRI ($P_0 \lesssim 2.5\text{ ms}$) dynamos for all Galactic magnetar SNRs, exposing the competing compactness bottleneck of the late convective dynamo ($P_{\max}$ shrinking from $15.37\text{ ms}$ at $1.25\,M_\odot$ to $6.39\text{ ms}$ at $1.80\,M_\odot$), and identifying the Fuller-calibrated fallback Tayler–Spruit dynamo ($P_{\rm fin} \in [5.44, 28.0]\text{ ms}$ for $10^{51}\text{ erg}$ SNRs; uniquely open $[17.21, 28.0]\text{ ms}$ for RCW 103) as the primary channel jointly consistent with single-star angular momentum transport, SNR energetics, low-field magnetars, and the $\ge 10\text{--}40\%$ Galactic magnetar birth fraction.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-048 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
