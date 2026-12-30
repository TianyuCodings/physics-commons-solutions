# PC-2019: Mass-number scaling and shell dependence of the nuclear D-term D(0) across atomic nuclei

## Result

We establish the microscopic origin, multi-functional mass-number scaling, pairing robustness, Coulomb renormalization prescription, quark-to-total QCD matching, and coherent nuclear deeply virtual Compton scattering (DVCS) distinguishability bounds for the forward nuclear gravitational form factor $D_{Z,N}(0)$ across even-even spin-0 nuclei (including the Ca, Sn, and Pb isotopic chains):

1. **Continuum-Converged Benchmark and Finite-Basis Audit of `2605.12023`**:
   - Reproducing Hatta, Oishi, and Oka (`arXiv:2605.12023`, DD-ME2, Coulomb OFF, pairing OFF) at the default `DIRHBS` oscillator truncation $N_{\rm sh}=12$ matches all six Table 1 nuclei ($r_m$ to $\le 0.001\,\mathrm{fm}$, $\mathcal{E}/A$ to $0.001\,\mathrm{MeV}$, $D_p$ to $0.005\%\text{–}0.34\%$, e.g., $^{208}\mathrm{Pb}$: $D_p = -25{,}461$ vs. published $-25{,}374$, with $3.6\%$ $D_p$–$D_s$ mismatch).
   - Converging to $N_{\rm sh}=36$ (and independently cross-checking via 4th-order Runge–Kutta coordinate-space Dirac shooting to $0.0002\%\text{–}0.0004\%$) restores the virial identity $D_p = D_s$ to $\le 0.054\%$ and reveals a **$4.94\%$ finite-basis truncation bias** in `2605.12023` for $^{208}\mathrm{Pb}$ ($D = -24{,}179.3$ vs. $-25{,}374.2$) and an extreme cancellation in doubly intruder-closed $^{78}\mathrm{Ni}$ ($D = -6.96$ at $N_{\rm sh}=36$, from $D_s^{\rm mes} = -4{,}970.0$ and $D_s^{\rm nuc} = +4{,}963.1$, versus $D_p = +81.0$ and $D_s = -88.0$ at $N_{\rm sh}=12$).

2. **Proved Microscopic Mechanism of the Shell-Closure Zigzag and Magic-Number Selection Rule**:
   - From the exact radial Dirac identity $4\pi r^2(s_a - 3p_a) = \frac{3\kappa_a\hbar c}{r} F_a G_a$, we prove the 3D harmonic-oscillator orbital shear law ($N_{\rm osc} = 2n_r + l$, $\kappa + 1 = -2\langle\vec{L}\cdot\vec{S}\rangle$):
     $$M^* \mathcal{S}_{n_r,l,j}^{\rm HO} = \frac{1}{2} N_{\rm osc}(N_{\rm osc}+3) - l(l+1) - \frac{5}{2}\langle \vec{L}\cdot\vec{S}\rangle,$$
     and the **$U(3)$ major-shell cancellation sum rule** $\sum_{2n_r+l=N_{\rm osc},\, j} (2j+1) \mathcal{S}_{n_r,l,j}^{\rm HO} = 0$ for every $N_{\rm osc} \ge 0$.
   - Consequently, the meson-field shear $D_s^{\rm mes}$ follows a smooth liquid-drop-like power law universally across all six relativistic energy density functionals (EDFs) (`DD-ME2`, `DD-ME1`, `TW99`, `NL3`, `NL3*`, `FSUGold`): $D_s^{\rm mes} \approx -(0.225\text{–}0.255)\, A^{\beta_{\rm mes}}$ with **$\beta_{\rm mes} \in [2.273, 2.298]$**.
   - **Selection rule**: Harmonic-oscillator (HO) closures ($N = 8, 20, 40, 70$, and $N=126$ completing $N_{\rm osc}=5$ above $0i_{13/2}$) suppress $D_s^{\rm nuc}$ and generate **local maxima of $|D|$**. Spin-orbit intruder closures ($N = 28\,[0f_{7/2}]$, $50\,[0g_{9/2}]$, $82\,[0h_{11/2}]$, $114\,[0i_{13/2}]$) leave an uncompensated positive intruder contribution $D_s^{\rm nuc}(0l_{l+1/2}) \simeq +\frac{2M\hbar^2}{15 M^*} l(l+1)(2l+3) \propto +A^2$ ($+1{,}031$ in $^{48}\mathrm{Ca}$, $+3{,}331$ in $^{78}\mathrm{Ni}$, $+9{,}699$ in $^{132}\mathrm{Sn}$, $+24{,}245$ in $^{208}\mathrm{Pb}$ in DD-ME2), cancelling part or nearly all of $D_s^{\rm mes}$ and generating **local minima of $|D|$**.

3. **Multi-EDF Mass-Number Scaling Exponents and Pairing Dichotomy across Ca, Sn, and Pb**:
   - Across all six modern relativistic EDFs (10 doubly magic/sub-magic nuclei from $^{16}\mathrm{O}$ to $^{208}\mathrm{Pb}$), the collective/surface RMF D-term satisfies $|D_{\rm surf}(0)| \propto A^{\beta_{\rm surf}}$ with:
     - **$\beta_{\rm surf} \in [2.017, 2.057]$** (Table-1 magic nuclei, Coulomb OFF),
     - **$\beta_{\rm surf} \in [2.071, 2.116]$** (Table-1 magic nuclei, physical Coulomb-ON $D_s^{\rm QCD}$),
     - **$\beta_{\rm surf} \in [2.139, 2.165]$** (HO-dominated magic nuclei $^{16}\mathrm{O}, {}^{40}\mathrm{Ca}, {}^{68}\mathrm{Ni}, {}^{208}\mathrm{Pb}$, Coulomb OFF).
     All three bands lie strictly below the liquid-drop limit $7/3 = 2.333$ and linear Walecka QHD-I ($2.26$), and strictly above generalized Skyrme ($1.70\text{–}1.92$) and spectral-function ($1.0$) scaling.
   - Including the bulk nucleon sum $D_{Z,N}(0) = D_{\rm surf}(0) + A^2 D_N(0)$ with $D_N(0) \in [-4.0, -1.5]$ locks the total forward QCD scaling exponent to **$\beta_{\rm tot} \in [2.004, 2.008]$** (DD-ME2), with surface share $12.3\%\text{–}27.2\%$ in $^{208}\mathrm{Pb}$.
   - Self-consistent monopole BCS pairing ($G_n = 18/A\,\mathrm{MeV}$, window $\pm 12\,\mathrm{MeV}$) across `DD-ME2`, `NL3`, and `FSUGold` establishes a sharp **pairing dichotomy**:
     - Small-gap sub-magic dips ($\Delta\epsilon_{\rm sp} \lesssim \Delta_n$) are strongly damped: in Pb, the $N=114$ ($0i_{13/2}$) gap is $0.727\,\mathrm{MeV} < \Delta_n(^{196}\mathrm{Pb}) = 0.84\,\mathrm{MeV}$, cutting the $^{196}\mathrm{Pb}$ vs. $^{208}\mathrm{Pb}$ dip in half across all three EDFs (DD-ME2 OFF: $-57.6\% \to -30.0\%$; DD-ME2 ON: $-54.3\% \to -23.8\%$; NL3: $-52.4\% \to -29.2\%$; FSUGold: $-51.3\% \to -25.6\%$).
     - Major magic-number closures ($\Delta_n = 0$) survive robustly: $^{40}\mathrm{Ca} \to {}^{48}\mathrm{Ca}$ ($-34.1\%$ to $-40.2\%$), $^{120}\mathrm{Sn} \to {}^{132}\mathrm{Sn}$ ($-36.2\%$ to $-48.1\%$ with BCS), and the $N=126$ slope kink above $^{208}\mathrm{Pb}$.

