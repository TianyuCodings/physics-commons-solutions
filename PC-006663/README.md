# PC-6663: Origin of near-Sun ion-acoustic bursts below the modeled ion–ion instability threshold

# PC-006663: Origin of Near-Sun Ion–Acoustic Bursts Below the Modeled Ion–Ion Instability Threshold

## Result

Evaluating linear kinetic Vlasov–Poisson and full $3\times 3$ electromagnetic Vlasov–Maxwell stability directly at the local Parker Solar Probe (PSP) event parameters reported by Mozer, Vasko, & Verniero (2021, `arXiv:2108.07802`; tabulated in Afify et al. 2024, `arXiv:2407.10541`, Table 1: $n_c = 1220\,\mathrm{cm}^{-3}$, $n_b = 31\,\mathrm{cm}^{-3}$, $n_b/n_c = 0.02541$, $|V_D|/v_{\mathrm{th},c\parallel} = 6.631$, $T_{c,\perp} = 10\,\mathrm{eV}$, $T_{c,\perp}/T_{c,\parallel} = 1.3$, $T_{b,\perp} = 17\,\mathrm{eV}$, $T_{b,\perp}/T_{b,\parallel} = 0.8 \Rightarrow T_{b,\parallel}/T_{c,\parallel} = 2.7625$, $T_e = 50\,\mathrm{eV} \Rightarrow T_e/T_{c,\parallel} = 6.50$, $B_0 = 200\,\mathrm{nT}$, $\beta_{c,\parallel} = 0.0945$, $\beta_{e,\parallel} = 0.6297$) together with the coincident low-frequency (LF) wave measurement of Mozer et al. (2023, `arXiv:2305.17876`: $\delta n/n \sim 0.13$, $\delta\varphi_{\mathrm{LF}} \approx 7\,\mathrm{V}$ at $f_{\mathrm{LF}} \approx 1.5\,\mathrm{Hz}$) yields a sharp separation between mechanisms that fail and mechanisms that permit positive ion–ion acoustic instability (IIAI) growth:

1. **Oblique propagation, measured proton anisotropies, electron magnetization, and electromagnetic coupling do NOT permit IIAI growth at the nominal parameters.**
   - For the reported drifting bi-Maxwellian protons, the 1D projected proton velocity distribution function (VDF) loses its positive-slope bump completely above $\theta_{\max} = 47.701^\circ$, ruling out IIAI for all $\theta > 47.701^\circ$ regardless of any passive electron VDF.
   - Even with zero electron Landau damping (pure Boltzmann screening), instability requires an effective electron temperature $T_{e,\mathrm{eff}}/T_{c,\parallel} \ge 9.8986$ across all angles (minimum at $\theta = 27.04^\circ$; $10.1504$ at $\theta = 0^\circ$), which is $52\%$ above the observed $T_e/T_{c,\parallel} = 6.50$.
   - With Maxwellian electrons, the critical threshold is $T_e/T_{c,\parallel} = 11.719$ at $\theta = 0^\circ$, drops only $4.4\%$ to $11.200$ at optimal $\theta = 27.5^\circ$, and rises to $16.662$ at the $\theta = 45^\circ$ angle conjectured by Mozer et al. (2021). Using Table 1's rounded ratios ($0.025, 2.75, 6.63$) gives $11.764$ ($\theta = 0^\circ$) and $11.237$ ($\theta = 27.5^\circ$).
   - Including magnetized electrons ($B_0 = 200\,\mathrm{nT}$, full Harris Bessel sum) gives $T_{e,\mathrm{crit}}/T_{c,\parallel} = 11.242$ ($\theta = 30^\circ$, $k\lambda_{Dc} = 0.015$). Including full $3\times 3$ magnetized electromagnetic Vlasov–Maxwell dynamics (all three species magnetized) shifts the complex mode frequency by $|\Delta\omega|/\omega_{pc} < 10^{-6}$ ($< 0.1\%$).

