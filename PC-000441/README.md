# PC-441: Origin of the normal-state pseudogap in underdoped hole-doped cuprates

# PC-000441: Two-Loop Geometric Breakdown of Thermal Magnetic Precursors and Exact Nambu–Keldysh Shot-Noise Discrimination of Pseudogap Mechanisms in Hole-Doped Cuprates

## Result

We establish two rigorous analytical and quantitative results that directly resolve the central 2026 theoretical–experimental conflict in **PC-000441** (*Origin of the normal-state pseudogap in underdoped hole-doped cuprates*) between thermal antiferromagnetic (AF) precursor theory (Kokkinis & Chubukov, *Nat. Commun.* **17**, 1075, 2026) and local shot-noise scanning tunneling microscopy (Niu et al., *Science* **394**, 682, Nov 2026), evaluated directly on the published cuprate band dispersions (electron-doped NCCO, hole-doped Bi-2212, and hole-doped Bi-2201):

1. **Exact Two-Loop Geometric Breakdown of Thermal AF Precursors in Hole-Doped Cuprates (Normal State, $T > T_c$)**:
   - By exact upper-half-plane contour residue integration, we reduce Kokkinis & Chubukov's 4D two-loop thermal AF self-energy integrals (non-crossed rainbow $\Sigma_{\mathrm{th}}^{(2A)}$ and crossed spin-vertex $\Sigma_{\mathrm{th}}^{(2B)}$) to smooth 1D quadratures and prove an **exact closed-form theorem at the orthogonal hot-spot limit $\phi_0 = \pi/2$**:
     $$b_0^{(2A)} = -\frac{\pi^2}{8},\qquad b_0^{(2B)} = +\frac{\pi^2}{24},\qquad \frac{-\Sigma_{\mathrm{th}}^{(2B)}(\mathbf{k}_h, 0)}{\Sigma_{\mathrm{th}}^{(2A)}(\mathbf{k}_h, 0)}\bigg|_{\phi_0=\pi/2} = \frac{1}{3},$$
     $$a_1^{(2A)} = -\!\left(\frac{2\pi}{3} + \frac{1}{2}\right),\qquad a_1^{(2B)} = +\!\left(\frac{2\pi}{9} + \frac{\pi^2}{48}\right),$$
     verified numerically to $1.7\times 10^{-14}$–$2.0\times 10^{-6}$.
   - We prove that the near-perfect cancellation of $\Sigma^{(2A)}$ and $\Sigma^{(2B)}$ reported by Kokkinis & Chubukov for electron-doped NCCO ($\phi_0 = 0.8636\pi = 155.45^\circ$, ratio $-\Sigma^{(2B)}/\Sigma^{(2A)} = 0.99749$) is a geometric coincidence: exact zero-frequency cancellation occurs at the **magic crossing angle $\phi_0^* = 0.86396\pi$ ($155.51^\circ$)**, only $0.06^\circ$ from NCCO, where near-antiparallel kinematics amplify the crossed integral by $3\times$ to compensate its $\mathrm{SU}(2)$ spin factor $-1/3$.
   - Below an exact **geometric phase boundary $\phi_{0,\mathrm{crit}} = 0.75353\pi$ ($135.63^\circ$)** — equivalent in the $t$–$t'$ model (via our exact identity $\tan[(\pi-\phi_0)/2] = 2|t'/t|\cos k_h$) to $|t'/t|\cos k_h > 0.2039$ — the rainbow diagram overwhelms the spin-suppressed vertex diagram and **eliminates the two-loop weak-pseudogap spectral dip at all causal couplings $\lambda_{\mathrm{th}} > 0$**. All realistic hole-doped cuprate hot spots lie deep inside this breakdown regime: Bi-2212 (Norman dispersion, $n=0.827$, $\phi_0 = 0.5211\pi$, ratio $0.34319$), underdoped Bi-2212 ($+30\,\mathrm{meV}$ shift, $n=0.683$, $\phi_0 = 0.6511\pi$, ratio $0.43459$), and Bi-2201 (Mascot dispersion, $n=0.734$, $\phi_0 = 0.5791\pi$, ratio $0.37625$). Global real-frequency evaluations confirm a single central metallic peak at $\omega = 0$ across the entire causal domain $\lambda_{\mathrm{th}} \in (0, \lambda_{\max})$, while the hot-spot Fermi velocity collapses $6.0\times$ ($v_F^{\text{Bi-2212}}/v_F^{\text{NCCO}} = 0.1666$) and Kokkinis & Chubukov's thermal pair-breaking residual $J_{\mathbf{k}_h}$ amplifies $2.35\times$–$3.16\times$ at $\xi = 3a\text{--}2a$.

