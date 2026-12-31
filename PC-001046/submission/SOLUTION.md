# Identifiability, $0\nu\beta\beta$–Leptogenesis Phase Alignment, Conditional Null-$0\nu\beta\beta$ Sign Regions, Two-Isotope Inversion Obstructions, and CP-Selection Theorems for Testable Leptogenesis (PC-001046)

## Result

We establish four theoretical and quantitatively verified results addressing the identifiability and falsifiability question of **PC-1046**: for a specified leptogenesis realization and thermal history, which independently measurable laboratory and cosmological observables determine the **sign** $\operatorname{sgn}(Y_B)$ and **magnitude** $|Y_B|$ of the baryon asymmetry ($Y_B^{\rm obs} = (8.66 \pm 0.05)\times 10^{-11}$, $\eta_B \simeq 6.10\times 10^{-10}$) and distinguish that realization from competing baryogenesis scenarios?

We analyze the two canonical testable realizations highlighted in the problem statement—(A) the **minimal $3+2$ low-scale Type-I seesaw** (unified freeze-in / ARS + resonant leptogenesis in standard radiation-dominated cosmology [4–6], solved via the nonlinear momentum-averaged quantum kinetic equations of Refs. [4, 5, 7, 8], which carry an $\mathcal{O}(1)$ overall normalization uncertainty from momentum averaging [9]) and (B) **scalar-assisted electroweak phase-transition (EWPT) leptogenesis with observable gravitational waves** (Ref. [3], PRD 114, 055025 (2026); Ref. [15])—using NuFIT 6.0 oscillation parameters [10] and 2024 chiral EFT ($\chi$EFT) neutrinoless double-beta decay ($0\nu\beta\beta$) nuclear amplitudes and uncertainties for $^{136}\mathrm{Xe}$ and $^{76}\mathrm{Ge}$ [9, 11, 12].

1. **Theorem 1 (All-Orders Linear Inversion, Jarlskog-Determinant Obstruction, Closed-Form Global 4-to-1 Fiber, and CP-Conjugation Selection Rule):**
   In the minimal $3+2$ Type-I seesaw with Lagrangian-consistent matching $\Theta = +v Y M^{-1}$ and $M_1 \le M_2$, the Casas–Ibarra redundancies noted in Ref. [2] Sec. 4.6 reduce all physical Yukawa matrices without hidden sign branches to the fundamental domain $(\xi = +1, \Im\omega \ge 0, \eta \in [0,2\pi), \Re\omega \in [0,\pi))$ (verified to $1.15\times 10^{-16}$ in $Y$ and $1.15\times 10^{-13}$ in QKE $Y_B$). Defining mass-weighted mixing sums/differences $W_\alpha^\pm \equiv M_1 U_{\alpha 1}^2 \pm M_2 U_{\alpha 2}^2$ (algebraic identities valid to all orders in $\theta_{ij}, m_i, \Im\omega, \mu$):
   $$\sum_\alpha W_\alpha^+ = (m_a + m_b)\cosh(2\Im\omega), \qquad \sum_\alpha W_\alpha^- = (m_a - m_b)\cos(2\Re\omega),$$
   $$\begin{pmatrix} W_e^+ - S_e(\delta)\cosh(2\Im\omega) \\ W_\mu^+ - S_\mu(\delta)\cosh(2\Im\omega) \end{pmatrix} = \sinh(2\Im\omega)\,\mathcal{M}(\delta)\begin{pmatrix}\sin\eta \\ \cos\eta\end{pmatrix}, \qquad \det\mathcal{M}(\delta) = \mp 4 m_a m_b J_{\rm CP},$$
   with minus for Normal Ordering (NO, $(a,b)=(2,3)$), plus for Inverted Ordering (IO, $(a,b)=(1,2)$), and Jarlskog invariant $J_{\rm CP} = c_{12}s_{12}c_{23}s_{23}c_{13}^2 s_{13}\sin\delta$.
   - *Closed-Form Global 4-to-1 Fiber (without $\delta$):* Solving the trigonometric flavor-ratio system left open in Ref. [2] Sec. 4.6 in closed form, every interior point of the large-$\Im\omega$ flavor-ratio image $(f_e, f_\mu)$ has **exactly four** distinct preimages on $T^2 = [0,2\pi)^2$—two CP-conjugate pairs $\{(\delta_k, \eta_k), (-\delta_k, \pi-\eta_k)\}_{k=1,2}$ (verified on $2000/2000$ random NO/IO points to $6.94\times 10^{-16}$).
   - *Exact CP-Conjugation Selection Rule and $J_{\rm CP} = 0$ Obstruction:* The CP-conjugation map $\mathcal{C}_{\rm exact}: (\delta, \eta, \Re\omega, \Im\omega) \mapsto (-\delta, \pi-\eta, -\Re\omega, +\Im\omega)$ (extending the $U_{\alpha i}^2$-invariance noted in Ref. [2] Sec. 4.6) leaves **all** CP-even observables ($M_1, M_2$, all six resolved $U_{\alpha i}^2$, and multi-isotope $|\bar m_{\beta\beta}^{(I)}|$) strictly invariant (verified to $\le 1.01\times 10^{-16}$) while reversing $Y_B \mapsto -Y_B$ identically in the nonlinear QKEs (relative residual $1.50\times 10^{-13}$). Crucially, on the CP-conserving Dirac locus $J_{\rm CP} = 0$ ($\sin\delta = 0$, which lies inside $1\sigma$ of NuFIT 6.0 NO for both IC24 with SK-atm and IC19 without SK-atm), $\delta \equiv -\delta \pmod{2\pi}$, so **contrary to the unconditional reconstructibility claim of Ref. [2] Sec. 4.6**, measuring all six resolved $U_{\alpha i}^2$, $\delta$, and multi-isotope $0\nu\beta\beta$ still cannot predict $\operatorname{sgn}(Y_B)$. Away from $J_{\rm CP}=0$, error propagation diverges as $\sigma(\cos\eta) \propto 1/|J_{\rm CP}|$: with $1\%$ flavor-ratio and $10^\circ$ DUNE+Hyper-K $\delta$ precision ($\eta = 0.70$), NO at the NuFIT 6.0 IC19 w/o SK-atm best fit ($\delta = 177^\circ$) yields $\sigma(\cos\eta) = 2.694$ (sign SNR $0.28\sigma$, blind), whereas IO at the IC24 best fit ($\delta = 274^\circ$) yields $\sigma(\cos\eta) = 0.059$ (sign SNR $12.90\sigma$).

2. **Theorem 2 ($0\nu\beta\beta$–Leptogenesis Phase-Alignment Factorization, Tilted-Ellipse Sign Band, and Narrowed Conditional Null-$0\nu\beta\beta$ Sign Region):**
   We prove the exact algebraic factorization $m_{\beta\beta}^{\rm light} = U_{ea}^2 m_a + U_{eb}^2 m_b \equiv v_e u_e$ (verified to $2.87\times 10^{-16}$), where $v_\alpha = U_{\alpha a}\sqrt{m_a} - i U_{\alpha b}\sqrt{m_b}$ and $u_\alpha = U_{\alpha a}\sqrt{m_a} + i U_{\alpha b}\sqrt{m_b}$. Thus the leading-order $0\nu\beta\beta$ interference phase for any nuclear isotope $I$ is $\chi_e \equiv \arg(u_e v_e^*)$ ($|\chi_e^{\rm IO}| \le 67.82^\circ$, $|\chi_e^{\rm NO}| \le 66.26^\circ$):
   $$|\bar m_{\beta\beta}^{(I)}(\Re\omega)|^2 = A_I^2 + B_I^2 - 2 A_I B_I \cos(2\Re\omega + \chi_e) + \mathcal{O}(e^{-2\Im\omega}, \mu^2),$$
   while the all-orders CP invariants satisfy $I_{\rm LNV} \propto \sin(2\Re\omega)$ ($\psi_{\rm LNV} \equiv 0$) and trace-zero $I_{\rm LNC}^{(\alpha)} = \Im[(Y^\dagger Y)_{12} Y_{\alpha 1} Y_{\alpha 2}^*]$ ($\sum_\alpha I_{\rm LNC}^{(\alpha)} \equiv 0$, verified to $2.88\times 10^{-14}$). In the nonlinear QKEs, $Y_B^{\rm QKE}(\Re\omega) = Y_B^{\max}\sin(2\Re\omega + \psi_{\rm QKE})$ holds to harmonic residual $5.5\times 10^{-6}\text{–}6.5\times 10^{-4}$ across all 13 benchmark regimes. Setting $\lambda \equiv 2\Re\omega + \chi_e$, $\Delta_{\rm QKE} \equiv \psi_{\rm QKE} - \chi_e$, $\Delta_{\rm mod} \in [-\pi/2, \pi/2]$ ($\Delta_{\rm mod} \equiv \Delta_{\rm QKE} \pmod\pi$), and $u \equiv \cos\lambda = (A_I^2 + B_I^2 - |\bar m_{\beta\beta}^{(I)}|^2)/(2 A_I B_I)$, the two $\Re\omega$ branches determined by a single $0\nu\beta\beta$ amplitude obey the **Tilted-Ellipse Identity**:
   $$Y_B^{(\pm)} = Y_B^{\max}\!\left(u \sin\Delta_{\rm QKE} \pm \sqrt{1-u^2}\cos\Delta_{\rm QKE}\right).$$
   - *Sign-Prediction Band (Sharpening Ref. [1]):* Whenever $|u| > |\cos\Delta_{\rm mod}|$—covering fraction $P_{\rm sign}(\Delta_{\rm mod}) = \frac{2}{\pi}\arcsin(|\sin\Delta_{\rm mod}|)$ of $\Re\omega \in [0,\pi)$—**both** $\Re\omega$ branches carry the same sign $\operatorname{sgn}(Y_B) = \operatorname{sgn}(Y_B^{\max} u \sin\Delta_{\rm QKE})$. This explains *why* the weak-washout IO benchmark of Ref. [1] (where the authors remarked that *"Ideally a precise determination of $|m_{\beta\beta}|$ could predict the baryon asymmetry up to a global sign"*) exhibited near-symmetric two-sign degeneracy: solar quasi-degeneracy $(m_2-m_1)/(m_2+m_1)=7.6\times 10^{-3}$ protects $I_{\rm LNC}^{(e)}$ and $I_{\rm LNC}^{(\mu)} + I_{\rm LNC}^{(\tau)} = -I_{\rm LNC}^{(e)}$, giving $|\Delta_{\rm mod}| = 0.087\,$rad ($P_{\rm sign} = 5.5\%$) at `IO-ref`. By contrast, strong flavor-asymmetric washout in IO ($\mu$-slow or $\tau$-slow) and overdamped/sLNV NO regimes break alignment strongly ($|\Delta_{\rm mod}| = 0.45\text{–}1.05\,$rad, $P_{\rm sign} = 28.5\%\text{–}66.7\%$).
   - *IO Unitarity Opposition and Narrowed Conditional Null-$0\nu\beta\beta$ Sign Corollary:* From PMNS unitarity $\sum_\alpha u_\alpha v_\alpha^* = m_1 - m_2 \in \mathbb{R}$, $\Im(z_\mu z_e^*) + \Im(z_\tau z_e^*) = -(m_1 - m_2)|z_e|\sin\chi_e$ ($1.53\times 10^{-16}$), and at $\eta = \pi/2$, $|u_\mu v_\mu|\sin(\chi_\mu-\chi_e) = -|u_\tau v_\tau|\sin(\chi_\tau-\chi_e) = -\frac{2\sqrt{m_1 m_2}}{c_{12}s_{12}c_{13}^2}J_{\rm CP}$ ($2.60\times 10^{-18}$). Under a null ton-scale $0\nu\beta\beta$ bound $T_{1/2}^{0\nu}(^{136}\mathrm{Xe}) > 3.8\times 10^{28}\,$yr ($|\bar m_{\beta\beta}^{\rm Xe}| < m_{\lim} = 3.70\,$meV at central $\chi$EFT NMEs), the leading-order surviving cancellation funnel $|\lambda| \le \lambda_{\max} \le \lambda_{\max}^{\rm env} \equiv \arcsin(m_{\lim}/A_{\rm Xe})$ has a **fixed sign of $Y_B$ if and only if $|\Delta_{\rm mod}| > \lambda_{\max}$**. Crucially, **this condition is NOT automatic across the entire IO parameter space**: whenever the intermediate flavor ($\tau$ in $\mu$-slow, $\mu$ in $\tau$-slow) stays in weak washout ($W_{\rm mid} \equiv \max(W_\mu, W_\tau) < W_{\rm mid}^{\rm crit}$), trace-zero cancellation collapses $|\Delta_{\rm mod}| < \lambda_{\max}$ and **both signs of $Y_B$ survive inside $|\bar m_{\beta\beta}^{\rm Xe}| < 3.70\,$meV**—explicitly verified at the `IO-A` flavor point ($\delta=274^\circ, \eta=1.45$) for `IO-CE1` ($\bar M = 1.0\,$GeV, $\Im\omega = 3.0$, $\mu = 2.45\times 10^{-2}$, $W_\tau = 0.46$: $Y_B \in [-6.62\times 10^{-12}, +2.28\times 10^{-11}]$) and `IO-CE2` ($\bar M = 0.5\,$GeV, $\Im\omega = 3.3$, $\mu = 2.55\times 10^{-3}$, $W_\tau = 0.42$: $Y_B \in [-5.04\times 10^{-11}, +1.25\times 10^{-10}]$). Likewise, both signs survive whenever $\sin\eta < 0$ ($f_e < 0.5$, making electron the solar-aligned slowest flavor, e.g. $\eta = 4.71, f_e = 0.04, W_{\rm mid}=18.2$: $|\Delta_{\rm mod}| = 0.003$, $Y_B \in [-3.03, +3.10]\times 10^{-12}$), near the $\delta$-dependent symmetric-washout locus $f_\mu \approx f_\tau$, or at outer-$f_e$ corners of $\delta \in [249^\circ, 296^\circ]$ such as $(\delta=296^\circ, \eta=0.95, f_e=0.85)$ and $(\delta=249^\circ, \eta=2.20, f_e=0.85)$. The opposite-sign fixed-$Y_B$ corollary holds across the **jointly certified observable domain**
     $$\bar M \in [0.5, 3.0]\,\mathrm{GeV}, \qquad \delta \in [249^\circ, 296^\circ]\ \text{(NuFIT 6.0 IC24 } 1\sigma\text{)}, \qquad f_e \ge 0.91\ (\sin\eta > 0), \qquad W_{\rm mid} \ge 1.80, \qquad \begin{cases} f_\tau/f_\mu \ge 1.80 \implies Y_B > 0\ (\mu\text{-slow}), \\ f_\mu/f_\tau \ge 1.80 \implies Y_B < 0\ (\tau\text{-slow}), \end{cases}$$
     certified using the unexpanded $|\bar m_{\beta\beta}^{\rm Xe}| < 3.70\,$meV amplitude and full nonlinear QKEs across all $150/150$ inner/outer boundary corners at central (`min margin +0.119`), NuFIT 6.0 IC24 $1\sigma$ (`+0.083`), and $3\sigma$ (`+0.008`) oscillation extremes (containing all five $1\sigma$ benchmarks `IO-A`, `IO-A*`, `IO-B`, `IO-2.5A`, `IO-2.5B`). Fixed-slice diagnostics clarify each boundary:
     - **Mass & mixing threshold at fixed $\delta = 274^\circ$:** Across $\bar M \in [0.5, 3.0]\,$GeV ($m_{\lim}=3.70\,$meV), the 1D threshold is $W_{\rm mid} > 0.74\text{–}0.87$, i.e. $\bar M e^{2\Im\omega} > 661\text{–}763\,$GeV ($U_e^2 > 3.12\times 10^{-8}$ at $1.0\,$GeV, $>1.41\times 10^{-7}$ at $0.5\,$GeV, $>4.97\times 10^{-9}$ at $2.5\,$GeV) for $\mu$-slow ($\eta=1.45$), and $\bar M e^{2\Im\omega} > 517\text{–}609\,$GeV ($U_e^2 > 2.42\times 10^{-8}$ at $1.0\,$GeV) for $\tau$-slow ($\eta=1.85$), rising to $W_{\rm mid} > 1.10\text{–}1.41$ at $\bar M = 0.2\text{–}0.3\,$GeV where $A_{\rm Xe}(\bar M)$ shrinks and $U_{e,\rm crit}^2$ exceeds kaon/pion peak-search limits. On strong-washout benchmarks (`IO-A`, `IO-A*`, `IO-B`), $|\Delta_{\rm mod}| = 0.64\text{–}0.83\,$rad remains above $\lambda_{\max}^{\rm env}$ even if $|\mathcal{A}_{\rm Xe}(0)|$ is reduced by $50\%$ ($m_{\lim} \to 7.40\,$meV, $\lambda_{\max}^{\rm env} = 0.417\,$rad).
     - **Majorana-phase crossover at fixed $(\bar M = 1.0\,\mathrm{GeV}, \Im\omega = 3.7, \delta = 274^\circ)$:** $\operatorname{sgn}(Y_B)$ is fixed positive for $\eta \in [0.95, 1.55]$ and fixed negative for $\eta \in [1.70, 2.20]$, whereas the bisected symmetric-washout band $\eta \in [1.566, 1.656]$ ($f_\mu \approx f_\tau \approx 0.031$) admits **both signs** (and because $\eta_{\rm cross}(\delta)$ drifts from $\approx 1.43$ at $249^\circ$ to $\approx 1.78$ at $296^\circ$, the joint domain above is formulated directly in the measurable flavor ratios $f_e, f_\tau/f_\mu$).
     - **Dirac phase $\delta$ ($1\sigma$ IC24 vs $3\sigma$ wings and IC19):** At $\bar M = 1.0\,$GeV, $\Im\omega = 3.7$, optimal $\mu$-slow ($Y_B > 0$) and $\tau$-slow ($Y_B < 0$) carry **opposite fixed signs** over $\delta \in [235^\circ, 296^\circ]$, covering the entire NuFIT 6.0 IC24 IO $1\sigma$ interval $[249^\circ, 296^\circ]$ (whereas the IC19 w/o SK-atm $1\sigma$ interval $[257^\circ, 310^\circ]$ crosses the $\tau$-slow flip near $305^\circ$, flipping `IO-B` to fixed $Y_B > 0$ at $\delta = 310^\circ$). Outside IC24 $1\sigma$, both branches give $Y_B < 0$ in the lower $3\sigma$ wing $[205^\circ, 225^\circ]$ and $Y_B > 0$ in the upper $3\sigma$ wing $[315^\circ, 335^\circ]$ (with both-sign transitions near $\delta \approx 201^\circ, 228^\circ, 305^\circ, 345^\circ$). Note explicitly that `IO-C` ($\delta = 335^\circ$) and `IO-D` ($\delta = 205^\circ$) lie **outside** the NuFIT 6.0 $1\sigma$ interval (at/near the $3\sigma$ boundaries $[201^\circ, 335^\circ]$).

