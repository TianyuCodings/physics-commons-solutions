# Unified Spectral-Operator and Unitary $K$-Matrix Formulation of Electron-Impact Processes Across Pressure-Ionization Thresholds in Dense Plasmas

## Result

We construct and numerically verify a unified theoretical formulation of electron-impact excitation (CE), de-excitation (CD), ionization (CI), three-body recombination (3BR), dielectronic capture (DC), and autoionization (AI) in pressure-ionized dense plasmas where continuum electrons already participate in the self-consistent electronic structure of the target ion. Within the spherical Kohn-Sham average-atom (AA) + binary-collision / multichannel resonance-pole $K$-matrix / homogeneous-gas dynamic RPA framework, we establish three main analytical results and verify them quantitatively across all three dense-plasma benchmarks in the listed literature (INFERNO silicon at $T = 5\text{ eV}$ from Piron, arXiv:2311.15418; frozen-core B III at $T = 10\text{ eV}$ from Kinney et al., arXiv:2602.22064; and solid-density aluminum at $\rho = 2.7\text{ g/cm}^3, T = 2\text{--}13\text{ eV}$ from Ansia et al., arXiv:2607.00875):

1. **Mean-Field/Collision Partitioning & Unified Spectral Collision Integral (Theorem 1):**
   Working in the complete orthonormal bound+continuum eigenbasis of the self-consistent AA Kohn-Sham Hamiltonian $\hat{h}_{\text{AA}} = -\frac{1}{2}\nabla^2 + V_{\text{AA}}(r)$, exact partitioning of the many-electron Hamiltonian $\hat{H} = \hat{H}_{\text{AA}} + \Delta\hat{H}_{\text{res}}$ cancels static Hartree screening identically via Wick contraction (eliminating double-counting of continuum screening electrons). Residual configuration fluctuations enter elastic impact broadening through $\Delta V_\alpha = V_\alpha - V_{\text{AA}}$, whereas binary two-electron collisions act via the dynamically electron-screened interaction $W_{12}(\mathbf{q},\omega) = 4\pi/[q^2 \epsilon_e^{\text{RPA}}(q,\omega)]$ (excluding slow quasi-static ions from dynamic collision screening) together with consistent Fermi-Dirac Pauli blocking $[1 - f(\varepsilon)]$. Expressing all six collisional processes (CE, CD, CI, 3BR, DC, AI) through a single spectral collision integral over $\hat{\mathcal{A}}(\varepsilon) = -\frac{1}{\pi}\mathrm{Im}\,\hat{G}^+(\varepsilon)$ guarantees Fermi-Dirac detailed balance continuously across pressure-ionization thresholds (verified numerically to $\le 2.7 \times 10^{-15}$).

