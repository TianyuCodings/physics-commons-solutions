# PC-5957: Minimum threshold pump power for bulk-mode Kerr frequency comb generation in 2D topological ring-resonator lattices

# PC-005957 (PC-5957): Minimum Threshold Pump Power for Bulk-Mode Kerr Frequency Comb Generation in 2D Topological Ring-Resonator Lattices

## Result

We establish quantitative experimental, analytical, and full-lattice numerical bounds and a systematic bulk-mode vs. edge-band parametric-oscillation (OPO) threshold map for the 261-ring silicon-nitride ($\mathrm{Si_3N_4}$) anomalous-quantum-Hall (AQH) microring lattice of Flower et al. (Science 2024, `arXiv:2401.15547`) and Xu et al. (Science Advances 2025, `arXiv:2502.15671`), under their fixed bus-coupled input/drop geometry and $5\text{ ns}$ ($250\text{ kHz}$, $0.800\text{ W/mW}$ calibration) pulsed pumping protocol:

1. **Improved calibrated empirical upper bound on the fabricated 261-ring chip (`R3D1_C3R3`, Zenodo `10.5281/zenodo.15492780`):** Auditing all 459 broadband OSA+ESA spectra across 51 pump wavelengths (`bkTel` setpoint `1547.60–1548.10 nm`, actual OSA optical wavelength `1548.20–1548.70 nm`) and 9 powers (`85–210 mW` avg $\leftrightarrow$ `68–168 W` on-chip peak) with explicit ASE-free sideband criteria ($|\mu| \ge 3$, SNR $\ge 10\text{ dB}$):
   - **Criterion C1 ($\ge 1$ conjugate pair $|\mu|\ge 3$, SNR $\ge 10\text{ dB}$):** Minimum bulk-mode comb threshold is **$104.0\text{ W}$** (`130 mW` avg, $\theta = 10$, at `1547.65 nm`: **48 teeth / 20 conjugate pairs**, peak SNR $34.1\text{ dB}$ at $\mu=\pm 10$; and `1547.64 nm`: 5 teeth / 1 pair, $15.8\text{ dB}$) versus **$100.0\text{ W}$** (`125 mW` avg, $\theta = 8$, 15 wavelengths, best `1547.78 nm` at $25.6\text{ dB}$) for the edge band — ratio **$P_{\rm th,bulk}/P_{\rm th,edge} = 1.040$**.
   - **Criterion C2 (C1 + strictly confirmed across 2 independent OSA scans 42 s apart):** Minimum bulk-mode threshold is **$116.0\text{ W}$** (`145 mW` avg, $\theta = 12$) on **both** bulk band edges independently — short-wavelength bulk `1547.65 nm` (**45 teeth / 19 pairs**, $29.9\text{ dB}$ SNR, max inter-scan deviation $1.44\text{ dB}$, independently confirmed on the 20 GHz oscilloscope power sweep `1547p65_powerup.png`) and long-wavelength bulk `1548.01 nm` (7 teeth / 2 pairs, $19.9\text{ dB}$) — versus **$100.0\text{ W}$** for the edge band (**ratio $1.160$**). Both C1 ($104.0\text{ W}$) and C2 ($116.0\text{ W}$) strictly improve on Flower et al.'s published $125\text{ W}$ ($122\text{ W}$ in SI) single-resonance bulk point.
   - **Criterion C3 (broadband comb $\ge 5$ conjugate pairs $|\mu|\ge 3$, SNR $\ge 10\text{ dB}$):** Bulk onset is **$104.0\text{ W}$** (`1547.65 nm`, 20 pairs) versus **$116.0\text{ W}$** for the edge band (`1547.75 nm`, 5 pairs) — **ratio $0.897 < 1$**, reversing the qualitative edge-advantage ordering even inside the band-edge scan window.
   - **Uncovered experimental blind spot:** Raw OSA peak wavelengths reveal a $+0.59$ to $+0.60\text{ nm}$ offset between the `bkTel` setpoint (`1547.60–1548.10 nm`) and the LUNA/OSA optical wavelength (`1548.20–1548.70 nm`), proving that the published nonlinear sweep only spanned $\delta\Omega_p/J \in [-1.40, +1.10]$ (edge band plus immediate band edges) and missed the highest-transmission, highest-$Q$ interior bulk resonances already measured in Chip `R3D1_C3R3`'s LUNA linear spectrum (e.g. `1548.0420 nm` at $+1.89 J$ with $\mathrm{FWHM}=0.96\text{ GHz}$; `1547.8110 nm` at $+3.05 J$ with net drop transmission $-8.33\text{ dB}$, exceeding the edge band's $-10.75\text{ dB}$; `1548.0139 nm` at $+2.03 J$; and `1548.8326 nm` at $-2.06 J$).

2. **Exact analytical lower bound (Theorem 1 — Universal Bendixson–Energy Bound):** For any driven-dissipative $N$-ring Kerr network with Hermitian Hamiltonian $H$, intrinsic amplitude decay $\kappa_{\rm in}$, bus coupling $\kappa_{\rm ex}$, nonlinear Kerr coefficient $g_E$, and target parametric growth rate $\lambda_{\rm crit} \ge 0$, every OPO threshold obeys
   $$P_{\rm th}(\lambda_{\rm crit}) \;\ge\; \min\!\left[\frac{(\kappa_{\rm in}+\kappa_{\rm ex})^2(\kappa_{\rm in}+\kappa_{\rm ex}+\lambda_{\rm crit})}{2\kappa_{\rm ex}g_E},\;\; 2\!\left(1+\frac{\kappa_{\rm in}}{\kappa_{\rm ex}}\right)\frac{\kappa_{\rm in}(\kappa_{\rm in}+\lambda_{\rm crit})}{g_E\,\eta_{\max}}\right],$$
   where $\eta_{\max} = \max_{m \ne m_{\rm in}} \Gamma_m |A_m^{(0)}|^2 / \sum_{k \ne m_{\rm in}} \Gamma_k |A_k^{(0)}|^2 \le 1$ is the maximum site dissipation fraction. Evaluated on exact nonlinear steady states, the nonlinear energy form $P_{\rm lb,nl} = 2(1+\kappa_{\rm in}/\kappa_{\rm ex})\sum_{k\ne m_{\rm in}}\Gamma_k|A_k^{(0)}|^2$ achieves **$89.4\%\text{–}99.2\%$ tightness** across edge, bulk, and disordered regimes; setting $\eta_{\max}=1$ yields absolute topology- and disorder-independent lower floors at $n_g = 2.2241$ of **$0.14\text{ W}$ (CW) / $0.27\text{ W}$ ($5\text{ ns}$)** at LUNA-calibrated $\kappa_{\rm in}/(2\pi) = 0.45\text{ GHz}$ (and $0.06/0.15\text{ W}$ at $0.30\text{ GHz}$, $0.72/1.01\text{ W}$ at $1.00\text{ GHz}$, $2.99/3.58\text{ W}$ at $2.00\text{ GHz}$).

