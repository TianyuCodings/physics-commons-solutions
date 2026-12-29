# PC-229: Nonlinear SP/PP Re-Analysis of STAR Au+Au (FE 0.74–0.77σ, SE 2.0–2.7σ), Event-Shape Covariance-Leakage Theory, Self-Consistent Isobar Bounds, Post-Feb-2026 Global Limits, and Discovery Floors for the Chiral Magnetic Effect

## Result

No nonzero chiral magnetic effect (CME) signal has been established at discovery significance in relativistic heavy-ion collisions with background uncertainties controlled as of December 2026. By deriving five analytical and statistical results and auditing the 2017–2026 RHIC and LHC primary-source record (including the February 2026 ALICE Pb–Pb $\sqrt{s_{\rm NN}} = 5.02\text{ TeV}$ ESE + SP/PP results, arXiv:2602.22900, and the 2025 STAR BES-II ESS results, arXiv:2506.00275 / arXiv:2506.00278), we obtain:

1. **Nonlinear Spectator/Participant-Plane (SP/PP) Inversion & Complete STAR Au+Au 200 GeV Re-Analysis (Theorem 1):** Unifying finite true CME fraction $f_{\rm CME}^{\rm PP}$, two-particle nonflow $\epsilon_{\rm nf} = (v_2^*/v_2)^2 - 1$, three-particle nonflow $\xi_3$ (and its observable ratio $\eta_3 \equiv (\Delta C_3^{\rm nf}/V_2^{\rm nf})/(\Delta C_3^{\rm obs}/V_2^{\rm obs})$), asymmetric CME plane projection $\lambda_b \equiv b/a$, and flow-fluctuation/decorrelation background ratio $\rho_{\rm bkgd}$, we prove the exact algebraic cancellation $(1+\epsilon_{\rm nf})/(ab) = 1/(\lambda_b a^{*2})$ and closed-form inversion:
   $$f_{\rm CME}^{\rm PP} = \frac{R^*(1+\xi_3) - (1+\epsilon_{\rm nf})\rho_{\rm bkgd}}{\dfrac{1}{\lambda_b (a^*)^2} - (1+\epsilon_{\rm nf})\rho_{\rm bkgd} + R^*\xi_3} = \frac{R^* - \rho_{\rm bkgd}[1+\epsilon_{\rm nf}(1-\eta_3)]}{\left(\dfrac{1}{\lambda_b (a^*)^2(1+\epsilon_{\rm nf})} - \rho_{\rm bkgd}\right)[1+\epsilon_{\rm nf}(1-\eta_3)]}.$$
   Auditing Feng et al. (arXiv:2106.15595, Sec. V, Eqs. 21b & 22b, and Fig. 1e) shows that their nonflow bias evaluation used AMPT's $a^*_{\rm AMPT} \approx 0.770$ ($L_{\rm AMPT} = 1/a^{*2}-1 = 0.6866$), which is $1.87\text{–}2.24\times$ larger than STAR Au+Au 200 GeV data's measured $a^*_{\rm data} \approx 0.855$ in full-event (FE, $L_{\rm data}=0.3679$) and $0.870\text{–}0.875$ in sub-event (SE, $L_{\rm data}=0.3212\text{–}0.3061$, arXiv:2106.09243). Applying Theorem 1 with STAR's actual $a^*_{\rm data}$ and Feng et al.'s underlying $(\epsilon_{\rm nf}, \xi_3)$ produces an **opposite-sign split between FE and SE rather than a uniform reduction of STAR's hint**:
   - **Full-event (FE, $p_T = 0.2\text{–}2.0\text{ GeV}/c$):** where 2p nonflow exceeds HIJING 3p nonflow ($\epsilon_{\rm nf}=0.113 > \xi_3=0.083$), STAR's naive $+2.93\sigma$ hint ($+14.70\pm 5.02\%$) **drops** to $+8.29\pm 10.73\%$ ($+0.77\sigma$, FC 95% CL $[0.0, 29.3]\%$) at $\lambda_b=1$ or $+5.37\pm 7.25\%$ ($+0.74\sigma$, FC 95% CL $[0.0, 19.6]\%$) at $\lambda_b=0.88\pm 0.08$ (consistent with zero across $a^*_{\rm data}\in[0.840, 0.870]$, all $<1.1\sigma$).
   - **Sub-event (SE, $\Delta\eta=0.1$ and $\Delta\eta=0.3$):** where the rapidity gap suppresses 2p nonflow more strongly than HIJING's dijet 3p nonflow ($\epsilon_{\rm nf} < \xi_3$), the **same** inversion **raises** STAR's naive $+1.73\sigma$ ($+8.80\pm 5.10\%$) and $+1.13\sigma$ ($+6.30\pm 5.59\%$) measurements to **$+11.18\pm 5.20\%$ ($+2.15\sigma$, FC 95% CL $[2.6, 21.4]\%$)** and **$+10.77\pm 5.32\%$ ($+2.02\sigma$, FC 95% CL $[2.0, 21.2]\%$)** at $\lambda_b=0.88\pm 0.08$, or **$+16.89\pm 6.36\%$ ($+2.66\sigma$, FC 95% CL $[5.6, 29.4]\%$)** and **$+16.36\pm 6.70\%$ ($+2.44\sigma$, FC 95% CL $[4.8, 29.5]\%$)** at $\lambda_b=1.00$—with 95% CL intervals excluding zero in all four SE cases (and remaining $>2.0\sigma$ across $a^*_{\rm data}\in[0.855, 0.885]$).
   - This upward SE shift is driven entirely by the HIJING-modeled 3p nonflow input $\xi_3$ (setting $\xi_3=0$ yields $-0.20\sigma$ and $-0.13\sigma$ in SE at $\lambda_b=0.88$), and even at $2.0\text{–}2.7\sigma$ it remains short of $3\sigma$ evidence or $5\sigma$ discovery and still subject to unmeasured 3p nonflow and non-CME spectator-correlated backgrounds.

2. **Cauchy-Residue / Hoeffding U-Statistic & Instrumental-Variables Covariance-Leakage Theory of ESS vs ESE, with Toy-Model Illustration (Theorem 2):** We prove two exact contour-integral pair-projection identities (verified to $<1.4\times 10^{-16}$):
   $$\mathbb{E}_{\phi_j\sim\mathrm{Unif}}\!\left[e^{2i\phi_{ij}} \mid \phi_i, p_{T,i}, p_{T,j}\right] = \max\!\left(0,\,1 - \frac{p_{T,j}^2}{p_{T,i}^2}\right) e^{2i\phi_i}, \qquad \mathbb{E}_{\phi_i,\phi_j\sim\mathrm{Unif}}\!\left[e^{i(\phi_i+\phi_j-2\phi_{ij})} \mid p_{T,i}, p_{T,j}\right] = \frac{\min(p_{T,i}, p_{T,j})}{\max(p_{T,i}, p_{T,j})}.$$
   Consequently, the all-pairs event-shape vector $Q_{2,\rm pair}^{\rm ALL}$ collapses asymptotically via Hoeffding projection onto the $p_T$-weighted single-particle vector $(N-1)\sum_i w_1(p_{T,i})e^{2i\phi_i}$ with $w_1(p_T) = \int_0^{p_T}(1-p_T'^2/p_T^2)f(p_T')\,dp_T'$ (correlation $r=0.9419$ at $N=60$ and $0.9651$ at $N=100$). Within a zero-CME two-component model (primordial particles plus neutral 2-body flowing clusters), disjoint ESE obeys $I_{\rm ESE}^{(112)} = I_{\rm ESE}^{(132)} \equiv 0$, whereas POI/PPOI-based ESS ($\hat{v}_2$, $q_2^2$, and pair-$q_{2,\rm PPOI}^2$) obeys closed-form instrumental-variables (IV) residual intercepts (verified against 200,000-event synthetic two-component toy Monte Carlo simulations to $\lesssim 0.01$):
   $$\frac{I_{\rm pair\text{-}ESS}^{(112)}}{\Delta\gamma_{\rm bkgd}^{112}} = \frac{1}{1+R_{{\rm dyn},w}}\left(1 - \frac{2\,\bar{w}_d/\bar{w}_{\rm eff}}{\kappa_{\rm bg}^{112}}\right) + \mathcal{O}(v_2^2, N^{-1}), \qquad \frac{I_{\rm pair\text{-}ESS}^{(132)}}{\Delta\gamma_{\rm bkgd}^{132}} = \frac{1}{1+R_{{\rm dyn},w}}\left(1 - \frac{(\bar{w}_d/\bar{w}_{\rm eff})(1+\Delta\delta_3/\Delta\delta)}{\kappa_{\rm bg}^{132}}\right) + \mathcal{O}(v_2^2, N^{-1}).$$
   **Explicit scope limitation (toy-model illustration, not a resolution of STAR BES-II):** These formulas establish an exact covariance-leakage mechanism within the two-component flowing-cluster model and demonstrate that $\Delta\gamma_{\rm ESS}^{132}\approx 0$ is not a model-independent guarantee of zero bias in $\Delta\gamma_{\rm ESS}^{112}$ because the zero-crossing thresholds differ ($\kappa_{\rm crit}^{(112)} = 2\bar{w}_d/\bar{w}_{\rm eff} \neq \kappa_{\rm crit}^{(132)} = (\bar{w}_d/\bar{w}_{\rm eff})(1+\Delta\delta_3/\Delta\delta)$). However, Theorem 2 does **not** resolve the STAR BES-II ESS controversy (arXiv:2506.00278 vs arXiv:2407.14489) or quantitatively explain STAR's $[15.9\pm 2.7\pm 1.1]\%$ residual at 11.5–19.6 GeV: (i) the value $\kappa_{\rm bg}^{112}\approx 2.5$ reported in arXiv:2506.00278 (Eqs. 16–17) is extracted under the assumption that ESS removes all flow background, so using it to argue that ESS is biased background would be circular (under a pure-background null hypothesis $H_0$, the background coupling is instead the unsubtracted inclusive ratio $\kappa^{112}\equiv \Delta\gamma^{112}/(v_2\Delta\delta)$ of Eq. 15 / Fig. 13, which is also $\sim 2.3\text{–}3.6$ at 7.7–9.2 GeV where STAR's ESS residual is consistent with zero); (ii) the effective daughter-weight ratio $\bar{w}_d/\bar{w}_{\rm eff}$ and variance ratio $R_{{\rm dyn},w}$ are not measured in arXiv:2506.00278 and are assumed in parametric sweeps; and (iii) the numerical closures reported in `verify.py` (negative $-31.4\%$ in Toy Regime A, positive $+23.8\%$ in Toy Regime B, attenuated $+8.5\%$ in Toy Regime C) come from our own synthetic two-component toy Monte Carlo, not from running AMPT or EBE-AVFD, and omit multi-body decays, local charge conservation (LCC), and transverse momentum conservation (TMC).

3. **Nonlinear Self-Consistent STAR Isobar Re-Analysis (Theorem 3):** Auditing STAR's post-blind isobar analysis (arXiv:2310.13096 Table II), we confirm that the linearized baseline $Y_{\rm bkgd}$ agrees with the full nonlinear product to $\le 6\times 10^{-5}$, replace the approximate $1/v_2^*$ signal factor by the 3PC factor $1/[v_2^{\rm true}(1+\epsilon_{\rm nf})]$, quantify multi-domain CME multiplicity dilution $\Delta\gamma_{\rm CME}\propto B^2/N^p$ ($p=1$ relaxes the four 95% CL upper limits by $+32\%$ from $7.26\text{–}10.38\%$ to $9.71\text{–}13.71\%$ at $\delta B^2/B^2=15\%$, and $11.31\text{–}15.84\%$ at $\delta B^2/B^2=13\%$), and solve the **self-consistent ZDC–$C_{\rm 2p}$ CME feedback degeneracy**: at $f_{\rm CME}^{\rm Ru}=10\%$, ZDC plane enhancement ($\lambda_b a^2 \approx 0.395$) implies $f_{\rm CME}^{\rm ZDC}=21.9\%$ and shifts $Y_{\rm bkgd}$ by $-0.00264$ to $-0.00335$ (nearly $5\times$ STAR's ad-hoc $\pm 0.00053\text{–}0.00070$ systematic), relaxing the self-consistent 95% CL upper limits to $8.63\text{–}12.81\%$ ($p=0$) and $12.35\text{–}18.27\%$ ($p=1$).

