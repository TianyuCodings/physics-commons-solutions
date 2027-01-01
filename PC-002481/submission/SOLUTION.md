# Intra-Atomic Chameleon Screening and Differential Optical–Hyperfine Atomic Clock Shifts (PC-2481)

## Result

For a universally conformally coupled chameleon field $\phi$ with inverse power-law potential $V(\phi)=\Lambda^{4+n}/\phi^n$ ($n>0$) and Weyl factor $\Omega(\phi)=\exp(\phi/M)=\exp(\beta\phi/M_{\mathrm{Pl}})$ ($\beta=M_{\mathrm{Pl}}/M$, $M_{\mathrm{Pl}}=(8\pi G)^{-1/2}$), we determine the transition-dependent fractional frequency shift between two prescribed ambient background fields $\phi_1,\phi_2$ (with $\eta_a \equiv \phi_a/M$, $\Delta\eta \equiv \eta_2-\eta_1$) after removing the universal Einstein/Jordan metric redshift $z_N+\Delta\eta$:
$$\Delta\ln\!\left(\frac{\nu_A}{\nu_B}\right) \equiv \left.\frac{\Delta\nu_A}{\nu_A}\right|_{1\to 2} - \left.\frac{\Delta\nu_B}{\nu_B}\right|_{1\to 2} = \Bigl[\delta_A(\phi_2)-\delta_A(\phi_1)\Bigr] - \Bigl[\delta_B(\phi_2)-\delta_B(\phi_1)\Bigr] \equiv \bigl(K_A - K_B\bigr)\,\Delta\eta \equiv K_{\mathrm{diff}}(A,B)\,\Delta\eta.$$
Using a relativistic all-electron Dirac–Kohn–Sham (DKS) formulation cross-checked against all-electron relativistic Dirac–Hartree–Fock (DHF), DHF+PZ correlation, DKS-$X\alpha$-Latter, spin-polarized LSDA, NIST isoelectronic sequences, and published relativistic many-body King-plot calculations (`arXiv:2403.07792`, `2402.13541`, `2201.03578`, `2111.01429`), coupled to the nonlinear spherical chameleon boundary-value problem (BVP) for finite-size uniform and Woods–Saxon nuclei across $^{1}\mathrm{H}$, $^{87}\mathrm{Rb}$, $^{87}\mathrm{Sr}$, $^{133}\mathrm{Cs}$, and $^{171}\mathrm{Yb}^+$ (hyperfine, optical E2, and optical E3 transitions), we establish five main quantitative results:

1. **Three-regime intra-atomic phase diagram:** Two species-dependent critical scales,
   $$S_{\mathrm{nuc}} \equiv \frac{m_N}{4\pi R_{\mathrm{eq}}} \approx (2.33\text{--}3.66)\times 10^{17}\,\mathrm{eV}^2, \qquad S_{\mathrm{core}}(Z) \equiv \frac{m_e}{4\pi}\sum_{c\in\mathrm{core}}\!\left\langle\frac{\beta_{\mathrm{D}}}{r}\right\rangle_{\!c} \approx (2.88\text{--}7.00)\times 10^{10}\,\mathrm{eV}^2,$$
   divide the parameter space into three qualitatively distinct regimes for $M\phi_{\mathrm{bg}}$ (where the linearized core-electron potential drop at the origin is $\Delta\phi_{\mathrm{core}}(0) = S_{\mathrm{core}}(Z)/M$, verified directly against the core-only BVP to $1.1\times 10^{-3}$):
   - **Regime I ($M\phi_{\mathrm{bg}}\gg S_{\mathrm{nuc}}$, unscreened nucleus, e.g., space IPM tests):** The leading $1/r$ nuclear scalar perturbation cancels between $\phi_1$ and $\phi_2$ to all leading orders; residual nonlinear screening differences yield $|\Delta\ln(\nu_A/\nu_B)| \lesssim 3\times 10^{-44} \ll \Delta\eta = 8.71\times 10^{-18}$ (unobservable, confirming standard metric redshift universality in space).
   - **Regime II ($S_{\mathrm{core}}\ll M\phi_{\mathrm{bg}}\ll S_{\mathrm{nuc}}$, screened nucleus, unscreened core electrons):** Core electrons are unscreened and cancel between $\phi_1$ and $\phi_2$ (to $<0.25\%$ at $M/M_{\mathrm{Pl}}\ge 10^{-11}$, Benchmark B2b), while the screened nucleus acts as an effective scalar nuclear charge shift $\delta Z_{\mathrm{ch}} = \eta\,R_{\mathrm{eff}}/r_e$ ($r_e = \alpha^2 a_0 = 2.81794\,\mathrm{fm}$). Because $\delta\hat H_\phi = \beta_{\mathrm{D}} m_e s(r)$ is weighted by the electron rest mass $m_e=511\,\mathrm{keV}$ while optical transition energies are $E_{\mathrm{opt}}\sim 1.8\text{--}2.9\,\mathrm{eV}$, the leverage ratio $m_e/E_{\mathrm{opt}}\sim (2\text{--}3)\times 10^5$ compensates the small geometric field ratio $|1-\theta(a_0)|\sim R_{\mathrm{eff}}/a_0\sim 10^{-4}$ to produce **$\mathcal{O}(1)$ to $\mathcal{O}(16)$ sensitivity factors $K_A$**.
   - **Regime III ($M\phi_{\mathrm{bg}}\lesssim S_{\mathrm{core}}(Z)$, core-electron self-screening):** At $M/M_{\mathrm{Pl}}\lesssim 10^{-12}$ (overlapping the strongly coupled laboratory-foil window of Lévy & Uzan, `arXiv:2410.17292` Figs. 3 and 6), the mean-field core electron scalar density triggers screening right at $M\phi_1 \lesssim S_{\mathrm{core}}(Z)$: at Benchmark B3 ($M/M_{\mathrm{Pl}}=10^{-12}$, $M\phi_1 = 4.86\times 10^{10}\,\mathrm{eV}^2$), $^{87}\mathrm{Sr}$ ($S_{\mathrm{core}}=2.98\times 10^{10}\,\mathrm{eV}^2$) shifts by only $+1.6\%$, $^{133}\mathrm{Cs}$ ($4.98\times 10^{10}\,\mathrm{eV}^2$) sits right at threshold ($+9.2\%$), and $^{171}\mathrm{Yb}^+$ ($7.00\times 10^{10}\,\mathrm{eV}^2$) undergoes K-shell ($1s^2$) screening at $\phi_1$, jumping $R_{\mathrm{diff}}$ by **$6.86\times$** ($13.92\to 95.44\,\mathrm{fm}$) and E3–E2 by **$6.96\times$**. By $M/M_{\mathrm{Pl}}=10^{-13}$, $R_{\mathrm{diff}}$ reaches $(2.51\text{--}3.39)\times 10^4\,\mathrm{fm}$ ($0.47\text{--}0.64\,a_0$) and $|1-\theta_2(1\,\text{\AA})|$ reaches $0.430\text{--}0.521$.

2. **Reassessment of the optical-clock inference in `arXiv:2410.17292` Sec. V.A.4 & Appendix D.1:** In clean Regime II (e.g., Benchmark B2b, $M/M_{\mathrm{Pl}}=10^{-11}$), the nuclear field perturbation at $1\,\text{\AA}$ **does** remain small and strictly within the $2\times 10^{-3}$ field-ratio bound stated in `2410.17292`: $|1-\theta_{\mathrm{nuc}}(1\,\text{\AA})| = (1.08\text{--}1.36)\times 10^{-4} \ll 2\times 10^{-3}$ (and even with core electrons included, $|1-\theta_2(1\,\text{\AA})| = (0.69\text{--}1.20)\times 10^{-3} < 2\times 10^{-3}$). What our sensitivity coefficients $K_{\mathrm{opt}}$ overturn is the **inference** in `2410.17292` Sec. V.A.4 and Appendix D.1 that a tiny field ratio $|1-\theta(1\,\text{\AA})|\ll 1$ renders optical transitions unaffected by nuclear screening. Because $\delta\hat{\mathcal{H}}_\phi = \beta_{\mathrm{D}} m_e s(r)$ scales with $m_e = 511\,\mathrm{keV}$ rather than $E_{\mathrm{opt}} \sim 1.8\text{--}2.8\,\mathrm{eV}$, the fractional optical shift is amplified by $m_e/E_{\mathrm{opt}}\sim 2\times 10^5$: $^{87}\mathrm{Sr}$ ($5s^2\,{}^1S_0\to 5s5p\,{}^3P_0$) acquires $K_{\mathrm{Sr}} = +1.48 \pm 0.22$ (uniform nucleus; $+2.91 \pm 0.44$ Woods–Saxon at B2b), making its intra-atomic screening shift comparable to (or larger than) the universal metric redshift $\Delta\eta$ itself. Meanwhile, the second-order hyperfine-induced ${}^3P_0$ mixing shift conjectured in Appendix D.2 is negligible at $\sim 3.74\times 10^{-11}\,\Delta\eta$. Even more strikingly, $^{171}\mathrm{Yb}^+$ E2 ($6s\to 5d_{3/2}$) has **negative** $K_{\mathrm{E2}}=-1.20 \pm 0.24$ (uniform; $-2.15 \pm 0.43$ WS at B2b), flipping the sign of its net chameleon shift $(1+K_{\mathrm{E2}})\Delta\eta < 0$, while $^{171}\mathrm{Yb}^+$ E3 ($4f^{14}6s\to 4f^{13}6s^2$) has $K_{\mathrm{E3}}=+7.97 \pm 2.39$ (uniform; $+14.27 \pm 4.28$ WS at B2b), yielding an intra-ion optical–optical differential coefficient $K_{\mathrm{diff}}(\mathrm{E3},\mathrm{E2}) = +9.17 \pm 2.40$ (uniform) and $+16.42 \pm 4.30$ (Woods–Saxon at B2b). (Separately, in Regime III $M/M_{\mathrm{Pl}}\lesssim 10^{-12}\text{--}10^{-13}$, mean-field core self-screening violates the $2\times 10^{-3}$ field-ratio bound itself.)

3. **Relativistic Dirac cancellation of the interior step contact shift, complete hyperfine $K_{\mathrm{hf}}$ decomposition, and multi-method uncertainty budget:** In the relativistic Dirac Hamiltonian (and in a Pauli reduction retaining $\nabla(m_e(r)^{-1})\times\mathbf{A}$), a pure interior scalar step $s=-\eta\,\mathbf{1}_{r\le R_N}$ cancels to $\mathcal{O}(Z R_N/a_0)$ ($K_{\mathrm{step}} = +1.07\times 10^{-5}$ in $^{1}\mathrm{H}$, $+4.65\times 10^{-4}$ in $^{87}\mathrm{Rb}$, $+8.82\times 10^{-4}$ in $^{133}\mathrm{Cs}$, $+1.54\times 10^{-3}$ in $^{171}\mathrm{Yb}^+$). Including the conformal nuclear-moment weight ($+1$), the relativistic Dirac second-order hyperfine–scalar cross term (positive + negative Dirac-sea spectrum), self-consistent core relaxation ($35\text{--}38\%$ reduction of frozen-core $K_{\mathrm{fc}}$), Breit–Rosenthal and Bohr–Weisskopf nuclear coordinate-radius expansion ($-5.5\%/-6.1\%$ in $^{171}\mathrm{Yb}^+$), and nuclear recoil gives (uniform nucleus, Regime II, $m_{\mathrm{bg}}a_0\ll 1$), together with supported atomic-structure uncertainties derived from our independent DHF / DHF+PZ / DKS-$X\alpha$-Latter and published CI+MBPT / BO+RPA cross-checks (`CHECK 2f`):

   | Clock transition | $R_{\mathrm{eq}}$ (fm) | $K_{\mathrm{direct}}$ | $K_{\mathrm{fc}}$ (Dirac sea) | $K_{\mathrm{scf}}$ | $K_{\mathrm{BR+BW}}$ / $K_{\mathrm{fns}}$ | $K_A$ (DKS-LDA) | $K_A$ (DHF / DHF+PZ) | Supported unc. |
   | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
   | $^{1}\mathrm{H}$ $1S\text{--}2S$ ($1\,\mathrm{fm}$) | $1.0000$ | $0$ | --- | $+0.7097$ | $0$ | $+0.7097$ | exact Dirac | $\pm 0.2\%$ |
   | $^{1}\mathrm{H}$ $1S$ HF ($1\,\mathrm{fm}$) | $1.0000$ | $+1$ | $+1.0646$ ($+0.0032$) | $+1.0646$ | $-0.0000$ | $+2.0629$ | exact Dirac | $\pm 0.2\%$ |
   | $^{87}\mathrm{Sr}$ opt ($^1S_0\to{}^3P_0$) | $5.4532$ | $0$ | --- | $+1.4799$ | $-8.04\times 10^{-5}$ | $+1.4799$ | $+1.308$ / $+1.279$ | $\pm 15\%$ |
   | $^{87}\mathrm{Rb}$ $5s$ HF | $5.4208$ | $+1$ | $+3.1724$ ($+0.0104$) | $+2.0773$ | $-0.0113$ / $-0.0129$ | $+3.0661$ (LSDA $+3.033$) | $+3.618$ / $+3.315$ | $\pm 25\%$ |
   | $^{133}\mathrm{Cs}$ $6s$ HF | $6.2021$ | $+1$ | $+3.3592$ ($+0.0080$) | $+2.1849$ | $-0.0273$ / $-0.0308$ | $+3.1576$ (LSDA $+3.125$) | $+3.811$ / $+3.449$ | $\pm 25\%$ |
   | $^{171}\mathrm{Yb}^+$ $6s$ HF | $6.8301$ | $+1$ | $+1.8107$ ($+0.0054$) | $+1.1172$ | $-0.0548$ / $-0.0607$ | $+2.0624$ (LSDA $+2.057$) | $+2.375$ / $+2.290$ | $\pm 20\%$ |
   | $^{171}\mathrm{Yb}^+$ opt E2 ($6s\to 5d_{3/2}$) | $6.8301$ | $0$ | --- | $-1.2004$ | $-1.33\times 10^{-3}$ | $-1.2017$ | $-1.237$ / $-1.429$ | $\pm 20\%$ |
   | $^{171}\mathrm{Yb}^+$ opt E3 ($4f^{14}6s\to 4f^{13}6s^2$) | $6.8301$ | $0$ | --- | $+7.9620$ | $+3.15\times 10^{-3}$ | $+7.9652$ | $+9.136$ / $+9.195$ | $\pm 30\%$ |

