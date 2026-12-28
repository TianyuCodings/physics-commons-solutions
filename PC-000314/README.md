# PC-314: Coherent transport of electronic excitation in microtubules

# PC-000314: Rigorous Open-Quantum-System Bounds on Electronic Phase Coherence, Transport, and 2D-UV Detectability in Microtubules

## Result

Under physiological conditions ($T = 310\text{ K}$, $k_B T = 215.46\text{ cm}^{-1}$) and using published structural, optical, and hydration parameters of the 8-tryptophan (Trp) $\alpha\beta$-tubulin heterodimer (PDB `1JFF`) and 13-protofilament microtubule lattice ($104\text{ Trp}$ per spiral), we establish four quantitative bounds that jointly constrain electronic phase coherence lifetime, transport mechanism, and phase-sensitive experimental detectability:

1. **Kramers–Kronig / Onsager–Pekar no-go bound against nanoconfined-water dielectric protection (refuting the $\Gamma \propto 1/\varepsilon^2$ extrapolation in Echternach 2026):**
   For a neutral dipolar $^1L_a$ transition ($\Delta\mu \approx 5\text{–}6\text{ D}$, Pierce & Boxer 1995), raising the static/GHz dielectric constant from bulk water ($\varepsilon_0 = 78.4$) to the nanoconfined hBN-channel value measured by Wang et al. (2025) ($\varepsilon_\parallel = 1{,}030 \pm 350$ at $0.1\text{ kHz}\text{–}1.1\text{ GHz}$, $\sigma_\parallel \approx 3\text{ S/m}$) strictly **increases** the Kramers–Kronig-constrained solvation reorganization energy $\lambda_{\text{solv}}$—by **$+2.74\%$** in the Onsager cavity reaction-field factor $f_{\text{Ons}}(\varepsilon_0) - f_{\text{Ons}}(\varepsilon_\infty)$ ($0.63978 \to 0.65734$) and **$+2.14\%$** in the Born–Pekar factor $\varepsilon_\infty^{-1} - \varepsilon_0^{-1}$ ($0.55003 \to 0.56181$)—while proton conductivity $\sigma_\parallel = 3\text{ S/m}$ saturates $\lambda_{\text{solv}}$ upward to the full conducting-cavity limit ($+2.97\%$). In linear-response Onsager–Debye–conductive electrodynamics ($\Delta\mu = 5.5\text{ D}, a = 3.5\text{ Å}$), the two-site free-induction coherence time remains $\tau_{\text{FID}} \in [6.56, 7.46]\text{ fs}$ across $\tau_D \in [8.3\text{ ps}, 1\text{ ns}]$ (vs. $7.49\text{ fs}$ in bulk water), and the echo-rephased time scales as $\tau_{\text{echo}} \propto (\tau_D/\varepsilon_0)^{1/3}$ at fixed $\tau_D$—strictly *decreasing* from $181.69\text{ fs}$ ($\varepsilon_0 = 20$) to $44.88\text{ fs}$ ($\varepsilon_0 = 1{,}030$) and $9.15\text{ fs}$ ($\varepsilon_0 = 50{,}000$) at $\tau_D = 145\text{ ps}$ (and $44.10\text{ fs}$ with $\sigma_\parallel = 3\text{ S/m}$), falsifying $\Gamma \propto 1/\varepsilon^2$ protection.

2. **Coupling-envelope QED audit and Stokes-shift-constrained electronic phase coherence lifetime bounds:**
   - **QED / Strickler–Berg audit:** The value $\mu = 6.0\text{ D}$ used in Celardo et al. (2019), Babcock et al. (2024), Patwa et al. (2024), and Gassab et al. (2026) yields $\gamma = 0.00273\text{ cm}^{-1}$ ($\tau_{\text{rad}} = 1.944\text{ ns}$ at $280\text{ nm}$ in vacuum) and oscillator strength $f = 0.6045$. By contrast, measured Trp $^1L_a$ absorption ($f \in [0.10, 0.15]$, up to $0.20$ for $^1L_a + {}^1L_b$; Albinsson & Nordén 1992) and aqueous radiative lifetime $\tau_{\text{rad}} = \tau_F/\Phi_F \approx 20\text{–}23\text{ ns}$ (Lakowicz; $350\text{ nm}, n = 1.333$) pin the physical transition dipole to $\mu_{\text{tr}} \in [2.11, 2.99]\text{ D}$ (down to $1.68\text{ D}$ with Lorentz local-field correction, and $\le 3.45\text{ D}$ for $f \le 0.20$), whereas $5\text{–}6\text{ D}$ is the *permanent* dipole change $|\Delta\vec{\mu}|$ (Pierce & Boxer 1995). Hence the $6.0\text{ D}$ vacuum nearest-neighbor coupling ($J_{\text{NN}} = 62.82\text{ cm}^{-1}$, Patwa et al. 2024; geometric ceiling $101.20\text{ cm}^{-1}$ for $\alpha\text{W407–}\beta\text{W346}$ at $15.30\text{ Å}$, $|\kappa|\le 2$) is a **$3.0\text{–}6.0\times$** vacuum (**$6.3\text{–}12.7\times$** protein-screened at $n = 1.45$) upper envelope over the physical Strickler–Berg coupling ($J_{\text{NN}} \approx 5\text{–}20\text{ cm}^{-1}$).
   - **Coherence lifetime bounds:** Native tubulin's measured UV fluorescence maximum ($330\text{–}335\text{ nm}$ vs. nonpolar indole $308\text{–}310\text{ nm}$) directly bounds the environmental reorganization energy to $\lambda_{\text{env}} \in [977.5, 1{,}308.4]\text{ cm}^{-1}$, supplemented by the covalent intramolecular $1{,}588\text{ cm}^{-1}$ indole $^1L_a$ mode ($S_{\text{HR}} = 0.50, \lambda_{\text{intra},1} = 794\text{ cm}^{-1}$). For multi-component protein-Trp hydration baths at $310\text{ K}$, non-Markovian cumulant bounds give:
     $$\tau_{\text{FID}} \in [6.64,\, 8.67]\text{ fs} \;\;(\text{solvent only}), \qquad \tau_{\text{FID}} \in [3.94,\, 4.37]\text{ fs} \;\;(\text{including } 1{,}588\text{ cm}^{-1}\text{ mode}),$$
     and echo-rephased homogeneous coherence time
     $$\tau_{\text{echo}} \in [19.6,\, 46.6]\text{ fs} \;\;(\text{solvent only}), \qquad \tau_{\text{echo}} \in [8.0,\, 43.6]\text{ fs} \;\;(\text{including } 1{,}588\text{ cm}^{-1}\text{ mode}).$$
     In converged anisotropic Padé $[2/3]$ HEOM (validated to $1.03 \times 10^{-4}$ vs. exact cumulant at $J=0$ and $< 10^{-5}$ tier/pole convergence), site-superposition $1/e$ coherence persists for $\tau_{\text{sup}} \in [8.0, 9.0]\text{ fs}$ across $J \in [10, 101.2]\text{ cm}^{-1}$, $\lambda_{\text{env}} \in [850, 1{,}000]\text{ cm}^{-1}$, $\tau_c \in [30, 160]\text{ fs}$, and $\Delta E \in [0, 388]\text{ cm}^{-1}$ (at most $19.0\text{ fs}$ even under hypothetical $80\%$ inter-site bath correlation $c_{12} = 0.8$).