4. **Post-Feb-2026 Unified Correlated Global Bounds (Theorem 4):**
   - **LHC Pb–Pb 5.02 TeV:** Auditing CMS (arXiv:1708.01602 Table III) yields $f_{\rm norm}=+1.18\pm 2.87\%$ ($<6.81\%$ at 95% CL, $\rho_{\rm sys}=0$), which shifts under exact $1/(1-p_{1,\rm MC})$ slope-attenuation to $<8.51\%$ ($\rm T_RENTo$, representative $p_{1,\rm MC}=0.20$) and $<9.72\%$ (MC Glauber, $p_{1,\rm MC}=0.30$)—and up to $<12.66\text{–}14.47\%$ if inter-bin systematics are correlated ($\rho_{\rm sys}\ge 0.5$). Combining the three model-independent 5.02 TeV datasets—ALICE Feb 2026 ESE (arXiv:2602.22900) + ALICE Feb 2026 SP/PP + CMS $p_1$-corrected ESE—yields **$f_{\rm CME}^{\rm PbPb} = (+2.23\pm 1.60)\%$ ($<5.37\%$ at 95% CL, $\chi^2/\text{ndf}=0.37/2$, $p=0.83$, $\rm T_RENTo$) and $(+2.48\pm 1.86)\%$ ($<6.13\%$ at 95% CL, $\chi^2/\text{ndf}=0.38/2$, $p=0.83$, MC Glauber)**. (ALICE 2020 mixed-harmonics, arXiv:2005.14640, is excluded from this GLS fit because its reported $+0.3\pm 2.9\%$ is statistical-only alongside a $\sim 7\%$ correlated systematic band giving published 15–18% 95% CL limits while excluding $\kappa_2\approx \kappa_3$ model uncertainty.)
   - **RHIC 200 GeV (Au+Au + Isobars):** Combining Theorem-1 STAR Au+Au SP/PP SE ($\Delta\eta=0.1$) + STAR Au+Au pair-invariant-mass ESE + STAR post-blind Isobar + STAR Isobar ZDC SP/PP across $R_{\rm Au/Ru} \equiv f_{\rm CME}^{\rm AuAu}/f_{\rm CME}^{\rm RuRu} \in [2, 5]$ yields mutual consistency ($\chi^2/\text{ndf}=1.72\text{–}2.24/3$, $p=0.52\text{–}0.63$) with $f_{\rm CME}^{\rm AuAu}(200\text{ GeV}) = (+8.03\text{ to }+8.44) \pm (3.80\text{ to }4.24)\%$ ($1.98\text{–}2.11\sigma$, FC 95% CL $[1.4, 16.7]\%$) using Group-3 FE isobar ($+7.13\text{ to }+7.75 \pm 4.01\text{–}4.28\%$, $1.78\text{–}1.81\sigma$, FC 95% CL $[0.0, 15.0\text{–}16.1]\%$ using Group-4 SE; $+9.39\text{ to }+10.24 \pm 4.10\text{–}4.66\%$, $2.19\text{–}2.29\sigma$, FC 95% CL $[2.5, 19.4]\%$ at $\lambda_b=1$).

5. **Cramér–Rao / Fisher Discovery Floors for STAR Run 23–25 and ALICE Run 3/4 (Theorem 5):** We prove **null-hypothesis decoupling**: uncertainties in $\lambda_b=b/a$ (SP/PP) and $p_{1,\rm MC}$ (ESE) vanish identically at $H_0: f_{\rm CME}=0$, affecting only extracted signal magnitude and not $5\sigma$ discovery. For STAR Run 23–25 ($10\times$ Au+Au, $\sigma_{\rm stat}=0.91\%$), current TPC-SE nonflow uncertainties impose a systematic floor $\sigma_{\rm nf}=3.03\text{–}3.22\%$, locking $5\sigma$ discovery to $f_{\rm CME}\ge 17.41\%$ ($Z_{\rm disc}=1.43\sigma$ at $5\%$, $2.86\sigma$ at $10\%$); $4\times$ nonflow suppression (iTPC + forward EPD) lowers the $5\sigma$ threshold to $7.11\%$, and $10\times$ suppression reaches $5.25\%$. For ALICE Run 3/4 ($20\times$ Pb–Pb), ESE reaches $\sigma_{\rm stat}=0.40\%$ ($5\sigma$ threshold $2.37\text{–}3.21\%$ for a $0.25\text{–}0.50\%$ systematic floor), whereas SP/PP remains stalled at $77.36\%$ unless Run-2 ZDC beam-optics systematics ($\sim 15.1\%$) are reduced to $\le 1\%$ (yielding $\sigma_{\rm tot}=3.52\%$, $95\%$ CL sensitivity $6.90\%$).

## Claim

improvement of the published record

## Which open part

PC-229 asks whether a nonzero component attributable to the CME can be identified in relativistic heavy-ion collisions with background uncertainties controlled. As restated as open in Sec. 4 of Li, Shou & Wang (Eur. Phys. J. Spec. Top. 2026, arXiv:2511.07358), key analytical and statistical bottlenecks preventing a conclusive answer are:
1. Nonlinear coupling of 2p/3p nonflow, $b\neq a$ plane decorrelation, and AMPT-vs-data $a^*$ differences in the SP/PP method—where prior nonflow assessments treated only linearized $f_{\rm CME}=0$ shifts using AMPT's $a^*$ rather than STAR data's $a^*$, leaving open how exact nonlinear inversion redistributes significance between full-event and sub-event measurements.
2. Lack of a closed-form analytical theory of pair-based Event-Shape Selection (ESS) self-correlations versus disjoint Event-Shape Engineering (ESE)—needed to understand the sign-changing behavior of zero-CME ESS intercepts across background models and the limitations of $\Delta\gamma^{132}_{\rm ESS}\approx 0$ as a null validator, even though full quantitative modeling of STAR BES-II data remains open pending independent measurements of daughter-weight ratios and non-cluster (LCC/TMC) correlations.
3. Missing 3PC signal-nonflow, $N^{-p}$ CME dilution, and self-consistent ZDC–$C_{\rm 2p}$ feedback corrections in the STAR post-blind isobar upper limits (arXiv:2308.16846 / arXiv:2310.13096).
4. Absence of a unified post-Feb-2026 correlated global likelihood combining ALICE Feb 2026 (arXiv:2602.22900) with $p_{1,\rm MC}$-corrected CMS and RHIC datasets, and absence of Fisher-information / Cramér–Rao background-control thresholds for STAR Run 23–25 and ALICE Run 3/4.

This work improves the published record across all four fronts while clearly delimiting what remains open experimentally: the existence of a percent-level CME signal at RHIC (including the HIJING-$\xi_3$-sensitive $2.0\text{–}2.7\sigma$ Au+Au SE SP/PP residual and the STAR BES-II ESS residual at 11.5–19.6 GeV) cannot yet be confirmed or excluded until data-driven 3p nonflow suppression, disjoint ESE measurements at BES-II energies, and Run 23–25 / Run 3–4 datasets meet the systematic thresholds quantified in Theorem 5.

## Derivation

### 1. Theorem 1 — Exact Algebraic Nonlinear SP/PP Inversion, Exact Cancellation, and STAR Au+Au 200 GeV Re-Analysis

Let $\Delta\gamma_{\rm true}\{\Psi_{\rm PP}\} = \Delta\gamma_{\rm bkgd}\{\Psi_{\rm PP}\} + \Delta\gamma_{\rm CME}\{\Psi_{\rm PP}\}$ with true CME fraction $f_{\rm CME}^{\rm PP} \equiv \Delta\gamma_{\rm CME}\{\Psi_{\rm PP}\} / \Delta\gamma_{\rm true}\{\Psi_{\rm PP}\}$, true elliptic flow $v_2 \equiv v_2\{\Psi_{\rm PP}\}$, and true spectator-to-participant flow ratio $a \equiv v_2\{\Psi_{\rm SP}\}/v_2\{\Psi_{\rm PP}\}$. Let the true CME projection satisfy $\Delta\gamma_{\rm CME}\{\Psi_{\rm PP}\} = b\,\Delta\gamma_{\rm CME}\{\Psi_{\rm SP}\}$ with asymmetry parameter $\lambda_b \equiv b/a$ (capturing final-state rescattering, neutron-vs-proton spectator decorrelation, and participant-proton magnetic field $B_{\rm part}$), and let the background flow-projection ratio satisfy $\Delta\gamma_{\rm bkgd}\{\Psi_{\rm SP}\}/v_2\{\Psi_{\rm SP}\} = \rho_{\rm bkgd}\,\Delta\gamma_{\rm bkgd}\{\Psi_{\rm PP}\}/v_2\{\Psi_{\rm PP}\}$ (capturing nonlinear cluster-flow response $v_{2,\rm cl}(v_2)$ and longitudinal event-plane decorrelation $r_2(\eta)$).

Because the spectator plane reconstructed in forward ZDCs ($|\eta|>6.3$) is separated by a large rapidity gap from midrapidity POIs, its short-range nonflow vanishes:
$$\frac{\Delta\gamma\{\Psi_{\rm SP}\}}{v_2\{\Psi_{\rm SP}\}} = \frac{\rho_{\rm bkgd}\,a\,\Delta\gamma_{\rm bkgd}\{\Psi_{\rm PP}\} + b^{-1}\Delta\gamma_{\rm CME}\{\Psi_{\rm PP}\}}{a\,v_2} = \frac{\Delta\gamma_{\rm true}\{\Psi_{\rm PP}\}}{v_2}\left[\rho_{\rm bkgd}(1 - f_{\rm CME}^{\rm PP}) + \frac{1}{ab}f_{\rm CME}^{\rm PP}\right].$$
In contrast, the midrapidity participant/event-plane 3-particle cumulant correlator $C_3^*\{\Psi_{\rm EP}\} = v_2\left[\Delta\gamma_{\rm bkgd}\{\Psi_{\rm PP}\}(1+\xi_3) + \Delta\gamma_{\rm CME}\{\Psi_{\rm PP}\}\right]$ and 2-particle cumulant $(v_2^*\{\Psi_{\rm EP}\})^2 = v_2^2(1+\epsilon_{\rm nf})$ contain charge-independent 2p nonflow $\epsilon_{\rm nf} = v_{2,\rm nf}^2/v_2^2$ and charge-dependent 3p nonflow $\xi_3 \equiv C_{3,\rm 3p}^*/C_{3,\rm 2p}^{\rm flow} = (\epsilon_3/\epsilon_2)/(N v_2^2)$. Since $\Delta\gamma^*\{\Psi_{\rm EP}\} = C_3^*\{\Psi_{\rm EP}\}/v_2^*\{\Psi_{\rm EP}\}$, we have:
$$\frac{\Delta\gamma^*\{\Psi_{\rm EP}\}}{v_2^*\{\Psi_{\rm EP}\}} = \frac{C_3^*\{\Psi_{\rm EP}\}}{(v_2^*\{\Psi_{\rm EP}\})^2} = \frac{\Delta\gamma_{\rm true}\{\Psi_{\rm PP}\}}{v_2(1+\epsilon_{\rm nf})}\left[(1+\xi_3)(1 - f_{\rm CME}^{\rm PP}) + f_{\rm CME}^{\rm PP}\right].$$
Taking the measured double ratio $R^* \equiv A^*/a^* = (\Delta\gamma\{\Psi_{\rm SP}\}/v_2\{\Psi_{\rm SP}\})/(\Delta\gamma^*\{\Psi_{\rm EP}\}/v_2^*\{\Psi_{\rm EP}\})$ gives:
$$R^* = (1+\epsilon_{\rm nf})\frac{\rho_{\rm bkgd}(1 - f_{\rm CME}^{\rm PP}) + (ab)^{-1} f_{\rm CME}^{\rm PP}}{(1+\xi_3)(1 - f_{\rm CME}^{\rm PP}) + f_{\rm CME}^{\rm PP}}.$$
Now substitute the measured flow ratio $a^* \equiv v_2\{\Psi_{\rm SP}\}/v_2^*\{\Psi_{\rm EP}\} = a/\sqrt{1+\epsilon_{\rm nf}}$, so $ab = \lambda_b a^2 = \lambda_b (a^*)^2(1+\epsilon_{\rm nf})$. The factor $(1+\epsilon_{\rm nf})$ cancels identically in the signal term:
$$\frac{1+\epsilon_{\rm nf}}{ab} = \frac{1}{\lambda_b (a^*)^2}.$$
Solving linearly for $f_{\rm CME}^{\rm PP}$ yields **Theorem 1a**:
$$f_{\rm CME}^{\rm PP} = \frac{R^*(1+\xi_3) - (1+\epsilon_{\rm nf})\rho_{\rm bkgd}}{\dfrac{1}{\lambda_b (a^*)^2} - (1+\epsilon_{\rm nf})\rho_{\rm bkgd} + R^*\xi_3}.$$

