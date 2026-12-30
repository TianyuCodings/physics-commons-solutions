# [PC-314] Solution: Open-Quantum-System Bounds on Microtubule Electronic Coherence (7.35–8.63 fs Drude HEOM; 3.94–4.37 fs Cumulant FID), Incoherent Transport, and 2D-UV Detectability

## Result

At 310 K ($k_B T=215.46$ cm$^{-1}$) for 8-Trp $\alpha\beta$-tubulin (`1JFF`) and 104-Trp microtubule spirals:

1. **Dynamic dipolar solvation (Echternach 2026, Sec. 3.1.5, 4.2.3):** Echternach scales only *static* Coulomb noise by $(1030/74)^2\approx 194$ ($\approx 20$ ps), leaving dynamic fluctuations open. In linear Onsager–Debye–conductive theory for Trp $^1L_a$ ($\Delta\mu=5.5$ D, $a=3.5$ Å), raising $\varepsilon_0$ from 78.4 (74) to 1030 *increases* $\lambda_{\rm solv}$ by $+2.74\%$ ($+2.92\%$) Onsager ($+2.97$–$+3.15\%$ at $\sigma_\parallel=3$ S/m) and $+2.14$–$+2.28\%$ Born–Pekar; $\tau_{\rm FID}=6.56$–$7.46$ fs and $\tau_{\rm echo}\propto(\tau_D/\varepsilon_0)^{1/3}$ drops ($181.7\to 44.9\to 9.2$ fs at $\tau_D=145$ ps).

2. **Coupling & coherence (Drude HEOM vs. cumulant):** $\mu=6.0$ D ($f=0.6045$, $\tau_{\rm rad}=1.944$ ns) exceeds measured Trp dipoles ($1.68$–$3.45$ D; $J_{\rm NN}=62.82$ cm$^{-1}$ is $3.0$–$12.7\times$ above Strickler–Berg $5$–$20$ cm$^{-1}$). Tubulin Stokes shifts pin $\lambda_{\rm env}=977.5$–$1308.4$ cm$^{-1}$ ($\ge 838.5$ at 327 nm). **Drude-only Padé HEOM (no vibrational mode)** yields $\tau_{\rm sup}=7.35$–$8.63$ fs ($c_{12}=0$; $18.22$ fs at $c_{12}=0.8$). Separately, **2nd-order cumulant ($J=0$, $\lambda_{\rm env}=850$–$1300$)** gives $\tau_{\rm FID}=6.64$–$8.67$ fs (solvent) and $3.94$–$4.37$ fs with the 1588 cm$^{-1}$ mode ($S=0.50$), plus first-$1/e$ $\tau_{\rm echo}=19.6$–$46.6$ fs (solvent) and $8.07$–$8.45$ fs (with 1588).

3. **Phase boundary, Kalra (2023), & localization:** Drude-HEOM oscillations need $\lambda_{\rm env}<\lambda_{\rm crit}(160\text{ fs})=2.14$–$88.77$ cm$^{-1}$ ($J=10$–$101.2$; $8.7$–$1035\times$ below tubulin), zero overshoot, $k_{\rm HEOM}/k_F\le 0.985$. For Kalra ($6.6\pm 0.1$ nm), incoherent hopping at $J=20$ cm$^{-1}$ gives **7.41–12.20 nm** with 1588 cm$^{-1}$ alone ($J_{\rm req}=10.82$–$17.82$), 6.25–10.22 nm adding Jaiswal's 750 cm$^{-1}$ mode, and **4.48–7.24 nm** (bracketing 6.6 nm) *only* with the added 606 cm$^{-1}$ mode at 1000 cm$^{-1}$ ($2\lambda_{\rm tot}=4760$–$5200$, $J_{\rm req}=18.22$–$29.47$); $J=2.51$ gives 0.56–1.53 nm. $N=104$ spirals localize to PR $=1.06$–$1.73$ ($\tau=8.0$–$8.3$ fs).

4. **2D-UV ($^1L_a$-only & $^1L_b$ audit):** In a **$^1L_a$-only model**, $\langle\pi/4,-\pi/4,\pi/2,0\rangle$ nulls diagonal/FRET peaks; $5\sigma$ thresholds ($7$–$20$ fs) are $\mathrm{SNR}_{\rm diag}^{\min}=11.0$–$25.1$ for HS benchmarks (20 ps, 300 fs, Craddock) vs. $4.2\times 10^3$–$4.7\times 10^5$ (Drude-HEOM/$+1588$). **With $^1L_b$** ($\theta_{ab}=85^\circ$–$90^\circ$, $\mu_b/\mu_a=0.455$), single-residue $^1L_a/^1L_b$ coherence survives with weight $1/12$ ($90^\circ$; $R_{\rm intra}=0.0863$, no dilution/ESA cancellation), $49$–$30{,}400\times$ above physiological signals ($T_2=30$–$220$ fs; Yang 2012; Jaiswal 2022) and $0.21$–$1.63\times$ Craddock HS. Separation needs red-edge tuning ($\ge 295$ nm, $\sim 20$ fs), MT-vs-control differencing ($\sqrt{2}\times$ SNR), $\omega_2<500$ cm$^{-1}$ filtering, or late delays ($250$–$600$ fs: differenced SNR $13.6$–$75.3$).

## Claim

partial result

## Which open part

PC-314 asks at physiological temperature and hydration: (i) how long electronic phase coherence persists in intact microtubules, (ii) whether it mediates excitation transport, and (iii) how to distinguish coherent from incoherent transfer via a phase-sensitive observable.

Improving the theoretical/numerical-bound record within equilibrium linear Gaussian spin-boson / Frenkel-exciton theory constrained by published tubulin/microtubule data, this work addresses parts (i)–(ii) by evaluating the open dynamic dipolar-fluctuation question left unanswered in Echternach (2026, `10.3389/fmolb.2026.1840116`, Sec. 3.1.5, 4.2.3) within equilibrium Onsager–Pekar electrodynamics, auditing the $\mu=6.0$ D coupling overestimate in Celardo et al. (2019) / Babcock et al. (2024) / Patwa et al. (2024), computing the converged Drude-bath-only HEOM coherent-oscillation boundary $\lambda_{\rm crit}(J,\tau_c)$, and quantifying the vibrational-model sensitivity of incoherent Förster interpretations of Kalra et al. (2023); for part (iii) it derives $^1L_a$-only double-crossed 2D-UV $5\sigma$ SNR thresholds alongside a single-residue $^1L_a/^1L_b$ contamination/discrimination audit. Direct wet-lab 2D-UV spectroscopy on intact microtubules (with monomer/depolymerization controls and red-edge or late-delay gating) and hypothetical non-equilibrium or strongly non-Gaussian mechanisms remain open.

## Derivation

### 1. Kramers–Kronig / Onsager–Pekar Bound on Dynamic Dipolar Solvation in Nanoconfined Water

Echternach (2026, Sec. 3.1 & 4.1.1) synthesizes the scanning dielectric microscopy measurement by Wang et al. (2025) of an in-plane high-frequency dielectric constant $\varepsilon_\parallel = 1{,}030 \pm 350$ and proton conductivity $\sigma_\parallel \approx 3\text{ S/m}$ at $0.1\text{ kHz}\text{–}1.1\text{ GHz}$ in $h \approx 1.5\text{ nm}$ hBN water channels (decaying to bulk-like $\varepsilon_\parallel \approx 74 \pm 17$ for $h > 4\text{ nm}$). Crucially, Echternach (2026, Sec. 3.1.5) applies $\Gamma \propto 1/\varepsilon^2$ scaling **only to static electrostatic contributions**—yielding a conditional single-channel static-Coulomb estimate $(\varepsilon_{\parallel,\text{conf}}/\varepsilon_{\parallel,\text{bulk}})^2 \approx (1{,}030/74)^2 \approx 194$, extending Tegmark's $\tau_T \approx 10^{-13}\text{ s}$ to $\tau \approx 2 \times 10^{-11}\text{ s}$ ($20\text{ ps}$, Sec. 4.1.1)—while explicitly stating that *"whether dynamic fluctuations are also suppressed remains unknown"* (Sec. 3.1.5) and flagging superionic proton conduction as a potential noise source (Sec. 4.2.3).

We evaluate that open dynamic-fluctuation channel for a neutral dipolar Trp $^1L_a$ transition inside equilibrium linear-response cavity electrodynamics:

1. **Frequency separation:** Wang et al. (2025) measure $\varepsilon_\parallel$ at $\nu \le 1.1\text{ GHz}$ ($\tilde{\nu} \le 0.037\text{ cm}^{-1}$), which lies $5.9 \times 10^3\times$ below the thermal fluctuation frequency $k_B T/h = 6.459\text{ THz}$ ($215.46\text{ cm}^{-1}$) at $310\text{ K}$ and $\sim 10^6\times$ below the $280\text{ nm}$ ($1.07 \times 10^{15}\text{ Hz}$) optical transition where $\varepsilon_\infty = n^2 \approx 1.777$ (water) or $2.10$ (protein).
2. **Kramers–Kronig sum rule for dipolar solvation (Onsager cavity and Born–Pekar):**
   An electrically neutral Trp $^1L_a$ excitation undergoes a permanent dipole change $|\Delta\vec{\mu}| = |\vec{\mu}_{^1L_a} - \vec{\mu}_{S_0}| \approx 5\text{–}6\text{ D}$ ($5.9\text{–}6.2 \pm 0.4\text{ D}/f$, Pierce & Boxer 1995) inside an effective molecular cavity of radius $a$ (with $\varepsilon_c = 1$). The linear reaction-field susceptibility is $\chi_R(\omega) = \frac{1}{4\pi\epsilon_0 a^3} f_{\text{Ons}}(\varepsilon(\omega))$, with
   $$f_{\text{Ons}}(\varepsilon) = \frac{2(\varepsilon - 1)}{2\varepsilon + 1}.$$
   By the fluctuation–dissipation theorem, the bath spectral density is $J_{\text{solv}}(\omega) = (\Delta\mu)^2 \operatorname{Im}\chi_R(\omega)$. Because $\chi_R(\omega) - \chi_R(\infty)$ is analytic in the upper half-plane for any passive linear dielectric ($\operatorname{Im}\varepsilon(\omega) \ge 0$ for $\omega > 0$), the Kramers–Kronig dispersion relation fixes the total dipolar solvation reorganization energy:
   $$\lambda_{\text{solv}} = \frac{1}{\pi}\int_0^\infty \frac{J_{\text{solv}}(\omega)}{\omega}\,d\omega = \frac{(\Delta\mu)^2}{8\pi\epsilon_0 a^3}\Big[f_{\text{Ons}}(\varepsilon_0) - f_{\text{Ons}}(\varepsilon_\infty)\Big].$$
   Since $f_{\text{Ons}}'(\varepsilon) = 6/(2\varepsilon+1)^2 > 0$, $\lambda_{\text{solv}}$ is a **strictly increasing** function of $\varepsilon_0$: raising $\varepsilon_0$ from bulk water ($78.4$; or Wang et al.'s $>4\text{ nm}$ value $74$) to $1{,}030$ increases $f_{\text{Ons}}(\varepsilon_0) - f_{\text{Ons}}(\varepsilon_\infty)$ from $0.63978$ ($0.63866$) to $0.65734$ ($+2.74\%$ / $+2.92\%$). The same monotonicity holds for the Born–Pekar factor $\varepsilon_\infty^{-1} - \varepsilon_0^{-1}$ ($0.55003$ / $0.54927 \to 0.56181$, $+2.14\%$ / $+2.28\%$). Adding Ohmic proton conductivity $\varepsilon(\omega) \to \varepsilon(\omega) + i\sigma_\parallel/(\epsilon_0\omega)$ forces $\lim_{\omega\to 0} f_{\text{Ons}}(\varepsilon(\omega)) = 1$, raising $\lambda_{\text{solv}}$ to the full conducting-cavity ceiling ($+2.97\%$ vs. $78.4$, $+3.15\%$ vs. $74$; $1{,}136.2 \to 1{,}169.9\text{ cm}^{-1}$ for $\Delta\mu = 5.5\text{ D}, a = 3.5\text{ Å}$).
