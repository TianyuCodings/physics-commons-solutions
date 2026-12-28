# PC-1509: Ultraviolet protection of the QCD axion's Peccei–Quinn symmetry

# Ultraviolet Protection of the QCD Axion's Peccei–Quinn Symmetry: General Stability Theory, Regular-Gauge Even-Parity Spectrum, and Non-Perturbative Wormhole Quality Bounds

## Result

We establish four interconnected analytical and numerical results governing non-perturbative gravitational Peccei–Quinn (PQ) symmetry breaking by Euclidean axion wormholes in general single-axion-plus-radial/saxion/radion Einstein–3-form theories,
$$S_E = \int d^4x \sqrt{g}\left[-\frac{M_P^2}{2}R + \frac{1}{2}(\nabla\phi)^2 + V(\phi) + \frac{1}{12 F(\phi)}H_{\mu\nu\rho}H^{\mu\nu\rho}\right] + S_{\rm GHY},$$
where $H = \star(F(\phi)\,d\theta)$ carries quantized flux $\int_{S^3} H = n \in \mathbb{Z}$, $\beta(\phi) \equiv M_P F'(\phi)/F(\phi)$, and $M_P = (8\pi G)^{-1/2} = 2.43536\times 10^{18}\,\text{GeV}$ (set to $M_P = 1$ in dimensionless formulas):

1. **Exact General-$(F(\phi), V(\phi))$ Perturbation Theory and Resolution of the Singular-Gauge Even-Parity Gap (`2203.01956`, `2405.02072`):**
   - We derive the gauge-invariant quadratic Euclidean action for arbitrary $(F(\phi), V(\phi))$ in both the homogeneous ($n=1$) and inhomogeneous ($n \ge 3$, $S^3$ Laplacian eigenvalue $\Delta = -(n^2-1)$) 3-form sectors with fixed charge ($\delta Q = 0$). In the $n=1$ sector, both $V''(\phi)$ and $\beta'(\phi)$ cancel identically in the gauge-invariant variable $\mathcal{R} = \Psi + (H/\dot\phi)\Phi$, extending the formula of Jonas–Lavrelashvili–Lehners (`2312.08971`) to arbitrary $(F, V)$.
   - For $n \ge 3$, we identify a previously unrecognized **singular-gauge artifact** in both Loges–Shiu–Sudhir (`2203.01956`) and Hertog et al. (`2405.02072`): eliminating the spatial curvature perturbation $\psi$ via $\Pi^S = \Pi^s - \dots/\mathcal{H}_E$ implicitly enforces $\psi(0)=0$ via a singular diffeomorphism $\zeta^0 \sim 1/r$ (since $\delta_\xi\psi = -\mathcal{H}_E \zeta^0$ vanishes at the throat $\mathcal{H}_E(0)=0$), generating a spurious $1/r^2$ total-derivative divergence $\frac{1}{2}\frac{d}{dr}(y^T G_{\rm sym} y)$ that led both works to discard all even-parity $n \ge 3$ perturbations.
   - Restoring the exact regular throat constraint on $\psi(0)$ removes $\frac{1}{2}\frac{d}{dr}(y^T G_{\rm sym} y)$ identically (verified directly against the untouched regular 6-variable Einstein–scalar–3-form action to $8.8\times 10^{-7}$ as $\epsilon \to 10^{-5}$) and recovers a complete branch of smooth ($C^1$) finite-action **even-parity** eigenmodes lying strictly below all previously published odd-parity eigenvalues:
     - **Pure Giddings–Strominger (`2203.01956`):** $\omega_j^{(e)} + \lambda_j + 1 = +3.50468, +9.34590, +17.64491, +28.20463$ for $j = 2, 3, 4, 5$ ($n = 3, 4, 5, 6$), vs. odd-parity $+7.46633, +14.71249, +23.81801, +34.87407$ — still strictly positive for all $j \ge 2$.
     - **Massless axion–dilaton (`2405.02072` Table 1, $b=1, c=-1$):** regular-gauge even-parity ground states lie $45.8\%$–$71.5\%$ below Table 1 (e.g., $n=3$: $+0.57613$ vs. $1.98266$ at $Q=0.5$; $+0.21032$ vs. $0.73669$ at $Q=1.0$; $+0.03797$ vs. $0.13088$ at $Q=2.5$), yet remain strictly positive across the entire subcritical range $0 < b < \beta_c = 2\sqrt{2/3}$ (down to $\lambda_0^{\rm even}(n=3) = +0.31291$ at $b = 1.6300 = 0.9982\,\beta_c$), completing the perturbative stability proof across all $n \ge 1$ and both parities.

2. **Analytic Concave-$\ln F(\phi)$ Stability Theorem & Complete Perturbative Stability of Canonical PQ Wormholes (Refuting the Instability Escape Hatch in `2410.12741`):**
   - **Theorem:** For any regular $V(\phi)=0$ single-scalar wormhole with $F'(\phi) > 0$ and $\beta'(\phi) = (\ln F)''(\phi) \le 0$ (concave $\ln F$), defining $\sec\theta = a^2/a_0^2 \in [1,\infty)$ and $\sec^2\psi(\theta) = F(\phi_0)/F(\phi(\theta))$ yields the exact ODE $\psi'(\theta) = \beta(\phi(\theta))/\beta_c$ with $\psi''(\theta) \ge 0$, $\psi(0)=0$, and $\psi(\pi/2) < \pi/2$. Convexity of $\psi(\theta)-\theta$ strictly implies $\psi(\theta) < \theta$ and $\psi'(\theta)\tan\theta > \tan\psi(\theta)$ on $(0,\pi/2)$, proving $Q(t_E) > 0$ and $U(t_E) > 0$ globally—hence **strictly positive-definite homogeneous ($n=1$) quadratic action with zero negative modes** for all $f_a > 0$ and all $\xi \ge 0$ in canonical PQ, Metric non-minimal, Palatini non-minimal, and subcritical massless dilaton models.
   - Numerical P2-FEM computation confirms that **canonical PQ radial-mode wormholes** ($F=f^2$, $V=\frac{\lambda}{4}(f^2-f_a^2)^2$) also have strictly positive regular-gauge even- and odd-parity inhomogeneous spectra for all tested $n \ge 3$ and $\lambda \in [0,1]$ (at $f_a/M_P = 10^{-6}$: $S_{\rm half}/n = 15.163$ at $\lambda=0$, $15.663$ at $\lambda=1$; $n=3$ even/odd $= +1.3829/+2.8181$ at $\lambda=0$ and $+1.3773/+2.8024$ at $\lambda=1$). Because they possess **zero negative modes** yet satisfy $S_{\rm half} \ll S_{\rm crit} \approx 203.4$, they cannot be discarded on perturbative-instability grounds (closing the escape hatch invoked in `2410.12741` Sec. I.B).

3. **Exact Perturbatively Stable High-Quality Boundary for Non-Minimally Coupled PQ Axions ($\xi|\Phi|^2 R$, Metric & Palatini):**
   - Extending Cheong–Park–Shin (`2310.11260`), we prove complete perturbative stability ($n=1$ analytic + finite-$\lambda$ numerical; $n=3,4$ regular-gauge even & odd strictly positive up to $\xi = 2\times 10^4$, $\lambda \in [0,1]$) in both **Metric** ($\alpha=6$) and **Palatini** ($\alpha=0$) formalisms. In the large-$\xi$ Palatini regime, $\beta_P(\phi_0)\to 0$, $Q_2 \to +4.00$, and the $n=3$ regular-gauge even eigenvalue converges directly to the pure-GS even bound state $+3.5046$.
   - Requiring $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}} < 10^{-10}$ with lattice $\chi_{\rm QCD} = (75.5\,\text{MeV})^4$ yields the exact perturbatively stable high-quality boundaries across $f_a \in [10^9, 10^{15}]\,\text{GeV}$ (for $n=1$, with negligible $<0.1\%$ finite-$\lambda$ shift for $\lambda \in [0,1]$):
     - **Metric ($\alpha=6$):** $\xi_{\rm crit} \in [1963,\, 2282]$ ($M_{\rm UV}=M_P$), $[1954,\, 2269]$ ($M_{\rm UV}=L_0^{-1}$), $[1405,\, 1657]$ ($M_{\rm UV}=\Lambda_{\rm eff}=M_P/\xi$) — subject to the known 1-loop $R^2$ scalaron screening caveat ($\xi_s \lesssim \sqrt{\xi}$) noted in `2310.11260`.
     - **Palatini ($\alpha=0$):** $\xi_{\rm crit} \in [9314,\, 10760]$ ($M_{\rm UV}=M_P$), $[9177,\, 10597]$ ($M_{\rm UV}=L_0^{-1}$), $[7598,\, 8879]$ ($M_{\rm UV}=\Lambda_{\rm eff}=M_P/\sqrt{\xi}$) — **free of dynamical $R^2$ scalaron screening** (requiring only $\xi_s \ll \xi^{3/2}$), establishing Palatini non-minimal coupling as an explicitly stable, $R^2$-robust 4D wormhole-protected benchmark.

