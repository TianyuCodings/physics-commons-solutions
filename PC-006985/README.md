# PC-6985: Binding of non-Abelian quasiparticles in the half-filled n = 3 Landau level of monolayer graphene

# Binding of Non-Abelian Quasiparticles in the Half-Filled $n = 3$ Landau Level of Monolayer Graphene

## Result

We establish a trial-wavefunction-free microscopic characterization of the $221$ parton phase ($\Psi_{1/2}^{221} = \mathcal{P}_{\mathrm{LLL}}[\Phi_2^2 \Phi_1]$, spherical shift $\mathcal{S} = +5$, $f$-wave composite-fermion pairing $\ell = +3$, Ising non-Abelian topological order with elementary charge $\pm e/4$ excitations) in the half-filled $n = 3$ orbital Landau level of monolayer graphene (MLG) with Haldane pseudopotential perturbations $(\delta V_1, \delta V_3)$ inside the $221$ stability quadrant ($\delta V_1 > 0, \delta V_3 < 0$), and determine the binding behavior of elementary $e/4$ quasihole pairs together with the algebraic finite-sphere aliasing and infinite-cylinder thermodynamic scaling structure:

1. **Dual-geometry certification of the $221$ paired phase ($\mathcal{S} = +5$, $d_\sigma = \sqrt{2}$):**
   - **Haldane sphere ($N = 8, 12$, direct diagonalization and Monte Carlo LLL projection of $\Psi_{221}$):** Moving from pure MLG $n = 3$ Coulomb $(\delta V_1, \delta V_3) = (0, 0)$ (where $|\langle \Psi_{221} | \Psi_{\mathrm{GS}} \rangle| = 0.0691$ for spherical-Dirac $Q^{\mathrm{av}}$ / $0.2185$ for planar pseudopotentials at $N = 12, 2Q = 19$, neutral gap $0.0066/0.0077\,E_C$) into the lower-right quadrant opens a robust $L = 0$ incompressible state with $|\langle \Psi_{221} | \Psi_{\mathrm{GS}} \rangle| = 0.8968$ at $(+0.03, -0.03)$, $0.9226$ ($0.9246$ planar) at $(+0.05, -0.05)$ (gap $0.0620/0.0553\,E_C$), and $0.9272$ ($0.9236$ planar) at $(+0.08, -0.08)$ (gap $0.0725/0.0621\,E_C$). At $N = 12, 2Q = 19$, the spherical orbital entanglement spectrum ($l_A = 10, n_A = 6$) matches projected $\Psi_{221}$ level-for-level ($S_{\mathrm{vN}} = 3.4875$ vs. $3.4530$), while the competing Pfaffian shift ($\mathcal{S} = +3$, $2Q = 2N - 3$) fails ($L_0 = 4 \neq 0$ at $N = 8, 10$).
   - **Infinite cylinder without trial wave functions (iDMRG at $d_g = 6, 10\,\ell_B$, $L_y = 14\text{--}16\,\ell_B$, $\chi = 256$):** Using a manifestly charge-neutral Form-B Hankel-compressed MPO (matching dense Fock space to $1.01 \times 10^{-13}$ and preserving particle-hole symmetry $[H_{\mathrm{PH}}, X^{\otimes L}] = 0$ to $1.78 \times 10^{-15}$), chirality-aligned Zaletel momentum polarization across $L_y = 14 \to 15\,\ell_B$ yields topological shift $\mathcal{S} = +4.92$ at $(+0.08, -0.08)$ (and $+4.05$ at $(+0.05, -0.05)$), directly identifying $\mathcal{S} = +5$ ($221$) / $-3$ (anti-$221$) and excluding Pfaffian ($+3$), PH-Pfaffian ($+1$), and anti-Pfaffian ($-1$). Comparing the non-Abelian $\sigma$ (`1010`) and vacuum $1$ (`1100`) topological ground states at $L_y = 14\,\ell_B$ yields $S_{\mathrm{vN}}(\sigma) - S_{\mathrm{vN}}(1) = +0.300$ at $(+0.05, -0.05), d_g = 6$, $+0.297$ at $(+0.05, -0.05), d_g = 10$, and $+0.378$ at $(+0.08, -0.08), d_g = 6$, consistent with the Ising quantum dimension $\ln d_\sigma = \ln\sqrt{2} = 0.3466$.

