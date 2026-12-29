# PC-197 (`PC-000197`): Formation Mechanism of Loosely Bound Light Nuclei in Heavy-Ion Collisions — Valid Variational Compact-Droplet Bounds, Two-Sided Canonical $S_3$ No-Go Theorem, and Full Quantum Wigner–PCE Analysis

## Result

We establish four analytical theorems and a fixed-input microscopic framework (with no free fit parameters tuned to light-nucleus yields) addressing the core theoretical and quantitative open issues of PC-197 restated in Andronic *et al.* (arXiv:2604.07564) and dissecting the 2026 clash among ALICE (arXiv:2604.07949), STAR (arXiv:2607.28113), and Andronic *et al.* (arXiv:2610.01289):

1. **Theorem 1 (Valid Variational Compact-Droplet Upper Bounds & Exact Mehler–Wigner Trace Completeness):**
   - **Single-state bounds (Theorem 1A):** Let $|\Phi\rangle \in L^2(\mathbb{R}^3)$ be any normalized compact precursor state with rms relative separation $\langle r^2\rangle_\Phi^{1/2} \le R_0$ that projects suddenly onto an $s$-wave bound eigenstate $|\psi_B\rangle$ of $H = -\frac{\hbar^2}{2\mu}\nabla^2 + V(r)$ with *zero* subsequent hadronic breakup. Because Jensen's inequality runs in the direction $\langle\Phi|e^{-(H-E_B)/T}|\Phi\rangle \ge e^{-(\langle\Phi|H|\Phi\rangle - E_B)/T}$ (so $e^{-(\langle H\rangle - E_B)/T}$ is a lower bound on the quantum thermal weight, *not* an upper bound), we establish two strictly valid, zero-duality-gap upper bounds over all of $L^2(\mathbb{R}^3)$:
     1. *Hamiltonian- and temperature-independent pure Hilbert-space overlap bound* $f_{\rm rms}(R_0) \equiv \sup_{\|\Phi\|=1,\langle r^2\rangle_\Phi \le R_0^2} |\langle\psi_B|\Phi\rangle|^2$ (proved in 3D by Cauchy–Schwarz; valid for any precursor thermal weight $\le 1$): at $R_0 = 1.0\text{ fm}$, $f_{\rm rms} = \mathbf{0.3018}$ (Malfliet–Tjon MT-III deuteron with repulsive core), $0.3129$ (square-well deuteron), $0.4127$ (coreless Hulthén deuteron), and $\mathbf{0.1007\text{–}0.1180}$ for the hypertriton $d\text{--}\Lambda$ coordinate ($B_\Lambda = 0.148\text{ MeV}$; $0.1031\text{–}0.1330$ across $B_\Lambda \in [105, 200]\text{ keV}$). For a simultaneous compact 3-body ($pn\Lambda$ / 9-quark) droplet with both rms separations $\le 1.0\text{ fm}$, pure overlap alone bounds factorized states by $f_{\rm fact}^{(3)} \le \mathbf{0.0304\text{–}0.0356}$ ($\le 3.6\%$ of point-like SHM; $0.1164\text{–}0.1340$ at $R_0 = 1.5\text{ fm}$) and even *arbitrarily entangled* 6D states by $f_{\rm ent}^{(3)} \le \mathbf{0.0664\text{–}0.0741}$ ($\le 7.4\%$ of SHM; $0.1493\text{–}0.1666$ at $R_0 = 1.5\text{ fm}$).
     2. *Exact quantum-Boltzmann upper bound* $\mathcal{B}_{\rm exact}(R_0, T_{\rm ch}) \equiv \sup_{\|\Phi\|=1,\langle r^2\rangle_\Phi \le R_0^2} |\langle\psi_B|\Phi\rangle|^2 \langle\Phi|e^{-(H-E_B)/T_{\rm ch}}|\Phi\rangle$ for precursors weighted in the canonical thermal ensemble $\rho \propto e^{-H/T_{\rm ch}}$ at $T_{\rm ch} = 156.5\text{ MeV}$ (certified with zero duality gap via AM-GM duality and extended to all partial waves $\ell \ge 1$ by Trotter/Feynman–Kac heat-kernel positivity $0 < K_\ell \le K_0$): at $R_0 = 1.0\text{ fm}$, $\mathcal{B}_{\rm exact} = \mathbf{0.1981}$ (MT-III deuteron; overlap $0.2945$, true thermal weight $\langle e^{-(H-E_d)/T_{\rm ch}}\rangle = 0.6726 > e^{-125.57/156.5} = 0.4483$), $0.2160$ (square-well deuteron), $0.3385$ (Hulthén deuteron), $\mathbf{0.0677\text{–}0.0832}$ for hypertriton $d\text{--}\Lambda$ ($0.0704\text{–}0.0920$ across $B_\Lambda \in [105, 200]\text{ keV}$), and $\mathcal{B}_{\rm fact}^{(3)} \le \mathbf{0.0134\text{–}0.0165}$ ($\le 1.7\%$ of SHM; $0.0899\text{–}0.1051$ at $R_0 = 1.5\text{ fm}$) for factorized 3-body droplets. Independently, the exact variational minimum excitation energy $\Delta E_{\min}(R_0) \equiv \inf_{\|\Phi\|=1,\langle r^2\rangle_\Phi \le R_0^2}(\langle\Phi|H|\Phi\rangle - E_B)$ is $\mathbf{82.63\text{ MeV}}$ for MT-III $d$ ($>2\times$ the $\Delta E \le 40\text{ MeV}$ window required in Andronic *et al.* arXiv:1710.09425) and $\mathbf{45.22\text{–}50.97\text{ MeV}}$ for $d\text{--}\Lambda$ at $R_0 = 1.0\text{ fm}$. (An exponential single-energy suppression $e^{-\Delta E/T_{\rm ch}}$ is a stronger *model assumption* for a definite-energy resonance, not a bound on $\langle\Phi|e^{-(H-E_B)/T_{\rm ch}}|\Phi\rangle$.)
   - **Multi-state trace completeness (Theorem 1B):** Summing over the *entire* infinite tower of thermally populated confined eigenstates of a fireball trap $H_{\rm trap} = \frac{\mathbf{p}^2}{2\mu} + \frac{T}{4R^2}\mathbf{r}^2$ does **not** rescue point-like SHM; by the exact Mehler–Wigner transform,
     $$\sum_{n=0}^{\infty} e^{-E_{n,0}/T} |\langle\psi_B|\Phi_{n,0}\rangle|^2 = \frac{1}{\cosh^3 x} \int \frac{d^3r\,d^3p}{(2\pi\hbar)^3} \exp\!\left[-\frac{\tanh x}{x}\!\left(\frac{r^2}{4R^2} + \frac{p^2}{2\mu T}\right)\right] W_B(\mathbf{r},\mathbf{p})$$
     ($x = \hbar/(2\sqrt{2\mu T}\,R)$), verified to machine precision ($\le 8.5\times 10^{-16}$) for both Gaussian and exact MT-III deuteron eigenstates. A complete thermal precursor spectrum in a finite fireball is mathematically identical to **quantum Wigner coalescence**, yielding only $0.2189$ (MT-III $d$) at $R = 1.0\text{ fm}$ and recovering unity only in the macroscopic limit $R \gg r_B$.

2. **Theorem 2 (Exact Orthogonal $3\to 2$ Pion-Catalyzed Amplitude & Tan-Contact Finite-Size Duality):**
   - For the zero-range Bethe–Peierls halo ($\psi_B = \sqrt{\gamma/(2\pi)} e^{-\gamma r}/r$), the exact orthogonal-eigenstate $3\to 2$ spectator-recoil amplitude $\pi + d + \Lambda \to \pi + {}^3_\Lambda\text{H}$ is derived in closed form:
     $$\mathcal{I}(\mathbf{k},\mathbf{Q}) \equiv \langle\psi_B|e^{i\mathbf{Q}\cdot\mathbf{r}}|\psi_{\mathbf{k}}^{(+)}\rangle = \sqrt{8\pi\gamma}\left[\frac{1}{\gamma^2 + |\mathbf{k}+\mathbf{Q}|^2} - \frac{1}{(\gamma + ik)Q}\arctan\!\left(\frac{Q}{\gamma - ik}\right)\right],$$
     satisfying exact orthogonality $\mathcal{I}(\mathbf{k},\mathbf{0}) = 0$ identically and agreeing with direct radial quadrature to $7.54\times 10^{-8}$. This shows directly that a local short-range pion–constituent scattering kick $e^{i\mathbf{Q}\cdot\mathbf{r}}$ produces a finite continuum-to-halo transition amplitude without requiring a $10\text{ fm}$ strong force. We explicitly note, however, that the partial radial integrals of $\mathcal{I}(\mathbf{k},\mathbf{Q})$ are **oscillatory** rather than localized inside $r < 2\text{ fm}$ (for a finite-range square well $c = 2.5\text{ fm}$ at $Q = 1.5\text{ fm}^{-1}$, $|I(r \le r_{\max})/I(\infty)|$ swings from $2.186$ at $r_{\max} = 2.0\text{ fm}$ to $0.857$ at $5.0\text{ fm}$, $1.170$ at $8.0\text{ fm}$, and $0.860$ at $10.0\text{ fm}$).
   - In the small-source regime $r_0 \ll R \ll 1/\gamma$, the Gaussian source itself localizes the spatial overlap, giving the exact halo Wigner suppression $\mathcal{S}_{\rm halo}(R) = 2\sqrt{\pi}\gamma R\,\operatorname{erfcx}(2\gamma R) = \sqrt{2\pi}(R/r_{\rm rms}) + \mathcal{O}((R/r_{\rm rms})^2)$—linear in $R/r_{\rm rms}$ rather than cubic Gaussian $(R/r_{\rm rms})^3$, yielding a **$10.3\times\text{–}27.0\times$** enhancement at $R = 0.8\text{–}1.3\text{ fm}$—and reducing identically to the single-molecule Tan contact $C_{\rm mol} = 8\pi\gamma$: $B_2^{\rm halo}(R) \to \frac{3\pi}{8 m R^2} C_{\rm mol}$. This establishes the exact finite-size breakdown condition ($R_{\rm fire} \lesssim r_X = 1/(2\gamma_X)$) of the macroscopic $\gamma_X \to 0$ finite-yield limit of Braaten, Ingles & Pickett (PRL 2025, arXiv:2408.03935).

