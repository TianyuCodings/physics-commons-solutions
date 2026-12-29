# Ultraviolet Protection of the QCD Axion's Peccei–Quinn Symmetry: General-$(F, V)$ Fixed-Topology Wormhole Perturbation Theory, Refined Non-Minimal PQ Quality Bounds, and 5D Critical-Radion Wormholes

## Result

We establish four interconnected analytical and numerical results governing Euclidean axion wormholes in general single-axion-plus-radial/saxion/radion Einstein–3-form theories,
$$S_E = \int d^4x \sqrt{g}\left[-\frac{M_P^2}{2}R + \frac{1}{2}(\nabla\phi)^2 + V(\phi) + \frac{1}{12 F(\phi)}H_{\mu\nu\rho}H^{\mu\nu\rho}\right] + S_{\rm GHY},$$
where $H = \star(F(\phi)\,d\theta)$ carries quantized flux $\int_{S^3} H = n \in \mathbb{Z}$, $\beta(\phi) \equiv M_P F'(\phi)/F(\phi)$, and $M_P = (8\pi G)^{-1/2} = 2.43536\times 10^{18}\,\text{GeV}$ (set to $M_P = 1$ in dimensionless formulas). Throughout, all stability statements refer strictly to **linearized fluctuations at fixed wormhole topology** ($\mathbb{R}\times S^3$ with fixed axion charge $\delta Q = 0$), and we distinguish analytically proved statements from numerical checks at selected parameter points:

1. **General-$(F(\phi), V(\phi))$ Fixed-Topology Quadratic Perturbation Theory (Extending Marolf–Missoni `2505.21118` Beyond Massless Exponential Dilatons):**
   - For pure-axion (`2203.01956`) and massless exponential axion–dilaton ($F = e^{b\phi}, V = 0$; `2405.02072`) wormholes, **Marolf and Missoni (`2505.21118`, Sections 3 and 4) already demonstrated** that the $1/r$ and $1/r^2$ throat singularities affecting even-parity modes are an artifact of solving the Hamiltonian constraint for $\Pi_\psi$, showed that these modes are finite and positive, and computed even-parity ground-state eigenvalues in Appendix B Table 1. We do not claim priority on resolving the even-parity throat singularity for pure-axion or massless axion–dilaton wormholes.
   - **What our work adds beyond `2505.21118`:**
     - *(a) Arbitrary $(F(\phi), V(\phi))$ generalization:* We derive the explicit 6-variable Euclidean quadratic Lagrangian and the 2-field gauge-invariant Hamiltonian/Lagrangian for general $(F(\phi), V(\phi))$ in both the homogeneous ($n=1$) and inhomogeneous ($n \ge 3$, $S^3$ Laplacian eigenvalue $D = -(n^2-1)$) sectors (explicitly left as future work in `2505.21118` Sec. 5). In the $n=1$ sector, both $V''(\phi)$ and $\beta'(\phi)$ cancel identically in $\mathcal{R} = \Psi + (\mathcal{H}/\phi')\Phi$, generalizing Jonas–Lavrelashvili–Lehners (`2312.08971`) to arbitrary $(F, V)$. In the $n \ge 3$ sector, we verify directly in the untouched 6-variable regular-gauge action (without complex-contour excursions) that imposing the smooth throat constraint on the gauge-invariant neck value $\psi(0)$ removes $\frac{1}{2}\frac{d}{dr}(y^T G_{\rm sym} y)$ identically for generic non-exponential $F(\phi)$ and anharmonic $V(\phi)$ (relative error $8.80\times 10^{-7}$ at $\epsilon = 10^{-5}$). We also note three typographical errors in printed formulas of `2405.02072` (one of which, $1/(2a^2)$ instead of $a^2/2$ multiplying $(\frac{3}{2}\dot\phi^2 - D)\delta\phi^2$, carried over into printed Eqs. (3.11) and (A.1) of `2505.21118`).
     - *(b) Exact continuum $r_{\min} = 0$ benchmark against `2505.21118` Appendix B Table 1:* Using a vectorized explicitly regularized P2-FEM solver (and confirming independently via direct ODE shooting of `2505.21118` Eq. (B.5)), we reproduce all 12 published eigenvalues of `2505.21118` Table 1 ($Q=0.5, c=-1$, $b \in \{0.5, 1.0, 1.5\}$, $n \in \{3,4,5,6\}$) to $2.8\times 10^{-7}$–$1.2\times 10^{-4}$ when imposing the even Neumann BC at $r_{\min} = 10^{-3}$, diagnosing the systematic $0.09\%$–$0.32\%$ offset relative to the exact continuum $r_{\min} = 0$ eigenvalues (e.g., at $b=1, n=3$: exact $r_{\min}=0$ gives $0.575939$ vs. `2505.21118`'s $0.577774$; direct shooting at $r_{\min} = 10^{-3}$ gives $0.577771$). We also tabulate exact $r_{\min} = 0$ even-parity eigenvalues for $Q = 1.0, 2.5$ ($b=1, n=3,4,5$) and selected $b \in [10^{-4}, 1.6300]$ ($b/\beta_c \le 0.9982$).
     - *(c) First selected-point inhomogeneous ($n = 3, 4$, even & odd) numerical checks for massive and non-exponential wormholes:* Extending beyond the massless exponential setting of `2505.21118`, we compute selected-point $n=3, 4$ even and odd spectra for massive axion–dilatons (`2312.08971`), canonical PQ, Metric/Palatini non-minimal PQ, and 5D critical-radion wormholes.

2. **Analytic $V=0$ Concave-$\ln F(\phi)$ Homogeneous ($n=1$) Stability Theorem and Selected-Point Fixed-Topology Checks for Canonical PQ Wormholes:**
   - **Theorem (Analytic Proof, Fixed Topology, $n=1$, $V=0$):** For any regular $V(\phi)=0$ single-scalar wormhole with $F'(\phi) > 0$ and $\beta'(\phi) = (\ln F)''(\phi) \le 0$ (concave $\ln F$), defining $\sec\theta = a^2/a_0^2 \in [1,\infty)$ and $\sec^2\psi(\theta) = F(\phi_0)/F(\phi(\theta))$ yields the exact ODE $\psi'(\theta) = \beta(\phi(\theta))/\beta_c$ ($\beta_c \equiv 2\sqrt{2/3}$) with $\psi''(\theta) \ge 0$, $\psi(0)=0$, and $\psi(\pi/2) < \pi/2$. Convexity of $\psi(\theta)-\theta$ strictly implies $\psi(\theta) < \theta$ and $\psi'(\theta)\tan\theta > \tan\psi(\theta)$ on $(0,\pi/2)$, proving $Q_{\rm phys}(t_E) > 0$ and $U(t_E) > 0$ globally—hence **strictly positive-definite homogeneous ($n=1$) fixed-topology quadratic action with zero negative modes** for all $f_a > 0$ and all $0 \le \xi < M_P^2/f_a^2$ in canonical PQ, Metric non-minimal PQ, Palatini non-minimal PQ (with exact vacuum normalization $M^2 = M_P^2 - \xi f_a^2 > 0$), and subcritical massless dilaton models ($0 < b < \beta_c$).
   - **Selected-point numerical checks (fixed topology):** For canonical PQ radial-mode wormholes ($F=f^2$, $V=\frac{\lambda}{4}(f^2-f_a^2)^2$) at $f_a/M_P = 10^{-6}$ ($2.435\times 10^{12}\,\text{GeV}$), $n=1$ (with $\lambda \in \{0, 1\}$) and inhomogeneous $n = 3, 4$ regular-gauge even and odd modes are all strictly positive ($S_{\rm half}/n = 15.163$ at $\lambda=0$, $15.663$ at $\lambda=1$; $n=3$ even/odd $= +1.3826/+2.8181$ at $\lambda=0$ and $+1.3770/+2.8024$ at $\lambda=1$; $n=4$ even $= +4.5381/+4.5313$).
   - **Scope limit regarding `2410.12741` Sec. I.2:** These results provide fixed-topology linear stability evidence (analytically proved for $n=1, V=0$, numerically checked at selected points for $\lambda=1$ and $n=3,4$) against the fixed-topology negative-mode argument of `Hertog:2018kbz`. They do **not** constitute a proof for all $(n, \lambda, f_a)$ and do **not** by themselves refute the deeper concern in Section I.2 of Catinari–Urbano (`2410.12741`), which specifically asks whether wormhole solutions are stable against **small perturbations of their topology** (and whether Euclidean wormholes contribute at all to the quantum-gravity path integral).

3. **Quantitative Refinement of Non-Minimal PQ Quality Bounds (`2108.13245`, `2210.11330`) and Fixed-Topology Linear Stability Checks:**
   - **Published baseline:** Hamaguchi–Kanazawa–Nagata (`2108.13245`, Metric) and Cheong–Hamaguchi–Kanazawa–Lee–Nagata–Park (`2210.11330`, Palatini) already established that a large non-minimal coupling $\xi|\Phi|^2 R$ suppresses wormhole PQ breaking ($S \gtrsim 190$ at $n=1, \lambda=0.1$) for **$\xi \gtrsim 2\times 10^3$ (Metric)** and **$\xi \gtrsim 1\times 10^4$ (Palatini)** up to $f_a \lesssim 2.5\times 10^{16}\,\text{GeV}$ (with Cheong–Park–Shin `2310.11260` supplying analytic $V=0$ action formulas and the $R^2$ scalaron screening caveat, while `2108.13245` Sec. IV explicitly left perturbative stability open).
   - **Quantitative refinement:** Adopting the exact vacuum normalization $\Omega^2(f) = 1 + \frac{\xi}{M_P^2}(f^2 - f_a^2)$ ($M^2 = M_P^2 - \xi f_a^2 > 0$) of `2108.13245`/`2210.11330`, we reproduce their $S_{\rm half} = 190$ curves directly across $f_a \in [10^9, 10^{16}]\,\text{GeV}$ (Metric: $\xi \in [1693.6,\, 2502.2]$, ceiling $f_{a,\max} = 2.466\times 10^{16}\,\text{GeV}$; Palatini: $\xi \in [8011.4,\, 9594.9]$) and refine them by imposing the direct lattice-QCD bound $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}} < 10^{-10}$ with $\chi_{\rm QCD} = (75.5\,\text{MeV})^4$ across three UV prefactor prescriptions (for $n=1$, with verified $< 4\times 10^{-5}$ finite-$\lambda=0.1$ shift at $f_a=10^{15}\,\text{GeV}$):
     - **Metric ($\alpha=6$):** across $f_a \in [10^9, 10^{15}]\,\text{GeV}$ ($[10^9, 10^{16}]\,\text{GeV}$), $\xi_{\rm crit}(M_P) \in [1962.7,\, 2281.7]$ ($2931.6$ at $10^{16}$, $S_{\rm crit} = 203.40$, raising the $S=190$ curve by $+14.8\%$–$+17.2\%$ and lowering $f_{a,\max}$ to $2.303\times 10^{16}\,\text{GeV}$); $\xi_{\rm crit}(L_0^{-1}) \in [1954.2,\, 2269.1]$ ($2904.7$ at $10^{16}$); $\xi_{\rm crit}(\Lambda_{\rm eff}=M_P/\xi) \in [1405.1,\, 1657.4]$ ($2018.4$ at $10^{16}$, $S_{\rm crit} \approx 174$, $\sim 27\%$–$31\%$ below $M_P$) — subject to the 1-loop $R^2$ scalaron screening caveat ($\xi_s \lesssim \sqrt{\xi}$) of `2310.11260`.
     - **Palatini ($\alpha=0$):** across $f_a \in [10^9, 10^{15}]\,\text{GeV}$ ($[10^9, 10^{16}]\,\text{GeV}$), $\xi_{\rm crit}(M_P) \in [9314.3,\, 10759.8]$ ($11016.2$ at $10^{16}$, $+14.8\%$–$+16.3\%$ above the $S=190$ curve); $\xi_{\rm crit}(L_0^{-1}) \in [9176.9,\, 10596.6]$ ($10848.5$ at $10^{16}$); $\xi_{\rm crit}(\Lambda_{\rm eff}=M_P/\sqrt{\xi}) \in [7598.4,\, 8879.0]$ ($9106.2$ at $10^{16}$, $S_{\rm crit} \approx 185$, $\sim 17\%$–$18\%$ below $M_P$) — free of dynamical $R^2$ scalaron screening (requiring only $\xi_s \ll \xi^{3/2}$ per `2310.11260`).
   - **Fixed-topology stability:** Our Concave-$\ln F$ theorem analytically proves $n=1$ positivity for $V=0$ across all $0 \le \xi < M_P^2/f_a^2$ in both Metric and Palatini formulations; numerical checks at selected points ($\xi \in \{100, 3000, 10^4\}$ Metric; $\xi \in \{100, 10^4, 2\times 10^4\}$ Palatini; $\lambda \in \{0, 1\}$; $f_a/M_P = 10^{-6}$) confirm strictly positive $n=1$ and $n=3, 4$ (regular-gauge even and odd) eigenvalues (with Palatini $n=3$ even approaching the pure-GS value $+3.50468$ as $+3.5038$ at $\xi = 2\times 10^4$).

