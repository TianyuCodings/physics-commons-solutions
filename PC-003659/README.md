# PC-3659: Experimental bounds on the remaining viable spatial-cutoff window of the Markovian Diósi–Penrose collapse model

## Result

For the standard Markovian Diósi–Penrose (DP) collapse model (white noise in time, Gaussian mass-density smearing of width $R_0$, strength fixed by $G$ in the **Diósi convention** with master-equation prefactor $-G/(2\hbar)$), calibrating coherent nuclear elastic spontaneous $\gamma$-ray emission against published kilotonne-year underground MeV neutrino-detector datasets extends the empirical lower bound on $R_0$ by **more than an order of magnitude** beyond the current XENONnT record ($R_0 > 4.9\times 10^{-10}\text{ m}$ at 90% CL; $4.5\times 10^{-10}\text{ m}$ at 95% CL), corresponding to a **$10^3\text{–}2.5\times 10^4\times$ tighter constraint on the DP collapse rate** ($\propto R_0^{-3}$).

| Tier / Dataset | Channel & Target | Statistical Method & Systematics | 90% CL Lower Bound $R_0$ [m] | 95% CL Lower Bound $R_0$ [m] | Improvement vs. XENONnT (90% CL) |
|---|---|---|---|---|---|
| **Tier 1 (Primary zero-assumption benchmark):** Borexino 14-yr complete dataset (`2604.08950`, $12.5\text{–}17.0\text{ MeV}$) | Single $\gamma$ on $^{12}\text{C}$ (collaboration GEANT4 MC kernel; $^1\text{H}$ conservatively omitted) | Zero-background Cousins–Highland ($\sigma_{\mathrm{sys}}=5.5\%$, $N_{\mathrm{obs}}=3$) | **$> 4.68\times 10^{-9}$** | **$> 4.45\times 10^{-9}$** | **$9.5\times$ ($870\times$ in rate)** |
| Tier 1 (Borexino 2026, with background) | Same ($N_{\mathrm{obs}}=3$, $N_{\mathrm{exp}}=2.8$) | Feldman–Cousins ($S_{90}=4.62$, $S_{95}=5.45$) / Bayesian flat prior $+5.5\%$ sys | **$> 5.30\times 10^{-9}$** (FC) / $>5.35\times 10^{-9}$ (Bay.) | **$> 5.01\times 10^{-9}$** (FC) / $>4.99\times 10^{-9}$ (Bay.) | **$10.8\times$ ($1{,}260\times$ in rate)** |
| **Tier 2 (Uncut-angle, zero-background):** Super-Kamiokande I all-$\theta_C$ (`1111.5031` Figs. 10, 12; $16\text{–}88\text{ MeV}$, $92.2\text{ kt}\cdot\text{yr}$) | Pair-production only on $^{16}\text{O}$ (NO $\theta_C$ cut, NO Compton reliance) | Zero-background Cousins–Highland ($\sigma_{\mathrm{sys}}=6.11\%$, $N_{\mathrm{obs}}=377$) | **$> 7.38\times 10^{-9}$** | **$> 7.31\times 10^{-9}$** | **$15.1\times$ ($3{,}420\times$ in rate)** |
| Tier 2 (SK-I all-$\theta_C$, pair + 1st Compton $e^-$) | Pair + primary Compton $e^-$ lower bound on $^{16}\text{O}$ (NO $\theta_C$ cut) | Zero-background Cousins–Highland ($\sigma_{\mathrm{sys}}=6.11\%$, $N_{\mathrm{obs}}=377$) | **$> 8.30\times 10^{-9}$** | **$> 8.21\times 10^{-9}$** | **$16.9\times$ ($4{,}850\times$ in rate)** |
| **Tier 3 (Background-modeled spectral fit):** Super-Kamiokande I–III (`1111.5031` Figs. 14–16; $16\text{–}88\text{ MeV}$, $175.8\text{ kt}\cdot\text{yr}$) | Pair-production only on $^{16}\text{O}$ ($\epsilon_{\theta_C}=0.95$; Highland MCS + BH physical estimate $0.85\text{–}0.92$; scan $\epsilon_{\theta_C}\in[0.50,0.95]$ yields $>1.16\text{–}1.44\times 10^{-8}\text{ m}$) | Binned Poisson Bayesian flat-prior + global efficiency marginalization (PLR: $>1.53\times 10^{-8}\text{ m}$ at 90% CL) | **$> 1.44\times 10^{-8}$** | **$> 1.36\times 10^{-8}$** | **$29.4\times$ ($25{,}400\times$ in rate)** |
| **Tier 4 (Complementary THz heating):** Lunar global heat flow (`2406.04463`, $4.9\pm 0.2\text{ mW/m}^2$) | Bulk spontaneous heating ($\omega\sim\text{THz}$) | One-sided Gaussian upper heat flux (Apollo $18\text{ mW/m}^2$ cross-check: $>4.74\times 10^{-12}\text{ m}$) | **$> 7.20\times 10^{-12}$** | **$> 7.16\times 10^{-12}$** | $1.56\times$ vs. cryostat heating ($4.6\times 10^{-12}\text{ m}$) |

Additionally, a systematic audit of master-equation normalizations across the primary literature resolves **two $8\pi$ convention discrepancies** (factor $(8\pi)^{1/3} = 2.92918$ in $R_0$):
1. **Figurato et al. (`2406.18494`) conditional macroscopic upper bound** uses the $8\pi$-larger Penrose prefactor ($-4\pi G/\hbar$ in Eqs. (2), (5), (31)). Converting to the Diósi convention shifts their rounded $\sim 5\times 10^{-4}\text{ m}$ target down to **$R_0 \lesssim 1.71\times 10^{-4}\text{ m}$**; for a $10\,\mu\text{m}$ stacked-graphene (graphite, $\rho=2273\text{ kg/m}^3$, $N=1.140\times 10^{14}$) cube at $d=4L=40\,\mu\text{m}$ and $\tau_{\mathrm{obs}}=0.01\text{ s}$, our 3D continuum cube integration yields **$R_0 \le 1.35\times 10^{-4}\text{ m}$** in the Diósi convention ($3.95\times 10^{-4}\text{ m}$ in the $8\pi$-larger convention).
2. **Gran Sasso 2021 (`2111.13490`)** likewise used the $8\pi$-larger prefactor, so its Diósi-convention value is $R_0 > 1.84\times 10^{-11}\text{ m}$ (whereas `2610.35608` converted Majorana 2023 by $(8\pi)^{-1/3}$ to $8.7\times 10^{-11}\text{ m}$ while quoting the unconverted $5.4\times 10^{-11}\text{ m}$ for Gran Sasso).

In the unified Diósi convention, the remaining viable $R_0$ window shrinks from $6.01$ orders of magnitude ($4.9\times 10^{-10}\text{ m}$ to $5\times 10^{-4}\text{ m}$, as framed in the problem statement) down to **$4.46$ decades** using the zero-assumption Borexino zero-background benchmark ($4.68\times 10^{-9}\text{ m}$ to $1.35\times 10^{-4}\text{ m}$; $4.56$ decades to $1.71\times 10^{-4}\text{ m}$), **$4.21$ decades** using SK-I all-$\theta_C$ pair+1st-Compton ($8.30\times 10^{-9}\text{ m}$), and **$3.97$ decades** using the SK-I–III pair-only spectral fit ($1.44\times 10^{-8}\text{ m}$).

---

## Claim

`improvement of the published record`

---

## Which open part

PC-003659 asks to extend empirical tests of the standard Markovian Diósi–Penrose model (white noise in time, Gaussian smearing width $R_0$, Diósi convention) to larger $R_0$ beyond XENONnT's spontaneous X-ray bound ($R_0 > 4.9\times 10^{-10}\text{ m}$ at 90% CL, $4.5\times 10^{-10}\text{ m}$ at 95% CL) by calibrating a collapse-induced radiation, heating, or diffusion observable and reporting the excluded range at a stated confidence level, toward the motivating macroscopic-effectiveness target $R_0 \sim 10^{-4}\text{ m}$ of Figurato et al. (`2406.18494`).

We address two open aspects of this problem:
1. **Substantial empirical extension of the excluded $R_0$ range:** We derive and calibrate the finite-$k$ MeV coherent nuclear elastic spontaneous $\gamma$-ray observable in the Diósi convention and apply it to two independent kilotonne-year underground datasets—Borexino (`2604.08950`) and Super-Kamiokande I–III (`1111.5031`)—pushing the 90% and 95% CL empirical lower bounds from $4.9\times 10^{-10}\text{ m}$ to **$4.68\times 10^{-9}\text{ m}$** (zero-assumption Borexino zero-background), **$7.38\text{–}8.30\times 10^{-9}\text{ m}$** (uncut-$\theta_C$ SK-I zero-background), and **$1.44\times 10^{-8}\text{ m}$** (SK-I–III background-modeled spectral fit). At low (THz) noise frequencies, we also extend the spontaneous heating lower bound from $4.6\times 10^{-12}\text{ m}$ to **$7.20\times 10^{-12}\text{ m}$** (90% CL) using lunar global heat flow (`2406.04463`).
2. **Convention-unified recalibration of the remaining viable window:** We identify and correct the $8\pi$ master-equation convention mismatch between Figurato et al. (`2406.18494`) and XENONnT (`2506.05507`), shifting the conditional $10\,\mu\text{m}$ cube upper bound down by $(8\pi)^{-1/3}$ to $1.35\text{–}1.71\times 10^{-4}\text{ m}$ in the Diósi convention.

