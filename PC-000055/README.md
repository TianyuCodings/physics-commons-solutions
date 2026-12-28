# PC-55: Physical origin of type-C quasi-periodic oscillations in black-hole X-ray binaries

# PC-000055: Universal Stokes Flux–Polarization–Dilution Trade-Off Theorem and Necessary Conditions for Type-C Quasi-Periodic Oscillations in Black-Hole X-Ray Binaries

## Result

We establish four rigorous analytical and nonlinear-numerical theorems governing the joint flux and linear-polarization modulation of any rigidly precessing axisymmetric inner accretion flow/corona superposed with an arbitrary stationary or co-modulated background, directly confronting the 2024–2026 tension among IXPE phase-resolved polarimetry of Swift J1727.8–1613 (Zhao et al. 2024), jet-inclination QPO rms scaling (Vincentelli et al. 2026), stationary outer-disc dilution claims (Chatterjee & Bhattacharya 2026), and non-precessing radiative-feedback models (Mastichiadis 2026).

### Theorem 1 (Universal Stokes Flux–Polarization–Dilution Trade-Off Bound)
Consider any axisymmetric emitter whose symmetry axis $\hat{\mathbf{n}}(\phi)$ precesses rigidly on a circular cone of half-opening angle $\beta \in (0,\pi/2)$ about a precession axis $\hat{\mathbf{J}}$ viewed at inclination $i \in (0,\pi/2)$ ($\mu_0 \equiv \cos i$), with flux fraction $f_p \in (0,1]$, local angular intensity logarithmic slope $s_I \equiv \left.\frac{d\ln I_p}{d\mu}\right|_{\mu_0} \neq 0$, intrinsic linear polarization $p_p(\mu)$ (aligned parallel to $\hat{\mathbf{n}}$ for $p_p > 0$, perpendicular for $p_p < 0$) with slope $\kappa \equiv -\left.\frac{d\ln |p_p|}{d\mu}\right|_{\mu_0}$, and arbitrary $\mu$-dependent relativistic polarization-angle rotation $\alpha_{\text{rel}}(\mu)$ (enforced by rotational symmetry in Schwarzschild spacetime; Kerr frame-dragging breaks mirror symmetry at $O(a/r^{3/2})$), superposed with **any** stationary (phase-independent) background $(I_s, Q_s, U_s)$ of arbitrary flux, polarization degree, and polarization angle.

Let $\overline{P} > 0$ be the time-averaged linear polarization degree, $a_I = \sqrt{2}\,\sigma_I$ the fundamental sinusoidal flux modulation semi-amplitude, and $A_{\text{pol}} \equiv \sqrt{A_{\text{PD}}^2 + (2\overline{P}\,A_{\text{PA}})^2}$ the combined linear-polarization modulation semi-amplitude (in normalized Stokes space). To leading order in $\beta$, **both the dilution fraction $f_p$ and the misalignment angle $\beta$ cancel identically** from $A_{\text{pol}} / (\overline{P}\,a_I)$, yielding the identity
$$\frac{A_{\text{PD}}^2 + (2\overline{P}\,A_{\text{PA}})^2}{(\overline{P}\,a_I)^2} = \left[\left(1 - \frac{\kappa}{s_I}\right)x - \cos 2\tilde{\chi}\right]^2 + \left[\frac{2\alpha'}{s_I}x - \sin 2\tilde{\chi}\right]^2 + \left(\frac{2x}{s_I\sin^2 i}\right)^2,$$
where $x \equiv p_p(\mu_0)/\overline{P}$, $\alpha' \equiv \left.\frac{d\alpha_{\text{rel}}}{d\mu}\right|_{\mu_0}$, and $\tilde{\chi} \equiv \overline{\chi} - \alpha_{\text{rel}}(\mu_0)$ is the time-averaged polarization angle relative to the precession axis. Minimizing over all $x \in \mathbb{R}$ and all $\tilde{\chi} \in [0,\pi)$ gives the universal, dilution-invariant lower bound
$$A_{\text{pol}} \ge \mathcal{B}_{\text{GR}}(i, s_I, \kappa, \alpha')\,\overline{P}\,a_I, \qquad \mathcal{B}_{\text{GR}} \equiv \frac{2}{\sqrt{\big[(s_I - \kappa)^2 + (2\alpha')^2\big]\sin^4 i + 4}}.$$
Whenever the precessing corona is polarized parallel to its symmetry axis ($p_p(\mu_0) \ge 0$, as required for oblate/slab Comptonization), $\cos 2\tilde{\chi} \ge 0$ (jet-aligned mean polarization), and $\kappa \ge s_I > 0$, the sharper physical-sign floor holds:
$$A_{\text{pol}} \ge \overline{P}\,a_I \qquad (\text{saturated only at } p_p(\mu_0) = 0,\; \text{i.e., an unpolarized precessing flow}).$$

**Immediate consequence for stationary outer-disc dilution:** No stationary (phase-independent) background $(I_s, Q_s, U_s)$ can simultaneously preserve $(a_I, \overline{P})$ while reducing $A_{\text{pol}}$ below $\mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$. In particular, diluting with an unpolarized or Chandrasekhar electron-scattering thermal outer disc ($p_s \le 0$, polarized perpendicular to the jet) forces $x \ge 1/f_p \ge 1$, **amplifying** both $A_{\text{PA}}$ and $A_{\text{pol}}$ by at least $1/f_p$.

### Theorem 2 (Nonlinear All-Orders and All-Harmonics Closure)
1. **Closed-form nonlinear floor at $p_p = 0$:** For any unpolarized precessing flow producing sinusoidal flux $I(\phi) = \overline{I}(1 + a_I\cos\phi)$ ($0 < a_I < 1$) superposed with any constant polarized background $\sqrt{Q_s^2 + U_s^2} = \overline{P}\,\overline{I}$—where $\overline{P} \equiv \sqrt{\overline{Q}^2 + \overline{U}^2}/\overline{I}$ denotes the flux-weighted time-averaged polarization degree measured by summing IXPE Stokes counts, distinct from the unweighted phase-averaged degree $\mathbb{E}[P(\phi)] = \overline{P}/\sqrt{1 - a_I^2}$—the fundamental PD semi-amplitude and total PD RMS obey the closed-form all-orders identities
   $$A_{\text{PD},1} = \frac{2\overline{P}}{a_I}\left(\frac{1}{\sqrt{1 - a_I^2}} - 1\right) > \overline{P}\,a_I, \qquad \sigma_P = \overline{P}\sqrt{\frac{1 - \sqrt{1 - a_I^2}}{(1 - a_I^2)^{3/2}}} > \overline{P}\,\sigma_I.$$
   For any positive periodic flux waveform $I(\phi) = \overline{I}\,X(\phi)$ with arbitrary harmonics, $\sigma_P \ge (\overline{P}\,\sigma_I / X_{\max})\,\mathbb{E}[1/X] > \overline{P}\,\sigma_I / X_{\max}$. For Swift J1727.8–1613 ($a_I = 17.3948\%$, $\overline{P} = 4.28\%$), nonlinearity *raises* the $p_p=0$ floor by $+2.33\%$ to $A_{\text{PD},1} = 0.7618\%$ (5-bin averaged: $A_{\text{PD},5} = 0.7110\%$ vs linear $0.6965\%$).
2. **Nonlinear finite-$\beta$ numerical global optimization ($\beta \in [2^\circ, 82^\circ]$):** Across moderate-$\tau$ Compton slab ($\tau=1$), Lambertian ($I \propto \mu$), and Chandrasekhar limb-darkened ($I \propto \mu(1+2.06\mu)$) profiles with slab polarization $p_p(\mu) \propto 1-\mu^2$ evaluated on Swift J1727.8–1613 ($i \in \{38^\circ, 48^\circ, 60^\circ\}$), numerical grid optimization over $\beta \in [2^\circ, 82^\circ]$, $f_p$, $p_0 \in [-25\%, +25\%]$, and $2\overline{\chi} \in [0, \pi]$ (9 points, covering the full $[0, 2\pi)$ range via the $\phi \to -\phi$ reflection symmetry $(I, Q, U)(-\phi) = (I, Q, -U)(\phi)$) yields:
   - In the non-wrapping one-sided regime $\beta < \min(i, 90^\circ - i)$: $\min A_{\text{pol},5} \in [0.610\%, 0.718\%]$ across all three models and inclinations.
   - In the wrapping regime $\beta > i$: although the $m=1$ fundamental harmonic can cancel near $\beta \sim 60^\circ\text{--}78^\circ$, polarization power transfers into the $m=2$ second harmonic, keeping the all-harmonics 5-bin Parseval amplitude $A_{\text{pol,tot},5} = \sqrt{A_1^2 + A_2^2} \in [0.519\%, 0.657\%]$ globally (continuous all-harmonics equivalent $\in [0.652\%, 0.791\%]$), compared with Zhao et al. (2024)'s constant-fit Parseval amplitude $A_{\text{pol,tot,obs}} \approx 0.454\%$.

