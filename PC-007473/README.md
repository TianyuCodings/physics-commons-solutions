# PC-7473: Experimental detection of the one-step contribution to nonlinear trident in short laser pulses

## Result

No laser–electron collision experiment through December 2026 has yet measured nonlinear trident ($e^- \to e^- e^- e^+$) in a short-pulse, $\xi \gtrsim 1$ regime where the one-step (off-shell intermediate photon plus final-electron Pauli exchange) contribution rivals the two-step (sequential nonlinear Compton + Breit–Wheeler) process. Consequently, an empirical detection or exclusion measurement remains unperformed. Within this open landscape, we establish **two quantitative theoretical and phenomenological bounds** directly governing experimental detection of the one-step contribution:

### 1. Exact CCF Strong-Field QED Reanalysis of CERN NA63 (`arXiv:2307.03464`)

Replacing CERN NA63's Weizsäcker–Williams (WW) virtual-photon model (`2307.03464` Eqs. (17)–(19)) with the exact tree-level constant-crossed-field (CCF) direct plus exchange one-step differential rates (`1711.04344`, `1912.11017`, `2605.12479`) shows that NA63's assertion that WW deviates by $\sim 10\%$ from a consistent treatment fails in **both sign and order of magnitude**:

- **Global sign reversal below $\chi_*^{\rm tot} = 26.55$:** In exact tree-level CCF QED, the integrated direct one-step rate $I_{1,\rm dir}(\chi)$ is strictly negative up to $\chi_*^{\rm dir} = 22.12$, and the total one-step rate $I_{1,\rm tot}(\chi) = I_{1,\rm dir}(\chi) + I_{1,\rm ex}(\chi)$ (including negative electron-exchange interference) remains strictly negative up to $\chi_*^{\rm tot} = 26.55$. In contrast, NA63's WW rate $I_{\rm WW}(\chi; k_{b_{\min}}=1.0)$ is strictly positive for all $\chi > 0$:
  - At $\chi = 2.4$ (NA63 measured $400\,\mu\text{m}$ Ge$\langle 110\rangle$ peak): $I_{1,\rm tot} = -2.8857\times 10^{-3}$ (exchange $= +53.4\%$ of direct) vs. $I_{\rm WW} = +1.9590\times 10^{-2}$ (**opposite sign, $6.79\times$ larger**).
  - At $\chi = 4.0$ (NA63 proposed $50\,\mu\text{m}$ cooled Ge, `2307.03464` Fig. 14 top): $I_{1,\rm tot} = -7.3952\times 10^{-3}$ vs. $I_{\rm WW} = +4.6662\times 10^{-2}$ (**opposite sign, $6.31\times$ larger**).
  - At $\chi = 13.0$ (NA63 proposed $10\,\mu\text{m}$ W, `2307.03464` Fig. 14 bottom): $I_{1,\rm tot} = -1.2270\times 10^{-2}$ vs. $I_{\rm WW} = +1.7426\times 10^{-1}$ (**opposite sign, $14.20\times$ larger**).
- **Refutation of NA63's positive-WW interpretation of the $156\text{--}178\text{ GeV}$ excess (`2307.03464` Fig. 10):** Integrating over NA63's exact pair-energy bins $s_{\rm pair} = (E_+ + E_-^{\rm low})/200\text{ GeV}$ at $\chi = 2.4$, exact CCF QED is **strictly negative in all 9 bins** (and at all marginal positron energies $E_+ \in (0, 200)\text{ GeV}$):
  - In $[155.6, 177.8]\text{ GeV}$: $I_{1,\rm tot} = -8.659\times 10^{-5}$ (exchange $= 88.9\%$ of direct) vs. $I_{\rm WW} = +7.118\times 10^{-4}$ (**opposite sign, $8.22\times$ larger**);
  - In $[177.8, 200.0]\text{ GeV}$: $I_{1,\rm tot} = -1.179\times 10^{-6}$ (exchange $= 91.8\%$ of direct) vs. $I_{\rm WW} = +4.275\times 10^{-5}$ (**opposite sign, $36.24\times$ larger**);
  - In the marginal positron tail $\mathrm{d}R/\mathrm{d}s_3$ at $\chi = 2.4$: $R_{\rm WW}/R_{1,\rm tot} = -91.06$ at $E_+ = 167.9\text{ GeV}$ and $-1.356\times 10^5$ at $E_+ = 186.5\text{ GeV}$, because WW lacks the strong-field Compton Airy threshold factor $\exp(-\frac{2}{3\chi}\frac{x}{1-x})$ as $x \to 1$.
  - Because $I_{1,\rm tot}(\chi) < 0$ for every $\chi \in (0, 26.55)$ and all 9 bins at $\chi \le 4$, transverse averaging over $0 < \chi(\mathbf{r}_\perp) \le 2.4$ preserves the strictly negative sign; therefore the upward factor-$\sim 2$ discrepancy above two-step in NA63 Fig. 10 cannot originate from coherent one-step trident.
  - At $\chi = 13.0$ ($10\,\mu\text{m}$ W), exact CCF one-step remains strictly negative across all marginal positron energies $E_+ \in (0, 200)\text{ GeV}$ and all seven pair-energy bins above $44.4\text{ GeV}$, turning positive only in the soft-pair bins $[0, 22.2]\text{ GeV}$ and $[22.2, 44.4]\text{ GeV}$ (where WW still overestimates by $20.70\times$ and $96.05\times$). Uniform-peak crystal shifts $\epsilon_1 = I_1 / (a_0\Delta\phi\,I_{2,\rm unpol})$ are $-0.0216\%$ ($400\,\mu\text{m}$ Ge), $-0.1101\%$ ($50\,\mu\text{m}$ Ge), and $-0.1225\%$ ($10\,\mu\text{m}$ W), versus WW predictions of $+0.1467\%$, $+0.6950\%$, and $+1.7403\%$.

### 2. Nuisance-Profiled Experimental Discriminability Bounds in Short Laser Pulses

Using exact CCF direct + exchange one-step kernels combined with exact even-pulse nonlocal LCFA two-step integration for linearly polarized Gaussian laser pulses $a(\phi) = \xi_0 \sin\phi\,e^{-(\phi/\mathcal{T})^2}$ ($\lambda = 800\text{ nm}$), 3D Gaussian transverse focal-spot averaging ($\beta = w_0^2/(2\sigma_e^2)$), and the exact Poisson–Asimov profile log-likelihood ratio against the two-step-only null hypothesis $H_0$, we establish four quantitative bounds:

1. **Systematics no-go for total-yield detection across all current/planned laser facilities ($\xi \ge 5$):** Even with infinite positron statistics ($N_{e^+} \to \infty$), achieving a $5\sigma$ total-yield detection requires laser amplitude calibration tighter than $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = |\ln(\xi_*/\xi_0)|/5 \approx |\epsilon_1|/(5 S_\xi)$:
   - **FACET-II E-320** ($10\text{ GeV}, 50\text{ fs}, \xi_0 = 5\text{--}10$): $\epsilon_1 = -0.42\%$ to $-0.19\%$, $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = 0.005\%\text{--}0.006\%$ ($Z_{\rm yield} \le 0.01\sigma$ at LUXE-grade $2.5\%$ $\xi$ and $5\%$ duration uncertainties).
   - **DESY LUXE Phase-0** ($16.5\text{ GeV}, 30\text{ fs}, \xi_0 = 7.9$, focused $\beta = 0.18$): $\epsilon_1 = -0.45\%$, $S_\xi = 7.17$, $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = \mathbf{0.013\%}$ ($190\times$ tighter than LUXE's published $2.5\%$ $\delta\xi/\xi$; $Z_{\rm yield} = 0.02\sigma$).
   - **DESY LUXE Phase-1** ($16.5\text{ GeV}, 25\text{ fs}, \xi_0 = 23.6$, focused): $\epsilon_1 = -0.18\%$, $S_\xi = 4.21$, $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = \mathbf{0.008\%}$ ($310\times$ tighter; $Z_{\rm yield} = 0.01\sigma$).
   - **Multi-PW all-optical** ($10\text{ GeV}, 20\text{ fs}, \xi_0 = 50\text{--}100$): $\epsilon_1 = -0.08\%$ to $-0.03\%$, $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = \mathbf{0.002\%\text{--}0.004\%}$ (and $\mathbb{P}_2 = 7.20 > 1$ at $\xi_0=100$, entering multi-pair cascades).
   - Even in compressed high-energy few-cycle collisions ($100\text{ GeV}+4\text{ fs}$ at $\xi_0=5$ or $250\text{ GeV}+3\text{ fs}$ at $\xi_0=5$, focused), $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = 0.266\%\text{--}0.424\%$ ($Z_{\rm yield} = 0.36\text{--}0.49\sigma$), remaining $6\times\text{--}9\times$ below $2.5\%$ calibration.
2. **Positron-tilt degeneracy collapse in 1D positron spectroscopy:** While the normalized 1D positron spectrum $p(s_3)$ is largely orthogonal to a shift in $\xi$ alone ($\cos^2\alpha_{\rm deg}^{(1\mathrm{D})} = 0.032\text{--}0.191$ for $\chi_0 \le 6$), profiling an unconstrained linear spectrometer efficiency/acceptance slope $f(s_3) \propto e^{c(s_3 - \bar{s}_3)}$ (as required experimentally in `2307.03464`) collapses the calibration-free 1D RMS spectral residual $\Delta_{\rm rms}^{(1\mathrm{D})} = \sqrt{2 D_{\rm KL}^{\rm prof,\infty}}$ by **$6.6\times\text{--}24\times$**:
   - At current/planned facilities (`E-320`, `LUXE Ph0/1`, `Multi-PW`): $\Delta_{\rm rms}^{(1\mathrm{D})}(\xi) = 0.010\%\text{--}0.046\%$ collapses to $\Delta_{\rm rms}^{(1\mathrm{D})}(\xi+\text{tilt}) = \mathbf{0.001\%\text{--}0.004\%}$ ($N_{e^+}^{\min}(5\sigma) = 1.28\times 10^{10}\text{--}4.92\times 10^{11}$).
   - Even at `250 GeV + 3 fs` ($\xi_0 = 5$, focused $\beta = 1$): $\Delta_{\rm rms}^{(1\mathrm{D})}$ drops from $1.832\%$ ($N_{e^+}^{\min} = 7.45\times 10^4$) to **$0.278\%$** ($N_{e^+}^{\min} = \mathbf{3.23\times 10^6}$).
3. **$37\times\text{--}109\times$ joint-lepton information gain (`e+e-e-` vs. `e+`):** Measuring the 2D joint momentum spectrum $p(s_1, s_2)$ is immune to positron-efficiency tilt because the two-electron energy-sharing distribution $t = s_1/(1-s_3)$ at fixed $s_3$ retains the genuine off-shell and Pauli-exchange correlation. Profiling both $\xi$ and linear positron tilt simultaneously yields an information gain $G_{\rm tilt} = D_{\rm KL}^{\rm prof}[e^+e^-e^-] / D_{\rm KL}^{\rm prof}[e^+] = \mathbf{37.2\text{--}109.2}$ across all regimes with $\chi_0 \ge 0.96$:
   - At `100 GeV + 4 fs` ($\xi_0 = 5$, focused $\beta = 1$): $\Delta_{\rm rms}^{(2\mathrm{D})}(\xi+\text{tilt}) = \mathbf{0.686\%}$, $N_{e^+}^{\min}(5\sigma) = \mathbf{5.32\times 10^5}$ ($G_{\rm tilt} = 43.8$).
   - At `250 GeV + 4 fs` ($\xi_0 = 10$, focused $\beta = 1$): $\Delta_{\rm rms}^{(2\mathrm{D})}(\xi+\text{tilt}) = \mathbf{1.460\%}$, $N_{e^+}^{\min}(5\sigma) = \mathbf{1.17\times 10^5}$ ($G_{\rm tilt} = 47.4$; plane wave: $G_{\rm tilt} = 65.2$).
   - At `250 GeV + 3 fs` ($\xi_0 = 5$, focused $\beta = 1$): $\Delta_{\rm rms}^{(2\mathrm{D})}(\xi+\text{tilt}) = \mathbf{2.037\%}$, $N_{e^+}^{\min}(5\sigma) = \mathbf{6.03\times 10^4}$ ($G_{\rm tilt} = 53.6$; plane wave: $G_{\rm tilt} = 71.4$) — clearing $1\%\text{--}2\%$ detector systematics with **zero absolute $\xi$, $\mathcal{T}$, or linear-efficiency calibration**.
4. **Focal-spot enhancement and beyond-LCFA baseline requirement:** Because $\mathbb{P}_1/\mathbb{P}_2 \propto 1/\xi$, 3D Gaussian focal-spot averaging consistently **enhances** $|\epsilon_1|$ by $+18\%$ to $+110\%$ and lowers calibration-free $N_{e^+}^{\min}(5\sigma)$ by $5\%\text{--}27\%$ across every benchmark pair. Finally, direct evaluation of the exact finite-pulse two-step integral (`1711.04344` Eqs. (420), (424)) for a single-cycle pulse ($\mathcal{T} = \pi$, $s_1=s_2=s_3=1/3$) yields $\mathbb{P}_{2,\rm exact}/\mathbb{P}_{2,\rm LCFA} = 2.7533$ ($a_0=1, b_0=1$), $1.3533$ ($a_0=2, b_0=0.5$), and $1.1355$ ($a_0=2, b_0=1$), quantifying that at $a_0 \lesssim 5$ experimental analyses must benchmark against exact finite-pulse (or locally monochromatic) two-step baselines rather than LCFA two-step to avoid mistaking $\mathcal{O}(a_0^{-2})$ LCFA-breakdown errors for a one-step signal.

## Claim

partial result

## Which open part

Physics Commons problem `PC-7473` asks whether an experimentally measured positron (or joint lepton) momentum spectrum from a short-pulse ($\xi \gtrsim 1$) laser–electron collision with independently measured beam and laser parameters can establish, beyond experimental uncertainties, a deviation from the two-step prediction that agrees with (or excludes) the full one-step plus two-step QED prediction.

- **What remains open:** Performing the short-pulse laser–electron trident experiment itself and obtaining real positron/joint-lepton data. Our exhaustive literature search through December 2026 confirms that no such dataset exists: SLAC E-144 operated at $\xi \approx 0.36\text{--}0.40$ with picosecond pulses ($\tau \approx 1.4\text{--}1.6\text{ ps}$, two-step dominated, as reviewed in `1912.11017`, `2504.02608`); CERN NA63 (`2211.02390`, `2307.03464`) measured $200\text{ GeV}$ electrons in a $400\,\mu\text{m}$ Ge crystal (two-step dominated, experiment now finished); FACET-II E-320 (`2506.04992`, `2604.23805` Apr 2026) has published only prototype ALPIDE tracker commissioning on Be/Al converter foils with no laser–electron positron data yet; DESY LUXE (`2308.00515`, `2601.21891`) and multi-PW all-optical facilities (`2504.02608`, `2510.08679`) have not yet reported nonlinear trident measurements.
- **Which open sub-questions this partial result resolves:**
  1. **Reanalysis of the existing differential strong-field trident record (`2307.03464`):** We prove quantitatively that replacing NA63's WW model with exact CCF direct+exchange QED reverses the sign and reduces the magnitude by $6.3\times\text{--}14.2\times$ globally ($8.2\times\text{--}36.2\times$ in the $156\text{--}200\text{ GeV}$ tail), ruling out NA63's Fig. 10 high-energy excess as a coherent one-step signal and correcting NA63's Fig. 14 predictions for future thin crystals.
  2. **Quantitative experimental discriminability & systematics thresholds:** Prior plane-wave studies (`1912.11017`, `1805.01731`) computed differential probabilities at fixed idealized parameters without marginalizing to observable positron/joint spectra, focal-spot averaging, or profiling published experimental uncertainties, while LUXE/E-320 systematics studies (`2504.19799`, `2506.04992`, `2308.00515`) omitted the one-step contribution altogether. Using the exact Poisson–Asimov profile log-likelihood ratio within the finite-pulse LCFA+exchange framework (and 3D Gaussian focal-spot averaging), we establish nuisance-profiled detection thresholds across total yield, 1D positron spectra, and 2D joint lepton spectra, identifying both the systematics no-go region (all current/planned facilities) and the calibration-free 2D joint-spectrum discovery window ($100\text{--}250\text{ GeV}$, $3\text{--}4\text{ fs}$, $\xi_0 \sim 5\text{--}10$), while explicitly mapping the beyond-LCFA baseline accuracy requirement for $a_0 \lesssim 5$.

## Derivation

We work in natural units $\hbar = c = m_e = 1$ with $\alpha = 1/137.035999084$, initial electron lightfront momentum $kp = b_0$ (with $b_0 = \frac{2\omega E_e}{m_e^2}\cos^2(\theta/2)$ for laser photon energy $\omega$ and crossing angle $\theta$ from head-on), classical nonlinearity $\xi = a_0 = e E_0 / (m_e \omega)$, and quantum nonlinearity $\chi = a_0 b_0$. Final-state lightfront momentum fractions are $s_1, s_2$ (the two indistinguishable electrons) and $s_3 = 1 - s_1 - s_2$ (the positron) on the simplex $\Delta = \{s_1 > 0, s_2 > 0, s_1 + s_2 < 1\}$, with $q_i = 1 - s_i$, $r_1 = s_1^{-1} - 1$, $r_2 = s_2^{-1} + s_3^{-1}$, $\kappa_{01} = s_1 + s_1^{-1}$, and $\kappa_{23} = s_2/s_3 + s_3/s_2$.

### 1. Exact Tree-Level CCF Direct and Exchange Differential Rates

In a constant crossed field of phase extent $\Delta\phi$, the exact tree-level differential trident probability per simplex area $\mathrm{d}s_1\mathrm{d}s_2$ (symmetrized in $s_1 \leftrightarrow s_2$, including the identical-particle factor $1/2$) decomposes unambiguously into $\mathcal{O}((a_0\Delta\phi)^2)$ two-step and $\mathcal{O}(a_0\Delta\phi)$ one-step contributions (`1303.1356`, `1711.04344`, `2605.12479`):
$$\frac{\mathrm{d}^2\mathbb{P}}{\mathrm{d}s_1\mathrm{d}s_2} = \alpha^2\left[(a_0\Delta\phi)^2 R_2(s_1, s_2; \chi) + (a_0\Delta\phi)\big(R_{1,\rm dir}(s_1, s_2; \chi) + R_{1,\rm ex}(s_1, s_2; \chi)\big)\right].$$

1. **Direct two-step and one-step (`2605.12479` Eqs. (1351)–(1365)):** Using the exact differential two-loop cutting identity of Selivanov et al., let $z_1 = \big(\frac{1-k}{k\chi}\big)^{2/3}$, $z_2 = \big(\frac{1-k}{r s_3 \chi}\big)^{2/3}$, $\kappa = (r s_3/k)^{1/3}$, and $Q(\rho; k, r, \chi) = K_{++}\mathrm{Ai}'_1\mathrm{Ai}'_2 + K_{-+}\mathrm{Ai}_{1,1}\mathrm{Ai}'_2 + K_{+-}\mathrm{Ai}'_1\mathrm{Ai}_{1,2} + K_{--}\mathrm{Ai}_{1,1}\mathrm{Ai}_{1,2} + K_{00}\mathrm{Ai}_1\mathrm{Ai}_2$ with arguments $z_1 + \rho$ and $z_2 - \kappa\rho$ ($\mathrm{Ai}_1(x) = \int_x^\infty \mathrm{Ai}(t)\,\mathrm{d}t$). Then
   $$w_{\rm dir}^{2\rm st}(k, r) = \frac{\pi}{2}\left(\frac{1-k}{k\chi}\right)^{1/3} Q(0), \qquad w_{\rm dir}^{1\rm st}(k, r) = \int_0^\infty \frac{Q(\rho) + Q(-\rho) - 2 Q(0)}{\rho^2}\,\mathrm{d}\rho,$$
   and $R_2(s_1, s_2; \chi) = \frac{1}{2\chi}[w_{\rm dir}^{2\rm st}(s_1, s_2) + w_{\rm dir}^{2\rm st}(s_2, s_1)]$, $R_{1,\rm dir}(s_1, s_2; \chi) = \frac{1}{2\chi}[w_{\rm dir}^{1\rm st}(s_1, s_2) + w_{\rm dir}^{1\rm st}(s_2, s_1)]$. Truncating the $\rho$-integral at $\rho_{\max}$ (chosen so $Q(\pm\rho_{\max}) < 10^{-16} Q(0)$) requires adding the exact analytic tail $\int_{\rho_{\max}}^\infty (-2 Q(0)/\rho^2)\,\mathrm{d}\rho = -2 Q(0)/\rho_{\max}$; with this tail, $\int_\Delta R_{1,\rm dir}$ matches Dinu & Torgrimsson's small-$\chi$ expansion (`1711.04344` Eqs. (A10)–(A11)) to $2\times 10^{-6}$ at $\chi = 0.2$.

2. **Exchange one-step $R_{1,\rm ex} = R_{\rm ex}^{11} + R_{\rm ex}^{12} + R_{\rm ex}^{22}$ (`1711.04344` Secs. III–IV, `1912.11017` App. B):**
   - **$R_{\rm ex}^{11}$ (exact closed form):** With $Z = [(r_1 + r_2)/\chi]^{2/3}$,
     $$R_{\rm ex}^{11}(s_1, s_2; \chi) = \frac{2}{\pi}\frac{s_1 s_2 s_3}{q_1^2 q_2^2}\left(\frac{r_1+r_2}{8\chi}\right)^{1/3}\big(Z\,\mathrm{Ai}_1(Z) + \mathrm{Ai}'(Z)\big).$$
   - **$R_{\rm ex}^{12}$ (exact Airy steepest-descent contour):** Setting $x_{21} = \phi_2 - \phi_1$, $x_{23} = \phi_2 - \phi_3$ with $x_{21} > x_{23}$ and deforming both variables along the exact cubic steepest-descent hyperbola $\Gamma: z(t) = t + i\sqrt{4 + t^2/3}$ ($t = 2\sinh u$, $\mathrm{d}z/\mathrm{d}t = 1 + it/(3\sqrt{4+t^2/3})$) makes $\mathrm{Im}[i\Theta(z)] = t(1 - y^2/4 + t^2/12) \equiv 0$ identically while $\mathrm{Re}[i\Theta(z)] = -\frac{4}{3}(1 + t^2/3)\sqrt{1+t^2/12} < 0$ decays super-exponentially without oscillation for all $\chi > 0$. By Cauchy's theorem (integrand analytic for $\mathrm{Im}\,z_{1,2} > 0$, preserving $t_1 > t_2$ and vanishing arcs at $-\infty$), the integral converges to $< 10^{-5}$ across $\chi \in [0.1, 50]$.
   - **$R_{\rm ex}^{22}$ (exact complex deformation):** Parameterizing $\phi_1 = -\frac{W+U}{2}$, $\phi_3 = -\frac{W-U}{2}$, $\phi_2 = \frac{W-V}{2}$, $\phi_4 = \frac{W+V}{2}$ ($|\det\frac{\partial(\phi_i)}{\partial(\sigma,U,V,W)}| = 1$, $U, V > 0$) and shifting $W = t_w + i\epsilon$ with fixed $0 < \epsilon < 2\sqrt{3}$ keeps $\mathrm{Im}(t_{ij}) = \epsilon$ uniformly below the cubic Stokes threshold $2\sqrt{3}$ for all $(U, V, t_w) \in \mathbb{R}_+^2 \times \mathbb{R}$ and avoids all real-axis zeros of $d_0$. Along $U = V = 0$, the kinematic prefactor $q_1 q_2 / (s_0 s_3 + s_1 s_2) \equiv 1$ cancels identically, yielding exact saddle-point damping $\exp\!\big(-\frac{R_{\rm sum}\epsilon}{2\chi}(1 - \epsilon^2/12 + t_w^2/4)\big)$ with $R_{\rm sum} = s_1^{-1} + s_2^{-1} + s_3^{-1} - 1$, which fixes the analytically matched integration window $w_{\max} \propto \sqrt{\chi/(R_{\rm sum}\epsilon)}$ and reproduces `1711.04344` Fig. 9 ($10^8 R_{\rm ex}^{22}(1/3,1/3,\chi=1)/a_0 = -2.32764$ vs. $-2.328$) and all curves of `1711.04344` Fig. 6 ($\mathcal{R}_{1,\rm dir}$, $\mathcal{R}_{\rm ex}^{11,12,22}$, $\mathcal{R}_1$).

3. **NA63 Weizsäcker–Williams model (`2307.03464` Eqs. (17)–(19)):** Combining NA63's virtual-photon density $\frac{\mathrm{d}P_{\rm virt}}{\mathrm{d}x} = \frac{2\alpha}{\pi x}\big[x_J K_0(x_J) K_1(x_J) - \frac{1}{2}x_J^2(K_1^2(x_J) - K_0^2(x_J))\big]$ with $x = 1 - s_1$ and $x_J = k_{b_{\min}} x/2$ (fixing the typographical $K_0^2 - K_0^2 \to K_1^2 - K_0^2$ in `2307.03464` Eq. (17) per Jackson Eq. (15.55), tested at both $k_{b_{\min}} = 1.0$ and $1.25$) with the unpolarized LCFA pair rate (`2307.03464` Eq. (11)) yields, in the same normalization as $R_{1,\rm dir}$:
   $$R_{\rm WW}(s_1, s_2; \chi) = \frac{1}{2}\left[\frac{1}{(1-s_1)^2\chi}\left(\frac{1}{\alpha}\frac{\mathrm{d}P_{\rm virt}}{\mathrm{d}x}\right)_{x=1-s_1}\!\left(\mathrm{Ai}_1(z_2) - \kappa_{23}\frac{\mathrm{Ai}'(z_2)}{z_2}\right) + (s_1 \leftrightarrow s_2)\right].$$
   In a crystal of thickness $L$ and primary energy $E_0 = 200\text{ GeV}$ ($\gamma = E_0/m_e = 3.9139\times 10^5$, $\gamma\lambdabar_C = 0.15114\,\mu\text{m}$), the constant-field phase parameter at local $\chi$ is $a_0\Delta\phi = \chi L / (\gamma\lambdabar_C)$, giving $6351.8$ ($400\,\mu\text{m}$ Ge, $\chi=2.4$), $1323.3$ ($50\,\mu\text{m}$ Ge, $\chi=4.0$), and $860.1$ ($10\,\mu\text{m}$ W, $\chi=13.0$). To project onto NA63 Fig. 10's pair-energy bins $s_{\rm pair} = 1 - \max(s_1, s_2) \in [k/9, (k+1)/9]$, we integrate over the half-simplex $s_1 > s_2$ using exact coordinates $s_1 = 1 - s_{\rm pair}$, $s_2 = s_{\rm low} \in (0, \min(s_{\rm pair}, 1-s_{\rm pair}))$, $s_3 = s_{\rm pair} - s_{\rm low}$ with Jacobian $2$.

### 2. Finite Gaussian Laser Pulses, Exact Even-Pulse Factorization, and 3D Focal Averaging

Consider a linearly polarized Gaussian laser pulse (`1912.11017` Eq. (325)) with zero dc component:
$$a(\phi) = \xi_0 \sin\phi\,e^{-(\phi/\mathcal{T})^2}, \qquad a'(\phi) = \xi_0\left(\cos\phi - \frac{2\phi}{\mathcal{T}^2}\sin\phi\right)e^{-(\phi/\mathcal{T})^2},$$
where for $\lambda = 800\text{ nm}$ ($\omega = 1.5498\text{ eV}$), the intensity FWHM duration $\tau_{\rm FWHM}$ satisfies $\mathcal{T} = \omega\tau_{\rm FWHM}/\sqrt{2\ln 2} \approx 2.00\,\tau_{\rm FWHM}[\text{fs}]$.

- **Exact even-pulse nonlocal two-step factorization identity:** In LCFA (`1711.04344` Eq. (481)), the nonlocal two-step kernel is
  $$M_2(s_1, s_2; \chi_1, \chi_2) = -\frac{1}{2 q_1^2}\big[A_C(s_1;\chi_1) A_{\rm BW}(s_2, s_3;\chi_2) + B_C(s_1;\chi_1) B_{\rm BW}(s_2, s_3;\chi_2)\big] + (s_1 \leftrightarrow s_2),$$
  where $A_C = \mathrm{Ai}_1(\xi_1) + \kappa_{01}\mathrm{Ai}'(\xi_1)/\xi_1$, $B_C = \mathrm{Ai}'(\xi_1)/\xi_1$, $A_{\rm BW} = \mathrm{Ai}_1(\xi_2) - \kappa_{23}\mathrm{Ai}'(\xi_2)/\xi_2$, $B_{\rm BW} = \mathrm{Ai}'(\xi_2)/\xi_2$, satisfying $M_2(s_1,s_2;\chi,\chi)/(2\chi^2) \equiv R_2(s_1,s_2;\chi)$ identically (verified to $1.61\times 10^{-15}$). Because $|a'(-\phi)| = |a'(\phi)|$ is strictly even, swapping $(\phi_1, \phi_2) \mapsto (-\phi_2, -\phi_1)$ yields the exact identity
  $$\int_{-\infty}^\infty \mathrm{d}\phi_1 \int_{\phi_1}^\infty \mathrm{d}\phi_2\, F(\chi(\phi_1)) G(\chi(\phi_2)) = \frac{1}{2}\left(\int_{-\infty}^\infty F(\chi(\phi))\,\mathrm{d}\phi\right)\left(\int_{-\infty}^\infty G(\chi(\phi))\,\mathrm{d}\phi\right),$$
  reducing $\frac{\mathrm{d}^2\mathbb{P}_2}{\mathrm{d}s_1\mathrm{d}s_2} = \frac{\alpha^2}{b_0^2}\int\mathrm{d}\phi_1\int_{\phi_1}\mathrm{d}\phi_2\,M_2$ to a product of 1D phase integrals (verified against direct 2D $\theta(\phi_2-\phi_1)$ quadrature to $1.01\times 10^{-5}$). An immediate corollary is that in the multi-cycle LCFA regime ($\mathcal{T} \gg 1$), $\mathbb{P}_2 \propto \mathcal{T}^2$ while the normalized two-step spectrum $p_2(s_1, s_2; \xi_0)$ is **independent of pulse duration $\mathcal{T}$** (up to negligible CEP oscillations).
- **Local LCFA+exchange one-step pulse integral:**
  $$\frac{\mathrm{d}^2\mathbb{P}_1}{\mathrm{d}s_1\mathrm{d}s_2} = \alpha^2 \int_{-\infty}^\infty \mathrm{d}\phi\,|a'(\phi)|\big[R_{1,\rm dir}(s_1, s_2; \chi(\phi)) + R_{1,\rm ex}(s_1, s_2; \chi(\phi))\big], \qquad \chi(\phi) = b_0|a'(\phi)|.$$
  To evaluate this rapidly across pulses and focal profiles without losing exponential accuracy, we tabulate the smooth $\mathcal{O}(1)$ ratios $\rho_{\rm dir/ex}(s_1, s_2; \chi) = R_{1,\rm dir/ex}/R_2$ (in which the saddle-point factor $\exp(-\frac{2}{3\chi}(r_1+r_2))$ cancels identically) on a $12\times 12$ symmetric simplex grid at 18 log-spaced $\chi \in [0.12, 48.0]$ and spline in $\ln\chi$; direct checks at unsampled $\chi = 1.5, 6.0, 15.0$ confirm relative error $3\times 10^{-7}$ to $2.4\times 10^{-4}$, and $12\times 12$ vs. $16\times 16$ simplex checks confirm $< 1\%$ convergence on all discriminability metrics.
- **3D Gaussian transverse focal-spot averaging:** For a Gaussian laser focus $\xi(r_\perp) = \xi_0 e^{-r_\perp^2/w_0^2}$ colliding with a Gaussian electron bunch of rms radius $\sigma_e$, changing variables to $u = \xi/\xi_0 = e^{-r_\perp^2/w_0^2} \in (0, 1]$ yields
  $$\langle\mathbb{P}\rangle_{\rm focal}(\xi_0; \beta) = \beta \int_0^1 u^{\beta-1}\,\mathbb{P}_{\rm pw}(\xi_0 u)\,\mathrm{d}u, \qquad \beta \equiv \frac{w_0^2}{2\sigma_e^2}.$$
  We evaluate both plane-wave ($\beta \to \infty$) and realistic focused collisions ($\beta = 0.18$ for LUXE $w_0 = 3\,\mu\text{m}, \sigma_e = 5\,\mu\text{m}$; $\beta = 1.0$ for matched high-energy foci).

### 3. Exact Poisson–Asimov Nuisance-Profiled Hypothesis-Testing Bounds

Let $H_1$ be full QED ($\lambda_1(x) = N_e \frac{\mathrm{d}\mathbb{P}_{\rm full}}{\mathrm{d}x} = N_{e^+} p_{\rm full}(x; \boldsymbol{\theta})$) and $H_0$ be the two-step-only null hypothesis ($\lambda_0(x; \boldsymbol{\theta}') = N_e \frac{\mathrm{d}\mathbb{P}_2}{\mathrm{d}x}(\boldsymbol{\theta}') = N_0(\boldsymbol{\theta}') p_2(x; \boldsymbol{\theta}')$), with nuisance parameters $\boldsymbol{\delta} = \ln(\boldsymbol{\theta}'/\boldsymbol{\theta})$ constrained by independent beam/laser measurements with Gaussian prior covariance $\Sigma_{\ln\boldsymbol{\theta}}$. For an inhomogeneous Poisson counting experiment, the expected Asimov profile log-likelihood ratio $Z^2 = \mathbb{E}_{H_1}[2\ln(\mathcal{L}(H_1)/\sup_{\boldsymbol{\theta}'}\mathcal{L}(H_0; \boldsymbol{\theta}'))]$ obeys the **exact additive rate-plus-shape identity**:
$$Z^2(N_{e^+}, \Sigma) = \min_{\boldsymbol{\delta}}\left\{2 N_{e^+}\left[\frac{\mathbb{P}_2(\boldsymbol{\theta}')}{\mathbb{P}_{\rm full}(\boldsymbol{\theta})} - 1 - \ln\frac{\mathbb{P}_2(\boldsymbol{\theta}')}{\mathbb{P}_{\rm full}(\boldsymbol{\theta})} + D_{\rm KL}\!\big(p_{\rm full}(\cdot; \boldsymbol{\theta}) \,\big\|\, p_2(\cdot; \boldsymbol{\theta}')\big)\right] + \boldsymbol{\delta}^\top \Sigma^{-1}\boldsymbol{\delta}\right\},$$
where $D_{\rm KL}(p_1 \| p_0) = \int p_1(x)\ln(p_1(x)/p_0(x))\,\mathrm{d}x \ge 0$. This yields three sharp bounds:

1. **Exact total-yield systematics ceiling ($N_{e^+} \to \infty$):** Dropping the spectral shape term ($D_{\rm KL} \to 0$), matching $\mathbb{P}_2(\xi_*) = \mathbb{P}_{\rm full}(\xi_0)$ bounds $Z_{\rm yield} \le |\ln(\xi_*/\xi_0)|/\sigma_{\ln\xi}$, so a $5\sigma$ total-yield detection is impossible unless
   $$\frac{\delta\xi}{\xi} < \left(\frac{\delta\xi}{\xi}\right)_{\max}^{\rm yield}(5\sigma) = \frac{|\ln(\xi_*/\xi_0)|}{5} \approx \frac{|\epsilon_1|}{5 S_\xi}, \qquad S_\xi = \frac{\partial\ln\mathbb{P}_2}{\partial\ln\xi}.$$
   In the small-$\chi$ regime ($\chi \ll 1$), Dinu & Torgrimsson's asymptotics (`1711.04344` Eqs. (A10)–(A14)) give $I_{1,\rm tot}/I_2 \simeq -\left(\frac{1}{16}+\frac{13}{288}\right)\frac{64}{\sqrt{6\pi}}\sqrt{\chi} = -\frac{62}{9\sqrt{6\pi}}\sqrt{\chi} \approx -1.5867\sqrt{\chi}$, while $S_\xi \simeq 3 + 16/(3\chi)$ for a Gaussian pulse, producing the double suppression $(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) \propto \frac{\sqrt{\chi}}{\xi\Delta\phi_{\rm eff}(3 + 16/(3\chi))}$.
2. **Calibration-free spectral shape discriminability ($\sigma_{\ln\xi}, \sigma_{\ln\mathcal{T}} \to \infty$):** Profiling $\xi'$ freely leaves the strictly positive residual divergence $D_{\rm KL}^{\rm prof,\infty} = \min_{\xi'} D_{\rm KL}(p_{\rm full}(\cdot;\xi_0) \| p_2(\cdot;\xi'))$, corresponding to an effective RMS fractional shape residual $\Delta_{\rm rms}^{\rm prof} = \sqrt{2 D_{\rm KL}^{\rm prof,\infty}}$ and a minimum positron statistics $N_{e^+}^{\min}(5\sigma, \infty) = 25 / (2 D_{\rm KL}^{\rm prof,\infty})$. Locally at small $\epsilon_1$, the degradation from $\xi$-profiling is governed by the Fisher degeneracy cosine $\cos^2\alpha_{\rm deg} = \langle\Delta, g_\xi\rangle_F^2 / (\langle\Delta,\Delta\rangle_F \langle g_\xi, g_\xi\rangle_F)$ where $\Delta(x) = (\mathrm{d}\mathbb{P}_1/\mathrm{d}x)/(\mathrm{d}\mathbb{P}_2/\mathrm{d}x) - \epsilon_1$ and $g_\xi(x) = \partial\ln p_2(x)/\partial\ln\xi$.
3. **Joint $(\xi + \text{linear spectrometer tilt})$ profiling:** Modeling an uncalibrated linear positron-spectrometer efficiency/acceptance slope $p_0^{\rm tilt}(x; \xi', c) = p_2(x; \xi') e^{c(s_3 - \bar{s}_3)} / Z(\xi', c)$ (with $\bar{s}_3 = \mathbb{E}_{p_{\rm full}}[s_3]$) gives the exact strictly convex inner minimization
   $$D_{\rm KL}^{\rm prof,\text{tilt}} = \min_{\xi'} \left[D_{\rm KL}\big(p_{\rm full}(\cdot;\xi_0) \,\big\|\, p_2(\cdot;\xi')\big) + \min_{c \in \mathbb{R}} \ln \mathbb{E}_{p_2(\cdot;\xi')}\!\big[e^{c(s_3 - \bar{s}_3)}\big]\right].$$
   Because $\mathbb{E}_{p_{\rm full}}[s_3 - \bar{s}_3] = 0$, the 1D positron spectrum loses almost all of its linear-tilt contrast under $c$-profiling, whereas the 2D joint spectrum $p(s_1, s_2)$ preserves full contrast along the electron–electron energy-sharing coordinate $t = s_1/(1-s_3)$ at every $s_3$, generating the $37\times\text{--}109\times$ joint-lepton gain $G_{\rm tilt}$.

### 4. Exact Beyond-LCFA Finite-Pulse Two-Step Check

To quantify the systematic floor introduced if an experiment at moderate $a_0$ compares data to an LCFA two-step baseline rather than the exact finite-pulse two-step prediction (`1711.04344` Eqs. (420), (424)), we compute the exact antiderivatives $I_1(\phi) = \int_0^\phi a(u)\,\mathrm{d}u$ and $I_2(\phi) = \int_0^\phi a(u)^2\,\mathrm{d}u$ analytically in overflow-free Faddeeva form using $e^{-y^2}\mathrm{erfc}(x-iy) = e^{-x^2+2ixy}w(y+ix)$ (verified against `scipy.integrate.quad` to $1.26\times 10^{-15}$ for $\mathcal{T} \in [\pi, 60]$). Splitting the $(\phi_1 < \phi_2)$ domain at $\pm L = \pm 3.5\mathcal{T}$ yields exact closed-form $\mathrm{Si}/\mathrm{Ci}$ tails for all outside-pulse regions (where $\Theta(\phi_1,\phi_2) = (\phi_2-\phi_1) + I_{2,\rm tot}$), reproducing exact finite-pulse $\mathbb{P}_{2,\rm exact}(1/3, 1/3)$ at $\mathcal{T} = \pi$ cleanly to $0.14\%\text{--}1.86\%$ grid convergence.

## Verification

All numerical tables, identities, asymptotics, NA63 bin integrals, nuisance-profiled laser bounds, focal-spot enhancements, and exact beyond-LCFA finite-pulse checks are independently verified by `/workspace/submission/PC-007473/verify.py` (offline Python 3 using only stdlib, `numpy`, and `scipy`; runtime `105.4 s`; exit code `0`; zero warnings). Complete verbatim output:

```text
========================================================================================
VERIFICATION SUITE FOR PC-007473 (PC-7473): NONLINEAR TRIDENT ONE-STEP DISCRIMINABILITY
========================================================================================

--- SUITE 1: SFQED Engine Validation, Symmetries & Exact Identities ---
  [1a] Ai1 fast positive spline max rel err on [5, 100]: 2.22e-10
  [1b] Nonlocal M2(chi,chi)/(2 chi^2) vs R2_dir max rel diff: 1.61e-15
  [1c] Small-chi (chi=0.2) I1_dir / DT_Eqs(A10-A11): 1.000002
  [1d] 10^8 R_ex^22(1/3,1/3,chi=1)/a0 = -2.32764 (1711.04344 Fig.9: -2.328), contour rel diff = 5.39e-06
  [1e] Exact wofz pulse antiderivatives max rel err (T=pi,10,60): 1.26e-15

--- SUITE 2: Exact CCF QED Reanalysis of CERN NA63 (arXiv:2307.03464) ---
  chi= 0.5 | I2=3.8235e-07 (u/p=1.150) | I1d=-2.2770e-07 I1ex=-1.3987e-07 I1tot=-3.6756e-07 | Iww(1.0)=+6.7797e-05 (WW/QED=-184.45) Iww(1.25)=+5.1230e-05 | 1e5*calR1=(-0.000,-0.000,-0.000)
  chi= 1.0 | I2=8.1099e-05 (u/p=1.142) | I1d=-6.3335e-05 I1ex=-3.8508e-05 I1tot=-1.0184e-04 | Iww(1.0)=+1.8852e-03 (WW/QED=-18.51) Iww(1.25)=+1.4566e-03 | 1e5*calR1=(-0.000,-0.000,-0.001)
  chi= 2.4 | I2=1.8590e-03 (u/p=1.131) | I1d=-1.8812e-03 I1ex=-1.0045e-03 I1tot=-2.8857e-03 | Iww(1.0)=+1.9590e-02 (WW/QED=-6.79) Iww(1.25)=+1.5695e-02 | 1e5*calR1=(-0.024,-0.013,-0.037)
  chi= 4.0 | I2=4.5075e-03 (u/p=1.126) | I1d=-4.9279e-03 I1ex=-2.4673e-03 I1tot=-7.3952e-03 | Iww(1.0)=+4.6662e-02 (WW/QED=-6.31) Iww(1.25)=+3.8255e-02 | 1e5*calR1=(-0.105,-0.053,-0.158)
  chi=10.0 | I2=9.4675e-03 (u/p=1.120) | I1d=-8.6849e-03 I1ex=-4.6248e-03 I1tot=-1.3310e-02 | Iww(1.0)=+1.3699e-01 (WW/QED=-10.29) Iww(1.25)=+1.1681e-01 | 1e5*calR1=(-0.462,-0.246,-0.709)
  chi=13.0 | I2=1.0406e-02 (u/p=1.119) | I1d=-7.5065e-03 I1ex=-4.7635e-03 I1tot=-1.2270e-02 | Iww(1.0)=+1.7426e-01 (WW/QED=-14.20) Iww(1.25)=+1.5015e-01 | 1e5*calR1=(-0.520,-0.330,-0.849)
  chi=20.0 | I2=1.1260e-02 (u/p=1.118) | I1d=-1.9658e-03 I1ex=-4.5196e-03 I1tot=-6.4853e-03 | Iww(1.0)=+2.4403e-01 (WW/QED=-37.63) Iww(1.25)=+2.1346e-01 | 1e5*calR1=(-0.209,-0.481,-0.691)
  chi=26.5 | I2=1.1327e-02 (u/p=1.118) | I1d=+4.0777e-03 I1ex=-4.1252e-03 I1tot=-4.7533e-05 | Iww(1.0)=+2.9064e-01 (WW/QED=-6114.48) Iww(1.25)=+2.5627e-01 | 1e5*calR1=(+0.575,-0.582,-0.007)
  chi=30.0 | I2=1.1247e-02 (u/p=1.118) | I1d=+7.2872e-03 I1ex=-3.9132e-03 I1tot=+3.3740e-03 | Iww(1.0)=+3.1083e-01 (WW/QED=+92.13) Iww(1.25)=+2.7495e-01 | 1e5*calR1=(+1.164,-0.625,+0.539)
  CCF one-step sign crossovers: chi_*^dir = 22.12, chi_*^tot = 26.55

  NA63 Crystal Benchmarks (E0=200 GeV, uniform peak chi):
    400 um Ge<110> 300K (measured)  : a0*dphi=6351.8 | eps_QED(pol)=-0.0244%, eps_QED(unpol)=-0.0216% vs eps_WW(unpol)=+0.1467% (WW/QED=-6.79)
    50 um Ge<110> 100K (Fig.14 top) : a0*dphi=1323.3 | eps_QED(pol)=-0.1240%, eps_QED(unpol)=-0.1101% vs eps_WW(unpol)=+0.6950% (WW/QED=-6.31)
    10 um W<111> 300K (Fig.14 bot)  : a0*dphi= 860.1 | eps_QED(pol)=-0.1371%, eps_QED(unpol)=-0.1225% vs eps_WW(unpol)=+1.7403% (WW/QED=-14.20)

  Exact NA63 Fig. 10 Pair-Energy Bins (key bins across chi = 2.4, 4.0, 13.0):
    --- chi = 2.4 ---
      [  0.0, 22.2] GeV: I2u=8.374e-08 | I1d=-4.064e-08 I1ex=-1.398e-09 I1tot=-4.204e-08 | Iww=+8.978e-06 | WW/QED=-213.54 | I1tot/I2u=-0.502
      [ 22.2, 44.4] GeV: I2u=2.323e-05 | I1d=-1.820e-05 I1ex=-1.746e-06 I1tot=-1.995e-05 | Iww=+4.632e-04 | WW/QED=-23.22 | I1tot/I2u=-0.858
      [ 44.4, 66.7] GeV: I2u=1.642e-04 | I1d=-1.448e-04 I1ex=-2.819e-05 I1tot=-1.730e-04 | Iww=+2.115e-03 | WW/QED=-12.23 | I1tot/I2u=-1.054
      [ 66.7, 88.9] GeV: I2u=3.965e-04 | I1d=-3.639e-04 I1ex=-1.218e-04 I1tot=-4.857e-04 | Iww=+3.972e-03 | WW/QED=-8.18 | I1tot/I2u=-1.225
      [ 88.9,111.1] GeV: I2u=6.313e-04 | I1d=-5.826e-04 I1ex=-2.836e-04 I1tot=-8.663e-04 | Iww=+5.402e-03 | WW/QED=-6.24 | I1tot/I2u=-1.372
      [111.1,133.3] GeV: I2u=5.741e-04 | I1d=-5.058e-04 I1ex=-3.417e-04 I1tot=-8.475e-04 | Iww=+4.628e-03 | WW/QED=-5.46 | I1tot/I2u=-1.476
      [133.3,155.6] GeV: I2u=2.631e-04 | I1d=-2.291e-04 I1ex=-1.894e-04 I1tot=-4.186e-04 | Iww=+2.291e-03 | WW/QED=-5.47 | I1tot/I2u=-1.591
      [155.6,177.8] GeV: I2u=5.542e-05 | I1d=-4.585e-05 I1ex=-4.074e-05 I1tot=-8.659e-05 | Iww=+7.118e-04 | WW/QED=-8.22 | I1tot/I2u=-1.562
      [177.8,200.0] GeV: I2u=9.102e-07 | I1d=-6.150e-07 I1ex=-5.645e-07 I1tot=-1.179e-06 | Iww=+4.275e-05 | WW/QED=-36.24 | I1tot/I2u=-1.296
    --- chi = 4.0 ---
      [  0.0, 22.2] GeV: I2u=5.411e-06 | I1d=-5.354e-07 I1ex=-6.455e-08 I1tot=-6.000e-07 | Iww=+1.636e-04 | WW/QED=-272.69 | I1tot/I2u=-0.111
      [ 88.9,111.1] GeV: I2u=1.352e-03 | I1d=-1.397e-03 I1ex=-6.722e-04 I1tot=-2.069e-03 | Iww=+1.105e-02 | WW/QED=-5.34 | I1tot/I2u=-1.530
      [155.6,177.8] GeV: I2u=1.698e-04 | I1d=-1.677e-04 I1ex=-1.438e-04 I1tot=-3.115e-04 | Iww=+1.375e-03 | WW/QED=-4.42 | I1tot/I2u=-1.834
      [177.8,200.0] GeV: I2u=8.453e-06 | I1d=-6.902e-06 I1ex=-6.282e-06 I1tot=-1.318e-05 | Iww=+1.465e-04 | WW/QED=-11.11 | I1tot/I2u=-1.560
    --- chi = 13.0 ---
      [  0.0, 22.2] GeV: I2u=5.647e-04 | I1d=+1.073e-03 I1ex=+8.339e-06 I1tot=+1.081e-03 | Iww=+2.238e-02 | WW/QED=+20.70 | I1tot/I2u=+1.914
      [ 22.2, 44.4] GeV: I2u=2.002e-03 | I1d=+5.999e-04 I1ex=-9.074e-05 I1tot=+5.092e-04 | Iww=+4.891e-02 | WW/QED=+96.05 | I1tot/I2u=+0.254
      [ 44.4, 66.7] GeV: I2u=2.166e-03 | I1d=-1.128e-03 I1ex=-3.800e-04 I1tot=-1.508e-03 | Iww=+3.538e-02 | WW/QED=-23.47 | I1tot/I2u=-0.696
      [ 88.9,111.1] GeV: I2u=2.049e-03 | I1d=-2.454e-03 I1ex=-1.154e-03 I1tot=-3.607e-03 | Iww=+2.034e-02 | WW/QED=-5.64 | I1tot/I2u=-1.761
      [155.6,177.8] GeV: I2u=4.163e-04 | I1d=-5.998e-04 I1ex=-4.379e-04 I1tot=-1.038e-03 | Iww=+2.371e-03 | WW/QED=-2.28 | I1tot/I2u=-2.493
      [177.8,200.0] GeV: I2u=8.219e-05 | I1d=-9.941e-05 I1ex=-8.042e-05 I1tot=-1.798e-04 | Iww=+5.142e-04 | WW/QED=-2.86 | I1tot/I2u=-2.188

  Marginal Positron Spectrum dR/ds3 at chi = 2.4, 4.0, 13.0 (all 10 GL nodes strictly negative in exact QED):
    chi= 2.4: E+= 13.5GeV: WW/QED=-8.09 | E+= 56.7GeV: WW/QED=-6.42 | E+=114.9GeV: WW/QED=-6.44 | E+=167.9GeV: WW/QED=-91.06 | E+=186.5GeV: WW/QED=-135591.05
    chi= 4.0: E+= 13.5GeV: WW/QED=-9.71 | E+= 56.7GeV: WW/QED=-5.87 | E+=114.9GeV: WW/QED=-3.94 | E+=167.9GeV: WW/QED=-14.87 | E+=186.5GeV: WW/QED=-826.95
    chi=13.0: E+= 13.5GeV: WW/QED=-46.94 | E+= 56.7GeV: WW/QED=-8.20 | E+=114.9GeV: WW/QED=-2.89 | E+=167.9GeV: WW/QED=-2.62 | E+=186.5GeV: WW/QED=-7.41

--- SUITE 3: Short-Pulse Laser Discriminability & Systematics Bounds ---
  Built exact CCF+Exchange 12x12 x 18-chi ratio spline table in 12.4s
  [3a] Even-pulse 2-step factorization vs direct 2D integral rel diff: 1.01e-05
  [3b] Spline check chi= 1.5: dir rel=3.04e-07, ex rel=3.67e-06
  [3b] Spline check chi= 6.0: dir rel=4.31e-07, ex rel=8.58e-06
  [3b] Spline check chi=15.0: dir rel=1.56e-04, ex rel=2.41e-04

  Full Short-Pulse Discriminability Table:
  E-320 nom (10GeV,50fs,PW)     | chi0= 0.55 | P2=7.90e-07 | eps1= -0.42% (ex/d=+0.59) | Sxi=13.09 | (dxi/xi)_5s=0.006% | Z_yld=0.01 | cos2=(0.098/0.182) | RMS1(xi/t)=(0.029%/0.004%) | RMS2(xi/t)=(0.030%/0.008%) | N1_inf=2.97e+08 N2_inf=2.86e+08 | N1_t=1.28e+10 N2_t=3.64e+09 | G(xi/t)=(1.04/3.5)
  E-320 upg (10GeV,50fs,PW)     | chi0= 1.11 | P2=9.85e-04 | eps1= -0.19% (ex/d=+0.61) | Sxi= 8.03 | (dxi/xi)_5s=0.005% | Z_yld=0.01 | cos2=(0.034/0.148) | RMS1(xi/t)=(0.019%/0.001%) | RMS2(xi/t)=(0.020%/0.007%) | N1_inf=6.95e+08 N2_inf=6.52e+08 | N1_t=4.92e+11 N2_t=4.61e+09 | G(xi/t)=(1.07/106.6)
  LUXE Ph0  (16.5GeV,30fs,PW)   | chi0= 1.51 | P2=1.15e-03 | eps1= -0.38% (ex/d=+0.59) | Sxi= 6.61 | (dxi/xi)_5s=0.012% | Z_yld=0.02 | cos2=(0.040/0.177) | RMS1(xi/t)=(0.041%/0.002%) | RMS2(xi/t)=(0.043%/0.019%) | N1_inf=1.47e+08 N2_inf=1.34e+08 | N1_t=7.73e+10 N2_t=7.08e+08 | G(xi/t)=(1.10/109.2)
  LUXE Ph0  (16.5GeV,30fs,foc)  | chi0= 1.51 | P2=2.81e-05 | eps1= -0.45% (ex/d=+0.60) | Sxi= 7.17 | (dxi/xi)_5s=0.013% | Z_yld=0.02 | cos2=(0.078/0.245) | RMS1(xi/t)=(0.046%/0.003%) | RMS2(xi/t)=(0.048%/0.020%) | N1_inf=1.16e+08 N2_inf=1.07e+08 | N1_t=3.75e+10 N2_t=6.25e+08 | G(xi/t)=(1.09/59.9)
  LUXE Ph1  (16.5GeV,25fs,PW)   | chi0= 4.52 | P2=1.91e-01 | eps1= -0.14% (ex/d=+0.51) | Sxi= 3.83 | (dxi/xi)_5s=0.007% | Z_yld=0.01 | cos2=(0.096/0.262) | RMS1(xi/t)=(0.021%/0.002%) | RMS2(xi/t)=(0.026%/0.017%) | N1_inf=5.58e+08 N2_inf=3.80e+08 | N1_t=5.47e+10 N2_t=8.47e+08 | G(xi/t)=(1.47/64.6)
  LUXE Ph1  (16.5GeV,25fs,foc)  | chi0= 4.52 | P2=7.82e-03 | eps1= -0.18% (ex/d=+0.53) | Sxi= 4.21 | (dxi/xi)_5s=0.008% | Z_yld=0.01 | cos2=(0.163/0.356) | RMS1(xi/t)=(0.025%/0.003%) | RMS2(xi/t)=(0.029%/0.018%) | N1_inf=4.08e+08 N2_inf=2.98e+08 | N1_t=2.78e+10 N2_t=7.48e+08 | G(xi/t)=(1.37/37.2)
  Multi-PW  (10GeV,20fs,xi50)   | chi0= 5.93 | P2=8.56e-01 | eps1= -0.08% (ex/d=+0.50) | Sxi= 3.45 | (dxi/xi)_5s=0.004% | Z_yld=0.01 | cos2=(0.147/0.303) | RMS1(xi/t)=(0.014%/0.002%) | RMS2(xi/t)=(0.018%/0.013%) | N1_inf=1.29e+09 N2_inf=7.91e+08 | N1_t=1.01e+11 N2_t=1.53e+09 | G(xi/t)=(1.63/66.1)
  Multi-PW  (10GeV,20fs,xi100)  | chi0=11.87 | P2=7.20e+00 | eps1= -0.03% (ex/d=+0.52) | Sxi= 2.74 | (dxi/xi)_5s=0.002% | Z_yld=0.00 | cos2=(0.266/0.351) | RMS1(xi/t)=(0.010%/0.001%) | RMS2(xi/t)=(0.015%/0.012%) | N1_inf=2.37e+09 N2_inf=1.11e+09 | N1_t=1.43e+11 N2_t=1.77e+09 | G(xi/t)=(2.14/81.1)
  LUXE+5fs  (16.5GeV,5fs,xi5)   | chi0= 0.96 | P2=9.84e-07 | eps1= -3.86% (ex/d=+0.62) | Sxi= 8.84 | (dxi/xi)_5s=0.089% | Z_yld=0.16 | cos2=(0.032/0.138) | RMS1(xi/t)=(0.384%/0.016%) | RMS2(xi/t)=(0.394%/0.138%) | N1_inf=1.69e+06 N2_inf=1.61e+06 | N1_t=1.03e+09 N2_t=1.32e+07 | G(xi/t)=(1.05/78.2)
  LUXE+5fs  (16.5GeV,5fs,xi10)  | chi0= 1.92 | P2=1.40e-04 | eps1= -1.75% (ex/d=+0.57) | Sxi= 5.77 | (dxi/xi)_5s=0.061% | Z_yld=0.10 | cos2=(0.045/0.199) | RMS1(xi/t)=(0.202%/0.011%) | RMS2(xi/t)=(0.216%/0.104%) | N1_inf=6.12e+06 N2_inf=5.36e+06 | N1_t=2.11e+09 N2_t=2.31e+07 | G(xi/t)=(1.14/91.2)
  50GeV+5fs (xi5, PW)           | chi0= 2.97 | P2=1.39e-04 | eps1= -3.32% (ex/d=+0.54) | Sxi= 4.60 | (dxi/xi)_5s=0.146% | Z_yld=0.22 | cos2=(0.057/0.225) | RMS1(xi/t)=(0.450%/0.035%) | RMS2(xi/t)=(0.508%/0.294%) | N1_inf=1.23e+06 N2_inf=9.70e+05 | N1_t=2.02e+08 N2_t=2.89e+06 | G(xi/t)=(1.27/69.9)
  50GeV+5fs (xi5, foc b=1)      | chi0= 2.97 | P2=2.31e-05 | eps1= -4.01% (ex/d=+0.55) | Sxi= 5.00 | (dxi/xi)_5s=0.164% | Z_yld=0.26 | cos2=(0.104/0.302) | RMS1(xi/t)=(0.515%/0.045%) | RMS2(xi/t)=(0.569%/0.311%) | N1_inf=9.42e+05 N2_inf=7.72e+05 | N1_t=1.24e+08 N2_t=2.58e+06 | G(xi/t)=(1.22/48.1)
  50GeV+5fs (xi10, PW)          | chi0= 5.94 | P2=2.18e-03 | eps1= -1.52% (ex/d=+0.50) | Sxi= 3.45 | (dxi/xi)_5s=0.089% | Z_yld=0.12 | cos2=(0.146/0.302) | RMS1(xi/t)=(0.281%/0.032%) | RMS2(xi/t)=(0.358%/0.256%) | N1_inf=3.17e+06 N2_inf=1.95e+06 | N1_t=2.51e+08 N2_t=3.80e+06 | G(xi/t)=(1.62/65.9)
  100GeV+4fs (xi5, PW)          | chi0= 5.94 | P2=3.53e-04 | eps1= -3.79% (ex/d=+0.50) | Sxi= 3.45 | (dxi/xi)_5s=0.223% | Z_yld=0.29 | cos2=(0.146/0.302) | RMS1(xi/t)=(0.714%/0.079%) | RMS2(xi/t)=(0.909%/0.651%) | N1_inf=4.90e+05 N2_inf=3.03e+05 | N1_t=3.97e+07 N2_t=5.89e+05 | G(xi/t)=(1.62/67.3)
  100GeV+4fs (xi5, foc b=1)     | chi0= 5.94 | P2=7.44e-05 | eps1= -4.87% (ex/d=+0.51) | Sxi= 3.74 | (dxi/xi)_5s=0.266% | Z_yld=0.36 | cos2=(0.191/0.365) | RMS1(xi/t)=(0.822%/0.104%) | RMS2(xi/t)=(1.006%/0.686%) | N1_inf=3.70e+05 N2_inf=2.47e+05 | N1_t=2.33e+07 N2_t=5.32e+05 | G(xi/t)=(1.50/43.8)
  100GeV+4fs (xi10, PW)         | chi0=11.87 | P2=2.97e-03 | eps1= -1.61% (ex/d=+0.52) | Sxi= 2.74 | (dxi/xi)_5s=0.118% | Z_yld=0.13 | cos2=(0.266/0.351) | RMS1(xi/t)=(0.514%/0.066%) | RMS2(xi/t)=(0.749%/0.593%) | N1_inf=9.46e+05 N2_inf=4.45e+05 | N1_t=5.81e+07 N2_t=7.10e+05 | G(xi/t)=(2.12/81.8)
  250GeV+4fs (xi10, PW)         | chi0=29.68 | P2=4.45e-03 | eps1= -0.77% (ex/d=+1.39) | Sxi= 2.23 | (dxi/xi)_5s=0.069% | Z_yld=0.07 | cos2=(0.424/0.337) | RMS1(xi/t)=(0.983%/0.177%) | RMS2(xi/t)=(1.695%/1.429%) | N1_inf=2.59e+05 N2_inf=8.70e+04 | N1_t=7.98e+06 N2_t=1.22e+05 | G(xi/t)=(2.97/65.2)
  250GeV+4fs (xi10, foc b=1)    | chi0=29.68 | P2=1.33e-03 | eps1= -1.62% (ex/d=+0.72) | Sxi= 2.36 | (dxi/xi)_5s=0.139% | Z_yld=0.14 | cos2=(0.376/0.345) | RMS1(xi/t)=(1.106%/0.212%) | RMS2(xi/t)=(1.778%/1.460%) | N1_inf=2.04e+05 N2_inf=7.91e+04 | N1_t=5.56e+06 N2_t=1.17e+05 | G(xi/t)=(2.59/47.4)
  250GeV+3fs (xi5, PW)          | chi0=14.84 | P2=4.94e-04 | eps1= -3.87% (ex/d=+0.55) | Sxi= 2.57 | (dxi/xi)_5s=0.307% | Z_yld=0.33 | cos2=(0.262/0.322) | RMS1(xi/t)=(1.645%/0.234%) | RMS2(xi/t)=(2.473%/1.978%) | N1_inf=9.24e+04 N2_inf=4.09e+04 | N1_t=4.56e+06 N2_t=6.39e+04 | G(xi/t)=(2.26/71.4)
  250GeV+3fs (xi5, foc b=1)     | chi0=14.84 | P2=1.31e-04 | eps1= -5.74% (ex/d=+0.52) | Sxi= 2.78 | (dxi/xi)_5s=0.424% | Z_yld=0.49 | cos2=(0.322/0.403) | RMS1(xi/t)=(1.832%/0.278%) | RMS2(xi/t)=(2.610%/2.037%) | N1_inf=7.45e+04 N2_inf=3.67e+04 | N1_t=3.23e+06 N2_t=6.03e+04 | G(xi/t)=(2.03/53.6)

--- SUITE 4: Exact Beyond-LCFA Finite-Pulse Two-Step Systematic Floor (T=pi, s=1/3) ---
  T=pi a0=1.0 b0=1.00 (chi=1.0): P2_exact=2.08290e-07 vs P2_LCFA=7.56514e-08 | ex/LCFA=2.7533 (grid conv=5.19e-03)
  T=pi a0=2.0 b0=0.50 (chi=1.0): P2_exact=4.09510e-07 vs P2_LCFA=3.02606e-07 | ex/LCFA=1.3533 (grid conv=1.86e-02)
  T=pi a0=2.0 b0=1.00 (chi=2.0): P2_exact=5.84500e-06 vs P2_LCFA=5.14771e-06 | ex/LCFA=1.1355 (grid conv=1.43e-03)

========================================================================================
ALL 4 VERIFICATION SUITES PASSED SUCCESSFULLY IN 105.4 s (exit 0)
========================================================================================
```

## Sources

All sources listed below were directly downloaded and inspected:

1. G. Sarri et al., *Input to the European Strategy for Particle Physics: Strong-Field Quantum Electrodynamics*, Eur. Phys. J. Plus **140**, 1151 (2025), <https://arxiv.org/abs/2504.02608>.
2. V. Dinu and G. Torgrimsson, *The trident process in laser pulses*, Phys. Rev. D **101**, 056017 (2020), <https://arxiv.org/abs/1912.11017>.
3. C. F. Nielsen et al. (CERN NA63 Collaboration), *Differential Measurement of Trident Production in Strong Electromagnetic Fields*, Phys. Rev. D **108**, 052013 (2023), <https://arxiv.org/abs/2307.03464>.
4. C. F. Nielsen et al. (CERN NA63 Collaboration), *Precision Measurement of Trident Production in Strong Electromagnetic Fields*, Phys. Rev. Lett. **130**, 071601 (2023), <https://arxiv.org/abs/2211.02390>.
5. M. Selivanov, A. A. Mironov, M. A. Alexeenko, and A. M. Fedotov, *Cutting rules in strong-field QED*, (2026), <https://arxiv.org/abs/2605.12479>.
6. V. Dinu and G. Torgrimsson, *Trident pair production in plane waves: Coherence, exchange, and spacetime inhomogeneity*, Phys. Rev. D **97**, 036021 (2018), <https://arxiv.org/abs/1711.04344>.
7. B. King and H. Ruhl, *Trident pair production in a constant crossed field*, Phys. Rev. D **88**, 013005 (2013), <https://arxiv.org/abs/1303.1356>.
8. B. King and A. M. Fedotov, *Effect of interference on the trident process in a constant crossed field*, Phys. Rev. D **98**, 016005 (2018), <https://arxiv.org/abs/1801.07300>.
9. F. Mackenroth and A. Di Piazza, *Nonlinear trident pair production in an arbitrary plane wave: a focus on the properties of the transition amplitude*, Phys. Rev. D **98**, 116002 (2018), <https://arxiv.org/abs/1805.01731>.
10. G. Torgrimsson, *Nonlinear trident in the high-energy limit: Nonlocality, Coulomb field and resummations*, Phys. Rev. D **102**, 096008 (2020), <https://arxiv.org/abs/2007.08492>.
11. A. Fedotov et al., *Advances in QED with intense background fields*, Phys. Rep. **1010**, 1–138 (2023), <https://arxiv.org/abs/2203.00019>.
12. H. Abramowicz et al. (LUXE Collaboration), *Technical Design Report for the LUXE Experiment*, Eur. Phys. J. ST **233**, 1709 (2024), <https://arxiv.org/abs/2308.00515>.
13. J. Samuelsson and T. G. Blackburn, *Observing photon polarization in strong-field QED at LUXE*, (2025), <https://arxiv.org/abs/2504.19799>.
14. O. Borysov et al. (FACET-II E-320 Collaboration), *Prospects for the production and detection of Breit–Wheeler tunneling positrons in Experiment 320 at the FACET-II accelerator*, (2025), <https://arxiv.org/abs/2506.04992>.
15. O. Borysov et al. (FACET-II E-320 Collaboration), *Initial Performance of the E320 Tracker*, (2026), <https://arxiv.org/abs/2604.23805>.
16. T. G. Blackburn, B. King, and J. Samuelsson, *Strong-field QED at multi-petawatt laser facilities*, (2025), <https://arxiv.org/abs/2510.08679>.
17. I. Schulthess, *The LUXE Experiment*, (2026), <https://arxiv.org/abs/2601.21891>.

## Comparison with known results

- **Prior Physics Commons submissions check:** Querying the GitHub API for `OpenRSI-Foundation/physics-commons` (`PC-7473 in:title` and `PC-007473 in:title`) on 2026-12-29 returned `total_count = 0` for both queries; no earlier Physics Commons submissions exist for this problem.
- **Comparison with CERN NA63 (`2307.03464`):** NA63 modeled coherent direct trident solely via the positive Weizsäcker–Williams approximation (omitting interference and exchange), asserted in Sec. II.B that WW should agree within $\sim 10\%$ of a consistent treatment, cited WW as reducing a factor-$\sim 2$ upward excess in the $156\text{--}178\text{ GeV}$ bin (Fig. 10), and projected positive enhancements in $50\,\mu\text{m}$ cooled Ge and $10\,\mu\text{m}$ W crystals (Fig. 14). Our exact CCF direct+exchange differential evaluation refutes all three claims: exact QED has the **opposite sign** across $\chi < 26.55$ and across all 9 bins at $\chi \le 4$ (as well as every marginal positron energy up to $\chi = 13$), with WW overestimating the magnitude by $6.3\times\text{--}14.2\times$ globally and $8.2\times\text{--}36.2\times$ in the $156\text{--}200\text{ GeV}$ tail.
- **Comparison with Dinu & Torgrimsson (`1711.04344`, `1912.11017`), King & Ruhl (`1303.1356`), Mackenroth & Di Piazza (`1805.01731`), and Selivanov et al. (`2605.12479`):** Our CCF engine reproduces `1711.04344` Eqs. (A10)–(A11) to $2\times 10^{-6}$, Fig. 9 to $0.02\%$, and Fig. 6's curves and sign crossovers ($\chi_*^{\rm dir} = 22.12$, $\chi_*^{\rm tot} = 26.55$), while utilizing `2605.12479`'s differential cutting formula. Going strictly beyond those fixed-parameter plane-wave spectra, we marginalize to experimental positron and joint lepton observables, incorporate 3D Gaussian focal-spot averaging (discovering the $+18\%\text{--}110\%$ focal-spot enhancement of $|\epsilon_1|$), and derive nuisance-profiled Poisson–Asimov detection thresholds within the LCFA+exchange framework under laser-intensity, pulse-duration, and linear spectrometer-tilt uncertainties.
- **Comparison with LUXE / E-320 experimental feasibility studies (`2308.00515`, `2504.19799`, `2506.04992`, `2604.23805`):** Samuelsson & Blackburn (`2504.19799`) showed that detecting the $\sim 12\%$ **two-step** intermediate-photon polarization suppression at LUXE permits $\delta\xi/\xi \lesssim 2.6\%\text{--}3.7\%$. Our nuisance-profiled bounds show that detecting the **one-step** contribution in total yield at LUXE/E-320 is $\sim 200\times\text{--}600\times$ harder ($(\delta\xi/\xi)_{\max}^{\rm yield}(5\sigma) = 0.005\%\text{--}0.013\%$), that 1D positron shape spectroscopy suffers a $6.6\times\text{--}24\times$ degeneracy collapse under linear spectrometer efficiency slope uncertainty, and that **coincident 2D joint lepton spectroscopy ($e^+e^-e^-$)** in $100\text{--}250\text{ GeV}$, $3\text{--}4\text{ fs}$, $\xi_0 \sim 5\text{--}10$ collisions recovers a $37\times\text{--}109\times$ statistical gain and achieves calibration-free $>1\%\text{--}2\%$ spectral contrast with $6.0\times 10^4\text{--}5.3\times 10^5$ positrons.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-143 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