3. **Coherent-vs-incoherent transport phase boundary, multi-site localization, and Kalra (2023) reconciliation:**
   - **HEOM coherent-oscillation phase boundary:** At exact resonance ($\Delta E = 0, T = 310\text{ K}$), underdamped coherent population oscillations ($P_1(t)$ overshooting equilibrium $0.5$) require $\lambda_{\text{env}} < \lambda_{\text{crit}}(J, \tau_c)$, where at $\tau_c = 160\text{ fs}$:
     $$\lambda_{\text{crit}}(10\text{ cm}^{-1}) = 1.35\text{ cm}^{-1}, \quad \lambda_{\text{crit}}(20) = 5.35\text{ cm}^{-1}, \quad \lambda_{\text{crit}}(62.82) = 36.71\text{ cm}^{-1}, \quad \lambda_{\text{crit}}(101.2) = 88.70\text{ cm}^{-1}.$$
     Across all $\tau_c \in [30, 1{,}000]\text{ fs}$, native tubulin's Stokes-shift floor ($\lambda_{\text{env}} \ge 977.5\text{ cm}^{-1}$) exceeds $\lambda_{\text{crit}}$ by **$234\text{–}1{,}129\times$** (Strickler–Berg $J=10\text{ cm}^{-1}$), **$58\text{–}279\times$** ($J=20\text{ cm}^{-1}$), **$16.0\text{–}30.3\times$** ($6.0\text{ D}$ $J=62.82\text{ cm}^{-1}$), and **$8.7\text{–}11.8\times$** even at the unscreened geometric ceiling ($J=101.2\text{ cm}^{-1}$). Every physiological HEOM trajectory has **zero overshoot** (`ov = 0.0000`) and $\tau_{\text{sup}} \ll T_{\text{hop}} = \pi\hbar/(2J) \in [82.4, 833.9]\text{ fs}$.
   - **Equivalence to incoherent Förster transfer:** Asymptotic HEOM rates match KMS-consistent Generalized Förster hopping to $k_{\text{HEOM}}/k_F = 0.985$ ($J=10\text{ cm}^{-1}$) and $0.940$ ($J=20\text{ cm}^{-1}$), and exhibit non-perturbative adiabatic/polaron *suppression* ($k_{\text{HEOM}}/k_F = 0.608$ at $62.82\text{ cm}^{-1}$, $0.376$ at $101.2\text{ cm}^{-1}$)—never coherent rate enhancement.
   - **Kalra (2023) & Babcock (2024) reconciliation without $> 100\text{ fs}$ coherence:** Purely phase-incoherent Förster hopping with full native tubulin Stokes shift ($2\lambda_{\text{tot}} \approx 5{,}200\text{ cm}^{-1}$, $a = 1.53\text{ nm}, \tau_F = 2.5\text{ ns}$) yields $L_D = 1.90\text{–}2.74\text{ nm}$ at $J = 10\text{ cm}^{-1}$ and **$L_D = 4.48\text{–}7.24\text{ nm}$** at $J = 20\text{ cm}^{-1}$ ($\lambda_{\text{env}} = 980\text{–}1{,}200\text{ cm}^{-1}$), bracketing Kalra et al. (2023)'s $6.6 \pm 0.1\text{ nm}$ with zero phase coherence, whereas $J = 62.82\text{ cm}^{-1}$ overpredicts it ($14.07\text{–}17.23\text{ nm}$). In an $N = 104$ microtubule spiral, polaron self-trapping ($\lambda_{\text{env}}/B_{\text{up}} \in [2.82, 28.57]$) collapses instantaneous eigenstates to mean participation ratio $\text{PR} = 1.06\text{–}1.73$ sites and drives both $l_1$-coherence and collective superradiant excess to $1/e$ in **$8.5\text{ fs}$** (identical to $N = 2$ and $N = 8$), proving zero collective $N$-scaling coherence protection.

4. **Phase-sensitive 2D-UV experimental discriminator and $5\sigma$ SNR detectability bounds:**
   In double-crossed polarization $\langle\pi/4, -\pi/4, \pi/2, 0\rangle$ at $270\text{–}290\text{ nm}$, diagonal bleach/SE, single-site intramolecular $1{,}588\text{ cm}^{-1}$ vibronic beating, and incoherent Förster cross-peaks vanish identically (to $< 10^{-17}$), while inter-site electronic coherence survives with weight $+\frac{1}{12}\sin^2\theta_{12}$ modulated by SE–ESA spectral-overlap contrast. Computing the non-perturbative HEOM coherence propagator $C_{\text{pol}}(T_w) = G_{21,21}(T_w) - G_{12,21}(T_w)$ over $T_w \in [2\tau_{\text{FWHM}}, 300\text{ fs}]$ ($\Delta T_w = 5\text{ fs}$, 8-Trp dilution $2/8 = 1/4$) gives sharp $5\sigma$ matched-filter diagonal SNR thresholds:
   - **Craddock (2014) ($\gamma^* = 50\text{ cm}^{-1}$) / Echternach-protected ($\tau_{\text{coh}} = 300\text{ fs}$) regime:** $\text{SNR}_{\text{diag}}^{\min} = \mathbf{14\text{–}25}$ (realistic SE–ESA contrast) / $\mathbf{11\text{–}20}$ (optimistic $C_{\text{SE-ESA}}=1$) for $\tau_{\text{FWHM}} = 7\text{–}20\text{ fs}$—directly falsifiable with existing 2D-UV spectrometers ($\text{SNR} \sim 10^2\text{–}10^3$, polarizer extinction $< 10^{-3}$).
   - **Physiological Stokes-shift-bounded regime ($\lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}, \tau_c = 160\text{ fs}$):** $\text{SNR}_{\text{diag}}^{\min} = \mathbf{7.9 \times 10^3\text{–}1.0 \times 10^4}$ ($6.0\text{ D}$ with $1{,}588\text{ cm}^{-1}$ mode; $4.2 \times 10^3\text{–}5.7 \times 10^3$ without vib) and $\mathbf{3.2 \times 10^4\text{–}4.7 \times 10^5}$ (Strickler–Berg $J = 10\text{ cm}^{-1}$) realistically (or $7.5 \times 10^2\text{–}1.4 \times 10^4$ optimistically). Furthermore, in the physiological regime, initial phase memory crosses zero near $T_w \approx 15\text{ fs}$; any $O(J^2)$ residual at $T_w > 20\text{ fs}$ is a non-oscillatory population-slaved tail rather than underdamped coherent beating.

## Claim

**partial result** (improvement of the published theoretical/numerical-bound record and quantitative experimental falsification thresholds; direct wet-lab 2D-UV spectroscopy on intact microtubules remains required to complete the experimental target of PC-314).

## Which open part

PC-314 asks three coupled questions at physiological temperature and hydration: (i) how long electronic phase coherence persists in intact microtubules, (ii) whether it persists long enough to mediate excitation transport, and (iii) how to distinguish coherent migration from incoherent transfer using a phase-sensitive observable.

This work resolves the open theoretical and numerical-bound parts (i)–(ii) within linear Gaussian spin-boson / Frenkel-exciton open-quantum-system theory constrained directly by published tubulin/microtubule experimental data—closing the nanoconfined-water dielectric-screening loophole raised in Echternach (2026) (`10.3389/fmolb.2026.1840116`, Sec. 5.1), auditing the $\mu = 6.0\text{ D}$ coupling overestimate in Celardo et al. (2019) / Babcock et al. (2024) / Patwa et al. (2024), establishing the converged non-perturbative HEOM coherent-oscillation phase boundary $\lambda_{\text{crit}}(J,\tau_c)$, and deriving polarization-filtered 2D-UV $5\sigma$ SNR falsification thresholds for part (iii). What remains open is the direct wet-lab execution of double-crossed sub-$20\text{ fs}$ 2D-UV spectroscopy on intact hydrated microtubules (which our bounds show can already falsify $\tau_{\text{coh}} \ge 100\text{–}300\text{ fs}$ models at $\text{SNR}_{\text{diag}} \ge 25$) and any hypothetical strongly non-Gaussian or non-equilibrium active-driving mechanism outside equilibrium linear-response bath electrodynamics.

## Derivation

### 1. Kramers–Kronig / Onsager–Pekar No-Go Bound Against Nanoconfined-Water Screening

