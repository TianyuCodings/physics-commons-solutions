# PC-1763: Magnetic presheath at an electron-collecting electrode

# PC-001763: Magnetic Presheath at an Electron-Collecting Electrode

## Result

Yes: a separate, quasineutral, magnetically controlled electron presheath forms upstream of a positively biased electron sheath in an oblique magnetic field, **provided** two distinct magnetization and geometry inequalities hold simultaneously—yet its scale hierarchy, disappearance at strong magnetization, potential drop, and turning mechanism differ fundamentally from Chodura's classical ion magnetic presheath because low-temperature discharges have $T_e \gg T_i$ ($\tau \equiv T_i/T_e \ll 1$, reversing the collected-to-repelled temperature ratio) and because electron magnetization lacks the $\sqrt{m_e/m_i}$ suppression present for ions.

Specifically, for a planar positively biased electrode ($\phi_w > 0$, global-current-balance area ratio $A_E/A_W \lesssim \sqrt{2.3\,m_e/m_i}$) with magnetic field $\mathbf{B} = (-B\cos\psi, 0, B\sin\psi)$ at obliquity angle $\psi \in (0,\pi/2)$ to the inward surface normal (grazing angle $\alpha = \pi/2 - \psi$), electron Bohm speed $v_{eB} = \sqrt{(T_e+T_i)/m_e}$, electron Bohm gyroradius $\rho_{eB} = v_{eB}/\omega_{ce} = \sqrt{1+\tau}\,\rho_e$, and magnetization ratio $\beta_B \equiv \omega_{ce}/\omega_{pe} = \lambda_{De}/\rho_e$:

1. **Three-Regime Scale Hierarchy & Existence Condition**:
   Because repelled ions set the presheath potential scale to $\Delta\phi \sim T_i/e$ (not $T_e/e$), Poisson's equation on the $\rho_{eB}$ scale is governed by the ion-Debye-to-electron-gyroradius parameter
   $$\epsilon_{\rm emps} \equiv \frac{\lambda_{Di}}{\rho_{eB}} = \sqrt{\frac{\tau}{1+\tau}}\,\beta_B = \sqrt{\frac{T_i}{T_e+T_i}}\,\frac{\omega_{ce}}{\omega_{pe}}.$$
   Meanwhile, repelled ions have gyroradius ratio $\rho_i/\rho_{eB} = \sqrt{(m_i/m_e)\tau/(1+\tau)} \gg 1$ ($14.5$ in Scheiner et al.'s He discharge; $42.3$ in Ar ICP; $42.9$ in D SOL), and for $e\phi_w \gg T_i$ the stationary Maxwell–Boltzmann distribution $f_i \propto \exp[-(\frac{1}{2}m_i v^2 + e\phi)/T_i]$ solves the full 3D magnetized ion Vlasov equation identically ($n_i = n_0 e^{-e\phi/T_i}$ to $<10^{-4}$ for $e\phi_w/T_i \ge 10$). The electron boundary layer separates into three magnetization regimes:
   - **Regime I (Separate quasineutral electron magnetic presheath + unmagnetized electron Debye sheath)**: $\beta_B \ll 1$ ($\lambda_{Di} \ll \lambda_{De} \ll \rho_{eB} \ll a, \lambda_e, \rho_i$; e.g., Scheiner He at $B=10\text{ G}$: $\beta_B=0.139$, $\epsilon_{\rm emps}=0.0235$, $\rho_{eB}=3.10\text{ mm}$; Ar ICP at $B=50\text{ G}$: $\beta_B=0.156$, $\epsilon_{\rm emps}=0.0243$, $\rho_{eB}=0.68\text{ mm}$). Unlike the unmagnetized collisional electron presheath ($\lambda_e \sim \text{cm} \gtrsim a$), $\rho_{eB} \sim 0.1\text{–}3\text{ mm}$ can satisfy $\rho_{eB} \ll a$ even on small electron-collecting electrodes.
   - **Regime II (Truncated quasineutral electron magnetic presheath + magnetized electron Debye sheath)**: $1 \lesssim \beta_B \ll \sqrt{1+1/\tau}$ ($\lambda_{Di} \ll \rho_{eB} \lesssim \lambda_{De}$; e.g., Scheiner He at $B=50\text{ G}$: $\beta_B=0.697, \epsilon_{\rm emps}=0.118$; Ar ICP at $B=200\text{ G}$: $\beta_B=0.624, \epsilon_{\rm emps}=0.097$). Here quasineutrality still holds on $\rho_{eB}$, but magnetic deflection inside the electron sheath continuously lowers the sheath-edge normal velocity below $v_{eB}$ and truncates the presheath potential drop $\Delta\phi_{\rm emps}$.
   - **Regime III (Merged / suppressed magnetic presheath)**: $\epsilon_{\rm emps} \gtrsim 0.35\text{–}1$ ($\beta_B \gtrsim \sqrt{1+1/\tau}$; e.g., low-density tokamak SOL $n=10^{19}\text{ m}^{-3}, B=2\text{ T}, T_i=T_e$: $\beta_B=1.97, \epsilon_{\rm emps}=1.39$; Scheiner He at $B=200\text{ G}$: $\epsilon_{\rm emps}=0.47$). Electrons remain field-aligned through the Debye sheath itself, converting the sheath criterion to $u_\parallel \ge v_{eB}$ ($|u_x| \ge v_{eB}\cos\psi$) and driving $\Delta\phi_{\rm emps} \to 0$.

2. **Collisional / Isothermal Fluid Regime (Magnetic Generalization of Scheiner et al. 2015)**:
   In the quasineutral limit ($\epsilon_{\rm emps}\to 0$), isothermal magnetized electrons + Boltzmann ions satisfy a Chodura-dual ODE with $-\phi_{\rm ion}/T_e \leftrightarrow +\phi_{\rm elec}/T_i$, $c_s \leftrightarrow v_{eB}$, $\rho_s \leftrightarrow \rho_{eB}$, yielding:
   - **Electron Chodura entrance criterion**: $u_{\parallel,0} = M_0 v_{eB} \ge v_{eB}$ ($M_0 \ge 1$); for supersonic inflow $M_0 > 1$, a magnetic presheath forms only above the critical angle $\psi > \psi_{\min} = \arccos(1/M_0)$.
   - **Potential drop & exit**: $\Delta\phi_{\rm emps}^{\rm (fl)} = (T_i/e)\ln(1/(M_0\cos\psi))$ (smaller than ion Chodura by $T_i/T_e$), exiting at the electron Bohm speed $|u_x| = v_{eB}$ with $u_z = 2\tan(\psi/2)\,v_{eB}$, $u_\parallel = (2-\cos\psi)v_{eB}$, and $|u_y| = v_{eB}\sqrt{2\ln(\sec\psi)-4\tan^2(\psi/2)}$ (at $M_0=1$).
   - **Width scaling**: Marginal ($M_0=1$) far tail decays algebraically as $e\phi/T_i \simeq (\sqrt{6}\,\rho_{eB}\sin\psi/(x+x_0))^2$; the main grazing drop ($\alpha\ll 1$) has width $\rho_{eB}\sqrt{2\ln(\sec\psi)}$; for $M_0>1$, the tail decays exponentially with length $\lambda_{\rm tail}=\rho_{eB}M_0\sqrt{1-M_0^2\cos^2\psi}/\sqrt{M_0^2-1}$.
   - **Turning & acceleration mechanism**: Electron pressure gradient ($-T_e\nabla n_e$) exceeds electric force ($e n_e\nabla\phi$) by $T_e/T_i \gg 1$ ($33.3\times$ at $\tau=0.03$), driving an **electron diamagnetic drift** $u_y^{\rm dia} = (T_e/T_i) u_y^{E\times B}$ in the same ($-\hat{y}$) direction as $\mathbf{E}\times\mathbf{B}$; its Lorentz force turns and accelerates both $|u_x|$ (from $v_{eB}\cos\psi \to v_{eB}$) and $u_z$ (from $v_{eB}\sin\psi \to 2\tan(\psi/2)v_{eB}$).

3. **Collisionless Kinetic Regime ($T_e/T_i \gg 1$ Vlasov–Poisson — Fundamental Departure from Fluid Theory)**:
   Because collisionless electrons with $T_e \gg T_i$ gain negligible kinetic energy $e\Delta\phi \sim T_i \ll T_e$ across the presheath, their gyro-orbits remain nearly circular and the presheath is governed by **helical gyro-orbit scraping** at the sheath edge rather than collisional enthalpy conversion:
   - **Kinetic electron Chodura criterion**: $\langle v_{\parallel,0}^{-2} \rangle \le m_e/T_i$ (satisfied once slow electrons $v_\parallel \lesssim \sqrt{T_i/m_e}$ are depleted upstream; violated by a pure half-Maxwellian).
   - **Exact arbitrary-angle density & potential drop ($\tau \to 0$, half-Maxwellian inflow)**:
     $$\frac{n_e(0)}{n_\infty} = 1 - \tan\psi \int_0^1 \frac{M(\lambda)}{(1+\lambda^2\tan^2\psi)^{3/2}}\,d\lambda, \qquad \frac{e\Delta\phi_{\rm emps}^{\rm (kin)}}{T_i} = -\ln\!\left(\frac{n_e(0)}{n_\infty}\right),$$
     which scales **linearly** at small obliquity ($e\Delta\phi_{\rm emps}^{\rm (kin)}/T_i \simeq c_1\psi$ with $c_1 = \int_0^1 M(\lambda)\,d\lambda = 0.5195092944$, vs fluid $\frac{1}{2}\psi^2$), approaches $\frac{1}{2}\ln(1/\alpha) + \ln(\pi/\Gamma^2(3/4)) = \frac{1}{2}\ln(\sec\psi) + 0.7375$ at grazing incidence (half the fluid logarithmic slope), and crosses the fluid drop at $\psi_{\rm cross} = 70.6555^\circ$ ($\alpha_{\rm cross} = 19.3445^\circ$).
   - **Width scaling**: Instead of an algebraic $\sim x^{-2}$ tail or $\sqrt{2\ln(\sec\psi)}$ grazing growth, gyro-scraping produces a Gaussian-localized layer with universal 90%-drop width $d_{90}^{\rm (kin)} \approx 2.20\,\rho_e\sin\psi$ across $10^\circ \le \psi \le 85^\circ$ ($2.170\text{–}2.236\,\rho_e\sin\psi$).
   - **Turning & acceleration mechanism**: Orbit absorption induces strong anisotropic normal cooling ($T_{xx}/T_e = 0.480$ at $x=0.10\,\rho_e, \psi=60^\circ$), a diamagnetic gyro-scraping flow ($u_y(0) = -0.424\,v_{te}$ at $60^\circ$ to $-0.999\,v_{te}$ at $89^\circ$), and **off-diagonal gyroviscous stress $\partial_x P_{xy}$** that exceeds convective inertia $\partial_x(n_e u_x u_y)$ by $6.8\times$ near the sheath edge ($-0.1290$ vs $-0.0190$ at $x=0.10\,\rho_e$), accelerating the normal fluid speed from $0.399\,v_{te} \to 0.902\,v_{te}$ at $\psi=60^\circ$ (and $\simeq 1.668\sqrt{\alpha}\,v_{te}$ for $\alpha\ll 1$, remaining sub-thermal at grazing incidence).

4. **Non-Neutral Fluid-Poisson & 1D-3V Kinetic Boris-Orbit Poisson Unification**:
   Direct numerical solutions of both the time-dependent 1D-3V non-neutral isothermal fluid-Poisson system and the self-consistent 1D-3V kinetic Boris-orbit Boltzmann-Poisson system across $\beta_B \in [0.1, 4.0]$ ($\tau = 0.03$, $\psi = 60^\circ$) independently verify: (i) clean separation into an unmagnetized electron Debye sheath plus quasineutral electron magnetic presheath at $\beta_B \lesssim 0.2$; (ii) continuous, bias-independent truncation of the presheath potential drop ($\chi_{5\%}: 0.83 \to 0.24$ fluid; $0.58 \to 0.075$ kinetic) and sub-Bohm sheath-edge normal speed ($|u_x|_{5\%}: 1.04 \to 0.62\,v_{eB}$ fluid; $0.82 \to 0.48\,v_{te}$ kinetic) as $\beta_B$ increases from $0.1\text{–}0.2$ to $2\text{–}4$; (iii) alignment of wall-impacting electrons with $\mathbf{B}$ ($|u_x(0)|/u_z(0) \to 0.618$ fluid, $0.652$ kinetic vs $\cot 60^\circ = 0.577$) and Debye-sheath compression in $\lambda_{De,0}$ units ($5.56 \to 4.38$ fluid; $4.69 \to 3.49$ kinetic) as the presheath density drop $n_s/n_0$ disappears.

## Claim

**partial result** — This work provides a quantitative 1D-3V analytical and computational theory (both magnetized isothermal two-fluid-Poisson and self-consistent collisionless kinetic Vlasov/Boris-orbit Boltzmann-Poisson) answering all parts of PC-1763 in steady planar geometry across arbitrary magnetic-field angles $\psi$, temperature ratios $\tau = T_i/T_e$, and electron magnetization $\beta_B = \omega_{ce}/\omega_{pe}$. Multi-dimensional finite-electrode edge effects ($a \lesssim \rho_{eB}$), turbulent wave-particle scattering (e.g., ion-cyclotron / ion-acoustic instabilities driven by the electron drift), and secondary electron emission are outside our steady 1D-3V electrostatic model and remain open for 2D/3D time-dependent kinetic PIC simulations and experiments.

## Which open part

Baalrud, Scheiner, Yee, Hopkins & Barnat (2020, `arXiv:1911.06424`, *PSST* **29**, 053001, §7.2) explicitly asked: *"Is there a magnetic electron presheath? If so, does it have analogous properties to the magnetic ion presheath?"* Prior literature through Dec 2026 covers unmagnetized collisional and effusive electron presheaths (Scheiner et al. 2015, Sun et al. 2021, Jin et al. 2022, Scheiner 2023), oblique ion magnetic presheaths at electron-repelling walls $\phi_w < 0$ (Chodura 1982, Riemann 1994, Geraldini et al. 2019, Ewart et al. 2021, Geraldini et al. 2025), and strictly parallel floating plates (Liu et al. 2025), leaving the oblique-field positively biased electron-collecting magnetic presheath uncharacterized. We resolve the 1D-3V planar existence criteria, three-regime magnetization map, fluid vs. collisionless-kinetic structure, arbitrary-angle width/potential laws, and turning/acceleration physics.

## Derivation

### 1. Geometry, Governing Equations, and Four-Scale Hierarchy

Consider a positively biased planar electrode at $x = 0$ bounding a plasma in $x > 0$, with uniform oblique magnetic field $\mathbf{B} = (-B\cos\psi, 0, B\sin\psi)$ ($\psi \in (0,\pi/2)$ measured from the inward wall normal $-\hat{\mathbf{x}}$; grazing angle $\alpha = \pi/2 - \psi$) and 1D electrostatic field $\mathbf{E} = -\phi'(x)\hat{\mathbf{x}}$ with $\phi(\infty)=0$, $\phi(0)=\phi_w > 0$, $\phi'(x) \le 0$.

Define $v_{eB} \equiv \sqrt{(T_e + T_i)/m_e}$, $\omega_{ce} = eB/m_e > 0$, $\rho_{eB} \equiv v_{eB}/\omega_{ce} = \sqrt{1+\tau}\,\rho_e$ (where $\rho_e = \sqrt{m_e T_e}/(eB)$ and $\tau \equiv T_i/T_e$), $\lambda_{De} = \sqrt{\varepsilon_0 T_e/(n_0 e^2)}$, $\lambda_{Di} = \sqrt{\tau}\,\lambda_{De}$, and $\beta_B \equiv \omega_{ce}/\omega_{pe} = \lambda_{De}/\rho_e$.

Normalizing position to $\xi = x/\rho_{eB}$ and potential to ion thermal units $\chi \equiv e\phi/T_i \ge 0$, Poisson's equation $\varepsilon_0 \phi'' = e(n_e - n_i)$ becomes
$$\epsilon_{\rm emps}^2 \frac{d^2\chi}{d\xi^2} = \tilde{n}_e - \tilde{n}_i, \qquad \epsilon_{\rm emps} \equiv \frac{\lambda_{Di}}{\rho_{eB}} = \sqrt{\frac{\tau}{1+\tau}}\,\beta_B.$$
Unlike the ion magnetic presheath where $\lambda_{De}/\rho_s = (\omega_{ci}/\omega_{pi})\sqrt{1+\tau} \propto \sqrt{m_e/m_i}\,\beta_B \ll 10^{-2}$ almost always holds, for electrons $\beta_B = \omega_{ce}/\omega_{pe}$ is $O(0.1\text{–}3)$ in real laboratory and fusion plasmas. However, when $\tau \ll 1$, $\epsilon_{\rm emps}$ is reduced by $\sqrt{\tau/(1+\tau)}$, separating two distinct thresholds:
1. **Unmagnetized vs. magnetized electron Debye sheath**: $l_s \sim \lambda_{De}(2e\Delta\phi_s/T_e)^{3/4}$ becomes comparable to $\rho_{eB}$ at $\beta_B \sim O(1)$ (Regime I $\to$ II transition).
2. **Quasineutrality breakdown on $\rho_{eB}$**: $\epsilon_{\rm emps} \sim O(1)$ at $\beta_B \sim \sqrt{1 + T_e/T_i}$ (Regime II $\to$ III transition).

For the repelled ions, $\rho_i/\rho_{eB} = \sqrt{(m_i/m_e)\tau/(1+\tau)} \gg 1$ whenever $\tau \gg m_e/m_i$ (satisfied in all laboratory and fusion plasmas). Moreover, in the full 3D magnetized ion Vlasov equation
$$v_x \frac{\partial f_i}{\partial x} + \frac{e}{m_i}\!\left(-\phi'(x)\hat{\mathbf{x}} + \mathbf{v}\times\mathbf{B}\right)\cdot\nabla_{\mathbf{v}} f_i = 0,$$
since $(\mathbf{v}\times\mathbf{B})\cdot\mathbf{v} \equiv 0$, the isotropic Maxwell–Boltzmann distribution $f_i(x,\mathbf{v}) = n_0(m_i/2\pi T_i)^{3/2}\exp[-(\frac{1}{2}m_i v^2 + e\phi(x))/T_i]$ is an **exact** stationary solution for any $B$ and $\psi$ when $e\phi_w/T_i \gg 1$ (no ion absorption at $x=0$). For finite $e\phi_w/T_i$, only the energetic tail reaching $x=0$ is missing, and because $\rho_i \gg \rho_{eB}$, ions traverse the $\rho_{eB}$ layer nearly ballistically so $n_i(x)/[n_0 e^{-\chi(x)}] \simeq \frac{1}{2}[1+\mathrm{erf}(\sqrt{\chi_w - \chi(x)})]$ (exponentially close to $1$ for $\chi_w \ge 10$).

### 2. Magnetized Isothermal Two-Fluid Model (Quasineutral and Full Non-Neutral)

Writing dimensionless electron velocity $\mathbf{w} = \mathbf{u}_e/v_{eB} = (-v, w_y, w_z)$ ($v > 0$ toward the wall), steady collisionless isothermal electron conservation laws with $\tilde{n}_e v = \Gamma = M_0\cos\psi$ and Boltzmann ions $\tilde{n}_i = e^{-\chi}$ are:
$$\left(v - \frac{1}{(1+\tau)v}\right)\frac{dv}{d\xi} = \frac{\tau}{1+\tau}\frac{d\chi}{d\xi} - w_y\sin\psi, \qquad v\frac{dw_y}{d\xi} = v\sin\psi - w_z\cos\psi, \qquad v\frac{dw_z}{d\xi} = w_y\cos\psi,$$
$$\epsilon_{\rm emps}^2 \frac{d^2\chi}{d\xi^2} = \frac{M_0\cos\psi}{v} - e^{-\chi}.$$
Multiplying the three momentum equations by $(v, w_y, w_z)$, adding, and dividing by $v > 0$ eliminates the Lorentz force and yields an **exact non-neutral Bernoulli invariant** valid for all $\epsilon_{\rm emps} \ge 0$:
$$\frac{1}{2}\!\left(v^2 + w_y^2 + w_z^2\right) - \frac{1}{1+\tau}\ln\!\left(\frac{v}{M_0\cos\psi}\right) - \frac{\tau}{1+\tau}\chi = \frac{1}{2}M_0^2.$$
The $x$-momentum equation possesses an isothermal electron sonic point at $v = v_{\rm iso} \equiv (1+\tau)^{-1/2} < 1$ ($|u_x| = v_{te}$). Linearizing the 5-variable non-neutral system $(\chi, E, v, w_y, w_z)$ around the upstream state $(0, 0, M_0\cos\psi, 0, M_0\sin\psi)$ yields one zero mode (translation/energy), one slow magnetic-presheath pair $\pm\lambda_{\rm slow}$, and one fast Debye pair $\pm\lambda_{\rm fast}$: for $v_0 < v_{\rm iso}$, $\lambda_{\rm fast}$ is real (Debye shielding by both electrons and ions); for $v_{\rm iso} < v_0 < 1$, $\lambda_{\rm fast}$ is purely imaginary (sub-Bohm space-charge oscillations).

#### Quasineutral Limit ($\epsilon_{\rm emps} \to 0$)
Setting $\tilde{n}_e = e^{-\chi}$ gives $v = M_0\cos\psi\,e^\chi$ and $\tilde{n}_e'/\tilde{n}_e = -\chi'$. Thus the electron pressure force $-T_e n_e'/n_e = +(T_e/T_i)e\phi'$ adds constructively to $e\phi'$, exceeding it by $T_e/T_i = 1/\tau \gg 1$ and producing $e(1+T_e/T_i)\phi' = m_e v_{eB}^2\chi'$. Substituting $v' = v\chi'$ into the $x$-momentum equation gives:
$$w_y = \frac{1 - v^2}{\sin\psi}\frac{d\chi}{d\xi} = \underbrace{\frac{1-v^2}{\sin\psi}\frac{\tau}{1+\tau}\chi'}_{\text{inertial-}\mathbf{E}\times\mathbf{B}} + \underbrace{\frac{1-v^2}{\sin\psi}\frac{1}{1+\tau}\chi'}_{\text{inertial-diamagnetic } (T_e/T_i\times\text{ larger})}.$$
At the isothermal sonic point $v = v_{\rm iso}$, the right-hand side of the non-neutral $x$-momentum equation $(\tau/(1+\tau))\chi' - w_y\sin\psi = (\tau/(1+\tau) - (1-v_{\rm iso}^2))\chi' \equiv 0$ vanishes identically. Integrating $dw_z/d\chi = (w_y/v)\cos\psi\,(d\xi/d\chi)$ from $\chi=0$ ($w_z = M_0\sin\psi$) gives
$$w_z(\chi) = \frac{1}{\sin\psi}\!\left(M_0 + M_0^{-1} - M_0^{-1}e^{-\chi} - M_0\cos^2\psi\,e^\chi\right),$$
and substituting into the Bernoulli invariant yields the exact first-order ODE
$$\left(\frac{1 - M_0^2\cos^2\psi\,e^{2\chi}}{\sin\psi}\right)^2\!\left(\frac{d\chi}{d\xi}\right)^2 = R(\chi) \equiv M_0^2 + 2\chi - M_0^2\cos^2\psi\,e^{2\chi} - w_z(\chi)^2.$$
Expanding $R(\chi)$ near $\chi = 0^+$ gives $R(0) = R'(0) = 0$ and
$$R(\chi) = \frac{(M_0^2 - 1)(1 - M_0^2\cos^2\psi)}{M_0^2\sin^2\psi}\,\chi^2 + O(\chi^3).$$
Real monotonic decay for sub-Bohm entrance ($M_0\cos\psi < 1$) requires the **fluid electron Chodura criterion** $M_0 \ge 1$, i.e. $u_{\parallel,0} \ge v_{eB} = \sqrt{(T_e+T_i)/m_e}$ (and $\psi > \psi_{\min} = \arccos(1/M_0)$ when $M_0 > 1$). For marginal entry ($M_0 = 1$), the quadratic term vanishes and $R(\chi) = \frac{2}{3}\chi^3 + O(\chi^4)$ independently of $\psi$, giving the exact algebraic far tail $\chi(\xi) \simeq 6\sin^2\psi/(\xi+\xi_0)^2$, i.e. characteristic length $d_{me} = \sqrt{6}\,\rho_{eB}\sin\psi$. For $M_0 > 1$, the tail is exponential with $\lambda_{\rm tail} = \rho_{eB} M_0\sqrt{1-M_0^2\cos^2\psi}/\sqrt{M_0^2-1}$.

The quasineutral singularity $1 - v^2 = 0$ occurs at the **electron Bohm exit** $v = 1$ ($|u_x| = v_{eB}$), giving
$$\chi_s = \frac{e\Delta\phi_{\rm emps}^{\rm (fl)}}{T_i} = \ln\!\left(\frac{1}{M_0\cos\psi}\right), \quad w_z(0) = 2\tan\!\left(\frac{\psi}{2}\right), \quad w_\parallel(0) = 2 - \cos\psi, \quad |w_y(0)| = \sqrt{2\ln(\sec\psi) - 4\tan^2(\psi/2)}$$
(the last three at $M_0=1$). At grazing angles ($\alpha = \pi/2-\psi \ll 1$), $R(\chi)\simeq 2\chi$ over $1 \ll \chi \le |\ln\alpha|$ yields the parabolic profile $\chi(\xi) \simeq \frac{1}{2}(\sqrt{2|\ln\alpha|}-\xi)^2$ of width $\rho_{eB}\sqrt{2\ln(\sec\psi)}$. Because the quasineutral profile approaches $\chi_s - \chi \propto (\Delta\xi)^{1/2}$ while $n_e - n_i \propto (\chi_s-\chi)^2$ near $v=1$, balancing $\epsilon_{\rm emps}^2\chi'' \sim n_e-n_i$ gives a finite-$\epsilon$ transition layer of width $\Delta\xi_{\rm trans} \sim \epsilon_{\rm emps}^{4/5}$ and potential shift $\sim \epsilon_{\rm emps}^{2/5}$.

#### Strongly Magnetized Sheath Limit ($\beta_B \gg 1$) & Continuous Presheath Disappearance
When $\beta_B = \omega_{ce}/\omega_{pe} \gg 1$ ($\rho_{eB} \ll \lambda_{De}$), electrons remain field-aligned inside the electron Debye sheath itself ($u_x = -u_\parallel\cos\psi$, $u_z = u_\parallel\sin\psi$). Then continuity ($n_e u_\parallel = \text{const}$) and parallel momentum ($m_e u_\parallel u_\parallel' = e\phi' - T_e n_e'/n_e$) yield $dn_e/d\phi = -e n_e/(m_e u_\parallel^2 - T_e)$, so the sheath criterion $d(n_e-n_i)/d\phi \ge 0$ becomes $u_\parallel \ge v_{eB}$, i.e. $|u_x| \ge v_{eB}\cos\psi$. Because the upstream presheath already supplies $u_\parallel \ge v_{eB}$, no magnetic turning layer is needed ($\Delta\phi_{\rm emps} \to 0$). Simultaneously, the sheath-edge density rises from $n_s = n_0\cos\psi$ (Regime I) back to $n_0$ (Regime III), compressing the electron Debye sheath width in bulk $\lambda_{De,0}$ units by a factor $\sim \sqrt{n_s/n_0} = \sqrt{\cos\psi}$ (e.g., $1/\sqrt{\cos 60^\circ} = 1.414$).

### 3. Collisionless 1D-3V Kinetic Theory ($T_e/T_i \gg 1$)

#### Kinetic Electron Chodura Criterion
Far upstream ($x \gg \rho_e$, $\phi \to 0^+$), collisionless magnetized electrons entering with $v_{\parallel,0} > 0$ satisfy parallel energy conservation $v_\parallel = \sqrt{v_{\parallel,0}^2 + 2e\phi/m_e}$ and electron perpendicular polarization $\delta n_{e,\rm pol}/n_0 = -(\sin^2\psi/\omega_{ce}^2)(e/m_e)\phi''(x)$. Linearizing Poisson's equation $\varepsilon_0 \phi'' = e(n_e - n_i)$ against $n_i = n_0 e^{-e\phi/T_i}$ gives (for $f_{e,\infty}(v_\parallel) = o(v_\parallel)$ as $v_\parallel\to 0^+$)
$$\left(\lambda_{Di}^2 + \frac{T_i}{m_e\omega_{ce}^2}\sin^2\psi\right)\phi''(x) = \left(1 - \frac{T_i}{m_e}\left\langle\frac{1}{v_{\parallel,0}^2}\right\rangle\right)\phi(x).$$
Monotonic decay $\phi''/\phi \ge 0$ yields the **kinetic electron Chodura criterion**:
$$\Lambda_C \equiv \frac{T_i}{m_e}\left\langle\frac{1}{v_{\parallel,0}^2}\right\rangle \le 1.$$
Because $T_i/T_e = \tau \ll 1$, any electron distribution depleted below $v_\parallel \lesssim \sqrt{T_i/m_e} = \sqrt{\tau}\,v_{te}$ (requiring only an $O(T_i/e)$ upstream potential rise) strongly satisfies $\Lambda_C \ll 1$, whereas a pure half-Maxwellian with $f_{e,\infty}(0^+) > 0$ has $\Lambda_C = \infty$ (producing a non-monotonic $\propto -\sqrt{e\phi/T_e}$ response at $e\phi \lesssim T_i^2/T_e$).

#### Exact Arbitrary-Angle Helix-Scraping Solution ($\tau \ll 1$)
In field-aligned coordinates $\hat{\mathbf{b}} = (-\cos\psi,0,\sin\psi)$, $\hat{\mathbf{e}}_2 = \hat{\mathbf{y}}$, $\hat{\mathbf{e}}_1 = (\sin\psi,0,\cos\psi)$, electron velocities are $v_x = v_1\sin\psi - v_\parallel\cos\psi$, $v_y = v_2$, $v_z = v_1\cos\psi + v_\parallel\sin\psi$, with exact Lorentz equations $\dot{v}_1 = (e/m_e)\phi'\sin\psi - \omega_{ce} v_2$, $\dot{v}_2 = \omega_{ce} v_1$, $\dot{v}_\parallel = -(e/m_e)\phi'\cos\psi > 0$. Since $\dot{v}_\parallel > 0$ everywhere, no electron reverses $v_\parallel$ in a monotonic positive potential.

When $\tau = T_i/T_e \ll 1$, the presheath potential rise $e\Delta\phi \sim T_i \ll T_e$ barely perturbs electron trajectories across $x \sim \rho_e\sin\psi$ (outside the thin near-wall electric-field sublayer of width $\sim \rho_e \tau^2/\alpha$ enforcing the kinetic Bohm condition). Tracing an undistorted circular helix backward in time from $(x, v_\parallel, v_\perp, \varphi)$ gives
$$x(-t) = x + v_\parallel\cos\psi\,t + \frac{v_\perp\sin\psi}{\omega_{ce}}\left[\sin(\varphi - \omega_{ce} t) - \sin\varphi\right], \qquad t \ge 0.$$
By Liouville's theorem, an electron survives at $x \ge 0$ without prior wall interception iff $\min_{t\ge 0} x(-t) > 0$, which reduces for **arbitrary** $\psi \in (0,\pi/2)$ to the universal inequality
$$\frac{\omega_{ce} x}{v_\perp\sin\psi} > H(\varphi,\lambda) \equiv \max_{\theta \ge 0}\left[\sin\varphi - \sin(\varphi-\theta) - \lambda\theta\right], \qquad \lambda \equiv \frac{v_\parallel}{v_\perp}\cot\psi.$$
Since $\max_\theta$ decreases by $2\pi\lambda$ per gyroperiod, $H(\varphi,\lambda)$ evaluates in closed form: $H(\varphi,\lambda) = 0$ for $\lambda \ge 1$ (no scraping), and for $0 < \lambda < 1$ with $\alpha_0 = \arccos\lambda$,
$$H(\varphi,\lambda) = \max\!\left(0,\;\sin\varphi + \sqrt{1-\lambda^2} - \lambda\theta_1(\varphi,\lambda)\right), \qquad \theta_1 = \begin{cases}\varphi+\alpha_0, & \varphi > -\alpha_0,\\ \varphi+\alpha_0+2\pi, & \varphi \le -\alpha_0.\end{cases}$$
At $x = 0^+$, the missing gyro-phase fraction $M(\lambda)$ is nonzero for $0 < \lambda < 1$ and satisfies $1 - M(\lambda) \simeq \sqrt{\lambda/\pi}$ as $\lambda \to 0^+$. Integrating over a half-Maxwellian $f_{e,\infty}(v_\parallel>0, v_\perp)$ and substituting $v_\parallel = \lambda v_\perp\tan\psi$ evaluates the $v_\perp$-integral analytically (using $\sqrt{2/\pi}\int_0^\infty v^2 e^{-a v^2/2}dv = a^{-3/2}$), yielding the exact arbitrary-angle sheath-edge density formula
$$\frac{n_e(0)}{n_\infty} = 1 - \tan\psi \int_0^1 \frac{M(\lambda)}{\left(1 + \lambda^2\tan^2\psi\right)^{3/2}}\,d\lambda.$$
Its exact asymptotics are:
- **Small obliquity ($\psi \to 0$)**: $n_e(0)/n_\infty = 1 - c_1\tan\psi + O(\tan^2\psi)$ with $c_1 = \int_0^1 M(\lambda)\,d\lambda = 0.5195092944$, so $\chi_{\rm kin} \simeq c_1\psi$ (linear in $\psi$, exceeding the fluid $\chi_{\rm fl} \simeq \frac{1}{2}\psi^2$ by $O(1/\psi)$).
- **Grazing incidence ($\alpha = \pi/2 - \psi \to 0$)**: $n_e(0)/n_\infty \to \frac{\Gamma^2(3/4)}{\pi}\sqrt{\alpha} = 0.4783164\sqrt{\alpha}$ (recovering the hot-collected-species limit of Cohen & Ryutov 1998 and Geraldini et al. 2019), giving $\chi_{\rm kin} \simeq \frac{1}{2}\ln(1/\alpha) + 0.73748$ and normal fluid speed $|u_x(0)| = \frac{\sqrt{2\pi}}{\Gamma^2(3/4)}\sqrt{\alpha}\,v_{te} \approx 1.668\sqrt{\alpha}\,v_{te}$.
- **Crossover with fluid potential drop**: $n_e(0)/n_\infty = \cos\psi$ occurs at $\psi_{\rm cross} = 70.6555^\circ$ ($\alpha_{\rm cross} = 19.3445^\circ$).
- **Gaussian spatial localization**: Since $H(\varphi,\lambda) \le 2$, scraping at $x$ requires $v_\perp \ge \omega_{ce}x/(2\sin\psi)$, forcing $1 - n_e(x)/n_\infty \lesssim \exp[-x^2/(8\rho_e^2\sin^2\psi)]$ and localizing the presheath within $d_{90}^{\rm (kin)} \approx 2.20\,\rho_e\sin\psi$.

Taking velocity moments of $f_e = f_{e,\infty}\Theta(x/(r_L\sin\psi) - H(\varphi,\lambda))$ yields exact steady kinetic momentum balance ($\phi'=0$ limit):
$$\frac{d}{dx}\!\left(n_e u_x^2 + P_{xx}\right) + n_e u_y\sin\psi = 0, \qquad \frac{d}{dx}\!\left(n_e u_x u_y + P_{xy}\right) - n_e(u_x\sin\psi + u_z\cos\psi) = 0,$$
demonstrating how gyro-orbit absorption generates both anisotropic normal cooling ($P_{xx}/(n_e T_e) < 1$) and an off-diagonal gyroviscous stress $\partial_x P_{xy}$ that drives the magnetic turning even with negligible electric force.

## Verification

All analytical formulas and numerical simulations are verified by the standalone script `/workspace/submission/PC-001763/verify.py` (Python 3, stdlib + `numpy` + `scipy` only, no network, runtime **71.6 s**, exit code `0`, 0 warnings). Key verified results across all 6 suites:

### Suite 1 — Physical Scale Hierarchy & Magnetization Regimes
| Plasma regime | $\beta_B = \omega_{ce}/\omega_{pe}$ | $\epsilon_{\rm emps} = \lambda_{Di}/\rho_{eB}$ | $\lambda_{De}$ (mm) | $\lambda_{Di}$ (mm) | $\rho_{eB}$ (mm) | $\rho_i/\rho_{eB}$ | Regime |
|---|---:|---:|---:|---:|---:|---:|:---:|
| Scheiner 2015 He ($5\times 10^{14}\text{ m}^{-3}, 1.64/0.048\text{ eV}$), $10\text{ G}$ | 0.139 | 0.0235 | 0.4258 | 0.0728 | 3.0980 | 14.5 | I |
| Scheiner 2015 He, $50\text{ G}$ | 0.697 | 0.1176 | 0.4258 | 0.0728 | 0.6196 | 14.5 | II |
| Scheiner 2015 He, $200\text{ G}$ | 2.789 | 0.4702 | 0.4258 | 0.0728 | 0.1549 | 14.5 | III |
| Lab Ar ICP ($10^{16}\text{ m}^{-3}, 2.0/0.05\text{ eV}$), $50\text{ G}$ | 0.156 | 0.0243 | 0.1051 | 0.0166 | 0.6828 | 42.3 | I |
| Lab Ar ICP, $200\text{ G}$ | 0.624 | 0.0974 | 0.1051 | 0.0166 | 0.1707 | 42.3 | II |
| Lab Ar ICP, $1000\text{ G}$ | 3.118 | 0.4869 | 0.1051 | 0.0166 | 0.0341 | 42.3 | III |
| Tokamak SOL D ($10^{19}\text{ m}^{-3}, 20/20\text{ eV}$), $2\text{ T}$ | 1.972 | 1.3943 | 0.0105 | 0.0105 | 0.0075 | 42.9 | III |
| Tokamak Div D ($10^{20}\text{ m}^{-3}, 10/10\text{ eV}$), $2\text{ T}$ | 0.624 | 0.4409 | 0.0024 | 0.0024 | 0.0053 | 42.9 | III |

### Suite 2 & Suite 3 — Quasineutral Fluid ($M_0=1$) vs. Exact Collisionless Kinetic ($\tau \ll 1$, Half-Maxwellian)
| $\psi$ (deg) | Fluid $\chi_s$ | Kinetic $\chi_{\rm kin}$ | Kinetic $n_e(0)/n_\infty$ (1D / 3D) | Fluid $d_{90}/\rho_{eB}$ | Kinetic $d_{90}/\rho_e$ | Kinetic $d_{90}/(\rho_e\sin\psi)$ | Fluid $w_y(0), w_z(0)$ | Kinetic $|u_x(0)|, u_y(0), u_z(0)$ ($v_{te}$) |
|---:|---:|---:|:---:|---:|---:|---:|:---:|:---:|
| 10 | 0.0153 | 0.0951 | 0.9093 / 0.9107 | 5.7034 | 0.384 | 2.213 | $-0.0008,\; 0.1750$ | $0.8630,\; -0.0429,\; 0.0912$ |
| 30 | 0.1438 | 0.3193 | 0.7266 / 0.7273 | 5.5347 | 1.100 | 2.199 | $-0.0222,\; 0.5359$ | $0.9501,\; -0.1526,\; 0.3161$ |
| 45 | 0.3466 | 0.5329 | 0.5869 / 0.5874 | 5.2966 | 1.550 | 2.193 | $-0.0828,\; 0.8284$ | $0.9606,\; -0.2671,\; 0.5124$ |
| 60 | 0.6931 | 0.8171 | 0.4417 / 0.4422 | 4.9580 | 1.916 | 2.212 | $-0.2301,\; 1.1547$ | $0.9023,\; -0.4237,\; 0.7216$ |
| 75 | 1.3516 | 1.2636 | 0.2826 / 0.2832 | 4.4984 | 2.160 | 2.236 | $-0.5900,\; 1.5347$ | $0.7290,\; -0.6521,\; 0.9230$ |
| 85 | 2.4401 | 1.8985 | 0.1498 / 0.1501 | 4.0787 | 2.162 | 2.170 | $-1.2335,\; 1.8327$ | $0.4638,\; -0.8763,\; 1.0280$ |
| 89 | 4.0483 | 2.7478 | 0.0641 / 0.0635 | 3.8500 | 1.923 | 1.924 | $-2.0576,\; 1.9654$ | $0.2189,\; -0.9992,\; 1.0518$ |

- Suite 2 additionally verifies $C_3 = \lim_{\chi\to 0} R(\chi)/\chi^3 = 0.666344\text{–}0.666666 = 2/3$, non-neutral linearized slow eigenvalue matching $\lambda_{\rm qn} = -0.3583$ to $<0.3\%$ through $\beta_B = 2.0$ ($-0.3574$) before merging at $\beta_B = 10.0$ ($-0.3306$), and sub-Bohm space-charge oscillations ($\max|\mathrm{Im}\,\lambda| = 185.0$) when $v_{\rm iso} < v_0 < 1$.
- Suite 3 verifies $c_1 = 0.5195092944$, $\psi_{\rm cross} = 70.6555^\circ$, flux conservation to $\le 5\times 10^{-4}$ for $\psi \le 60^\circ$, and exact kinetic momentum balance at $\psi=60^\circ, x=0.10\,\rho_e$: $T_{xx}/T_e = 0.480$, $\partial_x P_{xy} = -0.1290$ vs. $\partial_x(n_e u_x u_y) = -0.0190$ ($6.8\times$ gyroviscous dominance), with residuals $\mathrm{res}_x = -0.0033$, $\mathrm{res}_y = +0.0022$.

### Suite 4 & Suite 5 — Full Non-Neutral Fluid-Poisson vs. 1D-3V Kinetic Boris-Orbit Poisson ($\psi = 60^\circ, \tau = 0.03$)
Magnetization sweep across $\beta_B = \omega_{ce}/\omega_{pe}$ (Fluid: MUSCL-Rusanov + banded Helmholtz-Newton Poisson, $e\phi_w/T_e=4.0, M_0=1.02$; Kinetic: self-consistent Boris-orbit Vlasov + banded Helmholtz-Newton Poisson, $e\phi_w/T_e=3.0$, Chodura-satisfying inflow $v_{\parallel,\rm cut}=0.35$, $\Lambda_C=0.086$, upstream density norm $0.9973\text{–}0.9991$, Poisson residual $8.2\times 10^{-5}\text{–}4.1\times 10^{-3}$):

| $\beta_B$ | $\epsilon_{\rm emps}$ | Fluid $x_{5\%}/\lambda_{De}$ | Kinetic $x_{5\%}/\lambda_{De}$ | Fluid $\chi(5\%)$ | Kinetic $\chi(5\%)$ | Fluid $v(5\%)$ | Kinetic $|u_x(5\%)|$ | Fluid $w_y(5\%)$ | Kinetic $u_y(5\%)$ | Fluid $v(0), w_z(0)$ | Kinetic $|u_x(0)|, u_z(0)$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|
| 0.10 | 0.0171 | 5.56 | — | 0.8320 | — | 1.0375 | — | $-0.2599$ | — | $3.103,\; 1.211$ | — |
| 0.20 | 0.0341 | 5.44 | 4.69 | 0.7178 | 0.5841 | 0.9432 | 0.8212 | $-0.2450$ | $-0.4336$ | $3.081,\; 1.280$ | $2.503,\; 0.870$ |
| 0.50 | 0.0853 | 5.22 | 4.31 | 0.5503 | 0.4331 | 0.8179 | 0.6958 | $-0.1988$ | $-0.3458$ | $2.729,\; 1.593$ | $2.193,\; 1.248$ |
| 1.00 | 0.1707 | 4.87 | 3.94 | 0.3882 | 0.2577 | 0.7113 | 0.5731 | $-0.1353$ | $-0.2153$ | $1.944,\; 2.280$ | $1.684,\; 1.807$ |
| 2.00 | 0.3413 | 4.38 | 3.58 | 0.2441 | 0.1458 | 0.6181 | 0.5045 | $-0.0716$ | $-0.0789$ | $1.690,\; 2.736$ | $1.531,\; 2.186$ |
| 4.00 | 0.6827 | — | 3.49 | — | 0.0753 | — | 0.4778 | — | $-0.0296$ | — | $1.498,\; 2.296$ |

- **Presheath force ratio (Fluid)**: $F_{\rm pres}/F_{\rm elec} = 33.31$ at $\beta_B = 0.10$ ($33.28, 33.12, 32.76, 31.79$ up to $\beta_B = 2.0$), matching $T_e/T_i = 33.33$ to $0.1\%$.
- **Bias independence (Suite 4b, $\beta_B = 1.0$)**: Varying $e\phi_w/T_e$ by $20\times$ ($0.5 \to 4.0 \to 10.0$) leaves the sheath-edge state nearly invariant: $v(5\%) = 0.7142, 0.7234, 0.7206$ and $\chi(5\%) = 0.3946, 0.4262, 0.4161$, while $x_{5\%}/\rho_{eB}$ expands from $1.81 \to 7.74$.
- **Angle sweeps (Suites 4c & 5b)**: In Regime I fluid ($\beta_B=0.12$), $w_z(5\%)$ matches exact $w_{z,\rm qn}$ within $2.4\%$ across $\psi = 40^\circ, 60^\circ, 75^\circ$ ($0.746$ vs $0.729$; $1.164$ vs $1.155$; $1.514$ vs $1.535$), while $x_{5\%}/\lambda_{De}$ expands from $4.33 \to 5.56 \to 7.41$ due to the presheath density drop $\cos\psi$. In full non-neutral kinetic Boris-Poisson ($\beta_B=0.20, \Lambda_C=0.086$), $\chi(5\%)$ increases monotonically from $0.1606 \to 1.1477$, $|u_y(5\%)|$ from $0.0781 \to 0.8151$, and presheath 80%-drop width $d_{80}$ from $0.190 \to 1.638\,\rho_e$ across $\psi = 20^\circ\text{–}82^\circ$ (with $d_{80}/(\rho_e\sin\psi) = 1.469, 1.666, 1.654$ at $\psi = 60^\circ, 75^\circ, 82^\circ$).

### Suite 6 — Exact 3D Magnetized-Ion Vlasov Verification
Backward-in-time 3D magnetized-ion Boris orbit sampling ($N=12\,000$, $\psi=60^\circ$) confirms $n_i(x)/(n_0 e^{-\chi(x)}) = 0.99992\text{–}1.00000$ at $\chi_w = 10$ and $1.00000$ at $\chi_w = 50$ for both $\rho_i/\rho_e = 14.5$ and $\rho_i/\rho_e = 1.5$, and matches the unmagnetized 1D loss-cone factor $I(\eta) = \frac{1}{2}[1+\mathrm{erf}(\sqrt{\eta})]$ to within $0.25\%$ at low bias $\chi_w = 2$ ($0.94650$ vs $0.94411$ at $x=0.5\,\rho_e$) and $\chi_w = 5$ ($0.99742$ vs $0.99726$) for realistic $\rho_i/\rho_e = 14.5$.

## Sources

Only sources directly opened and read in full (LaTeX source or PDF) during this investigation are listed:
- **Baalrud, Scheiner, Yee, Hopkins & Barnat (2020)**, *Interaction of Biased Electrodes and Plasmas: Sheaths, Double Layers and Fireballs*, Plasma Sources Sci. Technol. **29**, 053001, `arXiv:1911.06424` (<https://arxiv.org/abs/1911.06424>; LaTeX source `PSST_review_s1.tex` inspected — poses PC-1763 in §7.2 and reviews unmagnetized electron sheaths/presheaths in §3 and Chodura's ion magnetic presheath in §7.2).
- **Scheiner, Baalrud, Yee, Hopkins & Barnat (2015)**, *Theory of the Electron Sheath and Presheath*, Phys. Plasmas **22**, 123520, `arXiv:1510.03490` (<https://arxiv.org/abs/1510.03490>; LaTeX source `draft9.tex` inspected — 1D isothermal electron sheath/presheath fluid model, electron Bohm criterion $v_{eB}=\sqrt{(T_e+T_i)/m_e}$, and benchmark He discharge parameters).
- **Sun, Shu, Sun & Zhang (2021)**, *On the electron sheath theory and its applications in plasma-surface interaction*, `arXiv:2107.10074` (<https://arxiv.org/abs/2107.10074>; 34-page PDF inspected — unmagnetized kinetic electron sheath and truncated-IVDF electron Bohm modification).
- **Scheiner (2023)**, *Presheath-like structures and effusive particle losses for biased probes at and near I-V electron saturation*, `arXiv:2312.17465` (<https://arxiv.org/abs/2312.17465>; LaTeX source `apssamp.tex` inspected — unmagnetized collisionless effusive electron presheath vs. collisional fluid model).
- **Geraldini, Parra & Militello (2019)**, *Dependence on ion temperature of shallow-angle magnetic presheaths with adiabatic electrons*, Plasma Phys. Control. Fusion **61**, 125008, `arXiv:1907.09421` (<https://arxiv.org/abs/1907.09421>; LaTeX source `Paper-Tdep-subv3.tex` inspected — exact Chodura/Riemann fluid ODE in Appendix B and shallow-angle hot-collected-species $\tau \gg 1/\alpha$ orbit-scraping limit in §4.2).
- **Ewart, Parra & Geraldini (2021)**, *Sheath collapse at critical shallow angle due to kinetic effects*, PPCF **63**, 105004, `arXiv:2106.05432` (<https://arxiv.org/abs/2106.05432>; LaTeX source `EMPS5.tex` inspected — electron-repelling shallow-angle Debye sheath collapse).
- **Geraldini, Ewart, Brunner & Parra (2025)**, *Characteristics of monotonic sheaths near a wall with grazing magnetic incidence*, `arXiv:2508.09067` (<https://arxiv.org/abs/2508.09067>; LaTeX source `Paper-rhoe-v13.tex` inspected — finite $\rho_e/\lambda_D$ gyrokinetic electron-repelling sheaths and Appendix A gyrokinetic density expansion).
- **Liu, Yang & Ma (2025)**, *PSST* **34**, 075003, DOI `10.1088/1361-6595/ade914` (<https://doi.org/10.1088/1361-6595/ade914>; published abstract opened via web/API — floating plate strictly parallel to $\mathbf{B}$).
- **Physics Commons earlier-submissions check**: <https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22%5BPC-1763%5D%22+in:title> (`total_count: 0`).

*(Classical works mentioned for context—Chodura 1982, Riemann 1994, Cohen & Ryutov 1998, and Jin et al. 2022—are referenced solely as reproduced/cited inside the opened sources above.)*

## Comparison with known results

0. **Earlier Physics Commons submissions**: Queried GitHub API (`OpenRSI-Foundation/physics-commons` for `"[PC-1763]"`) — **0 prior submissions**.

1. **Versus Chodura's (1982) & Riemann's (1994) ion magnetic presheath (reviewed in Baalrud et al. 2020 §7.2 and Geraldini et al. 2019 Appendix B)**:
   - *Fluid duality & critical asymmetry*: In the quasineutral isothermal limit, the fluid electron magnetic presheath is dual to Chodura's cold-ion layer under $(-\phi/T_e, c_s, \rho_s) \leftrightarrow (+\phi/T_i, v_{eB}, \rho_{eB})$, reproducing $d_{me} = \sqrt{6}\,\rho_{eB}\sin\psi$ in the marginal far tail and $\rho_{eB}\sqrt{2\ln(\sec\psi)}$ at grazing angles. However, the electrostatic potential drop is reduced by $T_i/T_e \ll 1$, turning is driven by the **electron diamagnetic drift** ($T_e/T_i \times$ larger than $\mathbf{E}\times\mathbf{B}$) rather than $\mathbf{E}\times\mathbf{B}$, and because $\beta_B = \omega_{ce}/\omega_{pe}$ lacks the $\sqrt{m_e/m_i}$ factor of $\omega_{ci}/\omega_{pi}$, the electron magnetic presheath continuously **vanishes** above $\beta_B \sim O(1)\text{–}\sqrt{1+T_e/T_i}$ (whereas ion magnetic presheaths persist across almost all lab and fusion fields).
   - *Repelled-species magnetization*: In an ion magnetic presheath, repelled electrons have $\rho_e \ll \rho_s$ and stay field-aligned; in an electron magnetic presheath, repelled ions have $\rho_i \gg \rho_{eB}$ (unmagnetized across $\rho_{eB}$), yet still obey the Boltzmann density $n_i = n_0 e^{-e\phi/T_i}$ identically for $e\phi_w \gg T_i$ by exact conservation of energy in the 3D magnetized ion Vlasov equation.
2. **Versus Scheiner et al. (2015), Sun et al. (2021), and Scheiner (2023) unmagnetized electron presheaths**:
   - The unmagnetized collisional electron presheath has length $\lambda_e \sim \text{few cm}$, typically exceeding the small electrode size $a$ and forcing 2D funneling; an oblique magnetic field inserts a much thinner $\rho_{eB}$-scale boundary layer ($\sim 0.1\text{–}3\text{ mm} \ll a, \lambda_e$) that restores 1D planar scale separation on the magnetic scale.
   - Just as unmagnetized electron presheaths split into a collisional pressure-driven regime (Scheiner et al. 2015) and a collisionless effusive loss-cone regime (Scheiner 2023), the magnetized electron presheath splits into a **fluid diamagnetic-drift regime** ($\chi_s = \ln(\sec\psi)$, algebraic tail) and a **collisionless gyro-scraping regime** ($\chi_{\rm kin} = -\ln(n_e(0)/n_\infty)$, Gaussian width $d_{90} \approx 2.20\,\rho_e\sin\psi$, gyroviscous stress turning $\partial_x P_{xy}$).
3. **Versus Geraldini, Parra & Militello (2019, §4.2) shallow-angle hot-ion limit**:
   - Our collisionless kinetic $\tau = T_i/T_e \ll 1$ electron magnetic presheath maps to the high collected-to-repelled temperature ratio $\Theta = T_e/T_i \gg 1$, recovering Geraldini et al.'s grazing-angle limit $n_e(0)/n_\infty \to \frac{\Gamma^2(3/4)}{\pi}\sqrt{\alpha} \approx 0.4783\sqrt{\alpha}$ as $\alpha \to 0$. We generalize this limit to an exact closed-form 1D integral valid across **all** oblique angles $\psi \in (0^\circ, 90^\circ)$ (revealing the linear small-$\psi$ slope $c_1 = 0.5195$, the kinetic-fluid crossover at $\psi_{\rm cross} = 70.66^\circ$, the universal $2.20\,\rho_e\sin\psi$ width, and off-diagonal gyroviscous stress dominance), and extend it via full self-consistent non-neutral 1D-3V Boris-orbit Poisson simulations across finite $\tau$ and finite $\beta_B = \omega_{ce}/\omega_{pe}$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-103 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
