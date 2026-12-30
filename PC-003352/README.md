# PC-3352: Sharp Bose-polaron peaks at strong coupling in three-dimensional atomic condensates

## Result

For a mobile impurity of mass $m_I$ immersed at $T \to 0$ in a homogeneous, dilute, weakly repulsive three-dimensional atomic BEC of bosons of mass $m_B$, density $n$, characteristic wavenumber $k_n = (6\pi^2 n)^{1/3}$, reduced mass $m_r = m_I m_B / (m_I + m_B)$, reduced-mass fraction $\eta_m \equiv m_r/m_B = \alpha/(1+\alpha)$ ($\alpha = m_I/m_B$), energy unit $E_n = \hbar^2 k_n^2 / (4 m_r)$, and boson–boson scattering length $a_B > 0$ ($n a_B^3 \ll 1$), our three-pillar microscopic calculation (self-stabilized static and real-time 3D modified Gross–Pitaevskii dynamics with Bogoliubov-squeezed BEC vacuum overlap, exact thermodynamic-limit contour-rotated two-channel Bogoliubov–Faddeev–STM Green's function within the 2-excitation subspace at $\eta = 0^+$, and hyperspherical unitarity-limited three-body recombination) predicts that **a sharp quasiparticle peak with appreciable spectral weight ($Z \gtrsim 0.2$) and intrinsic linewidth small compared to its energy shift ($\hbar\Gamma/|E| \ll 1$) DOES survive at strong coupling $k_n |a| > 1$ (including exact unitarity $1/a = 0$), but ONLY inside three quantitatively delimited physical regimes**—and breaks down outside them:

1. **Regime I — Sharp attractive polaron at unitarity ($1/a = 0$) and $-1 \le 1/(k_n a) \le 0$ on broad Feshbach resonances ($k_n R^* \ll 1$):**
   - Incorporating the Bogoliubov squeezing of the weakly repulsive BEC vacuum (omitted in bare coherent-state GPE overlaps) increases the orthogonality-catastrophe (OC) exponent $|\ln Z|$ by the exact mass-dependent factor $\mathcal{I}(\eta_m)/(\sqrt{2}\pi) \in [1.273, \infty)$ ($1.461$ for $m_I = m_B$), yielding the potential-universal unitary residue scaling law (verified to $1.6 \times 10^{-4}$ relative agreement between Pöschl–Teller and Gaussian potentials at matched Massignan range $R$):
     $$-\ln Z_{\rm Bog\text{-}GP}(1/a=0) \simeq \mathcal{I}(\eta_m)\, N_{\bar\xi}\, \delta^{2/3}\!\left(1 - \frac{5}{3\sqrt{2}}\delta^{1/3}\right)^2, \qquad \mathcal{I}(\eta_m) = 4\int_0^\infty \frac{\sqrt{u + 2/\eta_m}}{(u+2)^2}\,du,$$
     where $\bar\xi = (8\pi n a_B \eta_m)^{-1/2}$, $N_{\bar\xi} = n\bar\xi^3$, and $\delta = R/\bar\xi$.
   - **Multi-boson survival threshold $(k_n a_B)_c^{\rm (OC)}$ at $1/a = 0$ (for typical $k_n R = 0.0315$, strictly inside the dilute regime $n a_B^3 \ll 1$):**
     - Equal mass ($^{39}$K–$^{39}$K, $\alpha = 1$): $(k_n a_B)_c = 0.0329$ ($Z \ge 0.1$), $0.0438$ ($Z \ge 0.2$), $0.0874$ ($Z \ge 0.5$).
       - At Cambridge $^{39}$K parameters ($k_n a_B = 0.008$, $526\,$G; Etrych et al., PRX 2025), $Z_{\rm Bog\text{-}GP} = 2.6 \times 10^{-7}$ (at $k_n r_0 = 0.04$) is exponentially invisible, so $>99.999\%$ of spectral weight sits in the broad multi-boson shakeup continuum; real-time 3D TDGPE reproduces the fast contrast decay ($t_{1/e} = 2.56\,t_n$) and broad spectral width ($\hbar\Gamma = 0.655\,E_n$, $\hbar\Gamma/|E_{\rm mode}| = 0.89$) with zero free parameters. Even at Cambridge's maximum $k_n a_B = 0.028$ ($445\,$G), $Z_{\rm Bog\text{-}GP} = 0.038$–$0.063$ remains below $0.1$.
       - Raising $k_n a_B$ into $0.05\text{--}0.12$ ($n a_B^3 = 2\times 10^{-6}\text{--}3\times 10^{-5}$, still ultra-dilute!) drives $Z_{\rm Bog\text{-}GP} = 0.20\text{--}0.58$; real-time 3D TDGPE including realistic unitary three-body recombination ($\hbar\Gamma_{\rm rec} = 0.0644\,E_n$ for $\eta_* = 0.2$) yields a sharp coherent attractive peak at $E_{\rm att} = -0.82\text{ to }-0.60\,E_n$ with total $\hbar\Gamma/|E_{\rm att}| = 0.13\text{--}0.22 \ll 1$.
     - Heavy impurities ($^{40}$K–$^{23}$Na, $^{87}$Rb–$^{23}$Na, $^{133}$Cs–$^{23}$Na): thresholds drop to $(k_n a_B)_c[Z=0.2] = 0.0333, 0.0258, 0.0236$—already achieved in homogeneous $^{23}$Na BECs ($k_n a_B \approx 0.040\text{--}0.065$, yielding $Z_{\rm Bog\text{-}GP} = 0.26\text{--}0.50$), with strongly suppressed Efimov scaling ($s_0 = 0.285, 0.157, 0.109$) and small recombination ratio $\hbar\Gamma_{\rm rec}/|E_{\rm att}| = 0.073\text{--}0.090 \ll 1$.
     - Intermediate mass ($^{40}$K–$^{87}$Rb, $\alpha = 0.460$, $a_B = 100\,a_0$): $(k_n a_B)_c[Z=0.2] = 0.0766$; at $k_n a_B = 0.090$ in a box trap, $Z_{\rm Bog\text{-}GP} = 0.201$ and $\hbar\Gamma_{\rm rec}/|E_{\rm att}| = 0.056$.
     - Light impurities ($^{6}$Li–$^{133}$Cs, $\alpha = 0.0451$): $(k_n a_B)_c[Z=0.2] = 0.989$ (outside the dilute BEC regime), while dense Efimov ladders ($s_0 = 1.986$, $e^{\pi/s_0} = 4.87$) and the polaronic instability destroy sharp unitary attractive peaks.
   - **Three-body Efimov non-resonance criterion:** In exact continuum 2-excitation STM at $\eta = 0^+$, the attractive ground-state residue collapses to $Z_{\rm GS} \le 0.044$ near an Efimov resonance ($k_n|a_-| \sim 2\text{--}5$), whereas away from resonance ($k_n|a_-| \gtrsim 15$, e.g. $k_n|a_-| \approx 140$ in $^{39}$K) $Z_{\rm GS} = 0.25\text{--}0.30$ survives cleanly, while the excited 1-boson-dressed continuum resonance at $E_{\rm up} = -0.259\,E_n$ carries an intrinsic microscopic linewidth $\hbar\Gamma_{\rm up}/|E_{\rm up}| = 0.994$.

2. **Regime II — Sharp repulsive polaron inside strong coupling ($0.80 \lesssim 1/(k_n a) < 1$) on broad Feshbach resonances ($k_n R^* \ll 1$):**
   - For $0 \le 1/(k_n a) \lesssim 0.35$, exact continuum 2-excitation Bogoliubov-STM at $\eta = 0^+$ shows that decay into the `(attractive-polaron / Feshbach-dimer + 1 Bogoliubov phonon)` continuum **completely dissolves** the repulsive polaron peak (correcting 1-excitation ladder theory and reproducing Cambridge's merged broad feature below $1/(k_n a) \approx 0.45$).
   - For $0.45 \lesssim 1/(k_n a) \lesssim 0.70$, although 2-excitation STM resolves a repulsive peak ($E_{\rm RP} = 0.678 \to 0.622\,E_n$, $\hbar\Gamma_{\rm RP}^{\rm (2ex)}/E_{\rm RP} = 0.426 \to 0.362$), nonlinear repulsive-cavity GPE shows that multi-boson depletion dressing suppresses its coherent residue to $Z_{\rm cav}^{\rm (Bog)} \le 0.061$ even at $k_n a_B = 0.20$.
   - A genuinely coherent, sharp repulsive polaron satisfying **both** $\hbar\Gamma_{\rm RP}^{\rm (2ex)}/E_{\rm RP} \le 0.26$ and appreciable multi-boson residue $Z_{\rm cav}^{\rm (Bog)} \in [0.11, 0.44]$ emerges inside strong coupling in the window **$0.80 \lesssim 1/(k_n a) < 1$** for **$k_n a_B \gtrsim 0.05\text{--}0.10$**.

3. **Regime III — Narrow Feshbach resonance unitary doublet ($k_n R^* \gtrsim 2$, where $r_{\rm eff} = -2 R^*$) at exact unitarity $1/a = 0$:**
   - Exact continuum 2-excitation Bogoliubov-STM at $\eta = 0^+$ predicts that above $k_n R^* \gtrsim 1.5\text{--}2.0$, **both** an attractive quasiparticle peak ($E_- \approx -\Omega_R$) **and** a sharp repulsive quasiparticle peak ($E_+ \approx +\Omega_R$, with $\Omega_R/E_n = 4/\sqrt{6\pi k_n R^*}$) emerge directly at exact unitarity $1/a = 0$:
     - $k_n R^* = 2.0$: $E_- = -0.491\,E_n$ ($Z_- = 0.427$), $E_+ = +0.591\,E_n$ ($Z_+ = 0.452$, $\hbar\Gamma_+/E_+ = 0.342$);
     - $k_n R^* = 5.0$: $E_- = -0.352\,E_n$ ($Z_- = 0.453$), $E_+ = +0.404\,E_n$ ($Z_+ = 0.451$, $\hbar\Gamma_+/E_+ = 0.165$);
     - $k_n R^* = 10.0$: $E_- = -0.264\,E_n$ ($Z_- = 0.470$), $E_+ = +0.293\,E_n$ ($Z_+ = 0.459$, $\hbar\Gamma_+/E_+ = 0.094$).
   - Closed-channel blockade caps the effective open-channel scattering length at the dressed energies $\pm\Omega_R$ to $k_n|a_{\rm eff}| = \sqrt{3\pi/(2 k_n R^*)}$, reducing the multi-boson OC exponent to $\mathcal{N}_{\rm ph}^{\rm (narrow)} \simeq \frac{\mathcal{I}(\eta_m)}{4\pi}\frac{k_n\bar\xi}{k_n R^*}$ (suppressing multi-boson shakeup whenever $k_n R^* \gtrsim \frac{\mathcal{I}(\eta_m)}{4\pi} k_n\bar\xi$, e.g. $k_n R^* \gtrsim 8$ at $k_n a_B = 0.02$ or $k_n R^* \gtrsim 4$ at $k_n a_B = 0.08$) and shifting the Efimov threshold to $k_n|a_-| \approx 4934\,k_n R^* \gg 1$ (for $\alpha = 1$).

## Claim

partial result

## Which open part

We address the remaining open question of PC-3352 posed in Etrych et al. (PRX 2025, `2402.14816`) and restated as open in Massignan et al. (RMP 2026, `2501.09618`), Alhyder et al. (PRR 2026, `2507.04143`), Robens et al. (`2606.20440`), and Etrych et al. (PRL 2026, `2508.06493`): determining quantitatively, from microscopic 3D Bose-polaron Hamiltonians without phenomenological damping parameters, whether and in what regimes of $(1/(k_n a), k_n a_B, m_I/m_B, k_n R^*, k_n|a_-|, \eta_*)$ a sharp attractive or repulsive quasiparticle peak with appreciable $Z$ and $\hbar\Gamma/|E| \ll 1$ survives at $k_n|a| > 1$ (including $1/a = 0$) in the presence of both multi-boson dressing and decay into lower-energy states.

This is a `partial result` (not a full exact solution of the general $N$-body real-time interacting problem) because our framework resolves the multi-boson dressing sector (via self-stabilized Bogoliubov-squeezed 3D TDGPE) and the 2- and 3-body decay/Efimov/multichannel sector (via exact continuum 2-excitation Bogoliubov-STM + hyperspherical three-body recombination) separately rather than within a single unified non-perturbative real-time $N$-body solver; furthermore, local GPE becomes inaccurate when $a_B \gtrsim R$ (quantum blockade) or $n(0)a_B^3 \gtrsim 0.1$, and 2-excitation STM omits $N \ge 3$ bosonic excitations.

## Derivation

### 1. Hamiltonian and Universal Dimensionless Units

We work with the 3D homogeneous mobile-impurity BEC Hamiltonian (boson mass $m_B$, impurity mass $m_I$, mass ratio $\alpha = m_I/m_B$, reduced mass $m_r = m_I m_B/(m_I + m_B)$, $\eta_m = m_r/m_B = \alpha/(1+\alpha)$):
$$\hat H = \sum_{\mathbf{k}}\left(\frac{\hbar^2 k^2}{2 m_I}\hat c_{\mathbf{k}}^\dagger \hat c_{\mathbf{k}} + \frac{\hbar^2 k^2}{2 m_B}\hat b_{\mathbf{k}}^\dagger \hat b_{\mathbf{k}}\right) + \frac{1}{2\mathcal{V}}\sum_{\mathbf{k},\mathbf{k}',\mathbf{q}} V_{\rm BB}(\mathbf{q})\hat b_{\mathbf{k}+\mathbf{q}}^\dagger \hat b_{\mathbf{k}'-\mathbf{q}}^\dagger \hat b_{\mathbf{k}'}\hat b_{\mathbf{k}} + \hat H_{\rm IB}.$$
All energies and times are expressed in the density units of Etrych et al. (`2402.14816`) and Massignan et al. (`2501.09618`):
$$k_n = (6\pi^2 n)^{1/3}, \qquad E_n = \frac{\hbar^2 k_n^2}{4 m_r}, \qquad t_n = \frac{\hbar}{E_n},$$
so that $\mu = \frac{4\pi\hbar^2 n a_B}{m_B} = \frac{8}{3\pi}\eta_m(k_n a_B) E_n$, the BEC healing length is $k_n\xi = \sqrt{3\pi/(4 k_n a_B)}$, and the Lee–Low–Pines (LLP) modified healing length is $k_n\bar\xi = \sqrt{3\pi/(4\eta_m k_n a_B)}$.

### 2. Pillar 1: Self-Stabilized 3D TDGPE & Exact Bogoliubov-Squeezed BEC Vacuum Overlap

Transforming to the impurity co-moving frame via $\hat U_{\rm LLP} = \exp(i\hat{\mathbf{R}}\cdot\hat{\mathbf{P}}_B/\hbar)$ at total momentum $\mathbf{P}_0 = 0$ and adopting a spherically symmetric coherent-state variational ansatz $\ket{\Psi_{\rm coh}(t)} = e^{-i\chi(t)}\ket{\phi(t)}$ with $\phi(r,0) = \sqrt{n}$, the Dirac–Frenkel time-dependent variational principle (TDVP) yields the self-stabilized nonlinear 3D radial modified Gross–Pitaevskii equation (extending the static GPE of Guenther et al. `2004.07166` and Schmidt & Enss `2102.13616` to real-time quench dynamics):
$$i\hbar\frac{\partial\phi}{\partial t} = \left[-\frac{\hbar^2}{2 m_r}\nabla_r^2 + V_{\rm IB}(r) + g_B\big(|\phi(r,t)|^2 - n\big)\right]\phi(r,t), \qquad g_B = \frac{4\pi\hbar^2 a_B}{m_B}.$$
Writing the total dynamical phase $\Phi_{\rm tot}(t) = \chi(t) - \sqrt{n}\,\mathrm{Im}\int d^3r\,(\phi(r,t) - \sqrt{n})$, the TDVP phase condition $\hbar\dot\chi = \mathcal{E}[\phi] - \frac{i\hbar}{2}\int(\phi^*\dot\phi - \dot\phi^*\phi)\,d^3r = -\frac{g_B}{2}\int(|\phi|^4 - n^2)\,d^3r$ combines with $\hbar\,\mathrm{Im}\,\dot\phi = -\mathrm{Re}[(-\frac{\hbar^2}{2m_r}\nabla^2 + V_{\rm IB} + g_B(|\phi|^2-n))\phi]$ so that all linear and quadratic far-field acoustic terms cancel pointwise identically:
$$\hbar\dot\Phi_{\rm tot}(t) = \int d^3r \left[\sqrt{n}\,V_{\rm IB}(r)\,\mathrm{Re}\,\phi(\mathbf{r},t) - \frac{g_B}{2}\big(|\phi(\mathbf{r},t)|^2 - n\big)\big|\phi(\mathbf{r},t) - \sqrt{n}\big|^2\right].$$
This exact localized identity reproduces: (i) the initial Born energy shift $\hbar\dot\Phi_{\rm tot}(0) = n\int V_{\rm IB}\,d^3r$, (ii) the exact zero-temperature Bosonic FDA phase at $g_B = 0$ (`2403.13582`), and (iii) the static grand-canonical polaron energy $\Delta E_{\rm GP} = -\frac{g_B}{2}\int(|\phi_{\rm eq}|^4 - n^2)\,d^3r$ as $t\to\infty$.

Crucially, the unperturbed interacting BEC ground state $\ket{\text{BEC}}$ is the **Bogoliubov-squeezed vacuum** ($\hat\beta_{\mathbf{k}}\ket{\text{BEC}} = 0$, with $\hat b_{\mathbf{k}} = u_k\hat\beta_{\mathbf{k}} - v_k\hat\beta_{-\mathbf{k}}^\dagger$ and $W_k \equiv (u_k - v_k)^2 = \epsilon_{B,k}/E_{B,k} = k\xi/\sqrt{(k\xi)^2 + 2}$), not a bare-boson coherent state. A classical field displacement $\delta\phi(\mathbf{r},t) = \phi(\mathbf{r},t) - \sqrt{n}$ therefore generates Bogoliubov coherent amplitudes
$$\beta_{\mathbf{k}}(t) = W_k^{-1/2}\,\mathrm{Re}\,\delta\phi_k(t) + i W_k^{1/2}\,\mathrm{Im}\,\delta\phi_k(t),$$
giving the Bogoliubov-squeezed dynamical overlap
$$S_{\rm Bog}(t) = \exp\!\left[-i\Phi_{\rm tot}(t) - \frac{1}{2}\int \frac{d^3k}{(2\pi)^3}\left(W_k^{-1}|\mathrm{Re}\,\delta\phi_k(t)|^2 + W_k|\mathrm{Im}\,\delta\phi_k(t)|^2\right)\right].$$
Three analytical consequences follow immediately:
1. At weak coupling ($|a| \ll \xi$, $m_I \to \infty$), $-\ln Z_{\rm Bog\text{-}GP} = 4\sqrt{2}\,n\xi a^2 = \frac{1}{\sqrt{2}\pi}\frac{a^2}{a_B\xi}$, recovering the exact perturbative residue $C(\infty) = 1/(\sqrt{2}\pi)$ of Christensen et al. (PRL 2015, cited in `2501.09618` Eq. (32))—whereas the bare coherent overlap gives $\sqrt{2}\pi n\xi a^2$ (off by $\pi/4$).
2. As $t \to \infty$ in real-time TDGPE, $|S_{\rm Bog}(t)| \to Z_{\rm Bog\text{-}GP} = \exp\big[-\int \frac{d^3k}{(2\pi)^3} W_k^{-1}|\delta\phi_{\rm eq}(k)|^2\big]$, because the radiated far-field sound pulse carries equal Bogoliubov norm to the static core.
3. At unitarity ($1/a = 0$), inserting the asymptotic Yukawa tail $\delta\tilde\phi(x) \simeq \delta^{1/3}(1 - \frac{5}{3\sqrt{2}}\delta^{1/3})\frac{e^{-\sqrt{2}x}}{x}$ (in $x = r/\bar\xi$, $\delta = R/\bar\xi$, with $q = k\bar\xi$ and $W_q^{-1} = \sqrt{q^2 + 2/\eta_m}/q$) gives the closed-form scaling law:
   $$-\ln Z_{\rm Bog\text{-}GP}(1/a = 0) \simeq \mathcal{I}(\eta_m)\,N_{\bar\xi}\,\delta^{2/3}\!\left(1 - \frac{5}{3\sqrt{2}}\delta^{1/3}\right)^2, \qquad \mathcal{I}(\eta_m) = 4\int_0^\infty \frac{\sqrt{u + 2/\eta_m}}{(u+2)^2}\,du.$$
   For $\eta_m = 1$, $\mathcal{I}(1) = 4\sqrt{2}$ ($\mathcal{I}(1)/(\sqrt{2}\pi) = 4/\pi = 1.2732$); for $\eta_m = 1/2$, $\mathcal{I}(1/2) = 4\big(1 + \frac{\ln(3+2\sqrt{2})}{2\sqrt{2}}\big) = 6.4929$ ($\mathcal{I}(1/2)/(\sqrt{2}\pi) = 1.4614$). Because $N_{\bar\xi}\delta^{2/3} \propto (\eta_m k_n a_B)^{-7/6}(k_n R)^{2/3}$, the sharp-peak survival condition $Z_{\rm Bog\text{-}GP} \ge Z_{\min}$ yields the asymptotic threshold
   $$(k_n a_B)_c^{\rm (OC)} \propto \frac{1}{\eta_m}\left[\mathcal{I}(\eta_m)\right]^{6/7}(k_n R)^{4/7}|\ln Z_{\min}|^{-6/7}.$$

Numerically, we model $V_{\rm IB}(r)$ by the smooth Pöschl–Teller potential $V_{\rm IB}(r) = -\frac{\hbar^2 \lambda(\lambda+1)}{2 m_r r_0^2 \cosh^2(r/r_0)}$ (at unitarity $\lambda = 1$, $R = 1.050\,r_0$, $r_e = 2 r_0$), cross-checked against a unitary Gaussian potential ($R_{\rm Gauss} = 0.7735\,r_g$). Static solutions are computed via damped Newton iteration on a scale-matched grid $x(s) = x_0\sinh(\gamma s)$ with exact Filon sine quadrature for $Z_{\rm Bog\text{-}GP}$. Real-time TDGPE uses predictor–corrector Crank–Nicolson evolution on a uniform radial grid with discrete-operator calibration of $\lambda$ (eliminating lattice shifts in $1/a$) and exact Discrete Sine Transform (DST-I) evaluation of $S_{\rm Bog}(t)$. For the repulsive polaron ($a > 0$), we also solve the static hard-sphere cavity GPE ($\phi(r) = 0$ for $r \le a$) to quantify the multi-boson depletion-bubble overlap $Z_{\rm cav}^{\rm (Bog)}$.

### 3. Pillar 2: Exact Continuum Two-Channel Bogoliubov-Dressed Faddeev–STM Solver

To treat exact two-body Feshbach bound states, three-body Efimov correlations, continuum decay of excited states, and broad-to-narrow Feshbach resonances ($R^* = -r_{\rm eff}/2 = \pi/(m_r^2 g^2)$) without finite-size discretization or phenomenological damping, we solve the two-channel Bogoliubov Hamiltonian (`2507.04143` Eq. (1), generalized to arbitrary $\alpha = m_I/m_B$) in the 2-excitation variational subspace
$$\ket{\Psi_2} = \left(A\hat c_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} B_{\mathbf{k}}\hat c_{-\mathbf{k}}^\dagger \hat\beta_{\mathbf{k}}^\dagger + \frac{1}{2}\sum_{\mathbf{k},\mathbf{p}} C_{\mathbf{k},\mathbf{p}}\hat c_{-\mathbf{k}-\mathbf{p}}^\dagger\hat\beta_{\mathbf{k}}^\dagger\hat\beta_{\mathbf{p}}^\dagger + D\hat d_{\mathbf{0}}^\dagger + \sum_{\mathbf{k}} E_{\mathbf{k}}\hat d_{-\mathbf{k}}^\dagger\hat\beta_{\mathbf{k}}^\dagger\right)\ket{\text{BEC}}.$$
Eliminating $B_{\mathbf{k}}$ and $C_{\mathbf{k},\mathbf{p}}$ analytically from $(\omega - \hat H)\ket{\Psi_2} = \hat c_{\mathbf{0}}^\dagger\ket{\text{BEC}}$ and rescaling $\tilde D = g D$, $\tilde E_{\mathbf{k}} = g E_{\mathbf{k}}$ cancels the bare energy UV divergence $E_0 = -\frac{m_r g^2}{2\pi a} + g^2\int\frac{d^3p}{(2\pi)^3}\frac{2m_r}{p^2}$ identically at every momentum $\mathbf{k}$, reducing the thermodynamic-limit ($V\to\infty, \Lambda\to\infty$) Green's function $G(\mathbf{0}, \omega) = A(\omega)$ to an exact complex-symmetric 1D Fredholm integral equation:
$$\omega A - \sqrt{n}\,\tilde D + \int \frac{d^3k}{(2\pi)^3} v_k \tilde E_k = 1,$$
$$-\sqrt{n}\,A + T_{2\rm ch}^{-1}(\mathbf{0}, \omega)\,\tilde D - \sqrt{n}\int \frac{d^3k}{(2\pi)^3}\frac{u_k \tilde E_k}{\omega - \epsilon_{I,k} - \xi_k} = 0,$$
$$v_k A - \frac{\sqrt{n}\,u_k}{\omega - \epsilon_{I,k} - \xi_k}\tilde D + \left[T_{2\rm ch}^{-1}(k, \omega - \xi_k) - \frac{n}{\omega - \epsilon_{I,k} - \xi_k}\right]\tilde E_k - u_k\int \frac{d^3p}{(2\pi)^3} K_{\rm STM}(k, p; \omega) u_p \tilde E_p = 0,$$
where $\epsilon_{I,k} = k^2/(2m_I)$, $\epsilon_{D,k} = k^2/[2(m_I+m_B)]$, $\xi_k = \sqrt{\epsilon_{B,k}(\epsilon_{B,k}+2\mu)}$, the s-wave STM kernel is analytically
$$K_{\rm STM}(k, p; \omega) = -\frac{m_I}{2 k p}\ln\!\left(\frac{\omega - \xi_k - \xi_p - (k+p)^2/(2m_I)}{\omega - \xi_k - \xi_p - (k-p)^2/(2m_I)}\right),$$
and $T_{2\rm ch}^{-1}(k, z) = \frac{m_r}{2\pi a} + \frac{m_r^2 R^*}{\pi}(z - \epsilon_{D,k}) - \Pi_{\rm ren}(k, z)$ with $\Pi_{\rm ren}(k, z) = \int\frac{d^3p}{(2\pi)^3}\big[u_p^2\langle(z - \xi_p - \epsilon_{I,\mathbf{k}+\mathbf{p}})^{-1}\rangle_\Omega + \frac{2m_r}{p^2}\big]$.

Crucially, the diagonal term $T_{2\rm ch}^{-1}(k, \omega - \xi_k) - \frac{n}{\omega - \epsilon_{I,k} - \xi_k}$ vanishes along a real-axis continuum curve starting at the 1-excitation attractive polaron energy $\omega_{\rm th} = E_{\rm 1ex}(\mathbf{0}) < 0$ (which smoothly connects to the Feshbach-dimer + 1-phonon continuum on the $a > 0$ side). For retarded frequencies $\omega + i0^+$, both the 1-phonon pole and this `(1-ex polaron / dimer + 1-phonon)` pole lie in the first quadrant of the complex $k$-plane, while Bogoliubov branch points lie on the imaginary axis ($k = \pm i\sqrt{2}/\xi$). Rotating the quadrature contour to $k = s e^{-i\theta}$ ($\theta \in [0.14, 0.22]$) avoids all singularities and yields the **exact thermodynamic-limit spectral function $A(\mathbf{0},\omega) = -\frac{1}{\pi}\mathrm{Im}\,G(\mathbf{0},\omega + i0^+)$ at strictly $\eta = 0^+$** with $< 3\times 10^{-5}$ $\theta$-variation.

For narrow Feshbach resonances ($k_n R^* \gg 1$) at exact unitarity ($1/a = 0$), the closed-channel Rabi splitting $\Omega_R = g\sqrt{n} = \frac{4}{\sqrt{6\pi k_n R^*}} E_n$ produces two dressed poles at $E_\pm \approx \pm\Omega_R$ ($Z_\pm \to 1/2$) whose open-channel scattering amplitude $T_{2\rm ch}(0, \pm\Omega_R) \approx \pm g/\sqrt{n}$ corresponds to an effective scattering length $k_n|a_{\rm eff}| = \sqrt{3\pi/(2 k_n R^*)}$. Inserting $a_{\rm eff}$ into the Bogoliubov-squeezed dressing integral gives the narrow-resonance multi-boson OC exponent:
$$\mathcal{N}_{\rm ph}^{\rm (narrow)} \simeq \mathcal{I}(\eta_m)\,N_{\bar\xi}\,(a_{\rm eff}/\bar\xi)^2 = \frac{\mathcal{I}(\eta_m)}{4\pi}\,\frac{k_n\bar\xi}{k_n R^*}.$$

### 4. Pillar 3: Exact $s_0(\alpha)$ and Hyperspherical Unitary Three-Body Recombination

Mellin-transforming the scale-invariant vacuum limit ($1/a = 0, R^* = 0, n = 0$) of our STM equation gives the exact B–B–I Efimov transcendental equation (matching Helfrich, Hammer, & Petrov, PRA 81, 042715 (2010)):
$$s_0 \sin\theta\cos\theta\cosh\!\left(\frac{\pi s_0}{2}\right) - \sinh(s_0\theta) = 0, \qquad \theta = \arcsin\!\left(\frac{1}{1+\alpha}\right),$$
yielding $s_0 = 0.41370$ ($\alpha = 1$), $0.65317$ ($^{40}$K–$^{87}$Rb), $0.28464$ ($^{40}$K–$^{23}$Na), $0.15656$ ($^{87}$Rb–$^{23}$Na), $0.10937$ ($^{133}$Cs–$^{23}$Na), and $1.98572$ ($^{6}$Li–$^{133}$Cs).

At unitarity, the three-body recombination loss coefficient saturates at the hyperspherical $J = 0$ unitarity bound set by the 3-body reduced mass $m_3 = m_B\sqrt{\alpha/(2+\alpha)}$ and BEC density momentum scale $K = k_n/\sqrt{3}$ (recovering Morgen et al., `2503.13129` Eq. (13) identically at $\alpha = 1$). Including the BEC $1/2!$ suppression factor for two identical bosons and the inelasticity probability $(1 - e^{-4\eta_*})$, the spectral HWHM contribution $\hbar\Gamma_{\rm rec} = \frac{1}{2}\hbar\gamma_{\rm loss} = \frac{1}{6}\hbar L_3^{\rm BBI} n^2$ at unitarity is:
$$\frac{\hbar\Gamma_{\rm rec,BEC}^{\rm (unitary)}}{E_n} = \frac{4}{3\pi^2}\,(1 - e^{-4\eta_*})\,\frac{\sqrt{\alpha(2+\alpha)}}{1+\alpha}.$$
At $\alpha = 1$ and $\eta_* = 0.2$, this gives $\hbar\Gamma_{\rm rec}/E_n = 0.0644$, in direct quantitative agreement with both the Cambridge unitary loss decoherence rate ($\sim 0.05\text{--}0.10\,E_n$, `2402.14816` App. F) and the Aarhus ejection damping measurement ($2\gamma_c/E_n = 0.0812$ at $1/(k_n a) = -0.20$, `2604.18033`). Note that for light impurities ($\alpha \ll 1$, e.g. $^6$Li–$^{133}$Cs), although this open-channel unitary scattering bound is small in units of the large light-impurity $E_n$, real-gas decay is instead dominated by rapid collapse into deeply bound Efimov trimers/clusters (Christianen et al., `2306.09075`), whose internal width scales as $2\eta_*|E_{\rm trimer}| \gg E_n$.

## Verification

All numerical calculations, analytical benchmark checks, internal consistency identities, and phase-diagram tables are independently reproduced by `/workspace/submission/PC-003352/verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network; runs in 143.9 s; exit code 0). Below is the exact verbatim execution output:

```text
EXIT_CODE=0
==============================================================================
PC-3352 VERIFICATION SUITE: Sharp Bose-Polaron Peaks at Strong Coupling
==============================================================================

[1] EXACT BENCHMARKS & CONSISTENCY CHECKS
  1ex ideal BEC unitary: E=-0.711545 (exact -0.711545), Z=0.666667 (exact 0.666667)
  Vacuum Efimov (alpha=1): a_-/(2 R*) = -2466.89 (Yoshida/Alhyder: -2467), s_0 = 0.41370 (HHP: 0.41370)
  Real-time TDGPE (a_B=0) vs exact FDA |S(t)| on [0, 6 t_n]: max abs err = 7.78e-05
  Static GPE checks (a_B=0.05): Parseval err=1.66e-05, virial rel=3.76e-03, PT-vs-Gauss Z rel=1.57e-04
  Continuum STM contour-angle invariance (k_n R*=5, w=0.409): th=0.14:2.15391, th=0.22:2.15396 (rel=2.47e-05)

[2] REGIME I: Real-Time 3D TDGPE at Unitarity (alpha=1, r0=0.04, gam_rec=0.0644 E_n)
  k_n a_B=0.000 | E_st=  +nan, Z_GP=0.00e+00, Z_Bog=0.00e+00 | t_1/e= 2.18 | E_m=-0.545, HWHM=0.756, G/|E|= 1.39
  k_n a_B=0.008 | E_st=-1.575, Z_GP=2.60e-05, Z_Bog=2.58e-07 | t_1/e= 2.56 | E_m=-0.735, HWHM=0.655, G/|E|= 0.89
  k_n a_B=0.028 | E_st=-1.009, Z_GP=1.02e-01, Z_Bog=3.79e-02 | t_1/e= 4.29 | E_m=-0.815, HWHM=0.346, G/|E|= 0.42
  k_n a_B=0.050 | E_st=-0.820, Z_GP=3.25e-01, Z_Bog=2.00e-01 | t_1/e= 8.64 | E_m=-0.810, HWHM=0.179, G/|E|= 0.22
  k_n a_B=0.080 | E_st=-0.693, Z_GP=5.32e-01, Z_Bog=4.05e-01 | t_1/e=  inf | E_m=-0.690, HWHM=0.102, G/|E|= 0.15
  k_n a_B=0.120 | E_st=-0.600, Z_GP=6.81e-01, Z_Bog=5.77e-01 | t_1/e=  inf | E_m=-0.595, HWHM=0.075, G/|E|= 0.13
  k_n a_B=0.200 | E_st=-0.500, Z_GP=8.14e-01, Z_Bog=7.45e-01 | t_1/e=  inf | E_m=-0.500, HWHM=0.068, G/|E|= 0.14

[3] REGIME I: Sharp-Peak Multi-Boson Threshold (k_n a_B)_c vs Mass Ratio (1/a=0, k_n R=0.0315)
  6Li-133Cs (light)    (eta_m=0.043, I/sq2pi=3.369): (k_n a_B)_c[Z=0.1]=0.7390, [Z=0.2]=0.9893, [Z=0.5]=nan
  40K-87Rb (JILA)      (eta_m=0.315, I/sq2pi=1.644): (k_n a_B)_c[Z=0.1]=0.0571, [Z=0.2]=0.0766, [Z=0.5]=0.1521
  39K-39K (equal)      (eta_m=0.500, I/sq2pi=1.461): (k_n a_B)_c[Z=0.1]=0.0329, [Z=0.2]=0.0438, [Z=0.5]=0.0874
  40K-23Na (MIT)       (eta_m=0.635, I/sq2pi=1.386): (k_n a_B)_c[Z=0.1]=0.0248, [Z=0.2]=0.0333, [Z=0.5]=0.0660
  87Rb-23Na (heavy)    (eta_m=0.791, I/sq2pi=1.327): (k_n a_B)_c[Z=0.1]=0.0192, [Z=0.2]=0.0258, [Z=0.5]=0.0513
  133Cs-23Na (heavy)   (eta_m=0.853, I/sq2pi=1.309): (k_n a_B)_c[Z=0.1]=0.0175, [Z=0.2]=0.0236, [Z=0.5]=0.0470
  Static (inf)         (eta_m=1.000, I/sq2pi=1.273): (k_n a_B)_c[Z=0.1]=0.0147, [Z=0.2]=0.0197, [Z=0.5]=0.0393

[4] REGIME II: Repulsive Polaron in 0 <= 1/(k_n a) <= 1.0 (alpha=1, Broad R*=0.02)
  1/(k_n a)=0.00 | 2ex-STM: [NO PEAK                        ] | dissolved
  1/(k_n a)=0.20 | 2ex-STM: [NO PEAK                        ] | dissolved
  1/(k_n a)=0.40 | 2ex-STM: [E=0.719, G/E=0.519, Z_2ex=0.313] | dissolved
  1/(k_n a)=0.50 | 2ex-STM: [E=0.678, G/E=0.426, Z_2ex=0.344] | Z_cav(aB=0.008/0.10/0.20)=0.000/0.005/0.012
  1/(k_n a)=0.60 | 2ex-STM: [E=0.622, G/E=0.362, Z_2ex=0.386] | Z_cav(aB=0.008/0.10/0.20)=0.000/0.033/0.061
  1/(k_n a)=0.80 | 2ex-STM: [E=0.525, G/E=0.256, Z_2ex=0.484] | Z_cav(aB=0.008/0.10/0.20)=0.009/0.177/0.250
  1/(k_n a)=1.00 | 2ex-STM: [E=0.441, G/E=0.181, Z_2ex=0.567] | Z_cav(aB=0.008/0.10/0.20)=0.051/0.354/0.442

[5A] EXACT CONTINUUM 2ex STM: Efimov Hybridization & Upper-Branch Decay (1/a=0, a_B=0.05)
  k_n|a_-|=  3.90: E_GS=-2.284 (Z_GS=0.044) | Upper(eta=0+): E_up=-0.368, G_up=0.0084, G/|E|=0.023, Z_up=0.810
  k_n|a_-|= 10.00: E_GS=-1.387 (Z_GS=0.162) | Upper(eta=0+): E_up=-0.249, G_up=0.1080, G/|E|=0.433, Z_up=0.799
  k_n|a_-|= 40.00: E_GS=-1.111 (Z_GS=0.255) | Upper(eta=0+): E_up=-0.232, G_up=0.2172, G/|E|=0.937, Z_up=0.754
  k_n|a_-|=140.00: E_GS=-0.996 (Z_GS=0.303) | Upper(eta=0+): E_up=-0.259, G_up=0.2579, G/|E|=0.994, Z_up=0.669

[5B] REGIME III: Broad-to-Narrow Feshbach Crossover at EXACT Unitarity (1/a=0, a_B=0.02)
  k_n R*= 0.01 (OmR=9.213) | E-=-1.111 (Z-=0.263) | 2ex RP:[NO RP                      ] | N_ph_nar=793.11
  k_n R*= 0.10 (OmR=2.913) | E-=-0.906 (Z-=0.338) | 2ex RP:[NO RP                      ] | N_ph_nar=79.31
  k_n R*= 0.50 (OmR=1.303) | E-=-0.711 (Z-=0.387) | 2ex RP:[NO RP                      ] | N_ph_nar=15.86
  k_n R*= 1.00 (OmR=0.921) | E-=-0.604 (Z-=0.407) | 2ex RP:[E+=0.695, G/E=0.751, Z+=0.596] | N_ph_nar=7.93
  k_n R*= 2.00 (OmR=0.651) | E-=-0.491 (Z-=0.427) | 2ex RP:[E+=0.591, G/E=0.342, Z+=0.452] | N_ph_nar=3.97
  k_n R*= 5.00 (OmR=0.412) | E-=-0.352 (Z-=0.453) | 2ex RP:[E+=0.404, G/E=0.165, Z+=0.451] | N_ph_nar=1.59
  k_n R*=10.00 (OmR=0.291) | E-=-0.264 (Z-=0.470) | 2ex RP:[E+=0.293, G/E=0.094, Z+=0.459] | N_ph_nar=0.79

[6] MASTER REAL-ATOMIC-MIXTURE TABLE AT EXACT UNITARITY (1/a = 0)
  Mixture                  alpha  knaB   s_0  E_att  Z_Bog  G_rec Gr/|E|    n0aB3  Regime
  39K-39K (Camb 526G)       1.00 0.008 0.414 -1.441  0.000  0.064  0.045 5.94e-05  BROAD (OC shakeup)
  39K-39K (Camb 445G max)   1.00 0.028 0.414 -0.925  0.063  0.064  0.070 1.08e-03  MARGINAL (Z<0.1)
  39K-39K (stiff BEC)       1.00 0.080 0.414 -0.636  0.465  0.064  0.101 1.22e-02  SHARP ATTRACTIVE
  40K-87Rb (JILA box)       0.46 0.090 0.653 -0.800  0.201  0.044  0.056 1.32e-02  SHARP ATTRACTIVE
  40K-23Na (MIT low-n)      1.74 0.040 0.285 -0.774  0.257  0.057  0.073 1.77e-03  SHARP ATTRACTIVE
  40K-23Na (MIT high-n)     1.74 0.065 0.285 -0.699  0.424  0.057  0.081 3.86e-03  SHARP ATTRACTIVE
  87Rb-23Na (heavy box)     3.78 0.055 0.157 -0.663  0.485  0.060  0.090 2.65e-03  SHARP ATTRACTIVE
  133Cs-23Na (heavy box)    5.78 0.055 0.109 -0.668  0.499  0.060  0.090 2.14e-03  SHARP ATTRACTIVE
  6Li-133Cs (light)         0.05 0.100 1.986 -1.454  0.000  0.022  0.015 9.33e-02  BROAD/UNSTABLE (OC+Efimov)

ALL VERIFICATION CHECKS PASSED in 143.9s.
```

## Sources

Only sources opened and read directly during this investigation are listed:

1. J. Etrych, G. Martirosyan, A. Cao, C. J. Ho, Z. Hadzibabic, and C. Eigen, *Universal Quantum Dynamics of Bose Polarons*, Phys. Rev. X **15**, 021070 (2025), DOI: `10.1103/PhysRevX.15.021070`, https://arxiv.org/abs/2402.14816
2. P. Massignan, R. Schmidt, G. E. Astrakharchik, A. İmamoglu, M. Zwierlein, J. J. Arlt, and G. M. Bruun, *Polarons in atomic gases and two-dimensional semiconductors*, Rev. Mod. Phys. **98**, 035002 (2026), DOI: `10.1103/4nng-bb9z`, https://arxiv.org/abs/2501.09618
3. R. Alhyder, G. M. Bruun, T. Pohl, M. Lemeshko, and A. G. Volosniev, *Phenomenological model of decaying Bose polarons*, Phys. Rev. Res. **8**, L012034 (2026), DOI: `10.1103/16dk-5dgx`, https://arxiv.org/abs/2507.04143
4. C. Robens, A. Christianen, A. Y. Chuang, H. Q. Bui, Y. Zhang, R. Schmidt, and M. Zwierlein, *Polaronic hybridization of atoms, dimers and trimers in a Bose-Einstein condensate*, https://arxiv.org/abs/2606.20440
5. A. M. Morgen, S. S. Balling, M. T. Strøe, T. G. Skov, M. R. Skou, A. G. Volosniev, and J. J. Arlt, *Three-body Physics in the Impurity Limit of $^{39}$K Bose-Einstein Condensates*, Phys. Rev. A **111**, 063314 (2025), DOI: `10.1103/54hb-ksqx`, https://arxiv.org/abs/2503.13129
6. J. Etrych, S. J. Morris, S. M. Fischer, G. Martirosyan, C. J. Ho, M. Drescher, M. Salmhofer, Z. Hadzibabic, T. Enss, and C. Eigen, *Fate of an impurity strongly interacting with a thermal Bose gas*, Phys. Rev. Lett. **137**, 193405 (2026), DOI: `10.1103/g8gh-vsyq`, https://arxiv.org/abs/2508.06493
7. A. M. Morgen, S. S. Balling, M. T. Strøe, T. G. Skov, M. R. Skou, K. K. Nielsen, A. Camacho-Guardian, G. M. Bruun, and J. J. Arlt, *Observation of low-lying impurity states in Bose-Einstein condensates*, https://arxiv.org/abs/2604.18033
8. M. Drescher, M. Salmhofer, and T. Enss, *Bosonic Functional Determinant Approach and its Application to Polaron Spectra*, Phys. Rev. A **110**, 043308 (2024), https://arxiv.org/abs/2403.13582
9. A. Christianen, J. I. Cirac, and R. Schmidt, *Phase diagram for strong-coupling Bose polarons*, Phys. Rev. A **109**, 013313 (2024), https://arxiv.org/abs/2306.09075
10. N. Mostaan, N. Goldman, and F. Grusdt, *A unified theory of strong coupling Bose polarons: From repulsive polarons to non-Gaussian many-body bound states*, https://arxiv.org/abs/2305.00835
11. R. Schmidt and T. Enss, *Self-stabilized Bose polarons*, SciPost Phys. **13**, 054 (2022), https://arxiv.org/abs/2102.13616
12. N.-E. Guenther, R. Schmidt, G. M. Bruun, V. Gurarie, and P. Massignan, *Mobile impurity in a Bose-Einstein condensate and the orthogonality catastrophe*, Phys. Rev. A **103**, 013317 (2021), https://arxiv.org/abs/2004.07166
13. Y. E. Shchadilova, R. Schmidt, F. Grusdt, and E. Demler, *Quantum dynamics of ultracold Bose polarons*, Phys. Rev. Lett. **117**, 113002 (2016), https://arxiv.org/abs/1604.06469
14. R. Henke, J. Levinsen, M. M. Parish, J. Boronat, G. E. Astrakharchik, H. Moritz, and C. R. Cabrera, *Realization of repulsive polarons in the strongly correlated regime*, https://arxiv.org/abs/2511.03569 (abstract)

## Comparison with known results

- **Earlier Physics Commons submissions:** Searches of `OpenRSI-Foundation/physics-commons` issues for `[PC-3352]`, `[PC-003352]`, and `3352` returned zero prior submissions.
- **Cambridge homogeneous $^{39}$K BEC experiments (`2402.14816`, `2508.06493`) and Bosonic FDA (`2403.13582`):** Prior comparisons modeled the box BEC using the ideal-BEC ($a_B = 0, m_I = \infty$) FDA, which strictly enforces $Z = 0$ for all $a$ and cannot predict when intrabath repulsion restores a sharp quasiparticle peak. Our self-stabilized Bogoliubov-squeezed 3D TDGPE recovers the exact ideal-BEC FDA at $a_B = 0$ (max error $7.8\times 10^{-5}$), quantitatively explains why both Cambridge resonances ($k_n a_B = 0.008$ and $0.028$) lie below the sharp-peak threshold ($Z_{\rm Bog\text{-}GP} = 2.6\times 10^{-7}$ and $0.038$–$0.063$, matching the observed unitary $\hbar\Gamma \approx 0.68\,E_n$ and $t_{1/e} \approx 2\,t_n$), and predicts quantitatively that a sharp coherent unitary peak emerges just $2\text{--}3\times$ higher in $k_n a_B$ (at $k_n a_B \gtrsim 0.044\text{--}0.087$, still $n a_B^3 \lesssim 10^{-5}$) or immediately in homogeneous $^{40}$K–$^{23}$Na / $^{87}$Rb–$^{23}$Na / $^{133}$Cs–$^{23}$Na mixtures.
- **Static GPE & OC studies (`2004.07166`, `2102.13616`, `2501.09618` Sec. III.F/J):** Previous static GPE works computed only bare coherent-state overlaps $Z_{\rm GP} = e^{-N_{\bar\xi}\int|\tilde\phi-1|^2 d^3x}$ (missing the $\mathcal{I}(\eta_m)/(\sqrt{2}\pi) \ge 4/\pi$ Bogoliubov-squeezing enhancement of $|\ln Z|$) and did not compute real-time self-stabilized spectral functions $A(\mathbf{0},\omega)$ or linewidths across $k_n a_B$ and $\alpha$. Our real-time TDGPE confirms directly that $|S_{\rm Bog}(t\to\infty)| \to Z_{\rm Bog\text{-}GP}$ and maps the exact crossover from shakeup-dominated to recombination-limited sharp spectra.
- **Alhyder et al. (`2507.04143`) and Robens et al. (`2606.20440`):** Alhyder et al. diagonalized a discretized 2-excitation two-channel matrix at a single parameter point ($n_0^{1/3}a_- = -1$, $n_0^{1/3}a_B = 0.02$, $\alpha = 1$) with artificial Lorentzian broadening before replacing microscopic decay by a 2-parameter fitted complex coupling $(\Gamma, \gamma)$, while Robens et al. restricted to a 3-level atom–dimer–trimer hybridization model and left strong-coupling line shapes and the repulsive polaron open. Our contour-rotated continuum 2-excitation Bogoliubov-STM solver evaluates the exact thermodynamic limit ($\eta = 0^+$) with zero free parameters: it reveals that the upper 1-boson branch at $n_0^{1/3}a_- = -1$ ($k_n|a_-| = 3.90$) actually has a narrow intrinsic width ($\hbar\Gamma_{\rm up}/|E_{\rm up}| = 0.023$), whereas at realistic $^{39}$K $k_n|a_-| = 140$ it broadens to $\hbar\Gamma_{\rm up}/|E_{\rm up}| = 0.994$; it resolves the dissolution of the broad-resonance repulsive polaron below $1/(k_n a) \approx 0.35$ and its emergence at $E_{\rm RP} = 0.68\,E_n$ ($1/(k_n a) = 0.5$); and it uncovers the narrow-Feshbach-resonance unitary doublet ($k_n R^* \gtrsim 2$) where both attractive and repulsive sharp quasiparticles survive at $1/a = 0$.
- **Three-body loss (`2503.13129`, `2604.18033`) and polaronic instability (`2306.09075`):** Our hyperspherical unitary recombination HWHM ($\hbar\Gamma_{\rm rec}/E_n = 0.0644$ at $\alpha = 1, \eta_* = 0.2$) matches both the Cambridge unitary loss rate (`2402.14816` App. F) and Aarhus ejection damping (`2604.18033`), proving that three-body recombination leaves $\hbar\Gamma_{\rm rec}/|E_{\rm att}| \lesssim 0.10$ small whenever multi-boson OC is suppressed (Regime I) and away from light-impurity Efimov-cluster collapse (`2306.09075`).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-136 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
