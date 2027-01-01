# Electrical Conductivity and Electric-Field Noise Suitability of Indium Tin Oxide Shields over Ion-Trap Optical Apertures (PC-3346)

## Result

We establish quantitative, coupled optical, electrostatic, RF-impedance, and fluctuational-electrodynamic bounds for grounded indium tin oxide (ITO) films shielding micron-scale buried-photonic apertures ($a = 10\text{--}50\,\mu\text{m}$ over $t_{\rm ox} = 10\,\mu\text{m}$ $\text{SiO}_2$ cladding, ion heights $h = 30\text{--}100\,\mu\text{m}$, secular frequencies $f = 0.5\text{--}5\text{ MHz}$, temperatures $T = 6.5\text{ K}$, $7.0\text{ K}$, and $300\text{ K}$) across the four primary trapped-ion quantum-information species ($^{171}\text{Yb}^+$, $^{40}\text{Ca}^+$, $^{88}\text{Sr}^+$, $^{137}\text{Ba}^+$) and the deep-UV boundary ($^{9}\text{Be}^+$, $313\text{ nm}$). All material parameters are anchored directly to published ellipsometry ($191.5\text{--}1688.7\text{ nm}$; Minenkov *et al.*, 2024), ion-beam-sputtered (IBS) ITO+AR measurements (Jansson *et al.*, `arXiv:2411.10361`), RF-sputtered ITO resistivity measurements (Eltony *et al.*, `arXiv:1212.1443`), and $\text{SiO}_2$ MHz dielectric-loss measurements at both $300\text{ K}$ and $6.5\text{ K}$ ($\varepsilon_r = 3.9$, $\tan\delta = 1.3\times 10^{-3}$; Teller *et al.*, `arXiv:2103.13846`; Bruff *et al.*, `arXiv:2506.15057`).

Our main quantitative findings are:

1. **Multilayer thermal electric-field noise and screening crossover:** Within continuum fluctuational electrodynamics (verified to $<10^{-5}$ against full retarded 4-layer Maxwell Sommerfeld integrals for $R_\square \le 10^6\,\Omega/\square$), a thin ITO sheet of sheet resistance $R_\square$ over $\text{SiO}_2$ ($t_{\rm ox}$) and a metal ground plane produces an additive reflection loss
   $$\operatorname{Im} R_p(k,\omega) = \frac{2\big[C_{\rm ITO}(k,\omega) + B_{\rm ox}(k)\big]}{A(k)^2 + \big[C_{\rm ITO}(k,\omega) + B_{\rm ox}(k)\big]^2},$$
   with $A(k) = 1 + \varepsilon_r\coth(kt_{\rm ox})$, $B_{\rm ox}(k) = \varepsilon_r\tan\delta\coth(kt_{\rm ox})$, and $C_{\rm ITO}(k,\omega) = k/(\varepsilon_0\omega R_\square)$. At $h=50\,\mu\text{m}$, $t_{\rm ox}=10\,\mu\text{m}$, $f=1\text{ MHz}$, an $R_\square = 115\,\Omega/\square$ film suppresses buried $\text{SiO}_2$ dielectric-loss noise by **$92.1\text{ dB}$** (screening cutoff $f_{\rm scr} = 38.95\text{ GHz}$). Conversely, an over-resistive ITO film ($R_\square > R_{\square,\rm break} = 2.86\times 10^4\,\Omega/\square$ for an infinite sheet; good-shield approximation $2.85\times 10^4\,\Omega/\square$) *increases* thermal noise above bare $\text{SiO}_2$, peaking at **$317.1\times$ above bare $\text{SiO}_2$** at $R_\square^{\rm peak} = 5.25\times 10^7\,\Omega/\square$.

2. **Grounded-rim finite-aperture Johnson-Nyquist theorem and contact-resistance hazard:** For a circular ITO patch of radius $a$ grounded along its perimeter to a low-resistance metal electrode, solving the 2D Dirichlet Joule-dissipation problem yields closed-form geometric suppression factors relative to an infinite ITO sheet ($S_{E,\perp}^\infty = 2 S_{E,\parallel}^\infty = k_B T R_\square/(2\pi h^2)$):
   $$F_\perp^{\rm JN}(u) = \frac{u^4}{(1+u^2)^2}, \qquad F_\parallel^{\rm JN}(u) = \frac{(T-1)^3(T^2+4T+1)}{T^4(T+1)}, \qquad u = \frac{a}{h},\; T = \sqrt{1+u^2}.$$
   At $a=15\,\mu\text{m}, h=50\,\mu\text{m}$ ($u=0.30$), finite-aperture shunting reduces ITO Johnson-Nyquist noise by **$146.7\times$** ($\perp$) and **$4{,}540\times$** ($\parallel$), whereas any unshunted perimeter contact resistance $R_c$ at the ITO-to-electrode step edge adds monopole-like noise amplified by $S_{E,\perp}^{\rm contact}/S_{E,\perp}^{\rm sheet} = 8\pi (R_c/R_\square) h^2/(a^2+h^2) = 23.06\,R_c/R_\square$. Moreover, in the small-aperture regime the grounded-rim Johnson-Nyquist noise of an arbitrary planar aperture $\Omega$ is strictly proportional to its Dirichlet torsional rigidity $P(\Omega)$; by the classical Saint-Venant isoperimetric inequality $P(\Omega) \le A^2/(2\pi)$, the equal-area circular disk ($a_{\rm eq} = \sqrt{A/\pi}$) is a **strict conservative upper bound** for every non-circular aperture shape, and exact 2D spectral Dirichlet Poisson solves verify that real square apertures ($20\times 20\,\mu\text{m}^2$ at $h=55\,\mu\text{m}$ in `2001.05052`, $30\times 30\,\mu\text{m}^2$ at $h=50\,\mu\text{m}$ in `2505.01412`, and $50\times 50\,\mu\text{m}^2$ at $h=50\,\mu\text{m}$) have $8.8\text{--}11.6\%$ *lower* Johnson-Nyquist noise than their equal-area circular disks (exact ratios $0.884\text{--}0.912$, approaching $P(\square)/P(\circ) = 0.88327$ as $L/h \to 0$).