2. **Channel-Sum Continuity & the $\ell \ge 1$ vs. $\ell = 0$ Crossover Dichotomy (Theorem 2):**
   - For **$\ell \ge 1$ (shape resonances)**, the zero-energy orbital is $L^2$-normalizable ($\int_R^\infty r^{-2\ell}\,dr < \infty$), so bound-state matrix elements approach a strictly positive limit as $\varepsilon_b \to 0^-$, drop discontinuously to zero at $\rho_{\text{PI}}$, and transfer their integrated spectral weight into the narrow shape resonance ($\Gamma_{\text{tun}} \propto \varepsilon_r^{\ell+1/2}$, obeying Levinson's theorem $\Delta\delta_\ell(0^+) = -\pi$, verified to $-0.9963\pi$). In CE $\leftrightarrow$ CI (Si $3p \to 3d$, where no intrinsic two-electron autoionization channel exists), standard IPD-truncated models suffer a **$-97.4\%$** drop at $\rho_{\text{PI}}(3d) \approx 0.0805\text{ g/cm}^3$, whereas the paired channel sum **CE + CI** (and **CD + 3BR**) is continuous across threshold (verified to **$1.63\%$**).
   - For **$\ell = 0$ (anti-bound / virtual states)**, the zero-energy orbital is non-normalizable; the bound inside-cell norm and $K_{\text{CE}}$ vanish continuously as $\sqrt{|\varepsilon_b|} \to 0$ (in Si $3p \to 4s$, $f_{\text{in}}$ drops $0.531 \to 0.274 \to 0.170 \to 0.033 \to 0$ and $K_{\text{CE}}$ drops $0.2714 \to 0.0203 \to 0$), while above $\rho_{\text{PI}}(4s) \approx 0.1476\text{ g/cm}^3$ the pole becomes a virtual state with large negative scattering length ($a_s = -120.1\,a_0$ at $0.1500\text{ g/cm}^3 \to -15.0\,a_0$ at $0.1650\text{ g/cm}^3$), rendering **both** $K_{\text{CE}}$ and $K_{\text{CI}}^{(s)}$ individually continuous (**$1.58\%$** across threshold).

3. **Unitary Multichannel Resonance-Pole $K$-Matrix, Separation of True Excitation vs. Resonant Recapture, Total B III AA Line Width Across $n = 6, 4, 3$, Dynamic RPA Screening, & Solid-Density Al 3BR Suppression (Theorem 3):**
   - **Rigorous resonance-pole $K$-matrix unitarization (Sec. 3.2):** For an isolated resonance coupled to $M$ open channels via the real symmetric standing-wave reaction matrix $\mathbf{K}(E) = \mathbf{K}^{\text{bg}} + \boldsymbol{\gamma}\boldsymbol{\gamma}^T/(E_0 - E)$ (retaining all diagonal and off-diagonal pole entries), the Sherman-Morrison identity yields the manifestly unitary ($\mathbf{S}^\dagger\mathbf{S} = \mathbf{I}$) and symmetric ($\mathbf{S}^T = \mathbf{S}$) scattering matrix $\mathbf{S}(E) = (\mathbf{S}^{\text{bg}})^{1/2}[\mathbf{I} - i\,2\tilde{\boldsymbol{\gamma}}\tilde{\boldsymbol{\gamma}}^T/((E - E_r) + i\Gamma_{\text{tot}}/2)](\mathbf{S}^{\text{bg}})^{1/2}$ with dressed physical widths $\Gamma_i = 2\tilde{\gamma}_i^2$. In the two-channel diagonal-background case (channel 1 = incoming $2s + L$, width $\Gamma_{\text{AI}}$; channel 2 = excited $2p + d$, width $\Gamma_{\text{tun}}$), the energy integrals over the isolated resonance are:
     - **True inelastic excitation** ($|S_{21}|^2$): $2\pi\Gamma_{\text{AI}} B_{\text{tun}}$ with $B_{\text{tun}} = \Gamma_{\text{tun}}/(\Gamma_{\text{tun}}+\Gamma_{\text{AI}})$, vanishing continuously as $\Gamma_{\text{tun}} \to 0^+$ at $\rho_{\text{PI}}^+$;
     - **Resonant elastic recapture** ($|S_{11} - S_{11}^{\text{bg}}|^2$): $2\pi\Gamma_{\text{AI}}(1 - B_{\text{tun}})$, connecting continuously onto below-threshold Feshbach dielectronic capture ($2\pi\Gamma_{\text{AI}}$);
     - **Lower-state optical-theorem sum** ($|S_{21}|^2 + |S_{11} - S_{11}^{\text{bg}}|^2 = 2\,\mathrm{Re}[1 - (S_{11}^{\text{bg}})^* S_{11}]$): $2\pi\Gamma_{\text{AI}}$ (independent of $\Gamma_{\text{tun}}$), continuous across $\rho_{\text{PI}}$;
     - **Upper-state (channel 2) total resonant broadening** ($|S_{12}|^2 + |S_{22} - S_{22}^{\text{bg}}|^2$): $2\pi\Gamma_{\text{tun}}$, vanishing continuously as $\Gamma_{\text{tun}} \to 0^+$.
   - **Direct application to individual resonant channels (Benchmarks 1C & 2C):** Applying this unitary $K$-matrix directly at every energy point (including both the open-channel $E_1 > 0$ and closed-channel $E_1 < 0$ Feshbach wings when $\Gamma_{\text{AI}} \gtrsim |\varepsilon_r|$, verified unitary to $\le 2.6 \times 10^{-15}$):
     - In **B III $2s \leftrightarrow 2p$ $d$-wave ($L=1,3$; $^1P^o, ^3P^o, ^1F^o, ^3F^o$)** using the exact Baranger HWHM prefactor $\frac{n_e\lambda_T^3}{16\pi}$ ($\frac{\pi}{4}$ in 1st-DW), 1st-order DW jumps discontinuously by **$3.48\times$** across $\rho_{\text{PI}}(3d) \approx 0.0448\text{ g/cm}^3$ ($0.04870 \to 0.16926\text{ eV}$, violating unitarity with $\max|S_{21}^{\text{DW}}|^2 = 1.2\times 10^5$), whereas the unitary $2\times 2$ $K$-matrix makes **every component individually continuous** across threshold: true excitation `U_EX` changes by only **$2.17\%$** ($0.04047 \to 0.04135\text{ eV}$, rising smoothly to $0.10417\text{ eV}$ at $0.0680\text{ g/cm}^3$ as $B_{\text{tun}}$ rises from $0 \to 0.520$), resonant recapture `U_RECAP` changes by **$0.91\%$** ($0.11860 \to 0.11753\text{ eV}$, falling smoothly to $0.08071\text{ eV}$), their optical-theorem sum `U_TOT` is continuous to **$0.12\%$** ($0.15908 \to 0.15888\text{ eV}$), and true de-excitation `U_2p2s` is continuous ($0.02292 \to 0.02342\text{ eV}$).
     - In **Si $2p \to 3s$ ($3\times 3$ $LS$-coupled unitary $K$-matrix on $\{|2p, p\rangle, |2p, f\rangle, |3s, d\rangle\}$ for $^1D^e, ^3D^e$)**, 1st-order DW jumps **$12.42\times$** ($\max|S_{21}^{\text{DW}}|^2 = 1.5\times 10^2$), whereas unitary `U_EX` rises smoothly ($4.60\times 10^{-3} \to 8.54\times 10^{-3} \to 2.92\times 10^{-2}$), `U_RECAP` decreases smoothly ($5.40\times 10^{-2} \to 4.89\times 10^{-2} \to 2.61\times 10^{-2}$), and `U_TOT` is continuous to **$2.01\%$**.
   - **Elastic resonance unitarity breakdown (Sec. 3.1 & Benchmark 2B):** The shifted-Breit-Wigner identity $\int_{-\infty}^\infty \sin^2(\delta_\ell^{(u)} - \delta_\ell^{(l)})\,d\varepsilon = \frac{\pi \Gamma_{\text{tun}}(\Delta\varepsilon_r)^2}{(\Delta\varepsilon_r)^2 + \Gamma_{\text{tun}}^2}$ proves that 1st-order DW overestimates unitary elastic resonance broadening by $1 + (\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ — reaching **$2376\times$** (analytic $2553\times$, $\max(\Delta\delta^{\text{1st}})^2 = 1.02\times 10^4$) in B III $3d$ monopole scattering at $\rho = 0.0455\text{ g/cm}^3$ — and extends identically to $J_L$-resolved $2p$ quadrupole elastic scattering, while unitary elastic resonance broadening vanishes smoothly as $O(\Gamma_{\text{tun}}) \to 0$.
   - **Total B III $2p - 2s$ AA line width across the $n = 6, 4, 3$ pressure-ionization thresholds (Benchmark 2E):** Summing all partial waves $\ell = 0 \dots 11$ (converged to $1.22\%$ vs. $\ell_{\max} = 14$) across $\rho = 5\times 10^{-4}\text{ to }0.40\text{ g/cm}^3$ for inelastic $2s \leftrightarrow 2p$, $J_L$-resolved monopole+quadrupole elastic scattering, and energy-dependent below-threshold Feshbach DC:
     - Our perturbative baseline (`KinIn/C`, using Kinney et al.'s strict frozen-core AA + 1st-DW inelastic, direct-only, no DC) reproduces Kinney et al.'s (arXiv:2602.22064, Fig. 5b) relative-width sawtooth peaks driven by pressure ionization: $+3.1\%$ at $n=6$ ($1.017 \to 1.049$), **$+20.6\%$** at $n=4$ ($0.910 \to 1.098$), **$+45.8\%$** at $n=3$ ($0.777 \to 1.133$), declining to $0.567$ at $0.40\text{ g/cm}^3$. Moreover, adaptively resolving narrow resonances in full 1st-order DW elastic quadrupole scattering (`KinTot/C`) exposes severe $1/\Gamma_{\text{tun}}$ unitarity divergences right at threshold ($w_{\text{AA}}/w_{\text{Coul}} = 11{,}312$ at $0.0008$, $4.24$ at $0.010$, $2.41$ at $0.052\text{ g/cm}^3$).
     - Applying our spectator-continuous AA potential (`smooth_n3`, eliminating the $\Delta\mu = -0.42\text{ eV}$ occupation step of strict frozen-core), electron exchange, $J_L$-resolved unitary Baranger elastic scattering, and the unitary $LS$ resonance-pole $K$-matrix eliminates every elastic divergence and dramatically modifies the sawtooth:
       - *Without below-threshold DC (`UniNoDC/C`):* threshold discontinuities vanish ($\Delta = 0.47\%$ across $\rho_{\text{PI}}(3d)$ at $0.0445 \to 0.0460\text{ g/cm}^3$), cutting the $n=4$ sawtooth jump from $+20.6\%$ to a smooth $+7.9\%$ bump ($0.783 \to 0.846$) and converting the sharp $+45.8\%$ $n=3$ cliff into a delayed, smooth $+15.5\%$ rise ($0.656 \to 0.758$) peaking around $\rho_* \approx 0.064\text{--}0.080\text{ g/cm}^3$ where $\Gamma_{\text{tun}} \gtrsim \Gamma_{\text{AI}}$.
       - *With energy-dependent below-threshold Feshbach DC + resonant recapture (`UniFull/C`):* the massive $+45.8\%$ ($3.12\times$ full DW) $n=3$ sawtooth cliff shrinks to a smooth **$+2.8\%$** broad shoulder ($0.927 \to 0.953$) and $n=6$ becomes smooth ($1.343 \to 1.307 \to 1.332 \to 1.251$; values $>1$ at low density reflect physical below-threshold Feshbach DC resonances $(2p\,n\ell)$ for $n \ge 4$ included in `UniFull` but omitted from Kinney et al.'s non-resonant Coulomb reference $w_{\text{Coul}}$), while between $\rho = 0.008$ and $0.020\text{ g/cm}^3$ `UniFull/C` exhibits a smooth physical enhancement ($0.983 \to 1.245 \to 1.191$) caused not by $n=4$ pressure ionization, but by the bound doubly excited states $(2p\,3d, 3p, 3s)$ successively rising above the $2s + e^-$ continuum threshold ($E_0^{\text{DC}} = \Delta E_{2p,2s} + \varepsilon_{3\ell} > 0$) and opening physical Feshbach dielectronic-capture broadening channels.
   - **Dynamic electron RPA screening (Benchmark 2D):** In B III $2s \to 2p$ ($\Delta E \approx 5.0\text{--}5.6\text{ eV}$), dynamic electron RPA scales the width from $0.999\times$ bare ($\rho = 10^{-3}\text{ g/cm}^3$) to $0.272\times$ bare ($\rho = 0.40\text{ g/cm}^3$, converged to $0.10\%$), bridging bare $\hat{V}$ ($1.0$) and over-screened static total-Debye ($0.042$, which wrongly includes slow ions).
   - **Solid-density Al $2p$ 3BR suppression (Benchmark 3, arXiv:2607.00875):** Replacing unscreened isolated-ion Coulomb+IPD continuum orbitals ($Z_{\text{ion}} = 3, 4$; identical $P_{2p}$ and $I_{2p}$) with self-consistent INFERNO AA continuum orbitals replaces unscreened $1/k$ Coulomb Sommerfeld focusing of the two low-energy recombining electrons with short-range Wigner threshold suppression, suppressing $2p$ 3BR by **$3.54\times\text{--}8.86\times$** over $T = 13\text{--}2\text{ eV}$ and lengthening the $2p$ hole refilling time $\tau_{\text{3BR}}$ from **$5.14\text{--}11.91\text{ fs}$** (Coulomb+IPD) to **$42.16\text{--}45.54\text{ fs}$** (AA + dynamic RPA). Because $\omega \ge I_{2p} \approx 55.5\text{--}57.3\text{ eV} \gg \hbar\omega_{pe} \approx 13.0\text{--}14.2\text{ eV}$, dynamic RPA yields a mild **$+3.8\%$ to $+7.9\%$ anti-screening enhancement** ($\mathrm{Re}\,\epsilon_e^{\text{RPA}} < 1$), opposite in sign to naive static Thomas-Fermi screening's $-24.4\%$ to $-39.7\%$ over-suppression.

## Claim

partial result

This work resolves the core theoretical and numerical questions of PC-000775 within the **spherical, single-center, non-relativistic Kohn-Sham average-atom + binary-collision / multichannel resonance-pole $K$-matrix / homogeneous-gas Lindhard-RPA framework**. It derives and quantitatively verifies: (a) double-counting-free partitioning of static screening and dynamic binary collisions, (b) channel-sum continuity, Levinson phase-shift conservation, and Fermi-Dirac detailed balance across both $\ell \ge 1$ (shape resonance) and $\ell = 0$ (virtual state) pressure-ionization thresholds, (c) a rigorously unitary multichannel resonance-pole $K$-matrix formulation that separates true inelastic excitation from resonant elastic recapture and shows quantitatively how unitarization, exchange, spectator-continuous occupations, and Feshbach dielectronic capture modify the total B III AA line width across the $n = 6, 4, 3$ pressure-ionization thresholds, and (d) a self-consistent DFT average-atom + dynamic-RPA mechanism for solid-density Al $2p$ 3BR suppression without ad hoc IPD scaling.

**Honest limitations (why this is a partial result rather than a full solution):**
1. **Single-center spherical mean field:** Multi-center ionic structure (quasi-molecular orbitals, Stark microfields from neighboring ions, and ion-ion pair correlation functions $g_{ii}(r)$ beyond the Wigner-Seitz ion-sphere boundary condition) is not included.
2. **Binary-collision & isolated-resonance closure:** At extreme compression where the electron mean free path becomes comparable to the Wigner-Seitz radius ($\lambda_{\text{mfp}} \lesssim R_{\text{WS}}$) or multiple resonances overlap strongly, simultaneous multi-body collisions ($N \ge 3$ correlated scatterers) and full all-channel R-matrix close-coupling beyond our $2\times 2$ / $3\times 3$ isolated-resonance $K$-matrix are needed. Likewise, in our total B III width scan (Benchmark 2E), transitions to higher bound levels ($2s/2p \to n \ge 3$) are omitted to match the transition scope of Kinney et al. (Eqs. 7–8), and dynamic RPA is evaluated separately (Benchmark 2D) rather than folded into every partial-wave resonance pole simultaneously.
3. **Homogeneous-gas RPA collision screening:** Dynamic screening of the binary interaction uses the uniform-electron-gas Lindhard/RPA dielectric $\epsilon_e^{\text{RPA}}(q,\omega)$ evaluated at the background chemical potential $\mu$, rather than an inhomogeneous local-field-corrected TDDFT susceptibility $\chi(\mathbf{r},\mathbf{r}',\omega)$ built from AA orbitals (which would also capture bound-electron polarization and local-field vertex corrections).
4. **Non-relativistic LDA structure:** Bound and continuum orbitals use non-relativistic Kohn-Sham DFT with Hedin-Lundqvist LDA exchange-correlation (hence slight shifts in absolute binding energies such as Al $I_{2p} \approx 55.5\text{ eV}$ vs. experimental/relativistic values, and no spin-orbit splitting).

## Which open part

This contribution directly addresses the core open questions posed and reiterated across all three listed sources:

1. **Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):** Posed the lack of a rigorous theoretical derivation for electron-impact collisional processes when continuum electrons are already built into the ion's self-consistent average-atom potential, the absence of a quantitative continuity and detailed-balance treatment across bound-to-resonance crossovers (both CE $\leftrightarrow$ CI and DC/AI $\leftrightarrow$ CE/CD as in Piron's Si Fig. 23b), and the lack of an AA formulation of collisional ionization and three-body recombination.
2. **Kinney, Hansen, Gomez & Baalrud (arXiv:2602.22064, Sec. III–IV, p. 8–9):** Demonstrated that incorporating AA wavefunctions into B III $2p - 2s$ impact broadening produces a general screening-induced decline in $w_{\text{AA}}/w_{\text{Coulomb}}$ punctuated by sharp upward sawtooth increases, which **they explicitly attribute to the pressure ionization of bound shells ($n = 7, 6, 5, 4, 3$) entering the continuum as resonances**. In Sec. IV (p. 8–9), they explicitly restate four open problems: (i) consistency between screening the wavefunctions ($V_{\text{AA}}$) and screening the binary interaction operator ($\hat{V}$ vs. $\hat{V}_{\text{scr}}$), (ii) removal of lower-order perturbative (non-unitary) $T$-matrices and omission of exchange, (iii) breakdown of statistically independent binary collisions at extreme density, and (iv) the lifetimes and physical interpretation of continuum resonances. We address (i), (ii), and (iv) analytically and numerically across both individual resonant channels and the total AA line width across $n = 6, 4, 3$, and identify an additional potential-level occupation discontinuity in their strict $f_{n\ge 2}=0$ rule; (iii) remains open.
3. **Ansia, Velarde, Fajardo & Williams (arXiv:2607.00875, Abstract & Sec. V–VI):** Showed that even after including Fermi-Dirac degeneracy, dynamic non-thermal electron evolution, and L-shell shake-off in solid-density Al ($T_e \le 13\text{ eV}$), IPD-scaled isolated-atom cross sections (Fontes, Sampson & Zhang 1993) yield few-fs L-shell 3BR lifetimes and require an empirical $0.1\times$ reduction to match LCLS K$\alpha$ satellite spectra and Nagler et al.'s tens-of-fs saturable-absorption lifetimes. We supply a self-consistent dense-plasma DFT average-atom + dynamic-RPA calculation showing that screened AA continuum orbitals (Wigner threshold suppression replacing unscreened Coulomb $1/k$ focusing) plus consistent dynamic RPA screening naturally lengthen $\tau_{\text{3BR}}$ from $5.14\text{--}11.91\text{ fs}$ to $42.16\text{--}45.54\text{ fs}$ without ad hoc IPD scaling.

## Derivation

All derivations below are in Hartree atomic units ($\hbar = m_e = e = 4\pi\epsilon_0 = 1$, $E_h = 27.211386245988\text{ eV}$, $a_0 = 5.29177210903\times 10^{-9}\text{ cm}$, $\hbar/E_h = 2.4188843265857\times 10^{-2}\text{ fs}$).

### 1. Mean-Field/Collision Partitioning & Unified Spectral Collision Integral (Theorem 1)

Consider an ion of nuclear charge $Z$ inside a neutral Wigner-Seitz sphere of radius $R_{\text{WS}} = [3/(4\pi n_i)]^{1/3}$ embedded in a degenerate plasma at temperature $T$ and electron chemical potential $\mu$. In Liberman's INFERNO average-atom model (Piron 2023), the single-particle Kohn-Sham Hamiltonian is
$$\hat{h}_{\text{AA}} = -\frac{1}{2}\nabla^2 + V_{\text{AA}}(r), \qquad V_{\text{AA}}(r) = \begin{cases} -\dfrac{Z}{r} + V_H[n](r) + V_{xc}[n](r) - V_{xc}[n](R_{\text{WS}}), & r < R_{\text{WS}}, \\ 0, & r \ge R_{\text{WS}}, \end{cases}$$
where $V_H[n](r) = \int_{r' < R_{\text{WS}}} \frac{n(r')}{|\mathbf{r}-\mathbf{r}'|}\,d^3r'$ and $V_{xc}[n]$ is the Hedin-Lundqvist (1971) LDA exchange-correlation potential. Because $V_{\text{AA}}(r)$ vanishes identically for $r \ge R_{\text{WS}}$, the spectrum of $\hat{h}_{\text{AA}}$ consists of discrete bound orbitals $|n\ell m\sigma\rangle$ ($\varepsilon_{n\ell} < 0$, normalized to $\int_0^\infty P_{n\ell}(r)^2\,dr = 1$ with exterior modified spherical Bessel decay $P_{n\ell}(r) \propto \sqrt{r}\,K_{\ell+1/2}(\kappa r)$ for $r \ge R_{\text{WS}}$, $\kappa = \sqrt{-2\varepsilon_{n\ell}}$) and continuum scattering orbitals $|\varepsilon\ell m\sigma\rangle$ ($\varepsilon = k^2/2 > 0$, energy-normalized to $\int_0^\infty P_{\varepsilon\ell}(r) P_{\varepsilon'\ell}(r)\,dr = \delta(\varepsilon-\varepsilon')$ with exterior form
$$P_{\varepsilon\ell}(r) = \sqrt{\frac{2}{\pi k}}\,kr\left[\cos\delta_\ell(\varepsilon)\,j_\ell(kr) - \sin\delta_\ell(\varepsilon)\,y_\ell(kr)\right], \qquad r \ge R_{\text{WS}}).$$
Together they form a **single complete orthonormal basis** satisfying the resolution of the identity
$$\hat{I} = \int_{-\infty}^{\infty} d\varepsilon\,\hat{\mathcal{A}}(\varepsilon), \qquad \hat{\mathcal{A}}(\varepsilon) = -\frac{1}{\pi}\mathrm{Im}\,\hat{G}^+(\varepsilon) = \sum_{n\ell m\sigma} \delta(\varepsilon - \varepsilon_{n\ell}) |n\ell m\sigma\rangle\langle n\ell m\sigma| + \Theta(\varepsilon)\sum_{\ell m\sigma} |\varepsilon\ell m\sigma\rangle\langle \varepsilon\ell m\sigma|,$$
where $\hat{G}^+(z) = (\hat{h}_{\text{AA}} - z)^{-1}$ is the retarded Green's operator (in our sign convention $\frac{1}{\pi}\mathrm{Im}\,G_\ell(r,r;\varepsilon+i0^+) = P_{\varepsilon\ell}(r)^2 \ge 0$). The self-consistent electron density is
$$n(r) = \int_{-\infty}^{\infty} d\varepsilon\, f(\varepsilon)\,\frac{1}{4\pi r^2}\sum_{\ell=0}^{\infty} 2(2\ell+1)\,\frac{1}{\pi}\mathrm{Im}\,G_\ell(r,r;\varepsilon+i0^+), \qquad f(\varepsilon) = \frac{1}{e^{(\varepsilon-\mu)/T} + 1},$$
with $\mu$ fixed by cell neutrality $4\pi \int_0^{R_{\text{WS}}} r^2 n(r)\,dr = Z$.

**Avoiding double-counting of continuum screening electrons:** In second quantization in the orthonormal AA eigenbasis $\{|\nu\rangle\}$ (running over both bound and continuum orbitals), the exact many-electron Hamiltonian $\hat{H} = \sum_i (-\frac{1}{2}\nabla_i^2 - Z/r_i) + \frac{1}{2}\sum_{i\neq j} v_{ij}$ partitions identically into
$$\hat{H} = \hat{H}_{\text{AA}} + \Delta\hat{H}_{\text{res}}, \qquad \hat{H}_{\text{AA}} = \sum_\nu \varepsilon_\nu \hat{c}_\nu^\dagger \hat{c}_\nu,$$
$$\Delta\hat{H}_{\text{res}} = \frac{1}{2}\sum_{\alpha\beta\gamma\delta} \langle \alpha\beta | v_{12} | \gamma\delta \rangle :\hat{c}_\alpha^\dagger \hat{c}_\beta^\dagger \hat{c}_\delta \hat{c}_\gamma: - \sum_{\alpha\beta} \langle \alpha | (V_{xc}[n] - V_{xc}(R_{\text{WS}}) + \Sigma_x^{\text{HF}}[n]) | \beta \rangle \hat{c}_\alpha^\dagger \hat{c}_\beta + \Delta\hat{H}_0,$$
where normal ordering $:\cdots:$ is taken with respect to the equilibrium AA reference density matrix $\langle \hat{c}_\alpha^\dagger \hat{c}_\beta \rangle_{\text{AA}} = f(\varepsilon_\alpha)\delta_{\alpha\beta}$. By Wick's theorem, the Hartree contraction $\sum_{\gamma} f(\varepsilon_\gamma)\langle \alpha\gamma | v_{12} | \beta\gamma\rangle = \langle \alpha | V_H[n] | \beta \rangle$ **cancels the static AA Hartree potential identically**. Thus:

1. **Zero-order motion & static screening:** Continuum electrons moving in $V_{\text{AA}}(r)$ already carry the static mean-field screening of both bound and continuum electrons inside the ion cell. No additional bare Coulomb potential $-Z/r$ acts in one-body transitions between orthogonal AA states ($\langle \alpha | \hat{h}_{\text{AA}} | \beta \rangle = 0$ for $\alpha \neq \beta$).
2. **Elastic scattering from specific ion configurations:** When an active ion sits in a specific state $|\alpha\rangle$ (such as B III $2s$ vs. $2p$) differing from the average configuration, the residual one-body potential acting on a perturbing continuum electron is the **fluctuation** $\Delta V_\alpha(\mathbf{r}) = V_\alpha(\mathbf{r}) - V_{\text{AA}}(r)$ — NOT the full unscreened nuclear-plus-bound potential $-Z/r + \sum_a |\mathbf{r}_a - \mathbf{r}_p|^{-1}$. For B III $2p - 2s$, the nuclear and $1s^2$ core monopoles cancel identically in $\Delta V_{2p} - \Delta V_{2s} = [Y^{(0)}_{2p,2p}(r) - Y^{(0)}_{2s,2s}(r)] + Y^{(2)}_{2p,2p}(r) C^{(2)}(\hat{r}_{2p})\cdot C^{(2)}(\hat{r}_p)$.
3. **Dynamically screened binary two-electron collisions:** Resumming ring-diagram polarization bubbles of the continuum electron gas in the Kadanoff-Baym / Lenard-Balescu self-energy replaces the bare two-body interaction $v(q) = 4\pi/q^2$ in the normal-ordered two-body vertex by the dynamically electron-screened interaction
$$W_{12}(\mathbf{q},\omega) = \frac{4\pi}{q^2\,\epsilon_e^{\text{RPA}}(q,\omega)},$$
where $\epsilon_e^{\text{RPA}}(q,\omega) = 1 - \frac{4\pi}{q^2}\chi_e^0(q,\omega)$ is the finite-temperature Lindhard/RPA electron dielectric function evaluated at the transition energy transfer $\omega_{\text{dir}} = |\varepsilon_a - \varepsilon_b|$ (direct) and $\omega_{\text{ex}} = |\varepsilon_a - \varepsilon_d|$ (exchange):
$$\mathrm{Im}\,\chi_e^0(q,\omega) = -\frac{T}{2\pi q}\left[\ln\left(1 + e^{(\mu - E_-)/T}\right) - \ln\left(1 + e^{(\mu - E_+)/T}\right)\right], \qquad E_\pm = \frac{1}{2}\left(\frac{\omega}{q} \pm \frac{q}{2}\right)^2,$$
$$\mathrm{Re}\,\chi_e^0(q,\omega) = -\frac{1}{2\pi^2 q}\mathcal{P}\int_0^\infty dk\,k\,f\!\left(\frac{k^2}{2}\right)\left[\ln\left|\frac{k + a_+}{k - a_+}\right| - \ln\left|\frac{k + a_-}{k - a_-}\right|\right], \qquad a_\pm = \frac{\omega}{q} \pm \frac{q}{2}.$$
Because heavy ions have plasma frequency $\omega_{pi} = \sqrt{m_e/M_i}\,\omega_{pe} \ll \omega$ for electronic transitions, **ions do not respond dynamically to the binary collision**; their static screening is already encoded in $V_{\text{AA}}(r)$ and $R_{\text{WS}}$. Including total Debye screening $\lambda_D^{-2} = \lambda_{De}^{-2} + \lambda_{Di}^{-2}$ directly inside $W_{12}$ double-counts ion screening and severely over-suppresses inelastic widths.

In the multipole representation, the dynamically RPA-screened radial Slater integral decomposes cleanly into an $O(N)$ bare Coulomb radial integral plus a rapidly convergent finite-$q$ screening correction:
$$\mathcal{R}^{(\lambda)}_{\text{RPA}}(ab, cd; \omega) = \mathcal{R}^{(\lambda)}_{\text{Coul}}(ab, cd) + \frac{2}{\pi}(2\lambda+1)\int_0^\infty dq\,\left[\frac{1}{\epsilon_e^{\text{RPA}}(q,\omega)} - 1\right] F^{(\lambda)}_{ab}(q)\,F^{(\lambda)}_{cd}(q),$$
where $F^{(\lambda)}_{ab}(q) = \int_0^\infty dr\,P_a(r)P_b(r)j_\lambda(qr)$. By Racah algebra, the spin- and magnetic-sublevel-summed antisymmetrized squared two-body matrix element for four orbitals $(\ell_a, \ell_c \to \ell_b, \ell_d)$ is
$$\Sigma(ac; bd) = \sum_{\substack{m_a, m_c, m_b, m_d \\ \sigma_a, \sigma_c, \sigma_b, \sigma_d}} \left|\langle ac | W_{12} | bd \rangle_{\text{A}}\right|^2 = 4\left[\sum_{\lambda} \frac{|X^{(\lambda)}_{\text{dir}}|^2}{2\lambda+1} + \sum_{\lambda'} \frac{|X^{(\lambda')}_{\text{ex}}|^2}{2\lambda'+1} - \sum_{\lambda,\lambda'} (-1)^{\lambda+\lambda'}\begin{Bmatrix}\ell_a & \ell_b & \lambda \\ \ell_c & \ell_d & \lambda'\end{Bmatrix}\mathrm{Re}\!\left(X^{(\lambda)*}_{\text{dir}} X^{(\lambda')}_{\text{ex}}\right)\right],$$
where $X^{(\lambda)}_{\text{dir}} = \langle \ell_a \| C^{(\lambda)} \| \ell_b \rangle \langle \ell_c \| C^{(\lambda)} \| \ell_d \rangle \mathcal{R}^{(\lambda)}(ab,cd;\omega_{\text{dir}})$ and $X^{(\lambda')}_{\text{ex}} = \langle \ell_a \| C^{(\lambda')} \| \ell_d \rangle \langle \ell_c \| C^{(\lambda')} \| \ell_b \rangle \mathcal{R}^{(\lambda')}(ad,cb;\omega_{\text{ex}})$, with $\langle \ell_1 \| C^{(\lambda)} \| \ell_2 \rangle = (-1)^{\ell_1}\sqrt{(2\ell_1+1)(2\ell_2+1)}\begin{pmatrix}\ell_1 & \lambda & \ell_2 \\ 0 & 0 & 0\end{pmatrix}$.

**Unified spectral collision integral and Fermi-Dirac detailed balance:** From the Kadanoff-Baym / quantum Boltzmann collision operator in the AA spectral basis, the upward transition rate out of bound shell $a = (n_a, \ell_a)$ into all final-state pairs $(b, d)$ in a spectral region $\Omega$ driven by incident continuum states $c = (\varepsilon_0, \ell_0)$ is
$$\mathcal{R}_{a \to \Omega} = 2\pi \int_0^\infty d\varepsilon_0 \iint_{\Omega} d\varepsilon_b\,d\varepsilon_d\,\delta(\varepsilon_a + \varepsilon_0 - \varepsilon_b - \varepsilon_d)\,f(\varepsilon_a)f(\varepsilon_0)[1 - f(\varepsilon_b)][1 - f(\varepsilon_d)]\,\mathcal{K}_{a; \Omega}(\varepsilon_0; \varepsilon_b, \varepsilon_d),$$
where $\mathcal{K}$ weights bound states by $\delta(\varepsilon - \varepsilon_{n\ell})$ and continuum states by $\Theta(\varepsilon)$ (with symmetry factor $\frac{1}{2}$ when integrating over identical final-state regions $(b,d) \leftrightarrow (d,b)$). Because energy conservation $\varepsilon_a + \varepsilon_0 = \varepsilon_b + \varepsilon_d$ implies the algebraic identity
$$f(\varepsilon_a)f(\varepsilon_0)[1-f(\varepsilon_b)][1-f(\varepsilon_d)] = f(\varepsilon_b)f(\varepsilon_d)[1-f(\varepsilon_a)][1-f(\varepsilon_0)],$$
all six collisional channels (**CE/CD**: $\varepsilon_b < 0, \varepsilon_d > 0$; **CI/3BR**: $\varepsilon_b > 0, \varepsilon_d > 0$; **DC/AI**: $\varepsilon_b < 0, \varepsilon_d < 0$) emerge as spectral partitions of one operator and satisfy exact Fermi-Dirac detailed balance $\mathcal{R}_{a \to \Omega} = \mathcal{R}_{\Omega \to a}$ at every density, temperature, and degeneracy.

### 2. Channel-Sum Continuity & the $\ell \ge 1$ vs. $\ell = 0$ Dichotomy (Theorem 2)

Let a control parameter $\lambda$ (mass density $\rho$) drive a bound eigenstate $\varepsilon_{n\ell}(\lambda) < 0$ smoothly through zero at $\lambda = \lambda_{\text{PI}}$. For any localized operator $\hat{O}$ (such as the Slater potential $Y^{(\lambda)}_{ac}(r)$ generated by a localized bound orbital $P_a(r)$), the contour-integrated resolvent over a closed loop $\mathcal{C}_\Delta$ bracketing $[-\Delta, +\Delta]$ around $\varepsilon = 0$,
$$\mathcal{I}_{[-\Delta,\Delta]}(\lambda) = \frac{1}{\pi}\mathrm{Im}\int_{-\Delta}^{+\Delta} d\varepsilon\,g(\varepsilon)\,\langle \hat{O}^\dagger \hat{G}^+_\ell(\varepsilon+i0^+) \hat{O} \rangle = \frac{1}{\pi}\mathrm{Im}\oint_{\mathcal{C}_\Delta} dz\,g(z)\,\langle \hat{O}^\dagger \hat{G}_\ell(z) \hat{O} \rangle,$$
is a smooth analytic function of $\lambda$ as the pole moves across $z = 0$ onto the unphysical sheet ($\mathrm{Im}\,k < 0$). Splitting the real-axis integral at $\varepsilon = 0$ yields continuity of the bound+continuum sum across $\lambda_{\text{PI}}$:
$$\lim_{\lambda \to \lambda_{\text{PI}}^-} \left[\text{bound rate}(\lambda) + \int_0^\Delta \text{cont. rate}(\varepsilon; \lambda)\,d\varepsilon\right] = \lim_{\lambda \to \lambda_{\text{PI}}^+} \int_0^\Delta \text{cont. rate}(\varepsilon; \lambda)\,d\varepsilon.$$
Asymptotic radial behavior at $E = 0$ splits the crossover into two universality classes (connecting dynamically to the equilibrium Siegert-pole trajectories of Starrett & Shaffer 2022, arXiv:2212.06229):

1. **Case $\ell \ge 1$ (Centrifugal barrier $\implies$ shape resonance):** Outside $R_{\text{WS}}$, $P_{0,\ell}(r) \propto r^{-\ell}$ is square-integrable ($\int_{R_{\text{WS}}}^\infty r^{-2\ell}\,dr < \infty$), so the interior norm $f_{\text{in}} = \int_0^{R_{\text{WS}}} P_{n\ell}(r)^2\,dr$ approaches a strictly positive limit $f_{\text{in}}(0^-) > 0$ (for Si $3d$, $f_{\text{in}} \to 0.961$). Above $\rho_{\text{PI}}$, the pole splits into a conjugate pair $E = \varepsilon_r \pm \frac{i}{2}\Gamma_{\text{tun}}$ with $\Gamma_{\text{tun}} \propto \varepsilon_r^{\ell+1/2} \to 0$, and inside the cell the standing-wave continuum radial orbital decomposes near $\varepsilon_r$ into resonant and background components:
   $$P_{\varepsilon\ell}(r) \simeq \sin\delta_\ell^{\text{res}}(\varepsilon)\,\sqrt{\frac{2}{\pi\Gamma_{\text{tun}}}}\,P_{n\ell}^{\text{res}}(r) + \cos\delta_\ell^{\text{res}}(\varepsilon)\,P_{\varepsilon\ell}^{\text{bg}}(r), \qquad \tan\delta_\ell^{\text{res}}(\varepsilon) = \frac{\Gamma_{\text{tun}}/2}{\varepsilon_r - \varepsilon}.$$
   Since $\int \sin^2\delta_\ell^{\text{res}}(\varepsilon)\frac{2}{\pi\Gamma_{\text{tun}}}\,d\varepsilon = 1$, $100\%$ of the disappeared discrete bound spectral weight transfers continuously into the continuum shape resonance while $\delta_\ell(0^+)$ drops by $-\pi$ (Levinson's theorem). Note the physical distinction between **CE $\leftrightarrow$ CI** (e.g., Si $3p \to 3d$, where the final excited orbital has no intrinsic two-electron autoionization decay $\Gamma_{\text{AI}} = 0$, so the single-collision 2-to-3 amplitude remains perturbative and CE+CI is directly continuous) and **DC/AI $\leftrightarrow$ CE/CD** (where the doubly excited state has $\Gamma_{\text{AI}} > 0$ and requires unitary multichannel $K$-matrix scattering, Sec. 3.2).

2. **Case $\ell = 0$ ($s$-wave, no centrifugal barrier $\implies$ anti-bound / virtual state):** Outside $R_{\text{WS}}$, $P_{ns}(r) = P_{ns}(R_{\text{WS}}) e^{-\kappa(r - R_{\text{WS}})}$ has diverging exterior norm $\propto \kappa^{-1} = (2|\varepsilon_{ns}|)^{-1/2} \to \infty$. Thus $f_{\text{in}} \propto \sqrt{|\varepsilon_{ns}|} \to 0$ and $K_{\text{CE}} \propto \sqrt{|\varepsilon_{ns}|} \to 0$ vanish continuously at $\rho_{\text{PI}}$. Above $\rho_{\text{PI}}$, the pole moves onto the negative imaginary $k$-axis ($k = -i/|a_s|$, large negative scattering length $a_s < 0$), producing a broad threshold enhancement $|P_{\varepsilon 0}(r \le R_{\text{WS}})|^2 \propto k/(1 + k^2 a_s^2)$ so that **both** $K_{\text{CE}}$ and $K_{\text{CI}}^{(s)}$ are individually continuous.

### 3. Unitary Scattering at Narrow Resonances, Multichannel Pole $K$-Matrix, & Solid-Density 3BR Suppression (Theorem 3)

#### 3.1 Shifted-Breit-Wigner Elastic Broadening Identity & $J_L$-Resolved Unitary Elastic Scattering
In Baranger's (1958) impact-approximation line-broadening theory for an isolated transition $u \to l$ (B III $2p \to 2s$), the unitary elastic-interference contribution from monopole $\Delta V^{(0)} = Y^{(0)}_{2p,2p} - Y^{(0)}_{2s,2s}$ and diagonal $2p$-quadrupole $Y^{(2)}_{2p,2p}$ interactions separates into diagonal total-orbital-angular-momentum channels $J_L \in \{|\ell - 1|, \ell, \ell + 1\}$ with effective upper-state radial potentials
$$V_{2p,\ell,J_L}(r) = V_{\text{AA}}(r) + \frac{1}{2}\Delta V^{(0)}(r) + f_2(\ell, J_L)\,Y^{(2)}_{2p,2p}(r), \qquad f_2(\ell, J_L) = (-1)^{1+\ell+J_L}\begin{Bmatrix}1 & \ell & J_L \\ \ell & 1 & 2\end{Bmatrix}\langle 1\|C^{(2)}\|1\rangle\langle\ell\|C^{(2)}\|\ell\rangle,$$
and lower-state potential $V_{2s}(r) = V_{\text{AA}}(r) - \frac{1}{2}\Delta V^{(0)}(r)$. By exact $6j$ sum rules ($\sum_{J_L}\frac{2J_L+1}{3} = 2\ell+1$, $\sum_{J_L}\frac{2J_L+1}{3}f_2 = 0$, $\sum_{J_L}\frac{2J_L+1}{3}f_2^2 = \frac{1}{15}|\langle 1\|C^{(2)}\|1\rangle\langle\ell\|C^{(2)}\|\ell\rangle|^2$, verified to $1.67\times 10^{-16}$), the unitary diagonal elastic-interference HWHM is
$$w_{\text{el,diag}}^{\text{unitary}} = \frac{n_e \lambda_T^3}{\pi}\int_0^\infty d\varepsilon\,e^{-\varepsilon/T}\sum_{\ell=0}^{\ell_{\max}}\sum_{J_L = |\ell-1|}^{\ell+1}\frac{2J_L+1}{3}\sin^2\!\left(\delta_{\ell, J_L}^{(2p)}(\varepsilon) - \delta_\ell^{(2s)}(\varepsilon)\right).$$
Near a narrow $\ell \ge 1$ shape resonance of tunneling width $\Gamma_{\text{tun}}$, the potential difference shifts the resonance energy between upper and lower states by $\Delta\varepsilon_r = \varepsilon_r^{(u)} - \varepsilon_r^{(l)} \simeq \langle P_{\text{res}} | \Delta V | P_{\text{res}} \rangle$, giving $\delta^{(u)}(\varepsilon) - \delta^{(l)}(\varepsilon) = \arctan\frac{\Gamma_{\text{tun}}/2}{\varepsilon_r^{(u)}-\varepsilon} - \arctan\frac{\Gamma_{\text{tun}}/2}{\varepsilon_r^{(l)}-\varepsilon}$. By contour integration in the upper half $x$-plane ($x = \varepsilon - \varepsilon_r^{(l)}$), we obtain the exact identity
$$I_{\text{el}}^{\text{unitary}} = \int_{-\infty}^{\infty} \sin^2\!\left(\delta_\ell^{(u)}(\varepsilon) - \delta_\ell^{(l)}(\varepsilon)\right)\,d\varepsilon = \frac{\pi\,\Gamma_{\text{tun}}\,(\Delta\varepsilon_r)^2}{(\Delta\varepsilon_r)^2 + \Gamma_{\text{tun}}^2}.$$
By contrast, 1st-order DW expands $\sin(\Delta\delta) \approx \Delta\delta^{\text{1st}} \simeq -\frac{(\Gamma_{\text{tun}}/2)\Delta\varepsilon_r}{x^2 + (\Gamma_{\text{tun}}/2)^2}$, yielding $I_{\text{el}}^{\text{1st-DW}} = \frac{\pi(\Delta\varepsilon_r)^2}{\Gamma_{\text{tun}}}$ and an exact overestimation ratio
$$\frac{I_{\text{el}}^{\text{1st-DW}}}{I_{\text{el}}^{\text{unitary}}} = 1 + \left(\frac{\Delta\varepsilon_r}{\Gamma_{\text{tun}}}\right)^2.$$
As $\rho \to \rho_{\text{PI}}^+$ ($\Gamma_{\text{tun}} \to 0$ at fixed nonzero $\Delta\varepsilon_r$), 1st-order DW elastic broadening (both monopole $\Delta V^{(0)}$ and especially the larger $2p$-quadrupole $Y^{(2)}_{2p,2p}$) **diverges unphysically as $1/\Gamma_{\text{tun}}$**, whereas exact unitary Baranger broadening **vanishes smoothly as $\pi\Gamma_{\text{tun}} \to 0$**.

#### 3.2 Exact Multichannel Resonance-Pole $K$-Matrix Unitarization, Integrals, & Continuity Across $\rho_{\text{PI}}$

**Explicit assumptions:** We consider an isolated single resonance state $|r\rangle$ (level spacing $\gg \Gamma_{\text{tot}}$) within a fixed total $(L, S, \pi)$ symmetry sector coupled to $M$ open continuum channels ($M = 2$ for B III $(2s, L) \leftrightarrow (2p, \ell_1)$ in natural parity $L = \ell_1 \pm 1$; $M = 3$ for Si $\{(2p, p), (2p, f)\} \leftrightarrow (3s, d)$ in $L=2$, $S \in \{0, 1\}$), with negligible radiative stabilization ($\Gamma_{\text{rad}} \ll \Gamma_{\text{AI}}, \Gamma_{\text{tun}}$), and smooth, approximately energy-independent partial widths and background reaction matrix $\mathbf{K}^{\text{bg}}$ across the resonance width (with explicit threshold closure $\Gamma_{\text{tun}}(E_1 < 0) = 0$ below the excited-state threshold $E_1 = 0$, and explicit energy-dependent $\Gamma_{\text{AI}}(E_0)$ whenever an incoming shape resonance overlaps a bound Feshbach state).

**Derivation from the standing-wave resonance-pole $K$-matrix (equivalent to Feshbach $P,Q$ projection):**
In multichannel scattering theory (Wigner-Eisenbud / R-matrix / Feshbach formalism), the unitary symmetric scattering matrix is given by the Cayley transform $\mathbf{S}(E) = (\mathbf{I} + i\mathbf{K}(E))(\mathbf{I} - i\mathbf{K}(E))^{-1} = 2(\mathbf{I} - i\mathbf{K}(E))^{-1} - \mathbf{I}$ of a real symmetric reaction matrix $\mathbf{K}(E) = \mathbf{K}(E)^T$. An isolated resonance pole at $E_0$ coupled to $M$ open channels with real reduced-width vector $\boldsymbol{\gamma} = (\gamma_1, \dots, \gamma_M)^T$ and smooth real symmetric background $\mathbf{K}^{\text{bg}}$ has the full rank-1 pole form **including all diagonal and off-diagonal pole elements**:
$$\mathbf{K}(E) = \mathbf{K}^{\text{bg}} + \frac{\boldsymbol{\gamma}\boldsymbol{\gamma}^T}{E_0 - E}.$$
*(Note: Dropping the diagonal pole terms $K_{11}, K_{22}$ and inserting a real-axis Lorentzian into $K_{21}$ alone does **not** reproduce the Breit-Wigner form off resonance, violates the optical-theorem integral conservation, and yields an unphysical $\Gamma_{\text{tun}}$-dependent sum — explicitly verified in Check 0.)*

Factoring $\mathbf{I} - i\mathbf{K}(E) = (\mathbf{I} - i\mathbf{K}^{\text{bg}})\left[\mathbf{I} - \frac{i}{E_0 - E}((\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1}\boldsymbol{\gamma})\boldsymbol{\gamma}^T\right]$ and applying the Sherman-Morrison formula cancels the pole at $E = E_0$ algebraically and yields the exact nonsingular representation valid at **every** real energy $E$ (including $E = E_0$):
$$\mathbf{S}(E) = \mathbf{S}^{\text{bg}} + \frac{2i\,\mathbf{w}\mathbf{w}^T}{(E_0 - E) - i\,\boldsymbol{\gamma}^T (\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1}\boldsymbol{\gamma}}, \qquad \mathbf{S}^{\text{bg}} = 2(\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1} - \mathbf{I}, \qquad \mathbf{w} = (\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1}\boldsymbol{\gamma}.$$
Decomposing $(\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1} = \mathbf{M}(\mathbf{I} + i\mathbf{K}^{\text{bg}})$ with real symmetric positive-definite $\mathbf{M} = [\mathbf{I} + (\mathbf{K}^{\text{bg}})^2]^{-1}$ and defining the real dressed reduced-width vector $\tilde{\boldsymbol{\gamma}} = \mathbf{M}^{1/2}\boldsymbol{\gamma}$ gives $\mathbf{w} = (\mathbf{S}^{\text{bg}})^{1/2}\tilde{\boldsymbol{\gamma}}$, the exact energy shift $\Delta_r = \boldsymbol{\gamma}^T \mathbf{M}\mathbf{K}^{\text{bg}}\boldsymbol{\gamma}$, the physical resonance energy $E_r = E_0 + \Delta_r$, and the exact total width $\Gamma_{\text{tot}} = 2\tilde{\boldsymbol{\gamma}}^T\tilde{\boldsymbol{\gamma}} = \sum_{j=1}^M \Gamma_j$ with physical partial widths $\Gamma_j = 2\tilde{\gamma}_j^2$:
$$\mathbf{S}(E) = (\mathbf{S}^{\text{bg}})^{1/2}\left[\mathbf{I} - i\,\frac{2\tilde{\boldsymbol{\gamma}}\tilde{\boldsymbol{\gamma}}^T}{(E - E_r) + i\frac{\Gamma_{\text{tot}}}{2}}\right](\mathbf{S}^{\text{bg}})^{1/2}.$$
Because both $(\mathbf{S}^{\text{bg}})^{1/2}$ and the bracketed resonant factor $\mathbf{S}^{\text{res}}(E)$ are unitary symmetric (since $\mathbf{S}^{\text{res}\dagger}\mathbf{S}^{\text{res}} = \mathbf{I} + \frac{4\tilde{\boldsymbol{\gamma}}\tilde{\boldsymbol{\gamma}}^T}{(E-E_r)^2 + \Gamma_{\text{tot}}^2/4}[-\frac{\Gamma_{\text{tot}}}{2} + \tilde{\boldsymbol{\gamma}}^T\tilde{\boldsymbol{\gamma}}] \equiv \mathbf{I}$), **$\mathbf{S}(E)$ satisfies $\mathbf{S}^\dagger\mathbf{S} = \mathbf{I}$ and $\mathbf{S}^T = \mathbf{S}$ identically at every energy $E$**.

**Exact resonance integrals (diagonal background $\mathbf{K}^{\text{bg}} = \mathrm{diag}(\tan\delta_1^{\text{bg}}, \tan\delta_2^{\text{bg}})$, $M=2$):**
Setting channel 1 = $|2s, \varepsilon_0 L\rangle$ ($\Gamma_1 = \Gamma_{\text{AI}}^{LS}$) and channel 2 = $|2p, \varepsilon_1 d\rangle$ ($\Gamma_2 = \Gamma_{\text{tun}}$, $\Gamma_{\text{tot}}^{LS} = \Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}$), we have $S_{11}(E) = e^{2i\delta_1^{\text{bg}}}[1 - i\Gamma_{\text{AI}}^{LS}/((E-E_r)+i\Gamma_{\text{tot}}^{LS}/2)]$, $S_{22}(E) = e^{2i\delta_2^{\text{bg}}}[1 - i\Gamma_{\text{tun}}/((E-E_r)+i\Gamma_{\text{tot}}^{LS}/2)]$, and $S_{21}(E) = S_{12}(E) = -ie^{i(\delta_1^{\text{bg}}+\delta_2^{\text{bg}})}\frac{\pm\sqrt{\Gamma_{\text{AI}}^{LS}\Gamma_{\text{tun}}}}{(E-E_r)+i\Gamma_{\text{tot}}^{LS}/2}$. Under the isolated constant-width assumption, integrating over $E \in (-\infty, \infty)$ yields four exact results:
1. **True open-channel inelastic excitation / de-excitation probability:**
   $$\int_{-\infty}^{\infty} |S_{21}^{LS}(E)|^2\,dE = \int_{-\infty}^{\infty} \frac{\Gamma_{\text{AI}}^{LS}\,\Gamma_{\text{tun}}}{(E - E_r)^2 + \frac{1}{4}(\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}})^2}\,dE = 2\pi\,\frac{\Gamma_{\text{AI}}^{LS}\,\Gamma_{\text{tun}}}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}} = 2\pi\,\Gamma_{\text{AI}}^{LS}\,B_{\text{tun}}^{LS}, \qquad B_{\text{tun}}^{LS} = \frac{\Gamma_{\text{tun}}}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}}.$$
   Crucially, $|S_{21}^{LS}(E)|^2 \le 4\Gamma_{\text{AI}}^{LS}\Gamma_{\text{tun}}/(\Gamma_{\text{AI}}^{LS}+\Gamma_{\text{tun}})^2 \le 1$ everywhere (whereas 1st-order DW uses $|S_{21}^{\text{1st}}|^2 = \frac{\Gamma_{\text{tun}}\Gamma_{\text{AI}}^{LS}}{(E-E_r)^2 + (\Gamma_{\text{tun}}/2)^2}$, which peaks at $4\Gamma_{\text{AI}}^{LS}/\Gamma_{\text{tun}} > 1$ whenever $\Gamma_{\text{tun}} < 4\Gamma_{\text{AI}}^{LS}$ and puts all $2\pi\Gamma_{\text{AI}}^{LS}$ into inelastic excitation!).
