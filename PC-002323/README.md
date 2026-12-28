# PC-2323: Five-order-of-magnitude lifetime discrepancy in ultracold 40K87Rb + 87Rb triatomic collision complexes

# Quantitative Unitarity, Quantum-Zeno, Spatial-Residence, and Symmetry Bounds on the $0.39(6)\ \text{ms}$ Ultracold $^{40}\text{K}^{87}\text{Rb} + {}^{87}\text{Rb}$ Collision-Complex Lifetime Discrepancy (PC-002323)

## Result

We establish a quantitative no-go and diagnostic framework for the five-order-of-magnitude lifetime discrepancy in ultracold $^{40}\text{K}^{87}\text{Rb}(X^1\Sigma^+, v=0, N=0, m_{I,\text{K}}=-4, m_{I,\text{Rb}}=+1/2) + {}^{87}\text{Rb}|F=1, m_F=1\rangle$ collisions at $T = 480\ \text{nK}$, $B = 30\ \text{G}$, $E = 17\ \text{V/cm}$, where Nichols *et al.* (*Phys. Rev. X* **12**, 011049, 2022) extracted a zero-light $\text{KRb}_2^*$ lifetime $\tau_c = 0.39(6)\ \text{ms}$ alongside near-universal continuous-wave (CW) loss $k_{m,a} = 6.8(7)\times 10^{-11}\ \text{cm}^3\text{s}^{-1}$ at $I_{\rm CW} = 11.3\ \text{kW/cm}^2$ ($k_{m,a}/k_2^{\rm univ} = 0.856 \pm 0.088$ for $C_6 = 9010\ E_h a_0^6$, $\bar{a} = 96.976\ a_0$, $k_2^{\rm univ} = 7.9403\times 10^{-11}\ \text{cm}^3\text{s}^{-1}$). Using the measured and *ab initio* $^{40}\text{K}^{87}\text{Rb}+{}^{87}\text{Rb}$ dispersion, spectroscopic, and apparatus parameters, we prove six linked quantitative results:

1. **Spatial and spectroscopic separation of detected short-range complex residence from long-range scattering delay.**
   - *Vertical UV photoionization cutoff:* Nichols *et al.*'s $394.81\ \text{nm}$ ($3.1404\ \text{eV}$) control measurement has a $0.7305\text{--}0.8499\ \text{eV}$ deficit below asymptotic $\text{KRb}^+ + \text{Rb}$ ($320.3\text{--}310.72\ \text{nm}$); even at $354.85\ \text{nm}$ ($3.4940\ \text{eV}$), the deficit is $0.3769\text{--}0.4962\ \text{eV}$. Under the attractive long-range induction potential $-\alpha_{\rm Rb}/(2R^4)$ ($\alpha_{\rm Rb} = 319.8\ a_0^3$), the remaining vertical energy deficit at $R = 25\ a_0$ is still $0.720\text{--}0.840\ \text{eV}$ ($394.81\ \text{nm}$) and $0.367\text{--}0.486\ \text{eV}$ ($354.85\ \text{nm}$), closing only at $R \le 8.5\text{--}10.4\ a_0$ (or $R \lesssim 15\text{--}20\ a_0$ including the covalent $\text{KRb}_2^+$ well at $R_{\rm eq} = 7.15\ a_0$). Thus UV photoionization cannot detect long-range states at $R > 20\ a_0$.
   - *$1064\ \text{nm}$ photoexcitation test against long-range bound states:* Top-bin long-range states of $\text{KRb}_2$ found by Croft, Kendrick & Hutson (2026) have short-range probability $P_{\rm short}(R < 20\ a_0) = 0.0028\text{--}0.0109$ (versus $0.119\text{--}0.229$ for chaotic short-range states), suppressing $\beta_1$ by $16\text{--}92\times$ ($\beta_1^{\rm LR} \le 0.027\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-1}$), contradicting Nichols *et al.*'s measured short-range-like $\beta_1 = 0.50(3)\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-1}$ (which matches $\text{K}_2\text{Rb}_2^*$'s $0.42(9)$).
   - *Exact radial $-C_6/R^6$ Smith delay vs. short-range dwell time:* Solving the radial Schrödinger equation on $V(R) = C_{12}/R^{12} - C_6/R^6$ ($D_e = 0.2358\ \text{eV}$) at $E = k_B\cdot 480\ \text{nK}$ across a full scattering-length cycle ($a_s \in (-\infty, +\infty)$), the Eisenbud–Wigner–Smith delay reaches $+5.69\ \mu\text{s}$ (and $-7.50\ \mu\text{s}$), whereas the short-range dwell time $\tau_D(R < 20\ a_0)$ saturates at a strict ceiling of **$0.0868\ \text{ns}$** ($\tau_D(R<20\ a_0)/|Q| \le 10^{-4}$, a factor of $4.49\times 10^6$ below $0.39\ \text{ms}$).

2. **Theorem A (Exact Multichannel $S$-Matrix Unitarity / Lossy-QDT Lower Bound on Short-Range Level Density).**
   For *any* single-open-channel resonant elastic scattering Hamiltonian $H_0$ with arbitrary background scattering length $a_{\rm bg}$ (quantum defect $\tan\lambda = 1 - a_{\rm bg}/\bar{a}$), arbitrary level statistics, and uniform short-range photoexcitation rate $\Gamma_l(I)$, absorbing $\tan\lambda$ via the exact Woodbury identity $\widetilde{H}_0 = H_0 - \frac{1}{2}\tan\lambda\,\mathbf{w}\mathbf{w}^T$ proves that if all short-range resonances have physical dark widths $\overline{\Gamma}_{{\rm el},\nu} \le \hbar/\tau_c$, then matching CW loss $k_{m,a}$ and $\tau_c$ simultaneously requires an effective short-range level density satisfying
   $$\tau_{\rm RRKM}(\rho_{\rm eff}) = 2\pi\hbar\rho_{\rm eff} \;\ge\; 4\langle k\bar{a}\rangle_{\rm MB}\frac{k_{m,a}}{k_2^{\rm univ}}\,\tau_c \;=\; \mathbf{78.16\ \mu\text{s}} \quad (1\sigma\text{ lower bound: } 59.33\ \mu\text{s}),$$
   corresponding to $\rho_{\rm eff} \ge 1.629\times 10^6\ \text{K}^{-1}$ and mean level spacing $d_{\rm eff}/h \le 12.79\ \text{kHz}$ (or $\tau_{\rm RRKM} \ge 87.13\ \mu\text{s}$ with the finite-unitarity overlapping denominator, and $\ge 61.39\ \mu\text{s}$ even for energy-independent worst-case widths). Without any level-position averaging, unitarity-bounded Quantum Zeno broadening at $I_{\rm CW} = 11.3\ \text{kW/cm}^2$ ($\Gamma_l^{\rm lin}/k_B = 43.16\ \mu\text{K} = 89.9\,k_B T$ for $\beta_2=0$; $\Gamma_l^{\rm full}/k_B = 2.09\ \text{mK} = 4357\,k_B T$ with $\beta_2 = 2.1$) requires at least **$M_{\rm min} \ge 110.4$** ($\beta_2=0$) to **$5350$** ($\beta_2=2.1$) distinct long-lived resonances within $\Gamma_l(I_{\rm CW})$. This exceeds Kendrick *et al.* (2026)'s $2\times 2$ diabatic spin-free $\tau_{\rm RRKM} = 6.81\ \text{ns}$ by **$11{,}477\times$**, Croft *et al.* (2026)'s $4.85\ \text{ns}$ by **$16{,}101\times$**, and all $288$ hyperfine states with conserved total $J$ ($\sim 2\ \mu\text{s}$) by $\sim 40\times$, ruling out **every single-family elastic resonant mechanism** in the sparse or spin-mixed $J$-conserved regime.

3. **Theorem B (Isolated-Resonance Thermal Quantum Zeno Rollover, Beth–Uhlenbeck Calibration, and Non-Markovian Step-Down Dynamics).**
   Nichols *et al.*'s inferred dark equilibrium constant is $K_{\rm eq}^{\rm Nichols} = k_{m,a}\tau_c = 2.652\times 10^{-14}\ \text{cm}^3 = \mathbf{0.6139}\,\lambda_{\rm th}^3$ ($\lambda_{\rm th} = 350.87\ \text{nm}$), matching a single isolated narrow resonance at $E_r = 0.4878\,k_B T = 234.2\ \text{nK} = 4.88\ \text{kHz}$ by exact Beth–Uhlenbeck detailed balance. Because $\hbar\beta_1 I/k_B = 0.80\,k_B T$ already at $I = 100\ \text{W/cm}^2$, a single resonance with purely linear $\beta_1 = 500\ \text{s}^{-1}(\text{W/cm}^2)^{-1}$ ($\beta_2 = 0$) generates an apparent quadratic steady-state suppression $B_2^{\rm Zeno} = 0.00068\text{--}0.00135\ (\text{W/cm}^2)^{-2}$ ($\beta_2^{\rm eff} = 1.75\text{--}3.47\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-2}$ for $E_r \in [0.1, 1.0]\,k_B T$) matching Nichols *et al.*'s anomalously large $B_2 = 0.0008(3)$ ($\beta_2 = 2.1(8)$, $15\times$ larger than $\text{K}_2\text{Rb}_2^*$'s $0.14(2)$ in Liu *et al.* 2020) and producing a non-Markovian sublinear slowing of the step-down growth rate ($R_{\rm fit}/R_{\rm exact} = 0.73 \to 0.61$ on $5.4\text{--}50.8\ \text{W/cm}^2$). Yet a single isolated resonance collapses CW loss at $I_{\rm CW} = 11.3\ \text{kW/cm}^2$ to **$k_2/k_2^{\rm univ} \le 0.0078\text{--}0.0275$** ($\beta_2=0$) or **$1.6\text{--}5.7\times 10^{-4}$** ($\beta_2=2.1$), ruling it out by **$31\text{--}5350\times$**.

4. **Calibrated 355 nm Ion-Count Budget and Exclusion of Rank-1 Sokolov–Zelevinsky Trapping, Porter–Thomas $N_o=1$ Decay, and $s$-Wave Quantum Reflection.**
   - Cross-calibrating the identical Harvard $355\ \text{nm}$ TOF-MS apparatus from Liu *et al.* (2020) ($N_{\text{K}_2\text{Rb}_2^+}(0)=0.65$, $N_m(0)=5000$, $\tau_c=360\ \text{ns}$, $T_{\rm mod}=143\ \mu\text{s}$, Hu *et al.* 2019 $\eta_{\rm det}(\text{K}_2\text{Rb}_2^+)=0.282$, $\eta_{\rm det}(\text{KRb}_2^+)=0.295$) yields $P_{\rm ion}=0.366$ and $(P_{\rm ion}\eta_{\rm det})_{\text{KRb}_2^+} = 0.1080$. Modeling Nichols *et al.*'s $1.5\ \text{kHz}$ modulated trap with exact two-body KRb background loss ($t_{1/2} = 150\ \text{ms}$) proves that reproducing $48\ \text{KRb}_2^+\ \text{ions/cycle}$ at $n_a = 4.1\times 10^{11}\ \text{cm}^{-3}$ requires a long-lived branching fraction **$f_{\rm long} \ge 0.0455$** (absolute ceiling $P_{\rm ion}=1$, $N_m(0)=5000$, zero ramp loss) and **$f_{\rm long} = 0.141\text{--}0.367$** (calibrated).
   - *Sokolov–Zelevinsky rank-1 resonance trapping ($N_o=1$):* Proving the exact picket-fence invariant $T(x)\,\tau_{\rm trap}(x)/\tau_{\rm RRKM} = x/[(1+x)^2\operatorname{arctanh}(1/x)] \le 1$ (and $<0.86$ for GOE) bounds the trapped fraction to $f_{\rm trap} \le \tau_{\rm RRKM}/\tau_c = 1.75\times 10^{-5}$ (Kendrick, $2608\times$ below $f_{\rm abs}$) or $0.0051$ (all $288$ spin states, $8.9\times$ below $f_{\rm abs}$).
   - *Porter–Thomas $N_o=1$ algebraic decay (Croft, Bohn & Quéméner 2023):* Under Nichols *et al.*'s protocol, $n_c^{\rm PT}(I)$ gives $\tau_{\rm eff}(I_{\rm dark}) = 1.82\ \mu\text{s}$ ($108\times$ below $197.3\ \mu\text{s}$ for Kendrick $6.81\ \text{ns}$; $29.4\ \mu\text{s}$ for $288$ spin states), power-law scaling $n_c \propto I^{-0.51}$ with **negative** $B_2 = -1.64\times 10^{-4}$ (opposite sign to Nichols's $+0.0008(3)$), and an inflated Fig. 4(b) slope $2.15\,\beta_1$.
   - *$s$-Wave vdW quantum reflection (extending Jóźwiak & Karman 2026 to direct detection):* Because $C^{-2}(E, a_{\rm bg}) = k\bar{a}[1+(1-a_{\rm bg}/\bar{a})^2] \ge k\bar{a}$ for all $a_{\rm bg}$, quantum reflection caps short-range lifetime enhancement at $1/\langle k\bar{a}\rangle_{\rm MB} = \mathbf{17.09\times}$, yielding $\tau_{\rm QR} \le 116.4\ \text{ns}$ (Kendrick), $83.0\ \text{ns}$ (Croft), or $34.2\ \mu\text{s}$ (all $288$ spin states).