3. **Non-Markovian lineshape and longitudinal relaxation scaling:**
   For a Debye dielectric $\varepsilon(\omega) = \varepsilon_\infty + (\varepsilon_0 - \varepsilon_\infty)/(1 - i\omega\tau_D)$, the Onsager spectral density is a Drude–Lorentz bath with longitudinal relaxation time
   $$\tau_E = \frac{2\varepsilon_\infty + 1}{2\varepsilon_0 + 1}\,\tau_D.$$
   The two-site pure-dephasing free-induction decay $|\rho_{12}(t)|/|\rho_{12}(0)| = \exp(-2\operatorname{Re} g(t))$ and echo-rephased decay $\exp(-2[4\operatorname{Re}g(t) - \operatorname{Re}g(2t)])$ follow from the Gaussian cumulant lineshape function
   $$\operatorname{Re}g(t) = \frac{1}{\pi\hbar}\int_0^\infty \frac{J_{\text{solv}}(\omega)}{\omega^2}\coth\!\left(\frac{\hbar\omega}{2k_B T}\right)(1 - \cos\omega t)\,d\omega.$$
   Because $\coth(x) \ge 1/x$ for all $x > 0$, the short-time frequency variance obeys the lower bound $\Delta^2 \ge 2 k_B T \lambda_{\text{solv}}/\hbar^2$, locking $\tau_{\text{FID}} \lesssim 1/\Delta \approx 7.4\text{ fs}$ for all $\varepsilon_0 \ge 78.4$. Moreover, in the slow-bath regime ($\Delta\tau_E \gg 1$), expanding $\operatorname{Re}g(t) = \frac{1}{2}\Delta^2 t^2 - \frac{1}{6}\Delta^2 t^3/\tau_E + \mathcal{O}(t^4)$ gives $4\operatorname{Re}g(t) - \operatorname{Re}g(2t) \approx \frac{2}{3}\Delta^2 t^3/\tau_E$, yielding the analytical two-site echo scaling
   $$\tau_{\text{echo}} = 2\!\left(\frac{3\tau_E}{4\Delta^2}\right)^{1/3} = \left(\frac{6\tau_E}{\Delta^2}\right)^{1/3} \propto \left(\frac{\tau_D}{\varepsilon_0}\right)^{1/3}.$$
   At fixed $\tau_D = 145\text{ ps}$ (corresponding to Wang et al.'s $1.1\text{ GHz}$ upper dispersion frequency), increasing $\varepsilon_0$ from $20$ to $50{,}000$ **monotonically shortens** $\tau_{\text{echo}}$ from $181.69\text{ fs}$ to $44.88\text{ fs}$ ($\varepsilon_0 = 1{,}030$) and $9.15\text{ fs}$ ($\varepsilon_0 = 50{,}000$), because higher $\varepsilon_0$ compresses $\tau_E$ into the homogeneous thermal/quantum fluctuation band. At bulk $\tau_D = 8.3\text{ ps}$ with $\varepsilon_0 = 1{,}030, \sigma_\parallel = 3\text{ S/m}$, $\tau_{\text{echo}}$ drops to $14.08\text{ fs}$ ($2.9\times$ *faster* than bulk water's $40.69\text{ fs}$). Even at an ultra-slow $\tau_D = 1\text{ ns}$, $\tau_{\text{FID}} = 7.46\text{ fs}$ and $\tau_{\text{echo}} = 80.64\text{ fs}$—over two orders of magnitude below the $20\text{ ps}$ single-channel static-Coulomb estimate of Echternach (2026, Sec. 4.1.1).
4. **Dielectric-immune intramolecular floor & direct tubulin/microtubule spectra:**
   Regardless of external solvent permittivity, the covalent indole ring undergoes strong intramolecular Franck–Condon displacement in the $^1L_a$ state: CASPT2/MM normal-mode analysis (Jaiswal et al. 2022) identifies a dominant ring-stretch mode at $\omega_1 = 1{,}588\text{ cm}^{-1}$ ($S_1 = 0.50, \lambda_{\text{intra},1} = 794\text{ cm}^{-1}$) and an out-of-plane distortion mode at $\omega_2 = 750\text{ cm}^{-1}$ ($S_2 = 0.23, \lambda_{\text{intra},2} = 172.5\text{ cm}^{-1}$). Furthermore, steady-state UV spectra of intact hydrated tubulin and microtubules directly show absorption peaking near $280\text{ nm}$ ($35{,}714\text{ cm}^{-1}$) and emission peaking at $330\text{–}335\text{ nm}$ ($29{,}851\text{–}30{,}303\text{ cm}^{-1}$, Trp-selective; Kalra et al. 2023 detect at $335\text{ nm}$) or $\sim 327\text{ nm}$ ($30{,}581\text{ cm}^{-1}$ upon $280\text{ nm}$ excitation, with emission FWHM $\sim 5{,}500\text{ cm}^{-1}$ in intact microtubules; Babcock et al. 2024), vs. $308\text{–}310\text{ nm}$ ($32{,}258\text{–}32{,}468\text{ cm}^{-1}$) for nonpolar indole ($312\text{ nm}$ in cyclohexane; Qin et al. 2012). Half of the environmental shift directly pins $\lambda_{\text{env}} \in [977.5, 1{,}308.4]\text{ cm}^{-1}$ (and $\ge 838.5\text{ cm}^{-1}$ relative to Babcock's $327\text{ nm}$ peak), while the total absorption–emission Stokes shift is $5{,}133.2\text{ cm}^{-1}$ ($280 \to 327\text{ nm}$) to $5{,}411.3\text{–}5{,}863.5\text{ cm}^{-1}$ ($280 \to 330\text{–}335\text{ nm}$).

### 2. QED / Strickler–Berg Coupling Audit and Separate Cumulant ($J=0$) Coherence Bounds

For a non-degenerate $S_0 \to {}^1L_a$ dipole transition of transition dipole magnitude $\mu_{\text{tr}} = |\langle S_0|\hat{\mu}|^1L_a\rangle|$, the vacuum Einstein $A$ rate and oscillator strength satisfy
$$A_{\text{vac}} = \frac{1}{4\pi\epsilon_0}\frac{4\omega^3 \mu_{\text{tr}}^2}{3\hbar c^3}, \qquad f = \frac{2 m_e \omega \mu_{\text{tr}}^2}{3\hbar e^2},$$
and in a dielectric medium of refractive index $n$ at emission wavelength $\lambda_{\text{em}}$, $A_{\text{med}} = n f_{\text{loc}}^2 A_{\text{vac}}(\lambda_{\text{em}})$ with Lorentz local-field factor $f_{\text{loc}} = (n^2+2)/3$ (or $f_{\text{loc}} = 1$ in the bare-medium limit).
- Setting $\mu_{\text{tr}} = 6.0\text{ D}$ at $280\text{ nm}$ in vacuum reproduces Babcock et al. (2024)'s $\gamma = \hbar A_{\text{vac}}/(hc) = 0.00273\text{ cm}^{-1}$ and $\tau_{\text{rad}} = 1/A_{\text{vac}} = 1.944\text{ ns}$, but forces $f = 0.6045$ and $\tau_{\text{rad}}(\text{H}_2\text{O}, 350\text{ nm}) = 2.85\text{ ns}$ (bare $n$) or $1.80\text{ ns}$ (Lorentz).
- Experimentally, Trp's $280\text{ nm}$ $^1L_a$ band has molar extinction $\varepsilon_{\max} \approx 5{,}600\text{ M}^{-1}\text{cm}^{-1}$ (Kalra et al. 2023) and bandwidth $\sim 4{,}900\text{–}5{,}500\text{ cm}^{-1}$ (Babcock et al. 2024), corresponding to oscillator strength $f \in [0.10, 0.15]$ ($\le 0.20$ for $^1L_a+{}^1L_b$), giving $\mu_{\text{tr}} \in [2.44, 2.99]\text{ D}$ ($\le 3.45\text{ D}$), while aqueous Trp fluorescence ($\tau_F \approx 3\text{ ns}, \Phi_F \approx 0.13\text{–}0.14 \implies \tau_{\text{rad}} \approx 20\text{–}23\text{ ns}$) yields $\mu_{\text{tr}} = 2.11\text{–}2.26\text{ D}$ (bare $n=1.333$) or $1.68\text{–}1.80\text{ D}$ (Lorentz)—consistent with $\mu_{\text{Trp}} = 2.07\text{ D}$ used in Kalra et al. (2023). The $6.0\text{ D}$ figure instead matches the *permanent* dipole change $|\Delta\vec{\mu}| \approx 5\text{–}6\text{ D}$ (Pierce & Boxer 1995).
- Using published `1JFF` / `3JAK` nearest-neighbor centroid distances ($15.30\text{ Å}$ for $\alpha\text{W407–}\beta\text{W346}$, $13.60\text{–}15.70\text{ Å}$ inter-dimer; Echternach 2026 Sec. 3.3.5; $15.02\text{–}15.33\text{ Å}$ in Celardo et al. 2019 Appendix A) with $|\kappa_{ij}| \le 2$ gives:
  - Physical Strickler–Berg coupling envelope ($\mu_{\text{tr}} \le 3.0\text{ D}$): $|J_{\text{NN}}| \le 12.0\text{ cm}^{-1}$ ($n = 1.45$) to $25.3\text{ cm}^{-1}$ (vacuum) intra-dimer; at Kalra et al.'s $\mu_{\text{Trp}} = 2.07\text{ D}, n = 1.4, \kappa = \sqrt{2/3}$, $J_{\text{NN}} = 2.51\text{ cm}^{-1}$.
  - Literature $6.0\text{ D}$ upper envelope: $J_{\text{NN}} = 60\text{–}62.82\text{ cm}^{-1}$ (Craddock et al. 2014; Celardo et al. 2019; Patwa et al. 2024), with unscreened geometric ceiling $|J| \le 101.20\text{ cm}^{-1}$ (intra-dimer $15.30\text{ Å}$) and $144.09\text{ cm}^{-1}$ (inter-dimer $13.60\text{ Å}$).

To ensure our coherence and transport bounds span both conventions, all dynamical calculations cover $J \in [10, 101.2]\text{ cm}^{-1}$ and the published `1JFF` site-energy spread $\Delta E \in [0, 388]\text{ cm}^{-1}$ ($35{,}888\text{–}36{,}276\text{ cm}^{-1}$, Craddock et al. 2014).

**Separate 2nd-order cumulant ($J = 0$) pure-dephasing calculation with intramolecular modes:** For the multi-component protein-Trp hydration baths (modeled on the fs/ps/10-ps solvation hierarchy of Qin et al. 2012) across $\lambda_{\text{env}} \in [850, 1{,}300]\text{ cm}^{-1}$, the two-site free-induction decay gives $\tau_{\text{FID}} \in [6.64, 8.67]\text{ fs}$ (solvent-only) and **$[3.94, 4.37]\text{ fs}$** when supplemented with the underdamped $1{,}588\text{ cm}^{-1}$ indole $^1L_a$ mode ($S = 0.50, \gamma_v = 20\text{ cm}^{-1}$, period $T_{\text{vib}} = 21.0\text{ fs}$; Jaiswal et al. 2022). This separate cumulant calculation—not the Drude-only HEOM of Section 3—is the source of the $3.94\text{ fs}$ lower bound. The corresponding echo signal $E(2t) = \exp(-2[4\operatorname{Re}g(t) - \operatorname{Re}g(2t)])$ is non-monotonic when the $1{,}588\text{ cm}^{-1}$ mode is included because the intramolecular wavepacket rephases near $2t \approx 2 T_{\text{vib}} \approx 42\text{ fs}$. Defining the homogeneous decay time by the **first $1/e$ crossing** (grid bracketing + Brent refinement) yields $\tau_{\text{echo}} \in [19.6, 46.6]\text{ fs}$ (solvent-only) and **$[8.07, 8.45]\text{ fs}$** with the $1{,}588\text{ cm}^{-1}$ mode across $\lambda_{\text{env}} \in [850, 1{,}300]\text{ cm}^{-1}$ ($8.48\text{ fs}$ at $\lambda_{\text{env}} = 500\text{ cm}^{-1}$). For the slower buried ($\lambda_{\text{env}} = 850\text{ cm}^{-1}$) and extreme sheltered ($500\text{ cm}^{-1}$) baths, the single-site intramolecular vibrational recurrence briefly lifts $E(2t)$ above $1/e$ near $38.9\text{–}39.5\text{ fs}$ (peak $0.430$ and $0.570$, last crossing $43.6\text{ fs}$ and $47.6\text{ fs}$), whereas for $\lambda_{\text{env}} = 1{,}000$ and $1{,}300\text{ cm}^{-1}$ the recurrence peak stays below $1/e$ ($0.218$ and $0.022$). Adding Jaiswal et al. (2022)'s $750\text{ cm}^{-1}$ ($S = 0.23$) mode or the phenomenological $606\text{ cm}^{-1}$ residual mode below strictly shortens both $\tau_{\text{FID}}$ ($4.24 \to 4.05 \to 3.57\text{ fs}$ at $\lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}$) and first-crossing $\tau_{\text{echo}}$ ($8.38 \to 8.31 \to 7.92\text{ fs}$), confirming that keeping only the $1{,}588\text{ cm}^{-1}$ mode is conservative for coherence upper bounds.

### 3. Converged Drude-Bath-Only Padé HEOM Dynamics, Phase Boundary, Kalra (2023) Audit, and Multi-Site Localization

For a coupled Trp dimer $H_S = \frac{\Delta E}{2}\sigma_z + J\sigma_x$ coupled to symmetric local **Drude–Lorentz solvent baths only** $J_{\text{site}}(\omega) = 2\lambda_{\text{env}}\frac{\omega\gamma}{\omega^2+\gamma^2}$ ($\gamma = \tau_c^{-1}$, **no discrete intramolecular vibrational mode in the HEOM hierarchy**) with cross-correlation $c_{12} \in [0, 1)$, rewriting $Q_1 B_1 + Q_2 B_2 = \frac{I}{2}(B_1+B_2) + \frac{\sigma_z}{2}(B_1-B_2)$ decouples the commuting sum mode $B_+$ identically from the single-exciton density matrix, leaving a single effective collective bath on $Q = \frac{1}{2}\sigma_z$ with $\lambda_{\text{eff}} = 2(1-c_{12})\lambda_{\text{env}}$. Expanding $\coth(\beta\hbar\omega/2)$ via the Hu–Xu–Yan $[N-1/N]$ Padé spectrum decomposition ($N_{\text{Padé}} = 3$, max relative error $1.005 \times 10^{-4}$ over $x \in [0.05, 10]$; Hu, Xu, & Yan 2010) with the Ishizaki–Tanimura Markovian residual terminator and anisotropic simplex tier bounds $L = (100, 5, 3, 2)$ ($N_{\text{ADO}} = 614$) achieves:
- $J = 0$ match against analytical Matsubara cumulant to $1.032 \times 10^{-4}$ (trace error $1.11 \times 10^{-15}$);
- Tier convergence $(80,4,2,2) \to (100,5,3,2)$ to $9.94 \times 10^{-6}$ and Padé $N=3 \to N=4$ convergence to $7.77 \times 10^{-6}$ at $J = 62.82\text{ cm}^{-1}, \lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}, \tau_c = 160\text{ fs}$, with positivity preserved ($\min\text{eig} = 0.00$).