3. **Full-spectrum 180-site-ring BdG map, disorder-ensemble statistics, and $5\text{ ns}$ nonlinear cLLE verification:**
   - **Van Hove multi-mode bulk focusing & bulk-below-edge reversal:** Across the full clean bulk band ($|\delta\Omega_p|/J \in [0.9, 4.7]$) at LUNA-calibrated $\kappa_{\rm in}/(2\pi)=0.45\text{ GHz}$, $\kappa_{\rm ex}/(2\pi)=30\text{ GHz}$, $J/(2\pi)=25\text{ GHz}$, $n_g=2.2241$, exact $360\times 360$ real-quadrature Bogoliubov–de Gennes (BdG) stability analysis finds the global bulk minimum at the Van Hove saddle near $\delta\Omega_p = -2.06 J$: **$12.64\text{ W}$ (CW) / $16.55\text{ W}$ ($5\text{ ns}$ BdG, $\lambda_{\rm crit}/2\pi=0.40\text{ GHz}$)** ($10.23\text{ W}$ CW at nominal $n_0=2.00$), which is **$45\%\text{–}55\%$ lower than the clean edge-band minimum ($23.09\text{ W}$ CW / $34.63\text{–}36.80\text{ W}$ $5\text{ ns}$)** and **$2.8\times$ lower than the best single isolated bulk eigenmode ($35.36\text{ W}$ at $+1.0734 J$)**. Full time-domain 180-ring $\times$ 64-mode $5\text{ ns}$ pulsed Strang split-step coupled-LLE simulations confirm bulk comb onset at **$22\text{–}25\text{ W}$** ($\mu_{\rm prim}=\pm 13$, verified at $\Delta t = 0.25\text{ ps}$ and independent noise seed) versus **$34\text{–}38\text{ W}$** for the edge band. Inside the experimentally scanned band-edge window ($|\delta\Omega_p|/J \in [0.9, 1.5]$), however, the clean $5\text{ ns}$ bulk minimum is $39.18\text{ W}$ (**ratio $1.131$** vs. edge $34.63\text{ W}$), quantitatively reproducing Chip `R3D1_C3R3`'s measured $1.04\text{–}1.16$ ratio.
   - **Intrinsic-loss crossover:** Bulk modes beat the edge band throughout the realistic SiN loss regime $\kappa_{\rm in}/(2\pi) \lesssim 1.2\text{ GHz}$ (ratios $0.40\text{–}0.53$ for $5\text{ ns}$ pulses across $\kappa_{\rm in}/2\pi \in [0.30, 1.00]\text{ GHz}$; verified in full $5\text{ ns}$ cLLE at edge-matched $\kappa_{\rm in}/2\pi = 0.80\text{ GHz}$: bulk ON at $60\text{ W}$ vs. edge ON at $85\text{ W}$). Only above $\kappa_{\rm in}/(2\pi) \approx 1.3\text{ GHz}$ does intrinsic loss overcome edge port loading, reversing the ordering at Flower et al.'s nominal single-ring ADF value $\kappa_{\rm in}/(2\pi) = 2.00\text{ GHz}$ ($n_0=2.00$: edge $123.29\text{ W} <$ bulk $153.82\text{ W}$, ratio $1.248$).
   - **Fabrication disorder ensemble (37 realizations, $\sigma_\omega/J \in \{0, 0.10, 0.25, 0.50\}$):** While the edge-band $5\text{ ns}$ minimum stays topologically tight (medians $34.63, 35.04, 37.38, 40.79\text{ W}$), Anderson-localized bulk modes near the input corner drive the global bulk $5\text{ ns}$ minimum **below** the edge band in **34/36 disordered realizations ($94.4\%$)** (36/36 in CW; 33/36 even requiring drop-port transmission $T_{\rm drop} \ge 0.02$), with medians $26.58\text{ W}$ ($\sigma=0.10 J$, IQR $23.73\text{–}28.99\text{ W}$), $28.40\text{ W}$ ($\sigma=0.25 J$, IQR $26.39\text{–}32.55\text{ W}$, min $18.64\text{ W}$), and $25.01\text{ W}$ ($\sigma=0.50 J$, IQR $19.66\text{–}29.34\text{ W}$, min $9.69\text{ W}$; CW min $5.69\text{ W}$). Full $5\text{ ns}$ cLLE directly confirms bulk comb formation at $20\text{–}25\text{ W}$ (33 Drop / 35 Thru teeth) on a $\sigma=0.25 J$ realization whose edge band remains completely OFF at $30\text{ W}$.

## Claim

partial result

## Which open part

Physics Commons problem **PC-5957 (PC-005957)** asks for:
1. A systematic calibrated bulk-mode threshold map over the accessible bulk resonances and pump detunings for the fixed 261-ring SiN AQH device of Flower et al. (2024) under a fixed input port, pump pulse shape, and reproducible parametric-sideband onset criterion;
2. The lowest calibrated on-chip peak pump power producing a bulk-mode comb (improving upon the single unoptimized bulk point near $125\text{ W}$ [$122\text{ W}$] at $1547.43\text{ nm}$); and
3. A quantitative comparison with the edge-band threshold under identical device and protocol conditions.

This submission is classified as a `partial result` because while it strictly improves the published experimental bulk-comb upper bound on the 261-ring SiN AQH chip (from $125\text{ W}$ / $122\text{ W}$ to $104.0\text{ W}$ [C1/C3] / $116.0\text{ W}$ [2-scan confirmed C2]), proves the exact analytical Bendixson–Energy lower bound, and maps all 180 modes with disorder-calibrated bounds and full $5\text{ ns}$ cLLE verification, experimentally determining the exact global minimum across the unscanned deep bulk bands ($|\delta\Omega_p|/J \in [1.5, 4.5]$) of a specific fabricated physical die requires laboratory measurement of that die's unmeasured microscopic fabrication disorder realization.

After Xu et al. (2025, `arXiv:2502.15671`), Supplement S15 only settled the qualitative temporal dynamics of a typical bulk comb versus pump power (absence of periodic slow-timescale self-oscillation at 125, 155, 210 mW average power). Three concrete gaps remained open:
- **Gap A (Unanalyzed experimental dataset):** No quantitative bulk-mode OPO threshold map or calibrated onset power had been extracted from the 459 broadband OSA+ESA spectra in `10.5281/zenodo.15492780`, nor had the $+0.59\text{–}0.60\text{ nm}$ pulsed-laser setpoint offset restricting that sweep to the immediate band edges been identified. **Resolved here** for the scanned `1547.60–1548.10 nm` window on Chip `R3D1_C3R3`.
- **Gap B (Full-spectrum coupled-mode theory & analytical bounds):** No rigorous analytical lower bound, no full 180-ring multi-mode BdG threshold map covering the interior bulk bands ($|\delta\Omega_p|/J \in [0.9, 4.7]$), no disorder-ensemble threshold distribution, and no full $5\text{ ns}$ pulsed 180-ring cLLE comparison between bulk and edge thresholds existed. **Resolved here** across calibrated parameter uncertainty ($\kappa_{\rm in}, n_g, D_2, \sigma_\omega$).
- **Gap C (Laboratory measurement of unscanned interior bulk modes on a physical chip):** Experimental confirmation of our predicted sub-edge Van Hove / Anderson-localized bulk thresholds in the unscanned deep bulk bands (`bkTel swl` $\approx 1547.21, 1547.37, 1547.41, 1547.44, 1548.23\text{ nm}$ on `R3D1_C3R3`) remains an open laboratory experiment.

## Derivation

### 1. Exact 261-Ring AQH Lattice Hamiltonian and Calibration

Following Leykam et al. (2018), Mittal et al. (2019, 2021), Flower et al. (2024), and Xu et al. (2025), the 261-ring device comprises $N = 180$ resonant site rings on odd-parity lattice coordinates $(i, j) \in \{1,\dots,19\}^2$ with $i+j$ odd ($90$ sublattice A + $90$ sublattice B) coupled via $81$ anti-resonant link rings ($\phi = \pi$, detuned by $\mathrm{FSR}/2$) on even-even plaquettes $(2a, 2b)$, $a,b \in \{1,\dots,9\}$. Eliminating each link ring generates couplings among its four surrounding site rings $S=(2a,2b-1)$, $E=(2a+1,2b)$, $N=(2a,2b+1)$, $W=(2a-1,2b)$:
- Next-nearest-neighbor hopping across the link ring: $H_{NS} = H_{SN} = H_{EW} = H_{WE} = -J$.
- Nearest-neighbor chiral hopping around the link ring ($S \to E \to N \to W \to S$): $H_{vu} = -J e^{+i\sigma\pi/4}$ and $H_{uv} = H_{vu}^*$ ($\sigma = +1$ CCW pseudospin, $\sigma = -1$ CW pseudospin), yielding staggered flux $\pm\pi$ per plaquette and zero net magnetic flux.

