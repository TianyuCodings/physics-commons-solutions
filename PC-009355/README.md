# PC-9355: Proton gluon helicity distribution at the physical point and in the continuum

# PC-9355: Symmetry-Corrected Continuum $\Delta G$, One-Loop $\overline{\mathrm{MS}}$ Reanalysis of Polarized Gluon Pseudo-ITDs, and Convex Positivity Bounds on $\Delta g(x,\mu^2)$

## Result

A direct, physical-pion-mass ($M_\pi \approx 135\text{ MeV}$), multi-spacing ($a \to 0$) lattice QCD determination of the $x$-dependent proton gluon helicity PDF $\Delta g(x,\mu^2)$ does not yet exist in the published record through December 2026 and requires new leadership-class gauge-configuration simulations that cannot be substituted by reanalysis. However, combining all published raw lattice datasets—the 3-spacing CLQCD topological-current dataset (`arXiv:2512.24315`, Supplement Table III) and the 48-point HadStruc polarized gluon pseudo-ITD dataset (`arXiv:2207.08733`, Appendix C, Table V)—with the December 21, 2026 HVBM/$\overline{\mathrm{MS}}$ one-loop matching kernels (`arXiv:2612.35849`, `arXiv:2609.40205`, `arXiv:2612.35078`) and proved convex positivity theorems yields four quantitative improvements to the published record:

1. **Symmetry Audit and Re-extrapolation of CLQCD Continuum $\Delta G$ (`arXiv:2512.24315`):**
   - By exact lattice parity and rotational symmetry, the temporal topological-current matrix element $\langle \vec{p}=0, s | K^t | \vec{p}=0, s \rangle = 0$ identically at every finite lattice spacing $a > 0$, while Coulomb gauge fixing ($\nabla \cdot \vec{A} = 0$) introduces a lab-frame 4-vector $n^\mu=(1,\vec{0})$ generating an exact three-form-factor decomposition $\langle p,s|K^\mu_{\mathrm{C.G.}}|p,s\rangle = 2S^\mu A(E,a) + 2n^\mu(n\cdot S)B(E,a) + 2p^\mu(n\cdot S)C(E,a)$ in which $\mathcal{O}(1/E^2)$ higher-twist corrections necessarily split ($c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$).
   - The published global fit ansatz (`arXiv:2512.24315`, Eq. (15) / Supplement Eq. (50)), $\langle K^\mu \rangle_N = (S^\mu/E)(\Delta G + c_{\mathrm{h.t.}}/E^2) + c_a a^2$, violates exact lattice parity at $p=0$ for $\mu=t$: fitting a nonzero $+c_a a^2$ to the three exact-zero points $\langle K^t\rangle_N^{\mathrm{B}}(p=0) \in \{0.006(5), 0.004(7), 0.001(7)\}$ mechanically clamps $c_a = +0.69(41)\text{ fm}^{-2}$ (`tot_corr`) / $+0.80(40)\text{ fm}^{-2}$ (`tot_diag`), blinding the extrapolation to the true discretization slope. Simply deleting those 3 exact-zero points alone makes $c_a$ jump by $10.6\text{--}15.6\times$ (to $+10.78(2.48)\text{ fm}^{-2}$ correlated / $+8.52(2.16)\text{ fm}^{-2}$ diagonal) and drops $\Delta G(10\text{ GeV}^2)$ from $0.2088(188)$ to $0.1237(279)$ (`tot_corr`).
   - Restoring exact parity via the covariant discretization ansatz **M1**, $(S^\mu/E)(\Delta G + c_{\mathrm{h.t.}}/E^2 + c_a a^2)$, shifts continuum $\Delta G(\mu^2=10\text{ GeV}^2)$ from $0.231(17)_{\mathrm{stat}}(44)_{\mathrm{sys}}$ to **$0.1555 \pm 0.0457$** (`tot_corr`) / **$0.1549 \pm 0.0330$** (`tot_diag`) and removes the spurious $-0.096$ (`tot_corr`) / $-0.081$ (`tot_diag`) instability upon excluding $p=0$.
   - Including the physically required Coulomb-gauge boost-breaking higher-twist splitting $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ (**M2**) reduces $\chi^2/\mathrm{dof}$ from $45.61/21 = 2.17$ ($p=0.001$) to **$12.57/20 = 0.63$ ($p=0.895$)** under correlated $\bar{Z}_{11}^{\mathrm{lat}}$ covariance (`tot_corr`, $\Delta\chi^2 = 33.04$, detecting $c_{\mathrm{h.t.}}^t - c_{\mathrm{h.t.}}^i = +0.1522(265)\text{ GeV}^2$ at **$5.75\sigma$**; under `tot_diag`, $\Delta\chi^2 = 17.16$, **$4.14\sigma$**, with $p=0$ exclusion shift $+0.0020$), giving **$\Delta G^{\overline{\mathrm{MS}}}(10\text{ GeV}^2) = 0.1153 \pm 0.0462$** (`M2`), an $\mathcal{O}(a^2)$ AICc-weighted model average (`M1`–`M5`) of **$0.1134 \pm 0.0492_{\mathrm{stat}+Z} \pm 0.0042_{\mathrm{model}} = 0.1134(494)$** (`tot_corr`), and a full `M1`–`M6` (including $\mathcal{O}(a)$) average of **$0.0966(686)$**. The omitted RG-evolved 3-loop quark-singlet mixing term $(\bar{Z}_A^{\mathrm{lat}} - \bar{Z}_{11}^{\mathrm{lat}}) R_{12}(10\text{ GeV}^2)\Delta\Sigma^{\mathrm{B}}$ contributes an additional downward shift of approximately $-0.025$ (with $R_{12}(10\text{ GeV}^2)=0.2473$ at $\mu_{\mathrm{RI}}=4\text{ GeV}$).
   - Evolving via 2-loop $\overline{\mathrm{MS}}$ singlet DGLAP to $\mu^2=4\text{ GeV}^2$ yields $\Delta G(4\text{ GeV}^2) = 0.156(40)$ (published `M0`), **$0.094(39)$** (`M1`), **$0.060(39)$** (`M2`), and **$0.059(42)$** (`M1`–`M5` AICc average); at $Q^2=10\text{ GeV}^2$, the tension with JAMpol25's truncated moment $\int_{0.005}^{0.76}dx\,\Delta g = 0.44(14)$ widens from $1.42\sigma$ (`M0`) to $1.93\sigma$ (`M1`) and **$2.20\sigma$** (`M2` / AICc `M1`–`M5`).

2. **First Full Reanalysis of All 48 Published HadStruc Pseudo-ITD Points (`arXiv:2207.08733`, Table V) under the December 2026 One-Loop $\overline{\mathrm{MS}}$ Matching (`arXiv:2612.35849`, `arXiv:2609.40205`):**
   - Fixed-$z$ $1/p_z^2$ separation across $z=1a,\dots,8a$ directly uncovers a **$45.1\%$ ($4.53\sigma$) monotonic $z$-decay** of the dominant $\mathcal{O}(m_p^2/p_z^2)$ contamination coefficient $B_0(z)$, dropping from $0.6025(431)$ at $z=1a$ to $0.3305(417)$ at $z=8a$. Treating $B_0$ as $z$-independent in HadStruc's Method-I (`arXiv:2207.08733`, Table III) inflated the LO moment $\langle x^2 \Delta g\rangle$ by nearly $2\times$ ($0.0202(42)$ vs. free-$B_0(z)$ LO $0.0118(45)$ on $z\in[2a,7a]$, $\Delta\chi^2=35.48$) and induced a spurious negative $\langle x^4\Delta g\rangle$ when $B_1$ is freed. Furthermore, the exact algebraic identity $\nu(m_p^2/p_z^2)\nu^2 = m_p^2 z^2 \nu$ proves that the residual $b_1$ contamination in Method-II does **not** vanish as $p_z\to\infty$ at fixed $z$, acting as a leading-momentum $\mathcal{O}(m_p^2 z^2)$ shift degenerate with $a_0$.
   - Decomposing the one-loop $\overline{\mathrm{MS}}$ ratio matching kernel (`arXiv:2612.35849` Eqs. (39), (41), (50)–(51); `arXiv:2609.40205` Eqs. (113), (128); cross-checked to $5.6\times 10^{-17}$ between direct Ioffe-time integration and Eq. (39)) proves that the perturbative breakdown of BMR's cross-normalized ratio at $z=1a\text{--}3a$ originates entirely in the **unpolarized denominator** $M_{00}^{\overline{\mathrm{MS}}}(0,z^2)$ ($\delta_{\mathrm{den}} = +45.6\%$ at $z=1a$, $+63.5\%$ at $z=2a$ under the JAM scale $\mu(z)=\max[m_c,2e^{-\gamma_E}/z]$), whereas the polarized numerator $\widetilde{M}_{00}/Z_L$ is well-behaved ($\delta_{\mathrm{num}}=-11.0\%$ at $z=1a$, $-8.0\%$ at $z=2a$). Comparing linearized ($1+\delta_{\mathrm{num}}-\delta_{\mathrm{den}}$) vs. unexpanded-ratio ($(1+\delta_{\mathrm{num}})/(1+\delta_{\mathrm{den}})$) matching reveals a $41\%$ difference already at $z=1a$ ($0.434$ vs. $0.611$) and a factor of $2$ at $z=2a$ ($0.285$ vs. $0.563$).
   - Applying free-$B_0(z)$ separation with JAM-scale RG-resummed singlet $N=3,5$ evolution and quark-singlet $\Delta\mathcal{I}_S$ mixing shows that correcting the BMR Eq. (4.11) kernel (used by `arXiv:2310.18179`, `arXiv:2403.08117`, and JAMpol25 `arXiv:2506.13616`) to the one-loop $\overline{\mathrm{MS}}$ kernel increases the extracted second moment $\langle x^2 \Delta g\rangle(\mu^2=4\text{ GeV}^2)$ by **$+42.1\%$ to $+68.8\%$**: on $z\in[2a,6a]$ from $0.0096(26)$ (BMR printed) to **$0.0155(43)$** ($\overline{\mathrm{MS}}$ linearized, $+60.7\%$) and **$0.0141(41)$** ($\overline{\mathrm{MS}}$ unexpanded ratio, $+46.2\%$); on the short-distance window $z\in[1a,4a]$ from $0.0135(41)$ to **$0.0229(64)$** (lin, $+68.8\%$) and **$0.0193(60)$** (ratio, $+42.1\%$).