Across the uncorrelated ($c_{12} = 0$) physiological parameter box ($J \in [10, 101.2]\text{ cm}^{-1}$, $\lambda_{\text{env}} \in [850, 1{,}000]\text{ cm}^{-1}$, $\tau_c \in [30, 160]\text{ fs}$, $\Delta E \in [0, 388]\text{ cm}^{-1}$), this converged **Drude-bath-only HEOM** gives site-superposition first-$1/e$ coherence lifetimes strictly in **$\tau_{\text{sup}} \in [7.35, 8.63]\text{ fs}$**, and **$\tau_{\text{sup}} = 18.22\text{ fs}$** even under hypothetical $80\%$ inter-site bath correlation ($c_{12} = 0.8$). Every physiological Drude-HEOM trajectory has zero population overshoot (`ov = 0.0000`).

We compare converged Drude-HEOM trajectories against the KMS-consistent non-Markovian Generalized Förster (NIBA) hopping rate
$$k_{1\to 2}^F = \frac{2 J^2}{\hbar^2}\operatorname{Re}\int_0^\infty dt\, \exp\!\Big[i\Delta E\,t/\hbar - 2(1-c_{12})\big(g_{\text{env}}(t) + i\lambda_{\text{env}}t/\hbar\big) - 2\sum_m g_{\text{vib},m}^{\text{damped}}(t)\Big],$$
where each discrete underdamped intramolecular mode is evaluated with the damped-harmonic-oscillator correlation form $g_{\text{vib},m}^{\text{damped}}(t) = S_m\big[\coth(\beta\hbar\omega_m/2)(1 - \cos(\omega_m t)e^{-\gamma_m t/2}) + i\sin(\omega_m t)e^{-\gamma_m t/2}\big]$. This satisfies detailed balance $k_{1\to 2}^F/k_{2\to 1}^F = e^{\beta\Delta E}$ to $2.5 \times 10^{-4}$ for pure Drude and $0.82\%$ with the damped-cosine $1{,}588\text{ cm}^{-1}$ mode; cross-checking against the full Brownian-oscillator quadrature $g_{\text{vib},m}(t) + i S_m \omega_m t$ restores detailed balance to $3.3 \times 10^{-4}$ ($2.7192$ vs. $e = 2.7183$) and changes $k_F$ by $< 1.6\%$ ($< 0.8\%$ in $L_D$). Asymptotic Drude-HEOM rates match Generalized Förster to $k_{\text{HEOM}}/k_F = 0.985$ ($J=10\text{ cm}^{-1}$) and $0.940$ ($J=20\text{ cm}^{-1}$), and show non-perturbative polaron suppression at larger $J$ ($0.608$ at $62.82\text{ cm}^{-1}$, $0.376$ at $101.2\text{ cm}^{-1}$). Bisecting $\lambda_{\text{env}}$ at $\Delta E = 0$ over horizon $t_{\max} = \max(600\text{ fs}, 8 T_{\text{hop}})$ to locate underdamped population overshoot ($\min_t P_1(t) < 0.5 - 10^{-4}$) yields the converged Drude-HEOM phase boundary $\lambda_{\text{crit}}(J, \tau_c)$, which sits $8.7\text{–}1{,}035.2\times$ below tubulin's Stokes-shift floor ($\lambda_{\text{env}} \ge 977.5\text{ cm}^{-1}$).

**Disclosure and sensitivity audit of the Kalra (2023) diffusion comparison:**
For a 2D diffusive network of nearest-neighbor spacing $a = 1.53\text{ nm}$, coordination $z \in \{2, 3\}$, and fluorescence lifetime $\tau_F = 2.5\text{ ns}$, purely incoherent hopping gives $L_D = a\sqrt{z k_F \tau_F}$. Because $k_F$ depends exponentially on the total reorganization energy $\lambda_{\text{tot}} = \lambda_{\text{env}} + \lambda_{\text{intra}}$, we test three explicit intramolecular vibrational models:
- **Model A (single $1{,}588\text{ cm}^{-1}$ mode only, $S=0.50$, $\lambda_{\text{intra}} = 794\text{ cm}^{-1}$, no extra mode):** Directly matches the vibrational mode of Section 2, giving $2\lambda_{\text{tot}} = 3{,}548\text{ cm}^{-1}$ ($\lambda_{\text{env}} = 980$) to $3{,}988\text{ cm}^{-1}$ ($\lambda_{\text{env}} = 1{,}200$)—below the measured microtubule absorption–emission shift ($5{,}133\text{–}5{,}864\text{ cm}^{-1}$) because it omits all other indole Franck–Condon modes. Without an extra mode, $J = 20\text{ cm}^{-1}$ gives **$L_D = 7.41\text{–}12.20\text{ nm}$** (exceeding $6.6\text{ nm}$ rather than bracketing it), while $L_D = 6.6\text{ nm}$ is obtained at $J_{\text{req}} = 10.82\text{–}17.82\text{ cm}^{-1}$.
- **Model B (two explicit CASPT2/MM $^1L_a$ modes from Jaiswal et al. 2022: $1{,}588\text{ cm}^{-1}, S=0.50$ and $750\text{ cm}^{-1}, S=0.23$; $\lambda_{\text{intra}} = 966.5\text{ cm}^{-1}$):** Gives $2\lambda_{\text{tot}} = 3{,}893\text{–}4{,}333\text{ cm}^{-1}$, $L_D = 6.25\text{–}10.22\text{ nm}$ at $J = 20\text{ cm}^{-1}$, and $J_{\text{req}} = 12.91\text{–}21.14\text{ cm}^{-1}$.
- **Model C (phenomenological lumped full-Stokes proxy: $1{,}588\text{ cm}^{-1}, S=0.50$ plus an effective lumped mode at $1{,}000\text{ cm}^{-1}$ with $\lambda_{\text{extra}} = 606\text{ cm}^{-1}, S=0.606, \gamma_v = 25\text{ cm}^{-1}$; $\lambda_{\text{intra}} = 1{,}400\text{ cm}^{-1}$):** Motivated heuristically to represent residual Franck–Condon active indole modes so $2\lambda_{\text{tot}}$ approaches the experimental microtubule Stokes shift ($4{,}760\text{ cm}^{-1}$ at $\lambda_{\text{env}} = 980$ and $5{,}200\text{ cm}^{-1}$ at $\lambda_{\text{env}} = 1{,}200$). Only with this added $606\text{ cm}^{-1}$ mode does $J = 20\text{ cm}^{-1}$ yield **$L_D = 4.48\text{–}5.49\text{ nm}$** ($\lambda_{\text{env}} = 1{,}200$) and **$5.92\text{–}7.24\text{ nm}$** ($\lambda_{\text{env}} = 980$), bracketing $6.6\text{ nm}$, with $J_{\text{req}} = 18.22\text{–}29.47\text{ cm}^{-1}$. Varying $\omega_{\text{extra}} \in [750, 1{,}350]\text{ cm}^{-1}$ at fixed $\lambda_{\text{extra}} = 606\text{ cm}^{-1}$ shifts $L_D(J=20, \lambda_{\text{env}}=1{,}200)$ modestly from $4.22\text{–}5.16\text{ nm}$ to $4.90\text{–}6.00\text{ nm}$.

Crucially, at Kalra et al.'s point-dipole Trp–Trp coupling ($J = 2.51\text{ cm}^{-1}$), all three models yield $L_D = 0.56\text{–}1.53\text{ nm}$ (matching Kalra et al.'s $1.54\text{ nm}$ simulation). Hence purely incoherent hopping reproduces $6.6\text{ nm}$ only with an enhanced effective coupling $J_{\text{req}} \in [10.8, 29.5]\text{ cm}^{-1}$ (depending on $\lambda_{\text{intra}}, \lambda_{\text{env}}, z$), which nevertheless remains deep in the overdamped incoherent regime ($\lambda_{\text{env}}/\lambda_{\text{crit}} \gg 1$, zero overshoot, $k_{\text{HEOM}}/k_F < 1$).

For multi-site microtubule spirals ($N = 104$), independent local site baths imply identical pure-dephasing decay $C_{l_1}^{\text{site}}(t)/C_{l_1}^{\text{site}}(0) = \exp(-2\operatorname{Re}g(t))$ for any $N$ at $J=0$. For a 2D helical Trp wall with constructive envelope $B_{\text{up}} = 3.5 J_{\text{NN}}$, $\lambda_{\text{env}}/B_{\text{up}} \in [2.82, 28.57] > 1$, placing the network deep in the small-polaron self-trapped regime. Thermal-ensemble diagonalization and Ornstein–Uhlenbeck stochastic Schrödinger trajectories of the $N = 104$ initial superradiant W-state yield $\text{PR} \in [1.06, 1.73]$ and $\tau(l_1) \in [8.05, 8.28]\text{ fs}, \tau(\text{SR}) \in [7.97, 8.19]\text{ fs}$ identically across $N = 2, 8, 104$.

### 4. Phase-Sensitive Double-Crossed 2D-UV Discriminator: $^1L_a$-Only Model and Single-Residue $^1L_a/^1L_b$ Contamination Audit

