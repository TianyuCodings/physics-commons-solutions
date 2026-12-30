# Unified Spectral-Operator and Coherent Unitary $K$-Matrix Formulation of Electron-Impact Processes Across Pressure-Ionization Thresholds in Dense Plasmas

## Result

We construct and numerically verify a unified theoretical formulation of electron-impact excitation (CE), de-excitation (CD), ionization (CI), three-body recombination (3BR), dielectronic capture (DC), and autoionization (AI) in pressure-ionized dense plasmas where continuum electrons already participate in the self-consistent electronic structure of the target ion. Within the spherical Kohn-Sham average-atom (AA) + binary-collision / multichannel resonance-pole $K$-matrix / coherent Baranger scattering / homogeneous-gas dynamic RPA framework, we establish three main analytical results and verify them quantitatively across all three dense-plasma benchmarks in the listed literature (INFERNO silicon at $T = 5\text{ eV}$ from Piron, arXiv:2311.15418; frozen-core B III at $T = 10\text{ eV}$ from Kinney et al., arXiv:2602.22064; and solid-density aluminum at $\rho = 2.7\text{ g/cm}^3, T = 2\text{--}13\text{ eV}$ from Ansia et al., arXiv:2607.00875):

1. **Mean-Field/Collision Partitioning & Unified Spectral Collision Integral (Theorem 1):**
   Working in the complete orthonormal bound+continuum eigenbasis of the self-consistent AA Kohn-Sham Hamiltonian $\hat{h}_{\text{AA}} = -\frac{1}{2}\nabla^2 + V_{\text{AA}}(r)$, exact partitioning of the many-electron Hamiltonian $\hat{H} = \hat{H}_{\text{AA}} + \Delta\hat{H}_{\text{res}}$ cancels static Hartree screening identically via Wick contraction (eliminating double-counting of continuum screening electrons). Residual configuration fluctuations enter elastic impact broadening through $\Delta V_\alpha = V_\alpha - V_{\text{AA}}$, whereas binary two-electron collisions act via the dynamically electron-screened interaction $W_{12}(\mathbf{q},\omega) = 4\pi/[q^2 \epsilon_e^{\text{RPA}}(q,\omega)]$ (excluding slow quasi-static ions from dynamic collision screening) together with consistent Fermi-Dirac Pauli blocking $[1 - f(\varepsilon)]$. Expressing all six collisional processes (CE, CD, CI, 3BR, DC, AI) through a single spectral collision integral over $\hat{\mathcal{A}}(\varepsilon) = -\frac{1}{\pi}\mathrm{Im}\,\hat{G}^+(\varepsilon)$ guarantees Fermi-Dirac detailed balance continuously across pressure-ionization thresholds (verified numerically to $\le 2.7 \times 10^{-15}$).