2. **Exact Nambu–Keldysh Shot-Noise Audit and Three Discrimination Theorems (Superconducting State, $T \ll T_c$)**:
   - Constructing the exact all-orders-in-$\tau$ $2\times 2$ Nambu reflection matrix $\hat{r}(E)$ and Anantram–Datta current/noise theory (matching Niu et al.'s BTK amplitudes to $3.7\times 10^{-19}$ / $2.2\times 10^{-15}$ and the Johnson–Nyquist theorem to $0.00\times 10^0$ at strong transmission $\tau = 0.3$ and particle-hole asymmetry), we classify coexisting non-pairing pseudogaps + $d$-wave superconductivity into three exact symmetry classes: **Class I** anticommuting ($\{H_{\mathrm{PG}}, H_{\mathrm{SC}}\} = 0$: axial CDW, $(\pi,\pi)$ SDW, $d$-density wave), **Class II** hybridized non-pairing pole (FL* ancilla layer model and Yang–Rice–Zhang [YRZ]), and **Class III** commuting ($[H_{\mathrm{PG}}, H_{\mathrm{SC}}] = 0$: diagonal $(\pi,\pi)$ CDW).
   - **Theorem 1 (Class I Andreev Resonance Pinning and Suppression Law)**: All three Class I orders collapse identically via Schur complement to $\hat{g}_R^r(\mathbf{k}, E) = -\frac{i}{\sqrt{\varepsilon^2 - E_{\mathbf{k}}^2}}(\varepsilon\hat{1} + \Delta_{\mathbf{k}}\hat{\tau}_1)$ with $E_{\mathbf{k}} = \sqrt{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}$ (verified against direct $4\times 4$ BdG quadrature to $3.13\times 10^{-14}$). The exact sub-gap Andreev resonance sits at $E_* = E_{\mathbf{k}}\sqrt{1 - \frac{\alpha^2}{1+\alpha^2}\frac{M_{\mathbf{k}}^2}{E_{\mathbf{k}}^2}}$ ($E_*/E_{\mathbf{k}} = 0.99999983$ at $\tau = 2.5\times 10^{-3}$), with exact tunneling-limit scaling $R_A^{\mathrm{Class\,I}}(\mathbf{k}, E) = \frac{\Delta_{\mathbf{k}}^2}{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}\,R_A^{\mathrm{BCS}}(E; E_{\mathbf{k}})$ and unchanged quasiparticle transmission $T_N^{\mathrm{Class\,I}} = T_N^{\mathrm{BCS}}(E; E_{\mathbf{k}})$. Consequently, even when $\Delta_0^{\mathrm{SC}} = 25\,\mathrm{meV}$ is **spatially uniform** and spatially varying non-pairing Class I order $M_0(\mathbf{r})$ drives $\Delta_{\mathrm{PG},0} \in [30, 70]\,\mathrm{meV}$ (up to $87.2\%$ non-pairing in $E_{\mathrm{AN}}^2$), the dip in $dq/dV$ ($E_{\mathrm{pair}}$) sits exclusively at $\Delta_{\mathrm{PG}}^{\mathrm{obs}}$ with linear slope **`1.0215`** (identical to one-gap $d$-SC within $0.25\,\mathrm{mV}$, with zero dip at $\Delta_{\mathrm{kink}}$). This **falsifies** Niu et al.'s inference that $E_{\mathrm{pair}} = \Delta_{\mathrm{PG}}$ unambiguously excludes local non-pairing orders; their Fig. 1F red curve shifted $E_{\mathrm{pair}}$ to $40\,\mathrm{meV}$ solely because they manually truncated $\Delta_{\mathbf{k}}^{\mathrm{SC}} \equiv 0$ on the antinodal Fermi surface and replaced exact antinodal $T_N(1-T_N)$ by $(1-\tau)T_N$.
   - **Theorem 2 (Three-Way $dq/dV$ Identity & Artifact-Free Pairing-Fraction Diagnostic)**: We prove the exact identity
     $$\frac{dq_{\mathrm{ex}}}{dV} = +\frac{1}{I}\frac{dI_A}{dV} - \frac{I_A}{I^2}\frac{dI}{dV} - \frac{1}{I}\frac{d}{dV}\!\left(I_N^{(2)} + I_A^{(2)}\right).$$
     The true $2e$ onset $+\frac{1}{I}\frac{dI_A}{dV} \ge 0$ is **strictly positive**; the negative dip in $dq/dV$ at $V_{\mathrm{PG}}$ is driven entirely by kinematic conductance dilution ($-\frac{I_A}{I^2}\frac{dI}{dV}$) and $1e$ Pauli blocking ($-T_N^2$), which accounts for **57.2%** of Niu et al.'s one-gap dip at $\Gamma = 0.6\,\mathrm{meV}$ and produces a `-0.2574 e/V` dip at $55.25\,\mathrm{mV}$ even when $\Delta_{\mathrm{SC}} \equiv 0$ everywhere. Replacing $dq/dV$ by the **differential excess pair-noise conductance** $\mathcal{P}(V) \equiv \frac{d}{dV}[(q_{2e}(V)-1)I(V)] = \frac{dI_A}{dV}(V)$ removes both artifacts and recovers the exact local antinodal pairing fraction $f_{\mathrm{pair}}(\mathbf{r}) = (\Delta_0^{\mathrm{SC}}/\Delta_{\mathrm{PG},0}(\mathbf{r}))^2$ via $\mathcal{R}_{\mathrm{AN}}/\mathcal{R}_{\mathrm{1\text{-}gap}}$ to four significant digits (`0.6946` vs `0.6944` at $30\,\mathrm{meV}$ down to `0.1276` vs `0.1276` at $70\,\mathrm{meV}$), while Class III commuting CDW cleanly splits into two pure-$2e$ dips (`22.0` and `59.5 mV`).
   - **Theorem 3 (Exact Particle-Hole Charge-Noise Identity & FL*/YRZ Constraint)**: Exact Nambu charge conjugation enforces $R_A(-E) \equiv R_A(+E)$ for arbitrary band structure and hybridization (verified to $\le 4.9\times 10^{-15}$ on full 2D-BZ models with up to $98.3\%$ quasiparticle asymmetry), yielding the exact tunneling law $(q_{2e}(+V)-1)I(+V) \equiv (q_{2e}(-V)-1)|I(-V)|$, i.e. $\frac{q_{2e}(+V)-1}{q_{2e}(-V)-1} = \frac{|I(-V)|}{|I(+V)|}$. Full 2D-BZ evaluation of Mascot–Sachdev FL* ancilla models ($\Phi = 60, 90\,\mathrm{meV}$, $\Delta_c = 20\,\mathrm{meV}$) yields a strong **$1.39\text{--}2.29\times$ positive/negative bias asymmetry** in $q_{2e}(\pm V)-1$ (versus $1.03\text{--}1.05\times$ in one-gap Bi-2212) and no pure-$2e$ dip at $\Phi$ (when $\Delta_f = \Delta_c = 20\,\mathrm{meV}$, the sole pure-$2e$ dip sits at the small hole-pocket gap `18.5 mV`), sharply constraining weak-pairing FL* states against existing positive- and negative-bias noise-STM data.

Together, Parts I and II show that (a) weak-coupling thermal magnetic precursor theory fails geometrically for hole-doped cuprates above $T_c$—favoring non-perturbative short-range Mott/singlet, FL*, or intertwined-order mechanisms in the normal state—while (b) $E_{\mathrm{pair}} = \Delta_{\mathrm{PG}}$ below $T_c$ remains fully compatible with antinodally dominant Class I non-pairing orders coexisting with smaller $d$-wave pairing, and can be decisively resolved using our quantitative $\mathcal{P}(V)$ scaling and bias-asymmetry diagnostics.

## Claim

partial result

## Which open part

*(Scope note: We prove analytical and quantitative theorems within the two leading 2026 theoretical and spectroscopic frameworks for PC-000441, resolving their mutual contradiction and prescribing artifact-free experimental diagnostics; we do not claim a full solution of the strongly correlated low-temperature 2D Hubbard or three-band Emery model, nor do we directly measure normal-state $T > T_c$ shot noise.)*

Physics Commons problem **PC-000441** asks what microscopic mechanism produces the antinodal normal-state pseudogap below $T^*$ in underdoped hole-doped cuprates, and requires clarifying the respective roles of preformed Cooper pairs, short-range Mott-singlet/magnetic correlations, and competing intertwined electronic orders. As documented by the three listed PC-441 sources and 2024–2026 literature, two landmark 2026 results placed the field in direct tension:

1. **Restated as open in the normal state ($T > T_c$)**: Kokkinis & Chubukov (*Nat. Commun.* **17**, 1075, 2026; `arXiv:2505.11727`) showed that one-loop and two-loop thermal AF spin fluctuations quantitatively explain the weak pseudogap in electron-doped NCCO ($\xi = 10a$, $\lambda_{\mathrm{th}} = 0.85$), noting in Appendix B that the two-loop rainbow ($\Sigma^{(2A)}$) and vertex ($\Sigma^{(2B)}$) diagrams have nearly equal and opposite magnitudes despite the $\mathrm{SU}(2)$ factor $-1/3$, and explicitly left open why and how this thermal precursor paradigm fails in underdoped hole-doped cuprates where $\xi_{\mathrm{AF}} \sim 2\text{--}3\,a$ is short, $\Delta_{\mathrm{PG}} > v_F\xi^{-1}$, and strong correlations / intertwined orders / FL* physics enter (consistent with DiagMC in Šimkovic et al., *Science* 2024, TPSC+ limits in Vilk & Tremblay, *PRX* 2026, and FL* reviews in Bonetti et al., *RPP* 2026).
2. **Claimed exclusion in the superconducting state ($T \ll T_c$)**: Niu et al. (*Science* **394**, 682, Nov 2026; `arXiv:2409.15928`) observed via local shot-noise STM in Bi-2212 at $T = 4.2\,\mathrm{K}$ that the pairing-onset energy $E_{\mathrm{pair}}$ extracted from the dip in $dq/dV$ tracks the heterogeneous local pseudogap peak $\Delta_{\mathrm{PG}} \in [25, 70]\,\mathrm{meV}$ with unit slope, and—based on a truncated BTK simulation setting $\Delta_{\mathbf{k}}^{\mathrm{SC}} \equiv 0$ on the antinodal Fermi surface—concluded that their data *"unambiguously exclude a pure local-order origin of the pseudogap,"* favoring a pairing-driven pseudogap (revisiting Timusk & Statt, *RPP* 1999).

We directly resolve **both** open gaps:
- **In Part I**, we identify the exact geometric mechanism (hot-spot velocity crossing angle $\phi_0 < \phi_{0,\mathrm{crit}} = 0.75353\pi$) that destroys Kokkinis & Chubukov's two-loop thermal AF weak-pseudogap mechanism in hole-doped cuprates while explaining why it accidentally succeeded in electron-doped NCCO ($\phi_0 \approx \phi_0^*$).
- **In Part II**, we prove via exact Nambu–Keldysh scattering theory that $E_{\mathrm{pair}} = \Delta_{\mathrm{PG}}$ at $T \ll T_c$ does **not** exclude Class I competing local orders (axial CDW, $(\pi,\pi)$ SDW, $d$-density wave) coexisting with a smaller uniform $d$-wave pairing gap, diagnose the exact kinematic dilution and $1e$ Pauli-blocking artifacts in $dq/dV$, and derive sharp, quantitative shot-noise observables ($\mathcal{P}(V)$ peak ratio and bias-asymmetry ratio) that cleanly separate one-gap pairing, Class I order, Class III commuting CDW, and Class II FL*/YRZ states.

## Derivation

### Part I: Two-Loop Geometric Breakdown of Thermal Antiferromagnetic Precursor Theory

#### 1.1 Hot-Spot Geometry and Exact $t$–$t'$ Crossing-Angle Identity

Consider a 2D square-lattice tight-binding dispersion $\epsilon_{\mathbf{k}}$ with hot spots $\mathbf{k}_h$ defined by $\epsilon_{\mathbf{k}_h} = \epsilon_{\mathbf{k}_h + \mathbf{Q}} = 0$ for $\mathbf{Q} = (\pi, \pi)$. Along the magnetic Brillouin zone boundary $k_x + k_y = \pi$ in the first quadrant, $\mathbf{k}_h = (k_h, \pi - k_h)$ and $\mathbf{k}_h + \mathbf{Q} = (k_h + \pi, 2\pi - k_h)$ satisfy by $C_{4v}$ and inversion symmetry:
$$\mathbf{v}_1 \equiv \nabla_{\mathbf{k}}\epsilon_{\mathbf{k}_h} = (v_x, v_y),\qquad \mathbf{v}_2 \equiv \nabla_{\mathbf{k}}\epsilon_{\mathbf{k}_h + \mathbf{Q}} = (-v_y, -v_x),$$
with equal magnitudes $|\mathbf{v}_1| = |\mathbf{v}_2| = v_F = \sqrt{v_x^2 + v_y^2}$. The crossing angle $\phi_0 \in [\pi/2, \pi]$ between $\mathbf{v}_1$ and $\mathbf{v}_2$ satisfies
$$\cos\phi_0 = \frac{\mathbf{v}_1 \cdot \mathbf{v}_2}{v_F^2} = -\frac{2 v_x v_y}{v_x^2 + v_y^2}.$$
For the canonical $t$–$t'$ Hubbard dispersion $\epsilon_{\mathbf{k}} = -2t(\cos k_x + \cos k_y) - 4t'\cos k_x\cos k_y - \mu$, evaluating at $\mathbf{k}_h = (k_h, \pi - k_h)$ gives $v_x = 2\sin k_h(t - 2t'\cos k_h)$ and $v_y = 2\sin k_h(t + 2t'\cos k_h)$. Defining $r \equiv 2|t'/t|\cos k_h \ge 0$, we obtain the exact identity
$$\cos\phi_0 = -\frac{1 - r^2}{1 + r^2} \quad\Longleftrightarrow\quad \tan\!\left(\frac{\pi - \phi_0}{2}\right) = 2\left|\frac{t'}{t}\right|\cos k_h \qquad (r < 1).$$
*(Note: Kokkinis & Chubukov, `arXiv:2505.11727` Appendix B, write $\phi_0 = \pi/2 + \arctan(v_{Fy}/v_{Fx})$ in prose, omitting a factor of $2$ in the arctangent; the true geometric angle $\phi_0 = \pi/2 + 2\arctan(v_{Fy}/v_{Fx}) = \pi - 2\arctan r$ reproduces their reported value $\phi_0 = 0.86\pi$ for NCCO to $0.863615\pi$.)*

Because electron-doped cuprates ($n > 1$, NCCO: $t=0.39, t'=-0.09, \mu=-0.08\,\mathrm{eV}$) place hot spots near the Brillouin-zone diagonal ($k_h = 0.3437\pi$, small $\cos k_h = 0.471$), their velocities are nearly **antiparallel** ($\phi_0 = 0.8636\pi = 155.45^\circ$, large $v_F = 0.9956\,\mathrm{eV}\cdot a$). Conversely, hole-doped cuprates ($n < 1$) push hot spots close to the antinodal van Hove saddle point $(\pi, 0)$ (small $k_h$, large $\cos k_h$, plus finite $t''$), rotating the Fermi-surface sheets at $\mathbf{k}_h$ and $\mathbf{k}_h + \mathbf{Q}$ to be nearly **orthogonal** ($\phi_0 = 0.5211\pi = 93.80^\circ$ in Bi-2212 with $v_F = 0.1659\,\mathrm{eV}\cdot a$, $6.0\times$ smaller than NCCO; $\phi_0 = 0.5791\pi$ in Bi-2201; $\phi_0 = 0.6511\pi$ in underdoped Bi-2212 shifted by $+30\,\mathrm{meV}$).

#### 1.2 Exact Contour Residue Reduction of the Two-Loop Thermal AF Self-Energy

Measuring frequency $\omega$ and self-energies $\Sigma$ in units of $v_F\xi^{-1}$, and momenta $\mathbf{q}$ in units of $\xi^{-1}$ with $q_x$ aligned along $\mathbf{v}_1$ (so $\epsilon_{\mathbf{k}_h + \mathbf{q}} = q_x$ and $\epsilon_{\mathbf{k}_h + \mathbf{Q} + \mathbf{q}} = q_x\cos\phi_0 - q_y\sin\phi_0$, with $\sin\phi_0 > 0$), Kokkinis & Chubukov's one-loop and two-loop thermal self-energies (`arXiv:2505.11727` Eqs. 1, B1, B2) read in the upper half-plane $z \in \mathbb{C}_+$ ($\mathrm{Im}\,z > 0$):
$$\Sigma_{\mathrm{th}}^{(1)}(z) = \frac{\lambda_{\mathrm{th}}}{2\pi}\int \frac{d^2 q}{q^2 + 1}\frac{1}{z - q_x\cos\phi_0 + q_y\sin\phi_0} = -i\lambda_{\mathrm{th}}\,\frac{\ln\!\big(-iz + \sqrt{(-iz)^2 - 1}\big)}{\sqrt{(-iz)^2 - 1}},$$
$$\Sigma_{\mathrm{th}}^{(2A)}(\mathbf{k}_h, z) = \frac{\lambda_{\mathrm{th}}}{2\pi}\int \frac{d^2 q_1}{q_1^2 + 1}\frac{\Sigma_{\mathrm{th}}^{(1)}(z - q_{1x})}{(z - q_{1x}\cos\phi_0 + q_{1y}\sin\phi_0)^2},$$
$$\Sigma_{\mathrm{th}}^{(2B)}(\mathbf{k}_h, z) = -\frac{\lambda_{\mathrm{th}}^2}{12\pi^2}\int \frac{d^2 q_1\,d^2 q_2}{(q_1^2+1)(q_2^2+1)}\frac{1}{(z - q_{1x}\cos\phi_0 + q_{1y}\sin\phi_0)(z - q_{2x}\cos\phi_0 + q_{2y}\sin\phi_0)(z - q_{1x} - q_{2x})},$$
where the relative factor $-1/3$ in $\Sigma^{(2B)}$ comes from the $\mathrm{SU}(2)$ Pauli-matrix trace $\sum_{a,b}\sigma^a\sigma^b\sigma^a\sigma^b = -3\hat{1}$ versus $(\sum_a \sigma^a\sigma^a)^2 = +9\hat{1}$ in $\Sigma^{(2A)}$.

Crucially, in the $(q_{1x}, q_{1y})$ frame, both $\Sigma_{\mathrm{th}}^{(1)}(z - q_{1x})$ and $(z - q_{1x} - q_{2x})^{-1}$ are **independent of $q_{1y}$ and $q_{2y}$**. For any $z \in \mathbb{C}_+$ and $\sin\phi_0 > 0$, the fermionic pole in $q_y$ sits at $q_y^{\mathrm{ferm}} = (q_x\cos\phi_0 - z)/\sin\phi_0$ in the **lower** half-plane ($\mathrm{Im}\,q_y^{\mathrm{ferm}} = -\mathrm{Im}\,z/\sin\phi_0 < 0$). Closing the $q_y$-contours in the **upper** half-plane encloses *only* the simple bosonic pole at $q_y = +i a(q_x)$ where $a(q) \equiv \sqrt{q^2 + 1}$. Evaluating the exact residues immediately collapses $\Sigma^{(2A)}$ to a single 1D integral and $\Sigma^{(2B)}$ to a 1D convolution:
$$\Sigma_{\mathrm{th}}^{(2A)}(\mathbf{k}_h, z) = \lambda_{\mathrm{th}} \int_{-\infty}^{\infty} \frac{dq}{2\sqrt{q^2+1}}\,\frac{\Sigma_{\mathrm{th}}^{(1)}(z - q)}{\big(z - q\cos\phi_0 + i\sqrt{q^2+1}\sin\phi_0\big)^2},$$
$$\Sigma_{\mathrm{th}}^{(2B)}(\mathbf{k}_h, z) = -\frac{\lambda_{\mathrm{th}}^2}{3}\int_{-\infty}^{\infty} ds\,\frac{H(s; z, \phi_0)}{z - s}, \qquad H(s; z, \phi_0) \equiv \int_{-\infty}^{\infty} dq\,h(q; z, \phi_0)\,h(s - q; z, \phi_0),$$
where
$$h(q; z, \phi_0) \equiv \frac{1}{2\sqrt{q^2+1}\,\big(z - q\cos\phi_0 + i\sqrt{q^2+1}\sin\phi_0\big)}.$$
For real frequencies $z = \omega + i0^+$, $H(s; \omega, \phi_0)$ is smooth and rapidly decaying, so the $s$-integral evaluates to machine precision via exact Sokhotski–Plemelj subtraction:
$$\int_{-\infty}^{\infty} \frac{H(s)}{\omega + i0^+ - s}\,ds = -i\pi H(\omega) - \int_0^{\infty} \frac{H(\omega + u) - H(\omega - u)}{u}\,du.$$

#### 1.3 Closed-Form Proof of the Exact Orthogonal Limit Theorem ($\phi_0 = \pi/2$)

Write the small-frequency expansion of any particle-hole-symmetric UHP self-energy at the hot spot as $\Sigma(z) = -i b_0 + a_1 z + i b_2 z^2 + O(z^3)$, so that on the positive Matsubara axis $z = i w$ ($w > 0$),
$$F(w) \equiv -\mathrm{Im}\,\Sigma(iw) = b_0 - a_1 w + b_2 w^2 + O(w^3),$$
while on the real axis $z = \omega + i0^+$, $\mathrm{Re}\,\Sigma(\omega) = a_1\omega + O(\omega^3)$ and $-\mathrm{Im}\,\Sigma(\omega) = b_0 - b_2\omega^2 + O(\omega^4)$. For one-loop $\Sigma^{(1)}$, expanding $\frac{\arccos w}{\sqrt{1-w^2}} = \frac{\pi}{2} - w + \frac{\pi}{4}w^2 + O(w^3)$ yields $(b_0^{(1)}, a_1^{(1)}, b_2^{(1)}) = (\frac{\pi}{2}, 1, \frac{\pi}{4})$.

At the orthogonal hot-spot limit $\phi_0 = \pi/2$ ($\cos\phi_0 = 0, \sin\phi_0 = 1$) with $\lambda_{\mathrm{th}} = 1$, set $z = iw$ ($w \ge 0$) and $a(q) = \sqrt{q^2+1}$:

1. **Rainbow diagram $\Sigma^{(2A)}$**: The denominator is $(z + i a(q))^2 = -(w + a(q))^2$, so
   $$F_A(w) = -\mathrm{Im}\,\Sigma^{(2A)}(iw) = \int_{-\infty}^{\infty} \frac{dq}{2 a(q)}\,\frac{\mathrm{Im}\,\Sigma^{(1)}(iw - q)}{(w + a(q))^2}.$$
   Since $\Sigma^{(1)}(iw - q) = -i f(w + iq)$ with $f(u) = \ln(u + \sqrt{u^2 - 1})/\sqrt{u^2 - 1}$, at $w = 0^+$ we have $f(iq) = (\frac{\pi}{2} - i\,\mathrm{arcsinh}\,q)/a(q)$, giving $\mathrm{Im}\,\Sigma^{(1)}(-q + i0^+) = -\frac{\pi}{2a(q)}$ and therefore
   $$b_0^{(2A)} = F_A(0) = -\frac{\pi}{4}\int_{-\infty}^{\infty} \frac{dq}{(q^2 + 1)^2} = -\frac{\pi}{4}\cdot\frac{\pi}{2} = -\frac{\pi^2}{8}.$$
   Differentiating $f(u)$ gives $f'(u) = (1 - u f(u))/(u^2 - 1)$, whence at $u = iq$, $\mathrm{Im}[\partial_w \Sigma^{(1)}(iw - q)]_{w=0} = -\mathrm{Re}[f'(iq)] = \frac{1 - q\,\mathrm{arcsinh}(q)/a(q)}{a(q)^2}$. Differentiating $F_A(w)$ at $w = 0$ and substituting $q = \sinh t$ ($dq = \cosh t\,dt$, $a = \cosh t$, $\int_{-\infty}^\infty \mathrm{sech}^4 t\,dt = 4/3$, integrating $t\sinh t\,\mathrm{sech}^5 t$ by parts):
   $$F_A'(0) = \frac{1}{2}\int_{-\infty}^{\infty} \frac{1 - t\tanh t}{\cosh^4 t}\,dt + \frac{\pi}{2}\int_{-\infty}^{\infty}\frac{dt}{\cosh^4 t} = \left(\frac{2}{3} - \frac{1}{6}\right) + \frac{2\pi}{3} = \frac{2\pi}{3} + \frac{1}{2},$$
   hence $a_1^{(2A)} = -F_A'(0) = -\!\left(\frac{2\pi}{3} + \frac{1}{2}\right)$.

2. **Crossed vertex diagram $\Sigma^{(2B)}$**: At $\phi_0 = \pi/2$, $h(q; iw) = \frac{-i}{2 a(q)(w + a(q))}$ is purely imaginary and even in $q$. Therefore $H(s; iw) = -K(s; w)$ with $K(s; w) = \int_{-\infty}^\infty \frac{dq}{4 a(q)(w+a(q))a(s-q)(w+a(s-q))} > 0$ real and even in $s$. Odd terms in $s$ drop out of $\int \frac{H(s)}{iw - s}\,ds$, leaving
   $$F_B(w) = -\mathrm{Im}\,\Sigma^{(2B)}(iw) = \frac{1}{3}\int_{-\infty}^{\infty} ds\,K(s; w)\,\frac{w}{w^2 + s^2}.$$
   As $w \to 0^+$, $\frac{w}{w^2 + s^2} \to \pi\delta(s)$, yielding
   $$b_0^{(2B)} = F_B(0^+) = \frac{\pi}{3}K(0; 0) = \frac{\pi}{12}\int_{-\infty}^{\infty}\frac{dq}{(q^2+1)^2} = +\frac{\pi^2}{24} = -\frac{1}{3}b_0^{(2A)}.$$
   Splitting $F_B(w) = \frac{\pi}{3}K(0; w) + \frac{1}{3}\int_{-\infty}^\infty [K(s; w) - K(0; w)]\frac{w}{w^2 + s^2}\,ds$ and differentiating at $w = 0^+$:
   - First term: $\frac{\pi}{3}\partial_w K(0; 0) = -\frac{\pi}{6}\int_{-\infty}^\infty \frac{dq}{(q^2+1)^{5/2}} = -\frac{\pi}{6}\cdot\frac{4}{3} = -\frac{2\pi}{9}$.
   - Second term: $K(s; 0) = \frac{1}{4}\int_{-\infty}^\infty \frac{dq}{(q^2+1)((s-q)^2+1)} = \frac{\pi}{2(s^2 + 4)}$ by elementary Lorentzian convolution, so $\frac{K(s; 0) - K(0; 0)}{s^2} = -\frac{\pi}{8(s^2 + 4)}$, whose integral over $s \in (-\infty, \infty)$ is $-\frac{\pi}{8}\cdot\frac{\pi}{2} = -\frac{\pi^2}{16}$. Multiplying by $\frac{1}{3}$ yields $-\frac{\pi^2}{48}$.
   Summing both terms gives $F_B'(0^+) = -\!\left(\frac{2\pi}{9} + \frac{\pi^2}{48}\right)$, hence
   $$a_1^{(2B)} = -F_B'(0^+) = +\!\left(\frac{2\pi}{9} + \frac{\pi^2}{48}\right). \qquad \square$$

#### 1.4 Curvature Criterion, Magic Angle $\phi_0^*$, Breakdown Boundary $\phi_{0,\mathrm{crit}}$, and Pair-Breaking $J_{\mathbf{k}_h}$

For the hot-spot spectral function $A(\mathbf{k}_h, \omega) = \frac{1}{\pi}\frac{I(\omega)}{(\omega - R(\omega))^2 + I(\omega)^2}$ with $I(\omega) = b_0 - b_2\omega^2 + O(\omega^4)$ ($b_0 > 0$ by causality) and $R(\omega) = a_1\omega + O(\omega^3)$, Taylor expansion at $\omega = 0$ yields
$$\pi A(\mathbf{k}_h, \omega) = \frac{1}{b_0}\left[1 + \frac{b_0 b_2 - (1 - a_1)^2}{b_0^2}\,\omega^2 + O(\omega^4)\right].$$
Thus a weak-pseudogap local minimum develops at $\omega = 0$ if and only if
$$\mathcal{C}(\lambda_{\mathrm{th}}, \phi_0) \equiv b_0(\lambda_{\mathrm{th}}) b_2(\lambda_{\mathrm{th}}) - \big(1 - a_1(\lambda_{\mathrm{th}})\big)^2 > 0.$$
At one loop, $\mathcal{C}^{(1)} = \frac{\pi^2}{8}\lambda_{\mathrm{th}}^2 - (1 - \lambda_{\mathrm{th}})^2 > 0$ recovers Kokkinis & Chubukov's exact Eq. (3) threshold $\lambda_{\mathrm{th},c}^{(1)} = [1 + \pi/(2\sqrt{2})]^{-1} = 0.47377$. At two loops, substituting $x(\lambda_{\mathrm{th}}) = \lambda_{\mathrm{th}} x^{(1)} + \lambda_{\mathrm{th}}^2 (x^{(2A)} + x^{(2B)})$ for $x \in \{b_0, a_1, b_2\}$ subject to the causality ceiling $\lambda_{\mathrm{th}} < \lambda_{\max}(\phi_0) = -b_0^{(1)}/b_0^{(2)}$ (whenever $b_0^{(2)} < 0$):
- As $\phi_0$ increases from $\pi/2$ toward $\pi$, the crossed denominator $z - q\cos\phi_0 + i a(q)\sin\phi_0$ rotates toward the real axis, strongly enhancing $|\Sigma^{(2B)}|$ relative to $|\Sigma^{(2A)}|$. Exact zero-frequency cancellation $b_0^{(2A)} + b_0^{(2B)} = 0$ occurs at the **magic angle $\phi_0^* = 0.86396\pi$ ($155.51^\circ$)**—just $0.06^\circ$ from electron-doped NCCO ($\phi_0 = 0.8636\pi$), explaining Kokkinis & Chubukov's observation of near-equal magnitudes at $\lambda_{\mathrm{th}} = 0.85$ ($\mathrm{Im}\,\Sigma^{(2A)}(0) = +1.8558$, $\mathrm{Im}\,\Sigma^{(2B)}(0) = -1.8511$, sum $+0.0047$) and yielding a reduced two-loop threshold $\lambda_{\mathrm{th},c}^{(2)} = 0.18448 < \lambda_{\mathrm{th},c}^{(1)}$.
- Conversely, as $\phi_0$ decreases below **$\phi_{0,\mathrm{crit}} = 0.75353\pi$ ($135.63^\circ$)** (equivalent in the $t$–$t'$ model to $r > r_{\mathrm{crit}} = 0.4077$, i.e. $|t'/t|\cos k_h > 0.2039$), both $a_1^{(2)} < 0$ and $b_2^{(2)} < 0$ turn strongly negative (at $\phi_0 = \pi/2$: $b_0^{(2)} = -0.8225$, $a_1^{(2)} = -1.6906$, $b_2^{(2)} = -2.5026$), forcing $\mathcal{C}(\lambda_{\mathrm{th}}, \phi_0) < 0$ for **all** causal $\lambda_{\mathrm{th}} \in (0, \lambda_{\max})$. Global real-frequency evaluations confirm $A^{\text{2-loop}}(\mathbf{k}_h, \omega)$ never develops a pseudogap dip for Bi-2212 or Bi-2201.
- Simultaneously, Kokkinis & Chubukov's thermal pair-breaking factor in the $d$-wave gap equation (Eq. 7 of `arXiv:2505.11727`),
  $$J_{\mathbf{k}_h} = \lambda_{\mathrm{th}} \int_{\mathrm{BZ}} \frac{d^2 q}{2\pi}\,\frac{1}{q_\parallel^2 + q_\perp^2 + 1}\,\frac{1 - \Delta(\mathbf{k}_h + \mathbf{q}\xi^{-1})/\Delta(\mathbf{k}_h)}{q_\perp^2 + \omega_m^2},$$
  scales as $O((k_h \xi)^{-2})$ only for large $\xi$. Evaluating $J_{\mathbf{k}_h}$ on the exact full Brillouin zone for $d$-wave $\Delta_{\mathbf{k}} \propto \cos k_x - \cos k_y$ at $\lambda_{\mathrm{th}} = 0.85$ shows that moving from NCCO ($\xi = 10a$: $J = 0.0596$ at $\omega_m = 1.0$, $0.1208$ at $\omega_m = 0.5$) to hole-doped Bi-2212 at short correlation lengths amplifies pair breaking $2.35\times$ at $\xi = 3a$ ($J = 0.1398, 0.2829$) and $3.16\times$ at $\xi = 2a$ ($J = 0.1885, 0.3851$).

---

### Part II: Exact Nambu–Keldysh Shot-Noise Spectroscopy of Two-Gap Cuprates

#### 2.1 Exact Green's-Function Reflection Matrix and Anantram–Datta Current and Noise

For a single-channel normal STM tip with energy-independent transmission $\tau = \frac{4\alpha}{(1+\alpha)^2}$ (equivalently $\alpha = \frac{1-\sqrt{1-\tau}}{1+\sqrt{1-\tau}}$, BTK barrier $Z^2 = (1-\tau)/\tau$) tunneling into a sample channel characterized by an arbitrary dimensionless retarded $2\times 2$ Nambu local Green's function $\hat{g}_R^r(E)$ (normalized so $\hat{g}_R^r = -i\hat{1}$ in the normal metal), solving the exact Dyson equation at the point contact gives the **exact all-orders-in-$\tau$ $2\times 2$ Nambu reflection matrix**:
$$\hat{r}(E) = \begin{pmatrix} r_{ee}(E) & r_{eh}(E) \\ r_{he}(E) & r_{hh}(E) \end{pmatrix} = \hat{1} - 2i\Big[i\hat{1} - \alpha\,\hat{\tau}_3\,\hat{g}_R^r(E)\,\hat{\tau}_3\Big]^{-1}.$$
For a BCS superconductor with Dynes broadening $\varepsilon = E + i\Gamma$ and gap $\Delta$, $\hat{g}_R^r(E) = -\frac{i}{\sqrt{\varepsilon^2 - \Delta^2}}(\varepsilon\hat{1} + \Delta\hat{\tau}_1)$ (branch $\mathrm{Im}\sqrt{\varepsilon^2 - \Delta^2} > 0$), and $A(E) \equiv |r_{he}(E)|^2$, $B(E) \equiv |r_{ee}(E)|^2$ reproduce Niu et al.'s SM p. 15 BTK expressions identically (verified to $3.66\times 10^{-19}$ and $2.22\times 10^{-15}$).

For an arbitrary particle-hole-asymmetric, multi-orbital, or Dynes-broadened ($\Gamma > 0$, non-unitary $\hat{r}$) superconductor at bias $V$ and temperature $T$, define $A_e = |r_{he}|^2$, $B_e = |r_{ee}|^2$, $A_h = |r_{eh}|^2$, $B_h = |r_{hh}|^2$, quasiparticle transmissions $T_e = 1 - B_e - A_h$ and $T_h = 1 - B_h - A_e$, and tip/sample Fermi functions $f_e(E) = f(E - eV)$, $f_h(E) = f(E + eV)$, $f_R(E) = f(E)$. By unitarity of the enlarged Nambu scattering matrix (tip + bulk/Dynes reservoir $R$), the exact Anantram–Datta current and zero-frequency shot-noise spectral power (in units where $e = 1$, $I_0 = e/h$, $S_0 = 2e^2/h$) are:
$$I(V) = \int dE\,\Big[ Q_{ee}(f_e - f_R) + Q_{hh}(f_h - f_R) \Big], \qquad Q_{ee} = 1 - B_e + A_e,\quad Q_{hh} = -(1 - B_h + A_h),$$
$$S(V) = \int dE\,\Big[ Q_{ee}^2 f_e(1-f_e) + Q_{hh}^2 f_h(1-f_h) + Q_{eh}^2 \big(f_e(1-f_h) + f_h(1-f_e)\big)$$
$$\qquad\qquad\quad + M_{eR}^2 \big(f_e(1-f_R) + f_R(1-f_e)\big) + M_{hR}^2 \big(f_h(1-f_R) + f_R(1-f_h)\big) + \mathrm{Tr}(M_{RR}^2) f_R(1-f_R) \Big],$$
where $Q_{eh}^2 = |r_{ee}^* r_{eh} - r_{he}^* r_{hh}|^2$, $M_{eR}^2 = B_e + A_e - (B_e - A_e)^2 - Q_{eh}^2$, $M_{hR}^2 = B_h + A_h - (B_h - A_h)^2 - Q_{eh}^2$, and $\mathrm{Tr}(M_{RR}^2) = T_e^2 + T_h^2 - 2|r_{ee}r_{he}^* + r_{eh}r_{hh}^*|^2$. At $V = 0$, this satisfies the exact Johnson–Nyquist fluctuation-dissipation theorem $S(0) = 4 k_B T G(0)$ for arbitrary $\tau$, $\Gamma$, and particle-hole asymmetry (verified to `0.00e+00` at $\tau = 0.3$). In the particle-hole-symmetric single-band case ($A_e = A_h = A$, $B_e = B_h = B$, $T_N = 1 - A - B$), the exact excess shot-noise kernel simplifies to $S_{\mathrm{ex}}(E) = B(1-B) + A(1-A) + 2AB = T_N(1 - T_N) + 4A(1 - A) - 2A T_N$, whereas the leading-in-$\tau$ pure-$2e$ kernel is $S_{2e}(E) = T_N + 4A$.

#### 2.2 Complete BdG Symmetry Classification of Non-Pairing Pseudogap + $d$-Wave SC

A non-pairing antinodal pseudogap $H_{\mathrm{PG}}$ coexisting below $T_c$ with $d$-wave superconductivity $H_{\mathrm{SC}}$ falls into exactly three algebraic classes:
- **Class I (Anticommuting, $\{H_{\mathrm{PG}}, H_{\mathrm{SC}}\} = 0$)**: In the 4-component Nambu–density-wave spinor $\Psi_{\mathbf{k}} = (c_{\mathbf{k}\uparrow}, c_{-\mathbf{k}\downarrow}^\dagger, c_{\mathbf{k}+\mathbf{Q}\uparrow}, c_{-\mathbf{k}-\mathbf{Q}\downarrow}^\dagger)^T$ with Pauli matrices $\sigma_\mu$ (wavevector/patch) and $\tau_\nu$ (Nambu), kinetic energy $K = \xi_{\mathbf{k}}\sigma_3\tau_3$ (nested hot/antinodal regions $\xi_{\mathbf{k}+\mathbf{Q}} = -\xi_{\mathbf{k}}$):
  - Axial antinodal CDW ($\Delta_{\mathbf{k}+\mathbf{Q}} = +\Delta_{\mathbf{k}}$): $H_{\mathrm{PG}} = M_{\mathbf{k}}\sigma_1\tau_3$, $H_{\mathrm{SC}} = \Delta_{\mathbf{k}}\sigma_0\tau_1$.
  - Commensurate $(\pi,\pi)$ SDW ($\Delta_{\mathbf{k}+\mathbf{Q}} = -\Delta_{\mathbf{k}}$): $H_{\mathrm{PG}} = M_{\mathbf{k}}\sigma_1\tau_0$, $H_{\mathrm{SC}} = \Delta_{\mathbf{k}}\sigma_3\tau_1$.
  - Orbital $d$-density wave ($\Delta_{\mathbf{k}+\mathbf{Q}} = -\Delta_{\mathbf{k}}$): $H_{\mathrm{PG}} = M_{\mathbf{k}}\sigma_2\tau_0$, $H_{\mathrm{SC}} = \Delta_{\mathbf{k}}\sigma_3\tau_1$.
- **Class II (Hybridized non-pairing pole — FL* Ancilla & YRZ)**: Physical electrons $c_{\mathbf{k}}$ hybridize ($\Phi_{\mathbf{k}}$) with an auxiliary band $f_{\mathbf{k}}$ (with dispersion $\epsilon_{f,\mathbf{k}}$ and optional spinon pairing $\Delta_{f,\mathbf{k}}$), yielding via exact Schur complement
  $$\hat{G}_c^{-1}(\mathbf{k}, z) = \begin{pmatrix} z - \epsilon_{c,\mathbf{k}} - \frac{\Phi_{\mathbf{k}}^2(z + \epsilon_{f,\mathbf{k}})}{z^2 - \epsilon_{f,\mathbf{k}}^2 - \Delta_{f,\mathbf{k}}^2} & -\Delta_{c,\mathbf{k}} + \frac{\Phi_{\mathbf{k}}^2\Delta_{f,\mathbf{k}}}{z^2 - \epsilon_{f,\mathbf{k}}^2 - \Delta_{f,\mathbf{k}}^2} \\ -\Delta_{c,\mathbf{k}} + \frac{\Phi_{\mathbf{k}}^2\Delta_{f,\mathbf{k}}}{z^2 - \epsilon_{f,\mathbf{k}}^2 - \Delta_{f,\mathbf{k}}^2} & z + \epsilon_{c,\mathbf{k}} - \frac{\Phi_{\mathbf{k}}^2(z - \epsilon_{f,\mathbf{k}})}{z^2 - \epsilon_{f,\mathbf{k}}^2 - \Delta_{f,\mathbf{k}}^2} \end{pmatrix}.$$
  Setting $\Phi_{\mathbf{k}} = \Delta_R(\mathbf{k})$, $\epsilon_{f,\mathbf{k}} = -\xi_0(\mathbf{k})$, $\Delta_{f,\mathbf{k}} = 0$ recovers the exact YRZ superconducting Gor'kov Green's function (`cond-mat/0602164`, Eqs. 684–703); taking $\Phi_{\mathbf{k}} = \Phi$ constant with Mascot et al.'s Bi-2201 dispersions (`arXiv:2111.13703`) gives the FL* Ancilla Layer Model.
- **Class III (Commuting, $[H_{\mathrm{PG}}, H_{\mathrm{SC}}] = 0$)**: Diagonal $(\pi,\pi)$ CDW ($\Delta_{\mathbf{k}+\mathbf{Q}} = -\Delta_{\mathbf{k}}$), where $H_{\mathrm{PG}} = M_{\mathbf{k}}\sigma_1\tau_3$ commutes with $H_{\mathrm{SC}} = \Delta_{\mathbf{k}}\sigma_3\tau_1$, splitting the spectrum into two distinct gap branches $E_{\mathbf{k},\pm} = |M_{\mathbf{k}} \pm \Delta_{\mathbf{k}}|$.

#### 2.3 Proof of Theorem 1 (Class I Andreev Resonance Pinning & Suppression Law)

For all three Class I Hamiltonians, $H_{\mathrm{BdG}}(\mathbf{k}) = \xi_{\mathbf{k}}\sigma_3\tau_3 + H_{\mathrm{PG}} + H_{\mathrm{SC}}$ squares to a scalar multiple of the $4\times 4$ identity because $\{\sigma_3\tau_3, H_{\mathrm{PG}}\} = \{\sigma_3\tau_3, H_{\mathrm{SC}}\} = \{H_{\mathrm{PG}}, H_{\mathrm{SC}}\} = 0$:
$$H_{\mathrm{BdG}}(\mathbf{k})^2 = \big(\xi_{\mathbf{k}}^2 + M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2\big)\,\hat{1}_4 \equiv \big(\xi_{\mathbf{k}}^2 + E_{\mathbf{k}}^2\big)\,\hat{1}_4.$$
Inverting $(z\hat{1}_4 - H_{\mathrm{BdG}})$ immediately gives
$$\hat{G}_4(\mathbf{k}, z) = \frac{z\hat{1}_4 + \xi_{\mathbf{k}}\sigma_3\tau_3 + H_{\mathrm{PG}} + H_{\mathrm{SC}}}{z^2 - \xi_{\mathbf{k}}^2 - E_{\mathbf{k}}^2}.$$
Because $H_{\mathrm{PG}}$ is strictly off-diagonal in patch space ($\sigma_1$ or $\sigma_2$), projecting onto the physical $\mathbf{k}$ patch ($\sigma_3 = +1$) eliminates $H_{\mathrm{PG}}$ identically from the numerator while retaining $E_{\mathbf{k}} = \sqrt{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}$ in the denominator. Performing the $\xi_{\mathbf{k}}$ contour integral $\hat{g}_R^r(\mathbf{k}, E) = \frac{1}{\pi}\int_{-\infty}^\infty d\xi\,\hat{G}_{2\times 2}(\xi, \varepsilon)$ gives identically for axial CDW, $(\pi,\pi)$ SDW, and $d$-density wave:
$$\hat{g}_R^r(\mathbf{k}, E) = -\frac{i}{\sqrt{\varepsilon^2 - E_{\mathbf{k}}^2}}\big(\varepsilon\hat{1} + \Delta_{\mathbf{k}}\hat{\tau}_1\big), \qquad E_{\mathbf{k}} = \sqrt{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}.$$
Substituting this into the exact reflection matrix $\hat{r}(E)$ with $\Gamma \to 0^+$ and $|E| < E_{\mathbf{k}}$ (setting $s = \sqrt{E_{\mathbf{k}}^2 - E^2} > 0$) yields the **exact all-orders-in-$\tau$ sub-gap Andreev reflection probability**:
$$R_A^{\mathrm{Class\,I}}(\mathbf{k}, E) = \frac{4\alpha^2 \Delta_{\mathbf{k}}^2 (E_{\mathbf{k}}^2 - E^2)}{\big[(1 + \alpha^2)(E_{\mathbf{k}}^2 - E^2) - \alpha^2 M_{\mathbf{k}}^2\big]^2 + 4\alpha^2 E^2 (E_{\mathbf{k}}^2 - E^2)}.$$
Differentiating with respect to $E^2$ locates the exact sub-gap Andreev resonance peak at
$$E_* = E_{\mathbf{k}}\sqrt{1 - \frac{\alpha^2}{1 + \alpha^2}\,\frac{M_{\mathbf{k}}^2}{E_{\mathbf{k}}^2}} = E_{\mathbf{k}}\!\left[1 - \frac{\tau^2}{32}\frac{M_{\mathbf{k}}^2}{E_{\mathbf{k}}^2} + O(\tau^3)\right], \qquad R_A^{\mathrm{Class\,I}}(\mathbf{k}, E_*) = \frac{\Delta_{\mathbf{k}}^2}{E_*^2}.$$
At the STM tunneling transmission $\tau = 2.5\times 10^{-3}$ ($\alpha = 6.258\times 10^{-4}$), the resonance shift is $-1.737\times 10^{-7}\,E_{\mathbf{k}}$—completely unresolvable experimentally—so the Andreev peak is **rigorously pinned to the total pseudogap edge $E_{\mathbf{k}} = \sqrt{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}$, NOT to $\Delta_{\mathbf{k}}$**. Moreover, in the realistic STM tunneling regime ($\tau \ll 1$ and $\Gamma \gg \tau E_{\mathbf{k}}$), expanding $\hat{r}(E)$ to leading order in $\alpha \simeq \tau/4$ proves:
$$T_N^{\mathrm{Class\,I}}(\mathbf{k}, E) = T_N^{\mathrm{BCS}}(E; E_{\mathbf{k}}) + O(\tau^2), \qquad R_A^{\mathrm{Class\,I}}(\mathbf{k}, E) = \frac{\Delta_{\mathbf{k}}^2}{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}\,R_A^{\mathrm{BCS}}(E; E_{\mathbf{k}}) + O(\tau^3).$$
Thus a Class I non-pairing order $M_{\mathbf{k}}$ preserves the *exact* energy lineshape of both $dI/dV$ and the $2e$ Andreev conductance at $E_{\mathbf{k}}$, rescaling only the $2e$ Andreev **amplitude** by the antinodal pairing fraction $f_{\mathrm{pair}}(\mathbf{k}) \equiv \Delta_{\mathbf{k}}^2 / (M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2)$. $\square$

#### 2.4 Proof of Theorem 2 (Three-Way $dq/dV$ Identity & Artifact-Free Diagnostic $\mathcal{P}(V)$)

Write the total current as $I(V) = I_N(V) + I_A(V)$ where $I_N = \int T_N\,\Delta f\,dE$ and $I_A = \int 2A\,\Delta f\,dE$. Expanding the exact shot-noise kernel gives $S_{\mathrm{ex}} = (I_N + 2I_A) - (I_N^{(2)} + I_A^{(2)}) = I + I_A - I_{\mathrm{Pauli}}$, where $I_{\mathrm{Pauli}} = \int (T_N^2 + 4A^2 + 2AT_N)\,\Delta f\,dE$ is the $O(\tau^2)$ Pauli-blocking reduction. Dividing by $I$ yields $q_{\mathrm{ex}}(V) = 1 + \frac{I_A}{I} - \frac{I_{\mathrm{Pauli}}}{I}$, and differentiating with respect to $V$ gives the **exact three-way differential identity**:
$$\frac{dq_{\mathrm{ex}}}{dV} = \underbrace{+\frac{1}{I}\frac{dI_A}{dV}}_{\ge\,0\text{ (true }2e\text{ onset)}} \underbrace{-\frac{I_A}{I^2}\frac{dI}{dV}}_{<\,0\text{ (kinematic dilution)}} \underbrace{-\frac{d}{dV}\!\left(\frac{I_{\mathrm{Pauli}}}{I}\right)}_{\text{dominated by }-T_N^2\text{ Pauli blocking}}.$$
Two sharp consequences follow immediately:
1. Near the antinodal coherence peak $V = V_{\mathrm{PG}}$, the true $2e$ Andreev onset $+\frac{1}{I}\frac{dI_A}{dV}$ is **positive** (it pushes $dq/dV$ *up*, not down). The negative dip in $dq/dV$ used by Niu et al. to define $E_{\mathrm{pair}}$ arises exclusively from the second term (kinematic dilution by the $dI/dV$ peak) and the third term ($1e$ Pauli blocking $-T_N^2$, which spikes sharply at $V_{\mathrm{PG}}$ because $T_N(E) \propto \tau N_{\mathrm{DOS}}(E)$ peaks there). Remarkably, even in a **100% non-pairing pseudogap ($\Delta_{\mathrm{SC}} \equiv 0$, $I_A \equiv 0$)**, the Pauli term $-\frac{1}{I}\frac{d}{dV}\int T_N^2\Delta f\,dE$ generates a prominent dip right at $V_{\mathrm{PG}} = 55.25\,\mathrm{mV}$ (`-0.2574 e/V`), accounting for **57.2%** of Niu et al.'s entire one-gap dip at $\Gamma = 0.6\,\mathrm{meV}$!
2. To eliminate both artifacts, define the **differential excess pair-noise conductance** from the Pauli-corrected effective charge $q_{2e}(V) \equiv 1 + I_A(V)/I(V)$ (obtained experimentally by subtracting the $O(\tau^2)$ $1e$ binomial term or directly from $S - 2eI + 2eI_N^{(2)}$):
   $$\mathcal{P}(V) \equiv \frac{d}{dV}\Big[\big(q_{2e}(V) - 1\big)\,I(V)\Big] \equiv \frac{dI_A}{dV}(V).$$
   By Theorem 1, normalizing its antinodal peak height by $\tau\,(dI/dV)|_{V_{\mathrm{PG}}}$,
   $$\mathcal{R}_{\mathrm{AN}} \equiv \frac{\mathcal{P}(V_{\mathrm{PG}})}{\tau\,(dI/dV)_{V_{\mathrm{PG}}}},$$
   cancels the tip transmission $\tau$, the Dynes broadening $\Gamma$ (for fixed $\Gamma/\Delta_{\mathrm{PG}}$), and the van Hove DOS, so the ratio relative to the one-gap benchmark directly measures the local antinodal pairing fraction:
   $$\frac{\mathcal{R}_{\mathrm{AN}}(\mathbf{r})}{\mathcal{R}_{\mathrm{1\text{-}gap}}(\Delta_{\mathrm{PG}}(\mathbf{r}))} = \frac{\Delta_0^{\mathrm{SC}\,2}}{M_0(\mathbf{r})^2 + \Delta_0^{\mathrm{SC}\,2}} = \left(\frac{\Delta_0^{\mathrm{SC}}}{\Delta_{\mathrm{PG},0}(\mathbf{r})}\right)^2. \qquad \square$$
   By contrast, in **Class III** (commuting CDW, $E_{\mathbf{k},\pm} = |M_{\mathbf{k}} \pm \Delta_{\mathbf{k}}|$), the local Green's function is an equal superposition of two gaps, $\hat{g}_R^r = -\frac{i}{2}\sum_{\eta=\pm}\frac{1}{\sqrt{\varepsilon^2 - E_{\mathbf{k},\eta}^2}}(\varepsilon\hat{1} + \eta E_{\mathbf{k},\eta}\hat{\tau}_1)$, producing **two** pure-$2e$ dips at $|M_0 - \Delta_0|$ and $M_0 + \Delta_0$.

#### 2.5 Proof of Theorem 3 (Exact Particle-Hole Charge-Noise Identity & FL*/YRZ Constraint)

For any BdG Hamiltonian $H_{\mathrm{BdG}}$ (including arbitrary multi-orbital FL* ancilla hybridization $\Phi_{\mathbf{k}}$, particle-hole-asymmetric dispersions $\epsilon_{c,\mathbf{k}}, \epsilon_{f,\mathbf{k}}$, and momentum-dependent gaps $\Delta_{c,\mathbf{k}}, \Delta_{f,\mathbf{k}}$), exact Nambu charge conjugation $\mathcal{C} = \tau_1 \mathcal{K}$ satisfies $\mathcal{C} H_{\mathrm{BdG}}(\mathbf{k}) \mathcal{C}^{-1} = -H_{\mathrm{BdG}}(-\mathbf{k})$. Under time-reversal / inversion symmetry ($\epsilon(-\mathbf{k}) = \epsilon(\mathbf{k})$), the retarded local Green's function obeys
$$g_{11}(-E) = -g_{22}^*(E), \qquad g_{12}(-E) = -g_{21}^*(E).$$
Substituting into $\hat{r}(E) = \hat{1} - 2i[i\hat{1} - \alpha\hat{\tau}_3\hat{g}_R^r(E)\hat{\tau}_3]^{-1}$ gives $r_{he}(-E) = -r_{eh}^*(E)$ and, by reciprocity of the spin-singlet Nambu matrix ($g_{12} = g_{21} \implies r_{he} = r_{eh}$),
$$R_A(-E) = |r_{he}(-E)|^2 = |r_{eh}(E)|^2 = |r_{he}(E)|^2 = R_A(+E) \qquad \forall E \in \mathbb{R},$$
even when the normal quasiparticle transmission $T_e(E) \neq T_e(-E)$ is arbitrarily particle-hole asymmetric! Integrating $I_A(V) = \int 2 R_A(E)[f(E - eV) - f(E + eV)]\,dE$ immediately proves $I_A(-V) = -I_A(+V)$, and hence the **exact tunneling particle-hole charge-noise identity**:
$$\big(q_{2e}(+V) - 1\big)\,I(+V) \equiv \big(q_{2e}(-V) - 1\big)\,|I(-V)| \quad\Longleftrightarrow\quad \frac{q_{2e}(+V) - 1}{q_{2e}(-V) - 1} = \frac{|I(-V)|}{|I(+V)|}. \qquad \square$$
Consequently, any model with a strongly particle-hole-asymmetric tunneling conductance $|I(-V)| \neq |I(+V)|$—a hallmark of Class II FL* ancilla states where hybridization $\Phi$ pushes the upper hybridized band above $E_F$ on the positive-bias side—must exhibit an equally large, locked bias asymmetry in the excess effective charge $q_{2e}(\pm V) - 1$, providing a direct quantitative test against Bi-2212 noise-STM data.

## Verification

All analytical theorems, closed-form identities, and full Brillouin-zone numerical evaluations are independently verified by the standalone script `/workspace/submission/PC-000441/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network access, zero external file dependencies). Executed from `/tmp` with `PYTHONPATH=""`:

```bash
cd /tmp && PYTHONPATH="" python3 /workspace/submission/PC-000441/verify.py
```

Exit code: **`0`**; total wall-clock runtime: **`9.29 s`**.

### Part I Verification Summary (Thermal AF Precursor Breakdown)

1. **Hot-spot geometry (`[1.1]`)**: Exact $t$–$t'$ identity verified on NCCO to `8.90e-11` ($\phi_0 = 0.863615\pi$). Published dispersion metrics:

| System (Published Dispersion) | $n$ | $\mathbf{k}_h/\pi$ | $v_F$ ($\mathrm{eV}\cdot a$) | $\phi_0/\pi$ | $\phi_0$ (deg) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| NCCO ($e$-doped, Kokkinis–Chubukov 2026) | $1.118$ | $(0.3437, 0.6563)$ | $0.9956$ | $0.8636$ | $155.45^\circ$ |
| Bi-2212 ($h$-doped, Norman 1995; $\epsilon(\pi,0)=-34.00\,\mathrm{meV}$) | $0.827$ | $(0.1780, 0.8220)$ | $0.1659$ | $0.5211$ | $93.80^\circ$ |
| Bi-2212 UD ($+30\,\mathrm{meV}$ shift) | $0.683$ | $(0.0745, 0.9255)$ | $0.0523$ | $0.6511$ | $117.20^\circ$ |
| Bi-2201 ($h$-doped, Mascot 2022) | $0.734$ | $(0.0994, 0.9006)$ | $0.2855$ | $0.5791$ | $104.24^\circ$ |

2. **Exact orthogonal-limit theorem at $\phi_0 = \pi/2$ (`[1.2]`)**:
   - $b_0^{(2A)} = -1.233700550136$ vs $-\pi^2/8$ (error `1.73e-14`); $b_0^{(2B)} = +0.411233516712$ vs $+\pi^2/24$ (error `1.31e-13`); exact ratio $-\Sigma^{(2B)}(0)/\Sigma^{(2A)}(0) = 0.333333333333$.
   - $a_1^{(2A)} = -2.59439437$ vs $-(2\pi/3 + 1/2) = -2.59439510$ (error `7.36e-07`); $a_1^{(2B)} = +0.90375044$ vs $+(2\pi/9 + \pi^2/48) = +0.90374846$ (error `1.98e-06`).

3. **Two-loop cancellation ratio and phase boundary across $\phi_0$ (`[1.3]`–`[1.4]`)**:
   - Magic angle $\phi_0^* = 0.86396\pi$ ($155.51^\circ$); exact breakdown boundary $\phi_{0,\mathrm{crit}} = 0.75353\pi$ ($135.63^\circ$, $r_{\mathrm{crit}} = 0.4077$, $|t'/t|\cos k_h > 0.2039$); one-loop threshold $\lambda_{\mathrm{th},c}^{(1)} = 0.47377$.
   - NCCO benchmark at $\lambda_{\mathrm{th}} = 0.85, \omega = 0$: $\mathrm{Im}\,\Sigma^{(2A)} = +1.8558$, $\mathrm{Im}\,\Sigma^{(2B)} = -1.8511$, sum $+0.0047$; $A^{\text{2-loop}}(\mathbf{k}_h, \omega)$ has dip $A_2(0) = 0.2391$ and peak $0.5696$ at $\omega = \pm 0.30\,v_F\xi^{-1}$, matching Kokkinis & Chubukov Figs. 8b, 8d, 9c.

| $\phi_0/\pi$ | $-\Sigma^{(2B)}/\Sigma^{(2A)}$ | $b_0^{(2)}$ | $a_1^{(2)}$ | $b_2^{(2)}$ | $\lambda_{\mathrm{th},c}^{(2)}$ | Physical System |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| $0.9000$ | $1.34471$ | $+0.9832$ | $+16.0793$ | $+108.9092$ | $0.12552$ | — |
| $0.8636$ | $0.99749$ | $-0.0064$ | $+5.6278$ | $+35.2582$ | $0.18448$ | NCCO ($e$-doped, KC 2026) |
| $0.8000$ | $0.70016$ | $-0.6495$ | $+0.1686$ | $+6.0020$ | $0.33346$ | — |
| $0.7537$ | $0.58182$ | $-0.8106$ | $-1.0515$ | $+0.6200$ | $0.81542$ | $\phi_{0,\mathrm{crit}}$ boundary |
| $0.7000$ | $0.49159$ | $-0.8771$ | $-1.5918$ | $-1.6166$ | **NONE** | Breakdown regime |
| $0.6511$ | $0.43459$ | $-0.8866$ | $-1.7530$ | $-2.3261$ | **NONE** | Bi-2212 UD ($+30\,\mathrm{meV}$) |
| $0.5791$ | $0.37625$ | $-0.8639$ | $-1.7713$ | $-2.5767$ | **NONE** | Bi-2201 (Mascot 2022) |
| $0.5211$ | $0.34319$ | $-0.8340$ | $-1.7162$ | $-2.5367$ | **NONE** | Bi-2212 (Norman 1995) |
| $0.5000$ | $0.33333$ | $-0.8225$ | $-1.6906$ | $-2.5026$ | **NONE** | Orthogonal limit (exact) |

   - Global real-axis check (`[1.4]`): For Bi-2201 ($\lambda_{\mathrm{th}} = 0.50, 0.85, 1.20, 1.50$) and Bi-2212 ($\lambda_{\mathrm{th}} = 0.50, 0.85, 1.20, 1.50, 1.80$), causality holds ($\mathrm{Im}\,\Sigma_{\mathrm{tot}} < 0$) and $\arg\max_\omega A^{\text{2-loop}}(\mathbf{k}_h, \omega) = 0.00$ (`PG=False`) in every case.
   - Thermal pair-breaking residual $J_{\mathbf{k}_h}$ (`[1.5]`, $\lambda_{\mathrm{th}} = 0.85$): NCCO ($\xi = 10a$): `0.0596` ($\omega_m=1.0$), `0.1208` ($\omega_m=0.5$); Bi-2212 ($\xi = 3a$): `0.1398`, `0.2829` (`2.35x`); Bi-2212 ($\xi = 2a$): `0.1885`, `0.3851` (`3.16x`).

### Part II Verification Summary (Exact Nambu–Keldysh Shot-Noise Audit)

1. **Exact matrix & BdG checks (`[2.1]`)**:
   - GF reflection matrix vs Niu et al. SM BTK ($\Delta = 60\,\mathrm{meV}, \Gamma = 0.6\,\mathrm{meV}, \tau = 2.5\times 10^{-3}$): $\max|\Delta A| = 3.66\times 10^{-19}$, $\max|\Delta B| = 2.22\times 10^{-15}$.
   - Johnson–Nyquist FDT ($\tau = 0.3$, strongly particle-hole-asymmetric hybridized SC): $|S(0)/(4 k_B T G(0)) - 1| = 0.00\times 10^0$.
   - Theorem 1 exact $4\times 4$ BdG $\xi$-quadrature vs closed-form $\hat{g}_R^r$ for Axial CDW, $(\pi,\pi)$ SDW, and $d$-density wave: $\max|\hat{g}_{\mathrm{num}} - \hat{g}_{\mathrm{analytic}}| = 3.13\times 10^{-14}$ for all three.
   - Sub-gap Andreev resonance ($M = 56, \Delta = 20\,\mathrm{meV}, \tau = 2.5\times 10^{-3}$): $E_*/E_{\mathrm{tot}} = 0.9999998263$ (shift $-1.737\times 10^{-7}$), $R_A(E_*) = 0.11312221$ vs $\Delta^2/E_*^2 = 0.11312221$.

2. **Shot-noise model audit on exact Norman (1995) Bi-2212 FS (`[2.2]`, $\Delta_{\mathrm{PG},0} = 60\,\mathrm{meV}$, $\Gamma = 0.6\,\mathrm{meV}$, $\tau = 2.5\times 10^{-3}$, $T = 4.2\,\mathrm{K}$)**:

| Model | $V_{\mathrm{PG}}$ (mV) | $dq_{\mathrm{ex}}/dV$ dips (mV, $e$/V) | $dq_{2e}/dV$ dips (mV, $e$/V) | $+\frac{1}{I}\frac{dI_A}{dV}$ | Dilution | Pauli |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: |
| One-gap pure $d$-SC ($60$) | $55.50$ | $(55.75, -0.4427)$ | $(56.75, -0.2582)$ | $+0.428$ | $-0.617$ | $-0.253$ |
| Niu literal red (cut $40$) | $55.50$ | $(40.00, -0.1429)$, $(54.25, -0.0629)$ | $(42.75, -0.1577)$, $(54.50, -0.1344)$ | $+0.005$ | $-0.129$ | $+0.067$ |
| Pure non-pairing ($M=60, \Delta_{\mathrm{SC}}=0$) | $55.50$ | $(55.25, -0.2574)$ | none | $+0.000$ | $-0.000$ | $-0.252$ |
| Class I ($M=56.6 + d$-SC $=20$) | $55.50$ | $(55.25, -0.2756)$ | $(56.75, -0.0290)$ | $+0.048$ | $-0.069$ | $-0.252$ |
| Class I AN-only CDW + $d$-SC $=20$ | $55.50$ | $(55.25, -0.3147)$ | $(56.50, -0.0340)$ | $+0.046$ | $-0.074$ | $-0.283$ |
| Class III commuting ($M=40, \Delta_{\mathrm{SC}}=20$) | $55.50$ | $(55.75, -0.0884)$ | $(22.00, -0.0145)$, $(59.50, -0.0238)$ | $+0.066$ | $-0.055$ | $-0.098$ |

   - Exact Theorem 2 decomposition verified to `< 1e-10`; Pauli blocking contributes **57.2%** of the one-gap dip at $V_{\mathrm{PG}}$; exact identity $\mathcal{P}(V) = dI_A/dV$ verified to `< 1e-12`.

3. **Spatial heterogeneity scan (`[2.3]`, $\Gamma = 0.05\Delta_{\mathrm{PG},0}$, uniform $\Delta_0^{\mathrm{SC}} = 25\,\mathrm{meV}$ in Class I)**:

| $\Delta_{\mathrm{PG},0}$ (meV) | $dI/dV$ peak (mV) | 1-gap $E_{\mathrm{pair}}^{(2e)}$ (mV) | Class I $E_{\mathrm{pair}}^{(2e)}$ (mV) | $\mathcal{R}_{\mathrm{AN}}/\mathcal{R}_{\mathrm{1\text{-}gap}}$ | Exact $(\Delta_0^{\mathrm{SC}}/\Delta_{\mathrm{PG},0})^2$ |
| :---: | :---: | :---: | :---: | :---: | :---: |
| $30.0$ | $28.25$ | $28.75$ | $28.75$ | $0.6946$ | $0.6944$ |
| $40.0$ | $37.50$ | $38.25$ | $38.25$ | $0.3908$ | $0.3906$ |
| $50.0$ | $46.75$ | $47.75$ | $47.75$ | $0.2501$ | $0.2500$ |
| $60.0$ | $56.00$ | $57.25$ | $57.25$ | $0.1737$ | $0.1736$ |
| $70.0$ | $65.50$ | $67.00$ | $66.75$ | $0.1276$ | $0.1276$ |

   - Class I regression slope $dE_{\mathrm{pair}}/d\Delta_{\mathrm{PG}}^{\mathrm{obs}} = \mathbf{1.0215}$ despite uniform $\Delta_0^{\mathrm{SC}} = 25\,\mathrm{meV}$.

4. **Theorem 3 & Full 2D-BZ Class II FL* / YRZ evaluation (`[2.4]`, $\Gamma = 2.5\,\mathrm{meV}$, $\tau = 2.5\times 10^{-3}$, $T = 4.2\,\mathrm{K}$)**:

| Full 2D-BZ Model | $\mathrm{asym}(R_A)$ | $\mathrm{asym}(T_e)$ | $\frac{q_{2e}(+V)-1}{q_{2e}(-V)-1}$ at $(40, 60)\,\mathrm{mV}$ | Pure-$2e$ $dq_{2e}/dV$ dips ($+V$ / $-V$, mV) |
| :--- | :---: | :---: | :---: | :--- |
| Norman Bi-2212 One-gap $d$-SC ($60$) | $3.0\times 10^{-15}$ | $0.420$ | $(1.026,\; 1.051)$ | $+V: [57.0]$ / $-V: [58.5]$ |
| YRZ (2006) + $d$-SC ($\Delta_R=60, \Delta_S=20$) | $4.3\times 10^{-15}$ | $0.539$ | $(0.947,\; 0.954)$ | $+V: [33.5]$ / $-V: []$ |
| Mascot ALM FL* ($\Phi=60, \Delta_c=20, \Delta_f=0$) | $4.5\times 10^{-15}$ | $0.792$ | $(1.386,\; 1.695)$ | $+V: []$ / $-V: []$ |
| Mascot ALM FL* ($\Phi=90, \Delta_c=20, \Delta_f=0$) | $4.8\times 10^{-15}$ | $0.983$ | $(1.703,\; 2.293)$ | $+V: []$ / $-V: []$ |
| Mascot ALM FL* ($\Phi=60, \Delta_c=\Delta_f=20$) | $4.9\times 10^{-15}$ | $0.802$ | $(1.267,\; 1.566)$ | $+V: [18.5]$ / $-V: [19.0]$ |

   - Exact Theorem 3 identities $|I_A(+V) + I_A(-V)|/|I_A(+V)| < 10^{-13}$ and $(q_{2e}(+V)-1)I(+V) = (q_{2e}(-V)-1)|I(-V)|$ (within $10^{-10}$) pass across all five full-BZ models.

## Sources

All sources listed below were directly downloaded and opened during this investigation (prior-submission check on `https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22%5BPC-441%5D%22+in:title` returned `total_count: 0`):

1. **T. Timusk and B. Statt**, *The pseudogap in high-temperature superconductors: an experimental survey*, Rep. Prog. Phys. **62**, 61–122 (1999). DOI: `10.1088/0034-4885/62/1/002`; arXiv: `cond-mat/9905219` (`https://arxiv.org/abs/cond-mat/9905219`, full LaTeX source opened).
2. **J. Niu, M. Ortego Larrazabal, T. Gozlinski, Y. Sato, K. M. Bastiaans, T. Benschop, J.-F. Ge, Y. M. Blanter, G. Gu, I. Swart, and M. P. Allan**, *Equivalence of pseudogap and pairing energy in a cuprate high-temperature superconductor*, Science **394** (6824), 682–685 (2026). DOI: `10.1126/science.adt3444`; arXiv: `2409.15928` (`https://arxiv.org/abs/2409.15928`, full 36-page PDF including Supplementary Materials opened; uses the Bi-2212 tight-binding parameterization of Norman et al., *Phys. Rev. B* **52**, 615, 1995, SM Sec. 1 Ref. 7).
3. **E. K. Kokkinis and A. V. Chubukov**, *Pseudogap in electron-doped cuprates as a thermal precursor to magnetism*, Nat. Commun. **17**, 1075 (2026). DOI: `10.1038/s41467-025-67835-w`; PMCID: `PMC12852862` (`https://pmc.ncbi.nlm.nih.gov/articles/PMC12852862/`); arXiv: `2505.11727` (`https://arxiv.org/abs/2505.11727`, full XML and full LaTeX source including Appendices A–E and Figs. 8–9 opened).
4. **F. Šimkovic IV, R. Rossi, A. Georges, and M. Ferrero**, *Pseudogap regime of the doped two-dimensional Hubbard model*, Science **385**, eade9194 (2024). arXiv: `2209.09237` (`https://arxiv.org/abs/2209.09237`, full LaTeX source opened).
5. **Y. M. Vilk, C. Lahaie, and A.-M. S. Tremblay**, *Antiferromagnetic pseudogap in the two-dimensional Hubbard model deep in the renormalized classical regime*, Phys. Rev. B **110**, 125154 (2024). arXiv: `2407.11803` (`https://arxiv.org/abs/2407.11803`, full LaTeX source opened).
6. **Y. M. Vilk and A.-M. S. Tremblay**, *Pseudogap, Fermi liquid, Van Hove singularity and maxima of the compressibility and of the Knight shift as a function of doping in the two-dimensional Hubbard model*, Phys. Rev. X **16**, 031034 (2026). arXiv: `2602.06298` (`https://arxiv.org/abs/2602.06298`, full LaTeX source opened).
7. **P. M. Bonetti, M. Christos, A. Nikolaenko, A. A. Patel, and S. Sachdev**, *Fractionalized Fermi liquids and the cuprate phase diagram*, Rep. Prog. Phys. **89**, 044501 (2026). arXiv: `2508.20164` (`https://arxiv.org/abs/2508.20164`, full LaTeX source opened).
8. **E. Mascot, A. Nikolaenko, M. Tikhanovskaya, Y.-H. Zhang, D. K. Morr, and S. Sachdev**, *Electronic spectra with paramagnon fractionalization in the single band Hubbard model*, Phys. Rev. B **105**, 075146 (2022). arXiv: `2111.13703` (`https://arxiv.org/abs/2111.13703`, full LaTeX source opened).
9. **K.-Y. Yang, T. M. Rice, and F.-C. Zhang**, *A phenomenological theory of the pseudogap state*, Phys. Rev. B **73**, 174501 (2006). arXiv: `cond-mat/0602164` (`https://arxiv.org/abs/cond-mat/0602164`, full LaTeX source opened).
10. Late-2026 arXiv preprints (abstract pages opened for novelty check): **G. De Paciani et al.**, `https://arxiv.org/abs/2609.13391`; **Y. M. Vilk**, `https://arxiv.org/abs/2610.12339`; **H.-X. Wang, Z.-Y. Yue, W.-Y. Liu, and Z.-C. Gu**, `https://arxiv.org/abs/2611.14101`.

## Comparison with known results

- **Earlier Physics Commons submissions**: Searching `OpenRSI-Foundation/physics-commons` issue titles for `"[PC-441]"` and `"PC-000441"` returned **0 prior submissions**.
- **Versus Kokkinis & Chubukov (*Nat. Commun.* **17**, 1075, 2026, `arXiv:2505.11727`)**: Kokkinis & Chubukov evaluated their two-loop self-energy numerically only at electron-doped NCCO's single crossing angle $\phi_0 = 0.86\pi$, observed empirically that $|\Sigma^{(2A)}| \approx |\Sigma^{(2B)}|$ despite the spin factor $-1/3$, and left hole-doped cuprates open as a qualitative strong-coupling regime. Our exact residue reduction, closed-form $\phi_0 = \pi/2$ theorem, magic angle $\phi_0^* = 0.86396\pi$, and exact geometric phase boundary $\phi_{0,\mathrm{crit}} = 0.75353\pi$ demonstrate that their two-loop cancellation was an accidental feature of NCCO's nearly antiparallel hot spots ($0.06^\circ$ from $\phi_0^*$), whereas all hole-doped cuprates ($\phi_0 \in [0.52\pi, 0.65\pi]$) suffer a complete geometric breakdown of the two-loop thermal weak-pseudogap mechanism, accompanied by a $6.0\times$ collapse of $v_F$ and a $2.35\text{--}3.16\times$ increase in thermal pair breaking $J_{\mathbf{k}_h}$ at $\xi = 2\text{--}3\,a$.
- **Versus Niu et al. (*Science* **394**, 682, Nov 2026, `arXiv:2409.15928`)**: Niu et al. modeled the "local-order" alternative by manually deleting pairing on the antinodal Fermi surface ($\Delta_{\mathbf{k}}^{\mathrm{SC}} \equiv 0$ for $\Delta_{\mathbf{k}} > \frac{2}{3}\Delta_0^{\mathrm{PG}}$) and setting antinodal noise to $(1-\tau)T_N$, concluding that $E_{\mathrm{pair}} = \Delta_{\mathrm{PG}}$ rules out pure local-order pseudogaps. Our exact Nambu–Keldysh Theorems 1–2 prove that this exclusion fails for every anticommuting Class I local order (axial CDW, $(\pi,\pi)$ SDW, $d$-density wave): microscopic hybridization pins the Andreev resonance to $E_{\mathbf{k}} = \sqrt{M_{\mathbf{k}}^2 + \Delta_{\mathbf{k}}^2}$ to within $1.7\times 10^{-7}\,E_{\mathbf{k}}$ and produces $dE_{\mathrm{pair}}/d\Delta_{\mathrm{PG}}^{\mathrm{obs}} = 1.0215$ even with a fixed, small, spatially uniform $\Delta_0^{\mathrm{SC}} = 25\,\mathrm{meV}$. Moreover, we uncover that $57.2\%$ of Niu et al.'s Fig. 1F/S5 one-gap dip at $\Gamma = 0.6\,\mathrm{meV}$ is $1e$ Pauli blocking rather than $2e$ pairing onset, and construct the artifact-free observable $\mathcal{P}(V) = d[(q_{2e}-1)I]/dV$ that directly extracts the local antinodal pairing fraction $(\Delta_0^{\mathrm{SC}}/\Delta_{\mathrm{PG},0})^2$.
- **Versus Hubbard-model DiagMC (Šimkovic et al., *Science* 2024) and TPSC+ (Vilk et al. 2024; Vilk & Tremblay, *PRX* 2026)**: Both DiagMC ($t'=0$, $\phi_0 = \pi$) and TPSC+ ($t'=0$ or small $t'$) operate near $\phi_0 \approx \pi$, where crossed vertex diagrams strongly reinforce the thermal magnetic pseudogap ($\phi_0 > \phi_0^*$). Our $\phi_0$ breakdown theorem explains quantitatively why strong vertex renormalization observed in DiagMC at $U \ge 7t$ ($\bar{\xi} = 1.25\text{--}1.60a$) becomes *indispensable* once realistic hole-doped $t' < 0, t'' > 0$ rotates $\phi_0$ into the orthogonal breakdown regime $\phi_0 \approx 0.52\text{--}0.65\pi$, and why weak-to-intermediate-coupling thermal spin-fluctuation diagrams cannot by themselves reproduce the hole-doped antinodal pseudogap.
- **Versus FL* Ancilla (Mascot et al. 2022; Bonetti et al., *RPP* 2026) and YRZ (2006)**: While normal-state ARPES ($k_G \neq k_F$) and Yamaji hole-pocket oscillations favor Class II FL* physics above $T_c$, our Theorem 3 shows that a weak-pairing FL* state below $T_c$ ($\Delta_c = 20\,\mathrm{meV}, \Phi = 60\text{--}90\,\mathrm{meV}$) lacks a pure-$2e$ $dq_{2e}/dV$ dip at $\Phi$ (placing its sole pure-$2e$ dip at `18.5 mV` when $\Delta_f = \Delta_c = 20\,\mathrm{meV}$) and enforces a $1.39\text{--}2.29\times$ positive/negative bias asymmetry in $q_{2e}(\pm V)-1$. Re-analyzing existing Bi-2212 noise-STM maps via our two observables—(i) spatial scaling of $\mathcal{R}_{\mathrm{AN}}(\mathbf{r}) \propto \Delta_{\mathrm{PG}}(\mathbf{r})^{-2}$ vs constant, and (ii) bias asymmetry $[q_{2e}(+V)-1]/[q_{2e}(-V)-1]$—will directly discriminate pure one-gap preformed pairing, Class I competing order, Class III commuting CDW, and Class II FL* states without requiring $T > T_c$ shot-noise measurements.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-060 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