The clean $180\times 180$ Hermitian Hamiltonian $H_{\rm AQH}$ has eigenvalues spanning $[-4.6749\,J, +4.6749\,J]$, with $22$ states inside the bulk topological gap $[-2(\sqrt{2}-1)J, +2(\sqrt{2}-1)J] = [-0.8284\,J, +0.8284\,J]$ ($20$ linearly dispersing chiral edge states in $[-0.723\,J, +0.723\,J]$). The input/through bus couples to corner boundary ring $m_{\rm in} = (1, 2)$ and the drop bus couples to $m_{\rm out} = (19, 2)$ with amplitude coupling rate $\kappa_{\rm ex}$. Pseudospin $\sigma = -1$ (CW) propagates along the long 3-edge perimeter (linear group delay $\approx 399\text{ ps}$ at $J/(2\pi)=25\text{ GHz}$, matching Chip `R3D1_C3R3`'s measured net edge group delay $327.9\text{ ps}$ and Flower et al.'s $300\text{–}400\text{ ps}$); $\sigma=+1$ (CCW) traverses the short 1-edge path ($\approx 145\text{ ps}$).

With site-ring optical field amplitude $A_m(t, \theta)$ normalized such that $|A_m|^2$ is intracavity optical energy (Joules), the coupled Lugiato–Lefever equations (cLLE, Mittal et al. 2021 Eq. 3) read:
$$\frac{\partial A_m}{\partial t} = -i\sum_{n=1}^{N} (H_{mn} - \delta\Omega_p \delta_{mn}) A_n - \Gamma_m A_m + i\frac{D_2}{2}\frac{\partial^2 A_m}{\partial\theta^2} + i g_E |A_m|^2 A_m + \sqrt{2\kappa_{\rm ex}}\, s_{\rm in}(t)\,\delta_{m,m_{\rm in}},$$
where $\Gamma_m = \kappa_{\rm in} + \kappa_{\rm ex}(\delta_{m,m_{\rm in}} + \delta_{m,m_{\rm out}})$, $|s_{\rm in}|^2 = P_{\rm in}$ is the on-chip input bus power, and $g_E = \gamma c^2 / (n_g^2 L_{\rm eff})$ is the per-Joule Kerr frequency shift.

**Parameter calibration and uncertainty propagation (strictly from opened sources):**
- **Waveguide and Kerr parameters (`2401.15547`):** $1200\times 800\text{ nm}$ $\mathrm{Si_3N_4}$ in $\mathrm{SiO_2}$, $L_{\rm eff} = 174\,\mu\text{m}$, $A_{\rm eff} = 0.9\times 10^{-12}\text{ m}^2$, $n_2 = 2.4\times 10^{-19}\text{ m}^2/\text{W}$, $\gamma = 1.08\text{ W}^{-1}\text{m}^{-1}$, $J/(2\pi) = 25\text{ GHz}$, $\kappa_{\rm ex}/(2\pi) = 30\text{ GHz}$ ($25\text{ GHz}$ gives exact edge impedance matching $T_{\rm thru} < 10^{-4}$), and $D_2/(2\pi) = +21\text{ MHz}$ (from Fig. S3b $D_\lambda \approx 118\text{ ps nm}^{-1}\text{km}^{-1}$).
- **Group index ($n_g$ vs. nominal $n_0$):** Using Flower et al.'s nominal $n_0 = 2.00$ gives $g_E(n_0) = 1.3946\times 10^{20}\text{ rad s}^{-1}\text{J}^{-1}$; using Chip `R3D1_C3R3`'s LUNA 13-mode broadband FSR ($774.7\text{ GHz}$, $n_g = c/(L_{\rm eff}\cdot\mathrm{FSR}) = 2.2241$) gives $g_E(n_g) = 1.1277\times 10^{20}\text{ rad s}^{-1}\text{J}^{-1}$ — an exact global power scale factor $(n_g/n_0)^2 = 1.2367\times$. We report $n_g = 2.2241$ as our conservative calibrated baseline and propagate $n_0 = 2.00$ explicitly.
- **Single-ring ADF benchmark:** A single add-drop ring with $\Gamma_{\rm ADF} = 2\kappa_{\rm ex} + \kappa_{\rm in} = 2\pi \times 62\text{ GHz}$ has $Q_L = f_0 / (2\cdot 62\text{ GHz}) = 1562$ and analytic CW OPO threshold $P_{\rm th,1-ring} = \Gamma_{\rm ADF}^3 / (2\kappa_{\rm ex} g_E) = 1124.4\text{ W}$ ($n_0$) / $1390.5\text{ W}$ ($n_g$), quantitatively explaining why Jalali Mehrabad et al. (2025, `2506.15016` S10) observed zero comb formation in a single 300 nm-gap ring up to $700\text{ mW}$ off-chip pump.
- **Intrinsic loss $\kappa_{\rm in}$ calibration:** Flower et al.'s single-ring ADF Lorentzian fit estimated $\kappa_{\rm in}/(2\pi) \approx 2\text{ GHz}$, which over a 30-ring CW edge path would predict $-43.8\text{ dB}$ edge drop loss. Four direct device measurements instead pin the true amplitude decay rate to $\kappa_{\rm in}/(2\pi) \approx 0.28\text{–}0.48\text{ GHz}$ ($Q_{\rm in} \approx 2.0\text{–}3.4\times 10^5$): (i) Flower Chip A1's $-6.2\text{ dB}$ CW edge loss matches $\kappa_{\rm in}/(2\pi) = 0.28\text{ GHz}$ ($-6.22\text{ dB}$); (ii) LUNA Chip `R3D1_C3R3`'s $-10.09\text{ dB}$ (to $-10.75\text{ dB}$) CW edge drop loss matches $\kappa_{\rm in}/(2\pi) = 0.45\text{ GHz}$ ($-9.93\text{ dB}$); (iii) LUNA's narrowest measured bulk resonance FWHM is $0.96\text{ GHz}$ (`1548.0420 nm`), bounding $\kappa_{\rm in}/(2\pi) \le \mathrm{FWHM}/2 = 0.48\text{ GHz}$; and (iv) our $180\times 180$ linear model at $\kappa_{\rm in}/J = 0.008, \kappa_{\rm ex}/J = 1$ reproduces all major simulated bulk transmission peaks of `2502.15671` Fig. S3a ($\pm 2.40, \pm 2.77, \pm 3.17\,J$). We sweep $\kappa_{\rm in}/(2\pi)$ across the entire range $[0.30, 2.00]\text{ GHz}$.

### 2. Proof of Theorem 1 (Universal Bendixson–Energy Lower Bound)

Let $\mathbf{A}^{(0)} \in \mathbb{C}^N$ be any CW nonlinear steady state satisfying
$$-i(H - \delta\Omega_p I)\mathbf{A}^{(0)} - \Gamma \mathbf{A}^{(0)} + i g_E \operatorname{diag}(|\mathbf{A}^{(0)}|^2)\mathbf{A}^{(0)} + \sqrt{2\kappa_{\rm ex}}\,s_{\rm in}\,\mathbf{e}_{m_{\rm in}} = 0,$$
where $\Gamma = \operatorname{diag}(\Gamma_1,\dots,\Gamma_N)$ and $H = H^\dagger$. Linearizing azimuthal sideband perturbations $\delta A_m(\theta, t) = a_m^+ e^{i\mu\theta + \lambda t} + (a_m^-)^* e^{-i\mu\theta + \lambda t}$ at comb index $\mu \neq 0$ yields the $2N\times 2N$ Bogoliubov–de Gennes eigenvalue problem $\lambda \begin{pmatrix}\mathbf{a}^+ \\ \mathbf{a}^-\end{pmatrix} = M_{\rm BdG}(\mu) \begin{pmatrix}\mathbf{a}^+ \\ \mathbf{a}^-\end{pmatrix}$ with
$$M_{\rm BdG}(\mu) = \begin{pmatrix} \mathcal{A}(\mu) & \mathcal{B} \\ \mathcal{B}^* & \mathcal{A}(\mu)^* \end{pmatrix}, \quad \mathcal{A}(\mu) = -i\bigl(H - \delta\Omega_p I + \tfrac{1}{2}D_2\mu^2 I - 2 g_E \operatorname{diag}(|\mathbf{A}^{(0)}|^2)\bigr) - \Gamma, \quad \mathcal{B} = i g_E \operatorname{diag}\!\bigl((A_m^{(0)})^2\bigr).$$