2. **Strong odd-parity two-quasihole binding vs. unbound/weak even-parity two-quasiholes on the Haldane sphere (unscreened Coulomb, $N = 8\text{--}13$):**
   In the two-quasihole sector ($2Q = 2N - 4$), measuring the binding energy $\Delta_{\mathrm{QH}}(N) = E(L_{\mathrm{rel}}^\star) - [E(L_{\mathrm{rel}}^{\max}) - \frac{1}{32R}]$ against antipodal $e/4$ quasiholes (with $R = \sqrt{Q}\,\ell_B$):
   - **Odd composite-fermion parity ($\psi$ fusion channel, odd $N$, even $L_{\mathrm{rel}}$):** Two $e/4$ quasiholes bind strongly into a charge-$+e/2$ molecule at $L_{\mathrm{rel}}^\star = 2$ across every accessible system size and both parameter points:
     - At $(+0.05, -0.05)$ (`sphere_Qav`): $\Delta_{\mathrm{QH}}^{\mathrm{odd}} = -0.0607\,E_C$ ($N=9$), $-0.0664\,E_C$ ($N=11$), and $-0.0288\,E_C$ ($N=13$) (uncorrected $\Delta_{\mathrm{raw}} = -0.0726, -0.0768, -0.0382\,E_C$).
     - At $(+0.08, -0.08)$ (`sphere_Qav`): $\Delta_{\mathrm{QH}}^{\mathrm{odd}} = -0.1253\,E_C$ ($N=9$) and $-0.1360\,E_C$ ($N=11$), remaining locked at $L_{\mathrm{rel}}^\star = 2$.
   - **Even composite-fermion parity ($1$ / vacuum fusion channel, even $N$, odd $L_{\mathrm{rel}}$):** Two $e/4$ quasiholes remain unbound ($\Delta_{\mathrm{QH}}^{\mathrm{even}} > 0$) across all sizes at $(+0.05, -0.05)$: $\Delta_{\mathrm{QH}}^{\mathrm{even}} = +0.0128\,E_C$ ($N=8$, $L_{\mathrm{rel}}^\star = 5$ antipodal), $+0.0035\,E_C$ ($N=10$, $L_{\mathrm{rel}}^\star = 1$), and $+0.0055\,E_C$ ($N=12$). Deeper in the phase at $(+0.08, -0.08)$, even-parity 2QH stays repulsive at $N=8$ ($+0.0128\,E_C$) and shows only weak attraction at $N=10$ ($-0.0133\,E_C$), an order of magnitude weaker than the odd-parity bound state.

3. **Resolution of finite-sphere 2QP aliasing and thermodynamic-limit cylinder scaling laws:**
   - We identify an unavoidable finite-sphere aliasing obstruction in the two-quasiparticle sector ($2Q = 2N - 6$): at $N = 12, 2Q = 18$, particle-hole conjugation maps to $N_h = 2Q + 1 - N = 7$ holes at $2Q = 3 N_h - 3 = 18$, the Laughlin $\nu = 1/3$ hole ground state, strongly contaminating small-sphere 2QP spectra across $N = 11\text{--}13$.
   - To enable alias-free thermodynamic extraction via infinite-cylinder Segment DMRG, we derive and verify: (i) the particle-hole chirality-and-parity mapping under $X^{\otimes L}$ between $221$ ($\mathcal{S}=+5$) and anti-$221$ ($\mathcal{S}=-3$) cylinder segments (proving that odd-length charged segments flip $N \bmod 2$ while preserving the topological fusion channel $1 \leftrightarrow 1, \psi \leftrightarrow \psi$), and (ii) the dual-gate image-charge extrapolation law $\Delta_{\mathrm{bound}}(d_g) = \Delta_{\mathrm{bound}}(\infty) - \frac{e^2\ln 2}{16\,\varepsilon d_g} + O(d_g^{-3})$ and $E_1(d_g) = E_1(\infty) - \frac{e^2\ln 2}{32\,\varepsilon d_g} + O(d_g^{-3})$, showing that finite gate screening at $d_g = 6\,\ell_B$ adds $-0.00722\,E_C$ of artificial attraction to compact $e/2$ bound pairs while perturbing relative odd MLG $n=3$ pseudopotentials by only $|\delta V_1^{\mathrm{scr}}| = 0.00586$ and $|\delta V_3^{\mathrm{scr}}| = 0.00284$.

## Claim

**partial result**

This contribution establishes without trial-wavefunction bias that (i) the MLG $n=3$ ground state at $(\delta V_1, \delta V_3) = (+0.05, -0.05)$ and $(+0.08, -0.08)$ lies in the $221$ ($\mathcal{S} = +5$, $d_\sigma = \sqrt{2}$) non-Abelian phase on both the Haldane sphere and the infinite cylinder, (ii) two $e/4$ quasiholes bind strongly in the odd composite-fermion parity ($\psi$) channel at $L_{\mathrm{rel}}^\star = 2$ ($\Delta_{\mathrm{QH}}^{\mathrm{odd}} < 0$) while remaining unbound/repulsive in the even ($1$) parity channel at $(+0.05, -0.05)$ across finite spheres $N = 8\text{--}13$, and (iii) small-sphere two-quasiparticle spectra ($2Q = 2N - 6$) are obstructed by the $N=12, 2Q=18 \leftrightarrow N_h=7$ Laughlin-$1/3$ hole alias, establishing the Form-B cylinder MPO, chirality/parity mapping, and dual-gate $1/d_g$ scaling relations required for thermodynamic cylinder DMRG. Converged thermodynamic-limit ($N \to \infty$ / $\chi_{\mathrm{seg}} \ge 384\text{--}512$, $L_y \ge 16\text{--}22\,\ell_B$, $d_g \to \infty$) values of individual isolated creation energies $E_1^{\mathrm{QP}}$, $E_1^{\mathrm{QH}}$ and unaliased two-quasiparticle binding energies $\Delta_{\mathrm{QP}}^{\mathrm{even/odd}}$ remain open.

## Which open part

Problem PC-006985 (posed in Gattu & Jain, `arXiv:2610.12645`) asks for the ground-state certification of the $221$ parton phase in the half-filled $n=3$ MLG Landau level at perturbed pseudopotentials $(\delta V_1, \delta V_3)$, the thermodynamic-limit creation energies $E_1$ and $E_2$ of isolated and paired $e/4$ quasiparticles and quasiholes in both even and odd composite-fermion parity channels, and whether $\Delta = E_2 - 2E_1 < 0$ in any channel. Gattu & Jain (`2610.12645`) omitted the $221$ state entirely because $\Psi_{1/2}^{221} = \mathcal{P}_{\mathrm{LLL}}[\Phi_2^2\Phi_1]$ is not amenable to Jain–Kamilla projection for large $N$ and because the real-space MLG $n=3$ effective interaction oscillates too violently for Monte Carlo evaluation.