Echternach (2026, Sec. 5.1 & Table 1) synthesizes the observation by Wang et al. (2025) of a giant in-plane dielectric constant $\varepsilon_\parallel = 1{,}030 \pm 350$ and proton conductivity $\sigma_\parallel \approx 3\text{ S/m}$ at $0.1\text{ kHz}\text{–}1.1\text{ GHz}$ in $1.5\text{ nm}$ hBN water channels and extrapolates static-Coulomb ion-scattering scaling ($\Gamma \propto 1/\varepsilon^2$, from charge-superposition analyses) to tryptophan electronic excitons at $1.3\text{–}1.8\text{ nm}$ spacing. Three independent electrodynamic constraints refute this scaling for neutral dipolar $^1L_a$ excitations:

1. **Frequency separation:** Wang et al. (2025) measure $\varepsilon_\parallel$ at $\nu \le 1.1\text{ GHz}$ ($\tilde{\nu} \le 0.037\text{ cm}^{-1}$), which lies $5.9 \times 10^3\times$ below the thermal fluctuation frequency $k_B T/h = 6.459\text{ THz}$ ($215.46\text{ cm}^{-1}$) at $310\text{ K}$ and $10^6\times$ below the $280\text{ nm}$ ($1.07 \times 10^{15}\text{ Hz}$) optical transition where $\varepsilon_\infty = n^2 \approx 1.777$ (water) or $2.10$ (protein).
2. **Exact Kramers–Kronig sum rule for dipolar solvation (Onsager cavity and Born–Pekar):**
   An electrically neutral Trp $^1L_a$ excitation undergoes a permanent dipole change $|\Delta\vec{\mu}| = |\vec{\mu}_{^1L_a} - \vec{\mu}_{S_0}| \approx 5\text{–}6\text{ D}$ (Pierce & Boxer 1995) inside an effective molecular cavity of radius $a$ (with $\varepsilon_c = 1$). The linear reaction-field susceptibility is $\chi_R(\omega) = \frac{1}{4\pi\epsilon_0 a^3} f_{\text{Ons}}(\varepsilon(\omega))$, with
   $$f_{\text{Ons}}(\varepsilon) = \frac{2(\varepsilon - 1)}{2\varepsilon + 1}.$$
   By the fluctuation–dissipation theorem, the bath spectral density is $J_{\text{solv}}(\omega) = (\Delta\mu)^2 \operatorname{Im}\chi_R(\omega)$. Because $\chi_R(\omega) - \chi_R(\infty)$ is analytic in the upper half-plane for any passive dielectric ($\operatorname{Im}\varepsilon(\omega) \ge 0$ for $\omega > 0$), the Kramers–Kronig dispersion relation fixes the total solvation reorganization energy exactly:
   $$\lambda_{\text{solv}} = \frac{1}{\pi}\int_0^\infty \frac{J_{\text{solv}}(\omega)}{\omega}\,d\omega = \frac{(\Delta\mu)^2}{8\pi\epsilon_0 a^3}\Big[f_{\text{Ons}}(\varepsilon_0) - f_{\text{Ons}}(\varepsilon_\infty)\Big].$$
   Since $f_{\text{Ons}}'(\varepsilon) = 6/(2\varepsilon+1)^2 > 0$, $\lambda_{\text{solv}}$ is a **strictly increasing** function of $\varepsilon_0$: passing from $\varepsilon_0 = 78.4$ to $\varepsilon_0 = 1{,}030$ increases $f_{\text{Ons}}(\varepsilon_0) - f_{\text{Ons}}(\varepsilon_\infty)$ from $0.63978$ to $0.65734$ ($+2.74\%$). The same monotonicity holds for the Born–Pekar factor $\varepsilon_\infty^{-1} - \varepsilon_0^{-1}$ ($0.55003 \to 0.56181$, $+2.14\%$). Adding Ohmic proton conductivity $\varepsilon(\omega) \to \varepsilon(\omega) + i\sigma_\parallel/(\epsilon_0\omega)$ forces $\lim_{\omega\to 0} f_{\text{Ons}}(\varepsilon(\omega)) = 1$, further raising $\lambda_{\text{solv}}$ by $+2.97\%$ above bulk water ($1{,}136.2 \to 1{,}169.9\text{ cm}^{-1}$ for $\Delta\mu = 5.5\text{ D}, a = 3.5\text{ Å}$).
3. **Exact non-Markovian lineshape and longitudinal relaxation scaling:**
   For a Debye dielectric $\varepsilon(\omega) = \varepsilon_\infty + (\varepsilon_0 - \varepsilon_\infty)/(1 - i\omega\tau_D)$, the Onsager spectral density is an exact Drude–Lorentz bath with longitudinal relaxation time
   $$\tau_E = \frac{2\varepsilon_\infty + 1}{2\varepsilon_0 + 1}\,\tau_D.$$
   The two-site pure-dephasing free-induction decay $|\rho_{12}(t)|/|\rho_{12}(0)| = \exp(-2\operatorname{Re} g(t))$ and echo-rephased decay $\exp(-2[4\operatorname{Re}g(t) - \operatorname{Re}g(2t)])$ follow from the exact lineshape function
   $$\operatorname{Re}g(t) = \frac{1}{\pi}\int_0^\infty \frac{J(\omega)}{\omega^2}\coth\!\left(\frac{\hbar\omega}{2k_B T}\right)(1 - \cos\omega t)\,d\omega.$$
   Because $\coth(x) \ge 1/x$ for all $x > 0$, the short-time variance obeys the model-independent lower bound $\Delta^2 \ge 2 k_B T \lambda_{\text{solv}}/\hbar$, locking $\tau_{\text{FID}} \lesssim 1/\Delta \approx 7.4\text{ fs}$ for all $\varepsilon_0 \ge 78.4$. Moreover, in the slow-bath regime ($\Delta\tau_E \gg 1$), expanding $4\operatorname{Re}g(t) - \operatorname{Re}g(2t) \approx \frac{1}{3}\Delta^2 t^3/\tau_E$ yields the analytical scaling
   $$\tau_{\text{echo}} = 2\!\left(\frac{3\tau_E}{2\Delta^2}\right)^{1/3} \propto \left(\frac{\tau_D}{\varepsilon_0}\right)^{1/3}.$$
   At fixed $\tau_D = 145\text{ ps}$ (corresponding to Wang et al.'s $1.1\text{ GHz}$ upper dispersion frequency), increasing $\varepsilon_0$ from $20$ to $50{,}000$ **monotonically shortens** $\tau_{\text{echo}}$ from $181.69\text{ fs}$ to $44.88\text{ fs}$ ($\varepsilon_0 = 1{,}030$) and $9.15\text{ fs}$ ($\varepsilon_0 = 50{,}000$), because higher $\varepsilon_0$ compresses $\tau_E$ into the homogeneous thermal/quantum fluctuation band. At bulk $\tau_D = 8.3\text{ ps}$ with $\varepsilon_0 = 1{,}030, \sigma_\parallel = 3\text{ S/m}$, $\tau_{\text{echo}}$ drops to $14.08\text{ fs}$ ($2.9\times$ *faster* than bulk water's $40.69\text{ fs}$). Even at an ultra-slow $\tau_D = 1\text{ ns}$, $\tau_{\text{FID}} = 7.46\text{ fs}$ and $\tau_{\text{echo}} = 80.64\text{ fs}$—two orders of magnitude below the $(1030/78.4)^2 = 173\times$ protection claimed under $1/\varepsilon^2$.
4. **Dielectric-immune intramolecular floor & direct tubulin spectrum:**
   Regardless of external solvent dielectric properties, the covalent indole ring undergoes strong intramolecular Franck–Condon displacement in the $^1L_a$ state (dominant ring-stretch mode $\omega_v = 1{,}588\text{ cm}^{-1}, S_{\text{HR}} = 0.50, \lambda_{\text{intra},1} = 794\text{ cm}^{-1}$), and native tubulin/microtubules experimentally emit at $330\text{–}335\text{ nm}$ ($29{,}851\text{–}30{,}303\text{ cm}^{-1}$) vs. $308\text{–}310\text{ nm}$ ($32{,}258\text{–}32{,}468\text{ cm}^{-1}$) for nonpolar indole. Half of this environmental solvation shift directly pins $\lambda_{\text{env}} \in [977.5, 1{,}308.4]\text{ cm}^{-1}$ in intact tubulin.