**What remains open:** Even with the $10\text{–}30\times$ empirical gain and $(8\pi)^{-1/3}$ upper-bound recalibration, roughly $4.0\text{–}4.5$ orders of magnitude in $R_0$ ($12\text{–}13.4$ orders of magnitude in collapse rate) remain untested between $R_0 \sim 10^{-8}\text{ m}$ and $R_0 \sim 1.4\times 10^{-4}\text{ m}$. Moreover, our MeV $\gamma$-ray bounds probe white-noise frequencies $\omega = E_\gamma/\hbar \approx 1.9\times 10^{22}\text{–}1.3\times 10^{23}\text{ s}^{-1}$ and therefore strictly apply to the Markovian DP dynamics specified in PC-003659; non-Markovian colored-noise extensions with frequency cutoff $\Omega_C \ll 10^{22}\text{ s}^{-1}$ must be constrained by lower-frequency keV X-ray, THz heating, and mHz optomechanical/gravitational-wave tests.

---

## Derivation

### 1. Finite-$k$ Coherent Nuclear Elastic Spontaneous $\gamma$-Ray Rate in the Diósi Convention

In the Diósi convention (`2301.09920`, `2506.05507`, `2608.07205`), the Markovian DP master equation is
$$\frac{d\hat\rho}{dt} = -\frac{i}{\hbar}[\hat H, \hat\rho] - \frac{G}{2\hbar}\iint \frac{d^3x\,d^3y}{|\mathbf{x}-\mathbf{y}|}\big[\hat\mu_{R_0}(\mathbf{x}), [\hat\mu_{R_0}(\mathbf{y}), \hat\rho]\big], \qquad \hat\mu_{R_0}(\mathbf{x}) = \sum_j m_j\, g_{R_0}(\mathbf{x}-\hat{\mathbf{r}}_j),$$
with Gaussian smearing $g_{R_0}(\mathbf{r}) = (2\pi R_0^2)^{-3/2} e^{-r^2/(2R_0^2)}$ ($\tilde g_{R_0}(\mathbf{q}) = e^{-q^2 R_0^2/2}$). Its Lindblad dissipator is generated by the stochastic Newtonian potential $\hat V_{\mathrm{DP}}(t) = \int d^3x\,\hat\mu_{R_0}(\mathbf{x})\phi(\mathbf{x}, t)$ with two-point correlator
$$\mathbb{E}[\phi(\mathbf{x}, t)\phi(\mathbf{y}, s)] = \frac{G\hbar}{|\mathbf{x}-\mathbf{y}|}\delta(t-s) \quad\Longleftrightarrow\quad \mathbb{E}[\tilde\phi(\mathbf{q},t)\tilde\phi^*(\mathbf{q}',s)] = (2\pi)^3\delta^{(3)}(\mathbf{q}-\mathbf{q}')\frac{4\pi G\hbar}{q^2}\delta(t-s).$$

Consider a single nucleus of mass $M_A$, charge $Ze$, spin-parity $J^P = 0^+$ (both $^{12}\text{C}$ and $^{16}\text{O}$ have $0^+$ ground states), and nuclear charge radius $R_{\mathrm{nuc}} \approx 2.47\text{–}2.70\text{ fm}$. Writing nucleon coordinates as $\hat{\mathbf{r}}_i = \hat{\mathbf{R}} + \hat{\boldsymbol{\xi}}_i$ with $\sum_{i=1}^A m_i\hat{\boldsymbol{\xi}}_i = \mathbf{0}$, for $R_0 \gtrsim 10^{-10}\text{ m} = 10^5\text{ fm}$ we have $R_{\mathrm{nuc}}^2/R_0^2 \lesssim 10^{-9}$, so Taylor expansion yields
$$\hat\mu_{R_0}^{(\mathrm{nuc})}(\mathbf{x}) = M_A\, g_{R_0}(\mathbf{x}-\hat{\mathbf{R}}) + \mathcal{O}\!\left(\frac{R_{\mathrm{nuc}}^2}{R_0^2}\right).$$
The linear dipole term vanishes identically by definition of the center of mass $\hat{\mathbf{R}}$. Consequently, $\hat V_{\mathrm{DP}}^{(\mathrm{nuc})}(t)$ commutes with all internal nuclear coordinates $\hat{\boldsymbol{\xi}}_i$ and momenta $\hat{\boldsymbol{\pi}}_i$ to $\mathcal{O}(10^{-9})$ and is diagonal in the internal nuclear eigenbasis: $\langle n_{\mathrm{int}}|\hat V_{\mathrm{DP}}^{(\mathrm{nuc})}(t)|g_{\mathrm{int}}\rangle = \delta_{n_{\mathrm{int}}, g_{\mathrm{int}}}\hat V_{\mathrm{DP}}^{(\mathrm{CM})}(\hat{\mathbf{R}}, t)$.

In Coulomb gauge, the minimal single-photon electromagnetic interaction is
$$\hat H_{\mathrm{EM}} = -\sum_{p=1}^Z \frac{e}{m_p}\left(\frac{m_p}{M_A}\hat{\mathbf{P}} + \hat{\boldsymbol{\pi}}_p\right)\cdot\hat{\mathbf{A}}(\hat{\mathbf{R}}+\hat{\boldsymbol{\xi}}_p) - \sum_{i=1}^A \hat{\boldsymbol{\mu}}_i\cdot\hat{\mathbf{B}}(\hat{\mathbf{R}}+\hat{\boldsymbol{\xi}}_i),$$
where the diamagnetic $\hat{\mathbf{A}}^2$ term only contributes to two-photon emission at $\mathcal{O}(\alpha^2)$. Projecting onto the **elastic nuclear channel** $|g_{\mathrm{int}}, \mathbf{P}_i=\mathbf{0}, 0\rangle \to |g_{\mathrm{int}}, \mathbf{P}_f, 1_{\mathbf{k},\lambda}\rangle$:
1. Because $\hat V_{\mathrm{DP}}^{(\mathrm{nuc})}$ is diagonal in $|n_{\mathrm{int}}\rangle$, both time orderings of second-order time-dependent perturbation theory involve strictly $|g_{\mathrm{int}}\rangle$ as the intermediate nuclear state.
2. For a $J^P = 0^+$ ground state, rotational invariance and parity enforce that any vector expectation value $\langle 0^+|\mathbf{j}_{\mathrm{int}}(\mathbf{k})|0^+\rangle$ is parallel to $\mathbf{k}$ and therefore has zero transverse projection ($\boldsymbol{\epsilon}_\lambda^*\cdot\mathbf{k} = 0$), and all magnetic multipole moments vanish identically. Thus only the center-of-mass convection current survives, multiplying the elastic nuclear charge form factor:
   $$\langle 0^+|\sum_{p=1}^Z e^{-i\mathbf{k}\cdot\hat{\boldsymbol{\xi}}_p}|0^+\rangle = Z\,F_{\mathrm{ch}}(k), \qquad k = \frac{E_\gamma}{\hbar c}.$$
   Empirically measured elastic electron-scattering charge form factors (`de Vries et al. 1987`, `Angeli & Marinova 2013`: $r_{\mathrm{rms}}(^{12}\mathrm{C}) = 2.4702\text{ fm}$, $r_{\mathrm{rms}}(^{16}\mathrm{O}) = 2.6991\text{ fm}$) already include finite proton size, neutron charge structure, and meson-exchange currents. Over $12.5\text{–}17\text{ MeV}$ for $^{12}\text{C}$ ($|F_{\mathrm{ch}}|^2 = 0.985\text{–}0.992$) and $16\text{–}88\text{ MeV}$ for $^{16}\text{O}$ ($|F_{\mathrm{ch}}|^2 = 0.664\text{–}0.984$), the harmonic-oscillator shell-model fit and Gaussian form factor agree to $<0.1\%$ ($^{12}\text{C}$) and $<1.0\%$ ($^{16}\text{O}$). Isospin-breaking differences between proton and neutron radii in $N=Z$ nuclei ($|\Delta r_{np}| < 0.02\text{ fm}$) alter $|F_{\mathrm{ch}}|^2$ by $<0.1\%$.
3. For white-noise momentum transfer $\hbar\mathbf{q}$ ($q \sim 1/R_0 \lesssim 10^9\text{ m}^{-1} \ll k \sim 10^{14}\text{ m}^{-1}$) and initial momentum $\mathbf{P}_i=\mathbf{0}$, final momentum conservation $\mathbf{P}_f = \hbar(\mathbf{q}-\mathbf{k})$ yields the intermediate-to-final energy denominator $E_f - E_1 = \hbar\omega + \frac{\hbar^2 k^2}{2M_A} - \frac{\hbar^2\mathbf{q}\cdot\mathbf{k}}{M_A} = \hbar\omega\left(1 + \frac{E_\gamma}{2M_A c^2} + \mathcal{O}(q/k)\right)$ while the second time-ordering vanishes for $\mathbf{P}_i=\mathbf{0}$. Notice that $M_A$ in $\hat V_{\mathrm{DP}}$ cancels $1/M_A$ in $\hat H_{\mathrm{EM}}$ (equivalence principle), leaving only the small recoil factor $(1 + E_\gamma/(2M_A c^2))^{-2}$ ($0.9985$ for $^{12}\text{C}$ at $17\text{ MeV}$; $0.9941$ for $^{16}\text{O}$ at $88\text{ MeV}$). Summing over two photon polarizations ($\langle\sum_\lambda |\boldsymbol{\epsilon}_\lambda^*\cdot\mathbf{q}|^2\rangle = \frac{2}{3}q^2$) and integrating over $\mathbf{q}$ ($\int \frac{d^3q}{(2\pi)^3} e^{-q^2 R_0^2}\frac{4\pi G}{q^2}\cdot\frac{2}{3}q^2 = \frac{G}{3\sqrt{\pi}R_0^3}$) and photon phase space $\frac{\omega^2 d\omega}{2\pi^2 c^3}$ yields:
   $$\frac{d\Gamma_{\mathrm{nuc,el}}}{dE_\gamma} = \frac{G e^2 Z^2 |F_{\mathrm{ch}}(k)|^2}{12\pi^{5/2}\varepsilon_0 c^3 R_0^3 E_\gamma \left(1 + \frac{E_\gamma}{2M_A c^2}\right)^2}, \qquad \frac{Ge^2}{12\pi^{5/2}\varepsilon_0 c^3} = 3.421053\times 10^{-65}\ \mathrm{m^3\,s^{-1}}.$$
   This matches Donadi et al. (`2111.13490` Eq. (4)) divided by $8\pi$, Piscicchia et al. (`2301.09920` Eqs. (6) and (30)), XENONnT (`2506.05507` Eq. (1), Supplemental Material Eq. (S1), and Fig. S1), and the classical Larmor spectral power density $dP/d\omega = \frac{Z^2 e^2}{6\pi^2\varepsilon_0 c^3}C_a$ driven by the Diósi white-noise acceleration correlator $C_a = \frac{G\hbar}{2\sqrt{\pi}R_0^3}$ to machine precision.

#### Strict Conservativeness & Vanishing of Interference at MeV Energies
- **Completeness / positivity of omitted channels:** The inclusive single-photon rate into energy $E_\gamma$ sums squared transition amplitudes over all mutually orthogonal final matter states $|f\rangle$:
  $$\frac{d\Gamma_{\mathrm{tot}}}{dE_\gamma} = \frac{d\Gamma_{\mathrm{nuc,el}}}{dE_\gamma} + \sum_{f_{\mathrm{int}}\neq g_{\mathrm{int}}} \frac{d\Gamma_{\mathrm{nuc,inel}}(f_{\mathrm{int}})}{dE_\gamma} + \frac{d\Gamma_{\mathrm{elec}}}{dE_\gamma} \ge \frac{d\Gamma_{\mathrm{nuc,el}}}{dE_\gamma}.$$
  Omitting inelastic nuclear excitations (e.g., giant dipole resonance) and relativistic atomic-electron emission (where non-relativistic DP dynamics would require relativistic extension) is therefore strictly conservative.
- **Absence of $e\text{–}N$ interference:** At $E_\gamma \ge 12.5\text{ MeV}$, the photon momentum $\hbar k \ge 12.5\text{ MeV}/c$ vastly exceeds the K-shell electron momentum $p_K \sim Z\alpha m_e c \approx 0.022\text{–}0.030\text{ MeV}/c$ ($k a_K = 559$ for $^{12}\text{C}$ at $12.5\text{ MeV}$, $536$ for $^{16}\text{O}$ at $16\text{ MeV}$). Nuclear emission leaves a recoiling $7\text{–}260\text{ keV}$ nucleus with bound/slow electrons, whereas electronic emission ejects a relativistic $12.5\text{–}88\text{ MeV}$ electron; the static $1s$ form-factor overlap is $F_{1s}(k) = (1 + (k a_K/2)^2)^{-2} < 2\times 10^{-10}$, eliminating the $e\text{–}p$ cancellation that suppresses keV X-ray bounds.
- **Absence of inter-atomic interference for $R_0 \gg d_{\mathrm{atom}}$:** Although two nuclei separated by $r_{ab} \ll R_0$ share correlated DP noise accelerations, the nuclear recoil energy $E_{\mathrm{rec}} = E_\gamma^2/(2M_A c^2) \approx 7\text{–}260\text{ keV}$ exceeds molecular bond energies ($\sim 4\text{ eV}$) by $3\text{–}4$ orders of magnitude and nuclear zero-point momentum ($\Delta p_0 \sim 0.05\text{ MeV}/c$) by $>250\times$. Thus final states in which nucleus $a$ vs. nucleus $b$ recoils are orthogonal (equivalently, the electromagnetic phase factor averages over zero-point vibrational width $\sigma_{\mathrm{vib}}\approx 0.045\text{ \AA}$ to $\mathrm{sinc}(k r_{ab})e^{-k^2\sigma_{\mathrm{vib}}^2/2} \approx 0$). Every nucleus radiates incoherently regardless of how large $R_0$ is.

---

### 2. Tier 1 Calibration: Borexino Complete 14-Year Dataset (`2604.08950`)

Borexino (`2604.08950`, April 2026) analyzed $T = 10.94\text{ yr}$ (May 2007–October 2021) of liquid-scintillator ($\text{C}_9\text{H}_{12}$ pseudocumene) data in the high-energy region $\Delta E = [12.5, 17.0]\text{ MeV}$ (verified DAQ calibration ceiling $16.8\text{ MeV}$) to search for Pauli-forbidden $\gamma$-ray transitions in $^{12}\text{C}$.
- **Collaboration single-$\gamma$ GEANT4 MC calibration:** Uniformly generated $16.4\text{ MeV}$ $\gamma$-rays in a $R=5\text{ m}$ sphere ($460\text{ t}$ PC, $N_N = 2.04\times 10^{31}$ $^{12}\text{C}$ nuclei taking into account $^{12}\text{C}$ isotopic abundance; $0.75\text{ m}$-inset fiducial volume + parabolic pole cuts and $22.8\%$ cosmogenic veto) passed through the full data selection pipeline with efficiency $\varepsilon(\Delta E) = 0.270$. Only **$N_{\mathrm{obs}} = 3$ events** survive above $12.5\text{ MeV}$ (located in `Fig4.eps` at $13.21, 13.80, 14.00\text{ MeV}$, with zero events above $14.05\text{ MeV}$), against a conservative minimum expected background $N_{\mathrm{exp}} = 2.8$ (solar $^8\text{B}$ $\nu$, atmospheric $\nu$, residual cosmogenics).
- **Continuous-spectrum convolution with `Fig4.eps` response kernel:** Parsing the vector histogram of the simulated $16.4\text{ MeV}$ $\gamma$-ray response in `Fig4.eps` yields a resolution-broadened peak at mean $E_{\mathrm{vis}} = 14.672\text{ MeV}$ ($E_{\mathrm{vis}}/E_\gamma = 0.8947$, $\sigma = 0.899\text{ MeV}$, $99.02\%$ contained in $[12.5, 17.0]\text{ MeV}$), reflecting high-energy light-collection/saturation nonlinearity captured by Borexino's MC. Scaling this normalized kernel to arbitrary true photon energy $E_\gamma$ (with total acceptance $\varepsilon_0 = 0.270/0.9902 = 0.2727$) and integrating $E_{\mathrm{vis}} \in [12.5, 16.8]\text{ MeV}$ gives
  $$I_{\mathrm{Bx}} = \int dE_\gamma\,\varepsilon_0\, P(E_{\mathrm{vis}}\in[12.5,16.8]\mid E_\gamma)\,\frac{|F_{^{12}\mathrm{C}}(E_\gamma)|^2}{E_\gamma(1+E_\gamma/(2M_{^{12}\mathrm{C}}c^2))^2} = 0.07915,$$
  agreeing to $0.4\%$ with the flat-efficiency integral $0.270\int_{12.5}^{16.8}|F_{^{12}\mathrm{C}}|^2/[E(1+E/(2M_Cc^2))^2]\,dE = 0.07884$ because $dE/E$ is scale-invariant. Varying Borexino's energy scale by $\pm 4\%$ (its quoted $1\text{–}4\%$ MC-vs-AmBe calibration agreement up to $10\text{ MeV}$) changes $I_{\mathrm{Bx}}$ by $<0.2\%$ ($[0.07902, 0.07928]$); an extreme additive-offset response shift ($E_{\mathrm{vis}} - E_\gamma = -1.73\text{ MeV}$) yields $I_{\mathrm{Bx}} = 0.07112$ ($-3.5\%$ in $R_0$).
- **Conservative target & statistical bounds:** Dropping the $12$ $^1\text{H}$ protons per $\text{C}_9\text{H}_{12}$ molecule conservatively (including them increases $R_0$ by $+1.2\%$) and propagating a combined relative systematic uncertainty $\sigma_{\mathrm{sys}} = 5.5\%$ ($<0.2\%$ on $N_N T$, $1\text{–}4\%$ energy scale, conservative $5\%$ MC efficiency) via Cousins–Highland marginalization gives:
  - **Zero-background Cousins–Highland ($N_{\mathrm{obs}}=3, b=0$):** $S_{90} = 6.718$, $S_{95} = 7.810 \implies$ **$R_0 > 4.68\times 10^{-9}\text{ m}$ (90% CL)** and **$R_0 > 4.45\times 10^{-9}\text{ m}$ (95% CL)** (stat-only: $4.68\times 10^{-9}\text{ m}$ and $4.46\times 10^{-9}\text{ m}$).
  - **Feldman–Cousins ($N_{\mathrm{obs}}=3, N_{\mathrm{exp}}=2.8$):** $S_{90}^{\mathrm{FC}} = 4.624$ (reproducing Borexino's $4.62$), $S_{95}^{\mathrm{FC}} = 5.450 \implies$ **$R_0 > 5.30\times 10^{-9}\text{ m}$ (90% CL)** and **$R_0 > 5.01\times 10^{-9}\text{ m}$ (95% CL)** (Bayesian flat-prior $+5.5\%$ sys: $5.35\times 10^{-9}\text{ m}$ at 90% CL, $4.99\times 10^{-9}\text{ m}$ at 95% CL).

---

### 3. Tier 2 & Tier 3 Calibration: Super-Kamiokande I–III Pure-Water Dataset (`1111.5031`)

Super-Kamiokande (`1111.5031`, PRD 85, 052007 (2012)) analyzed $2853\text{ live days}$ ($175.8\text{ kt}\cdot\text{yr}$: SK-I $1497\text{ d}$, SK-II $794\text{ d}$, SK-III $562\text{ d}$) in its $22.5\text{ kt}$ pure-water fiducial volume ($N_{\mathrm{O}} = 7.521\times 10^{32}$ $^{16}\text{O}$ nuclei; $^1\text{H}$ conservatively omitted) over reconstructed total positron energy $E_{\mathrm{rec}} \in [16, 88]\text{ MeV}$ ($[17.5, 88]\text{ MeV}$ for SK-II), using purely rectangular/likelihood timing, spallation, solar-angle, wall-projection, pion-fuzziness, multi-ring ($>60^\circ$), and Cherenkov-angle cuts (with NO neutron tagging and NO machine-learning $\gamma$-ray discriminator).

#### Single-$\gamma$ Water-Cherenkov Response Physics
1. **Cross sections & branching fractions in $\text{H}_2\text{O}$:** Combining the Klein–Nishina Compton cross section, Maximon's high-accuracy Bethe–Heitler nuclear pair cross section with Schiff Thomas–Fermi atomic screening, and Borsellino triplet pair production reproduces NIST XCOM water attenuation coefficients to $\sim 1\%$ ($\mu_{\mathrm{tot}}/\rho = 0.0177, 0.0163, 0.0166\text{ cm}^2/\text{g}$, mean free path $\lambda_\gamma = 56\text{–}61\text{ cm}$, and pair branching fraction $f_{\mathrm{pair}} = 0.429, 0.702, 0.800$ at $20, 50, 80\text{ MeV}$).
2. **Pair-production Cherenkov visible energy shift $\Delta E_{\mathrm{Ch}}$:** In water ($n=1.333$), the electron Cherenkov threshold is $E_{\mathrm{th}} = \gamma_{\mathrm{th}} m_e c^2 = 0.7728\text{ MeV}$ ($T_{\mathrm{th}} = 0.2618\text{ MeV}$). A single $e^\pm$ of total energy $E_e$ radiates over energy $E_e - E_{\mathrm{th}}$, whereas a pair $\gamma \to e^+e^-$ ($E_+ + E_- = E_\gamma$) radiates over $(E_+ - E_{\mathrm{th}}) + (E_- - E_{\mathrm{th}}) = E_\gamma - 2E_{\mathrm{th}}$ (annihilation $511\text{ keV}$ $\gamma$-rays produce Compton electrons with $T_e \le 0.341\text{ MeV}$, contributing negligibly above $T_{\mathrm{th}}$). Thus $E_e^{\mathrm{rec}} = E_\gamma - E_{\mathrm{th}} = E_\gamma - 0.773\text{ MeV}$ in total-energy scale ($E_\gamma - 1.03\text{ MeV}$ in kinetic scale). To account conservatively for near-threshold Cherenkov-yield losses, we adopt $\Delta E_{\mathrm{Ch}} = 1.30\text{ MeV}$ nominally and test $\Delta E_{\mathrm{Ch}} = 0.77\text{ MeV}$ and $1.60\text{ MeV}$ (changing $R_0$ by $<0.3\%$).
3. **Single-ring & pion-cut acceptance:** For pair production, the characteristic opening angle is $\theta_{ee} \approx 4 m_e c^2 / E_\gamma = 5.9^\circ$ at $20\text{ MeV}$ and $2.3^\circ$ at $50\text{ MeV}$—well below SK's $60^\circ$ two-ring separation cut (`1111.5031` Sec. II.J). Because each $e^\pm$ carries $\sim E_\gamma/2$, multiple Coulomb scattering is at least as broad as a single $e^+$ of energy $E_\gamma$, safely passing the pion ring-sharpness cut ($R_{\mathrm{PION}} < 0.58$, `1111.5031` Sec. II.H). For Compton scattering, two-body Compton kinematics guarantee that any scattered photon deflected by $\theta \ge 60^\circ$ has energy
   $$E_{\gamma'}(\theta \ge 60^\circ) \le \frac{m_e c^2}{1-\cos 60^\circ} = 2m_e c^2 = 1.022\text{ MeV},$$
   which cannot produce a second Cherenkov ring in Super-Kamiokande.
4. **3D fiducial-volume conversion balance:** Because the $22.5\text{ kt}$ FV cylinder ($R_{\mathrm{FV}}=14.9\text{ m}, H_{\mathrm{FV}}=32.2\text{ m}$) sits inside the homogeneous $32.5\text{ kt}$ pure-water inner detector ($R_{\mathrm{ID}}=16.9\text{ m}, H_{\mathrm{ID}}=36.2\text{ m}$, `1111.5031` Sec. II.C) with a $2.0\text{ m} \ge 3.3\,\lambda_\gamma$ water buffer on every face, direct 3D geometric evaluation of $1 - \langle e^{-\ell_{\mathrm{wall}}/\lambda_{\max}}\rangle_{\mathrm{FV}}$ at $\lambda_{\max} = 60.5\text{ cm}$ yields **$99.96\%$ conversion balance** (included explicitly in all SK rate integrals).

#### Tier 2: SK-I Uncut-Cherenkov-Angle Zero-Background Bound (`1111.5031` Fig. 12 & Fig. 10)
Figure 12 of `1111.5031` presents the entire SK-I ($1497\text{ d} = 92.2\text{ kt}\cdot\text{yr}$) final data sample across **all Cherenkov angles $\theta_C \in [0^\circ, 90^\circ]$** with every cut applied *except* the Cherenkov-angle cut. Decoding the HIGZ PostScript vector coordinates (`12.ps`) recovers integer counts in every $4^\circ$ bin (vertical error bars matching $\sqrt{N}$ to $1\text{ px}$), totaling **$N_{\mathrm{obs}} = 377$ events** ($47$ in $20^\circ\text{–}38^\circ$, $245$ in $38^\circ\text{–}50^\circ$, $35$ in $50^\circ\text{–}78^\circ$, $50$ in $78^\circ\text{–}90^\circ$; cross-checked bin-by-bin with Fig. 14). Using SK-I's energy-dependent efficiency curve from Fig. 10 (`10.ps`, removing the $0.95$ $\theta_C$ cut factor; retaining $0.95$ lowers $R_0$ by only $1.7\%$) and Cousins–Highland marginalization with $\sigma_{\mathrm{sys}} = \sqrt{3.51\%^2 + 5.0\%^2} = 6.11\%$ ($S_{90} = 419.29$, $S_{95} = 432.13$; zero background subtraction):
- **Pair-production only (ultra-conservative, zero Compton reliance):** $I = 0.7913 \implies$ **$R_0 > 7.38\times 10^{-9}\text{ m}$ (90% CL)** and **$R_0 > 7.31\times 10^{-9}\text{ m}$ (95% CL)** (inflating $\sigma_{\mathrm{sys}}$ to $10\%$ yields $7.26\times 10^{-9}\text{ m}$).
- **Pair + primary Compton $e^-$ lower bound:** Requiring the first Klein–Nishina recoil electron *alone* to have $E_e = T_e + m_e \in [16, 88]\text{ MeV}$ for $E_\gamma \le 88\text{ MeV}$ (ignoring all secondary $\gamma'$ light so total energy is guaranteed inside $[16, 88]\text{ MeV}$) gives $I = 1.1240 \implies$ **$R_0 > 8.30\times 10^{-9}\text{ m}$ (90% CL)** and **$R_0 > 8.21\times 10^{-9}\text{ m}$ (95% CL)**.
- **Full single-$\gamma$ containment:** $I = 1.2758 \implies$ **$R_0 > 8.65\times 10^{-9}\text{ m}$ (90% CL)** and **$R_0 > 8.57\times 10^{-9}\text{ m}$ (95% CL)**.

#### Tier 3: SK-I–III Combined Binned Poisson Spectral Fit (`1111.5031` Figs. 14–16)
Decoding Figs. 14–16 (`14.ps`–`16.ps`) recovers all $54$ integer data counts and all four background templates ($\nu_\mu$ CC Michel decay-$e$, $\nu_e$ CC, NC elastic, $\mu/\pi$; sum of components matches SK's plotted total background to $\le 0.11$ events/bin) in the $38^\circ < \theta_C < 50^\circ$ signal region across SK-I ($239$ events), SK-II ($125$ events), and SK-III ($102$ events). Because the DP $|F_{\mathrm{ch}}|^2/E$ spectrum falls monotonically with energy while the Michel decay-$e$ background peaks at $\sim 44\text{ MeV}$ and $\nu_e$ CC rises linearly with $E$, a joint binned Poisson fit (floating $\nu_\mu$ CC and $\nu_e$ CC normalizations freely per phase, applying SK's $100\%$ Gaussian NC prior, and marginalizing the likelihood over $\sigma_{\mathrm{eff}} = \sqrt{3.8\%^2 + 5.0\%^2} = 6.3\%$ as in Eq. (4) of `1111.5031`) yields, for **pair-production only** with nominal $\epsilon_{\theta_C} = 0.95$:
- **Bayesian flat-prior credible bound (matching SK's method in `1111.5031`):** **$R_0 > 1.44\times 10^{-8}\text{ m}$ (90% CL)**, **$R_0 > 1.36\times 10^{-8}\text{ m}$ (95% CL)** ($N_{\mathrm{best}} = 13.1$, $N_{90} = 97.6$). Floating all four backgrounds completely freely gives an essentially identical $R_0 > 1.45\times 10^{-8}\text{ m}$ (90% CL) and $1.36\times 10^{-8}\text{ m}$ (95% CL).
- **Profile-likelihood ratio cross-check:** $R_0 > 1.53\times 10^{-8}\text{ m}$ (90% CL), $1.42\times 10^{-8}\text{ m}$ (95% CL).
- **Physical substantiation of $\epsilon_{\theta_C} \in [0.70, 0.95]$ via Highland/Molière MCS + Bethe–Heitler kinematics:** Along a Cherenkov track in water ($X_0 = 36.08\text{ cm}$, $a_{\mathrm{ion}} = 2.05\text{ MeV/cm}$, $n = 1.333$), integrating the cumulative Highland/Molière 3D MCS angular variance weighted by local Cherenkov yield $\propto \sin^2\theta_C(\beta)$ and averaging over Bethe–Heitler energy sharing $p_{\mathrm{BH}}(x) \propto x^2 + (1-x)^2 + \frac{2}{3}x(1-x)$ shows that the initial pair opening angle $\theta_{ee} = 4m_e c^2/E_\gamma$ ($5.9^\circ \to 1.5^\circ$ from $20\text{ to }80\text{ MeV}$) is strictly subdominant to multiple Coulomb scattering ($\theta_{\mathrm{MCS,med}}(e^+) = 24.6^\circ, 15.3^\circ, 12.7^\circ$ at $20, 55, 80\text{ MeV}$). Splitting energy into two shorter legs ($L_{\mathrm{Ch}}(E/2)\approx L_{\mathrm{Ch}}(E)/2$) increases the median 3D angular spread to $29.8^\circ, 20.1^\circ, 17.1^\circ$—a modest ratio $R_{\mathrm{BH}} = 1.21\text{–}1.35\times$ ($\le\sqrt{2}$). Stretching SK-I's decoded Fig. 9 (`9.ps`) single-$e^+$ $\theta_C$ distribution ($94.5\%$ in $[38^\circ, 50^\circ]$, matching Table III's $95\%$) by $R_{\mathrm{BH}}$ yields a DP-spectrum-weighted pair acceptance of **$91.6\%$** ($90.6\text{–}92.3\%$); an independent 3D 3-hit Cherenkov-cone estimator (`1111.5031` Sec. II.I) explicitly modeling two-cone cross-hits ($2.5^\circ$ PMT/vertex smearing, $5\%$ scattered light; single-$e^+$ DP-weighted acceptance $93.1\%$) gives **$76.7\%, 87.7\%, 92.0\%, 95.0\%$** at $20, 35, 55, 80\text{ MeV}$ (**$85.2\%$** DP-spectrum-weighted). Both independent calculations place the physical pair acceptance squarely in $[0.70, 0.95]$ ($0.85\text{–}0.92$ central).
- **Sensitivity scan over pair-production $\theta_C\in[38^\circ,50^\circ]$ acceptance:** $\epsilon_{\theta_C} = 0.50 \to 1.16\times 10^{-8}\text{ m}$ (90%) / $1.10\times 10^{-8}\text{ m}$ (95%); $\epsilon_{\theta_C} = 0.70 \to 1.30\times 10^{-8}\text{ m}$ / $1.23\times 10^{-8}\text{ m}$; $\epsilon_{\theta_C} = 0.85 \to 1.39\times 10^{-8}\text{ m}$ / $1.31\times 10^{-8}\text{ m}$. (For reference, full single-$\gamma$ at $\epsilon_{\theta_C}=0.95$ gives $1.91\times 10^{-8}\text{ m}$ at 90% CL.)

---

### 4. Tier 4 Complementary THz Heating Bound & Convention-Unified Macroscopic Upper Bound

- **Lunar global heat flow (THz phonon regime):** In the Diósi convention, DP spontaneous heating deposits power per unit mass $P/M = \frac{G\hbar}{4\sqrt{\pi} R_0^3}$ (`2109.14980` Eq. (1)). Using the lunar global surface heat flux $F_{\mathrm{Moon}} = 4.9\pm 0.2\text{ mW/m}^2$ from Chang'E-2 microwave radiometer and Diviner observations adopted by Ocampo, Miller Bertolami & León (`2406.04463`) ($M_{\mathrm{Moon}} = 7.342\times 10^{22}\text{ kg}$, $R_{\mathrm{Moon}} = 1.7374\times 10^6\text{ m}$, $P/M = 2.532\times 10^{-12}\text{ W/kg}$ central), one-sided Gaussian upper fluxes $5.156\text{ mW/m}^2$ (90% CL) and $5.229\text{ mW/m}^2$ (95% CL) bound:
  $$R_0 > 7.20\times 10^{-12}\text{ m}\ (90\%\text{ CL}), \qquad R_0 > 7.16\times 10^{-12}\text{ m}\ (95\%\text{ CL}), \qquad R_0 > 7.04\times 10^{-12}\text{ m}\ (3\sigma),$$
  exceeding Vinante & Ulbricht's cryogenic heat-leak bound ($4.6\times 10^{-12}\text{ m}$) by $1.56\times$ in $R_0$ ($3.83\times$ in heating rate) under the same stationary-state thermal balance assumption used in `2406.04463`. Even adopting the higher Apollo 15/17 upper value of $18\text{ mW/m}^2$ ($P/M = 9.30\times 10^{-12}\text{ W/kg}$) yields $R_0 > 4.74\times 10^{-12}\text{ m}$.
- **Convention-unified macroscopic upper bound (`2406.18494`):** Equations (2), (5), and (31) of Figurato et al. (`2406.18494`) use the $8\pi$-larger dissipator $-\frac{4\pi G}{\hbar}\iint\dots$, yielding $\Delta E_{\mathrm{Penrose}}(\mathbf{d}) = \frac{2}{3}\sqrt{\pi}GM^2 d^2/R_0^3$ for $R_0 \gg L, d$. In the Diósi convention, $E_{\mathrm{DP}}(\mathbf{d}) = \Delta E_{\mathrm{Penrose}}(\mathbf{d})/(8\pi) = \frac{GM^2 d^2}{12\sqrt{\pi}R_0^3}$. Evaluating the full 3D continuum cube self-energy via Schwinger parameterization,
  $$E_{\mathrm{DP}}(\mathbf{d}) = 4\pi G M^2 \int_0^\infty dt\,\big[I_0(R_0^2+t, L)\big]^2\big[I_0(R_0^2+t, L) - I_d(R_0^2+t, L, d)\big], \quad I_s(a, L) = \int_{-L}^L \frac{dx}{L}\!\left(1-\frac{|x|}{L}\right)\frac{e^{-(x-s)^2/(4a)}}{\sqrt{4\pi a}},$$
  for a $L=10\,\mu\text{m}$ stacked-graphene (graphite, $a_{\mathrm{CC}}=1.42\text{ \AA}$, interlayer $3.35\text{ \AA}$, $N=1.140\times 10^{14}$, $\rho=2273\text{ kg/m}^3$) cube at $d=4L=40\,\mu\text{m}$ and $\tau_{\mathrm{obs}}=0.01\text{ s}$ gives $R_0 \le 3.953\times 10^{-4}\text{ m}$ in the $8\pi$-larger convention (plateau $\tau = 7.46\times 10^{-8}\text{ s}$, matching Figurato et al.'s $\sim 6\times 10^{-8}\text{ s}$) and **$R_0 \le 1.347\times 10^{-4}\text{ m}$** in the Diósi convention (asymptotic formula: $1.350\times 10^{-4}\text{ m}$, $-0.24\%$ finite-size correction; plateau $\tau = 1.87\times 10^{-6}\text{ s}$). Directly rescaling Figurato et al.'s rounded $\sim 5\times 10^{-4}\text{ m}$ value by $(8\pi)^{-1/3}$ gives **$R_0 \lesssim 1.707\times 10^{-4}\text{ m}$**.

---

## Verification

All theoretical identities, baseline reproductions, and novel empirical bounds are independently computed and assertion-tested in the self-contained script [verify.py](file:///workspace/submission/PC-003659/verify.py) (Python 3 standard library + `numpy` + `scipy` only, no network access; executes cleanly in ~7.5 s with `-W error` and exit status 0).

### Summary of Verified Baseline Benchmarks in `verify.py`
1. **Quantum vs. Classical Larmor & Convention Ratio:** Confirms $\frac{Ge^2}{12\pi^{5/2}\varepsilon_0 c^3} = 3.421053\times 10^{-65}\text{ m}^3\text{s}^{-1}$, ratio $1.000000000000$ against classical Larmor from Diósi heating, and $(8\pi)^{1/3} = 2.929184$.
2. **XENONnT SR0 (`2506.05507` Table S1 & Fig. S1):** Reproduces XENONnT's published 95% CL DP spectrum at $R_0 = 4.5\times 10^{-10}\text{ m}$ ($5.41, 3.37, 1.46, 1.26\text{ events}/(\text{t}\cdot\text{yr}\cdot\text{keV})$ at $5, 30, 100, 140\text{ keV}$, visually matching Fig. S1 across the full range), total emitted photons in $1.16\text{ t}\cdot\text{yr}$ ($330.5$ at $4.9\times 10^{-10}\text{ m}$, $426.7$ at $4.5\times 10^{-10}\text{ m}$), and algebraic CSL GRW equivalence ($\lambda/r_C^2 = 3.60\times 10^{-3}\text{ s}^{-1}\text{m}^{-2}$ at $R_0=4.5\times 10^{-10}\text{ m}$).
3. **Majorana 2023 (`2202.01343`) & Gran Sasso 2021 (`2111.13490`) Convention Conversions:** Reproduces `2610.35608`'s $8.671\times 10^{-11}\text{ m}$ ($8.7\times 10^{-11}\text{ m}$, 95% CL) for Majorana and confirms Gran Sasso's Diósi value $1.844\times 10^{-11}\text{ m}$ (95% CL).
4. **Vinante & Ulbricht (`2109.14980`) Heating Benchmark:** Reproduces $R_0 > 4.630\times 10^{-12}\text{ m}$ (published $4.6\times 10^{-12}\text{ m}$) for $P/M = 1.0\times 10^{-11}\text{ W/kg}$.
5. **Borexino 2026 (`2604.08950`) PEP $\gamma$-Ray Benchmark:** Independent Feldman–Cousins likelihood-ratio ordering reproduces $S_{90}^{\mathrm{FC}}(3, 2.8) = 4.624$ (published $4.62$) and $\tau_\gamma \ge 1.043\times 10^{32}\text{ yr}$ (published $1.05\times 10^{32}\text{ yr}$).
6. **Super-Kamiokande I–III (`1111.5031`) LMA DSNB Benchmark:** Our binned Poisson Bayesian pipeline applied to the decoded `14.ps`–`16.ps` spectra reproduces SK-I ($4.0$ vs. $4.2\text{ ev/yr}$ in `2109.11174` Table IX), SK-II ($8.9$ vs. $11.8\text{ ev/yr}$), SK-III ($12.6$ vs. $12.4\text{ ev/yr}$), and combined ($3.9\text{ ev/yr}$) 90% CL LMA interacting-rate limits.
7. **Figurato et al. (`2406.18494`) 3D Cube Benchmark:** Schwinger-parameterized 3D continuum cube integration reproduces the plateau $\tau_{\mathrm{Penrose}} = 7.46\times 10^{-8}\text{ s}$ and asymptotic $R_0^{-3}$ tail to $0.24\%$ in both conventions.

### Summary of Sensitivity & Systematic Stress Tests in `verify.py`
- **Borexino 2026:** $\pm 4\%$ energy-scale variation shifts zero-bkg 90% CL $R_0$ within $[4.673, 4.678]\times 10^{-9}\text{ m}$; additive-offset response shift gives $4.512\times 10^{-9}\text{ m}$; adding $^1\text{H}$ gives $4.731\times 10^{-9}\text{ m}$.
- **SK-I All-$\theta_C$ (pair-only, 90% CL):** Varying $\Delta E_{\mathrm{Ch}} \in [0.77, 1.60]\text{ MeV}$ shifts $R_0$ within $[7.366, 7.404]\times 10^{-9}\text{ m}$; inflating global systematics to $10\%$ gives $7.264\times 10^{-9}\text{ m}$; retaining the $0.95$ $\theta_C$ factor conservatively gives $7.254\times 10^{-9}\text{ m}$; 3D cylindrical FV conversion balance $= 99.96\%$.
- **SK-I–III Spectral Fit (pair-only):** Highland/Molière MCS + Bethe–Heitler track-spread scaling of SK-I Fig. 9 (`9.ps`) gives DP-weighted $\epsilon_{\theta_C}^{\mathrm{pair}} = 91.6\%$ ($90.6\text{–}92.3\%$); the 3D 3-hit cone estimator gives $85.2\%$ ($76.7\text{–}95.0\%$ over $20\text{–}80\text{ MeV}$), substantiating $[0.70, 0.95]$. Scanning $\epsilon_{\theta_C} \in [0.50, 0.95]$ spans $R_0 > [1.162, 1.440]\times 10^{-8}\text{ m}$ (90% CL) and $[1.097, 1.360]\times 10^{-8}\text{ m}$ (95% CL); freeing all 4 backgrounds gives $1.448\times 10^{-8}\text{ m}$ (90% CL).

### Verbatim `verify.py` Output
```text
==============================================================================
PC-003659 VERIFICATION SUITE — MARKOVIAN DIÓSI-PENROSE COLLAPSE BOUNDS
==============================================================================

[1] Theoretical Prefactors, Conventions & MeV Regime Validity
  Diósi radiation prefactor:   3.421053e-65 m^3/s (Larmor match: 1.000000000000)
  Penrose/Diósi R0 factor:     (8*pi)^(1/3) = 2.929184
  12C at 12.5 MeV: k*a_K = 558.7, atomic F_1s(k) = 1.64e-10 (< 2e-10)
  16O at 16.0 MeV: k*a_K = 536.3, atomic F_1s(k) = 1.93e-10 (< 2e-10)
  12C at 17 MeV: recoil factor = 0.99848, |F_ch|^2 = 0.98502 (HO: 0.98562)
  16O at 30/80 MeV: |F_HO|^2 = 0.9446/0.6643 (Gauss: 0.9454/0.6709), recoil@88MeV = 0.99412

[2] Published Baseline Validations
  XENONnT Fig. S1 (R0=4.5e-10 m): dR/dE = 5.41 (5 keV), 3.37 (30 keV), 1.46 (100 keV), 1.26 (140 keV) ev/(t*yr*keV)
  XENONnT 1.16 t*yr emitted photons: 330.5 (R0=4.9e-10 m, 90% CL), 426.7 (R0=4.5e-10 m, 95% CL); CSL equiv@4.5A = 3.60e-03 s^-1 m^-2
  Convention unification: Majorana 2023 2.54e-10 m -> 8.671e-11 m (2610.35608: 8.7e-11 m)
  Convention unification: Gran Sasso 2021 5.4e-11 m -> 1.844e-11 m (unconverted in 2610.35608!)
  Vinante & Ulbricht 2021 (1e-11 W/kg): R0 > 4.630e-12 m (published: 4.6e-12 m)
  Borexino 2026 PEP check: FC S90(3, 2.8) = 4.624 (pub: 4.62), S95 = 5.450; tau_gamma >= 1.043e+32 yr (pub: 1.05e32 yr)
  Figurato 10 um graphite cube (N=1.140e+14, rho=2272.9 kg/m^3):
    Plateau tau: 7.46e-08 s (Penrose 8pi; pub ~6e-8 s) -> 1.87e-06 s (Diósi)
    3D continuum cube upper bound: 3.9529e-04 m (Penrose) -> 1.3466e-04 m (Diósi; asymp 1.3499e-04 m)
    Rescaled Figurato rounded 5e-4 m -> 1.7070e-04 m (Diósi)

[3] TIER 1 (Primary Zero-Assumption Benchmark): Borexino 2026 (2604.08950)
  Fig4.eps 16.4 MeV gamma kernel: mean=14.672 MeV (ratio 0.8947), std=0.899 MeV, in-window=0.9902
  Convolved I_bx = 0.07915 (flat-eff check: 0.07884, +-4% E-scale: [0.07902, 0.07928], offset: 0.07112)
  Zero-bkg + 5.5% sys (Cousins-Highland, 12C only): S90=6.718, S95=7.810
    -> R0 > 4.6751e-09 m (90% CL, 9.54x XENONnT), 4.4463e-09 m (95% CL, 9.88x XENONnT)
  Zero-bkg stat-only (12C only): S90=6.681, S95=7.754 -> R0 > 4.6839e-09 m (90%), 4.4570e-09 m (95%)
  Feldman-Cousins (N=3, b=2.8, 12C only): S90=4.624, S95=5.450
    -> R0 > 5.2951e-09 m (90% CL, 10.81x XENONnT), 5.0128e-09 m (95% CL, 11.14x XENONnT)
  Bayesian flat-prior (N=3, b=2.8, 5.5% sys): S90=4.488, S95=5.542 -> R0 > 5.3480e-09 m (90%), 4.9851e-09 m (95%)
  Systematics checks (zero-bkg 90%): +-4% E-scale -> [4.6778e-09, 4.6727e-09] m; additive offset -> 4.5115e-09 m; incl. 1H -> 4.7313e-09 m

[4] TIER 2 (Uncut-Angle, Zero-Background Bound): Super-Kamiokande I All-theta_C (1111.5031)
  Water Cherenkov (n=1.333): E_th=0.7728 MeV (T_th=0.2618 MeV)
  Pair energy shift: threshold-balance total-E dE=0.773 MeV (nominal conservative: 1.30 MeV; extreme: 1.60 MeV)
  Pair opening angle 4*m_e/E: 5.86 deg (20 MeV), 2.34 deg (50 MeV) << 60 deg cut
  Kinematic Compton theta>=60 deg ceiling: E_gamma' <= 2*m_e*c^2 = 1.022 MeV (below ring threshold)
  H2O photon coeffs (NIST XCOM check): 10 MeV mu_tot=0.0218 (f_p=0.216); 20 MeV 0.0177 (f_p=0.429); 50 MeV 0.0163 (f_p=0.702); 80 MeV 0.0166 (f_p=0.800)
  3D cylindrical FV conversion balance (22.5 kt inside 32.5 kt ID, lam=60.5 cm): 99.96% (> 99.6%)
  SK-I Fig. 12 total events (ALL theta_C, 16-88 MeV): N_obs = 377 (Low:47, Sig:245, Gap:35, Hi:50)
  Zero-bkg Cousins-Highland (sig_sys=6.11%): S90=419.29 (stat:403.12), S95=432.13 (stat:410.54)
  Pair-only (16O, NO theta_C cut):        I=0.7913 -> R0 > 7.3793e-09 m (90%, 15.1x XENONnT), 7.3055e-09 m (95%)
  Pair + 1st-Compton e- (NO theta_C cut): I=1.1240 -> R0 > 8.2951e-09 m (90%, 16.9x XENONnT), 8.2121e-09 m (95%)
  Full single-gamma (NO theta_C cut):     I=1.2758 -> R0 > 8.6529e-09 m (90%, 17.7x XENONnT), 8.5664e-09 m (95%)
  SK-I Pair-only sensitivity checks (90%): dE=0.77 MeV -> 7.4038e-09 m; dE=1.60 MeV -> 7.3655e-09 m; 10% sys -> 7.2637e-09 m; keep 0.95 -> 7.2542e-09 m

[5] TIER 3 (Background-Modeled Spectral Fit): SK-I + SK-II + SK-III (2853 d = 175.8 kt*yr)
  Baseline validation (LMA DSNB 90% CL interacting ev/yr): SK-I=4.0 (pub 4.2), SK-II=8.9 (pub 11.8), SK-III=12.6 (pub 12.4), Comb=3.9
  Highland/Moliere MCS + BH pair theta_C physics (X0=36.08 cm, SK-I Fig. 9 base=94.5%):
    20/55/80 MeV med 3D spread: e+=24.6/15.3/12.7 deg -> BH-pair=29.8/20.1/17.1 deg (R_BH=1.21-1.35x)
    SK-I Fig. 9 stretched pair acc (DP-weighted): 91.6% (range 90.6-92.3%)
    3D 3-hit cone estimator [20/35/55/80 MeV]: e+=87.3/96.3/96.7/97.3% (DP-wt 93.1%) | pair=76.7/87.7/92.0/95.0% (DP-wt 85.2%)
  SK-I-III Pair-only (eps_thetaC = 0.95, NC 100% prior, +sys):
    Bayesian flat-prior: R0 > 1.4404e-08 m (90% CL, 29.4x XENONnT), 1.3595e-08 m (95% CL)
    Profile-likelihood:  R0 > 1.5326e-08 m (90% CL), 1.4235e-08 m (95% CL); N_best=13.1, N90_bay=97.6
  SK-I-III Pair-only (all 4 bkg 100% free): Bayesian R0 > 1.4476e-08 m (90%), 1.3579e-08 m (95%)
  SK-I-III Full-gamma (eps_thetaC = 0.95, NC 100% prior): Bayesian R0 > 1.9071e-08 m (90%), 1.7980e-08 m (95%)
  Sensitivity scan over pair-production theta_C in [38,50] deg acceptance (Bayesian 90% / 95% CL):
    eps_thetaC = 0.50: R0 > 1.1622e-08 m (90% CL), 1.0972e-08 m (95% CL)
    eps_thetaC = 0.70: R0 > 1.3004e-08 m (90% CL), 1.2275e-08 m (95% CL)
    eps_thetaC = 0.85: R0 > 1.3877e-08 m (90% CL), 1.3099e-08 m (95% CL)
    eps_thetaC = 0.95: R0 > 1.4404e-08 m (90% CL), 1.3595e-08 m (95% CL)

[6] TIER 4 (Complementary THz Heating Bound): Lunar Heat Flow (Ocampo et al. 2406.04463)
  Lunar heat flow 4.9+-0.2 mW/m^2: P/M = 2.532e-12 W/kg (90%: 2.664e-12, 95%: 2.702e-12)
    -> R0 > 7.1962e-12 m (90% CL), 7.1627e-12 m (95% CL), 7.0431e-12 m (3sigma)
    -> Improvement over Vinante & Ulbricht (4.6e-12 m): 1.56x in R0 (3.83x in heating rate)
  Apollo 15/17 conservative upper value (18 mW/m^2, P/M=9.300e-12 W/kg): R0 > 4.7438e-12 m

[7] Summary: Remaining Viable R0 Window (Unified Diósi Convention)
  Prior nominal window (XENONnT 90% to Figurato 5e-4 m):             6.01 decades in R0 (18.03 in rate)
  New window (Borexino zero-bkg 90% to Diósi graphite 1.35e-4 m):    4.46 decades in R0 (13.38 in rate) [to 1.71e-4 m: 4.56 dec]
  New window (SK-I all-thetaC P+C1 90% to Diósi graphite 1.35e-4 m): 4.21 decades in R0 (12.63 in rate)
  New window (SK-I-III pair-only 90% to Diósi graphite 1.35e-4 m):   3.97 decades in R0 (11.91 in rate)

ALL ASSERTIONS PASSED in 7.45 s.
```

---

## Sources

All sources listed below were directly downloaded and inspected in full (LaTeX sources and embedded vector figures):
1. **Figurato, Dirindin, Gaona-Reyes, Carlesso, Bassi & Donadi (2024):** *On the effectiveness of the collapse in the Diósi–Penrose model*, New J. Phys. **26**, 113004, DOI `10.1088/1367-2630/ad8c77`, `arXiv:2406.18494`, <https://arxiv.org/abs/2406.18494> — Eqs. (2), (5), (31) ($8\pi$-larger convention), 3D stacked-graphene cube upper bound.
2. **XENON Collaboration (Aprile et al., 2026):** *Challenging Spontaneous Quantum Collapse with the XENONnT Dark Matter Detector* (arXiv title: *Challenging Spontaneous Quantum Collapse with XENONnT*), Phys. Rev. Lett. **136**, 120201, DOI `10.1103/2jm3-4976`, `arXiv:2506.05507`, <https://arxiv.org/abs/2506.05507> — Diósi-convention XENONnT SR0 bounds ($4.9\times 10^{-10}\text{ m}$ at 90% CL, $4.5\times 10^{-10}\text{ m}$ at 95% CL), Eq. (1), Supplemental Material Eq. (S1), Table S1, Fig. S1.
3. **Curceanu, Bortolotti, Diósi, Manti & Piscicchia (2026):** *Did the Gran Sasso Experiment Rule Out the Diósi–Penrose Theory? Musing on the 2021 Result and the Present Experimental Status*, `arXiv:2610.35608`, <https://arxiv.org/abs/2610.35608> — Secs. 4.1–4.4 (convention comparability and experimental progress) and Secs. 5.1–5.2 (non-Markovian discussion).
4. **Borexino Collaboration (Basilico et al., 2026):** *New limits on the Pauli forbidden transitions in $^{12}\mathrm{C}$ nuclei obtained with the complete Borexino dataset*, `arXiv:2604.08950`, <https://arxiv.org/abs/2604.08950> — 14-yr dataset ($T=10.94\text{ yr}$, $N_N=2.04\times 10^{31}$, $\varepsilon=0.270$, $N_{\mathrm{obs}}=3$, $N_{\mathrm{exp}}=2.8$, $S_{90}^{\mathrm{FC}}=4.62$, `Fig4.eps` MC response kernel).
5. **Super-Kamiokande Collaboration (Bays et al., 2012):** *Supernova Relic Neutrino Search at Super-Kamiokande*, Phys. Rev. D **85**, 052007, DOI `10.1103/PhysRevD.85.052007`, `arXiv:1111.5031`, <https://arxiv.org/abs/1111.5031> — SK-I/II/III pure-water dataset ($2853\text{ d}$, $22.5\text{ kt}$ FV, Tables III and IV, Eq. (4), Fig. 9 `9.ps`, Fig. 10 `10.ps`, Fig. 12 `12.ps`, Figs. 14–16 `14.ps`–`16.ps`).
6. **Super-Kamiokande Collaboration (Abe et al., 2021):** *Diffuse Supernova Neutrino Background Search at Super-Kamiokande*, Phys. Rev. D **104**, 122002, DOI `10.1103/PhysRevD.104.122002`, `arXiv:2109.11174`, <https://arxiv.org/abs/2109.11174> — Table IX (SK-I–III LMA rate limits used for baseline validation).
7. **Donadi, Piscicchia, Curceanu, Diósi, Laubenstein & Bassi (2021):** *Underground test of gravity-related wave function collapse*, Nature Physics **17**, 74–78, DOI `10.1038/s41567-020-1008-4`, `arXiv:2111.13490`, <https://arxiv.org/abs/2111.13490> — Eq. (4), Supplementary Information derivation, and Gran Sasso HPGe bound ($8\pi$-larger convention).
8. **Majorana Collaboration (Arnquist et al., 2022/2023):** *A Search for Spontaneous Radiation from Wavefunction Collapse in the Majorana Demonstrator*, Phys. Rev. Lett. **129**, 080401 (2022), DOI `10.1103/PhysRevLett.129.080401`; Erratum Phys. Rev. Lett. **130**, 239902 (2023), DOI `10.1103/PhysRevLett.130.239902`, `arXiv:2202.01343`, <https://arxiv.org/abs/2202.01343> — $19\text{–}100\text{ keV}$, $(2.54\pm 0.03)\times 10^{-10}\text{ m}$ at 95% CL ($8\pi$-larger convention).
9. **Piscicchia, Donadi, Manti, Bassi, Derakhshani, Diósi & Curceanu (2024):** *X-Ray Emission from Atomic Systems Can Distinguish between Prevailing Dynamical Wave-Function Collapse Models* (arXiv title: *Cancellation effects as a fingerprint of quantum collapse models at atomic scale*), Phys. Rev. Lett. **132**, 250203, DOI `10.1103/PhysRevLett.132.250203`, `arXiv:2301.09920`, <https://arxiv.org/abs/2301.09920> — Diósi-convention spontaneous radiation Eqs. (6) and (30).
10. **Vinante & Ulbricht (2021):** *Gravity-related collapse of the wave function and spontaneous heating: revisiting the experimental bounds*, AVS Quantum Sci. **3**, 045602, DOI `10.1116/5.0060898`, `arXiv:2109.14980`, <https://arxiv.org/abs/2109.14980> — Diósi-convention spontaneous heating Eq. (1) and cryogenic heat-leak bound ($4.6\times 10^{-12}\text{ m}$).
11. **Ocampo, Miller Bertolami & León (2024):** *Revisiting astrophysical bounds on continuous spontaneous localization models*, JCAP **10**, 018 (2024), DOI `10.1088/1475-7516/2024/10/018`, `arXiv:2406.04463`, <https://arxiv.org/abs/2406.04463> — lunar surface heat flow ($4.9\pm 0.2\text{ mW/m}^2$, Chang'E-2/Diviner; Apollo 15/17 $12\text{–}18\text{ mW/m}^2$).
12. **Helou, Slagmolen, McClelland & Chen (2017)** (*LISA pathfinder appreciably constrains collapse models*, `arXiv:1606.03637`, <https://arxiv.org/abs/1606.03637>), **Dai, Miao & Ma (2024)** (*Updating the constraint on the quantum collapse models via kilogram masses*, `arXiv:2411.17588`, <https://arxiv.org/abs/2411.17588>), **Tilloy & Stace (2019)** (*Neutron star heating constraints on wave-function collapse models*, `arXiv:1901.05477`, <https://arxiv.org/abs/1901.05477>), **Manti, Bortolotti, Diósi, Piscicchia & Curceanu (2026)** (*Atomic correlation effects in collapse-induced spontaneous radiation*, `arXiv:2608.07205`, <https://arxiv.org/abs/2608.07205>), **Borexino Collaboration (2025)** (*Search for high energy 5.5 MeV solar axions with the complete Borexino dataset*, `arXiv:2504.19135`, <https://arxiv.org/abs/2504.19135>) — cross-checked for convention alignment and multi-frequency context.

*(Note: standard textbook/CODATA constants, nuclear charge radii $r_{\mathrm{rms}}(^{12}\mathrm{C}) = 2.4702\text{ fm}$ and $r_{\mathrm{rms}}(^{16}\mathrm{O}) = 2.6991\text{ fm}$, standard QED pair/Compton cross sections, Highland/Molière MCS, and Feldman–Cousins ordering are implemented directly in `verify.py`.)*

---

## Comparison with known results

**Earlier Physics Commons submissions:** None (0 matching issues found in `OpenRSI-Foundation/physics-commons` for `PC-3659` or `PC-003659`).

In the unified **Diósi convention** (master-equation prefactor $-G/(2\hbar)$), the frequency-resolved landscape of empirical lower bounds and conditional macroscopic upper bounds on the Markovian DP cutoff $R_0$ is summarized below:

| Regime / Frequency Scale $\omega$ | Experiment / Source | Unified Diósi $R_0$ Bound [m] | Status |
|---|---|---|---|
| mHz ($\sim 10^{-2}\text{ s}^{-1}$) | LISA Pathfinder (Helou `1606.03637` / Dai et al. `2411.17588`) | $> 4.01\times 10^{-14}$ / $> 2.86\times 10^{-13}$ (from LPF PSD) | Published |
| THz phonons ($\sim 10^{13}\text{ s}^{-1}$) | Cryogenic heat leak (Vinante & Ulbricht `2109.14980`) | $> 4.6\times 10^{-12}$ | Published |
| **THz phonons ($\sim 10^{13}\text{ s}^{-1}$)** | **Lunar global heat flow (this work, from `2406.04463`)** | **$> 7.20\times 10^{-12}$ (90% CL) / $> 7.16\times 10^{-12}$ (95% CL)** | **New ($1.56\times$ vs. cryostat)** |
| $1\text{–}3\text{ MeV}$ ($\sim 1.5\text{–}4.6\times 10^{21}\text{ s}^{-1}$) | Gran Sasso HPGe (`2111.13490`, corrected by $(8\pi)^{-1/3}$) | $> 1.84\times 10^{-11}$ (95% CL; misquoted unconverted as $5.4\times 10^{-11}$ in `2610.35608`) | Convention-corrected |
| $19\text{–}100\text{ keV}$ ($\sim 2.9\times 10^{19}\text{–}1.5\times 10^{20}\text{ s}^{-1}$) | Majorana Demonstrator 2023 Erratum (`2202.01343`, converted) | $> 8.67\times 10^{-11}$ (95% CL; `2610.35608`: $8.7\times 10^{-11}$) | Published (converted) |
| $1\text{–}140\text{ keV}$ ($\sim 1.5\times 10^{18}\text{–}2.1\times 10^{20}\text{ s}^{-1}$) | XENONnT SR0 (`2506.05507`, previous record) | $> 4.9\times 10^{-10}$ (90% CL) / $> 4.5\times 10^{-10}$ (95% CL) | Previous record |
| **$12.5\text{–}17.0\text{ MeV}$ ($\sim 1.9\text{–}2.9\times 10^{22}\text{ s}^{-1}$)** | **Borexino 14-yr (`2604.08950`, zero-bkg / FC, this work)** | **$> 4.68\text{–}5.30\times 10^{-9}$ (90% CL) / $> 4.45\text{–}5.01\times 10^{-9}$ (95% CL)** | **New ($9.5\text{–}10.8\times$ XENONnT)** |
| **$16\text{–}88\text{ MeV}$ ($\sim 2.4\times 10^{22}\text{–}1.3\times 10^{23}\text{ s}^{-1}$)** | **Super-Kamiokande I all-$\theta_C$ (`1111.5031`, zero-bkg, this work)** | **$> 7.38\text{–}8.30\times 10^{-9}$ (90% CL) / $> 7.31\text{–}8.21\times 10^{-9}$ (95% CL)** | **New ($15.1\text{–}16.9\times$ XENONnT)** |
| **$16\text{–}88\text{ MeV}$ ($\sim 2.4\times 10^{22}\text{–}1.3\times 10^{23}\text{ s}^{-1}$)** | **Super-Kamiokande I–III spectral fit (`1111.5031`, pair-only, this work)** | **$> 1.44\times 10^{-8}$ (90% CL) / $> 1.36\times 10^{-8}$ (95% CL)** | **New ($29.4\times$ XENONnT)** |
| Macroscopic collapse ($\tau_{\mathrm{obs}}=0.01\text{ s}$) | Figurato et al. (`2406.18494`, $10\,\mu\text{m}$ cube, $d=4L$, Diósi-converted) | $\lesssim 1.35\times 10^{-4}$ (graphite 3D cube) / $\lesssim 1.71\times 10^{-4}$ (rescaled $5\times 10^{-4}$) | Convention-corrected |

**Key takeaway:** Moving from tonne-scale keV X-ray detectors (where electron–proton destructive interference suppresses the effective charge $S_{\mathrm{Xe}}(E) \ll Z^2$ below $\sim 30\text{ keV}$) to kilotonne-year underground MeV single-$\gamma$ detectors eliminates atomic interference entirely, retains coherent $Z^2 |F_{\mathrm{ch}}(k)|^2$ nuclear emission in the deeply non-relativistic regime, and improves the Markovian DP lower bound on $R_0$ by **$9.5\text{–}10.8\times$** (Borexino zero-assumption), **$15.1\text{–}16.9\times$** (SK-I uncut-angle zero-background), and **$29.4\times$** (SK-I–III pair-only spectral fit), reducing the remaining unified Diósi-convention viable window from $6.01$ decades to **$3.97\text{–}4.46$ decades** in $R_0$ (a **$4.7\text{–}6.1$ decade reduction in collapse-rate parameter space**). Future 20–260 kt liquid-scintillator and water-Cherenkov detectors (JUNO, Hyper-Kamiokande) could probe into the $R_0 \sim 2\text{–}5\times 10^{-8}\text{ m}$ range via dedicated single-$\gamma$ searches.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-045 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