Alternatively, expressing 3p nonflow via the observable ratio $\eta_3 \equiv (\Delta C_3^{\rm nf}/V_2^{\rm nf})/(\Delta C_3^{\rm obs}/V_2^{\rm obs}) = \frac{C_{3,\rm 3p}^*/(\epsilon_{\rm nf} v_2^2)}{C_3^*\{\Psi_{\rm EP}\}/[v_2^2(1+\epsilon_{\rm nf})]}$ gives $C_{3,\rm 3p}^*/C_3^*\{\Psi_{\rm EP}\} = \frac{\epsilon_{\rm nf}}{1+\epsilon_{\rm nf}}\eta_3$, hence $v_2\Delta\gamma_{\rm true}\{\Psi_{\rm PP}\} = C_3^*\{\Psi_{\rm EP}\}\left[1 - \frac{\epsilon_{\rm nf}\eta_3}{1+\epsilon_{\rm nf}}\right] = C_3^*\{\Psi_{\rm EP}\}\frac{1+\epsilon_{\rm nf}(1-\eta_3)}{1+\epsilon_{\rm nf}}$. Dividing by $(v_2^*)^2 = v_2^2(1+\epsilon_{\rm nf})$ yields $\frac{\Delta\gamma^*\{\Psi_{\rm EP}\}}{v_2^*\{\Psi_{\rm EP}\}} = \frac{\Delta\gamma_{\rm true}\{\Psi_{\rm PP}\}}{v_2[1+\epsilon_{\rm nf}(1-\eta_3)]}$, whence $R^* = \left[\rho_{\rm bkgd}(1 - f_{\rm CME}^{\rm PP}) + \frac{f_{\rm CME}^{\rm PP}}{\lambda_b (a^*)^2(1+\epsilon_{\rm nf})}\right][1+\epsilon_{\rm nf}(1-\eta_3)]$ and **Theorem 1b**:
$$f_{\rm CME}^{\rm PP} = \frac{R^* - \rho_{\rm bkgd}[1+\epsilon_{\rm nf}(1-\eta_3)]}{\left(\dfrac{1}{\lambda_b (a^*)^2(1+\epsilon_{\rm nf})} - \rho_{\rm bkgd}\right)[1+\epsilon_{\rm nf}(1-\eta_3)]}.$$

**Corollaries and STAR Au+Au 200 GeV Re-Analysis:**
- *Centrality-scaling diagnostic:* Both $\epsilon_{\rm nf} = \kappa_{\rm 2p}/(N v_2^2)$ and $\xi_3 = \kappa_{\rm 3p}/(N v_2^2)$ scale as $(N v_2^2)^{-1}$, so the zero-CME double ratio obeys $R_0^* - 1 = \frac{(\kappa_{\rm 2p}-\kappa_{\rm 3p})/(N v_2^2)}{1 + \kappa_{\rm 3p}/(N v_2^2)}$ (for $\rho_{\rm bkgd}=1$), growing monotonically in peripheral collisions where $N v_2^2$ drops, in contrast to a mid-central CME peak.
- *AMPT vs data $a^*$ denominator mismatch in STAR Au+Au 200 GeV:* In arXiv:2106.15595 (Sec. V, Eqs. 21b & 22b, and Fig. 1e), Feng et al. computed $f_{\rm CME}^{\rm nf,0} = \left(\frac{1+\epsilon_{\rm nf}}{1+\xi_3}-1\right)/L_{\rm AMPT}$ explicitly taking $a^*$ from AMPT ($a^*_{\rm AMPT} \approx 0.770$ in 20–50%, $L_{\rm AMPT} = 0.6866$), whereas STAR's actual 20–50% Au+Au data (arXiv:2106.09243 Fig. 1c & Fig. 2a) measure $a^*_{\rm data} \approx 0.855$ in FE ($L_{\rm data}=0.3679$, $L_{\rm AMPT}/L_{\rm data}=1.87\times$) and $0.870\text{–}0.875$ in SE ($L_{\rm data}=0.3212\text{–}0.3061$, $2.14\text{–}2.24\times$). Reconstructing $(\epsilon_{\rm nf},\xi_3)$ from arXiv:2106.15595 Fig. 6 ($\epsilon_{\rm nf}=0.113\pm 0.029, \xi_3=0.083\pm 0.016$ in FE; $\epsilon_{\rm nf}=0.032\pm 0.012, \xi_3=0.062\pm 0.012$ in SE $\Delta\eta=0.1$; $\epsilon_{\rm nf}=0.022\pm 0.012, \xi_3=0.058\pm 0.012$ in SE $\Delta\eta=0.3$) and applying Theorem 1 with $a^*_{\rm data}$ yields a **bifurcated FE-vs-SE outcome**:
  - **FE ($p_T = 0.2\text{–}2.0\text{ GeV}/c$):** Because $\epsilon_{\rm nf} > \xi_3$, the zero-CME nonflow bias increases from $+4.06\%$ (AMPT $a^*$) to $+7.58\%$ (data $a^*$), lowering FE from $+14.70\pm 5.02\%$ ($+2.93\sigma$) to $+8.29\pm 10.73\%$ ($+0.77\sigma$, FC95 $[0.0, 29.3]\%$) at $\lambda_b=1$ or $+5.37\pm 7.25\%$ ($+0.74\sigma$, FC95 $[0.0, 19.6]\%$) at $\lambda_b=0.88\pm 0.08$ (arXiv:2501.02794), remaining $<1.1\sigma$ across $a^*_{\rm data}\in[0.840, 0.870]$.
  - **SE ($\Delta\eta=0.1$ and $\Delta\eta=0.3$):** Because the $\eta$ gap suppresses 2p nonflow far more than HIJING's dijet 3p nonflow ($\epsilon_{\rm nf} < \xi_3$), the zero-CME nonflow bias becomes more negative ($-4.05\% \to -8.66\%$ for $\Delta\eta=0.1$; $-4.92\% \to -11.03\%$ for $\Delta\eta=0.3$). Consequently, the same Theorem 1 inversion **raises** SE($\Delta\eta=0.1$) from $+8.80\pm 5.10\%$ ($+1.73\sigma$) to $+11.18\pm 5.20\%$ ($+2.15\sigma$, FC95 $[2.6, 21.4]\%$) at $\lambda_b=0.88\pm 0.08$ ($+16.89\pm 6.36\%$, $+2.66\sigma$, FC95 $[5.6, 29.4]\%$ at $\lambda_b=1$), and **raises** SE($\Delta\eta=0.3$) from $+6.30\pm 5.59\%$ ($+1.13\sigma$) to $+10.77\pm 5.32\%$ ($+2.02\sigma$, FC95 $[2.0, 21.2]\%$) at $\lambda_b=0.88\pm 0.08$ ($+16.36\pm 6.70\%$, $+2.44\sigma$, FC95 $[4.8, 29.5]\%$ at $\lambda_b=1$). Across $a^*_{\rm data}\in[0.855, 0.885]$, SE($\Delta\eta=0.1$) stays at $2.12\text{–}2.17\sigma$ ($\lambda_b=0.88$).
  - **Model-dependence check ($\xi_3 = 0$):** Crucially, if the unmeasured HIJING 3p nonflow $\xi_3$ is set to zero, Theorem 1 at $\lambda_b=0.88$ gives $-0.85\pm 4.31\%$ ($-0.20\sigma$) for SE($\Delta\eta=0.1$) and $-0.58\pm 4.58\%$ ($-0.13\sigma$) for SE($\Delta\eta=0.3$). Thus, the $2.0\text{–}2.7\sigma$ SE residual hinges directly on the validity of HIJING's dijet 3p nonflow estimate in Au+Au collisions and requires data-driven nonflow suppression to test conclusively.

---

### 2. Theorem 2 — Exact Cauchy-Residue / Hoeffding U-Statistic & Instrumental-Variables Theory of ESS vs ESE (and Toy-Model Illustration)

Consider a zero-CME two-component event model with true spectator/reaction plane $\Psi_{\rm SP}=0$ and event-by-event dynamical elliptic-flow scale $s$ (mean $\mu_s$, variance $\sigma_s^2$) containing $N_s$ uncorrelated primordial particles (half $+$, half $-$) with elliptic flow $v_{2,s} s$, and $K$ species of neutral opposite-sign 2-body clusters ($M_k$ clusters of species $k$, parent azimuth $\phi_c$ with elliptic flow $v_{2,k} s$, symmetric relative decay angles $\delta_\alpha = \phi_\alpha-\phi_c, \delta_\beta=\phi_\beta-\phi_c$, total multiplicity $N = N_s + 2\sum_k M_k$, $N_+ = N_- = N/2$). Define per-species moments $c_k^{(112)}=\langle\cos(\delta_\alpha+\delta_\beta)\rangle_k$, $c_k^{(132)}=\langle\cos(\delta_\alpha-3\delta_\beta)\rangle_k$, $d_k = \frac{1}{2}\langle\cos 2\delta_\alpha+\cos 2\delta_\beta\rangle_k$, $\delta_k^{(n)}=\langle\cos n(\delta_\alpha-\delta_\beta)\rangle_k$, and $\delta_{\rm 2p}=\frac{2}{N}\sum_k M_k \delta_k^{(2)}$. Exact expectations in this model are $\mathbb{E}[\hat{v}_2] = \mu_s v_{2,0}$, $\mathbb{E}[\hat{\Delta\gamma}^{(m)}] = \kappa_{\rm bg}^{(m)}\mathbb{E}[\hat{v}_2]\Delta\delta$ ($m\in\{112, 132\}$), where $\Delta\delta = \frac{1}{N_+N_-}\sum_k M_k \delta_k^{(1)}$.

For **any** scalar event classifier $S$ (disjoint forward $q_{2,\rm fwd}^2$ for ESE, $\hat{v}_2$ for ES, $q_2^2$ for 1p-ESS, or $q_{2,\rm PPOI}^2$ for pair-ESS), the linear-regression intercept of $\hat{\Delta\gamma}^{(m)}$ against $\hat{v}_2$ across $S$-selected classes is the exact instrumental-variables (IV) functional:
$$I_S^{(m)} = \mathbb{E}[\hat{\Delta\gamma}^{(m)}] - \frac{\mathrm{Cov}(\hat{\Delta\gamma}^{(m)}, S)}{\mathrm{Cov}(\hat{v}_2, S)}\,\mathbb{E}[\hat{v}_2].$$

**Case A — Disjoint ESE ($S = q_{2,\rm fwd}^2$ with zero nonflow to POIs):** Conditional on $s$, $S$ is independent of midrapidity statistical fluctuations, so $\mathrm{Cov}(\hat{\Delta\gamma}^{(m)}, S) = \mathrm{Cov}_{\rm dyn}(\mathbb{E}[\hat{\Delta\gamma}^{(m)}\mid s], S) = \kappa_{\rm bg}^{(m)}\Delta\delta\,\mathrm{Cov}_{\rm dyn}(v_{2,0} s, S) = \kappa_{\rm bg}^{(m)}\Delta\delta\,\mathrm{Cov}(\hat{v}_2, S)$, hence **$I_{\rm ESE}^{(112)} = I_{\rm ESE}^{(132)} \equiv 0$ identically** whenever $v_{2,k}\propto v_2^{\rm dyn}$ linearly. In the presence of a CME signal whose normalized slope vs $v_2$ is $p_{1,\rm MC} \equiv (\bar{v}_2/\bar{B}_{\rm eff})\,\partial \bar{B}_{\rm eff}/\partial v_2$, fitting $p_{1,\rm data} = f_{\rm CME} p_{1,\rm MC} + (1 - f_{\rm CME})$ implies that any $p_{1,\rm MC}=0$ estimator $f_{\rm norm} = 1 - p_{1,\rm data}$ underestimates both the signal and its uncertainty by the exact factor $(1 - p_{1,\rm MC})$: $f_{\rm CME}^{\rm true} = f_{\rm norm}/(1 - p_{1,\rm MC})$.