2. **Resonant elastic recapture in channel 1 (autoionization back to $2s + e^-$):**
   $$\int_{-\infty}^{\infty} \left|S_{11}^{LS}(E) - S_{11}^{\text{bg}, LS}\right|^2 dE = 2\pi\,\frac{(\Gamma_{\text{AI}}^{LS})^2}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}} = 2\pi\,\Gamma_{\text{AI}}^{LS}\,(1 - B_{\text{tun}}^{LS}).$$
3. **Total channel-1 resonance formation / lower-state optical-theorem line broadening:**
   $$\int_{-\infty}^{\infty} \left(\left|S_{21}^{LS}(E)\right|^2 + \left|S_{11}^{LS}(E) - S_{11}^{\text{bg}, LS}\right|^2\right) dE = 2\int_{-\infty}^{\infty}\mathrm{Re}\!\left[1 - (S_{11}^{\text{bg}, LS})^* S_{11}^{LS}(E)\right] dE = 2\pi\,\Gamma_{\text{AI}}^{LS} \quad (\text{independent of }\Gamma_{\text{tun}}!).$$
4. **Total channel-2 (upper-state $2p$) resonant broadening (de-excitation + elastic in channel 2):**
   $$\int_{-\infty}^{\infty} \left|S_{22}^{LS}(E) - S_{22}^{\text{bg}, LS}\right|^2 dE = 2\pi\,\frac{\Gamma_{\text{tun}}^2}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}}, \qquad \int_{-\infty}^{\infty}\left(\left|S_{12}^{LS}\right|^2 + \left|S_{22}^{LS} - S_{22}^{\text{bg}, LS}\right|^2\right) dE = 2\pi\,\Gamma_{\text{tun}} \xrightarrow{\Gamma_{\text{tun}} \to 0^+} 0!$$

