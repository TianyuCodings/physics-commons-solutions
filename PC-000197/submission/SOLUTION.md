# [PC-197] Solution: Valid compact-droplet bounds (f_rms <= 0.302, B_exact <= 0.198 for MT-III d at R0 = 1 fm), Mehler-Wigner equivalence, and canonical S_3 / Wigner-PCE analysis

## Result

We establish four analytical results and a fixed-input microscopic framework (no light-nucleus fit parameters) addressing PC-197 (`2604.07564`) and the 2026 ALICE/STAR/Andronic clash:

1. **Theorem 1 (Compact-Droplet Bounds & Mehler–Wigner):** Since $\langle e^{-(H-E_B)/T}\rangle\ge e^{-(\langle H\rangle-E_B)/T}$, we certify two valid zero-gap $L^2(\mathbb{R}^3)$ bounds ($\langle r^2\rangle^{1/2}\le 1$ fm, $T_{\rm ch}=156.5$ MeV): pure overlap $f_{\rm rms}=0.3018$ (MT-III $d$), $0.1007$–$0.1180$ ($d$–$\Lambda$), $f_{\rm fact}^{(3)}\le 0.0356$, entangled 6D $f_{\rm ent}^{(3)}\le 0.0741$; exact quantum-Boltzmann $\mathcal{B}_{\rm exact}=0.1981$ ($d$), $0.0677$–$0.0832$ ($d$–$\Lambda$), $\mathcal{B}_{\rm fact}^{(3)}\le 0.0165$, with $\Delta E_{\min}=82.63$ MeV ($d$, $>2\times 40$ MeV). **Theorem 1B** (Mehler–Wigner, err $\le 8.5\times 10^{-16}$) proves summing all confined trap states equals Wigner coalescence ($0.2189$ for MT-III $d$ at $R=1$ fm).
2. **Theorem 2 (Orthogonal $3\to 2$ Amplitude & Tan Contact):** Closed-form Bethe–Peierls recoil gives $\mathcal{I}(\mathbf{k},\mathbf{0})=0$ and $\mathcal{I}\neq 0$ for $Q\neq 0$ (err $7.54\times 10^{-8}$); partial radial integrals **oscillate** (SW $Q=1.5$ fm$^{-1}$: $2.186$ at $r<2$ fm $\to 0.857$ at $5$ fm), not localizing inside $2$ fm. Gaussian sources give $\mathcal{S}_{\rm halo}(R)=2\sqrt{\pi}\gamma R\,\mathrm{erfcx}(2\gamma R)$ ($10.3$–$27.0\times$ above Gaussian) and $B_2^{\rm halo}\to\frac{3\pi}{8mR^2}C_{\rm mol}$ ($R_{\rm fire}\lesssim 1/(2\gamma_X)$ breakdown of `2408.03935`).
3. **Theorem 3 (3-Sector Theorem, Full-HRG Numerical CSM & Wigner):** **Theorem 3A** proves $1<\mathcal{R}_3<3$ ($\mathcal{R}_3\equiv S_3^{\rm CSM}/S_3^{\rm GC}$) for all $V_c>0$ in the **3-sector truncation** ($N,Y,K$; $V_c$-monotonicity fails generally). With $\Xi(1,-2)$ and $\Omega(1,-3)$, both bounds fail at arbitrary densities: $V_c(n_N,n_Y,n_K,n_\Xi,n_\Omega)=(0.01,1,0.01,1,0)\to 4.2524>3$ and $(0.01,1,0.01,0,1)\to 0.5366<1$. **Numerically** over physical 78-species HRG densities ($T_{\rm ch}\in[140,175]$ MeV, $V_c\in[10^{-3},10^4]$ fm$^3$, exact $3^-$ and $1^+$ asymptotes), $\mathcal{R}_3^{\rm 5-sec}\in(1.0004,2.9999)$ decreases monotonically ($\Xi+\Omega$ shift $\le+0.0261$; 3D $(B,S,Q)\in(1,2.47)$), excluding CSM vs ALICE ($0.570\to 0.133$). Diagnosing all 3 clash artifacts (ALICE $2.25\times R_{\rm inv}$; STAR charge-radius mismatch; Andronic CSM$\times$Müller), 3D+6D Wigner matches pp HM $N_t N_p/N_d^2=0.536$ ($0.00\sigma$) and Pb–Pb $S_3$ ($0.63$–$0.77\sigma$); pp $S_3$ shows wavefunction sensitivity: 2b Congleton ($0.131,0.161$; $0.03$–$0.40\sigma$) vs 3b EFT ($0.257,0.240$; $2.26$–$2.27\sigma$).
4. **Theorem 4 (HRG+PCE+Kinetics & 3-Stage Ratio):** 78-species HRG gives $F_{\rm res}^d=1-f_{\rm res}^2=87.37\%$ ($0.24\sigma$, ALICE *Nature* 2025). Melted-IC ($T_m=135$ MeV) $\Delta(1232)$ regeneration gives $\mathcal{N}_{\rm eq}=3.93$ ($98\%$ erasure); Wigner-dressed Pb–Pb gives $d/p=1.012\times$SHM ($T_{\rm app}=157.0$ MeV), ${}^3$He$/p=0.939$, ${}^3_\Lambda$H$/\Lambda=0.491$–$0.518$, and 3-stage $N_t N_p/N_d^2$ ($0.907\to 0.658\to 0.412$–$0.536$).

## Claim

partial result

## Which open part

Addresses $A=2,3$ light-(hyper)nucleus formation mechanisms restated in arXiv:2604.07564 and contested in ALICE (2604.07949), STAR (2607.28113), and Andronic *et al.* (2610.01289):

1. **Compact-droplet SHM:** Valid zero-gap $L^2(\mathbb{R}^3)$ bounds ($f_{\rm rms}$, $\mathcal{B}_{\rm exact}$, entangled $f_{\rm ent}^{(3)}$, $\Delta E_{\min}$) without reversed Jensen, plus Mehler–Wigner equivalence to Wigner coalescence.
2. **Short-range critique:** Exact orthogonal $3\to 2$ recoil amplitude (oscillatory partial integrals, not $r<2$ fm localization) and Tan-contact breakdown of arXiv:2408.03935.
3. **Canonical SHM & 2026 clash:** Analytic 3-sector ($N,Y,K$) bounds $1 < \mathcal{R}_3 < 3$, explicit $\Xi/\Omega$ counterexamples, full 78-species numerical verification ($T_{\rm ch} \in [140,175]$ MeV, $V_c \in [10^{-3},10^4]$ fm$^3$ + exact $0^+,\infty$ asymptotes) in 2D $(B,S)$ and 3D $(B,S,Q)$, clash diagnosis, and 3D+6D Wigner (2b Congleton & 3b EFT).
4. **Apparent $T_{\rm ch} \approx 156$ MeV paradox:** Melted-IC PCE regeneration + Wigner dressing and 3-stage $N_t N_p/N_d^2$ chronology locked to ALICE *Nature* 2025.

**Remaining open (`partial result`):** $\sim 2.3\sigma$ 3b-EFT vs 2b-Congleton pp $S_3$ sensitivity (exact 3-body Wigner densities, $B_\Lambda$), $A \ge 4$ clusters, 3D blast-wave/jet correlations, and in-medium 3-body $T$-matrix melting.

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
proving $\lambda_{\max}^{L^2(\mathbb{R}^3)}(A(\tau,\mu)) = \lambda_{\max}(A_0(\tau,\mu))$ globally! Moreover, because $\lambda_{\max}(A_0(\tau^*,\mu^*)) > 0$ lies strictly above the continuum essential spectrum $(-\infty, 0]$ of $A_0(\tau,\mu)$ (verified explicitly in `verify.py` across all models and radii), it is an isolated discrete eigenvalue; $L(\tau,\mu) = \lambda_{\max}(A_0(\tau,\mu)) + \mu R_0^2$ is globally convex on $(0,\infty) \times [0,\infty)$ with exact Hellmann–Feynman gradient $(\partial_\tau L, \partial_\mu L) = (a - b/\tau^2,\, R_0^2 - \langle r^2\rangle)$, so at the stationary point ($\tau^* = \sqrt{b^*/a^*}$, $\langle r^2\rangle_{\Phi^*} = R_0^2$) strong duality holds with **zero duality gap**: $\mathcal{D}_{\rm exact}(\tau^*,\mu^*) = \mathcal{B}_{\rm primal}(\Phi^*) = \mathcal{B}_{\rm exact}(R_0, T_{\rm ch})$.