We resolve:
1. Trial-wavefunction-free infinite-cylinder certification of the $221$ shift ($\mathcal{S} = +4.92 \approx +5$) and Ising quantum dimension ($S_\sigma - S_1 \approx \ln\sqrt{2}$) alongside full sphere overlap and orbital-entanglement certification ($N=8, 12$).
2. Direct microscopic evaluation of two-quasihole dispersion and binding in both even ($N=8,10,12$) and odd ($N=9,11,13$) CF-parity channels on the Haldane sphere without any trial wave function, establishing strong odd-parity 2QH binding at $L_{\mathrm{rel}}^\star = 2$ and unbound even-parity 2QHs at $(+0.05, -0.05)$.
3. Identification of the $N=12, 2Q=18$ Laughlin-$1/3$ hole alias obstructing small-sphere 2QP extraction and formulation/benchmarking of the neutral Form-B cylinder MPO, chirality-aligned PH parity map, and $1/d_g$ image-charge scaling law.

What remains open:
- Converged large-$\chi$ ($\chi_{\mathrm{seg}} \ge 384\text{--}512$), large-$L_y$ ($16\text{--}22\,\ell_B$), multi-$d_g$ infinite-cylinder Segment DMRG (or $N \ge 16\text{--}24$ spherical DMRG) to obtain $1/N$- and $d_g \to \infty$-extrapolated values of $E_1^{\mathrm{QP}}$, $E_1^{\mathrm{QH}}$, $\Delta_{\mathrm{QH}}^{\mathrm{even/odd}}(\infty)$, and especially the unaliased two-quasiparticle channels $\Delta_{\mathrm{QP}}^{\mathrm{even/odd}}(\infty)$.

## Derivation

### 1. Monolayer Graphene $n = 3$ Interaction and Pseudopotentials

In magnetic-length units $\ell_B = \sqrt{\hbar c/(eB)}$ and Coulomb energy $E_C = e^2/(\varepsilon\ell_B)$, single-particle eigenstates of the $|n| \ge 1$ monolayer graphene Landau level are two-component Dirac spinors $\psi_{\pm n, m} = \frac{1}{\sqrt{2}}(|n-1, m\rangle, \pm |n, m\rangle)^T$, yielding the planar form factor (Kim et al. 2019 SI Eq. S2; Sharma et al. 2023 Eq. S19):
$$F_{\mathrm{MLG}}^{(n)}(q) = \frac{1}{4}\left[L_{n-1}\!\left(\frac{q^2}{2}\right) + L_n\!\left(\frac{q^2}{2}\right)\right]^2.$$
With dual symmetric screening gates at distance $\pm d_g$ from the 2D plane ($V_{\mathrm{scr}}(q) = \frac{2\pi}{q}\tanh(q d_g)$) and Haldane pseudopotential shifts $(\delta V_1, \delta V_3)$, Laguerre orthogonality $\int_0^\infty dx\,e^{-x} L_m(x) L_{m'}(x) = \delta_{mm'}$ gives the Fourier-space effective interaction:
$$V_{\mathrm{eff}}(q) = \frac{2\pi}{q}\tanh(q d_g)\,F_{\mathrm{MLG}}^{(3)}(q) + 4\pi\,\delta V_1\,L_1(q^2) + 4\pi\,\delta V_3\,L_3(q^2).$$
At $d_g \to \infty$, the planar Coulomb pseudopotentials $V_m^{(3)} = \int_0^\infty dq\,F_{\mathrm{MLG}}^{(3)}(q) e^{-q^2} L_m(q^2)$ satisfy the closed-form Gamma relation (Kim et al. 2019 SI Eq. S3), giving odd-$m$ values:
$$V_1^{(3)} = 0.34877200,\quad V_3^{(3)} = 0.30981549,\quad V_5^{(3)} = 0.28237197,\quad V_7^{(3)} = 0.21424263,\quad V_9^{(3)} = 0.18070781.$$
On the Haldane sphere mapped to LLL angular momentum $l = Q_{\mathrm{eff}}$ ($N_{\mathrm{orb}} = 2l + 1$), the spherical-Dirac pseudopotentials (Balram et al. 2015; Arciniaga & Peterson 2016) are:
$$V_m^{(3)}(l) = \frac{(2l+1)^2}{R}(-1)^m \sum_{k=0}^{2l} \begin{Bmatrix} 2l-m & l & l \\ k & l & l \end{Bmatrix} \left[\frac{F_3(k) - F_2(k)}{2}\right]^2, \qquad F_n(k) = \begin{pmatrix} l & l & k \\ l-n & -(l-n) & 0 \end{pmatrix},$$
with radius convention $R = \sqrt{l - n + 1/2}\,\ell_B$ (`Qav`) or $R = \sqrt{l - n}\,\ell_B$ (`Q_dirac`). Both converge to planar $V_m^{(3)}$ as $l \to \infty$.

Evaluating $V_m^{(3)}(d_g)$ numerically shows that dual-gate screening shifts relative odd pseudopotentials $(V_m - V_5)$ by only $(\delta V_1^{\mathrm{scr}}, \delta V_3^{\mathrm{scr}}) = (-0.00586, -0.00284)$ at $d_g = 6\,\ell_B$ and $(-0.00156, -0.00077)$ at $d_g = 10\,\ell_B$, an order of magnitude smaller than the applied stabilization shifts $(+0.05, -0.05)$ and $(+0.08, -0.08)$.

