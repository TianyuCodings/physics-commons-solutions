# PC-892: Spacetime variations of dimensionless fundamental physical constants

## Result

All reanalyzed laboratory atomic-clock, weak-equivalence-principle (WEP), and extragalactic spectroscopic datasets remain **consistent with zero spacetime variation** of dimensionless fundamental physical constants; no detection is claimed. Across the three coupled observational and effective-field-theory (EFT) fronts of **PC-000892**, we establish three quantitative improvements beyond the 2025–2026 published record, all reproduced from primary published data and equations by [verify.py](verify.py):

### 1. Forensic Covariance-Consistent Global Laboratory Clock-Drift & Annual-LPI Bounds

- **Resolution of the spurious $3.23\sigma$ $g_{\rm Cs}\bar\mu$ secular drift in Uzan (2025):** Uzan (2025, `arXiv:2410.07281`, Sec. 5.1, Boxed Eqs. 2616 & 2625–2628) reports $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)=(0.42\pm 0.13)\times 10^{-16}\,\text{yr}^{-1}$ ($3.23\sigma$), $\dot{\bar\mu}/\bar\mu=(3.09\pm 1.42)\times 10^{-17}\,\text{yr}^{-1}$ ($2.18\sigma$), and $\dot X_e/X_e=(2.96\pm 1.34)\times 10^{-16}\,\text{yr}^{-1}$ ($2.21\sigma$), where $\bar\mu\equiv m_e/m_p$, $X_q\equiv \hat m/\Lambda_{\rm QCD}$, and $X_e\equiv m_e/\Lambda_{\rm QCD}$. Our forensic audit demonstrates two compounding flaws: (i) even treating Uzan's 5 cited optical/Cs rows as independent, generalized least squares (GLS) yields $(0.3862\pm 0.1967)\times 10^{-16}\,\text{yr}^{-1}$ ($1.96\sigma$, $\chi^2/\text{dof}=1.26/4$), showing that Uzan's quoted uncertainty is underestimated by a factor of $1.513\times$; and (ii) McGrew et al. (2019, `arXiv:1811.05885`, App. D) and Schwarz et al. (2020, `arXiv:2005.07408`) reuse the identical 17 historical $^{87}\text{Sr}/\text{Cs}$ measurements (2006–2017), while Lange et al. (2021, `arXiv:2010.06620`) and Schwarz et al. (2020) share overlapping PTB CSF1/CSF2 Cs-fountain epochs. Removing the double-counted 17-point overlap (Clean Set A) and propagating the $2\times 2$ PTB CSF1/CSF2 correlation $\rho_{\rm PTB}\in[0,0.9]$ yields strictly monotonic null-consistent limits:
  - $\rho_{\rm PTB}=0.0$: $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)=(+3.44\pm 2.35)\times 10^{-17}\,\text{yr}^{-1}$ ($1.47\sigma$), $\dot{\bar\mu}/\bar\mu=(+2.34\pm 2.42)\times 10^{-17}\,\text{yr}^{-1}$ ($0.97\sigma$).
  - $\rho_{\rm PTB}=0.5$ (conservative baseline): $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)=(+3.40\pm 2.86)\times 10^{-17}\,\text{yr}^{-1}$ ($1.19\sigma$), $\dot{\bar\mu}/\bar\mu=(+2.30\pm 2.92)\times 10^{-17}\,\text{yr}^{-1}$ ($0.79\sigma$), $\dot X_e/X_e=(+2.88\pm 1.37)\times 10^{-16}\,\text{yr}^{-1}$ ($2.11\sigma$, driven solely by the $1.9\sigma$ Abgrall et al. 2015 Rb/Cs drift and vanishing to $(-0.11\pm 0.37)\times 10^{-16}\,\text{yr}^{-1}$ under shell-model nuclear sensitivities).
  - $\rho_{\rm PTB}=0.9$: $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)=(+3.50\pm 3.20)\times 10^{-17}\,\text{yr}^{-1}$ ($1.09\sigma$), $\dot{\bar\mu}/\bar\mu=(+2.40\pm 3.25)\times 10^{-17}\,\text{yr}^{-1}$ ($0.74\sigma$).
  - Alternative de-duplication retaining McGrew et al. (2019) instead of Schwarz et al. (2020) (Clean Set B, $\rho_{\rm PTB}=0$): $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)=(+3.71\pm 2.45)\times 10^{-17}\,\text{yr}^{-1}$ ($1.51\sigma$), $\dot{\bar\mu}/\bar\mu=(+2.60\pm 2.52)\times 10^{-17}\,\text{yr}^{-1}$ ($1.03\sigma$).
- **Tightened pure-gluonic $\dot\Lambda_{\rm QCD}/\Lambda_{\rm QCD}$ bound:** Combining the de-duplicated optical/Cs GLS (Flambaum–Mansour sensitivity $0.961$) with the independent optical-only $^{171}\text{Yb}^+$ E3/E2 nuclear-radius field-shift bound $(7.2\pm 11)\times 10^{-17}\,\text{yr}^{-1}$ tightens Flambaum & Mansour (2025, `arXiv:2508.07266`) from their single-clock Lange (2021) limit $(3.2\pm 3.5)\times 10^{-17}\,\text{yr}^{-1}$ to **$(+3.75\pm 2.39)\times 10^{-17}\,\text{yr}^{-1}$** ($\rho_{\rm PTB}=0$, **$1.48\times$ sharper**) and **$(+3.79\pm 2.87)\times 10^{-17}\,\text{yr}^{-1}$** ($\rho_{\rm PTB}=0.5$, **$1.23\times$ sharper**).
- **Corrected & tightened 12-clock annual solar-potential LPI GLS:** After correcting five concrete numerical/sign discrepancies in Uzan (2025) Sec. 8.2.2, Sec. 4, Sec. 2.2.1, and Sec. 7.2 (detailed in Derivation §1.3), a non-overlapping 12-measurement GLS fit ($\chi^2/\text{dof}=9.43/9=1.05$) gives, at $\rho_{\rm PTB}=0.5$:
  $$k_\alpha = (-2.47\pm 3.00)\times 10^{-9}, \quad k_{\bar\mu} = (+0.42\pm 3.71)\times 10^{-7}, \quad k_q = (-2.21\pm 2.27)\times 10^{-6}, \quad k_e = (-0.65\pm 3.85)\times 10^{-7}$$
  (and at $\rho_{\rm PTB}=0$: $k_{\bar\mu}=(+0.58\pm 3.14)\times 10^{-7}$, $k_e=(-0.49\pm 3.31)\times 10^{-7}$), strictly sharpening Lange et al. (2021, $\sigma_{k_\mu}=4.5\times 10^{-7}$) and Uzan (2025, $\sigma_{k_\mu}=4.2\times 10^{-7}$, $\sigma_{k_e}=4.3\times 10^{-7}$).

### 2. Full 4-Charge Damour–Donoghue WEP + Annual-LPI + Secular-Clock EFT Closure

- **Theorem 1 (Rank-3 WEP Obstruction in the $F_A=1$ Dictionary & Near-Singularity with Full Nuclear Mass Defects):** In the Damour–Donoghue (2010, `arXiv:1007.2792`, Eqs. 46–55) dilaton EFT, the $4\times 4$ map $J$ from $\tilde{\boldsymbol d}=(\tilde d_{\hat m}, d_e, \tilde d_{m_e}, \tilde d_{\delta m})^T$ to the four composition coefficients $(a_1,a_2,a_3,a_4)$ at $F_A=1$ has **rank 3** ($\det J = 0$), refuting Damour & Donoghue Sec. V's remark that $(a_1,\dots,a_4)$ invert all four couplings. Its algebraic null vector is $\boldsymbol v_{\rm flat}=(0,0,1,\tfrac{11}{68})^T/\|\cdot\|=(0,0,0.987167,0.159689)^T$ (along which $D_{\delta m}=\tfrac{11}{68}D_{m_e}$). Even restoring full nuclear mass defects $F_A=A/m_u$ and natural isotopic/alloy compositions (Ti-6Al-4V, Pt-10Rh, Be, Al, Ti, Cu, $^{85,87}\text{Rb}$), the 5-experiment Earth WEP design matrix has condition number $\kappa = 8.90\times 10^5$ ($s_{\min}=1.461\times 10^{-8}$) with $|\boldsymbol v_{\min}\cdot\boldsymbol v_{\rm flat}|=0.99999990$, causing 4-charge WEP-only uncertainties to blow up to $\sigma(D_{\hat m},D_e,D_{m_e},D_{\delta m})=(2.26\times 10^{-8},\, 4.39\times 10^{-8},\, 1.51\times 10^{-4},\, 2.44\times 10^{-5})$ (Earth 5 rows) and $(1.74\times 10^{-9},\, 3.27\times 10^{-9},\, 1.21\times 10^{-5},\, 1.96\times 10^{-6})$ (Earth+Sun 8 rows).
- **Algebraic Lifting via Annual LPI Clocks (Zero $\dot\varphi_0$ Assumption):** Because optical/Cs annual-LPI comparisons probe $k_e=-\rho_{\odot/\oplus}D_{m_e}$ directly ($\Delta K_e=-1$, orthogonal to $\boldsymbol v_{\rm flat}$), combining Earth+Sun WEP (8 rows) with Annual LPI (12 rows, $\rho_{\rm PTB}=0.5$, $\rho_{\odot/\oplus}=1$) produces the **first nonsingular closed $4\times 4$ covariance on $(D_{\hat m}, D_e, D_{m_e}, D_{\delta m})$ without assuming a cosmological field velocity $\dot\varphi_0$** ($\chi^2/\text{dof}=13.28/16=0.83$, all consistent with zero):
  $$D_{\hat m}=(-7.76\pm 11.23)\times 10^{-11},\quad D_e=(+3.05\pm 3.53)\times 10^{-10},\quad D_{m_e}=(-0.12\pm 3.70)\times 10^{-7},\quad D_{\delta m}=(-0.40\pm 6.00)\times 10^{-8},$$
  tightening 4-charge uncertainties by **$124\times$–$408\times$** over 5-row Earth WEP-only and **$9.2\times$–$32.7\times$** over 8-row Earth+Sun WEP-only (with $1\sigma$ principal semi-axes $[8.39\times 10^{-13},\, 3.61\times 10^{-11},\, 2.08\times 10^{-9},\, 3.74\times 10^{-7}]$).