**(iii) Exact Minimum Excitation Energy $\Delta E_{\min}(R_0)$ & Single-Energy Model Assumption.**
Independently of any thermal-weight ansatz, the exact variational minimum excitation energy of any state with $\langle r^2\rangle_\Phi^{1/2} \le R_0$ is $\Delta E_{\min}(R_0) \equiv \inf_{\|\Phi\|=1,\langle r^2\rangle_\Phi \le R_0^2}(\langle\Phi|H|\Phi\rangle - E_B) = \sup_{\alpha \ge 0}[\lambda_0(H - E_B + \alpha r^2) - \alpha R_0^2]$, directly testing Andronic *et al.*'s requirement $\Delta E \le 40\text{ MeV}$ (arXiv:1710.09425). Only under the *explicit model assumption* that a compact precursor behaves as a single definite-energy resonance with Boltzmann penalty $e^{-(\langle\Phi|H|\Phi\rangle - E_B)/T_{\rm ch}}$ (not as an upper bound on $\langle\Phi|e^{-(H-E_B)/T_{\rm ch}}|\Phi\rangle$) does one obtain the tighter model-dependent values (e.g., $0.1540$ for MT-III $d$ at $R_0 = 1.0\text{ fm}$). All conclusions below rely exclusively on the strictly valid bounds $f_{\rm rms}$, $\mathcal{B}_{\rm exact}$, and $\Delta E_{\min}$.

Evaluating these bounds on a Dirichlet finite-difference grid ($r_j = j\,\Delta r$, $u(0) = 0$; grid-converged to $<0.15\%$ between $N = 600$ and $N = 900$) at $T_{\rm ch} = 156.5\text{ MeV}$ gives:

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

### 3. Theorem 3: Three-Sector Canonical Truncation Theorem, Full 78-Species HRG Canonical Analysis, 2026 Clash Diagnosis, and Full Quantum Wigner Evaluation

#### 3A.1. Theorem 3A (Three-Sector Canonical Truncation: $N(1,0)$, $Y(1,-1)$, $K(0,+1)$ Only)

Consider first the **three-sector truncation** of the canonical statistical model (CSM) with exact $(B, S)$ conservation in correlation volume $V_c > 0$ at vanishing chemical potentials, retaining only the three dominant singly charged/strange hadron sectors $N(B=1,S=0)$, $Y(B=1,S=-1)$, and $K(B=0,S=+1)$ (with their antiparticles, and omitting multi-strange $\Xi(1,-2)$ and $\Omega(1,-3)$ baryons, which are analyzed in full in §3A.2 below). Let $x_N = V_c n_N$, $x_Y = V_c n_Y$, $x_K = V_c n_K > 0$ for arbitrary positive densities $n_N, n_Y, n_K > 0$. The truncated partition function in sector $(B, S = -q)$ is
$$Z_{\rm 3-sec}(B, -q) = \sum_{m=-\infty}^{\infty} I_{B-m}(2x_N)\,I_m(2x_Y)\,I_{m-q}(2x_K) = \frac{1}{(2\pi)^2}\iint_{[0,2\pi)^2} e^{2x_N\cos\theta + 2x_Y\cos(\theta+\phi) + 2x_K\cos\phi} e^{-i(B\theta + q\phi)}\,d\theta\,d\phi,$$
and the canonical correction to $S_3 = ({}^3_\Lambda\text{H}/{}^3\text{He})/(\Lambda/p)$ is $\mathcal{R}_3^{\rm 3-sec}(V_c) \equiv \frac{Z_{\rm 3-sec}(3,-1)\,Z_{\rm 3-sec}(1,0)}{Z_{\rm 3-sec}(1,-1)\,Z_{\rm 3-sec}(3,0)}$.

**Theorem 3A (Three-Sector Truncation):** *For all $x_N, x_Y, x_K > 0$,*
$$1 < \mathcal{R}_3^{\rm 3-sec}(V_c) = \frac{Z_{\rm 3-sec}(3,-1)\,Z_{\rm 3-sec}(1,0)}{Z_{\rm 3-sec}(1,-1)\,Z_{\rm 3-sec}(3,0)} < 3.$$