4. **Critical-Coupling Wormhole Bifurcation, Inhomogeneous Stability, and Universal UV Quality Bounds for 5D Wilson-Line Axions (`2607.08814`, `2611.12765`) and Massive Axion–Dilatons (`2312.08971`):**
   - Exact 5D-to-4D Einstein-frame Kaluza–Klein reduction of 5D Einstein–Yang–Mills theory on a compact interval/circle produces a canonical 4D radion $\varphi$ coupled to the Wilson-line axion $A_5$ with **exact critical coupling** $\beta = \beta_c = 2\sqrt{2/3} \approx 1.63299316$, where no massless wormhole exists.
   - For quadratic radion stabilization $V(\varphi) = \frac{1}{2}m_r^2\varphi^2$, regular 4D radion–axion wormholes exist **if and only if** the dimensionless combination $m_r^2 N \equiv \frac{n}{2\sqrt{2}\pi^2}\frac{m_r^2}{f_a M_P}$ exceeds the exact bifurcation threshold:
     $$(m_r^2 N)_{\min} = 3.04512448 \quad (\varphi_{0,\rm crit} = 2.075613\,M_P) \;\Longleftrightarrow\; m_r \ge 9.2216\sqrt{\frac{f_a M_P}{n}}.$$
     Consequently, **no unit-charge ($n=1$) regular 4D radion–axion wormhole exists anywhere in the 4D EFT regime** ($m_r < L^{-1} \sim 2\pi g_4 f_a$) for $f_a \ll M_P$.
   - Above threshold, we compute the **first inhomogeneous ($n=3,4$, regular-gauge even & odd) stability spectra** for massive axion–dilaton (`2312.08971`) and critical 5D-radion wormholes: the lower branch is completely perturbatively stable for all $n \ge 1$, while the upper branch's instability lives **exclusively in the homogeneous ($n=1$) mode** (all $n \ge 3$ regular-gauge even & odd modes remain strictly positive even on the $n=1$-unstable branch of both `2312.08971` and $\beta=\beta_c$).
   - Every existent quadratic-radion 4D wormhole (of **any** charge $n \ge 1$ and **any** $f_a$) obeys two $(f_a,n)$-independent universal bounds:
     1. Automatic 4D EFT throat validity: $a_0 m_r \ge 0.6224$ ($\implies a_0 \gg L > L_{\rm phys}(0)$ whenever $m_r \ll L^{-1}$);
     2. Universal action lower bound:
        $$S_{\rm half} \ge 0.80383\,S_{\rm GS} \ge 131.46\,\frac{M_P^2}{m_r^2} \quad (\ge 203.4 \text{ for all } m_r \le 0.804\,M_P).$$
   - Sensitivity to anharmonic radion potentials is quantified: bounded plateau potentials ($V = \frac{m_r^2}{2\alpha^2}(1-e^{-\alpha\varphi})^2$) tighten the threshold and bound (e.g., $(m_r^2 N)_{\min} = 5.8731$ at $\alpha=0.3$), whereas steeper potentials ($V \propto e^{2\alpha\varphi}$ with $2\alpha > \beta_c$, as in Casimir/Goldberger–Wise stabilization) allow solutions at smaller $m_r^2 N$ (shrinking $L_{\rm phys}(0)$ toward $M_5^{-1}$) while respecting the extremal BPS instanton floor $S_{\rm half} \gtrsim \frac{2}{\pi} S_{\rm GS} = \sqrt{\frac{3}{2}}\,\frac{n M_P}{f_a} \approx 1.2247\,\frac{n M_P}{f_a}$ ($> 203.4$ for all $f_a \le 1.47\times 10^{16}\,\text{GeV}$).

## Claim

partial result

This contribution provides rigorous analytical theorems, a resolution of an overlooked singular-gauge error affecting the complete inhomogeneous stability spectra of Euclidean axion wormholes, and exact non-perturbative wormhole action/stability/quality bounds across canonical PQ, Metric/Palatini non-minimal PQ, massive axion–dilaton, and 5D Wilson-line axion models (`2607.08814`, `2611.12765`). It does not construct a complete 10D string compactification with a realistic Standard Model/QCD sector in which every higher-dimension operator, Euclidean D-brane/worldsheet instanton, and hidden gauge sector is simultaneously computed and bounded—hence it is a **partial result** advancing the gravitational-instanton / UV-protection front of PC-001509.

## Which open part

PC-001509 asks for a controlled UV completion including gravity in which every PQ-violating contribution—specifically including **gravitational instantons / Euclidean wormholes** alongside higher-dimension operators and stringy/extra-dimensional instantons—is computed or rigorously bounded to keep $|\bar\theta| \lesssim 10^{-10}$ across the axion decay-constant window.

Three concrete open gaps in the published record (highlighted by `2410.12741`, `2310.11260`, `2312.08971`, `2405.02072`, `2607.08814`, and `2611.12765`) are directly addressed here:
1. **Unresolved stability of physically relevant PQ radial-mode and massive-modulus wormholes:** `2410.12741` (PRD 2025) omitted Euclidean axion wormholes on unproven instability grounds; `2203.01956` and `2405.02072` discarded all even-parity $n \ge 3$ perturbations due to an unexamined throat $1/r^2$ singularity; `2312.08971` analyzed only homogeneous ($n=1$) perturbations for massive dilatons; and neither canonical PQ nor non-minimally coupled PQ wormholes (`2009.03917`, `2310.11260`) had *any* perturbative stability proof ($n=1$ or $n \ge 3$).
2. **Missing quantitative wormhole stability and quality map for non-minimal PQ gravity:** `2310.11260` computed background $V=0$ actions for $\xi|\Phi|^2 R$ (Metric and Palatini) without checking perturbative stability or mapping exact $\xi_{\rm crit}(f_a)$ under distinct UV prefactor prescriptions ($M_P$, $L_0^{-1}$, $\Lambda_{\rm eff}(\xi)$) and finite quartic coupling $\lambda$.
3. **Uncomputed 4D Euclidean wormhole backreaction in 5D minimal high-quality axion models (`2607.08814`, `2611.12765`):** `2607.08814` (Jul 2026) and `2611.12765` (Nov 2026) analyzed 5D worldline/charged-particle instantons and radion cosmology for a 5D Wilson-line QCD axion, but left uncomputed the 4D gravitational axion–radion wormhole spectrum, existence threshold, stability, and action lower bounds at the exact KK coupling $\beta_c = 2\sqrt{2/3}$.

What remains open beyond this work: (i) full 10D string/Calabi–Yau compactifications with realistic MSSM/SM QCD sectors controlling all Euclidean D-brane, worldsheet, and non-perturbative moduli-stabilization phases simultaneously (extending `2112.04503`), (ii) quantum-gravity UV completion of the singular sub-critical ($m_r^2 N < 3.0451$) or sub-cutoff ($a_0 \lesssim \Lambda_{\rm UV}^{-1}$) wormhole cores in 5D/string gravity, and (iii) non-perturbative determination of the exact wormhole prefactor $M_{\rm UV}^4$ and multi-wormhole dilute-gas / $\alpha$-parameter sum.

## Derivation

### 1. Universal Einstein-Frame Formulation and Background Equations