- **Updating and Extending Ali (Oct 2026, `arXiv:2610.35947`):** Upgrading Ali's 2-charge 3-row fit with natural alloys plus Eöt-Wash Be–Al and Be–Cu reduces WEP-only $\sigma(D_e)$ by $1.48\times$ (from $46.46\times 10^{-12}$ to $31.46\times 10^{-12}$). Replacing Ali's outdated Lange (2021) clock with Filzinger et al. (2023) lowers the clock–WEP equal-information threshold $|\zeta_{\rm th}|=\sigma_{\dot\alpha/\alpha}/\sigma_{\rm WEP}(D_e)$ from Ali's $2.368\times 10^{-8}\,\text{yr}^{-1}$ ($\xi/\alpha_0=0.338$) to **$5.381\times 10^{-9}\,\text{yr}^{-1}$** ($4.40\times$ lower, 2-charge 3-row), **$7.948\times 10^{-9}\,\text{yr}^{-1}$** ($2.98\times$ lower, 2-charge 5-row), **$5.304\times 10^{-10}\,\text{yr}^{-1}$** ($\xi/\alpha_0=0.00758$, **$44.6\times$ lower**, 4-charge Earth WEP+LPI), and **$7.076\times 10^{-10}\,\text{yr}^{-1}$** ($\xi/\alpha_0=0.0101$, **$33.5\times$ lower**, 4-charge Earth+Sun WEP+LPI). Adding all three secular-clock channels at $\zeta=7\times 10^{-8}\,\text{yr}^{-1}$ ($\xi/\alpha_0=1$) yields ($\chi^2/\text{dof}=17.69/19$): $D_{\hat m}=(+9.22\pm 13.22)\times 10^{-12}$, $D_e=(+2.61\pm 3.57)\times 10^{-12}$, $D_{m_e}=(+4.87\pm 4.09)\times 10^{-10}$, $D_{\delta m}=(-0.65\pm 1.93)\times 10^{-10}$ (all $\le 1.19\sigma$).
- **Theorem 2 (Earth-Scalar-Neutral Blind-Spot Closure):** On the hyperplane $\alpha_\oplus(\boldsymbol d)=0$ where MICROSCOPE and all Earth WEP experiments vanish identically, the Sun–Earth nuclear-composition contrast $\Delta\boldsymbol Q^{(\odot-\oplus)}=(-3.401\times 10^{-2},\,-1.294\times 10^{-3},\,+1.958\times 10^{-4},\,-1.221\times 10^{-3})$ forces $\alpha_\odot(\boldsymbol d)\neq 0$, closing the blind spot via Solar WEP (LLR + Eöt-Wash $[\odot]$) and Solar LPI at 95% CL: $|d_{\hat m}-d_g|<6.22\times 10^{-5}$, $|d_e|<6.68\times 10^{-4}$, $|d_{\delta m}-d_g|<2.55\times 10^{-3}$, $|d_{m_e}-d_g|<1.57\times 10^{-2}$ (WEP) and $|d_e|<2.54\times 10^{-3}$, $|d_{\hat m}-d_g|<1.40\times 10^{-2}$, $|d_{m_e}-d_g|<6.47\times 10^{-2}$ (LPI).

### 3. Updated Multi-Constant Cosmography Incorporating Muller et al. (Dec 2025) ALMA Data & Inter-Epoch Birge Audit

- **Inter-epoch overdispersion audit of Muller et al. (Dec 2025, `arXiv:2512.14441`, Table 2):** Across the 18 ALMA CH–H$_2$O epochs of PKS 1830$-$211(NE) ($z=0.88582$), the inverse-variance weighted mean $\delta v = -0.0467\pm 0.0289\,\text{km\,s}^{-1}$ reproduces Muller et al.'s $-0.048\pm 0.028\,\text{km\,s}^{-1}$, **but exhibits severe inter-epoch scatter $\chi^2/\text{dof}=74.62/17$ ($\chi^2_{\rm red}=4.389$, $p=3.41\times 10^{-9}$, Birge factor $B=2.095$)**. Applying PDG/CODATA Birge error inflation yields $\delta v=-0.0467\pm 0.0606\,\text{km\,s}^{-1}$ ($-0.77\sigma$), revising Muller et al.'s single-source $3\sigma$ limit on $|\Delta\alpha/\alpha|$ from $0.28\,\text{ppm}$ to $0.477\,\text{ppm}$ (constant $\mu$) and from $0.55\,\text{ppm}$ to $0.75\,\text{ppm}$ (with $|\Delta\mu/\mu|<0.54\,\text{ppm}$).
- **Tightened model-independent cosmography beyond Martins (Aug 2025, `arXiv:2508.18458`):** Jointly incorporating the raw ALMA CH–H$_2$O combinations ($\delta v/c = 1.6\,\Delta\alpha/\alpha + 0.8\,\Delta\mu/\mu$) for PKS 1830$-$211(NE) and B 0218$+$357(SW) ($z=0.68466$) with the full Martins (2017, 2025) + Uzan (2025) quasar/molecular/radio catalog and our Part 1 clean clock prior tightens the quadratic cosmographic parameter $a_2$ (in $\Delta\alpha/\alpha = a_1 y + \tfrac{1}{2}a_2 y^2$, $y=z/(1+z)$) to:
  - **4-parameter $(\alpha,\mu)$ clean fit ($\chi^2/\text{dof}=44.42/45=0.99$):** **$a_2=(-0.216\pm 1.088)\,\text{ppm}$** (Birge-inflated NE+B0218, **$3.33\times$ sharper** than Martins' $\sigma(a_2)=3.6\,\text{ppm}$); **$(+0.348\pm 0.837)\,\text{ppm}$** (Birge NE+SW+B0218, **$4.33\times$ sharper**); $(-0.025\pm 0.613)\,\text{ppm}$ (raw uninflated, $5.91\times$ sharper, matching Martins' Table 3 ANDES+ALMA2040 forecast of $0.60\,\text{ppm}$).
  - **6-parameter $(\alpha,\mu,g_p)$ global fit ($\chi^2/\text{dof}=168.59/77$):** $a_1=(-2.51\pm 3.49)\,\text{ppb}$, **$a_2=(-0.563\pm 1.072)\,\text{ppm}$** (**$2.61\times$ sharper** than Martins' $2.8\,\text{ppm}$ and **$2.85\times$** over our no-Muller baseline $3.05\,\text{ppm}$), $m_1=(+0.211\pm 0.399)\,\text{ppm}$, $m_2=(-2.822\pm 1.873)\,\text{ppm}$, $g_1=(+0.777\pm 0.429)\,\text{ppm}$, and **$g_2=(-6.451\pm 4.923)\,\text{ppm}$** (**$1.54\times$ sharper** than baseline $7.59\,\text{ppm}$). Under uninflated errors, $a_2=(-0.102\pm 0.612)\,\text{ppm}$ ($4.58\times$ vs Martins $2.8\,\text{ppm}$), while a sign-flip check on Muller's $\delta v/c$ preserves $\sigma(a_2)$ identically and stays null ($+1.30\sigma$) under Birge inflation versus an artificial $+2.86\sigma$ pull without Birge inflation.
  - **GUT $(R,S)$ benchmarks (with Birge-inflated Muller):** Unification $(36,160)$: $a_2=(+0.1090\pm 0.0360)\,\text{ppm}$; Dilaton $(109.4,0)$: $a_2=(-0.0194\pm 0.0140)\,\text{ppm}$; UV cutoff $(-183,22.5)$: $a_2=(+0.0205\pm 0.0099)\,\text{ppm}$.

---

## Claim

improvement of the published record

---

## Which open part

**PC-000892** asks whether any dimensionless fundamental physical constant (such as $\alpha$, $\mu=m_p/m_e$, or $X_q=\hat m/\Lambda_{\rm QCD}$) varies across space or time—either as a slow cosmological drift, a spatial variation, or a coherent oscillation—and how laboratory atomic-clock, equivalence-principle, and astrophysical constraints jointly bound the underlying dynamical scalar degrees of freedom. Because a full solution requires an independently confirmed experimental or observational detection of a nonzero variation (which does not exist in current data; all datasets analyzed here remain consistent with zero variation), the overarching grand challenge remains open.

Within this open problem, our contribution directly advances three concrete open quantitative gaps in the 2025–2026 literature:

1. **Laboratory multi-constant clock stability (Uzan 2025 `arXiv:2410.07281`; Flambaum & Mansour 2025 `arXiv:2508.07266`):** Resolving the published $>2\sigma$–$3.2\sigma$ apparent secular drifts in $(g_{\rm Cs}\bar\mu,\bar\mu,X_e)$ caused by double-counted $^{87}\text{Sr}/\text{Cs}$ measurements and omitted PTB Cs-fountain correlations, correcting five numerical/sign transcription errors in Uzan (2025) Sec. 8.2.2/4/2.2.1/7.2, tightening the annual solar-potential LPI bounds on $(k_{\bar\mu},k_e)$, and tightening the pure-gluonic $\dot\Lambda_{\rm QCD}/\Lambda_{\rm QCD}$ bound beyond single-clock recasting.
2. **Unified WEP–LPI–Clock EFT parameter-space closure (Damour & Donoghue 2010 `arXiv:1007.2792`; Ali Oct 2026 `arXiv:2610.35947`):** Proving the algebraic rank-3 obstruction in the $F_A=1$ 4-charge WEP dictionary, closing the full 4-charge $(D_{\hat m},D_e,D_{m_e},D_{\delta m})$ covariance without assuming a cosmological field velocity $\dot\varphi_0$ by combining Earth+Sun WEP with annual-LPI clocks, revising Ali's clock–WEP equal-information threshold to current Filzinger (2023) + untruncated 4-charge precision, and closing the Earth-scalar-neutral blind spot $\alpha_\oplus(\boldsymbol d)=0$.
3. **Model-independent multi-constant cosmography (Martins Aug 2025 `arXiv:2508.18458`; Muller et al. Dec 2025 `arXiv:2512.14441`):** Performing an inter-epoch statistical audit of the December 2025 ALMA CH–H$_2$O dataset (identifying $4.39\times$ inter-epoch variance overdispersion) and jointly combining its Birge-corrected raw velocity offsets with the full optical/molecular/radio catalog and clean laboratory clock priors to sharpen the quadratic cosmographic parameters $(a_2, g_2)$.

---

## Derivation

### 1. Forensic Covariance-Consistent Laboratory Clock-Drift and Annual-LPI Reanalysis

#### 1.1 Parametrization and Pure-$\alpha$ / Hyperfine Anchors

Following Uzan (2025, `arXiv:2410.07281`, Sec. 4–5) and Flambaum & Mansour (2025, `arXiv:2508.07266`), fractional variations of an atomic clock frequency ratio $R_{AB}=\nu_A/\nu_B$ obey
$$\frac{\delta R_{AB}}{R_{AB}} = \Delta K_\alpha\,\frac{\delta\alpha}{\alpha} + \Delta K_{\bar\mu}\,\frac{\delta\bar\mu}{\bar\mu} + \Delta K_q\,\frac{\delta X_q}{X_q},$$
where $\bar\mu \equiv m_e/m_p = \mu^{-1}$, $X_q \equiv \hat m/\Lambda_{\rm QCD}$, $X_e \equiv m_e/\Lambda_{\rm QCD}$, and the nucleon-mass scaling $m_p/\Lambda_{\rm QCD} \propto X_q^{0.048}$ (with $X_s\propto X_q$, Uzan 2025 Table `tab-betaK`) links the two bases via
$$\frac{\delta\bar\mu}{\bar\mu} = \frac{\delta X_e}{X_e} - 0.048\,\frac{\delta X_q}{X_q} \iff \Delta K_{\bar\mu}\,\frac{\delta\bar\mu}{\bar\mu} + \Delta K_q\,\frac{\delta X_q}{X_q} = \Delta K_{\bar\mu}\,\frac{\delta X_e}{X_e} + \bigl(\Delta K_q - 0.048\,\Delta K_{\bar\mu}\bigr)\frac{\delta X_q}{X_q}.$$

For pure-$\alpha$ secular drift, combining $^{171}\text{Yb}^+$ E3/E2 (Filzinger et al. 2023, `arXiv:2301.03433`, $\Delta K_\alpha=-6.95$, $\dot\alpha/\alpha=(1.8\pm 2.5)\times 10^{-19}\,\text{yr}^{-1}$) with $\text{Al}^+/\text{Hg}^+$ (Rosenband et al. 2008, $(-1.80\pm 2.68)\times 10^{-17}\,\text{yr}^{-1}$) and Dy (Leefer et al. 2013, $(-5.8\pm 6.9)\times 10^{-17}\,\text{yr}^{-1}$) shifts $\dot\alpha/\alpha$ by less than $10^{-4}$ relative, anchoring $\dot\alpha/\alpha=(1.8\pm 2.5)\times 10^{-19}\,\text{yr}^{-1}$. For the dual hyperfine fountain comparison $^{87}\text{Rb}/^{133}\text{Cs}$ (Abgrall et al. 2015, quoted in Uzan 2025 Table `tab1`), $\frac{d}{dt}\ln(\nu_{\rm Rb}/\nu_{\rm Cs}) = (-1.16\pm 0.61)\times 10^{-16}\,\text{yr}^{-1} = -0.49\,\dot\alpha/\alpha + \frac{d}{dt}\ln(g_{\rm Rb}/g_{\rm Cs})$, yielding $\frac{d}{dt}\ln(g_{\rm Rb}/g_{\rm Cs})=(-1.1591\pm 0.6100)\times 10^{-16}\,\text{yr}^{-1}$. Using the Dinh et al. (2009) / Uzan (2025) baseline sensitivities ($K^q_{\rm Cs}=+0.002$, $K^q_{\rm Rb}=-0.019$, $\Delta K^q_{\rm Rb,Cs}=-0.021$) gives $\dot X_q/X_q = (+5.52\pm 2.90)\times 10^{-15}\,\text{yr}^{-1}$.

#### 1.2 Audit of Uzan (2025) Secular Optical/Cs Combination and De-Duplicated GLS

For an optical-to-Cs ratio $\nu_{\rm opt}/\nu_{\rm Cs} \propto \alpha^{\Delta K_\alpha}(g_{\rm Cs}\bar\mu)^{-1}$, each measurement yields an estimator
$$y_i \equiv \frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)\Big|_i = -\frac{d}{dt}\ln\!\left(\frac{\nu_{{\rm opt},i}}{\nu_{\rm Cs}}\right) + \Delta K_{\alpha,i}\,\frac{\dot\alpha}{\alpha}, \qquad \sigma_i = \sqrt{\sigma_{R,i}^2 + (\Delta K_{\alpha,i}\,\sigma_{\dot\alpha/\alpha})^2}.$$
Uzan (2025, Sec. 5.1, Eqs. 2613–2616) cites five optical/Cs drifts: Hg$^+$/Cs (Fortier 2007, $+3.7\pm 3.9\times 10^{-16}\,\text{yr}^{-1}$, $\Delta K_\alpha=-5.77$), Yb$^+$(E2)/Cs (Tamm 2014, $-0.5\pm 1.9\times 10^{-16}\,\text{yr}^{-1}$, $\Delta K_\alpha=-1.83$), Yb$^+$(E3)/Cs (Lange 2021, $-3.1\pm 3.4\times 10^{-17}\,\text{yr}^{-1}$, $\Delta K_\alpha=-8.78$), Yb+17Sr/Cs (McGrew 2019 App. D, $-4.9\pm 3.6\times 10^{-17}\,\text{yr}^{-1}$, $\Delta K_\alpha=-2.52$), and Sr+17Sr/Cs (Schwarz 2020, $-4.2\pm 3.3\times 10^{-17}\,\text{yr}^{-1}$, $\Delta K_\alpha=-2.77$), and quotes $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)=(0.42\pm 0.13)\times 10^{-16}\,\text{yr}^{-1}$ ($3.23\sigma$). Direct GLS of those same five rows even under complete independence gives $(0.3862\pm 0.1967)\times 10^{-16}\,\text{yr}^{-1}$ ($1.96\sigma$, $\chi^2/\text{dof}=1.26/4$): Uzan's quoted $\sigma=0.13\times 10^{-16}\,\text{yr}^{-1}$ is $1.513\times$ smaller than the inverse-variance bound ($\bigl[\sum_i \sigma_i^{-2}\bigr]^{-1/2}=0.1967\times 10^{-16}\,\text{yr}^{-1}$).

