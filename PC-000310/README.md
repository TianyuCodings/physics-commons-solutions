# PC-310: Validity of massive spatial superpositions as mass and scale increase

# PC-000310: Calibrated Unitary-QM Test and Multi-Scale Direct Interferometric Collapse-Model Bounds from 172 kDa Nanoparticle Interferometry

## Result

Reanalyzing the complete raw 95-scan ($3{,}895$-point) sodium-nanocluster Talbot–Lau interference dataset of Pedalino et al. (*Nature* **649**, 866–870, 2026; Zenodo `10.5281/zenodo.17502163`; mean mass $171.28\text{ kDa}$, $N_a \approx 7{,}450$ $^{23}\text{Na}$ atoms, grating period $d = 133\text{ nm}$, path separation $s_1 \approx 109\text{ nm}$, total flight time $2T \approx 12.2\text{ ms}$) yields four main results addressing PC-000310:

1. **Forensic statistical audit and calibrated test of unitary QM vs. intrinsic collapse at the $172\text{ kDa}$ frontier**:
   - The raw detector counts exhibit white (lag-1 autocorrelation $\bar r_1 = -0.022 \pm 0.017$) super-Poissonian intra-scan overdispersion across all $3{,}610$ orthogonal degrees of freedom ($\hat\phi_{\rm Pois} = 3.4750$, $\hat\phi_{\rm Binom} = 4.0651$), significant inter-scan repeatability dispersion across repeated high-SNR scans ($\chi^2 = 39.71 / 26\text{ dof} \Rightarrow \hat\phi_{\rm inter} = 1.5272$; combined variance inflation $\hat\phi_{\rm tot} = 5.3069$), and coherent slow temporal phase drift across the 35 high-SNR ($\text{SNR} > 5$) scans (constant-phase $\chi^2 = 197.6 / 34\text{ dof}$, $p < 10^{-24}$; phase range $[-3.234, -1.741]\text{ rad}$, RMS $0.295\text{ rad} \approx 6.2\text{ nm}$). In addition, the photo-ionization cross-section formula printed in the Methods text, $\sigma_{\rm ion,266} = (0.537\,m[\text{kDa}] - 1.5)\times 10^{-20}\text{ m}^2$, overpredicts attenuation by $+51.9\%$ in transmission ($T_{\rm obs}/T_{\rm th} = 1.5185$), whereas the Zenodo analysis code uses geometric $m^{2/3}$ scaling that reproduces measured transmission to $2.7\%$ ($T_{\rm obs}/T_{\rm th} = 1.0271$).
   - Constructing a calibrated, zero-Rician-bias, phase-marginalized joint likelihood over all 95 visibility scans, all 95 transmission measurements, and published optical/kinematic priors (with combined dispersion $\hat\phi_{\rm tot} = 5.3069$) yields a Joint-MAP unitary-QM fit ($\lambda = 0$) at $\alpha_{266}/\text{atom} = -4.70\text{ \AA}^3$ ($0.4\sigma$ from published $-4.5 \pm 0.5\text{ \AA}^3$), $v = 160.9\text{ m/s}$, $\sigma_v = 9.21\text{ m/s}$, and environmental contrast reduction $R_{\rm env} = 0.7047$. A 500-trial parametric bootstrap at the fixed Joint-MAP parameters gives observed $\ln L = -203.66$ vs. unitary-QM expectation $-204.55 \pm 8.68$ ($z = -0.10\sigma$, $p = 0.542$; accounting for $\approx 6/2 = 3$ in-sample fitting optimism shifts $z$ only to $\approx +0.24\sigma$, $p \approx 0.4$), while rejecting classical moiré dynamics by $2\Delta\ln L = 1{,}540.5$ ($39.2\sigma$).
   - The inferred $R_{\rm env} = 0.7047$ is fully accounted for by Pedalino et al.'s Supplementary Information environmental budget: van der Waals background-gas collisions ($\Gamma_c = 18.22\text{ s}^{-1} \Rightarrow R_c = 0.7970$ at $158\text{ m/s}$) combined with sub-noise-floor grating vibrations ($R_V = 0.8823 \iff \Delta x_{\rm RMS} = 5.30\text{ nm}$ under Pedalino SI Eq. (8)'s effective single-phase convention $R_V = \exp(-8\pi^2\Delta x_{\rm RMS}^2/d^2)$, or $4.33\text{ nm}$ per grating for three independent equal-RMS gratings in $\Delta x_1 - 2\Delta x_2 + \Delta x_3$). Adding intrinsic CSL ($\lambda > 0$) on top of $R_{\rm env} \in (0, 1]$ produces no statistically significant improvement ($2\Delta\ln P = 0.19$ at $r_C = 10^{-7}\text{ m}$, $1.33$ at $r_C = 7.07\text{ nm}$; $p \ge 0.25$), contrasting sharply with naive interpretation of Pedalino et al.'s uncalibrated $R_{\rm env}=1$ MMM posterior ($\tau_e = (2.95 \pm 0.07)\times 10^{15}\text{ s}$). Model-independently, any intrinsic decoherence exponent is bounded by $\Gamma_{\rm int} < 0.3859$ ($95\%$ CL, $R_{\rm int} > 0.6798$, rate $\gamma_{\rm int} < 31.56\text{ s}^{-1}$).

2. **World-record calibrated multi-scale direct interferometric exclusion bounds (CSL, GRW, QMUPL, DP)**:
   - Evaluating the orientationally averaged 3D mass-density structure factor $S_{\rm rel}(k; m)$ via discrete 3D FFT autocorrelation of all $N^2$ atom pairs of a finite spherical bcc $^{23}\text{Na}$ crystallite ($a = 4.284\text{ \AA}$), $80\text{ K}$ Debye–Waller damping ($\sqrt{\langle u_x^2\rangle} = 0.1497\text{ \AA}$), finite $^{23}\text{Na}$ nuclear radius ($R_{\rm nuc} = 3.865\text{ fm}$), and separated coherent ($m^2$) / incoherent ($m^1$) mass scaling eliminates both the quadrature aliasing in `talbotlau.py` (line 192) and the continuum-sphere collapse below $a_{\rm bcc}$ (which loses factors of $1.20\times$ at $10^{-10}\text{ m}$, $8.96\times 10^5\times$ at $10^{-12}\text{ m}$, and $1.31\times 10^{14}\times$ at $10^{-15}\text{ m}$). The resulting CSL kernel agrees to $<0.68\%$ with an analytic Percus–Yevick amorphous hard-sphere cluster across $r_C \in [10^{-15}, 10^{-7}]\text{ m}$ and shifts by $\le 4.1\%$ under cryogenic $80\text{ K}$ bulk contraction ($\rho = 1{,}012\text{ kg/m}^3$).
   - Profiling all six nuisance parameters $(\alpha_{266}, \sigma_{\rm ion}, v_{\rm mean}, \sigma_v, w_y, R_{\rm env} \le 1)$ simultaneously (without subtracting uncalibrated environmental decoherence) establishes the strongest direct interferometric 95% CL upper bounds to date:
     - **CSL at canonical $r_C = 10^{-7}\text{ m}$**: $\lambda < 1.41 \times 10^{-8}\text{ s}^{-1}$ (full 6D profile; $1.24 \times 10^{-8}\text{ s}^{-1}$ at Joint-MAP optics) — a **$7.1\times$** improvement over the best published interferometric benchmark ($\lambda < 10^{-7}\text{ s}^{-1}$, Carlesso & Donadi 2025) and **$>70\times$** over Toroš & Bassi's KDTL bound ($\sim 10^{-6}\text{ s}^{-1}$), directly entering Adler's parameter range ($10^{-8\pm 2}\text{ s}^{-1}$) via spatial superposition interferometry.
     - **CSL at peak sensitivity ($r_C \approx 7.1\text{--}8.2\text{ nm}$)**: $\lambda < 1.57 \times 10^{-9}\text{ s}^{-1}$ at $r_C = 7.07\text{ nm}$ (full 6D profile; $1.30 \times 10^{-9}\text{ s}^{-1}$ at $r_C = 8.2\text{ nm}$ fixed-optics) — $34\%$ more conservative than naive uncalibrated MMM rescaling ($1.17\times 10^{-9}\text{ s}^{-1}$) and $\sim 8\text{--}11\times$ stronger than ultracold cantilevers and LISA Pathfinder at $r_C \sim 7\text{--}8\text{ nm}$.
     - **CSL at $r_C = 10^{-6}\text{ m}$**: $\lambda < 1.29 \times 10^{-6}\text{ s}^{-1}$ (6D profile; $1.14 \times 10^{-6}\text{ s}^{-1}$ fixed-optics), directly probing Adler's $r_C = 10^{-6}\text{ m}$ benchmark ($10^{-6\pm 2}\text{ s}^{-1}$).
     - **CSL sub-atomic discrete-nuclear plateau ($10^{-14}\text{ m} \lesssim r_C \lesssim 3\times 10^{-11}\text{ m}$)**: $\lambda < 9.09 \times 10^{-6}\text{ s}^{-1}$ at $r_C = 10^{-12}\text{ m}$ (6D profile; $7.93 \times 10^{-6}\text{ s}^{-1}$ fixed-optics), $\sim 110\times$ stronger than KDTL's small-$r_C$ plateau ($\sim 10^{-3}\text{ s}^{-1}$), transitioning to $\lambda < 6.23 \times 10^{-5}\text{ s}^{-1}$ at $r_C = 10^{-15}\text{ m}$.
     - **GRW (linear mass amplification)**: $\lambda_{\rm GRW} < 2.10 \times 10^{-3}\text{ s}^{-1}$ at $r_C = 10^{-7}\text{ m}$ and $< 1.82 \times 10^{-4}\text{ s}^{-1}$ for $r_C \le 10^{-10}\text{ m}$.
     - **QMUPL (linear amplification)**: $\eta < 4.80 \times 10^{10}\text{ s}^{-1}\text{m}^{-2}$ in Toroš & Bassi's (`1601.02931` Eq. (`cfunc-1`) & Fig. 14) convention $\Gamma_1^{\rm QMUPL} = \frac{1}{3}\eta\frac{m}{m_0}(2T)s_1^2$ ($20.8\times$ stronger than their KDTL bound $\sim 10^{12}\text{ s}^{-1}\text{m}^{-2}$; under the alternative factor-of-2 master-equation convention $\dot\rho = -\frac{\eta}{2}\frac{m}{m_0}[x,[x,\rho]]$ matching $\eta = \lambda_{\rm GRW}/(2 r_C^2)$, the equivalent bound is $9.61\times 10^{10}\text{ s}^{-1}\text{m}^{-2}$, preserving the $20.8\times$ improvement ratio); large-$r_C$ CSL quadratic diffusion parameter $\lambda / (2 r_C^2) < 5.67 \times 10^{5}\text{ s}^{-1}\text{m}^{-2}$.
     - **Diósi–Penrose (multi-scale 3D bcc + nuclear form factor)**: Proves the exact identity between the $k$-space DP integral and the $\mathrm{erf}$-averaged hypergeometric kernel to $<10^{-12}$ and shows $\Gamma_1^{\rm DP}(R_0) = 2.42 \times 10^{-11}$ at $R_0 = 10^{-15}\text{ m}$ ($1.56 \times 10^{-13}$ at $R_0 = 10^{-10}\text{ m}$, $1.07 \times 10^{-16}$ at $R_0 = 10^{-7}\text{ m}$), remaining $1.6\times 10^{10}\text{--}3.6\times 10^{15}\times$ below MUSCLE's sensitivity.

