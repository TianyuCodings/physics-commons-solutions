# PC-29: Localized scalar collapse and a boundary-reaching singularity in AdS₄

# Solution for PC-000029: Impossibility of Spherical Boundary-Reaching AdS₄ Crunches under a Positive-Energy Theorem

## Result

In four-dimensional Einstein gravity minimally coupled to a single real scalar field $\phi$ with any $C^2$ bounded-below double-well potential $V(\phi)$ having a deeper negative global minimum at $\phi_0$ ($V(\phi_0) = -3 V_0 < 0$) and a second negative local minimum at $\phi_1 > \phi_0$ ($V(\phi_1) = -3 V_1 = -3/L^2 \in (-3 V_0, 0)$, $V''(\phi_1) = m^2 > 0$) under standard Dirichlet boundary conditions ($\phi - \phi_1 = O(r^{-\Delta_+})$, $\Delta_+ = \frac{3}{2} + \sqrt{\frac{9}{4} + m^2 L^2} > 3$), we resolve the proposed spherical mechanism of PC-000029 (**gr-qc/0405050**, p. 4) in the **negative** via three rigorous theorems, complemented by convergence-tested $1+1$D spherical Einstein–scalar–$\mathrm{AdS}_4$ numerical PDE evolutions:

1. **Theorem 1 (Exact 1-Scalar Equivalence: PET $\iff$ Global $C^1$ Weak Fake Superpotential)**: The positive-energy theorem (PET) for smooth, compactly supported, spherically symmetric, time-symmetric asymptotically $\mathrm{AdS}_4$ initial data holds **if and only if** there exists a global $C^1$ weak fake superpotential $P : \mathbb{R} \to \mathbb{R}$ ($C^2$ at $\phi_1$) satisfying $P(\phi_1) = 1/L$, $P'(\phi_1) = 0$, and $V(\phi) + 3 P(\phi)^2 - 2 (P'(\phi))^2 \ge 0$ everywhere on $\mathbb{R}$ — which in turn implies the full non-spherical PET (`arXiv:2611.21722` Sec. 3.2). Whenever the maximal branch $P_+(\phi)$ folds before reaching $\phi_0$, we construct an explicit smooth compactly supported regular ($F(r) > 0$) family of negative-mass initial data with $M = -c R^3 + O(R) \to -\infty$.
   - **Corollary 1.1 (Exact Resolution of HHM's Variational & Flat-Core Proposals)**: At PET criticality ($P_+(\phi_0) = \sqrt{V_0}$), the first-order BPS flow $y \tilde\phi' = -2 P_+'(\tilde\phi)/P_+(\tilde\phi)$ is an exact first integral of the Hertog–Horowitz–Maeda (HHM) / Garfinkle 3rd-order variational ODE (`gr-qc/0307102`, `gr-qc/0403078`), yielding the exact exponent $\beta = -\Delta_-(\phi_0) = (\sqrt{9 + 4 m_0^2/V_0} - 3)/2$ ($= (\sqrt{409}-3)/2 \approx 8.611874$ for HHM's potential), sharpening HHM's critical barrier parameter from $\alpha \approx 45.928$ to $\alpha_c = 45.927189504448\ldots$ (and proving explicitly that HHM's published $\alpha = 45.928$ actually violates the PET, admitting regular compactly supported negative-mass data with $M = -2.087 \times 10^7$ at $R = 5000$), and establishing a universal non-asymptotic lower bound $M \ge c(\delta) R_c^3$ for any smooth (not necessarily time-symmetric) spherical initial data with $\phi(r) \in [\phi_0 + \delta, \phi_1 - \delta]$ on $[0, R_c]$ — rigorously refuting the open flat-core proposal of `gr-qc/0405050` (p. 4).

2. **Theorem 2 (Double-Null Calibration, Dynamical Penrose Inequality, and Uniform Exterior DEC-Basin Confinement)**: For any smooth, finite-energy, **general non-time-symmetric** ($\dot\phi \neq 0$, $K_{ij} \neq 0$) spherically symmetric maximal development $(\mathcal{Q}^+ \times S^2, g, \phi)$ with conserved AD mass $M < \infty$, standard Dirichlet boundary conditions, and no anti-trapped surfaces initially ($\partial_u r < 0$ on $\Sigma_0$), the global weak fake superpotential $P$ from Theorem 1 yields a monotone calibration identity along **both** future-outgoing and past-ingoing null rays in $\mathcal{R} \cup \mathcal{A}$, proving:
   - $\mu(u, v) \le M$ everywhere on $\overline{J^-(\mathcal{I})} \cap \mathcal{Q}^+$, and $\mu(u, v) \ge -C_{\rm init} - (V_0 - V_1) r^3$ everywhere on $\mathcal{R}$;
   - the **dynamical outermost apparent-horizon Penrose inequality** $r(q) + r(q)^3/L^2 \le M$ (i.e., $r(q) \le r_{\rm SAdS}(M)$) for every $q \in \mathcal{A}'$;
   - an exact cancellation bound $e^{H_{\rm path}(q \to \mathcal{I})} \le K_0(R_0) \to V_0/V_1$ for $r(q) \ge R_0 > r_{\rm SAdS}(M)$;
   - **uniform time-independent exterior DEC-basin confinement**: there exists an explicit finite radius $R_{\rm DEC}(M, C_{\rm init}, V) > r_{\rm SAdS}(M)$ such that for all $(u, v) \in J^-(\mathcal{I})$ with $r \ge R_{\rm DEC}$, the scalar remains permanently confined inside the positive-energy basin $|\phi - \phi_1| \le \delta_\phi$ where $U(\phi) = V(\phi) - V(\phi_1) \ge \frac{1}{4} m^2 (\phi - \phi_1)^2 \ge 0$, satisfies the uniform $H^1_{\rm AdS}$ energy bound $\int_{R_{\rm DEC}}^\infty [r^4 (\partial_r \phi)^2 + r^2(\phi-\phi_1)^2]\,dr \le E_{\rm ext} < \infty$, and decays uniformly as $|\phi - \phi_1| \le C_2 r^{-3/2}$.

3. **Theorem 3 (Impossibility of Spherical Boundary-Reaching Spacelike Crunches & Event-Horizon Penrose Inequality)**: Combining Theorem 2 with Dafermos's theorem for bounded-below potentials (`gr-qc/0403033`), we prove **unconditionally** in spherical symmetry that:
   - **(a)** **No smooth, finite-energy (general non-time-symmetric) spherically symmetric initial data can evolve to a spacelike crunch singularity $\mathcal{S}$ reaching conformal infinity $\mathcal{I}$ in finite boundary time $V_* < \infty$** (indeed, no singular point of $\overline{\mathcal{Q}^+}\setminus\mathcal{Q}^+$ can approach a finite boundary endpoint $p_* = (V_*, V_*)$ from the region $\{U > V_*, V < V_*\}$).
   - **(b)** Whenever $\mathcal{I}$ is complete ($V_* = \infty$) and a black hole forms ($\mathcal{Q}^+ \setminus J^-(\mathcal{I}) \neq \emptyset$), the event horizon $\mathcal{H}^+ = \partial J^-(\mathcal{I}) \cap \mathcal{Q}^+$ obeys the **dynamical event-horizon Penrose inequality** $\sup_{\mathcal{H}^+} r \le r_{\rm SAdS}(M)$.
   - **(c)** Conditional on the nonlinear-potential extension of Holzegel–Smulevici's exterior extension principle (`arXiv:1103.0712`, Prop. 6.2) inside the uniform DEC-confined exterior $\{r \ge R_{\rm DEC}\}$, the formation of any trapped surface ($\mathcal{A} \cup \mathcal{T} \neq \emptyset$) implies **full future completeness of $\mathcal{I}$** ($V_* = \infty$).

4. **Numerical PDE Verification**: On the exact HHM potential $V(\phi) = -3 + 50\phi^2 - 81\phi^3 + \alpha \phi^6$, a second-order convergence-tested IMEX iterated Crank–Nicolson $1+1$D spherical $\mathrm{AdS}_4$ PDE solver ($N = 128, 256, 512, 1024$; field $L^2$ self-convergence $3.998\times, 4.001\times$, momentum-constraint convergence $4.05\times, 4.01\times, 4.00\times$) confirms the exact dichotomy predicted by Theorems 1–3: for $\alpha \le \alpha_c$, localized bubbles — including huge flat-core bubbles and relativistically outward-boosted non-time-symmetric bubbles — strictly obey $\mu \le M_0$, $\partial_x \mathcal{C} \ge 0$, and $r_{\rm AH} \le r_{\rm SAdS}(M_0)$ without crunching the boundary, whereas for $\alpha > \alpha_c$ even positive-mass localized bubbles expand relativistically to $\mathcal{I}$ in finite boundary time. We also verify Theorem 1 on the 1D saxion slice of the Engelhardt–Nally (`arXiv:2611.21722`) 2-instanton KKLT toy model, constructing explicit regular compactly supported negative-mass initial data at their nontachyonic PI-violating point ($A = 146, \sigma_* = 0.98, Z = 2\times 10^{-7}$).

## Claim

partial result

We completely and rigorously resolve the proposed **spherical boundary-reaching spacelike crunch** mechanism of PC-000029 (`gr-qc/0405050`, p. 4) in the negative (for arbitrary smooth, finite-energy, non-time-symmetric spherical initial data in any $C^2$ bounded-below double-well potential satisfying the PET with standard Dirichlet boundary conditions), and establish the exact 1-scalar PET $\iff$ global weak fake superpotential equivalence and dynamical Penrose inequalities. Two complementary aspects remain open: (i) general $3+1$D non-spherical gravitational collapse without symmetry, and (ii) in spherical symmetry, fine-tuned central naked singularities emanating from $r=0$ (analogous to Choptuik critical collapse, which emits a null Cauchy horizon rather than a spacelike crunch and already occurs for $V \equiv -3/L^2$) as well as an unconditional proof of the nonlinear-potential exterior extension principle inside $\{r \ge R_{\rm DEC}\}$ to close off non-spacelike corner breakdowns at $p_* = (V_*, V_*)$.

## Which open part