2. **Channel-Sum Continuity & the $\ell \ge 1$ vs. $\ell = 0$ Crossover Dichotomy (Theorem 2):**
   - For **$\ell \ge 1$ (shape resonances)**, the zero-energy orbital is $L^2$-normalizable ($\int_R^\infty r^{-2\ell}\,dr < \infty$), so bound-state matrix elements approach a strictly positive limit as $\varepsilon_b \to 0^-$, drop discontinuously to zero at $\rho_{\text{PI}}$, and transfer their integrated spectral weight into the narrow shape resonance ($\Gamma_{\text{tun}} \propto \varepsilon_r^{\ell+1/2}$, obeying Levinson's theorem $\Delta\delta_\ell(0^+) = -\pi$, verified to $-0.9963\pi$). In CE $\leftrightarrow$ CI (Si $3p \to 3d$, where no intrinsic two-electron autoionization channel exists), standard IPD-truncated models suffer a **$-97.4\%$** drop at $\rho_{\text{PI}}(3d) \approx 0.0805\text{ g/cm}^3$, whereas the paired channel sum **CE + CI** (and **CD + 3BR**) is continuous across threshold (verified to **$1.63\%$**).
   - For **$\ell = 0$ (anti-bound / virtual states)**, the zero-energy orbital is non-normalizable; the bound inside-cell norm and $K_{\text{CE}}$ vanish continuously as $\sqrt{|\varepsilon_b|} \to 0$ (in Si $3p \to 4s$, $f_{\text{in}}$ drops $0.531 \to 0.274 \to 0.170 \to 0.033 \to 0$ and $K_{\text{CE}}$ drops $0.2714 \to 0.0203 \to 0$), while above $\rho_{\text{PI}}(4s) \approx 0.1476\text{ g/cm}^3$ the pole becomes a virtual state with large negative scattering length ($a_s = -120.1\,a_0$ at $0.1500\text{ g/cm}^3 \to -15.0\,a_0$ at $0.1650\text{ g/cm}^3$), rendering **both** $K_{\text{CE}}$ and $K_{\text{CI}}^{(s)}$ individually continuous (**$1.58\%$** across threshold).

3. **Unitary Multichannel Resonance-Pole $K$-Matrix, Coherent Baranger $S_u S_l^*$ Interference, Total B III AA Line Width Across $n = 6, 4, 3$, Dynamic RPA Screening, & Solid-Density Al 3BR Suppression (Theorem 3):**
   - **Rigorous resonance-pole $K$-matrix unitarization (Sec. 3.2):** For an isolated resonance coupled to $M$ open channels via the real symmetric standing-wave reaction matrix $\mathbf{K}(E) = \mathbf{K}^{\text{bg}} + \boldsymbol{\gamma}\boldsymbol{\gamma}^T/(E_0 - E)$ (retaining all diagonal and off-diagonal pole entries), the Sherman-Morrison identity yields the manifestly unitary ($\mathbf{S}^\dagger\mathbf{S} = \mathbf{I}$) and symmetric ($\mathbf{S}^T = \mathbf{S}$) scattering matrix $\mathbf{S}(E) = (\mathbf{S}^{\text{bg}})^{1/2}[\mathbf{I} - i\,2\tilde{\boldsymbol{\gamma}}\tilde{\boldsymbol{\gamma}}^T/((E - E_r) + i\Gamma_{\text{tot}}/2)](\mathbf{S}^{\text{bg}})^{1/2}$ with dressed physical widths $\Gamma_i = 2\tilde{\gamma}_i^2$. In the two-channel diagonal-background case (channel 1 = incoming $2s + L$, width $\Gamma_{\text{AI}}$; channel 2 = excited $2p + d$, width $\Gamma_{\text{tun}}$), the energy integrals over the isolated resonance are:
     - **True inelastic excitation** ($|S_{21}|^2$): $2\pi\Gamma_{\text{AI}} B_{\text{tun}}$ with $B_{\text{tun}} = \Gamma_{\text{tun}}/(\Gamma_{\text{tun}}+\Gamma_{\text{AI}})$, vanishing continuously as $\Gamma_{\text{tun}} \to 0^+$ at $\rho_{\text{PI}}^+$;
     - **Resonant elastic recapture** ($|S_{11} - S_{11}^{\text{bg}}|^2$): $2\pi\Gamma_{\text{AI}}(1 - B_{\text{tun}})$, connecting continuously onto below-threshold Feshbach dielectronic capture ($2\pi\Gamma_{\text{AI}}$);
     - **Lower-state optical-theorem sum** ($|S_{21}|^2 + |S_{11} - S_{11}^{\text{bg}}|^2 = 2\,\mathrm{Re}[1 - (S_{11}^{\text{bg}})^* S_{11}]$): $2\pi\Gamma_{\text{AI}}$ (independent of $\Gamma_{\text{tun}}$), continuous across $\rho_{\text{PI}}$;
     - **Upper-state (channel 2) total resonant broadening** ($|S_{12}|^2 + |S_{22} - S_{22}^{\text{bg}}|^2$): $2\pi\Gamma_{\text{tun}}$, vanishing continuously as $\Gamma_{\text{tun}} \to 0^+$.
   - **Coherent Baranger $S_u S_l^*$ interference identity (Sec. 3.3):** Combining the lower-state multichannel amplitude $S_l = e^{2i\delta_L^{(2s)}}\tilde{S}_{11}^{(L,S)}$ coherently with the $J_L$-resolved upper-state elastic amplitude $S_u^{\text{el}} = e^{2i\delta_{L, J_L}^{(2p)}}$ ($\Delta\delta_{L,J_L} = \delta_{L,J_L}^{(2p)} - \delta_L^{(2s)}$) yields the exact identity (verified to $8.88\times 10^{-16}$):
     $$\mathrm{Re}\!\left[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*\right] = 2\sin^2(\Delta\delta) + \frac{1}{2}|S_{21}|^2 + \frac{1}{2}|1 - \tilde{S}_{11}|^2 + \underbrace{\left[(\cos 2\Delta\delta - 1)\,\mathrm{Re}(1 - \tilde{S}_{11}) + \sin 2\Delta\delta\,\mathrm{Im}(1 - \tilde{S}_{11})\right]}_{\Delta_{\text{coh}}}.$$
     Retaining $\Delta_{\text{coh}}$ restores the exact Baranger unitarity bound $0 \le \mathrm{Re}[1 - S_u S_l^*] \le 2$ (which adding recapture and elastic terms as separate squares violates whenever an incoming shape resonance overlaps a Feshbach state) and gives the exact isolated-resonance integral $\int_{-\infty}^\infty\{\mathrm{Re}[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*] - 2\sin^2\Delta\delta\}\,dE = \pi\Gamma_{\text{AI}}\cos(2\Delta\delta)$.
   - **Direct application to individual resonant channels (Benchmarks 1C & 2C):** Applying this unitary $K$-matrix directly at every energy point (including both open-channel $E_1 > 0$ and closed-channel $E_1 < 0$ Feshbach wings, verified unitary to $\le 2.6 \times 10^{-15}$):
     - In **B III $2s \leftrightarrow 2p$ $d$-wave ($L=1,3$; $^1P^o, ^3P^o, ^1F^o, ^3F^o$)** using the exact Baranger HWHM prefactor $\frac{n_e\lambda_T^3}{16\pi}$, 1st-order DW jumps discontinuously by **$3.48\times$** across $\rho_{\text{PI}}(3d) \approx 0.0448\text{ g/cm}^3$ ($0.04870 \to 0.16926\text{ eV}$, violating unitarity with $\max|S_{21}^{\text{DW}}|^2 = 1.2\times 10^5$), whereas the unitary $2\times 2$ $K$-matrix makes **every component individually continuous**: true excitation `U_EX` changes by **$2.17\%$** ($0.04047 \to 0.04135\text{ eV}$, rising smoothly to $0.10417\text{ eV}$ at $0.0680\text{ g/cm}^3$ as $\bar{B}_{\text{tun}}$ rises from $0 \to 0.520$), resonant recapture `U_RECAP` changes by **$0.91\%$** ($0.11860 \to 0.11753\text{ eV}$, falling smoothly to $0.08071\text{ eV}$), their lower-state optical-theorem sum `U_TOT` is continuous to **$0.12\%$** ($0.15908 \to 0.15888\text{ eV}$), and true de-excitation `U_2p2s` is continuous ($0.02292 \to 0.02342\text{ eV}$).
     - In **Si $2p \to 3s$ ($3\times 3$ $LS$-coupled unitary $K$-matrix on $\{|2p, p\rangle, |2p, f\rangle, |3s, d\rangle\}$ for $^1D^e, ^3D^e$)**, 1st-order DW jumps **$12.42\times$** ($\max|S_{21}^{\text{DW}}|^2 = 1.5\times 10^2$), whereas unitary `U_EX` rises smoothly ($4.60\times 10^{-3} \to 8.54\times 10^{-3} \to 2.92\times 10^{-2}$), `U_RECAP` decreases smoothly ($5.40\times 10^{-2} \to 4.89\times 10^{-2} \to 2.61\times 10^{-2}$), and `U_TOT` is continuous to **$2.01\%$**.
   - **Elastic resonance unitarity breakdown (Sec. 3.1 & Benchmark 2B):** The shifted-Breit-Wigner identity $\int_{-\infty}^\infty \sin^2(\delta_\ell^{(u)} - \delta_\ell^{(l)})\,d\varepsilon = \frac{\pi \Gamma_{\text{tun}}(\Delta\varepsilon_r)^2}{(\Delta\varepsilon_r)^2 + \Gamma_{\text{tun}}^2}$ proves that 1st-order DW overestimates unitary elastic resonance broadening by $1 + (\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ — reaching **$2376\times$** (analytic $2553\times$, $\max(\Delta\delta^{\text{1st}})^2 = 1.02\times 10^4$) in B III $3d$ monopole scattering at $\rho = 0.0455\text{ g/cm}^3$ — and extends identically to $J_L$-resolved $2p$ quadrupole elastic scattering, while unitary elastic resonance broadening vanishes smoothly as $O(\Gamma_{\text{tun}}) \to 0$.
   - **Total B III $2p - 2s$ AA line width across the $n = 6, 4, 3$ pressure-ionization thresholds (Benchmark 2E):** Summing all partial waves $\ell = 0 \dots 11$ (converged to $1.26\%$ vs. $\ell_{\max} = 14$ and $\le 0.34\%$ under $2\times$ DC energy-grid refinement) across $\rho = 5\times 10^{-4}\text{ to }0.40\text{ g/cm}^3$:
     - **Consistent $\mathcal{O}(V^2)$ Kinney et al. Eq. (2) perturbative baseline (`KinDW_ad/C` vs. `KinDW_fg/C`):** Evaluating Eq. (2) consistently at $\mathcal{O}(V^2)$ on `strict_fc` (first-order DW inelastic + first-order DW monopole & $2p$-quadrupole elastic+interference on the extended bare-$\hat{V}$ grid matching $w_{\text{Coul}}$) with adaptive resonance resolution (`KinDW_ad/C`) exposes severe $1/\Gamma_{\text{tun}}$ quadrupole elastic unitarity divergences at narrow thresholds: **$11{,}957$** at $\rho = 0.0008\text{ g/cm}^3$ ($6g$, $\ell=4$, $E_r = 0.0065\text{ eV}$, $\Gamma_{\text{tun}} = 1.04\times 10^{-8}\text{ eV}$), **$4.513$** at $\rho = 0.0100\text{ g/cm}^3$ ($4d$, $\ell=2$, $E_r = 0.043\text{ eV}$, $\Gamma_{\text{tun}} = 1.61\times 10^{-3}\text{ eV}$), and **$2.631$** ($3.35\times$ jump from $0.786$) at $\rho = 0.0520\text{ g/cm}^3$ ($3d$, $\ell=2$, $E_r = 0.375\text{ eV}$, $\Gamma_{\text{tun}} = 3.50\times 10^{-2}\text{ eV}$), declining to $0.597$ at $0.40\text{ g/cm}^3$. Evaluating the **exact same** formula on a non-adaptive 150-point log energy grid (`KinDW_fg/C`) completely steps over the $10\text{ neV}$ $6g$ resonance ($11{,}957 \to 0.984$) and attenuates $4d$ ($4.513 \to 2.762$), while still spiking to $2.357$ at $\rho = 0.0520\text{ g/cm}^3$; at broader post-threshold densities ($0.0010, 0.0130, 0.0640, 0.0800\text{ g/cm}^3$), `KinDW_ad/C` yields finite peaks $1.144, 1.056, 1.194, 1.096$ comparable to Kinney et al. Fig. 5(b). (We withdraw the Round-1 claim that the hybrid `KinIn/C` column was Kinney et al.'s method or reproduced their Fig. 5(b).)
     - **Full Coherent Unitary Baranger AA (`UniFull/C`) and Unitary Open-Channel AA (`UniNoDC/C`):** Applying our spectator-continuous AA potential (`smooth_n3`), electron exchange, $J_L$-resolved unitary Baranger elastic scattering, the unitary $LS$ resonance-pole $K$-matrix, and the **exact coherent $S_{11}$–elastic interference term $\Delta_{\text{coh}}$** eliminates every elastic divergence:
       - *Without below-threshold DC (`UniNoDC/C`):* threshold discontinuities vanish ($\Delta = 0.47\%$ across $\rho_{\text{PI}}(3d)$ at $0.0445 \to 0.0460\text{ g/cm}^3$), yielding a smooth $+7.9\%$ bump at $n=4$ ($0.783 \to 0.846$) and a delayed smooth $+15.5\%$ rise at $n=3$ ($0.656 \to 0.758$) peaking near $\rho_* \approx 0.064\text{--}0.080\text{ g/cm}^3$.
       - *With energy-dependent Feshbach DC + resonant recapture + exact coherent $S_{11}$–elastic interference (`UniFull/C`):* the coherent interference shift `coh%` is strictly negative across all 18 densities, reaching **$-4.63\%$** at $\rho = 0.0100\text{ g/cm}^3$ (`UniFull/C`: $1.154 \to 1.097$, $-4.95\%$ total vs. Round-1 unrefined incoherent value, driven by bound $(2p\,3d)$ overlapping the $4f$ shape resonance), **$-2.93\%$** at $0.0130\text{ g/cm}^3$ ($1.245 \to 1.204$), and **$-3.03\%$** at $0.0520\text{ g/cm}^3$ ($0.953 \to 0.923$, where bound $(2p\,3p)$'s $L=2$ wing overlaps the $3d$ shape resonance and $\Delta_{\text{coh}}$ restores $\mathrm{Re}[1 - S_u S_l^*] \le 2$). Across the $n=3$ threshold (`0.0445 -> 0.0460 -> 0.0520 -> 0.0640 -> 0.0800`), `UniFull/C` remains completely smooth (**$0.923 \to 0.931 \to 0.923 \to 0.942 \to 0.892$**, maximum shoulder rise **$+2.1\%$** vs. the $3.35\times$ consistent perturbative spike in `KinDW_ad/C`), while declining to $0.485$ at $0.40\text{ g/cm}^3$ and retaining the smooth physical Feshbach-DC enhancement across $0.008\text{--}0.020\text{ g/cm}^3$ ($0.968 \to 1.204 \to 1.176$) as bound $(2p\,3d, 3p, 3s)$ rise into the $2s + e^-$ continuum.
   - **Dynamic electron RPA screening (Benchmark 2D):** In B III $2s \to 2p$ ($\Delta E \approx 5.0\text{--}5.6\text{ eV}$), dynamic electron RPA scales the width from $0.999\times$ bare ($\rho = 10^{-3}\text{ g/cm}^3$) to $0.272\times$ bare ($\rho = 0.40\text{ g/cm}^3$, converged to $0.10\%$), bridging bare $\hat{V}$ ($1.0$) and over-screened static total-Debye ($0.042$, which wrongly includes slow ions).
   - **Solid-density Al $2p$ 3BR suppression (Benchmark 3, arXiv:2607.00875):** Replacing unscreened isolated-ion Coulomb+IPD continuum orbitals ($Z_{\text{ion}} = 3, 4$; identical $P_{2p}$ and $I_{2p}$) with self-consistent INFERNO AA continuum orbitals replaces unscreened $1/k$ Coulomb Sommerfeld focusing of the two low-energy recombining electrons with short-range Wigner threshold suppression, suppressing $2p$ 3BR by **$3.54\times\text{--}8.86\times$** over $T = 13\text{--}2\text{ eV}$ and lengthening the $2p$ hole refilling time $\tau_{\text{3BR}}$ from **$5.14\text{--}11.91\text{ fs}$** (Coulomb+IPD) to **$42.16\text{--}45.54\text{ fs}$** (AA + dynamic RPA). Because $\omega \ge I_{2p} \approx 55.5\text{--}57.3\text{ eV} \gg \hbar\omega_{pe} \approx 13.0\text{--}14.2\text{ eV}$, dynamic RPA yields a mild **$+3.8\%$ to $+7.9\%$ anti-screening enhancement** ($\mathrm{Re}\,\epsilon_e^{\text{RPA}} < 1$), opposite in sign to naive static Thomas-Fermi screening's $-24.4\%$ to $-39.7\%$ over-suppression.

## Claim

partial result

This work resolves the core theoretical and numerical questions of PC-000775 within the **spherical, single-center, non-relativistic Kohn-Sham average-atom + binary-collision / multichannel resonance-pole $K$-matrix / coherent Baranger scattering / homogeneous-gas Lindhard-RPA framework**. It derives and quantitatively verifies: (a) double-counting-free partitioning of static screening and dynamic binary collisions, (b) channel-sum continuity, Levinson phase-shift conservation, and Fermi-Dirac detailed balance across both $\ell \ge 1$ (shape resonance) and $\ell = 0$ (virtual state) pressure-ionization thresholds, (c) a rigorously unitary multichannel resonance-pole $K$-matrix with exact coherent Baranger $S_u S_l^*$ interference that separates true inelastic excitation from resonant elastic recapture and contrasts a consistent $\mathcal{O}(V^2)$ Kinney et al. Eq. (2) baseline (diagnosing its adaptive vs. fixed-grid $1/\Gamma_{\text{tun}}$ quadrupole spikes) against full coherent unitary Baranger AA widths across the $n = 6, 4, 3$ thresholds, and (d) a self-consistent DFT average-atom + dynamic-RPA mechanism for solid-density Al $2p$ 3BR suppression without ad hoc IPD scaling.

**Honest limitations (why this is a partial result rather than a full solution):**
1. **Single-center spherical mean field:** Multi-center ionic structure (quasi-molecular orbitals, Stark microfields from neighboring ions, and ion-ion pair correlation functions $g_{ii}(r)$ beyond the Wigner-Seitz ion-sphere boundary condition) is not included.
2. **Binary-collision & isolated-resonance closure:** At extreme compression where $\lambda_{\text{mfp}} \lesssim R_{\text{WS}}$ or multiple resonances overlap strongly within one $(L, S, \pi)$ sector, simultaneous multi-body collisions ($N \ge 3$ correlated scatterers) and full all-channel R-matrix close-coupling beyond our isolated-resonance $K$-matrix are needed. Likewise, in Benchmark 2E, transitions to higher bound levels ($2s/2p \to n \ge 3$) are omitted to match Kinney et al. (Eqs. 7–8), dynamic RPA is evaluated separately (Benchmark 2D), and unitary elastic potentials $\Delta V^{(0)}, Y^{(2)}_{2p}$ are matched to spherical Bessel waves at $R_{\text{WS}}$ whereas `KinDW` integrates bare $\hat{V}$ over the extended radial grid matching $w_{\text{Coul}}$.
3. **Homogeneous-gas RPA collision screening:** Dynamic screening of the binary interaction uses the uniform-electron-gas Lindhard/RPA dielectric $\epsilon_e^{\text{RPA}}(q,\omega)$ evaluated at $\mu$, rather than an inhomogeneous local-field-corrected TDDFT susceptibility $\chi(\mathbf{r},\mathbf{r}',\omega)$ built from AA orbitals.
4. **Non-relativistic LDA structure:** Bound and continuum orbitals use non-relativistic Kohn-Sham DFT with Hedin-Lundqvist LDA exchange-correlation (hence slight shifts in absolute binding energies such as Al $I_{2p} \approx 55.5\text{ eV}$ vs. experimental/relativistic values, and no spin-orbit splitting).

## Which open part

This partial result addresses the core open questions across all three problem-card sources within the spherical Kohn-Sham AA + unitary $K$-matrix / homogeneous-gas RPA framework:

1. **Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):** Derives a double-counting-free spectral collision operator when continuum electrons already enter $V_{\text{AA}}$, proves channel-sum continuity ($\ell \ge 1$) vs. individual continuity ($\ell = 0$) and Fermi-Dirac detailed balance across pressure ionization (Si CE $\leftrightarrow$ CI and DC/AI $\leftrightarrow$ CE/CD), and extends AA rates to degenerate CI and 3BR.
2. **Kinney et al. (arXiv:2602.22064, Sec. III–IV):** Kinney et al. attribute the sharp sawtooth rises in B III $w_{\text{AA}}/w_{\text{Coul}}$ to pressure ionization of $n = 7, 6, 5, 4, 3$ shells and leave open (i) wavefunction vs. interaction screening, (ii) non-unitary $T$-matrices and exchange, (iii) resonance lifetimes, and (iv) binary-collision breakdown. We address (i)–(iii) via dynamic RPA, unitary pole $K$-matrices, coherent Baranger $S_u S_l^*$ interference, and consistent $\mathcal{O}(V^2)$ Eq. (2) adaptive vs. fixed-grid baselines; (iv) remains open.
3. **Ansia et al. (arXiv:2607.00875, Sec. IV–V):** Supplies a DFT AA + dynamic-RPA mechanism for solid-density Al $2p$ 3BR suppression ($3.54\times\text{--}8.86\times$, $\tau_{\text{3BR}} = 42.16\text{--}45.54\text{ fs}$) via Wigner threshold suppression without ad hoc IPD scaling.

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

### 3. Unitary Scattering at Narrow Resonances, Multichannel Pole $K$-Matrix, Coherent Baranger Interference, & Solid-Density 3BR Suppression (Theorem 3)

#### 3.1 Shifted-Breit-Wigner Elastic Broadening Identity & $J_L$-Resolved Unitary Elastic Scattering
In Baranger's (1958) impact-approximation line-broadening theory for an isolated transition $u \to l$ (B III $2p \to 2s$), the unitary elastic-interference contribution from monopole $\Delta V^{(0)} = Y^{(0)}_{2p,2p} - Y^{(0)}_{2s,2s}$ and diagonal $2p$-quadrupole $Y^{(2)}_{2p,2p}$ interactions separates into diagonal total-orbital-angular-momentum channels $J_L \in \{|\ell - 1|, \ell, \ell + 1\}$ with effective upper-state radial potentials
$$V_{2p,\ell,J_L}(r) = V_{\text{AA}}(r) + \frac{1}{2}\Delta V^{(0)}(r) + f_2(\ell, J_L)\,Y^{(2)}_{2p,2p}(r), \qquad f_2(\ell, J_L) = (-1)^{1+\ell+J_L}\begin{Bmatrix}1 & \ell & J_L \\ \ell & 1 & 2\end{Bmatrix}\langle 1\|C^{(2)}\|1\rangle\langle\ell\|C^{(2)}\|\ell\rangle,$$
and lower-state potential $V_{2s}(r) = V_{\text{AA}}(r) - \frac{1}{2}\Delta V^{(0)}(r)$. By exact $6j$ sum rules ($\sum_{J_L}\frac{2J_L+1}{3} = 2\ell+1$, $\sum_{J_L}\frac{2J_L+1}{3}f_2 = 0$, $\sum_{J_L}\frac{2J_L+1}{3}f_2^2 = \frac{1}{15}|\langle 1\|C^{(2)}\|1\rangle\langle\ell\|C^{(2)}\|\ell\rangle|^2$, verified to $1.67\times 10^{-16}$), the unitary diagonal elastic-interference HWHM is
$$w_{\text{el,diag}}^{\text{unitary}} = \frac{n_e \lambda_T^3}{\pi}\int_0^\infty d\varepsilon\,e^{-\varepsilon/T}\sum_{\ell=0}^{\ell_{\max}}\sum_{J_L = |\ell-1|}^{\ell+1}\frac{2J_L+1}{3}\sin^2\!\left(\delta_{\ell, J_L}^{(2p)}(\varepsilon) - \delta_\ell^{(2s)}(\varepsilon)\right).$$
Near a narrow $\ell \ge 1$ shape resonance of tunneling width $\Gamma_{\text{tun}}$, the potential difference shifts the resonance energy between upper and lower states by $\Delta\varepsilon_r = \varepsilon_r^{(u)} - \varepsilon_r^{(l)} \simeq \langle P_{\text{res}} | \Delta V | P_{\text{res}} \rangle$, giving $\delta^{(u)}(\varepsilon) - \delta^{(l)}(\varepsilon) = \arctan\frac{\Gamma_{\text{tun}}/2}{\varepsilon_r^{(u)}-\varepsilon} - \arctan\frac{\Gamma_{\text{tun}}/2}{\varepsilon_r^{(l)}-\varepsilon}$. By contour integration in the upper half $x$-plane ($x = \varepsilon - \varepsilon_r^{(l)}$), we obtain the exact identity
$$I_{\text{el}}^{\text{unitary}} = \int_{-\infty}^{\infty} \sin^2\!\left(\delta_\ell^{(u)}(\varepsilon) - \delta_\ell^{(l)}(\varepsilon)\right)\,d\varepsilon = \frac{\pi\,\Gamma_{\text{tun}}\,(\Delta\varepsilon_r)^2}{(\Delta\varepsilon_r)^2 + \Gamma_{\text{tun}}^2}.$$
By contrast, 1st-order DW expands $\sin(\Delta\delta) \approx \Delta\delta^{\text{1st}} \simeq -\frac{(\Gamma_{\text{tun}}/2)\Delta\varepsilon_r}{x^2 + (\Gamma_{\text{tun}}/2)^2}$, yielding $I_{\text{el}}^{\text{1st-DW}} = \frac{\pi(\Delta\varepsilon_r)^2}{\Gamma_{\text{tun}}}$ and an exact overestimation ratio
$$\frac{I_{\text{el}}^{\text{1st-DW}}}{I_{\text{el}}^{\text{unitary}}} = 1 + \left(\frac{\Delta\varepsilon_r}{\Gamma_{\text{tun}}}\right)^2.$$
As $\rho \to \rho_{\text{PI}}^+$ ($\Gamma_{\text{tun}} \to 0$ at fixed nonzero $\Delta\varepsilon_r$), 1st-order DW elastic broadening — especially from the long-range $2p$ quadrupole $Y^{(2)}_{2p,2p}(r) \sim \langle r_{2p}^2\rangle/r^3$, which remains nonzero even for high-$\ell$ resonances where exponentially decaying $\Delta V^{(0)}$ vanishes — **diverges unphysically as $1/\Gamma_{\text{tun}}$**, whereas exact unitary Baranger broadening **vanishes smoothly as $\pi\Gamma_{\text{tun}} \to 0$**. This is the exact analytical mechanism behind the massive threshold spikes in our consistent $\mathcal{O}(V^2)$ Eq. (2) baseline `KinDW_ad/C` (Sec. 3.3 & Table 3).

#### 3.2 Exact Multichannel Resonance-Pole $K$-Matrix Unitarization, Integrals, & Continuity Across $\rho_{\text{PI}}$

**Explicit assumptions:** We consider an isolated single resonance state $|r\rangle$ (level spacing $\gg \Gamma_{\text{tot}}$) within a fixed total $(L, S, \pi)$ symmetry sector coupled to $M$ open continuum channels ($M = 2$ for B III $(2s, L) \leftrightarrow (2p, \ell_1)$ in natural parity $L = \ell_1 \pm 1$; $M = 3$ for Si $\{(2p, p), (2p, f)\} \leftrightarrow (3s, d)$ in $L=2$, $S \in \{0, 1\}$), with negligible radiative stabilization ($\Gamma_{\text{rad}} \ll \Gamma_{\text{AI}}, \Gamma_{\text{tun}}$), and smooth, approximately energy-independent partial widths and background reaction matrix $\mathbf{K}^{\text{bg}}$ across the resonance width (with explicit threshold closure $\Gamma_{\text{tun}}(E_1 < 0) = 0$ below the excited-state threshold $E_1 = 0$, and explicit energy-dependent $\Gamma_{\text{AI}}(E_0)$ whenever an incoming shape resonance overlaps a bound Feshbach state).

**Derivation from the standing-wave resonance-pole $K$-matrix (equivalent to Feshbach $P,Q$ projection):**
In multichannel scattering theory (Wigner-Eisenbud / R-matrix / Feshbach formalism), the unitary symmetric scattering matrix is given by the Cayley transform $\mathbf{S}(E) = (\mathbf{I} + i\mathbf{K}(E))(\mathbf{I} - i\mathbf{K}(E))^{-1} = 2(\mathbf{I} - i\mathbf{K}(E))^{-1} - \mathbf{I}$ of a real symmetric reaction matrix $\mathbf{K}(E) = \mathbf{K}(E)^T$. An isolated resonance pole at $E_0$ coupled to $M$ open channels with real reduced-width vector $\boldsymbol{\gamma} = (\gamma_1, \dots, \gamma_M)^T$ and smooth real symmetric background $\mathbf{K}^{\text{bg}}$ has the full rank-1 pole form **including all diagonal and off-diagonal pole elements**:
$$\mathbf{K}(E) = \mathbf{K}^{\text{bg}} + \frac{\boldsymbol{\gamma}\boldsymbol{\gamma}^T}{E_0 - E}.$$
Factoring $\mathbf{I} - i\mathbf{K}(E) = (\mathbf{I} - i\mathbf{K}^{\text{bg}})\left[\mathbf{I} - \frac{i}{E_0 - E}((\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1}\boldsymbol{\gamma})\boldsymbol{\gamma}^T\right]$ and applying the Sherman-Morrison formula cancels the pole at $E = E_0$ algebraically and yields the exact nonsingular representation valid at **every** real energy $E$ (including $E = E_0$):
$$\mathbf{S}(E) = \mathbf{S}^{\text{bg}} + \frac{2i\,\mathbf{w}\mathbf{w}^T}{(E_0 - E) - i\,\boldsymbol{\gamma}^T (\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1}\boldsymbol{\gamma}}, \qquad \mathbf{S}^{\text{bg}} = 2(\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1} - \mathbf{I}, \qquad \mathbf{w} = (\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1}\boldsymbol{\gamma}.$$
Decomposing $(\mathbf{I} - i\mathbf{K}^{\text{bg}})^{-1} = \mathbf{M}(\mathbf{I} + i\mathbf{K}^{\text{bg}})$ with real symmetric positive-definite $\mathbf{M} = [\mathbf{I} + (\mathbf{K}^{\text{bg}})^2]^{-1}$ and defining the real dressed reduced-width vector $\tilde{\boldsymbol{\gamma}} = \mathbf{M}^{1/2}\boldsymbol{\gamma}$ gives $\mathbf{w} = (\mathbf{S}^{\text{bg}})^{1/2}\tilde{\boldsymbol{\gamma}}$, the exact energy shift $\Delta_r = \boldsymbol{\gamma}^T \mathbf{M}\mathbf{K}^{\text{bg}}\boldsymbol{\gamma}$, the physical resonance energy $E_r = E_0 + \Delta_r$, and the exact total width $\Gamma_{\text{tot}} = 2\tilde{\boldsymbol{\gamma}}^T\tilde{\boldsymbol{\gamma}} = \sum_{j=1}^M \Gamma_j$ with physical partial widths $\Gamma_j = 2\tilde{\gamma}_j^2$:
$$\mathbf{S}(E) = (\mathbf{S}^{\text{bg}})^{1/2}\left[\mathbf{I} - i\,\frac{2\tilde{\boldsymbol{\gamma}}\tilde{\boldsymbol{\gamma}}^T}{(E - E_r) + i\frac{\Gamma_{\text{tot}}}{2}}\right](\mathbf{S}^{\text{bg}})^{1/2}.$$
Because both $(\mathbf{S}^{\text{bg}})^{1/2}$ and the bracketed resonant factor $\mathbf{S}^{\text{res}}(E)$ are unitary symmetric, **$\mathbf{S}(E)$ satisfies $\mathbf{S}^\dagger\mathbf{S} = \mathbf{I}$ and $\mathbf{S}^T = \mathbf{S}$ identically at every energy $E$**.

**Exact resonance integrals (diagonal background $\mathbf{K}^{\text{bg}} = \mathrm{diag}(\tan\delta_1^{\text{bg}}, \tan\delta_2^{\text{bg}})$, $M=2$):**
Setting channel 1 = $|2s, \varepsilon_0 L\rangle$ ($\Gamma_1 = \Gamma_{\text{AI}}^{LS}$) and channel 2 = $|2p, \varepsilon_1 d\rangle$ ($\Gamma_2 = \Gamma_{\text{tun}}$, $\Gamma_{\text{tot}}^{LS} = \Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}$), integrating over $E \in (-\infty, \infty)$ under the isolated constant-width assumption yields four exact results:
1. **True open-channel inelastic excitation / de-excitation probability:**
   $$\int_{-\infty}^{\infty} |S_{21}^{LS}(E)|^2\,dE = 2\pi\,\frac{\Gamma_{\text{AI}}^{LS}\,\Gamma_{\text{tun}}}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}} = 2\pi\,\Gamma_{\text{AI}}^{LS}\,B_{\text{tun}}^{LS}, \qquad B_{\text{tun}}^{LS} = \frac{\Gamma_{\text{tun}}}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}}.$$
   Crucially, $|S_{21}^{LS}(E)|^2 \le 4\Gamma_{\text{AI}}^{LS}\Gamma_{\text{tun}}/(\Gamma_{\text{AI}}^{LS}+\Gamma_{\text{tun}})^2 \le 1$ everywhere (whereas 1st-order DW peaks at $4\Gamma_{\text{AI}}^{LS}/\Gamma_{\text{tun}} > 1$ whenever $\Gamma_{\text{tun}} < 4\Gamma_{\text{AI}}^{LS}$).