4. **Critical-Coupling Wormhole Bifurcation, Selected-Point Inhomogeneous Checks, and Universal UV Quality Bounds for 5D Wilson-Line Axions (`2607.08814`, `2611.12765`) and Massive Axion–Dilatons (`2312.08971`):**
   - Exact 5D-to-4D Einstein-frame Kaluza–Klein reduction of 5D Einstein–Yang–Mills theory on a compact interval/circle produces a canonical 4D radion $\varphi$ coupled to the Wilson-line axion $A_5$ at the **exact critical coupling** $\beta = \beta_c = 2\sqrt{2/3} \approx 1.63299316$, where no massless wormhole exists.
   - For quadratic radion stabilization $V(\varphi) = \frac{1}{2}m_r^2\varphi^2$, regular 4D radion–axion wormholes exist **if and only if** $m_r^2 N \equiv \frac{n}{2\sqrt{2}\pi^2}\frac{m_r^2}{f_a M_P}$ exceeds the exact bifurcation threshold:
     $$(m_r^2 N)_{\min} = 3.04512448 \quad (\varphi_{0,\rm crit} = 2.075613\,M_P) \;\Longleftrightarrow\; m_r \ge 9.2216\sqrt{\frac{f_a M_P}{n}}.$$
     Hence **no unit-charge ($n=1$) regular 4D radion–axion wormhole exists anywhere in the 4D EFT regime** ($m_r < L^{-1} \sim 2\pi g_4 f_a$) for $f_a \ll M_P$.
   - Selected-point inhomogeneous ($n=3, 4$, regular-gauge even & odd) numerical checks for both massive axion–dilaton (`2312.08971`, $\beta=1.579, m^2N=2.2$) and critical 5D-radion ($\beta=\beta_c$, $m_r^2 N \in [3.046, 100]$) wormholes find strictly positive eigenvalues on all tested lower-branch solutions and also on all tested $n=1$-unstable upper-branch solutions, indicating that the bifurcation instability enters through the homogeneous ($n=1$) mode at the tested parameters.
   - Every existent quadratic-radion 4D wormhole obeys two $(f_a,n)$-independent universal bounds:
     1. Automatic 4D EFT throat validity: $a_0 m_r \ge 0.6224$ ($\implies a_0 \gg L > L_{\rm phys}(0)$ whenever $m_r \ll L^{-1}$);
     2. Universal action lower bound: $S_{\rm half} \ge 0.80383\,S_{\rm GS} \ge 131.46\,(M_P/m_r)^2$ ($\ge 203.40$ for all $m_r \le 0.804\,M_P$).
   - Anharmonic radion potential sensitivity is quantified: bounded plateau ($V = \frac{m_r^2}{2\alpha^2}(1-e^{-\alpha\varphi})^2$, $\alpha=0.3$) raises the threshold to $(m_r^2 N)_{\min} = 5.87310$, whereas quartic-stiffened ($V = \frac{1}{2}m_r^2\varphi^2(1+0.5\varphi^2)$) lowers it to $0.23058$, while steep stabilizing potentials still respect the extremal BPS instanton floor $S_{\rm BPS} = \frac{2}{\pi} S_{\rm GS} = \sqrt{\frac{3}{2}}\,\frac{n M_P}{f_a} \approx 1.22474\,\frac{n M_P}{f_a}$ ($> 203.40$ for all $f_a \le 1.47\times 10^{16}\,\text{GeV}$).

## Claim

partial result

This contribution delivers: (i) an explicit generalization of fixed-topology wormhole quadratic perturbation theory from massless exponential dilatons (`2405.02072`, `2505.21118`) to arbitrary $(F(\phi), V(\phi))$ plus a continuum $r_{\min} \to 0$ benchmark against Marolf–Missoni (`2505.21118`), (ii) an analytic $V=0$ Concave-$\ln F(\phi)$ homogeneous ($n=1$) stability theorem and the first selected-point inhomogeneous ($n=3, 4$) numerical checks for massive dilatons, canonical PQ, Metric/Palatini non-minimal PQ, and 5D critical-radion wormholes, (iii) a quantitative refinement of the non-minimal PQ quality bounds of `2108.13245` and `2210.11330` across lattice $\chi_{\rm QCD}$ and three UV prefactor prescriptions, and (iv) exact 4D radion–axion wormhole existence thresholds, universal action bounds, and stability checks for 5D Wilson-line axion models (`2607.08814`, `2611.12765`). It does not construct a full 10D string compactification with a realistic Standard Model/QCD sector bounding all operators and stringy instantons simultaneously, nor does a fixed-topology linear analysis resolve topology-changing wormhole instabilities (`2410.12741` Sec. I.2)—hence it is a **partial result** advancing the Euclidean-wormhole sector of PC-001509.

## Which open part

PC-001509 asks for a controlled UV completion including gravity in which every PQ-violating contribution—including higher-dimension operators, gravitational and stringy instantons, and additional confining sectors—is computed or rigorously bounded to keep $|\bar\theta| \lesssim 10^{-10}$ across the axion decay-constant window.

Three concrete open gaps in the Euclidean-wormhole literature (`2108.13245`, `2210.11330`, `2310.11260`, `2312.08971`, `2505.21118`, `2607.08814`, `2611.12765`) are addressed here:
1. **General-$(F(\phi), V(\phi))$ fixed-topology wormhole stability beyond massless exponential dilatons:** Marolf & Missoni (`2505.21118`) resolved the even-parity throat singularity and established positivity for pure-axion and massless exponential axion–dilaton ($F=e^{b\phi}, V=0$) wormholes, while explicitly leaving massive dilatons ($V \neq 0$) and general non-exponential couplings ($F(\phi)$) to future work; `2312.08971` analyzed only homogeneous ($n=1$) perturbations for massive dilatons; and `2108.13245` (Sec. IV), `2210.11330`, and `2310.11260` performed no perturbative stability analysis for non-minimally coupled PQ wormholes.
2. **Quantitative refinement of non-minimal PQ quality bounds (`2108.13245`, `2210.11330`):** Those papers adopted a single fixed action benchmark $S \gtrsim 190$ at $\lambda=0.1$ over $f_a \ge 10^{12}\,\text{GeV}$ without tabulating the exact lattice-QCD bound $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}} < 10^{-10}$ across the open UV prefactor uncertainty ($M_{\rm UV} \in \{M_P, L_0^{-1}, \Lambda_{\rm eff}(\xi)\}$ highlighted in `2310.11260`) or extending down to $f_a = 10^9\,\text{GeV}$.
3. **Uncomputed 4D gravitational axion–radion wormholes in 5D Wilson-line QCD axion models (`2607.08814`, `2611.12765`):** Neither paper computed the 4D gravitational wormhole spectrum, existence threshold, stability, or action lower bounds at the exact 5D KK radion coupling $\beta_c = 2\sqrt{2/3}$.