#### 4.1 $^1L_a$-Only Excitonic Model and $5\sigma$ SNR Thresholds

In four-wave-mixing 2D-UV spectroscopy ($\lambda \approx 270\text{–}290\text{ nm}$; Consani et al. 2013), isotropic rotational averaging of any Liouville pathway with unit dipoles $(\hat{a}, \hat{b}, \hat{c}, \hat{d})$ under polarization sequence $\langle\mathbf{e}_4, \mathbf{e}_3, \mathbf{e}_2, \mathbf{e}_1\rangle$ is $\mathcal{I} = \frac{1}{30}\mathbf{F}^T M \mathbf{G}$ (Hochstrasser 2001). For the double-crossed sequence $\langle\pi/4, -\pi/4, \pi/2, 0\rangle$, $\frac{1}{30}\mathbf{F}^T M = \frac{1}{12}[0, 1, -1]$, giving
$$\mathcal{I}_{\text{coh}}(\hat{d},\hat{c},\hat{b},\hat{a}) = \frac{1}{12}\big[(\hat{d}\cdot\hat{b})(\hat{c}\cdot\hat{a}) - (\hat{d}\cdot\hat{a})(\hat{c}\cdot\hat{b})\big].$$
**Strictly within a single-excited-state ($^1L_a$-only) model** (where $^1L_b$ is absent, excluded spectrally, or perfectly subtracted):
1. All single-site $^1L_a$ diagonal bleach/SE and single-state Condon intramolecular $1{,}588\text{ cm}^{-1}$ vibrational coherences ($\hat{a}=\hat{b}=\hat{c}=\hat{d}=\hat{\mu}_a$) vanish identically ($\mathcal{I}_{\text{coh}} = 0$).
2. All incoherent Förster population-transfer cross-peaks ($\hat{a}=\hat{b}=\hat{\mu}_1, \hat{c}=\hat{d}=\hat{\mu}_2$) vanish identically ($\mathcal{I}_{\text{coh}} = 0$).
3. Inter-site $^1L_a\text{--}^1L_a$ electronic coherences survive with orientational weight $+\frac{1}{12}\sin^2\theta_{12}$ (vs. $\frac{1}{5}$ for an all-parallel diagonal monomer peak) and waiting-time propagation governed by the Drude-HEOM coherence matrix element $C_{\text{pol}}(T_w) = G_{21,21}(T_w) - G_{12,21}(T_w)$.
4. Stimulated emission (SE, $R_2$) and excited-state absorption to the bi-exciton state (ESA, $R_1^*$) carry opposite signs and cancel identically at $J = 0, \Delta_{\text{bi}} = 0$ (verified to $2.08 \times 10^{-17}$ via the Mukamel 2nd-order cumulant). At finite splitting $2J$ and permanent-dipole bi-exciton shift $|\Delta_{\text{bi}}| \approx 30\text{ cm}^{-1}$, Gaussian linewidth overlap ($\Delta_{\text{line}} = \sqrt{2 k_B T \lambda_{\text{env}}}$) attenuates the dispersive contrast by $C_{\text{SE-ESA}} = \operatorname{erf}\!\big((2J + |\Delta_{\text{bi}}|)/(2\sqrt{2}\Delta_{\text{line}})\big)$ ($0.030$ at $J=10\text{ cm}^{-1}$, $0.094$ at $J=62.82\text{ cm}^{-1}$). For `Physiol. 6D+vib`, the $1{,}588\text{ cm}^{-1}$ mode is applied as a factorized pure-dephasing envelope multiplying the Drude-HEOM propagator $C_{\text{pol}}(T_w)$ (not full vibrational HEOM). For the three narrow-line phenomenological Haken–Strobl benchmarks ($J=60\text{ cm}^{-1}$: Craddock $\gamma^*=50\text{ cm}^{-1}$, our illustrative $300\text{ fs}$ $\gamma^*=17.7\text{ cm}^{-1}$, and static-only $20\text{ ps}$ $\gamma^*=0.265\text{ cm}^{-1}$), realistic contrast is evaluated at $C_{\text{SE-ESA}} = 0.80$ alongside the optimistic upper bound $C_{\text{SE-ESA}} = 1$.

With 8 Trp per tubulin dimer, a single coupled pair carries dilution $2/8 = 1/4$ relative to the total all-parallel $^1L_a$ diagonal peak (optimistic prefactor $R_{\text{inter,opt}}^{(aa)} = \frac{5}{12}\cdot\frac{1}{4}\sin^2(90^\circ) = \frac{5}{48} = 0.1042$; realistic physiological prefactor $R_{\text{inter,real}}^{(aa)} = C_{\text{SE-ESA}}\cdot\frac{5}{48} = 0.00317$ at $J=10\text{ cm}^{-1}$ and $0.00984$ at $J=62.82\text{ cm}^{-1}$). Sampling $N_T$ delays $T_k \in [2\tau_{\text{FWHM}}, 300\text{ fs}]$ ($\Delta T_w = 5\text{ fs}$), the $^1L_a$-only Neyman–Pearson $5\sigma$ matched-filter diagonal SNR threshold is
$$\text{SNR}_{\text{diag}}^{\min} = \frac{5}{\frac{5}{48}\, C_{\text{SE-ESA}} \sqrt{\sum_{k=1}^{N_T} |C_{\text{pol}}(T_k)|^2}},$$
giving $11.0\text{–}25.1$ (realistic; $8.8\text{–}20.1$ optimistic) for the three Haken–Strobl benchmarks vs. $4.15\times 10^3\text{–}4.67\times 10^5$ (realistic) for the physiological Drude-HEOM (and factorized $+1{,}588$) traces.

#### 4.2 Single-Residue $^1L_a/^1L_b$ Contamination and Experimental Discrimination Analysis

Real tryptophan possesses two overlapping bright near-UV $\pi\pi^*$ transitions across $258\text{–}295\text{ nm}$ ($4.2\text{–}4.8\text{ eV}$): polar $^1L_a$ and nonpolar $^1L_b$, whose transition dipoles are nearly perpendicular—$\theta_{ab} \approx 85^\circ\text{–}90^\circ$ (Albinsson & Nordén 1992; Yang et al. 2012; Torrez et al. 2024)—with transition dipole ratio $\mu_{L_b}/\mu_{L_a} = 0.455$ (Yang et al. 2012; CASPT2 gas-phase $0.539$ from $f_{L_b}=0.0177, f_{L_a}=0.0672$ in Salmahaminati & Roca-Sanjuán 2024; typical range $0.40\text{–}0.54$). Evaluating $\mathcal{I}_{\text{coh}}$ on a **single Trp residue** with both $^1L_a$ ($\hat{\mu}_a$) and $^1L_b$ ($\hat{\mu}_b$) shows:
1. **Purely incoherent intra-residue $^1L_a \leftrightarrow {}^1L_b$ population transfer** ($\hat{\mu}_b,\hat{\mu}_b,\hat{\mu}_a,\hat{\mu}_a$) still vanishes identically ($\mathcal{I}_{\text{coh}} = 0$, verified to $< 10^{-19}$).
2. **Single-residue $^1L_a/^1L_b$ electronic/vibronic coherence** ($|b\rangle\langle a|$ / $|a\rangle\langle b|$ during $T_w$: rephasing $R_2$ with $(\hat{\mu}_b,\hat{\mu}_a,\hat{\mu}_b,\hat{\mu}_a)$ and non-rephasing $R_1$ with $(\hat{\mu}_a,\hat{\mu}_b,\hat{\mu}_b,\hat{\mu}_a)$) **survives double-crossed polarization with nonzero weight**:
   $$\mathcal{I}_{\text{coh}}(\hat{\mu}_b,\hat{\mu}_a,\hat{\mu}_b,\hat{\mu}_a) = +\frac{1}{12}\sin^2\theta_{ab} = \begin{cases} +0.083333 = 1/12 & (\theta_{ab} = 90^\circ), \\ +0.082700 & (\theta_{ab} = 85^\circ). \end{cases}$$
   Therefore, **in broadband $270\text{–}290\text{ nm}$ 2D-UV spectroscopy, double-crossed polarization alone does NOT isolate inter-site excitonic coherence from single-residue $^1L_a/^1L_b$ coherence.**
3. **Quantitative background amplitude:** Every Trp residue in the 8-Trp tubulin dimer contributes (no $2/8 = 1/4$ pair dilution), and unlike two coupled $^1L_a$ sites there is no doubly excited "$^1L_a + {}^1L_b$" product state near $\omega_a + \omega_b$ to cause automatic bi-exciton SE–ESA cancellation (excited-state PA1 at $3.37\text{ eV}$ and PA2 at $3.76\text{ eV}$ lie well below the $4.2\text{–}4.7\text{ eV}$ UV bleach/SE band; Jaiswal et al. 2022). Relative to the all-parallel $^1L_a$ diagonal ($8\cdot\frac{1}{5}\mu_a^4$), single-residue $^1L_a/^1L_b$ coherence carries raw prefactor
   $$R_{\text{intra}}^{(ab)} = \frac{5}{12}\left(\frac{\mu_{L_b}}{\mu_{L_a}}\right)^2\sin^2\theta_{ab} = 0.0863 \quad (\mu_b/\mu_a = 0.455,\, \theta_{ab} = 90^\circ;\; 0.0856\text{ at }85^\circ;\; \text{range } 0.0662\text{–}0.1211),$$
   which is $8.8\times$ larger than realistic physiological $6.0\text{ D}$ inter-site coherence ($0.00984$) and $27\times$ larger than Strickler–Berg $J=10\text{ cm}^{-1}$ ($0.00317$). Moreover, because $^1L_b$ is nearly nonpolar ($\Delta\mu_b \ll \Delta\mu_a$, Pierce & Boxer 1995), the single-site $^1L_a\text{--}^1L_b$ energy gap experiences half the solvent variance of two uncorrelated $^1L_a$ sites, giving a pure-dephasing Drude lower bound $\tau_{\text{FID}}(^1L_a/^1L_b) = 11.34\text{ fs}$ (vs. $7.95\text{ fs}$ inter-site at $\lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}, \tau_c = 160\text{ fs}$). In real Trp, strong vibronic coupling through the $^1L_a/^1L_b$ conical intersection sustains coherence and population transfer on **$T_2 = 30\text{–}70\text{ fs}$** ($\tau_{\text{IC}} = 40\text{–}80\text{ fs}$ across 10 Trp protein pockets; Yang et al. 2012) and **sub-$50\text{ fs}$ ($^1L_a\to{}^1L_b$) / $220\text{ fs}$ ($^1L_b\to{}^1L_a$)** with a $720\text{ cm}^{-1}$ vibronic wavepacket lasting $\sim 1\text{ ps}$ (Jaiswal et al. 2022). Over $T_w \in [2\tau_{\text{FWHM}}, 300\text{ fs}]$, the integrated single-residue norm $\mathcal{S}_{\text{intra}}^{(ab)} = R_{\text{intra}}^{(ab)}\|e^{-T_w/T_2}\|_2 \in [0.043, 0.370]$ overwhelms realistic physiological inter-site $^1L_a\text{--}^1L_a$ signals by **$48.9\text{–}373\times$** ($6.0\text{ D}$) and **$659\text{–}30{,}427\times$** ($J=10\text{ cm}^{-1}$), and rivals the long-lived Craddock Haken–Strobl comparator ($0.21\text{–}1.63\times$).