2. **Standard non-Maxwellian particle VDFs fail at the nominal parameters, whereas a 1D field-aligned flat-top electron distribution succeeds.**
   - **$\kappa$-electrons** are strictly stabilizing via both lowered screening temperature $T_{e,\mathrm{eff}}/T_e = (\kappa-3/2)/(\kappa-1/2) < 1$ and enhanced Landau damping ($1.36\times$–$2.46\times$ Maxwellian for $\kappa = 7$–$3$).
   - **Core–strahl electrons** (resolving the regime left untested by Afify et al. 2025, `arXiv:2509.18032`, and GitHub challenge #13803) require $n_{es}/n_e \ge 64.24\%$ ($T_{es}/T_{ec} = 3$), $\ge 54.24\%$ ($T_{es}/T_{ec} = 5$), or $\ge 44.59\%$ ($T_{es} \to \infty$) at optimal $\theta = 27^\circ$ even with zero strahl drift—and $\ge 34.33\%$ even with zero electron Landau damping—far above observed PSP near-Sun strahl fractions ($1$–$7\%$, Halekas et al. 2020). Adding the observed anti-sunward strahl drift ($V_{es} \approx +6910\,\mathrm{km/s}$) forces a sunward zero-current electron core drift ($V_{ec} < 0$) that further stabilizes anti-sunward IIAI (while a sunward Forslund instability triggers only for $n_{es}/n_e \ge 7\%$, opposite to the observed anti-sunward propagation).
   - **3D isotropic flat-top electrons** $f_{3D}(v) \propto \exp[-(v/v_0)^s]$ remain stable for physical exponents ($T_{e,\mathrm{crit}}/T_{c,\parallel} = 7.971$ for $s = 4$, $7.514$ for $s = 5$), reaching marginality ($6.488$) only in the unphysical hard-sphere waterbag limit ($s \to \infty$, where $T_{e,\mathrm{eff}}/T_e = 5/3$ and $33.63\%$ of Maxwellian Landau damping persists).
   - **Non-Maxwellian protons** (super-Gaussian beam up to $s_b = 10$ or $\kappa$-beam $\kappa_b = 3$ at fixed $T_{b,\parallel}/T_{c,\parallel} = 2.7625$) and **$\alpha$-particles** ($n_\alpha/n_c \le 0.05$) remain strictly stable with Maxwellian electrons.
   - **1D field-aligned flat-top electrons** $f_\parallel(v_\parallel) \propto \exp(-|v_\parallel/v_0|^s)$ destabilize the nominal plasma at $\theta = 0^\circ$ for $s \ge 2.7183$ ($T_{e,\mathrm{eff}}/T_{c,\parallel} \ge 10.365$), because parallel flattening simultaneously suppresses electron Landau damping at $v_{\mathrm{res}} \ll v_{\mathrm{th},e}$ and raises the parallel screening temperature above the $10.150$ Boltzmann threshold.

3. **Kinetic electron trapping during the measured $\delta\varphi_{\mathrm{LF}} \approx 7\,\mathrm{V}$ low-frequency modulation—unlike smooth fluid compression—triggers phase-locked IIAI at the unmodified nominal Table 1 parameters, and LF proton sloshing explains the reported beam parallel-temperature excess via SPAN-I cadence smearing.**
   - Smooth fluid / passing-ion 1D compression ($\delta\varphi_{\mathrm{LF}} = \pm 7\,\mathrm{V}$) and CGL double-adiabatic slow-mode compression ($\delta n/n = \pm 0.13$, even at $|\delta B|/B = 0.13$) are strictly stable at all LF phases and propagation angles.
   - In contrast, the measured LF potential ($\delta\varphi_{\mathrm{LF}} \approx 7\,\mathrm{V}$, peak-to-peak $14\,\mathrm{V}$) traps electrons with bounce period $\tau_{b,e} \sim 14\,\mathrm{ms} \ll T_{\mathrm{LF}} \approx 667\,\mathrm{ms}$ over $|v_\parallel - v_{\mathrm{LF}}| \le 2220\,\mathrm{km/s} = 0.75\,v_{\mathrm{th},e}$ (energies $\le 14\,\mathrm{eV}$, inside the unmeasured SPAN-E resonance gap noted by Mozer et al. 2021). Modeling this trapped population with a magnetized separable Schamel-type distribution yields a closed-form crest screening boost $T_{e,\mathrm{eff}}/T_e = 1.9934$ ($T_{e,\mathrm{eff}}/T_{c,\parallel} = 12.96$) and zero parallel electron Landau damping inside the trapping plateau.
   - At the unperturbed Table 1 proton parameters, instability occurs whenever $\delta\varphi_{\mathrm{LF}} > 3.710\,\mathrm{V}$ (for flat-top trapping $\beta_{\mathrm{trap}} = 0$) and survives partial trapping up to $\beta_{\mathrm{trap}} \le 0.1837$. At the measured $\delta\varphi_{\mathrm{LF}} = 7.0\,\mathrm{V}$, the mode switches **on** for $\varphi > -1.32\,\mathrm{V}$ ($56.0\%$ duty cycle $\approx 374\,\mathrm{ms}$ per $667\,\mathrm{ms}$ cycle, compared with observed $\sim 300\,\mathrm{ms}$ bursts) and **off** in the negative density/potential trough.
   - In the observed wavelength and frequency band ($\lambda = 247$–$371\,\mathrm{m}$, $k\lambda_{Dc} = 0.010$–$0.015$, $f_0 = 250$–$433\,\mathrm{Hz}$, Doppler-shifted $f_{\mathrm{sc}} = 757$–$1242\,\mathrm{Hz}$, $v_{\mathrm{ph}} = 93$–$107\,\mathrm{km/s}$), magnetized Schamel dispersion gives positive growth across $\theta = 0^\circ$–$20^\circ$ with e-folding times $\tau = 29.4$–$95.9\,\mathrm{ms}$, and perpendicular electron FLR polarization locks the fastest oblique modes at $\theta = 15^\circ$–$20^\circ$ directly onto $\lambda = 247$–$371\,\mathrm{m}$. However, at $\theta = 0^\circ$ and full crest ($\beta_{\mathrm{trap}} = 0$), shorter parallel wavelengths ($\lambda \approx 53\,\mathrm{m}$, $f_0 \approx 1.99\,\mathrm{kHz}$, $f_{\mathrm{sc}} \approx 5.76\,\mathrm{kHz}$, $\tau = 9.4\,\mathrm{ms}$) grow faster than the observed band; resolving this high-$k_\parallel$ linear preference remains open.
   - Backward-characteristic 1D Vlasov evolution of the protons in the ramped $7\,\mathrm{V}$ LF wave shows that fine collisionless proton filaments alone do not survive modest phase-space coarse-graining ($\sigma_v = 0.30\,v_{\mathrm{th},c}$) with Maxwellian electrons, whereas combining coarse-grained LF-modulated protons with Schamel trapped electrons remains robustly unstable at the crest and stable in the trough. Moreover, averaging the LF-modulated proton VDF over SPAN-I's $1\,\mathrm{s}$ cadence ($\approx 1.5$ LF cycles) inflates the fitted $T_{b,\parallel}/T_{c,\parallel}$ by $1.41\times$–$1.73\times$ (mapping a true beam with $T_{b,\parallel}/T_{c,\parallel} = 1.75$ and core-like anisotropy $T_{b,\perp}/T_{b,\parallel} = 1.26$ to the observed $T_{b,\parallel}^{\mathrm{fit}}/T_{c,\parallel}^{\mathrm{fit}} = 2.805$, i.e. $T_{b,\perp}/T_{b,\parallel}^{\mathrm{fit}} \approx 0.8$).

4. **Measurement uncertainties alone are an unlikely explanation without kinetic LF modulation.**
   - Reaching marginal Maxwellian stability requires $+72.3\%$ in $T_e/T_{c,\parallel}$ alone ($11.200$), $9.1\times$ in $n_b/n_c$ alone ($0.2307$), or a simultaneous $L_\infty$ shift of $\pm 34.51\%$ across all four parameters ($\pm 36.91\%$ oblique / $\pm 42.59\%$ parallel if $V_D$ is constrained within $\pm 10\%$; minimum 4D Euclidean $L_2$ shift $58.13\%$).
   - Correcting SPAN-I's $1\,\mathrm{s}$ cadence smearing ($T_{b,\parallel}^{\mathrm{true}}/T_{c,\parallel} = 1.75$) lowers the Maxwellian joint $L_\infty$ margin to $\pm 24.93\%$ ($T_{e,\mathrm{crit}}/T_{c,\parallel} = 10.399$), whereas correcting SPAN-I thermal-protection-shield core obscuration ($n_c + n_b = 1251\,\mathrm{cm}^{-3}$ vs total $n \sim 2000\,\mathrm{cm}^{-3} \Rightarrow n_b/n_c = 0.0157$) *increases* stability ($T_{e,\mathrm{crit}}/T_{c,\parallel} = 12.921$).

## Claim

partial result

## Which open part

This contribution directly resolves the linear-stability test posed by PC-006663 across oblique propagation, magnetization, electromagnetic coupling, non-Maxwellian electron/proton/alpha distributions, low-frequency wave modulation (fluid and kinetic), and measurement-uncertainty margins at the actual Mozer et al. (2021, 2023) event parameters, including the core–strahl regime left untested in Afify et al. (2025) and highlighted in GitHub issue #13803. Two important aspects remain open for a complete solution: (i) why the observed high-frequency bursts are narrowband in the $f_0 \sim 200$–$400\,\mathrm{Hz}$ ($f_{\mathrm{sc}} \sim 500$–$1000\,\mathrm{Hz}$) range rather than dominated by the faster-growing shorter-wavelength parallel modes ($f_0 \sim 2\,\mathrm{kHz}$) predicted by linear Schamel theory at full crest ($\beta_{\mathrm{trap}} = 0$, $\theta = 0^\circ$), which likely requires 2D/3D self-consistent nonlinear kinetic simulations of coupled LF and HF modes or near-marginal trapping ($\beta_{\mathrm{trap}} \approx 0.14$–$0.17$), and (ii) direct observational confirmation of the electron VDF structure below $\sim 6$–$34\,\mathrm{eV}$ (currently obscured by spacecraft secondary electrons and potential in SPAN-E) and raw unaveraged SPAN-I counts.

## Derivation

### 1. Dimensionless Normalization and Reported Event Parameters

Following Afify et al. (2024, Sec. 2), velocities are normalized to the parallel core proton thermal speed $v_{\mathrm{th},c\parallel} = \sqrt{k_B T_{c,\parallel}/m_p}$, frequencies to the core proton plasma frequency $\omega_{pc} = \sqrt{n_c e^2/(\varepsilon_0 m_p)}$, wavenumbers to the inverse core parallel Debye length $\lambda_{Dc}^{-1} = \omega_{pc}/v_{\mathrm{th},c\parallel}$, and temperatures to $T_{c,\parallel}$, with $m_p/m_e = 1836$. From Mozer et al. (2021, Sec. III, p. 4) and Afify et al. (2024, Table 1):
$$n_c = 1220\,\mathrm{cm}^{-3}, \quad n_b = 31\,\mathrm{cm}^{-3} \implies \frac{n_b}{n_c} = 0.025410, \quad \frac{n_e}{n_c} = 1.025410,$$
$$T_{c,\parallel} = \frac{10\,\mathrm{eV}}{1.3} = 7.6923\,\mathrm{eV}, \quad T_{b,\parallel} = \frac{17\,\mathrm{eV}}{0.8} = 21.250\,\mathrm{eV} \implies \frac{T_{b,\parallel}}{T_{c,\parallel}} = 2.7625, \quad \frac{T_e}{T_{c,\parallel}} = \frac{50}{7.6923} = 6.5000,$$
$$v_{\mathrm{th},c\parallel} = 27.145\,\mathrm{km/s}, \quad \frac{|V_D|}{v_{\mathrm{th},c\parallel}} = \frac{180}{27.145} = 6.6311, \quad V_e = \frac{n_b}{n_e}V_D = 0.16432\,v_{\mathrm{th},c\parallel}.$$
For $B_0 = 200\,\mathrm{nT}$, we obtain $f_{pc} = 7318.8\,\mathrm{Hz}$, $f_{ce} = 5598.0\,\mathrm{Hz}$ ($\Omega_{ce}/\omega_{pc} = 0.76489$), $f_{cp} = 3.049\,\mathrm{Hz}$ ($\Omega_{cp}/\omega_{pc} = 4.166\times 10^{-4}$), $\lambda_{Dc} = 0.5903\,\mathrm{m}$, electron thermal gyroradius $\rho_e = v_{\mathrm{th},e}/\Omega_{ce} = 84.31\,\mathrm{m}$ ($\rho_e/\lambda_{Dc} = 142.82$), core proton gyroradius $\rho_c = 1615.5\,\mathrm{m}$ ($\rho_c/\lambda_{Dc} = 2736.8$), $\beta_{c,\parallel} = 0.0945$, and $\beta_{e,\parallel} = 0.6297$.

In electrostatic kinetic theory, the dispersion relation is written in terms of reduced susceptibilities $H_s(\mathbf{k}, \omega) \equiv (k\lambda_{Dc})^2 \chi_s(\mathbf{k}, \omega)$ as
$$D(\mathbf{k}, \omega) \equiv (k\lambda_{Dc})^2 + H_c(\mathbf{k}, \omega) + H_b(\mathbf{k}, \omega) + H_e(\mathbf{k}, \omega) = 0.$$
When $H_s$ depends only on the phase speed $u = \omega/k$ (unmagnetized limit), the Penrose–Nyquist criterion implies that an unstable wavenumber $k > 0$ exists if and only if $H(u + i0^+) = \sum_s H_s(u + i0^+)$ crosses the negative real axis on a downward $\mathrm{Im}\,H$ transition ($\mathrm{Im}\,H$ crossing from $+$ to $-$, corresponding to a local minimum of the effective velocity distribution), with maximum unstable wavenumber $k_{\max}\lambda_{Dc} = \sqrt{-\mathrm{Re}\,H(u_0)}$.

At $\theta = 0^\circ$ with drifting Maxwellians, $H_j(u) = (n_j/n_c)(T_{c,\parallel}/T_j)[1 + \zeta_j Z(\zeta_j)]$ where $\zeta_j = (u - V_j)/\sqrt{2 T_j/m_j}$ (in normalized units) and $Z(\zeta) = i\sqrt{\pi}\,w(\zeta)$ is the Fried–Conte function. The maximum destabilizing beam drive occurs at $u = V_D - \sqrt{T_{b,\parallel}/T_{c,\parallel}} = 4.969$, where
$$|\mathrm{Im}\,H_b|_{\max} = \sqrt{\frac{\pi}{2e}}\,\frac{n_b/n_c}{T_{b,\parallel}/T_{c,\parallel}} = 0.006992,$$
whereas electron Landau damping at the same speed is
$$\mathrm{Im}\,H_e(4.969) = \sqrt{\frac{\pi}{2}}\,\frac{n_e/n_c}{(T_e/T_{c,\parallel})^{3/2}\sqrt{m_p/m_e}}(u - V_e)\exp(-\zeta_e^2) = 0.008694 > |\mathrm{Im}\,H_b|_{\max}.$$
Consequently $\mathrm{Im}\,H(u) > 0$ for all $u > V_e$ at $T_e/T_{c,\parallel} = 6.5$, so the plasma is deeply stabilized before any Penrose crossing can form.

### 2. Pillar 1: Oblique Propagation, Magnetized Electrons, and Full $3\times 3$ Electromagnetic Dispersion

#### 2.1 3D Unmagnetized Bi-Maxwellian Projection and Proton Bump Cutoff
Because observed plasma-frame frequencies ($f_0 \sim 200$–$400\,\mathrm{Hz}$) satisfy $\Omega_{cp} \ll \omega \ll \Omega_{ce}$ and $k\rho_c \sim 25$–$100 \gg 1$, protons follow straight-line unmagnetized orbits. For any drifting 3D bi-Maxwellian with drift $V_j \hat{\mathbf{b}}$ and temperatures $(T_{j,\parallel}, T_{j,\perp})$, integrating over the two velocity components orthogonal to $\hat{\mathbf{k}}$ (at angle $\theta$ to $\mathbf{B}_0$) yields a 1D drifting Maxwellian along $\hat{\mathbf{k}}$ with
$$V_{j,k}(\theta) = V_j\cos\theta, \qquad T_{j,k}(\theta) = T_{j,\parallel}\cos^2\theta + T_{j,\perp}\sin^2\theta.$$
With $A_c = T_{c,\perp}/T_{c,\parallel} = 1.3$ and $A_b = T_{b,\perp}/T_{b,\parallel} = 0.8$, increasing $\theta$ lowers $T_{b,k}/T_{c,k}$ from $2.7625$ toward $1.700$ and projects $V_D\cos\theta$ toward the acoustic speed, **but** simultaneously increases $T_{c,k}$ (lowering $T_e/T_{c,k}$ from $6.50$ toward $5.00$) and reduces the normalized beam separation $V_D\cos\theta/\sqrt{T_{c,k} + T_{b,k}}$. Solving $\min_u \mathrm{Im}[H_c(u,\theta) + H_b(u,\theta)] = 0$ yields the proton bump cutoff angle
$$\theta_{\max} = 47.701^\circ.$$
For all $\theta > 47.701^\circ$, the projected 1D proton VDF $f_p(v_{\mathbf{k}})$ has strictly negative slope everywhere for $v_{\mathbf{k}} > 0$, making IIAI strictly impossible for any passive electron distribution ($\mathrm{Im}\,H_e \ge 0$).

#### 2.2 Universal Boltzmann-Electron Bound
Setting $\mathrm{Im}\,H_e \equiv 0$ and $\mathrm{Re}\,H_e = (n_e/n_c)(T_{c,\parallel}/T_{e,\mathrm{eff}})$ gives the lower bound on effective electron Debye screening temperature required for instability with the reported bi-Maxwellian protons:
$$\left(\frac{T_{e,\mathrm{eff}}}{T_{c,\parallel}}\right)_{\min}^{\mathrm{Boltz}}(\theta) = \frac{1 + n_b/n_c}{-\mathrm{Re}[H_c(u_0(\theta),\theta) + H_b(u_0(\theta),\theta)]},$$
where $u_0(\theta)$ is the proton valley ($\mathrm{Im}(H_c + H_b) = 0$). Evaluating over $\theta \in [0^\circ, 47.701^\circ)$ gives $10.1504$ at $\theta = 0^\circ$ and a global minimum of
$$\left(\frac{T_{e,\mathrm{eff}}}{T_{c,\parallel}}\right)_{\min}^{\mathrm{Boltz}} = 9.8986 \quad \text{at } \theta = 27.04^\circ, \; u_0 = 3.709.$$
With full Maxwellian electron Landau damping, the threshold rises to $T_e/T_{c,\parallel} = 11.719$ ($\theta = 0^\circ$), reaches its minimum $11.200$ at $\theta = 27.5^\circ$, and jumps to $16.662$ at $\theta = 45^\circ$.

#### 2.3 Magnetized Electrons and Full $3\times 3$ Electromagnetic Tensor
For magnetized isotropic Maxwellian electrons,
$$H_e^{\mathrm{mag}}(\mathbf{k}, \omega) = \frac{n_e}{n_c}\frac{T_{c,\parallel}}{T_e}\left[1 + \zeta_{e,0}\sum_{n=-\infty}^{\infty}\Gamma_n(b_e)Z(\zeta_{e,n})\right], \quad b_e = k_\perp^2 \rho_e^2, \quad \zeta_{e,n} = \frac{\omega - k_\parallel V_e - n\Omega_{ce}}{\sqrt{2}|k_\parallel|v_{\mathrm{th},e}},$$
with $\Gamma_n(b_e) = I_n(b_e)e^{-b_e}$. Because $\rho_e/\lambda_{Dc} = 142.82$, at the observed wavelengths ($\lambda \sim 100$–$400\,\mathrm{m}$, $k\lambda_{Dc} \sim 0.009$–$0.037$) and $\theta \le 45^\circ$, $k_\parallel\rho_e \sim 1$–$5$, so overlapping electron cyclotron harmonics recover unmagnetized Landau damping within $\sim 1\%$ (and enhance damping when $k_\parallel\rho_e < 1$), giving $T_{e,\mathrm{crit}}/T_{c,\parallel} = 11.242$ at $\theta = 30^\circ, k\lambda_{Dc} = 0.015$.

To check finite-$\beta$ electromagnetic coupling ($\beta_{e,\parallel} = 0.6297, \beta_{c,\parallel} = 0.0945$), we assemble the standard full $3\times 3$ magnetized drifting bi-Maxwellian Vlasov–Maxwell susceptibility tensor $\boldsymbol{\chi}_s(\mathbf{k}, \omega)$ for all three species (protons and electrons magnetized) and solve $\det[\mathbf{I} + \sum_s \boldsymbol{\chi}_s + (\mathbf{N}\mathbf{N} - N^2\mathbf{I})] = 0$ with $\mathbf{N} = \mathbf{k}c/\omega$. Verified against $\mathbf{k}\cdot\boldsymbol{\chi}_e\cdot\mathbf{k} = H_e^{\mathrm{mag}}$ to $1.01\times 10^{-15}$ and Onsager symmetry to $2.78\times 10^{-12}$, the full electromagnetic roots at $k\lambda_{Dc} = 0.02, \theta = 30^\circ$ agree with the electrostatic roots to $|\Delta\omega|/\omega_{pc} = 6.63\times 10^{-7}$ at $T_e/T_{c,\parallel} = 12$ and $8.40\times 10^{-7}$ at $T_e/T_{c,\parallel} = 6.5$.

### 3. Pillar 2: Non-Maxwellian Electron, Proton, and Alpha VDFs at Table 1 Parameters

1. **1D standard $\kappa$-electrons** (Afify et al. 2025, Eq. 1): $f_e(v) \propto [1 + (v-V_e)^2/(2(\kappa-3/2)v_{\mathrm{th},e}^2)]^{-\kappa}$ has zero-frequency screening temperature $T_{e,\mathrm{eff}}^{(\kappa)} = T_e(\kappa - 3/2)/(\kappa - 1/2) < T_e$ and small-$v$ Landau damping slope enhanced relative to Maxwellian by $\sqrt{2}\,\kappa\,[\Gamma(\kappa)/\Gamma(\kappa-1/2)](\kappa-3/2)^{-3/2} > 1$ ($2.457\times, 1.576\times, 1.357\times$ for $\kappa = 3, 5, 7$). Both effects strictly stabilize IIAI.
2. **Core–strahl electrons:** By the core–strahl effective-temperature relation validated in Afify et al. (2025, Eq. 2) and the universal Boltzmann bound $T_{e,\mathrm{eff}}/T_{c,\parallel} \ge 9.8986$, any non-drifting two-Maxwellian electron distribution satisfies
   $$\frac{T_{c,\parallel}}{T_{e,\mathrm{eff}}} = \left(1 - \frac{n_{es}}{n_e}\right)\frac{T_{c,\parallel}}{T_{ec}} + \frac{n_{es}}{n_e}\frac{T_{c,\parallel}}{T_{es}} \le \frac{1}{9.8986} \implies \frac{n_{es}}{n_e} \ge \frac{1 - 6.5/9.8986}{1 - T_{ec}/T_{es}} \ge 34.33\%.$$
   Including full core+strahl Landau damping at $\theta = 27^\circ$ raises the threshold to $n_{es}/n_e \ge 64.24\%$ ($T_{es}/T_{ec} = 3$), $54.24\%$ ($T_{es}/T_{ec} = 5$), and $44.59\%$ ($T_{es} \to \infty$; $47.71\%$ at $\theta = 0^\circ$). With the realistic anti-sunward strahl drift $V_{es} = +6910\,\mathrm{km/s}$ (Halekas et al. 2020, Sec. 2), current neutrality forces a sunward core drift $V_{ec} = (n_b V_D - n_{es}V_{es})/n_{ec} < 0$, which increases $|u - V_{ec}|$ and further stabilizes anti-sunward IIAI; sunward Forslund instability occurs only for $n_{es}/n_e \ge 7\%$ ($V_{ec} \le -515\,\mathrm{km/s}$), opposite to the observed anti-sunward propagation.
3. **3D isotropic vs. 1D field-aligned flat-top electrons:**
   - For any 3D isotropic super-Gaussian $f_{3D}(v) \propto \exp[-(v/v_0)^s]$ with fixed kinetic temperature $T_e = \frac{1}{3}m_e\langle v^2\rangle$, integrating by parts yields the closed-form screening boost $T_{e,\mathrm{eff}}/T_e = 3\Gamma(3/s)^2 / [\Gamma(5/s)\Gamma(1/s)] \le 5/3$ (with equality in the hard-sphere waterbag limit $s \to \infty$, giving $T_{e,\mathrm{eff}}/T_{c,\parallel} = 10.833$), while the 1D marginalized derivative $f'_{1D}(v_x) = -2\pi v_x f_{3D}(|v_x|)$ retains at least $3\sqrt{\pi/2}/5^{3/2} = 33.63\%$ of Maxwellian Landau damping. Consequently $T_{e,\mathrm{crit}}/T_{c,\parallel} = 7.971$ ($s=4$), $7.514$ ($s=5$), and $6.488$ ($s \to \infty$).
   - By contrast, for a 1D field-aligned flat-top $f_\parallel(v_\parallel) \propto \exp(-|v_\parallel/v_0|^s)$, $T_{e,\mathrm{eff}}/T_e = \Gamma(1/s)^2 / [s\,\Gamma(3/s)\Gamma((s-1)/s)] \to 3$ as $s \to \infty$, and parallel electron Landau damping vanishes as $(v_{\mathrm{res}}/v_0)^{s-1}$. Solving the Cauchy principal-value dispersion relation at $\theta = 0^\circ$ gives instability at $T_e/T_{c,\parallel} = 6.5$ for all $s \ge 2.7183$ ($T_{e,\mathrm{eff}}/T_{c,\parallel} \ge 10.365$).
4. **Non-Maxwellian protons and $\alpha$-particles:** Using spectral Hilbert transforms of $f_p(v)$, neither steep-flank super-Gaussian proton beams (up to $s_b = 10$: $\min\mathrm{Re}\,H = +0.03191$) nor $\kappa$-proton beams ($\kappa_b = 3$: $\min\mathrm{Re}\,H = +0.10672$) nor $\mathrm{He}^{2+}$ populations ($n_\alpha/n_c = 0.05, T_\alpha/T_c = 4, V_\alpha/v_{\mathrm{th},c} = 4$: $\min\mathrm{Re}\,H = +0.01684$) yield instability at $T_e/T_{c,\parallel} = 6.5$ with Maxwellian electrons.

### 4. Pillar 3: Low-Frequency Wave Modulation and SPAN-I Cadence Averaging

Mozer et al. (2023, Sec. II, Eq. 2 & Fig. 1d–e) measured for the same Jan 19, 2021 event a $0.5$–$2\,\mathrm{Hz}$ electrostatic LF wave with $\delta n/n \sim 0.13$ and potential amplitude $\delta\varphi_{\mathrm{LF}} \approx T_e(\delta n/n) \approx 7\,\mathrm{V}$ ($\psi_0 \equiv e\delta\varphi_{\mathrm{LF}}/T_{c,\parallel} = 0.910$), propagating at $v_{\mathrm{LF}} \sim 100$–$150\,\mathrm{km/s}$ ($u_{\mathrm{LF}} = 4.42$ at $120\,\mathrm{km/s}$). Because $f_{\mathrm{HF}}/f_{\mathrm{LF}} \sim 200$ and $\lambda_{\mathrm{LF}}/\lambda_{\mathrm{HF}} \sim 500$, WKB local stability at each LF phase $\varphi(\xi) = \delta\varphi_{\mathrm{LF}}\cos\xi$ is well justified.

#### 4.1 Failure of Smooth Fluid / Adiabatic Modulation
In 1D passing-fluid modulation at $v_{\mathrm{LF}} = 120\,\mathrm{km/s}$, at the crest ($\varphi = +7\,\mathrm{V}$) the beam decelerates from $u_{b0} = V_D - u_{\mathrm{LF}} = 2.210$ to $u_b = \sqrt{u_{b0}^2 - 2\psi_0} = 1.750$, compressing $n_b/n_c$ to $0.0305$ and lowering $V_D/v_{\mathrm{th},c\parallel}$ to $5.96$ (isothermal protons), which still yields $\min\mathrm{Re}\,H = +0.08368$ (strictly stable; 1D adiabatic $T_\parallel \propto n^2$ is even more stable due to core and beam heating). Even double-adiabatic CGL slow-mode modulation with $\delta n/n = -0.13$ and an extreme anti-correlated $|\delta B|/B = 0.13$ (tenfold above the observed magnetic upper limit) remains strictly stable ($\min\mathrm{Re}\,H = +0.03444$ at $\theta = 30^\circ$).

#### 4.2 Magnetized Schamel Trapped-Electron Dispersion in the $7\,\mathrm{V}$ LF Wave
Because electrons have charge $-e$, their potential energy $-e\varphi(\xi)$ has a maximum at the LF trough ($\varphi_{\min} = -\delta\varphi_{\mathrm{LF}}$) and a minimum at the crest ($\varphi_{\max} = +\delta\varphi_{\mathrm{LF}}$). With bounce time $\tau_{b,e} \sim (\lambda_{\mathrm{LF}}/2\pi)/\sqrt{e\delta\varphi_{\mathrm{LF}}/m_e} \approx 14\,\mathrm{ms} \ll T_{\mathrm{LF}} \approx 667\,\mathrm{ms}$, electrons in the well ($\Delta\phi_e(\varphi) \equiv e(\varphi - \varphi_{\min})/T_e \in [0, 0.28]$) phase-mix into a separable magnetized Schamel-type trapped-electron distribution $f_e(v_\parallel, v_\perp) = f_{\perp}^{\mathrm{Maxw}}(v_\perp)\,f_\parallel^{\mathrm{Sch}}(v_\parallel)$:
$$f_\parallel^{\mathrm{Sch}}(y) = \frac{n_0}{\sqrt{2\pi}v_{\mathrm{th},e}}\begin{cases} \exp\!\left[-\tfrac{1}{2}(y^2 - y_s^2)\right], & |y| \ge y_s, \\ \exp\!\left[-\tfrac{1}{2}\beta_{\mathrm{trap}}(y^2 - y_s^2)\right], & |y| < y_s, \end{cases} \qquad y = \frac{v_\parallel - u_{\mathrm{LF}}}{v_{\mathrm{th},e}}, \quad y_s = \sqrt{2\Delta\phi_e}.$$
For flat-top trapping ($\beta_{\mathrm{trap}} = 0$), the local density is $n_e(\varphi)/n_0 = e^{\Delta\phi_e}\mathrm{erfc}(\sqrt{\Delta\phi_e}) + \frac{2}{\sqrt{\pi}}\sqrt{\Delta\phi_e}$ (giving $\pm 9\%$ density modulation from trough to crest, consistent with $\delta n/n \sim 0.13$), while the parallel static screening susceptibility evaluates in closed form to $H_{e,\parallel}(u_{\mathrm{LF}}) = (n_0/T_e)e^{\Delta\phi_e}\mathrm{erfc}(\sqrt{\Delta\phi_e})$. The effective parallel electron temperature is therefore
$$\frac{T_{e,\mathrm{eff}}(\varphi)}{T_e} = 1 + \frac{\frac{2}{\sqrt{\pi}}\sqrt{\Delta\phi_e}}{e^{\Delta\phi_e}\,\mathrm{erfc}(\sqrt{\Delta\phi_e})},$$
which equals $1.000$ at the trough ($\Delta\phi_e = 0$, full Maxwellian damping, strictly stable) and $1.9934$ at the $+7\,\mathrm{V}$ crest ($\Delta\phi_e = 0.28$, $T_{e,\mathrm{eff}}/T_{c,\parallel} = 12.96 > 10.150$, with zero parallel electron Landau damping inside $|v_\parallel - u_{\mathrm{LF}}| < 0.748\,v_{\mathrm{th},e} = 2219\,\mathrm{km/s}$).

For oblique wavevectors $\mathbf{k} = (k_\perp, 0, k_\parallel)$, substituting $f_e = f_\perp^{\mathrm{Maxw}} f_\parallel^{\mathrm{Sch}}$ into the magnetized Harris dispersion integral yields
$$H_e^{\mathrm{mag,Sch}}(\mathbf{k}, \omega) = \frac{n_0}{n_c}\frac{T_{c,\parallel}}{T_e}\sum_{n=-\infty}^{\infty}\Gamma_n(b_e)\left[J_{f'}(u_n) + \frac{n\Omega_{ce}}{k_\parallel v_{\mathrm{th},e}} J_f(u_n)\right], \qquad u_n = \frac{\omega - k_\parallel u_{\mathrm{LF}} - n\Omega_{ce}}{k_\parallel v_{\mathrm{th},e}},$$
where $J_{f'}(u) = \int (-f'_\parallel)/(y-u)\,dy$ and $J_f(u) = \int f_\parallel/(y-u)\,dy$ are evaluated via pole-subtracted decomposition into $Z(u/\sqrt{2})$ plus 48-point Gauss–Legendre quadrature on $[-y_s, y_s]$ (verified to $2.79\times 10^{-17}$ against the magnetized Maxwellian susceptibility at $\beta_{\mathrm{trap}} = 1$). Solving $D(\mathbf{k}, \omega) = 0$ at the unperturbed Table 1 proton parameters yields:
- **Amplitude and trapping thresholds:** $\delta\varphi_{\mathrm{LF,crit}} = 3.710\,\mathrm{V}$ ($\beta_{\mathrm{trap}} = 0$, $\theta = 0^\circ$); at $\delta\varphi_{\mathrm{LF}} = 7.0\,\mathrm{V}$, positive growth persists up to $\beta_{\mathrm{trap}} \le 0.1837$ and spans $\varphi > -1.32\,\mathrm{V}$ ($56.0\%$ of each $1.5\,\mathrm{Hz}$ cycle, $374\,\mathrm{ms}$ of $667\,\mathrm{ms}$).
- **Observed-band roots at crest ($\varphi = +7\,\mathrm{V}, \beta_{\mathrm{trap}} = 0$):**
  - $\theta = 0^\circ, k\lambda_{Dc} = 0.010$ ($\lambda = 370.9\,\mathrm{m}$): $f_0 = 289.0\,\mathrm{Hz}$, $f_{\mathrm{sc}} = 828.2\,\mathrm{Hz}$, $\gamma/\omega_{pc} = 4.97\times 10^{-4}$ ($\tau = 43.8\,\mathrm{ms}$), $v_{\mathrm{ph}} = 107.2\,\mathrm{km/s}$.
  - $\theta = 0^\circ, k\lambda_{Dc} = 0.015$ ($\lambda = 247.3\,\mathrm{m}$): $f_0 = 433.3\,\mathrm{Hz}$, $f_{\mathrm{sc}} = 1242.1\,\mathrm{Hz}$, $\gamma/\omega_{pc} = 7.39\times 10^{-4}$ ($\tau = 29.4\,\mathrm{ms}$), $v_{\mathrm{ph}} = 107.1\,\mathrm{km/s}$.
  - $\theta = 10^\circ, k\lambda_{Dc} = 0.015$ ($\lambda = 247.3\,\mathrm{m}$): $f_0 = 424.5\,\mathrm{Hz}$, $f_{\mathrm{sc}} = 1221.1\,\mathrm{Hz}$, $\gamma/\omega_{pc} = 5.01\times 10^{-4}$ ($\tau = 43.4\,\mathrm{ms}$), $v_{\mathrm{ph}} = 105.0\,\mathrm{km/s}$.
  - $\theta = 15^\circ, k\lambda_{Dc} = 0.015$ ($\lambda = 247.3\,\mathrm{m}$): $f_0 = 415.2\,\mathrm{Hz}$, $f_{\mathrm{sc}} = 1196.5\,\mathrm{Hz}$, $\gamma/\omega_{pc} = 2.27\times 10^{-4}$ ($\tau = 95.8\,\mathrm{ms}$), $v_{\mathrm{ph}} = 102.7\,\mathrm{km/s}$.
  - $\theta = 20^\circ, k\lambda_{Dc} = 0.010$ ($\lambda = 370.9\,\mathrm{m}$): $f_0 = 249.8\,\mathrm{Hz}$, $f_{\mathrm{sc}} = 756.5\,\mathrm{Hz}$, $\gamma/\omega_{pc} = 2.27\times 10^{-4}$ ($\tau = 95.9\,\mathrm{ms}$), $v_{\mathrm{ph}} = 92.6\,\mathrm{km/s}$.
- **Perpendicular FLR filtering vs. high-$k_\parallel$ caveat:** Because perpendicular electrons remain Maxwellian, the $n \neq 0$ terms suppress short oblique wavelengths ($k_\perp\rho_e \gg 1$), making $\lambda \approx 250$–$370\,\mathrm{m}$ the fastest-growing oblique modes at $\theta = 15^\circ$–$20^\circ$. At $\theta = 0^\circ$ ($b_e = 0$), however, this FLR cutoff is absent and linear growth peaks at $k\lambda_{Dc} = 0.070$ ($\lambda = 53.0\,\mathrm{m}$, $f_0 = 1985.6\,\mathrm{Hz}$, $f_{\mathrm{sc}} = 5760.3\,\mathrm{Hz}$, $\tau = 9.4\,\mathrm{ms}$).

#### 4.3 Kinetic Proton Vlasov Evolution and SPAN-I 1-Second Cadence Smearing
Integrating the 1D proton Vlasov characteristics backward via RK4 in a smoothly ramped $7\,\mathrm{V}$ LF wave ($\psi(\xi,\tau) = \psi_0(\tau)\cos\xi$, $u_{\mathrm{LF}} = 4.42$) yields the Liouville-evolved proton VDF $f_p(\xi, v)$ with zero numerical diffusion. Evaluating $H_{\mathrm{ion}}(u) = \int_0^\infty \kappa\hat{f}(\kappa)e^{i\kappa u}\,d\kappa$ via 8th-order Gregory Fourier–Laplace quadrature (verified to $1.20\times 10^{-5}$ against Faddeeva $Z(\zeta)$ without discrete grid poles):
- Once phase-space filaments are coarse-grained over $\sigma_v = 0.30\,v_{\mathrm{th},c}$ ($8.1\,\mathrm{km/s}$), **Maxwellian electrons are strictly stable at both crest and trough** ($\min\mathrm{Re}\,H > 0$), whereas **Schamel trapped electrons remain unstable at the crest** ($\min\mathrm{Re}\,H = -0.0127$) and **strictly stable at the trough** ($\min\mathrm{Re}\,H = +0.0333$).
- Averaging $f_p(\xi, v)$ over one LF cycle (modeling SPAN-I's $1\,\mathrm{s}$ integration over $\sim 1.5$ cycles of the $1.5\,\mathrm{Hz}$ wave) and fitting two drifting Maxwellians inflates the apparent $T_{b,\parallel}/T_{c,\parallel}$ substantially while leaving $T_{c,\parallel}$ and $T_{b,\perp}$ virtually unchanged: true $T_{b,\parallel}/T_{c,\parallel} = 1.50, 1.75, 2.00$ map to fitted $2.116$ ($1.41\times$), $2.805$ ($1.60\times$), and $3.468$ ($1.73\times$), respectively. Thus a true beam with $T_{b,\parallel}/T_{c,\parallel} \approx 1.75$ ($T_{b,\perp}/T_{b,\parallel} \approx 1.26$, matching $A_c = 1.3$) naturally appears in 1-second SPAN-I fits as the reported $T_{b,\parallel}/T_{c,\parallel} \approx 2.76$ ($A_b = 0.8$).

### 5. Pillar 4: Measurement Uncertainty Margins

Scanning the 4D dimensionless parameter space $(n_b/n_c, T_e/T_{c,\parallel}, T_{b,\parallel}/T_{c,\parallel}, V_D/v_{\mathrm{th},c\parallel})$ around the nominal Table 1 values under Maxwellian bi-Maxwellian dispersion yields:
- **Single-parameter thresholds:** $T_e/T_{c,\parallel} \ge 11.719$ ($\theta=0^\circ$, $+80.3\%$) or $11.200$ (oblique, $+72.3\%$); $n_b/n_c \ge 0.4579$ ($\theta=0^\circ$, $18.0\times$) or $0.2307$ (oblique, $9.1\times$); reducing $T_{b,\parallel}/T_{c,\parallel}$ alone down to $0.1$ never destabilizes the plasma ($\min\mathrm{Re}\,H = +0.0508$).
- **Joint uncertainty margins:** Simultaneous $L_\infty$ perturbation within $\pm\delta$ requires $\delta = 34.51\%$ (all four parameters free), or $\delta = 36.91\%$ (oblique) / $42.59\%$ (parallel) if $V_D$ is constrained within $\pm 10\%$; minimum 4D Euclidean $L_2$ shift is $\|\Delta p/p\|_2 = 58.13\%$ ($\Delta n_b/n_b = +16.5\%, \Delta T_e/T_e = +47.3\%, \Delta T_b/T_b = -23.7\%, \Delta V_D/V_D = -17.6\%$).
- **Systematic SPAN-I effects:** De-biasing the $1\,\mathrm{s}$ cadence smearing ($T_{b,\parallel}^{\mathrm{true}}/T_{c,\parallel} = 1.75, A_b = 1.26$) reduces the Maxwellian $L_\infty$ margin to $\delta = 24.93\%$ ($T_{e,\mathrm{crit}}/T_{c,\parallel} = 10.399$ oblique). Conversely, correcting PSP heat-shield obscuration of the slow proton core ($n_c + n_b = 1251\,\mathrm{cm}^{-3}$ vs total plasma density $\sim 2000\,\mathrm{cm}^{-3}$ reported in Mozer et al. 2021, giving true $n_b/n_c \approx 31/1969 = 0.0157$) *raises* the threshold to $T_{e,\mathrm{crit}}/T_{c,\parallel} = 12.921$.

## Verification

All calculations are independently reproduced by the self-contained script [`verify.py`](verify.py) (Python 3 standard library, `numpy`, `scipy` only; no network calls; runtime $\approx 4$–$14\,\mathrm{s}$, exit code `0`). Key internal checks asserted by `verify.py`:
- **Published benchmarks:** Reproduces all 5 single-Maxwellian $T_{\mathrm{eff}}$ cases of Afify et al. (2025, Table 3) to $\max|\Delta\omega/\omega_{pc}| = 3.3\times 10^{-4}$ and 6 representative runs of Afify et al. (2026, Table 2; electron rest-frame $\omega_r$ and $\gamma$) to $4.3\times 10^{-4}$.
- **Electromagnetic tensor identities:** Verifies $\mathbf{k}\cdot\boldsymbol{\chi}_e\cdot\mathbf{k} = H_e^{\mathrm{mag}}$ to $1.01\times 10^{-15}$ and Onsager symmetry ($|\chi_{xz}-\chi_{zx}|, |\chi_{yz}+\chi_{zy}|$) to $2.78\times 10^{-12}$.
- **Magnetized Schamel limit:** Verifies $H_e^{\mathrm{mag,Sch}}(\beta_{\mathrm{trap}}=1)$ reproduces magnetized Maxwellian $H_e^{\mathrm{mag}}$ to $2.79\times 10^{-17}$.
- **Fourier–Laplace quadrature:** Verifies 8th-order Gregory Fourier–Laplace $H_{\mathrm{ion}}(u)$ against analytic Faddeeva $Z(\zeta)$ to $1.20\times 10^{-5}$ with zero discrete grid-pole artifacts.
- Every numerical threshold, frequency, growth time, cadence-inflation factor, and uncertainty bound quoted in this document is directly printed and asserted by `verify.py`.

Verbatim output of `python3 verify.py`:
```text
==============================================================================
MODULE 1: PHYSICAL PARAMETERS & BENCHMARKS (AFIFY+ 2024, 2025, 2026)
==============================================================================
Table 1 exact ratios: nb/nc = 0.02541, VD/vth_c_par = 6.6311, Tb_par/Tc_par = 2.7625, Te/Tc_par = 6.5000
Derived scales: vth_c_par = 27.145 km/s, f_pc = 7318.8 Hz, f_ce = 5598.0 Hz, f_cp = 3.049 Hz
                lam_Dc = 0.5903 m, rho_e = 84.31 m (rho_e/lam_Dc = 142.82), beta_c_par = 0.0945, beta_e_par = 0.6297
Benchmark Afify+ (2025) Table 3 (5 cases): PASS (max |diff| = 0.00033)
Benchmark Afify+ (2026) Table 2 (6 runs, e-frame wr & gam): PASS (max |diff| = 0.00043)
Baseline (theta=0, Table 1): |Im H_b|_max = 0.00699 < Im H_e(u=4.97) = 0.00869 -> strictly monotonic Im H > 0

==============================================================================
MODULE 2: PILLAR 1 — OBLIQUE PROPAGATION, MAGNETIZATION & FULL 3x3 EM
==============================================================================
Exact proton bump cutoff angle: theta_max = 47.701 deg (strictly monotonic for theta > theta_max)
Universal Boltzmann bound (ZERO electron Landau damping):
  theta = 0 deg: Te_eff/Tc_par >= 10.1504 | global min over all theta: 9.8986 at theta = 27.04 deg (obs = 6.50)
Unmagnetized Maxwellian Te_crit/Tc_par (exact ratios): th=0 -> 11.719, th=27.5 -> 11.200, th=45 -> 16.662
Unmagnetized Maxwellian Te_crit/Tc_par (Table 1 rounded 0.025, 2.75, 6.63): th=0 -> 11.764, th=27.5 -> 11.237
Magnetized electrons (B0=200 nT, k*lam_Dc=0.015, th=30 deg): Te_crit/Tc_par = 11.242
Full 3x3 EM tensor checks: |k.chi_e.k - H_e| = 1.01e-15, Onsager err = 2.78e-12
  EM vs ES shift at k=0.02, th=30: Te=12 -> |dw|=6.63e-07; Te=6.5 -> |dw|=8.40e-07

==============================================================================
MODULE 3: PILLAR 2 — NON-MAXWELLIAN ELECTRONS, PROTONS & ALPHAS
==============================================================================
Kappa electrons (1D standard kappa, Afify+ 2025 Eq. 1):
  kappa=3.0: Te_eff/Te = 0.6000 (Te_eff/Tc_par = 3.900), e-Landau slope ratio = 2.457x Maxw (strictly stabilizing)
  kappa=5.0: Te_eff/Te = 0.7778 (Te_eff/Tc_par = 5.056), e-Landau slope ratio = 1.576x Maxw (strictly stabilizing)
  kappa=7.0: Te_eff/Te = 0.8462 (Te_eff/Tc_par = 5.500), e-Landau slope ratio = 1.357x Maxw (strictly stabilizing)
Core-strahl thresholds at Table 1 (V_es=0, optimal th=27 deg):
  Tes/Tec=3 -> n_es/n_e >= 64.24%; Tes/Tec=5 -> >= 54.24%; Tes->inf -> >= 44.59% (th=0: 47.71%; zero-damping bound: 34.33%)
Sunward Forslund test (V_es=+6910 km/s): n_es=5% (V_ec=-359 km/s) stable (Re H=+0.0143); n_es=7% (V_ec=-515 km/s) sunward-unstable (Re H=-0.0088)
3D isotropic flat-top Te_crit/Tc_par (th=27 deg): s=4 -> 7.971, Dum s=5 -> 7.514, spherical waterbag (Te_eff/Te=5/3, damp ratio=0.3363) -> 6.488
1D field-aligned flat-top electrons (th=0, Table 1): UNSTABLE for s >= 2.7183 (Te_eff/Tc_par = 10.365)
Non-Maxwellian protons (fixed Tb/Tc=2.76, Maxw-e, th=0): super-Gaussian beam s_b=10 -> STABLE (min Re H=+0.03191); kappa beam kb=3 -> STABLE (min Re H=+0.10672)
Alpha particles check (n_a/n_c=0.05, Ta/Tc=4, Va=4): strictly stable (min Re H = +0.01684)

==============================================================================
MODULE 4: PILLAR 3A — SMOOTH FLUID / CGL LF MODULATION (NO TRAPPING)
==============================================================================
1D passing-fluid crest (+7 V, v_LF=120 km/s, isothermal-p): STABLE (min Re H = +0.08368)
CGL slow-mode trough (dn/n=-0.13, dB/B=+0.13, th=30 deg):   STABLE (min Re H = +0.03444)

==============================================================================
MODULE 5: PILLAR 3B — EXACT MAGNETIZED SCHAMEL TRAPPED ELECTRONS (7 V LF WAVE)
==============================================================================
Verify H_e_mag_schamel (beta_trap=1) vs magnetized Maxwellian: err = 2.79e-17
Closed-form Schamel crest boost (14 eV / 50 eV = 0.28): Te_eff/Te = 1.9934 (Te_eff/Tc_par = 12.96)
Critical LF potential (beta_trap=0, Table 1 protons): delta_phi_crit = 3.710 V (< 7.0 V measured)
At 7.0 V: unstable for phi > -1.32 V -> duty cycle = 56.0% (374 ms of 667 ms)
Critical Schamel trapping parameter at crest (+7 V): beta_trap <= 0.1837
Magnetized Schamel complex roots at crest (phi=+7 V, beta_trap=0, UNMODULATED Table 1 protons):
  th= 0 deg, k*lam=0.070 (lam= 53.0m): f0=1985.6Hz, fsc=5760.3Hz, gam/wpc=0.002323 (tau=  9.4ms), vph=105.2 km/s
  th= 0 deg, k*lam=0.010 (lam=370.9m): f0= 289.0Hz, fsc= 828.2Hz, gam/wpc=0.000497 (tau= 43.8ms), vph=107.2 km/s
  th= 0 deg, k*lam=0.015 (lam=247.3m): f0= 433.3Hz, fsc=1242.1Hz, gam/wpc=0.000739 (tau= 29.4ms), vph=107.1 km/s
  th=10 deg, k*lam=0.015 (lam=247.3m): f0= 424.5Hz, fsc=1221.1Hz, gam/wpc=0.000501 (tau= 43.4ms), vph=105.0 km/s
  th=15 deg, k*lam=0.015 (lam=247.3m): f0= 415.2Hz, fsc=1196.5Hz, gam/wpc=0.000227 (tau= 95.8ms), vph=102.7 km/s
  th=20 deg, k*lam=0.010 (lam=370.9m): f0= 249.8Hz, fsc= 756.5Hz, gam/wpc=0.000227 (tau= 95.9ms), vph= 92.6 km/s

==============================================================================
MODULE 6: PILLAR 3C — EXACT VLASOV PROTON LF MODULATION & SPAN-I 1s SMEARING
==============================================================================
Verify 8th-order Gregory Fourier-Laplace H_ion(3.7): err = 1.20e-05
Coarse-grained LF Vlasov (sigma_v=0.30) CREST  (+7V): Maxw-e -> STABLE (Re H=+1.0000) | Schamel-e -> UNSTABLE (Re H=-0.0127)
Coarse-grained LF Vlasov (sigma_v=0.30) TROUGH (-7V): Maxw-e -> STABLE (Re H=+1.0000) | Schamel-e -> STABLE (Re H=+0.0333)
SPAN-I 1-second cadence averaging over 7 V, 1.5 Hz LF wave (v_LF = 120 km/s):
  True Tb/Tc=1.50 -> 1s-averaged fit: Tb/Tc=2.116 (1.41x inflation), nb/nc=0.0263, VD/vtc=6.56
  True Tb/Tc=1.75 -> 1s-averaged fit: Tb/Tc=2.805 (1.60x inflation), nb/nc=0.0275, VD/vtc=6.48
  True Tb/Tc=2.00 -> 1s-averaged fit: Tb/Tc=3.468 (1.73x inflation), nb/nc=0.0283, VD/vtc=6.40

==============================================================================
MODULE 7: PILLAR 4 — MEASUREMENT UNCERTAINTY MARGINS (MAXWELLIAN MODEL)
==============================================================================
Single-parameter thresholds:
  Te/Tc_par alone: 11.719 (th=0, +80.3%) / 11.200 (oblique, +72.3%)
  nb/nc alone    : 0.4579 (th=0, 18.0x) / 0.2307 (oblique, 9.1x)
  Tb/Tc alone    : STABLE even at Tb/Tc = 0.1 (min Re H = +0.0508)
Joint margins (all 4 params):
  L_inf (unconstrained VD) : delta = 34.51%
  L_inf (VD capped +-10%)  : delta = 36.91% (oblique) / 42.59% (parallel)
  L_2 (4D Euclidean norm)  : ||dp/p||_2 = 58.13% (d_nb=+16.5%, d_Te=+47.3%, d_Tb=-23.7%, d_VD=-17.6%)
  Cadence-debiased (1.75)  : L_inf delta = 24.93% (oblique Te_crit = 10.399)
TPS FOV core-obscuration check (true nb/nc = 31/1969 = 0.0157): Te_crit(27.5 deg) = 12.921 (MORE stable)

==============================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in 4.0 s!
==============================================================================
```

## Sources

1. **Afify, M. S., Dreher, J., Schoeffler, K., Micera, A., & Innocenti, M. E. (2024)**, *Electrostatic Bursts Generated by the Ion-Ion Acoustic Instability with Solar Wind Plasma Parameters*, The Astrophysical Journal, `arXiv:2407.10541`, https://arxiv.org/abs/2407.10541
2. **Afify, M. S., Dreher, J., O'Neill, S., & Innocenti, M. E. (2025)**, *Impact of nonthermal electron distributions on the triggering of the ion-ion acoustic instability near the Sun: Kinetic simulations*, `arXiv:2509.18032`, https://arxiv.org/abs/2509.18032
3. **Afify, M. S., Klein, K. G., Martinović, M. M., & Innocenti, M. E. (2026)**, *Velocity-Space Signatures of Energy Transfer for Ion-Acoustic Instabilities*, Astronomy & Astrophysics, `arXiv:2601.08329`, https://arxiv.org/abs/2601.08329
4. **Mozer, F. S., Vasko, I. Y., & Verniero, J. L. (2021)**, *Triggered Ion Acoustic Waves in the Solar Wind*, The Astrophysical Journal Letters, 919, L2, DOI: `10.3847/2041-8213/ac2259`, `arXiv:2108.07802`, https://arxiv.org/abs/2108.07802
5. **Mozer, F. S., Bale, S. D., Cattell, C. A., Halekas, J., Vasko, I. Y., Verniero, J. L., & Kellogg, P. J. (2022)**, *Core Electron Heating by Triggered Ion Acoustic Waves in the Solar Wind*, The Astrophysical Journal Letters, 927, L15, DOI: `10.3847/2041-8213/ac5520`, `arXiv:2202.10345`, https://arxiv.org/abs/2202.10345
6. **Mozer, F. S., Bale, S. D., Kellogg, P. J., Romeo, O., Vasko, I. Y., & Verniero, J. L. (2023)**, *Arguments for the physical nature of the triggered ion-acoustic waves observed on the Parker Solar Probe*, Physics of Plasmas, 30, 062111, DOI: `10.1063/5.0151423`, `arXiv:2305.17876`, https://arxiv.org/abs/2305.17876
7. **Mozer, F. S., Agapitov, O. V., Choi, K.-E., & Sydora, R. (2025a)**, *Parallel Electric Fields and Electron Heating Observed in the Young Solar Wind*, The Astrophysical Journal, 981, 82, DOI: `10.3847/1538-4357/adb582`, `arXiv:2501.08311`, https://arxiv.org/abs/2501.08311
8. **Mozer, F. S., Agapitov, O. V., Romeo, O., Roytershteyn, V., & Voshchepynets, A. (2025b)**, *On the origin of the dominant waves in the extended solar corona*, `arXiv:2509.09016`, https://arxiv.org/abs/2509.09016
9. **Halekas, J. S., Whittlesey, P., Larson, D. E., et al. (2020)**, *Electrons in the Young Solar Wind: First Results from the Parker Solar Probe*, The Astrophysical Journal Supplement Series, 246, 22, DOI: `10.3847/1538-4365/ab4cec`, `arXiv:1912.02216`, https://arxiv.org/abs/1912.02216
10. **Whittlesey, P. L., Larson, D. E., Kasper, J. C., et al. (2020)**, *The Solar Probe ANalyzers—Electrons on the Parker Solar Probe*, The Astrophysical Journal Supplement Series, 246, 74, DOI: `10.3847/1538-4365/ab7370`, `arXiv:2002.04080`, https://arxiv.org/abs/2002.04080
11. **Verniero, J. L., Larson, D. E., Livi, R., et al. (2020)**, *Parker Solar Probe Observations of Proton Beams Simultaneous with Ion-scale Waves*, The Astrophysical Journal Supplement Series, 248, 5, `arXiv:2004.03009`, https://arxiv.org/abs/2004.03009
12. **Klein, K. G., Verniero, J. L., Alterman, B., Bale, S., Case, A., & Kasper, J. C. (2021)**, *Inferred Linear Stability of Parker Solar Probe Observations using One- and Two-Component Proton Distributions*, The Astrophysical Journal, 909, 7, DOI: `10.3847/1538-4357/abd7a0`, `arXiv:2101.10937`, https://arxiv.org/abs/2101.10937
13. **Malaspina, D. M., Ergun, R. E., Cairns, I. H., et al. (2024)**, *Frequency Dispersed Ion Acoustic Waves in the Near Sun Solar Wind: Signatures of Impulsive Ion Beams*, `arXiv:2404.14559`, https://arxiv.org/abs/2404.14559
14. **Sasli, A., Seebaluck, K., Colpitts, C., & Coughlin, M. (2026)**, *EMBER: Machine-Learning Detection of Modulated Ion Acoustic Waves and Associated Core-Electron Heating in the Solar Wind with Parker Solar Probe*, `arXiv:2605.00162`, https://arxiv.org/abs/2605.00162
15. **Physics Commons GitHub Challenge #13803 (2026)**, https://github.com/OpenRSI-Foundation/physics-commons/issues/13803

## Comparison with known results

- **Afify et al. (2024, `arXiv:2407.10541`)** evaluated 1D parallel ($\theta = 0^\circ$) unmagnetized Maxwellian Vlasov–Poisson stability, found the Mozer et al. (2021) parameters stable, and ran simulations only at adjusted parameters ($T_e/T_c = 10, V_D/v_{\mathrm{th},c} = 5, T_b/T_c \in \{1, 1.5\}$), leaving oblique propagation, anisotropies, non-Maxwellian VDFs, and low-frequency coupling open. We directly evaluate the reported Table 1 parameters (including both measured anisotropies $A_c = 1.3, A_b = 0.8$), establish the $\theta_{\max} = 47.701^\circ$ proton bump cutoff and universal $T_{e,\mathrm{eff}}/T_{c,\parallel} \ge 9.8986$ zero-damping bound, and show that neither obliquity, electron magnetization, nor $3\times 3$ electromagnetic coupling closes the stability gap.
- **Afify et al. (2025, `arXiv:2509.18032`)** and **GitHub challenge #13803 (partly upheld):** Afify et al. (2025) tested $\kappa$ and core–strahl electrons only at modified proton parameters ($n_b/n_c = 0.05, T_b/T_c = 1.0, V_D/v_{\mathrm{th},c} = 5$, $T_{ec}/T_c = 7$ or $10$), where Fig. 6 showed growth down to $n_{es}/n_c = 0.05$, and explicitly left open whether a denser near-Sun strahl at $20\,R_\odot$ could trigger IIAI in Mozer et al. (2021). Evaluating the actual Table 1 parameters across all angles settles this open question quantitatively: even with zero strahl drift and $T_{es} \to \infty$, core–strahl electrons require $n_{es}/n_e \ge 44.59\%$ ($64.24\%$ at $T_{es}/T_{ec} = 3$), and realistic anti-sunward strahl drift stabilizes anti-sunward IIAI further.
- **Mozer et al. (2021, `arXiv:2108.07802`)** conjectured that oblique propagation near $\theta \sim 45^\circ$ would maximize IIAI growth because $V_D \approx 180\,\mathrm{km/s} > c_{ia} \approx 120\,\mathrm{km/s}$. Our calculation refutes $\theta \sim 45^\circ$ for the reported anisotropic protons ($T_{e,\mathrm{crit}}/T_{c,\parallel} = 16.662$ at $45^\circ$, and the proton bump disappears altogether at $47.701^\circ$), while showing that oblique propagation is instead favored at $\theta \sim 15^\circ$–$20^\circ$ once LF-trapped Schamel electrons are included, where electron FLR screening selects wavelengths $\lambda \sim 250$–$370\,\mathrm{m}$ matching observations.
- **Mozer et al. (2025b, `arXiv:2509.09016`)** presented a qualitative 1D PIC simulation at modified isotropic parameters ($n_b/n_e = 0.11, T_c/T_e = 0.35, T_b/T_e = 2.6, m_i/m_e = 900$) emphasizing LF reshaping of the proton VDF. Our quantitative analysis at the reported Jan 19, 2021 parameters and measured $\delta\varphi_{\mathrm{LF}} = 7\,\mathrm{V}$ reveals that while collisionless proton phase-space filamentation does not survive modest velocity coarse-graining with Maxwellian electrons, **kinetic electron trapping (Schamel-type flat-top electrons) in the same measured $7\,\mathrm{V}$ LF potential** provides a robust, phase-locked linear IIAI trigger ($\delta\varphi_{\mathrm{LF,crit}} = 3.71\,\mathrm{V}$, $56\%$ duty cycle), while LF proton modulation simultaneously accounts for the reported $T_{b,\parallel}/T_{c,\parallel} = 2.75$ ($A_b = 0.8$) via $1\,\mathrm{s}$ SPAN-I cadence smearing.
- **Afify et al. (2026, `arXiv:2601.08329`)** studied single-spacecraft Field-Particle Correlation signatures at modified parameters ($T_b/T_c = 1.0$, $n_b/n_c = 0.05$–$0.3$) and noted that SPAN-I's $0.87\,\mathrm{s}$ cadence cannot resolve $\sim 10\,\mathrm{ms}$ IIAI dynamics; our cadence-averaging analysis extends this insight by showing that SPAN-I's $\sim 1\,\mathrm{s}$ integration also smears the $1.5\,\mathrm{Hz}$ LF-wave proton modulation itself, inflating the apparent parallel beam temperature by $1.4$–$1.7\times$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-120 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
