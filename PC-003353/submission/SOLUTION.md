# PC-003353: Microscopic Scales Governing a Mobile Bose Polaron at Unitarity

## Result

For a single mobile impurity of mass $m_I$ immersed in a dilute, weakly repulsive three-dimensional Bose–Einstein condensate (boson mass $m_B$, density $n_0$, scattering length $a_{BB} > 0$, healing length $\xi = (8\pi n_0 a_{BB})^{-1/2}$, $n_0 a_{BB}^3 \ll 1$) at $T=0$ tuned to impurity–boson unitarity ($1/a_{IB} = 0$), fixing $(n_0, \eta \equiv m_I/m_B)$ **does not** yield a single universal scaling form across microscopic interactions, nor do $(a_{BB}, \kappa_*)$ suffice uniformly across all short-range potentials.

We separate **(A) the results directly derived analytically or computed numerically within our tested model families and truncations** from **(B) a proposed (conjectural) six-regime classification** synthesizing those calculations with published quantum Monte Carlo (QMC) and Gaussian-state benchmarks. Throughout, explicit counterexamples among the solved models establish the **necessity** of additional microscopic scales ($r_e$, $R^*$, $R_{\rm GPE}$, $r_{BB}$, UV potential shape); **sufficiency** of any reduced parameter set is tested *only* within the solved model classes and approximations and is not proven for arbitrary microscopic potentials or all-body ($N \to \infty$) correlations.

---

### A. Directly Derived and Computed Results

All numerical results below are reproduced by `/workspace/submission/PC-003353/verify.py` (104.75 s, exit code 0) across six unitary impurity–boson models—two-channel Feshbach (**A**, $r_e = -2R^* < 0$), zero-range with sharp 3B/4B UV cutoff (**B**, $r_e = R^* = 0$), single-channel Yamaguchi and Gaussian separable potentials (**C1**, **C2**, $r_e > 0$), and hybrid two-channel separable potentials tuned to exact $r_e = 0$ (**D1**, **D2**, $r_e = 0, R^* > 0$)—together with two purely repulsive finite-range boson–boson potentials (`yam`, `gauss`) and four local unitary potentials (`PT`, `Gauss`, `SW`, `SR0`) in mobile LLP-GPE. All production grids are audited against refined grids in Section `[10]` of `verify.py` (discretization errors $\le 0.041\%$ in 4-body $E_{4B}/E_{3B}$ even at $\eta = 6/133$ and $0.004\%$ at $\eta = 1$, $\le 0.002\%$ in 3-excitation $E_{3\text{ex}}$ and $\le 0.005\%$ in $Z_{3\text{ex}}$, $\le 0.008\%$ in mobile Regime IV $E$ and $Z$, and $0.017\%$ in mobile LLP-GPE at $\delta = 10^{-4}$):