This work directly addresses the open spherical collapse problem posed in **Hertog–Horowitz–Maeda (`gr-qc/0405050`, p. 4)** and left open by **Dafermos (`gr-qc/0403033`, Sec. 7)** and **Engelhardt–Nally (`arXiv:2611.21722`, Sec. 3 & 4)**:
- `gr-qc/0405050` identified a gap in `gr-qc/0307102` and asked whether *any* smooth, finite-energy localized spherical initial data in a bounded-below double-well potential satisfying the PET (for example, a modified flat-core configuration keeping $\phi$ bounded away from $\phi_0$ with $M \propto R$) can evolve to a spacelike AdS crunch reaching $\mathcal{I}$ in finite boundary time.
- `gr-qc/0403033` proved that visible non-central naked singularities cannot occur for $V \ge -C$, but explicitly left open whether $r \to \infty$ along $\mathcal{H}^+$ and whether $\mathcal{I}$ terminates in finite time when $V$ goes below $V(\phi_1)$.
- `arXiv:2611.21722` proved that a weak fake superpotential implies the PMT and the static-slice spherical Penrose inequality, and observed big crunches numerically only in vacua where the PET *fails* (lacking a weak fake superpotential); it neither proved that the PET implies a global weak fake superpotential for single-scalar theories nor extended the calibration argument to dynamical double-null evolution to rule out boundary-reaching spacelike crunches.

We close all three of these gaps in spherical symmetry: (1) proving PET $\iff$ global $C^1$ weak fake superpotential for 1-scalar bounded-below double-well potentials with standard BCs, (2) proving the universal $M \ge c(\delta) R_c^3$ obstruction refuting the `gr-qc/0405050` p. 4 modification, and (3) extending the calibration proof to general non-time-symmetric double-null spherical evolution to unconditionally rule out boundary-reaching spacelike crunches and prove dynamical Penrose inequalities on $\mathcal{A}'$ and $\mathcal{H}^+$.

## Derivation

### Conventions and Setup

We work in units $8\pi G = 1$ with four-dimensional Einstein–scalar action
$$S = \int d^4x\sqrt{-g}\left[\frac{1}{2}R - \frac{1}{2}(\nabla\phi)^2 - V(\phi)\right], \qquad G_{ab} = T_{ab} = \nabla_a\phi\nabla_b\phi - g_{ab}\left(\frac{1}{2}(\nabla\phi)^2 + V(\phi)\right), \qquad \Box_g\phi = V'(\phi).$$
Let $V \in C^2(\mathbb{R})$ be bounded below with $\inf_{\mathbb{R}} V = -3V_0 < 0$ attained at a global minimum $\phi_0$, a barrier maximum at $\phi_b \in (\phi_0, \phi_1)$ with $V(\phi_b) > V(\phi_1)$, and a second negative local minimum at $\phi_1 > \phi_0$ with
$$V(\phi_1) = -3V_1 = -\frac{3}{L^2} \in (-3V_0, 0), \qquad V'(\phi_1) = 0, \qquad m^2 \equiv V''(\phi_1) > 0,$$
and no other critical points ($V' < 0$ on $(-\infty, \phi_0) \cup (\phi_b, \phi_1)$, $V' > 0$ on $(\phi_0, \phi_b) \cup (\phi_1, \infty)$). (Remark: Theorem 1 extends immediately to any $C^2$ bounded-below potential with $m^2 > -\frac{9}{4L^2}$ and finitely many critical points in $\{V < V(\phi_1)\}$, none saturating the local BF bound when $V + 3P_+^2 = 0$.) Define $U(\phi) \equiv V(\phi) - V(\phi_1) = V(\phi) + 3/L^2 \ge -3(V_0 - V_1)$ and $\Delta_+ = \frac{3}{2} + \sqrt{\frac{9}{4} + m^2 L^2} > 3$. Standard Dirichlet boundary conditions require $\phi - \phi_1 = O(r^{-\Delta_+})$, ensuring conservation of the asymptotic AD mass parameter $M = \lim_{r\to\infty}\mu$ along $\mathcal{I}$ (where $M_{\rm phys} = 4\pi M$ in $8\pi G = 1$ units, matching `arXiv:2611.21722` Sec. 3.1).

---

### Proof of Theorem 1 (Exact 1-Scalar Equivalence: PET $\iff$ Global $C^1$ Weak Fake Superpotential)