Inspection of the primary sources reveals two further data overlaps:
1. **17-point $^{87}\text{Sr}/\text{Cs}$ double-counting:** Both McGrew et al. (2019, `arXiv:1811.05885`, App. D) and Schwarz et al. (2020, `arXiv:2005.07408`, lines 396–399) fit the identical 17 historical $^{87}\text{Sr}/\text{Cs}$ measurements (2006–2017) alongside their own 2017–2019 points (McGrew via the Yb/Sr optical ratio). (Similarly, Martins 2025 Table 1 lists both Huntemann 2014 and Lange 2021 for Yb$^+$ E3/Cs, although Lange 2021 Fig. 3 explicitly incorporates the MJD 55479 and 56275 Huntemann 2012/2014 data.)
2. **Overlapping PTB CSF1/CSF2 systematics:** Lange et al. (2021, MJD 55479–58830) and Schwarz et al. (2020, 2017–2019) share PTB primary Cs fountains CSF1 and CSF2 whose $1.6\text{--}1.7\times 10^{-16}$ systematic budgets dominate both uncertainties.

We form two de-duplicated sets—**Clean Set A** (Fischer 2004 H $1s\text{--}2s$/Cs, Fortier 2007, Tamm 2014, Lange 2021, Schwarz 2020) and **Clean Set B** (replacing Schwarz 2020 with McGrew 2019 App. D)—and model the overlapping PTB CSF1/CSF2 block with a $2\times 2$ correlation $C_{ij}=\rho_{\rm PTB}\sigma_i\sigma_j$ between Lange (2021) and Schwarz (2020). Because the $2\times 2$ PTB entries have nearly equal variances ($3.4$ vs $3.3\times 10^{-17}\,\text{yr}^{-1}$), the GLS uncertainty is strictly monotonic across $\rho_{\rm PTB}\in[0,0.9]$:

| Dataset / $\rho_{\rm PTB}$ | $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)$ [$10^{-17}\,\text{yr}^{-1}$] | $\dot{\bar\mu}/\bar\mu$ [$10^{-17}\,\text{yr}^{-1}$] | $\dot X_e/X_e$ [$10^{-16}\,\text{yr}^{-1}$] | $\dot\Lambda_{\rm QCD}/\Lambda_{\rm QCD}$ (FM25+E3/E2) [$10^{-17}\,\text{yr}^{-1}$] |
| :--- | :---: | :---: | :---: | :---: |
| Uzan (2025) Boxed Eq. 2616 (published) | $+4.20\pm 1.30$ ($3.23\sigma$) | $+3.09\pm 1.42$ ($2.18\sigma$) | $+2.96\pm 1.34$ ($2.21\sigma$) | — |
| Clean Set A, $\rho_{\rm PTB}=0.0$ | $+3.44\pm 2.35$ ($1.47\sigma$) | $+2.34\pm 2.42$ ($0.97\sigma$) | $+2.88\pm 1.36$ ($2.13\sigma$) | $+3.75\pm 2.39$ ($1.48\times$ vs FM25) |
| Clean Set A, $\rho_{\rm PTB}=0.3$ | $+3.42\pm 2.67$ ($1.28\sigma$) | $+2.31\pm 2.73$ ($0.85\sigma$) | $+2.88\pm 1.36$ ($2.11\sigma$) | $+3.77\pm 2.69$ ($1.32\times$ vs FM25) |
| **Clean Set A, $\rho_{\rm PTB}=0.5$ (baseline)** | **$+3.40\pm 2.86$ ($1.19\sigma$)** | **$+2.30\pm 2.92$ ($0.79\sigma$)** | **$+2.88\pm 1.37$ ($2.11\sigma$)** | **$+3.79\pm 2.87$ ($1.23\times$ vs FM25)** |
| Clean Set A, $\rho_{\rm PTB}=0.7$ | $+3.40\pm 3.04$ ($1.12\sigma$) | $+2.30\pm 3.09$ ($0.74\sigma$) | $+2.88\pm 1.37$ ($2.10\sigma$) | $+3.82\pm 3.04$ ($1.16\times$ vs FM25) |
| Clean Set A, $\rho_{\rm PTB}=0.9$ | $+3.50\pm 3.20$ ($1.09\sigma$) | $+2.40\pm 3.25$ ($0.74\sigma$) | $+2.89\pm 1.37$ ($2.10\sigma$) | $+3.95\pm 3.19$ ($1.11\times$ vs FM25) |
| Clean Set B (McGrew, $\rho_{\rm PTB}=0.0$) | $+3.71\pm 2.45$ ($1.51\sigma$) | $+2.60\pm 2.52$ ($1.03\sigma$) | $+2.91\pm 1.36$ ($2.14\sigma$) | — |