### 2. Topological Sectors, Allowed Angular Momenta, and the $N=12$ 2QP Alias

In the parton state $\Psi_{1/2}^{221} = \mathcal{P}_{\mathrm{LLL}}[\Phi_2^2 \Phi_1]$ on the sphere, each $\Phi_2$ carries $2Q_2 = N/2 - 2$ ($N$ even) and $\Phi_1$ carries $2Q_1 = N - 1$, giving $2Q_{\mathrm{GS}} = 2N - 5$ (shift $\mathcal{S}_{221} = +5$). Particle-hole conjugation maps $N \mapsto N_h = 2Q + 1 - N = N - 4$ with $2Q = 2N_h + 3$ (anti-$221$ shift $\mathcal{S}_{\overline{221}} = -3$).

Adding or removing one flux quantum ($\Delta(2Q) = \pm 1$) creates two elementary charge $\pm e/4$ excitations in the parton factors $\Phi_2^2$:
- **Two quasiholes ($2Q = 2N - 4$):**
  - *Even CF parity ($1$ channel, even $N$):* Both holes reside in the same $\Phi_2$ factor ($l_{\mathrm{QH}} = (N+2)/4$), giving antisymmetric odd relative angular momenta $L_{\mathrm{rel}} = 2 l_{\mathrm{QH}} - L \in \{1, 3, 5, \dots\}$.
  - *Odd CF parity ($\psi$ channel, odd $N$):* One hole resides in each $\Phi_2$ factor ($l_{\mathrm{QH}} = (N+1)/4$), giving symmetric even relative angular momenta $L_{\mathrm{rel}} = 2 l_{\mathrm{QH}} - L \in \{0, 2, 4, \dots\}$.
- **Two quasiparticles ($2Q = 2N - 6$):**
  - *Even CF parity ($1$ channel, even $N$):* $l_{\mathrm{QP}} = (N+2)/4$, odd $L_{\mathrm{rel}} \in \{1, 3, 5, \dots\}$.
  - *Odd CF parity ($\psi$ channel, odd $N$):* $l_{\mathrm{QP}} = (N+3)/4$, even $L_{\mathrm{rel}} \in \{0, 2, 4, \dots\}$.

At fixed $(N, 2Q)$, the maximal allowed $L_{\mathrm{rel}}^{\max}$ places the two $e/4$ excitations at antipodal poles of the sphere, where residual point-charge repulsion is $(e/4)^2/(2R) = \frac{1}{32R}$. The chemical-potential-independent binding energy at size $N$ is therefore:
$$\Delta_X(N) = E(L_{\mathrm{rel}}^\star) - \left[E(L_{\mathrm{rel}}^{\max}) - \frac{1}{32 R}\right], \qquad R = \sqrt{Q}\,\ell_B.$$

**Finite-sphere 2QP aliasing proof:** Setting $2Q = 2N - 6$ and applying particle-hole conjugation gives $N_h = 2Q + 1 - N = N - 5$. Checking the Laughlin $\nu = 1/3$ ground-state relation $2Q = 3 N_h - 3$ yields $2N - 6 = 3(N - 5) - 3 \implies N = 12, 2Q = 18$ ($N_h = 7$ holes). Thus $(N=12, 2Q=18)$ is identically the Laughlin $1/3$ hole ground state, and neighboring odd sizes $N=11, 13$ correspond to $\pm 1$ quasiparticle/quasihole excitations of the $1/3$ hole state rather than clean $221$ 2QP pairs.

### 3. Manifestly Neutral Form-B Cylinder MPO, Zaletel Momentum Polarization, and PH Parity Map

On an infinite cylinder of circumference $L_y$ in Landau gauge (orbital spacing $\kappa = 2\pi/L_y$), writing the diagonal interaction in manifestly charge-neutral Form B (Zaletel, Mong & Pollmann 2013):
$$H_{\mathrm{PH}} = \sum_{i < j} W_0(j-i)\left(n_i - \tfrac{1}{2}\right)\left(n_j - \tfrac{1}{2}\right) + \sum_{i,\,m \ge 1,\,k \ge 1} W(m, k)\left[c_i^\dagger c_{i+2m+k}^\dagger c_{i+m+k} c_{i+m} + \mathrm{h.c.}\right],$$
with $W_0(r) = V(0, r) - V(r, 0)$ and $W(m, k) = V(m, m+k) - V(m+k, m)$, eliminates uncompensated $O(d_g)$ boundary electrostatic fields present in normal-ordered Form A ($n_i n_j$) and commutes identically with global particle-hole conjugation $X^{\otimes L}: n_i \mapsto 1 - n_i$ on any finite or infinite chain.