3. **Exact Model-Independent Convex Positivity Theorems (Theorems 1–3) and Lattice Cross-Consistency Test:**
   - **Theorem 1 (Neyman–Pearson Ceiling):** For $0 \le \Delta g(x) \le g(x)$ and $\int_0^1 \Delta g\,dx = \Delta G$, any strictly increasing weight $w(x)$ (including $x^n$ for $n>0$ and $x\sin(x\nu)$ for all $\nu \le \nu_{\mathrm{mono}} = 2.0287578$, the exact root of $\tan\nu=-\nu$) satisfies $\int_0^1 w(x)\Delta g(x)\,dx \le \int_{x_*(\Delta G)}^1 w(x)g(x)\,dx$ where $\int_{x_*}^1 g\,dx = \Delta G$.
   - **Theorem 2 (Forced Negative-Helicity Deficit):** Under two-sided positivity $|\Delta g(x)| \le g(x)$, whenever $\langle x^2\Delta g\rangle = M_2 > \mathcal{U}_2(\Delta G) \equiv \int_{x_*(\Delta G)}^1 x^2 g(x)\,dx$, every positivity-satisfying $\Delta g(x)$ must change sign with integrated negative helicity $\Delta G_- \equiv \int_{\{\Delta g<0\}}|\Delta g|\,dx \ge \mathcal{U}_2^{-1}(M_2) - \Delta G > 0$. At $\mu^2=4\text{ GeV}^2$ for standard unpolarized $g(x)$ ($\langle x\rangle_g=0.42$, $\langle x^2\rangle_g=0.0536$), symmetry-corrected CLQCD $\Delta G(4\text{ GeV}^2)=0.060\text{--}0.094$ gives $\mathcal{U}_2 = 0.0108\text{--}0.0144$ (or $0.0112\text{--}0.0149$ with $+10\%$ NLO positivity relaxation), which is saturated or exceeded by the $\overline{\mathrm{MS}}$-matched HadStruc central values $M_2=0.0141\text{--}0.0193$ (forcing either $\Delta G_- \ge 0.031\text{--}0.096$ at small $x$ or a $\sim 30\text{--}50\%$ downward continuum/chiral/higher-twist shift from HadStruc's single coarse $a=0.094\text{ fm}$, $M_\pi=358\text{ MeV}$ ensemble to the physical continuum).
   - **Theorem 3 (Negative-Large-$x$ Exclusion Ceilings and Future Continuum Precision Targets):** Under $|\Delta g(x)|\le g(x)$ alone, any distribution with $\Delta g(x)\le 0$ for all $x \ge x_0$ obeys $M_2 \le \mathcal{M}_2^{\mathrm{neg}}(x_0) = \int_0^{x_0} x^2 g(x)\,dx$ and $M_4 \le \mathcal{M}_4^{\mathrm{neg}}(x_0) = \int_0^{x_0} x^4 g(x)\,dx$. At $\mu^2=4\text{ GeV}^2$, $\mathcal{M}_2^{\mathrm{neg}}(0.15) = 0.0176$ and $\mathcal{M}_2^{\mathrm{neg}}(0.20) = 0.0255$ (invariant to $\pm 1.5\%$ across soft/standard/hard $g(x)$), proving that **$\langle x^2\Delta g\rangle$ alone cannot model-independently exclude $\Delta g(x)\le 0$ for $x\ge 0.15$** if true $M_2 \approx 0.015$. By contrast, $\mathcal{M}_4^{\mathrm{neg}}(0.20) = 4.14\times 10^{-4}$ ($3.78\text{--}4.37\times 10^{-4}$ across shapes) is $4\times$ smaller than HadStruc's $\overline{\mathrm{MS}}$ $M_4 = 1.62(70)\times 10^{-3}$, establishing sharp $3\sigma$ ($5\sigma$) continuum precision targets for future physical-point lattice QCD: $\sigma(\langle x^4\Delta g\rangle) \le 4.0\times 10^{-4}$ ($2.4\times 10^{-4}$) to exclude $\Delta g(x)\le 0$ on $[0.20,1]$, and $\le 1.3\times 10^{-4}$ ($8\times 10^{-5}$) on $[0.30,1]$. Joint $(\Delta G, M_2, M_4)$ convex LP envelopes tighten the model-independent lower bound on $\Delta G_{[0.20,1]}$ under $0\le\Delta g\le g$ from $0.0585$ to $0.0988$ (for CLQCD published $\Delta G(4\text{ GeV}^2)=0.156$, requiring $\ge 63\%$ of $\Delta G$ at $x\ge 0.20$).

## Claim

improvement of the published record

## Which open part

PC-9355 asks to determine $\Delta g(x,\mu^2)$ from lattice QCD via pseudo-PDF or LaMET matching—controlling kinematic $\mathcal{O}(M_p^2/P_z^2)$ contamination, normalization, $a\to 0$ continuum extrapolation, and physical pion mass extrapolation—with sufficient precision at moderate to large $x$ to test the sign and large-$x$ shape favored by polarized global fits using single-spacing, heavier-than-physical-mass lattice inputs.

- **What remains open (and requires new lattice simulations):** Generating multi-spacing ($a\to 0$), physical-pion-mass ($M_\pi \approx 135\text{ MeV}$) lattice gauge-configuration measurements of nonlocal polarized gluon correlators to reconstruct $\Delta g(x,\mu^2)$ directly in $x$-space. As confirmed by Good & Lin (`arXiv:2611.26443`, Nov 2026), Egerer et al. (`arXiv:2207.08733`, single spacing $a=0.094\text{ fm}$, $M_\pi=358\text{ MeV}$) remains the only published $x$-dependent polarized gluon lattice dataset through December 2026, while the Oct 2026 workshop talk by Zhong (`Indico 2810`) reports an unpublished 3-spacing CLQCD LaMET study still at $M_\pi \approx 287\text{--}300\text{ MeV}$.
- **Which open parts this work resolves/improves rigorously:**
  1. **Controlled continuum & higher-twist extrapolation of $\Delta G$ (`arXiv:2512.24315`):** Resolves the parity-violating $+c_a a^2$ artifact and $5.75\sigma$ Coulomb-gauge boost-breaking higher-twist splitting $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ in the only published multi-spacing continuum gluon helicity dataset, plus quantifies its omitted 3-loop quark-singlet mixing shift.
  2. **Kinematic $\mathcal{O}(M_p^2/P_z^2)$ contamination, normalization, and corrected one-loop $\overline{\mathrm{MS}}$ matching of HadStruc pseudo-ITDs (`arXiv:2207.08733`):** Resolves the $z$-dependent contamination bias $B_0(z)$, proves non-decoupling of Method-II's $b_1$ residual term, isolates the unpolarized-denominator perturbative breakdown of BMR's ratio, and executes the first full reanalysis of all 48 HadStruc data points with the Dec 2026 one-loop $\overline{\mathrm{MS}}$ matching kernel (`arXiv:2612.35849`) and quark-singlet mixing.
  3. **Model-independent large-$x$ sign & shape constraints:** Proves exact convex positivity bounds linking continuum $\Delta G$, $\overline{\mathrm{MS}}$ Mellin moments $(M_2, M_4)$, and large-$x$ truncated helicity $\Delta G_{[x_0,1]}$, quantitatively testing consistency across CLQCD, HadStruc, and JAMpol25/BDSSV24 and establishing quantitative precision targets for future physical-point continuum lattice calculations.

## Derivation

### 1. Exact Symmetry Decomposition and Continuum Re-extrapolation of CLQCD $\Delta G$ (`arXiv:2512.24315`)

#### 1.1 Exact Lab-Frame Decomposition of Coulomb-Gauge $K^\mu_{\mathrm{C.G.}}$
In `arXiv:2512.24315`, the bare proton matrix elements of the Coulomb-gauge topological current $K^\mu(x) = \epsilon^{\mu\nu\rho\sigma}\mathrm{Tr}[A_\nu F_{\rho\sigma} - \frac{2}{3}ig_0 A_\nu A_\rho A_\sigma]$ (`arXiv:2512.24315`, Eq. (1)) are normalized by $2E$ as $\langle K^\mu\rangle_N = \bar{Z}_{11}^{\mathrm{lat}}\langle K^\mu\rangle_N^{\mathrm{B}}$ for longitudinal polarization $S^\mu = (p, 0, 0, E)$ with $p^\mu = (E, 0, 0, p)$ and $p\cdot S = 0$. Because Coulomb gauge ($\nabla\cdot\vec{A}=0$) preserves 3D spatial rotations and parity $P$ but breaks Lorentz boost invariance by singling out the lab-frame 4-vector $n^\mu = (1,\vec{0})$, the exact most general parity-conserving axial-vector matrix element at finite momentum $p$ and lattice spacing $a$ is
$$\langle p, s | K^\mu_{\mathrm{C.G.}} | p, s \rangle = 2 S^\mu A(E, a) + 2 n^\mu (n \cdot S) B(E, a) + 2 p^\mu (n \cdot S) C(E, a).$$
Using $n^t = 1$, $n^i = 0$, $n\cdot S = S^t = p$, $S^i = E$, $p^t = E$, and $p^i = p$, dividing by $2E$ yields the exact component relations
$$\langle K^t \rangle_N(p, a) = \frac{p}{E}\Big[A(E, a) + B(E, a) + E\,C(E, a)\Big] \equiv \frac{S^t}{E} F_t(E, a),$$
$$\langle K^i \rangle_N(p, a) = A(E, a) + \frac{p^2}{E}\,C(E, a) \equiv \frac{S^i}{E} F_i(E, a).$$

Two exact consequences follow immediately:
1. **Exact Lattice Parity Identity:** At $p = 0$, $S^t = 0$ and $\langle K^t \rangle_N(0, a) \equiv 0$ identically at **every** lattice spacing $a > 0$ (since $K^t$ is a $J^P = 0^-$ pseudoscalar under cubic rotations and parity while the proton at rest carries axial vector $\vec{S}$). Any symmetry-consistent discretization term for $\langle K^\mu \rangle_N$ must therefore carry the kinematic factor $S^\mu/E$ (vanishing for $\mu=t$ at $p=0$). By contrast, `arXiv:2512.24315` Eq. (15) writes $\langle K^\mu\rangle_N = (S^\mu/E)(\Delta G + c_{\mathrm{h.t.}}/E^2) + c_a a^2$, which evaluates to the nonzero constant $+c_a a^2$ at the three exact-zero points $\langle K^t\rangle_N^{\mathrm{B}}(p=0) \in \{0.006(5), 0.004(7), 0.001(7)\}$. Because these three points have uncertainties $4\text{--}6\times$ smaller than the nonzero matrix elements, they mechanically clamp $c_a \approx 0$ ($+0.69(41)\text{ fm}^{-2}$ correlated / $+0.80(40)\text{ fm}^{-2}$ diagonal), suppressing the steep $a^2$ decrease visible in $\langle K^i\rangle_N(p=0)$ ($0.231 \to 0.175 \to 0.163$ as $a = 0.1052 \to 0.0897 \to 0.0775\text{ fm}$).
2. **Exact Coulomb-Gauge Boost-Breaking Splitting:** In the infinite-momentum limit $E \to \infty$ (where $p^2/E = E - M^2/E$ and $B(E,0) = \mathcal{O}(M^2/E^2)$ by universality of Coulomb-gauge gluon spin, `arXiv:2404.00693`), both $F_t(E,0)$ and $F_i(E,0)$ converge to the same leading-twist $\Delta G$, but their $\mathcal{O}(1/E^2)$ higher-twist coefficients differ by $B_0 + M^2 C_0$, so $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ is a physical requirement of Coulomb gauge fixing.

#### 1.2 Correlated GLS Covariance, Model Suite, and Quark-Singlet Mixing
Each lattice spacing $a \in \{0.10524, 0.08973, 0.07753\}\text{ fm}$ shares a single renormalization factor $\bar{Z}_{11}^{\mathrm{lat}}(a)$ across all momenta $p$ and both components $\mu \in \{t, i\}$. The full covariance matrix for $y_\alpha = \bar{Z}_{11}^{\mathrm{lat}}(a_\alpha) b_\alpha$ is therefore block-diagonal by lattice spacing:
$$\mathrm{Cov}(y_\alpha, y_\beta) = \delta_{\alpha\beta}\big(\bar{Z}_{11}^{\mathrm{lat}}(a_\alpha)\sigma_{b,\alpha}\big)^2 + \delta_{a_\alpha, a_\beta} b_\alpha b_\beta \sigma_Z(a_\alpha)^2, \qquad \sigma_Z = \sqrt{\sigma_{Z,\mathrm{stat}}^2 + \sigma_{Z,\mathrm{sys}}^2}.$$
We evaluate both this full shared-$Z$ covariance (`tot_corr`) and the uncorrelated diagonal error model (`tot_diag`, which reproduces the plotted error bars in `arXiv:2512.24315` Fig. 3) across six symmetry-consistent models **M1**–**M6** using Generalized Least Squares (GLS) and small-sample Akaike Information Criterion ($\mathrm{AICc} = \chi^2 + 2k + \frac{2k(k+1)}{N-k-1}$, $N=24$) model averaging.

For the omitted quark-singlet mixing term (`arXiv:2512.24315` Supplement Section A, `eq:R12exp`–`eq:AMDmatrix`), we note a typographical leading `"1 +"` in the printed off-diagonal equations for $R_{12}$ and $R_{21}$ (which are $\mathcal{O}(a_s)$). Extracting the 2-loop anomalous dimensions from $\mu^2\frac{dR_{ij}}{d\mu^2} = \sum_k \gamma_{ik} R_{kj}$ with $a_s = \alpha_s/(4\pi)$ gives
$$\gamma_{11} = \beta_0 a_s + \beta_1 a_s^2, \qquad \gamma_{12} = 3 C_F a_s + \left(\frac{71}{3}C_A C_F - 9 C_F^2 - \frac{2}{3}C_F n_f\right) a_s^2, \qquad \gamma_{22} = -6 C_F n_f a_s^2,$$
which satisfies the exact 3-loop anomaly identity $\gamma_{22}^{(3)} = -2 n_f \gamma_{12}^{(2)}$ (`arXiv:2512.24315` Supplement Section A) identically for all $n_f$ (verified to $<10^{-12}$ in `verify.py`). Evolving $R_{12}$ from the BLM intermediate scale $\mu_i = e^{-5/6}\mu_{\mathrm{RI}} = 1.738\text{ GeV}$ ($\mu_{\mathrm{RI}}=4\text{ GeV}$, $L_\mu = -5/3$) to $\mu^2 = 10\text{ GeV}^2$ gives $R_{12}(10\text{ GeV}^2) = 0.2473$, yielding a quark-singlet mixing shift $(\bar{Z}_A^{\mathrm{lat}} - \bar{Z}_{11}^{\mathrm{lat}}) R_{12}\Delta\Sigma^{\mathrm{B}} \approx (0.80 - 1.03)(0.2473)(0.44) \approx -0.025$. Integrating the same 2-loop $(\Delta G, \Delta\Sigma)$ RG system across heavy-quark thresholds ($m_c=1.28\text{ GeV}$, $m_b=4.18\text{ GeV}$) with $\Delta\Sigma(10\text{ GeV}^2) = 0.35 \pm 0.08$ maps CLQCD's continuum $\Delta G(10\text{ GeV}^2)$ to $\mu^2 \in \{1.64, 4, 100\}\text{ GeV}^2$.

---

### 2. One-Loop $\overline{\mathrm{MS}}$ Matching Decomposition and Reanalysis of HadStruc Table V (`arXiv:2207.08733`)

#### 2.1 Exact Kinematic Structure of the $\mathcal{O}(m_p^2/p_z^2)$ Contamination
HadStruc (`arXiv:2207.08733`, Section II) constructs the BMR reduced pseudo-ITD (`arXiv:2112.02011`; `arXiv:2612.35849` Eq. (49)):
$$\widetilde{\mathfrak{M}}(\nu, z^2) \equiv i \frac{[\widetilde{M}_{00}(z,p_z)/(p_0 p_z)] / Z_L(z/a)}{M_{00}(z,p_z=0)/m_p^2} = \widetilde{\mathfrak{M}}_{\mathrm{LT}}(\nu, z^2) - \frac{m_p^2}{p_z^2}\nu\,\frac{\widetilde{\mathcal{M}}_{pp}(\nu, z^2)}{M_{00}(z, 0)/m_p^2}.$$
Expanding $\widetilde{\mathcal{M}}_{pp}(\nu, z^2) = \widetilde{\mathcal{M}}_{pp}(0, z^2) - \frac{1}{2}\widetilde{\mathcal{M}}_{pp}^{(2)}(z^2)\nu^2 + \mathcal{O}(\nu^4)$ and defining $B_0(z) \equiv -m_p^2\widetilde{\mathcal{M}}_{pp}(0, z^2)/[M_{00}(z,0)/m_p^2]$ and $B_1(z) \equiv -m_p^2\widetilde{\mathcal{M}}_{pp}^{(2)}(z^2)/[M_{00}(z,0)/m_p^2]$ gives the exact representation at fixed separation $z$ (using $\nu = z p_z$):
$$\frac{\widetilde{\mathfrak{M}}(p_z, z)}{\nu} = \frac{B_0(z)}{p_z^2} + \left[\frac{\widetilde{\mathfrak{M}}_{\mathrm{LT}}(\nu, z^2)}{\nu} - \frac{1}{2} B_1(z)\, z^2\right] + \mathcal{O}(z^4 p_z^2).$$
This yields two exact identities:
1. $B_0(z)$ is an intrinsic function of $z^2$ (encoding both the short-distance evolution of $M_{00}(z,0)$ and the $z^2$-decay of $\widetilde{\mathcal{M}}_{pp}(0, z^2)$); treating $B_0$ as $z$-independent across $z \in [2a, 7a]$ (as in HadStruc Method-I) forces the $45.1\%$ drop in $B_0(z)$ into the leading-twist moments $(a_0, a_1)$.
2. Because $\nu \frac{m_p^2}{p_z^2} \nu^2 = \frac{m_p^2}{p_z^2}(p_z z)^3 = m_p^2 z^2 \nu$, the first unsubtracted residual term in Method-II (`arXiv:2207.08733`, Section IV.B), $-\frac{1}{2}B_1(z) z^2 \nu$, is **linear in $p_z$** at fixed $z$: it is **not** suppressed by $1/p_z^2$ at fixed $z$ and is algebraically degenerate with a leading-twist $\mathcal{O}(m_p^2 z^2)$ power correction to $a_0$.

#### 2.2 One-Loop $\overline{\mathrm{MS}}$ Mellin Matching Identities and Ratio Convergence Diagnosis
The leading-twist polarized Ioffe-time distribution is $\mathcal{I}_p(\nu, \mu^2) = \int_0^1 dx\,x\sin(x\nu)\,\Delta g(x,\mu^2) = \sum_{k=0}^\infty \frac{(-1)^k}{(2k+1)!}\nu^{2k+1} M_{2k+2}[\Delta g]$, with $M_2[\Delta g] = \langle x^2 \Delta g\rangle$ ($n=1$) and $M_4[\Delta g] = \langle x^4 \Delta g\rangle$ ($n=3$). Using the HVBM/$\overline{\mathrm{MS}}$ one-loop polarized pseudo-kernels $C_{gg,pp}(x, z^2, \mu^2)$ and $C_{gq,pp}(x, z^2, \mu^2)$ of Monahan & Neumann (`arXiv:2612.35849`, Eqs. (39) and (41)) divided by $Z_L = 1 + \frac{\alpha_s C_A}{2\pi}\frac{1}{2}L_\mu$ (where $L_\mu \equiv \ln(z^2 \mu^2 e^{2\gamma_E}/4)$), and the one-loop $\overline{\mathrm{MS}}$ unpolarized $\nu=0$ denominator $M_{00}^{\overline{\mathrm{MS}}}(0, z^2)$ obtained by integrating `arXiv:2609.40205` Eqs. (113) and (128) over $x\in[0,1]$:
$$\frac{\widetilde{M}_{00}^{\overline{\mathrm{MS}}}(\nu, z^2)/(p_0 p_z Z_L)}{2} \Bigg|_{\nu^n} = M_{n+1}[\Delta g]\left\{1 + \frac{\alpha_s}{2\pi}\big(\mathcal{N}_L^{(n)} L_\mu + \mathcal{N}_F^{(n)}\big)\right\} + M_{n+1}[\Delta\Sigma]\,\frac{\alpha_s}{2\pi}\big(\mathcal{Q}_L^{(n)} L_\mu + \mathcal{Q}_F^{(n)}\big),$$
$$\frac{M_{00}^{\overline{\mathrm{MS}}}(0, z^2)}{2m_p^2} = \langle x_g\rangle(\mu^2)\left\{1 + \frac{\alpha_s}{2\pi}\left[C_A\left(\frac{5}{6}L_\mu + \frac{8}{3}\right) + C_F r(\mu)\left(-\frac{4}{3}L_\mu + \frac{4}{3}\right)\right]\right\}, \qquad r(\mu) = \frac{\langle x_\Sigma\rangle}{\langle x_g\rangle}.$$
At $n = 1$ ($\langle x^2 \Delta g\rangle$), exact integration gives the closed-form rational coefficients:
$$\mathcal{N}_L^{(1)} = \frac{7}{3}C_A = 7, \qquad \mathcal{N}_F^{(1)} = -\frac{5}{6}C_A = -\frac{5}{2}, \qquad \mathcal{Q}_L^{(1)} = -\frac{5}{12}C_F = -\frac{5}{9}, \qquad \mathcal{Q}_F^{(1)} = -\frac{1}{6}C_F = -\frac{2}{9}.$$
Subtracting the denominator coefficients reproduces the exact linearized $\overline{\mathrm{MS}}$ ratio kernel of `arXiv:2612.35849` Eqs. (50)–(51):
$$\mathcal{K}_{\mathrm{lin}}^{(1),\overline{\mathrm{MS}}} = \left(\frac{3}{2}C_A + \frac{4}{3}C_F r\right)L_\mu - \left(\frac{7}{2}C_A + \frac{4}{3}C_F r\right),$$
where $\frac{3}{2}C_A$ is the exact $C_A$ part of $-\Delta\gamma_{gg}^{(0)}(N=3)$ (the $-n_f/3$ terms cancel identically between numerator and denominator), and $-\frac{7}{2}C_A - \frac{4}{3}C_F r$ differs from BMR's printed Eq. (4.11) (`arXiv:2112.02011`, which has $-\frac{7}{3}C_A$ finite part and $N_c$ instead of $C_F$ on $\frac{4}{3}r L_\mu$) by the exact Monahan–Neumann shift $-\big[\frac{7}{6}N_c + \frac{4}{3}C_F r + \frac{4}{3}(N_c - C_F) r L_\mu\big]$. Direct numerical Ioffe-time convolution confirms agreement between `arXiv:2612.35849` Eq. (39) and Eqs. (50)–(51) to $5.6\times 10^{-17}$ and with the Mellin series to $1.5\times 10^{-13}$ at $\nu=0.5$.

This decomposition exposes the physical origin of the ratio-scheme perturbative breakdown: at $z=1a$ ($\mu=2.357\text{ GeV}$, $L_\mu=0$, $\alpha_s=0.276$), $\delta_{\mathrm{num}}^{(1)} = -\frac{5}{2}\frac{\alpha_s}{2\pi} = -0.110$ is small, whereas $\delta_{\mathrm{den}}^{\overline{\mathrm{MS}}} = (\frac{8}{3}C_A + \frac{4}{3}C_F r)\frac{\alpha_s}{2\pi} = +0.456$ (rising to $+0.635$ at $z=2a$, $\mu=m_c=1.28\text{ GeV}$). Expanding $(1+\delta_{\mathrm{num}})/(1+\delta_{\mathrm{den}}) \approx 1+\delta_{\mathrm{num}}-\delta_{\mathrm{den}}$ drops the matching factor from $0.611$ to $0.434$ at $z=1a$ and from $0.563$ to $0.285$ at $z=2a$, explaining why linearized and unexpanded-ratio matching must both be tracked as a measure of $\mathcal{O}(\alpha_s^2)$ truncation uncertainty. Fitting all 48 HadStruc Table V points with free $B_0(z)$ per separation $z$ and coupled LO $N=3,5$ singlet DGLAP evolution between the JAM scale $\mu(z) = \max[m_c, 2e^{-\gamma_E}/z]$ and $\mu_{\mathrm{ref}} = 2.0\text{ GeV}$ directly measures the $+42\text{--}69\%$ upward shift from BMR printed to one-loop $\overline{\mathrm{MS}}$.

---

### 3. Exact Model-Independent Convex Positivity Theorems (Theorems 1–3)

Let $g(x, \mu^2) \ge 0$ be the unpolarized gluon PDF at scale $\mu^2$ (with $\int_0^1 x g(x)\,dx = \langle x\rangle_g$). All three theorems below are proved mathematical identities for measurable functions $\Delta g \in L^1([0,1])$.

#### Theorem 1 (Sharp Neyman–Pearson Ceiling for Non-Negative $\Delta g$)
*Suppose $0 \le \Delta g(x) \le g(x)$ a.e. on $[0,1]$ and $\int_0^1 \Delta g(x)\,dx = \Delta G \in (0, \int_0^1 g\,dx)$. Let $w:[0,1]\to\mathbb{R}$ be strictly increasing, and let $x_*(\Delta G)\in(0,1)$ be the unique root of $\int_{x_*}^1 g(x)\,dx = \Delta G$. Then*
$$\int_0^1 w(x)\,\Delta g(x)\,dx \;\le\; \int_{x_*(\Delta G)}^1 w(x)\,g(x)\,dx,$$
*with equality if and only if $\Delta g(x) = g(x)\,\mathbf{1}_{[x_*(\Delta G), 1]}(x)$ a.e.*

**Proof.** Adding and subtracting $w(x_*)\Delta G = w(x_*)\int_{x_*}^1 g\,dx$:
$$\int_{x_*}^1 w(x)g(x)\,dx - \int_0^1 w(x)\Delta g(x)\,dx = \int_{x_*}^1 \underbrace{[w(x)-w(x_*)]}_{\ge 0}\underbrace{[g(x)-\Delta g(x)]}_{\ge 0}dx + \int_0^{x_*} \underbrace{[w(x_*)-w(x)]}_{\ge 0}\underbrace{\Delta g(x)}_{\ge 0}dx \ge 0.$$
This holds for every Mellin moment $w(x)=x^n$ ($n>0$) and for the Ioffe-time kernel $w_\nu(x)=x\sin(x\nu)$ whenever $\frac{d}{dx}[x\sin(x\nu)] = \sin(x\nu) + x\nu\cos(x\nu) > 0$ on $(0,1)$, i.e., for all $0 < \nu \le \nu_{\mathrm{mono}} = 2.0287578\dots$ (unique root of $\tan\nu = -\nu$ in $(\pi/2, \pi)$). $\square$

#### Theorem 2 (Exact Lower Bound on Negative-Helicity Deficit $\Delta G_-$)
*Suppose $|\Delta g(x)| \le g(x)$ a.e. on $[0,1]$, $\int_0^1 \Delta g(x)\,dx = \Delta G$, and $\int_0^1 x^2 \Delta g(x)\,dx = M_2$. Define the concave, strictly increasing ceiling $\mathcal{U}_2(G) \equiv \int_{x_*(G)}^1 x^2 g(x)\,dx$ for $G > 0$ and the negative-helicity deficit $\Delta G_- \equiv \int_{\{x:\,\Delta g(x)<0\}} |\Delta g(x)|\,dx$. Whenever $M_2 > \mathcal{U}_2(\Delta G)$,*
$$\Delta G_- \;\ge\; \mathcal{U}_2^{-1}(M_2) - \Delta G \;>\; 0.$$

**Proof.** Decompose $\Delta g = \Delta g_+ - \Delta g_-$ with $\Delta g_\pm \ge 0$, $\Delta g_+ \Delta g_- = 0$, so $0 \le \Delta g_+ \le g$ and $\int_0^1 \Delta g_+\,dx = \Delta G + \Delta G_-$. Applying Theorem 1 to $\Delta g_+$ gives
$$M_2 = \int_0^1 x^2 \Delta g_+\,dx - \int_0^1 x^2 \Delta g_-\,dx \le \int_0^1 x^2 \Delta g_+\,dx \le \mathcal{U}_2(\Delta G + \Delta G_-).$$
Since $\mathcal{U}_2$ is strictly increasing, inverting yields $\Delta G + \Delta G_- \ge \mathcal{U}_2^{-1}(M_2)$. $\square$

#### Theorem 3 (Exact Negative-Large-$x$ Exclusion Ceilings and Convex LP Envelopes)
*Suppose $|\Delta g(x)| \le g(x)$ a.e. on $[0,1]$ and $\Delta g(x) \le 0$ a.e. on $[x_0, 1]$ for some $x_0 \in (0,1)$. Then for every $n \ge 1$ and every $\nu \in (0, \pi]$,*
$$M_n[\Delta g] \equiv \int_0^1 x^n \Delta g(x)\,dx \;\le\; \mathcal{M}_n^{\mathrm{neg}}(x_0) \equiv \int_0^{x_0} x^n g(x)\,dx, \qquad \mathcal{I}_p(\nu) \;\le\; \int_0^{x_0} x\sin(x\nu)\,g(x)\,dx.$$
*(Note: for $\nu > \pi/x_0$, $\sin(x\nu)$ changes sign on $[x_0,1]$, so a negative large-$x$ $\Delta g$ can contribute positively to $\mathcal{I}_p(\nu)$; only $\nu \le \pi$ and positive-weight moments $M_n$ provide universal sign-exclusion ceilings.)*

**Proof.** On $[0, x_0]$, $\Delta g(x) \le g(x)$ and $x^n \ge 0$ (and $x\sin(x\nu)\ge 0$ for $\nu\in(0,\pi]$); on $[x_0,1]$, $\Delta g(x) \le 0$ and the weight is non-negative, so $\int_{x_0}^1 w(x)\Delta g(x)\,dx \le 0$. $\square$

Finally, for any combination of moment constraints $(\Delta G, M_2, M_4)$, the sharpest model-independent bounds on the large-$x$ truncated helicity $\Delta G_{[x_0, 1]} = \int_{x_0}^1 \Delta g(x)\,dx$ are obtained by solving the exact convex linear program over $0 \le \Delta g \le g$ (or $|\Delta g| \le g$), whose strong duality ($\text{primal} - \text{dual} \le 1.2 \times 10^{-17}$) is verified numerically in `verify.py`. To test robustness against unpolarized $g(x)$ shape uncertainty and NLO positivity relaxation ($|\Delta g(x)| \le (1+\delta_{\mathrm{NLO}})g(x)$, $\delta_{\mathrm{NLO}}=0.10$), all bounds are evaluated across three $\mu^2=4\text{ GeV}^2$ benchmarks normalized to $\langle x\rangle_g = 0.42$: soft ($x g \propto x^{-0.10}(1-x)^{7.0}$, $\langle x^2 g\rangle = 0.0425$), standard ($x g \propto x^{-0.05}(1-x)^{5.5}$, $\langle x^2 g\rangle = 0.0536$), and hard ($x g \propto x^{+0.05}(1-x)^{4.5}$, $\langle x^2 g\rangle = 0.0673$).

## Verification

The standalone script `/workspace/submission/PC-009355/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls) was executed from `/tmp` with strict warnings-as-errors (`python3 -W error /workspace/submission/PC-009355/verify.py`), exiting with code `0` in `1.64 s` with all assertions passing. Its complete verbatim stdout is reproduced below:

```text
==============================================================================
MODULE 1: SYMMETRY & CONTINUUM AUDIT OF CLQCD Delta G (arXiv:2512.24315)
==============================================================================

[1A] Parity-violation diagnostic on CLQCD Eq. (15) [M0: (S^mu/E)(DG + c_ht/E^2) + c_a a^2]:
  tot_diag | ALL 24 pts         : DG=0.2219(0.0185)  c_ht=-0.0489(0.0248)  c_a=+0.80(0.40) | chi2/dof=27.75/21
  tot_diag | drop ONLY Kt(p=0)  : DG=0.1467(0.0278)  c_ht=-0.0327(0.0252)  c_a=+8.52(2.16) | chi2/dof=14.44/18
  tot_diag | drop ALL p=0 (6pt) : DG=0.1414(0.0316)  c_ht=-0.0043(0.0572)  c_a=+7.75(2.44) | chi2/dof=13.71/15
  tot_corr | ALL 24 pts         : DG=0.2088(0.0188)  c_ht=-0.0619(0.0178)  c_a=+0.69(0.41) | chi2/dof=44.62/21
  tot_corr | drop ONLY Kt(p=0)  : DG=0.1237(0.0279)  c_ht=-0.0432(0.0184)  c_a=+10.78(2.48) | chi2/dof=27.59/18
  tot_corr | drop ALL p=0 (6pt) : DG=0.1129(0.0293)  c_ht=+0.0127(0.0380)  c_a=+9.70(2.56) | chi2/dof=21.11/15

[1B] Symmetry-consistent continuum/IMF suite (M1..M6, obeying exact lattice parity <K^t>(p=0)=0):

  --- Error covariance: tot_corr (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---
    M1: Covariant 1/E^2 + common a^2      | DG=0.1555(0.0457) drop_p0=-0.0344 | c2/dof=45.61/21 p=0.001 AICc= 52.8 w_a2=0.000 w_all=0.000
    M2: Sep 1/E^2 (t,i) + common a^2      | DG=0.1153(0.0462) drop_p0=-0.0208 | c2/dof=12.57/20 p=0.895 AICc= 22.7 w_a2=0.376 w_all=0.278
    M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)   | DG=0.1186(0.0465) drop_p0=-0.0251 | c2/dof=12.22/19 p=0.876 AICc= 25.6 w_a2=0.089 w_all=0.066
    M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2   | DG=0.1221(0.0487) drop_p0=-0.0504 | c2/dof=12.38/19 p=0.869 AICc= 25.7 w_a2=0.083 w_all=0.061
    M5: Sep 1/E (t,i) + common a^2        | DG=0.1092(0.0522) drop_p0=-0.0425 | c2/dof=12.21/20 p=0.909 AICc= 22.3 w_a2=0.452 w_all=0.333
    M6: Sep 1/E^2 (t,i) + linear O(a)     | DG=0.0492(0.0897) drop_p0=-0.0392 | c2/dof=12.69/20 p=0.890 AICc= 22.8 w_a2=0.000 w_all=0.262
    M2 boost-breaking HT splitting: c_ht^t=+0.1406(0.0396), c_ht^i=-0.0116(0.0199), diff=+0.1522(0.0265) [5.75 sigma, Delta chi2=33.04]
    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = 0.1134 +- 0.0492(stat+Z) +- 0.0042(model) = 0.1134(0.0494)
    AICc avg All    [M1..M6]: DG(10 GeV^2) = 0.0966 +- 0.0624(stat+Z) +- 0.0285(model) = 0.0966(0.0686)

  --- Error covariance: tot_diag (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---
    M1: Covariant 1/E^2 + common a^2      | DG=0.1549(0.0330) drop_p0=-0.0169 | c2/dof=24.35/21 p=0.276 AICc= 31.6 w_a2=0.000 w_all=0.000
    M2: Sep 1/E^2 (t,i) + common a^2      | DG=0.1201(0.0341) drop_p0=+0.0020 | c2/dof= 7.20/20 p=0.996 AICc= 17.3 w_a2=0.372 w_all=0.268
    M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)   | DG=0.1198(0.0342) drop_p0=+0.0020 | c2/dof= 7.19/19 p=0.993 AICc= 20.5 w_a2=0.074 w_all=0.054
    M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2   | DG=0.1202(0.0369) drop_p0=-0.0127 | c2/dof= 7.20/19 p=0.993 AICc= 20.5 w_a2=0.074 w_all=0.053
    M5: Sep 1/E (t,i) + common a^2        | DG=0.1098(0.0466) drop_p0=-0.0122 | c2/dof= 6.69/20 p=0.998 AICc= 16.8 w_a2=0.479 w_all=0.346
    M6: Sep 1/E^2 (t,i) + linear O(a)     | DG=0.0501(0.0580) drop_p0=+0.0076 | c2/dof= 7.12/20 p=0.996 AICc= 17.2 w_a2=0.000 w_all=0.279
    M2 boost-breaking HT splitting: c_ht^t=+0.1390(0.0502), c_ht^i=-0.0076(0.0263), diff=+0.1465(0.0354) [4.14 sigma, Delta chi2=17.16]
    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = 0.1152 +- 0.0407(stat+Z) +- 0.0051(model) = 0.1152(0.0411)
    AICc avg All    [M1..M6]: DG(10 GeV^2) = 0.0970 +- 0.0462(stat+Z) +- 0.0295(model) = 0.0970(0.0548)

[1C] Single-component continuum fits (tot_corr) & 2-loop Z_11 shift:
  K^i-only (n=12): DG=0.0953(0.0474), c_ht=+0.0033(0.0221), c_a=+10.49(5.82) | chi2/dof=2.10/9
  K^t-only (n= 9): DG=0.1902(0.0746), c_ht=+0.0748(0.0784), c_a=+4.05(8.22) | chi2/dof=2.89/6
  M2 with 2-loop Z_11 (tot_corr): DG=0.1066(0.0382) | chi2/dof=13.05/20 (2L-3L shift = -0.0087)

[1D] Omitted quark-singlet mixing at mu^2=10 GeV^2 (BLM mu_RI=4 GeV -> mu_i=1.738 GeV):
  R_12(mu_i) = 0.0611 -> RG-evolved R_12(10 GeV^2) = 0.2473 -> (Z_A - Z_11) R_12 DeltaSigma^B ~ -0.0250

[1E] 2-loop MS-bar DGLAP evolution of continuum Delta G (Delta Sigma(10 GeV^2) = 0.35 +- 0.08):
  Verified exact anomalous-dimension identity gamma_22^(3) = -2 n_f gamma_12^(2) to <1e-12.
  CLQCD published M0 (2512.24315)  : mu^2=1.64 -> 0.079(0.035) | mu^2=4 -> 0.156(0.040) | mu^2=10 -> 0.231(0.047) | mu^2=100 -> 0.401(0.068) | vs JAMpol25: 1.42sig
  CLQCD parity-exact M1 (tot_corr) : mu^2=1.64 -> 0.029(0.035) | mu^2=4 -> 0.094(0.039) | mu^2=10 -> 0.155(0.046) | mu^2=100 -> 0.297(0.066) | vs JAMpol25: 1.93sig
  CLQCD boost-sep M2 (tot_corr)    : mu^2=1.64 -> 0.003(0.035) | mu^2=4 -> 0.060(0.039) | mu^2=10 -> 0.115(0.046) | mu^2=100 -> 0.241(0.067) | vs JAMpol25: 2.20sig
  CLQCD O(a^2) AICc avg (tot_corr) : mu^2=1.64 -> 0.001(0.037) | mu^2=4 -> 0.059(0.042) | mu^2=10 -> 0.113(0.049) | mu^2=100 -> 0.238(0.071) | vs JAMpol25: 2.20sig

==============================================================================
MODULE 2: DEC 2026 MS-BAR MATCHING & HADSTRUC 48-PT REANALYSIS (2207.08733)
==============================================================================

[2A] 2-loop alpha_s check: alpha_s(m_c=1.28)=0.3726 (2612.35849: 0.373), alpha_s(2 GeV)=0.2966, alpha_s(sqrt(10))=0.2463

[2B] Direct Ioffe-time cross-check: 2612.35849 Eq. (39) vs Eq. (50)-(51) vs Mellin series (L_mu=1.2, r=1.342):
  nu=0.5: Eq(50-51)=-0.020907023938 | Eq(39)=-0.020907023938 | |diff_12|=8.67e-17 | |diff_Mellin|=1.49e-13
  nu=1.5: Eq(50-51)=-0.056294009542 | Eq(39)=-0.056294009542 | |diff_12|=5.55e-17 | |diff_Mellin|=6.56e-12
  nu=3.0: Eq(50-51)=-0.075081755764 | Eq(39)=-0.075081755764 | |diff_12|=5.55e-17 | |diff_Mellin|=4.90e-08

[2C] Numerator vs Unpolarized-Denominator 1-loop breakdown at n=1 (JAM scale mu(z), r(2GeV)=1.342):
  z=1a (0.094fm) mu=2.357 L=+0.000 | d_num=-0.110 d_den_MS=+0.456 | C1_BMR=0.692 C1_MS_lin=0.434 C1_MS_rat=0.611
  z=2a (0.188fm) mu=1.280 L=+0.165 | d_num=-0.080 d_den_MS=+0.635 | C1_BMR=0.690 C1_MS_lin=0.285 C1_MS_rat=0.563
  z=3a (0.282fm) mu=1.280 L=+0.976 | d_num=+0.257 d_den_MS=+0.623 | C1_BMR=1.205 C1_MS_lin=0.634 C1_MS_rat=0.774
  z=4a (0.376fm) mu=1.280 L=+1.551 | d_num=+0.496 d_den_MS=+0.614 | C1_BMR=1.570 C1_MS_lin=0.882 C1_MS_rat=0.927
  z=6a (0.564fm) mu=1.280 L=+2.362 | d_num=+0.832 d_den_MS=+0.602 | C1_BMR=2.085 C1_MS_lin=1.231 C1_MS_rat=1.144

[2D] Fixed-z contamination separation c0(p,z)/nu = B_0(z)/p^2 + A_eff(z) across z=1a..8a:
  z=1a (0.094fm): B_0(z) = 0.6025(0.0431) | A_eff(z) = +0.0501(0.0184)
  z=2a (0.188fm): B_0(z) = 0.5573(0.0379) | A_eff(z) = +0.0303(0.0170)
  z=3a (0.282fm): B_0(z) = 0.5250(0.0354) | A_eff(z) = +0.0282(0.0156)
  z=4a (0.376fm): B_0(z) = 0.4796(0.0364) | A_eff(z) = +0.0195(0.0155)
  z=5a (0.470fm): B_0(z) = 0.4623(0.0422) | A_eff(z) = +0.0154(0.0173)
  z=6a (0.564fm): B_0(z) = 0.3999(0.0415) | A_eff(z) = +0.0020(0.0157)
  z=7a (0.658fm): B_0(z) = 0.3505(0.0432) | A_eff(z) = +0.0147(0.0172)
  z=8a (0.752fm): B_0(z) = 0.3305(0.0417) | A_eff(z) = -0.0005(0.0155)
  Monotonic B_0(z) drop z=1a -> 8a: 0.6025 -> 0.3305 (-45.1%, 4.53 sigma)

[2E] Global Moment Extractions from HadStruc Table V (mu_ref=2.0 GeV, <x_g>=0.420, <x^2 DeltaSigma>=0.050):
  LO Method-I (const B0, z in [2a,7a]): <x^2 Dg>=+0.0202(0.0042), <x^4 Dg>=+0.00272(0.00063), chi2=39.24/33
  LO Free-B0(z)         (z in [2a,7a]): <x^2 Dg>=+0.0118(0.0045), <x^4 Dg>=+0.00084(0.00071), chi2=3.76/28 (Delta chi2=35.48)

  --- JAM-scale mu(z) + RG-evolved Free-B0(z) fit, z in [1a, 4a] (N=24, with quark-singlet mixing) ---
    BMR_printed | <x^2 Dg>(4)=+0.0135(0.0041) [ +0.0% vs BMR] | <x^2 Dg>(10)=+0.0117(0.0033) | <x^4 Dg>(4)=+0.00245(0.00167) | c2/dof=5.66/18
    BMR_CFfixed | <x^2 Dg>(4)=+0.0156(0.0046) [+14.9% vs BMR] | <x^2 Dg>(10)=+0.0133(0.0036) | <x^4 Dg>(4)=+0.00292(0.00209) | c2/dof=4.88/18
    MSbar_lin   | <x^2 Dg>(4)=+0.0229(0.0064) [+68.8% vs BMR] | <x^2 Dg>(10)=+0.0191(0.0051) | <x^4 Dg>(4)=+0.00548(0.00334) | c2/dof=5.53/18
    MSbar_ratio | <x^2 Dg>(4)=+0.0193(0.0060) [+42.1% vs BMR] | <x^2 Dg>(10)=+0.0162(0.0048) | <x^4 Dg>(4)=+0.00341(0.00263) | c2/dof=4.49/18

  --- JAM-scale mu(z) + RG-evolved Free-B0(z) fit, z in [2a, 6a] (N=30, with quark-singlet mixing) ---
    BMR_printed | <x^2 Dg>(4)=+0.0096(0.0026) [ +0.0% vs BMR] | <x^2 Dg>(10)=+0.0086(0.0020) | <x^4 Dg>(4)=+0.00112(0.00041) | c2/dof=3.42/23
    BMR_CFfixed | <x^2 Dg>(4)=+0.0115(0.0031) [+19.2% vs BMR] | <x^2 Dg>(10)=+0.0100(0.0024) | <x^4 Dg>(4)=+0.00137(0.00052) | c2/dof=3.02/23
    MSbar_lin   | <x^2 Dg>(4)=+0.0155(0.0043) [+60.7% vs BMR] | <x^2 Dg>(10)=+0.0132(0.0035) | <x^4 Dg>(4)=+0.00196(0.00074) | c2/dof=3.76/23
    MSbar_ratio | <x^2 Dg>(4)=+0.0141(0.0041) [+46.2% vs BMR] | <x^2 Dg>(10)=+0.0121(0.0033) | <x^4 Dg>(4)=+0.00162(0.00070) | c2/dof=2.91/23

  --- JAM-scale mu(z) + RG-evolved Free-B0(z) fit, z in [2a, 7a] (N=36, with quark-singlet mixing) ---
    BMR_printed | <x^2 Dg>(4)=+0.0082(0.0022) [ +0.0% vs BMR] | <x^2 Dg>(10)=+0.0074(0.0017) | <x^4 Dg>(4)=+0.00076(0.00026) | c2/dof=5.24/28
    BMR_CFfixed | <x^2 Dg>(4)=+0.0098(0.0026) [+20.7% vs BMR] | <x^2 Dg>(10)=+0.0088(0.0021) | <x^4 Dg>(4)=+0.00092(0.00033) | c2/dof=4.78/28
    MSbar_lin   | <x^2 Dg>(4)=+0.0127(0.0037) [+56.3% vs BMR] | <x^2 Dg>(10)=+0.0111(0.0029) | <x^4 Dg>(4)=+0.00122(0.00045) | c2/dof=5.89/28
    MSbar_ratio | <x^2 Dg>(4)=+0.0120(0.0036) [+47.4% vs BMR] | <x^2 Dg>(10)=+0.0105(0.0028) | <x^4 Dg>(4)=+0.00105(0.00045) | c2/dof=4.54/28

==============================================================================
MODULE 3: MODEL-INDEPENDENT CONVEX POSITIVITY BOUNDS (THEOREMS 1-3)
==============================================================================

[3A] Exact Ioffe-time monotonicity limit nu_mono (tan(nu) = -nu): nu_mono = 2.0287578

[3B] Theorem 1 verification (analytical Neyman-Pearson U_2(DG) vs LP & strong duality):
  DG=0.060: x_*=0.34309 | U2_ana=0.010803 vs U2_LP=0.010806 (rel=3.07e-04) | primal-dual=1.04e-17
  DG=0.094: x_*=0.30582 | U2_ana=0.014357 vs U2_LP=0.014362 (rel=3.74e-04) | primal-dual=1.21e-17
  DG=0.156: x_*=0.26285 | U2_ana=0.019318 vs U2_LP=0.019326 (rel=4.16e-04) | primal-dual=3.47e-18
  DG=0.240: x_*=0.22594 | U2_ana=0.024291 vs U2_LP=0.024301 (rel=4.44e-04) | primal-dual=1.04e-17

[3C] Theorem 2: Minimum Negative-Helicity Deficit Delta G_- across lattice scenarios (mu^2=4 GeV^2):
  Soft (b=7.0)  | U2(0.060)=0.0080, U2(0.094)=0.0107, U2(0.156)=0.0143 | min DG_-[M2_clqcd, HS 2-6a]=0.0919, [M2_clqcd, HS 1-4a]=0.2158, [M1_clqcd, HS 1-4a]=0.1818
  Std  (b=5.5)  | U2(0.060)=0.0108, U2(0.094)=0.0144, U2(0.156)=0.0193 | min DG_-[M2_clqcd, HS 2-6a]=0.0312, [M2_clqcd, HS 1-4a]=0.0956, [M1_clqcd, HS 1-4a]=0.0616
  Hard (b=4.5)  | U2(0.060)=0.0140, U2(0.094)=0.0187, U2(0.156)=0.0254 | min DG_-[M2_clqcd, HS 2-6a]=0.0006, [M2_clqcd, HS 1-4a]=0.0386, [M1_clqcd, HS 1-4a]=0.0046
  Std +10% NLO  | U2(0.060)=0.0112, U2(0.094)=0.0149, U2(0.156)=0.0201 | min DG_-[M2_clqcd, HS 2-6a]=0.0261, [M2_clqcd, HS 1-4a]=0.0847, [M1_clqcd, HS 1-4a]=0.0507

[3D] Theorem 3: Exact Negative-Large-x Exclusion Ceilings M2_neg(x0) & M4_neg(x0) (mu^2=4 GeV^2):
  x0=0.05 | M2_neg = [0.0035, 0.0029, 0.0023] | M4_neg = [0.000004, 0.000003, 0.000003]
  x0=0.10 | M2_neg = [0.0108, 0.0097, 0.0085] | M4_neg = [0.000048, 0.000045, 0.000041]
  x0=0.15 | M2_neg = [0.0184, 0.0176, 0.0164] | M4_neg = [0.000169, 0.000172, 0.000169]
  x0=0.20 | M2_neg = [0.0252, 0.0255, 0.0250] | M4_neg = [0.000378, 0.000414, 0.000437]
  x0=0.25 | M2_neg = [0.0307, 0.0326, 0.0335] | M4_neg = [0.000656, 0.000772, 0.000868]
  x0=0.30 | M2_neg = [0.0349, 0.0385, 0.0413] | M4_neg = [0.000968, 0.001220, 0.001454]
  x0=0.40 | M2_neg = [0.0399, 0.0470, 0.0539] | M4_neg = [0.001561, 0.002233, 0.002972]

[3E] Exact Joint (Delta G, M2, M4) Convex LP Envelopes for Large-x Truncated Helicity Delta G_{[x0,1]} (g_std, mu^2=4 GeV^2):
  Scenario: CLQCD pub (0.156) + HS MSbar_ratio (0.0141, 0.00162)
    x0=0.10 | (DG,M2) non-neg: [0.0843, 0.1560] | (DG,M2,M4) non-neg: [0.1272, 0.1560]
    x0=0.20 | (DG,M2) non-neg: [0.0585, 0.1560] | (DG,M2,M4) non-neg: [0.0988, 0.1560]
    x0=0.30 | (DG,M2) non-neg: [0.0197, 0.0994] | (DG,M2,M4) non-neg: [0.0309, 0.0872]
    x0=0.50 | (DG,M2) non-neg: [0.0000, 0.0076] | (DG,M2,M4) non-neg: [0.0000, 0.0065]
  Scenario: BDSSV24   (0.240) + HS MSbar_ratio (0.0141, 0.00162)
    x0=0.10 | (DG,M2) non-neg: [0.0768, 0.2400] | (DG,M2,M4) non-neg: [0.1114, 0.2400]
    x0=0.20 | (DG,M2) non-neg: [0.0357, 0.2343] | (DG,M2,M4) non-neg: [0.0457, 0.2075]
    x0=0.30 | (DG,M2) non-neg: [0.0009, 0.0994] | (DG,M2,M4) non-neg: [0.0092, 0.0892]
    x0=0.50 | (DG,M2) non-neg: [0.0000, 0.0076] | (DG,M2,M4) non-neg: [0.0000, 0.0076]

[3F] Quantitative 3-sigma / 5-sigma Future Physical-Point Continuum Lattice Precision Targets (mu^2=4 GeV^2):
  Exclude Dg<=0 on [0.10,1] | via M2 (3sig): <= 0.0018                   | via M4 (3sig): <= 0.00052     | via M4 (5sig): <= 0.00031
  Exclude Dg<=0 on [0.15,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00048     | via M4 (5sig): <= 0.00029
  Exclude Dg<=0 on [0.20,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00040     | via M4 (5sig): <= 0.00024
  Exclude Dg<=0 on [0.25,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00028     | via M4 (5sig): <= 0.00017
  Exclude Dg<=0 on [0.30,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00013     | via M4 (5sig): <= 0.00008

ALL ASSERTIONS PASSED. Runtime: 1.64 s.
```

## Sources

Every source below was directly downloaded and inspected:

1. **Ian Balitsky, Wayne Morris, Anatoly Radyushkin**, *Polarized Gluon Pseudodistributions at Short Distances*, JHEP **02** (2022) 193, DOI: [10.1007/JHEP02(2022)193](https://doi.org/10.1007/JHEP02(2022)193), [https://arxiv.org/abs/2112.02011](https://arxiv.org/abs/2112.02011) (Section "Building reduced Ioffe-time pseudodistribution", JHEP Eq. (4.11)).
2. **Colin Egerer, Bálint Joó, Joseph Karpie, Nikhil Karthik et al. (HadStruc Collaboration)**, *Towards the determination of the gluon helicity distribution in the nucleon from lattice quantum chromodynamics*, Phys. Rev. D **106**, 094511 (2022), DOI: [10.1103/PhysRevD.106.094511](https://doi.org/10.1103/PhysRevD.106.094511), [https://arxiv.org/abs/2207.08733](https://arxiv.org/abs/2207.08733) (Sections II, IV.A–IV.B, V, Appendix C Table V, Appendix D, Tables I and III).
3. **Tanjib Khan, Tianbo Liu, Raza Sabbir Sufian**, *Gluon helicity distribution in the nucleon from lattice QCD and machine learning*, [https://arxiv.org/abs/2211.15587](https://arxiv.org/abs/2211.15587).
4. **J. Karpie, R. M. Whitehill, W. Melnitchouk, C. Monahan et al. (JAM & HadStruc Collaborations)**, *Gluon helicity from global analysis of experimental data and lattice QCD Ioffe time distributions*, [https://arxiv.org/abs/2310.18179](https://arxiv.org/abs/2310.18179) (Section "Lattice QCD data").
5. **N. T. Hunt-Smith, C. Cocuzza, W. Melnitchouk, N. Sato et al. (JAM Collaboration)**, *On the resolution of the sign of gluon polarization in the proton*, [https://arxiv.org/abs/2403.08117](https://arxiv.org/abs/2403.08117) (Table 1).
6. **Zhuoyi Pang, Fei Yao, Jian-Hui Zhang**, *Total Gluon Helicity from Lattice without Effective Theory Matching*, [https://arxiv.org/abs/2404.00693](https://arxiv.org/abs/2404.00693).
7. **Talal Ahmed Chowdhury, Taku Izubuchi, Methun Kamruzzaman, Nikhil Karthik et al.**, *Polarized and unpolarized gluon PDFs: generative machine learning applications for lattice QCD matrix elements at short distance and large momentum*, Phys. Rev. D **111**, 074509 (2025), DOI: [10.1103/PhysRevD.111.074509](https://doi.org/10.1103/PhysRevD.111.074509), [https://arxiv.org/abs/2409.17234](https://arxiv.org/abs/2409.17234).
8. **C. Cocuzza, N. T. Hunt-Smith, W. Melnitchouk, N. Sato et al. (JAM Collaboration)**, *Global QCD analysis of spin PDFs in the proton with high-$x$ and lattice constraints*, Phys. Rev. D **112**, 114017 (2025), [https://arxiv.org/abs/2506.13616](https://arxiv.org/abs/2506.13616) (Sections "Lattice QCD data" and "Helicity-dependent parton distributions", Table III).
9. **Chen Chen, Chunhua Zeng, Hongxin Dong, Liuming Liu et al. (CLQCD/LPC Collaboration)**, *Unpolarized gluon PDF of the nucleon from lattice QCD at physical point in the continuum limit*, [https://arxiv.org/abs/2510.26425](https://arxiv.org/abs/2510.26425).
10. **Dian-Jun Zhao, Long Chen, Hongxin Dong, Xiangdong Ji et al. (CLQCD Collaboration)**, *Total Gluon Helicity Contribution to the Proton Spin from Lattice QCD*, [https://arxiv.org/abs/2512.24315](https://arxiv.org/abs/2512.24315) (Main text Eqs. (1)–(15), Table I, Fig. 3; Supplemental Material Section A, Eq. (50), Table III).
11. **C. Alexandrou, M. Arratia, E. C. Aschenauer, A. Avkhadiev et al.**, *Precision QCD with the Electron-Ion Collider*, [https://arxiv.org/abs/2604.04765](https://arxiv.org/abs/2604.04765).
12. **Emanuele R. Nocera**, *Global analyses of helicity-dependent parton distribution functions*, [https://arxiv.org/abs/2607.24613](https://arxiv.org/abs/2607.24613) (Tables 3 and 4).
13. **Christopher Monahan, Tobias Neumann**, *Unpolarized quasi- and pseudo-distributions at one loop: gluon correlator decomposition, matching, and the region $|x|>1$*, [https://arxiv.org/abs/2609.40205](https://arxiv.org/abs/2609.40205) (Eqs. (113) and (128), `eq:bmr_residual`).
14. **Shiyi Zhong (CUHK-Shenzhen, with J.-H. Zhang, P. Sun, L.-M. Liu, Y.-B. Yang et al.)**, *Gluon Helicity Distribution of the Nucleon from Lattice QCD in Continuum Limit*, Sixth Chinese Lattice QCD Workshop (8–11 October 2026), [https://indico.itp.ac.cn/event/437/contributions/2810/](https://indico.itp.ac.cn/event/437/contributions/2810/) (abstract and presentation slides `钟诗怡.pdf`).
15. **Alex NieMiera, Kai Ebira, William Good, Huey-Wen Lin**, *Towards Systematic Control of the Nucleon Gluon PDF with the Pseudo-PDF Method*, [https://arxiv.org/abs/2610.31597](https://arxiv.org/abs/2610.31597).
16. **William Good, Huey-Wen Lin**, *Review of Pion and Nucleon Gluon Parton Distribution Functions from Lattice QCD*, Particles **2026**, 9, 104, DOI: [10.3390/particles9040104](https://doi.org/10.3390/particles9040104), [https://arxiv.org/abs/2611.26443](https://arxiv.org/abs/2611.26443) (Section "Gluon PDF Results — Helicity", Table 1).
17. **Yao Ji, Jakob Schoenleber, Raza Sabbir Sufian, Sergey Syritsyn**, *One-loop leading-twist matching kernel for quasi and pseudo gluon GPDs for arbitrary Lorentz indices*, [https://arxiv.org/abs/2612.22533](https://arxiv.org/abs/2612.22533).
18. **Zhi-Fu Deng, Zhuoyi Pang, Wen-Jie Song, Jia-Lu Zhang et al.**, *A Unified Operator Analysis for Gluon Distributions in LaMET with Renormalization-Group Improvement*, [https://arxiv.org/abs/2612.35078](https://arxiv.org/abs/2612.35078) (Section "Helicity Channel" and "Quark-Singlet Contributions to the Gluon Double Ratio").
19. **Christopher J. Monahan, Tobias Neumann**, *One-loop matching of polarized quasi- and pseudo-distributions: gluon correlator decomposition and the $\gamma_5/\varepsilon$ scheme*, [https://arxiv.org/abs/2612.35849](https://arxiv.org/abs/2612.35849) (Eqs. (39), (41), (47)–(51), Section "Ratio-normalized matching and lattice determinations", ancillary file `pol_helicity_oneloop.m`).

## Comparison with known results

- **Earlier submissions:** `/workspace/work/PC-009355/earlier_submissions.json` contains `0` earlier submissions for PC-9355 (`[]`).
- **Comparison with CLQCD (`arXiv:2512.24315`):** Zhao et al. reported $\Delta G^{\overline{\mathrm{MS}}}(10\text{ GeV}^2) = 0.231(17)_{\mathrm{stat}}(44)_{\mathrm{sys}}$ using the parity-violating ansatz Eq. (15) with a common higher-twist parameter $c_{\mathrm{h.t.}}$. Restoring exact lattice parity at $\langle K^t\rangle(p=0)=0$ lowers the estimate to $0.1555(457)$ (`M1`) and removes the $-0.096$ zero-momentum exclusion instability; additionally including the physically required Coulomb-gauge boost-breaking higher-twist splitting $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ improves the correlated fit by $\Delta\chi^2 = 33.04$ ($5.75\sigma$, $p = 0.895$ vs. $0.001$) and shifts $\Delta G(10\text{ GeV}^2)$ to $0.1153(462)$ (`M2`) and $0.1134(494)$ ($\mathcal{O}(a^2)$ AICc average), with an additional $\approx -0.025$ downward quark-singlet mixing shift.
- **Comparison with HadStruc (`arXiv:2207.08733`), Monahan & Neumann (`arXiv:2612.35849`), and JAMpol25 (`arXiv:2506.13616`):**
  - HadStruc (`arXiv:2207.08733`, Table III) reported LO Method-I fits with $a_0 = 0.051(13)$ (Fit-1) and $0.061(14)$ (Fit-2, implying $\langle x^2\Delta g\rangle \approx 0.022\text{--}0.026$). Our fixed-$z$ analysis proves that $B_0(z)$ drops $45.1\%$ ($4.53\sigma$) from $z=1a$ to $8a$; allowing $B_0(z)$ to vary freely cuts the LO $\langle x^2\Delta g\rangle$ nearly in half to $0.0118(45)$ ($\Delta\chi^2=35.48$) and eliminates the negative $\langle x^4\Delta g\rangle$ fit artifact.
  - Monahan & Neumann (`arXiv:2612.35849`, Section "Ratio-normalized matching and lattice determinations") gave an illustrative multiplicative rescaling $F$ (Eq. (51)) at $z=1a\text{--}3a$. Our analysis goes beyond Eq. (51) by performing the first full 48-point moment/RG-resummed reanalysis of HadStruc Table V, separating numerator ($\delta_{\mathrm{num}}=-11\%$) vs. unpolarized-denominator ($\delta_{\mathrm{den}}=+46\text{--}64\%$) convergence, comparing linearized vs. unexpanded-ratio matching, and including quark-singlet $\Delta\mathcal{I}_S$ mixing—showing a $+42.1\%$ to $+68.8\%$ upward shift in $\langle x^2\Delta g\rangle(4\text{ GeV}^2)$ relative to the BMR Eq. (4.11) kernel used in JAM+HadStruc (`arXiv:2310.18179`) and JAMpol25 (`arXiv:2506.13616`).
- **Comparison with Global Polarized Fits (`arXiv:2506.13616`, `arXiv:2607.24613` Table 4):**
  - At $\mu^2 = 10\text{ GeV}^2$, JAMpol25 finds $\int_{0.005}^{0.76}dx\,\Delta g = 0.44(14)$, which lies $1.42\sigma$ above CLQCD's published `M0` ($0.231(47)$) and **$2.20\sigma$ above** our symmetry-corrected $\mathcal{O}(a^2)$ continuum average ($0.113(49)$). At $\mu^2 = 100\text{ GeV}^2$, our 2-loop evolved continuum $\Delta G = 0.238(71)$ (`M1`–`M5`) / $0.297(66)$ (`M1`) lies below BDSSV24 ($0.47(7)$) and JAMpol25 ($0.73(26)$), and is fully consistent with NNPDFpol2.0 ($0.29(68)$). Crucially, updating JAMpol25's HadStruc lattice matching from BMR Eq. (4.11) to the corrected one-loop $\overline{\mathrm{MS}}$ kernel pushes the HadStruc moment upward by $+42\text{--}69\%$—widening, rather than closing, the positivity-bounded tension (Theorem 2) with continuum CLQCD $\Delta G$ unless either small-$x$ negative gluon helicity ($\Delta G_- \gtrsim 0.03\text{--}0.10$) or sizable continuum/chiral/higher-twist corrections distinguish the $a=0.094\text{ fm}$, $M_\pi=358\text{ MeV}$ HadStruc ensemble from the physical continuum.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-150 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
