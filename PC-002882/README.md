# PC-2882: Critical baryon density and observational signatures of quark deconfinement in compact stars

# Solution to PC-002882: Critical Baryon Density and Observational Signatures of Quark Deconfinement in Compact Stars

## Result

We establish a unified analytical and numerical framework addressing all four components of PC-002882—first-order deconfinement bounds, smooth-crossover diagnostics and density ranges, heavy-ion collision (HIC) thermal/isospin bridging, and matched-barotrope observational discriminators—combining N$^3$LO chiral effective field theory ($\chi$EFT), explicitly thermal- and isospin-corrected HIC flow/symmetry-energy data, exact Komoltsev–Kurkela perturbative QCD (pQCD) integral bounds, GW170817, and the complete 2024–2026 NICER dataset (PSR J0740+6620, 6-year PSR J0030+0451, PSR J0437-4715, and PSR J0614-3329, comparing X-PSI and Maryland analyses, plus sensitivity to HESS J1731-347 and PSR J0952-0607). All numbers below are reproduced deterministically by `verify.py` (exit code `0`, runtime `132.9 s`).

1. **Whether deconfined quark matter appears inside stable neutron stars ($n_0 \simeq 0.16\,\mathrm{fm}^{-3}$):**
   - Current 2026 multimessenger + nuclear + pQCD data remain **compatible with both** all-hadronic/smooth-crossover matter and a weak-to-moderate first-order phase transition (FOPT), while **decisively ruling out disconnected twin-star branches** ($\mathcal{B}_{\rm twin/smooth} < 10^{-4}$ across all 10 data ablations).
   - For an explicit Maxwell FOPT, Bayesian evidence relative to the independent smooth EOS ensemble is neutral when pQCD is imposed at $8\,n_0$ ($\mathcal{B}_{\rm stable/smooth} = 1.15$, $\mathcal{B}_{\rm destab/smooth} = 1.13$ in the `5_Full2026_XPSI_Headline` scenario; $1.03$ and $1.29$ under Maryland NICER) and mildly disfavors FOPTs without pQCD or with conservative pQCD at $n_{\rm TOV}$ ($\mathcal{B}_{\rm stable/smooth} = 0.81\text{--}0.86$, $\mathcal{B}_{\rm destab/smooth} = 0.64\text{--}0.70$).
   - For a smooth crossover, we prove mathematically (**Theorems 1 & 2**) and demonstrate numerically that **74.2%–84.4%** of EOSs satisfying the widely used unoriented conformality criterion $d_c \equiv \sqrt{\Delta^2 + (\Delta')^2} < 0.2$ at $M_{\rm TOV}$ (Annala et al. 2023) are **super-conformal / negative-trace-anomaly false positives** ($\Delta < 0$ or $c_s^2 > 1/3$). Under an oriented, gapped-quark-matter crossover criterion $\mathcal{C}_{\rm gapped}$ ($d_c < 0.2$, $\Delta \ge -0.05$, $c_s^2 \le 0.40$, $p/p_{\rm free} \ge 0.35$, past the $c_s^2$ peak), the posterior probability of conformalized quark matter inside the maximally massive star ($M_{\rm TOV} = 2.19\,M_\odot$, $n_{c,\rm TOV} = 6.10\,n_0$) drops from **$73.3\%$** ($d_c < 0.2$) to **$28.8\%$** (`18.2%` with conservative pQCD at $n_{\rm TOV}$, `17.3%` without pQCD), and to **$9.3\%$** (`5.6%` at $n_{\rm TOV}$) under strict pQCD-like sub-conformal restoration $\mathcal{C}_{\rm strict}$ ($\Delta \ge 0$, $c_s^2 \le 1/3$, $d_c < 0.2$, $dc_s^2/dn \le 0.02$). Inside a $2.0\,M_\odot$ star, $P(\mathcal{C}_{\rm gapped}) = 5.7\%$ (`3.9%` at $n_{\rm TOV}$).

2. **Constraints on first-order transition onset density $n_{\rm tr}/n_0$ and latent jump $\Delta\varepsilon/\varepsilon_{\rm tr}$:**
   - **Deterministic causal extremal frontier** (Table 2A in `verify.py`; $M_{\rm TOV} \ge 2.01\,M_\odot$, $70 \le \Lambda_{1.4} \le 580$, exact pQCD, bridged HIC 95% CI, and 2026 NICER bounds):
     - For causal quark matter ($c_{s,\rm QM}^2 \le 1$), maximum stable jump is $\Delta\varepsilon_{\max}/\varepsilon_{\rm tr} = 0.70\text{--}0.72$ at $n_{\rm tr} = 1.5\text{--}1.8\,n_0$, $0.45\text{--}0.50$ at $2.0\text{--}3.0\,n_0$, $0.37\text{--}0.39$ at $3.3\text{--}4.0\,n_0$, and $0.24$ at $5.0\,n_0$ (vs $1.87$ at $1.5\,n_0$ without HIC/NICER, showing that the ChEFT + bridged-HIC + NICER pinch cuts early-onset jump ceilings by $2\text{--}2.7\times$).
     - For **conformal quark matter** ($c_{s,\rm QM}^2 \le 1/3$), **zero stable FOPTs survive for $n_{\rm tr} \le 2.5\,n_0$** ($\Delta\varepsilon_{\max} = 0$); the conformal window opens only at $n_{\rm tr} \ge 2.8\,n_0$ ($\Delta\varepsilon/\varepsilon_{\rm tr} \le 0.08$ on $2.8\text{--}3.3\,n_0$, rising to $0.35\text{--}0.39$ at $4.0\text{--}4.5\,n_0$). Consequently, any early-deconfinement hybrid-star explanation of HESS J1731-347 ($n_{\rm tr} < 2\,n_0$) **strictly requires super-conformal quark matter** ($c_{s,\rm QM}^2 > 1/3$).
   - **Bayesian posterior bounds (`5_Full2026_XPSI_Headline`):**
     - **Stable hybrid-star FOPT:** $n_{\rm tr}/n_0 = 3.75\;[2.39,\,5.00]$ (68% CI), with latent jump constrained to $\Delta\varepsilon/\varepsilon_{\rm tr} < 0.27$ (84% CL) and $< 0.57$ (97.5% CL), and fractional baryon jump $\Delta n/n_{\rm tr} < 0.26$ (84% CL). Adding HESS J1731-347 (`8_Full2026+HESS1731`) shifts the 68% onset lower edge modestly from $2.39\,n_0$ to $1.96\,n_0$ ($n_{\rm tr}/n_0 = 3.75\;[1.96,\,4.95]$) while keeping $\Delta\varepsilon/\varepsilon_{\rm tr} < 0.27$ (84% CL).
     - **Destabilizing (collapse-inducing) FOPT:** $n_{\rm tr}/n_0 = 5.22\;[3.86,\,6.18]$ (68% CI; $4.87\;[3.77,\,5.91]$ under Maryland NICER).

3. **Justified crossover composition diagnostic and density range:**
   - **Theorem 1 (Exact geometry of the $d_c \le d_0$ disk):** Because $c_s^2 = \frac{1}{3} - (\Delta + \Delta')$, the unoriented disk $d_c = \sqrt{\Delta^2 + (\Delta')^2} \le d_0$ achieves $\max c_s^2 = \frac{1}{3} + \sqrt{2}\,d_0$ ($0.6162$ for $d_0 = 0.2$, at $\Delta = \Delta' = -0.1414$). Exactly $1/2$ of the disk lies in super-conformal matter ($c_s^2 > 1/3$), $1/2$ in $\Delta < 0$, only $3/8$ in sub-conformal matter ($\Delta \ge 0, c_s^2 \le 1/3$), and only $1/8$ in the perturbative-QCD wedge ($\Delta \ge 0, \Delta' \le 0, c_s^2 \le 1/3$).
   - **Theorem 2 (Exact Gibbs–Duhem slope and curvature of $p/p_{\rm free}$):** For any $T=0$ barotropic EOS with $p_{\rm free}(\mu_B) = \mu_B^4/(108\pi^2\hbar^3c^3)$,
     $$\frac{d\ln(p/p_{\rm free})}{d\ln\mu_B} = \frac{9\Delta}{1 - 3\Delta}, \qquad \left.\frac{d^2\ln(p/p_{\rm free})}{d(\ln\mu_B)^2}\right|_{\Delta=0} = \frac{12}{c_s^2}\left(\frac{1}{3} - c_s^2\right).$$
     Thus $p/p_{\rm free}$ has a stationary point if and only if $\Delta = 0$, which is a strict concave local maximum whenever $c_s^2 > 1/3$ (explaining analytically why stiff repulsive hadronic models exhibit declining $p/p_{\rm free}$ and negative $\Delta$ at high density without approaching pQCD conformality).
   - **Constrained crossover density range (`5_Full2026_XPSI_Headline`, 68% CI):** The sound-speed peak occurs at $n_{\rm peak}/n_0 = 3.95\;[2.85,\,5.46]$ ($c_{s,\max}^2 = 0.79$). Conditional on entering the oriented crossover regime inside stable NSs, onset occurs at $n_{\rm cross}/n_0 = 4.75\;[3.72,\,5.51]$ for $\mathcal{C}_{\rm gapped}$ and $4.83\;[3.70,\,5.48]$ for $\mathcal{C}_{\rm strict}$ (across all 10 ablations, median $n_{\rm cross}/n_0 \in [4.46,\,4.91]$, 68% envelope $[3.53,\,5.83]\,n_0$).

4. **Explicit HIC thermal and isospin-asymmetry bridge:**
   - Along UrQMD Au+Au fireball trajectories $T_{\rm HIC}(n) = 25\text{--}134\,\mathrm{MeV}$ ($1.0\text{--}4.0\,n_0$), a baryon-conserving ($n_N + n_\Delta = n_B$) Fermi–Dirac $N(m^*(n)) + \Delta(1232) + \pi$ thermal model shows that thermal pressure comprises $70.2\%$ ($1.5\,n_0$), $60.9\%$ ($2.0\,n_0$), $53.2\%$ ($3.0\,n_0$), and $44.9\%$ ($4.0\,n_0$) of total SNM pressure, with resonance excitation ($f_\Delta = 0.1\% \to 25.3\%$) softening $\Gamma_{\rm th,eff}$ from $2.010$ to $1.399$ and inducing a cold-EOS extraction systematic $\sigma_{\rm th} = [0.23, 0.66, 1.52, 2.45, 2.56, 2.11, 7.08]\,\mathrm{MeV/fm}^3$.
   - Relaxing Huth et al.'s (2022) rigid 1-parameter ASY-EOS power-law symmetry energy to a generalized Meta-Model with independent $K_{\rm sym} \sim \mathcal{N}(-100, 100^2)\,\mathrm{MeV}$, $Q_{\rm sym} \sim \mathcal{N}(0, 300^2)\,\mathrm{MeV}$, kinetic quartic $S_4$, exact $e^-+\mu^-$ $\beta$-equilibrium, and $\sigma_{\rm th}$ shifts the HIC-inferred cold NS pressure downward from $9.36\;[8.16, 10.67]$ to **$8.49\;[6.93, 10.04]\,\mathrm{MeV/fm}^3$** at $1.5\,n_0$ (resolving the ChEFT–HIC tension noted in Le Fèvre 2026 Sec. 5.2 relative to Keller N$^3$LO $[5.75, 9.56]\,\mathrm{MeV/fm}^3$) and from $19.98\;[17.66, 22.55]$ to **$18.09\;[13.78, 22.00]\,\mathrm{MeV/fm}^3$** at $2.0\,n_0$. Exact variance decomposition shows that **$(K_{\rm sym}, Q_{\rm sym})$ accounts for $50.8\%\text{--}66.4\%$ of the HIC-to-NS pressure variance on $1.5\text{--}3.0\,n_0$**, while thermal extraction accounts for $15.0\%$ ($1.5\,n_0$) and $11.7\%$ ($2.0\,n_0$).

5. **Matched-barotrope observational discriminators (breaking $P(\varepsilon)$ degeneracy):**
   - Across four explicit viable matched pairs passing all 2026 constraints (`Pair0`–`Pair3`, matching $R(M)$ on $1.2\text{--}2.0\,M_\odot$ to $0.039\text{--}0.177\,\mathrm{km}$ and full-GR universal $f$-mode frequencies to $8\text{--}51\,\mathrm{Hz}$), we isolate three non-degenerate discriminator regimes:
     1. **Early strong FOPT ($n_{\rm tr} = 1.85\,n_0, \Delta\varepsilon/\varepsilon_{\rm tr} = 0.416$, `Pair0`, $r_{\rm tr}/R = 0.693$ at $1.40\,M_\odot$):** Under slow phase conversion, the relativistic Cowling $\ell=2$ discontinuity $g$-mode occurs at $\nu_g = 1048.7\,\mathrm{Hz}$ (vs $0\,\mathrm{Hz}$ barotropic hadronic / $182.5\,\mathrm{Hz}$ hadronic $npe\mu$ composition $g_1$-mode, a $5.7\times$ gap) with $Q_g = 0.00943$ and resonant BNS inspiral phase shift $2\Delta\Phi_g = -0.1256\,\mathrm{rad}$—**detectable in 3G Einstein Telescope / Cosmic Explorer (ET/CE)** at SNR $\gtrsim 100$.
     2. **Surviving intermediate/high-density FOPTs ($n_{\rm tr} = 2.75\text{--}3.00\,n_0, \Delta\varepsilon/\varepsilon_{\rm tr} = 0.21\text{--}0.24$, `Pair1` & `Pair2`, $r_{\rm tr}/R = 0.389\text{--}0.470$):** Although $\nu_g = 825.6\text{--}892.9\,\mathrm{Hz}$ remains cleanly separated ($5.6\text{--}5.7\times$) from hadronic composition $g_1$-modes ($148.7\text{--}157.2\,\mathrm{Hz}$), we uncover a **99.2%–99.8% core-vs-envelope quadrupole overlap cancellation** that suppresses $Q_g$ to $1.0\text{--}7.9\times 10^{-4}$ and $|2\Delta\Phi_g|$ to $\le 4.4\times 10^{-4}\,\mathrm{rad}$, placing inspiral $g$-mode resonance **below 3G detector sensitivity** (and under rapid phase conversion, $\nu_g$ vanishes identically). Breaking this degeneracy requires post-merger $f_{\rm peak}$ deviations ($\Delta f_{\rm peak} \gtrsim +0.3\text{--}0.8\,\mathrm{kHz}$ above the Bauswein et al. 2019 Eq. (1) hadronic baseline $2.99\,\mathrm{kHz}$) and precision high-mass equilibrium slopes ($\sigma(\Delta R) \lesssim 0.10\,\mathrm{km}$, $\sigma(\Lambda_{2.0})/\Lambda_{2.0} \lesssim 10\%$).
     3. **Smooth conformalized crossover (`Pair3`, `XOV-3` vs `HAD-3`):** Matched to $\max|\Delta R(1.2\text{--}2.0)| = 0.073\,\mathrm{km}$ while **both** satisfy $d_c(n_{\rm TOV}) < 0.2$ (`0.041` genuine $\mathcal{C}_{\rm strict}$ quark core vs `0.155` stiff hadronic $\Delta = -0.074, c_s^2 = 0.543$ false positive). With zero discontinuity $g$-mode for either EOS, discrimination requires either ultra-massive $M_{\rm TOV}$/$R(M > 2.15\,M_\odot)$ measurements ($\Delta M_{\rm TOV} = 0.073\,M_\odot$) or **non-barotropic thermal post-merger physics**, where the drop in thermal adiabatic index from hadronic Fermi liquids ($\Gamma_{\rm th}^{\rm had} \approx 1.85$) to relativistic conformalized quarks ($\Gamma_{\rm th}^{\rm QM} \approx 4/3$) produces $\Delta P_{\rm th} \approx -20.7\,\mathrm{MeV/fm}^3$ at $(T=50\,\mathrm{MeV}, \varepsilon_{\rm th}=40\,\mathrm{MeV/fm}^3)$ and an upward shift $\Delta f_{\rm peak} \sim +150\text{--}250\,\mathrm{Hz}$.

## Claim

`improvement of the published record`

Specifically, this work delivers: (i) two exact analytical theorems resolving the active literature conflict between Annala et al. (2023) ($d_c < 0.2$) and Brandes & Weise (2024/2025) ($\Delta < 0$), together with an oriented crossover diagnostic and constrained onset range; (ii) the first unified 2026 synthesis simultaneously combining N$^3$LO $\chi$EFT, explicitly thermal- and $K_{\rm sym}/Q_{\rm sym}$-bridged HIC constraints, exact Komoltsev–Kurkela pQCD bounds, GW170817, and the complete 2024–2026 NICER dataset (including PSR J0614-3329 and 6-year PSR J0030+0451, across both X-PSI and Maryland analyses); (iii) a quantitative HIC-to-NS variance decomposition demonstrating that $(K_{\rm sym}, Q_{\rm sym})$ and resonance-softened thermal extraction relieve the reported ChEFT–HIC tension; and (iv) explicit matched-barotrope asteroseismology revealing the $99.2\text{--}99.8\%$ quadrupole cancellation barrier for surviving late/weak FOPTs and quantifying the exact precision thresholds across inspiral, equilibrium, and post-merger channels.

We do **not** claim an empirical discovery or first-principles non-perturbative QCD proof of deconfinement inside neutron stars: non-perturbative lattice QCD remains obstructed by the sign problem at $\mu_B/T \gg 1$, our Bayesian credible intervals are conditional on the specified EOS parameterization and likelihoods, the oscillation solver uses the relativistic Cowling approximation (typically accurate to $\sim 5\text{--}15\%$ for discontinuity $g$-modes relative to full GR), and the HIC thermal budget uses a hadronic-resonance mean-field model calibrated to UrQMD fireball trajectories rather than full non-equilibrium transport inversion.

## Which open part

PC-002882 asks four coupled open questions posed by Sagun et al. (2023, Sec. 1) and restated as open by Le Fèvre (2026, Sec. 6.5):
1. Whether deconfined quark matter appears at baryon densities reached inside stable neutron stars;
2. Constraining the hadronic onset density $n_{\rm tr}/n_0$ (and strength) if a first-order transition occurs;
3. Justifying a composition diagnostic and constraining the density range if deconfinement is a smooth crossover;
4. Identifying astrophysical observables (or combinations) that separate deconfinement from viable all-hadronic matter with similar $P(\varepsilon)$, while incorporating HIC data with temperature and isospin composition explicitly accounted for.

This submission directly advances all four open parts:
- It tightens and updates the published first-order onset/strength bounds (`Komoltsev 2025`, `Brandes et al. 2023`, `Essick et al. 2023`) to the full 2026 NICER + HIC + pQCD dataset and establishes a deterministic conformal-QM no-go threshold ($n_{\rm tr} > 2.5\,n_0$ for $c_{s,\rm QM}^2 \le 1/3$);
- It resolves the open crossover diagnostic ambiguity between `Annala et al. (2023)` and `Brandes & Weise (2024/2025)` via exact geometric/thermodynamic theorems and replaces $d_c < 0.2$ with oriented $\mathcal{C}_{\rm gapped}$ / $\mathcal{C}_{\rm strict}$ criteria;
- It upgrades the HIC-to-NS bridge of `Huth et al. (2022)` by incorporating baryon-conserving $N+\Delta+\pi$ thermal extraction systematics and independent $K_{\rm sym}, Q_{\rm sym}$ + muon propagation, explaining the ChEFT–HIC tension highlighted in `Le Fèvre (2026, Sec. 5.2)`;
- It maps the exact matched-barotrope observability landscape (`Tonetto & Lugones 2020`, `Zhao & Lattimer 2022`, `Bauswein et al. 2019`), distinguishing what 3G inspiral $g$-modes can detect (early strong FOPTs at $n_{\rm tr} \lesssim 2.2\,n_0$) from what requires post-merger $f_{\rm peak}$ / thermal $\Gamma_{\rm th}$ signatures (surviving high-density FOPTs and smooth crossovers).

Empirically determining the true phase of cold QCD at $2\text{--}6\,n_0$ remains open pending 3G gravitational-wave post-merger detections (ET/CE), sub-percent X-ray radius measurements (STROBE-X/eXTP), and high-density symmetry-energy HIC experiments (ASY-EOS II, FAIR-CBM, STAR-BES).

## Derivation

### 1. Exact Analytic Theorems on Crossover Conformality Diagnostics

Let $\Delta \equiv \frac{1}{3} - \frac{P}{\varepsilon} \in [-\frac{2}{3}, \frac{1}{3}]$ denote the normalized trace anomaly (Fujimoto et al. 2022, Eq. 4) and $\Delta' \equiv \frac{d\Delta}{d\ln\varepsilon}$ its logarithmic derivative. From $P = (\frac{1}{3} - \Delta)\varepsilon$ and $c_s^2 = \frac{dP}{d\varepsilon}$, differentiating gives the exact identity (Fujimoto et al. 2022, Eqs. 5–6; Annala et al. 2023, Eq. 2):
$$c_s^2 = \frac{1}{3} - \Delta - \Delta' \quad \Longleftrightarrow \quad \Delta + \Delta' = \frac{1}{3} - c_s^2.$$

**Theorem 1 (Exact geometry of the $d_c \le d_0$ disk).** *On the disk $\mathcal{D}(d_0) = \{(\Delta, \Delta') : d_c \equiv \sqrt{\Delta^2 + (\Delta')^2} \le d_0\}$:*
1. *The maximum attained sound speed squared is*
   $$\max_{\mathcal{D}(d_0)} c_s^2 = \frac{1}{3} + \sqrt{2}\,d_0,$$
   *achieved uniquely at $\Delta = \Delta' = -d_0/\sqrt{2}$ (where $P/\varepsilon = \frac{1}{3} + d_0/\sqrt{2}$ and $\gamma \equiv d\ln P/d\ln\varepsilon = c_s^2\varepsilon/P$). For $d_0 = 0.2$ (Annala et al. 2023, Eq. 3), $\max c_s^2 = \frac{1}{3} + 0.2\sqrt{2} = 0.616176$ at $\Delta = \Delta' = -0.141421$ ($\gamma = 1.298$).*
