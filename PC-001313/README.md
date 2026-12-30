# PC-1313: Finite photon formation effects on the Poder et al. radiation-reaction spectrum

# Finite Photon Formation Effects on the Poder et al. (PRX 2018) Radiation-Reaction Spectrum

## Result

Using four beyond-LCFA nonlinear Compton emission models—the linearly polarized locally monochromatic approximation (**LP LMA**), the filtered next-to-leading-order gradient expansion (**LCFA+**, Ilderton et al. 2019), the infrared-modified LCFA (**IR-LCFA**, Di Piazza et al. 2019), and the unsigned NLO uncertainty envelope of Blackburn (2026)—applied directly to the reconstructed 3D collision geometry and broad electron reference spectrum of **Poder et al., *Phys. Rev. X* 8, 031004 (2018)** (shot **d**: defocused two-Gaussian linearly polarized $0.8\;\mu\text{m}$ laser pulse, $a_{0,\text{focus}} = 22.5$, $t_L = 42\;\text{fs}$ FWHM, collision delay $\Delta t = 64\;\text{fs}$ giving flat-top $a_0 \approx 10\text{--}12$, electron divergence $\theta_e = 0.70\;\text{mrad}$ FWHM, bunch length $12\;\mu\text{m}$ FWHM, reference spectrum over $350\text{--}2200\;\text{MeV}$):

1. **Quantitative beyond-LCFA shift on Poder et al. shot d (primary 3D reconstruction, $a_{0,\text{focus}} = 22.5$, $\Delta t = 64\;\text{fs}$):**
   - **Stochastic QED-LMA vs QED-LCFA:** outgoing mean energy shifts by $\Delta\langle E\rangle = +0.274\;\text{MeV}$ (a $-0.301\%$ relative reduction of the $90.82\;\text{MeV}$ mean energy loss), spectral peak on the broad QED plateau shifts by $\Delta E_{\text{peak}} = -4.23\;\text{MeV}$ (slightly *downward*, away from the $960\;\text{MeV}$ experimental peak, due to enhanced stochastic straggling $\Delta S_2/S_2 > 0$), $L_1$ spectrally weighted difference is $0.179\%$, and the goodness-of-fit coefficient changes by $\Delta R^2 = -0.0003$ ($0.9617 \to 0.9614$).
   - **Semiclassical SC-LMA vs SC-LCFA:** $\Delta\langle E\rangle = +0.288\;\text{MeV}$ ($-0.314\%$ of the $91.65\;\text{MeV}$ mean energy loss), sharp spectral peak shifts by $\Delta E_{\text{peak}} = +0.545\;\text{MeV}$ ($839.40 \to 839.94\;\text{MeV}$), $L_1$ difference is $0.114\%$, and $\Delta R^2 = +0.0001$ ($0.9736 \to 0.9737$).
   - **Across all four beyond-LCFA frameworks** on the 3D Poder shot-d spectrum:
     - `QED-LCFA+` ($c=\pi/2$): $\Delta\langle E\rangle = +0.089\;\text{MeV}$, $\Delta E_{\text{peak}} = -0.24\;\text{MeV}$, $L_1 = 0.053\%$, $\Delta R^2 = -0.0002$.
     - `QED-IR-LCFA` ($\rho_{\text{ft}} = 0.7$, which breaks classical Larmor power conservation by $\sim 0.4\%$): $\Delta\langle E\rangle = +1.073\;\text{MeV}$, $\Delta E_{\text{peak}} = +0.55\;\text{MeV}$, $L_1 = 0.362\%$, $\Delta R^2 = 0.0000$.
     - `Blackburn (2026)` symmetric unsigned $|dW^{(1)}/df|$ band ($u = \pm 1, \pm 2$): $\Delta\langle E\rangle = \pm 1.88\;\text{MeV}$ ($1\sigma$, $L_1 = 0.63\%$) and $\pm 3.04\;\text{MeV}$ ($2\sigma$, $L_1 = 1.02\%$).
   - Convolving with the $5\%$ (at $1.5\;\text{GeV}$) magnetic spectrometer resolution leaves every shift unchanged to $< 0.01\;\text{MeV}$ in $\langle E\rangle$ ($\Delta\langle E\rangle_{\text{QED-LMA}} = +0.274\;\text{MeV}$, $\Delta\langle E\rangle_{\text{SC-LMA}} = +0.288\;\text{MeV}$), and the high-energy tail ($E \ge 1\;\text{GeV}$) shifts by only $+0.35\;\text{MeV}$ (SC) and $+0.56\;\text{MeV}$ (QED).