*Proof — Part 1 (lower bound $> 1$):* For any $z > 0$ and all $k \in \mathbb{Z}$, strict log-concavity of modified Bessel functions $I_k(z)^2 > I_{k-1}(z)I_{k+1}(z)$ implies that $K_N(B,m) \equiv I_{B-m}(2x_N)$ is strictly totally positive of order 2 ($\mathrm{STP}_2$) in $(B,m) \in \mathbb{Z}^2$, and $K_S(m,q) \equiv I_m(2x_Y) I_{m-q}(2x_K)$ is $\mathrm{STP}_2$ in $(m,q) \in \mathbb{Z}^2$. By the absolutely convergent infinite Cauchy–Binet identity (Karlin's $\mathrm{TP}_2$ composition theorem),
$$Z_{\rm 3-sec}(1,0)\,Z_{\rm 3-sec}(3,-1) - Z_{\rm 3-sec}(1,-1)\,Z_{\rm 3-sec}(3,0) = \sum_{m_1 < m_2} \det\begin{pmatrix}K_N(1,m_1) & K_N(1,m_2)\\ K_N(3,m_1) & K_N(3,m_2)\end{pmatrix}\det\begin{pmatrix}K_S(m_1,0) & K_S(m_1,1)\\ K_S(m_2,0) & K_S(m_2,1)\end{pmatrix} > 0,$$
proving $\mathcal{R}_3^{\rm 3-sec}(V_c) > 1$ for every $x_N, x_Y, x_K > 0$.

*Proof — Part 2 (upper bound $< 3$):*
1. *Exact Fourier–torus power-series factorization:* Write $Z_{\rm 3-sec}(b_1,-q_1)Z_{\rm 3-sec}(b_2,-q_2)$ as a 4-fold integral over $(\theta_1,\theta_2,\phi_1,\phi_2) \in [0,2\pi)^4$, and substitute $\theta_1 = \alpha+\beta$, $\theta_2 = \alpha-\beta$, $\phi_1 = \gamma+\delta$, $\phi_2 = \gamma-\delta$. Because $(\alpha,\beta) \in [0,2\pi)^2$ covers $[0,2\pi)^2$ modulo $2\pi$ exactly twice with constant Jacobian $2$, the normalized torus average is preserved identically, and $2(\cos(\alpha+\beta)+\cos(\alpha-\beta)) = (2\cos\alpha)(2\cos\beta)$ (and analogously for $\alpha+\gamma,\beta+\delta$ and $\gamma,\delta$). Expanding the exponential in powers of $(x_N, x_Y, x_K)$ factorizes the $(\alpha,\gamma)$ and $(\beta,\delta)$ integrals term by term:
   $$Z_{\rm 3-sec}(b_1,-q_1)\,Z_{\rm 3-sec}(b_2,-q_2) = \sum_{A,B,C \ge 0} \frac{x_N^A x_Y^B x_K^C}{A!\,B!\,C!}\, F_{A,B,C}(b_1+b_2,\,q_1+q_2)\,F_{A,B,C}(b_1-b_2,\,q_1-q_2),$$
   where the nonnegative integer $F_{A,B,C}(m,n)$ is given by
   $$F_{A,B,C}(m,n) \equiv \frac{1}{(2\pi)^2}\iint_{[0,2\pi)^2} (2\cos\alpha)^A(2\cos(\alpha+\gamma))^B(2\cos\gamma)^C e^{-i(m\alpha+n\gamma)}\,d\alpha\,d\gamma = \sum_{r \in \mathbb{Z}} \binom{B}{\frac{B+r}{2}}\binom{A}{\frac{A+m-r}{2}}\binom{C}{\frac{C+n-r}{2}}$$
   (with $\binom{N}{k} = 0$ if $k \notin \{0,1,\dots,N\}$). Both products share $(b_1+b_2, q_1+q_2) = (4,1)$, differing only in $(b_1-b_2,q_1-q_2) = (-2,1)$ vs $(+2,1)$:
   $$3\,Z_{\rm 3-sec}(1,-1)\,Z_{\rm 3-sec}(3,0) - Z_{\rm 3-sec}(3,-1)\,Z_{\rm 3-sec}(1,0) = \sum_{A,B,C \ge 0} \frac{x_N^A x_Y^B x_K^C}{A!\,B!\,C!}\, F_{A,B,C}(4,1)\,\Big[\,3\,F_{A,B,C}(-2,1) - F_{A,B,C}(2,1)\,\Big].$$
2. *Symmetrization and single sign-change:* Whenever $F_{A,B,C}(4,1) > 0$, there exists $r \equiv B \pmod 2$ with $|4-r| \le A$ ($A \equiv B \pmod 2$) and $|1-r| \le C$ ($C \equiv B+1 \pmod 2$), so $M \equiv A + C$ is **odd** and $4 - A \le r \le 1 + C \implies M \ge 3$. Since $w_r \equiv \binom{B}{(B+r)/2} = w_{-r}$ is even and nonincreasing for $r \ge 0$ ($r \equiv A \pmod 2$), pairing $+r$ and $-r$ gives
   $$3\,F_{A,B,C}(-2,1) - F_{A,B,C}(2,1) = \sum_{\substack{r \ge 0 \\ r \equiv A \pmod 2}} w_r\, d_r, \qquad d_r \equiv 3\,\widetilde{T}_r(-2,1) - \widetilde{T}_r(2,1).$$
   For $r = 0$ ($A$ even), $\widetilde{T}_0(-2,1) = \binom{A}{(A-2)/2}\binom{C}{(C+1)/2} = \widetilde{T}_0(2,1)$, so $d_0 = 2\widetilde{T}_0(2,1) \ge 0$. For $r \ge 1$ ($r \equiv A \equiv C+1 \pmod 2$), defining $p_r = \binom{A}{(A+2-r)/2}$, $q_r = \binom{A}{(A-2-r)/2}$, $u_r = \binom{C}{(C+1-r)/2}$, $v_r = \binom{C}{(C-1-r)/2}$ gives $\widetilde{T}_r(-2,1) = q_r u_r + p_r v_r$ and $\widetilde{T}_r(2,1) = p_r u_r + q_r v_r$. For $A = 0$ ($C \ge 3$ odd), only $r = 2$ survives with $d_2 = \binom{C}{(C-1)/2}\frac{2(C-3)}{C+3} \ge 0$; for $C = 0$ ($A \ge 3$ odd), only $r = 1$ survives with $d_1 = \binom{A}{(A-1)/2}\frac{2(A-3)}{A+3} \ge 0$. For $A, C \ge 1$, $p_r, u_r > 0$ on $1 \le r \le R_{\max} \equiv \min(A+2, C+1)$ (and $d_r = 0$ for $r > R_{\max}$), with nonincreasing ratios
   $$\alpha(r) \equiv \frac{q_r}{p_r} = \begin{cases}\dfrac{(A-r)(A+2-r)}{(A+r)(A+2+r)}, & 1 \le r \le A-2,\\ 0, & r \in \{A, A+2\},\end{cases} \qquad \beta(r) \equiv \frac{v_r}{u_r} = \frac{C+1-r}{C+1+r} \in [0, 1).$$
   Since $g(\alpha,\beta) = \frac{\alpha+\beta}{1+\alpha\beta}$ is strictly increasing in both arguments on $[0,1)^2$, $\widetilde{T}_r(-2,1)/\widetilde{T}_r(2,1) = g(\alpha(r),\beta(r))$ is nonincreasing in $r$ (and $\le 1 = \widetilde{T}_0(-2,1)/\widetilde{T}_0(2,1)$). Thus $d_r$ changes sign **at most once**, from $\ge 0$ to $\le 0$.
3. *Vandermonde total sum, Abel summation, and strict positivity:* Writing $M = A + C = 2s + 1 \ge 3$ ($s \ge 1$), Vandermonde's identity gives $S_\infty = 3\binom{2s+1}{s-1} - \binom{2s+1}{s} = \binom{2s+1}{s}\frac{2(s-1)}{s+2} \ge 0$. Hence every partial sum $S_R = \sum_{0 \le r \le R,\,r\equiv A\pmod 2} d_r \ge \min(0, S_\infty) = 0$, and Abel summation against $w_r \ge w_{r+2} \ge 0$ yields $3\,F_{A,B,C}(-2,1) - F_{A,B,C}(2,1) = \sum_{r\ge 0}(w_r - w_{r+2})S_r \ge 0$ for every term, with strict positivity at $(A,B,C) = (5,1,0)$ ($F_{5,1,0}(4,1) = 5$, $3F_{5,1,0}(-2,1) - F_{5,1,0}(2,1) = 5 > 0$). $\blacksquare$

*Non-monotonicity in $V_c$ even within the three-sector truncation:* Monotonicity in $V_c$ does **not** hold for arbitrary positive densities $(n_N, n_Y, n_K)$: for $(n_N, n_Y, n_K) = (10^{-3}, 10, 10^{-3})$, $\mathcal{R}_3^{\rm 3-sec}$ drops to $2.469185$ at $V_c = 0.04642$, then *rises* back to $2.994205$ at $V_c = 21.54$ before finally approaching $1^+$, while always staying strictly inside $(1,3)$.

#### 3A.2. Full 78-Species HRG Canonical Analysis (Including $\Xi(1,-2)$ and $\Omega(1,-3)$): Counterexamples, Exact Asymptotics, and Physical-Density Numerical Verification

In our complete 78-species light-flavor $(u, d, s)$ PDG HRG table (Boltzmann statistics in the charged baryon/strange sectors, as in Vovchenko *et al.* arXiv:1808.05245), every meson has $S \in \{0, \pm 1\}$ and every baryon has $S \in \{0, -1, -2, -3\}$. Because neutral $S=0$ mesons factor out of $(B, S)$ projection, exact $(B, S)$ canonical conservation for the **full 78-species HRG** involves **exactly five** charged sectors (paired with antiparticles): $N(1,0)$, $Y(1,-1)$, $K(0,+1)$, $\Xi(1,-2)$, and $\Omega(1,-3)$, with $x_i = V_c n_i$:
$$Z_{\rm 5-sec}(B, -q) = \frac{1}{(2\pi)^2}\iint_{[0,2\pi)^2} \exp\!\Big[2x_N\cos\theta + 2x_Y\cos(\theta+\phi) + 2x_K\cos\phi + 2x_\Xi\cos(\theta+2\phi) + 2x_\Omega\cos(\theta+3\phi)\Big] e^{-i(B\theta + q\phi)}\,d\theta\,d\phi$$
$$= \sum_{m_Y, m_\Xi, m_\Omega \in \mathbb{Z}} I_{B - m_Y - m_\Xi - m_\Omega}(2x_N)\,I_{m_Y}(2x_Y)\,I_{m_\Xi}(2x_\Xi)\,I_{m_\Omega}(2x_\Omega)\,I_{m_Y + 2m_\Xi + 3m_\Omega - q}(2x_K).$$

**1. Failure of unconditional bounds at arbitrary positive densities (explicit counterexamples):**
Once multi-strange baryons carrying $|S| \ge 2$ per baryon ($\Xi, \Omega$) are included, the partition function is no longer a 1D $\mathrm{STP}_2$ kernel composition, and **both** bounds of Theorem 3A fail at arbitrary positive densities (verified independently by exact 2D Fourier projection and exact 5-sector Bessel summation to $\le 1.3\times 10^{-13}$):
- *Upper bound $> 3$ counterexample ($\Xi$-dominated):* At $V_c(n_N, n_Y, n_K, n_\Xi, n_\Omega) = (0.01, 1, 0.01, 1, 0)$,
  $$\mathcal{R}_3^{\rm 5-sec} = \mathbf{4.252429} > 3.$$
  *Mechanism:* In the pure $(Y, \Xi)$ limit ($x_N = x_K = x_\Omega = 0$), $(B, q) = (m_Y + m_\Xi, m_Y + 2m_\Xi)$ uniquely fixes $(m_Y, m_\Xi) = (2B - q, q - B)$, collapsing $Z(B,-q) = I_{|2B-q|}(2x_Y) I_{|q-B|}(2x_\Xi)$ and giving $\mathcal{R}_3 = \frac{I_5(2x_Y)I_2(2x_Y)}{I_1(2x_Y)I_6(2x_Y)}\cdot\frac{I_2(2x_\Xi)I_1(2x_\Xi)}{I_0(2x_\Xi)I_3(2x_\Xi)} \to 3 \times 3 = \mathbf{9}$ as $x_Y, x_\Xi \to 0^+$ (specifically $8.999496$ at $x_Y = x_\Xi = 0.01$).
- *Lower bound $< 1$ counterexample ($\Omega$-dominated):* At $V_c(n_N, n_Y, n_K, n_\Xi, n_\Omega) = (0.01, 1, 0.01, 0, 1)$,
  $$\mathcal{R}_3^{\rm 5-sec} = \mathbf{0.536565} < 1.$$
  *Mechanism:* $\Omega(1,-3)$ opens the $(B=3, S=0)$ channel $N + 3Y + \bar{\Omega}$ ($\frac{1}{6}x_N x_Y^3 x_\Omega$) relative to the $(B=3, S=-1)$ channel $4Y + \bar{\Omega}$ ($\frac{1}{24}x_Y^4 x_\Omega$), introducing the exact negative degree-6 monomial $-\frac{1}{8} x_N x_Y^4 x_\Omega$ directly into $Z_{\rm 5-sec}(3,-1)Z_{\rm 5-sec}(1,0) - Z_{\rm 5-sec}(1,-1)Z_{\rm 5-sec}(3,0)$ (verified in exact rational arithmetic in `verify.py`).

Consequently, **no unconditional all-density theorem** $1 < \mathcal{R}_3^{\rm 5-sec} < 3$ holds for arbitrary positive $(n_N, n_Y, n_K, n_\Xi, n_\Omega)$.

**2. Exact small-$V_c$ and large-$V_c$ analytical asymptotics for the full 5-sector model (valid for all positive densities):**
- *Small $V_c \to 0^+$:* Expanding the exact 5-sector products through degree 6 (exact rational verification in `verify.py`) shows that at degree 5 the sole multi-strange term is $\frac{1}{2}x_N^3 x_K x_\Xi$ in the numerator and $\frac{1}{6}x_N^3 x_K x_\Xi$ in the denominator—canceling **identically** in $\text{Num} - 3\,\text{Den} = 0$. Therefore **both** the $V_c \to 0^+$ limit ($3$) and the $\mathcal{O}(V_c)$ linear slope are completely independent of $n_\Xi$ and $n_\Omega$:
  $$\mathcal{R}_3^{\rm 5-sec}(V_c) = 3 - n_K\!\left(2\frac{n_N}{n_Y} + 3\frac{n_Y}{n_N}\right) V_c + \left(c_2^{(3)} + \Delta c_2^{\Xi,\Omega}\right) V_c^2 + \mathcal{O}(V_c^3) \xrightarrow{V_c \to 0^+} 3^-,$$
  with multi-strange baryons entering first at $\mathcal{O}(V_c^2)$ via the exact closed-form coefficient
  $$\Delta c_2^{\Xi,\Omega} = 2\frac{n_N n_K^2 n_\Xi}{n_Y^2} - 3\frac{n_K^2 n_\Xi}{n_N} - 2 n_N n_\Xi - 2\frac{n_Y^2 n_\Xi}{n_N} - 2\frac{n_N n_\Xi n_\Omega}{n_Y} - 3\frac{n_Y n_\Xi n_\Omega}{n_N} - \frac{11}{4}\frac{n_Y^3 n_\Omega}{n_N^2}$$
  ($= +9.232531 \times 10^{-4}\text{ fm}^{-6}$ at $T_{\rm ch} = 156.5\text{ MeV}$, matching $(\mathcal{R}_3^{\rm 5-sec} - \mathcal{R}_3^{\rm 3-sec})/V_c^2 = 9.232171 \times 10^{-4}\text{ fm}^{-6}$ at $V_c = 10^{-4}\text{ fm}^3$).
- *Large $V_c \to \infty$ (and exact isospin identity with 3D $(B, S, Q)$):* With susceptibility matrix $\chi_{(B,S)} = 2\begin{pmatrix} n_N + n_Y + n_\Xi + n_\Omega & n_Y + 2n_\Xi + 3n_\Omega \\ n_Y + 2n_\Xi + 3n_\Omega & n_K + n_Y + 4n_\Xi + 9n_\Omega \end{pmatrix}$, the Gaussian saddle-point expansion gives, for *all* positive densities,
  $$\mathcal{R}_3^{\rm 5-sec}(V_c) = 1 + \frac{2\chi_{Bq}}{V_c \det\chi_{(B,S)}} + \mathcal{O}(V_c^{-2}) \xrightarrow{V_c \to \infty} 1^+.$$
  Because $\chi_{Bq} = 2(n_Y + 2n_\Xi + 3n_\Omega) > 0$ and $\det\chi_{(B,S)} > 0$, $\mathcal{R}_3^{\rm 5-sec}(V_c)$ always approaches $1^+$ from above at large $V_c$. Moreover, under exact isospin symmetry $Q = I_3 + \frac{B+S}{2}$, $\chi$ block-diagonalizes as $\chi_{(B,S)} \oplus \chi_{I_3 I_3}$ and $I_3({}^3_\Lambda\text{H})^2 + I_3(p)^2 = 0 + \frac{1}{4} = I_3(\Lambda)^2 + I_3({}^3\text{He})^2$, so electric-charge conservation cancels **identically** at $\mathcal{O}(1/V_c)$: at $T_{\rm ch} = 156.5\text{ MeV}$, $c_1^{\rm 3D\,(B,S,Q)} = c_1^{\rm 5-sec} = \mathbf{8.2674\text{ fm}^3}$ (a $+22.1\%$ larger enhancement than the 3-sector $c_1^{\rm 3-sec} = 6.7705\text{ fm}^3$, driven by $2n_\Xi + 3n_\Omega$ in $\chi_{Bq}$).

**3. Full 78-species HRG conclusion (established numerically across physical freeze-out densities):**
At physical chemical freeze-out temperatures $T_{\rm ch} \in [140, 175]\text{ MeV}$, thermal mass suppression enforces the strong hierarchy $n_K > n_N > n_Y \gg n_\Xi \gg n_\Omega$: at $T_{\rm ch} = 156.5\text{ MeV}$, $n_N = 0.01685$, $n_Y = 0.00773$, $n_K = 0.04116$, $n_\Xi = 0.001510$ ($0.1953\,n_Y$), and $n_\Omega = 0.0001240$ ($0.01604\,n_Y\text{ fm}^{-3}$). Scanning all **37 temperatures** $T_{\rm ch} \in [140, 175]\text{ MeV}$ (step $1\text{ MeV}$ plus $156.5\text{ MeV}$) $\times$ **100 log-spaced correlation volumes** $V_c \in [10^{-3}, 10^4]\text{ fm}^3$ ($3{,}700$ exact evaluations, with Bessel vs 2D-Fourier cross-checks agreeing to $1.10\times 10^{-13}$) demonstrates numerically:
- **Global bounds on the physical HRG domain:** $\mathcal{R}_3^{\rm 5-sec}(V_c)$ stays strictly inside $(1, 3)$ everywhere, with global minimum **$1.000389$** ($T = 175\text{ MeV}, V_c = 10^4\text{ fm}^3$) and global maximum **$2.999879$** ($T = 140\text{ MeV}, V_c = 10^{-3}\text{ fm}^3$), and decreases **strictly monotonically** in $V_c$ for every $T_{\rm ch} \in [140, 175]\text{ MeV}$.
- **Exact $\Xi + \Omega$ shift magnitude:** Across all $3{,}700$ physical HRG points, $\mathcal{R}_3^{\rm 5-sec} - \mathcal{R}_3^{\rm 3-sec} > 0$ everywhere—including $\Xi$ and $\Omega$ *increases* the canonical enhancement slightly above the 3-sector value by at most **$+0.02608$** absolute ($T = 145\text{ MeV}, V_c = 46.4\text{ fm}^3$) and **$+2.11\%$** relative ($T = 143\text{ MeV}, V_c = 64.3\text{ fm}^3$). At $T_{\rm ch} = 156.5\text{ MeV}$: pp MB ($V_c = 17.7\text{ fm}^3$) shifts from $1.46567 \to 1.48893$ ($+0.02325$); pp HM ($79.2\text{ fm}^3$) from $1.09270 \to 1.10996$ ($+0.01726$); Pb–Pb 0–10% ($4539.6\text{ fm}^3$) from $1.00149 \to 1.00182$ ($+0.00033$).
- **Full 78-species 3D $(B, S, Q)$ ensemble:** Across $T_{\rm ch} \in [140, 175]\text{ MeV}$, adding exact electric-charge conservation across all 78 species lowers the exact $V_c \to 0^+$ limit from $3$ to $2.3806\text{–}2.4609$ ($2.4189$ at $T_{\rm ch} = 156.5\text{ MeV}$), decreases monotonically across $V_c$, and stays strictly inside $(1, 2.47) \subset (1, 3)$ ($1.48185$ in pp MB, $1.11137$ in pp HM, $1.00182$ in Pb–Pb 0–10% at $T_{\rm ch} = 156.5\text{ MeV}$).

Because the full 78-species HRG canonical ratio stays strictly $> 1$ across all physical freeze-out temperatures $T_{\rm ch} \in [140, 175]\text{ MeV}$ over the scanned range $V_c \in [10^{-3}, 10^4]\text{ fm}^3$ as well as both exact $V_c \to 0^+$ and $V_c \to \infty$ asymptotes (in both 2D $(B, S)$ and 3D $(B, S, Q)$), whereas ALICE measures strong small-system suppression of $S_3$ ($0.570 \pm 0.170$ in Pb–Pb 2.76 TeV $\to 0.144 \pm 0.042$ in pp HM $\to 0.133 \pm 0.055$ in pp MB), **point-like CSM is ruled out on $S_3$ independently of $V_c$ at physical HRG densities** (a numerical full-model exclusion backed analytically by Theorem 3A in the three-sector truncation and by exact $V_c \to 0^+$ and $V_c \to \infty$ asymptotes in the full 5-sector model).

#### 3B. Quantitative Diagnosis of the 2026 Three-Way Clash

1. **ALICE (arXiv:2604.07949, April 2026):** In Methods, ALICE multiplied 1D femtoscopic radii $R_{\rm inv}$ by $2.25$ before inserting them into the analytical Gaussian coalescence formula of Sun, Ko & Dönigus (arXiv:1812.05175), obtaining $R_{2604} = 0.40 + 0.62\langle dN_{\rm ch}/d\eta\rangle^{0.38} = 1.69\text{ fm}$ (pp MB), $2.68\text{ fm}$ (pp HM), $11.02\text{ fm}$ (Pb–Pb 0–10%)—a factor $2.06\text{–}2.21\times$ larger than the unrescaled ALICE $p\text{--}p$ $R_{\rm inv} = 0.428\langle dN_{\rm ch}/d\eta\rangle^{1/3} - 0.05 = 0.76, 1.29, 5.12\text{ fm}$ (arXiv:2505.01061). Yet Sun–Ko–Dönigus Eq. (82) defines $f_{p,n} \propto e^{-x^2/(2R^2)}$, whose pair distribution is $(4\pi R^2)^{-3/2}e^{-r^2/(4R^2)}$—so $R \equiv R_{\rm inv}$ *directly* (whereas $4/\sqrt{\pi} = 2.2568$ is $\langle r^*\rangle/R_{\rm inv}$). Removing this $2.08\text{–}2.25\times$ inflation shifts ALICE's Gaussian radius from $9.54\text{ fm}$ down to **$4.24\text{–}4.59\text{ fm}$**, matching STAR's free Gaussian fit **$4.69^{+0.56}_{-0.44}\text{ fm}$** ($4.2\sigma$ tension with $B_\Lambda$).
2. **STAR (arXiv:2607.28113, July 2026):** STAR used unrescaled $R_{\rm inv}$ and rightly showed that Gaussian ${}^3_\Lambda\text{H}$ fails at $4.2\sigma$, but paired non-Gaussian Hulthén $d$ and Congleton ${}^3_\Lambda\text{H}$ with **charge-radius Gaussian** $t$ ($b_t = 1.77\text{ fm}$) and ${}^3\text{He}$ ($b_{{}^3\text{He}} = 1.97\text{ fm}$, vs AV18+UIX point-nucleon matter radii $1.683\text{ fm}$ and $1.715\text{ fm}$, arXiv:2504.02491 Table 1). This mismatch caused (a) an unphysical small-$R$ blowup of $S_3^{\rm STAR,mix}$ to $0.546$ in pp HM ($9.5\sigma$ above ALICE) and $0.886$ in pp MB ($13.8\sigma$ above ALICE), and (b) the low-multiplicity downward plunge of $N_t N_p/N_d^2$ ($0.349$ at Isobar 40–80%, $0.187$ at pp MB).
3. **Andronic *et al.* (arXiv:2610.01289, October 2026):** Evaluating Müller's exact spatial overlap $\mathcal{S}_i^{\rm Muller}(V) = \int_0^{2R_V} P_i(r)[1 - \frac{3}{4}(r/R_V) + \frac{1}{16}(r/R_V)^3]\,dr$ at $V = 2.572\langle dN_{\rm ch}/d\eta\rangle\text{ fm}^3$ gives $\mathcal{S}_d^{\rm Muller} = 0.1888$ (pp MB) $\to 0.7764$ (Pb–Pb 0–10%) and $\mathcal{S}_{{}^3_\Lambda\text{H}}^{\rm Muller} = 0.0086 \to 0.3818$—quantitatively comparable to Wigner coalescence $\mathcal{S}_i^{\rm Wigner}(R_{\rm inv})$. Multiplying $\mathcal{S}_i^{\rm Muller}$ *on top of* $V_c = 1\,dV/dy$ full 5-sector canonical suppression double-counted finite-size suppression in pp MB down to $1.19\times 10^{-9}$, whereas in central Pb–Pb (where canonical suppression is absent) $\mathcal{S}_{{}^3_\Lambda\text{H}}^{\rm Muller} \times 4.2\times 10^{-6} = \mathbf{1.60\times 10^{-6}}$ directly reproduces ALICE 5.02 TeV Pb–Pb data (arXiv:2405.19839).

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

Solving exact isentropic partial chemical equilibrium (conserving $n_\pi^{\rm tot}/s$, $n_N^{\rm tot}/s$, $n_K^{\rm tot}/s$, $n_\Lambda^{\rm tot}/s$ with exact Bose–Einstein/Fermi–Dirac cluster expansions) from $T_{\rm ch} = 156.5\text{ MeV}$ to $T_{\rm kf} = 100.0\text{ MeV}$ yields $V/V_{\rm ch} = 3.05$, $\mu_\pi = 87.7\text{ MeV}$, $\mu_N = 334.9\text{ MeV}$, $\mu_\Lambda = 387.3\text{ MeV}$, and $f_{\rm free}(100\text{ MeV}) = 0.4816$. In point-like PCE, relativistic $K_2(m/T)$ kinematics plus $\Delta \to N\pi$ nucleon liberation raise equilibrium cluster ratios modestly above SHM: $(d/p)_{\rm PCE}/{\rm SHM} = 1.373$, $({}^3\text{He}/p)_{\rm PCE}/{\rm SHM} = 1.370$, $({}^4\text{He}/p)_{\rm PCE}/{\rm SHM} = 1.426$, and $({}^3_\Lambda\text{H}/\Lambda)_{\rm PCE}/{\rm SHM} = 1.198$ (slightly below $1.370$ because $\Sigma^0 \to \Lambda\gamma$ stays thermal at $T_{\rm kf}$ and $B_{{}^3_\Lambda\text{H}} < B_{{}^3\text{He}}$).

By Tang *et al.* (Dec 22, 2026, arXiv:2612.37108), deuterons are melted above $T_m = 135\text{ MeV}$. Integrating the relativistic pion-catalyzed rate equation $\frac{dR_d}{d\tau} = -\Gamma_{\rm break}(\tau)[R_d(\tau) - R_d^{\rm PCE}(\tau)]$ with the experimental $\Delta(1232)$ impulse-approximation breakup cross section ($F_d = 0.72$, peak $181.8\text{ mb}$, $\langle\sigma v\rangle = 58.0\text{–}67.4\text{ mb}\cdot c$) across central Pb–Pb ($\tau_m = 9.99 \to \tau_{\rm kf} = 16.50\text{ fm}/c$, $\Delta\tau = 6.51\text{ fm}/c$) yields:
- **Optical depth:** $\mathcal{N}_{\rm eq} = \int_{\tau_m}^{\tau_{\rm kf}}\Gamma_{\rm break}(\tau)\,d\tau = \mathbf{3.93}$, erasing $1 - e^{-\mathcal{N}_{\rm eq}} = \mathbf{98.0\%}$ of any initial state at $T_m$ (starting from completely melted $R_d(T_m)=0$ gives $R_d^{\rm pt} = 1.2673\times\text{SHM}$ vs $1.2869\times\text{SHM}$ from $R_d(T_m)=1.0$—only $1.5\%$ difference).
- **Cancellation explaining the "apparent $T_{\rm ch} \approx 156\text{ MeV}$" paradox:** Dressing the point-like PCE kinetic freeze-out yield by exact Section 3C full quantum Wigner factors at central Pb–Pb ($R_{\rm inv} = 5.12\text{ fm}$, $T_{\rm kf} = 100\text{ MeV}$: $\mathcal{S}_d = 0.7987$, $\mathcal{S}_{{}^3\text{He}} = 0.6849$, $\mathcal{S}_{{}^3_\Lambda\text{H}} = 0.4095$ [2b] / $0.4323$ [3b-EFT]) yields:
  - $d/p$: $1.2673 \times 0.7987 = \mathbf{1.0122\times\text{SHM}} \implies$ apparent SHM temperature **$T_{\rm app} = 157.0\text{ MeV}$** (matching $T_{\rm ch} = 156.5\text{ MeV}$ and ALICE $T_{\rm nuclei} = 159\pm 5\text{ MeV}$).
  - ${}^3\text{He}/p$: $1.370 \times 0.6849 = \mathbf{0.9387\times\text{SHM}}$ (within $6\%$ of SHM).
  - ${}^3_\Lambda\text{H}/\Lambda$: $1.198 \times 0.4095 = \mathbf{0.4907\times\text{SHM}}$ (2b Congleton, $2.04\times$ suppression) or $1.198 \times 0.4323 = \mathbf{0.5181\times\text{SHM}}$ (3b EFT, $1.93\times$ suppression), consistent with ALICE 5.02 TeV Pb–Pb suppression below SHM (arXiv:2405.19839).
- In HM $pp$ ($\Delta\tau = 1.95\text{ fm}/c$), $\mathcal{N}_{\rm eq} = 1.18 \sim \mathcal{O}(1)$, so finite-size quantum Wigner coalescence governs the final yield.

#### 4D. Exact 3-Stage $N_t N_p/N_d^2$ Chronology Diagnostic

In any thermal equilibrium stage where free nucleons constitute fraction $f_{\rm free} = n_p^{\rm free}/n_p^{\rm tot}$ of the final protons while bound clusters equilibrate with free nucleons ($n_A \propto (n_p^{\rm free})^A$),
$$\left(\frac{N_t N_p}{N_d^2}\right)_{\rm stage} = \frac{1}{f_{\rm free}(\text{stage})}\,\left(\frac{N_t N_p}{N_d^2}\right)_{\rm free}.$$
This splits the formation timeline into three sharply separated regimes:
- **Stage 1 (SHM at $T_{\rm ch} = 156.5\text{ MeV}$, $f_{\rm free} = 0.355$):** $N_t N_p/N_d^2 = \mathbf{0.907}$ (matching STAR Thermal-FIST $0.862\text{–}0.895$, excluded at $\chi^2/\text{NDF} = 374.3/4$).
- **Stage 2 (PCE at $T_{\rm kf} = 100\text{ MeV}$ *prior* to final $\Delta\to N\pi$ decay, $f_{\rm free} = 0.482$):** $N_t N_p/N_d^2 = \mathbf{0.658}$ (still excluded).
- **Stage 3 (post-$\Delta$-decay final formation, $f_{\rm free} \to 1$, locked directly to ALICE *Nature* 2025 $F_{\rm res}^d = 1 - f_{\rm res}^2 = 88.9\%$):** drops by $f_{\rm free}$ to $0.317$ (uniform box) / $\mathbf{0.422}$ (2D boost-invariant cylinder, non-relativistic large-$R$ asymptote $\frac{2}{3\sqrt{3}} = 0.3849$; finite-size dressed $0.412\text{–}0.536$), reproducing ALICE and STAR data across system sizes.

## Verification

All numerical results, identities, primal–dual certificates, counterexamples, algebraic proof checks, full 78-species canonical scans, quadrature tests, and experimental comparisons are reproduced deterministically by `verify.py` (Python 3 + NumPy + SciPy only, zero network calls, zero warnings under `python3 -W error`, runtime **31.42 s**). Specifically, `verify.py` verifies:

1. **Section 1:** Exact Dirichlet finite-difference eigenstates for MT-III, square-well, and Hulthén deuterons and SW/WS/Gaussian EFT hypertritons (including $B_\Lambda \in [105, 200]\text{ keV}$ sweep); entrywise positivity-preserving heat-kernel domination $0 \le (W_{\ell=1})_{ij} \le (W_{\ell=0})_{ij}$ and $\lambda_{\max}(A_1) < \lambda_{\max}(A_0)$; exact Cauchy–Schwarz zero-gap pure-overlap bounds $f_{\rm rms}$ (plus factorized $f_{\rm fact}^{(3)}$ and entangled 6D $f_{\rm ent}^{(3)}$); exact AM-GM zero-gap quantum-Boltzmann bounds $\mathcal{B}_{\rm exact}$ (with explicit verification of Jensen's inequality in the correct direction and reproduction of the MT-III counterexample $0.1981 > 0.1540$ at $R_0 = 1.0\text{ fm}$); exact variational $\Delta E_{\min}(R_0)$; and the Mehler–Wigner trace identity against direct summation of up to 180 radial harmonic-oscillator eigenstates to relative error $\le 8.5\times 10^{-16}$.
2. **Section 2:** Exact zero-range orthogonality ($|\mathcal{I}(\mathbf{k},\mathbf{0})| = 0.00$) and agreement of closed-form $\mathcal{I}(\mathbf{k},\mathbf{Q})$ with direct radial quadrature to $7.54\times 10^{-8}$; exact finite-range square-well $s$-wave orthogonality ($6.76\times 10^{-5}$) and explicit verification of oscillatory partial radial amplitudes ($2.186$ at $r < 2\text{ fm}$, $0.857$ at $r < 5\text{ fm}$, $1.170$ at $r < 8\text{ fm}$, $0.860$ at $r < 10\text{ fm}$ at $Q = 1.5\text{ fm}^{-1}$); exact Tan-contact identity and small-source halo-to-Gaussian enhancements.
3. **Section 3:** Exact rational verification of Theorem 3A (three-sector truncation $N, Y, K$ only: Fourier–torus factorization up to degree 8, Abel partial sums for $A, C < 30$, and non-monotonicity counterexample); exact 5-sector degree-6 rational checks ($\mathcal{O}(V_c)$ $\Xi$ cancellation and exact $-\frac{1}{8} x_N x_Y^4 x_\Omega$ term in $\text{Num} - \text{Den}$); independent Fourier and Bessel reproduction of **both** multi-strange counterexamples ($(0.01,1,0.01,1,0) \to 4.252429 > 3$ and $(0.01,1,0.01,0,1) \to 0.536565 < 1$, diffs $\le 1.3\times 10^{-13}$); exact $\mathcal{O}(V_c^2)$ shift $\Delta c_2^{\Xi,\Omega}$ and exact large-$V_c$ isospin identity $c_1^{\rm 3D} = c_1^{\rm 5-sec} = 8.2674\text{ fm}^3$; dense 3,700-point physical HRG scan ($T_{\rm ch} \in [140,175]\text{ MeV} \times V_c \in [10^{-3},10^4]\text{ fm}^3$) in exact 5-sector 2D $(B,S)$ plus full 78-species 3D $(B,S,Q)$ scan across $T_{\rm ch} \in [140,175]\text{ MeV}$; 2026 clash diagnostics and exact 3D+6D full quantum Wigner evaluation reporting **both** 2-body Congleton and 3-body EFT hypertriton variants against verbatim ALICE benchmarks.
4. **Section 4:** 78-species PDG quantum HRG primordial nucleon fraction $f_{\rm res}$ and $F_{\rm res}^d = 1 - f_{\rm res}^2$; exact isentropic PCE solver ($156.5 \to 100\text{ MeV}$); $\Delta(1232)$ Breit–Wigner breakup cross section, thermal $\langle\sigma v\rangle$, optical depth $\mathcal{N}_{\rm eq}$, and ODE integration from melted ($R_d(T_m)=0$) vs SHM ($1.0$) initial conditions; unified Wigner-dressed central Pb–Pb $T_{\rm app}$ and ${}^3_\Lambda\text{H}/\Lambda$ (both 2b and 3b-EFT); and the 3-stage $N_t N_p/N_d^2$ chronology.

### Verbatim stdout of `python3 -W error verify.py`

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
SECTION 3: THEOREM 3A (3-SECTOR TRUNCATION), FULL 78-SPECIES CSM & 2026 CLASH
==============================================================================

[3A.1-Theorem 3A (Three-Sector Truncation: N(1,0), Y(1,-1), K(0,+1) Only)]:
  Exact rational Fourier-torus factorization (deg <= 8) & Abel partial-sum checks: PASSED
  [3-sector non-monotonicity counterexample (n_N, n_Y, n_K) = (1e-3, 10, 1e-3)]:
    V_c = 0.04642 -> R3 = 2.469185  <  V_c = 21.54 -> R3 = 2.994205 (strictly in (1, 3), non-monotonic)

[3A.2-Full 78-Species 5-Sector Canonical (B,S) Analysis (Including Xi(1,-2) & Omega(1,-3))]:
  Exact 5-sector degree-6 rational checks (O(V_c) Xi cancellation & -1/8 xN xY^4 xOm term): PASSED
  [Counterexamples showing 1 < R3 < 3 FAILS for arbitrary positive (n_N,n_Y,n_K,n_Xi,n_Om)]:
    V_c*(n_N,n_Y,n_K,n_Xi,n_Om) = (0.01,1,0.01,1,0) -> R3 = 4.252429 (> 3; Fourier-Bessel diff 1.3e-13)
      (Pure (Y,Xi) limit x_N=x_K=x_Om=0, x_Y=x_Xi=0.01 -> R3 = 8.999496 -> 9 as x -> 0+)
    V_c*(n_N,n_Y,n_K,n_Xi,n_Om) = (0.01,1,0.01,0,1) -> R3 = 0.536565 (< 1; Fourier-Bessel diff 7.3e-14)
  Physical 78-species HRG densities at T_ch = 156.5 MeV (fm^-3):
    n_N = 0.01685, n_Y = 0.00773, n_K = 0.04116, n_Xi = 0.001510 (0.1953 n_Y), n_Om = 0.0001240 (0.01604 n_Y)
  Small-V_c asymptote (V_c = 1e-4 fm^3): R3_3sec = 2.99997640, R3_5sec = 2.99997640 (analytic O(V_c) = 2.99997640)
    Exact O(V_c^2) multi-strange shift: Delta_c2(analytic) = 9.232531e-04, numerical = 9.232171e-04 fm^-6
  Large-V_c 1/V_c coeff (T_ch=156.5 MeV): 3-sec = 6.7705, full 5-sec = 8.2674, full 3D(B,S,Q) = 8.2674 fm^3 (exact isospin match!)
  Bessel vs 2D-Fourier cross-check on 5-sector HRG (V_c = 10, 25, 100 fm^3): max diff = 1.10e-13

  [Full 78-Species Numerical Scan: 37 temps T_ch in [140, 175] MeV x 100 V_c in [1e-3, 1e4] fm^3 (3700 pts)]:
    Global min R3_5sec = 1.000389 (at T=175.0 MeV, V_c=10000 fm^3; strictly > 1)
    Global max R3_5sec = 2.9998788 (at T=140.0 MeV, V_c=0.001 fm^3; strictly < 3)
    Monotonically decreasing in V_c for ALL T in [140, 175] MeV: True
    Xi+Omega shift (R3_5sec - R3_3sec) strictly > 0 everywhere (min = +2.54e-10):
      Max abs shift = +0.02608 at T=145.0 MeV, V_c=46.42 fm^3 (1.27536 -> 1.30145)
      Max rel shift = +2.11% at T=143.0 MeV, V_c=64.28 fm^3

  Physical HRG canonical ratios at T_ch = 156.5 MeV (3-sector vs full 5-sector vs full 3D BSQ):
  System       V_c(fm^3)  S3_3sec   S3_5sec  (Xi+Om)   S3_3D(BSQ)  (NtNp/Nd2)_3D  (d/p)_3D  (3LH/L)_3D
  Small-Vc         0.5    2.88686   2.88706  +0.00021    2.37543       0.62329   0.00358     0.00002
  Very-sm          5.0    2.18455   2.19337  +0.00882    2.02509       0.62396   0.04011     0.00203
  pp MB           17.7    1.46567   1.48893  +0.02325    1.48185       0.62873   0.17103     0.02725
  Iso 40-80       77.2    1.09525   1.11283  +0.01758    1.11429       0.75449   0.63081     0.33454
  pp HM           79.2    1.09270   1.10996  +0.01726    1.11137       0.75858   0.63901     0.34426
  Iso 0-10       710.0    1.00964   1.01177  +0.00212    1.01179       0.96859   0.95722     0.89795
  PbPb 0-10     4539.6    1.00149   1.00182  +0.00033    1.00182       0.99510   0.99330     0.98360

  Full 78-species 3D (B,S,Q) scan across T_ch in [140, 175] MeV (exact V_c -> 0+ limit & finite V_c):
  T_ch(MeV)  R3_3D(0+)   V_c=0.5   V_c=5.0  V_c=17.7  V_c=79.2  V_c=500.0  Monotone?
    140.0     2.46087   2.43924   2.24780   1.81475   1.22076    1.03493     True
    150.0     2.43462   2.40121   2.11978   1.60313   1.14553    1.02232     True
    156.5     2.41888   2.37543   2.02509   1.48185   1.11137    1.01683     True
    165.0     2.40010   2.34006   1.89049   1.35235   1.07815    1.01177     True
    175.0     2.38061   2.29511   1.72396   1.24257   1.05170    1.00785     True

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

  (ii) Andronic et al. 2610.01289 exact Muller spatial factor S_i^Muller(V_{dy=1}) vs full 5-sector CSM double-counting:
       System       V(fm^3)  R_V(fm)  S_d^Muller  S_3LH^Muller  (3LH/L)_GC*S_Muller  (3LH/L)_CSM5*S_Muller
       pp MB          17.7    1.62      0.1888        0.0086             3.59e-08               1.19e-09
       pp HM          79.2    2.66      0.3489        0.0396             1.66e-07               5.88e-08
       PbPb 30-50%  1067.4    6.34      0.6525        0.2175             9.13e-07               8.51e-07
       PbPb 0-10%   4539.6   10.27      0.7764        0.3818             1.60e-06               1.58e-06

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
  Exact point-like PCE ratio (3LH/L)_PCE/SHM at T_kf = 100 MeV (2*mu_N + mu_Lam): 1.198
  Unified Wigner-dressed Pb-Pb 0-10% (R_inv = 5.12 fm, T = 100 MeV):
    d/p         : 1.267 * 0.7987 = 1.0122 x SHM  => T_app = 157.0 MeV (ALICE T_nuclei = 159 +/- 5 MeV, T_ch = 156.5 MeV)
    3He/p       : 1.370 * 0.6849 = 0.9387 x SHM
    3LH/L (2b)  : 1.198 * 0.4095 = 0.4907 x SHM (factor 2.04x below SHM)
    3LH/L (EFT) : 1.198 * 0.4323 = 0.5181 x SHM (factor 1.93x below SHM)
  HM pp hadronic window (Delta_tau = 1.95 fm/c): N_eq(pp HM) = 1.18 (O(1), finite-size Wigner dominates)

[4D-Exact 3-Stage N_t*N_p/N_d^2 Chronology Diagnostic]:
  Stage 1 (SHM at T_ch = 156.5 MeV, f_free = 0.355): N_t*N_p/N_d^2 = 0.907 (STAR Thermal-FIST: 0.862-0.895, chi2/NDF = 374.3/4)
  Stage 2 (PCE at T_kf = 100.0 MeV, pre-Delta decay, f_free = 0.482): N_t*N_p/N_d^2 = 0.658 (still excluded)
  Stage 3 (post-Delta-decay final formation, f_free -> 1, locked to F_res^d = 87.4%):
           Uniform box asymptote = 0.317; 2D boost-invariant cylinder = 0.422 (exact 2/(3*sqrt(3)) = 0.3849)

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 31.42 s
==============================================================================
```

## Sources

1. A. Andronic et al., Nature 561, 321 (2018), [arXiv:1710.09425](https://arxiv.org/abs/1710.09425).
2. A. Andronic et al. (2026), *Statistical hadronization: successes and some open issues*, [arXiv:2604.07564](https://arxiv.org/abs/2604.07564).
3. A. Andronic, P. Braun-Munzinger, H. Brunßen, J. Stachel (2026), *Hadronization into Nuclei: Does Size Matter?*, [arXiv:2610.01289](https://arxiv.org/abs/2610.01289).
4. ALICE (2026), *Wave-Function Femtometry: Hypertriton - The Ultimate Halo Nucleus*, [arXiv:2604.07949](https://arxiv.org/abs/2604.07949).
5. STAR (2026), *Probing (Hyper)Nuclei Wave Functions and Production Mechanisms in $\sqrt{s_{\rm NN}}=200$ GeV Isobar Collisions at RHIC*, [arXiv:2607.28113](https://arxiv.org/abs/2607.28113).
6. ALICE, Nature 648, 306 (2025), *Observation of deuteron and antideuteron formation from resonance-decay nucleons*, [arXiv:2504.02393](https://arxiv.org/abs/2504.02393).
7. Z. Tang et al. (2026), *Melting of Deuteron and Antideuteron in Hot Hadronic Matter*, [arXiv:2612.37108](https://arxiv.org/abs/2612.37108).
8. T. Cohen, M. Pradeep, PRC 111, 054917 (2025), [arXiv:2410.05569](https://arxiv.org/abs/2410.05569).
9. E. Braaten, K. Ingles, J. Pickett, PRL 134, 252301 (2025), [arXiv:2408.03935](https://arxiv.org/abs/2408.03935).
10. M. Mahlein et al. (2025), [arXiv:2504.02491](https://arxiv.org/abs/2504.02491).
11. ALICE, PLB 871, 139921 (2025), [arXiv:2505.01061](https://arxiv.org/abs/2505.01061).
12. F. Hildenbrand, H.-W. Hammer, PRC 100, 034002 (2019), [arXiv:1904.05818](https://arxiv.org/abs/1904.05818).
13. ALICE (2026), [arXiv:2602.22880](https://arxiv.org/abs/2602.22880).
14. F. Bellini et al., PRC 103, 014907 (2021), [arXiv:2007.01750](https://arxiv.org/abs/2007.01750).
15. K.-J. Sun, C. M. Ko, B. Dönigus, PLB 792, 132 (2019), [arXiv:1812.05175](https://arxiv.org/abs/1812.05175).
16. V. Vovchenko, B. Dönigus, H. Stoecker, PLB 785, 171 (2018), [arXiv:1808.05245](https://arxiv.org/abs/1808.05245).
17. D. Oliinychenko et al., PRC 99, 044907 (2019), [arXiv:1809.03071](https://arxiv.org/abs/1809.03071).
18. ALICE, JHEP 01 (2022) 106, [arXiv:2109.13026](https://arxiv.org/abs/2109.13026).
19. ALICE, EPJC 81, 256 (2021), [arXiv:2005.11120](https://arxiv.org/abs/2005.11120).
20. ALICE, PRL 128, 252003 (2022), [arXiv:2107.10627](https://arxiv.org/abs/2107.10627).
21. ALICE, PLB 860, 139066 (2025), [arXiv:2405.19839](https://arxiv.org/abs/2405.19839).
22. ALICE, PRC 107, 064904 (2023), [arXiv:2211.14015](https://arxiv.org/abs/2211.14015).
23. ALICE, PLB 754, 360 (2016), [arXiv:1506.08453](https://arxiv.org/abs/1506.08453).
24. ALICE, PRC 93, 024917 (2016), [arXiv:1506.08951](https://arxiv.org/abs/1506.08951).
25. ALICE, EPJC 80, 889 (2020), [arXiv:2003.03184](https://arxiv.org/abs/2003.03184).
26. L.-Y. Zhang et al. (2025), [arXiv:2511.10298](https://arxiv.org/abs/2511.10298).

## Comparison with known results

**Prior audit:** GitHub search for `"[PC-197]" in:title` returned only `#11527` (this work) and false positive `#6153` (`Au-197`).

| Open issue | Prior state of the art | This work's contribution |
| :--- | :--- | :--- |
| **Compact-droplet SHM** (`1710.09425`, `2410.05569`, `2604.07564`) | Qualitative overlap (`2410.05569`); multi-state tower unaddressed. | Valid zero-gap $L^2(\mathbb{R}^3)$ bounds ($R_0=1$ fm): $f_{\rm rms}=0.3018$ ($d$), $0.1007$–$0.1180$ ($d$–$\Lambda$), $f_{\rm fact}^{(3)}\le 0.0356$, entangled $f_{\rm ent}^{(3)}\le 0.0741$; $\mathcal{B}_{\rm exact}=0.1981$ ($d$), $\mathcal{B}_{\rm fact}^{(3)}\le 0.0165$; $\Delta E_{\min}=82.63$ MeV; Mehler–Wigner equivalence. |
| **Short-range & Tan limit** (`2604.07564`, `2610.01289`, `2408.03935`) | Claimed coalescence needs $10$ fm force; `2408.03935` gave finite $\gamma_X\to 0$ limit. | Exact orthogonal $3\to 2$ amplitude ($\mathcal{I}(\mathbf{k},\mathbf{0})=0$; oscillatory partial integrals, not $r<2$ fm localization) + Tan-contact $B_2^{\rm halo}\to\frac{3\pi}{8mR^2}C_{\rm mol}$ ($R_{\rm fire}\lesssim 1/(2\gamma_X)$ breakdown). |
| **Canonical SHM $S_3$** (`1808.05245`, `2604.07949`, `2607.28113`) | Checked numerically at $V_c=1,2,3\,dV/dy$. | Analytic $1<\mathcal{R}_3<3$ for **3-sector truncation** ($N,Y,K$; $V_c$-monotonicity disproved generally); $\Xi/\Omega$ counterexamples ($4.2524>3$, $0.5366<1$); **full 78-species HRG** numerically in $(1.0004,2.9999)$ (monotone; 3D $(B,S,Q)\in(1,2.47)$) over $T_{\rm ch}\in[140,175]$ MeV, $V_c\in[10^{-3},10^4]$ fm$^3$ + $0^+,\infty$. |
| **2026 clash** (`2604.07949`, `2607.28113`, `2610.01289`) | ALICE $9.54$ vs STAR $4.69$ fm; STAR $S_3$ blowup; CSM$\times$Müller double-counting. | Diagnoses all 3 artifacts; 3D+6D Wigner matches pp HM $N_t N_p/N_d^2=0.536$ ($0.00\sigma$), Pb–Pb $S_3$ ($0.63\text{–}0.77\sigma$); pp $S_3$: 2b Congleton ($0.131,0.161$; $0.03\text{–}0.40\sigma$) vs 3b EFT ($0.257,0.240$; $2.26\text{–}2.27\sigma$). |
| **Apparent $T_{\rm ch}$ & $N_t N_p/N_d^2$** (`1809.03071`, `2504.02393`, `2612.37108`) | Kinetics, melting, $F_{\rm res}^d=88.9\%$, $N_t N_p/N_d^2$ separate. | HRG+PCE+melted-IC ODE+Wigner gives $F_{\rm res}^d=87.37\%$ ($0.24\sigma$), $\mathcal{N}_{\rm eq}=3.93$, $T_{\rm app}=157.0$ MeV, ${}^3_\Lambda\text{H}/\Lambda=0.491\text{–}0.518\times$SHM, 3-stage $N_t N_p/N_d^2$ ($0.907\to 0.658\to 0.412\text{–}0.536$). |
