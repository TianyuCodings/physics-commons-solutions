## Result

We establish two refutations and one narrowed, untested screening hypothesis for the Earth flyby anomaly (PC-95) across **15 characterized 1990–2024 Earth gravity assists** (plus BepiColombo Venus-2 and 5 unanalyzed flybys) using JPL Horizons ICRF states:

1. **Stationary-GR Conservation, Biswas (2024) & Mirza (2019) Audits, and 15-Flyby Benchmark**:
   - Killing energy conservation ($\mathcal{L}_{\partial_t} g=0$) enforces **$\Delta V_\infty\equiv 0$** in stationary asymptotically flat spacetimes (Kerr geodesic: $|\Delta V_\infty|=8.88\times 10^{-10}$ mm/s, $|\Delta Q/Q|=1.23\times 10^{-13}$; 1PN GE+GM on NEAR: $|\mathbf{v}\cdot\mathbf{a}_{\rm GM}|=1.31\times 10^{-29}$ km$^2$/s$^3$, asymptotic $\Delta V_\infty=0$).
   - **Biswas (2024, `2411.12053`)**: Nonzero Frobenius twist ($|\omega|=6.04\times 10^{-23}$ m$^{-1}$) forbids diagonalization; Eqs. (19)–(25) fabricate an $O(A)$ shift inflated **$4.17\times 10^6\times$** (solid) / **$5.03\times 10^6\times$** (real MoI), violating Eq. (30) by $+1.58\times 10^{-24}$; Eqs. (45)–(60) add five errors; Eq. (60) fails post-2005 ($\text{RMSE}=2.82$ mm/s, $\chi^2=7145.3$, Juno $+7.04$, Solar Orbiter $-4.29$ mm/s).
   - **Mirza (2019, `1909.08083`)**: Eq. (15), $K=4\pi B_0^2 R$, is dimensionally invalid—in geometrized units ($G=c=1$), $[B_0]=L^{-1}$ gives $[4\pi B_0^2]=L^{-2}\neq[2\omega/c]=L^{-1}$ and **$[K]=L^{-1}$ (inverse length)** ($1.656\times 10^{-40}$ cm$^{-1}$ at $0.5$ G; cgs $2.004\times 10^9$ erg cm$^{-2}$; true GR magnetic scale $G u_B R_\oplus^2/c^4=3.344\times 10^{-34}$). Table I uses a blanket $K/10=3.1\times 10^{-7}$ and $V_\infty=10$ km/s on all post-2005 rows (Juno $+0.6$, EPOXI II $+1.6$, EPOXI III $+1.7$ mm/s [sign error]; Table I post-2005 $\text{RMSE}(6)=0.99$, $\chi^2=584.9$; 9-flyby $\text{RMSE}(9)=0.84$ mm/s, $\chi^2=613.9$, Solar Orbiter $-0.36$ mm/s), contradicting his $1/h$ law (capped at $1000$ km: Juno $+6.37$, Solar Orbiter $-3.82$ mm/s, $\chi^2=5551.6$).
   - **Solar Orbiter (2021-11-27, $h_p=453.9$ km, $\Delta V_\infty=0$)** falsifies Acedo ($+6.95$), Biswas ($-4.29$), Anderson ($-3.83$), Jouannic ($-1.15$), and Mirza's $1/h$ law ($-8.42$/$-3.82$ mm/s). EPOXI III's date is corrected to **2010-06-27**.

2. **Jouannic et al. (2015) Direct-SRP Artifact**: Fixed-SOI speed differencing inflates true $\Delta\mathcal{E}/V_p$ via perigee offsets ($\delta r_p=-3.17$ to $-75.73$ m) by trajectory-invariant **$17.9\times$ (Galileo I)**, **$23.1\times$ (Galileo II)**, and **$45.5\times$ (NEAR)**, ruling out direct SRP.

3. **Untested Outgassing Screening Hypothesis**: Extending Hoffmann & Budnik (2026) via $32\times 64$ quadrature yields $\mathcal{A}_{\rm sub}=4.50\times 10^4$–$1.10\times 10^5$, in-sample separation on **10 first-pass flybys** ($4/4$ vs $0/6$, Fisher $p=1/210$; 5 repeats excluded), $\sim 10^6\times$ Juno/Solar Orbiter suppression, and feasible ice budgets for NEAR ($14.3$–$33.8$ g) and Galileo I ($8.3$–$19.5$ g). Proxy limits (Rosetta III attitude; OSIRIS-REx/JUICE Earth-2 fluence) motivate our 3-condition rule (`1st pass` $\land$ $E_{\rm alb}>50$ kJ/m$^2$ $\land$ $I_{\rm alb,peak}>50$ W/m$^2$), predicting null for 5 unanalyzed flybys pending out-of-sample tests.

## Claim

partial result

