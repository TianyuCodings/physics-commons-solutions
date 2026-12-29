# Solution to PC-002882: Critical Baryon Density and Observational Signatures of Quark Deconfinement in Compact Stars

## Result

We establish a unified analytical and numerical framework addressing all four components of PC-002882—first-order deconfinement bounds, smooth-crossover diagnostics and density ranges, heavy-ion collision (HIC) thermal/isospin bridging, and matched-barotrope observational discriminators—combining N$^3$LO chiral effective field theory ($\chi$EFT), explicitly thermal- and isospin-corrected HIC flow/symmetry-energy data, exact Komoltsev–Kurkela perturbative QCD (pQCD) integral bounds, GW170817, and the complete 2024–2026 NICER dataset (PSR J0740+6620, 6-year PSR J0030+0451, PSR J0437-4715, and PSR J0614-3329, comparing X-PSI and Maryland analyses, plus sensitivity to HESS J1731-347 and PSR J0952-0607). All numbers below are reproduced deterministically by `verify.py` (exit code `0`, runtime `243.3 s`).

1. **Whether deconfined quark matter appears inside stable neutron stars ($n_0 \simeq 0.16\,\mathrm{fm}^{-3}$):**
   - Current 2026 multimessenger + nuclear + pQCD data remain **compatible with both** all-hadronic/smooth-crossover matter and a weak-to-moderate first-order phase transition (FOPT), while **strongly suppressing disconnected twin-star branches** ($\mathcal{B}_{\rm twin/smooth} = 0.0004$ in the headline scenario, ranging across $0.0002\text{--}0.0044$ over all 10 data ablations).
   - For an explicit Maxwell FOPT, converged 5-seed Bayesian evidence (65,000 draws: 20,000 smooth + 45,000 FOPT via smooth bounded importance sampling) relative to the independent smooth EOS ensemble is neutral when pQCD is imposed at $8\,n_0$ ($\mathcal{B}_{\rm stable/smooth} = 1.08$, $\mathcal{B}_{\rm destab/smooth} = 1.33$ in `5_Full2026_XPSI_Headline`; $1.11$ and $1.49$ under Maryland NICER) and mildly disfavors FOPTs without pQCD or with conservative pQCD at $n_{\rm TOV}$ ($\mathcal{B}_{\rm stable/smooth} = 0.77\text{--}0.80$, $\mathcal{B}_{\rm destab/smooth} = 0.74\text{--}0.80$).
   - For a smooth crossover, we prove analytically (**Theorems 1 & 2**) and verify across 20,000 smooth EOSs that **75.5%–83.9%** of EOSs satisfying the unoriented conformality criterion $d_c \equiv \sqrt{\Delta^2 + (\Delta')^2} < 0.2$ at $M_{\rm TOV}$ (Annala et al. 2023) are **super-conformal / negative-trace-anomaly false positives** ($\Delta < 0$ or $c_s^2 > 1/3$). Under an oriented, gapped-quark-matter crossover criterion $\mathcal{C}_{\rm gapped}$ ($d_c < 0.2$, $\Delta \ge -0.05$, $c_s^2 \le 0.40$, $P/p_{\rm free} \ge 0.35$, past the $c_s^2$ peak), the posterior probability inside the maximally massive star ($M_{\rm TOV} = 2.21\,M_\odot$, $n_{c,\rm TOV} = 6.07\,n_0$) drops from **$72.6\%$** ($d_c < 0.2$; 5-seed scatter $72.5 \pm 2.3\%$, pooled SE $1.0\%$) to **$31.5\%$** ($31.4 \pm 4.4\%$, pooled SE $2.0\%$; $18.7\%$ with conservative pQCD at $n_{\rm TOV}$, $17.7\text{--}17.8\%$ without pQCD), and to **$7.6\%$** ($7.5 \pm 1.9\%$; $4.3\%$ at $n_{\rm TOV}$) under strict pQCD-like sub-conformal restoration $\mathcal{C}_{\rm strict}$ ($\Delta \ge 0$, $c_s^2 \le 1/3$, $d_c < 0.2$, $dc_s^2/d(n/n_0) \le 0.02$). Inside a $2.0\,M_\odot$ star, $P(\mathcal{C}_{\rm gapped}) = 5.0\%$ (`3.2%` at $n_{\rm TOV}$).

2. **Constraints on first-order transition onset density $n_{\rm tr}/n_0$ and latent jump $\Delta\varepsilon/\varepsilon_{\rm tr}$:**
   - **Converged continuous differential-evolution (DE) extremal frontier & Theorem 3 (conformal bag-constant pinch):** Replacing the previous finite 9-template scan with converged continuous DE optimization over $\chi$EFT + 3-knot free-location causal hadronic splines + FOPT parameters (2-seed independent repeatability $\mathrm{RMS} = 0.019$, $\max = 0.035$, strictly monotonic across nested constraint tiers, with key optima verified by exact single-star RK4 integration; framed explicitly as a converged lower bound on the supremum over all causal barotropic EOSs; Table 2A in `verify.py`):
     - For causal quark matter ($c_{s,\rm QM}^2 \le 1$) under `Full2026` ($M_{\rm TOV} \ge 2.01\,M_\odot$, $70 \le \Lambda_{1.4} \le 580$, exact pQCD, bridged HIC 95% CI at $1.5\text{--}2.0\,n_0$, and 2026 NICER bounds $10.7 \le R_{1.4} \le 12.8\,\mathrm{km}$, $R_{2.0} \ge 10.8\,\mathrm{km}$), maximum stable jump is $\Delta\varepsilon_{\max}/\varepsilon_{\rm tr} = 0.897, 0.811, 0.627$ at $n_{\rm tr} = 1.5, 1.8, 2.0\,n_0$ (vs $1.872, 1.427, 1.186$ under `GW(c2<=1)` without HIC/NICER), rising to $0.753$ at $2.2\,n_0$ and $1.037$ at $2.5\,n_0$, then tapering smoothly through $0.878, 0.814, 0.634, 0.608, 0.599, 0.565, 0.508$ on $2.8\text{--}5.0\,n_0$.
     - **Corrected conformal ($c_{s,\rm QM}^2 \le 1/3$) onset threshold (revising Issue #11727):** We withdraw the previous claim that no stable conformal FOPT exists for $n_{\rm tr} \le 2.5\,n_0$. We reproduce both reviewer counterexamples explicitly with exact single-star verification (`CE1` at $n_{\rm tr} = 2.2\,n_0, \Delta n = 0.20\,n_0$: $\Delta\varepsilon/\varepsilon_{\rm tr} = 0.104$, $M_{\rm TOV} = 2.017\,M_\odot$, $R_{1.4} = 11.92\,\mathrm{km}$, $\Lambda_{1.4} = 497$, $R_{0.77} = 10.89\,\mathrm{km}$; `CE2` at $n_{\rm tr} = 2.5\,n_0, \Delta n = 0.12\,n_0$: $\Delta\varepsilon/\varepsilon_{\rm tr} = 0.058$, $M_{\rm TOV} = 2.212\,M_\odot$, $R_{1.4} = 12.11\,\mathrm{km}$, $\Lambda_{1.4} = 513$, $R_{0.77} = 11.28\,\mathrm{km}$). Our converged continuous DE frontier gives **$\Delta\varepsilon_{\max}/\varepsilon_{\rm tr} = 0.177$ ($\Delta n = 0.34\,n_0$) at $2.2\,n_0$**, **$0.648$ ($\Delta n = 1.30\,n_0$) at $2.5\,n_0$**, and $0.640\text{--}0.508$ across $2.8\text{--}5.0\,n_0$ (vs $0.147$ at $2.2\,n_0$ and $0.331$ at $2.5\,n_0$ for 2-knot fixed-midpoint hadronic EOSs).
     - **Theorem 3 (Exact Conformal Bag-Constant Pinch):** Because $\frac{d(\varepsilon - 3P)}{dn} = \mu_B(1 - 3c_s^2) \ge 0$ whenever $c_s^2 \le 1/3$, any conformal transition with $n_{\rm tr} \le n_*$ inherits $4B_{\rm eff}(n \ge n_*) \ge \varepsilon_{\min}(n_*) - 3P_{\max}(n_*)$. Consequently, the conformal onset threshold is controlled directly by the highest density $n_*$ where an HIC pressure ceiling is imposed:
       - *Without HIC (`Causal+GW+pQCD+NICER`)*: conformal ($c_{s,\rm QM}^2 = 1/3$) stable FOPTs survive down to **$n_{\rm tr} = 1.50\,n_0$** (exact $M_{\rm TOV} = 2.073\,M_\odot$, $4B_{\rm eff}(2\,n_0) = 216.7\,\mathrm{MeV/fm}^3$, $P(2.0\,n_0) = 31.61\,\mathrm{MeV/fm}^3$, $\Lambda_{1.4} = 579$).
       - *With bridged HIC up to $2.0\,n_0$ (`Full2026`, $P(2.0\,n_0) \le 25.27\,\mathrm{MeV/fm}^3$)*: $4B_{\rm eff}(2.0\,n_0) \ge 234.1\text{--}235.3\,\mathrm{MeV/fm}^3$ caps $M_{\rm TOV}^{\max}(c_{s,\rm QM}^2 = 1/3) = 1.973\text{--}2.004\,M_\odot$ for $n_{\rm tr} \le 2.00\,n_0$ (a razor-thin $0.006\,M_\odot$ shortfall below $2.01\,M_\odot$), opening immediately above $2.0\,n_0$ at **$n_{\rm tr} \approx 2.05\,n_0$** (exact $M_{\rm TOV} = 2.018\,M_\odot$; $2.075\,M_\odot$ at $2.10\,n_0$).
       - *With bridged HIC up to $3.0\,n_0$ (`F26+HIC30`, $P(2.5\,n_0) \le 46.26$, $P(3.0\,n_0) \le 72.89\,\mathrm{MeV/fm}^3$)*: the pinch moves to $n_* = 3.0\,n_0$, shifting the conformal onset window to **$n_{\rm tr} \ge 3.30\,n_0$** ($\Delta\varepsilon_{\max}/\varepsilon_{\rm tr} = 0.042$ at $3.30\,n_0$, $0.396$ at $3.60\,n_0$, $0.578$ at $4.00\,n_0$).
     - **Revised HESS J1731-347 conclusion (revising Issue #11727):** We withdraw the unqualified claim that an early-onset hybrid-star explanation of HESS J1731-347 strictly requires $c_{s,\rm QM}^2 > 1/3$. Without the $2.0\,n_0$ HIC upper bound, an explicit exact **$c_{s,\rm QM}^2 = 1/3$** hybrid-core witness at $n_{\rm tr} = 1.5\,n_0, \Delta n = 0.15\,n_0$ ($\Delta\varepsilon/\varepsilon_{\rm tr} = 0.103$) achieves $M_{\rm tr} = 0.364\,M_\odot < 0.77\,M_\odot$, $R_{0.77} = 11.06\,\mathrm{km}$ (inside HESS $1\sigma$), $M_{\rm TOV} = 2.012\,M_\odot$, $R_{1.4} = 11.98\,\mathrm{km}$, $\Lambda_{1.4} = 492$, $P(1.5\,n_0) = 7.42\,\mathrm{MeV/fm}^3$, $P(2.0\,n_0) = 26.40\,\mathrm{MeV/fm}^3$ (just $1.13\,\mathrm{MeV/fm}^3$ above the bridged-HIC 95% ceiling), and passes pQCD. Even under strict `Full2026` ($P(2.0\,n_0) \le 25.27\,\mathrm{MeV/fm}^3$), early hybrid-core solutions ($M_{\rm tr} < 0.77\,M_\odot$, $R_{0.77} \le 11.26\,\mathrm{km}$) at $n_{\rm tr} = 1.4, 1.6, 1.8\,n_0$ require only $\min c_{s,\rm QM}^2 = 0.3430, 0.3449, 0.3476$ (within $+0.014$ of $1/3$), while soft hadronic $0.77\,M_\odot$ stars with conformal FOPTs at $n_{\rm tr} \ge 2.2\,n_0$ reach $R_{0.77} = 10.85\text{--}10.94\,\mathrm{km}$ inside HESS $1\sigma$ under `Full2026` (`HESS1s(1/3)` column in Table 2A).
   - **Converged multi-seed Bayesian posterior bounds (`5_Full2026_XPSI_Headline`, 5 seeds $\times$ [4,000 smooth + 9,000 FOPT] = 65,000 draws; pooled $\mathrm{ESS}_{\rm stable} = 778.3$, vs $\sim 30$ previously):**
     - **Stable hybrid-star FOPT:** **$n_{\rm tr}/n_0 = 4.10\;[3.06,\,5.18]$** (exact pooled $4.097\;[3.065,\,5.179]$, 68% CI; 5-seed scatter per 9k seed: median $4.092 \pm 0.077$, $q_{16} = 3.054 \pm 0.136$, $q_{84} = 5.174 \pm 0.066$; pooled 45k standard error: median $\pm 0.035$, $q_{16} \pm 0.061$, $q_{84} \pm 0.029$). Latent jump is bounded to $\Delta\varepsilon/\varepsilon_{\rm tr} < 0.34$ (84% CL) and $< 0.47$ (97.5% CL), with fractional baryon jump $\Delta n/n_{\rm tr} < 0.26$ (84% CL).
     - **Withdrawal of spurious HESS J1731-347 onset shift:** Adding HESS J1731-347 (`8_Full2026+HESS1731`, pooled $\mathrm{ESS}_{\rm stable} = 687.5$) yields **$n_{\rm tr}/n_0 = 4.08\;[3.05,\,5.17]$** (exact pooled $4.079\;[3.054,\,5.166]$; pooled SE: median $\pm 0.045$, $q_{16} \pm 0.061$, $q_{84} \pm 0.030$). The paired across-seed shift (`+HESS - Headline`) is $\Delta q_{16} = -0.000 \pm 0.002$ (SE $0.001$), $\Delta\mathrm{med} = -0.042 \pm 0.055$ (SE $0.025$), and $\Delta q_{84} = -0.007 \pm 0.006$ (SE $0.003$). Thus HESS J1731-347 produces **no statistically significant shift** in the stable FOPT onset distribution; the previously reported $-0.43\,n_0$ lower-edge drop ($2.39 \to 1.96\,n_0$) was small-ESS Monte Carlo noise and is withdrawn.
     - **Destabilizing (collapse-inducing) FOPT:** $n_{\rm tr}/n_0 = 5.12\;[4.02,\,6.19]$ (68% CI; $4.90\;[3.74,\,6.01]$ under Maryland NICER).

3. **Justified crossover composition diagnostic and density range:**
   - **Theorem 1 (Exact geometry of the $d_c \le d_0$ disk):** Because $c_s^2 = \frac{1}{3} - (\Delta + \Delta')$, the unoriented disk $d_c = \sqrt{\Delta^2 + (\Delta')^2} \le d_0$ achieves $\max c_s^2 = \frac{1}{3} + \sqrt{2}\,d_0$ ($0.6162$ for $d_0 = 0.2$, at $\Delta = \Delta' = -0.1414$). Exactly $1/2$ of the disk lies in super-conformal matter ($c_s^2 > 1/3$), $1/2$ in $\Delta < 0$, only $3/8$ in sub-conformal matter ($\Delta \ge 0, c_s^2 \le 1/3$), and only $1/8$ in the perturbative-QCD wedge ($\Delta \ge 0, \Delta' \le 0, c_s^2 \le 1/3$).
   - **Theorem 2 (Exact Gibbs–Duhem slope and curvature of $P/p_{\rm free}$):** For any $T=0$ barotropic EOS with $p_{\rm free}(\mu_B) = \mu_B^4/(108\pi^2\hbar^3c^3)$,
     $$\frac{d\ln(P/p_{\rm free})}{d\ln\mu_B} = \frac{9\Delta}{1 - 3\Delta}, \qquad \left.\frac{d^2\ln(P/p_{\rm free})}{d(\ln\mu_B)^2}\right|_{\Delta=0} = \frac{12}{c_s^2}\left(\frac{1}{3} - c_s^2\right).$$
     Thus $P/p_{\rm free}$ has a stationary point if and only if $\Delta = 0$, which is a strict concave local maximum whenever $c_s^2 > 1/3$.
   - **Constrained crossover density range (`5_Full2026_XPSI_Headline`, 68% CI, 20,000 smooth draws):** The sound-speed peak occurs at $n_{\rm peak}/n_0 = 3.92\;[2.88,\,5.37]$ ($c_{s,\max}^2 = 0.77$). Conditional on entering the oriented crossover regime inside stable NSs, onset occurs at $n_{\rm cross}/n_0 = 4.87\;[3.97,\,5.78]$ (5-seed scatter of median: $4.86 \pm 0.17\,n_0$) for $\mathcal{C}_{\rm gapped}$ and $4.92\;[4.16,\,5.71]$ for $\mathcal{C}_{\rm strict}$ (across all 10 ablations, median $n_{\rm cross}/n_0 \in [4.67,\,4.95]$, 68% envelope $[3.78,\,5.79]\,n_0$).

4. **Explicit HIC thermal and isospin-asymmetry bridge:**
   - Along UrQMD Au+Au fireball trajectories $T_{\rm HIC}(n) = 25\text{--}134\,\mathrm{MeV}$ ($1.0\text{--}4.0\,n_0$), a baryon-conserving ($n_N + n_\Delta = n_B$) Fermi–Dirac $N(m^*(n)) + \Delta(1232) + \pi$ thermal model shows that thermal pressure comprises $70.2\%$ ($1.5\,n_0$), $60.9\%$ ($2.0\,n_0$), $53.2\%$ ($3.0\,n_0$), and $44.9\%$ ($4.0\,n_0$) of total SNM pressure, with resonance excitation ($f_\Delta = 0.1\% \to 25.3\%$) softening $\Gamma_{\rm th,eff}$ from $2.010$ to $1.399$ and inducing a cold-EOS extraction systematic $\sigma_{\rm th} = [0.23, 0.66, 1.52, 2.45, 2.56, 2.11, 7.08]\,\mathrm{MeV/fm}^3$.
   - Relaxing Huth et al.'s (2022) rigid 1-parameter ASY-EOS power-law symmetry energy to a generalized Meta-Model with independent $K_{\rm sym} \sim \mathcal{N}(-100, 100^2)\,\mathrm{MeV}$, $Q_{\rm sym} \sim \mathcal{N}(0, 300^2)\,\mathrm{MeV}$, kinetic quartic $S_4$, exact $e^-+\mu^-$ $\beta$-equilibrium, and $\sigma_{\rm th}$ shifts the HIC-inferred cold NS pressure downward from $9.36\;[8.16, 10.67]$ to **$8.49\;[6.93, 10.04]\,\mathrm{MeV/fm}^3$** at $1.5\,n_0$ (resolving the ChEFT–HIC tension noted in Le Fèvre 2026 Sec. 5.2 relative to Keller N$^3$LO $[5.75, 9.56]\,\mathrm{MeV/fm}^3$) and from $19.98\;[17.66, 22.55]$ to **$18.09\;[13.78, 22.00]\,\mathrm{MeV/fm}^3$** at $2.0\,n_0$. Exact variance decomposition shows that **$(K_{\rm sym}, Q_{\rm sym})$ accounts for $50.8\%\text{--}66.4\%$ of the HIC-to-NS pressure variance on $1.5\text{--}3.0\,n_0$**, while thermal extraction accounts for $15.0\%$ ($1.5\,n_0$) and $11.7\%$ ($2.0\,n_0$).

5. **Matched-barotrope observational discriminators (breaking $P(\varepsilon)$ degeneracy):**
   - Across four explicit viable matched pairs passing all 2026 constraints (`Pair0`–`Pair3`, matching $R(M)$ on $1.2\text{--}2.0\,M_\odot$ to $0.039\text{--}0.177\,\mathrm{km}$ and full-GR universal $f$-mode frequencies to $8\text{--}51\,\mathrm{Hz}$), we isolate three non-degenerate discriminator regimes:
     1. **Early strong FOPT ($n_{\rm tr} = 1.85\,n_0, \Delta\varepsilon/\varepsilon_{\rm tr} = 0.416$, `Pair0`, $r_{\rm tr}/R = 0.693$ at $1.40\,M_\odot$):** Under slow phase conversion, the relativistic Cowling $\ell=2$ discontinuity $g$-mode occurs at $\nu_g = 1048.7\,\mathrm{Hz}$ (vs $0\,\mathrm{Hz}$ barotropic hadronic / $182.5\,\mathrm{Hz}$ hadronic $npe\mu$ composition $g_1$-mode, a $5.7\times$ gap) with $Q_g = 0.00943$ and resonant BNS inspiral phase shift $2\Delta\Phi_g = -0.1256\,\mathrm{rad}$—**detectable in 3G Einstein Telescope / Cosmic Explorer (ET/CE)** at SNR $\gtrsim 100$.
     2. **Surviving intermediate/high-density FOPTs ($n_{\rm tr} = 2.75\text{--}3.00\,n_0, \Delta\varepsilon/\varepsilon_{\rm tr} = 0.21\text{--}0.24$, `Pair1` & `Pair2`, $r_{\rm tr}/R = 0.389\text{--}0.470$):** Although $\nu_g = 825.6\text{--}892.9\,\mathrm{Hz}$ remains cleanly separated ($5.6\text{--}5.7\times$) from hadronic composition $g_1$-modes ($148.7\text{--}157.2\,\mathrm{Hz}$), a **99.2%–99.8% core-vs-envelope quadrupole overlap cancellation** suppresses $Q_g$ to $1.0\text{--}7.9\times 10^{-4}$ and $|2\Delta\Phi_g|$ to $\le 4.4\times 10^{-4}\,\mathrm{rad}$, placing inspiral $g$-mode resonance **below 3G detector sensitivity** (and under rapid phase conversion, $\nu_g$ vanishes identically). Breaking this degeneracy requires post-merger $f_{\rm peak}$ deviations ($\Delta f_{\rm peak} \gtrsim +0.3\text{--}0.8\,\mathrm{kHz}$ above the Bauswein et al. 2019 Eq. (1) hadronic baseline $3.00\text{--}3.03\,\mathrm{kHz}$) and precision high-mass equilibrium slopes ($\sigma(\Delta R) \lesssim 0.10\,\mathrm{km}$, $\sigma(\Lambda_{2.0})/\Lambda_{2.0} \lesssim 10\%$).
     3. **Smooth conformalized crossover (`Pair3`, `XOV-3` vs `HAD-3`):** Matched to $\max|\Delta R(1.2\text{--}2.0)| = 0.073\,\mathrm{km}$ while **both** satisfy $d_c(n_{\rm TOV}) < 0.2$ (`0.041` genuine $\mathcal{C}_{\rm strict}$ quark core vs `0.155` stiff hadronic $\Delta = -0.074, c_s^2 = 0.543$ false positive). With zero discontinuity $g$-mode for either EOS, discrimination requires either ultra-massive $M_{\rm TOV}$/$R(M > 2.15\,M_\odot)$ measurements ($\Delta M_{\rm TOV} = 0.073\,M_\odot$) or **non-barotropic thermal post-merger physics**, where the drop in thermal adiabatic index from hadronic Fermi liquids ($\Gamma_{\rm th}^{\rm had} \approx 1.85$) to relativistic conformalized quarks ($\Gamma_{\rm th}^{\rm QM} \approx 4/3$) produces $\Delta P_{\rm th} \approx -20.7\,\mathrm{MeV/fm}^3$ at $(T=50\,\mathrm{MeV}, \varepsilon_{\rm th}=40\,\mathrm{MeV/fm}^3)$ and an upward shift $\Delta f_{\rm peak} \sim +150\text{--}250\,\mathrm{Hz}$.

## Claim

`improvement of the published record`

Specifically, this work delivers: (i) three exact analytical theorems—Theorems 1 & 2 resolving the active literature conflict between Annala et al. (2023) ($d_c < 0.2$) and Brandes & Weise (2024/2025) ($\Delta < 0$), and Theorem 3 explaining the exact conformal bag-constant pinch governing the HIC-dependent conformal onset threshold; (ii) a converged continuous-DE FOPT frontier (lower bound over 3-knot causal hadronic splines, checked against 2-knot splines, 2-seed repeatability, and exact single-star integration) and converged 5-seed, 65,000-EOS Bayesian synthesis combining N$^3$LO $\chi$EFT, explicitly thermal- and $K_{\rm sym}/Q_{\rm sym}$-bridged HIC constraints, exact Komoltsev–Kurkela pQCD bounds, GW170817, and the complete 2024–2026 NICER dataset (including PSR J0614-3329 and 6-year PSR J0030+0451, across both X-PSI and Maryland analyses) with quantified Monte Carlo scatter and ESS; (iii) a quantitative HIC-to-NS variance decomposition showing that $(K_{\rm sym}, Q_{\rm sym})$ and resonance-softened thermal extraction relieve the reported ChEFT–HIC tension; and (iv) explicit matched-barotrope asteroseismology revealing the $99.2\text{--}99.8\%$ quadrupole cancellation barrier for surviving late/weak FOPTs and quantifying precision thresholds across inspiral, equilibrium, and post-merger channels.

We do **not** claim an empirical discovery or first-principles non-perturbative QCD proof of deconfinement inside neutron stars: non-perturbative lattice QCD remains obstructed by the sign problem at $\mu_B/T \gg 1$; our continuous-DE frontier (Table 2A) is a converged numerical lower bound over finite-knot causal piecewise-linear splines rather than a closed-form supremum over arbitrary measurable $c_s^2(n)$ functions; our Bayesian credible intervals are conditional on the specified EOS parameterization and likelihoods; the oscillation solver uses the relativistic Cowling approximation (typically accurate to $\sim 5\text{--}15\%$ for discontinuity $g$-modes relative to full GR); and the HIC thermal budget uses a hadronic-resonance mean-field model calibrated to UrQMD fireball trajectories rather than full non-equilibrium transport inversion.

## Which open part

PC-002882 asks four coupled open questions posed by Sagun et al. (2023, Sec. 1) and restated as open by Le Fèvre (2026, Sec. 6.5):
1. Whether deconfined quark matter appears at baryon densities reached inside stable neutron stars;
2. Constraining the hadronic onset density $n_{\rm tr}/n_0$ (and strength) if a first-order transition occurs;
3. Justifying a composition diagnostic and constraining the density range if deconfinement is a smooth crossover;
4. Identifying astrophysical observables (or combinations) that separate deconfinement from viable all-hadronic matter with similar $P(\varepsilon)$, while incorporating HIC data with temperature and isospin composition explicitly accounted for.

This revision directly advances all four open parts:
- It provides a converged 5-seed, 65,000-EOS Bayesian update of the first-order onset/strength bounds (`Komoltsev 2025`, `Brandes et al. 2023`, `Essick et al. 2023`) to the full 2026 NICER + HIC + pQCD dataset with explicit across-seed scatter, and replaces heuristic finite-template FOPT limits with a converged continuous-DE frontier plus Theorem 3 showing exactly how the conformal ($c_{s,\rm QM}^2 \le 1/3$) onset threshold scales with the HIC pressure anchor ($n_{\rm tr} \le 1.5\,n_0$ without HIC, $\approx 2.05\,n_0$ with bridged HIC at $2.0\,n_0$, $\ge 3.30\,n_0$ with bridged HIC up to $3.0\,n_0$);
- It resolves the open crossover diagnostic ambiguity between `Annala et al. (2023)` and `Brandes & Weise (2024/2025)` via exact geometric/thermodynamic theorems and replaces $d_c < 0.2$ with oriented $\mathcal{C}_{\rm gapped}$ / $\mathcal{C}_{\rm strict}$ criteria;
- It upgrades the HIC-to-NS bridge of `Huth et al. (2022)` by incorporating baryon-conserving $N+\Delta+\pi$ thermal extraction systematics and independent $K_{\rm sym}, Q_{\rm sym}$ + muon propagation, explaining the ChEFT–HIC tension highlighted in `Le Fèvre (2026, Sec. 5.2)`;
- It maps the matched-barotrope observability landscape (`Tonetto & Lugones 2020`, `Zhao & Lattimer 2022`, `Bauswein et al. 2019`), distinguishing what 3G inspiral $g$-modes can detect (early strong FOPTs at $n_{\rm tr} \lesssim 2.2\,n_0$) from what requires post-merger $f_{\rm peak}$ / thermal $\Gamma_{\rm th}$ signatures (surviving high-density FOPTs and smooth crossovers).

Empirically determining the true phase of cold QCD at $2\text{--}6\,n_0$ remains open pending 3G gravitational-wave post-merger detections (ET/CE), sub-percent X-ray radius measurements (STROBE-X/eXTP), and high-density symmetry-energy HIC experiments (ASY-EOS II, FAIR-CBM, STAR-BES).

## Derivation

### 1. Exact Analytic Theorems (1–3) on Crossover Diagnostics & Conformal FOPT Pinch

Let $\Delta \equiv \frac{1}{3} - \frac{P}{\varepsilon} \in [-\frac{2}{3}, \frac{1}{3}]$ denote the normalized trace anomaly (Fujimoto et al. 2022, Eq. 4) and $\Delta' \equiv \frac{d\Delta}{d\ln\varepsilon}$ its logarithmic derivative. Differentiating $P = (\frac{1}{3} - \Delta)\varepsilon$ yields the exact identity (Fujimoto et al. 2022, Eqs. 5–6; Annala et al. 2023, Eq. 2):
$$c_s^2 = \frac{1}{3} - \Delta - \Delta' \quad \Longleftrightarrow \quad \Delta + \Delta' = \frac{1}{3} - c_s^2.$$

**Theorem 1 (Exact geometry of the $d_c \le d_0$ disk).** *On the disk $\mathcal{D}(d_0) = \{(\Delta, \Delta') : d_c \equiv \sqrt{\Delta^2 + (\Delta')^2} \le d_0\}$:*
1. *The maximum attained sound speed squared is*
   $$\max_{\mathcal{D}(d_0)} c_s^2 = \frac{1}{3} + \sqrt{2}\,d_0,$$
   *achieved uniquely at $\Delta = \Delta' = -d_0/\sqrt{2}$. For $d_0 = 0.2$ (Annala et al. 2023, Eq. 3), $\max c_s^2 = \frac{1}{3} + 0.2\sqrt{2} = 0.616176$ at $\Delta = \Delta' = -0.141421$ ($\gamma = c_s^2\varepsilon/P = 1.298$).*
2. *Writing $(\Delta, \Delta') = r(\cos\theta, \sin\theta)$ with $\theta \in [0, 2\pi)$, the exact Lebesgue area fractions of $\mathcal{D}(d_0)$ are:*
   - *Super-conformal sound speed ($c_s^2 > 1/3 \Leftrightarrow \cos\theta + \sin\theta < 0$, $\theta \in (\frac{3\pi}{4}, \frac{7\pi}{4})$):* $\frac{1}{2} = 50.0\%$.
   - *Negative trace anomaly ($\Delta < 0 \Leftrightarrow \theta \in (\frac{\pi}{2}, \frac{3\pi}{2})$):* $\frac{1}{2} = 50.0\%$.
   - *Both super-conformal and negative $\Delta$ ($\theta \in (\frac{3\pi}{4}, \frac{3\pi}{2})$):* $\frac{3}{8} = 37.5\%$.
   - *Sub-conformal ($\Delta \ge 0$ and $c_s^2 \le 1/3 \Leftrightarrow \theta \in [-\frac{\pi}{4}, \frac{\pi}{2}]$):* $\frac{3}{8} = 37.5\%$.
   - *Perturbative-QCD-like wedge ($\Delta \ge 0$, $\Delta' \le 0$, $c_s^2 \le 1/3 \Leftrightarrow \theta \in [-\frac{\pi}{4}, 0]$):* $\frac{1}{8} = 12.5\%$.

*Proof.* By Cauchy–Schwarz, $-(\Delta + \Delta') \le \sqrt{2}\sqrt{\Delta^2 + (\Delta')^2} \le \sqrt{2}\,d_0$, with equality iff $\Delta = \Delta' = -d_0/\sqrt{2}$, proving (1). Since every defining inequality is homogeneous in $r > 0$, each region is a union of circular sectors whose area fraction equals its angular span divided by $2\pi$. $\square$

**Theorem 2 (Exact Gibbs–Duhem monotonicity and curvature of $P/p_{\rm free}$).** *Let $p_{\rm free}(\mu_B) = \mu_B^4 / (108\pi^2\hbar^3 c^3)$ be the $T=0$ pressure of three-flavor massless non-interacting quarks. For any cold barotropic EOS obeying the exact Gibbs–Duhem relation $\varepsilon + P = \mu_B n_B$ and $dP/d\mu_B = n_B$:*
$$\frac{d\ln(P/p_{\rm free})}{d\ln\mu_B} = \frac{9\Delta}{1 - 3\Delta}, \qquad \left.\frac{d^2\ln(P/p_{\rm free})}{d(\ln\mu_B)^2}\right|_{\Delta=0} = \frac{12}{c_s^2}\left(\frac{1}{3} - c_s^2\right).$$

*Proof.* Since $d\ln P/d\ln\mu_B = (\mu_B/P)n_B = (\varepsilon + P)/P = 1 + \varepsilon/P$ and $P/\varepsilon = \frac{1-3\Delta}{3}$, we obtain
$$\frac{d\ln(P/p_{\rm free})}{d\ln\mu_B} = \frac{\varepsilon - 3P}{P} = \frac{9\Delta}{1 - 3\Delta}.$$
Differentiating a second time using $\frac{d\ln\varepsilon}{d\ln\mu_B} = \frac{\varepsilon+P}{c_s^2\varepsilon} = \frac{4/3 - \Delta}{c_s^2}$ yields
$$\frac{d^2\ln(P/p_{\rm free})}{d(\ln\mu_B)^2} = \frac{9}{(1-3\Delta)^2}\left(\frac{1}{3} - \Delta - c_s^2\right)\frac{4/3 - \Delta}{c_s^2},$$
which reduces at $\Delta = 0$ to $\frac{12}{c_s^2}(\frac{1}{3} - c_s^2)$. $\square$

*Physical consequence:* Whenever a stiff repulsive hadronic EOS drives $c_s^2 > 1/3$ across $\Delta = 0$, $P/p_{\rm free}$ reaches a **strict local maximum** and subsequently **decreases** with increasing $\mu_B$, moving *away* from the pQCD fixed point ($P/p_{\rm free} \to 1$, $\Delta \to 0^+$, $c_s^2 \to 1/3^-$), even while its trajectory passes straight through $d_c < 0.2$. To eliminate these super-conformal crossings without excluding color-superconducting (CFL/2SC) quark matter (where a pairing gap $\Delta_{\rm gap} \sim 50\text{--}150\,\mathrm{MeV}$ permits mild excursions to $\Delta \gtrsim -0.05$ and $c_s^2 \lesssim 0.40$), we define two oriented persistent-entry crossover diagnostics along $n \in [1.5\,n_0,\,n_{c,\rm TOV}]$:
- **Gapped quark-matter crossover ($\mathcal{C}_{\rm gapped}$):** $d_c < 0.2$, $\Delta \ge -0.05$, $c_s^2 \le 0.40$, $P/p_{\rm free} \ge 0.35$, and $n \ge n_{\rm peak} - 0.1\,n_0$ (post-peak softening).
- **Strict pQCD-like restoration ($\mathcal{C}_{\rm strict}$):** $d_c < 0.2$, $\Delta \ge 0$, $c_s^2 \le 1/3$, and $dc_s^2/d(n/n_0) \le 0.02$.

**Theorem 3 (Exact Conformal Bag-Constant Pinch).** *Define the running effective bag constant $4B_{\rm eff}(n) \equiv \varepsilon(n) - 3P(n) = 3\Delta(n)\varepsilon(n)$ for any cold barotropic EOS obeying $d\varepsilon/dn = \mu_B$ and $dP/dn = c_s^2\mu_B$ (with arbitrary first-order Maxwell plateaus $[n_{\rm tr}, n_{\rm tr}+\Delta n_{\rm tr}]$ where $P$ and $\mu_B$ are constant and $\Delta\varepsilon = \mu_{\rm tr}\Delta n_{\rm tr} \ge 0$). Then:*
1. *Away from plateaus, $\dfrac{d(4B_{\rm eff})}{dn} = \mu_B(n)\bigl(1 - 3c_s^2(n)\bigr)$, and across any Maxwell plateau, $\Delta(4B_{\rm eff}) = \Delta\varepsilon = \mu_{\rm tr}\Delta n_{\rm tr} \ge 0$.*
2. *Therefore, for ANY causal EOS with $c_s^2(n) \le 1/3$ for all $n \ge n_{\rm tr}$ (constant or varying, with or without a jump), $4B_{\rm eff}(n)$ is monotonically non-decreasing for $n \ge n_{\rm tr}$. In particular, if $n_{\rm tr} \le n_*$ and low-density data impose an upper pressure ceiling $P(n_*) \le P_{\max}(n_*)$ and energy lower bound $\varepsilon(n_*) \ge \varepsilon_{\min}(n_*)$, then:*
   $$4B_{\rm eff}(n) \ge 4B_{\rm eff}(n_*) \ge \varepsilon_{\min}(n_*) - 3P_{\max}(n_*) \qquad \forall\, n \ge n_*.$$
3. *Conversely, if $n_{\rm tr} > n_*$, a causal hadronic ramp with $c_s^2(n) \in (1/3, 1]$ on $[n_*, n_{\rm tr}]$ drives $d(4B_{\rm eff})/dn < 0$, lowering $4B_{\rm eff}(n_{\rm tr}^+)$ by up to $\int_{n_*}^{n_{\rm tr}} \mu_B(3c_s^2 - 1)\,dn$ before the plateau.*

*Proof.* Differentiating $4B_{\rm eff} = \varepsilon - 3P$ directly gives $d(4B_{\rm eff})/dn = d\varepsilon/dn - 3\,dP/dn = \mu_B(1 - 3c_s^2)$, which is $\ge 0$ iff $c_s^2 \le 1/3$ and $< 0$ iff $c_s^2 > 1/3$. Across a Maxwell jump at constant $P_{\rm tr}$, $\Delta(\varepsilon - 3P) = \Delta\varepsilon \ge 0$. Integrating from $n_*$ to $n \ge n_*$ proves (2) and (3). $\square$

*Physical consequence:* For conformal quark matter ($P = \frac{1}{3}(\varepsilon - 4B_{\rm eff})$ at $n \ge n_{\rm tr}+\Delta n_{\rm tr}$), the maximum TOV mass scales as $M_{\rm TOV} \propto B_{\rm eff}^{-1/2}$. Under `Full2026`, $\chi$EFT sets $\varepsilon_{\min}(2.0\,n_0) \approx 310\,\mathrm{MeV/fm}^3$ while the bridged-HIC 95% ceiling enforces $P(2.0\,n_0) \le 25.27\,\mathrm{MeV/fm}^3$, pinning $4B_{\rm eff}(2.0\,n_0) \ge 234\text{--}235\,\mathrm{MeV/fm}^3$ whenever $n_{\rm tr} \le 2.00\,n_0$ and capping $M_{\rm TOV}^{\max} = 1.973\text{--}2.004\,M_\odot$ (Table 2A.2). Immediately above $2.00\,n_0$, a rapid causal hadronic ramp on $[2.0\,n_0, n_{\rm tr}]$ reduces $4B_{\rm eff}$ rapidly enough to cross $2.01\,M_\odot$ at $n_{\rm tr} \approx 2.05\,n_0$ ($2.018\,M_\odot$) and accommodate large conformal jumps by $2.2\text{--}2.5\,n_0$ ($\Delta\varepsilon/\varepsilon_{\rm tr} = 0.177$ and $0.648$). Without HIC ($P(2.0\,n_0)$ unconstrained up to GW170817's $\Lambda_{1.4} \le 580$), $P(2.0\,n_0)$ reaches $31.6\,\mathrm{MeV/fm}^3$, lowering $4B_{\rm eff}(2.0\,n_0)$ to $216.7\,\mathrm{MeV/fm}^3$ and raising $M_{\rm TOV}^{\max}(n_{\rm tr} = 1.50\,n_0) = 2.073\,M_\odot$. Conversely, enforcing bridged-HIC 95% bounds up to $n_* = 3.0\,n_0$ shifts the pinch upward to $n_{\rm tr} \ge 3.30\,n_0$.

### 2. Explicit HIC Thermal Pressure & Isospin-Asymmetry Bridge

Heavy-ion flow constraints (FOPI $K_0 = 200 \pm 25\,\mathrm{MeV}$ and Danielewicz et al. 2002 SNM pressure band on $2.0\text{--}4.5\,n_0$, read directly from Huth et al. 2022 / Le Fèvre 2026 Fig. 4: $[7.7, 13.5]$, $[15.0, 38.0]$, $[25.5, 76.0]$, $[41.0, 118.0]\,\mathrm{MeV/fm}^3$ at $2.0, 2.5, 3.0, 3.5\,n_0$) probe hot ($T \approx 25\text{--}134\,\mathrm{MeV}$), nearly symmetric ($Y_p \approx 0.4\text{--}0.5$) fireballs rather than cold ($T=0$), $\beta$-equilibrated ($Y_p \approx 0.05\text{--}0.12$) neutron stars. We model both bridges explicitly:

1. **Thermal pressure subtraction & extraction systematic $\sigma_{\rm th}(n)$:** Along UrQMD central Au+Au compression trajectories $T_{\rm HIC}(u)$ ($u \equiv n/n_0 \in [1, 4]$, Sorensen et al. 2024 / Le Fèvre 2026 Fig. 12), we solve a baryon-conserving ($n_N + n_\Delta = n_B$) finite-$T$ hadronic gas of nucleons ($g_N = 4$, density-dependent effective mass $m^*(u) = m_N/(1+\kappa u)$, $\kappa \in [0.205, 0.538]$ corresponding to $m^*(n_0)/m_N \in [0.65, 0.83]$), chemically equilibrated $\Delta(1232)$ resonances ($g_\Delta = 16$, $m_\Delta^*(u) = m_\Delta - (m_N - m^*(u)) + \delta U_\Delta$, $\delta U_\Delta \in [-40, +40]\,\mathrm{MeV}$), and thermal Bose–Einstein pions ($g_\pi = 3$, $\mu_\pi = 0$). By the exact Hellmann–Feynman identity for a density-dependent effective mass (Constantinou et al. 2015),
   $$P_{\rm th}^{\rm bar}(n_B, T) = \frac{2}{3}(\varepsilon_{{\rm kin},N} + \varepsilon_{{\rm kin},\Delta}) - n_B\frac{dm^*}{dn_B}\left(\frac{\varepsilon_{{\rm kin},N}}{m^*} + \frac{\varepsilon_{{\rm kin},\Delta}}{m_\Delta^*}\right) - \left(\frac{2}{3} - \frac{n_B}{m^*}\frac{dm^*}{dn_B}\right)\varepsilon_{0,N},$$
   with total thermal energy $\varepsilon_{\rm th} = (\varepsilon_{{\rm kin},N} + \varepsilon_{{\rm kin},\Delta} - \varepsilon_{0,N}) + n_\Delta(m_\Delta^* - m^*) + \varepsilon_\pi$ and effective thermal index $\Gamma_{\rm th,eff} \equiv 1 + P_{\rm th}/\varepsilon_{\rm th}$. Anchoring the fireball thermal energy density $\varepsilon_{\rm th}(u)$ to beam energy conservation ($\pm 5\%$ residual kinetic-temperature spread) while marginalizing over $(\kappa, \delta U_\Delta)$ yields $\sigma_{\rm th}(u) \equiv \mathrm{Std}[P_{\rm th}(u)]$ (Table 1A in `verify.py`).
2. **Generalized isospin conversion ($Y_p = 0.5 \to npe\mu$ $\beta$-equilibrium):** Huth et al. (2022, Eqs. 4–8) adopt a 1-parameter ASY-EOS power law $S(u) = 12 u^{2/3} + (S_0 - 12)u^{\gamma_{\rm asy}}\,\mathrm{MeV}$ (implicitly fixing $K_{\rm sym}$ once $L$ is chosen) and omit muons. We compare this baseline directly against a generalized Meta-Model with independent saturation skewness $Q_0 \sim \mathcal{N}(-150, 250^2)\,\mathrm{MeV}$, symmetry parameters $S_0 \sim \mathcal{N}(32.5, 1.5^2)\,\mathrm{MeV}$, $L \sim \mathcal{N}(65, 13^2)\,\mathrm{MeV}$ (Cozma 2024 / ASY-EOS), $K_{\rm sym} \sim \mathcal{N}(-100, 100^2)\,\mathrm{MeV}$, $Q_{\rm sym} \sim \mathcal{N}(0, 300^2)\,\mathrm{MeV}$, kinetic quartic $S_4(u) = \frac{1}{27}E_{{\rm kin},0}u^{2/3}$, exact relativistic $e^- + \mu^-$ charge neutrality ($n_p = n_e + n_\mu$), and Gaussian conditioning on ASY-EOS $S(1.5\,n_0) = 42.9 \pm 3.2\,\mathrm{MeV}$ plus Danielewicz SNM filtering. Controlled marginal variances at $u \in [1.0, 3.5]$ isolate the exact variance share of SNM $(K, Q_0)$, low-density $(S_0, L)$, high-density $(K_{\rm sym}, Q_{\rm sym})$, and thermal $\sigma_{\rm th}$ (Table 1B).

### 3. Converged Continuous FOPT Frontier & Multi-Seed 2026 Bayesian Inference

Each EOS matches a thermodynamically exact BPS+NV crust ($n \le 0.5\,n_0$) smoothly onto the Keller et al. (2023) / Rutherford et al. (2024) N$^3$LO $\chi$EFT $\beta$-equilibrium band $P(n) = K_{\chi}(n/n_0)^{\Gamma_\chi}$ ($K_\chi \in [2.207, 3.056]\,\mathrm{MeV/fm}^3$, $\Gamma_\chi \in [2.361, 2.814]$) up to $1.1\,n_0$, and extends to $10\,n_0$ via piecewise-linear $c_s^2(n) \in (0, 1]$ integrated via 4-point Gauss–Legendre quadrature of $d\ln\mu_B/d\ln n = c_s^2(n)$ and $dP/dn = c_s^2(n)\mu_B(n)$ ($\max|P+\varepsilon-\mu_B n| = 2.27\times 10^{-13}\,\mathrm{MeV/fm}^3$). First-order transitions insert an exact constant-$P$, constant-$\mu_B$ Maxwell plateau $[n_{\rm tr}, n_{\rm tr}+\Delta n_{\rm tr}]$ with $\Delta\varepsilon = \mu_{\rm tr}\Delta n_{\rm tr}$.

- **Exact pQCD integral bounds (Komoltsev & Kurkela 2022, Eqs. 12–14 & App. B):** Matching $(\mu_L, n_L, P_L)$ to partial N$^3$LO pQCD at $\mu_H = 2.6\,\mathrm{GeV}$ (Table 1 of `2111.05350`: $(n_H, P_H) = (6.14, 2334)$, $(6.47, 3823)$, $(6.87, 4284)$ in $(\mathrm{fm}^{-3}, \mathrm{MeV/fm}^3)$ for $X \in \{1, 2, 4\}$) requires $n_L(\mu_H/\mu_L)^{1/c_{s,\lim}^2} \le n_H$ and $\Delta p_{\min}(X) \le P_H(X) - P_L \le \Delta p_{\max}(X)$ with
  $$\Delta p_{\min} = \frac{c_{s,\lim}^2}{1+c_{s,\lim}^2}\!\left[\mu_H\!\left(\frac{\mu_H}{\mu_L}\right)^{1/c_{s,\lim}^2} - \mu_L\right]n_L, \qquad \Delta p_{\max} = \frac{c_{s,\lim}^2}{1+c_{s,\lim}^2}\!\left[\mu_H - \mu_L\!\left(\frac{\mu_L}{\mu_H}\right)^{1/c_{s,\lim}^2}\right]n_H.$$
  The pQCD likelihood averages $\mathbb{I}[I_{\rm pQCD}(X) \in [0, 1]]$ log-uniformly over $X \in [1, 4]$, evaluated both at $n_{\rm term} = 8\,n_0$ (`L_pqcd_8`) and conservatively at $n_{\rm term} = n_{\rm TOV}$ (`L_pqcd_tov`, Komoltsev et al. 2024).
- **Relativistic structure & tidal deformability:** We solve the TOV + Hinderer (2008, Eq. 23) $\ell=2$ tidal ODE $y(r)$ via vectorized RK4 with exact Postnikov–Prakash–Lattimer (2010, Eq. 15) / Damour–Nagar discontinuity jumps $\Delta y = -4\pi r_{\rm tr}^3 \Delta\varepsilon / (m_{\rm tr} + 4\pi r_{\rm tr}^3 P_{\rm tr})$ across Maxwell interfaces, and log-space $\Lambda(M)$ interpolation along the stable branch.
- **Converged continuous-DE FOPT frontier (Section 2A):** Rather than scanning 9 fixed hadronic templates (which tied high pre-transition $c_s^2$ to high $K_\chi$ and missed soft-low-density / rapid-ramp EOSs such as `CE1` and `CE2`), we run simultaneously batched Differential Evolution (`pop_per_u = 34`, `n_gen = 24–30`, cross-$n_{\rm tr}$ migration) directly over the continuous 9-dimensional parameter space $(K_\chi, \Gamma_\chi, f_1, f_2, c_1, c_2, c_3, \Delta n_{\rm tr}, c_{s,\rm QM}^2)$ (3 free-location hadronic knots on $[1.1\,n_0, n_{\rm tr}]$) and compare explicitly against the 6-dimensional 2-knot fixed-midpoint space (`Full26(1/3, 2k)`). Every winning frontier point is re-verified at high resolution (`n_stars = 38, dr = 0.032`) with exact subset monotonicity enforced across nested tiers, pure 2-seed independent unseeded DE repeatability quantified (`RMS = 0.019`, `max = 0.035`), and key conformal optima plus all Table 2A.2/2A.3 stars verified by exact single-star event-stepping RK4 integration (`dr_core = 0.015, dr_crust = 0.01`).
- **Converged multi-seed Bayesian inference & smooth bounded importance sampling (Sections 2B & 3):** In Issue #11727, a single seed of 4,500 raw uniform FOPT draws yielded only $\mathrm{ESS}_{\rm stable} \approx 28\text{--}33$ because uniform sampling over $(n_{\rm tr}/n_0 \in [1.4, 8.5], \Delta n_{\rm tr}/n_0 \in [0.08, \min(3.8, 9.6-n_{\rm tr}/n_0)])$ places most draws in `no_fopt` or `destab_fopt`. To preserve the **exact same uniform target prior** while boosting $\mathrm{ESS}_{\rm stable}$ by $\sim 25\times$, we draw 5 independent seeds $\times$ (4,000 smooth + 9,000 FOPT) = 20,000 smooth + 45,000 FOPT = 65,000 EOSs using a $C^\infty$ cliff-free bounded mixture proposal on $(u_{\rm tr}, \Delta u_{\rm tr})$:
  $$q(u_{\rm tr}) = 0.30\,\mathrm{Unif}(1.4, 8.5) + 0.70\,\mathrm{TruncNorm}(4.2, 1.6;\,[1.4, 8.5]),$$
  $$q(\Delta u_{\rm tr}\mid u_{\rm tr}) = 0.22\,\mathrm{Unif}(0.08, \Delta u_{\max}) + 0.78\,\mathrm{TruncExp}(1.6;\,[0.08, \Delta u_{\max}]),$$
  with exact importance weight $w_{\rm IS} = p_{\rm unif}/q \in (0, 15.15]$ (verified unbiased: $\mathbb{E}_q[w_{\rm IS}] = 1.0022$). All 10 multimessenger likelihood ablations match those of Issue #11727 verbatim: Keller N$^3$LO $P(1.5\,n_0) = 7.42 \pm 1.15\,\mathrm{MeV/fm}^3$, live Module 1 bridged HIC likelihood weighted on $1.5\text{--}3.0\,n_0$ (Huth et al. 2022 Eq. 11), PSR J1614-2230 ($1.937 \pm 0.014\,M_\odot$), PSR J0348+0432 ($2.01 \pm 0.04\,M_\odot$), optional PSR J0952-0607 ($2.30 \pm 0.20\,M_\odot$), GW170817 ($\tilde{\Lambda} = 300^{+255}_{-140}$ marginalized over $q \in [0.73, 1]$ at $\mathcal{M}_c = 1.186\,M_\odot$), 2024–2026 X-PSI NICER (J0740 Salmi et al. 2024; 6-yr J0030 Kini et al. 2026; J0437 Choudhury et al. 2024; J0614 Mauviard et al. 2025), Maryland NICER (J0740 Dittmann et al. 2024; J0437 Miller et al. 2025; J0614 Miller et al. 2026), and optional HESS J1731-347 ($0.77^{+0.20}_{-0.17}\,M_\odot$, $10.40^{+0.86}_{-0.78}\,\mathrm{km}$; Sagun et al. 2023). Partitioning FOPT draws into `no_fopt`, `stable_fopt`, `destab_fopt`, and `twin` follows Komoltsev (2025, Sec. 3.2.1); we report Bayes factors relative to both the independent smooth ensemble ($\mathcal{B}_{\rm cat/smooth} = \bar{\mathcal{L}}_{\rm cat}/\bar{\mathcal{L}}_{\rm smooth}$) and internal `no_fopt`, together with per-seed scatter, cumulative convergence ($1, 2, 3, 5$ seeds), and paired across-seed HESS shifts (Table 2B.0).

### 4. Matched-Barotrope Relativistic Asteroseismology & Post-Merger Discriminators

We solve the $\ell=2$ non-radial oscillation spectrum via a vectorized **two-sided shooting relativistic Cowling solver** in displacement variables $W(r) = r^2 e^{\lambda/2}\xi^r$ and $V(r) = -r^2\xi^\theta/\partial_\theta Y_{\ell m}$ (McDermott et al. 1983; Sotani et al. 2001):
$$\frac{dW}{dr} = \frac{1}{c_{\rm ad}^2}\!\left(\omega^2 r^2 e^{\lambda/2-\nu}V + \Phi' W\right) - \ell(\ell+1)e^{\lambda/2}V,$$
$$\frac{dV}{dr} = 2\Phi' V - \frac{e^{\lambda/2}}{r^2}W + \left(\frac{1}{c_{\rm eq}^2} - \frac{1}{c_{\rm ad}^2}\right)\Phi'\!\left(V + \frac{\Phi' e^{\nu-\lambda/2}}{\omega^2 r^2}W\right), \qquad \Phi' = \frac{m + 4\pi r^3 p}{r(r-2m)},$$
matching outward integration from the center ($W = r_0^{\ell+1}, V = -r_0^\ell/\ell$) and inward integration from the free surface ($\Delta p(R)=0$) at $r_{\rm match} = r_{\rm tr}^+$. Across a sharp Maxwell FOPT interface at $r = r_{\rm tr}$ (Tonetto & Lugones 2020, Eqs. 2–3, 32–33, 41–42):
- **Slow conversion** ($[W]_-^+ = 0, [\Delta p]_-^+ = 0$):
  $$V_+ = \frac{\varepsilon_- + p}{\varepsilon_+ + p}V_- + \frac{\varepsilon_- - \varepsilon_+}{\varepsilon_+ + p}\frac{\Phi' e^{\nu-\lambda/2}}{\omega^2 r_{\rm tr}^2}W(r_{\rm tr}),$$
  driving the $\ell=2$ discontinuity $g$-mode ($\nu_g \propto \sqrt{\Delta\varepsilon/\varepsilon_{\rm tr}}$).
- **Rapid conversion** ($\Delta p(r_{\rm tr}) = 0$ with instantaneous phase equilibration): the buoyancy jump term vanishes identically (verified numerically: $0$ $g$-modes in $[80, 1400]\,\mathrm{Hz}$).

For smooth hadronic counterparts, we compute the frozen-composition adiabatic sound speed $c_{\rm ad}^2(r) = c_{\rm eq}^2(r) + \frac{n}{\varepsilon+P}[(\partial P/\partial n)_{x_p} - (dP/dn)_{\rm eq}]$ from our Module 1 $npe\mu$ Meta-Model ($S_0 = 32.5, L = 65, K_{\rm sym} = -100\,\mathrm{MeV}$) to obtain the competing hadronic composition $g_1$-mode. From the stitched eigenfunction $(W, V)$, we compute the dimensionless tidal overlap $Q_\alpha$, core-vs-envelope overlap cancellation $1 - |I_{\rm core}+I_{\rm env}|/(|I_{\rm core}|+|I_{\rm env}|)$, and stationary-phase resonant BNS inspiral phase shift per star (Lai 1994; Yu & Weinberg 2017):
$$\langle\xi|\xi\rangle = \int_0^R e^{(\lambda-\nu)/2}(\varepsilon+p)\!\left(\frac{e^\lambda W^2}{r^2} + \ell(\ell+1)V^2\right)dr, \qquad I_\alpha = \int_0^R e^{\nu/2}(\varepsilon+p)\!\left(\ell r^{\ell-1}W - \ell(\ell+1)r^\ell e^{\lambda/2}V\right)dr,$$
$$Q_\alpha = \frac{|I_\alpha|}{R^{\ell-2}\sqrt{M R^2 \langle\xi|\xi\rangle}}, \qquad \Delta\Phi_\alpha = -\frac{5\pi^2}{512}\frac{1}{q(1+q)}\frac{Q_\alpha^2}{C^5\bar{\omega}_\alpha^2}, \qquad \bar{\omega}_\alpha \equiv \omega_\alpha\sqrt{\frac{R^3}{M}}.$$

## Verification

All analytical identities, physical benchmarks, reviewer counterexamples, continuous-DE frontier optimizations, 5-seed Bayesian ensembles, and matched-barotrope oscillation spectra are independently executed and checked via programmatic assertions in `/workspace/submission/PC-002882/verify.py` (Python 3 stdlib, `numpy`, `scipy` only; deterministic; zero network access).

Key benchmark validations built into `verify.py`:
- **Exact thermodynamics:** $\max|P + \varepsilon - \mu_B n| = 2.27\times 10^{-13}\,\mathrm{MeV/fm}^3$, $dP/dn \ge 0$, $0 \le c_s^2 \le 1$.
- **Komoltsev–Kurkela pQCD benchmark (`2111.05350`, Table 1 CET-stiff $\to X=2$):** $(c_s^2)^{\min}_{\lim} = 0.2993$ (published $[0.30, 0.32]$).
- **Tidal Love number benchmarks:** Newtonian $n=1$ polytrope $k_2 = 0.25991$ (exact $(15-\pi^2)/(2\pi^2) = 0.25991$); batched vs exact single-star FOPT solver agrees to $0.014\%$ in $M$, $0.326\%$ in $R$, $1.287\%$ in $\Lambda$.
- **Theorems 1, 2 & 3:** Disk quadrature verifies exact area fractions $0.500, 0.500, 0.375, 0.125$ and $c_{s,\max}^2(0.2) = 0.6162$; finite differences verify Theorem 2 to $3.90\times 10^{-4}$ relative error in the first derivative and $0.059\%$ at the $\Delta=0$ maximum ($-6.201$ vs $-6.197$), and verify Theorem 3 $\max|d(\varepsilon-3P)/dn - \mu_B(1-3c_s^2)|/\mu_B = 4.82\times 10^{-5}$.
- **Reviewer Counterexamples & DE Convergence:** Exact single-star verification confirms `CE1` and `CE2` both pass all `Full2026` filters; continuous DE passes subset monotonicity across all 12 densities and 7 columns with pure 2-seed repeatability `RMS = 0.019, max = 0.035`.
- **Multi-seed IS & ESS convergence:** Smooth bounded IS passes exact normalization $\mathbb{E}_q[w_{\rm IS}] = 1.0022$; pooled $\mathrm{ESS}_{\rm stable} = 778.3$ (Headline) and $687.5$ (+HESS) with pooled standard error $\le 0.061\,n_0$ on $q_{16}, \mathrm{med}, q_{84}$.
- **Cowling oscillation benchmarks:** Incompressible $C \to 0$ limit converges to $\bar{\omega}_f = 1.4134$ (exact Cowling $\sqrt{2} = 1.4142$) and $Q_f = 0.6897$ (exact $\sqrt{3/(2\pi)} = 0.6910$); $\Delta\varepsilon \to 0$ scan across a $12\times$ range ($\Delta\varepsilon/\varepsilon_{\rm tr} = 0.023 \to 0.282$) verifies $\nu_g/\sqrt{\Delta\varepsilon/\varepsilon_{\rm tr}} = 1729.5\text{--}1790.4\,\mathrm{Hz}$ ($<3.5\%$ drift) and agrees with Zhao & Lattimer (2022) Eq. (35) to $<2.2\%$; rapid-conversion boundary condition yields exactly $0$ $g$-modes across all three FOPT pairs.

### Verbatim output of `python3 /workspace/submission/PC-002882/verify.py` (exit code `0`)

```text
================================================================================
SECTION 0: EXACT ANALYTIC THEOREMS (1-3) & CORE ENGINE BENCHMARKS
================================================================================
  [PASS] Gibbs-Duhem residual max|P+eps-mu*n| = 2.27e-13 MeV/fm^3
  [PASS] Komoltsev-Kurkela pQCD benchmark (CET-stiff, X=2): (c_s^2)^min_lim = 0.2993 (published [0.30, 0.32])
  [PASS] Newtonian n=1 polytrope k_2 = 0.25991 (exact = 0.25991)
  [PASS] Batched vs exact FOPT star: dM=0.014%, dR=0.326%, dLambda=1.287%
  [PASS] Theorem 1 (d_c <= 0.2 disk): max c_s^2 = 1/3 + 0.2*sqrt(2) = 0.6162 at Delta=Delta'=-0.1414;
         exact disk fractions: super-conformal(c_s^2>1/3)=0.500, Delta<0=0.500, sub-conformal=0.375, pQCD-wedge=0.125
  [PASS] Theorem 2 (p/p_free identity): max rel |d1_num - 9*Delta/(1-3*Delta)| = 3.90e-04;
         at Delta=0 crossing (c_s^2=0.689): d^2 ln(p/p_free)/d(ln mu)^2 = -6.201 vs exact -6.197 (rel err 0.059%, strict concave max!)
  [PASS] Theorem 3 (conformal bag-constant pinch): max |d(eps-3P)/dn - mu*(1-3*cs2)|/mu = 4.82e-05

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
SECTION 2A: CONVERGED CONTINUOUS FOPT FRONTIER, COUNTEREXAMPLES & HESS TEST
================================================================================

--- Table 2A.0: Exact Reproduction of Reviewer Conformal (c_s,QM^2 = 1/3) Counterexamples ---
  [PASS] CE1 (n_tr=2.2 n0, dn=0.20 n0): deps/eps_tr=0.104 | M_TOV=2.017 Msun (M_tr=1.366) | R14=11.92 km, L14=497, R20=11.76 km, R0.77=10.89 km | P15=5.89, P20=24.65, P25=55.3 MeV/fm^3
  [PASS] CE2 (n_tr=2.5 n0, dn=0.12 n0): deps/eps_tr=0.058 | M_TOV=2.212 Msun (M_tr=1.838) | R14=12.11 km, L14=513, R20=12.63 km, R0.77=11.28 km | P15=8.08, P20=24.41, P25=84.9 MeV/fm^3

--- Table 2A: Converged Continuous-DE Max Stable FOPT Jump Delta_eps/eps_tr (dn_tr/n0) ---
    (3-knot free-location hadronic EOS unless noted; pure 2-seed DE repeatability: RMS=0.019, max=0.035)
n_tr/n0 |     GW(c2<=1) |  +pQCD(c2<=1) | Full26(c2<=1) | Full26(1/3,3k) | Full26(1/3,2k) |   HESS1s(1/3) | F26+HIC30(1/3)
   1.50 |  1.872 (2.51) |  1.872 (2.51) |  0.897 (1.28) |   0.000 (0.00) |   0.000 (0.00) |  0.000 (0.00) |   0.000 (0.00)
   1.80 |  1.427 (2.27) |  1.427 (2.27) |  0.811 (1.34) |   0.000 (0.00) |   0.000 (0.00) |  0.000 (0.00) |   0.000 (0.00)
   2.00 |  1.186 (2.09) |  1.186 (2.09) |  0.627 (1.16) |   0.000 (0.00) |   0.000 (0.00) |  0.000 (0.00) |   0.000 (0.00)
   2.20 |  1.091 (2.05) |  1.091 (2.05) |  0.753 (1.41) |   0.177 (0.34) |   0.147 (0.28) |  0.177 (0.34) |   0.000 (0.00)
   2.50 |  1.051 (2.10) |  1.051 (2.10) |  1.037 (2.08) |   0.648 (1.30) |   0.331 (0.68) |  0.648 (1.30) |   0.000 (0.00)
   2.80 |  0.888 (1.96) |  0.888 (1.96) |  0.878 (1.94) |   0.640 (1.41) |   0.610 (1.36) |  0.640 (1.41) |   0.000 (0.00)
   3.00 |  0.814 (1.91) |  0.814 (1.91) |  0.814 (1.91) |   0.627 (1.46) |   0.601 (1.42) |  0.627 (1.46) |   0.000 (0.00)
   3.30 |  0.636 (1.60) |  0.636 (1.60) |  0.634 (1.60) |   0.626 (1.59) |   0.573 (1.47) |  0.626 (1.59) |   0.042 (0.11)
   3.60 |  0.611 (1.66) |  0.611 (1.66) |  0.608 (1.65) |   0.596 (1.60) |   0.565 (1.56) |  0.596 (1.60) |   0.396 (1.09)
   4.00 |  0.621 (1.84) |  0.621 (1.84) |  0.599 (1.78) |   0.599 (1.78) |   0.540 (1.64) |  0.599 (1.78) |   0.578 (1.67)
   4.50 |  0.608 (1.98) |  0.608 (1.98) |  0.565 (1.85) |   0.565 (1.85) |   0.492 (1.63) |  0.565 (1.85) |   0.551 (1.80)
   5.00 |  0.579 (2.05) |  0.579 (2.05) |  0.508 (1.82) |   0.508 (1.82) |   0.477 (1.74) |  0.477 (1.74) |   0.508 (1.82)

--- High-Precision Single-Star Verification of Key Conformal (c_s,QM^2 <= 1/3) Frontier Optima ---
  n_tr=2.2 n0: deps/eps_tr=0.177 (dn=0.34 n0, c_qm=0.333) | Exact M_TOV=2.015, R14=11.96 km, L14=512, R20=11.81 km, R0.77=10.94 km
  n_tr=2.5 n0: deps/eps_tr=0.648 (dn=1.30 n0, c_qm=0.289) | Exact M_TOV=2.035, R14=11.85 km, L14=475, R20=12.59 km, R0.77=10.85 km
  n_tr=3.0 n0: deps/eps_tr=0.627 (dn=1.46 n0, c_qm=0.308) | Exact M_TOV=2.055, R14=11.51 km, L14=351, R20=12.04 km, R0.77=10.87 km
  n_tr=4.0 n0: deps/eps_tr=0.599 (dn=1.78 n0, c_qm=0.250) | Exact M_TOV=2.032, R14=10.86 km, L14=222, R20=11.11 km, R0.77=10.60 km

--- Table 2A.2: Theorem 3 Conformal Pinch (Max M_TOV at c_s,QM^2 = 1/3, du >= 0.05 n0) ---
  [Full2026 (with HIC P20<=25.27)]
    n_tr=1.50 n0 (dn=0.24): Exact M_TOV=1.999 Msun | M_tr=0.53, R0.77=11.28 km, R14=12.06 km, L14=503 | P20=25.27, 4B_eff(2n0)=234.1 MeV/fm^3
    n_tr=1.60 n0 (dn=0.30): Exact M_TOV=2.004 Msun | M_tr=0.85, R0.77=11.27 km, R14=12.17 km, L14=568 | P20=25.14, 4B_eff(2n0)=235.2 MeV/fm^3
    n_tr=1.80 n0 (dn=0.19): Exact M_TOV=2.002 Msun | M_tr=0.94, R0.77=11.33 km, R14=12.18 km, L14=537 | P20=25.22, 4B_eff(2n0)=235.1 MeV/fm^3
    n_tr=2.00 n0 (dn=0.05): Exact M_TOV=1.973 Msun | M_tr=0.97, R0.77=11.40 km, R14=12.17 km, L14=536 | P20=25.26, 4B_eff(2n0)=235.3 MeV/fm^3
    n_tr=2.05 n0 (dn=0.05): Exact M_TOV=2.018 Msun | M_tr=1.08, R0.77=11.52 km, R14=12.22 km, L14=542 | P20=25.26, 4B_eff(2n0)=235.0 MeV/fm^3
    n_tr=2.10 n0 (dn=0.05): Exact M_TOV=2.075 Msun | M_tr=1.22, R0.77=11.02 km, R14=12.00 km, L14=517 | P20=24.78, 4B_eff(2n0)=234.4 MeV/fm^3
  [Causal+GW+pQCD+NICER (no HIC)]
    n_tr=1.50 n0 (dn=0.05): Exact M_TOV=2.073 Msun | M_tr=0.40, R0.77=11.52 km, R14=12.39 km, L14=579 | P20=31.61, 4B_eff(2n0)=216.7 MeV/fm^3
    n_tr=1.60 n0 (dn=0.06): Exact M_TOV=2.071 Msun | M_tr=0.56, R0.77=11.53 km, R14=12.39 km, L14=578 | P20=31.44, 4B_eff(2n0)=217.2 MeV/fm^3
    n_tr=1.80 n0 (dn=0.05): Exact M_TOV=2.080 Msun | M_tr=0.89, R0.77=11.33 km, R14=12.31 km, L14=579 | P20=32.00, 4B_eff(2n0)=214.9 MeV/fm^3
    n_tr=2.00 n0 (dn=0.05): Exact M_TOV=2.194 Msun | M_tr=1.39, R0.77=11.16 km, R14=12.25 km, L14=576 | P20=44.63, 4B_eff(2n0)=176.4 MeV/fm^3
    n_tr=2.05 n0 (dn=0.05): Exact M_TOV=2.198 Msun | M_tr=1.44, R0.77=10.86 km, R14=12.04 km, L14=554 | P20=39.29, 4B_eff(2n0)=190.8 MeV/fm^3
    n_tr=2.10 n0 (dn=0.05): Exact M_TOV=2.206 Msun | M_tr=1.51, R0.77=11.02 km, R14=12.10 km, L14=537 | P20=35.60, 4B_eff(2n0)=202.3 MeV/fm^3

--- Table 2A.3: Min c_s,QM^2 for Early-Onset Hybrid-Core HESS J1731-347 (M_tr < 0.77 Msun, 1-sigma R_0.77 <= 11.26 km) ---
  Full2026 + HESS(1s, core) at n_tr=1.4 n0: min c_s,QM^2=0.3430 (dn=0.34 n0, deps/eps=0.253) | Exact M_tr=0.508, R0.77=11.23 km, M_TOV=2.017, L14=495, P20=24.67
  Full2026 + HESS(1s, core) at n_tr=1.6 n0: min c_s,QM^2=0.3449 (dn=0.15 n0, deps/eps=0.097) | Exact M_tr=0.491, R0.77=11.18 km, M_TOV=2.019, L14=485, P20=24.48
  Full2026 + HESS(1s, core) at n_tr=1.8 n0: min c_s,QM^2=0.3476 (dn=0.12 n0, deps/eps=0.071) | Exact M_tr=0.760, R0.77=11.26 km, M_TOV=2.030, L14=491, P20=24.81
  No-HIC + HESS(1s, core) witness at n_tr=1.5 n0 (c_s,QM^2=1/3 EXACT, dn=0.15 n0, deps/eps=0.103): Exact M_tr=0.364, R0.77=11.06 km, M_TOV=2.012, R14=11.98 km, L14=492, P15=7.42, P20=26.40, pQCD=True

================================================================================
SECTIONS 2B & 3: CONVERGED MULTI-SEED 10-ABLATION BAYESIAN INFERENCE
================================================================================

Generated 57269 valid EOSs (M_tov >= 1.75 Msun) from 5 independent seeds x (4000 smooth + 9000 FOPT) = 20000 smooth + 45000 FOPT draws.
  [PASS] Smooth bounded IS normalization check: E_q[w_IS] = 1.0022 (exact = 1.0000)

--- Table 2B.0: Multi-Seed & Sample-Size Convergence of Stable-FOPT Onset n_tr/n0 (68% CI) ---
  [5_Full2026_XPSI_Headline]
    Seed 1 (202611,  9000 FOPT): ESS_st=149.8 | n_tr/n0 = 4.097 [2.916, 5.102]
    Seed 2 (202612,  9000 FOPT): ESS_st=160.4 | n_tr/n0 = 4.140 [3.193, 5.105]
    Seed 3 (202613,  9000 FOPT): ESS_st=162.2 | n_tr/n0 = 4.172 [3.094, 5.195]
    Seed 4 (202614,  9000 FOPT): ESS_st=148.2 | n_tr/n0 = 3.969 [2.904, 5.233]
    Seed 5 (202615,  9000 FOPT): ESS_st=163.9 | n_tr/n0 = 4.082 [3.163, 5.234]
    Cumul 1 seed(s) ( 9000 FOPT): ESS_st=149.8 | n_tr/n0 = 4.097 [2.916, 5.102]
    Cumul 2 seed(s) (18000 FOPT): ESS_st=306.9 | n_tr/n0 = 4.137 [3.092, 5.104]
    Cumul 3 seed(s) (27000 FOPT): ESS_st=468.1 | n_tr/n0 = 4.140 [3.092, 5.162]
    Cumul 5 seed(s) (45000 FOPT): ESS_st=778.3 | n_tr/n0 = 4.097 [3.065, 5.179]
    Per-seed scatter (mean +/- std) : med=4.092+/-0.077, q16=3.054+/-0.136, q84=5.174+/-0.066
    Pooled 45k SE (std/sqrt(5))    : med +/-0.035, q16 +/-0.061, q84 +/-0.029
  [8_Full2026+HESS1731]
    Seed 1 (202611,  9000 FOPT): ESS_st=130.1 | n_tr/n0 = 3.964 [2.913, 5.096]
    Seed 2 (202612,  9000 FOPT): ESS_st=144.3 | n_tr/n0 = 4.144 [3.193, 5.097]
    Seed 3 (202613,  9000 FOPT): ESS_st=142.6 | n_tr/n0 = 4.134 [3.094, 5.192]
    Seed 4 (202614,  9000 FOPT): ESS_st=127.6 | n_tr/n0 = 3.922 [2.907, 5.218]
    Seed 5 (202615,  9000 FOPT): ESS_st=152.7 | n_tr/n0 = 4.082 [3.163, 5.234]
    Cumul 1 seed(s) ( 9000 FOPT): ESS_st=130.1 | n_tr/n0 = 3.964 [2.913, 5.096]
    Cumul 2 seed(s) (18000 FOPT): ESS_st=269.7 | n_tr/n0 = 4.097 [3.042, 5.096]
    Cumul 3 seed(s) (27000 FOPT): ESS_st=411.2 | n_tr/n0 = 4.125 [3.079, 5.129]
    Cumul 5 seed(s) (45000 FOPT): ESS_st=687.5 | n_tr/n0 = 4.079 [3.054, 5.166]
    Per-seed scatter (mean +/- std) : med=4.049+/-0.101, q16=3.054+/-0.136, q84=5.167+/-0.067
    Pooled 45k SE (std/sqrt(5))    : med +/-0.045, q16 +/-0.061, q84 +/-0.030
  Paired HESS shift (+HESS - Head) across 5 seeds:
    Delta q16 = -0.000 +/- 0.002 (pooled SE=0.001)
    Delta med = -0.042 +/- 0.055 (pooled SE=0.025)
    Delta q84 = -0.007 +/- 0.006 (pooled SE=0.003)
  Smooth crossover 5-seed scatter (Headline, per 4000 smooth -> pooled 20000 SE):
    P(d_c<0.2)=72.5+/-2.3% (SE 1.0%) | P(C_gap)=31.4+/-4.4% (SE 2.0%) | P(C_str)=7.5+/-1.9% | med n_cross(C_gap)=4.86+/-0.17 n0

--- Table 2B & 3: Bulk EOS, Crossover Audit & FOPT Bayes Factors Across 10 Ablations (Pooled 65,000 Draws) ---

[1_Pre2024+ChEFT+pQCD8] (ESS_sm=1541, ESS_stable=980, ESS_destab=819)
  R14=11.92 [11.59,12.16] km | R20=11.89 | dR=+0.01 [-0.28,+0.31] | L14=448 | M_tov=2.23 | nc_tov=5.90 n0
  P15=8.42, P20=22.7, P30=88.5 MeV/fm^3 | n_peak=3.87 [2.82,5.31] n0 (cs2_max=0.75)
  CROSSOVER (M_TOV): P(gam<1.75)=95.1% | P(d_c<0.2)=73.8% | P(C_gapped)=34.5% | P(C_strict)= 8.7% | 2.0Msun: P(d_c<0.2)=10.3%, P(C_gap)= 5.8%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 75.5% (Delta<0: 65.8%, cs2>1/3: 56.8%) | P(Delta<0)=78.0% (BF=0.89)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.54 [3.68,5.65] | C_gapped: 4.67 [3.78,5.63] | C_strict: 4.77 [3.86,5.60]
  FOPT BFs vs smooth: stable=1.10, destab=1.44, twin=0.0041 | vs no_FOPT: stable=1.34, destab=1.75
    -> Stable FOPT: n_tr=3.86 [2.84,4.97] n0 (68%) | deps/eps_tr<0.35 (84%), <0.49 (97.5%) | dn/n_tr<0.27 (84%) | Destab n_tr=4.90 [3.75,6.00] n0

[2_Astro2026_XPSI_only] (ESS_sm=1623, ESS_stable=947, ESS_destab=656)
  R14=11.78 [11.42,12.06] km | R20=11.80 | dR=+0.07 [-0.25,+0.37] | L14=412 | M_tov=2.27 | nc_tov=5.93 n0
  P15=8.07, P20=20.8, P30=87.5 MeV/fm^3 | n_peak=4.00 [2.81,5.51] n0 (cs2_max=0.83)
  CROSSOVER (M_TOV): P(gam<1.75)=95.4% | P(d_c<0.2)=52.9% | P(C_gapped)=17.7% | P(C_strict)= 4.1% | 2.0Msun: P(d_c<0.2)= 6.3%, P(C_gap)= 3.2%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 83.7% (Delta<0: 77.2%, cs2>1/3: 66.7%) | P(Delta<0)=90.1% (BF=2.28)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.76 [3.83,5.78] | C_gapped: 4.79 [3.93,5.72] | C_strict: 4.87 [4.11,5.63]
  FOPT BFs vs smooth: stable=0.77, destab=0.74, twin=0.0004 | vs no_FOPT: stable=1.32, destab=1.28
    -> Stable FOPT: n_tr=3.93 [2.86,5.06] n0 (68%) | deps/eps_tr<0.34 (84%), <0.47 (97.5%) | dn/n_tr<0.25 (84%) | Destab n_tr=5.09 [3.99,6.17] n0

[3_Astro2026+HIC_only] (ESS_sm=1600, ESS_stable=957, ESS_destab=649)
  R14=11.79 [11.47,12.05] km | R20=11.79 | dR=+0.04 [-0.27,+0.33] | L14=414 | M_tov=2.26 | nc_tov=5.97 n0
  P15=8.14, P20=21.0, P30=86.0 MeV/fm^3 | n_peak=4.07 [2.86,5.58] n0 (cs2_max=0.83)
  CROSSOVER (M_TOV): P(gam<1.75)=95.3% | P(d_c<0.2)=53.0% | P(C_gapped)=17.8% | P(C_strict)= 4.1% | 2.0Msun: P(d_c<0.2)= 6.2%, P(C_gap)= 3.1%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 83.9% (Delta<0: 77.7%, cs2>1/3: 66.7%) | P(Delta<0)=90.3% (BF=2.34)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.82 [3.86,5.86] | C_gapped: 4.87 [3.97,5.78] | C_strict: 4.91 [4.16,5.71]
  FOPT BFs vs smooth: stable=0.77, destab=0.77, twin=0.0004 | vs no_FOPT: stable=1.26, destab=1.26
    -> Stable FOPT: n_tr=4.00 [2.91,5.11] n0 (68%) | deps/eps_tr<0.33 (84%), <0.47 (97.5%) | dn/n_tr<0.25 (84%) | Destab n_tr=5.13 [4.03,6.20] n0

[4_Astro2026+pQCD_only] (ESS_sm=1106, ESS_stable=768, ESS_destab=603)
  R14=11.76 [11.40,12.02] km | R20=11.72 | dR=-0.00 [-0.32,+0.30] | L14=404 | M_tov=2.21 | nc_tov=6.04 n0
  P15=8.08, P20=20.9, P30=83.8 MeV/fm^3 | n_peak=3.85 [2.81,5.32] n0 (cs2_max=0.77)
  CROSSOVER (M_TOV): P(gam<1.75)=95.7% | P(d_c<0.2)=73.1% | P(C_gapped)=31.8% | P(C_strict)= 7.7% | 2.0Msun: P(d_c<0.2)=10.6%, P(C_gap)= 5.2%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 78.1% (Delta<0: 69.7%, cs2>1/3: 58.3%) | P(Delta<0)=81.9% (BF=1.14)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.68 [3.78,5.76] | C_gapped: 4.78 [3.92,5.74] | C_strict: 4.87 [4.11,5.64]
  FOPT BFs vs smooth: stable=1.09, destab=1.30, twin=0.0004 | vs no_FOPT: stable=1.72, destab=2.05
    -> Stable FOPT: n_tr=4.05 [2.99,5.11] n0 (68%) | deps/eps_tr<0.34 (84%), <0.47 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.08 [3.94,6.16] n0

[5_Full2026_XPSI_Headline] (ESS_sm=1110, ESS_stable=778, ESS_destab=598)
  R14=11.77 [11.44,12.02] km | R20=11.72 | dR=-0.03 [-0.33,+0.27] | L14=408 | M_tov=2.21 | nc_tov=6.07 n0
  P15=8.14, P20=21.0, P30=82.7 MeV/fm^3 | n_peak=3.92 [2.88,5.37] n0 (cs2_max=0.77)
  CROSSOVER (M_TOV): P(gam<1.75)=95.7% | P(d_c<0.2)=72.6% | P(C_gapped)=31.5% | P(C_strict)= 7.6% | 2.0Msun: P(d_c<0.2)=10.2%, P(C_gap)= 5.0%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 78.7% (Delta<0: 70.7%, cs2>1/3: 58.6%) | P(Delta<0)=82.6% (BF=1.20)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.74 [3.80,5.80] | C_gapped: 4.87 [3.97,5.78] | C_strict: 4.92 [4.16,5.71]
  FOPT BFs vs smooth: stable=1.08, destab=1.33, twin=0.0004 | vs no_FOPT: stable=1.64, destab=2.01
    -> Stable FOPT: n_tr=4.10 [3.06,5.18] n0 (68%) | deps/eps_tr<0.34 (84%), <0.47 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.12 [4.02,6.19] n0

[6_Full2026_XPSI_pQCD_TOV] (ESS_sm=1602, ESS_stable=949, ESS_destab=644)
  R14=11.80 [11.47,12.05] km | R20=11.79 | dR=+0.03 [-0.28,+0.32] | L14=414 | M_tov=2.26 | nc_tov=5.99 n0
  P15=8.15, P20=21.1, P30=85.7 MeV/fm^3 | n_peak=4.05 [2.85,5.57] n0 (cs2_max=0.82)
  CROSSOVER (M_TOV): P(gam<1.75)=95.0% | P(d_c<0.2)=55.8% | P(C_gapped)=18.7% | P(C_strict)= 4.3% | 2.0Msun: P(d_c<0.2)= 6.5%, P(C_gap)= 3.2%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 83.9% (Delta<0: 77.7%, cs2>1/3: 66.7%) | P(Delta<0)=89.8% (BF=2.21)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.82 [3.86,5.86] | C_gapped: 4.87 [3.97,5.78] | C_strict: 4.91 [4.16,5.71]
  FOPT BFs vs smooth: stable=0.80, destab=0.80, twin=0.0004 | vs no_FOPT: stable=1.29, destab=1.30
    -> Stable FOPT: n_tr=4.02 [2.94,5.11] n0 (68%) | deps/eps_tr<0.33 (84%), <0.47 (97.5%) | dn/n_tr<0.25 (84%) | Destab n_tr=5.12 [4.03,6.19] n0

[7_Full2026_Maryland] (ESS_sm=1424, ESS_stable=911, ESS_destab=754)
  R14=11.93 [11.67,12.15] km | R20=11.90 | dR=-0.00 [-0.29,+0.30] | L14=451 | M_tov=2.23 | nc_tov=5.90 n0
  P15=8.48, P20=22.8, P30=88.4 MeV/fm^3 | n_peak=3.91 [2.84,5.32] n0 (cs2_max=0.75)
  CROSSOVER (M_TOV): P(gam<1.75)=95.1% | P(d_c<0.2)=73.7% | P(C_gapped)=34.4% | P(C_strict)= 8.6% | 2.0Msun: P(d_c<0.2)= 9.5%, P(C_gap)= 5.3%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 75.9% (Delta<0: 66.3%, cs2>1/3: 57.2%) | P(Delta<0)=78.4% (BF=0.91)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.55 [3.69,5.66] | C_gapped: 4.67 [3.80,5.63] | C_strict: 4.80 [3.86,5.61]
  FOPT BFs vs smooth: stable=1.11, destab=1.49, twin=0.0044 | vs no_FOPT: stable=1.30, destab=1.74
    -> Stable FOPT: n_tr=3.87 [2.86,4.98] n0 (68%) | deps/eps_tr<0.35 (84%), <0.49 (97.5%) | dn/n_tr<0.27 (84%) | Destab n_tr=4.90 [3.74,6.01] n0

[8_Full2026+HESS1731] (ESS_sm=970, ESS_stable=687, ESS_destab=525)
  R14=11.73 [11.39,11.98] km | R20=11.69 | dR=-0.01 [-0.32,+0.29] | L14=398 | M_tov=2.21 | nc_tov=6.07 n0
  P15=8.04, P20=20.5, P30=82.4 MeV/fm^3 | n_peak=3.86 [2.84,5.32] n0 (cs2_max=0.78)
  CROSSOVER (M_TOV): P(gam<1.75)=95.9% | P(d_c<0.2)=72.9% | P(C_gapped)=31.3% | P(C_strict)= 7.4% | 2.0Msun: P(d_c<0.2)=10.4%, P(C_gap)= 5.0%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 78.8% (Delta<0: 71.0%, cs2>1/3: 58.6%) | P(Delta<0)=83.0% (BF=1.23)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.73 [3.80,5.79] | C_gapped: 4.84 [3.97,5.78] | C_strict: 4.88 [4.12,5.70]
  FOPT BFs vs smooth: stable=1.10, destab=1.30, twin=0.0002 | vs no_FOPT: stable=1.80, destab=2.13
    -> Stable FOPT: n_tr=4.08 [3.05,5.17] n0 (68%) | deps/eps_tr<0.34 (84%), <0.47 (97.5%) | dn/n_tr<0.26 (84%) | Destab n_tr=5.12 [4.00,6.19] n0

[9_Full2026+BW_J0952] (ESS_sm=741, ESS_stable=483, ESS_destab=402)
  R14=11.80 [11.46,12.04] km | R20=11.83 | dR=+0.07 [-0.21,+0.35] | L14=414 | M_tov=2.26 | nc_tov=5.87 n0
  P15=8.12, P20=21.0, P30=88.4 MeV/fm^3 | n_peak=3.65 [2.73,5.03] n0 (cs2_max=0.80)
  CROSSOVER (M_TOV): P(gam<1.75)=97.1% | P(d_c<0.2)=73.4% | P(C_gapped)=29.1% | P(C_strict)= 5.8% | 2.0Msun: P(d_c<0.2)= 5.2%, P(C_gap)= 2.2%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 82.5% (Delta<0: 76.9%, cs2>1/3: 59.7%) | P(Delta<0)=87.8% (BF=1.81)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.60 [3.73,5.62] | C_gapped: 4.76 [3.97,5.63] | C_strict: 4.87 [4.12,5.61]
  FOPT BFs vs smooth: stable=0.98, destab=1.35, twin=0.0002 | vs no_FOPT: stable=1.46, destab=2.01
    -> Stable FOPT: n_tr=3.94 [3.02,5.01] n0 (68%) | deps/eps_tr<0.34 (84%), <0.45 (97.5%) | dn/n_tr<0.25 (84%) | Destab n_tr=4.94 [3.93,5.96] n0

[10_Full2026_HuthHIC] (ESS_sm=1363, ESS_stable=922, ESS_destab=714)
  R14=11.85 [11.57,12.07] km | R20=11.75 | dR=-0.07 [-0.36,+0.20] | L14=426 | M_tov=2.21 | nc_tov=6.07 n0
  P15=8.40, P20=22.0, P30=82.8 MeV/fm^3 | n_peak=4.06 [3.00,5.46] n0 (cs2_max=0.76)
  CROSSOVER (M_TOV): P(gam<1.75)=95.3% | P(d_c<0.2)=72.2% | P(C_gapped)=32.0% | P(C_strict)= 7.7% | 2.0Msun: P(d_c<0.2)= 9.7%, P(C_gap)= 4.9%
    -> Super-conformal FALSE POSITIVE share of d_c<0.2: 78.4% (Delta<0: 70.3%, cs2>1/3: 58.5%) | P(Delta<0)=82.1% (BF=1.16)
    -> Onset n_cross/n0 (68%): d_c<0.2: 4.77 [3.86,5.84] | C_gapped: 4.88 [4.00,5.79] | C_strict: 4.95 [4.22,5.74]
  FOPT BFs vs smooth: stable=1.01, destab=1.39, twin=0.0004 | vs no_FOPT: stable=1.28, destab=1.75
    -> Stable FOPT: n_tr=4.19 [3.17,5.23] n0 (68%) | deps/eps_tr<0.32 (84%), <0.47 (97.5%) | dn/n_tr<0.25 (84%) | Destab n_tr=5.20 [4.10,6.21] n0

================================================================================
SECTION 4: MATCHED-BAROTROPE DISCRIMINATORS & RELATIVISTIC ASTEROSEISMOLOGY
================================================================================

--- Benchmark A: Incompressible Cowling C -> 0 Convergence ---
  C=0.010: wbar_f=1.4061 (exact Cowling sqrt(2)=1.4142), Q_f=0.6781 (exact sqrt(3/2pi)=0.6910)
  C=0.001: wbar_f=1.4134 (exact Cowling sqrt(2)=1.4142), Q_f=0.6897 (exact sqrt(3/2pi)=0.6910)

--- Benchmark B: Delta_eps -> 0 Scaling of Discontinuity g-mode ---
  dn=0.05 n0 (deps/eps_tr=0.023): nu_g= 264.9 Hz | nu_g/sqrt(df)=1729.5 Hz | ZL-Eq.35= 259.4 Hz | Q_g=0.00005
  dn=0.15 n0 (deps/eps_tr=0.070): nu_g= 461.7 Hz | nu_g/sqrt(df)=1739.9 Hz | ZL-Eq.35= 453.9 Hz | Q_g=0.00003
  dn=0.35 n0 (deps/eps_tr=0.164): nu_g= 713.9 Hz | nu_g/sqrt(df)=1761.3 Hz | ZL-Eq.35= 705.9 Hz | Q_g=0.00028
  dn=0.60 n0 (deps/eps_tr=0.282): nu_g= 950.1 Hz | nu_g/sqrt(df)=1790.4 Hz | ZL-Eq.35= 941.4 Hz | Q_g=0.00147

--- Table 4: Four Viable Matched-Barotrope Pairs (All Passing 2026 Constraints) ---

[Pair0_EarlyFOPT]
  EOS A (n_tr=1.85n0, deps/eps_tr=0.416): M_TOV=2.181, R14=11.352 km, R20=11.449 km, dR=+0.097 km, L14=295.3, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.141, R14=11.317 km, R20=11.295 km, dR=-0.022 km, L14=284.3, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=11.37% | max|dR(1.2-2.0)|=0.154 km | max|dLam/Lam|=15.81% | Bauswein f_peak=3.391 kHz
  At M=1.40 Msun (R_A=11.366, R_B=11.329 km; L_A=295.6, L_B=289.1; full-GR f-mode diff=-9.1 Hz):
    HYB Slow-conv g-mode (r_tr/R=0.693): nu_g=1048.7 Hz (ZL-Eq.35=860.9 Hz), Q_g=0.00943 (cancel=96.8%), dPhi_g=-0.06279 rad/star (2*dPhi=-0.12557 rad BNS)
    HYB Rapid-conv check: 0 g-modes in [80, 1400] Hz [PASS]
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=182.5 Hz, Q_g1=0.00089, dPhi_g1=-0.01822 rad/star

[Pair1_MidFOPT]
  EOS A (n_tr=2.75n0, deps/eps_tr=0.236): M_TOV=2.170, R14=11.984 km, R20=11.692 km, dR=-0.292 km, L14=475.3, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.174, R14=12.022 km, R20=11.653 km, dR=-0.369 km, L14=487.0, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=6.00% | max|dR(1.2-2.0)|=0.039 km | max|dLam/Lam|=3.82% | Bauswein f_peak=3.001 kHz
  At M=1.85 Msun (R_A=11.945, R_B=11.916 km; L_A=65.9, L_B=64.4; full-GR f-mode diff=-7.8 Hz):
    HYB Slow-conv g-mode (r_tr/R=0.470): nu_g=892.9 Hz (ZL-Eq.35=892.1 Hz), Q_g=0.00079 (cancel=99.2%), dPhi_g=-0.00022 rad/star (2*dPhi=-0.00044 rad BNS)
    HYB Rapid-conv check: 0 g-modes in [80, 1400] Hz [PASS]
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=157.2 Hz, Q_g1=0.00080, dPhi_g1=-0.00720 rad/star

[Pair2_HighFOPT]
  EOS A (n_tr=3.00n0, deps/eps_tr=0.212): M_TOV=2.239, R14=11.982 km, R20=12.084 km, dR=+0.101 km, L14=471.2, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.290, R14=11.980 km, R20=12.260 km, dR=+0.281 km, L14=473.9, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=12.70% | max|dR(1.2-2.0)|=0.177 km | max|dLam/Lam|=14.84% | Bauswein f_peak=3.025 kHz
  At M=2.00 Msun (R_A=12.103, R_B=12.280 km; L_A=42.4, L_B=49.6; full-GR f-mode diff=+51.0 Hz):
    HYB Slow-conv g-mode (r_tr/R=0.389): nu_g=825.6 Hz (ZL-Eq.35=897.2 Hz), Q_g=0.00010 (cancel=99.8%), dPhi_g=-0.00000 rad/star (2*dPhi=-0.00001 rad BNS)
    HYB Rapid-conv check: 0 g-modes in [80, 1400] Hz [PASS]
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=148.7 Hz, Q_g1=0.00080, dPhi_g1=-0.00627 rad/star

[Pair3_Crossover]
  EOS A (smooth crossover): M_TOV=2.265, R14=11.863 km, R20=12.215 km, dR=+0.352 km, L14=445.7, P(pQCD)=1.00
  EOS B (Hadronic)  : M_TOV=2.338, R14=11.856 km, R20=12.141 km, dR=+0.285 km, L14=438.8, P(pQCD)=1.00
  Barotrope match   : RMS(dP/P)=6.94% | max|dR(1.2-2.0)|=0.073 km | max|dLam/Lam|=6.12% | Bauswein f_peak=3.084 kHz
  At M=2.00 Msun (R_A=12.232, R_B=12.159 km; L_A=49.3, L_B=46.4; full-GR f-mode diff=-19.5 Hz):
    TOV core (n_c=5.25n0 vs 5.58n0): XOV(Delta=+0.041, cs2=0.290, d_c=0.041 -> C_strict!) vs HAD(Delta=-0.074, cs2=0.543, d_c=0.155 -> d_c<0.2 FALSE POSITIVE!)
    Thermal post-merger discriminator (T=50 MeV, eps_th=40 MeV/fm^3): Gamma_th(HAD)=1.85 vs Gamma_th(QM)=1.33 -> Delta P_th = -20.7 MeV/fm^3 -> Delta f_peak ~ +150 to +250 Hz
    HAD Barotropic g-mode = 0 Hz | HAD npeu Composition g_1-mode: nu_g1=151.5 Hz, Q_g1=0.00065, dPhi_g1=-0.00398 rad/star

================================================================================
TIMING: Sec0=0.1s | Sec1=5.4s | Sec2A=124.4s | Sec2B+3=109.2s | Sec4=4.4s | TOTAL=243.3s
ALL PC-002882 CHECKS AND ASSERTIONS PASSED IN 243.3s.
================================================================================
```

## Sources

Every source listed below was directly downloaded from arXiv and inspected in full (HTML/LaTeX source and/or PDF figures). Secondary datasets and classic formulas referenced in the derivation (Danielewicz et al. 2002 SNM band, Constantinou et al. 2015 thermal identity, GW170817 Abbott et al. 2019, Doroshenko et al. 2022 HESS J1731-347, Romani et al. 2022 PSR J0952-0607, Hinderer 2008 / Damour–Nagar 2009 / Postnikov et al. 2010 tidal equations, Lai 1994 resonant phase shift, Raithel et al. 2019 / Blacker et al. 2024 thermal index) were verified via these opened primary sources:

1. **Sagun, Giangrandi, Dietrich, Ivanytskyi, Negreiros, & Providência (2023)**, *What is the nature of the HESS J1731-347 compact object?*, ApJ 958, 49, `arXiv:2306.12326`, https://arxiv.org/abs/2306.12326 (Sec. 1 — problem posed; HESS J1731-347 mass–radius measurements).
2. **Le Fèvre (2026)**, *Nuclear equation-of-state at high density and multi-messenger astronomy: contribution of heavy-ion collisions*, Eur. Phys. J. Spec. Top., DOI: `10.1140/epjs/s11734-026-02541-2`, `arXiv:2606.29588`, https://arxiv.org/abs/2606.29588 (Secs. 3.2, 5.2, 6.2–6.5, Eqs. 4 & 8 — restated as open; FOPI/ASY-EOS/Cozma/UrQMD HIC summary).
3. **Komoltsev & Kurkela (2022)**, *How perturbative QCD constrains the equation of state at neutron-star densities*, PRL 128, 202701, `arXiv:2111.05350`, https://arxiv.org/abs/2111.05350 (Table 1, Eqs. 3, 6–9, 12–14, 27–29, App. B).
4. **Gorda, Komoltsev, & Kurkela (2023)**, ApJ 950, 107, `arXiv:2204.11877`, https://arxiv.org/abs/2204.11877; **Komoltsev, Somasundaram, Gorda, Kurkela, Margueron, & Tews (2024)**, PRD 109, 094030, `arXiv:2312.14127`, https://arxiv.org/abs/2312.14127; **Komoltsev (2025)**, PhD Thesis, `arXiv:2506.06465`, https://arxiv.org/abs/2506.06465 (Ch. 3, Sec. 3.2.1, Table 3.3).
5. **Annala, Gorda, Hirvonen, Komoltsev, Kurkela, Nättilä, & Vuorinen (2023)**, *Strongly interacting matter exhibits deconfined behavior in massive neutron stars*, Nat. Commun. 14, 8451, `arXiv:2303.11356`, https://arxiv.org/abs/2303.11356 (Eqs. 2–3).
6. **Fujimoto, Fukushima, McLerran, & Praszałowicz (2022)**, *Trace anomaly as signature of conformality in neutron stars*, PRL 129, 252702, `arXiv:2207.06753`, https://arxiv.org/abs/2207.06753 (Eqs. 3–6).
7. **Brandes, Weise, & Kaiser (2023)**, PRD 108, 094014, `arXiv:2306.06218`, https://arxiv.org/abs/2306.06218; **Brandes & Weise (2024/2025)**, `arXiv:2312.11937`, https://arxiv.org/abs/2312.11937, and `arXiv:2412.05923`, https://arxiv.org/abs/2412.05923 (Eq. 7).
8. **Essick, Legred, Chatziioannou, Han, & Landry (2023)**, PRD 108, 043013, `arXiv:2305.07411`, https://arxiv.org/abs/2305.07411.
9. **Huth et al. (2022)**, *Constraining neutron-star matter with microscopic and macroscopic collisions*, Nature 606, 276, `arXiv:2107.06229`, https://arxiv.org/abs/2107.06229 (Eqs. 4–8, 11, Extended Data Fig. 2); **Sorensen et al. (2024)**, PPNP 134, 104080, `arXiv:2301.13253`, https://arxiv.org/abs/2301.13253; **Omana Kuttan et al. (2023)**, PRL 131, 202303, `arXiv:2211.11670`, https://arxiv.org/abs/2211.11670.
10. **2024–2026 NICER and $\chi$EFT datasets**: **Rutherford et al. (2024)**, `arXiv:2407.06790`, https://arxiv.org/abs/2407.06790 (Sec. 2.1); **Salmi et al. (2024)**, `arXiv:2406.14466`, https://arxiv.org/abs/2406.14466; **Dittmann et al. (2024)**, `arXiv:2406.14467`, https://arxiv.org/abs/2406.14467; **Choudhury et al. (2024)**, `arXiv:2407.06789`, https://arxiv.org/abs/2407.06789; **Mauviard et al. (2025)**, `arXiv:2506.14883`, https://arxiv.org/abs/2506.14883; **Miller, Dittmann, & Holt (2025, 2026)**, `arXiv:2512.08790`, https://arxiv.org/abs/2512.08790, and `arXiv:2609.00965`, https://arxiv.org/abs/2609.00965; **Kini et al. (2026)**, `arXiv:2602.23743`, https://arxiv.org/abs/2602.23743.
11. **Asteroseismology and post-merger signatures**: **Tonetto & Lugones (2020)**, PRD 101, 123029, `arXiv:2003.01259`, https://arxiv.org/abs/2003.01259 (Eqs. 2–3, 32–33, 41–42); **Zhao & Lattimer (2022)**, PRD 106, 123002, `arXiv:2204.03037`, https://arxiv.org/abs/2204.03037 (Eqs. 31, 35, Table II); **Bauswein et al. (2019)**, PRL 122, 061102, `arXiv:1809.01116`, https://arxiv.org/abs/1809.01116 (Eq. 1).

## Comparison with known results

**Earlier submissions in `OpenRSI-Foundation/physics-commons`:** Only **Issue #11727** (the prior version of this submission, 2026-12-28) exists for `PC-2882` / `PC-002882`. This revision corrects all three issues identified in Issue #11727 review (`CHANGES.md`): (1) reproduces both reviewer counterexamples at $n_{\rm tr} = 2.2, 2.5\,n_0$ and withdraws the false $n_{\rm tr} > 2.5\,n_0$ conformal no-go claim; (2) replaces the 9-template frontier scan with converged continuous DE (plus Theorem 3) and withdraws the unqualified HESS J1731-347 $c_{s,\rm QM}^2 > 1/3$ requirement; and (3) scales Bayesian inference to 5 independent seeds (65,000 EOSs, $\mathrm{ESS}_{\rm stable} = 778$), replacing the noisy $3.75\,[2.39, 5.00]\,n_0$ estimate and spurious HESS shift with the converged $4.10\,[3.06, 5.18]\,n_0$ (SE $\le 0.061\,n_0$) and zero statistically significant HESS shift.

| Aspect / Benchmark | Published Record | This Work (PC-002882, Revision 1) | Advance / Reconciliation |
|---|---|---|---|
| **Crossover diagnostic ($d_c < 0.2$ vs $\Delta < 0$)** | Annala et al. (2023): $P(d_c < 0.2) = 75\text{--}88\%$ at $M_{\rm TOV}$ ($11\%$ at $2.0\,M_\odot$, $50\%$ without pQCD). Brandes & Weise (2024/2025, no pQCD): $\mathcal{B}^{\Delta < 0}_{\Delta \ge 0} = 5.6$ ($10.9$ with BW). | Reproduces $P(d_c < 0.2) = 73.8\%$ (`1_Pre2024+pQCD8`, $10.3\%$ at $2.0\,M_\odot$; $52.9\%$ without pQCD) and $P(\Delta < 0) = 90.1\%$ ($\mathcal{B} = 2.28$) without pQCD. **Proves Theorems 1 & 2**; finds **75.5–83.9%** of $d_c < 0.2$ draws are super-conformal/$\Delta<0$ false positives; oriented $P(\mathcal{C}_{\rm gapped}) = 31.5\%$ (`18.7%` at $n_{\rm TOV}$), $P(\mathcal{C}_{\rm strict}) = 7.6\%$ (`4.3%`), $n_{\rm cross} = 4.87\;[3.97, 5.78]\,n_0$. | Mathematically and quantitatively resolves the apparent contradiction between Annala et al. (2023) and Brandes & Weise (2024/2025): both observe the same post-peak high-density behavior, with pQCD at $8\,n_0$ taming $\Delta < 0$ while most $d_c < 0.2$ trajectories remain super-conformal rather than pQCD-like. |
| **FOPT onset, jump, conformal threshold & Bayes factors** | Komoltsev (2025, Ch. 3, Table 3.3, pre-2025 astro, no HIC): $\mathcal{B}^{\rm destab}_{\rm noFOPT} = 1.5$ (marg. QCD) / $0.8$ (cons. QCD), $\mathcal{B}^{\rm stable} = 0.7 / 0.5$, $\mathcal{B}^{\rm twin} = 0.001$; stable FOPT at $3\text{--}4\,n_0$. Brandes et al. (2023): $\Delta n/n_{\rm tr} \lesssim 0.2$ (68%). | Converged 5-seed 2026 NICER (X-PSI & Maryland) + bridged HIC + pQCD: $\mathcal{B}_{\rm stable/smooth} = 1.08$ ($0.80$ at $n_{\rm TOV}$), $\mathcal{B}_{\rm destab/smooth} = 1.33$ ($0.80$ at $n_{\rm TOV}$), $\mathcal{B}_{\rm twin/smooth} = 0.0004$ ($0.0002\text{--}0.0044$ across ablations); stable $n_{\rm tr} = 4.10\;[3.06, 5.18]\,n_0$ (SE $\le 0.061\,n_0$), $\Delta\varepsilon/\varepsilon_{\rm tr} < 0.34$ (84%), $\Delta n/n_{\rm tr} < 0.26$ (84%). **Theorem 3 + converged DE frontier:** conformal ($c_{s,\rm QM}^2 \le 1/3$) onset threshold is $n_{\rm tr} \le 1.5\,n_0$ without HIC, $\approx 2.05\,n_0$ with bridged HIC at $2.0\,n_0$ ($\Delta\varepsilon/\varepsilon_{\rm tr} \le 0.177$ at $2.2\,n_0$, $0.648$ at $2.5\,n_0$), and $\ge 3.30\,n_0$ with HIC to $3.0\,n_0$. | Matches Komoltsev's rare twin-star Bayes factor ($\sim 10^{-3}$), extends inference to J0437 + J0614 + 6-yr J0030 + HIC + HESS J1731-347 with quantified MC scatter, quantifies X-PSI vs Maryland shifts ($R_{1.4} = 11.77$ vs $11.93\,\mathrm{km}$), and proves via Theorem 3 how the conformal FOPT threshold and HESS J1731-347 hybrid-core feasibility depend quantitatively on the HIC pressure anchor. |
| **HIC-to-NS thermal & isospin bridge** | Huth et al. (2022): rigid 1-parameter ASY-EOS power law, no muons, no thermal extraction error propagation; Le Fèvre (2026, Sec. 5.2) notes systematic ChEFT–HIC tension at $1.5\,n_0$. | Explicit baryon-conserving $N(m^*)+\Delta+\pi$ thermal budget ($\Gamma_{\rm th,eff}: 2.01 \to 1.40$) + independent $(K_{\rm sym}, Q_{\rm sym})$ + muons lowers HIC NS pressure from $9.36 \to 8.49\,\mathrm{MeV/fm}^3$ ($1.5\,n_0$) and $19.98 \to 18.09\,\mathrm{MeV/fm}^3$ ($2.0\,n_0$), attributing $50.8\text{--}66.4\%$ of variance on $1.5\text{--}3.0\,n_0$ to $(K_{\rm sym}, Q_{\rm sym})$. | Directly resolves the ChEFT–HIC tension at $1.5\,n_0$ and identifies high-density symmetry curvature $K_{\rm sym}$ (targeted by ASY-EOS II) as the dominant lever arm for tightening HIC constraints on $n_{\rm tr}$ and on the Theorem 3 conformal pinch. |
| **Matched-barotrope observational discriminators** | Zhao & Lattimer (2022): $\Omega_f(\Lambda)$ universal to $\lesssim 1\%$ even for hybrid stars; slab $g$-mode fit Eq. (35). Tonetto & Lugones (2020): slow vs rapid conversion boundary conditions. Bauswein et al. (2019): hadronic $f_{\rm peak}(\Lambda_{1.35})$ Eq. (1). | Constructs 4 viable 2026 matched pairs (`Pair0`–`Pair3`) and uncovers a **sharp resonant-phase dichotomy**: early strong FOPTs ($1.85\,n_0, r_{\rm tr}/R = 0.693$) yield $2\lvert\Delta\Phi_g\rvert = 0.126\,\mathrm{rad}$ (3G-detectable), whereas surviving late/weak FOPTs ($2.75\text{--}3.00\,n_0, r_{\rm tr}/R \le 0.47$) suffer **99.2–99.8% core-envelope overlap cancellation** ($2\lvert\Delta\Phi_g\rvert \le 4.4\times 10^{-4}\,\mathrm{rad}$, undetectable in inspiral). | Replaces generic "detect $g$-modes" prescriptions with an exact density-dependent roadmap: 3G inspiral $g$-modes probe early strong slow-conversion FOPTs ($n_{\rm tr} \lesssim 2.2\,n_0$), whereas surviving high-density FOPTs and smooth crossovers require post-merger $f_{\rm peak}$ / thermal $\Gamma_{\rm th}$ shifts and $\sigma(\Delta R) \lesssim 0.10\,\mathrm{km}$ high-mass radii. |
