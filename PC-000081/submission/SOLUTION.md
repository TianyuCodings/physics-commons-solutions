# PC-000081: Cold-Disk Spiral-Shock Asymptotics, Non-Ideal MRI Bounds, and X-Ray-Coupled MHD Winds in Dwarf Nova Accretion Disks

## Result

Four quantitative results for weakly magnetized dwarf nova (DN) disks (SS Cyg, U Gem, VW Hyi, WZ Sge):

1. **Cold-Disk Spiral Shocks, Negative-Bernoulli Scope & Spruit+1987 / HLF16:**
   - *Cold, Negative-Bernoulli Lemma:* In a steady adiabatic constant-$\dot{M}$ self-similar disk ($\Sigma\propto r^{-1/2}$; $n_r=1/2,3/2$), mass and Bernoulli conservation ($w\mathcal{E}'=u\mathcal{E}$, $[\mathcal{E}]_{\rm shock}=0$) force $\dot{M}\equiv 0$ whenever $\mathcal{E}\neq 0$. Thus, **within the cold, negative-Bernoulli ($\mathcal{E}<0$) case** Lemma 1 proves, steady self-similar spiral-shock accretion requires radiative cooling. On $\mathcal{E}\equiv 0$, Spruit (1987) & Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517) showed adiabatic accretion without radiative losses exists for $\gamma<\gamma_{\max}$ ($\sqrt{6}-1\approx 1.45$ as $m\to\infty$, $1.410$ for $m=2$ at $n_r=3/2$; $\sqrt{3}$/$1.599$ at $n_r=1/2$; $H/r=0.226$–$0.471$ at $\gamma=1.10$–$1.40$). Thin DN disks have $\mathcal{E}\in[-0.500,-0.499]<0$ (outburst $\gamma=5/3>1.45$; quiescent $\dot{M}_q/K\sim 10^{-11}$), sitting strictly in Lemma 1's cold, negative-Bernoulli regime.
   - *Isothermal Homoclinic–Melnikov Theorem ($n=1/2, m\ge 2$):* Reproduces Hennebelle+ (2016; HLF16) on $T_0\in[0.012,0.18]$ ($T_0=0.17\Rightarrow B=0.9996$; $\alpha_{\rm HLF}=\frac{3}{2}\langle v\rangle_\Sigma\alpha_{\rm eff}\propto T_0^{1.29\text{--}1.46}$) and proves $B/\mathcal{M}\to b_\infty(m)$, $M_1-1\sim C_1\mathcal{M}^{-1/3}$, $\alpha_{\rm eff}\sim C_\alpha\mathcal{M}^{-1}$ ($m=2$: $b_\infty=0.85215$, $C_\alpha(\mathrm{HLF})=5.839\times 10^{-3}$, $+0.057\%$ at $\mathcal{M}=10^6$). DN $m=2$ shocks give $\alpha_{\rm HLF}=1.20$–$4.96\times 10^{-5}$ (quiescence) and $1.13$–$3.36\times 10^{-4}$ (outburst), $200$–$4000\times$ too low.

2. **Non-Ideal MHD & X-Rays:** Midplanes are Ohmic-dominated ($\eta_O>30|\eta_H|,10^5\eta_A$). Linear quenching requires $\Lambda_O\le 0.02566/0.05137$ ($\beta_0=10^4, k_zH\ge\pi/2\pi$); $\Lambda_O<1$ slows rather than kills MRI (SS Cyg $3000$ K: $s/\Omega=+0.0395$ at $3\times 10^9$ cm, $+0.2427$ at $10^{10}$ cm). Inner $2R_{\rm WD}$ midplanes and WZ Sge are dead; X-rays ($L_X\ge 2.52\times 10^{25}$–$1.61\times 10^{26}$ erg/s) couple WZ Sge's wind base, while layered MRI yields $\le 4.68\times 10^{-4}$–$2.50\times 10^{-2}\dot{M}_q$.

3. **Hybrid Wind & Model-Dependent Flux Bounds:** Cold disks need $f_w(2R_{\rm WD})\ge 0.928$–$0.995$ ($\epsilon_J\le 0.0046$–$0.0629$); X-rays cut the Joule bound $33$–$56\times$ ($53.7\to 1.6$ G SS Cyg; $304.5\to 5.4$ G U Gem). Uniform-$B_z$ exclusion is **model-dependent** ($|B_{\phi,s}/B_z|_{\rm crit}=0.454$ SS Cyg, $0.201$ U Gem, **$1.966>1$ VW Hyi**, so VW Hyi's exclusion rests only on Scepi et al.'s scaling: $B_{z,\max}=14.51$–$3.38$ G vs $16.5$ G). Dipoles $\mu\sim 10^{29}$–$10^{31}$ G cm$^3$ fit $R_A\le R_{\rm WD}$.

4. **Conditional C IV Opacity:** At $\lambda=5$ ($N_H=3.68\times 10^{19}$ cm$^{-2}$), $f_{\rm C\,IV}=1$ gives $\tau_{\rm Sob}=0.630$. Photoionization overionizes smooth, fast ($\lambda\ge 5$) quiescent winds ($\tau_{\rm Sob}=6.35\times 10^{-10}$–$2.58\times 10^{-5}$); clumping ($f_{\rm cl}=0.01\Rightarrow 0.077$–$0.116$), slow bases ($0.2v_K\Rightarrow 2.49$), or outbursts ($0.75$–$37.5$) yield detectable C IV.

## Claim

partial result

## Which open part

PC-000081 asks which mechanisms—MRI turbulence, MHD winds, or spiral shocks—drive angular-momentum transport in weakly magnetized dwarf nova (DN) disks across outburst and quiescence (Lasota 2001 §5.5; King+ 2007; Scaringi+ 2025, 2026 §2).

We narrow four open parts:
1. **High-$\mathcal{M}$ spiral shocks ($\mathcal{M}\sim 37\text{--}553$):** Separating cold, negative-Bernoulli ($\mathcal{E}<0$) disks from Spruit et al.'s (1987) $\gamma<1.45$ zero-Bernoulli adiabatic branch, and deriving analytic $\mathcal{M}\to\infty$ locally isothermal asymptotics reconciling Hennebelle, Lesur & Fromang (2016).
2. **Non-ideal MHD (Ohmic+Hall+ambipolar) & X-rays:** Separating exact linear MRI quenching from resistive slowing, restoring cold wind-base coupling via X-rays, and bounding layered MRI in dead midplanes.
3. **Hybrid wind & model-dependent flux bounds:** Thermal/Joule bounds plus model-dependent uniform-$B_z$ exclusion, explicitly noting that for **VW Hyi** it rests only on the Scepi et al. (2018b, 2019) / Lesur (2021) wind-torque scaling.
4. **Quiescent UV wind observability:** Carbon photoionization & C IV $\lambda\lambda 1548,1551\text{ \AA}$ Sobolev opacity.

## Derivation

### 1. Cold-Disk Bernoulli Dichotomy, Spruit et al. (1987) Adiabatic Branch, and Locally Isothermal Spiral-Shock Asymptotics

Consider a steady, inviscid, self-similar Keplerian accretion disk around a point mass $M_1$ ($\Phi = -G M_1 / r$, $v_K(r) = \sqrt{G M_1 / r}$) with spiral coordinate $\psi = \phi + B \ln r$ ($B = \tan\theta > 0$ for trailing spirals, where $\theta$ is the angle between the shock and the radial direction, pitch angle $\theta_p = \frac{\pi}{2} - \theta$, $\tan\theta_p = 1/B$; Spruit 1987; Hennebelle, Lesur & Fromang 2016, hereafter HLF16) and $m \ge 2$ identical shocks spaced by $\Delta\psi = 2\pi / m$:
$$v_r = v_K(r) u(\psi), \qquad v_\phi = v_K(r) v(\psi), \qquad \rho = \rho_0 \left(\frac{r}{r_0}\right)^{-n_r} s(\psi), \qquad p = \rho_0 \frac{G M_1}{r_0}\left(\frac{r}{r_0}\right)^{-n_r - 1} p(\psi), \qquad h \propto r^{n_h}.$$
Constant radial mass accretion rate $\dot{M} = -2 r h \int_0^{2\pi} \rho v_r\,d\phi \propto r^{1/2 + n_h - n_r}$ requires $n_r = \frac{1}{2} + n_h$ (so surface density $\Sigma = 2 h \rho \propto r^{-1/2}$, $\beta_s = n = 1/2$ in both cases):
- **$n_h = 0, n_r = \frac{1}{2}$:** strictly 2D constant-thickness (or vertically integrated) disk, as in Sawada et al. (1986, 1987), Spruit (1987) Fig. 3, Spruit, Matsuda, Inoue & Sawada (1987; hereafter SMIS87) §2 Fig. 1, HLF16, and Theorem 1 below.
- **$n_h = 1, n_r = \frac{3}{2}$:** 3D hydrostatic constant-aspect-ratio ($h \propto r$) disk, as in Spruit (1987) Fig. 2 & §4.3 and SMIS87 §4 Fig. 3.

Defining the normal coordinate velocity $w(\psi) \equiv v(\psi) + B u(\psi)$, the steady Euler equations reduce for either $n_r$ to:
$$(s w)' = 0, \qquad w u' + \frac{B}{s} p' = R_u \equiv \frac{1}{2} u^2 + v^2 - 1 + (n_r + 1)\frac{p}{s}, \qquad w v' + \frac{1}{s} p' = R_v \equiv -\frac{1}{2} u v.$$

#### Lemma 1 (Cold, Negative-Bernoulli Constant-$\dot{M}$ No-Go & Exact Bernoulli Dichotomy)
Suppose the flow is purely adiabatic between shocks ($p/\rho^\gamma$ conserved along streamlines, giving $w(p'/p - \gamma s'/s) + u[(\gamma - 1)n_r - 1] = 0$) and satisfies stationary adiabatic Rankine–Hugoniot shock jumps with no radiative cooling. Define the dimensionless specific Bernoulli function:
$$\mathcal{E}(\psi) \equiv \frac{1}{2}(u^2 + v^2) + \frac{\gamma}{\gamma - 1}\frac{p}{s} - 1, \qquad E(r, \psi) = \frac{G M_1}{r}\,\mathcal{E}(\psi).$$
Forming $u(w u' + \frac{B}{s} p') + v(w v' + \frac{1}{s} p')$ and substituting $w\frac{p'}{s} = w\frac{d}{d\psi}(\frac{\gamma}{\gamma - 1}\frac{p}{s}) + \frac{(\gamma - 1)n_r - 1}{\gamma - 1} u\frac{p}{s}$ cancels $n_r$ identically:
$$w \mathcal{E}' = u \mathcal{E} \qquad (\text{exact for any } n_r).$$
Integrating from immediately post-shock ($\psi_{\rm post}$) to immediately pre-shock ($\psi_{\rm pre}$) yields
$$\mathcal{E}_{\rm pre} = \mathcal{E}_{\rm post} \exp\left(\int_{\rm post}^{\rm pre} \frac{u}{w}\,d\psi\right).$$
Because stationary adiabatic Rankine–Hugoniot shock jumps strictly conserve total enthalpy plus kinetic energy ($\mathcal{E}_{\rm post} = \mathcal{E}_{\rm pre}$), periodic closure imposes the **exact dichotomy**:
$$\mathcal{E}_{\rm post}\left[\exp\left(\int_{\rm post}^{\rm pre} \frac{u}{w}\,d\psi\right) - 1\right] = 0.$$
Since continuity with $n_r = \frac{1}{2} + n_h$ and shock mass conservation give $s w = C_0 = \text{const}$ everywhere, the net mass accretion rate is $\dot{M} = -C_0 (2 h_0 \rho_0 \sqrt{G M_1 r_0})\,m \int_{\rm post}^{\rm pre}(u/w)\,d\psi$. Consequently, whenever $\mathcal{E} \neq 0$—and in particular throughout the **cold, gravitationally bound, negative-Bernoulli ($\mathcal{E} < 0$) regime**—exact mass and Bernoulli conservation force
$$\int_{\rm post}^{\rm pre} \frac{u}{w}\,d\psi = 0 \implies \dot{M} \equiv 0 \quad \text{identically}. \qquad \square$$
Physically, a fluid parcel spiraling inward ($r$ decreasing) with $\mathcal{E} < 0$ must make its specific Bernoulli energy $E = (G M_1/r)\mathcal{E} < 0$ strictly *more negative*, which is impossible without radiative energy loss. Thus, **within the cold, negative-Bernoulli ($\mathcal{E} < 0$) case proved by Lemma 1, steady self-similar spiral-shock accretion strictly requires radiative cooling.**

#### Reconciliation with Spruit (1987) & Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517) on the Zero-Bernoulli ($\mathcal{E} \equiv 0$) Adiabatic Branch
Lemma 1 does **not** exclude steady adiabatic spiral-shock accretion on the **zero-Bernoulli manifold $\mathcal{E}(\psi) \equiv 0$ identically** (where $E(r, \psi) \equiv 0$ everywhere because all liberated gravitational binding energy $\frac{1}{2}G M_1/r$ is converted into internal enthalpy $\frac{\gamma}{\gamma - 1}\frac{p}{\rho}$, allowing $\int_{\rm post}^{\rm pre}(u/w)\,d\psi < 0$ and $\dot{M} > 0$ without radiative losses). Specifically:
1. **Exact recovery of Spruit (1987) & SMIS87 critical $\gamma_{\max}$ from $\mathcal{E} \equiv 0$:** On $\mathcal{E} \equiv 0$, $p/s = \frac{\gamma - 1}{\gamma}[1 - \frac{1}{2}(u^2 + v^2)]$ eliminates pressure algebraically, reducing the 4-ODE adiabatic system to an exact 2D ODE in $(u, v)$ with sonic locus $w^2 = (1 + B^2)\gamma(p/s)$. In the large-$m$ limit ($u \to 0$, radial force balance $v_0^2 + (n_r + 1)x_0 = 1$ with $x_0 \equiv p_0/s_0 = c_{\rm iso}^2/v_K^2$), imposing $\mathcal{E}_0 = \frac{1}{2}v_0^2 + \frac{\gamma}{\gamma - 1}x_0 - 1 = 0$ fixes
   $$x_0 = \frac{\gamma - 1}{(n_r + 1) - (n_r - 1)\gamma}, \qquad B^2 = \frac{v_0^2}{\gamma x_0} - 1 = \frac{2}{\gamma - 1} - 2\frac{n_r + 1}{\gamma} - 1,$$
   reproducing Spruit (1987, Eqs. 61, A18, A50) identically. Requiring $B^2 > 0$ yields the quadratic $\gamma^2 + (2 n_r - 1)\gamma - 2(n_r + 1) < 0$, giving the exact upper limits:
   - **Constant-aspect-ratio disk ($n_r = \frac{3}{2}$, $h \propto r$):** $\gamma < \gamma_{\max}(\infty) = \sqrt{6} - 1 = 1.449490 \approx 1.45$ (Spruit 1987 Eq. 65; SMIS87 Abstract & §4 p. 523).
   - **Strictly 2D constant-thickness disk ($n_r = \frac{1}{2}$):** $\gamma < \gamma_{\max}(\infty) = \sqrt{3} = 1.732051$ (Spruit 1987 Eq. 64; SMIS87 §2 Fig. 1).
   Notice that on $\mathcal{E} \equiv 0$, $x_0 = \mathcal{M}_{\rm iso}^{-2} \approx \frac{1}{2}(\gamma - 1)$ as $\gamma \to 1^+$, so mathematically thin adiabatic disks ($\mathcal{M}_{\rm iso} \gg 1$) can exist only in the limit $\gamma \to 1^+$ (Spruit 1987 Eq. 70 & §5 p. 182; SMIS87 Eq. 19 p. 525), NOT at ordinary $\gamma$.
2. **Nonlinear $m = 2$ adiabatic BVP verification (reproducing Spruit 1987 & SMIS87):** Solving the nonlinear $m = 2$ $\mathcal{E} \equiv 0$ BVP with adiabatic Rankine–Hugoniot jump $w_{\rm post}/w_{\rm pre} = \frac{\gamma - 1}{\gamma + 1} + \frac{2}{(\gamma + 1)M_1^2}$ to residual $< 10^{-12}$ yields positive accretion ($I_{u/w} < 0$, $\alpha_{\rm eff} > 0$, compressive entropy jump $dS > 0$) across both geometries:
   - **$n_r = \frac{3}{2}$ ($h \propto r$, SMIS87 Fig. 3 / Spruit 1987 Fig. 2):** Cutoff $\gamma_{\max}(m=2) = 1.41001$ (at $\theta = 0.2^\circ$) $< \sqrt{6} - 1$; at $\gamma = 1.10, 1.20, 1.35, 1.40$, we obtain $B = 3.0632, 1.6744, 0.5683, 0.1451$ ($\theta = 71.92^\circ, 59.15^\circ, 29.61^\circ, 8.26^\circ$), $M_1 = 1.2200, 1.3062, 1.3075, 1.1347$, $\alpha_{\rm eff} = 4.65\times 10^{-3}, 1.17\times 10^{-2}, 1.32\times 10^{-2}, 1.57\times 10^{-3}$, and $x = \langle c_{\rm iso}^2/v_K^2\rangle_\Sigma = 0.0512, 0.1051, 0.1914, 0.2221$ ($H/r = 0.226\text{--}0.471$, $\mathcal{M}_{\rm iso} = 4.42\text{--}2.12$)—matching SMIS87 Fig. 3's horizontal adiabatic asymptotes ($x \approx 0.19$ at $\gamma = 1.35$ and $x \approx 0.22$ at $\gamma = 1.40$).
   - **$n_r = \frac{1}{2}$ (2D constant-$h$, SMIS87 Fig. 1 / Spruit 1987 Fig. 3 & p. 179):** Cutoff $\gamma = 1.59487$ at $\theta = 1.0^\circ$ ($1.59803$ at $\theta = 0.2^\circ$, matching SMIS87 p. 519's $1.595$), and peak shock Mach number $M_1 = 1.3838$ at $\gamma = 1.370, \theta = 43.52^\circ$ ($\alpha_{\rm eff} = 1.91\times 10^{-2}$), reproducing Spruit (1987, p. 179: "$M_s = 1.383$, obtained at $\gamma = 1.37, \theta = 43.5^\circ, n_s = 2$") to four digits.
3. **Why real dwarf nova disks lie strictly inside Lemma 1's cold, negative-Bernoulli ($\mathcal{E} < 0$) regime:** For thin nearly Keplerian disks ($v^2 = 1 - (n_r+1)\mathcal{M}^{-2}$, $n_r = 3/2$), $\mathcal{E} = -\frac{1}{2} + [\frac{\gamma}{\gamma - 1} - \frac{5}{4}]\mathcal{M}^{-2}$:
   - *Outburst* ($\mathcal{M} = 36.6\text{--}80.2$, fully ionized monatomic H/He with $\gamma = 5/3 > 1.45$ and $> 1.599$): no adiabatic $m = 2$ solution exists at all, and $\mathcal{E} \in [-0.499806, -0.499067] < 0$.
   - *Quiescence* ($\mathcal{M} = 156.4\text{--}553.1$): even if molecular $\text{H}_2$ ($\gamma = 7/5 = 1.40$) or partial dissociation ($\gamma = 1.10$) brings $\gamma < 1.45$, the disk's thin geometry gives $\mathcal{E} \in [-0.499993, -0.499908] < 0$ ($\gamma = 1.4$) and $[-0.499968, -0.499601] < 0$ ($\gamma = 1.1$). Sitting on $\mathcal{E} = 0$ at $\mathcal{M} = 156.4\text{--}553.1$ would require an unphysical $\gamma \in [1.0000065, 1.0000818]$ (otherwise an adiabatic $\gamma = 1.10\text{--}1.40$ disk bloats to $H/r = 0.226\text{--}0.471$, two orders of magnitude thicker than quiescent DN disks). Moreover, SMIS87's (Eq. 2b) characteristic optically thick trapping rate for SS Cyg ($M_1 = 0.81\,M_\odot$, $r_0 = 10^{10}\text{ cm}$, $\gamma = 1.4$, $\mu = 1.5$) is $K = 5.66\times 10^{26}\text{ g s}^{-1}$ ($\kappa = 0.05\text{ cm}^2\text{ g}^{-1}$) to $1.27\times 10^{26}\text{ g s}^{-1}$ ($\kappa = 1.0\text{ cm}^2\text{ g}^{-1}$)—exceeding the Eddington rate $\dot{M}_E$ by $1.09\text{--}4.86\times 10^5$ and quiescent $\dot{M}_q = 3\times 10^{15}\text{ g s}^{-1}$ by $\sim 10^{11}$ ($\dot{M}_q/K = 5.30\times 10^{-12}\text{--}2.37\times 10^{-11}$), confirming SMIS87's own conclusion (§7 pp. 526–527) that white dwarf disks lie far below $K$ (strongly radiatively cooled, with radiation pressure intervening before gas-pressure adiabatic accretion is reached).

#### Theorem 1 (Exact Integral Identities, Relation to HLF16's $\alpha_{\rm HLF}$, and High-$\mathcal{M}$ Homoclinic–Melnikov Asymptotics)
For a locally isothermal (radiatively cooled) 2D self-similar disk with $p/s = c^2 = T_0 = \mathcal{M}^{-2} = \text{const}$ and $\beta_s = n_r = 1/2$, continuity gives $s'/s = -w'/w$, reducing the system to a 2D ODE in $(u, v)$:
$$w' = \frac{w (R_v + B R_u)}{w^2 - w_0^2}, \qquad u' = \frac{R_u + B c^2 w'/w}{w}, \qquad v' = \frac{R_v + c^2 w'/w}{w}, \qquad w_0 \equiv c\sqrt{1 + B^2}.$$
The flow passes smoothly through the sonic saddle $w = w_0$ where $R_v + B R_u = 0$, accelerating from subsonic post-shock ($w_{\rm post} < w_0$) to supersonic pre-shock ($w_{\rm pre} = M_1 w_0 > w_0$), connected by the exact isothermal Rankine–Hugoniot jump conditions:
$$w_{\rm post} w_{\rm pre} = w_0^2, \qquad u_{\rm post} - B v_{\rm post} = u_{\rm pre} - B v_{\rm pre}.$$

**Exact Integral Identities & Exact Relation to HLF16's Stress Parameter $\alpha_{\rm HLF}$ (valid for all $\mathcal{M}$):**
1. *Zero net angular-momentum flux:* Dividing $w v' - c^2 w'/w = -\frac{1}{2} u v$ by $w$ gives $\frac{d}{d\psi}(v + c^2/w) = -\frac{1}{2} u v / w$. Across the isothermal shock, $v_{\rm post} - v_{\rm pre} = (w_{\rm post} - w_{\rm pre})/(1 + B^2)$ and $w_{\rm post} = c^2(1 + B^2)/w_{\rm pre}$, so the boundary terms cancel identically:
   $$\int_{\rm post}^{\rm pre} \frac{u v}{w}\,d\psi = 2\left[\left(v_{\rm post} + \frac{c^2}{w_{\rm post}}\right) - \left(v_{\rm pre} + \frac{c^2}{w_{\rm pre}}\right)\right] = 0.$$
2. *Exact relation between $\alpha_{\rm eff}$ and HLF16's $\alpha_{\rm HLF}$:* In our Shakura–Sunyaev mass-flux convention ($\dot{M} = 3\pi \alpha_{\rm eff} c_s^2 \langle \Sigma\rangle / \Omega$, exact for $\nu \propto r^{1/2}$ and $\Sigma \propto r^{-1/2}$ since $\nu\Sigma = \text{const}$),
   $$\alpha_{\rm eff} = -\frac{2}{3}\mathcal{M}^2 \frac{\int_{\rm post}^{\rm pre} (u/w)\,d\psi}{\int_{\rm post}^{\rm pre} (1/w)\,d\psi}.$$
   By contrast, HLF16 (Sect. 3.3.1, Eqs. 39 & 40, with their $R \equiv s$, $U \equiv u$, $V \equiv v - 1$, $\mathcal{V} \equiv \langle v\rangle_\Sigma - 1$) define $\alpha$ directly from the mean-subtracted Reynolds stress:
   $$\alpha_{\rm HLF} \equiv \frac{\langle \Sigma u_r (u_\phi - \langle u_\phi\rangle_\Sigma)\rangle}{\langle \Sigma c_s^2 \rangle} = \mathcal{M}^2 \frac{\int_{\rm post}^{\rm pre} (u/w)(v - \langle v\rangle_\Sigma)\,d\psi}{\int_{\rm post}^{\rm pre} (1/w)\,d\psi}, \qquad \langle v\rangle_\Sigma \equiv \frac{\int_{\rm post}^{\rm pre} (v/w)\,d\psi}{\int_{\rm post}^{\rm pre} (1/w)\,d\psi}.$$
   Because $\int_{\rm post}^{\rm pre} (uv/w)\,d\psi = 0$ identically, the $v$ term drops out identically, leaving the exact algebraic ratio for **all** $\mathcal{M}$:
   $$\alpha_{\rm HLF} = -\mathcal{M}^2 \langle v\rangle_\Sigma \frac{\int_{\rm post}^{\rm pre} (u/w)\,d\psi}{\int_{\rm post}^{\rm pre} (1/w)\,d\psi} = \frac{3}{2}\langle v\rangle_\Sigma\,\alpha_{\rm eff}.$$
   Since pressure support lowers $\langle v\rangle_\Sigma = \sqrt{1 - \frac{3}{2}T_0} + O(\dots)$ in thick discs while $\langle v\rangle_\Sigma \to 1$ in thin discs, $\alpha_{\rm HLF}/\alpha_{\rm eff} = \frac{3}{2}\langle v\rangle_\Sigma$ rises smoothly from $1.2374$ ($T_0 = 0.18$) to $1.4863$ ($T_0 = 0.012$) and $1.5000$ as $\mathcal{M} \to \infty$. Similarly, the Keplerian-referenced stress $\langle \Sigma u_r(u_\phi - v_K)\rangle/\langle\Sigma c_s^2\rangle$ equals $\frac{3}{2}\alpha_{\rm eff}$ identically at every $\mathcal{M}$.
3. *Shock free-energy dissipation and the viscous factor of 3:* Forming $u(w u') + v(w v') - c^2 w'/w$ gives $\frac{d}{d\psi}(E_{\rm mech} - c^2 \ln w) = \frac{u}{w}(E_{\rm mech} + \frac{3}{2} c^2)$ where $E_{\rm mech} \equiv \frac{1}{2}(u^2 + v^2) - 1$. Across the isothermal shock, tangential velocity $v_t$ is continuous while $v_n$ jumps from $M_1 c$ to $c/M_1$, giving:
   $$\int_{\rm post}^{\rm pre} \frac{u}{w}\left(E_{\rm mech} + \frac{3}{2}c^2\right)d\psi = c^2\left[\frac{1}{2}\left(M_1^2 - \frac{1}{M_1^2}\right) - 2\ln M_1\right] \equiv \Delta_{\rm shock}.$$
   Writing $v = 1 + \delta v$, $E_{\rm mech} = -\frac{3}{2} + v + \frac{1}{2}(u^2 + (\delta v)^2)$. Because $\int (uv/w)\,d\psi = 0$ identically, $\int (u/w) E_{\rm mech}\,d\psi = -\frac{3}{2}\int (u/w)\,d\psi + O(\mathcal{M}^{-4})$, recovering the factor of $3$ analytically and bypassing the catastrophic low-$T_0$ mass-flux cancellation noted by HLF16 (Sect. 3.3.2):
   $$\alpha_{\rm eff} \xrightarrow{\mathcal{M}\to\infty} \frac{4}{9}\frac{\frac{1}{2}(M_1^2 - M_1^{-2}) - 2\ln M_1}{\int_{\rm post}^{\rm pre} (1/w)\,d\psi} \simeq \frac{16}{27}\frac{(M_1 - 1)^3}{\int_{\rm post}^{\rm pre} (1/w)\,d\psi}, \qquad \alpha_{\rm HLF} \xrightarrow{\mathcal{M}\to\infty} \frac{3}{2}\alpha_{\rm eff}.$$

**Homoclinic–Melnikov Proof for $\mathcal{M} \to \infty$:**
Introduce scaled variables $b \equiv B/\mathcal{M} = O(1)$, $V \equiv B(v - 1) = O(1)$, and $U \equiv B u = w - 1 - V/B = O(1)$. Through $O(B^{-1})$, the exact ODE becomes:
$$w' = \frac{2 w V}{w^2 - b^2} + \frac{1}{B}\frac{w\left[V^2 + \frac{1}{2}(w-1)^2 + \frac{1}{2}(1-w) + \frac{3}{2}b^2\right]}{w^2 - b^2} + O(B^{-2}),$$
$$V' = \frac{1 - w}{2 w} + \frac{1}{B}\left[\frac{(2 - w)V}{2 w} + \frac{2 b^2 V}{w(w^2 - b^2)}\right] + O(B^{-2}).$$
At leading order ($B \to \infty$), this is an integrable Hamiltonian system with first integral $H(w, V) \equiv V^2 - V_0^2(w; b)$, where
$$V_0^2(w; b) \equiv \frac{1}{2}\int_b^w \frac{(1 - t)(t^2 - b^2)}{t^2}\,dt = \frac{1}{2}\left[(w - b) - \frac{w^2 - b^2}{2} + b^2\left(\frac{1}{w} - \frac{1}{b}\right) + b^2\ln\frac{w}{b}\right].$$
Sonic regularity selects the homoclinic loop $H = 0$ leaving $(b, 0)$ with $V > 0$, turning at $w_{\max}(b) > 1$ ($V_0^2(w_{\max}; b) = 0$), and returning to $(b, 0)$ in period $T(b) = \int_b^{w_{\max}(b)} \frac{w^2 - b^2}{w V_0(w; b)}\,dw$, which decreases monotonically from $T(0^+) = 2\pi$ to $T(1^-) = 0$. Periodicity uniquely pins $b_\infty(m) = \lim_{\mathcal{M}\to\infty}(B/\mathcal{M}) \in (0, 1)$ via $T(b_\infty) = 2\pi/m$ (refining HLF16's $B \simeq T_0^{-1/2}$ approximation to $b_\infty(2) = 0.85215077$, $b_\infty(3) = 0.93711097$, $b_\infty(4) = 0.96512442$), while integrating $V' = (1-w)/(2w)$ gives $\int (1/w)\,d\psi = 2\pi/m$ identically.

At $O(B^{-1})$, the Melnikov integral around the homoclinic loop gives $(H_{\rm pre} - H_{\rm post})_{\rm smooth} = J_M(b_\infty)/B$, with
$$J_M(b) = \int_b^{w_{\max}(b)} \left[\frac{(2-w)V_0(w^2-b^2)}{w^2} + \frac{4 b^2 V_0}{w^2} - \frac{(1-w)(w^2-b^2)}{2 w^2 V_0} P(w)\right]dw,$$
and $P(w) = V_0^2 + \frac{1}{2}(w-1)^2 + \frac{1}{2}(1-w) + \frac{3}{2}b^2$. Across the weak isothermal shock ($M_1 = 1 + \epsilon$), expanding $V_0^2(b(1+\delta); b)$ at $\delta_{\rm pre} = +\epsilon$ and $\delta_{\rm post} = -\epsilon + \epsilon^2$ gives the cubic jump $(H_{\rm post} - H_{\rm pre})_{\rm shock} = -\frac{2}{3} b^2 \epsilon^3 + O(\epsilon^4)$. Periodic closure yields:
$$M_1 - 1 \sim C_1(m)\,\mathcal{M}^{-1/3}, \quad C_1(m) = \left[\frac{3 J_M(b_\infty)}{2 b_\infty^3}\right]^{1/3}; \qquad f_{\rm sub} \sim C_f(m)\,\mathcal{M}^{-1/3}, \quad C_f(m) = \frac{m b_\infty}{2\pi}\sqrt{\frac{2 b_\infty}{1 - b_\infty}}\,C_1(m);$$
$$\alpha_{\rm eff}(\mathcal{M}) \sim C_\alpha(m)\,\mathcal{M}^{-1}, \qquad \alpha_{\rm HLF}(\mathcal{M}) \sim \frac{3}{2} C_\alpha(m)\,\mathcal{M}^{-1}, \qquad C_\alpha(m) = \frac{4 m}{9\pi}\frac{J_M(b_\infty)}{b_\infty^3}. \qquad \square$$
Evaluating these formulas gives:
- $m = 2$: $b_\infty = 0.8521507668$, $C_1 = 0.27428936$, $C_f = 0.25260341$, $C_\alpha(\mathrm{SS}) = 3.89254117\times 10^{-3}$, $C_\alpha(\mathrm{HLF}) = 5.83881175\times 10^{-3}$ (verified at $\mathcal{M} = 10^6$ to $+0.057\%$).
- $m = 3$: $b_\infty = 0.9371109725$, $C_1 = 0.12801848$, $C_\alpha(\mathrm{SS}) = 5.93629727\times 10^{-4}$, $C_\alpha(\mathrm{HLF}) = 8.90444590\times 10^{-4}$ (verified at $\mathcal{M} = 10^5$ to $+0.350\%$).
- $m = 4$: $b_\infty = 0.9651244169$, $C_1 = 0.07712127$, $C_\alpha(\mathrm{SS}) = 1.73044921\times 10^{-4}$, $C_\alpha(\mathrm{HLF}) = 2.59567381\times 10^{-4}$ (verified at $\mathcal{M} = 10^5$ to $+0.422\%$).

**Reconciliation with HLF16's $\alpha \propto T_0^{3/2} = \mathcal{M}^{-3}$ Scaling & Exclusion in Dwarf Novae:**
HLF16 solved this BVP over **thick discs** $T_0 \in [0.012, 0.18]$ ($\mathcal{M} \in [2.36, 9.13]$). Solving our equations continuously from $T_0 = 0.18$ ($\mathcal{M} = 2.36$) to $T_0 = 10^{-12}$ ($\mathcal{M} = 10^6$) confirms that:
1. At HLF16's thick-disc benchmark $T_0 = 0.17$ ($\mathcal{M} = 2.4254$), our BVP gives $B = 0.99958$ ($\theta = 44.99^\circ$), matching HLF16 Fig. 4 ($B = 1.0, \theta \approx 45^\circ$), and at $T_0 = 0.18$, $\log_{10}(1.5\,\alpha_{\rm eff}) = -0.880$ ($\alpha_{\rm HLF} = 0.1088$), matching HLF16 Fig. 3.
2. Across $T_0 \in [0.012, 0.15]$ ($\mathcal{M} = 2.58\text{--}9.13$), strong $O(1)$ shock Mach numbers ($M_1 - 1 = 0.26\text{--}0.99$) and rapid variation of $B/\mathcal{M}$ ($0.466 \to 0.797$) produce a steep thick-disc scaling: interval slope $\alpha_{\rm HLF} \propto T_0^{1.29} = \mathcal{M}^{-2.58}$ ($m = 2$), $T_0^{1.29}$ ($m = 3$), and $T_0^{1.33}$ ($m = 4$), peaking locally at $T_0^{1.456} = \mathcal{M}^{-2.913} \approx T_0^{3/2} = \mathcal{M}^{-3}$ around $T_0 = 0.10$ ($\mathcal{M} = 3.16$).
3. As $\mathcal{M}$ rises into thin discs, the local slope $-d\ln\alpha_{\rm HLF}/d\ln\mathcal{M}$ flattens monotonically: $2.913$ ($\mathcal{M}=3.16$) $\to 1.881$ ($\mathcal{M}=10$) $\to 1.675$ ($\mathcal{M}=20$) $\to 1.445$ ($\mathcal{M}=50$, near Spruit 1987's $\mathcal{M}^{-3/2}$) $\to 1.235$ ($\mathcal{M}=100$) $\to 1.128$ ($\mathcal{M}=300$) $\to 1.049$ ($\mathcal{M}=10^3$) $\to 1.001$ ($\mathcal{M}=10^6$), proving that $\mathcal{M}^{-1}$ is approached only at much higher Mach numbers than HLF16 explored.
4. Applied to our four benchmark DNe (using Nauenberg 1972 $R_{\rm WD}$ and Eggleton 1983 $R_{\rm out} = 0.7 R_{L1}$), naive extrapolation of HLF16's $\mathcal{M}^{-3}$ law from $T_0 = 0.012$ into quiescence ($\mathcal{M}_{\rm mid} = 285.6\text{--}553.1$) underestimates $\alpha_{\rm HLF}$ by $198\text{--}695\times$. Even so, the nonlinear thin-disc BVP gives $\alpha_{\rm eff} = 7.99\times 10^{-6}\text{--}3.31\times 10^{-5}$ ($\alpha_{\rm HLF} = 1.20\times 10^{-5}\text{--}4.96\times 10^{-5}$) in quiescence ($\mathcal{M} = 156.4\text{--}553.1$) and $\alpha_{\rm eff} = 7.57\times 10^{-5}\text{--}2.24\times 10^{-4}$ ($\alpha_{\rm HLF} = 1.13\times 10^{-4}\text{--}3.36\times 10^{-4}$) in outburst ($\mathcal{M} = 36.6\text{--}80.2$)—still $200\text{--}4000\times$ too small to drive global DN accretion ($\alpha_{\rm cold} \sim 0.01\text{--}0.05$, $\alpha_{\rm hot} \approx 0.1\text{--}0.2$).

---

### 2. Multi-Species Non-Ideal MHD, Exact Linear MRI Quenching Boundary vs Resistive Slowing, and X-Ray Surface Coupling

In dust-free quiescent DN gas ($T \sim 1300\text{--}4000\text{ K}$, $\rho \sim 10^{-11}\text{--}10^{-5}\text{ g cm}^{-3}$), we solve coupled charge neutrality for $\text{H}_2 \leftrightarrow 2\text{H}$ ($D_0 = 4.4781\text{ eV}$, $\theta_r = 85.4\text{ K}$, $\theta_v = 5987\text{ K}$), $\text{H}^- \leftrightarrow \text{H} + e^-$ ($\chi = 0.7542\text{ eV}$), and first ionization of 11 elements ($\text{H, He, K, Na, Al, Ca, Mg, Fe, Si, C, O}$) using Asplund, Amarsi & Grevesse (2021) solar abundances ($\mu_H = 1.3577\text{ amu}$) and NIST ASD v5.12 ionization potentials and statistical weights, iterating $\mu_{\rm gas}(\rho_0, T)$ and midplane density $\rho_0 = \Sigma/(\sqrt{2\pi}H)$ to self-consistency. Combining Draine, Roberge & Dalgarno (1983) momentum-transfer rates ($\langle\sigma v\rangle_{en} = 8.28\times 10^{-10} T^{1/2}\text{ cm}^3\text{ s}^{-1}$, $\langle\sigma v\rangle_{in} = 1.9\times 10^{-9}\text{ cm}^3\text{ s}^{-1}$) with Spitzer (1962) Coulomb scattering yields $(\sigma_O, \sigma_P, \sigma_H)$ and magnetic diffusivities (Wardle & Salmeron 2012; Lesur 2021):
$$\eta_O = \frac{c^2}{4\pi \sigma_O}, \qquad \eta_P = \frac{c^2}{4\pi}\frac{\sigma_P}{\sigma_P^2 + \sigma_H^2}, \qquad \eta_H = \frac{c^2}{4\pi}\frac{-\sigma_H}{\sigma_P^2 + \sigma_H^2}, \qquad \eta_A = \eta_P - \eta_O,$$
with Elsasser numbers $\Lambda_O = v_{Az}^2/(\eta_O\Omega)$, $\Lambda_H = v_{Az}^2/(|\eta_H|\Omega)$, $\Lambda_A = v_{Az}^2/(\eta_A\Omega)$, and $R_m = c_s H / \eta_O = \frac{1}{2}\beta_0\Lambda_O$.

Linearizing incompressible non-ideal MHD for vertical modes $\mathbf{k} = k_z\hat{\mathbf{z}}$ on $\mathbf{B}_0 = B_z\hat{\mathbf{z}}$ in Keplerian shear ($q_{\rm shear} = 3/2$) yields the $4 \times 4$ eigenvalue problem in $s = \sigma/\Omega$, $K = k_z v_{Az}/\Omega$, $\chi_P = \Lambda_O^{-1} + \Lambda_A^{-1}$, and $\chi_H = \mathrm{sgn}(\mathbf{\Omega}\cdot\mathbf{B}_z)\Lambda_H^{-1}$:
$$s\,\delta v_r - 2\,\delta v_\phi = i K\,\delta b_r, \qquad s\,\delta v_\phi + \tfrac{1}{2}\,\delta v_r = i K\,\delta b_\phi,$$
$$s\,\delta b_r = i K\,\delta v_r - \chi_P K^2 \delta b_r - \chi_H K^2 \delta b_\phi, \qquad s\,\delta b_\phi = i K\,\delta v_\phi + (-\tfrac{3}{2} + \chi_H K^2)\delta b_r - \chi_P K^2 \delta b_\phi.$$
Setting $s = 0$ reproduces Wardle & Salmeron's (2012) exact marginal stability boundary:
$$K_{\rm crit}^2 = \frac{\frac{3}{2}(2 + \chi_H)}{\chi_P^2 + (2 + \chi_H)(\tfrac{1}{2} + \chi_H)}.$$

**Exact Linear Quenching Boundary vs Resistive Slowing ($\Lambda_O < 1$):**
In the Ohmic-dominated DN midplane ($\eta_O > 30|\eta_H|$ and $\eta_O > 10^5\eta_A$ at $\beta_0 = 10^4$, so $|\chi_H| \ll \chi_P \approx \Lambda_O^{-1}$), $K_{\rm crit}^2 \approx 3\Lambda_O^2/(1 + \Lambda_O^2) > 0$ for **every** $\Lambda_O > 0$. Therefore, Ohmic diffusion with $\Lambda_O < 1$ does **not** linearly suppress net-flux vertical MRI by itself; instead, linear instability persists down to the finite-thickness vertical cutoff $K_{\min} = k_{z,\min} v_{Az}/\Omega = (k_{z,\min} H)\sqrt{2/\beta_0}$ (Jin 1996; Scepi et al. 2018b §4.1 Eq. 36). Setting $K_{\rm crit} = K_{\min}$ gives the exact pure-Ohmic linear quenching thresholds:
$$\Lambda_{O,\rm crit}(\beta_0) = \left[\frac{3\beta_0}{2(k_{z,\min} H)^2} - 1\right]^{-1/2}, \qquad R_{m,\rm crit}(\beta_0) = \frac{\beta_0}{2}\Lambda_{O,\rm crit}(\beta_0) = \frac{\beta_0}{\sqrt{\frac{6}{(k_{z,\min} H)^2}\beta_0 - 4}}.$$
At $\beta_0 = 10^4$:
- For half-wavelength fit $k_z H \ge \pi$ ($\lambda/2 \le H$): $\Lambda_{O,\rm crit} = 0.02566$, $R_{m,\rm crit} = 128.30$.
- For full-wavelength fit $k_z H \ge 2\pi$ ($\lambda \le H$, Jin 1996 / Scepi et al. 2018b): $\Lambda_{O,\rm crit} = 0.05137$, $R_{m,\rm crit} = 256.85$.

This divides the quiescent midplane into three physically distinct regimes (consistent with Scepi et al. 2018b §4.1, Fig. 7):
1. **Linearly quenched / dead midplane ($\Lambda_O \le \Lambda_{O,\rm crit}$, $s/\Omega \le 0$):** In SS Cyg at $\beta_0 = 10^4$, pure-Ohmic linear quenching occurs only below $T_{\rm quench} = 3197\text{ K}$ ($2 R_{\rm WD}$), $2784\text{ K}$ ($3\times 10^9\text{ cm}$), $2311\text{ K}$ ($10^{10}\text{ cm}$), and $1985\text{ K}$ ($3\times 10^{10}\text{ cm}$) for $k_z H \ge \pi$ (or $3477, 2990, 2463, 2094\text{ K}$ for $k_z H \ge 2\pi$). Across all four benchmark DNe at $\beta_0 = 10^4$, the inner $2 R_{\rm WD}$ midplane is linearly dead ($s/\Omega < 0$), and WZ Sge ($T_c = 2000\text{ K}$) is linearly dead at all radii (e.g., at $r = 5\times 10^9\text{ cm}, B_z = 28\text{ G}$: $\beta_0 = 10238, R_m = 4.66, \Lambda_O = 9.11\times 10^{-4}, s_{\rm mid}/\Omega = -0.0009$).
2. **Linearly unstable but resistively slowed ($\Lambda_{O,\rm crit} < \Lambda_O < 1$, $s/\Omega > 0$):** At $T_c = 3000\text{ K}, \beta_0 = 10^4$ in SS Cyg ($k_z H \ge \pi$), vertical MRI is **not** quenched: $s/\Omega = +0.0395$ ($H(+): +0.0456, H(-): +0.0333$) at $r = 3\times 10^9\text{ cm}$ ($\Lambda_O = 5.29\times 10^{-2}, R_m = 265$) and $s/\Omega = +0.2427$ ($H(+): +0.2479, H(-): +0.2376$) at $r = 10^{10}\text{ cm}$ ($\Lambda_O = 0.383, R_m = 1.91\times 10^3$). Likewise, the $0.3 R_{\rm out}$ mid-disks of SS Cyg ($2800\text{ K}$: $R_m = 1.44\times 10^3, \Lambda_O = 0.289, s = +0.1945$) and U Gem ($2800\text{ K}$: $R_m = 888, \Lambda_O = 0.178, s = +0.1272$) remain linearly unstable (VW Hyi at $2600\text{ K}$ is marginal: $s(\pi) = +0.0078, s(2\pi) = -0.0072$). While linear growth persists here, $R_m$ lies well below Scepi et al.'s (2018b §4.1) nonlinear thermal-equilibrium threshold $R_{m,\rm cooling} \sim 6\times 10^3\text{--}1.8\times 10^4$ (and below ZNF sustenance $R_{m,c} \sim 10^4$; Scepi et al. 2018a): resistive reduction of turbulent heating lets radiative cooling outpace MRI dissipation, driving the midplane thermally downward toward $T_{\rm quench}$ unless strong fields ($\beta_0 \lesssim 10^3$) sustain extra heating.
3. **Active MRI ($\Lambda_O \ge 1$) and Hall polarity window:** At $T_c = 3500\text{ K}, r = 10^{10}\text{ cm}$, $\Lambda_O = 1.38$ ($s/\Omega = +0.4862$). Right across $T_{\rm quench}$, Hall drift shifts the quenching temperature by $\pm 30\text{--}55\text{ K}$ depending on field polarity; in SS Cyg at $r = 3\times 10^{10}\text{ cm}, T = 2000\text{ K}$ ($T_{\rm quench} = 1985\text{ K}$, $H(+): 1951\text{ K}$, $H(-): 2020\text{ K}$), aligned $\mathbf{\Omega}\cdot\mathbf{B}_z > 0$ grows ($s/\Omega = +0.0225$) while anti-aligned $\mathbf{\Omega}\cdot\mathbf{B}_z < 0$ is damped ($-0.0005$).

**Vertical Wind-Base X-Ray Coupling & Layered X-Ray MRI Upper Bound:**
Vertically, density falls as $\rho(z) = \rho_0 e^{-z^2/(2H^2)}$ while temperature drops from $T_c$ to photospheric $T_{\rm surf}$ ($T(z) = \min[T_c, T_{\rm surf}(1 + \frac{3}{4}\kappa_R \Sigma_{\rm above})^{1/4}]$, $\Sigma_{\rm above}(z) = \frac{1}{2}\Sigma\,\mathrm{erfc}(z/\sqrt{2}H)$, $\kappa_R = 0.05\text{ cm}^2\text{ g}^{-1}$). At the wind base $\beta_{\rm loc}(z_w) = 1$ ($z_w = 4.20 H$) in WZ Sge ($r = 5\times 10^9\text{ cm}$, $T_c = 2000\text{ K}$, $T_{\rm surf} = 1300\text{ K}$, $B_z = 28\text{ G}$), pure thermal ionization leaves $\Lambda_O = 0.503$, $\Lambda_H = 5.22\times 10^{-3}$, and $\Lambda_A = 1.36\times 10^{-2}$ (decoupled). Including boundary-layer hard X-rays ($k T_X = 8\text{ keV}$, Morrison & McCammon 1983 $\sigma_{\rm pe}(E) = 2.27\times 10^{-22} E_{\rm keV}^{-2.485}\text{ cm}^2 \Rightarrow \Sigma_{\rm pe} = 1.75\text{ g cm}^{-2}$, Thomson column $\Sigma_T = 2.92\text{ g cm}^{-2}$, $W_{\rm ion} = 37\text{ eV}$ per Glassgold, Najita & Igea 1997, grazing + coronal-scattered geometry $\propto H/r$, dust-free metal radiative recombination $\alpha_{\rm rec} = 3\times 10^{-12}(T/1000\text{ K})^{-0.7}\text{ cm}^3\text{ s}^{-1}$) gives $x_{e,X} = \sqrt{\zeta_X / (\alpha_{\rm rec} n_H)}$. Even trace $L_X \ge 2.52\times 10^{25}\text{ erg s}^{-1}$ restores $\Lambda_A(z_w) \ge 1$ and $L_X \ge 1.61\times 10^{26}\text{ erg s}^{-1}$ restores $\Lambda_H(z_w) \ge 1$ in WZ Sge (at observed $L_X = 3\times 10^{29}\text{ erg s}^{-1}$: $\Lambda_O = 3.26\times 10^3, \Lambda_H = 43.3, \Lambda_A = 109$). Wherever the dense midplane ($\Sigma_{\rm above} \gg \Sigma_{\rm pe} + \Sigma_T$) is linearly dead—strictly true at $2 R_{\rm WD}$ in all four benchmarks, everywhere in WZ Sge, and in post-cooling dead midplanes—pure X-ray-ionized layered MRI is capped by $\Sigma_{\rm active} \le 2(\Sigma_{\rm pe} + \Sigma_T) = 9.35\text{ g cm}^{-2}$, limiting $\dot{M}_{\rm active} = 3\pi\alpha_{\rm active}(c_s^2/\Omega)\Sigma_{\rm active}$ ($\alpha_{\rm active} = 0.05$) to $\le 4.68\times 10^{-4}\text{--}1.56\times 10^{-3}\,\dot{M}_q$ at $2 R_{\rm WD}$ and $\le 1.05\times 10^{-2}\text{--}2.50\times 10^{-2}\,\dot{M}_q$ at $0.3 R_{\rm out}$ in SS Cyg, U Gem, and VW Hyi.

---

### 3. Conservation-Law Dichotomy, Unconditional Cauchy–Schwarz Joule Bound, and Model-Dependent Flux Bounds

For a thin axisymmetric Keplerian disk with both turbulent stress $G_{\rm visc} = 3\pi \nu \Sigma \sqrt{GM_1 r}$ and a magnetocentrifugal wind of lever arm $\lambda = (r_A/r_0)^2$ extracting mass at rate $d\dot{M}/dr = 2\pi r \dot{\Sigma}_w$, exact angular-momentum conservation $\frac{d}{dr}(\dot{M} j) = \frac{dG_{\rm visc}}{dr} + \lambda j \frac{d\dot{M}}{dr}$ ($j = \sqrt{GM_1 r}$) yields:
$$\dot{M}(r) = \dot{M}_{\rm visc}(r) + \dot{M}_{\rm dw}(r), \qquad \dot{M}_{\rm dw}(r) = 2(\lambda - 1) r \frac{d\dot{M}}{dr} = \frac{2 r |B_z B_{\phi,s}|}{\Omega}, \qquad \xi(r) \equiv \frac{d\ln\dot{M}}{d\ln r} = \frac{f_w(r)}{2(\lambda - 1)},$$
with $f_w \equiv \dot{M}_{\rm dw}/\dot{M} \in [0, 1]$. Allowing a fraction $\epsilon_J \in [0, 1]$ of the wind gravitational power $\frac{1}{2}(GM_1/r^2)\dot{M}_{\rm dw}\,dr$ to dissipate resistively inside the disk ($\epsilon_J \le 1 - [2(\lambda-1)]^{-1}$ for escape), the two-sided radiative flux is:
$$2\sigma_{\rm SB} T_{\rm eff}^4(r) = \frac{3 G M_1 \dot{M}_{\rm visc}}{4\pi r^3}\left(1 - \sqrt{\frac{R_{\rm WD}}{r}}\right) + \epsilon_J \frac{G M_1 \dot{M}_{\rm dw}}{4\pi r^3}.$$

1. **Cold-Branch Dichotomy:** Keeping $T_{\rm eff}(r) \le T_{\rm eff,\max} = 5800\text{ K}$ (Lasota 2001; Hameury 2020; checked over $5000\text{--}6500\text{ K}$) in an untruncated quiescent disk delivering $\dot{M}_q$ fails for purely viscous transport ($f_w = 0$) inside $r_{\rm viol} = [3 GM_1 \dot{M}_q / (8\pi \sigma_{\rm SB} T_{\rm eff,\max}^4)]^{1/3}$ ($12.2\,R_{\rm WD}$ in SS Cyg, $17.3\,R_{\rm WD}$ in U Gem, $7.3\,R_{\rm WD}$ in VW Hyi). Thus either the inner disk is truncated outside $r_{\rm viol}$, or at $r = 2 R_{\rm WD}$ it requires:
   $$f_w(2 R_{\rm WD}) \ge 1 - \frac{8\pi \sigma_{\rm SB} T_{\rm eff,\max}^4 (2 R_{\rm WD})^3}{3 G M_1 (1 - 2^{-1/2}) \dot{M}_q}, \qquad \epsilon_J(2 R_{\rm WD}) \le \frac{8\pi \sigma_{\rm SB} T_{\rm eff,\max}^4 (2 R_{\rm WD})^3}{G M_1 \dot{M}_q},$$
   giving $f_w \ge 0.985$ ($\epsilon_J \le 0.0132$) in SS Cyg, $f_w \ge 0.995$ ($\epsilon_J \le 0.0046$) in U Gem, and $f_w \ge 0.928$ ($\epsilon_J \le 0.0629$) in VW Hyi.

2. **Unconditional Ohmic Cauchy–Schwarz Joule Bound:** In an axisymmetric thin disk ($H \ll r$), $J_r = -\frac{c}{4\pi}\partial_z B_\phi$ obeys $\int_{-z_w}^{+z_w} J_r\,dz = -\frac{c}{2\pi} B_{\phi,s}$. Since Hall drift is dissipationless and $\eta_A J_\perp^2 \ge 0$, Cauchy–Schwarz on $L^2([-z_w, z_w])$ gives unconditionally:
   $$Q^+_{\rm Joule} \ge \frac{1}{4\pi}\int_{-z_w}^{+z_w} \eta_O(z)\left(\frac{\partial B_\phi}{\partial z}\right)^2 dz \ge \frac{|B_{\phi,s}|^2}{\pi \int_{-z_w}^{+z_w} \eta_O(z)^{-1}\,dz} = \frac{\Omega^2 \dot{M}_{\rm dw}^2}{4\pi r^2 B_z^2 \int_{-z_w}^{+z_w} \eta_O(z)^{-1}\,dz}.$$
   Requiring $Q^+_{\rm Joule} \le 2\sigma_{\rm SB} T_{\rm eff,\max}^4$ yields:
   $$B_z(r) \ge B_{z,\min}^{\rm Joule}(r) = \frac{\Omega \dot{M}_{\rm dw}}{r\sqrt{8\pi \sigma_{\rm SB} T_{\rm eff,\max}^4 \int_{-z_w}^{+z_w} \eta_O(z)^{-1}\,dz}}.$$
   At $r = 2 R_{\rm WD}$ without X-rays, $B_{z,\min}^{\rm Joule} = 53.7\text{ G}$ (SS Cyg; $89.3\text{ G}$ at $2\times\langle\sigma v\rangle_{en}$) and $304.5\text{ G}$ (U Gem; $513.6\text{ G}$ at $2\times\langle\sigma v\rangle_{en}$—exceeding Scepi et al. 2018b's $195.8\text{ G}$). Turning on boundary-layer X-ray conductance routes $J_r(z)$ through the X-ray-ionized surface layer, dropping $B_{z,\min}^{\rm Joule}$ by $33\text{--}56\times$ to $1.6\text{ G}$ (SS Cyg) and $5.4\text{ G}$ (U Gem).

3. **Model-Dependent Uniform-$B_z$ Exclusion & Dipolar Flux Window:** Assuming sub-thermal midplane toroidal pressure ($B_{\phi,s}^2/(8\pi) \le P_0$) and $\Sigma_{\rm in} = 20\text{ g cm}^{-2}$ at $r_{\rm in} = 2 R_{\rm WD}$ gives $B_{z,\min}^{\rm press} = \Omega \dot{M}_q / (2 r_{\rm in}\sqrt{8\pi P_0}) = 60.4\text{ G}$ ($[85.0, 38.4]\text{ G}$ across $\Sigma_{\rm in} = 10\text{--}50\text{ g cm}^{-2}$) in SS Cyg, $62.3\text{ G}$ ($[87.8, 39.5]\text{ G}$) in U Gem, and $16.5\text{ G}$ ($[23.3, 10.5]\text{ G}$) in VW Hyi. Conversely, requiring DIM mass accumulation at the outer rim ($\dot{M}_{\rm dw}(R_{\rm out}) < \dot{M}_{\rm tr}$) gives
   $$B_z(R_{\rm out}) < B_{z,\max}(R_{\rm out}) = \sqrt{\frac{\Omega(R_{\rm out})\,\dot{M}_{\rm tr}}{2 R_{\rm out}\,\gamma_B}}, \qquad \gamma_B \equiv \left|\frac{B_{\phi,s}}{B_z}\right|_{R_{\rm out}}.$$
   Crucially, $\gamma_B = |B_{\phi,s}/B_z| = 1$ is a **model assumption**, not a model-independent lower limit (Blandford & Payne 1982 constrains poloidal tilt $|B_{r,s}/B_z| > 1/\sqrt{3}$, not the toroidal winding ratio $\gamma_B$). Therefore, excluding a uniform vertical field ($B_{z,\max}(R_{\rm out}) < B_{z,\min}^{\rm press}(2 R_{\rm WD})$) is **model-dependent** and requires $\gamma_B(R_{\rm out}) > \gamma_{B,\rm crit} \equiv [B_{z,\max}(1)/B_{z,\min}^{\rm press}]^2$:
   - **SS Cyg:** $B_{z,\max}(1) = 40.7\text{ G} \Rightarrow \gamma_{B,\rm crit} = 0.454$ (excluded for $\gamma_B = 1$, permitted if $\gamma_B < 0.454$ or if $\Sigma_{\rm in}$ is high enough to drop $B_{z,\min}^{\rm press}$ below $B_{z,\max}$).
   - **U Gem:** $B_{z,\max}(1) = 27.9\text{ G} \Rightarrow \gamma_{B,\rm crit} = 0.201$ (excluded for $\gamma_B = 1$, permitted if $\gamma_B < 0.201$).
   - **VW Hyi:** $B_{z,\max}(1) = 23.1\text{ G} > B_{z,\min}^{\rm press} = 16.5\text{ G} \Rightarrow \gamma_{B,\rm crit} = 1.966 > 1$: uniform $B_z$ is **not** excluded under $|B_{\phi,s}/B_z| = 1$. Its exclusion in VW Hyi rests **strictly on the Scepi et al. (2018b, 2019) / Lesur (2021) shearing-box torque scaling**.
   - **WZ Sge:** $B_{z,\max}(1) = 11.6\text{ G} \gg B_{z,\min}^{\rm press} = 0.2\text{ G} \Rightarrow \gamma_{B,\rm crit} = 2281$ (uniform $B_z$ not excluded).

   Under Lesur's (2021, §5.3 Eq. 5.3) shearing-box synthesis of the two-face wind-torque parameter $\Upsilon \equiv (\overline{T_{yz}}|_{\rm top} - \overline{T_{yz}}|_{\rm bottom})/P_0 = |B_z B_{\phi,s}|/(2\pi P_0) = (C_\upsilon / \beta_0)[(\beta_0/4.7\times 10^4)^2 + 1]^{0.3}$ with $C_\upsilon = 40 \pm 30$ (and Scepi et al. 2018b peak $2 q_{\rm surface} \approx 75.5$), $\dot{M}_{\rm dw} = 4\pi r P_0 \Upsilon/\Omega$ gives $B_{z,\max}(R_{\rm out}) = 25.75 / 12.85 / 9.68 / 9.32\text{ G}$ (SS Cyg), $17.65 / 8.70 / 6.38 / 6.09\text{ G}$ (U Gem), and $14.51 / 6.34 / 3.69 / 3.38\text{ G}$ (VW Hyi) for $C_\upsilon = 10 / 40 / 70 / 75.5$—all below $B_{z,\min}^{\rm press}$, requiring inward concentration $B_z \propto r^{-p}$ with $p \ge 0.39\text{--}0.51$ (pressure/Scepi40) or $0.73\text{--}0.98$ (Scepi40/Scepi40). For a WD dipole $B_z = \mu/r^3$ satisfying both $\mu \ge B_{z,\min}^{\rm press}(2 R_{\rm WD})^3$ and non-truncation in outburst ($R_A(\dot{M}_{\rm out}) = [\mu^4/(2 G M_1 \dot{M}_{\rm out}^2)]^{1/7} \le R_{\rm WD}$), the viable dipolar window is $\mu \in [1.60\times 10^{29}, 1.13\times 10^{31}]\text{ G cm}^3$ ($B_{\rm surf} \in [0.97, 68.3]\text{ kG}$) in SS Cyg, $[2.84\times 10^{28}, 3.16\times 10^{30}]\text{ G cm}^3$ in U Gem, and $[6.06\times 10^{28}, 5.92\times 10^{30}]\text{ G cm}^3$ in VW Hyi. Yet in SS Cyg outburst ($r_{\rm mid} = 0.3 R_{\rm out}$, $T_c = 25{,}000\text{ K}$, $\Sigma = 100\text{ g cm}^{-2}$, Spitzer $R_m = 6.61\times 10^9$), a pure $\mu = 10^{30}\text{ G cm}^3$ dipole yields $B_z = 0.59\text{ G}$ and $\beta_{\rm outb} = 4.17\times 10^7$, confirming that $\alpha_{\rm hot} \approx 0.1\text{--}0.2$ requires convection-enhanced MRI (Hirose et al. 2014) or outburst flux advection (Scepi et al. 2020).

---

### 4. Closed-Form Wind Column Density, Carbon Photoionization Equilibrium, and C IV $\lambda\lambda 1548, 1551\text{ \AA}$ Sobolev Opacity

In a wind-driven zone $[R_{\rm WD}, r_w]$ with constant $f_w = 1$ and lever arm $\lambda > 3/2$, integrating $d\ln\dot{M}/d\ln r = \xi = [2(\lambda-1)]^{-1}$ gives $\dot{M}(r) = \dot{M}_{\rm in}(r/R_{\rm WD})^\xi$ and cumulative wind loss $\dot{M}_w/\dot{M}_{\rm in} = (r_w/R_{\rm WD})^\xi - 1$. Keeping $\dot{M}_w \le \dot{M}_{\rm in}$ across $r_w/R_{\rm WD} = 43.4$ (SS Cyg) requires $\lambda \ge 1 + \ln(r_w/R_{\rm WD})/(2\ln 2) = 3.719$. With local two-sided vertical mass flux $2\rho_w v_w = \dot{\Sigma}_w = \xi \dot{M}(r)/(2\pi r^2)$ and Blandford–Payne terminal speed $v_w(r) = \sqrt{2\lambda - 3}\,v_K(r) \propto r^{-1/2}$, the mean hydrogen density is $n_{H,w}(r) = \xi \dot{M}(r)/[4\pi \mu_H m_p r^2 v_w(r)] \propto r^{\xi - 3/2}$, integrating radially to:
$$N_{H,\rm wind} = \int_{R_{\rm WD}}^{r_w} n_{H,w}(r)\,dr = \frac{\xi\,\dot{M}_{\rm in}}{4\pi \mu_H m_p R_{\rm WD}\sqrt{2\lambda - 3}\,v_K(R_{\rm WD})}\,\frac{(r_w / R_{\rm WD})^{\xi - 1/2} - 1}{\xi - 1/2}.$$

**Why $N_{H,\rm wind}$ Alone Is Insufficient for Resonance-Line Invisibility:**
For a resonance line of wavelength $\lambda_0$ and oscillator strength $f_{lu}$, the Sobolev optical depth is (Long & Knigge 2002, Eq. 14):
$$\tau_{\rm Sob}(r) = \frac{\pi e^2}{m_e c}\,f_{lu}\lambda_0\,n_l(r)\,\left|\frac{dv}{ds}\right|^{-1} = K_{lu}\,[A_{\rm C}\,n_{H,w}(r)\,f_{\rm C\,IV}(r)]\,\left|\frac{dv}{ds}\right|^{-1},$$
with $A_{\rm C} = n_{\rm C}/n_{\rm H} = 2.884\times 10^{-4}$ (Asplund et al. 2021) and NIST ASD v5.12 (Accuracy Grade A) C IV doublet parameters $\lambda_0 = 1548.204\text{ \AA}$ ($f_{lu} = 0.190$) and $1550.784\text{ \AA}$ ($f_{lu} = 0.0952$). In quiescent SS Cyg at $\lambda = 5$ ($N_{H,\rm wind} = 3.68\times 10^{19}\text{ cm}^{-2}$), setting $f_{\rm C\,IV} = 1$ gives $\tau_{\rm col}(1548) = K_{1548} A_{\rm C} N_H / v_w(R_{\rm WD}) = 0.794$ and $\tau_{\rm Sob,\max}(1548) = 0.630$ for $|dv/ds| = v_w/r$ (or $1.89$ summed over the doublet with $|dv_w/dr| = \frac{1}{2}v_w/r$)—order unity! Thus $N_H$ alone cannot establish UV line invisibility without computing the C IV ion fraction $f_{\rm C\,IV}$.

**7-Stage Carbon Photoionization Equilibrium:**
Allowing micro-clumping of volume filling factor $f_{\rm cl} \in (0, 1]$ (local clump density $n_{H,\rm loc} = n_{H,w}/f_{\rm cl}$, electron density $n_e = 1.17\,n_{H,\rm loc}$ for ionized solar H + He; Matthews et al. 2015), adjacent carbon ionization stages C I–C VII satisfy local photoionization–recombination equilibrium at each radius $r \in [R_{\rm WD}, r_w]$:
$$\frac{n(\text{C}^{i+1})}{n(\text{C}^{i})} = \frac{\Gamma_i(r)}{n_e(r)\,\alpha_{{\rm tot},i+1}(T_e)}, \qquad \Gamma_i(r) = \int_{E_{{\rm th},i}}^{50\,\rm keV} \frac{L_E}{4\pi r^2 E}\,\sigma_{{\rm pi},i}(E)\,dE,$$
with outer-shell photoionization cross sections $\sigma_{{\rm pi},i}(E)$ from Verner, Ferland, Korista & Yakovlev (1996, Table 1) plus 1s K-shell contributions above $E_{\max}$ (also tested without K-shell), total radiative recombination rates $\alpha_{\rm RR}(T_e)$ from Badnell (2006, Table 1; cross-checked within $0.0\text{--}6.1\%$ against Verner & Ferland 1996 for C IV–C VI), and dielectronic recombination $\alpha_{\rm DR}(T_e)$ from Mazzotta et al. (1998, Table 1; retaining the physical $297.44\text{ eV}$ $1s\to 2p$ term for C VI). For SS Cyg's quiescent hard X-ray boundary layer ($L_X = 3\times 10^{31}\text{ erg s}^{-1}$, $k T_X = 8\text{ keV}$ bremsstrahlung; Wheatley, Mauche & Mattei 2003; Miller-Jones et al. 2013), solving H I and He II photoionization self-consistently verifies that the wind is optically thin to ionizing photons at $\lambda = 5$: $\tau_{\rm cont}(13.6\text{ eV}) = 4.64\times 10^{-3}$, $\tau_{\rm cont}(64.5\text{ eV}) = 1.41\times 10^{-3}$, and $\tau_T = 2.86\times 10^{-5} \ll 1$.

Defining the ionization parameter $\xi_{\rm ion}(r) \equiv L_{\rm ion}/(n_{H,\rm loc} r^2)$ over $13.6\text{ eV}\text{--}13.6\text{ keV}$ reveals two sharp regimes:
1. **Smooth ($f_{\rm cl} = 1$), fast ($\lambda \ge 5$) quiescent MHD winds are strongly overionized and UV-invisible:** In quiescent SS Cyg ($\lambda = 5$, $T_e = 3\times 10^4\text{ K}$), $\xi_{\rm ion}$ spans $1.9\times 10^3 \to 1.8\times 10^2\text{ erg cm s}^{-1}$, stripping carbon predominantly to C VI/C VII and suppressing the column-averaged C IV fraction to $\langle f_{\rm C\,IV}\rangle = 3.51\times 10^{-6}$. The resulting peak Sobolev depth is $\tau_{\rm Sob,\max}(1548) = 2.62\times 10^{-5}$ ($7.87\times 10^{-5}$ for the doublet with $|dv_w/dr| = \frac{1}{2}v_w/r$; $3.90\times 10^{-5}$ without K-shell; $2.05\times 10^{-4}$ at $T_e = 10^4\text{ K}$; $2.28\times 10^{-6}$ at $T_e = 10^5\text{ K}$; $1.67\times 10^{-7}$ using the full bolometric $L_{\rm BL} = 1.7\times 10^{32}\text{ erg s}^{-1}$). Across all four benchmark DNe at $\lambda = 5, f_{\rm cl} = 1$, $\tau_{\rm Sob,\max}(1548) = 2.58\times 10^{-5}$ (SS Cyg), $1.13\times 10^{-6}$ (U Gem), $1.83\times 10^{-5}$ (VW Hyi), and $6.35\times 10^{-10}$ (WZ Sge).
2. **Conditional detectability boundaries & outburst contrast:** UV invisibility breaks down if (i) strong micro-clumping ($f_{\rm cl} = 0.01$) or $100\times$ X-ray shielding lowers $\xi_{\rm ion}$ into $1.8\text{--}19$, raising $\langle f_{\rm C\,IV}\rangle = 0.061$ ($0.134$ at $10^4\text{ K}$) and $\tau_{\rm Sob,\max}(1548) = 0.077\text{--}0.116$ ($0.23\text{--}0.35$ doublet); (ii) gas sits in a slow launching base ($v_w = 0.2\,v_K$, $f_{\rm cl} = 1$), raising density and lowering velocity gradient to give $\tau_{\rm Sob,\max}(1548) = 2.49$ ($7.47$ doublet)—consistent with narrow quiescent C IV emission lines without fast blueshifted P-Cygni absorption; or (iii) the lever arm drops to $\lambda = 2$ ($\tau_{\rm Sob,\max} = 8.03$, though excluded globally by $\dot{M}_w/\dot{M}_{\rm in} = 5.59$). In SS Cyg outburst ($\dot{M}_{\rm out} = 10^{18}\text{ g s}^{-1}$, optically thick $L_{\rm EUV} = 5\times 10^{34}\text{ erg s}^{-1}$ at $20\text{ eV}$ plus $5\times 10^{30}\text{ erg s}^{-1}$ residual $8\text{ keV}$ X-rays; Wheatley et al. 2003), an unclumped $\lambda = 5$ wind is still overionized ($\tau_{\rm Sob} = 7.24\times 10^{-3}$), whereas clumping $f_{\rm cl} = 0.01$ raises $\tau_{\rm Sob,\max}(1548)$ to $0.748$ ($2.25$ doublet) and $\lambda = 2$ gives $37.5$ even unclumped—matching the known need for clumping ($f_{\rm cl} \sim 0.01\text{--}0.1$) or denser low-$\lambda$ outflows in high-state CV UV winds (Matthews et al. 2015; Scaringi, Knigge & de Martino 2026 §3).

## Verification

The self-contained Python 3 script `verify.py` (using only `numpy`, `scipy`, and stdlib; zero network calls; zero warnings under `python3 -I -W error`) independently verifies:
1. **Part 1A (Lemma 1 Bernoulli Dichotomy & Spruit, Matsuda, Inoue & Sawada 1987 Adiabatic Branch):** Direct 4-ODE verification of $w\mathcal{E}' = u\mathcal{E} \Rightarrow \mathcal{E}_{\rm fin} = \mathcal{E}_{\rm init}\exp(\int(u/w)\,d\psi)$ to $< 10^{-15}$ for $\mathcal{E} < 0$, $\mathcal{E} > 0$, and $\mathcal{E} \equiv 0$ (both $n_r = 1/2$ and $3/2$); exact analytic large-$m$ limits ($\sqrt{6}-1 = 1.449490$, $\sqrt{3} = 1.732051$); nonlinear $m = 2$ adiabatic ($\mathcal{E} \equiv 0$) BVP solutions reproducing SMIS87 Fig. 1 ($\gamma_{\max}(m=2, n_r=1/2) = 1.5949\text{--}1.5980$ vs $1.595$), Spruit (1987 p. 179: $M_1 = 1.3838$ at $\gamma = 1.370, \theta = 43.52^\circ$), and SMIS87 Fig. 3 ($n_r = 3/2$: $x = 0.1914$ at $\gamma = 1.35$, $x = 0.2221$ at $\gamma = 1.40$, cutoff $\gamma_{\max}(m=2) = 1.4100$); plus benchmark DN Bernoulli constants ($\mathcal{E} \in [-0.5000, -0.4991] < 0$) and SMIS87 Eq. (2b) adiabatic trapping rate $K$ ($K/\dot{M}_E = 1.09\text{--}4.86\times 10^5$, $\dot{M}_q/K = 5.30\times 10^{-12}\text{--}2.37\times 10^{-11}$).
2. **Part 1B (Isothermal Spiral-Shock Asymptotics & HLF16 Comparison):** Exact Homoclinic–Melnikov integrals ($I_{1/w} = 2\pi/m$ to $<10^{-10}$), unified nonlinear BVP sweep from HLF16's thick-disc regime ($T_0 = 0.18\text{--}0.012$, $\mathcal{M} = 2.36\text{--}9.13$) to $\mathcal{M} = 10^6$, exact identity $\alpha_{\rm HLF} = \frac{3}{2}\langle v\rangle_\Sigma \alpha_{\rm eff}$ ($<10^{-6}$ for $\mathcal{M} \le 10^3$), HLF16 Fig. 4 benchmark ($T_0 = 0.17 \Rightarrow B = 0.99958, \theta = 44.99^\circ$), steep thick-disc slopes for $m = 2, 3, 4$, convergence to $C_\alpha(\mathrm{SS})$ and $C_\alpha(\mathrm{HLF})$ ($+0.057\%$ at $\mathcal{M}=10^6$ for $m=2$; $+0.350\%$ and $+0.422\%$ at $\mathcal{M}=10^5$ for $m=3, 4$), and benchmark DN $\alpha_{\rm eff}$ and $\alpha_{\rm HLF}$ vs naive $\mathcal{M}^{-3}$ extrapolations.
3. **Part 2 (Non-Ideal MHD & X-Rays):** Wardle & Salmeron (2012) dispersion checks, exact pure-Ohmic linear stability thresholds $(\Lambda_{O,\rm crit}, R_{m,\rm crit})$ for both $k_z H \ge \pi$ and $k_z H \ge 2\pi$ across $\beta_0 = 10^3\text{--}10^6$, exact linear quenching temperatures $T_{\rm quench}(r, \beta_0)$ in SS Cyg, explicit verification of positive growth at $T_c = 3000\text{ K}$ ($r = 3\times 10^9$ and $10^{10}\text{ cm}$), inner ($2 R_{\rm WD}$) vs mid-disk ($0.3 R_{\rm out}$) linear stability across all four benchmarks, WZ Sge midplane dead-zone check and wind-base X-ray coupling restoration, and layered X-ray MRI upper bounds.
4. **Part 3 (Hybrid Wind Bounds & Model-Dependent Uniform-$B_z$):** Cold-branch thermal dichotomy, inner pressure bounds with $\Sigma_{\rm in} \in [10, 50]\text{ g cm}^{-2}$ sensitivity, unconditional Cauchy–Schwarz Joule bounds without vs with X-rays, model-dependent outer $B_{z,\max}$ across $\gamma_B = 1$ (including exact $\gamma_{B,\rm crit}$, confirming VW Hyi $\gamma_{B,\rm crit} = 1.966 > 1$) and Lesur/Scepi ($C_\upsilon = 10, 40, 70, 75.5$), radial concentration slopes, dipolar windows, and outburst ideal-MHD / $\beta_{\rm outb}$ consistency.
5. **Part 4 (Carbon Photoionization & C IV Opacity):** Badnell (2006) vs Verner & Ferland (1996) RR cross-checks ($<8\%$), closed-form $N_{H,\rm wind}(\lambda, \dot{M})$ and $\lambda \ge 3.719$ mass bound, optically thin continuum check at $\lambda = 5$, confirmation that $f_{\rm C\,IV} = 1$ gives $\tau_{\rm Sob} \sim O(1)$, full 7-stage Carbon photoionization and C IV $\lambda 1548/1551\text{ \AA}$ Sobolev opacity across $\lambda = 2\text{--}50$, 12 sensitivity cases, and all four benchmark DNe in quiescence.

Verbatim output of `python3 -I -W error verify.py`:

```text
================================================================================================
PC-000081 VERIFICATION SUITE (REV 2): ANGULAR-MOMENTUM TRANSPORT IN WHITE DWARF DISKS
================================================================================================

[PART 1A] LEMMA 1 BERNOULLI DICHOTOMY & SPRUIT, MATSUDA, INOUE & SAWADA (1987) ADIABATIC BRANCH
  1. Direct 4-ODE verification of w*E' = u*E => E_fin = E_init * exp(int (u/w) dpsi):
    Cold thin DN (E < 0, M=100, g=5/3, n_r=1/2): E0=-0.499850, I_uw=-4.307e-06, |Ef-E0*exp(I_uw)|/|E0|=0.00e+00
    Cold thin DN (E < 0, M=200, g=1.4, n_r=3/2): E0=-0.500012, I_uw=-1.853e-06, |Ef-E0*exp(I_uw)|/|E0|=4.44e-16
    Hot unbound  (E > 0, g=1.4, n_r=3/2)       : E0=+0.412500, I_uw=-3.517e-03, |Ef-E0*exp(I_uw)|/|E0|=2.69e-16
    Zero-Bernoulli (E = 0, g=1.35, n_r=3/2)    : E0=-1.11e-16, I_uw=-1.047e-03, max|E(psi)|=4.44e-16

  2. Exact Zero-Bernoulli (E = 0) Adiabatic Spiral-Shock Branch (Spruit 1987; SMIS87):
     Large-m analytic cutoffs: n_r=3/2 (H ~ r): gamma_max = sqrt(6)-1 = 1.449490 (~1.45); n_r=1/2 (const h): gamma_max = sqrt(3) = 1.732051
     Exact nonlinear m = 2 adiabatic BVP (n_r = 3/2, constant H/r; SMIS87 Fig. 3 / Spruit87 Fig. 2):
       gamma=1.100: B=3.06320 (theta=71.92 deg), M1=1.2200, x=<c_iso^2/vK^2>=0.0512 (M_iso=4.42, H/r=0.226), alpha_eff=4.6528e-03, dS>1:1.0010
       gamma=1.200: B=1.67443 (theta=59.15 deg), M1=1.3062, x=<c_iso^2/vK^2>=0.1051 (M_iso=3.08, H/r=0.324), alpha_eff=1.1703e-02, dS>1:1.0048
       gamma=1.350: B=0.56827 (theta=29.61 deg), M1=1.3075, x=<c_iso^2/vK^2>=0.1914 (M_iso=2.29, H/r=0.438), alpha_eff=1.3213e-02, dS>1:1.0080
       gamma=1.400: B=0.14509 (theta= 8.26 deg), M1=1.1347, x=<c_iso^2/vK^2>=0.2221 (M_iso=2.12, H/r=0.471), alpha_eff=1.5656e-03, dS>1:1.0010
       m=2 cutoff (theta=0.2 deg): gamma_max(m=2, n_r=3/2) = 1.41001 < sqrt(6)-1 = 1.44949
     Exact nonlinear m = 2 adiabatic BVP (n_r = 1/2, 2D const-h; SMIS87 Fig. 1 / Spruit87 p. 179):
       gamma=1.100: B=3.22327 (theta=72.76 deg), M1=1.2190, x=<c_iso^2/vK^2>=0.0487 (M_iso=4.53, H/r=0.221), alpha_eff=4.4596e-03, dS>1:1.0010
       gamma=1.370: B=0.94967 (theta=43.52 deg), M1=1.3838, x=<c_iso^2/vK^2>=0.1688 (M_iso=2.43, H/r=0.411), alpha_eff=1.9084e-02, dS>1:1.0146
       gamma=1.500: B=0.45563 (theta=24.50 deg), M1=1.3106, x=<c_iso^2/vK^2>=0.2217 (M_iso=2.12, H/r=0.471), alpha_eff=1.1311e-02, dS>1:1.0110
       m=2 cutoff: theta=1.0 deg -> gamma=1.59487, theta=0.2 deg -> gamma=1.59803 (SMIS87 p. 519: 1.595; m->inf: sqrt(3)=1.73205)

  3. Why Real Dwarf Nova Disks Lie Strictly in Lemma 1's Cold, Negative-Bernoulli (E < 0) Regime:
     Outburst   (M= 36.6.. 80.2, gamma=5/3): E in [-0.499806, -0.499067] < 0; gamma_req(E=0) in [1.0003109, 1.0014925]
     Quiescence (M=156.4..553.1, gamma=7/5): E in [-0.499993, -0.499908] < 0; gamma_req(E=0) in [1.0000065, 1.0000818]
     Quiescence (M=156.4..553.1, gamma=1.1): E in [-0.499968, -0.499601] < 0; gamma_req(E=0) in [1.0000065, 1.0000818]
     SMIS87 Eq. (2b) adiabatic threshold K (SS Cyg, r0=1e10 cm, gamma=1.4, mu=1.5):
       kappa=0.05 cm^2/g: K=5.66e+26 g/s, Mdot_E=5.21e+21 g/s, K/Mdot_E=1.09e+05, Mdot_q/K=5.30e-12
       kappa=1.00 cm^2/g: K=1.27e+26 g/s, Mdot_E=2.61e+20 g/s, K/Mdot_E=4.86e+05, Mdot_q/K=2.37e-11

[PART 1B] EXACT ISOTHERMAL SPIRAL-SHOCK ASYMPTOTICS & HENNEBELLE, LESUR & FROMANG (2016)
  m=2: b_inf=0.8521507668, w_max=1.08052988, J_M=0.0085130450, C_1=0.27428936, C_f=0.25260341, C_alpha(SS)=3.89254117e-03, C_alpha(HLF)=5.83881175e-03
  m=3: b_inf=0.9371109725, w_max=1.03259091, J_M=0.0011510650, C_1=0.12801848, C_f=0.31270020, C_alpha(SS)=5.93629727e-04, C_alpha(HLF)=8.90444590e-04
  m=4: b_inf=0.9651244169, w_max=1.01778562, J_M=0.0002749041, C_1=0.07712127, C_f=0.35251979, C_alpha(SS)=1.73044921e-04, C_alpha(HLF)=2.59567381e-04

  Unified m = 2 BVP: HLF16 Thick-Disc Regime (T0=0.18..0.012, M=2.36..9.13) -> Thin-Disc Limit (M=1e6):
         T0 |        M |         B |      B/M |     M1-1 |  a_eff(SS) |      a_HLF | HLF/SS | -dln(aH)/dlnM | dln(aH)/dlnT0
   1.80e-01 |     2.36 |    0.9113 |  0.38664 |  1.04263 |  8.794e-02 |  1.088e-01 | 1.2374 |        -0.014 |        -0.007
   1.70e-01 |     2.43 |    0.9996 |  0.41214 |  1.03721 |  8.669e-02 |  1.089e-01 | 1.2558 |         0.905 |         0.453
   1.50e-01 |     2.58 |    1.2041 |  0.46635 |  0.99046 |  7.753e-02 |  1.002e-01 | 1.2923 |         2.492 |         1.246
   1.00e-01 |     3.16 |    1.8975 |  0.60003 |  0.76017 |  4.092e-02 |  5.619e-02 | 1.3734 |         2.913 |         1.456
   6.00e-02 |     4.08 |    2.8278 |  0.69266 |  0.55312 |  1.848e-02 |  2.638e-02 | 1.4279 |         2.833 |         1.416
   4.00e-02 |     5.00 |    3.6768 |  0.73536 |  0.44520 |  1.056e-02 |  1.535e-02 | 1.4529 |         2.543 |         1.271
   2.40e-02 |     6.45 |    4.9661 |  0.76935 |  0.34972 |  5.590e-03 |  8.229e-03 | 1.4722 |         2.304 |         1.152
   1.20e-02 |     9.13 |    7.2722 |  0.79663 |  0.26258 |  2.579e-03 |  3.833e-03 | 1.4863 |         2.175 |         1.088
   1.00e-02 |    10.00 |    8.0164 |  0.80164 |  0.24502 |  2.134e-03 |  3.176e-03 | 1.4886 |         1.881 |         0.941
   2.50e-03 |    20.00 |   16.5012 |  0.82506 |  0.15414 |  5.854e-04 |  8.764e-04 | 1.4972 |         1.675 |         0.838
   4.00e-04 |    50.00 |   41.9229 |  0.83846 |  0.09420 |  1.428e-04 |  2.142e-04 | 1.4995 |         1.445 |         0.722
   1.00e-04 |   100.00 |   84.3684 |  0.84368 |  0.06874 |  5.710e-05 |  8.565e-05 | 1.4999 |         1.235 |         0.617
   1.11e-05 |   300.00 |  254.4461 |  0.84815 |  0.04421 |  1.563e-05 |  2.345e-05 | 1.5000 |         1.128 |         0.564
   1.00e-06 |  1000.00 |  850.3975 |  0.85040 |  0.02847 |  4.255e-06 |  6.382e-06 | 1.5000 |         1.049 |         0.525
   1.00e-08 | 10000.00 | 8517.9022 |  0.85179 |  0.01287 |  3.946e-07 |  5.919e-07 | 1.5000 |         1.019 |         0.509
   1.00e-10 | 100000.00 | 85207.6145 |  0.85208 |  0.00593 |  3.903e-08 |  5.855e-08 | 1.5000 |         1.003 |         0.501
   1.00e-12 | 1000000.00 | 852135.1349 |  0.85214 |  0.00275 |  3.895e-09 |  5.842e-09 | 1.5000 |         1.001 |         0.500
  HLF16 Fig. 4 benchmark (T0=0.17, M=2.4254): B=0.99958 (theta=44.99 deg), alpha_HLF(Eq.40)=0.1089, 1.5*a_eff(Keplerian stress)=0.1300 (HLF16 Fig.3/4: B=1.0, theta~45 deg, log10(a)~-0.88 at T0=0.18 -> -0.880).
  High-M convergence (m=2, M=1e6): B/M=0.85213513 (limit 0.85215077), (M1-1)M^1/3=0.274718 (limit 0.274289), a_shk*M=3.89475e-03 (limit 3.89254e-03, err=+0.057%).

  HLF16 Thick-Disc Interval Slopes (T0 = 0.012..0.15, M = 2.58..9.13) & Thin-Disc Verification (m = 3, 4):
    m=2 thick-disc range: alpha_HLF(T0=0.012)=3.833e-03 -> alpha_HLF(T0=0.15)=1.002e-01 (slope T0^1.29 = M^-2.58)
    m=3 at M=100,000: B/M=0.93706948 (limit 0.93711097), a_shk*M=5.957051e-04 (limit 5.936297e-04, err=+0.350%)
    m=3 thick-disc range: alpha_HLF(T0=0.012)=8.353e-04 -> alpha_HLF(T0=0.15)=2.189e-02 (slope T0^1.29 = M^-2.59)
    m=4 at M=100,000: B/M=0.96509648 (limit 0.96512442), a_shk*M=1.737758e-04 (limit 1.730449e-04, err=+0.422%)
    m=4 thick-disc range: alpha_HLF(T0=0.012)=3.392e-04 -> alpha_HLF(T0=0.15)=9.762e-03 (slope T0^1.33 = M^-2.66)

  Nonlinear Spiral-Shock Transport Across Benchmark Dwarf Novae (m = 2; SS alpha_eff & HLF16 alpha_HLF):
  SS Cyg: Quiesc M_mid=285.6 (a_SS=1.65e-05, a_HLF=2.48e-05,  198x > M^-3 extrap), M_out=156.4 (a_SS=3.31e-05, a_HLF=4.96e-05)
          Outb   M_mid= 51.7 (a_SS=1.36e-04, a_HLF=2.04e-04), M_out= 36.6 (a_SS=2.24e-04, a_HLF=3.36e-04)
  U Gem : Quiesc M_mid=365.7 (a_SS=1.25e-05, a_HLF=1.88e-05,  316x > M^-3 extrap), M_out=200.3 (a_SS=2.48e-05, a_HLF=3.71e-05)
          Outb   M_mid= 66.2 (a_SS=9.73e-05, a_HLF=1.46e-04), M_out= 46.8 (a_SS=1.57e-04, a_HLF=2.35e-04)
  VW Hyi: Quiesc M_mid=419.3 (a_SS=1.08e-05, a_HLF=1.62e-05,  409x > M^-3 extrap), M_out=229.7 (a_SS=2.12e-05, a_HLF=3.17e-05)
          Outb   M_mid= 71.2 (a_SS=8.83e-05, a_HLF=1.32e-04), M_out= 50.4 (a_SS=1.41e-04, a_HLF=2.12e-04)
  WZ Sge: Quiesc M_mid=553.1 (a_SS=7.99e-06, a_HLF=1.20e-05,  695x > M^-3 extrap), M_out=302.9 (a_SS=1.55e-05, a_HLF=2.32e-05)
          Outb   M_mid= 80.2 (a_SS=7.57e-05, a_HLF=1.13e-04), M_out= 56.7 (a_SS=1.20e-04, a_HLF=1.80e-04)

[PART 2] NON-IDEAL MHD, EXACT LINEAR MRI QUENCHING BOUNDARY & BOUNDARY-LAYER X-RAYS
  Wardle & Salmeron (2012) dispersion checks: Ideal s_max/Om=0.75000; chi_H=-2.01 -> 2.14e-12, chi_H=-1.99 -> 0.06134; aligned HSI (LO=0.1, LH=+0.1) -> 0.34712

  Exact Pure-Ohmic Linear Stability Thresholds (K_crit = K_min; Lambda_O < 1 slows, Lambda_O <= LO_crit quenches):
    beta0=  1e+03: [k_z H >= pi]  LO_crit=0.08138, Rm_crit=  40.69 | [k_z H >= 2pi, Jin96/Scepi18b] LO_crit=0.16441, Rm_crit=  82.20
    beta0=  1e+04: [k_z H >= pi]  LO_crit=0.02566, Rm_crit= 128.30 | [k_z H >= 2pi, Jin96/Scepi18b] LO_crit=0.05137, Rm_crit= 256.85
    beta0=  1e+05: [k_z H >= pi]  LO_crit=0.00811, Rm_crit= 405.59 | [k_z H >= 2pi, Jin96/Scepi18b] LO_crit=0.01623, Rm_crit= 811.26
    beta0=  1e+06: [k_z H >= pi]  LO_crit=0.00257, Rm_crit=1282.55 | [k_z H >= 2pi, Jin96/Scepi18b] LO_crit=0.00513, Rm_crit=2565.13

  Exact Linear Quenching Temperature T_quench [K] in SS Cyg Midplane (Sigma = 100*(r/1e10)^1.1 g/cm^2):
    beta0 = 1e+03:
      r=1.38e+09 cm: [k_z H >= pi] O=2823K, H(+)=2787K, H(-)=2861K | [k_z H >= 2pi] O=3037K
      r=3.00e+09 cm: [k_z H >= pi] O=2499K, H(+)=2464K, H(-)=2535K | [k_z H >= 2pi] O=2668K
      r=1.00e+10 cm: [k_z H >= pi] O=2094K, H(+)=2064K, H(-)=2126K | [k_z H >= 2pi] O=2221K
      r=3.00e+10 cm: [k_z H >= pi] O=1832K, H(+)=1806K, H(-)=1860K | [k_z H >= 2pi] O=1922K
    beta0 = 1e+04:
      r=1.38e+09 cm: [k_z H >= pi] O=3197K, H(+)=3146K, H(-)=3249K | [k_z H >= 2pi] O=3477K
      r=3.00e+09 cm: [k_z H >= pi] O=2784K, H(+)=2741K, H(-)=2828K | [k_z H >= 2pi] O=2990K
      r=1.00e+10 cm: [k_z H >= pi] O=2311K, H(+)=2270K, H(-)=2353K | [k_z H >= 2pi] O=2463K
      r=3.00e+10 cm: [k_z H >= pi] O=1985K, H(+)=1951K, H(-)=2020K | [k_z H >= 2pi] O=2094K
    beta0 = 1e+05:
      r=1.38e+09 cm: [k_z H >= pi] O=3666K, H(+)=3611K, H(-)=3720K | [k_z H >= 2pi] O=3945K
      r=3.00e+09 cm: [k_z H >= pi] O=3151K, H(+)=3093K, H(-)=3212K | [k_z H >= 2pi] O=3428K
      r=1.00e+10 cm: [k_z H >= pi] O=2569K, H(+)=2522K, H(-)=2616K | [k_z H >= 2pi] O=2741K
      r=3.00e+10 cm: [k_z H >= pi] O=2176K, H(+)=2132K, H(-)=2223K | [k_z H >= 2pi] O=2316K

  SS Cyg Midplane Non-Ideal MHD Profile (beta0 = 1e4, k_z H >= pi, self-consistent rho0/mu_gas):
    r=3e+09 T=2000K: xe=1.58e-08 (K+ ), Rm=2.93e+00, LO=5.86e-04, LH=3.78e-02, etaH/etaO=1.55e-02 | s/Om: O=-0.0006, H(+)=-0.0006, H(-)=-0.0006 [QUENCHED]
    r=3e+09 T=2700K: xe=4.35e-07 (Na+), Rm=9.34e+01, LO=1.87e-02, LH=1.14e+00, etaH/etaO=1.64e-02 | s/Om: O=-0.0008, H(+)=-0.0008, H(-)=-0.0008 [QUENCHED]
    r=3e+09 T=2800K: xe=6.24e-07 (Na+), Rm=1.36e+02, LO=2.73e-02, LH=1.66e+00, etaH/etaO=1.64e-02 | s/Om: O=+0.0045, H(+)=+0.0153, H(-)=-0.0006 [SLOWED (LO<1)]
    r=3e+09 T=3000K: xe=1.17e-06 (Na+), Rm=2.65e+02, LO=5.29e-02, LH=3.23e+00, etaH/etaO=1.64e-02 | s/Om: O=+0.0395, H(+)=+0.0456, H(-)=+0.0333 [SLOWED (LO<1)]
    r=1e+10 T=2000K: xe=1.98e-08 (K+ ), Rm=2.23e+01, LO=4.47e-03, LH=2.27e-01, etaH/etaO=1.97e-02 | s/Om: O=-0.0025, H(+)=-0.0025, H(-)=-0.0026 [QUENCHED]
    r=1e+10 T=2300K: xe=1.01e-07 (K+ ), Rm=1.22e+02, LO=2.44e-02, LH=1.20e+00, etaH/etaO=2.03e-02 | s/Om: O=-0.0006, H(+)=+0.0105, H(-)=-0.0006 [QUENCHED]
    r=1e+10 T=2800K: xe=7.57e-07 (Na+), Rm=1.01e+03, LO=2.01e-01, LH=9.68e+00, etaH/etaO=2.08e-02 | s/Om: O=+0.1425, H(+)=+0.1492, H(-)=+0.1357 [SLOWED (LO<1)]
    r=1e+10 T=3000K: xe=1.39e-06 (Na+), Rm=1.91e+03, LO=3.83e-01, LH=1.85e+01, etaH/etaO=2.07e-02 | s/Om: O=+0.2427, H(+)=+0.2479, H(-)=+0.2376 [SLOWED (LO<1)]
    r=1e+10 T=3500K: xe=4.68e-06 (Na+), Rm=6.91e+03, LO=1.38e+00, LH=6.91e+01, etaH/etaO=2.00e-02 | s/Om: O=+0.4862, H(+)=+0.4877, H(-)=+0.4847 [ACTIVE (LO>=1)]
    r=3e+10 T=2000K: xe=2.43e-08 (K+ ), Rm=1.42e+02, LO=2.84e-02, LH=1.16e+00, etaH/etaO=2.45e-02 | s/Om: O=+0.0075, H(+)=+0.0225, H(-)=-0.0005 [SLOWED (LO<1)]
    r=3e+10 T=3000K: xe=1.62e-06 (Na+), Rm=1.16e+04, LO=2.31e+00, LH=9.07e+01, etaH/etaO=2.55e-02 | s/Om: O=+0.5658, H(+)=+0.5668, H(-)=+0.5648 [ACTIVE (LO>=1)]

  Benchmark Quiescent Midplane Linear MRI Stability (beta0 = 1e4; inner 2 R_wd vs mid-disk 0.3 R_out):
    SS Cyg 2 R_wd    (r=1.38e+09, Tc=2800K): Rm=2.98e+01, LO=5.95e-03 | s(pi)=-0.0022, s(2pi)=-0.0060 -> DEAD (linearly quenched)
    SS Cyg 0.3 R_out (r=1.19e+10, Tc=2800K): Rm=1.44e+03, LO=2.89e-01 | s(pi)=+0.1945, s(2pi)=+0.1945 -> LINEARLY GROWING (resistively slowed, Rm < Rm_cool)
    U Gem  2 R_wd    (r=7.70e+08, Tc=2800K): Rm=6.47e+00, LO=1.29e-03 | s(pi)=-0.0013, s(2pi)=-0.0013 -> DEAD (linearly quenched)
    U Gem  0.3 R_out (r=1.07e+10, Tc=2800K): Rm=8.88e+02, LO=1.78e-01 | s(pi)=+0.1272, s(2pi)=+0.1273 -> LINEARLY GROWING (resistively slowed, Rm < Rm_cool)
    VW Hyi 2 R_wd    (r=1.54e+09, Tc=2600K): Rm=1.89e+01, LO=3.77e-03 | s(pi)=-0.0027, s(2pi)=-0.0038 -> DEAD (linearly quenched)
    VW Hyi 0.3 R_out (r=5.49e+09, Tc=2600K): Rm=1.43e+02, LO=2.86e-02 | s(pi)=+0.0078, s(2pi)=-0.0072 -> MARGINAL (pi:+ / 2pi:-)
    WZ Sge 2 R_wd    (r=1.32e+09, Tc=2000K): Rm=5.26e-01, LO=1.05e-04 | s(pi)=-0.0001, s(2pi)=-0.0001 -> DEAD (linearly quenched)
    WZ Sge 0.3 R_out (r=5.19e+09, Tc=2000K): Rm=5.05e+00, LO=1.01e-03 | s(pi)=-0.0010, s(2pi)=-0.0010 -> DEAD (linearly quenched)

  WZ Sge Wind-Base Coupling (r=5e9 cm, Tc=2000K, Tsurf=1300K, Bz=28G, z_w=4.20H):
    Midplane (Tc=2000K):      beta0=10238, Rm=4.66, LO=9.11e-04, s_mid/Om=-0.0009 (LINEARLY DEAD)
    Pure thermal (L_X=0):     LO_w=5.03e-01, LH_w=5.22e-03, LA_w=1.36e-02 (DECOUPLED)
    With X-rays (L_X=3e29):   LO_w=3.26e+03, LH_w=4.33e+01, LA_w=1.09e+02 (COUPLED)
    Critical X-ray luminosity: L_X,crit(LA_w=1) = 2.52e+25 erg/s, L_X,crit(LH_w=1) = 1.61e+26 erg/s

  Layered X-Ray MRI Upper Bound (Sigma_active <= 9.35 g/cm^2, alpha_active = 0.05):
    SS Cyg: at 2 R_wd -> 1.40e+12 g/s (4.68e-04*Mdot_q) | at 0.3 R_out -> 3.54e+13 g/s (1.18e-02*Mdot_q)
    U Gem : at 2 R_wd -> 4.79e+11 g/s (4.79e-04*Mdot_q) | at 0.3 R_out -> 2.50e+13 g/s (2.50e-02*Mdot_q)
    VW Hyi: at 2 R_wd -> 1.56e+12 g/s (1.56e-03*Mdot_q) | at 0.3 R_out -> 1.05e+13 g/s (1.05e-02*Mdot_q)
    WZ Sge: at 2 R_wd -> 9.18e+11 g/s (9.18e-02*Mdot_q) | at 0.3 R_out -> 7.14e+12 g/s (7.14e-01*Mdot_q)

[PART 3] HYBRID WIND CONSERVATION BOUNDS, CAUCHY-SCHWARZ JOULE BOUND & MODEL-DEPENDENT UNIFORM-Bz

  SS Cyg (R_wd=6.92e8 cm, r_in=2R_wd=1.38e9 cm, R_out=3.96e10 cm):
    Thermal dichotomy: r_viol=8.43e9 cm (12.2 R_wd), f_w,min(2R_wd)=0.98494 [5000-6500K: 0.99168..0.97625], eps_J,max=0.0132
    Inner Bz bounds:   Bz_min^press= 60.4 G [Sig_in=10..50: 85.0..38.4 G] | Bz_min^Joule(noX)= 53.7 G (2x_sv: 89.3G) -> w/X= 1.6 G | Bz_Scepi=147.8 G
    Outer Bz (model-dep): Bz_max(|Bphi/Bz|=1)= 40.7 G => |Bphi/Bz|_crit= 0.454 | Lesur/Scepi(C=10/40/70/75.5)=25.75/12.85/9.68/9.32 G
    Flux gradient & dipole: p_min(press/Sc40)=0.46, p_min(Sc40/Sc40)=0.73 | mu in [1.60e+29, 1.13e+31] G cm^3 (B_surf in [0.97, 68.3] kG)

  U Gem (R_wd=3.85e8 cm, r_in=2R_wd=0.77e9 cm, R_out=3.58e10 cm):
    Thermal dichotomy: r_viol=6.67e9 cm (17.3 R_wd), f_w,min(2R_wd)=0.99474 [5000-6500K: 0.99709..0.99170], eps_J,max=0.0046
    Inner Bz bounds:   Bz_min^press= 62.3 G [Sig_in=10..50: 87.8..39.5 G] | Bz_min^Joule(noX)=304.5 G (2x_sv:513.6G) -> w/X= 5.4 G | Bz_Scepi=195.8 G
    Outer Bz (model-dep): Bz_max(|Bphi/Bz|=1)= 27.9 G => |Bphi/Bz|_crit= 0.201 | Lesur/Scepi(C=10/40/70/75.5)=17.65/8.70/6.38/6.09 G
    Flux gradient & dipole: p_min(press/Sc40)=0.51, p_min(Sc40/Sc40)=0.81 | mu in [2.84e+28, 3.16e+30] G cm^3 (B_surf in [1.00, 110.8] kG)

  VW Hyi (R_wd=7.71e8 cm, r_in=2R_wd=1.54e9 cm, R_out=1.83e10 cm):
    Thermal dichotomy: r_viol=5.60e9 cm (7.3 R_wd), f_w,min(2R_wd)=0.92846 [5000-6500K: 0.96049..0.88715], eps_J,max=0.0629
    Inner Bz bounds:   Bz_min^press= 16.5 G [Sig_in=10..50: 23.3..10.5 G] | Bz_min^Joule(noX)= 17.7 G (2x_sv: 30.4G) -> w/X= 0.4 G | Bz_Scepi= 72.0 G
    Outer Bz (model-dep): Bz_max(|Bphi/Bz|=1)= 23.1 G => |Bphi/Bz|_crit= 1.966 | Lesur/Scepi(C=10/40/70/75.5)=14.51/6.34/3.69/3.38 G
    Flux gradient & dipole: p_min(press/Sc40)=0.39, p_min(Sc40/Sc40)=0.98 | mu in [6.06e+28, 5.92e+30] G cm^3 (B_surf in [0.26, 25.8] kG)

  WZ Sge (R_wd=6.61e8 cm, r_in=2R_wd=1.32e9 cm, R_out=1.73e10 cm):
    Thermal dichotomy: r_viol=1.28e9 cm (1.9 R_wd), f_w,min(2R_wd)=0.00000 [5000-6500K: 0.00000..0.00000], eps_J,max=1.0000
    Inner Bz bounds:   Bz_min^press=  0.2 G [Sig_in=10..50: 0.3..0.2 G] | Bz_min^Joule(noX)=  1.4 G (2x_sv:  2.0G) -> w/X= 0.0 G | Bz_Scepi=  4.0 G
    Outer Bz (model-dep): Bz_max(|Bphi/Bz|=1)= 11.6 G => |Bphi/Bz|_crit=2281.320 | Lesur/Scepi(C=10/40/70/75.5)=6.03/1.20/0.59/0.54 G
    Flux gradient & dipole: p_min(press/Sc40)=0.00, p_min(Sc40/Sc40)=0.47 | mu in [5.62e+26, 3.34e+30] G cm^3 (B_surf in [0.00, 23.1] kG)

  Outburst Consistency (SS Cyg, r_mid=1.19e+10 cm, Tc=25,000K, Sigma=100 g/cm^2):
    Spitzer ideal-MHD check: x_e=1.0660, Rm_outb=6.61e+09 >> 1e4 | Pure dipole (mu=1e30) Bz=0.59 G -> beta_outb=4.17e+07

[PART 4] MHD WIND COLUMN DENSITY, CARBON PHOTOIONIZATION & C IV 1548/1551 A LINE OPACITY
  SS Cyg (R_wd=6.92e+08 cm, r_w=3.0e+10 cm, r_w/R_wd=43.4; mass bound lambda >= 3.719):
    lam | Mdot_w/Min |  v_w(Rwd) |    N_H(q) | tau_f1(q) | xi_q(Rin..Rout) | <f_CIV>_q | tau_Sob_q | N_H(outb) | tau_Sob_o
    2.0 |     5.5863 |   3943 km/s |  7.27e+20 |  7.25e+01 | 1.8e+02..4.2e+00 |  2.25e-02 |  8.03e+00 |  2.42e+23 |  3.75e+01
    3.0 |     1.5664 |   6829 km/s |  1.36e+20 |  4.71e+00 | 6.4e+02..3.8e+01 |  2.65e-04 |  1.29e-02 |  4.53e+22 |  2.73e-01
    5.0 |     0.6020 |  10431 km/s |  3.68e+19 |  6.30e-01 | 1.9e+03..1.8e+02 |  3.51e-06 |  2.62e-05 |  1.23e+22 |  7.24e-03
   10.0 |     0.2330 |  16256 km/s |  9.50e+18 |  8.87e-02 | 6.8e+03..8.4e+02 |  4.26e-08 |  4.50e-08 |  3.17e+21 |  1.98e-04
   20.0 |     0.1043 |  23982 km/s |  2.93e+18 |  1.73e-02 | 2.1e+04..2.9e+03 |  1.06e-09 |  2.15e-10 |  9.77e+20 |  8.05e-06
   50.0 |     0.0392 |  38830 km/s |  6.87e+17 |  2.41e-03 | 8.9e+04..1.3e+04 |  1.24e-11 |  3.46e-13 |  2.29e+20 |  9.93e-08
  Quiescent SS Cyg (lambda=5, N_H=3.68e+19 cm^-2) continuum check: tau(13.6eV)=4.64e-03, tau(64.5eV)=1.41e-03, tau_T=2.86e-05 (optically thin).
  If f_CIV=1: tau_col(1548)=0.794, tau_Sob_max(1548)=0.630 (doublet w/ |dv/dr|=0.5 v_w/r: 1.89) -> O(1), proving N_H alone is insufficient.

  C IV 1548 A Sensitivity in Quiescent SS Cyg (lambda = 5, N_H = 3.68e19 cm^-2) & Outburst Clumping:
    Quiesc fiducial (L_X=3e31, 8keV, Te=3e4, f_cl=1)       : xi=1.9e+03..1.8e+02, <f_CIV>=3.51e-06, tau_Sob(1548)=2.62e-05, tau_dbl(2r/vw)=7.87e-05
    Quiesc no K-shell (outer shell only, Te=3e4, f_cl=1)   : xi=1.9e+03..1.8e+02, <f_CIV>=5.23e-06, tau_Sob(1548)=3.90e-05, tau_dbl(2r/vw)=1.17e-04
    Quiesc cooler gas (L_X=3e31, 8keV, Te=1e4, f_cl=1)     : xi=1.9e+03..1.8e+02, <f_CIV>=2.89e-05, tau_Sob(1548)=2.05e-04, tau_dbl(2r/vw)=6.17e-04
    Quiesc hotter gas (L_X=3e31, 8keV, Te=1e5, f_cl=1)     : xi=1.9e+03..1.8e+02, <f_CIV>=2.97e-07, tau_Sob(1548)=2.28e-06, tau_dbl(2r/vw)=6.85e-06
    Quiesc bolometric BL (L_BL=1.7e32, 8keV, Te=3e4)       : xi=1.1e+04..1.0e+03, <f_CIV>=2.15e-08, tau_Sob(1548)=1.67e-07, tau_dbl(2r/vw)=5.03e-07
    Quiesc 100x X-ray shielded (3e29, 8keV, Te=3e4)        : xi=1.9e+01..1.8e+00, <f_CIV>=6.11e-02, tau_Sob(1548)=7.74e-02, tau_dbl(2r/vw)=2.33e-01
    Quiesc clumped f_cl=0.1 (L_X=3e31, Te=3e4)             : xi=1.9e+02..1.8e+01, <f_CIV>=1.51e-03, tau_Sob(1548)=8.29e-03, tau_dbl(2r/vw)=2.49e-02
    Quiesc clumped f_cl=0.01 (L_X=3e31, Te=3e4)            : xi=1.9e+01..1.8e+00, <f_CIV>=6.11e-02, tau_Sob(1548)=7.74e-02, tau_dbl(2r/vw)=2.33e-01
    Quiesc clumped f_cl=0.01 + cool Te=1e4 (L_X=3e31)      : xi=1.9e+01..1.8e+00, <f_CIV>=1.34e-01, tau_Sob(1548)=1.16e-01, tau_dbl(2r/vw)=3.49e-01
    Quiesc slow launching base (v_w=0.5 v_K, f_cl=1)       : xi=3.7e+02..3.5e+01, <f_CIV>=3.29e-04, tau_Sob(1548)=5.79e-02, tau_dbl(2r/vw)=1.74e-01
    Quiesc slow launching base (v_w=0.2 v_K, f_cl=1)       : xi=1.5e+02..1.4e+01, <f_CIV>=2.79e-03, tau_Sob(1548)=2.49e+00, tau_dbl(2r/vw)=7.47e+00
    Outburst clumped f_cl=0.01 (L_EUV=5e34@20eV, Te=3e4)   : xi=1.2e+02..1.1e+01, <f_CIV>=1.05e-03, tau_Sob(1548)=7.48e-01, tau_dbl(2r/vw)=2.25e+00

  All 4 Benchmark DNe in Quiescence (lambda = 5, r_w = 0.75 R_out, T_e = 3e4 K):
    SS Cyg: N_H=3.67e+19 | smooth(f_cl=1): xi=1.9e+03..1.9e+02, <f_CIV>=3.47e-06, tau_Sob=2.58e-05 | clumped(f_cl=0.01): <f_CIV>=6.11e-02, tau_Sob=7.74e-02
    U Gem : N_H=1.42e+19 | smooth(f_cl=1): xi=4.8e+03..3.4e+02, <f_CIV>=4.93e-07, tau_Sob=1.13e-06 | clumped(f_cl=0.01): <f_CIV>=2.66e-02, tau_Sob=1.88e-02
    VW Hyi: N_H=1.08e+19 | smooth(f_cl=1): xi=8.6e+02..1.4e+02, <f_CIV>=1.16e-05, tau_Sob=1.83e-05 | clumped(f_cl=0.01): <f_CIV>=9.89e-02, tau_Sob=2.50e-02
    WZ Sge: N_H=1.09e+17 | smooth(f_cl=1): xi=6.1e+03..9.5e+02, <f_CIV>=4.26e-08, tau_Sob=6.35e-10 | clumped(f_cl=0.01): <f_CIV>=8.98e-03, tau_Sob=7.84e-05

================================================================================================
ALL ASSERTIONS PASSED (60.81 s).
================================================================================================
```

## Sources

1. Scaringi, S., Knigge, C., & de Martino, D. (2026), *Accreting White Dwarfs: An Unreview*, Space Science Reviews, 222, 32 — DOI: `10.1007/s11214-026-01290-x`, `arXiv:2603.10150`
2. Scaringi, S., de Martino, D., Pala, A. F., Sanna, A., Groot, P., O'Brien, K., et al. (2025), *How Mass Flows Through Accretion Discs: A Spectral-Timing Vision for the 2040s*, ESO Expanding Horizons White Paper — `arXiv:2512.13802`
3. Lasota, J.-P. (2001), *The disc instability model of dwarf-novae and low-mass X-ray binary transients*, New Astronomy Reviews, 45, 449–508 — `arXiv:astro-ph/0102072`
4. King, A. R., Pringle, J. E., & Livio, M. (2007), *Accretion disc viscosity: how big is alpha?*, MNRAS, 376, 1740–1746 — `arXiv:astro-ph/0701803`
5. Kotko, I., & Lasota, J.-P. (2012), *The viscosity parameter alpha and the properties of accretion disc outbursts in close binaries*, A&A, 545, A115 — `arXiv:1209.0017`
6. Dubus, G., Otulakowska-Hypka, M., & Lasota, J.-P. (2018), *Testing the disk instability model of cataclysmic variables*, A&A, 617, A26 — DOI: `10.1051/0004-6361/201833372`, `arXiv:1805.02110`
7. Hameury, J.-M. (2020), *A review of the disc instability model for dwarf novae, soft X-ray transients and related objects*, Advances in Space Research, 66, 1004–1023 — DOI: `10.1016/j.asr.2019.10.022`, `arXiv:1910.01852`
8. Gammie, C. F., & Menou, K. (1998), *On the origin of episodic accretion in Dwarf Novae*, ApJ, 492, L75–L78 — DOI: `10.1086/311091`, `arXiv:astro-ph/9710250`
9. Hirose, S., Blaes, O., Krolik, J. H., Coleman, M. S. B., & Sano, T. (2014), *Convection Causes Enhanced Magnetic Turbulence in Accretion Disks in Outburst*, ApJ, 787, 1 — DOI: `10.1088/0004-637X/787/1/1`, `arXiv:1403.3096`
10. Coleman, M. S. B., Kotko, I., Blaes, O., Lasota, J.-P., & Hirose, S. (2016), *Dwarf Nova Outbursts with Magnetorotational Turbulence*, MNRAS, 462, 3710–3726 — DOI: `10.1093/mnras/stw1908`, `arXiv:1608.01321`
11. Scepi, N., Lesur, G., Dubus, G., & Flock, M. (2018a), *Impact of convection and resistivity on angular momentum transport in dwarf novae*, A&A, 609, A77 — DOI: `10.1051/0004-6361/201731900`, `arXiv:1710.05872`
12. Scepi, N., Lesur, G., Dubus, G., & Flock, M. (2018b), *Turbulent and wind-driven accretion in dwarf novae threaded by a large scale magnetic field*, A&A, 620, A49 — DOI: `10.1051/0004-6361/201833921`, `arXiv:1809.09131`
13. Scepi, N., Dubus, G., & Lesur, G. (2019), *Magnetic wind-driven accretion in dwarf novae*, A&A, 626, A116 — DOI: `10.1051/0004-6361/201834781`, `arXiv:1812.02076`
14. Scepi, N., Lesur, G., Dubus, G., & Jacquemin-Ide, J. (2020), *Magnetic field transport in compact binaries*, A&A, 641, A82 — DOI: `10.1051/0004-6361/202037903`, `arXiv:2007.07277`
15. Blandford, R. D., & Payne, D. G. (1982), *Hydromagnetic flows from accretion discs and the production of radio jets*, MNRAS, 199, 883–903 — DOI: `10.1093/mnras/199.4.883`
16. Spruit, H. C. (1987), *Stationary shocks in accretion disks*, A&A, 184, 173–184 — ADS: https://ui.adsabs.harvard.edu/abs/1987A%26A...184..173S
17. Spruit, H. C., Matsuda, T., Inoue, M., & Sawada, K. (1987), *Spiral shocks and accretion in discs*, MNRAS, 229, 517–527 — DOI: `10.1093/mnras/229.4.517`, ADS: https://ui.adsabs.harvard.edu/abs/1987MNRAS.229..517S
18. Hennebelle, P., Lesur, G., & Fromang, S. (2016), *Spiral-driven accretion in protoplanetary discs - II Self-similar solutions*, A&A, 590, A22 — DOI: `10.1051/0004-6361/201527548`, `arXiv:1602.01721`
19. Savonije, G. J., Papaloizou, J. C. B., & Lin, D. N. C. (1994), *On tidally induced shocks in accretion discs in close binary systems*, MNRAS, 268, 13–28 — DOI: `10.1093/mnras/268.1.13`
20. Blondin, J. M. (2000), *Tidally-driven transport in accretion disks in close binary systems*, New Astronomy, 5, 53–65 — DOI: `10.1016/S1384-1076(00)00006-3`
21. Ju, W., Stone, J. M., & Zhu, Z. (2016), *Global MHD Simulations of Accretion Disks in Cataclysmic Variables (CVs): I. The Importance of Spiral Shocks*, ApJ, 823, 81 — DOI: `10.3847/0004-637X/823/2/81`, `arXiv:1604.00715`
22. Ju, W., Stone, J. M., & Zhu, Z. (2017), *Global MHD Simulations of Accretion Disks in Cataclysmic Variables (CVs): II The Relative Importance of MRI and Spiral Shocks*, ApJ, 841, 29 — DOI: `10.3847/1538-4357/aa6c24`, `arXiv:1705.00779`
23. Pjanka, P., & Stone, J. M. (2020), *Stratified Global MHD Models of Accretion Disks in Semi-Detached Binaries*, ApJ, 904, 90 — DOI: `10.3847/1538-4357/abbe07`, `arXiv:2010.00576`
24. Jin, L. (1996), *Damping of the Shear Instability in Magnetized Disks by Ohmic Diffusion*, ApJ, 457, 798–804 — DOI: `10.1086/176774`
25. Wardle, M., & Salmeron, R. (2012), *Hall diffusion and the magnetorotational instability in protoplanetary discs*, MNRAS, 422, 2737–2755 — `arXiv:1103.3562`
26. Lesur, G. (2021), *Magnetohydrodynamics of protoplanetary discs*, Journal of Plasma Physics, 87, 205870101 — `arXiv:2007.15967`
27. Asplund, M., Amarsi, A. M., & Grevesse, N. (2021), *The chemical make-up of the Sun: A 2020 vision*, A&A, 653, A141 — DOI: `10.1051/0004-6361/202140445`, `arXiv:2105.01661`
28. Kramida, A., Ralchenko, Yu., Reader, J., & NIST ASD Team (2024), *NIST Atomic Spectra Database (version 5.12)* — DOI: `10.18434/T4W30F`, https://physics.nist.gov/asd
29. Draine, B. T., Roberge, W. G., & Dalgarno, A. (1983), *Magnetohydrodynamic shock waves in molecular clouds*, ApJ, 264, 485–507 — DOI: `10.1086/160617`
30. Spitzer, L., Jr. (1962), *Physics of Fully Ionized Gases* (2nd rev. ed.), Interscience Publishers / John Wiley & Sons — ADS: https://ui.adsabs.harvard.edu/abs/1962pfig.book.....S
31. Morrison, R., & McCammon, D. (1983), *Interstellar photoelectric absorption cross sections, 0.03-10 keV*, ApJ, 270, 119–122 — DOI: `10.1086/161102`
32. Glassgold, A. E., Najita, J., & Igea, J. (1997), *X-Ray Ionization of Protoplanetary Disks*, ApJ, 480, 344–350 — DOI: `10.1086/303952`
33. Nauenberg, M. (1972), *Analytic Approximations to the Mass-Radius Relation and Energy of Zero-Temperature Stars*, ApJ, 175, 417–430 — DOI: `10.1086/151568`
34. Eggleton, P. P. (1983), *Approximations to the radii of Roche lobes*, ApJ, 268, 368–369 — DOI: `10.1086/160960`
35. Wheatley, P. J., Mauche, C. W., & Mattei, J. A. (2003), *The X-ray and extreme-ultraviolet flux evolution of SS Cygni throughout outburst*, MNRAS, 345, 49 — DOI: `10.1046/j.1365-8711.2003.06936.x`, `arXiv:astro-ph/0306471`
36. Miller-Jones, J. C. A., Sivakoff, G. R., Knigge, C., Körding, E. G., Templeton, M., & Waagen, E. O. (2013), *An accurate geometric distance to the compact binary SS Cygni vindicates accretion disc theory*, Science, 340, 950–952 — DOI: `10.1126/science.1237145`, `arXiv:1305.5846`
37. Long, K. S., & Knigge, C. (2002), *Modeling the Spectral Signatures of Accretion Disk Winds: A New Monte Carlo Approach*, ApJ, 579, 725–740 — DOI: `10.1086/342879`, `arXiv:astro-ph/0208011`
38. Matthews, J. H., Knigge, C., Long, K. S., Sim, S. A., & Higginbottom, N. (2015), *The Impact of Accretion Disk Winds on the Optical Spectra of Cataclysmic Variables*, MNRAS, 450, 3331–3344 — DOI: `10.1093/mnras/stv867`, `arXiv:1504.05590`
39. Verner, D. A., Ferland, G. J., Korista, K. T., & Yakovlev, D. G. (1996), *Atomic Data for Astrophysics. II. New Analytic Fits for Photoionization Cross Sections of Atoms and Ions*, ApJ, 465, 487–498 — DOI: `10.1086/177435`, `arXiv:astro-ph/9601009`
40. Verner, D. A., & Ferland, G. J. (1996), *Atomic data for astrophysics. I. Radiative recombination rates for H-like, He-like, Li-like and Na-like ions over a broad range of temperature*, ApJS, 103, 467–473 — DOI: `10.1086/192284`, `arXiv:astro-ph/9509083`
41. Badnell, N. R. (2006), *Radiative recombination data for modelling dynamic finite-density plasmas*, ApJS, 167, 334–342 — DOI: `10.1086/508465`, `arXiv:astro-ph/0604144`
42. Mazzotta, P., Mazzitelli, G., Colafrancesco, S., & Vittorio, N. (1998), *Ionization balance for optically thin plasmas: rate coefficients for all atoms and ions of the elements H to Ni*, A&AS, 133, 403–409 — DOI: `10.1051/aas:1998330`, `arXiv:astro-ph/9806391`
43. Bitner, M. A., Robinson, E. L., & Behr, B. B. (2007), *The Masses and Evolutionary State of the Stars in the Dwarf Nova SS Cygni*, ApJ, 662, 564–573 — DOI: `10.1086/517496`, `arXiv:astro-ph/0703087`
44. Echevarría, J., de la Fuente, E., & Costero, R. (2007), *U Geminorum: a test case for orbital parameters determination*, AJ, 134, 262–273 — DOI: `10.1086/518562`, `arXiv:0704.1641`
45. Steeghs, D., Howell, S. B., Knigge, C., Gänsicke, B. T., Sion, E. M., & Welsh, W. F. (2007), *Dynamical constraints on the component masses of the cataclysmic variable WZ Sge*, ApJ, 667, 442–447 — DOI: `10.1086/520702`, `arXiv:0706.0987`

## Comparison with known results

### Prior Submissions in `OpenRSI-Foundation/physics-commons`
Querying the GitHub API (`OpenRSI-Foundation/physics-commons`) confirms that **issue #11481** is the only prior submission for PC-000081. Revision Round 2 builds on Revision 1 by addressing both reviewer requests in Comment #4: (1) limiting Lemma 1's radiative-cooling requirement strictly to the cold, negative-Bernoulli ($\mathcal{E} < 0$) case it proves and reconciling explicitly (both analytically and via the nonlinear $m = 2$ adiabatic BVP) with Spruit (1987) and Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517) on the zero-Bernoulli ($\mathcal{E} \equiv 0$) adiabatic branch for $\gamma < 1.45$; and (2) ensuring that `SOLUTION.md`, `README.md`, and the drop-in GitHub issue text in `CHANGES.md` state consistently and without truncation that the uniform-$B_z$ exclusion is model-dependent and rests only on the Scepi et al. scaling for VW Hyi.

### Advances Beyond the Published Literature (through 2026)

| Topic | Best Published Results (through 2026) | New Results Proved Here |
| :--- | :--- | :--- |
| **Adiabatic vs cooled spiral shocks & high-$\mathcal{M}$ asymptotics** | Spruit (1987, A&A 184, 173) and **Spruit, Matsuda, Inoue & Sawada (1987, MNRAS 229, 517)** discovered steady adiabatic self-similar spiral-shock accretion without radiative losses for $\gamma < \gamma_{\max}$ ($\sqrt{6}-1 \approx 1.45$ for $n_r = 3/2$; $\sqrt{3}$ / $1.595$ for $n_r = 1/2$), noting that radiation pressure / low $\dot{M}/K$ excludes adiabatic accretion in WDs; **Hennebelle, Lesur & Fromang (2016, `arXiv:1602.01721`)** solved the locally isothermal $n = 1/2$ BVP on thick discs $T_0 \in [0.012, 0.18]$ ($\mathcal{M} \approx 2.4\text{--}9.1$), reporting $\alpha_{\rm HLF} \propto T_0^{3/2} = \mathcal{M}^{-3}$ and $B \simeq T_0^{-1/2}$; 3D MHD CV runs reach $\mathcal{M} \lesssim 15$ (Ju et al. 2016, 2017; Pjanka & Stone 2020). | Clarified the exact Bernoulli dichotomy ($w\mathcal{E}' = u\mathcal{E}$ for any $n_r$): Lemma 1 proves $\dot{M} \equiv 0$ in the cold, negative-Bernoulli ($\mathcal{E} < 0$) regime (requiring radiative cooling), while reproducing Spruit & SMIS87's $\mathcal{E} \equiv 0$ adiabatic branch to machine precision ($n_r = 3/2, m=2$: $\gamma_{\max} = 1.410$, $H/r = 0.226\text{--}0.471$; $n_r = 1/2, m=2$: $M_1 = 1.3838$ at $\gamma=1.370, \theta=43.52^\circ$) and showing thin DN disks sit strictly at $\mathcal{E} \in [-0.5000, -0.4991] < 0$ ($\dot{M}_q/K \sim 10^{-11}$). For locally isothermal shocks, proved $\alpha_{\rm HLF} = \frac{3}{2}\langle v\rangle_\Sigma\,\alpha_{\rm eff}$, reproduced HLF16 ($T_0 = 0.17 \Rightarrow B = 0.99958$, steep slope $T_0^{1.29\text{--}1.46}$), derived the exact shock free-energy dissipation law and the high-$\mathcal{M}$ Homoclinic–Melnikov Theorem ($B/\mathcal{M} \to b_\infty(m) < 1$, $M_1 - 1 \sim C_1\mathcal{M}^{-1/3}$, $\alpha_{\rm HLF} \sim \frac{3}{2} C_\alpha\mathcal{M}^{-1}$, $+0.057\%$ at $\mathcal{M} = 10^6$), and showed nonlinear DN $\alpha_{\rm HLF} = 1.2\times 10^{-5}\text{--}5.0\times 10^{-5}$ (quiescence) and $1.1\times 10^{-4}\text{--}3.4\times 10^{-4}$ (outburst) still exclude global spiral-shock transport by $200\text{--}4000\times$. |
| **Non-ideal MHD quenching vs slowing & X-ray coupling** | Gammie & Menou (1998) estimated midplane Ohmic $R_m \sim 10^3$; Jin (1996) derived Ohmic finite-thickness $R_{m,\rm linear}$; Scepi et al. (2018a, 2018b) ran Ohmic-only shearing boxes showing $R_{m,\rm linear} < R_m < R_{m,\rm cooling}$ thermally decays, omitting Hall, ambipolar diffusion, and boundary-layer X-rays. | Coupled 11-element Asplund (2021) + $\text{H}_2$ + $\text{H}^-$ Saha equilibrium with $(\eta_O, \eta_H, \eta_A)$ and Wardle–Salmeron dispersion: established exact midplane Ohmic dominance and exact quenching temperatures $T_{\rm quench}(r, \beta_0)$ (confirming positive slowed growth at $3000\text{ K}$ for $r \ge 3\times 10^9\text{ cm}$, linearly dead inner $2 R_{\rm WD}$ midplanes in all four benchmarks and all of WZ Sge, and an outer-disk Hall polarity split), pure-thermal wind-base decoupling in WZ Sge restored by trace X-rays ($L_X \ge 2.52\times 10^{25}\text{--}1.61\times 10^{26}\text{ erg s}^{-1}$), and exclusion of pure layered X-ray MRI wherever the midplane is dead ($\le 4.7\times 10^{-4}\text{--}2.5\times 10^{-2}\,\dot{M}_q$). |
| **Hybrid wind thermal, Joule & model-dependent flux bounds** | Scepi et al. (2018b, 2019, 2020) and Lesur (2021) parameterized shearing-box wind torques ($\Upsilon \propto C_\upsilon/\beta_0$, $C_\upsilon = 40 \pm 30$) and showed numerically that dipolar $\mu \sim 10^{30}\text{ G cm}^3$ keeps inner disks cold while uniform $B_z$ suppresses outbursts. | Derived the thermal-stability dichotomy ($r_{\rm viol} = 7.3\text{--}17.3\,R_{\rm WD}$, $f_w \ge 0.928\text{--}0.995$, $\epsilon_J \le 0.0046\text{--}0.0629$), the unconditional Ohmic Cauchy–Schwarz Joule bound (showing X-ray surface conductance lowers $B_{z,\min}^{\rm Joule}$ by $33\text{--}56\times$, essential in U Gem where no-X-ray $304.5\text{ G}$ exceeds Scepi's $195.8\text{ G}$), the exact model-dependent outer-pitch exclusion threshold $\gamma_{B,\rm crit}$ ($0.454$ in SS Cyg, $0.201$ in U Gem, and $1.966 > 1$ in VW Hyi—proving VW Hyi's uniform-$B_z$ exclusion rests specifically on Scepi/Lesur's torque scaling), and closed-form dipolar windows framing $\mu \sim 10^{30}\text{ G cm}^3$. |
| **Quiescent wind UV observability paradox** | Scaringi, Knigge & de Martino (2026, §2–§3) noted that disk winds are detected in high-state UV P-Cygni lines (C IV, Si IV, N V) requiring clumping (Long & Knigge 2002; Matthews et al. 2015), but not in quiescence. | Derived closed-form $N_{H,\rm wind}(\lambda, \dot{M})$ ($\lambda \ge 3.719$ in SS Cyg) and coupled it to 7-stage Carbon photoionization equilibrium + C IV $\lambda\lambda 1548, 1551\text{ \AA}$ Sobolev opacity: showed $N_H = 3.68\times 10^{19}\text{ cm}^{-2}$ alone would give $\tau_{\rm Sob} \sim O(1)$ if $f_{\rm C\,IV} = 1$, but hard X-ray overionization ($\xi_{\rm ion} \sim 10^2\text{--}10^4$) drives smooth, fast ($\lambda \ge 5$) quiescent winds to $\tau_{\rm Sob}(1548) = 6.4\times 10^{-10}\text{--}2.6\times 10^{-5}$, while delineating the conditional detectability boundaries for clumping ($f_{\rm cl} = 0.01 \Rightarrow \tau \sim 0.08\text{--}0.12$), slow launching bases ($v_w = 0.2 v_K \Rightarrow \tau = 2.49$), and clumped/low-$\lambda$ outburst winds ($\tau = 0.75\text{--}37.5$). |