**Extraction from AA wavefunctions & continuity across $\rho_{\text{PI}}$ with off-diagonal background $K_{12}^{\text{bg}} \neq 0$:**
Using the standing-wave decomposition of $P_{E_1,\ell_1}(r)$ in $V_{\text{AA}}$, the $LS$-coupled AA matrix element $V_{21}^{LS}(E_1) = D_L(E_1) + (-1)^S E_L(E_1)$ (for $2s, L \to 2p, \ell_1$, with $D_L = (-1)^{2L+1}\begin{Bmatrix}0 & L & L \\ \ell_1 & 1 & 1\end{Bmatrix}\langle 0\|C^{(1)}\|1\rangle\langle L\|C^{(1)}\|\ell_1\rangle \mathcal{R}^{(1)}$ and $E_L = (-1)^{2L+\ell_1}\begin{Bmatrix}0 & L & L \\ 1 & \ell_1 & \ell_1\end{Bmatrix}\langle 0\|C^{(\ell_1)}\|\ell_1\rangle\langle L\|C^{(\ell_1)}\|1\rangle \mathcal{R}^{(\ell_1)}$) satisfies $V_{21}^{LS}(E_1) \simeq \sin\delta_{\ell_1}^{\text{res}}(E_1) V_{21}^{LS}(\varepsilon_r) + \cos\delta_{\ell_1}^{\text{res}}(E_1) V_{21}^{\text{bg}, LS}(E_1)$. This directly determines the physical reduced widths $\tilde{\gamma}_1^{LS} = -\pi\sqrt{\Gamma_{\text{tun}}/2}\,V_{21}^{LS}(\varepsilon_r)$ ($\Gamma_{\text{AI}}^{LS} = 2(\tilde{\gamma}_1^{LS})^2 = \pi^2\Gamma_{\text{tun}}|V_{21}^{LS}(\varepsilon_r)|^2$), $\tilde{\gamma}_2 = \sqrt{\Gamma_{\text{tun}}/2}$, and the smooth non-resonant direct coupling $b^{LS}(E_1) = -\pi V_{21}^{\text{bg}, LS}(E_1)$. In the background-phase-removed basis, one single unified real symmetric $K$-matrix spans **both** below-threshold ($\varepsilon_r < 0$, $\tilde{\gamma}_2 = 0$) and above-threshold ($\varepsilon_r > 0$, $\tilde{\gamma}_2 = \sqrt{\Gamma_{\text{tun}}/2} \to 0^+$):
$$\tilde{\mathbf{K}}^{LS}(E_1) = \begin{pmatrix} 0 & b^{LS}(E_1) \\ b^{LS}(E_1) & 0 \end{pmatrix} + \frac{1 + [b^{LS}(E_1)]^2}{\varepsilon_r - E_1}\begin{pmatrix} (\tilde{\gamma}_1^{LS})^2 & \tilde{\gamma}_1^{LS}\tilde{\gamma}_2 \\ \tilde{\gamma}_1^{LS}\tilde{\gamma}_2 & \tilde{\gamma}_2^2 \end{pmatrix} \quad (E_1 > 0), \qquad \tilde{K}_{11}^{LS}(E_1) = \frac{(\tilde{\gamma}_1^{LS})^2}{\varepsilon_r - E_1} \quad (E_1 < 0,\text{ ch. 2 closed}).$$
*(Here $\mathbf{M} = [\mathbf{I} + (\mathbf{K}^{\text{bg}})^2]^{-1} = (1 + [b^{LS}]^2)^{-1}\mathbf{I}$ keeps the dressed partial widths $\Gamma_j = 2\tilde{\gamma}_j^2$ exact while producing the smooth background-coupling resonance shift $\Delta_r = 2 b^{LS}\tilde{\gamma}_1^{LS}\tilde{\gamma}_2$, which vanishes continuously as $\Gamma_{\text{tun}} \to 0^+$.)*
This immediately resolves the **continuity and physical meaning across $\rho_{\text{PI}}$ for both line broadening and population kinetics**:
- **Baranger line broadening (optical theorem):** For the lower state $2s$, the exact unitary identity $|S_{21}^{LS}|^2 + |1 - \tilde{S}_{11}^{LS}|^2 \equiv 2\,\mathrm{Re}(1 - \tilde{S}_{11}^{LS})$ holds at every energy $E_1$, and integrating over the full physical incident-electron range $E_0 = \Delta E + E_1 > 0$ (explicitly retaining the closed-channel $E_1 < 0$ Feshbach wing whenever $\Gamma_{\text{AI}} \gtrsim |\varepsilon_r|$!) guarantees smooth continuity of the total lower-state broadening across $\rho_{\text{PI}}$. For the upper state $2p$, both true de-excitation ($|S_{12}^{LS}|^2 \propto B_{\text{tun}}$) and resonant channel-2 elastic scattering vanish continuously as $O(\Gamma_{\text{tun}}) \to 0^+$ at $\rho_{\text{PI}}^+$, eliminating the discontinuous upward cliff produced by 1st-order DW.
- **Population kinetics (collisional-radiative modeling):** True open-channel excitation ($2s + e^- \to 2p + \text{free } e^-$) and de-excitation ($2p + \text{free } e^- \to 2s + e^-$) are governed solely by $|S_{21}^{LS}|^2$ (proportional to $B_{\text{tun}}^{LS}$ on resonance), NOT by the optical-theorem total! Hence true excitation/de-excitation rates are **individually continuous across $\rho_{\text{PI}}$** (turning on smoothly from zero over $\rho_{\text{PI}} \to \rho_*$ where $\Gamma_{\text{tun}}(\rho_*) = \Gamma_{\text{AI}}$), while resonant elastic recapture ($|1 - \tilde{S}_{11}^{LS}|^2 \propto 1 - B_{\text{tun}}^{LS}$) continuously joins below-threshold Feshbach dielectronic capture ($2s + e^- \to (2p\,3d) \to 2s + e^-$).