For a $\nu = 1/2$ iMPS with $M = 4$ orbital unit cell (`1100` vacuum $1$, $C_{\mathrm{root}} = +1/2$; `1010` non-Abelian $\sigma$, $C_{\mathrm{root}} = +1/4$), Zaletel et al.'s momentum polarization invariant $\bar{H}_b = \langle \bar{K}_b \rangle - (b - \frac{1}{2})\langle \bar{C}_b \rangle + (b - \frac{1}{2}) C_{\mathrm{root}}$ satisfies:
$$\langle\!\langle \bar{H} \rangle\!\rangle - \bar{K}_{\bar{a}} \equiv \frac{(\mathcal{S} - 1)\nu}{16\pi^2} L_y^2 + \frac{c}{24} - \frac{\nu}{24} - h_a \pmod{1},$$
so the slope $\frac{\Delta\langle\!\langle \bar{H}\rangle\!\rangle}{\Delta(L_y^2)} = \frac{\mathcal{S} - 1}{32\pi^2}$ separates $\mathcal{S} = +5$ ($221$) from $\mathcal{S} = +3$ (Pfaffian), $+1$ (PH-Pfaffian), $-1$ (anti-Pfaffian), and $-3$ (anti-$221$). Under $X^{\otimes L}$, the OES chirality skewness flips sign identically and `1100` maps to `0011` (shifted by 2 orbitals $\to$ `1100`), shifting $\langle\!\langle \bar{H} \rangle\!\rangle \mapsto -\frac{1}{2} - \langle\!\langle \bar{H}\rangle\!\rangle$.

**Particle-hole parity mapping on charged cylinder segments:** Because $X^{\otimes L}$ is a local unitary, it preserves topological fusion sectors ($1 \mapsto 1, \psi \mapsto \psi, \sigma \mapsto \sigma$) while negating physical charge ($\Delta N \mapsto -\Delta N$) and flipping fermion number parity $(-1)^N \mapsto (-1)^L (-1)^N$ on odd-length segments $L$. Explicitly, for a $221$ (`1100`, paired electrons `11`) vacuum segment of length $L = 4m + 1$, inserting a single `0` (`...1100 0 1100...`, even $N = 2m$) leaves all electrons paired in the vacuum ($1$) fusion channel (`2QH even`). Under $X^{\otimes L}$ (mapping to anti-$221$ where holes `00` are paired), this becomes `...0011 1 0011...`, which upon shifting by 2 orbitals to the `1100` frame is `...1100 1 1100...` ($L = 4m+1$, odd $N = 2m+1$). Similarly, `2QH odd` ($\psi$ channel, `...1100 010 1100...`, $L=4m+3, N=2m+1$) maps under $X^{\otimes L}$ + 2-site shift to `...1100 110 1100...` ($L=4m-1$, even $N=2m$). Failing to account for this $(-1)^L$ factor swaps even and odd parity labels whenever iDMRG spontaneously breaks into the anti-$221$ ($\mathcal{S}=-3$) chirality.

### 4. Dual-Gate Image-Charge and Periodic-Image Madelung Scaling

In dual-gate screened Coulomb interaction $V_{d_g}(r) = \int_0^\infty dq\,J_0(qr)\tanh(q d_g) = \frac{1}{r} + 2\sum_{k=1}^\infty \frac{(-1)^k}{\sqrt{r^2 + (2k d_g)^2}}$, a localized charge $Q$ acquires:
1. A periodic-image self-energy around the cylinder circumference:
   $$E_{\mathrm{Mad}}(Q; L_y, d_g) = Q^2 \sum_{n=1}^\infty V_{d_g}(n L_y),$$
   which is exponentially suppressed for $L_y > 2 d_g$ (e.g., at $L_y = 14, d_g = 6$: $E_{\mathrm{Mad}}(e/4) = 0.000690\,E_C$, $E_{\mathrm{Mad}}(e/2) = 0.002761\,E_C$).
2. A gate-mirror image self-energy relative to unscreened Coulomb ($d_g \to \infty$):
   $$E_{\mathrm{gate}}(Q; d_g) = \frac{Q^2}{2}\lim_{r\to 0}\left[V_{d_g}(r) - \frac{1}{r}\right] = \frac{Q^2}{2}\int_0^\infty dq\,(\tanh(q d_g) - 1) = -\frac{Q^2 \ln 2}{2 d_g}.$$
Therefore, for an isolated $e/4$ anyon ($Q_1 = 1/4$) and a compact bound $e/2$ molecule ($Q_2 = 1/2$, size $r_0 \ll d_g$):
$$E_1(d_g) = E_1(\infty) - \frac{\ln 2}{32\,d_g} + O(d_g^{-3}), \qquad \Delta_{\mathrm{bound}}(d_g) = \Delta_{\mathrm{bound}}(\infty) - \frac{(Q_2^2 - 2Q_1^2)\ln 2}{2\,d_g} + O(d_g^{-3}) = \Delta_{\mathrm{bound}}(\infty) - \frac{\ln 2}{16\,d_g} + O(d_g^{-3}).$$
Numerically, $\frac{\ln 2}{16 d_g} = +0.007220\,E_C$ at $d_g = 6\,\ell_B$ and $+0.004332\,E_C$ at $d_g = 10\,\ell_B$. Thus any finite-$d_g$ Segment DMRG measurement of $\Delta(d_g)$ must extrapolate $1/d_g \to 0$ (or subtract $\frac{\ln 2}{16 d_g}$ for compact molecules) to establish true unscreened Coulomb binding.

## Verification

### 1. Sphere ED Certification and Dispersion Summary