3. **Exact closed-form non-Markovian colored-CSL (cCSL) kernel and CMB-frame Doppler attenuation**:
   - Deriving the exact closed-form Talbot–Lau time-frequency kernel $J_{\rm cCSL}(W_C, W_D, A)$ for exponentially correlated noise $f(\tau) = (\Omega_C/2) e^{-\Omega_C |\tau|}$ (verified to $<10^{-10}$ against 2D quadrature and $1.29\times 10^{-16}$ in the Markovian Doppler limit) extends direct interferometric cCSL validity from Toroš & Bassi's first-order bound ($\Omega_C \gg 10^{13}\text{ Hz}$) to arbitrary $\Omega_C > 0$.
   - In the lab frame ($v = 160.9\text{ m/s} \perp \hat{\mathbf{x}}$), the white-noise bound at $r_C = 10^{-7}\text{ m}$ holds to within $1.2\%$ down to $\Omega_C = 10^{10}\text{ Hz}$ ($\Phi_{\rm lab} = 0.9875$) and obeys the analytic Doppler factor $\Phi_\perp(a) = \sqrt{\pi}\,a\,\mathrm{erfcx}(a)$ ($a = \Omega_C r_C / v_{\rm rel}$).
   - Because colored noise breaks Galilean boost invariance, Earth's motion relative to a CMB-frame cosmological collapse field ($u_{\rm CMB} \approx 370\text{ km/s}$) induces a previously overlooked $O(1)$ Doppler attenuation at $\Omega_C = 10^{12}\text{ Hz}, r_C = 10^{-7}\text{ m}$: $\Phi_{\rm CMB,\perp} = 0.3619$ ($\lambda < 3.89 \times 10^{-8}\text{ s}^{-1}$) and $\Phi_{\rm CMB,\parallel} = 0.0974$ ($\lambda < 1.44 \times 10^{-7}\text{ s}^{-1}$), predicting a $3.7\times$ sidereal diurnal visibility modulation if cCSL operates near this threshold. Even with CMB Doppler attenuation, MUSCLE outperforms XENONnT ($1\text{ keV}$ spontaneous X-rays, $\lambda < 8.54 \times 10^{-5}\text{ s}^{-1}$ at $\Omega_C = 10^{12}\text{ Hz}$) by **$2{,}200\times$** at $\Omega_C = 10^{12}\text{ Hz}$.

4. **Exact Faddeeva evaluation of boosted dissipative CSL (dCSL)**:
   - Evaluating the boosted dCSL Talbot–Lau kernel of Toroš & Bassi (`1601.02931` Eq. (66)) analytically via the Faddeeva function $w(z)$ confirms that standard CSL bounds unboosted effective-CoM dCSL to within $0.36\%$ across $T_{\rm CSL} \ge 10^{-8}\text{ K}$ ($k_T^{\rm CM} \le 3.5\times 10^{-3}$; uncovering a slight $0.9964$ dip at $k_T^{\rm CM} \approx 3.5\times 10^{-3}$ due to $r_C \to r_C(1+k_T^{\rm CM})$ competition), while a cosmological CMB boost $u_x = 370\text{ km/s}$ strengthens MUSCLE's dCSL bound by $10.3\times$ at $r_C = 10^{-7}\text{ m}, T_{\rm CSL} = 1\text{ K}$ ($\lambda < 1.37 \times 10^{-9}\text{ s}^{-1}$), by $1{,}043\times$ at $r_C = 10^{-6}\text{ m}, T_{\rm CSL} = 10^{-3}\text{ K}$ ($\lambda < 1.24 \times 10^{-9}\text{ s}^{-1}$), and by $1{,}047\times$ for $T_{\rm CSL} \le 10^{-6}\text{ K}$ ($\lambda < 1.23 \times 10^{-9}\text{ s}^{-1}$). Both headline CMB benchmarks satisfy $\chi_{\rm nuc} = (m/m_0) k_T^{\rm CM} \le 6.1\times 10^{-5} \ll 1$ in the microscopic many-nucleon dCSL model (`2508.18822` Sec. 5.2), whereas ultra-low-$T$ rows ($T_{\rm CSL} \le 10^{-6}\text{ K}$ at $10^{-7}\text{ m}$, where $\chi_{\rm nuc} \gtrsim 6$) apply specifically to Eq. (66)'s single-particle CoM model.

## Claim

improvement of the published record

## Which open part

PC-000310 asks an empirical and foundational question: once environmental interactions and instrumental errors are accounted for in massive matter-wave interferometry, does observed interference agree with unitary quantum dynamics as mass, separation, and coherence time increase, or is there an intrinsic breakdown of the superposition principle?

- **What this work resolves/improves**:
  1. It provides the first statistically calibrated hypothesis test of unitary quantum mechanics plus known environmental decoherence against intrinsic collapse on the current world-record $172\text{ kDa}$ nanoparticle matter-wave dataset (Pedalino et al., *Nature* 2026), resolving the apparent $>35\sigma$ tension with $\tau_e \to \infty$ inherent to their uncalibrated $R_{\rm env}=1$ MMM likelihood and establishing agreement with unitary QM at $z = -0.10\sigma$ ($p = 0.542$).
  2. It derives the first complete, 6D-systematics-profiled, 3D multi-scale direct interferometric exclusion curves across $r_C \in [10^{-15}, 10^{-2}]\text{ m}$ for CSL, cCSL, dCSL, GRW, QMUPL, and DP from the 2026 MUSCLE dataset, improving the published direct interferometric record by $7.1\times$ at $r_C = 10^{-7}\text{ m}$, $20.8\times$ for QMUPL $\eta$, $\sim 110\times$ at sub-atomic $r_C$, and $>3$ orders of magnitude in colored cutoff $\Omega_C$, while deriving the exact non-Markovian Talbot–Lau cCSL kernel and uncovering the CMB-frame Doppler attenuation and sidereal modulation.
- **What remains open**:
  Whether unitary quantum mechanics persists at arbitrarily larger masses, separations, and coherence times (in particular reaching the GRW benchmark $\lambda = 10^{-16}\text{ s}^{-1}$ at $r_C = 10^{-7}\text{ m}$, requiring an additional $\sim 10^8\times$ gain in $m^2 T$, or directly testing the Diósi–Penrose model at $R_0 \sim 10^{-10}\text{ m}$, requiring $\sim 2.5\times 10^{12}\times$ gain in $m^2 T$) is an empirical question about nature that can only be settled by future higher-mass, longer-baseline, or space-borne interferometry experiments.

## Derivation

### 1. Talbot–Lau Signal Model and Forensic Audit of the 95 MUSCLE Scans