The remaining $2.11\sigma$ pull in $\dot X_e/X_e$ is not a clock-drift anomaly in $g_{\rm Cs}\bar\mu$: it arises entirely from propagating the $1.9\sigma$ Rb/Cs drift through $(0.048 - K^q_{\rm Cs})/\Delta K^q_{\rm Rb,Cs}$. Varying the nuclear magnetic-moment sensitivity across the four literature calculations at Clean Set A ($\rho_{\rm PTB}=0.5$) confirms full null consistency:
- Dinh et al. (2009) ($K^q_{\rm Cs}=+0.002, K^q_{\rm Rb}=-0.019$): $\dot X_q/X_q=(+5.52\pm 2.90)\times 10^{-15}$, $\dot{\bar\mu}/\bar\mu=(+2.30\pm 2.92)\times 10^{-17}$ ($+0.79\sigma$), $\dot X_e/X_e=(+2.88\pm 1.37)\times 10^{-16}$.
- Flambaum–Tedesco (2006, no nuclear-radius correction: $+0.009, -0.016$): $\dot X_q/X_q=(+4.64\pm 2.44)\times 10^{-15}$, $\dot{\bar\mu}/\bar\mu=(-0.77\pm 3.61)\times 10^{-17}$ ($-0.21\sigma$), $\dot X_e/X_e=(+2.15\pm 0.99)\times 10^{-16}$.
- Valence-nucleon ChPT (Flambaum et al. 2004: $+0.127, -0.074$): $\dot X_q/X_q=(+0.58\pm 0.30)\times 10^{-15}$, $\dot{\bar\mu}/\bar\mu=(-3.92\pm 4.80)\times 10^{-17}$ ($-0.82\sigma$), $\dot X_e/X_e=(-0.12\pm 0.37)\times 10^{-16}$.
- Shell model (Uzan 2025 Eq. 1990 / Martins 2025: $+0.1266, -0.0736$): $\dot X_q/X_q=(+0.58\pm 0.30)\times 10^{-15}$, $\dot{\bar\mu}/\bar\mu=(-3.93\pm 4.80)\times 10^{-17}$ ($-0.82\sigma$), $\dot X_e/X_e=(-0.11\pm 0.37)\times 10^{-16}$.

For the pure-gluonic $\Lambda_{\rm QCD}$ channel (holding $\alpha, m_e, m_q$ fixed), Flambaum & Mansour (2025, `arXiv:2508.07266`, Table II) obtain $\dot\Lambda_{\rm QCD}/\Lambda_{\rm QCD} = (3.2\pm 3.5)\times 10^{-17}\,\text{yr}^{-1}$ from the single Lange (2021) Yb$^+$(E3)/Cs row using sensitivity $K_\Lambda = 1 - 0.039 = 0.961$ (reproduced: $3.1\times 10^{-17}/0.961 = 3.23\times 10^{-17}$, $3.4\times 10^{-17}/0.961 = 3.54\times 10^{-17}\,\text{yr}^{-1}$). Combining our de-duplicated optical/Cs GLS (rescaled by $1/0.961$) with the statistically independent optical-only $^{171}\text{Yb}^+$ E3/E2 nuclear-radius field-shift bound $(7.2\pm 11)\times 10^{-17}\,\text{yr}^{-1}$ (Flambaum & Mansour 2025 Table II) yields $(+3.75\pm 2.39)\times 10^{-17}\,\text{yr}^{-1}$ ($\rho_{\rm PTB}=0$, $1.48\times$ sharper) and $(+3.79\pm 2.87)\times 10^{-17}\,\text{yr}^{-1}$ ($\rho_{\rm PTB}=0.5$, $1.23\times$ sharper).

#### 1.3 Audit of Uzan (2025) Annual Solar-Potential LPI Compilation and 12-Clock GLS

Along Earth's eccentric orbit around the Sun, the positive solar potential $U(t)=GM_\odot/r(t) = U_0 + \Delta\Phi\cos[2\pi(t-t_p)/T_a]$ varies with half-amplitude $\Delta\Phi/c^2 = 1.65\times 10^{-10}$ (peak-to-peak $3.3\times 10^{-10}$, Lange 2021 L206; Uzan 2025 L6181). Fitting $y_{AB}(t) = y_0 + A_{AB}\cos[2\pi(t-t_p)/T_a]$ defines the LPI violation coefficient
$$\beta_{AB} \equiv \frac{A_{AB}}{\Delta\Phi/c^2} = \Delta K_\alpha\,k_\alpha + \Delta K_{\bar\mu}\,k_{\bar\mu} + \Delta K_q\,k_q, \qquad k_i \equiv c^2 \frac{d\ln c_i}{d\Phi}.$$
Cross-checking Uzan (2025, `arXiv:2410.07281`) against primary sources exposes five transcription/factor errors:
1. **McGrew et al. (2019, App. D) amplitude-vs-peak-to-peak factor of 2 and $10\times$ table misprint:** Primary cosine amplitude $A=(0.1\pm 1.5)\times 10^{-16}$ divided by $\Delta\Phi/c^2=1.65\times 10^{-10}$ gives $\beta_{\rm Yb+Sr,Cs}=(+0.61\pm 9.09)\times 10^{-7}$. Uzan Eq. (6313) divided by peak-to-peak $3.3\times 10^{-10}$ to get $(0.3\pm 4.5)\times 10^{-7}$, and Table `tab-beta` L6353 further misprinted the exponent as $10^{-6}$.
2. **Filzinger et al. (2023) $\beta_{\rm E3,E2}$ vs $k_\alpha$ conflation:** Filzinger et al. (2023) report $k_\alpha = (-2.4\pm 3.0)\times 10^{-9}$, corresponding to $\beta_{\rm E3,E2} = -6.95\,k_\alpha = (+1.67\pm 2.08)\times 10^{-8}$. Uzan Eq. (6323) and Table `tab-beta` L6362 enter $(-2.4\pm 3.0)\times 10^{-9}$ directly as $\beta_{\rm E3,E2}$.
3. **Sign inversion of $\Delta K^\alpha_{\rm E3,E2}$:** Uzan Table `tab0b` L2140 and Table `tab-betaK` L6218 print $+6.95\,k_\alpha$ instead of $-6.95\,k_\alpha$ (whereas $K_\alpha(\text{E3})-K_\alpha(\text{E2})=-5.95-1.00=-6.95$, matching Lange 2021 Table 1 and Filzinger 2023 Eq. 5).
4. **Digit transposition for Cu dilatonic charge:** Uzan Table `tab-Qprimparameters` L5697 prints $-Q'_{\hat m}(\text{Cu})=6.93\times 10^{-3}$ instead of $9.63\times 10^{-3}$ (Hees et al. 2018 Table I).
5. **Wagner et al. (2012) solar Eötvös parameter:** Uzan Table `tab-eta12` L601 prints $\eta_\odot(\text{Be,Al})=(-5.3\pm 4.0)\times 10^{-13}$ vs primary Wagner et al. (2012, `arXiv:1207.2442`, Table 3) $(-5.2\pm 4.0)\times 10^{-13}$.

Assembling the 12 non-overlapping primary annual-LPI measurements—$\text{Yb}^+$ E3/E2 (Filzinger 2023), $\text{Hg}^+/\text{Al}^+$ (Rosenband 2008 / Dzuba–Flambaum 2017, $\Delta K_\alpha=-2.948$), $^{162/164}\text{Dy}$ (Leefer 2013), H/Cs (Ashby 2018), H/Rb and Rb/Cs (Peil 2013), Rb/Cs (Guéna 2012), $\text{Yb}^+$(E3)/Cs (Lange 2021), Sr/Cs (Schwarz 2020), Yb+Sr/Cs (McGrew 2019 App. D, corrected), $\text{Hg}^+/\text{Cs}$ (Fortier 2007), and CSO/H (Tobar 2009)—and correlating only the overlapping PTB CSF1/CSF2 rows (Lange 2021 and Schwarz 2020) via $\rho_{\rm PTB}$ gives $\chi^2/\text{dof}=9.43/9=1.05$ and:
- $\rho_{\rm PTB}=0.0$: $k_\alpha=(-2.46\pm 3.00)\times 10^{-9}$, $k_{\bar\mu}=(+0.58\pm 3.14)\times 10^{-7}$, $k_q=(-2.21\pm 2.27)\times 10^{-6}$, $k_e=(-0.49\pm 3.31)\times 10^{-7}$.
- $\rho_{\rm PTB}=0.5$: $k_\alpha=(-2.47\pm 3.00)\times 10^{-9}$, $k_{\bar\mu}=(+0.42\pm 3.71)\times 10^{-7}$, $k_q=(-2.21\pm 2.27)\times 10^{-6}$, $k_e=(-0.65\pm 3.85)\times 10^{-7}$.
- $\rho_{\rm PTB}=0.7$: $k_\alpha=(-2.48\pm 2.99)\times 10^{-9}$, $k_{\bar\mu}=(+0.33\pm 3.88)\times 10^{-7}$, $k_q=(-2.21\pm 2.27)\times 10^{-6}$, $k_e=(-0.73\pm 4.01)\times 10^{-7}$.

---

### 2. Full 4-Charge Damour–Donoghue WEP + Annual-LPI + Secular-Clock EFT Closure

#### 2.1 Microscopic Dilaton EFT and Proof of Theorem 1 (Rank-3 WEP Obstruction)