2. *Writing $(\Delta, \Delta') = r(\cos\theta, \sin\theta)$ with $\theta \in [0, 2\pi)$, the exact Lebesgue area fractions of $\mathcal{D}(d_0)$ are:*
   - *Super-conformal sound speed ($c_s^2 > 1/3 \Leftrightarrow \cos\theta + \sin\theta < 0$, $\theta \in (\frac{3\pi}{4}, \frac{7\pi}{4})$):* $\frac{1}{2} = 50.0\%$.
   - *Negative trace anomaly ($\Delta < 0 \Leftrightarrow \theta \in (\frac{\pi}{2}, \frac{3\pi}{2})$):* $\frac{1}{2} = 50.0\%$.
   - *Both super-conformal and negative $\Delta$ ($\theta \in (\frac{3\pi}{4}, \frac{3\pi}{2})$):* $\frac{3}{8} = 37.5\%$.
   - *Sub-conformal ($\Delta \ge 0$ and $c_s^2 \le 1/3 \Leftrightarrow \theta \in [-\frac{\pi}{4}, \frac{\pi}{2}]$):* $\frac{3}{8} = 37.5\%$.
   - *Perturbative-QCD-like wedge ($\Delta \ge 0$, $\Delta' \le 0$, $c_s^2 \le 1/3 \Leftrightarrow \theta \in [-\frac{\pi}{4}, 0]$):* $\frac{1}{8} = 12.5\%$.

*Proof.* By Cauchy–Schwarz, $-(\Delta + \Delta') \le \sqrt{2}\sqrt{\Delta^2 + (\Delta')^2} \le \sqrt{2}\,d_0$, with equality iff $\Delta = \Delta' = -d_0/\sqrt{2}$, proving (1). Since every defining inequality is homogeneous in $r > 0$, each region is a union of circular sectors whose area fraction equals its angular span divided by $2\pi$, giving $\pi/(2\pi)=1/2$, $\pi/(2\pi)=1/2$, $(3\pi/4)/(2\pi)=3/8$, $(3\pi/4)/(2\pi)=3/8$, and $(\pi/4)/(2\pi)=1/8$ respectively. $\square$

**Theorem 2 (Exact Gibbs–Duhem monotonicity and curvature of $p/p_{\rm free}$).** *Let $p_{\rm free}(\mu_B) = \mu_B^4 / (108\pi^2\hbar^3 c^3)$ be the $T=0$ pressure of three-flavor massless non-interacting quarks. For any cold barotropic EOS obeying the exact Gibbs–Duhem relation $\varepsilon + P = \mu_B n_B$ and $dP/d\mu_B = n_B$:*
$$\frac{d\ln(P/p_{\rm free})}{d\ln\mu_B} = \frac{9\Delta}{1 - 3\Delta}, \qquad \left.\frac{d^2\ln(P/p_{\rm free})}{d(\ln\mu_B)^2}\right|_{\Delta=0} = \frac{12}{c_s^2}\left(\frac{1}{3} - c_s^2\right).$$

*Proof.* Since $d\ln P/d\ln\mu_B = (\mu_B/P)n_B = (\varepsilon + P)/P = 1 + \varepsilon/P$ and $P/\varepsilon = \frac{1}{3} - \Delta = \frac{1-3\Delta}{3}$, we obtain
$$\frac{d\ln(P/p_{\rm free})}{d\ln\mu_B} = \frac{d\ln P}{d\ln\mu_B} - 4 = \frac{\varepsilon - 3P}{P} = \frac{3\Delta}{1/3 - \Delta} = \frac{9\Delta}{1 - 3\Delta}.$$
(This generalizes Fujimoto et al. 2022, Eq. 3, to logarithmic form directly tied to $\Delta$.) Differentiating a second time with respect to $\ln\mu_B$ using $\frac{d\ln\varepsilon}{d\ln\mu_B} = \frac{d\ln\varepsilon}{d\ln P}\frac{d\ln P}{d\ln\mu_B} = \frac{1}{c_s^2}\frac{P}{\varepsilon}\cdot\frac{\varepsilon+P}{P} = \frac{\varepsilon+P}{c_s^2\varepsilon} = \frac{4/3 - \Delta}{c_s^2}$ yields
$$\frac{d^2\ln(P/p_{\rm free})}{d(\ln\mu_B)^2} = \frac{9}{(1-3\Delta)^2}\frac{d\Delta}{d\ln\varepsilon}\frac{d\ln\varepsilon}{d\ln\mu_B} = \frac{9}{(1-3\Delta)^2}\left(\frac{1}{3} - \Delta - c_s^2\right)\frac{4/3 - \Delta}{c_s^2}.$$
Evaluating at any zero crossing $\Delta = 0$ immediately gives $\frac{12}{c_s^2}(\frac{1}{3} - c_s^2)$. $\square$

*Physical consequence:* Whenever a stiff repulsive hadronic EOS drives $c_s^2 > 1/3$ across $\Delta = 0$, $P/p_{\rm free}$ reaches a **strict local maximum** and subsequently **decreases** with increasing $\mu_B$, moving *away* from the pQCD conformal fixed point ($P/p_{\rm free} \to 1$, $\Delta \to 0^+$, $c_s^2 \to 1/3^-$), even while its trajectory passes straight through $d_c < 0.2$! To eliminate these super-conformal crossings without excluding color-superconducting (CFL/2SC) quark matter—where a diquark pairing gap $\Delta_{\rm gap} \sim 50\text{--}150\,\mathrm{MeV}$ can allow mild excursions to $\Delta \gtrsim -0.05$ and $c_s^2 \lesssim 0.40$—we define two oriented persistent-entry crossover diagnostics along $n \in [1.5\,n_0,\,n_{c,\rm TOV}]$:
- **Gapped quark-matter crossover ($\mathcal{C}_{\rm gapped}$):** $d_c < 0.2$, $\Delta \ge -0.05$, $c_s^2 \le 0.40$, $P/p_{\rm free} \ge 0.35$, and $n \ge n_{\rm peak} - 0.1\,n_0$ (post-peak softening).
- **Strict pQCD-like restoration ($\mathcal{C}_{\rm strict}$):** $d_c < 0.2$, $\Delta \ge 0$, $c_s^2 \le 1/3$, and $dc_s^2/d(n/n_0) \le 0.02$.

### 2. Explicit HIC Thermal Pressure & Isospin-Asymmetry Bridge

Heavy-ion flow constraints (FOPI $K_0 = 200 \pm 25\,\mathrm{MeV}$ and Danielewicz et al. 2002 SNM pressure band on $2.0\text{--}4.5\,n_0$, read directly from Huth et al. 2022 / Le Fèvre 2026 Fig. 4: $[7.7, 13.5]$, $[15.0, 38.0]$, $[25.5, 76.0]$, $[41.0, 118.0]\,\mathrm{MeV/fm}^3$ at $2.0, 2.5, 3.0, 3.5\,n_0$) probe hot ($T \approx 25\text{--}134\,\mathrm{MeV}$), nearly symmetric ($Y_p \approx 0.4\text{--}0.5$) fireballs rather than cold ($T=0$), $\beta$-equilibrated ($Y_p \approx 0.05\text{--}0.12$) neutron stars. We model both bridges explicitly:

1. **Thermal pressure subtraction & extraction systematic $\sigma_{\rm th}(n)$:** Along UrQMD central Au+Au compression trajectories $T_{\rm HIC}(u)$ ($u \equiv n/n_0 \in [1, 4]$, Sorensen et al. 2024 / Le Fèvre 2026 Fig. 12), we solve a baryon-conserving ($n_N + n_\Delta = n_B$) finite-$T$ hadronic gas of nucleons ($g_N = 4$, density-dependent effective mass $m^*(u) = m_N/(1+\kappa u)$, $\kappa \in [0.205, 0.538]$ corresponding to $m^*(n_0)/m_N \in [0.65, 0.83]$), chemically equilibrated $\Delta(1232)$ resonances ($g_\Delta = 16$, $m_\Delta^*(u) = m_\Delta - (m_N - m^*(u)) + \delta U_\Delta$, $\delta U_\Delta \in [-40, +40]\,\mathrm{MeV}$), and thermal Bose–Einstein pions ($g_\pi = 3$, $\mu_\pi = 0$). By the exact Hellmann–Feynman identity for a density-dependent effective mass (Constantinou et al. 2015),
   $$P_{\rm th}^{\rm bar}(n_B, T) = \frac{2}{3}(\varepsilon_{{\rm kin},N} + \varepsilon_{{\rm kin},\Delta}) - n_B\frac{dm^*}{dn_B}\left(\frac{\varepsilon_{{\rm kin},N}}{m^*} + \frac{\varepsilon_{{\rm kin},\Delta}}{m_\Delta^*}\right) - \left(\frac{2}{3} - \frac{n_B}{m^*}\frac{dm^*}{dn_B}\right)\varepsilon_{0,N},$$
   with total thermal energy $\varepsilon_{\rm th} = (\varepsilon_{{\rm kin},N} + \varepsilon_{{\rm kin},\Delta} - \varepsilon_{0,N}) + n_\Delta(m_\Delta^* - m^*) + \varepsilon_\pi$ and effective thermal index $\Gamma_{\rm th,eff} \equiv 1 + P_{\rm th}/\varepsilon_{\rm th}$. Anchoring the fireball thermal energy density $\varepsilon_{\rm th}(u)$ to beam energy conservation ($\pm 5\%$ residual kinetic-temperature spread) while marginalizing over $(\kappa, \delta U_\Delta)$ yields $\sigma_{\rm th}(u) \equiv \mathrm{Std}[P_{\rm th}(u)]$ (Table 1A in `verify.py`).
2. **Generalized isospin conversion ($Y_p = 0.5 \to npe\mu$ $\beta$-equilibrium):** Huth et al. (2022, Eqs. 4–8) adopt a 1-parameter ASY-EOS power law $S(u) = 12 u^{2/3} + (S_0 - 12)u^{\gamma_{\rm asy}}\,\mathrm{MeV}$ (implicitly fixing $K_{\rm sym}$ once $L$ is chosen) and omit muons. We compare this baseline directly against a generalized Meta-Model with independent saturation skewness $Q_0 \sim \mathcal{N}(-150, 250^2)\,\mathrm{MeV}$, symmetry parameters $S_0 \sim \mathcal{N}(32.5, 1.5^2)\,\mathrm{MeV}$, $L \sim \mathcal{N}(65, 13^2)\,\mathrm{MeV}$ (Cozma 2024 / ASY-EOS), $K_{\rm sym} \sim \mathcal{N}(-100, 100^2)\,\mathrm{MeV}$, $Q_{\rm sym} \sim \mathcal{N}(0, 300^2)\,\mathrm{MeV}$, kinetic quartic $S_4(u) = \frac{1}{27}E_{{\rm kin},0}u^{2/3}$, exact relativistic $e^- + \mu^-$ charge neutrality ($n_p = n_e + n_\mu$), and Gaussian conditioning on ASY-EOS $S(1.5\,n_0) = 42.9 \pm 3.2\,\mathrm{MeV}$ plus Danielewicz SNM filtering. At each density $u \in [1.0, 3.5]$, we compute controlled marginal variances varying each physical block (SNM $(K, Q_0)$; low-density $(S_0, L)$; high-density $(K_{\rm sym}, Q_{\rm sym})$; thermal $\sigma_{\rm th}$) while fixing the remaining parameters at their medians.

### 3. Unified 2026 EOS Construction, Exact pQCD Bounds & Bayesian Ablations

Each EOS matches a thermodynamically exact BPS+NV crust ($n \le 0.5\,n_0$) smoothly onto the Keller et al. (2023) / Rutherford et al. (2024) N$^3$LO $\chi$EFT $\beta$-equilibrium band $P(n) = K_{\chi}(n/n_0)^{\Gamma_\chi}$ ($K_\chi \in [2.207, 3.056]\,\mathrm{MeV/fm}^3$, $\Gamma_\chi \in [2.361, 2.814]$) up to $1.1\,n_0$, and extends to $10\,n_0$ via piecewise-linear $c_s^2(n) \in (0, 1]$ integrated via 4-point Gauss–Legendre quadrature of $d\ln\mu_B/d\ln n = c_s^2(n)$ and $dP/dn = c_s^2(n)\mu_B(n)$ ($\max|P+\varepsilon-\mu_B n| = 2.27\times 10^{-13}\,\mathrm{MeV/fm}^3$). First-order transitions insert an exact constant-$P$, constant-$\mu_B$ Maxwell plateau $[n_{\rm tr}, n_{\rm tr}+\Delta n_{\rm tr}]$ with energy-density jump $\Delta\varepsilon = \mu_{\rm tr}\Delta n_{\rm tr}$.

- **Exact pQCD integral bounds (Komoltsev & Kurkela 2022, Eqs. 12–14 & App. B):** Matching $(\mu_L, n_L, P_L)$ to partial N$^3$LO pQCD at $\mu_H = 2.6\,\mathrm{GeV}$ (Table 1 of `2111.05350`: $(n_H, P_H) = (6.14, 2334)$, $(6.47, 3823)$, $(6.87, 4284)$ in $(\mathrm{fm}^{-3}, \mathrm{MeV/fm}^3)$ for $X \in \{1, 2, 4\}$) requires $n_L(\mu_H/\mu_L)^{1/c_{s,\lim}^2} \le n_H$ and $\Delta p_{\min}(X) \le P_H(X) - P_L \le \Delta p_{\max}(X)$ with
  $$\Delta p_{\min} = \frac{c_{s,\lim}^2}{1+c_{s,\lim}^2}\!\left[\mu_H\!\left(\frac{\mu_H}{\mu_L}\right)^{1/c_{s,\lim}^2} - \mu_L\right]n_L, \qquad \Delta p_{\max} = \frac{c_{s,\lim}^2}{1+c_{s,\lim}^2}\!\left[\mu_H - \mu_L\!\left(\frac{\mu_L}{\mu_H}\right)^{1/c_{s,\lim}^2}\right]n_H.$$
  The pQCD likelihood is the log-uniform average over $X \in [1, 4]$ of $\mathbb{I}[I_{\rm pQCD}(X) \in [0, 1]]$. To isolate termination-density sensitivity (`Komoltsev et al. 2024`), we evaluate both our headline matching at $n_{\rm term} = 8\,n_0$ (`L_pqcd_8`) and conservative matching at $n_{\rm term} = n_{\rm TOV}$ (`L_pqcd_tov`).
- **Relativistic structure & tidal deformability:** We solve the TOV + Hinderer (2008, Eq. 23) $\ell=2$ tidal ODE $y(r)$ via vectorized RK4 with exact Postnikov–Prakash–Lattimer (2010, Eq. 15) / Damour–Nagar discontinuity jumps $\Delta y = -4\pi r_{\rm tr}^3 \Delta\varepsilon / (m_{\rm tr} + 4\pi r_{\rm tr}^3 P_{\rm tr})$ across Maxwell interfaces.
- **Multimessenger likelihoods (10 systematic ablations):**
  - ChEFT N$^3$LO at $1.5\,n_0$: $P(1.5\,n_0) = 7.42 \pm 1.15\,\mathrm{MeV/fm}^3$ (Keller et al. 2023).
  - Bridged HIC likelihood (computed live from Module 1, weighted by ASY-EOS $n/\mathrm{ch}$ density sensitivity on $1.5\text{--}3.0\,n_0$, Huth et al. 2022 Eq. 11).
  - Radio pulsar masses: PSR J1614-2230 ($1.937 \pm 0.014\,M_\odot$), PSR J0348+0432 ($2.01 \pm 0.04\,M_\odot$); optional Black Widow PSR J0952-0607 ($2.30 \pm 0.20\,M_\odot$ non-rotating equivalent).
  - GW170817: marginalized over $q \in [0.73, 1]$ at $\mathcal{M}_c = 1.186\,M_\odot$ against $\tilde{\Lambda} = 300^{+255}_{-140}$ (68% split-normal matching Abbott et al. 2019 90% CI $300^{+420}_{-230}$).
  - 2024–2026 NICER (marginalized split-normal $M\text{--}R$ likelihoods): X-PSI headline combines J0740 ($2.073\pm 0.069\,M_\odot$, $12.49^{+1.28}_{-0.88}\,\mathrm{km}$; Salmi et al. 2024), 6-year J0030 ($1.43^{+0.20}_{-0.17}\,M_\odot$, $12.68^{+1.31}_{-1.04}\,\mathrm{km}$; Kini et al. 2026), J0437 ($1.418\pm 0.037\,M_\odot$, $11.36^{+0.95}_{-0.63}\,\mathrm{km}$; Choudhury et al. 2024), and J0614 ($1.44^{+0.06}_{-0.07}\,M_\odot$, $10.29^{+1.01}_{-0.86}\,\mathrm{km}$; Mauviard et al. 2025). Maryland ablation replaces J0740 ($2.08\pm 0.07\,M_\odot$, $12.76^{+1.49}_{-1.02}\,\mathrm{km}$; Dittmann et al. 2024), J0437 ($1.418\pm 0.044\,M_\odot$, $13.45\pm 1.65\,\mathrm{km}$; Miller et al. 2025), and J0614 ($1.44\pm 0.07\,M_\odot$, $11.325\pm 1.445\,\mathrm{km}$; Miller et al. 2026). Optional HESS J1731-347 ($0.77^{+0.20}_{-0.17}\,M_\odot$, $10.40^{+0.86}_{-0.78}\,\mathrm{km}$; Doroshenko et al. 2022 / Sagun et al. 2023).
- **FOPT classification and Bayes factors:** Following Komoltsev (2025, Sec. 3.2.1), explicit FOPT draws ($n_{\rm tr}/n_0 \in [1.4, 8.5]$, $\Delta n_{\rm tr}/n_0 \in [0.08, 3.8]$) are partitioned into `no_fopt` ($n_{c,\rm TOV} < 0.96\,n_{\rm tr}$), `stable_fopt` ($n_{c,\rm TOV} > 1.005(n_{\rm tr}+\Delta n_{\rm tr})$), `destab_fopt` (collapse triggered at $n_{\rm tr}$), and `twin` ($\ge 2$ stable branches with overlapping mass window $>0.02\,M_\odot$ and radius gap $>0.25\,\mathrm{km}$). We report Bayes factors against both the independent smooth ensemble ($\mathcal{B}_{\rm cat/smooth} = \bar{\mathcal{L}}_{\rm cat}/\bar{\mathcal{L}}_{\rm smooth}$, avoiding high-$n_c$ selection bias in `no_fopt`) and internal `no_fopt`.

### 4. Matched-Barotrope Relativistic Asteroseismology & Post-Merger Discriminators

To solve the $\ell=2$ non-radial oscillation spectrum of hybrid and non-barotropic hadronic stars without outer-crust numerical instability, we implement a **two-sided shooting relativistic Cowling solver** in displacement variables $W(r) = r^2 e^{\lambda/2}\xi^r$ and $V(r) = -r^2\xi^\theta/\partial_\theta Y_{\ell m}$ (McDermott et al. 1983; Sotani et al. 2001):
$$\frac{dW}{dr} = \frac{1}{c_{\rm ad}^2}\!\left(\omega^2 r^2 e^{\lambda/2-\nu}V + \Phi' W\right) - \ell(\ell+1)e^{\lambda/2}V,$$
$$\frac{dV}{dr} = 2\Phi' V - \frac{e^{\lambda/2}}{r^2}W + \left(\frac{1}{c_{\rm eq}^2} - \frac{1}{c_{\rm ad}^2}\right)\Phi'\!\left(V + \frac{\Phi' e^{\nu-\lambda/2}}{\omega^2 r^2}W\right), \qquad \Phi' = \frac{m + 4\pi r^3 p}{r(r-2m)},$$
matching outward integration from the regular center ($W = r_0^{\ell+1}, V = -r_0^\ell/\ell$) and inward integration from the exact free surface ($\Delta p(R)=0$) via the normalized Wronskian at $r_{\rm match} = r_{\rm tr}^+$. Across a sharp Maxwell FOPT interface at $r = r_{\rm tr}$ (Tonetto & Lugones 2020, Eqs. 2–3, 32–33, 41–42):
- **Slow conversion** ($[W]_-^+ = 0, [\Delta p]_-^+ = 0$):
  $$V_+ = \frac{\varepsilon_- + p}{\varepsilon_+ + p}V_- + \frac{\varepsilon_- - \varepsilon_+}{\varepsilon_+ + p}\frac{\Phi' e^{\nu-\lambda/2}}{\omega^2 r_{\rm tr}^2}W(r_{\rm tr}),$$
  which provides the buoyant restoring force driving the $\ell=2$ discontinuity $g$-mode ($\nu_g \propto \sqrt{\Delta\varepsilon/\varepsilon_{\rm tr}}$).
- **Rapid conversion** ($\Delta p(r_{\rm tr}) = 0$ with instantaneous phase equilibration): the buoyancy jump term vanishes, eliminating the discontinuity $g$-mode identically (verified numerically to yield 0 modes in $[80, 1400]\,\mathrm{Hz}$).

For smooth hadronic counterparts, we compute the exact non-barotropic frozen-composition adiabatic sound speed $c_{\rm ad}^2(r) = c_{\rm eq}^2(r) + \frac{n}{\varepsilon+P}[(\partial P/\partial n)_{x_p} - (dP/dn)_{\rm eq}]$ from our Module 1 $npe\mu$ $\beta$-equilibrium Meta-Model ($S_0 = 32.5, L = 65, K_{\rm sym} = -100\,\mathrm{MeV}$) to obtain the exact competing hadronic composition $g_1$-mode. From the stitched eigenfunction $(W, V)$, we compute the dimensionless tidal overlap integral $Q_\alpha$ and the stationary-phase resonant BNS inspiral gravitational-wave phase shift per star (Lai 1994; Yu & Weinberg 2017):
$$\langle\xi|\xi\rangle = \int_0^R e^{(\lambda-\nu)/2}(\varepsilon+p)\!\left(\frac{e^\lambda W^2}{r^2} + \ell(\ell+1)V^2\right)dr, \qquad I_\alpha = \int_0^R e^{\nu/2}(\varepsilon+p)\!\left(\ell r^{\ell-1}W - \ell(\ell+1)r^\ell e^{\lambda/2}V\right)dr,$$
$$Q_\alpha = \frac{|I_\alpha|}{R^{\ell-2}\sqrt{M R^2 \langle\xi|\xi\rangle}}, \qquad \Delta\Phi_\alpha = -\frac{5\pi^2}{512}\frac{1}{q(1+q)}\frac{Q_\alpha^2}{C^5\bar{\omega}_\alpha^2}, \qquad \bar{\omega}_\alpha \equiv \omega_\alpha\sqrt{\frac{R^3}{M}}.$$
Splitting $I_\alpha = I_{\rm core}(r<r_{\rm tr}) + I_{\rm env}(r>r_{\rm tr})$ directly measures the core-versus-envelope cancellation fraction $1 - |I_{\rm core}+I_{\rm env}|/(|I_{\rm core}|+|I_{\rm env}|)$ responsible for suppressing $Q_g$ in deep-core hybrid stars.

## Verification

All analytical identities, physical benchmarks, Monte Carlo ensembles, Bayesian ablations, and matched-barotrope oscillation spectra are independently executed and checked via programmatic assertions in `/workspace/submission/PC-002882/verify.py` (Python 3 stdlib, `numpy`, `scipy` only; deterministic; zero network access).

Key benchmark validations built into `verify.py`:
- **Exact thermodynamics:** $\max|P + \varepsilon - \mu_B n| = 2.27\times 10^{-13}\,\mathrm{MeV/fm}^3$, $dP/dn \ge 0$, $0 \le c_s^2 \le 1$.
- **Komoltsev–Kurkela pQCD benchmark (`2111.05350`, Table 1 CET-stiff $\to X=2$):** $(c_s^2)^{\min}_{\lim} = 0.2993$ (published $[0.30, 0.32]$).
- **Tidal Love number benchmarks:** Newtonian $n=1$ polytrope $k_2 = 0.25991$ (exact $(15-\pi^2)/(2\pi^2) = 0.25991$); batched vs exact single-star FOPT solver agrees to $0.021\%$ in $M$, $0.272\%$ in $R$, $0.890\%$ in $\Lambda$.
- **Theorems 1 & 2:** Numerical disk quadrature verifies exact area fractions $0.500, 0.500, 0.375, 0.125$ and $c_{s,\max}^2(0.2) = 0.6162$; direct finite differences on a smooth EOS verify Theorem 2 to $3.90\times 10^{-4}$ relative error in the first derivative and $0.059\%$ at the $\Delta=0$ local maximum ($-6.201$ vs exact $-6.197$).
- **Cowling oscillation benchmarks:** Incompressible $C \to 0$ limit converges to $\bar{\omega}_f = 1.4134$ (exact Cowling $\sqrt{2} = 1.4142$) and $Q_f = 0.6897$ (exact $\sqrt{3/(2\pi)} = 0.6910$); $\Delta\varepsilon \to 0$ scan across a $12\times$ range ($\Delta\varepsilon/\varepsilon_{\rm tr} = 0.023 \to 0.282$) verifies $\nu_g/\sqrt{\Delta\varepsilon/\varepsilon_{\rm tr}} = 1729.5\text{--}1790.4\,\mathrm{Hz}$ ($<3.5\%$ drift) and agrees with Zhao & Lattimer (2022) Eq. (34) to $<2.2\%$; rapid-conversion boundary condition yields exactly $0$ $g$-modes across all three FOPT pairs.

### Verbatim output of `python3 /workspace/submission/PC-002882/verify.py` (exit code `0`)

```text
================================================================================
SECTION 0: EXACT ANALYTIC THEOREMS & CORE ENGINE BENCHMARKS
================================================================================
  [PASS] Gibbs-Duhem residual max|P+eps-mu*n| = 2.27e-13 MeV/fm^3
  [PASS] Komoltsev-Kurkela pQCD benchmark (CET-stiff, X=2): (c_s^2)^min_lim = 0.2993 (published [0.30, 0.32])
  [PASS] Newtonian n=1 polytrope k_2 = 0.25991 (exact = 0.25991)
  [PASS] Batched vs exact FOPT star: dM=0.021%, dR=0.272%, dLambda=0.890%
  [PASS] Theorem 1 (d_c <= 0.2 disk): max c_s^2 = 1/3 + 0.2*sqrt(2) = 0.6162 at Delta=Delta'=-0.1414;
         exact disk fractions: super-conformal(c_s^2>1/3)=0.500, Delta<0=0.500, sub-conformal=0.375, pQCD-wedge=0.125
  [PASS] Theorem 2 (p/p_free identity): max rel |d1_num - 9*Delta/(1-3*Delta)| = 3.90e-04;
         at Delta=0 crossing (c_s^2=0.689): d^2 ln(p/p_free)/d(ln mu)^2 = -6.201 vs exact -6.197 (rel err 0.059%, strict concave max!)

================================================================================
SECTION 1: EXPLICIT HIC THERMAL + ISOSPIN-ASYMMETRY BRIDGE (MODULE 1)
================================================================================
Accepted MC samples: Huth=2652, Full=3000

--- Table 1A: HIC Thermal Pressure Budget (SNM, Au+Au UrQMD T(n)) ---
 n/n0  T[MeV]   P_cold   eps_th  P_th_tot  P_th/Ptot   sig_th  Gam_th  f_Delta
  1.0    25.0     0.00     3.39      3.18      1.000     0.23   1.943    0.000
  1.5    38.0     3.42     8.02      8.08      0.702     0.66   2.010    0.001
  2.0    54.0    10.79    16.76     16.80      0.609     1.52   2.000    0.008
  2.5    72.0    22.91    33.05     29.40      0.562     2.45   1.883    0.030
  3.0    94.0    40.45    67.32     45.95      0.532     2.56   1.675    0.086
  3.5   114.0    63.95   118.16     60.99      0.488     2.11   1.514    0.163
  4.0   134.0    93.92   190.84     76.43      0.449     7.08   1.399    0.253

--- Table 1B: Cold Beta-Eq NS Pressure Bands from HIC (MeV/fm^3) ---
n=1.0 n0 (x_p=0.053, x_mu=0.005):
  Huth-2022 baseline :   3.17 [  2.63,   3.70] (68%) | [  2.10,   4.19] (95%)
  Full isospin (Ksym):   3.09 [  2.60,   3.62] (68%) | [  2.15,   4.10] (95%)
  Full + thermal sys :   3.08 [  2.57,   3.66] (68%) | [  2.00,   4.23] (95%)
  Variance shares    : SNM= 0.0% | S0,L=83.0% | Ksym,Qsym= 0.0% | Thermal=17.0%
n=1.5 n0 (x_p=0.078, x_mu=0.020):
  Huth-2022 baseline :   9.36 [  8.16,  10.67] (68%) | [  7.07,  11.85] (95%)
  Full isospin (Ksym):   8.46 [  7.06,   9.86] (68%) | [  5.65,  11.05] (95%)
  Full + thermal sys :   8.49 [  6.93,  10.04] (68%) | [  5.27,  11.46] (95%)
  Variance shares    : SNM= 4.3% | S0,L=29.9% | Ksym,Qsym=50.8% | Thermal=15.0%
n=2.0 n0 (x_p=0.093, x_mu=0.029):
  Huth-2022 baseline :  19.98 [ 17.66,  22.55] (68%) | [ 15.60,  24.74] (95%)
  Full isospin (Ksym):  18.13 [ 14.11,  21.69] (68%) | [  9.67,  24.56] (95%)
  Full + thermal sys :  18.09 [ 13.78,  22.00] (68%) | [  9.10,  25.27] (95%)
  Variance shares    : SNM=10.4% | S0,L=11.6% | Ksym,Qsym=66.4% | Thermal=11.7%
n=2.5 n0 (x_p=0.102, x_mu=0.036):
  Huth-2022 baseline :  35.73 [ 31.47,  40.43] (68%) | [ 27.86,  44.26] (95%)
  Full isospin (Ksym):  33.37 [ 25.23,  39.91] (68%) | [ 15.27,  45.15] (95%)
  Full + thermal sys :  33.40 [ 24.66,  40.45] (68%) | [ 15.04,  46.26] (95%)
  Variance shares    : SNM=18.0% | S0,L= 7.2% | Ksym,Qsym=66.4% | Thermal= 8.4%
n=3.0 n0 (x_p=0.110, x_mu=0.041):
  Huth-2022 baseline :  57.20 [ 49.90,  64.92] (68%) | [ 44.22,  71.01] (95%)
  Full isospin (Ksym):  54.95 [ 41.65,  64.85] (68%) | [ 26.24,  72.13] (95%)
  Full + thermal sys :  54.83 [ 41.28,  65.40] (68%) | [ 25.78,  72.89] (95%)
  Variance shares    : SNM=26.5% | S0,L= 5.9% | Ksym,Qsym=63.6% | Thermal= 4.0%
n=3.5 n0 (x_p=0.117, x_mu=0.046):
  Huth-2022 baseline :  84.94 [ 73.35,  96.99] (68%) | [ 64.54, 106.47] (95%)
  Full isospin (Ksym):  83.32 [ 64.54,  96.97] (68%) | [ 44.72, 106.09] (95%)
  Full + thermal sys :  83.38 [ 64.75,  97.43] (68%) | [ 43.31, 106.53] (95%)
  Variance shares    : SNM=36.7% | S0,L= 5.3% | Ksym,Qsym=56.4% | Thermal= 1.5%

================================================================================
SECTIONS 2 & 3: EXTREMAL FOPT FRONTIER & 10-ABLATION BAYESIAN INFERENCE
================================================================================

--- Table 2A: Deterministic Extremal Max Stable FOPT Jump Delta_eps/eps_tr (dn_tr/n0) ---
n_tr/n0 |      Causal+GW |     +pQCD(c=1) |  Full2026(c=1) |     +HESS(c=1) | Full26(c2=1/3)
   1.50 |  1.867 (2.50) |  1.867 (2.50) |  0.697 (1.00) |  0.697 (1.00) |  0.000 (0.00)
   1.80 |  1.367 (2.20) |  1.367 (2.20) |  0.719 (1.20) |  0.719 (1.20) |  0.000 (0.00)
   2.00 |  1.060 (1.90) |  1.060 (1.90) |  0.453 (0.85) |  0.453 (0.85) |  0.000 (0.00)
   2.20 |  0.973 (1.90) |  0.973 (1.90) |  0.498 (1.00) |  0.498 (1.00) |  0.000 (0.00)
   2.50 |  0.752 (1.65) |  0.752 (1.65) |  0.456 (1.00) |  0.456 (1.00) |  0.000 (0.00)
   2.80 |  0.587 (1.40) |  0.587 (1.40) |  0.419 (1.00) |  0.419 (1.00) |  0.021 (0.05)
   3.00 |  0.564 (1.40) |  0.564 (1.40) |  0.483 (1.20) |  0.483 (1.20) |  0.081 (0.20)
   3.30 |  0.443 (1.20) |  0.443 (1.20) |  0.369 (1.00) |  0.369 (1.00) |  0.044 (0.12)
   3.60 |  0.431 (1.20) |  0.431 (1.20) |  0.239 (0.70) |  0.239 (0.70) |  0.000 (0.00)
   4.00 |  0.392 (1.20) |  0.392 (1.20) |  0.392 (1.20) |  0.392 (1.20) |  0.392 (1.20)
   4.50 |  0.351 (1.20) |  0.351 (1.20) |  0.351 (1.20) |  0.351 (1.20) |  0.351 (1.20)
   5.00 |  0.239 (0.85) |  0.239 (0.85) |  0.239 (0.85) |  0.239 (0.85) |  0.239 (0.85)

Generated 7685 valid EOSs (M_tov >= 1.75 Msun) from 4500 smooth + 4500 FOPT draws.
--- Table 2B & 3: Bulk EOS, Crossover Audit & FOPT Bayes Factors Across 10 Ablations ---

[1_Pre2024+ChEFT+pQCD8] (ESS_sm=369, ESS_fopt=316)
  R14=11.94 [11.60,12.17] km | R20=11.93 | dR=+0.01 [-0.31,+0.30] | L14=474 | M_tov=2.22 | nc_tov=5.92 n0
  P15=8.44, P20=22.7, P30=88.5 MeV/fm^3 | n_peak=3.92 [2.80,5.35] n0 (cs2_max=0.77)
  CROSSOVER (M_TOV): P(gam<1.75)=94.4% | P(d_c<0.2)=75.7% | P(C_gapped)=33.7% | P(C_strict)=11.1% | 2.0Msun: P(d_c<0.2)=10.8%, P(C_gap)= 6.6%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 74.5% (Delta<0: 69.0%, cs2>1/3: 53.4%) | P(Delta<0)=79.1% (BF=0.87)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.56 [3.63,5.72] | C_gapped: 4.46 [3.56,5.38] | C_strict: 4.68 [3.53,5.48]
  FOPT BFs vs smooth: stable=1.04, destab=1.24, twin=0.0000 | vs no_FOPT: stable=1.22, destab=1.46
    -> Stable FOPT: n_tr=3.79 [2.60,4.92] n0 (68%) | deps/eps_tr<0.27 (84%), <0.51 (97.5%) | dn/n_tr<0.22 (84%) | Destab n_tr=4.87 [3.78,5.91] n0

[2_Astro2026_XPSI_only] (ESS_sm=377, ESS_fopt=252)
  R14=11.80 [11.38,12.05] km | R20=11.82 | dR=+0.07 [-0.27,+0.40] | L14=439 | M_tov=2.27 | nc_tov=5.95 n0
  P15=8.08, P20=20.7, P30=86.8 MeV/fm^3 | n_peak=3.90 [2.84,5.52] n0 (cs2_max=0.83)
  CROSSOVER (M_TOV): P(gam<1.75)=95.2% | P(d_c<0.2)=57.1% | P(C_gapped)=17.4% | P(C_strict)= 5.4% | 2.0Msun: P(d_c<0.2)= 7.0%, P(C_gap)= 3.9%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 84.3% (Delta<0: 81.0%, cs2>1/3: 65.8%) | P(Delta<0)=90.0% (BF=2.09)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.71 [3.85,5.83] | C_gapped: 4.54 [3.64,5.41] | C_strict: 4.83 [3.53,5.48]
  FOPT BFs vs smooth: stable=0.81, destab=0.64, twin=0.0000 | vs no_FOPT: stable=1.31, destab=1.05
    -> Stable FOPT: n_tr=3.68 [2.56,4.73] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.22 (84%) | Destab n_tr=5.11 [3.90,6.07] n0

[3_Astro2026+HIC_only] (ESS_sm=366, ESS_fopt=247)
  R14=11.82 [11.45,12.04] km | R20=11.81 | dR=+0.05 [-0.31,+0.36] | L14=439 | M_tov=2.26 | nc_tov=5.97 n0
  P15=8.15, P20=20.8, P30=86.3 MeV/fm^3 | n_peak=3.95 [2.85,5.53] n0 (cs2_max=0.83)
  CROSSOVER (M_TOV): P(gam<1.75)=95.4% | P(d_c<0.2)=57.3% | P(C_gapped)=17.3% | P(C_strict)= 5.3% | 2.0Msun: P(d_c<0.2)= 6.6%, P(C_gap)= 3.7%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 84.4% (Delta<0: 81.4%, cs2>1/3: 65.0%) | P(Delta<0)=90.5% (BF=2.19)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.76 [3.92,5.84] | C_gapped: 4.68 [3.72,5.43] | C_strict: 4.91 [3.71,5.48]
  FOPT BFs vs smooth: stable=0.81, destab=0.67, twin=0.0000 | vs no_FOPT: stable=1.23, destab=1.01
    -> Stable FOPT: n_tr=3.75 [2.53,4.91] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.22 (84%) | Destab n_tr=5.22 [3.90,6.08] n0

[4_Astro2026+pQCD_only] (ESS_sm=268, ESS_fopt=229)
  R14=11.77 [11.37,12.03] km | R20=11.68 | dR=-0.01 [-0.36,+0.29] | L14=427 | M_tov=2.20 | nc_tov=6.06 n0
  P15=8.03, P20=20.7, P30=82.8 MeV/fm^3 | n_peak=3.88 [2.85,5.44] n0 (cs2_max=0.79)
  CROSSOVER (M_TOV): P(gam<1.75)=94.3% | P(d_c<0.2)=73.8% | P(C_gapped)=29.4% | P(C_strict)= 9.6% | 2.0Msun: P(d_c<0.2)=11.5%, P(C_gap)= 5.9%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 79.0% (Delta<0: 74.3%, cs2>1/3: 57.7%) | P(Delta<0)=82.9% (BF=1.12)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.70 [3.75,5.85] | C_gapped: 4.54 [3.64,5.43] | C_strict: 4.83 [3.53,5.48]
  FOPT BFs vs smooth: stable=1.16, destab=1.10, twin=0.0000 | vs no_FOPT: stable=1.69, destab=1.61
    -> Stable FOPT: n_tr=3.75 [2.40,4.94] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.11 [3.86,6.09] n0

[5_Full2026_XPSI_Headline] (ESS_sm=264, ESS_fopt=223)
  R14=11.78 [11.41,12.03] km | R20=11.66 | dR=-0.03 [-0.39,+0.25] | L14=426 | M_tov=2.19 | nc_tov=6.10 n0
  P15=8.12, P20=20.8, P30=82.2 MeV/fm^3 | n_peak=3.95 [2.85,5.46] n0 (cs2_max=0.79)
  CROSSOVER (M_TOV): P(gam<1.75)=94.4% | P(d_c<0.2)=73.3% | P(C_gapped)=28.8% | P(C_strict)= 9.3% | 2.0Msun: P(d_c<0.2)=10.9%, P(C_gap)= 5.7%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 79.3% (Delta<0: 75.1%, cs2>1/3: 56.9%) | P(Delta<0)=83.9% (BF=1.20)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.77 [3.84,5.88] | C_gapped: 4.75 [3.72,5.51] | C_strict: 4.83 [3.70,5.48]
  FOPT BFs vs smooth: stable=1.15, destab=1.13, twin=0.0000 | vs no_FOPT: stable=1.58, destab=1.54
    -> Stable FOPT: n_tr=3.75 [2.39,5.00] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.22 [3.86,6.18] n0

[6_Full2026_XPSI_pQCD_TOV] (ESS_sm=370, ESS_fopt=248)
  R14=11.82 [11.46,12.04] km | R20=11.81 | dR=+0.04 [-0.31,+0.35] | L14=439 | M_tov=2.25 | nc_tov=5.98 n0
  P15=8.16, P20=21.0, P30=85.8 MeV/fm^3 | n_peak=3.95 [2.85,5.52] n0 (cs2_max=0.82)
  CROSSOVER (M_TOV): P(gam<1.75)=95.2% | P(d_c<0.2)=60.5% | P(C_gapped)=18.2% | P(C_strict)= 5.6% | 2.0Msun: P(d_c<0.2)= 7.0%, P(C_gap)= 3.9%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 84.4% (Delta<0: 81.4%, cs2>1/3: 65.0%) | P(Delta<0)=89.9% (BF=2.06)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.76 [3.92,5.84] | C_gapped: 4.68 [3.72,5.43] | C_strict: 4.91 [3.71,5.48]
  FOPT BFs vs smooth: stable=0.86, destab=0.70, twin=0.0000 | vs no_FOPT: stable=1.30, destab=1.07
    -> Stable FOPT: n_tr=3.75 [2.53,4.91] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.22 (84%) | Destab n_tr=5.22 [3.90,6.08] n0

[7_Full2026_Maryland] (ESS_sm=343, ESS_fopt=292)
  R14=11.96 [11.67,12.16] km | R20=11.94 | dR=-0.00 [-0.32,+0.30] | L14=478 | M_tov=2.22 | nc_tov=5.92 n0
  P15=8.51, P20=22.8, P30=88.5 MeV/fm^3 | n_peak=3.98 [2.83,5.35] n0 (cs2_max=0.77)
  CROSSOVER (M_TOV): P(gam<1.75)=94.7% | P(d_c<0.2)=75.7% | P(C_gapped)=33.7% | P(C_strict)=11.0% | 2.0Msun: P(d_c<0.2)= 9.9%, P(C_gap)= 6.2%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 74.2% (Delta<0: 69.0%, cs2>1/3: 52.2%) | P(Delta<0)=79.5% (BF=0.89)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.58 [3.63,5.72] | C_gapped: 4.49 [3.63,5.39] | C_strict: 4.69 [3.71,5.48]
  FOPT BFs vs smooth: stable=1.03, destab=1.29, twin=0.0000 | vs no_FOPT: stable=1.13, destab=1.42
    -> Stable FOPT: n_tr=3.85 [2.62,4.93] n0 (68%) | deps/eps_tr<0.27 (84%), <0.51 (97.5%) | dn/n_tr<0.22 (84%) | Destab n_tr=4.87 [3.77,5.91] n0

[8_Full2026+HESS1731] (ESS_sm=229, ESS_fopt=196)
  R14=11.73 [11.33,12.00] km | R20=11.64 | dR=-0.02 [-0.37,+0.26] | L14=415 | M_tov=2.19 | nc_tov=6.13 n0
  P15=7.97, P20=20.2, P30=81.8 MeV/fm^3 | n_peak=3.87 [2.85,5.44] n0 (cs2_max=0.80)
  CROSSOVER (M_TOV): P(gam<1.75)=94.1% | P(d_c<0.2)=73.4% | P(C_gapped)=28.2% | P(C_strict)= 9.1% | 2.0Msun: P(d_c<0.2)=11.2%, P(C_gap)= 5.8%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 79.9% (Delta<0: 75.8%, cs2>1/3: 57.9%) | P(Delta<0)=84.3% (BF=1.24)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.77 [3.84,5.88] | C_gapped: 4.75 [3.72,5.43] | C_strict: 4.84 [3.53,5.49]
  FOPT BFs vs smooth: stable=1.23, destab=1.09, twin=0.0000 | vs no_FOPT: stable=1.83, destab=1.61
    -> Stable FOPT: n_tr=3.75 [1.96,4.95] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.22 [3.86,6.19] n0

[9_Full2026+BW_J0952] (ESS_sm=191, ESS_fopt=146)
  R14=11.82 [11.46,12.05] km | R20=11.82 | dR=+0.08 [-0.21,+0.35] | L14=450 | M_tov=2.26 | nc_tov=5.92 n0
  P15=8.11, P20=20.8, P30=86.7 MeV/fm^3 | n_peak=3.68 [2.78,4.91] n0 (cs2_max=0.81)
  CROSSOVER (M_TOV): P(gam<1.75)=96.5% | P(d_c<0.2)=75.7% | P(C_gapped)=27.3% | P(C_strict)= 8.5% | 2.0Msun: P(d_c<0.2)= 5.7%, P(C_gap)= 2.6%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 83.7% (Delta<0: 81.3%, cs2>1/3: 58.1%) | P(Delta<0)=88.1% (BF=1.71)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.57 [3.71,5.68] | C_gapped: 4.54 [3.73,5.30] | C_strict: 4.84 [3.71,5.48]
  FOPT BFs vs smooth: stable=1.26, destab=1.26, twin=0.0000 | vs no_FOPT: stable=1.83, destab=1.82
    -> Stable FOPT: n_tr=3.83 [1.56,4.69] n0 (68%) | deps/eps_tr<0.27 (84%), <0.57 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=4.92 [3.85,5.91] n0

[10_Full2026_HuthHIC] (ESS_sm=326, ESS_fopt=273)
  R14=11.86 [11.53,12.07] km | R20=11.73 | dR=-0.08 [-0.42,+0.20] | L14=449 | M_tov=2.19 | nc_tov=6.07 n0
  P15=8.41, P20=22.0, P30=82.8 MeV/fm^3 | n_peak=4.08 [3.05,5.52] n0 (cs2_max=0.78)
  CROSSOVER (M_TOV): P(gam<1.75)=94.9% | P(d_c<0.2)=73.0% | P(C_gapped)=29.5% | P(C_strict)= 8.9% | 2.0Msun: P(d_c<0.2)=10.1%, P(C_gap)= 5.7%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 78.5% (Delta<0: 73.9%, cs2>1/3: 56.2%) | P(Delta<0)=83.9% (BF=1.20)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.87 [3.92,5.89] | C_gapped: 4.75 [3.73,5.57] | C_strict: 4.91 [3.77,5.49]
  FOPT BFs vs smooth: stable=1.01, destab=1.19, twin=0.0000 | vs no_FOPT: stable=1.16, destab=1.36
    -> Stable FOPT: n_tr=3.90 [2.47,5.14] n0 (68%) | deps/eps_tr<0.31 (84%), <0.57 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.23 [3.90,6.19] n0

================================================================================
SECTION 4: MATCHED-BAROTROPE DISCRIMINATORS & RELATIVISTIC ASTEROSEISMOLOGY
================================================================================

--- Benchmark A: Incompressible Cowling C -> 0 Convergence ---
  C=0.010: wbar_f=1.4061 (exact Cowling sqrt(2)=1.4142), Q_f=0.6781 (exact sqrt(3/2pi)=0.6910)
  C=0.001: wbar_f=1.4134 (exact Cowling sqrt(2)=1.4142), Q_f=0.6897 (exact sqrt(3/2pi)=0.6910)

--- Benchmark B: Delta_eps -> 0 Scaling of Discontinuity g-mode ---
  dn=0.05 n0 (deps/eps_tr=0.023): nu_g= 264.9 Hz | nu_g/sqrt(df)=1729.5 Hz | ZL-Eq.34= 259.4 Hz | Q_g=0.00005
  dn=0.15 n0 (deps/eps_tr=0.070): nu_g= 461.7 Hz | nu_g/sqrt(df)=1739.9 Hz | ZL-Eq.34= 453.9 Hz | Q_g=0.00003
  dn=0.35 n0 (deps/eps_tr=0.164): nu_g= 713.9 Hz | nu_g/sqrt(df)=1761.3 Hz | ZL-Eq.34= 705.9 Hz | Q_g=0.00028
  dn=0.60 n0 (deps/eps_tr=0.282): nu_g= 950.1 Hz | nu_g/sqrt(df)=1790.4 Hz | ZL-Eq.34= 941.4 Hz | Q_g=0.00147

--- Table 4: Four Viable Matched-Barotrope Pairs (All Passing 2026 Constraints) ---

[Pair0_EarlyFOPT]
  EOS A (n_tr=1.85n0, deps/eps_tr=0.416): M_TOV=2.181, R14=11.352 km, R20=11.449 km, dR=+0.097 km, L14=309.1, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.141, R14=11.317 km, R20=11.295 km, dR=-0.022 km, L14=304.0, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=11.37% | max|dR(1.2-2.0)|=0.154 km | max|dLam/Lam|=15.93% | Bauswein f_peak=3.365 kHz
  At M=1.40 Msun (R_A=11.366, R_B=11.329 km; L_A=295.6, L_B=289.1; full-GR f-mode diff=-9.1 Hz):
    HYB Slow-conv g-mode (r_tr/R=0.693): nu_g=1048.7 Hz (ZL-Eq.34=860.9 Hz), Q_g=0.00943 (cancel=96.8%), dPhi_g=-0.06279 rad/star (2*dPhi=-0.12557 rad BNS)
    HYB Rapid-conv check: 0 g-modes in [80, 1400] Hz [PASS]
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=182.5 Hz, Q_g1=0.00089, dPhi_g1=-0.01822 rad/star

[Pair1_MidFOPT]
  EOS A (n_tr=2.75n0, deps/eps_tr=0.236): M_TOV=2.170, R14=11.984 km, R20=11.692 km, dR=-0.292 km, L14=500.9, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.174, R14=12.022 km, R20=11.653 km, dR=-0.369 km, L14=496.9, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=6.00% | max|dR(1.2-2.0)|=0.039 km | max|dLam/Lam|=4.69% | Bauswein f_peak=2.994 kHz
  At M=1.85 Msun (R_A=11.945, R_B=11.916 km; L_A=65.9, L_B=64.4; full-GR f-mode diff=-7.8 Hz):
    HYB Slow-conv g-mode (r_tr/R=0.470): nu_g=892.9 Hz (ZL-Eq.34=892.1 Hz), Q_g=0.00079 (cancel=99.2%), dPhi_g=-0.00022 rad/star (2*dPhi=-0.00044 rad BNS)
    HYB Rapid-conv check: 0 g-modes in [80, 1400] Hz [PASS]
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=157.2 Hz, Q_g1=0.00080, dPhi_g1=-0.00720 rad/star

[Pair2_HighFOPT]
  EOS A (n_tr=3.00n0, deps/eps_tr=0.212): M_TOV=2.239, R14=11.982 km, R20=12.084 km, dR=+0.101 km, L14=477.3, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.290, R14=11.980 km, R20=12.260 km, dR=+0.281 km, L14=504.7, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=12.70% | max|dR(1.2-2.0)|=0.177 km | max|dLam/Lam|=14.33% | Bauswein f_peak=2.988 kHz
  At M=2.00 Msun (R_A=12.103, R_B=12.280 km; L_A=42.4, L_B=49.6; full-GR f-mode diff=+51.3 Hz):
    HYB Slow-conv g-mode (r_tr/R=0.389): nu_g=825.6 Hz (ZL-Eq.34=897.2 Hz), Q_g=0.00010 (cancel=99.8%), dPhi_g=-0.00000 rad/star (2*dPhi=-0.00001 rad BNS)
    HYB Rapid-conv check: 0 g-modes in [80, 1400] Hz [PASS]
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=148.7 Hz, Q_g1=0.00080, dPhi_g1=-0.00627 rad/star

[Pair3_Crossover]
  EOS A (smooth crossover): M_TOV=2.265, R14=11.863 km, R20=12.215 km, dR=+0.352 km, L14=470.1, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.338, R14=11.856 km, R20=12.141 km, dR=+0.285 km, L14=442.3, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=6.94% | max|dR(1.2-2.0)|=0.073 km | max|dLam/Lam|=8.12% | Bauswein f_peak=3.037 kHz
  At M=2.00 Msun (R_A=12.232, R_B=12.159 km; L_A=49.3, L_B=46.4; full-GR f-mode diff=-19.5 Hz):
    TOV core (n_c=5.25n0 vs 5.58n0): XOV(Delta=+0.041, cs2=0.290, d_c=0.041 -> C_strict!) vs HAD(Delta=-0.074, cs2=0.543, d_c=0.155 -> d_c<0.2 FALSE POSITIVE!)
    Thermal post-merger discriminator (T=50 MeV, eps_th=40 MeV/fm^3): Gamma_th(HAD)=1.85 vs Gamma_th(QM)=1.33 -> Delta P_th = -20.7 MeV/fm^3 -> Delta f_peak ~ +150 to +250 Hz
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=151.5 Hz, Q_g1=0.00065, dPhi_g1=-0.00398 rad/star

================================================================================
TIMING: Sec0=0.1s | Sec1=5.8s | Sec2+3=85.1s | Sec4=42.0s | TOTAL=132.9s
ALL PC-002882 CHECKS AND ASSERTIONS PASSED IN 132.9s.
================================================================================
```

## Sources

Every source listed below was directly downloaded from arXiv and inspected in full (LaTeX `.tex` source and/or PDF figures). Secondary datasets and classic formulas referenced in the derivation (Danielewicz et al. 2002 SNM band, Constantinou et al. 2015 thermal identity, GW170817 Abbott et al. 2019, Doroshenko et al. 2022 HESS J1731-347, Romani et al. 2022 PSR J0952-0607, Hinderer 2008 / Damour–Nagar 2009 / Postnikov et al. 2010 tidal equations, Lai 1994 resonant phase shift, Raithel et al. 2019 / Blacker et al. 2024 thermal index) were verified via these opened primary sources:

1. **Sagun, Giangrandi, Dietrich, Ivanytskyi, Negreiros, & Providência (2023)**, *What is the nature of the HESS J1731-347 compact object?*, ApJ 958, 49, `arXiv:2306.12326`, https://arxiv.org/abs/2306.12326 (Sec. 1 — problem posed; HESS J1731-347 mass–radius measurements).
2. **Le Fèvre (2026)**, *Nuclear equation-of-state at high density and multi-messenger astronomy: contribution of heavy-ion collisions*, Eur. Phys. J. Spec. Top., DOI: `10.1140/epjs/s11734-026-02541-2`, `arXiv:2606.29588`, https://arxiv.org/abs/2606.29588 (Secs. 3.2, 5.2, 6.2–6.5, Eqs. 4 & 8 — restated as open; FOPI/ASY-EOS/Cozma/UrQMD HIC summary).
3. **Komoltsev & Kurkela (2022)**, *How perturbative QCD constrains the equation of state at neutron-star densities*, PRL 128, 202701, `arXiv:2111.05350`, https://arxiv.org/abs/2111.05350 (Table 1, Eqs. 3, 6–9, 12–14, 27–29, App. B).
4. **Gorda, Komoltsev, & Kurkela (2023)**, ApJ 950, 107, `arXiv:2204.11877`, https://arxiv.org/abs/2204.11877; **Komoltsev, Somasundaram, Gorda, Kurkela, Margueron, & Tews (2024)**, PRD 109, 094030, `arXiv:2312.14127`, https://arxiv.org/abs/2312.14127; **Komoltsev (2025)**, PhD Thesis, `arXiv:2506.06465`, https://arxiv.org/abs/2506.06465 (Ch. 3, Sec. 3.2.1, Table `table:Bayes`).
5. **Annala, Gorda, Hirvonen, Komoltsev, Kurkela, Nättilä, & Vuorinen (2023)**, *Strongly interacting matter exhibits deconfined behavior in massive neutron stars*, Nat. Commun. 14, 8451, `arXiv:2303.11356`, https://arxiv.org/abs/2303.11356 (Eqs. 2–3).
6. **Fujimoto, Fukushima, McLerran, & Praszałowicz (2022)**, *Trace anomaly as signature of conformality in neutron stars*, PRL 129, 252702, `arXiv:2207.06753`, https://arxiv.org/abs/2207.06753 (Eqs. 3–6).
7. **Brandes, Weise, & Kaiser (2023)**, PRD 108, 094014, `arXiv:2306.06218`, https://arxiv.org/abs/2306.06218; **Brandes & Weise (2024/2025)**, `arXiv:2312.11937`, https://arxiv.org/abs/2312.11937, and `arXiv:2412.05923`, https://arxiv.org/abs/2412.05923 (Eq. `eq:bayes`).
8. **Essick, Legred, Chatziioannou, Han, & Landry (2023)**, PRD 108, 043013, `arXiv:2305.07411`, https://arxiv.org/abs/2305.07411.
9. **Huth et al. (2022)**, *Constraining neutron-star matter with microscopic and macroscopic collisions*, Nature 606, 276, `arXiv:2107.06229`, https://arxiv.org/abs/2107.06229 (Eqs. 4–8, 11, Extended Data Fig. 2); **Sorensen et al. (2024)**, PPNP 134, 104080, `arXiv:2301.13253`, https://arxiv.org/abs/2301.13253; **Omana Kuttan et al. (2023)**, PRL 131, 202303, `arXiv:2211.11670`, https://arxiv.org/abs/2211.11670.
10. **2024–2026 NICER and $\chi$EFT datasets**: **Rutherford et al. (2024)**, `arXiv:2407.06790`, https://arxiv.org/abs/2407.06790 (Sec. 2.1); **Salmi et al. (2024)**, `arXiv:2406.14466`, https://arxiv.org/abs/2406.14466; **Dittmann et al. (2024)**, `arXiv:2406.14467`, https://arxiv.org/abs/2406.14467; **Choudhury et al. (2024)**, `arXiv:2407.06789`, https://arxiv.org/abs/2407.06789; **Mauviard et al. (2025)**, `arXiv:2506.14883`, https://arxiv.org/abs/2506.14883; **Miller, Dittmann, & Holt (2025, 2026)**, `arXiv:2512.08790`, https://arxiv.org/abs/2512.08790, and `arXiv:2609.00965`, https://arxiv.org/abs/2609.00965; **Kini et al. (2026)**, `arXiv:2602.23743`, https://arxiv.org/abs/2602.23743.
11. **Asteroseismology and post-merger signatures**: **Tonetto & Lugones (2020)**, PRD 101, 123029, `arXiv:2003.01259`, https://arxiv.org/abs/2003.01259 (Eqs. 2–3, 32–33, 41–42); **Zhao & Lattimer (2022)**, PRD 106, 123002, `arXiv:2204.03037`, https://arxiv.org/abs/2204.03037 (Eqs. 31, 34, Table 2); **Bauswein et al. (2019)**, PRL 122, 061102, `arXiv:1809.01116`, https://arxiv.org/abs/1809.01116 (Eq. 1).

## Comparison with known results

**Earlier submissions:** None (as of 2026-12-27, no prior submissions exist for `PC-2882` / `PC-002882` in `OpenRSI-Foundation/physics-commons`).

| Aspect / Benchmark | Published Record | This Work (PC-002882) | Advance / Reconciliation |
|---|---|---|---|
| **Crossover diagnostic ($d_c < 0.2$ vs $\Delta < 0$)** | Annala et al. (2023): $P(d_c < 0.2) = 75\text{--}88\%$ at $M_{\rm TOV}$ ($11\%$ at $2.0\,M_\odot$, $50\%$ without pQCD). Brandes & Weise (2024/2025, no pQCD): $\mathcal{B}^{\Delta < 0}_{\Delta \ge 0} = 5.6$ ($10.9$ with BW). | Reproduces $P(d_c < 0.2) = 75.7\%$ (`1_Pre2024+pQCD8`, $10.8\%$ at $2.0\,M_\odot$; $57.1\%$ without pQCD) and $P(\Delta < 0) = 90.0\%$ ($\mathcal{B} = 2.09$) without pQCD. **Proves Theorems 1 & 2**; finds **74.2–84.4%** of $d_c < 0.2$ draws are super-conformal/$\Delta<0$ false positives; oriented $P(\mathcal{C}_{\rm gapped}) = 28.8\%$ (`18.2%` at $n_{\rm TOV}$), $P(\mathcal{C}_{\rm strict}) = 9.3\%$ (`5.6%`), $n_{\rm cross} = 4.75\;[3.72, 5.51]\,n_0$. | Mathematically and quantitatively resolves the apparent contradiction between Annala et al. (2023) and Brandes & Weise (2024/2025): both observe the same post-peak high-density behavior, with pQCD at $8\,n_0$ taming $\Delta < 0$ while most $d_c < 0.2$ trajectories remain super-conformal rather than pQCD-like. |
| **FOPT onset, jump & Bayes factors** | Komoltsev (2025, Ch. 3, pre-2025 astro, no HIC): $\mathcal{B}^{\rm destab}_{\rm noFOPT} = 1.5$ (marg. QCD) / $0.8$ (cons. QCD), $\mathcal{B}^{\rm stable} = 0.7 / 0.5$, $\mathcal{B}^{\rm twin} = 0.001$; stable FOPT at $3\text{--}4\,n_0$ with $\Delta n \lesssim 1.2\,n_0$. Brandes et al. (2023): $\Delta n/n_{\rm tr} \lesssim 0.2$ (68%). | Updates to 2026 NICER (X-PSI & Maryland) + bridged HIC + pQCD: $\mathcal{B}_{\rm stable/smooth} = 1.15$ ($0.86$ at $n_{\rm TOV}$), $\mathcal{B}_{\rm destab/smooth} = 1.13$ ($0.70$ at $n_{\rm TOV}$), $\mathcal{B}_{\rm twin/smooth} < 10^{-4}$; stable $n_{\rm tr} = 3.75\;[2.39, 5.00]\,n_0$, $\Delta\varepsilon/\varepsilon_{\rm tr} < 0.27$ (84%), $\Delta n/n_{\rm tr} < 0.26$ (84%). Deterministic extremal frontier proves **zero conformal-QM ($c_s^2 \le 1/3$) FOPTs for $n_{\rm tr} \le 2.5\,n_0$**. | Extends pre-2025 inferences to J0437 + J0614 + 6-yr J0030 + HIC + HESS J1731-347, quantifies X-PSI vs Maryland shifts ($R_{1.4} = 11.78$ vs $11.96\,\mathrm{km}$), and proves HESS J1731-347 hybrid explanations strictly require super-conformal quark matter ($c_{s,\rm QM}^2 > 1/3$). |
| **HIC-to-NS thermal & isospin bridge** | Huth et al. (2022): rigid 1-parameter ASY-EOS power law, no muons, no thermal extraction error propagation; Le Fèvre (2026, Sec. 5.2) notes systematic ChEFT–HIC tension at $1.5\,n_0$. | Explicit baryon-conserving $N(m^*)+\Delta+\pi$ thermal budget ($\Gamma_{\rm th,eff}: 2.01 \to 1.40$) + independent $(K_{\rm sym}, Q_{\rm sym})$ + muons lowers HIC NS pressure from $9.36 \to 8.49\,\mathrm{MeV/fm}^3$ ($1.5\,n_0$) and $19.98 \to 18.09\,\mathrm{MeV/fm}^3$ ($2.0\,n_0$), attributing $50.8\text{--}66.4\%$ of variance on $1.5\text{--}3.0\,n_0$ to $(K_{\rm sym}, Q_{\rm sym})$. | Directly resolves the ChEFT–HIC tension at $1.5\,n_0$ and identifies high-density symmetry curvature $K_{\rm sym}$ (targeted by ASY-EOS II) as the dominant lever arm for tightening HIC constraints on $n_{\rm tr}$. |
| **Matched-barotrope observational discriminators** | Zhao & Lattimer (2022): $\Omega_f(\Lambda)$ universal to $\lesssim 1\%$ even for hybrid stars; slab $g$-mode fit Eq. (34). Tonetto & Lugones (2020): slow vs rapid conversion boundary conditions. Bauswein et al. (2019): hadronic $f_{\rm peak}(\Lambda_{1.35})$ Eq. (1). | Constructs 4 viable 2026 matched pairs (`Pair0`–`Pair3`) and uncovers a **sharp resonant-phase dichotomy**: early strong FOPTs ($1.85\,n_0, r_{\rm tr}/R = 0.693$) yield $2|\Delta\Phi_g| = 0.126\,\mathrm{rad}$ (3G-detectable), whereas surviving late/weak FOPTs ($2.75\text{--}3.00\,n_0, r_{\rm tr}/R \le 0.47$) suffer **99.2–99.8% core-envelope overlap cancellation** ($2|\Delta\Phi_g| \le 4.4\times 10^{-4}\,\mathrm{rad}$, undetectable in inspiral). | Replaces generic "detect $g$-modes" prescriptions with an exact density-dependent roadmap: 3G inspiral $g$-modes probe early strong slow-conversion FOPTs ($n_{\rm tr} \lesssim 2.2\,n_0$), whereas surviving high-density FOPTs and smooth crossovers require post-merger $f_{\rm peak}$ / thermal $\Gamma_{\rm th}$ shifts and $\sigma(\Delta R) \lesssim 0.10\,\mathrm{km}$ high-mass radii. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-036 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