In B III $2p - 2s$ HWHM units (verifying exact agreement with Kinney et al. Eqs. 2, 5, 14 and Fig. 5a), the spin- and sublevel-averaged inelastic cross section $\sigma_{2s\to 2p}(k) = \frac{\pi}{k^2 (2 g_{2s})}\sum_{L,S,\ell_1}(2L+1)(2S+1)|S_{21}^{LS}|^2$ ($g_{2s} = 2$) inserts into $w = \frac{1}{2}n_e\langle v(\sigma_{2s\to 2p} + \sigma_{2p\to 2s} + \sigma_{\text{el,diff}})\rangle$ to give the exact HWHM prefactor
$$w_{2s\to 2p} = \frac{n_e \lambda_T^3}{16\pi}\int_0^\infty dE_1\,e^{-(\Delta E + E_1)/T}\sum_{L,S,\ell_1}(2L+1)(2S+1)\left|S_{21}^{LS}(E_1)\right|^2, \qquad w_{2p\to 2s} = \frac{1}{3}e^{\Delta E/T}\,w_{2s\to 2p},$$
which reduces in 1st-order DW ($|S_{21}^{LS}|^2 \to 4\pi^2|V_{21}^{LS}|^2$) to $\frac{\pi}{4}n_e\lambda_T^3\int dE_1 e^{-(\Delta E+E_1)/T}\Sigma$. (For Si $2p \to 3s$ in $L = 2$, $S \in \{0, 1\}$, the identical Sherman-Morrison formula applies to the $3\times 3$ matrix coupling $\{|2p, p\rangle, |2p, f\rangle, |3s, d\rangle\}$ with $\Gamma_{\text{AI}}^S = \Gamma_{\text{AI}, p}^S + \Gamma_{\text{AI}, f}^S$.)

#### 3.3 Degenerate Three-Body Recombination & Wigner Threshold Suppression in Solid-Density Al
For a bound shell $a = 2p$ ($g_{2p} = 6$, ionization energy $I_{2p} = -\varepsilon_{2p}$), the degenerate 3BR rate per $2p$ vacancy ($\tau_{\text{3BR}}^{-1} = \Gamma_{\text{3BR}}$) in our unified AA spectral collision operator (with $\frac{1}{2}$ identical-electron symmetry over recombining electrons $\varepsilon_1, \varepsilon_2 > 0$, $\varepsilon_0 = \varepsilon_1 + \varepsilon_2 + I_{2p}$) is
$$\Gamma_{\text{3BR}} = \frac{\pi}{g_{2p}}\int_0^\infty d\varepsilon_1 \int_0^\infty d\varepsilon_2\,f(\varepsilon_1)f(\varepsilon_2)[1 - f(\varepsilon_0)] \sum_{\ell_0,\ell_1,\ell_2} \Sigma(2p, \varepsilon_0 \ell_0; \varepsilon_1 \ell_1, \varepsilon_2 \ell_2),$$
obeying exact Fermi-Dirac detailed balance $[1 - f(\varepsilon_{2p})]\,\Gamma_{\text{3BR}} = f(\varepsilon_{2p})\,\Gamma_{\text{CI}}$.
In solid-density Al ($T_e \le 13\text{ eV}$), unscreened isolated-ion Coulomb+IPD orbitals exhibit $1/k$ Sommerfeld focusing ($|P_{\varepsilon\ell}^{\text{Coul}}(r \ll 1)|^2 \to \text{const} > 0$ as $\varepsilon \to 0^+$), whereas screened AA orbitals ($V_{\text{AA}}(r)=0$ for $r \ge R_{\text{WS}}$) obey the short-range **Wigner threshold law** $|P_{\varepsilon\ell}^{\text{AA}}(r \ll 1)|^2 \propto \varepsilon^{\ell+1/2} \to 0$. Because 3BR involves the product of **two** low-energy orbitals ($|P_{\varepsilon_1\ell_1} P_{\varepsilon_2\ell_2}|^2$), replacing unscreened Coulomb+IPD continuum waves with self-consistent AA waves strongly suppresses 3BR at $T_e \lesssim \varepsilon_F \approx 8.6\text{ eV}$. Simultaneously, because $\omega = \varepsilon_{1,2} + I_{2p} \ge I_{2p} \approx 55.5\text{--}57.3\text{ eV} \gg \hbar\omega_{pe} \approx 13.0\text{--}14.2\text{ eV}$, $\mathrm{Re}\,\epsilon_e^{\text{RPA}}(q,\omega) \approx 1 - \omega_{pe}^2/\omega^2 < 1$, yielding mild dynamic anti-screening ($+3.8\%$ to $+7.9\%$) rather than static Thomas-Fermi over-suppression ($-24.4\%$ to $-39.7\%$).

### 4. Hybrid Bound-Plus-Contour INFERNO Algorithm

To eliminate $O(0.5\text{ electron})$ contour-quadrature errors on deep core poles, we place an energy cut $E_{\text{cut}} < 0$ inside the deep core-valence gap (verified $> 0.25\text{ Ha}$ from every bound eigenvalue) and invoke Cauchy's residue theorem:
$$n(r) = n_0(\mu, T) + \sum_{\varepsilon_{n\ell} < E_{\text{cut}}} \frac{2(2\ell+1)}{4\pi r^2}\,f(\varepsilon_{n\ell})\,P_{n\ell}(r)^2 + \frac{1}{\pi}\mathrm{Im}\int_{\mathcal{C}_{[E_{\text{cut}}, E_{\max}]}} f(z)\,\Delta\mathcal{G}(r; z)\,dz - 2T\sum_{m=1}^{N_{\text{mat}}} \mathrm{Re}\,\Delta\mathcal{G}(r; z_m)\,\mathbf{1}_{E_{\text{cut}} < \mu < E_{\max}},$$
where $\Delta\mathcal{G}(r; z) = \sum_{\ell=0}^{\ell_{\max}} \frac{2(2\ell+1)}{4\pi r^2}[G_\ell(r,r;z) - G_\ell^{(0)}(r,r;z)]$ and $z_m = \mu + i(2m-1)\pi T$. Deep core poles are summed analytically via Lommel-normalized bound eigenstates while shallow bound states, threshold crossings, and continuum resonances are integrated smoothly on $\mathcal{C}_{[E_{\text{cut}}, E_{\max}]}$ (verified Cauchy-invariant to $2.86\times 10^{-9}$ electrons).

## Verification