Consider a light scalar $\varphi$ linearly coupled to the electromagnetic field, gluon field strength, electron mass, and light quark masses with dimensionless couplings $(d_g, d_{\hat m}, d_e, d_{m_e}, d_{\delta m})$ (Damour & Donoghue 2010, `arXiv:1007.2792`; Hees et al. 2018, `arXiv:1807.04512`). The dimensionless scalar charge of body $A$ is
$$\alpha_A = d_g + \boldsymbol Q_A \cdot \tilde{\boldsymbol d}, \qquad \tilde{\boldsymbol d} \equiv \bigl(d_{\hat m}-d_g,\; d_e,\; d_{m_e}-d_g,\; d_{\delta m}-d_g\bigr)^T,$$
with microscopic nuclear charges (Damour & Donoghue 2010 Eqs. 46–49, $F_A \equiv A / m_{u,A}$):
$$Q_{\hat m}^A = F_A\!\left[0.093 - \frac{0.036}{A^{1/3}} - 0.020\left(\frac{A-2Z}{A}\right)^2 - 1.4\times 10^{-4}\frac{Z(Z-1)}{A^{4/3}}\right],$$
$$Q_e^A = F_A\left[-1.4 + 8.2\frac{Z}{A} + 7.7\frac{Z(Z-1)}{A^{4/3}}\right]\times 10^{-4}, \qquad Q_{m_e}^A = F_A\left(5.5\times 10^{-4}\frac{Z}{A}\right), \qquad Q_{\delta m}^A = F_A\left(1.7\times 10^{-3}\frac{A-2Z}{A}\right).$$

**Proof of Theorem 1:** Using the identity $\frac{Z}{A} = \frac{1}{2} - \frac{1}{2}\frac{A-2Z}{A}$, dropping the body-independent constant terms at $F_A=1$ maps $\tilde{\boldsymbol d}$ onto the four Damour–Donoghue composition monomials $\bigl[A^{-1/3},\; \tfrac{A-2Z}{A},\; (\tfrac{A-2Z}{A})^2,\; \tfrac{Z(Z-1)}{A^{4/3}}\bigr]^T$ via the $4\times 4$ matrix
$$J_{F_A=1} = \begin{pmatrix} -0.036 & 0 & 0 & 0 \\ 0 & -4.1\times 10^{-4} & -2.75\times 10^{-4} & +1.7\times 10^{-3} \\ -0.020 & 0 & 0 & 0 \\ -1.4\times 10^{-4} & +7.7\times 10^{-4} & 0 & 0 \end{pmatrix}.$$
Rows 1 and 3 are strictly collinear ($J_{3\cdot} = \frac{5}{9}J_{1\cdot}$), while columns 3 and 4 have nonzero entries solely in row 2 ($J_{\cdot 3} = -\frac{11}{68}J_{\cdot 4}$). Hence $\operatorname{rank}(J_{F_A=1}) = 3$, $\det(J_{F_A=1}) = 0$, and the 1D kernel is spanned by
$$\boldsymbol v_{\rm flat} = \frac{1}{\sqrt{1+(11/68)^2}}\begin{pmatrix} 0 \\ 0 \\ 1 \\ 11/68 \end{pmatrix} = \begin{pmatrix} 0 \\ 0 \\ 0.987167 \\ 0.159689 \end{pmatrix}, \qquad D_{\delta m} = \frac{11}{68}\,D_{m_e} \approx 0.161765\,D_{m_e}.$$
This disproves the remark in Damour & Donoghue (2010, `arXiv:1007.2792`, Sec. V) that measuring the four coefficients $a_1,\dots,a_4$ allows solving for all four parameters $(d_{\hat m}-d_g, d_e, d_{m_e}-d_g, d_{\delta m}-d_g)$: in the $F_A=1$ dictionary, $a_3=\frac{5}{9}a_1$ carries no independent information and WEP experiments depend on $(D_{m_e}, D_{\delta m})$ solely through the isospin combination $D_{\rm iso} \equiv D_{\delta m} - \frac{11}{68}D_{m_e}$.

Restoring full nuclear mass defects $F_A=A/m_{u,A}$ (using AME2020 atomic masses and IUPAC isotopic abundances, verified to $\le 3\times 10^{-4}$ against Wagner et al. 2012 Table 1) and actual test-mass alloys (MICROSCOPE Ti-6Al-4V vs Pt-10Rh, Eöt-Wash Be–Ti, Be–Al, Be–Cu, Stanford $^{85}\text{Rb}$–$^{87}\text{Rb}$) lifts the rank algebraically to 4 only at the $O(10^{-3})$ binding-energy level: the singular values of the 5-row Earth WEP design matrix $X_{\oplus,4}$ are $[1.300\times 10^{-2},\; 1.338\times 10^{-3},\; 7.176\times 10^{-5},\; 1.461\times 10^{-8}]$, with condition number $\kappa=8.90\times 10^5$ and $|\boldsymbol v_{\min}\cdot\boldsymbol v_{\rm flat}| = 0.99999990$.

#### 2.2 Joint WEP + Annual-LPI + Secular-Clock Linear System

Define Earth-normalized coupling products $\boldsymbol D \equiv \alpha_\oplus\,\tilde{\boldsymbol d} = (D_{\hat m}, D_e, D_{m_e}, D_{\delta m})^T$ and the dimensionless Sun-to-Earth source-charge ratio $\rho_{\odot/\oplus}\equiv \alpha_\odot/\alpha_\oplus$ (which equals $1$ whenever universal $d_g$ dominates and is explicitly varied across $[0.5, 2.0]$ to check sensitivity). From Damour & Donoghue (2010 Eq. 81) and Hees et al. (2018 `arXiv:1807.04512` Eqs. 239, 348, 399), all three observable classes become linear in $\boldsymbol D$:
1. **Earth-attractor WEP (5 rows):** $\eta_{AB;\oplus} = (\boldsymbol Q_A - \boldsymbol Q_B)\cdot\boldsymbol D$ (MICROSCOPE Ti-6Al-4V/Pt-10Rh $-1.5\pm 2.746\times 10^{-15}$, Eöt-Wash Be–Ti $+0.3\pm 1.8\times 10^{-13}$, Be–Al $-0.7\pm 1.3\times 10^{-13}$, Be–Cu $-1.9\pm 2.5\times 10^{-12}$, Asenbaum et al. 2020 $^{85}\text{Rb}$–$^{87}\text{Rb}$ $+1.6\pm 3.847\times 10^{-12}$).
2. **Sun-attractor WEP (3 rows):** $\eta_{AB;\odot} = \rho_{\odot/\oplus}(\boldsymbol Q_A - \boldsymbol Q_B)\cdot\boldsymbol D$ (LLR Earth–Moon $-0.8\pm 1.3\times 10^{-13}$, Eöt-Wash Be–Ti $[\odot]$ $-3.1\pm 4.7\times 10^{-13}$, Be–Al $[\odot]$ $-5.2\pm 4.0\times 10^{-13}$).
3. **Annual solar-potential LPI clocks (12 rows from §1.3):** Because $\varphi(t) = -\alpha_\odot GM_\odot/(c^2 r(t)) = -\alpha_\odot U(t)/c^2$, the fractional frequency modulation amplitude relative to $\Delta\Phi/c^2=+1.65\times 10^{-10}$ obeys
   $$\beta_{AB} = -\rho_{\odot/\oplus}\Bigl[(\Delta K_q - 0.048\,\Delta K_{\bar\mu})\,D_{\hat m} + \Delta K_\alpha\,D_e + \Delta K_{\bar\mu}\,D_{m_e}\Bigr].$$
   Crucially, optical/Cs LPI clocks have sensitivity vector $\propto (-0.046,\, +\Delta K_\alpha,\, +1,\, 0)$, whose inner product with $\boldsymbol v_{\rm flat}$ is $0.987$—breaking the WEP near-null direction algebraically **without invoking any unknown cosmological field velocity $\dot\varphi_0$**.