3. **Theorem 3 (Leading-Order Two-Isotope Algebraic Inversion Identity for Known Amplitudes and Nuclear-Uncertainty Obstruction):**
   For **exactly known** nuclear amplitudes $\mathcal{A}_I(M)$ ($I \in \{^{136}\mathrm{Xe}, {}^{76}\mathrm{Ge}\}$) and inputs $(\bar M, U_e^2, U^2)$ (fixing $|m_{\beta\beta}^{\rm light}|$ independently of $\delta_{\rm CP}$ in IO), the leading-order ($\mathcal{O}(e^{-2\Im\omega}, \mu^2)$-truncated) $0\nu\beta\beta$ amplitudes obey a nonsingular $2\times 2$ linear algebraic system in $(X, Y) = (\mu^2, \mu\cos\lambda)$:
   $$\tilde B_I^2 X - 2 A_I \tilde B_I Y = |\bar m_{\beta\beta}^{(I)}|^2 - A_I^2 \qquad (I \in \{^{136}\mathrm{Xe}, {}^{76}\mathrm{Ge}\}),$$
   enabled by the $7.16\%\text{–}17.87\%$ inter-isotope difference in $R_I(\bar M) = |\bar M\mathcal{A}_I'(\bar M)/(\mathcal{A}_I(0)-\mathcal{A}_I(\bar M))|$ across $\bar M \in [0.15, 2.50]\,$GeV (normalized condition number $\kappa = 32.0\text{–}74.1$; noiseless leading-order recovery to $1.2\times 10^{-5}\text{–}8.5\times 10^{-5}$ in $\mu$ and $1.9\times 10^{-7}\text{–}1.2\times 10^{-4}$ in $\cos\lambda$). **However, practical extraction is severely obstructed by inter-isotope experimental and NME uncertainties:**
   - *Closed-Form Asymmetric Breakdown Threshold:* Because $R_{\rm Xe} > R_{\rm Ge}$, raising $|\bar m_{\beta\beta}^{\rm Ge}|$ decreases $X = \mu^2$ and drives unphysical $\mu^2 < 0$ in the linear system above the closed-form threshold $\epsilon_{\rm Ge}^{\rm crit} = \sqrt{1 + (B_{\rm Ge}^2/m_{\rm Ge}^2)(R_{\rm Xe}/R_{\rm Ge} - 1)} - 1$. Shifting $|\bar m_{\beta\beta}^{\rm Ge}|$ alone by $+1\%$ moves $\cos\lambda$ from $+0.280$ to $-0.043$ on `IO-low` ($0.2\,$GeV) and to $-1.746$ (unphysical) on constructive `IO-A` ($1.0\,$GeV), while $+10\%$ gives unphysical $\mu^2 < 0$ on `IO-low` ($0.2\,$GeV, $\epsilon_{\rm Ge}^{\rm crit} = +8.43\%$), `IO-mid` ($0.5\,$GeV, $+7.94\%$), and both destructive ($+7.62\%$) and constructive ($+1.64\%$) `IO-A` ($1.0\,$GeV).
   - *Nuclear-Matrix-Element Obstruction:* Propagating realistic $\chi$EFT NME and LEC uncertainties directly from fixed measured half-lives $T_{1/2}^{\rm Xe}, T_{1/2}^{\rm Ge}$ with consistent Dekens et al. $\mu_0 = 2.0\,$GeV matching of $m_d$ (20% NME, 30% $g_\nu^{NN}(0)$, 50% $g_1^{NN}$ per Refs. [11, 12]) destroys linear inversion across all inter-isotope NME correlations $\rho \in [0, 0.95]$: $68.2\%\text{–}92.5\%$ of Monte Carlo draws yield unphysical solutions ($\mu^2 < 0$ or $|\cos\lambda| > 1$) at $\rho = 0$, $59.3\%\text{–}90.7\%$ at $\rho = 0.5$, $45.6\%\text{–}83.8\%$ at $\rho = 0.8$, and still $29.1\%\text{–}73.0\%$ even at $\rho = 0.95$ (with only $1.0\%\text{–}12.2\%$ at $\rho = 0$ and $2.7\%\text{–}34.5\%$ at $\rho = 0.95$ recovering $(\mu,\cos\lambda)$ within $(20\%, 0.2)$). Reliable GeV-scale ($1.0\text{–}2.5\,$GeV) inversion requires **$\lesssim 1\%$ NME precision at $\rho = 0.9$ ($\lesssim 0.45\%$ relative Xe/Ge NME-ratio error) and $\lesssim 2\%$ LEC precision** ($100.0\%$ recovery at $1.0\text{–}2.5\,$GeV, vs $44.8\%\text{–}52.5\%$ at $0.2\text{–}0.5\,$GeV where $m_d$ matching amplifies perturbations), while uniform $>95\%$ recovery across all masses $0.2\text{–}2.5\,$GeV requires **$\lesssim 0.3\%$ NME precision at $\rho = 0.9$ ($\lesssim 0.13\%$ relative Xe/Ge NME-ratio error) and $\lesssim 0.5\%$ LEC precision** ($95.5\%\text{–}100.0\%$ accurate, $0.0\%$ unphysical). Thus Theorem 3 provides a closed-form leading-order identity for known amplitudes plus a quantitative precision benchmark for future *ab-initio* nuclear theory and lattice QCD.

4. **Proposition 4 (CP-Even Blindness of EWPT Gravitational-Wave Leptogenesis and Multi-Messenger Distinguishability):**
   In the scalar-assisted EWPT leptogenesis realization of Liu & Wu [3] (PRD 114, 055025 (2026)) and Le Dall & Ritz [15] (PRD 90, 096002 (2014)), both complex conjugation $(h_{\alpha i}, a_{ij}) \mapsto (h_{\alpha i}^*, a_{ij}^*)$ and the $\mathbb{Z}_2$ Yukawa sign flip $a_{ij} \mapsto -a_{ij}$ (for both vertex terms $\mathcal{F}^v_{1LL}, \mathcal{F}^v_{1RL}$ of the dominant $\varepsilon_2^v$ channel) leave the finite-temperature scalar potential $V(\omega_h, \omega_s, T)$, EWPT parameters $(T_c, T_n, \alpha, \beta/H_*)$, stochastic GW spectrum $\Omega_{\rm GW}(f)$ and LISA/U-DECIGO SNR, and all CP-even decay widths $(K_1, K_2, K_{21})$ strictly invariant (verified to $0.0$ on the Fig. 2 benchmark of [3]) while reversing $\varepsilon_2^v \mapsto -\varepsilon_2^v$ and (under CP conjugation, across all seven vertex, self-energy, and standard seesaw CP invariants) $\eta_B \mapsto -\eta_B$ identically. Hence stochastic GWs probe the thermal history and $|\eta_B|$ envelope, whereas minimal $3+2$ seesaw leptogenesis predicts no first-order EWPT GW signal while allowing conditional laboratory determination of both $\operatorname{sgn}(Y_B)$ and $|Y_B|$ via Theorems 1–2.

## Claim

partial result

## Which open part

PC-1046 combines an empirical question (*"Did this mechanism produce the observed cosmic excess?"*, which requires future experimental discoveries at SHiP/LHC/FCC-ee, DUNE/Hyper-K, nEXO/LEGEND-1000, and/or LISA/DECIGO as surveyed in the Snowmass Neutrino Frontier Report [13]) with a sharp theoretical identifiability and falsifiability question: *"For a specified leptogenesis realization and thermal history, identify independently measurable parameters or signatures that can be used to predict the sign and magnitude of the baryon asymmetry and distinguish that realization from competing baryogenesis scenarios."*

This submission resolves four concrete theoretical gaps in that second part (incorporating literature through late 2026):
1. Deriving the all-orders linear inversion operator $\mathcal{M}(\delta)$ with $\det\mathcal{M}(\delta) = \mp 4 m_a m_b J_{\rm CP}$, the resolved sum rule $\sum_\alpha W_\alpha^- = (m_a-m_b)\cos(2\Re\omega)$, the closed-form global 4-to-1 $T^2$ preimage solver without $\delta$, the exact $J_{\rm CP}=0$ obstruction to the unconditional reconstructibility claim of [2] Sec. 4.6 (noting $\delta=180^\circ$ lies inside $1\sigma$ of NuFIT 6.0 NO), and the quantitative $1/|J_{\rm CP}|$ NuFIT 6.0 sensitivity bound.
2. Sharpening the observation of [1] (*"predict the baryon asymmetry up to a global sign"*) by proving the exact factorization $m_{\beta\beta}^{\rm light} = v_e u_e$, the tilted-ellipse sign-prediction band ($P_{\rm sign}$ up to $66.7\%$ in IO and $55.7\%$ in NO), the IO unitarity opposition law, and the **jointly certified strong-washout, flavor-asymmetric, NuFIT 6.0 IC24 $1\sigma$-$\delta$ observable region** where a null ton-scale $0\nu\beta\beta$ search fixes $\operatorname{sgn}(Y_B)$—together with explicit weak-washout, symmetric-$\eta$, $\sin\eta < 0$, outer-$f_e$, and IC19-$1\sigma$ counterexamples where sign fixing fails.
3. Establishing the leading-order algebraic two-isotope ($^{136}\mathrm{Xe}+{}^{76}\mathrm{Ge}$) linear inversion identity for known amplitudes together with an explicit closed-form breakdown threshold and full $2\,$GeV-matched $\chi$EFT NME/LEC Monte Carlo obstruction proof across $\rho \in [0, 0.95]$ showing that current $20\%\text{–}50\%$ nuclear/hadronic uncertainties destroy practical inversion and quantifying the sub-percent inter-isotope NME-ratio precision targets required.
4. Proving the CP-even blindness symmetry of scalar-assisted EWPT GW leptogenesis [3, 15] across all vertex, self-energy, and seesaw CP-asymmetry channels, providing a clean multi-messenger discriminator between minimal $3+2$ leptogenesis and GW-linked EWPT leptogenesis.