**Case B — Single-Particle ES ($S = \hat{v}_2$) and 1p-ESS ($S = q_2^2$):** By exact trigonometric product-to-sum identities, uncorrelated combinatorial pairs contribute zero statistical covariance to $\hat{\Delta\gamma}^{(m)}$ because $\langle\cos\phi\rangle = \langle\sin\phi\rangle = \langle\cos 3\phi\rangle = \langle\sin 3\phi\rangle = 0$ by $\phi\to\phi+\pi$ symmetry, whereas each correlated cluster contributes:
$$\mathbb{E}_{\rm stat}\!\left[\cos(\phi_\alpha+\phi_\beta)(\cos 2\phi_\alpha+\cos 2\phi_\beta)\right] = \langle\cos(\phi_\alpha-\phi_\beta)\rangle_k + \mathcal{O}(v_{4,k}),$$
$$\mathbb{E}_{\rm stat}\!\left[\tfrac{1}{2}(\cos(\phi_\alpha-3\phi_\beta)+\cos(\phi_\beta-3\phi_\alpha))(\cos 2\phi_\alpha+\cos 2\phi_\beta)\right] = \tfrac{1}{2}\left[\langle\cos(\phi_\alpha-\phi_\beta)\rangle_k + \langle\cos 3(\phi_\alpha-\phi_\beta)\rangle_k\right] + \mathcal{O}(v_{4,k}).$$
Therefore $\mathrm{Cov}_{\rm stat}(\hat{\Delta\gamma}^{112},\hat{v}_2) = \frac{\Delta\delta}{N} + \mathcal{O}(v_2^2/N)$, $\mathrm{Cov}_{\rm stat}(\hat{\Delta\gamma}^{132},\hat{v}_2) = \frac{\Delta\delta+\Delta\delta_3}{2N} + \mathcal{O}(v_2^2/N)$, and $\mathrm{Var}_{\rm stat}(\hat{v}_2) = \frac{1+\delta_{\rm 2p}}{2N} + \mathcal{O}(v_2^2/N)$. Writing $q_2^2 = N[(v_{2,0}s + \delta v)^2 + \delta s^2] = N v_{2,0}^2 s^2 + 2 N v_{2,0} s\,\delta v + N(\delta v^2 + \delta s^2)$ yields identical leading-order statistical slopes $\beta_{\rm stat}^{(112)} = \frac{2\Delta\delta}{1+\delta_{\rm 2p}}$ and $\beta_{\rm stat}^{(132)} = \frac{\Delta\delta+\Delta\delta_3}{1+\delta_{\rm 2p}}$, giving (with $R_{\rm dyn} \equiv \frac{2 N \sigma_{\rm dyn}^2}{1+\delta_{\rm 2p}}$):
$$\frac{I_{\rm 1p\text{-}ESS}^{(112)}}{\Delta\gamma_{\rm bkgd}^{112}} = \frac{1}{1+R_{\rm dyn}}\left(1 - \frac{2}{(1+\delta_{\rm 2p})\,\kappa_{\rm bg}^{112}}\right) + \mathcal{O}(v_2^2, N^{-1}), \qquad \frac{I_{\rm 1p\text{-}ESS}^{(132)}}{\Delta\gamma_{\rm bkgd}^{132}} = \frac{1}{1+R_{\rm dyn}}\left(1 - \frac{1 + \Delta\delta_3/\Delta\delta}{(1+\delta_{\rm 2p})\,\kappa_{\rm bg}^{132}}\right) + \mathcal{O}(v_2^2, N^{-1}).$$

**Case C — Exact Cauchy-Residue Lemmas & Hoeffding Collapse of Pair-$q_{2,\rm PPOI}^2$ ESS:**
For any pair $(i, j)$ with transverse momenta $(p_{T,i}, p_{T,j})$, $r \equiv p_{T,j}/p_{T,i}$, and relative azimuth $\Delta = \phi_j - \phi_i$, the momentum-sum pair azimuth satisfies $e^{2i(\phi_{ij}-\phi_i)} = \frac{(1+re^{i\Delta})^2}{|1+re^{i\Delta}|^2} = \frac{1+re^{i\Delta}}{1+re^{-i\Delta}}$. Setting $z = e^{i\Delta}$ around the unit circle $|z|=1$:
- **Lemma 1 (Single-Particle Projection):**
  $$\mathbb{E}_{\phi_j\sim\mathrm{Unif}}\!\left[e^{2i(\phi_{ij}-\phi_i)}\right] = \frac{1}{2\pi i}\oint_{|z|=1} \frac{1 + rz}{z + r}\,dz = \begin{cases} 1 - r^2, & r < 1 \text{ (pole at } z=-r \text{ inside } |z|=1\text{)}, \\ 0, & r \ge 1 \text{ (analytic inside } |z|=1\text{)}, \end{cases}$$
  so $\mathbb{E}_{\phi_j}[e^{2i\phi_{ij}} \mid \phi_i, p_{T,i}, p_{T,j}] = \max(0,\, 1 - p_{T,j}^2/p_{T,i}^2)\,e^{2i\phi_i}$.
- **Lemma 2 (Pair-Sum Combinatorial Self-Correlation):**
  $$\mathbb{E}_{\phi_i,\phi_j\sim\mathrm{Unif}}\!\left[e^{i(\phi_i+\phi_j-2\phi_{ij})}\right] = \frac{1}{2\pi i}\oint_{|z|=1} \frac{z + r}{z(1 + rz)}\,dz = \begin{cases} r, & r < 1 \text{ (pole at } z=0\text{)}, \\ r + (r^{-1}-r) = r^{-1}, & r > 1 \text{ (poles at } z=0, -r^{-1}\text{)}, \end{cases}$$
  equaling $\min(p_{T,i}, p_{T,j})/\max(p_{T,i}, p_{T,j}) \in (0, 1]$ identically (and collapsing to $2\phi_{ij} \equiv \phi_i+\phi_j\pmod{2\pi}$ at $p_{T,i}=p_{T,j}$).

Applying the Hoeffding U-statistic decomposition to the all-pairs (OS+SS) flow vector $Q_{2,\rm pair}^{\rm ALL} = \sum_{1\le i<j\le N} e^{2i\phi_{ij}}$ yields:
$$Q_{2,\rm pair}^{\rm ALL} = (N - 1)\sum_{i=1}^N w_1(p_{T,i})\,e^{2i\phi_i} + \sum_{k,r}\!\left(e^{2i\phi_{{\rm pair},r}} - w_1(p_{T,\alpha})e^{2i\phi_\alpha} - w_1(p_{T,\beta})e^{2i\phi_\beta}\right) + R_{\rm 2p}^{\rm uncorr},$$
where $w_1(p_T) = \int_0^{p_T}(1 - p_T'^2/p_T^2)f(p_T')\,dp_T'$ is strictly increasing in $p_T$. Because the single-particle Hoeffding projection scales as $\mathcal{O}(N^{3/2})$ in fluctuations ($\mathcal{O}(N^2 \bar{v}_{2,w})$ in flow), whereas $R_{\rm 2p}^{\rm uncorr}$ is $\mathcal{O}(N)$ and genuine clusters are $\mathcal{O}(\sqrt{N})$ ($\mathcal{O}(N v_2)$ in flow), $q_{2,\rm PPOI}^2$ collapses asymptotically at rate $1 - \mathcal{O}(1/N)$ onto the $p_T$-weighted single-particle vector $q_{2,w}^2 = \frac{1}{N}|\sum_i w_1(p_{T,i})e^{2i\phi_i}|^2$ (while the Lemma 2 combinatorial $\mathcal{O}(1)$ self-correlation cancels identically in $\Delta\gamma = \gamma_{\rm OS}-\gamma_{\rm SS}$ only when OS and SS pairs enter $Q_{2,\rm pair}$ symmetrically). Carrying out the exact covariance decomposition for $q_{2,w}^2$ within this two-component model (retaining exact $\mathcal{O}(v_2^2)$ and $\mathcal{O}(1/N)$ quadratic self-covariance terms verified in `verify.py`) yields the leading closed form:
$$\frac{I_{\rm pair\text{-}ESS}^{(112)}}{\Delta\gamma_{\rm bkgd}^{112}} = \frac{1}{1+R_{{\rm dyn},w}}\left(1 - \frac{2\,\bar{w}_d/\bar{w}_{\rm eff}}{\kappa_{\rm bg}^{112}}\right), \qquad \frac{I_{\rm pair\text{-}ESS}^{(132)}}{\Delta\gamma_{\rm bkgd}^{132}} = \frac{1}{1+R_{{\rm dyn},w}}\left(1 - \frac{(\bar{w}_d/\bar{w}_{\rm eff})(1+\Delta\delta_3/\Delta\delta)}{\kappa_{\rm bg}^{132}}\right),$$
where $\bar{w}_d$ is the pair-averaged $w_1(p_T)$ of correlated decay daughters and $\bar{w}_{\rm eff} = \langle w_1(p_T)\rangle + \frac{2}{N}\sum_k M_k \langle w_1(p_{T,\alpha})\cos 2(\phi_\alpha-\phi_\beta)\rangle_k$.

**Toy-Model Illustration, Parametric Sensitivity, and Non-Circularity Caveats:**
1. **Mechanism illustration (not a quantitative prediction for AMPT, EBE-AVFD, or STAR BES-II):** Within the two-component flowing-cluster model, the leading zero-CME pair-ESS intercept changes sign at $\kappa_{\rm crit}^{(112)} = 2\bar{w}_d/\bar{w}_{\rm eff}$:
   - *Negative-intercept regime ($\kappa_{\rm bg}^{112} < 2\bar{w}_d/\bar{w}_{\rm eff}$):* In our synthetic **Toy Regime A** ($N=120, M=20, \kappa^{112}=1.474, \bar{w}_d/\bar{w}_{\rm avg}=1.129$), zero-CME pair-ESS produces a negative intercept ($-31.35\pm 0.77\%$ in toy MC vs $-32.49\%$ analytical IV formula). This illustrates qualitatively how low-$\kappa$ backgrounds (such as AMPT, where pure-background $\kappa_{\rm bg}^{112}\approx 1.3$ is reported in arXiv:2506.00278 L619 and negative ESS intercepts are seen in arXiv:2407.14489) can undergo over-subtraction—though our numbers come from our toy MC, not from running AMPT.
   - *Zero-crossing & positive-intercept regimes ($\kappa_{\rm bg}^{112} \ge 2\bar{w}_d/\bar{w}_{\rm eff}$):* As shown in the parametric sensitivity table in `verify.py`, at $\kappa_{\rm bg}^{112}=2.4$, varying the unmeasured daughter-weight ratio $\bar{w}_d/\bar{w}_{\rm eff}$ from $1.0$ to $1.4$ shifts the leading zero-CME intercept from $+15.2\%$ through $0.0\%$ (at $\bar{w}_d/\bar{w}_{\rm eff}=1.2$) to $-15.2\%$ (at $R_{{\rm dyn},w}=0.1$). Similarly, our synthetic **Toy Regime B** ($N=120, \kappa^{112}=2.556, \bar{w}_d/\bar{w}_{\rm avg}=1.094$) yields a positive zero-CME intercept of $+23.75\pm 0.36\%$ (vs $+24.31\%$ analytical), while increasing multiplicity and daughter hardness in **Toy Regime C** ($N=300, \kappa^{112}=2.431, \bar{w}_d/\bar{w}_{\rm avg}=1.227$) attenuates the intercept to $+8.52\pm 0.27\%$ (vs $+8.91\%$ analytical).