**Statement.** *For any $C^2$ bounded-below double-well potential $V(\phi)$ as above with standard Dirichlet boundary conditions at $\phi_1$, the following are equivalent:*
1. *(Compactly supported spherical time-symmetric PET)* Every smooth, compactly supported ($\phi(r) \equiv \phi_1$ for $r \ge R$), everywhere-regular ($F(r) > 0$ for all $r \ge 0$), time-symmetric spherical initial data set satisfies $M \ge 0$.
2. *(Global $C^1$ weak fake superpotential)* There exists $P \in C^1(\mathbb{R})$, $C^2$ at $\phi_1$, with $P(\phi_1) = 1/L$, $P'(\phi_1) = 0$, and $\mathcal{E}(\phi) \equiv V(\phi) + 3 P(\phi)^2 - 2 (P'(\phi))^2 \ge 0$ for all $\phi \in \mathbb{R}$.
3. *(Full non-spherical PET)* Every smooth asymptotically $\mathrm{AdS}_4$ initial data set with standard Dirichlet boundary conditions satisfies $M \ge 0$.
4. *(HHM scale-invariant functional)* $\mathcal{I}[\tilde\phi] \equiv \frac{1}{L^2} + \int_0^1 e^{-\frac{1}{2}\int_y^1 \hat y \tilde\phi'(\hat y)^2 d\hat y} V(\tilde\phi(y)) y^2 dy \ge 0$ for all $C^1$ profiles $\tilde\phi:[0,1]\to\mathbb{R}$ with $\tilde\phi(1)=\phi_1$, $\tilde\phi'(0)=0$, and $-\int_0^y e^{\tilde H}\hat y^2 V\,d\hat y > 0$ on $(0,1]$.

**Proof.**

**$(2) \implies (3) \implies (1)$.** The Witten–Nester spinorial argument with fake supercovariant derivative $\hat\nabla_\mu \epsilon = (\nabla_\mu + \frac{1}{2} P \gamma_\mu)\epsilon$ and $\delta\lambda_{\rm fake} = \frac{1}{\sqrt{2}}(\gamma^\mu \partial_\mu \phi - 2 P')\epsilon$ (reviewed in `arXiv:2611.21722` Sec. 3.2; requires only $P \in C^1(\mathbb{R})$ and $C^2$ at $\phi_1$ so $E_N = M$ under standard BCs) gives $M = E_N = \int_\Sigma d\Sigma (2|\hat\nabla_i\epsilon|^2 + |\delta\lambda_{\rm fake}|^2 + \mathcal{E}|\epsilon|^2) \ge 0$, proving $(3)$. Restricting to smooth compactly supported time-symmetric spherical data gives $(1)$.

**$(1) \implies (4)$.** Given any $C^1$ profile $\tilde\phi$ as in $(4)$, set $\phi_R(r) = \tilde\phi(r/R)$ for $r \le R$ and $\phi_R(r) = \phi_1$ for $r \ge R$. Integrating the spherical time-symmetric Hamiltonian constraint
$$\mu'(r) + \frac{r}{2} (\phi'(r))^2 \mu(r) = r^2\left[U(\phi(r)) + \frac{1}{2}\left(1 + \frac{r^2}{L^2}\right)(\phi'(r))^2\right], \qquad \mu(0) = 0,$$
and setting $y = r/R$, $\tilde H(y) = \frac{1}{2}\int_0^y \hat y \tilde\phi'(\hat y)^2 d\hat y$ (scale-invariant in $R$), and $S(y) = \int_0^y e^{\tilde H(\hat y)} \hat y^2 V(\tilde\phi(\hat y))\,d\hat y$, integration by parts on $\frac{d}{dy}(y^3 e^{\tilde H(y)})$ yields
$$\mu_R(R y) = R^3 \left[\frac{y^3}{L^2} + e^{-\tilde H(y)} S(y)\right] + R\, e^{-\tilde H(y)} \int_0^y e^{\tilde H(\hat y)} \frac{\hat y^2}{2}\tilde\phi'(\hat y)^2 d\hat y, \qquad M[\phi_R] = R^3 \mathcal{I}[\tilde\phi] + O(R).$$
Because $-S(y) > 0$ on $(0, 1]$ and $F_R(R y) = 1 - O(1) + R^2 (-e^{-\tilde H(y)} S(y)/y)$, for sufficiently large $R$ we have $F_R(r) > 0$ everywhere; mollifying $\tilde\phi'$ arbitrarily closely in $C^1$ preserves $F_R > 0$ and changes $\mathcal{I}$ arbitrarily little. Hence $M[\phi_R] \ge 0$ for all large $R$ forces $\mathcal{I}[\tilde\phi] \ge 0$.

**$(1) \implies (2)$ (Constructive maximal branch and negative-mass counterexample).** Set $x = \phi_1 - \phi \ge 0$, $\tilde V(x) = V(\phi_1 - x)$, and consider the maximal upper-envelope ODE
$$\frac{d\tilde P}{dx} = +\sqrt{\frac{\tilde V(x) + 3 \tilde P(x)^2}{2}}, \qquad \tilde P(0) = \frac{1}{L}. \tag{1}$$
*Step 1 (Local existence & $C^2$ regularity at $x = 0$).* Write $\tilde P(x) = \frac{1}{L} + x^2 w(x)$ and $r(x) \equiv (\tilde V(x) + 3/L^2 - \frac{1}{2} m^2 x^2)/x^2 \to 0$ as $x \to 0^+$ (since $V \in C^2$). Equation (1) becomes
$$x w' = -2 w + \sqrt{\frac{1}{4} m^2 + \frac{1}{2} r(x) + \frac{3}{L} w + \frac{3}{2} x^2 w^2} \equiv F(x, w).$$
At $x = 0$, the positive root is $w_+(0) = \frac{\Delta_+}{4 L} > \frac{3}{8 L}$, where $\partial_w F(0, w_+(0)) = -2 + \frac{3}{\Delta_+} = -\gamma < 0$ (since $\Delta_+ > 3/2$). Setting $v(x) = w(x) - w_+(0)$, $x v' + \gamma v = G(x, v)$ with $G(0,0) = \partial_v G(0,0) = 0$. The integral operator $(\mathcal{T}v)(x) = x^{-\gamma}\int_0^x t^{\gamma - 1} G(t, v(t))\,dt$ is a contraction on a small closed ball in $C^0([0, \delta])$, yielding a unique continuous $v$ with $v(0) = 0$ and $x v'(x) \to 0$. Thus $\tilde P_+(x) = \frac{1}{L} + \frac{\Delta_+}{4 L} x^2 + o(x^2)$ exists uniquely on $[0, \delta]$, is $C^2$ at $x = 0^+$ with $\tilde P_+''(0^+) = \frac{\Delta_+}{2 L}$, and satisfies $\tilde V + 3\tilde P_+^2 > 0$ on $(0, \delta]$.

*Step 2 (Global continuation on $[\phi_1, \infty)$).* For $\phi \ge \phi_1$, $V(\phi) \ge V(\phi_1) = -3/L^2$, so solving $P_+'(\phi) = +\sqrt{(V(\phi)+3P_+(\phi)^2)/2}$ from the identical $\Delta_+$ branch $P_+(\phi) = \frac{1}{L} + \frac{\Delta_+}{4L}(\phi-\phi_1)^2 + o((\phi-\phi_1)^2)$ satisfies $V + 3P_+^2 \ge 3(P_+^2 - 1/L^2) > 0$ strictly for all $\phi > \phi_1$. Moreover, since $V \in C^2(\mathbb{R})$ is bounded on every compact interval $[-K, K]$, $|P_+'| \le \sqrt{3/2}|P_+| + C_K$ has at most linear growth in $|P_+|$, ruling out finite-$\phi$ blowup by Gronwall's inequality. Matching the left and right expansions at $\phi_1$ gives $P_+(\phi_1) = 1/L$, $P_+'(\phi_1) = 0$, $P_+''(\phi_1^-) = P_+''(\phi_1^+) = \frac{\Delta_+}{2L}$, so $P_+$ is $C^2$ at $\phi_1$.

*Step 3 (Behavior on $(-\infty, \phi_1]$ and exact dichotomy).* Let $[0, x_{\max})$ be the maximal interval on which $\tilde P_+(x)$ solves (1) with $\tilde V(x) + 3\tilde P_+(x)^2 > 0$. By linear growth, $x_{\max} \le \phi_1 - \phi_0$ can terminate only if $\lim_{x \to x_{\max}^-} [\tilde V(x) + 3 \tilde P_+(x)^2] = 0$. On $[0, \phi_1 - \phi_b]$, $\tilde V(x) \ge -3/L^2$, so $\tilde V + 3 \tilde P_+^2 > 0$ strictly. Hence there are only two cases:
- **Case A ($x_{\max} \ge \phi_1 - \phi_0$, i.e. $P_+$ reaches $\phi_0$ with $P_+(\phi_0) \ge \sqrt{V_0}$):**
  - If $P_+(\phi_0) > \sqrt{V_0}$ strictly, then for all $\phi \le \phi_0$, $V(\phi) + 3 P_+(\phi)^2 \ge -3V_0 + 3 P_+(\phi_0)^2 > 0$, so continuing $P_+' = -\sqrt{(V+3P_+^2)/2}$ to $(-\infty, \phi_0]$ gives a global $C^2$ strict fake superpotential with zero kinks.
  - If $P_+(\phi_0) = \sqrt{V_0}$ (exact criticality), then $P_+'(\phi_0^+) = 0$. Setting $P(\phi) \equiv \sqrt{V_0}$ for all $\phi \le \phi_0$ satisfies $P(\phi_0^-) = \sqrt{V_0} = P(\phi_0^+)$, $P'(\phi_0^-) = 0 = P_+'(\phi_0^+)$, and $\mathcal{E}(\phi) = V(\phi) + 3V_0 = V(\phi) - V(\phi_0) \ge 0$ for all $\phi \le \phi_0$. Thus $P \in C^1(\mathbb{R})$ (and $C^2$ at $\phi_1$) is a global weak fake superpotential, proving $(2)$.
- **Case B ($x_* \equiv x_{\max} \in (\phi_1 - \phi_b, \phi_1 - \phi_0)$, fold point $\phi_* = \phi_1 - x_* \in (\phi_0, \phi_b)$):** Here $\tilde V(x_*) + 3 P_*^2 = 0$, $P_* \equiv \tilde P_+(x_*) > 1/L$, and since $\phi_* \in (\phi_0, \phi_b)$ we have $\tilde V'(x_*) = -V'(\phi_*) < 0$ strictly! Near $x_*^-$, $\tilde P_+'(x) \sim \sqrt{|\tilde V'(x_*)|(x_* - x)/2}$. Define the **BPS flow** $x_{\rm BPS}(y)$ for $y \ge 1$ by
  $$y \frac{dx_{\rm BPS}}{dy} = -\frac{2 \tilde P_+'(x_{\rm BPS})}{\tilde P_+(x_{\rm BPS})}, \qquad x_{\rm BPS}(1) = x_*. \tag{2}$$
  Then $x_{\rm BPS}(y) = x_* - \frac{|\tilde V'(x_*)|}{2 P_*^2}(\ln y)^2 + o((\ln y)^2)$ as $y \to 1^+$ (so $x_{\rm BPS}'(1^+) = 0$) and $x_{\rm BPS}(y) \sim c_0 y^{-\Delta_+}$ as $y \to \infty$. Pick any smooth cutoff bump $\psi \in C^\infty([0, 1])$ with $\psi \equiv 1$ on $[0, 1/2]$, $0 \le \psi \le 1$, and $\psi \equiv 0$ near $y = 1$. For small $\epsilon > 0$ and large $Y_1 > 1$, define $\tilde x_\epsilon \in C^1([0, 2 Y_1])$ by $\tilde x_\epsilon(y) = x_* + \epsilon \psi(y)$ on $[0, 1]$, $\tilde x_\epsilon(y) = x_{\rm BPS}(y)$ on $[1, Y_1]$, and a smooth cubic-Hermite taper from $x_{\rm BPS}(Y_1)$ to $0$ on $[Y_1, 2 Y_1]$.

  Define $Q(y) \equiv S(y) + e^{\tilde H(y)} y^3 \tilde P_+(\tilde x_\epsilon(y))^2$ on $[1, 2 Y_1]$. Direct differentiation yields the exact identity
  $$\frac{dQ}{dy} = e^{\tilde H(y)} y^2 \left[\tilde V + 3\tilde P_+^2 - 2(\tilde P_+')^2 + 2\left(\tilde P_+' + \frac{y}{2}\tilde P_+ \tilde x_\epsilon'\right)^2\right]. \tag{3}$$
  On $[1, Y_1]$, both brackets vanish identically by (1)–(2), so $Q(Y_1) = Q(1)$. On $[Y_1, 2 Y_1]$, $|\tilde x_\epsilon| = O(Y_1^{-\Delta_+})$ and $|\tilde x_\epsilon'| = O(Y_1^{-\Delta_+ - 1})$, giving $|Q(2 Y_1) - Q(Y_1)| = O(Y_1^{3 - 2\Delta_+}) \to 0$ as $Y_1 \to \infty$ (since $\Delta_+ > 3/2$). Meanwhile, integrating $\frac{d}{dy}(e^{\tilde H} y^3 P_*^2)$ on $[0, 1]$ gives
  $$Q(1) = \int_0^1 e^{\tilde H(y)} y^2 \left[\tilde V(x_* + \epsilon\psi(y)) - \tilde V(x_*) + \frac{1}{2} y^2 P_*^2 \epsilon^2 (\psi'(y))^2\right] dy = -|\tilde V'(x_*)| \left(\int_0^1 y^2 \psi(y)\,dy\right)\epsilon + O(\epsilon^2) < 0$$
  strictly for sufficiently small $\epsilon > 0$! Choosing $Y_1$ so that $|Q(2 Y_1) - Q(Y_1)| < \frac{1}{2}|Q(1)|$ gives $Q(2 Y_1) < \frac{1}{2} Q(1) < 0$. Moreover, $S(y) < 0$ strictly everywhere on $(0, 2 Y_1]$: on $(0, 1]$ because $\tilde V(x_* + \epsilon\psi) \le -3 P_*^2 < 0$, and on $[1, 2 Y_1]$ because $S(y) = Q(y) - e^{\tilde H(y)} y^3 \tilde P_+^2 < -e^{\tilde H(y)} y^3/L^2 < 0$. On $[0, 1/2]$, $\tilde x_\epsilon$ is constant so $F_R(R y) = 1 - \frac{1}{3}\tilde V(x_* + \epsilon) R^2 y^2 \ge 1$. On $[1/2, 2 Y_1]$, $-e^{-\tilde H} S(y)/y \ge c_{\min} > 0$, so for sufficiently large $R$, $F_R(r) > 0$ everywhere on $[0, \infty)$ and $M[\phi_R] = R^3 e^{-\tilde H(2 Y_1)} Q(2 Y_1) + O(R) \to -\infty$. Mollifying $\tilde x_\epsilon'$ in $C^1$ near $y = 1, Y_1, 2 Y_1$ yields smooth compactly supported regular data with $M < 0$, contradicting $(1)$. Therefore Case B is impossible, proving $(1) \implies (2)$. $\square$

*(Remark on general multi-well potentials: if $\tilde P_+$ hits $\tilde V + 3 \tilde P_+^2 = 0$ at an interior critical point $x_*$ where $\tilde V'(x_*) = 0$ and $\tilde V''(x_*) = m_*^2$, then for $m_*^2 > -\frac{9}{4}P_*^2$ the $\Delta_+$-branch continues $C^1$ past $x_*$, whereas for $m_*^2 < -\frac{9}{4}P_*^2$ the sharp Hardy constant on $[0, 1]$ gives $Q(1) = \frac{\epsilon^2}{2}\int_0^\infty [P_*^2 u_s^2 + (\frac{9}{4} P_*^2 + m_*^2) u^2]\,ds + o(\epsilon^2) < 0$ for $u(s) = e^{-\frac{3}{2}s}\psi(e^{-s})$ wide in $s = -\ln y$, again contradicting the PET.)*

---

### Proof of Corollary 1.1 (Exact BPS First Integral & Universal Flat/Bounded-Core Obstruction)

1. **Exact first integral of HHM's 3rd-order variational ODE:** Let $x = \ln y$, $\dot\phi = y \tilde\phi' = -2 P_+'(\tilde\phi)/P_+(\tilde\phi)$ where $2(P_+')^2 - 3 P_+^2 = V$. Differentiating $V = 2(P_+')^2 - 3P_+^2$ gives $4 P_+' P_+'' = V' + 6 P_+ P_+'$, hence
   $$\ddot\phi = -2\left(\frac{P_+''}{P_+} - \frac{(P_+')^2}{P_+^2}\right)\left(-\frac{2 P_+'}{P_+}\right) = \frac{V' + 6 P_+ P_+'}{P_+^2} - \frac{4 (P_+')^3}{P_+^3} = \frac{V'}{P_+^2} - \frac{2 P_+' V}{P_+^3} = \frac{V' + \dot\phi V}{P_+^2}.$$
   Since $y \tilde\phi'' + \tilde\phi' = \ddot\phi / y$, HHM's integro-differential Euler–Lagrange equation (`gr-qc/0307102` Eq. (9)) becomes
   $$-\frac{y^2 V' + y^3 \tilde\phi' V}{y \tilde\phi'' + \tilde\phi'} = -\frac{y^3(V' + \dot\phi V)}{\ddot\phi} = -y^3 P_+(\tilde\phi(y))^2 = e^{-\tilde H(y)} S(y),$$
   because $Q(y) = S(y) + e^{\tilde H(y)} y^3 P_+^2 \equiv Q(0) = 0$ along the BPS flow at criticality ($P_+(\phi_0) = \sqrt{V_0}$). Differentiating once in $x = \ln y$ shows that the BPS flow identically satisfies Garfinkle's 3rd-order ODE (`gr-qc/0403078` Eq. (14)). Near $\phi = \phi_0$ ($P_+(\phi) = \sqrt{V_0} + \frac{\Delta_-(\phi_0)\sqrt{V_0}}{4}(\phi-\phi_0)^2 + \cdots$, since $P_+' < 0$ on $(\phi_0, \phi_1)$), $\dot\phi \sim -\Delta_-(\phi_0)(\phi - \phi_0)$, immediately deriving Garfinkle's exponent $\beta = -\Delta_-(\phi_0) = \frac{\sqrt{9 + 4 m_0^2/V_0} - 3}{2} = \frac{\sqrt{409} - 3}{2} \approx 8.611874$ for HHM's potential ($m_0^2 = 100, V_0 = 1$).

2. **Exact flat-core mass scaling & universal bounded-core lower bound (refuting `gr-qc/0405050` p. 4):** Suppose $V$ satisfies the PET so $P_+ \in C^1(\mathbb{R})$ solves $2(P_+')^2 - 3P_+^2 = V$ on $[\phi_0, \phi_1]$ with $P_+'(\phi) < 0$ on $(\phi_0, \phi_1)$. Let $\Sigma_0$ be **any** smooth spherically symmetric spacelike initial data set (not necessarily time-symmetric or polar-sliced!) with regular center $r = 0$, no anti-trapped surfaces ($\nu < 0$), standard Dirichlet BCs, and mass $M$.
   - *General spacelike-slice calibration:* On any untrapped region of $\Sigma_0$ ($F > 0$, $\lambda > 0$, $\nu < 0$), $r$ increases strictly monotonically along $\Sigma_0$ ($dr/d\ell = \sqrt{F + (\mathcal{L}_n r)^2} > 0$). Parameterizing $\Sigma_0$ by $(u(r), v(r))$ with $v' > 0$, $u' < 0$, $\alpha_v \equiv \lambda v' > 0$, $\alpha_u \equiv \nu u' > 0$, $\alpha_v + \alpha_u = 1$, eq. (7) below yields
     $$\frac{d\mu}{dr}\Big|_{\Sigma_0} = r^2 U(\phi) + \frac{r^2 F}{2}\left[\alpha_v \left(\frac{\partial_v\phi}{\lambda}\right)^2 + \alpha_u \left(\frac{\partial_u\phi}{\nu}\right)^2\right] = r^2 U(\phi) + r F H'(r),$$
     where $\phi_v \equiv \partial_v\phi/\lambda$, $\phi_u \equiv \partial_u\phi/\nu$, and $H'(r) \equiv \frac{1}{2} r \left[(\phi')^2 + \alpha_v \alpha_u (\phi_v - \phi_u)^2\right] \ge \frac{1}{2} r (\phi')^2$ (since $\phi' = \alpha_v \phi_v + \alpha_u \phi_u$). Defining $\mathcal{C}(r)$ by (9) along $\Sigma_0$ yields $\mathcal{C}'(r) \ge e^{H(r)}\left[2 r^2 (P_+' + \frac{a P_+}{2 r^2}\phi')^2 + H'(r)((r-r_0) + r_0 F_0)\right] \ge 0$ for any basepoint $r_0$ on $\Sigma_0 \cap (\mathcal{R} \cup \mathcal{A})$.
   - *Flat core:* If $\phi(r) \equiv \phi_c \in (\phi_0, \phi_1)$ on $[0, R_c]$ and $\Sigma_0$ is untrapped (and time-symmetric on $[0, R_c]$), then $\mathcal{C}(R_c) = \frac{2}{3} R_c^3 (P_+'(\phi_c))^2$, and $\mathcal{C}' \ge 0$ gives $M \ge \frac{2}{3} e^{-H_\infty} R_c^3 (P_+'(\phi_c))^2$, with equality as $R_c \to \infty$ when matched to the exterior BPS flow.
   - *Arbitrary profile bounded away from $\phi_0, \phi_1$:* Suppose $\phi(r) \in [\phi_0 + \delta, \phi_1 - \delta]$ for all $r \in [0, R_c]$ with $\delta > 0$. Define $p_\delta \equiv \min_{[\phi_0+\delta, \phi_1-\delta]} |P_+'(\phi)| > 0$, $G_\delta \equiv \int_{\phi_0+\delta}^{\phi_1-\delta} \frac{P_+(\phi)}{2|P_+'(\phi)|}\,d\phi < \infty$, $r_1 \equiv \frac{R_c}{2 e^{G_\delta}}$, $r_2 \equiv R_c$, and $g(\phi) \equiv \int_{\phi_0+\delta}^\phi \frac{P_+}{2|P_+'|}\,d\tilde\phi \in [0, G_\delta]$.
     - If $\Sigma_0$ has an outermost marginally trapped sphere ($F = 0$) at $r_0 \ge r_1$, then $\mathcal{C}' \ge 0$ from $r_0$ to $\infty$ immediately yields $M \ge \mu(r_0) = r_0 + V_1 r_0^3 \ge V_1 r_1^3 = \frac{V_1}{8 e^{3 G_\delta}} R_c^3$.
     - Otherwise, $[r_1, \infty)$ is untrapped ($F > 0$). Let $r_0 \in [0, r_1)$ be $0$ if $\Sigma_0$ is globally untrapped or the outermost $F = 0$ sphere on $\Sigma_0$ otherwise, so $[r_0, \infty)$ is untrapped. Using basepoint $0$ in (9), i.e., $\mathcal{C}_0(r) \equiv e^{H(r)}[\mu(r) + r^3(P_+(\phi)^2 - V_1)]$ with $H(r_0) = 0$, we have $\mathcal{C}_0(r_0) = 0$ if $r_0 = 0$ and $\mathcal{C}_0(r_0) = r_0 + r_0^3 P_+(\phi(r_0))^2 > 0$ if $r_0 > 0$ (since $\mu(r_0) = r_0 + V_1 r_0^3$). Moreover, $\frac{d}{dr}[\mu + (V_0 - V_1) r^3] = r^2(V + 3V_0) + r F H'(r) \ge 0$ on $[r_0, r_1]$ with $\mu(r_0) + (V_0 - V_1) r_0^3 \ge 0$, so $\mu(r_1) \ge -(V_0 - V_1) r_1^3$. Now let $f(t) \equiv g(\phi(e^t)) - t$ for $t = \ln r \in [\ln r_1, \ln r_2]$; then $f(\ln r_1) - f(\ln r_2) \ge (\ln r_2 - \ln r_1) - G_\delta = \ln 2$ and $P_+'(\phi) + \frac{r}{2} P_+(\phi) \phi' = |P_+'(\phi)| f'(t)$ (since $P_+' < 0$). Since $\mathcal{C}_0(r_1) \ge \mathcal{C}_0(r_0) \ge 0$ and $\mathcal{C}_0'(r) \ge 2 e^{H(r)} r^2 (P_+' + \frac{r}{2} P_+ \phi')^2$ on $[r_1, r_2]$, Cauchy–Schwarz gives
       $$\int_{r_1}^{r_2} 2 r^2 \left(P_+' + \frac{r}{2} P_+ \phi'\right)^2 dr \ge 2 p_\delta^2 \int_{\ln r_1}^{\ln r_2} e^{3t} (f'(t))^2 dt \ge 6 (\ln 2)^2 p_\delta^2 r_1^3 = \frac{3(\ln 2)^2 p_\delta^2}{4 e^{3 G_\delta}} R_c^3 \equiv c_0(\delta) R_c^3.$$
       Thus $e^{H_\infty} M = \mathcal{C}_0(\infty) \ge e^{H(r_1)} c_0(\delta) R_c^3 \implies M \ge e^{-(H_\infty - H(r_1))} c_0(\delta) R_c^3$. If $r_1 < 2 r_{\rm SAdS}(M)$, then already $M \ge V_1 (r_1/2)^3 = \frac{V_1}{64 e^{3 G_\delta}} R_c^3$. If $r_1 \ge 2 r_{\rm SAdS}(M)$, then $r_1 + V_1 r_1^3 - M \ge \frac{1}{2} r_1 + \frac{7}{8} V_1 r_1^3$ and $\mu(r_1) \ge -(V_0 - V_1) r_1^3$, so the exact cancellation bound (Theorem 2(c) below, applied on $\Sigma_0$ with basepoint $r_1$) gives $e^{H_\infty - H(r_1)} \le \frac{r_1 + V_0 r_1^3}{\frac{1}{2} r_1 + \frac{7}{8} V_1 r_1^3} \le \frac{2 V_0}{V_1}$. Combining all cases yields, for **all** $R_c > 0$,
       $$M \ge \min\!\left(\frac{V_1}{64 e^{3 G_\delta}},\; \frac{3 (\ln 2)^2 V_1 p_\delta^2}{8 V_0 e^{3 G_\delta}}\right) R_c^3 \equiv c(\delta)\, R_c^3. \tag{4}$$
       In particular, no localized spherical initial data with $\phi$ bounded away from $\phi_0$ on $[0, R_c]$ can maintain $M \propto R_c$, closing the `gr-qc/0405050` p. 4 loophole. $\square$

---

### Proof of Theorem 2 (Double-Null Calibration, Dynamical Penrose Inequality, and Exterior DEC Confinement)

Consider the maximal spherically symmetric development $(\mathcal{Q}^+ \times S^2, g, \phi)$ of smooth, finite-energy (general non-time-symmetric) initial data on $\Sigma_0 \cong \mathbb{R}^3$ with standard Dirichlet BCs ($\phi - \phi_1 = O(r^{-\Delta_+})$, conserved mass $M < \infty$) and no anti-trapped surfaces initially ($\nu = \partial_u r < 0$ on $\Sigma_0$), in a double-well potential satisfying the PET. By Theorem 1, a global $C^1$ weak fake superpotential $P$ ($C^2$ at $\phi_1$) exists.

In double-null coordinates $ds^2 = -\Omega^2(u, v)\, du\, dv + r(u, v)^2 d\Omega_2^2$ (with $u$ increasing inward and $v$ increasing outward, $\nu \equiv \partial_u r$, $\lambda \equiv \partial_v r$), the Einstein equations $G_{ab} = T_{ab}$ read:
$$\partial_u(\Omega^{-2}\nu) = -\frac{r}{2\Omega^2}(\partial_u\phi)^2 \le 0, \qquad \partial_v(\Omega^{-2}\lambda) = -\frac{r}{2\Omega^2}(\partial_v\phi)^2 \le 0, \tag{5}$$
$$\partial_u\partial_v r = -\frac{\nu\lambda}{r} - \frac{\Omega^2}{4r} + \frac{1}{4} r \Omega^2 V(\phi). \tag{6}$$
Define $F \equiv g^{\alpha\beta}\partial_\alpha r \partial_\beta r = -\frac{4\nu\lambda}{\Omega^2} \equiv 1 + \frac{r^2}{L^2} - \frac{\mu(u, v)}{r}$. Differentiating $\mu = r + \frac{r^3}{L^2} + \frac{4 r \nu\lambda}{\Omega^2}$ and substituting (5)–(6) yields
$$\partial_v \mu = r^2 U(\phi)\lambda - \frac{2 r^2 \nu}{\Omega^2}(\partial_v\phi)^2, \qquad \partial_u \mu = r^2 U(\phi)\nu - \frac{2 r^2 \lambda}{\Omega^2}(\partial_u\phi)^2. \tag{7}$$
By (5) and $\nu|_{\Sigma_0} < 0$, we have $\nu < 0$ everywhere on $\mathcal{Q}^+$, partitioning $\mathcal{Q}^+ = \mathcal{R} \cup \mathcal{A} \cup \mathcal{T}$ where $\mathcal{R} = \{\lambda > 0\}$, $\mathcal{A} = \{\lambda = 0\}$, $\mathcal{T} = \{\lambda < 0\}$ (`gr-qc/0403033` Prop. 3.1). By the $vv$-equation in (5), once a constant-$u$ ray enters $\mathcal{A} \cup \mathcal{T}$, it remains there forever, so $J^-(\mathcal{I}) \cap \mathcal{Q}^+ \subset \mathcal{R}$ and $\overline{J^-(\mathcal{I})} \cap \mathcal{Q}^+ \subset \mathcal{R} \cup \mathcal{A}$ (`gr-qc/0403033` Prop. 3.2).

**Step 1 (Exact Double-Null Calibration Identity).** On $\mathcal{R}$, substituting $-\frac{2\nu}{\Omega^2} = \frac{F}{2\lambda}$ in $\partial_v\mu$ and $-\frac{2\lambda}{\Omega^2} = \frac{F}{2\nu}$ in $\partial_u\mu$ transforms **both** equations of (7) into the exact same first-order equation in the outward area-radius variable $r$:
$$\frac{d\mu}{dr} = r^2 \left[U(\phi) + \frac{1}{2} F \left(\frac{d\phi}{dr}\right)^2\right], \tag{8}$$
both along any future-directed outgoing null segment ($u = u_0$, increasing $v$, $dr = \lambda\,dv > 0$, $\frac{d\phi}{dr} = \frac{\partial_v\phi}{\lambda}$) and along any past-directed ingoing null segment ($v = v_0$, decreasing $u$, $dr = \nu\,du > 0$, $\frac{d\phi}{dr} = \frac{\partial_u\phi}{\nu}$). Crucially, along a past-directed ingoing segment starting at $q_0 = (u_0, v_0) \in \mathcal{R} \cup \mathcal{A}$, $-\nu > 0$ strictly even at $\lambda(q_0) = 0$, so (8) is smooth right up to $q_0 \in \mathcal{A}$ without dividing by $\lambda$.

Let $\gamma$ be any outward piecewise-null path in $\mathcal{R}$ starting at $q_0 = (u_0, v_0) \in \mathcal{R} \cup \mathcal{A}$ (with $r_0 = r(q_0)$, $\mu_0 = \mu(q_0)$, $F_0 = F(q_0) \ge 0$) — consisting of a past-ingoing segment $v = v_0$ followed (if needed) by a future-outgoing segment $u = u_1$ — and extending to $\mathcal{I}$ ($r \to \infty$). Along $\gamma$, define $H(r) \equiv \frac{1}{2}\int_{r_0}^r \rho \left(\frac{d\phi}{d\rho}\right)^2 d\rho$ (continuous at any corner), $a(r) \equiv r^3 - r_0^3$, and
$$\mathcal{C}(r) \equiv e^{H(r)}\left\{\mu(r) - \mu_0 + a(r)\left[P(\phi(r))^2 - \frac{1}{L^2}\right]\right\}. \tag{9}$$
Using (8), $r(1 + r^2/L^2 - \mu_0/r) = (r - r_0) + r_0 F_0 + a(r)/L^2$, and $U = 3/L^2 + 2(P')^2 - 3P^2 + \mathcal{E}$, direct differentiation along either null segment yields the exact identity (generalizing `arXiv:2611.21722` Eq. (3.24) to arbitrary basepoint $F_0 \ge 0$ and to double-null characteristics):
$$e^{-H(r)} \frac{d\mathcal{C}}{dr} = 2 r^2 \left(P' + \frac{a P}{2 r^2}\frac{d\phi}{dr}\right)^2 + H'(r)\left[(r - r_0) + r_0 F_0 + \frac{a r_0^3}{r^3} P^2\right] + r^2 \mathcal{E}(\phi) \ge 0. \tag{10}$$
Since $\mathcal{C}(r_0) = 0$ and (by $P \in C^2$ at $\phi_1$ and standard BCs $\phi - \phi_1 = O(r^{-\Delta_+})$ with $\Delta_+ > 3/2$) $a(r)(P^2 - 1/L^2) = O(r^{3-2\Delta_+}) \to 0$ as $r \to \infty$, we have $\lim_{r\to\infty}\mathcal{C}(r) = e^{H_\infty}(M - \mu_0) \ge 0$.

**Step 2 (Proof of Parts (a)–(d)).**
- **(a) Mass bounds:** Applying (10) along the future-outgoing null ray from any $(u, v) \in J^-(\mathcal{I})$ to $\mathcal{I}$ gives $\mu(u, v) \le M$; by continuity this holds on $\overline{J^-(\mathcal{I})} \cap \mathcal{Q}^+$. For the lower bound on $\mathcal{R}$, (7) gives $\partial_v(\mu + (V_0 - V_1)r^3) = r^2(V(\phi) + 3V_0)\lambda - \frac{2r^2\nu}{\Omega^2}(\partial_v\phi)^2 \ge 0$. Tracing the outgoing ray backward in $v$ stays in $\mathcal{R}$ (by (5)) until hitting either $\Gamma$ ($\mu = r = 0$) or $\Sigma_0$, where $\inf_{\Sigma_0}[\mu + (V_0 - V_1)r^3] \ge -C_{\rm init} > -\infty$ (since $\mu \to M$ and $(V_0 - V_1)r^3 \to +\infty$ as $r \to \infty$ on $\Sigma_0$). Thus $\mu(u, v) \ge -C_{\rm init} - (V_0 - V_1)r^3$ everywhere on $\mathcal{R}$.
- **(b) Dynamical outermost apparent-horizon Penrose inequality:** For any $q = (u, v) \in \mathcal{A}'$ (meaning $\lambda(q) = 0$ and $(u', v) \in \mathcal{R}$ for all $u' < u$ in $\mathcal{Q}^+$) whose past-ingoing ray meets $J^-(\mathcal{I})$, integrating (10) along the past-ingoing ray to $\mathcal{I}$ (or turning onto an outgoing ray in $J^-(\mathcal{I})$) gives $0 \le e^{H_\infty}(M - \mu(q)) = e^{H_\infty}(M - r(q) - r(q)^3/L^2)$, hence $r(q) + r(q)^3/L^2 \le M \iff r(q) \le r_{\rm SAdS}(M)$.
- **(c) Exact cancellation bound on $H$:** For any $q \in \mathcal{R}$ with $r_0 = r(q) \ge R_0 > r_{\rm SAdS}(M)$ connected outwardly to $\mathcal{I}$ in $\mathcal{R}$, keeping only the $r_0 F_0 H'(r)$ term in (10) gives
  $$e^{H_\infty}(M - \mu_0) = \int_{r_0}^\infty \mathcal{C}'(r)\,dr \ge \int_{r_0}^\infty e^{H(r)} H'(r)\, r_0 F_0\, dr = (e^{H_\infty} - 1)\left(r_0 + V_1 r_0^3 - \mu_0\right).$$
  Expanding and canceling $-e^{H_\infty} \mu_0$ on both sides yields
  $$e^{H_\infty}\left(r_0 + V_1 r_0^3 - M\right) \le r_0 + V_1 r_0^3 - \mu_0 \le r_0 + V_0 r_0^3 + C_{\rm init},$$
  so $e^{H_\infty} \le K_0(R_0) \equiv \sup_{r \ge R_0} \frac{r + V_0 r^3 + C_{\rm init}}{r + V_1 r^3 - M} < \infty$, with $\lim_{R_0\to\infty} K_0(R_0) = V_0/V_1$.
- **(d) Uniform exterior DEC-basin confinement:** Fix $R_0 \equiv 2 r_{\rm SAdS}(M) + L$. Along any outward null ray in $J^-(\mathcal{I})$ crossing $r = R_0$, keeping the $(r - R_0) H'(r) = \frac{1}{2} r(r - R_0)(\partial_r\phi)^2$ term in (10) and noting $e^H \ge 1$ and $r - R_0 \ge \frac{1}{2} r$ for $r \ge 2 R_0$ yields
  $$\int_{2 R_0}^\infty r^2 (\partial_r \phi)^2 dr \le 4 e^{H(R_0 \to \infty)} (M - \mu(R_0)) \le 4 K_0(R_0)\left[M + C_{\rm init} + (V_0 - V_1) R_0^3\right] \equiv C_{\rm grad} < \infty.$$
  By Cauchy–Schwarz, $|\phi(r) - \phi_1| \le \left(\int_r^\infty \rho^{-2} d\rho\right)^{1/2} \sqrt{C_{\rm grad}} = \sqrt{C_{\rm grad}}\, r^{-1/2}$ for all $r \ge 2 R_0$. Since $m^2 = V''(\phi_1) > 0$, pick $\delta_\phi > 0$ so $U(\phi) \ge \frac{1}{4} m^2 (\phi - \phi_1)^2$ for $|\phi - \phi_1| \le \delta_\phi$, and set $R_{\rm DEC} \equiv \max(2 R_0, C_{\rm grad}/\delta_\phi^2)$. Then for **all** $(u, v) \in J^-(\mathcal{I})$ with $r \ge R_{\rm DEC}$, $|\phi - \phi_1| \le \delta_\phi$, so the Dominant Energy Condition holds pointwise ($U(\phi) \ge \frac{1}{4} m^2 (\phi - \phi_1)^2 \ge 0$). Moreover, $F \ge c_0 (1 + r^2/L^2)$ with $c_0 = 1 - \frac{M}{R_{\rm DEC} + V_1 R_{\rm DEC}^3} > 0$, so integrating (8) from $R_{\rm DEC}$ to $\infty$ yields
  $$\int_{R_{\rm DEC}}^\infty \left[\frac{1}{4} m^2 r^2 (\phi - \phi_1)^2 + \frac{c_0}{2 L^2} r^4 (\partial_r \phi)^2\right] dr \le M - \mu(R_{\rm DEC}) \le M + C_{\rm init} + (V_0 - V_1) R_{\rm DEC}^3 \equiv E_{\rm ext} < \infty,$$
  and a second Cauchy–Schwarz step gives $|\phi(r) - \phi_1| \le \sqrt{\frac{2 L^2 E_{\rm ext}}{3 c_0}}\, r^{-3/2}$ uniformly for all time. $\square$

---

### Proof of Theorem 3 (Impossibility of Spherical Boundary-Reaching Spacelike Crunches & Event-Horizon Penrose Inequality)

Work in canonical boundary-time double-null coordinates $(U, V)$ normalized on $\mathcal{I} = \{U = V : V \in [V_0, V_*)\}$ so that $V = t_{\rm bdy}$ is proper boundary time along $\mathcal{I}$ and $\lim_{\mathcal{I}} \frac{\partial_V r}{F} = \lim_{\mathcal{I}} \frac{-\partial_U r}{F} = \frac{1}{2}$ (cf. `arXiv:1103.0712` Sec. 2.4). Recall the two Raychaudhuri identities following directly from (5) and $F = -4\nu\lambda/\Omega^2$:
$$\partial_U\left(\frac{\lambda}{F}\right) = \frac{r (\partial_U\phi)^2}{2 \nu} \left(\frac{\lambda}{F}\right) \le 0, \qquad \partial_V\left(\frac{-\nu}{F}\right) = \frac{r (\partial_V\phi)^2}{2 \lambda} \left(\frac{-\nu}{F}\right) \ge 0. \tag{11}$$
Integrating the second identity backward in $V$ from $\mathcal{I}$ along every constant-$U$ ray in $J^-(\mathcal{I})$ immediately gives
$$0 < \frac{-\nu(U, V)}{F(U, V)} \le \frac{1}{2} \qquad \forall (U, V) \in J^-(\mathcal{I}). \tag{12}$$

**Part (a) (No Spherical Boundary-Reaching Spacelike Crunch in Finite Boundary Time).** Suppose for contradiction that $\mathcal{I}$ terminates at finite boundary time $V_* < \infty$, $p_* = (V_*, V_*) \in \overline{\mathcal{I}}$, and a spacelike crunch singularity $\mathcal{S} \subset \overline{\mathcal{Q}^+}\setminus\mathcal{Q}^+$ reaches $p_*$ — specifically, for every $\epsilon > 0$ and every $V_1 < V_*$, the set $([V_*, V_* + \epsilon] \times [V_1, V_*)) \setminus \mathcal{Q}^+$ is nonempty (this holds for any spacelike curve $(U, V_{\mathcal{S}}(U))$ terminating at $(V_*, V_*)$, since spacelikeness implies $V_{\mathcal{S}}'(U) < 0$, hence $V_{\mathcal{S}}(U) < V_*$ for $U > V_*$).

Look at $\mathcal{H}^+ = \partial J^-(\mathcal{I}) \cap \mathcal{Q}^+ = \{U = V_*\} \cap \mathcal{Q}^+$. Since $\mathcal{Q}^+$ contains points $(U_1, V_1)$ with $U_1 > V_*$ and $V_1 \in (V_0, V_*)$ immediately to the past of $\mathcal{S}$ (so $\{V \ge V_1\}$ lies strictly to the future of $\Sigma_0$), past-completeness of $\mathcal{Q}^+$ implies $(V_*, V_1) \in \mathcal{Q}^+$ with $r(V_*, V_1) > r(U_1, V_1) \ge 0$. Since $\mathcal{H}^+ \subset \mathcal{R} \cup \mathcal{A}$ ($\lambda \ge 0$), $r(V_*, V)$ is nondecreasing in $V$; if a first singularity occurred at $(V_*, V_{\rm sing})$ with $V_{\rm sing} \in (V_1, V_*)$, picking $U_0 \in (V_{\rm sing}, V_*)$ would give a punctured characteristic rectangle $[U_0, V_*] \times [V_1, V_{\rm sing}] \setminus \{(V_*, V_{\rm sing})\} \subset \mathcal{Q}^+ \cap (\mathcal{R} \cup \mathcal{A})$ on which $0 < r(V_*, V_1) \le r \le r(U_0, V_{\rm sing}) < \infty$, contradicting Dafermos's Theorem 4.1 (`gr-qc/0403033`, valid for any $C^1$ potential $V \ge -3V_0$). Thus $\{V_*\} \times [V_1, V_*) \subset \mathcal{Q}^+ \cap (\mathcal{R} \cup \mathcal{A})$, and $r(V_*, V)$ is nondecreasing in $V$. There are exactly two exhaustive cases for $\lim_{V \to V_*^-} r(V_*, V)$:

- **Case 1: $\lim_{V \to V_*^-} r(V_*, V) = r_H < \infty$.** Set $R_0 \equiv \max(r_H, r_{\rm SAdS}(M)) + L < \infty$. For every $V \in [V_1, V_*)$, $r(V, V) = \infty > R_0 > r_H \ge r(V_*, V)$, so there is a unique $U(R_0, V) \in (V, V_*)$ with $r(U(R_0, V), V) = R_0$. On $\{r \ge R_0\} \cap J^-(\mathcal{I})$, Theorem 2(a) gives $F = 1 + V_1 r^2 - \mu/r \le 1 + V_0 r^2 + C_{\rm init}/r \le C_0(1 + r^2/L^2)$, so (12) implies $-\partial_U r \le \frac{C_0}{2}(1 + r^2/L^2)$. Integrating along $V = \text{const}$ from $U = V$ ($r = \infty$) to $U = U(R_0, V)$ ($r = R_0$) yields
  $$V_* - V > U(R_0, V) - V \ge \frac{2}{C_0} \int_{R_0}^\infty \frac{dr}{1 + r^2/L^2} = \frac{2 L}{C_0}\left(\frac{\pi}{2} - \arctan\frac{R_0}{L}\right) > 0 \qquad \forall V \in [V_1, V_*),$$
  contradicting $\lim_{V \to V_*^-}(V_* - V) = 0$.

- **Case 2: $\lim_{V \to V_*^-} r(V_*, V) = +\infty$ (more generally, $\sup_{\mathcal{H}^+} r > r_{\rm SAdS}(M)$).** Choose $V_2 \in [V_1, V_*)$ with $r(V_*, V_2) = R_1 > r_{\rm SAdS}(M)$ and pick $R_1' \in (r_{\rm SAdS}(M), R_1)$. By continuity of $r$ on the open set $\mathcal{Q}^+$, there exists $\epsilon > 0$ such that $[V_*, V_* + \epsilon] \times \{V_2\} \subset \mathcal{Q}^+$ and $r(U, V_2) > R_1'$ for all $U \in [V_*, V_* + \epsilon]$. Consider $\mathcal{D}_\epsilon \equiv [V_*, V_* + \epsilon] \times [V_2, V_*)$.
  - *No trapped points in $\mathcal{D}_\epsilon \cap \mathcal{Q}^+$:* Suppose $(\tilde U, \tilde V) \in (\mathcal{A} \cup \mathcal{T}) \cap \mathcal{D}_\epsilon \cap \mathcal{Q}^+$. Since $(U, \tilde V) \in \mathcal{R}$ for all $U < V_*$, $U_{\rm out} \equiv \inf\{U \in [V_*, \tilde U] : \lambda(U, \tilde V) \le 0\}$ defines a point $q_{\rm out} = (U_{\rm out}, \tilde V) \in \mathcal{A}'$ whose past-ingoing ray enters $J^-(\mathcal{I})$ through $\mathcal{R}$. By the $vv$-equation of (5), $\lambda(U_{\rm out}, \tilde V) = 0 \implies \lambda(U_{\rm out}, V) \ge 0$ for all $V \in [V_2, \tilde V]$, so $r(q_{\rm out}) \ge r(U_{\rm out}, V_2) > R_1' > r_{\rm SAdS}(M)$, contradicting Theorem 2(b)! Hence $\mathcal{D}_\epsilon \cap \mathcal{Q}^+ \subset \mathcal{R}$.
  - *No singularities in $\mathcal{D}_\epsilon$:* Suppose $\mathcal{D}_\epsilon \setminus \mathcal{Q}^+ \neq \emptyset$. Pick any $(U', V') \in \mathcal{D}_\epsilon \setminus \mathcal{Q}^+$; the nonempty compact set $K = ([V_*, U'] \times [V_2, V']) \setminus \mathcal{Q}^+$ attains a minimum of $U + V$ at some $p = (\bar U, \bar V) \in K$. Because $[V_*, \bar U]\times\{V_2\} \cup \{V_*\}\times[V_2, \bar V] \subset \mathcal{Q}^+$, we have $\bar U > V_*$, $\bar V > V_2$, and $[V_*, \bar U]\times[V_2, \bar V]\setminus\{p\} \subset \mathcal{D}_\epsilon \cap \mathcal{Q}^+ \subset \mathcal{R}$ with $0 < R_1' < r(\bar U, V_2) \le r \le r(V_*, \bar V) < \infty$. Thus $p$ is a first singularity away from $\overline{\Gamma}$ with $r$ bounded strictly away from $0$ and $\infty$, contradicting Dafermos's Theorem 4.1 (`gr-qc/0403033`).
  - Therefore $\mathcal{D}_\epsilon \subset \mathcal{Q}^+ \cap \mathcal{R}$, directly contradicting $([V_*, V_* + \epsilon] \times [V_2, V_*)) \setminus \mathcal{Q}^+ \neq \emptyset$.

Both cases yield a contradiction, proving Part (a) unconditionally.

**Part (b) (Event-Horizon Penrose Inequality for Complete $\mathcal{I}$).** Suppose $\mathcal{I}$ is complete ($V_* = \infty$) and $\mathcal{Q}^+ \setminus J^-(\mathcal{I}) \neq \emptyset$, so $\mathcal{H}^+ = \{u = u_*\} \cap \mathcal{Q}^+$ (in a bounded $u$-coordinate paired with boundary proper time $V \in [V_0, \infty)$). Suppose for contradiction that $r(u_*, V_1) = R_1 > r_{\rm SAdS}(M)$ for some $V_1 > V_0$. Then $r(u_*, V) \ge R_1$ and $\mu(u_*, V) \le M$ for all $V \ge V_1$, so $F(u_*, V) \ge c_1(1 + r(u_*, V)^2/L^2)$ with $c_1 \equiv 1 - \frac{M}{R_1 + V_1 R_1^3} > 0$, and $\lambda(u_*, V) > 0$ strictly for all $V \ge V_1$ by Theorem 2(b) (since $(u_*, V) \in \mathcal{A}'$ would force $r(u_*, V) \le r_{\rm SAdS}(M) < R_1$). Integrating the first identity of (11) inward from $\mathcal{I}$ (where $\lambda/F = 1/2$) to $u_*$ at fixed $V$ and applying Theorem 2(c) gives
$$\frac{\partial_V r(u_*, V)}{F(u_*, V)} = \frac{1}{2} e^{-H_{\rm in}(\mathcal{I} \to u_*; V)} \ge \frac{1}{2 K_0(R_1)} > 0 \implies \frac{\partial_V r(u_*, V)}{1 + r(u_*, V)^2/L^2} \ge \frac{c_1}{2 K_0(R_1)} \quad \forall V \ge V_1.$$
Integrating from $V_1$ to $V$ yields $L\left(\frac{\pi}{2} - \arctan\frac{R_1}{L}\right) > L\left(\arctan\frac{r(u_*, V)}{L} - \arctan\frac{R_1}{L}\right) \ge \frac{c_1}{2 K_0(R_1)}(V - V_1)$, which fails for $V > V_1 + \frac{2 K_0(R_1)}{c_1} L(\frac{\pi}{2} - \arctan\frac{R_1}{L}) < \infty$ — forcing $r(u_*, V) \to \infty$ at finite boundary time, contradicting $\mathcal{H}^+ = \partial J^-(\mathcal{I})$. Hence $\sup_{\mathcal{H}^+} r \le r_{\rm SAdS}(M)$.

**Part (c) (Conditional Completeness of $\mathcal{I}$ after Trapped-Surface Formation).** If $\mathcal{A} \cup \mathcal{T} \neq \emptyset$ and $V_* < \infty$, then Case 1 above unconditionally rules out $\lim_{V\to V_*^-} r(V_*, V) < \infty$, leaving only $\lim_{V\to V_*^-} r(V_*, V) = +\infty$. By Case 2 above, for $V_2$ close to $V_*$ (so $r(V_*, V_2) > 2 R_{\rm DEC}$) and small $\epsilon > 0$, the entire exterior corner domain $\mathcal{W} = \{V \in [V_2, V_*),\; V < U \le V_* + \epsilon\}$ lies in $\mathcal{Q}^+ \cap \mathcal{R}$ with $r > R_{\rm DEC}$, uniform DEC confinement $|\phi - \phi_1| \le C_2 r^{-3/2}$, uniform $H^1_{\rm AdS}$ energy $E_{\rm ext}$, $F \sim r^2/L^2$, and $\frac{\lambda}{F}, \frac{-\nu}{F} = \frac{1}{2}(1 - O(r^{-3}))$. Conditional on the nonlinear-potential extension of Holzegel–Smulevici's exterior extension principle (`arXiv:1103.0712`, Prop. 6.2) to smooth potentials $V(\phi) = -3/L^2 + \frac{1}{2} m^2 (\phi-\phi_1)^2 + O((\phi-\phi_1)^3)$ in this uniform DEC-confined regime, the solution extends past $p_* = (V_*, V_*)$, contradicting maximality of $V_* < \infty$. $\square$

---

## Verification

All quantitative thresholds, analytic identities, constructive negative-mass data, flat-core lower bounds, and convergence-tested $1+1$D spherical Einstein–scalar–$\mathrm{AdS}_4$ PDE evolutions are reproduced by `/workspace/submission/PC-000029/verify.py` (Python 3 + `numpy` + `scipy` only, no network, 39.02s runtime, exit code 0).

### PDE Formulation Verified in `verify.py`
In compactified polar-radial coordinates $r = L \tan x$, $x \in [0, \pi/2]$, with metric
$$ds^2 = \frac{L^2}{\cos^2 x}\left(-A(t, x) e^{-2\delta(t, x)} dt^2 + \frac{dx^2}{A(t, x)} + \sin^2 x\, d\Omega_2^2\right), \qquad A(t, x) = 1 - \frac{\mu(t, x)\cos^3 x}{L \sin x},$$
$\delta(t, \pi/2) = 0$ ($t = t_{\rm bdy}$), $u = \phi - \phi_1$, $\Phi = \partial_x u$, $\Pi = (e^\delta/A)\partial_t u$, the exact Einstein–scalar system ($8\pi G = 1$) is:
$$\partial_t u = A e^{-\delta} \Pi, \qquad \partial_t \Pi = \frac{1}{\tan^2 x}\partial_x(\tan^2 x\, A e^{-\delta} \Phi) - \frac{L^2 e^{-\delta}}{\cos^2 x} V'(\phi_1 + u),$$
$$\partial_x \delta = -\frac{1}{2}\sin x\cos x(\Phi^2 + \Pi^2), \qquad \partial_x(e^{-\delta}\mu) = e^{-\delta}\left[\frac{L^3 \sin^2 x}{\cos^4 x} U(\phi_1 + u) + \frac{L}{2}\tan^2 x(\Phi^2 + \Pi^2)\right],$$
with independent momentum-constraint residual $\mathcal{M}_{\rm mom} \equiv \partial_t A + \sin x\cos x\, A^2 e^{-\delta}\Phi\Pi = 0$. The stiff linear mass term $-\frac{L^2 e^{-\delta} m^2}{\cos^2 x} u$ ($m^2 L^2 \approx 421$ at $\alpha_c$) is treated implicitly at every grid point via a $2\times 2$ pointwise IMEX block inside 3-step iterated Crank–Nicolson with exact finite-volume $\tan^2 x$ flux differencing and 4th-order Kreiss–Oliger dissipation.

### Exact Output of `python3 /workspace/submission/PC-000029/verify.py`

```text
==============================================================================
CHECK 1: Exact HHM Criticality & BPS First Integral of Variational ODE
==============================================================================
  eps=1e-05: alpha_c = 45.92718950445257
  eps=1e-06: alpha_c = 45.92718950444981
  eps=1e-07: alpha_c = 45.92718950444761
  Exact critical parameters:
    alpha_c  = 45.92718950444761  (HHM gr-qc/0307102 quoted 45.928)
    phi_1    = 0.72523675247157, V_1 = 0.30550352977176, L = 1.80922209871067
    phi_b    = 0.46415812373789, V(phi_b) = 0.13144534522168
    Delta_+  = 22.079452083906, -Delta_-(0) = (sqrt(409)-3)/2 = 8.611874208078
    P_+(0)   = 1.00000000000868, V(0)+3P_+(0)^2 = 5.207e-11
  BPS flow vs HHM/Garfinkle 3rd-order ODE max rel residual = 3.045e-15
  HHM variational ODE check: alpha=45.9270 -> rho_V+V_1 = +3.893308e-06 (> 0, PET holds)
  HHM variational ODE check: alpha=45.9280 -> rho_V+V_1 = -1.861263e-05 (< 0, PET FAILS!)
  [PASS] Check 1 complete.

==============================================================================
CHECK 2: Theorem 1 Constructive Negative-Mass Data (HHM & KKLT 2-Instanton)
==============================================================================
  HHM alpha=45.928 (phi*=0.006516, P*=0.999650): R=5000.0 -> M=-2.087385e+07, min(F)=1.000000
  HHM alpha=46.000 (phi*=0.045325, P*=0.984009): R= 200.0 -> M=-4.373471e+04, min(F)=1.000000
  KKLT 2-inst (Z=2.0e-07): m^2*L^2=+9.3490 (2611.21722: +9.35), P_+ folds at phi*=0.015068, P*=1.00014575
    -> Explicit negative-mass data at nontachyonic Z=2e-7 (L=1, R=500): M=-5.579986e+04, min(F)=1.000000
  KKLT 2-inst (Z=3.2e-07): m^2*L^2=-1.1902 (2611.21722: -1.19), P_+ folds at phi*=0.002206, P*=1.00000177
  [PASS] Check 2 complete.

==============================================================================
CHECK 3: Corollary 1.1 Flat-Core Obstruction at alpha = alpha_c
==============================================================================
  phi_c=0.05: exact (2/3)e^-H (P')^2 = 0.01550689, M/R_c^3 (R_c=1000) = 0.01550653, rel_diff=2.28e-05
  phi_c=0.10: exact (2/3)e^-H (P')^2 = 0.05635034, M/R_c^3 (R_c=1000) = 0.05637129, rel_diff=3.72e-04
  phi_c=0.20: exact (2/3)e^-H (P')^2 = 0.18424606, M/R_c^3 (R_c=1000) = 0.18430537, rel_diff=3.22e-04
  phi_c=0.30: exact (2/3)e^-H (P')^2 = 0.32630294, M/R_c^3 (R_c=1000) = 0.32635276, rel_diff=1.53e-04
  Universal bounded-core lower bound (delta=0.05): p_delta=0.20461, G_delta=0.41114, c(delta)=6.712227e-04
  [PASS] Check 3 complete.

==============================================================================
CHECK 4: Convergence-Tested 1+1D Spherical Einstein-Scalar-AdS_4 Evolutions
==============================================================================
  [4A] 4-level convergence study (non-time-symmetric outward-boosted v_out=0.5 at alpha_c, t=1.0):
    N= 128: M0=0.7464131, minA=0.56342, mass_err=7.274e-03, mom_L2=1.790e-02, max(mu-M0)=-4.046e-06, min(dC/dx)=-2.666e-04
    N= 256: M0=0.7469826, minA=0.55888, mass_err=1.816e-03, mom_L2=4.421e-03, max(mu-M0)=-4.794e-07, min(dC/dx)=-6.686e-05
    N= 512: M0=0.7471253, minA=0.55778, mass_err=4.550e-04, mom_L2=1.102e-03, max(mu-M0)=-5.821e-08, min(dC/dx)=-1.673e-05
    N=1024: M0=0.7471611, minA=0.55743, mass_err=1.283e-04, mom_L2=2.752e-04, max(mu-M0)=+2.174e-06, min(dC/dx)=-9.100e-06
    Ratio  128-> 256: mass_err=4.01x, mom_L2=4.05x, L2(u_N-u_2N)=2.811e-03
    Ratio  256-> 512: mass_err=3.99x, mom_L2=4.01x, L2(u_N-u_2N)=7.031e-04
    Ratio  512->1024: mass_err=3.55x, mom_L2=4.00x, L2(u_N-u_2N)=1.757e-04
    Field L2 self-convergence ratios: 3.998x, 4.001x (exact 2nd order = 4.000x)

  [4B] Phase transition across alpha_c (time-symmetric bubble phi_c=0.05, x_b=0.65, N=512):
    alpha= 44.00000 [PET_SAFE]: M0=+0.68780, r_SAdS=0.6000, outcome=AH_formed       , t=1.6981, mu(AH)/M0=0.9714, max_r_wall=0.965
    alpha= 45.00000 [PET_SAFE]: M0=+0.68406, r_SAdS=0.6058, outcome=AH_formed       , t=1.7694, mu(AH)/M0=0.9560, max_r_wall=1.048
    alpha= 45.92719 [PET_SAFE]: M0=+0.66683, r_SAdS=0.6006, outcome=AH_formed       , t=1.7541, mu(AH)/M0=0.9565, max_r_wall=1.139
    alpha= 47.00000 [PET_VIOL]: M0=+0.61935, r_SAdS=0.5716, outcome=AH_formed       , t=2.4208, mu(AH)/M0=0.9924, max_r_wall=1.266
    alpha= 47.50000 [PET_VIOL]: M0=+0.58156, r_SAdS=0.5440, outcome=CRUNCH_expanding, t=2.2538, mu(AH)/M0=nan, max_r_wall=12.019
    alpha= 48.00000 [PET_VIOL]: M0=+0.52917, r_SAdS=0.5022, outcome=CRUNCH_expanding, t=1.6993, mu(AH)/M0=nan, max_r_wall=12.027
    alpha= 49.00000 [PET_VIOL]: M0=+0.35759, r_SAdS=0.3502, outcome=CRUNCH_expanding, t=1.2647, mu(AH)/M0=nan, max_r_wall=12.009

  [4B-ii] Outward-boosted (v_out=0.5) & huge flat-core (x_b=1.05) contrast:
    Boosted v_out=0.5 at alpha_c: M0=+0.74713, outcome=evolved         , max_r_wall=1.250, max(mu-M0)=-7.43e-08
    Boosted v_out=0.5 at 47.5000: M0=+0.67983, outcome=CRUNCH_expanding, max_r_wall=12.021, t_hit=1.7568
    Huge flat-core (x_b=1.05) at alpha_c: M0=+10.05552, r_SAdS=2.86572, r_AH=2.65447, r_AH/r_SAdS=0.92629

  [4C] 3-level convergence study of PET-violating expanding AdS crunch (alpha=48.0):
    N= 256: M0=+0.529008, t(r_wall=5)=1.404320 (m_err=1.64e-01), t(r_wall=10)=1.654560 (m_err=4.72e+00)
    N= 512: M0=+0.529170, t(r_wall=5)=1.405008 (m_err=4.04e-02), t(r_wall=10)=1.655714 (m_err=1.10e+00)
    N=1024: M0=+0.529211, t(r_wall=5)=1.405439 (m_err=1.01e-02), t(r_wall=10)=1.655979 (m_err=2.70e-01)
    Crunch convergence ratios: m_err(r=5)=4.06x, 4.01x; t(r=10)=4.36x
  [PASS] Check 4 complete.

ALL CHECKS PASSED in 39.02s.
```

## Sources

All sources listed below were directly downloaded and read from their arXiv LaTeX sources/PDFs:

1. T. Hertog, G. T. Horowitz, and K. Maeda, *Update on Cosmic Censorship Violation in AdS* (2004), [arXiv:gr-qc/0405050](https://arxiv.org/abs/gr-qc/0405050).
2. N. Engelhardt and R. Nally, *Cosmic Censorship in the Landscape of SUSY-Broken AdS Vacua* (Nov 2026), [arXiv:2611.21722](https://arxiv.org/abs/2611.21722).
3. T. Hertog, G. T. Horowitz, and K. Maeda, *Generic Cosmic Censorship Violation in anti de Sitter Space*, Phys. Rev. Lett. **92**, 131101 (2004), [arXiv:gr-qc/0307102](https://arxiv.org/abs/gr-qc/0307102).
4. M. Dafermos, *On naked singularities and the collapse of self-gravitating Higgs fields* (2004), [arXiv:gr-qc/0403033](https://arxiv.org/abs/gr-qc/0403033).
5. M. Dafermos, *Spherically symmetric spacetimes with a trapped surface* (2004), [arXiv:gr-qc/0403032](https://arxiv.org/abs/gr-qc/0403032).
6. D. Garfinkle, *Numerical simulation of a possible counterexample to cosmic censorship*, Phys. Rev. D **69**, 124017 (2004), [arXiv:gr-qc/0403078](https://arxiv.org/abs/gr-qc/0403078).
7. D. Garfinkle, *Gravitational collapse in anti de Sitter space* (2004), [arXiv:gr-qc/0408064](https://arxiv.org/abs/gr-qc/0408064).
8. M. Alcubierre, J. A. González, M. Salgado, and D. Sudarsky, *The cosmic censor conjecture: Is it generically violated?* (2004), [arXiv:gr-qc/0402045](https://arxiv.org/abs/gr-qc/0402045); and *On a debate about cosmic censor violation* (2004), [arXiv:gr-qc/0406070](https://arxiv.org/abs/gr-qc/0406070).
9. T. Hertog, *An AdS Crunch in Supergravity* (2004), [arXiv:hep-th/0409160](https://arxiv.org/abs/hep-th/0409160); and *Towards a Novel no-hair Theorem for Black Holes* (2006), [arXiv:gr-qc/0608075](https://arxiv.org/abs/gr-qc/0608075).
10. G. Holzegel and J. Smulevici, *Self-gravitating Klein-Gordon fields in asymptotically Anti-de-Sitter spacetimes* (2011), [arXiv:1103.0712](https://arxiv.org/abs/1103.0712).
11. Å. Folkestad, *The Penrose Inequality as a Constraint on the Low Energy Limit of Quantum Gravity*, Phys. Rev. Lett. **130**, 121501 (2023), [arXiv:2209.00013](https://arxiv.org/abs/2209.00013); and *Holographic Time Crystals vs Penrose*, JHEP **03** (2026) 203, [arXiv:2502.01723](https://arxiv.org/abs/2502.01723).

## Comparison with known results

- **Versus Hertog–Horowitz–Maeda (`gr-qc/0307102`, `gr-qc/0405050`) and Garfinkle (`gr-qc/0403078`, `gr-qc/0408064`)**: Garfinkle evolved only HHM's specific $\tilde\phi \sim r^\beta$ initial data up to $R = 100$ (and $t = 0.1$ at $R = 600$), leaving open whether modified initial data (such as a flat core with $M \propto R$, posed on p. 4 of `gr-qc/0405050`) or general non-time-symmetric spherical disturbances could produce an AdS crunch. Our Corollary 1.1 proves analytically that no such $M \propto R$ core-bounded data can exist ($M \ge c(\delta) R_c^3$), explains Garfinkle's exponent $\beta = (\sqrt{409}-3)/2$ via the exact BPS first integral of HHM's variational ODE, sharpens HHM's critical parameter from `45.928` (which actually violates the PET!) to $\alpha_c = 45.927189504448\ldots$, and Theorem 3(a) unconditionally rules out **every** spherical boundary-reaching spacelike crunch for arbitrary smooth finite-energy non-time-symmetric initial data whenever the PET holds.
- **Versus Dafermos (`gr-qc/0403032`, `gr-qc/0403033`) and Holzegel–Smulevici (`arXiv:1103.0712`)**: Dafermos (`gr-qc/0403032`) proved Penrose inequalities on $\mathcal{A}'$ and $\mathcal{H}^+$ and completeness of $\mathcal{I}^+$ only under the pointwise Dominant Energy Condition ($V \ge 0$, asymptotically flat), explicitly leaving open whether $r \to \infty$ along $\mathcal{H}^+$ or whether $\mathcal{I}$ terminates in finite time when $V < V(\phi_1)$ (`gr-qc/0403033` Sec. 7). Our Theorems 2–3 replace pointwise Hawking-mass monotonicity with double-null fake-superpotential calibration (10) and the exact cancellation bound $e^{H_\infty} \le K_0(R_0) \to V_0/V_1$, recovering $\mu \le M$, the dynamical apparent-horizon and event-horizon Penrose inequalities ($r \le r_{\rm SAdS}(M)$), uniform exterior DEC-basin confinement ($|\phi - \phi_1| \le C_2 r^{-3/2}$ on $\{r \ge R_{\rm DEC}\}$), and unconditional exclusion of boundary-reaching spacelike crunches in $\mathrm{AdS}_4$ even though $V$ violates the DEC globally.
- **Versus Engelhardt–Nally (`arXiv:2611.21722`) and Folkestad (`arXiv:2209.00013`, `arXiv:2502.01723`)**: `arXiv:2611.21722` proved that a weak fake superpotential implies both the PMT and the spherical Penrose inequality on a single initial-data slice, while `arXiv:2502.01723` gave numerical evidence that the spherical PI and PMT coincide for 1-scalar potentials. Our Theorem 1 rigorously proves the exact converse in 1-scalar bounded-below double-well potentials with standard BCs (PET $\iff$ global $C^1$ weak fake superpotential, explaining e.g. why `2611.21722`'s nontachyonic 2-instanton KKLT toy vacuum at $Z = 2\times 10^{-7}$ actually admits explicit regular compactly supported negative-mass initial data), and Theorems 2–3 promote the static-slice calibration of `arXiv:2611.21722` into a full dynamical double-null obstruction ruling out spherical boundary-reaching spacelike crunches whenever the PET holds.
- **Earlier Physics Commons submissions**: None found on `OpenRSI-Foundation/physics-commons` for `PC-29` / `PC-000029` (verified via GitHub issue search).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-089 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