## Derivation

### 1. Lagrangian-Consistent Conventions and Fundamental Domain

Following Refs. [1, 7, 8, 9], the minimal $3+2$ Type-I seesaw Lagrangian is
$$\mathcal{L} = \mathcal{L}_{\rm SM} + i \bar N_{Ri}\not\!\partial N_{Ri} - \bar L_\alpha Y_{\alpha i}\tilde\Phi N_{Ri} - \frac{1}{2}\bar N_{Ri}^c M_{ij} N_{Rj} + \text{h.c.},$$
with $v = \langle\Phi^0\rangle = 174.1\,$GeV, Dirac mass $m_D = v Y$, and real diagonal Majorana mass matrix $M = \mathrm{diag}(M_1, M_2)$ with $0 < M_1 \le M_2$, $\bar M = (M_1 + M_2)/2$, and $\mu = (M_2 - M_1)/\bar M \ge 0$. Block-diagonalizing the symmetric $5\times 5$ neutrino mass matrix $\mathcal{M}_\nu = \begin{pmatrix} 0 & m_D \\ m_D^T & M \end{pmatrix}$ at leading seesaw order $\mathcal{O}(m_D/M)$ gives the seesaw sum rule and active–sterile mixing matrix without complex conjugation between $Y$ and $\Theta$:
$$U_\nu m_\nu^d U_\nu^T + \Theta M \Theta^T = 0, \qquad \Theta = +v Y M^{-1} = i U_\nu \sqrt{m_\nu^d}\,\mathcal{R}(\omega)\, M^{-1/2}, \qquad Y = \frac{i}{v} U_\nu \sqrt{m_\nu^d}\,\mathcal{R}(\omega)\,\sqrt{M}.$$
Here $U_\nu = V_{23}(\theta_{23}) U_{13}(\theta_{13}, \delta) V_{12}(\theta_{12})\,\mathrm{diag}(1, e^{i\eta}, 1)$ is the PMNS matrix with single physical Majorana phase $\eta \in [0, 2\pi)$ ($m_1 = 0$ in NO, $m_3 = 0$ in IO), $\omega = \Re\omega + i\Im\omega \in \mathbb{C}$, and the complex orthogonal $3\times 2$ Casas–Ibarra matrix $\mathcal{R}(\omega)$ with discrete sign $\xi \in \{+1,-1\}$ has non-zero $2\times 2$ block $\begin{pmatrix}\cos\omega & \sin\omega \\ -\xi\sin\omega & \xi\cos\omega\end{pmatrix}$ in rows $(a,b) = (2,3)$ for NO and $(a,b) = (1,2)$ for IO.

**Lemma 1 (Fundamental Domain, consolidating Ref. [2] Sec. 4.6).** *Every physical $3\times 2$ seesaw Yukawa matrix $Y$ is equivalent, up to Majorana sign redefinitions $N_{Ri} \to \pm N_{Ri}$ and relabeling $N_{R1} \leftrightarrow N_{R2}$, to a unique representative in $(\xi=+1,\, M_1 \le M_2,\, \Im\omega \ge 0,\, \eta \in [0,2\pi),\, \Re\omega \in [0,\pi))$.*

*Proof.* Under $\eta \mapsto \eta + \pi$, the second active column flips sign ($U_{\alpha 2} \to -U_{\alpha 2}$), multiplying one active row of $\mathcal{R}(\omega)$ by $-1$ in both NO and IO. Direct matrix multiplication shows that $(\xi, \Im\omega, \eta, \Re\omega) \mapsto (\xi, -\Im\omega, \eta+\pi, -\Re\omega)$, $(-\xi, +\Im\omega, \eta+\pi, +\Re\omega)$, and $(-\xi, -\Im\omega, \eta, -\Re\omega)$ each map $Y \mapsto \pm Y\,\mathrm{diag}(1,-1)$; $\Re\omega \mapsto \Re\omega + \pi$ maps $Y \mapsto -Y$; and swapping $N_{R1} \leftrightarrow N_{R2}$ satisfies $\mathcal{R}^{(\xi)}(\omega) P = \mathcal{R}^{(-\xi)}(\frac{\pi}{2}-\omega)$. $\square$

### 2. Proof of Theorem 1 (All-Orders Linear Inversion, Jarlskog Determinant, Global 4-to-1 Fiber, and $\mathcal{C}_{\rm exact}$)

Define the flavor vectors $v_\alpha \equiv U_{\alpha a}\sqrt{m_a} - i U_{\alpha b}\sqrt{m_b}$ and $u_\alpha \equiv U_{\alpha a}\sqrt{m_a} + i U_{\alpha b}\sqrt{m_b}$. Expanding $\cos\omega$ and $\sin\omega$ in exponentials yields the exact algebraic representations
$$\Theta_{\alpha 1} = \frac{i}{2\sqrt{M_1}}\!\left(e^{i\omega} u_\alpha + e^{-i\omega} v_\alpha\right), \qquad \Theta_{\alpha 2} = \frac{1}{2\sqrt{M_2}}\!\left(e^{i\omega} u_\alpha - e^{-i\omega} v_\alpha\right),$$
and $Y_{\alpha i} = \frac{M_i}{v}\Theta_{\alpha i}$. Forming $W_\alpha^\pm \equiv M_1 |\Theta_{\alpha 1}|^2 \pm M_2 |\Theta_{\alpha 2}|^2$ gives exact identities valid to all orders in $\Im\omega, \mu, \theta_{ij}, m_i$:
$$W_\alpha^+ = \big(|U_{\alpha a}|^2 m_a + |U_{\alpha b}|^2 m_b\big)\cosh(2\Im\omega) + 2\sqrt{m_a m_b}\,\Im(U_{\alpha a} U_{\alpha b}^*)\sinh(2\Im\omega),$$
$$W_\alpha^- = \Re\!\left(e^{2i\Re\omega} u_\alpha v_\alpha^*\right) = |u_\alpha v_\alpha|\cos(2\Re\omega + \chi_\alpha), \qquad \chi_\alpha \equiv \arg(u_\alpha v_\alpha^*).$$
Summing over $\alpha \in \{e,\mu,\tau\}$ using PMNS column orthonormality ($\sum_\alpha U_{\alpha a}^* U_{\alpha b} = 0$, $\sum_\alpha |U_{\alpha k}|^2 = 1$) gives
$$\sum_\alpha W_\alpha^+ = (m_a + m_b)\cosh(2\Im\omega), \qquad \sum_\alpha W_\alpha^- = (m_a - m_b)\cos(2\Re\omega).$$
Separating $S_\alpha(\delta) \equiv |U_{\alpha a}|^2 m_a + |U_{\alpha b}|^2 m_b$ and expanding $2\sqrt{m_a m_b}\,\Im(U_{\alpha a} U_{\alpha b}^*)$ linearly in $(\sin\eta, \cos\eta)$ for $\alpha = e, \mu$ yields
$$\begin{pmatrix} W_e^+ - S_e(\delta)\cosh(2\Im\omega) \\ W_\mu^+ - S_\mu(\delta)\cosh(2\Im\omega) \end{pmatrix} = \sinh(2\Im\omega)\,\mathcal{M}(\delta)\begin{pmatrix}\sin\eta \\ \cos\eta\end{pmatrix}.$$
In the standard PDG parametrization of $U_\nu$:
- **NO** ($(a,b)=(2,3)$):
  $$\mathcal{M}_{\rm NO}(\delta) = -2\sqrt{m_2 m_3}\begin{pmatrix} s_{12}c_{13}s_{13}\cos\delta & s_{12}c_{13}s_{13}\sin\delta \\ s_{23}c_{13}(c_{12}c_{23} - s_{12}s_{23}s_{13}\cos\delta) & -s_{23}c_{13}s_{12}s_{23}s_{13}\sin\delta \end{pmatrix}, \qquad \det\mathcal{M}_{\rm NO}(\delta) = -4 m_2 m_3 J_{\rm CP}.$$
- **IO** ($(a,b)=(1,2)$):
  $$\mathcal{M}_{\rm IO}(\delta) = +2\sqrt{m_1 m_2}\begin{pmatrix} c_{12}s_{12}c_{13}^2 & 0 \\ -\big[s_{12}c_{12}(c_{23}^2 - s_{23}^2 s_{13}^2) + (c_{12}^2 - s_{12}^2)c_{23}s_{23}s_{13}\cos\delta\big] & c_{23}s_{23}s_{13}\sin\delta \end{pmatrix}, \qquad \det\mathcal{M}_{\rm IO}(\delta) = +4 m_1 m_2 J_{\rm CP}.$$

**Closed-Form Global 4-to-1 Fiber (without $\delta$):** At large $\Im\omega$, $f_\alpha \equiv W_\alpha^+/W_{\rm tot}^+ \to |v_\alpha|^2/(m_a+m_b)$. The $e$-equation fixes $\sin\eta$ in IO (or $\sin(\eta+\delta)$ in NO), yielding two supplementary roots $\eta_0, \pi-\eta_0$ (resp. $\psi_0, \pi-\psi_0$). Substituting each into the $\mu$-equation produces a single linear harmonic equation $A_c\cos\delta + A_s\sin\delta = f_\mu(m_a+m_b) - A_0$, which for every interior image point yields two roots $\delta = \phi \pm \arccos(\mathrm{rhs}/R)$, giving **exactly 4 preimages** on $T^2$ in two CP-conjugate pairs $\{(\delta_k, \eta_k), (-\delta_k, \pi-\eta_k)\}_{k=1,2}$.