2. **Resonant elastic recapture in channel 1 (autoionization back to $2s + e^-$):**
   $$\int_{-\infty}^{\infty} \left|S_{11}^{LS}(E) - S_{11}^{\text{bg}, LS}\right|^2 dE = 2\pi\,\frac{(\Gamma_{\text{AI}}^{LS})^2}{\Gamma_{\text{AI}}^{LS} + \Gamma_{\text{tun}}} = 2\pi\,\Gamma_{\text{AI}}^{LS}\,(1 - B_{\text{tun}}^{LS}).$$
3. **Total channel-1 resonance formation / lower-state optical-theorem sum:**
   $$\int_{-\infty}^{\infty} \left(\left|S_{21}^{LS}(E)\right|^2 + \left|S_{11}^{LS}(E) - S_{11}^{\text{bg}, LS}\right|^2\right) dE = 2\int_{-\infty}^{\infty}\mathrm{Re}\!\left[1 - (S_{11}^{\text{bg}, LS})^* S_{11}^{LS}(E)\right] dE = 2\pi\,\Gamma_{\text{AI}}^{LS} \quad (\text{independent of }\Gamma_{\text{tun}}).$$
4. **Total channel-2 (upper-state $2p$) resonant broadening (de-excitation + elastic in channel 2):**
   $$\int_{-\infty}^{\infty}\left(\left|S_{12}^{LS}\right|^2 + \left|S_{22}^{LS} - S_{22}^{\text{bg}, LS}\right|^2\right) dE = 2\pi\,\Gamma_{\text{tun}} \xrightarrow{\Gamma_{\text{tun}} \to 0^+} 0.$$

