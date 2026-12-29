# PC-3353: Which microscopic scales govern a mobile Bose polaron at unitarity?

# PC-003353: Microscopic Scales Governing a Mobile Bose Polaron at Unitarity

## Result

For a single mobile impurity of mass $m_I$ immersed in a dilute, weakly repulsive three-dimensional Bose–Einstein condensate (boson mass $m_B$, density $n_0$, scattering length $a_{BB} > 0$, healing length $\xi = (8\pi n_0 a_{BB})^{-1/2}$, $n_0 a_{BB}^3 \ll 1$) at $T=0$ tuned to impurity–boson unitarity ($1/a_{IB} = 0$), fixing $(n_0, \eta \equiv m_I/m_B)$ **does not** yield a single universal scaling form across microscopic interactions. Instead, the energy $E$ and quasiparticle residue $Z$ partition into **six distinct parametric regimes** controlled by the dimensionless hierarchy among $a_{BB}$, the ground-state Efimov three-body wavevector $\kappa_* = \sqrt{2 m_r |E_{3B}^{(0)}|}$ (or $a_-$), the two-body effective range $r_e = r_e^{\rm open} - 2R^*$, the Feshbach resonance range $R^* > 0$, the local Gross–Pitaevskii nonlinear range $R_{\rm GPE} = 4\pi / \int d^3r\,|\psi_0(r)|^4$, and higher-body short-distance scales:

| Regime | Quantitative Parameter Domain | Minimal Parameters for $E$ (at fixed $n_0, \eta$) | Minimal Parameters for $Z$ & Quasiparticle Existence |
|---|---|---|---|
| **I. Asymptotic Efimov-Universal Window** | $k_n |r_e| \ll 1$, $k_n R^* \ll 1$, $\kappa_* |r_e| \ll 1$ ($\eta \gtrsim 1$ and $r_e \le 0$ or $f_{\rm ch} \gtrsim 0.5$), $R_{\rm GPE}/a_{BB} \lesssim \frac{16}{27}\frac{\eta}{1+\eta}$ | $(a_{BB}, \kappa_*)$ [or $(a_{BB}, a_-)$] | $(a_{BB}, \kappa_*)$; $Z \simeq Z_{\rm UV}\exp(-\Delta N_{\rm soft})$ is strictly nonzero for any $a_{BB} > 0$ but exponentially small ($\Delta N_{\rm soft} \gg 1$) at small $n_0 a_{BB}^3$ |
| **II. Finite-Range / Positive-$r_e$ & Light-Impurity Breakdown** | $\kappa_* r_e \gtrsim 0.02$ (broad single-channel $r_e > 0$ already at $\eta = 1$!) or $k_n |r_e| \gtrsim 0.05$ or light impurity $\eta \lesssim 0.5$ | $(a_{BB}, \kappa_*, r_e)$ plus 4-body/shape scale when $\kappa_* r_e \gtrsim 0.1$ or $\eta \lesssim 0.3$ | $(a_{BB}, \kappa_*, r_e, \text{UV shape})$; linear shift $\delta E/|E_0| \simeq -0.199(k_n r_e)$ and $\delta Z/Z_0 \simeq +0.099(k_n r_e)$ at $1$-ex level |
| **IIIa. Narrow Feshbach Resonance ($\mu \ll \Omega_0$)** | $1 \ll n_0^{1/3} R^* \ll (n_0^{1/3} a_{BB})^{-2}$, where $\Omega_0 = \frac{1}{m_r}\sqrt{\pi n_0 / R^*}$, $\mu = \frac{4\pi a_{BB} n_0}{m_B}$ | $R^*$ alone through $O((n_0 R^{*3})^{-1/4})$: $E = -\frac{1}{m_r}\sqrt{\frac{\pi n_0}{R^*}} + \frac{c_2(\eta)}{m_r}\left(\frac{\pi n_0}{64 R^{*5}}\right)^{1/4}$ | $(R^*, a_{BB})$ via $Z \simeq \frac{1}{2}\exp\!\big[-c_{\rm IR}(\eta)\frac{\xi}{R^*}\big]$; sharp quasiparticle ($Z \approx \frac{1}{2}$) for $\xi/R^* \ll c_{\rm IR}(\eta)^{-1}$, exponential IR suppression for $\xi/R^* \gg c_{\rm IR}(\eta)^{-1}$ |
| **IIIb. Ultra-Narrow Resonance ($\Omega_0 \ll \mu$)** | $n_0^{1/3} R^* \gg (n_0^{1/3} a_{BB})^{-2}$ | $R^*$ (leading $-\Omega_0$) plus $(R^*, a_{BB})$ at $O(\sqrt{a_{BB}/R^*})$ | $(R^*, a_{BB})$ via $Z = \frac{1}{2} + c_{\rm med}(\eta)\sqrt{\frac{a_{BB}}{R^*}}$ (strictly sharp quasiparticle, $Z > \frac{1}{2}$) |
| **IV. Single-Channel Quantum Blockade** | $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$, $\eta \gg 1$ (no shallow Efimov trimer) | $a_{BB}$ (and $r_{BB}$ via effective blockade scale $a^* \sim 10$–$20\,a_{BB}$) | $(a_{BB}, a^*)$; $Z \simeq Z_{\rm UV}\exp(-\Delta N_{\rm soft})$ |
| **V. Local Macroscopic Mean-Field (LLP-GPE)** | $\frac{16}{27}\frac{\eta}{1+\eta} \ll \frac{R_{\rm GPE}}{a_{BB}}$ and $a_{BB}(n_0 a_{BB}^3)^{1/4} \ll R_{\rm GPE} \ll \bar{\xi}$ (heavy/moderate $\eta$, weak Efimov clustering) | $(a_{BB}, R_{\rm GPE})$ — **not** $r_e$ and **not** $\kappa_*$! ($E \simeq -\frac{3(\pi n_0)^{2/3}}{2 m_r}\big(\frac{1+\eta}{\eta}\big)^{1/3}\big(\frac{R_{\rm GPE}}{a_{BB}}\big)^{1/3}$) | $(a_{BB}, R_{\rm GPE})$; exponentially small $Z = \exp(-\Delta N_{\rm soft})$ with $\Delta N_{\rm soft} \propto (R_{\rm GPE}/a_{BB})^{2/3}(n_0 a_{BB}^3)^{-1/6}$ |
| **VI. Long-Range / LDA & Many-Body Cluster Regime** | $R_{\rm GPE} \gtrsim \bar{\xi}$ (LDA) **or** light-impurity polaronic collapse ($\eta \ll 1$, small $a_{BB}/L_U$) | Full potential shape $V_{IB}(r)$ (LDA) or both $(V_{IB}, V_{BB}, r_{BB})$ (cluster collapse) | Quasiparticle picture breaks down into macroscopic cloud ($Z \ll 1$) or deeply bound many-boson cluster |

Six concrete quantitative results support and sharpen this classification (all reproduced by `verify.py` in 41.6 s):