4. **Closed-form Woods–Saxon nuclear-skin screening-radius law:** For realistic two-parameter Fermi nuclei ($a=0.523\,\mathrm{fm}$), the diffuse exponential nuclear skin pushes the effective screening radius logarithmically beyond the sharp-sphere equivalent radius $R_{\mathrm{eq}}=\sqrt{5/3}\,r_{\mathrm{rms}}$:
   $$\mathcal{S}_N\,\tilde\rho_0\,a_u(u_c + a_u)e^{-(u_c - c_u)/a_u} = 1, \qquad Q_{\mathrm{WS}}^{\mathrm{ana}}(\mathcal{S}_N) \equiv \frac{R_{\mathrm{eff}}}{R_{\mathrm{eq}}} = u_c + a_u + \frac{a_u^2}{u_c + a_u},$$
   which matches the nonlinear BVP to $<0.001\%$ for $\mathcal{S}_N\ge 10^4$, is universal across chameleon exponents $n=1,2,4$ to $<10^{-4}$, and amplifies heavy-atom electronic sensitivity factors by $1.7\text{--}2.3\times$ in laboratory benchmarks. At the sharp-sphere screening transition $\mathcal{S}_N=3$, the nonlinear BVP gives $Q_{\mathrm{unif}}=0.807548$, showing a $19.2\%$ error in the standard piecewise-linear formula $\lambda_N=\min(3/\mathcal{S}_N,1)$.

5. **Concrete differential predictions vs clock precision (with honest atomic uncertainties & self-consistent core treatment):**
   - At earlier accepted submission #11957's benchmark ($n=1$, $\Lambda=10^{-7}\,\mathrm{eV}$, $M/M_{\mathrm{Pl}}=10^{-6}$, $\phi_1=10^{-8}\,\mathrm{eV}$, $\phi_2=2\times 10^{-8}\,\mathrm{eV}$, $\Delta\eta=4.106\times 10^{-30}$), we obtain the explicit signed value $\Delta\ln(\nu_{\mathrm{hf}}/\nu_{1S\text{--}2S}) = +5.555\times 10^{-30}$ ($K_{\mathrm{diff}}=+1.353$), **192.6× sharper** than #11957's nonrelativistic hydrogen upper bound $1.07\times 10^{-27}$.
   - At our flagship clean Regime II laboratory-foil benchmark **B2b** ($n=1$, $\Lambda=2.5\times 10^{-5}\,\mathrm{eV}$, $M/M_{\mathrm{Pl}}=10^{-11}$, XHV chamber $R_{\mathrm{vc}}=50\,\mathrm{cm}$ vs movable foil $R_{\mathrm{foil}}=1\,\mathrm{cm}$, $\Delta\eta=7.598\times 10^{-21}$, where including core electrons changes all shifts by $<0.2\%$):
     - $^{133}\mathrm{Cs}$ HF vs $^{87}\mathrm{Sr}$ opt: $(+1.63 \pm 1.01)\times 10^{-20}$ ($+1.628\times 10^{-20}$ with core),
     - $^{171}\mathrm{Yb}^+$ HF vs E3: $(-8.60 \pm 3.28)\times 10^{-20}$ ($-8.621\times 10^{-20}$ with core),
     - $^{171}\mathrm{Yb}^+$ E3 vs E2 (co-located intra-ion optical ratio, requiring no geopotential/height calibration): **$(+1.25 \pm 0.33)\times 10^{-19}$** ($+1.250\times 10^{-19}$ with core; DHF and published AMBiT CI+MBPT lie on the upper side, $+1.4\text{--}1.5\times 10^{-19}$), exceeding the $7.6\times 10^{-21}$ multiplexed sensitivity benchmark discussed in `2410.17292`.
   - At the Regime II/III transition benchmark **B3** ($n=1$, $\Lambda=2.5\times 10^{-5}\,\mathrm{eV}$, $M/M_{\mathrm{Pl}}=10^{-12}$, $\Delta\eta=2.230\times 10^{-20}$), the nucleus-only probe-electron approximation breaks down for $^{171}\mathrm{Yb}^+$ ($S_{\mathrm{core}} = 7.00\times 10^{10}\,\mathrm{eV}^2 > M\phi_1 = 4.86\times 10^{10}\,\mathrm{eV}^2$). Recomputing B3 with the self-consistent mean-field nucleus+core BVP shifts $^{171}\mathrm{Yb}^+$ E3–E2 by $6.96\times$ (from the invalid nucleus-only reference $+4.17\times 10^{-19}$ to $+2.90\times 10^{-18}$, $K_{\mathrm{diff}} = +129.9$, while $^{133}\mathrm{Cs}$–$^{87}\mathrm{Sr}$ shifts by $+16.5\%$ from $+5.07\times 10^{-20}$ to $+5.91\times 10^{-20}$). Because B3 enters semiclassical mean-field K-shell screening in $^{171}\mathrm{Yb}^+$, we explicitly separate B3 as a mean-field Regime II/III transition result and retain **B2b** as our clean, core-independent headline prediction.

---

## Claim

improvement of the published record

## Which open part

This solution directly addresses the open questions posed in PC-2481 and explicitly left unresolved in Lévy & Uzan, Phys. Rev. D 111, 064012 (`arXiv:2410.17292`), while extending accepted submission #11957 from a nonrelativistic hydrogen bound to relativistic multi-electron clock species:

1. **Spatial variation of $\phi(r)$ across electronic wavefunctions (`2410.17292` Appendix D.2, bullet 1):** `2410.17292` Sec. V.A.4 and Appendix D.1 inferred from $|1-\phi_{\mathrm{nuc}}/\phi_{\mathrm{bg}}|\le 2\times 10^{-3}$ at $1\,\text{\AA}$ that nuclear screening does not affect $^{87}\mathrm{Sr}$ $^1S_0\to{}^3P_0$ at first order, deferring the spatially varying transition shift $\Delta E(^1S_0)-\Delta E(^3P_0)\neq 0$ to future work. We verify that $|1-\theta_{\mathrm{nuc}}(1\,\text{\AA})|\sim 10^{-4} \ll 2\times 10^{-3}$ does hold in Regime II, but show that the rest-mass leverage factor $m_e/E_{\mathrm{opt}}\sim (2\text{--}3)\times 10^5$ overturns the paper's inference by generating $\mathcal{O}(1)$–$\mathcal{O}(16)\,\Delta\eta$ optical clock shifts across $^{1}\mathrm{H}$, $^{87}\mathrm{Sr}$, and $^{171}\mathrm{Yb}^+$ (E2 and E3).
2. **Second-order hyperfine–scalar cross terms and differential hyperfine vs optical clock redshifts (`2410.17292` Appendix D.2, bullet 2 & closing paragraph):** `2410.17292` explicitly stated that quantifying whether *"a pair of clocks based on hyperfine transitions would experience a different redshift than another pair based on optical transitions"* was *"beyond the scope of this article."* We compute the complete relativistic second-order hyperfine–scalar cross term (positive- and negative-energy Dirac spectra, self-consistent core relaxation, spin-polarized core polarization, and finite-nuclear-size BR/BW coordinate expansion) and provide explicit differential shifts with quantified atomic-structure uncertainties for optical–hyperfine and optical–optical clock pairs across all three screening regimes.
3. **Realistic nuclear geometry and core-electron self-screening (`2410.17292` Sec. V.A.4 & Fig. 4):** `2410.17292` modeled $^{87}\mathrm{Sr}$ as a $1\,\mathrm{fm}$ sharp sphere ($0.63\,\mathrm{u}$, neglecting electrons; see also upheld PC-2481 challenge #14516). We solve the nonlinear BVP for realistic Woods–Saxon heavy nuclei ($R_{\mathrm{eq}}=5.45\text{--}6.83\,\mathrm{fm}$, $a=0.523\,\mathrm{fm}$) AND include the all-electron DKS core scalar density, discovering both the logarithmic nuclear-skin amplification $Q_{\mathrm{WS}}$ and the corrected Regime III core-electron self-screening threshold $S_{\mathrm{core}}(Z) = (2.88\text{--}7.00)\times 10^{10}\,\mathrm{eV}^2$ inside the strongly coupled laboratory-foil parameter window.
4. **Advancement beyond accepted submission #11957:** Accepted submission #11957 (revised Dec. 29, 2026) treated only nonrelativistic hydrogen ($Z=1$, $1\,\mathrm{fm}$ ball, fixed radius in ambient units) at an unobservable benchmark ($\Delta\eta=4.11\times 10^{-30}$) and established a loose resolvent upper bound $|\Delta\ln(\nu_{\mathrm{hf}}/\nu_{1S\text{--}2S})|<1.07\times 10^{-27}$ ($\approx 260\,\Delta\eta$), bounding the integrated-by-parts Pauli electron-magnetic term loosely by $[0,\eta]$. Our relativistic Dirac calculation sharpens the $^{1}\mathrm{H}(1\,\mathrm{fm})$ prediction by $192.6\times$ to the explicit signed value $+5.555\times 10^{-30}$ (evaluating the interior step contribution explicitly to $+1.07\times 10^{-5}\,\eta$), includes nuclear coordinate-radius expansion and recoil, and extends the entire framework to relativistic multi-electron clock species and experimentally relevant laboratory and space benchmarks.

**Scope and explicit caveats:** This work addresses the open intra-atomic screening and differential optical–hyperfine clock shift problem posed in `arXiv:2410.17292` Appendix D and advances strictly beyond both the published literature (`2410.17292`, `2505.03909`, `2207.11633`, `1703.05659`, `1010.5108`) and accepted Physics Commons submission #11957 (nonrelativistic hydrogen upper bound). Baseline atomic structure coefficients $K_A$ are computed in relativistic all-electron Dirac–Kohn–Sham (Perdew–Zunger LDA + MacDonald–Vosko relativistic exchange) and independently cross-checked via our own all-electron relativistic Dirac–Hartree–Fock (nonlocal Slater–Fock exchange), DHF+PZ correlation, DKS-$X\alpha$-Latter, spin-polarized LSDA, NIST experimental isoelectronic sequences, and published relativistic many-body King-plot calculations (`2403.07792`, `2402.13541`, `2201.03578`, `2111.01429`). These independent cross-checks support realistic heavy-atom atomic-structure uncertainties of **$\pm 15\%$** ($^{87}\mathrm{Sr}$), **$\pm 20\%$** ($^{171}\mathrm{Yb}^+$ E2 and HF), **$\pm 25\%$** ($^{87}\mathrm{Rb}$ and $^{133}\mathrm{Cs}$ HF), and **$\pm 30\%$** ($^{171}\mathrm{Yb}^+$ E3), leaving every sign and order of magnitude robust across all methods. In Regime III ($M\phi_{\mathrm{bg}}\lesssim S_{\mathrm{core}}(Z)$, including $^{171}\mathrm{Yb}^+$ at Benchmark B3), the coupled nucleus+core BVP treats the core-electron scalar density semiclassically as a mean-field source; full quantum backreaction of the chameleon field on localized electron wavepackets remains an open nonperturbative theoretical question that we explicitly delineate.

---

## Derivation

### 1. Relativistic Frame Equivalence, Ambient Units, and Exact Conformal Weights

Consider the Einstein-frame scalar–tensor action of `arXiv:2410.17292` Eqs. (2)–(4) and (26):
$$S = \int d^4x\,\sqrt{-g}\left[\frac{M_{\mathrm{Pl}}^2}{2}R - \frac{1}{2}g^{\mu\nu}\partial_\mu\phi\,\partial_\nu\phi - V(\phi)\right] + S_m\bigl[\Psi_m,\tilde g_{\mu\nu}\bigr], \qquad \tilde g_{\mu\nu} = \Omega^2(\phi)g_{\mu\nu},$$
with $V(\phi)=\Lambda^{4+n}/\phi^n$ ($n>0$) and $\Omega(\phi)=\exp(\phi/M)$, $M=M_{\mathrm{Pl}}/\beta$. In the static weak-field metric around a resting atom (neglecting Newtonian intra-atomic curvature $\sim G m_N/a_0\sim 10^{-38}$), the Jordan-frame Dirac Lagrangian for a fermion of constant bare mass $\tilde m_e$ in an electromagnetic four-potential $\tilde A_\mu$ (Maxwell's action $\sqrt{-\tilde g}\,\tilde F_{\mu\nu}\tilde F^{\mu\nu}=\sqrt{-g}\,F_{\mu\nu}F^{\mu\nu}$ is strictly Weyl invariant in $3+1$ dimensions, so $\tilde A_\mu = A_\mu$ and nuclear charge $Z e$ has conformal weight $0$) is
$$\mathcal{L}_D = \sqrt{-\tilde g}\,\bar\psi_J\bigl[i\tilde e^\mu_{\ a}\gamma^a(\partial_\mu + \tfrac{1}{4}\tilde\omega_{\mu bc}\gamma^{bc} + i e A_\mu) - \tilde m_e\bigr]\psi_J.$$
Because the Jordan-frame spatial metric is $\tilde g_{ij}=\Omega^2\delta_{ij}$, the conserved Dirac probability current is $\sqrt{-\tilde g}\,\tilde e^0_{\ 0}\,\psi_J^\dagger\psi_J = \Omega^3\,\psi_J^\dagger\psi_J$. Defining the canonically normalized Einstein-frame spinor $\psi_E \equiv \Omega^{3/2}\psi_J$ cancels the spin-connection gradient term $\frac{3}{2}i\boldsymbol{\alpha}\cdot\nabla\ln\Omega$ identically, yielding a unitary transformation between the Jordan-frame inner product $\langle\psi_J|\chi_J\rangle_J = \int d^3r\,\Omega^3\psi_J^\dagger\chi_J$ and the flat Einstein-frame inner product $\langle\psi_E|\chi_E\rangle_E = \int d^3r\,\psi_E^\dagger\chi_E$ (clarifying the Einstein/Jordan frame comparison discussed in Wong & Davis, `arXiv:1703.05659`).

In the Einstein frame, the single-electron Dirac Hamiltonian is therefore
$$\hat H_E = -i\boldsymbol{\alpha}\cdot\nabla_r + e\boldsymbol{\alpha}\cdot\mathbf{A}(\mathbf{r}) - e A_0(\mathbf{r}) + \beta_{\mathrm{D}}\,\tilde m_e\,\Omega(\phi(\mathbf{r})),$$
where $\beta_{\mathrm{D}}=\gamma^0$ and $\boldsymbol{\alpha}=\gamma^0\boldsymbol{\gamma}$ ($\hbar=c=1$). Removing the common ambient conformal redshift $\Omega_{\mathrm{bg}}\equiv\Omega(\phi_{\mathrm{bg}})$ identically by rescaling into ambient proper units:
$$\mathbf{x} \equiv \Omega_{\mathrm{bg}}\mathbf{r}, \qquad \mathcal{E} \equiv \frac{E}{\Omega_{\mathrm{bg}}}, \qquad \hat A_\mu(\mathbf{x}) \equiv \Omega_{\mathrm{bg}}^{-1}A_\mu(\mathbf{r}), \qquad s(\mathbf{x}) \equiv \frac{\Omega(\phi(\mathbf{x}))}{\Omega_{\mathrm{bg}}} - 1 \simeq \frac{\phi(\mathbf{x}) - \phi_{\mathrm{bg}}}{M} \le 0,$$
gives the ambient-frame Dirac Hamiltonian
$$\hat{\mathcal{H}} = -i\boldsymbol{\alpha}\cdot\nabla_x + e\boldsymbol{\alpha}\cdot\hat{\mathbf{A}}(\mathbf{x}) - e\hat A_0(\mathbf{x}) + \beta_{\mathrm{D}} m_e\bigl[1 + s(\mathbf{x})\bigr] \equiv \hat{\mathcal{H}}_0 + \beta_{\mathrm{D}} m_e s(\mathbf{x}) + \delta\hat{\mathcal{H}}_{\mathrm{nuc}},$$
where $m_e\equiv \tilde m_e$. When $\phi(\mathbf{x})=\phi_{\mathrm{bg}}$ is spatially uniform ($s\equiv 0$), every proper atomic energy eigenvalue $\mathcal{E}_n$ is strictly independent of $\phi_{\mathrm{bg}}$, so $E_n = \Omega_{\mathrm{bg}}\mathcal{E}_n$ — exact Local Position Invariance (LPI), reproducing the common scalar redshift $z_\phi = \Delta\eta$ (`2410.17292` Eq. 34).

Inside a screened nucleus, however, $\Omega(\phi_{\mathrm{nuc}}) < \Omega_{\mathrm{bg}}$, so nuclear observables with nonzero Jordan-frame mass dimension acquire nonzero conformal weights in ambient proper units:
- **Nuclear charge $Z e$ (weight $0$):** $\hat A_0(\mathbf{x}) = -Z e/(4\pi x)$ outside the nucleus is unchanged.
- **Nuclear proper charge and magnetization radii (weight $-1$):** Fixed Jordan-frame proper radius $\tilde R = \int_0^{R_E}\Omega(\phi(r))\,dr$ transforms to ambient coordinate radius $\hat R = \Omega_{\mathrm{bg}} R_E$ as
  $$\hat R = \tilde R\left[\frac{1}{R_E}\int_0^{R_E}\frac{\Omega(\phi(r))}{\Omega_{\mathrm{bg}}}\,dr\right]^{-1} \simeq \tilde R\bigl(1 - \bar s_{\mathrm{rad}}\bigr), \qquad \bar s_{\mathrm{rad}} \equiv \frac{1}{R_N}\int_0^{R_N} s(r)\,dr \approx -\eta\ \text{(screened)}.$$
  Thus a screened nucleus expands in ambient atomic coordinates by $\delta\hat R/\hat R = -\bar s_{\mathrm{rad}} \approx +\eta$, generating finite-nuclear-size (FNS) optical shifts and Breit–Rosenthal (BR) + Bohr–Weisskopf (BW) hyperfine shifts.
- **Nuclear magnetic dipole moment $\hat{\boldsymbol{\mu}}_N$ (weight $-1$):** Fixed by QCD/nuclear physics in the Jordan frame ($\tilde{\boldsymbol{\mu}}_N \propto 1/\tilde m_p$), transforming to ambient units as
  $$\hat{\boldsymbol{\mu}}_N = \frac{\Omega_{\mathrm{bg}}}{\Omega(\phi_{\mathrm{nuc}})}\tilde{\boldsymbol{\mu}}_N \simeq \tilde{\boldsymbol{\mu}}_N\bigl(1 - \langle s\rangle_{\mathrm{mag}}\bigr) \approx \tilde{\boldsymbol{\mu}}_N\bigl(1 + \eta\bigr)\ \text{(screened)}.$$
  Under a uniform shift ($s\equiv s_0$), $\hat\mu_N \propto (1-s_0)$ multiplies the electronic matrix element $\langle\hat H_{\mathrm{hfs}}\rangle \propto m_e^2(1+s_0)^2$, yielding $\nu_{\mathrm{hf}} \propto (1-s_0)(1+2s_0) = 1+s_0$, matching optical scaling $E_{\mathrm{opt}}\propto (1+s_0)$ as required by exact LPI.

### 2. Relativistic Dirac Cancellation of the Interior Step Contact Shift

In the Dirac equation, the magnetic hyperfine operator $\hat H_{\mathrm{hfs}} = e\boldsymbol{\alpha}\cdot\hat{\mathbf{A}}_N(\mathbf{x})$ contains **no explicit factor of $1/m_e(\mathbf{x})$**; the electron magnetic moment emerges dynamically from the small spinor component $F(r)$. For an $s_{1/2}$ ($\kappa=-1$) orbital with nuclear magnetization profile $M(r)$ ($M(r)=1$ for $r>R_m$),
$$I_{\mathrm{hfs}} = \int_0^\infty \frac{M(r)}{r^2}\,2 G(r)F(r)\,dr, \qquad A = -\frac{2}{3}\alpha\frac{g_I}{m_p/m_e}\,I_{\mathrm{hfs}}.$$
Perturbing **only** the electron mass inside the nucleus by a pure step $s_{\mathrm{step}}(r) = -\eta\,\mathbf{1}_{r\le R_N}$ and matching continuous radial spinors $(G,F)$ across $r=R_N$ (equivalently, retaining $\nabla(m_e(r)^{-1})\times\hat{\mathbf{A}}_N$ in the Pauli reduction $\boldsymbol{\sigma}\cdot\boldsymbol{\pi}\,[2m_e(r)]^{-1}\boldsymbol{\sigma}\cdot\boldsymbol{\pi}$) obeys the integration-by-parts identity
$$\int d^3x\,\psi^\dagger\left[\frac{e}{2m_e(r)}\boldsymbol{\sigma}\cdot(\nabla\times\hat{\mathbf{A}}_N) + \frac{e}{2}\nabla\!\left(\frac{1}{m_e(r)}\right)\cdot(\hat{\mathbf{A}}_N\times\boldsymbol{\sigma})\right]\psi = \int d^3x\,\frac{e}{2m_e(r)}\Bigl[\nabla\times(\psi^\dagger\boldsymbol{\sigma}\psi)\Bigr]\cdot\hat{\mathbf{A}}_N.$$
Because $\nabla\times(\psi^\dagger\boldsymbol{\sigma}\psi)$ is continuous and vanishes as $\mathcal{O}(r)$ at $r=0$, the interior step contributes only over the nuclear volume ($G F\sim r^3$), giving
$$K_{\mathrm{step}} \equiv \left.\frac{\delta I_{\mathrm{hfs}}}{I_{\mathrm{hfs}}\,\eta}\right|_{s=-\eta\mathbf{1}_{r\le R_N}} = \mathcal{O}\!\left(\frac{Z R_N}{a_0}\right) \ll 1.$$
Our DKB spectral resolvent gives $K_{\mathrm{step}} = +1.07\times 10^{-5}$ ($^{1}\mathrm{H}$, $1\,\mathrm{fm}$), $+4.65\times 10^{-4}$ ($^{87}\mathrm{Rb}$), $+8.82\times 10^{-4}$ ($^{133}\mathrm{Cs}$), and $+1.54\times 10^{-3}$ ($^{171}\mathrm{Yb}^+$) — cancelling a naive $+1$ local electron-mass contact term to $3\text{--}5$ digits (and sharpening the loose $[0,\eta]$ Pauli integration-by-parts bound adopted in the accepted revision of #11957 by five orders of magnitude). Thus, the direct contact-operator contribution is purely the nuclear magnetic-moment conformal weight $K_{\mathrm{direct}} = -\langle s\rangle_{\mathrm{mag}}/\eta \to +1$, while the entire electronic hyperfine shift originates from the exterior $1/r$ chameleon tail via the second-order hyperfine–scalar cross term and core relaxation.

### 3. Nonlinear Spherical Chameleon BVP and Closed-Form Woods–Saxon Asymptotic Theorem

Rescaling radial distance by $u \equiv r/R_{\mathrm{eq}}$ ($R_{\mathrm{eq}} = \sqrt{5/3}\,r_{\mathrm{rms}}$) and field by $y(u)\equiv \phi(r)/\phi_{\mathrm{bg}}$, the static chameleon Klein–Gordon equation (`2410.17292` Eq. 27) becomes
$$\frac{1}{u^2}\frac{d}{du}\!\left(u^2\frac{dy}{du}\right) = \mathcal{S}_N\,\tilde\rho_N(u) + \kappa_{\mathrm{bg}}^2\bigl(1 - y^{-(n+1)}\bigr), \qquad y'(0)=0, \quad y(\infty)=1,$$
where
$$\mathcal{S}_N \equiv \frac{\bar\rho_N R_{\mathrm{eq}}^2}{M\phi_{\mathrm{bg}}} = \frac{3\,S_{\mathrm{nuc}}}{M\phi_{\mathrm{bg}}}, \qquad \kappa_{\mathrm{bg}}^2 \equiv \frac{n\Lambda^{n+4}R_{\mathrm{eq}}^2}{\phi_{\mathrm{bg}}^{n+2}} = \frac{m_{\mathrm{bg}}^2 R_{\mathrm{eq}}^2}{n+1},$$
and $3\int_0^\infty u^2\tilde\rho_N(u)\,du = 1$. Outside the screening radius, $1 - y(u) \simeq Q_{\mathrm{eff}}\,u^{-1} e^{-\mu_{\mathrm{bg}}(u-1)}$ ($\mu_{\mathrm{bg}} = m_{\mathrm{bg}} R_{\mathrm{eq}}$), defining the effective monopole screening radius $R_{\mathrm{eff}} \equiv Q_{\mathrm{eff}} R_{\mathrm{eq}}$.

We discretize conservatively on a multi-zone adaptive mesh using harmonic-mean spherical conductances $C_{i+1/2} = u_i u_{i+1}/(u_{i+1}-u_i)$ (preserving exact $1/u$ harmonic solutions on arbitrarily stretched grids), a linearized Yukawa Robin boundary condition at $u_{\max}=10^5$, and cancellation-free variational energy-difference $\Delta E$ damped Newton iteration. For $\mathcal{S}_N < 10^{-2}$ (Regime I), we solve directly in the deficit variable $w(u)=1-y(u)$ using `expm1(-(n+1)*log1p(-w))` to maintain full 16-digit float64 precision down to $\mathcal{S}_N \sim 10^{-30}$.

**Uniform-sphere limits:** Unscreened ($\mathcal{S}_N \ll 1$): $Q_{\mathrm{unif}} = \mathcal{S}_N/3 - \mathcal{O}(\mathcal{S}_N^2)$, so $Q_{\mathrm{unif}}\eta = m_N/(4\pi M^2 R_{\mathrm{eq}})$ cancels between $\phi_1$ and $\phi_2$. Transition ($\mathcal{S}_N = 3$): $Q_{\mathrm{unif}}(3) = 0.807548$ (a $19.2\%$ deviation from the piecewise-linear formula $\lambda_N = \min(3/\mathcal{S}_N, 1)$ used in `2207.11633`). Deeply screened ($\mathcal{S}_N \gg 1$): $Q_{\mathrm{unif}} = 1 - 1/(2\mathcal{S}_N) + \mathcal{O}(\mathcal{S}_N^{-2})$ (verified at $\mathcal{S}_N=10^4$: $Q_{\mathrm{unif}}=0.9999500$).

**Closed-form Woods–Saxon nuclear-skin screening-radius theorem:** For a two-parameter Fermi nucleus $\tilde\rho_{\mathrm{WS}}(u) = \tilde\rho_0/[1+\exp((u-c_u)/a_u)]$ ($a=0.523\,\mathrm{fm}$, $a_u = a/R_{\mathrm{eq}}$, $c_u = \sqrt{1 - \frac{7}{3}\pi^2 a_u^2}$), in the deeply screened regime ($\mathcal{S}_N \gg 1$, $\kappa_{\mathrm{bg}}^2 \ll 1$), $\phi$ is pinned near zero for $u < u_c$ ($y(u_c)\approx y'(u_c)\approx 0$) and satisfies $(u^2 y')' = \mathcal{S}_N u^2\tilde\rho_{\mathrm{WS}}(u)$ for $u > u_c$. Integrating with weights $1$ and $1/u$ from $u_c$ to $\infty$ in the exponential tail $\tilde\rho_{\mathrm{WS}}(v) \simeq \tilde\rho_0 e^{-(v-c_u)/a_u}$ yields the closed-form pair:
$$\mathcal{S}_N\tilde\rho_0\,a_u(u_c + a_u)\,e^{-(u_c - c_u)/a_u} = 1, \qquad Q_{\mathrm{WS}}^{\mathrm{ana}}(\mathcal{S}_N) = u_c + a_u + \frac{a_u^2}{u_c + a_u}.$$
Because $y^{-(n+1)}$ drops out outside $u_c$, $Q_{\mathrm{WS}}$ is asymptotically independent of the chameleon exponent $n$: `CHECK 1` confirms $<0.001\%$ agreement with the nonlinear BVP for $\mathcal{S}_N\in[10^4,10^{10}]$ and exponent universality across $n=1,2,4$ to $8\times 10^{-5}$.

### 4. Relativistic Electronic Structure, Multi-Method Cross-Checks, and Uncertainty Budget

Outside the effective screening radius ($r > R_{\mathrm{eff}}$) in Regime II, the chameleon perturbation takes the Yukawa-monopole form
$$\delta\hat H_\phi(r) = -\beta_{\mathrm{D}}\,\eta\,m_e\,\frac{R_{\mathrm{eff}}}{r}\,e^{-m_{\mathrm{bg}}(r - R_{\mathrm{eff}})} = -\beta_{\mathrm{D}}\,\delta Z_{\mathrm{ch}}\,\frac{\alpha}{r}\,e^{-m_{\mathrm{bg}}(r - R_{\mathrm{eff}})}, \qquad \delta Z_{\mathrm{ch}} \equiv \eta\,\frac{R_{\mathrm{eff}}}{r_e},$$
where $r_e = \alpha^2 a_0 = 2.81794\,\mathrm{fm}$ is the classical electron radius. **This immediately explains why `arXiv:2410.17292`'s Sec. V.A.4 / Appendix D.1 inference fails even though $|1-\theta_{\mathrm{nuc}}(1\,\text{\AA})| \sim 10^{-4} \ll 2\times 10^{-3}$ holds:** in atomic units ($e=\hbar=m_e=1$, $c=1/\alpha$), $\beta_{\mathrm{D}} m_e s(r) = -\beta_{\mathrm{D}}\eta (R_{\mathrm{eff}}/r_e)(1/r_{\mathrm{au}})$, which is enhanced over the geometric field ratio $R_{\mathrm{eff}}/a_0$ by $\alpha^{-2} = (137.036)^2 \approx 1.88\times 10^4$ (equivalently $m_e/E_{\mathrm{opt}} \sim (2\text{--}3)\times 10^5$)! Thus a screened heavy nucleus shifts the effective scalar nuclear charge by $\delta Z_{\mathrm{ch}} \approx (1.9\text{--}2.4)\,\eta$ (uniform) or $(3.5\text{--}5.5)\,\eta$ (Woods–Saxon), generating $\mathcal{O}(1)\text{--}\mathcal{O}(16)\,\Delta\eta$ optical clock shifts.

**Baseline DKS solver:** We solve the all-electron relativistic DKS equations in the spurious-state-free Dual-Kinetically-Balanced (DKB) B-spline basis of Shabaev et al. (`arXiv:physics/0308083`) with spectral Gauss–Legendre Hartree integration, SVD Anderson mixing, and a conformally covariant Perdew–Zunger LDA + MacDonald–Vosko relativistic exchange functional (verifying multi-electron optical LPI to $K_{\mathrm{opt}}(\mathrm{LPI}) = 1.00000 \pm 1\times 10^{-5}$ and hyperfine LPI to $K_{\mathrm{hf,el}}(\mathrm{LPI}) = 2.0010\text{--}2.0012$).

**Optical clock shifts ($K_{\mathrm{opt}}$):** By the Hellmann–Feynman theorem applied to self-consistent total energies of the upper ($u$) and lower ($l$) clock configurations (capturing all closed-shell core relaxation), plus nuclear coordinate-radius FNS expansion:
$$K_{\mathrm{opt}} = K_{\mathrm{el}} + K_{\mathrm{fns}}, \qquad K_{\mathrm{el}} = \frac{1}{E_{\mathrm{exp}}}\!\left[\sum_{i\in u} n_i\langle\beta_{\mathrm{D}} m_e\sigma(r)\rangle_i - \sum_{i\in l} n_i\langle\beta_{\mathrm{D}} m_e\sigma(r)\rangle_i\right], \qquad K_{\mathrm{fns}} = \frac{-\bar s_{\mathrm{rad}}/\eta}{E_{\mathrm{exp}}}\,\frac{\partial\Delta E}{\partial\ln R_c}.$$
For $^{1}\mathrm{H}$ $1S\text{--}2S$, the relativistic virial theorem gives $\kappa_{\mathrm{el}} \equiv K_{\mathrm{el}}/(R_N/r_e) = 1.999966$ ($K_{1S\text{--}2S}(1\,\mathrm{fm}) = +0.709726$). For $^{87}\mathrm{Sr}$ ($^1S_0\to{}^3P_0$), the second-order hyperfine-mixing shift conjectured in `2410.17292` Appendix D.2 scales as $A_{\mathrm{hfs}}(5s5p)^2/(\Delta_{\mathrm{FS}}\,\nu_{\mathrm{opt}}) \approx (0.3\,\mathrm{GHz})^2/(5.6\,\mathrm{THz}\times 429.2\,\mathrm{THz}) = 3.74\times 10^{-11}$, ten orders of magnitude below the first-order shift $K_{\mathrm{Sr}}=+1.48$.

**Independent multi-method cross-checks & published relativistic CI+MBPT / BO+RPA benchmarks (`CHECK 2f`):** To independently validate our heavy-atom coefficients and replace speculative error estimates with a quantitatively supported uncertainty budget, we implemented three additional independent relativistic all-electron solvers in the same DKB B-spline basis:
1. **True all-electron relativistic Dirac–Hartree–Fock (DHF):** Nonlocal Slater–Fock exchange via spectral Gauss–Legendre multipole kernels $M^{(k)}$ ($k=0,\dots,6$) with Wigner $3j$ relativistic angular coefficients and Roothaan open-shell coupling (zero self-interaction error; variational consistency verified via Hellmann–Feynman vs finite-difference $dE/dZ$ on $^{171}\mathrm{Yb}^+$ E3: $+9.77229$ vs $+9.77236\,\mathrm{eV}$, difference $6.3\times 10^{-5}\,\mathrm{eV}$).
2. **DHF + Perdew–Zunger correlation (`DHF+PZ`):** Nonlocal Fock exchange plus local dynamical correlation.
3. **DKS-$X\alpha$-Latter ($\alpha_x = 2/3$ and $1.0$):** Local Slater/Kohn–Sham exchange with Latter $-Z_{\mathrm{ion}}/r$ asymptotic correction.

Furthermore, we exploit an **exact mathematical bridge to precision King-plot new-boson spectroscopy**: in searches for a light spin-independent boson of mass $m_\phi\to 0$ mediating a Yukawa potential $V_{ne}(r) = \hbar c\,\alpha_{\mathrm{NP}} e^{-m_\phi r}/r$, the transition sensitivity factor $D_\tau(m_\phi\to 0)$ equals the exact vector nuclear-charge slope $dE_\tau/dZ_{\mathrm{vec}} = -h D_\tau$ (in the $\alpha_{\mathrm{NP}}/\alpha_{\mathrm{EM}}$ normalization of Door et al. `arXiv:2403.07792`, or $-h\alpha_{\mathrm{EM}} D_\tau$ in Hur et al. `2201.03578`, Figueroa et al. `2111.01429`, and Kawasaki et al. `2402.13541`). Because the relativistic scalar-vs-vector difference ($\langle\beta_{\mathrm{D}}/r\rangle$ vs $\langle 1/r\rangle$) is only $0.3\%$ in $^{87}\mathrm{Sr}$, $2.7\%$ in $^{171}\mathrm{Yb}^+$ E2, and $2.5\%$ in $^{171}\mathrm{Yb}^+$ E3, published relativistic many-body King-plot $D_\tau(m_\phi=1\,\mathrm{eV})$ factors provide a **direct, independent ab initio cross-check of BOTH $^{171}\mathrm{Yb}^+$ E2 and $^{171}\mathrm{Yb}^+$ E3**:

| Transition | DKS-LDA (baseline) | Relativistic DHF | DHF + PZ | DKS-$X\alpha$ ($\frac{2}{3}$ / $1$) + Lat | Published Relativistic Many-Body / NIST ($dE/dZ_{\mathrm{vec}}$, eV) | Supported Unc. |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| $^{87}\mathrm{Sr}$ ($dE/dZ$, eV) | $+1.361$ | $+1.203$ | $+1.177$ | $+1.265$ / $+1.401$ | NIST ($\mathrm{Sr\,I\to Y\,II\to Zr\,III}$): **$+1.233$** | **$\pm 15\%$** |
| $^{87}\mathrm{Sr}$ ($K_{\mathrm{el}}$, unif) | $+1.480$ | $+1.308$ | $+1.279$ | $+1.376$ / $+1.523$ | --- | |
| $^{171}\mathrm{Yb}^+$ E2 ($dE/dZ$, eV) | $-1.373$ | $-1.412$ | $-1.635$ | $-0.500^*$ / $-1.666$ | Hur (`2201.03578`) GRASP2018: **$-1.461$**; Hur/Door (`2403.07792`) AMBiT: **$-1.468$**; Figueroa (`2111.01429`, Dzuba–Flambaum) BO+RPA: **$-1.473$**; Kawasaki (`2402.13541`) AMBiT: **$-1.501$** | **$\pm 20\%$** |
| $^{171}\mathrm{Yb}^+$ E2 ($K_{\mathrm{el}}$, unif) | $-1.200$ | $-1.235$ | $-1.427$ | $-0.449^*$ / $-1.451$ | (Secant $Z=70\to 71$: NIST **$-2.1391$**, DHF **$-2.1386$** [$-0.02\%$], DKS-LDA **$-1.9941$** [$-6.8\%$]) | |
| $^{171}\mathrm{Yb}^+$ E3 ($dE/dZ$, eV) | $+8.512$ | $+9.772$ | $+9.834$ | $+8.235$ / $+10.306$ | Kawasaki (`2402.13541`) expanded AMBiT CI+MBPT: **$+8.905$** ($\nu=727\,\mathrm{THz}$); Hur/Door (`2403.07792`) AMBiT CI: **$+10.635$** (notes $\sim 20\%$ core-pol unc.) | **$\pm 30\%$** |
| $^{171}\mathrm{Yb}^+$ E3 ($K_{\mathrm{el}}$, unif) | $+7.962$ | $+9.133$ | $+9.191$ | $+7.695$ / $+9.637$ | (Fixed-core GRASP2018 unrelaxed operator $+22.04\,\mathrm{eV}$; see relaxation diagnosis below) | |

*(Note on $^*$DKS-$X\alpha(2/3)$+Latter for E2: the sharp piecewise Latter kink $\min(V,-Z_{\mathrm{ion}}/r)$ cuts directly through the $5d$ turning point when $\alpha_x=2/3$, distorting $5d$ binding; all smooth variational methods — DKS-LDA, DHF, DHF+PZ, GRASP2018, AMBiT, BO+RPA — cluster tightly within $[-1.63,-1.37]\,\mathrm{eV}$.)*

Two key physical diagnostics emerge from this cross-check:
1. **Resolution of the $\mathrm{Yb\,II}\to\mathrm{Lu\,III}$ E2 tangent-vs-secant discrepancy ($-1.37\,\mathrm{eV}$ vs $-2.14\,\mathrm{eV}$):** Comparing the $Z=70$ tangent derivative $dE_{\mathrm{E2}}/dZ|_{Z=70} = -1.373\,\mathrm{eV}$ against the finite-difference secant $E_{\mathrm{E2}}(\mathrm{Lu\,III}) - E_{\mathrm{E2}}(\mathrm{Yb\,II}) = -2.1391\,\mathrm{eV}$ mixes first-derivative slope with large negative second-derivative curvature ($d^2E_{\mathrm{E2}}/dZ^2 \approx -1.12\,\mathrm{eV}$) caused by $5d$-orbital collapse across $Z=70\to 71\to 72$ (where $5d$ becomes the ground state in $\mathrm{Hf\,IV}$). Comparing **secant-to-secant** removes the curvature mismatch: our relativistic DHF gives $E_{\mathrm{E2}}(\mathrm{Lu\,III}) - E_{\mathrm{E2}}(\mathrm{Yb\,II}) = -2.1386\,\mathrm{eV}$ (**$-0.02\%$** from NIST $-2.1391\,\mathrm{eV}$) and DKS-LDA gives $-1.9941\,\mathrm{eV}$ (**$-6.8\%$**), while at $Z=70$ our tangent slope ($-1.373\,\mathrm{eV}$ DKS-LDA, $-1.412\,\mathrm{eV}$ DHF) agrees with all four published relativistic CI/MCDHF/BO+RPA calculations ($-1.461$ to $-1.501\,\mathrm{eV}$) within $6\text{--}9\%$, firmly supporting a $\pm 20\%$ uncertainty budget on $K_{\mathrm{E2}}$.
2. **Independent validation and core-relaxation physics of $^{171}\mathrm{Yb}^+$ E3:** In $4f^{14}6s\to 4f^{13}6s^2$, the bare frozen-orbital difference $\langle 1/r\rangle_{4f_{7/2}} - \langle 1/r\rangle_{6s} = +36.98\,\mathrm{eV}$ is reduced by **$\sim 75\%$** upon self-consistent inward contraction of the remaining 13 $4f$ electrons and $5s/5p$ shells. This quantitatively explains why Hur et al.'s fixed-core GRASP2018 unrelaxed operator evaluation ($\int\rho_\gamma/r\,dr$ built on frozen $4f^{14}$ core orbitals) yielded $+22.04\,\mathrm{eV}$, whereas **every** relaxed or finite-field relativistic calculation converges to $+8.2\text{--}10.6\,\mathrm{eV}$: DKS-LDA ($+8.51\,\mathrm{eV}$), Kawasaki et al. expanded AMBiT CI+MBPT ($+8.91\,\mathrm{eV}$), our relativistic DHF ($+9.77\,\mathrm{eV}$), DHF+PZ ($+9.83\,\mathrm{eV}$), and Hur/Door finite-field AMBiT CI ($+10.63\,\mathrm{eV}$). Combining this spread with the $\sim 20\%$ core-polarization/RPA uncertainty noted by Door et al. (`2403.07792`) and Kawasaki et al. (`2402.13541`) supports an honest **$\pm 30\%$** uncertainty budget on $K_{\mathrm{E3}}$ (with our DKS-LDA baseline $+7.97$ lying conservatively at the lower edge of the relaxed calculations).

**Hyperfine clock shifts ($K_{\mathrm{hf}}$):** Decomposing the total fractional hyperfine shift into direct, electronic, finite-nuclear-size, and recoil terms,
$$K_{\mathrm{hf}} = \underbrace{-\frac{\langle s\rangle_{\mathrm{mag}}}{\eta}}_{K_{\mathrm{direct}}\to +1} \;+\; \underbrace{K_{\mathrm{scf}}}_{K_{\mathrm{fc}} + K_{\mathrm{core\text{-}relax}}} \;+\; \underbrace{\left(-\frac{\bar s_{\mathrm{rad}}}{\eta}\right)\frac{\partial\ln I_{\mathrm{hfs}}}{\partial\ln R_N}}_{K_{\mathrm{BR+BW}}} \;+\; \underbrace{\left(-\frac{\langle s\rangle_{\mathrm{vol}}}{\eta}\right)\left(-\frac{3m_e}{m_N}\right)}_{K_{\mathrm{rec}}},$$
we find: (i) the negative-energy Dirac-sea contribution to $K_{\mathrm{fc}}$ is small and positive ($+0.0032$ to $+0.0104$); (ii) self-consistent core relaxation cancels $35\text{--}38\%$ of frozen-core $K_{\mathrm{fc}}$ in heavy atoms; (iii) spin-polarized LSDA shifts $K_{\mathrm{hf}}$ by only $-0.2\%$ to $-1.1\%$; (iv) uniform vs surface nuclear magnetization models in $K_{\mathrm{BR+BW}}$ differ by $<0.6\%$ of total $K_{\mathrm{hf}}$; and (v) our independent DHF and DHF+PZ cross-checks (`CHECK 2f`) give $K_{\mathrm{hf}} = +3.618 / +3.315$ ($^{87}\mathrm{Rb}$, vs DKS-LDA $+3.066$), $+3.811 / +3.449$ ($^{133}\mathrm{Cs}$, vs $+3.158$), and $+2.375 / +2.290$ ($^{171}\mathrm{Yb}^+$, vs $+2.062$). Because uncorrelated DHF notoriously underestimates alkali HFS by $22\text{--}35\%$ (giving a more diffuse valence $s$ orbital and larger $K_{\mathrm{scf}}$) while adding PZ correlation moves halfway back toward DKS-LDA (which matches experimental $\nu_{\mathrm{hf}}$ within $6.5\text{--}9.2\%$), the full DKS-LDA to DHF spread supports honest uncertainties of **$\pm 25\%$** on $^{87}\mathrm{Rb}$ and $^{133}\mathrm{Cs}$ HF and **$\pm 20\%$** on $^{171}\mathrm{Yb}^+$ $6s$ HF. Finite Yukawa-mass suppression $f_A(m_{\mathrm{bg}}a_0)$ is tabulated in `CHECK 2e` ($f_A > 0.998$ for $m_{\mathrm{bg}}a_0 \le 10^{-2}$).

### 5. Corrected Core-Electron Self-Screening Threshold $S_{\mathrm{core}}(Z)$ and Coupled Nucleus+Core BVP

The trace of the Dirac electron energy–momentum tensor is $T^{\mu}_{\ \mu,\mathrm{el}} = -m_e\bar\psi\psi = -m_e n_{\mathrm{scalar}}(r)/(4\pi r^2)$, where $n_{\mathrm{scalar}}(r) = \sum_i n_i (G_i^2 - F_i^2)$ is normalized as $\int_0^\infty (G_i^2 + F_i^2)\,dr = 1$. Solving the linearized spherical Poisson equation $(r^2 \phi')' = r^2 \rho_{\mathrm{core}}(r)/M$ with $\rho_{\mathrm{core}}(r) = m_e n_{\mathrm{scalar,core}}(r)/(4\pi r^2)$ and integrating twice from $0$ to $\infty$ yields the exact core-electron potential drop at the origin:
$$\Delta\phi_{\mathrm{core}}(0) = \frac{1}{M}\int_0^\infty r\,\rho_{\mathrm{core}}(r)\,dr = \frac{m_e}{4\pi M}\int_0^\infty \frac{n_{\mathrm{scalar,core}}(r)}{r}\,dr \equiv \frac{S_{\mathrm{core}}(Z)}{M}, \qquad S_{\mathrm{core}}(Z) \equiv \frac{m_e}{4\pi}\sum_{c\in\mathrm{core}}\!\left\langle\frac{\beta_{\mathrm{D}}}{r}\right\rangle_{\!c}.$$
The core-electron screening threshold $\Delta\phi_{\mathrm{core}}(0) = \phi_{\mathrm{bg}}$ therefore occurs at $M\phi_{\mathrm{bg}} = S_{\mathrm{core}}(Z)$ (correcting the missing $1/(4\pi)$ factor in the earlier draft!). Evaluating $S_{\mathrm{core}}(Z)$ from our all-electron DKS core wavefunctions yields:
- $^{87}\mathrm{Rb}$: $\sum_{\mathrm{core}}\langle\beta_{\mathrm{D}}/r\rangle = 189.87\,a_0^{-1} \implies S_{\mathrm{core}} = 2.879\times 10^{10}\,\mathrm{eV}^2$ (vs $S_{\mathrm{nuc}} = 2.345\times 10^{17}\,\mathrm{eV}^2$),
- $^{87}\mathrm{Sr}$: $\sum_{\mathrm{core}}\langle\beta_{\mathrm{D}}/r\rangle = 196.80\,a_0^{-1} \implies S_{\mathrm{core}} = 2.984\times 10^{10}\,\mathrm{eV}^2$ (vs $S_{\mathrm{nuc}} = 2.331\times 10^{17}\,\mathrm{eV}^2$),
- $^{133}\mathrm{Cs}$: $\sum_{\mathrm{core}}\langle\beta_{\mathrm{D}}/r\rangle = 328.06\,a_0^{-1} \implies S_{\mathrm{core}} = 4.975\times 10^{10}\,\mathrm{eV}^2$ (vs $S_{\mathrm{nuc}} = 3.134\times 10^{17}\,\mathrm{eV}^2$),
- $^{171}\mathrm{Yb}^+$: $\sum_{\mathrm{core}}\langle\beta_{\mathrm{D}}/r\rangle = 461.57\,a_0^{-1} \implies S_{\mathrm{core}} = 6.999\times 10^{10}\,\mathrm{eV}^2$ (vs $S_{\mathrm{nuc}} = 3.661\times 10^{17}\,\mathrm{eV}^2$).

As an automated consistency check (`CHECK 3`), solving the core-only BVP in the linearized regime ($M\phi_{\mathrm{bg}} = 2.435\times 10^{16}\,\mathrm{eV}^2 \gg S_{\mathrm{core}}$) gives $1 - y_{\mathrm{core}}(0) = 2.8771\times 10^{-6}$ vs $S_{\mathrm{core}}/(M\phi_{\mathrm{bg}}) = 2.8740\times 10^{-6}$ (relative error $+1.11\times 10^{-3}$).

Solving the full coupled nonlinear BVP with both Woods–Saxon nucleus and 2-point Gauss–Legendre cell-averaged DKS core scalar density (using the physical $\kappa_{\mathrm{bg}}^2$) reveals **close quantitative correspondence** between $M\phi_1$ and the corrected $S_{\mathrm{core}}(Z)$:
1. **Clean Regime II cancellation ($M\phi_1 \gg S_{\mathrm{core}}$):** At $M/M_{\mathrm{Pl}}=10^{-10}$ and $10^{-11}$ (Benchmark B2b, where $M\phi_1 = 4.94\times 10^{11}\,\mathrm{eV}^2 = (7.1\text{--}16.6)\,S_{\mathrm{core}}$), the unscreened core contributes a static $1/r$ tail whose $R_{\mathrm{eff}}\phi_{\mathrm{bg}}$ cancels between $\phi_1$ and $\phi_2$: $R_{\mathrm{diff}}(+\mathrm{core})/R_{\mathrm{diff}}(\text{no core}) = 1.000$ at $10^{-10}$ and $1.001\text{--}1.002$ ($<0.25\%$) at $10^{-11}$.
2. **Species-dependent Regime III onset at $M/M_{\mathrm{Pl}}=10^{-12}$ (Benchmark B3, $M\phi_1 = 4.86\times 10^{10}\,\mathrm{eV}^2$):** With the corrected $S_{\mathrm{core}}(Z)$, $^{87}\mathrm{Sr}$ ($S_{\mathrm{core}}/M\phi_1 = 0.61 < 1$) shifts $R_{\mathrm{diff}}$ by only $+1.6\%$ ($12.40\to 12.60\,\mathrm{fm}$), $^{133}\mathrm{Cs}$ ($S_{\mathrm{core}}/M\phi_1 = 1.02 \approx 1$) shifts by $+9.2\%$ ($13.25\to 14.48\,\mathrm{fm}$), and $^{171}\mathrm{Yb}^+$ ($S_{\mathrm{core}}/M\phi_1 = 1.44 > 1$) screens its $1s^2$ K-shell at $\phi_1$ while remaining unscreened at $\phi_2$, jumping $R_{\mathrm{diff}}$ by **$6.857\times$** ($13.92\to 95.44\,\mathrm{fm}$)!
3. **Deep Regime III breakdown ($M/M_{\mathrm{Pl}}=10^{-13}$):** By $M/M_{\mathrm{Pl}}=10^{-13}$ ($\Lambda=2.0\times 10^{-5}\,\mathrm{eV}$), inner shells are deeply screened across all three heavy species: $R_{\mathrm{diff}} = (25.1\text{--}33.9)\times 10^3\,\mathrm{fm}$ ($0.47\text{--}0.64\,a_0$), $|1-\theta_2(1\,\text{\AA})| = 0.430\text{--}0.521$ (exceeding `2410.17292`'s $2\times 10^{-3}$ field-ratio bound by $>200\times$), and $\langle\theta_{\mathrm{val}}\rangle = 0.055\text{--}0.111$.

### 6. Five Prescribed Physical Benchmarks vs Clock Precision

We evaluate $\Delta\ln(\nu_A/\nu_B)$ across five prescribed benchmarks by solving both the spherical chamber/foil BVP ($R_{\mathrm{foil}}=1\,\mathrm{cm}$ vs $R_{\mathrm{vc}}=50\,\mathrm{cm}$ in XHV $\rho=10^{-15}\,\mathrm{kg/m}^3$, `2410.17292` Sec. V.A) and the intra-atomic nonlinear BVP at both $\phi_1$ and $\phi_2$. For **B2b** and **B3**, we additionally feed the spatially varying differential profile $s(r;\phi_2)-s(r;\phi_1)$ from the coupled nucleus+core BVP directly into the DKS solver for every optical and hyperfine transition:

| Benchmark | $(n,\,\Lambda/\mathrm{eV},\,M/M_{\mathrm{Pl}})$ | $\Delta\eta$ | $^{1}\mathrm{H}$ HF–$1S2S$ | $^{133}\mathrm{Cs}$ HF–$^{87}\mathrm{Sr}$ | $^{171}\mathrm{Yb}^+$ HF–E2 | $^{171}\mathrm{Yb}^+$ HF–E3 | $^{171}\mathrm{Yb}^+$ E3–E2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **B1a** (#11957, unif) | $(1, 10^{-7}, 10^{-6})$ | $4.11\times 10^{-30}$ | $+5.56\times 10^{-30}$ | $+6.89\times 10^{-30}$ | $+1.34\times 10^{-29}$ | $-2.42\times 10^{-29}$ | $+3.76\times 10^{-29}$ |
| **B1b** (#11957, WS) | $(1, 10^{-7}, 10^{-6})$ | $4.11\times 10^{-30}$ | $+5.56\times 10^{-30}$ | $+8.30\times 10^{-30}$ | $+1.89\times 10^{-29}$ | $-4.04\times 10^{-29}$ | $+5.93\times 10^{-29}$ |
| **B2a** (Lab foil II, unif) | $(1, 2.5\times 10^{-5}, 10^{-11})$ | $7.60\times 10^{-21}$ | $+1.03\times 10^{-20}$ | $+1.27\times 10^{-20}$ | $+2.48\times 10^{-20}$ | $-4.48\times 10^{-20}$ | $+6.96\times 10^{-20}$ |
| **B2b** (Lab foil II, WS, no core) | $(1, 2.5\times 10^{-5}, 10^{-11})$ | $7.60\times 10^{-21}$ | $+1.03\times 10^{-20}$ | $(+1.63\pm 1.01)\times 10^{-20}$ | $(+3.87\pm 0.56)\times 10^{-20}$ | $(-8.60\pm 3.28)\times 10^{-20}$ | **$(+1.25\pm 0.33)\times 10^{-19}$** |
| **B2b+core** (Lab foil II, WS + core) | $(1, 2.5\times 10^{-5}, 10^{-11})$ | $7.60\times 10^{-21}$ | $+1.03\times 10^{-20}$ | $+1.63\times 10^{-20}$ | $+3.88\times 10^{-20}$ | $-8.62\times 10^{-20}$ | **$+1.25\times 10^{-19}$** |
| **B3 (+core, mean-field II/III)** | $(1, 2.5\times 10^{-5}, 10^{-12})$ | $2.23\times 10^{-20}$ | $+3.02\times 10^{-20}$ | $+5.91\times 10^{-20}$ | $+7.40\times 10^{-19}$ | $-2.16\times 10^{-18}$ | **$+2.90\times 10^{-18}$**$^\dagger$ |
| *(B3 nucleus-only ref., invalid for Yb$^+$)* | $(1, 2.5\times 10^{-5}, 10^{-12})$ | $2.23\times 10^{-20}$ | *$+3.02\times 10^{-20}$* | *$+5.07\times 10^{-20}$* | *$+1.26\times 10^{-19}$* | *$-2.90\times 10^{-19}$* | *$+4.17\times 10^{-19}$ (withdrawn)* |
| **B4** (Space IPM I, WS) | $(1, 2.4\times 10^{-3}, 10^{-2})$ | $8.71\times 10^{-18}$ | $+2.56\times 10^{-47}$ | $+5.47\times 10^{-45}$ | $+1.05\times 10^{-44}$ | $-1.90\times 10^{-44}$ | $+2.95\times 10^{-44}$ |
| **B5** ($n=2$ foil II, WS) | $(2, 2.0\times 10^{-5}, 10^{-10})$ | $4.51\times 10^{-22}$ | $+6.10\times 10^{-22}$ | $+9.28\times 10^{-22}$ | $+2.14\times 10^{-21}$ | $-4.63\times 10^{-21}$ | $+6.77\times 10^{-21}$ |

*$^\dagger$At B3 ($M/M_{\mathrm{Pl}}=10^{-12}$), $^{171}\mathrm{Yb}^+$ enters semiclassical mean-field Regime III ($1s^2$ K-shell self-screening at $\phi_1$), amplifying $^{171}\mathrm{Yb}^+$ E3–E2 by $6.96\times$ (and shifting $^{171}\mathrm{Yb}^+$ HF by $4.9\times$, since $6s$ samples the interior of the K-shell where $R_{\mathrm{diff,loc}}(r)$ rises from $21\,\mathrm{fm}$ to $95.4\,\mathrm{fm}$). The previous probe-electron value $+4.17\times 10^{-19}$ is withdrawn as a physical prediction at B3; B3 (+core) should be viewed as a mean-field Regime II/III transition benchmark pending a quantum electron-backreaction calculation.*

**Experimental comparison:** Current $^{133}\mathrm{Cs}$ fountain accuracy ($\sim 10^{-16}$) lies $3\text{--}4$ orders of magnitude above the clean Regime II optical–hyperfine signal $(+1.63\pm 1.01)\times 10^{-20}$ at B2b. For optical clocks, $^{171}\mathrm{Yb}^+$ E3/E2 frequency-ratio precision reaches $3.4\times 10^{-17}$ (`arXiv:2010.06620`, Lange et al. PRL 126, 011102) and multiplexed $^{87}\mathrm{Sr}$ differential stability reaches $7.6\times 10^{-21}$ (Bothwell et al. 2022, cited in `2410.17292`). In clean Regime II (**B2b**, core effect $<0.2\%$), the co-located intra-ion $^{171}\mathrm{Yb}^+$ E3/E2 differential shift reaches **$(+1.25\pm 0.33)\times 10^{-19}$** — $16\times$ larger than the single-clock scalar redshift $\Delta\eta=7.60\times 10^{-21}$ and requiring no absolute gravitational-potential calibration.

---

## Verification

All numerical calculations, analytical theorems, convergence studies, multi-method DHF/DKS cross-checks, corrected $S_{\mathrm{core}}$ checks, and coupled nucleus+core BVP benchmarks are reproduced end-to-end by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, exits `0` in ~48 s). Key automated assertions verified:

1. **Nonlinear chameleon BVP & Woods–Saxon theorem (`CHECK 1`):** Newton relative residuals $<10^{-11}$ across $\mathcal{S}_N\in[10^{-3},10^{10}]$; unscreened limit to $<10^{-5}$; transition value $Q_{\mathrm{unif}}(3)=0.807548$; thin-shell match $1-Q_{\mathrm{unif}}(10^4)=0.5/\mathcal{S}_N$ to $<10^{-7}$; closed-form Woods–Saxon law $Q_{\mathrm{WS}}^{\mathrm{ana}}$ matches nonlinear BVP to $<0.001\%$ for $\mathcal{S}_N\ge 10^4$; exponent universality across $n=1,2,4$ to $<10^{-4}$.
2. **Multi-electron LPI & Dirac cancellation (`CHECK 2a, 2c`):** Uniform conformal shifts reproduce $K_{\mathrm{opt}}(\mathrm{LPI}) = 1.00000 \pm 1\times 10^{-5}$ ($^{87}\mathrm{Sr}$, $^{171}\mathrm{Yb}^+$ E2 & E3) and $K_{\mathrm{hf,el}}(\mathrm{LPI}) = 2.0010\text{--}2.0012$ ($^{1}\mathrm{H}, ^{87}\mathrm{Rb}, ^{133}\mathrm{Cs}, ^{171}\mathrm{Yb}^+$); pure interior step gives $|K_{\mathrm{step}}| \le 1.54\times 10^{-3}$ across all species ($1.07\times 10^{-5}$ in $^{1}\mathrm{H}$).
3. **Basis convergence & LSDA (`CHECK 2c, 2d`):** Basis refinement (`n_in=6,n_out=42,k=6` vs `10,55,7`) shifts $^{87}\mathrm{Sr}$ $K_{\mathrm{el}}$ by $3.09\times 10^{-6}$ and $^{171}\mathrm{Yb}^+$ $K_{\mathrm{fc}}$ by $3.97\times 10^{-6}$; spin-polarized LSDA agrees with restricted DKS $K_{\mathrm{hf}}$ within $0.2\text{--}1.1\%$.
4. **Independent multi-method atomic cross-checks & uncertainty budget (`CHECK 2f`):** Variational DHF Hellmann–Feynman vs finite-difference $dE/dZ$ on $^{171}\mathrm{Yb}^+$ E3 agrees to $6.3\times 10^{-5}\,\mathrm{eV}$; $\mathrm{Yb\,II}\to\mathrm{Lu\,III}$ E2 secant agrees with NIST ($-2.1391\,\mathrm{eV}$) to $-0.02\%$ in DHF ($-2.1386\,\mathrm{eV}$) and $-6.8\%$ in DKS-LDA ($-1.9941\,\mathrm{eV}$); all DHF, DHF+PZ, NIST, and published relaxed CI+MBPT / BO+RPA values for $^{87}\mathrm{Sr}$, $^{171}\mathrm{Yb}^+$ E2, $^{171}\mathrm{Yb}^+$ E3, $^{87}\mathrm{Rb}$, $^{133}\mathrm{Cs}$, and $^{171}\mathrm{Yb}^+$ HF fall inside our stated $\pm 15\text{--}30\%$ uncertainty budgets.
5. **Corrected $S_{\mathrm{core}}$ & coupled nucleus+core BVP (`CHECK 3`):** Linearized core-only BVP verifies $1-y_{\mathrm{core}}(0) = S_{\mathrm{core}}/(M\phi_{\mathrm{bg}})$ with the exact $1/(4\pi)$ factor to $+1.11\times 10^{-3}$; strict monotonicity $R_{\mathrm{eff}}(\phi_2)\phi_2 \ge R_{\mathrm{eff}}(\phi_1)\phi_1$ verified everywhere; Regime II cancellation $<0.25\%$ and $|1-\theta_{\mathrm{nuc}}(1\,\text{\AA})|<2\times 10^{-3}$ at $M/M_{\mathrm{Pl}}=10^{-11}$; Regime III $|1-\theta_2(1\,\text{\AA})|>0.43$ at $M/M_{\mathrm{Pl}}=10^{-13}$.
6. **Five prescribed benchmarks including self-consistent nucleus+core B2b & B3 (`CHECK 4`):** B2b agrees with B2b+core to $<0.2\%$; B3+core verifies the $6.96\times$ K-shell screening enhancement in $^{171}\mathrm{Yb}^+$ E3–E2 ($+4.17\times 10^{-19}\to +2.90\times 10^{-18}$); B4 space IPM stays $<3\times 10^{-44}$.

### Verbatim output of `python3 verify.py`

```text
================================================================================
PC-2481 VERIFICATION SUITE (REV. 2): INTRA-ATOMIC CHAMELEON CLOCK SHIFTS
================================================================================

[CHECK 1] Nonlinear Chameleon BVP (Uniform & Woods-Saxon) + Exponent Universality
  87Sr WS: R_eq=5.4532 fm, c=4.8413 fm, a=0.5230 fm, rho0_tilde=1.28151
       S_N |    Q_unif |  Q_WS_num |  Q_WS_ana |  rel_err |  <y-1>_WS
   1.0e-03 |  0.000333 |  0.000333 |       --- |      --- | -0.000405
   1.0e-01 |  0.033333 |  0.033333 |       --- |      --- | -0.040465
   1.0e+00 |  0.333333 |  0.333333 |       --- |      --- | -0.404653
   3.0e+00 |  0.807548 |  0.790948 |       --- |      --- | -0.909102
   1.0e+01 |  0.948193 |  0.992405 |       --- |      --- | -0.982046
   1.0e+02 |  0.994986 |  1.251159 |   1.25275 | +0.1268% | -0.998438
   1.0e+04 |  0.999950 |  1.723236 |   1.72324 | -0.0000% | -0.999985
   1.0e+06 |  1.000000 |  2.186728 |   2.18673 | -0.0001% | -1.000000
   1.0e+08 |  1.000000 |  2.646006 |   2.64601 | +0.0000% | -1.000000
   1.0e+10 |  1.000000 |  3.102436 |   3.10246 | +0.0008% | -1.000000
  Exponent universality (S_N=1e6, WS 87Sr): n=1: 2.186728, n=2: 2.186728, n=4: 2.186647 [PASS]

[CHECK 2] All-Electron Relativistic DKS: Exact LPI, Dirac Cancellation & K_A Decomposition
  [2a] Exact Multi-Electron Optical LPI Check (uniform s = +/- eta, expect K_opt = +1.0000):
       87Sr_clock : K_opt(LPI) = +1.000005 [PASS]
       171Yb+_E2  : K_opt(LPI) = +0.999994 [PASS]
       171Yb+_E3  : K_opt(LPI) = +0.999991 [PASS]
  [2b] Optical Clock Sensitivity Coefficients (Uniform Nucleus, Regime II, m_bg*a0 << 1):
       1H_1fm     1S-2S: R_N=1.0000 fm, dE/deta=+7.24233 eV, K_opt=+0.709726, kappa_el=+1.999966
       1H         1S-2S: R_N=1.0862 fm, dE/deta=+7.86693 eV, K_opt=+0.770935, kappa_el=+1.999966
       87Sr_clock : R_N=5.453 fm, dE/dZ_vec=+1.3614 eV, dE/deta=+2.6270 eV, K_el=+1.4799, K_fns=-8.044e-05, K_opt=+1.4799
       171Yb+_E2  : R_N=6.830 fm, dE/dZ_vec=-1.3725 eV, dE/deta=-3.4172 eV, K_el=-1.2004, K_fns=-1.326e-03, K_opt=-1.2017
       171Yb+_E3  : R_N=6.830 fm, dE/dZ_vec=+8.5124 eV, dE/deta=+21.1439 eV, K_el=+7.9620, K_fns=+3.146e-03, K_opt=+7.9652
       87Sr 3P0 2nd-order hyperfine-mixing fractional scale: 3.74e-11 (<< |K_Sr|=1.48) [PASS]
  [2c] Hyperfine Clock Sensitivity Coefficients (Uniform Nucleus, Regime II, m_bg*a0 << 1):
       1H_1fm    : nu0= 1.4212 GHz (exp  1.4204), LPI=+2.00100, K_step=+1.07e-05, K_fc=+1.0646 (neg=+0.0032), K_scf=+1.0646, BR+BW=-0.0000/-0.0000, K_hf=+2.0629
       1H        : nu0= 1.4212 GHz (exp  1.4204), LPI=+2.00100, K_step=+1.27e-05, K_fc=+1.1564 (neg=+0.0035), K_scf=+1.1563, BR+BW=-0.0000/-0.0000, K_hf=+2.1547
       87Rb      : nu0= 7.4611 GHz (exp  6.8347), LPI=+2.00100, K_step=+4.65e-04, K_fc=+3.1724 (neg=+0.0104), K_scf=+2.0773, BR+BW=-0.0113/-0.0129, K_hf=+3.0661, K_LSDA=+3.0328
       133Cs     : nu0= 9.7913 GHz (exp  9.1926), LPI=+2.00101, K_step=+8.82e-04, K_fc=+3.3592 (neg=+0.0080), K_scf=+2.1849, BR+BW=-0.0273/-0.0308, K_hf=+3.1576, K_LSDA=+3.1253
       171Yb+_6s : nu0=13.7876 GHz (exp 12.6428), LPI=+2.00123, K_step=+1.54e-03, K_fc=+1.8107 (neg=+0.0054), K_scf=+1.1172, BR+BW=-0.0548/-0.0607, K_hf=+2.0624, K_LSDA=+2.0574
  [2d] Basis-Set Convergence Check (n_in=6,n_out=42,k=6 vs n_in=10,n_out=55,k=7):
       87Sr K_el rel_diff = 3.09e-06, 171Yb+ K_fc rel_diff = 3.97e-06 [PASS]
  [2e] Finite Yukawa-Mass Suppression f_A(m_bg * a0) (electronic term):
        m_bg*a0 |  1H 1S-2S |  87Sr opt |    Yb+ E2 |    Yb+ E3 |  133Cs HF |    Yb+ HF
        1.0e-04 |   1.00000 |   1.00000 |   1.00000 |   1.00000 |   1.00000 |   1.00000
        1.0e-02 |   0.99971 |   0.99888 |   0.99952 |   0.99980 |   0.99891 |   0.99955
        1.0e-01 |   0.97715 |   0.91935 |   0.95978 |   0.98254 |   0.92285 |   0.96357
        3.0e-01 |   0.87049 |   0.61929 |   0.75247 |   0.88388 |   0.64681 |   0.79286
        1.0e+00 |   0.53012 |   0.13085 |   0.10351 |   0.46071 |   0.21245 |   0.33987
        3.0e+00 |   0.18861 |   0.04235 |  -0.12008 |  -0.02362 |   0.08602 |   0.12294
        1.0e+01 |   0.03247 |   0.03966 |  -0.07132 |  -0.13087 |   0.04520 |   0.06405

  [2f] Independent Multi-Method Atomic Cross-Checks (DHF, DHF+PZ, DKS-Xa, NIST & Published CI+MBPT):
       DHF variational check (171Yb+ E3): HF dE/dZ=+9.77229 eV vs FD=+9.77236 eV (diff=6.3e-05) [PASS]
       Transition  |    DKS-LDA |        DHF |     DHF+PZ |   Xa(2/3)L |   Xa(1.0)L |    Lit / NIST dE/dZ (eV)
       87Sr_clock  |    +1.3614 |    +1.2034 |    +1.1768 |    +1.2647 |    +1.4010 |              NIST +1.233
         (K_el)    |    +1.4799 |    +1.3084 |    +1.2792 |    +1.3761 |    +1.5231 |  budget: +/-15%
       171Yb+_E2   |    -1.3725 |    -1.4121 |    -1.6347 |    -0.4995 |    -1.6655 |      CI/RPA -1.47..-1.50
         (K_el)    |    -1.2004 |    -1.2354 |    -1.4273 |    -0.4486 |    -1.4513 |  budget: +/-20%
       171Yb+_E3   |    +8.5124 |    +9.7723 |    +9.8336 |    +8.2347 |   +10.3062 |      AMBiT +8.90..+10.63
         (K_el)    |    +7.9620 |    +9.1326 |    +9.1914 |    +7.6949 |    +9.6365 |  budget: +/-30%
       Yb II->Lu III E2 secant (70->71): NIST=-2.1391 eV | DHF=-2.1386 eV (-0.02%) | DKS-LDA=-1.9941 eV (-6.8%) [PASS]
       Yb+ E2 Z=70 tangent vs published CI/RPA: DKS-LDA=-1.372, DHF=-1.412, GRASP=-1.461, AMBiT=-1.468, BO+RPA=-1.473, Kaw=-1.501 eV [PASS]
       Yb+ E3 Z=70 relaxation check: bare frozen-orbital <1/r>_4f-<1/r>_6s=+36.98 eV -> relaxed DKS=+8.51, Kaw=+8.90, DHF=+9.77, AMBiT=+10.63 eV (fixed-core GRASP=+22.04 eV) [PASS]
       Hyperfine multi-method cross-check (K_hf = 1 + K_scf + K_brbw + K_rec):
       87Rb      : DKS-LDA=+3.0661, DHF+PZ=+3.3153 (nu=5.21 GHz), DHF=+3.6176 (nu=4.51 GHz) | budget: +/-25% [PASS]
       133Cs     : DKS-LDA=+3.1576, DHF+PZ=+3.4489 (nu=6.93 GHz), DHF=+3.8105 (nu=5.93 GHz) | budget: +/-25% [PASS]
       171Yb+_6s : DKS-LDA=+2.0624, DHF+PZ=+2.2904 (nu=10.58 GHz), DHF=+2.3745 (nu=9.93 GHz) | budget: +/-20% [PASS]

[CHECK 3] Corrected Core-Electron Threshold S_core(Z) & Coupled Nucleus+Core BVP
  Linearized core-only 1/(4*pi) identity (171Yb+): BVP w(0)=2.877141e-06 vs S_core/(M*phi)=2.873960e-06 (rel_err=+1.11e-03) [PASS]
  87Rb  : S_nuc = 2.345e+17 eV^2, S_core = 2.879e+10 eV^2 (sum_core<beta/r> = 189.87 a0^-1)
  87Sr  : S_nuc = 2.331e+17 eV^2, S_core = 2.984e+10 eV^2 (sum_core<beta/r> = 196.80 a0^-1)
    M/Mpl=1e-10, Lam=2.5e-05: R_diff(no)=  9.32 fm, R_diff(+core)=     9.32 fm (ratio=  1.000), |1-th2(1A)|=1.388e-04, <th_val>(2)=0.9994
    M/Mpl=1e-11, Lam=2.5e-05: R_diff(no)= 10.71 fm, R_diff(+core)=    10.72 fm (ratio=  1.001), |1-th2(1A)|=6.871e-04, <th_val>(2)=0.9976
    M/Mpl=1e-12, Lam=2.5e-05: R_diff(no)= 12.40 fm, R_diff(+core)=    12.60 fm (ratio=  1.016), |1-th2(1A)|=1.611e-02, <th_val>(2)=0.9463
    M/Mpl=1e-13, Lam=2.0e-05: R_diff(no)= 14.35 fm, R_diff(+core)= 25090.93 fm (ratio=1748.044), |1-th2(1A)|=4.303e-01, <th_val>(2)=0.0548
  133Cs : S_nuc = 3.134e+17 eV^2, S_core = 4.975e+10 eV^2 (sum_core<beta/r> = 328.06 a0^-1)
    M/Mpl=1e-10, Lam=2.5e-05: R_diff(no)= 10.18 fm, R_diff(+core)=    10.18 fm (ratio=  1.000), |1-th2(1A)|=1.680e-04, <th_val>(2)=0.9995
    M/Mpl=1e-11, Lam=2.5e-05: R_diff(no)= 11.57 fm, R_diff(+core)=    11.58 fm (ratio=  1.001), |1-th2(1A)|=9.626e-04, <th_val>(2)=0.9977
    M/Mpl=1e-12, Lam=2.5e-05: R_diff(no)= 13.25 fm, R_diff(+core)=    14.48 fm (ratio=  1.092), |1-th2(1A)|=2.350e-02, <th_val>(2)=0.9453
    M/Mpl=1e-13, Lam=2.0e-05: R_diff(no)= 15.20 fm, R_diff(+core)= 32647.39 fm (ratio=2147.887), |1-th2(1A)|=5.208e-01, <th_val>(2)=0.1111
  171Yb : S_nuc = 3.661e+17 eV^2, S_core = 6.999e+10 eV^2 (sum_core<beta/r> = 461.57 a0^-1)
    M/Mpl=1e-10, Lam=2.5e-05: R_diff(no)= 10.86 fm, R_diff(+core)=    10.86 fm (ratio=  1.000), |1-th2(1A)|=1.924e-04, <th_val>(2)=0.9994
    M/Mpl=1e-11, Lam=2.5e-05: R_diff(no)= 12.24 fm, R_diff(+core)=    12.26 fm (ratio=  1.002), |1-th2(1A)|=1.199e-03, <th_val>(2)=0.9967
    M/Mpl=1e-12, Lam=2.5e-05: R_diff(no)= 13.92 fm, R_diff(+core)=    95.44 fm (ratio=  6.857), |1-th2(1A)|=2.985e-02, <th_val>(2)=0.9204
    M/Mpl=1e-13, Lam=2.0e-05: R_diff(no)= 15.86 fm, R_diff(+core)= 33926.67 fm (ratio=2138.635), |1-th2(1A)|=5.080e-01, <th_val>(2)=0.0991

[CHECK 4] Five Prescribed Benchmarks: Differential Clock Shifts Delta ln(nu_A / nu_B)

  === B1a: Issue #11957 Params (Uniform Nucleus) ===
  n=1, Lam=1.00e-07 eV, M/M_Pl=1.0e-06, phi_1=1.000e-08, phi_2=2.000e-08 eV, Delta_eta=4.106e-30
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +5.5554e-30  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +6.8892e-30  (K_diff =   +1.678)
    87Rb_HF      - 87Sr_opt     : Delta =  +6.5132e-30  (K_diff =   +1.586)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +1.3403e-29  (K_diff =   +3.264)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -2.4237e-29  (K_diff =   -5.903)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +3.7640e-29  (K_diff =   +9.167)
    171Yb+_E3    - 87Sr_opt     : Delta =  +2.6629e-29  (K_diff =   +6.485)

  === B1b: Issue #11957 Params (Woods-Saxon Nucleus) ===
  n=1, Lam=1.00e-07 eV, M/M_Pl=1.0e-06, phi_1=1.000e-08, phi_2=2.000e-08 eV, Delta_eta=4.106e-30
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +5.5554e-30  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +8.3048e-30  (K_diff =   +2.022)
    87Rb_HF      - 87Sr_opt     : Delta =  +8.2492e-30  (K_diff =   +2.009)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +1.8870e-29  (K_diff =   +4.596)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -4.0381e-29  (K_diff =   -9.834)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +5.9252e-29  (K_diff =  +14.430)
    171Yb+_E3    - 87Sr_opt     : Delta =  +4.1218e-29  (K_diff =  +10.038)

  === B2a: Unexcluded Lab Foil Clean Regime II (Uniform) ===
  n=1, Lam=2.50e-05 eV, M/M_Pl=1.0e-11, phi_1=2.027e-05, phi_2=2.053e-04 eV, Delta_eta=7.598e-21
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +1.0281e-20  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +1.2747e-20  (K_diff =   +1.678)
    87Rb_HF      - 87Sr_opt     : Delta =  +1.2052e-20  (K_diff =   +1.586)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +2.4800e-20  (K_diff =   +3.264)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -4.4848e-20  (K_diff =   -5.903)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +6.9648e-20  (K_diff =   +9.167)
    171Yb+_E3    - 87Sr_opt     : Delta =  +4.9274e-20  (K_diff =   +6.485)

  === B2b: Unexcluded Lab Foil Clean Regime II (WS, nucleus-only, with atomic unc.) ===
  n=1, Lam=2.50e-05 eV, M/M_Pl=1.0e-11, phi_1=2.027e-05, phi_2=2.053e-04 eV, Delta_eta=7.598e-21
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta = +1.0281e-20 +/- 3.32e-23  (K_diff =   +1.353 +/- 0.00)
    133Cs_HF     - 87Sr_opt     : Delta = +1.6270e-20 +/- 1.01e-20  (K_diff =   +2.141 +/- 1.34)
    87Rb_HF      - 87Sr_opt     : Delta = +1.6535e-20 +/- 1.02e-20  (K_diff =   +2.176 +/- 1.34)
    171Yb+_HF    - 171Yb+_E2    : Delta = +3.8744e-20 +/- 5.55e-21  (K_diff =   +5.099 +/- 0.73)
    171Yb+_HF    - 171Yb+_E3    : Delta = -8.6025e-20 +/- 3.28e-20  (K_diff =  -11.322 +/- 4.32)
    171Yb+_E3    - 171Yb+_E2    : Delta = +1.2477e-19 +/- 3.27e-20  (K_diff =  +16.422 +/- 4.30)
    171Yb+_E3    - 87Sr_opt     : Delta = +8.6334e-20 +/- 3.27e-20  (K_diff =  +11.363 +/- 4.30)

  === B2b+core: Clean Regime II (WS + Self-Consistent Core Electrons) ===
  n=1, Lam=2.50e-05 eV, M/M_Pl=1.0e-11, phi_1=2.027e-05, phi_2=2.053e-04 eV, Delta_eta=7.598e-21
  Single-clock K: 87Sr=+2.909, 87Rb=+5.085, 133Cs=+5.051, Yb+ HF=+2.948, E2=-2.156, E3=+14.294
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +1.0282e-20  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +1.6276e-20  (K_diff =   +2.142)
    87Rb_HF      - 87Sr_opt     : Delta =  +1.6534e-20  (K_diff =   +2.176)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +3.8780e-20  (K_diff =   +5.104)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -8.6205e-20  (K_diff =  -11.346)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +1.2499e-19  (K_diff =  +16.450)
    171Yb+_E3    - 87Sr_opt     : Delta =  +8.6504e-20  (K_diff =  +11.385)

  === B3 (nucleus-only reference, invalid for Yb+): M/M_Pl=1e-12 ===
  n=1, Lam=2.50e-05 eV, M/M_Pl=1.0e-12, phi_1=1.996e-05, phi_2=7.428e-05 eV, Delta_eta=2.230e-20
  Single-clock K: 87Sr=+3.365, 87Rb=+5.729, 133Cs=+5.639, Yb+ HF=+3.218, E2=-2.448, E3=+16.229
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +3.0184e-20  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +5.0701e-20  (K_diff =   +2.273)
    87Rb_HF      - 87Sr_opt     : Delta =  +5.2707e-20  (K_diff =   +2.363)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +1.2638e-19  (K_diff =   +5.666)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -2.9019e-19  (K_diff =  -13.010)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +4.1657e-19  (K_diff =  +18.677)
    171Yb+_E3    - 87Sr_opt     : Delta =  +2.8691e-19  (K_diff =  +12.864)

  === B3 (+core, self-consistent mean-field Regime II/III transition): M/M_Pl=1e-12 ===
  n=1, Lam=2.50e-05 eV, M/M_Pl=1.0e-12, phi_1=1.996e-05, phi_2=7.428e-05 eV, Delta_eta=2.230e-20
  Single-clock K: 87Sr=+3.420, 87Rb=+5.802, 133Cs=+6.067, Yb+ HF=+15.850, E2=-17.334, E3=+112.609
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +3.0184e-20  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +5.9059e-20  (K_diff =   +2.648)
    87Rb_HF      - 87Sr_opt     : Delta =  +5.3136e-20  (K_diff =   +2.382)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +7.4016e-19  (K_diff =  +33.184)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -2.1582e-18  (K_diff =  -96.759)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +2.8983e-18  (K_diff = +129.943)
    171Yb+_E3    - 87Sr_opt     : Delta =  +2.4354e-18  (K_diff = +109.190)
  [B3 Core Audit] 171Yb+ E3-E2 shifts by 6.96x (+4.166e-19 -> +2.898e-18) when core electrons are included! [PASS]

  === B4: Dark-Energy Space IPM Regime I (Unscreened, Deficit BVP) ===
  n=1, Lam=2.40e-03 eV, M/M_Pl=1.0e-02, phi_1=1.916e-02, phi_2=2.121e+08 eV, Delta_eta=8.710e-18
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +2.5618e-47  (K_diff =   +0.000)
    133Cs_HF     - 87Sr_opt     : Delta =  +5.4724e-45  (K_diff =   +0.000)
    87Rb_HF      - 87Sr_opt     : Delta =  +2.5918e-45  (K_diff =   +0.000)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +1.0490e-44  (K_diff =   +0.000)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -1.8968e-44  (K_diff =   -0.000)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +2.9458e-44  (K_diff =   +0.000)
    171Yb+_E3    - 87Sr_opt     : Delta =  +2.3178e-44  (K_diff =   +0.000)

  === B5: Higher Exponent n=2 Lab Foil Regime II (Woods-Saxon) ===
  n=2, Lam=2.00e-05 eV, M/M_Pl=1.0e-10, phi_1=1.932e-05, phi_2=1.292e-04 eV, Delta_eta=4.512e-22
    1H_HF(1fm)   - 1H_1S2S(1fm) : Delta =  +6.1047e-22  (K_diff =   +1.353)
    133Cs_HF     - 87Sr_opt     : Delta =  +9.2822e-22  (K_diff =   +2.057)
    87Rb_HF      - 87Sr_opt     : Delta =  +9.2858e-22  (K_diff =   +2.058)
    171Yb+_HF    - 171Yb+_E2    : Delta =  +2.1401e-21  (K_diff =   +4.743)
    171Yb+_HF    - 171Yb+_E3    : Delta =  -4.6341e-21  (K_diff =  -10.271)
    171Yb+_E3    - 171Yb+_E2    : Delta =  +6.7742e-21  (K_diff =  +15.014)
    171Yb+_E3    - 87Sr_opt     : Delta =  +4.7043e-21  (K_diff =  +10.427)

================================================================================
ALL VERIFICATION CHECKS PASSED (exit 0) in 48.28s!
================================================================================
```

---

## Sources

All sources listed below were directly opened and verified from their primary arXiv source files, arXiv metadata, GitHub API records, or live NIST ASD queries:

1. **H. Lévy and J.-P. Uzan**, *Testing screened scalar-tensor theories of gravity with atomic clocks*, Phys. Rev. D **111**, 064012 (2025), [`arXiv:2410.17292`](https://arxiv.org/abs/2410.17292), DOI: `10.1103/PhysRevD.111.064012` — Einstein-frame action, chameleon static equation, and redshift formalism; laboratory foil setup (Sec. V.A.2–V.A.3, Fig. 3); nuclear screening calculation (Sec. V.A.4, Fig. 4); optical transition perturbation analysis and open differential clock questions (Appendix D).
2. **J.-P. Uzan and H. Lévy**, *Scalar-tensor theories at different scales: averaging the scalar sector*, Phys. Rev. D (2025), [`arXiv:2505.03909`](https://arxiv.org/abs/2505.03909) — Companion macroscopic coarse-graining analysis of nonlinear chameleon vs linear Yukawa media.
3. **J.-P. Uzan**, *Fundamental constants: from measurement to the universe, a window on gravitation and cosmology*, Living Rev. Relativ. (2025), [`arXiv:2410.07281`](https://arxiv.org/abs/2410.07281) — Sec. `sec_cham` posing the intra-atomic nuclear-screening problem for atomic clock redshift tests.
4. **M. Door, C.-H. Yeh, M. Heinz, F. Kirk, C. Lyu, T. Miyagi, J. C. Berengut et al.**, *Probing new bosons and nuclear structure with ytterbium isotope shifts*, Phys. Rev. Lett. (2025), [`arXiv:2403.07792`](https://arxiv.org/abs/2403.07792) — Published `AMBiT` finite-field relativistic CI $D_\tau(m_\phi=1\,\mathrm{eV})$ sensitivity factors for $^{171}\mathrm{Yb}^+$ E2 ($\beta$) and E3 ($\gamma$) (Eq. 1, Appendix atomic theory, Table XV `tab:mphi-Dcoeffs`) and core-polarization uncertainty discussion.
5. **A. Kawasaki, T. Kobayashi, A. Nishiyama, T. Tanabe, and M. Yasuda**, *Isotope-shift analysis with the $4f^{14}6s^2\,{}^1S_0 - 4f^{13}5d6s^2(J=2)$ transition in ytterbium*, Phys. Rev. A (2024), [`arXiv:2402.13541`](https://arxiv.org/abs/2402.13541) — Expanded-basis `AMBiT` CI+MBPT $D_{436}$ (E2) and $D_{467}$ (E3) calculations (Sec. `SecTheoryCalc`, Table `tableTheoryCalc`).
6. **J. Hur, D. P. L. Aude Craik, I. Counts, E. Knyazev, L. Caldwell, C. Leung, S. Pandey, J. C. Berengut et al.**, *Evidence of Two-Source King Plot Nonlinearity in Spectroscopic Search for New Boson*, Phys. Rev. Lett. **128**, 163201 (2022), [`arXiv:2201.03578`](https://arxiv.org/abs/2201.03578) — Both `AMBiT` (finite-field CI) and `GRASP2018` (fixed-core MCDHF+CI) $D_\beta$ (E2) and $D_\gamma$ (E3) factors (Sec. `sec:ASC`, Table S1 `tab:el_factors_1`).
7. **N. L. Figueroa, J. C. Berengut, V. A. Dzuba, V. V. Flambaum, D. Budker, and D. Antypas**, *Precision Determination of Isotope Shifts in Ytterbium and Implications for New Physics*, Phys. Rev. Lett. **128**, 073001 (2022), [`arXiv:2111.01429`](https://arxiv.org/abs/2111.01429) — Relativistic Brueckner-orbital + RPA (BO+RPA) $D_{6s}, D_{5d_{3/2}}$ calculations for $^{171}\mathrm{Yb}^+$ E2 (Table `t:dybii`).
8. **J. C. Berengut, D. Budker, C. Delaunay, V. V. Flambaum, C. Frugiuele, E. Fuchs, C. Grojean, R. Harnik, R. Ozeri, G. Perez, and Y. Soreq**, *Probing New Long-Range Interactions by Isotope Shift Spectroscopy*, Phys. Rev. Lett. **120**, 091801 (2018), [`arXiv:1704.05068`](https://arxiv.org/abs/1704.05068) — Massless Yukawa $m_\phi\to 0$ nuclear-charge shift equivalence (Appendix `app:Ximassless`).
9. **P. Brax and C. Burrage**, *Atomic Precision Tests and Light Scalar Couplings*, Phys. Rev. D **83**, 035020 (2011), [`arXiv:1010.5108`](https://arxiv.org/abs/1010.5108) — Unscreened hydrogen $1S\text{--}2S$ scalar perturbation benchmark.
10. **L. K. Wong and A.-C. Davis**, *One-electron atoms in screened modified gravity*, Phys. Rev. D **95**, 104010 (2017), [`arXiv:1703.05659`](https://arxiv.org/abs/1703.05659) — Jordan- vs Einstein-frame one-electron atomic treatment.
11. **C. Burrage and J. Sakstein**, *Tests of Chameleon Gravity*, Living Rev. Relativ. **21**, 1 (2018), [`arXiv:1709.09071`](https://arxiv.org/abs/1709.09071) — Experimental bounds on chameleon parameter space $(n,\Lambda,M)$.
12. **P. Brax, A.-C. Davis, and B. Elder**, *Hide and Seek: Screened Scalar Fields in Hydrogen and Muonium*, Phys. Rev. D **107**, 044008 (2023), [`arXiv:2207.11633`](https://arxiv.org/abs/2207.11633) — Piecewise-linear screened-nucleus approximation for hydrogen and muonium $1S\text{--}2S$.
13. **R. Lange, N. Huntemann, J. M. Rahm, C. Sanner, H. Shao, B. Lipphardt, Chr. Tamm, S. Weyers, and E. Peik**, *Improved limits for violations of local position invariance from atomic clock comparisons*, Phys. Rev. Lett. **126**, 011102 (2021), [`arXiv:2010.06620`](https://arxiv.org/abs/2010.06620) — Experimental $^{171}\mathrm{Yb}^+$ E3/E2 frequency ratio uncertainty $3.4\times 10^{-17}$ and $\nu_{\mathrm{E3}} = 642\,121\,496\,772\,645.10(8)\,\mathrm{Hz}$.
14. **V. M. Shabaev, I. I. Tupitsyn, V. A. Yerokhin, G. Plunien, and G. Soff**, *Dual kinetic balance approach to basis set expansions for the Dirac equation*, Phys. Rev. Lett. **93**, 130405 (2004), [`arXiv:physics/0308083`](https://arxiv.org/abs/physics/0308083) — Spurious-state-free DKB B-spline Dirac basis construction.
15. **Physics Commons GitHub Issues on PC-2481**:
    - Accepted submission [#11957](https://github.com/OpenRSI-Foundation/physics-commons/issues/11957) (revised `proof.md` at commit `d4423a71`): nonrelativistic hydrogen upper bound $|\Delta\ln(\nu_{\mathrm{hf}}/\nu_{1S\text{--}2S})|<1.07\times 10^{-27}$ at $(n=1, \Lambda=10^{-7}\,\mathrm{eV}, \beta=10^6)$.
    - Upheld challenge [#14516](https://github.com/OpenRSI-Foundation/physics-commons/issues/14516): documents the $1\,\mathrm{fm}$ vs $1\,\text{\AA}$ contradiction, non-monotonic Fig. 4 curve, and $0.631\,\mathrm{u}$ sphere mass in `arXiv:2410.17292`.
    - Review thread [#12767](https://github.com/OpenRSI-Foundation/physics-commons/issues/12767): three reviewer revision points addressed in this submission.
16. **NIST Atomic Spectra Database**, [NIST ASD Levels](https://physics.nist.gov/PhysRefData/ASD/levels_form.html) (queried live CSV) — Experimental levels for $\mathrm{Sr\,I}$, $\mathrm{Y\,II}$, $\mathrm{Zr\,III}$, $\mathrm{Tm\,I}$, $\mathrm{Yb\,II}$, $\mathrm{Lu\,III}$, $\mathrm{Hf\,IV}$, and $\mathrm{W\,VI}$.

---

## Comparison with known results

| Aspect | Lévy & Uzan (`2410.17292`) & Uzan & Lévy (`2505.03909`) | Brax, Davis & Elder (`2207.11633`) & Wong & Davis (`1703.05659`) | Accepted Submission (GitHub #11957) | This Work (PC-2481, Rev. 2) |
| :--- | :--- | :--- | :--- | :--- |
| **Atomic species, relativistic methods & uncertainty** | Qualitative single-$^{87}\mathrm{Sr}$ first-order estimate (`2410.17292` App. D); `2505.03909` treats macroscopic averaging only | Nonrelativistic H / muonium $1S\text{--}2S$ (`2207.11633`); relativistic 1-electron H (`1703.05659`) | Nonrelativistic $Z=1$ hydrogen only | Relativistic all-electron DKS cross-checked against our own relativistic **DHF**, **DHF+PZ**, **DKS-$X\alpha$-Latter**, LSDA, NIST sequences, and published CI+MBPT/MCDHF/BO+RPA (`2403.07792`, `2402.13541`, `2201.03578`, `2111.01429`) across $^{1}\mathrm{H}, ^{87}\mathrm{Rb}, ^{87}\mathrm{Sr}, ^{133}\mathrm{Cs}, ^{171}\mathrm{Yb}^+$ with supported $\pm 15\text{--}30\%$ heavy-atom uncertainties |
| **Nuclear chameleon BVP & geometry** | $1\,\mathrm{fm}$ sharp sphere ($0.63\,\mathrm{u}$, neglecting electrons, `2410.17292` Sec. V.A.4, Fig. 4; see #14516) | Piecewise-linear $\lambda_N=\min(3/\mathcal{S}_N,1)$ (`2207.11633`); unscreened point source (`1703.05659`) | Comparison envelopes on $1\,\mathrm{fm}$ uniform proton ball | Numerical nonlinear BVP for uniform & Woods–Saxon nuclei ($n=1,2,4$), closed-form nuclear-skin law $Q_{\mathrm{WS}}^{\mathrm{ana}}$ ($<0.001\%$ accuracy, exposing $19.2\%$ error at $\mathcal{S}_N=3$), and deficit-variable Regime I solver |
| **Optical transition shift in Regime II** | Field ratio $|1-\theta|\le 2\times 10^{-3}$ at $1\,\text{\AA}$ inferred to leave optical clocks unaffected (`2410.17292` Sec. V.A.4 & App. D.1) | Single-environment H $1S\text{--}2S$ bound (`2207.11633`) | Upper bound on H $1S\text{--}2S$ only | **Confirms $|1-\theta_{\mathrm{nuc}}(1\,\text{\AA})|\sim 10^{-4}<2\times 10^{-3}$ in Regime II, but overturns the inference that optical clocks are unaffected:** rest-mass leverage $m_e/E_{\mathrm{opt}}\sim 2\times 10^5$ yields $K_{\mathrm{Sr}}=+1.48\pm 0.22$ (unif) / $+2.91\pm 0.44$ (WS at B2b), negative $K_{\mathrm{E2}}=-1.20\pm 0.24$, and $K_{\mathrm{E3}}=+7.97\pm 2.39$, giving intra-ion $K_{\mathrm{diff}}(\mathrm{E3},\mathrm{E2})=+9.17\pm 2.40$ (unif) / $+16.42\pm 4.30$ (WS at B2b) |
| **Hyperfine–scalar cross term & contact operator** | Explicitly left open (`2410.17292` App. D.2) | Not computed for conformal coupling ($\beta_\gamma=0$) | Loose resolvent bound ($260\,\Delta\eta$); revised version bounds Pauli curl term loosely in $[0,\eta]$; fixed nuclear radius | **Establishes relativistic Dirac cancellation** of interior step to $\mathcal{O}(Z R_N/a_0)$ ($1.07\times 10^{-5}$ in $^{1}\mathrm{H}$); computes full DKB resolvent (pos + Dirac sea), $35\text{--}38\%$ core relaxation, BR+BW nuclear-radius expansion, and recoil: $K_{\mathrm{hf}}=+2.063$ ($^{1}\mathrm{H}$), $+3.07\pm 0.77$ ($^{87}\mathrm{Rb}$), $+3.16\pm 0.79$ ($^{133}\mathrm{Cs}$), $+2.06\pm 0.41$ ($^{171}\mathrm{Yb}^+$) |
| **Core-electron self-screening** | Neglected (`2410.17292` Sec. V.A.4 assumed $|1-\theta|\le 2\times 10^{-3}$ across $\alpha_c\in[10^{-42},10^{10}]$) | Not included | Not included | Derives corrected $S_{\mathrm{core}}(Z)=\frac{m_e}{4\pi}\sum\langle\beta_{\mathrm{D}}/r\rangle=(2.88\text{--}7.00)\times 10^{10}\,\mathrm{eV}^2$ (verified to $1.1\times 10^{-3}$ via BVP); shows $<0.25\%$ core cancellation at B2b ($M/M_{\mathrm{Pl}}=10^{-11}$), $6.96\times$ mean-field K-shell screening enhancement of $^{171}\mathrm{Yb}^+$ E3–E2 at B3 ($10^{-12}$), and $>200\times$ breakdown of the $2\times 10^{-3}$ field-ratio bound ($|1-\theta_2(1\,\text{\AA})|=0.43\text{--}0.52$) at $M/M_{\mathrm{Pl}}=10^{-13}$ |
| **Quantitative predictions vs clock precision** | Forecasted single-clock $\Delta\eta$ only (`2410.17292` Figs. 3, 6) | Spectroscopic bounds only | $|\Delta\ln(\nu_{\mathrm{hf}}/\nu_{1S2S})|<1.07\times 10^{-27}$ at $\Delta\eta=4.11\times 10^{-30}$ | Explicit signed $+5.555\times 10^{-30}$ at #11957 benchmark (**192.6× sharper**); $(+1.25\pm 0.33)\times 10^{-19}$ for $^{171}\mathrm{Yb}^+$ E3–E2 at clean Regime II lab foil (B2b, core effect $<0.2\%$); $+2.90\times 10^{-18}$ self-consistent mean-field B3 (+core, Regime II/III transition, withdrawing probe-$e$ $4.17\times 10^{-19}$); $<3\times 10^{-44}$ in space IPM (B4) |