4. **How the two signals can be discriminated experimentally (and remaining limits):**
   - **Red-edge selective $^1L_a$ excitation ($\lambda_{\text{pump}} \ge 295\text{–}300\text{ nm}$):** Tuning below the sharp $^1L_b$ 0–0 origin preferentially excites $^1L_a$ (Torrez et al. 2024; Babcock et al. 2024). However, a transform-limited Gaussian UV pulse at $295\text{ nm}$ has spectral FWHM $\Delta\tilde{\nu} = 2{,}102.7, 1{,}471.9, 736.0\text{ cm}^{-1}$ ($\Delta\lambda = 18.30, 12.81, 6.40\text{ nm}$) for $\tau_{\text{FWHM}} = 7, 10, 20\text{ fs}$: thus $7\text{–}10\text{ fs}$ pulses inevitably span $^1L_b$, whereas $\tau_{\text{FWHM}} \approx 20\text{ fs}$ red-edge pulses suppress direct $^1L_b$ excitation (at the cost of lower absorption and $T_{\text{ov}} = 40\text{ fs}$, while CI-driven sub-$50\text{ fs}$ $^1L_a \to {}^1L_b$ mixing noted by Jaiswal et al. 2022 remains a caveat).
   - **Polymerization / monomer-control differencing ($\Delta S_{\text{coh}} = S_{\text{coh}}^{\text{MT}} - S_{\text{coh}}^{\text{ctrl}}$):** Because single-residue $^1L_a/^1L_b$ dynamics are an intramolecular monomer property whose CI timescales ($40\text{–}80\text{ fs}$, $T_2 = 30\text{–}70\text{ fs}$) are largely insensitive to protein polarity (Yang et al. 2012), differencing intact microtubules against OD-matched depolymerized tubulin dimers (isolating inter-dimer lattice couplings while preserving intra-dimer Trp pockets, as in Kalra et al. 2023 and Babcock et al. 2024) and monomer Trp/NATA controls suppresses the monomer background. Two-sample differencing multiplies statistical $5\sigma$ SNR thresholds by $\sqrt{2}$ (to $15.6\text{–}35.5$ for the HS benchmarks on $[2\tau_{\text{FWHM}}, 300\text{ fs}]$), while imperfect pocket cancellation leaves a systematic residual $\epsilon_{\text{sub}}\mathcal{S}_{\text{intra}}^{(ab)}$: even $\epsilon_{\text{sub}} = 1\%$ still exceeds the entire physiological inter-site signal ($\le 1.2\times 10^{-3}$), whereas long-lived HS benchmarks ($\mathcal{S}_{\text{real}} = 0.20\text{–}0.45$) remain detectable for $\epsilon_{\text{sub}} \le 10\%$.
   - **Beat-frequency $\omega_2$ and $(\omega_1,\omega_3)$/PA filtering:** Inter-site `1JFF` $^1L_a\text{--}^1L_a$ splittings obey $\Omega_{12} = \sqrt{\Delta E_{12}^2 + 4J^2} \le 390.1\text{ cm}^{-1}$ (Strickler–Berg $J=20$) or $407.8\text{ cm}^{-1}$ ($6.0\text{ D}$), cleanly separated from the persistent sharp $^1L_a/^1L_b$ vibronic beats at $720\text{–}750\text{ cm}^{-1}$ and $1{,}588\text{ cm}^{-1}$ (and distinct PA1 $3.37\text{ eV}$ vs. PA2 $3.76\text{ eV}$ bands; Jaiswal et al. 2022). Caveat: because solvent relaxation drives the adiabatic $^1L_a\text{--}^1L_b$ gap through zero within $\sim 100\text{ fs}$ (Jaiswal et al. 2022), low-frequency ($< 500\text{ cm}^{-1}$) electronic $^1L_a/^1L_b$ coherence near the crossing cannot be removed by $\omega_2$ filtering alone.
   - **Late-delay gating ($T_w \in [250, 600]\text{ fs}$ and $[500, 1{,}000]\text{ fs}$, $\Delta T_w = 5\text{ fs}$) for sub-ps and ps hypotheses:** Past $250\text{ fs}$, $T_2 = 30\text{–}70\text{ fs}$ electronic $^1L_a/^1L_b$ coherence decays to $\mathcal{S}_{\text{intra}} = 3.9\times 10^{-5}\text{–}6.6\times 10^{-3}$, while the three long-lived HS benchmarks remain directly testable at control-differenced $5\sigma$ SNR $= \mathbf{13.63}$ (static-only $20\text{ ps}$), $\mathbf{26.34}$ (illustrative $300\text{ fs}$), and $\mathbf{75.27}$ (Craddock $\gamma^*=50\text{ cm}^{-1}$). Past $500\text{ fs}$ ($T_w \in [500, 1{,}000]\text{ fs}$), even a $220\text{ fs}$ tail drops to $\mathcal{S}_{\text{intra}} = 0.042$ ($14.3\times$ below the $20\text{ ps}$ benchmark $\mathcal{S}_{\text{real}} = 0.599$, differenced SNR $= \mathbf{11.80}$). Thus, while broadband early-delay ($< 200\text{ fs}$) double-crossed signals cannot be attributed to inter-site coherence without monomer controls, **picosecond/sub-ps microtubule coherence hypotheses remain cleanly testable via late-delay, $\omega_2 < 500\text{ cm}^{-1}$, MT-minus-control 2D-UV spectroscopy.**

## Verification

`verify.py` (Python 3 standard library, `numpy`, and `scipy` only; deterministic; no network; runs in $76.2\text{ s}$ with zero warnings under `env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error`) independently computes and asserts every analytical identity, convergence check, sensitivity test, $^1L_a/^1L_b$ contamination ratio, and numerical bound above:
1. Kramers–Kronig numerical quadrature vs. analytical Onsager and Born–Pekar identities ($< 2 \times 10^{-3}$ relative error) relative to both $\varepsilon_0 = 78.4$ and Wang et al.'s $\varepsilon_\parallel = 74$, monotonicity with $\varepsilon_0$, conductive-loss increase, and $\tau_{\text{echo}}(\varepsilon_0)$ monotonic decrease up to $\varepsilon_0 = 50{,}000$.
2. QED/Strickler–Berg audit ($6.0\text{ D}$ vacuum check, absorption/fluorescence $\mu_{\text{tr}}$ bounds, tubulin/MT Stokes-shift bounds) and separate 2nd-order cumulant ($J=0$) FID/echo first-$1/e$-crossing bounds (`[3.94, 4.37]` fs FID and `[8.07, 8.45]` fs echo with $1{,}588\text{ cm}^{-1}$ mode), vibrational revival characterization, and multi-mode sensitivity checks.
3. Hu–Xu–Yan Padé $[2/3]$ accuracy ($1.005 \times 10^{-4}$), Drude-bath-only HEOM $J=0$ vs. analytical cumulant ($1.032 \times 10^{-4}$, trace error $1.11 \times 10^{-15}$), tier/Padé convergence ($9.94 \times 10^{-6}$, $7.77 \times 10^{-6}$), positivity ($\min\text{eig} = 0.00$), KMS Förster detailed balance, Drude-only HEOM site-coherence summary (`[7.35, 8.63]` fs uncorrelated; `18.22` fs at $c_{12}=0.8$), horizon-converged $\lambda_{\text{crit}}(J, \tau_c)$, transparent 3-model Kalra (2023) audit (Models A, B, C), and $N = 104$ spiral localization/OU superradiant decay.
4. Double-crossed polarization tensor nulling in the $^1L_a$-only model ($< 10^{-17}$), Mukamel Eq. (8.40b) identity ($8.88 \times 10^{-16}$), $J=0$ SE–ESA cancellation ($2.08 \times 10^{-17}$), $^1L_a$-only $5\sigma$ SNR thresholds ($\tau_{\text{FWHM}} = 7, 10, 20\text{ fs}$), AND the Section 4.2 single-residue $^1L_a/^1L_b$ audit (polarization weight $+1/12$ at $90^\circ$ / $+0.0827$ at $85^\circ$, incoherent IC nulling, $R_{\text{intra}}^{(ab)}$, single-site Drude lower bound $11.34\text{ fs}$, pulse bandwidths at $295\text{ nm}$, per-FWHM signal-to-background ratios over $T_2 = 30\text{–}220\text{ fs}$, $\Omega_{12}$ beat-frequency bound, and late-delay $[250, 600]\text{ fs}$ / $[500, 1{,}000]\text{ fs}$ control-differenced SNR thresholds).

Actual output of `env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error verify.py` (executed offline from `/tmp`, exit code 0):