1. **Positive effective range ($r_e > 0$) breaks equal-mass few- and many-body Efimov universality 20$\times$ earlier than two-channel $r_e < 0$ models.** Solving the three-body Skorniakov–Ter-Martirosyan (STM) and four-body Faddeev-type integral equations across six microscopically distinct unitary models—two-channel Feshbach (**A**, $r_e = -2R^* < 0$), zero-range with sharp 3B/4B UV cutoff (**B**, $r_e = R^* = 0$), single-channel Yamaguchi and Gaussian separable potentials (**C1**, **C2**, $r_e > 0$), and hybrid two-channel separable potentials tuned to $r_e = 0$ (**D1**, **D2**, $r_e = 0, R^* > 0$)—we find that at $\eta = 1$, $|a_-|/|r_e|$ drops from $2466.9$ (**A**) to $125.5$ (**C1**) and $123.4$ (**C2**), and at $\eta = 2.5$ from $3.585\times 10^6$ to $5163$ / $4959$ (700$\times$ smaller). Directly refuting the equal-mass model independence of $E_{4B}^{(0)}/E_{3B}^{(0)} \approx 9.4$ conjectured in Yoshida et al. (PRX 2018), models **C1** and **C2** yield $E_{4B}^{(0)}/E_{3B}^{(0)} = 11.78$ at $\eta = 1$ (**$+24.9\%$** above **B**'s $9.435$), rising to **$+38.7\%$** at $\eta = 40/87$ ($^{40}$K–$^{87}$Rb) and **$+59.8\%$** at $\eta = 6/133$ ($^6$Li–$^{133}$Cs). In the 3-excitation many-body polaron at matched $\kappa_* = 1$, this positive-$r_e$ tetramer enhancement persists directly at finite density: at $\eta = 1, k_n/\kappa_* = 2.0$ ($k_n r_e = +0.052 \ll 1$), **A**, **B**, and **D1** agree within $0.5\%$ while **C1** and **C2** are **$20.0\%$ deeper** (and **$33.0\%$ deeper** at $\eta = 40/87, k_n/\kappa_* = 1.5$). A continuous Feshbach-width sweep in $f_{\rm ch} = 2R^*/r_e^{\rm open} = 0.6855/s_{\rm res}$ shows that even modest closed-channel admixture $f_{\rm ch} = 0.25$ ($s_{\rm res} = 2.74$) reduces $\kappa_* r_e$ by $4\times$ and drops $E_{4B}/E_{3B}$ from $11.78$ to $9.91$ at $\eta = 1$.
2. **Controlled isolation of resonance channel structure ($R^*$) at matched $(\kappa_*, r_e = 0)$ and linear cancellation theorem.** Every two-channel state obeys the rigorous identity $P_{\rm closed} = \frac{R^*}{4\pi} C_{\rm Tan}$ and residue bound $Z \le 1 - \frac{R^*}{4\pi} C_{\rm Tan}$. Yet comparing **B** ($R^*=0, r_e=0$) with **D1**/**D2** ($R^*>0, r_e=0$) proves that linear $O(k_n R^*)$ corrections in $E$ and $Z$ cancel identically between open-channel UV suppression ($-r_e^{\rm open}$) and closed-channel dimer weight ($+2R^*$), leaving channel structure to enter independently of both $\kappa_*$ and $r_e$ at **$O((k_n R^*)^2)$** (and $O((\kappa_* R^*)^2)$ in 4-body binding). At $\eta = 6/133$, pure channel structure shifts $E_{4B}/E_{3B}$ by **$+10.2\%$** at $r_e=0$ and shifts the 2-excitation polaron energy by $+4.2\%$ ($k_n R^* = 0.185$) to **$+40.1\%$** ($k_n R^* = 3.70$) while **D1** and **D2** remain within $\sim 1\%$ of each other; even at $\eta = 1$ in 3-excitation at $n^{1/3}|a_-| = 500$, **D1** splits from **B** by **$+5.56\%$** purely due to $R^*$-blockade at $r_e = 0$.
3. **Closed-form arbitrary-$\eta$ narrow-resonance theory resolving both finite-$a_{BB}$ sub-regimes (IIIa and IIIb) and correcting a UV derivative omission in Yoshida et al. (2018).** For $n_0^{1/3} R^* \gg 1$, the energy is $E = -\frac{1}{m_r}\sqrt{\frac{\pi n_0}{R^*}} + \frac{1}{m_r}\sqrt{\frac{\gamma(\eta)}{1+\gamma(\eta)}}\big(\frac{\pi n_0}{64 R^{*5}}\big)^{1/4}$ with $\gamma(\eta) = \frac{\eta(2+\eta)}{(1+\eta)^2}$. For the residue at finite $a_{BB} > 0$, we resolve Yoshida et al.'s open footnote 6 into two distinct regimes:
   - *Sub-regime IIIa ($\mu \ll \Omega_0$):* Gapless 1-loop self-energy yields $Z_{\rm SC}^{-1} = 2 - \frac{\gamma^2+5}{(1+\gamma)^2}\sqrt{\frac{\gamma}{1+\gamma}}(64\pi n_0 R^{*3})^{-1/4} + 2 c_{\rm IR}(\eta)\frac{\xi}{R^*}$, where $c_{\rm IR}(\eta) = \frac{1}{2\pi}\big(\frac{1+\eta}{\eta}\big)^2 I\!\big(\frac{1+2\eta}{2\eta(1+\eta)}\big)$ and $I(\alpha)$ is evaluated in closed form; at $\eta = 1$ the UV coefficient is $\frac{89}{49}\sqrt{\frac{3}{7}} = 1.1891$ rather than $2\sqrt{\frac{3}{7}} = 1.3093$ in Yoshida et al. All-phonon exponentiation gives $Z \simeq \frac{1}{2}\exp\!\big(-c_{\rm IR}(\eta)\frac{\xi}{R^*}\big)$, showing that $Z > 0$ is strictly IR-finite for every $a_{BB} > 0$ (true orthogonality catastrophe $Z=0$ occurs only at $a_{BB} \to 0$). We further prove that any finite-$N$ truncated-basis ansatz introduces an artificial truncation gap $\Delta_{\rm trunc}^{(2)} \propto (n_0 R^{*-5})^{1/4}$ that masks the $\xi/R^*$ divergence as a spurious $(n_0 R^{*3})^{-1/8}$ term.
   - *Sub-regime IIIb ($\Omega_0 \ll \mu$):* Including both normal ($u_k^2$) and anomalous ($v_k^2$) Bogoliubov self-energies yields $Z = \frac{1}{2} + c_{\rm med}(\eta)\sqrt{\frac{a_{BB}}{R^*}}$ with closed-form integral $c_{\rm med}(\eta) = J_{\rm tot}(\eta)/(\pi m_r \sqrt{2})$ (e.g. $c_{\rm med}(1) = 0.218424$, $c_{\rm med}(\infty) = 0.3125$, $c_{\rm med}(6/133) = 0.490662$), matching the numerical 2-excitation solver to $<0.3\%$ across $\eta \in [6/133, 20]$.
4. **Universal IR soft-phonon residue law unifying weak coupling, narrow resonances, broad resonances, and nonlinear GPE.** Coupling the long-wavelength Bogoliubov density modes ($k \lesssim \xi^{-1}$) via the thermodynamic vertex $\Delta N = -\partial E/\partial\mu$ gives $\Delta N_{\rm soft} = \frac{4}{\pi}\frac{a_{BB}}{\xi}(\Delta N)^2 I(m_B/m^*)$ and $Z \simeq Z_{\rm UV}\exp(-\Delta N_{\rm soft})$. This single formula: (i) reproduces weak-coupling perturbation theory $Z = 1 - C(\eta)a^2/(a_{BB}\xi)$ to machine precision across all $\eta$; (ii) recovers Sub-regime IIIa's $c_{\rm IR}(\eta)\xi/R^*$ identically; (iii) proves that quantum Bogoliubov dressing exceeds classical GPE's $-\ln Z_{\rm GPE}$ by the exact factor $4/\pi$ at $\eta \to \infty$ (both in weak coupling and at nonlinear unitarity), while at $\eta \to 0$ Bogoliubov theory grows only logarithmically as $\frac{\ln(2/\eta)-1}{\sqrt{2}\pi}$ whereas mobile LLP-GPE spuriously diverges as $\eta^{-1/2}$; and (iv) predicts $\Delta N_{\rm soft} \in [4.6, 13.5]$ ($Z_{\rm soft} \sim 10^{-6}\text{–}10^{-2}$) at $k_n a_{BB} = 0.005$ and $\Delta N_{\rm soft} \in [2.0, 5.7]$ at $k_n a_{BB} = 0.028$ for Cambridge/Aarhus $^{39}$K broad resonances, quantitatively accounting for the loss of a sharp attractive quasiparticle pole in Etrych et al. (PRX 2025).
5. **Rigorous variational breakdown bound for mobile LLP-GPE and collapse onto $R_{\rm GPE}$ (not $r_e$).** Solving the radial mobile LLP-GPE for four unitary local potentials—Pöschl–Teller ($r_e = 2 r_c, R_{\rm GPE} = 1.0488 r_c$), Gaussian ($r_e = 1.4352 r_c, R_{\rm GPE} = 0.7735 r_c$), square well ($r_e = r_c, R_{\rm GPE} = 0.5570 r_c$), and a shape-resonant potential `SR0` tuned to $1/a_{IB} = 0$ and $r_e = 0$ ($R_{\rm GPE} = 0.4307 r_c$)—confirms $<0.15\%$ collapse onto $R_{\rm GPE}$ at $\delta = R_{\rm GPE}/\bar{\xi} = 10^{-4}$ despite $r_e = 0$ vs $2r_c$, and $>54\%$ potential-shape breakdown at $\delta = 1$. Comparing the LLP-GPE coherent state with the 1-excitation variational state on the same full quartic contact-boson Hamiltonian proves that LLP-GPE strictly violates the 1-excitation variational upper bound in the dilute limit whenever
   $$\frac{R_{\rm GPE}}{a_{BB}} < \frac{16}{27}\frac{\eta}{1+\eta}$$
   ($0.5926$ at $\eta \to \infty$, $0.2963$ at $\eta = 1$, $0.1975$ at $\eta = 0.5$), reconciling Yegovtsev et al. (2024) ($R_{\rm GPE}/a_{BB} \ge 1$) with Levinsen et al. (2021) ($r_0 \to 0$ quantum blockade).

## Claim

partial result

## Which open part

This work directly addresses the remaining open question of **PC-003353** restated in Massignan et al., Rev. Mod. Phys. **98**, 035002 (2026) (Secs. III.J and X) and Etrych et al., Phys. Rev. X **15**, 021070 (2025) (Sec. VIII): *at fixed boson density $n_0$ and mass ratio $\eta = m_I/m_B$, what additional microscopic parameters are needed to predict both the energy $E$ and the quasiparticle residue $Z$ of the attractive unitary Bose polaron, and quantitatively when do $(a_{BB}, \kappa_*)$ suffice versus when $r_e$, $R^*$, $R_{\rm GPE}$, resonance channel structure, and higher-body short-distance correlations enter independently?*

**What is established here:**
- Converged numerical solutions of the 3-body STM and 4-body Faddeev-type integral equations and 1-, 2-, and 3-excitation Bogoliubov-dressed many-body equations across six distinct unitary interaction models (spanning $r_e < 0$, $r_e = 0$ with $R^* = 0$ vs $R^* > 0$, and $r_e > 0$) and six mass ratios $\eta \in [6/133, 2.5]$.
- Closed-form perturbative/asymptotic expressions for narrow-resonance $E$ and $Z$ at arbitrary $\eta$ and finite $a_{BB} > 0$ (both $\mu \ll \Omega_0$ and $\Omega_0 \ll \mu$), leading 1-excitation effective-range slopes in $E$ and $Z$, the closed-channel residue inequality $Z \le 1 - \frac{R^*}{4\pi} C_{\rm Tan}$, the IR soft-phonon residue exponent $\Delta N_{\rm soft}$, and the dilute-limit variational LLP-GPE breakdown bound $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$.

**What remains open (and why the claim is `partial result`):**
- Our truncated-basis many-body calculations ($N \le 3$ excitations) treat boson–boson repulsion in the Bogoliubov approximation (for $N=1,2$) or ideal-BEC limit ($a_{BB}=0$ for $N=3$) and do not include $N \ge 4$ excitations simultaneously with non-perturbative short-range $V_{BB}(r)$ (hard-sphere/finite-range $r_{BB}$) and multi-channel Feshbach dynamics.
- Consequently, the exact location of the light-impurity polaronic-collapse boundary (where macroscopic Efimov clusters compete with direct $V_{BB}$ repulsion of range $r_{BB}$; cf. Christianen et al. 2024), the full $N \to \infty$ spectral function $A(0,\omega)$ at intermediate $n_0^{1/3} R^* \sim 1$ and $R_{\rm GPE}/a_{BB} \sim 1$, and non-perturbative QMC benchmarks with explicit closed-channel dimers and positive-$r_e$ potentials remain open targets for future all-body quantum Monte Carlo or functional RG studies.

## Derivation

Throughout, we set $\hbar = 1$ and $m_B = 1$, so $m_I = \eta$, reduced mass $m_r = \frac{\eta}{1+\eta}$, dimer mass $M_d = 1 + \eta$, Fermi momentum $k_n = (6\pi^2 n_0)^{1/3}$, $\mu_0 = E_n = \frac{k_n^2}{2 m_B}$, $\bar{E}_n = \frac{k_n^2}{4 m_r}$, Bogoliubov chemical potential $\mu = 4\pi a_{BB} n_0$, healing length $\xi = (8\pi n_0 a_{BB})^{-1/2}$, and Bogoliubov dispersion $E_k = \sqrt{\epsilon_k(\epsilon_k + 2\mu)}$ with $\epsilon_k = k^2/2$, $u_k^2 = \frac{1}{2}[(\epsilon_k+\mu)/E_k + 1]$, $v_k^2 = u_k^2 - 1$.

### 1. Unified Six-Model Two-Channel + Separable Form-Factor Framework

To disentangle three-body Efimov physics ($\kappa_*$), two-body effective range ($r_e$), and resonance channel structure ($R^*$), we consider the unified Hamiltonian
$$\hat{H} = \sum_{\mathbf{k}} E_k \beta_{\mathbf{k}}^\dagger \beta_{\mathbf{k}} + \sum_{\mathbf{p}} \frac{p^2}{2\eta} c_{\mathbf{p}}^\dagger c_{\mathbf{p}} + \sum_{\mathbf{P}} \left(\frac{P^2}{2(1+\eta)} + \nu_0\right) d_{\mathbf{P}}^\dagger d_{\mathbf{P}} + g \sum_{\mathbf{k},\mathbf{p}} \chi\!\left(\left|\mathbf{k} - \frac{\mathbf{k}+\mathbf{p}}{1+\eta}\right|\right)\!\left[d_{\mathbf{k}+\mathbf{p}}^\dagger c_{\mathbf{p}} b_{\mathbf{k}} + \text{h.c.}\right]$$
where $b_{\mathbf{k}} = \sqrt{n_0}\,\delta_{\mathbf{k},0} + u_k \beta_{\mathbf{k}} - v_k \beta_{-\mathbf{k}}^\dagger$, $d_{\mathbf{P}}^\dagger$ is the closed-channel molecular dimer with resonance range $R^* = \frac{\pi}{m_r^2 g^2} \ge 0$, and $\chi(q)$ is a normalized short-range form factor ($\chi(0) = 1$). Taking $R^* \to 0$ ($g \to \infty$ at fixed $a_{IB}$) eliminates the closed channel and reduces $\hat{H}$ to a purely single-channel separable interaction with form factor $\chi(q)$.

Renormalizing $\nu_0$ to the two-body scattering length $a_{IB}$ gives the vacuum inverse $T$-matrix $\tau_0^{-1}(z) = \frac{1}{g^2}(z - \nu_0) - \int \frac{d^3q}{(2\pi)^3} \frac{\chi(q)^2}{z - q^2/(2 m_r)}$ at $z = -\kappa^2/(2 m_r) \le 0$:
$$\frac{2\pi}{m_r}\tau_0^{-1}\!\left(-\frac{\kappa^2}{2m_r}\right) = \begin{cases} a_{IB}^{-1} - R^*\kappa^2 - \kappa, & \text{Models A ($R^*>0$, $r_e = -2R^*$) and B ($R^*=0$, sharp UV cutoff $\Lambda$, $r_e=0$)}, \\ a_{IB}^{-1} - R^*\kappa^2 - \kappa\,\frac{1+\kappa/(2\beta)}{(1+\kappa/\beta)^2}, & \text{Models C1 ($R^*=0$, $r_e = \frac{3}{\beta}$) and D1 ($r_e = \frac{3}{\beta} - 2R^*$)}, \\ a_{IB}^{-1} - R^*\kappa^2 - \kappa\,\operatorname{erfcx}(\kappa/\beta), & \text{Models C2 ($R^*=0$, $r_e = \frac{4}{\sqrt{\pi}\beta}$) and D2 ($r_e = \frac{4}{\sqrt{\pi}\beta} - 2R^*$)}, \end{cases}$$
corresponding to $\chi_{\rm C1/D1}(q) = (1 + q^2/\beta^2)^{-1}$ (Yamaguchi) and $\chi_{\rm C2/D2}(q) = e^{-q^2/(2\beta^2)}$ (Gaussian). Expanding at small $\kappa$ verifies $\frac{2\pi}{m_r}\tau_0^{-1} = a_{IB}^{-1} - \kappa + \frac{1}{2} r_e \kappa^2 + O(\kappa^3)$ with $r_e = r_e^{\rm open} - 2R^*$. Crucially, choosing $2R^* = r_e^{\rm open}$ in Models **D1** and **D2** enforces $r_e = 0$ identically while retaining an active closed channel ($R^* > 0$), allowing us to isolate channel structure from both $\kappa_*$ and $r_e$.

For realistic cold-atom Feshbach resonances (where $r_e^{\rm open} \simeq 2.789\,R_{\rm vdW}$ and resonance strength $s_{\rm res} = \bar{a}/R^* \simeq 0.956\,R_{\rm vdW}/R^*$), the dimensionless closed-channel ratio $f_{\rm ch} \equiv \frac{2R^*}{r_e^{\rm open}} \simeq \frac{0.6855}{s_{\rm res}}$ continuously interpolates Model **D1** from broad single-channel **C1** ($f_{\rm ch} = 0$, $s_{\rm res} = \infty$, $r_e > 0$) through exact $r_e = 0$ ($f_{\rm ch} = 1$, $s_{\rm res} \simeq 0.69$) to pure two-channel **A** ($f_{\rm ch} \to \infty$, $s_{\rm res} \to 0$, $r_e = -2R^* < 0$).

### 2. Three-Body STM, Four-Body Faddeev-Type, and 1-, 2-, 3-Excitation Many-Body Equations

At unitarity ($1/a_{IB} = 0$), the 3-body ($N_B=2$ bosons + impurity) ground-state trimer energy $E_{3B}^{(0)} = -\kappa_*^2/(2 m_r)$ and critical scattering length $a_-$ are governed by the s-wave STM/Lovelace equation
$$-\tau_0^{-1}\!\left(E - \frac{k^2}{2}, -\mathbf{k}\right)\gamma(k) = \int_0^\infty \frac{q^2 dq}{2\pi^2}\, K_{3B}(k, q; E)\,\gamma(q), \quad K_{3B}(k,q;E) = \frac{1}{2}\int_{-1}^1 du\,\frac{\chi(p_1)\chi(p_2)}{E - \frac{k^2+q^2}{2m_r} - \frac{kq u}{\eta}},$$
with $p_1 = |\mathbf{q} + c\mathbf{k}|$, $p_2 = |\mathbf{k} + c\mathbf{q}|$, $c = (1+\eta)^{-1}$. In the zero-range asymptotic regime $k \gg \kappa_*$, scale invariance yields the Efimov transcendental equation $s_0 \cosh(\frac{\pi}{2} s_0) = \frac{2}{\sin(2\phi_0)}\sinh(\phi_0 s_0)$ with $\phi_0 = \arcsin\frac{1}{1+\eta}$ and discrete scaling factor $\lambda_0 = e^{\pi/s_0}$.

The 4-body ($N_B=3$ bosons + impurity, $L=0$) vacuum tetramer equation for the symmetric two-boson dimer-spectator amplitude $\gamma(k_1, k_2, x = \hat{\mathbf{k}}_1\cdot\hat{\mathbf{k}}_2)$ reads
$$-\tau_0^{-1}\!\left(E - \frac{k_1^2+k_2^2}{2}, -\mathbf{k}_1-\mathbf{k}_2\right)\gamma(k_1, k_2, x) = \int \frac{d^3q}{(2\pi)^3}\left[\frac{\chi(p_1)\chi(p_2)\,\gamma(k_1, q, \hat{\mathbf{k}}_1\cdot\hat{\mathbf{q}})}{E - \frac{k_1^2+k_2^2+q^2}{2} - \frac{|\mathbf{k}_1+\mathbf{k}_2+\mathbf{q}|^2}{2\eta}} + (k_1 \leftrightarrow k_2)\right],$$
discretized on a two-panel log–Gauss–Legendre radial grid (resolving both IR $\kappa_*$ and UV $\min(1/R^*, \beta)$ scales) plus Gauss–Legendre polar ($x$) and uniform azimuthal ($\phi$) quadrature, and solved matrix-free via Lanczos (`eigsh`).

For the many-body polaron, we expand the variational state in $N \le 2$ (finite $a_{BB} \ge 0$, retaining both normal $u_k$ and anomalous $v_k$ Bogoliubov couplings) and $N \le 3$ ($a_{BB} = 0$) Bogoliubov excitations dressed by closed-channel amplitudes $(\gamma_0, \gamma_{\mathbf{k}}, \gamma_{\mathbf{k}_1,\mathbf{k}_2})$:
$$|\Psi\rangle = \left[\alpha_0 c_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} \alpha_{\mathbf{k}} c_{-\mathbf{k}}^\dagger \beta_{\mathbf{k}}^\dagger + \frac{1}{2}\sum_{\mathbf{k}_1,\mathbf{k}_2} \alpha_{\mathbf{k}_1\mathbf{k}_2} c_{-\mathbf{k}_1-\mathbf{k}_2}^\dagger \beta_{\mathbf{k}_1}^\dagger \beta_{\mathbf{k}_2}^\dagger + \dots\right]|\mathrm{BEC}\rangle + \left[\gamma_0 d_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} \gamma_{\mathbf{k}} d_{-\mathbf{k}}^\dagger \beta_{\mathbf{k}}^\dagger + \frac{1}{2}\sum_{\mathbf{k}_1,\mathbf{k}_2} \gamma_{\mathbf{k}_1\mathbf{k}_2} d_{-\mathbf{k}_1-\mathbf{k}_2}^\dagger \beta_{\mathbf{k}_1}^\dagger \beta_{\mathbf{k}_2}^\dagger\right]|\mathrm{BEC}\rangle.$$
Eliminating the open-channel amplitudes $\alpha$ produces a Hermitian Schur-complement operator $X(E)$ acting on $\gamma$ whose derivative $\frac{dX}{dE}$ is strictly positive definite for $E < 0$. The polaron ground-state energy $E_0 < 0$ is the unique root of $\lambda_{\max}(X(E_0)) = 0$ (accelerated in the 3-excitation sector by exact Sylvester diagonal preconditioning $S X(E) S$, which preserves the exact sign and zero of $\lambda_{\max}$). By the Hellmann–Feynman theorem applied to the variational functional $\mathcal{L} = \langle \gamma | X(E) | \gamma \rangle$, the exact norm of the full state is $\langle\Psi|\Psi\rangle = \langle v | \frac{dX}{dE} | v \rangle$, yielding the exact residue $Z = |\alpha_0|^2/\langle\Psi|\Psi\rangle$, closed-channel weight $P_{\rm closed} = \frac{m_r^2 R^*}{\pi}\frac{\|\gamma\|^2}{\langle\Psi|\Psi\rangle}$, and Tan contact $C_{\rm Tan} = 4 m_r^2 \frac{\|\gamma\|^2}{\langle\Psi|\Psi\rangle}$. Because $Z + P_{\rm closed} + P_{\rm open, \ge 1} = 1$, this yields the exact two-channel identity and inequality
$$P_{\rm closed} = \frac{R^*}{4\pi} C_{\rm Tan} \quad \Longrightarrow \quad Z \le 1 - \frac{R^*}{4\pi} C_{\rm Tan}.$$

### 3. Leading Effective-Range Slope & Linear Channel-Cancellation Theorem

In the 1-excitation ideal-BEC ($a_{BB}=0$) unitary equation $\tau_0^{-1}(E) = n_0/E$, substituting $\frac{2\pi}{m_r}\tau_0^{-1} = -\kappa + \frac{1}{2} r_e \kappa^2 + O(\kappa^3)$ with $E = -\kappa^2/(2 m_r)$ yields $\kappa^3(1 - \frac{1}{2} r_e \kappa) = 4\pi n_0 = \frac{2}{3\pi} k_n^3$. Expanding around $\kappa_0 = (2/3\pi)^{1/3} k_n$ gives $\kappa = \kappa_0\big(1 + \frac{1}{6} r_e \kappa_0\big)$, and hence the mass-ratio-independent linear effective-range laws
$$\frac{\delta E}{|E_0|} = -\frac{1}{3}\left(\frac{2}{3\pi}\right)^{1/3}(k_n r_e) \approx -0.198822\,(k_n r_e), \qquad \frac{\delta Z}{Z_0} = +\frac{1}{6}\left(\frac{2}{3\pi}\right)^{1/3}(k_n r_e) \approx +0.099411\,(k_n r_e),$$
where $E_0 = -(4\pi n_0)^{2/3}/(2 m_r)$ and $Z_0 = 2/3$. Notice the **physical origin of linear channel cancellation**: the energy derivative $\frac{d\tau_0^{-1}}{dE} = \frac{m_r^2}{2\pi}(\kappa^{-1} - r_e + O(\kappa)) = \frac{m_r^2}{2\pi}(\kappa^{-1} - r_e^{\rm open} + 2R^* + O(\kappa))$ combines the *decrease* in open-channel 1-boson normalization ($-r_e^{\rm open}$) and the *increase* in closed-channel molecular probability ($+2R^*$) into the single combination $r_e = r_e^{\rm open} - 2R^*$. Therefore, matching $r_e = 0$ (Models **D1/D2** vs **B**) cancels $O(k_n R^*)$ deviations in both $E$ and $Z$ identically—even when $P_{\rm closed}$ is $6\text{–}16\%$! Resonance channel structure $R^*$ enters independently of both $\kappa_*$ and $r_e = 0$ only at $O((k_n R^*)^2)$ (and via the 3B/4B dimer-exchange blockade at $O((\kappa_* R^*)^2)$).

In contrast, for single-channel potentials with $r_e > 0$ (**C1**, **C2**), the $+\frac{1}{2} r_e \kappa^2 > 0$ term *reduces* $|\tau_0^{-1}|$ at large momenta, enhancing the attractive Efimov kernel relative to two-channel $r_e = -2R^* < 0$ (**A**), where $-R^*\kappa^2 < 0$ suppresses it. This shrinks $|a_-|/|r_e|$ by a factor of 20 at $\eta = 1$ (and 700 at $\eta = 2.5$), boosts $\kappa_* r_e$ from $1.3\times 10^{-3}$ (**A**) to $2.6\times 10^{-2}$ (**C1/C2**), and deepens the 4-body tetramer $E_{4B}/E_{3B}$ by $+24.9\%$ at $\eta = 1$—an effect that feeds directly into the 3-excitation polaron energy at finite density.

### 4. Asymptotic Narrow-Resonance Theory ($n_0^{1/3} R^* \gg 1$) at Arbitrary $\eta$ and Finite $a_{BB} > 0$

In the narrow-resonance limit $g = \sqrt{\pi/(m_r^2 R^*)} \to 0$ at fixed $\Omega_0 \equiv g\sqrt{n_0} = \frac{1}{m_r}\sqrt{\pi n_0 / R^*}$, the condensate coherently hybridizes bare impurity $|c_{\mathbf{0}}\rangle$ and closed-channel dimer $|d_{\mathbf{0}}\rangle$ into $|-, \mathbf{0}\rangle = \frac{1}{\sqrt{2}}(|c_{\mathbf{0}}\rangle - |d_{\mathbf{0}}\rangle)$ at energy $E^{(0)} = -\Omega_0$ ($Z^{(0)} = 1/2$). At finite momentum $\mathbf{k}$, the $2\times 2$ bare hybrid Hamiltonian $H_0(\mathbf{k}) = \begin{pmatrix} k^2/(2\eta) & \Omega_0 \\ \Omega_0 & k^2/(2(1+\eta)) \end{pmatrix}$ has eigenvalues $E_\pm(k) = \bar{\epsilon}_k \pm \sqrt{(\Delta\epsilon_k)^2 + \Omega_0^2}$ with average kinetic energy $\bar{\epsilon}_k = \frac{1+2\eta}{4\eta(1+\eta)} k^2 \equiv \frac{k^2}{2 m_{\rm hyb}}$ and $\Delta\epsilon_k = \frac{k^2}{4\eta(1+\eta)}$. Emitting a Bogoliubov phonon $\beta_{\mathbf{k}}^\dagger$ couples $|-, \mathbf{0}\rangle$ to $|-, -\mathbf{k}\rangle$ and $|+, -\mathbf{k}\rangle$ with matrix elements $g M_-(k) = \frac{g}{\sqrt{2}}(u_k \sin\theta_k - v_k \cos\theta_k)$ and $g M_+(k) = \frac{g}{\sqrt{2}}(u_k \cos\theta_k + v_k \sin\theta_k)$, where $\sin^2\theta_k = \frac{1}{2}(1 - \Delta\epsilon_k/\sqrt{\Delta\epsilon_k^2 + \Omega_0^2})$.

**Second-order UV energy ($O(g^2)$, arbitrary $\eta$):** Setting $a_{BB} = 0$ ($u_k=1, v_k=0$), the renormalized 1-loop energy shift $\Delta E^{(2)} = \frac{g^2}{2}\int \frac{d^3k}{(2\pi)^3}\big[\frac{1}{-\Omega_0 - \epsilon_k - \epsilon_k^I - \Omega_0^2/(-\Omega_0 - \epsilon_k - \epsilon_k^d)} + \frac{1}{k^2/(2m_r)}\big]$ evaluates in closed form by substituting $k = (2 m_r \Omega_0)^{1/2} y$ and defining $\gamma(\eta) \equiv \frac{\eta(2+\eta)}{(1+\eta)^2}$:
$$E_{\rm narrow} = -\frac{1}{m_r}\sqrt{\frac{\pi n_0}{R^*}} + \frac{c_2(\eta)}{m_r}\left(\frac{\pi n_0}{64 R^{*5}}\right)^{1/4}, \qquad c_2(\eta) = \sqrt{\frac{\gamma(\eta)}{1+\gamma(\eta)}}.$$
This reduces to Yoshida et al.'s $\sqrt{3/7}$ at $\eta = 1$, $1/\sqrt{2}$ as $\eta \to \infty$, and $\sqrt{2\eta}$ as $\eta \to 0$.

**Two finite-$a_{BB}$ residue sub-regimes (resolving Yoshida et al. footnote 6):**
1. **Sub-regime IIIa ($\mu \ll \Omega_0$, i.e., $1 \ll n_0^{1/3} R^* \ll (n_0^{1/3} a_{BB})^{-2}$):** Evaluating the gapless 1-loop self-energy $\Sigma_{--}(\omega)$ on-shell at $\omega = -\Omega_0$ preserves the gapless 1-phonon threshold $-\Omega_0 - E_-(k) - E_k = -(E_k + \bar{\epsilon}_k + O(k^4))$. Splitting the derivative $-\partial_\omega \Sigma_{--}(-\Omega_0) = \Delta N_{\rm IR} + \Delta N_{\rm UV}$ into IR ($k \sim \xi^{-1} \ll \sqrt{2m_r\Omega_0}$, where $\theta_k \to \pi/4$, $M_- \to \frac{1}{2}(u_k - v_k) = \frac{1}{2}\sqrt{\epsilon_k/E_k}$) and UV ($k \sim \sqrt{2m_r\Omega_0}$, where $E_k \to \epsilon_k$) parts, and adding the $|-\rangle$–$|+\rangle$ mixing shift $\frac{\Sigma_{dd}(-\Omega_0) - \Sigma_{cc}(-\Omega_0)}{2\Omega_0}$, gives the closed-form 1-loop inverse residue
   $$Z_{\rm SC}^{-1} = 2 - \frac{\gamma^2 + 5}{(1+\gamma)^2}\sqrt{\frac{\gamma}{1+\gamma}}\frac{1}{(64\pi n_0 R^{*3})^{1/4}} + 2 c_{\rm IR}(\eta)\frac{\xi}{R^*},$$
   where
   $$c_{\rm IR}(\eta) = \frac{1}{2\pi}\left(\frac{1+\eta}{\eta}\right)^2 I\!\left(\frac{1+2\eta}{2\eta(1+\eta)}\right), \qquad I(\alpha) = \int_0^\infty \frac{x\,dx}{\sqrt{x^2+2}\,(\sqrt{x^2+2}+\alpha x)^2}.$$
   Substituting $x = \sqrt{2}\sinh t$, $u = e^t$ evaluates $I(\alpha)$ in exact closed form:
   $$I(\alpha) = \frac{1}{\sqrt{2}(1-\alpha^2)}\left[1 - \frac{2\alpha}{\sqrt{|1-\alpha^2|}}\begin{cases}\arctan\sqrt{\frac{1-\alpha}{1+\alpha}}, & 0 \le \alpha < 1, \\ \operatorname{arctanh}\sqrt{\frac{\alpha-1}{\alpha+1}}, & \alpha > 1,\end{cases}\right], \qquad I(0) = \frac{1}{\sqrt{2}},\quad I(1) = \frac{1}{3\sqrt{2}}.$$
   At $\eta = 1$ ($\gamma = 3/4$), our UV coefficient is $\frac{(3/4)^2+5}{(7/4)^2}\sqrt{\frac{3}{7}} = \frac{89}{49}\sqrt{\frac{3}{7}} = 1.189065$, correcting a $9.2\%$ UV-derivative omission in Yoshida et al. (2018) Eq. (637) ($2\sqrt{3/7} = \frac{98}{49}\sqrt{3/7}$ from differentiating only the $-\Omega_0^2/\omega$ factor while omitting the UV part of $-\partial_\omega\Sigma_{dd}$). Because the IR phonons $k \sim \xi^{-1}$ are independent bosons emitted from a point-like hybridized core of mass $m_{\rm hyb}$, summing all multi-phonon emissions via the Bloch–Nordsieck / LLP coherent state exponentiates the IR piece:
   $$Z \simeq \frac{1}{2}\exp\!\left[-c_{\rm IR}(\eta)\frac{\xi}{R^*}\right].$$
   Crucially, for any $a_{BB} > 0$, $\xi/R^* < \infty$ so **$Z > 0$ is strictly IR-finite**; a sharp quasiparticle ($Z \approx 1/2$) exists for $\xi/R^* \ll c_{\rm IR}(\eta)^{-1}$, crossing over to exponentially suppressed weight for $\xi/R^* \gg c_{\rm IR}(\eta)^{-1}$, with a true orthogonality catastrophe ($Z = 0$) occurring only as $a_{BB} \to 0$.
   *Why truncated variational bases miss $\xi/R^*$:* In a 2-excitation ansatz, the intermediate 1-phonon state $|\gamma_{\mathbf{k}}\rangle$ lacks the $+E^{(2)}$ shift from 3-excitation couplings, producing an artificial spectral gap $\Delta_{\rm trunc}^{(2)} = (1 - c_2(\eta))\frac{1}{m_r}(\frac{\pi n_0}{64 R^{*5}})^{1/4}$ that cuts off the IR integral at $k_{\rm cut} \sim \sqrt{2 m_{\rm hyb}\Delta_{\rm trunc}^{(2)}} \gg \xi^{-1}$ and replaces $c_{\rm IR}(\eta)\xi/R^*$ with a spurious $(n_0 R^{*3})^{-1/8}$ correction.

2. **Sub-regime IIIb (ultra-narrow $\Omega_0 \ll \mu$, i.e., $n_0^{1/3} R^* \gg (n_0^{1/3} a_{BB})^{-2}$):** When $\Omega_0 \ll \mu$, the phonon continuum starts at $E_k \sim \mu \gg \Omega_0$, completely gapping out IR soft-phonon radiation. Instead, the in-medium shifts of the closed channel $\Sigma_{dd}(0) = g^2\int\frac{d^3k}{(2\pi)^3}[\frac{1}{k^2/(2m_r)} - \frac{u_k^2}{E_k+k^2/(2\eta)}]$ and the open channel $\Sigma_{cc}(0) = -g^2\int\frac{d^3k}{(2\pi)^3}\frac{v_k^2}{E_k+k^2/(2(1+\eta))}$ detune the $2\times 2$ hybridization by $\Delta_{\rm tot} = \Sigma_{dd}(0) - \Sigma_{cc}(0) = \frac{g^2}{\pi^2\xi} J_{\rm tot}(\eta) > 0$. Diagonalizing $\begin{pmatrix} 0 & \Omega_0 \\ \Omega_0 & \Delta_{\rm tot} \end{pmatrix}$ gives
   $$Z = \frac{1}{2} + \frac{\Delta_{\rm tot}}{4\Omega_0} + O\!\left(\frac{a_{BB}}{R^*}\right) = \frac{1}{2} + c_{\rm med}(\eta)\sqrt{\frac{a_{BB}}{R^*}}, \qquad c_{\rm med}(\eta) = \frac{J_{\rm tot}(\eta)}{\pi m_r\sqrt{2}},$$
   where $J_{\rm tot}(\eta) = \int_0^\infty dx\big[m_r - \frac{x u^2(x)}{s + x/\eta} + \frac{x v^2(x)}{s + x/(1+\eta)}\big]$ with $s = \sqrt{x^2+2}$ and $u^2, v^2 = \frac{1}{2}(\frac{x^2+1}{x s} \pm 1)$. Retaining the anomalous $v_k^2$ self-energy $\Sigma_{cc}(0)$ is essential: omitting it even gives the wrong sign at small $\eta = 6/133$.

### 5. Universal IR Soft-Phonon Residue Law

For *any* unitary or non-unitary mobile Bose polaron with finite correlation/core size $\ell_{\rm core} \ll \xi$, effective mass $m^*$, and thermodynamic excess boson number $\Delta N = -\frac{\partial E}{\partial\mu} = -\frac{m_B}{4\pi a_{BB}}\frac{\partial E}{\partial n_0}$, the long-wavelength ($k \lesssim \xi^{-1}$) density fluctuation $\delta\hat{n}_{\mathbf{k}} = \sqrt{n_0}(u_k - v_k)(\beta_{\mathbf{k}} + \beta_{-\mathbf{k}}^\dagger)$ couples to the dressed core with effective vertex $V_{\rm IR}(k) = \frac{\partial E}{\partial n_0}\sqrt{n_0}(u_k - v_k) = -\frac{4\pi a_{BB}}{m_B}\Delta N\sqrt{n_0}\sqrt{\epsilon_k/E_k}$. Integrating the coherent soft-phonon occupation $\Delta N_{\rm soft} = \int \frac{d^3k}{(2\pi)^3}\frac{|V_{\rm IR}(k)|^2}{(E_k + k^2/(2m^*))^2}$ using $n_0 = (8\pi a_{BB}\xi^2)^{-1}$ and $k = x/\xi$ yields the closed-form IR soft-phonon law
$$\Delta N_{\rm soft} = \frac{4}{\pi}\frac{a_{BB}}{\xi}(\Delta N)^2\,I\!\left(\frac{m_B}{m^*}\right), \qquad Z \simeq Z_{\rm UV}\exp(-\Delta N_{\rm soft}).$$
Four immediate consequences follow:
1. *Weak coupling:* Inserting $\Delta N = -\frac{1+\eta}{2\eta}\frac{a}{a_{BB}}$ and $m^* = m_I$ yields $\Delta N_{\rm soft} = \frac{1}{\pi}\big(\frac{1+\eta}{\eta}\big)^2 I(1/\eta)\frac{a^2}{a_{BB}\xi} = C(\eta)\frac{a^2}{a_{BB}\xi}$, identically reproducing Christensen, Levinsen, and Bruun (2015) and $C(\infty) = \frac{1}{\sqrt{2}\pi}$.
2. *Narrow resonance (IIIa):* Inserting $\Delta N = -\frac{\partial(-\Omega_0)}{\partial\mu} = \frac{m_B}{8\pi a_{BB} m_r}\sqrt{\frac{\pi}{n_0 R^*}}$ and $m^* = m_{\rm hyb}$ yields $\Delta N_{\rm soft} = c_{\rm IR}(\eta)\frac{\xi}{R^*}$ identically.
3. *Exact Bogoliubov-vs-GPE factor:* In both weak coupling ($-\ln Z_{\rm GPE} = \sqrt{2}\pi n_0\bar{\xi} a^2$) and nonlinear unitarity ($-\ln Z_{\rm GPE} = \sqrt{2}\pi n_0\xi^3(R_{\rm GPE}/\xi)^{2/3}$), at $\eta \to \infty$ the quantum Bogoliubov exponent exceeds classical GPE by the exact constant $\frac{\Delta N_{\rm soft}}{-\ln Z_{\rm GPE}} = \frac{4}{\pi} \approx 1.273240$ (resolving the prefactor difference noted in Massignan et al. RMP 2026). For light impurities ($\eta \ll 1$), $I(\alpha) \sim \frac{\ln(2\alpha)-1}{\sqrt{2}\alpha^2}$, so $C_{\rm Bog}(\eta) \sim \frac{\ln(2/\eta)-1}{\sqrt{2}\pi}$ grows only logarithmically whereas mobile LLP-GPE gives $C_{\rm GPE}(\eta) = \frac{1}{4\sqrt{2}}\sqrt{\frac{1+\eta}{\eta}} \propto \eta^{-1/2}$ (spurious power-law divergence).
4. *Broad-resonance unitarity:* For $E = -f_{\rm eff}\,n_0^{2/3}/m_B$, $\Delta N = \frac{f_{\rm eff}}{6\pi n_0^{1/3} a_{BB}}$ gives
   $$\Delta N_{\rm soft} = \frac{2\sqrt{2}}{9\pi^{5/2}} f_{\rm eff}^2\,I\!\left(\frac{m_B}{m^*}\right)(n_0 a_{BB}^3)^{-1/6}.$$
   For equal-mass $^{39}$K at unitarity ($f_{\rm eff} \in [5.405, 8.03]$ spanning 1-ex to DMC/3-ex, $m^*/m_B \in [1.5, 2.5]$), this predicts $\Delta N_{\rm soft} \in [4.62, 13.45]$ ($Z_{\rm soft} \in [1.4\times 10^{-6}, 9.9\times 10^{-3}]$) at $k_n a_{BB} = 0.005$ and $\Delta N_{\rm soft} \in [1.95, 5.68]$ at $k_n a_{BB} = 0.028$, quantitatively explaining the broad, non-quasiparticle unitary spectra observed in Etrych et al. (PRX 2025).