In the symmetric three-grating UV ($\lambda_L = 266\text{ nm}$, $d = 133\text{ nm}$, $L_1 = L_2 = L = 0.98375\text{ m}$) optical Talbot–Lau interferometer of Pedalino et al. (2026, Methods Eqs. (1)–(9)), a cluster of mass $m$ and longitudinal velocity $v$ has Talbot time $T_T = d^2 m / (2\pi\hbar)$, flight time per arm $T = L/v$, Talbot ratio $\xi = T/T_T$, and first-order path separation at $G_2$ of $s_1(m,v) = d \xi = h L / (m v d) \approx 109\text{ nm}$. Each grating $j \in \{1,2,3\}$ with laser power $P_j$ and vertical waist $w_{y,j}$ imprints mean absorbed ionizing photon number $n_{0,j} = 16 d \sigma_{\rm ion}(m) P_j / [(2\pi)^{3/2}\hbar c w_{y,j} v]$ and optical dipole phase shift $\phi_{0,j} = 8\sqrt{2\pi}\,\alpha'_{266}(m) P_j / (\hbar c w_{y,j} v)$, where $\alpha'_{266} = \alpha_{266}/(4\pi\varepsilon_0)$. For unit reflectivity and photo-depletion efficiency ($\eta = P_D = 1$), the first two Fourier coefficients of the detected signal are:
$$S_0 = \left\langle B_0^{(1)}(0)\,B_0^{(2)}(0)\,B_0^{(3)}(0)\right\rangle_{m,v}, \qquad S_1 = \left\langle B_{-1}^{(1)}(0)\,B_{2}^{(2)}(\xi)\,B_{-1}^{(3)}(0)\,R_1(m,v)\right\rangle_{m,v},$$
where $B_0^{(j)}(0) = e^{-n_{0,j}/2} I_0(n_{0,j}/2)$, $B_{-1}^{(j)}(0) = -e^{-n_{0,j}/2} I_1(n_{0,j}/2)$, and at $G_2$ ($\zeta_{\rm coh} = \phi_{0,2}\sin(\pi\xi)$, $\zeta_{\rm abs} = [\sin^2(\pi\xi/2) - \frac{1}{2}] n_{0,2}$ for quantum evolution; $\zeta_{\rm coh}^{\rm cl} = \pi\xi\phi_{0,2}$, $\zeta_{\rm abs}^{\rm cl} = -n_{0,2}/2$ for classical trajectories):
$$B_2^{(2)}(\xi) = e^{-n_{0,2}/2}\,\frac{\zeta_{\rm coh} + \zeta_{\rm abs}}{\zeta_{\rm coh} - \zeta_{\rm abs}} \begin{cases} J_2\!\left(\sqrt{\zeta_{\rm coh}^2 - \zeta_{\rm abs}^2}\right), & \zeta_{\rm coh}^2 \ge \zeta_{\rm abs}^2, \\ -I_2\!\left(\sqrt{\zeta_{\rm abs}^2 - \zeta_{\rm coh}^2}\right), & \zeta_{\rm coh}^2 < \zeta_{\rm abs}^2. \end{cases}$$
The sinusoidal fringe visibility is $V = 2|S_1|/S_0$ (verified $S_1 > 0$ across all 95 scans, $P_2 \in [0, 70.3]\text{ mW}$).