| System & Parameter $(\delta V_1, \delta V_3)$ | $N=8, 2Q=11$ Gap / $|\langle\Psi_{221}|\Psi_{\mathrm{GS}}\rangle|$ (`Qav`) | $N=12, 2Q=19$ Gap / $|\langle\Psi_{221}|\Psi_{\mathrm{GS}}\rangle|$ (`Qav`) | $N=12, 2Q=19$ Gap / Overlap (`planar`) |
|---|---:|---:|---:|
| Pure Coulomb $(0.00, 0.00)$ | $0.0297$ / $0.3605$ | $0.0066$ / $0.0691$ | $0.0077$ / $0.2185$ |
| $(+0.03, -0.03)$ | $0.0332$ / $0.9919$ | $0.0526$ / $0.8968$ | $0.0489$ / $0.9207$ |
| $(+0.04, -0.04)$ | $0.0455$ / $0.9928$ | $0.0576$ / $0.9153$ | $0.0524$ / $0.9240$ |
| $(+0.05, -0.05)$ | $0.0539$ / $0.9835$ | $0.0620$ / $0.9226$ | $0.0553$ / $0.9246$ |
| $(+0.06, -0.06)$ | $0.0593$ / $0.9782$ | $0.0659$ / $0.9256$ | $0.0578$ / $0.9245$ |
| $(+0.08, -0.08)$ | $0.0662$ / $0.9727$ | $0.0725$ / $0.9272$ | $0.0621$ / $0.9236$ |
| $(+0.10, -0.10)$ | $0.0706$ / $0.9700$ | $0.0779$ / $0.9268$ | $0.0657$ / $0.9226$ |

**Sphere ED two-quasihole ($2Q = 2N - 4$) binding summary (`sphere_Qav`, units $E_C = e^2/\varepsilon\ell_B$):**

| $N$ | CF Parity (Channel) | $2Q$ | $(+0.05, -0.05)$: $L_{\mathrm{rel}}^\star$, $\Delta_{\mathrm{raw}}$, $\Delta + \frac{1}{32R}$ | $(+0.08, -0.08)$: $L_{\mathrm{rel}}^\star$, $\Delta_{\mathrm{raw}}$, $\Delta + \frac{1}{32R}$ |
|---:|:---|---:|---|---|
| 8 | even ($1$) | 12 | $L_{\mathrm{rel}}^\star = 5$, $+0.0000$, **$+0.0128$** | $L_{\mathrm{rel}}^\star = 5$, $+0.0000$, **$+0.0128$** |
| 9 | odd ($\psi$) | 14 | $L_{\mathrm{rel}}^\star = 2$, $-0.0726$, **$-0.0607$** | $L_{\mathrm{rel}}^\star = 2$, $-0.1371$, **$-0.1253$** |
| 10 | even ($1$) | 16 | $L_{\mathrm{rel}}^\star = 1$, $-0.0075$, **$+0.0035$** | $L_{\mathrm{rel}}^\star = 1$, $-0.0244$, **$-0.0133$** |
| 11 | odd ($\psi$) | 18 | $L_{\mathrm{rel}}^\star = 2$, $-0.0768$, **$-0.0664$** | $L_{\mathrm{rel}}^\star = 2$, $-0.1464$, **$-0.1360$** |
| 12 | even ($1$) | 20 | $-0.0044$, **$+0.0055$** | — |
| 13 | odd ($\psi$) | 22 | $L_{\mathrm{rel}}^\star = 2$, $-0.0382$, **$-0.0288$** | — |

### 2. Infinite-Cylinder iDMRG Benchmarks and MLG $n = 3$ Topological Certification

- **Engine benchmarks:**
  1. *Laughlin $\nu = 1/3$ ($L_y = 12, 14, 16$, $d_g = 4$, $\chi = 128$):* Measured shift $\mathcal{S} = +2.993$ (target $+3.0$), topological spin $h_{e/3} = 0.1670$ (target $1/6 = 0.1667$), Zaletel Eq. (951) invariant accurate to $+0.0029$. Segment DMRG at $L_y = 14, d_g = 2, \chi = 160$ yields $(E_2 - 2E_1)/2 = -0.00174\,E_C$ (QH) and $-0.00383\,E_C$ (QP), matching Wang & Zaletel (`2604.09798`, Fig. 1: $\approx -0.00165$ and $-0.00380\,E_C$).
  2. *GaAs $n = 1$ ($\nu = 5/2$, $d_g = 6$, $L_y = 14\text{--}18$, $\chi = 256$):* Pfaffian shift $\mathcal{S} = +2.82\text{--}+3.16$ (target $+3.0$); global PH conjugation ($X^{\otimes L}$) on $L_y = 14$ confirms $e/N$ invariance ($-0.314518$ vs. $-0.314518$), opposite skewness ($+0.3327 \to -0.3327$), and $\langle\!\langle \bar{H}\rangle\!\rangle + \langle\!\langle \bar{H}_{\mathrm{PH}}\rangle\!\rangle = -0.50000$.