All analytical identities, resonance-pole $K$-matrix unitarity and integral proofs, DFT average-atom benchmarks, unitary crossover continuity tests, total B III AA line width calculations across the $n = 6, 4, 3$ thresholds, dynamic RPA calculations, solid-density Al 3BR lifetimes, and numerical convergence audits are implemented in `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; runtime `10.9 s` parallel on 8 workers, `55.0 s` single-core with `VERIFY_WORKERS=1`; exit code `0`; zero warnings).

### Summary Tables of Verified Quantitative Results

#### Table 1: Mathematical Identities, Corrected Resonance-Pole $K$-Matrix & Cauchy Invariance (Check 0)
| Identity / Numerical Check | Result / Error | Status |
|---|---|---|
| Racah $3j$/$6j$ exchange-interference vs. brute-force $m$-sum | $7.11 \times 10^{-15}$ | PASS |
| $O(N)$ Yukawa recurrence vs. $O(N^2)$ integral | $1.41 \times 10^{-16}$ | PASS |
| Milne Coulomb asymptotic normalization vs. Sommerfeld $s$-wave | $1.76 \times 10^{-5}$ ($A_{\text{std}} = 1.2\times 10^{-5}$) | PASS |
| Shifted Breit-Wigner elastic integral identity $\int \sin^2(\delta_2-\delta_1)\,d\varepsilon$ | $7.03 \times 10^{-10}$ | PASS |
| $J_L$-resolved monopole + quadrupole sum rules ($\ell = 0 \dots 7$) | $1.67 \times 10^{-16}$ | PASS |
| Resonance-pole $K$-matrix at $\Gamma_{\text{tun}}=0.001, \Gamma_{\text{AI}}=0.5, \Delta E=0.01$ | $|S_{21}|^2 = 0.007955$ (exact BW $0.007955$; old broken $K_{11}=K_{22}=0$ gave $0.987927$) | PASS |
| Pole $K$-matrix unitarity $\|\mathbf{S}^\dagger\mathbf{S}-\mathbf{I}\|_\infty$, symmetry & Sherman-Morrison | $1.33 \times 10^{-15}$ (SM vs. direct $2.90 \times 10^{-15}$) | PASS |
| Pole $K$-matrix integrals ($\delta^{\text{bg}} = (0,0)$ and $(+0.43, -0.71)$) | $\int|S_{21}|^2 = 0.006271$, $\int|S_{11}-S_{11}^{\text{bg}}|^2 = 3.135320$, ch.1 sum $= 3.141591$ ($2\pi\Gamma_{\text{AI}} = 3.141593$), ch.2 sum $= 0.006283$ ($2\pi\Gamma_{\text{tun}} = 0.006283$; old broken sum was $0.140347$) | PASS |
| Hybrid INFERNO Cauchy invariance ($E_{\text{cut}} = -2.0$ vs. $-3.0\text{ Ha}$) | $2.86 \times 10^{-9}$ (quad err $2.75\times 10^{-9}$) | PASS |

#### Table 2: Benchmark 1 — INFERNO Silicon ($Z=14, T=5\text{ eV}$, Piron arXiv:2311.15418)
**Benchmarks 1A & 1B (CE $\leftrightarrow$ CI, disjoint scattered window $[0.03, 1.8]\text{ Ha}$, detailed balance $\le 3.5\times 10^{-16}$):**

| Transition & Regime | $\rho$ (g/cm$^3$) | State Status | $K_{\text{CE}}$ | $K_{\text{CI}}$ | Unified Sum | DB Error |
|---|---|---|---|---|---|---|
| **1A: $3p \to 3d$ ($\ell=2$)** | 0.0750 | bound $-0.1926\text{ eV}$ ($f_{\text{in}}=0.979$) | 3.4825 | 0.0494 | 3.5319 | $1.8\times 10^{-16}$ |
| | 0.0785 | bound $-0.0669\text{ eV}$ ($f_{\text{in}}=0.968$) | 3.5096 | 0.0744 | 3.5841 | $3.5\times 10^{-16}$ |
| | 0.0800 | bound $-0.0156\text{ eV}$ ($f_{\text{in}}=0.961$) | 3.5119 | 0.0943 | 3.6062 | $1.7\times 10^{-16}$ |
| | 0.0815 | RES $+0.0340\text{ eV}$, $\Gamma=0.00011\text{ eV}$ | 0.0000 | 3.6649 | 3.6649 | $1.6\times 10^{-16}$ |
| | 0.0840 | RES $+0.1130\text{ eV}$, $\Gamma=0.00202\text{ eV}$ | 0.0000 | 3.6887 | 3.6887 | $1.6\times 10^{-16}$ |
| **1B: $3p \to 4s$ ($\ell=0$)** | 0.1200 | bound $-0.0953\text{ eV}$ ($f_{\text{in}}=0.531$) | 0.2714 | 0.1351 | 0.4065 | $1.3\times 10^{-16}$ |
| | 0.1350 | bound $-0.0191\text{ eV}$ ($f_{\text{in}}=0.274$) | 0.1507 | 0.2290 | 0.3797 | $2.5\times 10^{-16}$ |
| | 0.1400 | bound $-0.0067\text{ eV}$ ($f_{\text{in}}=0.170$) | 0.0998 | 0.2831 | 0.3829 | $0.0\times 10^{0}$ |
| | 0.1460 | bound $-0.0002\text{ eV}$ ($f_{\text{in}}=0.033$) | 0.0203 | 0.3535 | 0.3737 | $1.2\times 10^{-16}$ |
| | 0.1500 | VIRTUAL $a_s = -120.1\,a_0$ | 0.0000 | 0.3591 | 0.3591 | $1.2\times 10^{-16}$ |
| | 0.1650 | VIRTUAL $a_s = -15.0\,a_0$ | 0.0000 | 0.3170 | 0.3170 | $1.2\times 10^{-16}$ |

Si threshold diagnostics: Levinson background-free $\delta_2(0^+)$ drop $= -0.9963\pi$; $3d$ resonance phase rise $= +0.9556\pi$; at $\rho = 0.100\text{ g/cm}^3$ the $3d$ resonance sits at $E_r = 0.548\text{ eV}$, $\Gamma = 0.0786\text{ eV}$ (cf. Piron Fig. 23b $\sim 0.7\text{ eV}$ in relativistic Dirac-Slater INFERNO). IPD-truncated $3p \to 3d$ suffers a **$-97.4\%$** drop vs. **$1.63\%$** unified change; $\ell = 0$ Si $3p \to 4s$ $K_{\text{CI}}^{(s)}$ is individually continuous to **$1.58\%$**.

**Benchmark 1C (Si $2p \to 3s$ across $3d$ PI — Direct $3\times 3$ $LS$-Coupled Unitary $K$-Matrix on $\{2p+p, 2p+f, 3s+d\}$ for $^1D^e, ^3D^e$, unitarity err $= 1.4\times 10^{-15}$):**

| $\rho$ (g/cm$^3$) | $3d$ Status | 1st-DW `DW_CE` (peak $|S|^2$) | Unitary `U_EX` | Unitary `U_RECAP` | Unitary `U_TOT` | $\Gamma_{\text{AI}}(^1D^e, ^3D^e)$ (eV) |
|---|---|---|---|---|---|---|
| 0.0785 | BND $-0.0669\text{ eV}$ | $4.2495\times 10^{-3}$ ($2.7\times 10^{-3}$) | $4.2465\times 10^{-3}$ | $5.6027\times 10^{-2}$ | $6.0274\times 10^{-2}$ | $(0.00428, 0.00061)$ |
| 0.0800 | BND $-0.0156\text{ eV}$ | $4.6073\times 10^{-3}$ ($2.7\times 10^{-3}$) | $4.6039\times 10^{-3}$ | $5.3978\times 10^{-2}$ | $5.8582\times 10^{-2}$ | $(0.00419, 0.00060)$ |
| 0.0815 | RES $+0.0340$, $\Gamma_t=0.00011\text{ eV}$ | $5.7231\times 10^{-2}$ ($1.5\times 10^{2}$) | $8.5447\times 10^{-3}$ | $4.8860\times 10^{-2}$ | $5.7405\times 10^{-2}$ | $(0.00409, 0.00059)$ |
| 0.0840 | RES $+0.1129$, $\Gamma_t=0.00202\text{ eV}$ | $5.5189\times 10^{-2}$ ($7.8\times 10^{0}$) | $2.9170\times 10^{-2}$ | $2.6139\times 10^{-2}$ | $5.5309\times 10^{-2}$ | $(0.00394, 0.00057)$ |

1st-order DW jumps **$12.42\times$** discontinuously (violating unitarity with peak $|S|^2 = 1.5\times 10^2$), whereas unitary `U_EX` turns on smoothly, `U_RECAP` declines smoothly, and `U_TOT` is continuous to **$2.01\%$**.

#### Table 3: Benchmark 2 — Frozen-Core B III ($T=10\text{ eV}$, Kinney et al. arXiv:2602.22064)
- **Bound-state calibration & potential-jump audit (2A):** $1s$ shifts from $-226.47\text{ eV}$ ($\rho = 10^{-4}\text{ g/cm}^3$) to $-190.26\text{ eV}$ ($\rho = 0.40\text{ g/cm}^3$), matching arXiv:2602.22064 ($-227$ to $-191\text{ eV}$). Strict frozen-core ($f_{n\ge 2}=0, f(\varepsilon>0)=f_{\text{FD}}$) suffers an unphysical potential jump across $\rho_{\text{PI}}(3d)$ ($\rho = 0.047 \to 0.050$: $\Delta\mu = -0.42\text{ eV}$, $\Delta\varepsilon_{2p} = +0.878\text{ eV}$), eliminated by spectator-continuous $f_{\text{FD}}$ for $n\ge 3$ ($f_{2s}=f_{2p}=0$: $\Delta\mu = +0.66\text{ eV}$, $\Delta\varepsilon_{2p} = +0.323\text{ eV}$).
- **Elastic resonance unitarity breakdown (2B):**

| $\rho$ (g/cm$^3$) | $E_r$ (eV) | $\Gamma_{\text{tun}}$ (eV) | $\Delta\varepsilon_r$ (eV) | $\max(\Delta\delta^{\text{1st}})^2$ | Numerical $I_{\text{1st}}/I_{\text{ex}}$ | Analytic $1+(\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ |
|---|---|---|---|---|---|---|
| 0.0455 | 0.0544 | 0.00037 | $+0.01885$ | $1.02 \times 10^4$ | $2376.41\times$ | $2552.89\times$ |
| 0.0490 | 0.2767 | 0.01807 | $+0.01683$ | $3.56 \times 10^0$ | $1.88\times$ | $1.87\times$ |
| 0.0580 | 0.7658 | 0.17359 | $+0.01387$ | $3.02 \times 10^{-2}$ | $1.01\times$ | $1.01\times$ |

- **Direct unitary $2\times 2$ $LS$ $K$-matrix applied to B III $2s \leftrightarrow 2p$ $d$-wave across $3d$ PI (2C, exact HWHM prefactor $\frac{n_e\lambda_T^3}{16\pi}$, $E_1 \in [-\Delta E, 0.35\text{ Ha}]$, unitarity err $= 2.6\times 10^{-15}$):**
  At $\rho = 0.0445\text{ g/cm}^3$, $LS$-resolved autoionization widths are $\Gamma_{\text{AI}}(^1P^o)=0.1662\text{ eV}$, $^3P^o=0.1292\text{ eV}$, $^1F^o=0.9976\text{ eV}$, $^3F^o=0.5784\text{ eV}$ (LS sum err $< 10^{-13}$).

| $\rho$ (g/cm$^3$) | $3d$ Status | 1st-DW `DW_CE` (pk $|S|^2$) | Unitary `U_EX` (eV) | Unitary `U_RECAP` ($>0 / <0$, eV) | Unitary `U_TOT` (eV) | Unitary `U_2p2s` (eV) | $\bar{B}_{\text{tun}}$ |
|---|---|---|---|---|---|---|---|
| 0.0400 | BND $-0.3598\text{ eV}$ | 0.04014 ($5.6\times 10^{-1}$) | 0.03435 | 0.12051 ($0.0275 / 0.0930$) | 0.15486 | 0.01943 | 0.000 |
| 0.0445 | BND $-0.0147\text{ eV}$ | 0.04870 ($5.6\times 10^{-1}$) | 0.04047 | 0.11860 ($0.0554 / 0.0632$) | 0.15908 | 0.02292 | 0.000 |
| 0.0450 | RES $+0.0203$, $\Gamma_t=0.00003$ | 0.16926 ($1.2\times 10^{5}$) | 0.04135 | 0.11753 ($0.0600 / 0.0575$) | 0.15888 | 0.02342 | 0.000 |
| 0.0460 | RES $+0.0879$, $\Gamma_t=0.00120$ | 0.16985 ($3.2\times 10^{3}$) | 0.04333 | 0.11532 ($0.0675 / 0.0478$) | 0.15865 | 0.02455 | 0.002 |
| 0.0480 | RES $+0.2157$, $\Gamma_t=0.01016$ | 0.17202 ($3.6\times 10^{2}$) | 0.04809 | 0.11156 ($0.0769 / 0.0346$) | 0.15965 | 0.02726 | 0.021 |
| 0.0530 | RES $+0.5053$, $\Gamma_t=0.07029$ | 0.17735 ($4.8\times 10^{1}$) | 0.06308 | 0.10276 ($0.0831 / 0.0196$) | 0.16585 | 0.03579 | 0.137 |
| 0.0620 | RES $+0.9596$, $\Gamma_t=0.27981$ | 0.18615 ($1.2\times 10^{1}$) | 0.08981 | 0.08787 ($0.0760 / 0.0118$) | 0.17768 | 0.05103 | 0.394 |
| 0.0680 | RES $+1.2325$, $\Gamma_t=0.46982$ | 0.19150 ($7.1\times 10^{0}$) | 0.10417 | 0.08071 ($0.0706 / 0.0101$) | 0.18488 | 0.05925 | 0.520 |

1st-order DW jumps **$3.48\times$** discontinuously at threshold (`pk |S21|^2 = 1.2e+05`), whereas every unitary quantity is continuous across $\rho_{\text{PI}}(3d)$: `U_EX` ($2.17\%$), `U_RECAP` ($0.91\%$), and `U_TOT` (**$0.12\%$**).

- **Dynamic electron RPA vs. static screening (2D):**

| $\rho$ (g/cm$^3$) | $\Delta E_{2p,2s}$ (eV) | $\hbar\omega_{pe}$ (eV) | Dynamic RPA / Bare | Static TF / Bare | Static Total-Debye / Bare |
|---|---|---|---|---|---|
| 0.001 | 5.02 | 0.48 | 0.999 | 0.983 | 0.932 |
| 0.010 | 5.17 | 1.52 | 0.983 | 0.889 | 0.648 |
| 0.045 | 5.30 | 3.22 | 0.918 | 0.699 | 0.344 |
| 0.100 | 5.38 | 4.80 | 0.757 | 0.564 | 0.211 |
| 0.200 | 5.47 | 6.79 | 0.509 | 0.399 | 0.110 |
| 0.400 | 5.57 | 9.60 | 0.272 | 0.209 | 0.042 |

- **Total B III $2p - 2s$ AA line width vs. density across the $n = 6, 4, \text{ and } 3$ pressure-ionization thresholds (2E, $\ell_{\max} = 11$, all $2s\leftrightarrow 2p$, monopole+quadrupole elastic, and energy-dependent Feshbach DC channels; bare $\hat{V}$):**

| $\rho$ (g/cm$^3$) | Threshold | $w_{\text{Coul}}$ (eV) | `KinIn/C` | `KinTot/C` | `UniNoDC/C` | `UniFull/C` | $w_{2s\to 2p}^{(U)}$ | $w_{\text{recap}}^{(U)}$ | $w_{2p\to 2s}^{(U)}$ | $w_{\text{el}}^{(U)}$ |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0005 | pre-$n=6$ | 0.0061 | 1.022 | 1.022 | 0.905 | 1.343 | 0.0033 | 0.0027 | 0.0018 | 0.0004 |
| 0.0008 | $n=6$ ($6h$) | 0.0097 | 1.017 | 11311.622 | 0.882 | 1.307 | 0.0052 | 0.0041 | 0.0028 | 0.0006 |
| 0.0010 | $n=6$ peak | 0.0122 | 1.049 | 1.137 | 0.909 | 1.332 | 0.0065 | 0.0052 | 0.0036 | 0.0009 |
| 0.0014 | post-$n=6$ | 0.0171 | 1.008 | 1.008 | 0.883 | 1.251 | 0.0090 | 0.0063 | 0.0050 | 0.0011 |
| 0.0060 | pre-$n=4$ | 0.0738 | 0.945 | 0.946 | 0.808 | 1.010 | 0.0355 | 0.0149 | 0.0198 | 0.0044 |
| 0.0080 | pre-$n=4$ | 0.0985 | 0.910 | 0.909 | 0.783 | 0.983 | 0.0459 | 0.0196 | 0.0256 | 0.0056 |
| 0.0100 | $n=4$ ($4d,4f$) | 0.1234 | 1.098 | 4.238 | 0.846 | 1.154 | 0.0593 | 0.0381 | 0.0332 | 0.0119 |
| 0.0130 | $n=4$ ($4p$) | 0.1608 | 1.035 | 1.042 | 0.846 | 1.245 | 0.0781 | 0.0641 | 0.0438 | 0.0142 |
| 0.0200 | post-$n=4$ | 0.2482 | 0.933 | 0.937 | 0.764 | 1.191 | 0.1117 | 0.1060 | 0.0628 | 0.0152 |
| 0.0350 | pre-$n=3$ | 0.4369 | 0.810 | 0.811 | 0.672 | 0.994 | 0.1742 | 0.1408 | 0.0985 | 0.0207 |
| 0.0445 | pre-$3d$ | 0.5576 | 0.777 | 0.775 | 0.656 | 0.927 | 0.2172 | 0.1510 | 0.1230 | 0.0258 |
| 0.0460 | post-$3d$ | 0.5767 | 0.777 | 0.773 | 0.653 | 0.937 | 0.2231 | 0.1637 | 0.1264 | 0.0274 |
| 0.0520 | $n=3$ ($3d$) | 0.6573 | 1.133 | 2.408 | 0.698 | 0.953 | 0.2588 | 0.1677 | 0.1468 | 0.0534 |
| 0.0640 | $n=3$ ($\rho_*$) | 0.8123 | 1.077 | 1.145 | 0.756 | 0.945 | 0.3323 | 0.1531 | 0.1889 | 0.0932 |
| 0.0800 | $n=3$ ($3p$) | 1.0205 | 1.014 | 1.041 | 0.758 | 0.897 | 0.4173 | 0.1417 | 0.2377 | 0.1182 |
| 0.1200 | $n=3$ ($3s$) | 1.5462 | 0.858 | 0.860 | 0.658 | 0.701 | 0.5853 | 0.0658 | 0.3350 | 0.0971 |
| 0.2000 | high-$\rho$ | 2.6293 | 0.716 | 0.716 | 0.566 | 0.592 | 0.8851 | 0.0700 | 0.5098 | 0.0930 |
| 0.4000 | high-$\rho$ | 5.6448 | 0.567 | 0.566 | 0.469 | 0.486 | 1.6129 | 0.0944 | 0.9380 | 0.0977 |

*(Columns: `KinIn/C` = Kinney 1st-DW inelastic + unitary elastic; `KinTot/C` = full 1st-DW with adaptively resolved elastic quadrupole/monopole; `UniNoDC/C` = unitary open-channel $2s\leftrightarrow 2p$ + unitary elastic without DC; `UniFull/C` = full unitary Baranger with energy-dependent below-threshold Feshbach DC + resonant recapture. Values of `UniFull/C > 1` at low density $\rho \le 0.0014\text{ g/cm}^3$ reflect physical below-threshold Feshbach DC resonances $(2p\,n\ell)$ for $n \ge 4$ included in `UniFull` but absent from Kinney et al.'s non-resonant Coulomb reference $w_{\text{Coul}}$. Note `strict_fc` ionizes $3d$ around $0.0485\text{ g/cm}^3$ vs. $0.0448\text{ g/cm}^3$ in `smooth_n3`.)*

#### Table 4: Benchmark 3 — Solid-Density Aluminum ($\rho = 2.7\text{ g/cm}^3$, Ansia et al. arXiv:2607.00875)
| $T_e$ (eV) | $\mu$ (eV) | $I_{2p}$ (eV) | $\hbar\omega_{pe}$ (eV) | $\tau_{\text{Coul}(Z4)+\text{IPD}}$ (fs) | $\tau_{\text{Coul}(Z3)+\text{IPD}}$ (fs) | $\tau_{\text{AA bare}}$ (fs) | $\tau_{\text{AA+DynRPA}}$ (fs) | Supp. vs. $Z4$ | RPA/Bare | TF/Bare | DB Error |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.0 | $+8.59$ | 55.63 | 12.99 | 5.14 | 5.52 | 49.12 | 45.54 | $8.86\times$ | 1.079 | 0.603 | $2.7\times 10^{-15}$ |
| 5.0 | $+6.48$ | 55.47 | 13.29 | 6.76 | 7.08 | 46.55 | 43.75 | $6.47\times$ | 1.064 | 0.656 | $2.1\times 10^{-15}$ |
| 10.0 | $-0.65$ | 55.53 | 13.83 | 10.02 | 10.10 | 45.44 | 43.45 | $4.34\times$ | 1.046 | 0.726 | $1.9\times 10^{-16}$ |
| 13.0 | $-6.15$ | 57.25 | 14.24 | 11.91 | 11.84 | 43.77 | 42.16 | $3.54\times$ | 1.038 | 0.756 | $3.2\times 10^{-16}$ |

#### Table 5: Numerical Convergence Audit (Check 4)
- **Si radial grid ($N_r = 280$ vs. $420$ at $\rho = 0.0800\text{ g/cm}^3$):** $\varepsilon_{3d} = -0.015622$ vs. $-0.015578\text{ eV}$ (diff $= 4.40\times 10^{-5}\text{ eV}$).
- **B III dynamic RPA ($N_q = 160, R_{\text{ext}} = 80\,a_0$ vs. $N_q = 220, R_{\text{ext}} = 110\,a_0$ at $\rho = 0.40\text{ g/cm}^3$):** $0.2715$ vs. $0.2712$ (rel diff $= 0.10\%$).
- **B III total unitary line width partial-wave cutoff ($\ell_{\max} = 11$ vs. $14$ at $\rho = 0.052\text{ g/cm}^3$):** $0.6267$ vs. $0.6344\text{ eV}$ (rel diff $= 1.22\%$).
- **Al $2p$ 3BR at $T = 5\text{ eV}$ ($(\ell_{\max,e}, \ell_{\max,0}, N_E) = (4, 7, 12)$ vs. $(5, 8, 14)$):** $\tau_{\text{AA+DynRPA}} = 43.75 \to 43.75\text{ fs}$ ($0.00\%$), $\tau_{\text{Coul}(Z4)} = 6.76 \to 6.60\text{ fs}$ ($2.53\%$).

### Verbatim Output of `verify.py`

```text
==============================================================================
CHECK 0: Mathematical Identities, Resonance-Pole K-Matrix & Cauchy Invariance
==============================================================================
  Racah 3j/6j exchange-interference max err : 7.11e-15  [PASS]
  O(N) Yukawa recurrence rel err            : 1.41e-16  [PASS]
  Milne Coulomb Sommerfeld norm rel err     : 1.76e-05 (A_std=1.2e-05) [PASS]
  Shifted Breit-Wigner elastic identity err : 7.03e-10  [PASS]
  J_L monopole+quadrupole sum rules err     : 1.67e-16  [PASS]
  Resonance-pole K-matrix (Gt=0.001, Gai=0.5, dE=0.01):
    |S21|^2: pole-K=0.007955 vs exact BW=0.007955 (old broken K11=K22=0 gave 0.987927)
    Unitarity & symmetry max err            : 1.33e-15 (SM vs direct err=2.90e-15) [PASS]
    Integrals bg=(+0.00,+0.00): int|S21|^2=0.006271, int|S11-S11bg|^2=3.135320, ch1_sum=3.141591 (2pi*Gai=3.141593), ch2_sum=0.006283 (2pi*Gt=0.006283)
    Integrals bg=(+0.43,-0.71): int|S21|^2=0.006271, int|S11-S11bg|^2=3.135320, ch1_sum=3.141591 (2pi*Gai=3.141593), ch2_sum=0.006283 (2pi*Gt=0.006283)
    (Contrast: old broken K11=K22=0 integral sum was 0.140347, dependent on Gt)
  Hybrid INFERNO Cauchy invariance (E_cut)  : 2.86e-09 (quad err=2.75e-09) [PASS]