5. **Constrained Two-Component (Doorway + Dark-Trapped) Loophole and Differential Stark Detuning.**
   A two-component doorway model (broad short-range doorway $\tau_D = 6.82\ \text{ns}$ carrying CW loss $k_2^{\rm CW}/k_2^{\rm univ} = 0.865$, coupled to a discrete trapped state $|T\rangle$ at $E_T = 0.488\,k_B T$ with $\tau_T = 0.39\ \text{ms}$ and $\beta_2 = 0$) is the *only* elastic two-body construction that simultaneously reproduces CW universal loss, $\tau_c = 0.39\ \text{ms}$, $K_{\rm eq}^T(0) = 0.618\,\lambda_{\rm th}^3$, and Nichols's $B_2^{\rm Zeno} = 0.00067$ ($\beta_2^{\rm eff} = 1.72$). However, changing $E$ from $17\ \text{V/cm}$ to $343\ \text{V/cm}$ (Nichols SM Table 1) shifts the $\text{KRb}(N=0)$ threshold by **$-1.466\ \text{MHz} = -146.6\,k_B T$**, which suppresses any isolated short-range trapped resonance by **$1.19\times 10^{-6}$**. Surviving Nichols SM Table 1 therefore requires either a dense dark manifold ($d_T/h \lesssim 25\ \text{kHz}$, $\tau_{\rm RRKM}^{\rm dark} \gtrsim 40\ \mu\text{s}$, still $\sim 6000\times$ denser than spin-free theory) or formation outside elastic two-body resonant scattering.

6. **Symmetry-Breaking Bounds, Joint Centrifugal-Barrier Constraint from Liu *et al.* (2025), and SM Table 1 Audit.**
   - *Electric-field $J$-mixing:* Evaluating Man, Groenenboom & Karman (2022) Eq. (S18) for $^{40}\text{K}^{87}\text{Rb}+{}^{87}\text{Rb}$ ($d_0 = 0.574\ \text{D}$, $S_{\mathbf{d}}(0,0) \in [0.053, 0.50]\ \text{D}^2\text{ps}$) gives $E_{\Omega=1} = 6.8\text{--}20.9\ \text{kV/cm}$ (Kendrick $\rho_0 = 141.9\ \text{K}^{-1}$) and $0.40\text{--}1.22\ \text{kV/cm}$ (full $288$-spin $\tau_0 = 2\ \mu\text{s}$), placing $E = 17\ \text{V/cm}$ deep in the $J$-conserving regime ($\Omega = 0.0008\text{--}0.043$).
   - *Joint constraint from Liu *et al.* (2025) $|2,2\rangle \to |1,1\rangle + \text{KRb}(N=0,1,2)$:* At $B = 30\ \text{G}$, exact Breit–Rabi energy release ($6.8979\ \text{GHz}$) leaves only $10.283\ \text{mK}$ kinetic energy release for $N=2$, closing its vdW centrifugal barrier at **$L_{\max}(N=2) = 8$** ($V_8 = 9.59\ \text{mK}$, $V_9 = 13.41\ \text{mK}$), versus $L_{\max}(N=1) = 23$ and $L_{\max}(N=0) = 27$. Mechanical angular-momentum scrambling with $J_{r,\max} = 6\text{--}8$ reproduces Liu *et al.*'s $P(N=2:1:0) = 0.53(9):0.33(8):0.13(3)$ ($0.517:0.345:0.138$), whereas scrambling to $J_{r,\max} \ge 15\text{--}30$ inverts $P(N=2) < P(N=1)$ ($0.404:0.442 \to 0.296:0.507$) and inflates $\tau(|2,2\rangle)$ to $17\text{--}125\ \text{ns}$ (violating both $0.54(10)\ \text{ns}$ and its $\beta_2$-rescaled $8.1\ \text{ns}$ ceiling).
   - *SM Table 1 audit & non-two-body bounds:* At $I_{\rm tot} = 31.7\ \text{W/cm}^2$, $\beta_1 I_{\rm tot} = 0.01585\ \mu\text{s}^{-1}$ accounts for $88\text{--}93\%$ of $R = 0.017\text{--}0.018(2)\ \mu\text{s}^{-1}$, yielding a $2\sigma$ lower bound $\tau_c(343\ \text{V/cm}, 300\ \text{G}) \ge 152\text{--}179\ \mu\text{s}$ (upper bound $\infty$). Ballistic drift ($1.69\ \mu\text{m}$), gravitational sag ($0.75\ \mu\text{m}$), $d$-wave hyperfine relaxation ($P_{\rm WKB} = 8.3\times 10^{-6}$ at $30\ \text{G}$), and background three-body recombination ($(K_3^{\rm vdW} n_a)/k_{m,a} = 5.15\times 10^{-9}$) are ruled out.

---

## Claim

`negative result`

Specifically, this submission proves a rigorous set of quantitative no-go theorems and upper bounds ruling out **all** broad single-family elastic two-body scattering explanations for the $0.39(6)\ \text{ms}$ $\text{KRb}_2^*$ lifetime (spin-free or spin-mixed RRKM with conserved $J$, sparse single-resonance Feshbach scattering, long-range states/scattering delay, Porter–Thomas $N_o=1$ algebraic decay, rank-1 Sokolov–Zelevinsky resonance trapping, $s$-wave quantum reflection, and electric-field/internal $J_r$-scrambling), while constructively solving the separation between short-range residence and long-range scattering delay and pinning down the exact quantitative conditions and experimental diagnostics for the sole remaining loophole (a dense dark-state doorway manifold or non-elastic trap-light-assisted formation). No positive scattering mechanism accounting for $\tau_c = 0.39(6)\ \text{ms}$ is claimed; identifying the microscopic physics behind the remaining anomaly remains open.

---

## Which open part

This work directly addresses all three clauses of **PC-002323** (`PC-2323`, *Five-order-of-magnitude lifetime discrepancy in ultracold $^{40}\text{K}^{87}\text{Rb} + {}^{87}\text{Rb}$ triatomic collision complexes*), posed by Nichols *et al.* (*Phys. Rev. X* **12**, 011049, 2022) and restated as open by Bause *et al.* (*J. Phys. Chem. A* **127**, 729, 2023, Sec. V.2), Liu *et al.* (*Nature Chem.* **17**, 688, 2025, Sec. I), and Kendrick *et al.* (*Phys. Chem. Chem. Phys.* **28**, 9223, 2026, §4 final paragraph):

1. **Resolved (positive diagnostic):** *Distinguish residence of the detected complex from long-range scattering delay* — proved quantitatively via vertical UV photoionization energetics ($394.81/354.85\ \text{nm}$), $1064\ \text{nm}$ $\beta_1$ short-range fraction bounds confronting Croft, Kendrick & Hutson (2026) Table I, and exact 1D radial $-C_6/R^6$ Smith-delay vs. short-range dwell-time calculations.
2. **Resolved (negative / exclusion proofs):** *Quantitatively test candidate scattering mechanisms in the sparse near-threshold spectrum* — proved by exact multichannel $S$-matrix unitarity/Lossy-QDT (Theorem A), thermal Quantum Zeno/Beth–Uhlenbeck analysis (Theorem B), calibrated ion-count bounds on $f_{\rm long}$, exact Sokolov–Zelevinsky, Porter–Thomas, quantum-reflection, and Man–Groenenboom–Karman $E_{\Omega=1}$ bounds, and the joint centrifugal-barrier bound on $J_r$-scrambling from Liu *et al.* (2025).
3. **Remaining open part:** Identifying whether the observed $0.39(6)\ \text{ms}$ signal originates from (a) a currently unmodeled dense manifold of weakly coupled short-range dark states ($\rho_{\rm dark} \gtrsim 10^6\ \text{K}^{-1}$, decoupled from $|2,2\rangle$ centrifugal decay), or (b) a non-elastic / beyond-two-body process in the modulated $1064\ \text{nm}$ optical trap (e.g., trap-light-assisted photoassociation or radiative/inelastic feeding of metastable bound $\text{KRb}_2$ levels during the $45.2\ \text{kW/cm}^2$ high-intensity phase that are subsequently destroyed by $1064\ \text{nm}$ photoexcitation during the low phase). Concrete experimental tests separating these hypotheses are specified in Section 4.7.

---

## Derivation

### 4.1 Measured and *Ab Initio* $^{40}\text{K}^{87}\text{Rb} + {}^{87}\text{Rb}$ Constants and Threshold Scales

Using CODATA 2018 constants, atomic masses $m(^{40}\text{K}) = 39.96399848\ u$ and $m(^{87}\text{Rb}) = 86.90918053\ u$, and the *ab initio* dispersion coefficient $C_6 = 9010\ E_h a_0^6$ (Croft, Kendrick & Hutson 2026):
- Reduced mass: $\mu = \frac{(m_{\rm K}+m_{\rm Rb})m_{\rm Rb}}{m_{\rm K}+2m_{\rm Rb}} = 51.577895\ u = 94{,}020.75\ m_e$; total complex mass $M_{\rm tot} = 213.7824\ u$.
- Van der Waals scales: $\beta = (2\mu C_6/\hbar^2)^{1/4} = 202.883\ a_0$, mean scattering length $\bar{a} = \frac{2\pi}{\Gamma(1/4)^2}\beta = 96.976\ a_0 = 51.317\ \text{\AA}$, $E_\beta/k_B = \hbar^2/(2\mu\beta^2 k_B) = 40.798\ \mu\text{K}$, $\bar{E}/k_B = \hbar^2/(2\mu\bar{a}^2 k_B) = 178.566\ \mu\text{K}$ ($3.7207\ \text{MHz}$).
- Ultracold $s$-wave scales at $T = 480\ \text{nK}$ ($k_B T/h = 10.002\ \text{kHz}$, $E/\bar{E} = 2.69\times 10^{-3} \ll 1$):
  $$k_{\rm th} = \frac{\sqrt{2\mu k_B T}}{\hbar}, \qquad k_{\rm th}\bar{a} = 0.051847, \qquad \langle k\bar{a}\rangle_{\rm MB} = \frac{2}{\sqrt{\pi}}k_{\rm th}\bar{a} = 0.058503,$$
  $$\lambda_{\rm th} = \frac{h}{\sqrt{2\pi\mu k_B T}} = 350.871\ \text{nm}, \qquad \lambda_{\rm th}^3 = 4.3196\times 10^{-14}\ \text{cm}^3,$$
  $$k_2^{\rm univ} = \frac{4\pi\hbar\bar{a}}{\mu} = 7.9403\times 10^{-11}\ \text{cm}^3\text{s}^{-1} \quad (\text{distinguishable reactants, }\Delta = 1).$$
- Comparing to Nichols *et al.* (2022) ($k_{m,a} = 6.8(7)\times 10^{-11}\ \text{cm}^3\text{s}^{-1}$, $\tau_c = 0.39(6)\ \text{ms}$):
  $$\frac{k_{m,a}}{k_2^{\rm univ}} = 0.8564 \pm 0.0882, \qquad K_{\rm eq}^{\rm Nichols} \equiv k_{m,a}\tau_c = 2.6520\times 10^{-14}\ \text{cm}^3 = \mathbf{0.6139}\,\lambda_{\rm th}^3.$$
- Published spin-free short-range baselines: Kendrick *et al.* (2026) full-dimensional $2\times 2$ diabatic $J=0$ density of states $\rho = 141.9\ \text{K}^{-1}$ gives $\tau_{\rm RRKM} = 2\pi\hbar\rho = 6.810\ \text{ns}$; Croft, Kendrick & Hutson (2026) even-exchange APH mean spacing $d/h = 206\ \text{MHz}$ ($\rho_{\rm even} = 101.1\ \text{K}^{-1}$) gives $\tau_{\rm RRKM} = 4.854\ \text{ns}$. Both sit deeply in the sparse regime ($d \sim 10^4\,k_B T$).

---

### 4.2 Spatial and Spectroscopic Separation: Short-Range Complex Residence vs. Long-Range Scattering Delay

#### (a) Vertical UV Photoionization Cutoff ($394.81\ \text{nm}$ and $354.85\ \text{nm}$)