### Theorem 3 (Quantitative Evaluation on Swift J1727.8–1613 and Consistency with Vincentelli et al. 2026)
Evaluating Theorems 1–2 on Swift J1727.8–1613 (Zhao et al. 2024, 2–8 keV IXPE HIMS: $\nu_{\text{QPO}} \approx 1.34\text{ Hz}$, $\sigma_I = 12.3\%$, $\overline{P} = 4.28 \pm 0.20\%$, $\overline{\chi} = 1.9^\circ \pm 1.4^\circ$, 5-bin sine fits $A_{\text{PD}} = 0.20 \pm 0.20\%$, $A_{\text{PA}} = 1.4^{+1.6}_{-1.0}\,\text{deg}$, giving $A_{\text{pol,obs}} = 0.2894\%$, and accounting for the 5-bin attenuation factor $\operatorname{sinc}(1/5) = 0.935489$):
1. **Unpolarized or thermal Chandrasekhar outer disc ($p_s \le 0 \implies x \ge 1$):** At $i = 38^\circ\text{--}48^\circ$ (Ingram et al. 2024; Zhao et al. 2024), pure rigid precession is excluded at:
   - $\tau = 1$ Compton slab: $A_{\text{PA},5} \ge 38.48^\circ\text{--}19.90^\circ$, $A_{\text{pol},5} \ge 7.319\%\text{--}3.577\%$ ($\Delta\chi^2 = 1005.6\text{--}213.7$, $31.6\sigma\text{--}14.4\sigma$ for 2 d.o.f.; at $i=60^\circ$, $A_{\text{pol},5} \ge 1.511\%$, $4.98\sigma$).
   - Lambertian slab: $A_{\text{PA},5} \ge 19.38^\circ\text{--}11.30^\circ$, $A_{\text{pol},5} \ge 3.687\%\text{--}2.031\%$ ($\Delta\chi^2 = 234.7\text{--}59.85$, $15.1\sigma\text{--}7.44\sigma$; at $i=60^\circ$, $2.84\sigma$).
   - Chandrasekhar limb-darkened slab: $A_{\text{PA},5} \ge 11.97^\circ\text{--}7.15^\circ$, $A_{\text{pol},5} \ge 2.278\%\text{--}1.286\%$ ($\Delta\chi^2 = 80.26\text{--}19.55$, $8.69\sigma\text{--}4.03\sigma$).
2. **Stationary polarized flux budget $q_{s,\max} \equiv (1-f_p)p_{s,\max}/\overline{P} \in [0, 1]$ at $i = 48^\circ$ ($p_p \ge 0$, aligned PA):** Because $x \ge 1 - q_{s,\max}$, even if a stationary background supplies $q_{s,\max} = 75\%$ of the observed $4.28\%$ polarization, the $\tau=1$ Compton slab gives $A_{\text{pol},5} \ge 1.262\%$ ($\Delta\chi^2 = 21.79$, $4.28\sigma$) and the Lambertian slab gives $A_{\text{pol},5} \ge 0.909\%$ ($\Delta\chi^2 = 9.93$, $2.70\sigma$). Even at $q_{s,\max} = 100\%$ (completely unpolarized precessing corona), the floor $A_{\text{PD},5} = 0.6965\%$ (nonlinear $0.7110\%$) yields $\Delta\chi^2 = 6.16$ ($2.48\sigma$ on PD alone; $2.00\sigma$ for 2 d.o.f.).
3. **Double-squeeze tension with Vincentelli et al. (2026) ($\beta \gtrsim 10^\circ\text{--}15^\circ$):** At $i = 38^\circ\text{--}48^\circ$ with $\beta = 10^\circ$, a $\tau=1$ Compton slab cannot even attain $\sigma_I = 12.3\%$ at $f_p = 1$ (maximum flux RMS is $5.00\%$ at $i=38^\circ$, $8.06\%$ at $i=48^\circ$). At $i = 48^\circ, \beta = 15^\circ$, reaching $\sigma_I = 12.3\%$ requires $f_p = 0.973$, leaving only $2.7\%$ flux for any stationary background—making $p_p = 0$ mathematically impossible ($p_{s,\text{req}} = 158.8\% > 100\%$), while $p_s = 0$ forces $A_{\text{PA},5} = 19.31^\circ$ ($19.33^\circ$ Lambertian, $19.39^\circ$ Chandrasekhar).