==============================================================================
BENCHMARK 1 (Piron arXiv:2311.15418): INFERNO Silicon (Z=14, T=5 eV)
==============================================================================

--- 1A: Si 3p -> 3d (CE) <-> 3p -> eps d (CI) [l=2 shape resonance] ---
  rho=0.0750 | 3d: bound E=-0.1926 eV (fin=0.979)     | K_CE=3.4825 | K_CI(d)=0.0494 | SUM=3.5319 | DB=1.8e-16
  rho=0.0785 | 3d: bound E=-0.0669 eV (fin=0.968)     | K_CE=3.5096 | K_CI(d)=0.0744 | SUM=3.5841 | DB=3.5e-16
  rho=0.0800 | 3d: bound E=-0.0156 eV (fin=0.961)     | K_CE=3.5119 | K_CI(d)=0.0943 | SUM=3.6062 | DB=1.7e-16
  rho=0.0815 | 3d: RES E=+0.0340, G=0.00011 eV        | K_CE=0.0000 | K_CI(d)=3.6649 | SUM=3.6649 | DB=1.6e-16
  rho=0.0840 | 3d: RES E=+0.1130, G=0.00202 eV        | K_CE=0.0000 | K_CI(d)=3.6887 | SUM=3.6887 | DB=1.6e-16
  --> Levinson delta_2(0+) drop (bg-free): -0.9963*pi | 3d resonance phase rise: +0.9556*pi | rho=0.100 3d RES E_r=0.548 eV, G=0.0786 eV
  --> IPD-truncated discontinuity: -97.4% drop | Unified (CE+CI) jump across threshold: 1.63% [PASS]

--- 1B: Si 3p -> 4s (CE) <-> 3p -> eps s (CI) [l=0 anti-bound/virtual dichotomy] ---
  rho=0.1200 | 4s: bound E=-0.0953 eV (fin=0.531)     | K_CE=0.2714 | K_CI(s)=0.1351 | SUM=0.4065 | DB=1.3e-16
  rho=0.1350 | 4s: bound E=-0.0191 eV (fin=0.274)     | K_CE=0.1507 | K_CI(s)=0.2290 | SUM=0.3797 | DB=2.5e-16
  rho=0.1400 | 4s: bound E=-0.0067 eV (fin=0.170)     | K_CE=0.0998 | K_CI(s)=0.2831 | SUM=0.3829 | DB=0.0e+00
  rho=0.1460 | 4s: bound E=-0.0002 eV (fin=0.033)     | K_CE=0.0203 | K_CI(s)=0.3535 | SUM=0.3737 | DB=1.2e-16
  rho=0.1500 | 4s: VIRTUAL a_s= -120.1 a0             | K_CE=0.0000 | K_CI(s)=0.3591 | SUM=0.3591 | DB=1.2e-16
  rho=0.1650 | 4s: VIRTUAL a_s=  -15.0 a0             | K_CE=0.0000 | K_CI(s)=0.3170 | SUM=0.3170 | DB=1.2e-16
  --> l=0 K_CE vanishes smoothly (0.2714 -> 0.0203 -> 0), K_CI(s) individually continuous (1.58%) [PASS]

--- 1C: Si 2p -> 3s across 3d PI (3x3 LS Unitary K-Matrix: {2p+p, 2p+f, 3s+d}, 1D^e & 3D^e) ---
  rho=0.0785 | 3d BND E=-0.0669 eV         | DW_CE=4.2495e-03 (pk=2.7e-03) | U_EX=4.2465e-03 | U_RECAP=5.6027e-02 | U_TOT=6.0274e-02 | Gai(1D,3D)=(0.00428,0.00061) eV
  rho=0.0800 | 3d BND E=-0.0156 eV         | DW_CE=4.6073e-03 (pk=2.7e-03) | U_EX=4.6039e-03 | U_RECAP=5.3978e-02 | U_TOT=5.8582e-02 | Gai(1D,3D)=(0.00419,0.00060) eV
  rho=0.0815 | 3d RES E=+0.0340,Gt=0.00011 | DW_CE=5.7231e-02 (pk=1.5e+02) | U_EX=8.5447e-03 | U_RECAP=4.8860e-02 | U_TOT=5.7405e-02 | Gai(1D,3D)=(0.00409,0.00059) eV
  rho=0.0840 | 3d RES E=+0.1129,Gt=0.00202 | DW_CE=5.5189e-02 (pk=7.8e+00) | U_EX=2.9170e-02 | U_RECAP=2.6139e-02 | U_TOT=5.5309e-02 | Gai(1D,3D)=(0.00394,0.00057) eV
  --> 1st-DW jumps 12.42x (violating unitarity) | Unitary U_EX rises smoothly (4.60e-03->8.54e-03->2.92e-02) | U_TOT jump: 2.01% | unit_err=1.4e-15 [PASS]

==============================================================================
BENCHMARK 2 (Kinney et al. arXiv:2602.22064): Frozen-Core B III (T=10 eV)
==============================================================================

--- 2A: B III 1s binding energy: -226.47 eV (1e-4 g/cc) to -190.26 eV (0.4 g/cc) [2602.22064: -227 to -191 eV, PASS] ---
  Strict frozen-core (f_n>=2=0) across 3d PI (0.047->0.050): dmu=-0.42 eV (unphysical backward jump!), dE_2p=+0.878 eV
  Spectator-continuous (f_2s,2p=0) across 3d PI (0.044->0.047): dmu=+0.66 eV (smooth), dE_2p=+0.323 eV [PASS]

--- 2B: Elastic Resonance Unitarity Breakdown: 1st-DW vs Exact Unitary Baranger ---
  rho=0.0455 (3d): E_r=0.0544, G_tun=0.00037, dE_r=+0.01885 eV | max(d1st^2)=1.02e+04 | I_1st/I_ex=2376.41x (analytic=2552.89x)
  rho=0.0490 (3d): E_r=0.2767, G_tun=0.01807, dE_r=+0.01683 eV | max(d1st^2)=3.56e+00 | I_1st/I_ex=1.88x (analytic=1.87x)
  rho=0.0580 (3d): E_r=0.7658, G_tun=0.17359, dE_r=+0.01387 eV | max(d1st^2)=3.02e-02 | I_1st/I_ex=1.01x (analytic=1.01x)

--- 2C: B III 2s<->2p (d-wave, L=1,3) across 3d PI: Direct Unitary LS K-Matrix (exact HWHM pi/4) ---
  rho=0.0400 | 3d BND E=-0.3598 eV         | DW_CE=0.04014 (pk=5.6e-01) | U_EX=0.03435 | U_RECAP=0.12051 (>0:0.0275,<0:0.0930) | U_TOT=0.15486 | U_2p2s=0.01943 eV | B_tun=0.000
  [LS Exact Autoionization Widths at rho=0.0445: 1P^o=0.1662, 3P^o=0.1292, 1F^o=0.9976, 3F^o=0.5784 eV; LS sum err < 1e-13, PASS]
  rho=0.0445 | 3d BND E=-0.0147 eV         | DW_CE=0.04870 (pk=5.6e-01) | U_EX=0.04047 | U_RECAP=0.11860 (>0:0.0554,<0:0.0632) | U_TOT=0.15908 | U_2p2s=0.02292 eV | B_tun=0.000
  rho=0.0450 | 3d RES E=+0.0203,Gt=0.00003 | DW_CE=0.16926 (pk=1.2e+05) | U_EX=0.04135 | U_RECAP=0.11753 (>0:0.0600,<0:0.0575) | U_TOT=0.15888 | U_2p2s=0.02342 eV | B_tun=0.000
  rho=0.0460 | 3d RES E=+0.0879,Gt=0.00120 | DW_CE=0.16985 (pk=3.2e+03) | U_EX=0.04333 | U_RECAP=0.11532 (>0:0.0675,<0:0.0478) | U_TOT=0.15865 | U_2p2s=0.02455 eV | B_tun=0.002
  rho=0.0480 | 3d RES E=+0.2157,Gt=0.01016 | DW_CE=0.17202 (pk=3.6e+02) | U_EX=0.04809 | U_RECAP=0.11156 (>0:0.0769,<0:0.0346) | U_TOT=0.15965 | U_2p2s=0.02726 eV | B_tun=0.021
  rho=0.0530 | 3d RES E=+0.5053,Gt=0.07029 | DW_CE=0.17735 (pk=4.8e+01) | U_EX=0.06308 | U_RECAP=0.10276 (>0:0.0831,<0:0.0196) | U_TOT=0.16585 | U_2p2s=0.03579 eV | B_tun=0.137
  rho=0.0620 | 3d RES E=+0.9596,Gt=0.27981 | DW_CE=0.18615 (pk=1.2e+01) | U_EX=0.08981 | U_RECAP=0.08787 (>0:0.0760,<0:0.0118) | U_TOT=0.17768 | U_2p2s=0.05103 eV | B_tun=0.394
  rho=0.0680 | 3d RES E=+1.2325,Gt=0.46982 | DW_CE=0.19150 (pk=7.1e+00) | U_EX=0.10417 | U_RECAP=0.08071 (>0:0.0706,<0:0.0101) | U_TOT=0.18488 | U_2p2s=0.05925 eV | B_tun=0.520
  --> 1st-DW jumps 3.48x (max|S21|^2=1.2e+05) | Unitary jumps: U_EX=2.17%, U_RECAP=0.91%, U_TOT=0.12% | unit_err=2.6e-15 [PASS]

--- 2D: B III 2s->2p Dynamic RPA vs Static TF vs Static Total-Debye (Nq=160, R_ext=80 a0) ---
  rho=0.001 (dE=5.02, w_pe=0.48 eV): RPA/Bare=0.999 | StatTF/Bare=0.983 | StatTotDeb/Bare=0.932
  rho=0.010 (dE=5.17, w_pe=1.52 eV): RPA/Bare=0.983 | StatTF/Bare=0.889 | StatTotDeb/Bare=0.648
  rho=0.045 (dE=5.30, w_pe=3.22 eV): RPA/Bare=0.918 | StatTF/Bare=0.699 | StatTotDeb/Bare=0.344
  rho=0.100 (dE=5.38, w_pe=4.80 eV): RPA/Bare=0.757 | StatTF/Bare=0.564 | StatTotDeb/Bare=0.211
  rho=0.200 (dE=5.47, w_pe=6.79 eV): RPA/Bare=0.509 | StatTF/Bare=0.399 | StatTotDeb/Bare=0.110
  rho=0.400 (dE=5.57, w_pe=9.60 eV): RPA/Bare=0.272 | StatTF/Bare=0.209 | StatTotDeb/Bare=0.042

--- 2E: Total B III 2p-2s AA Line Width Across n = 6, 4, and 3 Thresholds (l_max=11) ---
     rho | w_Coul | KinIn/C |  KinTot/C | UniNoDC/C | UniFull/C | 2s2p_U |  recap | 2p2s_U |   el_U
  0.0005 | 0.0061 |   1.022 |     1.022 |     0.905 |     1.343 | 0.0033 | 0.0027 | 0.0018 | 0.0004
  0.0008 | 0.0097 |   1.017 | 11311.622 |     0.882 |     1.307 | 0.0052 | 0.0041 | 0.0028 | 0.0006
  0.0010 | 0.0122 |   1.049 |     1.137 |     0.909 |     1.332 | 0.0065 | 0.0052 | 0.0036 | 0.0009
  0.0014 | 0.0171 |   1.008 |     1.008 |     0.883 |     1.251 | 0.0090 | 0.0063 | 0.0050 | 0.0011
  0.0060 | 0.0738 |   0.945 |     0.946 |     0.808 |     1.010 | 0.0355 | 0.0149 | 0.0198 | 0.0044
  0.0080 | 0.0985 |   0.910 |     0.909 |     0.783 |     0.983 | 0.0459 | 0.0196 | 0.0256 | 0.0056
  0.0100 | 0.1234 |   1.098 |     4.238 |     0.846 |     1.154 | 0.0593 | 0.0381 | 0.0332 | 0.0119
  0.0130 | 0.1608 |   1.035 |     1.042 |     0.846 |     1.245 | 0.0781 | 0.0641 | 0.0438 | 0.0142
  0.0200 | 0.2482 |   0.933 |     0.937 |     0.764 |     1.191 | 0.1117 | 0.1060 | 0.0628 | 0.0152
  0.0350 | 0.4369 |   0.810 |     0.811 |     0.672 |     0.994 | 0.1742 | 0.1408 | 0.0985 | 0.0207
  0.0445 | 0.5576 |   0.777 |     0.775 |     0.656 |     0.927 | 0.2172 | 0.1510 | 0.1230 | 0.0258
  0.0460 | 0.5767 |   0.777 |     0.773 |     0.653 |     0.937 | 0.2231 | 0.1637 | 0.1264 | 0.0274
  0.0520 | 0.6573 |   1.133 |     2.408 |     0.698 |     0.953 | 0.2588 | 0.1677 | 0.1468 | 0.0534
  0.0640 | 0.8123 |   1.077 |     1.145 |     0.756 |     0.945 | 0.3323 | 0.1531 | 0.1889 | 0.0932
  0.0800 | 1.0205 |   1.014 |     1.041 |     0.758 |     0.897 | 0.4173 | 0.1417 | 0.2377 | 0.1182
  0.1200 | 1.5462 |   0.858 |     0.860 |     0.658 |     0.701 | 0.5853 | 0.0658 | 0.3350 | 0.0971
  0.2000 | 2.6293 |   0.716 |     0.716 |     0.566 |     0.592 | 0.8851 | 0.0700 | 0.5098 | 0.0930
  0.4000 | 5.6448 |   0.567 |     0.566 |     0.469 |     0.486 | 1.6129 | 0.0944 | 0.9380 | 0.0977
  --> n=3 sawtooth cliff: Kinney inel +45.8% (full DW 3.12x) -> Unitary Full +2.8% (UniNoDC thresh diff 0.47%)
  --> n=4 sawtooth cliff: Kinney inel +20.6% (full DW 4.66x) -> UniNoDC +7.9% | n=6 elastic DW blowup 11312x eliminated [PASS]