```text
==============================================================================================
VERIFICATION OF PC-000314 (ISSUE #11541 ROUND 2): COHERENT TRANSPORT BOUNDS IN MICROTUBULES
T = 310.0 K | k_B T = 215.46 cm^-1 | k_B T / h = 6.459 THz
==============================================================================================

[SECTION 1] KRAMERS-KRONIG / ONSAGER-PEKAR BOUND ON DYNAMIC DIPOLAR SOLVATION
  Onsager factor [f_Ons(e0)-f_Ons(e_inf)]: bulk(78.4)=0.63978 / Wang>4nm(74)=0.63866 -> Wang(1030)=0.65734 (+2.74% / +2.92%)
  Conducting-cavity ceiling [1-f_Ons(e_inf)]: 0.65879 (+2.97% vs 78.4 / +3.15% vs 74)
  Born-Pekar factor [1/e_inf - 1/e0]:      bulk(78.4)=0.55003 / Wang>4nm(74)=0.54927 -> Wang(1030)=0.56181 (+2.14% / +2.28%)
  Echternach (2026, Sec 4.1.1) static-Coulomb ratio (1030/74)^2 = 193.7 -> tau_static ~ 19.4 ps
  Bulk water (eps=78.4, tau_D=8.3 ps, sig=0)             | lam=1136.1 (KK 1136.2) cm^-1 | tau_E= 239.5 fs | tau_FID= 7.49 fs | tau_echo=40.69 fs
  Wang2025 conf. slow (eps=1030, tau_D=145 ps, sig=0)    | lam=1167.3 (KK 1167.4) cm^-1 | tau_E= 320.4 fs | tau_FID= 7.41 fs | tau_echo=44.86 fs
  Wang2025 conf. slow+cond (eps=1030, 145 ps, 3 S/m)     | lam=1169.9 (KK 1169.9) cm^-1 | tau_E= 320.4 fs | tau_FID= 7.40 fs | tau_echo=44.10 fs
  Wang2025 conf. fast (eps=1030, tau_D=8.3 ps, 3 S/m)    | lam=1168.7 (KK 1169.9) cm^-1 | tau_E=  18.3 fs | tau_FID= 6.56 fs | tau_echo=14.08 fs
  Wang2025 conf. ultra-slow (eps=1030, 1 ns, 3 S/m)      | lam=1169.9 (KK 1169.9) cm^-1 | tau_E=2209.5 fs | tau_FID= 7.46 fs | tau_echo=80.64 fs
  Onsager-Debye eps_0 sweep at tau_D=145 ps (verifying tau_echo ~ (tau_D/eps_0)^(1/3) decrease):
    eps_0=   20.0 | lam=1040.0 cm^-1 | tau_E=16104.82 fs | tau_FID= 7.93 fs | tau_echo=181.69 fs
    eps_0=   78.4 | lam=1136.2 cm^-1 | tau_E= 4184.40 fs | tau_FID= 7.58 fs | tau_echo=111.78 fs
    eps_0=  300.0 | lam=1161.1 cm^-1 | tau_E= 1098.67 fs | tau_FID= 7.48 fs | tau_echo= 69.95 fs
    eps_0= 1030.0 | lam=1167.4 cm^-1 | tau_E=  320.38 fs | tau_FID= 7.41 fs | tau_echo= 44.88 fs
    eps_0= 5000.0 | lam=1169.4 cm^-1 | tau_E=   66.02 fs | tau_FID= 7.15 fs | tau_echo= 24.31 fs
    eps_0=50000.0 | lam=1169.9 cm^-1 | tau_E=    6.60 fs | tau_FID= 5.95 fs | tau_echo=  9.15 fs

[SECTION 2] QED / STRICKLER-BERG COUPLING AUDIT & CUMULANT (J=0) COHERENCE BOUNDS
  Babcock/Celardo 6.0 D vacuum check: gamma=0.00273 cm^-1, tau_rad=1.944 ns, f_osc=0.6045
  Absorption f=0.10 -> mu_tr=2.44 D | tau_rad(H2O,350nm,bare/Lor)=17.22/10.87 ns | J/J_6D(vac/prot)=0.165/0.079
  Absorption f=0.15 -> mu_tr=2.99 D | tau_rad(H2O,350nm,bare/Lor)=11.48/ 7.24 ns | J/J_6D(vac/prot)=0.248/0.118
  Absorption f=0.20 -> mu_tr=3.45 D | tau_rad(H2O,350nm,bare/Lor)= 8.61/ 5.43 ns | J/J_6D(vac/prot)=0.331/0.157
  Exp. aqueous Trp tau_rad=20-23 ns -> mu_tr=2.11-2.26 D (bare n=1.333), down to 1.68 D (Lorentz)
  Tubulin Stokes shift (308-310 nm nonpolar -> 330-335 nm Trp-sel.): lam_env in [977.5, 1308.4] cm^-1 (Babcock 327 nm -> >= 838.5 cm^-1)
  Total abs-em Stokes shift (280 nm -> 327 / 330-335 nm): 5133.2 / [5411.3, 5863.5] cm^-1
  1JFF/3JAK dipole ceilings (6D, vac, |kappa|=2): aW407-bW346 (15.30 A) <= 101.20 cm^-1; inter (13.60 A) <= 144.09 cm^-1
  Separate 2nd-order cumulant FID & echo bounds (J=0, multi-component protein-Trp bath, T=310 K; FIRST 1/e crossing):
    Exposed Trp (lam=1300 cm^-1)       : tau_FID= 6.64 fs (w/1588: 3.94 fs) | tau_echo= 19.6 fs (w/1588 first: 8.07 fs; revival pk=0.022 at 35.9 fs (<1/e))
    Tubulin mid (lam=1000 cm^-1)       : tau_FID= 7.91 fs (w/1588: 4.24 fs) | tau_echo= 33.6 fs (w/1588 first: 8.38 fs; revival pk=0.218 at 37.8 fs (<1/e))
    Buried conserv. (lam=850 cm^-1)    : tau_FID= 8.67 fs (w/1588: 4.37 fs) | tau_echo= 46.6 fs (w/1588 first: 8.45 fs; revival pk=0.430 at 38.9 fs (>1/e, last 43.6 fs))
    Extreme sheltered (lam=500 cm^-1)  : tau_FID=11.38 fs (w/1588: 4.67 fs) | tau_echo= 59.3 fs (w/1588 first: 8.48 fs; revival pk=0.570 at 39.5 fs (>1/e, last 47.6 fs))
  Cumulant FID ranges (lam_env in [850, 1300]): solvent-only [6.64, 8.67] fs | w/1588 mode [3.94, 4.37] fs
  Cumulant echo range w/1588 (first 1/e crossing): [8.07, 8.45] fs
  Intramolecular mode sensitivity on cumulant FID & first-crossing echo (1588-only is conservative):
    Tubulin mid (lam=1000 cm^-1)     | Model A: 1588 only (lam_in=794)        | tau_FID=4.24 fs | tau_echo(1st)=8.38 fs
    Tubulin mid (lam=1000 cm^-1)     | Model B: 1588+750 (lam_in=966.5)       | tau_FID=4.05 fs | tau_echo(1st)=8.31 fs
    Tubulin mid (lam=1000 cm^-1)     | Model C: 1588+1000[606] (lam_in=1400)  | tau_FID=3.57 fs | tau_echo(1st)=7.92 fs
    Buried conserv. (lam=850 cm^-1)  | Model A: 1588 only (lam_in=794)        | tau_FID=4.37 fs | tau_echo(1st)=8.45 fs
    Buried conserv. (lam=850 cm^-1)  | Model B: 1588+750 (lam_in=966.5)       | tau_FID=4.17 fs | tau_echo(1st)=8.38 fs
    Buried conserv. (lam=850 cm^-1)  | Model C: 1588+1000[606] (lam_in=1400)  | tau_FID=3.65 fs | tau_echo(1st)=7.98 fs

[SECTION 3] CONVERGED DRUDE-ONLY PADE HEOM, PHASE BOUNDARY, & TRANSPARENT KALRA AUDIT
  Pade [2/3] accuracy on coth(x/2) over [0.05, 10]: max rel err = 1.005e-04
  Drude HEOM J=0 vs analytical cumulant (N_ado=614): max err = 1.032e-04, trace err = 1.11e-15
  Drude HEOM convergence (J=62.82, lam=1000, tc=160): tier diff=9.94e-06, Pade3-vs-4 diff=7.77e-06, min_eig=0.00e+00
  Forster detailed balance check (dE = k_B T): Drude=2.718973, Drude+1588(damped-cos)=2.696075, Drude+1588(full-BO)=2.719186 (exact e=2.718282)
  Converged Drude-bath-only Pade [2/3] HEOM (NO vibrational mode) across physiological parameter box (T=310 K):
    SB screened  (J=10,   lam=1000, tc=160)  | Thop=833.9fs | tau_sup= 7.94fs | ov=0.0000 | maxCl1=0.026 | kF=0.0053/ps | kH/kF= 0.985
    SB vacuum    (J=20,   lam=1000, tc=160)  | Thop=417.0fs | tau_sup= 7.94fs | ov=0.0000 | maxCl1=0.053 | kF=0.0214/ps | kH/kF= 0.940
    Patwa 6D     (J=62.8, lam=1000, tc=160)  | Thop=132.7fs | tau_sup= 7.93fs | ov=0.0000 | maxCl1=0.161 | kF=0.2108/ps | kH/kF= 0.608
    Patwa 6D     (J=62.8, lam=850,  tc=160)  | Thop=132.7fs | tau_sup= 8.63fs | ov=0.0000 | maxCl1=0.174 | kF=0.3217/ps | kH/kF=   -  
    Patwa 6D     (J=62.8, lam=1000, tc=30)   | Thop=132.7fs | tau_sup= 7.35fs | ov=0.0000 | maxCl1=0.150 | kF=0.2744/ps | kH/kF=   -  
    Patwa 6D det (J=62.8, dE=388, lam=1000)  | Thop=132.7fs | tau_sup= 7.92fs | ov=0.0000 | maxCl1=0.157 | kF=0.4734/ps | kH/kF=   -  
    Corr c=0.8   (J=62.8, lam=1000, tc=160)  | Thop=132.7fs | tau_sup=18.22fs | ov=0.0000 | maxCl1=0.337 | kF=2.9295/ps | kH/kF=   -  
    Extreme ceil (J=101.2,lam=1000, tc=160)  | Thop= 82.4fs | tau_sup= 7.94fs | ov=0.0000 | maxCl1=0.249 | kF=0.5469/ps | kH/kF= 0.376
    Craddock FMO (J=60,   lam=35,   tc=50)   | Thop=139.0fs | tau_sup=48.92fs | ov=0.0433 | maxCl1=0.636 | kF=10.9748/ps | kH/kF=   -  
  Summary: Drude-only HEOM tau_sup = [7.35, 8.63] fs (c12=0), 18.22 fs (c12=0.8); separate cumulant FID w/1588 = [3.94, 4.37] fs
  Converged Drude HEOM coherent-oscillation phase boundary lambda_crit(J, tau_c) [dE=0, T=310 K, t_max=max(600, 8*T_hop)]:
    tau_c=  30 fs | J= 10.0:  8.48 cm^-1 (115.2x) | J= 20.0: 18.39 cm^-1 ( 53.2x) | J= 62.8: 61.09 cm^-1 ( 16.0x) | J=101.2: 112.70 cm^-1 (  8.7x)
    tau_c= 160 fs | J= 10.0:  2.14 cm^-1 (456.8x) | J= 20.0:  5.34 cm^-1 (183.2x) | J= 62.8: 36.72 cm^-1 ( 26.6x) | J=101.2: 88.77 cm^-1 ( 11.0x)
    tau_c=1000 fs | J= 10.0:  0.94 cm^-1 (1035.2x) | J= 20.0:  3.48 cm^-1 (280.7x) | J= 62.8: 32.30 cm^-1 ( 30.3x) | J=101.2: 82.84 cm^-1 ( 11.8x)
  Kalra (2023) incoherent Forster diffusion audit (a = 1.53 nm, tau_F = 2.5 ns; 3 vibrational models):
    Reference: Kalra et al. (2023) Trp-Trp dipole (mu=2.07 D, n=1.4, r=15.30 A, kappa=sqrt(2/3)) -> J = 2.51 cm^-1
    --- Model A: 1588 only (no extra mode; lam_intra=794 cm^-1) ---
      Kalra dipole (J=2.51, dE=0,   lam=1200) | 2*lam_tot=3988 | k_F=  0.07 ns^-1 | L_D(z=2)= 0.93 nm | L_D(z=3)= 1.14 nm
      Kalra dipole (J=2.51, dE=0,   lam=980)  | 2*lam_tot=3548 | k_F=  0.13 ns^-1 | L_D(z=2)= 1.25 nm | L_D(z=3)= 1.53 nm
      SB screened  (J=10,   dE=0,   lam=1200) | 2*lam_tot=3988 | k_F=  1.17 ns^-1 | L_D(z=2)= 3.70 nm | L_D(z=3)= 4.53 nm
      SB screened  (J=10,   dE=-150,lam=1200) | 2*lam_tot=3988 | k_F=  0.82 ns^-1 | L_D(z=2)= 3.10 nm | L_D(z=3)= 3.80 nm
      SB screened  (J=10,   dE=0,   lam=980)  | 2*lam_tot=3548 | k_F=  2.12 ns^-1 | L_D(z=2)= 4.98 nm | L_D(z=3)= 6.10 nm
      SB vacuum    (J=20,   dE=0,   lam=1200) | 2*lam_tot=3988 | k_F=  4.69 ns^-1 | L_D(z=2)= 7.41 nm | L_D(z=3)= 9.07 nm
      SB vacuum    (J=20,   dE=0,   lam=980)  | 2*lam_tot=3548 | k_F=  8.48 ns^-1 | L_D(z=2)= 9.96 nm | L_D(z=3)=12.20 nm
      6.0 D model  (J=62.8, dE=0,   lam=1200) | 2*lam_tot=3988 | k_F= 46.23 ns^-1 | L_D(z=2)=23.26 nm | L_D(z=3)=28.49 nm
      -> Effective J required for L_D = 6.6 nm (lam_env=980-1200, z=2-3): J_req = [10.82, 17.82] cm^-1
    --- Model B: 1588+750 (Jaiswal 2022 2-mode; lam_intra=966.5 cm^-1) ---
      Kalra dipole (J=2.51, dE=0,   lam=1200) | 2*lam_tot=4333 | k_F=  0.05 ns^-1 | L_D(z=2)= 0.78 nm | L_D(z=3)= 0.96 nm
      Kalra dipole (J=2.51, dE=0,   lam=980)  | 2*lam_tot=3893 | k_F=  0.09 ns^-1 | L_D(z=2)= 1.05 nm | L_D(z=3)= 1.28 nm
      SB screened  (J=10,   dE=0,   lam=1200) | 2*lam_tot=4333 | k_F=  0.83 ns^-1 | L_D(z=2)= 3.12 nm | L_D(z=3)= 3.82 nm
      SB screened  (J=10,   dE=-150,lam=1200) | 2*lam_tot=4333 | k_F=  0.59 ns^-1 | L_D(z=2)= 2.62 nm | L_D(z=3)= 3.21 nm
      SB screened  (J=10,   dE=0,   lam=980)  | 2*lam_tot=3893 | k_F=  1.49 ns^-1 | L_D(z=2)= 4.17 nm | L_D(z=3)= 5.11 nm
      SB vacuum    (J=20,   dE=0,   lam=1200) | 2*lam_tot=4333 | k_F=  3.33 ns^-1 | L_D(z=2)= 6.25 nm | L_D(z=3)= 7.65 nm
      SB vacuum    (J=20,   dE=0,   lam=980)  | 2*lam_tot=3893 | k_F=  5.95 ns^-1 | L_D(z=2)= 8.35 nm | L_D(z=3)=10.22 nm
      6.0 D model  (J=62.8, dE=0,   lam=1200) | 2*lam_tot=4333 | k_F= 32.88 ns^-1 | L_D(z=2)=19.62 nm | L_D(z=3)=24.03 nm
      -> Effective J required for L_D = 6.6 nm (lam_env=980-1200, z=2-3): J_req = [12.91, 21.14] cm^-1
    --- Model C: 1588+1000[606] (lumped full-Stokes proxy; lam_intra=1400 cm^-1) ---
      Kalra dipole (J=2.51, dE=0,   lam=1200) | 2*lam_tot=5200 | k_F=  0.03 ns^-1 | L_D(z=2)= 0.56 nm | L_D(z=3)= 0.69 nm
      Kalra dipole (J=2.51, dE=0,   lam=980)  | 2*lam_tot=4760 | k_F=  0.05 ns^-1 | L_D(z=2)= 0.74 nm | L_D(z=3)= 0.91 nm
      SB screened  (J=10,   dE=0,   lam=1200) | 2*lam_tot=5200 | k_F=  0.43 ns^-1 | L_D(z=2)= 2.24 nm | L_D(z=3)= 2.74 nm
      SB screened  (J=10,   dE=-150,lam=1200) | 2*lam_tot=5200 | k_F=  0.31 ns^-1 | L_D(z=2)= 1.90 nm | L_D(z=3)= 2.33 nm
      SB screened  (J=10,   dE=0,   lam=980)  | 2*lam_tot=4760 | k_F=  0.75 ns^-1 | L_D(z=2)= 2.96 nm | L_D(z=3)= 3.62 nm
      SB vacuum    (J=20,   dE=0,   lam=1200) | 2*lam_tot=5200 | k_F=  1.71 ns^-1 | L_D(z=2)= 4.48 nm | L_D(z=3)= 5.49 nm
      SB vacuum    (J=20,   dE=0,   lam=980)  | 2*lam_tot=4760 | k_F=  2.99 ns^-1 | L_D(z=2)= 5.92 nm | L_D(z=3)= 7.24 nm
      6.0 D model  (J=62.8, dE=0,   lam=1200) | 2*lam_tot=5200 | k_F= 16.91 ns^-1 | L_D(z=2)=14.07 nm | L_D(z=3)=17.23 nm
      -> Effective J required for L_D = 6.6 nm (lam_env=980-1200, z=2-3): J_req = [18.22, 29.47] cm^-1
    Model C frequency sensitivity at fixed lam_extra=606 cm^-1 (J=20, lam_env=1200):
      w_extra= 750.0 cm^-1 (S=0.808) | k_F= 1.52 ns^-1 | L_D(z=2)= 4.22 nm | L_D(z=3)= 5.16 nm
      w_extra=1000.0 cm^-1 (S=0.606) | k_F= 1.71 ns^-1 | L_D(z=2)= 4.48 nm | L_D(z=3)= 5.49 nm
      w_extra=1350.0 cm^-1 (S=0.449) | k_F= 2.05 ns^-1 | L_D(z=2)= 4.90 nm | L_D(z=3)= 6.00 nm
  Multi-site N=104 microtubule spiral polaron localization & OU collective decay (lam=1000, tc=160 fs):
    J_nn= 10.00 cm^-1 | lam/B_up=28.57 | mean PR=1.06 sites | max inst. SR/gamma=2.12
    J_nn= 20.00 cm^-1 | lam/B_up=14.29 | mean PR=1.14 sites | max inst. SR/gamma=2.57
    J_nn= 62.82 cm^-1 | lam/B_up= 4.55 | mean PR=1.41 sites | max inst. SR/gamma=3.70
    J_nn=101.20 cm^-1 | lam/B_up= 2.82 | mean PR=1.73 sites | max inst. SR/gamma=4.75
    OU collective decay N=  2 (J=62.82): tau(l1)=8.05 fs | tau(SR)=7.97 fs | SR(20fs)=1.02 (of 2)
    OU collective decay N=  8 (J=62.82): tau(l1)=8.23 fs | tau(SR)=8.19 fs | SR(20fs)=1.11 (of 8)
    OU collective decay N=104 (J=62.82): tau(l1)=8.28 fs | tau(SR)=8.19 fs | SR(20fs)=1.79 (of 104)

[SECTION 4] PHASE-SENSITIVE 2D-UV DISCRIMINATOR (1La-ONLY MODEL + 1La/1Lb CONTAMINATION AUDIT)
  [4.1] 1La-only double-crossed <45,-45,90,0> nulling: diag/1La-vib=0.0e+00, FRET=-1.9e-18, R2(60deg)=+0.062500
  Mukamel R2 identity err=8.88e-16; J=0 SE-ESA cancellation err=2.08e-17
  1La-only 5-sigma matched-filter minimum diagonal SNR (Tw in [2*tau_FWHM, 300 fs], dTw=5 fs; assuming 1Lb excluded/subtracted):
  (C_SE-ESA = erf((2J+30)/(2*sqrt(2)*Delta_line)) for Drude HEOM; C_SE-ESA = 0.80 assumed for narrow-line HS benchmarks)
    Pulse FWHM =  7.0 fs (T_ov = 14.0 fs, N_T = 58 delays):
      Physiol. SB scr (J=10,  lam=1000, tc=160)   | C_se=0.030 | ||C||_2=4.87e-02 | S_real=1.54e-04 | SNR(opt)=9.85e+02 | SNR(real)=3.24e+04
      Physiol. 6D     (J=62.8,lam=1000, tc=160)   | C_se=0.094 | ||C||_2=1.23e-01 | S_real=1.21e-03 | SNR(opt)=3.91e+02 | SNR(real)=4.15e+03
      Physiol. 6D+vib (J=62.8,fact. +1588)        | C_se=0.094 | ||C||_2=6.40e-02 | S_real=6.29e-04 | SNR(opt)=7.50e+02 | SNR(real)=7.94e+03
      Conserv. c=0.8  (J=62.8,lam=1000, c=0.8)    | C_se=0.094 | ||C||_2=7.64e-01 | S_real=7.51e-03 | SNR(opt)=6.28e+01 | SNR(real)=6.66e+02
      Craddock HS     (J=60,  gamma*=50 cm^-1)    | C_se=0.800 | ||C||_2=2.84e+00 | S_real=2.36e-01 | SNR(opt)=1.69e+01 | SNR(real)=2.11e+01
      Illustr. 300fs  (J=60,  gamma*=17.7 HS)     | C_se=0.800 | ||C||_2=4.19e+00 | S_real=3.49e-01 | SNR(opt)=1.15e+01 | SNR(real)=1.43e+01
      Static-only 20ps(J=60,  gamma*=0.265 HS)    | C_se=0.800 | ||C||_2=5.44e+00 | S_real=4.53e-01 | SNR(opt)=8.83e+00 | SNR(real)=1.10e+01
    Pulse FWHM = 10.0 fs (T_ov = 20.0 fs, N_T = 57 delays):
      Physiol. SB scr (J=10,  lam=1000, tc=160)   | C_se=0.030 | ||C||_2=4.18e-03 | S_real=1.32e-05 | SNR(opt)=1.15e+04 | SNR(real)=3.78e+05
      Physiol. 6D     (J=62.8,lam=1000, tc=160)   | C_se=0.094 | ||C||_2=1.20e-01 | S_real=1.18e-03 | SNR(opt)=4.00e+02 | SNR(real)=4.23e+03
      Physiol. 6D+vib (J=62.8,fact. +1588)        | C_se=0.094 | ||C||_2=6.43e-02 | S_real=6.32e-04 | SNR(opt)=7.46e+02 | SNR(real)=7.91e+03
      Conserv. c=0.8  (J=62.8,lam=1000, c=0.8)    | C_se=0.094 | ||C||_2=5.54e-01 | S_real=5.45e-03 | SNR(opt)=8.66e+01 | SNR(real)=9.17e+02
      Craddock HS     (J=60,  gamma*=50 cm^-1)    | C_se=0.800 | ||C||_2=2.69e+00 | S_real=2.24e-01 | SNR(opt)=1.78e+01 | SNR(real)=2.23e+01
      Illustr. 300fs  (J=60,  gamma*=17.7 HS)     | C_se=0.800 | ||C||_2=4.07e+00 | S_real=3.39e-01 | SNR(opt)=1.18e+01 | SNR(real)=1.47e+01
      Static-only 20ps(J=60,  gamma*=0.265 HS)    | C_se=0.800 | ||C||_2=5.35e+00 | S_real=4.46e-01 | SNR(opt)=8.97e+00 | SNR(real)=1.12e+01
    Pulse FWHM = 20.0 fs (T_ov = 40.0 fs, N_T = 53 delays):
      Physiol. SB scr (J=10,  lam=1000, tc=160)   | C_se=0.030 | ||C||_2=3.38e-03 | S_real=1.07e-05 | SNR(opt)=1.42e+04 | SNR(real)=4.67e+05
      Physiol. 6D     (J=62.8,lam=1000, tc=160)   | C_se=0.094 | ||C||_2=8.88e-02 | S_real=8.73e-04 | SNR(opt)=5.41e+02 | SNR(real)=5.73e+03
      Physiol. 6D+vib (J=62.8,fact. +1588)        | C_se=0.094 | ||C||_2=5.11e-02 | S_real=5.02e-04 | SNR(opt)=9.40e+02 | SNR(real)=9.96e+03
      Conserv. c=0.8  (J=62.8,lam=1000, c=0.8)    | C_se=0.094 | ||C||_2=4.90e-01 | S_real=4.82e-03 | SNR(opt)=9.80e+01 | SNR(real)=1.04e+03
      Craddock HS     (J=60,  gamma*=50 cm^-1)    | C_se=0.800 | ||C||_2=2.39e+00 | S_real=1.99e-01 | SNR(opt)=2.01e+01 | SNR(real)=2.51e+01
      Illustr. 300fs  (J=60,  gamma*=17.7 HS)     | C_se=0.800 | ||C||_2=3.80e+00 | S_real=3.16e-01 | SNR(opt)=1.26e+01 | SNR(real)=1.58e+01
      Static-only 20ps(J=60,  gamma*=0.265 HS)    | C_se=0.800 | ||C||_2=5.10e+00 | S_real=4.25e-01 | SNR(opt)=9.41e+00 | SNR(real)=1.18e+01

  [4.2] Single-residue 1La/1Lb contamination & discrimination audit (Yang 2012, Jaiswal 2022, Albinsson 1992):
    theta_ab=85.0 deg | I_coh(R2: b,a,b,a)=+0.082700 | I_coh(R1)=-0.082700 | I_coh(incoh IC)=-3.2e-20 | R_intra(mu_b/mu_a=0.40/0.455/0.539)=0.0662/0.0856/0.1201
    theta_ab=90.0 deg | I_coh(R2: b,a,b,a)=+0.083333 | I_coh(R1)=-0.083333 | I_coh(incoh IC)=9.9e-51 | R_intra(mu_b/mu_a=0.40/0.455/0.539)=0.0667/0.0863/0.1211
    Single-site 1La/1Lb Drude pure-dephasing lower bound (nonpolar 1Lb, lam=1000, tc=160): tau_FID(1La/1Lb)=11.34 fs vs inter-site 7.95 fs
    Transform-limited Gaussian pulse bandwidth at 295 nm (red-edge 1La-only selectivity check):
      FWHM= 7.0 fs -> dnu_FWHM=2102.7 cm^-1 (dlam=18.30 nm at 295 nm)
      FWHM=10.0 fs -> dnu_FWHM=1471.9 cm^-1 (dlam=12.81 nm at 295 nm)
      FWHM=20.0 fs -> dnu_FWHM= 736.0 cm^-1 (dlam= 6.40 nm at 295 nm)
    Broadband single-residue 1La/1Lb signal S_intra = R_intra*||C_ab||_2 (R_intra=0.08626) vs inter-site S_real:
      FWHM= 7.0 fs (T_ov=14.0 fs, N=58):
        1La/1Lb Drude-only (11.34 fs)| ||C||_2=0.232 | S_intra=0.0200 | /Phys6D=  16.6x | /SB10=  129.6x | /Craddock=0.084x
        1La/1Lb T2= 30.0 fs          | ||C||_2=1.178 | S_intra=0.1016 | /Phys6D=  84.3x | /SB10=  659.0x | /Craddock=0.430x
        1La/1Lb T2= 50.0 fs          | ||C||_2=1.775 | S_intra=0.1531 | /Phys6D= 127.0x | /SB10=  993.2x | /Craddock=0.648x
        1La/1Lb T2= 70.0 fs          | ||C||_2=2.244 | S_intra=0.1935 | /Phys6D= 160.5x | /SB10= 1255.4x | /Craddock=0.818x
        1La/1Lb T2=220.0 fs          | ||C||_2=4.289 | S_intra=0.3700 | /Phys6D= 306.9x | /SB10= 2399.8x | /Craddock=1.564x
      FWHM=10.0 fs (T_ov=20.0 fs, N=57):
        1La/1Lb Drude-only (11.34 fs)| ||C||_2=0.050 | S_intra=0.0043 | /Phys6D=   3.7x | /SB10=  327.1x | /Craddock=0.019x
        1La/1Lb T2= 30.0 fs          | ||C||_2=0.964 | S_intra=0.0832 | /Phys6D=  70.4x | /SB10= 6283.6x | /Craddock=0.371x
        1La/1Lb T2= 50.0 fs          | ||C||_2=1.574 | S_intra=0.1358 | /Phys6D= 115.0x | /SB10=10259.1x | /Craddock=0.605x
        1La/1Lb T2= 70.0 fs          | ||C||_2=2.059 | S_intra=0.1776 | /Phys6D= 150.4x | /SB10=13419.0x | /Craddock=0.792x
        1La/1Lb T2=220.0 fs          | ||C||_2=4.166 | S_intra=0.3594 | /Phys6D= 304.3x | /SB10=27147.0x | /Craddock=1.602x
      FWHM=20.0 fs (T_ov=40.0 fs, N=53):
        1La/1Lb Drude-only (11.34 fs)| ||C||_2=0.000 | S_intra=0.0000 | /Phys6D=   0.0x | /SB10=    0.1x | /Craddock=0.000x
        1La/1Lb T2= 30.0 fs          | ||C||_2=0.495 | S_intra=0.0427 | /Phys6D=  48.9x | /SB10= 3992.4x | /Craddock=0.214x
        1La/1Lb T2= 50.0 fs          | ||C||_2=1.055 | S_intra=0.0910 | /Phys6D= 104.3x | /SB10= 8510.4x | /Craddock=0.457x
        1La/1Lb T2= 70.0 fs          | ||C||_2=1.547 | S_intra=0.1335 | /Phys6D= 153.0x | /SB10=12478.0x | /Craddock=0.670x
        1La/1Lb T2=220.0 fs          | ||C||_2=3.773 | S_intra=0.3255 | /Phys6D= 373.0x | /SB10=30427.2x | /Craddock=1.634x
    Beat-frequency separation: 1JFF inter-site Omega_12 <= 390.1 (SB) / 407.8 (6D) cm^-1 vs 1La/1Lb vibronic 720-750 & 1588 cm^-1 (caveat: |dE_ab| crosses 0 during solvation)
    Late-delay window Tw in [250, 600 fs] (dTw=5 fs, N=71 delays):
      1La/1Lb residual (T2= 30.0 fs)         | ||C||_2=4.515e-04 | S_intra=3.894e-05
      1La/1Lb residual (T2= 50.0 fs)         | ||C||_2=1.583e-02 | S_intra=1.365e-03
      1La/1Lb residual (T2= 70.0 fs)         | ||C||_2=7.706e-02 | S_intra=6.647e-03
      1La/1Lb residual (T2=220.0 fs)         | ||C||_2=1.492e+00 | S_intra=1.287e-01
      Craddock HS     (J=60, gamma*=50)      | ||C||_2=1.127 | S_real=0.0939 | SNR(1-samp)= 53.22 | SNR(MT-ctrl)= 75.27
      Illustr. 300fs  (J=60, gamma*=17.7)    | ||C||_2=3.221 | S_real=0.2684 | SNR(1-samp)= 18.63 | SNR(MT-ctrl)= 26.34
      Static-only 20ps(J=60, gamma*=0.265)   | ||C||_2=6.225 | S_real=0.5188 | SNR(1-samp)=  9.64 | SNR(MT-ctrl)= 13.63
    Late-delay window Tw in [500, 1000 fs] (dTw=5 fs, N=101 delays):
      1La/1Lb residual (T2= 30.0 fs)         | ||C||_2=1.085e-07 | S_intra=9.361e-09
      1La/1Lb residual (T2= 50.0 fs)         | ||C||_2=1.066e-04 | S_intra=9.198e-06
      1La/1Lb residual (T2= 70.0 fs)         | ||C||_2=2.167e-03 | S_intra=1.869e-04
      1La/1Lb residual (T2=220.0 fs)         | ||C||_2=4.863e-01 | S_intra=4.195e-02
      Craddock HS     (J=60, gamma*=50)      | ||C||_2=0.326 | S_real=0.0272 | SNR(1-samp)=184.09 | SNR(MT-ctrl)=260.35
      Illustr. 300fs  (J=60, gamma*=17.7)    | ||C||_2=2.227 | S_real=0.1856 | SNR(1-samp)= 26.94 | SNR(MT-ctrl)= 38.10
      Static-only 20ps(J=60, gamma*=0.265)   | ||C||_2=7.193 | S_real=0.5994 | SNR(1-samp)=  8.34 | SNR(MT-ctrl)= 11.80

==============================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 76.16 s.
==============================================================================================
```