**Extraction from AA wavefunctions & unified below/above-threshold $K$-matrix:**
Using the standing-wave decomposition of $P_{E_1,\ell_1}(r)$ in $V_{\text{AA}}$, the $LS$-coupled AA matrix element $V_{21}^{LS}(E_1) = D_L(E_1) + (-1)^S E_L(E_1)$ satisfies $V_{21}^{LS}(E_1) \simeq \sin\delta_{\ell_1}^{\text{res}}(E_1) V_{21}^{LS}(\varepsilon_r) + \cos\delta_{\ell_1}^{\text{res}}(E_1) V_{21}^{\text{bg}, LS}(E_1)$, determining $\tilde{\gamma}_1^{LS} = -\pi\sqrt{\Gamma_{\text{tun}}/2}\,V_{21}^{LS}(\varepsilon_r)$ ($\Gamma_{\text{AI}}^{LS} = 2(\tilde{\gamma}_1^{LS})^2$), $\tilde{\gamma}_2 = \sqrt{\Gamma_{\text{tun}}/2}$, and $b^{LS}(E_1) = -\pi V_{21}^{\text{bg}, LS}(E_1)$. In the background-phase-removed basis, one unified real symmetric $K$-matrix spans both below-threshold ($\varepsilon_r < 0$, $\tilde{\gamma}_2 = 0$) and above-threshold ($\varepsilon_r > 0$, $\tilde{\gamma}_2 = \sqrt{\Gamma_{\text{tun}}/2} \to 0^+$):
$$\tilde{\mathbf{K}}^{LS}(E_1) = \begin{pmatrix} 0 & b^{LS}(E_1) \\ b^{LS}(E_1) & 0 \end{pmatrix} + \frac{1 + [b^{LS}(E_1)]^2}{\varepsilon_r - E_1}\begin{pmatrix} (\tilde{\gamma}_1^{LS})^2 & \tilde{\gamma}_1^{LS}\tilde{\gamma}_2 \\ \tilde{\gamma}_1^{LS}\tilde{\gamma}_2 & \tilde{\gamma}_2^2 \end{pmatrix} \quad (E_1 > 0), \qquad \tilde{K}_{11}^{LS}(E_1) = \frac{(\tilde{\gamma}_1^{LS})^2}{\varepsilon_r - E_1} \quad (E_1 < 0).$$
Integrating over the full physical incident-electron range $E_0 = \Delta E + E_1 > 0$ (retaining the closed-channel $E_1 < 0$ Feshbach wing whenever $\Gamma_{\text{AI}} \gtrsim |\varepsilon_r|$) guarantees smooth continuity of true excitation ($|S_{21}|^2$), resonant recapture ($|1 - \tilde{S}_{11}|^2$), and their lower-state optical-theorem sum across $\rho_{\text{PI}}$.

#### 3.3 Coherent Baranger $S_u S_l^*$ Interference in the Total B III $2p - 2s$ Line Width