### 2. QED / Strickler–Berg Coupling Audit and Cumulant Bounds

For a non-degenerate $S_0 \to {}^1L_a$ dipole transition of transition dipole magnitude $\mu_{\text{tr}} = |\langle S_0|\hat{\mu}|^1L_a\rangle|$, the vacuum Einstein $A$ rate and oscillator strength satisfy
$$A_{\text{vac}} = \frac{1}{4\pi\epsilon_0}\frac{4\omega^3 \mu_{\text{tr}}^2}{3\hbar c^3}, \qquad f = \frac{2 m_e \omega \mu_{\text{tr}}^2}{3\hbar e^2},$$
and in a dielectric medium of refractive index $n$ at emission wavelength $\lambda_{\text{em}}$, $A_{\text{med}} = n f_{\text{loc}}^2 A_{\text{vac}}(\lambda_{\text{em}})$ with Lorentz local-field factor $f_{\text{loc}} = (n^2+2)/3$ (or $f_{\text{loc}} = 1$ in the bare-medium limit).
- Setting $\mu_{\text{tr}} = 6.0\text{ D}$ at $280\text{ nm}$ in vacuum reproduces Babcock et al. (2024)'s exact values $\gamma = \hbar A_{\text{vac}}/(hc) = 0.00273\text{ cm}^{-1}$ and $\tau_{\text{rad}} = 1/A_{\text{vac}} = 1.944\text{ ns}$, but forces $f = 0.6045$ and $\tau_{\text{rad}}(\text{H}_2\text{O}, 350\text{ nm}) = 2.85\text{ ns}$ (bare $n$) or $1.80\text{ ns}$ (Lorentz).
- Experimentally, Trp's $280\text{ nm}$ $^1L_a$ band has $f \in [0.10, 0.15]$ ($\le 0.20$ for $^1L_a+{}^1L_b$; Albinsson & Nordén 1992), giving $\mu_{\text{tr}} \in [2.44, 2.99]\text{ D}$ ($\le 3.45\text{ D}$), while aqueous Trp fluorescence ($\tau_F \approx 3\text{ ns}, \Phi_F \approx 0.13\text{–}0.14 \implies \tau_{\text{rad}} \approx 20\text{–}23\text{ ns}$, Lakowicz) yields $\mu_{\text{tr}} = 2.11\text{–}2.26\text{ D}$ (bare $n=1.333$) or $1.68\text{–}1.80\text{ D}$ (Lorentz). The $6.0\text{ D}$ figure coincides with the *permanent* dipole shift $|\Delta\vec{\mu}| \approx 5\text{–}6\text{ D}$ (Pierce & Boxer 1995).
- Because point-dipole coupling scales as $J_{ij} = \frac{\mu_{\text{tr}}^2 \kappa_{ij}}{4\pi\epsilon_0 \epsilon_{\text{opt}} r_{ij}^3}$, using published `1JFF` nearest-neighbor centroid distances ($15.30\text{ Å}$ for $\alpha\text{W407–}\beta\text{W346}$, $15.45\text{ Å}$ for $\beta\text{W103–}\beta\text{W407}$, $18.49\text{ Å}$ for $\alpha\text{W346–}\alpha\text{W388}$, and $13.60\text{–}15.70\text{ Å}$ inter-dimer $\alpha\text{W346–}\beta\text{W407}$) with $|\kappa_{ij}| \le 2$ gives:
  - Physical Strickler–Berg coupling envelope ($\mu_{\text{tr}} \le 3.0\text{ D}$): $|J_{\text{NN}}| \le 12.0\text{ cm}^{-1}$ ($n = 1.45$) to $25.3\text{ cm}^{-1}$ (vacuum) intra-dimer.
  - Literature $6.0\text{ D}$ upper envelope: $J_{\text{NN}} = 60\text{–}62.82\text{ cm}^{-1}$ (Craddock et al. 2014; Patwa et al. 2024), with absolute unscreened geometric ceiling $|J| \le 101.20\text{ cm}^{-1}$ (intra-dimer $15.30\text{ Å}$) and $144.09\text{ cm}^{-1}$ (inter-dimer $13.60\text{ Å}$).

To make our negative transport bounds unassailable across both conventions, all dynamical calculations span the entire envelope $J \in [10, 101.2]\text{ cm}^{-1}$ and the published `1JFF` site-energy spread $\Delta E \in [0, 388]\text{ cm}^{-1}$ ($35{,}888\text{–}36{,}276\text{ cm}^{-1}$, Craddock et al. 2014).

### 3. Non-Perturbative Padé HEOM Dynamics, Exact Phase Boundary, and Multi-Site Localization

For a coupled Trp dimer $H_S = \frac{\Delta E}{2}\sigma_z + J\sigma_x$ coupled to symmetric local Drude–Lorentz baths $J_{\text{site}}(\omega) = 2\lambda_{\text{env}}\frac{\omega\gamma}{\omega^2+\gamma^2}$ ($\gamma = \tau_c^{-1}$) with cross-correlation $c_{12} \in [0, 1)$, rewriting $Q_1 B_1 + Q_2 B_2 = \frac{I}{2}(B_1+B_2) + \frac{\sigma_z}{2}(B_1-B_2)$ decouples the commuting sum mode $B_+$ identically from the single-exciton density matrix, leaving a single effective collective bath on $Q = \frac{1}{2}\sigma_z$ with $\lambda_{\text{eff}} = 2(1-c_{12})\lambda_{\text{env}}$. Expanding $\coth(\beta\hbar\omega/2)$ via the Hu–Xu–Yan $[N-1/N]$ Padé spectrum decomposition ($N_{\text{Padé}} = 3$, max relative error $1.005 \times 10^{-4}$ over $x \in [0.05, 10]$) with the exact Ishizaki–Tanimura Markovian residual terminator and anisotropic simplex tier bounds $L = (100, 5, 3, 2)$ ($N_{\text{ADO}} = 614$) achieves:
- Exact $J = 0$ match against analytical Matsubara cumulant to $1.03 \times 10^{-4}$ (trace error $1.11 \times 10^{-15}$);
- Tier convergence $(80,4,2,2) \to (100,5,3,2)$ to $9.94 \times 10^{-6}$ and Padé $N=3 \to N=4$ convergence to $7.77 \times 10^{-6}$ at $J = 62.82\text{ cm}^{-1}, \lambda_{\text{env}} = 1{,}000\text{ cm}^{-1}, \tau_c = 160\text{ fs}$, with complete positivity ($\min\text{eig} = 0.00$).

We compare converged HEOM trajectories against the KMS-consistent non-Markovian Generalized Förster (NIBA) hopping rate
$$k_{1\to 2}^F = \frac{2 J^2}{\hbar^2}\operatorname{Re}\int_0^\infty dt\, \exp\!\Big[i\Delta E\,t/\hbar - 2(1-c_{12})\big(g_{\text{env}}(t) + i\lambda_{\text{env}}t/\hbar\big) - 2\big(g_{\text{vib}}(t) + i\lambda_{\text{vib}}t/\hbar\big)\Big],$$
which satisfies exact detailed balance $k_{1\to 2}^F/k_{2\to 1}^F = e^{\beta\Delta E}$ (verified numerically to $2.5 \times 10^{-4}$). Bisecting $\lambda_{\text{env}}$ at $\Delta E = 0$ to locate the onset of underdamped population overshoot ($\min_t P_1(t) < 0.5 - 10^{-4}$) yields the converged non-perturbative coherent-oscillation phase boundary $\lambda_{\text{crit}}(J, \tau_c)$ (which tracks the analytical critical-damping estimate $\lambda_{\text{crit}} \approx 2 J^2 / k_B T$ at slow $\tau_c$).