In scan $k \in \{1,\dots,95\}$, counts $c_{k,j}$ ($j = 1,\dots,41$) are recorded at measured piezo positions $x_{k,j}$ (spanning $\sim 600\text{ nm} \approx 4.5\,d$). Fitting the unconstrained linear model $\mathbf{c}_k = \mathbf{X}_k \boldsymbol{\beta}_k + \boldsymbol{\epsilon}_k$ with design matrix $\mathbf{X}_k = [\mathbf{1}, \cos(2\pi\mathbf{x}_k/d), \sin(2\pi\mathbf{x}_k/d)] \in \mathbb{R}^{41\times 3}$, Gram matrix $\mathbf{G}_k = \mathbf{X}_k^T\mathbf{X}_k$, and residual sum of squares $\mathrm{RSS}_{0,k} = \|\mathbf{c}_k - \mathbf{X}_k\hat{\boldsymbol{\beta}}_k\|^2$ ($\nu = 38$ dof per scan, $3{,}610$ orthogonal dof total) reveals:
1. **White intra-scan overdispersion**: Pooled Poisson dispersion $\hat\phi_{\rm Pois} = \sum_k \mathrm{RSS}_{0,k} / \sum_k 38\,\bar c_k = 3.4750$ and binomial dispersion $\hat\phi_{\rm Binom} = 4.0651$, with mean lag-1 residual autocorrelation $\bar r_1 = -0.0215 \pm 0.0168$. Thus counts are uncorrelated point-to-point but carry $\sim 4\times$ excess variance over the raw binomial likelihood used in `Macroscopicity_April2025.py`.
2. **Coherent slow phase drift**: Across the 35 scans with fringe amplitude $\mathrm{SNR} > 5$, unwrapped phases $\hat\phi_k = \mathrm{atan2}(-\hat\beta_{k,2}, \hat\beta_{k,1})$ span $[-3.234, -1.741]\text{ rad}$ (RMS $0.295\text{ rad} \leftrightarrow 6.2\text{ nm}$), rejecting a constant global phase with $\chi^2 = 197.6 / 34\text{ dof}$ ($p < 10^{-24}$), while consecutive high-SNR scans agree with median $|z| = 0.86$.
3. **Inter-scan repeatability scatter**: Grouping repeated high-SNR scans at identical $P_2 \in [7, 30]\text{ mW}$ (within $\pm 0.5\text{ mW}$) yields between-scan visibility scatter $\chi^2 = 39.71 / 26\text{ dof} \Rightarrow \hat\phi_{\rm inter} = 1.5272$ (quantitatively matching Pedalino et al.'s Methods observation of $\chi_{\rm red}^2 > 1.5$ overdispersed power bins). Combining intra- and inter-scan variance gives $\sigma_{k,{\rm tot}}^2 = \hat\phi_{\rm tot} \bar c_k$ with $\hat\phi_{\rm tot} = \hat\phi_{\rm Pois}\hat\phi_{\rm inter} = 5.3069$.
4. **Cross-section audit**: Evaluating predicted mean transmission $S_{0,k}$ against measured $T_{{\rm obs},k} = \hat\beta_{k,0}/C_{0,k}$ gives mean ratio $T_{\rm obs}/T_{\rm th} = 1.0271$ for the Zenodo code formula $\sigma_{\rm ion}(m) = (0.5837\,m_{\rm kDa}^{2/3} - 1.5)\times 4.24\times 10^{-20}\text{ m}^2$, versus $1.5185$ ($+51.9\%$ mismatch) for the linear formula $(0.537\,m_{\rm kDa} - 1.5)\times 10^{-20}\text{ m}^2$ printed in Methods.

### 2. Zero-Rician-Bias Phase-Marginalized Joint Likelihood

To eliminate both fixed-phase bias ($\phi = -2.48$) and Rician positive visibility bias (from fitting $|\hat A|/A_0$ on low-SNR scans), we profile the per-scan mean baseline $A_{0,k}$ analytically and marginalize each scan's fringe phase $\phi_k \sim \mathrm{Uniform}[-\pi, \pi)$ using spectrally convergent 64-point periodic trapezoidal quadrature on the full non-orthogonal Gram matrix $\mathbf{G}_k$. For predicted visibility $V_k$ and phase vector $\mathbf{v}_k(\phi) = [1, V_k\cos\phi, -V_k\sin\phi]^T$:
$$\min_{A_{0,k}} \|\mathbf{c}_k - A_{0,k}\mathbf{X}_k\mathbf{v}_k(\phi)\|^2 = \|\mathbf{c}_k\|^2 - \frac{(\mathbf{X}_k^T\mathbf{c}_k \cdot \mathbf{v}_k(\phi))^2}{\mathbf{v}_k(\phi)^T\mathbf{G}_k\mathbf{v}_k(\phi)} \equiv \mathrm{RSS}_k(V_k, \phi),$$
giving the phase-marginalized visibility log-likelihood (relative to the unconstrained saturated fit $\mathrm{RSS}_{0,k}$, free of fixed-phase and Rician bias):
$$\ln\mathcal{L}_{\rm vis}(\mathbf{V}) = \sum_{k=1}^{95} \ln \left[\frac{1}{2\pi}\int_{-\pi}^{\pi} d\phi\, \exp\!\left(-\frac{\mathrm{RSS}_k(V_k,\phi) - \mathrm{RSS}_{0,k}}{2\sigma_{k,{\rm tot}}^2}\right)\right].$$
To incorporate the independent transmission constraint on $\sigma_{\rm ion}/w_y$, we add $\ln\mathcal{L}_{\rm trans}(\mathbf{S}_0) = -\frac{1}{2}\left(\frac{\bar r - 1}{0.03}\right)^2 - \frac{1}{2}\sum_{k=1}^{95}\left(\frac{r_k - \bar r}{0.04}\right)^2$ where $r_k = T_{{\rm obs},k}/S_{0,k}$ (empirical scan-to-scan scatter $3.9\%$, plus $3\%$ global $C_0$ normalization uncertainty), together with Gaussian priors anchored to Pedalino et al.'s published uncertainties: $\alpha'_{266}/\text{atom} \sim \mathcal{N}(-4.5, 0.5^2)\text{ \AA}^3$, $v_{\rm mean} \sim \mathcal{N}(159, 3^2)\text{ m/s}$, $\sigma_v \sim \mathcal{N}(9.5, 1.5^2)\text{ m/s}$, vertical waist scale $w_y/w_{y,{\rm nom}} \sim \mathcal{N}(1, 0.088^2)$ ($\pm 50\ \mu\text{m}$), and $\sigma_{\rm sc} \sim \mathcal{N}(1, 0.10^2)$.

Maximizing the joint log-posterior $\ln P(\lambda, \boldsymbol{\theta}_{\rm nuis})$ over the 6D nuisance vector $\boldsymbol{\theta}_{\rm nuis} = (\alpha'_{266}, \sigma_{\rm sc}, v_{\rm mean}, \sigma_v, w_y/w_{y,{\rm nom}}, R_{\rm env} \in (0,1])$—which reduces algebraically without approximation to a well-conditioned 4D optimization over $(\alpha'_{266}/w_y, \sigma_{\rm sc}/w_y, v_{\rm mean}, \sigma_v)$ because $w_y$ enters only the Gaussian prior (solved in closed form) and $R_{\rm env}$ is profiled in 1D—gives at $\lambda = 0$: $\alpha'_{266} = -4.699\text{ \AA}^3$, $\sigma_{\rm sc} = 0.9789$, $v_{\rm mean} = 160.88\text{ m/s}$, $\sigma_v = 9.21\text{ m/s}$, $w_y/w_{y,{\rm nom}} = 0.9869$, $R_{\rm env} = 0.7047$, with $\ln\mathcal{L}_{\rm vis} = -203.66$ (vs. $-973.92$ for classical trajectories, $2\Delta\ln\mathcal{L} = 1{,}540.5 \implies 39.2\sigma$). A 500-trial parametric bootstrap sampling synthetic 95-scan datasets at the fixed Joint-MAP unitary-QM parameters gives $\ln\mathcal{L}_{\rm MC} = -204.55 \pm 8.68$, placing the observed dataset at $z = -0.10\sigma$ ($p = 0.542$; re-fitting the 6 nuisance parameters per trial would add $\approx 6/2 = 3$ in-sample optimism, shifting $z$ only to $\approx +0.24\sigma$, $p \approx 0.4$). Conservative 95% CL one-sided upper limits on any intrinsic collapse parameter $\lambda$ are computed via the profile likelihood-ratio criterion $2[\max_{\boldsymbol{\theta}_{\rm nuis}} \ln P(0, \boldsymbol{\theta}_{\rm nuis}) - \max_{\boldsymbol{\theta}_{\rm nuis}} \ln P(\lambda, \boldsymbol{\theta}_{\rm nuis})] = 2.7055$ relative to $\lambda = 0$ with $R_{\rm env} \le 1$ (strictly conservative compared to measuring relative to the slight unrestricted $\hat\lambda > 0$ kink at $R_{\rm env} \to 1$, and using no uncalibrated environmental subtraction).

### 3. Multi-Scale 3D Structure Factor of Cryogenic $^{23}\text{Na}$ Nanoclusters

Starting from the many-body mass-proportional CSL master equation (Toroš & Bassi 2017, Eq. (86); Carlesso & Donadi 2025, Eq. (43)) traced over internal coordinates of a randomly oriented rigid body of mass $m$ with orientationally averaged mass-density structure factor $S_{\rm rel}(k) \equiv \langle |\tilde\rho_{\rm rel}(\mathbf{k})|^2 \rangle_{\Omega_{\mathbf{k}}}$ ($S_{\rm rel}(0) = m^2$), the symmetric Talbot–Lau path separation grows linearly from $0$ to $s_\ell$ on $[0, T]$ and returns linearly to $0$ on $[T, 2T]$. Performing the time and polar-angle integrals analytically gives:
$$\frac{1}{T}\int_0^T dt \left[1 - \cos\!\left(k_x s_\ell \frac{t}{T}\right)\right] = 1 - \frac{\sin(k_x s_\ell)}{k_x s_\ell}, \qquad \frac{1}{2}\int_{-1}^{1} du \left[1 - \frac{\sin(k s_\ell u)}{k s_\ell u}\right] = 1 - \frac{\mathrm{Si}(k s_\ell)}{k s_\ell} \equiv f(k s_\ell),$$
yielding the general multi-scale Talbot–Lau Fourier reduction factor $R_\ell = \exp(-\Gamma_\ell^{\rm CSL})$ with
$$\Gamma_\ell^{\rm CSL}(m, v; \lambda, r_C) = \frac{8 T \lambda r_C^3}{\sqrt{\pi}\,m_0^2} \int_0^\infty dk\,k^2\, S_{\rm rel}(k; m)\, e^{-k^2 r_C^2}\, f(k s_\ell).$$
This reproduces the exact point-particle formula $\Gamma_\ell^{\rm pt} = 2T\lambda(m/m_0)^2 [1 - \frac{\sqrt{\pi}}{2}\frac{\mathrm{erf}(s_\ell/(2r_C))}{s_\ell/(2r_C)}]$ for $S_{\rm rel}(k) = m^2$ and Pedalino et al. Methods Eq. (10) for a homogeneous sphere $S_{\rm rel}(k) = m^2 [3 j_1(k R_{\rm cl})/(k R_{\rm cl})]^2$ with $\lambda(m/m_0)^2 = \tau_e^{-1}(m/m_e)^2$ and $r_C = \hbar/(\sqrt{2}\sigma_q)$.

For a real cryogenic $^{23}\text{Na}$ nanoparticle ($100\%$ isotopic abundance, $m_{\rm Na} = 22.98977\text{ u}$, $A = 23$, $N_a(m) = m/m_{\rm Na} \approx 7{,}450$) with finite nuclear radius $R_{\rm nuc} = \sqrt{5/3}\,r_{\rm rms} = 3.865\text{ fm}$ ($r_{\rm rms} = 2.994\text{ fm}$), nuclear form factor $F_{\rm nuc}(k) = 3 j_1(k R_{\rm nuc})/(k R_{\rm nuc})$, and $80\text{ K}$ Debye–Waller atomic vibrations ($\Theta_D = 158\text{ K} \Rightarrow \sqrt{\langle u_x^2\rangle} = 0.1497\text{ \AA}$, $e^{-2W(k)} = e^{-k^2 \langle u_x^2\rangle}$), the three-tier orientationally averaged structure factor separates cleanly into coherent ($m^2$) and incoherent ($m^1$) terms:
$$\frac{S_{\rm rel}(k; m)}{m_0^2} = \left(\frac{m}{m_0}\right)^2 \frac{N_a - 1}{N_a} |F_{\rm nuc}(k)|^2 e^{-k^2 \langle u_x^2\rangle}\, g_{\rm coh}(k) + \left(\frac{m}{m_0}\right)\left[1 - |F_{\rm nuc}(k)|^2 + \frac{m_{\rm Na}}{m_0}|F_{\rm nuc}(k)|^2\right],$$
where $g_{\rm coh}(k) = [S_{\rm lat}(k) - 1]/(N_{\rm bcc} - 1)$ is computed with zero sampling error from the exact integer squared-distance histogram $n(m_{\rm int})$ of all $N_{\rm bcc}^2 = 7{,}583^2 = 57{,}501{,}889$ atom pairs of a spherical bcc lattice ($a_{\rm bcc} = (2 m_{\rm Na}/\rho)^{1/3} = 4.2842\text{ \AA}$) obtained via 3D FFT autocorrelation, giving $S_{\rm lat}(k) = \sum_{m_{\rm int}} \frac{n(m_{\rm int})}{N_{\rm bcc}}\,\mathrm{sinc}(k r_{m_{\rm int}}/\pi)$. Comparing against an analytic Percus–Yevick amorphous hard-sphere cluster ($\eta = 0.48$, $\sigma_{\rm HS} = 3.303\text{ \AA}$, $S_{\rm lat}^{\rm PY}(k) = (N - S_{\rm PY}(0))F_{\rm sph}^2(k) + S_{\rm PY}(k)$) confirms packing invariance to $<0.68\%$ across the entire range $r_C \in [10^{-15}, 10^{-7}]\text{ m}$. By contrast, the continuum sphere drops as $(r_C/R_{\rm cl})^3 \to 0$ below $a_{\rm bcc}$, and the uniform 200-point grid in `talbotlau.py` line 192 aliases `j_1(z*rho)^2` to produce a $>10^{18}\times$ error at $r_C = 10^{-15}\text{ m}$.

For the Diósi–Penrose (DP) model (Carlesso & Donadi Eq. (47); Toroš & Bassi Eq. (57)), replacing the CSL Gaussian noise kernel $\frac{\lambda r_C^3}{\sqrt{\pi} m_0^2} e^{-k^2 r_C^2}$ by the regularized Newtonian kernel $\frac{G}{2\pi^2\hbar k^2} e^{-k^2 R_0^2}$ yields the multi-scale DP decoherence exponent:
$$\Gamma_\ell^{\rm DP}(R_0) = \frac{4 T G}{\pi \hbar} \int_0^\infty dk\, S_{\rm rel}(k; m)\, e^{-k^2 R_0^2}\, f(k s_\ell),$$
whose point-particle limit $S_{\rm rel} = m^2$ satisfies the exact hypergeometric identity $\frac{2}{\sqrt{\pi}}\int_0^\infty du\, e^{-u^2} f(\alpha u) = \int_0^1 dy\,[1 - \frac{\sqrt{\pi}}{\alpha y}\mathrm{erf}(\frac{\alpha y}{2})] = 1 - {}_2F_2(\frac{1}{2},\frac{1}{2};\frac{3}{2},\frac{3}{2};-\frac{\alpha^2}{4})$ (verified numerically to $<10^{-12}$). For the linear-amplification QMUPL model, we adopt Toroš & Bassi's (`1601.02931`, Eq. (`cfunc-1`) and Fig. 14) interferometric decoherence convention $\Gamma_1^{\rm QMUPL} = \frac{1}{3}\eta\frac{m}{m_0}(2T)s_1^2$, giving an apples-to-apples direct bound $\eta < 4.802\times 10^{10}\text{ s}^{-1}\text{m}^{-2}$ ($20.8\times$ tighter than KDTL $\sim 10^{12}\text{ s}^{-1}\text{m}^{-2}$); under the alternative factor-of-2 master-equation convention $\dot\rho = -\frac{\eta}{2}\frac{m}{m_0}[x,[x,\rho]]$ (for which $\eta = \lambda_{\rm GRW}/(2r_C^2)$), $\Gamma_1^{\rm QMUPL}$ is halved and the equivalent bound is $9.605\times 10^{10}\text{ s}^{-1}\text{m}^{-2}$, leaving the $20.8\times$ improvement ratio invariant.

### 4. Exact Closed-Form Non-Markovian Colored CSL (cCSL) Kernel and CMB-Frame Doppler Attenuation

Under colored Gaussian collapse noise $\mathbb{E}[w(\mathbf{x}, t) w(\mathbf{y}, s)] = G(\mathbf{x}-\mathbf{y})\,f(t-s)$ with exponential correlation $f(\tau) = \frac{\Omega_C}{2} e^{-\Omega_C |\tau|}$ and power spectrum $\tilde f(\omega) = \frac{\Omega_C^2}{\Omega_C^2 + \omega^2}$, the leading-order (and exact eikonal/Gaussian-noise Feynman–Vernon) decoherence exponent along interfering trajectories separated by $\Delta x(t) = s_\ell\,\mathrm{tri}(t/T)$ ($\mathrm{tri}(u) = u$ on $[0,1]$, $2-u$ on $[1,2]$) moving at velocity $\mathbf{v}$ relative to the noise rest frame is:
$$\Gamma_\ell^{\rm cCSL}(\Omega_C, \mathbf{v}) = \frac{\lambda r_C^3 T}{\pi^{3/2} m_0^2} \int d^3\mathbf{k}\, S_{\rm rel}(k)\, e^{-k^2 r_C^2}\, J_{\rm cCSL}\!\left(\Omega_C T,\, (\mathbf{k}\cdot\mathbf{v})T,\, \frac{k_x s_\ell}{2}\right),$$
where the dimensionless non-Markovian time-frequency kernel is:
$$J_{\rm cCSL}(W_C, W_D, A) = \int_0^2 du \int_0^2 dv\, \frac{W_C}{2} e^{-W_C |u-v|}\cos[W_D(u-v)] \cdot 2\sin(A\,\mathrm{tri}(u))\sin(A\,\mathrm{tri}(v)).$$
Writing $z = W_C - i W_D$ ($\mathrm{Re}\,z > 0$) and exploiting the exact symmetry of the triangle across $[0,1]^2$, $[1,2]^2$, and $[0,1]\times[1,2]$ evaluates the double integral in **exact closed form** (with zero overflow for any $W_C > 0$):
$$J_{\rm cCSL}(W_C, W_D, A) = 2 W_C\,\mathrm{Re}\!\left[2 I_1(z, A) + G_+(z, A)^2\right], \qquad D = z^2 + A^2,$$
$$G_+(z, A) = \frac{z\sin A - A\cos A + A e^{-z}}{D}, \qquad G_-(z, A) = \frac{A - e^{-z}(z\sin A + A\cos A)}{D},$$
$$I_1(z, A) = \frac{1}{D}\left[z\left(\frac{1}{2} - \frac{\sin 2A}{4A}\right) - \frac{1 - \cos 2A}{4} + A\,G_-(z, A)\right].$$
In the frequency representation, this equals $\frac{1}{\pi}\int_{-\infty}^\infty dW\,\frac{W_C^2}{W_C^2+(W-W_D)^2}\left[\frac{2A(\cos W - \cos A)}{A^2 - W^2}\right]^2 \ge 0$. Notice that Toroš & Bassi (2017, Eqs. (68)–(80)) expanded the free propagator only to first order in $\tau_C = \Omega_C^{-1}$, where the purely imaginary phase shift cancels between the two arms (yielding apparent boost invariance and restricting validity to $\Omega_C \gg 10^{13}\text{ Hz}$). Retaining the exact all-orders $\mathbf{k}\cdot\mathbf{v}$ phase reveals that in the Markovian/Doppler regime $W_C = \Omega_C T \gg 1$ ($\Omega_C \gtrsim 10^4\text{ Hz}$), $J_{\rm cCSL} \to \frac{\Omega_C^2}{\Omega_C^2 + (\mathbf{k}\cdot\mathbf{v})^2}\cdot 2[1 - \frac{\sin(2A)}{2A}]$. For $r_C \gg R_{\rm cl}$ and $\mathbf{v} \perp \hat{\mathbf{x}}$, the 3D integral factorizes exactly, giving the closed-form Doppler attenuation ratio:
$$\Phi_\perp(\Omega_C, r_C, v_{\rm rel}) \equiv \frac{\Gamma_1^{\rm cCSL}}{\Gamma_1^{\rm CSL}} = \sqrt{\pi}\,a\,\mathrm{erfcx}(a), \qquad a \equiv \frac{\Omega_C r_C}{v_{\rm rel}}.$$
As $a \to 0$, $\Phi_\perp \sim \sqrt{\pi}\,a$ decays only **linearly** in $\Omega_C$ (because the equatorial sheet $\mathbf{k}\cdot\mathbf{v} \approx 0$ stays resonant with $\tilde f(0) = 1$), whereas when $\mathbf{v} \parallel \hat{\mathbf{x}}$, modes contributing to $\Delta x$ along $\hat{\mathbf{x}}$ have $k_x \neq 0$, producing steeper attenuation ($\Phi_{\rm CMB,\parallel} = 0.0974$ vs. $\Phi_{\rm CMB,\perp} = 0.3619$ at $\Omega_C = 10^{12}\text{ Hz}, r_C = 10^{-7}\text{ m}, u_{\rm CMB} = 370\text{ km/s}$).

### 5. Exact Faddeeva Formulation of Boosted Dissipative CSL (dCSL)

For boosted dissipative CSL (Smirne & Bassi 2015; Toroš & Bassi 2017, Eq. (66)) with dissipation parameter $k_T = \hbar^2 / (8 m r_C^2 k_B T_{\rm CSL}) \ll 1$ and transverse boost velocity $u_x$ relative to the collapse bath, the symmetric Talbot–Lau reduction exponent ratio $\Gamma_1^{\rm dCSL}/\Gamma_1^{\rm CSL}$ involves the oscillatory integral $\int_0^U e^{-t^2}\cos(2 b t)\,dt$ with $U = s_1 / [2 r_C (1+k_T)]$ and $b = \hbar u_x / (4 r_C k_B T_{\rm CSL})$. Using the exact Faddeeva identity ($w(z) = e^{-z^2}\mathrm{erfc}(-iz)$):
$$\frac{1}{U}\int_0^U e^{-t^2}\cos(2 b t)\,dt = \frac{\sqrt{\pi}}{2 U}\left[e^{-b^2} - \mathrm{Re}\!\left(e^{-U^2 + 2 i b U}\,w(b + i U)\right)\right]$$
evaluates the boosted dCSL ratio to machine precision without numerical quadrature instability even for $b \gg 10^4$, yielding:
$$\frac{\Gamma_1^{\rm dCSL}}{\Gamma_1^{\rm CSL}} = \frac{1 - \exp\!\left[-\left(\frac{\hbar s_1}{8 r_C T k_B T_{\rm CSL}}\right)^2\right] \frac{\sqrt{\pi}}{2 U}\left[e^{-b^2} - \mathrm{Re}\!\left(e^{-U^2 + 2 i b U}\,w(b + i U)\right)\right]}{1 - \frac{\sqrt{\pi}}{2 U_0}\mathrm{erf}(U_0)}, \qquad U_0 = \frac{s_1}{2 r_C}.$$
For $u_x = 0$, competition between $O(k_T)$ broadening $U = U_0/(1+k_T)$ and the $O(k_T^2)$ Gaussian suppression produces a slight $0.36\%$ dip to $0.9964$ at $r_C = 10^{-7}\text{ m}, T_{\rm CSL} = 10^{-8}\text{ K}$ ($k_T = 3.54\times 10^{-3}$) before rising to $1.226$ at $10^{-9}\text{ K}$; for a cosmological CMB boost $u_x = 370\text{ km/s}$, oscillatory cancellation drives the ratio to $10.31$ at $T_{\rm CSL} = 1\text{ K}$ ($11.38$ for $T_{\rm CSL} \le 10^{-3}\text{ K}$) at $r_C = 10^{-7}\text{ m}$, and to $1{,}043$ at $r_C = 10^{-6}\text{ m}, T_{\rm CSL} = 10^{-3}\text{ K}$ ($1{,}047$ for $T_{\rm CSL} \le 10^{-6}\text{ K}$). We note the scope distinction between Toroš & Bassi's (`1601.02931` Eq. (66)) effective single-particle CoM dissipation parameter $k_T^{\rm CM} = \hbar^2/(8 m r_C^2 k_B T_{\rm CSL})$ and the microscopic many-nucleon dCSL broadening parameter $\chi_{\rm nuc} = (m/m_0) k_T^{\rm CM} \approx 1.71\times 10^5 k_T^{\rm CM}$ (Carlesso & Donadi `2508.18822`, Sec. 5.2; note that $m$ cancels out of both $b$ and the Gaussian exponent): both headline CMB benchmarks ($10^{-7}\text{ m}, 1\text{ K}$ with $\chi_{\rm nuc} = 6.06\times 10^{-6}$, and $10^{-6}\text{ m}, 10^{-3}\text{ K}$ with $\chi_{\rm nuc} = 6.06\times 10^{-5}$) lie safely in the $\chi_{\rm nuc} \ll 1$ regime where both formulations agree, whereas ultra-low-$T$ entries with $\chi_{\rm nuc} \gtrsim 1$ (such as $T_{\rm CSL} \le 10^{-6}\text{ K}$ at $r_C = 10^{-7}\text{ m}$, including the $0.9964$ dip at $10^{-8}\text{ K}$) apply strictly to Eq. (66)'s effective CoM model.

## Verification

All calculations, statistical audits, parametric bootstraps, 3D FFT bcc/Percus–Yevick structure-factor checks, 18-point multi-scale exclusion tables, 6D joint profile-likelihood inversions, DP hypergeometric identities, closed-form cCSL 2D-quadrature/Doppler tests, and Faddeeva dCSL ratios are reproduced deterministically by `/workspace/submission/PC-000310/verify.py`. The script embeds a SHA-256-verified lossless copy of all 95 raw interference scans ($3{,}895$ data points) and the 60-point QMS mass spectrum from Zenodo `10.5281/zenodo.17502163`, uses only Python 3 stdlib, `numpy`, and `scipy` with zero network access, runs cleanly in `5.32 s` with zero warnings, and exits with code `0`.

Verbatim output of `python3 /workspace/submission/PC-000310/verify.py`:

```text
====================================================================================
PC-000310 VERIFICATION: 2026 MUSCLE 172 kDa Na-CLUSTER INTERFEROMETRY REANALYSIS
====================================================================================

[1] DATA INTEGRITY & PUBLISHED BASELINE REPRODUCTION (Zenodo 10.5281/zenodo.17502163)
    SHA-256 verified: e59211e9ffa9f152d1d43d04... (95 scans x 41 pts = 3895 pts)
    QMS mass window: [144.71, 194.94] kDa, mean = 171.284 kDa (N_a = 7450.4 Na atoms)
    Reproduced Pedalino et al. (2026) MMM: mean=2.9519e+15 s, std=7.4264e+13 s, tau_5%=2.8421e+15 s, mu=15.4536, KL=1.2677e-03

[2] FORENSIC AUDIT OF RAW SCANS (3610 orthogonal intra-scan dof + 26 repeatability dof)
    Intra-scan dispersion: phi_Pois = 3.4750, phi_Binom = 4.0651
    Lag-1 residual autocorr: mean = -0.0215 +- 0.0168 (white noise confirmed)
    Phase drift (N=35 high-SNR scans): chi2 = 197.6/34 dof (p < 1e-24), range=[-3.234, -1.741] rad, RMS=0.295 rad (6.2 nm), consec med|z|=0.86
    Inter-scan repeatability: chi2 = 39.71/26 dof -> phi_inter = 1.5272, combined phi_tot = 5.3069
    Cross-section check: T_obs/T_th = 1.0271 (Zenodo m^(2/3)) vs 1.5185 (printed linear Methods typo, +51.9% off)

[3] CALIBRATED UNITARY-QM vs CLASSICAL vs INTRINSIC COLLAPSE TEST (PC-310 CORE QUESTION)
    Null (V=0) logL = -1169.15 | Classical (opt R=0.2969) logL = -973.92
    Unitary QM default (R=0.6995) logL = -223.19 | Joint-MAP (R=0.7047) logL = -203.66
    Quantum vs Classical: 2*dlogL = 1540.5 (39.2 sigma rejection of classical model)
    Joint-MAP optics: alpha=-4.699 A^3, sigma_sc=0.9789, v=160.88 m/s, sv=9.21 m/s, wy_sc=0.9869, R_env=0.7047
    Parametric bootstrap GoF (500 trials): obs=-203.66, MC=-204.55+-8.68, z=-0.10 sigma, p=0.542
    SI env budget: Gamma_c=18.22 s^-1 -> R_c(158m/s)=0.7970; with R_c(m,v), best R_V=0.8823 (dx_rms=5.30 nm), logL=-203.56
    Model-independent 95% CL intrinsic decoherence limit: Gamma_int < 0.3859 (R_int > 0.6798, rate < 31.56 s^-1)

[4] EXACT 3D MULTI-SCALE STRUCTURE FACTOR & PACKING INVARIANCE (N_bcc=7583, a=4.2842 A, sqrt<u_x^2>=0.1497 A)
    r_C [m]   | I_bcc(971) | I_PY_amorph (diff) | I_bcc(1012) (diff) | I_sph_cont | talbotlau_alias
     1.00e-15 | 1.9590e-05 | 1.9590e-05 (-0.00%) | 1.9590e-05 (+0.00%) |  1.450e-19 |  1.675e-24
     1.00e-12 | 1.3422e-04 | 1.3419e-04 (-0.02%) | 1.3422e-04 (-0.00%) |  1.450e-10 |  9.360e-13
     1.00e-10 | 1.7086e-04 | 1.7202e-04 (+0.68%) | 1.7497e-04 (+2.41%) |  1.390e-04 |  1.392e-04
     2.00e-10 | 1.0690e-03 | 1.0697e-03 (+0.06%) | 1.1130e-03 (+4.11%) |  1.064e-03 |  1.064e-03
     1.00e-09 | 8.7365e-02 | 8.7365e-02 (-0.00%) | 9.0343e-02 (+3.41%) |  8.736e-02 |  8.736e-02
     7.07e-09 | 7.9468e-01 | 7.9468e-01 (-0.00%) | 7.9692e-01 (+0.28%) |  7.947e-01 |  7.947e-01
     1.00e-07 | 8.7830e-02 | 8.7830e-02 (-0.00%) | 8.7832e-02 (+0.00%) |  8.783e-02 |  8.783e-02

[5A] FULL 18-POINT 95% CL DIRECT INTERFEROMETRIC EXCLUSION CURVES (Joint-MAP optics, phi_tot=5.307, R_env<=1)
    r_C [m]   | CSL_bcc [s^-1]  | CSL_sph [s^-1]  | GRW [s^-1]      | ratio(sph/bcc)
     1.00e-15 |       5.435e-05 |       7.103e+09 |       1.824e-04 |    1.307e+14
     3.00e-15 |       1.212e-05 |       2.631e+08 |       1.824e-04 |    2.170e+13
     1.00e-14 |       8.276e-06 |       7.103e+06 |       1.824e-04 |    8.583e+11
     1.00e-12 |       7.932e-06 |       7.106e+00 |       1.824e-04 |    8.959e+05
     1.00e-10 |       6.194e-06 |       7.411e-06 |       1.827e-04 |    1.196e+00
     3.00e-10 |       3.006e-07 |       3.005e-07 |       1.833e-04 |    9.997e-01
     1.00e-09 |       1.180e-08 |       1.180e-08 |       1.855e-04 |    1.000e+00
     3.00e-09 |       1.824e-09 |       1.824e-09 |       1.922e-04 |    1.000e+00
     7.07e-09 |       1.305e-09 |       1.305e-09 |       2.074e-04 |    1.000e+00
     8.20e-09 |       1.301e-09 |       1.301e-09 |       2.120e-04 |    1.000e+00
     1.00e-08 |       1.317e-09 |       1.317e-09 |       2.198e-04 |    1.000e+00
     3.00e-08 |       2.114e-09 |       2.114e-09 |       3.650e-04 |    1.000e+00
     1.00e-07 |       1.235e-08 |       1.235e-08 |       2.100e-03 |    1.000e+00
     3.00e-07 |       1.031e-07 |       1.031e-07 |       1.747e-02 |    1.000e+00
     1.00e-06 |       1.135e-06 |       1.135e-06 |       1.923e-01 |    1.000e+00
     1.00e-05 |       1.134e-04 |       1.134e-04 |       1.921e+01 |    1.000e+00
     1.00e-04 |       1.134e-02 |       1.134e-02 |       1.921e+03 |    1.000e+00
     1.00e-02 |       1.134e+02 |       1.134e+02 |       1.921e+07 |    1.000e+00
    QMUPL (linear amplification, Toros & Bassi cfunc-1): eta < 4.802e+10 s^-1 m^-2 (95% CL) [~20.8x better than KDTL ~1e12; 9.605e+10 under -(eta/2)[x,[x,rho]]]
    CSL large-r_C diffusion: lambda/(2 r_C^2) < 5.672e+05 s^-1 m^-2 (95% CL)

[5B] FULL 6D JOINT PROFILE-LIKELIHOOD 95% CL BOUNDS (profiling alpha, sigma, v, sv, w_y, R_env<=1)
    r_C=1.00e-15 m | fixed-opt=5.435e-05 | full-6D=6.226e-05 (+14.6%) | q(0.85*l_fix)=-0.747 | 52x45 check 2dLogP=2.792
    r_C=1.00e-12 m | fixed-opt=7.932e-06 | full-6D=9.087e-06 (+14.6%) | q(0.85*l_fix)=-0.747 | 52x45 check 2dLogP=2.792
    r_C=1.00e-10 m | fixed-opt=6.194e-06 | full-6D=7.169e-06 (+15.7%) | q(0.85*l_fix)=-0.903 | 52x45 check 2dLogP=2.804
    r_C=7.07e-09 m | fixed-opt=1.305e-09 | full-6D=1.567e-09 (+20.0%) | q(0.85*l_fix)=-1.329 | 52x45 check 2dLogP=2.851
    r_C=1.00e-07 m | fixed-opt=1.235e-08 | full-6D=1.409e-08 (+14.1%) | q(0.85*l_fix)=-0.186 | 52x45 check 2dLogP=2.797
    r_C=1.00e-06 m | fixed-opt=1.135e-06 | full-6D=1.291e-06 (+13.7%) | q(0.85*l_fix)=-0.107 | 52x45 check 2dLogP=2.790

[5C] DIOSI-PENROSE (DP) EXACT MULTI-SCALE EXPONENT & KERNEL IDENTITY
    Point-particle DP k-integral == erf-average hypergeometric identity verified to <1e-12
    R_0= 1.0e-18 m | Gamma_1^DP = 2.088e-09  (gap to Gamma_int,95=0.386: 1.85e+08x)
    R_0= 1.0e-15 m | Gamma_1^DP = 2.418e-11  (gap to Gamma_int,95=0.386: 1.60e+10x)
    R_0= 1.0e-12 m | Gamma_1^DP = 2.029e-13  (gap to Gamma_int,95=0.386: 1.90e+12x)
    R_0= 1.0e-10 m | Gamma_1^DP = 1.559e-13  (gap to Gamma_int,95=0.386: 2.48e+12x)
    R_0= 1.0e-08 m | Gamma_1^DP = 1.928e-14  (gap to Gamma_int,95=0.386: 2.00e+13x)
    R_0= 1.0e-07 m | Gamma_1^DP = 1.070e-16  (gap to Gamma_int,95=0.386: 3.61e+15x)

[6] EXACT CLOSED-FORM NON-MARKOVIAN COLORED CSL (cCSL) & CMB-FRAME DOPPLER EFFECT
    Closed-form J_cCSL verified vs 2D quadrature (<1e-10) and Markovian Doppler limit (1.29e-16)
    At r_C = 1e-7 m (MUSCLE 6D white-noise bound = 1.409e-08 s^-1; XENONnT 2026 = 3.7e-17 s^-1):
    Omega_C [Hz] | Phi_lab(161) | Phi_CMB_perp | Phi_CMB_par  | lam_CMB_perp | lam_XENONnT(1keV)
         1.0e+06 |   1.1009e-03 |   4.7904e-07 |   1.5450e-13 |    2.941e-02 |         8.540e+07
         1.0e+08 |   1.0285e-01 |   4.7903e-05 |   1.5449e-09 |    2.942e-04 |         8.540e+03
         1.0e+09 |   6.1508e-01 |   4.7890e-04 |   1.5442e-07 |    2.942e-05 |         8.540e+01
         1.0e+10 |   9.8753e-01 |   4.7758e-03 |   1.5374e-05 |    2.950e-06 |         8.540e-01
         1.0e+11 |   9.9987e-01 |   4.6478e-02 |   1.4712e-03 |    3.032e-07 |         8.540e-03
         1.0e+12 |   1.0000e+00 |   3.6192e-01 |   9.7416e-02 |    3.893e-08 |         8.540e-05
         1.0e+13 |   1.0000e+00 |   9.4226e-01 |   8.5018e-01 |    1.495e-08 |         8.540e-07
         1.0e+14 |   1.0000e+00 |   9.9932e-01 |   9.9806e-01 |    1.410e-08 |         8.540e-09
         1.0e+16 |   1.0000e+00 |   1.0000e+00 |   1.0000e+00 |    1.409e-08 |         8.541e-13

[7] EXACT FADDEEVA BOOSTED DISSIPATIVE CSL (dCSL) ENHANCEMENT RATIOS
    r_C=1e-08 m, T=1.0e+00 K (k_T=3.54e-09, chi_nuc=6.06e-04) | u_x=0:  1.0000 | u_x=370km/s:    1.1983
    r_C=1e-08 m, T=1.0e-01 K (k_T=3.54e-08, chi_nuc=6.06e-03) | u_x=0:  1.0000 | u_x=370km/s:    1.1983
    r_C=1e-08 m, T=1.0e-03 K (k_T=3.54e-06, chi_nuc=6.06e-01) | u_x=0:  1.0000 | u_x=370km/s:    1.1983
    r_C=1e-08 m, T=1.0e-06 K (k_T=3.54e-03, chi_nuc=6.06e+02) | u_x=0:  0.9993 | u_x=370km/s:    1.1983
    r_C=1e-07 m, T=1.0e+00 K (k_T=3.54e-11, chi_nuc=6.06e-06) | u_x=0:  1.0000 | u_x=370km/s:   10.3139
    r_C=1e-07 m, T=1.0e-01 K (k_T=3.54e-10, chi_nuc=6.06e-05) | u_x=0:  1.0000 | u_x=370km/s:   11.3463
    r_C=1e-07 m, T=1.0e-03 K (k_T=3.54e-08, chi_nuc=6.06e-03) | u_x=0:  1.0000 | u_x=370km/s:   11.3754
    r_C=1e-07 m, T=1.0e-06 K (k_T=3.54e-05, chi_nuc=6.06e+00) | u_x=0:  0.9999 | u_x=370km/s:   11.3761
    r_C=1e-07 m, T=1.0e-08 K (k_T=3.54e-03, chi_nuc=6.06e+02) | u_x=0:  0.9964 | u_x=370km/s:   11.3761
    r_C=1e-07 m, T=1.0e-09 K (k_T=3.54e-02, chi_nuc=6.06e+03) | u_x=0:  1.2258 | u_x=370km/s:   11.3761
    r_C=1e-06 m, T=1.0e+00 K (k_T=3.54e-13, chi_nuc=6.06e-08) | u_x=0:  1.0000 | u_x=370km/s:    1.9972
    r_C=1e-06 m, T=1.0e-01 K (k_T=3.54e-12, chi_nuc=6.06e-07) | u_x=0:  1.0000 | u_x=370km/s:   97.9363
    r_C=1e-06 m, T=1.0e-03 K (k_T=3.54e-10, chi_nuc=6.06e-05) | u_x=0:  1.0000 | u_x=370km/s: 1043.2121
    r_C=1e-06 m, T=1.0e-06 K (k_T=3.54e-07, chi_nuc=6.06e-02) | u_x=0:  1.0000 | u_x=370km/s: 1046.9760
    r_C=1e-06 m, T=1.0e-08 K (k_T=3.54e-05, chi_nuc=6.06e+00) | u_x=0:  1.0029 | u_x=370km/s: 1046.9655
    r_C=1e-06 m, T=1.0e-09 K (k_T=3.54e-04, chi_nuc=6.06e+01) | u_x=0:  1.2918 | u_x=370km/s: 1046.9655

====================================================================================
ALL VERIFICATION ASSERTIONS PASSED (elapsed: 5.32 s)
====================================================================================
```

## Sources

1. A. J. Leggett, *Testing the limits of quantum mechanics: motivation, state of play, prospects*, *J. Phys.: Condens. Matter* **14**, R415–R451 (2002). URL: `https://people.physics.illinois.edu/leggett/publications/2002-AL-JOP-R415-TestingTheLimitsOfQuantum.pdf` (Sec. 3 final paragraph; Sec. 5).
2. S. Pedalino, B. E. Ramírez-Galindo, R. Ferstl, K. Hornberger, M. Arndt, and S. Gerlich, *Probing quantum mechanics with nanoparticle matter-wave interferometry*, *Nature* **649**, 866–870 (2026). DOI: `10.1038/s41586-025-09917-9`; PMCID: `PMC12823444`; arXiv: `arXiv:2507.21211` (`https://arxiv.org/abs/2507.21211`); open data & code Zenodo DOI: `10.5281/zenodo.17502163` (`https://zenodo.org/records/17502163`).
3. M. Carlesso and S. Donadi, *Spontaneous Collapse Models* (Aug 2025). arXiv: `arXiv:2508.18822` (`https://arxiv.org/abs/2508.18822`, Secs. 3–5, Figs. 2–4).
4. M. Carlesso, S. Donadi, L. Ferialdi, M. Paternostro, H. Ulbricht, and A. Bassi, *Present status and future challenges of non-interferometric tests of collapse models*, *Nature Physics* **18**, 243–250 (2022). arXiv: `arXiv:2203.04231` (`https://arxiv.org/abs/2203.04231`).
5. M. Toroš and A. Bassi, *Bounds on Collapse Models from Matter-Wave Interferometry: Calculational details* (2017). arXiv: `arXiv:1601.02931` (`https://arxiv.org/abs/1601.02931`, Secs. II–V, Figs. 4–14).
6. S. Nimmrichter and K. Hornberger, *Macroscopicity of Mechanical Quantum Superposition States*, *Phys. Rev. Lett.* **110**, 160403 (2013). arXiv: `arXiv:1205.3447` (`https://arxiv.org/abs/1205.3447`).
7. B. Schrinski, S. Nimmrichter, and K. Hornberger, *Quantum-classical hypothesis tests in macroscopic matter-wave interferometry*, *Phys. Rev. Res.* **2**, 033034 (2020). arXiv: `arXiv:2004.03392` (`https://arxiv.org/abs/2004.03392`).
8. XENONnT Collaboration, *Challenging Spontaneous Quantum Collapse with XENONnT* (v2, Mar 2026). arXiv: `arXiv:2506.05507` (`https://arxiv.org/abs/2506.05507`).
9. D. Dai, H. Miao, and Y. Ma, *Updating the constraint on the quantum collapse models via kilogram masses* (Nov 2024). arXiv: `arXiv:2411.17588` (`https://arxiv.org/abs/2411.17588`).
10. S. Donadi, M. Lobo, and M. Fadel, *Non-interferometric tests of gravitational decoherence models with mechanical oscillators* (Nov 2026). arXiv: `arXiv:2611.17260` (`https://arxiv.org/abs/2611.17260`).
11. A. Riera-Campeny, P. Maurer, and O. Romero-Isart, *Universal emergence of quantum interference patterns of massive particles* (Dec 2026). arXiv: `arXiv:2612.24212` (`https://arxiv.org/abs/2612.24212`).

## Comparison with known results

### Earlier GitHub Submissions
A search of `OpenRSI-Foundation/physics-commons` issues for both `"PC-310"` and `"PC-000310"` in title and body returned **0 prior submissions** for PC-000310.

### Quantitative Comparison Against Published Literature

| Observable / Model Bound | Best Published Value & Reference | This Work (MUSCLE 2026 Reanalysis, 95% CL) | What Is New / Improvement |
|---|---|---|---|
| **Unitary QM vs. intrinsic collapse test at $172\text{ kDa}$** | Pedalino et al. (*Nature* **649**, 866, 2026, Methods & SI Fig. 6): uncalibrated binomial MMM posterior ($\tau_e = (2.95\pm 0.07)\times 10^{15}\text{ s}$, $R_{\rm env}=1$, fixed $\phi=-2.48$) | Calibrated phase-marginalized joint likelihood ($\hat\phi_{\rm tot}=5.307$, $R_{\rm env}=0.7047$): bootstrap GoF $z = -0.10\sigma$ ($p = 0.542$); intrinsic collapse $2\Delta\ln P = 0.19\text{--}1.33$ ($p \ge 0.25$); $\Gamma_{\rm int} < 0.386$ | First calibrated test of PC-310 at $172\text{ kDa}$ resolving overdispersion ($4.07\times$ binomial), phase drift ($\chi^2=197.6/34$), inter-scan scatter ($1.53\times$), and printed $\sigma_{\rm ion}$ typo ($+51.9\%$) |
| **Direct interferometric CSL at $r_C = 10^{-7}\text{ m}$** | Carlesso & Donadi (`2508.18822` Sec. 4.1, Fig. 2): $\lambda < 10^{-7}\text{ s}^{-1}$; Toroš & Bassi (`1601.02931` Fig. 13, KDTL): $\lambda \lesssim 10^{-6}\text{ s}^{-1}$ | **$\lambda < 1.41\times 10^{-8}\text{ s}^{-1}$** (full 6D profile; $1.24\times 10^{-8}\text{ s}^{-1}$ Joint-MAP optics) | **$7.1\times$ stronger** than 2025 review benchmark (**$>70\times$** over KDTL); first direct interferometric entry into Adler's canonical range ($10^{-8\pm 2}\text{ s}^{-1}$) |
| **Direct interferometric CSL at peak $r_C \approx 7.1\text{--}8.2\text{ nm}$** | Pedalino et al. (2026) published only $\tau_5 = 2.84\times 10^{15}\text{ s}$ at $\hbar/\sigma_q=10\text{ nm}$ (naive conversion $1.17\times 10^{-9}\text{ s}^{-1}$); non-interferometric cantilevers/LPF (`2508.18822` Fig. 3; `2411.17588`): $\sim 1\text{--}1.7\times 10^{-8}\text{ s}^{-1}$ | **$\lambda < 1.57\times 10^{-9}\text{ s}^{-1}$** at $7.07\text{ nm}$ (full 6D profile; $1.30\times 10^{-9}\text{ s}^{-1}$ at $8.2\text{ nm}$ fixed-optics) | Statistically calibrated & 6D-profiled ($34\%$ more conservative than naive MMM rescaling); **$\sim 8\text{--}11\times$ stronger** than cantilevers & LISA Pathfinder at $7\text{--}8\text{ nm}$ |
| **Direct interferometric CSL at sub-atomic $r_C \in [10^{-15}, 10^{-10}]\text{ m}$** | Toroš & Bassi (`1601.02931` Fig. 13, KDTL): $\lambda \lesssim 10^{-3}\text{ s}^{-1}$; continuum sphere (`talbotlau.py` L192) fails by $10^6\text{--}10^{18}\times$ | **$\lambda < 9.09\times 10^{-6}\text{ s}^{-1}$** at $10^{-12}\text{ m}$ ($6.23\times 10^{-5}\text{ s}^{-1}$ at $10^{-15}\text{ m}$, 6D profile) | **$\sim 110\times$ stronger** than KDTL small-$r_C$ plateau; 3D bcc FFT + nuclear form factor invariant to $<0.68\%$ vs. Percus–Yevick amorphous packing |
| **Direct interferometric QMUPL ($\eta$)** | Toroš & Bassi (`1601.02931` Eq. (`cfunc-1`) & Fig. 14, KDTL): $\eta \lesssim 10^{12}\text{ s}^{-1}\text{m}^{-2}$ | **$\eta < 4.80\times 10^{10}\text{ s}^{-1}\text{m}^{-2}$** (`cfunc-1` convention; $9.61\times 10^{10}\text{ s}^{-1}\text{m}^{-2}$ under $-\frac{\eta}{2}\frac{m}{m_0}[x,[x,\rho]]$); $\lambda/(2r_C^2) < 5.67\times 10^{5}\text{ s}^{-1}\text{m}^{-2}$ (quadratic CSL) | **$20.8\times$ improvement** in direct interferometric QMUPL bound (convention-invariant ratio) |
| **Colored CSL (cCSL) validity & CMB-frame Doppler** | Toroš & Bassi (`1601.02931` Sec. III, Fig. 13) & Carlesso & Donadi (`2508.18822` Sec. 5.1): first-order expansion valid only for $\Omega_C \gg 10^{13}\text{ Hz}$, assumed boost-invariant; XENONnT (`2506.05507` Mar 2026) suppressed to $8.54\times 10^{-5}\text{ s}^{-1}$ at $\Omega_C=10^{12}\text{ Hz}$ | Exact closed-form $J_{\rm cCSL}(W_C, W_D, A)$ for all $\Omega_C > 0$; lab-frame bound valid to $\Omega_C = 10^{10}\text{ Hz}$ ($\Phi=0.988$); CMB-frame $\lambda < 3.89\times 10^{-8}\text{ s}^{-1}$ ($\perp$) / $1.44\times 10^{-7}\text{ s}^{-1}$ ($\parallel$) at $\Omega_C=10^{12}\text{ Hz}$ | Extends validity **$>10^3\times$ lower in $\Omega_C$**; uncovers previously missed **$2.8\text{--}10.3\times$ CMB Doppler attenuation** & $3.7\times$ sidereal modulation; beats XENONnT by **$2{,}200\times$** at $\Omega_C = 10^{12}\text{ Hz}$ |
| **Boosted dissipative CSL (dCSL)** | Toroš & Bassi (`1601.02931` Eq. (66), Fig. 6–7): qualitative unboosted conservativeness for KDTL | Exact Faddeeva evaluation: unboosted CoM CSL valid within $0.36\%$ ($0.9964$ dip at $k_T^{\rm CM}=3.5\times 10^{-3}$); CMB boost tightens bound **$10.3\times$** ($1.37\times 10^{-9}\text{ s}^{-1}$) at $r_C=10^{-7}\text{ m}, T=1\text{ K}$ and **$1{,}043\times$** ($1.24\times 10^{-9}\text{ s}^{-1}$) at $r_C=10^{-6}\text{ m}, T = 10^{-3}\text{ K}$ ($1{,}047\times$ for $T \le 10^{-6}\text{ K}$; both headline benchmarks have $\chi_{\rm nuc}\le 6.1\times 10^{-5}\ll 1$) | First quantitative boosted dCSL bounds from $172\text{ kDa}$ interferometry |
| **Diósi–Penrose (DP) multi-scale test** | Toroš & Bassi (`1601.02931` Sec. V p. 44): KDTL far below $R_0 \ge 10^{-15}\text{ m}$; XENONnT (`2506.05507`): $R_0 > 4.5\times 10^{-10}\text{ m}$ (white-noise X-rays) | Multi-scale $\Gamma_1^{\rm DP}(10^{-15}\text{ m}) = 2.42\times 10^{-11}$, $\Gamma_1^{\rm DP}(10^{-10}\text{ m}) = 1.56\times 10^{-13}$ | Quantifies the remaining direct-interferometric gap ($1.6\times 10^{10}\times$ at $10^{-15}\text{ m}$; $2.5\times 10^{12}\times$ at $10^{-10}\text{ m}$) |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-100 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