4. **Proved Coulomb Theorems and Unambiguous Prescription for Comparing with Data**:
   - For any static spherical nucleus coupled to the Maxwell field $E_r = \frac{\alpha_{\rm em}\hbar c\, Q_p(r)}{r^2}$, we prove three exact identities (verified numerically to $0.01\%\text{–}1.5\%$ across $^{16}\mathrm{O}$–$^{208}\mathrm{Pb}$):
     1. $\int d^3r\, p_{\rm QCD}(r) = -\frac{1}{3} E_{\rm Coul} \implies \bar{c}_{\rm QCD}(0) = -\bar{c}_{\rm QED}(0) = +\frac{E_{\rm Coul}}{3M}$ ($1.424\times 10^{-3}$ in $^{208}\mathrm{Pb}$).
     2. $D_p^{\rm QCD} - D_s^{\rm QCD} = -6M^2 \bar{c}_{\rm QCD}'(0) = -\frac{M\alpha_{\rm em}}{10\hbar c} I_Q$ where $I_Q \equiv \int_0^\infty dr\,[Z^2 - Q_p(r)^2]$, yielding an IR-finite $\bar{c}_{\rm QCD}$ radius $\sqrt{\langle r^2\rangle_{\bar{c}_{\rm QCD}}} = \sqrt{\frac{3\alpha_{\rm em}\hbar c\, I_Q}{10 E_{\rm Coul}}} = 4.619\,\mathrm{fm}$ in $^{208}\mathrm{Pb}$.
     3. **Exact equivalence theorem**: the Varma–Schweitzer minimally regularized D-term equals the Donoghue IR-subtracted full QED+QCD limit identically:
        $$D_{\rm reg} \equiv \frac{4M}{9}\int d^3r\,r^2\bigl[6p_{\rm tot}+s_{\rm tot}\bigr] = \lim_{t\to 0^-}\left[D_{\rm full}(t) - \frac{\pi M Z^2\alpha_{\rm em}}{4\sqrt{-t}}\right] = D_s^{\rm QCD} - \frac{4M\alpha_{\rm em}}{15\hbar c} I_Q.$$
   - Because $-\frac{4M\alpha_{\rm em}}{15\hbar c} I_Q \propto -\alpha_{\rm em} Z^2 A^{4/3} \sim -A^{10/3}$, naive prescriptions fail catastrophically in heavy nuclei: in $^{208}\mathrm{Pb}$ (DD-ME2), pure-QCD $D_{\rm no-C} = -24{,}217.3$, whereas pressure-contaminated $D_p^{\rm QCD} = -55{,}494.3$ ($+129.2\%$ spurious $\bar{c}'$ error) and $D_{\rm reg} = D_{\rm fin} = -104{,}322.1$ ($+330.8\%$ shift, producing a spurious power law $\beta_{D_{\rm reg}} \in [2.594, 2.603]$ across all six EDFs).
   - **Correct comparison prescription**: Hard exclusive twist-2 probes (DVCS) couple exclusively to the traceless QCD stress tensor $T_{\rm QCD}^{ij}$ (free of $\bar{c}_{\rm QCD}$ and $T_{\rm QED}^{\mu\nu}$), so experiment must be compared to **$D_s^{\rm QCD}(t) = -\frac{4M}{q^2}\int d^3r\, j_2(qr)\, s_{\rm QCD}(r)$** evaluated on Coulomb-ON wavefunctions. Its indirect Coulomb shift is modest: $-2.9\%$ to $-3.9\%$ in $^{16}\mathrm{O}, {}^{40}\mathrm{Ca}, {}^{48}\mathrm{Ca}, {}^{90}\mathrm{Zr}$ and $+8.2\%$ ($^{208}\mathrm{Pb}$: $-26{,}197.6$) to $+11.1\%$ ($^{132}\mathrm{Sn}$: $-4{,}758.7$). Meanwhile, the full QED+QCD form factor $D_{\rm full}(t)$ flips sign from positive to negative at $|t_{\rm cross}| = 0.01132\,\mathrm{GeV}^2$ in $^{208}\mathrm{Pb}$ ($66.6\%$ of the first diffractive dip $|t_1| = 0.01701\,\mathrm{GeV}^2$) and $0.01727\,\mathrm{GeV}^2$ in $^{132}\mathrm{Sn}$ ($72.8\%$ of $|t_1|$).

5. **Quark-to-Total QCD Matching, Neutron-Intruder Suppression, and Coherent DVCS Distinguishability Bounds**:
   - Using the exact LO $SU(3)_f$ evolution ($D_{\rm em} = \frac{2}{9} D_\Sigma + \frac{1}{6} D_3 + \frac{1}{18} D_8 \to \frac{2}{25} D^{\rm QCD}$ as $Q^2\to\infty$ for $n_f=3$) and hadronic convolution matching at $\mu_0 = 2\,\mathrm{GeV}$, realistic RMF predicts $D_{\rm em}(2\,\mathrm{GeV}) = -4{,}222.7$ in $^{208}\mathrm{Pb}$ (DD-ME2; $-4{,}878.3$ in FSUGold), i.e., **$\kappa_{\rm eff} = 0.0297\text{–}0.0343$** — strictly below the smallest benchmark $\kappa = 0.05$ studied in `2611.36693`. Varying the unmeasured meson quark momentum fraction $f_{q,\rm mes}(2\,\mathrm{GeV}) \in [0.45, 0.65]$ induces a $\pm 29\%$ ($^{208}\mathrm{Pb}$) to $\pm 52\%$ ($^{132}\mathrm{Sn}$) matching uncertainty.
   - Because $M_{{\rm em}/n} = 0.127 < M_{{\rm em}/\rm mes} = 0.153 < M_{{\rm em}/p} = 0.179$, coherent DVCS under-weights neutron intruder orbitals, damping observable shell-closure drops ($^{40}\mathrm{Ca}\to^{48}\mathrm{Ca}$: $39.6\%$ in $D^{\rm QCD}$ vs. $18.1\%$ in $D_{\rm em}$; $^{120}\mathrm{Sn}\to^{132}\mathrm{Sn}$: $46.2\%$ vs. $32.3\%$).
   - Microscopically, the RMF shear distribution sits inside the sharp radius ($r_{\rm shear} = 6.05\,\mathrm{fm}$, $r_{D,\rm eff} = 6.53\,\mathrm{fm} < R_{1.2} = 7.11\,\mathrm{fm}$ in $^{208}\mathrm{Pb}$), making $|D_{\rm mat}(t_1)|$ **$1.75\times$ larger in amplitude** ($3.05\times$ in $|D|^2$) than the sharp-edge $j_2(qR_{1.2})$ model at the first dip $|t_1| = 0.01701\,\mathrm{GeV}^2$, while surface diffuseness suppresses it to $0.26\times$ at the second dip $|t_2| = 0.05105\,\mathrm{GeV}^2$.
   - Using a full leading-order spin-0 DVCS+BH+I (Kirchner–Müller) Poisson Fisher-information analysis calibrated within $2\%\text{–}5\%$ to `2611.36693` Table I ($\sigma(d^{(1)}_{\rm em}) = 10.81\times 10^3$ at $\kappa=0.05$ and $5.93\times 10^3$ at $\kappa=0.20$):
     - **Nominal EIC ($5\times 41\,\mathrm{GeV}$, $10\,\mathrm{fb}^{-1}/A$, $\sigma_t = 0.005\,\mathrm{GeV}^2$)**: Cannot distinguish $\beta = 7/3$ from $\beta = 1.8$ ($\sigma(\beta) = 1.63\text{–}3.27$, separation $0.16\text{–}0.33\sigma$, $L_{3\sigma} = 844\text{–}3{,}391\,\mathrm{fb}^{-1}/A$) nor resolve isotopic shell jumps ($z \le 0.12$, $L_{3\sigma} \ge 6{,}373\,\mathrm{fb}^{-1}/A$). Even total $n=2$ dip-filling in $^{208}\mathrm{Pb}$ is only $0.65\sigma$ ($L_{3\sigma} = 211\,\mathrm{fb}^{-1}/A$, vs. $374\,\mathrm{fb}^{-1}/A$ for sharp $j_2$), and restricting to $|t| < 0.04\,\mathrm{GeV}^2$ collapses 3-moment $d^{(1)}$ sensitivity to $0.019\sigma$.
     - **Medium-energy EIcC ($3.5\times 10.213\,\mathrm{GeV}$, $50\,\mathrm{fb}^{-1}/A$)**: Achieves $\ge 11\text{–}25\sigma$ total dip-filling detection in the 3-moment model and brings the $\beta = 7/3$ vs. $1.8$ separation to $1.01\text{–}1.04\sigma$ at $\sigma_t = 0.005\,\mathrm{GeV}^2$ ($L_{3\sigma} = 413\text{–}442\,\mathrm{fb}^{-1}/A$) and $1.18\text{–}1.27\sigma$ at $\sigma_t = 0.002\,\mathrm{GeV}^2$ ($L_{3\sigma} = 281\text{–}325\,\mathrm{fb}^{-1}/A$). Resolving isotopic shell-closure jumps ($^{40/48}\mathrm{Ca}$, $^{120/132}\mathrm{Sn}$, $^{196/208}\mathrm{Pb}$) at $3\sigma$ remains out of reach even at EIcC ($L_{3\sigma} \ge 901\,\mathrm{fb}^{-1}/A$ at $\sigma_t = 0.002\,\mathrm{GeV}^2$).
     - **Answer to the core open question**: Controlled relativistic nuclear EDF theory cleanly distinguishes the collective RMF exponent ($\beta_{\rm surf} = 2.02\text{–}2.16$) and total QCD exponent ($\beta_{\rm tot} = 2.00\text{–}2.02$) from liquid-drop ($7/3$), Skyrme ($1.70\text{–}1.92$), and spectral-function ($1.0$) scaling, and proves that true magic shell closures survive pairing while small-gap sub-shell dips are halved. Experimentally, nominal EIC coherent DVCS alone cannot distinguish $\beta = 7/3$ from $\beta = 1.8$ or resolve shell jumps; an upgraded medium-energy high-luminosity electron-ion collider ($\sim 300\text{–}450\,\mathrm{fb}^{-1}/A$ at EIcC energies with $\sigma_t \le 0.005\,\mathrm{GeV}^2$) is required to separate $\beta = 7/3$ from $1.8$ at $3\sigma$, while isotopic shell-closure jumps require $\gtrsim 10^3\,\mathrm{fb}^{-1}/A$ plus control of the meson quark-fraction matching systematic.

---

## Claim

`improvement of the published record`

This work resolves the open analytical, multi-EDF, pairing, Coulomb-renormalization, quark-matching, and coherent-DVCS distinguishability questions left open by `arXiv:2605.12023` and `arXiv:2611.36693`. It is classified as an *improvement of the published record* (rather than a *full solution*) because: (i) the nuclear structure calculations are performed within spherical relativistic mean-field EDFs with monopole BCS pairing rather than *ab initio* QCD or deformed continuum Hartree–Fock–Bogoliubov theory; (ii) the meson quark-momentum fraction $f_{q,\rm mes}$ entering the quark-to-total QCD matching is not yet fixed from lattice QCD; and (iii) experimental confirmation requires future coherent nuclear DVCS data at EIC/EIcC.

---

## Which open part

This submission directly addresses the open remaining question of PC-2019 (PC-002019) — *"Determine the mass-number dependence of $|D_{Z,N}(0)|$ across specified nuclear chains, for example Ca, Sn and Pb isotopes. Can controlled nuclear theory or coherent hard exclusive data distinguish the liquid-drop exponent from weaker trends and resolve changes across shell closures? Relate any extracted quark combinations to the total QCD form factor and specify the treatment of Coulomb effects when comparing with data"* — together with all six specific gaps left open in `arXiv:2605.12023` (Secs. III–V) and `arXiv:2611.36693` (Sec. V):

1. Microscopic analytical explanation of the shell-closure zigzag and alternation of maxima and minima across isotopic chains (`2605.12023`, Sec. IV).
2. Interaction/EDF dependence of $|D_{Z,N}(0)|$ and its scaling exponent $\beta$ beyond a single parameterization (DD-ME2) (`2605.12023`, Sec. V).
3. Quantitative impact of nucleon pairing on shell-closure jumps and sub-shell extrema across Ca, Sn, and Pb chains (`2605.12023`, Sec. V).
4. Elimination of the `DIRHBS` finite-basis $D_p$ vs. $D_s$ discrepancy (`2605.12023`, Sec. IV).
5. Consistent field-theoretic treatment of long-range Coulomb effects ($\bar{c}_{\rm QCD}$, Varma–Schweitzer $D_{\rm reg}$ vs. $D_s^{\rm QCD}$, finite-$t$ crossover) when comparing theory with hard exclusive data (`2605.12023`, Sec. III; PC-2019 statement).
6. Renormalization-group-consistent quark-to-total QCD matching ($D_{\rm em}(t;Q^2) \leftrightarrow D^{\rm QCD}(t)$), realistic microscopic finite-$t$ $D_{\rm mat}(t)$ form factors, and quantitative coherent DVCS distinguishability bounds for scaling exponents and shell jumps across Ca, Sn, and Pb at EIC and EIcC (`2611.36693`, Sec. V; PC-2019 remaining question).

---

## Derivation

Throughout, we clearly distinguish **proved mathematical identities** (Steps 2, 3, and 5a) from **model-dependent numerical evaluations** (Steps 1, 4, 5b, and 6).

### 1. Self-Consistent Spherical RMF+BCS Formalism and Continuum Verification

We implement the relativistic meson-exchange Lagrangian of `1403.4039` and `2605.12023` covering both density-dependent meson-exchange EDFs (`DD-ME2`, `DD-ME1`, `TW99`) and nonlinear meson self-coupling EDFs (`NL3`, `NL3*`, `FSUGold`, plus linear Walecka `QHD-I`). For a spherical even-even spin-0 nucleus with nucleon Dirac spinors $\psi_a(\vec{r}) = \frac{1}{r}\binom{F_a(r)\,\mathcal{Y}_{\kappa_a m_a}}{i G_a(r)\,\mathcal{Y}_{-\kappa_a m_a}}$ ($F_a = r f_a$, $G_a = r g_a$, $\int_0^\infty (F_a^2 + G_a^2)\,dr = 1$), the radial Dirac equations are
$$\hbar c\left(\frac{d}{dr} + \frac{\kappa_a}{r}\right) F_a = -(\epsilon_a + M^* - V_\tau) G_a, \qquad \hbar c\left(\frac{d}{dr} - \frac{\kappa_a}{r}\right) G_a = (\epsilon_a - M^* - V_\tau) F_a,$$
where $M^*(r) = M + \hbar c\, g_\sigma(\rho_B)\sigma(r)$, $V_\tau(r) = \hbar c[g_\omega(\rho_B)\omega(r) + \tau_3 g_\rho(\rho_B)\rho(r)] + \Sigma_R(r) + \frac{1+\tau_3}{2}\hbar c\,\phi_C(r)$, and $\Sigma_R = \hbar c(g_\sigma'\sigma\rho_s + g_\omega'\omega\rho_B + g_\rho'\rho\rho_I)$ is the rearrangement self-energy for density-dependent couplings (zero for nonlinear EDFs). The Belinfante spatial stress tensor $T_{ij}(\vec{r}) = (\hat{r}_i\hat{r}_j - \frac{1}{3}\delta_{ij}) s(r) + \delta_{ij} p(r)$ yields the exact RMF matter densities (with $p_{\rm mat} = \frac{1}{3}(p_{3,\rm nuc} + p_{3,\rm mes}) + \Sigma_R \rho_B$ and $s_{\rm mat} = s_{\rm nuc} + s_{\rm mes}$):
$$3p_{\rm nuc}(r) = \frac{\hbar c}{4\pi}\sum_a v_a^2(2j_a+1)\left(f_a g_a' - f_a' g_a - \frac{2\kappa_a}{r} f_a g_a\right),$$
$$s_{\rm nuc}(r) = \frac{\hbar c}{4\pi}\sum_a v_a^2(2j_a+1)\left(f_a g_a' - f_a' g_a + \frac{\kappa_a}{r} f_a g_a\right),$$
$$s_{\rm mes}(r) = \hbar c\left[(\sigma')^2 - (\omega')^2 - (\rho')^2\right], \qquad 3p_{\rm mes}(r) = \hbar c\left[\tfrac{1}{2}(\omega')^2 + \tfrac{1}{2}(\rho')^2 - \tfrac{1}{2}(\sigma')^2 + 3U_{\rm vec} - 3W_\sigma\right].$$
Here $W_\sigma = \frac{1}{2}(m_\sigma/\hbar c)^2\sigma^2 + \frac{g_2}{3}\sigma^3 + \frac{g_3}{4}\sigma^4$ and $U_{\rm vec} = \frac{1}{2}(m_\omega/\hbar c)^2\omega^2 + \frac{1}{2}(m_\rho/\hbar c)^2\rho^2 + \frac{\zeta}{24}g_\omega^4\omega^4 + \Lambda_v (2g_\rho)^2 g_\omega^2 \rho^2\omega^2$ (with $g_2=g_3=\zeta=\Lambda_v=0$ for DD functionals). The pressure and shear moments are
$$D_p^{\rm mat} = \frac{M}{(\hbar c)^2}\int d^3r\, r^2 p_{\rm mat}(r), \qquad D_s^{\rm mat} = -\frac{4M}{15(\hbar c)^2}\int d^3r\, r^2 s_{\rm mat}(r).$$

We solve the coupled Dirac–Helmholtz–Poisson equations self-consistently in a spherical harmonic-oscillator (SHO) basis up to $N_{\rm sh}=36$ on a radial box $R_{\max}=24\,\mathrm{fm}$ using 4th-order Numerov finite differences for the meson Helmholtz equations and Anderson acceleration ($\mathrm{tol} = 10^{-9}$), and independently verify the converged $N_{\rm sh}=36$ Dirac orbitals against 4th-order Runge–Kutta (RK4) coordinate-space shooting.

**Benchmark validation & truncation audit**:
- At `DIRHBS`'s default $N_{\rm sh}=12$ (DD-ME2, Coulomb OFF), our solver reproduces `2605.12023` Table 1 across all six nuclei ($^{16}\mathrm{O}, {}^{40}\mathrm{Ca}, {}^{68}\mathrm{Ni}, {}^{90}\mathrm{Zr}, {}^{132}\mathrm{Sn}, {}^{208}\mathrm{Pb}$): $r_m$ matches to $0.000\,\mathrm{fm}$, $\mathcal{E}/A$ to $0.001\,\mathrm{MeV}$, and $D_p$ to $0.005\%\text{–}0.34\%$ (except $^{90}\mathrm{Zr}$ where $D_s=-4{,}123.3$ matches published $-4{,}124.0$ to $0.02\%$).
- Increasing $N_{\rm sh}$ from $12$ to $36$ collapses $|D_p - D_s|/|D_s|$ from $3.6\%$ down to $0.000\%\text{–}0.054\%$ and agrees with independent coordinate-space RK4 shooting to **$0.0004\%$** on $^{40}\mathrm{Ca}$ ($-931.17$ vs. $-931.17$) and **$0.0002\%$** on $^{208}\mathrm{Pb}$ ($-24{,}179.28$ vs. $-24{,}179.33$, $\max|\Delta\epsilon| = 1.25\times 10^{-3}\,\mathrm{MeV}$). This demonstrates that `2605.12023`'s $D(^{208}\mathrm{Pb}) = -25{,}374.2$ carries a **$4.94\%$ basis-truncation bias** relative to the continuum-converged DD-ME2 value $-24{,}179.3$, and that $^{78}\mathrm{Ni}$ (Coulomb OFF) converges to $D = -6.96$ ($99.86\%$ cancellation between $D_s^{\rm mes} = -4{,}970.0$ and $D_s^{\rm nuc} = +4{,}963.1$) rather than $\approx -90$.
- For linear Walecka `QHD-I`, we reproduce Guzey & Siddikov (`hep-ph/0509158`, Table 1, $d_A = \frac{5}{4} D_A$) to $0.01\%$ ($^{16}\mathrm{O}$: $-143.8$ vs. $-143.8$), $0.05\%$ ($^{40}\mathrm{Ca}$: $-1{,}525.7$ vs. $-1{,}525.0$), and $0.11\%$ ($^{90}\mathrm{Zr}$: $-8{,}266.8$ vs. $-8{,}258.0$).
- With Coulomb ON, all six modern EDFs reproduce experimental $^{208}\mathrm{Pb}$ binding energy (intrinsic $-7.778$ to $-7.883\,\mathrm{MeV}/A$, vs. exp. $-7.867\,\mathrm{MeV}/A$ before the $\sim -0.09\,\mathrm{MeV}/A$ CM correction) and charge radius ($5.475\text{–}5.530\,\mathrm{fm}$, vs. exp. $5.501\,\mathrm{fm}$), while spanning neutron skins $\Delta r_{np} = 0.193\,\mathrm{fm}$ (`DD-ME2`) to $0.289\,\mathrm{fm}$ (`NL3*`).

---

### 2. Proved Microscopic Derivation of the Shell-Closure Zigzag and Magic-Number Selection Rule

#### 2a. Exact Radial Dirac Shear-Pressure Identity
Subtracting the radial formulas for $s_a(r)$ and $3p_a(r)$ for any single Dirac orbital $a$ eliminates the Wronskian $f_a g_a' - f_a' g_a$ identically, yielding the exact local identity
$$4\pi r^2\bigl(s_a(r) - 3 p_a(r)\bigr) = \frac{3\kappa_a \hbar c}{r}\, F_a(r) G_a(r)$$
(verified to $2.27\times 10^{-13}$ on all $^{208}\mathrm{Pb}$ RMF orbitals). Moreover, differentiating $T_{ij}$ using the radial Dirac equations gives exact pointwise stress conservation for each orbital:
$$\frac{2}{3} s_a'(r) + \frac{2}{r} s_a(r) + p_a'(r) = -\rho_{s,a}(r) (M^*)'(r) - \rho_{B,a}(r) V_\tau'(r).$$

#### 2b. Exact 3D Harmonic-Oscillator Orbital Shear Law and $U(3)$ Sum Rule
In the leading non-relativistic reduction with effective mass $M^*$, the lower Dirac component is $G_a(r) \simeq -\frac{\hbar c}{2 M^*}(F_a' + \frac{\kappa_a}{r} F_a)$. Substituting this into the orbital shear integral $\mathcal{S}_a \equiv \int d^3r\, r^2 s_a(r) = \hbar c \int_0^\infty dr\, r^2(F_a G_a' - F_a' G_a + \frac{\kappa_a}{r} F_a G_a)$ yields
$$\frac{M^*}{\hbar^2}\mathcal{S}_a = -\frac{1}{2}\int_0^\infty dr\left[r^2 F_a F_a'' - r^2 (F_a')^2 + \kappa_a r F_a F_a' + \kappa_a(\kappa_a - 1) F_a^2\right].$$
Integrating by parts ($\int_0^\infty r F_a F_a'\,dr = -\frac{1}{2}$ and $\int_0^\infty r^2 (F_a')^2\,dr = -\int_0^\infty r^2 F_a F_a''\,dr + 1$) and using the spin-orbit identity $\kappa_a(\kappa_a - 1) = l(l+1) - 2\kappa_a$ (valid identically for both $\kappa_a = -(l+1)$ and $\kappa_a = +l$) simplifies this to:
$$\frac{M^*}{\hbar^2}\mathcal{S}_a = -\int_0^\infty dr\, r^2 F_a F_a'' - \frac{1}{2}l(l+1) + \frac{5}{4}\kappa_a + \frac{1}{2}.$$
For any 3D isotropic harmonic-oscillator eigenstate ($-F'' + \frac{l(l+1)}{r^2}F + \frac{r^2}{b_0^4} F = \frac{2N_{\rm osc}+3}{b_0^2} F$, with $N_{\rm osc} = 2n_r + l$ and $\kappa_a + 1 = -2\langle\vec{L}\cdot\vec{S}\rangle$), the exact oscillator moments $\langle \xi^2\rangle = N_{\rm osc} + \frac{3}{2}$ and $\langle \xi^4\rangle = \frac{1}{2}[3(N_{\rm osc}+\frac{3}{2})^2 - l(l+1) + \frac{3}{4}]$ ($\xi = r/b_0$) give $-\int_0^\infty r^2 F_a F_a''\,dr = \frac{1}{2}N_{\rm osc}(N_{\rm osc}+3) - \frac{1}{2}l(l+1) + \frac{3}{4}$. Combining all terms yields a **scale-independent ($b_0$-independent) exact closed form**:
$$\frac{M^*}{\hbar^2}\,\mathcal{S}_{n_r,l,j}^{\rm HO} = \frac{1}{2} N_{\rm osc}(N_{\rm osc}+3) - l(l+1) + \frac{5}{4}(\kappa + 1) = \frac{1}{2} N_{\rm osc}(N_{\rm osc}+3) - l(l+1) - \frac{5}{2}\langle \vec{L}\cdot\vec{S}\rangle.$$

**Theorem ($U(3)$ Major-Shell Shear Cancellation)**: *Summing over all orbitals $(n_r, l, j)$ in a filled 3D harmonic-oscillator major shell $N_{\rm osc} = 2n_r + l$ yields identically zero:*
$$\sum_{\substack{l = N_{\rm osc}\bmod 2 \\ \text{step } 2}}^{N_{\rm osc}} \sum_{j = |l-\frac{1}{2}|}^{l+\frac{1}{2}} (2j+1)\,\mathcal{S}_{n_r,l,j}^{\rm HO} \equiv 0 \qquad \forall\, N_{\rm osc} \ge 0.$$

*Proof*: First sum over the spin-orbit doublet at fixed $l$: since $\sum_j (2j+1)\langle \vec{L}\cdot\vec{S}\rangle = (2l+2)(\frac{l}{2}) + 2l(-\frac{l+1}{2}) = 0$ (and $\langle \vec{L}\cdot\vec{S}\rangle=0$ for $l=0$), the spin-orbit term vanishes identically for every $l$, leaving
$$\sum_{l \equiv N_{\rm osc}\,(\mathrm{mod}\,2)}^{N_{\rm osc}} 2(2l+1)\left[\frac{1}{2} N_{\rm osc}(N_{\rm osc}+3) - l(l+1)\right].$$
Writing $l = N_{\rm osc} - 2k$ ($k = 0, \dots, \lfloor N_{\rm osc}/2\rfloor$), elementary power-sum identities give $\sum (2l+1) = \frac{1}{2}(N_{\rm osc}+1)(N_{\rm osc}+2)$ and $\sum (2l+1) l(l+1) = \frac{1}{4} N_{\rm osc}(N_{\rm osc}+1)(N_{\rm osc}+2)(N_{\rm osc}+3)$, so the bracketed sum cancels identically for all $N_{\rm osc} \ge 0$. $\square$

#### 2c. Consequence: The Magic-Number Selection Rule and Intruder Scaling
Because $D_s^{\rm nuc} = -\frac{4M}{15(\hbar c)^2}\sum_a (2j_a+1)\mathcal{S}_a$ carries a **minus sign** in front of $\mathcal{S}_a$:
- **Low-$l$ / spin-down ($j = l - \frac{1}{2}$) orbitals** have $\mathcal{S}_a > 0 \implies D_s^{\rm nuc}(a) < 0$ (adding coherently to the negative meson shear $D_s^{\rm mes}$).
- **High-$l$ nodeless spin-aligned intruder orbitals** ($n_r = 0$, $N_{\rm osc} = l$, $\kappa = -(l+1)$, degeneracy $2l+2$) have the most negative $\mathcal{S}_a$:
  $$\frac{M^*}{\hbar^2}\mathcal{S}_{0,l,l+1/2}^{\rm HO} = \frac{1}{2}l(l+3) - l(l+1) - \frac{5}{4}l = -\frac{1}{4} l(2l+3) < 0,$$
  giving a **large positive** nuclear D-term contribution:
  $$D_s^{\rm nuc}(0l_{l+1/2}) \simeq +\frac{4M}{15}\cdot\frac{\hbar^2}{M^*}\cdot (2l+2)\cdot \frac{l(2l+3)}{4} = +\frac{2M}{15 M^*} l(l+1)(2l+3).$$
  Evaluating $-\mathrm{deg}\cdot \frac{M^*}{\hbar^2}\mathcal{S}^{\rm HO} = +\frac{1}{2}l(l+1)(2l+3)$ gives $+54.0$ ($0f_{7/2}$), $+110.0$ ($0g_{9/2}$), $+195.0$ ($0h_{11/2}$), and $+315.0$ ($0i_{13/2}$). Since $l_{\max} \sim A^{1/3}$ and $M \propto A$, a single uncompensated intruder orbital scales as **$D_s^{\rm nuc}(\text{intruder}) \propto A \cdot l_{\max}^3 \sim +A^2$**!
- **Selection rule**:
  1. **HO-dominated closures** ($N = 8, 20, 40, 70$, and $N=126$ where $N_{\rm osc}=5$ completes above $0i_{13/2}$) strongly cancel $D_s^{\rm nuc}$ via the $U(3)$ sum rule, leaving $D_s \approx D_s^{\rm mes}$ and producing **local maxima of $|D|$** ($^{16}\mathrm{O}$, $^{40}\mathrm{Ca}$, $^{68}\mathrm{Ni}$, $^{120}\mathrm{Sn}$, $^{208}\mathrm{Pb}$).
  2. **Spin-orbit intruder closures** ($N = 28\,[0f_{7/2}]$, $50\,[0g_{9/2}]$, $82\,[0h_{11/2}]$, $114\,[0i_{13/2}]$) isolate an uncompensated positive $0l_{l+1/2}$ intruder above a closed HO core, producing **local minima of $|D|$** ($^{48}\mathrm{Ca}$, $^{56}\mathrm{Ni}$, $^{78}\mathrm{Ni}$, $^{100}\mathrm{Sn}$, $^{132}\mathrm{Sn}$, $^{196}\mathrm{Pb}$).
  3. **Exact microscopic RMF confirmation (DD-ME2, Coulomb OFF)**:

| Nucleus | $D_s$ | $D_s^{\rm mes}$ | $D_s^{p}$ | $D_s^{n}$ | Dominant intruder orbital |
|---|---:|---:|---:|---:|---|
| $^{40}\mathrm{Ca}$ | $-931.1$ | $-1{,}062.1$ | $+65.5$ | $+65.5$ | none ($+0.0$) |
| $^{48}\mathrm{Ca}$ | $-557.0$ | $-1{,}675.3$ | $-5.6$ | $+1{,}123.9$ | $n\,0f_{7/2}$: $+1{,}031.0$ |
| $^{68}\mathrm{Ni}$ | $-1{,}948.5$ | $-3{,}539.9$ | $+1{,}368.5$ | $+222.8$ | $p\,0f_{7/2}$: $+1{,}406.7$ |
| $^{78}\mathrm{Ni}$ | $-7.3$ | $-4{,}970.3$ | $+1{,}418.5$ | $+3{,}544.4$ | $n\,0g_{9/2}$: $+3{,}331.3$ (+ $p\,0f_{7/2}$) |
| $^{90}\mathrm{Zr}$ | $-4{,}091.1$ | $-7{,}049.5$ | $-622.2$ | $+3{,}580.5$ | $n\,0g_{9/2}$: $+3{,}753.2$ |
| $^{132}\mathrm{Sn}$ | $-4{,}281.7$ | $-16{,}598.6$ | $+3{,}717.9$ | $+8{,}598.9$ | $n\,0h_{11/2}$: $+9{,}699.0$ (+ $p\,0g_{9/2}$) |
| $^{208}\mathrm{Pb}$ | $-24{,}217.3$ | $-45{,}903.3$ | $+6{,}373.8$ | $+15{,}312.2$ | $n\,0i_{13/2}$: $+24{,}245.1$ |

Because the $A^2$ positive intruder shear competes against the $-0.23 A^{2.29}$ negative meson shear, **finite-nucleus shell structure systematically lowers the effective scaling exponent** from $\beta_{\rm mes} \approx 2.29$ down to $\beta_{\rm surf} \approx 2.02\text{–}2.16$ across $A = 16\text{–}208$!

---

### 3. Proved Exact Coulomb Theorems and Comparison Prescription

In a real nucleus, the total energy–momentum tensor splits into QCD (matter: nucleons + mesons) and QED (Maxwell electromagnetic field): $T^{\mu\nu}_{\rm full} = T^{\mu\nu}_{\rm QCD} + T^{\mu\nu}_{\rm QED}$. While $\partial_\mu T^{\mu\nu}_{\rm full} = 0$, the separate pieces satisfy $\partial_i T^{ij}_{\rm QCD} = -\partial_i T^{ij}_{\rm QED} = +\rho_p(r) E^j(r)$ with static radial electric field $E_r(r) = \frac{\alpha_{\rm em}\hbar c\, Q_p(r)}{r^2}$ and enclosed charge $Q_p(r) = \int_0^r 4\pi r'^2 \rho_p(r')\,dr'$.

The QED stress densities are purely longitudinal/traceless:
$$T^{00}_{\rm QED} = \frac{\alpha_{\rm em}\hbar c\, Q_p(r)^2}{8\pi r^4}, \qquad p_{\rm QED}(r) = +\frac{\alpha_{\rm em}\hbar c\, Q_p(r)^2}{24\pi r^4}, \qquad s_{\rm QED}(r) = -\frac{\alpha_{\rm em}\hbar c\, Q_p(r)^2}{4\pi r^4},$$
satisfying $6p_{\rm QED}(r) + s_{\rm QED}(r) \equiv 0$ pointwise. Because $\partial_i T^{ij}_{\rm QCD} \neq 0$, the QCD EMT matrix element acquires a non-conserved form factor $\bar{c}_{\rm QCD}(t) = -\bar{c}_{\rm QED}(t)$:
$$\langle p'|T^{\mu\nu}_{\rm QCD}|p\rangle = 2A_{\rm QCD}(t) P^\mu P^\nu + \frac{D_{\rm QCD}(t)}{2}(\Delta^\mu\Delta^\nu - g^{\mu\nu}\Delta^2) + 2M^2 g^{\mu\nu}\bar{c}_{\rm QCD}(t).$$

#### Theorem 1 (Matter von Laue Shift and $\bar{c}_{\rm QCD}(0)$)
Integrating $\frac{2}{3} s'_{\rm QCD} + \frac{2}{r} s_{\rm QCD} + p'_{\rm QCD} = +\frac{\alpha_{\rm em}\hbar c\, Q_p(r)\rho_p(r)}{r^2}$ over $\int d^3r\, r(\cdot)$ yields the exact identity:
$$\int d^3r\, p_{\rm QCD}(r) = -\frac{1}{3}\int_0^\infty 4\pi r^2 dr\, \frac{\alpha_{\rm em}\hbar c\, Q_p(r)\rho_p(r)}{r} = -\frac{1}{3} E_{\rm Coul}, \qquad \bar{c}_{\rm QCD}(0) = -\frac{1}{M}\int d^3r\, p_{\rm QCD}(r) = +\frac{E_{\rm Coul}}{3M}.$$

#### Theorem 2 (Exact Virial Splitting $D_p^{\rm QCD} - D_s^{\rm QCD}$ and IR-Finite $\bar{c}_{\rm QCD}'(0)$)
Multiplying the radial balance equation by $4\pi r^5$ and integrating from $0$ to $\infty$ (since $s_{\rm QCD}, p_{\rm QCD}$ decay exponentially at $r\to\infty$ while $Q_p(r) \to Z$):
$$-5\int d^3r\, r^2 p_{\rm QCD}(r) - \frac{4}{3}\int d^3r\, r^2 s_{\rm QCD}(r) = \int_0^\infty dr\, \alpha_{\rm em}\hbar c\, r^3 \cdot \frac{Q_p(r)}{r^2}\cdot\frac{Q_p'(r)}{4\pi r^2}\cdot 4\pi r^2 = \frac{\alpha_{\rm em}\hbar c}{2}\int_0^\infty dr\, r \frac{d}{dr}\bigl[Q_p(r)^2 - Z^2\bigr].$$
Integrating the right-hand side by parts yields $+\frac{\alpha_{\rm em}\hbar c}{2} I_Q$ where $I_Q \equiv \int_0^\infty dr\,[Z^2 - Q_p(r)^2] > 0$ is strictly IR-finite ($I_Q = \frac{6}{7} Z^2 R$ for a uniform sphere of radius $R$). Dividing by $-5$ and multiplying by $M/(\hbar c)^2$ proves:
$$D_p^{\rm QCD} - D_s^{\rm QCD} = -\frac{M\alpha_{\rm em}}{10\hbar c}\, I_Q = -6 M^2 \bar{c}_{\rm QCD}'(0).$$
Consequently, $\bar{c}_{\rm QCD}(t)$ has a strictly IR-finite slope and radius:
$$\langle r^2\rangle_{\bar{c}_{\rm QCD}} \equiv \frac{6 \bar{c}_{\rm QCD}'(0)}{\bar{c}_{\rm QCD}(0)} = \frac{3\alpha_{\rm em}\hbar c\, I_Q}{10 E_{\rm Coul}} \quad \left(= \frac{3}{7} R^2\text{ for a uniform sphere}\right).$$

#### Theorem 3 (Exact Equivalence of Varma–Schweitzer $D_{\rm reg}$ and Donoghue IR Subtraction $D_{\rm fin}$)
Because $6p_{\rm QED} + s_{\rm QED} \equiv 0$ pointwise, the Varma–Schweitzer minimal regularized combination (`2006.06602`) reduces identically to matter densities and hence, via Theorem 2:
$$D_{\rm reg} \equiv \frac{4M}{9(\hbar c)^2}\int d^3r\, r^2\bigl[6p_{\rm tot} + s_{\rm tot}\bigr] = \frac{8}{3} D_p^{\rm QCD} - \frac{5}{3} D_s^{\rm QCD} = D_s^{\rm QCD} + \frac{8}{3}(D_p^{\rm QCD} - D_s^{\rm QCD}) = D_s^{\rm QCD} - \frac{4M\alpha_{\rm em}}{15\hbar c}\, I_Q.$$
On the other hand, computing the finite-$t$ QED shear form factor $D_{\rm QED}(t) = -\frac{4M}{(\hbar c)^2 q^2}\int d^3r\, j_2(qr) s_{\rm QED}(r)$ by splitting $Q_p(r)^2 = Z^2 + [Q_p(r)^2 - Z^2]$ and using $\int_0^\infty \frac{j_2(x)}{x^2}\,dx = \frac{\pi}{16}$ gives identically for all $q = \sqrt{-t}/\hbar c > 0$:
$$D_{\rm QED}(t) = \frac{\pi M Z^2\alpha_{\rm em}}{4\sqrt{-t}} + \frac{4M\alpha_{\rm em}}{\hbar c\, q^2}\int_0^\infty dr\, \frac{j_2(qr)}{r^2}\bigl[Q_p(r)^2 - Z^2\bigr].$$
Using $j_2(qr)/(q^2 r^2) \to 1/15$ as $q\to 0^+$ yields the exact identity:
$$D_{\rm fin} \equiv \lim_{t\to 0^-}\left[D_{\rm full}(t) - \frac{\pi M Z^2\alpha_{\rm em}}{4\sqrt{-t}}\right] = D_s^{\rm QCD} - \frac{4M\alpha_{\rm em}}{15\hbar c}\, I_Q \equiv D_{\rm reg}.$$

**Quantitative impact in DD-ME2** (all three theorems verified to $0.01\%\text{–}1.5\%$):

| Nucleus | $D_{\rm no-C}$ | $D_s^{\rm QCD}$ ($\Delta|D|$) | $D_p^{\rm QCD}$ ($\Delta|D|$) | $D_{\rm reg}$ ($\Delta|D|$) | $D_{\rm fin}(q\to 0)$ | $\bar{c}_{\rm QCD}(0)$ | $\sqrt{\langle r^2\rangle_{\bar{c}}}$ (fm) |
|---|---:|---:|---:|---:|---:|---:|---:|
| $^{16}\mathrm{O}$ | $-91.0$ | $-88.4$ ($-2.9\%$) | $-98.8$ ($+8.5\%$) | $-116.1$ ($+27.6\%$) | $-116.0$ | $3.792\times 10^{-4}$ | $2.189$ |
| $^{40}\mathrm{Ca}$ | $-931.1$ | $-894.6$ ($-3.9\%$) | $-1{,}104.1$ ($+18.6\%$) | $-1{,}453.2$ ($+56.1\%$) | $-1{,}450.7$ | $7.243\times 10^{-4}$ | $2.844$ |
| $^{48}\mathrm{Ca}$ | $-557.0$ | $-540.3$ ($-3.0\%$) | $-792.4$ ($+42.3\%$) | $-1{,}212.4$ ($+117.7\%$) | $-1{,}209.4$ | $5.978\times 10^{-4}$ | $2.862$ |
| $^{90}\mathrm{Zr}$ | $-4{,}091.1$ | $-3{,}949.5$ ($-3.5\%$) | $-6{,}281.8$ ($+53.5\%$) | $-10{,}169.1$ ($+148.6\%$) | $-10{,}151.6$ | $1.026\times 10^{-3}$ | $3.548$ |
| $^{132}\mathrm{Sn}$ | $-4{,}281.7$ | $-4{,}758.7$ ($+11.1\%$) | $-10{,}648.1$ ($+148.7\%$) | $-20{,}463.9$ ($+377.9\%$) | $-20{,}443.0$ | $9.812\times 10^{-4}$ | $3.933$ |
| $^{208}\mathrm{Pb}$ | $-24{,}217.3$ | $-26{,}197.6$ ($+8.2\%$) | $-55{,}494.3$ ($+129.2\%$) | $-104{,}322.1$ ($+330.8\%$) | $-104{,}256.3$ | $1.424\times 10^{-3}$ | $4.619$ |

**Physical prescription for comparing with data**:
1. The term $-\frac{4M\alpha_{\rm em}}{15\hbar c} I_Q \propto -\alpha_{\rm em} Z^2 A^{4/3} \sim -A^{10/3}$ dominates $D_{\rm reg} = D_{\rm fin}$ in heavy nuclei ($+330.8\%$ in $^{208}\mathrm{Pb}$), inflating its apparent scaling exponent to **$\beta_{D_{\rm reg}} \in [2.594, 2.603]$** across all six EDFs.
2. In twist-2 hard exclusive scattering (DVCS / TCS / meson electroproduction), the leading-twist quark/gluon spin-2 operator is **traceless**, so its matrix element projects strictly onto $D_s^{\rm QCD}(t)$ (from $s_{\rm QCD}(r)$), completely free of both $g^{\mu\nu}\bar{c}_{\rm QCD}(t)$ (which contaminates $D_p^{\rm QCD}$ by $+129\%$ in $^{208}\mathrm{Pb}$) and the QED stress tensor $T^{\mu\nu}_{\rm QED}$ (which contaminates $D_{\rm reg}$ by $+331\%$).
3. Therefore, when comparing nuclear theory against hard exclusive data, one must **keep the Coulomb potential in the nuclear equations of motion** (to obtain realistic charge/proton/neutron radii and shell ordering) and extract **$D_s^{\rm QCD}(t) = -\frac{4M}{(\hbar c)^2 q^2}\int d^3r\, j_2(qr)\, s_{\rm QCD}(r)$** from the matter (nucleon+meson) shear density alone. Its indirect structural Coulomb shift relative to Coulomb-OFF QCD is modest ($-2.9\%$ to $-3.9\%$ for $A \le 90$, $+8.2\%$ to $+11.1\%$ for $^{208}\mathrm{Pb}$ and $^{132}\mathrm{Sn}$).

---

### 4. Multi-EDF Scaling Exponents and Self-Consistent BCS Pairing across Ca, Sn, and Pb

#### 4a. Six Modern Relativistic EDFs across Ten Magic Nuclei ($N_{\rm sh}=28, R_{\max}=24\,\mathrm{fm}$)
The table below gives $D_s^{\rm QCD}(0)$ for Coulomb OFF (top row) and Coulomb ON (bottom row) across six published EDFs spanning both density-dependent (`DD-ME2`, `DD-ME1`, `TW99`) and nonlinear (`NL3`, `NL3*`, `FSUGold`) parameterizations:

| Nucleus | Mode | DD-ME2 | DD-ME1 | TW99 | NL3 | NL3* | FSUGold |
|---|---|---:|---:|---:|---:|---:|---:|
| $^{16}\mathrm{O}$ | OFF / ON | $-91.0$ / $-88.4$ | $-91.5$ / $-88.9$ | $-95.4$ / $-93.1$ | $-94.9$ / $-92.1$ | $-95.9$ / $-93.1$ | $-99.0$ / $-96.9$ |
| $^{40}\mathrm{Ca}$ | OFF / ON | $-931.1$ / $-894.6$ | $-934.9$ / $-899.8$ | $-979.1$ / $-949.9$ | $-975.2$ / $-939.1$ | $-977.2$ / $-941.2$ | $-988.2$ / $-961.7$ |
| $^{48}\mathrm{Ca}$ | OFF / ON | $-557.0$ / $-540.3$ | $-559.8$ / $-545.0$ | $-623.2$ / $-616.4$ | $-642.4$ / $-625.3$ | $-644.8$ / $-627.9$ | $-648.6$ / $-647.1$ |
| $^{56}\mathrm{Ni}$ | OFF / ON | $-133.2$ / $-90.0$ | $-143.7$ / $-103.1$ | $-200.1$ / $-178.7$ | $-306.7$ / $-257.5$ | $-321.8$ / $-270.7$ | $-266.2$ / $-252.9$ |
| $^{68}\mathrm{Ni}$ | OFF / ON | $-1{,}948.5$ / $-1{,}960.4$ | $-1{,}959.4$ / $-1{,}975.6$ | $-2{,}102.7$ / $-2{,}146.3$ | $-2{,}100.8$ / $-2{,}127.2$ | $-2{,}096.7$ / $-2{,}124.0$ | $-2{,}144.1$ / $-2{,}199.0$ |
| $^{78}\mathrm{Ni}$ | OFF / ON | $-7.3$ / $-92.4$ | $-7.7$ / $-99.9$ | $-212.2$ / $-329.0$ | $-155.3$ / $-272.0$ | $-137.2$ / $-257.9$ | $-327.4$ / $-465.1$ |
| $^{90}\mathrm{Zr}$ | OFF / ON | $-4{,}091.1$ / $-3{,}949.5$ | $-4{,}103.2$ / $-3{,}979.4$ | $-4{,}425.2$ / $-4{,}367.4$ | $-4{,}501.4$ / $-4{,}371.2$ | $-4{,}479.2$ / $-4{,}354.0$ | $-4{,}470.6$ / $-4{,}446.7$ |
| $^{100}\mathrm{Sn}$ | OFF / ON | $-2{,}511.3$ / $-2{,}310.2$ | $-2{,}538.6$ / $-2{,}359.3$ | $-2{,}849.7$ / $-2{,}783.9$ | $-3{,}187.2$ / $-2{,}969.0$ | $-3{,}193.0$ / $-2{,}972.8$ | $-3{,}025.5$ / $-3{,}003.6$ |
| $^{132}\mathrm{Sn}$ | OFF / ON | $-4{,}281.7$ / $-4{,}758.7$ | $-4{,}267.8$ / $-4{,}792.1$ | $-5{,}085.4$ / $-5{,}762.2$ | $-4{,}826.0$ / $-5{,}491.7$ | $-4{,}691.1$ / $-5{,}381.3$ | $-5{,}321.4$ / $-6{,}103.3$ |
| $^{208}\mathrm{Pb}$ | OFF / ON | $-24{,}217.3$ / $-26{,}197.6$ | $-24{,}162.5$ / $-26{,}385.6$ | $-26{,}900.8$ / $-29{,}863.7$ | $-26{,}066.1$ / $-28{,}952.8$ | $-25{,}434.6$ / $-28{,}447.2$ | $-27{,}156.8$ / $-30{,}540.5$ |

Power-law fits $|D| = c\, A^\beta$ across all six EDFs yield tightly clustered universal bands:

| EDF | Meson $D_s^{\rm mes}$ fit | $\beta_{\rm HO4}$ (OFF) | $\beta_{\rm Tab1}$ (OFF) | $\beta_{\rm Tab1}$ (ON) | $\beta_{D_{\rm reg}}$ (ON) |
|---|---|---:|---:|---:|---:|
| `DD-ME2` | $-0.228\, A^{2.297}$ | $2.141$ | $2.020$ | $2.071$ | $2.603$ |
| `DD-ME1` | $-0.227\, A^{2.296}$ | $2.139$ | $2.017$ | $2.072$ | $2.602$ |
| `TW99` | $-0.240\, A^{2.298}$ | $2.165$ | $2.057$ | $2.116$ | $2.601$ |
| `NL3` | $-0.225\, A^{2.293}$ | $2.155$ | $2.044$ | $2.106$ | $2.600$ |
| `NL3*` | $-0.227\, A^{2.294}$ | $2.142$ | $2.028$ | $2.093$ | $2.594$ |
| `FSUGold` | $-0.255\, A^{2.273}$ | $2.156$ | $2.053$ | $2.116$ | $2.596$ |

Adding the impulse-approximation bulk contribution $D_{\rm bulk}(0) = A^2 D_N(0)$ (`hep-ph/0509158`, `2611.36693`) yields the total forward QCD D-term $D_{Z,N}(0) = D_{\rm surf}(0) + A^2 D_N(0)$: in DD-ME2 across the Table-1 magic nuclei, $\beta_{\rm tot} = 2.008$ ($D_N = -1.5$, $^{208}\mathrm{Pb}$ surface fraction $27.2\%$), $2.006$ ($D_N = -2.0$, $21.9\%$), and $2.004$ ($D_N = -4.0$, $12.3\%$).

#### 4b. Self-Consistent Monopole BCS Pairing across Full Ca, Sn, and Pb Chains
To test pairing stability without breaking spherical symmetry, we couple the RMF equations to the standard constant-pairing-strength BCS gap equations ($v_a^2 = \frac{1}{2}[1 - (\epsilon_a - \lambda)/\sqrt{(\epsilon_a-\lambda)^2 + \Delta^2}]$, $\frac{G}{4}\sum_a (2j_a+1)/E_a = 1$, $\sum_a (2j_a+1) v_a^2 = N_{\rm act}$) with empirical neutron pairing $G_n = 18/A\,\mathrm{MeV}$ inside an active window $|\epsilon_a - \epsilon_F| \le 12\,\mathrm{MeV}$ (proton pairing vanishes identically for magic $Z = 20, 50, 82$). This reproduces physical mid-shell neutron gaps $\Delta_n \approx 0.7\text{–}1.2\,\mathrm{MeV}$ and exact pairing collapse $\Delta_n = 0$ at $N = 20, 28, 50, 82, 126$.

Across `DD-ME2`, `NL3`, and `FSUGold` (Coulomb OFF; plus Coulomb-ON check in DD-ME2), BCS pairing establishes a clean **dichotomy between true magic closures and small-gap sub-shells**:

| EDF | $^{40}\mathrm{Ca}\to{}^{48}\mathrm{Ca}$ | $^{120}\mathrm{Sn}\to{}^{132}\mathrm{Sn}$ (noP / BCS) | $^{196}\mathrm{Pb}$ vs. $^{208}\mathrm{Pb}$ (noP / BCS) | $\Delta_n(^{196}\mathrm{Pb})$ |
|---|---:|---:|---:|---:|
| `DD-ME2` (OFF) | $-40.2\%$ ($-931.1\to -557.0$) | $-55.4\%$ / $-48.1\%$ ($-9{,}615/-8{,}254\to -4{,}288$) | $-57.6\%$ / $-30.0\%$ ($-10{,}271/-16{,}977\to -24{,}238$) | $0.84\,\mathrm{MeV}$ |
| `DD-ME2` (ON) | $-39.6\%$ ($-894.6\to -540.3$) | $-46.2\%$ (BCS: $-8{,}846\to -4{,}759$) | $-54.3\%$ / $-23.8\%$ ($-11{,}962/-19{,}951\to -26{,}198$) | $0.82\,\mathrm{MeV}$ |
| `NL3` (OFF) | $-34.1\%$ ($-975.2\to -642.3$) | $-52.8\%$ / $-36.2\%$ ($-10{,}243/-7{,}566\to -4{,}830$) | $-52.4\%$ / $-29.2\%$ ($-12{,}402/-18{,}464\to -26{,}076$) | $0.86\,\mathrm{MeV}$ |
| `FSUGold` (OFF) | $-34.4\%$ ($-988.2\to -648.6$) | $-48.4\%$ / $-36.4\%$ ($-10{,}333/-8{,}384\to -5{,}330$) | $-51.3\%$ / $-25.6\%$ ($-13{,}244/-20{,}217\to -27{,}176$) | $0.87\,\mathrm{MeV}$ |

The physical reason is transparent from our Section 2 theorem: in $^{208}\mathrm{Pb}$, the neutron single-particle gap above the $0i_{13/2}$ intruder at $N = 114$ is only $0.727\,\mathrm{MeV} < \Delta_n(^{196}\mathrm{Pb}) = 0.836\,\mathrm{MeV}$, so pairing scatters neutrons across $N=114$ between the positive-shear intruder $0i_{13/2}$ and the negative-shear low-$l$ orbitals $(1f_{5/2}, 2p_{3/2}, 2p_{1/2})$, washing out roughly half of the $^{196}\mathrm{Pb}$ dip. By contrast, at the true magic gaps $N = 20, 28, 82, 126$, $\Delta_n$ collapses to zero and the magic extrema ($^{40}\mathrm{Ca}$, $^{48}\mathrm{Ca}$, $^{132}\mathrm{Sn}$, $^{208}\mathrm{Pb}$) remain sharp and robust. (Caveat: quadrupole deformation in open-shell mid-shell isotopes and continuum HFB coupling near neutron drip lines are not included in this spherical BCS analysis.)

---

### 5. Exact Quark-to-Total QCD Matching and Neutron-Intruder Charge-Weight Suppression

#### 5a. Exact Leading-Order $SU(3)_f$ Decomposition and Evolution
Leading-order coherent nuclear DVCS probes the charge-squared weighted quark D-term
$$D_{\rm em}(t; Q^2) \equiv \sum_{q=u,d,s} e_q^2\, D_{q/A}(t; Q^2) = \frac{2}{9} D_\Sigma(t; Q^2) + \frac{1}{6} D_3(t; Q^2) + \frac{1}{18} D_8(t; Q^2),$$
where $D_\Sigma = D_u + D_d + D_s$, $D_3 = D_u - D_d$, and $D_8 = D_u + D_d - 2D_s$. Because the total QCD D-term $D^{\rm QCD}(t) = D_\Sigma(t; Q^2) + D_g(t; Q^2)$ is renormalization-group invariant, leading-order spin-2 DGLAP/ERBL evolution ($n_f=3$, $\beta_0 = 11 - \frac{2}{3}n_f = 9$, $p_{\rm NS} = \frac{32}{9\beta_0} = \frac{32}{81}$, $p_\Sigma = \frac{32+6n_f}{9\beta_0} = \frac{50}{81}$) gives exactly:
$$D_\Sigma(t; Q^2) = \frac{3n_f}{16+3n_f} D^{\rm QCD}(t) + \left(D_\Sigma(t; \mu_0^2) - \frac{3n_f}{16+3n_f} D^{\rm QCD}(t)\right)\left(\frac{\alpha_s(Q^2)}{\alpha_s(\mu_0^2)}\right)^{p_\Sigma},$$
$$D_{3,8}(t; Q^2) = D_{3,8}(t; \mu_0^2)\left(\frac{\alpha_s(Q^2)}{\alpha_s(\mu_0^2)}\right)^{p_{\rm NS}}.$$
In the asymptotic $Q^2 \to \infty$ limit, the non-singlet components vanish and $D_\Sigma \to \frac{9}{25} D^{\rm QCD}$, fixing the universal ratio $D_{\rm em}(t; \infty) = \frac{2}{9}\cdot\frac{9}{25} D^{\rm QCD}(t) = \frac{2}{25} D^{\rm QCD}(t) = 0.08\, D^{\rm QCD}(t)$.

#### 5b. Hadronic Convolution Matching and Isospin Damping of Neutron Shell Jumps
At finite experimental scales ($\mu_0 = 2\,\mathrm{GeV}$), RMF resolves the collective QCD shear into proton, neutron, and isoscalar-dominated meson components: $D_s^{\rm QCD} = D_s^p + D_s^n + D_s^{\rm mes}$. Using Guzey & Siddikov's leading-twist convolution identity (`hep-ph/0509158` Eq. (21)), the surface quark D-terms inherit the parton momentum fractions $M_{q/i}(\mu_0^2) = \int_0^1 dx\, x f_{q/i}(x,\mu_0^2)$ of each hadronic constituent:
$$D_{q/A}^{\rm surf}(0; \mu_0^2) = M_{q/p} D_s^p + M_{q/n} D_s^n + M_{q/\rm mes} D_s^{\rm mes}.$$
Taking standard $\mu_0 = 2\,\mathrm{GeV}$ proton quark momentum fractions ($M_{u/p} = 0.347$, $M_{d/p} = 0.190$, $M_{s/p} = 0.033$, $f_{q,N} = 0.570$, isospin-symmetric neutron $M_{u/n} = M_{d/p}$, $M_{d/n} = M_{u/p}$) and isoscalar meson fractions $f_{q,\rm mes} = 0.570$ (varied across $[0.45, 0.65]$ to quantify the unmeasured meson gluon-fraction uncertainty), the charge-weighted conversion factors are strictly ordered:
$$M_{{\rm em}/n} = 0.1270 \;<\; M_{{\rm em}/\rm mes} = 0.1531 \;<\; M_{{\rm em}/p} = 0.1793.$$

This ordering produces two important phenomenological consequences (evaluated on DD-ME2 Coulomb-ON BCS solutions):

| Nucleus | $D_s^{\rm QCD}$ | $D_{\rm em}(2\,\mathrm{GeV})$ | $R_{\rm em/QCD}$ | $f_{q,\rm mes}\in[0.45,0.65]$ band | $D_{\rm em}(\infty)$ | $\kappa_{\rm eff}$ |
|---|---:|---:|---:|---|---:|---:|
| $^{40}\mathrm{Ca}$ | $-894.6$ | $-136.4$ | $0.1524$ | $[-103.0,\,-158.6]$ | $-71.6$ | $0.0449$ |
| $^{48}\mathrm{Ca}$ | $-540.3$ | $-111.7$ | $0.2068$ | $[-58.6,\,-147.2]$ | $-43.2$ | $0.0240$ |
| $^{90}\mathrm{Zr}$ | $-3{,}949.5$ | $-711.0$ | $0.1800$ | $[-489.3,\,-858.8]$ | $-316.0$ | $0.0353$ |
| $^{120}\mathrm{Sn}$ | $-8{,}846.4$ | $-1{,}255.4$ | $0.1419$ | $[-846.5,\,-1{,}528.0]$ | $-707.7$ | $0.0318$ |
| $^{132}\mathrm{Sn}$ | $-4{,}758.7$ | $-850.2$ | $0.1787$ | $[-320.1,\,-1{,}203.6]$ | $-380.7$ | $0.0172$ |
| $^{196}\mathrm{Pb}$ | $-19{,}950.6$ | $-3{,}344.3$ | $0.1676$ | $[-2{,}008.2,\,-4{,}235.0]$ | $-1{,}596.0$ | $0.0270$ |
| $^{208}\mathrm{Pb}$ | $-26{,}197.6$ | $-4{,}222.7$ | $0.1612$ | $[-2{,}763.0,\,-5{,}195.8]$ | $-2{,}095.8$ | $0.0297$ |

1. **Realistic $\kappa_{\rm eff}$ is below `2611.36693`'s smallest benchmark**: Defining $\kappa_{\rm eff} \equiv -D_{\rm em}(2\,\mathrm{GeV})/[\frac{5}{9} A^{7/3}]$ as in `2611.36693` Eq. (59), $^{208}\mathrm{Pb}$ yields $\kappa_{\rm eff} = 0.0297$ in DD-ME2 and $0.0343$ in FSUGold ($D_{\rm em} = -4{,}878.3$), strictly below the $\kappa = 0.05$ benchmark of `2611.36693`. Under LO spin-2 evolution ($\Lambda_{\rm QCD}=0.25\,\mathrm{GeV}$), $D_{\rm em}(^{208}\mathrm{Pb})$ decreases logarithmically from $-4{,}222.7$ ($Q^2=4\,\mathrm{GeV}^2$) to $-4{,}012.9$ ($10\,\mathrm{GeV}^2$), $-3{,}675.1$ ($100\,\mathrm{GeV}^2$), $-3{,}327.3$ ($10^4\,\mathrm{GeV}^2$), and $-2{,}095.8$ ($Q^2\to\infty$).
2. **Neutron-intruder charge-weight suppression**: At neutron magic closures ($^{48}\mathrm{Ca}, {}^{132}\mathrm{Sn}$), the positive neutron intruder $D_s^n > 0$ cancels a large fraction of the negative meson shear $D_s^{\rm mes} < 0$. Because $M_{{\rm em}/n} < M_{{\rm em}/\rm mes}$, DVCS under-weights this positive neutron cancellation, raising $R_{\rm em/QCD}$ ($0.1524 \to 0.2068$ in Ca; $0.1419 \to 0.1787$ in Sn) and **damping observable DVCS shell drops**: $^{40}\mathrm{Ca}\to{}^{48}\mathrm{Ca}$ shrinks from **$39.6\%$** in $D^{\rm QCD}$ to **$18.1\%$** in $D_{\rm em}$, and $^{120}\mathrm{Sn}\to{}^{132}\mathrm{Sn}$ shrinks from **$46.2\%$** to **$32.3\%$**. Furthermore, the $f_{q,\rm mes}\in [0.45,0.65]$ matching band ($\pm 29\%$ in $^{208}\mathrm{Pb}$, $\pm 52\%$ in $^{132}\mathrm{Sn}$) is comparable to the shell-closure jumps themselves, implying that isolating total $D^{\rm QCD}$ from DVCS requires independent constraints on the meson/gluon share (e.g., via $Q^2$ evolution or heavy-quarkonium photoproduction).

---

### 6. Microscopic Finite-$t$ Form Factor $D_{\rm mat}(t)$ and Coherent Nuclear DVCS Distinguishability Bounds

#### 6a. Microscopic RMF $D_{\rm mat}(t)$ vs. Sharp-Edge Liquid Drop and Finite-$t$ Coulomb Crossover
Evaluating $D_{\rm mat}(t) = -\frac{4M}{(\hbar c)^2 q^2}\int d^3r\, j_2(qr)\, s_{\rm QCD}(r)$ and $D_{\rm QED}(t)$ directly from the DD-ME2 Coulomb-ON solutions at the first two diffractive zeros $|t_1|, |t_2|$ of the nuclear charge form factor $F_{\rm ch}(t)/Z$:

| Nucleus | $r_{\rm shear}$ / $r_{D,\rm eff}$ / $R_{1.2}$ (fm) | $|t_1|$ ($\mathrm{GeV}^2$) | $D_{\rm mat}(t_1)$ vs. $D_{\rm LD}(t_1)$ (ratio) | $D_{\rm Coul}(t_1)$ | $|t_2|$ ($\mathrm{GeV}^2$) | $D_{\rm mat}(t_2)/D_{\rm LD}(t_2)$ | $|t_{\rm cross}|$ ($\mathrm{GeV}^2$, % of $|t_1|$) |
|---|---|---:|---|---:|---:|---:|---:|
| $^{40}\mathrm{Ca}$ | $3.83$ / $4.10$ / $4.10$ | $0.05434$ | $-124.1$ vs. $-91.9$ ($1.35\times$) | $+17.5$ | $0.16165$ | $+0.53$ | $0.00420$ ($7.7\%$) |
| $^{132}\mathrm{Sn}$ | $5.11$ / $5.44$ / $6.11$ | $0.02372$ | $-1{,}020.1$ vs. $-547.4$ ($1.86\times$) | $+722.6$ | $0.07274$ | $-0.00$ | $0.01727$ ($72.8\%$) |
| $^{208}\mathrm{Pb}$ | $6.05$ / $6.53$ / $7.11$ | $0.01701$ | $-5{,}772.2$ vs. $-3{,}304.1$ ($1.75\times$) | $+3{,}631.3$ | $0.05105$ | $+0.26$ | $0.01132$ ($66.6\%$) |

Two physical effects absent from the sharp-edge delta-surface model of `2611.36693` emerge:
1. **First-dip enhancement, higher-dip suppression**: Because the microscopic RMF shear density peaks well inside $R_{1.2} = 1.2 A^{1/3}\,\mathrm{fm}$ ($r_{\rm shear} = 6.05\,\mathrm{fm}$, $r_{D,\rm eff} = 6.53\,\mathrm{fm}$ in $^{208}\mathrm{Pb}$), $D_{\rm mat}(t)$ falls more slowly at low $|t|$, giving a **$+75\%$ amplitude enhancement** ($3.05\times$ in $|D|^2$) at $|t_1|$ in $^{208}\mathrm{Pb}$ ($+86\%$ in $^{132}\mathrm{Sn}$). Conversely, finite surface diffuseness exponentially damps $D_{\rm mat}(t)$ at the second dip ($0.26\times$ in $^{208}\mathrm{Pb}$, near zero in $^{132}\mathrm{Sn}$).
2. **Macroscopic Coulomb sign crossover**: In the full QED+QCD gravitational form factor $D_{\rm full}(t) = D_{\rm mat}(t) + D_{\rm Coul}(t)$, the positive $1/\sqrt{-t}$ Coulomb singularity overwhelms $D_{\rm mat}(t)$ across most of the forward coherent peak: $D_{\rm full}(t) > 0$ for all $|t| < |t_{\rm cross}| = 0.01132\,\mathrm{GeV}^2$ in $^{208}\mathrm{Pb}$ ($66.6\%$ of $|t_1|$) and $|t| < 0.01727\,\mathrm{GeV}^2$ in $^{132}\mathrm{Sn}$ ($72.8\%$ of $|t_1|$).

#### 6b. Calibrated Leading-Order Spin-0 Coherent Nuclear DVCS Poisson Fisher Analysis
We implement the full leading-order unpolarized spin-0 coherent nuclear $eA \to e'A'\gamma$ differential cross section (Bethe–Heitler + DVCS + interference) of Kirchner & Müller (`hep-ph/0302007`, Eqs. (251), (489), (510), (534)) integrated over the `2611.36693` kinematic window $2 < Q^2 < 16\,\mathrm{GeV}^2$, $0.05 < y < 0.20$, $E_{e'} > 1\,\mathrm{GeV}$, efficiency $\epsilon = 0.7$, convolved with Gaussian $t$-resolution $\sigma_t$, and marginalized over an 18-parameter flexible Legendre nuisance basis for $\mathrm{Re}\,\mathcal{H}_{\rm bulk}(Q^2,y)$ and $\mathrm{Im}\,\mathcal{H}_{\rm bulk}(Q^2,y)$ via diagonally preconditioned Poisson Fisher-matrix inversion.

**Calibration against `2611.36693` Table I** ($^{208}\mathrm{Pb}$, EIC $5\times 41\,\mathrm{GeV}$, $10\,\mathrm{fb}^{-1}/A$, $\sigma_t = 0.005\,\mathrm{GeV}^2$, 3-moment conformal basis $k=1,3,5$ with $R_{\rm WS}=6.624\,\mathrm{fm}$):
- $\kappa = 0.05$ ($d^{(1)}_{\rm true} = -8.90\times 10^3$): Fisher $\sigma(d^{(1)}_{\rm em}) = 10.81\times 10^3$ (published mock-fit error $+10.85/-12.18 \times 10^3$, matching within $5\%$).
- $\kappa = 0.20$ ($d^{(1)}_{\rm true} = -35.60\times 10^3$): Fisher $\sigma(d^{(1)}_{\rm em}) = 5.93\times 10^3$ (published $+6.76/-5.50 \times 10^3$, matching within $3\%$).

Applying this calibrated Fisher engine to the realistic DD-ME2 Coulomb-ON BCS nuclei ($^{40,48}\mathrm{Ca}$, $^{120,132}\mathrm{Sn}$, $^{196,208}\mathrm{Pb}$) in both the microscopic $n=2$ RMF shape ($D_{\rm mat}(t)$ alone, no uncalculated $k=3,5$ moments) and the 3-moment Guo–Hatta conformal ansatz (rescaled to realistic $\kappa_{\rm eff}$), we obtain the Cramér–Rao lower bounds on statistical uncertainties (upper bounds on experimental distinguishability):

1. **Microscopic RMF vs. Sharp $j_2$ and $|t_{\max}|$ Sensitivity ($^{208}\mathrm{Pb}$, EIC $5\times 41$, $10\,\mathrm{fb}^{-1}/A$)**:
   - Replacing sharp $j_2(qR_{\rm WS})$ by the realistic RMF $D_{\rm mat}(t)$ increases $n=2$ $^{208}\mathrm{Pb}$ dip-filling SNR from $0.49$ ($L_{3\sigma} = 373.9\,\mathrm{fb}^{-1}/A$) to $0.65$ ($L_{3\sigma} = 210.9\,\mathrm{fb}^{-1}/A$), nearly halving the required luminosity.
   - However, in the 3-moment conformal extraction, almost all lever arm separating $k=1$ from $k=3,5$ comes from $|t| > 0.04\,\mathrm{GeV}^2$ (where `2611.36693`'s sharp-edge $j_n$ ansatz stays large while diffuse RMF $D_{\rm mat}(t)$ collapses by $4\times$): restricting $^{208}\mathrm{Pb}$ to $|t| < 0.04\,\mathrm{GeV}^2$ collapses the $d^{(1)}$ SNR from $0.40$ to **$0.019$**.

2. **Multi-Nucleus Scaling Exponent $\beta$ (from $^{40}\mathrm{Ca}, {}^{132}\mathrm{Sn}, {}^{208}\mathrm{Pb}$) and Shell-Closure Jump Bounds**:

| Collider & Resolution | Metric | Pure $n=2$ RMF $D_{\rm mat}(t)$ | 3-Moment GH Conformal (at RMF $\kappa_{\rm eff}$) |
|---|---|---|---|
| **EIC $5\times 41\,\mathrm{GeV}$** ($10\,\mathrm{fb}^{-1}/A$, $\sigma_t=0.005$) | $^{208}\mathrm{Pb}$ SNR ($d^{(1)}$ / tot) | $0.65$ / $0.65$ | $0.40$ / $5.07$ |
| | $\sigma(\beta)$ & sep($7/3$ vs. $1.8$) | $1.633$ ($0.33\sigma$, $L_{3\sigma} = 844\,\mathrm{fb}^{-1}/A$) | $3.274$ ($0.16\sigma$, $L_{3\sigma} = 3{,}391\,\mathrm{fb}^{-1}/A$) |
| | Jumps Ca / Sn / Pb ($z$, $L_{3\sigma}$) | $0.05$ ($32\text{k}$) / $0.12$ ($6.4\text{k}$) / $0.09$ ($10\text{k}$) | $0.02$ ($174\text{k}$) / $0.08$ ($16\text{k}$) / $0.06$ ($24\text{k}$) |
| **EIcC $3.5\times 10.2\,\mathrm{GeV}$** ($50\,\mathrm{fb}^{-1}/A$, $\sigma_t=0.005$) | $^{208}\mathrm{Pb}$ SNR ($d^{(1)}$ / tot) | $1.29$ / $1.29$ | $1.80$ / $18.08$ |
| | $\sigma(\beta)$ & sep($7/3$ vs. $1.8$) | $0.511$ ($1.04\sigma$, $L_{3\sigma} = 413\,\mathrm{fb}^{-1}/A$) | $0.528$ ($1.01\sigma$, $L_{3\sigma} = 442\,\mathrm{fb}^{-1}/A$) |
| | Jumps Ca / Sn / Pb ($z$, $L_{3\sigma}$) | $0.26$ ($6.8\text{k}$) / $0.34$ ($3.8\text{k}$) / $0.19$ ($12\text{k}$) | $0.17$ ($16\text{k}$) / $0.57$ ($1.39\text{k}$) / $0.28$ ($5.7\text{k}$) |
| **EIcC $3.5\times 10.2\,\mathrm{GeV}$** ($50\,\mathrm{fb}^{-1}/A$, $\sigma_t=0.002$) | $^{208}\mathrm{Pb}$ SNR ($d^{(1)}$ / tot) | $1.63$ / $1.63$ | $2.67$ / $20.82$ |
| | $\sigma(\beta)$ & sep($7/3$ vs. $1.8$) | $0.421$ ($1.27\sigma$, $L_{3\sigma} = 281\,\mathrm{fb}^{-1}/A$) | $0.453$ ($1.18\sigma$, $L_{3\sigma} = 325\,\mathrm{fb}^{-1}/A$) |
| | Jumps Ca / Sn / Pb ($z$, $L_{3\sigma}$) | $0.29$ ($5.4\text{k}$) / $0.43$ ($2.5\text{k}$) / $0.24$ ($7.6\text{k}$) | $0.18$ ($14\text{k}$) / $0.71$ ($901$) / $0.42$ ($2.6\text{k}$) |

*(All $L_{3\sigma}$ values are in $\mathrm{fb}^{-1}/A$; because incoherent nuclear breakup backgrounds, NLO QCD corrections, and $f_{q,\rm mes}$ matching systematics are excluded from the Fisher matrix, these $L_{3\sigma}$ values constitute strict lower bounds on the required integrated luminosity.)*

---

## Verification

All analytical identities, published benchmarks, multi-EDF tables, pairing scans, Coulomb theorems, quark-to-QCD matching ratios, finite-$t$ form factors, and coherent DVCS Fisher bounds reported above are reproduced and asserted by the self-contained script [`verify.py`](file:///workspace/submission/PC-002019/verify.py), using only Python 3 standard library, `numpy`, and `scipy` with no network access.

### What `verify.py` Checks
- **Section 1**: Reproduces all six nuclei of `2605.12023` Table 1 at $N_{\rm sh}=12$ ($r_m \le 0.002\,\mathrm{fm}$, $\mathcal{E}/A \le 0.003\,\mathrm{MeV}$), verifies $N_{\rm sh}=36$ continuum convergence ($|D_p - D_s|/|D_s| < 0.10\%$, $^{208}\mathrm{Pb}$ truncation bias $4.94\%$, $^{78}\mathrm{Ni}$ cancellation $D=-6.96$), cross-checks $^{40}\mathrm{Ca}$ and $^{208}\mathrm{Pb}$ via independent RK4 coordinate-space shooting ($<0.05\%$), and reproduces Guzey–Siddikov `hep-ph/0509158` Table 1 (`QHD-I`, $<0.25\%$).
- **Section 2**: Verifies the exact 3D HO orbital shear formula and $U(3)$ major-shell sum rule for all $N_{\rm osc}=0\dots 6$, the analytic intruder coefficients ($0f_{7/2}, 0g_{9/2}, 0h_{11/2}, 0i_{13/2}$), and the exact radial Dirac identity $4\pi r^2(s_a - 3p_a) = \frac{3\kappa_a\hbar c}{r} F_a G_a$ on $^{208}\mathrm{Pb}$ orbitals ($\max\text{ err} = 2.27\times 10^{-13}$).
- **Section 3**: Solves all 6 modern EDFs across 10 doubly magic nuclei with Coulomb OFF and ON, validates $^{40}\mathrm{Ca}$ and $^{208}\mathrm{Pb}$ experimental $B/A$ and $r_{\rm ch}$, verifies all three exact Coulomb theorems on every DD-ME2 magic nucleus (matter von Laue $<0.3\%$, virial $D_p^{\rm QCD}-D_s^{\rm QCD}$ $<1.5\%$, $D_{\rm reg} = D_{\rm fin}$ $<0.5\%$, and $q\to 0$ numerical limit $<0.1\%$), and asserts the universal multi-EDF exponent bands ($\beta_{\rm mes} \in [2.273, 2.298]$, $\beta_{\rm surf} \in [2.017, 2.165]$, $\beta_{D_{\rm reg}} \in [2.594, 2.603]$, $\beta_{\rm tot} \in [2.004, 2.008]$).
- **Section 4**: Solves full Ca ($A=36\text{–}60$), Sn ($A=100\text{–}138$), and Pb ($A=182\text{–}214$) isotopic chains with and without self-consistent BCS pairing across `DD-ME2`, `NL3`, and `FSUGold`, asserting exact pairing collapse $\Delta_n = 0$ at $N=20,28,82,126$, the $N=114$ neutron sub-shell gap ($0.727\,\mathrm{MeV}$), $>40\%$ damping of the $^{196}\mathrm{Pb}$ dip, and $>33\%$ survival of the magic $^{40}\mathrm{Ca}\to{}^{48}\mathrm{Ca}$ and $^{120}\mathrm{Sn}\to{}^{132}\mathrm{Sn}$ drops.
- **Section 5**: Verifies $SU(3)_f$ LO spin-2 evolution to the exact asymptotic limit $\frac{2}{25} D^{\rm QCD}$ ($<10^{-10}$), computes $D_{\rm em}(2\,\mathrm{GeV})$, $\kappa_{\rm eff}$, and $f_{q,\rm mes}\in[0.45,0.65]$ bands across all key nuclei, and asserts neutron-intruder charge-weight damping in Ca ($39.6\% \to 18.1\%$) and Sn ($46.2\% \to 32.3\%$).
- **Section 6**: Verifies microscopic RMF $D_{\rm mat}(t)$ vs. sharp-edge $D_{\rm LD}(t)$ ratios at $|t_1|$ and $|t_2|$, the Coulomb crossover $|t_{\rm cross}|$, calibration of the Kirchner–Müller spin-0 DVCS Poisson Fisher engine to `2611.36693` Table I ($\kappa=0.05, 0.20$), RMF vs. sharp $j_2$ enhancement, $|t|<0.04\,\mathrm{GeV}^2$ collapse, and full EIC ($5\times 41$) and EIcC ($3.5\times 10.213$, $\sigma_t = 0.005$ and $0.002\,\mathrm{GeV}^2$) distinguishability tables.

### Actual Verbatim Execution Output (Key Excerpts)
Command: `python3 -u /workspace/submission/PC-002019/verify.py` — **exit code `0`, total runtime `153.1 s`**:
```text
[SECTION 1] BENCHMARK REPRODUCTION (2605.12023 Tab 1, QHD-I GS06 Tab 1, RK4 check)
  1A. DD-ME2 Coulomb OFF: Nsh=12 (DIRHBS default) vs 2605.12023 Tab 1 vs Continuum Nsh=36:
    208Pb: Pub(D=-25374.21, E/A=-11.912, rm=5.459) | N12(Dp=-25461.03, Ds=-24534.70, E/A=-11.913, rm=5.459) | N36(Dp=-24166.25, Ds=-24179.28, |Dp-Ds|=0.054%)
    -> Confirmed 2605.12023 N_F=12 truncation bias on 208Pb: 4.94% (-25374 vs -24179.3)
     78Ni (Coulomb OFF): N12(Dp=   81.0, Ds=  -88.0) | N36(Dp=  -6.94, Ds=  -6.96, D_mes=-4970.0, D_nuc=+4963.1)
  1B. Independent Coordinate-Space RK4 Shooting Cross-Check (40Ca, 208Pb):
     40Ca: max|eps_RK4-eps_SHO|=1.16e-03 MeV | Ds_SHO36=  -931.17 vs Ds_RK4=  -931.17 (0.0004%)
    208Pb: max|eps_RK4-eps_SHO|=1.25e-03 MeV | Ds_SHO36=-24179.28 vs Ds_RK4=-24179.33 (0.0002%)
  1C. Walecka QHD-I vs Guzey & Siddikov (hep-ph/0509158 Tab 1, d_A = 5/4 D):
     16O: d_A=  -143.8 (GS06:   -143.8, err=0.01%) | d_mes=   -189.1 (GS06:    -189.0)
    40Ca: d_A= -1525.7 (GS06:  -1525.0, err=0.05%) | d_mes=  -1622.7 (GS06:   -1622.5)
    90Zr: d_A= -8266.8 (GS06:  -8258.0, err=0.11%) | d_mes= -11274.2 (GS06:  -11270.2)

[SECTION 2] EXACT 3D HARMONIC-OSCILLATOR ORBITAL SHEAR LAW & U(3) SHELL SUM RULE
  Verified M* S^HO_{nr,l,j} = N(N+3)/2 - l(l+1) - (5/2)<L.S> and sum_{N_osc} (2j+1) S^HO == 0 for N_osc=0..6!
  Verified exact radial Dirac identity 4*pi*r^2*(s_a - 3*p_a) = 3*kappa*hbar*c*F_a*G_a/r (max err = 2.27e-13)

[SECTION 3] 6 MODERN EDFS ACROSS 10 MAGIC NUCLEI, COULOMB THEOREMS, & SCALING EXPONENTS
    208Pb: D_noC= -24217.3 | Ds_QCD= -26197.6(  +8.2%) | Dp_QCD= -55494.3(+129.2%) | D_reg= -104322.1(+330.8%) | D_fin(q->0)= -104256.3 | c_bar0=1.424e-03 sqrt<r2>_cbar=4.619fm
     DD-ME2: D_mes=-0.228*A^2.297 | beta_HO4=2.141 | beta_Tab1(off)=2.020 | beta_Tab1(on)=2.071 | beta_Dreg=2.603
    FSUGold: D_mes=-0.255*A^2.273 | beta_HO4=2.156 | beta_Tab1(off)=2.053 | beta_Tab1(on)=2.116 | beta_Dreg=2.596
  3C. Total QCD D_surf + A^2 D_N(0) (DD-ME2, D_N=-4.0): beta_tot=2.004, 208Pb surf frac=12.3%

[SECTION 4] SELF-CONSISTENT BCS PAIRING IMPACT (G_n = 18/A, pair_window = 12 MeV)
   DD-ME2: Ca(40->48)=-40.2% (Ca40=-931.1, Ca48=-557.0) | Sn(120->132): noP=-55.4%(-9615.1), BCS=-48.1%(-8253.5->132:-4287.5) | Pb(196 vs 208): noP=-57.6%(-10271.3), BCS=-30.0%(-16977.2->208:-24237.7, Dn_196=0.84)
  DD-ME2 208Pb neutron sub-shell gap at N=114: 0.727 MeV (vs Delta_n(196Pb)=0.836 MeV)

[SECTION 5] QUARK-TO-TOTAL QCD MATCHING (mu_0=2 GeV -> inf) & ISOSPIN SUPPRESSION
  208Pb: D_QCD= -26197.6 | D_em(2G)= -4222.7 (R=0.1612, band=[-2763.0,-5195.8]) | D_em(inf)= -2095.8 | kap_eff=0.0297
  FSUGold 208Pb: D_QCD=-30540.5, D_em(2G)=-4878.3, kap_eff=0.0343
  -> Neutron-intruder charge-weight damping: 40->48Ca drop 39.6% (QCD) -> 18.1% (D_em); 120->132Sn drop 46.2% (QCD) -> 32.3% (D_em)

[SECTION 6] FINITE-t D(t) STRUCTURE, COULOMB CROSSOVER, & COHERENT DVCS BOUNDS
    208Pb: r_shear=6.05fm, r_Deff=6.53fm (R_1.2=7.11fm) | |t_1|=0.01701 GeV^2: D_mat= -5772.2 vs D_LD= -3304.1 (ratio=1.75), D_coul=+3631.3 | |t_2|=0.05105: ratio=+0.26 | |t_cross|=0.01132 GeV^2 (66.6% of |t_1|)
    kappa=0.05: d1_true=  -8.90e3 | Fisher sig(d1)=10.81e3 (2611.36693 Tab I: 9.5..12.5e3) | SNR_prof= 8.01
    kappa=0.20: d1_true= -35.60e3 | Fisher sig(d1)= 5.93e3 (2611.36693 Tab I: 5.0..7.0e3) | SNR_prof=30.06
    208Pb EIC (10 fb^-1/A): RMF n=2 SNR=0.65 (L_3s=210.9) vs Sharp j2 SNR=0.49 (L_3s=373.9) | GH 3-mom |t|<0.04 d1_SNR=0.019
    --- EIC 5x41 (10 fb^-1/A, sig_t=0.005) ---
      Scaling beta (n=2 RMF ): sig(beta)=1.633 | sep(7/3 vs 1.8)=0.33s (L_3s=  843.8 fb^-1/A)
      Scaling beta (GH 3-mom): sig(beta)=3.274 | sep(7/3 vs 1.8)=0.16s (L_3s= 3390.9 fb^-1/A)
    --- EIcC 3.5x10.2 (50 fb^-1/A, sig_t=0.005) ---
      Jump 120Sn-132Sn: z_n2=0.34 (L_3s=   3782) | z_3m=0.57 (L_3s=   1391 fb^-1/A)
      Scaling beta (n=2 RMF ): sig(beta)=0.511 | sep(7/3 vs 1.8)=1.04s (L_3s=  412.7 fb^-1/A)
      Scaling beta (GH 3-mom): sig(beta)=0.528 | sep(7/3 vs 1.8)=1.01s (L_3s=  441.7 fb^-1/A)
    --- EIcC 3.5x10.2 (50 fb^-1/A, sig_t=0.002) ---
      Jump 120Sn-132Sn: z_n2=0.43 (L_3s=   2472) | z_3m=0.71 (L_3s=    901 fb^-1/A)
      Scaling beta (n=2 RMF ): sig(beta)=0.421 | sep(7/3 vs 1.8)=1.27s (L_3s=  280.9 fb^-1/A)
      Scaling beta (GH 3-mom): sig(beta)=0.453 | sep(7/3 vs 1.8)=1.18s (L_3s=  324.8 fb^-1/A)

================================================================================
ALL ASSERTIONS PASSED! Total runtime: 153.1 s
================================================================================
```

---

## Sources

All sources below were downloaded, opened, and inspected directly during this investigation:

1. **M. V. Polyakov**, *Generalized parton distributions and strong forces inside nucleons and nuclei*, *Phys. Lett. B* **555**, 57 (2003), DOI: `10.1016/S0370-2693(03)00036-4`, `arXiv:hep-ph/0210165`, <https://arxiv.org/abs/hep-ph/0210165>.
2. **S. Liuti and S. K. Taneja**, *Nuclear medium modifications of hadrons from generalized parton distributions*, *Phys. Rev. C* **72**, 034902 (2005), DOI: `10.1103/PhysRevC.72.034902`, `arXiv:hep-ph/0504027`, <https://arxiv.org/abs/hep-ph/0504027>.
3. **V. Guzey and M. Siddikov**, *On the $A$-dependence of nuclear generalized parton distributions*, *J. Phys. G* **32**, 251 (2006), DOI: `10.1088/0954-3899/32/3/002`, `arXiv:hep-ph/0509158`, <https://arxiv.org/abs/hep-ph/0509158>.
4. **M. Varma and P. Schweitzer**, *Effects of long-range forces on the $D$-term and the energy-momentum structure*, *Phys. Rev. D* **102**, 014047 (2020), DOI: `10.1103/PhysRevD.102.014047`, `arXiv:2006.06602`, <https://arxiv.org/abs/2006.06602>.
5. **V. D. Burkert, L. Elouadrhiri, F. X. Girod, C. Lorcé, P. Schweitzer, and P. E. Shanahan**, *Colloquium: Gravitational form factors of the proton*, *Rev. Mod. Phys.* **95**, 041002 (2023), DOI: `10.1103/RevModPhys.95.041002`, `arXiv:2303.08347`, <https://arxiv.org/abs/2303.08347>.
6. **A. García Martín-Caro, M. Huidobro, and Y. Hatta**, *Gravitational form factors of nuclei in the Skyrme model*, *Phys. Rev. D* **108**, 034014 (2023), DOI: `10.1103/PhysRevD.108.034014`, `arXiv:2304.05994`, <https://arxiv.org/abs/2304.05994>.
7. **A. García Martín-Caro, M. Huidobro, and Y. Hatta**, *Nuclear mass radius and pressure in the Skyrme model*, *Phys. Rev. D* **109**, 074036 (2024), DOI: `10.1103/PhysRevD.109.074036`, `arXiv:2312.12984`, <https://arxiv.org/abs/2312.12984>.
8. **G. Gardella, M. Varma, and P. Schweitzer**, *The energy-momentum tensor in a classical model of the electron*, `arXiv:2603.22223` (2026), <https://arxiv.org/abs/2603.22223>.
9. **Y. Hatta, T. Oishi, and M. Oka**, *Mass radius and D-term of atomic nuclei in relativistic mean field theory*, *Phys. Rev. C* **114**, 024343 (2026), `arXiv:2605.12023`, <https://arxiv.org/abs/2605.12023>.
10. **Y. Guo and Y. Hatta**, *Probing nuclear D-term in deeply virtual Compton scattering*, `arXiv:2611.36693` (2026), <https://arxiv.org/abs/2611.36693>.
11. **T. Nikšić, N. Paar, D. Vretenar, and P. Ring**, *DIRHB — a relativistic self-consistent mean-field framework for atomic nuclei*, *Comput. Phys. Commun.* **185**, 1808 (2014), DOI: `10.1016/j.cpc.2014.02.027`, `arXiv:1403.4039`, <https://arxiv.org/abs/1403.4039>.
12. **G. A. Lalazissis, J. König, and P. Ring**, *A new parameterization for the Lagrangian density of relativistic mean field theory* (`NL3`), *Phys. Rev. C* **55**, 540 (1997), DOI: `10.1103/PhysRevC.55.540`, `arXiv:nucl-th/9607039`, <https://arxiv.org/abs/nucl-th/9607039>.
13. **T. Nikšić, D. Vretenar, P. Finelli, and P. Ring**, *Relativistic Hartree–Bogoliubov model with density-dependent meson-nucleon couplings* (`DD-ME1`, `TW99`), *Phys. Rev. C* **66**, 024306 (2002), DOI: `10.1103/PhysRevC.66.024306`, `arXiv:nucl-th/0205009`, <https://arxiv.org/abs/nucl-th/0205009>.
14. **B. G. Todd-Rutel and J. Piekarewicz**, *Neutron-rich nuclei in heaven and earth* (`FSUGold`), *Phys. Rev. Lett.* **95**, 122501 (2005), DOI: `10.1103/PhysRevLett.95.122501`, `arXiv:nucl-th/0504034`, <https://arxiv.org/abs/nucl-th/0504034>.
15. **J. Piekarewicz**, *Validating relativistic models of nuclear structure against giant monopole resonances*, *Phys. Rev. C* **76**, 064310 (2007), DOI: `10.1103/PhysRevC.76.064310`, `arXiv:0709.2699`, <https://arxiv.org/abs/0709.2699>.
16. **G. A. Lalazissis, S. Karatzikos, R. Fossion, D. Pena Arteaga, A. V. Afanasjev, and P. Ring**, *The effective force NL3 revisited* (`NL3*`), *Phys. Lett. B* **671**, 36 (2009), DOI: `10.1016/j.physletb.2008.11.070`, `arXiv:0909.1432`, <https://arxiv.org/abs/0909.1432>.
17. **A. Kirchner and D. Müller**, *Deeply virtual Compton scattering off nuclei*, *Eur. Phys. J. C* **32**, 347 (2003), DOI: `10.1140/epjc/s2003-01415-x`, `arXiv:hep-ph/0302007`, <https://arxiv.org/abs/hep-ph/0302007>.
18. **A. V. Belitsky and D. Müller**, *Twist-three effects in two-photon processes*, *Nucl. Phys. B* **589**, 611 (2000), DOI: `10.1016/S0550-3213(00)00542-3`, `arXiv:hep-ph/0007031`, <https://arxiv.org/abs/hep-ph/0007031>.
19. **OpenRSI Physics Commons GitHub Repository**, Issue #8288 (challenge upholding `2304.05994` baryon-number list; 0 prior solution submissions for PC-2019 / PC-002019), <https://github.com/OpenRSI-Foundation/physics-commons/issues/8288>.

---

## Comparison with known results

### Earlier Physics Commons Submissions
A search of `OpenRSI-Foundation/physics-commons` for both `"PC-2019"` and `"PC-002019"` confirms **zero prior solution submissions** (the sole issue, [#8288](https://github.com/OpenRSI-Foundation/physics-commons/issues/8288), is a closed metadata challenge correcting the `2304.05994` baryon-number list).

### Comparison with Published Literature

| Study / Framework | Scaling $|D| \propto A^\beta$ | Shell / Pairing Effects | Coulomb Treatment | Quark Matching & DVCS Bounds |
|---|---|---|---|---|
| **Polyakov (2003)** (`hep-ph/0210165`, liquid drop) | $\beta = 7/3 = 2.333$ ($D \approx -0.16 A^{7/3}(1+3.8/A^{2/3})$) | None | Omitted | Qualitative $A_C$ proposal (later shown swamped by sea quarks in `2611.36693`) |
| **Liuti & Taneja (2005)** (`hep-ph/0504027`, spectral fn.) | $\beta \approx 1.0$ ($d_1^A \propto A(1+\mathcal{O}(\ln A))$) | None | Omitted | Impulse approximation only; omits $A$ normalization & meson shear |
| **Guzey & Siddikov (2006)** (`hep-ph/0509158`, `QHD-I`) | $\beta = 2.26$ ($D_{\rm surf} \approx -0.246 A^{2.26}$; 5 nuclei) | None (no chains, no $\rho$, no pairing) | Omitted | Convolution split $D = D_{\rm surf} + D_{\rm bulk}$, no $Q^2$ matching or EIC/EIcC Fisher bounds |
| **García Martín-Caro et al. (2023/24)** (`2304.05994`, `2312.12984`, Skyrme) | $\beta \approx 1.7\text{–}1.8$ (`2304.05994`), $1.92$ (`2312.12984`; $B \le 32\text{–}108$) | Soliton symmetry only, no nuclear magic shells | Omitted | None |
| **Varma & Schweitzer (2020)** (`2006.06602`, QED EMT) | Proton / $Z=1$ minimal $D_{\rm reg}$ | N/A | Proposes $D_{\rm reg}$ cancelling $1/r^4$ QED tail | Not evaluated for heavy nuclei ($Z \gg 1$) where $-\alpha_{\rm em} Z^2 A^{4/3}$ dominates |
| **Hatta, Oishi & Oka (2026)** (`2605.12023`, `DD-ME2` RMF) | Single EDF (`DD-ME2`), $N_{\rm sh}=12$ ($4.94\%$ bias on $^{208}\mathrm{Pb}$); no fitted $\beta$ | Discovered Ca/Ni/Zr/Sn/Pb zigzag; **no microscopic explanation**; **pairing OFF** | **Coulomb OFF everywhere** (explicitly left open) | No finite-$t$ $D(t)$, no quark matching |
| **Guo & Hatta (2026)** (`2611.36693`, coherent DVCS) | Assumes $\beta = 7/3$, sharp-edge $\delta(r-R_A)$, $\kappa = 0.05, 0.20$ on $^{208}\mathrm{Pb}$ only | Not studied | Not included | EIC $5\times 41$ $^{208}\mathrm{Pb}$ mock fit only; no Ca/Sn/Pb $\beta$ or shell-jump bounds |
| **This work** | **Proved**: $U(3)$ HO shell sum rule explains why $\beta_{\rm mes} = 2.273\text{–}2.298$ drops to **$\beta_{\rm surf} = 2.017\text{–}2.165$** across **6 modern EDFs** and **$\beta_{\rm tot} = 2.004\text{–}2.008$** (with $A^2 D_N$) | **Proved** HO/intruder magic-number selection rule; **BCS pairing dichotomy** across 3 EDFs (sub-magic $N=114$ halved; magic $N=20,28,82,126$ protected); eliminated $N_{\rm sh}=12$ bias | **Proved** $\bar{c}_{\rm QCD}(0)$, virial $D_p^{\rm QCD}-D_s^{\rm QCD}$, and $D_{\rm reg} \equiv D_{\rm fin}$ ($+331\%$ in $^{208}\mathrm{Pb}$, $\beta_{D_{\rm reg}}=2.60$); established $D_s^{\rm QCD}$ ($+8.2\%$) as physical DVCS target + $|t_{\rm cross}|$ | LO $SU(3)_f$ evolution + hadronic matching ($\kappa_{\rm eff} = 0.030\text{–}0.034 < 0.05$), neutron-intruder charge damping, microscopic $D_{\rm mat}(t)$ ($1.75\times$ at $|t_1|$), and calibrated EIC/EIcC Fisher bounds for $\beta$ and shell jumps |

### Precisely What Is New
1. **Continuum audit of `2605.12023`**: Identified and removed the $N_F=12$ basis-truncation error ($4.94\%$ on $^{208}\mathrm{Pb}$; $D=-6.96$ vs. $\approx -90$ in $^{78}\mathrm{Ni}$), verified independently via RK4 coordinate-space shooting to $0.0002\%$.
2. **Exact microscopic shell theory**: Proved the radial Dirac shear-pressure identity, the 3D HO orbital shear law, and the $U(3)$ major-shell sum rule, explaining both the exact alternation of magic/sub-magic extrema and why nuclear shell structure lowers $\beta_{\rm surf}$ below the liquid-drop value $7/3$ despite the meson shear obeying $\beta_{\rm mes} \approx 2.29$.
3. **Six-EDF universality & pairing dichotomy**: Established the tight EDF-independent bands $\beta_{\rm surf} \in [2.017, 2.165]$ and $\beta_{\rm tot} \in [2.004, 2.008]$ across 6 relativistic EDFs, and proved via self-consistent BCS calculations across Ca, Sn, and Pb (3 EDFs) that pairing halves small-gap sub-shell dips ($N=114$) while leaving true magic shell closures intact.
4. **Exact Coulomb renormalization theorems & heavy-nucleus breakdown of $D_{\rm reg}$**: Proved $D_{\rm reg} \equiv D_{\rm fin} = D_s^{\rm QCD} - \frac{4M\alpha_{\rm em}}{15\hbar c} I_Q$ and demonstrated that $D_{\rm reg}$ and $D_p^{\rm QCD}$ suffer $+331\%$ and $+129\%$ spurious $A^{10/3}$ Coulomb contamination in $^{208}\mathrm{Pb}$, establishing $D_s^{\rm QCD}(t)$ on Coulomb-ON states as the unique physical observable for twist-2 hard exclusive comparisons.
5. **Microscopic finite-$t$ DVCS matching & quantitative distinguishability bounds**: Computed the first realistic RMF $D_{\rm mat}(t)$ form factors, uncovered the neutron-intruder charge-weight suppression of DVCS shell drops ($39.6\% \to 18.1\%$ in Ca; $46.2\% \to 32.3\%$ in Sn) and the $f_{q,\rm mes}$ matching systematic ($\pm 29\%\text{–}52\%$), showed realistic $^{208}\mathrm{Pb}$ lies at $\kappa_{\rm eff} = 0.030\text{–}0.034$ (below `2611.36693`'s $\kappa=0.05$), and derived the first quantitative EIC and EIcC statistical distinguishability bounds for $\beta = 7/3$ vs. $1.8$ and isotopic shell-closure jumps.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-147 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