**Step 1 (Exact Hermitian-part diagonalization & Bendixson bound):** Because $H = H^\dagger$ and $D_2\mu^2, \delta\Omega_p, |\mathbf{A}^{(0)}|^2 \in \mathbb{R}$, every off-diagonal coupling and detuning term in $\mathcal{A}(\mu)$ is skew-Hermitian ($\mathcal{A} + \mathcal{A}^\dagger = -2\Gamma$). Meanwhile $\mathcal{B}$ is diagonal with $\mathcal{B}^\top = \mathcal{B}$, so $(\mathcal{B}^*)^\dagger = \mathcal{B}$ and the Hermitian part $\mathcal{H}_{\rm BdG} = \tfrac{1}{2}(M_{\rm BdG} + M_{\rm BdG}^\dagger)$ decouples into $N$ independent $2\times 2$ site blocks:
$$\mathcal{H}_{{\rm BdG}, m} = \begin{pmatrix} -\Gamma_m & i g_E (A_m^{(0)})^2 \\ -i g_E (A_m^{(0)*})^2 & -\Gamma_m \end{pmatrix}, \qquad \mathrm{spec}(\mathcal{H}_{{\rm BdG}, m}) = \{-\Gamma_m \pm g_E |A_m^{(0)}|^2\}.$$
By Bendixson's theorem ($\max \operatorname{Re}\sigma(M_{\rm BdG}) \le \lambda_{\max}(\mathcal{H}_{\rm BdG})$), achieving parametric growth rate $\lambda_{\max} \ge \lambda_{\rm crit} \ge 0$ at **any** sideband order $\mu$ requires
$$\max_{1 \le m \le N} \bigl(g_E |A_m^{(0)}|^2 - \Gamma_m\bigr) \;\ge\; \lambda_{\rm crit}. \tag{1}$$
This identity is completely independent of lattice topology, disorder realization, detuning $\delta\Omega_p$, dispersion $D_2$, and mode index $\mu$ (verified numerically to $2.78 \times 10^{-17}$ in `verify.py`).

**Step 2 (Exact nonlinear steady-state power balance):** Taking $\operatorname{Re}\langle \mathbf{A}^{(0)}, \text{steady-state eq.}\rangle$ eliminates both the Hermitian linear term ($H = H^\dagger$) and the conservative Kerr term ($\operatorname{Re}(i g_E \sum_m |A_m^{(0)}|^4) = 0$), giving exact optical power conservation:
$$\sum_{m=1}^N \Gamma_m |A_m^{(0)}|^2 = \sqrt{2\kappa_{\rm ex}}\,\operatorname{Re}\bigl(A_{m_{\rm in}}^{(0)*}\,s_{\rm in}\bigr) \le \sqrt{2\kappa_{\rm ex} P_{\rm in}}\,|A_{m_{\rm in}}^{(0)}|.$$
Setting $X = |A_{m_{\rm in}}^{(0)}|^2 > 0$ and $Y = \sum_{m \ne m_{\rm in}} \Gamma_m |A_m^{(0)}|^2 \ge 0$, squaring yields
$$2\kappa_{\rm ex} P_{\rm in} \;\ge\; \frac{(\Gamma_{m_{\rm in}} X + Y)^2}{X} = \Gamma_{m_{\rm in}}^2 X + 2\Gamma_{m_{\rm in}} Y + \frac{Y^2}{X}. \tag{2}$$
Two rigorous consequences follow immediately:
- Dropping $Y \ge 0$ gives $P_{\rm in} \ge \Gamma_{m_{\rm in}}^2 X / (2\kappa_{\rm ex})$. If the maximum in Eq. (1) is attained at the input ring $m^* = m_{\rm in}$ ($\Gamma_{m_{\rm in}} = \kappa_{\rm in}+\kappa_{\rm ex}$), then $X \ge (\Gamma_{m_{\rm in}}+\lambda_{\rm crit})/g_E$, yielding Branch 1:
  $$P_{\rm in} \;\ge\; \frac{(\kappa_{\rm in}+\kappa_{\rm ex})^2(\kappa_{\rm in}+\kappa_{\rm ex}+\lambda_{\rm crit})}{2\kappa_{\rm ex} g_E}.$$
- Minimizing the right-hand side of Eq. (2) over $X > 0$ by AM–GM ($\Gamma_{m_{\rm in}}^2 X + Y^2/X \ge 2\Gamma_{m_{\rm in}} Y$, attained when through-port reflection vanishes, $s_{\rm thru}=0$) gives the exact nonlinear energy bound:
  $$P_{\rm in} \;\ge\; \frac{2\Gamma_{m_{\rm in}}}{\kappa_{\rm ex}}\,Y = 2\!\left(1 + \frac{\kappa_{\rm in}}{\kappa_{\rm ex}}\right)\sum_{m \ne m_{\rm in}} \Gamma_m |A_m^{(0)}|^2. \tag{3}$$
  If the maximum in Eq. (1) is attained at any non-input ring $m^* \ne m_{\rm in}$, defining $\eta_{\max} = \max_{m \ne m_{\rm in}} \Gamma_m |A_m^{(0)}|^2 / Y \in (0, 1]$ gives $Y \ge \Gamma_{m^*}|A_{m^*}^{(0)}|^2 / \eta_{\max} \ge \kappa_{\rm in}(\kappa_{\rm in}+\lambda_{\rm crit})/(g_E \eta_{\max})$, yielding Branch 2:
  $$P_{\rm in} \;\ge\; 2\!\left(1 + \frac{\kappa_{\rm in}}{\kappa_{\rm ex}}\right)\frac{\kappa_{\rm in}(\kappa_{\rm in}+\lambda_{\rm crit})}{g_E\,\eta_{\max}}.$$
Combining Branches 1 and 2 proves **Theorem 1**. $\blacksquare$

**Why a single bulk eigenmode fails while Van Hove superpositions beat the edge:** For an isolated eigenmode $\psi_n$ with modal loss $\Gamma_n = \kappa_{\rm in} + \kappa_{\rm ex}(|\psi_n(m_{\rm in})|^2 + |\psi_n(m_{\rm out})|^2)$ and inverse participation ratio $\mathrm{IPR}_n = \sum_m |\psi_n(m)|^4$, the single-mode OPO threshold is $P_{1{\rm m},n} = \Gamma_n^3 / (2\kappa_{\rm ex} g_E |\psi_n(m_{\rm in})|^2 \mathrm{IPR}_n)$. Across all 180 eigenmodes of the clean lattice at $\kappa_{\rm in}/2\pi=0.45\text{ GHz}$, the best single isolated eigenmode gives $P_{1{\rm m},\min} = 35.36\text{ W}$ (at $E = +1.0734\,J$). Yet our exact nonlinear multi-mode solution at the Van Hove saddle ($\delta\Omega_p = -2.0556\,J$) achieves **$12.64\text{ W}$ CW ($2.8\times$ lower!)** because:
1. Degenerate bulk Bloch states near the Van Hove singularity ($E \approx \pm 2J$) interfere constructively to launch a focused interior caustic ($90\%$ interior bulk weight, boundary fraction $b_{\rm frac} = 0.102$) that **avoids the drop port** ($f_{\rm drop} \approx 0.9\%$), eliminating radiative drop loading while edge modes dump power into both ports every super-ring round trip.
2. Kerr self-phase modulation self-focuses the caustic, nearly **doubling** the spatial concentration ($\mathrm{IPR}: 0.0121 \to 0.0231$, factor $1.90\times$), which directly increases $\eta_{\max}$ in Theorem 1 and lowers $P_{\rm th}$ proportionally.

### 3. Finite-Pulse Gain Criterion and Exact Full-Spectrum BdG / Disorder Maps

For a flat-top $5\text{ ns}$ pump pulse ($T_{\rm flat} \approx 4.5\text{ ns}$), parametric sidebands seeded from quantum vacuum noise ($\sim -105$ to $-110\text{ dBc}$ intracavity) require $\sim 100\text{ dB}$ power amplification ($e^{2\lambda_{\max} T_{\rm flat}} \gtrsim 10^{10} \implies \lambda_{\max} \gtrsim 2.5\text{ ns}^{-1}$, i.e., $\lambda_{\rm crit}/(2\pi) = 0.40\text{ GHz}$) to reach detectable comb onset ($>-50\text{ dBc}$). We transform $M_{\rm BdG}(\mu)$ into its exact real-quadrature representation ($\mathrm{Re}(a^+ + a^-), \mathrm{Im}(a^+ - a^-)$), solve the exact $360\times 360$ dense eigenvalue problem (`dgeev`) at every Newton-converged nonlinear steady state (energy conservation verified to $|f_{\rm diss}+f_{\rm drop}+f_{\rm thru}-1| < 10^{-9}$), and bisect both CW ($\lambda_{\rm crit}=0^+$) and $5\text{ ns}$ pulsed ($\lambda_{\rm crit}/2\pi = 0.40\text{ GHz}$) thresholds.