2. **Why Theorem 2 does not prove STAR BES-II's residual is biased background:**
   - *Circularity of $\kappa_{\rm bg}^{112}\approx 2.5$ in arXiv:2506.00278 Eqs. (16)–(17):* STAR extracts $\kappa_{\rm bg}^{112} = (\Delta\gamma^{112} - \Delta\gamma_{\rm ESS}^{112})/[v_2(\Delta\delta + \Delta\gamma_{\rm ESS}^{112})] \approx 2.5$ by *assuming* that ESS removes all flow background; hence $\kappa_{\rm bg}^{112}\approx 2.5$ is not an independent input for testing whether $\Delta\gamma_{\rm ESS}^{112}$ is biased background. Under a pure-background null hypothesis $H_0$, the background coupling equals the unsubtracted inclusive ratio $\kappa^{112}\equiv \Delta\gamma^{112}/(v_2\Delta\delta)$ (arXiv:2506.00278 Eq. 15 / Fig. 13, which spans $\sim 2.3\text{–}3.6$ in 20–50% across 11.5–19.6 GeV, $\sim 2.45\text{–}2.75$ at 200 GeV, and also $\sim 1.8\text{–}3.4$ at 7.7–9.2 GeV where STAR's ESS residual is consistent with zero).
   - *Unmeasured microscopic inputs & omitted physics:* Neither $\bar{w}_d/\bar{w}_{\rm eff}$ nor $R_{{\rm dyn},w}$ is measured independently in arXiv:2506.00278, and real heavy-ion collisions include local charge conservation (LCC), transverse momentum conservation (TMC), multi-body decays, and rapidity/acceptance effects absent from a two-component neutral-cluster model.
3. **Limitation of $\Delta\gamma_{\rm ESS}^{132}\approx 0$ as a null validator:** Even within the simple two-component model, the zero-bias condition for $\Delta\gamma_{\rm ESS}^{132}$ is $\kappa_{\rm bg}^{132} = (\bar{w}_d/\bar{w}_{\rm eff})(1 + \Delta\delta_3/\Delta\delta)$, which differs structurally from $\kappa_{\rm bg}^{112} = 2\bar{w}_d/\bar{w}_{\rm eff}$. Consequently, observing $\Delta\gamma_{\rm ESS}^{132}$ consistent with zero (particularly given that $\Delta\gamma^{132}$ is smaller than $\Delta\gamma^{112}$ while carrying comparable statistical uncertainty, e.g., $12.1\times 10^{-4}$ at 19.6 GeV in arXiv:2506.00278) is not sufficient to guarantee zero covariance-leakage bias in $\Delta\gamma_{\rm ESS}^{112}$.

---

### 3. Theorem 3 — Nonlinear Self-Consistent STAR Isobar Re-Analysis

For the 3-particle cumulant isobar ratio $Y \equiv (\Delta\gamma^*/v_2^*)^{\rm Ru}/(\Delta\gamma^*/v_2^*)^{\rm Zr}$ (STAR PRC 110, 014905, 2024, arXiv:2310.13096):
1. **Nonlinear background product:** The full ratio of $\Delta\gamma_{\rm bkgd}/v_2^* = \frac{C_{\rm 2p}}{N}\frac{1+\xi_3}{1+\epsilon_{\rm nf}}$ is $Y_{\rm bkgd}^{\rm nl} = (1+\frac{\delta r}{r})\frac{1}{1+\delta\epsilon_{\rm nf}/(1+\epsilon_{\rm nf})}(1+t_3)$. Across all four STAR cumulant groups in Table II, $|Y_{\rm bkgd}^{\rm nl} - Y_{\rm bkgd}^{\rm lin}| \le 6\times 10^{-5}$, confirming negligible Taylor truncation error.
2. **3PC signal nonflow & $N^{-p}$ multiplicity dilution:** Because $C_{3,\rm CME} = \Delta\gamma_{\rm CME}^{\rm true}\,v_2^{\rm true}$, the cumulant observable $\Delta\gamma_{\rm CME}^*/v_2^* = C_{3,\rm CME}/(v_2^*)^2 = \Delta\gamma_{\rm CME}^{\rm true}/[v_2^{\rm true}(1+\epsilon_{\rm nf})]$ scales with $1/[v_2^{\rm true}(1+\epsilon_{\rm nf})]$, NOT $1/v_2^*$. Under multi-domain CME scaling $\Delta\gamma_{\rm CME}^{\rm true}\propto B^2/N^p$ ($p\in[0,1]$; $p=0$ in STAR `arXiv:2310.13096` Eq. 22, $p=1$ in KMW `arXiv:0711.0950` and ALICE `arXiv:2210.15383`), the signal-to-signal ratio is:
   $$R_{\rm sig}(p) = \frac{1 + \delta B^2/B^2}{(N^{\rm Ru}/N^{\rm Zr})^p}\cdot \frac{1+\epsilon_{\rm nf}^{\rm Zr}}{1+\epsilon_{\rm nf}^{\rm Ru}}\cdot \frac{v_2^{\rm true, Zr}}{v_2^{\rm true, Ru}},$$
   with $N^{\rm Ru}/N^{\rm Zr}=1.044$, $v_2^{\rm true, Ru}/v_2^{\rm true, Zr}=1.0215$, and exact algebraic inversion $f_{\rm CME}^{\rm Ru} = \frac{Y - Y_{\rm bkgd}}{Y(1 - Y_{\rm bkgd}/R_{\rm sig})}$. Increasing $p$ from $0$ to $1$ relaxes the 95% CL Feldman–Cousins bounds by $+32\%$ (from $7.26\text{–}10.38\%$ to $9.71\text{–}13.71\%$ at $\delta B^2/B^2=15\%$, and $11.31\text{–}15.84\%$ at $\delta B^2/B^2=13\%$).
3. **Self-consistent ZDC–$C_{\rm 2p}$ CME feedback:** STAR estimates $C_{\rm 2p}$ from the ZDC measurement $C_{\rm 2p}^{\rm meas} = C_{\rm 2p}^{\rm true}/(1 - f_{\rm CME}^{\rm ZDC})$, assigning a fixed $\pm 5\%$ systematic ($\pm 0.00053\text{–}0.00070$ on $Y_{\rm bkgd}$). However, by Theorem 1 the ZDC plane enhances CME by $1/(\lambda_b a^2)$:
   $$f_{\rm CME}^{\rm ZDC}(f_{\rm CME}^{\rm Ru}) = \frac{f_{\rm CME}^{\rm Ru}}{\lambda_b a^2 + (1-\lambda_b a^2)f_{\rm CME}^{\rm Ru}}.$$
   With isobar $\lambda_b = 0.65$ (arXiv:2301.12076) and $a\approx 0.78$ ($\lambda_b a^2 \approx 0.395$), a hypothesis $f_{\rm CME}^{\rm Ru}=10\%$ implies $f_{\rm CME}^{\rm ZDC}=21.9\%$, reducing $C_{\rm 2p}^{\rm true}$ by $21.9\%$ and shifting the 3p term $t_3(f_{\rm CME}^{\rm Ru}) = \left[1 + r_{Nv^2}(1 - f_{\rm CME}^{\rm ZDC})\right]^{-1} B_{\rm 3p}$ downward by $\Delta Y_{\rm bkgd} = -0.00264$ to $-0.00335$ (nearly $5\times$ STAR's ad-hoc systematic). Solving the self-consistent likelihood $Y_{\rm pred}(f_{\rm CME}^{\rm Ru}) = Y_{\rm bkgd}(f_{\rm CME}^{\rm Ru})/[1 - f_{\rm CME}^{\rm Ru}(1 - Y_{\rm bkgd}(f_{\rm CME}^{\rm Ru})/R_{\rm sig})]$ (removing the double-counted ad-hoc ZDC systematic) via monotone Feldman–Cousins inversion relaxes the 95% CL upper limits to $8.63\text{–}12.81\%$ ($p=0$) and $12.35\text{–}18.27\%$ ($p=1$).

---

### 4. Theorem 4 — Post-Feb-2026 Unified Correlated Global Likelihood & Bounds

- **LHC Pb–Pb 5.02 TeV:** From CMS Table III (arXiv:1708.01602, six centrality bins in 30–70%), forming the covariance matrix $C_{ij} = \sigma_{{\rm stat},i}^2\delta_{ij} + (1-\rho_{\rm sys})\sigma_{{\rm sys},i}^2\delta_{ij} + \rho_{\rm sys}\sigma_{{\rm sys},i}\sigma_{{\rm sys},j}$ reproduces CMS's published $<7\%$ bound at $\rho_{\rm sys}=0$ ($f_{\rm norm}=+1.18\pm 2.87\%$, FC95 $<6.81\%$). Applying exact $1/(1-p_{1,\rm MC})$ slope-attenuation (Theorem 2 Case A, with representative $p_{1,\rm MC}=0.20$ for $\rm T_RENTo$ and $0.30$ for MC Glauber inferred from ALICE arXiv:1709.04723 Fig. 5 and arXiv:2602.22900 Fig. 2 & uncertainty scaling) raises CMS to $<8.51\%$ ($\rm T_RENTo$) and $<9.72\%$ (Glauber), and up to $<12.66\text{–}14.47\%$ if $\rho_{\rm sys}\ge 0.5$. Combining the three independent model-independent 5.02 TeV datasets—ALICE Feb 2026 ESE ($+2.50\pm 1.80\%$ $\rm T_RENTo$ / $+2.80\pm 2.10\%$ Glauber), ALICE Feb 2026 SP/PP ($-9.60\pm 21.40\%$), and CMS $p_1$-corrected ESE—via inverse-variance GLS yields $f_{\rm CME}^{\rm PbPb} = (+2.23\pm 1.60)\%$ (FC95 $<5.37\%$, $\chi^2/2=0.37$, $p=0.83$, $\rm T_RENTo$) and $(+2.48\pm 1.86)\%$ (FC95 $<6.13\%$, $\chi^2/2=0.38$, $p=0.83$, Glauber). (ALICE 2020 mixed-harmonics, arXiv:2005.14640, is not included in the GLS combination because its reported $+0.3\pm 2.9\%$ uncertainty is statistical-only, with an additional $\sim 7\%$ correlated systematic band producing its published 15–18% 95% CL limit in 0–40% while excluding $\kappa_2\approx \kappa_3$ model uncertainty.)
- **RHIC 200 GeV (Au+Au + Isobars):** Combining Theorem-1 STAR Au+Au SP/PP SE ($\Delta\eta=0.1$), STAR Au+Au pair-invariant-mass ESE ($+2.0\pm 4.0\pm 5.0\%$, arXiv:2006.05035, including statistical correlation $\rho_{\rm stat}=0.30$ from overlapping 2011/14/16 runs), STAR post-blind Isobar (statistically independent), and STAR Isobar ZDC SP/PP ($+10.1\pm 12.5\%$, arXiv:2109.00131 Group-4) with physical scaling vector $\mathbf{k} = (1, 1, R_{\rm Au/Ru}^{-1}, R_{\rm Au/Ru}^{-1})^T$ over $R_{\rm Au/Ru}\in[2, 5]$ yields $\hat{f}_{\rm CME}^{\rm AuAu} = (\mathbf{k}^T C^{-1}\mathbf{k})^{-1}\mathbf{k}^T C^{-1}\mathbf{y} = (+8.03\text{ to }+8.44)\pm(3.80\text{ to }4.24)\%$ ($1.98\text{–}2.11\sigma$, FC95 $[1.4, 16.7]\%$, $\chi^2/3=1.72\text{–}2.24$, $p=0.52\text{–}0.63$) for Group-3 FE isobar ($p=1$, $\lambda_b=0.88$), $(+9.39\text{ to }+10.24)\pm(4.10\text{ to }4.66)\%$ ($2.19\text{–}2.29\sigma$, FC95 $[2.5, 19.4]\%$, $\chi^2/3=3.36\text{–}3.78$, $p=0.29\text{–}0.34$) at $\lambda_b=1$, and $(+7.13\text{ to }+7.75)\pm(4.01\text{ to }4.28)\%$ ($1.78\text{–}1.81\sigma$, FC95 $[0.0, 15.0\text{–}16.1]\%$) for Group-4 SE isobar ($\lambda_b=0.88$).
- **RHIC 27 GeV SP/PP (arXiv:2209.03467):** Converting STAR's measured $\mathcal{D}=A/a-1$ ($+1.1\pm 4.6\%$ forward EPD $\Psi_2$, $+6.9\pm 4.3\%$ midrapidity TPC $\Psi_2$) via $f_{\rm CME}=\mathcal{D}/(\lambda_b^{-1}a^{-2}-1)$ at representative $a=0.85, \lambda_b=0.88$ gives $+1.9\pm 8.0\%$ (FC95 $<17.7\%$) and $+12.0\pm 7.5\%$ (FC95 $<26.8\%$).

---

### 5. Theorem 5 — Cramér–Rao / Fisher Systematic Variance Floor & $5\sigma$ Discovery Conditions

Under the forward SP/PP model $R^*(f_{\rm CME}^{\rm PP}; \boldsymbol{\theta})$ with nuisance vector $\boldsymbol{\theta} = (\epsilon_{\rm nf}, \xi_3, \rho_{\rm bkgd}, \lambda_b)$, the exact Jacobian at the null hypothesis $H_0: f_{\rm CME}^{\rm PP}=0$ obeys:
$$\left.\frac{\partial R^*}{\partial \lambda_b}\right|_{f=0} \equiv 0, \qquad R^*_0 \equiv R^*(0) = \frac{(1+\epsilon_{\rm nf})\rho_{\rm bkgd}}{1+\xi_3}.$$
Likewise, in ESE, $p_{1,\rm data}(f_{\rm CME}) = 1 - f_{\rm CME}(1 - p_{1,\rm MC})$ obeys $\left.\frac{\partial p_{1,\rm data}}{\partial p_{1,\rm MC}}\right|_{f=0} \equiv 0$. Thus **signal-calibration uncertainties ($\sigma_{\lambda_b}$ in SP/PP and $\sigma_{p_{1,\rm MC}}$ in ESE) decouple identically from the $5\sigma$ rejection of $H_0$**, affecting only the extracted magnitude $f_{\rm CME}$. Conversely, the profile-Fisher discovery significance $Z_{\rm disc}(f_{\rm true}) = [R^*(f_{\rm true}) - R^*_0]/\sigma_0(R^*)$ is bounded from above even as $N_{\rm ev}\to\infty$ by the irreducible nonflow/decorrelation variance floor:
$$\sigma_{\rm floor}^2(R^*) = \frac{\sigma_{\epsilon_{\rm nf}}^2}{(1+\xi_3)^2} + \frac{(1+\epsilon_{\rm nf})^2\sigma_{\xi_3}^2}{(1+\xi_3)^4} + \frac{(1+\epsilon_{\rm nf})^2\sigma_{\rho_{\rm bkgd}}^2}{(1+\xi_3)^2} + \sigma_{{\rm exp},R^*}^2.$$
Evaluating this variance floor for STAR Run 23–25 ($10\times$ Au+Au, $\sigma_{\rm stat}(f)=0.91\%$) and ALICE Run 3/4 ($20\times$ Pb–Pb) yields the $5\sigma$ thresholds summarized in the Verification section below.

## Verification

The standalone Python script `verify.py` (using only Python 3 stdlib, `numpy`, and `scipy`, with zero network calls; runtime ~46 s under `python3 -W error`, zero warnings, exit code 0) independently verifies every theorem, identity, primary-source audit, toy-MC closure, parametric sensitivity grid, global likelihood, Feldman–Cousins bound, and discovery threshold:
1. **Theorem 1:** Checks both exact algebraic nonlinear SP/PP inversion identities ($\xi_3$ and $\eta_3$ forms) across 10,000 random trials (`max |err| <= 3.94e-13`), re-analyzes STAR Au+Au 200 GeV FE and SE data with $a^*_{\rm data}$ vs $a^*_{\rm AMPT}$ and $\lambda_b\in\{1.00, 0.88\pm 0.08\}$, checks the $\xi_3=0$ sensitivity of SE, and sweeps $a^*_{\rm data}$ for both FE ($[0.840, 0.870]$) and SE ($[0.855, 0.885]$).
2. **Theorem 2:** Verifies both exact Cauchy-residue pair-projection lemmas by 16,384-point quadrature (`max |err| <= 1.39e-16`), confirms the Hoeffding collapse of all-pairs $\mathcal{O}(N^2)$ $q_{2,\rm PPOI}^2$ onto $q_{2,\rm hoeff}^2$ ($r=0.9419$ at $N=60$, $0.9651$ at $N=100$), runs three independent 200,000-event zero-CME two-component toy Monte Carlo regimes (`Toy Regime A/B/C`) verifying the analytical IV formulas against both IV and 10-quantile-bin OLS fits, and tabulates the parametric sensitivity of the leading pair-ESS intercept across $(\kappa_{\rm bg}^{112}, \bar{w}_d/\bar{w}_{\rm eff}, R_{{\rm dyn},w})$.
3. **Theorem 3:** Checks nonlinear vs linearized $Y_{\rm bkgd}$ ($\max|\Delta|\le 6\times 10^{-5}$), computes 3PC signal-factor and $N^{-p}$ ($p\in\{0, 0.5, 1\}$) Feldman–Cousins 95% CL limits across all four STAR isobar cumulant groups, and solves the self-consistent ZDC–$C_{\rm 2p}$ feedback fixed point.
4. **Theorem 4:** Audits CMS Table III across $\rho_{\rm sys}\in\{0, 0.5, 1.0\}$ and $p_{1,\rm MC}\in\{0, 0.20, 0.30\}$, reproduces ALICE Feb 2026 published upper limits to $<0.1\%$, computes the post-Feb-2026 3-dataset LHC 5.02 TeV and 4-dataset RHIC 200 GeV global GLS fits and Feldman–Cousins 95% CL intervals, and converts STAR 27 GeV $\mathcal{D}$ bounds to $f_{\rm CME}$.
5. **Theorem 5:** Verifies exact null-hypothesis decoupling directly via finite-difference derivatives of the forward models $R^*(f; \lambda_b)$ and $p_{1,\rm data}(f; p_{1,\rm MC})$ at $f=0$ vs $f=10\%$, and evaluates $Z_{\rm disc}$ and $5\sigma$ thresholds for STAR Run 23–25 (three nonflow regimes) and ALICE Run 3/4 (ESE and SP/PP).

### Verbatim stdout of `python3 -W error verify.py` (executed offline from `/tmp`)

```text
========================================================================
THEOREM 1: NONLINEAR SP/PP INVERSION & STAR Au+Au 200 GeV RE-ANALYSIS
========================================================================
Identity 1a (xi3 form, 10,000 random trials)  max |err| = 1.282e-13  [PASS]
Identity 1b (eta3 form, 10,000 random trials) max |err| = 3.937e-13  [PASS]

STAR Au+Au 200 GeV (20-50%) SP/PP Re-Analysis (L_AMPT=0.6866 vs L_data):
  [FE 0.2-2.0] a*_data=0.855 (L_data=0.3679, L_AMPT/L_data=1.87x), enf=0.113+/-0.029, xi3=0.083+/-0.016
    Naive STAR         : +14.70 +/-  5.02% (+2.93 sigma)
    f_nf0 (AMPT vs dat):  +4.06% (pub +4.1%) vs  +7.58%
    Additive (AMPT a*) : +10.60 +/-  6.95% (+1.52 sigma)
    Thm1 (lam=1.00)    :  +8.29 +/- 10.73% (+0.77 sigma), FC95=[ 0.0, 29.3]%
    Thm1 (lam=0.88)    :  +5.37 +/-  7.25% (+0.74 sigma), FC95=[ 0.0, 19.6]%
    Thm1 (lam=0.88,xi3=0): -13.42 +/-  9.54% (-1.41 sigma)
  [SE deta=0.1] a*_data=0.870 (L_data=0.3212, L_AMPT/L_data=2.14x), enf=0.032+/-0.012, xi3=0.062+/-0.012
    Naive STAR         :  +8.80 +/-  5.10% (+1.73 sigma)
    f_nf0 (AMPT vs dat):  -4.05% (pub -4.0%) vs  -8.66%
    Additive (AMPT a*) : +12.80 +/-  5.77% (+2.22 sigma)
    Thm1 (lam=1.00)    : +16.89 +/-  6.36% (+2.66 sigma), FC95=[ 5.6, 29.4]%
    Thm1 (lam=0.88)    : +11.18 +/-  5.20% (+2.15 sigma), FC95=[ 2.6, 21.4]%
    Thm1 (lam=0.88,xi3=0):  -0.85 +/-  4.31% (-0.20 sigma)
  [SE deta=0.3] a*_data=0.875 (L_data=0.3061, L_AMPT/L_data=2.24x), enf=0.022+/-0.012, xi3=0.058+/-0.012
    Naive STAR         :  +6.30 +/-  5.59% (+1.13 sigma)
    f_nf0 (AMPT vs dat):  -4.92% (pub -5.0%) vs -11.03%
    Additive (AMPT a*) : +11.30 +/-  6.17% (+1.83 sigma)
    Thm1 (lam=1.00)    : +16.36 +/-  6.70% (+2.44 sigma), FC95=[ 4.8, 29.5]%
    Thm1 (lam=0.88)    : +10.77 +/-  5.32% (+2.02 sigma), FC95=[ 2.0, 21.2]%
    Thm1 (lam=0.88,xi3=0):  -0.58 +/-  4.58% (-0.13 sigma)
  FE significance sweep over a*_data in [0.840, 0.855, 0.870] (lam=0.88): [0.91, 0.74, 0.56] sigma (all < 1.1 sigma) [PASS]
  SE(deta=0.1) significance sweep over a*_data in [0.855, 0.870, 0.885] (lam=0.88): [2.17, 2.15, 2.12] sigma (all > 2.0 sigma) [PASS]

========================================================================
THEOREM 2: CAUCHY-RESIDUE / HOEFFDING & IV COVARIANCE-LEAKAGE THEORY
           (PLUS TWO-COMPONENT TOY-MODEL ILLUSTRATION)
========================================================================
Cauchy-Residue Lemma 1 (E[e^(2i phi_ij)] = max(0,1-r^2) e^(2i phi_i)): max |err| = 1.388e-16 [PASS]
Cauchy-Residue Lemma 2 (E[e^(i(a+b-2phi_ab))] = min(r, 1/r))         : max |err| = 1.241e-16 [PASS]
Hoeffding Collapse Check (ALL-pairs q2_PPOI^2 vs q2_hoeff^2, N= 60): corr = 0.9419 [PASS]
Hoeffding Collapse Check (ALL-pairs q2_PPOI^2 vs q2_hoeff^2, N=100): corr = 0.9651 [PASS]

Zero-CME Two-Component Toy-MC Closure (200,000 events each; IV and 10-quantile-bin OLS vs Exact IV Formula):

  [Toy Regime A (low-kappa, neg bias)] N=120, M=20, k112=1.474, k132=0.553, w_d/w_avg=1.129
    ESE (disjoint q2_fwd)  | I112: IV=+0.0672+/-0.1172, 10bin=+0.0655, Th=+0.0000 | I132: IV=+0.3406+/-0.1493, 10bin=+0.2906, Th=+0.0000
    v2_hat (ES)            | I112: IV=-0.2001+/-0.0044, 10bin=-0.2009, Th=-0.1990 | I132: IV=-0.8301+/-0.0108, 10bin=-0.8298, Th=-0.8108
    q2^2 (1p-ESS)          | I112: IV=-0.1881+/-0.0061, 10bin=-0.1924, Th=-0.1934 | I132: IV=-0.8203+/-0.0140, 10bin=-0.8239, Th=-0.8171
    q2_hoeff^2 (pair-ESS)  | I112: IV=-0.3135+/-0.0077, 10bin=-0.3141, Th=-0.3249 | I132: IV=-1.0164+/-0.0207, 10bin=-1.0116, Th=-1.0218

  [Toy Regime B (high-kappa, low-N, pos)] N=120, M=20, k112=2.556, k132=0.830, w_d/w_avg=1.094
    ESE (disjoint q2_fwd)  | I112: IV=-0.0005+/-0.0373, 10bin=+0.0047, Th=+0.0000 | I132: IV=-0.0136+/-0.1103, 10bin=-0.0257, Th=+0.0000
    v2_hat (ES)            | I112: IV=+0.2863+/-0.0024, 10bin=+0.2857, Th=+0.2875 | I132: IV=-0.1978+/-0.0097, 10bin=-0.1983, Th=-0.1881
    q2^2 (1p-ESS)          | I112: IV=+0.2970+/-0.0027, 10bin=+0.2948, Th=+0.2972 | I132: IV=-0.1967+/-0.0100, 10bin=-0.1988, Th=-0.1911
    q2_hoeff^2 (pair-ESS)  | I112: IV=+0.2375+/-0.0036, 10bin=+0.2373, Th=+0.2431 | I132: IV=-0.2830+/-0.0150, 10bin=-0.2886, Th=-0.2869

  [Toy Regime C (high-kappa, high-N, atten)] N=300, M=50, k112=2.431, k132=0.789, w_d/w_avg=1.227
    ESE (disjoint q2_fwd)  | I112: IV=+0.0098+/-0.0088, 10bin=+0.0093, Th=+0.0000 | I132: IV=+0.0004+/-0.0162, 10bin=-0.0016, Th=+0.0000
    v2_hat (ES)            | I112: IV=+0.1835+/-0.0018, 10bin=+0.1826, Th=+0.1822 | I132: IV=-0.1718+/-0.0081, 10bin=-0.1736, Th=-0.1720
    q2^2 (1p-ESS)          | I112: IV=+0.1854+/-0.0021, 10bin=+0.1826, Th=+0.1859 | I132: IV=-0.1700+/-0.0077, 10bin=-0.1726, Th=-0.1699
    q2_hoeff^2 (pair-ESS)  | I112: IV=+0.0852+/-0.0027, 10bin=+0.0805, Th=+0.0891 | I132: IV=-0.3392+/-0.0075, 10bin=-0.3426, Th=-0.3362

Parametric Sensitivity of Leading Zero-CME Pair-ESS Intercept I_112/Dg_bkgd = (1 - 2*(w_d/w_eff)/k112)/(1 + R_dyn_w):
  k112_bg | w_d/w_eff | R_dyn_w=0.1 | R_dyn_w=0.5 | R_dyn_w=1.5
      1.3 |       1.0 |      -49.0% |      -35.9% |      -21.5%
      1.3 |       1.2 |      -76.9% |      -56.4% |      -33.8%
      2.4 |       1.0 |      +15.2% |      +11.1% |       +6.7%
      2.4 |       1.2 |       +0.0% |       +0.0% |       +0.0%
      2.4 |       1.4 |      -15.2% |      -11.1% |       -6.7%
      3.0 |       1.0 |      +30.3% |      +22.2% |      +13.3%
      3.0 |       1.2 |      +18.2% |      +13.3% |       +8.0%
      3.0 |       1.5 |       +0.0% |       +0.0% |       +0.0%

========================================================================
THEOREM 3: NONLINEAR SELF-CONSISTENT STAR ISOBAR RE-ANALYSIS
========================================================================
Exact nonlinear product Y_bkgd vs Table II linear sum: max |diff| = 0.00006 [PASS]

95% CL Feldman-Cousins Upper Limits on f_CME^Ru (exact 3PC signal factor):
  Method      |    Pub | p=0 (dB2=15%) | p=0.5 (15%) | p=1 (15%) | p=1 (13%)
  Group-2 FE  |  11.5% |        10.38% |      11.79% |    13.71% |    15.84%
  Group-3 FE  |  10.3% |         9.14% |      10.39% |    12.08% |    13.96%
  Group-2 SE  |   8.3% |         7.26% |       8.29% |     9.71% |    11.31%
  Group-4 SE  |   9.8% |         8.61% |       9.81% |    11.44% |    13.27%

Self-Consistent ZDC-C2p CME Feedback Solution (isobar lam_b*a^2 = 0.395, dB2/B2 = 15%):
  Group-2 FE: f_ZDC(10%)=21.9%, dY_bkgd(10%)=-0.00335 (vs ad-hoc +/-0.00070) | SC UL95: p=0 -> 12.81%, p=1 -> 18.27%
  Group-3 FE: f_ZDC(10%)=21.9%, dY_bkgd(10%)=-0.00335 (vs ad-hoc +/-0.00070) | SC UL95: p=0 -> 11.46%, p=1 -> 16.36%
  Group-2 SE: f_ZDC(10%)=21.9%, dY_bkgd(10%)=-0.00264 (vs ad-hoc +/-0.00053) | SC UL95: p=0 ->  8.63%, p=1 -> 12.35%
  Group-4 SE: f_ZDC(10%)=21.9%, dY_bkgd(10%)=-0.00305 (vs ad-hoc +/-0.00060) | SC UL95: p=0 ->  9.80%, p=1 -> 14.04%

========================================================================
THEOREM 4: POST-FEB-2026 CORRELATED GLOBAL LIKELIHOOD (LHC & RHIC)
========================================================================
CMS 1708.01602 (Pb-Pb 5.02 TeV, 30-70%) 6-bin audit:
  rho_sys=0.0: f_norm=+1.18+/-2.87% | FC95(p1=0)=6.81% | (p1=0.20 TRENTo)=8.51% | (p1=0.30 Glauber)=9.72%
  rho_sys=0.5: f_norm=+1.04+/-4.63% | FC95(p1=0)=10.12% | (p1=0.20 TRENTo)=12.65% | (p1=0.30 Glauber)=14.46%
  rho_sys=1.0: f_norm=+0.59+/-4.87% | FC95(p1=0)=10.13% | (p1=0.20 TRENTo)=12.66% | (p1=0.30 Glauber)=14.47%

ALICE Feb 2026 (2602.22900) FC95 verification: Glauber=6.92% (pub 7%), TRENTo=6.03% (pub 6%), SP/PP=32.91% (pub 33%) [PASS]

Post-Feb-2026 Combined LHC 5.02 TeV Joint Likelihood (ALICE26 ESE + ALICE26 SP/PP + CMS p1-corr ESE):
  TRENTo (p1=0.20)   | 3-data: +2.23+/-1.60% (chi2/2=0.37, p=0.83), FC95<5.37%
  Glauber (p1=0.30)  | 3-data: +2.48+/-1.86% (chi2/2=0.38, p=0.83), FC95<6.13%

RHIC 200 GeV Cross-System Global Fit (Au+Au SP/PP SE + Au+Au InvMass + Isobar + Isobar ZDC):
  [lam_b=0.88, p=1, G3 FE]
    R_Au/Ru=2.0: f_Au=+8.03+/-3.80% (+2.11 sig), FC95=[ 1.7, 15.5]%, chi2/3=1.72 (p=0.63)
    R_Au/Ru=3.0: f_Au=+8.41+/-4.08% (+2.06 sig), FC95=[ 1.7, 16.4]%, chi2/3=1.91 (p=0.59)
    R_Au/Ru=4.0: f_Au=+8.44+/-4.19% (+2.02 sig), FC95=[ 1.6, 16.6]%, chi2/3=2.10 (p=0.55)
    R_Au/Ru=5.0: f_Au=+8.40+/-4.24% (+1.98 sig), FC95=[ 1.4, 16.7]%, chi2/3=2.24 (p=0.52)
  [lam_b=0.88, p=0, G3 FE]
    R_Au/Ru=2.0: f_Au=+7.40+/-3.54% (+2.09 sig), FC95=[ 1.6, 14.3]%, chi2/3=1.79 (p=0.62)
    R_Au/Ru=3.0: f_Au=+8.16+/-3.92% (+2.08 sig), FC95=[ 1.7, 15.9]%, chi2/3=1.84 (p=0.61)
    R_Au/Ru=4.0: f_Au=+8.37+/-4.09% (+2.05 sig), FC95=[ 1.6, 16.4]%, chi2/3=1.98 (p=0.58)
    R_Au/Ru=5.0: f_Au=+8.40+/-4.18% (+2.01 sig), FC95=[ 1.5, 16.6]%, chi2/3=2.12 (p=0.55)
  [lam_b=1.00, p=1, G3 FE]
    R_Au/Ru=2.0: f_Au=+9.39+/-4.10% (+2.29 sig), FC95=[ 2.5, 17.4]%, chi2/3=3.36 (p=0.34)
    R_Au/Ru=3.0: f_Au=+10.08+/-4.45% (+2.27 sig), FC95=[ 2.6, 18.8]%, chi2/3=3.47 (p=0.33)
    R_Au/Ru=4.0: f_Au=+10.23+/-4.59% (+2.23 sig), FC95=[ 2.6, 19.2]%, chi2/3=3.64 (p=0.30)
    R_Au/Ru=5.0: f_Au=+10.24+/-4.66% (+2.19 sig), FC95=[ 2.5, 19.4]%, chi2/3=3.78 (p=0.29)
  [lam_b=0.88, p=1, G4 SE]
    R_Au/Ru=2.0: f_Au=+7.13+/-4.01% (+1.78 sig), FC95=[ 0.0, 15.0]%, chi2/3=2.13 (p=0.55)
    R_Au/Ru=3.0: f_Au=+7.56+/-4.19% (+1.81 sig), FC95=[ 0.0, 15.8]%, chi2/3=2.02 (p=0.57)
    R_Au/Ru=4.0: f_Au=+7.70+/-4.25% (+1.81 sig), FC95=[ 0.0, 16.0]%, chi2/3=2.00 (p=0.57)
    R_Au/Ru=5.0: f_Au=+7.75+/-4.28% (+1.81 sig), FC95=[ 0.0, 16.1]%, chi2/3=2.01 (p=0.57)

STAR Au+Au 27 GeV SP/PP (2209.03467, 10-50%) conversion of D = A/a - 1 to f_CME:
  Forward EPD Psi_2     : D= +1.1+/- 4.6% (FC95 D<10.1%) -> f_CME(a=0.85,lam=0.88)= +1.9+/- 8.0% (FC95<17.7%)
  Midrapidity TPC Psi_2 : D= +6.9+/- 4.3% (FC95 D<15.3%) -> f_CME(a=0.85,lam=0.88)=+12.0+/- 7.5% (FC95<26.8%)

========================================================================
THEOREM 5: CRAMER-RAO / FISHER SYSTEMATIC FLOOR & 5-SIGMA DISCOVERY
========================================================================
Null-hypothesis decoupling check (|dR*/dlam_b|_0=0.0e+00, |dp1/dp1_MC|_0=0.0e+00; nonzero at f=10%) [PASS]

STAR Run 23-25 (10x Au+Au 200 GeV, 20-50% SE) Discovery Z_disc & Total Uncertainty:
  [A: Current TPC-SE nonflow (2106.15595)]
    f_true= 3.0%: Z_disc= 0.85 sig | stat=0.91%, nf_floor=3.22%, lam_b=0.77%, tot=3.52%
    f_true= 5.0%: Z_disc= 1.43 sig | stat=0.91%, nf_floor=3.17%, lam_b=1.28%, tot=3.62%
    f_true= 8.0%: Z_disc= 2.29 sig | stat=0.91%, nf_floor=3.08%, lam_b=2.05%, tot=3.89%
    f_true=10.0%: Z_disc= 2.86 sig | stat=0.91%, nf_floor=3.03%, lam_b=2.56%, tot=4.14%
    -> 5-sigma discovery threshold: f_CME >= 17.41%
  [B: 4x nonflow suppression (iTPC+EPD)  ]
    f_true= 3.0%: Z_disc= 2.11 sig | stat=0.91%, nf_floor=1.00%, lam_b=0.40%, tot=1.46%
    f_true= 5.0%: Z_disc= 3.51 sig | stat=0.91%, nf_floor=0.98%, lam_b=0.67%, tot=1.54%
    f_true= 8.0%: Z_disc= 5.63 sig | stat=0.91%, nf_floor=0.95%, lam_b=1.07%, tot=1.74%
    f_true=10.0%: Z_disc= 7.03 sig | stat=0.91%, nf_floor=0.93%, lam_b=1.34%, tot=1.91%
    -> 5-sigma discovery threshold: f_CME >= 7.11%
  [C: 10x nonflow suppression (ultimate) ]
    f_true= 3.0%: Z_disc= 2.85 sig | stat=0.91%, nf_floor=0.47%, lam_b=0.20%, tot=1.06%
    f_true= 5.0%: Z_disc= 4.76 sig | stat=0.91%, nf_floor=0.46%, lam_b=0.34%, tot=1.09%
    f_true= 8.0%: Z_disc= 7.61 sig | stat=0.91%, nf_floor=0.45%, lam_b=0.54%, tot=1.17%
    f_true=10.0%: Z_disc= 9.52 sig | stat=0.91%, nf_floor=0.44%, lam_b=0.68%, tot=1.23%
    -> 5-sigma discovery threshold: f_CME >= 5.25%

ALICE Run 3/4 (20x Pb-Pb 5.36 TeV) Discovery Thresholds:
  ESE (TRENTo, 5-60%, sys_floor=0.50%)      : stat= 0.40%, sys= 0.50%, tot= 0.64%, 5sig>= 3.21%, 95%UL(0)= 1.26%
  ESE (TRENTo, 5-60%, sys_floor=0.25%)      : stat= 0.40%, sys= 0.25%, tot= 0.47%, 5sig>= 2.37%, 95%UL(0)= 0.93%
  SP/PP (ZDC 10-50%, Run-2 ZDC sys=15.1%)   : stat= 3.38%, sys=15.10%, tot=15.47%, 5sig>=77.36%, 95%UL(0)=30.33%
  SP/PP (ZDC 10-50%, calibrated sys=1.0%)   : stat= 3.38%, sys= 1.00%, tot= 3.52%, 5sig>=17.61%, 95%UL(0)= 6.90%

========================================================================
ALL VERIFICATIONS PASSED SUCCESSFULLY in 45.53 s.
========================================================================
```

## Sources

All sources listed below were directly downloaded and opened from their primary LaTeX / figure archives:

1. D. E. Kharzeev, L. D. McLerran, and H. J. Warringa, *The effects of topological charge change in heavy ion collisions: "Event by event $\mathcal{P}$ and $\mathcal{CP}$ violation"*, Nucl. Phys. A **803**, 227 (2008), arXiv:0711.0950, <https://arxiv.org/abs/0711.0950>
2. M. S. Abdallah *et al.* (STAR Collaboration), *Search for the chiral magnetic effect with isobar collisions at $\sqrt{s_{\rm NN}} = 200$ GeV by the STAR Collaboration at the BNL Relativistic Heavy Ion Collider*, Phys. Rev. C **105**, 014901 (2022), arXiv:2109.00131, <https://arxiv.org/abs/2109.00131>
3. W. Li, Q. Shou, and F. Wang, *Experimental review on the chiral magnetic effect in relativistic heavy ion collisions*, Eur. Phys. J. Spec. Top. (2026), DOI: `10.1140/epjs/s11734-026-02225-x`, arXiv:2511.07358 (v1, v2, and v3 audited), <https://arxiv.org/abs/2511.07358>
4. ALICE Collaboration, *Limits on the chiral magnetic effect from the event shape engineering and participant-spectator correlation techniques in Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 5.02$ TeV* (Feb 2026), arXiv:2602.22900, <https://arxiv.org/abs/2602.22900>
5. M. S. Abdallah *et al.* (STAR Collaboration), *Search for the chiral magnetic effect via charge-dependent azimuthal correlations relative to spectator and participant planes in Au+Au collisions at $\sqrt{s_{\rm NN}} = 200$ GeV*, Phys. Rev. Lett. **128**, 092301 (2022), arXiv:2106.09243, <https://arxiv.org/abs/2106.09243>
6. M. I. Abdulhamid *et al.* (STAR Collaboration), *Upper limit on the chiral magnetic effect in isobar collisions at the Relativistic Heavy-Ion Collider*, Phys. Rev. Res. **6**, L032005 (2024), arXiv:2308.16846, <https://arxiv.org/abs/2308.16846>
7. M. I. Abdulhamid *et al.* (STAR Collaboration), *Estimate of background baseline and upper limit on the chiral magnetic effect in isobar collisions at $\sqrt{s_{\rm NN}} = 200$ GeV at the Relativistic Heavy-Ion Collider*, Phys. Rev. C **110**, 014905 (2024), arXiv:2310.13096, <https://arxiv.org/abs/2310.13096>
8. B. Aboona *et al.* (STAR Collaboration), *Search for the Chiral Magnetic Effect in Au+Au collisions at $\sqrt{s_{\rm NN}} = 27$ GeV with the STAR forward Event Plane Detectors*, Phys. Lett. B **839**, 137779 (2023), arXiv:2209.03467, <https://arxiv.org/abs/2209.03467>
9. M. S. Abdallah *et al.* (STAR Collaboration), *Pair invariant mass to isolate background in the search for the chiral magnetic effect in Au+Au collisions at $\sqrt{s_{\rm NN}} = 200$ GeV*, Phys. Rev. C **106**, 034908 (2022), arXiv:2006.05035, <https://arxiv.org/abs/2006.05035>
10. STAR Collaboration, *Charge Separation Measurements in Au+Au collisions at $\sqrt{s_{\rm NN}} = 7.7\text{--}200$ GeV in Search of the Chiral Magnetic Effect* (2025), arXiv:2506.00275, <https://arxiv.org/abs/2506.00275>
11. STAR Collaboration, *Search for the chiral magnetic effect through beam energy dependence of charge separation using event shape selection* (2025), arXiv:2506.00278, <https://arxiv.org/abs/2506.00278>
12. A. M. Sirunyan *et al.* (CMS Collaboration), *Constraints on the chiral magnetic effect using charge-dependent azimuthal correlations in pPb and PbPb collisions at the CERN Large Hadron Collider*, Phys. Rev. C **97**, 044912 (2018), arXiv:1708.01602, <https://arxiv.org/abs/1708.01602>
13. S. Acharya *et al.* (ALICE Collaboration), *Constraining the magnitude of the Chiral Magnetic Effect with Event Shape Engineering in Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 2.76$ TeV*, Phys. Lett. B **777**, 151 (2018), arXiv:1709.04723, <https://arxiv.org/abs/1709.04723>
14. S. Acharya *et al.* (ALICE Collaboration), *Constraining the Chiral Magnetic Effect with charge-dependent azimuthal correlations in Pb–Pb collisions at $\sqrt{s_{\rm NN}} = 2.76$ and $5.02$ TeV*, JHEP **09**, 160 (2020), arXiv:2005.14640, <https://arxiv.org/abs/2005.14640>
15. S. Acharya *et al.* (ALICE Collaboration), *Search for the Chiral Magnetic Effect with charge-dependent azimuthal correlations in Xe–Xe collisions at $\sqrt{s_{\rm NN}} = 5.44$ TeV*, Phys. Lett. B **856**, 138862 (2024), arXiv:2210.15383, <https://arxiv.org/abs/2210.15383>
16. H.-J. Xu, J. Zhao, X. Wang, H. Xu, J. Chen, and F. Wang, *Varying the chiral magnetic effect relative to flow in a single nucleus-nucleus collision*, Chin. Phys. C **42**, 084103 (2018), arXiv:1710.07265, <https://arxiv.org/abs/1710.07265>
17. S. A. Voloshin, *Estimate of the signal from the chiral magnetic effect in heavy-ion collisions from measurements relative to the participant and spectator flow planes*, Phys. Rev. C **98**, 054911 (2018), arXiv:1805.05300, <https://arxiv.org/abs/1805.05300>
18. Y. Feng, J. Zhao, H. Li, H.-j. Xu, and F. Wang, *Two- and three-particle nonflow contributions to the chiral magnetic effect measurement by spectator and participant planes in relativistic heavy ion collisions*, Phys. Rev. C **105**, 024913 (2022), arXiv:2106.15595, <https://arxiv.org/abs/2106.15595>
19. Y. Feng, Y. Lin, J. Zhao, and F. Wang, *Revisit the Chiral Magnetic Effect Expectation in Isobaric Collisions at the Relativistic Heavy Ion Collider*, Phys. Lett. B **820**, 136549 (2021), arXiv:2103.10378, <https://arxiv.org/abs/2103.10378>
20. Y. Feng, S. A. Voloshin, and F. Wang, *Experimental Search for the Chiral Magnetic Effect in Relativistic Heavy-Ion Collisions: A Perspective*, Phys. Rev. Res. **7**, 021001 (2025), arXiv:2502.09742, <https://arxiv.org/abs/2502.09742>
21. B.-X. Chen, X.-L. Zhao, and G.-L. Ma, *Difference between signal and background of the chiral magnetic effect relative to spectator and participant planes in isobar collisions at $\sqrt{s_{\rm NN}} = 200$ GeV* (2023), arXiv:2301.12076, <https://arxiv.org/abs/2301.12076>; and *Constraining the chiral magnetic effect using spectator and participant planes across Au+Au and isobar collisions at $\sqrt{s_{\rm NN}} = 200$ GeV* (2025), arXiv:2501.02794, <https://arxiv.org/abs/2501.02794>
22. Z. Xu, B. Chan, G. Wang, A. Tang, and H. Z. Huang, *Event shape selection method in search of the chiral magnetic effect in heavy-ion collisions*, Phys. Lett. B **848**, 138367 (2024), arXiv:2307.14997, <https://arxiv.org/abs/2307.14997>
23. H.-S. Li, Y. Feng, and F. Wang, *Influence of the chiral magnetic effect on particle-pair elliptic anisotropy*, Phys. Rev. C **111**, 024904 (2025), arXiv:2404.05032, <https://arxiv.org/abs/2404.05032>; and *Investigating event-shape methods in the search for the chiral magnetic effect in relativistic heavy ion collisions*, Phys. Rev. C **112**, 054901 (2025), arXiv:2407.14489, <https://arxiv.org/abs/2407.14489>
24. D. E. Kharzeev, J. Liao, and S. Shi, *Implications of the isobar run results for chiral magnetic effect in heavy ion collisions*, Phys. Rev. C **106**, L051903 (2022), arXiv:2205.00120, <https://arxiv.org/abs/2205.00120>

## Comparison with known results

- **Prior OpenRSI Physics Commons GitHub check:** Direct queries to `https://api.github.com/search/issues` against `OpenRSI-Foundation/physics-commons` for `"[PC-229]" in:title` returned only Issue #11539 (the earlier version of this submission, revised here to address all three reviewer points from `pc-intake:revision-1`; no other submissions for PC-229 exist).
- **Versus SP/PP literature (arXiv:1710.07265, arXiv:1805.05300, arXiv:2106.09243, arXiv:2106.15595, arXiv:2501.02794, arXiv:2502.09742, arXiv:2511.07358):** Earlier works analyzed nonflow only at $f_{\rm CME}=0$ (arXiv:2106.15595), analyzed $b\neq a$ only at zero nonflow (arXiv:2501.02794), or applied additive subtraction using AMPT's $a^*_{\rm AMPT}\approx 0.770$ rather than STAR data's $a^*_{\rm data}\approx 0.855\text{–}0.875$. Theorem 1 unifies these mechanisms in closed form and shows the complete bifurcated effect of correcting the $1.87\text{–}2.24\times$ denominator mismatch: STAR's FE result drops from $2.93\sigma$ to $0.74\text{–}0.77\sigma$, while the same inversion raises STAR's SE($\Delta\eta=0.1, 0.3$) results from $1.73\sigma$ and $1.13\sigma$ to $2.15\sigma$ and $2.02\sigma$ ($\lambda_b=0.88\pm 0.08$, FC95 $[2.6, 21.4]\%$ and $[2.0, 21.2]\%$) or $2.66\sigma$ and $2.44\sigma$ ($\lambda_b=1.00$, FC95 $[5.6, 29.4]\%$ and $[4.8, 29.5]\%$), driven by HIJING's unmeasured 3p nonflow $\xi_3$ (without which SE drops to $-0.20\sigma$ / $-0.13\sigma$).
- **Versus ESS/ESE literature (arXiv:2307.14997, arXiv:2407.14489, arXiv:2506.00275, arXiv:2506.00278, arXiv:2511.07358):** Previous studies of ESS relied primarily on numerical event generators (AMPT, HYDJET, EPOS, EBE-AVFD, toy MC). Theorem 2 establishes exact Cauchy-residue and Hoeffding U-statistic projection identities for pair-$q_{2,\rm PPOI}^2$ and closed-form zero-CME IV covariance-leakage formulas within a two-component flowing-cluster model, providing a toy-model illustration of sign-changing intercepts and showing why $\Delta\gamma^{132}_{\rm ESS}\approx 0$ is not a model-independent sufficiency test for $\Delta\gamma^{112}_{\rm ESS}$. Unlike our earlier overstatement, we explicitly limit this result to a two-component toy-model illustration because STAR's $\kappa_{\rm bg}^{112}\approx 2.5$ (arXiv:2506.00278 Eqs. 16–17) is not independent of the ESS assumption, $(\bar{w}_d/\bar{w}_{\rm eff}, R_{{\rm dyn},w})$ are unmeasured, and full LCC/TMC dynamics are not modeled.
- **Versus STAR post-blind isobar analysis (arXiv:2308.16846, arXiv:2310.13096; cf. Kharzeev, Liao & Shi, arXiv:2205.00120):** Theorem 3 confirms STAR's linearized $Y_{\rm bkgd}$ to $6\times 10^{-5}$, corrects the 3PC signal scaling factor, quantifies the $+32\%$ relaxation from multi-domain $N^{-1}$ dilution, and identifies the self-consistent ZDC–$C_{\rm 2p}$ CME feedback degeneracy that shifts $Y_{\rm bkgd}$ by nearly $5\times$ STAR's ad-hoc systematic and relaxes the self-consistent 95% CL bounds to $8.63\text{–}12.81\%$ ($p=0$) and $12.35\text{–}18.27\%$ ($p=1$).
- **Versus EPJST 2026 review Table 1 (arXiv:2511.07358) and ALICE Feb 2026 (arXiv:2602.22900):** Theorem 4 provides a post-Feb-2026 correlated global likelihood combining arXiv:2602.22900 with $p_{1,\rm MC}$-corrected CMS data (tightening LHC 5.02 TeV 95% CL limits from $6\text{–}7\%$ to $<5.37\%$ $\rm T_RENTo$ / $<6.13\%$ Glauber from the 3-dataset ESE+SP/PP combination) and establishing cross-system RHIC 200 GeV consistency at $1.98\text{–}2.11\sigma$ ($[1.4, 16.7]\%$, Group-3 FE isobar, $\lambda_b=0.88$) or $1.78\text{–}1.81\sigma$ ($<15.0\text{–}16.1\%$, Group-4 SE isobar).
- **Versus qualitative future outlooks (arXiv:2502.09742, arXiv:2511.07358, arXiv:2602.22900):** Theorem 5 replaces qualitative projections with Fisher-information discovery thresholds proving null-hypothesis decoupling of $\lambda_b$ and $p_{1,\rm MC}$ and quantifying the $4\text{–}10\times$ nonflow suppression required in STAR Run 23–25 and $\le 1\%$ ZDC calibration required in ALICE Run 3/4.