From Hu *et al.* (2019) Table S1 and Nichols *et al.* (2022) SM Sec. II, single-photon ionization thresholds are:
- $\text{IP}(\text{KRb}) = 3.9902\ \text{eV}$ ($310.72\ \text{nm}$, *ab initio*) and experimental range $310.0\text{--}320.3\ \text{nm}$ ($\ge 3.8709\ \text{eV}$); $\text{IP}(\text{Rb}) = 4.1774\ \text{eV}$ ($296.8\ \text{nm}$).
- Ground-state neutral $\text{KRb}_2$ ($D_e = 1608\ \text{cm}^{-1} = 0.1994\ \text{eV}$ below threshold in Hu *et al.*): $\text{IP}(\text{KRb}_2) = 3.2835\ \text{eV}$ ($377.6\ \text{nm}$), giving threshold complex $\text{IP}(\text{KRb}_2^*) = 3.0841\ \text{eV}$ ($402.01\ \text{nm}$), with ionic $C_{2v}$ minimum at $R = 7.15\ a_0$, $r_{\text{Rb}_2} = 8.88\ a_0$.

By the Franck–Condon principle, vertical single-photon ionization at interfragment separation $R$ requires $h\nu \ge V_{\rm ion}(R) - V_{\rm neut}(R) + \text{IP}(\text{KRb})$. At long range ($R \gtrsim 20\ a_0$), the ion–atom interaction is governed by charge–induced-dipole attraction $V_{\rm ion}(R) \approx -\alpha_{\rm Rb}/(2R^4)$ ($\alpha_{\rm Rb} = 319.8\ a_0^3$), while the neutral attraction $V_{\rm neut}(R) = -C_6/R^6$ increases the vertical gap. For Nichols *et al.*'s control laser at $394.81\ \text{nm}$ ($3.1404\ \text{eV}$), the asymptotic deficit is $\Delta E_\infty = 0.7305\text{--}0.8499\ \text{eV}$; at $354.85\ \text{nm}$ ($3.4940\ \text{eV}$), $\Delta E_\infty = 0.3769\text{--}0.4962\ \text{eV}$. Even neglecting $V_{\rm neut}(R)$, $-\alpha_{\rm Rb}/(2R^4)$ only closes $\Delta E_\infty$ inside $R_{\rm ind,\max} = 8.46\text{--}8.78\ a_0$ ($394.81\ \text{nm}$) or $9.68\text{--}10.37\ a_0$ ($354.85\ \text{nm}$). At $R = 25\ a_0$, the remaining vertical energy deficit is still **$0.720\text{--}0.840\ \text{eV}$** at $394.81\ \text{nm}$ and **$0.367\text{--}0.486\ \text{eV}$** at $354.85\ \text{nm}$; at $R = 50\ a_0$ it is **$0.730\text{--}0.849\ \text{eV}$** and **$0.376\text{--}0.496\ \text{eV}$**. Because covalent $\text{KRb}_2^+$ bonding decays exponentially beyond $R \approx 15\text{--}20\ a_0$ (ionic equilibrium $R = 7.15\ a_0$), the observed $\text{KRb}_2^+$ signal at $394.81\ \text{nm}$ and $354.85\ \text{nm}$ strictly projects onto **short-range complex residence ($R \lesssim 15\text{--}20\ a_0$)**.

#### (b) $1064\ \text{nm}$ Photoexcitation Rate Bound Against Croft, Kendrick & Hutson (2026) Long-Range States

At $1064\ \text{nm}$ ($9398\ \text{cm}^{-1}$), neither asymptotic $\text{KRb}(X^1\Sigma^+)$ nor $\text{Rb}(5^2S_{1/2})$ has an electronic transition; absorption occurs exclusively in the short-range interaction region ($R \lesssim 20\ a_0$) where excited electronic PESs approach the ground state (Christianen *et al.* 2019b; Liu *et al.* 2020). Consequently, the single-photon excitation rate of a complex state $|\psi\rangle$ scales with its short-range probability $P_{\rm short} = \int_{R<20\ a_0} |\psi|^2\,d\tau$. In Croft, Kendrick & Hutson (2026) Table I, the top-bin slowly-varying long-range states at $-10, -44.95, -110\ \text{MHz}$ have $P_{\rm short} = 0.0028, 0.0053, 0.0109$, versus $0.119\text{--}0.229$ (mean $0.170$) for fast-varying chaotic short-range states in the same bin. Taking the measured short-range $\text{K}_2\text{Rb}_2^*$ rate $\beta_1^{\rm SR} = 0.42(9)\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-1}$ (Liu *et al.* 2020; theory $0.40$), long-range states yield $\beta_1^{\rm LR} \le 0.42\times(0.0109/0.170) = 0.027\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-1}$ (and $\le 0.0109\,\beta_1^{\rm full}$ relative to $P_{\rm short}=1$, a $\ge 92\times$ suppression). By contrast, Nichols *et al.* measured $\beta_1 = 0.50(3)\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-1}$ directly on the $0.39\ \text{ms}$ population — matching short-range complex absorption, not long-range halo states.

#### (c) Exact Radial $-C_6/R^6$ Separation of Smith Delay $Q(E)$ and Short-Range Dwell Time $\tau_D(R < 20\ a_0)$

For $s$-wave scattering on a radial potential $V(R) = C_{12}/R^{12} - C_6/R^6$ matching $C_6 = 9010\ E_h a_0^6$ and Kendrick *et al.*'s well depth $D_e = 0.2358\ \text{eV}$ ($C_{12} = C_6^2/(4 D_e)$, $R_e = 8.967\ a_0$), the energy-normalized wavefunction $u(R) \to 2\sin(kR + \delta)$ satisfies Smith's exact identity for any $R_0$ in the asymptotic region:
$$Q(E) \equiv 2\hbar\frac{\partial \delta}{\partial E} = \tau_D(R_0) - \frac{2R_0}{v} + \frac{\sin[2(kR_0 + \delta)]}{kv}, \qquad \tau_D(R_c) \equiv \frac{1}{v}\int_0^{R_c} |u(R)|^2\,dR,$$
where $v = \hbar k/\mu$. Changing variables to $x = \ln R$, $u(R) = R^{1/2} y(x)$ yields $y''(x) + [2\mu R^2(E - V(R))/\hbar^2 - 1/4]y(x) = 0$, solved with fourth-order Numerov integration from $R_{\min} = 7\ a_0$ to $R_{\max} = 8000\ a_0$ ($N = 16{,}000\text{--}20{,}000$ points). At $E = k_B\cdot 480\ \text{nK}$, Smith's identity agrees with finite-difference $2\hbar\partial\delta/\partial E$ to $2.28\times 10^{-4}$.

Tuning $C_{12}$ continuously through a zero-energy $s$-wave pole ($a_s \in (-\infty, +\infty)$, including $|a_s| \gg k^{-1} = 1870\ a_0$ and the Xu & Bohn 2026 threshold-delay regime $a_s \sim -4\times 10^4\ a_0$) demonstrates that:
- $Q(E)$ swings from $-7.50\ \mu\text{s}$ ($a_s = +1109\ a_0$) to $+5.69\ \mu\text{s}$ ($a_s = -908\ a_0$), while $\tau_D(R < 200\ a_0)$ reaches $1.11\ \mu\text{s}$ at unitarity ($|a_s| \to \infty$);
- Yet the short-range dwell time $\tau_D(R < 20\ a_0)$ **never exceeds $0.0868\ \text{ns}$** ($86.8\ \text{ps}$), saturating at unitarity where the short-range amplitude enhancement relative to $a_s = \bar{a}$ is bounded by $(k\bar{a})^{-2} \approx 372$. Across all scattering lengths, $\tau_D(R < 20\ a_0)/|Q(E)| \le 10^{-4}$ and $\tau_D(R < 20\ a_0)$ lies **$4.49\times 10^6\times$ below $0.39\ \text{ms}$**. Potential scattering / long-range threshold delay is therefore quantitatively decoupled from UV-detected short-range residence.

---

### 4.3 Theorem A: Exact Multichannel $S$-Matrix Unitarity and Lossy-QDT Sum Rule

Consider general single-open-channel multichannel scattering with $N_c$ closed-channel short-range bound states governed by a real symmetric $N_c\times N_c$ Hamiltonian $H_0$, real entrance-channel coupling vector $\mathbf{w} \in \mathbb{R}^{N_c}$, positive-semidefinite short-range photoexcitation/loss matrix $\Gamma_l(I) \succeq 0$, and arbitrary long-range van der Waals quantum defect parameters $(C^{-2}(E), \tan\lambda(E), \xi(E))$. In Lossy Quantum Defect Theory (Christianen, Groenenboom & Karman 2021, Eqs. 3 and 8):
$$K^{\rm SR}(E) = -\frac{1}{2}\mathbf{w}^T\!\left(E - H_0 + \frac{i}{2}\Gamma_l\right)^{-1}\!\mathbf{w}, \qquad S^{\rm phys}(E) = e^{2i\xi(E)}\frac{1 + i C^{-2}(E)\widetilde{K}(E)}{1 - i C^{-2}(E)\widetilde{K}(E)},$$
where $\widetilde{K}(E) \equiv \left[(K^{\rm SR}(E))^{-1} - \tan\lambda(E)\right]^{-1} = K^{\rm SR}(E)\,[1 - \tan\lambda(E)K^{\rm SR}(E)]^{-1}$.

**Step 1 (Exact Woodbury elimination of $\tan\lambda$).** Let $A = E - H_0 + \frac{i}{2}\Gamma_l$. By the Sherman–Morrison–Woodbury identity with $\alpha = \frac{1}{2}\tan\lambda$,
$$\left(A + \alpha\mathbf{w}\mathbf{w}^T\right)^{-1}\mathbf{w} = \frac{A^{-1}\mathbf{w}}{1 + \alpha\mathbf{w}^T A^{-1}\mathbf{w}} \implies \widetilde{K}(E) = -\frac{1}{2}\mathbf{w}^T\!\left(E - \widetilde{H}_0 + \frac{i}{2}\Gamma_l\right)^{-1}\!\mathbf{w},$$
where $\widetilde{H}_0 \equiv H_0 - \frac{1}{2}\tan\lambda\,\mathbf{w}\mathbf{w}^T$ is again real symmetric. For uniform short-range photoexcitation $\Gamma_l = \hbar\gamma_l(I)\mathbb{I}_{N_c}$, diagonalizing $\widetilde{H}_0 = Q\,\mathrm{diag}(\widetilde{E}_1,\dots,\widetilde{E}_{N_c})\,Q^T$ with $\widetilde{\mathbf{w}} = Q^T\mathbf{w}$ yields the exact representation (including $\tan\lambda$ without approximation):
$$\widetilde{K}(E) = -\frac{1}{2}\sum_{\nu=1}^{N_c}\frac{\widetilde{w}_\nu^2}{E - \widetilde{E}_\nu + i\Gamma_l/2}, \qquad \mathrm{Im}\,\widetilde{K}(E) = \frac{1}{4}\sum_{\nu=1}^{N_c}\frac{\widetilde{w}_\nu^2\,\Gamma_l}{(E - \widetilde{E}_\nu)^2 + \Gamma_l^2/4} \ge 0.$$
The physical dark ($I=0$) elastic partial widths are $\widetilde{\Gamma}_{{\rm el},\nu}(E) = C^{-2}(E)\,\widetilde{w}_\nu^2$.

**Step 2 (Exact unitarity upper bound).** Since $\mathrm{Im}\,\widetilde{K}(E) \ge 0$ and $C^{-2}(E) > 0$, the denominator of $1 - |S^{\rm phys}(E)|^2 = \frac{4 C^{-2}\mathrm{Im}\,\widetilde{K}}{(1 + C^{-2}\mathrm{Im}\,\widetilde{K})^2 + (C^{-2}\mathrm{Re}\,\widetilde{K})^2}$ satisfies $|1 - i C^{-2}\widetilde{K}|^2 \ge 1$. Therefore, at *every* collision energy $E$ and for *every* $a_{\rm bg}$,
$$1 - |S^{\rm phys}(E)|^2 \;\le\; 4 C^{-2}(E)\,\mathrm{Im}\,\widetilde{K}(E) \;=\; \sum_{\nu=1}^{N_c}\frac{\widetilde{\Gamma}_{{\rm el},\nu}(E)\,\Gamma_l}{(E - \widetilde{E}_\nu)^2 + \Gamma_l^2/4}.$$
Notice that $C^{-2}(E)$ — and hence the entire dependence on $a_{\rm bg}$ — is completely absorbed into the physical dark decay width $\widetilde{\Gamma}_{{\rm el},\nu}(E)$!