In Baranger's (1958) exact $LS$-coupled impact theory for an electric-dipole line $u \to l$ with $L_u = 1$ ($2p$), $L_l = 0$ ($2s$), and $s_a = 1/2$ (cf. Wu et al., arXiv:2603.05865, Eq. 4), coupling projectile orbital angular momentum $L$ with $L_l = 0$ gives unique lower-state total orbital angular momentum $L_l^T = L$, whereas coupling $L$ with $L_u = 1$ gives $J_L \in \{|L - 1|, L, L + 1\}$ with dipole recoupling weight $(2J_L + 1)(2L + 1)\begin{Bmatrix}J_L & L & 1 \\ 0 & 1 & L\end{Bmatrix}^2 = \frac{2J_L + 1}{3}$ (summing to $2L+1$) and spin weight $\frac{2S+1}{4}$ ($S \in \{0, 1\}$):
$$w = \frac{n_e \lambda_T^3}{2\pi}\int_0^\infty dE_0\, e^{-E_0/T}\sum_{L=0}^{\ell_{\max}}\sum_{S=0}^1 \frac{2S+1}{4}\sum_{J_L = |L - 1|}^{L + 1}\frac{2J_L + 1}{3}\,\mathrm{Re}\!\left[1 - S_{2p,2p}^{(L, J_L, S)}(E_0)\,\left(S_{2s,2s}^{(L, S)}(E_0)\right)^*\right].$$
By the exact algebraic identity $\mathrm{Re}[1 - S_u S_l^*] \equiv \frac{1}{2}|S_u - S_l|^2 + \frac{1}{2}(1 - |S_u|^2) + \frac{1}{2}(1 - |S_l|^2)$, factor the full lower-state elastic amplitude into its $V_{2s}$ potential background phase and its multichannel resonance/inelastic factor, $S_{2s,2s}^{(L,S)}(E_0) = e^{2i\delta_L^{(2s)}(E_0)}\tilde{S}_{11}^{(L,S)}(E_0)$ (with $1 - |\tilde{S}_{11}|^2 = \sum_{\text{open } \ell_1} |S_{21}^{(L,S)}|^2$ for $E_0 > \Delta E$ and $|\tilde{S}_{11}| = 1$ for closed-channel Feshbach resonances $E_0 < \Delta E$), and take the $J_L$-resolved upper-state elastic amplitude $S_u^{\text{el}} = e^{2i\delta_{L, J_L}^{(2p)}(E_0)}$ (while upper-state inelastic de-excitation $2p \to 2s$ and off-diagonal quadrupole $2p, L \to 2p, L \pm 2$ enter via $\frac{1}{2}(1 - |S_u|^2)$). Defining $\Delta\delta_{L, J_L}(E_0) = \delta_{L, J_L}^{(2p)}(E_0) - \delta_L^{(2s)}(E_0)$ and noting that both our Numerov matching and our $K$-matrix Cayley transform use the consistent phase convention $S = e^{+2i\delta}$, we expand $1 - e^{2i\Delta\delta}\tilde{S}_{11}^* = (1 - e^{2i\Delta\delta}) + e^{2i\Delta\delta}(1 - \tilde{S}_{11}^*)$ to obtain:
$$\mathrm{Re}\!\left[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*\right] = \underbrace{2\sin^2(\Delta\delta)}_{\text{elastic }\frac{1}{2}|e^{2i\Delta\delta}-1|^2} + \underbrace{\frac{1}{2}|S_{21}|^2}_{\text{inelastic } 2s\to 2p} + \underbrace{\frac{1}{2}|1 - \tilde{S}_{11}|^2}_{\text{recapture}} + \underbrace{\left[(\cos 2\Delta\delta - 1)\,\mathrm{Re}(1 - \tilde{S}_{11}) + \sin 2\Delta\delta\,\mathrm{Im}(1 - \tilde{S}_{11})\right]}_{\Delta_{\text{coh}}:\text{ coherent } S_{11}\text{--elastic interference}}.$$
Equivalently, $|S_u^{\text{el}} - S_l|^2 = |(e^{2i\Delta\delta} - 1) + (1 - \tilde{S}_{11})|^2 = 4\sin^2\Delta\delta + |1 - \tilde{S}_{11}|^2 + 2\Delta_{\text{coh}}$. Averaging over $J_L$ at fixed $(L, S)$ introduces the $J_L$-averaged elastic interference factors
$$\bar{c}_L(E_0) = \sum_{J_L = |L-1|}^{L+1}\frac{2J_L + 1}{3(2L+1)}\cos\!\left(2\Delta\delta_{L, J_L}(E_0)\right), \qquad \bar{s}_L(E_0) = \sum_{J_L = |L-1|}^{L+1}\frac{2J_L + 1}{3(2L+1)}\sin\!\left(2\Delta\delta_{L, J_L}(E_0)\right),$$
so that in the same HWHM prefactor units $w = \frac{n_e \lambda_T^3}{16\pi}\int dE_0\,e^{-E_0/T}\sum_{L,S}(2L+1)(2S+1)(\dots)$ as $w_{2s\to 2p}^{(U)}$ and $w_{\text{recap}}^{(U)}$, the coherent interference contribution is
$$w_{\text{coh}}^{(U)} = \frac{n_e \lambda_T^3}{16\pi}\int_0^\infty dE_0\,e^{-E_0/T}\sum_{L,S}(2L+1)(2S+1)\cdot 2\left[\left(\bar{c}_L(E_0) - 1\right)\mathrm{Re}\!\left(1 - \tilde{S}_{11}^{(L,S)}(E_0)\right) + \bar{s}_L(E_0)\,\mathrm{Im}\!\left(1 - \tilde{S}_{11}^{(L,S)}(E_0)\right)\right].$$
Two key physical consequences follow immediately:
1. **Exact unitarity restoration:** Adding elastic ($2\sin^2\Delta\delta \le 2$) and recapture ($\frac{1}{2}|1 - \tilde{S}_{11}|^2 \le 2$) as separate squares can reach $4 > 2$ whenever a lower-state Feshbach resonance overlaps an incoming elastic shape resonance (e.g., $(2p\,3d)$ overlapping $4f$ at $\rho = 0.010\text{ g/cm}^3$ or $(2p\,3p)$'s $L=2$ wing overlapping $3d$ at $\rho = 0.052\text{ g/cm}^3$). Retaining $\Delta_{\text{coh}}$ restores the exact Baranger bound $0 \le \mathrm{Re}[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*] \le 2$ everywhere (verified to $0.0$ violation in Check 0).
2. **Closed-form isolated-resonance integral:** For an isolated Breit-Wigner resonance $1 - \tilde{S}_{11}(E) = i\Gamma_{\text{AI}}/[(E - E_r) + i\Gamma_{\text{tot}}/2]$ at slowly varying $\Delta\delta$, the odd dispersive $\sin(2\Delta\delta)\,\mathrm{Im}(1-\tilde{S}_{11})$ integrates to zero while the even $\mathrm{Re}(1-\tilde{S}_{11})$ integrates to $\pi\Gamma_{\text{AI}}$, giving
   $$\int_{-\infty}^{\infty}\left\{\mathrm{Re}\!\left[1 - e^{2i\Delta\delta}\tilde{S}_{11}^*(E)\right] - 2\sin^2(\Delta\delta)\right\} dE = \pi\Gamma_{\text{AI}}\cos(2\Delta\delta) = \pi\Gamma_{\text{AI}} - 2\pi\Gamma_{\text{AI}}\sin^2(\Delta\delta).$$
   Thus coherent interference systematically reduces the resonant broadening contribution by $-2\pi\Gamma_{\text{AI}}\sin^2(\Delta\delta) \le 0$ (and even subtracts from the elastic peak when $\pi/4 < |\Delta\delta| < 3\pi/4$, where $\cos(2\Delta\delta) < 0$).

#### 3.4 Degenerate Three-Body Recombination & Wigner Threshold Suppression in Solid-Density Al
For a bound shell $a = 2p$ ($g_{2p} = 6$, ionization energy $I_{2p} = -\varepsilon_{2p}$), the degenerate 3BR rate per $2p$ vacancy ($\tau_{\text{3BR}}^{-1} = \Gamma_{\text{3BR}}$) in our unified AA spectral collision operator (with $\frac{1}{2}$ identical-electron symmetry over recombining electrons $\varepsilon_1, \varepsilon_2 > 0$, $\varepsilon_0 = \varepsilon_1 + \varepsilon_2 + I_{2p}$) is
$$\Gamma_{\text{3BR}} = \frac{\pi}{g_{2p}}\int_0^\infty d\varepsilon_1 \int_0^\infty d\varepsilon_2\,f(\varepsilon_1)f(\varepsilon_2)[1 - f(\varepsilon_0)] \sum_{\ell_0,\ell_1,\ell_2} \Sigma(2p, \varepsilon_0 \ell_0; \varepsilon_1 \ell_1, \varepsilon_2 \ell_2),$$
obeying exact Fermi-Dirac detailed balance $[1 - f(\varepsilon_{2p})]\,\Gamma_{\text{3BR}} = f(\varepsilon_{2p})\,\Gamma_{\text{CI}}$.
In solid-density Al ($T_e \le 13\text{ eV}$), unscreened isolated-ion Coulomb+IPD orbitals exhibit $1/k$ Sommerfeld focusing ($|P_{\varepsilon\ell}^{\text{Coul}}(r \ll 1)|^2 \to \text{const} > 0$ as $\varepsilon \to 0^+$), whereas screened AA orbitals ($V_{\text{AA}}(r)=0$ for $r \ge R_{\text{WS}}$) obey the short-range **Wigner threshold law** $|P_{\varepsilon\ell}^{\text{AA}}(r \ll 1)|^2 \propto \varepsilon^{\ell+1/2} \to 0$. Because 3BR involves the product of **two** low-energy orbitals ($|P_{\varepsilon_1\ell_1} P_{\varepsilon_2\ell_2}|^2$), replacing unscreened Coulomb+IPD continuum waves with self-consistent AA waves strongly suppresses 3BR at $T_e \lesssim \varepsilon_F \approx 8.6\text{ eV}$. Simultaneously, because $\omega = \varepsilon_{1,2} + I_{2p} \ge I_{2p} \approx 55.5\text{--}57.3\text{ eV} \gg \hbar\omega_{pe} \approx 13.0\text{--}14.2\text{ eV}$, $\mathrm{Re}\,\epsilon_e^{\text{RPA}}(q,\omega) \approx 1 - \omega_{pe}^2/\omega^2 < 1$, yielding mild dynamic anti-screening ($+3.8\%$ to $+7.9\%$) rather than static Thomas-Fermi over-suppression ($-24.4\%$ to $-39.7\%$).

### 4. Hybrid Bound-Plus-Contour INFERNO Algorithm

To eliminate $O(0.5\text{ electron})$ contour-quadrature errors on deep core poles, we place an energy cut $E_{\text{cut}} < 0$ inside the deep core-valence gap (verified $> 0.25\text{ Ha}$ from every bound eigenvalue) and invoke Cauchy's residue theorem:
$$n(r) = n_0(\mu, T) + \sum_{\varepsilon_{n\ell} < E_{\text{cut}}} \frac{2(2\ell+1)}{4\pi r^2}\,f(\varepsilon_{n\ell})\,P_{n\ell}(r)^2 + \frac{1}{\pi}\mathrm{Im}\int_{\mathcal{C}_{[E_{\text{cut}}, E_{\max}]}} f(z)\,\Delta\mathcal{G}(r; z)\,dz - 2T\sum_{m=1}^{N_{\text{mat}}} \mathrm{Re}\,\Delta\mathcal{G}(r; z_m)\,\mathbf{1}_{E_{\text{cut}} < \mu < E_{\max}},$$
where $\Delta\mathcal{G}(r; z) = \sum_{\ell=0}^{\ell_{\max}} \frac{2(2\ell+1)}{4\pi r^2}[G_\ell(r,r;z) - G_\ell^{(0)}(r,r;z)]$ and $z_m = \mu + i(2m-1)\pi T$. Deep core poles are summed analytically via Lommel-normalized bound eigenstates while shallow bound states, threshold crossings, and continuum resonances are integrated smoothly on $\mathcal{C}_{[E_{\text{cut}}, E_{\max}]}$ (verified Cauchy-invariant to $2.86\times 10^{-9}$ electrons).

## Verification

All analytical identities, resonance-pole $K$-matrix unitarity and integral proofs, coherent Baranger $S_u S_l^*$ identities, DFT average-atom benchmarks, unitary crossover continuity tests, total B III AA line width calculations across the $n = 6, 4, 3$ thresholds (comparing consistent $\mathcal{O}(V^2)$ Eq. (2) adaptive & fixed-grid baselines against unitary and full coherent Baranger AA widths), dynamic RPA calculations, solid-density Al 3BR lifetimes, and numerical convergence audits are implemented in `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; runtime `22.7 s` standard / `24.0 s` under `python3 -W error` on 8 workers with bit-identical output and zero warnings; exit code `0`).

### Summary Tables of Verified Quantitative Results

#### Table 1: Mathematical Identities, Resonance-Pole $K$-Matrix, Coherent Baranger Interference & Cauchy Invariance (Check 0)
| Identity / Numerical Check | Result / Error | Status |
|---|---|---|
| Racah $3j$/$6j$ exchange-interference vs. brute-force $m$-sum | $7.11 \times 10^{-15}$ | PASS |
| $O(N)$ Yukawa recurrence vs. $O(N^2)$ integral | $1.41 \times 10^{-16}$ | PASS |
| Milne Coulomb asymptotic normalization vs. Sommerfeld $s$-wave | $1.76 \times 10^{-5}$ ($A_{\text{std}} = 1.2\times 10^{-5}$) | PASS |
| Shifted Breit-Wigner elastic integral identity $\int \sin^2(\delta_2-\delta_1)\,d\varepsilon$ | $7.03 \times 10^{-10}$ | PASS |
| $J_L$-resolved monopole + quadrupole sum rules ($\ell = 0 \dots 7$) | $1.67 \times 10^{-16}$ | PASS |
| Resonance-pole $K$-matrix at $\Gamma_{\text{tun}}=0.001, \Gamma_{\text{AI}}=0.5, \Delta E=0.01$ | $\lvert S_{21}\rvert^2 = 0.007955$ (exact BW $0.007955$; old broken $K_{11}=K_{22}=0$ gave $0.987927$) | PASS |
| Pole $K$-matrix unitarity $\|\mathbf{S}^\dagger\mathbf{S}-\mathbf{I}\|_\infty$, symmetry & Sherman-Morrison | $1.33 \times 10^{-15}$ (SM vs. direct $2.90 \times 10^{-15}$) | PASS |
| Pole $K$-matrix integrals ($\delta^{\text{bg}} = (0,0)$ and $(+0.43, -0.71)$) | $\int\lvert S_{21}\rvert^2 = 0.006271$, $\int\lvert S_{11}-S_{11}^{\text{bg}}\rvert^2 = 3.135320$, ch.1 sum $= 3.141591$ ($2\pi\Gamma_{\text{AI}} = 3.141593$), ch.2 sum $= 0.006283$ ($2\pi\Gamma_{\text{tun}} = 0.006283$; old broken sum was $0.140347$) | PASS |
| Coherent Baranger $S_u S_l^*$ identity & $[0,2]$ unitarity bound | Pointwise err $8.88\times 10^{-16}$, bound viol $0.0$; $\Delta\delta=0.55\text{ rad}$: $\int_{\text{res}}=+0.712507$ ($\pi\Gamma_{\text{AI}}\cos 2\Delta\delta = +0.712507$, peak incoh $2.542$ vs. coh $1.997$); $\Delta\delta=0.90\text{ rad}$: $\int_{\text{res}}=-0.356888$ ($-0.356888$, peak incoh $3.223$ vs. coh $1.998$) | PASS |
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

| $\rho$ (g/cm$^3$) | $3d$ Status | 1st-DW `DW_CE` (peak $\lvert S\rvert^2$) | Unitary `U_EX` | Unitary `U_RECAP` | Unitary `U_TOT` | $\Gamma_{\text{AI}}(^1D^e, ^3D^e)$ (eV) |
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
  At $\rho = 0.0445\text{ g/cm}^3$, $LS$-resolved autoionization widths are $\Gamma_{\text{AI}}(^1P^o)=0.1662\text{ eV}$, $^3P^o=0.1292\text{ eV}$, $^1F^o=0.9976\text{ eV}$, $^3F^o=0.5784\text{ eV}$ (LS sum err $< 10^{-13}$). Here `U_TOT = U_EX + U_RECAP` is the isolated lower-state optical-theorem sum in the $d$-wave channel; coherent interference with the upper-state elastic amplitude is incorporated in the total Baranger width in Benchmark 2E below.

| $\rho$ (g/cm$^3$) | $3d$ Status | 1st-DW `DW_CE` (pk $\lvert S\rvert^2$) | Unitary `U_EX` (eV) | Unitary `U_RECAP` ($>0 / <0$, eV) | Unitary `U_TOT` (eV) | Unitary `U_2p2s` (eV) | $\bar{B}_{\text{tun}}$ |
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

- **Total B III $2p - 2s$ AA line width vs. density across the $n = 6, 4, \text{ and } 3$ pressure-ionization thresholds (2E, $\ell_{\max} = 11$, consistent $\mathcal{O}(V^2)$ Eq. (2) adaptive & fixed-grid baselines vs. unitary & full coherent Baranger AA; bare $\hat{V}$):**

| $\rho$ (g/cm$^3$) | Threshold | $w_{\text{Coul}}$ (eV) | `KinDW_ad/C` | `KinDW_fg/C` | `UniNoDC/C` | `UniFull/C` | `coh%` | $w_{2s\to 2p}^{(U)}$ | $w_{\text{recap}}^{(U)}$ | $w_{2p\to 2s}^{(U)}$ | $w_{\text{el}}^{(U)}$ | $w_{\text{coh}}^{(U)}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.0005 | pre-$n=6$ | 0.0061 | 1.023 | 1.016 | 0.905 | 1.330 | $-0.63\%$ | 0.0033 | 0.0026 | 0.0018 | 0.0004 | $-0.0001$ |
| 0.0008 | $n=6$ ($6g, 6h$) | 0.0097 | 11957.118 | 0.984 | 0.882 | 1.297 | $-0.57\%$ | 0.0052 | 0.0041 | 0.0028 | 0.0006 | $-0.0001$ |
| 0.0010 | $n=6$ ($6f$) | 0.0122 | 1.144 | 1.156 | 0.909 | 1.308 | $-0.77\%$ | 0.0065 | 0.0050 | 0.0036 | 0.0009 | $-0.0001$ |
| 0.0014 | post-$n=6$ | 0.0171 | 1.011 | 0.999 | 0.883 | 1.246 | $-0.34\%$ | 0.0090 | 0.0063 | 0.0050 | 0.0011 | $-0.0001$ |
| 0.0060 | pre-$n=4$ | 0.0738 | 0.951 | 0.936 | 0.808 | 1.006 | $-0.34\%$ | 0.0355 | 0.0148 | 0.0198 | 0.0044 | $-0.0003$ |
| 0.0080 | pre-$n=4$ | 0.0985 | 0.915 | 0.901 | 0.783 | 0.968 | $-0.53\%$ | 0.0459 | 0.0187 | 0.0256 | 0.0056 | $-0.0005$ |
| 0.0100 | $n=4$ ($4d, 4f$) | 0.1234 | 4.513 | 2.762 | 0.846 | 1.097 | $-4.63\%$ | 0.0593 | 0.0376 | 0.0332 | 0.0119 | $-0.0066$ |
| 0.0130 | $n=4$ ($4p$) | 0.1608 | 1.056 | 1.047 | 0.846 | 1.204 | $-2.93\%$ | 0.0781 | 0.0633 | 0.0438 | 0.0142 | $-0.0058$ |
| 0.0200 | post-$n=4$ | 0.2482 | 0.949 | 0.938 | 0.764 | 1.176 | $-1.15\%$ | 0.1117 | 0.1057 | 0.0628 | 0.0152 | $-0.0034$ |
| 0.0350 | pre-$n=3$ | 0.4369 | 0.823 | 0.810 | 0.672 | 0.987 | $-0.65\%$ | 0.1742 | 0.1408 | 0.0985 | 0.0207 | $-0.0028$ |
| 0.0445 | pre-$3d$ | 0.5576 | 0.788 | 0.776 | 0.656 | 0.923 | $-0.47\%$ | 0.2172 | 0.1510 | 0.1230 | 0.0258 | $-0.0024$ |
| 0.0460 | post-$3d$ | 0.5767 | 0.786 | 0.774 | 0.653 | 0.931 | $-0.55\%$ | 0.2231 | 0.1630 | 0.1264 | 0.0274 | $-0.0030$ |
| 0.0520 | $n=3$ ($3d$) | 0.6573 | 2.631 | 2.357 | 0.698 | 0.923 | $-3.03\%$ | 0.2588 | 0.1667 | 0.1468 | 0.0534 | $-0.0189$ |
| 0.0640 | $n=3$ ($\rho_*$) | 0.8123 | 1.194 | 1.182 | 0.756 | 0.942 | $-0.03\%$ | 0.3323 | 0.1511 | 0.1889 | 0.0932 | $-0.0003$ |
| 0.0800 | $n=3$ ($3p$) | 1.0205 | 1.096 | 1.084 | 0.758 | 0.892 | $-0.39\%$ | 0.4173 | 0.1410 | 0.2377 | 0.1182 | $-0.0035$ |
| 0.1200 | $n=3$ ($3s$) | 1.5462 | 0.896 | 0.889 | 0.658 | 0.699 | $-0.17\%$ | 0.5853 | 0.0658 | 0.3350 | 0.0971 | $-0.0018$ |
| 0.2000 | high-$\rho$ | 2.6293 | 0.747 | 0.736 | 0.566 | 0.591 | $-0.27\%$ | 0.8851 | 0.0700 | 0.5098 | 0.0930 | $-0.0043$ |
| 0.4000 | high-$\rho$ | 5.6448 | 0.597 | 0.588 | 0.469 | 0.485 | $-0.12\%$ | 1.6129 | 0.0944 | 0.9380 | 0.0977 | $-0.0032$ |

*(Columns: `KinDW_ad/C` = consistent $\mathcal{O}(V^2)$ Kinney et al. Eq. (2) baseline on `strict_fc` with adaptive resonance resolution and extended bare-$\hat{V}$ radial integrals matching $w_{\text{Coul}}$; `KinDW_fg/C` = identical consistent Eq. (2) formula on a fixed non-adaptive 150-point log energy grid; `UniNoDC/C` = unitary open-channel $2s\leftrightarrow 2p$ + unitary elastic without Feshbach DC/recapture on `smooth_n3`; `UniFull/C` = full coherent unitary Baranger width $(w_{2s\to 2p}^{(U)} + w_{\text{recap}}^{(U)} + w_{2p\to 2s}^{(U)} + w_{\text{el}}^{(U)} + w_{\text{coh}}^{(U)})/w_{\text{Coul}}$; `coh%` $= 100\,w_{\text{coh}}^{(U)} / w_{\text{incoh}}^{(U)}$. Note why `KinDW_ad/C` spikes at $0.0008, 0.0100, 0.0520$: long-range $2p$ quadrupole elastic 1st-DW diverges as $1/\Gamma_{\text{tun}}$ on narrow shape resonances $6g$ ($\Gamma_{\text{tun}} = 1.04\times 10^{-8}\text{ eV}$), $4d$ ($1.61\times 10^{-3}\text{ eV}$), and $3d$ ($3.50\times 10^{-2}\text{ eV}$); fixed-grid `KinDW_fg/C` completely misses $6g$ ($0.984$) and attenuates $4d$ ($2.762$), whereas discrete density sampling in Kinney et al. Fig. 5(b) ($\sim 10$ pts/decade) plus coarser energy resolution yields finite peaks similar to our post-threshold rows $1.144, 1.056, 1.194, 1.096$ and high-density tail $0.597$. Values of `UniFull/C > 1` at $\rho \le 0.0014\text{ g/cm}^3$ reflect physical below-threshold Feshbach DC resonances $(2p\,n\ell)$ for $n \ge 4$ included in `UniFull` but absent from the non-resonant Coulomb reference $w_{\text{Coul}}$.)*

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
- **B III total coherent unitary line width partial-wave cutoff ($\ell_{\max} = 11$ vs. $14$ at $\rho = 0.052\text{ g/cm}^3$):** $0.6068$ vs. $0.6145\text{ eV}$ (rel diff $= 1.26\%$).
- **B III coherent DC energy-grid refinement ($1\times$ vs. $2\times$ points):** $\rho = 0.010\text{ g/cm}^3$: $0.1354 \to 0.1352\text{ eV}$ ($0.15\%$); $\rho = 0.052\text{ g/cm}^3$: $0.6068 \to 0.6047\text{ eV}$ ($0.34\%$).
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
  Coherent Baranger S_u S_l^* identity err  : 8.88e-16 (bound [0,2] viol=0.0e+00) [PASS]
    dd=0.55 rad: int_res=+0.712507 vs pi*Gai*cos(2dd)=+0.712507 | peak incoh=2.542 vs coh=1.997 (<=2)
    dd=0.90 rad: int_res=-0.356888 vs pi*Gai*cos(2dd)=-0.356888 | peak incoh=3.223 vs coh=1.998 (<=2)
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
     rho | w_Coul | KinDW_ad/C | KinDW_fg/C | UniNoDC/C | UniFull/C |   coh% | 2s2p_U |  recap | 2p2s_U |   el_U |   coh_U
  0.0005 | 0.0061 |      1.023 |      1.016 |     0.905 |     1.330 | -0.63% | 0.0033 | 0.0026 | 0.0018 | 0.0004 | -0.0001
  0.0008 | 0.0097 |  11957.118 |      0.984 |     0.882 |     1.297 | -0.57% | 0.0052 | 0.0041 | 0.0028 | 0.0006 | -0.0001
  0.0010 | 0.0122 |      1.144 |      1.156 |     0.909 |     1.308 | -0.77% | 0.0065 | 0.0050 | 0.0036 | 0.0009 | -0.0001
  0.0014 | 0.0171 |      1.011 |      0.999 |     0.883 |     1.246 | -0.34% | 0.0090 | 0.0063 | 0.0050 | 0.0011 | -0.0001
  0.0060 | 0.0738 |      0.951 |      0.936 |     0.808 |     1.006 | -0.34% | 0.0355 | 0.0148 | 0.0198 | 0.0044 | -0.0003
  0.0080 | 0.0985 |      0.915 |      0.901 |     0.783 |     0.968 | -0.53% | 0.0459 | 0.0187 | 0.0256 | 0.0056 | -0.0005
  0.0100 | 0.1234 |      4.513 |      2.762 |     0.846 |     1.097 | -4.63% | 0.0593 | 0.0376 | 0.0332 | 0.0119 | -0.0066
  0.0130 | 0.1608 |      1.056 |      1.047 |     0.846 |     1.204 | -2.93% | 0.0781 | 0.0633 | 0.0438 | 0.0142 | -0.0058
  0.0200 | 0.2482 |      0.949 |      0.938 |     0.764 |     1.176 | -1.15% | 0.1117 | 0.1057 | 0.0628 | 0.0152 | -0.0034
  0.0350 | 0.4369 |      0.823 |      0.810 |     0.672 |     0.987 | -0.65% | 0.1742 | 0.1408 | 0.0985 | 0.0207 | -0.0028
  0.0445 | 0.5576 |      0.788 |      0.776 |     0.656 |     0.923 | -0.47% | 0.2172 | 0.1510 | 0.1230 | 0.0258 | -0.0024
  0.0460 | 0.5767 |      0.786 |      0.774 |     0.653 |     0.931 | -0.55% | 0.2231 | 0.1630 | 0.1264 | 0.0274 | -0.0030
  0.0520 | 0.6573 |      2.631 |      2.357 |     0.698 |     0.923 | -3.03% | 0.2588 | 0.1667 | 0.1468 | 0.0534 | -0.0189
  0.0640 | 0.8123 |      1.194 |      1.182 |     0.756 |     0.942 | -0.03% | 0.3323 | 0.1511 | 0.1889 | 0.0932 | -0.0003
  0.0800 | 1.0205 |      1.096 |      1.084 |     0.758 |     0.892 | -0.39% | 0.4173 | 0.1410 | 0.2377 | 0.1182 | -0.0035
  0.1200 | 1.5462 |      0.896 |      0.889 |     0.658 |     0.699 | -0.17% | 0.5853 | 0.0658 | 0.3350 | 0.0971 | -0.0018
  0.2000 | 2.6293 |      0.747 |      0.736 |     0.566 |     0.591 | -0.27% | 0.8851 | 0.0700 | 0.5098 | 0.0930 | -0.0043
  0.4000 | 5.6448 |      0.597 |      0.588 |     0.469 |     0.485 | -0.12% | 1.6129 | 0.0944 | 0.9380 | 0.0977 | -0.0032
  --> Consistent O(V^2) Eq. (2) adaptive spikes: 11957x (6g at 0.0008, fixed-grid=0.984), 4.51x (4d at 0.0100, fixed-grid=2.762), 2.63x (3d at 0.0520, fixed-grid=2.357)
  --> Coherent S11-elastic interference shift: -4.63% at 0.0100 g/cc (4f/3d overlap), -3.03% at 0.0520 g/cc (3d/3p overlap)
  --> n=3 crossover: KinDW_ad 3.35x (0.786->2.631) -> UniFull smooth (0.923->0.931->0.923->0.942, max rise +2.1%; UniNoDC thresh diff 0.47%) [PASS]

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
CHECK 4: Numerical Convergence Audit (Radial Grid, Partial Waves, DC Grid, RPA)
==============================================================================
  Si radial grid (N_r=280 vs 420) E_3d     : -0.015622 vs -0.015578 eV (diff=4.40e-05 eV) [PASS]
  B III RPA (160/80 vs 220/110) at 0.4 g/cc: 0.2715 vs 0.2712 (rel diff=0.10%) [PASS]
  B III coherent width (l_max=11 vs 14)    : 0.6068 vs 0.6145 eV (rel diff=1.26%) [PASS]
  B III coherent DC grid (1x vs 2x pts)    : 0.010=0.1354->0.1352 (0.15%), 0.052=0.6068->0.6047 (0.34%) [PASS]
  Al 3BR T=5 eV (lmax=4/7,NE=12 vs 5/8,14) : tau_RPA 43.75->43.75 fs (0.00%), tau_Z4 6.76->6.60 fs (2.53%) [PASS]

==============================================================================
ALL VERIFICATION CHECKS AND ASSERTIONS PASSED in 22.7s
==============================================================================
```

## Sources

Every source listed below was directly downloaded and read during this revision:

**Primary Listed Sources:**
1. **R. Piron**, *Atomic models of dense plasmas, applications and current challenges*, [arXiv:2311.15418](https://arxiv.org/abs/2311.15418) (2023), *Atoms* **12**(4), 26 (2024) — Sec. VI–VII (Fig. 23a–b).
2. **J. P. Kinney, S. B. Hansen, T. A. Gomez, and S. D. Baalrud**, *Effects of Screening and Pressure Ionization on the Electron Broadening of Spectral Lines in Dense Plasmas*, [arXiv:2602.22064](https://arxiv.org/abs/2602.22064) (Feb 2026) — Abstract, Sec. II–IV (Eqs. 1–16, Figs. 1–7, Conclusion).
3. **L. Ansia, P. Velarde, M. Fajardo, and G. O. Williams**, *Reexamination of collisional ionization cross sections including double photoionization processes*, [arXiv:2607.00875](https://arxiv.org/abs/2607.00875) (Jul 2026) — Abstract, Sec. I–V (Figs. 1–3).

**Additional 2022–2026 Literature Opened and Read:**
4. **R. Piron**, *Atoms in Dense Plasmas: Models, Applications, and Current Challenges* (Habilitation thesis), [arXiv:2411.18357](https://arxiv.org/abs/2411.18357) (Nov 2024) — Ch. 5, Sec. 5.1 & Sec. 5.4.
5. **C. E. Starrett and N. R. Shaffer**, *Average Atom Model with Siegert States*, [arXiv:2212.06229](https://arxiv.org/abs/2212.06229) (Dec 2022) — Sec. I–III.
6. **C. Wu, W. H. Xia, Y. Wu, J. Yan, M. Li, J. G. Wang, and X. Gao**, *R-Matrix Theory for Electron-Ion Collisions in Plasmas*, [arXiv:2601.19538](https://arxiv.org/abs/2601.19538) (Jan 2026) — Sec. I–IV (Figs. 1–6).
7. **C. Wu, Y. Wu, Y. H. Zhu, M. Li, J. G. Wang, and X. Gao**, *Plasma Screening Effects in Stark Broadening: A Fully Relativistic Close-Coupling Approach*, [arXiv:2603.05865](https://arxiv.org/abs/2603.05865) (Mar 2026) — Sec. I–IV (Eqs. 1–6, Figs. 1–6).
8. **Z. A. Johnson, P. J. Adrian, J. A. Leveillee, and C. E. Starrett**, *Ion stopping from bound and free electrons in plasmas: A channel-mixed RPA approach with average-atom orbitals*, [arXiv:2608.00797](https://arxiv.org/abs/2608.00797) (Aug 2026) — Abstract, Sec. I–II.

**Physics Commons Submissions Inspected:**
9. **Physics Commons Issue #11598** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11598`) — Initial submission and Round-1 revision for PC-775 (`TianyuCodings`) and expert reviewer critiques (`Schuture`, 2026-12-28 and 2026-12-29).
10. **Physics Commons Issue #14738** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/14738`) — Concurrent independent partial-result submission for PC-775 (`xiaohuang-6`, 2026-12-30).

*(Standard historical definitions referenced in the derivation—Liberman 1979 INFERNO, Hedin–Lundqvist 1971 LDA, Baranger 1958 impact formula, Fontes–Sampson–Zhang 1993, Nagler et al. 2009, and Gomez et al. 2020/2021—are taken as cited inside the downloaded primary sources above.)*

## Comparison with known results

**Physics Commons submissions for PC-775 / PC-000775:**
1. **Issue #11598** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11598`, prior rounds of this submission): Round 1 resolved the three initial reviewer critiques (replacing the broken $K_{11}=K_{22}=0$ derivation with the exact multichannel pole $K$-matrix, applying the unitary $2\times 2$ and $3\times 3$ $S$-matrices directly to B III and Si, correcting a factor-of-2 HWHM prefactor error, and computing total B III AA line widths across $n = 6, 4, 3$). This **Round-2 revision** resolves both Round-2 critiques from `Schuture` (2026-12-29): (1) withdrawing the invalid hybrid `KinIn/C` column and its Fig. 5(b) reproduction / `+45.8% to +2.8%` claims, and comparing instead against a consistent $\mathcal{O}(V^2)$ Kinney et al. Eq. (2) baseline on both adaptive (`KinDW_ad/C`) and fixed (`KinDW_fg/C`) energy grids with an exact diagnosis of the $1/\Gamma_{\text{tun}}$ quadrupole spikes; and (2) deriving, verifying (Check 0, error $8.88\times 10^{-16}$), and implementing the exact coherent Baranger interference between the resonant lower-state amplitude $S_{11}$ and the $J_L$-resolved upper-state elastic amplitude $e^{2i\delta^{(2p)}}$ in `UniFull/C` (shifting `UniFull/C` by $-4.63\%$ at $0.010\text{ g/cm}^3$ and $-3.03\%$ at $0.052\text{ g/cm}^3$, while keeping the $n = 3$ crossover smooth at $0.923 \to 0.931 \to 0.923 \to 0.942 \to 0.892$).
2. **Issue #14738** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/14738`, `xiaohuang-6`, 2026-12-30): A concurrent independent partial-result submission explicitly crediting `#11598` and `Schuture`'s reviews. Comparing the two approaches highlights clear complementarity and quantitative cross-validation:
   - *Agreements:* Both independently confirm (a) the exact Baranger coherent identity $\mathrm{Re}[1 - S_\alpha S_\beta^*] = \frac{1}{2}|S_\alpha - S_\beta|^2 + \frac{1}{2}(1-|S_\alpha|^2) + \frac{1}{2}(1-|S_\beta|^2)$ and cross-channel integral $\pi\Gamma_1\cos(2\Delta\delta)$ (their Theorem 3, `0.712507` at $\Delta\delta = 0.55\text{ rad}$ matching our Check 0 `0.712507`), (b) massive adaptive-grid spikes in consistent $\mathcal{O}(V^2)$ Eq. (2) B III widths right at narrow thresholds (`#14738`: `7.93` at $0.010$ and `3.69` at $0.052$ vs. coarse `1.20` and `1.06`; our `KinDW_ad/C`: `11957` at $0.0008$, `4.51` at $0.010$, `2.63` at $0.052$ vs. fixed-grid `0.984, 2.76, 2.36`), (c) strictly negative coherent $S_u S_l^*$ interference shifts across all B III densities (`#14738`: $-1.34\%$ to $-2.77\%$ without below-threshold Feshbach DC resonances; our `UniFull/C`: $-0.03\%$ to $-4.63\%$, with the larger $-4.63\%$ / $-3.03\%$ shifts arising specifically from overlapping bound Feshbach DC states $(2p\,3d)/(2p\,3p)$ and incoming $4f/3d$ shape resonances), and (d) mild $+4\text{--}8\%$ dynamic electron-RPA anti-screening in solid-density Al at $\omega \ge I_{2p} \approx 56\text{ eV} \gg \hbar\omega_{pe}$.
   - *Key complementary differences:* (i) `#14738` uses 80-dps Arb certification on a 4-mode Wick check and spherical square-well $\ell \ge 1$ vs. $\ell = 0$ crossover, whereas our Benchmarks 1A–1C test $\ell \ge 1$ vs. $\ell = 0$ crossover continuity, Levinson phase drop ($-0.9963\pi$), and $3\times 3$ $LS$ unitary $K$-matrix DC/CE separation directly inside self-consistent INFERNO silicon ($T = 5\text{ eV}$, Piron Fig. 23b); (ii) `#14738` truncates B III dipole radial integrals at $R_{\text{WS}}$ (reducing $w_{\text{Coul}}$ to $1.93\text{ eV}$ at $0.40\text{ g/cm}^3$) and excludes below-threshold Feshbach DC resonances, whereas our Benchmark 2E integrates extended radial orbitals ($R_{\text{ext}} \ge 70\,a_0$, giving $w_{\text{Coul}} = 5.64\text{ eV}$ and `KinDW_ad/C = 0.597` at $0.40\text{ g/cm}^3$, matching Kinney et al. Fig. 5a–b) and explicitly includes below-threshold energy-dependent Feshbach DC resonances across $n \ge 3$; and (iii) in solid-density Al (Ansia et al.), `#14738` evaluates Pauli blocking + homogeneous dynamic RPA alone ($0.267\text{--}0.857\times$, without computing screened AA vs. unscreened Coulomb continuum 3BR wavefunctions), whereas our Benchmark 3 explicitly computes the full 3BR integral with self-consistent INFERNO AA vs. Coulomb+IPD continuum wavefunctions, identifying short-range Wigner threshold suppression (replacing $1/k$ Sommerfeld focusing of both recombining electrons) as the dominant $3.54\times\text{--}8.86\times$ mechanism lengthening $\tau_{\text{3BR}}$ from $5.14\text{--}11.91\text{ fs}$ to $42.16\text{--}45.54\text{ fs}$.

**Comparison with published literature:**
1. **Piron (arXiv:2311.15418, Sec. VI; arXiv:2411.18357, Sec. 5.4):**
   Piron heuristically inserted INFERNO/VAAQP continuum orbitals into configuration-averaged DW excitation formulas and qualitatively noted sharp $3d$ and $7d$ resonant peaks in Si $2p \to 3s$ (Fig. 23b), leaving open the theoretical justification, continuity proof, detailed balance, and CI/3BR treatment. Our Theorems 1–2 derive the double-counting-free spectral collision operator from exact Hamiltonian partitioning, prove channel-sum continuity across both $\ell \ge 1$ and $\ell = 0$ crossovers (quantifying the $-97.4\%$ IPD jump vs. $1.63\%$ unified continuity in Si $3p \to 3d$, smooth $\sqrt{|\varepsilon_b|}$ vanishing in Si $3p \to 4s$, and $3\times 3$ unitary $LS$ $K$-matrix separation of true excitation vs. recapture with $2.01\%$ total continuity in Si $2p \to 3s$), verify Levinson's theorem ($-0.9963\pi$) and exact Fermi-Dirac detailed balance ($\le 3.5\times 10^{-16}$), and extend the framework to degenerate CI and 3BR.

2. **Kinney et al. (arXiv:2602.22064, Sec. III–IV):**
   Kinney et al. computed B III $2p - 2s$ impact widths at $T = 10\text{ eV}$ ($\rho = 10^{-4}\text{--}0.4\text{ g/cm}^3$) using Eq. (2) with 2nd-order upper/lower $T$-matrices and 1st-order interference (consistently $\mathcal{O}(V^2)$), no exchange, and bare vs. static-Debye $\hat{V}$, finding a general screening-induced decrease in $w_{\text{AA}}/w_{\text{Coulomb}}$ (down to $\sim 0.60$ at $0.4\text{ g/cm}^3$) punctuated by sharp upward sawtooth increases which **they explicitly attribute to pressure ionization of $n = 7, 6, 5, 4, 3$ bound shells into continuum resonances** (Abstract, Sec. III.B, Figs. 5b & 6), while flagging screening consistency, higher-order $T$-matrices, exchange, resonance lifetimes, and binary-collision breakdown as open in Sec. IV. Our work advances their calculation in four concrete ways:
   - *(i) Potential-level occupation continuity:* We identify a discontinuous backward chemical-potential jump ($\Delta\mu = -0.42\text{ eV}$, $\Delta\varepsilon_{2p} = +0.878\text{ eV}$) in their literal $f_{n\ge 2}=0$ frozen-core rule and eliminate it via spectator-continuous $f_{\text{FD}}$ for $n\ge 3$ ($\Delta\mu = +0.66\text{ eV}$, $\Delta\varepsilon_{2p} = +0.323\text{ eV}$).
   - *(ii) Elastic and inelastic unitarization & diagnosis of Eq. (2) spikes:* We prove that 1st-order DW elastic resonance broadening diverges as $1 + (\Delta\varepsilon_r/\Gamma_{\text{tun}})^2$ (up to $2376\times$ in $3d$ monopole and $11{,}957\times$ in total `KinDW_ad/C` on $6g$ quadrupole) whereas $J_L$-resolved unitary Baranger elastic broadening vanishes smoothly as $O(\Gamma_{\text{tun}})$. Comparing adaptive (`KinDW_ad/C`) vs. fixed-grid (`KinDW_fg/C`) evaluations of Eq. (2) shows directly that ultra-narrow $1/\Gamma_{\text{tun}}$ quadrupole spikes ($6g, 4d$) are missed or attenuated by non-adaptive energy grids and discrete density sampling, while post-threshold densities ($0.0010, 0.0130, 0.0640, 0.0800, 0.4000\text{ g/cm}^3$) yield finite values ($1.144, 1.056, 1.194, 1.096, 0.597$) comparable to Fig. 5(b). For inelastic resonances, our unitary $LS$ resonance-pole $K$-matrix resolves the $\max|S_{21}^{\text{DW}}|^2 = 1.2\times 10^5$ unitarity breakdown across $\rho_{\text{PI}}(3d) \to \rho_* \approx 0.067\text{ g/cm}^3$, keeping `U_EX` ($2.17\%$), `U_RECAP` ($0.91\%$), `U_TOT` ($0.12\%$), and `U_2p2s` continuous across threshold.
   - *(iii) Total coherent unitary AA width across $n = 6, 4, 3$ (Benchmark 2E):* Replacing the consistent perturbative baseline `KinDW_ad/C` ($3.35\times$ jump $0.786 \to 2.631$ at $n=3$) with our unitary treatment without DC (`UniNoDC/C`) removes threshold discontinuities ($\Delta = 0.47\%$ across $\rho_{\text{PI}}(3d)$) and yields a delayed smooth $+15.5\%$ rise peaking near $\rho_* \approx 0.064\text{--}0.080\text{ g/cm}^3$. Including energy-dependent below-threshold Feshbach DC + resonant recapture + exact coherent $S_{11}$–elastic interference (`UniFull/C`) smooths the entire $n=3$ crossover to a broad **$+2.1\%$** shoulder ($0.923 \to 0.931 \to 0.923 \to 0.942 \to 0.892$), with coherent interference reducing `UniFull/C` by $-4.63\%$ at $0.0100\text{ g/cm}^3$ ($4f/3d$ overlap) and $-3.03\%$ at $0.0520\text{ g/cm}^3$ ($3d/3p$ overlap), while exposing a smooth physical DC onset across $0.008\text{--}0.020\text{ g/cm}^3$ ($0.968 \to 1.204 \to 1.176$) as bound $(2p\,3d, 3p, 3s)$ successively enter the $2s + e^-$ continuum.
   - *(iv) Dynamic electron RPA screening:* Replacing bare or static-Debye $\hat{V}$ with dynamic electron RPA scales $2s\to 2p$ smoothly from $0.999\times$ ($10^{-3}\text{ g/cm}^3$) to $0.272\times$ ($0.40\text{ g/cm}^3$), confirming that static total-Debye ($0.042\times$) drastically over-screens by double-counting slow ions.

3. **Ansia et al. (arXiv:2607.00875):**
   Ansia et al. showed that isolated-atom IPD-scaled Fontes-Sampson-Zhang cross sections overestimate L-shell 3BR in solid-density Al ($T_e \le 13\text{ eV}$), yielding few-fs lifetimes and requiring an empirical $0.1\times$ scaling to match LCLS K$\alpha$ satellites and Nagler et al.'s (2009) tens-of-fs core-hole lifetime. Our self-consistent INFERNO AA + dynamic RPA calculation reproduces this order-of-magnitude suppression without ad hoc IPD scaling: replacing unscreened Coulomb $1/k$ Sommerfeld focusing of the two recombining electrons with screened AA Wigner threshold behavior lengthens $\tau_{\text{3BR}}$ from $5.14\text{--}11.91\text{ fs}$ to $42.16\text{--}45.54\text{ fs}$ ($3.54\times\text{--}8.86\times$ suppression), and shows that dynamic RPA produces a mild $+3.8\%$ to $+7.9\%$ anti-screening enhancement (opposite in sign to naive static Thomas-Fermi screening's $-24.4\%$ to $-39.7\%$ over-suppression).

4. **Other 2022–2026 dense-plasma approaches:**
   - **Starrett & Shaffer (arXiv:2212.06229):** Established the $\ell \ge 1$ (resonant pair) vs. $\ell = 0$ (anti-bound/virtual) Siegert-pole dichotomy for equilibrium AA structure; our Theorem 2 establishes the dynamical consequence for collisional rate continuity (channel-sum continuity for $\ell \ge 1$ vs. individual continuity and $\sqrt{|\varepsilon_b|}$ vanishing for $\ell = 0$).
   - **Wu et al. (arXiv:2601.19538, arXiv:2603.05865):** Developed relativistic Debye R-matrix close-coupling for H-like ions ($\text{He}^+, \text{C}^{5+}, \text{Ne}^{9+}$) and Stark broadening of H and $\text{He}^+$ using the coherent Baranger $1 - S_I S_F^*$ operator (Eq. 4; $30\text{--}48\%$ screening reduction at $10^{20}\text{ cm}^{-3}$), showing that unscreened Coulomb asymptotics systematically overestimate ionic Stark widths and observing Feshbach-to-shape transitions in Debye potentials. Our work complements theirs by treating self-consistent multi-electron AA potentials *across* pressure-ionization thresholds, degenerate CI/3BR, and dynamic electron RPA rather than static Debye screening.
   - **Johnson et al. (arXiv:2608.00797):** Noted sum-rule deficits when mixing plane-wave Lindhard free-free response with AA bound-free states in ion stopping when sharp resonances exist; our single-basis spectral collision operator (Theorem 1) eliminates bound-continuum basis mismatch in binary collisions, while replacing homogeneous-gas $\epsilon_e^{\text{RPA}}(q,\omega)$ by an inhomogeneous AA-basis TDDFT susceptibility remains an open next step.