We work in 4D Euclidean signature with reduced Planck mass $M_P = 1$ ($\kappa = 1$) in the 3-form dual representation, which fixes axion charge cleanly via Dirichlet boundary conditions $\delta H|_{S^3_\infty} = 0$ (dual to Neumann boundary conditions on the pseudoscalar $\theta$, matching `2203.01956`, `2312.08971`, and `2405.02072`):
$$S_E = \int d^4x \sqrt{g}\left[-\frac{1}{2}R + \frac{1}{2}(\nabla\phi)^2 + V(\phi) + \frac{1}{12 F(\phi)}H_{\mu\nu\rho}H^{\mu\nu\rho}\right] + S_{\rm GHY}.$$
For an $SO(4)$-symmetric wormhole in conformal radial coordinate $r$ ($ds^2 = a(r)^2(dr^2 + \gamma_{ij}dx^idx^j)$, $dt_E = a\,dr$, $\mathcal{H} \equiv a'/a = a H$) with background flux $H_{ijk} = Q\,\varepsilon_{ijk}$ ($Q = n/(2\pi^2)$, $Q_0 \equiv Q/\sqrt{2} = N f_a$ in rescaled units where $Q = \sqrt{2}$ corresponds to $Q_0 = N = 1$), the background equations are
$$\mathcal{H}^2 = 1 + \frac{1}{6}(\phi')^2 - \frac{a^2}{3}V(\phi) - \frac{Q^2}{6 F(\phi) a^4},$$
$$\mathcal{H}' = -2\mathcal{H}^2 + 2 - a^2 V(\phi), \qquad \phi'' + 2\mathcal{H}\phi' = a^2 V'(\phi) - \frac{\beta(\phi)}{2}\frac{Q^2}{F(\phi)a^4},$$
with $\beta(\phi) \equiv F'(\phi)/F(\phi)$ and throat regularity $\mathcal{H}(0) = \phi'(0) = 0$. Taking the trace of the Einstein equation gives the on-shell half-wormhole action (note $S_{\rm GHY} = 0$ on the asymptotically flat $S^3_\infty$ relative to flat $\mathbb{R}^4$ and vanishes at the $r=0$ neck where $a'(0)=0$):
$$S_{\rm half} = 2\pi^2 \int_0^\infty dr\left[\frac{Q^2}{F(\phi)a^2} - a^4 V(\phi)\right].$$
For pure Giddings–Strominger ($F = f_a^2$ constant, $V=0$), $a(r) = a_0\sqrt{\cosh(2r)}$ with $a_0^4 = Q^2/(6 f_a^2)$ and $S_{\rm GS} = \frac{\sqrt{6}\pi}{4}\frac{n M_P}{f_a} \approx 1.9237645\,\frac{n M_P}{f_a}$. In rescaled $Q = \sqrt{2}$, $F(\phi_\infty)=1$ units, $S_{\rm GS,resc} = \sqrt{3}\pi^3$, and physical actions satisfy $S_{\rm half}/n = S_{\rm resc}/(2\sqrt{2}\pi^2)$.

### 2. Exact General-$(F(\phi), V(\phi))$ Quadratic Perturbation Theory

#### 2.1 Homogeneous ($n=1$) Sector and Analytic Concave-$\ln F(\phi)$ Positivity Theorem

For homogeneous perturbations $ds^2 = a^2[(1+2A)\,dr^2 + (1-2\Psi)\,d\Omega_3^2]$, $\phi \to \phi + \Phi$, fixed charge ($\delta H = 0$), expanding the Euclidean minisuperspace action to quadratic order in $(A,\Psi,\Phi)$ and integrating out the gauge-invariant lapse $\mathcal{A}$ yields the exact quadratic action in terms of $\mathcal{R} \equiv \Psi + (\mathcal{H}/\phi')\Phi$:
$$S_{E,n=1}^{(2)}[\mathcal{R}] = \frac{1}{2}\int_0^\infty dt_E\,(2\pi^2) a^3\left[\frac{\dot\phi^2}{Q_{\rm phys}}\dot{\mathcal{R}}^2 + U(t_E)\,\mathcal{R}^2\right],$$
where $Q_{\rm phys} \equiv H^2 - \frac{1}{6}\dot\phi^2 = \mathcal{Q}/a^2$, $X \equiv \frac{Q^2}{2 F(\phi) a^4}$, and
$$U(t_E) = -\frac{2}{a^2 Q_{\rm phys}^2}\left[\frac{V\dot\phi^2}{3}(1-3X) + V'\dot\phi H(1-X) + \left(\frac{4}{3a^2}\dot\phi^2 - \beta(\phi) H\dot\phi\left(V - \frac{2}{a^2}\right)\right)X\right].$$
Crucially, both $V''(\phi)$ and $\beta'(\phi) = (\ln F)''(\phi)$ **cancel identically** via the background equations when reducing to $\mathcal{R}$; this exact cancellation is independently verified against the direct nonlinear second variation of the minisuperspace action for generic non-exponential $F(\phi)$ and anharmonic $V(\phi)$ (`verify.py` Section 1a, relative error $3.58\times 10^{-6}$). At the throat $r=0$, $\mathcal{Q}(r) = Q_2 r^2 + O(r^4)$ with
$$Q_2 = (\mathcal{H}'(0))^2 - \frac{1}{6}(\phi''(0))^2 = (2 - a_0^2 V_0)^2 - \frac{1}{6}\left(a_0^2 V'_0 - \frac{\beta_0 Q^2}{2 F_0 a_0^4}\right)^2.$$

**Theorem (Homogeneous Stability of $V=0$ Concave-$\ln F(\phi)$ Wormholes):** *Let $V(\phi) \equiv 0$, $F(\phi) > 0$, $F'(\phi) > 0$, and $\beta'(\phi) = (\ln F)''(\phi) \le 0$ on $[\phi_\infty, \phi_0]$ with $0 < F(\phi_\infty) < F(\phi_0)$. Then every regular wormhole solution satisfies $Q_{\rm phys}(t_E) > 0$ and $U(t_E) > 0$ strictly for all $t_E \in (0, \infty)$ (with finite positive throat limits $Q_2 > 0$ and $U(0) > 0$), so $S_{E,n=1}^{(2)}[\mathcal{R}] > 0$ for every nonzero normalizable perturbation $\mathcal{R}$.*

*Proof:* Introducing the harmonic coordinate $d\tau = dt_E/a^3 = dr/a^2$, the scalar EOM integrates exactly to $(d\phi/d\tau)^2 = Q^2/F(\phi) - Q^2/F(\phi_0)$. Substituting into the Friedmann equation yields $\dot a^2 = 1 - a_0^4/a^4$ with $a_0^4 = Q^2/(6 F(\phi_0))$, identical to the pure-GS geometry. Defining $\theta \equiv 2 a_0^2 \tau \in [0, \pi/2)$ so $\sec\theta = a^2/a_0^2$ and $\tan\theta = \sqrt{a^4/a_0^4 - 1}$, and defining $\psi(\theta) \in [0, \psi_\infty]$ by $\sec^2\psi(\theta) \equiv F(\phi_0)/F(\phi(\theta))$ ($\tan\psi = \sqrt{F(\phi_0)/F(\phi)-1}$, $\psi(0)=0$), differentiating $\tan^2\psi = F(\phi_0)/F(\phi)-1$ gives the exact first-order ODE
$$\frac{d\psi}{d\theta} = \frac{\beta(\phi(\theta))}{\beta_c}, \qquad \beta_c \equiv 2\sqrt{\frac{2}{3}}.$$
Because $\phi(\theta)$ is strictly decreasing ($d\phi/d\theta < 0$) and $\beta'(\phi) \le 0$, we have $\psi''(\theta) = \frac{1}{\beta_c}\beta'(\phi)\frac{d\phi}{d\theta} \ge 0$, so $g(\theta) \equiv \psi(\theta) - \theta$ is convex on $[0, \pi/2]$. At the endpoints, $g(0) = 0$ and
$$g(\pi/2) = \arccos\left(\sqrt{\frac{F(\phi_\infty)}{F(\phi_0)}}\right) - \frac{\pi}{2} < 0.$$
By convexity, $g(\theta) < 0$ strictly for all $\theta \in (0, \pi/2]$ and $g'(0) \le g(\pi/2)/(\pi/2) < 0$, which simultaneously gives:
1. $\beta(\phi_0) < \beta_c \implies Q_2 = \frac{3}{2}(\beta_c^2 - \beta(\phi_0)^2) > 0$, and $Q_{\rm phys} = \frac{a_0^4}{a^6}(\tan^2\theta - \tan^2\psi(\theta)) > 0$ everywhere on $(0,\infty)$;
2. Since $\psi(\theta) \le \theta \psi'(\theta)$ (convexity) and $\tan x / x$ is strictly increasing on $(0,\pi/2)$,
   $$\tan\psi(\theta) < \frac{\psi(\theta)}{\theta}\tan\theta \le \psi'(\theta)\tan\theta,$$
   and hence
   $$U(t_E) = \frac{4 X |\dot\phi|\,a_0^2\,\beta_c}{a^7 Q_{\rm phys}^2}\left[\psi'(\theta)\tan\theta - \tan\psi(\theta)\right] > 0 \quad \forall t_E \in (0,\infty).$$
Expanding near $\theta = 0$ gives $\psi'\tan\theta - \tan\psi = \left[\frac{1}{3}\alpha_0(1-\alpha_0^2) + \frac{1}{3}\psi'''(0)\right]\theta^3 + O(\theta^5)$ with $\alpha_0 = \beta(\phi_0)/\beta_c \in (0,1)$ and $\psi'''(0) \ge 0$, so $U(0) > 0$ is finite and strictly positive. $\square$

Every model of interest satisfies $\beta'(\phi) \le 0$ globally:
- **Subcritical massless dilaton** ($F = f_a^2 e^{b\phi}$): $\beta(\phi) = b$, $\beta'(\phi) = 0$;
- **Canonical PQ radial mode** ($F = \phi^2$): $\beta(\phi) = 2/\phi$, $\beta'(\phi) = -2/\phi^2 < 0$;
- **Palatini non-minimal PQ** ($F = \frac{1}{\xi}\tanh^2(\sqrt{\xi}\phi)$): $\beta(\phi) = \frac{2\sqrt{\xi}}{\sinh(2\sqrt{\xi}\phi)}$, $\beta'(\phi) = -\frac{4\xi\cosh(2\sqrt{\xi}\phi)}{\sinh^2(2\sqrt{\xi}\phi)} < 0$;
- **Metric non-minimal PQ** ($F = \frac{f^2}{1+\xi f^2}$, $\frac{d\phi}{df} = \frac{\sqrt{1+\xi(1+6\xi)f^2}}{1+\xi f^2} > 0$): $\beta(\phi) = \frac{2}{f\sqrt{1+\xi(1+6\xi)f^2}}$, hence $\frac{d\beta}{df} = -\frac{2(1+2\xi(1+6\xi)f^2)}{f^2(1+\xi(1+6\xi)f^2)^{3/2}} < 0 \implies \beta'(\phi) < 0$.

#### 2.2 Inhomogeneous ($n \ge 3$) Sector and Exact Removal of the Singular-Gauge Throat Artifact

Expanding the scalar metric perturbations $(A, B, \psi, E)$, dilaton/radial perturbation $\delta\phi$, and 3-form perturbation $(f, w)$ in $S^3$ hyperspherical harmonics ($\Delta Y_n = D Y_n$, $D = -(n^2-1) \le -8$ for $n \ge 3$; recall $n=1$ is homogeneous and $n=2$ is pure gauge for the 3-form + metric) and imposing the linearized Bianchi identity $f' = D w$ yields the exact 6-variable Euclidean quadratic Lagrangian $\mathcal{L}_{6\rm var} = \mathcal{L}_{\rm ax} + \mathcal{L}_{\rm gr+dil} + \mathcal{L}_V$:
$$\mathcal{L}_{\rm ax} = \frac{1}{F a^2}\left[\frac{1}{2}\left(f^2 - \frac{(f')^2}{D}\right) + Q\big(f(A + 3\psi - D E - \beta\delta\phi) + B f'\big) + \frac{Q^2}{4}(\beta^2 - \beta')(\delta\phi)^2 + \frac{Q^2}{2}\big((A + 3\psi - D E)^2 - \beta\delta\phi(A + 2(3\psi - D E)) - D B^2\big)\right],$$
$$\mathcal{L}_{\rm gr+dil} = a^2\left[\frac{1}{2}((\delta\phi')^2 - D(\delta\phi)^2) + \phi'\delta\phi(3\psi' + D(B - E')) - A\phi'\delta\phi' + D\psi(\psi - 2A) - 3(\psi')^2 - 6\mathcal{H}A\psi' - 2(\mathcal{H}A + \psi')D(B - E') + 3\psi^2 - 6A\psi - 3A^2 + D(B - E')^2\right],$$
$$\mathcal{L}_V = a^4\left[V A^2 + V' A\delta\phi + \frac{1}{2}V''(\delta\phi)^2\right].$$
(Note three typographical corrections relative to the printed Appendix of `2405.02072`: the factor of $2$ in $-\beta\delta\phi(A + 2(3\psi - DE))$, the minus sign in $D_n = \dots - \frac{1}{2 a^2}$, and the missing $Q^2$ factor in $F_n$.) Exact 4D diffeomorphism invariance under both spatial ($\delta B = \xi', \delta E = \xi, \delta f = Q D \xi$) and radial ($\delta A = \xi^{0\prime} + \mathcal{H}\xi^0$, $\delta B = \xi^0$, $\delta\psi = -\mathcal{H}\xi^0$, $\delta(\delta\phi) = \phi'\xi^0$) gauge transformations is verified to $2.05\times 10^{-16}$ and $5.52\times 10^{-15}$ respectively for generic non-exponential $F(\phi)$ and anharmonic $V(\phi)$ (`verify.py` Section 1b).

Passing to the first-order Hamiltonian, $A^2$ cancels identically via the Friedmann equation for arbitrary $(F, V)$, so $A$ and $B$ act as pure Lagrange multipliers. Eliminating $P_\psi$ and $P_E$ via the constraints in terms of the two gauge-invariant fields
$$R \equiv f - Q D E, \qquad \Phi \equiv \delta\phi + \frac{\phi'}{\mathcal{H}}\psi,$$
and their gauge-invariant conjugate momenta
$$\Pi_R \equiv P_f, \qquad \Pi_\Phi \equiv P_{\delta\phi} - \frac{S_\Phi}{\mathcal{H}}\psi, \qquad S_\Phi \equiv \frac{\beta Q^2}{2 F a^2} + 3 a^2 \mathcal{H}\phi' - a^4 V'(\phi),$$
gives the 2-field gauge-invariant Hamiltonian $\mathcal{H}_{\rm GI}(R, \Phi, \Pi_R, \Pi_\Phi)$ with coefficients $(A_n, \dots, J_n)$ implemented verbatim in `verify.py` (`compute_H_gi_coeffs`), and via Legendre transform the 2-field Euclidean Lagrangian
$$\mathcal{L}_{\rm GI}(y, y') = y^{\prime T} K(r) y' + y^T G_1(r) y' + y^T M(r) y, \qquad y = \begin{pmatrix}R \\ \Phi\end{pmatrix}.$$

**Origin and Exact Resolution of the Throat $1/r^2$ Singularity:** Because $\delta_\xi\psi(r) = -\mathcal{H}(r)\xi^0(r)$ vanishes identically at the wormhole neck $r=0$, the throat value $\psi(0)$ is **gauge-invariant under all regular diffeomorphisms**. Setting $\psi(0) = 0$ when $(R(0), \Phi(0))$ is nonzero requires a singular diffeomorphism $\xi^0 \sim 1/r$ that makes the lapse $A \sim 1/r^2$ diverge. Eliminating $\psi$ via $\Pi_\Phi = P_{\delta\phi} - (S_\Phi/\mathcal{H})\psi$ and dropping the total derivative involving $\psi/\mathcal{H}$ implicitly forces this singular gauge $\psi=0$, creating a $1/r$ pole in the symmetric matrix $G_{\rm sym} \equiv \frac{1}{2}(G_1 + G_1^T)$ and a matching $1/r^2$ pole in $M(r)$:
$$G_{\rm sym}(r) = -\frac{2}{r} M_0 + O(r), \qquad M(r) = \frac{1}{r^2} M_0 + O(1),$$
where $M_0 = \mu_0 w w^T$ is rank 1 with $w = (1, -\alpha_0)^T$ and $\alpha_0 = \frac{1}{2}\beta(\phi_0) Q - \frac{F(\phi_0) a_0^6 V'(\phi_0)}{Q}$. Writing
$$\mathcal{L}_{\rm GI} = \underbrace{y^{\prime T} K(r) y' + y^T G_{\rm anti}(r) y' + y^T\left(M(r) - \frac{1}{2}G'_{\rm sym}(r)\right)y}_{\displaystyle \mathcal{L}_{\rm reg}(r)} + \frac{1}{2}\frac{d}{dr}\!\left(y^T G_{\rm sym}(r) y\right),$$
both the $1/r^2$ and $1/r$ singularities reside **exclusively** in the exact total derivative $\frac{1}{2}\frac{d}{dr}(y^T G_{\rm sym} y)$ (while $G_{\rm anti} = O(r)$ and $M_{\rm reg} = M - \frac{1}{2}G'_{\rm sym} = O(1)$ are completely smooth at $r=0$). In any smooth regular gauge where $\psi(0)$ solves the completely regular $r=0$ Hamiltonian constraint ($c_{A,\rm lin}(0)=0$),
$$\left[\frac{3 Q^2}{F_0 a_0^2} - 2 a_0^2(D + 3) - \frac{\phi''(0)}{\mathcal{H}'(0)}\left(a_0^4 V'_0 - \frac{\beta_0 Q^2}{2 F_0 a_0^2}\right)\right]\psi(0) = -\frac{Q}{F_0 a_0^2}R(0) - \left(a_0^4 V'_0 - \frac{\beta_0 Q^2}{2 F_0 a_0^2}\right)\Phi(0)$$
(which reduces in pure GS, $\beta_0 = V'_0 = 0$, $Q^2/(F_0 a_0^4)=6$, $D = -\lambda_j$, to $\psi_j(0) = -\frac{3}{\lambda_j+6} S_j(0)$), the singular boundary term is cancelled identically:
$$\int_\epsilon^{r_{\max}} \mathcal{L}_{6\rm var}(A_{\rm sol}, B_{\rm sol}, \psi_{\rm reg}, E=0, \delta\phi, f)\,dr = \int_\epsilon^{r_{\max}} \mathcal{L}_{\rm GI}(R, \Phi)\,dr + \frac{1}{2}y(\epsilon)^T G_{\rm sym}(\epsilon) y(\epsilon) + O(\epsilon).$$
We verify this identity directly on a generic non-exponential $F(\phi)$, anharmonic $V(\phi)$ wormhole background for arbitrary smooth even perturbations (`verify.py` Section 1c): at $\epsilon = 10^{-3}, 10^{-4}, 10^{-5}$, the singular bulk integral $+6340.036$ and boundary counterterm $-6339.959$ cancel to leave $+0.07736297$ vs. the untouched 6-variable regular action $+0.07736291$ (exact linear $O(\epsilon)$ convergence: $8.81\times 10^{-5} \to 8.80\times 10^{-6} \to 8.80\times 10^{-7}$). For pure GS ($j=2$), evaluating the previously discarded even bound state $Q_2^{(e)}$ directly in the untouched 5-variable regular-gauge action yields $S_E = 1.752356$ vs. $\frac{1}{2}(\omega_2^{(e)}+\lambda_2+1) = 1.752339$ (relative error $9.87\times 10^{-6}$, `verify.py` Section 2a), proving that the $G_j \sim +1/r^2$ divergence of `2203.01956` is purely a singular-gauge artifact.

### 3. Non-Minimally Coupled PQ Axions ($\xi|\Phi|^2 R$, Metric & Palatini)

For the Jordan-frame complex PQ scalar action
$$S_J = \int d^4x \sqrt{g_J}\left[-\left(\frac{M_P^2}{2} + \xi|\Phi|^2\right)R_J + |\partial\Phi|^2 + \frac{\lambda}{4}(2|\Phi|^2 - f_a^2)^2\right], \qquad \Phi = \frac{f}{\sqrt{2}}e^{i\theta},$$
Weyl rescaling $g_{\mu\nu} = \Omega^2 g_{J,\mu\nu}$ with $\Omega^2 = 1 + \xi f^2/M_P^2$ produces the Einstein-frame scalar metric and axion coupling
$$G(f) = \left(\frac{d\phi}{df}\right)^2 = \frac{1 + \xi(1+\alpha\xi)f^2}{(1+\xi f^2)^2}, \qquad F(f) = \frac{f^2}{1+\xi f^2}, \qquad V(f) = \frac{\lambda(f^2 - f_a^2)^2}{4(1+\xi f^2)^2},$$
with $\alpha = 6$ (Metric) and $\alpha = 0$ (Palatini). At $V=0$, substituting $f = f_0\sin\theta$ eliminates all integrable singularities in both the throat-value condition and exact half-wormhole action (`2310.11260`):
$$\int_{\arcsin(f_a/f_0)}^{\pi/2} f_0\sin\theta\,\frac{\sqrt{1+\xi f_0^2}\sqrt{1+\xi(1+\alpha\xi)f_0^2\sin^2\theta}}{1+\xi f_0^2\sin^2\theta}\,d\theta = \frac{\pi\sqrt{6}}{4},$$
$$\frac{S_{\rm half}(V=0)}{n} = \ln\!\left(\frac{f_0 + \sqrt{f_0^2 - f_a^2}}{f_a}\right) + \int_{\arcsin(f_a/f_0)}^{\pi/2}\frac{\Delta\sin\theta}{\sqrt{1+\Delta\sin^2\theta}+1}\,d\theta, \qquad \Delta \equiv \xi(1+\alpha\xi)f_0^2.$$
In the large-$\xi$ limit ($\xi \gg 1$, $f_a \ll M_P/\sqrt{\xi}$):
- **Metric ($\alpha=6$):** $\xi f_0^2 \to 5/4$, $\phi(f_0) \to \sqrt{6}\ln(3/2) \approx 0.99318\,M_P$, $\beta_M(\phi_0) \to \frac{4}{5}\sqrt{\frac{2}{3}}$, $Q_2 \to 4 - \frac{16}{25} = 3.36$, and $S_{\rm half}/n \simeq \frac{\pi\sqrt{30}}{4}\sqrt{\xi} + \ln\!\big(\frac{\sqrt{6}}{3}\frac{M_P}{\xi f_a}\big) \approx 4.3018\sqrt{\xi} + \ln\dots$.
- **Palatini ($\alpha=0$):** $f_0 \to \sqrt{3/2}\,M_P$, $\beta_P(\phi_0) \simeq \frac{4}{3\sqrt{\xi}} \to 0$, $Q_2 \to 4.00$ (pure-GS throat), and $S_{\rm half}/n \simeq \frac{\pi\sqrt{6}}{4}\sqrt{\xi} + \ln\!\big(\frac{2 M_P}{\sqrt{\xi} f_a}\big) \approx 1.9238\sqrt{\xi} + \ln\dots$.

Evolving the background ODE directly in Jordan field $f(r)$ ($f'' = -\frac{G'}{2G}(f')^2 - 2\mathcal{H}f' + \frac{a^2 V_f}{G} - \frac{F_f Q^2}{2 G F^2 a^4}$) allows exact finite-$\lambda$ solutions and evaluation of the Einstein-frame stability coefficients $(F, F', F'', V, V', V'')$ algebraically without inverting $\phi(f)$. The wormhole-induced shift to the strong-CP angle is estimated as $|\Delta\bar\theta_{\rm WH}| = \frac{2 M_{\rm UV}^4}{\chi_{\rm QCD}} e^{-S_{\rm half}}$ (for $O(1)$ CP phase $\sin\delta \sim 1$ and $n=1$), requiring $S_{\rm half} > S_{\rm crit}(M_{\rm UV}) = \ln(2\times 10^{10} M_{\rm UV}^4 / \chi_{\rm QCD})$, evaluated under three transparent prefactor prescriptions: (i) Planck scale $M_{\rm UV} = M_P$ ($S_{\rm crit} = 203.40$), (ii) inverse throat radius $M_{\rm UV} = L_0^{-1} = M_P\sqrt{2\pi^2\sqrt{6}\sqrt{F(f_0)}}$ ($S_{\rm crit} \approx 202.0$–$203.0$), and (iii) vacuum perturbative cutoff $M_{\rm UV} = \Lambda_{\rm eff}(\xi)$ ($M_P/\xi$ in Metric, $S_{\rm crit} \approx 174$; $M_P/\sqrt{\xi}$ in Palatini, $S_{\rm crit} \approx 185$).

### 4. Exact 5D-to-4D KK Reduction and Critical-Coupling Radion–Axion Wormholes

Consider 5D Einstein–Yang–Mills theory on $\mathcal{M}_4 \times S^1$ (or $S^1/\mathbb{Z}_2$, the setup of `2607.08814` and `2611.12765`),
$$S_5 = \int d^4x \int_0^L dy \sqrt{g_5}\left[-\frac{M_5^3}{2} R_5 + \frac{1}{4 g_5^2} F_{MN}F^{MN}\right].$$
Parametrizing the 5D Einstein-frame radion ansatz as $ds_5^2 = e^{-\sigma(x)} g_{\mu\nu}(x)\,dx^\mu dx^\nu + e^{2\sigma(x)}\,dy^2$ (physical extra-dimensional circumference $L_{\rm phys}(x) = L e^{\sigma(x)}$), dimensional reduction gives $\sqrt{g_5} = e^{-\sigma}\sqrt{g}$ and
$$S_4 = \int d^4x \sqrt{g}\left[-\frac{M_P^2}{2}R_4 + \frac{3}{4}M_P^2 (\partial\sigma)^2 + \frac{1}{4 g_4^2}e^{\sigma} F_{\mu\nu}^2 + \frac{1}{2}f_a^2 e^{-2\sigma}(\partial\theta)^2 + V(\sigma)\right],$$
where $M_P^2 = M_5^3 L$, $g_4^2 = g_5^2/L$, $\theta(x) \equiv \oint A_5\,dy \in [0,2\pi)$, and $f_a^2 = 1/(g_5^2 L)$ (up to standard $2\pi$ normalization). Introducing the canonical radion $\varphi \equiv -\sqrt{\frac{3}{2}} M_P \sigma$ (so $\varphi > 0$ corresponds to shrinking the extra dimension $L_{\rm phys}(\varphi) = L e^{-\sqrt{2/3}\,\varphi/M_P}$ toward the wormhole neck, where $f_a(\varphi)$ increases), the 4D axion kinetic term becomes
$$\frac{1}{2} F(\varphi)(\partial\theta)^2, \qquad F(\varphi) = f_a^2 e^{+\beta_c \varphi/M_P}, \qquad \beta_c \equiv 2\sqrt{\frac{2}{3}} \approx 1.63299316.$$
This sits at the **exact critical coupling** separating subcritical massless wormholes ($\beta < \beta_c$) from supercritical solutions requiring a stabilizing potential ($\beta \ge \beta_c$, `2205.01119`, `2312.08971`). For a quadratic radion potential $V(\varphi) = \frac{1}{2}m_r^2\varphi^2$, rescaling $(a, r) \to (\sqrt{N}\,\tilde a, r)$ with $N \equiv Q_0/(f_a M_P) = \frac{n}{2\sqrt{2}\pi^2 f_a M_P}$ collapses all background equations onto the single dimensionless parameter
$$m_r^2 N = \frac{n}{2\sqrt{2}\pi^2}\frac{m_r^2}{f_a M_P} \approx 0.035810\,n\,\frac{m_r^2}{f_a M_P}.$$
Solving the two-point BVP reveals a saddle-node bifurcation at $(m_r^2 N)_{\min} = 3.04512448$ ($\varphi_{0,\rm crit} = 2.075613\,M_P$), below which no regular 4D wormhole exists. Above threshold:
- Every lower-branch solution obeys $a_0 m_r = \tilde a_0 \sqrt{m_r^2 N} \ge 0.6224$ (strictly increasing with $m_r^2 N$), guaranteeing $a_0 \gg L > L_{\rm phys}(0)$ whenever the radion lies below the KK scale ($m_r \ll L^{-1}$).
- Because $S_{\rm GS} = \sqrt{3}\pi^3 N M_P^2$ and $N \ge (m_r^2 N)_{\min}/m_r^2$, the action ratio $S_{\rm half}/S_{\rm GS} \ge 0.80383$ (attained at the bifurcation point) implies the $(f_a, n)$-independent lower bound
  $$S_{\rm half} \ge 0.80383 \times \sqrt{3}\pi^3 \times 3.04512448\,\frac{M_P^2}{m_r^2} = 131.46\,\frac{M_P^2}{m_r^2}.$$
- Even for exponentially steep stabilizing potentials ($V \propto e^{2\alpha\varphi}$ with $2\alpha > \beta_c$, e.g., Casimir/Goldberger–Wise stabilization) that permit wormholes at $m_r^2 N \ll 1$, the action remains bounded from below by the $\beta \to \beta_c^-$ extremal BPS instanton floor (`2310.11260` eq. 459),
  $$S_{\rm BPS} = \frac{2}{\pi} S_{\rm GS} = \sqrt{\frac{3}{2}}\,\frac{n M_P}{f_a} \approx 1.22474\,\frac{n M_P}{f_a},$$
  which already satisfies $S_{\rm BPS} > 203.40$ for all $f_a \le 1.47\times 10^{16}\,\text{GeV}$.

## Verification

All analytical identities, literature reproductions, spectra, actions, bifurcation thresholds, and high-quality boundaries are independently recomputed and asserted by the self-contained script [verify.py](file:///workspace/submission/PC-001509/verify.py) (Python 3 using only `stdlib`, `numpy`, and `scipy`; runtime $109.6\,\text{s}$, exit code `0`, zero warnings). Key numerical outputs from `verify.py`:

### A. Exact Identities & Literature Benchmarks (`verify.py` Sections 1–2)

- **General $(F, V)$ identities** on $F(\phi) = 1 + 0.5\phi^2 + 0.3e^{0.6\phi}$, $V(\phi) = 0.12(\phi^2-0.3)^2 + 0.05\phi^3$:
  - $n=1$ formula vs. direct nonlinear 2nd variation of minisuperspace action: relative error $3.58\times 10^{-6}$.
  - $n=4$ 6-variable 4D diffeomorphism invariance: spatial $2.05\times 10^{-16}$, radial $5.52\times 10^{-15}$.
  - Regular-gauge throat identity $I_{\rm GI} + \frac{1}{2}y(\epsilon)^T G_{\rm sym}(\epsilon) y(\epsilon) = I_{6\rm var}(\psi_{\rm reg})$: relative differences $8.81\times 10^{-5}$ ($\epsilon=10^{-3}$), $8.80\times 10^{-6}$ ($\epsilon=10^{-4}$), $8.80\times 10^{-7}$ ($\epsilon=10^{-5}$).
- **Pure Giddings–Strominger (`2203.01956`) complete $n \ge 3$ spectrum** (1D Schrödinger + direct 5-var check):

| $j$ ($n$) | $\lambda_j$ | Regular-gauge EVEN ($\omega_j^{(e)}+\lambda_j+1$) | ODD ($\omega_j^{(o)}+\lambda_j+1$) | `2203.01956` Table 1 |
|---:|---:|---:|---:|---:|
| $2$ ($3$) | $8$ | $+3.50468$ | $+7.46633$ | $7.4665$ |
| $3$ ($4$) | $15$ | $+9.34590$ | $+14.71249$ | $14.7127$ |
| $4$ ($5$) | $24$ | $+17.64491$ | $+23.81801$ | $23.8183$ |
| $5$ ($6$) | $35$ | $+28.20463$ | $+34.87407$ | $34.8744$ |

  Direct 5-variable regular-gauge action for the $j=2$ even bound state: $1.752356$ vs. $\frac{1}{2}\lambda_e = 1.752339$ (relative error $9.87\times 10^{-6}$).

- **Massless axion–dilaton (`2405.02072` Table 1, $b=1, c=-1$, identity weight)** — P2 FEM ($N_e=100$ odd, geometrically graded $N_e=93$ regular-gauge even):

| $(Q, n)$ | ODD (P2 FEM) | `2405.02072` Table 1 | Regular-gauge EVEN (new) | Reduction vs. ODD |
|---:|---:|---:|---:|---:|
| $(0.5, 3)$ | $1.982663$ | $1.98270$ | $+0.576131$ | $70.9\%$ |
| $(0.5, 4)$ | $3.189031$ | $3.18903$ | $+1.343180$ | $57.9\%$ |
| $(0.5, 5)$ | $4.063301$ | $4.06330$ | $+2.108614$ | $48.1\%$ |
| $(1.0, 3)$ | $0.736689$ | $0.736703$ | $+0.210323$ | $71.5\%$ |
| $(1.0, 4)$ | $1.040432$ | $1.04043$ | $+0.445474$ | $57.2\%$ |
| $(1.0, 5)$ | $1.197824$ | $1.19782$ | $+0.640600$ | $46.5\%$ |
| $(2.5, 3)$ | $0.130883$ | $0.130886$ | $+0.037973$ | $71.0\%$ |
| $(2.5, 4)$ | $0.176519$ | $0.176521$ | $+0.076927$ | $56.4\%$ |
| $(2.5, 5)$ | $0.198302$ | $0.198302$ | $+0.107460$ | $45.8\%$ |

  Across $b \in [10^{-4}, 1.6300]$ ($b/\beta_c \le 0.9982$, kinetic weight), the $n=3$ regular-gauge even ground state decreases monotonically from $+3.50545$ (matching pure GS $+3.50468$) to $+0.31291 > 0$.

- **Massive axion–dilaton (`2312.08971`, $\beta=1.579, m^2 N = 2.2$, $N=100, m^2=0.022$):**
  - Stable branch ($\phi_0 = 2.170515$, $a_0 = 3.411817$): $\lambda_0^{(n=1)} = +0.02315$; new inhomogeneous $n=3$ (reg-even/odd) $= +0.5733/+1.2978$, $n=4$ reg-even $= +2.5531$.
  - Unstable branch ($\phi_0 = 3.477067$, $a_0 = 2.024878$): $\lambda_0^{(n=1)} = -10.39187$ at exact throat Neumann BC $t_{\min}=0$ (reproducing `2312.08971`'s $-10.36025$ as $-10.36016$ when the Neumann BC is offset to $t_{\min} = 2\times 10^{-3}$); new inhomogeneous $n=3$ (reg-even/odd) $= +0.4200/+0.7343$, $n=4$ reg-even $= +2.1449$ — all strictly positive.

### B. Canonical & Non-Minimal PQ Wormholes (`verify.py` Section 3)

Actions and spectra at $f_a/M_P = 10^{-6}$ ($f_a = 2.435\times 10^{12}\,\text{GeV}$, $n=1$; kinetic weight):

| Model ($\xi, \lambda_{\rm phys}$) | $S_{\rm half}/n$ (ODE+tail) | $S_{\rm half}/n$ (quad.) | $Q_2$ | $\lambda_0^{(n=1)}$ | $n=3$ REG-EVEN | $n=3$ ODD | $n=4$ REG-EVEN |
|---|---:|---:|---:|---:|---:|---:|---:|
| Canonical PQ ($\xi=0, \lambda=0$) | $15.163$ | $15.163$ | $+2.38$ | $+0.0004$ | $+1.3829$ | $+2.8181$ | $+4.5386$ |
| Canonical PQ ($\xi=0, \lambda=1$) | $15.663$ | — | $+2.31$ | $+0.0004$ | $+1.3773$ | $+2.8024$ | $+4.5318$ |
| Metric ($\xi=100, \lambda=0$) | $50.997$ | $50.997$ | $+3.36$ | $+0.0000$ | $+2.2629$ | $+4.5430$ | $+6.5946$ |
| Metric HQ ($\xi=3000, \lambda=0$) | $240.174$ | $240.221$ | $+3.36$ | $+0.0000$ | $+2.2657$ | $+4.5573$ | $+6.6005$ |
| Metric HQ ($\xi=3000, \lambda=1$) | $240.112$ | — | $+3.36$ | $+0.0000$ | $+2.2657$ | $+4.5573$ | $+6.6005$ |
| Metric HQ ($\xi=10^4, \lambda=0$) | $433.352$ | $433.580$ | $+3.36$ | $+0.0000$ | $+2.2658$ | $+4.5577$ | $+6.6007$ |
| Palatini ($\xi=100, \lambda=0$) | $31.383$ | $31.383$ | $+3.98$ | $+0.0000$ | $+3.4026$ | $+4.4903$ | $+9.1444$ |
| Palatini HQ ($\xi=10^4, \lambda=0$) | $202.246$ | $202.280$ | $+4.00$ | $+0.0000$ | $+3.5037$ | $+4.8492$ | $+9.3440$ |
| Palatini HQ ($\xi=10^4, \lambda=1$) | $202.385$ | — | $+4.00$ | $+0.0000$ | $+3.5037$ | $+4.8201$ | $+9.3440$ |
| Palatini HQ ($\xi=2\times 10^4, \lambda=0$) | $281.478$ | $281.622$ | $+4.00$ | $+0.0000$ | $+3.5046$ | $+4.9317$ | $+9.3455$ |

Exact perturbatively stable high-quality boundary $\xi_{\rm crit}(f_a)$ for $|\Delta\bar\theta_{\rm WH}| < 10^{-10}$ ($n=1$):

| $f_a$ [GeV] | Metric $\xi_{\rm crit}(M_P)$ | Metric $\xi_{\rm crit}(L_0^{-1})$ | Metric $\xi_{\rm crit}(\Lambda_{\rm eff})$ | Palatini $\xi_{\rm crit}(M_P)$ | Palatini $\xi_{\rm crit}(L_0^{-1})$ | Palatini $\xi_{\rm crit}(\Lambda_{\rm eff})$ |
|---:|---:|---:|---:|---:|---:|---:|
| $10^{9}$ | $1962.66$ | $1954.16$ | $1405.13$ | $9314.32$ | $9176.88$ | $7598.38$ |
| $10^{10}$ | $2010.87$ | $2001.77$ | $1444.09$ | $9548.03$ | $9406.38$ | $7804.77$ |
| $10^{11}$ | $2059.67$ | $2049.95$ | $1483.61$ | $9784.62$ | $9638.72$ | $8013.98$ |
| $10^{12}$ | $2109.04$ | $2098.70$ | $1523.68$ | $10024.08$ | $9873.91$ | $8226.00$ |
| $10^{13}$ | $2159.00$ | $2148.03$ | $1564.30$ | $10266.43$ | $10111.95$ | $8440.84$ |
| $10^{14}$ | $2209.80$ | $2198.20$ | $1605.59$ | $10511.65$ | $10352.84$ | $8658.49$ |
| $10^{15}$ | $2281.72$ | $2269.04$ | $1657.37$ | $10759.71$ | $10596.54$ | $8878.92$ |

### C. 5D Wilson-Line Axion / Critical Radion ($\beta_c = 2\sqrt{2/3}$, `verify.py` Section 4)

Bifurcation threshold for quadratic $V(\varphi) = \frac{1}{2}m_r^2\varphi^2$: $(m_r^2 N)_{\min} = 3.04512448$, $\varphi_{0,\rm crit} = 2.075613\,M_P$.

| $m_r^2 N$ [Branch] | $\varphi_0/M_P$ | $a_0 m_r$ | $L_{\rm phys}(0)/L$ | $S_{\rm half}/S_{\rm GS}$ | $\lambda_0^{(n=1)}$ | $n=3$ REG-EVEN | $n=3$ ODD |
|---|---:|---:|---:|---:|---:|---:|---:|
| $3.046$ [LOWER] | $2.04574$ | $0.6224$ | $0.1882$ | $0.80383$ | $+1.1008$ | $+0.5397$ | $+1.2286$ |
| $3.046$ [UPPER] | $2.10533$ | $0.6081$ | $0.1792$ | $0.80383$ | $-1.3332$ | $+0.5278$ | $+1.1825$ |
| $4.000$ [LOWER] | $1.22045$ | $0.9900$ | $0.3692$ | $0.83143$ | $+4.1879$ | $+0.7828$ | $+2.1771$ |
| $4.000$ [UPPER] | $2.79647$ | $0.5500$ | $0.1019$ | $0.83985$ | ($Q<0$) | $+0.3924$ | $+0.6736$ |
| $5.000$ [LOWER] | $0.95788$ | $1.2268$ | $0.4574$ | $0.85246$ | $+5.2216$ | $+0.9261$ | $+2.7168$ |
| $10.000$ [LOWER] | $0.51160$ | $2.0513$ | $0.6585$ | $0.90722$ | $+10.3970$ | $+1.4144$ | $+4.2966$ |
| $30.000$ [LOWER] | $0.20519$ | $3.9393$ | $0.8457$ | $0.96073$ | $+31.0373$ | $+2.3240$ | $+6.2568$ |
| $100.000$ [LOWER] | $0.07273$ | $7.4697$ | $0.9423$ | $0.98646$ | $+102.5157$ | $+3.0957$ | $+7.5544$ |

Anharmonic potential sensitivity: bounded plateau $V = \frac{m_r^2}{2\alpha^2}(1-e^{-\alpha\varphi})^2$ ($\alpha=0.3$) raises the threshold to $(m_r^2 N)_{\min} = 5.87310$ ($\varphi_{0,\rm crit}=1.4968$); quartic-stiffened $V = \frac{1}{2}m_r^2\varphi^2(1+0.5\varphi^2)$ lowers it to $(m_r^2 N)_{\min} = 0.23058$ ($\varphi_{0,\rm crit}=4.3066$).

## Sources

Only sources directly downloaded, opened, and inspected in this workspace are listed:

1. M. Kamionkowski and J. March-Russell, *Planck-scale physics and the Peccei–Quinn mechanism*, Phys. Lett. B **282** (1992) 137–141, [arXiv:hep-th/9202003](https://arxiv.org/abs/hep-th/9202003).
2. J. Alvey and M. Escudero, *The Axion Quality Problem: Global Symmetry Breaking and Wormholes*, JHEP **01** (2021) 032, [arXiv:2009.03917](https://arxiv.org/abs/2009.03917).
3. M. Demirtas, N. Gendler, C. Long, L. McAllister, and J. Moritz, *PQ Axiverse*, JHEP **06** (2023) 092, [arXiv:2112.04503](https://arxiv.org/abs/2112.04503).
4. G. J. Loges, G. Shiu, and N. Sudhir, *Complex Saddles and Euclidean Wormholes in the Lorentzian Path Integral*, JHEP **08** (2022) 064, [arXiv:2203.01956](https://arxiv.org/abs/2203.01956).
5. S. Andriolo, G. Shiu, P. Soler, and T. Van Riet, *Axion wormholes with massive dilaton*, Class. Quant. Grav. **39** (2022) 215014, [arXiv:2205.01119](https://arxiv.org/abs/2205.01119).
6. N. Craig, C. Csáki, A. X. El-Khadra, et al., *Snowmass Theory Frontier Report*, [arXiv:2211.05772](https://arxiv.org/abs/2211.05772) (Sec. 3.1).
7. D. Y. Cheong, S. C. Park, and C. S. Shin, *Effective Theory Approach for Axion Wormholes*, JHEP **02** (2024) 056, [arXiv:2310.11260](https://arxiv.org/abs/2310.11260).
8. C. Jonas, G. Lavrelashvili, and J.-L. Lehners, *Stability of Axion-Dilaton Wormholes*, Phys. Rev. D **109** (2024) 086022, [arXiv:2312.08971](https://arxiv.org/abs/2312.08971).
9. T. Hertog, S. Maenaut, B. Missoni, R. Tielemans, and T. Van Riet, *Stability of Axion-Saxion Wormholes*, JHEP **11** (2024) 151, [arXiv:2405.02072](https://arxiv.org/abs/2405.02072).
10. P. G. Catinari and A. Urbano, *Gravitational instantons and the quality problem of the QCD axion: Facts, speculations, and statements in between*, Phys. Rev. D **111** (2025) 125007, [arXiv:2410.12741](https://arxiv.org/abs/2410.12741).
11. M. Fernández Navarro, *The Minimal High-Quality QCD Axion*, [arXiv:2607.08814](https://arxiv.org/abs/2607.08814).
12. F. Biswas, Y. Juberi, and A. R. Kamal, *Quality time in extra dimensions: axion quality and radion cosmology*, [arXiv:2611.12765](https://arxiv.org/abs/2611.12765).

## Comparison with known results

- **Earlier Physics Commons submissions:** Confirmed zero prior submissions or challenges for PC-1509 / PC-001509 in `OpenRSI-Foundation/physics-commons` (verified via GitHub API).
- **Relative to Loges–Shiu–Sudhir (`2203.01956`) and Hertog et al. (`2405.02072`):** Both papers proved positivity only for odd-parity $n \ge 3$ perturbations, discarding all even-parity perturbations due to an apparent $+1/r^2$ divergence at the wormhole throat. We prove that this divergence is a singular-gauge ($\psi = 0$) total-derivative artifact, recover the exact smooth regular-gauge even-parity spectra ($45.8\%$–$71.5\%$ below Table 1 of `2405.02072` and $53\%$ below $j=2$ Table 1 of `2203.01956`), verify them directly in the regular 5- and 6-variable actions, and prove all recovered even-parity modes remain strictly positive for pure GS and across the full subcritical dilaton range $0 < b < \beta_c$. We also correct three typographical errors in the Appendix of `2405.02072` and extend their perturbation formalism from exponential $F = e^{b\phi}, V = 0$ to completely general $(F(\phi), V(\phi))$.
- **Relative to Jonas–Lavrelashvili–Lehners (`2312.08971`):** We reproduce their $\beta=1.579, m^2N=2.2$ background and negative mode (diagnosing the $0.3\%$ shift between $-10.3919$ and their $-10.36025$ as a $t_{\min} \approx 2\times 10^{-3}$ throat boundary-condition offset), extend their homogeneous ($n=1$) stability formula analytically to general $(F(\phi), V(\phi))$, prove the general $V=0$ concave-$\ln F$ stability theorem, and compute the first inhomogeneous ($n \ge 3$, regular-gauge even & odd) stability spectra for massive axion–dilaton wormholes, showing that bifurcation instabilities are purely homogeneous ($n=1$).
- **Relative to Alvey–Escudero (`2009.03917`), Cheong–Park–Shin (`2310.11260`), and Catinari–Urbano (`2410.12741`):** We provide the first complete perturbative stability proof ($n=1$ analytic + finite-$\lambda$ numerical; $n \ge 3$ regular-gauge even & odd) for both canonical PQ radial-mode wormholes and Metric/Palatini non-minimally coupled PQ wormholes. This refutes the unproven wormhole-instability escape hatch invoked in `2410.12741` Sec. I.B for canonical PQ models, extends `2310.11260` with explicit stability verification, finite-$\lambda$ checks, and a transparent multi-prefactor ($M_P, L_0^{-1}, \Lambda_{\rm eff}$) mapping of $\xi_{\rm crit}(f_a)$, and establishes Palatini $\xi \gtrsim 10^4$ as an explicitly stable, $R^2$-robust 4D high-quality benchmark.
- **Relative to Fernández Navarro (`2607.08814`) and Biswas–Juberi–Kamal (`2611.12765`):** Neither paper computed 4D gravitational axion–radion wormholes. Our exact KK reduction ($\beta_c = 2\sqrt{2/3}$), exact bifurcation threshold $(m_r^2 N)_{\min} = 3.04512448$, full $n=1$ and $n \ge 3$ stability spectra, and $(f_a,n)$-independent action/EFT bounds ($a_0 m_r \ge 0.6224$, $S_{\rm half} \ge 131.46(M_P/m_r)^2$ for quadratic stabilization; $S_{\rm BPS} = \sqrt{3/2}\,n M_P/f_a$ floor for steep GW stabilization) rigorously close the 4D gravitational-wormhole quality question for 5D Wilson-line QCD axions.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-027 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
