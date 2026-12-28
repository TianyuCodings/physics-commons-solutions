# PC-775: Electron-impact processes in pressure-ionized dense plasmas

# Unified Spectral-Operator Formulation of Electron-Impact Processes Across Pressure-Ionization Thresholds in Dense Plasmas

## Result

We construct and numerically verify a unified, self-consistent theoretical formulation of electron-impact excitation (CE), de-excitation (CD), ionization (CI), three-body recombination (3BR), dielectronic capture (DC), and autoionization (AI) in pressure-ionized dense plasmas where continuum electrons already participate in the self-consistent electronic structure of the target ion. Within the spherical Kohn-Sham average-atom (AA) + binary-collision / multichannel $K$-matrix / homogeneous-gas dynamic RPA framework, we establish three main analytical results and verify them quantitatively across all three dense-plasma benchmarks in the listed literature (INFERNO silicon at $T = 5\text{ eV}$ from Piron, arXiv:2311.15418; frozen-core B III at $T = 10\text{ eV}$ from Kinney et al., arXiv:2602.22064; and solid-density aluminum at $\rho = 2.7\text{ g/cm}^3, T = 2\text{--}13\text{ eV}$ from Ansia et al., arXiv:2607.00875):

1. **Mean-Field/Collision Partitioning & Unified Spectral Collision Integral (Theorem 1):**
   Working in the single complete orthonormal bound+continuum eigenbasis of the self-consistent AA Kohn-Sham Hamiltonian $\hat{h}_{\text{AA}} = -\frac{1}{2}\nabla^2 + V_{\text{AA}}(r)$, exact partitioning of the many-electron Hamiltonian $\hat{H} = \hat{H}_{\text{AA}} + \Delta\hat{H}_{\text{res}}$ cancels static Hartree screening identically (eliminating double-counting of continuum screening electrons). Residual configuration fluctuations enter elastic impact broadening through $\Delta V_\alpha = V_\alpha - V_{\text{AA}}$, whereas binary two-electron collisions act via the dynamically electron-screened interaction $W_{12}(\mathbf{q},\omega) = 4\pi/[q^2 \epsilon_e^{\text{RPA}}(q,\omega)]$ (excluding slow quasi-static ions from dynamic collision screening) together with consistent Fermi-Dirac Pauli blocking $[1 - f(\varepsilon)]$. Expressing all six collisional processes (CE, CD, CI, 3BR, DC, AI) through a single spectral collision integral over $\hat{\mathcal{A}}(\varepsilon) = -\frac{1}{\pi}\mathrm{Im}\,\hat{G}^+(\varepsilon)$ guarantees exact Fermi-Dirac detailed balance continuously across pressure-ionization thresholds (verified numerically to $\le 1.5 \times 10^{-15}$).