## Sources

- G. L. Celardo et al., *"On the existence of superradiant excitonic states in microtubules"*, *New J. Phys.* **21**, 023005 (2019), [arXiv:1809.03438](https://arxiv.org/abs/1809.03438).
- J. Echternach, *Front. Mol. Biosci.* **13**:1840116 (2026), [10.3389/fmolb.2026.1840116](https://doi.org/10.3389/fmolb.2026.1840116).
- T. J. A. Craddock et al., *"The feasibility of coherent energy transfer in microtubules"*, *J. R. Soc. Interface* **11**, 20140677 (2014), [arXiv:1405.3170](https://arxiv.org/abs/1405.3170).
- A. P. Kalra et al., *ACS Cent. Sci.* **9**(3), 352–361 (2023), [PMC10037452](https://pmc.ncbi.nlm.nih.gov/articles/PMC10037452/).
- N. S. Babcock et al., *"Ultraviolet Superradiance from Mega-Networks of Tryptophan in Biological Architectures"*, *J. Phys. Chem. B* **128**, 4035–4046 (2024), [arXiv:2302.01469](https://arxiv.org/abs/2302.01469).
- H. Patwa, N. S. Babcock, & P. Kurian, *Front. Phys.* **12**:1387271 (2024), [10.3389/fphy.2024.1387271](https://doi.org/10.3389/fphy.2024.1387271).
- V. K. Jaiswal et al., *J. Am. Chem. Soc.* **144**, 12884–12892 (2022), [PMC9305959](https://pmc.ncbi.nlm.nih.gov/articles/PMC9305959/).
- J. Yang, L. Zhang, L. Wang, & D. Zhong, *J. Am. Chem. Soc.* **134**, 16460–16463 (2012), [PMC3468670](https://pmc.ncbi.nlm.nih.gov/articles/PMC3468670/).
- Salmahaminati & D. Roca-Sanjuán, *ACS Omega* **9**, 35356–35363 (2024), [PMC11339992](https://pmc.ncbi.nlm.nih.gov/articles/PMC11339992/).
- M. Torrez, A. Brajanovska, & K. Slowinska, *ACS Omega* **9**, 29848–29856 (2024), [PMC11238237](https://pmc.ncbi.nlm.nih.gov/articles/PMC11238237/).
- Y. Qin, C.-W. Chang, L. Wang, & D. Zhong, *J. Phys. Chem. B* **116**, 13320–13330 (2012), [PMC3499651](https://pmc.ncbi.nlm.nih.gov/articles/PMC3499651/).
- R. Wang et al., *"In-plane dielectric constant and conductivity of confined water"*, *Nature* **646**, 606–610 (2025), [arXiv:2407.21538](https://arxiv.org/abs/2407.21538).
- L. Gassab, O. Pusuluk, & T. J. A. Craddock, *Entropy* **28**(2), 204 (2026), [10.3390/e28020204](https://doi.org/10.3390/e28020204).
- F. Firmenich, P. Firmenich, & L. Firmenich, bioRxiv (2026), [10.64898/2026.05.10.724047](https://doi.org/10.64898/2026.05.10.724047).
- D. W. Pierce & S. G. Boxer, *Biophys. J.* **68**, 1583–1591 (1995), [PMC1282053](https://pmc.ncbi.nlm.nih.gov/articles/PMC1282053/).
- B. Albinsson & B. Nordén, *J. Phys. Chem.* **96**, 6204–6212 (1992), [10.1021/j100194a023](https://doi.org/10.1021/j100194a023).
- R. M. Hochstrasser, *Chem. Phys.* **266**, 273–284 (2001), [10.1016/S0301-0104(01)00232-4](https://doi.org/10.1016/S0301-0104(01)00232-4).
- J. Hu, R.-X. Xu, & Y. Yan, *J. Chem. Phys.* **133**, 101106 (2010), [10.1063/1.3484491](https://doi.org/10.1063/1.3484491).
- C. Consani et al., *Science* **339**, 1586–1589 (2013), [10.1126/science.1230758](https://doi.org/10.1126/science.1230758).

## Comparison with known results

- **Earlier Physics Commons submissions:** Updates issue `#11541` (`CHANGES.md`); no other PC-314 submissions exist.
- **Craddock et al. (2014)** (`arXiv:1405.3170`): Assumed $\gamma^*=50$ cm$^{-1}$ ($300$–$600$ fs beating). **New:** Tubulin Stokes shifts ($\lambda_{\rm env}=977.5$–$1308.4$ cm$^{-1}$) give **$7.35$–$8.63$ fs** ($18.22$ fs at $c_{12}=0.8$) in converged Drude-bath-only Padé HEOM (no vibrational mode) and **$3.94$–$4.37$ fs** in the separate cumulant FID calculation adding the 1588 cm$^{-1}$ mode; coherent oscillations require $\lambda_{\rm env}<36.72$ cm$^{-1}$ ($26.6\times$ below tubulin at $J=62.82$, $\tau_c=160$ fs).
- **Celardo (2019), Babcock (2024), Patwa (2024), Gassab (2026):** Use $\mu=6.0$ D ($J_{\rm NN}=62.82$ cm$^{-1}$, $\lambda=0$). **New:** QED audit shows $6.0$ D exceeds Trp $^1L_a$ dipoles ($1.68$–$3.45$ D) by $3.0$–$12.7\times$ in $J_{ij}$; $N=104$ spirals localize to PR $=1.06$–$1.73$ ($\tau=8.0$–$8.3$ fs).
- **Kalra et al. (2023)** (`PMC10037452`): Measured $L_D=6.6\pm 0.1$ nm ($1.54$ nm FRET at $\mu_{\rm Trp}=2.07$ D). **New:** At $J=2.51$ cm$^{-1}$, all models give $0.56$–$1.53$ nm. At $J=20$ cm$^{-1}$, 1588 cm$^{-1}$ alone gives **$7.41$–$12.20$ nm** ($J_{\rm req}=10.82$–$17.82$), adding Jaiswal's 750 cm$^{-1}$ mode gives $6.25$–$10.22$ nm, and **$4.48$–$7.24$ nm** (bracketing $6.6$ nm) requires the added 606 cm$^{-1}$ mode at 1000 cm$^{-1}$ ($J_{\rm req}=18.22$–$29.47$ cm$^{-1}$); Drude HEOM confirms $k_{\rm HEOM}/k_F\le 0.985$.
- **Firmenich et al. (2026)** (`10.64898/2026.05.10.724047`): Generic $13$ fs baseline. **New:** Stokes-shift-anchored Drude-HEOM ($7.35$–$8.63$ fs), cumulant FID/echo ($3.94$–$8.67$ / $8.07$–$46.6$ fs), $\lambda_{\rm crit}$, and 2D-UV $^1L_a/^1L_b$ bounds.
- **Echternach (2026)** (`10.3389/fmolb.2026.1840116`, Sec. 3.1.5, 4.1.1, 4.2.3): Scales *static* noise by $(1030/74)^2\approx 194$ ($\sim 20$ ps), leaving dynamic fluctuations open. **New:** Onsager–Pekar KK shows high $\varepsilon_\parallel$ increases $\lambda_{\rm solv}$ ($+2.74$–$3.15\%$) and shortens $\tau_{\rm echo}$; 2D-UV audit gives $^1L_a$-only SNR bounds ($11.0$–$25.1$) and shows testing Prediction 6 requires separating single-residue $^1L_a/^1L_b$ coherence (weight $1/12$, $30$–$220$ fs) via controls, red-edge tuning, or late delays ($250$–$600$ fs: differenced SNR $13.6$–$75.3$).