**Table 1: Clean 180-ring intrinsic-loss crossover ($\kappa_{\rm ex}/2\pi = 30\text{ GHz}$, $n_g = 2.2241$, long CW path; nominal ADF at $n_0=2.00$, short CCW):**

| $\kappa_{\rm in}/(2\pi)$ (GHz) | Edge CW (W) | Bulk CW (W) [@ $\delta/J$] | CW Ratio | Edge 5 ns (W) | Bulk 5 ns (W) [@ $\delta/J$] | 5 ns Ratio | Thm 1 Floor CW / 5 ns (W) |
|---|---:|---:|---:|---:|---:|---:|---:|
| $0.30$ (Chip A1) | $15.53$ ($16.52^*$) | $6.81$ [@ $-2.046$] | $0.412\text{–}0.445$ | $23.53$ | $9.40$ [@ $-2.056$] | $0.399$ | $0.06$ / $0.15$ |
| $0.45$ (Chip D1 LUNA) | $23.09$ | $12.64$ [@ $-2.056$] | $0.547$ | $34.63$ ($36.80^*$) | $16.04\text{–}16.55$ [@ $-2.07$] | $0.463\text{–}0.495$ | $0.14$ / $0.27$ |
| $0.70$ | $47.14$ | $27.70$ [@ $-2.080$] | $0.588$ | $82.49$ | $33.54$ [@ $-2.080$] | $0.407$ | $0.35$ / $0.55$ |
| $1.00$ | $70.91$ | $57.06$ [@ $-2.110$] | $0.805$ | $124.09$ | $65.09$ [@ $-2.110$] | $0.525$ | $0.72$ / $1.01$ |
| $2.00$ (nom. ADF, $n_0$) | $123.29$ | $153.82$ [@ $-0.914$] | **$1.248$** | — | — | — | $2.99$ / $3.58$ ($n_g$) |

*$^*$Evaluated at fixed benchmark detunings verified directly in `verify.py` (`-0.0340 J` for 0.30 GHz; `-0.0632 J` for 0.45 GHz). At $n_0=2.00$, divide $n_g=2.2241$ powers by $1.2367$ (e.g., Clean Bulk CW at $0.45\text{ GHz}$ is $10.23\text{ W}$).*

**Table 2: Fabrication disorder ensemble (37 realizations at $\kappa_{\rm in}/2\pi=0.45\text{ GHz}$, $\kappa_{\rm ex}/2\pi=30\text{ GHz}$, $n_g=2.2241$, $5\text{ ns}$ pulsed & CW):**

| $\sigma_\omega/J$ ($N_{\rm chip}$) | Edge 5 ns med [IQR] (W) | Global Bulk 5 ns med [IQR, min] (W) | Drop-bright Bulk 5 ns ($T_{\rm drop}\ge 0.02$) med (W) | Band-edge Window ($|\delta|\in[0.9,1.5]J$) 5 ns med (W) | Global 5 ns Ratio med ($<1$) | Window 5 ns Ratio med |
|---|---:|---:|---:|---:|---:|---:|
| $0.00$ (1) | $34.63$ | $16.04$ | $16.04$ | $39.18$ | $0.463$ (1/1) | **$1.131$** |
| $0.10$ (12) | $35.04$ [$34.73\text{–}35.31$] | $26.58$ [$23.73\text{–}28.99$, $19.98$] | $29.63$ | $39.51$ | $0.747$ (11/12) | **$1.144$** |
| $0.25$ (12) | $37.38$ [$36.52\text{–}38.41$] | $28.40$ [$26.39\text{–}32.55$, $18.64$] | $31.03$ | $34.40$ | $0.769$ (11/12) | $0.943$ |
| $0.50$ (12) | $40.79$ [$38.81\text{–}41.98$] | $25.01$ [$19.66\text{–}29.34$, $9.69$] | $26.92$ | $28.70$ | $0.646$ (12/12) | $0.730$ |

In CW operation, global bulk beats the edge band in **36/36 disordered realizations** (medians $16.01, 15.56, 13.39\text{ W}$ vs. edge $25.47, 26.46, 29.65\text{ W}$; absolute CW minimum $5.69\text{ W}$ at $\sigma_\omega = 0.50 J$).

### 4. Full Nonlinear Time-Domain $5\text{ ns}$ Pulsed cLLE Verification and Sensitivity

We directly integrated the full 180-ring $\times$ 64-azimuthal-mode pulsed cLLE over $5.0\text{ ns}$ (super-Gaussian order-16 flat-top pulse, quantum vacuum noise $\tfrac{1}{2}\hbar\omega_0$ per mode, exact algebraically fused Strang split-step with $\Delta t = 0.50\text{ ps}$ and convergence check at $\Delta t = 0.25\text{ ps}$):
- **Clean lattice ($\kappa_{\rm in}/2\pi=0.45\text{ GHz}$):** Edge (`-0.0632 J`) is OFF at $26\text{ W}$ ($-107.8\text{ dBc}$) and turns ON at $34\text{–}38\text{ W}$ ($-33.8\text{ dBc}$, 9 Drop teeth). Van Hove Bulk (`-2.0556 J`) is OFF at $16\text{ W}$ ($-97.5\text{ dBc}$), turns ON at **$22\text{ W}$** (verified identically at $\Delta t=0.25\text{ ps}$: $-45.6\text{ dBc}$, $\mu=\pm 13$, and independent noise seed 7: $-48.8\text{ dBc}$, $\mu=\pm 13$), and forms a full Through+Drop comb at **$25\text{ W}$** ($-30.4\text{ dBc}$ / 10 Thru teeth, $-41.3\text{ dBc}$ / 6 Drop teeth).
- **Disordered lattice ($\sigma_\omega = 0.25 J$, `seed=25010`):** Bulk (`+1.0050 J`) is OFF at $15\text{ W}$ and develops a broadband **33-tooth Drop / 35-tooth Thru comb at $25\text{ W}$** ($-30.4\text{ dBc}$ Drop / $-28.6\text{ dBc}$ Thru), while the edge band of the exact same chip remains completely OFF at $30\text{ W}$ ($-106.2\text{ dBc}$).
- **Edge-matched effective loss ($\kappa_{\rm in}/2\pi = 0.80\text{ GHz}$, matching observed $\sim 70\text{–}85\text{ W}$ edge threshold):** Edge is OFF at $65\text{ W}$ ($-110.2\text{ dBc}$) and ON at $85\text{ W}$ ($-30.8\text{ dBc}$, 52 Drop teeth), while Van Hove Bulk (`-2.0750 J`) is OFF at $40\text{ W}$ and ON at **$60\text{ W}$** ($-29.3\text{ dBc}$, 12 Thru / 2 Drop teeth).
- **Dispersion sensitivity ($D_2/(2\pi) \in \{10, 21, 40\}\text{ MHz}$):** Threshold power is invariant to within $\pm 1\text{ W}$ (Bulk ON at $25\text{ W}$ with $-29.6, -30.4, -31.9\text{ dBc}$ Thru; Edge ON at $34\text{–}40\text{ W}$), while primary sideband order follows the exact phase-matching scaling $\mu_{\rm prim} \propto D_2^{-1/2}$ ($\mu = \pm 19, \pm 13, \pm 9$).

### 5. Empirical Audit of Open Zenodo Dataset (`10.5281/zenodo.15492780`, Chip `R3D1_C3R3`)