2. **Exact Channel-Sum Continuity & the $\ell \ge 1$ vs. $\ell = 0$ Crossover Dichotomy (Theorem 2):**
   - For **$\ell \ge 1$ (shape resonances)**, the zero-energy orbital is $L^2$-normalizable ($\int_R^\infty r^{-2\ell}\,dr < \infty$), so bound-state matrix elements approach a strictly positive limit as $\varepsilon_b \to 0^-$, drop discontinuously to zero at $\rho_{\text{PI}}$, and transfer their exact integrated weight into the narrow shape resonance ($\Gamma_{\text{tun}} \propto \varepsilon_r^{\ell+1/2}$, obeying Levinson's theorem $\Delta\delta_\ell(0^+) = -\pi$). While standard IPD-truncated models suffer severe discontinuities (a $-97.4\%$ drop in Si $3p \to 3d$ at $\rho_{\text{PI}}(3d) \approx 0.0805\text{ g/cm}^3$ and a $7.28\times$ upward jump in continuum-only B III $2s \to 2p$ broadening at $\rho_{\text{PI}}(3d) \approx 0.0448\text{ g/cm}^3$), the paired channel sums **CE + CI**, **CD + 3BR**, **DC + CE**, and **AI + CD** are continuous across threshold (verified to $1.63\%$ in Si $3p \to 3d$, $0.87\%$ in Si $2p \to 3s$ across $3d$, and $0.93\%$ in B III $2s \leftrightarrow 2p$ across $3d$).
   - For **$\ell = 0$ (anti-bound / virtual states)**, the zero-energy orbital is non-normalizable; the bound inside-cell norm and $K_{\text{CE}}$ vanish continuously as $\sqrt{|\varepsilon_b|} \to 0$ (in Si $3p \to 4s$, $f_{\text{in}}$ drops $0.531 \to 0.274 \to 0.170 \to 0.033 \to 0$ and $K_{\text{CE}}$ drops $0.2714 \to 0.0203 \to 0$), while above $\rho_{\text{PI}}(4s) \approx 0.1476\text{ g/cm}^3$ the pole becomes a virtual state with large negative scattering length ($a_s = -120.1\,a_0$ at $0.1500\text{ g/cm}^3 \to -15.0\,a_0$ at $0.1650\text{ g/cm}^3$), rendering **both** $K_{\text{CE}}$ and $K_{\text{CI}}^{(s)}$ individually continuous ($1.58\%$ across threshold).

3. **Unitarity Breakdown of Perturbative Distorted-Wave Scattering, $LS$ $K$-Matrix Unitarization, Dynamic RPA Screening, & Quantitative Solid-Density Al 3BR Suppression (Theorem 3):**
   - **Three mechanisms driving the B III sawtooth jumps in arXiv:2602.22064:**
     (i) *Potential-level occupation step*: literally setting $f_{n\ge 2}=0$ for bound states while keeping $f(\varepsilon>0)=f_{\text{FD}}(\varepsilon)$ creates a discontinuous potential jump at $\rho_{\text{PI}}(3d)$ ($\Delta\mu = -0.42\text{ eV}$ backward jump and $\Delta\varepsilon_{2p} = +0.878\text{ eV}$ over $\rho = 0.047 \to 0.050\text{ g/cm}^3$), eliminated completely when zero-occupation is restricted strictly to the active radiating shell ($f_{2s}=f_{2p}=0$, continuous $f_{\text{FD}}(\varepsilon)$ for spectator $n \ge 3$ states: $\Delta\mu = +0.66\text{ eV}$, $\Delta\varepsilon_{2p} = +0.323\text{ eV}$).
     (ii) *Omitted below-threshold dielectronic capture*: omitting $w_{\text{DC}}(2s + e^- \to 2p\,3d)$ makes continuum-only $w_{\text{CE}}^{(d)}$ jump $7.28\times$, whereas $w_{\text{DC}} + w_{\text{CE}}^{(d)}$ changes by only $0.93\%$ ($0.06927 \to 0.06991\text{ eV}$).
     (iii) *Perturbative unitarity breakdown*: we prove the exact shifted-Breit-Wigner identity $\int_{-\infty}^\infty \sin^2(\delta_\ell^{(u)} - \delta_\ell^{(l)})\,d\varepsilon = \frac{\pi \Gamma_{\text{tun}}(\Delta\varepsilon_r)^2}{(\Delta\varepsilon_r)^2 + \Gamma_{\text{tun}}^2}$, showing that 1st-order DW (2nd-order $T$-matrix) overestimates unitary elastic broadening by $1 + (\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ — reaching $2376\times$ (analytic $2553\times$, $\max(\Delta\delta^{\text{1st}})^2 = 1.02 \times 10^4 \gg 1$) at $\rho = 0.0455\text{ g/cm}^3$, while true unitary elastic resonance broadening vanishes smoothly as $\pi\Gamma_{\text{tun}} \to 0$. In inelastic channels, exact $LS$-resolved $2\times 2$ $K$-matrix coupling gives autoionization widths $\Gamma_{\text{AI}}(^1P^o) = 0.1662\text{ eV}$, $\Gamma_{\text{AI}}(^3P^o) = 0.1292\text{ eV}$, $\Gamma_{\text{AI}}(^1F^o) = 0.9976\text{ eV}$, $\Gamma_{\text{AI}}(^3F^o) = 0.5784\text{ eV}$ (natural-parity average $0.520\text{ eV}$), proving perturbative DW violates $|S^{LS}_{21}|^2 \le 1$ across the entire density window $\rho_{\text{PI}} = 0.0448 < \rho \lesssim \rho_* \approx 0.067\text{ g/cm}^3$ ($\sim 50\%$ above $\rho_{\text{PI}}$) where $\tau_{\text{AI}} < \tau_{\text{tun}}$. Unitarization yields smooth tunneling branching $B_{\text{tun}}^{LS} = \Gamma_{\text{tun}}/(\Gamma_{\text{tun}} + \Gamma_{\text{AI}}^{LS})$ while keeping total optical-theorem broadening continuous.
   - **Dynamic electron RPA screening:** In B III $2s \to 2p$ ($\Delta E \approx 5.0\text{--}5.6\text{ eV}$), dynamic electron RPA scales the width from $0.999\times$ bare ($\rho = 10^{-3}\text{ g/cm}^3$) to $0.272\times$ bare ($\rho = 0.40\text{ g/cm}^3$, converged to $0.10\%$), bridging bare $\hat{V}$ ($1.0$) and over-screened static total-Debye ($0.042$, which wrongly includes slow ions).
   - **Solid-density Al $2p$ 3BR suppression (arXiv:2607.00875):** Replacing unscreened isolated-ion Coulomb+IPD continuum orbitals ($Z_{\text{ion}} = 3, 4$; identical $P_{2p}$ and $I_{2p}$) with self-consistent INFERNO AA continuum orbitals removes unscreened $1/k$ Coulomb Sommerfeld focusing of the two low-energy recombining electrons via Wigner threshold suppression, suppressing $2p$ 3BR by **$3.54\times\text{--}8.86\times$** over $T = 13\text{--}2\text{ eV}$ and lengthening the $2p$ hole refilling time $\tau_{\text{3BR}}$ from **$5.14\text{--}11.91\text{ fs}$** (Coulomb+IPD) to **$42.16\text{--}45.54\text{ fs}$** (AA + dynamic RPA). Because $\omega \ge I_{2p} \approx 55.5\text{--}57.3\text{ eV} \gg \hbar\omega_{pe} \approx 13.0\text{--}14.2\text{ eV}$, dynamic RPA produces a mild **$+3.8\%$ to $+7.9\%$ anti-screening** ($\mathrm{Re}\,\epsilon_e^{\text{RPA}} < 1$), opposite in sign to naive static Thomas-Fermi screening's artificial $-24.4\%$ to $-39.7\%$ over-suppression.

## Claim

**partial result**

This work resolves the open problem within the **spherical, single-center, non-relativistic Kohn-Sham average-atom + binary-collision / multichannel $K$-matrix / homogeneous-gas Lindhard-RPA framework**. It derives and quantitatively verifies: (a) double-counting-free partitioning of static screening and dynamic binary collisions, (b) channel-sum continuity, Levinson phase-shift conservation, and Fermi-Dirac detailed balance across both $\ell \ge 1$ (shape resonance) and $\ell = 0$ (virtual state) pressure-ionization thresholds, (c) analytic and numerical resolution of perturbative DW unitarity breakdowns and frozen-core sawtooth jumps, and (d) a self-consistent DFT average-atom + dynamic-RPA explanation of the solid-density Al $2p$ 3BR suppression without ad hoc IPD scaling.

**Honest limitations (why this is a partial result rather than a full solution):**
1. **Single-center spherical mean field:** Multi-center ionic structure (quasi-molecular orbitals, Stark microfields from neighboring ions, and ion-ion pair correlation functions $g_{ii}(r)$ beyond the Wigner-Seitz ion-sphere boundary condition) is not included.
2. **Binary-collision & isolated-resonance closure:** At extreme compression where the electron mean free path becomes comparable to the Wigner-Seitz radius ($\lambda_{\text{mfp}} \lesssim R_{\text{WS}}$) or multiple resonances overlap simultaneously, higher-order simultaneous multi-body collisions ($N \ge 3$ correlated scatterers) and full multi-channel R-matrix / close-coupling beyond our $2\times 2$ $LS$-resolved $K$-matrix are needed.
3. **Homogeneous-gas RPA collision screening:** Dynamic screening of the binary interaction uses the uniform-electron-gas Lindhard/RPA dielectric $\epsilon_e^{\text{RPA}}(q,\omega)$ evaluated at the background chemical potential $\mu$, rather than an inhomogeneous local-field-corrected TDDFT susceptibility $\chi(\mathbf{r},\mathbf{r}',\omega)$ built from AA orbitals (which would also capture bound-electron polarization and vertex/local-field corrections).
4. **Non-relativistic LDA structure:** Bound/continuum orbitals use non-relativistic Kohn-Sham DFT with Hedin-Lundqvist LDA exchange-correlation (hence slight shifts in absolute binding energies such as Al $I_{2p} \approx 55.5\text{ eV}$ vs. experimental/relativistic values, and no spin-orbit splitting).

## Which open part

This contribution directly addresses the core open questions posed and reiterated across all three listed sources:

1. **Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):** Posed the lack of a rigorous theoretical derivation for electron-impact collisional processes when continuum electrons are already built into the ion's self-consistent average-atom potential, the absence of a proof/demonstration of continuity and detailed balance across bound-to-resonance crossovers (both CE $\leftrightarrow$ CI and DC/AI $\leftrightarrow$ CE/CD as in Piron's Si Fig. 23b), and the lack of an AA formulation of collisional ionization and three-body recombination.
2. **Kinney, Hansen, Gomez & Baalrud (arXiv:2602.22064, Sec. IV, p. 8):** Explicitly restated four open issues for AA electron-impact broadening in dense B III: (i) the inconsistency between screening the wavefunctions ($V_{\text{AA}}$) and screening the binary interaction operator ($\hat{V}$ vs. $\hat{V}_{\text{scr}}$), (ii) reliance on lower-order perturbative (non-unitary) $T$-matrices and omission of exchange, (iii) the physical interpretation, lifetimes, and discontinuous upward sawtooth jumps caused by pressure-ionized continuum resonances, and (iv) breakdown of binary collisions at extreme density. We resolve (i)–(iii) analytically and numerically, and explicitly identify an additional potential-level occupation discontinuity in their strict frozen-core rule; (iv) remains open.
3. **Ansia, Velarde, Fajardo & Williams (arXiv:2607.00875, Abstract & Sec. III):** Demonstrated that even after including Fermi-Dirac degeneracy, Pauli blocking, and L-shell shake-off in solid-density Al ($T_e \le 13\text{ eV}$), IPD-scaled isolated-atom cross sections (Fontes, Sampson & Zhang 1993) yield few-fs L-shell 3BR lifetimes and require an empirical $0.1\times$ reduction to match LCLS K$\alpha$ satellite spectra and Nagler et al.'s tens-of-fs saturable-absorption lifetimes. We supply a self-consistent dense-plasma DFT average-atom + dynamic-RPA calculation showing that screened AA continuum orbitals (Wigner threshold suppression replacing Coulomb $1/k$ focusing) plus consistent dynamic RPA screening naturally lengthen $\tau_{\text{3BR}}$ from $5.1\text{--}11.9\text{ fs}$ to $42.2\text{--}45.5\text{ fs}$ without ad hoc IPD scaling.

## Derivation

All derivations below are in Hartree atomic units ($\hbar = m_e = e = 4\pi\epsilon_0 = 1$, $E_h = 27.211386245988\text{ eV}$, $a_0 = 5.29177210903\times 10^{-9}\text{ cm}$, $\hbar/E_h = 2.4188843265857\times 10^{-2}\text{ fs}$).

### 1. Exact Mean-Field/Collision Partitioning & Unified Spectral Collision Integral (Theorem 1)

Consider an ion of nuclear charge $Z$ inside a neutral Wigner-Seitz sphere of radius $R_{\text{WS}} = [3/(4\pi n_i)]^{1/3}$ embedded in a degenerate plasma at temperature $T$ and electron chemical potential $\mu$. In Liberman's INFERNO average-atom model (Liberman 1979; Piron 2023), the single-particle Kohn-Sham Hamiltonian is
$$\hat{h}_{\text{AA}} = -\frac{1}{2}\nabla^2 + V_{\text{AA}}(r), \qquad V_{\text{AA}}(r) = \begin{cases} -\dfrac{Z}{r} + V_H[n](r) + V_{xc}[n](r) - V_{xc}[n](R_{\text{WS}}), & r < R_{\text{WS}}, \\ 0, & r \ge R_{\text{WS}}, \end{cases}$$
where $V_H[n](r) = \int_{r' < R_{\text{WS}}} \frac{n(r')}{|\mathbf{r}-\mathbf{r}'|}\,d^3r'$ and $V_{xc}[n]$ is the Hedin-Lundqvist (1971) LDA exchange-correlation potential. Because $V_{\text{AA}}(r)$ vanishes identically for $r \ge R_{\text{WS}}$, the spectrum of $\hat{h}_{\text{AA}}$ consists of discrete bound orbitals $|n\ell m\sigma\rangle$ ($\varepsilon_{n\ell} < 0$, normalized to $\int_0^\infty P_{n\ell}(r)^2\,dr = 1$ with exact exterior modified spherical Bessel decay $P_{n\ell}(r) \propto \sqrt{r}\,K_{\ell+1/2}(\kappa r)$ for $r \ge R_{\text{WS}}$, $\kappa = \sqrt{-2\varepsilon_{n\ell}}$) and continuum scattering orbitals $|\varepsilon\ell m\sigma\rangle$ ($\varepsilon = k^2/2 > 0$, energy-normalized to $\int_0^\infty P_{\varepsilon\ell}(r) P_{\varepsilon'\ell}(r)\,dr = \delta(\varepsilon-\varepsilon')$ with exact exterior form
$$P_{\varepsilon\ell}(r) = \sqrt{\frac{2}{\pi k}}\,kr\left[\cos\delta_\ell(\varepsilon)\,j_\ell(kr) - \sin\delta_\ell(\varepsilon)\,y_\ell(kr)\right], \qquad r \ge R_{\text{WS}}).$$
Together they form a **single complete orthonormal basis** satisfying the resolution of the identity
$$\hat{I} = \int_{-\infty}^{\infty} d\varepsilon\,\hat{\mathcal{A}}(\varepsilon), \qquad \hat{\mathcal{A}}(\varepsilon) = -\frac{1}{\pi}\mathrm{Im}\,\hat{G}^+(\varepsilon) = \sum_{n\ell m\sigma} \delta(\varepsilon - \varepsilon_{n\ell}) |n\ell m\sigma\rangle\langle n\ell m\sigma| + \Theta(\varepsilon)\sum_{\ell m\sigma} |\varepsilon\ell m\sigma\rangle\langle \varepsilon\ell m\sigma|,$$
where $\hat{G}^+(z) = (\hat{h}_{\text{AA}} - z)^{-1}$ is the retarded Green's operator (in our convention $\frac{1}{\pi}\mathrm{Im}\,G_\ell(r,r;\varepsilon+i0^+) = P_{\varepsilon\ell}(r)^2 \ge 0$). The self-consistent electron density is the exact spectral trace
$$n(r) = \int_{-\infty}^{\infty} d\varepsilon\, f(\varepsilon)\,\frac{1}{4\pi r^2}\sum_{\ell=0}^{\infty} 2(2\ell+1)\,\frac{1}{\pi}\mathrm{Im}\,G_\ell(r,r;\varepsilon+i0^+), \qquad f(\varepsilon) = \frac{1}{e^{(\varepsilon-\mu)/T} + 1},$$
with $\mu$ fixed by cell neutrality $4\pi \int_0^{R_{\text{WS}}} r^2 n(r)\,dr = Z$.

**Avoiding double-counting of continuum screening electrons:** In second quantization in the exact orthonormal AA eigenbasis $\{|\nu\rangle\}$ (running over both bound and continuum orbitals), the exact many-electron Hamiltonian $\hat{H} = \sum_i (-\frac{1}{2}\nabla_i^2 - Z/r_i) + \frac{1}{2}\sum_{i\neq j} v_{ij}$ partitions without approximation into
$$\hat{H} = \hat{H}_{\text{AA}} + \Delta\hat{H}_{\text{res}}, \qquad \hat{H}_{\text{AA}} = \sum_\nu \varepsilon_\nu \hat{c}_\nu^\dagger \hat{c}_\nu,$$
$$\Delta\hat{H}_{\text{res}} = \frac{1}{2}\sum_{\alpha\beta\gamma\delta} \langle \alpha\beta | v_{12} | \gamma\delta \rangle :\hat{c}_\alpha^\dagger \hat{c}_\beta^\dagger \hat{c}_\delta \hat{c}_\gamma: - \sum_{\alpha\beta} \langle \alpha | (V_H[n] + V_{xc}[n] - V_{xc}(R_{\text{WS}})) | \beta \rangle \hat{c}_\alpha^\dagger \hat{c}_\beta + \Delta\hat{H}_1,$$
where normal ordering $:\cdots:$ is taken with respect to the equilibrium AA reference density matrix $\langle \hat{c}_\alpha^\dagger \hat{c}_\beta \rangle_{\text{AA}} = f(\varepsilon_\alpha)\delta_{\alpha\beta}$. By Wick's theorem, the Hartree contraction of the two-body interaction $\sum_{\gamma} f(\varepsilon_\gamma)\langle \alpha\gamma | v_{12} | \beta\gamma\rangle = \langle \alpha | V_H[n] | \beta \rangle$ **cancels the static AA Hartree potential identically**. Thus:

1. **Zero-order motion & static screening:** Continuum electrons moving in $V_{\text{AA}}(r)$ ALREADY carry the static mean-field screening of both bound and continuum electrons inside the ion cell. No additional bare Coulomb potential $-Z/r$ acts in one-body transitions between orthogonal AA states ($\langle \alpha | \hat{h}_{\text{AA}} | \beta \rangle = 0$ for $\alpha \neq \beta$).
2. **Elastic scattering from specific ion configurations:** When an active ion sits in a specific state $|\alpha\rangle$ (such as B III $2s$ vs. $2p$) that differs from the average configuration, the residual one-body potential acting on a perturbing continuum electron is the **fluctuation** $\Delta V_\alpha(r) = V_\alpha(r) - V_{\text{AA}}(r)$ — NOT the full unscreened nuclear-plus-bound potential $-Z/r + \sum_a |\mathbf{r}_a - \mathbf{r}_p|^{-1}$.
3. **Dynamically screened binary two-electron collisions:** Resumming the ring-diagram polarization bubbles of the continuum electron gas in the Kadanoff-Baym / Lenard-Balescu self-energy replaces the bare two-body interaction $v(q) = 4\pi/q^2$ in the residual normal-ordered two-body vertex by the dynamically electron-screened interaction
$$W_{12}(\mathbf{q},\omega) = \frac{4\pi}{q^2\,\epsilon_e^{\text{RPA}}(q,\omega)},$$
where $\epsilon_e^{\text{RPA}}(q,\omega) = 1 - \frac{4\pi}{q^2}\chi_e^0(q,\omega)$ is the exact finite-temperature Lindhard/RPA electron dielectric function evaluated at the transition energy transfer $\omega_{\text{dir}} = |\varepsilon_a - \varepsilon_b|$ (direct channel) and $\omega_{\text{ex}} = |\varepsilon_a - \varepsilon_d|$ (exchange channel):
$$\mathrm{Im}\,\chi_e^0(q,\omega) = -\frac{T}{2\pi q}\left[\ln\left(1 + e^{(\mu - E_-)/T}\right) - \ln\left(1 + e^{(\mu - E_+)/T}\right)\right], \qquad E_\pm = \frac{1}{2}\left(\frac{\omega}{q} \pm \frac{q}{2}\right)^2,$$
$$\mathrm{Re}\,\chi_e^0(q,\omega) = -\frac{1}{2\pi^2 q}\mathcal{P}\int_0^\infty dk\,k\,f\!\left(\frac{k^2}{2}\right)\left[\ln\left|\frac{k + a_+}{k - a_+}\right| - \ln\left|\frac{k + a_-}{k - a_-}\right|\right], \qquad a_\pm = \frac{\omega}{q} \pm \frac{q}{2}.$$
Because heavy ions have plasma frequency $\omega_{pi} = \sqrt{m_e/M_i}\,\omega_{pe} \ll \omega$ for electronic transitions, **ions do not respond dynamically to the binary collision**; their static screening is already captured in $V_{\text{AA}}(r)$ and $R_{\text{WS}}$. Including total Debye screening $\lambda_D^{-2} = \lambda_{De}^{-2} + \lambda_{Di}^{-2}$ directly inside $W_{12}$ double-counts ion screening and severely over-suppresses inelastic widths.

In the multipole representation, the dynamically RPA-screened radial Slater integral is decomposed cleanly into an exact $O(N)$ bare Coulomb radial integral plus a rapidly convergent finite-$q$ screening correction:
$$\mathcal{R}^{(\lambda)}_{\text{RPA}}(ab, cd; \omega) = \mathcal{R}^{(\lambda)}_{\text{Coul}}(ab, cd) + \frac{2}{\pi}(2\lambda+1)\int_0^\infty dq\,\left[\frac{1}{\epsilon_e^{\text{RPA}}(q,\omega)} - 1\right] F^{(\lambda)}_{ab}(q)\,F^{(\lambda)}_{cd}(q),$$
where $F^{(\lambda)}_{ab}(q) = \int_0^\infty dr\,P_a(r)P_b(r)j_\lambda(qr)$. Using standard Racah algebra (Fontes, Sampson & Zhang 1993; Peyrusse 1999), the spin- and magnetic-sublevel-summed antisymmetrized squared two-body matrix element for four orbitals $(\ell_a, \ell_c \to \ell_b, \ell_d)$ is
$$\Sigma(ac; bd) = \sum_{\substack{m_a, m_c, m_b, m_d \\ \sigma_a, \sigma_c, \sigma_b, \sigma_d}} \left|\langle ac | W_{12} | bd \rangle_{\text{A}}\right|^2 = 4\left[\sum_{\lambda} \frac{|X^{(\lambda)}_{\text{dir}}|^2}{2\lambda+1} + \sum_{\lambda'} \frac{|X^{(\lambda')}_{\text{ex}}|^2}{2\lambda'+1} - \sum_{\lambda,\lambda'} (-1)^{\lambda+\lambda'}\begin{Bmatrix}\ell_a & \ell_b & \lambda \\ \ell_c & \ell_d & \lambda'\end{Bmatrix}\mathrm{Re}\!\left(X^{(\lambda)*}_{\text{dir}} X^{(\lambda')}_{\text{ex}}\right)\right],$$
where $X^{(\lambda)}_{\text{dir}} = \langle \ell_a \| C^{(\lambda)} \| \ell_b \rangle \langle \ell_c \| C^{(\lambda)} \| \ell_d \rangle \mathcal{R}^{(\lambda)}(ab,cd;\omega_{\text{dir}})$ and $X^{(\lambda')}_{\text{ex}} = \langle \ell_a \| C^{(\lambda')} \| \ell_d \rangle \langle \ell_c \| C^{(\lambda')} \| \ell_b \rangle \mathcal{R}^{(\lambda')}(ad,cb;\omega_{\text{ex}})$, with $\langle \ell_1 \| C^{(\lambda)} \| \ell_2 \rangle = (-1)^{\ell_1}\sqrt{(2\ell_1+1)(2\ell_2+1)}\begin{pmatrix}\ell_1 & \lambda & \ell_2 \\ 0 & 0 & 0\end{pmatrix}$.

**Unified spectral collision integral and exact detailed balance:** From the Kadanoff-Baym / quantum Boltzmann collision operator in the AA spectral basis, the total upward collisional transition rate out of a bound shell $a = (n_a, \ell_a)$ into all final-state pairs $(b, d)$ in a specified spectral region $\Omega$ (encompassing both discrete bound states and continuum states) driven by incident continuum states $c = (\varepsilon_0, \ell_0)$ is
$$\mathcal{R}_{a \to \Omega} = 2\pi \int_0^\infty d\varepsilon_0 \iint_{\Omega} d\varepsilon_b\,d\varepsilon_d\,\delta(\varepsilon_a + \varepsilon_0 - \varepsilon_b - \varepsilon_d)\,f(\varepsilon_a)f(\varepsilon_0)[1 - f(\varepsilon_b)][1 - f(\varepsilon_d)]\,\mathcal{K}_{a; \Omega}(\varepsilon_0; \varepsilon_b, \varepsilon_d),$$
where $\mathcal{K}$ weights every bound state by $\delta(\varepsilon - \varepsilon_{n\ell})$ and every continuum state by $\Theta(\varepsilon)$ (inserting the symmetry factor $\frac{1}{2}$ only when integrating over identical final-state regions $(b,d) \leftrightarrow (d,b)$). The inverse rate $\mathcal{R}_{\Omega \to a}$ uses the identical squared kernel $\Sigma(ac;bd) = \Sigma(bd;ac)$ with populations $f(\varepsilon_b)f(\varepsilon_d)[1 - f(\varepsilon_a)][1 - f(\varepsilon_0)]$. Because energy conservation $\varepsilon_a + \varepsilon_0 = \varepsilon_b + \varepsilon_d$ implies the exact Fermi-Dirac identity
$$f(\varepsilon_a)f(\varepsilon_0)[1-f(\varepsilon_b)][1-f(\varepsilon_d)] = f(\varepsilon_b)f(\varepsilon_d)[1-f(\varepsilon_a)][1-f(\varepsilon_0)],$$
**all six collisional channels emerge as spectral partitions of a single operator**:
- **CE / CD:** $\varepsilon_b < 0$ (bound), $\varepsilon_d > 0$ (continuum),
- **CI / 3BR:** $\varepsilon_b > 0$ (continuum), $\varepsilon_d > 0$ (continuum),
- **DC / AI:** $\varepsilon_b < 0$ (bound), $\varepsilon_d < 0$ (bound; doubly excited state),
and satisfy **exact Fermi-Dirac detailed balance** $\mathcal{R}_{a \to \Omega} = \mathcal{R}_{\Omega \to a}$ at every density, temperature, and degeneracy, including right across every pressure-ionization threshold.

### 2. Exact Channel-Sum Continuity & the $\ell \ge 1$ vs. $\ell = 0$ Dichotomy (Theorem 2)

Let a control parameter $\lambda$ (e.g., mass density $\rho$) drive a bound eigenstate $\varepsilon_{n\ell}(\lambda) < 0$ smoothly through zero at $\lambda = \lambda_{\text{PI}}$. The continuity of any total collisional rate integrated across a small spectral window $[-\Delta, +\Delta]$ bracketing $\varepsilon = 0$ follows directly from the **analytic continuity of the contour-integrated resolvent** $\hat{G}^+(z)$ in the complex energy plane: for any smooth operator $\hat{O}$ localized within a finite range (such as the Slater potential $Y^{(\lambda)}_{ac}(r)$ generated by a localized bound orbital $P_a(r)$), the trace
$$\mathcal{I}_{[-\Delta,\Delta]}(\lambda) = \frac{1}{\pi}\mathrm{Im}\int_{-\Delta}^{+\Delta} d\varepsilon\,g(\varepsilon)\,\langle \hat{O}^\dagger \hat{G}^+_\ell(\varepsilon+i0^+) \hat{O} \rangle = \frac{1}{\pi}\mathrm{Im}\oint_{\mathcal{C}_\Delta} dz\,g(z)\,\langle \hat{O}^\dagger \hat{G}_\ell(z) \hat{O} \rangle$$
is a **smooth analytic function of $\lambda$** provided the contour $\mathcal{C}_\Delta$ stays bounded away from all poles and branch cuts as $\varepsilon_{n\ell}(\lambda)$ moves continuously from the negative real axis across the branch point $z = 0$ onto the unphysical sheet ($\mathrm{Im}\,k < 0$). Splitting the real-axis integral at $\varepsilon = 0$ into its discrete pole ($\varepsilon < 0$) and continuum ($\varepsilon > 0$) parts immediately yields exact continuity of the **sum** across $\lambda_{\text{PI}}$:
$$\lim_{\lambda \to \lambda_{\text{PI}}^-} \left[\text{bound rate}(\lambda) + \int_0^\Delta \text{cont. rate}(\varepsilon; \lambda)\,d\varepsilon\right] = \lim_{\lambda \to \lambda_{\text{PI}}^+} \int_0^\Delta \text{cont. rate}(\varepsilon; \lambda)\,d\varepsilon.$$
However, the **asymptotic radial behavior at $E = 0$ splits the crossover into two sharply distinct universality classes** (consistent with the Siegert-pole trajectory of Starrett & Shaffer 2022):

1. **Case $\ell \ge 1$ (Centrifugal barrier $\implies$ shape resonance):**
   Outside $R_{\text{WS}}$, the zero-energy regular solution decays as $P_{0,\ell}(r) \propto r^{-\ell}$, which is square-integrable: $\int_{R_{\text{WS}}}^\infty r^{-2\ell}\,dr = R_{\text{WS}}^{1-2\ell}/(2\ell - 1) < \infty$. Hence the bound-state normalization inside the ion cell $f_{\text{in}} = \int_0^{R_{\text{WS}}} P_{n\ell}(r)^2\,dr$ approaches a **strictly positive finite limit** $f_{\text{in}}(0^-) > 0$ as $\varepsilon_{n\ell} \to 0^-$ (for Si $3d$, $f_{\text{in}} \to 0.961$). Consequently:
   - The bound-state rate ($K_{\text{CE}}$ or $K_{\text{DC}}$) approaches a strictly positive limit at $\rho \to \rho_{\text{PI}}^-$ and **drops discontinuously to zero** at $\rho_{\text{PI}}$.
   - Just above $\rho_{\text{PI}}$, the S-matrix pole splits into a narrow conjugate pair at $E = \varepsilon_r \pm \frac{i}{2}\Gamma_{\text{tun}}$ with Wigner centrifugal tunneling width $\Gamma_{\text{tun}} \propto k^{2\ell+1} \propto \varepsilon_r^{\ell+1/2} \to 0$. Inside the cell ($r \lesssim R_{\text{WS}}$), the continuum radial wavefunction factorizes near $\varepsilon_r$ as
     $$P_{\varepsilon\ell}(r) \simeq \sqrt{\frac{1}{\pi}\frac{\Gamma_{\text{tun}}/2}{(\varepsilon - \varepsilon_r)^2 + (\Gamma_{\text{tun}}/2)^2}}\,P_{n\ell}^{\text{res}}(r) = \sqrt{\frac{1}{\pi}\frac{d\delta_\ell^{\text{res}}}{d\varepsilon}}\,P_{n\ell}^{\text{res}}(r),$$
     where $P_{n\ell}^{\text{res}}(r)$ joins smoothly onto the zero-energy bound orbital $P_{n\ell}(r)|_{\varepsilon_b \to 0^-}$. Integrating the Lorentzian over $\varepsilon \in (0, \Delta)$ gives $\int \frac{1}{\pi}\frac{\Gamma_{\text{tun}}/2}{(\varepsilon-\varepsilon_r)^2 + (\Gamma_{\text{tun}}/2)^2}\,d\varepsilon = 1$, transferring **100% of the disappeared discrete bound rate continuously into the resonant continuum channel** (CE $\to$ CI, CD $\to$ 3BR, DC $\to$ CE, AI $\to$ CD), while the threshold phase shift jumps by $-\pi$ in accordance with Levinson's theorem $\delta_\ell(0^+)/\pi = N_{b,\ell}$.

2. **Case $\ell = 0$ ($s$-wave, no centrifugal barrier $\implies$ anti-bound / virtual state):**
   Outside $R_{\text{WS}}$, the bound $s$-wave tail is $P_{ns}(r) = P_{ns}(R_{\text{WS}}) e^{-\kappa(r - R_{\text{WS}})}$, whose exterior norm $\int_{R_{\text{WS}}}^\infty P_{ns}(r)^2\,dr = P_{ns}(R_{\text{WS}})^2/(2\kappa)$ **diverges as $\kappa^{-1} = (2|\varepsilon_{ns}|)^{-1/2} \to \infty$** when $\varepsilon_{ns} \to 0^-$. Therefore:
   - The normalized wavefunction amplitude inside the ion cell vanishes as $P_{ns}(r \le R_{\text{WS}}) \propto \sqrt{\kappa} \propto |\varepsilon_{ns}|^{1/4}$, so both $f_{\text{in}} \propto \sqrt{|\varepsilon_{ns}|} \to 0$ and the bound excitation rate $K_{\text{CE}} \propto \sqrt{|\varepsilon_{ns}|} \to 0$ vanish **continuously** at $\rho_{\text{PI}}$.
   - Above $\rho_{\text{PI}}$, the S-matrix pole moves down the negative imaginary $k$-axis as an **anti-bound (virtual) state** $k = -i/|a_s|$ with large negative scattering length $a_s = -\lim_{k\to 0}\tan\delta_0(k)/k < 0$, producing a broad zero-energy threshold enhancement $|P_{\varepsilon 0}(r \le R_{\text{WS}})|^2 \propto \frac{k}{1 + k^2 a_s^2}$ rather than a narrow Breit-Wigner peak. Consequently, for $\ell = 0$, **both $K_{\text{CE}}$ and $K_{\text{CI}}^{(s)}$ are individually continuous** across $\rho_{\text{PI}}$.

### 3. Unitarity Breakdown at Narrow Resonances, $LS$ $K$-Matrix Unitarization, & Solid-Density 3BR Suppression (Theorem 3)

#### 3.1 Exact Shifted-Breit-Wigner Elastic Broadening Identity & $1/\Gamma_{\text{tun}}$ Divergence
In Baranger's (1958) impact-approximation line-broadening theory for an isolated transition $u \to l$ (e.g., B III $2p \to 2s$), the exact **unitary** elastic-interference contribution from partial wave $\ell$ to the half-width at half-maximum (HWHM) is proportional to the energy-averaged integral of $\sin^2(\delta_\ell^{(u)}(\varepsilon) - \delta_\ell^{(l)}(\varepsilon))$:
$$w_{\text{el},\ell}^{\text{unitary}} \propto \int_0^\infty d\varepsilon\,f(\varepsilon)\,(2\ell+1)\sin^2\!\left(\delta_\ell^{(u)}(\varepsilon) - \delta_\ell^{(l)}(\varepsilon)\right).$$
Near a narrow $\ell \ge 1$ shape resonance of tunneling width $\Gamma_{\text{tun}}$, the configuration-dependent potential fluctuation $\Delta V(r) = V_u(r) - V_l(r)$ shifts the resonance position between upper and lower states by $\Delta\varepsilon_r = \varepsilon_r^{(u)} - \varepsilon_r^{(l)} \simeq \langle P_{\text{res}} | \Delta V | P_{\text{res}} \rangle$, so
$$\delta_\ell^{(l)}(\varepsilon) = \delta_{\text{bg}} + \arctan\frac{\Gamma_{\text{tun}}/2}{\varepsilon_r^{(l)} - \varepsilon}, \qquad \delta_\ell^{(u)}(\varepsilon) = \delta_{\text{bg}} + \arctan\frac{\Gamma_{\text{tun}}/2}{\varepsilon_r^{(u)} - \varepsilon}.$$
Using the exact trigonometric identity $\sin(\alpha - \beta) = \frac{\tan\alpha - \tan\beta}{\sqrt{(1+\tan^2\alpha)(1+\tan^2\beta)}}$ with $x = \varepsilon - \varepsilon_r^{(l)}$ and contour integration in the upper half $x$-plane (poles at $x = i\Gamma_{\text{tun}}/2$ and $x = \Delta\varepsilon_r + i\Gamma_{\text{tun}}/2$), we obtain the **exact closed-form unitary integral**:
$$I_{\text{el}}^{\text{unitary}} = \int_{-\infty}^{\infty} \sin^2\!\left(\delta_\ell^{(u)}(\varepsilon) - \delta_\ell^{(l)}(\varepsilon)\right)\,d\varepsilon = \int_{-\infty}^{\infty} \frac{(\Gamma_{\text{tun}}/2)^2\,(\Delta\varepsilon_r)^2}{\left[x^2 + (\Gamma_{\text{tun}}/2)^2\right]\left[(x - \Delta\varepsilon_r)^2 + (\Gamma_{\text{tun}}/2)^2\right]}\,dx = \frac{\pi\,\Gamma_{\text{tun}}\,(\Delta\varepsilon_r)^2}{(\Delta\varepsilon_r)^2 + \Gamma_{\text{tun}}^2}.$$
By contrast, the perturbative first-order distorted-wave (second-order $T$-matrix) approximation used in Kinney et al. (2026) expands $\sin(\Delta\delta_\ell) \approx \Delta\delta_\ell^{\text{1st}}(\varepsilon) = -\pi\langle P_{\varepsilon\ell} | \Delta V | P_{\varepsilon\ell}\rangle \simeq -\frac{(\Gamma_{\text{tun}}/2)\Delta\varepsilon_r}{x^2 + (\Gamma_{\text{tun}}/2)^2}$, whose integrated square is
$$I_{\text{el}}^{\text{1st-DW}} = \int_{-\infty}^{\infty} \left[\Delta\delta_\ell^{\text{1st}}(\varepsilon)\right]^2 dx = \frac{\pi\,(\Delta\varepsilon_r)^2}{\Gamma_{\text{tun}}}.$$
Taking the exact ratio proves that **perturbative DW overestimates the unitary elastic resonance broadening by**:
$$\frac{I_{\text{el}}^{\text{1st-DW}}}{I_{\text{el}}^{\text{unitary}}} = 1 + \left(\frac{\Delta\varepsilon_r}{\Gamma_{\text{tun}}}\right)^2.$$
As $\rho \to \rho_{\text{PI}}^+$ ($\Gamma_{\text{tun}} \to 0$ at fixed nonzero $\Delta\varepsilon_r$), the perturbative DW integral **diverges unphysically as $1/\Gamma_{\text{tun}}$** (violating unitarity $|\Delta\delta^{\text{1st}}|^2 \gg 1$), whereas the true unitary elastic integral **vanishes smoothly** as $I_{\text{el}}^{\text{unitary}} \to \pi\Gamma_{\text{tun}} \to 0$, ensuring that no elastic discontinuity exists at $\rho_{\text{PI}}$.

#### 3.2 Exact $LS$-Resolved $2\times 2$ $K$-Matrix Unitarization of Inelastic Resonances
For an inelastic transition $2s + \varepsilon_0 L \leftrightarrow 2p + \varepsilon_1 d$ across the $3d$ pressure-ionization threshold (in B III, $L \in \{1, 3\}$ giving natural-parity terms $^1P^o, ^3P^o, ^1F^o, ^3F^o$, total statistical weight $\sum (2S+1)(2L+1) = 40$), the two-channel coupling matrix element in $LS$ coupling is
$$V_{21}^{LS}(\varepsilon_1) = D_L(\varepsilon_1) + (-1)^S E_L(\varepsilon_1),$$
with direct ($\lambda = 1$) and exchange ($\lambda' = 2$) multipole amplitudes
$$D_L = (-1)^{2L+1}\begin{Bmatrix}0 & L & L \\ 2 & 1 & 1\end{Bmatrix}\langle 0 \| C^{(1)} \| 1 \rangle \langle L \| C^{(1)} \| 2 \rangle \mathcal{R}^{(1)}(2s2p, \varepsilon_0 L\,\varepsilon_1 d),$$
$$E_L = (-1)^{2L+2}\begin{Bmatrix}0 & L & L \\ 1 & 2 & 2\end{Bmatrix}\langle 0 \| C^{(2)} \| 2 \rangle \langle L \| C^{(2)} \| 1 \rangle \mathcal{R}^{(2)}(2s\,\varepsilon_1 d, \varepsilon_0 L\,2p),$$
satisfying the exact identity $\sum_{S=0,1}(2S+1)(2L+1)|V_{21}^{LS}|^2 = \Sigma(2s,\varepsilon_0 L; 2p, \varepsilon_1 d)$. Near the $3d$ shape resonance, $V_{21}^{LS}(\varepsilon_1)$ inherits the Lorentzian enhancement of $P_{\varepsilon_1 d}(r)$:
$$|V_{21}^{LS}(\varepsilon_1)|^2 = \frac{1}{2\pi}\frac{\Gamma_{\text{tun}}\,\Gamma_{\text{AI}}^{LS}/(2\pi)}{(\varepsilon_1 - \varepsilon_r)^2 + (\Gamma_{\text{tun}}/2)^2}, \qquad \Gamma_{\text{AI}}^{LS} = 2\pi \left|V_{21,\text{res}}^{LS}\right|^2,$$
where $\Gamma_{\text{AI}}^{LS}$ is the $LS$-coupled autoionization width of the doubly excited state $(2p\,3d)^{2S+1}L^o$ (continuous across $\varepsilon_{3d} = 0$). In the unitary two-channel reaction-matrix ($K$-matrix) formalism $S^{LS} = (I + iK^{LS})(I - iK^{LS})^{-1}$ with $K_{21}^{LS} = -\pi V_{21}^{LS}$:
$$|S_{21}^{LS}(\varepsilon_1)|^2 = \frac{4\pi^2 |V_{21}^{LS}(\varepsilon_1)|^2}{\left[1 + \pi^2 |V_{21}^{LS}(\varepsilon_1)|^2\right]^2} = \frac{\Gamma_{\text{tun}}\,\Gamma_{\text{AI}}^{LS}}{(\varepsilon_1 - \varepsilon_r)^2 + \frac{1}{4}\left(\Gamma_{\text{tun}} + \Gamma_{\text{AI}}^{LS}\right)^2} \le 1.$$
By contrast, 1st-order DW uses $|S_{21}^{LS,\text{1st}}(\varepsilon_1)|^2 = 4\pi^2 |V_{21}^{LS}(\varepsilon_1)|^2$, which peaks at $4\Gamma_{\text{AI}}^{LS}/\Gamma_{\text{tun}}$ and **violates the unitarity bound $|S_{21}^{LS}|^2 \le 1$ whenever $\Gamma_{\text{tun}} < 4\Gamma_{\text{AI}}^{LS}$**! Integrating over the resonance reveals a profound physical distinction:
- **True tunneling excitation probability (electron escapes to infinity leaving an excited $2p$ ion):**
  $$\int |S_{21}^{LS}(\varepsilon_1)|^2\,d\varepsilon_1 = 2\pi \frac{\Gamma_{\text{tun}}\,\Gamma_{\text{AI}}^{LS}}{\Gamma_{\text{tun}} + \Gamma_{\text{AI}}^{LS}} = 2\pi\,\Gamma_{\text{AI}}^{LS}\,B_{\text{tun}}^{LS}, \qquad B_{\text{tun}}^{LS} = \frac{\Gamma_{\text{tun}}}{\Gamma_{\text{tun}} + \Gamma_{\text{AI}}^{LS}}.$$
- **Resonant elastic recapture (Feshbach autoionization back to $2s + e^-$):**
  $$\int |1 - S_{11}^{LS}(\varepsilon_1)|^2\,d\varepsilon_1 = 2\pi \frac{(\Gamma_{\text{AI}}^{LS})^2}{\Gamma_{\text{tun}} + \Gamma_{\text{AI}}^{LS}} = 2\pi\,\Gamma_{\text{AI}}^{LS}\,(1 - B_{\text{tun}}^{LS}).$$
- **Total optical-theorem line-broadening contribution (sum of both):**
  $$\int \left(|S_{21}^{LS}|^2 + |1 - S_{11}^{LS}|^2\right)d\varepsilon_1 = 2\int \left(1 - \mathrm{Re}\,S_{11}^{LS}\right)d\varepsilon_1 = 2\pi\,\Gamma_{\text{AI}}^{LS} = \text{independent of }\Gamma_{\text{tun}}!$$
Thus: (i) **total line broadening** (via the optical theorem) is rigorously continuous across $\rho_{\text{PI}}$ once below-threshold dielectronic capture ($2\pi\Gamma_{\text{AI}}^{LS}$) is included, and (ii) the **physical crossover** from Feshbach dielectronic capture ($\tau_{\text{AI}} < \tau_{\text{tun}}$) to true open-channel collisional excitation ($\tau_{\text{tun}} < \tau_{\text{AI}}$) does NOT occur at $\rho_{\text{PI}}$, but smoothly around the higher density $\rho_*$ where $\Gamma_{\text{tun}}(\rho_*) = \Gamma_{\text{AI}}$ ($B_{\text{tun}} = 1/2$).

#### 3.3 Degenerate Three-Body Recombination & Wigner Threshold Suppression in Solid-Density Al
For a bound shell $a = 2p$ with statistical weight $g_{2p} = 6$ and ionization energy $I_{2p} = -\varepsilon_{2p}$, the degenerate 3BR rate per $2p$ vacancy ($\tau_{\text{3BR}}^{-1} = \Gamma_{\text{3BR}}$) in our unified AA spectral collision operator (accounting for $\frac{1}{2}$ identical-electron symmetry over both recombining continuum electrons $\varepsilon_1, \varepsilon_2 > 0$, with $\varepsilon_0 = \varepsilon_1 + \varepsilon_2 + I_{2p}$) is
$$\Gamma_{\text{3BR}} = \frac{\pi}{g_{2p}}\int_0^\infty d\varepsilon_1 \int_0^\infty d\varepsilon_2\,f(\varepsilon_1)f(\varepsilon_2)[1 - f(\varepsilon_0)] \sum_{\ell_0,\ell_1,\ell_2} \Sigma(2p, \varepsilon_0 \ell_0; \varepsilon_1 \ell_1, \varepsilon_2 \ell_2),$$
and the corresponding per-electron collisional ionization rate $\Gamma_{\text{CI}}$ obeys exact Fermi-Dirac detailed balance $[1 - f(\varepsilon_{2p})]\,\Gamma_{\text{3BR}} = f(\varepsilon_{2p})\,\Gamma_{\text{CI}}$.
The physical mechanism controlling $\Gamma_{\text{3BR}}$ in solid-density WDM ($T \le 13\text{ eV}$) is the threshold behavior of the two low-energy recombining continuum orbitals $P_{\varepsilon_1\ell_1}(r), P_{\varepsilon_2\ell_2}(r)$ inside the $2p$ core radius ($r \lesssim 1\,a_0$):
- In an **unscreened isolated-ion Coulomb potential** ($V(r) \sim -Z_{\text{ion}}/r$), the Sommerfeld focusing factor gives $|P_{\varepsilon\ell}^{\text{Coul}}(r \ll 1)|^2 \to \text{const} > 0$ as $\varepsilon \to 0^+$ (specifically $P_{\varepsilon 0}^{\text{Coul}}(r) \simeq \sqrt{4 Z_{\text{ion}}}\,r$ at $k \to 0$, independent of $k$).
- In a **self-consistent screened AA potential** ($V_{\text{AA}}(r) = 0$ for $r \ge R_{\text{WS}}$), there is no long-range Coulomb tail; non-resonant continuum orbitals obey the short-range **Wigner threshold law** $|P_{\varepsilon\ell}^{\text{AA}}(r \ll 1)|^2 \propto k^{2\ell+1} \propto \varepsilon^{\ell+1/2} \to 0$ as $\varepsilon \to 0^+$. Because 3BR involves the **product of two** low-energy orbitals ($|P_{\varepsilon_1\ell_1} P_{\varepsilon_2\ell_2}|^2$), removing unscreened Coulomb focusing produces a dramatic quadratic suppression of low-energy recombination, lengthening $\tau_{\text{3BR}}$ by an order of magnitude at low $T$ where the Fermi sea is concentrated near $\varepsilon \lesssim \varepsilon_F \approx 8.6\text{ eV}$.
- Simultaneously, because the energy transfer in $2p$ recombination satisfies $\omega = \varepsilon_{1,2} + I_{2p} \ge I_{2p} \approx 55.5\text{--}57.3\text{ eV} \gg \hbar\omega_{pe} \approx 13.0\text{--}14.2\text{ eV}$, the dynamic electron dielectric satisfies $\mathrm{Re}\,\epsilon_e^{\text{RPA}}(q, \omega) \approx 1 - \omega_{pe}^2/\omega^2 < 1$, giving a mild **anti-screening enhancement** ($+4\%$ to $+8\%$) rather than the artificial static Thomas-Fermi suppression ($-24\%$ to $-40\%$).

### 4. Hybrid Bound-Plus-Contour INFERNO Algorithm

A subtle numerical pitfall in standard contour-integration INFERNO solvers is that a single rectangular contour spanning deep core states (e.g., Si $1s$ at $-67\text{ Ha}$) at low imaginary height $\gamma \sim 2\text{ Ha}$ suffers $O(0.5\text{ electron})$ quadrature errors on the core poles unless hundreds of contour points are used. We eliminate this error to $< 3\times 10^{-9}$ electrons by choosing an energy cut $E_{\text{cut}} < 0$ cleanly inside the deep core-valence gap (verified at runtime to be $> 0.25\text{ Ha}$ from every bound eigenvalue) and invoking Cauchy's residue theorem:
$$n(r) = n_0(\mu, T) + \sum_{\varepsilon_{n\ell} < E_{\text{cut}}} \frac{2(2\ell+1)}{4\pi r^2}\,f(\varepsilon_{n\ell})\,P_{n\ell}(r)^2 + \frac{1}{\pi}\mathrm{Im}\int_{\mathcal{C}_{[E_{\text{cut}}, E_{\max}]}} f(z)\,\Delta\mathcal{G}(r; z)\,dz - 2T\sum_{m=1}^{N_{\text{mat}}} \mathrm{Re}\,\Delta\mathcal{G}(r; z_m)\,\mathbf{1}_{E_{\text{cut}} < \mu < E_{\max}},$$
where $\Delta\mathcal{G}(r; z) = \sum_{\ell=0}^{\ell_{\max}} \frac{2(2\ell+1)}{4\pi r^2}[G_\ell(r,r;z) - G_\ell^{(0)}(r,r;z)]$ and $z_m = \mu + i(2m-1)\pi T$ are the enclosed Matsubara poles. Deep core poles are summed analytically via Lommel-normalized bound eigenstates while shallow bound states, threshold crossings, and continuum resonances are integrated smoothly on the compact contour $\mathcal{C}_{[E_{\text{cut}}, E_{\max}]}$ using a vectorized log-scaled Numerov Green's function batched across all $(\ell, z)$.

## Verification

All analytical identities, DFT average-atom benchmarks, continuity and unitarity proofs, dynamic RPA calculations, solid-density Al 3BR lifetimes, and numerical convergence checks are implemented in the standalone verification script [`verify.py`](file:///workspace/submission/PC-000775/verify.py) (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; runtime `214.9 s`; exit code `0`; zero warnings).

### Summary Tables of Verified Quantitative Results

#### Table 1: Mathematical Identities & Hybrid INFERNO Cauchy Invariance (Check 0)
| Identity / Numerical Check | Relative / Absolute Error | Status |
|---|---|---|
| Racah $3j$/$6j$ exchange-interference vs. brute-force $m$-sum | $7.11 \times 10^{-15}$ | PASS |
| $O(N)$ overflow-free Yukawa recurrence vs. $O(N^2)$ integral | $1.14 \times 10^{-16}$ | PASS |
| Milne Coulomb asymptotic normalization vs. exact Sommerfeld $s$-wave | $1.76 \times 10^{-5}$ ($A_{\text{std}} = 1.2\times 10^{-5}$) | PASS |
| Shifted Breit-Wigner integral identity $\int \sin^2(\delta_2-\delta_1)\,d\varepsilon$ | $7.03 \times 10^{-10}$ | PASS |
| Hybrid INFERNO Cauchy invariance ($E_{\text{cut}} = -2.0$ vs. $-3.0\text{ Ha}$) | $2.86 \times 10^{-9}$ (quad err $2.75\times 10^{-9}$) | PASS |

#### Table 2: Benchmark 1 — INFERNO Silicon ($Z=14, T=5\text{ eV}$, Piron arXiv:2311.15418)
Disjoint scattered-electron window $[E_{\text{cut}}, 1.8\text{ Ha}]$ with $E_{\text{cut}} = 0.03\text{ Ha}$ ($0.82\text{ eV}$), exact Fermi-Dirac detailed balance `DB` verified to $\le 5.2\times 10^{-16}$:

| Transition & Regime | $\rho$ (g/cm$^3$) | State Status | $K_{\text{CE}}$ or $K_{\text{DC}}$ | $K_{\text{CI}}$ or $K_{\text{CE}}^{(d)}$ | Unified Sum | DB Error |
|---|---|---|---|---|---|---|
| **1A: $3p \to 3d$ ($\ell=2$)** | 0.0750 | bound $-0.1926\text{ eV}$ ($f_{\text{in}}=0.979$) | 3.4825 | 0.0494 | 3.5319 | $1.8\times 10^{-16}$ |
| | 0.0785 | bound $-0.0669\text{ eV}$ ($f_{\text{in}}=0.968$) | 3.5096 | 0.0744 | 3.5841 | $5.2\times 10^{-16}$ |
| | 0.0800 | bound $-0.0156\text{ eV}$ ($f_{\text{in}}=0.961$) | 3.5119 | 0.0943 | 3.6062 | $0.0\times 10^{0}$ |
| | 0.0815 | RES $+0.0340\text{ eV}$, $\Gamma=0.00011\text{ eV}$ | 0.0000 | 3.6648 | 3.6648 | $1.6\times 10^{-16}$ |
| | 0.0840 | RES $+0.1130\text{ eV}$, $\Gamma=0.00202\text{ eV}$ | 0.0000 | 3.6887 | 3.6887 | $1.6\times 10^{-16}$ |
| **1B: $3p \to 4s$ ($\ell=0$)** | 0.1200 | bound $-0.0953\text{ eV}$ ($f_{\text{in}}=0.531$) | 0.2714 | 0.1351 | 0.4065 | $0.0\times 10^{0}$ |
| | 0.1350 | bound $-0.0191\text{ eV}$ ($f_{\text{in}}=0.274$) | 0.1507 | 0.2290 | 0.3797 | $3.7\times 10^{-16}$ |
| | 0.1400 | bound $-0.0067\text{ eV}$ ($f_{\text{in}}=0.170$) | 0.0998 | 0.2831 | 0.3829 | $3.6\times 10^{-16}$ |
| | 0.1460 | bound $-0.0002\text{ eV}$ ($f_{\text{in}}=0.033$) | 0.0203 | 0.3535 | 0.3737 | $2.4\times 10^{-16}$ |
| | 0.1500 | VIRTUAL $a_s = -120.1\,a_0$ | 0.0000 | 0.3591 | 0.3591 | $1.2\times 10^{-16}$ |
| | 0.1650 | VIRTUAL $a_s = -15.0\,a_0$ | 0.0000 | 0.3170 | 0.3170 | $1.2\times 10^{-16}$ |
| **1C: $2p \to 3s$ (across $3d$)** | 0.0785 | $3d$ bound $-0.0669\text{ eV}$ | $5.5657\times 10^{-2}$ | $4.2495\times 10^{-3}$ | $5.9907\times 10^{-2}$ | $B_{\text{tun}}=0.000$ |
| | 0.0800 | $3d$ bound $-0.0156\text{ eV}$ | $5.3916\times 10^{-2}$ | $4.6073\times 10^{-3}$ | $5.8523\times 10^{-2}$ | $B_{\text{tun}}=0.000$ |
| | 0.0815 | $3d$ RES $+0.0340\text{ eV}$, $\Gamma_t=0.00011\text{ eV}$ | $0.0000$ | $5.8012\times 10^{-2}$ | $5.8012\times 10^{-2}$ | $B_{\text{tun}}=0.062$ |
| | 0.0840 | $3d$ RES $+0.1130\text{ eV}$, $\Gamma_t=0.00202\text{ eV}$ | $0.0000$ | $5.5382\times 10^{-2}$ | $5.5382\times 10^{-2}$ | $B_{\text{tun}}=0.560$ |

Key Si threshold diagnostics: Levinson background-free $\delta_2(0^+)$ drop $= -0.9963\pi$; $3d$ resonance phase rise $= +0.9556\pi$; at $\rho = 0.100\text{ g/cm}^3$ the $3d$ resonance sits at $E_r = 0.548\text{ eV}$, $\Gamma = 0.0786\text{ eV}$ (cf. Piron Fig. 23b $\sim 0.7\text{ eV}$ in relativistic Dirac-Slater INFERNO). IPD-truncated $3p \to 3d$ suffers a **$-97.4\%$** drop vs. **$1.63\%$** unified change; Si $2p \to 3s$ ($K_{\text{DC}} + K_{\text{CE}}^{(d)}$) changes by **$0.87\%$**; $\ell = 0$ Si $3p \to 4s$ $K_{\text{CI}}^{(s)}$ is individually continuous to **$1.58\%$**.

#### Table 3: Benchmark 2 — Frozen-Core B III ($T=10\text{ eV}$, Kinney et al. arXiv:2602.22064)
- **Bound-state calibration (2A):** $1s$ shifts from $-226.47\text{ eV}$ ($\rho = 10^{-4}\text{ g/cm}^3$) to $-190.26\text{ eV}$ ($\rho = 0.40\text{ g/cm}^3$), matching arXiv:2602.22064 ($-227$ to $-191\text{ eV}$). Strict frozen-core ($f_{n\ge 2}=0, f(\varepsilon>0)=f_{\text{FD}}$) suffers an unphysical potential jump across $\rho_{\text{PI}}(3d)$ ($\rho = 0.047 \to 0.050$: $\Delta\mu = -0.42\text{ eV}$, $\Delta\varepsilon_{2p} = +0.878\text{ eV}$), eliminated by our spectator-continuous model ($f_{2s}=f_{2p}=0$, continuous $f_{\text{FD}}$ for $n\ge 3$: $\Delta\mu = +0.66\text{ eV}$, $\Delta\varepsilon_{2p} = +0.323\text{ eV}$).
- **Elastic unitarity breakdown (2B):**

| $\rho$ (g/cm$^3$) | $E_r$ (eV) | $\Gamma_{\text{tun}}$ (eV) | $\Delta\varepsilon_r$ (eV) | $\max(\Delta\delta^{\text{1st}})^2$ | Numerical $I_{\text{1st}}/I_{\text{ex}}$ | Analytic $1+(\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ |
|---|---|---|---|---|---|---|
| 0.0455 | 0.0544 | 0.00037 | $+0.01885$ | $1.02 \times 10^4$ | $2376.40\times$ | $2552.88\times$ |
| 0.0490 | 0.2767 | 0.01807 | $+0.01683$ | $3.56 \times 10^0$ | $1.88\times$ | $1.87\times$ |
| 0.0580 | 0.7658 | 0.17359 | $+0.01387$ | $3.02 \times 10^{-2}$ | $1.01\times$ | $1.01\times$ |

- **Inelastic DC $\leftrightarrow$ CE continuity & $LS$ $K$-matrix (2C):** At $\rho = 0.0445\text{ g/cm}^3$, $LS$-resolved autoionization widths are $\Gamma_{\text{AI}}(^1P^o)=0.1662\text{ eV}$, $^3P^o=0.1292\text{ eV}$, $^1F^o=0.9976\text{ eV}$, $^3F^o=0.5784\text{ eV}$ (LS sum error $< 10^{-13}$). Continuum-only $w_{\text{CE}}^{(d)}$ jumps **$7.28\times$** across $\rho_{\text{PI}}(3d) \approx 0.0448\text{ g/cm}^3$ ($0.00960 \to 0.06991\text{ eV}$), whereas unified $w_{\text{DC}} + w_{\text{CE}}^{(d)}$ changes by only **$0.93\%$** ($0.06927 \to 0.06991\text{ eV}$). The Feshbach-to-shape tunneling branching rises smoothly from $B_{\text{tun}} = 0.000$ ($\rho=0.0450$) $\to 0.021$ ($0.0480$) $\to 0.136$ ($0.0530$) $\to 0.388$ ($0.0620$) $\to 0.511$ ($0.0680$), confirming $\rho_* \approx 0.067\text{ g/cm}^3$.
- **Dynamic electron RPA vs. static screening (2D):**

| $\rho$ (g/cm$^3$) | $\Delta E_{2p,2s}$ (eV) | $\hbar\omega_{pe}$ (eV) | Dynamic RPA / Bare | Static TF / Bare | Static Total-Debye / Bare |
|---|---|---|---|---|---|
| 0.001 | 5.02 | 0.48 | 0.999 | 0.983 | 0.932 |
| 0.010 | 5.17 | 1.52 | 0.983 | 0.889 | 0.648 |
| 0.045 | 5.30 | 3.22 | 0.918 | 0.699 | 0.344 |
| 0.100 | 5.38 | 4.80 | 0.757 | 0.564 | 0.211 |
| 0.200 | 5.47 | 6.79 | 0.509 | 0.399 | 0.110 |
| 0.400 | 5.57 | 9.60 | 0.272 | 0.209 | 0.042 |

#### Table 4: Benchmark 3 — Solid-Density Aluminum ($\rho = 2.7\text{ g/cm}^3$, Ansia et al. arXiv:2607.00875)
| $T_e$ (eV) | $\mu$ (eV) | $I_{2p}$ (eV) | $\hbar\omega_{pe}$ (eV) | $\tau_{\text{Coul}(Z4)+\text{IPD}}$ (fs) | $\tau_{\text{Coul}(Z3)+\text{IPD}}$ (fs) | $\tau_{\text{AA bare}}$ (fs) | $\tau_{\text{AA+DynRPA}}$ (fs) | Supp. vs. $Z4$ | RPA/Bare | TF/Bare | DB Error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.0 | $+8.59$ | 55.63 | 12.99 | 5.14 | 5.52 | 49.12 | 45.54 | $8.86\times$ | 1.079 | 0.603 | $1.5\times 10^{-15}$ |
| 5.0 | $+6.48$ | 55.47 | 13.29 | 6.76 | 7.08 | 46.55 | 43.75 | $6.47\times$ | 1.064 | 0.656 | $1.5\times 10^{-15}$ |
| 10.0 | $-0.65$ | 55.53 | 13.83 | 10.02 | 10.10 | 45.44 | 43.45 | $4.34\times$ | 1.046 | 0.726 | $3.9\times 10^{-16}$ |
| 13.0 | $-6.15$ | 57.25 | 14.24 | 11.91 | 11.84 | 43.77 | 42.16 | $3.54\times$ | 1.038 | 0.756 | $9.6\times 10^{-16}$ |

#### Table 5: Numerical Convergence Audit (Check 4)
- **Si radial grid ($N_r = 280$ vs. $420$ at $\rho = 0.0800\text{ g/cm}^3$):** $\varepsilon_{3d} = -0.015621$ vs. $-0.015578\text{ eV}$ (diff $= 4.27\times 10^{-5}\text{ eV}$).
- **B III dynamic RPA ($N_q = 160, R_{\text{ext}} = 80\,a_0$ vs. $N_q = 220, R_{\text{ext}} = 110\,a_0$ at $\rho = 0.40\text{ g/cm}^3$):** $0.2715$ vs. $0.2712$ (rel diff $= 0.10\%$).
- **Al $2p$ 3BR at $T = 5\text{ eV}$ ($(\ell_{\max,e}, \ell_{\max,0}, N_E) = (4, 7, 12)$ vs. $(5, 8, 14)$):** $\tau_{\text{AA+DynRPA}} = 43.75 \to 43.75\text{ fs}$ ($0.00\%$), $\tau_{\text{Coul}(Z4)} = 6.76 \to 6.60\text{ fs}$ ($2.53\%$).

### Verbatim Output of `verify.py`

```text
==============================================================================
CHECK 0: Mathematical Identities & Hybrid Contour Cauchy Invariance
==============================================================================
  Racah 3j/6j exchange-interference max err : 7.11e-15  [PASS]
  O(N) Yukawa recurrence rel err            : 1.14e-16  [PASS]
  Milne Coulomb Sommerfeld norm rel err     : 1.76e-05 (A_std=1.2e-05) [PASS]
  Shifted Breit-Wigner integral identity err: 7.03e-10  [PASS]
  Hybrid INFERNO Cauchy invariance (E_cut)  : 2.86e-09 (quad err=2.75e-09) [PASS]

==============================================================================
BENCHMARK 1 (Piron arXiv:2311.15418): INFERNO Silicon (Z=14, T=5 eV)
==============================================================================

--- 1A: Si 3p -> 3d (CE) <-> 3p -> eps d (CI) [l=2 shape resonance] ---
  rho=0.0750 | 3d: bound E=-0.1926 eV (fin=0.979)     | K_CE=3.4825 | K_CI(d)=0.0494 | SUM=3.5319 | DB=1.8e-16
  rho=0.0785 | 3d: bound E=-0.0669 eV (fin=0.968)     | K_CE=3.5096 | K_CI(d)=0.0744 | SUM=3.5841 | DB=5.2e-16
  rho=0.0800 | 3d: bound E=-0.0156 eV (fin=0.961)     | K_CE=3.5119 | K_CI(d)=0.0943 | SUM=3.6062 | DB=0.0e+00
  rho=0.0815 | 3d: RES E=+0.0340, G=0.00011 eV        | K_CE=0.0000 | K_CI(d)=3.6648 | SUM=3.6648 | DB=1.6e-16
  rho=0.0840 | 3d: RES E=+0.1130, G=0.00202 eV        | K_CE=0.0000 | K_CI(d)=3.6887 | SUM=3.6887 | DB=1.6e-16
  --> Levinson delta_2(0+) drop (bg-free): -0.9963*pi | 3d resonance phase rise: +0.9556*pi | rho=0.100 3d RES E_r=0.548 eV, G=0.0786 eV
  --> IPD-truncated discontinuity: -97.4% drop | Unified (CE+CI) jump across threshold: 1.63% [PASS]

--- 1B: Si 3p -> 4s (CE) <-> 3p -> eps s (CI) [l=0 anti-bound/virtual dichotomy] ---
  rho=0.1200 | 4s: bound E=-0.0953 eV (fin=0.531)     | K_CE=0.2714 | K_CI(s)=0.1351 | SUM=0.4065 | DB=0.0e+00
  rho=0.1350 | 4s: bound E=-0.0191 eV (fin=0.274)     | K_CE=0.1507 | K_CI(s)=0.2290 | SUM=0.3797 | DB=3.7e-16
  rho=0.1400 | 4s: bound E=-0.0067 eV (fin=0.170)     | K_CE=0.0998 | K_CI(s)=0.2831 | SUM=0.3829 | DB=3.6e-16
  rho=0.1460 | 4s: bound E=-0.0002 eV (fin=0.033)     | K_CE=0.0203 | K_CI(s)=0.3535 | SUM=0.3737 | DB=2.4e-16
  rho=0.1500 | 4s: VIRTUAL a_s= -120.1 a0             | K_CE=0.0000 | K_CI(s)=0.3591 | SUM=0.3591 | DB=1.2e-16
  rho=0.1650 | 4s: VIRTUAL a_s=  -15.0 a0             | K_CE=0.0000 | K_CI(s)=0.3170 | SUM=0.3170 | DB=1.2e-16
  --> l=0 K_CE vanishes smoothly (0.2714 -> 0.0203 -> 0), K_CI(s) individually continuous (1.58%) [PASS]

--- 1C: Si 2p -> 3s across 3d pressure ionization (Piron Fig. 23b DC <-> CE) ---
  rho=0.0785 | 3d bound E=-0.0669 eV              | DC=5.5657e-02 | CE(d)=4.2495e-03 | SUM=5.9907e-02 | G_AI=0.00153 eV, B_tun=0.000
  rho=0.0800 | 3d bound E=-0.0156 eV              | DC=5.3916e-02 | CE(d)=4.6073e-03 | SUM=5.8523e-02 | G_AI=0.00150 eV, B_tun=0.000
  rho=0.0815 | 3d RES E=+0.0340, Gt=0.00011 eV    | DC=0.0000e+00 | CE(d)=5.8012e-02 | SUM=5.8012e-02 | G_AI~0.00163 eV, B_tun=0.062
  rho=0.0840 | 3d RES E=+0.1130, Gt=0.00202 eV    | DC=0.0000e+00 | CE(d)=5.5382e-02 | SUM=5.5382e-02 | G_AI~0.00159 eV, B_tun=0.560
  --> Si 2p->3s (DC + CE_d) jump across 3d threshold: 0.87% [PASS]

==============================================================================
BENCHMARK 2 (Kinney et al. arXiv:2602.22064): Frozen-Core B III (T=10 eV)
==============================================================================

--- 2A: B III 1s binding energy: -226.47 eV (1e-4 g/cc) to -190.26 eV (0.4 g/cc) [2602.22064: -227 to -191 eV, PASS] ---
  Strict frozen-core (f_n>=2=0) across 3d PI (0.047->0.050): dmu=-0.42 eV (unphysical backward jump!), dE_2p=+0.878 eV
  Spectator-continuous (f_2s,2p=0) across 3d PI (0.044->0.047): dmu=+0.66 eV (smooth), dE_2p=+0.323 eV [PASS]

--- 2B: Elastic Resonance Unitarity Breakdown: 1st-DW vs Exact Unitary Baranger ---
  rho=0.0455 (3d): E_r=0.0544, G_tun=0.00037, dE_r=+0.01885 eV | max(d1st^2)=1.02e+04 | I_1st/I_ex=2376.40x (analytic=2552.88x)
  rho=0.0490 (3d): E_r=0.2767, G_tun=0.01807, dE_r=+0.01683 eV | max(d1st^2)=3.56e+00 | I_1st/I_ex=1.88x (analytic=1.87x)
  rho=0.0580 (3d): E_r=0.7658, G_tun=0.17359, dE_r=+0.01387 eV | max(d1st^2)=3.02e-02 | I_1st/I_ex=1.01x (analytic=1.01x)

--- 2C: B III 2s<->2p across 3d Threshold: DC<->CE Continuity & Exact LS K-Matrix ---
  rho=0.0400 | 3d bound E=-0.3598 eV              | w_DC=0.06128 | w_CE(d)=0.00695 | SUM=0.06823 eV | G_AI(nat)=0.5731 eV, B_tun=0.000
  [LS Exact Autoionization Widths at rho=0.0445: 1P^o=0.1662, 3P^o=0.1292, 1F^o=0.9976, 3F^o=0.5784 eV; LS sum err < 1e-13, PASS]
  rho=0.0445 | 3d bound E=-0.0147 eV              | w_DC=0.05967 | w_CE(d)=0.00960 | SUM=0.06927 eV | G_AI(nat)=0.5198 eV, B_tun=0.000
  rho=0.0450 | 3d RES E=+0.0203, Gt=0.00003 eV    | w_DC=0.00000 | w_CE(d)=0.06991 | SUM=0.06991 eV | G_AI(nat)=0.5109 eV, B_tun=0.000
  rho=0.0460 | 3d RES E=+0.0879, Gt=0.00120 eV    | w_DC=0.00000 | w_CE(d)=0.06977 | SUM=0.06977 eV | G_AI(nat)=0.4951 eV, B_tun=0.002
  rho=0.0480 | 3d RES E=+0.2157, Gt=0.01016 eV    | w_DC=0.00000 | w_CE(d)=0.07026 | SUM=0.07026 eV | G_AI(nat)=0.4729 eV, B_tun=0.021
  rho=0.0530 | 3d RES E=+0.5052, Gt=0.07029 eV    | w_DC=0.00000 | w_CE(d)=0.07073 | SUM=0.07073 eV | G_AI(nat)=0.4474 eV, B_tun=0.136
  rho=0.0620 | 3d RES E=+0.9591, Gt=0.27981 eV    | w_DC=0.00000 | w_CE(d)=0.07097 | SUM=0.07097 eV | G_AI(nat)=0.4414 eV, B_tun=0.388
  rho=0.0680 | 3d RES E=+1.2323, Gt=0.46982 eV    | w_DC=0.00000 | w_CE(d)=0.07023 | SUM=0.07023 eV | G_AI(nat)=0.4500 eV, B_tun=0.511
  --> Continuum-only w_CE(d) jumps 7.28x | Unified (w_DC+w_CE) jump: 0.93% [PASS]

--- 2D: B III 2s->2p Dynamic RPA vs Static TF vs Static Total-Debye (Nq=160, R_ext=80 a0) ---
  rho=0.001 (dE=5.02, w_pe=0.48 eV): RPA/Bare=0.999 | StatTF/Bare=0.983 | StatTotDeb/Bare=0.932
  rho=0.010 (dE=5.17, w_pe=1.52 eV): RPA/Bare=0.983 | StatTF/Bare=0.889 | StatTotDeb/Bare=0.648
  rho=0.045 (dE=5.30, w_pe=3.22 eV): RPA/Bare=0.918 | StatTF/Bare=0.699 | StatTotDeb/Bare=0.344
  rho=0.100 (dE=5.38, w_pe=4.80 eV): RPA/Bare=0.757 | StatTF/Bare=0.564 | StatTotDeb/Bare=0.211
  rho=0.200 (dE=5.47, w_pe=6.79 eV): RPA/Bare=0.509 | StatTF/Bare=0.399 | StatTotDeb/Bare=0.110
  rho=0.400 (dE=5.57, w_pe=9.60 eV): RPA/Bare=0.272 | StatTF/Bare=0.209 | StatTotDeb/Bare=0.042

==============================================================================
BENCHMARK 3 (Ansia et al. arXiv:2607.00875): Solid-Density Al 2p CI & 3BR
==============================================================================
  T= 2.0 eV (mu= +8.59, I2p=55.63, w_pe=12.99 eV, DB=1.5e-15):
    Coul(Z4)+IPD: tau= 5.14 fs | Coul(Z3)+IPD: tau= 5.52 fs
    AA bare     : tau=49.12 fs | AA+DynRPA: tau=45.54 fs (supp vs Z4=8.86x, RPA/bare=1.079)
    AA+StatTF   : tau=81.46 fs (TF/bare=0.603)
  T= 5.0 eV (mu= +6.48, I2p=55.47, w_pe=13.29 eV, DB=1.5e-15):
    Coul(Z4)+IPD: tau= 6.76 fs | Coul(Z3)+IPD: tau= 7.08 fs
    AA bare     : tau=46.55 fs | AA+DynRPA: tau=43.75 fs (supp vs Z4=6.47x, RPA/bare=1.064)
    AA+StatTF   : tau=70.95 fs (TF/bare=0.656)
  T=10.0 eV (mu= -0.65, I2p=55.53, w_pe=13.83 eV, DB=3.9e-16):
    Coul(Z4)+IPD: tau=10.02 fs | Coul(Z3)+IPD: tau=10.10 fs
    AA bare     : tau=45.44 fs | AA+DynRPA: tau=43.45 fs (supp vs Z4=4.34x, RPA/bare=1.046)
    AA+StatTF   : tau=62.56 fs (TF/bare=0.726)
  T=13.0 eV (mu= -6.15, I2p=57.25, w_pe=14.24 eV, DB=9.6e-16):
    Coul(Z4)+IPD: tau=11.91 fs | Coul(Z3)+IPD: tau=11.84 fs
    AA bare     : tau=43.77 fs | AA+DynRPA: tau=42.16 fs (supp vs Z4=3.54x, RPA/bare=1.038)
    AA+StatTF   : tau=57.88 fs (TF/bare=0.756)

==============================================================================
CHECK 4: Numerical Convergence Audit (Radial Grid, Partial Waves, RPA q/R)
==============================================================================
  Si radial grid (N_r=280 vs 420) E_3d     : -0.015621 vs -0.015578 eV (diff=4.27e-05 eV) [PASS]
  B III RPA (160/80 vs 220/110) at 0.4 g/cc: 0.2715 vs 0.2712 (rel diff=0.10%) [PASS]
  Al 3BR T=5 eV (lmax=4/7,NE=12 vs 5/8,14) : tau_RPA 43.75->43.75 fs (0.00%), tau_Z4 6.76->6.60 fs (2.53%) [PASS]

==============================================================================
ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in 214.9s
==============================================================================
```

## Sources

All sources listed below were downloaded and read in full (PDF and/or LaTeX source):

### Primary Listed Sources
1. **R. Piron**, *Atomic Models of Dense Plasmas, Applications, and Current Challenges*, [arXiv:2311.15418](https://arxiv.org/abs/2311.15418) (2023); published in *Atoms* **12**(4), 26 (2024) — Sec. V.A (Figs. 12, 17, 18) and Sec. VI (Fig. 23b).
2. **J. P. Kinney, S. B. Hansen, T. A. Gomez, and S. D. Baalrud**, *Effects of Screening and Pressure Ionization on the Electron Broadening of Spectral Lines in Dense Plasmas*, [arXiv:2602.22064](https://arxiv.org/abs/2602.22064) (Feb 2026) — Sec. II–IV (Figs. 1, 2, 5, Conclusion p. 8).
3. **L. Ansia, P. Velarde, M. Fajardo, and G. O. Williams**, *Reexamination of collisional ionization cross sections including double photoionization processes*, [arXiv:2607.00875](https://arxiv.org/abs/2607.00875) (July 2026) — Abstract and Sec. II–III.

### Additional 2021–2026 Literature Opened and Read in Full
4. **R. Piron**, *Average-atom models of dense plasmas*, [arXiv:2411.18357](https://arxiv.org/abs/2411.18357) (Nov 2024) — Ch. 5, Sec. 5.4.
5. **C. E. Starrett and N. R. Shaffer**, *Average Atom Model with Siegert States*, [arXiv:2212.06229](https://arxiv.org/abs/2212.06229) (Dec 2022).
6. **C. Wu, W. H. Xia, Y. Wu, J. Yan, M. Li, J. G. Wang, and X. Gao**, *R-Matrix Theory for Electron-Ion Collisions in Plasmas*, [arXiv:2601.19538](https://arxiv.org/abs/2601.19538) (Jan 2026).
7. **C. Wu et al.**, *Plasma Screening Effects in Stark Broadening: A Fully Relativistic Close-Coupling Approach*, [arXiv:2603.05865](https://arxiv.org/abs/2603.05865) (Mar 2026).
8. **Z. A. Johnson, P. J. Adrian, J. A. Leveillee, and C. E. Starrett**, *Ion stopping from bound and free electrons in plasmas: A channel-mixed RPA approach with average-atom orbitals*, [arXiv:2608.00797](https://arxiv.org/abs/2608.00797) (Aug 2026).
9. **D. Benredjem, J.-C. Pain, A. Calisti, and S. Ferri**, *Plasma density effects on the electron impact ionization*, [arXiv:2309.06898](https://arxiv.org/abs/2309.06898) (Sep 2023).
10. **J.-C. Pain and D. Benredjem**, [arXiv:2102.00318](https://arxiv.org/abs/2102.00318) (Feb 2021).

*(Historical definitions used in the derivation—Liberman 1979 INFERNO, Hedin–Lundqvist 1971 LDA, Baranger 1958 impact formula, Shore 1975 threshold behavior, Fontes–Sampson–Zhang 1993, Peyrusse 1999, and Nagler et al. 2009—are taken as reported inside the downloaded primary sources above.)*

## Comparison with known results

**Earlier Physics Commons submissions:** none (0 earlier issues found for PC-775 / PC-000775).

1. **Compared with Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):**
   Piron heuristically inserted INFERNO/VAAQP continuum orbitals into configuration-averaged DW excitation formulas and qualitatively noted sharp $3d$ and $7d$ resonant peaks in Si $2p \to 3s$ (Fig. 23b), leaving open the theoretical justification, continuity proof, detailed balance, and CI/3BR treatment. Our Theorems 1–2 derive the double-counting-free spectral collision operator from exact Hamiltonian partitioning, prove channel-sum continuity across both $\ell \ge 1$ and $\ell = 0$ crossovers (quantifying the $-97.4\%$ IPD jump vs. $1.63\%$ unified continuity in Si $3p \to 3d$, $0.87\%$ in Si $2p \to 3s$, and smooth $\sqrt{|\varepsilon_b|}$ vanishing in Si $3p \to 4s$), verify Levinson's theorem ($-0.9963\pi$) and exact Fermi-Dirac detailed balance ($\le 5.2\times 10^{-16}$), and extend the framework to degenerate CI and 3BR.

2. **Compared with Kinney et al. (arXiv:2602.22064, Sec. III–IV):**
   Kinney et al. evaluated B III $2p\text{--}2s$ impact widths with 2nd-order (non-unitary) $T$-matrices, no exchange, and bare vs. static-Debye $\hat{V}$, reporting unexplained $20\text{--}30\%$ discontinuous upward sawtooth jumps when $n = 3, 4, 6$ shells pressure-ionize and noting an unresolved inconsistency between wavefunction screening and interaction screening. Our work resolves all three technical gaps: (i) we expose an additional potential-level occupation jump ($\Delta\mu = -0.42\text{ eV}$, $\Delta\varepsilon_{2p} = +0.878\text{ eV}$) in their literal $f_{n\ge 2}=0$ rule and eliminate it via spectator-continuous $f_{\text{FD}}$ for $n\ge 3$; (ii) we prove analytically and numerically that their perturbative DW elastic integral diverges by $1 + (\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ (up to $2376\times$ at $\rho = 0.0455\text{ g/cm}^3$) while unitary elastic broadening vanishes as $\pi\Gamma_{\text{tun}}$, and that including below-threshold DC removes the $7.28\times$ continuum-only inelastic jump ($0.93\%$ unified continuity) while $LS$ $K$-matrix unitarization maps the smooth Feshbach-to-shape crossover across $\rho_{\text{PI}} = 0.0448 \to \rho_* \approx 0.067\text{ g/cm}^3$; (iii) we replace static Debye/bare $\hat{V}$ with consistent dynamic electron RPA ($0.999\times$ to $0.272\times$ bare), demonstrating that static total-Debye ($0.042\times$) drastically over-screens by wrongly including slow ions.

3. **Compared with Ansia et al. (arXiv:2607.00875):**
   Ansia et al. showed that isolated-atom IPD-scaled Fontes-Sampson-Zhang cross sections overestimate L-shell 3BR in solid-density Al ($T_e \le 13\text{ eV}$), yielding few-fs lifetimes and requiring an empirical $0.1\times$ scaling to reproduce LCLS K$\alpha$ satellites and Nagler et al.'s (2009) tens-of-fs core-hole lifetime. Our self-consistent INFERNO AA + dynamic RPA calculation reproduces this order-of-magnitude suppression **within the self-consistent AA + dynamic-RPA framework without ad hoc IPD scaling**: removing unscreened Coulomb $1/k$ Sommerfeld focusing of the two recombining electrons lengthens $\tau_{\text{3BR}}$ from $5.14\text{--}11.91\text{ fs}$ to $42.16\text{--}45.54\text{ fs}$ ($3.54\times\text{--}8.86\times$ suppression), and reveals that dynamic RPA produces a mild $+3.8\%$ to $+7.9\%$ anti-screening enhancement (opposite in sign to naive static Thomas-Fermi screening's $-24.4\%$ to $-39.7\%$ over-suppression).

4. **Compared with other 2022–2026 dense-plasma approaches:**
   - **Starrett & Shaffer (arXiv:2212.06229):** Established the $\ell \ge 1$ (resonant pair) vs. $\ell = 0$ (anti-bound/virtual) Siegert-pole dichotomy for equilibrium AA structure; our Theorem 2 establishes the dynamical consequence of this dichotomy for collisional rate continuity (channel-sum continuity with discontinuous individual rates for $\ell \ge 1$ vs. individual continuity and $\sqrt{|\varepsilon_b|}$ vanishing for $\ell = 0$).
   - **Wu et al. (arXiv:2601.19538, arXiv:2603.05865):** Demonstrated via relativistic Debye R-matrix close-coupling for H-like ions below pressure ionization that unscreened Coulomb asymptotics overestimate elastic widths; our results complement theirs by treating multi-electron self-consistent AA targets *across* pressure-ionization thresholds, degenerate CI/3BR, and dynamic (rather than static Debye) electron screening.
   - **Johnson et al. (arXiv:2608.00797):** Noted that mixing plane-wave Lindhard free-free response with AA bound-free response breaks the $f$-sum rule when sharp $3d$ resonances exist in ion stopping; our single-basis spectral formulation (Theorem 1) avoids basis mismatch between bound and continuum states in binary electron-impact collisions, while replacing homogeneous-gas $\epsilon_e^{\text{RPA}}(q,\omega)$ by an inhomogeneous AA-basis TDDFT susceptibility remains a natural next step.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-041 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