### 6. Rigorous Variational Breakdown Bound for Mobile LLP-GPE

For the full contact-boson Hamiltonian $\hat{H}_{\rm full} = \hat{H}_I + \hat{H}_B^{(0)} + \hat{V}_{IB} + \frac{g_B}{2}\int d^3r\,\psi^\dagger\psi^\dagger\psi\psi$ ($g_B = 4\pi a_{BB}/m_B$) with a local finite-range unitary potential $V_{IB}(r)$, the Lee–Low–Pines coherent-state ansatz yields the radial mobile LLP-GPE $[-\frac{1}{2m_r}\nabla^2 + V_{IB}(r) + g_B(|\phi(r)|^2 - n_0)]\phi(r) = 0$ with modified healing length $\bar{\xi} = \sqrt{(1+\eta)/\eta}\,\xi$. For $\delta \equiv R_{\rm GPE}/\bar{\xi} \ll 1$, Massignan, Yegovtsev, and Gurarie's asymptotic matching yields
$$E_{\rm LLP\text{-}GPE} = -\frac{\pi n_0\bar{\xi}}{m_r}\left(3\delta^{1/3} - 2\sqrt{2}\delta^{2/3} + 4\delta\ln\delta + \dots\right) = -\frac{3(\pi n_0)^{2/3}}{2 m_r}\left(\frac{1+\eta}{\eta}\right)^{1/3}\left(\frac{R_{\rm GPE}}{a_{BB}}\right)^{1/3}\!\left[1 - \frac{2\sqrt{2}}{3}\delta^{1/3} + \frac{4}{3}\delta^{2/3}\ln\delta + \dots\right].$$
Now compare $|\Psi_{\rm LLP\text{-}GPE}\rangle$ with the normalized 1-excitation trial state $|\Psi_{1\text{-ex}}\rangle = \alpha_0 c_{\mathbf{0}}^\dagger |n_0\rangle + \sum_{\mathbf{k}\neq 0} \alpha_{\mathbf{k}} c_{-\mathbf{k}}^\dagger b_{\mathbf{k}}^\dagger |n_0\rangle$ on the **exact same** quartic Hamiltonian $\hat{H}_{\rm full}$. Because the single excited boson in $b_{\mathbf{k}}^\dagger|n_0\rangle$ is annihilated by the quartic excited-boson scattering operator $\sum_{\mathbf{k}_i\neq 0} b^\dagger b^\dagger b b$, its exact expectation value in $\hat{H}_{\rm full} - E_{\rm BEC}$ receives only the mean-field shift $\epsilon_k + g_B n_0$. In the dilute short-range limit $n_0 a_{BB}^3 \to 0$, $k_n |r_e| \to 0$, minimizing $|\Psi_{1\text{-ex}}\rangle$ gives the dilute-limit variational upper bound $E_{\rm gs}^{\rm full} \le E_{1\text{-ex}} = -\frac{(2\pi^2)^{1/3} n_0^{2/3}}{m_r}$. Taking the ratio yields
$$\frac{E_{\rm LLP\text{-}GPE}}{E_{1\text{-ex}}} = \frac{3}{2^{4/3}}\left(\frac{1+\eta}{\eta}\right)^{1/3}\left(\frac{R_{\rm GPE}}{a_{BB}}\right)^{1/3}\!\left[1 - \frac{2\sqrt{2}}{3}\delta^{1/3} + \frac{4}{3}\delta^{2/3}\ln\delta + \dots\right].$$
Whenever $\frac{3}{2^{4/3}}\big(\frac{1+\eta}{\eta}\big)^{1/3}\big(\frac{R_{\rm GPE}}{a_{BB}}\big)^{1/3} < 1$, i.e.,
$$\frac{R_{\rm GPE}}{a_{BB}} < \left(\frac{2^{4/3}}{3}\right)^3 \frac{\eta}{1+\eta} = \frac{16}{27}\frac{\eta}{1+\eta},$$
we have $E_{\rm LLP\text{-}GPE} > E_{1\text{-ex}} \ge E_{\rm gs}^{\rm full}$ (and the negative subleading $-2\sqrt{2}\delta^{2/3}$ term makes the violation even stricter at finite $n_0 a_{BB}^3$). Thus the coherent-state LLP-GPE ansatz is **provably suboptimal** relative to a single-boson quantum excitation for $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$—even before 3-body Efimov correlations are included!