3. **Theorem 3 (Exact Two-Sided $V_c$-Independent Canonical SHM No-Go Theorem on $S_3$, Diagnosis of the 2026 Clash, and Full Quantum Wigner Evaluation):**
   - **Analytic two-sided canonical bound (Theorem 3A):** In the exact 2D $(B,S)$ canonical ensemble with *any* positive sector densities $n_N, n_Y, n_K > 0$ and *all* correlation volumes $V_c \in (0,\infty)$, we prove analytically **both** strict bounds
     $$1 < \frac{S_3^{\rm CSM}(V_c)}{S_3^{\rm GC}} = \frac{Z(3,-1)\,Z(1,0)}{Z(1,-1)\,Z(3,0)} < 3,$$
     with exact limits $3 - n_K(2n_N/n_Y + 3n_Y/n_N)V_c + \mathcal{O}(V_c^2) \to 3^-$ as $V_c \to 0^+$ and $1^+$ as $V_c \to \infty$: the lower bound $> 1$ follows from strict log-concavity of $I_n(z)$ ($\mathrm{STP}_2$) and Cauchy–Binet composition, while the upper bound $< 3$ follows from an exact Fourier–torus generating-function factorization into binomial sums $F_{A,B,C}(4,1)[3F_{A,B,C}(-2,1) - F_{A,B,C}(2,1)]$, single sign-change of $d_r$, Vandermonde's identity, and Abel summation. We show by explicit counterexample ($(n_N, n_Y, n_K) = (10^{-3}, 10, 10^{-3})$, where the ratio drops to $2.4692$ at $V_c = 0.0464$ then rises to $2.9942$ at $V_c = 21.54$) that global monotonicity in $V_c$ does *not* hold for arbitrary densities; monotonicity is verified numerically only along the physical 78-species HRG ray at $T_{\rm ch} = 156.5\text{ MeV}$ (both 2D $(B,S)$ and full 3D $(B,S,Q)$, rising from $1.0018$ in Pb–Pb to $1.1114$ in pp HM and $1.4819$ in pp MB). Because the analytically proved lower bound $> 1$ alone forbids any canonical suppression below $S_3^{\rm GC}$ for any $V_c > 0$, whereas ALICE data suppresses $S_3$ strongly toward small systems ($0.570\pm 0.170$ in Pb–Pb 2.76 TeV $\to 0.144\pm 0.042$ in pp HM $\to 0.133\pm 0.055$ in pp MB), point-like CSM is ruled out independently of $V_c$.
   - **Diagnosis of all three 2026 artifacts (Theorem 3B):**
     1. *ALICE (arXiv:2604.07949)* multiplied 1D femtoscopic radii $R_{\rm inv}$ by $2.25$ before applying Sun–Ko–Dönigus (arXiv:1812.05175), even though that formula already defines $R \equiv R_{\rm inv}$, inflating the extracted Gaussian radius from $4.24\text{–}4.59\text{ fm}$ (matching STAR's $4.69^{+0.56}_{-0.44}\text{ fm}$, $4.2\sigma$ tension with $B_\Lambda$) to $9.54\text{ fm}$.
     2. *STAR (arXiv:2607.28113)* paired non-Gaussian Hulthén $d$ and Congleton ${}^3_\Lambda\text{H}$ with charge-radius Gaussian $t$ ($b_t = 1.77\text{ fm}$) and ${}^3\text{He}$ ($b_{{}^3\text{He}} = 1.97\text{ fm}$, vs AV18+UIX point-nucleon matter radii $1.683, 1.715\text{ fm}$), causing an unphysical small-$R$ blowup of $S_3$ to $0.546$ (pp HM, $9.5\sigma$) and $0.886$ (pp MB, $13.8\sigma$) and the low-multiplicity plunge of $N_t N_p/N_d^2$ ($0.187$ in pp MB).
     3. *Andronic et al. (arXiv:2610.01289)* multiplied Müller's spatial overlap $\mathcal{S}_i^{\rm Muller}(V_{\Delta y=1})$ ($0.1888$ for $d$, $0.0086$ for ${}^3_\Lambda\text{H}$ in pp MB; $0.3818$ for ${}^3_\Lambda\text{H}$ in Pb–Pb) *on top of* $V_c = 1\,dV/dy$ canonical suppression, double-counting finite-size suppression in pp while showing $\mathcal{S}_{{}^3_\Lambda\text{H}}^{\rm Muller}(V_{\rm PbPb}) = 0.3818$ alone reproduces ALICE 5.02 TeV Pb–Pb ${}^3_\Lambda\text{H}/\Lambda = 1.60\times 10^{-6}$.
   - **Exact 3D+6D full quantum Wigner evaluation & pp wavefunction sensitivity (Section 3C):** Eliminating the smoothness approximation and charge-radius mismatch via exact 3D and 6D quantum Wigner kernels (MT-III $d$, AV18+UIX-matched 6D ${}^3\text{He}$/${}^3\text{H}$, unrescaled $R_{\rm inv}$) removes the $9.5\text{–}13.8\sigma$ small-$R$ pathology and reproduces ALICE pp HM $N_t N_p/N_d^2 = 0.535\pm 0.123$ ($0.536$, $0.00\sigma$). For $S_3$ in pp, however, the fixed-input prediction exhibits strong sensitivity to the short-distance $d\text{--}\Lambda$ wavefunction: the **two-body Congleton** parametrization ($Q_\Lambda = 1.17\text{ fm}^{-1}$) yields strictly monotonic $S_3 = 0.131$ (pp MB, $0.03\sigma$ from $0.133\pm 0.055$) $\to 0.161$ (pp HM, $0.40\sigma$ from $0.144\pm 0.042$) $\to 0.439$ (Pb–Pb 0–10%, $0.77\sigma$), whereas the **three-body EFT** parametrization ($Q_\Lambda = 2.50\text{ fm}^{-1}$, higher short-distance weight $P(r<3\text{ fm}) = 0.278$ vs $0.201$) yields $S_3 = \mathbf{0.257}$ (pp MB, **$2.27\sigma$ tension**) and $\mathbf{0.240}$ (pp HM, **$2.26\sigma$ tension**), rising to $0.463$ ($0.63\sigma$) in Pb–Pb. Thus the fixed-input framework eliminates the catastrophic mixed-ansatz divergence and qualitatively captures the suppression from Pb–Pb to pp, while leaving an open $\sim 2.3\sigma$ sensitivity to the short-distance ${}^3_\Lambda\text{H}$ wavefunction in pp.

4. **Theorem 4 (PDG HRG + Isentropic PCE + Kinetic Regeneration from Melted State & 3-Stage $N_t N_p/N_d^2$ Chronology):**
   - In a 78-species PDG light-flavor quantum HRG at $T_{\rm ch} = 156.5\text{ MeV}$, the primordial nucleon fraction is $f_{\rm res} = n_p^{\rm prim}/n_p^{\rm tot} = 0.3554$, predicting the resonance-fed deuteron fraction via $F_{\rm res}^d = 1 - f_{\rm res}^2 = \mathbf{87.37\%}$, matching the ALICE *Nature* 2025 measurement of $88.9 \pm 6.3\%$ (arXiv:2504.02393) to **$0.24\sigma$**.
   - Integrating the relativistic $\Delta(1232)$-catalyzed kinetic rate equation over the exact isentropic PCE trajectory ($T = 156.5 \to 100\text{ MeV}$, $V/V_{\rm ch} = 3.05$, $\mu_\pi = 87.7\text{ MeV}$, $\mu_N = 334.9\text{ MeV}$) from a **completely melted initial state** $R_d(T_m) = 0$ at $T_m = 135\text{ MeV}$ (Tang *et al.*, Dec 2026, arXiv:2612.37108) yields optical depth $\mathcal{N}_{\rm eq} = 3.93$ in central Pb–Pb ($98.0\%$ initial-condition memory erasure; only $1.5\%$ difference between $R_d(T_m)=0$ and $1.0$). Dressing point-like PCE regeneration ($R_d^{\rm pt} = 1.267\times\text{SHM}$) by exact Section 3C full quantum Wigner factors at central Pb–Pb ($\mathcal{S}_d = 0.7987$, $\mathcal{S}_{{}^3\text{He}} = 0.6849$, $\mathcal{S}_{{}^3_\Lambda\text{H}} = 0.4095$ [2b] / $0.4323$ [3b-EFT]) produces a near-exact cancellation for compact clusters—$d/p = \mathbf{1.012\times\text{SHM}}$ (apparent SHM temperature **$T_{\rm app} = 157.0\text{ MeV}$**, vs ALICE $T_{\rm nuclei} = 159\pm 5\text{ MeV}$ and $T_{\rm ch} = 156.5\text{ MeV}$) and ${}^3\text{He}/p = \mathbf{0.939\times\text{SHM}}$—while leaving a factor **$1.69\text{–}1.78\times$ suppression** for the halo hypertriton (${}^3_\Lambda\text{H}/\Lambda = 0.561\text{–}0.593\times\text{SHM}$, consistent with ALICE 5.02 TeV Pb–Pb arXiv:2405.19839).
   - Finally, the exact 3-stage $N_t N_p/N_d^2$ chronology identity explains why $d/p$ mimics SHM while $N_t N_p/N_d^2$ falsifies SHM at $>18\sigma$: Stage 1 ($T_{\rm ch} = 156.5\text{ MeV}$, $f_{\rm free} = 0.355$) gives $0.907$ (STAR Thermal-FIST: $0.862\text{–}0.895$, $\chi^2/\text{NDF}=374.3/4$); Stage 2 (PCE at $T_{\rm kf}=100\text{ MeV}$ before final $\Delta\to N\pi$ decay, $f_{\rm free}=0.482$) gives $0.658$; only Stage 3 (post-$\Delta$-decay final formation, $f_{\rm free}\to 1$, locked to ALICE's $F_{\rm res}^d = 88.9\%$) drops by $f_{\rm free}$ to the 2D boost-invariant asymptote $0.385\text{–}0.422$ (finite-size dressed $0.412\text{–}0.536$).

## Claim

partial result

## Which open part

This submission addresses the core theoretical and quantitative microscopic discrimination problem for $A = 2$ and $A = 3$ light nuclei and hypernuclei ($d$, ${}^3\text{H}$, ${}^3\text{He}$, ${}^3_\Lambda\text{H}$) explicitly restated as open in Andronic *et al.* (2026, arXiv:2604.07564, §2 & §4) and contested in the 2026 literature (ALICE arXiv:2604.07949, STAR arXiv:2607.28113, Andronic *et al.* arXiv:2610.01289):

1. **Quantitatively bounds the compact-droplet SHM hypothesis** (arXiv:1710.09425 Conclusions; arXiv:2604.07564 §4; arXiv:2610.01289 §5; making Cohen & Pradeep arXiv:2410.05569 §IV mathematically rigorous) via two strictly valid, zero-gap variational upper bounds over $L^2(\mathbb{R}^3)$ (pure Hilbert-space overlap $f_{\rm rms}$ and exact quantum-Boltzmann $\mathcal{B}_{\rm exact}$, plus entangled 6D 3-body overlap $f_{\rm ent}^{(3)}$ and exact minimum excitation energy $\Delta E_{\min}$), together with the exact Mehler–Wigner trace completeness theorem proving that summing all thermally populated confined precursor states is identical to finite-size quantum Wigner coalescence.
2. **Addresses the short-range interaction objection against coalescence** (arXiv:2604.07564 §4; arXiv:2610.01289 §5) by deriving the exact closed-form orthogonal-eigenstate $3\to 2$ spectator-recoil amplitude $\mathcal{I}(\mathbf{k},\mathbf{Q})$ (showing a local pion kick populates the $10.4\text{ fm}$ halo while honestly noting that the partial radial integral is oscillatory rather than localized inside $2\text{ fm}$), and by proving the exact Tan-contact linear small-source scaling law and the finite-size breakdown condition of Braaten *et al.* (arXiv:2408.03935).
3. **Closes the $V_c$-flexibility loophole in canonical SHM** on $S_3$ via an analytically proved two-sided bound ($1 < S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$ for all $V_c > 0$ and all positive sector densities), diagnoses the three quantitative artifacts causing the 2026 ALICE/STAR/Andronic clash, and quantifies full 3D+6D quantum Wigner coalescence (without the smoothness approximation) for both 2-body Congleton and 3-body EFT hypertriton wavefunctions across $pp$, isobar, and Pb–Pb collisions.
4. **Quantitatively explains the "apparent $T_{\rm ch} \approx 156\text{ MeV}$ paradox"** by showing how $\Delta(1232)$-catalyzed PCE kinetic regeneration from a melted state ($T_m = 135\text{ MeV}$) erases $98\%$ of hadronization memory and cancels exact full-Wigner finite-size/finite-$T$ suppression to within $1\text{–}6\%$ for compact $d$ and ${}^3\text{He}$ ($T_{\rm app} = 157.0\text{ MeV}$), while breaking this degeneracy in ${}^3_\Lambda\text{H}$ and in the 3-stage $N_t N_p/N_d^2$ chronology locked to ALICE *Nature* 2025.

**Remaining open parts (why this is classified honestly as `partial result` rather than `full solution`):** Resolving the $\sim 2.3\sigma$ tension between the three-body EFT ($Q_\Lambda = 2.50\text{ fm}^{-1}$) and two-body Congleton ($Q_\Lambda = 1.17\text{ fm}^{-1}$) ${}^3_\Lambda\text{H}$ wavefunctions in pp collisions (including exact 3-body Faddeev–Yakubovsky non-factorized Wigner densities, $B_\Lambda$ uncertainties, and finite-source/canonical effects in pp), a complete real-time non-equilibrium QCD/hadronic transport treatment of $A \ge 4$ states (${}^4\text{He}$, ${}^4_\Lambda\text{H}$, ${}^4_\Lambda\text{He}$, unstable ${}^4\text{Li}$ and excited ${}^4\text{He}^*$ feed-down), realistic anisotropic 3D blast-wave/jet space-momentum correlations, and full in-medium 3-body $T$-matrix melting of $A=3,4$ clusters remain open for future work.

## Derivation

### 1. Theorem 1: Valid Variational Bounds on Compact-Droplet SHM & Mehler–Wigner Trace Completeness

#### 1A. Pure-Overlap, Exact Quantum-Boltzmann, and Energy-Cost Bounds on Compact Precursors

Suppose a nucleus $B$ with exact central relative Hamiltonian $H = -\frac{\hbar^2}{2\mu}\nabla^2 + V(r)$ and $s$-wave ground-state eigenfunction $H|\psi_B\rangle = E_B|\psi_B\rangle$ ($E_B = -B_0 < 0$) is produced at chemical freeze-out $T_{\rm ch} = 156.5\text{ MeV}$ as a normalized compact color-singlet precursor $|\Phi\rangle \in L^2(\mathbb{R}^3)$ ($\|\Phi\| = 1$) with rms relative separation $\langle\Phi|r^2|\Phi\rangle^{1/2} \le R_0$. Even assuming *zero* subsequent inelastic breakup during hadronic expansion, sudden projection onto the asymptotic bound state succeeds with probability $|\langle\psi_B|\Phi\rangle|^2$.

**Direction of Jensen's inequality (critical correction).** Because $E \mapsto e^{-(E - E_B)/T}$ is strictly convex and $H - E_B \ge 0$, for any normalized state $|\Phi\rangle$ in the canonical thermal ensemble $\rho = Z^{-1} e^{-H/T}$, the relative thermal weight $W[\Phi] \equiv \langle\Phi|e^{-(H - E_B)/T}|\Phi\rangle$ satisfies the exact two-sided chain:
$$\exp\!\left(-\frac{\langle\Phi|H|\Phi\rangle - E_B}{T}\right) \;\le\; \langle\Phi|e^{-(H - E_B)/T}|\Phi\rangle \;\le\; 1.$$
In particular, $e^{-(\langle\Phi|H|\Phi\rangle - E_B)/T}$ is a **lower bound** on $\langle\Phi|e^{-(H - E_B)/T}|\Phi\rangle$, not an upper bound. (Indeed, as verified below for the MT-III deuteron at $R_0 = 1.0\text{ fm}$, compact states achieve $|\langle\psi_d|\Phi\rangle|^2 \langle\Phi|e^{-(H-E_d)/T_{\rm ch}}|\Phi\rangle = 0.1981$, exceeding the maximum $0.1540$ of $|\langle\psi_d|\Phi\rangle|^2 e^{-(\langle\Phi|H|\Phi\rangle - E_d)/T_{\rm ch}}$.) We therefore derive three strictly valid, assumption-transparent bounds:

**(i) Pure Hilbert-Space Overlap Bound $f_{\rm rms}(R_0)$ (completely Hamiltonian- and temperature-independent).**
If the precursor's statistical production weight relative to a point-like ground-state cluster cannot exceed unity (which holds for *any* positive excitation spectrum or hidden-color penalty, regardless of the short-distance QCD Hamiltonian), then $N_B^{\rm droplet}[\Phi]/N_B^{\rm SHM} \le |\langle\psi_B|\Phi\rangle|^2$. For *every* $\lambda \ge 0$ and *every* normalized $|\Phi\rangle \in L^2(\mathbb{R}^3)$ (all partial waves $\ell \ge 0$) satisfying $\langle\Phi|r^2|\Phi\rangle \le R_0^2$, the Cauchy–Schwarz inequality gives
$$|\langle\psi_B|\Phi\rangle|^2 = \left|\left\langle (1 + \lambda r^2)^{-1/2}\psi_B \,\Big|\, (1 + \lambda r^2)^{1/2}\Phi \right\rangle\right|^2 \le \langle\psi_B|(1+\lambda r^2)^{-1}|\psi_B\rangle\,\langle\Phi|(1+\lambda r^2)|\Phi\rangle \le (1 + \lambda R_0^2)\int_0^\infty \frac{|u_B(r)|^2}{1+\lambda r^2}\,dr.$$
Equality holds with **zero duality gap** at the pure $s$-wave state $|\Phi^*\rangle \propto (1 + \lambda^* r^2)^{-1}|\psi_B\rangle$ where $\lambda^* > 0$ uniquely solves $\langle\Phi^*|r^2|\Phi^*\rangle = R_0^2$ (whenever $R_0 < \langle r^2\rangle_{\psi_B}^{1/2}$).

By the same 6D Cauchy–Schwarz argument, for *any* normalized (even arbitrarily entangled!) 3-body precursor $|\Phi^{(3)}\rangle \in L^2(\mathbb{R}^6)$ with $\langle r_{np}^2\rangle_\Phi \le R_0^2$ and $\langle r_{d\Lambda}^2\rangle_\Phi \le R_0^2$ projected onto the cluster state $|\psi_d \otimes \psi_{d\Lambda}\rangle$, every $\nu \ge 0$ and $\theta \in (0, 1)$ certifies
$$|\langle\psi_d \otimes \psi_{d\Lambda}|\Phi^{(3)}\rangle|^2 \le (\nu + R_0^2)\iint_0^\infty \frac{|u_d(r_1)|^2 |u_{d\Lambda}(r_2)|^2}{\nu + \theta r_1^2 + (1-\theta)r_2^2}\,dr_1\,dr_2 \equiv \mathcal{D}_{\rm ent}^{(3)}(\nu, \theta).$$
(In 6D, $|u_d(r_1)|^2 |u_{d\Lambda}(r_2)|^2 \sim r_1^2 r_2^2$ near the origin, so the $\nu \to 0^+$ integral converges smoothly and yields an exact $R_0^2$-scaling bound at small $R_0$.) For factorized 3-body states $|\Phi_{np}\rangle \otimes |\Phi_{d\Lambda}\rangle$, the bound tightens to $f_{\rm fact}^{(3)}(R_0) = f_{\rm rms, d}(R_0)\, f_{\rm rms, d\Lambda}(R_0)$.

**(ii) Exact Quantum-Boltzmann Primal–Dual Upper Bound $\mathcal{B}_{\rm exact}(R_0, T_{\rm ch})$ (no Jensen approximation).**
When the compact precursor's thermal weight is evaluated in the canonical thermal ensemble $\rho \propto e^{-H/T_{\rm ch}}$ of the relative nuclear Hamiltonian $H$, its relative yield is
$$\mathcal{B}_{\rm exact}(R_0, T_{\rm ch}) \equiv \sup_{\substack{\|\Phi\| = 1 \\ \langle\Phi|r^2|\Phi\rangle \le R_0^2}} |\langle\psi_B|\Phi\rangle|^2 \, \langle\Phi|e^{-(H - E_B)/T_{\rm ch}}|\Phi\rangle.$$
Setting $P_B \equiv |\psi_B\rangle\langle\psi_B|$ and $W \equiv e^{-(H - E_B)/T_{\rm ch}}$ ($0 < W \le I$), the exact AM-GM inequality $\sqrt{ab} \le \frac{1}{2}(\tau a + \tau^{-1} b)$ ($\tau > 0$) plus Lagrangian relaxation with $\mu \ge 0$ yields, for *every* normalized $|\Phi\rangle \in L^2(\mathbb{R}^3)$ with $\langle\Phi|r^2|\Phi\rangle \le R_0^2$,
$$\sqrt{\langle\Phi|P_B|\Phi\rangle\,\langle\Phi|W|\Phi\rangle} \le \frac{1}{2}\langle\Phi|\!\left(\tau P_B + \frac{1}{\tau}W - \mu(r^2 - R_0^2)\right)\!|\Phi\rangle \le \frac{1}{2}\!\left[\lambda_{\max}^{L^2(\mathbb{R}^3)}\!\big(A(\tau,\mu)\big) + \mu R_0^2\right],$$
where $A(\tau,\mu) \equiv \tau P_B + \tau^{-1} W - \mu r^2$. Squaring gives the strictly valid upper bound
$$\mathcal{B}_{\rm exact}(R_0, T_{\rm ch}) \le \mathcal{D}_{\rm exact}(\tau, \mu) \equiv \frac{1}{4}\!\left[\lambda_{\max}^{L^2(\mathbb{R}^3)}\!\big(A(\tau,\mu)\big) + \mu R_0^2\right]^2 \qquad \forall\,\tau > 0,\;\mu \ge 0.$$

*Reduction to the $s$-wave sector over all of $L^2(\mathbb{R}^3)$:* Because $P_B$, $H$, and $r^2$ are rotationally invariant, $A(\tau,\mu) = \bigoplus_{\ell=0}^\infty A_\ell(\tau,\mu)$ with $A_0 = \tau P_B + \tau^{-1} W_0 - \mu r^2$ and $A_\ell = \tau^{-1} W_\ell - \mu r^2$ for $\ell \ge 1$, where $H_\ell = H_0 + U_\ell$ has nonnegative centrifugal barrier $U_\ell(r) = \frac{\hbar^2 \ell(\ell+1)}{2\mu r^2} \ge 0$. Since the Dirichlet radial heat kernel $K_0(r,r';\beta) = \langle r|e^{-\beta H_0}|r'\rangle$ is strictly positive (equivalently, on the finite-difference grid $-H_0$ is a Metzler matrix), the Lie–Trotter product formula implies the pointwise heat-kernel domination
$$0 \le K_\ell(r, r'; \beta) \le K_0(r, r'; \beta) \qquad \forall\, r, r' > 0,\;\; \forall\, \ell \ge 1.$$
Hence for every normalized radial state $u$ in any $\ell \ge 1$ sector,
$$\langle u | A_\ell(\tau, \mu) | u \rangle \le \frac{1}{\tau}\langle |u| | W_0 | |u| \rangle - \mu\langle |u| | r^2 | |u| \rangle \le \langle |u| | A_0(\tau, \mu) | |u| \rangle \le \lambda_{\max}\big(A_0(\tau, \mu)\big),$$
proving $\lambda_{\max}^{L^2(\mathbb{R}^3)}(A(\tau,\mu)) = \lambda_{\max}(A_0(\tau,\mu))$ globally! Moreover, $L(\tau,\mu) = \lambda_{\max}(A_0(\tau,\mu)) + \mu R_0^2$ is globally convex on $(0,\infty) \times [0,\infty)$ with exact Hellmann–Feynman gradient $(\partial_\tau L, \partial_\mu L) = (a - b/\tau^2,\, R_0^2 - \langle r^2\rangle)$, so at the stationary point ($\tau^* = \sqrt{b^*/a^*}$, $\langle r^2\rangle_{\Phi^*} = R_0^2$) strong duality holds with **zero duality gap**: $\mathcal{D}_{\rm exact}(\tau^*,\mu^*) = \mathcal{B}_{\rm primal}(\Phi^*) = \mathcal{B}_{\rm exact}(R_0, T_{\rm ch})$.

**(iii) Exact Minimum Excitation Energy $\Delta E_{\min}(R_0)$ & Single-Energy Model Assumption.**
Independently of any thermal-weight ansatz, the exact variational minimum excitation energy of any state with $\langle r^2\rangle_\Phi^{1/2} \le R_0$ is $\Delta E_{\min}(R_0) \equiv \inf_{\|\Phi\|=1,\langle r^2\rangle_\Phi \le R_0^2}(\langle\Phi|H|\Phi\rangle - E_B) = \sup_{\alpha \ge 0}[\lambda_0(H - E_B + \alpha r^2) - \alpha R_0^2]$, directly testing Andronic *et al.*'s requirement $\Delta E \le 40\text{ MeV}$ (arXiv:1710.09425). Only under the *explicit model assumption* that a compact precursor behaves as a single definite-energy resonance with Boltzmann penalty $e^{-(\langle\Phi|H|\Phi\rangle - E_B)/T_{\rm ch}}$ (not as an upper bound on $\langle\Phi|e^{-(H-E_B)/T_{\rm ch}}|\Phi\rangle$) does one obtain the tighter model-dependent values (e.g., $0.1540$ for MT-III $d$ at $R_0 = 1.0\text{ fm}$). All conclusions below rely exclusively on the strictly valid bounds $f_{\rm rms}$, $\mathcal{B}_{\rm exact}$, and $\Delta E_{\min}$.

Evaluating these bounds on a Dirichlet finite-difference grid ($r_j = j\,\Delta r$, $u(0) = 0$; grid-converged to $<0.1\%$ between $N = 600$ and $N = 900$) at $T_{\rm ch} = 156.5\text{ MeV}$ gives:

- **Deuteron ($\mu_d = m_N/2$) at $R_0 = 1.0\text{ fm}$ (and $1.5\text{ fm}$):**
  - *Malfliet–Tjon MT-III* (realistic repulsive core, $B_d = 2.2359\text{ MeV}$, $r_m = 1.981\text{ fm}$): pure overlap **$f_{\rm rms}(1.0\text{ fm}) = 0.3018$** ($0.5689$ at $1.5\text{ fm}$); exact quantum-Boltzmann **$\mathcal{B}_{\rm exact}(1.0\text{ fm}, T_{\rm ch}) = 0.1981$** ($0.5121$ at $1.5\text{ fm}$), realized at overlap $0.2945$ and true thermal weight $\langle e^{-(H-E_d)/T_{\rm ch}}\rangle = 0.6726 > e^{-125.57/156.5} = 0.4483$; minimum excitation energy **$\Delta E_{\min}(1.0\text{ fm}) = 82.63\text{ MeV}$** ($>2\times$ the $40\text{ MeV}$ threshold of arXiv:1710.09425).
  - *Square well* ($c = 2.24\text{ fm}$, $V_0 = 29.92\text{ MeV}$): $f_{\rm rms}(1.0\text{ fm}) = 0.3129$, $\mathcal{B}_{\rm exact}(1.0\text{ fm}) = 0.2160$, $\Delta E_{\min}(1.0\text{ fm}) = 65.61\text{ MeV}$.
  - *Coreless Bargmann–Hulthén* ($\alpha = 0.2316, \beta = 1.38\text{ fm}^{-1}$): $f_{\rm rms}(1.0\text{ fm}) = 0.4127$, $\mathcal{B}_{\rm exact}(1.0\text{ fm}) = 0.3385$, $\Delta E_{\min}(1.0\text{ fm}) = 31.90\text{ MeV}$.
- **Hypertriton ($d\text{--}\Lambda$, $B_\Lambda = 0.148\text{ MeV}$, $r_{d\Lambda}^{\rm rms} = 10.46\text{–}10.71\text{ fm}$) across SW ($c=2.5\text{ fm}$), WS ($R=2.5, a=0.5\text{ fm}$), and Gaussian EFT ($r_g=2.0\text{ fm}$):**
  - At $R_0 = 1.0\text{ fm}$: pure overlap **$f_{\rm rms} = 0.1007\text{–}0.1180$**; exact quantum-Boltzmann **$\mathcal{B}_{\rm exact} = 0.0677\text{–}0.0832$**; minimum energy cost **$\Delta E_{\min} = 45.22\text{–}50.97\text{ MeV}$**.
  - At $R_0 = 1.5\text{ fm}$: $f_{\rm rms} = 0.2046\text{–}0.2355$; $\mathcal{B}_{\rm exact} = 0.1755\text{–}0.2053$.
  - Sweeping $B_\Lambda \in \{105, 148, 163, 200\}\text{ keV}$ (SW $c = 2.5\text{ fm}$): $f_{\rm rms}(1.0\text{ fm}) = 0.1031\text{–}0.1330$, $\mathcal{B}_{\rm exact}(1.0\text{ fm}) = 0.0704\text{–}0.0920$.
- **Simultaneous 3-body compact droplet ($pn\Lambda$ / 9-quark bag, MT-III $d$ + SW/WS/Gauss $d\text{--}\Lambda$):**
  - At $R_0 = 1.0\text{ fm}$: factorized pure overlap **$f_{\rm fact}^{(3)} \le 0.0304\text{–}0.0356$** ($\le 3.6\%$ of SHM); *arbitrarily entangled* 6D pure overlap **$f_{\rm ent}^{(3)} \le 0.0664\text{–}0.0741$** ($\le 7.4\%$ of SHM, with zero factorization and zero thermal-weight assumptions); factorized exact quantum-Boltzmann **$\mathcal{B}_{\rm fact}^{(3)} \le 0.0134\text{–}0.0165$** ($\le 1.7\%$ of SHM), with $\Delta E_{\min}^{\rm tot} = 127.9\text{–}133.6\text{ MeV}$.
  - At $R_0 = 1.5\text{ fm}$: $f_{\rm fact}^{(3)} \le 0.1164\text{–}0.1340$, $f_{\rm ent}^{(3)} \le 0.1493\text{–}0.1666$, $\mathcal{B}_{\rm fact}^{(3)} \le 0.0899\text{–}0.1051$.

#### 1B. Exact Mehler–Wigner Trace Completeness Identity (Closing the Multi-State Loophole)

Can compact-droplet SHM be rescued by summing over an infinite tower of excited thermal precursor states $|\Phi_{n,0}\rangle$ confined inside a fireball of radius $R$? Modeling the confining fireball by the 3D harmonic trap $H_{\rm trap} = \frac{\mathbf{p}^2}{2\mu} + \frac{T}{4R^2}\mathbf{r}^2$ ($\hbar\omega = \hbar\sqrt{T/(2\mu R^2)}$), whose classical thermal phase-space density $e^{-H_{\rm trap}/T} = e^{-r^2/(4R^2) - p^2/(2\mu T)}$ matches the exact Gaussian femtoscopic source, completeness of the trap eigenbasis and the exact Mehler formula for the Wigner transform of $e^{-\beta H_{\rm trap}}$ ($\beta = 1/T$, $x \equiv \frac{\beta\hbar\omega}{2} = \frac{\hbar}{2\sqrt{2\mu T}\,R}$) yield the **exact operator identity** valid for *any* normalized $s$-wave bound state $|\psi_B\rangle$:
$$\sum_{n=0}^{\infty} e^{-E_{n,0}/T} |\langle\psi_B|\Phi_{n,0}\rangle|^2 = \operatorname{Tr}\!\left(|\psi_B\rangle\langle\psi_B|\,e^{-H_{\rm trap}/T}\right) = \frac{1}{\cosh^3 x} \int \frac{d^3r\,d^3p}{(2\pi\hbar)^3} \exp\!\left[-\frac{\tanh x}{x}\!\left(\frac{r^2}{4R^2} + \frac{p^2}{2\mu T}\right)\right] W_B(\mathbf{r},\mathbf{p}).$$
For every hadronic fireball ($R \gtrsim 0.8\text{ fm}$), $x \le 0.32$ and $\frac{\tanh x}{x} \ge 0.97$; in the $x \to 0$ limit the right-hand side is identically the full finite-$T$ quantum Wigner coalescence integral $\mathcal{S}_B^{\rm Wigner}(R, T)$. Summing all infinitely many thermal precursor states in a compact source therefore *is* quantum Wigner coalescence: at $R = 1.0\text{ fm}$, $T = 156.5\text{ MeV}$, the full infinite sum gives $0.13305$ (Gaussian $d$) and $0.21886$ (exact MT-III $d$)—never recovering point-like SHM ($\mathcal{S}_B \to 1$ only when $R \gg r_B$).

---

### 2. Theorem 2: Exact Orthogonal $3\to 2$ Pion-Catalyzed Amplitude & Tan-Contact Finite-Size Duality

#### 2A. Exact Closed-Form Orthogonal Amplitude (and Oscillatory Behavior of Partial Radial Integrals)

Andronic *et al.* (arXiv:2604.07564 §4; arXiv:2610.01289 §5) argue that because the strong interaction has range $1\text{–}2\text{ fm}$, a $\Lambda$ and $d$ cannot coalesce into a $10\text{ fm}$ hypertriton. In pion-catalyzed $3\to 2$ formation $\pi(\mathbf{p}_\pi) + d + \Lambda \to \pi(\mathbf{p}'_\pi) + {}^3_\Lambda\text{H}$ with pion momentum transfer $\mathbf{Q} = \mathbf{p}_\pi - \mathbf{p}'_\pi$ (thermal scale $Q \sim 1.0\text{–}1.5\text{ fm}^{-1} \approx 200\text{–}300\text{ MeV}/c$), the pion interacts *locally* via the short-range $\pi N / \pi d$ force with a single constituent, transferring recoil momentum to the relative coordinate via the operator $e^{i\mathbf{Q}\cdot\mathbf{r}}$ (up to mass-fraction rescaling) between the *orthogonal* scattering eigenstate $|\psi_{\mathbf{k}}^{(+)}\rangle$ and bound eigenstate $|\psi_B\rangle$ of the **same** $d\text{--}\Lambda$ Hamiltonian.

In the zero-range Bethe–Peierls model ($\gamma = 0.068\text{ fm}^{-1}$, $r_{\rm rms} = 1/(\sqrt{2}\gamma) = 10.40\text{ fm}$),
$$\psi_B(r) = \sqrt{\frac{\gamma}{2\pi}}\frac{e^{-\gamma r}}{r}, \qquad \psi_{\mathbf{k}}^{(+)}(\mathbf{r}) = e^{i\mathbf{k}\cdot\mathbf{r}} - \frac{1}{\gamma + ik}\frac{e^{ikr}}{r}.$$
Evaluating $\mathcal{I}(\mathbf{k},\mathbf{Q}) \equiv \int d^3r\,\psi_B^*(r)\,e^{i\mathbf{Q}\cdot\mathbf{r}}\,\psi_{\mathbf{k}}^{(+)}(\mathbf{r})$ analytically via $\int d^3r\,\frac{e^{-\gamma r}}{r} e^{i\mathbf{q}\cdot\mathbf{r}} = \frac{4\pi}{\gamma^2 + q^2}$ and $\int_0^\infty dr\, e^{-(\gamma - ik)r}\frac{\sin(Qr)}{Qr} = \frac{1}{Q}\arctan\!\left(\frac{Q}{\gamma - ik}\right)$ gives the **exact closed-form orthogonal amplitude**:
$$\mathcal{I}(\mathbf{k},\mathbf{Q}) = \sqrt{8\pi\gamma}\left[\frac{1}{\gamma^2 + |\mathbf{k}+\mathbf{Q}|^2} - \frac{1}{(\gamma + ik)Q}\arctan\!\left(\frac{Q}{\gamma - ik}\right)\right].$$
As $Q \to 0$, $\frac{1}{Q}\arctan\!\left(\frac{Q}{\gamma - ik}\right) \to \frac{1}{\gamma - ik}$, so $\mathcal{I}(\mathbf{k},\mathbf{0}) = \sqrt{8\pi\gamma}\left[\frac{1}{\gamma^2+k^2} - \frac{1}{\gamma^2+k^2}\right] = 0$ **identically** (eliminating the spurious $Q \to 0$ artifact of naive plane-wave Born approximations), while $\mathcal{I}(\mathbf{k},\mathbf{Q}) \neq 0$ for thermal pion recoil $Q \neq 0$ (verified to $7.54\times 10^{-8}$ against direct radial quadrature). Thus, a local short-range pion–constituent scattering vertex produces a nonzero continuum-to-halo transition amplitude without needing any long-range $10\text{ fm}$ $d\text{--}\Lambda$ force.

**Explicit caveat (withdrawal of short-distance localization of partial amplitudes):** Because the spectator-recoil operator $e^{i\mathbf{Q}\cdot\mathbf{r}}$ acts over all $r$ and the radial integrand $u_b(r) j_0(Qr) u_k(r)$ decays slowly as $e^{-\gamma r}/r$ times oscillatory factors, the partial radial integrals $I(r \le r_{\max})/I(\infty)$ **oscillate substantially** across $r \sim 2\text{–}10\text{ fm}$ and do *not* demonstrate strict short-distance localization inside $r < 2\text{ fm}$. Specifically, for an exact finite-range square well ($c = 2.5\text{ fm}$, $V_0 = 12.58\text{ MeV}$, orthogonal $s$-wave eigenstates $|\langle u_b|u_k\rangle| = 6.76\times 10^{-5}$) at $k = 0.30\text{ fm}^{-1}$:
- At $Q = 1.0\text{ fm}^{-1}$, $|I(r \le r_{\max})/I(\infty)|$ equals $0.549$ ($r < 1.5\text{ fm}$), $0.926$ ($2.0\text{ fm}$), $1.285$ ($3.0\text{ fm}$), $1.081$ ($5.0\text{ fm}$), $0.971$ ($8.0\text{ fm}$), and $0.901$ ($10.0\text{ fm}$).
- At $Q = 1.5\text{ fm}^{-1}$, it swings strongly: **$2.186$** ($r < 2.0\text{ fm}$), $1.432$ ($3.0\text{ fm}$), **$0.857$** ($5.0\text{ fm}$), $1.170$ ($8.0\text{ fm}$), and $0.860$ ($10.0\text{ fm}$), reflecting strong destructive cancellation between the inner core ($r \le 2.5\text{ fm}$) and outer halo ($r > 2.5\text{ fm}$).

#### 2B. Exact Tan-Contact Duality & Finite-Size Breakdown of Braaten–Ingles–Pickett (2025)

In contrast to the oscillatory plane-wave recoil integral, projecting the halo density $|\psi_B(r)|^2 = \frac{\gamma}{2\pi r^2} e^{-2\gamma r}$ (whose short-distance weight is fixed by the single-molecule Tan contact $C_{\rm mol} = 8\pi\gamma$) onto an isotropic Gaussian fireball source $\mathcal{S}_2(\mathbf{r}) = (4\pi R^2)^{-3/2} e^{-r^2/(4R^2)}$ *is* exponentially localized to $r \lesssim 2R$, yielding the exact analytic suppression factor
$$\mathcal{S}_{\rm halo}(R) = 2\sqrt{\pi}\,\gamma R\,\operatorname{erfcx}(2\gamma R) = \sqrt{2\pi}\frac{R}{r_{\rm rms}} + \mathcal{O}\!\left(\frac{R^2}{r_{\rm rms}^2}\right),$$
linear in $R/r_{\rm rms}$ rather than cubic Gaussian $\mathcal{S}_G(R) = (1 + r_{\rm rms}^2/(6R^2))^{-3/2} \propto (R/r_{\rm rms})^3$, yielding a **$27.0\times$** enhancement at $R = 0.8\text{ fm}$ and **$10.3\times$** at $R = 1.3\text{ fm}$. Substituting into $B_2(R) = \frac{3\pi^{3/2}}{2mR^3}\mathcal{S}_{\rm halo}(R)$ yields the exact identity
$$B_2^{\rm halo}(R) = \frac{3\pi}{8 m R^2} C_{\rm mol}\,\operatorname{erfcx}(2\gamma R) \xrightarrow{\gamma R \ll 1} \frac{3\pi}{8 m R^2} C_{\rm mol} \propto B_0^{1/2} R^{-2}.$$
This resolves the tension with Braaten, Ingles & Pickett (PRL 2025, arXiv:2408.03935), who predicted a *nonzero* molecule yield as $\gamma_X \to 0$ ($B_0 \to 0$) via unitary RG evolution $\mathcal{C}(\tau) \propto V(\tau)^{-4/3}$ from kinetic freeze-out out to the inter-pion crossover spacing $r_\pi(\tau_X) \sim r_X = 1/(2\gamma_X)$. That macroscopic RG scaling requires the fireball homogeneity radius to satisfy $R_{\rm fire} \gg r_X$. Whenever $R_{\rm fire} \lesssim r_X$ (which holds for the hypertriton in $pp$, $p\text{--Pb}$, isobars, and even central Pb–Pb where $R_{\rm inv} = 5.12\text{ fm} < r_{d\Lambda} \approx 10.6\text{ fm}$), free-streaming cuts off unitary evolution at scale $R_{\rm fire}$, replacing the finite $\gamma \to 0$ plateau by the linear $\gamma R_{\rm fire} \propto B_\Lambda^{1/2} R_{\rm fire}$ finite-size law measured by ALICE and STAR.

---

### 3. Theorem 3: Exact Two-Sided Canonical $S_3$ Bounds, 2026 Clash Diagnosis, and Full Quantum Wigner Evaluation

#### 3A. Complete Analytic Proof of $1 < S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$ for All $V_c > 0$ (and Non-Monotonicity Counterexample)

In the canonical statistical model (CSM) with exact $(B, S)$ conservation in correlation volume $V_c > 0$ at vanishing chemical potentials, let $x_N = V_c n_N$, $x_Y = V_c n_Y$, $x_K = V_c n_K > 0$ for arbitrary positive charge-sector densities $n_N = n_{B=1,S=0}$, $n_Y = n_{B=1,S=-1}$, $n_K = n_{B=0,S=+1}$. The partition function in sector $(B, S = -q)$ is
$$Z(B, -q) = \sum_{m=-\infty}^{\infty} I_{B-m}(2x_N)\,I_m(2x_Y)\,I_{m-q}(2x_K) = \frac{1}{(2\pi)^2}\iint_{[0,2\pi)^2} e^{2x_N\cos\theta + 2x_Y\cos(\theta+\phi) + 2x_K\cos\phi} e^{-i(B\theta + q\phi)}\,d\theta\,d\phi,$$
and the canonical correction to $S_3 = ({}^3_\Lambda\text{H}/{}^3\text{He})/(\Lambda/p)$ is
$$\frac{S_3^{\rm CSM}(V_c)}{S_3^{\rm GC}} = \frac{Z(3,-1)\,Z(1,0)}{Z(1,-1)\,Z(3,0)}.$$

**Part 1 — Analytic proof of the lower bound $S_3^{\rm CSM}(V_c)/S_3^{\rm GC} > 1$ for all $x_N, x_Y, x_K > 0$:**
For any $z > 0$ and all $k \in \mathbb{Z}$, strict log-concavity of modified Bessel functions $I_k(z)^2 > I_{k-1}(z)I_{k+1}(z)$ implies that $K_N(B,m) \equiv I_{B-m}(2x_N)$ is strictly totally positive of order 2 ($\mathrm{STP}_2$) in $(B,m) \in \mathbb{Z}^2$, and $K_S(m,q) \equiv I_m(2x_Y) I_{m-q}(2x_K)$ is $\mathrm{STP}_2$ in $(m,q) \in \mathbb{Z}^2$. By the absolutely convergent infinite Cauchy–Binet identity (Karlin's $\mathrm{TP}_2$ composition theorem),
$$Z(1,0)\,Z(3,-1) - Z(1,-1)\,Z(3,0) = \sum_{m_1 < m_2} \det\begin{pmatrix}K_N(1,m_1) & K_N(1,m_2)\\ K_N(3,m_1) & K_N(3,m_2)\end{pmatrix}\det\begin{pmatrix}K_S(m_1,0) & K_S(m_1,1)\\ K_S(m_2,0) & K_S(m_2,1)\end{pmatrix} > 0,$$
proving $S_3^{\rm CSM}(V_c)/S_3^{\rm GC} > 1$ for every $V_c > 0$ and every $n_N, n_Y, n_K > 0$.

**Part 2 — Analytic proof of the upper bound $S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$ for all $x_N, x_Y, x_K > 0$:**
1. *Exact Fourier–torus power-series factorization:* Write $Z(b_1,-q_1)Z(b_2,-q_2)$ as a 4-fold integral over $(\theta_1,\theta_2,\phi_1,\phi_2) \in [0,2\pi)^4$, and substitute $\theta_1 = \alpha+\beta$, $\theta_2 = \alpha-\beta$, $\phi_1 = \gamma+\delta$, $\phi_2 = \gamma-\delta$. Because $(\alpha,\beta) \in [0,2\pi)^2$ covers $[0,2\pi)^2$ modulo $2\pi$ exactly twice with constant Jacobian $2$, the normalized torus average is preserved identically, and $2(\cos(\alpha+\beta)+\cos(\alpha-\beta)) = (2\cos\alpha)(2\cos\beta)$ (and analogously for $\alpha+\gamma,\beta+\delta$ and $\gamma,\delta$). Expanding the exponential in powers of $(x_N, x_Y, x_K)$ factorizes the $(\alpha,\gamma)$ and $(\beta,\delta)$ integrals term by term:
   $$Z(b_1,-q_1)\,Z(b_2,-q_2) = \sum_{A,B,C \ge 0} \frac{x_N^A x_Y^B x_K^C}{A!\,B!\,C!}\, F_{A,B,C}(b_1+b_2,\,q_1+q_2)\,F_{A,B,C}(b_1-b_2,\,q_1-q_2),$$
   where the nonnegative integer $F_{A,B,C}(m,n)$ is given by
   $$F_{A,B,C}(m,n) \equiv \frac{1}{(2\pi)^2}\iint_{[0,2\pi)^2} (2\cos\alpha)^A(2\cos(\alpha+\gamma))^B(2\cos\gamma)^C e^{-i(m\alpha+n\gamma)}\,d\alpha\,d\gamma = \sum_{r \in \mathbb{Z}} \binom{B}{\frac{B+r}{2}}\binom{A}{\frac{A+m-r}{2}}\binom{C}{\frac{C+n-r}{2}}$$
   (with $\binom{N}{k} = 0$ if $k \notin \{0,1,\dots,N\}$). Both $Z(1,-1)Z(3,0)$ and $Z(3,-1)Z(1,0)$ share $(b_1+b_2, q_1+q_2) = (4,1)$, differing only in $(b_1-b_2,q_1-q_2) = (-2,1)$ vs $(+2,1)$:
   $$3\,Z(1,-1)\,Z(3,0) - Z(3,-1)\,Z(1,0) = \sum_{A,B,C \ge 0} \frac{x_N^A x_Y^B x_K^C}{A!\,B!\,C!}\, F_{A,B,C}(4,1)\,\Big[\,3\,F_{A,B,C}(-2,1) - F_{A,B,C}(2,1)\,\Big].$$
2. *Symmetrization and single sign-change:* Whenever $F_{A,B,C}(4,1) > 0$, there exists $r \equiv B \pmod 2$ with $|4-r| \le A$ ($A \equiv B \pmod 2$) and $|1-r| \le C$ ($C \equiv B+1 \pmod 2$), so $M \equiv A + C$ is **odd** and $4 - A \le r \le 1 + C \implies M \ge 3$. Since $w_r \equiv \binom{B}{(B+r)/2} = w_{-r}$ is even and nonincreasing for $r \ge 0$ ($r \equiv A \pmod 2$), pairing $+r$ and $-r$ gives
   $$3\,F_{A,B,C}(-2,1) - F_{A,B,C}(2,1) = \sum_{\substack{r \ge 0 \\ r \equiv A \pmod 2}} w_r\, d_r, \qquad d_r \equiv 3\,\widetilde{T}_r(-2,1) - \widetilde{T}_r(2,1).$$
   For $r = 0$ ($A$ even), $\widetilde{T}_0(-2,1) = \binom{A}{(A-2)/2}\binom{C}{(C+1)/2} = \widetilde{T}_0(2,1)$, so $d_0 = 2\widetilde{T}_0(2,1) \ge 0$. For $r \ge 1$ ($r \equiv A \equiv C+1 \pmod 2$), defining $p_r = \binom{A}{(A+2-r)/2}$, $q_r = \binom{A}{(A-2-r)/2}$, $u_r = \binom{C}{(C+1-r)/2}$, $v_r = \binom{C}{(C-1-r)/2}$ and using $\binom{N}{k} = \binom{N}{N-k}$ gives $\widetilde{T}_r(-2,1) = q_r u_r + p_r v_r$ and $\widetilde{T}_r(2,1) = p_r u_r + q_r v_r$.
   - If $A = 0$ (so $C \ge 3$ is odd), only $r = 2$ is nonzero, with $d_2 = 3\binom{C}{(C-3)/2} - \binom{C}{(C-1)/2} = \binom{C}{(C-1)/2}\frac{2(C-3)}{C+3} \ge 0$.
   - If $C = 0$ (so $A \ge 3$ is odd), only $r = 1$ is nonzero, with $d_1 = 3\binom{A}{(A-3)/2} - \binom{A}{(A-1)/2} = \binom{A}{(A-1)/2}\frac{2(A-3)}{A+3} \ge 0$.
   - If $A \ge 1$ and $C \ge 1$, then $p_r, u_r > 0$ on $1 \le r \le R_{\max} \equiv \min(A+2, C+1)$ (and $d_r = 0$ for $r > R_{\max}$), with exact ratios
     $$\alpha(r) \equiv \frac{q_r}{p_r} = \begin{cases}\dfrac{(A-r)(A+2-r)}{(A+r)(A+2+r)}, & 1 \le r \le A-2,\\ 0, & r \in \{A, A+2\},\end{cases} \qquad \beta(r) \equiv \frac{v_r}{u_r} = \frac{C+1-r}{C+1+r} \in [0, 1).$$
     Both $\alpha(r)$ and $\beta(r)$ are nonincreasing in $r$ on $1 \le r \le R_{\max}$. Since $g(\alpha,\beta) = \frac{\alpha+\beta}{1+\alpha\beta}$ satisfies $\partial_\alpha g = \frac{1-\beta^2}{(1+\alpha\beta)^2} > 0$ and $\partial_\beta g = \frac{1-\alpha^2}{(1+\alpha\beta)^2} > 0$ on $[0,1)^2$, the ratio $\widetilde{T}_r(-2,1)/\widetilde{T}_r(2,1) = g(\alpha(r),\beta(r))$ is nonincreasing in $r$ (and bounded above by $\widetilde{T}_0(-2,1)/\widetilde{T}_0(2,1) = 1$). Therefore $d_r$ changes sign **at most once** as $r$ increases, and only from $\ge 0$ to $\le 0$.
3. *Vandermonde total sum and Abel summation:* Let $S_R \equiv \sum_{0 \le r \le R,\,r\equiv A\pmod 2} d_r$. Writing $M = A + C = 2s + 1 \ge 3$ ($s \ge 1$), Vandermonde's identity evaluates the full sum in closed form:
   $$S_\infty = 3\binom{2s+1}{s-1} - \binom{2s+1}{s} = \binom{2s+1}{s}\frac{2(s-1)}{s+2} \ge 0.$$
   Because $d_r$ is first $\ge 0$ and then $\le 0$, every partial sum satisfies $S_R \ge \min(0, S_\infty) = 0$. Summing by parts with the nonincreasing nonnegative weights $w_r \ge w_{r+2} \ge 0$ yields
   $$3\,F_{A,B,C}(-2,1) - F_{A,B,C}(2,1) = \sum_{\substack{r \ge 0 \\ r \equiv A \pmod 2}} (w_r - w_{r+2})\, S_r \ge 0 \qquad \forall\, A,B,C \ge 0 \text{ with } F_{A,B,C}(4,1) > 0.$$
4. *Strict positivity:* For $(A,B,C) = (5,1,0)$, $F_{5,1,0}(4,1) = 5 > 0$ and $3F_{5,1,0}(-2,1) - F_{5,1,0}(2,1) = 5 > 0$. Hence $3 Z(1,-1)Z(3,0) - Z(3,-1)Z(1,0) > 0$, i.e., $S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$, for **all** $x_N, x_Y, x_K > 0$. $\blacksquare$

**Exact asymptotic limits & withdrawal of global monotonicity:** As $V_c \to \infty$, $S_3^{\rm CSM}/S_3^{\rm GC} \to 1^+$; as $V_c \to 0^+$, expanding $I_k(2x) = \frac{x^k}{k!} + \mathcal{O}(x^{k+2})$ gives
$$\frac{S_3^{\rm CSM}(V_c)}{S_3^{\rm GC}} = 3 - n_K\!\left(2\frac{n_N}{n_Y} + 3\frac{n_Y}{n_N}\right) V_c + \mathcal{O}(V_c^2) \xrightarrow{V_c \to 0^+} 3^-.$$
Crucially, **monotonicity in $V_c$ is NOT a general theorem** for arbitrary positive densities $(n_N, n_Y, n_K)$: when $n_Y \gg n_N, n_K$, e.g. $(n_N, n_Y, n_K) = (10^{-3}, 10, 10^{-3})$, $S_3^{\rm CSM}/S_3^{\rm GC}$ decreases from $3^-$ to $2.4692$ at $V_c = 0.04642$, then *rises* back to $2.9942$ at $V_c = 21.54$ (as $2x_Y \gg 1$ approaches $I_2(2x_N+2x_K)I_1(2x_N+2x_K)/[I_0 I_3] < 3$), before finally falling to $1^+$—always remaining strictly inside $(1,3)$. Along the **physical 78-species HRG ray** at $T_{\rm ch} = 156.5\text{ MeV}$ ($n_N = 0.01685$, $n_Y = 0.00773$, $n_K = 0.04116\text{ fm}^{-3}$), monotonic decrease is verified numerically across $V_c \in [10^{-4}, 10^5]\text{ fm}^3$ in exact 2D $(B,S)$ and across $V_c \in [0.5, 4539.6]\text{ fm}^3$ in full 3D $(B,S,Q)$ (rising from $1.0018$ in Pb–Pb to $1.1114$ in pp HM and $1.4819$ in pp MB). Importantly, the physical no-go conclusion against point-like CSM relies **solely** on the analytically proved lower bound $S_3^{\rm CSM}(V_c)/S_3^{\rm GC} > 1$ for all $V_c > 0$: because canonical conservation *always enhances* $S_3$ above $S_3^{\rm GC}$ for any $V_c$, whereas ALICE measures strong suppression from $0.570 \pm 0.170$ (Pb–Pb 2.76 TeV) to $0.144 \pm 0.042$ (pp HM) and $0.133 \pm 0.055$ (pp MB), no choice of $V_c(\langle dN_{\rm ch}/d\eta\rangle)$ can reconcile point-like CSM with experiment.

#### 3B. Quantitative Diagnosis of the 2026 Three-Way Clash

1. **ALICE (arXiv:2604.07949, April 2026):** In Methods, ALICE multiplied 1D femtoscopic radii $R_{\rm inv}$ by $2.25$ before inserting them into the analytical Gaussian coalescence formula of Sun, Ko & Dönigus (arXiv:1812.05175), obtaining $R_{2604} = 0.40 + 0.62\langle dN_{\rm ch}/d\eta\rangle^{0.38} = 1.69\text{ fm}$ (pp MB), $2.68\text{ fm}$ (pp HM), $11.02\text{ fm}$ (Pb–Pb 0–10%)—a factor $2.06\text{–}2.21\times$ larger than the unrescaled ALICE $p\text{--}p$ $R_{\rm inv} = 0.428\langle dN_{\rm ch}/d\eta\rangle^{1/3} - 0.05 = 0.76, 1.29, 5.12\text{ fm}$ (arXiv:2505.01061). Yet Sun–Ko–Dönigus Eq. (82) defines $f_{p,n} \propto e^{-x^2/(2R^2)}$, whose pair distribution is $(4\pi R^2)^{-3/2}e^{-r^2/(4R^2)}$—so $R \equiv R_{\rm inv}$ *directly* (whereas $4/\sqrt{\pi} = 2.2568$ is $\langle r^*\rangle/R_{\rm inv}$). Removing this $2.08\text{–}2.25\times$ inflation shifts ALICE's Gaussian radius from $9.54\text{ fm}$ down to **$4.24\text{–}4.59\text{ fm}$**, matching STAR's free Gaussian fit **$4.69^{+0.56}_{-0.44}\text{ fm}$** ($4.2\sigma$ tension with $B_\Lambda$).
2. **STAR (arXiv:2607.28113, July 2026):** STAR used unrescaled $R_{\rm inv}$ and rightly showed that Gaussian ${}^3_\Lambda\text{H}$ fails at $4.2\sigma$, but paired non-Gaussian Hulthén $d$ and Congleton ${}^3_\Lambda\text{H}$ with **charge-radius Gaussian** $t$ ($b_t = 1.77\text{ fm}$) and ${}^3\text{He}$ ($b_{{}^3\text{He}} = 1.97\text{ fm}$, vs AV18+UIX point-nucleon matter radii $1.683\text{ fm}$ and $1.715\text{ fm}$, arXiv:2504.02491 Table 1). This mismatch caused (a) an unphysical small-$R$ blowup of $S_3^{\rm STAR,mix}$ to $0.546$ in pp HM ($9.5\sigma$ above ALICE) and $0.886$ in pp MB ($13.8\sigma$ above ALICE), and (b) the low-multiplicity downward plunge of $N_t N_p/N_d^2$ ($0.349$ at Isobar 40–80%, $0.187$ at pp MB).
3. **Andronic *et al.* (arXiv:2610.01289, October 2026):** Evaluating Müller's exact spatial overlap $\mathcal{S}_i^{\rm Muller}(V) = \int_0^{2R_V} P_i(r)[1 - \frac{3}{4}(r/R_V) + \frac{1}{16}(r/R_V)^3]\,dr$ at $V = 2.572\langle dN_{\rm ch}/d\eta\rangle\text{ fm}^3$ gives $\mathcal{S}_d^{\rm Muller} = 0.1888$ (pp MB) $\to 0.7764$ (Pb–Pb 0–10%) and $\mathcal{S}_{{}^3_\Lambda\text{H}}^{\rm Muller} = 0.0086 \to 0.3818$—quantitatively comparable to Wigner coalescence $\mathcal{S}_i^{\rm Wigner}(R_{\rm inv})$. Multiplying $\mathcal{S}_i^{\rm Muller}$ *on top of* $V_c = 1\,dV/dy$ canonical suppression double-counted finite-size suppression in pp MB down to $1.15\times 10^{-9}$, whereas in central Pb–Pb (where canonical suppression is absent) $\mathcal{S}_{{}^3_\Lambda\text{H}}^{\rm Muller} \times 4.2\times 10^{-6} = \mathbf{1.60\times 10^{-6}}$ directly reproduces ALICE 5.02 TeV Pb–Pb data (arXiv:2405.19839).

#### 3C. Exact 3D+6D Full Quantum Wigner Evaluation (2-Body Congleton vs. 3-Body EFT Hypertriton)

Eliminating both the smoothness approximation ($T_K \to \infty$) and the Gaussian/charge-radius mismatch simultaneously, we evaluate the **exact full quantum Wigner integral** in both 3D ($d$ and $d\text{--}\Lambda$) and 6D hyperspherical Jacobi coordinates (${}^3\text{He}$ and ${}^3\text{H}$, $\rho = \sqrt{\boldsymbol{\eta}_1^2 + \boldsymbol{\eta}_2^2}$, reduced mass $m_N$):
$$\mathcal{S}_{3D}(a_r, b_k) = \frac{1}{2\sqrt{\pi b_k}(1 - a_r b_k)}\iint_0^\infty dx\,dy\,u(x)u(y)\!\left[e^{-\frac{(x-y)^2}{4b_k} - \frac{a_r}{4}(x+y)^2} - e^{-\frac{(x+y)^2}{4b_k} - \frac{a_r}{4}(x-y)^2}\right],$$
$$\mathcal{S}_{6D}(a_r, b_k) = \frac{1}{32 b_k^3 \beta_p^2}\iint_0^\infty dx\,dy\,u(x)u(y)\sqrt{xy}\,e^{-\frac{(x-y)^2}{4b_k} - \frac{a_r}{4}(x+y)^2}\,\widetilde{I}_2(2|\beta_p|xy)$$
(for $\beta_p = \frac{1}{4b_k} - \frac{a_r}{4} \ge 0$, where $\widetilde{I}_2(z) = e^{-z}I_2(z)$, with swapped exponent when $\beta_p < 0$). Both kernels reproduce exact analytic Gaussian Wigner integrals to $1.11\times 10^{-16}$ (3D) and $1.38\times 10^{-12}$ (6D).

Using fixed nuclear structure inputs—(i) exact MT-III deuteron eigenstate ($B_d = 2.2359\text{ MeV}$, $r_m = 1.981\text{ fm}$), (ii) exact 6D hyperspherical Schrödinger eigenstates for ${}^3\text{He}$ ($B = 7.718\text{ MeV}$, $r_M = 1.715\text{ fm}$) and ${}^3\text{H}$ ($B = 8.482\text{ MeV}$, $r_M = 1.683\text{ fm}$, matched to AV18+UIX Table 1 of arXiv:2504.02491), (iii) **both** STAR Congleton ${}^3_\Lambda\text{H}$ parametrizations ($\alpha_\Lambda = 0.068\text{ fm}^{-1}$, chaoticity $\lambda_{S_3} = 0.73$): the two-body calculation ($Q_\Lambda = 1.17\text{ fm}^{-1}$, $r_{d\Lambda}^{\rm rms} = 11.35\text{ fm}$, $P(r<3\text{ fm}) = 0.201$) **and** the three-body pionless EFT variant ($Q_\Lambda = 2.50\text{ fm}^{-1}$, $r_{d\Lambda}^{\rm rms} = 10.80\text{ fm}$, $P(r<3\text{ fm}) = 0.278$, arXiv:1904.05818 / arXiv:2607.28113), (iv) unrescaled ALICE $R_{\rm inv} = 0.428\langle dN_{\rm ch}/d\eta\rangle^{1/3} - 0.05\text{ fm}$ and $T_K(\langle dN_{\rm ch}/d\eta\rangle)$ from arXiv:1812.05175, and (v) the 2D boost-invariant prefactor $\frac{2}{3\sqrt{3}} = 0.38490$—gives:

| System | $\langle dN_{\rm ch}/d\eta\rangle$ | $R_{\rm inv}$ (fm) | $S_3$ (2b Cong.) | $S_3$ (3b EFT) | $S_3$ (STAR mix) | $S_3$ (Data) | $N_t N_p/N_d^2$ (Cons.) | $N_t N_p/N_d^2$ (STAR Hul/G) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ALICE pp MB | $6.9$ | $0.76$ | **$0.131$** ($0.03\sigma$) | **$0.257$** ($2.27\sigma$) | $0.886$ ($13.8\sigma$) | $0.133\pm 0.055$ | **$0.523$** | $0.187$ |
| ALICE pp HM | $30.8$ | $1.29$ | **$0.161$** ($0.40\sigma$) | **$0.240$** ($2.26\sigma$) | $0.546$ ($9.5\sigma$) | $0.144\pm 0.042$ | **$0.536$** ($0.00\sigma$) | $0.351$ (Data: $0.535\pm 0.123$) |
| STAR Iso 40–80% | $30.0$ | $1.28$ | $0.160$ | $0.240$ | $0.550$ | $\sim 0.36$ | $0.536$ | $0.349$ |
| STAR Iso 0–10% | $276$ | $2.74$ | $0.273$ | $0.317$ | $0.421$ | $\sim 0.45$ | $0.474$ | $0.459$ |
| ALICE Pb–Pb 0–10% | $1765$ | $5.12$ | **$0.439$** ($0.77\sigma$) | **$0.463$** ($0.63\sigma$) | $0.483$ | $0.570\pm 0.170$ (2.76 TeV) | **$0.412$** | $0.429$ |

**Key physical takeaway on pp $S_3$ wavefunction sensitivity:** Both consistent full-Wigner variants eliminate the catastrophic $9.5\text{–}13.8\sigma$ small-$R$ divergence of STAR's mixed calculation and reproduce ALICE pp HM $N_t N_p/N_d^2 = 0.535\pm 0.123$ ($0.536$, $0.00\sigma$) as well as Pb–Pb $S_3$ within $0.63\text{–}0.77\sigma$. However, in small pp systems ($R_{\rm inv} = 0.76\text{–}1.29\text{ fm}$), the fixed-input $S_3$ prediction depends sensitively on the short-distance $d\text{--}\Lambda$ probability: the two-body Congleton wavefunction ($Q_\Lambda = 1.17\text{ fm}^{-1}$, $P(r<3\text{ fm}) = 0.201$) is strictly monotonic and matches ALICE pp MB and pp HM within $0.03\text{–}0.40\sigma$, whereas the three-body EFT variant ($Q_\Lambda = 2.50\text{ fm}^{-1}$, $P(r<3\text{ fm}) = 0.278$) predicts $S_3 = 0.257$ and $0.240$—a **$\approx 2.3\sigma$ tension** ($2.27\sigma$ in pp MB, $2.26\sigma$ in pp HM) and slight non-monotonicity between pp MB and pp HM—while lying closer to (though both variants still undershoot) STAR's intermediate-multiplicity isobar points ($\sim 0.36, 0.45$). Accordingly, the fixed-input framework does *not* provide a wavefunction-independent fit to pp $S_3$; rather, pp hypertriton measurements directly constrain the short-distance $d\text{--}\Lambda$ wavefunction, $B_\Lambda$ uncertainties, and possible non-factorized 3-body / source-size corrections.

---

### 4. Theorem 4: PDG HRG + Isentropic PCE + Kinetic Regeneration & 3-Stage $N_t N_p/N_d^2$ Chronology

#### 4A. Exact Resonance-Liberation Identity Locking HRG to ALICE *Nature* 2025

In a 78-species PDG light-flavor quantum HRG (Bose–Einstein mesons, Fermi–Dirac baryons) at $T_{\rm ch} = 156.5\text{ MeV}$, the fraction of final nucleons that are primordial is $f_{\rm res} = n_p^{\rm prim}/n_p^{\rm tot} = 0.3554$. When deuterons form *after* short-lived baryon resonance ($\Delta, N^*$) decays from the combined pool of primordial and resonance-decay nucleons, the probability that at least one constituent nucleon originates from a resonance decay is
$$F_{\rm res}^d = 1 - f_{\rm res}^2 = 1 - (0.3554)^2 = \mathbf{87.37\%},$$
in $0.24\sigma$ agreement with the model-independent ALICE *Nature* 2025 measurement $F_{\rm res}^d = 88.9 \pm 6.3\%$ (arXiv:2504.02393).

#### 4B–C. Isentropic PCE & Relativistic Kinetic ODE from the Melted State ($T_m = 135\text{ MeV}$)

Solving exact isentropic partial chemical equilibrium (conserving $n_\pi^{\rm tot}/s$, $n_N^{\rm tot}/s$, $n_K^{\rm tot}/s$, $n_\Lambda^{\rm tot}/s$ with exact Bose–Einstein/Fermi–Dirac cluster expansions) from $T_{\rm ch} = 156.5\text{ MeV}$ to $T_{\rm kf} = 100.0\text{ MeV}$ yields $V/V_{\rm ch} = 3.05$, $\mu_\pi = 87.7\text{ MeV}$, $\mu_N = 334.9\text{ MeV}$, and $f_{\rm free}(100\text{ MeV}) = 0.4816$. In point-like PCE, relativistic $K_2(m/T)$ kinematics plus $\Delta \to N\pi$ nucleon liberation raise equilibrium cluster ratios modestly above SHM: $(d/p)_{\rm PCE}/{\rm SHM} = 1.373$, $({}^3\text{He}/p)_{\rm PCE}/{\rm SHM} = 1.370$, $({}^4\text{He}/p)_{\rm PCE}/{\rm SHM} = 1.426$.

By Tang *et al.* (Dec 22, 2026, arXiv:2612.37108), deuterons are melted above $T_m = 135\text{ MeV}$. Integrating the relativistic pion-catalyzed rate equation $\frac{dR_d}{d\tau} = -\Gamma_{\rm break}(\tau)[R_d(\tau) - R_d^{\rm PCE}(\tau)]$ with the experimental $\Delta(1232)$ impulse-approximation breakup cross section ($F_d = 0.72$, peak $181.8\text{ mb}$, $\langle\sigma v\rangle = 58.0\text{–}67.4\text{ mb}\cdot c$) across central Pb–Pb ($\tau_m = 9.99 \to \tau_{\rm kf} = 16.50\text{ fm}/c$, $\Delta\tau = 6.51\text{ fm}/c$) yields:
- **Optical depth:** $\mathcal{N}_{\rm eq} = \int_{\tau_m}^{\tau_{\rm kf}}\Gamma_{\rm break}(\tau)\,d\tau = \mathbf{3.93}$, erasing $1 - e^{-\mathcal{N}_{\rm eq}} = \mathbf{98.0\%}$ of any initial state at $T_m$ (starting from completely melted $R_d(T_m)=0$ gives $R_d^{\rm pt} = 1.2673\times\text{SHM}$ vs $1.2869\times\text{SHM}$ from $R_d(T_m)=1.0$—only $1.5\%$ difference).
- **Cancellation explaining the "apparent $T_{\rm ch} \approx 156\text{ MeV}$" paradox:** Dressing the point-like PCE kinetic freeze-out yield by exact Section 3C full quantum Wigner factors at central Pb–Pb ($R_{\rm inv} = 5.12\text{ fm}$, $T_{\rm kf} = 100\text{ MeV}$: $\mathcal{S}_d = 0.7987$, $\mathcal{S}_{{}^3\text{He}} = 0.6849$, $\mathcal{S}_{{}^3_\Lambda\text{H}} = 0.4095$ [2b] / $0.4323$ [3b-EFT]) yields:
  - $d/p$: $1.2673 \times 0.7987 = \mathbf{1.0122\times\text{SHM}} \implies$ apparent SHM temperature **$T_{\rm app} = 157.0\text{ MeV}$** (matching $T_{\rm ch} = 156.5\text{ MeV}$ and ALICE $T_{\rm nuclei} = 159\pm 5\text{ MeV}$).
  - ${}^3\text{He}/p$: $1.370 \times 0.6849 = \mathbf{0.9387\times\text{SHM}}$ (within $6\%$ of SHM).
  - ${}^3_\Lambda\text{H}/\Lambda$: $1.370 \times 0.4095 = \mathbf{0.5612\times\text{SHM}}$ (2b Congleton, $1.78\times$ suppression) or $1.370 \times 0.4323 = \mathbf{0.5925\times\text{SHM}}$ (3b EFT, $1.69\times$ suppression), consistent with ALICE 5.02 TeV Pb–Pb suppression below SHM (arXiv:2405.19839).
- In HM $pp$ ($\Delta\tau = 1.95\text{ fm}/c$), $\mathcal{N}_{\rm eq} = 1.18 \sim \mathcal{O}(1)$, so finite-size quantum Wigner coalescence governs the final yield.

#### 4D. Exact 3-Stage $N_t N_p/N_d^2$ Chronology Diagnostic

In any thermal equilibrium stage where free nucleons constitute fraction $f_{\rm free} = n_p^{\rm free}/n_p^{\rm tot}$ of the final protons while bound clusters equilibrate with free nucleons ($n_A \propto (n_p^{\rm free})^A$),
$$\left(\frac{N_t N_p}{N_d^2}\right)_{\rm stage} = \frac{1}{f_{\rm free}(\text{stage})}\,\left(\frac{N_t N_p}{N_d^2}\right)_{\rm free}.$$
This splits the formation timeline into three sharply separated regimes:
- **Stage 1 (SHM at $T_{\rm ch} = 156.5\text{ MeV}$, $f_{\rm free} = 0.355$):** $N_t N_p/N_d^2 = \mathbf{0.907}$ (matching STAR Thermal-FIST $0.862\text{–}0.895$, excluded at $\chi^2/\text{NDF} = 374.3/4$).
- **Stage 2 (PCE at $T_{\rm kf} = 100\text{ MeV}$ *prior* to final $\Delta\to N\pi$ decay, $f_{\rm free} = 0.482$):** $N_t N_p/N_d^2 = \mathbf{0.658}$ (still excluded).
- **Stage 3 (post-$\Delta$-decay final formation, $f_{\rm free} \to 1$, locked directly to ALICE *Nature* 2025 $F_{\rm res}^d = 1 - f_{\rm res}^2 = 88.9\%$):** drops by $f_{\rm free}$ to $0.317$ (uniform box) / $\mathbf{0.422}$ (2D boost-invariant cylinder, exact large-$R$ asymptote $\frac{2}{3\sqrt{3}} = 0.3849$; finite-size dressed $0.412\text{–}0.536$), reproducing ALICE and STAR data across system sizes.

## Verification

All numerical results, identities, primal–dual certificates, counterexamples, algebraic proof checks, quadrature tests, canonical ensemble evaluations, and experimental comparisons are reproduced deterministically by `verify.py` (Python 3 + NumPy + SciPy only, zero network calls, zero warnings under `python3 -W error`, runtime **20.60 s**). Specifically, `verify.py` verifies:

1. **Section 1:** Exact Dirichlet finite-difference eigenstates for MT-III, square-well, and Hulthén deuterons and SW/WS/Gaussian EFT hypertritons (including $B_\Lambda \in [105, 200]\text{ keV}$ sweep); entrywise positivity-preserving heat-kernel domination $0 \le (W_{\ell=1})_{ij} \le (W_{\ell=0})_{ij}$ and $\lambda_{\max}(A_1) < \lambda_{\max}(A_0)$; exact Cauchy–Schwarz zero-gap pure-overlap bounds $f_{\rm rms}$ (plus factorized $f_{\rm fact}^{(3)}$ and entangled 6D $f_{\rm ent}^{(3)}$); exact AM-GM zero-gap quantum-Boltzmann bounds $\mathcal{B}_{\rm exact}$ (with explicit verification of Jensen's inequality in the correct direction and reproduction of the MT-III counterexample $0.1981 > 0.1540$ at $R_0 = 1.0\text{ fm}$); exact variational $\Delta E_{\min}(R_0)$; and the Mehler–Wigner trace identity against direct summation of up to 180 radial harmonic-oscillator eigenstates to relative error $\le 8.5\times 10^{-16}$.
2. **Section 2:** Exact zero-range orthogonality ($|\mathcal{I}(\mathbf{k},\mathbf{0})| = 0.00$) and agreement of closed-form $\mathcal{I}(\mathbf{k},\mathbf{Q})$ with direct radial quadrature to $7.54\times 10^{-8}$; exact finite-range square-well $s$-wave orthogonality ($6.76\times 10^{-5}$) and explicit verification of oscillatory partial radial amplitudes ($2.186$ at $r < 2\text{ fm}$, $0.857$ at $r < 5\text{ fm}$, $1.170$ at $r < 8\text{ fm}$, $0.860$ at $r < 10\text{ fm}$ at $Q = 1.5\text{ fm}^{-1}$); exact Tan-contact identity and small-source halo-to-Gaussian enhancements.
3. **Section 3:** Exact rational verification of the Fourier–torus generating-function factorization (degree $\le 8$) and single sign-change / nonnegative Abel partial sums ($A, C < 30$) proving $1 < S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$ for all $V_c > 0$; explicit non-monotonicity counterexample for arbitrary densities $(n_N, n_Y, n_K) = (10^{-3}, 10, 10^{-3})$; numerical monotonicity check along the physical HRG ray in 2D $(B,S)$ and 3D $(B,S,Q)$ ensembles plus exact small-$V_c$ Taylor expansion to $10^{-10}$; exact $R_{2604}/R_{\rm inv}$, $R_{\rm SKD}/R_{\rm inv}$, and Müller overlap $\mathcal{S}_i^{\rm Muller}$; exact 3D and 6D full quantum Wigner kernel self-checks ($1.11\times 10^{-16}$ and $1.38\times 10^{-12}$); and side-by-side comparison of **both** 2-body Congleton and 3-body EFT hypertriton variants against verbatim ALICE $S_3$ and $N_t N_p/N_d^2$ benchmarks.
4. **Section 4:** 78-species PDG quantum HRG primordial nucleon fraction $f_{\rm res}$ and $F_{\rm res}^d = 1 - f_{\rm res}^2$; exact isentropic PCE solver ($156.5 \to 100\text{ MeV}$); $\Delta(1232)$ Breit–Wigner breakup cross section, thermal $\langle\sigma v\rangle$, optical depth $\mathcal{N}_{\rm eq}$, and ODE integration from melted ($R_d(T_m)=0$) vs SHM ($1.0$) initial conditions; unified Wigner-dressed central Pb–Pb $T_{\rm app}$ and ${}^3_\Lambda\text{H}/\Lambda$ (both 2b and 3b-EFT); and the 3-stage $N_t N_p/N_d^2$ chronology.

### Verbatim stdout of `python3 -W error /workspace/submission/PC-000197/verify.py`

```text
==============================================================================
SECTION 1: THEOREM 1A (VALID COMPACT-DROPLET BOUNDS) & 1B (MEHLER-WIGNER)
==============================================================================

[1A-Deuteron] Exact eigenstates at T_ch = 156.5 MeV:
  MT-III (rep. core): B_d = 2.2359 MeV, r_m = 1.981 fm, r_np_rms = 3.962 fm
  Square-Well (2.24): B_d = 2.2246 MeV, r_m = 1.975 fm, V0 = 29.92 MeV
  Hulthen (no core) : B_d = 2.2202 MeV, r_m = 1.934 fm
  Entrywise heat-kernel domination check 0 <= (W_{l=1})_{ij} <= (W_{l=0})_{ij}: PASSED

  Model            R0(fm)  f_box   f_rms(ov)  B_exact(qB)  ov_opt  <W>_opt  e^(-dE/T)  dE_min(MeV)
  MT-III (core)      1.0  0.0616    0.3018       0.1981  0.2945   0.6726     0.4483       82.63
  MT-III (core)      1.5  0.1799    0.5689       0.5121  0.5652   0.9060     0.8786       15.35
  MT-III (core)      2.0  0.3284    0.7709       0.7498  0.7698   0.9740     0.9704        3.64
  Square-Well        1.0  0.0625    0.3129       0.2160  0.3068   0.7040     0.5707       65.61
  Square-Well        1.5  0.1689    0.5682       0.5104  0.5650   0.9034     0.8797       16.05
  Square-Well        2.0  0.3221    0.7701       0.7481  0.7691   0.9727     0.9690        3.83
  Hulthen            1.0  0.1189    0.4127       0.3385  0.4083   0.8292     0.7663       31.90
  Hulthen            1.5  0.2400    0.6493       0.6141  0.6476   0.9484     0.9398        7.73
  Hulthen            2.0  0.3746    0.8157       0.8023  0.8152   0.9841     0.9827        2.20

  [Reversed-Jensen Countercheck on MT-III d at R0 = 1.0 fm]:
    Optimal compact state achieves |<psi_d|Phi>|^2 <Phi|e^(-(H-E_d)/T)|Phi> = 0.1981 (> old invalid 0.1540)
    with overlap = 0.2945, true <e^(-(H-E_d)/T)> = 0.6726 > Jensen lower bound e^(-125.57/156.5) = 0.4483.
    Pure Hilbert-space overlap bound (Hamiltonian-independent): f_rms(1.0 fm) = 0.3018; min energy cost dE_min = 82.63 MeV (> 2x 40 MeV).

[1A-Hypertriton d-Lambda] Exact eigenstates at B_Lambda = 0.148 MeV, T_ch = 156.5 MeV:
  Square-Well (c=2.5 fm) : V0 = 12.24 MeV, r_dL_rms = 10.46 fm
  Woods-Saxon (2.5, 0.5) : V0 = 12.25 MeV, r_dL_rms = 10.71 fm
  Gaussian EFT (r_g=2.0) : V0 = 21.86 MeV, r_dL_rms = 10.56 fm

  Model            R0(fm)  f_box   f_rms(ov)  B_exact(qB)  dE_min  f_fact^(3)  f_ent^(3)  B_fact^(3)
  SW (c=2.5 fm)      1.0  0.0188    0.1180       0.0811   50.34      0.0356     0.0741      0.0161
  SW (c=2.5 fm)      1.5  0.0540    0.2355       0.2053   16.11      0.1340     0.1666      0.1051
  SW (c=2.5 fm)      2.0  0.1066    0.3595       0.3402    5.74      0.2771     0.2949      0.2551
  WS (2.5, 0.5)      1.0  0.0147    0.1007       0.0677   50.97      0.0304     0.0664      0.0134
  WS (2.5, 0.5)      1.5  0.0424    0.2046       0.1755   17.42      0.1164     0.1493      0.0899
  WS (2.5, 0.5)      2.0  0.0847    0.3196       0.2992    6.95      0.2464     0.2651      0.2243
  Gauss (rg=2.0)     1.0  0.0201    0.1174       0.0832   45.22      0.0354     0.0724      0.0165
  Gauss (rg=2.0)     1.5  0.0544    0.2311       0.2035   14.36      0.1314     0.1628      0.1042
  Gauss (rg=2.0)     2.0  0.1022    0.3501       0.3320    5.55      0.2699     0.2877      0.2490

  B_Lambda sensitivity (SW c=2.5 fm, paired with MT-III d for factorized 3-body):
    B_L=105.0 keV (r_dL=11.93 fm): R0=1.0 -> f_dL=0.1031, B_dL=0.0704 (f3=0.0311, B3=0.0139); R0=1.5 -> f_dL=0.2068, B_dL=0.1795 (f3=0.1177, B3=0.0919)
    B_L=148.0 keV (r_dL=10.46 fm): R0=1.0 -> f_dL=0.1180, B_dL=0.0811 (f3=0.0356, B3=0.0161); R0=1.5 -> f_dL=0.2355, B_dL=0.2053 (f3=0.1340, B3=0.1051)
    B_L=163.0 keV (r_dL=10.06 fm): R0=1.0 -> f_dL=0.1226, B_dL=0.0844 (f3=0.0370, B3=0.0167); R0=1.5 -> f_dL=0.2443, B_dL=0.2133 (f3=0.1390, B3=0.1092)
    B_L=200.0 keV (r_dL= 9.24 fm): R0=1.0 -> f_dL=0.1330, B_dL=0.0920 (f3=0.0401, B3=0.0182); R0=1.5 -> f_dL=0.2640, B_dL=0.2311 (f3=0.1502, B3=0.1184)

[1B-Mehler-Wigner Trace Identity] H_trap = p^2/(2 mu) + T/(4 R^2) r^2 at T = 156.5 MeV:
  State     R(fm)     x     n=0 term   Sum_n(exact)  Mehler-Wigner  rel_err   Wigner_cl(x->0)
  Gauss d     0.8  0.3217    0.05511       0.07703        0.07703  1.8e-16          0.08608
  Gauss d     1.0  0.2574    0.08840       0.13305        0.13305  4.2e-16          0.14328
  Gauss d     1.5  0.1716    0.18373       0.29707        0.29707  0.0e+00          0.30790
  Gauss d     3.0  0.0858    0.46457       0.65447        0.65447  8.5e-16          0.66112
  Gauss d     5.0  0.0515    0.72006       0.82830        0.82830  1.3e-16          0.83147
  MT-III d    0.8  0.3217    0.11969       0.14468        0.14468  0.0e+00          0.16296
  MT-III d    1.0  0.2574    0.17877       0.21886        0.21886  3.8e-16          0.23702
  MT-III d    1.5  0.1716    0.31741       0.38636        0.38636  2.9e-16          0.40130
  MT-III d    3.0  0.0858    0.59316       0.67516        0.67516  3.3e-16          0.68212
  MT-III d    5.0  0.0515    0.75707       0.81693        0.81693  6.8e-16          0.82005

==============================================================================
SECTION 2: THEOREM 2 (ORTHOGONAL 3->2 AMPLITUDE & TAN-CONTACT DUALITY)
==============================================================================

[2A-Zero-Range Bethe-Peierls] gamma = 0.068 fm^-1 (r_dL_rms = 10.40 fm):
  Exact orthogonality check |I(k=0.30, Q=0)| = 0.00e+00
  Closed-form vs radial quadrature (k=0.30, Q=1.0 fm^-1): |I_ana|=6.09651, |I_num|=6.09651, rel_err=7.54e-08

[2A-Finite-Range SW (c=2.5 fm, V0=12.58 MeV)] Exact s-wave orthogonality |<u_b|u_k>| = 6.76e-05

  Oscillatory partial radial amplitudes |I(r <= r_max) / I(inf)| (k = 0.30 fm^-1, k perp Q):
  Q (fm^-1)   Mode              r<1.5 fm   r<2.0 fm   r<3.0 fm   r<5.0 fm   r<8.0 fm   r<10.0 fm
     1.0      Zero-range (all)    0.814      0.946      1.037      1.043      0.982       0.953
     1.0      SW c=2.5 (s->s)     0.549      0.926      1.285      1.081      0.971       0.901
     1.5      Zero-range (all)    1.030      1.097      1.043      0.993      1.040       0.972
     1.5      SW c=2.5 (s->s)     1.675      2.186      1.432      0.857      1.170       0.860
  NOTE: Square-well partial amplitude at Q = 1.5 fm^-1 swings 2.186 (r<2 fm) -> 0.857 (r<5 fm) ->
        1.170 (r<8 fm) -> 0.860 (r<10 fm), confirming the radial integral is oscillatory, NOT localized inside 2 fm.

[2B-Tan-Contact Duality & Small-Source Scaling] gamma=0.068 fm^-1, C_mol=8*pi*gamma=1.709 fm^-1:
  R(fm)   S_halo(R)   S_contact(2*sqrt(pi)*g*R)   S_Gauss(same r_rms)   Enhancement(halo/Gauss)
   0.8      0.1713                0.1928                0.00635               27.0x
   1.3      0.2595                0.3134                0.02510               10.3x
   2.0      0.3636                0.4821                0.07741                4.7x
   3.0      0.4817                0.7232                0.19222                2.5x
   5.0      0.6435                1.2053                0.44297                1.5x

==============================================================================
SECTION 3: THEOREM 3 (EXACT 1 < S3^CSM/S3^GC < 3 & 2026 CLASH DIAGNOSIS)
==============================================================================

[3A-Exact Two-Sided Canonical Theorem: 1 < S3^CSM(V_c)/S3^GC < 3 for all V_c > 0]:
  Exact rational Fourier-torus factorization (deg <= 8) & Abel partial-sum checks: PASSED
  Physical HRG sector densities at T_ch = 156.5 MeV: n_N = 0.01685, n_Y = 0.00773, n_K = 0.04116 fm^-3
  [Non-monotonicity counterexample for general densities (n_N, n_Y, n_K) = (1e-3, 10, 1e-3)]:
    V_c = 0.04642 -> R = 2.469185  <  V_c = 21.54 -> R = 2.994205 (< 3, strictly inside (1, 3)!)
    => Monotonicity in V_c is NOT a general theorem for arbitrary (n_N, n_Y, n_K); verified numerically for physical HRG.

  Physical HRG exact 2D (B,S) & full 3D (B,S,Q) canonical ratios across V_c:
  System       V_c(fm^3)   S3_2D/GC   S3_3D/GC   (NtNp/Nd2)_3D/GC   (d/p)_3D/GC   (3LH/L)_3D/GC
  Small-Vc         0.5     2.88686    2.37543            0.62329       0.00358         0.00002
  Very-sm          5.0     2.18455    2.02509            0.62396       0.04011         0.00203
  pp MB           17.7     1.46567    1.48185            0.62873       0.17103         0.02725
  Iso 40-80       77.2     1.09525    1.11429            0.75449       0.63081         0.33454
  pp HM           79.2     1.09270    1.11137            0.75858       0.63901         0.34426
  Iso 0-10       710.0     1.00964    1.01179            0.96859       0.95722         0.89795
  PbPb 0-10     4539.6     1.00149    1.00182            0.99510       0.99330         0.98360
  Exact small-Vc limit check (Vc = 1e-4 fm^3): S3^CSM/S3^GC = 2.99997640 (analytic = 2.99997640)

[3B-Diagnosis of the 2026 Three-Way Clash]
  (i) ALICE 2604.07949 (R_2604) vs Sun-Ko-Donigus (R_SKD) vs true femtoscopic R_inv (2505.01061):
      System       <dNch/deta>  R_inv(fm)  R_2604(fm)  R_2604/R_inv  R_SKD(fm)  R_SKD/R_inv
      pp MB              6.9       0.76        1.69          2.21       1.58         2.07
      p-Pb 0-40%        29.0       1.26        2.63          2.08       2.67         2.11
      pp HM             30.8       1.29        2.68          2.08       2.73         2.12
      Iso 0-10%        276.0       2.74        5.65          2.06       6.42         2.35
      PbPb 0-10%      1765.0       5.12       11.02          2.15      12.88         2.52
      Un-inflating ALICE Gaussian r_dL = 9.54 fm -> 4.24 fm (by 2.25) / 4.59 fm (at pp HM)
      Compare STAR 2607.28113 free Gaussian fit: 4.69 (+0.56/-0.44) fm (4.2 sigma tension with B_Lambda)!

  (ii) Andronic et al. 2610.01289 exact Muller spatial factor S_i^Muller(V_{dy=1}) vs CSM double-counting:
       System       V(fm^3)  R_V(fm)  S_d^Muller  S_3LH^Muller  (3LH/L)_GC*S_Muller  (3LH/L)_CSM*S_Muller
       pp MB          17.7    1.62      0.1888        0.0086             3.59e-08              1.15e-09
       pp HM          79.2    2.66      0.3489        0.0396             1.66e-07              5.62e-08
       PbPb 30-50%  1067.4    6.34      0.6525        0.2175             9.13e-07              8.48e-07
       PbPb 0-10%   4539.6   10.27      0.7764        0.3818             1.60e-06              1.58e-06

[3C-Exact 3D+6D Full Quantum Wigner Evaluation (Both 2-Body Congleton & 3-Body EFT)]
  Exact 6D 3He eigenstate (AV18+UIX match): B=7.718 MeV, r_M=1.7150 fm (V0=75.32 MeV, rho0=2.746 fm)
  Exact 6D 3H  eigenstate (AV18+UIX match): B=8.482 MeV, r_M=1.6830 fm (V0=77.61 MeV, rho0=2.737 fm)
  Full quantum Wigner kernel self-checks vs analytic Gaussians: 3D err=1.11e-16, 6D err=1.38e-12
  Congleton 2-body (1.17, 0.068): r_dL_rms = 11.35 fm, P(r<3fm) = 0.201
  Congleton 3b-EFT (2.50, 0.068): r_dL_rms = 10.80 fm, P(r<3fm) = 0.278

  System         mult  R_inv  T_K |  S3_cons(2b) S3_cons(EFT) S3_STAR_mix S3_Gauss | NtNp/Nd2_cons STAR_HulG Gauss_GG
  pp MB           6.9   0.76  156 |        0.131        0.257       0.886    0.050 |         0.523     0.187    1.876
  pp HM          30.8   1.29  141 |        0.161        0.240       0.546    0.066 |         0.536     0.351    1.204
  Iso 40-80%     30.0   1.28  142 |        0.160        0.240       0.550    0.065 |         0.536     0.349    1.215
  Iso 20-40%    107.0   1.98  123 |        0.212        0.268       0.437    0.101 |         0.509     0.443    0.793
  Iso 10-20%    188.0   2.40  116 |        0.246        0.294       0.422    0.130 |         0.489     0.457    0.672
  Iso 0-10%     276.0   2.74  111 |        0.273        0.317       0.421    0.156 |         0.474     0.459    0.609
  PbPb 30-50%   415.0   3.14  106 |        0.305        0.344       0.426    0.188 |         0.458     0.456    0.556
  PbPb 10-30%   966.0   4.18   99 |        0.380        0.410       0.454    0.275 |         0.429     0.441    0.483
  PbPb 0-10%   1765.0   5.12   95 |        0.439        0.463       0.483    0.347 |         0.412     0.429    0.450

  Verbatim ALICE benchmark values (propagated stat+syst) -- showing BOTH 2b Congleton & 3b EFT:
    ALICE pp MB  S3        = 0.133 +/- 0.055  | Cons(2b)=0.131 (0.03 sigma), Cons(EFT)=0.257 (2.27 sigma), STAR_mix=0.886 (13.8 sigma)
    ALICE pp HM  S3        = 0.144 +/- 0.042  | Cons(2b)=0.161 (0.40 sigma), Cons(EFT)=0.240 (2.26 sigma), STAR_mix=0.546 (9.5 sigma)
    ALICE PbPb   S3 (2.76) = 0.570 +/- 0.170  | Cons(2b)=0.439 (0.77 sigma), Cons(EFT)=0.463 (0.63 sigma)
    ALICE pp HM  NtNp/Nd^2 = 0.535 +/- 0.123  | Cons    =0.536 (0.00 sigma), STAR_HulG=0.351, Gauss_GG=1.204

==============================================================================
SECTION 4: THEOREM 4 (PDG HRG + ISENTROPIC PCE + KINETIC ODE + 3-STAGE RATIO)
==============================================================================

[4A-PDG 78-Species HRG at T_ch = 156.5 MeV]:
  Primordial nucleon fraction f_res = n_p^prim / n_p^tot = 0.3554
  Exact resonance-fed deuteron fraction F_res^d = 1 - f_res^2 = 87.37% (ALICE Nature 2025: 88.9 +/- 6.3%, 0.24 sigma)
  SHM grand-canonical ratios: d/p = 3.3006e-03, 3He/p = 9.9061e-06, 4He/p = 2.0816e-08
  Exact SHM N_t*N_p/N_d^2 (Stage 1, total p) = 0.9065 (primordial only = 0.3222, ratio = 1/f_res = 2.814)

[4B-Exact Isentropic PCE Evolution (T = 156.5 -> 100.0 MeV)]:
  T(MeV)  V/V_ch  mu_pi  mu_N   f_free  (d/p)/SHM  (3He/p)/SHM  (4He/p)/SHM  (NtNp/Nd2)_PCE
   156.5    1.00    0.0    0.0  0.3554      1.000         1.000         1.000           0.907
   145.6    1.20   19.2   63.6  0.3698      1.037         1.031         1.029           0.868
   135.7    1.43   35.9  121.6  0.3858      1.080         1.067         1.066           0.829
   120.8    1.91   59.2  209.3  0.4173      1.166         1.147         1.151           0.763
   110.9    2.38   73.3  268.5  0.4446      1.247         1.227         1.244           0.714
   100.0    3.05   87.7  334.9  0.4816      1.373         1.370         1.426           0.658

[4C-Relativistic Kinetic Regeneration from Melted State T_m = 135 MeV (Tang et al. 2612.37108)]:
  Delta(1232) impulse breakup cross section (F_d = 0.72): peak = 181.8 mb
  Thermal-averaged <sigma v>: 58.0 mb*c (T=135 MeV), 67.4 mb*c (T=100 MeV)
  Pb-Pb 0-10% hadronic window: tau_m(135 MeV) = 9.99 fm/c -> tau_kf(100 MeV) = 16.50 fm/c (Delta_tau = 6.51 fm/c)
  Optical depth N_eq(Pb-Pb) = 3.93 => memory erasure 1 - exp(-N_eq) = 98.0% (exp(-N_eq) = 0.0196)
  Point-like PCE kinetic ODE (R_d(T_m)=0  ): R_d(T_kf)/SHM = 1.2673 (T_app^pt = 167.5 MeV)
  Point-like PCE kinetic ODE (R_d(T_m)=1.0): R_d(T_kf)/SHM = 1.2869 (only 1.5% IC memory)
  Unified Wigner-dressed Pb-Pb 0-10% (R_inv = 5.12 fm, T = 100 MeV):
    d/p         : 1.267 * 0.7987 = 1.0122 x SHM  => T_app = 157.0 MeV (ALICE T_nuclei = 159 +/- 5 MeV, T_ch = 156.5 MeV)
    3He/p       : 1.370 * 0.6849 = 0.9387 x SHM
    3LH/L (2b)  : 1.370 * 0.4095 = 0.5612 x SHM (factor 1.78x below SHM)
    3LH/L (EFT) : 1.370 * 0.4323 = 0.5925 x SHM (factor 1.69x below SHM)
  HM pp hadronic window (Delta_tau = 1.95 fm/c): N_eq(pp HM) = 1.18 (O(1), finite-size Wigner dominates)

[4D-Exact 3-Stage N_t*N_p/N_d^2 Chronology Diagnostic]:
  Stage 1 (SHM at T_ch = 156.5 MeV, f_free = 0.355): N_t*N_p/N_d^2 = 0.907 (STAR Thermal-FIST: 0.862-0.895, chi2/NDF = 374.3/4)
  Stage 2 (PCE at T_kf = 100.0 MeV, pre-Delta decay, f_free = 0.482): N_t*N_p/N_d^2 = 0.658 (still excluded)
  Stage 3 (post-Delta-decay final formation, f_free -> 1, locked to F_res^d = 87.4%):
           Uniform box asymptote = 0.317; 2D boost-invariant cylinder = 0.422 (exact 2/(3*sqrt(3)) = 0.3849)

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 20.60 s
==============================================================================
```

## Sources

Only primary sources actually downloaded and read in full during this analysis are listed:

1. A. Andronic, P. Braun-Munzinger, K. Redlich, and J. Stachel, *Decoding the phase structure of QCD via particle production at high energy*, Nature **561**, 321–330 (2018), [arXiv:1710.09425](https://arxiv.org/abs/1710.09425).
2. A. Andronic, P. Braun-Munzinger, K. Redlich, and J. Stachel, *Statistical hadronization: successes and some open issues* (April 2026), [arXiv:2604.07564](https://arxiv.org/abs/2604.07564).
3. A. Andronic, P. Braun-Munzinger, L. Brunßen, and J. Stachel, *Hadronization into Nuclei: Does Size Matter?* (October 2026), [arXiv:2610.01289](https://arxiv.org/abs/2610.01289).
4. ALICE Collaboration, *Wave-Function Femtometry: Hypertriton - The Ultimate Halo Nucleus* (April 2026), [arXiv:2604.07949](https://arxiv.org/abs/2604.07949).
5. STAR Collaboration, *Probing (Hyper)Nuclei Wave Functions and Production Mechanisms in $\sqrt{s_{\rm NN}} = 200$ GeV Isobar Collisions at RHIC* (July 2026), [arXiv:2607.28113](https://arxiv.org/abs/2607.28113).
6. ALICE Collaboration, *Observation of deuteron and antideuteron formation from resonance-decay nucleons*, Nature **648**, 306–311 (2025), [arXiv:2504.02393](https://arxiv.org/abs/2504.02393).
7. Z. Tang, Z. Zhang, K.-J. Sun, J. W. Holt, R. Rapp, and Y.-G. Ma, *Melting of Deuteron and Antideuteron in Hot Hadronic Matter* (December 2026), [arXiv:2612.37108](https://arxiv.org/abs/2612.37108).
8. T. D. Cohen and M. S. Pradeep, *The Hypertriton Puzzle in Relativistic Heavy-Ion Collisions*, Phys. Rev. C **111**, 054917 (2025), [arXiv:2410.05569](https://arxiv.org/abs/2410.05569).
9. E. Braaten, R. Ingles, and J. Pickett, *Explaining Snowball-in-hell Phenomena in Heavy-ion Collisions Using a Novel Thermodynamic Variable*, Phys. Rev. Lett. **134**, 252301 (2025), [arXiv:2408.03935](https://arxiv.org/abs/2408.03935).
10. M. Mahlein, B. Singh, M. Viviani, F. Bellini, L. Fabbietti, A. Kievsky, and L. E. Marcucci, *ToMCCA-3: A realistic 3-body coalescence model* (2025), [arXiv:2504.02491](https://arxiv.org/abs/2504.02491).
11. ALICE Collaboration, *Femtoscopic study of the proton-proton and proton-deuteron systems in heavy-ion collisions at the LHC*, Phys. Lett. B **871**, 139921 (2025), [arXiv:2505.01061](https://arxiv.org/abs/2505.01061).
12. F. Hildenbrand and H.-W. Hammer, *Three-Body Hypernuclei in Pionless Effective Field Theory*, Phys. Rev. C **100**, 034002 (2019), [arXiv:1904.05818](https://arxiv.org/abs/1904.05818).
13. ALICE Collaboration, *Deuteron coalescence probability in jets in p–Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV* (February 2026), [arXiv:2602.22880](https://arxiv.org/abs/2602.22880).
14. F. Bellini, K. Blum, A. P. Kalweit, and M. Puccio, *On coalescence as the origin of nuclei in hadronic collisions*, Phys. Rev. C **103**, 014907 (2021), [arXiv:2007.01750](https://arxiv.org/abs/2007.01750).
15. K.-J. Sun, B. Dönigus, and C. M. Ko, *Suppression of light nuclei production in collisions of small systems at the Large Hadron Collider*, Phys. Lett. B **792**, 132–137 (2019), [arXiv:1812.05175](https://arxiv.org/abs/1812.05175).
16. V. Vovchenko, B. Dönigus, and H. Stoecker, *Multiplicity dependence of light nuclei production at LHC energies in the canonical statistical model*, Phys. Lett. B **785**, 171–174 (2018), [arXiv:1808.05245](https://arxiv.org/abs/1808.05245).
17. D. Oliinychenko, L.-G. Pang, H. Elfner, and V. Koch, *"Snowballs in hell": Microscopic study of deuteron production in PbPb collisions at $\sqrt{s} = 2.76$ TeV via hydrodynamics and hadronic afterburner*, Phys. Rev. C **99**, 044907 (2019), [arXiv:1809.03071](https://arxiv.org/abs/1809.03071).
18. ALICE Collaboration, *Production of light (anti)nuclei in pp collisions at $\sqrt{s} = 13$ TeV*, Eur. Phys. J. C **82**, 289 (2022), [arXiv:2109.13026](https://arxiv.org/abs/2109.13026).
19. ALICE Collaboration, *Production of light-flavor hadrons in pp collisions at $\sqrt{s} = 7$ and $\sqrt{s} = 13$ TeV*, Eur. Phys. J. C **81**, 256 (2021), [arXiv:2005.11120](https://arxiv.org/abs/2005.11120).
20. ALICE Collaboration, *Hypertriton production in p–Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV*, Phys. Rev. Lett. **128**, 252003 (2022), [arXiv:2107.10627](https://arxiv.org/abs/2107.10627).
21. ALICE Collaboration, *Measurement of ${}^3_\Lambda\mathrm{H}$ production in Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV* (2024), [arXiv:2405.19839](https://arxiv.org/abs/2405.19839).
22. ALICE Collaboration, *Light (anti)nuclei production in Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV*, Phys. Rev. C **107**, 064904 (2023), [arXiv:2211.14015](https://arxiv.org/abs/2211.14015).
23. ALICE Collaboration, *${}^3_\Lambda\mathrm{H}$ and ${}^3_{\bar{\Lambda}}\overline{\mathrm{H}}$ production in Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 2.76$ TeV*, Phys. Lett. B **754**, 360–372 (2016), [arXiv:1506.08453](https://arxiv.org/abs/1506.08453).
24. ALICE Collaboration, *Production of light nuclei and anti-nuclei in pp and Pb–Pb collisions at LHC energies*, Phys. Rev. C **93**, 024917 (2016), [arXiv:1506.08951](https://arxiv.org/abs/1506.08951).
25. ALICE Collaboration, *(Anti-)Deuteron production in pp collisions at $\sqrt{s} = 13$ TeV*, Phys. Lett. B **807**, 135512 (2020), [arXiv:2003.03184](https://arxiv.org/abs/2003.03184).
26. L. Zhang *et al.*, *Shedding Light on (Anti-)nuclei Production with Pion-Nucleus Femtoscopy* (2025), [arXiv:2511.10298](https://arxiv.org/abs/2511.10298).

## Comparison with known results

**Prior-submission audit (GitHub `OpenRSI-Foundation/physics-commons`):** Queries for `"[PC-197]" in:title` and `"PC-000197"` returned only issue `#11527` (our earlier submission revised here) plus an unrelated false positive (`#6153 [PC-7868]` matching `Au-197`).

| Open issue / published result (through Dec 2026) | Published state of the art | What this work proves / improves |
| :--- | :--- | :--- |
| **Compact multi-quark droplet SHM** (`1710.09425`, `2604.07564` §4, `2610.01289` §5, `2410.05569` §IV) | Qualitative overlap argument (`2410.05569` §IV) without rigorous global variational bounds; multi-state precursor tower unaddressed. | **Two strictly valid, zero-gap variational bounds in $L^2(\mathbb{R}^3)$** (no reversed Jensen): pure overlap $f_{\rm rms}(1.0\text{ fm}) = 0.3018$ (MT-III $d$), $0.1007\text{–}0.1180$ ($d\text{--}\Lambda$), $0.0304\text{–}0.0356$ (factorized 3-body) and $0.0664\text{–}0.0741$ (entangled 6D 3-body); exact quantum-Boltzmann $\mathcal{B}_{\rm exact}(1.0\text{ fm}, T_{\rm ch}) = 0.1981$ (MT-III $d$), $0.0677\text{–}0.0832$ ($d\text{--}\Lambda$), $0.0134\text{–}0.0165$ (factorized 3-body); exact $\Delta E_{\min}(1.0\text{ fm}) = 82.63\text{ MeV}$ ($>2\times 40\text{ MeV}$); plus **exact Mehler–Wigner trace identity** proving summing all confined thermal precursor states *is* quantum Wigner coalescence. |
| **Short-range interaction critique of coalescence** (`2604.07564` §4, `2610.01289` §5) & **Tan-contact limit** (`2408.03935`) | Claimed coalescence ignores the $1\text{–}2\text{ fm}$ strong-force range; `2408.03935` predicted a nonzero $\gamma_X \to 0$ yield limit. | **Closed-form exact orthogonal $3\to 2$ spectator-recoil amplitude** ($\mathcal{I}(\mathbf{k},\mathbf{0})=0$ identically, nonzero for $Q \neq 0$, explicitly showing oscillatory partial radial amplitudes rather than $r<2\text{ fm}$ localization) + exact Tan-contact identity $B_2^{\rm halo} \to \frac{3\pi}{8mR^2}C_{\rm mol}$ establishing the finite-size breakdown ($R_{\rm fire} \lesssim 1/(2\gamma_X)$) of `2408.03935`. |
| **Canonical SHM $V_c$ tuning on $S_3$** (`1808.05245`, `2604.07949`, `2607.28113`, `2610.01289`) | Tested numerically only at $V_c = 1, 2, 3\,dV/dy$, leaving open whether another $V_c(\langle dN_{\rm ch}/d\eta\rangle)$ could fit $S_3$. | **Complete analytic proof of both bounds** $1 < S_3^{\rm CSM}(V_c)/S_3^{\rm GC} < 3$ for *all* $V_c > 0$ and *all* positive $(n_N, n_Y, n_K)$ ($\mathrm{STP}_2$ + Cauchy–Binet for $>1$; Fourier–torus factorization + single sign-change + Vandermonde + Abel summation for $<3$), falsifying point-like CSM on $S_3$ independently of $V_c$; global monotonicity in $V_c$ disproved for general densities by explicit counterexample and verified numerically for physical HRG. |
| **2026 ALICE / STAR / Andronic three-way clash** (`2604.07949`, `2607.28113`, `2610.01289`) | ALICE extracted $r_{d\Lambda}^{\rm Gauss} = 9.54\text{ fm}$ while STAR got $4.69\text{ fm}$ ($4.2\sigma$ tension); STAR's mixed $N_t N_p/N_d^2$ plunged at low multiplicity and $S_3$ diverged in pp; Andronic *et al.* rejected size corrections in pp. | Diagnoses all three quantitative artifacts ($2.25\times$ $R_{\rm inv}$ inflation in ALICE; charge-radius Gaussian ${}^3\text{He}/t$ mismatch in STAR; $\mathcal{S}_i^{\rm Muller}\times\text{CSM}$ double-counting in Andronic *et al.*); **exact 3D+6D full quantum Wigner evaluation** (no smoothness approx, MT-III $d$ + AV18-matched 6D ${}^3\text{He}/t$) eliminates the $9.5\text{–}13.8\sigma$ small-$R$ blowup and matches pp HM $N_t N_p/N_d^2$ ($0.00\sigma$) and Pb–Pb $S_3$ ($0.63\text{–}0.77\sigma$), while exposing a $\sim 2.3\sigma$ short-distance wavefunction sensitivity in pp $S_3$ (2-body Congleton: $0.131, 0.161$ [$0.03\text{–}0.40\sigma$] vs 3-body EFT: $0.257, 0.240$ [$2.26\text{–}2.27\sigma$]). |
| **Apparent $T_{\rm ch} \approx 156\text{ MeV}$ SHM success vs ALICE *Nature* 2025 ($88.9\%$) & STAR $N_t N_p/N_d^2$ ($>18\sigma$)** (`1809.03071`, `2504.02393`, `2612.37108`) | Kinetics (`1809.03071`), deuteron melting (`2612.37108`), resonance-decay fraction (`2504.02393`), and $N_t N_p/N_d^2$ (`2607.28113`) treated in separate frameworks. | Unified 78-species quantum HRG + PCE + melted-IC kinetic ODE + Wigner dressing predicts $F_{\rm res}^d = 1 - f_{\rm res}^2 = 87.37\%$ ($0.24\sigma$), $98.0\%$ memory erasure ($\mathcal{N}_{\rm eq} = 3.93$), $T_{\rm app} = 157.0\text{ MeV}$ ($d/p = 1.012\times\text{SHM}$, ${}^3\text{He}/p = 0.939\times\text{SHM}$, ${}^3_\Lambda\text{H}/\Lambda = 0.561\text{–}0.593\times\text{SHM}$), and the exact 3-stage $N_t N_p/N_d^2$ chronology ($0.907 \to 0.658 \to 0.412\text{–}0.536$). |