### Theorem 4 (Master Phasor Theorem — Necessary Conditions for Co-Modulated Reflection or Intrinsic Modulation)
Superposing a fixed-axis co-modulated component (flux modulation fraction $\alpha_m \equiv a_m/a_I$, effective linear polarization $p_m$ aligned with $\overline{\chi}$, phase lag $\psi_m$ behind total flux) yields the closed-form minimum over all $p_0 \in \mathbb{R}$, $f_p \in (0,1]$, $\beta$, and stationary $(I_s, Q_s, U_s)$. In the jet-aligned frame ($\tilde{\chi} = 0$, $\alpha' = 0$),
$$\min_{p_0 \in \mathbb{R}} A_{\text{pol}}^2 = (\overline{P}\,a_I)^2\left[\mathcal{B}^2\left(1 - 2y_m\cos\psi_m + y_m^2\right) + (1 - \mathcal{B}^2)\frac{\alpha_m^2(p_m/\overline{P} - 1)^2\sin^2\psi_m}{1 - 2\alpha_m\cos\psi_m + \alpha_m^2}\right], \qquad y_m \equiv \frac{\alpha_m p_m}{\overline{P}},$$
giving the universal phase-lag floor $A_{\text{pol}} \ge \mathcal{B}\,\overline{P}\,a_I\,\sqrt{1 - 2y_m\cos\psi_m + y_m^2} \ge \mathcal{B}\,\overline{P}\,a_I\,|\sin\psi_m|$. This yields two sharp, testable necessary conditions for Swift J1727.8–1613 ($i = 48^\circ$):
1. **Co-modulated outer-disc reflection escape hatch ($p_r = 20\%$):** Reflection **cannot** be steady ($\alpha_r = 0$) or out-of-phase ($\cos\psi_r \le 0$); it must be phase-locked within $|\psi_r| \le 24.55^\circ$ ($p_p \ge 0$; $\le 25.40^\circ$ unconstrained) of the total flux peak and carry at least $\alpha_r \equiv \delta I_r/\delta I \ge 12.51\%$ ($12.22\%$ unconstrained; $21.40\%$ for complete cancellation) of the 2–8 keV QPO flux modulation while the precessing corona itself remains nearly unpolarized ($p_p \ll \overline{P}$).
2. **Hybrid precession + non-precessing intrinsic modulation (e.g., Mastichiadis 2026 radiative feedback / `vKompth`):** If the corona carries the observed polarization ($p_p \ge \overline{P}$), the PA bound alone enforces a minimum non-precessing intrinsic flux modulation fraction $\eta_{\text{int}} \equiv a_{I,\text{int}}/a_I$ of $\ge 93.0\%$ ($\ge 84.9\%$ at $+1\sigma$ PA) for a $\tau=1$ Compton slab, $\ge 87.6\%$ ($\ge 73.4\%$ at $+1\sigma$) for a Lambertian slab, and $\ge 80.4\%$ ($\ge 58.1\%$ at $+1\sigma$) for Chandrasekhar limb darkening. Even allowing an unconstrained $100\%$-polarized stationary background ($p_p \ge 0$, constant-PD intrinsic mode at arbitrary phase lag $\psi_{\text{int}}$), $\eta_{\text{int}} \ge 58.4\%$ (central) across all three models at $i = 38^\circ\text{--}48^\circ$.

### Falsifiable Prediction for IGR J17091–3624
For the high-polarization hard-state BHXRB IGR J17091–3624 ($\overline{P} = 9.1 \pm 1.6\%$, $0.2\text{ Hz}$ Type-C QPO; Ewing et al. 2025, arXiv:2503.22665), pure rigid precession of a Lambertian/slab flow at $i = 60^\circ\text{--}70^\circ$ with $\sigma_I = 10\%\text{--}15\%$ must produce $A_{\text{PA}} \ge 3.14^\circ\text{--}8.10^\circ$ and $A_{\text{pol}} \ge 1.05\%\text{--}2.88\%$ for $p_s \le 0$, and $A_{\text{pol}} \ge 0.93\%\text{--}1.87\%$ even with an arbitrary stationary polarized background.

## Claim

partial result

## Which open part

PC-000055 asks whether frame dragging by the spinning black hole causes a tilted inner accretion flow to precess and produce Type-C QPOs, or whether other accretion-flow dynamics set the modulation, accounting for viewing-angle dependence and spectral evolution.

This result rigorously resolves a central open sub-question opened by 2024–2026 observations and modeling: **whether pure rigid Lense–Thirring precession of an axisymmetric inner flow can be reconciled with IXPE's null phase-resolved polarization modulation in Swift J1727.8–1613 (Zhao et al. 2024) via dilution by a steady polarized outer disc (Chatterjee & Bhattacharya 2026), while remaining consistent with the jet-inclination scaling and $\beta \gtrsim 10^\circ\text{--}15^\circ$ requirement of Vincentelli et al. (2026).**

Specifically, we prove that:
1. Stationary dilution of any brightness, polarization degree, or polarization angle is mathematically incapable of suppressing the combined Stokes modulation below a dilution-invariant floor $\mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$ (and thermal/unpolarized outer-disc dilution actually worsens the discrepancy by $1/f_p$).
2. Pure rigid precession + stationary dilution is strongly excluded in Swift J1727.8–1613 for any unpolarized or thermally polarized outer disc ($4.0\sigma\text{--}31.6\sigma$ at $i = 38^\circ\text{--}48^\circ$), remains in tension ($\ge 2.48\sigma$ on PD alone) even for an arbitrarily polarized $100\%$-aligned stationary background, and hits a mathematical impossibility ($p_{s,\text{req}} > 100\%$) for a $\tau=1$ Compton slab at $i=48^\circ, \beta=15^\circ$.
3. Consequently, **either** non-precessing intrinsic radiative/Comptonization dynamics (such as radiative feedback, Mastichiadis 2026, or variable Comptonization, Bellavita et al. 2022) must supply the majority of the 2–8 keV QPO flux modulation ($\eta_{\text{int}} \ge 58\%\text{--}93\%$ in Swift J1727.8–1613), **or** stationary-axis reflection must be strongly co-modulated strictly in phase ($|\psi_r| \le 25^\circ$, $\alpha_r \ge 12.5\%$ at $p_r = 20\%$) around an almost unpolarized precessing corona.

What remains open for a full resolution of PC-000055 is: (i) full 3D Kerr GRRMHD + polarized radiative transfer quantifying non-axisymmetric warp/tearing and $O(a/r^{3/2})$ frame-dragging asymmetries; (ii) how a hybrid intrinsic + geometric mechanism simultaneously reproduces the linear jet-inclination rms scaling (Vincentelli et al. 2026), inclination-dependent phase lags (van den Eijnden et al. 2017), and iron-line centroid rocking (Ingram et al. 2016); and (iii) phase-resolved polarimetry of high-PD BHXRBs such as IGR J17091–3624.

## Derivation

### 1. Precession Kinematics and Sky-Plane Stokes Rotation
Adopt the standard rigid-precession geometry of Veledina, Poutanen & Ingram (2013, arXiv:1310.3821) and Ingram et al. (2015, arXiv:1505.00015). Let the fixed precession axis (black-hole spin axis $\hat{\mathbf{J}}$, or the torque-tilted precession axis of Bollimpalli et al. 2026, arXiv:2503.20577) define $\hat{\mathbf{z}} = (0,0,1)$, and place the observer unit vector in the $xz$-plane at inclination $i \in (0,\pi/2)$:
$$\hat{\mathbf{o}} = (\sin i,\; 0,\; \cos i), \qquad \mu_0 \equiv \cos i.$$
Construct the right-handed orthonormal sky-plane basis perpendicular to $\hat{\mathbf{o}}$:
$$\hat{\mathbf{e}}_N = (-\cos i,\; 0,\; \sin i), \qquad \hat{\mathbf{e}}_E = (0,\; 1,\; 0),$$
so $\hat{\mathbf{e}}_N$ lies along the sky projection of $\hat{\mathbf{J}}$. As the symmetry axis $\hat{\mathbf{n}}(\phi)$ of an axisymmetric inner flow precesses on a circular cone of half-opening angle $\beta \in (0,\pi/2)$ about $\hat{\mathbf{J}}$,
$$\hat{\mathbf{n}}(\phi) = (\sin\beta\cos\phi,\; \sin\beta\sin\phi,\; \cos\beta), \qquad \phi \in [0, 2\pi).$$
The instantaneous viewing cosine $\mu(\phi) = \hat{\mathbf{n}}(\phi)\cdot\hat{\mathbf{o}}$ and sky-plane projections $(n_N, n_E) = (\hat{\mathbf{n}}\cdot\hat{\mathbf{e}}_N,\; \hat{\mathbf{n}}\cdot\hat{\mathbf{e}}_E)$ are
$$\mu(\phi) = \cos i\cos\beta + \sin i\sin\beta\cos\phi,$$
$$n_N(\phi) = \sin i\cos\beta - \cos i\sin\beta\cos\phi, \qquad n_E(\phi) = \sin\beta\sin\phi,$$
satisfying the algebraic identity $n_N(\phi)^2 + n_E(\phi)^2 + \mu(\phi)^2 = 1$ identically. The sky-plane position angle $\psi(\phi)$ of $\hat{\mathbf{n}}(\phi)$ measured from $\hat{\mathbf{e}}_N$ satisfies
$$\tan\psi(\phi) = \frac{n_E(\phi)}{n_N(\phi)}, \qquad \cos 2\psi(\phi) = \frac{n_N(\phi)^2 - n_E(\phi)^2}{1 - \mu(\phi)^2}, \qquad \sin 2\psi(\phi) = \frac{2\,n_N(\phi)\,n_E(\phi)}{1 - \mu(\phi)^2}.$$

### 2. General Two-Component + Co-Modulated Stokes System
Consider an axisymmetric precessing inner flow whose emergent flux and signed linear polarization degree in the flow's instantaneous meridian frame depend only on $\mu(\phi)$: $I_p(\phi) = F_p(\mu(\phi))$ and $p_p(\mu(\phi))$ (positive for polarization parallel to $\hat{\mathbf{n}}$, negative for perpendicular), together with an arbitrary $\mu$-dependent relativistic polarization-vector rotation $\alpha_{\text{rel}}(\mu)$ (enforced by rotational symmetry in Schwarzschild spacetime, and holding in Kerr spacetime up to $O(a/r^{3/2})$ frame-dragging mirror-symmetry breaking). Defining the complex linear Stokes parameter $\mathcal{P} \equiv Q + iU$, the precessing component contributes
$$\mathcal{P}_p(\phi) = F_p(\mu(\phi))\,p_p(\mu(\phi))\,e^{2i[\psi(\phi) + \alpha_{\text{rel}}(\mu(\phi))]}.$$
Now superpose:
1. An **arbitrary stationary (phase-independent) background** $(I_s, Q_s, U_s)$ with constant flux $I_s \ge 0$ and constant complex Stokes parameter $\mathcal{P}_s = Q_s + i U_s$ (restricted only by physical realizability $|\mathcal{P}_s| \le I_s$).
2. Optionally (for Theorem 4), a **fixed-axis co-modulated component** $(I_m(\phi), \mathcal{P}_m(\phi))$ aligned with the time-averaged polarization angle $\overline{\chi}$:
   $$\frac{\delta I_m(\phi)}{\overline{I}} = \alpha_m a_I \cos(\phi - \psi_m), \qquad \frac{\delta \mathcal{P}_m(\phi)}{\overline{I}} = p_m e^{2i\overline{\chi}}\,\frac{\delta I_m(\phi)}{\overline{I}},$$
   where $\phi = 0$ is chosen at the peak of total flux $\delta I(\phi)/\overline{I} = a_I\cos\phi$, $\alpha_m \ge 0$ is the fraction of fundamental flux modulation carried by the fixed-axis component, $p_m \in \mathbb{R}$ is its effective linear polarization ($p_m = p_r$ for reflection at constant polarization $p_r$; $p_m = \overline{P}(1 + \lambda_P)$ with $\lambda_P = \partial\ln p_p/\partial\ln I_p$ for an intrinsic coronal oscillation), and $\psi_m \in [0, 2\pi)$ is its phase lag behind total flux.

Normalize mean total flux to $\overline{I} = 1$, so mean total complex Stokes parameter is $\overline{\mathcal{P}} = \overline{P}\,e^{2i\overline{\chi}}$ with $\overline{P} > 0$, and let $f_p \equiv \overline{I_p}/\overline{I} \in (0, 1]$.

### 3. Proof of the Master Phasor Identity (Theorem 4) and Theorem 1
Let the precessing component have phase $\phi_{\text{pr}} = \phi - \phi_p$. Expanding $\mu(\phi_{\text{pr}})$ and $\psi(\phi_{\text{pr}})$ to first order in $\beta \ll 1$:
$$\delta\mu(\phi_{\text{pr}}) = \sin i\,\beta\cos\phi_{\text{pr}}, \qquad \delta\psi(\phi_{\text{pr}}) = \frac{\beta}{\sin i}\sin\phi_{\text{pr}}.$$
Writing $s_I \equiv \left.\frac{d\ln F_p}{d\mu}\right|_{\mu_0} \neq 0$, $p_0 \equiv p_p(\mu_0)$, $\kappa \equiv -\left.\frac{d\ln |p_p|}{d\mu}\right|_{\mu_0}$ (so $p_p'(\mu_0) = -\kappa p_0$), $\alpha_0 \equiv \alpha_{\text{rel}}(\mu_0)$, and $\alpha' \equiv \left.\frac{d\alpha_{\text{rel}}}{d\mu}\right|_{\mu_0}$, the precessing flux perturbation is
$$\frac{\delta I_p(\phi)}{\overline{I}} = a_p\cos(\phi - \phi_p), \qquad a_p \equiv f_p s_I \sin i\,\beta.$$
Crucially, both $\delta\mu$ and $\delta\psi$ are strictly proportional to $a_p/(f_p s_I)$:
$$f_p\,\delta\mu = \frac{a_p}{s_I}\cos\phi_{\text{pr}}, \qquad f_p\,\delta\psi = \frac{a_p}{s_I\sin^2 i}\sin\phi_{\text{pr}}.$$
Differentiating $\mathcal{P}_p(\phi) = F_p(\mu)\,p_p(\mu)\,e^{2i[\psi + \alpha_{\text{rel}}(\mu)]}$ at $\beta = 0$ therefore eliminates **both $f_p$ and $\beta$ identically**:
$$\frac{\delta\mathcal{P}_p(\phi)}{\overline{I}} = e^{2i\alpha_0}\,p_0\,a_p\left[\left(c + i c_\alpha\right)\cos\phi_{\text{pr}} + i d\sin\phi_{\text{pr}}\right],$$
where the three dimensionless transfer coefficients depend *only* on $(i, s_I, \kappa, \alpha')$:
$$c \equiv 1 - \frac{\kappa}{s_I}, \qquad c_\alpha \equiv \frac{2\alpha'}{s_I}, \qquad d \equiv \frac{2}{s_I\sin^2 i}.$$

Rotate into the sky frame of the time-averaged polarization angle $\overline{\chi}$ by defining the normalized rotated Stokes perturbation $\delta\tilde{w}(\phi) \equiv \delta\tilde{q}(\phi) + i\,\delta\tilde{u}(\phi) = \delta\!\left(e^{-2i\overline{\chi}}\mathcal{P}/I\right)$. Since $P = |\mathcal{P}|/I$ and $\chi = \frac{1}{2}\arg\mathcal{P}$, first-order polar calculus gives $\delta\tilde{q}(\phi) = \delta P(\phi)$ and $\delta\tilde{u}(\phi) = 2\overline{P}\,\delta\chi(\phi)$, so for any fundamental Fourier mode $\delta\tilde{w}(\phi) = z_c\cos\phi + z_s\sin\phi$ ($z_c, z_s \in \mathbb{C}$),
$$A_{\text{PD}}^2 = (\operatorname{Re} z_c)^2 + (\operatorname{Re} z_s)^2, \qquad (2\overline{P}\,A_{\text{PA}})^2 = (\operatorname{Im} z_c)^2 + (\operatorname{Im} z_s)^2,$$
and hence the Euclidean combined polarization modulation obeys the exact norm identity
$$A_{\text{pol}}^2 \equiv A_{\text{PD}}^2 + (2\overline{P}\,A_{\text{PA}})^2 = |z_c|^2 + |z_s|^2.$$

Now match the total flux phasor $\mathbf{a}_p + \mathbf{a}_m = (a_I, 0)$, giving the precessing flux phasor
$$\mathbf{a}_p = (a_{p,c},\; a_{p,s}) = a_I(1 - \alpha_m\cos\psi_m,\; -\alpha_m\sin\psi_m), \qquad \|\mathbf{a}_p\| = a_I\sqrt{1 - 2\alpha_m\cos\psi_m + \alpha_m^2}.$$
Using the exact trigonometric identities $a_p\cos(\phi - \phi_p) = a_{p,c}\cos\phi + a_{p,s}\sin\phi$ and $a_p\sin(\phi - \phi_p) = -a_{p,s}\cos\phi + a_{p,c}\sin\phi$ (valid for either sign of $a_p$), and letting $\tilde{\chi} \equiv \overline{\chi} - \alpha_0$, we obtain
$$\delta\tilde{w}(\phi) = \frac{e^{-2i\overline{\chi}}\delta\mathcal{P} - \overline{P}\,\delta I}{\overline{I}} = z_c\cos\phi + z_s\sin\phi,$$
with
$$z_c = p_0 v_c + r_c, \qquad z_s = p_0 v_s + r_s,$$
where
$$v_c = e^{-2i\tilde{\chi}}\big[(c + i c_\alpha)a_{p,c} - i d a_{p,s}\big], \qquad v_s = e^{-2i\tilde{\chi}}\big[(c + i c_\alpha)a_{p,s} + i d a_{p,c}\big],$$
and $\mathbf{r} = (r_c, r_s) \in \mathbb{R}^2$ is the fixed-axis residual phasor:
$$r_c = a_I(\alpha_m p_m \cos\psi_m - \overline{P}), \qquad r_s = a_I\alpha_m p_m \sin\psi_m.$$
Direct algebraic expansion yields an exact cancellation of the $c_\alpha d$ cross-terms in $\|\mathbf{v}\|^2 = |v_c|^2 + |v_s|^2$:
$$\|\mathbf{v}\|^2 = (c^2 + c_\alpha^2 + d^2)\|\mathbf{a}_p\|^2,$$
$$\operatorname{Re}(\langle \mathbf{v}, \mathbf{r}\rangle) = (c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi})(\mathbf{a}_p\cdot\mathbf{r}) + (d\sin 2\tilde{\chi})(\mathbf{a}_p \times \mathbf{r}),$$
where the 2D cross product simplifies identically (the $\alpha_m^2\cos\psi_m\sin\psi_m$ terms cancel):
$$\mathbf{a}_p \times \mathbf{r} \equiv a_{p,c} r_s - a_{p,s} r_c = a_I^2\,\alpha_m(p_m - \overline{P})\sin\psi_m.$$
Defining $r_\parallel \equiv (\mathbf{a}_p\cdot\mathbf{r})/\|\mathbf{a}_p\|$ and $r_\perp \equiv (\mathbf{a}_p\times\mathbf{r})/\|\mathbf{a}_p\|$ (so $r_\parallel^2 + r_\perp^2 = \|\mathbf{r}\|^2$), the quadratic $A_{\text{pol}}^2(p_0) = \|\mathbf{v}\|^2 p_0^2 + 2\operatorname{Re}(\langle\mathbf{v}, \mathbf{r}\rangle)\,p_0 + \|\mathbf{r}\|^2$ achieves its exact global minimum over $p_0 \in \mathbb{R}$ at
$$\min_{p_0 \in \mathbb{R}} A_{\text{pol}}^2 = \|\mathbf{r}\|^2 - \frac{\big[(c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi})r_\parallel + (d\sin 2\tilde{\chi})r_\perp\big]^2}{c^2 + c_\alpha^2 + d^2}.$$

**Specializing to Theorem 1 ($\alpha_m = 0$, arbitrary stationary background):**
When $\alpha_m = 0$, $\mathbf{a}_p = (a_I, 0)$ and $\mathbf{r} = (-\overline{P}a_I, 0)$, so $r_\perp \equiv 0$, $r_\parallel = -\overline{P}a_I$, and substituting $x = p_0/\overline{P}$ directly yields
$$\frac{A_{\text{pol}}^2}{(\overline{P}\,a_I)^2} = \left(c x - \cos 2\tilde{\chi}\right)^2 + \left(c_\alpha x - \sin 2\tilde{\chi}\right)^2 + d^2 x^2 = (c^2 + c_\alpha^2 + d^2)x^2 - 2(c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi})x + 1.$$
Since $|c\cos 2\tilde{\chi} + c_\alpha\sin 2\tilde{\chi}| \le \sqrt{c^2 + c_\alpha^2}$, minimizing over $(x, \tilde{\chi}) \in \mathbb{R} \times [0,\pi)$ gives the exact minimum
$$\min_{x, \tilde{\chi}} \frac{A_{\text{pol}}^2}{(\overline{P}\,a_I)^2} = 1 - \frac{c^2 + c_\alpha^2}{c^2 + c_\alpha^2 + d^2} = \frac{d^2}{c^2 + c_\alpha^2 + d^2} = \frac{4}{\big[(s_I - \kappa)^2 + (2\alpha')^2\big]\sin^4 i + 4} \equiv \mathcal{B}_{\text{GR}}^2,$$
saturated at $2\tilde{\chi}_* = \operatorname{atan2}(c_\alpha, c)$ and $x_* = \sqrt{c^2 + c_\alpha^2}/(c^2 + c_\alpha^2 + d^2)$.

**Proof of the sharper physical-sign floor ($A_{\text{pol}} \ge \overline{P}\,a_I$):**
When $p_0 \ge 0$ ($x \ge 0$), $\alpha' = 0$, $\cos 2\tilde{\chi} \ge 0$, and $\kappa \ge s_I > 0$, we have $c = 1 - \kappa/s_I \le 0$. Then $-2 c\cos(2\tilde{\chi})\,x = 2|c|\cos(2\tilde{\chi})\,x \ge 0$ for all $x \ge 0$, so every $x$-dependent term in $(c^2 + d^2)x^2 + 2|c|\cos(2\tilde{\chi})x + 1$ is non-negative and strictly increasing on $x \ge 0$. Hence the minimum over $x \ge 0$ is uniquely attained at $x = 0$ ($p_0 = 0$) with value $A_{\text{pol}} = \overline{P}\,a_I$.

**Specializing to Theorem 4 (jet-aligned frame $\tilde{\chi} = 0$, $\alpha' = 0$):**
With $\sin 2\tilde{\chi} = 0$, the cross-term vanishes and
$$\min_{p_0 \in \mathbb{R}} A_{\text{pol}}^2 = \|\mathbf{r}\|^2 - \frac{c^2}{c^2 + d^2}r_\parallel^2 = \mathcal{B}^2 r_\parallel^2 + r_\perp^2 = \mathcal{B}^2\|\mathbf{r}\|^2 + (1 - \mathcal{B}^2)r_\perp^2.$$
Substituting $\|\mathbf{r}\|^2 = (\overline{P}\,a_I)^2(1 - 2y_m\cos\psi_m + y_m^2)$ (where $y_m = \alpha_m p_m/\overline{P}$) and $r_\perp^2 = (\overline{P}\,a_I)^2\frac{\alpha_m^2(p_m/\overline{P} - 1)^2\sin^2\psi_m}{1 - 2\alpha_m\cos\psi_m + \alpha_m^2}$ yields the closed-form identity in Theorem 4. Dropping the non-negative second term yields $A_{\text{pol}} \ge \mathcal{B}\,\overline{P}\,a_I\sqrt{1 - 2y_m\cos\psi_m + y_m^2} \ge \mathcal{B}\,\overline{P}\,a_I\,|\sin\psi_m|$ (since $\min_{y_m}(1 - 2y_m\cos\psi_m + y_m^2) = \sin^2\psi_m$ at $y_m = \cos\psi_m$).

**Proof of Corollary 4b (Hybrid Precession + Intrinsic Modulation):**
1. *Corona carrying observed PD ($p_0 \ge \overline{P}$, $\tilde{\chi} = 0$):* Since $\delta U_m \equiv 0$, $2\overline{P}\,A_{\text{PA}} = \frac{|U_p|}{\overline{I}} = \sqrt{c_\alpha^2 + d^2}\,|p_0|\,\|\mathbf{a}_p\| \ge |d|\,|p_0|\,\|\mathbf{a}_p\| = \frac{2|p_0|}{|s_I|\sin^2 i}\|\mathbf{a}_p\|$. Thus $\|\mathbf{a}_p\| \le \frac{|s_I|\sin^2 i}{|p_0|/\overline{P}}A_{\text{PA}} \le |s_I|\sin^2 i\,A_{\text{PA}}$. By the triangle inequality on $\mathbf{a}_I = \mathbf{a}_p + \mathbf{a}_{\text{int}}$, $\eta_{\text{int}} = \|\mathbf{a}_{\text{int}}\|/a_I \ge 1 - \|\mathbf{a}_p\|/a_I \ge 1 - |s_I|\sin^2 i\,(A_{\text{PA}}/a_I)$ (and with 5-bin attenuation, replacing $A_{\text{PA}}$ by $A_{\text{PA},5}/\operatorname{sinc}(1/5)$).
2. *Arbitrary stationary polarized background ($p_0 \ge 0$, constant-PD intrinsic mode $p_m = \overline{P}$):* Setting $p_m = \overline{P}$ gives $\mathbf{r} = -\overline{P}\,\mathbf{a}_p$ identically for *all* phase lags $\psi_{\text{int}} \in [0, 2\pi)$, so $r_\perp \equiv 0$ and $A_{\text{pol}} \ge \mathcal{B}_+\,\overline{P}\,\|\mathbf{a}_p\| \ge \mathcal{B}_+\,\overline{P}\,a_I(1 - \eta_{\text{int}})$, where $\mathcal{B}_+ = 1$ if $\kappa \ge s_I > 0$ and $\mathcal{B}_+ = \mathcal{B}$ otherwise. Hence $\eta_{\text{int}} \ge 1 - A_{\text{pol}}/(\mathcal{B}_+\,\overline{P}\,a_I)$ independently of $\psi_{\text{int}}$.

### 4. Proof of Exact Nonlinear All-Orders Identities at $p_p = 0$ (Theorem 2a)
When $p_p \equiv 0$ and $(Q_s, U_s)$ is constant with $\sqrt{Q_s^2 + U_s^2} = \overline{P}\,\overline{I}$, where $\overline{P} \equiv \sqrt{\overline{Q}^2 + \overline{U}^2}/\overline{I}$ is the flux-weighted time-averaged polarization degree (as measured by summing IXPE Stokes counts across an observation, distinct from the unweighted phase average $\mathbb{E}[P(\phi)]$), the instantaneous polarization degree is $P(\phi) = \overline{P}/X(\phi)$ with $X(\phi) = I(\phi)/\overline{I} > 0$, $\mathbb{E}[X] = 1$, and $\operatorname{Var}(X) = \sigma_I^2$.
- **For sinusoidal $X(\phi) = 1 + a_I\cos\phi$ ($0 < a_I < 1$):** Using the standard contour integrals $\frac{1}{2\pi}\int_0^{2\pi} \frac{d\phi}{1 + a\cos\phi} = (1 - a^2)^{-1/2}$ and $\frac{1}{2\pi}\int_0^{2\pi} \frac{d\phi}{(1 + a\cos\phi)^2} = (1 - a^2)^{-3/2}$,
  $$\mathbb{E}[P] = \frac{\overline{P}}{\sqrt{1 - a_I^2}}, \qquad \mathbb{E}[P^2] = \frac{\overline{P}^2}{(1 - a_I^2)^{3/2}}, \qquad \sigma_P = \sqrt{\mathbb{E}[P^2] - \mathbb{E}[P]^2} = \overline{P}\sqrt{\frac{1 - \sqrt{1 - a_I^2}}{(1 - a_I^2)^{3/2}}}.$$
  For the fundamental Fourier cosine semi-amplitude, using $\frac{\cos\phi}{1 + a\cos\phi} = \frac{1}{a}\left(1 - \frac{1}{1 + a\cos\phi}\right)$,
  $$A_{\text{PD},1} = \left|\frac{1}{\pi}\int_0^{2\pi}\frac{\overline{P}\cos\phi}{1 + a_I\cos\phi}\,d\phi\right| = \frac{2\overline{P}}{a_I}\left(\frac{1}{\sqrt{1 - a_I^2}} - 1\right) = \overline{P}\,a_I\sum_{n=0}^{\infty}\frac{2}{4^{n+1}}\binom{2n+2}{n+1}a_I^{2n} > \overline{P}\,a_I$$
  (specifically $\overline{P}\,a_I\big(1 + \frac{3}{4}a_I^2 + \frac{5}{8}a_I^4 + \cdots\big)$, strictly exceeding $\overline{P}\,a_I$ for all $a_I \in (0,1)$). Similarly, $(1 - \sqrt{1-a_I^2})/(1-a_I^2)^{3/2} = \frac{1}{2}a_I^2(1 + \frac{7}{4}a_I^2 + \cdots) > \frac{1}{2}a_I^2 = \sigma_I^2$.
- **For arbitrary positive periodic $X(\phi) \in (0, X_{\max}]$:** Writing $\mu_{1/X} \equiv \mathbb{E}[1/X] \ge 1$ (by Jensen's inequality),
  $$\operatorname{Var}\!\left(\frac{1}{X}\right) = \mathbb{E}\!\left[\frac{(1 - \mu_{1/X} X)^2}{X^2}\right] \ge \frac{1}{X_{\max}^2}\mathbb{E}\!\left[(1 - \mu_{1/X} X)^2\right] = \frac{\mu_{1/X}^2\sigma_I^2 + (\mu_{1/X} - 1)^2}{X_{\max}^2} \ge \frac{\mu_{1/X}^2\sigma_I^2}{X_{\max}^2},$$
  so $\sigma_P \ge (\overline{P}\,\sigma_I / X_{\max})\,\mathbb{E}[1/X] > \overline{P}\,\sigma_I / X_{\max}$.

### 5. Finite-Binning Attenuation and Discrete Parseval Identity on $\mathbb{Z}_5$
Zhao et al. (2024, Table 2) fold IXPE Stokes parameters into $N = 5$ equal QPO phase bins of width $\Delta\phi = 2\pi/5$ and fit $y(\phi_k) = A\sin[2\pi(\phi_k - \phi_0)] + B$. Averaging a pure fundamental sinusoid over each bin attenuates its amplitude by
$$\operatorname{sinc}\!\left(\frac{1}{5}\right) \equiv \frac{1}{2\pi/5}\int_{-\pi/5}^{\pi/5}\cos\phi\,d\phi = \frac{\sin(\pi/5)}{\pi/5} \approx 0.935489.$$
By discrete Parseval's theorem on $\mathbb{Z}_5$, the sample variance of any 5-bin sequence $(y_0,\dots,y_4)$ equals $\frac{1}{2}(A_1^2 + A_2^2)$, where $A_1, A_2$ are the exact 1st- and 2nd-harmonic DFT semi-amplitudes; hence $A_{\text{tot},5} \equiv \sqrt{2}\,\operatorname{std}(y_k) = \sqrt{A_1^2 + A_2^2}$. For equal-exposure bins with mean error $\sigma_{\bar{y}} = \sigma_{\text{bin}}/\sqrt{5}$, the constant-fit $\chi^2_{\text{const}} = \sum_{k=0}^4 (y_k - \bar{y})^2/\sigma_{\text{bin}}^2 = (A_1^2 + A_2^2)/(2\sigma_{\bar{y}}^2)$, directly constraining both $m=1$ and $m=2$ harmonics simultaneously.

### 6. Physical Emission Models, Polarized-Flux Budget, and Statistical Metric
We evaluate three standard radiative-transfer angular intensity laws $F_p(\mu)$ (Poutanen & Svensson 1996; Chandrasekhar 1960; Veledina, Poutanen & Ingram 2013):
1. **Moderate-$\tau$ Comptonizing slab ($\tau = 1$):** $F_p(\mu) \propto \mu(1 - e^{-\tau/\mu})$, $s_I = \mu_0^{-1} - (\tau/\mu_0^2)e^{-\tau/\mu_0}/(1 - e^{-\tau/\mu_0})$.
2. **Lambertian flat slab:** $F_p(\mu) \propto \mu$, $s_I = \mu_0^{-1}$.
3. **Chandrasekhar limb-darkened atmosphere:** $F_p(\mu) \propto \mu(1 + 2.06\mu)$, $s_I = \mu_0^{-1} + 2.06/(1 + 2.06\mu_0)$ (benchmarked against the numerical solution of Chandrasekhar's coupled $H_l, H_r$ integral equations, reproducing $P(\mu=0) = 11.7127\%$).

For slab/Thomson scattering polarization $p_p(\mu) \propto (1 - \mu^2)$, $\kappa = 2\mu_0/(1 - \mu_0^2)$. (Note: single-scattering Thomson polarization $p_p \propto (1-\mu^2)/(1+\mu^2)$ has $\kappa = 4\mu_0/(1-\mu_0^4) > 2\mu_0/(1-\mu_0^2)$, and Chandrasekhar's exact electron-scattering atmosphere has an even larger $\kappa$, making our slab $\kappa$ conservative.)

Parameterizing any stationary background by its polarized flux budget $q_{s,\max} \equiv (1-f_p)p_{s,\max}/\overline{P} \in [0, 1]$, flux-weighted Stokes addition $\overline{P} = f_p p_0 + (1-f_p)p_s \le f_p p_0 + q_{s,\max}\overline{P}$ enforces $x = p_0/\overline{P} \ge (1 - q_{s,\max})/f_p \ge 1 - q_{s,\max}$.

To measure statistical tension conservatively against Zhao et al. (2024) Table 2 ($A_{\text{PD,obs}} = 0.20 \pm 0.20\%$, $A_{\text{PA,obs}} = 1.4^{+1.6}_{-1.0}\,\text{deg}$), we compute the one-sided excess $\chi^2$:
$$\Delta\chi^2 = \left[\max\!\left(0,\; \frac{A_{\text{PD},5} - A_{\text{PD,obs}}}{\sigma_{\text{PD}}}\right)\right]^2 + \left[\max\!\left(0,\; \frac{A_{\text{PA},5} - A_{\text{PA,obs}}}{\sigma_{\text{PA},+}}\right)\right]^2,$$
converted to a 2-d.o.f. $p$-value and two-sided equivalent Gaussian $\sigma$ (which is strictly conservative because best-fit positive sine amplitudes with a free phase are already biased upward by noise).

## Verification

`/workspace/submission/PC-000055/verify.py` (Python 3, `numpy`, `scipy`, stdlib only; no network) independently verifies every theorem and numerical result:
- **[0]** Checks all Swift J1727.8–1613 published inputs, $\operatorname{sinc}(1/5)$, $\overline{P}\,a_I$, and the discrete Parseval 5-bin total amplitude implied by Zhao et al. (2024) Table 2.
- **[1]** Solves Chandrasekhar (1960)'s coupled $H_l, H_r$ radiative-transfer integral equations via 128-point Gauss–Legendre quadrature, verifying $q = 0.689891$, $c = 0.872941$, and $P(\mu=0) = 11.7127\%$.
- **[2]** Tests the exact Master Phasor Identity (Theorem 4) and Theorem 1 (including arbitrary $\alpha_0, \alpha', \overline{\chi}, \alpha_m, p_m, \psi_m$) over 100 random 3D spherical Stokes-quadrature trials at $\beta = 10^{-6}$, verifying agreement to $7.887 \times 10^{-10}$ and exact saturation of $\mathcal{B}_{\text{GR}}$ to $4.158 \times 10^{-16}$.
- **[3]** Verifies the closed-form all-orders nonlinear identities at $p_p = 0$ ($A_{\text{PD},1}$ and $\sigma_P$) and the general waveform bound against 8192-point quadrature to $<10^{-13}$, plus the 5-bin nonlinear value $A_{\text{PD},5} = 0.7110\%$.
- **[4]** Evaluates Theorems 1 and 3 across `compton_slab_tau1`, `lambert`, and `chandra_ld` for $i \in \{38^\circ, 48^\circ, 60^\circ, 74^\circ\}$ and stationary polarized-flux budgets $q_{s,\max} \in [0, 1]$.
- **[5]** Performs nonlinear finite-$\beta$ numerical global optimization over $\beta \in [2^\circ, 82^\circ]$ (41 points), $p_0 \in [-25\%, +25\%]$ (26 points), $2\overline{\chi} \in [0, \pi]$ (9 points, covering $[0, 2\pi)$ by verified $\phi \to -\phi$ reflection symmetry), and 5 bin phase offsets, evaluating both non-wrapping $m=1$ minima and full-domain all-harmonics Parseval minima $A_{\text{pol,tot},5}$.
- **[6]** Evaluates the finite-$\beta$ nonlinear $\beta \in \{10^\circ, 15^\circ, 20^\circ\}$ Vincentelli et al. (2026) consistency test on Swift J1727.8–1613.
- **[7]** Evaluates Theorem 4 necessary conditions for co-modulated reflection and hybrid intrinsic modulation ($\eta_{\text{int}}$).
- **[8]** Evaluates falsifiable lower bounds for IGR J17091–3624 (Ewing et al. 2025).

Exact verbatim output of `python3 /workspace/submission/PC-000055/verify.py`:

```text
=========================================================================
PC-000055 VERIFICATION SUITE
=========================================================================
[0] Swift J1727.8-1613 published inputs (Zhao et al. 2024, arXiv:2401.08970):
    P_bar = 4.28 +/- 0.20 %, sigma_I = 12.30 %, a_I = 17.3948 %
    sinc(1/5) = 0.935489, P_bar*a_I = 0.7445 %, P_bar*a_I*sinc5 = 0.6965 %
    A_PD_obs = 0.20 +/- 0.20 %, A_PA_obs = 1.4 +1.6/-1.0 deg
    2*P_bar*A_PA_obs = 0.2092 %, A_pol_obs = 0.2894 % (debinned: 0.3093 %)
    Parseval 5-bin total from chi^2_const (2.06, 0.47): A_PD_tot~0.406 %, A_PA_tot~1.36 deg, A_pol_tot~0.454 %

[1] Chandrasekhar (1960) H-function benchmark: q = 0.689891, c = 0.872941, P(mu=0) = 11.7127 % (PASS)

[2] Master Phasor & Theorem 1 exact verification (100 random 3D trials, beta=1e-6):
    Max relative error vs 3D spherical Stokes quadrature: 7.887e-10 (PASS)
    Max relative saturation error of B_GR bound:          4.158e-16 (PASS)

[3] Exact nonlinear all-orders identities at p_p = 0 (constant Q_s, U_s):
    a_I=10.00%: A_PD,1=0.4312% (1.00756x linear), sigma_P=0.3053% (1.00883x linear)
    a_I=17.39%: A_PD,1=0.7618% (1.02328x linear), sigma_P=0.5408% (1.02723x linear)
    a_I=30.00%: A_PD,1=1.3777% (1.07300x linear), sigma_P=0.9859% (1.08587x linear)
    a_I=50.00%: A_PD,1=2.6485% (1.23760x linear), sigma_P=1.9438% (1.28458x linear)
    Swift J1727 nonlinear p_p=0 5-bin A_PD,5 = 0.7110 % (vs linear 5-bin 0.6965 %)

[4] Theorem 1 & 3 bounds for Swift J1727 (5-bin attenuated, jet-aligned PA):
    Case A: Thermal/unpolarized stationary background (p_s <= 0 => x = p_p/P_bar >= 1)
    Model              |   i |   s_I |   kap |  APD5% | APA5deg |  Apol5% |    chi2 | 2dof sig
    compton_slab_tau1  |  38 |  0.64 |  4.16 |   4.53 |   38.48 |   7.319 | 1005.64 |   31.60s
    compton_slab_tau1  |  48 |  0.85 |  2.42 |   1.99 |   19.90 |   3.577 |  213.71 |   14.42s
    compton_slab_tau1  |  60 |  1.37 |  1.33 |   0.68 |    9.05 |   1.511 |   28.51 |    4.98s
    compton_slab_tau1  |  74 |  3.27 |  0.60 |   0.13 |    3.09 |   0.478 |    1.11 |    0.56s
    lambert            |  38 |  1.27 |  4.16 |   2.28 |   19.38 |   3.687 |  234.70 |   15.13s
    lambert            |  48 |  1.49 |  2.42 |   1.13 |   11.30 |   2.031 |   59.85 |    7.44s
    lambert            |  60 |  2.00 |  1.33 |   0.46 |    6.22 |   1.038 |   10.81 |    2.84s
    lambert            |  74 |  3.63 |  0.60 |   0.11 |    2.78 |   0.431 |    0.75 |    0.40s
    chandra_ld         |  38 |  2.05 |  4.16 |   1.41 |   11.97 |   2.278 |   80.26 |    8.69s
    chandra_ld         |  48 |  2.36 |  2.42 |   0.71 |    7.15 |   1.286 |   19.55 |    4.03s
    chandra_ld         |  60 |  3.01 |  1.33 |   0.31 |    4.12 |   0.689 |    3.19 |    1.27s
    chandra_ld         |  74 |  4.94 |  0.60 |   0.08 |    2.04 |   0.316 |    0.16 |    0.10s

    Case B: Stationary polarized flux budget q_s_max = (1-f_p)*p_s_max/P_bar at i = 48 deg:
    Model              | q_s_max | x_min |  APD5% | APA5deg |  Apol5% |    chi2 | 2dof sig
    compton_slab_tau1  |    0.00 |  1.00 |   1.99 |   19.90 |   3.577 |  213.71 |   14.42s
    compton_slab_tau1  |    0.50 |  0.50 |   1.34 |    9.95 |   2.003 |   61.21 |    7.53s
    compton_slab_tau1  |    0.75 |  0.25 |   1.02 |    4.97 |   1.262 |   21.79 |    4.28s
    compton_slab_tau1  |    0.90 |  0.10 |   0.83 |    1.99 |   0.878 |    9.92 |    2.70s
    compton_slab_tau1  |    1.00 |  0.00 |   0.70 |    0.00 |   0.696 |    6.16 |    2.00s
    lambert            |    0.00 |  1.00 |   1.13 |   11.30 |   2.031 |   59.85 |    7.44s
    lambert            |    0.50 |  0.50 |   0.91 |    5.65 |   1.243 |   19.75 |    4.05s
    lambert            |    0.75 |  0.25 |   0.80 |    2.82 |   0.909 |    9.93 |    2.70s
    lambert            |    0.90 |  0.10 |   0.74 |    1.13 |   0.759 |    7.28 |    2.22s
    lambert            |    1.00 |  0.00 |   0.70 |    0.00 |   0.696 |    6.16 |    2.00s
    chandra_ld         |    0.00 |  1.00 |   0.71 |    7.15 |   1.286 |   19.55 |    4.03s
    chandra_ld         |    0.50 |  0.50 |   0.71 |    3.58 |   0.885 |    8.24 |    2.40s
    chandra_ld         |    0.75 |  0.25 |   0.70 |    1.79 |   0.750 |    6.34 |    2.03s
    chandra_ld         |    0.90 |  0.10 |   0.70 |    0.72 |   0.706 |    6.21 |    2.01s
    chandra_ld         |    1.00 |  0.00 |   0.70 |    0.00 |   0.696 |    6.16 |    2.00s

    Case C: Completely unconstrained x in (-inf, +inf) and arbitrary chi_bar (Theorem 1 floor B):
    Model              |   i | B_unconst | Apol_min% | Apol5_min%
    compton_slab_tau1  |  38 |    0.8320 |    0.6194 |     0.5794
    compton_slab_tau1  |  48 |    0.9170 |    0.6827 |     0.6387
    compton_slab_tau1  |  60 |    0.9999 |    0.7444 |     0.6964
    compton_slab_tau1  |  74 |    0.6294 |    0.4686 |     0.4384
    lambert            |  38 |    0.8771 |    0.6530 |     0.6109
    lambert            |  48 |    0.9687 |    0.7212 |     0.6746
    lambert            |  60 |    0.9701 |    0.7223 |     0.6757
    lambert            |  74 |    0.5811 |    0.4326 |     0.4047
    chandra_ld         |  38 |    0.9289 |    0.6916 |     0.6469
    chandra_ld         |  48 |    0.9999 |    0.7444 |     0.6964
    chandra_ld         |  60 |    0.8459 |    0.6298 |     0.5891
    chandra_ld         |  74 |    0.4459 |    0.3319 |     0.3105

[5] Nonlinear finite-beta numerical global minima (Swift J1727, P_bar=4.28%, sigma_I=12.3%):
    Grid: beta in [2, 82] deg (41 pts), p0 in [-25%, 25%] (26 pts), 2*chi_bar in [0, pi] (9 pts; phi->-phi symmetry).
    (a) Non-wrapping one-sided regime beta < min(i, 90-i), arbitrary p0 in [-25%,25%], arbitrary chi_bar:
    (b) Full domain beta in [2, 82] deg using all-harmonics 5-bin Parseval A_pol,tot5 = sqrt(A1^2+A2^2):
    Model              |   i | non-wrap min Apol5% | all-beta min Apol_tot5% | all-beta min cont%
    compton_slab_tau1  |  38 |              0.708% |                  0.610% |             0.712%
    compton_slab_tau1  |  48 |              0.696% |                  0.594% |             0.722%
    compton_slab_tau1  |  60 |              0.718% |                  0.657% |             0.791%
    lambert            |  38 |              0.620% |                  0.619% |             0.676%
    lambert            |  48 |              0.683% |                  0.593% |             0.699%
    lambert            |  60 |              0.687% |                  0.654% |             0.740%
    chandra_ld         |  38 |              0.627% |                  0.602% |             0.676%
    chandra_ld         |  48 |              0.675% |                  0.519% |             0.671%
    chandra_ld         |  60 |              0.610% |                  0.610% |             0.652%

[6] Vincentelli et al. (2026, arXiv:2605.27510) beta = 10, 15, 20 deg test on Swift J1727:
    Model: compton_slab_tau1
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 5.00% < 12.30%)
      i=38d, beta=15.0d: INFEASIBLE (max flux RMS at fp=1 is 7.80% < 12.30%)
      i=38d, beta=20.0d: INFEASIBLE (max flux RMS at fp=1 is 10.97% < 12.30%)
      i=48d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 8.06% < 12.30%)
      i=48d, beta=15.0d: fp=0.973 | [p_s=0] p0= 5.12%, APD5=2.05%, APA5=19.31d | [p0=0] p_s_req=158.8%
      i=48d, beta=20.0d: fp=0.685 | [p_s=0] p0= 8.34%, APD5=2.55%, APA5=26.28d | [p0=0] p_s_req= 13.6%
      i=60d, beta=10.0d: fp=0.802 | [p_s=0] p0= 5.72%, APD5=0.65%, APA5=10.91d | [p0=0] p_s_req= 21.6%
      i=60d, beta=15.0d: fp=0.507 | [p_s=0] p0= 9.95%, APD5=0.52%, APA5=16.57d | [p0=0] p_s_req=  8.7%
      i=60d, beta=20.0d: fp=0.354 | [p_s=0] p0=16.55%, APD5=0.21%, APA5=22.54d | [p0=0] p_s_req=  6.6%
    Model: lambert
      i=38d, beta=10.0d: INFEASIBLE (max flux RMS at fp=1 is 9.74% < 12.30%)
      i=38d, beta=15.0d: fp=0.831 | [p_s=0] p0= 6.19%, APD5=2.84%, APA5=23.50d | [p0=0] p_s_req= 25.3%
      i=38d, beta=20.0d: fp=0.612 | [p_s=0] p0= 9.89%, APD5=3.78%, APA5=32.20d | [p0=0] p_s_req= 11.0%
      i=48d, beta=10.0d: fp=0.888 | [p_s=0] p0= 5.21%, APD5=1.23%, APA5=12.71d | [p0=0] p_s_req= 38.3%
      i=48d, beta=15.0d: fp=0.585 | [p_s=0] p0= 8.80%, APD5=1.51%, APA5=19.33d | [p0=0] p_s_req= 10.3%
      i=48d, beta=20.0d: fp=0.430 | [p_s=0] p0=14.06%, APD5=1.83%, APA5=26.34d | [p0=0] p_s_req=  7.5%
      i=60d, beta=10.0d: fp=0.570 | [p_s=0] p0= 8.13%, APD5=0.27%, APA5=10.91d | [p0=0] p_s_req=  9.9%
      i=60d, beta=15.0d: fp=0.375 | [p_s=0] p0=13.72%, APD5=0.03%, APA5=16.58d | [p0=0] p_s_req=  6.8%
      i=60d, beta=20.0d: fp=0.276 | [p_s=0] p0=21.92%, APD5=0.48%, APA5=22.54d | [p0=0] p_s_req=  5.9%
    Model: chandra_ld
      i=38d, beta=10.0d: fp=0.786 | [p_s=0] p0= 6.00%, APD5=1.70%, APA5=15.39d | [p0=0] p_s_req= 20.0%
      i=38d, beta=15.0d: fp=0.523 | [p_s=0] p0=10.31%, APD5=2.29%, APA5=23.56d | [p0=0] p_s_req=  9.0%
      i=38d, beta=20.0d: fp=0.391 | [p_s=0] p0=17.00%, APD5=3.03%, APA5=32.35d | [p0=0] p_s_req=  7.0%
      i=48d, beta=10.0d: fp=0.570 | [p_s=0] p0= 8.27%, APD5=0.75%, APA5=12.73d | [p0=0] p_s_req= 10.0%
      i=48d, beta=15.0d: fp=0.381 | [p_s=0] p0=14.06%, APD5=0.77%, APA5=19.39d | [p0=0] p_s_req=  6.9%
      i=48d, beta=20.0d: fp=0.288 | [p_s=0] p0=22.78%, APD5=0.77%, APA5=26.46d | [p0=0] p_s_req=  6.0%
      i=60d, beta=10.0d: fp=0.388 | [p_s=0] p0=12.12%, APD5=0.35%, APA5=10.92d | [p0=0] p_s_req=  7.0%
      i=60d, beta=15.0d: fp=0.264 | [p_s=0] p0=20.16%, APD5=0.96%, APA5=16.62d | [p0=0] p_s_req=  5.8%
      i=60d, beta=20.0d: fp=0.203 | [p_s=0] p0=31.47%, APD5=1.70%, APA5=22.64d | [p0=0] p_s_req=  5.4%

[7] Theorem 4: Necessary conditions for the two physical escape hatches (Swift J1727, i=48 deg):
    (a) Co-modulated reflection (p_r = 20%, Lambertian i=48 deg):
        Max allowed phase lag |psi_r| <= 24.55 deg (p_p>=0), <= 25.40 deg (p_p free)
        Min reflection QPO flux fraction alpha_r = dI_r/dI >= 12.51% (p_p>=0), >= 12.22% (p_p free)
        Exact full-cancellation threshold (psi_r=0, p_p=0): alpha_r = P_bar/p_r = 21.40%
    (b) Minimum non-precessing intrinsic flux modulation fraction eta_int = a_{I,int}/a_I:
    Model              |   i | eta_int(p_p>=Pbar,cent) | eta_int(p_p>=Pbar,+1s) | eta_int(arb p_s,p_p>=0)
    compton_slab_tau1  |  38 |                   96.4% |                  92.2% |                   58.4%
    compton_slab_tau1  |  48 |                   93.0% |                  84.9% |                   58.4%
    compton_slab_tau1  |  60 |                   84.5% |                  66.8% |                   58.4%
    lambert            |  38 |                   92.8% |                  84.5% |                   58.4%
    lambert            |  48 |                   87.6% |                  73.4% |                   58.4%
    lambert            |  60 |                   77.5% |                  51.7% |                   57.2%
    chandra_ld         |  38 |                   88.3% |                  74.9% |                   58.4%
    chandra_ld         |  48 |                   80.4% |                  58.1% |                   58.4%
    chandra_ld         |  60 |                   66.0% |                  27.2% |                   50.9%

[8] Falsifiable predictions for IGR J17091-3624 (P_bar = 9.1 +/- 1.6%, 0.2 Hz Type-C QPO):
    sigma_I=10.0%, i=60d (Lambert): [p_s<=0] A_PA>=5.40 deg, A_pol>=1.92% | [arb stationary bg] A_pol>=1.25%
    sigma_I=10.0%, i=70d (Lambert): [p_s<=0] A_PA>=3.14 deg, A_pol>=1.05% | [arb stationary bg] A_pol>=0.93%
    sigma_I=15.0%, i=60d (Lambert): [p_s<=0] A_PA>=8.10 deg, A_pol>=2.88% | [arb stationary bg] A_pol>=1.87%
    sigma_I=15.0%, i=70d (Lambert): [p_s<=0] A_PA>=4.71 deg, A_pol>=1.58% | [arb stationary bg] A_pol>=1.40%

ALL ASSERTIONS PASSED SUCCESSFULLY in 35.48 s.
```

## Sources

1. **Ingram, A. R. & Motta, S. E. (2019/2020)**, *A review of quasi-periodic oscillations from black hole X-ray binaries: observation and theory*, New Astronomy Reviews 85, 101524, https://arxiv.org/abs/2001.08758 (`arXiv:2001.08758`).
2. **Marcel, G., Turner, S. G. D., Ricketts, B. J., et al. (2026)**, *Disk warping and black hole X-ray binaries I. Tentative unification of low-frequency quasi-periodic oscillations*, A&A (2026), https://arxiv.org/abs/2511.10474 (`arXiv:2511.10474`).
3. **Vincentelli, F. M., et al. (2026)**, *The strength of Type-C quasi-periodic oscillations in black hole X-ray binaries correlates with the jet inclination*, MNRAS (2026), https://arxiv.org/abs/2605.27510 (`arXiv:2605.27510`).
4. **Mastichiadis, A. (2026)**, *Radiative feedbacks as drivers for quasi-periodic-oscillation activity in black-hole X-ray binaries*, A&A 710, A203 (2026), https://arxiv.org/abs/2604.22643 (`arXiv:2604.22643`).
5. **Marcel, G., Tetarenko, B., Ingram, A., Maccarone, T., Veledina, A., & Charles, P. (2026)**, *Accreting Stellar-Mass Black Holes*, Space Science Reviews 222, 80 (2026), https://doi.org/10.1007/s11214-026-01331-5 (`DOI:10.1007/s11214-026-01331-5`).
6. **Chatterjee, M. & Bhattacharya, D. (2026)**, *X-ray Comptonization in an Accreting Kerr Black Hole System with a Tilted Disc and Thermal Corona: A General-Relativistic Monte Carlo Simulation. I & II*, https://arxiv.org/abs/2610.26769 (`arXiv:2610.26769`) and https://arxiv.org/abs/2610.28938 (`arXiv:2610.28938`).
7. **Bollimpalli, D. A., Horák, J., Kluźniak, W., & Fragile, P. C. (2026)**, *Misalignment of the Lense-Thirring precession by an accretion torque*, A&A 707, A246 (2026), https://arxiv.org/abs/2503.20577 (`arXiv:2503.20577`).
8. **Zhao, Q.-C., et al. (2024)**, *The First Polarimetric View on Quasi-Periodic Oscillations in a Black Hole X-ray Binary*, ApJL 961, L42 (2024), https://arxiv.org/abs/2401.08970 (`arXiv:2401.08970`).
9. **Veledina, A., et al. (2023)**, *Discovery of X-ray Polarization from the Black Hole Transient Swift J1727.8–1613*, https://arxiv.org/abs/2309.15928 (`arXiv:2309.15928`).
10. **Ingram, A., et al. (2024)**, *Tracking the X-ray Polarization of the Black Hole Transient Swift J1727.8–1613 during a State Transition*, https://arxiv.org/abs/2311.05497 (`arXiv:2311.05497`).
11. **Wood, C. M., et al. (2024)**, *Swift J1727.8–1613 has the Largest Resolved Continuous Jet Ever Seen in an X-ray Binary*, https://arxiv.org/abs/2405.12370 (`arXiv:2405.12370`).
12. **Mata Sánchez, D., et al. (2025)**, *Dynamical confirmation of Swift J1727.8–1613*, A&A 693, A129 (2025), https://arxiv.org/abs/2408.13310 (`arXiv:2408.13310`).
13. **Ewing, M., et al. (2025)**, *The very high X-ray polarisation of accreting black hole IGR J17091−3624 in the hard state*, MNRAS 541, 1774 (2025), https://arxiv.org/abs/2503.22665 (`arXiv:2503.22665`).
14. **Veledina, A., Poutanen, J., & Ingram, A. (2013)**, *A Unified Lense-Thirring Precession Model for Optical and X-ray Quasi-periodic Oscillations in Black Hole Binaries*, ApJ 778, 165 (2013), https://arxiv.org/abs/1310.3821 (`arXiv:1310.3821`).
15. **Ingram, A., Maccarone, T. J., Poutanen, J., & Krawczynski, H. (2015)**, *Polarization modulation from Lense-Thirring precession in X-ray binaries*, ApJ 807, 53 (2015), https://arxiv.org/abs/1505.00015 (`arXiv:1505.00015`).
16. **Ingram, A., Done, C., & Fragile, P. C. (2009)**, *Low-frequency quasi-periodic oscillations spectra and Lense–Thirring precession*, MNRAS 397, L101 (2009), https://arxiv.org/abs/0901.1238 (`arXiv:0901.1238`).
17. **Ingram, A., et al. (2016)**, *A quasi-periodic modulation of the iron line centroid energy in the black hole binary H 1743-322*, MNRAS 461, 1967 (2016), https://arxiv.org/abs/1607.02866 (`arXiv:1607.02866`).
18. **Motta, S. E., et al. (2015)**, *Geometrical constraints on the origin of timing signals from black holes*, MNRAS 447, 2059 (2015), https://arxiv.org/abs/1404.7293 (`arXiv:1404.7293`).
19. **van den Eijnden, J., et al. (2017)**, *Inclination dependence of QPO phase lags in black hole X-ray binaries*, MNRAS 464, 2643 (2017), https://arxiv.org/abs/1610.03469 (`arXiv:1610.03469`).
20. **Mastichiadis, A., Petropoulou, M., & Kylafis, N. D. (2022)**, *A study of natural frequencies in a dynamic corona-disk system*, A&A 662, A118 (2022), https://arxiv.org/abs/2204.14139 (`arXiv:2204.14139`).
21. **Bellavita, C., García, F., Méndez, M., & Karpouzas, K. (2022)**, *vKompth: A variable Comptonisation model for low-frequency quasi-periodic oscillations in black-hole X-ray binaries*, MNRAS 515, 2099 (2022), https://arxiv.org/abs/2206.13609 (`arXiv:2206.13609`).
22. **Poutanen, J., Veledina, A., & Beloborodov, A. M. (2023)**, *Polarized X-rays from windy accretion in Cygnus X-1*, ApJL 949, L10 (2023), https://arxiv.org/abs/2302.11674 (`arXiv:2302.11674`), building on Poutanen, J. & Svensson, R. (1996), ApJ 470, 249, and Chandrasekhar, S. (1960), *Radiative Transfer*.
23. **Podgorný, J., et al. (2024/2025)**, *Recovery of X-ray polarization in Swift J1727.8–1613*, https://arxiv.org/abs/2404.19601 (`arXiv:2404.19601`), and *X-ray polarization of reflected thermal emission*, https://arxiv.org/abs/2507.23687 (`arXiv:2507.23687`).

## Comparison with known results

### Prior Submissions Check
Targeted searches of `OpenRSI-Foundation/physics-commons` and `OpenRSI-Foundation/openphysics-bench` (`"OpenRSI-Foundation" "physics-commons" "PC-000055" OR "PC-55" OR "type-C"`, `domain:github.com "OpenRSI-Foundation/physics-commons" "PC-000055" OR "PC-55" OR "QPO" OR "black-hole"`, and `"OpenRSI-Foundation" "openphysics-bench" "PC-000055" OR "PC-55" OR "QPO"`) returned **no prior submissions** for PC-000055 / PC-55.

### Comparison with Best Published 2024–2026 Results
- **Ingram et al. (2015, arXiv:1505.00015)** numerically modeled polarization modulation for specific precessing hot-flow geometries and noted that non-precessing disc emission dilutes polarization swings. **What is new:** We prove analytically (Theorem 1) that once the observed flux QPO amplitude $a_I$ and time-averaged polarization $\overline{P}$ are held fixed, the dilution fraction $f_p$ and misalignment $\beta$ cancel identically, yielding a closed-form universal lower bound $A_{\text{pol}} \ge \mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$ (and proving that unpolarized or thermal Chandrasekhar outer-disc dilution $p_s \le 0$ *increases* polarization modulation by $1/f_p$ rather than reducing it).
- **Zhao et al. (2024, arXiv:2401.08970)** reported the IXPE non-detection in Swift J1727.8–1613 ($A_{\text{PD}} = 0.2 \pm 0.2\%$, $A_{\text{PA}} = 1.4^{+1.6}_{-1.0}\,\text{deg}$ at $\sigma_I = 12.3\%$, $\overline{P} = 4.28 \pm 0.20\%$) and noted qualitatively that this conflicts with standard Lense–Thirring precession. **What is new:** We convert this qualitative discrepancy into model-independent quantitative bounds incorporating the 5-bin attenuation factor $\operatorname{sinc}(1/5) = 0.9355$, nonlinear all-orders convexity ($A_{\text{PD},5} = 0.7110\%$ at $p_p=0$), and full-domain $\beta \in [2^\circ, 82^\circ]$ Parseval all-harmonics constraints ($A_{\text{pol,tot},5} \ge 0.519\%\text{--}0.657\%$), showing $4.0\sigma\text{--}31.6\sigma$ exclusion for $p_s \le 0$ at $i = 38^\circ\text{--}48^\circ$ and $\Delta\chi^2 = 6.16$ ($2.48\sigma$ on PD alone) even at $q_{s,\max} = 100\%$.
- **Chatterjee & Bhattacharya (2026, arXiv:2610.28938)** proposed via GRMC simulations that a steady, bright polarized outer disc dilutes polarization modulation from a precessing inner flow to match Swift J1727.8–1613. **What is new:** Theorems 1, 2, and 4 prove that a *steady* (unmodulated) outer disc cannot evade the $\mathcal{B}_{\text{GR}}\,\overline{P}\,a_I$ floor regardless of its brightness or polarization; evasion via reflection requires *in-phase co-modulated* outer-disc reflection ($|\psi_r| \le 24.6^\circ\text{--}25.4^\circ$, $\alpha_r \ge 12.2\%\text{--}12.5\%$ at $p_r = 20\%$) paired with a nearly unpolarized precessing corona ($p_p \ll \overline{P}$).
- **Vincentelli et al. (2026, arXiv:2605.27510)** established a linear jet-inclination correlation for Type-C QPO rms and required $\beta \gtrsim 10^\circ\text{--}15^\circ$ in a precessing hot flow. **What is new:** Theorem 3 directly confronts $\beta = 10^\circ\text{--}15^\circ$ against Swift J1727.8–1613's IXPE data, proving that a $\tau=1$ Compton slab is flux-infeasible at $\beta = 10^\circ$ ($i \le 48^\circ$) and forces $f_p = 0.973$ at $i=48^\circ, \beta=15^\circ$, making stationary-background polarization dilution mathematically impossible ($p_{s,\text{req}} = 158.8\% > 100\%$) and forcing $A_{\text{PA},5} = 19.3^\circ$ for $p_s = 0$.
- **Mastichiadis (2026, arXiv:2604.22643) & Bellavita et al. (2022, arXiv:2206.13609)** modeled Type-C QPOs via intrinsic radiative feedback / variable Comptonization without precession. **What is new:** Theorem 4 quantitatively links the precession and intrinsic paradigms by proving that if the corona carries the observed polarization ($p_p \ge \overline{P}$), non-precessing intrinsic modulation must account for $\eta_{\text{int}} \ge 80.4\%\text{--}93.0\%$ ($\ge 58.1\%\text{--}84.9\%$ at $+1\sigma$ PA; $\ge 58.4\%$ even for arbitrary $100\%$-polarized stationary backgrounds) of Swift J1727.8–1613's 2–8 keV QPO flux amplitude, and predicts clean falsifiable modulation floors ($A_{\text{pol}} \ge 0.93\%\text{--}2.88\%$) for future phase-resolved polarimetry of IGR J17091–3624 (Ewing et al. 2025).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-046 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