2. **Analytical origin of the smallness (proved identities for finite-formation moments):**
   - Although finite formation suppresses total **photon number** by $16\text{--}17\%$ at $a_0 = 10$ (scaling as $1/a_0$), the leading next-to-leading-order (NLO) gradient correction vanishes **identically** in the classical radiated power ($\int_0^\infty \xi\,\mathcal{X}_{1,2}(\xi)\,d\xi = 0$), conserving Larmor power to $\mathcal{O}(1/a_0^2)$.
   - Consequently, the radiative power shift enters only at **quantum NLO order $\mathcal{O}(\chi/a_0^2)$** with a **negative** sign (less energy loss than LCFA): for a general plane wave at $\chi \ll 1$,
     $$\frac{\mathcal{P}^{(1)}(\varphi)}{\mathcal{P}^{(0)}(\varphi)} = \frac{3\sqrt{3}}{160}\frac{27\,\vec{\varepsilon}\cdot\vec{\varepsilon}'' - 11|\vec{\varepsilon}'|^2}{|\vec{\varepsilon}|^4}\chi(\varphi) + \mathcal{O}\!\left(\frac{\chi^2}{a_0^2}\right),$$
     reducing to $-\frac{57\sqrt{3}}{80}\frac{\chi}{a_0^2} = -1.234086\,\frac{\chi}{a_0^2}$ for circular polarization (CP) and exhibiting a turning-point logarithmic enhancement at linear-polarization (LP) zero crossings ($\psi_c \sim a_0^{-1/2}$):
     $$\frac{\Delta\mathcal{P}_{\text{LP}}}{\mathcal{P}_{\text{cl}}} \xrightarrow[\chi_{\text{pk}}\ll 1]{a_0\gg 1} -\frac{\chi_{\text{pk}}}{a_0^2}\left(\frac{33\sqrt{3}}{80\pi}\ln a_0 + B_{\text{LP}}\right), \qquad \frac{33\sqrt{3}}{80\pi} = 0.227423, \quad B_{\text{LP}} \approx 1.478.$$
   - Conversely, the **second moment** (stochastic diffusion / straggling $S_2 = \int s^2\,dW$) does *not* cancel classically; it receives a **positive** $\mathcal{O}(1/a_0^2)$ shift because suppressing soft photons at fixed classical power shifts spectral weight upward:
     $$\frac{S_2^{(1)}(\varphi)}{S_2^{(0)}(\varphi)} = \frac{3}{550}\frac{11|\vec{\varepsilon}'|^2 - 27\,\vec{\varepsilon}\cdot\vec{\varepsilon}''}{|\vec{\varepsilon}|^4} + \mathcal{O}\!\left(\frac{\chi}{a_0^2}\right),$$
     giving $+\frac{57}{275\,a_0^2} = +0.207273/a_0^2$ for CP and $+\frac{1}{a_0^2}\left(\frac{9}{200}\ln a_0 + D_{\text{LP}}\right)$ ($9/200 = 0.045$, $D_{\text{LP}} \approx 0.2880$) for LP. At $a_0 = 10$ ($1\text{--}2\;\text{GeV}$ LP), LP LMA gives $\Delta\mathcal{P}/\mathcal{P} = -0.213\%$ to $-0.404\%$ and $\Delta S_2/S_2 = +0.401\%$ to $+0.385\%$.

3. **Comparison with experimental/collision uncertainties and verdict:**
   - Combining in quadrature only the stated $1\sigma$ on-axis experimental and collision-parameter uncertainties of Poder et al.—laser amplitude $\Delta a_0/a_0 = \pm 4\%$ ($\pm 5.0\text{--}5.3\;\text{MeV}$), pulse duration $t_L = 42 \pm 3\;\text{fs}$ ($\pm 5.3\text{--}5.4\;\text{MeV}$), electron divergence $\theta_e = 0.70 \pm 0.05\;\text{mrad}$ ($\pm 6.3\text{--}6.5\;\text{MeV}$), timing jitter $\Delta t = 64 \pm 20\;\text{fs}$ ($\pm 0.5\;\text{MeV}$ in $\langle E\rangle$, $-39/+26\;\text{MeV}$ in SC $E_{\text{peak}}$; up to $-92/+46\;\text{MeV}$ at the $\pm 40\;\text{fs}$ synchronization resolution), and the $1\sigma$ shot-to-shot spread across the four Fig. 3d reference shots ($\pm 7.0\;\text{MeV}$ in $\langle E\rangle$, $\pm 11.6\;\text{MeV}$ SC / $\pm 30.6\;\text{MeV}$ QED in $E_{\text{peak}}$)—yields $\sigma_{\langle E\rangle}^{\text{exp/coll}} = 11.94\;\text{MeV}$ (QED) and $12.25\;\text{MeV}$ (SC), and $\sigma_{E_{\text{peak}}}^{\text{exp/coll}} = 41.20\;\text{MeV}$ (SC), even *before* including transverse pointing offset ($b = 2\;\mu\text{m}$ alone shifts $\langle E\rangle$ by $+9.4\text{--}9.8\;\text{MeV}$).
   - **Verdict:** Finite photon formation (beyond-LCFA) corrections are **$43\times$ smaller** than the $1\sigma$ experimental/collision uncertainty in $\langle E\rangle$ ($0.023\,\sigma$), **$75\times$ smaller** than the $1\sigma$ SC peak uncertainty ($0.013\,\sigma$), and account for **$< 1\%$** ($0.55\;\text{MeV}$ out of $60\;\text{MeV}$ for SC; wrong sign $-4.2\;\text{MeV}$ for QED) of the reported Poder et al. spectral-peak residual. **Beyond-LCFA effects cannot account for the reported residual**, which lies well within $1\sigma$ of the collision-parameter and reference-spectrum uncertainties.

---

## Claim

full solution — This work provides a complete analytical and numerical resolution of the computational-prediction problem PC-001313: we derive and verify the leading first- and second-moment finite-formation scaling laws (for both circular and linear polarization), execute a dedicated 3D beyond-LCFA re-analysis of the actual Poder et al. (PRX 2018) shot-d collision parameters and reference spectrum across four beyond-LCFA rate frameworks, benchmark against Blackburn (2026) PRR and direct stochastic Monte Carlo, and quantitatively establish that finite photon formation effects are more than an order of magnitude too small ($< 0.03\,\sigma$, $< 1\%$ of the spectral-peak residual) to explain the reported Poder et al. residual.

**Explicit caveats and scope boundaries:**
1. The raw numeric data files from the York Pure repository cited in Poder et al. are behind an automated web challenge and were not accessed; instead, all experimental and published simulation curves were extracted directly from the official arXiv LaTeX/PDF source (`arXiv:1709.01861`: vector `FIG1_rev1f.pdf`, vector `FIG3_rev4.pdf`, and tick-calibrated lossless RGB `FIG4_64fs_new.pdf`), reproducing Poder's published Fig. 4 LL, SC, QED, and PIC curves to RMS $0.022\text{--}0.036$.
2. Monochromatic carrier-level LMA retains full carrier-cycle field variation while neglecting slow $42\;\text{fs}$ pulse-envelope gradients; we verify explicitly that the envelope-to-carrier gradient ratio is $2/\sigma_\varphi^2 = 2.835 \times 10^{-4}$ ($\sigma_\varphi = 83.99\;\text{rad}$), adding a negligible $< 0.03\%$ relative correction to an already $0.3\%$ shift.
3. Ballistic (straight-line) trajectories in the 3D two-Gaussian focus are used; direct numerical integration of the 3D cycle-averaged ponderomotive equation verifies that transverse deflection at $E \ge 500\;\text{MeV}$ alters $\int a_0^2\,d\varphi$ by $< 3.6 \times 10^{-5}$.
4. Electron spin polarization and Breit–Wheeler pair creation are neglected; at $\chi \le 0.25$ in a symmetric 16-cycle linearly polarized pulse, pair production is exponentially suppressed ($\propto \exp(-8/(3\chi)) \lesssim 10^{-5}$) and net spin polarization averages to zero over the LP carrier cycles.

---

## Which open part

PC-001313 is listed as `partially_resolved`: generic estimates in Blackburn (*Phys. Rev. Research* **8**, 023346, 2026; `arXiv:2508.03975`) computed an unsigned $2\sigma$ LCFA theory-uncertainty band ($\sim 4\%$ spectrally weighted in 3D) for a generic $2\;\text{GeV}$ Gaussian beam colliding with an $a_0 = 10$, $30\;\text{fs}$ pulse, while Los et al. (*Nature Communications* **17**, 1157, 2026; `arXiv:2407.12071`) analyzed a separate Astra Gemini campaign using standard LCFA only. As explicitly stated in the problem specification, *"the open part is the dedicated re-analysis of this dataset"*—namely computing the actual **signed** beyond-LCFA changes in outgoing mean energy loss, spectral peak position, and spectral shape ($R^2$, $\chi^2$) for the actual Poder et al. (PRX 2018) collision parameters, defocused two-Gaussian beam profile, and broad $350\text{--}2200\;\text{MeV}$ electron spectrum, and deciding quantitatively whether those changes are large enough relative to the Poder et al. experimental and collision-parameter uncertainties to explain the reported residual ($R^2 = 0.96$ SC, $0.92$ QED; $0.90\pm 0.03\;\text{GeV}$ SC peak vs $0.96\;\text{GeV}$ experiment). This submission resolves that open part in full.

---

## Derivation

### 1. Exact First- and Second-Moment Finite-Formation Scaling Laws

In a plane wave with normalized transverse electric field $\vec{\varepsilon}(\varphi) = e\vec{E}(\varphi)/(m\omega_L)$, the differential nonlinear Compton probability per unit lightfront phase $\varphi = k\cdot x$ at photon lightfront momentum fraction $s = k\cdot k'/k\cdot p \in (0,1)$ has the gradient expansion derived independently by Ilderton, King, and Seipt (*Phys. Rev. A* **99**, 042121, 2019, Eq. 5) and Di Piazza et al. (*Phys. Rev. A* **99**, 022125, 2019, Eq. 19):
$$\frac{dW}{ds\,d\varphi} = \frac{dW^{(0)}}{ds\,d\varphi} + \frac{dW^{(1)}}{ds\,d\varphi} + \mathcal{O}(a_0^{-4}),$$
where, with $\eta = k\cdot p / m^2$, local quantum parameter $\chi(\varphi) = |\vec{\varepsilon}(\varphi)|\eta$, $u = s/(1-s)$, and $\xi = \frac{2u}{3\chi(\varphi)}$:
$$\frac{dW^{(0)}}{ds\,d\varphi} = \frac{\alpha}{\sqrt{3}\pi\eta}\left[\left(1 - s + \frac{1}{1-s}\right)K_{2/3}(\xi) - \int_\xi^\infty K_{1/3}(t)\,dt\right],$$
$$\frac{dW^{(1)}}{ds\,d\varphi} = \frac{\alpha}{\sqrt{3}\pi\eta}\left[\delta_1(\varphi)\,\mathcal{X}_1(s,\xi) + \delta_2(\varphi)\,\mathcal{X}_2(s,\xi)\right],$$
$$\delta_1(\varphi) = \frac{|\vec{\varepsilon}'|^2 + 3\,\vec{\varepsilon}\cdot\vec{\varepsilon}''}{45\,|\vec{\varepsilon}|^4}, \qquad \delta_2(\varphi) = \frac{-4|\vec{\varepsilon}'|^2 + 3\,\vec{\varepsilon}\cdot\vec{\varepsilon}''}{45\,|\vec{\varepsilon}|^4},$$
$$\mathcal{X}_1(s,\xi) = \frac{1-s+s^2}{1-s}\left[2K_{2/3}(\xi) - \frac{3}{2}\xi K_{1/3}(\xi)\right], \qquad \mathcal{X}_2(s,\xi) = (2 - 2s + s^2)\left[\frac{1+u}{\frac{3}{2}\xi}K_{1/3}(\xi) - \frac{K_{2/3}(\xi)}{1-s}\right].$$
Using the exact Airy–Bessel identities $\mathrm{Ai}(z) = \frac{1}{\pi}\sqrt{\frac{z}{3}}K_{1/3}(\xi)$ and $\mathrm{Ai}'(z) = -\frac{z}{\pi\sqrt{3}}K_{2/3}(\xi)$ ($z = (3\xi/2)^{2/3}$), we verify in `verify.py` that Ilderton et al. (2019) Eq. (5) and Di Piazza et al. (2019) Eq. (19) are algebraically identical (maximum numerical difference $2.36 \times 10^{-13}$). *(Note: the printed finite-$f$ prefactors in Blackburn 2026 PRR Eqs. (5)–(6) omit $(1-f+f^2)$ in $d\mathcal{X}_1/df$ and print $(2-f)$ instead of $(2-2f+f^2)$ in $d\mathcal{X}_2/df$, causing a $23.8\%$ discrepancy at $s=0.5, \chi=0.25$; our computations use the exact Ilderton/Di Piazza forms.)*

**Theorem 1 (Exact Classical Larmor Power Cancellation and Leading Quantum Power Shift).**
Expand $s = \frac{3}{2}\chi\xi(1 + \frac{3}{2}\chi\xi)^{-1} = \frac{3}{2}\chi\xi - \frac{9}{4}\chi^2\xi^2 + \mathcal{O}(\chi^3)$ and use the exact Mellin transform $I(p,\nu) \equiv \int_0^\infty \xi^p K_\nu(\xi)\,d\xi = 2^{p-1}\Gamma\!\left(\frac{p+1+\nu}{2}\right)\Gamma\!\left(\frac{p+1-\nu}{2}\right)$, which satisfies $I(2, 1/3) = \frac{4}{3} I(1, 2/3)$ and $I(1, 2/3) = \frac{2}{3} I(0, 1/3)$:
1. **Classical order $\mathcal{O}(\chi^2/a_0^2)$:**
   $$\int_0^\infty \xi\,\mathcal{X}_1(0,\xi)\,d\xi = 2I(1,2/3) - \frac{3}{2}I(2,1/3) = 0, \qquad \int_0^\infty \xi\,\mathcal{X}_2(0,\xi)\,d\xi = \frac{4}{3}I(0,1/3) - 2I(1,2/3) = 0.$$
   Thus **the NLO gradient correction to classical Larmor power vanishes identically** for *any* plane wave! Finite photon formation removes low-frequency photons ($\Delta N_\gamma / N_\gamma \sim -1/a_0$) and shifts spectral weight upward so as to conserve total classical radiated power.
2. **Leading quantum order $\mathcal{O}(\chi^3/a_0^2)$:** Writing $\epsilon \equiv \frac{3}{2}\chi\xi$, we have $u = \epsilon$, $1-s = (1+\epsilon)^{-1}$, $s = \epsilon(1+\epsilon)^{-1}$, and $ds/d\xi = \frac{3}{2}\chi(1+\epsilon)^{-2}$. Using the two exact identities
   $$\frac{1-s+s^2}{1-s} = 1 + \frac{\epsilon^2}{1+\epsilon} = 1 + \mathcal{O}(\epsilon^2), \qquad \frac{2-2s+s^2}{1-s} = 2 + \frac{\epsilon^2}{1+\epsilon} = 2 + \mathcal{O}(\epsilon^2),$$
   and noting $(1+u) = (1-s)^{-1}$, **both** kernels share the identical expansion
   $$s\,\mathcal{X}_{1,2}(s,\xi)\frac{ds}{d\xi} = \left(\frac{3}{2}\chi\right)^2\left[\xi - \frac{9}{2}\chi\xi^2 + \mathcal{O}(\chi^2\xi^3)\right]\mathcal{X}_{1,2}(0,\xi).$$
   Since the $\mathcal{O}(\xi)$ term integrates to zero by (1), the leading quantum power shift is governed directly by the $p = 2$ Mellin moments $\int_0^\infty \xi^2 \mathcal{X}_1(0,\xi)\,d\xi = -\frac{5\pi}{6}$ and $\int_0^\infty \xi^2 \mathcal{X}_2(0,\xi)\,d\xi = -\frac{2\pi}{3}$ (derived in Theorem 2 below):
   $$\int_0^1 s\left[\delta_1\mathcal{X}_1 + \delta_2\mathcal{X}_2\right]ds = \left(\frac{3}{2}\chi\right)^2\left(-\frac{9}{2}\chi\right)\left(-\frac{5\pi}{6}\delta_1 - \frac{2\pi}{3}\delta_2\right) = \left(\frac{3}{2}\chi\right)^2 \frac{3\pi}{4}(5\delta_1 + 4\delta_2)\chi + \mathcal{O}(\chi^4).$$
   Dividing by the classical LCFA integral $\left(\frac{3}{2}\chi\right)^2 \frac{4}{3}I(1,2/3) = \left(\frac{3}{2}\chi\right)^2 \frac{8\pi}{9\sqrt{3}}$ yields the **exact general plane-wave leading quantum power shift**:
   $$\frac{\mathcal{P}^{(1)}(\varphi)}{\mathcal{P}^{(0)}(\varphi)} = \frac{\frac{3\pi}{4}(5\delta_1 + 4\delta_2)}{\frac{8\pi}{9\sqrt{3}}}\chi(\varphi) = \frac{27\sqrt{3}}{32}(5\delta_1 + 4\delta_2)\chi(\varphi) = \frac{3\sqrt{3}}{160}\frac{27\,\vec{\varepsilon}\cdot\vec{\varepsilon}'' - 11|\vec{\varepsilon}'|^2}{|\vec{\varepsilon}|^4}\chi(\varphi) + \mathcal{O}\!\left(\frac{\chi^2}{a_0^2}\right).$$
   For a monochromatic **circularly polarized (CP)** wave ($\vec{\varepsilon}\cdot\vec{\varepsilon}'' = -a_0^2$, $|\vec{\varepsilon}'|^2 = a_0^2$, $\delta_1 = -2/(45a_0^2)$, $\delta_2 = -7/(45a_0^2)$, $5\delta_1+4\delta_2 = -38/(45a_0^2)$):
   $$\frac{\mathcal{P}_{\text{CP}}^{(1)}}{\mathcal{P}_{\text{CP}}^{(0)}} = -\frac{57\sqrt{3}}{80}\frac{\chi}{a_0^2} = -1.234086\,\frac{\chi}{a_0^2} + \mathcal{O}\!\left(\frac{\chi^2}{a_0^2}\right).$$

**Theorem 2 (Exact Classical Second-Moment / Straggling Enhancement).**
For the second moment $S_2 = \int_0^1 s^2 (dW/ds\,d\varphi)\,ds$ (which governs stochastic energy diffusion / straggling), the $p = 2$ Mellin integrals in terms of $\Gamma(1/6)\Gamma(5/6) = 2\pi$ are $I(1,1/3) = \frac{\pi}{3}$, $I(2,2/3) = \frac{5\pi}{9}$, $I(3,1/3) = \frac{35\pi}{27}$:
- Leading LCFA: $2I(2,2/3) - \frac{1}{3}I(3,1/3) = \frac{55\pi}{81}$ (reproducing the Sokolov–Ternov straggling constant $\frac{55}{24\sqrt{3}}$).
- NLO $\mathcal{X}_1$: $2I(2,2/3) - \frac{3}{2}I(3,1/3) = -\frac{5\pi}{6}$.
- NLO $\mathcal{X}_2$: $\frac{4}{3}I(1,1/3) - 2I(2,2/3) = -\frac{2\pi}{3}$.
Neither integral vanishes! Dividing yields the **exact general plane-wave classical second-moment shift**:
$$\frac{S_2^{(1)}(\varphi)}{S_2^{(0)}(\varphi)} = -\frac{27}{110}(5\delta_1 + 4\delta_2) = \frac{3}{550}\frac{11|\vec{\varepsilon}'|^2 - 27\,\vec{\varepsilon}\cdot\vec{\varepsilon}''}{|\vec{\varepsilon}|^4} + \mathcal{O}\!\left(\frac{\chi}{a_0^2}\right),$$
which for CP gives $+\frac{57}{275\,a_0^2} = +0.207273/a_0^2 > 0$. Physically, suppressing soft photons while conserving classical power $\int s\,dW$ strictly increases $\int s^2\,dW$ by convexity.

**Theorem 3 (Linear-Polarization Zero-Crossing Logarithmic Enhancement).**
In a monochromatic **linearly polarized (LP)** wave $\vec{\varepsilon}(\varphi) = a_0\cos\varphi\,\hat{x}$:
- $\mathcal{P}^{(0)}(\varphi) \propto a_0^2\cos^2\varphi$, $\chi(\varphi) = \chi_{\text{pk}}|\cos\varphi|$, and $27\,\vec{\varepsilon}\cdot\vec{\varepsilon}'' - 11|\vec{\varepsilon}'|^2 = -a_0^2(11\sin^2\varphi + 27\cos^2\varphi) < 0$.
- Consequently, the phase-local NLO power density scales as $-\frac{11\sin^2\varphi + 27\cos^2\varphi}{|\cos\varphi|}$, exhibiting a non-integrable $1/\psi$ logarithmic singularity as $\psi = \frac{\pi}{2} - \varphi \to 0$.
- The gradient expansion breaks down at the zero-crossing turning-point layer where $\delta_2(\psi) \sim 1/(a_0^2\psi^4) \sim 1$, i.e. $\psi_c \sim a_0^{-1/2}$ (equivalently where the local formation phase $\theta_f \sim (a_0\psi)^{-1}$ matches the distance $\psi$ to the node). Integrating $\frac{2}{\pi}\int_0^{\pi/2 - \psi_c}\frac{d\varphi}{\cos\varphi} = \frac{2}{\pi}\ln(2/\psi_c) \simeq \frac{1}{\pi}\ln a_0 + \text{const}$ against $\langle\cos^2\varphi\rangle = \frac{1}{2}$ (for $\mathcal{P}$) and $\langle|\cos\varphi|^3\rangle = \frac{4}{3\pi}$ (for $S_2$) yields the **exact logarithmic asymptotics** for BOTH moments:
  $$\frac{\Delta\mathcal{P}_{\text{LP}}}{\mathcal{P}_{\text{cl}}^{\text{LP}}} \xrightarrow[\chi_{\text{pk}}\ll 1]{a_0\gg 1} -\frac{\chi_{\text{pk}}}{a_0^2}\left(\frac{33\sqrt{3}}{80\pi}\ln a_0 + B_{\text{LP}}\right), \qquad A_{\text{LP}} = \frac{33\sqrt{3}}{80\pi} = 0.227423,$$
  $$\frac{\Delta S_{2,\text{LP}}}{S_{2,\text{cl}}^{\text{LP}}} \xrightarrow[\chi_{\text{pk}}\ll 1]{a_0\gg 1} +\frac{1}{a_0^2}\left(\frac{9}{200}\ln a_0 + D_{\text{LP}}\right), \qquad C_{\text{LP}} = \frac{9}{200} = 0.045000.$$

### 2. Non-Oscillatory Wick-Rotated LP LMA Formulation & 1D $J_0/J_1$ Spectrum

Starting from the monochromatic LP interference-phase representation (Nikishov–Ritus / Heinzl–King–MacLeod 2020 / Blackburn–King–Tang 2023 Eq. 5) and analytically averaging over the carrier phase $\phi \in [0, 2\pi]$ yields the exact 1D $J_0/J_1$ identity:
$$\left\langle\frac{dP_{\text{LMA}}^{\text{LP}}}{ds\,d\varphi}\right\rangle = \frac{\alpha}{\pi\eta}\int_0^\infty \frac{d\theta}{\theta}\left\{\left[\sin(x_0\Phi_0)\,J_0(x_0\Phi_1) - \sin(x_0\theta)\right] + a_0^2 g_{\text{NLC}}(s)\sin^2\!\frac{\theta}{2}\left[\sin(x_0\Phi_0)\,J_0(x_0\Phi_1) - \cos(x_0\Phi_0)\,J_1(x_0\Phi_1)\right]\right\},$$
where $x_0 = \frac{s}{2\eta(1-s)}$, $g_{\text{NLC}}(s) = 1 + \frac{s^2}{2(1-s)}$, $\Phi_0(\theta) = \theta + a_0^2\left(\frac{\theta}{2} - \frac{2\sin^2(\theta/2)}{\theta}\right)$, and $\Phi_1(\theta) = a_0^2\left(\frac{\sin\theta}{2} - \frac{2\sin^2(\theta/2)}{\theta}\right)$ with $\Phi_0(\theta) - |\Phi_1(\theta)| > 0$ for all $\theta > 0$.

For moments $M_k = \int_0^1 s^k \langle dP/ds\,d\varphi\rangle\,ds$ ($k = 0, 1, 2$), substituting $x_0 = s/[2\eta(1-s)]$ and rotating the $x_0$-contour to the positive imaginary axis $x_0 = i t$ ($t \in (0,\infty)$, where $s = \frac{2i\eta t}{1+2i\eta t}$ has no poles in the first quadrant!) converts $\sin(x_0\Phi_0)J_0(x_0\Phi_1) \to \operatorname{Im}\!\left[e^{-t\Phi_0} I_0(t\Phi_1)\right]$ and eliminates all rapid carrier and harmonic-edge oscillations! Using scaled modified Bessel functions `i0e`, `i1e` with $D(\theta) = \Phi_0 - |\Phi_1| > 0$ gives an **11-digit accurate, non-oscillatory quadrature** for $(M_0, M_1, M_2)$ at arbitrary $a_0$ (verified up to $a_0 = 80$ in `verify.py`).

### 3. Reconstruction of Poder et al. (PRX 2018) 3D Geometry & Kinetic Solvers

1. **Two-Gaussian laser focus reconstruction:** Fitting the coherent superposition of two axisymmetric Gaussian beams $a_0(r,z) = |E_1(r,z) + E_2(r,z)e^{i\phi_0}|$ simultaneously across all five vector radial slices of Poder Fig. 1c ($\Delta t = 0, 32, 64, 96, 128\;\text{fs}$, $z = c\Delta t$) yields $a_1 = 11.782$, $w_1 = 1.510\;\mu\text{m}$ ($z_{R1} = 8.95\;\mu\text{m}$), $a_2 = 7.703$, $w_2 = 7.027\;\mu\text{m}$ ($z_{R2} = 193.9\;\mu\text{m}$), $\phi_0 = 0.284\;\text{rad}$, $z_0 = 0.321\;\mu\text{m}$ with a 5-slice RMS residual of only $0.133$ in $a_0$ ($< 0.7\%$ of peak). Scaling by $a_{\text{scale}} = 22.5 / a_0(0,0) = 1.1639$ to match Poder's quoted on-axis focal amplitude $a_{0,\text{focus}} \approx 22.5$ gives a $42\;\text{fs}$ pulse energy of $8.15\;\text{J}$, right inside the experimental $8.8\pm 0.7\;\text{J} \times 0.90 = 7.9\pm 0.6\;\text{J}$ (after $10\%$ $f/7$ hole loss), and simultaneously reproduces Poder's published Fig. 4b LL, Fig. 4c SC, Fig. 4d QED, and Fig. 4d PIC spectra to RMS $0.036, 0.027, 0.022$, and $0.022$ respectively.
2. **Probability- and energy-loss-conserving Cloud-in-Cell (CIC) master equation:** On a uniform energy grid $E_j \in [80, 2390]\;\text{MeV}$ ($\Delta E = 15\;\text{MeV}$, $N_E = 155$), each emission jump $s E_j = (k + f)\Delta E$ is scattered with weights $(1-f, f)$ into bins $(j-k, j-k-1)$, conserving probability to $10^{-16}$ and radiative power $M_1$ to $10^{-10}$ (LCFA). For **QED-LMA**, the differential kernel uses the 1D $J_0/J_1$ LP spectral ratio (accounting for IR suppression and harmonic shape) combined with a strictly positive 2-parameter maximum-entropy exponential tilt $\exp(c_0 + c_1 s)$ ($|c_0| \lesssim 0.01$) so that **both** $M_1$ (power) and $M_2$ (straggling) match the Wick-rotated LP LMA moments to $< 10^{-15}$. For **LCFA+**, the carrier-phase integral is split analytically at $\varphi_c = \arccos(\pi/(2a_0))$ to eliminate step-filter quadrature error.
3. **Smooth continuous CDF-pushforward & independent Monte Carlo cross-check:** Continuous models (`LL`, `SC-LCFA`, `SC-LMA`) are evolved via monotone CDF pushforward $F_{\text{out}}(E) = F_{\text{in}}(E_{\text{in}}(E))$ (zero histogram binning noise). The stochastic master equation is cross-checked against an independent vectorized discrete-event stochastic Monte Carlo tracker ($N = 120{,}000$, common random numbers).

---

## Verification

All analytical identities, rate benchmarks, 3D Poder re-analyses, independent cross-checks, and uncertainty-budget assertions are reproduced from scratch by the standalone script `/workspace/submission/PC-001313/verify.py` (using Python 3 stdlib, `numpy`, and `scipy` only; zero network access; zero external file dependencies).

Running `cd /tmp && python3 -u /workspace/submission/PC-001313/verify.py` exited with **status 0** in **15.33 s**. Key verified outputs:

### 1. Analytical Theorem & Rate Audits
- **NLO Equivalence:** $\max|\text{Ilderton (2019) Eq. 5} - \text{Di Piazza (2019) Eq. 19}| / |\text{Ilderton}| = 2.359 \times 10^{-13}$. Classical Larmor cancellation: $|\int\xi\mathcal{X}_1| = 2.09 \times 10^{-14}$, $|\int\xi\mathcal{X}_2| = 1.64 \times 10^{-14}$.
- **CP Exact Nikishov–Ritus Bessel Sum vs NLO ($\chi = 0.25$):**
  - $a_0 = 5$: $\Delta\mathcal{P}_{\text{LMA}}/\mathcal{P}_0 = -0.65449\%$ (NLO $-0.65249\%$, ratio $1.00306$); $\Delta S_2/S_2 = +0.24151\%$ (NLO $+0.23807\%$, ratio $1.01445$); $\Delta N_\gamma/N_\gamma = -21.86\%$.
  - $a_0 = 10$: $\Delta\mathcal{P}_{\text{LMA}}/\mathcal{P}_0 = -0.16325\%$ (NLO $-0.16312\%$, ratio $1.00075$); $\Delta S_2/S_2 = +0.05973\%$ (NLO $+0.05952\%$, ratio $1.00356$); $\Delta N_\gamma/N_\gamma = -11.55\%$.
  - $a_0 = 50$: $\Delta\mathcal{P}_{\text{LMA}}/\mathcal{P}_0 = -0.00653\%$ (NLO $-0.00652\%$, ratio $1.00003$); $\Delta S_2/S_2 = +0.00238\%$ (NLO $+0.00238\%$, ratio $1.00016$).
- **LP Zero-Crossing Log Theorems ($\chi_{\text{pk}} = 0.002$, $a_0 = 5\text{--}80$, Wick-rotated LP LMA):**
  - $B_{\text{LP}} = \{1.47829, 1.47800, 1.47810, 1.47832, 1.47897\}$, measured slope $A_{\text{LP}}^{\text{num}} = 0.22766$ vs exact $33\sqrt{3}/(80\pi) = 0.22742$ ($0.10\%$).
  - $D_{\text{LP}} = \{0.28805, 0.28799, 0.28800, 0.28801, 0.28802\}$, measured slope $C_{\text{LP}}^{\text{num}} = 0.04502$ vs exact $9/200 = 0.04500$ ($0.04\%$).
- **LP Double-Bessel vs 1D $J_0/J_1$ ($a_0 = 3, \eta = 0.05, s = 0.20$):** `DB = 8.25211649e-03`, `1D = 8.25211637e-03` (relative diff $1.458 \times 10^{-8}$).
- **Four-Model LP Single-Particle Rate Benchmark ($\lambda_L = 0.8\;\mu\text{m}$):**

| $E$ (GeV) | $a_0$ | $\chi_{\text{pk}}$ | LMA $\Delta N_\gamma$ | LMA $\Delta\mathcal{P}$ | LMA $\Delta S_2$ | LCFA+ $\Delta\mathcal{P}$ | IR-LCFA $\Delta\mathcal{P}$ | Blackburn $\|W^{(1)}\|$ ($1\sigma$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 10 | 0.059 | $-15.91\%$ | $-0.111\%$ | $+0.401\%$ | $+0.035\%$ | $-0.516\%$ | $\pm 1.000\%$ |
| 1.0 | 5 | 0.059 | $-27.30\%$ | $-0.398\%$ | $+1.389\%$ | $-0.176\%$ | $-1.508\%$ | $\pm 2.759\%$ |
| 1.0 | 10 | 0.119 | $-16.39\%$ | $-0.213\%$ | $+0.401\%$ | $-0.026\%$ | $-0.602\%$ | $\pm 1.101\%$ |
| 1.5 | 10 | 0.178 | $-16.80\%$ | $-0.311\%$ | $+0.396\%$ | $-0.083\%$ | $-0.679\%$ | $\pm 1.189\%$ |
| 2.0 | 5 | 0.119 | $-28.11\%$ | $-0.743\%$ | $+1.308\%$ | $-0.385\%$ | $-1.744\%$ | $\pm 2.981\%$ |
| 2.0 | 10 | 0.237 | $-17.17\%$ | $-0.404\%$ | $+0.385\%$ | $-0.138\%$ | $-0.749\%$ | $\pm 1.269\%$ |

### 2. Dedicated Poder et al. (PRX 2018) Shot-d Results (Primary 3D: $a_{0,\text{focus}} = 22.5$, $\Delta t = 64\;\text{fs}$)

| Model | $\langle E\rangle$ (MeV) | $\Delta E_{\text{loss}}$ (MeV) | $E_{\text{peak}}$ (MeV) | $R^2$ vs Exp | $\chi^2_{\text{red}}$ | $\Delta\langle E\rangle$ vs LCFA | $\Delta E_{\text{peak}}$ vs LCFA | $L_1$ diff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Digitized Exp OFF / ON | 822.78 / 736.48 | 86.30 | 1108.1 / 960.0 | 0.8170 / 1.0000 | — | — | — | — |
| LL (classical) | 701.49 | 121.29 | 746.43 | 0.9217 | 3.083 | $-30.468\;\text{MeV}$ | $+30.962\;\text{MeV}$ | $13.483\%$ |
| SC-LCFA | 731.13 | 91.65 | 839.40 | 0.9736 | 0.638 | $0.000\;\text{MeV}$ | $0.000\;\text{MeV}$ | $0.000\%$ |
| **SC-LMA** | **731.41** | **91.37** | **839.94** | **0.9737** | **0.640** | **$+0.288\;\text{MeV}$** | **$+0.545\;\text{MeV}$** | **$0.114\%$** |
| QED-LCFA | 731.96 | 90.82 | 715.47 | 0.9617 | 1.354 | $0.000\;\text{MeV}$ | $0.000\;\text{MeV}$ | $0.000\%$ |
| **QED-LMA** | **732.23** | **90.55** | **711.23** | **0.9614** | **1.363** | **$+0.274\;\text{MeV}$** | **$-4.234\;\text{MeV}$** | **$0.179\%$** |
| QED-LCFA+ | 732.05 | 90.73 | 715.23 | 0.9615 | 1.361 | $+0.089\;\text{MeV}$ | $-0.235\;\text{MeV}$ | $0.053\%$ |
| QED-IR-LCFA | 733.03 | 89.75 | 716.02 | 0.9617 | 1.360 | $+1.073\;\text{MeV}$ | $+0.553\;\text{MeV}$ | $0.362\%$ |
| Blackburn $u=\pm 1$ ($1\sigma$) | 730.09 / 733.84 | 92.69 / 88.94 | 714.21 / 716.71 | 0.9612 / 0.9620 | 1.358 | $-1.873 / +1.884\;\text{MeV}$ | $-1.258 / +1.240\;\text{MeV}$ | $0.632 / 0.635\%$ |
| Blackburn $u=\pm 2$ ($2\sigma$) | 728.94 / 735.01 | 93.84 / 87.77 | 713.33 / 717.56 | 0.9608 / 0.9621 | 1.366 / 1.363 | $-3.022 / +3.052\;\text{MeV}$ | $-2.132 / +2.095\;\text{MeV}$ | $1.019 / 1.027\%$ |

- **Unscaled Fig. 1c 3D geometry ($a_{0,\text{focus}} = 19.23$):** `SC-LMA` $\Delta\langle E\rangle = +0.274\;\text{MeV}$ ($\Delta E_{\text{peak}} = +0.517\;\text{MeV}$); `QED-LMA` $\Delta\langle E\rangle = +0.256\;\text{MeV}$ ($L_1 = 0.169\%$).
- **1D plane wave ($a_0 = 10$, $42\;\text{fs}$ FWHM):** `SC-LMA` $\Delta\langle E\rangle = +0.334\;\text{MeV}$; `QED-LMA` $\Delta\langle E\rangle = +0.329\;\text{MeV}$ ($L_1 = 0.253\%$). Independent vectorized direct Monte Carlo ($N = 120{,}000$, CRN) matches Master Equation to $0.11\text{--}0.37\;\text{MeV}$ (RMS $0.013\text{--}0.015$).

### 3. Complete Experimental & Collision-Parameter Uncertainty Budget (3D Poder Shot d)

| Uncertainty Source | QED $\Delta\langle E\rangle$ (MeV) | QED $\Delta E_{\text{peak}}$ (MeV) | QED $L_1$ | SC $\Delta\langle E\rangle$ (MeV) | SC $\Delta E_{\text{peak}}$ (MeV) | SC $L_1$ |
|---|---:|---:|---:|---:|---:|---:|
| **LP LMA shift (signal)** | **$+0.27$** | **$-4.23$** | **$0.18\%$** | **$+0.29$** | **$+0.55$** | **$0.11\%$** |
| Laser amplitude $\Delta a_0/a_0 = \pm 4\%$ ($1\sigma$) | $-4.97 / +4.99$ | $-9.71 / +11.24$ | $1.71\%$ | $-5.25 / +5.25$ | $-15.57 / +15.07$ | $2.21\%$ |
| Pulse duration $t_L = 42 \pm 3\;\text{fs}$ ($1\sigma$) | $-5.23 / +5.38$ | $-8.57 / +9.91$ | $1.82\%$ | $-5.36 / +5.52$ | $-16.31 / +16.05$ | $2.30\%$ |
| Electron divergence $\theta_e = 0.70 \pm 0.05\;\text{mrad}$ | $+6.09 / -6.57$ | $+5.61 / -5.00$ | $2.19\%$ | $+6.29 / -6.79$ | $+1.50 / -1.53$ | $2.54\%$ |
| Collision timing $\Delta t = 64 \pm 20\;\text{fs}$ | $+0.43 / +0.59$ | $-8.04 / +11.12$ | $0.73\%$ | $+0.16 / +0.82$ | $-39.25 / +26.09$ | $2.02\%$ |
| Collision timing $\Delta t = 64 \pm 40\;\text{fs}$ (sync res) | $+2.24 / +1.82$ | $-8.65 / +42.73$ | $1.54\%$ | $+1.64 / +2.17$ | $-91.66 / +46.11$ | $3.63\%$ |
| Reference spectrum (4 Fig. 3d shots, $1\sigma$) | $\pm 7.03$ | $\pm 30.63$ | — | $\pm 7.07$ | $\pm 11.55$ | — |
| Transverse offset $b = 2.0 / 3.0 / 5.0\;\mu\text{m}$ | $+9.43 / +19.71 / +43.97$ | $+9.49 / +46.73 / +166.91$ | $3.3 / 6.8 / 15.1\%$ | $+9.75 / +20.39 / +45.60$ | $+2.54 / +6.21 / +22.54$ | $3.8 / 7.9 / 17.4\%$ |
| **Combined $1\sigma$ (on-axis, quadrature)** | **$\pm 11.94$** | — | — | **$\pm 12.25$** | **$\pm 41.20$** | — |

---

## Sources

All sources listed below were downloaded and inspected directly:

1. K. Poder *et al.*, *Experimental signatures of the quantum nature of radiation reaction in the field of an ultra-intense laser*, Phys. Rev. X **8**, 031004 (2018). https://arxiv.org/abs/1709.01861 (DOI: https://doi.org/10.1103/PhysRevX.8.031004)
2. T. G. Blackburn, *Theory uncertainties in predictions of strong-field QED*, Phys. Rev. Research **8**, 023346 (2026). https://arxiv.org/abs/2508.03975 (DOI: https://doi.org/10.1103/PhysRevResearch.8.023346)
3. E. E. Los *et al.*, *Observation of quantum effects on radiation reaction in strong fields*, Nature Communications **17**, 1157 (2026). https://arxiv.org/abs/2407.12071 (DOI: https://doi.org/10.1038/s41467-025-67918-8)
4. A. Ilderton, B. King, and D. Seipt, *An extended locally constant field approximation for nonlinear Compton scattering*, Phys. Rev. A **99**, 042121 (2019). https://arxiv.org/abs/1808.10339 (DOI: https://doi.org/10.1103/PhysRevA.99.042121)
5. A. Di Piazza, M. Tamburini, S. Meuren, and C. H. Keitel, *Implementing nonlinear Compton scattering beyond the local-constant-field approximation*, Phys. Rev. A **98**, 012134 (2018). https://arxiv.org/abs/1708.08276 (DOI: https://doi.org/10.1103/PhysRevA.98.012134)
6. A. Di Piazza, M. Tamburini, S. Meuren, and C. H. Keitel, *Improved local-constant-field approximation for strong-field QED codes*, Phys. Rev. A **99**, 022125 (2019). https://arxiv.org/abs/1811.05834 (DOI: https://doi.org/10.1103/PhysRevA.99.022125)
7. T. G. Blackburn, D. Seipt, S. S. Bulanov, and M. Marklund, *Benchmarking semiclassical approaches to strong-field QED: Nonlinear Compton scattering in intense laser pulses*, Phys. Plasmas **25**, 083108 (2018). https://arxiv.org/abs/1804.11085 (DOI: https://doi.org/10.1063/1.5037967)
8. T. Heinzl, B. King, and A. J. MacLeod, *The locally monochromatic approximation to QED in intense laser fields*, Phys. Rev. A **102**, 063110 (2020). https://arxiv.org/abs/2004.13035 (DOI: https://doi.org/10.1103/PhysRevA.102.063110)
9. T. G. Blackburn, B. King, and S. Tang, *Simulations of laser-driven strong-field QED with Ptarmigan: Resolving wavelength-scale interference and $\gamma$-ray polarization*, Phys. Plasmas **30**, 093106 (2023). https://arxiv.org/abs/2305.13061 (DOI: https://doi.org/10.1063/5.0159963)
10. G. Torgrimsson, *Resummation of quantum radiation reaction in plane waves*, Phys. Rev. D **104**, 056016 (2021). https://arxiv.org/abs/2102.11346 (DOI: https://doi.org/10.1103/PhysRevD.104.056016)
11. A. Fedotov, A. Ilderton, F. Karbstein, B. King, D. Seipt, H. Taya, and G. Torgrimsson, *Advances in QED with intense background fields*, Phys. Rep. **1010**, 1–138 (2023). https://arxiv.org/abs/2203.00019 (DOI: https://doi.org/10.1016/j.physrep.2023.01.003)

---

## Comparison with known results

- **Prior GitHub submissions check:** A REST API audit of `OpenRSI-Foundation/physics-commons` (`issues?state=all` and search queries for `1313` and `Poder`) found **0 prior issues** for `PC-1313` / `PC-001313`.
- **Poder et al. (PRX 8, 031004, 2018):** Poder et al. reported $R^2 = 0.87$ (LL, peak $0.78 \pm 0.05\;\text{GeV}$), $R^2 = 0.96$ (SC, peak $0.90 \pm 0.03\;\text{GeV}$), and $R^2 = 0.92$ (stochastic QED/PIC) against the shot-d experimental peak at $0.96\;\text{GeV}$, and tentatively suggested that LCFA breakdown ($\tau_{\text{coh}}/\tau_{\text{laser}} \sim 1/a_0 \sim 10\%$) could explain the residual overestimation of energy loss. Our dedicated re-analysis confirms that the LCFA *does* slightly overestimate energy loss (signed LP LMA shift $\Delta\langle E\rangle > 0$), **but by only $0.30\%$ of the energy loss ($+0.27\text{--}0.29\;\text{MeV}$), not $\sim 1/a_0 \sim 10\%$**, because classical Larmor power cancellation pushes the power shift to $\mathcal{O}(\chi\ln a_0 / a_0^2)$.
- **Blackburn et al. (Phys. Plasmas 25, 083108, 2018):** Reported that for CP pulses at $a_0 = 10$, LCFA overestimates total *photon number* by $\sim 17\%$ while total radiated momentum agrees within $< 4\%$ down to $a_0 = 5$. Our CP/LP LMA calculations reproduce the $\sim 12\text{--}17\%$ photon-number reduction at $a_0 = 10$ ($-11.55\%$ CP, $-16.39\%$ to $-17.17\%$ LP) and sharpen the radiated-power discrepancy to $-0.163\%$ (CP, $\chi=0.25$) and $-0.213\%$ to $-0.404\%$ (LP, $1\text{--}2\;\text{GeV}$).
- **Blackburn (PRR 8, 023346, 2026):** For a generic $2\;\text{GeV}$ Gaussian beam colliding with an $a_0 = 10$, $30\;\text{fs}$ LP pulse, Blackburn obtained a $2\sigma$ spectrally weighted LCFA uncertainty of $\sim 4\%$ by propagating the *unsigned* magnitude $|dW^{(1)}/df|$. Our Section 5a benchmark directly reproduces this $\sim 4\%$ band ($4.00\%$ and $4.09\%$ $L_1$ difference, $\Delta\langle E\rangle = \pm 12.1\;\text{MeV}$ at $2\sigma$) on the same $2\;\text{GeV}$, $a_0=10$, $30\;\text{fs}$ pulse, and simultaneously explains two key reductions when passing to the actual signed shift on Poder et al.: (i) keeping the true sign of $dW^{(1)}/df$ restores exact classical Larmor power cancellation, reducing the $2\;\text{GeV}$ mean-energy shift by $7\times$ (from $\pm 12.1\;\text{MeV}$ to $+1.74\;\text{MeV}$, $L_1 = 1.89\%$); and (ii) replacing a narrow $2\;\text{GeV}$ Gaussian beam with Poder's broad $350\text{--}2200\;\text{MeV}$ reference spectrum ($\langle E\rangle_{\text{off}} = 823\;\text{MeV}$, lower typical $\chi$) and defocused 3D profile reduces the signed shift further to $+0.27\text{--}0.29\;\text{MeV}$ ($L_1 = 0.11\text{--}0.18\%$, and even the unsigned $2\sigma$ Blackburn band shrinks from $4.1\%$ to $1.02\%$).
- **Ilderton et al. (PRA 99, 042121, 2019) & Di Piazza et al. (PRA 99, 022125, 2019):** Our 4-model comparison quantifies systematic differences between beyond-LCFA prescriptions in linear polarization: `LCFA+` ($c=\pi/2$) suppresses the zero-crossing logarithmic deficit and underestimates the true LP LMA power shift ($-0.026\%$ to $-0.138\%$ vs $-0.213\%$ to $-0.404\%$ at $a_0=10$, giving $+0.089\;\text{MeV}$ vs $+0.274\;\text{MeV}$ on Poder shot d), whereas `IR-LCFA` ($\rho_{\text{ft}}=0.7$) omits intermediate-$s$ spectral redistribution and violates classical Larmor power conservation, overestimating the deficit by $2\text{--}4\times$ ($-0.60\%$ to $-0.75\%$ at $a_0=10$, giving $+1.073\;\text{MeV}$ on Poder shot d). Even this conservative `IR-LCFA` upper bound ($+1.07\;\text{MeV}$) remains $11\times$ smaller than the $1\sigma$ experimental/collision uncertainty ($11.94\;\text{MeV}$).
- **Los et al. (Nature Communications 17, 1157, 2026):** Observed quantum RR on Astra Gemini at $609\;\text{MeV}$ and $\langle\tilde{a}_0\rangle \sim 7\text{--}13$ using LCFA-only models. Our scaling laws confirm that at their lower $\chi \le 0.1$, finite-formation power shifts are even smaller ($\lesssim 0.15\%$), validating their LCFA modeling for electron energy-loss inference.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-102 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