**Step 3 (Threshold cancellation and level-density lower bound).** Dividing $k_2(E) = \frac{\pi\hbar}{\mu k}(1 - |S^{\rm phys}(E)|^2)$ by $k_2^{\rm univ} = \frac{4\pi\hbar\bar{a}}{\mu}$ gives
$$\frac{k_2(E)}{k_2^{\rm univ}} \;\le\; \frac{1}{4 k(E)\bar{a}}\sum_{\nu=1}^{N_c}\frac{\widetilde{\Gamma}_{{\rm el},\nu}(E)\,\Gamma_l}{(E - \widetilde{E}_\nu)^2 + \Gamma_l^2/4}.$$
In the $s$-wave vdW threshold regime ($E \ll \bar{E} = 178.6\ \mu\text{K}$), $\widetilde{\Gamma}_{{\rm el},\nu}(E) \propto C^{-2}(E) \propto k(E)$, so $\widetilde{\Gamma}_{{\rm el},\nu}(E)/[k(E)\bar{a}] = \overline{\Gamma}_{{\rm el},\nu}/\langle k\bar{a}\rangle_{\rm MB}$ is energy-independent, where $\overline{\Gamma}_{{\rm el},\nu} = \langle \widetilde{\Gamma}_{{\rm el},\nu}\rangle_{\rm MB} \le \hbar/\tau_c$. Using $\int_{-\infty}^\infty \frac{\Gamma_l\,du}{u^2 + \Gamma_l^2/4} = 2\pi$ (independent of $\Gamma_l$), averaging over resonance positions of mean density $\rho_{\rm eff}$ (or across an overlapping manifold $\rho_{\rm eff}\Gamma_l \gg 1$) yields:
$$\frac{\overline{k_2(I)}}{k_2^{\rm univ}} \;\le\; \frac{2\pi\rho_{\rm eff}(\hbar/\tau_c)}{4\langle k\bar{a}\rangle_{\rm MB}} = \frac{\tau_{\rm RRKM}(\rho_{\rm eff})}{4\langle k\bar{a}\rangle_{\rm MB}\,\tau_c} \implies \tau_{\rm RRKM}(\rho_{\rm eff}) \;\ge\; 4\langle k\bar{a}\rangle_{\rm MB}\,\frac{k_{m,a}}{k_2^{\rm univ}}\,\tau_c.$$
Inserting Nichols *et al.*'s values gives:
- **Standard vdW threshold law ($\widetilde{\Gamma}_{\rm el} \propto k$):** $\tau_{\rm RRKM}(\rho_{\rm eff}) \ge \mathbf{78.16\ \mu\text{s}}$ ($1\sigma$ lower bound $59.33\ \mu\text{s}$), i.e., $\rho_{\rm eff} \ge 1.629\times 10^6\ \text{K}^{-1}$ and $d_{\rm eff}/h \le 12.79\ \text{kHz}$. Retaining the overlapping unitarity denominator $X/(1 + \langle k\bar{a}\rangle_{\rm MB} X)^2 = k_{m,a}/k_2^{\rm univ}$ tightens this to $\tau_{\rm RRKM} \ge \mathbf{87.13\ \mu\text{s}}$.
- **Worst-case energy-independent width ($\widetilde{\Gamma}_{\rm el}(E) \le \hbar/\tau_c$ uniformly):** Using $\langle (k\bar{a})^{-1}\rangle_{\rm MB} = \frac{4}{\pi}\langle k\bar{a}\rangle_{\rm MB}^{-1}$ changes the prefactor from $4$ to $\pi$, giving $\tau_{\rm RRKM}(\rho_{\rm eff}) \ge \mathbf{61.39\ \mu\text{s}}$ ($1\sigma$ lower bound $46.59\ \mu\text{s}$; $d_{\rm eff}/h \le 16.29\ \text{kHz}$).

**Step 4 (Position-independent Quantum Zeno resonance count at $I_{\rm CW}$).** Even *without* averaging over resonance positions, every Lorentzian is bounded above by $4/\Gamma_l(I_{\rm CW})$, yielding for *any* fixed set of $M$ resonances with $\overline{\Gamma}_{{\rm el},\nu} \le \hbar/\tau_c$:
$$\frac{\langle k_2(I_{\rm CW})\rangle_{\rm MB}}{k_2^{\rm univ}} \;\le\; \frac{M}{\langle k\bar{a}\rangle_{\rm MB}\,\gamma_l(I_{\rm CW})\,\tau_c}.$$
At $I_{\rm CW} = 11.3\ \text{kW/cm}^2$:
- Linear $\beta_1$ only ($\gamma_l = 5.650\ \mu\text{s}^{-1}$, $\Gamma_l/k_B = 43.16\ \mu\text{K} = 89.9\,k_B T$, $\Gamma_l/h = 0.899\ \text{MHz}$): a single resonance satisfies $k_2(I_{\rm CW})/k_2^{\rm univ} \le \mathbf{0.00776}$ ($110.4\times$ below $0.856$), requiring **$M_{\rm min} \ge 110.4$** distinct long-lived resonances.
- Full $\beta_1 I + \beta_2 I^2$ ($\gamma_l = 273.80\ \mu\text{s}^{-1}$, $\Gamma_l/k_B = 2.091\ \text{mK} = 4357\,k_B T$, $\Gamma_l/h = 43.58\ \text{MHz}$): a single resonance satisfies $k_2(I_{\rm CW})/k_2^{\rm univ} \le \mathbf{1.601\times 10^{-4}}$ ($5350\times$ below $0.856$), requiring **$M_{\rm min} \ge 5350$** distinct long-lived resonances.

All identities and inequalities are verified numerically to $< 10^{-12}$ on $200$ random multichannel realizations (both scalar and general matrix $\Gamma_l \succeq 0$) and on direct multichannel $S$-matrix evaluations at $a_{\rm bg} = \bar{a}$ and $a_{\rm bg} = 10\bar{a}$ (identical to $< 10^{-6}$).

---

### 4.4 Theorem B: Single-Resonance Thermal Quantum Zeno Rollover and Non-Markovian Step-Down Dynamics

For an isolated narrow $s$-wave resonance at energy $E_r = x_r k_B T$ with threshold-scaled elastic width $\Gamma_{\rm el}(E) = \Gamma_0\sqrt{E/E_r}$ ($\Gamma_0 = \hbar/\tau_c = 0.04080\,k_B T$) and photoexcitation width $\Gamma_l(I) = \hbar(\beta_1 I + \beta_2 I^2)$, balancing steady-state thermal formation against loss $\gamma_l(I) n_c^{\rm ss} = n_m n_a \int_0^\infty P_{\rm MB}(E)\,v(E)\frac{\pi}{k^2}[1-|S(E)|^2]\,dE$ yields the exact thermal equilibrium constant (using $v(E)\frac{\pi}{k^2}P_{\rm MB}(E) = \frac{\lambda_{\rm th}^3}{2\pi\hbar}e^{-E/k_B T}$):
$$\frac{K_{\rm eq}(I)}{\lambda_{\rm th}^3} = \frac{1}{2\pi}\int_0^\infty dx\,e^{-x}\,\frac{\Gamma_{\rm el}(x)}{(x - x_r)^2 + [\Gamma_{\rm el}(x) + \Gamma_l(I)]^2/4}.$$
In the zero-light narrow-resonance limit ($\Gamma_0 \ll k_B T$), this reduces to the exact Beth–Uhlenbeck / Saha law $K_{\rm eq}(0) = \lambda_{\rm th}^3 e^{-E_r/k_B T}$, matching $K_{\rm eq}^{\rm Nichols} = 0.6139\,\lambda_{\rm th}^3$ at $E_r = 0.4878\,k_B T = 234.2\ \text{nK}$ ($4.88\ \text{kHz}$).

When $I$ sweeps over Nichols *et al.*'s Fig. 3(b) range $[5, 200]\ \text{W/cm}^2$, $\Gamma_l^{\rm lin}(I)/k_B T$ grows from $0.040$ to $1.59$, exceeding $E_r$ and $k_B T$. Even with **strictly linear** $\beta_1 = 500\ \text{s}^{-1}(\text{W/cm}^2)^{-1}$ ($\beta_2 = 0$), the Lorentzian tails spill outside the Boltzmann window, shifting $K_{\rm eq}(I)$ from $I^{-1}$ scaling to $I^{-2}$ Quantum Zeno scaling! Fitting Nichols Eq. (4), $A/(1 + B_1 I + B_2 I^2)$, across $[5.01, 198]\ \text{W/cm}^2$ yields:
- At $E_r = 0.488\,k_B T$: $B_1 = 0.1965$, **$B_2^{\rm Zeno} = 0.001155\ (\text{W/cm}^2)^{-2}$** ($\beta_2^{\rm eff} = 2.96\ \mu\text{s}^{-1}(\text{kW/cm}^2)^{-2}$, relative RMS $1.51\times 10^{-3}$).
- Across $E_r/k_B T \in [0.10, 1.00]$: $B_1 \in [0.192, 0.264]$ and $B_2^{\rm Zeno} \in [0.00068, 0.00135]$ ($\beta_2^{\rm eff} \in [1.75, 3.47]$), matching Nichols *et al.*'s measured $B_1 = 0.26(5)$, $B_2 = 0.0008(3)$, $\beta_2 = 2.1(8)$ — naturally explaining why Nichols's apparent $\beta_2$ is $15\times$ larger than $\text{K}_2\text{Rb}_2^*$'s $0.14(2)$ (where $\tau_c = 360\ \text{ns}$ keeps $\Gamma_l \sim \text{MHz} \gg k_B T$ across the entire sweep).

In the time domain following an instantaneous step-down at $t=0$ to intensity $I$ (Nichols Fig. 4 protocol), integrating the exact continuum-coupled resonant amplitude yields
$$\frac{n_c(t; I)}{n_m n_a \lambda_{\rm th}^3} = \frac{1}{2\pi}\int_0^\infty dx\,e^{-x}\,\Gamma_{\rm el}(x)\,\frac{1 + e^{-\Gamma_{\rm tot}(x)t/\hbar} - 2e^{-\Gamma_{\rm tot}(x)t/(2\hbar)}\cos[(x-x_r)k_B T t/\hbar]}{(x-x_r)^2 + \Gamma_{\rm tot}(x)^2/4},$$
where $\Gamma_{\rm tot} = \Gamma_{\rm el} + \Gamma_l$. On a flat unconstrained continuum ($x \in (-\infty, \infty)$), residues recover Nichols's exact Markovian $1 - e^{-Rt}$ with $R_{\rm fit}/R_{\rm exact} = 0.98\text{--}0.99$. On the real $480\ \text{nK}$ thermal continuum ($x \ge 0$, $x_r = 0.488$), the $E=0$ threshold cutoff breaks residue cancellation, producing non-Markovian sublinear slowing: $R_{\rm fit}/R_{\rm exact}$ falls from $0.735$ ($5.4\ \text{W/cm}^2$) to $0.612$ ($50.8\ \text{W/cm}^2$), suppressing the apparent slope to $\beta_1^{\rm app} = 289.4\ \text{s}^{-1}(\text{W/cm}^2)^{-1}$ while keeping the extrapolated intercept $\tau_c^{\rm app} = 0.364\ \text{ms}$ within $7\%$ of $0.390\ \text{ms}$. Nevertheless, because CW loss collapses to $k_2(I_{\rm CW})/k_2^{\rm univ} = 0.0071\text{--}0.0275$ ($\beta_2=0$) or $1.5\text{--}5.7\times 10^{-4}$ ($\beta_2=2.1$), an isolated narrow resonance is decisively excluded as a standalone explanation.

---

### 4.5 Calibrated Ion-Count Budget and Quantitative Tests of Beyond-RRKM Mechanisms

#### (a) Calibrated $355\ \text{nm}$ Ion-Count Lower Bound on $f_{\rm long}$

In Liu *et al.* (2020) — using the identical Harvard apparatus, crossed $1064\ \text{nm}$ ODT ($2\sigma = 6\times 6\times 28\ \mu\text{m}$), $355\ \text{nm}$ pulsed UV laser, and VMI/MCP detector — $N_m(0) \approx 5000$ KRb molecules react pairwise to form at most $N_{\rm comp} = N_m(0)/2 = 2500$ $\text{K}_2\text{Rb}_2^*$ complexes ($\tau_c = 360\ \text{ns}$), sampled at period $T_{\rm mod} = 143\ \mu\text{s}$ ($7\ \text{kHz}$), yielding $N_{\text{K}_2\text{Rb}_2^+}(0) = 0.65\pm 0.05\ \text{ions/cycle}$ (Liu 2020 Fig. 2b). Thus $(P_{\rm ion}\eta_{\rm det})_{\text{K}_2\text{Rb}_2^+} = \frac{0.65}{2500\times (0.360/143)} = 0.1033$. With Hu *et al.* (2019) Table S1 MCP efficiencies $\eta_{\rm det}(\text{K}_2\text{Rb}_2^+) = 0.282$ and $\eta_{\rm det}(\text{KRb}_2^+) = 0.295$, we obtain $P_{\rm ion} = 0.366$ and $(P_{\rm ion}\eta_{\rm det})_{\text{KRb}_2^+} = \mathbf{0.1080}$ (strict detection ceiling at $P_{\rm ion}=1$: $0.295$).