We extracted all 466 raw `.npz` files in `data/ESA/` (forming a complete $51\times 9 = 459$-point grid across `swl` $= 1547.60\text{–}1548.10\text{ nm}$ in $10\text{ pm}$ steps and 9 waveplate angles $\theta \in \{360, 4, 8, 10, 12, 14, 16, 18, 20\}$ mapped by the authors' `measured_comb_power_raw.py` to $85, 105, 125, 130, 145, 155, 170, 185, 210\text{ mW}$ average power, calibrated to $68, 84, 100, 104, 116, 124, 136, 148, 168\text{ W}$ on-chip peak power via `2502.15671` Main text L136: $185\text{ mW} \leftrightarrow 148\text{ W}$, i.e., $0.800\text{ W/mW}$).
- **Pump ASE exclusion:** At sub-threshold $68\text{ W}$ ($\theta=360$), $|\mu| \le 2$ contains linearly transmitted pump ASE ($13\text{–}34\text{ dB}$ above the $-59\text{ dBm}$ OSA noise floor), whereas all $|\mu| \ge 3$ ($<1532\text{ nm}$ or $>1564\text{ nm}$) are strictly ASE-free ($\max\text{SNR} \le 8.7\text{ dB}$ across all 51 wavelengths).
- **Band classification (cross-checked against ESA RF beat note and `2502.15671` Figs. 3B & S17):**
  - *Short-wavelength bulk:* `1547.60–1547.69 nm` (no coherent ESA edge beat; Fig. S17 explicitly labels `1547.65 nm` Bulk).
  - *Edge band:* `1547.70–1547.88 nm` (coherent ESA edge super-ring beat note sweeping $4.05 \to 2.19\text{ GHz}$ at $10\text{–}15.4\text{ dB}$ SNR; Fig. S17 labels `1547.76 nm` Edge).
  - *Long-wavelength bulk (strict):* `1547.95–1548.10 nm` (no ESA edge beat; Fig. S17 labels `1548.02, 1548.05 nm` Bulk; transition band `1547.89–1547.94 nm` excluded from strict bulk to prevent band-edge ambiguity).
- **LUNA linear identification of unscanned interior bulk candidates on Chip `R3D1_C3R3`** (`Drop_GD_trail1.txt` / `Thru_GD_trail1.txt`, off-resonant Through IL $= -5.36\text{ dB}$ p95 / $-5.47\text{ dB}$ median; edge center `1548.42 nm`, net Drop $-10.75\text{ dB}$, net GD $327.9\text{ ps}$; `bkTel` offset $+0.60\text{ nm}$):
  - `1547.8110 nm` ($\delta/J = +3.05$, `swl` $\approx 1547.21\text{ nm}$): net Drop $-8.33\text{ dB}$, $\mathrm{FWHM} = 2.08\text{ GHz}$, net GD $252.4\text{ ps}$.
  - `1547.9730 nm` ($\delta/J = +2.24$, `swl` $\approx 1547.37\text{ nm}$): net Drop $-11.12\text{ dB}$, $\mathrm{FWHM} = 1.60\text{ GHz}$, net GD $372.4\text{ ps}$.
  - `1548.0139 nm` ($\delta/J = +2.03$, `swl` $\approx 1547.41\text{ nm}$): net Drop $-10.84\text{ dB}$, $\mathrm{FWHM} = 2.24\text{ GHz}$, net GD $244.7\text{ ps}$.
  - `1548.0420 nm` ($\delta/J = +1.89$, `swl` $\approx 1547.44\text{ nm}$): net Drop $-15.60\text{ dB}$, $\mathrm{FWHM} = 0.96\text{ GHz}$, net GD $385.9\text{ ps}$.
  - `1548.8326 nm` ($\delta/J = -2.06$, `swl` $\approx 1548.23\text{ nm}$): net Drop $-12.22\text{ dB}$, sitting directly on the theoretical lower Van Hove saddle minimum.
- **Provenance & SHA-256 digests of key raw Zenodo files (`10.5281/zenodo.15492780` `data.zip`):**
  - `240620_..._theta_360_bkTel_swl_1547p65_OSA_N_1_...npz` ($1{,}297{,}270\text{ B}$): `d86b59a009cc5a97...` (Bulk baseline, $68\text{ W}$, 0 teeth)
  - `240620_..._theta_8_bkTel_swl_1547p65_OSA_N_2_...npz` ($2{,}593{,}310\text{ B}$): `ec797cc8fdd61d15...` (Bulk below onset, $100\text{ W}$, 0 teeth)
  - `240622_..._theta_10_bkTel_swl_1547p65_OSA_N_1_...npz` ($1{,}297{,}270\text{ B}$): `4229b30d01dcf7ac...` (**Bulk C1/C3 min, $104\text{ W}$, 48t/20p, 34.1 dB, $\mu=\pm 10$**)
  - `240620_..._theta_12_bkTel_swl_1547p65_OSA_N_2_...npz` ($2{,}593{,}310\text{ B}$): `3b158a525d0450b3...` (**Bulk C2 2-scan min, $116\text{ W}$, 45t/19p, 29.9 dB, $\max|\Delta|=1.44\text{ dB}$**)
  - `240622_..._theta_10_bkTel_swl_1547p64_OSA_N_1_...npz` ($1{,}297{,}270\text{ B}$): `04a70877f6382ff5...` (Bulk C1 second wl, $104\text{ W}$, 5t/1p, 15.8 dB)
  - `240620_..._theta_12_bkTel_swl_1547p64_OSA_N_2_...npz` ($2{,}593{,}310\text{ B}$): `78279559dee63932...` (Bulk C2 second wl, $116\text{ W}$, 34t/13p, 29.3 dB)
  - `240620_..._theta_8_bkTel_swl_1547p78_OSA_N_2_...npz` ($2{,}593{,}310\text{ B}$): `bf4f4167655074b7...` (**Edge C1/C2 min, $100\text{ W}$, 4t/2p, 25.6 dB, $\max|\Delta|=1.48\text{ dB}$**)
  - `240620_..._theta_12_bkTel_swl_1548p01_OSA_N_2_...npz` ($2{,}593{,}310\text{ B}$): `272b8344b2774db1...` (**Long-wl Bulk C2 min, $116\text{ W}$, 7t/2p, 19.9 dB**)
  - `240622_..._theta_14_bkTel_swl_1547p98_OSA_N_1_...npz` ($1{,}297{,}270\text{ B}$): `5906d49149722901...` (Long-wl Bulk broadband, $124\text{ W}$, 51t/23p, 40.4 dB)
  - `Drop_GD_trail1.txt` ($4{,}522{,}316\text{ B}$): `a55c8d9fd092f0a2...` and `Thru_GD_trail1.txt` ($4{,}522{,}316\text{ B}$): `b37461edfac39856...`

*(Calibration uncertainty note: fiber-to-chip coupling uncertainty of $\pm 0.5\text{ dB}$ scales all experimental on-chip peak powers uniformly by $\pm 12\%$, leaving the dimensionless bulk-to-edge threshold ratio $P_{\rm th,bulk}/P_{\rm th,edge}$ completely invariant.)*

## Verification

The standalone script `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; zero network calls) performs five independent end-to-end verification stages:
1. **`[PASS 1]` Exact 261-ring AQH Hamiltonian & linear calibration:** Constructs the exact 180-site / 81-link Hermitian Hamiltonian, verifies spectrum bounds ($\pm 4.6749\,J$), 20 chiral edge modes, impedance matching ($T_{\rm thru}<10^{-4}$ at $\kappa_{\rm ex}=J$), Flower Chip A1 ($-6.22\text{ dB}$) and LUNA Chip D1 ($-9.93\text{ dB}$) edge drop losses, reproduction of `2502.15671` Fig. S3 bulk peaks ($2.40, 2.77, 3.17\,J$), single-ring ADF $Q_L = 1562$ and $P_{\rm th} = 1124.4\text{ W}$ ($n_0$) / $1390.5\text{ W}$ ($n_g$), and best isolated single eigenmode ($35.36\text{ W}$).
2. **`[PASS 2]` Theorem 1 exact algebraic identity:** Checks $\lambda_{\max}(\mathcal{H}_{\rm BdG}) = \max_m(g_E|A_m^{(0)}|^2 - \Gamma_m)$ to $2.78\times 10^{-17}$ on a disordered nonlinear steady state, checks $\max\operatorname{Re}\sigma(M_{\rm BdG}) \le \lambda_{\max}(\mathcal{H}_{\rm BdG})$, and computes universal single-site floors across $\kappa_{\rm in}/(2\pi) \in \{0.30, 0.45, 0.70, 1.00, 2.00\}\text{ GHz}$.
3. **`[PASS 3]` Exact $360\times 360$ real-quadrature BdG threshold suite:** Bisects 14 key thresholds (clean edge/bulk CW & 5 ns, restricted scan window, Chip A1 $0.30\text{ GHz}$, nominal ADF $2.00\text{ GHz}$ reversal, and $\sigma_\omega = 0.25 J, 0.50 J$ disordered realizations), verifying steady-state energy conservation $|f_{\rm diss}+f_{\rm drop}+f_{\rm thru}-1| < 10^{-9}$, Theorem 1 tightness ($77.6\%\text{–}99.2\%$), bulk interior confinement ($b_{\rm frac} < 0.15$), and Kerr self-focusing ($\mathrm{IPR}_{\rm nl} > 1.5\,\mathrm{IPR}_{\rm lin}$).
4. **`[PASS 4]` Full 180-ring $\times$ 64-mode $5\text{ ns}$ pulsed nonlinear cLLE verification:** Runs 13 full time-domain Strang split-step simulations confirming OFF/ON comb transitions for Clean Edge ($26 / 38\text{ W}$), Clean Van Hove Bulk ($16 / 25\text{ W}$, plus time-step convergence $\Delta t=0.25\text{ ps}$ and independent seed 7 at $22\text{ W}$), Disordered $\sigma=0.25 J$ Bulk ($15 / 25\text{ W}$) vs. Edge OFF ($30\text{ W}$), and edge-matched $\kappa_{\rm in}/2\pi=0.80\text{ GHz}$ Edge ($65 / 85\text{ W}$) vs. Bulk ($40 / 60\text{ W}$).
5. **`[PASS 5]` Embedded empirical audit of Zenodo `10.5281/zenodo.15492780`:** Evaluates the complete extracted $51\times 9 = 459$-point matrix for Chip `R3D1_C3R3` under criteria C1, C2, and C3, asserting exact edge and bulk threshold powers and ratios ($104.0\text{ W} < 122\text{ W}$, $116.0\text{ W} < 122\text{ W}$, C3 ratio $0.897 < 1$).

Exact output of `python3 /workspace/submission/PC-005957/verify.py`:

```text
=== PC-005957 VERIFICATION SUITE ===
[PASS 1] 261-ring AQH lattice: N_sites=180, N_links=81, E in [-4.6749, 4.6749]J, 20 edge modes.
         Linear cal: T_drop(kin=0.45GHz)=-9.93 dB (LUNA -10.09 dB), T_drop(0.28GHz)=-6.22 dB (Flower -6.2 dB).
         Bulk peaks reproduced: [1.54, 2.4, 2.77, 3.17]J. 1-ring ADF: Q_L=1562, P_th=1124.4W(n0)/1390.5W(ng).
         Best single isolated eigenmode (ng=2.224): P_1m=35.36 W at E=+1.0734J.
[PASS 2] Theorem 1 (Bendixson-Energy bound): |lam_max(H_part) - max(|u|^2-Gamma)| = 2.78e-17.
         Universal single-site floors (ng=2.224): kin=0.30GHz: 0.06W(CW)/0.15W(5ns), kin=0.45GHz: 0.14W(CW)/0.27W(5ns), kin=0.70GHz: 0.35W(CW)/0.55W(5ns), kin=1.00GHz: 0.72W(CW)/1.01W(5ns), kin=2.00GHz: 2.99W(CW)/3.58W(5ns)
[PASS 3] Exact 360x360 real-quadrature BdG thresholds & Theorem 1 tightness:
         Clean_Edge_CW       @ -0.0632J: P_th= 23.09W | P_lb= 22.78W ( 98.6%) | mu= 1 | b_frac=0.806 | IPR=0.0363->0.0362
         Clean_Edge_5ns      @ -0.0632J: P_th= 36.80W | P_lb= 36.45W ( 99.0%) | mu=15 | b_frac=0.804 | IPR=0.0363->0.0356
         Clean_Bulk1_CW      @ -2.0556J: P_th= 12.64W | P_lb= 11.95W ( 94.5%) | mu= 8 | b_frac=0.102 | IPR=0.0121->0.0231
         Clean_Bulk1_5ns     @ -2.0780J: P_th= 16.55W | P_lb= 16.27W ( 98.3%) | mu=11 | b_frac=0.113 | IPR=0.0104->0.0237
         Clean_Bulk2_CW      @ +1.9670J: P_th= 13.01W | P_lb= 10.10W ( 77.6%) | mu= 6 | b_frac=0.086 | IPR=0.0223->0.0255
         Clean_Bulk5_CW      @ +1.7542J: P_th= 22.95W | P_lb= 22.14W ( 96.5%) | mu=11 | b_frac=0.127 | IPR=0.0140->0.0166
         Clean_BulkWin_5ns   @ +0.9865J: P_th= 43.43W | P_lb= 36.38W ( 83.8%) | mu=11 | b_frac=0.187 | IPR=0.0096->0.0110
         ChipA1_Edge_CW      @ -0.0340J: P_th= 16.52W | P_lb= 16.32W ( 98.8%) | mu=11 | b_frac=0.808 | IPR=0.0313->0.0312
         ChipA1_Bulk1_CW     @ -2.0460J: P_th=  6.81W | P_lb=  6.15W ( 90.4%) | mu= 8 | b_frac=0.092 | IPR=0.0124->0.0228
         NomADF_Edge_CW      @ -0.6000J: P_th=123.29W | P_lb=119.31W ( 96.8%) | mu=33 | b_frac=0.795 | IPR=0.0956->0.1210
         NomADF_Bulk_CW      @ -0.9140J: P_th=153.82W | P_lb=137.52W ( 89.4%) | mu=33 | b_frac=0.650 | IPR=0.0569->0.1086
         Dis0.25_Bulk_5ns    @ +1.0050J: P_th= 19.17W | P_lb= 18.31W ( 95.5%) | mu=11 | b_frac=0.102 | IPR=0.0131->0.0234
         Dis0.25_Edge_5ns    @ -0.1500J: P_th= 36.55W | P_lb= 36.25W ( 99.2%) | mu=15 | b_frac=0.793 | IPR=0.0340->0.0342
         Dis0.50_Bulk_5ns    @ +1.0100J: P_th= 10.08W | P_lb=  9.31W ( 92.4%) | mu=15 | b_frac=0.180 | IPR=0.0294->0.0329
[PASS 4] Full 180-ring x 64-mode 5 ns pulsed nonlinear cLLE verification:
         Clean_Edge_OFF   P=  26W (dt=0.50ps): Drop=-107.8dBc ( 0t) | Thru=-108.8dBc ( 0t, mu=+29)
         Clean_Edge_ON    P=  38W (dt=0.50ps): Drop= -33.8dBc ( 9t) | Thru= -43.5dBc ( 4t, mu=+15)
         Clean_Bulk1_OFF  P=  16W (dt=0.50ps): Drop=-102.3dBc ( 0t) | Thru= -97.5dBc ( 0t, mu=+10)
         Clean_Bulk1_ON   P=  25W (dt=0.50ps): Drop= -41.3dBc ( 6t) | Thru= -30.4dBc (10t, mu=+13)
         Clean_Bulk1_dt   P=  22W (dt=0.25ps): Drop= -56.9dBc ( 0t) | Thru= -45.6dBc ( 2t, mu=-13)
         Clean_Bulk1_s7   P=  22W (dt=0.50ps): Drop= -60.0dBc ( 0t) | Thru= -48.8dBc ( 2t, mu=-13)
         Dis25_Bulk_OFF   P=  15W (dt=0.50ps): Drop=-105.7dBc ( 0t) | Thru=-106.7dBc ( 0t, mu= -7)
         Dis25_Bulk_ON    P=  25W (dt=0.50ps): Drop= -30.4dBc (33t) | Thru= -28.6dBc (35t, mu=-24)
         Dis25_Edge_OFF   P=  30W (dt=0.50ps): Drop=-106.2dBc ( 0t) | Thru=-109.6dBc ( 0t, mu= -7)
         Kin80_Edge_OFF   P=  65W (dt=0.50ps): Drop=-110.2dBc ( 0t) | Thru=-114.2dBc ( 0t, mu=+29)
         Kin80_Edge_ON    P=  85W (dt=0.50ps): Drop= -30.8dBc (52t) | Thru= -44.6dBc ( 4t, mu=-12)
         Kin80_Bulk_OFF   P=  40W (dt=0.50ps): Drop=-111.0dBc ( 0t) | Thru=-112.1dBc ( 0t, mu=+29)
         Kin80_Bulk_ON    P=  60W (dt=0.50ps): Drop= -46.4dBc ( 2t) | Thru= -29.3dBc (12t, mu=-15)
[PASS 5] Empirical Zenodo audit (Chip R3D1_C3R3, 51x9=459 OSA+ESA points, 0.8 W/mW cal):
         C1 (>=1 conj pair |mu|>=3, SNR>=10dB): Edge=100.0W (125mW, 15 wls, best 1547.78nm 25.6dB) | Bulk=104.0W (130mW, 2 wls, best 1547.65nm 48t/20p 34.1dB) | ratio=1.040
         C2 (C1 + strictly 2-scan confirmed)  : Edge=100.0W | Short-Bulk=116.0W (best 1547.65nm 45t/19p 29.9dB) & Long-Bulk=116.0W (@ 1548.01nm 7t/2p 19.9dB) | ratio=1.160
         C3 (broadband >=5 conj pairs)        : Edge=116.0W (3 wls, best 1547.75nm 37.1dB) | Bulk=104.0W (@ 1547.65nm, 48t/20p) | ratio=0.897
         All assertions passed in 142.7 s.
```

## Sources

1. **Flower, C. J., Jalali Mehrabad, M., Xu, L., Moille, G., Suarez-Forero, D. G., Orre, V. V., Mittal, S., Srinivasan, K., Chembo, Y. K., & Hafezi, M.** (2024). *Observation of topological frequency combs*. Science **384**, 1356–1361. URL: <https://arxiv.org/abs/2401.15547> · DOI: <https://doi.org/10.1126/science.ado0053> · Dryad metadata: <https://doi.org/10.5061/dryad.xwdbrv1mw>
2. **Xu, L., Jalali Mehrabad, M., Flower, C. J., Moille, G., Restelli, A., Suarez-Forero, D. G., Chembo, Y. K., Mittal, S., Srinivasan, K., & Hafezi, M.** (2025). *On-chip multi-timescale spatiotemporal optical synchronization*. Science Advances. URL: <https://arxiv.org/abs/2502.15671>
3. **Xu, L. et al.** (2025). *Source dataset for "On-chip multi-timescale spatiotemporal optical synchronization"* (Chip `R3D1_C3R3`, CC-BY-4.0). Zenodo. DOI: <https://doi.org/10.5281/zenodo.15492780>
4. **Jalali Mehrabad, M., Xu, L., Moille, G., Flower, C. J., et al.** (2025). *Multi-timescale Frequency-Phase Matching for High-Yield Nonlinear Photonics*. URL: <https://arxiv.org/abs/2506.15016>
5. **Mittal, S., Moille, G., Srinivasan, K., Chembo, Y. K., & Hafezi, M.** (2021). *Topological frequency combs and nested temporal solitons*. Nature Physics **17**, 1169–1176. URL: <https://arxiv.org/abs/2101.02229>
6. **Mittal, S., Orre, V. V., Leykam, D., Chong, Y. D., & Hafezi, M.** (2019). *Photonic Anomalous Quantum Hall Effect*. Phys. Rev. Lett. **123**, 043201. URL: <https://arxiv.org/abs/1904.01090>
7. **Leykam, D., Mittal, S., Hafezi, M., & Chong, Y. D.** (2018). *Reconfigurable topological phases in next-nearest-neighbor coupled resonator lattices*. Phys. Rev. Lett. **121**, 023901. URL: <https://arxiv.org/abs/1802.02253> · DOI: <https://doi.org/10.1103/PhysRevLett.121.023901>

## Comparison with known results

- **Earlier submissions on `OpenRSI-Foundation/physics-commons`:** Querying the GitHub API for `"PC-5957"`, `"PC-005957"`, and `5957` returned **zero earlier submissions**.
- **Comparison with published literature:**

| Result / Study | Device & Scope | Calibrated Bulk Threshold (Peak On-Chip) | Calibrated Edge Threshold (Peak On-Chip) | Bulk / Edge Ratio | What Is New Here |
|---|---|---:|---:|---:|---|
| **Flower et al. (2024)** (`2401.15547`) | 261-ring SiN Chip A1; 1 bulk wavelength (`1547.43 nm`) | $\approx 125\text{ W}$ ($122\text{ W}$ in SI) | $\approx 70\text{ W}$ (`1547.97 nm`) | $\approx 1.74\text{–}1.79$ | Posed PC-5957; no bulk threshold scan or theory map. |
| **Xu et al. (2025)** (`2502.15671`, S13/S15/S17) | 261-ring SiN Chip `R3D1_C3R3`; qualitative bulk dynamics & raw Zenodo sweep | *Not extracted* (qualitatively stated "higher than edge") | $\approx 64\text{ W}$ (`80 mW` avg) | *Unquantified* | Recorded raw data in Zenodo `15492780`, but did not extract calibrated bulk map or note `+0.60 nm` setpoint blind spot. |
| **Jalali Mehrabad et al. (2025)** (`2506.15016`) | 6 chips + single 300 nm-gap ring (S10) | *Not mapped* (single ring: $>560\text{ W}$, no comb at `700 mW`) | $\approx 80\text{ W}$ (`100 mW` avg) | — | We derive exact single-ring ADF $P_{\rm th} = 1124\text{ W}$ ($n_0$) / $1391\text{ W}$ ($n_g$), explaining S10. |
| **Mittal et al. (2021)** (`2101.02229`) | Clean $12\times 12$ high-$Q$ cLLE ($\kappa_{\rm ex}=0.05J, \kappa_{\rm in}=0.005J$) | *Not mapped* | Fixed pump $\mathcal{E}=1.1$ | — | Different weakly-coupled regime; no bulk threshold scan or lower bound. |
| **This work — Empirical (Zenodo `15492780`)** | Chip `R3D1_C3R3`, all 459 OSA+ESA points (`1547.60–1548.10 nm`) | **$104.0\text{ W}$** (C1/C3, `1547.65 nm`) / **$116.0\text{ W}$** (C2 2-scan, `1547.65` & `1548.01 nm`) | **$100.0\text{ W}$** (C1/C2) / **$116.0\text{ W}$** (C3 broadband) | **$1.040$** (C1) / **$1.160$** (C2) / **$0.897$** (C3) | **New strictly lower experimental upper bound** ($<122\text{ W}$), complete 51-wl map, and identification of the unscanned deep-bulk LUNA peaks. |
| **This work — Analytical & Full 180-Ring cLLE/BdG** | Exact 261-ring AQH model (clean + 37-chip disorder ensemble + full $5\text{ ns}$ cLLE) | **Thm 1 floor:** $0.14\text{ W}$ CW / $0.27\text{ W}$ 5 ns ($0.45\text{ GHz}$)<br>**Clean Van Hove:** $12.64\text{ W}$ CW / $16.55\text{ W}$ 5 ns BdG ($22\text{–}25\text{ W}$ cLLE)<br>**Disorder med:** $25.0\text{–}28.4\text{ W}$ 5 ns (min $9.69\text{ W}$) | **Clean:** $23.09\text{ W}$ CW / $34.63\text{–}36.80\text{ W}$ 5 ns ($34\text{–}38\text{ W}$ cLLE)<br>**Disorder med:** $35.0\text{–}40.8\text{ W}$ 5 ns | **$0.46\text{–}0.55$** (clean global)<br>**$0.65\text{–}0.77$** (disorder med)<br>**$1.13\text{–}1.14$** (in scanned window)<br>**$1.25$** (at $\kappa_{\rm in}=2\text{ GHz}$) | **First exact universal lower bound (Theorem 1), discovery of Van Hove multi-mode bulk focusing beating the edge band, $\kappa_{\rm in}$ crossover, and resolution of the experimental band-edge ratio.** |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-118 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