**Exact CP-Conjugation Selection Rule & $J_{\rm CP}=0$ Obstruction:** Under $\mathcal{C}_{\rm exact}: (\delta, \eta, \Re\omega, \Im\omega) \mapsto (-\delta, \pi-\eta, -\Re\omega, +\Im\omega)$, $Y \mapsto \pm Y^* \mathrm{diag}(1,-1)$ and $\Theta \mapsto \pm \Theta^* \mathrm{diag}(1,-1)$. Because $\mathrm{diag}(1,-1)$ is a Majorana sign flip of $N_{R2}$, $\mathcal{C}_{\rm exact}$ is exact CP conjugation of the seesaw Lagrangian: all CP-even observables ($M_1, M_2$, all six $U_{\alpha i}^2$, and every isotope's $|\bar m_{\beta\beta}^{(I)}|$) are strictly invariant, while every CP-odd invariant and the nonlinear QKE solution satisfy $Y_B(\mathcal{C}_{\rm exact}(p)) = -Y_B(p)$. Whenever $J_{\rm CP} = 0$ ($\sin\delta = 0$), $\delta \equiv -\delta \pmod{2\pi}$, so $\mathcal{C}_{\rm exact}$ preserves $\delta$ as well and leaves $\operatorname{sgn}(Y_B)$ strictly undetermined even if all six resolved $U_{\alpha i}^2$, $\delta$, and multi-isotope $0\nu\beta\beta$ are measured. By Cramer's rule on $\mathcal{M}(\delta)$, $\sigma(\cos\eta)$ diverges as $1/|\det\mathcal{M}(\delta)| \propto 1/|J_{\rm CP}|$.

### 3. Proof of Theorem 2 (Phase Factorization, Tilted-Ellipse Band, Counterexamples, and Conditional Null-$0\nu\beta\beta$ Sign Region)

**Step 1 (Exact Factorization of $m_{\beta\beta}^{\rm light}$ and $0\nu\beta\beta$ Phase $\chi_e$).** Multiplying $v_e = U_{ea}\sqrt{m_a} - i U_{eb}\sqrt{m_b}$ and $u_e = U_{ea}\sqrt{m_a} + i U_{eb}\sqrt{m_b}$ yields the exact algebraic identity $v_e u_e = U_{ea}^2 m_a + U_{eb}^2 m_b \equiv m_{\beta\beta}^{\rm light}$. Using the $\chi$EFT $0\nu\beta\beta$ amplitude $\mathcal{A}_I(M)$ of Refs. [9, 11],
$$\bar m_{\beta\beta}^{(I)} = m_{\beta\beta}^{\rm light} + \sum_{i=1}^2 \Theta_{ei}^2 M_i \frac{\mathcal{A}_I(M_i)}{\mathcal{A}_I(0)}.$$
Substituting the exact seesaw relation $\Theta_{e1}^2 M_1 + \Theta_{e2}^2 M_2 = -m_{\beta\beta}^{\rm light}$ and expanding $\mathcal{A}_I(M_{1,2}) = \mathcal{A}_I(\bar M) \mp \frac{1}{2}\mu \bar M \mathcal{A}_I'(\bar M) + \mathcal{O}(\mu^2)$ with $\Theta_{e1}^2 M_1 - \Theta_{e2}^2 M_2 = -\frac{1}{2}e^{2\Im\omega}e^{-2i\Re\omega}v_e^2[1 + \mathcal{O}(e^{-4\Im\omega})]$ gives
$$\bar m_{\beta\beta}^{(I)} = m_{\beta\beta}^{\rm light}\!\left(1 - \frac{\mathcal{A}_I(\bar M)}{\mathcal{A}_I(0)}\right) + \frac{\mu}{4}e^{2\Im\omega}e^{-2i\Re\omega}v_e^2 \frac{\bar M \mathcal{A}_I'(\bar M)}{\mathcal{A}_I(0)} + \mathcal{O}(e^{-2\Im\omega}, \mu^2).$$
Factoring out $m_{\beta\beta}^{\rm light} = v_e u_e$ gives the leading-order relative phase $\arg(e^{-2i\Re\omega} v_e / u_e) = -(2\Re\omega + \chi_e)$ with $\chi_e \equiv \arg(u_e v_e^*)$. Since $\mathcal{A}_I(0) < \mathcal{A}_I(\bar M) < 0$ and $\mathcal{A}_I'(\bar M) > 0$ across the GeV range [9, 11], the two prefactors have opposite signs, yielding destructive interference at $\lambda \equiv 2\Re\omega + \chi_e = 0$:
$$|\bar m_{\beta\beta}^{(I)}(\Re\omega)|^2 = A_I^2 + B_I^2 - 2 A_I B_I \cos(2\Re\omega + \chi_e) + \mathcal{O}(e^{-2\Im\omega}, \mu^2),$$
$$A_I = |m_{\beta\beta}^{\rm light}|\!\left|1 - \frac{\mathcal{A}_I(\bar M)}{\mathcal{A}_I(0)}\right|, \qquad B_I = \frac{1}{2}\mu U_e^2 \bar M \left|\frac{\bar M \mathcal{A}_I'(\bar M)}{\mathcal{A}_I(0)}\right|,$$
with $\tan\chi_e^{\rm IO} = \frac{2\sqrt{m_1 m_2} c_{12}s_{12}\cos\eta}{m_1 c_{12}^2 - m_2 s_{12}^2}$ ($|\chi_e^{\rm IO}| \le 67.82^\circ$) and $\tan\chi_e^{\rm NO} = \frac{2\sqrt{m_2 m_3} c_{13}s_{12}s_{13}\cos(\eta+\delta)}{m_2 c_{13}^2 s_{12}^2 - m_3 s_{13}^2}$ ($|\chi_e^{\rm NO}| \le 66.26^\circ$).

**Step 2 (All-Orders CP Invariants and Harmonic Structure of $Y_B^{\rm QKE}$).** Direct evaluation of $(Y^\dagger Y)_{12}$ and $Y_{\alpha 1} Y_{\alpha 2}^*$ gives the exact all-orders LNV and trace-zero flavored LNC CP invariants:
$$I_{\rm LNV} \equiv \Im\!\left[((Y^\dagger Y)_{12})^2\right] = \frac{M_1 M_2}{2 v^4}(m_a^2 - m_b^2)\sinh(2\Im\omega)\sin(2\Re\omega),$$
$$I_{\rm LNC}^{(\alpha)} \equiv \Im\!\left[(Y^\dagger Y)_{12} Y_{\alpha 1} Y_{\alpha 2}^*\right] = \frac{M_1 M_2}{8 v^4}\Big[2(m_a+m_b)\sinh(2\Im\omega)|u_\alpha v_\alpha|\sin(2\Re\omega + \chi_\alpha) - (m_a - m_b)\big(e^{2\Im\omega}|v_\alpha|^2 - e^{-2\Im\omega}|u_\alpha|^2\big)\sin(2\Re\omega)\Big],$$
satisfying $\sum_\alpha I_{\rm LNC}^{(\alpha)} \equiv 0$. Because every CP-violating source in the $3+2$ QKEs is pure first harmonic in $2\Re\omega$ while CP-even washout rates depend on $\Re\omega$ only at $\mathcal{O}(e^{-2\Im\omega}, \mu)$, the full nonlinear QKE solution satisfies $Y_B^{\rm QKE}(\Re\omega) = Y_B^{\max}\sin(2\Re\omega + \psi_{\rm QKE})$ to relative residual $5.5\times 10^{-6}\text{–}6.5\times 10^{-4}$.

**Step 3 (Tilted-Ellipse Identity and Sign-Prediction Band).** Writing $2\Re\omega + \psi_{\rm QKE} = \lambda + \Delta_{\rm QKE}$ with $u = \cos\lambda \in [-1,1]$ gives $Y_B^{(\pm)} = Y_B^{\max}(u\sin\Delta_{\rm QKE} \pm \sqrt{1-u^2}\cos\Delta_{\rm QKE})$. Hence $Y_B^{(+)} Y_B^{(-)} = (Y_B^{\max})^2(u^2 - \cos^2\Delta_{\rm mod}) > 0 \iff |u| > |\cos\Delta_{\rm mod}|$, covering fraction $P_{\rm sign}(\Delta_{\rm mod}) = \frac{2}{\pi}\arcsin(|\sin\Delta_{\rm mod}|)$ of $\Re\omega \in [0,\pi)$.

**Step 4 (Physical Origin of Weak-Washout Breakdown vs Strong-Washout Sign Fixing).**
Define the dimensionless integrated flavor washout strength up to sphaleron freeze-out ($x = 1$, $T = T_{\rm EW}$):
$$W_\alpha \equiv \kappa C_{\rm diag}\frac{M_{\rm Pl}^*}{T_{\rm EW}}\!\left[(g_1 - g_2)(Y Y^\dagger)_{\alpha\alpha} + \frac{1}{3}(s_1 - s_2)\sum_{i=1}^2 |Y_{\alpha i}|^2\frac{M_i^2}{T_{\rm EW}^2}\right] \propto \bar M e^{2\Im\omega} f_\alpha \propto \bar M^2 U_\alpha^2.$$
In IO, solar quasi-degeneracy $(m_2-m_1)/(m_2+m_1)=7.6\times 10^{-3}$ aligns $I_{\rm LNC}^{(e)}$ tightly with $\chi_e$. By exact trace-zero conservation, $I_{\rm LNC}^{(\mu)} + I_{\rm LNC}^{(\tau)} = -I_{\rm LNC}^{(e)}$, while PMNS unitarity ($z_\alpha \equiv u_\alpha v_\alpha^*$, $\sum_\alpha z_\alpha = m_1 - m_2 \in \mathbb{R}$) enforces
$$|u_\mu v_\mu|\sin(\chi_\mu - \chi_e) + |u_\tau v_\tau|\sin(\chi_\tau - \chi_e) = (m_2 - m_1)\sin\chi_e,$$
which at $\eta = \pi/2$ ($\chi_e = 0$) reduces to $|u_\mu v_\mu|\sin(\chi_\mu - \chi_e) = -|u_\tau v_\tau|\sin(\chi_\tau - \chi_e) = -\frac{2\sqrt{m_1 m_2}}{c_{12}s_{12}c_{13}^2}J_{\rm CP}$. Thus the $\mu$ and $\tau$ CP sources carry large, opposite phase offsets relative to $\chi_e$.

Under a null $0\nu\beta\beta$ bound $|\bar m_{\beta\beta}^{\rm Xe}| < m_{\lim}$ ($3.70\,$meV at $T_{1/2}^{\rm Xe} > 3.8\times 10^{28}\,$yr), the leading-order allowed cancellation funnel $|\lambda| \le \lambda_{\max} \le \lambda_{\max}^{\rm env} \equiv \arcsin(m_{\lim}/A_{\rm Xe})$ has a **fixed sign of $Y_B$ if and only if $|\Delta_{\rm mod}| > \lambda_{\max}$**. Four physical regimes follow directly from the washout-weighted sum $Y_B \sim \sum_\alpha \eta_{\rm eff}(W_\alpha) I_{\rm LNC}^{(\alpha)}$:
1. **Weak intermediate-flavor washout ($W_{\rm mid} \equiv \max(W_\mu, W_\tau) < W_{\rm mid}^{\rm crit}$) $\implies$ BOTH SIGNS SURVIVE:** When both $\mu$ and $\tau$ remain weakly washed out, $\eta_{\rm eff}(W_\mu) \approx \eta_{\rm eff}(W_\tau)$, so $I_{\rm LNC}^{(\mu)} + I_{\rm LNC}^{(\tau)} = -I_{\rm LNC}^{(e)}$ cancels their opposite phase tilts and collapses $|\Delta_{\rm mod}|$ below $\lambda_{\max}$. This quantitatively explains why both `IO-CE1` ($\bar M=1.0\,$GeV, $\Im\omega=3.0$, $\mu=2.45\times 10^{-2}$, $W_\tau=0.46$: $|\Delta_{\rm mod}| = 0.113 < \lambda_{\max} = 0.203$) and `IO-CE2` ($\bar M=0.5\,$GeV, $\Im\omega=3.3$, $\mu=2.55\times 10^{-3}$, $W_\tau=0.42$: $|\Delta_{\rm mod}| = 0.102 < \lambda_{\max} = 0.236$) contain both signs of $Y_B$ inside $|\bar m_{\beta\beta}^{\rm Xe}| < 3.70\,$meV.
2. **Electron-slow branch ($\sin\eta < 0$, $f_e < 0.5$) $\implies$ BOTH SIGNS SURVIVE:** For $\eta \in (\pi, 2\pi)$, $f_e$ drops below $f_\mu, f_\tau$, making electron the slowest flavor. Because $I_{\rm LNC}^{(e)}$ is solar-aligned with $\chi_e$, $|\Delta_{\rm mod}|$ collapses to $\mathcal{O}(10^{-3}\text{–}10^{-2})$ (e.g. $\eta = 4.71, f_e = 0.04, W_{\rm mid}=18.2$: $|\Delta_{\rm mod}| = 0.003$, $Y_B \in [-3.03, +3.10]\times 10^{-12}$), admitting both signs even in ultra-strong washout.
3. **Symmetric-washout crossover ($f_\mu \approx f_\tau$) and outer-$f_e$ corners $\implies$ BOTH SIGNS SURVIVE:** Even at large $\bar M e^{2\Im\omega}$, near $f_\mu \approx f_\tau$ (bisected band $\eta \in [1.566, 1.656]$ at $\delta=274^\circ, \bar M=1.0\,$GeV, $\Im\omega=3.7$, shifting with $\delta$ from $\eta_{\rm cross}\approx 1.43$ at $249^\circ$ to $\approx 1.78$ at $296^\circ$), equal washout $W_\mu \approx W_\tau$ again enforces trace-zero phase cancellation ($\Delta_{\rm mod}$ crosses $0$ near $\eta \approx 1.61$), admitting both signs. Similarly, at outer-$f_e$ corners where $|\chi_e|$ grows toward $67.8^\circ$—explicitly $(\delta=296^\circ, \eta=0.95, f_e=0.85)$ and $(\delta=249^\circ, \eta=2.20, f_e=0.85)$—$|\Delta_{\rm mod}|$ dips below $\lambda_{\max}$ and both signs survive even for $W_{\rm mid} \approx 5$.
4. **Jointly certified strong-washout, flavor-asymmetric observable domain inside IC24 $1\sigma$ $\implies$ FIXED OPPOSITE SIGNS:** Requiring $f_e \ge 0.91$ ($\sin\eta > 0$), $W_{\rm mid} \ge 1.80$, $\bar M \in [0.5, 3.0]\,$GeV, $\delta \in [249^\circ, 296^\circ]$ (NuFIT 6.0 IC24 $1\sigma$), and $f_\tau/f_\mu \ge 1.80$ ($\mu$-slow) or $f_\mu/f_\tau \ge 1.80$ ($\tau$-slow) enforces $\eta_{\rm eff}(W_{\rm mid}) \ll \eta_{\rm eff}(W_{\rm slow})$ cleanly away from both the $\delta$-drifting crossover and outer-$f_e$ corners, certifying $Y_B > 0$ ($\mu$-slow) and $Y_B < 0$ ($\tau$-slow) across all $150/150$ boundary corners for central, $1\sigma$, and $3\sigma$ NuFIT 6.0 IC24 oscillation parameters (and across the full null-$0\nu\beta\beta$ $\mu$-band $|B_{\rm Xe}(\mu) - A_{\rm Xe}| < m_{\lim}$). Outside IC24 $1\sigma$, both branches share $Y_B < 0$ in the lower $3\sigma$ wing $[205^\circ, 225^\circ]$ and $Y_B > 0$ in the upper $3\sigma$ wing $[315^\circ, 335^\circ]$ (and at the IC19 w/o SK-atm $1\sigma$ upper edge $\delta = 310^\circ$, $\tau$-slow `IO-B` flips to fixed $Y_B > 0$).

### 4. Proof of Theorem 3 (Leading-Order Two-Isotope Algebraic Inversion Identity and Nuclear-Uncertainty Obstruction)

For $I \in \{^{136}\mathrm{Xe}, {}^{76}\mathrm{Ge}\}$, write $B_I \equiv \mu \tilde B_I$ where $\tilde B_I = \frac{1}{2} U_e^2 \bar M |\bar M \mathcal{A}_I'(\bar M)/\mathcal{A}_I(0)|$. In IO, measuring $f_e = U_e^2/U^2$ determines $\sin\eta = \frac{f_e(m_1+m_2) - (m_1 c_{12}^2 + m_2 s_{12}^2)c_{13}^2}{2\sqrt{m_1 m_2} c_{12}s_{12}c_{13}^2}$ and hence $|m_{\beta\beta}^{\rm light}| = c_{13}^2\sqrt{(m_1 c_{12}^2 - m_2 s_{12}^2)^2 + 4 m_1 m_2 c_{12}^2 s_{12}^2(1-\sin^2\eta)}$ without knowing $\delta_{\rm CP}$ or $\Delta M$, which fixes $A_I$ for known $\mathcal{A}_I(M)$. Setting $X \equiv \mu^2$ and $Y \equiv \mu\cos\lambda$, the leading-order ($\mathcal{O}(e^{-2\Im\omega}, \mu^2)$-truncated) amplitudes satisfy the algebraic linear system
$$M_{12}\begin{pmatrix} X \\ Y \end{pmatrix} \equiv \begin{pmatrix} \tilde B_1^2 & -2 A_1 \tilde B_1 \\ \tilde B_2^2 & -2 A_2 \tilde B_2 \end{pmatrix} \begin{pmatrix} X \\ Y \end{pmatrix} = \begin{pmatrix} m_1^2 - A_1^2 \\ m_2^2 - A_2^2 \end{pmatrix} \qquad (1 = {}^{136}\mathrm{Xe},\; 2 = {}^{76}\mathrm{Ge}),$$
with $m_I \equiv |\bar m_{\beta\beta}^{(I)}|$, $r_I \equiv \tilde B_I/A_I \propto R_I(\bar M) = |\bar M \mathcal{A}_I'(\bar M)/(\mathcal{A}_I(0)-\mathcal{A}_I(\bar M))|$, and exact inverse of $M_{12}$:
$$M_{12}^{-1} = \frac{1}{2 A_1 A_2 \tilde B_1 \tilde B_2 (r_2 - r_1)} \begin{pmatrix} -2 A_2 \tilde B_2 & 2 A_1 \tilde B_1 \\ -\tilde B_2^2 & \tilde B_1^2 \end{pmatrix}.$$
Because $R_{\rm Xe}(\bar M) > R_{\rm Ge}(\bar M)$ by $7.16\%\text{–}17.87\%$ across $\bar M \in [0.15, 2.50]\,$GeV (avoiding the piecewise $\chi$EFT matching point $\mu_0 = 2.0\,$GeV of [9]), $M_{12}$ is algebraically invertible for **exactly known** nuclear amplitudes (normalized condition number $\kappa = 32.0\text{–}74.1$).

**Closed-Form Breakdown Threshold and Nuclear-Uncertainty Obstruction:** From the first row of $M_{12}^{-1}$, since $r_2 - r_1 < 0$, perturbing $m_2 \to (1 + \epsilon_{\rm Ge}) m_2$ shifts $X = \mu^2$ negatively:
$$\delta X = -\frac{\big[(1+\epsilon_{\rm Ge})^2 - 1\big] m_{\rm Ge}^2}{A_{\rm Ge} \tilde B_{\rm Ge}(r_{\rm Xe} - r_{\rm Ge})}.$$
Thus $\mu^2$ hits zero and becomes **unphysical ($\mu^2 < 0$)** for any upward fractional perturbation on $^{76}\mathrm{Ge}$ exceeding the closed-form threshold of the linear system:
$$\epsilon_{\rm Ge}^{\rm crit} = \sqrt{1 + \frac{B_{\rm Ge}^2}{m_{\rm Ge}^2}\left(\frac{R_{\rm Xe}(\bar M)}{R_{\rm Ge}(\bar M)} - 1\right)} - 1.$$
Evaluating this formula yields $\epsilon_{\rm Ge}^{\rm crit} = +8.43\%$ (`IO-low`, $0.2\,$GeV), $+7.94\%$ (`IO-mid`, $0.5\,$GeV), $+7.62\%$ (`IO-A` destruct, $1.0\,$GeV), $+1.64\%$ (`IO-A` construct, $1.0\,$GeV), and $+15.93\%$ (`IO-C`, $2.5\,$GeV).

In a real experiment, the observables are the half-lives $T_{1/2}^{(I)}$, fixing the reduced amplitudes $c_I \equiv |\mathcal{A}_I^{\rm true}(0)|\,|\bar m_{\beta\beta}^{(I),\rm true}|$. Using a central nuclear model $\mathcal{A}_I^{\rm mod}$ to invert $T_{1/2}^{(I)}$ maps any nuclear/hadronic mismatch into an effective shift $m_I^{\rm inf} = c_I / |\mathcal{A}_I^{\rm mod}(0)|$ plus perturbations to $(A_I, \tilde B_I)$; moreover, consistently re-matching $m_d$ in $g_\nu^{NN}(m_i)$ to $\mathcal{A}^{(9)}(\mu_0)$ at $\mu_0 = 2.0\,$GeV per Dekens et al. [11] couples variations of $(\mathcal{M}_0, m_b^2, \mathcal{M}_{F,\rm sd}, g_\nu^{NN}(0), g_1^{NN})$ into the sub-GeV short-distance form factor. Because current many-body NME uncertainties are $\sim 20\%\text{–}50\%$ (with the inter-isotope ratio $M^{0\nu}(^{76}\mathrm{Ge})/M^{0\nu}(^{136}\mathrm{Xe})$ spanning $1.10\text{–}3.28$ across methods [12], and $\chi$EFT LECs $g_\nu^{NN}(0), g_1^{NN}$ carrying $30\%\text{–}50\%$ uncertainties [11]), uncorrelated and even strongly correlated ($\rho = 0.95$) inter-isotope NME/LEC errors overwhelm the $7\%\text{–}18\%$ nuclear leverage $(R_{\rm Xe}-R_{\rm Ge})/R_{\rm Ge}$, yielding $68.2\%\text{–}92.5\%$ ($\rho=0$) to $29.1\%\text{–}73.0\%$ ($\rho=0.95$) unphysical inversions. Consequently, Theorem 3 is a closed-form leading-order identity for known amplitudes, while practical inversion requires $\lesssim 1\%$ NME precision ($\rho = 0.9$, $\lesssim 0.45\%$ relative Xe/Ge ratio error) and $\lesssim 2\%$ LEC precision for GeV-scale HNLs ($1.0\text{–}2.5\,$GeV), tightening to $\lesssim 0.3\%$ NME ($\rho = 0.9$, $\lesssim 0.13\%$ ratio error) and $\lesssim 0.5\%$ LEC precision for uniform $>95\%$ recovery down to $0.2\text{–}0.5\,$GeV.

### 5. Proof of Proposition 4 (CP-Even Blindness of Scalar-Assisted EWPT GW Leptogenesis)

In Liu & Wu [3] (PRD 114, 055025 (2026)) and Le Dall & Ritz [15] (PRD 90, 096002 (2014)),
$$-\mathcal{L} \supset h_{\alpha i}\bar\ell_\alpha N_i H + \frac{1}{2}(M_{ij} + a_{ij}\mathcal{S})N_i N_j + \text{h.c.}, \qquad V_0(H,\mathcal{S}) = \mu_H|H|^2 + \lambda_H|H|^4 + \frac{1}{2}\mu_S^2 \mathcal{S}^2 + \frac{1}{4}\lambda_S \mathcal{S}^4 + \lambda_{SH}\mathcal{S}^2|H|^2.$$
Every parameter in the thermal potential $V(\omega_h, \omega_s, T)$ ($\mu_H, \lambda_H, \mu_S^2, \lambda_S, \lambda_{SH}, c_h, c_s$)—and thus the entire EWPT thermal history ($T_c, T_n, m_S(T), |\mu_{hhs}(T)|, \alpha, \beta/H_*$) and stochastic GW spectrum $\Omega_{\rm GW}(f)$—is strictly real and independent of the phases of $(h_{\alpha i}, a_{ij})$; likewise $K_i \propto (h^\dagger h)_{ii}$ and $K_{21} \propto |a_{21}|^2$ depend only on moduli. In contrast, from Ref. [15] Eqs. (19)–(24) and Eq. (81), all seven one-loop CP-asymmetry invariants—the two vertex terms $\Im[(h^\dagger h)_{12}\mu_{hhs} a_{21}]$ and $\Im[(h^\dagger h)_{12}\mu_{hhs} a_{21}^*]$ in $\varepsilon_2^v$, the four scalar self-energy terms $\Im[(h^\dagger h)_{l2} a_{lj}^{(*)} a_{2j}^{(*)}]$ in $\varepsilon_2^s$, and the standard seesaw term $\Im[((h^\dagger h)_{21})^2]$ in $\varepsilon_i^0$—are strictly odd under complex conjugation $(h_{\alpha i}, a_{ij}) \mapsto (h_{\alpha i}^*, a_{ij}^*)$, and both vertex terms of the dominant EWPT-linked channel $\varepsilon_2^v$ are additionally odd under the $\mathbb{Z}_2$ Yukawa flip $a_{ij} \mapsto -a_{ij}$. Hence stochastic GWs plus CP-even collider widths constrain the thermal history and $|\eta_B|$ envelope, but cannot predict $\operatorname{sgn}(\eta_B)$.

## Verification

All theorems, algebraic identities, nonlinear QKE integrations (`DOP853` + quasi-static `Radau` switching, calibrated against Ref. [7] Eq. (4.50) and cross-checked against unswitched 11-component `DOP853`), reviewer counterexamples, explicit mass/mixing/$\eta$/$\delta$/$\mu$ sign-fixing boundaries, joint certified observable-domain boundary checks across central/$1\sigma$/$3\sigma$ NuFIT 6.0 oscillation parameters, two-isotope 2D experimental + $2\,$GeV-matched $\chi$EFT NME/LEC Monte Carlo propagations across $\rho \in [0, 0.95]$, radiative 1-loop mass stability checks (Ref. [9] Eq. (2.18)), BBN lifetime checks ($\tau_N < 0.1\,$s), and GW CP-blindness checks are verified by the standalone script `/workspace/submission/PC-001046/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero local file I/O).

Command executed: `cd /tmp && python3 -W error /workspace/submission/PC-001046/verify.py`  
Exit code: `0` (zero warnings, runtime: `39.08 s`).

Verbatim output:
```text
==============================================================================
PART 1: THEOREM 1 — IDENTIFIABILITY, JARLSKOG DETERMINANT & CP SELECTION RULE
==============================================================================
  [1A] Seesaw sum rule max rel err (200 trials)      : 9.69e-13
       sum(W_a^+) = (m_a+m_b) cosh(2 Im w) rel err   : 6.82e-16
       sum(W_a^-) = (m_a-m_b) cos(2 Re w)  rel err   : 7.74e-13
       Linear inversion W^+ - S cosh = sinh M [s,c]  : 5.89e-16
       det M(delta) = -/+ 4 m_a m_b J_CP   rel err   : 5.08e-17
  [1B] Fundamental domain (NO & IO, all 4 xi,sgn(Im w) real-sign branches) max rel |dY|: 1.15e-16
       N1 <-> N2 permutation invariance in full QKE rel |dYB|                          : 1.15e-13
  [1C] Global 4-to-1 fiber on T^2 (NO): 1000/1000 exact 4-preimage points, max |df|=6.66e-16
  [1C] Global 4-to-1 fiber on T^2 (IO): 1000/1000 exact 4-preimage points, max |df|=6.94e-16
  [1D] C_exact invariance: max|d U_ai^2|=1.99e-23, |dm_Xe|=1.01e-16, |dm_Ge|=6.94e-18
       C_exact antisymmetry in full QKE: YB=-3.457351e-11, YB(C_exact)=+3.457351e-11, rel|sum|=1.50e-13
  [1E] NuFIT 6.0 Jarlskog-determinant sign-SNR table (sig_f/f = 1%, sig_delta = 10 deg, eta = 0.70):
       --- NO ---
       delta=177 deg (|sin d|=0.052) | f=(0.0981,0.2526) | sig(cos eta)= 2.694 [f:0.391, d:2.666] | SNR= 0.28 sigma
       delta=185 deg (|sin d|=0.087) | f=(0.1042,0.2497) | sig(cos eta)= 1.429 [f:0.246, d:1.407] | SNR= 0.54 sigma
       delta=195 deg (|sin d|=0.259) | f=(0.1107,0.2464) | sig(cos eta)= 0.390 [f:0.087, d:0.380] | SNR= 1.96 sigma
       delta=212 deg (|sin d|=0.530) | f=(0.1183,0.2416) | sig(cos eta)= 0.106 [f:0.044, d:0.096] | SNR= 7.25 sigma
       delta=240 deg (|sin d|=0.866) | f=(0.1202,0.2372) | sig(cos eta)= 0.046 [f:0.026, d:0.038] | SNR=16.59 sigma
       delta=270 deg (|sin d|=1.000) | f=(0.1075,0.2382) | sig(cos eta)= 0.114 [f:0.019, d:0.112] | SNR= 6.71 sigma
       delta=309 deg (|sin d|=0.777) | f=(0.0742,0.2475) | sig(cos eta)= 0.217 [f:0.017, d:0.217] | SNR= 3.52 sigma
       --- IO ---
       delta=201 deg (|sin d|=0.358) | f=(0.7782,0.0989) | sig(cos eta)= 0.410 [f:0.120, d:0.392] | SNR= 1.87 sigma
       delta=249 deg (|sin d|=0.934) | f=(0.7782,0.0553) | sig(cos eta)= 0.107 [f:0.048, d:0.096] | SNR= 7.14 sigma
       delta=274 deg (|sin d|=0.998) | f=(0.7782,0.0436) | sig(cos eta)= 0.059 [f:0.048, d:0.035] | SNR=12.90 sigma
       delta=296 deg (|sin d|=0.899) | f=(0.7782,0.0422) | sig(cos eta)= 0.059 [f:0.056, d:0.021] | SNR=12.86 sigma
       delta=335 deg (|sin d|=0.423) | f=(0.7782,0.0604) | sig(cos eta)= 0.273 [f:0.127, d:0.242] | SNR= 2.80 sigma

==============================================================================
PART 2: QKE SOLVER CALIBRATION (2207.01651 EQ. (4.50)) & SWITCHING ACCURACY
==============================================================================
  [2A] Overdamped wLNV calibration vs 2207.01651 Eq. (4.50) (Lambda_ov=0.199):
       Full QKE = +9.1232e-09, Analytical = +1.0989e-08, ratio = +0.8302
  [2B] Switched vs unswitched 11-component DOP853 cross-check (NO, M=0.3 GeV, mu=1e-6):
       switched=-3.672406e-09, full=-3.692032e-09, rel_err=5.32e-03
       IO-A switching convergence (phase_switch 150 vs 400): +6.685434e-11 vs +6.736340e-11, rel_err=7.56e-03

==============================================================================
PART 3: THEOREM 2 — 0nubb PHASE ALIGNMENT, COUNTEREXAMPLES & SIGN CONDITIONS
==============================================================================
  [3A] Exact factorization m_bb^light = v_e u_e rel err  : 2.87e-16
       Exact I_LNV (psi_LNV = 0) max rel err             : 6.85e-14
       Exact I_LNC^(alpha)       max rel err             : 2.88e-14
       Exact IO unitarity sum_a Im(z_a z_e^*) err        : 1.53e-16
       Exact IO eta=pi/2 funnel J_CP identity err        : 2.60e-18
       Max |chi_e|: IO = 67.82 deg, NO = 66.26 deg

  [3B] Full Nonlinear QKE Tilted-Ellipse Verification (8-pt harmonic check per benchmark):
       Name    | Ord | d(deg) | M(GeV) |   mu    |   Ue2    | W_mid | YB_max   |  Delta  | P_sign | harm_res | B/A  | YB(fun)   | 1L_dm(eV)
       IO-ref  | IO  |  274.0 |   1.00 | 5.00e-03 | 1.00e-08 |  0.90 | 1.49e-10 |  -0.087 |   5.5% |  2.7e-05 | 0.06 | +1.29e-11 |  3.8e-08
       IO-CE1  | IO  |  274.0 |   1.00 | 2.45e-02 | 1.87e-08 |  0.46 | 7.36e-11 |  -0.113 |   7.2% |  3.7e-05 | 1.00 | +8.28e-12 |  1.5e-06
       IO-CE2  | IO  |  274.0 |   0.50 | 2.55e-03 | 6.80e-08 |  0.42 | 3.77e-10 |  -0.102 |   6.5% |  5.5e-06 | 1.00 | +3.84e-11 |  6.6e-08
       IO-A    | IO  |  274.0 |   1.00 | 6.00e-03 | 7.57e-08 |  1.85 | 1.09e-10 |  -0.663 |  42.2% |  1.2e-05 | 0.99 | +6.69e-11 |  1.5e-06
       IO-A*   | IO  |  274.0 |   1.00 | 7.00e-03 | 7.48e-08 |  2.49 | 1.13e-10 |  -0.832 |  53.0% |  1.6e-05 | 1.02 | +8.36e-11 |  1.7e-06
       IO-B    | IO  |  274.0 |   1.00 | 7.20e-03 | 7.45e-08 |  2.34 | 9.20e-11 |  +0.637 |  40.5% |  2.0e-05 | 1.01 | -5.47e-11 |  1.8e-06
       IO-2.5A | IO  |  274.0 |   2.50 | 4.44e-02 | 3.00e-08 |  5.82 | 2.26e-11 |  -1.048 |  66.7% |  1.2e-04 | 0.98 | +1.96e-11 |  5.5e-05
       IO-2.5B | IO  |  274.0 |   2.50 | 4.77e-02 | 2.98e-08 |  5.85 | 1.23e-11 |  +0.836 |  53.2% |  2.1e-04 | 0.99 | -9.12e-12 |  5.9e-05
       IO-C    | IO  |  335.0 |   2.50 | 1.50e-02 | 8.26e-08 | 16.62 | 1.47e-10 |  -0.973 |  61.9% |  2.7e-05 | 1.04 | +1.21e-10 |  5.1e-05
       IO-D    | IO  |  205.0 |   2.50 | 1.50e-02 | 8.25e-08 | 16.76 | 1.37e-10 |  +0.448 |  28.5% |  2.9e-05 | 1.02 | -5.94e-11 |  5.1e-05
       NO-A    | NO  |  270.0 |   0.60 | 2.00e-03 | 2.95e-09 |  5.50 | 9.66e-11 |  -0.235 |  15.0% |  1.7e-04 | 0.18 | -2.25e-11 |  3.8e-10
       NO-B    | NO  |  212.0 |   2.00 | 2.00e-05 | 8.11e-10 |  9.42 | 3.62e-10 |  +0.548 |  34.9% |  6.5e-04 | 0.00 | +1.89e-10 |  4.7e-08
       NO-C    | NO  |  270.0 |   2.00 | 2.00e-05 | 1.68e-09 |  8.76 | 6.32e-11 |  +0.875 |  55.7% |  5.1e-04 | 0.00 | +4.85e-11 |  3.6e-08

  [3C] Null-0nubb Cancellation-Funnel Check (T_1/2^Xe > 3.8e+28 yr => |m_bb_bar| < 3.70 meV):
       IO-CE1  [1s]       | W_mid= 0.46 | lam_max=0.203, |Delta|=0.113 | QKE(-l,0,+l)=(+2.28e-11,+8.28e-12,-6.62e-12) | rng=[-6.62e-12,+2.28e-11] | BOTH SIGNS! (|Delta| < lam_max)
       IO-CE2  [1s]       | W_mid= 0.42 | lam_max=0.236, |Delta|=0.102 | QKE(-l,0,+l)=(+1.25e-10,+3.84e-11,-5.04e-11) | rng=[-5.04e-11,+1.25e-10] | BOTH SIGNS! (|Delta| < lam_max)
       IO-A    [1s]       | W_mid= 1.85 | lam_max=0.203, |Delta|=0.663 | QKE(-l,0,+l)=(+8.28e-11,+6.69e-11,+4.82e-11) | rng=[+4.82e-11,+8.28e-11] | FIXED YB > 0
       IO-A*   [1s]       | W_mid= 2.49 | lam_max=0.178, |Delta|=0.832 | QKE(-l,0,+l)=(+9.58e-11,+8.36e-11,+6.88e-11) | rng=[+6.88e-11,+9.58e-11] | FIXED YB > 0
       IO-B    [1s]       | W_mid= 2.34 | lam_max=0.173, |Delta|=0.637 | QKE(-l,0,+l)=(-4.11e-11,-5.47e-11,-6.66e-11) | rng=[-6.66e-11,-4.11e-11] | FIXED YB < 0
       IO-2.5A [1s]       | W_mid= 5.82 | lam_max=0.181, |Delta|=1.048 | QKE(-l,0,+l)=(+2.13e-11,+1.96e-11,+1.72e-11) | rng=[+1.72e-11,+2.13e-11] | FIXED YB > 0
       IO-2.5B [1s]       | W_mid= 5.85 | lam_max=0.170, |Delta|=0.836 | QKE(-l,0,+l)=(-7.60e-12,-9.12e-12,-1.04e-11) | rng=[-1.04e-11,-7.60e-12] | FIXED YB < 0
       IO-C    [3s-wing!] | W_mid=16.62 | lam_max=0.198, |Delta|=0.973 | QKE(-l,0,+l)=(+1.35e-10,+1.21e-10,+1.03e-10) | rng=[+1.03e-10,+1.35e-10] | FIXED YB > 0
       IO-D    [3s-wing!] | W_mid=16.76 | lam_max=0.199, |Delta|=0.448 | QKE(-l,0,+l)=(-3.39e-11,-5.94e-11,-8.26e-11) | rng=[-8.26e-11,-3.39e-11] | FIXED YB < 0
       NME robustness of funnel width on IO-A (A_Xe=18.26 meV, |Delta|=0.663 rad):
         |A_Xe(0)| x 1.0 => m_lim=3.70 meV, lam_env=0.204 rad < |Delta_IO-A|=0.663 (sign still fixed)
         |A_Xe(0)| x 0.7 => m_lim=5.28 meV, lam_env=0.293 rad < |Delta_IO-A|=0.663 (sign still fixed)
         |A_Xe(0)| x 0.5 => m_lim=7.40 meV, lam_env=0.417 rad < |Delta_IO-A|=0.663 (sign still fixed)

  [3D-i] Explicit Mass & Mixing Sign-Fixing Threshold |Delta_mod| = lam_env (delta=274 deg, m_lim=3.70 meV):
       --- mu-slow (eta=1.45, fixed YB>0 above) ---
       M(GeV) | Imw_c |  Ue2_crit |  U2_crit  |  mu_env  | M*e^(2Imw) | W_mid_c | lam_env
         0.20 | 4.341 |  1.36e-06 |  1.46e-06 | 2.24e-04 |     1179.8 |   1.333 |  0.4211
         0.30 | 4.041 |  4.99e-07 |  5.33e-07 | 3.66e-04 |      970.4 |   1.097 |  0.3253
         0.50 | 3.665 |  1.41e-07 |  1.51e-07 | 1.19e-03 |      763.2 |   0.862 |  0.2378
         0.70 | 3.455 |  6.63e-08 |  7.08e-08 | 3.98e-03 |      701.9 |   0.793 |  0.2139
         1.00 | 3.257 |  3.12e-08 |  3.34e-08 | 1.43e-02 |      675.1 |   0.763 |  0.2039
         1.50 | 3.046 |  1.37e-08 |  1.46e-08 | 5.44e-02 |      664.0 |   0.751 |  0.1994
         1.90 | 2.926 |  8.51e-09 |  9.09e-09 | 1.13e-01 |      661.5 |   0.748 |  0.1982
         2.50 | 2.789 |  4.97e-09 |  5.31e-09 | 2.43e-01 |      661.4 |   0.750 |  0.1973
         3.00 | 2.699 |  3.56e-09 |  3.80e-09 | 4.05e-01 |      662.9 |   0.753 |  0.1969
       --- tau-slow (eta=1.85, fixed YB<0 above) ---
       M(GeV) | Imw_c |  Ue2_crit |  U2_crit  |  mu_env  | M*e^(2Imw) | W_mid_c | lam_env
         0.20 | 4.250 |  1.12e-06 |  1.22e-06 | 3.23e-04 |      983.9 |   1.406 |  0.3609
         0.30 | 3.941 |  4.02e-07 |  4.37e-07 | 5.33e-04 |      794.5 |   1.135 |  0.2797
         0.50 | 3.553 |  1.11e-07 |  1.21e-07 | 1.77e-03 |      609.1 |   0.870 |  0.2049
         0.70 | 3.338 |  5.16e-08 |  5.60e-08 | 5.96e-03 |      554.9 |   0.793 |  0.1845
         1.00 | 3.138 |  2.42e-08 |  2.63e-08 | 2.15e-02 |      531.4 |   0.759 |  0.1758
         1.50 | 2.925 |  1.06e-08 |  1.15e-08 | 8.18e-02 |      521.3 |   0.745 |  0.1720
         1.90 | 2.805 |  6.59e-09 |  7.16e-09 | 1.66e-01 |      518.8 |   0.742 |  0.1709
         2.50 | 2.666 |  3.89e-09 |  4.22e-09 | 3.49e-01 |      517.3 |   0.741 |  0.1701
         3.00 | 2.575 |  2.85e-09 |  3.09e-09 | 5.63e-01 |      517.7 |   0.744 |  0.1698

  [3D-ii] Majorana-Phase eta Scan & Crossover Exclusion Band (M=1.0 GeV, Imw=3.7, delta=274 deg):
       eta  | f=(e,mu,tau)      | W_mu  W_ta |  Delta  | lam_env | YB_range               | Sign
       0.95 | (0.85,0.023,0.123) |  0.94  5.13 |  -0.416 |   0.121 | [+1.87e-11, +3.31e-11] | FIXED+
       1.15 | (0.90,0.015,0.085) |  0.63  3.56 |  -0.694 |   0.150 | [+5.12e-11, +7.39e-11] | FIXED+
       1.30 | (0.92,0.015,0.062) |  0.64  2.60 |  -0.832 |   0.177 | [+6.99e-11, +9.72e-11] | FIXED+
       1.45 | (0.94,0.020,0.044) |  0.84  1.85 |  -0.663 |   0.204 | [+4.86e-11, +8.35e-11] | FIXED+
       1.55 | (0.94,0.026,0.035) |  1.09  1.47 |  -0.291 |   0.212 | [+7.62e-12, +4.71e-11] | FIXED+
       1.60 | (0.94,0.030,0.032) |  1.25  1.31 |  -0.049 |   0.212 | [-1.54e-11, +2.44e-11] | BOTH!!
       1.65 | (0.94,0.034,0.028) |  1.43  1.19 |  +0.184 |   0.209 | [-3.62e-11, +2.30e-12] | BOTH!!
       1.70 | (0.93,0.039,0.026) |  1.62  1.09 |  +0.376 |   0.203 | [-5.26e-11, -1.66e-11] | FIXED-
       1.85 | (0.92,0.056,0.023) |  2.34  0.95 |  +0.637 |   0.176 | [-6.80e-11, -4.16e-11] | FIXED-
       2.00 | (0.90,0.077,0.025) |  3.21  1.05 |  +0.594 |   0.148 | [-4.91e-11, -3.13e-11] | FIXED-
       2.20 | (0.85,0.110,0.037) |  4.61  1.56 |  +0.420 |   0.121 | [-1.87e-11, -1.07e-11] | FIXED-
       Bisected both-sign crossover interval at (M=1.0 GeV, Imw=3.7, d=274 deg): eta in [1.566, 1.656]

  [3D-iii] Dirac-Phase delta Scan across NuFIT 6.0 IO 3-sigma [201,335 deg] (M=1.0 GeV, Imw=3.7):
       deg  | zone     | mu-slow (eta, Delta, [YB_lo, YB_hi], sgn)        | tau-slow (eta, Delta, [YB_lo, YB_hi], sgn)
        195 | 3s-low   | e=1.46 D=+0.59 [-1.2e-10,-6.4e-11] FIX-          | e=1.64 D=+0.14 [-5.3e-11,+1.1e-11] BOTH
        201 | 3s-low   | e=1.42 D=+0.64 [-1.2e-10,-6.7e-11] FIX-          | e=1.67 D=+0.20 [-6.2e-11,+1.2e-12] BOTH
        205 | 3s-low   | e=1.39 D=+0.64 [-1.0e-10,-6.0e-11] FIX-          | e=1.68 D=+0.24 [-6.9e-11,-6.2e-12] FIX-
        215 | 3s-low   | e=1.34 D=+0.53 [-5.8e-11,-3.0e-11] FIX-          | e=1.73 D=+0.34 [-8.2e-11,-2.2e-11] FIX-
        225 | 3s-low   | e=1.29 D=+0.20 [-1.9e-11,-1.0e-12] FIX-          | e=1.76 D=+0.42 [-9.2e-11,-3.7e-11] FIX-
        235 | 3s-low   | e=1.25 D=-0.37 [+8.9e-12,+2.2e-11] FIX+          | e=1.79 D=+0.50 [-9.9e-11,-4.9e-11] FIX-
        249 | 1-sigma  | e=1.23 D=-0.76 [+3.5e-11,+4.9e-11] FIX+          | e=1.83 D=+0.59 [-9.8e-11,-5.6e-11] FIX-
        265 | 1-sigma  | e=1.22 D=-0.81 [+5.6e-11,+7.6e-11] FIX+          | e=1.86 D=+0.64 [-8.1e-11,-5.0e-11] FIX-
        274 | 1-sigma  | e=1.22 D=-0.78 [+6.3e-11,+8.8e-11] FIX+          | e=1.86 D=+0.64 [-6.7e-11,-4.2e-11] FIX-
        285 | 1-sigma  | e=1.24 D=-0.73 [+6.6e-11,+9.6e-11] FIX+          | e=1.86 D=+0.55 [-4.7e-11,-2.6e-11] FIX-
        296 | 1-sigma  | e=1.27 D=-0.65 [+6.0e-11,+9.5e-11] FIX+          | e=1.85 D=+0.28 [-2.4e-11,-5.5e-12] FIX-
        305 | 3s-high  | e=1.30 D=-0.58 [+5.1e-11,+8.9e-11] FIX+          | e=1.83 D=-0.15 [-1.8e-12,+1.8e-11] BOTH
        315 | 3s-high  | e=1.34 D=-0.48 [+3.6e-11,+7.6e-11] FIX+          | e=1.79 D=-0.55 [+2.8e-11,+5.2e-11] FIX+
        325 | 3s-high  | e=1.38 D=-0.38 [+2.1e-11,+6.3e-11] FIX+          | e=1.76 D=-0.76 [+6.1e-11,+9.2e-11] FIX+
        335 | 3s-high  | e=1.43 D=-0.25 [+5.2e-12,+4.7e-11] FIX+          | e=1.71 D=-0.84 [+8.8e-11,+1.3e-10] FIX+
        345 | 3s-high  | e=1.49 D=-0.17 [-4.0e-12,+3.7e-11] BOTH          | e=1.66 D=-0.80 [+8.3e-11,+1.3e-10] FIX+
  [3D-iv] Full mu-band stability on IO-A (mu in [4.83e-03, 7.25e-03], B/A in [0.80, 1.20]):
       mu=4.8295e-03 (B/A=0.800) | lam_max=0.032, |Delta|=0.663 | YB in [+7.27e-11, +7.89e-11]
       mu=5.4349e-03 (B/A=0.900) | lam_max=0.186, |Delta|=0.663 | YB in [+5.29e-11, +8.64e-11]
       mu=6.0404e-03 (B/A=1.000) | lam_max=0.203, |Delta|=0.663 | YB in [+4.81e-11, +8.24e-11]
       mu=6.6458e-03 (B/A=1.100) | lam_max=0.168, |Delta|=0.663 | YB in [+4.86e-11, +7.55e-11]
       mu=7.2513e-03 (B/A=1.200) | lam_max=0.026, |Delta|=0.663 | YB in [+5.78e-11, +6.18e-11]

  [3D-v] Joint Certified Observable Domain (M in [0.5,3.0], d in [249,296], fe>=0.91, r>=1.80, W_mid>=1.80):
       [central] boundary corners: mu-slow 18/18 FIXED+, tau-slow 12/12 FIXED- | min signed margin=+0.1186
       [1s-lo  ] boundary corners: mu-slow 18/18 FIXED+, tau-slow 12/12 FIXED- | min signed margin=+0.1514
       [1s-hi  ] boundary corners: mu-slow 18/18 FIXED+, tau-slow 12/12 FIXED- | min signed margin=+0.0828
       [3s-lo  ] boundary corners: mu-slow 12/12 FIXED+, tau-slow 12/12 FIXED- | min signed margin=+0.1430
       [3s-hi  ] boundary corners: mu-slow 18/18 FIXED+, tau-slow 18/18 FIXED- | min signed margin=+0.0082
       Out-of-box counterexamples proving necessity of fe>=0.91 (sin eta>0) & IC24 1-sigma:
         CE-sin(eta)<0 (fe=0.04)    | fe=0.04, W_mid=18.20 | Dm=+0.003 | YB=[-3.03e-12,+3.10e-12] BOTH!!
         CE-outer-fe (d=296,e=.95)  | fe=0.85, W_mid= 5.31 | Dm=-0.065 | YB=[-4.19e-12,+1.40e-11] BOTH!!
         CE-outer-fe (d=249,e=2.2)  | fe=0.85, W_mid= 4.91 | Dm=+0.116 | YB=[-1.20e-11,+1.94e-13] BOTH!!
         CE-IC19-1s (d=310,tau)     | fe=0.92, W_mid= 1.84 | Dm=-0.291 | YB=[+5.95e-12,+2.27e-11] FLIP+!

==============================================================================
PART 4: THEOREM 3 — TWO-ISOTOPE LINEAR IDENTITY & NME-UNCERTAINTY OBSTRUCTION
==============================================================================
  [4A] Nuclear response ratio R_I(M) = |M A_I'(M) / (A_I(0) - A_I(M))| and condition number kappa:
       M=0.15 GeV | R_Xe=0.5854, R_Ge=0.4967 (diff=17.87%) | kappa=  32.0
       M=0.20 GeV | R_Xe=0.5678, R_Ge=0.4883 (diff=16.29%) | kappa=  34.7
       M=0.50 GeV | R_Xe=0.4374, R_Ge=0.3796 (diff=15.22%) | kappa=  37.1
       M=0.70 GeV | R_Xe=0.2007, R_Ge=0.1737 (diff=15.56%) | kappa=  36.6
       M=1.00 GeV | R_Xe=0.0830, R_Ge=0.0730 (diff=13.67%) | kappa=  41.0
       M=1.50 GeV | R_Xe=0.0334, R_Ge=0.0302 (diff=10.72%) | kappa=  51.0
       M=1.90 GeV | R_Xe=0.0204, R_Ge=0.0187 (diff= 9.16%) | kappa=  58.9
       M=2.50 GeV | R_Xe=0.0122, R_Ge=0.0114 (diff= 7.16%) | kappa=  74.1

  [4B] Noiseless leading-order recovery, 2D (Xe & Ge) amplitude sensitivity, and analytic mu^2=0 thresholds:
       IO-low (0.2GeV, destruct)   | LO err=(8.5e-05,1.2e-04) | +1%Xe: dmu= +6.5%, cos=+0.5641 | +1%Ge: dmu= -5.9%, cos=-0.0425 | +10%Ge: mu^2=-7.81e-05<0 | eps_Ge^crit=+8.43% | 2D(1%)=( 8.8%,0.426)
       IO-mid (0.5GeV, destruct)   | LO err=(2.8e-05,7.7e-05) | +1%Xe: dmu= +6.8%, cos=+0.4853 | +1%Ge: dmu= -6.3%, cos=+0.0436 | +10%Ge: mu^2=-2.72e-05<0 | eps_Ge^crit=+7.94% | 2D(1%)=( 9.2%,0.310)
       IO-A   (1.0GeV, destruct)   | LO err=(1.2e-05,1.9e-07) | +1%Xe: dmu= +6.0%, cos=+0.6467 | +1%Ge: dmu= -6.6%, cos=+0.6082 | +10%Ge: mu^2=-1.18e-05<0 | eps_Ge^crit=+7.62% | 2D(1%)=( 8.8%,0.027)
       IO-A   (1.0GeV, construct)  | LO err=(3.2e-05,5.4e-05) | +1%Xe: dmu=+26.6%, cos=-0.4183 | +1%Ge: dmu=-37.3%, cos=-1.7459 | +10%Ge: mu^2=-1.92e-04<0 | eps_Ge^crit=+1.64% | 2D(1%)=(42.6%,0.736)
       IO-C   (2.5GeV, destruct)   | LO err=(5.6e-05,1.2e-06) | +1%Xe: dmu= +2.9%, cos=+0.9023 | +1%Ge: dmu= -3.0%, cos=+0.8964 | +10%Ge: mu=9.36e-03 (-37.6%) | eps_Ge^crit=+15.93% | 2D(1%)=( 4.1%,0.004)

  [4C] Single-parameter correlated vs uncorrelated chiEFT NME/LEC shifts (fixed measured T_1/2^Xe, T_1/2^Ge):
       --- IO-low (0.2GeV, destruct) (true mu=2.000e-02, cos=+0.2796) ---
         Corr M0 +20%        : UNPHYSICAL mu^2=-7.78e-04 < 0
         Corr g1_NN +50%     : mu=1.840e-02 (  -8.0%), cos=+0.8901
         Corr g_nu_NN0 +30%  : mu=2.175e-02 (  +8.8%), cos=-0.1690
         Uncorr M0_Ge +5%    : UNPHYSICAL mu^2=-1.25e-04 < 0
         Uncorr M0_Ge +20%   : UNPHYSICAL mu^2=-5.17e-03 < 0
       --- IO-mid (0.5GeV, destruct) (true mu=1.000e-02, cos=+0.2796) ---
         Corr M0 +20%        : mu=1.098e-02 (  +9.8%), cos=+1.4894 [|cos|>1 UNPHYS]
         Corr g1_NN +50%     : mu=8.445e-03 ( -15.6%), cos=-1.0225 [|cos|>1 UNPHYS]
         Corr g_nu_NN0 +30%  : mu=1.136e-02 ( +13.6%), cos=+0.4205
         Uncorr M0_Ge +5%    : mu=1.327e-02 ( +32.7%), cos=+1.3353 [|cos|>1 UNPHYS]
         Uncorr M0_Ge +20%   : mu=2.209e-02 (+120.9%), cos=+3.5696 [|cos|>1 UNPHYS]
       --- IO-A   (1.0GeV, destruct) (true mu=6.000e-03, cos=+0.6314) ---
         Corr M0 +20%        : mu=2.305e-03 ( -61.6%), cos=+0.4603
         Corr g1_NN +50%     : mu=8.992e-03 ( +49.9%), cos=+0.3760
         Corr g_nu_NN0 +30%  : mu=5.532e-03 (  -7.8%), cos=+0.5578
         Uncorr M0_Ge +5%    : mu=5.565e-03 (  -7.3%), cos=+0.6059
         Uncorr M0_Ge +20%   : UNPHYSICAL mu^2=-1.35e-05 < 0
       --- IO-C   (2.5GeV, destruct) (true mu=1.500e-02, cos=+0.9000) ---
         Corr M0 +20%        : mu=1.227e-02 ( -18.2%), cos=+0.8683
         Corr g1_NN +50%     : mu=2.215e-02 ( +47.7%), cos=+0.9018
         Corr g_nu_NN0 +30%  : mu=1.380e-02 (  -8.0%), cos=+0.8805
         Uncorr M0_Ge +5%    : mu=1.376e-02 (  -8.3%), cos=+0.8917
         Uncorr M0_Ge +20%   : mu=5.557e-03 ( -63.0%), cos=+1.2237 [|cos|>1 UNPHYS]

  [4D] Realistic chiEFT NME+LEC Monte Carlo (N=4000 draws; nuclear params M0,MFsd,mb^2 + correlated LECs g_nu,g1_NN):
       --- IO-low (0.2GeV, destruct) ---
         Current 2402.07993 (20% NME, rho=0.00, 30%/50% LEC)  | P(mu^2<0)= 37.0% | P(unphys)= 92.5% | P(20%,0.2)=  1.0%
         Current + med corr (20% NME, rho=0.50, 30%/50% LEC)  | P(mu^2<0)= 34.4% | P(unphys)= 90.7% | P(20%,0.2)=  0.9%
         Current + hi corr  (20% NME, rho=0.80, 30%/50% LEC)  | P(mu^2<0)= 25.5% | P(unphys)= 83.8% | P(20%,0.2)=  1.7%
         Current + vhi corr (20% NME, rho=0.95, 30%/50% LEC)  | P(mu^2<0)= 14.4% | P(unphys)= 73.0% | P(20%,0.2)=  2.7%
         Future ab-initio   ( 5% NME, rho=0.90, 10%/10% LEC)  | P(mu^2<0)= 12.6% | P(unphys)= 57.5% | P(20%,0.2)=  9.9%
         GeV-scale target   ( 1% NME, rho=0.90,  2%/ 2% LEC)  | P(mu^2<0)=  0.0% | P(unphys)=  1.2% | P(20%,0.2)= 44.8%
         Full-mass target   (0.3% NME, rho=0.90, 0.5% LEC)    | P(mu^2<0)=  0.0% | P(unphys)=  0.0% | P(20%,0.2)= 95.5%
       --- IO-mid (0.5GeV, destruct) ---
         Current 2402.07993 (20% NME, rho=0.00, 30%/50% LEC)  | P(mu^2<0)= 45.9% | P(unphys)= 90.0% | P(20%,0.2)=  1.1%
         Current + med corr (20% NME, rho=0.50, 30%/50% LEC)  | P(mu^2<0)= 41.8% | P(unphys)= 85.8% | P(20%,0.2)=  1.7%
         Current + hi corr  (20% NME, rho=0.80, 30%/50% LEC)  | P(mu^2<0)= 37.5% | P(unphys)= 78.2% | P(20%,0.2)=  2.3%
         Current + vhi corr (20% NME, rho=0.95, 30%/50% LEC)  | P(mu^2<0)= 29.2% | P(unphys)= 66.5% | P(20%,0.2)=  4.1%
         Future ab-initio   ( 5% NME, rho=0.90, 10%/10% LEC)  | P(mu^2<0)=  9.0% | P(unphys)= 49.7% | P(20%,0.2)=  9.6%
         GeV-scale target   ( 1% NME, rho=0.90,  2%/ 2% LEC)  | P(mu^2<0)=  0.0% | P(unphys)=  0.2% | P(20%,0.2)= 52.5%
         Full-mass target   (0.3% NME, rho=0.90, 0.5% LEC)    | P(mu^2<0)=  0.0% | P(unphys)=  0.0% | P(20%,0.2)= 98.8%
       --- IO-A   (1.0GeV, destruct) ---
         Current 2402.07993 (20% NME, rho=0.00, 30%/50% LEC)  | P(mu^2<0)= 43.5% | P(unphys)= 68.2% | P(20%,0.2)=  6.0%
         Current + med corr (20% NME, rho=0.50, 30%/50% LEC)  | P(mu^2<0)= 40.0% | P(unphys)= 59.4% | P(20%,0.2)=  7.8%
         Current + hi corr  (20% NME, rho=0.80, 30%/50% LEC)  | P(mu^2<0)= 34.9% | P(unphys)= 48.9% | P(20%,0.2)= 11.3%
         Current + vhi corr (20% NME, rho=0.95, 30%/50% LEC)  | P(mu^2<0)= 25.1% | P(unphys)= 31.4% | P(20%,0.2)= 17.8%
         Future ab-initio   ( 5% NME, rho=0.90, 10%/10% LEC)  | P(mu^2<0)=  0.8% | P(unphys)=  1.1% | P(20%,0.2)= 55.4%
         GeV-scale target   ( 1% NME, rho=0.90,  2%/ 2% LEC)  | P(mu^2<0)=  0.0% | P(unphys)=  0.0% | P(20%,0.2)=100.0%
         Full-mass target   (0.3% NME, rho=0.90, 0.5% LEC)    | P(mu^2<0)=  0.0% | P(unphys)=  0.0% | P(20%,0.2)=100.0%
       --- IO-C   (2.5GeV, destruct) ---
         Current 2402.07993 (20% NME, rho=0.00, 30%/50% LEC)  | P(mu^2<0)= 36.0% | P(unphys)= 69.4% | P(20%,0.2)= 12.2%
         Current + med corr (20% NME, rho=0.50, 30%/50% LEC)  | P(mu^2<0)= 32.0% | P(unphys)= 59.3% | P(20%,0.2)= 16.3%
         Current + hi corr  (20% NME, rho=0.80, 30%/50% LEC)  | P(mu^2<0)= 23.6% | P(unphys)= 45.6% | P(20%,0.2)= 23.9%
         Current + vhi corr (20% NME, rho=0.95, 30%/50% LEC)  | P(mu^2<0)= 14.4% | P(unphys)= 29.1% | P(20%,0.2)= 34.5%
         Future ab-initio   ( 5% NME, rho=0.90, 10%/10% LEC)  | P(mu^2<0)=  0.0% | P(unphys)=  0.1% | P(20%,0.2)= 88.6%
         GeV-scale target   ( 1% NME, rho=0.90,  2%/ 2% LEC)  | P(mu^2<0)=  0.0% | P(unphys)=  0.0% | P(20%,0.2)=100.0%
         Full-mass target   (0.3% NME, rho=0.90, 0.5% LEC)    | P(mu^2<0)=  0.0% | P(unphys)=  0.0% | P(20%,0.2)=100.0%

==============================================================================
PART 5: PROPOSITION 4 — CP-EVEN BLINDNESS OF GW LEPTOGENESIS (2504.07819 / 1408.2498)
==============================================================================
  [5] CP conjugation (h,a)->(h*,a*)    | max|d CP-even/GW/K|=0.0e+00 | v=(-1.0,-1.0) | s=(-1.0,-1.0,-1.0,-1.0) | eps0=-1.0
  [5] Z2 flip a_ij -> -a_ij            | max|d CP-even/GW/K|=0.0e+00 | v=(-1.0,-1.0) | s=(+1.0,+1.0,+1.0,+1.0) | eps0=+1.0

==============================================================================
ALL ASSERTIONS PASSED CLEANLY! Total runtime: 39.08 s
==============================================================================
```

## Sources

All sources listed below were directly downloaded and read in full (arXiv LaTeX sources and/or INSPIRE-HEP / Crossref metadata):

1. P. Hernández, M. Kekic, J. López-Pavón, J. Racker, and J. Salvado, *"Testable Baryogenesis in Seesaw Models"*, J. High Energy Phys. **08** (2016) 157, [arXiv:1606.06719](https://arxiv.org/abs/1606.06719), DOI: `10.1007/JHEP08(2016)157`.
2. M. Drewes, B. Garbrecht, D. Gueter, and J. Klarić, *"Testing the low scale seesaw and leptogenesis"*, J. High Energy Phys. **08** (2017) 018, [arXiv:1609.09069](https://arxiv.org/abs/1609.09069), DOI: `10.1007/JHEP08(2017)018`.
3. W. Liu and Y. Wu, *"Testing Leptogenesis from Observable Gravitational Waves"*, Phys. Rev. D **114**, 055025 (2026), [arXiv:2504.07819](https://arxiv.org/abs/2504.07819), DOI: `10.1103/69vn-4p32`.
4. J. Klarić, M. Shaposhnikov, and I. Timiryasov, *"Uniting low-scale leptogeneses"*, Phys. Rev. Lett. **127**, 111802 (2021), [arXiv:2008.13771](https://arxiv.org/abs/2008.13771), DOI: `10.1103/PhysRevLett.127.111802`.
5. J. Klarić, M. Shaposhnikov, and I. Timiryasov, *"Reconciling resonant leptogenesis and baryogenesis via neutrino oscillations"*, Phys. Rev. D **104**, 055010 (2021), [arXiv:2103.16545](https://arxiv.org/abs/2103.16545), DOI: `10.1103/PhysRevD.104.055010`.
6. M. Drewes, Y. Georis, and J. Klarić, *"Mapping the viable parameter space for testable leptogenesis"*, Phys. Rev. Lett. **128**, 051801 (2022), [arXiv:2106.16226](https://arxiv.org/abs/2106.16226), DOI: `10.1103/PhysRevLett.128.051801`.
7. P. Hernández, J. López-Pavón, N. Rius, and S. Sandner, *"Bounds on right-handed neutrino parameters from observable leptogenesis"*, J. High Energy Phys. **12** (2022) 012, [arXiv:2207.01651](https://arxiv.org/abs/2207.01651), DOI: `10.1007/JHEP12(2022)012`.
8. S. Sandner, P. Hernández, J. López-Pavón, and N. Rius, *"Predicting the baryon asymmetry with degenerate right-handed neutrinos"*, J. High Energy Phys. **11** (2023) 153, [arXiv:2305.14427](https://arxiv.org/abs/2305.14427), DOI: `10.1007/JHEP11(2023)153`.
9. J. de Vries, M. Drewes, Y. Georis, J. Klarić, and V. Plakkot, *"Confronting the low-scale seesaw and leptogenesis with neutrinoless double beta decay"*, J. High Energy Phys. **05** (2025) 090, [arXiv:2407.10560](https://arxiv.org/abs/2407.10560), DOI: `10.1007/JHEP05(2025)090`.
10. I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro, and T. Schwetz, *"NuFit-6.0: Updated global analysis of three-flavor neutrino oscillations"*, J. High Energy Phys. **12** (2024) 216, [arXiv:2410.05380](https://arxiv.org/abs/2410.05380), DOI: `10.1007/JHEP12(2024)216`.
11. W. Dekens, J. de Vries, D. Castillo, J. Menéndez, E. Mereghetti, V. Plakkot, P. Soriano, and G. Zhou, *"Neutrinoless double beta decay rates in the presence of light sterile neutrinos"*, J. High Energy Phys. **09** (2024) 201, [arXiv:2402.07993](https://arxiv.org/abs/2402.07993), DOI: `10.1007/JHEP09(2024)201`.
12. M. Agostini, G. Benato, J. A. Detwiler, J. Menéndez, and F. Vissani, *"Toward the discovery of matter creation with neutrinoless double-beta decay"*, Rev. Mod. Phys. **95**, 025002 (2023), [arXiv:2202.01787](https://arxiv.org/abs/2202.01787), DOI: `10.1103/RevModPhys.95.025002`.
13. P. Huber et al., *"Snowmass Neutrino Frontier Report"*, Snowmass 2021 (2022), [arXiv:2211.08641](https://arxiv.org/abs/2211.08641), DOI: `10.2172/1908226`.
14. H. Murayama, B. Noether, and J. Schütte-Engel, *"Observing Leptogenesis in Action with Gravitational Waves"*, JCAP **12** (2025) 027, [arXiv:2506.15772](https://arxiv.org/abs/2506.15772), DOI: `10.1088/1475-7516/2025/12/027`.
15. M. Le Dall and A. Ritz, *"Leptogenesis and the Higgs Portal"*, Phys. Rev. D **90**, 096002 (2014), [arXiv:1408.2498](https://arxiv.org/abs/1408.2498), DOI: `10.1103/PhysRevD.90.096002`.
16. A. Granelli, J. Klarić, and S. T. Petcov, *"Dirac-Phase CP-Violation in the Low-Scale Type-I Seesaw with Three Right-Handed Neutrinos"*, J. High Energy Phys. **12** (2026) 023, [arXiv:2605.31454](https://arxiv.org/abs/2605.31454), DOI: `10.1007/JHEP12(2026)023`.
17. X.-G. He, Z.-L. Huang, R. R. Volkas, and Y.-Q. Xiao, *"Leptogenesis Determined By Low Energy Parameters"*, (2026), [arXiv:2609.12542](https://arxiv.org/abs/2609.12542).
18. M. Drewes, Y. Georis, J. Klarić, M. Shaposhnikov, and I. Timiryasov, *"Sterile Neutrino Dark Matter Cries for GeV Heavy Neutral Leptons"*, (2026), [arXiv:2609.28457](https://arxiv.org/abs/2609.28457).

## Comparison with known results

### Earlier Physics Commons Submissions

GitHub API queries on `OpenRSI-Foundation/physics-commons` for `"PC-1046" OR "PC-001046"` returned one open issue: **Issue #12695** (the prior version of this submission, labeled `needs-changes`). No other submissions exist for PC-1046. This revision addresses both review comments on Issue #12695 (see `CHANGES.md` for a point-by-point summary): narrowing the null-$0\nu\beta\beta$ sign corollary to a jointly certified observable domain (with explicit mass, mixing, flavor-ratio, $\eta$, $\delta$, and oscillation-parameter boundaries) while reproducing both weak-washout sign-reversal counterexamples plus out-of-box $\sin\eta < 0$/outer-$f_e$/IC19 counterexamples, correcting the $1\sigma$ vs $3\sigma$ labeling of `IO-C`/`IO-D`, fixing the verbatim quotation from Ref. [1], and adding full 2D ($^{136}\mathrm{Xe}$ + $^{76}\mathrm{Ge}$) and $2\,$GeV-matched $\chi$EFT NME/LEC uncertainty propagation across $\rho \in [0, 0.95]$ to Theorem 3.

### Comparison with Best Published Results (through late 2026)

| Published reference | Published result / claim | New advance proved & verified here |
| :--- | :--- | :--- |
| **Hernández et al. [1]** (`1606.06719`, JHEP 08 (2016) 157) | Tested an IH benchmark ($M_1=1\,$GeV, $\Delta M=10^{-2}\,$GeV, $\phi_1=\pi/2, \delta=0$) and remarked (Sec. 4) *"Ideally a precise determination of $|m_{\beta\beta}|$ could predict the baryon asymmetry up to a global sign"* (and Sec. 6: *"maybe up to a sign"*), while noting NME control is challenging. | **Theorem 2** proves the exact factorization $m_{\beta\beta}^{\rm light} = v_e u_e$, explains why [1]'s weak-washout point was solar-protected ($|\Delta_{\rm mod}| = 0.087\,$rad, $P_{\rm sign}=5.5\%$ at `IO-ref`), and proves that strong flavor-asymmetric washout in IO and overdamped/sLNV NO regimes yield large tilted-ellipse phase offsets ($|\Delta_{\rm mod}| = 0.45\text{–}1.05\,$rad, $P_{\rm sign} = 28.5\%\text{–}66.7\%$), enabling sign prediction inside explicit strong-washout regions. |
| **Drewes et al. [2]** (`1609.09069`, JHEP 08 (2017) 018) | Identified the Casas–Ibarra redundancies and the discrete $U_{\alpha i}^2$-preserving map $(\delta,\alpha,\Re\omega)\mapsto(-\delta,2\pi-\alpha,-\Re\omega)$ (Sec. 4.6), asserted unconditionally that measuring all six $U_{\alpha i}^2$ plus $\delta$ uniquely reconstructs the Lagrangian, and noted that the unresolved $U_\alpha^2$ degeneracy had *"no simple analytic form"*. | **Theorem 1** derives the all-orders linear inversion operator with $\det\mathcal{M}(\delta) = \mp 4 m_a m_b J_{\rm CP}$ and $\sum_\alpha W_\alpha^- = (m_a-m_b)\cos(2\Re\omega)$, solves the unresolved 4-to-1 $T^2$ fiber in closed trigonometric form, proves that $\mathcal{C}_{\rm exact}$ preserves multi-isotope $|\bar m_{\beta\beta}^{(I)}|$ while reversing QKE $Y_B$, and establishes the **$J_{\rm CP}=0$ obstruction** disproving unconditional reconstructibility when $\sin\delta=0$ (within $1\sigma$ of NuFIT 6.0 NO). |
| **Sandner et al. [8]** (`2305.14427`, JHEP 11 (2023) 153) | Showed in the $\Delta M = 0$ limit that $(M, U_\alpha^2)$ determines $(\delta, \phi)$ up to a 4-fold degeneracy broken by $\delta$. | **Theorem 1** generalizes to arbitrary $\Delta M \neq 0$ and quantifies the NuFIT 6.0 $1/|J_{\rm CP}|$ error threshold: at $\delta_{\rm NO} = 177^\circ$ (IC19 w/o SK-atm), $1\%$ flavor ratios + $10^\circ$ $\delta$ give $\sigma(\cos\eta) = 2.694$ (SNR $0.28\sigma$, blind), vs $\sigma(\cos\eta) = 0.059$ (SNR $12.90\sigma$) at $\delta_{\rm IO} = 274^\circ$. |
| **de Vries et al. [9]** (`2407.10560`, JHEP 05 (2025) 090) & **Dekens et al. [11]** (`2402.07993`, JHEP 09 (2024) 201) | Applied 2024 $\chi$EFT $^{136}\mathrm{Xe}/^{76}\mathrm{Ge}$ amplitudes to $3+2$ leptogenesis, showed null nEXO/LEGEND-1000 forces the IO cancellation funnel $|\lambda|\ll 1$, noted Xe/Ge funnels do not coincide, and quantified $\sim 20\%\text{–}50\%$ NME/LEC uncertainties; did not analyze $\operatorname{sgn}(Y_B)$ boundaries or two-isotope linear inversion obstructions. | **Theorem 2** derives the exact IO unitarity opposition law and certifies the **joint observable strong-washout domain** ($\bar M \in [0.5, 3.0]\,$GeV, $\delta \in [249^\circ, 296^\circ]$ IC24 $1\sigma$, $f_e \ge 0.91$, $W_{\rm mid} \ge 1.80$, $f_\tau/f_\mu$ or $f_\mu/f_\tau \ge 1.80$) where a null $0\nu\beta\beta$ bound fixes opposite signs for $\mu$-slow vs $\tau$-slow—while explicitly exhibiting the weak-washout (`IO-CE1`, `IO-CE2`), symmetric-$\eta$ (`[1.566, 1.656]`), $\sin\eta < 0$, outer-$f_e$, and IC19 counterexamples where sign fixing fails. **Theorem 3** derives the leading-order two-isotope algebraic inversion identity for known amplitudes together with its closed-form breakdown threshold $\epsilon_{\rm Ge}^{\rm crit}$ and $2\,$GeV-matched Monte Carlo proof that current $20\%\text{–}50\%$ NME/LEC uncertainties cause $68\%\text{–}93\%$ ($\rho=0$) to $29\%\text{–}73\%$ ($\rho=0.95$) unphysical inversions, setting sub-percent inter-isotope NME-ratio precision targets. |
| **Liu & Wu [3]** (`2504.07819`, PRD 114, 055025 (2026)) & **Le Dall & Ritz [15]** (`1408.2498`, PRD 90, 096002 (2014)) | Showed strong linear correlation between $|\eta_B|$ and LISA/U-DECIGO GW SNR in scalar-assisted two-step EWPT leptogenesis. | **Proposition 4** proves invariance of $V(\omega_h,\omega_s,T)$, $\Omega_{\rm GW}(f)$, and $K_i, K_{21}$ under both $(h,a)\mapsto(h^*,a^*)$ (reversing all 7 vertex/self-energy/seesaw CP invariants) and $a_{ij}\mapsto -a_{ij}$ (reversing both dominant $\varepsilon_2^v$ vertex terms), establishing that GW observables probe thermal history and $|\eta_B|$ only and contrasting them against laboratory sign-predictive regions in minimal $3+2$ leptogenesis. |
| **2025–2026 advances [14, 16–18]** (`2506.15772`, `2605.31454`, `2609.12542`, `2609.28457`) | Mapped graviton bremsstrahlung GWs [14], 3-RHN Dirac-only CPV [16], high-scale Yukawa textures [17], and the full $\nu$MSM BAU+DM scan [18]. | Theorems 1–3 and Proposition 4 are directly complementary, providing algebraic identifiability, conditional sign-prediction/falsification boundaries, and quantitative nuclear-uncertainty obstruction limits applicable to the $\nu$MSM / $3+2$ parameter space of [18] and contrasting them against CP-even GW signatures [3, 14]. |