==============================================================================
BENCHMARK 3 (Ansia et al. arXiv:2607.00875): Solid-Density Al 2p CI & 3BR
==============================================================================
  T= 2.0 eV (mu= +8.59, I2p=55.63, w_pe=12.99 eV, DB=2.7e-15):
    Coul(Z4)+IPD: tau= 5.14 fs | Coul(Z3)+IPD: tau= 5.52 fs
    AA bare     : tau=49.12 fs | AA+DynRPA: tau=45.54 fs (supp vs Z4=8.86x, RPA/bare=1.079)
    AA+StatTF   : tau=81.46 fs (TF/bare=0.603)
  T= 5.0 eV (mu= +6.48, I2p=55.47, w_pe=13.29 eV, DB=2.1e-15):
    Coul(Z4)+IPD: tau= 6.76 fs | Coul(Z3)+IPD: tau= 7.08 fs
    AA bare     : tau=46.55 fs | AA+DynRPA: tau=43.75 fs (supp vs Z4=6.47x, RPA/bare=1.064)
    AA+StatTF   : tau=70.95 fs (TF/bare=0.656)
  T=10.0 eV (mu= -0.65, I2p=55.53, w_pe=13.83 eV, DB=1.9e-16):
    Coul(Z4)+IPD: tau=10.02 fs | Coul(Z3)+IPD: tau=10.10 fs
    AA bare     : tau=45.44 fs | AA+DynRPA: tau=43.45 fs (supp vs Z4=4.34x, RPA/bare=1.046)
    AA+StatTF   : tau=62.56 fs (TF/bare=0.726)
  T=13.0 eV (mu= -6.15, I2p=57.25, w_pe=14.24 eV, DB=3.2e-16):
    Coul(Z4)+IPD: tau=11.91 fs | Coul(Z3)+IPD: tau=11.84 fs
    AA bare     : tau=43.77 fs | AA+DynRPA: tau=42.16 fs (supp vs Z4=3.54x, RPA/bare=1.038)
    AA+StatTF   : tau=57.88 fs (TF/bare=0.756)

==============================================================================
CHECK 4: Numerical Convergence Audit (Radial Grid, Partial Waves, RPA q/R)
==============================================================================
  Si radial grid (N_r=280 vs 420) E_3d     : -0.015622 vs -0.015578 eV (diff=4.40e-05 eV) [PASS]
  B III RPA (160/80 vs 220/110) at 0.4 g/cc: 0.2715 vs 0.2712 (rel diff=0.10%) [PASS]
  B III total unitary width (l_max=11 vs 14): 0.6267 vs 0.6344 eV (rel diff=1.22%) [PASS]
  Al 3BR T=5 eV (lmax=4/7,NE=12 vs 5/8,14) : tau_RPA 43.75->43.75 fs (0.00%), tau_Z4 6.76->6.60 fs (2.53%) [PASS]

==============================================================================
ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in 10.9s
==============================================================================
```

## Sources

Every source listed below was directly downloaded and read during this revision:

### Primary Listed Sources
1. **R. Piron**, *Atomic Models of Dense Plasmas, Applications, and Current Challenges*, [arXiv:2311.15418](https://arxiv.org/abs/2311.15418) (2023), *Atoms* **12**(4), 26 (2024), DOI: `10.3390/atoms12040026` — Sec. VI (Fig. 23a–b).
2. **J. P. Kinney, S. B. Hansen, T. A. Gomez, and S. D. Baalrud**, *Effects of Screening and Pressure Ionization on the Electron Broadening of Spectral Lines in Dense Plasmas*, [arXiv:2602.22064](https://arxiv.org/abs/2602.22064) (Feb 2026) — Abstract, Sec. II–IV (Eqs. 1–25, Figs. 1–7, Conclusion pp. 8–9).
3. **L. Ansia, P. Velarde, M. Fajardo, and G. O. Williams**, *Reexamination of collisional ionization cross sections including double photoionization processes*, [arXiv:2607.00875](https://arxiv.org/abs/2607.00875) (Jul 2026) — Abstract, Sec. II–VI (Fig. 3).

### Additional 2022–2026 Literature Opened and Read
4. **R. Piron**, *Atoms in Dense Plasmas: Models, Applications, and Current Challenges* (Habilitation thesis), [arXiv:2411.18357](https://arxiv.org/abs/2411.18357) (Nov 2024) — Sec. 5.4 (Fig. 5.6).
5. **C. E. Starrett and N. R. Shaffer**, *Average Atom Model with Siegert States*, [arXiv:2212.06229](https://arxiv.org/abs/2212.06229) (Dec 2022) — Sec. II, Figs. 1–5.
6. **C. Wu, W. H. Xia, Y. Wu, J. Yan, M. Li, J. G. Wang, and X. Gao**, *R-Matrix Theory for Electron-Ion Collisions in Plasmas*, [arXiv:2601.19538](https://arxiv.org/abs/2601.19538) (Jan 2026) — Sec. II–IV (Figs. 2–4).
7. **C. Wu, Y. Wu, Y. H. Zhu, M. Li, J. G. Wang, and X. Gao**, *Plasma Screening Effects in Stark Broadening: A Fully Relativistic Close-Coupling Approach*, [arXiv:2603.05865](https://arxiv.org/abs/2603.05865) (Mar 2026) — Sec. II–IV (Eqs. 3–6, Figs. 1, 4–5).
8. **Z. A. Johnson, P. J. Adrian, J. A. Leveillee, and C. E. Starrett**, *Ion stopping from bound and free electrons in plasmas: A channel-mixed RPA approach with average-atom orbitals*, [arXiv:2608.00797](https://arxiv.org/abs/2608.00797) (Aug 2026) — Sec. II (Fig. 1).

### Earlier Physics Commons Submissions Inspected
9. **Physics Commons Issue #11598** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11598`) — Initial submission for PC-775 and its three expert reviewer critiques (2026-12-28).

*(Standard historical definitions referenced in the derivation—Liberman 1979 INFERNO, Hedin–Lundqvist 1971 LDA, Baranger 1958 impact formula, Fontes–Sampson–Zhang 1993, Nagler et al. 2009, and Gomez et al. 2020—are taken as cited inside the downloaded primary sources above.)*

## Comparison with known results

**Earlier Physics Commons submissions:** 1 issue found for PC-775 / PC-000775 — **Issue #11598** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11598`), which is the previous version of this submission. This revision resolves all three reviewer critiques on #11598 (detailed in `CHANGES.md`): (1) replacing the broken $K_{11}=K_{22}=0$ derivation with the exact multichannel resonance-pole $K$-matrix (including diagonal and background terms) and verifying the reviewer's diagnostic point ($\Gamma_{\text{tun}}=0.001, \Gamma_{\text{AI}}=0.5, \Delta E=0.01 \implies |S_{21}|^2 = 0.007955$, channel-1 integral $3.141591 = 2\pi\Gamma_{\text{AI}}$, channel-2 integral $0.006283 = 2\pi\Gamma_{\text{tun}}$); (2) applying the corrected unitary $2\times 2$ and $3\times 3$ $LS$ $K$-matrices directly to B III (2C, also fixing a factor-of-2 HWHM prefactor error) and Si (1C) to separate true excitation (`U_EX`) from resonant recapture (`U_RECAP`) and redo all continuity tests; and (3) correcting the characterization of Kinney et al. and computing the total B III AA line width across the $n = 6, 4, 3$ thresholds (Benchmark 2E).

1. **Compared with Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):**
   Piron heuristically inserted INFERNO/VAAQP continuum orbitals into configuration-averaged DW excitation formulas and qualitatively noted sharp $3d$ and $7d$ resonant peaks in Si $2p \to 3s$ (Fig. 23b), leaving open the theoretical justification, continuity proof, detailed balance, and CI/3BR treatment. Our Theorems 1–2 derive the double-counting-free spectral collision operator from exact Hamiltonian partitioning, prove channel-sum continuity across both $\ell \ge 1$ and $\ell = 0$ crossovers (quantifying the $-97.4\%$ IPD jump vs. $1.63\%$ unified continuity in Si $3p \to 3d$, smooth $\sqrt{|\varepsilon_b|}$ vanishing in Si $3p \to 4s$, and $3\times 3$ unitary $LS$ $K$-matrix separation of true excitation vs. recapture with $2.01\%$ total continuity in Si $2p \to 3s$), verify Levinson's theorem ($-0.9963\pi$) and Fermi-Dirac detailed balance ($\le 3.5\times 10^{-16}$), and extend the framework to degenerate CI and 3BR.

2. **Compared with Kinney et al. (arXiv:2602.22064, Sec. III–IV):**
   Kinney et al. computed B III $2p - 2s$ impact widths at $T = 10\text{ eV}$ ($\rho = 10^{-4}\text{--}0.4\text{ g/cm}^3$) using 2nd-order (non-unitary) $T$-matrices, no exchange, and bare vs. static-Debye $\hat{V}$, finding a general screening-induced decrease in $w_{\text{AA}}/w_{\text{Coulomb}}$ (down to $\sim 0.6$ at $0.4\text{ g/cm}^3$) punctuated by sharp upward sawtooth increases which **they explicitly attribute to pressure ionization of $n = 7, 6, 5, 4, 3$ bound shells into continuum resonances** (Abstract, Sec. III.B, Figs. 5b & 6), while flagging screening consistency, higher-order $T$-matrices, exchange, resonance lifetimes, and binary-collision breakdown as open in Sec. IV. Our work advances their calculation in four concrete ways:
   - *(i) Potential-level occupation continuity:* We identify a discontinuous backward chemical-potential jump ($\Delta\mu = -0.42\text{ eV}$, $\Delta\varepsilon_{2p} = +0.878\text{ eV}$) in their literal $f_{n\ge 2}=0$ frozen-core rule and eliminate it via spectator-continuous $f_{\text{FD}}$ for $n\ge 3$ ($\Delta\mu = +0.66\text{ eV}$, $\Delta\varepsilon_{2p} = +0.323\text{ eV}$).
   - *(ii) Elastic and inelastic unitarization:* We prove that 1st-order DW elastic resonance broadening diverges as $1 + (\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ (up to $2376\times$ in $3d$ monopole and $11{,}312\times$ in total $6h$ quadrupole DW) whereas $J_L$-resolved unitary Baranger elastic broadening vanishes smoothly as $O(\Gamma_{\text{tun}})$. For inelastic resonances, our unitary $LS$ resonance-pole $K$-matrix resolves the $\max|S_{21}^{\text{DW}}|^2 = 1.2\times 10^5$ unitarity breakdown across $\rho_{\text{PI}}(3d) \to \rho_* \approx 0.067\text{ g/cm}^3$, keeping `U_EX` ($2.17\%$), `U_RECAP` ($0.91\%$), `U_TOT` ($0.12\%$), and `U_2p2s` continuous across threshold.
   - *(iii) Quantitative impact on the total AA line width sawtooth across $n = 6, 4, 3$ (Benchmark 2E):* Our perturbative baseline reproduces Kinney et al.'s $+3.1\%$ ($n=6$), $+20.6\%$ ($n=4$), and $+45.8\%$ ($n=3$) inelastic sawtooth jumps and drop to $0.567$ at $0.40\text{ g/cm}^3$. Applying our unitary treatment without DC eliminates threshold cliffs ($\Delta = 0.47\%$ across $\rho_{\text{PI}}(3d)$), reducing the $n=4$ jump to a smooth $+7.9\%$ bump and converting the $n=3$ cliff into a delayed smooth $+15.5\%$ rise peaking near $\rho_* \approx 0.064\text{--}0.080\text{ g/cm}^3$. Including energy-dependent below-threshold Feshbach DC + resonant recapture collapses the $n=3$ cliff to a smooth $+2.8\%$ shoulder ($0.927 \to 0.953$) and smooths $n=6$, while exposing a smooth physical DC onset around $\rho \approx 0.010\text{--}0.020\text{ g/cm}^3$ as bound $(2p\,3d, 3p, 3s)$ successively enter the $2s + e^-$ continuum.
   - *(iv) Dynamic electron RPA screening:* Replacing bare or static-Debye $\hat{V}$ with dynamic electron RPA scales $2s\to 2p$ smoothly from $0.999\times$ ($10^{-3}\text{ g/cm}^3$) to $0.272\times$ ($0.40\text{ g/cm}^3$), confirming that static total-Debye ($0.042\times$) drastically over-screens by double-counting slow ions.

3. **Compared with Ansia et al. (arXiv:2607.00875):**
   Ansia et al. showed that isolated-atom IPD-scaled Fontes-Sampson-Zhang cross sections overestimate L-shell 3BR in solid-density Al ($T_e \le 13\text{ eV}$), yielding few-fs lifetimes and requiring an empirical $0.1\times$ scaling to match LCLS K$\alpha$ satellites and Nagler et al.'s (2009) tens-of-fs core-hole lifetime. Our self-consistent INFERNO AA + dynamic RPA calculation reproduces this order-of-magnitude suppression without ad hoc IPD scaling: replacing unscreened Coulomb $1/k$ Sommerfeld focusing of the two recombining electrons with screened AA Wigner threshold behavior lengthens $\tau_{\text{3BR}}$ from $5.14\text{--}11.91\text{ fs}$ to $42.16\text{--}45.54\text{ fs}$ ($3.54\times\text{--}8.86\times$ suppression), and shows that dynamic RPA produces a mild $+3.8\%$ to $+7.9\%$ anti-screening enhancement (opposite in sign to naive static Thomas-Fermi screening's $-24.4\%$ to $-39.7\%$ over-suppression).

4. **Compared with other 2022–2026 dense-plasma approaches:**
   - **Starrett & Shaffer (arXiv:2212.06229):** Established the $\ell \ge 1$ (resonant pair) vs. $\ell = 0$ (anti-bound/virtual) Siegert-pole dichotomy for equilibrium AA structure; our Theorem 2 establishes the dynamical consequence for collisional rate continuity (channel-sum continuity for $\ell \ge 1$ vs. individual continuity and $\sqrt{|\varepsilon_b|}$ vanishing for $\ell = 0$).
   - **Wu et al. (arXiv:2601.19538, arXiv:2603.05865):** Developed relativistic Debye R-matrix close-coupling for H-like ions ($\text{He}^+, \text{C}^{5+}, \text{Ne}^{9+}$) and Stark broadening of H and $\text{He}^+$ ($30\text{--}48\%$ screening reduction at $10^{20}\text{ cm}^{-3}$), showing that unscreened Coulomb asymptotics systematically overestimate ionic Stark widths and observing Feshbach-to-shape transitions in Debye potentials. Our work complements theirs by treating self-consistent multi-electron AA potentials *across* pressure-ionization thresholds, degenerate CI/3BR, and dynamic electron RPA rather than static Debye screening.
   - **Johnson et al. (arXiv:2608.00797):** Noted sum-rule deficits when mixing plane-wave Lindhard free-free response with AA bound-free states in ion stopping when sharp resonances exist; our single-basis spectral collision operator (Theorem 1) eliminates bound-continuum basis mismatch in binary collisions, while replacing homogeneous-gas $\epsilon_e^{\text{RPA}}(q,\omega)$ by an inhomogeneous AA-basis TDDFT susceptibility remains an open next step.