3. **Exact epsilon-near-zero (ENZ) carrier-density bounds and coupled Pareto feasibility window:** Requiring simultaneously (i) optical transmittance $T \ge 80\%$ across all control/readout wavelengths (bounded rigorously by $T_{\rm AR,max} = Y_0/\operatorname{Re}(\alpha\beta^*)$ for any passive lossless underlying AR stack), (ii) thermal motional heating $\dot{\bar{n}}_\perp \le 4\text{ quanta/s}$ at $1\text{ MHz}$ ($\epsilon_h = \dot{\bar{n}}\tau_g/2 \le 10^{-4}$ for $\tau_g = 50\,\mu\text{s}$), (iii) RF phase lag $\Delta\phi_{\rm RF} = \Omega_{\rm RF}\tau_{\rm RC} \le 10^{-3}\text{ rad}$ at $16\text{ MHz}$, and (iv) photocharging stray field $E_z^{\rm stray}(I_{\rm ph}=100\text{ nA}) \le 1\text{ V/m}$ ($a=15\,\mu\text{m}, t_{\rm ox}=10\,\mu\text{m}$):
   - **Exact ENZ condition ($\operatorname{Re}\varepsilon_{\rm ITO}(\lambda_{\rm ENZ}) = 0$):** At nominal effective mass $m^* = 0.35\,m_e$, pushing the ENZ crossover beyond $2000\text{ nm}$ requires **$n_e < 3.86\times 10^{20}\ \text{cm}^{-3}$** (exact $3.857\times 10^{20}\ \text{cm}^{-3}$, annealed ITO, $\mu = 38.9\ \text{cm}^2/(\text{V}\cdot\text{s})$) or **$n_e < 4.19\times 10^{20}\ \text{cm}^{-3}$** (exact $4.193\times 10^{20}\ \text{cm}^{-3}$, low-$T$ IBS ITO, $\mu = 29.7\ \text{cm}^2/(\text{V}\cdot\text{s})$), scaling linearly with $m^*$ ($3.33\text{--}4.39\times 10^{20}\ \text{cm}^{-3}$ annealed and $3.63\text{--}4.76\times 10^{20}\ \text{cm}^{-3}$ IBS across $m^* = 0.30\text{--}0.40\,m_e$). By contrast, $n_e = 6.0\times 10^{20}\ \text{cm}^{-3}$ already places $\lambda_{\rm ENZ}$ at **$1600.5\text{ nm}$** (annealed) to **$1666.0\text{ nm}$** (IBS)—below both $2000\text{ nm}$ and the $1762\text{ nm}$ $^{137}\text{Ba}^+$ line (which requires $n_e < 4.96\times 10^{20}\ \text{cm}^{-3}$ annealed / $5.37\times 10^{20}\ \text{cm}^{-3}$ IBS for $\lambda_{\rm ENZ} > 1762\text{ nm}$).
   - **Full-chip ITO ($a \gg h$)** **fails** at $300\text{ K}$ for all ion species ($R_\square \le 0.1\text{--}0.4\,\Omega/\square$ required) and **fails** even at $6.5\text{ K}$, $h=50\,\mu\text{m}$ for $^{40}\text{Ca}^+$ ($R_\square \le 4.8\,\Omega/\square$), $^{9}\text{Be}^+$ ($R_\square \le 1.1\,\Omega/\square$), and $^{137}\text{Ba}^+$ $1762\text{ nm}$ ($R_\square \le 16.4\,\Omega/\square$ forces thick high-$n_e$ ITO into the Drude plasma wall, limiting $T_{\rm AR,max}(1762\text{ nm}) \le 70.7\%$ annealed / $56.5\%$ IBS across $d \in [15,120]\text{ nm}$, and $68.3\%$ at Minenkov's $110\text{ nm}$, $15.1\,\Omega/\square$ point).
   - **Grounded-rim finite aperture ($a=15\,\mu\text{m}$) at $h=30\,\mu\text{m}, T=300\text{ K}$** **fails** for all species ($R_\square \le 0.9\text{--}4.0\,\Omega/\square$).
   - **Grounded-rim finite aperture at $h=50\,\mu\text{m}, T=300\text{ K}$** leaves only a tight high-conductivity pincer ($R_\square \le 15.2\,\Omega/\square$ for $^{40}\text{Ca}^+$, $33.5\,\Omega/\square$ for $^{88}\text{Sr}^+$, $52.2\,\Omega/\square$ for $^{137}\text{Ba}^+$, $65.2\,\Omega/\square$ for $^{171}\text{Yb}^+$; **fails** for $^{9}\text{Be}^+$ and for as-deposited IBS ITO fixed at Jansson's $\rho = 6.0\times 10^{-6}\,\Omega\cdot\text{m}$, $n_e = 3.5\times 10^{20}\ \text{cm}^{-3}$ unless the gate-error budget is relaxed to $\epsilon_h \le 10^{-3}$).
   - **Grounded-rim finite aperture at $T=6.5\text{ K}, h=50\,\mu\text{m}$ (or $T=300\text{ K}, h=100\,\mu\text{m}$)** opens a **broad viable window** ($R_\square \le 703.6\text{--}3009.7\,\Omega/\square$ at $6.5\text{ K}$, $h=50\,\mu\text{m}$). Within the exact $\lambda_{\rm ENZ} > 2000\text{ nm}$ density sub-window ($n_e \in [2.0, 3.85]\times 10^{20}\ \text{cm}^{-3}$ annealed, $R_\square = 82\text{--}535\,\Omega/\square$; or $n_e \in [2.0, 4.19]\times 10^{20}\ \text{cm}^{-3}$ low-$T$ IBS, $R_\square = 98\text{--}701\,\Omega/\square$), thin films ($d = 15\text{--}51\text{ nm}$) simultaneously achieve $\lambda_{\rm ENZ} > 2000\text{ nm}$, $T_{\rm AR,max} = 93.7\text{--}99.6\%$ (annealed) and $82.8\text{--}99.4\%$ (IBS) across $370\text{--}1762\text{ nm}$ ($92.0\text{--}99.6\%$ and $82.8\text{--}99.4\%$ through $2000\text{ nm}$), **$77.3\text{--}94.9\text{ dB}$** $\text{SiO}_2$ screening, $\Delta\phi_{\rm RF} < 10^{-5}\text{ rad}$, and $E_z^{\rm stray} < 5\times 10^{-3}\text{ V/m}$.

4. **Finite-aperture bare-$\text{SiO}_2$ anisotropy, split-gap limits, and parametric experimental trap audits:** Axisymmetric and 3D Fourier-decomposed finite-element FDT simulations show that a bare $a=15\,\mu\text{m}$ aperture over $10\,\mu\text{m}$ $\text{SiO}_2$ at $h=50\,\mu\text{m}$ exhibits strong directional anisotropy ($S_{E,\perp}/S_{E,\parallel} = 35.3\times$, scaling as $a^3/h^6$ vs $a^5/h^8$ for $a \ll h$), producing $4{,}139\text{ q/s}$ ($\perp$) and $117\text{ q/s}$ ($\parallel$) for $^{40}\text{Ca}^+$ even at $6.5\text{ K}$ ($1\text{ MHz}$). Applying these solvers to published trap architectures:
   - **Knollmann *et al.* (`arXiv:2505.01412`, parametric central split-ITO gap bound):** Using their published $h=50\,\mu\text{m}$, $t_{\rm ox}=10\,\mu\text{m}$, and $^{88}\text{Sr}^+$ (with gap width $g$, secular frequency, and temperature not reported in `2505.01412` and treated parametrically at $1\text{ MHz}$, $6.5\text{ K}$ and $300\text{ K}$), an on-axis central gap of width $g$ directly beneath the ion leaks dielectric noise scaling as $g^2$ along the axial ($y$) and normal ($z$) modes ($67.2\text{ q/s}$ axial, $184.1\text{ q/s}$ normal for $g=5\,\mu\text{m}$ at $6.5\text{ K}$), restricting any central split gap to **$g \le 0.83\,\mu\text{m}$ at $6.5\text{ K}$** (and **$g \le 0.12\,\mu\text{m}$ at $300\text{ K}$**) for $\dot{\bar{n}}_z \le 4\text{ q/s}$.
   - **Niffenegger *et al.* (`arXiv:2001.05052`, parametric and illustrative audit of $640 \pm 200\text{ q/s}$ at $1.4\text{ MHz}$, $T \approx 7\text{ K}$):** Separating directly reported chip parameters ($^{88}\text{Sr}^+$, $h=55\,\mu\text{m}$, $t_{\rm ox}=10\,\mu\text{m}$ PECVD $\text{SiO}_2$, four $20\times 20\,\mu\text{m}^2$ apertures, $d=20\text{ nm}$ ITO, $T\approx 7\text{ K}$) from quantities **not** reported in `2001.05052` or its cited MIT Lincoln Lab companion papers (`1205.6379`, `1406.3643`, `1412.5119`, `1510.05618`)—namely ITO sheet resistance $R_\square$, inter-electrode gap widths $g$, lateral gap positions $(x_{\rm in}, x_{\rm out})$, and PECVD $\text{SiO}_2$ loss tangent $\tan\delta$:
     - *ITO Johnson-Nyquist scan:* Across realistic $20\text{ nm}$ ITO sheet resistances $R_\square = 83\text{--}3000\,\Omega/\square$ (spanning annealed Minenkov $83\,\Omega/\square$, IBS Jansson $300\,\Omega/\square$, and RF-sputtered Eltony $500\text{--}1000\,\Omega/\square$ up to $3000\,\Omega/\square$), grounded-rim ITO Johnson-Nyquist noise at $7.0\text{ K}$ ($6.5\text{ K} = 0.929\times$) is strictly ruled out: only $2.5\times 10^{-4}\text{--}9.1\times 10^{-3}\text{ q/s}$ centered axial, $0.0065\text{--}0.24\text{ q/s}$ worst-case off-center axial ($u_0=0.5$, relevant to the two $\pm y$-displaced apertures), and $0.033\text{--}1.18\text{ q/s}$ perpendicular per patch ($10.0\text{--}361.5\text{ q/s}$ even for an unshunted infinite sheet; reaching $640\text{ q/s}$ thermally would require an infinite sheet of $R_\square = 5{,}312\,\Omega/\square$ or an extreme contact resistance $R_c = 3.24\times 10^5\,\Omega$).
     - *Illustrative 4-gap dielectric-loss sensitivity scan:* Because narrow off-axis gaps couple to the axial mode as $g^2 h^2/(x_{\rm gap}^2 + h^2)^{7/2}$ (with the inner gap pair producing $>95\%$ of the 4-gap axial total), the predicted dielectric-loss contribution depends strongly on the unstated electrode layout. For $g = 5\,\mu\text{m}$ at fused-silica $\tan\delta = 1.3\times 10^{-3}$ ($T=7.0\text{ K}$ [$6.5\text{ K}$]), moving the inner gap edge outward from $x_{\rm in} = 20\,\mu\text{m}$ to $75\,\mu\text{m}$ lowers the axial rate by $>25\times$: from $28.6$ [$26.6$] q/s and $22.0$ [$20.4$] q/s (close-in layout $x_{\rm in}=25\,\mu\text{m}, x_{\rm out}=115\,\mu\text{m}$) to $9.5$ [$8.9$] q/s ($x_{\rm in}=40\,\mu\text{m}$), **$5.09$ [$4.73$] q/s** ($x_{\rm in}=50\,\mu\text{m}$), **$3.70$ [$3.44$] q/s** ($x_{\rm in}=55\,\mu\text{m}$, below $5\text{ q/s}$), and **$1.07$ [$1.00$] q/s** ($x_{\rm in}=75\,\mu\text{m}$). Higher values ($22.0\text{--}76.9\text{ q/s}$ at $7.0\text{ K}$ [$20.4\text{--}71.4\text{ q/s}$ at $6.5\text{ K}$] for $\tan\delta = 1.3\times 10^{-3}$, scaling to $\sim 85\text{--}592\text{ q/s}$ [$78\text{--}550\text{ q/s}$ at $6.5\text{ K}$] for PECVD $\tan\delta = 5\times 10^{-3}\text{--}10^{-2}$) occur *only* for illustrative close-in layouts ($x_{\rm in} \approx 25\,\mu\text{m}$) with wide $g = 5\text{--}10\,\mu\text{m}$ gaps; wider center electrodes ($x_{\rm in} = 40\text{--}55\,\mu\text{m}$) with $g = 3\text{--}5\,\mu\text{m}$ give only $1.4\text{--}9.5\text{ q/s}$ at $\tan\delta = 1.3\times 10^{-3}$ ($10\text{--}73\text{ q/s}$ at $\tan\delta = 10^{-2}$). Without the unstated real gap dimensions and cryogenic PECVD $\tan\delta$, exposed-gap dielectric loss cannot be uniquely assigned as the cause of $640 \pm 200\text{ q/s}$, leaving an overall upper bound $S_E^{\rm ITO,anom}(1.4\text{ MHz}, 7\text{ K}) \le 1.35\times 10^{-11}\,\text{V}^2\text{m}^{-2}\text{Hz}^{-1}$ on non-thermal anomalous surface noise.
   - **Du *et al.* (`arXiv:2503.20387`, $16\text{ MHz}$ RF phase-shift threshold):** Using their published $w_a = 80\,\mu\text{m}$ (modeled via equivalent circular radius $a_{\rm eff} = w_a/\sqrt{\pi} = 45.1\,\mu\text{m}$), $t_d = 10\,\mu\text{m}$ $\text{SiO}_2$, $t_{\rm TCO} = 50\text{ nm}$, and $f_{\rm RF} = 16\text{ MHz}$, our Bessel-mode RC model gives $\tau_{\rm RC} = R_\square \varepsilon_0\varepsilon_r a_{\rm eff}^2/(j_{0,1}^2 t_{\rm ox}) = 2.43\text{ ns}$ and $\Delta\phi_{\rm RF} = 0.244\text{ rad}$ at $\sigma = 10\text{ S/m}$ ($R_\square = 2\times 10^6\,\Omega/\square$), quantitatively explaining their empirical $\sigma \sim 1\text{--}10\text{ S/m}$ onset of uncompensable RF phase-shift micromotion.

---

## Claim

partial result

---

## Which open part

PC-3346 (posed in Brown, Chiaverini, Sage, and Häffner, *Nature Reviews Materials* **6**, 892–905, 2021, `arXiv:2009.00568`) asks whether ITO coatings over buried-photonic apertures in surface-electrode Paul traps have sufficiently high conductivity and low electric-field noise across $\sim 300\text{--}2000\text{ nm}$ to meet trapped-ion QIP budgets, and how a matched bare-vs-ITO aperture measurement separates the film contribution from remaining exposed dielectric.

Prior progress settled narrow pieces: Jansson *et al.* (`arXiv:2411.10361`) demonstrated $\sim 80\%$ transmittance at $370\text{ nm}$ ($R_\square = 115\,\Omega/\square$, $d=51\text{ nm}$ IBS ITO+AR) on millimeter-scale GRIN lenses (covering only $330\text{--}1000\text{ nm}$, with no electric-field noise or surface-trap aperture analysis); Knollmann *et al.* (`arXiv:2505.01412`) integrated a $50\text{ nm}$ split-ITO film over a $30\times 30\,\mu\text{m}^2$ $^{88}\text{Sr}^+$ collection grating without heating-rate characterization; and Du *et al.* (`arXiv:2503.20387`) simulated $16\text{ MHz}$ deterministic RF-field distortions with ITO without thermal fluctuational-electrodynamic noise, broadband $300\text{--}2000\text{ nm}$ optics, or charging analysis.

We resolve the **theoretical and numerical bounding half** of PC-3346:
1. Establishing the coupled $(d, R_\square)$ / $(n_e, \mu_e, d)$ feasibility envelope and exact ENZ carrier-density bounds across $300\text{--}2000\text{ nm}$ and $0.5\text{--}5\text{ MHz}$ for $^{171}\text{Yb}^+$, $^{40}\text{Ca}^+$, $^{88}\text{Sr}^+$, $^{137}\text{Ba}^+$, and $^{9}\text{Be}^+$, explicitly identifying where ITO meets all budgets and where fundamental tradeoffs (Drude plasma wall, UV interband absorption, full-chip Johnson-Nyquist floor, over-resistive Debye peak, and split/annular dielectric gap leakage) forbid compliance.
2. Performing parametric and illustrative audits of the published trap architectures of Niffenegger *et al.* (`arXiv:2001.05052`), Knollmann *et al.* (`arXiv:2505.01412`), and Du *et al.* (`arXiv:2503.20387`), explicitly separating directly reported experimental parameters from unstated geometric and material parameters (such as ITO sheet resistance, inter-electrode gap widths/positions, and cryogenic PECVD $\text{SiO}_2$ loss tangent) and quantifying sensitivity to those unknowns.
3. Formulating the matched-aperture differential inequalities $\Delta S_E(\omega) = S_E^{\rm with\text{-}ITO} - S_E^{\rm bare\text{-}SiO_2}$ needed to extract upper bounds on the still-unmeasured anomalous surface noise $S_E^{\rm ITO,anom}(\omega)$ in a laboratory twin-aperture experiment.

What remains strictly experimental—and therefore open without laboratory hardware—is directly measuring the non-thermal **anomalous surface electric-field noise** $S_E^{\rm ITO,anom}(\omega, T)$ specific to an ITO surface relative to a matched unshielded $\text{SiO}_2$ aperture, together with sample-specific UV photoemission quantum yields under waveguide illumination and cryogenic PECVD $\text{SiO}_2$ loss tangents on real foundry trap stacks.

---

## Derivation

### 1. Self-Consistent Broadband Optical Dielectric Function, Exact ENZ Bound & Universal Lossless-AR Limit ($300\text{--}2000\text{ nm}$)

To couple optical losses across $300\text{--}2000\text{ nm}$ self-consistently to the DC sheet resistance $R_\square$, we model ITO with a causal Drude + two-Lorentz complex permittivity ($\hbar\omega \equiv E$ in eV):
$$\varepsilon_{\rm ITO}(E; n_e, \mu_e) = \underbrace{\varepsilon_\infty + \sum_{j=1}^{2}\frac{f_j E_j^2}{E_j^2 - E^2 - i E \gamma_j}}_{\varepsilon_{\rm bg}(E)} - \frac{E_p^2(n_e)}{E^2 + i E \gamma_D(\mu_e)},$$
where the free-carrier plasma energy and Drude damping rate are parameterized by carrier density $n_e$, mobility $\mu_e$, and standard conduction-band effective mass $m^* = 0.35\,m_e$ (note that while the Drude optical-to-DC coupling $\rho_{\rm DC} = \gamma/(\varepsilon_0\omega_p^2) = 1/(e n_e \mu_e)$ is independent of $m^*$, the plasma energy $E_p \propto \sqrt{n_e/m^*}$ and hence the ENZ density threshold scale with $m^*$):
$$E_p = \hbar\sqrt{\frac{n_e e^2}{\varepsilon_0 m^*}}, \qquad \gamma_D = \frac{\hbar e}{m^*\mu_e}, \qquad \rho_{\rm DC} = \frac{1}{e n_e \mu_e}, \qquad R_\square = \frac{\rho_{\rm DC}}{d}.$$
The two UV Lorentz oscillators capture both the fundamental interband transition ($E_1 \approx 5.6\text{--}6.2\text{ eV}$) and the sub-bandgap Urbach/band-edge absorption tail ($E_2(n_e) = E_{2,0} + c_{\rm BM}(n_e/10^{21}\text{ cm}^{-3})^{2/3}$) that begins near $500\text{ nm}$ (Jansson *et al.*, `2411.10361`, Sec. 3) and incorporates the Burstein-Moss blueshift. We calibrate two experimentally realized ITO classes:
- **Annealed crystalline ITO** (Minenkov *et al.*, *ACS Appl. Mater. Interfaces* **16**, 9517–9531, 2024; $191.5\text{--}1688.7\text{ nm}$ ellipsometry, `Minenkov-glass.yml`): at $n_e = 9.68\times 10^{20}\ \text{cm}^{-3}$, $\mu_e = 38.9\ \text{cm}^2/(\text{V}\cdot\text{s})$, $\varepsilon_\infty = 1.9723$, $(f_1, E_1, \gamma_1) = (1.7493, 6.1997, 0.1000)$, $(f_2, E_{2,0}, c_{\rm BM}, \gamma_2) = (0.1383, 3.92, 0.61, 0.3948)$, this reproduces measured $(n,k)$ across $313\text{--}1689\text{ nm}$ with $\max|\Delta n| = 0.0039$, $\max|\Delta k| = 0.0056$, yields $\rho_{\rm DC} = 1.66\times 10^{-6}\,\Omega\cdot\text{m}$, i.e. $R_\square(110\text{ nm}) = 15.07\,\Omega/\square$ (matching the $\sim 15\,\Omega/\square$ specification), and places the ENZ crossover $\operatorname{Re}\varepsilon = 0$ at $\lambda_{\rm ENZ} = \mathbf{1260.4\text{ nm}}$ (matching the raw tabulated `Minenkov-glass.yml` crossing at $1260.39\text{ nm}$).
- **Low-temperature ($<100\text{--}150^\circ\text{C}$) IBS ITO** (Jansson *et al.*, `arXiv:2411.10361`): at $n_e = 3.50\times 10^{20}\ \text{cm}^{-3}$, $\mu_e = 29.7\ \text{cm}^2/(\text{V}\cdot\text{s})$ ($\rho_{\rm DC} = 6.00\times 10^{-6}\,\Omega\cdot\text{m}$, giving $R_\square = 200.1, 117.7, 54.1\,\Omega/\square$ vs measured $210\pm 8, 115\pm 5, 57\pm 2\,\Omega/\square$ at $d = 30, 51, 111\text{ nm}$), with redshifted amorphous/IBS band edge ($\varepsilon_\infty = 2.45$, $(f_1,E_1,\gamma_1)=(1.45,5.60,0.15)$, $(f_2,E_{2,0},c_{\rm BM},\gamma_2)=(0.24,3.65,0.60,0.52)$), reproducing the $370\text{ nm}$ bare transmittance ($66.7\%, 65.3\%, 54.9\%$ vs $63.5\%, 66.1\%, 61.5\%$ with uncoated BK7 backside) and absorption ($6.4\%, 9.3\%, 20.3\%$ vs $7.0\%, 9.7\%, 22.3\%$) with $\lambda_{\rm ENZ} = \mathbf{2195.0\text{ nm}} > 2000\text{ nm}$.

**Exact epsilon-near-zero (ENZ) density bound:** Setting $\operatorname{Re}\varepsilon_{\rm ITO}(E_{\rm ENZ}) = 0$ gives the exact crossover condition
$$\operatorname{Re}\varepsilon_{\rm bg}(E_{\rm ENZ}) = \frac{E_p^2(n_e)}{E_{\rm ENZ}^2 + \gamma_D^2(\mu_e)} \implies n_e^{\max}(\lambda_{\rm ENZ}) = \frac{\varepsilon_0 m^*}{\hbar^2 e^2}\,\operatorname{Re}\varepsilon_{\rm bg}(E_{\rm ENZ})\,\big[E_{\rm ENZ}^2 + \gamma_D^2(\mu_e)\big],$$
where $E_{\rm ENZ} = hc/\lambda_{\rm ENZ}$ (with a weak implicit $n_e$ dependence inside $\varepsilon_{\rm bg}$ via $E_2(n_e)$ resolved to $10^{-12}$ by `brentq`). At $\lambda_0 = 2000\text{ nm}$ ($E_0 = 0.6199\text{ eV}$) and nominal $m^* = 0.35\,m_e$:
- **Annealed ITO** ($\operatorname{Re}\varepsilon_{\rm bg} = 3.881$, $\gamma_D = 0.0850\text{ eV}$): $\lambda_{\rm ENZ} > 2000\text{ nm}$ holds **if and only if $n_e < 3.857\times 10^{20}\ \text{cm}^{-3}$** (for $n_e = 6.0\times 10^{20}\ \text{cm}^{-3}$, $\lambda_{\rm ENZ} = 1600.5\text{ nm}$; for $\lambda_{\rm ENZ} > 1762\text{ nm}$, $n_e < 4.956\times 10^{20}\ \text{cm}^{-3}$).
- **Low-$T$ IBS ITO** ($\operatorname{Re}\varepsilon_{\rm bg} = 4.164$, $\gamma_D = 0.1114\text{ eV}$): $\lambda_{\rm ENZ} > 2000\text{ nm}$ holds **if and only if $n_e < 4.193\times 10^{20}\ \text{cm}^{-3}$** (for $n_e = 6.0\times 10^{20}\ \text{cm}^{-3}$, $\lambda_{\rm ENZ} = 1666.0\text{ nm}$; for $\lambda_{\rm ENZ} > 1762\text{ nm}$, $n_e < 5.373\times 10^{20}\ \text{cm}^{-3}$).
- **Parameter sensitivity:** Varying $m^* \in [0.30, 0.40]\,m_e$ shifts $n_e^{\max}(2000\text{ nm})$ nearly linearly over $3.33\text{--}4.39\times 10^{20}\ \text{cm}^{-3}$ (annealed) and $3.63\text{--}4.76\times 10^{20}\ \text{cm}^{-3}$ (IBS); varying mobility $\mu_e \in [20, 50]\ \text{cm}^2/(\text{V}\cdot\text{s})$ at $m^* = 0.35\,m_e$ produces only a minor damping shift ($3.83\text{--}4.05\times 10^{20}\ \text{cm}^{-3}$ annealed; $4.11\text{--}4.35\times 10^{20}\ \text{cm}^{-3}$ IBS). Combining this ENZ ceiling with the cryogenic $^{40}\text{Ca}^+$ thermal sheet-resistance ceiling ($R_\square \le 703.6\,\Omega/\square$ down to $d=15\text{ nm}$, requiring $n_e \ge 1.52\times 10^{20}$ annealed / $1.99\times 10^{20}\ \text{cm}^{-3}$ IBS) identifies **$n_e \in [2.0, 3.85]\times 10^{20}\ \text{cm}^{-3}$** (annealed; up to $4.19\times 10^{20}\ \text{cm}^{-3}$ IBS) as the true simultaneous $\lambda_{\rm ENZ} > 2000\text{ nm}$ operating band for thin ($15\text{--}51\text{ nm}$) aperture shields.

**Transfer-matrix formalism and universal lossless-AR upper bound:** By electromagnetic reciprocity, transmission from fused $\text{SiO}_2$ ($n_{\rm ox}(\lambda)$, Malitson 1965 Sellmeier) through any passive lossless underlying AR stack and the top ITO layer ($d$, complex index $\tilde{n}_1 = n_1 + ik_1$) into vacuum ($n_0 = 1$, emission angle $\theta_0$, polarization $s$ or $p$) equals transmission from vacuum into ITO terminated by an arbitrary passive lossless substrate admittance $Y_{\rm out} = G + iB$ ($G > 0, B \in \mathbb{R}$). With the $2\times 2$ Abeles characteristic matrix $M$ of the ITO layer ($M_{00} = M_{11} = \cos\delta$, $M_{01} = -i\sin\delta / Y_1$, $M_{10} = -i Y_1 \sin\delta$, $\delta = 2\pi \tilde{n}_1 d \cos\theta_1 / \lambda$, $Y_j = \tilde{n}_j \cos\theta_j$ for $s$-pol and $\tilde{n}_j/\cos\theta_j$ for $p$-pol), defining $\alpha \equiv Y_0 M_{00} + M_{10}$ and $\beta \equiv Y_0 M_{01} + M_{11}$ yields
$$T(G, B) = \frac{4 Y_0 G}{|\alpha + \beta(G + iB)|^2} = \frac{4 Y_0 G}{|\beta|^2 \big|(x_0 + G) + i(y_0 + B)\big|^2}, \qquad x_0 + i y_0 \equiv \frac{\alpha}{\beta}.$$
Passivity of the ITO film ensures $x_0 > 0$. Maximizing over all $(G > 0, B \in \mathbb{R})$ uniquely sets $B^* = -y_0$ and $G^* = x_0$, giving the **strict analytical upper bound** on transmittance achievable by *any* lossless AR coating underneath ITO:
$$T_{\rm AR,max}(d, \lambda, \theta_0, \text{pol}) = \frac{Y_0}{|\beta|^2 x_0} = \frac{Y_0}{\operatorname{Re}(\alpha\beta^*)}.$$
For $k_1 = 0$, $\operatorname{Re}(\alpha\beta^*) = Y_0(\cos^2\delta + \sin^2\delta) = Y_0 \implies T_{\rm AR,max} \equiv 1$; for $k_1 > 0$, $T_{\rm AR,max}$ captures the irreducible Ohmic/interband absorption floor at the optimal standing-wave field distribution inside the ITO film. For Jansson *et al.*'s $51\text{ nm}$ IBS ITO at $370\text{ nm}$, $T_{\rm AR,max} = 0.857$; multiplying by the uncoated BK7 backside factor ($0.956 \pm 0.004$) yields $0.819$, closely bounding their measured System X transmittance $0.809 \pm 0.005$.

---

### 2. Multilayer Fluctuational Electrodynamics: ITO Johnson-Nyquist Noise vs Buried $\text{SiO}_2$ Screening

Following the single-sided spectral density convention of Brownnutt *et al.* (`arXiv:1409.6572`), Kumph *et al.* (`arXiv:1511.00624`), and Teller *et al.* (`arXiv:2103.13846`), for an ion of charge $q$ and mass $m$ at height $h$ and secular angular frequency $\omega = 2\pi f$ ($\hbar\omega \ll k_B T$),
$$S_{E,ii}(h, \omega) = \frac{4 k_B T}{\omega} \operatorname{Im} G_{ii}^{\rm sc}(h,h;\omega), \qquad \dot{\bar{n}}_i = \frac{q^2}{4 m \hbar \omega} S_{E,ii}(h,\omega).$$
For a planar 4-layer stack `0: vacuum | 1: ITO (d, rho_ITO = R_sq d) | 2: SiO2 (t_ox, eps_ox = eps_r(1+i tan delta)) | 3: metal ground plane (rho_g)`, the full retarded scattered Green's tensor is given by the Sommerfeld integrals
$$G_{zz}^{\rm sc} = \frac{i}{4\pi\varepsilon_0}\int_0^\infty \frac{k^3\,dk}{q_0} R_p^{0123}(k,\omega) e^{2iq_0 h}, \qquad G_{xx}^{\rm sc} = \frac{i}{8\pi\varepsilon_0}\int_0^\infty \frac{k\,dk}{q_0}\big[k_0^2 R_s^{0123} - q_0^2 R_p^{0123}\big] e^{2iq_0 h},$$
with $q_j = \sqrt{\varepsilon_{r,j} k_0^2 - k^2}$ ($\operatorname{Im} q_j \ge 0$), $k_0 = \omega/c$, and recursive Fresnel reflection coefficients $R_{s,p}^{0123}$.

**Closed-form thin-sheet decomposition ($d \ll h, \delta_{\rm ITO}$; $k \gg k_0$):** Representing the thin ITO layer at $z=0$ by a surface conductivity $\sigma_s = 1/R_\square$ above a substrate of effective quasistatic relative permittivity $\varepsilon_{\rm sub}^{\rm eff}(k)/\varepsilon_0 = \varepsilon_{\rm ox}\coth(kt_{\rm ox})$, the jump condition $D_z(0^+) - D_z(0^-) = \sigma_f = -i k^2 \phi(0)/(\omega R_\square)$ yields
$$R_p(k,\omega) = 1 - \frac{2}{1 + \varepsilon_{\rm ox}\coth(k t_{\rm ox}) + i \dfrac{k}{\varepsilon_0\omega R_\square}},$$
whose imaginary part splits cleanly into an **ITO Ohmic (Johnson-Nyquist) term** and a **screened buried-$\text{SiO}_2$ dielectric-loss term**:
$$\operatorname{Im} R_p(k,\omega) = \frac{2 C_{\rm ITO}(k,\omega)}{A(k)^2 + [C_{\rm ITO}(k,\omega) + B_{\rm ox}(k)]^2} + \frac{2 B_{\rm ox}(k)}{A(k)^2 + [C_{\rm ITO}(k,\omega) + B_{\rm ox}(k)]^2},$$
where $A(k) = 1 + \varepsilon_r\coth(kt_{\rm ox})$, $B_{\rm ox}(k) = \varepsilon_r\tan\delta\coth(kt_{\rm ox})$, and $C_{\rm ITO}(k,\omega) = k/(\varepsilon_0\omega R_\square)$. Note that $s$-polarized (eddy-current) electric-field noise scales as $S_{E,\parallel}^{(s)}/S_{E,\parallel}^{(p)} \sim (Z_0 k_0 h / R_\square)^2 \sim 10^{-11}$ for ITO at $1\text{ MHz}$ ($Z_0 = 376.7\,\Omega$), confirmed directly by our full retarded 4-layer solver (agreement to $<10^{-5}$ across $R_\square \in [10, 10^6]\,\Omega/\square$).

Three distinct physical regimes follow immediately from this formula:
1. **Good-shield regime ($C_{\rm ITO} \gg A$, i.e., $\omega \ll \omega_{\rm scr} \equiv k_{\rm eff}/(\varepsilon_0 R_\square A(k_{\rm eff}))$ with $k_{\rm eff} = 1/(2h)$):**
   - Buried $\text{SiO}_2$ dielectric noise is suppressed by $\mathcal{S}_{\rm ox} = [1 + (C_{\rm ITO}/A)^2]^{-1} \approx (\omega/\omega_{\rm scr})^2$ ($92.1\text{ dB}$ at $1\text{ MHz}$, $R_\square = 115\,\Omega/\square$, $h=50\,\mu\text{m}$, $t_{\rm ox}=10\,\mu\text{m}$, where $f_{\rm scr} = 38.95\text{ GHz}$; and $77.3\text{--}94.9\text{ dB}$ across $R_\square = 700\text{--}82\,\Omega/\square$).
   - ITO's own Johnson-Nyquist noise reduces to the white, $1/h^2$ thin-film law:
     $$S_{E,\parallel}^{\rm JN,\infty} = \frac{k_B T R_\square}{4\pi h^2}, \qquad S_{E,\perp}^{\rm JN,\infty} = \frac{k_B T R_\square}{2\pi h^2}.$$
2. **Break-even and Debye-like resonant dissipation peak ($C_{\rm ITO} \sim A$):** As $R_\square$ rises, $S_E^{\rm JN}$ surpasses the bare $\text{SiO}_2$ noise at exact $R_{\square,\rm break} = 2.86\times 10^4\,\Omega/\square$ (good-shield estimate $4\pi h^2 S_{E,\parallel}^{\rm bare}/(k_B T) = 2.85\times 10^4\,\Omega/\square$ at $h=50\,\mu\text{m}, t_{\rm ox}=10\,\mu\text{m}, f=1\text{ MHz}$), and reaches a **giant maximum** $\operatorname{Im} R_p^{\max} = 1/A(k)$ when $C_{\rm ITO} \approx A$ (exact continuous peak at $R_\square^{\rm peak} = 5.25\times 10^7\,\Omega/\square$, where $S_E^{\rm peak}/S_E^{\rm bare} = 317.1\times$).
3. **Transparent/insulating regime ($C_{\rm ITO} \ll A$, $R_\square \gg 10^9\,\Omega/\square$):** The ITO film ceases to screen and the bare $\text{SiO}_2$ dielectric-loss noise $S_E^{\rm bare\text{-}SiO_2} \propto T/\omega$ emerges unattenuated.

---

### 3. Finite Grounded-Rim Aperture ITO Johnson-Nyquist Theorem & Contact-Resistance Amplification

Real integrated-photonic ion traps place ITO over a **finite aperture** of radius $a$ embedded in a thick, low-resistance metal electrode ($R_{\square,\rm metal} \sim 10^{-2}\,\Omega/\square \ll R_{\square,\rm ITO}$). In the good-shield regime ($\omega\varepsilon_0 R_\square a \ll 1$), the oscillating ion at $(0,0,h)$ induces the image surface charge $\sigma_s(r) = -q h/[2\pi(r^2+h^2)^{3/2}]$ on the plane $z=0$. Inside the resistive disk $r < a$, continuity $\nabla_\parallel \cdot \mathbf{J}_s = -\partial_t \sigma_s$ with $\mathbf{J}_s = -\nabla_\parallel V_s / R_\square$ and grounded-rim boundary condition $V_s(a,\phi) = 0$ (enforced by the surrounding thick metal electrode) obeys the 2D Poisson equation $\nabla_\parallel^2 V_s = R_\square \partial_t\sigma_s$ on $r \le a$. By the fluctuation-dissipation theorem, $S_{E,i}^{\rm JN,disk} = 8 k_B T \overline{P}_{\rm loss}/(q^2 u_i^2)$ where $\overline{P}_{\rm loss} = \frac{1}{2R_\square}\int_{r<a}|\nabla_\parallel V_s|^2\,d^2r$:

- **Perpendicular motion ($u_z$, azimuthal mode $m=0$):** Radial symmetry implies $J_{s,r}(r) = \frac{q u_z}{2\pi}\frac{r}{(r^2+h^2)^{3/2}}$ independent of $V_s(a)=0$. Integrating $|J_{s,r}|^2$ over $0 \le r \le a$ yields the closed-form result
  $$S_{E,\perp}^{\rm JN,disk}(a,h) = \frac{k_B T R_\square}{2\pi h^2}\cdot F_\perp^{\rm JN}\!\left(\frac{a}{h}\right), \qquad F_\perp^{\rm JN}(u) = \frac{u^4}{(1+u^2)^2} \xrightarrow{u\ll 1} u^4.$$
- **Parallel motion ($u_x$, azimuthal mode $m=1$):** Inverting the 2D Fourier transform on the infinite plane gives $V_s^{(\infty)}(r,\phi) = \frac{R_\square q u_x \cos\phi}{2\pi r}(1 - h/\sqrt{r^2+h^2})$. Subtracting the unique regular $m=1$ harmonic function enforcing $V_s(a,\phi)=0$ yields
  $$V_s(r,\phi) = \frac{R_\square q u_x\cos\phi}{2\pi}\left[\frac{1}{r}\left(1 - \frac{h}{\sqrt{r^2+h^2}}\right) - \frac{r}{a^2}\left(1 - \frac{h}{\sqrt{a^2+h^2}}\right)\right].$$
  Applying Green's first identity to separate the harmonic subtraction and integrating via $t = \sqrt{1+s^2} \in [1, T]$ ($T \equiv \sqrt{1+u^2}$, $u = a/h$) gives the closed-form Dirichlet energy (verified to $2.57\times 10^{-12}$ against direct numerical quadrature):
  $$S_{E,\parallel}^{\rm JN,disk}(a,h) = \frac{k_B T R_\square}{4\pi h^2}\cdot F_\parallel^{\rm JN}\!\left(\frac{a}{h}\right), \qquad F_\parallel^{\rm JN}(u) = \frac{(T-1)^3(T^2+4T+1)}{T^4(T+1)} \xrightarrow{u\ll 1} \frac{3}{8}u^6.$$
  For an **off-center** small aperture ($a \ll R = \sqrt{h^2+\rho_0^2}$) at lateral offset $\rho_0 = u_0 h$ along the parallel mode axis, the uniform driving normal field across the aperture produces $S_{E,\parallel}^{\rm JN,off} \approx \frac{k_B T R_\square a^4}{2\pi h^6}\cdot \frac{9 u_0^2}{4(1+u_0^2)^5}$ (peaking at $u_0 = 1/2$, $\theta = 26.6^\circ$, factor $0.184\times$ the centered perpendicular value).
- **Step-edge contact resistance $R_c$:** If the ITO film makes an imperfect lumped contact of resistance $R_c$ ($\Omega$) to the surrounding $1\text{--}6\,\mu\text{m}$-thick trap electrode, thermal voltage fluctuations $S_V = 4 k_B T R_c$ of the patch couple to the ion via the unit-potential derivative $|\partial_h \Phi_{\rm unit}(0,0,h)| = a^2/(a^2+h^2)^{3/2}$, adding
  $$S_{E,\perp}^{\rm contact} = 4 k_B T R_c \frac{a^4}{(a^2+h^2)^3} = \left[8\pi\frac{R_c}{R_\square}\frac{h^2}{a^2+h^2}\right] S_{E,\perp}^{\rm JN,disk}.$$
  At $a=15\,\mu\text{m}, h=50\,\mu\text{m}$, even $R_c = R_\square$ amplifies perpendicular Johnson noise by **$23.06\times$**. For an off-center small aperture displaced along the axial $y$-axis, $|\partial_y\Phi_{\rm unit}| \approx \frac{3}{2}a^2 h y_0/(y_0^2+h^2)^{5/2}$ peaks at $y_0 = h/2$ ($|\partial_y\Phi_{\rm unit}|_{\max} = 0.4293\,a^2/h^3$).
- **Arbitrary & square apertures — Saint-Venant isoperimetric upper bound:** For a general bounded grounded-rim 2D aperture $\Omega$ of area $A$, writing $\nabla_\parallel^2\phi_i = \partial_{r_{0,i}}\sigma_s \equiv f_i$ in $\Omega$ with $\phi_i|_{\partial\Omega}=0$ gives $S_{E,i}^{\rm JN,\Omega} = (4 k_B T R_\square/q^2)\langle f_i, (-\Delta_\Omega)^{-1} f_i\rangle$. When $\operatorname{diam}(\Omega) \ll R_0 = \sqrt{x_0^2 + y_0^2 + h^2}$, both the centered perpendicular source $f_z \to q/(\pi h^3)$ and the off-center parallel source $f_x \to 3 q h x_0/(2\pi R_0^5)$ become spatially uniform across $\Omega$, reducing the quadratic form directly to the **Dirichlet torsional rigidity** $P(\Omega) \equiv 4\int_\Omega w_\Omega\,d^2r$ (where $-\Delta w_\Omega = 1$, $w_\Omega|_{\partial\Omega}=0$):
  $$S_{E,z}^{\rm JN,\Omega} \xrightarrow{\operatorname{diam}(\Omega)\ll h} \frac{k_B T R_\square}{\pi^2 h^6} P(\Omega), \qquad S_{E,\parallel}^{\rm JN,\Omega,\rm off} \xrightarrow{\operatorname{diam}(\Omega)\ll R_0} \frac{9 k_B T R_\square h^2 x_0^2}{4\pi^2 R_0^{10}} P(\Omega).$$
  By the classical **Saint-Venant isoperimetric inequality**, the circular disk $B_{a_{\rm eq}}$ ($a_{\rm eq}=\sqrt{A/\pi}$) uniquely maximizes $P(\Omega)$ among all planar domains of area $A$, $P(\Omega) \le P(B_{a_{\rm eq}}) = A^2/(2\pi)$. Consequently, the closed-form equal-area disk formulas strictly upper-bound grounded-rim ITO Johnson-Nyquist noise for any non-circular aperture shape in the small-aperture regime; for a square $[-L/2,L/2]^2$,
  $$\frac{P(\square_L)}{P(B_{L/\sqrt{\pi}})} = 2\pi\left[\frac{1}{3} - \frac{64}{\pi^5}\sum_{n=0}^{\infty}\frac{\tanh\!\big(\frac{(2n+1)\pi}{2}\big)}{(2n+1)^5}\right] = 0.883271.$$
  Exact 2D Dirichlet sine-basis spectral Poisson solves (benchmarked against exact 2D Fourier-Bessel disk solves to $<10^{-4}$ and reproducing $0.88326\text{--}0.88327$ at $L/h=10^{-3}$) confirm that this conservative inequality persists at finite experimental $L/h$: for Niffenegger's $20\times 20\,\mu\text{m}^2$ apertures ($h=55\,\mu\text{m}$), $S_E^{\square}/S_E^{\circ}(a_{\rm eq}) = 0.88431$ ($\perp$), $0.91190$ (centered $\parallel$), and $0.88421$ (off-center $\parallel$, $u_0=0.5$); for Knollmann's $30\times 30\,\mu\text{m}^2$ aperture ($h=50\,\mu\text{m}$), $0.88657$, $0.90671$, and $0.88644$; and even for $50\times 50\,\mu\text{m}^2$ ($L/h=1$), $0.89432$, $0.89999$, and $0.89506$.

---

### 4. Finite-Aperture & Split-Gap $\text{SiO}_2$ Dielectric-Loss Noise via TFSF Finite Elements

To evaluate Teller *et al.*'s (`arXiv:2103.13846`) volume-integral FDT formula
$$S_{E,\zeta}^{\rm ox}(\omega) = \frac{4 k_B T}{\omega}\varepsilon_0\varepsilon_r\tan\delta \int_{V_{\rm ox}} |\nabla\psi_\zeta(\mathbf{r})|^2\, d^3r$$
for finite circular apertures, annular ITO rim gaps, and linear split-ITO / inter-electrode slits without dipole-singularity discretization error, we employ a **Total-Field / Scattered-Field (TFSF)** $Q_1$ finite-element formulation: writing $\psi_\zeta = u_\zeta + \chi(z)\psi_\zeta^{\rm free}$ with a $C^2$ quintic ramp $\chi(z)$ transitioning from $0$ ($z \le 0.25h$) to $1$ ($z \ge 0.70h$) in vacuum, $u_\zeta \equiv \psi_\zeta$ identically everywhere on the surface electrodes and inside $V_{\rm ox}$ ($-t_{\rm ox} \le z \le 0$) while remaining nonsingular at the ion $(0,h)$, obeying $-\nabla\cdot(\varepsilon_r\nabla u_\zeta) = 2\chi'(z)\partial_z\psi_\zeta^{\rm free} + \chi''(z)\psi_\zeta^{\rm free}$ with homogeneous $u_\zeta = 0$ on all grounded conductors.

- **Axisymmetric circular apertures ($m=0$ for $\perp$, $m=1$ for $\parallel$):** Validated against the retarded infinite-plane Sommerfeld integral to **$0.023\%$ ($\parallel$) and $0.030\%$ ($\perp$)**. For $a \ll t_{\rm ox}, h$, normal-field penetration scales as $S_{E,\perp}^{\rm bare} \propto a^3/h^6$ while parallel-field penetration (vanishing at the centered aperture axis) scales as $S_{E,\parallel}^{\rm bare} \propto a^5/h^8$, producing dramatic directional anisotropy ($S_{E,\perp}/S_{E,\parallel} = 339.7\times$ at $a/h=0.10$, $35.3\times$ at $a/h=0.30$). This explains why room-temperature axial heating measurements directly above a small bare grating opening ($a \ll h$; e.g., Ivory *et al.*, `2011.12376`, at $h = 20\,\mu\text{m}$ over $\sim 2\,\mu\text{m}$ $\text{SiO}_2$) observed no axial jump above metal anomalous heating, while out-of-plane radial modes or off-center apertures see orders-of-magnitude higher dielectric noise.
- **3D linear slits, split-ITO gaps, and off-axis electrode-gap scaling:** Applying a 1D Fourier transform in the trap-axis coordinate $y$ reduces the 3D problem to decoupled 2D Helmholtz-Laplace TFSF FEM solves integrated over 14-point Gauss-Laguerre quadrature in $k_y$.
  - *On-axis central split gap (Knollmann et al., `2505.01412`):* For a central slit of width $g \ll t_{\rm ox}, h$ directly beneath the ion, $S_{E,z}$ and $S_{E,y}$ scale as $g^2$ while $S_{E,x}$ scales as $g^4$, yielding the parametric design bound $g \le 0.83\,\mu\text{m}$ at $6.5\text{ K}$ ($g \le 0.12\,\mu\text{m}$ at $300\text{ K}$) for $^{88}\text{Sr}^+$ $\dot{\bar{n}}_z \le 4\text{ q/s}$ at $1\text{ MHz}$.
  - *Off-axis inter-electrode gaps (Niffenegger et al., `2001.05052` parametric audit):* Direct inspection of `2001.05052` and its cited MIT Lincoln Lab companion papers (Sage *et al.*, `1205.6379`; Mehta *et al.*, `1406.3643`; Bruzewicz *et al.*, `1412.5119`; Mehta *et al.*, `1510.05618`) confirms that `2001.05052` reports $^{88}\text{Sr}^+$, $h = 55\,\mu\text{m}$, $t_{\rm ox} = 10\,\mu\text{m}$ PECVD $\text{SiO}_2$, four $20\times 20\,\mu\text{m}^2$ apertures, $d = 20\text{ nm}$ ITO, $T \approx 7\text{ K}$, and $\dot{\bar{n}}_y = 640 \pm 200\text{ q/s}$ at $1.4\text{ MHz}$, but **does not state** ITO sheet resistance $R_\square$, inter-electrode gap widths $g$, lateral gap positions $(x_{\rm in}, x_{\rm out})$, or PECVD $\tan\delta$. For a narrow linear gap of width $g$ at lateral offset $x_{\rm gap}$ from the trap axis, the axial ($y$) dipole's surface normal field $E_{z,y}^{\rm surf}(x_{\rm gap}, y) \propto h y / (x_{\rm gap}^2 + y^2 + h^2)^{5/2}$ gives an integrated dielectric-loss contribution
    $$S_{E,y}^{\rm slit}(x_{\rm gap}, g) \propto g^2 h^2 \int_{-\infty}^\infty \frac{y^2\,dy}{(R_{\rm gap}^2 + y^2)^5} \propto \frac{g^2 h^2}{(x_{\rm gap}^2 + h^2)^{7/2}}, \qquad R_{\rm gap} = \sqrt{x_{\rm gap}^2 + h^2}.$$
    Consequently, the inner gap pair at $\pm x_{\rm in}$ dominates ($95.7\%$ of the total 4-gap axial rate at $x_{\rm in}=40\,\mu\text{m}, x_{\rm out}=100\,\mu\text{m}, g=5\,\mu\text{m}$), and moving $5\,\mu\text{m}$ gaps outward from $x_{\rm in}=25\,\mu\text{m}$ to $x_{\rm in}=55\,\mu\text{m}$ reduces the axial rate by $6.06\times$ (matching the analytical $R_{\rm gap}^{-7}$ ratio $6.12\times$ to $1\%$), lowering $\dot{\bar{n}}_y$ below $5\text{ q/s}$ at fused-silica $\tan\delta = 1.3\times 10^{-3}$ ($3.70\text{ q/s}$ at $7.0\text{ K}$, $3.44\text{ q/s}$ at $6.5\text{ K}$). Simultaneously scanning $R_\square \in [83, 3000]\,\Omega/\square$ (spanning Minenkov annealed, Jansson IBS, and Eltony `1212.1443` RF-sputtered ITO resistivities) shows that grounded-rim ITO Johnson-Nyquist noise remains $\le 0.24\text{ q/s}$ axial per aperture even at worst-case off-center coupling ($u_0=0.5$) and $3000\,\Omega/\square$.

---

### 5. Photocharging Screening, RC Relaxation, RF Phase Delay, and Charged-Gap Fringing

1. **Steady-state photoemission stray field:** A uniform photoemission current $I_{\rm ph}$ draining radially across a grounded-rim circular ITO aperture of radius $a$ satisfies $\nabla_\parallel^2 V = -R_\square I_{\rm ph}/(\pi a^2)$, $V(a)=0$, giving $V(r) = V_{\max}(1 - r^2/a^2)$ with scale-invariant peak voltage $V_{\max} = R_\square I_{\rm ph}/(4\pi)$. Evaluating the upper-half-space Dirichlet Green's integral analytically yields (verified to $2.15\times 10^{-15}$ against quadrature):
   $$E_z^{\rm stray}(0,0,h) = \frac{R_\square I_{\rm ph}}{2\pi a^2}\frac{\big(\sqrt{a^2+h^2} - h\big)^2}{\sqrt{a^2+h^2}} \xrightarrow{a\ll h} \frac{R_\square I_{\rm ph} a^2}{8\pi h^3}.$$
   Even at an extreme $I_{\rm ph} = 100\text{ nA}$ ($R_\square = 115\text{--}700\,\Omega/\square$, $a=15\,\mu\text{m}$, $h=50\,\mu\text{m}$), $V_{\max} = 0.92\text{--}5.57\,\mu\text{V}$ and $E_z^{\rm stray} = 7.55\times 10^{-4}\text{--}4.60\times 10^{-3}\text{ V/m}$—more than $97\text{--}112\text{ dB}$ below the $321.3\text{ V/m}$ ($3{,}213\text{ V/m}$) stray field computed by axisymmetric FEM for a bare aperture carrying $\sigma_{\rm ch} = 10\,e/\mu\text{m}^2$ ($100\,e/\mu\text{m}^2$) surface charge (cf. Harlander *et al.*, `1004.4842`; Ivory *et al.*, `2011.12376`; Bruff *et al.*, `2506.15057`).
2. **RC relaxation time and RF phase lag:** The fundamental axisymmetric diffusion eigenmode ($J_0(j_{0,1}r/a)$, $j_{0,1} = 2.4048$) of the ITO sheet coupled to the $\text{SiO}_2$ cladding capacitance $C_{\rm ox}'' = \varepsilon_0\varepsilon_r/t_{\rm ox}$ relaxes with
   $$\tau_{\rm RC} = \frac{R_\square \varepsilon_0\varepsilon_r a^2}{j_{0,1}^2 t_{\rm ox}}, \qquad \Delta\phi_{\rm RF} = \Omega_{\rm RF}\tau_{\rm RC}.$$
   At $R_\square = 115\text{--}700\,\Omega/\square$, $a=15\,\mu\text{m}$, $t_{\rm ox}=10\,\mu\text{m}$, $\tau_{\rm RC} = 15.4\text{--}94.0\text{ fs}$ and $\Delta\phi_{\rm RF}(16\text{ MHz}) = 1.55\times 10^{-6}\text{--}9.45\times 10^{-6}\text{ rad}$ (vs hours-to-months bare $\text{SiO}_2$ discharge times). For Du *et al.*'s (`2503.20387`) $w_a = 80\,\mu\text{m}$ ($a_{\rm eff} = 45.1\,\mu\text{m}$) RF-electrode aperture ($t_d = 10\,\mu\text{m}$, $t_{\rm TCO} = 50\text{ nm}$) at $\sigma = 10\text{ S/m}$ ($R_\square = 2\times 10^6\,\Omega/\square$), $\tau_{\rm RC} = 2.43\text{ ns}$ and $\Delta\phi_{\rm RF}(16\text{ MHz}) = 0.244\text{ rad}$, pinpointing the RC impedance crossover they observed numerically between $\sigma = 1$ and $10\text{ S/m}$.
3. **Annular rim-gap charging leakage:** If an annular dielectric gap $\Delta a$ remains unshielded around the ITO rim at $\sigma_{\rm ch} = 10\,e/\mu\text{m}^2$ ($a=15\,\mu\text{m}, h=50\,\mu\text{m}$), axisymmetric FEM shows $E_z$ drops from $321.3\text{ V/m}$ (bare) to $0.37\text{ V/m}$ ($\Delta a = 0.5\,\mu\text{m}$, $58.8\text{ dB}$), $1.92\text{ V/m}$ ($\Delta a = 1\,\mu\text{m}$, $44.5\text{ dB}$), and $8.76\text{ V/m}$ ($\Delta a = 2\,\mu\text{m}$, $31.3\text{ dB}$), requiring $\Delta a \lesssim 0.7\,\mu\text{m}$ to stay below $1\text{ V/m}$.

---

### 6. Matched-Aperture Differential Attribution Protocol

In a laboratory experiment comparing an ITO-shielded aperture against a geometrically matched bare-$\text{SiO}_2$ aperture (at the same ion height $h$, secular frequency $\omega$, temperature $T$, and metal electrode background $S_E^{\rm metal}$), the measured electric-field noise difference decomposes as
$$\Delta S_{E,i}^{\rm meas}(\omega) \equiv S_{E,i}^{\rm with\text{-}ITO}(\omega) - S_{E,i}^{\rm bare\text{-}SiO_2}(\omega) = S_{E,i}^{\rm ITO,JN}(R_\square, R_c) + S_{E,i}^{\rm ITO,anom}(\omega) + S_{E,i}^{\rm rem\text{-}gap}(\omega) - S_{E,i}^{\rm bare\text{-}SiO_2}(\omega),$$
where we dropped the $\sim 10^{-9}\times$ suppressed noise transmitted through the conductive ITO film itself. Because the three thermal components have distinct frequency and polarization signatures—$S_E^{\rm ITO,JN} \propto T R_\square \omega^0$ ($\dot{\bar{n}} \propto \omega^{-1}$), while $S_E^{\rm bare\text{-}SiO_2}$ and $S_E^{\rm rem\text{-}gap} \propto T \omega^{-1}$ ($\dot{\bar{n}} \propto \omega^{-2}$)—the matched-aperture experiment directly yields a rigorous upper bound on the unknown non-thermal anomalous ITO surface noise:
$$0 \le S_{E,i}^{\rm ITO,anom}(\omega) \le \Delta S_{E,i}^{\rm meas}(\omega) + \Big[S_{E,i}^{\rm bare\text{-}SiO_2}(\omega) - S_{E,i}^{\rm rem\text{-}gap}(\omega)\Big] - S_{E,i}^{\rm ITO,JN}(R_\square, R_c=0).$$
Furthermore, measuring **both** perpendicular ($z$) and parallel ($\parallel$) modes at $h=50\,\mu\text{m}, a=15\,\mu\text{m}, T=6.5\text{ K}, f=1\text{ MHz}$ ($^{40}\text{Ca}^+$, $R_\square=115\,\Omega/\square$) predicts a large negative thermal differential $\Delta\dot{\bar{n}}_z^{\rm th} = -4{,}138\text{ q/s}$ ($-117\text{ q/s}$ parallel) with break-even sheet resistance $R_{\square,\rm break,z} = 7.3\times 10^5\,\Omega/\square \times (1\text{ MHz}/f)$ (independent of $T$); any observed $\Delta\dot{\bar{n}}^{\rm meas} > \Delta\dot{\bar{n}}^{\rm th}$ immediately isolates either unshielded gap leakage, step-edge contact resistance $R_c$ (identifiable by its white $\omega^0$ spectrum), or genuine ITO anomalous surface noise $S_E^{\rm ITO,anom}(\omega)$ (identifiable by its $\sim \omega^{-\alpha}$ spectrum).

---

## Verification

All analytical bounds, ENZ root-finding and sensitivity checks, numerical quadratures, transfer-matrix calculations, 4-layer retarded Sommerfeld integrals, 2D spectral square-vs-disk Poisson solves, axisymmetric TFSF FEM solves, 3D Fourier-decomposed slit FEM sensitivity scans, and coupled Pareto sweeps are implemented and asserted in the standalone script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only; zero network or external files). Running `cd /tmp && python3 -W default /workspace/submission/PC-003346/verify.py` completes with exit code `0`, zero warnings, in `15.48 s`:

```text
==============================================================================
PC-3346 VERIFICATION: ITO SHIELDS OVER ION-TRAP OPTICAL APERTURES
==============================================================================

[1] BROADBAND OPTICAL CALIBRATION, T_AR_MAX BOUND & ENZ DENSITY BOUNDS
  [PASS] T_AR_max = Y0 / Re(alpha * beta*) verified against 2D optimization (<1e-10) and lossless limit (1.00000000000000).
  [PASS] Annealed ITO vs Minenkov 2024 (313-1689 nm): max|dn|=0.0039, max|dk|=0.0056, R_sq(110nm)=15.07 Ohm/sq (spec ~15), lam_ENZ=1260.4 nm (raw table 1260.4 nm).
  Low-T IBS ITO calibration (rho=6.00e-06 Ohm*m vs Jansson ~6.0e-6 Ohm*m, lam_ENZ=2195.0 nm, BK7 n=1.5356 @ 370nm):
    d= 30.0nm: R_sq=200.1 (exp 210), T_bare=0.667 (exp 0.635), A=0.064 (Fig.2b 0.070), T_ARmax=0.884
    d= 51.0nm: R_sq=117.7 (exp 115), T_bare=0.653 (exp 0.661), A=0.093 (Fig.2b 0.097), T_ARmax=0.857
    d=111.0nm: R_sq= 54.1 (exp  57), T_bare=0.549 (exp 0.615), A=0.203 (Fig.2b 0.223), T_ARmax=0.682

  Exact ENZ wavelength lam_ENZ(n_e) where Re[eps_ITO(lam_ENZ)] = 0 (m* = 0.35 m_e):
    n_e (cm^-3) | Ann lam_ENZ (nm)  R(20/51nm) | IBS lam_ENZ (nm)  R(20/51nm)
     1.0000e+20 |      4029.0 nm  802.3/314.6 |      4313.0 nm  1050.8/412.1
     2.0000e+20 |      2798.1 nm  401.1/157.3 |      2943.6 nm  525.4/206.0
     3.0000e+20 |      2272.4 nm  267.4/104.9 |      2377.7 nm  350.3/137.4
     3.5000e+20 |      2100.9 nm  229.2/ 89.9 |      2195.0 nm  300.2/117.7
     3.8567e+20 |      2000.0 nm  208.0/ 81.6 |      2087.8 nm  272.5/106.8
     4.1929e+20 |      1917.1 nm  191.3/ 75.0 |      2000.0 nm  250.6/ 98.3
     5.0000e+20 |      1754.2 nm  160.5/ 62.9 |      1827.8 nm  210.2/ 82.4
     6.0000e+20 |      1600.5 nm  133.7/ 52.4 |      1666.0 nm  175.1/ 68.7
     9.6800e+20 |      1260.4 nm   82.9/ 32.5 |      1309.4 nm  108.5/ 42.6
  [PASS] At n_e=6.0e20 cm^-3: lam_ENZ = 1600.5 nm (annealed) and 1666.0 nm (IBS) [< 2000 nm].
  Exact upper bound for lam_ENZ > 2000 nm (m*=0.35 m_e): n_e < 3.857e+20 cm^-3 (annealed), n_e < 4.193e+20 cm^-3 (IBS).
  Exact upper bound for lam_ENZ > 1762 nm (Ba+ IR line): n_e < 4.956e+20 cm^-3 (annealed), n_e < 5.373e+20 cm^-3 (IBS).
  Sensitivity of n_e^max(lam_ENZ = 2000 nm) to m* (0.30..0.40 m_e) and mu (20..50 cm^2/Vs):
    annealed: m*=(0.30/0.35/0.40)m_e -> (3.33e+20/3.86e+20/4.39e+20) cm^-3 | mu=(20/30/40/50) -> (4.05e+20/3.91e+20/3.85e+20/3.83e+20) cm^-3
    ibs_lowT: m*=(0.30/0.35/0.40)m_e -> (3.63e+20/4.19e+20/4.76e+20) cm^-3 | mu=(20/30/40/50) -> (4.35e+20/4.19e+20/4.13e+20/4.11e+20) cm^-3
  Corrected lam_ENZ > 2000 nm window (d in [15, 51] nm, n_e >= 2.0e20 cm^-3):
    annealed (n_e in [2.0, 3.85]e20): R_sq=[81.7, 534.8] Ohm/sq | T_ARmax(370-1762nm)=[93.7%, 99.6%] | T_ARmax(370-2000nm)=[92.0%, 99.6%]
    ibs_lowT (n_e in [2.0, 4.19]e20): R_sq=[98.3, 700.5] Ohm/sq | T_ARmax(370-1762nm)=[82.8%, 99.4%] | T_ARmax(370-2000nm)=[82.8%, 99.4%]

  Broadband T_bare / T_ARmax on SiO2 (0 deg) for d=20nm, 50nm, 110nm:
    lam(nm) | Ann20(83O)  Ann50(33O)  Ann110(15O) | IBS20(300O) IBS51(118O) IBS111(54O)
      313.0 | 0.732/0.929 0.720/0.889 0.584/0.755 | 0.520/0.609 0.360/0.403 0.126/0.137
      355.0 | 0.825/0.971 0.731/0.954 0.724/0.886 | 0.696/0.865 0.615/0.795 0.453/0.578
      370.0 | 0.844/0.976 0.738/0.961 0.783/0.905 | 0.743/0.906 0.642/0.857 0.540/0.682
      397.0 | 0.870/0.981 0.753/0.969 0.868/0.928 | 0.798/0.943 0.668/0.911 0.679/0.792
      422.0 | 0.888/0.984 0.769/0.973 0.909/0.941 | 0.830/0.960 0.686/0.934 0.785/0.850
      493.0 | 0.919/0.988 0.816/0.977 0.898/0.960 | 0.881/0.978 0.732/0.961 0.894/0.926
      674.0 | 0.947/0.988 0.903/0.972 0.856/0.956 | 0.929/0.989 0.823/0.976 0.796/0.964
      729.0 | 0.950/0.986 0.917/0.969 0.869/0.949 | 0.935/0.989 0.843/0.976 0.786/0.965
      935.0 | 0.951/0.980 0.932/0.953 0.901/0.911 | 0.947/0.988 0.894/0.973 0.806/0.956
     1092.0 | 0.946/0.974 0.916/0.938 0.855/0.872 | 0.951/0.986 0.913/0.967 0.838/0.942
     1762.0 | 0.897/0.938 0.745/0.852 0.428/0.683 | 0.943/0.970 0.908/0.926 0.847/0.854
     2000.0 | 0.874/0.922 0.678/0.818 0.330/0.620 | 0.937/0.962 0.890/0.908 0.804/0.816
  Oblique 45 deg T_ARmax (TE s / TM p) for 50nm Annealed vs 51nm IBS:
     370.0nm: Ann50(s/p)=0.949/0.963 | IBS51(s/p)=0.822/0.862
     422.0nm: Ann50(s/p)=0.963/0.974 | IBS51(s/p)=0.913/0.938
     729.0nm: Ann50(s/p)=0.957/0.973 | IBS51(s/p)=0.967/0.980
    1092.0nm: Ann50(s/p)=0.915/0.912 | IBS51(s/p)=0.954/0.973
    1762.0nm: Ann50(s/p)=0.803/0.880 | IBS51(s/p)=0.899/0.922
    2000.0nm: Ann50(s/p)=0.760/0.857 | IBS51(s/p)=0.874/0.857

[2] MULTILAYER FLUCTUATIONAL ELECTRODYNAMICS (4-LAYER RETARDED vs THIN-SHEET)
  Reference stack: h=50um, t_ox=10um, d_ITO=50nm, f=1MHz, T=300K (eps_r=3.9, tand=1.3e-3)
    R_sq= 1.00e+01: S_par(full)=1.3184e-12 | ITO=1.318e-12, SiO2=2.212e-20 | ratio/bare=3.507e-04 | err=8.69e-06
    R_sq= 1.15e+02: S_par(full)=1.5162e-11 | ITO=1.516e-11, SiO2=2.326e-18 | ratio/bare=4.033e-03 | err=1.06e-06
    R_sq= 1.00e+03: S_par(full)=1.3182e-10 | ITO=1.318e-10, SiO2=1.361e-16 | ratio/bare=3.506e-02 | err=5.64e-07
    R_sq= 2.86e+04: S_par(full)=3.7540e-09 | ITO=3.754e-09, SiO2=6.237e-14 | ratio/bare=9.985e-01 | err=4.97e-07
    R_sq= 1.00e+06: S_par(full)=1.1823e-07 | ITO=1.182e-07, SiO2=2.349e-11 | ratio/bare=3.145e+01 | err=2.02e-06
    R_sq= 1.00e+07: S_par(full)=7.0781e-07 | ITO=7.074e-07, SiO2=4.964e-10 | ratio/bare=1.883e+02 | err=6.62e-05
    R_sq= 5.25e+07: S_par(full)=1.1918e-06 | ITO=1.190e-06, SiO2=2.019e-09 | ratio/bare=3.170e+02 | err=4.67e-04
    R_sq= 1.00e+08: S_par(full)=1.0842e-06 | ITO=1.082e-06, SiO2=2.743e-09 | ratio/bare=2.884e+02 | err=8.58e-04
    R_sq= 1.00e+10: S_par(full)=2.6504e-08 | ITO=2.117e-08, SiO2=3.759e-09 | ratio/bare=7.050e+00 | err=5.96e-02
    R_sq=   bare  : S_par(full)=3.7597e-09 | ITO=0.000e+00, SiO2=3.760e-09 | ratio/bare=1.000e+00 | err=1.70e-08
  [PASS] Retarded 4-layer Maxwell agrees with thin-sheet theorem to <1e-5 for R_sq <= 1e6 Ohm/sq.
  Infinite-sheet break-even R_sq_break = 2.864e+04 Ohm/sq (good-shield approx 2.852e+04); continuous peak at R_sq_peak = 5.247e+07 Ohm/sq (S_peak/S_bare = 317.1x!).
  Screening crossover at R_sq=115 Ohm/sq: f_scr = 38.95 GHz (92.1 dB at 1 MHz; 77.3-94.9 dB across R_sq = 700-82 Ohm/sq).

[3] FINITE GROUNDED-RIM CIRCULAR ITO DISK JOHNSON-NYQUIST THEOREM
    a/h=0.10: F_perp=9.80296e-05 (1/F=10201.0x), F_par=3.65784e-07 (1/F=2733856.7x)
    a/h=0.20: F_perp=1.47929e-03 (1/F=  676.0x), F_par=2.17557e-05 (1/F=  45965.1x)
    a/h=0.30: F_perp=6.81761e-03 (1/F=  146.7x), F_par=2.20254e-04 (1/F=   4540.2x)
    a/h=0.50: F_perp=4.00000e-02 (1/F=   25.0x), F_par=3.34022e-03 (1/F=    299.4x)
    a/h=1.00: F_perp=2.50000e-01 (1/F=    4.0x), F_par=6.37085e-02 (1/F=     15.7x)
    a/h=2.00: F_perp=6.40000e-01 (1/F=    1.6x), F_par=3.48854e-01 (1/F=      2.9x)
    a/h=5.00: F_perp=9.24556e-01 (1/F=    1.1x), F_par=7.91727e-01 (1/F=      1.3x)
  [PASS] Closed-form F_perp(u) and F_par(u) match quadrature to max rel err = 2.57e-12.
  Contact-resistance amplification at a=15um, h=50um: S_perp^contact / S_perp^sheet = 23.06 * (R_c / R_sq).
  [PASS] Square-vs-equal-area-disk Saint-Venant limit (L/h=1e-3): perp=0.88326, off-ctr par=0.88327 (exact P(sq)/P(disk)=0.88327), ctr par=0.91602.
  Exact 2D spectral square patch [-L/2,L/2]^2 vs equal-area disk (a_eq = L/sqrt(pi)):
    Niffenegger 20x20um (h=55um): S_sq/S_disk(a_eq) = perp 0.88431, ctr-par 0.91190, off-par(u0=0.5) 0.88421 (<1, disk conservative)
    Knollmann   30x30um (h=50um): S_sq/S_disk(a_eq) = perp 0.88657, ctr-par 0.90671, off-par(u0=0.5) 0.88644 (<1, disk conservative)
    Large       50x50um (h=50um): S_sq/S_disk(a_eq) = perp 0.89432, ctr-par 0.89999, off-par(u0=0.5) 0.89506 (<1, disk conservative)

[4] AXISYMMETRIC TFSF FEM: VALIDATION, FINITE APERTURES & ANNULAR RIM GAPS
  [PASS] Infinite-plane FEM vs retarded Sommerfeld: par err=0.023%, perp err=0.030%.
  Bare unshielded circular aperture in metal plane (h=50um, t_ox=10um, f=1MHz, 300K):
    a= 5.0um (a/h=0.10): S_par=1.862e-13 (    27.2 q/s Ca+), S_perp=6.326e-11 (   9223.5 q/s Ca+) | Sz/Sp=339.7x
    a=10.0um (a/h=0.20): S_par=5.623e-12 (   819.9 q/s Ca+), S_perp=4.623e-10 (  67409.8 q/s Ca+) | Sz/Sp= 82.2x
    a=15.0um (a/h=0.30): S_par=3.709e-11 (  5408.4 q/s Ca+), S_perp=1.310e-09 ( 191028.0 q/s Ca+) | Sz/Sp= 35.3x
    a=25.0um (a/h=0.50): S_par=3.036e-10 ( 44266.6 q/s Ca+), S_perp=3.714e-09 ( 541582.5 q/s Ca+) | Sz/Sp= 12.2x
    a=50.0um (a/h=1.00): S_par=2.006e-09 (292440.2 q/s Ca+), S_perp=7.121e-09 (1038386.7 q/s Ca+) | Sz/Sp=  3.6x
  Annular rim-gap dielectric leakage around ITO disk in a=15um aperture (h=50um, t_ox=10um, 300K, 1MHz):
    gap=0.5um: S_par=1.501e-13 ( 0.40% bare), S_perp=1.403e-12 ( 0.11% bare;   4.4 q/s Ca+ @ 6.5K)
    gap=1.0um: S_par=7.236e-13 ( 1.95% bare), S_perp=7.025e-12 ( 0.54% bare;  22.2 q/s Ca+ @ 6.5K)
    gap=2.0um: S_par=2.988e-12 ( 8.06% bare), S_perp=3.138e-11 ( 2.40% bare;  99.2 q/s Ca+ @ 6.5K)
    gap=5.0um: S_par=1.494e-11 (40.27% bare), S_perp=2.025e-10 (15.46% bare; 639.8 q/s Ca+ @ 6.5K)

[5] 3D SLIT FEM: KNOLLMANN PARAMETRIC SPLIT-GAP BOUND & NIFFENEGGER PARAMETRIC AUDIT
  5a. Knollmann et al. (2505.01412) parametric central split-ITO gap bound
      (published: 88Sr+, h=50um, t_ox=10um; parametric g at nominal f=1MHz, T=6.5K & 300K):
    g= 1.0um | 6.5K ndot_Sr+(x,y,z)=( 0.00,   2.11,   5.78) q/s | 300K ndot_Sr+(y,z)=(  97.5,   266.7) q/s
    g= 2.0um | 6.5K ndot_Sr+(x,y,z)=( 0.00,   9.75,  26.66) q/s | 300K ndot_Sr+(y,z)=( 449.8,  1230.5) q/s
    g= 5.0um | 6.5K ndot_Sr+(x,y,z)=( 0.14,  67.22, 184.07) q/s | 300K ndot_Sr+(y,z)=(3102.6,  8495.7) q/s
    g=10.0um | 6.5K ndot_Sr+(x,y,z)=( 2.33, 267.78, 734.02) q/s | 300K ndot_Sr+(y,z)=(12359.3, 33878.0) q/s
    -> Max central split-ITO gap for ndot_z <= 4 q/s (88Sr+, 1MHz): g_max(6.5K)=0.83 um, g_max(300K)=0.12 um.

  5b. Niffenegger et al. (2001.05052) Parametric & Illustrative Audit
      Published: 88Sr+, h=55um, t_ox=10um PECVD SiO2, four 20x20um^2 apertures (a_eff=11.28um),
      d_ITO=20nm, T=7.0K, f_y=1.4MHz, ndot_y(meas)=640+/-200 q/s (S_E=1.35e-11 V^2 m^-2 Hz^-1).
      Unstated in 2001.05052 text (scanned parametrically): R_sq, gap positions (x_in, x_out), gap width g, PECVD tan(delta).
      (i) ITO Johnson-Nyquist sensitivity to unstated R_sq at T=7.0K (6.5K values = 0.929x):
        R_sq=  83 Ohm/sq (rho@20nm=1.66e-06 Ohm*m): disk_par=0.00025, disk_off_peak=0.0065, disk_perp=0.0326, inf_par= 10.00 q/s
        R_sq= 300 Ohm/sq (rho@20nm=6.00e-06 Ohm*m): disk_par=0.00091, disk_off_peak=0.0236, disk_perp=0.1179, inf_par= 36.15 q/s
        R_sq= 500 Ohm/sq (rho@20nm=1.00e-05 Ohm*m): disk_par=0.00152, disk_off_peak=0.0393, disk_perp=0.1966, inf_par= 60.25 q/s
        R_sq=1000 Ohm/sq (rho@20nm=2.00e-05 Ohm*m): disk_par=0.00304, disk_off_peak=0.0787, disk_perp=0.3931, inf_par=120.49 q/s
        R_sq=3000 Ohm/sq (rho@20nm=6.00e-05 Ohm*m): disk_par=0.00912, disk_off_peak=0.2361, disk_perp=1.1794, inf_par=361.48 q/s
        -> Reaching 640 q/s axial thermally at 7.0K requires infinite-sheet R_sq=5312 Ohm/sq or contact R_c=3.24e+05 Ohm.
      (ii) Illustrative 4-gap dielectric-loss scan vs inner gap position x_in (g=5um, w_RF=60um -> x_out=x_in+65um):
           [T=7.0K (and T=6.5K in brackets) at fused-silica tand=1.3e-3; PECVD tand=1e-2 is 7.69x]:
        x_in=  20um, x_out=   85um, g=5um | y(ax)=28.59 [26.55] q/s, z=53.95 q/s | y@tand=1e-2: 219.9 q/s
        x_in=  25um, x_out=   90um, g=5um | y(ax)=22.41 [20.81] q/s, z=35.61 q/s | y@tand=1e-2: 172.4 q/s
        x_in=  35um, x_out=  100um, g=5um | y(ax)=12.94 [12.02] q/s, z=13.12 q/s | y@tand=1e-2:  99.5 q/s
        x_in=  45um, x_out=  110um, g=5um | y(ax)= 6.99 [ 6.49] q/s, z= 3.93 q/s | y@tand=1e-2:  53.8 q/s
        x_in=  50um, x_out=  115um, g=5um | y(ax)= 5.09 [ 4.73] q/s, z= 2.04 q/s | y@tand=1e-2:  39.2 q/s
        x_in=  55um, x_out=  120um, g=5um | y(ax)= 3.70 [ 3.44] q/s, z= 1.06 q/s | y@tand=1e-2:  28.5 q/s
        x_in=  65um, x_out=  130um, g=5um | y(ax)= 1.97 [ 1.83] q/s, z= 0.40 q/s | y@tand=1e-2:  15.2 q/s
        x_in=  75um, x_out=  140um, g=5um | y(ax)= 1.07 [ 1.00] q/s, z= 0.31 q/s | y@tand=1e-2:   8.2 q/s
      (iii) Illustrative 4-gap width scan g in {3, 5, 10} um at 3 representative layouts (T=7.0K [6.5K]):
        Close-in (prior layout) (x_in=25, x_out=115, g= 3.0um): y= 7.96 [ 7.39], z= 13.28 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:  30.6.. 61.2 q/s
        Close-in (prior layout) (x_in=25, x_out=115, g= 5.0um): y=21.96 [20.39], z= 35.36 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:  84.5..168.9 q/s
        Close-in (prior layout) (x_in=25, x_out=115, g=10.0um): y=76.93 [71.44], z=113.25 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2: 295.9..591.8 q/s
        Intermediate            (x_in=40, x_out=100, g= 3.0um): y= 3.53 [ 3.28], z=  2.85 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:  13.6.. 27.2 q/s
        Intermediate            (x_in=40, x_out=100, g= 5.0um): y= 9.53 [ 8.85], z=  7.28 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:  36.6.. 73.3 q/s
        Intermediate            (x_in=40, x_out=100, g=10.0um): y=32.79 [30.45], z= 21.92 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2: 126.1..252.2 q/s
        Wide-center             (x_in=55, x_out=120, g= 3.0um): y= 1.36 [ 1.26], z=  0.41 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:   5.2.. 10.4 q/s
        Wide-center             (x_in=55, x_out=120, g= 5.0um): y= 3.70 [ 3.44], z=  1.06 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:  14.2.. 28.5 q/s
        Wide-center             (x_in=55, x_out=120, g=10.0um): y=12.64 [11.74], z=  3.21 q/s (tand=1.3e-3) | y@tand=5e-3..1e-2:  48.6.. 97.3 q/s
      [PASS] Inner-pair gaps account for 95.7% of total 4-gap axial noise (at x_in=40, x_out=100um, g=5um),
             matching R_gap^-7 = (x_gap^2 + h^2)^(-7/2) scaling and dropping below 5 q/s for x_in >= 50-55um.

[6] PHOTOCHARGING SCREENING, RC/RF PHASE LAG & CHARGED-GAP FRINGING
  [PASS] Closed-form photocharging Ez verified vs quadrature (rel err=2.15e-15).
    a=15.0um, h= 50.0um, R_sq=1.2e+02: Vmax(100nA)=9.15e-07V, Ez=7.55e-04V/m | tau_RC=1.54e-14s, dphi(16/50MHz)=1.55e-06/4.85e-06 rad
    a=15.0um, h= 50.0um, R_sq=7.0e+02: Vmax(100nA)=5.57e-06V, Ez=4.60e-03V/m | tau_RC=9.40e-14s, dphi(16/50MHz)=9.45e-06/2.95e-05 rad
    a=15.0um, h= 50.0um, R_sq=1.0e+03: Vmax(100nA)=7.96e-06V, Ez=6.57e-03V/m | tau_RC=1.34e-13s, dphi(16/50MHz)=1.35e-05/4.22e-05 rad
    a=15.0um, h= 50.0um, R_sq=1.0e+04: Vmax(100nA)=7.96e-05V, Ez=6.57e-02V/m | tau_RC=1.34e-12s, dphi(16/50MHz)=1.35e-04/4.22e-04 rad
    a=45.1um, h=100.0um, R_sq=2.0e+06: Vmax(100nA)=1.59e-02V, Ez=1.34e+01V/m | tau_RC=2.43e-09s, dphi(16/50MHz)=2.44e-01/7.63e-01 rad
  Charged aperture (sigma=10 e/um^2, Bruff 2025; h=50um, a=15um, t_ox=10um):
    Bare aperture : V_max=0.295 V, Ez=321.26 V/m
    Annular gap=0.5um: V_max=0.0059 V, Ez=0.370 V/m (58.8 dB suppression)
    Annular gap=1.0um: V_max=0.0149 V, Ez=1.921 V/m (44.5 dB suppression)
    Annular gap=2.0um: V_max=0.0335 V, Ez=8.756 V/m (31.3 dB suppression)
    Annular gap=5.0um: V_max=0.0878 V, Ez=55.200 V/m (15.3 dB suppression)

[7] MATCHED-APERTURE DIFFERENTIAL (ITO vs BARE SiO2, a=15um, R_sq=115 Ohm/sq, t_ox=10um, 1MHz)
  Species: 40Ca+ (and 171Yb+ = 0.234x, 88Sr+ = 0.455x, 137Ba+ = 0.292x)
    h= 30um, T=300.0K | Bare(p,z)=(219953.4, 2988729.6) | ITO-JN(p,z)=(20.513, 491.29) | R_brk(p,z)=(1.2e+06, 7.0e+05) Ohm/sq
    h= 30um, T=  6.5K | Bare(p,z)=(  4765.7,   64755.8) | ITO-JN(p,z)=(0.444,  10.64) | R_brk(p,z)=(1.2e+06, 7.0e+05) Ohm/sq
    h= 50um, T=300.0K | Bare(p,z)=(  5408.4,  191028.0) | ITO-JN(p,z)=(0.487,  30.14) | R_brk(p,z)=(1.3e+06, 7.3e+05) Ohm/sq
    h= 50um, T=  6.5K | Bare(p,z)=(   117.2,    4138.9) | ITO-JN(p,z)=(0.011,   0.65) | R_brk(p,z)=(1.3e+06, 7.3e+05) Ohm/sq
    h=100um, T=300.0K | Bare(p,z)=(    24.9,    3433.6) | ITO-JN(p,z)=(0.002,   0.54) | R_brk(p,z)=(1.3e+06, 7.4e+05) Ohm/sq
    h=100um, T=  6.5K | Bare(p,z)=(     0.5,      74.4) | ITO-JN(p,z)=(0.000,   0.01) | R_brk(p,z)=(1.3e+06, 7.4e+05) Ohm/sq
  Secular-frequency spectrum (h=50um, a=15um, T=6.5K, 40Ca+, R_sq=115 Ohm/sq):
    f=0.5MHz | Bare S_z=5.68e-11 (16555.8 q/s) | ITO-JN S_z=4.48e-15 ( 1.31 q/s) | Net Delta_ndot_z=-16554.5 q/s | R_brk_z=1.5e+06 Ohm/sq
    f=1.0MHz | Bare S_z=2.84e-11 ( 4138.9 q/s) | ITO-JN S_z=4.48e-15 ( 0.65 q/s) | Net Delta_ndot_z= -4138.3 q/s | R_brk_z=7.3e+05 Ohm/sq
    f=2.0MHz | Bare S_z=1.42e-11 ( 1034.7 q/s) | ITO-JN S_z=4.48e-15 ( 0.33 q/s) | Net Delta_ndot_z= -1034.4 q/s | R_brk_z=3.6e+05 Ohm/sq
    f=5.0MHz | Bare S_z=5.68e-12 (  165.6 q/s) | ITO-JN S_z=4.48e-15 ( 0.13 q/s) | Net Delta_ndot_z=  -165.4 q/s | R_brk_z=1.5e+05 Ohm/sq

[8] COUPLED PARETO FEASIBILITY WINDOWS (ALL 4 BUDGETS SIMULTANEOUSLY)
  Budgets: T >= 80% at ALL species wavelengths; ndot_perp <= 4 q/s (eps_h<=1e-4, tau_g=50us, 1MHz);
           dphi_RF(16MHz) <= 1e-3 rad; Ez_photo(100nA) <= 1 V/m. Aperture a=15um, t_ox=10um.
  Max allowed R_sq (Ohm/sq) from ITO Johnson-Nyquist budget (ndot_perp <= 4 q/s):
    h= 30um, T=300.0K | Ca40:disk<=    0.9 (inf<=  0.0) | Sr88:disk<=    2.1 (inf<=  0.1) | Ba137:disk<=    3.2 (inf<=  0.1) | Yb171:disk<=    4.0 (inf<=  0.2)
    h= 30um, T=  6.5K | Ca40:disk<=   43.2 (inf<=  1.7) | Sr88:disk<=   95.0 (inf<=  3.8) | Ba137:disk<=  147.9 (inf<=  5.9) | Yb171:disk<=  184.7 (inf<=  7.4)
    h= 50um, T=300.0K | Ca40:disk<=   15.2 (inf<=  0.1) | Sr88:disk<=   33.5 (inf<=  0.2) | Ba137:disk<=   52.2 (inf<=  0.4) | Yb171:disk<=   65.2 (inf<=  0.4)
    h= 50um, T=  6.5K | Ca40:disk<=  703.6 (inf<=  4.8) | Sr88:disk<= 1547.8 (inf<= 10.6) | Ba137:disk<= 2410.6 (inf<= 16.4) | Yb171:disk<= 3009.7 (inf<= 20.5)
    h=100um, T=300.0K | Ca40:disk<=  858.6 (inf<=  0.4) | Sr88:disk<= 1888.7 (inf<=  0.9) | Ba137:disk<= 2941.5 (inf<=  1.4) | Yb171:disk<= 3672.6 (inf<=  1.8)
    h=100um, T=  6.5K | Ca40:disk<=39628.1 (inf<= 19.2) | Sr88:disk<=87169.7 (inf<= 42.2) | Ba137:disk<=135759.7 (inf<= 65.7) | Yb171:disk<=169505.4 (inf<= 82.1)

  Optical + Electrical Joint Feasibility Summary (h=50um, a=15um, 1MHz, T_min>=80%):
  -- Film class: annealed (mu=38.9 cm^2/Vs) --
    Yb171 [300K-disk, R<=  65.2]: PASS (max T_AR= 97.6%, max T_bare= 88.8%; viable d=[19,120]nm, R=[10.3,65.2] Ohm/sq)
    Yb171 [6.5K-disk, R<=3009.7]: PASS (max T_AR= 98.1%, max T_bare= 89.1%; viable d=[15,120]nm, R=[10.3,1069.7] Ohm/sq)
    Yb171 [6.5K-full, R<=  20.5]: PASS (max T_AR= 92.9%, max T_bare= 88.8%; viable d=[62,120]nm, R=[10.3,20.4] Ohm/sq)
    Yb171 [300K-full, R<=   0.4]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Ca40  [300K-disk, R<=  15.2]: PASS (max T_AR= 92.4%, max T_bare= 90.3%; viable d=[82,120]nm, R=[10.3,15.2] Ohm/sq)
    Ca40  [6.5K-disk, R<= 703.6]: PASS (max T_AR= 98.5%, max T_bare= 90.8%; viable d=[15,120]nm, R=[10.3,699.1] Ohm/sq)
    Ca40  [6.5K-full, R<=   4.8]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Ca40  [300K-full, R<=   0.1]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Sr88  [300K-disk, R<=  33.5]: PASS (max T_AR= 94.3%, max T_bare= 86.4%; viable d=[37,120]nm, R=[10.3,33.5] Ohm/sq)
    Sr88  [6.5K-disk, R<=1547.8]: PASS (max T_AR= 98.8%, max T_bare= 92.0%; viable d=[15,120]nm, R=[10.3,1069.7] Ohm/sq)
    Sr88  [6.5K-full, R<=  10.6]: PASS (max T_AR= 80.1%, max T_bare= 69.2%; viable d=[120,120]nm, R=[10.3,10.3] Ohm/sq)
    Ba137 [300K-disk, R<=  52.2]: PASS (max T_AR= 90.8%, max T_bare= 84.6%; viable d=[24,120]nm, R=[24.1,52.2] Ohm/sq)
    Ba137 [6.5K-disk, R<=2410.6]: PASS (max T_AR= 99.3%, max T_bare= 93.3%; viable d=[15,120]nm, R=[24.1,1069.7] Ohm/sq)
    Ba137 [6.5K-full, R<=  16.4]: FAIL (best T_AR= 70.7% in d=[15,120]nm, ne=[1e20,1.3e21])
    Be9   [300K-disk, R<=   3.4]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Be9   [6.5K-disk, R<= 158.7]: PASS (max T_AR= 95.3%, max T_bare= 84.5%; viable d=[15,104]nm, R=[11.9,158.2] Ohm/sq)
    Be9   [6.5K-full, R<=   1.1]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
  -- Film class: ibs_lowT (mu=29.7 cm^2/Vs) --
    Yb171 [300K-disk, R<=  65.2]: PASS (max T_AR= 93.7%, max T_bare= 82.7%; viable d=[25,104]nm, R=[15.5,65.1] Ohm/sq)
    Yb171 [6.5K-disk, R<=3009.7]: PASS (max T_AR= 95.6%, max T_bare= 85.0%; viable d=[15,104]nm, R=[15.5,1401.0] Ohm/sq)
    Yb171 [6.5K-full, R<=  20.5]: PASS (max T_AR= 85.4%, max T_bare= 82.7%; viable d=[82,104]nm, R=[15.5,20.1] Ohm/sq)
    Yb171 [300K-full, R<=   0.4]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Ca40  [300K-disk, R<=  15.2]: PASS (max T_AR= 85.1%, max T_bare= 78.4%; viable d=[109,120]nm, R=[13.5,15.0] Ohm/sq)
    Ca40  [6.5K-disk, R<= 703.6]: PASS (max T_AR= 96.8%, max T_bare= 87.9%; viable d=[15,120]nm, R=[13.5,701.2] Ohm/sq)
    Ca40  [6.5K-full, R<=   4.8]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Ca40  [300K-full, R<=   0.1]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Sr88  [300K-disk, R<=  33.5]: PASS (max T_AR= 90.2%, max T_bare= 83.1%; viable d=[49,120]nm, R=[15.8,33.5] Ohm/sq)
    Sr88  [6.5K-disk, R<=1547.8]: PASS (max T_AR= 97.4%, max T_bare= 89.7%; viable d=[15,120]nm, R=[15.8,1401.0] Ohm/sq)
    Sr88  [6.5K-full, R<=  10.6]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Ba137 [300K-disk, R<=  52.2]: PASS (max T_AR= 84.8%, max T_bare= 83.0%; viable d=[32,120]nm, R=[39.4,52.2] Ohm/sq)
    Ba137 [6.5K-disk, R<=2410.6]: PASS (max T_AR= 98.3%, max T_bare= 91.9%; viable d=[15,120]nm, R=[39.4,1401.0] Ohm/sq)
    Ba137 [6.5K-full, R<=  16.4]: FAIL (best T_AR= 56.5% in d=[15,120]nm, ne=[1e20,1.3e21])
    Be9   [300K-disk, R<=   3.4]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])
    Be9   [6.5K-disk, R<= 158.7]: PASS (max T_AR= 84.1%, max T_bare= 69.0%; viable d=[15,23]nm, R=[70.4,132.9] Ohm/sq)
    Be9   [6.5K-full, R<=   1.1]: FAIL (best T_AR=  0.0% in d=[15,120]nm, ne=[1e20,1.3e21])

ALL ASSERTIONS PASSED. Total runtime: 15.48 s
```

---

## Sources

1. K. R. Brown, J. Chiaverini, J. M. Sage, and H. Häffner, *Materials challenges for trapped-ion quantum computers*, Nature Reviews Materials **6**, 892–905 (2021), [arXiv:2009.00568](https://arxiv.org/abs/2009.00568).
2. E. Jansson, V. Scheuer, E. Jordan, K. Kostourou, and T. E. Mehlstäubler, *Indium tin oxide combined with anti-reflective coatings with high transmittance for wavelengths < 400 nm*, Applied Optics (2025), [arXiv:2411.10361](https://arxiv.org/abs/2411.10361).
3. F. W. Knollmann *et al.*, *Collection of fluorescence from an ion using trap-integrated photonics* (2025), [arXiv:2505.01412](https://arxiv.org/abs/2505.01412).
4. G. Du, E. Jordan, and T. E. Mehlstäubler, *Electric field distortions in surface ion traps with integrated nanophotonics* (2025), [arXiv:2503.20387](https://arxiv.org/abs/2503.20387).
5. R. J. Niffenegger *et al.*, *Integrated multi-wavelength control of an ion qubit*, Nature **586**, 538–542 (2020), [arXiv:2001.05052](https://arxiv.org/abs/2001.05052).
6. J. M. Sage, A. J. Kerman, and J. Chiaverini, *Loading of a surface-electrode ion trap from a remote, precooled source*, Phys. Rev. A **86**, 013417 (2012), [arXiv:1205.6379](https://arxiv.org/abs/1205.6379).
7. K. K. Mehta *et al.*, *Ion traps fabricated in a CMOS foundry*, Appl. Phys. Lett. **105**, 044103 (2014), [arXiv:1406.3643](https://arxiv.org/abs/1406.3643).
8. C. D. Bruzewicz, J. M. Sage, and J. Chiaverini, *Measurement of ion motional heating rates over a range of trap frequencies and temperatures*, Phys. Rev. A **91**, 041402 (2015), [arXiv:1412.5119](https://arxiv.org/abs/1412.5119).
9. K. K. Mehta *et al.*, *Integrated optical addressing of an ion qubit*, Nat. Nanotechnol. **11**, 1066–1070 (2016), [arXiv:1510.05618](https://arxiv.org/abs/1510.05618).
10. A. M. Eltony, S. X. Wang, G. M. Akselrod, P. F. Herskind, and I. L. Chuang, *Transparent ion trap with integrated photodetector*, Appl. Phys. Lett. **102**, 054106 (2013), [arXiv:1212.1443](https://arxiv.org/abs/1212.1443).
11. M. Ivory *et al.*, *Integrated optical addressing of a trapped ytterbium ion*, Phys. Rev. X **11**, 041033 (2021), [arXiv:2011.12376](https://arxiv.org/abs/2011.12376).
12. M. Teller *et al.*, *Heating of a trapped ion induced by dielectric materials*, Phys. Rev. Lett. **126**, 230505 (2021), [arXiv:2103.13846](https://arxiv.org/abs/2103.13846).
13. M. Bruff, L. Sonderhouse, K. N. David, J. Stuart, D. H. Slichter, and D. Leibfried, *Compatibility of trapped ions and dielectrics at cryogenic temperatures* (2025), [arXiv:2506.15057](https://arxiv.org/abs/2506.15057).
14. M. Kumph, C. Henkel, P. Rabl, M. Brownnutt, and R. Blatt, *Electric-field noise above a thin dielectric layer on metal electrodes*, New J. Phys. **18**, 023020 (2016), [arXiv:1511.00624](https://arxiv.org/abs/1511.00624).
15. M. Brownnutt, M. Kumph, P. Rabl, and R. Blatt, *Ion-trap measurements of electric-field noise near surfaces*, Rev. Mod. Phys. **87**, 1419–1482 (2015), [arXiv:1409.6572](https://arxiv.org/abs/1409.6572).
16. M. Harlander, M. Brownnutt, W. Hänsel, and R. Blatt, *Trapped-ion probing of light-induced charging effects on dielectrics*, New J. Phys. **12**, 093035 (2010), [arXiv:1004.4842](https://arxiv.org/abs/1004.4842).
17. A. Minenkov *et al.*, *Monitoring the electrochemical failure of indium tin oxide electrodes via operando ellipsometry*, ACS Appl. Mater. Interfaces **16**, 9517–9531 (2024), [doi:10.1021/acsami.3c17923](https://doi.org/10.1021/acsami.3c17923) — tabulated $n,k$ dataset opened directly from [refractiveindex.info-database (`Minenkov-glass.yml`)](https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/other/mixed%20crystals/In2O3-SnO2/nk/Minenkov-glass.yml).
18. I. H. Malitson, *Interspecimen comparison of the refractive index of fused silica*, J. Opt. Soc. Am. **55**, 1205–1208 (1965), [doi:10.1364/JOSA.55.001205](https://doi.org/10.1364/JOSA.55.001205) — Sellmeier coefficients opened directly from [refractiveindex.info-database (`Malitson.yml`)](https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/SiO2/nk/Malitson.yml).
19. OpenRSI Physics Commons problem PC-3346 (<https://openrsi.foundation/openrsi-physics/#commons/p/PC-3346>) and revision thread [Issue #12800](https://github.com/OpenRSI-Foundation/physics-commons/issues/12800).

---

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` for `"PC-3346"` and `"PC-003346"` returns only issue #12800 (the prior submission of this work, revised here). Relative to the published literature through December 2026:

| Aspect | Prior Published Work | This Contribution (PC-3346) |
|---|---|---|
| **Optical band, ENZ bound & AR limit** | Jansson *et al.* (`2411.10361`): $330\text{--}1000\text{ nm}$ IBS ITO+AR on GRIN lenses ($80\%$ at $370\text{ nm}$, $R_\square=115\,\Omega/\square$); Knollmann *et al.* (`2505.01412`): $-0.3\text{ dB}$ at $422\text{ nm}$ for $50\text{ nm}$ ITO. | Unified causal Drude+2L model across **$300\text{--}2000\text{ nm}$** coupled self-consistently to $R_\square$, strict analytical lossless-AR bound $T_{\rm AR,max} = Y_0/\operatorname{Re}(\alpha\beta^*)$, and exact ENZ carrier-density ceiling **$n_e < 3.86\times 10^{20}\ \text{cm}^{-3}$** (annealed) / **$4.19\times 10^{20}\ \text{cm}^{-3}$** (IBS) at $m^*=0.35\,m_e$ for $\lambda_{\rm ENZ} > 2000\text{ nm}$ (with $m^*$ and $\mu_e$ sensitivity). |
| **Multilayer thermal noise & screening** | Kumph *et al.* (`1511.00624`): bare metal or dielectric-on-metal infinite planes; Teller *et al.* (`2103.13846`) & Bruff *et al.* (`2506.15057`): bare unshielded $\text{SiO}_2$ fibers. | Full 4-layer retarded Sommerfeld integral and thin-sheet theorem for **ITO-over-$\text{SiO}_2$-on-metal**: quantifies $92.1\text{ dB}$ $\text{SiO}_2$ screening at $115\,\Omega/\square$, break-even $R_{\square,\rm break} = 2.86\times 10^4\,\Omega/\square$, and a $317.1\times$ resonant noise amplification peak at $R_\square^{\rm peak} = 5.25\times 10^7\,\Omega/\square$. |
| **Finite-aperture ITO Johnson noise** | Only infinite thin-film formula $S_{E,\perp}^\infty = k_B T R_\square/(2\pi h^2)$ (`1511.00624`) or lumped circuit Johnson noise (`1409.6572`). | Closed-form grounded-rim circular-disk factors $F_\perp^{\rm JN}(u) = u^4/(1+u^2)^2$ and $F_\parallel^{\rm JN}(u) = (T-1)^3(T^2+4T+1)/[T^4(T+1)]$ ($146.7\times$ and $4{,}540\times$ suppression at $a/h=0.30$), $23.06\,R_c/R_\square$ step-edge contact-resistance amplification, and a Saint-Venant torsional-rigidity proof + 2D spectral Poisson verification showing the equal-area circular disk strictly upper-bounds square apertures ($0.883\text{--}0.912\times$ for $20\text{--}50\,\mu\text{m}$ squares). |
| **RF distortion threshold** | Du *et al.* (`2503.20387`): COMSOL sweep finding $\sigma \gtrsim 10\text{ S/m}$ avoids $16\text{ MHz}$ RF phase shifts, noting impedance network analysis was left for future work. | Closed-form Bessel-mode RC formula $\Delta\phi_{\rm RF} = \Omega_{\rm RF} R_\square \varepsilon_0\varepsilon_r a_{\rm eff}^2/(j_{0,1}^2 t_{\rm ox})$ giving $\Delta\phi_{\rm RF} = 0.244\text{ rad}$ at $\sigma = 10\text{ S/m}$ ($w_a=80\,\mu\text{m}$), explaining their threshold quantitatively. |
| **Trap heating audits & gap limits** | Niffenegger *et al.* (`2001.05052`) left the origin of $640\pm 200\text{ q/s}$ ($20\text{ nm}$ ITO, $7\text{ K}$) unresolved without publishing $R_\square$ or gap layout; Knollmann *et al.* (`2505.01412`) did not bound split-ITO gap dielectric heating. | Rules out intrinsic grounded-rim ITO Johnson noise in `2001.05052` across $R_\square = 83\text{--}3000\,\Omega/\square$ ($\le 0.24\text{ q/s}$ axial per patch), provides illustrative 4-gap $\text{SiO}_2$ sensitivity scans showing steep $(x_{\rm gap}^2+h^2)^{-7/2}$ falloff from $22.0\text{ q/s}$ ($x_{\rm in}=25\,\mu\text{m}$) down to $3.70\text{ q/s}$ ($x_{\rm in}=55\,\mu\text{m}$, $<5\text{ q/s}$) and $1.07\text{ q/s}$ ($x_{\rm in}=75\,\mu\text{m}$) for $5\,\mu\text{m}$ gaps at $\tan\delta=1.3\times 10^{-3}$, and parametrically bounds central split-ITO gaps (`2505.01412`) to $g \le 0.83\,\mu\text{m}$ ($6.5\text{ K}$) / $0.12\,\mu\text{m}$ ($300\text{ K}$). |
| **Joint QIP budget verdict** | Open question (`2009.00568`) with no unified multi-species Pareto window. | Demonstrates that **grounded-rim finite-aperture thin ITO** ($d = 15\text{--}51\text{ nm}$, $n_e \approx 2.0\text{--}3.85\times 10^{20}\ \text{cm}^{-3}$ annealed / $2.0\text{--}4.19\times 10^{20}\ \text{cm}^{-3}$ IBS, $R_\square \approx 82\text{--}701\,\Omega/\square$) satisfies all four budgets simultaneously with $\lambda_{\rm ENZ} > 2000\text{ nm}$ at $6.5\text{ K}, h=50\,\mu\text{m}$ (and $300\text{ K}, h=100\,\mu\text{m}$) across $\text{Yb}^+$, $\text{Ca}^+$, $\text{Sr}^+$, and $\text{Ba}^+$, while **full-chip ITO** and **$300\text{ K}, h=30\,\mu\text{m}$** traps fail the $\epsilon_h \le 10^{-4}$ thermal budget. |