What remains open beyond this work: (i) full 10D string/Calabi–Yau compactifications with realistic SM/QCD sectors controlling all Euclidean D-brane, worldsheet, non-BPS, and hidden-sector phases simultaneously (extending `2112.04503`), (ii) stability of Euclidean wormholes against **small perturbations of their topology** (topology-changing fluctuations / handle fragmentation) and their exact role in the non-perturbative quantum-gravity path integral (the concern raised in `2410.12741` Sec. I.2), (iii) an analytic proof of inhomogeneous ($n \ge 3$) fixed-topology positivity across the entire untested $(n, b, \xi, \lambda, m_r^2 N)$ parameter space, (iv) UV completion of sub-threshold ($m_r^2 N < 3.0451$) or sub-cutoff ($a_0 \lesssim \Lambda_{\rm UV}^{-1}$) wormhole cores, and (v) first-principles determination of the wormhole prefactor $M_{\rm UV}^4$ and multi-wormhole dilute-gas / $\alpha$-parameter sum.

## Derivation

### 1. Universal Einstein-Frame Formulation and Background Equations

We work in 4D Euclidean signature with reduced Planck mass $M_P = 1$ in the 3-form dual representation, fixing axion charge via Dirichlet boundary conditions $\delta H|_{S^3_\infty} = 0$ (dual to Neumann boundary conditions on $\theta$, matching `2203.01956`, `2312.08971`, `2405.02072`, and `2505.21118`):
$$S_E = \int d^4x \sqrt{g}\left[-\frac{1}{2}R + \frac{1}{2}(\nabla\phi)^2 + V(\phi) + \frac{1}{12 F(\phi)}H_{\mu\nu\rho}H^{\mu\nu\rho}\right] + S_{\rm GHY}.$$
For an $SO(4)$-symmetric wormhole in conformal radial coordinate $r$ ($ds^2 = a(r)^2(dr^2 + \gamma_{ij}dx^idx^j)$, $dt_E = a\,dr$, $\mathcal{H} \equiv a'/a = a H$) with background flux $H_{ijk} = Q\,\varepsilon_{ijk}$ ($Q = n/(2\pi^2)$, $Q_0 \equiv Q/\sqrt{2} = N f_a$ in rescaled units where $Q = \sqrt{2}$ corresponds to $Q_0 = N = 1$), the background equations are
$$\mathcal{H}^2 = 1 + \frac{1}{6}(\phi')^2 - \frac{a^2}{3}V(\phi) - \frac{Q^2}{6 F(\phi) a^4},$$
$$\mathcal{H}' = -2\mathcal{H}^2 + 2 - a^2 V(\phi), \qquad \phi'' + 2\mathcal{H}\phi' = a^2 V'(\phi) - \frac{\beta(\phi)}{2}\frac{Q^2}{F(\phi)a^4},$$
with $\beta(\phi) \equiv F'(\phi)/F(\phi)$ and throat regularity $\mathcal{H}(0) = \phi'(0) = 0$. Taking the trace of the Einstein equation gives the on-shell half-wormhole action (defined as half of the smooth full-wormhole action on $r \in (-\infty, \infty)$, so there is no inner boundary at $r=0$ and $S_{\rm GHY}$ vanishes on asymptotically flat $S^3_\infty$ relative to flat $\mathbb{R}^4$):
$$S_{\rm half} = 2\pi^2 \int_0^\infty dr\left[\frac{Q^2}{F(\phi)a^2} - a^4 V(\phi)\right].$$
For pure Giddings–Strominger ($F = f_a^2$ constant, $V=0$), $a(r) = a_0\sqrt{\cosh(2r)}$ with $a_0^4 = Q^2/(6 f_a^2)$ and $S_{\rm GS} = \frac{\sqrt{6}\pi}{4}\frac{n M_P}{f_a} \approx 1.9237645\,\frac{n M_P}{f_a}$. In rescaled $Q = \sqrt{2}$, $F(\phi_\infty)=1$ units, $S_{\rm GS,resc} = \sqrt{3}\pi^3$, and physical actions satisfy $S_{\rm half}/n = S_{\rm resc}/(2\sqrt{2}\pi^2)$.

### 2. General-$(F(\phi), V(\phi))$ Fixed-Topology Quadratic Perturbation Theory

#### 2.1 Homogeneous ($n=1$) Sector and Analytic Concave-$\ln F(\phi)$ Positivity Theorem

For homogeneous perturbations $ds^2 = a^2[(1+2A)\,dr^2 + (1-2\Psi)\,d\Omega_3^2]$, $\phi \to \phi + \Phi$, fixed charge ($\delta H = 0$), expanding the Euclidean minisuperspace action to quadratic order in $(A,\Psi,\Phi)$ and integrating out the lapse yields the exact quadratic action in terms of $\mathcal{R} \equiv \Psi + (\mathcal{H}/\phi')\Phi$:
$$S_{E,n=1}^{(2)}[\mathcal{R}] = \frac{1}{2}\int_0^\infty dt_E\,(2\pi^2) a^3\left[\frac{\dot\phi^2}{Q_{\rm phys}}\dot{\mathcal{R}}^2 + U(t_E)\,\mathcal{R}^2\right],$$
where $Q_{\rm phys} \equiv H^2 - \frac{1}{6}\dot\phi^2 = \mathcal{Q}/a^2$, $X \equiv \frac{Q^2}{2 F(\phi) a^4}$, and
$$U(t_E) = -\frac{2}{a^2 Q_{\rm phys}^2}\left[\frac{V\dot\phi^2}{3}(1-3X) + V'\dot\phi H(1-X) + \left(\frac{4}{3a^2}\dot\phi^2 - \beta(\phi) H\dot\phi\left(V - \frac{2}{a^2}\right)\right)X\right].$$
Both $V''(\phi)$ and $\beta'(\phi) = (\ln F)''(\phi)$ cancel identically via the background equations when reducing to $\mathcal{R}$; this cancellation is verified directly against the nonlinear second variation of the minisuperspace action on generic non-exponential $F(\phi)$ and anharmonic $V(\phi)$ (`verify.py` Section 1a, relative error $3.58\times 10^{-6}$). Near the throat $r=0$, $\mathcal{Q}(r) = Q_2 r^2 + O(r^4)$ with
$$Q_2 = (\mathcal{H}'(0))^2 - \frac{1}{6}(\phi''(0))^2 = (2 - a_0^2 V_0)^2 - \frac{1}{6}\left(a_0^2 V'_0 - \frac{\beta_0 Q^2}{2 F_0 a_0^4}\right)^2.$$

**Theorem (Fixed-Topology Homogeneous Stability of $V=0$ Concave-$\ln F(\phi)$ Wormholes):** *Let $V(\phi) \equiv 0$, $F(\phi) > 0$, $F'(\phi) > 0$, and $\beta'(\phi) = (\ln F)''(\phi) \le 0$ on $[\phi_\infty, \phi_0]$ with $0 < F(\phi_\infty) < F(\phi_0)$. Then every regular wormhole solution satisfies $Q_{\rm phys}(t_E) > 0$ and $U(t_E) > 0$ strictly for all $t_E \in (0, \infty)$ (with finite positive throat limits $Q_2 > 0$ and $U(0) > 0$), so $S_{E,n=1}^{(2)}[\mathcal{R}] > 0$ for every nonzero normalizable perturbation $\mathcal{R}$.*

*Proof:* In the harmonic coordinate $d\tau = dt_E/a^3 = dr/a^2$, the scalar EOM integrates to $(d\phi/d\tau)^2 = Q^2/F(\phi) - Q^2/F(\phi_0)$, and the Friedmann equation reduces to $\dot a^2 = 1 - a_0^4/a^4$ with $a_0^4 = Q^2/(6 F(\phi_0))$. Defining $\theta \equiv 2 a_0^2 \tau \in [0, \pi/2)$ so $\sec\theta = a^2/a_0^2$ and $\tan\theta = \sqrt{a^4/a_0^4 - 1}$, and $\psi(\theta) \in [0, \psi_\infty]$ by $\sec^2\psi(\theta) \equiv F(\phi_0)/F(\phi(\theta))$ ($\psi(0)=0$), differentiating $\tan^2\psi = F(\phi_0)/F(\phi)-1$ yields the exact ODE
$$\frac{d\psi}{d\theta} = \frac{\beta(\phi(\theta))}{\beta_c}, \qquad \beta_c \equiv 2\sqrt{\frac{2}{3}}.$$
Because $d\phi/d\theta < 0$ and $\beta'(\phi) \le 0$, we have $\psi''(\theta) = \frac{1}{\beta_c}\beta'(\phi)\frac{d\phi}{d\theta} \ge 0$, so $g(\theta) \equiv \psi(\theta) - \theta$ is convex on $[0, \pi/2]$ with $g(0) = 0$ and
$$g(\pi/2) = \arccos\!\left(\sqrt{\frac{F(\phi_\infty)}{F(\phi_0)}}\right) - \frac{\pi}{2} < 0.$$
By convexity, $g(\theta) < 0$ strictly on $(0, \pi/2]$ and $g'(0) \le g(\pi/2)/(\pi/2) < 0$, which simultaneously gives:
1. $\beta(\phi_0) < \beta_c \implies Q_2 = \frac{3}{2}(\beta_c^2 - \beta(\phi_0)^2) > 0$, and $Q_{\rm phys} = \frac{a_0^4}{a^6}(\tan^2\theta - \tan^2\psi(\theta)) > 0$ on $(0,\infty)$;
2. Since $\psi(\theta) \le \theta\psi'(\theta)$ (convexity) and $\tan x / x$ is strictly increasing on $(0,\pi/2)$, $\tan\psi(\theta) < \frac{\psi(\theta)}{\theta}\tan\theta \le \psi'(\theta)\tan\theta$, whence
   $$U(t_E) = \frac{4 X |\dot\phi|\,a_0^2\,\beta_c}{a^7 Q_{\rm phys}^2}\left[\psi'(\theta)\tan\theta - \tan\psi(\theta)\right] > 0 \quad \forall t_E \in (0,\infty).$$
Expanding near $\theta = 0$ gives $\psi'\tan\theta - \tan\psi = \left[\frac{1}{3}\alpha_0(1-\alpha_0^2) + \frac{1}{3}\psi'''(0)\right]\theta^3 + O(\theta^5)$ with $\alpha_0 = \beta(\phi_0)/\beta_c \in (0,1)$ and $\psi'''(0) \ge 0$, so $U(0) > 0$ is finite and strictly positive. $\square$

Every $V=0$ single-scalar model studied below satisfies $\beta'(\phi) \le 0$ globally:
- **Subcritical massless dilaton** ($F = f_a^2 e^{b\phi}$): $\beta(\phi) = b$, $\beta'(\phi) = 0$;
- **Canonical PQ radial mode** ($F = f^2$, $\phi = f$): $\beta(\phi) = 2/\phi$, $\beta'(\phi) = -2/\phi^2 < 0$;
- **Metric ($\alpha=6$) and Palatini ($\alpha=0$) non-minimal PQ with exact vacuum normalization** ($c_0 \equiv 1 - \xi f_a^2 > 0$, $\Omega^2 = c_0 + \xi f^2$, $F = f^2/\Omega^2$, $G(f) = (d\phi/df)^2 = [c_0 + \xi(1+\alpha\xi)f^2]/\Omega^4$):
  $$\beta(\phi) = \frac{2 c_0}{f\sqrt{c_0 + \xi(1+\alpha\xi)f^2}}, \qquad \frac{d\beta}{df} = -\frac{2 c_0\big(c_0 + 2\xi(1+\alpha\xi)f^2\big)}{f^2\big(c_0 + \xi(1+\alpha\xi)f^2\big)^{3/2}} < 0 \implies \beta'(\phi) < 0$$
  for all $0 \le \xi < M_P^2/f_a^2$ (at the induced-gravity limit $\xi = M_P^2/f_a^2$, $c_0 = 0$, $F = f_a^2$ is constant and the solution reduces to pure Giddings–Strominger).

#### 2.2 Inhomogeneous ($n \ge 3$) Sector for General $(F(\phi), V(\phi))$ and Direct Regular-Gauge Identity

Expanding the scalar metric perturbations $(A, B, \psi, E)$, radial/dilaton perturbation $\delta\phi$, and 3-form perturbation $(f, w)$ in $S^3$ hyperspherical harmonics ($\Delta Y_n = D Y_n$, $D = -(n^2-1) \le -8$ for $n \ge 3$; $n=2$ is pure gauge) and imposing the linearized Bianchi identity $f' = D w$ yields the general-$(F(\phi), V(\phi))$ 6-variable Euclidean quadratic Lagrangian $\mathcal{L}_{6\rm var} = \mathcal{L}_{\rm ax} + \mathcal{L}_{\rm gr+dil} + \mathcal{L}_V$:
$$\mathcal{L}_{\rm ax} = \frac{1}{F a^2}\left[\frac{1}{2}\left(f^2 - \frac{(f')^2}{D}\right) + Q\big(f(A + 3\psi - D E - \beta\delta\phi) + B f'\big) + \frac{Q^2}{4}(\beta^2 - \beta')(\delta\phi)^2 + \frac{Q^2}{2}\big((A + 3\psi - D E)^2 - \beta\delta\phi(A + 2(3\psi - D E)) - D B^2\big)\right],$$
$$\mathcal{L}_{\rm gr+dil} = a^2\left[\frac{1}{2}((\delta\phi')^2 - D(\delta\phi)^2) + \phi'\delta\phi(3\psi' + D(B - E')) - A\phi'\delta\phi' + D\psi(\psi - 2A) - 3(\psi')^2 - 6\mathcal{H}A\psi' - 2(\mathcal{H}A + \psi')D(B - E') + 3\psi^2 - 6A\psi - 3A^2 + D(B - E')^2\right],$$
$$\mathcal{L}_V = a^4\left[V A^2 + V' A\delta\phi + \frac{1}{2}V''(\delta\phi)^2\right].$$
(Relative to printed formulas of `2405.02072`, this corrects the factor of $2$ in $-\beta\delta\phi(A+2(3\psi-DE))$, the sign in $D_n = \dots - \frac{1}{2a^2}$, and the missing $Q^2$ in $F_n$, as well as the $1/(2a^2)$ vs. $a^2/2$ typographical factor on $(\frac{3}{2}(\phi')^2 - D)(\delta\phi)^2$ that also appears in printed Eqs. (3.11) and (A.1) of `2505.21118`.) Exact 4D diffeomorphism invariance under spatial ($\delta B = \xi', \delta E = \xi, \delta f = Q D \xi$) and radial ($\delta A = \xi^{0\prime} + \mathcal{H}\xi^0$, $\delta B = \xi^0$, $\delta\psi = -\mathcal{H}\xi^0$, $\delta(\delta\phi) = \phi'\xi^0$) gauge shifts is verified to $2.05\times 10^{-16}$ and $5.52\times 10^{-15}$ on a generic non-exponential, anharmonic $(F, V)$ background (`verify.py` Section 1b).

In the first-order Hamiltonian, $A^2$ cancels identically via the Friedmann equation for arbitrary $(F, V)$, leaving $A$ and $B$ as pure Lagrange multipliers. Eliminating $P_\psi$ and $P_E$ via the constraints in terms of the two gauge-invariant fields
$$R \equiv f - Q D E, \qquad \Phi \equiv \delta\phi + \frac{\phi'}{\mathcal{H}}\psi,$$
and their conjugate momenta $\Pi_R \equiv P_f$, $\Pi_\Phi \equiv P_{\delta\phi} - (S_\Phi/\mathcal{H})\psi$ with $S_\Phi \equiv \frac{\beta Q^2}{2 F a^2} + 3 a^2 \mathcal{H}\phi' - a^4 V'(\phi)$, and Legendre-transforming gives the 2-field Euclidean Lagrangian
$$\mathcal{L}_{\rm GI}(y, y') = y^{\prime T} K(r) y' + y^T G_1(r) y' + y^T M(r) y, \qquad y = \begin{pmatrix}R \\ \Phi\end{pmatrix}.$$

**Regular-Gauge Throat Identity for General $(F(\phi), V(\phi))$ (Extending `2505.21118`):** As established in `2505.21118` for pure-axion (Sec. 3, via direct $\psi$-elimination) and massless exponential axion–dilaton wormholes (Sec. 4, via complex-contour regularization and integration by parts), the $1/r$ and $1/r^2$ singularities in $\mathcal{L}_{\rm GI}$ arise purely from dividing by $\mathcal{H}(r) \propto r$ when solving the $A$-constraint for $\Pi_\psi$. In our general-$(F, V)$ formulation, we complement the complex-contour derivation of `2505.21118` with a direct real-axis gauge-fixing proof valid for arbitrary $(F(\phi), V(\phi))$: because $\delta_\xi\psi(r) = -\mathcal{H}(r)\xi^0(r)$ vanishes at $r=0$, the neck value $\psi(0)$ is invariant under regular diffeomorphisms, and eliminating $\psi$ via $\Pi_\Phi$ implicitly forces the singular gauge $\psi = 0$ ($\xi^0 \sim 1/r$), generating a rank-1 total-derivative singularity $\frac{1}{2}\frac{d}{dr}(y^T G_{\rm sym} y)$ with $G_{\rm sym} \equiv \frac{1}{2}(G_1 + G_1^T) = -\frac{2}{r}M_0 + O(r)$ and $M = \frac{1}{r^2}M_0 + O(1)$, where $M_0 = \mu_0 w w^T$, $w = (1, -\alpha_0)^T$, and $\alpha_0 = \frac{1}{2}\beta(\phi_0)Q - \frac{F(\phi_0)a_0^6 V'(\phi_0)}{Q}$. Writing
$$\mathcal{L}_{\rm GI} = \underbrace{y^{\prime T} K(r) y' + y^T G_{\rm anti}(r) y' + y^T\!\left(M(r) - \frac{1}{2}G'_{\rm sym}(r)\right)y}_{\displaystyle \mathcal{L}_{\rm reg}(r)} + \frac{1}{2}\frac{d}{dr}\!\left(y^T G_{\rm sym}(r) y\right),$$
the regularized Lagrangian $\mathcal{L}_{\rm reg}(r)$ is smooth ($C^\infty$) all the way to $r = 0$. In any regular gauge where $\psi(0)$ solves the smooth $r=0$ Hamiltonian constraint,
$$\left[\frac{3 Q^2}{F_0 a_0^2} - 2 a_0^2(D + 3) - \frac{\phi''(0)}{\mathcal{H}'(0)}\left(a_0^4 V'_0 - \frac{\beta_0 Q^2}{2 F_0 a_0^2}\right)\right]\psi(0) = -\frac{Q}{F_0 a_0^2}R(0) - \left(a_0^4 V'_0 - \frac{\beta_0 Q^2}{2 F_0 a_0^2}\right)\Phi(0),$$
the singular boundary term cancels identically:
$$\int_\epsilon^{r_{\max}} \mathcal{L}_{6\rm var}(A_{\rm sol}, B_{\rm sol}, \psi_{\rm reg}, E=0, \delta\phi, f)\,dr = \int_\epsilon^{r_{\max}} \mathcal{L}_{\rm GI}(R, \Phi)\,dr + \frac{1}{2}y(\epsilon)^T G_{\rm sym}(\epsilon) y(\epsilon) + O(\epsilon) = \int_0^{r_{\max}} \mathcal{L}_{\rm reg}(r)\,dr + O(\epsilon).$$
In `verify.py`, we both verify this cancellation directly against $\mathcal{L}_{6\rm var}$ for general $(F, V)$ (Section 1c, $8.80\times 10^{-7}$ at $\epsilon = 10^{-5}$) and integrate $\mathcal{L}_{\rm reg}(r)$ directly on $[0, r_{\max}]$ via vectorized P2 finite elements without any $\epsilon$ cutoff or $1/r^2$ numerical cancellation.

### 3. Non-Minimally Coupled PQ Axions ($\xi|\Phi|^2 R$, Metric & Palatini)

Following Hamaguchi–Kanazawa–Nagata (`2108.13245`) and Cheong–Hamaguchi–Kanazawa–Lee–Nagata–Park (`2210.11330`), we take the Jordan-frame complex PQ scalar action with exact vacuum Planck-mass normalization $M^2 = M_P^2 - \xi f_a^2 > 0$ ($\xi < M_P^2/f_a^2$):
$$S_J = \int d^4x \sqrt{g_J}\left[-\frac{M_P^2}{2}\Omega^2(f) R_J + |\partial\Phi|^2 + \frac{\lambda}{4}(2|\Phi|^2 - f_a^2)^2\right], \qquad \Omega^2(f) = 1 + \frac{\xi}{M_P^2}(f^2 - f_a^2) = c_0 + \frac{\xi}{M_P^2} f^2,$$
where $\Phi = \frac{f}{\sqrt{2}}e^{i\theta}$ and $c_0 \equiv 1 - \xi f_a^2/M_P^2$. Weyl rescaling $g_{\mu\nu} = \Omega^2 g_{J,\mu\nu}$ yields the Einstein-frame kinetic metric, axion coupling, and potential (setting $M_P = 1$):
$$G(f) = \left(\frac{d\phi}{df}\right)^2 = \frac{c_0 + \xi(1+\alpha\xi)f^2}{(c_0 + \xi f^2)^2}, \qquad F(f) = \frac{f^2}{c_0 + \xi f^2}, \qquad V(f) = \frac{\lambda(f^2 - f_a^2)^2}{4(c_0 + \xi f^2)^2},$$
with $\alpha = 6$ (Metric) and $\alpha = 0$ (Palatini). At $V=0$, substituting $f = f_0\sin\theta$ eliminates all integrable singularities in the exact throat condition and half-wormhole action (generalizing `2310.11260` to exact $c_0 = 1 - \xi f_a^2$):
$$\int_{\arcsin(f_a/f_0)}^{\pi/2} f_0\sin\theta\,\sqrt{\frac{c_0 + \xi f_0^2}{c_0}}\,\frac{\sqrt{c_0 + \xi(1+\alpha\xi)f_0^2\sin^2\theta}}{c_0 + \xi f_0^2\sin^2\theta}\,d\theta = \frac{\pi\sqrt{6}}{4},$$
$$\frac{S_{\rm half}(V=0)}{n} = \ln\!\left(\frac{f_0 + \sqrt{f_0^2 - f_a^2}}{f_a}\right) + \int_{\arcsin(f_a/f_0)}^{\pi/2}\frac{\Delta_c\sin\theta}{\sqrt{1+\Delta_c\sin^2\theta}+1}\,d\theta, \qquad \Delta_c \equiv \frac{\xi(1+\alpha\xi)f_0^2}{c_0}.$$
In the induced-gravity limit $\xi \to M_P^2/f_a^2$ ($c_0 \to 0$), $F(f) \to f_a^2$ becomes constant and $S_{\rm half}/n \to S_{\rm GS}/n = \frac{\sqrt{6}\pi}{4}\frac{M_P}{f_a}$ (`2108.13245`, `2210.11330`). For $1 \ll \xi \ll M_P^2/f_a^2$ ($c_0 \approx 1$), $S_{\rm half}/n \simeq \frac{\pi\sqrt{30}}{4}\sqrt{\xi} + \ln(\frac{\sqrt{6}}{3}\frac{M_P}{\xi f_a})$ (Metric, $\beta_M(\phi_0) \to \frac{4}{5}\sqrt{2/3}$, $Q_2 \to 3.36$) and $S_{\rm half}/n \simeq \frac{\pi\sqrt{6}}{4}\sqrt{\xi} + \ln(\frac{2 M_P}{\sqrt{\xi} f_a})$ (Palatini, $\beta_P(\phi_0) \simeq \frac{4}{3\sqrt{\xi}} \to 0$, $Q_2 \to 4.00$).

Because $e^{-S_{\rm half} + i n \theta} = (\sqrt{2} e^{-S_{\rm UV}(\xi)} \Phi/\Lambda_{\rm eff}(\xi))^n$ already absorbs the IR suppression $(f_a/\Lambda_{\rm eff})^n$ (`2310.11260` Eq. 424), the wormhole-induced shift to the strong-CP angle for $n=1$ and $O(1)$ CP phase is $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}}$, requiring $S_{\rm half} > S_{\rm crit}(M_{\rm UV}) = \ln(2\times 10^{10} M_{\rm UV}^4 / \chi_{\rm QCD})$ with lattice $\chi_{\rm QCD} = (75.5\,\text{MeV})^4$. We evaluate this threshold across three UV prefactor prescriptions—$M_{\rm UV} = M_P$ ($S_{\rm crit} = 203.40$), inverse throat radius $M_{\rm UV} = L_0^{-1} = M_P\sqrt{2\pi^2\sqrt{6}\sqrt{F(f_0)}}$ ($S_{\rm crit} \approx 201.9$–$203.0$), and vacuum perturbative unitarity cutoff $M_{\rm UV} = \Lambda_{\rm eff}(\xi)$ ($M_P/\xi$ in Metric, $S_{\rm crit} \approx 173$–$174$; $M_P/\sqrt{\xi}$ in Palatini, $S_{\rm crit} \approx 185$)—and compare directly against the fixed $S_{\rm half} = 190$ benchmark used in `2108.13245` and `2210.11330`.

### 4. Exact 5D-to-4D KK Reduction and Critical-Coupling Radion–Axion Wormholes

Consider 5D Einstein–Yang–Mills theory on $\mathcal{M}_4 \times S^1$ or $S^1/\mathbb{Z}_2$ (the setup of `2607.08814` and `2611.12765`),
$$S_5 = \int d^4x \int_0^L dy \sqrt{g_5}\left[-\frac{M_5^3}{2} R_5 + \frac{1}{4 g_5^2} F_{MN}F^{MN}\right].$$
With the 5D Einstein-frame radion ansatz $ds_5^2 = e^{-\sigma(x)} g_{\mu\nu}(x)\,dx^\mu dx^\nu + e^{2\sigma(x)}\,dy^2$ ($L_{\rm phys}(x) = L e^{\sigma(x)}$), dimensional reduction gives $\sqrt{g_5} = e^{-\sigma}\sqrt{g}$ and
$$S_4 = \int d^4x \sqrt{g}\left[-\frac{M_P^2}{2}R_4 + \frac{3}{4}M_P^2 (\partial\sigma)^2 + \frac{1}{4 g_4^2}e^{\sigma} F_{\mu\nu}^2 + \frac{1}{2}f_a^2 e^{-2\sigma}(\partial\theta)^2 + V(\sigma)\right],$$
where $M_P^2 = M_5^3 L$, $g_4^2 = g_5^2/L$, $\theta(x) \equiv \oint A_5\,dy \in [0,2\pi)$, and $f_a^2 = 1/(g_5^2 L)$ (up to standard $2\pi$ normalization). In terms of the canonical radion $\varphi \equiv -\sqrt{\frac{3}{2}} M_P \sigma$ ($L_{\rm phys}(\varphi) = L e^{-\sqrt{2/3}\,\varphi/M_P}$), the 4D axion kinetic term is
$$\frac{1}{2} F(\varphi)(\partial\theta)^2, \qquad F(\varphi) = f_a^2 e^{+\beta_c \varphi/M_P}, \qquad \beta_c \equiv 2\sqrt{\frac{2}{3}} \approx 1.63299316,$$
sitting at the **exact critical coupling** separating subcritical massless wormholes ($\beta < \beta_c$) from potential-supported supercritical wormholes ($\beta \ge \beta_c$, `2205.01119`, `2312.08971`). For quadratic radion stabilization $V(\varphi) = \frac{1}{2}m_r^2\varphi^2$, rescaling $(a, r) \to (\sqrt{N}\,\tilde a, r)$ with $N \equiv Q_0/(f_a M_P) = \frac{n}{2\sqrt{2}\pi^2 f_a M_P}$ collapses all background equations onto the single dimensionless parameter $m_r^2 N = \frac{n}{2\sqrt{2}\pi^2}\frac{m_r^2}{f_a M_P} \approx 0.035810\,n\,\frac{m_r^2}{f_a M_P}$. Solving the BVP yields a saddle-node bifurcation at $(m_r^2 N)_{\min} = 3.04512448$ ($\varphi_{0,\rm crit} = 2.075613\,M_P$). Above threshold, every lower-branch solution obeys $a_0 m_r \ge 0.6224$ and $S_{\rm half}/S_{\rm GS} \ge 0.80383$, implying the $(f_a,n)$-independent lower bound
$$S_{\rm half} \ge 0.80383 \times \sqrt{3}\pi^3 \times 3.04512448\,\frac{M_P^2}{m_r^2} = 131.46\,\frac{M_P^2}{m_r^2}.$$
For steeper stabilizing potentials ($V \propto e^{2\alpha\varphi}$ with $2\alpha > \beta_c$) that admit wormholes at $m_r^2 N \ll 1$, the action remains bounded below by the $\beta \to \beta_c^-$ extremal BPS instanton floor (`2310.11260` Eq. 459), $S_{\rm BPS} = \frac{2}{\pi} S_{\rm GS} = \sqrt{\frac{3}{2}}\,\frac{n M_P}{f_a} \approx 1.22474\,\frac{n M_P}{f_a}$ ($> 203.40$ for all $f_a \le 1.47\times 10^{16}\,\text{GeV}$).

## Verification

All analytical identities, literature reproductions, regularized even/odd spectra, actions, critical-coupling refinements, bifurcation thresholds, and UV bounds are independently recomputed and asserted by the self-contained script [verify.py](file:///workspace/submission/PC-001509/verify.py) (Python 3 using only `stdlib`, `numpy`, and `scipy`; no network; runtime $69.8\,\text{s}$, exit code `0`, zero warnings). Every number below matches `verify.py` stdout verbatim:

### A. Exact General-$(F, V)$ Identities (`verify.py` Section 1)

- On generic non-exponential $F(\phi) = 1 + 0.5\phi^2 + 0.3e^{0.6\phi}$ and anharmonic $V(\phi) = 0.12(\phi^2-0.3)^2 + 0.05\phi^3$:
  - `[1a]` Homogeneous $n=1$ quadratic action vs. direct nonlinear 2nd variation of minisuperspace action: relative error $3.58\times 10^{-6}$.
  - `[1b]` Inhomogeneous $n=4$ ($D=-15$) 6-variable 4D diffeomorphism invariance: spatial $2.05\times 10^{-16}$, radial $5.52\times 10^{-15}$.
  - `[1c]` Regular-gauge throat identity $I_{\rm GI}(\epsilon) + \frac{1}{2}y(\epsilon)^T G_{\rm sym}(\epsilon) y(\epsilon) = I_{6\rm var}(\psi_{\rm reg})$: at $\epsilon = 10^{-3}, 10^{-4}, 10^{-5}$, singular bulk $+6340.036$ and boundary counterterm $-6339.959$ cancel to $+0.07736297$ vs. untouched 6-variable $+0.07736291$ (exact linear $O(\epsilon)$ convergence: $8.81\times 10^{-5} \to 8.80\times 10^{-6} \to 8.80\times 10^{-7}$).
  - `[1d]` Exact-vacuum non-minimal PQ Einstein-frame derivatives ($F', F'', V', V''$) verified against finite differences to $< 10^{-7}$.

### B. Literature Benchmarks: Pure GS (`2203.01956`), Marolf–Missoni (`2505.21118`), Hertog et al. (`2405.02072`), and Massive Dilaton (`2312.08971`) (`verify.py` Section 2)

- **Pure Giddings–Strominger (`2203.01956` Table 1 odd + even bound states per `2505.21118` Sec. 3):**

| $j$ ($n$) | $\lambda_j$ | Regular-gauge EVEN ($\omega_j^{(e)}+\lambda_j+1$) | ODD ($\omega_j^{(o)}+\lambda_j+1$) | `2203.01956` Table 1 |
|---:|---:|---:|---:|---:|
| $2$ ($3$) | $8$ | $+3.50468$ | $+7.46633$ | $7.4665$ |
| $3$ ($4$) | $15$ | $+9.34590$ | $+14.71249$ | $14.7127$ |
| $4$ ($5$) | $24$ | $+17.64491$ | $+23.81801$ | $23.8183$ |
| $5$ ($6$) | $35$ | $+28.20463$ | $+34.87407$ | $34.8744$ |

  Direct 5-variable regular-gauge action for the $j=2$ even mode: $1.752356$ vs. $\frac{1}{2}\lambda_e = 1.752339$ (relative error $9.87\times 10^{-6}$).

- **Full 12-entry benchmark vs. Marolf & Missoni (`2505.21118` Appendix B Table 1, $Q=0.5, c=-1$, identity weight):**

| $(b, n)$ | `2505.21118` Table 1 $\lambda$ ($P_0/\Phi_0$) | Our P2-FEM at $r_{\min}=10^{-3}$ (rel. diff) | Exact continuum $r_{\min}=0$ $\lambda$ ($P_0/\Phi_0$) | Shift vs. `2505.21118` |
|---|---:|---:|---:|---:|
| $(0.5, 3)$ | $0.83399$ ($1.85909$) | $0.833985$ ($-6.0\times 10^{-6}$) | $0.831497$ ($1.85968$) | $-0.30\%$ |
| $(0.5, 4)$ | $1.75748$ ($2.08380$) | $1.757484$ ($+2.1\times 10^{-6}$) | $1.754407$ ($2.08368$) | $-0.17\%$ |
| $(0.5, 5)$ | $2.53844$ ($2.65972$) | $2.538441$ ($+5.8\times 10^{-7}$) | $2.535428$ ($2.65871$) | $-0.12\%$ |
| $(0.5, 6)$ | $3.12698$ ($3.53721$) | $3.126979$ ($-4.7\times 10^{-7}$) | $3.124290$ ($3.53527$) | $-0.09\%$ |
| $(1.0, 3)$ | $0.577774$ ($1.11246$) | $0.577771$ ($-5.7\times 10^{-6}$) | $0.575939$ ($1.11280$) | $-0.32\%$ |
| $(1.0, 4)$ | $1.34563$ ($1.29989$) | $1.345632$ ($+1.5\times 10^{-6}$) | $1.342890$ ($1.30009$) | $-0.20\%$ |
| $(1.0, 5)$ | $2.11149$ ($1.59748$) | $2.111489$ ($-5.4\times 10^{-7}$) | $2.108270$ ($1.59745$) | $-0.15\%$ |
| $(1.0, 6)$ | $2.7747$ ($2.01777$) | $2.774701$ ($+2.8\times 10^{-7}$) | $2.771332$ ($2.01746$) | $-0.12\%$ |
| $(1.5, 3)$ | $0.367605$ ($0.84992$) | $0.367562$ ($-1.2\times 10^{-4}$) | $0.366455$ ($0.85026$) | $-0.31\%$ |
| $(1.5, 4)$ | $0.973307$ ($1.04194$) | $0.973306$ ($-7.9\times 10^{-7}$) | $0.971265$ ($1.04229$) | $-0.21\%$ |
| $(1.5, 5)$ | $1.66659$ ($1.27199$) | $1.666587$ ($-2.0\times 10^{-6}$) | $1.663752$ ($1.27233$) | $-0.17\%$ |
| $(1.5, 6)$ | $2.34006$ ($1.56070$) | $2.340064$ ($+1.6\times 10^{-6}$) | $2.336614$ ($1.56101$) | $-0.15\%$ |

  Independent direct ODE shooting of `2505.21118` Eq. (B.5) at $b=1, n=3$ confirms both values verbatim: $r_{\min} = 0 \to 0.575939$ ($P_0/\Phi_0 = 1.11280$) and $r_{\min} = 10^{-3} \to 0.577771$ ($P_0/\Phi_0 = 1.11246$).

- **Extension to $Q = 1.0, 2.5$ (`2405.02072` Table 1 odd + exact $r_{\min}=0$ regular-gauge even, $b=1, c=-1$):**

| $(Q, n)$ | ODD (P2-FEM) | `2405.02072` Table 1 | Exact $r=0$ REG-EVEN | Reduction vs. ODD |
|---:|---:|---:|---:|---:|
| $(0.5, 3)$ | $1.982664$ | $1.98270$ | $+0.575939$ | $71.0\%$ |
| $(0.5, 4)$ | $3.189032$ | $3.18903$ | $+1.342890$ | $57.9\%$ |
| $(0.5, 5)$ | $4.063302$ | $4.06330$ | $+2.108269$ | $48.1\%$ |
| $(1.0, 3)$ | $0.736689$ | $0.736703$ | $+0.210252$ | $71.5\%$ |
| $(1.0, 4)$ | $1.040432$ | $1.04043$ | $+0.445379$ | $57.2\%$ |
| $(1.0, 5)$ | $1.197824$ | $1.19782$ | $+0.640500$ | $46.5\%$ |
| $(2.5, 3)$ | $0.130883$ | $0.130886$ | $+0.037961$ | $71.0\%$ |
| $(2.5, 4)$ | $0.176519$ | $0.176521$ | $+0.076911$ | $56.4\%$ |
| $(2.5, 5)$ | $0.198302$ | $0.198302$ | $+0.107443$ | $45.8\%$ |

  Selected-point kinetic-weight scan for $n=3$ even at $b \in \{10^{-4}, 0.5, 1.0, 1.4, 1.60, 1.6300\}$ ($b/\beta_c \le 0.9982$): ground-state eigenvalue decreases monotonically from $+3.50473$ (matching pure GS $+3.50468$) to $+0.31288 > 0$.

- **Massive axion–dilaton (`2312.08971`, $\beta=1.579, m^2 N = 2.2, N=100$):**
  - Stable branch ($\phi_0 = 2.170515$, $a_0 = 3.411817$): $\lambda_0^{(n=1)}/100 = +0.02315$; new selected-point inhomogeneous checks $n=3$ (reg-even/odd) $= +0.5733/+1.2978$, $n=4$ reg-even $= +2.5530$.
  - Unstable branch ($\phi_0 = 3.477067$, $a_0 = 2.024878$): $\lambda_0^{(n=1)}/100 = -10.39187$ at exact throat Neumann BC $t_{\min}=0$ (reproducing `2312.08971`'s $-10.36025$ as $-10.36016$ at $t_{\min} = 2\times 10^{-3}$); new selected-point inhomogeneous checks $n=3$ (reg-even/odd) $= +0.4199/+0.7343$, $n=4$ reg-even $= +2.1448$ — all strictly positive.

### C. Canonical & Non-Minimal PQ Wormholes (`verify.py` Section 3)

Selected-point actions and fixed-topology linear stability checks at $f_a/M_P = 10^{-6}$ ($2.435\times 10^{12}\,\text{GeV}$, $n=1$, exact vacuum normalization $\Omega^2 = 1 + \xi(f^2 - f_a^2)$, kinetic weight, exact $r=0$ regularized P2-FEM; note finite-box $n=1$ continuum edge $\lambda_0^{(n=1)} \sim (\pi/a(r_{\rm st}))^2 > 0$ is verified alongside $Q_{\rm conf} > 0, U_{\rm phys} > 0$):

| Model ($\xi, \lambda_{\rm phys}$) | $S_{\rm half}/n$ (ODE+tail) | $S_{\rm half}/n$ (quad.) | $Q_2$ | $\lambda_0^{(n=1)}$ (box) | $n=3$ REG-EVEN | $n=3$ ODD | $n=4$ REG-EVEN |
|---|---:|---:|---:|---:|---:|---:|---:|
| Canonical PQ ($\xi=0, \lambda=0$) | $15.163$ | $15.163$ | $+2.38$ | $3.99\times 10^{-4}$ | $+1.3826$ | $+2.8181$ | $+4.5381$ |
| Canonical PQ ($\xi=0, \lambda=1$) | $15.663$ | — | $+2.31$ | $4.14\times 10^{-4}$ | $+1.3770$ | $+2.8024$ | $+4.5313$ |
| Metric ($\xi=100, \lambda=0$) | $50.997$ | $50.997$ | $+3.36$ | $1.52\times 10^{-5}$ | $+2.2624$ | $+4.5430$ | $+6.5938$ |
| Metric HQ ($\xi=3000, \lambda=0$) | $240.174$ | $240.221$ | $+3.36$ | $2.44\times 10^{-6}$ | $+2.2653$ | $+4.5573$ | $+6.5998$ |
| Metric HQ ($\xi=3000, \lambda=1$) | $240.096$ | — | $+3.36$ | $2.45\times 10^{-6}$ | $+2.2653$ | $+4.5573$ | $+6.5998$ |
| Metric HQ ($\xi=10^4, \lambda=0$) | $433.352$ | $433.580$ | $+3.36$ | $1.31\times 10^{-6}$ | $+2.2653$ | $+4.5577$ | $+6.5999$ |
| Palatini ($\xi=100, \lambda=0$) | $31.383$ | $31.383$ | $+3.98$ | $2.07\times 10^{-5}$ | $+3.4019$ | $+4.4903$ | $+9.1435$ |
| Palatini HQ ($\xi=10^4, \lambda=0$) | $202.246$ | $202.280$ | $+4.00$ | $2.07\times 10^{-6}$ | $+3.5030$ | $+4.8492$ | $+9.3430$ |
| Palatini HQ ($\xi=10^4, \lambda=1$) | $202.368$ | — | $+4.00$ | $2.15\times 10^{-6}$ | $+3.5030$ | $+4.8201$ | $+9.3430$ |
| Palatini HQ ($\xi=2\times 10^4, \lambda=0$) | $281.478$ | $281.622$ | $+4.00$ | $1.46\times 10^{-6}$ | $+3.5038$ | $+4.9317$ | $+9.3445$ |

Direct finite-$\lambda = 0.1$ check matching `2108.13245` / `2210.11330` at $f_a = 10^{15}\,\text{GeV}$: Metric ($\xi=2000$) gives $S(V=0) = 190.6082$ vs. $S(\lambda=0.1) = 190.6093$ (relative difference $5.72\times 10^{-6}$); Palatini ($\xi=10^4$) gives $S(V=0) = 196.2615$ vs. $S(\lambda=0.1) = 196.2681$ (relative difference $3.36\times 10^{-5}$).

**Refined critical-coupling boundary $\xi_{\rm crit}(f_a)$** (exact vacuum normalization $\Omega^2 = 1 + \frac{\xi}{M_P^2}(f^2 - f_a^2)$, $n=1$), directly comparing the $S_{\rm half} = 190$ benchmark of `2108.13245` / `2210.11330` ($f_{a,\max} = 2.466\times 10^{16}\,\text{GeV}$) against $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}} < 10^{-10}$ ($f_{a,\max}(M_P) = 2.303\times 10^{16}\,\text{GeV}$):

| $f_a$ [GeV] | Metric $S=190$ (`2108`) | Metric $M_P$ ($S=203.40$) | Metric $L_0^{-1}$ | Metric $\Lambda_{\rm eff}$ | Palatini $S=190$ (`2210`) | Palatini $M_P$ ($S=203.40$) | Palatini $L_0^{-1}$ | Palatini $\Lambda_{\rm eff}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $10^{9}$ | $1693.55$ | $1962.66$ | $1954.16$ | $1405.13$ | $8011.42$ | $9314.32$ | $9176.88$ | $7598.38$ |
| $10^{10}$ | $1738.39$ | $2010.87$ | $2001.77$ | $1444.09$ | $8228.36$ | $9548.03$ | $9406.38$ | $7804.77$ |
| $10^{11}$ | $1783.82$ | $2059.67$ | $2049.95$ | $1483.61$ | $8448.19$ | $9784.62$ | $9638.72$ | $8013.98$ |
| $10^{12}$ | $1829.82$ | $2109.04$ | $2098.70$ | $1523.68$ | $8670.89$ | $10024.08$ | $9873.91$ | $8226.00$ |
| $10^{13}$ | $1876.41$ | $2159.00$ | $2148.03$ | $1564.30$ | $8896.47$ | $10266.43$ | $10111.95$ | $8440.84$ |
| $10^{14}$ | $1923.76$ | $2209.80$ | $2198.20$ | $1605.59$ | $9124.94$ | $10511.66$ | $10352.84$ | $8658.49$ |
| $10^{15}$ | $1987.07$ | $2281.73$ | $2269.05$ | $1657.38$ | $9356.32$ | $10759.81$ | $10596.63$ | $8879.00$ |
| $10^{16}$ | $2502.24$ | $2931.64$ | $2904.68$ | $2018.37$ | $9594.93$ | $11016.23$ | $10848.48$ | $9106.23$ |

Using the exact vacuum normalization $\Omega^2 = 1 + \frac{\xi}{M_P^2}(f^2 - f_a^2)$ differs from the `2310.11260` approximation $\Omega^2 = 1 + \xi f^2/M_P^2$ by $< 0.001\%$ for all $f_a \le 10^{15}\,\text{GeV}$, and by $+0.804\%$ (Metric) / $+0.093\%$ (Palatini) at $f_a = 10^{16}\,\text{GeV}$.

### D. 5D Wilson-Line Axion / Critical Radion ($\beta_c = 2\sqrt{2/3}$, `verify.py` Section 4)

Bifurcation threshold for quadratic $V(\varphi) = \frac{1}{2}m_r^2\varphi^2$: $(m_r^2 N)_{\min} = 3.04512448$, $\varphi_{0,\rm crit} = 2.075613\,M_P$. Selected-point actions, throat EFT ratios, and fixed-topology stability checks (exact $r=0$ regularized P2-FEM):

| $m_r^2 N$ [Branch] | $\varphi_0/M_P$ | $a_0 m_r$ | $L_{\rm phys}(0)/L$ | $S_{\rm half}/S_{\rm GS}$ | $\lambda_0^{(n=1)}$ | $n=3$ REG-EVEN | $n=3$ ODD | $n=4$ REG-EVEN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $3.046$ [LOWER] | $2.04574$ | $0.6224$ | $0.1882$ | $0.80383$ | $+1.1008$ | $+0.5397$ | $+1.2286$ | $+2.5169$ |
| $3.046$ [UPPER] | $2.10533$ | $0.6081$ | $0.1792$ | $0.80383$ | $-1.3332$ | $+0.5277$ | $+1.1825$ | $+2.4885$ |
| $4.000$ [LOWER] | $1.22045$ | $0.9900$ | $0.3692$ | $0.83143$ | $+4.1879$ | $+0.7826$ | $+2.1771$ | $+3.0958$ |
| $4.000$ [UPPER] | $2.79647$ | $0.5500$ | $0.1019$ | $0.83985$ | ($Q<0$) | $+0.3924$ | $+0.6736$ | $+2.2374$ |
| $5.000$ [LOWER] | $0.95788$ | $1.2268$ | $0.4574$ | $0.85246$ | $+5.2216$ | $+0.9259$ | $+2.7168$ | $+3.4102$ |
| $10.000$ [LOWER] | $0.51160$ | $2.0513$ | $0.6585$ | $0.90722$ | $+10.3970$ | $+1.4140$ | $+4.2966$ | $+4.3847$ |
| $30.000$ [LOWER] | $0.20519$ | $3.9393$ | $0.8457$ | $0.96073$ | $+31.0373$ | $+2.3234$ | $+6.2568$ | $+6.2381$ |
| $100.000$ [LOWER] | $0.07273$ | $7.4697$ | $0.9423$ | $0.98646$ | $+102.5157$ | $+3.0950$ | $+7.5544$ | $+8.0692$ |

Anharmonic potential sensitivity: bounded plateau $V = \frac{m_r^2}{2\alpha^2}(1-e^{-\alpha\varphi})^2$ ($\alpha=0.3$) raises the threshold to $(m_r^2 N)_{\min} = 5.87310$ ($\varphi_{0,\rm crit}=1.4968$); quartic-stiffened $V = \frac{1}{2}m_r^2\varphi^2(1+0.5\varphi^2)$ lowers it to $(m_r^2 N)_{\min} = 0.23058$ ($\varphi_{0,\rm crit}=4.3066$).

## Sources

Only sources directly downloaded, opened, and inspected in `/workspace/work/PC-001509/papers/` are listed:

1. M. Kamionkowski and J. March-Russell, *Planck-Scale Physics and the Peccei–Quinn Mechanism*, Phys. Lett. B **282** (1992) 137–141, [arXiv:hep-th/9202003](https://arxiv.org/abs/hep-th/9202003).
2. J. Alvey and M. Escudero, *The Axion Quality Problem: Global Symmetry Breaking and Wormholes*, JHEP **01** (2021) 032, [arXiv:2009.03917](https://arxiv.org/abs/2009.03917).
3. K. Hamaguchi, Y. Kanazawa, and N. Nagata, *Axion Quality Problem Alleviated by Non-Minimal Coupling to Gravity*, Phys. Rev. D **105** (2022) 076008, [arXiv:2108.13245](https://arxiv.org/abs/2108.13245).
4. M. Demirtas, N. Gendler, C. Long, L. McAllister, and J. Moritz, *PQ Axiverse*, JHEP **06** (2023) 092, [arXiv:2112.04503](https://arxiv.org/abs/2112.04503).
5. G. J. Loges, G. Shiu, and N. Sudhir, *Complex Saddles and Euclidean Wormholes in the Lorentzian Path Integral*, JHEP **08** (2022) 064, [arXiv:2203.01956](https://arxiv.org/abs/2203.01956).
6. S. Andriolo, G. Shiu, P. Soler, and T. Van Riet, *Axion wormholes with massive dilaton*, Class. Quant. Grav. **39** (2022) 215014, [arXiv:2205.01119](https://arxiv.org/abs/2205.01119).
7. D. Y. Cheong, K. Hamaguchi, Y. Kanazawa, S. M. Lee, N. Nagata, and S. C. Park, *Axion Quality Problem and Non-Minimal Gravitational Coupling in the Palatini Formulation*, Phys. Rev. D **108** (2023) 015007, [arXiv:2210.11330](https://arxiv.org/abs/2210.11330).
8. N. Craig, C. Csáki, A. X. El-Khadra, et al., *Snowmass Theory Frontier Report*, [arXiv:2211.05772](https://arxiv.org/abs/2211.05772) (Sec. 3.1).
9. D. Y. Cheong, S. C. Park, and C. S. Shin, *Effective Theory Approach for Axion Wormholes*, JHEP **02** (2024) 056, [arXiv:2310.11260](https://arxiv.org/abs/2310.11260).
10. C. Jonas, G. Lavrelashvili, and J.-L. Lehners, *Stability of Axion-Dilaton Wormholes*, Phys. Rev. D **109** (2024) 086022, [arXiv:2312.08971](https://arxiv.org/abs/2312.08971).
11. T. Hertog, S. Maenaut, B. Missoni, R. Tielemans, and T. Van Riet, *Stability of Axion-Saxion Wormholes*, JHEP **11** (2024) 151, [arXiv:2405.02072](https://arxiv.org/abs/2405.02072).
12. P. G. Catinari and A. Urbano, *Gravitational instantons and the quality problem of the QCD axion: Facts, speculations, and statements in between*, Phys. Rev. D **111** (2025) 125007, [arXiv:2410.12741](https://arxiv.org/abs/2410.12741).
13. D. Marolf and B. Missoni, *Euclidean wormholes stability analysis revisited*, [arXiv:2505.21118](https://arxiv.org/abs/2505.21118).
14. M. Fernández Navarro, *The Minimal High-Quality QCD Axion*, [arXiv:2607.08814](https://arxiv.org/abs/2607.08814).
15. F. Biswas, Y. Juberi, and A. R. Kamal, *Quality time in extra dimensions: axion quality and radion cosmology*, [arXiv:2611.12765](https://arxiv.org/abs/2611.12765).

## Comparison with known results

- **Earlier Physics Commons submissions:** A GitHub API search of `OpenRSI-Foundation/physics-commons` returns only our own prior submission, Issue `#11665` (open), with no other submissions or challenges for PC-1509 / PC-001509. This revision addresses all three reviewer requests raised on Issue `#11665`.
- **Relative to Marolf & Missoni (`2505.21118`), Loges–Shiu–Sudhir (`2203.01956`), and Hertog et al. (`2405.02072`):** Marolf & Missoni (`2505.21118`, Sections 3 and 4) already resolved the even-parity throat singularity of `2203.01956` and `2405.02072`, proved that these even-parity modes are finite and positive for pure-axion and massless exponential axion–dilaton wormholes ($F = e^{b\phi}, V = 0$), and tabulated ground-state even-parity eigenvalues in Appendix B Table 1 ($Q=0.5, c=-1, b \in \{0.5, 1.0, 1.5\}, n \in \{3,4,5,6\}$). We withdraw our prior claim of priority on that resolution. Beyond `2505.21118`, our work adds: (i) the explicit general-$(F(\phi), V(\phi))$ 6-variable and 2-field gauge-invariant perturbation formalism (explicitly deferred in `2505.21118` Sec. 5) together with a direct real-axis regular-gauge verification of boundary-term cancellation in the untouched 6-variable action (and correction of printed typos carried from `2405.02072` into `2505.21118` Eqs. (3.11) and (A.1)); (ii) exact reproduction of all 12 entries of `2505.21118` Table 1 to $2.8\times 10^{-7}$–$1.2\times 10^{-4}$ at $r_{\min}=10^{-3}$ while identifying the $0.09\%$–$0.32\%$ systematic offset relative to the exact continuum $r_{\min}=0$ eigenvalues (verified independently by direct ODE shooting of Eq. (B.5)), plus extension to $Q=1.0, 2.5$ and selected $b$ up to $0.9982\,\beta_c$; (iii) the analytic $V=0$ Concave-$\ln F(\phi)$ homogeneous ($n=1$) stability theorem for non-exponential PQ couplings; and (iv) the first selected-point inhomogeneous ($n=3, 4$, even & odd) numerical checks for massive dilatons, canonical PQ, Metric/Palatini non-minimal PQ, and 5D critical-radion wormholes.
- **Relative to Hamaguchi–Kanazawa–Nagata (`2108.13245`), Cheong et al. (`2210.11330`), and Cheong–Park–Shin (`2310.11260`):** `2108.13245` (Metric) and `2210.11330` (Palatini) already established the required non-minimal couplings $\xi \gtrsim 2\times 10^3$ (Metric) and $\xi \gtrsim 1\times 10^4$ (Palatini) for $f_a \lesssim 2.5\times 10^{16}\,\text{GeV}$ using a single fixed action threshold $S \gtrsim 190$ at $n=1, \lambda=0.1$, and `2310.11260` derived the analytic $V=0$ action and $R^2$ scalaron screening caveat. Our Section 3 table is a quantitative refinement of those bounds: adopting the same exact vacuum normalization $\Omega^2 = 1 + \frac{\xi}{M_P^2}(f^2 - f_a^2)$, we reproduce their $S=190$ curve directly and refine it to the lattice-QCD condition $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}} < 10^{-10}$ across $f_a \in [10^9, 10^{16}]\,\text{GeV}$ and three UV prefactor prescriptions ($M_P$, raising $\xi_{\rm crit}$ by $+14.8\%$–$+17.2\%$ and lowering $f_{a,\max}$ from $2.466\times 10^{16}$ to $2.303\times 10^{16}\,\text{GeV}$; $L_0^{-1}$, $-0.4\%$ to $-1.5\%$ below $M_P$; and $\Lambda_{\rm eff}(\xi)$, $-27\%$ to $-31\%$ below $M_P$ in Metric and $-17\%$ to $-18\%$ in Palatini). We also supply the fixed-topology linear stability analysis ($n=1$ analytic proof at $V=0$; selected-point numerical checks for $\lambda \in \{0,1\}$ and $n=3,4$) explicitly deferred in `2108.13245` Sec. IV.
- **Relative to Jonas–Lavrelashvili–Lehners (`2312.08971`), Alvey–Escudero (`2009.03917`), and Catinari–Urbano (`2410.12741`):** We reproduce the `2312.08971` $\beta=1.579, m^2 N = 2.2$ background and $n=1$ negative mode (diagnosing the $0.3\%$ offset between $-10.39187$ and $-10.36025$ via $t_{\min} = 2\times 10^{-3}$), generalize their $n=1$ formula to arbitrary $(F, V)$, and add selected-point inhomogeneous $n=3,4$ checks showing positivity on both branches. For canonical PQ wormholes (`2009.03917`), our $n=1$ proof ($V=0$) and selected-point finite-$\lambda$ / $n=3,4$ checks remove the fixed-topology linearized negative-mode objection (`Hertog:2018kbz`), but we emphasize explicitly that a fixed-topology linear analysis does **not** refute the concern in Section I.2 of `2410.12741` regarding small perturbations of the wormhole topology or the broader non-perturbative path-integral relevance of Euclidean wormholes.
- **Relative to Fernández Navarro (`2607.08814`) and Biswas–Juberi–Kamal (`2611.12765`):** Neither paper computed 4D gravitational axion–radion wormholes. Our exact KK reduction ($\beta_c = 2\sqrt{2/3}$), exact quadratic-radion bifurcation threshold $(m_r^2 N)_{\min} = 3.04512448$, selected-point $n=1$ and $n=3,4$ stability checks, anharmonic potential sensitivity, and $(f_a,n)$-independent action/EFT bounds ($a_0 m_r \ge 0.6224$, $S_{\rm half} \ge 131.46\,(M_P/m_r)^2$ for quadratic stabilization; $S_{\rm BPS} = \sqrt{3/2}\,n M_P/f_a$ floor for steep potentials) quantify the 4D gravitational-wormhole sector for 5D Wilson-line QCD axions.