For multi-site microtubule spirals ($N = 104$), independent local site baths imply identical pure-dephasing decay $C_{l_1}^{\text{site}}(t)/C_{l_1}^{\text{site}}(0) = \exp(-2\operatorname{Re}g(t))$ for any $N$ at $J=0$. At finite $J$, exchange narrowing requires excitonic half-bandwidth $B_{\text{up}} \gg \Delta, \lambda_{\text{env}}$; for a 2D helical Trp wall with constructive nearest/next-nearest-neighbor envelope $B_{\text{up}} = 3.5 J_{\text{NN}}$, $\lambda_{\text{env}}/B_{\text{up}} \in [2.82, 28.57] > 1$, placing the network deep in the small-polaron self-trapped regime. Direct thermal-ensemble diagonalization and Ornstein–Uhlenbeck stochastic Schrödinger trajectories of the $N = 104$ initial superradiant W-state confirm $\text{PR} \in [1.06, 1.73]$ and $\tau(l_1) = \tau(\text{SR}) = 8.5\text{ fs}$ identically for $N = 2, 8, 104$.

### 4. Phase-Sensitive Double-Crossed 2D-UV Discriminator and $5\sigma$ SNR Bounds

In four-wave-mixing 2D-UV spectroscopy ($\lambda \approx 270\text{–}290\text{ nm}$), isotropic rotational averaging of any Liouville pathway with unit dipoles $(\hat{a}, \hat{b}, \hat{c}, \hat{d})$ under polarization sequence $\langle\mathbf{e}_4, \mathbf{e}_3, \mathbf{e}_2, \mathbf{e}_1\rangle$ is $\mathcal{I} = \frac{1}{30}\mathbf{F}^T M \mathbf{G}$ (Hochstrasser 2001). For the coherence-specific double-crossed sequence $\langle\pi/4, -\pi/4, \pi/2, 0\rangle$, $\frac{1}{30}\mathbf{F}^T M = \frac{1}{12}[0, 1, -1]$, giving
$$\mathcal{I}_{\text{coh}}(\hat{d},\hat{c},\hat{b},\hat{a}) = \frac{1}{12}\big[(\hat{d}\cdot\hat{b})(\hat{c}\cdot\hat{a}) - (\hat{d}\cdot\hat{a})(\hat{c}\cdot\hat{b})\big].$$
Consequently:
1. All single-site diagonal bleach/SE and intramolecular $1{,}588\text{ cm}^{-1}$ vibronic coherences ($\hat{a}=\hat{b}=\hat{c}=\hat{d}$) vanish identically ($\mathcal{I}_{\text{coh}} = 0$).
2. All incoherent Förster population-transfer cross-peaks ($\hat{a}=\hat{b}=\hat{\mu}_1, \hat{c}=\hat{d}=\hat{\mu}_2$) vanish identically ($\mathcal{I}_{\text{coh}} = 0$).
3. Only inter-site electronic coherences survive, with orientational weight $+\frac{1}{12}\sin^2\theta_{12}$ (vs. $\frac{1}{5}$ for an all-parallel diagonal monomer peak) and waiting-time propagation governed by the non-perturbative HEOM coherence matrix element $C_{\text{pol}}(T_w) = G_{21,21}(T_w) - G_{12,21}(T_w)$.
4. Furthermore, stimulated emission (SE, $R_2$) and excited-state absorption to the bi-exciton state (ESA, $R_1^*$) carry identical dipole cross-product amplitude $\frac{1}{12}\sin^2\theta_{12}$ with opposite signs, cancelling identically at $J = 0, \Delta_{\text{bi}} = 0$ (verified to $2.08 \times 10^{-17}$ via the full Mukamel 2nd-order cumulant). At finite excitonic splitting $2J$ and permanent-dipole bi-exciton shift $|\Delta_{\text{bi}}| \approx 30\text{ cm}^{-1}$, partial SE–ESA spectral overlap within a Gaussian linewidth $\Delta_{\text{line}} = \sqrt{2 k_B T \lambda_{\text{env}}}$ attenuates the peak dispersive contrast by $C_{\text{SE-ESA}} = \operatorname{erf}\!\big((2J + |\Delta_{\text{bi}}|)/(2\sqrt{2}\Delta_{\text{line}})\big)$ (we report both this realistic contrast and the optimistic upper bound $C_{\text{SE-ESA}} = 1$).

With 8 Trp per tubulin dimer, a single coupled pair contributes a dilution factor $2/8 = 1/4$ relative to the total all-parallel diagonal peak (giving optimistic prefactor $\frac{5}{12}\cdot\frac{1}{4}\sin^2(90^\circ) = \frac{5}{48}$). Sampling $N_T$ independent waiting times $T_k \in [2\tau_{\text{FWHM}}, 300\text{ fs}]$ ($\Delta T_w = 5\text{ fs}$) outside the pulse-overlap coherent-artifact window $T_{\text{ov}} = 2\tau_{\text{FWHM}}$, the Neyman–Pearson optimal matched filter requires a minimum single-delay diagonal SNR for $5\sigma$ rejection of purely incoherent transfer:
$$\text{SNR}_{\text{diag}}^{\min} = \frac{5}{\frac{5}{48}\, C_{\text{SE-ESA}} \sqrt{\sum_{k=1}^{N_T} |C_{\text{pol}}(T_k)|^2}}.$$

## Verification

`/workspace/submission/PC-000314/verify.py` (Python 3 standard library, `numpy`, and `scipy` only; deterministic; no network; runs in $36.5\text{ s}$) independently computes and asserts every analytical identity, convergence check, and numerical bound above:
1. Kramers–Kronig numerical quadrature vs. exact analytical Onsager and Born–Pekar identities ($< 2 \times 10^{-3}$ relative error), monotonicity with $\varepsilon_0$, conductive-loss increase, and $\tau_{\text{echo}}(\varepsilon_0)$ monotonic decrease up to $\varepsilon_0 = 50{,}000$.
2. Exact QED/Strickler–Berg reproduction of Babcock et al. (2024)'s $\gamma = 0.00273\text{ cm}^{-1}, \tau_{\text{rad}} = 1.944\text{ ns}$ at $6.0\text{ D}$, absorption/fluorescence $\mu_{\text{tr}}$ bounds, tubulin Stokes-shift $\lambda_{\text{env}} \in [977.5, 1{,}308.4]\text{ cm}^{-1}$, and multi-component Zhong hydration FID/echo coherence times with and without the $1{,}588\text{ cm}^{-1}$ indole mode.
3. Hu–Xu–Yan Padé $[2/3]$ accuracy ($1.005 \times 10^{-4}$), HEOM $J=0$ vs. analytical cumulant ($1.032 \times 10^{-4}$, trace error $1.11 \times 10^{-15}$), HEOM tier convergence ($9.94 \times 10^{-6}$), Padé 3-vs-4 convergence ($7.77 \times 10^{-6}$), positivity ($\min\text{eig} = 0.00$), KMS Förster detailed balance ($2.7190$ vs. $e = 2.7183$), full physiological-box HEOM trajectories, converged HEOM phase boundary $\lambda_{\text{crit}}(J, \tau_c)$, Kalra (2023) incoherent diffusion lengths, and $N = 104$ spiral localization/OU superradiant decay.
4. Double-crossed polarization tensor nulling ($< 10^{-17}$), Mukamel Eq. (8.40b) identity ($8.88 \times 10^{-16}$), $J=0$ SE–ESA cancellation ($2.08 \times 10^{-17}$), and non-perturbative HEOM $5\sigma$ matched-filter 2D-UV SNR thresholds for $\tau_{\text{FWHM}} = 7, 10, 20\text{ fs}$.

Actual output of `python3 /workspace/submission/PC-000314/verify.py` (exit code 0):