1. **Positive effective range ($r_e > 0$) breaks equal-mass few-body and many-body $(a_{BB}, \kappa_*)$ universality—in both $E$ and $Z$—far earlier than $r_e \le 0$ models.**
   - *Vacuum 3-body and 4-body ($a_{BB}=0$):* At $\eta = 1$, $|a_-|/|r_e|$ drops $20\times$ from $2466.89$ (**A**) to $125.49$ (**C1**) and $123.42$ (**C2**), and $700\times$ at $\eta = 2.5$ ($3.585\times 10^6$ vs $5162.89$). Directly refuting the equal-mass model independence of $E_{4B}^{(0)}/E_{3B}^{(0)} \approx 9.4$ conjectured from comparing only **A** and **B** in Yoshida et al. (PRX 2018), models **C1** and **C2** yield $E_{4B}^{(0)}/E_{3B}^{(0)} = 11.7850$ and $11.7829$ at $\eta = 1$ (**$+24.91\%$** above **B**'s $9.4350$), rising to **$+38.79\%$** at $\eta = 40/87$ ($^{40}$K–$^{87}$Rb) and **$+60.76\%$** at $\eta = 6/133$ ($^6$Li–$^{133}$Cs).
   - *Many-body 2-excitation ($k_n a_{BB} = 0.01$) and 3-excitation ($a_{BB} = 0$) in BOTH $E$ and $Z$:* Extracting the exact 3-excitation null eigenvector (verified via Hellmann–Feynman Tan contact $C_{\rm Tan} = -8\pi m_r \partial E_{3\text{ex}}/\partial(1/a_{IB})$ to $3.0\times 10^{-8}$) yields $E_{3\text{ex}}$, $Z_{3\text{ex}}$, $P_{\rm closed}^{(3\text{ex})}$, and $C_{\rm Tan}^{(3\text{ex})}$ for all six models. At matched $\kappa_* = 1$, $\eta = 1$, $k_n/\kappa_* = 2.0$ ($k_n r_e^{\rm C1} = +0.052 \ll 1$), the three $r_e = 0$ models (**B**, **D1**, **D2**) agree within $0.07\%$ in $E_{3\text{ex}}$ ($-5.729$ vs $-5.725$) and $0.3\%$ in $Z_{3\text{ex}}$ ($0.000364\text{–}0.000365$), while **A** ($r_e < 0$) sits $0.72\%$ shallower ($-5.688$, $Z_{3\text{ex}} = 0.000374$, mirroring its $-0.89\%$ shallower vacuum tetramer); by contrast, **C1** and **C2** are **$19.98\%$ deeper** in $E_{3\text{ex}}$ ($-6.874/-6.875$) and suffer a **$-51.23\%$ collapse** in $Z_{3\text{ex}}$ ($0.000178$)—even though their 2-excitation residues $Z_{2\text{ex}}$ agreed within $0.06\%$! At $\eta = 1, k_n/\kappa_* = 5.0$, **C1/C2** shift $E_{3\text{ex}}$ by $-11.36\%$ and $Z_{3\text{ex}}$ by $-23.91\%$; at $\eta = 40/87, k_n/\kappa_* = 1.5$, **C1** shifts $E_{3\text{ex}}$ by $-32.96\%$ and $Z_{3\text{ex}}$ by **$-60.61\%$** (with a $6.8\%$ UV-shape split between **C1** and **C2** in $Z_{3\text{ex}}$). In 2-excitation at finite $k_n a_{BB} = 0.01$, all six models are likewise compared in both $E_{2\text{ex}}$ and $Z_{2\text{ex}}$: at $\eta = 6/133, k_n/\kappa_* = 1.5$, $Z_{2\text{ex}}$ ranges from $0.0446$ (**A**, $-49.4\%$ vs **B**) through $0.0881$ (**B**) and $0.0921/0.0918$ (**D1/D2**) to $0.1417/0.1341$ (**C1/C2**, $+60.8\%$ vs **B**).
   - *Explicitly tested vs untested scope for $Z$:* Our calculations establish **violation** of $(a_{BB}, \kappa_*)$ universality for $Z$ at 1-ex, 2-ex ($a_{BB} > 0$), and 3-ex ($a_{BB} = 0$). Because our 3-excitation solver sets $a_{BB} = 0$ (where the exact $N \to \infty$ residue vanishes by the bosonic orthogonality catastrophe, so $Z_{3\text{ex}}$ measures fixed-$N$ UV/tetramer sensitivity rather than the converged finite-$a_{BB}$ IR residue) and we perform no $N \ge 4$ finite-$a_{BB}$ calculation, **sufficiency of $(a_{BB}, \kappa_*)$ for the true all-body residue $Z$ in the asymptotic Efimov window remains untested beyond $N \le 2$ ($a_{BB} > 0$) and $N = 3$ ($a_{BB} = 0$)**.

2. **Controlled isolation of resonance channel structure ($R^*$) at matched $(\kappa_*, r_e = 0)$ and exact $O(k_n R^*)$ cancellation.**
   - Every two-channel variational state obeys the exact identity $P_{\rm closed} = \frac{R^*}{4\pi} C_{\rm Tan}$ and residue upper bound $Z \le 1 - \frac{R^*}{4\pi} C_{\rm Tan}$ (verified across 1-, 2-, and 3-ex).
   - Comparing **B** ($R^*=0, r_e=0$) with **D1/D2** ($R^*>0, r_e=0$) proves analytically that linear $O(k_n R^*)$ terms cancel identically in both $E$ and $Z$ between open-channel UV suppression ($-r_e^{\rm open}$) and closed-channel dimer weight ($+2R^*$), so resonance channel structure enters independently of both $\kappa_*$ and $r_e$ at **$O((k_n R^*)^2)$**: in 1-excitation ($a_{BB}=0$),
     $$\frac{\delta E}{|E_0|} = +c_{R^2}(k_n R^*)^2, \qquad \frac{\delta Z}{Z_0} = -c_{R^2}(k_n R^*)^2,$$
     with $c_{R^2}^{\rm D1} = \frac{16}{27}\big(\frac{2}{3\pi}\big)^{2/3} = 0.210828$ and $c_{R^2}^{\rm D2} = \frac{\pi}{6}\big(\frac{2}{3\pi}\big)^{2/3} = 0.186282$.
   - At $\eta = 6/133$ and $r_e = 0$, pure channel structure shifts vacuum $E_{4B}/E_{3B}$ by **$+10.34\%$** (**D1** vs **B**) and shifts the 2-excitation polaron ($k_n a_{BB} = 0.01$) by $+4.24\%$ in $E$ ($-17.0\%$ in $Z$) at $k_n R^* = 0.185$ up to **$+40.13\%$ in $E$ and $+16.8\%$ in $Z$** at $k_n R^* = 3.701$ while **D1** and **D2** stay within $2.0\%$ of each other. At $\eta = 1$ in 3-excitation ($n^{1/3}|a_-| = 500$, $k_n R^* = 0.664$), pure channel structure at $r_e = 0$ splits **D1** from **B** by **$+5.49\%$ in $E_{3\text{ex}}$ and $+2.92\%$ in $Z_{3\text{ex}}$** ($P_{\rm closed} = 26.81\%$).

3. **Directly computed quantitative breakdown contours across the six tested models (no un-derived heuristic cutoffs).**
   Rather than positing heuristic thresholds, we compute the exact parameter values where cross-model deviations reach explicit relative tolerances ($1\%$, $5\%$, $10\%$) within our six tested models:
   - *Two-body effective-range 1-ex contour ($a_{BB} = 0$):* From $\delta E/|E_0| = -0.198822\,(k_n r_e)$ and $\delta Z/Z_0 = +0.099411\,(k_n r_e)$, a **$1\%$ ($5\%$) shift in $E_{1\text{ex}}$** occurs at **$k_n |r_e| = 0.0503$ ($0.2515$)**, and a **$5\%$ shift in $Z_{1\text{ex}}$** at **$k_n |r_e| = 0.5030$**.
   - *Isolated $R^*$ 1-ex contour at $r_e = 0$:* A **$1\%$ ($5\%$) shift in $E_{1\text{ex}}$ and $Z_{1\text{ex}}$** occurs at **$k_n R^* = 0.218$ ($0.487$)** for **D1** and **$0.232$ ($0.518$)** for **D2**.
   - *Continuous Feshbach-width contour ($f_{\rm ch} = 2R^*/r_e^{\rm open} = 0.6855/s_{\rm res}$, matched $\kappa_* = 1$):* At $\eta = 1$, $E_{4B}/E_{3B}$ already exceeds Model **B** by **$+5.01\%$ at $\kappa_* r_e = +0.00682$** ($f_{\rm ch} = 0.25$, $s_{\rm res} = 2.74$), by **$+11.48\%$ at $\kappa_* r_e = +0.01415$** ($f_{\rm ch} = 0.10$, $s_{\rm res} = 6.85$), and by **$+24.91\%$ at $\kappa_* r_e = +0.02602$** ($f_{\rm ch} = 0$, $s_{\rm res} = \infty$). At $\eta = 40/87$, $+5\%$ occurs at $\kappa_* r_e = +0.0243$ ($f_{\rm ch} = 0.50$, $s_{\rm res} = 1.37$, $+5.00\%$) and reaches $+38.79\%$ at $f_{\rm ch} = 0$.
   - *Mass-ratio 3B/4B and UV-shape contours across $\eta \in [0.0451, 2.5]$:* Comparing **A** ($r_e < 0$) vs **B** ($r_e = 0$), deviations in both $m_r a_-^2|E_{3B}|$ and $E_{4B}/E_{3B}$ stay below $5\%$ for $\eta \ge 0.4598$ ($-4.61\%$ in 3B, $-4.65\%$ in 4B) and exceed $5\%$ by $\eta = 0.35$ ($-8.17\%$ in 3B, $-6.03\%$ in 4B). For single-channel $r_e > 0$ (**C1** vs **B**), 3B deviations exceed $5\%$ already at $\eta = 1.0$ ($+7.12\%$, falling to $+2.48\%$ at $\eta = 1.5$), while 4B exceeds $+24.91\%$ at $\eta = 1.0$. Independent UV form-factor shape splitting (**C1** Yamaguchi vs **C2** Gaussian at matched $\kappa_*$) crosses **$1\%$ near $\eta \approx 0.46$** ($+1.01\%$ in 3B, $+1.59\%$ in 4B at $\kappa_* r_e = +0.116$) and reaches **$5\%$ near $\eta \approx 0.15$** ($+5.22\%$ in 3B, $+4.91\%$ in 4B at $\kappa_* r_e = +0.355$).

4. **Closed-form arbitrary-$\eta$ narrow-resonance theory ($n_0^{1/3} R^* \gg 1$) resolving both finite-$a_{BB}$ sub-regimes (IIIa and IIIb) and correcting Yoshida et al. (2018) Eq. (16).**
   - Energy through $O((n_0 R^{*3})^{-1/4})$: $E = -\Omega_0 + \frac{c_2(\eta)}{m_r}\big(\frac{\pi n_0}{64 R^{*5}}\big)^{1/4}$ with $\Omega_0 = \frac{1}{m_r}\sqrt{\pi n_0/R^*}$, $c_2(\eta) = \sqrt{\gamma/(1+\gamma)}$, $\gamma(\eta) = \frac{\eta(2+\eta)}{(1+\eta)^2}$ (verified to $<1.1\%$ against `solve_2ex` and $<0.03\%$ against exact 1-loop across $\eta \in [6/133, 100]$).
   - *Sub-regime IIIa ($\mu \ll \Omega_0$, i.e. $1 \ll n_0^{1/3} R^* \ll (n_0^{1/3} a_{BB})^{-2}$):* Gapless 1-loop inverse residue $Z_{\rm SC}^{-1} = 2 - c_{\rm UV}^Z(\eta)(64\pi n_0 R^{*3})^{-1/4} + 2 c_{\rm IR}(\eta)\frac{\xi}{R^*}$ with $c_{\rm UV}^Z(\eta) = \frac{\gamma^2+5}{(1+\gamma)^2}\sqrt{\frac{\gamma}{1+\gamma}}$ and $c_{\rm IR}(\eta) = \frac{1}{2\pi}\big(\frac{1+\eta}{\eta}\big)^2 I\!\big(\frac{1+2\eta}{2\eta(1+\eta)}\big)$ (verified to $<1.4\times 10^{-4}$ across $\eta \in \{0.25, 1, 4\}$). At $\eta = 1$, $c_{\rm UV}^Z(1) = \frac{89}{49}\sqrt{\frac{3}{7}} = 1.189065$, correcting a $9.2\%$ UV-derivative omission in Yoshida et al. (2018) Eq. (16) ($2\sqrt{3/7} = 1.309307$). All-phonon exponentiation gives $Z \simeq \frac{1}{2}\exp\!\big[-c_{\rm IR}(\eta)\frac{\xi}{R^*}\big]$ ($>0$ for every $a_{BB} > 0$, vanishing only as $a_{BB} \to 0$).
   - *Sub-regime IIIb ($\Omega_0 \ll \mu$, i.e. $n_0^{1/3} R^* \gg (n_0^{1/3} a_{BB})^{-2}$):* Retaining both normal ($u_k^2$) and anomalous ($v_k^2$) Bogoliubov self-energies yields $Z = \frac{1}{2} + c_{\rm med}(\eta)\sqrt{a_{BB}/R^*}$ with exact integral $c_{\rm med}(\eta) = J_{\rm tot}(\eta)/(\pi m_r \sqrt{2})$ (verified to $<0.31\%$ against `solve_2ex` across $\eta \in [6/133, 20]$).

5. **Universal IR soft-phonon residue law and illustrative (non-spectral) equilibrium estimate for broad resonances.**
   - Coupling long-wavelength ($k \lesssim \xi^{-1}$) Bogoliubov density modes via $\Delta N = -\partial E/\partial\mu$ yields $\Delta N_{\rm soft} = \frac{4}{\pi}\frac{a_{BB}}{\xi}(\Delta N)^2 I(m_B/m^*)$ and $Z \simeq Z_{\rm UV}\exp(-\Delta N_{\rm soft})$.
   - This reproduces weak-coupling Bogoliubov perturbation theory $Z = 1 - C(\eta)a^2/(a_{BB}\xi)$ (Christensen, Levinsen, and Bruun 2015) to machine precision across all $\eta$, recovers Sub-regime IIIa's $c_{\rm IR}(\eta)\xi/R^*$ identically, proves that quantum Bogoliubov dressing exceeds classical GPE's $-\ln Z_{\rm GPE}$ by the exact factor $4/\pi = 1.273240$ at $\eta \to \infty$ (both in weak coupling and at nonlinear unitarity), and shows that as $\eta \to 0$, Bogoliubov dressing grows only logarithmically as $\frac{\ln(2/\eta)-1}{\sqrt{2}\pi}$ whereas mobile LLP-GPE spuriously diverges as $\eta^{-1/2}$.
   - *Illustrative equilibrium ground-state estimate (NOT a spectral calculation):* Assuming a unitary broad-resonance energy scaling $E = -f_{\rm eff} n_0^{2/3}/m_B$ with external/assumed ranges $f_{\rm eff} \in [5.405, 8.030]$ (spanning 1-ex to DMC/3-ex) and $m^*/m_B \in [1.5, 2.5]$, the equilibrium soft-phonon factor evaluates to $\Delta N_{\rm soft} \in [4.62, 13.45]$ ($e^{-\Delta N_{\rm soft}} \in [1.4\times 10^{-6}, 9.9\times 10^{-3}]$) at $k_n a_{BB} = 0.005$ and $\Delta N_{\rm soft} \in [1.95, 5.68]$ ($e^{-\Delta N_{\rm soft}} \in [3.4\times 10^{-3}, 0.142]$) at $k_n a_{BB} = 0.028$. Because this relies on assumed $(f_{\rm eff}, m^*)$ and computes neither the spectral function $A(0,\omega)$ nor the real-time coherence $C(t)$ on the experimental timescale $t \sim t_n \ll \hbar/\mu$ ($\mu/E_n = \frac{4}{3\pi}k_n a_{BB} \in [0.0021, 0.0119]$), it is strictly a qualitative equilibrium expectation—**not** a quantitative account of the spectra observed in Etrych et al. (PRX 2025), who themselves note (Sec. VIII) that $Z$ cannot be quantitatively extracted from their measurements.

6. **Mobile-impurity Regime IV calculation: direct repulsive $V_{BB}(a_{BB}, r_{BB})$ quantum blockade (3-body & variationally exact 2-excitation).**
   - Solving the exact mobile 3-body Faddeev equation ($N_B = 2$ + mobile impurity of mass $\eta$) with short-range $V_{IB}$ ($r_I = 0.01\,a_{BB}$) and purely repulsive finite-range $V_{BB}(a_{BB}, r_{BB})$ (`yam` with $r_{BB}/a_{BB} \in \{1.5, 2.0, 3.0\}$ and `gauss` with $r_{BB}/a_{BB} \in \{1.273, 2.257\}$) shows that impurity mobility *reduces* the blockade threshold $a^*(\eta)/a_{BB}$ monotonically: for `yam` ($r_{BB}=1.5\,a_{BB}$), $a^*/a_{BB}$ drops from $19.480$ at $\eta=10^5$ (approaching Levinsen et al.'s static zero-range limit $20.0$) to $18.687$ ($\eta=20$), $17.740$ ($\eta=10$), $15.693$ ($\eta=5$), and $10.555$ ($\eta=2$), while increasing $r_{BB}/a_{BB}$ to $3.0$ reduces $a^*/a_{BB}$ by $8\text{–}12\%$ ($17.853$ at $\eta=10^5$, $13.782$ at $\eta=5$). Moreover, at $\eta = 2$, sufficiently soft repulsion (`yam` $r_{BB}=3.0\,a_{BB}$ and `gauss` $r_{BB}=2.257\,a_{BB}$) exhibits **complete mobile blockade breakdown** (`no-cross` in Section `[8a]`): scanning $\kappa_d \in [0.03, 5]/a_{BB}$ yields $\min(\lambda_{\max}-1) = +0.0019 > 0$ (`yam(3.0)`) and $+0.0018 > 0$ (`gau(2.26)`), so the mobile 3-body trimer never unbinds into the atom–dimer continuum once $r_{BB}/a_{BB}$ exceeds a mass-ratio-dependent threshold. For two-channel Anderson Model **A**, $a^*(\eta)/|r_{\rm eff}|$ smoothly bridges Shi et al.'s exact static threshold $3.14269$ ($\eta \to \infty$) down to $2.02956$ ($\eta = 2$) and $1.19861$ ($\eta = 1$, matching Yoshida et al. footnote 3's $a_*/|a_-| = 4.86\times 10^{-4}$ to $0.03\%$).
   - Solving the variationally exact mobile 2-excitation unitary polaron with Hartree-gapped excited bosons and explicit direct repulsive $V_{BB}(a_{BB}, r_{BB})$ (verified by Hellmann–Feynman $C_{\rm Tan}$ to $3.1\times 10^{-9}$) across $\eta \in \{2, 5, 20, 10^4\}$ and $n^{1/3} a_{BB} \in \{0.003, 0.010, 0.030\}$ reveals two mobile-impurity effects: (i) varying $r_{BB}/a_{BB}$ from $1.5$ to $3.0$ shifts mobile $E_{2\text{ex}}$ by $-0.21\%$ to $-0.54\%$ at $n^{1/3} a_{BB} = 0.003$ and by $-1.91\%$ ($\eta = 10^4$) to **$-4.25\%$** ($\eta = 2$, where `yam(3.0)` has crossed the blockade-breakdown threshold) at $n^{1/3} a_{BB} = 0.030$ (and shifts $Z_{2\text{ex}}$ by up to $-2.95\%$); (ii) replacing direct $V_{BB}$ by a matched-$a^*(\eta)$ two-channel Anderson proxy agrees within $0.8\text{–}1.4\%$ in $E$ at $n^{1/3} a_{BB} = 0.003$, but deviates by **$+13.1\%$ to $+15.5\%$** at $n^{1/3} a_{BB} = 0.030$ because matching $a^*$ induces a large negative two-body $r_e = -2 R^* \sim -6\,a_{BB}$ and $11\text{–}12\%$ closed-channel occupation absent in single-channel blockade.

7. **Mobile LLP-GPE collapse onto $R_{\rm GPE}$ (not $r_e$), shape breakdown at $R_{\rm GPE} \sim \bar{\xi}$, and rigorous dilute-limit variational breakdown bound.**
   - Solving the radial mobile LLP-GPE (converged to $0.017\%$ at $N=4800$) for four unitary local potentials (`PT`, `Gauss`, `SW`, and shape-resonant `SR0` tuned to exact $1/a_{IB}=0, r_e=0$) confirms collapse onto $R_{\rm GPE} = 4\pi/\int d^3r\,|\psi_0(r)|^4$ at $\delta = R_{\rm GPE}/\bar{\xi} = 10^{-4}$ within $0.0005\%$ between `PT` and `Gauss` and **$0.11\%$** (`<0.12%`) against `SR0` despite $r_e = 0$ vs $2 r_c$ (clarifying that mean-field self-stabilization—attributed to $r_e$ for nodeless potentials in Schmidt and Enss 2022—is universally governed by $R_{\rm GPE}$), versus $>54\%$ potential-shape breakdown at $\delta = 1$.
   - Comparing the LLP-GPE coherent state with the 1-excitation trial state on the *same* full quartic contact-boson Hamiltonian proves rigorously that in the dilute limit $n_0 a_{BB}^3 \to 0$, LLP-GPE strictly violates the 1-excitation variational upper bound whenever
     $$\frac{R_{\rm GPE}}{a_{BB}} < \frac{16}{27}\frac{\eta}{1+\eta}$$
     ($0.5926$ at $\eta \to \infty$, $0.2963$ at $\eta = 1$, $0.1975$ at $\eta = 0.5$), extending the static $r_0 \lesssim a_{BB}$ blockade criterion of Levinsen et al. (2021) rigorously to mobile impurities.

---

### B. Proposed Six-Regime Synthesis (Conjectural Classification)

Combining the directly derived/computed results of Part A with published static QMC (Levinsen et al. 2021; Yegovtsev et al. 2024) and light-impurity Gaussian-state studies (Christianen et al. 2024) motivates the following **conjectured six-regime classification**. Asymptotic conditions in column 2 are derived analytically or directly linked to the model-spread contours in Result A.3; the **sufficiency** of the listed minimal parameters in columns 3–4 is **conjectured** beyond our tested model families and excitation truncations, and Regime VIb (cluster collapse) is explicitly open and not calculated here:

| Regime | Asymptotic Parameter Domain (see Result A.3 for tested-model contours) | Conjectured Minimal Parameters for $E$ (at fixed $n_0, \eta$) | Conjectured Minimal Parameters for $Z$ & Quasiparticle Status | Basis & Scope |
|---|---|---|---|---|
| **I. Asymptotic Efimov-Universal Window** | $k_n |r_e| \ll 1$, $k_n R^* \ll 1$, $\kappa_* |r_e| \ll 1$ (requires $\eta \gtrsim 1$ for $r_e \le 0$ or $f_{\rm ch} \gtrsim 0.5$; fails even at $\eta=1$ for $r_e > 0$ in 4B/3-ex), $R_{\rm GPE}/a_{BB} \lesssim \frac{16}{27}\frac{\eta}{1+\eta}$ | $(a_{BB}, \kappa_*)$ [or $(a_{BB}, a_-)$] | $(a_{BB}, \kappa_*)$ (conjectured); IR soft-phonon law gives $Z \simeq Z_{\rm UV} e^{-\Delta N_{\rm soft}} > 0$ for $a_{BB} > 0$ | **Tested models (A, B, D1, D2):** 1-, 2-ex ($a_{BB}>0$), 3-ex ($a_{BB}=0$); sufficiency for all-body $Z$ and general potentials **untested / conjectured** |
| **II. Finite-Range / Positive-$r_e$ & Light-Impurity Breakdown** | Violation of $\kappa_*|r_e| \ll 1$, $k_n|r_e| \ll 1$, or $k_n R^* \ll 1$ (in our 6 models: already at $\eta=1$ for single-channel $r_e > 0$, or $\eta \lesssim 0.45$ for $r_e < 0$, or $k_n R^* \gtrsim 0.2$ at $r_e = 0$) | $(a_{BB}, \kappa_*, r_e)$ plus independent $R^*$ and/or UV form-factor shape at larger $\kappa_*|r_e|$, $k_n R^*$, or small $\eta$ | $(a_{BB}, \kappa_*, r_e, R^*, \text{UV shape})$; $Z_{3\text{ex}}$ drops $-51\%$ to $-61\%$ for $r_e>0$ at $k_n r_e \sim 0.05\text{–}0.17$ | **Directly computed here** across all 6 models (**A, B, C1, C2, D1, D2**) in 3B, 4B, 1-ex, 2-ex ($a_{BB}>0$), and 3-ex ($a_{BB}=0$) |
| **IIIa. Narrow Feshbach Resonance ($\mu \ll \Omega_0$)** | $1 \ll n_0^{1/3} R^* \ll (n_0^{1/3} a_{BB})^{-2}$, $\Omega_0 = \frac{1}{m_r}\sqrt{\pi n_0/R^*}$, $\mu = 4\pi a_{BB} n_0/m_B$ | $R^*$ alone through $O((n_0 R^{*3})^{-1/4})$ | $(R^*, a_{BB})$ via $Z \simeq \frac{1}{2}\exp[-c_{\rm IR}(\eta)\xi/R^*]$; sharp ($Z \approx \frac{1}{2}$) if $\xi/R^* \ll c_{\rm IR}^{-1}$ | **Derived analytically** here (arbitrary $\eta$, 1-loop + Bloch–Nordsieck IR resummation) and verified numerically |
| **IIIb. Ultra-Narrow Resonance ($\Omega_0 \ll \mu$)** | $n_0^{1/3} R^* \gg (n_0^{1/3} a_{BB})^{-2}$ | $R^*$ (leading $-\Omega_0$) plus $(R^*, a_{BB})$ at $O(\sqrt{a_{BB}/R^*})$ | $(R^*, a_{BB})$ via $Z = \frac{1}{2} + c_{\rm med}(\eta)\sqrt{a_{BB}/R^*}$ (strictly sharp, $Z > \frac{1}{2}$) | **Derived analytically** here (arbitrary $\eta$) and verified against `solve_2ex` to $<0.31\%$ |
| **IV. Single-Channel Quantum Blockade** | $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$ with heavy/moderate $\eta$ (no shallow Efimov trimer on scale $a_{BB}$) | $(a_{BB}, r_{BB})$ via mobile blockade scale $a^*(\eta; a_{BB}, r_{BB})$ | $(a_{BB}, r_{BB})$ plus IR soft-phonon dressing $Z \simeq Z_{\rm UV} e^{-\Delta N_{\rm soft}}$ | **Mobile 3B & 2-ex direct-$V_{BB}$ computed here** (plus mobile bound $\frac{16}{27}\frac{\eta}{1+\eta}$); all-body $N\to\infty$ $\ln(n^{1/3}a_{BB})$ scaling rests on **static QMC** (Levinsen et al. 2021) |
| **V. Local Macroscopic Mean-Field (LLP-GPE)** | $\frac{16}{27}\frac{\eta}{1+\eta} \ll \frac{R_{\rm GPE}}{a_{BB}}$ and $a_{BB}(n_0 a_{BB}^3)^{1/4} \ll R_{\rm GPE} \ll \bar{\xi}$ (weak Efimov clustering) | $(a_{BB}, R_{\rm GPE})$ — **not** $r_e$ and **not** $\kappa_*$ | $(a_{BB}, R_{\rm GPE})$; $Z \simeq Z_{\rm UV} e^{-\Delta N_{\rm soft}}$ with $\Delta N_{\rm soft} \propto (R_{\rm GPE}/a_{BB})^{2/3}(n_0 a_{BB}^3)^{-1/6}$ | **Mobile LLP-GPE computed here** (4 potentials incl. `SR0`) + Bogoliubov $4/\pi$ factor; beyond-mean-field $N\to\infty$ validity relies on static DMC (Yegovtsev et al. 2024) |
| **VIa. Long-Range / LDA** | $R_{\rm GPE} \gtrsim \bar{\xi}$ | Full shape of $V_{IB}(r)$ (LDA integrals) | Macroscopic cloud ($Z \ll 1$, non-universal in $V_{IB}$) | **Computed here** via mobile LLP-GPE ($>54\%$ shape breakdown at $\delta=1$) + Yegovtsev et al. (2024) static LDA |
| **VIb. Light-Impurity Cluster Collapse** | $\eta \ll 1$ and small $a_{BB}/r_{BB}$ (cooperative Efimov cluster instability) | Full $(V_{IB}, V_{BB}, r_{BB})$ (cluster ground state) | Polaron becomes metastable or unstable against deeply bound cluster | **Open / literature conjecture** (Christianen et al. 2024; **not calculated here**) |

## Claim

partial result

## Which open part

This work addresses the open question of **PC-003353** restated in Massignan et al., Rev. Mod. Phys. **98**, 035002 (2026) (Secs. III.J and X), Grusdt et al., Rep. Prog. Phys. **88**, 066401 (2025), and Etrych et al., Phys. Rev. X **15**, 021070 (2025) (Sec. VIII): *at fixed boson density $n_0$ and mass ratio $\eta = m_I/m_B$, what additional microscopic parameters are needed to predict the energy $E$ and, when a quasiparticle exists, the residue $Z$ of the attractive unitary Bose polaron, and when do $(a_{BB}, \kappa_*)$ suffice versus when $r_e$, $R^*$, $R_{\rm GPE}$, resonance channel structure, $r_{BB}$, or higher-body short-distance correlations enter independently?*

**What is established here:**
- Converged numerical solutions of the 3-body STM, 4-body Faddeev-type, 1-, 2- ($a_{BB} > 0$), and 3-excitation ($a_{BB} = 0$) equations returning **both $E$ and $Z$** (plus $P_{\rm closed}$ and $C_{\rm Tan}$) across all six unitary models (**A, B, C1, C2, D1, D2**), together with directly computed quantitative model-spread contours ($1\%$, $5\%$, $10\%$) across $\eta \in [6/133, 2.5]$ and Feshbach width $f_{\rm ch}$.
- A variationally exact **mobile-impurity Regime IV** study solving both the 3-body blockade threshold $a^*(\eta; a_{BB}, r_{BB})$ and the 2-excitation many-body polaron ($E$ and $Z$) with explicit purely repulsive finite-range $V_{BB}(a_{BB}, r_{BB})$ versus a matched-$a^*(\eta)$ Anderson proxy across $\eta \in [2, 10^5]$.
- Exact closed-form narrow-resonance $E$ and $Z$ at arbitrary $\eta$ in both finite-$a_{BB}$ sub-regimes (IIIa and IIIb, correcting Yoshida et al. 2018 Eq. 16), exact 1-excitation linear $r_e$ and quadratic $R^*$ ($r_e=0$) slopes in $E$ and $Z$, the exact inequality $Z \le 1 - \frac{R^*}{4\pi} C_{\rm Tan}$, the IR soft-phonon law $\Delta N_{\rm soft}$ (with exact $4/\pi$ Bogoliubov-vs-GPE factor), and the dilute-limit mobile LLP-GPE variational breakdown bound $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$.

**What remains open (and why the claim is `partial result`):**
- **Sufficiency beyond tested models and $N \le 3$ truncations:** Our calculations prove *necessity* of $r_e$, $R^*$, $R_{\rm GPE}$, $r_{BB}$, and UV shape via explicit counterexamples, but do not prove *sufficiency* of the conjectured minimal parameter sets for arbitrary local/multi-channel van der Waals potentials or all-body ($N \to \infty$) correlations.
- **All-body residue $Z$ at finite $a_{BB} > 0$:** Our 3-excitation solver evaluates $Z_{3\text{ex}}$ at $a_{BB} = 0$ (diagnosing UV/tetramer sensitivity at fixed truncation $N=3$, where the true $N \to \infty$ residue vanishes), while our finite-$a_{BB}$ solvers truncate at $N \le 2$ excitations; thus sufficiency of $(a_{BB}, \kappa_*)$ for the exact all-body residue $Z$ at $a_{BB} > 0$ remains untested beyond $N \le 2$ ($a_{BB}>0$) and $N = 3$ ($a_{BB}=0$).
- **All-body Regime IV, Regime VIb cluster collapse, and real-time spectral functions:** Our mobile Regime IV calculation is restricted to $N \le 2$ Hartree-gapped excitations (all-body $N \to \infty$ scaling still relies on static QMC), the light-impurity cluster-collapse phase boundary (Regime VIb, Christianen et al. 2024) is not computed here, and we do not compute full many-body spectral functions $A(0, \omega)$ or real-time Ramsey signals $C(t)$ at finite $t \sim t_n$ for direct spectral comparison with Etrych et al. (2025).

## Derivation

Throughout, we set $\hbar = 1$ and $m_B = 1$, so $m_I = \eta$, reduced mass $m_r = \frac{\eta}{1+\eta}$, dimer mass $M_d = 1 + \eta$, Fermi momentum $k_n = (6\pi^2 n_0)^{1/3}$, $\mu_0 = \frac{k_n^2}{2 m_B}$, $\bar{E}_n = \frac{k_n^2}{4 m_r}$, Bogoliubov chemical potential $\mu = 4\pi a_{BB} n_0$, healing length $\xi = (8\pi n_0 a_{BB})^{-1/2}$, and Bogoliubov dispersion $E_k = \sqrt{\epsilon_k(\epsilon_k + 2\mu)}$ with $\epsilon_k = k^2/2$, $u_k^2 = \frac{1}{2}[(\epsilon_k+\mu)/E_k + 1]$, $v_k^2 = u_k^2 - 1$.

### 1. Unified Six-Model Two-Channel + Separable Form-Factor Framework

To disentangle three-body Efimov physics ($\kappa_*$), two-body effective range ($r_e$), and resonance channel structure ($R^*$), we consider the unified Hamiltonian
$$\hat{H} = \sum_{\mathbf{k}} E_k \beta_{\mathbf{k}}^\dagger \beta_{\mathbf{k}} + \sum_{\mathbf{p}} \frac{p^2}{2\eta} c_{\mathbf{p}}^\dagger c_{\mathbf{p}} + \sum_{\mathbf{P}} \left(\frac{P^2}{2(1+\eta)} + \nu_0\right) d_{\mathbf{P}}^\dagger d_{\mathbf{P}} + g \sum_{\mathbf{k},\mathbf{p}} \chi\!\left(\left|\mathbf{k} - \frac{\mathbf{k}+\mathbf{p}}{1+\eta}\right|\right)\!\left[d_{\mathbf{k}+\mathbf{p}}^\dagger c_{\mathbf{p}} b_{\mathbf{k}} + \text{h.c.}\right]$$
where $b_{\mathbf{k}} = \sqrt{n_0}\,\delta_{\mathbf{k},0} + u_k \beta_{\mathbf{k}} - v_k \beta_{-\mathbf{k}}^\dagger$, $d_{\mathbf{P}}^\dagger$ is the closed-channel molecular dimer with resonance range $R^* = \frac{\pi}{m_r^2 g^2} \ge 0$, and $\chi(q)$ is a normalized short-range form factor ($\chi(0) = 1$). Taking $R^* \to 0$ ($g \to \infty$ at fixed $a_{IB}$) eliminates the closed channel and yields a single-channel separable interaction with form factor $\chi(q)$.

Renormalizing $\nu_0$ to the two-body scattering length $a_{IB}$ gives the vacuum inverse $T$-matrix $\tau_0^{-1}(z) = \frac{1}{g^2}(z - \nu_0) - \int \frac{d^3q}{(2\pi)^3} \frac{\chi(q)^2}{z - q^2/(2 m_r)}$ at $z = -\kappa^2/(2 m_r) \le 0$:
$$\frac{2\pi}{m_r}\tau_0^{-1}\!\left(-\frac{\kappa^2}{2m_r}\right) = \begin{cases} a_{IB}^{-1} - R^*\kappa^2 - \kappa, & \text{Models A ($R^*>0$, $r_e = -2R^*$) and B ($R^*=0$, sharp UV cutoff $\Lambda$, $r_e=0$)}, \\ a_{IB}^{-1} - R^*\kappa^2 - \kappa\,\frac{1+\kappa/(2\beta)}{(1+\kappa/\beta)^2}, & \text{Models C1 ($R^*=0$, $r_e = \frac{3}{\beta}$) and D1 ($r_e = \frac{3}{\beta} - 2R^*$)}, \\ a_{IB}^{-1} - R^*\kappa^2 - \kappa\,\operatorname{erfcx}(\kappa/\beta), & \text{Models C2 ($R^*=0$, $r_e = \frac{4}{\sqrt{\pi}\beta}$) and D2 ($r_e = \frac{4}{\sqrt{\pi}\beta} - 2R^*$)}, \end{cases}$$
corresponding to $\chi_{\rm C1/D1}(q) = (1 + q^2/\beta^2)^{-1}$ (Yamaguchi) and $\chi_{\rm C2/D2}(q) = e^{-q^2/(2\beta^2)}$ (Gaussian). Expanding at small $\kappa$ yields $\frac{2\pi}{m_r}\tau_0^{-1} = a_{IB}^{-1} - \kappa + \frac{1}{2} r_e \kappa^2 - c_3 \kappa^3 + O(\kappa^4)$ with $r_e = r_e^{\rm open} - 2R^*$. Choosing $2R^* = r_e^{\rm open}$ in **D1** and **D2** enforces $r_e = 0$ identically while retaining an active closed channel ($R^* > 0$), isolating channel structure from both $\kappa_*$ and $r_e$. For van der Waals Feshbach resonances ($r_e^{\rm open} \simeq 2.789\,R_{\rm vdW}$, $s_{\rm res} = \bar{a}/R^* \simeq 0.956\,R_{\rm vdW}/R^*$), the ratio $f_{\rm ch} \equiv 2R^*/r_e^{\rm open} \simeq 0.6855/s_{\rm res}$ interpolates **D1** smoothly from broad single-channel **C1** ($f_{\rm ch} = 0$) through exact $r_e = 0$ ($f_{\rm ch} = 1$) to pure two-channel **A** ($f_{\rm ch} \to \infty$).

### 2. Three-Body STM, Four-Body Faddeev-Type, and 1-, 2-, 3-Excitation Equations (Including Exact $Z_{3\text{ex}}$)

At unitarity ($1/a_{IB} = 0$), the 3-body ($N_B=2$ + impurity) ground trimer $E_{3B}^{(0)} = -\kappa_*^2/(2 m_r)$ and $a_-$ satisfy the s-wave STM equation
$$-\tau_0^{-1}\!\left(E - \frac{k^2}{2}, -\mathbf{k}\right)\gamma(k) = \int_0^\infty \frac{q^2 dq}{2\pi^2}\, K_{3B}(k, q; E)\,\gamma(q), \quad K_{3B}(k,q;E) = \frac{1}{2}\int_{-1}^1 du\,\frac{\chi(p_1)\chi(p_2)}{E - \frac{k^2+q^2}{2m_r} - \frac{kq u}{\eta}},$$
with $p_1 = |\mathbf{q} + c\mathbf{k}|$, $p_2 = |\mathbf{k} + c\mathbf{q}|$, $c = (1+\eta)^{-1}$, and Efimov exponent $s_0$ solving $s_0\cosh(\frac{\pi}{2}s_0) = \frac{2}{\sin(2\phi_0)}\sinh(\phi_0 s_0)$, $\phi_0 = \arcsin\frac{1}{1+\eta}$, $\lambda_0 = e^{\pi/s_0}$. The vacuum 4-body ($N_B=3$ + impurity, $L=0$) tetramer equation for $\gamma(k_1, k_2, x = \hat{\mathbf{k}}_1\cdot\hat{\mathbf{k}}_2)$ reads
$$-\tau_0^{-1}\!\left(E - \frac{k_1^2+k_2^2}{2}, -\mathbf{k}_1-\mathbf{k}_2\right)\gamma(k_1, k_2, x) = \int \frac{d^3q}{(2\pi)^3}\left[\frac{\chi(p_1)\chi(p_2)\,\gamma(k_1, q, \hat{\mathbf{k}}_1\cdot\hat{\mathbf{q}})}{E - \frac{k_1^2+k_2^2+q^2}{2} - \frac{|\mathbf{k}_1+\mathbf{k}_2+\mathbf{q}|^2}{2\eta}} + (k_1 \leftrightarrow k_2)\right],$$
discretized on a two-panel log–Gauss–Legendre radial grid plus polar ($x$) and azimuthal ($\phi$) quadrature.

For the many-body polaron, we expand the variational state in $N \le 2$ (finite $a_{BB} \ge 0$, retaining both normal $u_k$ and anomalous $v_k$ Bogoliubov couplings) and $N \le 3$ ($a_{BB} = 0$) excitations:
$$|\Psi\rangle = \left[\alpha_0 c_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} \alpha_{\mathbf{k}} c_{-\mathbf{k}}^\dagger \beta_{\mathbf{k}}^\dagger + \frac{1}{2}\sum_{\mathbf{k}_1,\mathbf{k}_2} \alpha_{\mathbf{k}_1\mathbf{k}_2} c_{-\mathbf{k}_1-\mathbf{k}_2}^\dagger \beta_{\mathbf{k}_1}^\dagger \beta_{\mathbf{k}_2}^\dagger + \dots\right]|\mathrm{BEC}\rangle + \left[\tilde{\gamma}_0 d_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} \tilde{\gamma}_{\mathbf{k}} d_{-\mathbf{k}}^\dagger \beta_{\mathbf{k}}^\dagger + \frac{1}{2}\sum_{\mathbf{k}_1,\mathbf{k}_2} \tilde{\gamma}_{\mathbf{k}_1\mathbf{k}_2} d_{-\mathbf{k}_1-\mathbf{k}_2}^\dagger \beta_{\mathbf{k}_1}^\dagger \beta_{\mathbf{k}_2}^\dagger\right]|\mathrm{BEC}\rangle.$$
Eliminating the open-channel amplitudes $\alpha$ with $\gamma = g\tilde{\gamma}$ gives the Hermitian Schur-complement functional $\langle\Psi|\hat{H}-E|\Psi\rangle = -\langle v|X_{\rm raw}(E)|v\rangle$, where in the packed orthonormal measure $\|v\|^2 = |\gamma_0|^2 + \sum_{\mathbf{k}}|\gamma_{\mathbf{k}}|^2 + \frac{1}{2}\sum_{\mathbf{k}_1,\mathbf{k}_2}|\gamma_{\mathbf{k}_1\mathbf{k}_2}|^2$. For $N=3$, Sylvester diagonal preconditioning $S X_{\rm raw}(E) S$ preserves the exact zero crossing $E_0$ of $\lambda_{\max}$ and yields the exact null eigenvector $v = S w$ of $X_{\rm raw}(E_0)$ (`res < 1e-9`). By the Hellmann–Feynman envelope theorem $\langle\Psi|\Psi\rangle = \langle v|\frac{d X_{\rm raw}}{dE}(E_0)|v\rangle$, we obtain directly in BOTH 2-excitation and 3-excitation:
$$Z = \frac{|\alpha_0|^2}{\langle v|\frac{d X_{\rm raw}}{dE}|v\rangle}, \qquad P_{\rm closed} = \frac{m_r^2 R^*}{\pi}\frac{\|v\|^2}{\langle v|\frac{d X_{\rm raw}}{dE}|v\rangle}, \qquad C_{\rm Tan} = 4 m_r^2 \frac{\|v\|^2}{\langle v|\frac{d X_{\rm raw}}{dE}|v\rangle},$$
where $\alpha_0 = \sqrt{n_0} v_0 / E_0$ at $a_{BB}=0$ (and $\alpha_0 = (\sqrt{n_0}v_0 - \sum_{\mathbf{k}} v_k \chi(m_r k)\gamma_{\mathbf{k}})/E_0$ at $a_{BB}>0$ in 2-ex). Because $Z + P_{\rm closed} + P_{\rm open,\ge 1} = 1$, every truncation satisfies the exact identity and inequality
$$P_{\rm closed} = \frac{R^*}{4\pi} C_{\rm Tan} \quad \Longrightarrow \quad Z \le 1 - \frac{R^*}{4\pi} C_{\rm Tan}.$$
In Section 5a of `verify.py`, we verify the 3-excitation eigenvector norm and contact directly against finite-difference differentiation $-8\pi m_r \partial E_{3\text{ex}}/\partial(1/a_{IB})$ to $2.99\times 10^{-8}$.

### 3. Exact 1-Excitation Linear $r_e$ Slope, Linear $R^*$ Cancellation, and Quadratic $O((k_n R^*)^2)$ Law

In the 1-excitation ideal-BEC ($a_{BB}=0$) unitary equation $\tau_0^{-1}(E) = n_0/E$ with $E = -\kappa^2/(2 m_r)$ and $\kappa_0 = (4\pi n_0)^{1/3} = (2/3\pi)^{1/3} k_n$:
1. *Leading effective-range shift:* Expanding $\frac{2\pi}{m_r}\tau_0^{-1} = -\kappa + \frac{1}{2} r_e \kappa^2 + O(\kappa^3)$ gives $\kappa = \kappa_0(1 + \frac{1}{6} r_e \kappa_0)$ and mass-ratio-independent linear slopes
   $$\frac{\delta E}{|E_0|} = -\frac{1}{3}\left(\frac{2}{3\pi}\right)^{1/3}(k_n r_e) \approx -0.198822\,(k_n r_e), \qquad \frac{\delta Z}{Z_0} = +\frac{1}{6}\left(\frac{2}{3\pi}\right)^{1/3}(k_n r_e) \approx +0.099411\,(k_n r_e),$$
   around $E_0 = -(4\pi n_0)^{2/3}/(2 m_r)$ and $Z_0 = 2/3$. Thus a $1\%$ ($5\%$) shift in $E_{1\text{ex}}$ occurs at $k_n |r_e| = 0.0503$ ($0.2515$).
2. *Linear channel cancellation and exact $O((k_n R^*)^2)$ law at $r_e = 0$:* Because $\frac{d\tau_0^{-1}}{dE} = \frac{m_r^2}{2\pi}(\kappa^{-1} - r_e^{\rm open} + 2R^* + O(\kappa))$, matching $2R^* = r_e^{\rm open}$ (**D1/D2** vs **B**) cancels $O(k_n R^*)$ identically in both $E$ and $Z$ even when $P_{\rm closed}$ is large. Expanding $\frac{2\pi}{m_r}\tau_0^{-1} = -\kappa - c_3 R^{*2}\kappa^3 + O(\kappa^4)$ at $r_e = 0$ gives $c_3^{\rm D1} = 8/9$ (Yamaguchi, $\beta = \frac{3}{2R^*}$) and $c_3^{\rm D2} = \pi/4$ (Gaussian, $\beta = \frac{2}{\sqrt{\pi} R^*}$), yielding $\kappa^3(1 + c_3 R^{*2}\kappa^2) = \kappa_0^3$ and
   $$\frac{\delta E}{|E_0|} = +\frac{2 c_3}{3}\left(\frac{2}{3\pi}\right)^{2/3}(k_n R^*)^2, \qquad \frac{\delta Z}{Z_0} = -\frac{2 c_3}{3}\left(\frac{2}{3\pi}\right)^{2/3}(k_n R^*)^2,$$
   giving $+0.210828\,(k_n R^*)^2$ (**D1**) and $+0.186282\,(k_n R^*)^2$ (**D2**)—verified to $<1\%$ against `solve_1ex`!

For single-channel $r_e > 0$ potentials (**C1**, **C2**), $+\frac{1}{2}r_e \kappa^2 > 0$ *reduces* $|\tau_0^{-1}|$ at large momenta, enhancing the attractive 3-body and 4-body exchange kernels relative to two-channel $r_e = -2R^* < 0$ (**A**), where $-R^*\kappa^2 < 0$ suppresses them. This produces the $20\times$ ($\eta=1$) to $700\times$ ($\eta=2.5$) shrinkage of $|a_-|/|r_e|$, the $+24.9\%$ to $+60.8\%$ tetramer deepening, and the $-20\%$ ($E_{3\text{ex}}$) / $-51\%$ ($Z_{3\text{ex}}$) anomaly at $\eta=1, k_n/\kappa_*=2.0$.

### 4. Asymptotic Narrow-Resonance Theory ($n_0^{1/3} R^* \gg 1$) at Arbitrary $\eta$ and Finite $a_{BB} > 0$

In the narrow-resonance limit $g = \sqrt{\pi/(m_r^2 R^*)} \to 0$ at fixed $\Omega_0 \equiv g\sqrt{n_0} = \frac{1}{m_r}\sqrt{\pi n_0 / R^*}$, the condensate hybridizes $|c_{\mathbf{0}}\rangle$ and $|d_{\mathbf{0}}\rangle$ into $|-, \mathbf{0}\rangle = \frac{1}{\sqrt{2}}(|c_{\mathbf{0}}\rangle - |d_{\mathbf{0}}\rangle)$ at $E^{(0)} = -\Omega_0$ ($Z^{(0)} = 1/2$). At finite momentum $\mathbf{k}$, the $2\times 2$ bare hybrid Hamiltonian has eigenvalues $E_\pm(k) = \bar{\epsilon}_k \pm \sqrt{(\Delta\epsilon_k)^2 + \Omega_0^2}$ with $\bar{\epsilon}_k = \frac{1+2\eta}{4\eta(1+\eta)} k^2 \equiv \frac{k^2}{2 m_{\rm hyb}}$, $\Delta\epsilon_k = \frac{k^2}{4\eta(1+\eta)}$, and phonon emission vertices $g M_-(k) = \frac{g}{\sqrt{2}}(u_k\sin\theta_k - v_k\cos\theta_k)$, $g M_+(k) = \frac{g}{\sqrt{2}}(u_k\cos\theta_k + v_k\sin\theta_k)$, $\sin^2\theta_k = \frac{1}{2}(1 - \Delta\epsilon_k/\sqrt{\Delta\epsilon_k^2+\Omega_0^2})$.

- **Second-order UV energy ($O(g^2)$, arbitrary $\eta$):** Evaluating the renormalized 1-loop integral at $a_{BB}=0$ with $k = (2 m_r\Omega_0)^{1/2} y$ and $\gamma(\eta) = \frac{\eta(2+\eta)}{(1+\eta)^2}$ yields
  $$E_{\rm narrow} = -\frac{1}{m_r}\sqrt{\frac{\pi n_0}{R^*}} + \frac{c_2(\eta)}{m_r}\left(\frac{\pi n_0}{64 R^{*5}}\right)^{1/4}, \qquad c_2(\eta) = \sqrt{\frac{\gamma(\eta)}{1+\gamma(\eta)}}.$$
- **Sub-regime IIIa ($\mu \ll \Omega_0 \Leftrightarrow 1 \ll n_0^{1/3} R^* \ll (n_0^{1/3} a_{BB})^{-2}$):** Evaluating the gapless 1-loop self-energy on-shell at $\omega = -\Omega_0$, splitting $-\partial_\omega \Sigma_{--}(-\Omega_0) = \Delta N_{\rm IR} + \Delta N_{\rm UV}$, and adding the $|-\rangle$–$|+\rangle$ mixing shift $\frac{\Sigma_{dd}(-\Omega_0)-\Sigma_{cc}(-\Omega_0)}{2\Omega_0}$ gives
  $$Z_{\rm SC}^{-1} = 2 - \frac{\gamma^2 + 5}{(1+\gamma)^2}\sqrt{\frac{\gamma}{1+\gamma}}\frac{1}{(64\pi n_0 R^{*3})^{1/4}} + 2 c_{\rm IR}(\eta)\frac{\xi}{R^*},$$
  with $c_{\rm IR}(\eta) = \frac{1}{2\pi}\big(\frac{1+\eta}{\eta}\big)^2 I\!\big(\frac{1+2\eta}{2\eta(1+\eta)}\big)$ and exact closed-form integral
  $$I(\alpha) = \int_0^\infty \frac{x\,dx}{\sqrt{x^2+2}\,(\sqrt{x^2+2}+\alpha x)^2} = \frac{1}{\sqrt{2}(1-\alpha^2)}\left[1 - \frac{2\alpha}{\sqrt{|1-\alpha^2|}}\begin{cases}\arctan\sqrt{\frac{1-\alpha}{1+\alpha}}, & 0 \le \alpha < 1, \\ \operatorname{arctanh}\sqrt{\frac{\alpha-1}{\alpha+1}}, & \alpha > 1,\end{cases}\right]$$
  ($I(0) = 1/\sqrt{2}$, $I(1) = 1/(3\sqrt{2})$). At $\eta = 1$ ($\gamma = 3/4$), our UV coefficient is $\frac{89}{49}\sqrt{\frac{3}{7}} = 1.189065$, correcting Yoshida et al. (2018) Eq. (16) ($2\sqrt{3/7} = \frac{98}{49}\sqrt{\frac{3}{7}}$, which omitted the UV contribution of $-\partial_\omega \Sigma_{dd}$). Multi-phonon Bloch–Nordsieck exponentiation gives $Z \simeq \frac{1}{2}\exp\!\big[-c_{\rm IR}(\eta)\frac{\xi}{R^*}\big]$ ($>0$ for every $a_{BB} > 0$). Finite-$N$ truncated bases miss $\xi/R^*$ because an artificial truncation gap $\Delta_{\rm trunc}^{(2)} = (1-c_2(\eta))\frac{1}{m_r}(\frac{\pi n_0}{64 R^{*5}})^{1/4}$ cuts off the IR integral at $k_{\rm cut} \gg \xi^{-1}$.
- **Sub-regime IIIb ($\Omega_0 \ll \mu \Leftrightarrow n_0^{1/3} R^* \gg (n_0^{1/3} a_{BB})^{-2}$):** Here $E_k \sim \mu \gg \Omega_0$ gaps out IR radiation, and the in-medium detuning $\Delta_{\rm tot} = \Sigma_{dd}(0) - \Sigma_{cc}(0) = \frac{g^2}{\pi^2\xi} J_{\rm tot}(\eta) > 0$ shifts the $2\times 2$ hybridization to
  $$Z = \frac{1}{2} + c_{\rm med}(\eta)\sqrt{\frac{a_{BB}}{R^*}}, \qquad c_{\rm med}(\eta) = \frac{J_{\rm tot}(\eta)}{\pi m_r\sqrt{2}}, \quad J_{\rm tot}(\eta) = \int_0^\infty dx\left[m_r - \frac{x u^2(x)}{s + x/\eta} + \frac{x v^2(x)}{s + x/(1+\eta)}\right],$$
  with $s = \sqrt{x^2+2}$, $u^2, v^2 = \frac{1}{2}(\frac{x^2+1}{x s}\pm 1)$. Retaining the anomalous $v_k^2$ term $\Sigma_{cc}(0)$ is essential (omitting it reverses the sign at small $\eta = 6/133$).

### 5. Universal IR Soft-Phonon Residue Law and Equilibrium Scope

For any mobile polaron with core size $\ell_{\rm core} \ll \xi$, effective mass $m^*$, and thermodynamic excess boson number $\Delta N = -\frac{\partial E}{\partial\mu} = -\frac{m_B}{4\pi a_{BB}}\frac{\partial E}{\partial n_0}$, long-wavelength density fluctuations $\delta\hat{n}_{\mathbf{k}} = \sqrt{n_0}(u_k-v_k)(\beta_{\mathbf{k}}+\beta_{-\mathbf{k}}^\dagger)$ couple with effective vertex $V_{\rm IR}(k) = -\frac{4\pi a_{BB}}{m_B}\Delta N\sqrt{n_0}\sqrt{\epsilon_k/E_k}$. Integrating the coherent soft-phonon occupation $\Delta N_{\rm soft} = \int \frac{d^3k}{(2\pi)^3}\frac{|V_{\rm IR}(k)|^2}{(E_k + k^2/(2m^*))^2}$ gives
$$\Delta N_{\rm soft} = \frac{4}{\pi}\frac{a_{BB}}{\xi}(\Delta N)^2\,I\!\left(\frac{m_B}{m^*}\right), \qquad Z \simeq Z_{\rm UV}\exp(-\Delta N_{\rm soft}).$$
This single expression reproduces weak-coupling Bogoliubov perturbation theory $C(\eta) = \frac{1}{\pi}\big(\frac{1+\eta}{\eta}\big)^2 I(1/\eta)$ (Christensen, Levinsen, and Bruun 2015), recovers Sub-regime IIIa's $c_{\rm IR}(\eta)\xi/R^*$, proves the exact factor $\frac{\Delta N_{\rm soft}}{-\ln Z_{\rm GPE}} = \frac{4}{\pi} = 1.273240$ at $\eta \to \infty$ (both at weak coupling and at nonlinear unitarity), and replaces LLP-GPE's spurious $\eta^{-1/2}$ light-impurity divergence by logarithmic growth $C_{\rm Bog}(\eta) \sim \frac{\ln(2/\eta)-1}{\sqrt{2}\pi}$.

For a broad-resonance unitary polaron whose short-distance energy scales as $E = -f_{\rm eff} n_0^{2/3}/m_B$, $\Delta N = \frac{f_{\rm eff}}{6\pi n_0^{1/3} a_{BB}}$ yields $\Delta N_{\rm soft} = \frac{2\sqrt{2}}{9\pi^{5/2}} f_{\rm eff}^2 I(m_B/m^*)(n_0 a_{BB}^3)^{-1/6}$. Evaluating this formula at $k_n a_{BB} \in [0.005, 0.028]$ for assumed ranges $f_{\rm eff} \in [5.405, 8.030]$ and $m^*/m_B \in [1.5, 2.5]$ gives $\Delta N_{\rm soft} \in [1.95, 13.45]$ ($e^{-\Delta N_{\rm soft}} \in [1.4\times 10^{-6}, 0.142]$). Crucially, this is an **equilibrium ground-state ($t \gg \hbar/\mu$) order-of-magnitude estimate** sensitive to the assumed $(f_{\rm eff}, m^*)$; it does not compute the injection spectrum $A(0, \omega)$ or Ramsey coherence $C(t)$ at $t \sim t_n \ll \hbar/\mu$ ($\mu/E_n \in [0.0021, 0.0119]$) measured in Etrych et al. (PRX 2025).

### 6. Mobile-Impurity Regime IV: Direct Repulsive $V_{BB}(a_{BB}, r_{BB})$ Faddeev & 2-Excitation Equations

To test Regime IV for a **mobile** impurity ($\eta < \infty$) rather than relying solely on static benchmarks, we incorporate an explicit purely repulsive separable boson–boson potential $V_{BB}(\mathbf{q}, \mathbf{q}') = +\lambda_B \chi_B(q)\chi_B(q')$ ($\lambda_B > 0$), with vacuum inverse $T$-matrix
$$\tau_{BB}^{-1}(-p^2) = \frac{1}{4\pi}\left[\frac{1}{a_{BB}} - p\,f_B(p/\beta_B)\right], \qquad f_B(x) = \begin{cases} \frac{1+x/2}{(1+x)^2} & (\text{Yamaguchi, } r_{BB} = \frac{3}{\beta_B} \ge \frac{3}{2}a_{BB}), \\ \operatorname{erfcx}(x) & (\text{Gaussian, } r_{BB} = \frac{4}{\sqrt{\pi}\beta_B} \ge \frac{4}{\pi}a_{BB}), \end{cases}$$
which is strictly positive for all $p \ge 0$ (no spurious two-boson bound states).

In the mobile 3-body ($N_B=2$ + impurity of mass $\eta$) Faddeev equations, eliminating the $(BB)$-pair + spectator-impurity amplitude $\eta_{\mathbf{P}}$ ($\mathbf{P} = \mathbf{k}_1 + \mathbf{k}_2$) by exact Schur complement yields the Hermitian operator acting on the $(IB)$-dimer + spectator-boson amplitude $\gamma_{\mathbf{k}}$:
$$\tau_{IB}^{-1}\!\left(E - \frac{k^2}{2m_{\rm sp, B}}\right)\gamma(k) - \int \frac{d^3q}{(2\pi)^3} K_{\rm ex}(k,q;E)\gamma(q) - 2\int \frac{d^3P}{(2\pi)^3} K_{\rm mix}(k,P;E)\,\tau_{BB}\!\left(E - \frac{2+\eta}{4\eta}P^2\right) \int \frac{d^3q}{(2\pi)^3} K_{\rm mix}(q,P;E)\gamma(q) = 0,$$
where $K_{\rm mix}(k,P;E) = \frac{1}{2}\int_{-1}^1 du\,\frac{\chi_I(|\mathbf{P}-m_r\mathbf{k}|)\chi_B(|\mathbf{P}/2-\mathbf{k}|)}{E - \frac{P^2}{2m_r} - k^2 + P k u}$. Setting $E = E_d$ (the exact two-body dimer energy) and solving the resulting symmetric generalized eigenvalue problem yields the exact mobile blockade threshold $a^*(\eta; a_{BB}, r_{BB})$ (with small physical $V_{IB}$ range $r_I = 0.01\,a_{BB}$ to ensure strict UV convergence as $k_{\max} \to \infty$).

Embedding the same exact Schur complement over $\eta_{\mathbf{P}}$ into the 2-excitation variational ansatz on the Hartree-gapped bare-boson Hamiltonian $\hat{H}_{\rm HF} = \sum_{\mathbf{k}\neq 0}(\frac{k^2}{2}+\mu_B)b_{\mathbf{k}}^\dagger b_{\mathbf{k}} + \frac{\mathbf{p}_I^2}{2\eta} + \hat{V}_{IB} + \frac{1}{2}\sum_{\mathbf{k}_i\neq 0} V_{BB} b^\dagger b^\dagger b b$ (with $\mu_B = 4\pi a_{BB} n_0$) yields a closed-form, variationally exact mobile 2-excitation solver for both $E$ and $Z$ (verified by Hellmann–Feynman $C_{\rm Tan} = -8\pi m_r \partial E/\partial(1/a_{IB})$ to $3.14\times 10^{-9}$), directly comparing finite-range direct $V_{BB}$ (`yam` $r_{BB} = 1.5, 3.0\,a_{BB}$; `gauss` $r_{BB} = 1.273\,a_{BB}$) against a matched-$a^*(\eta)$ two-channel Anderson proxy across $\eta \in \{2, 5, 20, 10^4\}$.

### 7. Rigorous Variational Breakdown Bound for Mobile LLP-GPE

On the full contact-boson Hamiltonian $\hat{H}_{\rm full} = \hat{H}_I + \hat{H}_B^{(0)} + \hat{V}_{IB} + \frac{g_B}{2}\int d^3r\,\psi^\dagger\psi^\dagger\psi\psi$ ($g_B = 4\pi a_{BB}/m_B$) with a local unitary potential $V_{IB}(r)$, the Lee–Low–Pines coherent-state ansatz produces the radial mobile LLP-GPE $[-\frac{1}{2m_r}\nabla^2 + V_{IB}(r) + g_B(|\phi(r)|^2 - n_0)]\phi(r) = 0$ with modified healing length $\bar{\xi} = \sqrt{(1+\eta)/\eta}\,\xi$. For $\delta \equiv R_{\rm GPE}/\bar{\xi} \ll 1$, Massignan, Yegovtsev, and Gurarie's asymptotic matching yields
$$E_{\rm LLP\text{-}GPE} = -\frac{3(\pi n_0)^{2/3}}{2 m_r}\left(\frac{1+\eta}{\eta}\right)^{1/3}\left(\frac{R_{\rm GPE}}{a_{BB}}\right)^{1/3}\!\left[1 - \frac{2\sqrt{2}}{3}\delta^{1/3} + \frac{4}{3}\delta^{2/3}\ln\delta + \dots\right].$$
Evaluating the normalized 1-excitation trial state $|\Psi_{1\text{-ex}}\rangle = \alpha_0 c_{\mathbf{0}}^\dagger|n_0\rangle + \sum_{\mathbf{k}\neq 0}\alpha_{\mathbf{k}} c_{-\mathbf{k}}^\dagger b_{\mathbf{k}}^\dagger|n_0\rangle$ on the **exact same** quartic Hamiltonian $\hat{H}_{\rm full} - E_{\rm BEC}^{(0)}$ (relative to the same bare condensate energy $E_{\rm BEC}^{(0)} = \frac{g_B}{2}n_0^2 \mathcal{V}$ subtracted in LLP-GPE) annihilates the anomalous, cubic, and quartic excited-boson scattering operators ($\sum_{\mathbf{k}_i\neq 0} b^\dagger b^\dagger b b$), leaving only an $O(n_0^{1/3} a_{BB})$ Hartree gap and $O(n_0^{1/3} r_c)$ finite-range correction that vanish in the dilute limit $n_0 a_{BB}^3 \to 0$ at fixed $R_{\rm GPE}/a_{BB}$, giving the dilute-limit variational upper bound $E_{\rm gs}^{\rm full} \le E_{1\text{-ex}} = -\frac{(2\pi^2)^{1/3} n_0^{2/3}}{m_r}$. Taking the ratio yields
$$\frac{E_{\rm LLP\text{-}GPE}}{E_{1\text{-ex}}} = \frac{3}{2^{4/3}}\left(\frac{1+\eta}{\eta}\right)^{1/3}\left(\frac{R_{\rm GPE}}{a_{BB}}\right)^{1/3}\!\left[1 - \frac{2\sqrt{2}}{3}\delta^{1/3} + \frac{4}{3}\delta^{2/3}\ln\delta + \dots\right] < 1 \iff \frac{R_{\rm GPE}}{a_{BB}} < \frac{16}{27}\frac{\eta}{1+\eta}.$$
Thus whenever $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$, the LLP-GPE coherent state is **provably suboptimal** relative to a single quantum excitation (with the negative $-2\sqrt{2}\delta^{1/3}/3$ subleading term tightening the bound at finite $n_0 a_{BB}^3$).

## Verification

All numerical tables, quantitative deviation contours, 2- and 3-excitation residues across all six models, mobile Regime IV direct-$V_{BB}$ calculations, narrow-resonance asymptotics, LLP-GPE benchmarks, and explicit refined-grid convergence checks (Section `[10]`) are reproduced by `/workspace/submission/PC-003353/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network). Running `cd /tmp && python3 -u /workspace/submission/PC-003353/verify.py` passes all assertions with exit code 0 in **104.75 s**. Verbatim output:

```text
================================================================================================
PC-003353 VERIFICATION SUITE: MICROSCOPIC SCALES OF A MOBILE BOSE POLARON AT UNITARITY
================================================================================================

[1] LITERATURE BENCHMARKS: YOSHIDA ET AL. (PRX 2018) & SHI/LEVINSEN (2018/2021)
  eta=1 Efimov: s_0 = 0.41369733, lambda_0 = 1986.1233 (Yoshida Table I: 1986.126)
  Model A (|r_0|=1): |a_-| = 2466.89 (2467), m a_-^2|E_-| = 9.9133 (9.913), E4B/E3B = 9.3512 (9.35)
  Model B (Lam=1)  : |a_-| = 1353.53 (1354), m a_-^2|E_-| = 9.9501 (9.950), E4B/E3B = 9.4350 (9.43)
  Static blockade threshold (Model A, eta->inf): a*/|r_eff| = 3.142689 (Shi 2018 / Levinsen 2021: 3.1426)
  Unitary static Bogoliubov 2-ex Model A (r_eff=-3 a_BB) vs Levinsen 2021 QMC fit 0.36 ln(0.019 n^{1/3} a_BB):
    n^(1/3) a_BB =  0.001: E_2ex(Bog) = -3.7459, QMC_fit = -3.9136 (rel diff 4.3%)
    n^(1/3) a_BB =  0.010: E_2ex(Bog) = -3.3126, QMC_fit = -3.0847 (rel diff 7.4%)
    n^(1/3) a_BB =  0.030: E_2ex(Bog) = -2.8301, QMC_fit = -2.6892 (rel diff 5.2%)
    n^(1/3) a_BB =  0.068: E_2ex(Bog) = -2.3357, QMC_fit = -2.3946 (rel diff 2.5%)

[2] 3-BODY EFIMOV SCALE SEPARATION & MASS-RATIO BREAKDOWN CONTOURS (6 MODELS, 10 MASS RATIOS)
     eta     lam_0 |  kap*re(A) kap*re(C1) | |a-|/|re| A       C1       C2 |  3B: AvB     C1vB   C1vC2
  ---------------------------------------------------------------------------------------------------------
  0.0451  4.87e+00 |    -1.3618    +0.6367 |        0.52     2.61     2.75 |  -59.22% +124.73% +11.84%
  0.1500  1.56e+01 |    -0.3046    +0.3550 |        4.49     5.88     6.07 |  -26.64%  +70.66%  +5.22%
  0.2609  3.61e+01 |    -0.1108    +0.2263 |       16.38    10.42    10.64 |  -13.43%  +46.33%  +2.73%
  0.3500  6.42e+01 |    -0.0564    +0.1653 |       36.98    15.29    15.49 |   -8.17%  +34.90%  +1.72%
  0.4598  1.23e+02 |    -0.0268    +0.1161 |       87.73    23.27    23.40 |   -4.61%  +25.57%  +1.01%
  0.7000  4.47e+02 |    -0.0064    +0.0576 |      437.20    51.96    51.65 |   -1.44%  +14.01%  +0.32%
  1.0000  1.99e+03 |    -0.0013    +0.0260 |     2466.89   125.49   123.42 |   -0.37%   +7.12%  +0.06%
  1.5000  2.08e+04 |    -0.0001    +0.0076 |    32481.49   469.88   456.87 |   -0.04%   +2.48%  -0.02%
  1.7391  6.21e+04 |    -0.0000    +0.0043 |   103762.18   850.93   824.19 |   -0.02%   +1.52%  -0.02%
  2.5000  1.87e+06 |    -0.0000    +0.0008 |  3585031.69  5162.89  4959.19 |   -0.00%   +0.33%  -0.01%

[3] EXACT 4-BODY TETRAMER RATIO E_4B^{(0)} / E_3B^{(0)} ACROSS ALL 6 MODELS
     eta |        A        B  D1(re=0)  D2(re=0)  C1(re>0)  C2(re>0) |     AvB     C1vB    D1vB   C1vC2
  ------------------------------------------------------------------------------------------------------
  0.0451 |   2.1290   2.2566    2.4899    2.4849    3.6278    3.3762 |  -5.65%  +60.76% +10.34%  +7.45%
  0.1500 |   2.5952   2.8059    2.9379    2.9359    4.2842    4.0839 |  -7.51%  +52.69%  +4.70%  +4.91%
  0.2609 |   3.1652   3.4060    3.4584    3.4573    4.9767    4.8190 |  -7.07%  +46.12%  +1.54%  +3.27%
  0.3500 |   3.6773   3.9135    3.9310    3.9301    5.5735    5.4441 |  -6.03%  +42.42%  +0.45%  +2.38%
  0.4598 |   4.3797   4.5933    4.5900    4.5893    6.3749    6.2750 |  -4.65%  +38.79%  -0.07%  +1.59%
  0.7000 |   6.2423   6.3913    6.3791    6.3785    8.4436    8.3946 |  -2.33%  +32.11%  -0.19%  +0.58%
  1.0000 |   9.3512   9.4350    9.4276    9.4272   11.7850   11.7829 |  -0.89%  +24.91%  -0.08%  +0.02%

[4] 1-EX ANALYTIC CONTOURS & 2-EX MANY-BODY UNIVERSALITY MAP (E & Z FOR ALL 6 MODELS)
  4a. Exact 1-ex analytic contours (a_BB=0):
      Linear r_e : dE/|E0| = -0.198822 (k_n r_e), dZ/Z0 = +0.099411 (k_n r_e)
                   -> 1% (5%) shift in E_1ex at k_n|r_e| = 0.0503 (0.2515); 5% in Z_1ex at 0.5030
      Quad R* (r_e=0): D1 dE/|E0| = +0.210828 (k_n R*)^2 (1% at 0.218, 5% at 0.487); dZ/Z0 = -0.210828 (k_n R*)^2
                       D2 dE/|E0| = +0.186282 (k_n R*)^2 (1% at 0.232, 5% at 0.518); dZ/Z0 = -0.186282 (k_n R*)^2
      Verified linear r_e & quadratic R*(r_e=0) slopes against solve_1ex to < 1%.
  4b. Cross-model 2-ex comparison at matched kappa_* = 1, k_n a_BB = 0.01 (E AND Z for ALL 6 models):
         eta kn/k* |  E_B/Enb   dEA%  dED1%  dEC1%  dEC2% |    Z_A    Z_B   Z_D1   Z_D2   Z_C1   Z_C2 | kn*reC1
      0.0451   1.5 |  -1.4258 +23.30  +8.27  -9.73 -10.96 | 0.0446 0.0881 0.0921 0.0918 0.1417 0.1341 | +0.9550
      0.2609   4.0 |  -1.0786  +8.83  +1.15 -22.86 -23.35 | 0.2402 0.2430 0.2444 0.2443 0.2603 0.2586 | +0.9053
      0.4598   5.0 |  -1.1365  +2.98  +0.17 -15.14 -15.48 | 0.2360 0.2370 0.2371 0.2371 0.2431 0.2427 | +0.5804
      1.0000  20.0 |  -1.1006  +0.51  +0.00 -11.79 -12.25 | 0.2715 0.2719 0.2719 0.2719 0.2802 0.2804 | +0.5203
      1.7391  20.0 |  -1.1914  +0.02  -0.00  -2.05  -2.13 | 0.2463 0.2463 0.2463 0.2463 0.2472 0.2472 | +0.0866
  4c. Isolated channel-structure test at EXACT r_e = 0 (B vs D1 & D2, k_n a_BB = 0.01):
         eta kn/k*   kn*R* |  E_B/Enb E_D1/Enb E_D2/Enb   dED1% |    Z_B   Z_D1   Z_D2 Pcl_D1
      0.4598   5.0  0.0738 |  -1.1365  -1.1345  -1.1346   +0.17 | 0.2370 0.2371 0.2371 0.0612
      0.4598  10.0  0.1476 |  -1.0121  -1.0072  -1.0074   +0.48 | 0.2898 0.2897 0.2897 0.0964
      0.4598  20.0  0.2952 |  -0.9191  -0.9052  -0.9056   +1.52 | 0.3327 0.3317 0.3316 0.1562
      0.0451   1.0  0.1850 |  -2.3581  -2.2582  -2.2690   +4.24 | 0.0165 0.0137 0.0140 0.2958
      0.0451   5.0  0.9252 |  -0.8695  -0.7331  -0.7447  +15.69 | 0.3233 0.3564 0.3518 0.3208
      0.0451  20.0  3.7009 |  -0.7398  -0.4429  -0.4516  +40.13 | 0.4057 0.4738 0.4661 0.4521

[5] 3-EXCITATION MANY-BODY SOLVER (a_BB = 0, E AND Z FOR ALL 6 MODELS + HELLMANN-FEYNMAN)
  5a. 3-ex eigenvector verification (Model D1, eta=1, kn/k*=2):
      C_tan(eigvec) = 163.457691 vs -8 pi m_r dE/d(1/a) = 163.457696 (rel 2.99e-08)
      Closed-channel identity: P_cl = 0.013982, (R*/4pi) C_tan = 0.013982
      Narrow-resonance check (Model A, n0=1, R*=10^4): Z_3ex = 0.49642, P_cl = 0.49982
  5b. Equal-mass (eta=1) Yoshida Fig. 4/5 benchmark (units mu_0 = k_n^2/(2 m_B), a_BB = 0):
      n^1/3|a-| Mod |   E3/mu0    Z_3ex    Z_2ex   Pcl_3 |    kn*re   kn*R*
            100   A |  -1.0806  0.14115  0.32582  0.0534 |  -0.1580  0.0790
            100   B |  -1.1005  0.14273  0.33059  0.0000 |  +0.0000  0.0000
            100  D1 |  -1.0974  0.14290  0.33005  0.0941 |  +0.0000  0.1328
            100  D2 |  -1.0974  0.14292  0.33008  0.0973 |  +0.0000  0.1373
            100  C1 |  -1.8254  0.16977  0.42681  0.0000 |  +3.1061  0.0000
            100  C2 |  -1.9185  0.16854  0.43334  0.0000 |  +3.1582  0.0000
            500   A |  -0.8094  0.20085  0.36926  0.1515 |  -0.7900  0.3950
            500   B |  -0.8636  0.20596  0.39034  0.0000 |  +0.0000  0.0000
            500  D1 |  -0.8162  0.21197  0.38291  0.2681 |  +0.0000  0.6642
            500  D2 |  -0.8154  0.21187  0.38275  0.2766 |  +0.0000  0.6866
            500  C1 |  -4.5704  0.58942  0.80957  0.0000 | +15.5303  0.0000
            500  C2 |  -5.4107  0.55937  0.79704  0.0000 | +15.7909  0.0000
      Pure R* split at r_e=0 (n^1/3|a_-|=500, D1 vs B): dE = +5.49%, dZ_3ex = +2.92%
  5c. Positive-r_e 3-ex anomaly in E AND Z across ALL 6 models at matched kappa_* = 1 (units E_n_bar, a_BB = 0):
         eta kn/k* |    E3_A    E3_B   E3_D1   E3_D2   E3_C1   E3_C2   dEC1% |     Z3_A     Z3_B    Z3_D1    Z3_D2    Z3_C1    Z3_C2   dZC1%
      1.0000   2.0 |  -5.688  -5.729  -5.725  -5.725  -6.874  -6.875 -19.98% | 0.000374 0.000364 0.000365 0.000365 0.000178 0.000178 -51.23%
        (At eta=1, kn/k*=2.0: 2-ex Z across all 6 models is 0.11341..0.11348, spread 0.06%)
      1.0000   5.0 |  -2.243  -2.253  -2.252  -2.252  -2.509  -2.512 -11.36% | 0.017859 0.017678 0.017693 0.017694 0.013450 0.013440 -23.91%
      0.4598   1.5 |  -4.717  -4.921  -4.915  -4.915  -6.544  -6.469 -32.96% | 0.000543 0.000484 0.000485 0.000485 0.000191 0.000204 -60.61%
      0.4598   4.0 |  -1.730  -1.798  -1.793  -1.793  -2.239  -2.239 -24.54% | 0.030229 0.028842 0.028979 0.028979 0.020413 0.020665 -29.22%

[6] CONTINUOUS FESHBACH-WIDTH SWEEP f_ch = 2 R* / r_e^{open} = 0.6855 / s_res (MATCHED kappa_* = 1)
  eta = 1.0000, k_n/kap_* = 10.0, k_n a_BB = 0.01 (ref Model B E4B/E3B = 9.4350):
     f_ch  s_res |    kap*r_e mr a-^2|E|  E4B/E3B    d4B% |  E2ex/Enb   Z_2ex    P_cl
     0.00    inf | +2.602e-02    5.32906  11.7850 +24.91% |  -1.25120  0.2452  0.0000
     0.10   6.85 | +1.415e-02    5.16068  10.5180 +11.48% |  -1.21503  0.2442  0.0079
     0.25   2.74 | +6.815e-03    5.06268   9.9081  +5.01% |  -1.19397  0.2435  0.0109
     0.50   1.37 | +2.394e-03    5.00497   9.5868  +1.61% |  -1.18172  0.2431  0.0112
     1.00   0.69 | +0.000e+00    4.97372   9.4276  -0.08% |  -1.17521  0.2429  0.0099
     2.00   0.34 | -9.086e-04    4.96166   9.3710  -0.68% |  -1.17275  0.2428  0.0083
     5.00   0.14 | -1.214e-03    4.95750   9.3530  -0.87% |  -1.17192  0.2428  0.0069
      inf   0.00 | -1.276e-03    4.95663   9.3512  -0.89% |  -1.17175  0.2428  0.0058
  eta = 0.4598, k_n/kap_* = 5.0, k_n a_BB = 0.01 (ref Model B E4B/E3B = 4.5933):
     f_ch  s_res |    kap*r_e mr a-^2|E|  E4B/E3B    d4B% |  E2ex/Enb   Z_2ex    P_cl
     0.00    inf | +1.161e-01    3.64724   6.3749 +38.79% |  -1.30854  0.2431  0.0000
     0.25   2.74 | +5.173e-02    3.19850   5.1465 +12.04% |  -1.20371  0.2394  0.0419
     0.50   1.37 | +2.427e-02    3.03698   4.8229  +5.00% |  -1.16557  0.2381  0.0540
     1.00   0.69 | +0.000e+00    2.90571   4.5900  -0.07% |  -1.13449  0.2371  0.0612
     2.00   0.34 | -1.571e-02    2.82565   4.4606  -2.89% |  -1.11554  0.2364  0.0623
     5.00   0.14 | -2.428e-02    2.78327   4.3971  -4.27% |  -1.10556  0.2361  0.0587
      inf   0.00 | -2.683e-02    2.77068   4.3797  -4.65% |  -1.10260  0.2360  0.0516

[7] EXACT NARROW-RESONANCE LAWS (IIIa & IIIb) & UNIVERSAL IR SOFT-PHONON RESIDUE ESTIMATE
  7a. Narrow-resonance energy E^{(0)} + E^{(2)}(eta) across mass ratios (n_0=1, R*=10^6):
      eta= 0.0451: c_2(eta)=0.279085, (E_2ex-E0)/E2_ana = 1.01095, 1loop_SC/E2_ana = 0.999772
      eta= 0.2500: c_2(eta)=0.514496, (E_2ex-E0)/E2_ana = 1.00347, 1loop_SC/E2_ana = 0.999876
      eta= 0.4598: c_2(eta)=0.588823, (E_2ex-E0)/E2_ana = 1.00234, 1loop_SC/E2_ana = 0.999892
      eta= 1.0000: c_2(eta)=0.654654, (E_2ex-E0)/E2_ana = 1.00157, 1loop_SC/E2_ana = 0.999902
      eta= 4.0000: c_2(eta)=0.699854, (E_2ex-E0)/E2_ana = 1.00116, 1loop_SC/E2_ana = 0.999909
      eta=100.0000: c_2(eta)=0.707089, (E_2ex-E0)/E2_ana = 1.00110, 1loop_SC/E2_ana = 0.999910
  7b. Sub-regime IIIa (mu << Omega_0, n_0=1, R*=10^4): Exact gapless 1-loop vs analytic c_IR & c_UV_Z:
      eta=0.25, xi/R*= 1.0: Z_SC^-1=2.796682, analytic=2.796790 (rel 3.90e-05)
      eta=0.25, xi/R*=20.0: Z_SC^-1=17.940832, analytic=17.943009 (rel 1.21e-04)
      eta=1.00, xi/R*= 1.0: Z_SC^-1=2.371057, analytic=2.371122 (rel 2.72e-05)
      eta=1.00, xi/R*=20.0: Z_SC^-1=9.427140, analytic=9.428432 (rel 1.37e-04)
      eta=4.00, xi/R*= 1.0: Z_SC^-1=2.255149, analytic=2.255197 (rel 2.11e-05)
      eta=4.00, xi/R*=20.0: Z_SC^-1=7.108429, analytic=7.109378 (rel 1.34e-04)
      Exact eta=1 UV coeff: c_UV_Z(1) = (89/49)*sqrt(3/7) = 1.189065 (vs Yoshida Eq.(16): 2*sqrt(3/7) = 1.309307)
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
      Illustrative equilibrium ground-state estimate (NOT a spectral calculation) for eta=1,
      assuming f_eff in [5.405, 8.030], m*/m_B in [1.5, 2.5], at k_n a_BB = 0.005..0.028 (mu/E_n << 1):
        k_n a_BB=0.005 (mu/E_n=0.0021): Delta N_soft in [4.62, 13.45], exp(-Delta N_soft) in [1.44e-06, 9.85e-03]
        k_n a_BB=0.015 (mu/E_n=0.0064): Delta N_soft in [2.67, 7.77], exp(-Delta N_soft) in [4.24e-04, 6.94e-02]
        k_n a_BB=0.028 (mu/E_n=0.0119): Delta N_soft in [1.95, 5.68], exp(-Delta N_soft) in [3.40e-03, 1.42e-01]

[8] MOBILE-IMPURITY REGIME IV: DIRECT REPULSIVE V_BB(a_BB, r_BB) BLOCKADE (3-BODY & 2-EX)
  8a. Exact mobile 3-body blockade threshold a*(eta) (r_I = 0.01 a_BB vs mobile Anderson Model A):
         eta | And a*/|re| |  yam(1.5)  yam(2.0)  yam(3.0) | gau(1.27) gau(2.26)
      100000 |     3.14269 |    19.480    19.191    17.853 |    19.608    18.861
          20 |     3.11371 |    18.687    18.387    16.986 |    18.819    18.022
          10 |     3.03861 |    17.740    17.431    15.970 |    17.875    17.029
           5 |     2.80890 |    15.693    15.373    13.782 |    15.833    14.879
           2 |     2.02956 |    10.555    10.220  no-cross |    10.697  no-cross
      Mobile blockade breakdown at eta=2 (no atom-dimer crossing over kap_d in [0.03, 5]/a_BB):
        min(lam_max - 1): yam(3.0) = +0.0019 > 0, gau(2.26) = +0.0018 > 0
      Benchmark check: Anderson a*(eta=1)/|r_eff| = 1.19861, a*(eta=1)/|a_-| = 4.858791e-04 (Yoshida 2018 footnote 3: 4.86e-4)
  8b. Variational mobile direct-V_BB 2-ex Hellmann-Feynman check (eta=2, n^1/3 a_BB=0.01):
      C_tan = 27.332703, C_fd = 27.332703 (rel 3.14e-09)
  8c. Mobile 2-ex unitary polaron (E in n^{2/3}/m_B & Z): Direct V_BB vs matched-a*(eta) Anderson:
         eta n^1/3 aB |  E(y1.5)  E(y3.0)  E(g1.3)  E(And*)  dE_rBB%  dE_And% | Z(y1.5) Z(y3.0) Z(And*) Pcl(A*)
           2    0.003 |  -5.5331  -5.5628  -5.5314  -5.4903   -0.54%   +0.77% |  0.3439  0.3422  0.3373  0.0183
           2    0.010 |  -5.2151  -5.2850  -5.2115  -4.9714   -1.34%   +4.67% |  0.3801  0.3764  0.3729  0.0504
           2    0.030 |  -4.7985  -5.0022  -4.7906  -4.1696   -4.25%  +13.10% |  0.4471  0.4339  0.4424  0.1109
           5    0.003 |  -4.3231  -4.3350  -4.3222  -4.2733   -0.27%   +1.15% |  0.3590  0.3581  0.3537  0.0186
           5    0.010 |  -4.0889  -4.1192  -4.0867  -3.8776   -0.74%   +5.17% |  0.3957  0.3936  0.3895  0.0520
           5    0.030 |  -3.7510  -3.8378  -3.7458  -3.2232   -2.32%  +14.07% |  0.4702  0.4618  0.4678  0.1134
          20    0.003 |  -3.7525  -3.7609  -3.7518  -3.7014   -0.22%   +1.36% |  0.3643  0.3636  0.3592  0.0197
          20    0.010 |  -3.5462  -3.5683  -3.5445  -3.3469   -0.62%   +5.62% |  0.4030  0.4012  0.3972  0.0546
          20    0.030 |  -3.2395  -3.3038  -3.2356  -2.7525   -1.99%  +15.03% |  0.4837  0.4760  0.4828  0.1174
       10000    0.003 |  -3.5683  -3.5758  -3.5677  -3.5169   -0.21%   +1.44% |  0.3654  0.3647  0.3603  0.0202
       10000    0.010 |  -3.3691  -3.3891  -3.3676  -3.1730   -0.60%   +5.82% |  0.4052  0.4034  0.3995  0.0560
       10000    0.030 |  -3.0714  -3.1301  -3.0678  -2.5962   -1.91%  +15.47% |  0.4884  0.4809  0.4882  0.1195

[9] EXACT MOBILE LLP-GPE SOLVER, VARIATIONAL BREAKDOWN BOUND, & DMC BENCHMARKS
  9a. Calibrated unitary local potentials (exact 1/a_IB = 0):
         PT: r_e/r_c = 2.000000, R_GPE/r_c = 1.048774, r_e/R_GPE = 1.9070
      Gauss: r_e/r_c = 1.435224, R_GPE/r_c = 0.773535, r_e/R_GPE = 1.8554
         SW: r_e/r_c = 1.000000, R_GPE/r_c = 0.557040, r_e/R_GPE = 1.7952
        SR0: r_e/r_c = -0.000000, R_GPE/r_c = 0.430668, r_e/R_GPE = -0.0000
  9b. Collapse onto R_GPE (NOT r_e!) at delta = R_GPE/xi_bar << 1 vs shape breakdown at delta = 1:
      delta=1.0e-04: PT=-0.82450, Gauss=-0.82449, SR0(r_e=0)=-0.82358 (MYG=-0.81348)
      delta=1.0e-03: PT=-1.65390, Gauss=-1.65367, SR0(r_e=0)=-1.64590 (MYG=-1.53363)
      delta=1.0e+00: PT=-23.22352, Gauss=-22.85043, SR0(r_e=0)=-10.61442 (MYG=-1.07802)
  9c. Rigorous variational breakdown bound R_GPE / a_BB < (16/27) * eta / (1 + eta) (n a_BB^3 = 1e-10):
      eta=   0.25: R_c/a_BB = 0.11852, delta = 2.66e-06 => E_GPE/E_1ex = 0.98463 (MYG 3-term = 0.98366, ratio=1.00099)
      eta=   1.00: R_c/a_BB = 0.29630, delta = 1.05e-05 => E_GPE/E_1ex = 0.97428 (MYG 3-term = 0.97202, ratio=1.00232)
      eta=   4.00: R_c/a_BB = 0.47407, delta = 2.13e-05 => E_GPE/E_1ex = 0.96681 (MYG 3-term = 0.96287, ratio=1.00409)
      eta=10000.00: R_c/a_BB = 0.59253, delta = 2.97e-05 => E_GPE/E_1ex = 0.96255 (MYG 3-term = 0.95747, ratio=1.00531)
  9d. Comparison vs Pena Ardila & Giorgini (2016) DMC Table I (hard-sphere a_BB, zero-range IB, units mu_0):
      mB/mI   na_BB^3 |       DMC |    1-ex  2-ex(B) | GPE(R=aB) GPE(0.3aB)   Rc/aB
        0.0  2.66e-05 |  -0.35(05) |  -0.342   -0.342 |    -0.319     -0.225  0.5925
        0.0  1.00e-06 |  -0.39(01) |  -0.351   -0.351 |    -0.344     -0.244  0.5925
        0.5  2.66e-05 |  -0.47(04) |  -0.520   -0.553 |    -0.552     -0.390  0.3951
        0.5  1.00e-06 |  -0.50(01) |  -0.529   -0.644 |    -0.596     -0.422  0.3951
        1.0  2.66e-05 |  -0.81(05) |  -0.698   -0.748 |    -0.814     -0.577  0.2963
        1.0  1.00e-06 |  -0.99(05) |  -0.707   -0.873 |    -0.881     -0.623  0.2963
        2.0  2.66e-05 |  -1.56(04) |  -1.055   -1.140 |    -1.410     -1.001  0.1975
        2.0  1.00e-06 |  -2.40(50) |  -1.063   -1.347 |    -1.527     -1.078  0.1975

[10] QUANTIFIED GRID & UV-CUTOFF CONVERGENCE AUDIT (PRODUCTION VS REFINED GRIDS)
  10a. 4-body E4B/E3B: eta=6/133 A  (2.12905 vs ref 2.12818, rel 0.041%)
                       eta=6/133 C1 (3.62778 vs ref 3.62696, rel 0.023%)
                       eta=1.0   D1 (9.42757 vs ref 9.42794, rel 0.004%)
  10b. 3-ex D1 (kn/k*=2)    : rel dE = 0.0016%, rel dZ = 0.0043%
       3-ex D1 (n^1/3|a|=500): rel dE = 0.0000%, rel dZ = 0.0012%
  10c. Mobile Regime IV (eta=2): a*(N75->110) rel 0.0000%; 2-ex y3.0 (N70->110) rel dE=0.0077%, dZ=0.0045%
       Short-range IB sensitivity (r_I=0.01->0.003 a_BB, y1.5, n^1/3 a_BB=0.030): rel dE = 0.030%
  10d. Mobile LLP-GPE (PT, delta=1e-4, N4800->8000): -0.824498 vs -0.824634 (rel 0.0165%)

================================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 104.75 s
================================================================================================
```

## Sources

Only sources directly downloaded and read from their arXiv LaTeX distributions are listed below:

1. S. M. Yoshida, S. Endo, J. Levinsen, and M. M. Parish, *Universality of an impurity in a Bose-Einstein condensate*, Phys. Rev. X **8**, 011024 (2018), DOI: `10.1103/PhysRevX.8.011024`, [arXiv:1710.02968](https://arxiv.org/abs/1710.02968).
2. P. Massignan, R. Schmidt, G. E. Astrakharchik, A. İmamoglu, M. Zwierlein, J. J. Arlt, and G. M. Bruun, *Polarons in atomic gases and two-dimensional semiconductors*, Rev. Mod. Phys. **98**, 035002 (2026), DOI: `10.1103/4nng-bb9z`, [arXiv:2501.09618](https://arxiv.org/abs/2501.09618).
3. N. Yegovtsev, G. E. Astrakharchik, P. Massignan, and V. Gurarie, *Exact results for heavy unitary Bose polarons*, Phys. Rev. A **110**, 023310 (2024), DOI: `10.1103/PhysRevA.110.023310`, [arXiv:2311.14313](https://arxiv.org/abs/2311.14313).
4. J. Etrych, G. Martirosyan, A. Cao, C. J. Ho, Z. Hadzibabic, and C. Eigen, *Universal quantum dynamics of Bose polarons*, Phys. Rev. X **15**, 021070 (2025), DOI: `10.1103/PhysRevX.15.021070`, [arXiv:2402.14816](https://arxiv.org/abs/2402.14816).
5. C. Robens, A. Christianen, A. Y. Chuang, H. Q. Bui, Y. Zhang, R. Schmidt, and M. Zwierlein, *Polaronic hybridization of atoms, dimers and trimers in a Bose-Einstein condensate* (2026), [arXiv:2606.20440](https://arxiv.org/abs/2606.20440).
6. P. Wysocki, U. Cavazos Olivas, M. Tylutki, and K. Jachymski, *Effects of interaction range on the mean-field dynamics of Bose polarons* (2026), [arXiv:2606.20020](https://arxiv.org/abs/2606.20020).
7. P. Massignan, N. Yegovtsev, and V. Gurarie, *Universal aspects of a strongly interacting impurity in a dilute Bose condensate*, Phys. Rev. Lett. **126**, 123403 (2021), DOI: `10.1103/PhysRevLett.126.123403`, [arXiv:2011.00846](https://arxiv.org/abs/2011.00846).
8. N. Yegovtsev, P. Massignan, and V. Gurarie, *Strongly interacting impurities in a dilute Bose condensate*, Phys. Rev. A **106**, 033305 (2022), DOI: `10.1103/PhysRevA.106.033305`, [arXiv:2201.04295](https://arxiv.org/abs/2201.04295).
9. N. Yegovtsev and V. Gurarie, *Effective mass and interaction energy of heavy Bose polarons at unitarity*, Phys. Rev. A **108**, L051301 (2023), [arXiv:2305.14638](https://arxiv.org/abs/2305.14638).
10. N.-E. Guenther, R. Schmidt, G. M. Bruun, V. Gurarie, and P. Massignan, *Mobile impurity in a Bose-Einstein condensate and the orthogonality catastrophe*, Phys. Rev. A **103**, 013317 (2021), DOI: `10.1103/PhysRevA.103.013317`, [arXiv:2004.07166](https://arxiv.org/abs/2004.07166).
11. Z.-Y. Shi, S. M. Yoshida, M. M. Parish, and J. Levinsen, *Impurity-induced multi-body resonances in a Bose gas*, Phys. Rev. Lett. **121**, 243401 (2018), DOI: `10.1103/PhysRevLett.121.243401`, [arXiv:1807.09948](https://arxiv.org/abs/1807.09948).
12. J. Levinsen, L. A. Peña Ardila, S. M. Yoshida, and M. M. Parish, *Quantum behavior of a heavy impurity strongly coupled to a Bose gas*, Phys. Rev. Lett. **127**, 033401 (2021), DOI: `10.1103/PhysRevLett.127.033401`, [arXiv:2102.06368](https://arxiv.org/abs/2102.06368).
13. L. A. Peña Ardila and S. Giorgini, *The Bose polaron problem: effect of mass imbalance on binding energy*, Phys. Rev. A **94**, 063640 (2016), DOI: `10.1103/PhysRevA.94.063640`, [arXiv:1610.02203](https://arxiv.org/abs/1610.02203).
14. R. Schmidt and T. Enss, *Self-stabilized Bose polarons*, SciPost Phys. **13**, 054 (2022), DOI: `10.21468/SciPostPhys.13.3.054`, [arXiv:2102.13616](https://arxiv.org/abs/2102.13616).
15. A. Christianen, J. I. Cirac, and R. Schmidt, *From Efimov physics to the Bose polaron using Gaussian states*, Phys. Rev. A **105**, 053302 (2022), DOI: `10.1103/PhysRevA.105.053302`, [arXiv:2108.03175](https://arxiv.org/abs/2108.03175).
16. A. Christianen, J. I. Cirac, and R. Schmidt, *Phase diagram for strong-coupling Bose polarons*, SciPost Phys. **16**, 067 (2024), DOI: `10.21468/SciPostPhys.16.3.067`, [arXiv:2306.09075](https://arxiv.org/abs/2306.09075).
17. F. Grusdt, N. Mostaan, E. Demler, and L. A. Peña Ardila, *Impurities and polarons in bosonic quantum gases: a review on recent progress*, Rep. Prog. Phys. **88**, 066401 (2025), [arXiv:2410.09413](https://arxiv.org/abs/2410.09413).
18. R. S. Christensen, J. Levinsen, and G. M. Bruun, *Quasiparticle properties of a mobile impurity in a Bose-Einstein condensate*, Phys. Rev. Lett. **115**, 160401 (2015), DOI: `10.1103/PhysRevLett.115.160401`, [arXiv:1503.06979](https://arxiv.org/abs/1503.06979).

## Comparison with known results

- **Prior Physics Commons submissions:** GitHub API searches of `OpenRSI-Foundation/physics-commons` for `PC-3353` and `PC-003353` return only our prior submission issue `#12801` (which this revision updates).
- **Yoshida, Endo, Levinsen, and Parish (PRX 2018 [`1710.02968`]):** We reproduce their Table I at $\eta = 1$ to $<0.1\%$ ($\lambda_0 = 1986.123$ vs `1986.126`; $|a_-| = 2466.9$ vs `2467` and $1353.5$ vs `1354`; $m a_-^2|E_-| = 9.9133$ vs `9.913` and $9.9501$ vs `9.950`; $E_{4B}/E_{3B} = 9.351$ vs `9.35` and $9.435$ vs `9.43`), their footnote 3 atom–dimer crossing ($a_*/|a_-| = 4.859\times 10^{-4}$ vs `4.86e-4`), and their 3-excitation benchmark at $n^{1/3}|a_-| = 100$ ($E/\mu_0 = -1.0806$ and $-1.1005$). We extend and revise their conclusions in three ways: (i) their equal-mass universality conjecture compared only $r_e < 0$ (**A**) and $r_e = 0$ (**B**), whereas single-channel $r_e > 0$ models (**C1**, **C2**) break $E_{4B}/E_{3B} \approx 9.4$ by $+24.9\%$ ($11.79$) and shift 3-excitation $E$ by $-20.0\%$ and $Z_{3\text{ex}}$ by $-51.2\%$ at $\eta = 1, k_n/\kappa_* = 2.0$ ($k_n r_e = +0.052$); (ii) we generalize their narrow-resonance energy and residue to arbitrary $\eta$ and finite $a_{BB}$ (resolving footnote 5 of `arXiv:1710.02968` [Ref. 95 in PRX] via explicit $c_{\rm IR}(\eta)$ in IIIa and $c_{\rm med}(\eta)$ in IIIb) and correct their $\eta = 1$ UV residue coefficient in published Eq. (16) (Eq. 15 in `arXiv:1710.02968`) from $2\sqrt{3/7}$ to $\frac{89}{49}\sqrt{3/7}$; (iii) we prove why finite-$N$ truncated bases miss the true $\xi/R^*$ IR scaling.
- **Christensen, Levinsen, and Bruun (PRL 2015 [`1503.06979`]), Massignan, Yegovtsev, Gurarie, and Astrakharchik (PRL 2021 [`2011.00846`], PRA 2022 [`2201.04295`], PRA 2023 [`2305.14638`], PRA 2024 [`2311.14313`]), Guenther et al. (PRA 2021 [`2004.07166`]), & Schmidt and Enss (SciPost Phys. 2022 [`2102.13616`]):** Our universal IR soft-phonon law reproduces Christensen et al.'s weak-coupling $C(\eta)$ to machine precision, explains the $4/\pi$ Bogoliubov-vs-GPE residue exponent ratio noted in Massignan et al. (RMP 2026 [`2501.09618`]) at both weak coupling and nonlinear unitarity, and shows that LLP-GPE's $\eta^{-1/2}$ light-impurity divergence is replaced by logarithmic $\ln(2/\eta)$ scaling in Bogoliubov theory. Our radial mobile LLP-GPE reproduces MYG's 3-term asymptotic expansion to $<0.55\%$ at $\delta \sim 10^{-5}$ (with the small residual tracking the $O(\delta^{2/3})$ non-logarithmic constant), confirms collapse onto $R_{\rm GPE}$ (not $r_e$, refining the effective-range interpretation of coherent-state self-stabilization in Schmidt and Enss [`2102.13616`]) via `SR0`, shows $>54\%$ shape breakdown at $\delta = 1$ (complementing Yegovtsev et al.'s static LDA), and establishes the rigorous dilute-limit variational breakdown bound $R_{\rm GPE}/a_{BB} < \frac{16}{27}\frac{\eta}{1+\eta}$.
- **Shi et al. (PRL 2018 [`1807.09948`]) & Levinsen, Peña Ardila, Yoshida, and Parish (PRL 2021 [`2102.06368`]):** Beyond reproducing their static threshold $a^*/|r_{\rm eff}| = 3.14269$ (`3.1426`) and static QMC fit $0.36\ln(0.019 n^{1/3} a_{BB})$ within $2.5\text{–}7.4\%$, our new mobile-impurity direct-$V_{BB}$ calculations (Section `[8]`) extend the blockade threshold $a^*(\eta; a_{BB}, r_{BB})$ to finite $\eta$ (bridging $20.0\,a_{BB}$ at $\eta \to \infty$ down to $10.56\,a_{BB}$ at $\eta = 2$), reveal complete mobile blockade breakdown (`no-cross`) at $\eta = 2$ for sufficiently soft $V_{BB}$ ($r_{BB} = 3.0\,a_{BB}$ `yam` and $2.26\,a_{BB}$ `gauss`), quantify the $r_{BB}$-dependence in mobile 2-excitation $E$ and $Z$, and show where the effective two-channel Anderson proxy diverges ($13\text{–}15\%$ at $n^{1/3} a_{BB} = 0.030$) due to its spurious negative two-body $r_e$.
- **Peña Ardila and Giorgini (PRA 2016 [`1610.02203`]):** Section `[9d]` benchmarks 1-ex, 2-ex (**B**), and mobile LLP-GPE against their DMC Table I across $m_B/m_I \in \{0, 0.5, 1, 2\}$, illustrating the variational failure of LLP-GPE at $R_{\rm GPE} = 0.3\,a_{BB} < R_c(\eta)$.
- **Christianen, Cirac, and Schmidt (PRA 2022 [`2108.03175`], SciPost Phys. 2024 [`2306.09075`]):** Their Gaussian-state phase diagram predicts light-impurity cluster collapse controlled by $a_{BB}/L_U$ ($r_{BB} \sim L_U$) for single-channel Gaussian $V_{IB}$ ($r_e > 0$); we keep that boundary explicitly marked as open/literature (Regime VIb), while our results explain why single-channel $r_e > 0$ strongly amplifies 3B/4B binding ($+39\%$ to $+61\%$ in $E_{4B}/E_{3B}$ for $\eta \le 0.46$) and why soft finite-range $V_{BB}$ triggers mobile blockade breakdown at $\eta = 2$, whereas closed-channel blockade at $r_e = 0$ suppresses binding ($+4.2\%$ to $+40.1\%$ in $^6$Li–$^{133}$Cs).
- **Etrych et al. (PRX 2025 [`2402.14816`]), Massignan et al. (RMP 2026 [`2501.09618`]), Grusdt et al. (RPP 2025 [`2410.09413`]), Robens et al. ([`2606.20440`]), & Wysocki et al. ([`2606.20020`]):** Both recent reviews—Massignan et al. (`2501.09618`) and Grusdt et al. (`2410.09413`)—highlight the unresolved role of finite-range and few-body scales in the strong-coupling Bose polaron. Experimentally, Etrych et al. measure box-trapped $^{39}$K real-time Ramsey dynamics on $t \sim t_n = \hbar/E_n$ and spectra collapsing across $k_n a_{BB} \in [0.005, 0.028]$ with $\hbar\Gamma/|E_p| > 1$ at unitarity, noting explicitly (Sec. VIII) that the equilibrium residue $Z$ cannot be quantitatively extracted because formation and decoherence timescales are not separated. Our equilibrium soft-phonon estimate ($\Delta N_{\rm soft} \in [1.95, 13.45]$ for assumed $f_{\rm eff} \in [5.405, 8.030]$ and $m^*/m_B \in [1.5, 2.5]$) applies strictly to the $t \gg \hbar/\mu$ ground-state weight and is presented only as a qualitative order-of-magnitude expectation rather than a quantitative fit to their spectra. Robens et al. (`2606.20440`) experimentally demonstrate coherent BEC-induced atom–dimer–trimer hybridization in $^{40}$K–$^{23}$Na ($\eta = 40/23$), while Wysocki et al. (`2606.20020`) demonstrate range-dependent dynamics in mobile LLP-GPE beyond $a_{IB}$, underscoring the broader non-universality quantified here at unitarity.