4. **Secular atomic-clock drifts (3 rows from §1.1–1.2):** Writing $\zeta \equiv \dot\varphi_0/\alpha_\oplus$ (matching Ali 2026's benchmark $\zeta = 7\times 10^{-8}(\xi/\alpha_0)\,\text{yr}^{-1}$),
   $$\frac{\dot\alpha}{\alpha} = \zeta D_e,\qquad \frac{\dot X_q}{X_q} = \zeta D_{\hat m},\qquad \frac{d}{dt}\ln(g_{\rm Cs}\bar\mu) = \zeta\bigl(D_{m_e} - 0.046\,D_{\hat m}\bigr).$$

Solving the GLS system sequentially demonstrates the quantitative structure of the EFT closure:

| Fit configuration | $D_{\hat m}$ | $D_e$ | $D_{m_e}$ | $D_{\delta m}$ | $\chi^2/\text{dof}$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Ali (2026) reproduced (2-ch, 3 rows) | $(-6.06\pm 34.91)\times 10^{-12}$ | $(+8.80\pm 46.46)\times 10^{-12}$ | fixed 0 | fixed 0 | $0.18/1$ |
| 2-ch Full-5 Earth WEP (natural alloys) | $(+7.18\pm 23.13)\times 10^{-12}$ | $(-8.98\pm 31.46)\times 10^{-12}$ | fixed 0 | fixed 0 | $0.97/3$ |
| 3-ch Earth WEP ($D_{\hat m}, D_e, D_{\rm iso}$) | $\sigma=1.368\times 10^{-10}$ | $\sigma=4.658\times 10^{-10}$ ($10.0\times$ Ali) | — | $\sigma(D_{\rm iso})=2.83\times 10^{-9}$ | — |
| 4-ch Earth WEP-only (5 rows, full $F_A$) | $\sigma=2.26\times 10^{-8}$ | $\sigma=4.39\times 10^{-8}$ | $\sigma=1.51\times 10^{-4}$ | $\sigma=2.44\times 10^{-5}$ | — |
| 4-ch Earth+Sun WEP-only (8 rows, $\rho_{\odot/\oplus}=1$) | $\sigma=1.74\times 10^{-9}$ | $\sigma=3.27\times 10^{-9}$ | $\sigma=1.21\times 10^{-5}$ | $\sigma=1.96\times 10^{-6}$ | — |
| 4-ch Earth WEP (5) + LPI (12) ($\rho_{\odot/\oplus}=1$) | $(-7.13\pm 14.54)\times 10^{-11}$ | $(+2.64\pm 4.71)\times 10^{-10}$ | $(-0.13\pm 3.70)\times 10^{-7}$ | $(-0.38\pm 6.00)\times 10^{-8}$ | $11.69/13$ |
| **4-ch Earth+Sun WEP (8) + LPI (12) ($\rho_{\odot/\oplus}=1$)** | **$(-7.76\pm 11.23)\times 10^{-11}$** | **$(+3.05\pm 3.53)\times 10^{-10}$** | **$(-0.12\pm 3.70)\times 10^{-7}$** | **$(-0.40\pm 6.00)\times 10^{-8}$** | **$13.28/16$** |
| 4-ch Joint WEP+LPI+Secular ($\zeta=7\times 10^{-8}\,\text{yr}^{-1}$) | $(+9.22\pm 13.22)\times 10^{-12}$ | $(+2.61\pm 3.57)\times 10^{-12}$ | $(+4.87\pm 4.09)\times 10^{-10}$ | $(-0.65\pm 1.93)\times 10^{-10}$ | $17.69/19$ |

Sensitivity to $\rho_{\odot/\oplus}$ in the 4-charge WEP+LPI closure remains well-behaved across an entire factor-of-4 range: at $\rho_{\odot/\oplus}=0.5$ ($\chi^2/\text{dof}=13.77/16$), $\sigma(\boldsymbol D)=(1.64\times 10^{-10},\, 4.69\times 10^{-10},\, 7.39\times 10^{-7},\, 1.20\times 10^{-7})$; at $\rho_{\odot/\oplus}=2.0$ ($\chi^2/\text{dof}=12.58/16$), $\sigma(\boldsymbol D)=(6.87\times 10^{-11},\, 2.25\times 10^{-10},\, 1.85\times 10^{-7},\, 3.00\times 10^{-8})$.

Evaluating the clock–WEP equal-information velocity threshold $|\zeta_{\rm th}|=\sigma_{\dot\alpha/\alpha}/\sigma(D_e)$ reveals how severely Ali (2026) overestimated the drift velocity required for clocks to overtake WEP:
- Ali (2026) benchmark (2-charge 3-row + Lange 2021): $2.368\times 10^{-8}\,\text{yr}^{-1}$ ($\xi/\alpha_0 = 0.338$).
- 2-charge 3-row + Filzinger (2023): $5.381\times 10^{-9}\,\text{yr}^{-1}$ ($\xi/\alpha_0 = 0.0769$, **$4.40\times$ lower**).
- 2-charge Full-5 Earth + Filzinger (2023): $7.948\times 10^{-9}\,\text{yr}^{-1}$ ($\xi/\alpha_0 = 0.114$, **$2.98\times$ lower**).
- 4-charge Earth WEP+LPI + Filzinger (2023): **$5.304\times 10^{-10}\,\text{yr}^{-1}$** ($\xi/\alpha_0 = 0.00758$, **$44.6\times$ lower**).
- 4-charge Earth+Sun WEP+LPI + Filzinger (2023): **$7.076\times 10^{-10}\,\text{yr}^{-1}$** ($\xi/\alpha_0 = 0.0101$, **$33.5\times$ lower**).

#### 2.3 Proof of Theorem 2 (Earth-Scalar-Neutral Blind-Spot Closure)

On the Earth-neutral hyperplane $\alpha_\oplus(\boldsymbol d) = d_g + \boldsymbol Q_\oplus\cdot\tilde{\boldsymbol d} = 0$, all Earth-attractor WEP signals vanish identically ($\eta_{AB;\oplus} = (\boldsymbol Q_A-\boldsymbol Q_B)\cdot\tilde{\boldsymbol d}\,\alpha_\oplus = 0$). However, eliminating $d_g = -\boldsymbol Q_\oplus\cdot\tilde{\boldsymbol d}$ gives the Sun's scalar charge as
$$\alpha_\odot(\boldsymbol d)\big|_{\alpha_\oplus=0} = \bigl(\boldsymbol Q_\odot - \boldsymbol Q_\oplus\bigr)\cdot\tilde{\boldsymbol d} \equiv \Delta\boldsymbol Q^{(\odot-\oplus)}\cdot\tilde{\boldsymbol d}.$$
Using the Earth core–mantle model ($32\%$ Fe + $68\%$ SiO$_2$ by mass) and solar composition ($70\%$ H + $30\%$ He by mass), every component of $\Delta\boldsymbol Q^{(\odot-\oplus)}$ is strictly nonzero:
$$\Delta\boldsymbol Q^{(\odot-\oplus)} = \bigl(-3.4009\times 10^{-2},\; -1.2935\times 10^{-3},\; +1.9578\times 10^{-4},\; -1.2211\times 10^{-3}\bigr)^T.$$
Consequently, for each individual coupling $\tilde d_i$ along $\alpha_\oplus=0$, Solar WEP ($\eta_{AB;\odot} = \Delta Q_i^{(\odot-\oplus)}\Delta Q_i^{AB}\tilde d_i^2$) and Solar LPI ($|k_i| = |\Delta Q_i^{(\odot-\oplus)}|\tilde d_i^2$) yield closed quadratic 95% CL upper bounds:
- $|d_{\hat m}-d_g| < 6.22\times 10^{-5}$ (Solar WEP) and $< 1.40\times 10^{-2}$ (Solar LPI),
- $|d_e| < 6.68\times 10^{-4}$ (Solar WEP) and $< 2.54\times 10^{-3}$ (Solar LPI),
- $|d_{\delta m}-d_g| < 2.55\times 10^{-3}$ (Solar WEP),
- $|d_{m_e}-d_g| < 1.57\times 10^{-2}$ (Solar WEP) and $< 6.47\times 10^{-2}$ (Solar LPI).

---

### 3. Updated Multi-Constant Cosmography Incorporating Muller et al. (Dec 2025) ALMA Data

#### 3.1 Inter-Epoch Statistical Audit of Muller et al. (Dec 2025) Table 2

Muller et al. (Dec 2025, `arXiv:2512.14441`, Eq. 87) measure simultaneous submillimeter CH ($532/536\,\text{GHz}$) and H$_2$O ($557\,\text{GHz}$) absorption velocity offsets probing the linear combination
$$\frac{\delta v}{c} = 1.6\,\frac{\Delta\alpha}{\alpha} + 0.8\,\frac{\Delta\mu}{\mu}.$$
For PKS 1830$-$211(NE) ($z=0.88582$), Table 2 of Muller et al. (2025) lists 18 individual ALMA epoch measurements $\delta v_k \pm \sigma_k$. Computing the inverse-variance weighted mean gives $\overline{\delta v} = -0.0467\pm 0.0289\,\text{km\,s}^{-1}$ (matching their quoted $-0.048\pm 0.028\,\text{km\,s}^{-1}$ and constant-$\mu$ $3\sigma$ limit $0.275\,\text{ppm}$). However, the inter-epoch chi-squared statistic is
$$\chi^2 = \sum_{k=1}^{18}\left(\frac{\delta v_k - \overline{\delta v}}{\sigma_k}\right)^2 = 74.62 \quad (\text{dof}=17,\; \chi^2_{\rm red}=4.389,\; p = 3.41\times 10^{-9}),$$
demonstrating highly significant inter-epoch scatter (consistent with time-varying continuum/absorption substructure across the lensed blazar core) with PDG/CODATA Birge scale factor $B=\sqrt{\chi^2/\text{dof}} = 2.095$. Inflating the mean uncertainty by $B$ gives $\overline{\delta v}_{\rm Birge} = -0.0467\pm 0.0606\,\text{km\,s}^{-1}$ ($-0.77\sigma$), revising the single-source $3\sigma$ bound on $|\Delta\alpha/\alpha|$ from $0.28\,\text{ppm}$ to $0.477\,\text{ppm}$ (constant $\mu$) and from $0.55\,\text{ppm}$ to $0.75\,\text{ppm}$ when adding the methanol bound $|\Delta\mu/\mu|<0.54\,\text{ppm}$ (note also a minor decimal typo `7.1 ppm` for `0.71 ppm` on line 291 of `arXiv:2512.14441`).

#### 3.2 Joint 4-Parameter, 6-Parameter, and GUT $(R,S)$ Cosmography

Following Martins (Aug 2025, `arXiv:2508.18458`), we expand each dimensionless constant in the bounded redshift variable $y \equiv z/(1+z)$:
$$\frac{\Delta\alpha}{\alpha}(y) = a_1 y + \frac{1}{2}a_2 y^2, \qquad \frac{\Delta\mu}{\mu}(y) = m_1 y + \frac{1}{2}m_2 y^2, \qquad \frac{\Delta g_p}{g_p}(y) = g_1 y + \frac{1}{2}g_2 y^2,$$
with $H_0 = 70\,\text{km\,s}^{-1}\,\text{Mpc}^{-1} = 7.1589\times 10^{-11}\,\text{yr}^{-1}$ mapping present-day clock drifts to $(a_1,m_1,g_1)$ via $c_1 = -(\dot c/c)/H_0$. Using our Part 1 clean clock priors ($a_1 = (-2.51\pm 3.49)\,\text{ppb}$ from Filzinger 2023; $m_1 = (+0.321\pm 0.408)\,\text{ppm}$ from Clean Set A $\rho_{\rm PTB}=0.5$ since $\mu=\bar\mu^{-1}$ flips sign; $g_1=(+0.81\pm 0.43)\,\text{ppm}$ as in Martins 2025), we fit the compiled catalog of 27 dedicated optical/UV $\alpha$ measurements (21 from Martins 2017 Table 1 + 6 post-2017 from Uzan 2025 Table `tabSIDAM`), 18 molecular $\mu$ measurements (16 from Martins 2017 Table 2 + Kanekar 2015 + Muller 2021), 33 combined radio/mm measurements (29 from Martins 2017 Table 3 + 4 post-2017 from Uzan 2025 Table `tab03`), and the raw Muller et al. (Dec 2025) CH–H$_2$O rows for PKS 1830$-$211(NE) and B 0218$+$357(SW) ($\delta v = -0.13\pm 0.14\,\text{km\,s}^{-1}$ at $z=0.68466$; plus optional PKS 1830$-$211(SW) $+0.005\pm 0.061\,\text{km\,s}^{-1}$).

In the clean 4-parameter $(\alpha,\mu)$ fit (which avoids the 4 archival radio outliers in Martins 2017 Table 3 that inflate the 6-parameter $\chi^2/\text{dof}$ to $168.6/77$), $\chi^2/\text{dof}=44.42/45=0.99$, and our Birge-inflated primary bound sharpens $\sigma(a_2)$ by **$3.33\times$** over Martins (2025):

| Cosmography Model / Dataset | $a_1$ [ppb] | $a_2$ [ppm] | $m_2$ [ppm] | $g_2$ [ppm] | $\chi^2/\text{dof}$ | Gain on $\sigma(a_2)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 4-param $(\alpha,\mu)$ baseline (no Muller) | $-2.51\pm 3.49$ | $-0.792\pm 3.624$ | — | — | $44.03/43$ | $1.00\times$ (reproduces Martins 3.6) |
| **4-param + Muller NE+B0218 (Birge, primary)** | **$-2.51\pm 3.49$** | **$-0.216\pm 1.088$** | — | — | **$44.42/45$** | **$3.33\times$** |
| 4-param + Muller NE+SW+B0218 (Birge+SW) | $-2.51\pm 3.49$ | $+0.348\pm 0.837$ | — | — | $45.08/46$ | $4.33\times$ |
| 4-param + Muller NE+B0218 (raw uninflated) | $-2.51\pm 3.49$ | $-0.025\pm 0.613$ | — | — | $44.46/45$ | $5.91\times$ |
| 6-param $(\alpha,\mu,g_p)$ baseline (no Muller) | $-2.52\pm 3.49$ | $-3.81\pm 3.05$ | $-2.87\pm 2.64$ | $+0.04\pm 7.59$ | $166.95/75$ | $1.00\times$ (Martins: 2.8) |
| **6-param + Muller NE+B0218 (Birge, primary)** | **$-2.51\pm 3.49$** | **$-0.563\pm 1.072$** | **$-2.822\pm 1.873$** | **$-6.451\pm 4.923$** | **$168.59/77$** | **$2.61\times$ vs Martins ($2.85\times$ base)** |
| 6-param + Muller NE+B0218 (raw uninflated) | $-2.51\pm 3.49$ | $-0.102\pm 0.612$ | $-2.812\pm 1.873$ | $-7.369\pm 4.600$ | $168.86/77$ | $4.58\times$ vs Martins ($4.99\times$ base) |

Sign-flipping the Muller $\delta v/c$ velocity convention leaves $\sigma(a_2)$ strictly invariant and yields $a_2=(+1.395\pm 1.072)\,\text{ppm}$ ($+1.30\sigma$, fully null) under Birge inflation versus $(+1.748\pm 0.612)\,\text{ppm}$ ($+2.86\sigma$) without Birge inflation—demonstrating why our Birge audit is essential for robust cosmological inference.

Finally, projecting onto Martins' (2025, Table 2) three grand-unification $(R,S)$ benchmarks ($\Delta\mu/\mu = P\,\Delta\alpha/\alpha$, $\Delta g_p/g_p = Q\,\Delta\alpha/\alpha$, with $P = 0.8R - 0.3(1+S)$ and $Q = 0.1R - 0.04(1+S)$) with Birge-inflated Muller data and Part 1 clean clocks yields:
- **Unification** ($R=36, S=160$): $a_1=(-2.80\pm 3.44)\,\text{ppb}$, $a_2=(+0.1090\pm 0.0360)\,\text{ppm}$ (Martins 2025: $\sigma(a_2)=0.04\,\text{ppm}$).
- **Dilaton** ($R=109.4, S=0$): $a_1=(-0.55\pm 2.76)\,\text{ppb}$, $a_2=(-0.0194\pm 0.0140)\,\text{ppm}$ (Martins 2025: $\sigma(a_2)=0.02\,\text{ppm}$).
- **UV cutoff** ($R=-183, S=22.5$): $a_1=(-1.87\pm 2.07)\,\text{ppb}$, $a_2=(+0.0205\pm 0.0099)\,\text{ppm}$ (Martins 2025: $\sigma(a_2)=0.01\,\text{ppm}$).

---

## Verification

All published benchmark reproductions, algebraic theorems, covariance inversions, sensitivity sweeps, and assertions are implemented in the standalone script [verify.py](verify.py) (Python 3.12, using strictly `math`, `sys`, `numpy`, and `scipy.stats`, no network access). Running `python3 -W error verify.py` executes in `< 1 s`, exits with code `0`, emits zero warnings, and enforces the following automated checks:

1. **Part 1 checks:**
   - Confirms combining Filzinger (2023) with Rosenband (2008) and Leefer (2013) preserves $\dot\alpha/\alpha=(1.8\pm 2.5)\times 10^{-19}\,\text{yr}^{-1}$ within $10^{-2}$ relative (`assert_close`).
   - Verifies that GLS over Uzan's 5 cited optical/Cs rows under independence yields $\sigma_{\rm GLS}/\sigma_{\rm claimed} = 1.513 > 1.50$.
   - Verifies strict monotonicity of the Clean Set A GLS uncertainty across $\rho_{\rm PTB}\in\{0.0,0.3,0.5,0.7,0.9\}$ and reproduces Flambaum & Mansour (2025)'s single-clock limit $(3.23\pm 3.54)\times 10^{-17}\,\text{yr}^{-1}$ before computing the $1.48\times$ ($\rho=0$) / $1.23\times$ ($\rho=0.5$) multi-clock gains.
   - Verifies McGrew (2019) App. D's corrected annual-LPI coefficient $(+0.61\pm 9.09)\times 10^{-7}$ and runs the 12-row correlated LPI GLS fit across $\rho_{\rm PTB}\in\{0.0,0.5,0.7\}$ ($\chi^2/\text{dof}=9.43/9$).
2. **Part 2 checks:**
   - Computes $\operatorname{rank}(J_{F_A=1})=3$ and $\|J_{F_A=1}\boldsymbol v_{\rm flat}\|_2 < 10^{-16}$ (Theorem 1).
   - Verifies full-$F_A$ AME2020/IUPAC nuclear charges $Q_i^A$ against Wagner et al. (2012) Table 1 to $\le 3\times 10^{-4}$ (for $Q_{\hat m}$ of Be, Al, Ti, Pt) and $\le 10^{-2}$ (for $Q_e$ of Be).
   - Reproduces Ali (2026, `arXiv:2610.35947`) Table I ($D_{\hat m}=-6.06\pm 34.91\times 10^{-12}$, $D_e=+8.80\pm 46.46\times 10^{-12}$, $\rho=-0.99958$) within $5\times 10^{-3}$ relative.
   - Confirms the 5-row full-$F_A$ Earth WEP SVD condition number $\kappa = 8.90\times 10^5 > 8\times 10^5$ and null alignment $|\boldsymbol v_{\min}\cdot\boldsymbol v_{\rm flat}| = 0.99999990 > 0.999999$.
   - Executes all 4-charge GLS closures (Earth WEP+LPI, Earth+Sun WEP+LPI for $\rho_{\odot/\oplus}\in\{0.5,1.0,2.0\}$, and WEP+LPI+Secular Clocks), equal-information thresholds $\zeta_{\rm th}$, and Theorem 2 blind-spot 95% CL bounds.
3. **Part 3 checks:**
   - Audits all 18 ALMA epochs of PKS 1830$-$211(NE) from Muller et al. (2025) Table 2, asserting $\chi^2 = 74.62 > 74.0$ and Birge factor $B = 2.095 > 2.09$, and reproduces Muller's raw single-source $3\sigma$ constant-$\mu$ limit $0.275\,\text{ppm}$.
   - Reproduces Martins (2025)'s baseline $\alpha$-only $\sigma(a_2)=3.624\,\text{ppm}$ (`assert_close`, `rtol=1e-2`), runs all 4-parameter, 6-parameter, and GUT $(R,S)$ fits, and asserts invariance of $\sigma(a_2)$ to $10^{-12}$ under sign-flipping Muller's $\delta v/c$.

---

## Sources

All sources listed below were directly opened and inspected from their published arXiv/journal sources (historical pre-2019 clock, WEP, and QSO data rows not listed individually below were taken verbatim from the opened tables in Uzan 2025, Wagner 2012, and Martins 2017):

1. **Uzan, J.-P. (2025).** *Fundamental constants: from measurement to the universe, a window on gravitation and cosmology.* Living Reviews in Relativity **28**, 6. `arXiv:2410.07281` — <https://arxiv.org/abs/2410.07281> (`[posed]` source).
2. **Barontini, G. et al. (2022).** *Measuring the stability of fundamental constants with a network of clocks.* EPJ Quantum Technology **9**, 12. `arXiv:2112.10618` — <https://arxiv.org/abs/2112.10618> · <https://doi.org/10.1140/epjqt/s40507-022-00130-5> (`[restated as open]` source).
3. **Filzinger, M. et al. (2023).** *Improved limits on the coupling of ultralight bosonic dark matter to photons from optical atomic clock comparisons.* Phys. Rev. Lett. **130**, 253001. `arXiv:2301.03433` — <https://arxiv.org/abs/2301.03433> · <https://doi.org/10.1103/PhysRevLett.130.253001>.
4. **Lange, R. et al. (2021).** *Improved limits for violations of local position invariance from atomic clock comparisons.* Phys. Rev. Lett. **126**, 011102. `arXiv:2010.06620` — <https://arxiv.org/abs/2010.06620> · <https://doi.org/10.1103/PhysRevLett.126.011102>.
5. **Schwarz, R. et al. (2020).** *Long term measurement of the $^{87}\text{Sr}$ clock frequency at the limit of primary Cs clocks.* Phys. Rev. Research **2**, 033242. `arXiv:2005.07408` — <https://arxiv.org/abs/2005.07408> · <https://doi.org/10.1103/PhysRevResearch.2.033242>.
6. **McGrew, W. F. et al. (2019).** *Towards the optical second: verifying optical clocks at the SI limit.* Optica **6**, 448. `arXiv:1811.05885` — <https://arxiv.org/abs/1811.05885> · <https://doi.org/10.1364/OPTICA.6.000448>.
7. **Sherrill, N. et al. (2023).** *Analysis of atomic-clock data to constrain variations of fundamental constants.* New J. Phys. **25**, 093012. `arXiv:2302.04565` — <https://arxiv.org/abs/2302.04565>.
8. **Touboul, P. et al. (MICROSCOPE Collaboration) (2022).** *MICROSCOPE Mission: Final Results of the Test of the Equivalence Principle.* Phys. Rev. Lett. **129**, 121102. `arXiv:2209.15487` — <https://arxiv.org/abs/2209.15487> · <https://doi.org/10.1103/PhysRevLett.129.121102>.
9. **Wagner, T. A., Schlamminger, S., Gundlach, J. H., & Adelberger, E. G. (2012).** *Torsion-balance tests of the weak equivalence principle.* Class. Quant. Grav. **29**, 184002. `arXiv:1207.2442` — <https://arxiv.org/abs/1207.2442> · <https://doi.org/10.1088/0264-9381/29/18/184002>.
10. **Damour, T., & Donoghue, J. F. (2010).** *Equivalence principle violations and couplings of a light dilaton.* Phys. Rev. D **82**, 084033 (`arXiv:1007.2792` — <https://arxiv.org/abs/1007.2792>); and *Phenomenology of the Equivalence Principle with Light Scalars*, Class. Quant. Grav. **27**, 202001 (`arXiv:1007.2790` — <https://arxiv.org/abs/1007.2790>).
11. **Hees, A., Minazzoli, O., Savalle, E., Stadnik, Y. V., & Wolf, P. (2018).** *Violation of the equivalence principle from light scalar dark matter.* Phys. Rev. D **98**, 064051. `arXiv:1807.04512` — <https://arxiv.org/abs/1807.04512> · <https://doi.org/10.1103/PhysRevD.98.064051>.
12. **Flambaum, V. V., & Mansour, A. J. (2025).** *Constraints on the Variation of the QCD Interaction Scale $\Lambda_{\rm QCD}$.* `arXiv:2508.07266` — <https://arxiv.org/abs/2508.07266>.
13. **Beeks, K. et al. (2024).** *Fine-structure constant sensitivity of the Th-229 nuclear clock transition.* `arXiv:2407.17300` — <https://arxiv.org/abs/2407.17300>.
14. **Martins, C. J. A. P. (2025).** *Varying fundamental constants cosmography.* Phys. Dark Univ. `arXiv:2508.18458` — <https://arxiv.org/abs/2508.18458>.
15. **Martins, C. J. A. P. (2017).** *The status of varying constants: a review of the physics, searches and implications.* Rep. Prog. Phys. **80**, 126902. `arXiv:1709.02923` — <https://arxiv.org/abs/1709.02923>.
16. **Muller, S. et al. (2025).** *A sub-ppm upper limit on the cosmological variations of the fine structure constant $\alpha$.* Astronomy & Astrophysics (Dec 2025). `arXiv:2512.14441` — <https://arxiv.org/abs/2512.14441>.
17. **Dreyer, A. M., & Martins, C. J. A. P. (2026).** *Probing Unification Scenarios with Big Bang Nucleosynthesis.* `arXiv:2604.04870` — <https://arxiv.org/abs/2604.04870>.
18. **Ali, M. (2026).** *Clock--WEP Tests of String-Derived Dilaton and Modulus Sectors.* `arXiv:2610.35947` — <https://arxiv.org/abs/2610.35947>.
19. **Melchiorri, A. (2026).** *Atomic clocks, free-fall tests, and the relativistic galaxy dipole as probes of quintessence coupled to photons and dark matter.* Phys. Rev. D (accepted). `arXiv:2611.41301` — <https://arxiv.org/abs/2611.41301>.
20. **OpenRSI Physics Commons Problem Page & Prior-Issue Audit:** PC-000892 (<https://openrsi.foundation/openrsi-physics/#commons/p/PC-892>) and upheld sibling challenge on PC-329 (<https://github.com/OpenRSI-Foundation/physics-commons/issues/8346>).

---

## Comparison with known results

### Prior Physics Commons Submissions & Challenges

A quoted GitHub API search of `OpenRSI-Foundation/physics-commons` for `"PC-892"` and `"PC-000892"` returned **0 prior submissions or challenges** for PC-000892 (a single closed issue `#8074` matched `892` solely through the meson state $K^*(892)^0$ in PC-1486). For sibling problem **PC-329 / PC-000329** (fine-structure constant only), there are **0 prior solution submissions** and **1 closed challenge** (`#8346`, upheld 2026-12-26, <https://github.com/OpenRSI-Foundation/physics-commons/issues/8346>), which updated PC-000329's settled benchmark from Lange et al. (2021) to Filzinger et al. (2023); our analysis builds directly on Filzinger et al. (2023) and does not duplicate `#8346`.

### Quantitative Comparison Against the 2025–2026 Published Record

| Quantity / Result | Best Published Record (Source) | This Work (Verified in `verify.py`) | Improvement / Resolution |
| :--- | :--- | :--- | :--- |
| Secular $\frac{d}{dt}\ln(g_{\rm Cs}\bar\mu)$ | $(+4.20\pm 1.30)\times 10^{-17}\,\text{yr}^{-1}$ ($3.23\sigma$, Uzan 2025 Eq. 2616) | $(+3.40\pm 2.86)\times 10^{-17}\,\text{yr}^{-1}$ ($1.19\sigma$, $\rho_{\rm PTB}=0.5$; $+3.44\pm 2.35$, $1.47\sigma$ at $\rho=0$) | Removes $1.513\times$ $\sigma$-underestimation, 17-point Sr/Cs double-count, and PTB CSF correlation; resolves spurious $3.23\sigma$ drift |
| Secular $\dot{\bar\mu}/\bar\mu$ | $(+3.09\pm 1.42)\times 10^{-17}\,\text{yr}^{-1}$ ($2.18\sigma$, Uzan 2025 Eq. 2626) | $(+2.30\pm 2.92)\times 10^{-17}\,\text{yr}^{-1}$ ($0.79\sigma$, Dinh 2009); $(-3.93\pm 4.80)\times 10^{-17}$ (shell model) | Resolves spurious $2.18\sigma$ drift; maps full nuclear-model spread |
| Pure-gluonic $\dot\Lambda_{\rm QCD}/\Lambda_{\rm QCD}$ | $(+3.2\pm 3.5)\times 10^{-17}\,\text{yr}^{-1}$ (Flambaum & Mansour 2025, single clock) | $(+3.75\pm 2.39)\times 10^{-17}\,\text{yr}^{-1}$ ($\rho=0$); $(+3.79\pm 2.87)\times 10^{-17}$ ($\rho=0.5$) | **$1.48\times$** ($\rho=0$) to **$1.23\times$** ($\rho=0.5$) tighter via de-duplicated optical/Cs + E3/E2 nuclear-radius shift |
| Annual LPI $k_{\bar\mu},\,k_e$ | $\sigma_{k_\mu}=4.2\times 10^{-7}$, $\sigma_{k_e}=4.3\times 10^{-7}$ (Uzan 2025); $\sigma_{k_\mu}=4.5\times 10^{-7}$ (Lange 2021) | $k_{\bar\mu}=(+0.42\pm 3.71)\times 10^{-7}$, $k_e=(-0.65\pm 3.85)\times 10^{-7}$ ($\rho_{\rm PTB}=0.5$); $\sigma=3.14, 3.31\times 10^{-7}$ ($\rho=0$) | Fixes 5 errors in Uzan (2025) and tightens $k_{\bar\mu}, k_e$ by $1.13\times$–$1.34\times$ |
| 4-charge DD EFT $F_A=1$ rank | Claimed invertible from $(a_1,\dots,a_4)$ (Damour & Donoghue 2010 Sec. V) | Proven rank 3 ($\det J=0$, null vector $\boldsymbol v_{\rm flat}$); full-$F_A$ $\kappa=8.90\times 10^5$ | Corrects Sec. V invertibility claim; proves WEP-only 4-charge near-singularity |
| 4-charge $(D_{\hat m},D_e,D_{m_e},D_{\delta m})$ closure (no $\dot\varphi_0$) | Singular/unclosed in WEP-only; truncated to 2 charges in Ali (2026) & 1–2 couplings in Melchiorri (2026) | $\sigma=(1.12\times 10^{-10},\, 3.53\times 10^{-10},\, 3.70\times 10^{-7},\, 6.00\times 10^{-8})$ ($\chi^2/\text{dof}=13.28/16$) | **First closed 4-charge covariance without $\dot\varphi_0$**; **$124\times$–$408\times$** vs Earth WEP-only, **$9.2\times$–$32.7\times$** vs Earth+Sun WEP-only |
| Clock–WEP threshold $|\zeta_{\rm th}|$ | $2.37\times 10^{-8}\,\text{yr}^{-1}$ ($\xi/\alpha_0=0.34$, Ali Oct 2026, 2-ch + Lange 2021) | $5.38\times 10^{-9}$ (2-ch 3-row) to **$5.30\times 10^{-10}\,\text{yr}^{-1}$** (4-ch Earth WEP+LPI + Filzinger 2023) | **$2.98\times$–$4.40\times$** lower in 2-ch; **$33.5\times$–$44.6\times$** lower in untruncated 4-ch EFT |
| Earth-neutral blind spot $\alpha_\oplus=0$ | Unconstrained by MICROSCOPE & Earth WEP | Closed across all 4 couplings by Solar WEP + Solar LPI ($|d_{\hat m}-d_g|<6.2\times 10^{-5}$, $|d_e|<6.7\times 10^{-4}$, 95% CL) | Establishes complete blind-spot closure from H/He vs Fe/SiO$_2$ source contrast |
| PKS 1830$-$211(NE) ALMA $\delta v$ | $-0.048\pm 0.028\,\text{km\,s}^{-1}$; $|\Delta\alpha/\alpha|<0.28 / 0.55\,\text{ppm}$ ($3\sigma$, Muller Dec 2025) | $\chi^2/\text{dof}=74.62/17$ ($p=3.4\times 10^{-9}$, Birge $2.095$) $\Rightarrow -0.0467\pm 0.0606\,\text{km\,s}^{-1}$; $<0.48 / 0.75\,\text{ppm}$ | Uncovers $4.39\times$ inter-epoch overdispersion and provides Birge-robust single-source limits |
| Cosmography $a_2$ (4-param / 6-param) | $-1.6\pm 3.6\,\text{ppm}$ ($\alpha$-only); $-5.0\pm 2.8\,\text{ppm}$ (6-param, Martins Aug 2025) | **$-0.216\pm 1.088\,\text{ppm}$** (4-param Birge); **$-0.563\pm 1.072\,\text{ppm}$** (6-param Birge, $g_2$: $\pm 4.92\,\text{ppm}$) | **$3.33\times$** sharper (4-param) and **$2.61\times$** sharper vs Martins ($2.85\times$ vs baseline, 6-param); **$1.54\times$** sharper on $g_2$ |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-090 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