This submission establishes mathematically and numerically that stationary General Relativity (`2411.12053`), Mirza's dimensionally invalid gravitational-magnetic coupling (`1909.08083`, evaluated both via its published Table I prescription and its stated $1/h$ altitude law), direct solar radiation pressure (`Jouannic et al. 2015`), and the published empirical flyby formulas (`Anderson et al. 2008`, `Jouannic et al. 2015`, `Acedo 2017`) do not account for the 15-flyby Earth gravity-assist record. Extending Hoffmann & Budnik (2026)'s Rosetta I outgassing mechanism across the catalog, we formulate an **untested geometric/radiative screening hypothesis** and verify order-of-magnitude mass and latent-heat feasibility for NEAR and Galileo I, showing an in-sample separation of the 10 first-pass Earth flybys ($4/4$ vs $0/6$, Fisher exact $p = 1/210 \approx 0.0048$). This is strictly a **partial result**—and the multi-mission outgassing extension remains an **untested screening hypothesis** rather than demonstrated compatibility with the whole catalog—because: (i) the anti-Sun-face proxy and screening thresholds ($E_{\rm alb} > 50\text{ kJ/m}^2$, $I_{\rm alb,peak} > 50\text{ W/m}^2$) have not been tested on independent out-of-sample data; (ii) the un-oriented $-\hat{\mathbf{s}}$ proxy omits spacecraft attitude slews (as exposed directly on Rosetta III vs Hoffmann & Budnik's $>4\times$ attitude-reconstructed reduction); and (iii) archival onboard attitude, reaction-wheel/spin-rate telemetry, and thermal-blanket volatile inventories for NEAR (1998) and Galileo I (1990) are not publicly available to directly test outgassing torques at the telemetry standard achieved for Rosetta I (`2609.23482`) and BepiColombo Venus-2 (De Filippis et al. 2025, as cited in `2609.23482`).

## Which open part

PC-95 asks which physical perturbations or orbit-determination effects account for historical Earth flyby residuals (including NEAR and Rosetta I) while remaining compatible with null encounters.

The problem page lists two recent papers:
1. **Biswas (2024, `arXiv:2411.12053`, `[progress]`)** claimed to derive Anderson's formula in pure GR by diagonalizing the Lense-Thirring metric; neither its derivation nor its post-2005 performance had been formally audited.
2. **Hoffmann & Budnik (2026, `arXiv:2609.23482`, `[progress]`/`[restated as open]`)** identified albedo-triggered cold-face outgassing on Rosetta I (and explained Rosetta II/III nulls via volatile depletion and $>4\times$ weaker attitude-reconstructed `-X/-Z` illumination), but analyzed **only Rosetta**, leaving open whether published alternatives (`2411.12053`, `1909.08083`, Jouannic 2015 direct SRP, Acedo 2017) survive the 15-flyby catalog and whether outgassing is energetically feasible and screenable across NEAR, Galileo I, JUICE I, and close nulls (Juno, Solar Orbiter).

We address these open parts by: (a) mathematically and empirically auditing and refuting `2411.12053`, `1909.08083` (Eq. 15 and published Table I / $1/h$ law), Jouannic's direct-SRP claim, and empirical laws on all 15 flybys; and (b) formulating an explicit, falsifiable (untested out-of-sample) multi-mission outgassing screening hypothesis with NEAR/Galileo I thermodynamic budgets and disclosed proxy limits.

## Derivation

### 1. Exact GR Energy Conservation, Audits of Biswas (2024) & Mirza (2019), and 15-Flyby Benchmark

#### 1.1 Killing Energy Conservation in Stationary Asymptotically Flat Spacetimes
Consider a test spacecraft moving on a timelike geodesic $x^\mu(\tau)$ with 4-velocity $u^\mu = dx^\mu/d\tau$ ($g_{\mu\nu} u^\mu u^\nu = -c^2$) in any stationary, asymptotically flat spacetime (including Boyer-Lindquist Kerr and linearized Lense-Thirring). Because the metric components are independent of coordinate time $t$, the vector field $\xi = \partial_t$ satisfies Killing's equation $\mathcal{L}_\xi g_{\mu\nu} = \nabla_\mu \xi_\nu + \nabla_\nu \xi_\mu = 0$. Differentiating the scalar $E \equiv -\xi_\mu u^\mu = -g_{0\nu} u^\nu$ along the geodesic yields
$$\frac{dE}{d\tau} = -u^\mu \nabla_\mu (\xi_\nu u^\nu) = -u^\mu u^\nu \nabla_{(\mu} \xi_{\nu)} - \xi_\nu (u^\mu \nabla_\mu u^\nu) = 0.$$
As $r \to \infty$, $g_{\mu\nu} \to \eta_{\mu\nu}$ (Minkowski), so $E \to \gamma_\infty c^2 = c^2/\sqrt{1 - V_\infty^2/c^2}$ on both incoming ($t \to -\infty$) and outgoing ($t \to +\infty$) asymptotes. Therefore, **$\gamma_{\infty,\rm out} = \gamma_{\infty,\rm in}$ and hence $\Delta V_\infty \equiv 0$ identically**, regardless of orbital inclination, eccentricity, asymptotic declinations $(\delta_i, \delta_o)$, or frame-dragging spin $J$.

We verify this theorem numerically by two independent ODE integrations in `verify.py`:
1. **Kerr geodesics in Boyer-Lindquist coordinates** (`[1C]`): To avoid float64 cancellation in $E^2 - 1 \approx 5.2 \times 10^{-10}$, we parameterize the Kerr Hamiltonian $H = \frac{1}{2}g^{\mu\nu} p_\mu p_\nu = -\frac{1}{2}$ in terms of $\tilde{E} \equiv E - 1 = (V_\infty/c)^2 / [\gamma_\infty^{-1}(1 + \gamma_\infty^{-1})]$ and cancel the $O(r^4)$ terms analytically before integration. For a NEAR-like inclined orbit ($r_p = 6910.63\text{ km}$, $V_\infty = 6.851\text{ km/s}$, $I = 107.97^\circ$, $\phi_p = 32.96^\circ$, real Earth $a_K = J_\oplus/(M_\oplus c) = 3.271\text{ m}$), integrating backward and forward to $r_{\rm asymp} = 715{,}833\text{ km}$ yields $V_{\infty,\rm in} = V_{\infty,\rm out} = 6.85100081285898\text{ km/s}$ with $|\Delta V_\infty| = 8.882 \times 10^{-10}\text{ mm/s}$ and Carter constant drift $|\Delta Q/Q| = 1.234 \times 10^{-13}$.
2. **Direct 1PN gravitoelectric + gravitomagnetic integration** (`[1D]`): Using the standard 1PN equations of motion on Iorio (2009, `arXiv:0811.3924`) Table 1's NEAR pre-perigee state vector (`1998-Jan-23 07:00:00 CT`), the Lense-Thirring acceleration $\mathbf{a}_{\rm GM} = \frac{2 G}{c^2 r^3}\mathbf{v} \times [\mathbf{J} - 3(\mathbf{J}\cdot\hat{\mathbf{r}})\hat{\mathbf{r}}]$ is strictly orthogonal to $\mathbf{v}$, doing identically zero work ($|\mathbf{v}\cdot\mathbf{a}_{\rm GM}| = 1.31 \times 10^{-29}\text{ km}^2/\text{s}^3$). Integrating over $\pm 10\text{ days}$ yields $|\Delta V_\infty| = 0.000\text{ mm/s}$ (using the conserved 1PN energy), while the peak transient coordinate-speed shift near closest approach is only $2.376 \times 10^{-5}\text{ mm/s}$ (GM) and $1.505 \times 10^{-2}\text{ mm/s}$ (GE+GM), reproducing Iorio (2009) and lying $3$–$6$ orders of magnitude below NEAR's $+13.46\text{ mm/s}$.

#### 1.2 Line-by-Line Mathematical Audit of Biswas (2024, `arXiv:2411.12053`)
Biswas (2024) claims to derive Anderson's empirical formula in pure GR from the weak-field Lense-Thirring metric (Eqs. 6–7):
$$[g_{\mu\nu}]_{\rm LT} = \begin{pmatrix} -1+b & ay & -ax & 0 \\ ay & 1+b & 0 & 0 \\ -ax & 0 & 1+b & 0 \\ 0 & 0 & 0 & 1+b \end{pmatrix}, \qquad b = \frac{2GM}{c^2 r}, \quad a = \frac{2GMj}{c^3 r^3}, \quad A = ar\sin\theta.$$
The derivation fails mathematically at four distinct stages:

1. **Frobenius Twist Obstruction to Diagonalization (Eqs. 9–15)**: Solving the generalized matrix-pencil eigenvalue problem $\det(g_{\mu\nu} - \lambda\eta_{\mu\nu}) = 0$ does not produce a coordinate transformation $g' = J^T g J$ of a Lorentzian metric. By Frobenius's theorem, a stationary spacetime with timelike Killing field $\xi = \partial_t$ admits a local coordinate system with $g_{0i} = 0$ (i.e., is locally static) **if and only if** the twist vector $\omega^\alpha = \frac{1}{2}\epsilon^{\alpha\beta\gamma\delta}\xi_\beta \nabla_\gamma \xi_\delta$ vanishes identically. For Eq. (7) with $\xi_\mu = (-1+b, ay, -ax, 0)$, the leading weak-field twist norm is
   $$|\omega| = \frac{1}{2}|\nabla \times \boldsymbol{\xi}| = \frac{GMj}{c^3 r^3}\sqrt{1 + 3\cos^2\theta} = \frac{GJ}{c^3 r^3}\sqrt{1 + 3\sin^2\phi} > 0 \quad \text{everywhere}.$$
   At NEAR perigee ($h_p = 532.5\text{ km}$, $\phi_p = 32.96^\circ$), finite-difference evaluation matches this analytic formula to $8.957 \times 10^{-10}$ relative error: $|\omega| = 6.04221 \times 10^{-23}\text{ m}^{-1} \neq 0$ (`[1B]`). No coordinate transformation can transform $[g_{\mu\nu}]_{\rm LT}$ into the static diagonal matrices Eqs. (27)–(29).

2. **Elementary $4.2 \times 10^6\times$ Eigenvalue Algebra Blunder and Determinant Violation (Eqs. 19–30)**:
   Even taking Biswas's matrix-pencil characteristic equation Eq. (19) at face value,
   $$\lambda^2 - 2\lambda + 1 - b^2 + A^2 = 0,$$
   its algebraic roots are
   $$\lambda_\pm = 1 \pm \sqrt{b^2 - A^2} = 1 \pm (b + A)\left[1 - \frac{2A}{b + A}\right]^{1/2} = 1 \pm \left(b - \frac{A^2}{2b} - \frac{A^4}{8b^3} - \dots\right).$$
   Expanding the square root to first order gives $(b + A)\left(1 - \frac{A}{b + A} - \frac{A^2}{2(b+A)^2} - \dots\right) = b - \frac{A^2}{2b} + O(A^3/b^2)$: the linear $O(A)$ term **cancels identically**. In moving from Eq. (20) to Eqs. (24)–(25), Biswas sets the square-bracket factor $[1 - 2A/(b+A)]^{1/2} \to 1$ while retaining the prefactor $(b+A)$, writing $\lambda_0 = (-1 + b + A)$ and $\lambda_1 = (1 + b + A)$. This fabricates a spurious $O(A)$ shift inflated over the true $O(A^2/(2b))$ root shift by $2b/A$:
   - **NEAR** ($h_p = 532.5\text{ km}$, $\phi_p = 32.96^\circ$): $b = 1.2835 \times 10^{-9}$, $A_{\rm solid} = 6.1514 \times 10^{-16}$, true root shift $A^2/(2b) = 1.4740 \times 10^{-22}$ $\implies$ inflation **$4.173 \times 10^6\times$** (solid sphere $j = \frac{2}{5}\omega R^2$) or **$5.034 \times 10^6\times$** (real Earth $C/(MR^2) = 0.3307$).
   - **Galileo I**: **$4.109 \times 10^6\times$** (solid) / **$4.957 \times 10^6\times$** (real Earth).
   - **Rosetta I**: **$4.498 \times 10^6\times$** (solid) / **$5.426 \times 10^6\times$** (real Earth).

   Moreover, this truncation violates Biswas's own claimed determinant invariance Eq. (30): the true determinant of Eq. (7) is $\det[g_{\mu\nu}]_{\rm LT} = (-1 + b^2 - A^2)(1+b)^2$, whereas the determinant of Eqs. (27)–(29) is $(-1+b+A)(1+b+A)(1+b)^2 = (-1 + b^2 + 2bA + A^2)(1+b)^2$, leaving a nonzero determinant discrepancy $+(2bA + 2A^2)(1+b)^2 = +1.579 \times 10^{-24}$ at NEAR perigee (`[1A]`).

3. **Five Additional Invalid Steps in the Variational Derivation (Eqs. 45–60)**:
   - *Eq. (45) $\to$ Eq. (46)*: Factors out $(dt/d\tau)^2$ from $\Delta[-g_{00}(dx^0/d\tau)^2] = \Delta[g_{ii}(dx^i/d\tau)^2]$ even though $dt/d\tau = E/(-g_{00})$ varies with $g_{00}$. Keeping $dt/d\tau = E/(1-b-A)$ in Eq. (45) enforces $\Delta[E^2/(-g_{00}) - g_{ii}(dx^i/d\tau)^2] = \Delta(c^2) = 0$, which recovers $v_{\rm out} = v_{\rm in}$ at $r \to \infty$ (where $b, A \to 0$).
   - *Eqs. (47)–(50)*: Sums three incompatible metrics (Eqs. 27–29) and then drops $\Delta_\theta[2(1+b)v^2]$ in Eq. (50) as "unperturbed" while simultaneously treating $v^2$ as varying with $\theta$ in the adjacent term $\Delta_\theta[(1+b+A)v^2]$.
   - *Eqs. (54)–(56)*: Differentiates $\tilde{V} = (1+b+A)^{1/2} v$ holding $v$ fixed ($\Delta\tilde{V} = \frac{1}{2}(1+b+A)^{-1/2}[\Delta_\theta A]v$, omitting the $(1+b+A)^{1/2}\Delta v$ term), and then asserts by fiat $[\Delta_\theta A(r,\theta)]v = \Delta v$ in Eq. (56)—directly contradicting Eq. (58)'s own $\Delta v/v = -6\Delta_\theta A/(2v^2/c^2)$ by a factor of $-3c^2/v^2 \sim -10^9$.
   - *Eqs. (58)–(59)*: Substitutes the bound circular virial identity $2v^2/c^2 = 2GM/(c^2 r) = b$, which is false for hyperbolic flyby trajectories ($2v_p^2/c^2 = (1+e)b$ at perigee, and $b \to 0$ while $v \to V_\infty \neq 0$ at infinity).
   - *Eq. (59) $\to$ Eq. (60)*: Evaluates $A(r,\theta)/b(r) \propto r^{-1}$ at perigee $r = R_\oplus + h$ while taking the polar angles $(\theta_i, \theta_o) = (\pi/2 - \delta_i, \pi/2 - \delta_o)$ at the $r \to \infty$ asymptotes (where $A/b \to 0$). In addition, page 2 misattributes Galileo I's anomaly $\Delta V_\infty = 3.92 \pm 0.08\text{ mm/s}$ to Juno (whose actual Earth flyby was null).

#### 1.3 Dimensional and Table I Audit of Mirza (2019, *MNRAS* 489, 3232 / `arXiv:1909.08083`)
Starting from the linearized Kerr metric in geometrized units $G = c = 1$ (Eqs. 1–2) and Maxwell's equations (Eqs. 3–4), Mirza writes the equatorial toroidal magnetic field as $B_T = -B_0/(r\sqrt{1-R_s/r})\cos(\varphi - \omega t)$ (Eq. 9), evaluates $\epsilon_B = \int_0^R 4\pi r^2 B_T^2\,dr = 4\pi B_0^2[R + R_s\ln(R - R_s)]$ (Eqs. 10–14, dropping the $-R_s\ln|R_s|$ term from Eq. 12), and drops the $R_s$ term for $R \gg R_s$ to write **Eq. (15)** and **Eq. (16)**:
$$K = 4\pi B_0^2 R \quad \text{(Eq. 15)}, \qquad dV = 4\pi B_0^2 R\,V_\infty(\cos\phi_i - \cos\phi_o) \quad \text{(Eq. 16)},$$
explicitly claiming $K$ is *"dimensionless"* and identifying *"${2\omega/c}$ as the magnetic energy density $4\pi B_0^2$, which is also dimensionally consistent by equation (15)"* (p. 5).

This derivation fails on both **dimensional** and **internal-consistency** grounds (`[1E]`):
1. **Dimensional Failure of Eq. (15) (Inverse Length, Not Dimensionless)**:
   - In **geometrized units ($G = c = 1$)**, mass and energy have dimension $[L]$ ($E_{\rm geom} = GE/c^4$) and energy density has dimension $[L]^{-2}$ ($u_{\rm geom} = G u/c^4$). Since magnetic energy density in Gaussian units (fixed by the $4\pi$ factor in Mirza's Maxwell Eq. 4, Landau & Lifshitz convention) is $u_B = B^2/(8\pi)$, a magnetic field strength has dimension $[B_{\rm geom}] = [L]^{-1}$, with conversion $B_{\rm geom} = (\sqrt{G}/c^2)\,B_{\rm cgs}$. For Earth's surface field $B_0 = 0.5\text{ G}$ (Mirza p. 5), $B_{\rm geom} = 1.4372 \times 10^{-25}\text{ cm}^{-1} = 1.4372 \times 10^{-23}\text{ m}^{-1}$.
   - Consequently, $[4\pi B_{\rm geom}^2] = [L]^{-2}$ (energy density)—directly refuting Mirza's claim that $4\pi B_0^2$ is dimensionally consistent with Anderson's $2\omega_\oplus/c$, which has dimension $[L]^{-1}$.
   - Therefore, **Mirza's Eq. (15), $K = 4\pi B_0^2 R$, has dimension $[L]^{-2}\cdot[L] = [L]^{-1}$ (inverse length), NOT dimensionless**, and cannot multiply $V_\infty(\cos\phi_i - \cos\phi_o)$ in Eq. (16) to give a velocity. Evaluating Eq. (15) directly with $B_{\rm geom}(0.5\text{ G})$ and $R_\oplus = 6378.1363\text{ km}$ yields a unit-dependent inverse length:
     $$4\pi B_{\rm geom}^2 R_\oplus = 1.6556 \times 10^{-40}\text{ cm}^{-1} = 1.6556 \times 10^{-38}\text{ m}^{-1} = 1.6556 \times 10^{-35}\text{ km}^{-1}.$$
   - In **Gaussian cgs units** (the unit system Mirza quotes for $B_0 = 0.5\text{ G}$), $[B_0] = \text{g}^{1/2}\text{cm}^{-1/2}\text{s}^{-1}$, so $[4\pi B_0^2 R] = \text{erg}\,\text{cm}^{-2} = \text{g}\,\text{s}^{-2}$ (energy per unit area), evaluating to $2.0038 \times 10^9\text{ erg}\,\text{cm}^{-2}$—likewise neither dimensionless nor $\sim 3.1 \times 10^{-6}$.
   - Structurally, the missing power of length enters at Eq. (9): writing $B_T = -B_0/(r\sqrt{1 - R_s/r})$ omits a reference radius $R$ in the numerator (if $B_T$ has magnetic-field dimension $[L]^{-1}$, the integration constant in Eq. 9 is $B_{\rm surf} R$, making the volume integral Eq. 10 a geometrized *energy* $[L]$, not an energy density $[L]^{-2}$ and not dimensionless). Meanwhile, in actual Einstein-Maxwell GR, the dimensionless metric perturbation from Earth's $0.5\text{ G}$ magnetic energy density $u_B = B_0^2/(8\pi)$ over scale $R_\oplus$ is only
     $$h_{\rm mag} \sim \frac{G\,u_B R_\oplus^2}{c^4} = \frac{1}{8\pi}(B_{\rm geom} R_\oplus)^2 = 3.3436 \times 10^{-34}$$
     (24 orders of magnitude below Earth's Newtonian potential $GM_\oplus/(c^2 R_\oplus) = 6.9535 \times 10^{-10}$), and Earth's exterior dipole magnetic energy fraction is $E_{B,\rm dip}/(M_\oplus c^2) = \frac{B_0^2 R_\oplus^3}{3 M_\oplus c^2} = 4.0283 \times 10^{-24}$. Mirza's numerical value $K \approx 3.1 \times 10^{-6}$ arises solely by dropping all units (reducing $B_0 = 0.5\text{ G}$ by $1/\sqrt{10^6\text{ m}} \to 10^{-3}$ without units and setting *"scaled dimensionless radius $R_\oplus$"* to $1$ so $4\pi(0.5 \times 10^{-3})^2 \times 1 = \pi \times 10^{-6} \approx 3.14 \times 10^{-6}$, then rounding to $K = 3.1 \times 10^{-6}$—matching Anderson's $3.099 \times 10^{-6}$ to two significant figures—in Table I).

2. **Internal Contradiction Between Text ($1/h$ Altitude Law) and Published Table I (Blanket $K/10$ Reduction)**:
   - Mirza's text (pp. 5 & 7) asserts that $B_0$ weakens with flyby altitude $h$ as $1/\sqrt{h}$ (anchored at $h_0 = 10^3\text{ km} = 10^6\text{ m}$), so $K \propto B_0^2 \propto 1/h$ reduces high-altitude encounters at $10$–$50\times$ larger altitude by $10^{-1}$–$2\times 10^{-2}$.
   - However, exact numerical reproduction of all 12 rows of Mirza's **published Table I** (`verify.py` `[1E]`, matching every published entry to $\le 0.011\text{ mm/s}$) shows that Table I does **not** use $1/h$:
     - For **all 6 pre-2006 flybys** ($h = 303$–$2347\text{ km}$), Table I uses constant $K = 3.1 \times 10^{-6}$ and actual $V_\infty$ (`Galileo I: +4.133`, `Galileo II: -4.678`, `NEAR: +13.295`, `Cassini: -1.09`, `Rosetta I: +2.058`, `MESSENGER: +0.062 mm/s`).
     - For **all 6 post-2005 flybys** (Rosetta II through Juno), Table I applies the single upper-bound factor $10^{-1}$ as a **uniform blanket $10\times$ reduction** $K/10 = 3.1 \times 10^{-7}$ and a **fixed dummy speed $V_\infty = 10.0\text{ km/s}$**, completely independent of altitude—reducing **Juno at $h = 561\text{ km}$** (which is *lower* than Galileo I, Cassini, Rosetta I, and MESSENGER!) and **Rosetta III at $2480\text{ km}$** by the exact same factor of $10$ as **EPOXI II at $43{,}415\text{ km}$** ($77\times$ higher!). This yields Table I's published predictions: `Rosetta II: +0.1`, `EPOXI I: +0.12`, `EPOXI II: +1.6`, `Rosetta III: +0.12`, `EPOXI III: +1.7` (where Mirza also dropped the minus sign on $\cos(-63.88^\circ)-\cos(-8.04^\circ) = -0.5499$, printing $+0.549$), and `Juno: +0.6 mm/s`.
   - Even with this ad hoc blanket $K/10$ reduction, Mirza's verbatim published Table I predictions on its own 6 post-2005 null rows (`[0.1, 0.12, 1.6, 0.12, 1.7, 0.6] mm/s`) still fail badly against the null observations ($\text{RMSE}(6) = \mathbf{0.99\text{ mm/s}}$, $\max|\text{err}| = \mathbf{1.70\text{ mm/s}}$ on EPOXI III, $1.60\text{ mm/s}$ on EPOXI II, $0.60\text{ mm/s}$ on Juno, $\chi^2(6) = \mathbf{584.9}$ at nominal $\sigma = 0.10\text{ mm/s}$).

#### 1.4 Full 15-Flyby (1990–2024) Out-of-Sample Benchmark & Solar Orbiter Falsification
We evaluate five published empirical/theoretical models—Anderson et al. (2008), Jouannic et al. (2015, Eq. 2 with WDC-SILSO V1.0 $\text{ISSN} = 0.6 \times \text{SN}_{\rm V2.0}$, $\Lambda = 30922.11\text{ kg}\cdot\text{m}$, historical spacecraft masses from Anderson, Campbell & Nieto 2007 [`arXiv:astro-ph/0608087`, Table 2], and BepiColombo $4100\text{ kg}$, Solar Orbiter $1800\text{ kg}$, and JUICE $6000\text{ kg}$ masses from the ESA official spacecraft factsheets), Acedo (2017, `arXiv:1701.05735`, $\kappa = 16.2247 \times 10^{-6}$, $\beta = 21.8739$, $\gamma = 1.1537$), **Mirza (2019)** evaluated via **both** its published Table I prescription (`MirTabI`: $K = 3.1 \times 10^{-6}$ & actual $V_\infty$ pre-2006; blanket $K/10 = 3.1 \times 10^{-7}$ & $V_\infty = 10\text{ km/s}$ post-2005) **and** its stated text $1/h$ altitude law capped at $h_0 = 1000\text{ km}$ (`Mir1/hc`: $K(h) = 3.1 \times 10^{-6}\min(1, 1000\text{ km}/h_p)$ with actual $V_\infty$), and Biswas (2024, Eq. 60)—against all 15 characterized Earth flybys using Earth constants ($GM_\oplus = 398600.4415\text{ km}^3/\text{s}^2$, $R_\oplus = 6378.1363\text{ km}$, $J_2 = 1.08262668\times 10^{-3}$; `arXiv:astro-ph/0608087`, Appendix B.3) and osculating elements derived from JPL Horizons ICRF closest-approach states (`[1F]`; note EPOXI III's Horizons date `2010-06-27` corrects the `Dec 2009` and `28/06/2009` misprints in Jouannic et al. 2015 Table 1 and Hoffmann & Budnik 2026 Table 1):

| Spacecraft | $h_p$ [km] | $I$ [deg] | $\phi_p$ [deg] | Obs $\Delta V_\infty$ | And08 | Jou15 | Ace17 | Mir19 (Tab. I)$^*$ | Mir19 ($1/h$ cap) | Bis24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Galileo I | 956.1 | 142.94 | +25.27 | **+3.92** | +4.13 | +2.79 | +1.18 | +4.13 | +4.13 | +4.31 |
| Galileo II | 296.5 | 138.60 | -33.74 | **-4.60** | -4.69 | -3.52 | -4.48 | -4.68 | -4.68 | -5.37 |
| NEAR | 532.5 | 107.97 | +32.96 | **+13.46** | +13.33 | +11.47 | +13.74 | +13.31 | +13.31 | +14.76 |
| Cassini | 1171.5 | 25.42 | -23.53 | **-0.50** | -1.07 | -0.07 | -2.79 | -1.07 | -0.91 | -1.08 |
| Rosetta I$^\dagger$ | 1954.3 | 144.93 | +20.18 | **+1.80** | +2.05 | +0.03 | +0.03 | +2.05 | +1.05 | +1.88 |
| MESSENGER | 2336.1 | 133.08 | +46.92 | **+0.02** | +0.06 | +0.02 | +0.00 | +0.06 | +0.02 | +0.05 |
| Rosetta II | 5299.5 | 115.07 | -64.58 | **0.00** | +1.00 | +0.00 | -0.00 | +0.11 | +0.19 | +0.66 |
| EPOXI I | 15566.3 | 19.83 | -18.37 | **0.00** | +0.42 | +0.00 | -0.00 | +0.12 | +0.03 | +0.15 |
| EPOXI II | 43449.7 | 92.81 | -49.27 | **0.00** | +5.58 | +0.00 | -0.00 | **+1.61** | +0.13 | +0.86 |
| Rosetta III | 2480.5 | 155.63 | -8.12 | **0.00** | +1.09 | +0.01 | -0.02 | +0.12 | +0.44 | +0.94 |
| EPOXI III (2010-06-27) | 30480.6 | 103.07 | -50.40 | **0.00** | -5.70 | -0.02 | -0.00 | **-1.70** | -0.19 | -1.18 |
| Juno | 554.4 | 47.11 | -34.22 | **0.00** | +6.37 | +2.01 | -1.24 | **+0.61** | **+6.37** | +7.04 |
| BepiColombo | 12686.0 | 159.51 | -19.56 | **0.00** | -0.41 | -0.00 | -0.00 | -0.10 | -0.03 | -0.16 |
| **Solar Orbiter** | **453.9** | **142.37** | **+30.99** | **0.00** | **-3.83** | **-1.15** | **+6.95** | **-0.36** | **-3.82** | **-4.29** |
| JUICE I | 6832.2 | 24.21 | +24.19 | **+0.60** | +0.08 | +0.00 | +0.00 | +0.02 | +0.01 | +0.05 |

*$^*$Note on `Mir19 (Tab. I)`*: Using Mirza's printed Table I $\Delta$ values reproduces all 12 published rows to $\le 0.011\text{ mm/s}$ (`[1E]`); using Horizons declinations reproduces all 6 published post-2005 rows (`Rosetta II: 0.1`, `EPOXI I: 0.12`, `EPOXI II: 1.6`, `Rosetta III: 0.12`, `EPOXI III: +1.7` [sign-corrected here to `-1.70`], `Juno: 0.6 mm/s`) to $\le 0.013\text{ mm/s}$ and all 12 rows to $\le 0.023\text{ mm/s}$. Evaluating the same blanket $K/10$ with actual $V_\infty$ instead of Mirza's dummy $10\text{ km/s}$ yields `+0.56` (EPOXI II), `-0.57` (EPOXI III), `+0.64` (Juno), `-0.38` (Solar Orbiter), and `+0.01 mm/s` (JUICE I).
*$^\dagger$Note on Rosetta I*: Anderson et al. (2008) and Jouannic et al. (2015) Table 1 report $\Delta V_\infty = +1.80 \pm 0.03\text{ mm/s}$, while Hoffmann & Budnik (2026) Table 1 lists $+1.82\text{ mm/s}$ (with their updated GODOT OD giving $\Delta V_p = 0.655 \pm 0.015\text{ mm/s}$ on the long arc and $0.688 \pm 0.020\text{ mm/s}$ on the short arc).

**Solar Orbiter (2021-11-27)**—with perigee altitude $453.9\text{ km}$, retrograde inclination $142.37^\circ$, northern perigee latitude $+30.99^\circ$, and zero observed anomaly (`2609.23482` Table 1)—closely mirrors Galileo I and NEAR, providing an out-of-sample falsification of Anderson08, Biswas24, Acedo17, Jouannic15, and Mirza's stated $1/h$ altitude law simultaneously. Post-2005 out-of-sample performance across all 9 post-2005 flybys ($\chi^2$ with published $\sigma$ and nominal $\sigma = 0.10\text{ mm/s}$ for post-2005 nulls):
- **Anderson08**: $\text{RMSE}(9) = 3.68\text{ mm/s}$, $\max|\text{err}| = 6.37\text{ mm/s}$, $\chi^2 = 12{,}151.1$, Solar Orbiter $= -3.83\text{ mm/s}$.
- **Biswas24**: $\text{RMSE}(9) = 2.82\text{ mm/s}$, $\max|\text{err}| = 7.04\text{ mm/s}$ (Juno), $\chi^2 = 7{,}145.3$, Solar Orbiter $= -4.29\text{ mm/s}$.
- **Acedo17**: $\text{RMSE}(9) = 2.36\text{ mm/s}$, $\max|\text{err}| = 6.95\text{ mm/s}$ (Solar Orbiter), $\chi^2 = 4{,}990.8$; also misses Rosetta I ($+0.03$ vs $+1.80\text{ mm/s}$).
- **Jouannic15**: $\text{RMSE}(9) = 0.80\text{ mm/s}$, $\chi^2 = 544.8$, fails on Juno ($+2.01\text{ mm/s}$), Solar Orbiter ($-1.15\text{ mm/s}$), and Rosetta I ($+0.03$ vs $+1.80\text{ mm/s}$).
- **Mirza19 — published Table I prescription (`Mir19-TabI`, blanket $K/10$ & $V_\infty = 10\text{ km/s}$ post-2005)**: $\text{RMSE}(15) = 0.68\text{ mm/s}$, Post-2005 $\text{RMSE}(9) = 0.84\text{ mm/s}$, $\max|\text{err}| = 1.70\text{ mm/s}$ (EPOXI III; $+1.61\text{ mm/s}$ EPOXI II; $+0.61\text{ mm/s}$ Juno), $\chi^2(9) = 613.9$, Solar Orbiter $= -0.36\text{ mm/s}$, JUICE I $= +0.02$ vs $+0.60\text{ mm/s}$ (using actual $V_\infty$ with $K/10$: $\text{RMSE}(15) = 0.37\text{ mm/s}$, Post-2005 $\text{RMSE}(9) = 0.42\text{ mm/s}$, $\max|\text{err}| = 0.64\text{ mm/s}$ [Juno], $\chi^2(9) = 130.0$, Solar Orbiter $= -0.38\text{ mm/s}$). Because Mirza's Table I prescription applies an ad hoc $10\times$ reduction independent of altitude even to low-altitude Solar Orbiter ($453.9\text{ km}$), Solar Orbiter yields only $-0.36\text{ mm/s}$ rather than a multi-mm/s discrepancy; Mirza's published model fails instead via the inverse-length dimensional invalidity of Eq. (15), the internal contradiction between Table I and its stated $1/h$ altitude mechanism, and its own Table I post-2005 residuals (`1.6`, `1.7`, `0.6 mm/s`, $\chi^2(6) = 584.9$).
- **Mirza19 — stated text $1/h$ altitude law**: Uncapped ($K(h) = 3.1 \times 10^{-6}(1000\text{ km}/h_p)$) gives $\text{RMSE}(15) = 5.56\text{ mm/s}$, Post-2005 $\text{RMSE}(9) = 4.75\text{ mm/s}$, $\chi^2(9) = 20{,}320.6$, Juno $= +11.48\text{ mm/s}$, Solar Orbiter $= -8.42\text{ mm/s}$ (and degrades pre-2006 fits: Galileo II $-15.79$, NEAR $+25.00\text{ mm/s}$). Even capped at $h_0 = 1000\text{ km}$ (`Mir19-1/h cap`), low-altitude Juno ($554.4\text{ km}$) and Solar Orbiter ($453.9\text{ km}$) receive no altitude suppression, yielding Juno $= +6.37\text{ mm/s}$, Solar Orbiter $= -3.82\text{ mm/s}$, Post-2005 $\text{RMSE}(9) = 2.49\text{ mm/s}$, $\chi^2(9) = 5{,}551.6$.

---

### 2. Analytical & Numerical Resolution of the Jouannic et al. (2015) Direct-SRP Artifact

Jouannic, Noomen & van den IJssel (2015, Sec. 3.1 & 4.2) took fixed JPL Horizons state vectors at Earth's SOI entry $(\mathbf{r}_{\rm in}, \mathbf{v}_{\rm in})$ and exit $(\mathbf{r}_{\rm out}, \mathbf{v}_{\rm out})$, propagated them forward and backward to perigee with perturbed SRP coefficient $C_R + \Delta C_R$, and computed the scalar speed difference at perigee $\Delta V_p^{\rm speed} = V_{p,\rm bwd} - V_{p,\rm fwd}$, concluding that $\Delta C_R \approx 0.013$–$0.019$ (Galileo I), $0.022$–$0.068$ (Galileo II), or $0.15$–$0.33$ (NEAR, in favorable attitudes) could account for the flyby anomaly.

This methodology conflates an unphysical **perigee-altitude mismatch** $\delta r_p = r_{p,\rm bwd} - r_{p,\rm fwd}$ with a genuine orbital-energy change $\Delta\mathcal{E}$. Consider a uniform Sun-direction SRP acceleration perturbation $\delta\mathbf{a} = -\Delta C_R\,a_{\rm SRP,1}\hat{\mathbf{s}}$ acting in addition to Earth's Newtonian gravity $-\mu\mathbf{r}/r^3$. Because $\delta\mathbf{a} = -\nabla(\Delta C_R\,a_{\rm SRP,1}\,\hat{\mathbf{s}}\cdot\mathbf{r})$ is **conservative**, the specific Keplerian energy difference between backward and forward propagations from fixed boundary states $(\mathbf{r}_{\rm in}, \mathbf{v}_{\rm in})$ and $(\mathbf{r}_{\rm out}, \mathbf{v}_{\rm out})$ of equal unperturbed energy $\mathcal{E}_{\rm in} = \mathcal{E}_{\rm out}$ obeys the first-order conservative work identity:
$$\Delta\mathcal{E} \equiv \mathcal{E}_b - \mathcal{E}_f = \Delta C_R\,a_{\rm SRP,1}\,\hat{\mathbf{s}}\cdot(\mathbf{r}_{\rm out} - \mathbf{r}_{\rm in}) + O(\Delta C_R^2).$$
Thus the true energy-equivalent perigee speed increment is $\Delta V_p^{\rm energy} = \Delta\mathcal{E}/V_p$. However, integrating from fixed SOI boundaries over $T_{\rm SOI} = r_{\rm SOI}/V_\infty \sim 29$–$38\text{ h}$ perturbs the orbital angular momentum by $\delta\mathbf{h} = \int (\mathbf{r}\times\delta\mathbf{a})\,dt$, shifting the forward and backward perigee radii apart by $\delta r_p = r_{p,\rm bwd} - r_{p,\rm fwd}$. Differentiating the vis-viva identity $V_p^2 = 2\mathcal{E} + 2\mu/r_p$ yields
$$\Delta V_p^{\rm speed} \equiv V_{p,\rm bwd} - V_{p,\rm fwd} = \frac{\Delta\mathcal{E}}{V_p} - \frac{\mu}{r_p^2 V_p}\,\delta r_p = \Delta V_p^{\rm energy} + \Delta V_p^{\rm pot}.$$
Because both $\Delta\mathcal{E}$ and $\delta r_p$ scale linearly with $\Delta C_R (A_{\rm eff}/m)$, the inflation factor
$$\mathcal{R}_{\rm infl} \equiv \left|\frac{\Delta V_p^{\rm speed}}{\Delta V_p^{\rm energy}}\right| = \left|1 - \frac{\mu}{r_p^2}\frac{\delta r_p}{\Delta\mathcal{E}}\right|$$
is a **parameter-free invariant of the hyperbolic trajectory and SOI radius**. Integrating the Horizons states with panel areas from Jouannic (2015) Tables 4–5 and $\Delta C_R$ from Table 6 (`Pillar 2` of `verify.py`) yields:

| Flyby & Panel Model | $T_{\rm SOI}$ [h] | $\Delta C_R$ | $\delta r_p$ [m] | $\Delta V_p^{\rm speed}$ [mm/s] | $\Delta V_p^{\rm pot}$ [mm/s] | True $\Delta V_p^{\rm energy}$ [mm/s] | True $\Delta V_\infty$ [mm/s] | Inflation $\mathcal{R}_{\rm infl}$ | Work-ID Rel. Err |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Galileo I (broadside $23.54\text{ m}^2$) | 28.7 | 0.019 | $-3.172$ | $+1.8120$ | $+1.7107$ | **$+0.1014$** | $+0.1556$ | **$17.9\times$** | $4.20 \times 10^{-6}$ |
| Galileo I (axial $+X$ $4.52\text{ m}^2$) | 28.7 | 0.017 | $-0.545$ | $+0.3113$ | $+0.2939$ | **$+0.0174$** | $+0.0267$ | **$17.9\times$** | $2.44 \times 10^{-5}$ |
| Galileo II (broadside $23.54\text{ m}^2$) | 28.9 | 0.030 | $-3.016$ | $+2.0032$ | $+1.9165$ | **$+0.0867$** | $+0.1375$ | **$23.1\times$** | $6.09 \times 10^{-6}$ |
| NEAR (Sun $+X$ $10.41\text{ m}^2$) | 37.5 | 0.250 | $-75.731$ | $+50.7335$ | $+49.6174$ | **$+1.1156$** | $+2.0746$ | **$45.5\times$** | $6.72 \times 10^{-7}$ |

Trajectory invariance is confirmed explicitly on Galileo I: $\mathcal{R}_{\rm infl} = 17.8790\times$ ($23.54\text{ m}^2$) vs $17.8793\times$ ($4.52\text{ m}^2$), relative difference $1.84 \times 10^{-5}$. Over $94\%$–$98\%$ of Jouannic's reported $\Delta V_p$ sensitivity is gravitational potential energy from a $0.5$–$76\text{ m}$ perigee altitude offset. Furthermore, even the tiny true energy change $\Delta\mathcal{E}$ accumulates linearly across the $2.4$–$3.1\text{ day}$ SOI transit as a smooth ramp (absorbed by continuous SRP estimation in operational OD), whereas the actual Galileo I, NEAR, and Rosetta I anomalies are sharp perigee-localized steps.

---

### 3. Untested Screening Hypothesis & Thermodynamic Feasibility of Albedo-Triggered Cold-Face Outgassing

#### 3.1 Idealized Anti-Sun Cold-Face Incidence, Energy-Sign, and Sublimation Amplification Identities
Deep-space spacecraft in heliocentric cruise commonly orient solar arrays/shields toward $+\hat{\mathbf{s}}$ (where $\hat{\mathbf{s}} = \mathbf{r}_\odot / |\mathbf{r}_\odot|$ is the geocentric unit vector toward the Sun), leaving permanently shadowed radiator/aft/adapter surfaces approximately along $-\hat{\mathbf{s}}$. In the **idealized fixed anti-Sun-face proxy** ($\hat{\mathbf{n}}_{\rm cold} = -\hat{\mathbf{s}}$, neglecting spacecraft-specific attitude slews and off-Sun rolls—a critical simplification whose limitations are analyzed quantitatively in Sec. 3.2 & 3.5), the Earth-center direction from the spacecraft at $\mathbf{r} = r\hat{\mathbf{r}}$ is $-\hat{\mathbf{r}}$, giving:
1. **Cold-Face Incidence Identity**: $\cos\theta_{\rm cold} = (-\hat{\mathbf{r}})\cdot(-\hat{\mathbf{s}}) = \hat{\mathbf{r}}\cdot\hat{\mathbf{s}} = \cos\psi$, where $\psi$ is the Sun–Earth–spacecraft phase angle. High Earth albedo strikes the anti-Sun face on Earth's **dayside** ($\psi < 90^\circ$).
2. **Energy-Sign Identity**: Outgassing normal to $-\hat{\mathbf{s}}$ produces Sunward recoil $\mathbf{F}_{\rm recoil} = +F(t)\hat{\mathbf{s}}$, yielding
   $$\Delta V_\infty = \frac{\Delta\mathcal{E}}{V_\infty} = \frac{1}{m V_\infty}\int F(t)\,(\mathbf{v}(t)\cdot\hat{\mathbf{s}})\,dt,$$
   which is **positive** ($\Delta V_\infty > 0$) on **night-to-day crossings** ($\mathbf{v}\cdot\hat{\mathbf{s}} > 0$) during dayside illumination.
3. **Sublimation Momentum Amplification Identity**: If a fraction $\eta$ of incident Earth radiative power $P_{\rm in}$ supplies latent heat $L_{\rm sub} = 2.834 \times 10^6\text{ J/kg}$ to sublimate water ice at effective exhaust speed $v_{\rm eff}$, the recoil force $F_{\rm out} = (\eta P_{\rm in}/L_{\rm sub})v_{\rm eff}$ exceeds direct absorbed photon radiation pressure $F_{\rm rad} = P_{\rm in}/c$ by
   $$\frac{F_{\rm out}}{F_{\rm rad}} = \eta\,\mathcal{A}_{\rm sub}(T), \qquad \mathcal{A}_{\rm sub}(T) \equiv \frac{c\,v_{\rm eff}(T)}{L_{\rm sub}}.$$
   For Hertz-Knudsen free molecular effusion into vacuum ($v_{\rm eff} = \sqrt{\pi R T/(2 M_{\rm H_2O})} = 425.7\text{ m/s}$ at $250\text{ K}$), $\mathcal{A}_{\rm sub} = \mathbf{4.503 \times 10^4}$; for the isentropic expansion upper bound ($v_{\rm max} = \sqrt{\frac{2\gamma}{\gamma-1}\frac{RT}{M_{\rm H_2O}}} = 1040.4\text{ m/s}$ at $293.15\text{ K}$, $\gamma = 4/3$, as used in De Filippis et al. 2025 and Hoffmann & Budnik 2026), $\mathcal{A}_{\rm sub} = \mathbf{1.101 \times 10^5}$ (`[3B]`). Thus even a few-percent latent-heat coupling ($\eta \sim 0.01$–$0.13$) amplifies Earth's $\sim 0.002$–$0.003\text{ mm/s}$ direct radiation pressure by $10^2$–$10^4\times$ into the observed $0.6$–$13.5\text{ mm/s}$ regime.

#### 3.2 3D Spherical-Cap Albedo & IR Quadrature Across All 15 Earth Flybys + BepiColombo Venus-2 (and Rosetta III Proxy Failure)
Using $J_2$-perturbed hyperbolic propagation ($\pm 2\text{ h}$ for $h_p \le 8000\text{ km}$, $\pm 3\text{ h}$ for $h_p > 8000\text{ km}$, $\Delta t = 120\text{ s}$) from the embedded JPL Horizons ICRF closest-approach states, we compute the visible spherical-cap Lambertian Earth albedo ($A_\oplus = 0.30$, $S_{\rm loc} = 1361\,(1\text{ AU}/r_\odot)^2\text{ W/m}^2$) and uniform terrestrial IR ($240\text{ W/m}^2$; Venus: $A_V = 0.76$, $F_{\rm IR} = 157\text{ W/m}^2$) irradiance onto the idealized anti-Sun plate $-\hat{\mathbf{s}}$ via $32 \times 64$ Gauss-Legendre quadrature (validated to relative error **$3.038 \times 10^{-10}$** against the analytical subsolar view factor $(R_\oplus/r)^2$ in `[3A]`). We define the total albedo fluence $F_{\rm alb} = \int I_{\rm alb}(t)\,dt$, the **energy-weighted Sunward albedo fluence**
$$E_{\rm alb} \equiv \int I_{\rm alb}(t)\,\frac{\mathbf{v}(t)\cdot\hat{\mathbf{s}}}{V_\infty}\,dt,$$
the instantaneous radiative equilibrium temperature on black-Kapton MLI ($\alpha_s = 0.90$, $\epsilon = 0.85$), $T_{\rm MLI} = \max_t [(0.90 I_{\rm alb} + 0.85 I_{\rm IR})/(0.85\sigma_{\rm SB})]^{1/4}$, and the corresponding Hertz-Knudsen Clausius-Clapeyron water-ice sublimation flux $\dot{m}_{\rm HK}(T_{\rm MLI}) = p_{\rm vap}(T_{\rm MLI})\sqrt{M_{\rm H_2O}/(2\pi R T_{\rm MLI})}$, with $h_p$ and $\psi_p$ evaluated at exact osculating perigee (matching Table 1.4). For Rosetta I, our quadrature peaks at $t \approx +7\text{ min}$ (`22:17 TDB`; sampled at $+8\text{ min}$ on the $120\text{ s}$ grid, passing within $2.5^\circ$ of subsolar at $+12\text{ min}$), matching Hoffmann & Budnik (2026) Sec. II.A & VI.B (`22:17 TDB`, $2.4^\circ$ at $+11\text{ min}$, Fig. 8). Complete results for all 15 Earth flybys plus BepiColombo Venus-2 (`[3C]`):

| Spacecraft | Obs $\Delta V_\infty$ [mm/s] | $h_p$ [km] | $\psi_p$ [deg] | $\min\psi$ [deg] | Umbra | Peak Alb [W/m$^2$] | $F_{\rm alb}$ [kJ/m$^2$] | $E_{\rm alb}$ [kJ/m$^2$] | $\hat{\mathbf{v}}\cdot\hat{\mathbf{s}}$@pk | $T_{\rm MLI}$ [K] | $\dot{m}_{\rm HK}$ [g m$^{-2}$ s$^{-1}$] | Class |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|
| **Galileo I** | **+3.92** | 956 | 80.9 | 2.6 | Pre:82m | **117.0** | 168.1 | **+198.4** | **+0.927** | 248.1 | $7.47\times 10^{+1}$ | **POS-1st-DAY** |
| Galileo II | -4.60 | 296 | 39.7 | 18.6 | No | 284.9 | 236.9 | +150.0 | +0.450 | 303.3 | $6.10\times 10^{+3}$ | REPEAT (drag) |
| **NEAR** | **+13.46** | 532 | 57.6 | 40.1 | No | **151.0** | 154.2 | **+105.5** | **+0.459** | 267.8 | $4.41\times 10^{+2}$ | **POS-1st-DAY** |
| Cassini | -0.50 | 1171 | 106.5 | 11.2 | Post:28m | 34.5 | 49.9 | **-53.0** | -0.988 | 193.0 | $7.16\times 10^{-2}$ | NIGHT-1st (RCS) |
| **Rosetta I** | **+1.80** | 1954 | 44.2 | 2.5 | No | **182.7** | 262.1 | **+287.2** | **+0.509** | 272.3 | $6.41\times 10^{+2}$ | **POS-1st-DAY** |
| MESSENGER | +0.02 | 2336 | 108.5 | 51.3 | No | 8.9 | 32.1 | **-35.4** | -0.627 | 148.7 | $6.26\times 10^{-6}$ | NIGHT-1st |
| Rosetta II | 0.00 | 5299 | 66.2 | 1.3 | No | 56.6 | 113.3 | +114.0 | +0.850 | 207.2 | $6.15\times 10^{-1}$ | REPEAT |
| EPOXI I | 0.00 | 15566 | 111.4 | 46.6 | No | 2.5 | 16.8 | +21.1 | +0.775 | 103.1 | $8.62\times 10^{-14}$ | DISTANT-1st |
| EPOXI II | 0.00 | 43450 | 26.5 | 3.3 | No | 4.6 | 57.0 | +32.6 | +0.374 | 110.7 | $5.13\times 10^{-12}$ | REPEAT (dist) |
| Rosetta III | 0.00 | 2480 | 48.9 | 29.1 | No | 117.6 | 138.1 | +86.3 | +0.515 | 248.6 | $7.84\times 10^{+1}$ | REPEAT |
| EPOXI III | 0.00 | 30481 | 138.5 | 82.1 | No | 0.1 | 0.1 | +0.1 | +0.712 | 53.0 | $4.64\times 10^{-38}$ | REPEAT (dist) |
| **Juno** | **0.00** | 554 | 129.0 | 27.6 | C/A:20m | **16.4** | 39.8 | **-41.8** | **-0.913** | 165.3 | $3.78\times 10^{-4}$ | **NIGHT-1st** |
| BepiColombo | 0.00 | 12686 | 122.1 | 28.1 | Post:32m | 4.2 | 28.0 | **-41.4** | -0.983 | 114.9 | $3.77\times 10^{-11}$ | DISTANT-1st |
| **Solar Orbiter** | **0.00** | 454 | 127.2 | 28.9 | C/A:20m | **17.3** | 40.5 | **-41.8** | **-0.898** | 167.0 | $5.51\times 10^{-4}$ | **NIGHT-1st** |
| **JUICE I** | **+0.60** | 6832 | 47.7 | 3.4 | No | **61.1** | 173.9 | **+197.3** | **+0.581** | 210.0 | $9.14\times 10^{-1}$ | **POS-1st-DAY** |
| *Bepi Venus-2* | *+0.50* | *553* | *49.5* | *5.2* | *No* | *1154.3* | *1173.9* | *+1025.5* | *+0.666* | *391.1* | *$5.05\times 10^{+5}$* | *ISA-BENCH* |

Key physical features and **documented proxy limitations** revealed by this table:
- **Nightside thermal suppression on Juno and Solar Orbiter**: Although Juno ($554\text{ km}$) and Solar Orbiter ($454\text{ km}$) approach Earth on the inbound dayside far from perigee, both cross into Earth's **nightside** before closest approach ($\psi_p = 129.0^\circ$ and $127.2^\circ$), spend ~20 minutes inside Earth's umbra across perigee, and travel day-to-night ($\hat{\mathbf{v}}\cdot\hat{\mathbf{s}} \approx -0.90$). Peak anti-Sun albedo is only $16.4$–$17.3\text{ W/m}^2$ ($T_{\rm MLI} = 165$–$167\text{ K}$), suppressing Clausius-Clapeyron water-ice sublimation flux by **$1.17 \times 10^6\times$ (Juno)** and **$8.02 \times 10^5\times$ (Solar Orbiter)** relative to NEAR ($T_{\rm MLI} = 267.8\text{ K}$), with any trace Sunward recoil acting *retrograde* ($E_{\rm alb} = -41.8\text{ kJ/m}^2$).
- **Galileo I pre-C/A eclipse**: Galileo I exited Earth's umbra $\sim 21\text{ min}$ before perigee (`Pre:82m`), crossed perigee in full sunlight ($\psi_p = 80.9^\circ$), and passed $2.6^\circ$ off Earth's subsolar point at $t = +25\text{ min}$ (similar to Rosetta I $2.5^\circ$ at $+12\text{ min}$, JUICE I $3.4^\circ$ at $+25\text{ min}$, and BepiColombo Venus-2 $5.2^\circ$ at $+9\text{ min}$).
- **Explicit Limitation — Proxy Failure on Rosetta III vs Hoffmann & Budnik (2026) Attitude Reconstruction**: Under our un-oriented anti-Sun proxy ($\hat{\mathbf{n}}_{\rm cold} = -\hat{\mathbf{s}}$), **Rosetta III** yields an above-threshold $E_{\rm alb} = +86.3\text{ kJ/m}^2$ and peak albedo $117.6\text{ W/m}^2$ (**only $1.55\times$ smaller** than Rosetta I's $182.7\text{ W/m}^2$; Rosetta II gives $+114.0\text{ kJ/m}^2$ and $56.6\text{ W/m}^2$, $3.23\times$ smaller). By contrast, Hoffmann & Budnik (2026, Sec. VI.D, Figs. 8 & 11) used Rosetta's **actual reconstructed attitude** and showed that on Rosetta II and III Earth predominantly illuminated Rosetta's $+Z$ instrument deck (peaking at $\sim 6.3\times 10^{-7}\text{ N/m}^2$ on Rosetta III), turning both cold faces away so that illumination on **each** of `-X` and `-Z` was **more than $4\times$ smaller** than on Rosetta I (`-X` peak $\lesssim 1.7\times 10^{-7}\text{ N/m}^2$ vs $\sim 8\times 10^{-7}\text{ N/m}^2$; `-Z` near zero). This directly demonstrates that our fixed $-\hat{\mathbf{s}}$ proxy cannot capture spacecraft-specific attitude slews or science pointing: for Rosetta III it overestimates cold-face illumination by $>2.5\times$ relative to Rosetta I, and therefore requires either repeat-pass volatile depletion (as documented in Hoffmann & Budnik Sec. VI.A, where every $-Z$ illumination outgassed before Rosetta I and none did afterward) or reconstructed attitude quaternions (which are unavailable publicly for NEAR, Galileo, and other historical missions).
- **BepiColombo Earth vs Venus-2**: On the same spacecraft, Earth flyby (2020) was distant and nightside ($\psi_p = 122.1^\circ$, $4.2\text{ W/m}^2$, $E_{\rm alb} = -41.4\text{ kJ/m}^2$), whereas Venus-2 (2021) was close and dayside ($\psi_p = 49.5^\circ$, $1154.3\text{ W/m}^2$, $E_{\rm alb} = +1025.5\text{ kJ/m}^2$, $\hat{\mathbf{v}}\cdot\hat{\mathbf{s}} = +0.666$).

#### 3.3 Corrected In-Sample Exploratory Statistical Suite (10 First-Pass Earth Flybys)
From the JPL Horizons Deep Impact/EPOXI (`-140`) trajectory record, **EPOXI I (2007-12-31)**, **EPOXI II (2008-12-29)**, and **EPOXI III (2010-06-27)** are repeat Earth flybys of the same spacecraft. Under the clean, pre-specified **first-pass Earth flyby rule** (excluding all **5** repeat Earth passes: Galileo II, Rosetta II, Rosetta III, EPOXI II, and EPOXI III), there are **10 first-pass Earth flybys** (`4` positive vs `6` non-positive). We evaluate the in-sample screening threshold $E_{\rm alb} > 50\text{ kJ/m}^2$ (verified in `verify.py` to give **identical** contingency tables on all 15 historical flybys to the joint rule $E_{\rm alb} > 50\text{ kJ/m}^2 \land I_{\rm alb,peak} > 50\text{ W/m}^2$), the threshold-free 1-sided Mann-Whitney $U$ test on continuous $E_{\rm alb}$, and Spearman rank correlation $\rho$ with observed $\Delta V_\infty$ across all 8 inclusion variants (`[3D]`):

| Inclusion / Classification Subset | Contingency $[[a,b],[c,d]]$ | Fisher (1-sided) | Fisher (2-sided) | Mann-Whitney $p(E_{\rm alb})$ | Spearman $\rho$ ($p$) |
|---|---:|---:|---:|---:|---:|
| **All 15 Earth flybys (no filtering; 4 pos vs 11)** | $[[4,3],[0,8]]$ | **0.0256** ($1/39$) | **0.0256** | **0.0029** | $+0.507$ ($0.0535$) |
| All 13 uncontaminated (excl. Galileo II drag, Cassini RCS) | $[[4,2],[0,7]]$ | **0.0210** ($3/143$) | **0.0210** | **0.0028** | $+0.639$ ($0.0187$) |
| **All 10 first-pass Earth flybys (excl. all 5 repeat passes)** | **$[[4,0],[0,6]]$** | **0.0048** ($1/210$) | **0.0048** | **0.0048** | **$+0.850$ ($0.0018$)** |
| **All 9 clean first-pass (excl. 5 repeats & Cassini RCS)** | **$[[4,0],[0,5]]$** | **0.0079** ($1/126$) | **0.0079** | **0.0079** | $+0.792$ ($0.0109$) |
| 9 first-pass flybys with $h_p < 15{,}000\text{ km}$ | $[[4,0],[0,5]]$ | **0.0079** ($1/126$) | **0.0079** | **0.0079** | $+0.865$ ($0.0026$) |
| 8 close first-pass flybys with $h_p < 7{,}000\text{ km}$ | $[[4,0],[0,4]]$ | **0.0143** ($1/70$) | **0.0286** | **0.0143** | $+0.826$ ($0.0114$) |
| Sensitivity excl. JUICE I: 14 flybys (3 pos vs 11) | $[[3,3],[0,8]]$ | 0.0549 | 0.0549 | **0.0110** | $+0.406$ ($0.1492$) |
| **Sensitivity excl. JUICE I: 9 first-pass (3 pos vs 6)** | **$[[3,0],[0,6]]$** | **0.0119** ($1/84$) | **0.0119** | **0.0119** | **$+0.844$ ($0.0042$)** |

**Important statistical caveats**:
1. *In-sample exploratory status*: The anti-Sun-face proxy $E_{\rm alb}$ and the $50\text{ kJ/m}^2$ (and $50\text{ W/m}^2$) cutoffs were motivated by the Rosetta I / BepiColombo mechanism and evaluated on the same 1990–2024 historical catalog; they have **not** been tested on independent out-of-sample flyby data. Thus the Fisher exact $p$-values above ($p = 1/210$ on 10 first-pass flybys; $p = 1/126$ excluding Cassini; $p = 1/84$ excluding JUICE I) quantify **in-sample association**, not validated out-of-sample predictive accuracy. (The Mann-Whitney $U$ test is threshold-free with respect to the $50\text{ kJ/m}^2$ cutoff, though the choice of the $E_{\rm alb}$ proxy itself remains in-sample.)
2. *Repeat-pass definition*: Excluding all 5 spacecraft-level repeat Earth passes (Galileo II, Rosetta II, Rosetta III, EPOXI II, EPOXI III) avoids post-hoc conditioning on prior flyby intensity. (If one instead defined a separate "non-post-intense-dayside" subset excluding only passes following an intense dayside encounter—Galileo II, Rosetta II, Rosetta III—EPOXI II and III would be retained because EPOXI I was distant at $15{,}566\text{ km}$ and $2.5\text{ W/m}^2$, yielding $N=12$, $4/4$ vs $0/8$, $p = 1/495$; we reject that as primary because conditioning exclusion on illumination intensity introduces post-hoc subjectivity.)

#### 3.4 Order-of-Magnitude Thermodynamic, Mass, Spin-Axis, and Attitude-Tilt Feasibility for NEAR and Galileo I
For each positive flyby (using spacecraft masses from Anderson, Campbell & Nieto 2007 [`arXiv:astro-ph/0608087`, Table 2], Hoffmann & Budnik 2026 Sec. II.B, and ESA official spacecraft factsheets for BepiColombo [$4100\text{ kg}$] and JUICE [$6000\text{ kg}$, nominal $\sim 9\text{ m}^2$ bus face]), the orbital energy change is $\Delta E_{\rm obs} = m V_\infty \Delta V_\infty$. The minimum required impulse (purely prograde at perigee) is $J_{\rm min} = \Delta E_{\rm obs}/V_p$, while the impulse required for pure Sunward ($+\hat{\mathbf{s}}$) axial thrust weighted by the albedo profile is $J_{\rm sun} = \Delta E_{\rm obs}/\langle\mathbf{v}\cdot\hat{\mathbf{s}}\rangle_{\rm alb}$ with $\langle\mathbf{v}\cdot\hat{\mathbf{s}}\rangle_{\rm alb} = (E_{\rm alb}/F_{\rm alb})V_\infty$. Converting $J$ to sublimating water-ice mass via $m_{\rm ice} = J/v_{\rm eff}$ (bracketed between isentropic $v_{\rm max}(273.16\text{ K}) = 1004.3\text{ m/s}$ and Hertz-Knudsen $v_{\rm eff}(250\text{ K}) = 425.7\text{ m/s}$) and comparing its latent heat $Q_{\rm sub} = m_{\rm ice} L_{\rm sub}$ to incident Earth radiative energy $Q_{\rm alb} = A_{\rm cold} F_{\rm alb}$ and $Q_{\rm tot} = A_{\rm cold}(F_{\rm alb} + F_{\rm IR})$ yields (`[3E]`):

| Flyby | $m$ [kg] | $A_{\rm cold}$ [m$^2$] | $\Delta V_\infty^{\rm rad}$ [mm/s] | $J_{\rm min}$ [N$\cdot$s] | $m_{\rm ice}(J_{\rm min})$ [g] | $J_{\rm sun}$ [N$\cdot$s] | $m_{\rm ice}(J_{\rm sun})$ [g] | $Q_{\rm sub}/Q_{\rm alb}$ | $Q_{\rm sub}/Q_{\rm tot}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Galileo I** | 2497.1 | 4.52 | $+0.0023$ | 6.38 | 6.35–14.98 | 8.29 | 8.26–19.48 | **7.3%** | **3.8%** |
| **NEAR** (aft deck only) | 730.4 | 2.25 | $+0.0024$ | 5.29 | 5.26–12.42 | 14.37 | 14.31–33.76 | **27.6%** | **12.7%** |
| *NEAR (+ solar backs)* | *730.4* | *10.89* | — | *5.29* | *5.26–12.42* | *14.37* | *14.31–33.76* | ***5.7%*** | ***2.6%*** |
| **Rosetta I** | 2895.2 | 5.15 | $+0.0032$ | 1.91 | 1.91–4.50 | 4.75 | 4.73–11.17 | **2.3%** | **1.3%** |
| **JUICE I** ($\Delta V_\infty = 0.60$) | 6000.0 | 9.00 | $+0.0020$ | 1.41 | 1.40–3.31 | 3.17 | 3.16–7.45 | **1.3%** | **0.7%** |
| *JUICE I* ($\Delta V_p = 0.10^*$) | *6000.0* | *9.00* | — | *0.60* | *0.60–1.41* | *1.35* | *1.35–3.18* | ***0.58%*** | ***0.30%*** |
| *BepiColombo Venus-2* | *4100.0* | — | — | *2.05* | *2.04–4.82* | — | — | — | — |

*\*Note on JUICE I*: Hoffmann & Budnik (2026) Table 1 reports $\Delta V_p = 0.10\text{ mm/s}$ (at Earth C/A, citing Syndercombe et al. 2025) alongside $\Delta V_\infty = 0.6\text{ mm/s}$ (ESOC internal LEGA investigation). By two-body hyperbolic vis-viva ($V_p = 8.441\text{ km/s}$, $V_\infty = 3.301\text{ km/s}$), $\Delta V_p = 0.10\text{ mm/s}$ corresponds to $\Delta V_\infty = 0.256\text{ mm/s}$ (the larger $0.6\text{ mm/s}$ likely includes combined Lunar-Earth trajectory effects from JUICE's $\sim 0.5\text{ mm/s}$ Moon outgassing 23 h prior). Both values are thermodynamically small ($<1.4\%$ of $Q_{\rm alb}$).

- **NEAR ($+13.46\text{ mm/s}$) feasibility**: Three factors amplify NEAR relative to Rosetta I: (i) NEAR's mass ($730.4\text{ kg}$) is **$3.96\times$ smaller** than Rosetta's ($2895.2\text{ kg}$); (ii) NEAR's $V_p/V_\infty = 1.86$ and $532\text{ km}$ perigee deliver $151.0\text{ W/m}^2$ to its $2.25\text{ m}^2$ aft deck and $8.64\text{ m}^2$ fixed solar-panel backs (total $10.89\text{ m}^2$, Jouannic Table 5), so the required $14.31$–$33.76\text{ g}$ of ice consumes $5.7\%$ of incident Earth albedo ($2.6\%$ of albedo+IR) across the combined aft+solar-back area (or $27.6\% / 12.7\%$ on the aft deck alone); and (iii) $E_{\rm alb}$ remains strictly positive across **all 12 azimuths of a $15^\circ$ off-Sun attitude tilt cone**: Peak Albedo $\in [114.8, 186.0]\text{ W/m}^2$, $F_{\rm alb} \in [116.3, 185.5]\text{ kJ/m}^2$, and $E_{\rm alb} \in [+44.2, +172.2]\text{ kJ/m}^2$ (`[3F]`). At $30^\circ$ tilt, $E_{\rm alb} \in [-7.3, +228.4]\text{ kJ/m}^2$.
- **Galileo I ($+3.92\text{ mm/s}$) spin-stabilization feasibility**: Because Galileo was dual-spin stabilized (rotor at $3.15\text{ rpm}$) with its spin axis pointed nearly Sunward during inner-Solar-System cruise, transverse outgassing averages to zero over each 19-second spin cycle, leaving **pure axial thrust along $+\hat{\mathbf{s}}$** from the aft probe/adapter end ($A_{\rm cold} = 4.52\text{ m}^2$, Jouannic Table 4). With $\hat{\mathbf{v}}\cdot\hat{\mathbf{s}} = +0.927$ at peak albedo (aligned within $22^\circ$ of $\mathbf{v}$), this requires $8.26$–$19.48\text{ g}$ of ice ($7.3\%$ of $Q_{\rm alb}$, $3.8\%$ of $Q_{\rm tot}$).
- **Scope note**: These budgets establish *necessary* energetic/mass feasibility under idealized Sun-pointing assumptions; they do not substitute for archival attitude, spin-rate, or reaction-wheel telemetry confirming actual outgassing torques on NEAR or Galileo I.

#### 3.5 Explicit Screening Rule & Out-of-Sample Predictions for 5 Unanalyzed Earth Flybys (2015–2026)
Evaluating the same 3D radiative integrator on JPL Horizons states for five unanalyzed Earth flybys (`[3G]`) reveals an important limitation of the single-threshold $E_{\rm alb} > 50\text{ kJ/m}^2$ rule: **OSIRIS-REx** ($E_{\rm alb} = +63.8\text{ kJ/m}^2$, first pass) and **JUICE Earth-2** ($E_{\rm alb} = +64.5\text{ kJ/m}^2$, repeat pass) **both exceed $50\text{ kJ/m}^2$** because integrating weak irradiance over a long high-altitude $\pm 3\text{ h}$ window accumulates substantial fluence even when peak irradiance is far too weak ($10.0$ and $21.1\text{ W/m}^2$) to heat black-Kapton MLI above cryogenic temperatures ($T_{\rm MLI} = 137.3\text{ K}$ and $165.9\text{ K}$). Because water-ice sublimation is exponentially gated by peak temperature via Clausius-Clapeyron ($\dot{m}_{\rm HK}$ suppressed by **$2.08 \times 10^9\times$ for OSIRIS-REx** and **$1.04 \times 10^6\times$ for JUICE Earth-2** relative to NEAR), **fluence alone is insufficient** to screen distant dayside passes.

Therefore, the **exact rule actually used for our predictions** is the **3-condition joint screening hypothesis**:
> Predict a measurable prograde albedo-triggered outgassing boost **only if all three** conditions hold simultaneously:
> - **(C1)** First Earth pass (`is_repeat == False`, no prior Earth pass),
> - **(C2)** Positive energy-weighted anti-Sun fluence $E_{\rm alb} > 50\text{ kJ/m}^2$ (prograde Sunward work geometry), **and**
> - **(C3)** Sublimation-activating peak anti-Sun irradiance $I_{\rm alb,peak} > 50\text{ W/m}^2$ (equivalently $T_{\rm MLI} \gtrsim 200\text{ K}$ on black-Kapton MLI).

On all 15 historical Earth flybys (and all 8 subsets in Sec. 3.3), adding C3 produces **identical** classifications to `C1 & C2` (all 4 historical positives satisfy $I_{\rm alb,peak} \in [61.1, 182.7]\text{ W/m}^2$, $T_{\rm MLI} \ge 210.0\text{ K}$, while all 6 first-pass nulls have $I_{\rm alb,peak} \le 34.5\text{ W/m}^2$, $T_{\rm MLI} \le 193.0\text{ K}$). On the 5 unanalyzed flybys, `C1 & C2` vs the full 3-condition joint rule `C1 & C2 & C3` diverge specifically on **OSIRIS-REx**:

| Spacecraft | Date (TDB) | 1st Pass? (C1) | $h_p$ [km] | $\psi_p$ [deg] | Peak Alb [W/m$^2$] | $E_{\rm alb}$ [kJ/m$^2$] | $T_{\rm MLI}$ [K] | $\dot{m}_{\rm HK}$ [g m$^{-2}$ s$^{-1}$] | And08 / Bis24 [mm/s] | Rule `C1&C2` | **Joint Rule `C1&C2&C3` (Prediction)** | Failing Condition(s) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| Hayabusa2 | 2015-12-03 | Yes | 3142.5 | 165.0 | 1.2 | $-1.3$ | 89.5 | $1.08\times 10^{-17}$ | $+3.59$ / $+2.88$ | NULL | **NULL ($\approx 0$)** | C2, C3 (deep nightside) |
| **OSIRIS-REx** | 2017-09-22 | **Yes** | 17213.6 | 75.2 | **10.0** | **$+63.8$** | **137.3** | $2.12\times 10^{-7}$ | $+2.91$ / $+0.95$ | **POS** | **NULL ($\approx 0$)** | **C3** (distant; $10\text{ W/m}^2$, $137\text{ K}$) |
| Lucy I | 2022-10-16 | Yes | 359.7 | 128.5 | 32.0 | $-140.7$ | 188.4 | $3.36\times 10^{-2}$ | $+1.24$ / $+1.40$ | NULL | **NULL ($\approx 0$)** | C2, C3 (nightside; drag at 360 km) |
| Lucy II | 2024-12-13 | No | 356.4 | 126.5 | 20.8 | $-50.2$ | 173.5 | $2.13\times 10^{-3}$ | $-2.60$ / $-2.96$ | NULL | **NULL ($\approx 0$)** | C1, C2, C3 (repeat + nightside; drag) |
| **JUICE Earth-2** | 2026-09-28 | **No** | 8639.2 | 81.1 | **21.1** | **$+64.5$** | **165.9** | $4.26\times 10^{-4}$ | $+0.14$ / $+0.07$ | NULL | **NULL ($\approx 0$)** | **C1, C3** (repeat pass + $21\text{ W/m}^2$, $166\text{ K}$) |

Both thresholds ($E_{\rm alb} > 50\text{ kJ/m}^2$ and $I_{\rm alb,peak} > 50\text{ W/m}^2$) remain **in-sample exploratory screening bounds** awaiting independent out-of-sample testing. Note also that while radiometric reconstructions of these 5 flybys can test false-positive suppression (and directly discriminate `C1&C2` vs `C1&C2&C3` on OSIRIS-REx, as well as testing Anderson/Biswas on Hayabusa2, OSIRIS-REx, and Lucy I/II), an out-of-sample test of *positive* predictive power requires a future independent first-pass, low-altitude dayside night-to-day Earth flyby with reconstructed attitude verifying cold-face illumination.

## Verification

`/workspace/submission/PC-000095/verify.py` is a standalone, strictly offline Python 3 script (using only stdlib, `numpy`, and `scipy`; zero network calls and zero external file reads) that embeds all 21 official JPL Horizons ICRF closest-approach state vectors, Iorio (2009) Table 1's NEAR state vector, Mirza (2019) Table I verbatim, and the published flyby catalog, and runs automated assertions checking every claim:
- **Pillar 1** (`[1A]`–`[1F]`): Asserts Biswas's $O(A)$ truncation inflation $>4.1 \times 10^6\times$ (solid) and $>5.0 \times 10^6\times$ (real Earth MoI) at NEAR; verifies Frobenius twist $|\omega|$ matches the analytic formula to $<10^{-8}$; integrates Kerr geodesics ($|\Delta V_\infty| < 10^{-8}\text{ mm/s}$, $|\Delta Q/Q| < 10^{-12}$) and 1PN GE+GM on NEAR ($|\mathbf{v}\cdot\mathbf{a}_{\rm GM}| < 10^{-25}$, asymptotic $|\Delta V_\infty| < 10^{-6}\text{ mm/s}$); verifies Mirza Eq. (15) $K = 4\pi B_0^2 R$ has unit-dependent inverse-length scaling ($1.6556 \times 10^{-40}\text{ cm}^{-1} = 1.6556 \times 10^{-38}\text{ m}^{-1} = 1.6556 \times 10^{-35}\text{ km}^{-1}$), true dimensionless Einstein-Maxwell scale $G u_B R_\oplus^2/c^4 = 3.3436 \times 10^{-34}$, and verbatim reproduction of Mirza's 12-row Table I ($\max|\text{diff}| = 0.0107\text{ mm/s}$, post-2005 $\text{RMSE}(6) = 0.99\text{ mm/s}$, $\chi^2(6) = 584.9$); and benchmarks all models (including Mirza's published Table I prescription and stated $1/h$ altitude law) across all 15 flybys.
- **Pillar 2**: Integrates fixed-SOI forward/backward SRP propagations on Galileo I ($23.54\text{ m}^2$ and $4.52\text{ m}^2$), Galileo II, and NEAR; asserts first-order conservative work identity agreement $<10^{-4}$, inflation $>15\times$, and Galileo I cross-section invariance to $<10^{-3}$.
- **Pillar 3** (`[3A]`–`[3G]`): Asserts $32 \times 64$ Gauss-Legendre spherical-cap quadrature error $<10^{-9}$ vs $(R_\oplus/r)^2$; asserts sublimation amplification factors $\mathcal{A}_{\rm sub}$; computes all 15 Earth flybys + BepiColombo Venus-2 and asserts Clausius-Clapeyron suppression $>10^6\times$ (Juno) and $>5 \times 10^5\times$ (Solar Orbiter) vs NEAR; checks the Rosetta III proxy limitation; asserts exact corrected Fisher and Mann-Whitney $p$-values across all 8 subsets with all 5 repeat passes excluded (`10` first-pass $p = 1/210$, excl. Cassini $p = 1/126$, excl. JUICE I $p = 1/84$); asserts NEAR latent-heat budgets and $15^\circ$ off-Sun tilt positivity; and asserts that OSIRIS-REx and JUICE Earth-2 exceed $E_{\rm alb} > 50\text{ kJ/m}^2$ while all 5 unanalyzed flybys evaluate to `NULL` under the joint rule (`C1 & C2 & C3`).

Actual execution output (`python3 -I -W error /workspace/submission/PC-000095/verify.py`, exit code `0`, runtime `3.25 s`):

```text
============================================================================================================
PILLAR 1: GR CONSERVATION THEOREM, BISWAS (2024) & MIRZA (2019) AUDITS, 15-FLYBY BENCHMARK
============================================================================================================

[1A] Biswas (2024, arXiv:2411.12053) Eqs. (19)-(25) Eigenvalue Truncation & Eq. (30) Audit:
  NEAR      : b=1.2835e-09, A(solid)=6.1514e-16, exact A^2/(2b)=1.4740e-22 | Spurious O(A)/exact = 4.173e+06x (solid) / 5.034e+06x (real Earth MoI) | det error = +1.579e-24
  Galileo I : b=1.2094e-09, A(solid)=5.8861e-16, exact A^2/(2b)=1.4323e-22 | Spurious O(A)/exact = 4.109e+06x (solid) / 4.957e+06x (real Earth MoI) | det error = +1.424e-24
  Rosetta I : b=1.0645e-09, A(solid)=4.7333e-16, exact A^2/(2b)=1.0523e-22 | Spurious O(A)/exact = 4.498e+06x (solid) / 5.426e+06x (real Earth MoI) | det error = +1.008e-24

[1B] Frobenius Twist Obstruction at NEAR Perigee (Lense-Thirring Metric):
  |omega| numeric = 6.0422099327e-23 m^-1, analytic = 6.0422099381e-23 m^-1, rel_diff = 8.957e-10

[1C] Exact Kerr Geodesic Integration (NEAR-like inclined orbit, r_asymp = 715833 km):
  v_inf(in)  = 6.85100081285898 km/s, v_inf(out) = 6.85100081285898 km/s
  Exact Kerr |dV_inf| = 8.882e-10 mm/s | Carter |dQ/Q| = 1.234e-13

[1D] Direct 1PN GE+GM Integration on NEAR (Iorio 2009 Table 1 state vector):
  Instantaneous |v . a_GM| = 1.31e-29 km^2/s^3 (strictly zero work)
  Asymptotic |dV_inf| (+/-10 d) = 0.000e+00 mm/s
  Peak transient |dv(t)| near C/A: GM = 2.376e-05 mm/s, GE+GM = 1.505e-02 mm/s

[1E] Mirza (2019, MNRAS 489, 3232 / arXiv:1909.08083) Eq. (15) Dimensional Audit & Table I Check:
  Mirza Eq. (15): K = 4*pi*B_0^2*R -> in geometrized units (G=c=1), [B_0] = L^-1 => [4*pi*B_0^2] = L^-2 (!= [2*omega/c] = L^-1),
    so [K] = L^-2 * L = L^-1 (INVERSE LENGTH, NOT dimensionless; cannot enter dV = K*V_inf*Delta).
  B_geom (0.5 G)        = 1.4372e-25 cm^-1 = 1.4372e-23 m^-1
  4*pi*B_geom^2*R_E     = 1.6556e-40 cm^-1 = 1.6556e-38 m^-1 = 1.6556e-35 km^-1 (unit-dependent!)
  Gaussian cgs 4*pi*B^2*R = 2.0038e+09 erg cm^-2 (= g s^-2, energy/area, NOT dimensionless)
  True dimensionless GR magnetic curvature scale: G*u_B*R_E^2/c^4 = (B_geom*R_E)^2/(8*pi) = 3.3436e-34
    (vs Newtonian GM_E/(c^2 R_E) = 6.9535e-10; exterior dipole E_B/(M_E c^2) = 4.0283e-24)
  Mirza Table I verbatim reproduction (12 rows; K=3.1e-6 rows 1-6, blanket K/10 & V=10 km/s rows 7-12):
    Max |recipe - Table I| = 0.0107 mm/s (Juno h=561 km -> +0.6 mm/s; EPOXI II h=43415 km -> +1.6 mm/s)
    EPOXI III sign error in Table I: cos(-63.88°)-cos(-8.04°) = -0.5499, printed as +0.549 -> +1.7 mm/s
    Mirza Table I verbatim Post-2005 (6 null flybys, nominal sig=0.10 mm/s): RMSE(6)=0.99 mm/s, max|err|=1.70 mm/s, chi2(6)=584.9

[1F] Full 15-Flyby (1990-2024) Multi-Model Out-of-Sample Benchmark [mm/s]:
  Spacecraft   | h_p     | I      | phi_p  | Obs    | And08  | Jou15  | Ace17  | MirTabI | Mir1/hc | Bis24 
  -----------------------------------------------------------------------------------------------------------
  Galileo I    |   956.1 | 142.94 | +25.27 |  +3.92 |  +4.13 |  +2.79 |  +1.18 |   +4.13 |   +4.13 |  +4.31
  Galileo II   |   296.5 | 138.60 | -33.74 |  -4.60 |  -4.69 |  -3.52 |  -4.48 |   -4.68 |   -4.68 |  -5.37
  NEAR         |   532.5 | 107.97 | +32.96 | +13.46 | +13.33 | +11.47 | +13.74 |  +13.31 |  +13.31 | +14.76
  Cassini      |  1171.5 |  25.42 | -23.53 |  -0.50 |  -1.07 |  -0.07 |  -2.79 |   -1.07 |   -0.91 |  -1.08
  Rosetta I    |  1954.3 | 144.93 | +20.18 |  +1.80 |  +2.05 |  +0.03 |  +0.03 |   +2.05 |   +1.05 |  +1.88
  MESSENGER    |  2336.1 | 133.08 | +46.92 |  +0.02 |  +0.06 |  +0.02 |  +0.00 |   +0.06 |   +0.02 |  +0.05
  Rosetta II   |  5299.5 | 115.07 | -64.58 |  +0.00 |  +1.00 |  +0.00 |  -0.00 |   +0.11 |   +0.19 |  +0.66
  EPOXI I      | 15566.3 |  19.83 | -18.37 |  +0.00 |  +0.42 |  +0.00 |  -0.00 |   +0.12 |   +0.03 |  +0.15
  EPOXI II     | 43449.7 |  92.81 | -49.27 |  +0.00 |  +5.58 |  +0.00 |  -0.00 |   +1.61 |   +0.13 |  +0.86
  Rosetta III  |  2480.5 | 155.63 |  -8.12 |  +0.00 |  +1.09 |  +0.01 |  -0.02 |   +0.12 |   +0.44 |  +0.94
  EPOXI III    | 30480.6 | 103.07 | -50.40 |  +0.00 |  -5.70 |  -0.02 |  -0.00 |   -1.70 |   -0.19 |  -1.18
  Juno         |   554.4 |  47.11 | -34.22 |  +0.00 |  +6.37 |  +2.01 |  -1.24 |   +0.61 |   +6.37 |  +7.04
  BepiColombo  | 12686.0 | 159.51 | -19.56 |  +0.00 |  -0.41 |  -0.00 |  -0.00 |   -0.10 |   -0.03 |  -0.16
  SolarOrbiter |   453.9 | 142.37 | +30.99 |  +0.00 |  -3.83 |  -1.15 |  +6.95 |   -0.36 |   -3.82 |  -4.29
  JUICE I      |  6832.2 |  24.21 | +24.19 |  +0.60 |  +0.08 |  +0.00 |  +0.00 |   +0.02 |   +0.01 |  +0.05

  Summary Metrics (All 15 / Post-2005 [9 flybys] / Post-2015 [3 flybys: Bepi, SolO, JUICE I]):
    Anderson08               : RMSE(15)=2.85, R2(15)=+0.410 | Post-2005(9): RMSE=3.68, max|err|= 6.37, chi2=12151.1 | Post-2015(3) RMSE=2.24, SolarOrbiter=-3.83 mm/s
    Jouannic15               : RMSE(15)=1.01, R2(15)=+0.925 | Post-2005(9): RMSE=0.80, max|err|= 2.01, chi2=  544.8 | Post-2015(3) RMSE=0.75, SolarOrbiter=-1.15 mm/s
    Acedo17                  : RMSE(15)=2.10, R2(15)=+0.681 | Post-2005(9): RMSE=2.36, max|err|= 6.95, chi2= 4990.8 | Post-2015(3) RMSE=4.03, SolarOrbiter=+6.95 mm/s
    Mirza19-TabI (K/10,V=10) : RMSE(15)=0.68, R2(15)=+0.967 | Post-2005(9): RMSE=0.84, max|err|= 1.70, chi2=  613.9 | Post-2015(3) RMSE=0.40, SolarOrbiter=-0.36 mm/s
    Mirza19-TabI (K/10,V_act): RMSE(15)=0.37, R2(15)=+0.990 | Post-2005(9): RMSE=0.42, max|err|= 0.64, chi2=  130.0 | Post-2015(3) RMSE=0.41, SolarOrbiter=-0.38 mm/s
    Mirza19-1/h (cap 1000km) : RMSE(15)=1.94, R2(15)=+0.727 | Post-2005(9): RMSE=2.49, max|err|= 6.37, chi2= 5551.6 | Post-2015(3) RMSE=2.23, SolarOrbiter=-3.82 mm/s
    Mirza19-1/h (uncapped)   : RMSE(15)=5.56, R2(15)=-1.235 | Post-2005(9): RMSE=4.75, max|err|=11.48, chi2=20320.6 | Post-2015(3) RMSE=4.87, SolarOrbiter=-8.42 mm/s
    Biswas24                 : RMSE(15)=2.23, R2(15)=+0.640 | Post-2005(9): RMSE=2.82, max|err|= 7.04, chi2= 7145.3 | Post-2015(3) RMSE=2.50, SolarOrbiter=-4.29 mm/s

============================================================================================================
PILLAR 2: RESOLUTION OF JOUANNIC ET AL. (2015) DIRECT-SRP BOUNDARY-VALUE ARTIFACT
============================================================================================================
  Galileo I  [broadside 23.54 m^2] (T_SOI=28.7 h, dCR=0.019): dr_p= -3.172 m | dVp_speed=+1.8120 (pot=+1.7107) vs true dVp_energy=+0.1014 (dV_inf=+0.1556) | Infl=17.9x | work_err=4.20e-06
  Galileo I  [axial +X   4.52 m^2] (T_SOI=28.7 h, dCR=0.017): dr_p= -0.545 m | dVp_speed=+0.3113 (pot=+0.2939) vs true dVp_energy=+0.0174 (dV_inf=+0.0267) | Infl=17.9x | work_err=2.44e-05
  Galileo II [broadside 23.54 m^2] (T_SOI=28.9 h, dCR=0.030): dr_p= -3.016 m | dVp_speed=+2.0032 (pot=+1.9165) vs true dVp_energy=+0.0867 (dV_inf=+0.1375) | Infl=23.1x | work_err=6.09e-06
  NEAR       [Sun +X    10.41 m^2] (T_SOI=37.5 h, dCR=0.250): dr_p=-75.731 m | dVp_speed=+50.7335 (pot=+49.6174) vs true dVp_energy=+1.1156 (dV_inf=+2.0746) | Infl=45.5x | work_err=6.72e-07
  Trajectory-invariance check (Galileo I 23.54 vs 4.52 m^2): Infl = 17.8790x vs 17.8793x (rel diff = 1.84e-05)

============================================================================================================
PILLAR 3: UNTESTED ALBEDO-OUTGASSING SCREENING HYPOTHESIS & THERMODYNAMIC FEASIBILITY (1990-2026)
============================================================================================================

[3A] 32x64 Gauss-Legendre Cap Quadrature vs Analytical View Factor (R/r)^2:
  Numeric = 0.851827227052, Analytical = 0.851827227311, Rel err = 3.038e-10

[3B] Sublimation Momentum Amplification Factor A_sub = c * v / L_sub:
  Hertz-Knudsen (250 K, v_eff=425.7 m/s): A_sub = 4.503e+04
  Isentropic max (293 K, v_max=1040.4 m/s): A_sub = 1.101e+05

[3C] Idealized Anti-Sun-Face (-s_hat) Radiative & Thermal Screening Table (15 Earth + Bepi Venus-2):
  Spacecraft   | dV_inf | h_p    | psi_p | minPsi | Umbra    | PkAlb  | F_alb  | E_alb   | v.s@pk | T_MLI | mdot(g/m2s) | Class
  ----------------------------------------------------------------------------------------------------------------------------------
  Galileo I    |  +3.92 |    956 |  80.9 |    2.6 | Pre:82m  |  117.0 |  168.1 |  +198.4 | +0.927 | 248.1 |    7.47e+01 | POS-1st-DAY
  Galileo II   |  -4.60 |    296 |  39.7 |   18.6 | No       |  284.9 |  236.9 |  +150.0 | +0.450 | 303.3 |    6.10e+03 | REPEAT (drag)
  NEAR         | +13.46 |    532 |  57.6 |   40.1 | No       |  151.0 |  154.2 |  +105.5 | +0.459 | 267.8 |    4.41e+02 | POS-1st-DAY
  Cassini      |  -0.50 |   1171 | 106.5 |   11.2 | Post:28m |   34.5 |   49.9 |   -53.0 | -0.988 | 193.0 |    7.16e-02 | NIGHT-1st (RCS)
  Rosetta I    |  +1.80 |   1954 |  44.2 |    2.5 | No       |  182.7 |  262.1 |  +287.2 | +0.509 | 272.3 |    6.41e+02 | POS-1st-DAY
  MESSENGER    |  +0.02 |   2336 | 108.5 |   51.3 | No       |    8.9 |   32.1 |   -35.4 | -0.627 | 148.7 |    6.26e-06 | NIGHT-1st
  Rosetta II   |  +0.00 |   5299 |  66.2 |    1.3 | No       |   56.6 |  113.3 |  +114.0 | +0.850 | 207.2 |    6.15e-01 | REPEAT
  EPOXI I      |  +0.00 |  15566 | 111.4 |   46.6 | No       |    2.5 |   16.8 |   +21.1 | +0.775 | 103.1 |    8.62e-14 | DISTANT-1st
  EPOXI II     |  +0.00 |  43450 |  26.5 |    3.3 | No       |    4.6 |   57.0 |   +32.6 | +0.374 | 110.7 |    5.13e-12 | REPEAT (dist)
  Rosetta III  |  +0.00 |   2480 |  48.9 |   29.1 | No       |  117.6 |  138.1 |   +86.3 | +0.515 | 248.6 |    7.84e+01 | REPEAT
  EPOXI III    |  +0.00 |  30481 | 138.5 |   82.1 | No       |    0.1 |    0.1 |    +0.1 | +0.712 |  53.0 |    4.64e-38 | REPEAT (dist)
  Juno         |  +0.00 |    554 | 129.0 |   27.6 | C/A:20m  |   16.4 |   39.8 |   -41.8 | -0.913 | 165.3 |    3.78e-04 | NIGHT-1st
  BepiColombo  |  +0.00 |  12686 | 122.1 |   28.1 | Post:32m |    4.2 |   28.0 |   -41.4 | -0.983 | 114.9 |    3.77e-11 | DISTANT-1st
  SolarOrbiter |  +0.00 |    454 | 127.2 |   28.9 | C/A:20m  |   17.3 |   40.5 |   -41.8 | -0.898 | 167.0 |    5.51e-04 | NIGHT-1st
  JUICE I      |  +0.60 |   6832 |  47.7 |    3.4 | No       |   61.1 |  173.9 |  +197.3 | +0.581 | 210.0 |    9.14e-01 | POS-1st-DAY
  Bepi Venus-2 | +0.50  |    553 |  49.5 |    5.2 | No       | 1154.3 | 1173.9 | +1025.5 | +0.666 | 391.1 |    5.05e+05 | ISA-BENCH

  Hertz-Knudsen flux ratio NEAR / Juno = 1.17e+06x, NEAR / Solar Orbiter = 8.02e+05x
  [Proxy Limit Check - Rosetta III] Idealized -s_hat proxy gives Rosetta III PeakAlb = 117.6 W/m^2 (only 1.55x below Rosetta I's 182.7 W/m^2) and E_alb = +86.3 kJ/m^2 (>50),
    whereas Hoffmann & Budnik (2026, Sec. VI.D, Fig. 11) reconstructed attitude shows >4x less -X/-Z illumination than Rosetta I.

[3D] In-Sample Exploratory Statistical Sensitivity Across All 8 Inclusion Subsets:
     (All 5 repeat Earth passes excluded from first-pass subsets: Galileo II, Rosetta II/III, EPOXI II/III)
  All 15 Earth flybys (4 pos vs 11 non-pos)                    | [[4,3],[0,8]] | Fish1=0.0256 Fish2=0.0256 | MW(E_alb)=0.0029 | Spear rho=+0.507 (p=0.0535)
  All 13 uncontaminated (excl. Galileo II drag & Cassini RCS)  | [[4,2],[0,7]] | Fish1=0.0210 Fish2=0.0210 | MW(E_alb)=0.0028 | Spear rho=+0.639 (p=0.0187)
  All 10 first-pass Earth flybys (excl. all 5 repeat passes)   | [[4,0],[0,6]] | Fish1=0.0048 Fish2=0.0048 | MW(E_alb)=0.0048 | Spear rho=+0.850 (p=0.0018)
  All 9 clean first-pass (excl. 5 repeats & Cassini RCS)       | [[4,0],[0,5]] | Fish1=0.0079 Fish2=0.0079 | MW(E_alb)=0.0079 | Spear rho=+0.792 (p=0.0109)
  9 first-pass flybys with h_p < 15,000 km                     | [[4,0],[0,5]] | Fish1=0.0079 Fish2=0.0079 | MW(E_alb)=0.0079 | Spear rho=+0.865 (p=0.0026)
  8 close first-pass flybys with h_p < 7,000 km                | [[4,0],[0,4]] | Fish1=0.0143 Fish2=0.0286 | MW(E_alb)=0.0143 | Spear rho=+0.826 (p=0.0114)
  Sensitivity excl. JUICE I: 14 flybys (3 pos vs 11)           | [[3,3],[0,8]] | Fish1=0.0549 Fish2=0.0549 | MW(E_alb)=0.0110 | Spear rho=+0.406 (p=0.1492)
  Sensitivity excl. JUICE I: 9 first-pass (3 pos vs 6)         | [[3,0],[0,6]] | Fish1=0.0119 Fish2=0.0119 | MW(E_alb)=0.0119 | Spear rho=+0.844 (p=0.0042)

[3E] Thermodynamic Mass, Impulse, & Energy Budgets for Positive Flybys (+ BepiColombo Venus-2):
  Galileo I  (m=2497.1 kg, A_cold=4.52 m^2): dVinf_rad=+0.0023 mm/s | J_min=6.38 Ns -> 6.35-14.98 g (2.9% Q_tot) | J_sun=8.29 Ns -> 8.26-19.48 g (7.3% Q_alb, 3.8% Q_tot)
  NEAR       (m=730.4 kg, A_cold=2.25 m^2): dVinf_rad=+0.0024 mm/s | J_min=5.29 Ns -> 5.26-12.42 g (4.7% Q_tot) | J_sun=14.37 Ns -> 14.31-33.76 g (27.6% Q_alb, 12.7% Q_tot)
    NEAR w/ solar-array backs (A=10.89 m^2): Q_alb=1679.6 kJ (5.7%), Q_tot=3656.0 kJ (2.6%)
  Rosetta I  (m=2895.2 kg, A_cold=5.15 m^2): dVinf_rad=+0.0032 mm/s | J_min=1.91 Ns -> 1.91-4.50 g (0.5% Q_tot) | J_sun=4.75 Ns -> 4.73-11.17 g (2.3% Q_alb, 1.3% Q_tot)
  JUICE I    (m=6000.0 kg, A_cold=9.00 m^2): dVinf_rad=+0.0020 mm/s | J_min=1.41 Ns -> 1.40-3.31 g (0.3% Q_tot) | J_sun=3.17 Ns -> 3.16-7.45 g (1.3% Q_alb, 0.7% Q_tot)
    JUICE I (Earth-only dV_p=0.10 mm/s -> dV_inf=0.256 mm/s): J_min=0.60 Ns, J_sun=1.35 Ns -> 1.35-3.18 g (0.58% Q_alb, 0.30% Q_tot)
  BepiVen-2  (m=4100.0 kg, dV~0.50 mm/s ISA): J_min=2.05 Ns -> 2.04-4.82 g (cf. ~2 g in De Filippis+25)

[3F] NEAR Off-Sun Attitude-Tilt Sensitivity (12 Azimuths per Tilt Cone):
  Tilt  0.0°: PeakAlb in [151.0, 151.0] W/m^2 | F_alb in [154.2, 154.2] kJ/m^2 | E_alb in [+105.5, +105.5] kJ/m^2
  Tilt 15.0°: PeakAlb in [114.8, 186.0] W/m^2 | F_alb in [116.3, 185.5] kJ/m^2 | E_alb in [ +44.2, +172.2] kJ/m^2
  Tilt 30.0°: PeakAlb in [ 80.8, 211.7] W/m^2 | F_alb in [ 78.8, 206.1] kJ/m^2 | E_alb in [  -7.3, +228.4] kJ/m^2

[3G] Screening-Hypothesis Predictions for 5 Unanalyzed Earth Flybys (2015-2026):
     Joint rule: (C1: 1st Earth pass) AND (C2: E_alb > 50 kJ/m^2) AND (C3: PeakAlb > 50 W/m^2, T_MLI >= 200 K)
  Hayabusa2     : 1st=Y, h_p= 3142.5 km, psi_p=165.0°, PkAlb=  1.2 W/m^2, E_alb=  -1.3 kJ/m^2, T_MLI= 89.5 K, mdot=1.08e-17 | And08=+3.59, Bis24=+2.88 | C1&C2=NULL, Joint=NULL (fails: C2:E_alb<=50, C3:PkAlb<=50)
  OSIRIS-REx    : 1st=Y, h_p=17213.6 km, psi_p= 75.2°, PkAlb= 10.0 W/m^2, E_alb= +63.8 kJ/m^2, T_MLI=137.3 K, mdot=2.12e-07 | And08=+2.91, Bis24=+0.95 | C1&C2=POS , Joint=NULL (fails: C3:PkAlb<=50)
  Lucy I        : 1st=Y, h_p=  359.7 km, psi_p=128.5°, PkAlb= 32.0 W/m^2, E_alb=-140.7 kJ/m^2, T_MLI=188.4 K, mdot=3.36e-02 | And08=+1.24, Bis24=+1.40 | C1&C2=NULL, Joint=NULL (fails: C2:E_alb<=50, C3:PkAlb<=50)
  Lucy II       : 1st=N, h_p=  356.4 km, psi_p=126.5°, PkAlb= 20.8 W/m^2, E_alb= -50.2 kJ/m^2, T_MLI=173.5 K, mdot=2.13e-03 | And08=-2.60, Bis24=-2.96 | C1&C2=NULL, Joint=NULL (fails: C1:repeat, C2:E_alb<=50, C3:PkAlb<=50)
  JUICE Earth-2 : 1st=N, h_p= 8639.2 km, psi_p= 81.1°, PkAlb= 21.1 W/m^2, E_alb= +64.5 kJ/m^2, T_MLI=165.9 K, mdot=4.26e-04 | And08=+0.14, Bis24=+0.07 | C1&C2=NULL, Joint=NULL (fails: C1:repeat, C3:PkAlb<=50)
  [Threshold Divergence Check] OSIRIS-REx (E_alb=+63.8 kJ/m^2) and JUICE Earth-2 (E_alb=+64.5 kJ/m^2) BOTH exceed 50 kJ/m^2,
    yet Hertz-Knudsen sublimation flux is suppressed by 2.08e+09x (OSIRIS-REx, T_MLI=137.3 K) and 1.04e+06x (JUICE Earth-2, T_MLI=165.9 K, also repeat pass) vs NEAR.

============================================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 3.25 s (offline, zero network calls).
============================================================================================================
```

## Sources

All sources listed below were directly opened and verified during this investigation:

1. **Anderson, J. D., Campbell, J. K., & Nieto, M. M. (2007)**, *The energy transfer process in planetary flybys*, New Astronomy 12, 383–397. `arXiv:astro-ph/0608087`, <https://arxiv.org/abs/astro-ph/0608087>
2. **Anderson, J. D., Campbell, J. K., Ekelund, J. E., Ellis, J., & Jordan, J. F. (2008)**, *Anomalous Orbital-Energy Changes Observed during Spacecraft Flybys of Earth*, Phys. Rev. Lett. 100, 091102. DOI: `10.1103/PhysRevLett.100.091102`; metadata opened via EuropePMC <https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID%3A18352689&resultType=core&format=json> (Table I and empirical formula cross-verified in opened sources #3, #4, #6, #7, #8 below).
3. **Biswas, S. (2024)**, *Flyby Anomaly in the Variation Principle of General Relativity*, `arXiv:2411.12053`, <https://arxiv.org/abs/2411.12053>
4. **Hoffmann, T., & Budnik, F. (2026)**, *Rosetta Earth Flyby Anomaly Revisited: Assessing Physical Contributions through Orbital Dynamics Analysis*, 30th International Symposium on Space Flight Dynamics (ISSFD 2026), `arXiv:2609.23482`, <https://arxiv.org/abs/2609.23482> (also primary source for secondary references cited herein: Morley & Budnik 2006, Thompson et al. 2014, De Filippis et al. 2025, and Syndercombe et al. 2025).
5. **Jouannic, B., Noomen, R., & van den IJssel, J. A. A. (2015)**, *The Flyby Anomaly: An Investigation into Potential Causes*, ISSFD 2015, TU Delft Repository <https://resolver.tudelft.nl/uuid:a537388f-c526-45ee-b762-514a8d0ed14f>
6. **Iorio, L. (2009)**, *The effect of general relativity on hyperbolic orbits and its application to the flyby anomaly*, `arXiv:0811.3924`, <https://arxiv.org/abs/0811.3924>
7. **Acedo, L. (2017)**, *The Flyby Anomaly: A Multivariate Analysis Approach*, Astrophys. Space Sci. 362, 42. `arXiv:1701.05735`, <https://arxiv.org/abs/1701.05735>
8. **Mirza, B. M. (2019)**, *The flyby anomaly and the gravitational-magnetic field induced frame-dragging effect around the Earth*, MNRAS 489, 3232–3235. DOI: `10.1093/mnras/stz2342`, `arXiv:1909.08083`, <https://arxiv.org/abs/1909.08083> (PDF and LaTeX e-print source directly inspected).
9. **NASA/JPL Horizons Ephemeris API** (reconstructed ICRF state vectors and Deep Impact/EPOXI `-140` repeat Earth flyby history), <https://ssd.jpl.nasa.gov/api/horizons.api>
10. **WDC-SILSO Daily Total Sunspot Number V2.0**, Royal Observatory of Belgium, <https://www.sidc.be/SILSO/DATA/SN_d_tot_V2.0.txt>
11. **ESA Official Spacecraft Factsheets**: JUICE (<https://www.esa.int/Science_Exploration/Space_Science/Juice/Juice_factsheet>), Solar Orbiter (<https://www.esa.int/Science_Exploration/Space_Science/Solar_Orbiter/Solar_Orbiter_factsheet>), and BepiColombo (<https://www.esa.int/Science_Exploration/Space_Science/BepiColombo/BepiColombo_factsheet>).

## Comparison with known results

- **Prior Physics Commons submissions**: **0 independent prior submissions** (queries for `PC-95`/`PC-000095` return only `#11853`, this submission under revision).
- **Vs. Biswas (2024, `arXiv:2411.12053`, `[progress]`)**: Refuted via nonzero Frobenius twist ($|\omega| = 6.042\times 10^{-23}\text{ m}^{-1}$), the $4.17\times 10^6\times$ ($5.03\times 10^6\times$ real MoI) eigenvalue blunder in Eqs. (19)–(25) and Eq. (30) determinant error ($+1.579\times 10^{-24}$), five errors in Eqs. (45)–(60), exact Kerr $\Delta V_\infty = 0$ ($8.88\times 10^{-10}\text{ mm/s}$), and post-2005 failure ($\text{RMSE} = 2.82\text{ mm/s}$, $\chi^2 = 7145.3$, Juno $+7.04$, Solar Orbiter $-4.29\text{ mm/s}$).
- **Vs. Mirza (2019, `arXiv:1909.08083`) & empirical laws (`Anderson 2008`, `Acedo 2017`)**: We show Mirza Eq. (15) ($K = 4\pi B_0^2 R$) has units of inverse length ($1.656\times 10^{-40}\text{ cm}^{-1}$; true GR magnetic scale $G u_B R_\oplus^2/c^4 = 3.344\times 10^{-34}$), expose the contradiction between his $1/h$ text law and his Table I blanket $K/10$ reduction (Table I post-2005 $\text{RMSE}(6) = 0.99\text{ mm/s}$, $\chi^2 = 584.9$; extended $\text{RMSE}(9) = 0.84\text{ mm/s}$, $\chi^2 = 613.9$, Solar Orbiter $-0.36\text{ mm/s}$), and show Solar Orbiter falsifies Acedo ($+6.95$), Biswas ($-4.29$), Anderson ($-3.83$), Jouannic ($-1.15$), and Mirza's stated $1/h$ law ($-8.42$ uncapped / $-3.82\text{ mm/s}$ capped). EPOXI III's date is corrected to `2010-06-27`.
- **Vs. Jouannic et al. (2015)**: We overturn their direct-SRP claim by proving fixed-SOI $\Delta V_p^{\rm speed}$ suffers trajectory-invariant inflation of **$17.9\times$ (Galileo I)**, **$23.1\times$ (Galileo II)**, and **$45.5\times$ (NEAR)** from perigee-radius offsets.
- **Vs. Hoffmann & Budnik (2026, `arXiv:2609.23482`, `[progress]`/`[restated as open]`)**: Extending their Rosetta I outgassing study to all 15 Earth flybys + BepiColombo Venus-2, we derive $\mathcal{A}_{\rm sub} = 4.50\times 10^4$–$1.10\times 10^5$, report in-sample separation on all 10 first-pass flybys ($4/4$ vs $0/6$, Fisher $p = 1/210$), verify NEAR ($14.3$–$33.8\text{ g}$) and Galileo I ($8.3$–$19.5\text{ g}$) feasibility, document proxy limits (Rosetta III attitude; OSIRIS-REx/JUICE Earth-2 fluence), and state an explicit 3-condition rule (`C1&C2&C3`) predicting null for 5 unanalyzed flybys.