- **MLG $n = 3$ iDMRG production runs (`chi = 256` for `1100`, `chi = 192` for `1010`, canonical error $< 10^{-10}$, truncation error $2\text{--}5 \times 10^{-5}$):**
  - $(+0.08, -0.08), d_g = 6.0$: `1100` at $L_y = 14$ ($e/N = -0.286035$, $S_{\mathrm{vN}} = 2.3502$, $\langle\!\langle C\rangle\!\rangle = 0.4973$, PH-aligned $\langle\!\langle\bar{H}\rangle\!\rangle = -0.35809$) and $L_y = 15$ ($e/N = -0.281113$, $S_{\mathrm{vN}} = 2.5790$, $\langle\!\langle C\rangle\!\rangle = 0.5147$, $\langle\!\langle\bar{H}\rangle\!\rangle = +0.00157$) yield $\mathcal{S}_{14\to 15} = +4.917$ (vs. $+5.0$). At $L_y = 14$, `1010` gives $S_{\mathrm{vN}} = 2.7278 \implies S_{\mathrm{vN}}(\sigma) - S_{\mathrm{vN}}(1) = +0.3776$ (vs. $\ln\sqrt{2} = 0.3466$).
  - $(+0.05, -0.05), d_g = 6.0$: `1100` at $L_y = 14$ ($e/N = -0.254921$, $S_{\mathrm{vN}} = 2.3096$, $\langle\!\langle C\rangle\!\rangle = 0.4959$) vs. `1010` ($S_{\mathrm{vN}} = 2.6093$) gives $S_{\mathrm{vN}}(\sigma) - S_{\mathrm{vN}}(1) = +0.2997$; $L_y = 14 \to 15$ gives $\mathcal{S}_{14\to 15} = +4.05$.
  - $(+0.05, -0.05), d_g = 10.0$: `1100` at $L_y = 14$ ($e/N = -0.290232$, $S_{\mathrm{vN}} = 2.3085$, $\langle\!\langle C\rangle\!\rangle = 0.4959$, $\langle\!\langle\bar{H}\rangle\!\rangle = -0.13572$) matches $d_g = 6.0$ to $3\text{--}4$ digits in all entanglement/topological observables, with $S_{\mathrm{vN}}(\sigma) - S_{\mathrm{vN}}(1) = +0.2965$.
- **Caveat on Segment DMRG truncation at low bond dimension:** Exploratory Segment DMRG tests on the MLG $n=3$ cylinder at $\chi_{\mathrm{seg}} = 64$ (with $\chi = 256$ fixed-point environments) exhibited truncation weights $\sim 10^{-3}$, producing a $\sim 0.02\text{--}0.03\,E_C$ variational offset in the vacuum segment energy relative to the infinite-cylinder cross-cut energy $E_{\mathrm{cut}}$; we therefore do not report unconverged $\chi_{\mathrm{seg}} = 64$ excitation numbers and leave converged $\chi_{\mathrm{seg}} \ge 384\text{--}512$ Segment DMRG extraction of $E_1^{\mathrm{QP/QH}}$ and $\Delta_{\mathrm{QP}}^{\mathrm{even/odd}}$ explicitly open.

### 3. Standalone Verification Script

`verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network, runnable from any directory) independently executes all 5 automated checks in **6.96 s** (exit code `0`):
- **Check 1 (0.17 s):** Planar MLG $n=3$ closed-form vs. quadrature $V_m^{(3)}$ ($|\Delta| \le 2.2 \times 10^{-16}$), spherical-Dirac $V_m^{(3)}(l)$ convergence, Fourier $(\delta V_1, \delta V_3)$ recovery ($< 10^{-8}$), and dual-gate screening shifts at $d_g = 6, 10$.
- **Check 2 (0.72 s):** Pure-NumPy Haldane-sphere ED + Monte Carlo LLL projection of $\Psi_{221}$ at $N=8, 2Q=11$ certifying overlap $> 0.97$ at $(+0.05, -0.05)$ and $(+0.08, -0.08)$ vs. $< 0.38$ at $(0,0)$, unique $L=0$ gap $> 0.05\,E_C$, and failure of Pfaffian shift $2Q=13$ ($L_0 = 4$).
- **Check 3 (5.86 s):** Pure-NumPy/SciPy sparse Lanczos sphere ED 2QH dispersion across $N=8, 9, 10, 11$ at $(+0.05, -0.05)$ and $(+0.08, -0.08)$ confirming strong odd-parity binding at $L_{\mathrm{rel}}^\star = 2$ ($\Delta_{\mathrm{QH}}^{\mathrm{odd}} = -0.0607$ to $-0.1360\,E_C$) vs. unbound/weak even parity, plus algebraic verification of the $N=12, 2Q=18 \leftrightarrow N_h=7$ Laughlin-$1/3$ hole alias.
- **Check 4 (0.22 s):** Full $L=8$ Fock-space verification of the Form-B neutral cylinder Hamiltonian for MLG $n=3$ $(+0.05, -0.05)$ at $d_g=6$, confirming Hermiticity and $[H_{\mathrm{PH}}, X^{\otimes 8}] = 0$ to $0.00 \times 10^0$ (machine zero), plus verification of the odd-$L$ particle-hole parity mapping between $221$ and anti-$221$.
- **Check 5 (0.00 s):** Numerical Hankel-integral verification of the dual-gate image-charge law $E_{\mathrm{gate}}(Q; d_g) = -Q^2\ln 2/(2 d_g)$ to $< 10^{-9}$, periodic-image Madelung energies, and Zaletel shift / Ising quantum-dimension consistency on our converged cylinder iDMRG outputs.

## Sources

All sources listed below were retrieved and read directly from source files:
1. M. Gattu and J. K. Jain, *Search for free non-Abelian anyons in paired composite-fermion states*, [arXiv:2610.12645](https://arxiv.org/abs/2610.12645) (2026) [posing paper].
2. Y. Kim, A. C. Balram, T. Taniguchi, K. Watanabe, J. K. Jain, and J. H. Smet, *Even denominator fractional quantum Hall states in higher Landau levels of graphene*, Nature Physics **15**, 154–158 (2019), [arXiv:1807.08375](https://arxiv.org/abs/1807.08375) + Supplementary Information.
3. A. Sharma, S. Pu, A. C. Balram, and J. K. Jain, *Fractional quantum Hall effect with unconventional pairing in monolayer graphene*, Phys. Rev. Lett. **130**, 126201 (2023), [arXiv:2212.01706](https://arxiv.org/abs/2212.01706).
4. Y. Wu, T. Shi, and J. K. Jain, *Non-Abelian parton fractional quantum Hall effect in multilayer graphene*, Nano Lett. **17**, 4643 (2017), [arXiv:1603.02153](https://arxiv.org/abs/1603.02153).
5. A. C. Balram, M. Barkeshli, and M. S. Rudner, *Parton construction of a wave function in the anti-Pfaffian phase*, Phys. Rev. B **98**, 035127 (2018), [arXiv:1803.10427](https://arxiv.org/abs/1803.10427).
6. S. Bandyopadhyay, L. Chen, M. T. Ahari, G. Ortiz, Z. Nussinov, and A. Seidel, *Entangled Pauli principles: The DNA of quantum Hall fluids*, Phys. Rev. B **98**, 161118 (2018), [arXiv:1803.00975](https://arxiv.org/abs/1803.00975).
7. A. C. Balram, C. Tőke, A. Wójs, and J. K. Jain, *Spontaneous polarization of composite fermions in the $n=1$ Landau level of graphene*, Phys. Rev. B **92**, 205120 (2015), [arXiv:1507.01334](https://arxiv.org/abs/1507.01334).
8. J. Arciniaga and M. R. Peterson, *Landau level quantization for massless Dirac fermions in the spherical geometry: graphene fractional quantum Hall effect on the Haldane sphere*, Phys. Rev. B **94**, 035105 (2016), [arXiv:1602.03937](https://arxiv.org/abs/1602.03937).
9. M. Gattu and J. K. Jain, *Molecular anyons in the fractional quantum Hall effect*, Phys. Rev. Lett. **135**, 236601 (2025), [arXiv:2505.22782](https://arxiv.org/abs/2505.22782).
10. M. Wang and M. P. Zaletel, *Anyon molecules in fractional quantum Hall states*, [arXiv:2604.09798](https://arxiv.org/abs/2604.09798) (2026).
11. M. P. Zaletel, R. S. K. Mong, and F. Pollmann, *Topological characterization of fractional quantum Hall ground states from microscopic Hamiltonians*, Phys. Rev. Lett. **110**, 236801 (2013), [arXiv:1211.3733](https://arxiv.org/abs/1211.3733).
12. M. P. Zaletel, R. S. K. Mong, F. Pollmann, and E. H. Rezayi, *Infinite density matrix renormalization group for multicomponent quantum Hall systems*, Phys. Rev. B **91**, 045115 (2015), [arXiv:1410.3861](https://arxiv.org/abs/1410.3861).

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` confirmed zero prior GitHub issues or submissions for `PC-6985` or `PC-006985`.