## Verification

All numerical tables, literature benchmarks, analytical limits, and bounds in this document are reproduced by the standalone Python 3 script `/workspace/submission/PC-003353/verify.py` (using only Python stdlib, `numpy`, and `scipy`; no network access). Running `python3 /workspace/submission/PC-003353/verify.py` passes all assertions with exit code 0 in **41.55 s**. Verbatim verified output:

```text
============================================================================================
PC-003353 VERIFICATION SUITE: MICROSCOPIC SCALES OF A MOBILE BOSE POLARON AT UNITARITY
============================================================================================

[1] LITERATURE BENCHMARKS: YOSHIDA ET AL. (PRX 2018) & LEVINSEN ET AL. (PRL 2021)
  eta=1 Efimov: s_0 = 0.41369733, lambda_0 = 1986.1233 (Yoshida Table I: 1986.126)
  Model A (|r_0|=1): |a_-| = 2466.89 (2467), m a_-^2|E_-| = 9.9133 (9.913), E4B/E3B = 9.3499 (9.35)
  Model B (Lam=1)  : |a_-| = 1353.53 (1354), m a_-^2|E_-| = 9.9501 (9.950), E4B/E3B = 9.4350 (9.43)
  Static blockade threshold (Model A, eta->inf): a*/|r_eff| = 3.142689 (Shi 2018 / Levinsen 2021: 3.1426)
  Unitary static Bogoliubov 2-ex Model A (r_eff=-3 a_BB) vs Levinsen 2021 QMC fit 0.36 ln(0.019 n^{1/3} a_BB):
    n^(1/3) a_BB =  0.001: E_2ex(Bog) = -3.7459, QMC_fit = -3.9136 (rel diff 4.3%)
    n^(1/3) a_BB =  0.010: E_2ex(Bog) = -3.3126, QMC_fit = -3.0847 (rel diff 7.4%)
    n^(1/3) a_BB =  0.030: E_2ex(Bog) = -2.8301, QMC_fit = -2.6892 (rel diff 5.2%)
    n^(1/3) a_BB =  0.068: E_2ex(Bog) = -2.3357, QMC_fit = -2.3946 (rel diff 2.5%)

[2] 3-BODY EFIMOV SCALE SEPARATION ACROSS 6 MICROSCOPIC MODELS & 6 MASS RATIOS
     eta     s_0      lam_0 | |a-|/|r_e| A        C1        C2 | mr a-^2|E| A        B       D1       C1       C2
  ---------------------------------------------------------------------------------------------------------
  0.0451  1.9857  4.865e+00 |         0.52      2.60      2.75 |       0.2497   0.6130   0.6900   1.3715   1.2270
  0.2609  0.8761  3.609e+01 |        16.38     10.42     10.64 |       1.6461   1.9014   1.9215   2.7822   2.7082
  0.4598  0.6532  1.227e+02 |        87.73     23.27     23.40 |       2.7707   2.9045   2.9057   3.6472   3.6107
  1.0000  0.4137  1.986e+03 |      2466.89    125.49    123.42 |       4.9566   4.9750   4.9737   5.3291   5.3257
  1.7391  0.2846  6.213e+04 |    103762.13    850.93    824.19 |       6.6799   6.6809   6.6808   6.7822   6.7834
  2.5000  0.2175  1.872e+06 |   3585030.05   5162.88   4959.19 |       7.6604   7.6604   7.6604   7.6853   7.6859

[3] EXACT 4-BODY TETRAMER RATIO E_4B^{(0)} / E_3B^{(0)} ACROSS ALL 6 MODELS
     eta |        A        B  D1(re=0)  D2(re=0)  C1(re>0)  C2(re>0) |  C1 vs B  D1 vs B
  --------------------------------------------------------------------------------------
  0.0451 |   2.0187   2.2565    2.4859    2.4826    3.6067    3.3669 |  +59.84%  +10.17%
  0.2609 |   3.1579   3.4058    3.4581    3.4570    4.9751    4.8182 |  +46.08%   +1.54%
  0.4598 |   4.3763   4.5936    4.5908    4.5902    6.3734    6.2760 |  +38.74%   -0.06%
  1.0000 |   9.3499   9.4350    9.4336    9.4341   11.7825   11.7776 |  +24.88%   -0.02%

[4] 2-EXCITATION MANY-BODY UNIVERSALITY MAP & ISOLATED CHANNEL STRUCTURE (r_e = 0)
  4a. Exact 1-ex analytic slope (a_BB=0): dE/|E0| = -0.198822 (k_n r_e), dZ/Z0 = +0.099411 (k_n r_e)
      Verified against solve_1ex (Models A & C1) at eta in {0.1, 1.0, 10.0} to < 2e-4.
  4b. Cross-model 2-ex comparison at matched kappa_* = 1, k_n a_BB = 0.01:
         eta k_n/k* |   E_B/Enb   dE_A%  dE_D1%  dE_C1%  dE_C2% |     Z_B  Pcl_D1  kn*reC1
      0.0451    1.5 |  -1.42578  +23.29   +8.27   -9.74  -10.96 |  0.0881  0.2697  +0.9550
      0.2609    4.0 |  -1.07860   +8.83   +1.15  -22.86  -23.35 |  0.2430  0.1240  +0.9053
      0.4598    5.0 |  -1.13647   +2.98   +0.17  -15.14  -15.48 |  0.2370  0.0612  +0.5804
      1.0000   20.0 |  -1.10060   +0.51   +0.00  -11.79  -12.25 |  0.2719  0.0171  +0.5203
      1.7391   20.0 |  -1.19136   +0.02   -0.00   -2.05   -2.13 |  0.2463  0.0007  +0.0866
  4c. Isolated channel-structure test at EXACT r_e = 0 (B vs D1 & D2, k_n a_BB = 0.01):
         eta k_n/k*   k_n R* |   E_B/Enb  E_D1/Enb  E_D2/Enb   dE_D1% |     Z_B    Z_D1  Pcl_D1
      0.4598    5.0   0.0738 |  -1.13647  -1.13449  -1.13462    +0.17 |  0.2370  0.2371  0.0612
      0.4598   10.0   0.1476 |  -1.01210  -1.00720  -1.00744    +0.48 |  0.2898  0.2897  0.0964
      0.4598   20.0   0.2952 |  -0.91911  -0.90516  -0.90559    +1.52 |  0.3327  0.3317  0.1562
      0.0451    1.0   0.1850 |  -2.35810  -2.25869  -2.26940    +4.22 |  0.0165  0.0136  0.2958
      0.0451    5.0   0.9252 |  -0.86955  -0.73312  -0.74467   +15.69 |  0.3233  0.3564  0.3208
      0.0451   20.0   3.7010 |  -0.73979  -0.44290  -0.45159   +40.13 |  0.4057  0.4738  0.4521

[5] 3-EXCITATION MANY-BODY POLARON SOLVER (a_BB = 0, MATCHED kappa_* = 1 & YOSHIDA BENCHMARK)
  5a. Equal-mass (eta=1) Yoshida Fig. 4 / Pena Ardila DMC benchmark (units mu_0 = k_n^2/(2 m_B)):
      n^(1/3)|a_-| =   100: E_3ex/mu_0 -> A=-1.0804, B=-1.1003, D1(re=0)=-1.0972 (D1 vs B: +0.29%)
      n^(1/3)|a_-| =   500: E_3ex/mu_0 -> A=-0.8094, B=-0.8638, D1(re=0)=-0.8158 (D1 vs B: +5.56%)
  5b. Positive-r_e 3-ex anomaly at matched kappa_* = 1 (units E_n_bar = k_n^2/(4 m_r)):
         eta k_n/k* |     E3_A     E3_B    E3_D1    E3_C1    E3_C2 |  C1 vs B  kn*reC1
      1.0000    2.0 |  -5.7282  -5.7291  -5.7569  -6.8747  -6.8839 |  -20.00%  +0.0520
      1.0000    5.0 |  -2.2446  -2.2535  -2.2536  -2.5099      --- |  -11.38%  +0.1301
      0.4598    1.5 |  -4.7135  -4.9217  -4.9159  -6.5457      --- |  -33.00%  +0.1741
      0.4598    4.0 |  -1.7303  -1.7981  -1.7951  -2.2427      --- |  -24.73%  +0.4643

[6] CONTINUOUS FESHBACH-WIDTH SWEEP f_ch = 2 R* / r_e^{open} = 0.6855 / s_res (MATCHED kappa_* = 1)
  eta = 1.0000, k_n/kap_* = 10.0, k_n a_BB = 0.01:
      f_ch  s_res |    kap*r_e mr a-^2|E|  E4B/E3B |  E2ex/Enb    P_cl
      0.00    inf | +2.602e-02    5.32906  11.7825 |  -1.25120  0.0000
      0.25   2.74 | +6.815e-03    5.06267   9.9128 |  -1.19397  0.0109
      0.50   1.37 | +2.394e-03    5.00496   9.5892 |  -1.18172  0.0112
      1.00   0.69 | +0.000e+00    4.97372   9.4336 |  -1.17521  0.0099
      2.00   0.34 | -9.086e-04    4.96165   9.3919 |  -1.17275  0.0083
      5.00   0.14 | -1.214e-03    4.95750   9.3792 |  -1.17192  0.0069
       inf   0.00 | -1.276e-03    4.95663   9.3499 |  -1.17175  0.0058
  eta = 0.4598, k_n/kap_* = 5.0, k_n a_BB = 0.01:
      f_ch  s_res |    kap*r_e mr a-^2|E|  E4B/E3B |  E2ex/Enb    P_cl
      0.00    inf | +1.161e-01    3.64723   6.3734 |  -1.30854  0.0000
      0.25   2.74 | +5.173e-02    3.19848   5.1462 |  -1.20371  0.0419
      0.50   1.37 | +2.427e-02    3.03696   4.8226 |  -1.16557  0.0540
      1.00   0.69 | +0.000e+00    2.90569   4.5908 |  -1.13449  0.0612
      2.00   0.34 | -1.571e-02    2.82564   4.4604 |  -1.11555  0.0623
      5.00   0.14 | -2.428e-02    2.78325   4.3969 |  -1.10556  0.0587
       inf   0.00 | -2.683e-02    2.77066   4.3763 |  -1.10260  0.0516

[7] EXACT NARROW-RESONANCE LAWS (IIIa & IIIb) & UNIVERSAL IR SOFT-PHONON RESIDUE LAW
  7a. Narrow-resonance energy E^{(0)} + E^{(2)}(eta) across mass ratios (n_0=1, R*=10^6):
      eta= 0.0451: c_2(eta)=0.279085, (E_2ex-E0)/E2_ana = 1.01095, 1loop_SC/E2_ana = 0.999772
      eta= 0.2500: c_2(eta)=0.514496, (E_2ex-E0)/E2_ana = 1.00347, 1loop_SC/E2_ana = 0.999876
      eta= 0.4598: c_2(eta)=0.588823, (E_2ex-E0)/E2_ana = 1.00234, 1loop_SC/E2_ana = 0.999892
      eta= 1.0000: c_2(eta)=0.654654, (E_2ex-E0)/E2_ana = 1.00157, 1loop_SC/E2_ana = 0.999902
      eta= 4.0000: c_2(eta)=0.699854, (E_2ex-E0)/E2_ana = 1.00116, 1loop_SC/E2_ana = 0.999909
      eta=100.0000: c_2(eta)=0.707089, (E_2ex-E0)/E2_ana = 1.00110, 1loop_SC/E2_ana = 0.999910
  7b. Sub-regime IIIa (mu << Omega_0, n_0=1, R*=10^4): Exact gapless 1-loop vs analytic c_IR(eta) & c_UV_Z(eta):
      eta=0.25, xi/R*= 1.0: Z_SC^-1=2.796682, analytic=2.796790 (rel 3.90e-05)
      eta=0.25, xi/R*=20.0: Z_SC^-1=17.940832, analytic=17.943009 (rel 1.21e-04)
      eta=1.00, xi/R*= 1.0: Z_SC^-1=2.371057, analytic=2.371122 (rel 2.72e-05)
      eta=1.00, xi/R*=20.0: Z_SC^-1=9.427140, analytic=9.428432 (rel 1.37e-04)
      eta=4.00, xi/R*= 1.0: Z_SC^-1=2.255149, analytic=2.255197 (rel 2.11e-05)
      eta=4.00, xi/R*=20.0: Z_SC^-1=7.108429, analytic=7.109378 (rel 1.34e-04)
      Verified exact eta=1 UV coeff: c_UV_Z(1) = (89/49)*sqrt(3/7) = 1.189065 (vs Yoshida's 2*sqrt(3/7) = 1.309307)
  7c. Sub-regime IIIb (Omega_0 << mu): Exact Z - 1/2 = c_med_full(eta) * sqrt(a_BB / R*) vs solve_2ex:
      eta= 0.0451 (R*=1e+13): c_med=0.490662, (Z-0.5)/analytic = 0.999432
      eta= 0.2500 (R*=1e+11): c_med=0.170223, (Z-0.5)/analytic = 0.997289
      eta= 0.4598 (R*=1e+10): c_med=0.180831, (Z-0.5)/analytic = 0.996938
      eta= 1.0000 (R*=1e+10): c_med=0.218424, (Z-0.5)/analytic = 0.999009
      eta= 2.0000 (R*=1e+10): c_med=0.253670, (Z-0.5)/analytic = 0.999218
      eta=20.0000 (R*=1e+10): c_med=0.309580, (Z-0.5)/analytic = 0.999838
  7d. Universal IR Soft-Phonon Law Delta N_soft = (4/pi)(a_BB/xi)(Delta N)^2 I(m_B/m*):
      Weak-coupling C(inf) = 1/(sqrt(2) pi) = 0.225079; Bogoliubov/GPE ratio = 4/pi = 1.273240
      Light impurity (eta=0.01): C_Bog = 0.9871 (log), C_GPE = 1.7766 (spurious eta^-1/2)
      39K broad unitarity (k_n a_BB=0.005): Delta N_soft in [4.62, 13.45] => Z_soft in [1.44e-06, 9.85e-03]
      39K broad unitarity (k_n a_BB=0.015): Delta N_soft in [2.67, 7.77] => Z_soft in [4.24e-04, 6.94e-02]
      39K broad unitarity (k_n a_BB=0.028): Delta N_soft in [1.95, 5.68] => Z_soft in [3.40e-03, 1.42e-01]
      Verified exact 4/pi Bogoliubov/GPE ratio at nonlinear unitarity: 1.273240

[8] EXACT MOBILE LLP-GPE SOLVER, VARIATIONAL BREAKDOWN BOUND, & DMC BENCHMARKS
  8a. Calibrated unitary local potentials (exact 1/a_IB = 0):
         PT: r_e/r_c = 2.000000, R_GPE/r_c = 1.048774, r_e/R_GPE = 1.9070
      Gauss: r_e/r_c = 1.435224, R_GPE/r_c = 0.773535, r_e/R_GPE = 1.8554
         SW: r_e/r_c = 1.000000, R_GPE/r_c = 0.557040, r_e/R_GPE = 1.7952
        SR0: r_e/r_c = -0.000000, R_GPE/r_c = 0.430668, r_e/R_GPE = -0.0000
  8b. Collapse onto R_GPE (NOT r_e!) at delta = R_GPE/xi_bar << 1 vs shape breakdown at delta = 1:
      delta=1.0e-04: PT=-0.82131, Gauss=-0.82169, SR0(r_e=0)=-0.82130 (MYG=-0.81348)
      delta=1.0e-03: PT=-1.65103, Gauss=-1.65102, SR0(r_e=0)=-1.64357 (MYG=-1.53363)
      delta=1.0e+00: PT=-23.22256, Gauss=-22.84912, SR0(r_e=0)=-10.61206 (MYG=-1.07802)
  8c. Rigorous variational breakdown bound R_GPE / a_BB < (16/27) * eta / (1 + eta) (n a_BB^3 = 1e-10):
      eta=   0.25: R_c/a_BB = 0.11852, delta = 2.66e-06 => E_GPE/E_1ex = 0.98439 (MYG 3-term = 0.98366, ratio=1.00075)
      eta=   1.00: R_c/a_BB = 0.29630, delta = 1.05e-05 => E_GPE/E_1ex = 0.97207 (MYG 3-term = 0.97202, ratio=1.00005)
      eta=   4.00: R_c/a_BB = 0.47407, delta = 2.13e-05 => E_GPE/E_1ex = 0.96464 (MYG 3-term = 0.96287, ratio=1.00183)
      eta=10000.00: R_c/a_BB = 0.59253, delta = 2.97e-05 => E_GPE/E_1ex = 0.96051 (MYG 3-term = 0.95747, ratio=1.00317)
  8d. Comparison vs Pena Ardila & Giorgini (2016) DMC Table I (hard-sphere a_BB, zero-range IB, units mu_0):
      mB/mI   na_BB^3 |       DMC |    1-ex  2-ex(B) | GPE(R=aB) GPE(0.3aB)   Rc/aB
        0.0  2.66e-05 |  -0.35(05) |  -0.342   -0.342 |    -0.319     -0.225  0.5925
        0.0  1.00e-06 |  -0.39(01) |  -0.351   -0.351 |    -0.344     -0.244  0.5925
        0.5  2.66e-05 |  -0.47(04) |  -0.520   -0.553 |    -0.552     -0.390  0.3951
        0.5  1.00e-06 |  -0.50(01) |  -0.529   -0.644 |    -0.596     -0.422  0.3951
        1.0  2.66e-05 |  -0.81(05) |  -0.698   -0.748 |    -0.814     -0.577  0.2963
        1.0  1.00e-06 |  -0.99(05) |  -0.707   -0.873 |    -0.881     -0.623  0.2963
        2.0  2.66e-05 |  -1.56(04) |  -1.055   -1.140 |    -1.410     -1.001  0.1975
        2.0  1.00e-06 |  -2.40(50) |  -1.063   -1.347 |    -1.527     -1.078  0.1975

============================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 41.55 s
============================================================================================
```