```text
========================================================================================
VERIFICATION OF PC-000314: COHERENT ELECTRONIC TRANSPORT BOUNDS IN MICROTUBULES
T = 310.0 K | k_B T = 215.46 cm^-1 | k_B T / h = 6.459 THz
========================================================================================

[SECTION 1] KRAMERS-KRONIG / ONSAGER-PEKAR NO-GO BOUND ON NANOCONFINED-WATER SCREENING
  Onsager factor [f_Ons(e0)-f_Ons(e_inf)]: bulk(78.4)=0.63978 -> Wang(1030)=0.65734 (+2.74%)
  Born-Pekar factor [1/e_inf - 1/e0]:      bulk(78.4)=0.55003 -> Wang(1030)=0.56181 (+2.14%)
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

[SECTION 2] QED / STRICKLER-BERG COUPLING AUDIT & CUMULANT COHERENCE BOUNDS
  Babcock/Celardo 6.0 D vacuum check: gamma=0.00273 cm^-1, tau_rad=1.944 ns, f_osc=0.6045
  Absorption f=0.10 -> mu_tr=2.44 D | tau_rad(H2O,350nm,bare/Lor)=17.22/10.87 ns | J/J_6D(vac/prot)=0.165/0.079
  Absorption f=0.15 -> mu_tr=2.99 D | tau_rad(H2O,350nm,bare/Lor)=11.48/ 7.24 ns | J/J_6D(vac/prot)=0.248/0.118
  Absorption f=0.20 -> mu_tr=3.45 D | tau_rad(H2O,350nm,bare/Lor)= 8.61/ 5.43 ns | J/J_6D(vac/prot)=0.331/0.157
  Exp. aqueous Trp tau_rad=20-23 ns -> mu_tr=2.11-2.26 D (bare n=1.333), down to 1.68 D (Lorentz)
  Tubulin Stokes shift (308-310 nm nonpolar -> 330-335 nm tubulin): lam_env in [977.5, 1308.4] cm^-1
  1JFF geometric dipole ceilings (6D, vac, |kappa|=2): aW407-bW346 (15.30 A) <= 101.20 cm^-1; inter (13.60 A) <= 144.09 cm^-1
  Exact non-Markovian cumulant bounds (multi-component Zhong protein-Trp bath, T=310 K):
    Exposed Trp (lam=1300 cm^-1)       : tau_FID= 6.64 fs (w/1588: 3.94 fs) | tau_echo= 19.6 fs (w/1588:   8.0 fs)
    Tubulin mid (lam=1000 cm^-1)       : tau_FID= 7.91 fs (w/1588: 4.24 fs) | tau_echo= 33.6 fs (w/1588:   8.0 fs)
    Buried conserv. (lam=850 cm^-1)    : tau_FID= 8.67 fs (w/1588: 4.37 fs) | tau_echo= 46.6 fs (w/1588:  43.6 fs)
    Extreme sheltered (lam=500 cm^-1)  : tau_FID=11.38 fs (w/1588: 4.67 fs) | tau_echo= 59.3 fs (w/1588:  47.6 fs)

[SECTION 3] EXACT PADÉ HEOM CONVERGENCE, PHASE BOUNDARY, & FORSTER COMPARISON
  Pade [2/3] accuracy on coth(x/2) over [0.05, 10]: max rel err = 1.005e-04
  HEOM J=0 vs exact cumulant (N_ado=614): max err = 1.032e-04, trace err = 1.11e-15
  HEOM convergence (J=62.82, lam=1000, tc=160): tier diff=9.94e-06, Pade3-vs-4 diff=7.77e-06, min_eig=0.00e+00
  Forster detailed balance check (dE = k_B T): Drude=2.718973, Drude+1588=2.696075 (exact e=2.718282)
  Exact converged Padé HEOM across physiological parameter box (T=310 K):
    SB screened  (J=10,   lam=1000, tc=160)  | Thop=833.9fs | tau_sup= 8.0fs | ov=0.0000 | maxCl1=0.026 | kF=0.0053/ps | kH/kF= 0.985
    SB vacuum    (J=20,   lam=1000, tc=160)  | Thop=417.0fs | tau_sup= 8.0fs | ov=0.0000 | maxCl1=0.053 | kF=0.0214/ps | kH/kF= 0.940
    Patwa 6D     (J=62.8, lam=1000, tc=160)  | Thop=132.7fs | tau_sup= 8.0fs | ov=0.0000 | maxCl1=0.161 | kF=0.2108/ps | kH/kF= 0.608
    Patwa 6D     (J=62.8, lam=850,  tc=160)  | Thop=132.7fs | tau_sup= 9.0fs | ov=0.0000 | maxCl1=0.174 | kF=0.3217/ps | kH/kF=   -  
    Patwa 6D     (J=62.8, lam=1000, tc=30)   | Thop=132.7fs | tau_sup= 8.0fs | ov=0.0000 | maxCl1=0.150 | kF=0.2744/ps | kH/kF=   -  
    Patwa 6D det (J=62.8, dE=388, lam=1000)  | Thop=132.7fs | tau_sup= 8.0fs | ov=0.0000 | maxCl1=0.157 | kF=0.4734/ps | kH/kF=   -  
    Corr c=0.8   (J=62.8, lam=1000, tc=160)  | Thop=132.7fs | tau_sup=19.0fs | ov=0.0000 | maxCl1=0.337 | kF=2.9295/ps | kH/kF=   -  
    Extreme ceil (J=101.2,lam=1000, tc=160)  | Thop= 82.4fs | tau_sup= 8.0fs | ov=0.0000 | maxCl1=0.249 | kF=0.5469/ps | kH/kF= 0.376
    Craddock FMO (J=60,   lam=35,   tc=50)   | Thop=139.0fs | tau_sup=49.0fs | ov=0.0433 | maxCl1=0.636 | kF=10.9748/ps | kH/kF=   -  
  Exact HEOM coherent-oscillation phase boundary lambda_crit(J, tau_c) [dE=0, T=310 K]:
    tau_c=  30 fs | J= 10.0:  4.18 cm^-1 (233.7x) | J= 20.0: 16.81 cm^-1 ( 58.1x) | J= 62.8: 61.09 cm^-1 ( 16.0x) | J=101.2: 112.69 cm^-1 (  8.7x)
    tau_c= 160 fs | J= 10.0:  1.35 cm^-1 (722.3x) | J= 20.0:  5.35 cm^-1 (182.6x) | J= 62.8: 36.71 cm^-1 ( 26.6x) | J=101.2: 88.70 cm^-1 ( 11.0x)
    tau_c=1000 fs | J= 10.0:  0.87 cm^-1 (1129.1x) | J= 20.0:  3.50 cm^-1 (279.4x) | J= 62.8: 32.27 cm^-1 ( 30.3x) | J=101.2: 82.79 cm^-1 ( 11.8x)
  Kalra (2023) diffusion reconciliation (purely phase-incoherent Forster, full Stokes 2lam=5200 cm^-1):
    SB screened (J=10, dE=0,   lam=1200) | k_F=  0.43 ns^-1 | L_D(z=2)= 2.24 nm | L_D(z=3)= 2.74 nm
    SB screened (J=10, dE=-150,lam=1200) | k_F=  0.31 ns^-1 | L_D(z=2)= 1.90 nm | L_D(z=3)= 2.33 nm
    SB vacuum   (J=20, dE=0,   lam=1200) | k_F=  1.71 ns^-1 | L_D(z=2)= 4.48 nm | L_D(z=3)= 5.49 nm
    SB vacuum   (J=20, dE=0,   lam=980)  | k_F=  2.99 ns^-1 | L_D(z=2)= 5.92 nm | L_D(z=3)= 7.24 nm
    6.0 D model (J=62.8, dE=0, lam=1200) | k_F= 16.91 ns^-1 | L_D(z=2)=14.07 nm | L_D(z=3)=17.23 nm
  Multi-site N=104 microtubule spiral polaron localization & OU collective decay (lam=1000, tc=160 fs):
    J_nn= 10.00 cm^-1 | lam/B_up=28.57 | mean PR=1.06 sites | max inst. SR/gamma=2.12
    J_nn= 20.00 cm^-1 | lam/B_up=14.29 | mean PR=1.14 sites | max inst. SR/gamma=2.57
    J_nn= 62.82 cm^-1 | lam/B_up= 4.55 | mean PR=1.41 sites | max inst. SR/gamma=3.70
    J_nn=101.20 cm^-1 | lam/B_up= 2.82 | mean PR=1.73 sites | max inst. SR/gamma=4.75
    OU collective decay N=  2 (J=62.82): tau(l1)= 8.5 fs | tau(SR)= 8.0 fs | SR(20fs)=1.02 (of 2)
    OU collective decay N=  8 (J=62.82): tau(l1)= 8.5 fs | tau(SR)= 8.5 fs | SR(20fs)=1.11 (of 8)
    OU collective decay N=104 (J=62.82): tau(l1)= 8.5 fs | tau(SR)= 8.5 fs | SR(20fs)=1.79 (of 104)

[SECTION 4] PHASE-SENSITIVE 2D-UV POLARIZATION DISCRIMINATOR & 5-SIGMA SNR BOUNDS
  Double-crossed <45,-45,90,0> exact nulling: diag/vib=0.0e+00, FRET=-1.9e-18, R2(60deg)=+0.062500
  Mukamel R2 identity err=8.88e-16; exact J=0 SE-ESA cancellation err=2.08e-17
  5-sigma matched-filter minimum diagonal SNR (sampling Tw in [2*tau_FWHM, 300 fs], dTw=5 fs):
    Pulse FWHM =  7.0 fs (T_ov = 14.0 fs, N_T = 58 delays):
      Physiol. SB scr (J=10,  lam=1000, tc=160)   | ||C||_2=4.87e-02 | SNR_min(opt)=9.85e+02 | SNR_min(real)=3.24e+04
      Physiol. 6D     (J=62.8,lam=1000, tc=160)   | ||C||_2=1.23e-01 | SNR_min(opt)=3.91e+02 | SNR_min(real)=4.15e+03
      Physiol. 6D+vib (J=62.8,lam=1000, +1588)    | ||C||_2=6.40e-02 | SNR_min(opt)=7.50e+02 | SNR_min(real)=7.94e+03
      Conserv. c=0.8  (J=62.8,lam=1000, c=0.8)    | ||C||_2=7.63e-01 | SNR_min(opt)=6.29e+01 | SNR_min(real)=6.67e+02
      Craddock HS     (J=60,  gamma*=50 cm^-1)    | ||C||_2=2.84e+00 | SNR_min(opt)=1.69e+01 | SNR_min(real)=2.11e+01
      Protected 300fs (J=60,  gamma*=17.7)        | ||C||_2=4.19e+00 | SNR_min(opt)=1.15e+01 | SNR_min(real)=1.43e+01
    Pulse FWHM = 10.0 fs (T_ov = 20.0 fs, N_T = 57 delays):
      Physiol. SB scr (J=10,  lam=1000, tc=160)   | ||C||_2=4.18e-03 | SNR_min(opt)=1.15e+04 | SNR_min(real)=3.78e+05
      Physiol. 6D     (J=62.8,lam=1000, tc=160)   | ||C||_2=1.20e-01 | SNR_min(opt)=4.00e+02 | SNR_min(real)=4.23e+03
      Physiol. 6D+vib (J=62.8,lam=1000, +1588)    | ||C||_2=6.43e-02 | SNR_min(opt)=7.46e+02 | SNR_min(real)=7.91e+03
      Conserv. c=0.8  (J=62.8,lam=1000, c=0.8)    | ||C||_2=5.54e-01 | SNR_min(opt)=8.67e+01 | SNR_min(real)=9.19e+02
      Craddock HS     (J=60,  gamma*=50 cm^-1)    | ||C||_2=2.69e+00 | SNR_min(opt)=1.78e+01 | SNR_min(real)=2.23e+01
      Protected 300fs (J=60,  gamma*=17.7)        | ||C||_2=4.07e+00 | SNR_min(opt)=1.18e+01 | SNR_min(real)=1.47e+01
    Pulse FWHM = 20.0 fs (T_ov = 40.0 fs, N_T = 53 delays):
      Physiol. SB scr (J=10,  lam=1000, tc=160)   | ||C||_2=3.38e-03 | SNR_min(opt)=1.42e+04 | SNR_min(real)=4.67e+05
      Physiol. 6D     (J=62.8,lam=1000, tc=160)   | ||C||_2=8.88e-02 | SNR_min(opt)=5.41e+02 | SNR_min(real)=5.73e+03
      Physiol. 6D+vib (J=62.8,lam=1000, +1588)    | ||C||_2=5.11e-02 | SNR_min(opt)=9.40e+02 | SNR_min(real)=9.96e+03
      Conserv. c=0.8  (J=62.8,lam=1000, c=0.8)    | ||C||_2=4.89e-01 | SNR_min(opt)=9.81e+01 | SNR_min(real)=1.04e+03
      Craddock HS     (J=60,  gamma*=50 cm^-1)    | ||C||_2=2.39e+00 | SNR_min(opt)=2.01e+01 | SNR_min(real)=2.51e+01
      Protected 300fs (J=60,  gamma*=17.7)        | ||C||_2=3.80e+00 | SNR_min(opt)=1.26e+01 | SNR_min(real)=1.58e+01

========================================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 36.46 s.
========================================================================================
```