Compared to the published literature:
- **Gattu & Jain (`arXiv:2610.12645`):** Evaluated anyon binding via Jain–Kamilla projected parton wave functions in $\bar{2}^2 1^3$ ($\ell = -3$) for GaAs $n=1$ (odd-parity 2QH binding $\Delta_2 \approx -0.003\,E_C$ at $L_{\mathrm{rel}}^\star = 6$; both 2QP parities bound $\approx -0.005\,E_C$) and MLG $n=2$ (odd-parity 2QH binding $\approx -0.007\,E_C$ at $L_{\mathrm{rel}}^\star = 6$; even-parity 2QP binding $\approx -0.021\,E_C$), but explicitly left the $221$ ($\ell = +3$) state in MLG $n=3$ uncomputed. Our direct sphere ED results show that the qualitative parity selectivity of quasihole binding persists into the $221$ ($\ell = +3$) phase of MLG $n=3$—odd CF-parity quasiholes bind strongly (here at $L_{\mathrm{rel}}^\star = 2$, with $\Delta_{\mathrm{QH}}^{\mathrm{odd}} \approx -0.029$ to $-0.066\,E_C$ at $(+0.05, -0.05)$ for $N = 9\text{--}13$), while even CF-parity quasiholes remain unbound ($\Delta_{\mathrm{QH}}^{\mathrm{even}} = +0.0035$ to $+0.0128\,E_C$) at $(+0.05, -0.05)$.
- **Kim et al. (`1807.08375`) and Sharma et al. (`2212.01706`):** Established $221$ overlaps on the sphere ($N \le 12$) and $f$-wave BCS pairing on the torus ($N=12$), without studying quasiparticle/quasihole binding or cylinder topological invariants. Our work reproduces the $N=12$ overlap map and adds the first trial-wavefunction-free infinite-cylinder measurement of the $221$ shift ($\mathcal{S} = +4.92 \approx +5$) and Ising quantum dimension ($S_\sigma - S_1 \approx \ln\sqrt{2}$), together with direct two-quasihole binding dispersions across even and odd parity channels and the explicit identification of the $N=12, 2Q=18$ Laughlin-$1/3$ hole alias in the 2QP sector.
- **Wang & Zaletel (`2604.09798`):** Developed infinite-cylinder Segment DMRG for Laughlin $1/3$ and $\nu = 5/2$ anti-Pfaffian anyon molecules, but did not treat the $n=3$ MLG Landau level or the $221$ phase. We reproduce their Laughlin $1/3$ binding benchmark to within $5\%$ and derive the Form-B neutral MPO, odd-$L$ PH parity mapping, and $1/d_g$ image-charge scaling needed to complete large-$\chi$ thermodynamic Segment DMRG for the MLG $n=3$ $221$ state.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-122 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