## Sources

Only sources opened and read directly from their arXiv source distributions are listed below:

1. S. M. Yoshida, S. Endo, J. Levinsen, and M. M. Parish, *Universality of an Impurity in a Bose-Einstein Condensate*, Phys. Rev. X **8**, 011024 (2018), DOI: `10.1103/PhysRevX.8.011024`, [arXiv:1710.02968](https://arxiv.org/abs/1710.02968).
2. P. Massignan, R. Schmidt, G. E. Astrakharchik, A. İmamoglu, M. Zwierlein, J. J. Arlt, and G. M. Bruun, *Polarons in atomic gases and two-dimensional semiconductors*, Rev. Mod. Phys. **98**, 035002 (2026), [arXiv:2501.09618](https://arxiv.org/abs/2501.09618).
3. N. Yegovtsev, G. E. Astrakharchik, P. Massignan, and V. Gurarie, *Exact results for heavy unitary Bose polarons*, Phys. Rev. A **110**, 023310 (2024), DOI: `10.1103/PhysRevA.110.023310`, [arXiv:2311.14313](https://arxiv.org/abs/2311.14313).
4. J. Etrych, G. Martirosyan, A. Cao, C. J. Ho, Z. Hadzibabic, and C. Eigen, *Universal quantum dynamics of Bose polarons*, Phys. Rev. X **15**, 021070 (2025), DOI: `10.1103/PhysRevX.15.021070`, [arXiv:2402.14816](https://arxiv.org/abs/2402.14816).
5. C. Robens, A. Christianen, A. Y. Chuang, H. Q. Bui, Y. Zhang, R. Schmidt, and M. Zwierlein, *Polaronic hybridization of atoms, dimers and trimers in a Bose-Einstein condensate* (2026), [arXiv:2606.20440](https://arxiv.org/abs/2606.20440).
6. P. Wysocki, U. Cavazos Olivas, M. Tylutki, and K. Jachymski, *Effects of interaction range on the mean-field dynamics of Bose polarons* (2026), [arXiv:2606.20020](https://arxiv.org/abs/2606.20020).
7. P. Massignan, N. Yegovtsev, and V. Gurarie, *Universal Aspects of a Strongly Interacting Impurity in a Dilute Bose Condensate*, Phys. Rev. Lett. **126**, 123403 (2021), DOI: `10.1103/PhysRevLett.126.123403`, [arXiv:2011.00846](https://arxiv.org/abs/2011.00846).
8. N. Yegovtsev, P. Massignan, and V. Gurarie, *Strongly interacting impurities in a dilute Bose condensate*, Phys. Rev. A **106**, 033305 (2022), DOI: `10.1103/PhysRevA.106.033305`, [arXiv:2201.04295](https://arxiv.org/abs/2201.04295).
9. N. Yegovtsev and V. Gurarie, *Effective mass and interaction energy of heavy Bose polarons at unitarity*, Phys. Rev. A **108**, L051301 (2023), DOI: `10.1103/PhysRevA.108.L051301`, [arXiv:2305.14638](https://arxiv.org/abs/2305.14638).
10. N.-E. Guenther, R. Schmidt, G. M. Bruun, V. Gurarie, and P. Massignan, *Mobile impurity in a Bose-Einstein condensate and the orthogonality catastrophe*, Phys. Rev. A **103**, 013317 (2021), DOI: `10.1103/PhysRevA.103.013317`, [arXiv:2004.07166](https://arxiv.org/abs/2004.07166).
11. Z.-Y. Shi, S. M. Yoshida, M. M. Parish, and J. Levinsen, *Impurity-Induced Multibody Resonances in a Bose Gas*, Phys. Rev. Lett. **121**, 243401 (2018), DOI: `10.1103/PhysRevLett.121.243401`, [arXiv:1807.09948](https://arxiv.org/abs/1807.09948).
12. J. Levinsen, L. A. Peña Ardila, S. M. Yoshida, and M. M. Parish, *Quantum Behavior of a Heavy Impurity Strongly Coupled to a Bose Gas*, Phys. Rev. Lett. **127**, 033401 (2021), DOI: `10.1103/PhysRevLett.127.033401`, [arXiv:2102.06368](https://arxiv.org/abs/2102.06368).
13. L. A. Peña Ardila and S. Giorgini, *Bose polaron problem: Effect of mass imbalance on binding energy*, Phys. Rev. A **94**, 063640 (2016), DOI: `10.1103/PhysRevA.94.063640`, [arXiv:1610.02203](https://arxiv.org/abs/1610.02203).
14. R. Schmidt and T. Enss, *Self-stabilized Bose polarons*, SciPost Phys. **13**, 054 (2022), DOI: `10.21468/SciPostPhys.13.3.054`, [arXiv:2102.13616](https://arxiv.org/abs/2102.13616).
15. A. Christianen, J. I. Cirac, and R. Schmidt, *Bose polaron and the Efimov effect: A Gaussian-state approach*, Phys. Rev. A **105**, 053302 (2022), DOI: `10.1103/PhysRevA.105.053302`, [arXiv:2108.03175](https://arxiv.org/abs/2108.03175).
16. A. Christianen, J. I. Cirac, and R. Schmidt, *Phase diagram for strong-coupling Bose polarons*, SciPost Phys. **16**, 067 (2024), DOI: `10.21468/SciPostPhys.16.3.067`, [arXiv:2306.09075](https://arxiv.org/abs/2306.09075).
17. F. Grusdt, N. Mostaan, E. Demler, and L. A. Peña Ardila, *Impurities and polarons in bosonic quantum gases: a review on recent progress*, Rep. Prog. Phys. **88**, 066401 (2025), DOI: `10.1088/1361-6633/add94b`, [arXiv:2410.09413](https://arxiv.org/abs/2410.09413).

## Comparison with known results

- **Prior Physics Commons submissions:** GitHub API searches of `OpenRSI-Foundation/physics-commons` for `PC-3353`, `[PC-3353]`, and `PC-003353` returned zero earlier submissions for this problem.
- **Yoshida, Endo, Levinsen, and Parish (PRX 2018 [`1710.02968`]):** We reproduce their Table I at $\eta = 1$ to $<0.1\%$ ($\lambda_0 = 1986.123$ vs `1986.126`; $|a_-| = 2466.9$ vs `2467` and $1353.5$ vs `1354`; $m a_-^2|E_-| = 9.9133$ vs `9.913` and $9.9501$ vs `9.950`; $E_{4B}/E_{3B} = 9.350$ vs `9.35` and $9.435$ vs `9.43`) and their 3-excitation benchmark at $n^{1/3}|a_-| = 100$ ($E/\mu_0 = -1.080$ and $-1.100$). We extend and revise three of their central conclusions: (i) their equal-mass universality conjecture rested on comparing only $r_e < 0$ (**A**) and $r_e = 0$ (**B**); broad single-channel potentials with $r_e > 0$ (**C1**, **C2**) violate their universal $E_{4B}/E_{3B} \approx 9.4$ by $+24.9\%$ ($11.78$) and shift the 3-excitation polaron energy by $-20.0\%$ at $\eta = 1, k_n/\kappa_* = 2.0$ even at $k_n r_e = +0.052$; (ii) we generalize their narrow-resonance energy and residue to arbitrary $\eta$ and finite $a_{BB}$, solving their open footnote 6 with explicit $c_{\rm IR}(\eta)$ (IIIa) and $c_{\rm med}(\eta)$ (IIIb), and correcting their $\eta = 1$ UV residue coefficient from $2\sqrt{3/7}$ to $\frac{89}{49}\sqrt{3/7}$; (iii) we prove why their finite-$N$ truncated basis misses the true $\xi/R^*$ IR scaling.
- **Massignan, Yegovtsev, Gurarie, and Astrakharchik (PRL 2021 [`2011.00846`], PRA 2022 [`2201.04295`], PRA 2023 [`2305.14638`], PRA 2024 [`2311.14313`]) & Guenther et al. (PRA 2021 [`2004.07166`]):** Our radial LLP-GPE solver reproduces their 3-term asymptotic expansion to $<0.3\%$ at $\delta \sim 10^{-5}$ and confirms their finding that $R_{\rm GPE}$—not $r_e$—controls the local GPE regime (demonstrated explicitly via `SR0` with $r_e = 0$). Going beyond their static/mean-field analysis, we derive the dilute-limit mass-ratio-dependent variational breakdown threshold $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$ where LLP-GPE is strictly beaten by a single quantum excitation, and prove that quantum Bogoliubov soft-phonon dressing modifies the GPE residue exponent by the exact factor $4/\pi$ at $\eta \to \infty$ while replacing LLP-GPE's spurious $\eta^{-1/2}$ divergence at small $\eta$ by logarithmic $\ln(2/\eta)$ scaling.
- **Shi et al. (PRL 2018 [`1807.09948`]) & Levinsen, Peña Ardila, Yoshida, and Parish (PRL 2021 [`2102.06368`]):** We reproduce their static-impurity blockade threshold $a^*/|r_{\rm eff}| = 3.14269$ (`3.1426`) and match their unitary static QMC fit $0.36\ln(0.019 n^{1/3} a_{BB})$ within $2.5\text{–}7.4\%$ across $n^{1/3} a_{BB} \in [10^{-3}, 0.068]$ in the Bogoliubov 2-excitation Anderson model ($r_{\rm eff} = -3 a_{BB}$). Our variational bound $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$ rigorously locates their qualitative $r_0 \lesssim a_{BB}$ quantum-blockade criterion and extends it to mobile impurities.
- **Peña Ardila and Giorgini (PRA 2016 [`1610.02203`]):** Section 8d directly compares 1-ex, 2-ex (**B**), and mobile LLP-GPE against their DMC Table I across $m_B/m_I \in \{0, 0.5, 1, 2\}$ and $n a_{BB}^3 \in \{2.66\times 10^{-5}, 10^{-6}\}$. For zero-range $V_{IB}$ and hard-sphere $V_{BB}$, LLP-GPE with $R_{\rm GPE} = 0.3 a_{BB}$ falls well above DMC ($-0.244$ vs $-0.39(1)$ at $m_B/m_I=0$, $-0.623$ vs $-0.99(5)$ at $m_B/m_I=1$), directly illustrating the variational breakdown for $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$; at $m_B/m_I = 0.5$, the small excess binding of Bogoliubov 1-ex ($-0.529$) relative to hard-sphere DMC ($-0.50(1)$) reflects the absence of hard-sphere short-range $V_{BB}$ exclusion in the Bogoliubov Hamiltonian.
- **Christianen, Cirac, and Schmidt (PRA 2022 [`2108.03175`], SciPost Phys. 2024 [`2306.09075`]):** Their Gaussian-state phase diagram revealed cooperative polaronic collapse for light impurities ($\eta \ll 1$) governed by $a_{BB}/L_U$ (boson–boson range $r_{BB} \sim L_U$) for single-channel Gaussian $V_{IB}$ ($r_e > 0$). Our results complement theirs by showing why single-channel $r_e > 0$ potentials exhibit strongly enhanced 3B/4B binding ($+39\%$ to $+60\%$ in $E_{4B}/E_{3B}$ for $\eta \le 0.46$) compared to two-channel models at matched $\kappa_*$, and by quantifying the independent closed-channel blockade suppression ($+4.2\%$ to $+40.1\%$ at $r_e = 0$ for $^6$Li–$^{133}$Cs) that stabilizes the polaron against cluster formation near narrower resonances.
- **Etrych et al. (PRX 2025 [`2402.14816`]), Massignan et al. (RMP 2026 [`2501.09618`]), Robens et al. ([`2606.20440`]), & Wysocki et al. ([`2606.20020`]):** Our universal IR soft-phonon law predicts $\Delta N_{\rm soft} \in [2.0, 13.5]$ across the Cambridge $^{39}$K range $k_n a_{BB} \in [0.005, 0.028]$, consistent with the broad non-quasiparticle unitary spectra in Etrych et al., while our Feshbach-width sweep and mass-ratio tables give direct, testable predictions for the narrower resonances, mass-imbalanced mixtures ($^{40}$K–$^{87}$Rb, $^{40}$K–$^{23}$Na, $^6$Li–$^{133}$Cs), and residue measurements highlighted as open in Etrych et al. Sec. VIII and Massignan et al. RMP Sec. X.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-108 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