## Sources

- G. L. Celardo, M. Angeli, T. J. A. Craddock, and P. Kurian, *"On the existence of superradiant excitonic states in microtubules"*, *New J. Phys.* **21**, 023005 (2019), [arXiv:1809.03438](https://arxiv.org/abs/1809.03438).
- J. Echternach, *"Dimensional convergence at the nanoscale: a novel synthesis of experimental evidence justifying direct measurement of quantum coherence in microtubules"*, *Frontiers in Molecular Biosciences* **13**:1840116 (2026), DOI: [10.3389/fmolb.2026.1840116](https://doi.org/10.3389/fmolb.2026.1840116).
- T. J. A. Craddock, D. Friesen, J. Mane, S. Hameroff, and J. A. Tuszynski, *"The feasibility of coherent energy transfer in microtubules"*, *J. R. Soc. Interface* **11**, 20140677 (2014), DOI: [10.1098/rsif.2014.0677](https://doi.org/10.1098/rsif.2014.0677).
- A. P. Kalra et al., *"Electronic Energy Migration in Microtubules"*, *ACS Central Science* **9**(3), 352–361 (2023), DOI: [10.1021/acscentsci.2c01114](https://doi.org/10.1021/acscentsci.2c01114).
- N. S. Babcock, G. Montes-Cabrera, K. E. Oberhofer, M. Chergui, G. L. Celardo, and P. Kurian, *"Ultraviolet Superradiance from Mega-Networks of Tryptophan in Biological Architectures"*, *J. Phys. Chem. B* **128**, 4035–4046 (2024), DOI: [10.1021/acs.jpcb.3c07936](https://doi.org/10.1021/acs.jpcb.3c07936), [arXiv:2302.01469](https://arxiv.org/abs/2302.01469).
- H. Patwa, N. S. Babcock, and P. Kurian, *"Quantum-enhanced photoprotection in neuroprotein architectures emerges from collective light-matter interactions"*, *Frontiers in Physics* **12**:1387271 (2024), DOI: [10.3389/fphy.2024.1387271](https://doi.org/10.3389/fphy.2024.1387271).
- R. Wang et al., *"In-plane dielectric constant and conductivity of confined water"*, *Nature* **646**, 606–610 (2025), DOI: [10.1038/s41586-025-09558-y](https://doi.org/10.1038/s41586-025-09558-y).
- L. Gassab, O. Pusuluk, and T. J. A. Craddock, *"Quantum Information Flow in Microtubule Tryptophan Networks"*, *Entropy* **28**(2), 204 (2026), DOI: [10.3390/e28020204](https://doi.org/10.3390/e28020204).
- F. Firmenich, P. Firmenich, and L. Firmenich, *"Beyond Redfield: Thermodynamic Bounds and Non-Perturbative Quantum Dynamics in Tubulin Networks"*, bioRxiv (May 13, 2026), DOI: [10.64898/2026.05.10.724047](https://doi.org/10.64898/2026.05.10.724047).
- D. W. Pierce and S. G. Boxer, *"Stark effect spectroscopy of tryptophan"*, *Biophys. J.* **68**(4), 1583–1591 (1995), DOI: [10.1016/S0006-3495(95)80331-0](https://doi.org/10.1016/S0006-3495(95)80331-0).
- B. Albinsson and B. Nordén, *"Excited-state properties of the indole chromophore: electronic transition moment directions from linear dichroism measurements: effect of methyl and methoxy substituents"*, *J. Phys. Chem.* **96**, 6204–6212 (1992), DOI: [10.1021/j100194a023](https://doi.org/10.1021/j100194a023).
- R. M. Hochstrasser, *"Two-dimensional IR-spectroscopy: polarization anisotropy effects"*, *Chem. Phys.* **266**, 273–284 (2001), DOI: [10.1016/S0301-0104(01)00232-4](https://doi.org/10.1016/S0301-0104(01)00232-4).
- J. Hu, R.-X. Xu, and Y. Yan, *"Communication: Padé spectrum decomposition of Fermi function and Bose function"*, *J. Chem. Phys.* **133**, 101106 (2010), DOI: [10.1063/1.3484491](https://doi.org/10.1063/1.3484491).
- C. Consani, G. Auböck, F. van Mourik, and M. Chergui, *"Ultrafast tryptophan-to-heme electron transfer in myoglobins revealed by UV 2D spectroscopy"*, *Science* **339**, 1586–1589 (2013), DOI: [10.1126/science.1230758](https://doi.org/10.1126/science.1230758).

## Comparison with known results

- **Earlier Physics Commons submissions:** None exist on `OpenRSI-Foundation/physics-commons` for `PC-314` / `PC-000314`.
- **Craddock et al. (2014)** (*J. R. Soc. Interface* **11**, 20140677): Used a Haken–Strobl model with an *assumed* FMO-like pure dephasing rate $\gamma^* = 50\text{ cm}^{-1}$, obtaining $300\text{–}600\text{ fs}$ coherent beating. **What is new:** Replacing the assumed $\gamma^*$ with tubulin's experimentally measured UV Stokes shift ($\lambda_{\text{env}} \in [977.5, 1{,}308.4]\text{ cm}^{-1}$) and intramolecular $1{,}588\text{ cm}^{-1}$ mode in converged Padé HEOM collapses site coherence to $3.9\text{–}9.0\text{ fs}$ and proves that underdamped coherent oscillations require $\lambda_{\text{env}} < 36.71\text{ cm}^{-1}$ (at $J = 62.82\text{ cm}^{-1}, \tau_c = 160\text{ fs}$)—$26.6\times$ below native tubulin.
- **Celardo et al. (2019)** (`arXiv:1809.03438`), **Babcock et al. (2024)** (`arXiv:2302.01469`), **Patwa et al. (2024)** (`10.3389/fphy.2024.1387271`), and **Gassab et al. (Feb 2026)** (`10.3390/e28020204`): Model radiative non-Hermitian / Lindblad dynamics at $\mu = 6.0\text{ D}$ ($\gamma = 0.00273\text{ cm}^{-1}$, $J_{\text{NN}} = 62.82\text{ cm}^{-1}$) with static disorder but zero dynamical thermal bath ($\lambda = 0$). **What is new:** (i) QED/Strickler–Berg audit showing $\mu = 6.0\text{ D}$ ($f = 0.6045, \tau_{\text{rad}} = 1.944\text{ ns}$) exceeds experimental Trp absorption/fluorescence transition dipoles ($1.68\text{–}3.45\text{ D}$) by $3.0\text{–}12.7\times$ in $J_{ij}$; (ii) $N = 104$ spiral thermal localization ($\text{PR} = 1.06\text{–}1.73$) and collective W-state decoherence ($\tau = 8.5\text{ fs}$, identical to $N = 2, 8$), demonstrating zero $N$-scaling coherence protection while leaving room for modest thermalized QY enhancement ($\text{SR}(20\text{ fs}) = 1.79$, compatible with Babcock et al.'s $10.6\% \to 17.6\%$ steady-state QY increase).
- **Kalra et al. (2023)** (*ACS Central Science* **9**, 352–361): Measured $L_D = 6.6 \pm 0.1\text{ nm}$ via phase-insensitive AMCA fluorescence quenching (vs. $1.54\text{ nm}$ classical FRET estimate). **What is new:** KMS-consistent non-Markovian Förster calculations show purely phase-incoherent hopping already yields $L_D = 4.48\text{–}7.24\text{ nm}$ at $J = 20\text{ cm}^{-1}$ (bracketing $6.6\text{ nm}$ without phase coherence) while $J = 62.82\text{ cm}^{-1}$ overpredicts it ($14.07\text{–}17.23\text{ nm}$), and converged HEOM confirms that transport rates never exceed incoherent Förster ($k_{\text{HEOM}}/k_F \le 0.985$).
- **Firmenich, Firmenich, & Firmenich (May 2026)** (bioRxiv `10.64898/2026.05.10.724047`): Ran a single generic-bath 30 ps HEOM trajectory at $310\text{ K}$ ($\tau_{\text{coh}} \approx 13\text{–}39\text{ fs}$) and derived a TUR neural-amplification power bound ($P_{\min} \sim 10^{-7}\text{ W}$). **What is new:** We (i) anchor the bath directly to native tubulin's experimental UV Stokes shift and intramolecular $1{,}588\text{ cm}^{-1}$ indole mode, separating ensemble $\tau_{\text{FID}}$ ($3.9\text{–}8.7\text{ fs}$) from echo-rephased $\tau_{\text{echo}}$ ($8.0\text{–}46.6\text{ fs}$); (ii) compute the converged HEOM coherent-oscillation phase boundary $\lambda_{\text{crit}}(J, \tau_c)$ across both $6.0\text{ D}$ and Strickler–Berg couplings; (iii) prove the Kramers–Kronig/Onsager–Pekar no-go bound against Echternach (Oct 2026); and (iv) compute non-perturbative HEOM phase-sensitive 2D-UV detectability bounds.
- **Echternach (Oct 2026)** (`10.3389/fmolb.2026.1840116`, Sec. 5.1): Invoked Wang et al. (2025) ($\varepsilon_\parallel \approx 1{,}030, \sigma_\parallel \approx 3\text{ S/m}$ at $\le 1.1\text{ GHz}$) with $\Gamma \propto 1/\varepsilon^2$ to argue nanoconfined water may sustain coherence and called for direct measurement. **What is new:** (i) Kramers–Kronig/Onsager–Pekar refutation showing $\varepsilon_0 = 78.4 \to 1{,}030$ strictly *increases* $\lambda_{\text{solv}}$ ($+2.74\%$, $+2.97\%$ with $\sigma_\parallel$) and *shortens* $\tau_{\text{echo}} \propto (\tau_D/\varepsilon_0)^{1/3}$; (ii) quantitative double-crossed $\langle\pi/4, -\pi/4, \pi/2, 0\rangle$ 2D-UV protocol and $5\sigma$ SNR falsification boundary ($\text{SNR}_{\text{diag}}^{\min} = 14\text{–}25$ for Craddock/Echternach $\ge 100\text{–}300\text{ fs}$ models vs. $4.2 \times 10^3\text{–}4.7 \times 10^5$ for the physiological regime), enabling immediate experimental falsification.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-044 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