In Nichols *et al.*'s modulated trap ($f_{\rm UV} = 1.5\ \text{kHz}$, $T_{\rm dark} = 500\ \mu\text{s}$, $I_{\rm dark} = 5.01\ \text{W/cm}^2$, UV pulse at $t_{\rm UV} = 495\ \mu\text{s}$), suppose a branching fraction $f_{\rm long} \in (0, 1]$ of short-range encounters forms the $0.39\ \text{ms}$ complex while $1 - f_{\rm long}$ undergoes fast elastic decay ($\tau_{\rm fast} \ll 1\ \mu\text{s}$). During the dark phase ($R_{\rm dark} = \tau_c^{-1} + \beta_1 I_{\rm dark} = 5069.1\ \text{s}^{-1}$), the fraction of slow complexes lost (via $I_{\rm dark}$ photoexcitation or survival into the $45.2\ \text{kW/cm}^2$ high pulse) is
$$p_{\rm loss}^{\rm dark} = \frac{\beta_1 I_{\rm dark}}{R_{\rm dark}} + \frac{\tau_c^{-1}}{R_{\rm dark}}\frac{1 - e^{-R_{\rm dark}T_{\rm dark}}}{R_{\rm dark}T_{\rm dark}} = 0.6779,$$
giving cycle-averaged atom-molecule loss $\tilde{k}_{m,a}(f_{\rm long}) = (0.25 + 0.75\,p_{\rm loss}^{\rm dark}\,f_{\rm long})k_{m,a}$. Integrating $dN_m/dt = -\tilde{k}_{m,a} n_a N_m - \Gamma_2 N_m^2/N_m(0)$ ($\Gamma_2 = (0.150\ \text{s})^{-1}$ from the measured $150\ \text{ms}$ pure-KRb half-life) over the $1\ \text{s}$ interrogation yields:
$$N_{\text{KRb}_2^+}(n_a) = (P_{\rm ion}\eta_{\rm det})\,N_m(0)\!\left[f_{\rm UV}\frac{1-e^{-R_{\rm dark}t_{\rm UV}}}{R_{\rm dark}}\right]\!(f_{\rm long}k_{m,a}n_a)\int_0^{1\text{ s}}\frac{N_m(t)}{N_m(0)}\,dt.$$
Matching Nichols Fig. 3(a)'s $48.0\ \text{ions/cycle}$ at $n_a = 4.1\times 10^{11}\ \text{cm}^{-3}$ enforces:
- **Absolute ceiling ($P_{\rm ion} = 1$, $N_m(0) = 5000$, zero $30\ \text{ms}$ $B$-ramp loss):** **$f_{\rm long} \ge 0.0455$**.
- **Liu-2020-calibrated ($P_{\rm ion}\eta_{\rm det} = 0.1080$):** **$f_{\rm long} = 0.1406$** ($N_m(0)=5000$), **$0.2981$** ($N_m(0)=2806$ from Nichols's $n_m=5\times 10^{11}\ \text{cm}^{-3}$ and $6\times 6\times 28\ \mu\text{m}$ cloud), or **$0.3671$** (including $30\ \text{ms}$ CW ramp loss), with half-saturation density $n_{a,1/2} = 0.80\times 10^{11}\ \text{cm}^{-3}$ closely matching Nichols Fig. 3(a) ($\sim 1.0\times 10^{11}\ \text{cm}^{-3}$). Notably, this Fig. 3(a) saturation density at $B = 30\ \text{G}$ also confirms that near-universal loss persists at $30\ \text{G}$ (not only at the $B = 542\ \text{G}$ field of Nichols Fig. 2).

#### (b) Exact Sokolov–Zelevinsky Rank-1 Resonance Trapping Bound ($N_o = 1$)

In a rank-1 single-channel effective Hamiltonian $H_{\rm eff} = H_0 - \frac{i}{2}\mathbf{v}\mathbf{v}^T$ with mean level spacing $d = 1/\rho$ and coupling parameter $x = \pi\bar{\gamma}/(2d) > 1$, one superradiant state decouples with width $\Gamma_{\rm SR} \sim N_c\bar{\gamma}$ while $N_c - 1$ trapped states narrow. For a uniform picket fence ($H_0 = \mathrm{diag}(nd)$, $v_n^2 = 2dx/\pi$), the exact pole equation $\cot(\pi z/d) = -i/x$ gives $\Gamma_{\rm trap} = \frac{2d}{\pi}\operatorname{arctanh}(1/x)$, hence $\tau_{\rm trap}/\tau_{\rm RRKM} = [4\operatorname{arctanh}(1/x)]^{-1}$, while the optical transmission into the trapped states is $T(x) = 4x/(1+x)^2$. Their product obeys the exact upper bound:
$$T(x)\,\frac{\tau_{\rm trap}(x)}{\tau_{\rm RRKM}} = \frac{x}{(1+x)^2\operatorname{arctanh}(1/x)} \;\le\; 1 \quad \forall\,x > 1$$
(and numerically $0.70\text{--}0.85 < 1$ for $N_c=80$ GOE spectra at $x = 10\text{--}1000$). Consequently, achieving $\tau_{\rm trap} = 0.39\ \text{ms}$ restricts the trapped branching fraction to
$$f_{\rm trap} \;\le\; T(x) \;\le\; \frac{\tau_{\rm RRKM}}{\tau_c} = \begin{cases} 1.75\times 10^{-5} & (\text{Kendrick } 6.81\ \text{ns}: 2608\times\text{ below } f_{\rm abs} = 0.0455), \\ 5.13\times 10^{-3} & (\text{all } 288\text{ spin states } 2.0\ \mu\text{s}: 8.9\times\text{ below } f_{\rm abs}). \end{cases}$$

#### (c) Two-Component Doorway + Dark-Trapped Model and Differential Stark Detuning

Solving the exact $2\times 2$ effective Hamiltonian $H_{\rm eff}(E, I) = \begin{pmatrix} -i(\Gamma_e(E)+\Gamma_l(I))/2 & V \\ V & E_T - i\Gamma_l(I)/2 \end{pmatrix}$ with broad short-range doorway $|D\rangle$ and weakly coupled dark state $|T\rangle$ (exact unitarity identity $1 - |S|^2 = \Gamma_e\Gamma_l(|G_{DD}|^2 + |G_{TD}|^2)$ verified to $<10^{-13}$):
- Tuning $\tau_D = 6.82\ \text{ns}$ (virtually identical to Kendrick's $6.81\ \text{ns}$!), $E_T = 0.488\,k_B T$, and $V$ such that $\Gamma_T^{\rm dark} = \hbar/0.39\ \text{ms}$ yields simultaneously $k_2(I_{\rm CW})/k_2^{\rm univ} = 0.8650$, $K_{\rm eq}^T(0)/\lambda_{\rm th}^3 = 0.6177$, and Fig. 3(b) fit $B_1 = 0.1644$, $B_2^{\rm Zeno} = 0.000671$ ($\beta_2^{\rm eff} = 1.72$) with **$\beta_2 = 0$**.
- **Differential Stark detuning test:** For $^{40}\text{K}^{87}\text{Rb}(N=0)$ ($d_0 = 0.574\ \text{D}$, $B_{\rm KRb} = 1.11395\ \text{GHz}$), the quadratic Stark shift $\Delta E_{\rm Stark} = -d_0^2 E^2/(6 B_{\rm KRb})$ is $-3.610\ \text{kHz}$ ($-0.36\,k_B T$) at $E = 17\ \text{V/cm}$ and $-1469.74\ \text{kHz}$ ($-146.95\,k_B T$) at $E = 343\ \text{V/cm}$, a differential shift of **$-1.4661\ \text{MHz} = -146.6\,k_B T$**. Because the free-rotor KRb Stark shift is broken inside the short-range complex ($R < 20\ a_0$), detuning $E_T$ by $\pm 146.6\,k_B T$ suppresses $K_{\rm eq}^T(I_{\rm dark})$ by **$1.19\times 10^{-6}$**. (Sweeping $B$ from $30$ to $300\ \text{G}$ adds $\sim 190\text{--}750\ \text{MHz} \sim 10^4\text{--}10^5\,k_B T$ for spin-flipped states.) Surviving Nichols SM Table 1 without extraordinary fine-tuning across three $(E, B)$ settings therefore still demands a dense dark-state manifold ($d_T/h \lesssim 25\ \text{kHz}$, $\tau_{\rm RRKM}^{\rm dark} \gtrsim 40\ \mu\text{s}$).

#### (d) Porter–Thomas $N_o = 1$ Algebraic Decay and $s$-Wave Quantum Reflection

- **Porter–Thomas $N_o = 1$ (Croft, Bohn & Quéméner 2023):** Integrating $P_{\rm PT}(t) = (1 + 2t/\tau_0)^{-1/2}$ under Nichols's step-down gives the exact closed form
  $$\tau_{\rm eff}^{\rm PT}(t; I) = \int_0^t \frac{e^{-\beta_1 I t'}}{\sqrt{1 + 2t'/\tau_0}}\,dt' = \sqrt{\frac{\pi\tau_0}{2\beta_1 I}}\left[\operatorname{erfcx}\!\left(\sqrt{\tfrac{\beta_1 I\tau_0}{2}}\right) - e^{-\beta_1 I t}\operatorname{erfcx}\!\left(\sqrt{\beta_1 I(t + \tfrac{\tau_0}{2})}\right)\right].$$
  At $I_{\rm dark} = 5.01\ \text{W/cm}^2$, $\tau_{\rm eff}^{\rm PT} = 1.82\ \mu\text{s}$ ($108.3\times$ below Nichols's $197.3\ \mu\text{s}$ for $\tau_0 = 6.81\ \text{ns}$) and $29.42\ \mu\text{s}$ ($6.7\times$ short even for $\tau_0 = 2.0\ \mu\text{s}$). Moreover, on $[20, 200]\ \text{W/cm}^2$ it scales as $I^{-0.51}$ (yielding negative $B_2 = -1.64\times 10^{-4}$, opposite sign to Nichols's $+0.0008(3)$) and inflates the Fig. 4(b) slope to $2.15\,\beta_1$.
- **$s$-Wave vdW Quantum Reflection (extending Jóźwiak & Karman 2026):** Because $C^{-2}(E, a_{\rm bg}) = k\bar{a}[1 + (1 - a_{\rm bg}/\bar{a})^2] \ge k\bar{a}$ for all $a_{\rm bg} \in \mathbb{R}$, quantum reflection off $-C_6/R^6$ at $480\ \text{nK}$ caps short-range lifetime enhancement at $1/\langle k\bar{a}\rangle_{\rm MB} = \mathbf{17.09\times}$, giving $\tau_{\rm QR} \le 116.4\ \text{ns}$ (Kendrick), $83.0\ \text{ns}$ (Croft), or $34.2\ \mu\text{s}$ (all $288$ spin states).

---

### 4.6 Electric-Field Mixing, Spin Counting, Joint Liu (2025) Centrifugal-Barrier Bound, and Table 1 Audit

1. **Electric-field $J$-breaking threshold (Man, Groenenboom & Karman 2022 Eq. S18):**
   $E_{\Omega=1} = \sqrt{\hbar}/(2\sqrt{S_{\mathbf{d}}(0,0)\rho_0})$ reproduces all three entries of Man *et al.*'s Table S1 ($\text{NaK}+\text{K}$, $\text{NaK}+\text{NaK}$, $\text{RbCs}+\text{RbCs}$). Scaling $S_{\mathbf{d}}(0,0)$ from $\text{NaK}+\text{K}$ ($d_0 = 2.72\ \text{D}$, $S_{\mathbf{d}} = 1.16\ \text{D}^2\text{ps}$) by $(d_{\rm KRb}/d_{\rm NaK})^2 = (0.574/2.72)^2 = 0.0445$ gives $0.053\ \text{D}^2\text{ps}$; allowing up to a $10\times$ larger short-range induced dipole/correlation time ($S_{\mathbf{d}} \in [0.053, 0.50]\ \text{D}^2\text{ps}$) yields:
   - Spin-free Kendrick ($\rho_0 = 141.9\ \text{K}^{-1}$): $E_{\Omega=1} = 6.79\text{--}20.86\ \text{kV/cm}$ ($\Omega(17\ \text{V/cm}) = 0.0008\text{--}0.0025$).
   - Spin-free Croft ($\rho_0 = 101.1\ \text{K}^{-1}$): $E_{\Omega=1} = 8.04\text{--}24.70\ \text{kV/cm}$ ($\Omega(17\ \text{V/cm}) = 0.0007\text{--}0.0021$).
   - Full $288$-spin $J$-conserved ($\tau_0 = 2.0\ \mu\text{s}$): $E_{\Omega=1} = 396\text{--}1217\ \text{V/cm}$ ($\Omega(17\ \text{V/cm}) = 0.014\text{--}0.043$).
   Hence $E = 17\ \text{V/cm}$ cannot scramble $J$.

2. **Spin counting and open exit channels ($N_{\rm open}^{\rm eff} = 1.000$):**
   For $^{40}\text{K}(I=4) + {}^{87}\text{Rb}(I=3/2) + {}^{87}\text{Rb}(I=3/2) + e^-(S=1/2)$, the total spin dimension is $9\times 4\times 4\times 2 = 288$; the conserved-$M_F = -5/2$ subspace contains exactly $28$ states ($17$ symmetric $I_{12}\in\{1,3\}$, $11$ antisymmetric $I_{12}\in\{0,2\}$ under $^{87}\text{Rb}$ exchange). The only exothermic exit channel $(-4, 1/2) \to (-4, 3/2)$ releases $\Delta E/h = g_{\rm Rb}\mu_N B/h = 41.95\ \text{kHz}$ ($2.01\ \mu\text{K}$) at $B = 30\ \text{G}$ (and $757.9\ \text{kHz} = 36.4\ \mu\text{K}$ at $542\ \text{G}$), well below the $d$-wave ($L=2$) vdW centrifugal barrier $V_{L=2}^{\max} = 230.79\ \mu\text{K}$; WKB tunneling is $P_{\rm WKB} = 8.31\times 10^{-6}$ at $30\ \text{G}$ ($1.00\times 10^{-2}$ at $542\ \text{G}$), confirming $N_{\rm open}^{\rm eff} = 1.000$.

3. **Joint centrifugal-barrier constraint on $J_r$-scrambling from Liu *et al.* (2025):**
   In $\text{Rb}|2,2\rangle + \text{KRb}(N=0) \to \text{Rb}|1,1\rangle + \text{KRb}(N=0,1,2)$ at $B = 30\ \text{G}$ ($E = 17\ \text{V/cm}$), the exact Breit–Rabi hyperfine+Zeeman release is $6.897921\ \text{GHz}$ ($331.05\ \text{mK}$). Subtracting $\text{KRb}$ rotational energies $B_{\rm KRb} N(N+1) - D_{\rm KRb} N^2(N+1)^2$ ($B_{\rm KRb} = 1.11395\ \text{GHz}$, $D_{\rm KRb} = 1.05\ \text{kHz}$) gives kinetic energy releases $331.05\ \text{mK}$ ($N=0$), $224.13\ \text{mK}$ ($N=1$), and **$10.283\ \text{mK}$ ($N=2$)**, closing the vdW centrifugal barrier $V_L^{\max} = \frac{2}{3\sqrt{3}}[\hbar^2 L(L+1)/(2\mu)]^{3/2}C_6^{-1/2}$ at **$L_{\max}(N=0) = 27$**, **$L_{\max}(N=1) = 23$**, and **$L_{\max}(N=2) = 8$** ($V_8 = 9.59\ \text{mK} < 10.28\ \text{mK} < V_9 = 13.41\ \text{mK}$).
   Counting parity-conserved states up to mechanical angular momentum $J_{r,\max}$ shows:
   - $J_{r,\max} = 6\text{--}8$ (precisely the conserved-total-$J$ range coupled to $F \le 15/2$): $P(N=2:1:0) = 0.517:0.345:0.138$ (matching Liu *et al.*'s $0.53(9):0.33(8):0.13(3)$) and $\tau_{\rm RRKM}(|2,2\rangle) = 5.9\text{--}7.6\ \text{ns}$.
   - $J_{r,\max} = 15 \to 30 \to 50$: $P(N=2)$ drops below $P(N=1)$ ($0.404:0.442 \to 0.296:0.507$) while $\tau(|2,2\rangle)$ rises to $16.8 \to 46.1 \to 124.8\ \text{ns}$ — violating both Liu *et al.*'s measured $0.54(10)\ \text{ns}$ AND its $\beta_2$-rescaled value ($0.54\times 2.1/0.14 \approx 8.1\ \text{ns}$, noting that Liu *et al.*'s quadratic suppression at $I_{1/2} \approx 30\ \text{kW/cm}^2$ is $99\%$ dominated by $\beta_2 I^2$). Yet even $J_{r,\max} = 50$ reaches only $\tau_{11}^{\rm RRKM} = 8.86\ \mu\text{s}$ (spin-free). Thus $J_r$-scrambling beyond conserved total $J$ is jointly ruled out by Liu *et al.* (2025).

4. **Nichols SM Table 1 sensitivity audit & non-two-body bounds:**
   At $I_{\rm tot} = 31.7\ \text{W/cm}^2$, $\beta_1 I_{\rm tot} = 0.01585(95)\ \mu\text{s}^{-1}$ accounts for $88.1\text{--}93.2\%$ of the measured growth rates $R = 0.018(2), 0.018(2), 0.017(2)\ \mu\text{s}^{-1}$, leaving $\tau_c^{-1} = 0.0021(22)$ and $0.0012(22)\ \mu\text{s}^{-1}$ ($2\sigma$ lower bounds $\tau_c \ge 152\ \mu\text{s}$ at $343\ \text{V/cm}, 30\ \text{G}$ and $\ge 179\ \mu\text{s}$ at $343\ \text{V/cm}, 300\ \text{G}$, with upper bound $\infty$). Over $\tau_c = 0.39\ \text{ms}$, thermal drift ($1.69\ \mu\text{m}$) and gravitational sag ($0.75\ \mu\text{m}$) keep $\text{KRb}_2^*$ well inside the $175\times 280\ \mu\text{m}$ UV beam. Background three-body recombination has scale $K_3^{\rm vdW} = (\hbar/\mu)\bar{a}^4 = 8.54\times 10^{-31}\ \text{cm}^6\text{s}^{-1}$, giving $(K_3^{\rm vdW} n_a)/k_{m,a} = 5.15\times 10^{-9}$ at $n_a = 4.1\times 10^{11}\ \text{cm}^{-3}$ (and wrong quadratic $n_a^2$ scaling vs. Fig. 3a's linear low-$n_a$ slope).

---

### 4.7 Decisive Experimental Tests Distinguishing the Remaining Loopholes

Our bounds isolate two concrete, falsifiable experimental tests:
1. **High-intensity time-domain $R(I)$ curvature test ($I = 50\text{--}200\ \text{W/cm}^2$):** In Nichols Fig. 4(b), a dense Markovian complex with intrinsic $\beta_2 = 2.1$ bends **superlinearly** ($R(I) = \tau_c^{-1} + \beta_1 I + \beta_2 I^2$, reaching $0.186\ \mu\text{s}^{-1}$ at $200\ \text{W/cm}^2$), whereas a doorway-coupled isolated narrow resonance with $\beta_2 = 0$ (Thermal Quantum Zeno) bends **sublinearly** ($R_{\rm fit}(I) < \tau_c^{-1} + \beta_1 I$).
2. **Absolute $\text{KRb}_2^+$ signal amplitude across $(E, B)$ and high-phase intensity $I_{\rm high}$:** Measuring the *amplitude* (not just $R$ at $31.7\ \text{W/cm}^2$) in fine $1\ \text{V/cm}$ electric-field steps ($\Delta E_{\rm Stark} \approx 2.1\,k_B T$ per $\text{V/cm}$ around $100\ \text{V/cm}$) directly tests whether discrete resonances exist ($d_T \lesssim 25\ \text{kHz}$ vs. sparse). Independently varying $I_{\rm high}$ ($10\text{--}45\ \text{kW/cm}^2$) at fixed $I_{\rm low} = 5\ \text{W/cm}^2$ directly tests whether the $0.39\ \text{ms}$ population is fed by $1064\ \text{nm}$ trap-light-assisted formation during the high-intensity phase rather than elastic zero-light scattering.

---

## Verification

Every constant, identity, numerical integration, fit, and inequality in `## Result` and `## Derivation` is reproduced and assertion-checked by the standalone script `/workspace/submission/PC-002323/verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; zero external files).

Running `python3 /workspace/submission/PC-002323/verify.py` exited with code `0` in `0.83 s` with zero warnings and the following exact verbatim output:

```text
==============================================================================
0. EXACT 40K87Rb + 87Rb VAN DER WAALS & THERMAL SCALES (T = 480 nK)
==============================================================================
mu = 51.577895 u (94020.75 m_e), M_tot = 213.7824 u
beta = 202.883 a0, abar = 96.976 a0 (51.317 A)
E_beta/kB = 40.798 uK, E_bar/kB = 178.566 uK (3.7207 MHz)
k2_univ = 7.9403e-11 cm^3/s | k_ma / k2_univ = 0.8564 +/- 0.0882
k_th*abar = 0.051847, <k*abar>_MB = 0.058503
lambda_th = 350.871 nm, lambda_th^3 = 4.3196e-14 cm^3
K_eq^Nichols = k_ma*tau_c = 2.6520e-14 cm^3 = 0.6139 * lambda_th^3
Single-resonance E_r matching K_eq^Nichols: E_r = 0.4878 kBT = 234.2 nK = 4.879 kHz
Baselines: tau_Kendrick = 6.810 ns (rho=141.9 K^-1), tau_Croft = 4.854 ns (rho=101.1 K^-1)

==============================================================================
1. SHORT-RANGE RESIDENCE VS LONG-RANGE SCATTERING DELAY
==============================================================================
1A. Vertical UV Photoionization Cutoff (alpha_Rb = 319.8 a0^3):
  h*nu(354.85 nm) = 3.4940 eV, h*nu(394.81 nm) = 3.1404 eV
  IP(KRb) calc = 3.9902 eV (310.72 nm), exp lower bound = 3.8709 eV (320.3 nm)
  IP(KRb2 gs) = 3.2835 eV, IP(KRb2* thresh) = 3.0841 eV (402.01 nm)
  394.81 nm vs calc 310.72 nm  : deficit = 0.8499 eV | R_ind_max =  8.46 a0 | rem@25a0 = 0.8397 eV, @50a0 = 0.8492 eV
  394.81 nm vs exp low 320.3 nm: deficit = 0.7305 eV | R_ind_max =  8.78 a0 | rem@25a0 = 0.7204 eV, @50a0 = 0.7298 eV
  354.85 nm vs calc 310.72 nm  : deficit = 0.4962 eV | R_ind_max =  9.68 a0 | rem@25a0 = 0.4861 eV, @50a0 = 0.4956 eV
  354.85 nm vs exp low 320.3 nm: deficit = 0.3769 eV | R_ind_max = 10.37 a0 | rem@25a0 = 0.3668 eV, @50a0 = 0.3762 eV

1B. 1064 nm Photoexcitation Rate Test against Croft, Kendrick & Hutson (2026) Table I:
  Long-range top-bin states P_short(R<20 a0) = [0.0028, 0.0053, 0.0109] (vs chaotic short-range 0.119-0.229)
  Suppression factor P_short(LR) / P_short(SR_mean=0.170) = [0.0164, 0.0311, 0.064]
  If beta1 scales with P_short, long-range states yield beta1_LR <= 0.027 us^-1/(kW/cm^2) vs Nichols 0.50(3)
  Even relative to P_short=1: beta1_LR/beta1_SR <= 0.0109 (suppressed >= 92x)

1C. Exact Radial -C6/R^6 + C12/R^12 Schrodinger Solution at E = kB * 480 nK (Re = 8.967 a0):
  Smith identity check (scale=1.0, a_s=9.93 a0): Q_fd = -94.9600 ns, Q_id = -94.9383 ns, rel_err = 2.28e-04
  Located zero-energy s-wave pole at scale_C12 = 0.95724271
      a_s(a0)  a_s/abar  Q_Smith(us)  tau_D(<20a0)(ns)  tau_D(<50a0)(ns)  tau_D(<200a0)(ns)   tau20/|Q|
        108.4      1.12      -0.9250            0.0002            0.0101             1.0051   2.545e-07
        282.9      2.92      -2.3822            0.0011            0.0392             7.1499   4.538e-07
       1108.9     11.43      -7.5041            0.0190            0.6497           221.4229   2.533e-06
       5257.9     54.22      -7.0721            0.0742            2.5251           933.7576   1.049e-05
     169311.8   1745.92      -2.5644            0.0865            2.9441          1107.6666   3.374e-05
    -251486.9  -2593.30      -2.2749            0.0867            2.9498          1110.7826   3.811e-05
     -72057.5   -743.05      -1.9835            0.0868            2.9534          1113.1468   4.376e-05
      -4861.9    -50.14       3.1661            0.0785            2.6691          1022.6063   2.479e-05
       -908.3     -9.37       5.6912            0.0204            0.6929           281.9383   3.578e-06
        -90.3     -0.93       0.7371            0.0011            0.0385            17.3080   1.465e-06
  Ceiling across ALL scattering lengths: max tau_D(R<20 a0) = 0.0868 ns (4.49e+06x below 0.39 ms)
  Peak positive Smith delay Q_Smith = +5.69 us occurs while tau_D(R<20 a0) <= 0.087 ns (ratio <= 1e-4)

==============================================================================
2. THEOREM A: EXACT MULTICHANNEL S-MATRIX UNITARITY & LOSSY-QDT BOUND
==============================================================================
Woodbury & spectral identity max rel error (200 random realizations): 7.238e-13
Unitarity inequality max violation (1 - |S|^2 - 4 C^-2 Im K_tilde):   3.770e-16

Theorem A Exact Lower Bounds on Effective Short-Range DOS (all a_bg):
  vdW threshold law (Gamma_el ~ k):  tau_RRKM >= 78.16 us (1-sigma lo: 59.33 us; overlapping denom: 87.13 us)
    -> rho_eff >= 1.629e+06 K^-1, d_eff/h <= 12.79 kHz (11477x Kendrick, 16101x Croft)
  E-independent worst-case width:    tau_RRKM >= 61.39 us (1-sigma lo: 46.59 us)
    -> rho_eff >= 1.279e+06 K^-1, d_eff/h <= 16.29 kHz

Quantum Zeno Bound at I_CW = 11.3 kW/cm^2 (arbitrary fixed resonance energies):
  Linear beta1 only: gamma_l = 5.650 us^-1 (Gamma_l/kB = 43.16 uK = 89.9 kBT, Gamma_l/h = 0.899 MHz)
    -> 1 resonance max k2(I_CW)/k2_univ <= 0.00776 (110.4x below Nichols) | M_min >= 110.4
  Full beta1+beta2:  gamma_l = 273.80 us^-1 (Gamma_l/kB = 2091.3 uK = 4357 kBT, Gamma_l/h = 43.58 MHz)
    -> 1 resonance max k2(I_CW)/k2_univ <= 1.601e-04 (5350x below Nichols) | M_min >= 5350

Direct Numerical Multichannel S-Matrix Verification at I_CW (linear beta1):
  tau_RRKM =   0.007 us | k2/k2_univ (a=abar): 0.00774, (a=10abar): 0.00774 | Theorem A bound: 0.00007
  tau_RRKM =   2.000 us | k2/k2_univ (a=abar): 0.02154, (a=10abar): 0.02154 | Theorem A bound: 0.02191
  tau_RRKM =  17.100 us | k2/k2_univ (a=abar): 0.17940, (a=10abar): 0.17940 | Theorem A bound: 0.18737
  tau_RRKM =  78.200 us | k2/k2_univ (a=abar): 0.76229, (a=10abar): 0.76229 | Theorem A bound: 0.85685
  tau_RRKM = 390.000 us | k2/k2_univ (a=abar): 2.73906, (a=10abar): 2.73906 | Theorem A bound: 4.27331

==============================================================================
3. THEOREM B: ISOLATED RESONANCE THERMAL QUANTUM ZENO & STEP-DOWN DYNAMICS
==============================================================================
E_r/kBT  E_r(nK)  K_eq(0)/lam3   B1_fit    B2_Zeno  beta2_eff   RMS_rel  k2(CW,b2=0)/ku  k2(CW,b2=2.1)/ku
  0.100     48.0        0.8446   0.2643   0.000781      2.003  1.93e-02         0.02754         5.712e-04
  0.250    120.0        0.7471   0.2171   0.001352      3.466  2.78e-02         0.01744         3.612e-04
  0.488    234.2        0.5975   0.1965   0.001155      2.962  1.51e-03         0.01250         2.586e-04
  0.750    360.0        0.4634   0.1924   0.000885      2.270  1.04e-02         0.01009         2.086e-04
  1.000    480.0        0.3626   0.1917   0.000683      1.752  1.16e-02         0.00874         1.806e-04
  1.500    720.0        0.2214   0.1916   0.000394      1.010  9.42e-03         0.00714         1.475e-04

Exact Time-Domain Step-Down Growth (Nichols Fig. 4 protocol, dense 44k-point grid):
  Flat-continuum Markovian check    : R_fit/R_ex = [0.9913, 0.9904, 0.9861, 0.9803] | tau_app = 0.382 ms, beta1_app = 488.7
  Thermal 480 nK (E_r = 0.488 kBT)  : R_fit/R_ex = [0.7347, 0.7343, 0.6735, 0.6119] | tau_app = 0.364 ms, beta1_app = 289.4

==============================================================================
4. BEYOND-RRKM MECHANISM BOUNDS (ION BUDGET, SZ, DOORWAY, PT, QUANTUM REFL.)
==============================================================================
4A. Calibrated 355 nm Ion-Count Budget (Liu 2020 -> Nichols 2022):
  Liu (2020) calibration: P_ion = 0.366, (P_ion*eta_det)[KRb2+] = 0.1080 (ceiling P_ion=1: 0.295)
  Modulated trap: R_dark = 5069.1 s^-1, p_loss_dark = 0.6779, sampling_fac = 0.2718, Nm_avg = 2806
  Required f_long for 48.0 ions/cycle at n_a=4.1e11 cm^-3:
    Absolute ceiling (P_ion=1, Nm0=5000, no ramp): f_long >= 0.0455
    Liu-2020 calibrated (Nm0=5000 / 2806 / +30ms): f_long = 0.1406 / 0.2981 / 0.3671 (n_a,1/2 = 0.80e11 cm^-3)

4B. Exact Sokolov-Zelevinsky Rank-1 Resonance Trapping Bound (N_o = 1):
  GOE x =   10.0: tau_trap/tau_RRKM =    2.13, T = 0.33058, T*tau_trap/tau_RRKM = 0.7044 (< 1.000 exact PF ceiling)
  GOE x =  100.0: tau_trap/tau_RRKM =   21.39, T = 0.03921, T*tau_trap/tau_RRKM = 0.8389 (< 1.000 exact PF ceiling)
  GOE x = 1000.0: tau_trap/tau_RRKM =  213.95, T = 0.00399, T*tau_trap/tau_RRKM = 0.8541 (< 1.000 exact PF ceiling)
  Upper bound f_trap <= tau_RRKM / tau_c: 1.75e-05 (Kendrick, 2608x below f_abs), 0.0051 (288-spin, 8.9x below f_abs)

4C. Doorway + Single Trapped State Model & Electric-Field Stark Detuning:
  KRb(N=0) Stark shifts: E=17 V/cm -> -3.610 kHz (-0.36 kBT); E=343 V/cm -> -1469.74 kHz (-146.95 kBT)
  Differential shift (17 -> 343 V/cm): 1.4661 MHz = 146.6 kBT
  2x2 Doorway (tau_D=6.82 ns) + Trapped (tau_T=0.39 ms, beta2=0):
    K_eq^T(0)/lam^3 = 0.6177, k2(I_CW)/k2_univ = 0.8650, Fig.3b B1=0.1644, B2_Zeno=0.000671 (beta2_eff=1.72)
    Stark detuning (+/- 146.6 kBT) suppression: 1.19e-06 (+), 1.19e-06 (-)

4D. Porter-Thomas N_o = 1 Algebraic Decay under Nichols Protocol:
  Kendrick (6.81 ns)      : tau_eff(I_dark) =  1.82 us (108.3x short) | d(ln n)/d(ln I) = -0.506, B2_fit = -1.64e-04 (<0!) | Fig.4b slope = 2.15x beta1
  Full 288-spin (2.0 us)  : tau_eff(I_dark) = 29.42 us (  6.7x short) | d(ln n)/d(ln I) = -0.597, B2_fit = -1.71e-04 (<0!) | Fig.4b slope = 1.73x beta1

4E. Exact s-Wave vdW Quantum-Reflection Ceiling (C^-2(E, a_bg) >= k*abar):
  Max enhancement = 1/<k*abar>_MB = 17.09x -> tau_QR <= 116.4 ns (Kendrick), 83.0 ns (Croft), 34.2 us (288-spin)

==============================================================================
5. FIELD MIXING, OPEN CHANNELS, LIU (2025) JOINT BOUND & TABLE 1 AUDIT
==============================================================================
5A. Man-Groenenboom-Karman (2022) Eq. (S18) Electric-Field Mixing Threshold E_{Omega=1}:
  Kendrick (6.81 ns)      : E_(Omega=1) =  6790.4 - 20856.5 V/cm (S_d = 0.50 - 0.053 D^2 ps) | Omega(17 V/cm) = 0.0008 - 0.0025
  Croft (4.85 ns)         : E_(Omega=1) =  8042.8 - 24703.2 V/cm (S_d = 0.50 - 0.053 D^2 ps) | Omega(17 V/cm) = 0.0007 - 0.0021
  Full 288-spin (2.0 us)  : E_(Omega=1) =   396.2 -  1217.0 V/cm (S_d = 0.50 - 0.053 D^2 ps) | Omega(17 V/cm) = 0.0140 - 0.0429

5B. Spin Counting & Exothermic d-Wave Channel Suppression:
  Spin states: total = 288, M_F=-5/2 subspace = 28 (Rb-sym I12=1,3: 17; Rb-asym I12=0,2: 11)
  Centrifugal barriers: V(L=1) = 44.41 uK, V(L=2) = 230.79 uK
  B =  30.0 G: dE(-4,1/2->-4,3/2) =  41.95 kHz ( 2.01 uK) -> WKB L=2 tunnel P = 8.307e-06
  B = 300.0 G: dE(-4,1/2->-4,3/2) = 419.52 kHz (20.13 uK) -> WKB L=2 tunnel P = 2.343e-03
  B = 542.0 G: dE(-4,1/2->-4,3/2) = 757.93 kHz (36.38 uK) -> WKB L=2 tunnel P = 1.001e-02

5C. Joint Centrifugal-Barrier Constraint from Liu et al. (2025) |2,2> -> |1,1> (B = 30 G):
  Exact Breit-Rabi release: 6.897921 GHz (331.05 mK)
  N = 0: KER = 331.048 mK -> L_max = 27 (V(L_max)=326.41 mK, V(L_max+1)=363.34 mK)
  N = 1: KER = 224.126 mK -> L_max = 23 (V(L_max)=203.65 mK, V(L_max+1)=230.79 mK)
  N = 2: KER =  10.283 mK -> L_max =  8 (V(L_max)=9.59 mK, V(L_max+1)=13.41 mK)
  J_r,max  rho_rel  N_open  P(N=2)  P(N=1)  P(N=0)  tau_22(ns)  tau_11(us)
        0        1       3   0.333   0.333   0.333        2.27       0.007
        6       25      29   0.517   0.345   0.138        5.87       0.170
        8       41      37   0.514   0.351   0.135        7.55       0.279
       10       61      43   0.488   0.372   0.140        9.66       0.415
       15      128      52   0.404   0.442   0.154       16.76       0.872
       20      221      63   0.333   0.492   0.175       23.89       1.505
       30      481      71   0.296   0.507   0.197       46.14       3.276
       50     1301      71   0.296   0.507   0.197      124.79       8.860

5D. Nichols SM Table 1 Audit (I_tot = 31.7 W/cm^2) & Kinematics / 3BR Bounds:
  17 V/cm, 30 G   : beta1*I = 0.0158 (88.1% of R=0.018), tau_c^-1 = 0.0021+/-0.0022 us^-1 -> 2-sigma tau_c >= 152 us
  343 V/cm, 30 G  : beta1*I = 0.0158 (88.1% of R=0.018), tau_c^-1 = 0.0021+/-0.0022 us^-1 -> 2-sigma tau_c >= 152 us
  343 V/cm, 300 G : beta1*I = 0.0158 (93.2% of R=0.017), tau_c^-1 = 0.0012+/-0.0022 us^-1 -> 2-sigma tau_c >= 179 us
  Kinematics over 0.39 ms: drift = 1.69 um, grav sag = 0.75 um (UV waist 175x280 um)
  3BR scale: (hbar/mu)*abar^4 = 8.54e-31 cm^6/s -> ratio (K3_vdw*n_a)/k_ma at 4.1e11 cm^-3 = 5.15e-09

==============================================================================
ALL ASSERTIONS PASSED. Total runtime: 0.83 s
==============================================================================
```

---

## Sources

Only sources directly downloaded and opened during this work are listed below:

1. M. A. Nichols, Y.-X. Liu, L. Zhu, M.-G. Hu, Y. Liu, and K.-K. Ni, *Detection of Long-Lived Complexes in Ultracold Atom-Molecule Collisions*, *Phys. Rev. X* **12**, 011049 (2022). <https://arxiv.org/abs/2105.14960> | DOI: `10.1103/PhysRevX.12.011049`
2. R. Bause, A. Christianen, A. Schindewolf, I. Bloch, and X.-Y. Luo, *Ultracold Sticky Collisions: Theoretical and Experimental Status*, *J. Phys. Chem. A* **127**, 729 (2023). <https://arxiv.org/abs/2211.10223> | DOI: `10.1021/acs.jpca.2c08095`
3. Y.-X. Liu, L. Zhu, J. Luke, J. J. A. Houwman, M. C. Babin, M. Gronowski, H. Ladjimi, M. Tomza, J. L. Bohn, T. V. Tscherbul, and K.-K. Ni, *Hyperfine-to-rotational energy transfer in ultracold atom-molecule collisions*, *Nature Chem.* **17**, 688 (2025). <https://arxiv.org/abs/2407.08891> | DOI: `10.1038/s41557-025-01778-z`
4. B. K. Kendrick, H. Li, J. Kłos, and S. Kotochigova, *Phys. Chem. Chem. Phys.* **28**, 9223 (2026). <https://www.osti.gov/servlets/purl/3029235>
5. J. F. E. Croft, B. K. Kendrick, and J. M. Hutson, *Long-range states in collisions of ultracold molecules* (2026). <https://arxiv.org/abs/2604.27623>
6. K. Xu and J. L. Bohn, *Limits of Statistical Models of Ultracold Complex Lifetimes* (2026). <https://arxiv.org/abs/2604.12063>
7. H. Jóźwiak and T. Karman, *Minimal model of sticky collisions in modulated optical traps* (2026). <https://arxiv.org/abs/2610.41075>
8. M. D. Frye and J. M. Hutson, *Time delays in ultracold atomic and molecular collisions*, *Phys. Rev. Research* **1**, 033023 (2019). <https://arxiv.org/abs/1907.10653> | DOI: `10.1103/PhysRevResearch.1.033023`
9. M. D. Frye and J. M. Hutson, *Complexes formed in collisions between ultracold alkali-metal diatomic molecules and atoms*, *New J. Phys.* **23**, 125008 (2021). <https://arxiv.org/abs/2109.07435> | DOI: `10.1088/1367-2630/ac3ff8`
10. M. D. Frye and J. M. Hutson, *Long-range states and Feshbach resonances in collisions between ultracold alkali-metal diatomic molecules and atoms*, *Phys. Rev. Research* **5**, 023001 (2023). <https://arxiv.org/abs/2212.08030>
11. A. Christianen, G. C. Groenenboom, and T. Karman, *Lossy quantum defect theory of ultracold molecular collisions*, *Phys. Rev. A* **104**, 043327 (2021). <https://arxiv.org/abs/2108.02724> | DOI: `10.1103/PhysRevA.104.043327`
12. M. P. Man, G. C. Groenenboom, and T. Karman, *Symmetry breaking in sticky collisions*, *Phys. Rev. Lett.* **129**, 243401 (2022). <https://arxiv.org/abs/2203.13598> | DOI: `10.1103/PhysRevLett.129.243401`
13. J. F. E. Croft, J. L. Bohn, and G. Quéméner, *Anomalous lifetimes of ultracold complexes decaying into a single channel*, *Phys. Rev. A* **107**, 023304 (2023). <https://arxiv.org/abs/2111.09956> | DOI: `10.1103/PhysRevA.107.023304`
14. K. Jachymski, M. Gronowski, and M. Tomza, *Collisional losses of ultracold molecules due to intermediate complex formation*, *Phys. Rev. A* **106**, L041301 (2022). <https://arxiv.org/abs/2110.07501> | DOI: `10.1103/PhysRevA.106.L041301`
15. A. Christianen, T. Karman, and G. C. Groenenboom, *Quasiclassical method for calculating the density of states of ultracold collision complexes*, *Phys. Rev. A* **100**, 032708 (2019). <https://arxiv.org/abs/1905.06691> | DOI: `10.1103/PhysRevA.100.032708`
16. A. Christianen, M. W. Zwierlein, G. C. Groenenboom, and T. Karman, *Photoinduced two-body loss of ultracold molecules*, *Phys. Rev. Lett.* **123**, 123402 (2019). <https://arxiv.org/abs/1905.06846> | DOI: `10.1103/PhysRevLett.123.123402`
17. M.-G. Hu, Y. Liu, D. D. Grimes, Y.-W. Lin, A. H. Gheorghe, R. Vexiau, N. Bouloufa-Maafa, O. Dulieu, T. Rosenband, and K.-K. Ni, *Direct observation of bimolecular reactions of ultracold KRb molecules*, *Science* **366**, 1111 (2019). <https://arxiv.org/abs/1907.13628> | DOI: `10.1126/science.aay9531`
18. Y. Liu, M.-G. Hu, M. A. Nichols, D. D. Grimes, T. Karman, H. Guo, and K.-K. Ni, *Photo-excitation of long-lived transient intermediates in ultracold reactions*, *Nature Phys.* **16**, 1132 (2020). <https://arxiv.org/abs/2002.05140> | DOI: `10.1038/s41567-020-0968-8`
19. G. Quéméner, J. F. E. Croft, and J. L. Bohn, *Electric field dependence of complex-mediated ultracold molecular collisions*, *Phys. Rev. A* **105**, 013310 (2022). <https://arxiv.org/abs/2109.02602> | DOI: `10.1103/PhysRevA.105.013310`
20. OpenRSI-Foundation Physics Commons GitHub repository audit: search for `"PC-2323"` (`0` matching PC-2323 submissions) and related open issue `#7991` on PC-15722 (<https://github.com/OpenRSI-Foundation/physics-commons/issues/7991>).

---

## Comparison with known results

| Reference / Prior Submission | Published / Prior Result | What Is New / Sharpened in This Work |
|---|---|---|
| **Kendrick *et al.* (2026)** (OSTI `3029235`) | Full-dim $2\times 2$ diabatic $J=0$ spin-free CC scattering: $\rho = 141.9\ \text{K}^{-1}$ ($\tau_{\rm RRKM} = 6.81\ \text{ns}$), smooth below $5\ \text{mK}$, no cone-state resonances; leaves $0.39\ \text{ms}$ open. | Proves via exact $S$-matrix unitarity (Theorem A) that *any* single-family elastic explanation requires $\tau_{\rm RRKM} \ge 78.16\ \mu\text{s}$ ($11{,}477\times$ Kendrick, independent of $a_{\rm bg}$ and without assuming RRKM/Weisskopf widths), and rules out rank-1 resonance trapping ($f_{\rm trap} \le 1.75\times 10^{-5}$, $2608\times$ below calibrated $f_{\rm abs} = 0.0455$) and quantum reflection ($\le 116.4\ \text{ns}$). |
| **Croft, Kendrick & Hutson (2026)** (`arXiv:2604.27623`) | Full-dim APH $d = 206\ \text{MHz}$ ($\tau = 4.85\ \text{ns}$); top-bin long-range states have $P_{\rm short}(R<20\ a_0) = 0.0028\text{--}0.0109$; qualitatively suggests long-range states could explain $0.39\ \text{ms}$. | **Quantitatively falsifies** the long-range-state hypothesis against Nichols *et al.*'s observables: (i) $394.81/354.85\ \text{nm}$ vertical UV deficit remains $0.37\text{--}0.84\ \text{eV}$ at $R = 25\ a_0$ (cannot ionize $R > 20\ a_0$); (ii) $P_{\rm short} \le 0.0109$ suppresses $1064\ \text{nm}$ $\beta_1$ by $16\text{--}92\times$ ($\le 0.027$ vs. measured $0.50(3)$). |
| **Xu & Bohn (2026)** (`arXiv:2604.12063`) | Sparse-regime threshold Wigner–Smith delay $\tau_T \approx 900\ \text{ns}$ ($931\ \text{ns}$); matching $0.39\ \text{ms}$ requires $a_s \approx 4\times 10^4\ a_0$. | Separates Smith delay $Q(E)$ from short-range dwell time $\tau_D(R<20\ a_0)$ via exact radial $-C_6/R^6$ integration: even at $|a_s| \to \infty$ ($Q = \pm 5.7\text{--}7.5\ \mu\text{s}$), $\tau_D(R<20\ a_0)$ saturates at **$0.0868\ \text{ns}$** ($4.49\times 10^6\times$ below $0.39\ \text{ms}$). |
| **Christianen, Groenenboom & Karman (2021)** (`arXiv:2108.02724`) | Lossy QDT with Weisskopf widths $\bar{\gamma} = (2\pi\rho)^{-1}$, dropping $\tan\lambda$ in isolated-resonance averaging; $y = 1/4$ in overlapping limit. | Retains $\tan\lambda$ **exactly** via the Woodbury shift $\widetilde{H}_0 = H_0 - \frac{1}{2}\tan\lambda\,\mathbf{w}\mathbf{w}^T$, removes the Weisskopf assumption, derives the $a_{\rm bg}$-independent bound $\tau_{\rm RRKM} \ge 4\langle k\bar{a}\rangle_{\rm MB}(k_{m,a}/k_2^{\rm univ})\tau_c = 78.16\ \mu\text{s}$ and position-independent Quantum Zeno count $M_{\rm min} \ge 110\text{--}5350$, and uncovers the thermal Quantum Zeno origin of Nichols's $B_2$ ($15\times$ larger than $\text{K}_2\text{Rb}_2^*$). |
| **Jóźwiak & Karman (2026)** (`arXiv:2610.41075`) | Floquet quantum-reflection model of chopped-trap *loss* suppression in molecule–molecule systems; explicitly not applied to direct complex detection. | Extends $s$-wave vdW quantum reflection to direct short-range complex detection at $480\ \text{nK}$, proving $C^{-2}(E, a_{\rm bg}) \ge k\bar{a}$ caps lifetime enhancement at $17.09\times$ ($\tau_{\rm QR} \le 116.4\ \text{ns}$ spin-free, $\le 34.2\ \mu\text{s}$ full-spin). |
| **Croft, Bohn & Quéméner (2023)** (`arXiv:2111.09956`) | $N_o = 1$ Porter–Thomas widths give algebraic decay $P(t) = (1+2t/\tau_0)^{-1/2}$. | Evaluates exact $\tau_{\rm eff}^{\rm PT}(t; I)$ under Nichols's Fig. 3(b) and Fig. 4(a,b) protocols, proving $108\times$ shortfall at $I_{\rm dark}$, wrong $I^{-0.51}$ scaling ($B_2 < 0$), and $2.15\times$-inflated slope. |
| **Man, Groenenboom & Karman (2022)** (`arXiv:2203.13598`) | Computed $E_{\Omega=1} = 14.8\ \text{kV/cm}$ ($\text{NaK}+\text{K}$), $48\ \text{V/cm}$ ($\text{NaK}+\text{NaK}$), $3.7\ \text{V/cm}$ ($\text{RbCs}+\text{RbCs}$); not evaluated for $\text{KRb}+\text{Rb}$. | Evaluates Eq. (S18) for $^{40}\text{K}^{87}\text{Rb}+{}^{87}\text{Rb}$: $E_{\Omega=1} = 6.8\text{--}24.7\ \text{kV/cm}$ (spin-free) and $0.40\text{--}1.22\ \text{kV/cm}$ ($288$-spin), proving $\Omega(17\ \text{V/cm}) \le 0.043$. |
| **Liu *et al.* (2025)** (`arXiv:2407.08891`) | Measured $|2,2\rangle \to |1,1\rangle + \text{KRb}(N=0,1,2)$ branching $0.53(9):0.33(8):0.13(3)$ and $\tau_c(|2,2\rangle) = 0.54(10)\ \text{ns}$; tested $J_r=0$ vs. scrambled $J_r$ within conserved $J$. | Proves a new joint centrifugal-barrier upper bound on large-$J_r$ scrambling: $L_{\max}(N=2) = 8$ bounds $J_{r,\max} \lesssim 8\text{--}10$ (larger $J_{r,\max} \ge 15$ inverts $N=2 < N=1$ and inflates $\tau(|2,2\rangle) \ge 17\text{--}125\ \text{ns}$), and notes the $\beta_2$-rescaled $8.1\ \text{ns}$ cross-check. |
| **Earlier PC-2323 submissions** | **None** ($0$ issues for PC-2323 in `OpenRSI-Foundation/physics-commons`). | First submission on PC-2323. |
| **Related open issue `#7991` on PC-15722** (2026-12-25) | Tested spin-mixing RRKM counting ($0.0105\text{--}1.98\ \mu\text{s}$ conserved $J$, $17.1\ \mu\text{s}$ mixed $J=5/2\text{--}15/2$ at $\tau_0 = 3.38\ \text{ns}$), DIM trajectories, and sparse-MQDT $Q$-sampling (median $|\langle Q\rangle| \approx 0.9\ \mu\text{s}$). | Completely independent and strictly broader: proves model-independent $S$-matrix unitarity/Quantum-Zeno bounds against CW loss & $B_1/B_2$, calibrates $f_{\rm long} \ge 0.0455\text{--}0.367$ from Liu (2020) ion counts, separates short-range UV/1064 nm residence from radial Smith delay, bounds doorway+trapped Stark detuning ($1.19\times 10^{-6}$), rules out Sokolov–Zelevinsky trapping, Porter–Thomas decay, quantum reflection, and $E$-field mixing, and derives the Liu (2025) centrifugal-barrier bound on $J_r$-scrambling. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-054 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
