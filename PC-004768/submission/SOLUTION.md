# PC-4768: Conservation-Law Entrainment Dynamics, Magnetic Choking, and 4-Stokes Pair-Content Bounds in Relativistic Jets

## Result

We establish an analytical and quantitatively verified relativistic MHD conservation-law and 4-Stokes polarized radiative-transfer framework governing the evolving electron–positron ($e^\pm$) and baryon content of relativistic jets from compact objects, and the regimes in which baryonic entrainment measurably decelerates or disrupts the outflow. All identities, ODE integrations, simulation comparisons, and radiative-transfer bounds are reproduced to machine precision by `/workspace/submission/PC-004768/verify.py`:

1. **Exact Relativistic MHD Conservation-Law Theory of Cold Baryonic Entrainment, Composition Crossovers, and Magnetic Choking:**
   - **Magnetisation-convention reconciliation (`arXiv:1904.03243` & `arXiv:2301.06382`):** Direct verification of Chatterjee et al. (2019, `arXiv:1904.03243`, Eqs. 3–4) confirms that their magnetisation $\sigma_{\rm CLTM} = F_{\rm EM}/F_K$ is defined as Poynting flux over rest-mass energy flux (cold magnetisation $\sigma_c$), for which $\mu = \gamma(1 + h + \sigma_{\rm CLTM})$ is algebraically exact for $r \gg r_g$. Evaluating Kantzas et al.'s (2023, `arXiv:2301.06382`) B10 polynomial fits (Eqs. 28–30) at $x = 1.405$ ($\gamma = 1.4762$, $\sigma_{\rm CLTM} = 2.5674$, $h = 0.4172$) gives $\gamma(1 + h + \sigma_{\rm CLTM}) = 5.882$ against $5.839$ ($+0.73\%$; RMS $4.92\%$ across $x \in [0, 2]$) from their direct B10 fit of $\mu$ in Eq. (38), whereas applying the hot-magnetisation product formula $\gamma(1 + \sigma)(1 + h)$ to $\sigma_{\rm CLTM}$ gives $7.463$ ($+27.81\%$ error; RMS $16.02\%$). Thus Kantzas et al.'s B10 inversion Eq. (33) ($\gamma = \mu/(\sigma + h + 1)$) and Appendix C are algebraically consistent with Chatterjee et al.'s $\sigma_{\rm CLTM}$; only a notational convention mismatch exists with Kantzas et al.'s Section 2 Eqs. (13) and (18), which define hot magnetisation $\sigma_h = B^2/[4\pi\rho c^2(1+h)]$ and write $\mu = \gamma(1+\sigma_h)(1+h)$. Converting cleanly via the exact identity $\sigma_c = (1 + h)\sigma_h$ avoids conflating the two definitions, while exact usable-power conservation $\mu(\Lambda) = 1 + (\Lambda_0 + \Lambda)^{-1}$ ($\mathrm{d}\mu/\mathrm{d}\Lambda < 0$) eliminates the local non-monotonicity ($\mathrm{d}\mu/\mathrm{d}x > 0$ on $21.5\%$ of $[0,2]$ for $\mu_{\rm add}$ and $26.5\%$ for Eq. 38) caused by polynomial-fit oscillations and lateral pinch fluctuations.
   - **Three-stage compositional crossover hierarchy (Theorem 1):** Parameterizing cold neutral-hydrogen baryonic entrainment by $\chi \equiv \Delta\dot{M}/\dot{M}_0$ and the launch-independent dimensionless loading $\Lambda \equiv \Delta\dot{M}c^2/L_j$ (where $L_j = L_{\rm tot} - \dot{M}c^2$ is the conserved usable jet power), an initially pure-pair jet ($\eta_{e,0} = (n_{e^-}+n_{e^+})/n_p \to \infty$) traverses three strictly separated compositional transitions spanning **$3.264$ decades** in entrained mass: (i) cold rest-mass inertia parity ($X_b = 1/2$) at $\chi_{\rm mass} = (1+\epsilon_m)/(1-\epsilon_m) = 1.001090$ where $\eta_e = 1836.15$ and Faraday charge asymmetry $\ell \equiv 1/\eta_e = 5.446\times 10^{-4}$; (ii) hot-lepton matter energy-flux parity ($\mathcal{R}_E \equiv P_{{\rm mat},e}/P_{{\rm mat},p} = 1$) at $\eta_{e,\rm eq} = 12.43$ ($\chi_E = 160.67$, $X_b = 0.9933$ for Sikora et al. 2020's $\langle\gamma_e\rangle = 100$, $\Gamma = 10$, cold protons); and (iii) particle-number and Faraday-asymmetry parity ($\eta_e = 2$, $\ell = 1/2$) only at $\chi_{\rm num} = (1+\epsilon_m)/\epsilon_m = 1837.15$.
   - **Exact isobaric hydrodynamic deceleration, heating/cooling separatrix, sonic disruption, and comparison with 3D RHD (`arXiv:2609.02533`) (Theorem 2A):** Under axial momentum conservation ($\beta L_{\rm tot} = \mathrm{const}$ at constant ambient pressure $P_a$), every unmagnetized mass-loaded jet satisfies the exact EOS-independent enthalpy differential identity $\mathrm{d}\ln w / \mathrm{d}\Lambda = \Gamma(\Gamma - w)/(1+\Lambda_0+\Lambda)$, proving an exact **heating/cooling bifurcation separatrix at $w_0 = \Gamma_0$**. Cold/warm jets ($w_0 < \Gamma_0$) heat to a unique global enthalpy maximum $w_{\max} = \Gamma_* = (1-\mathcal{P}_0^{-2})^{-1/2}$ at $\Lambda_{\rm peak} = \mathcal{P}_0^2 - 1 - \Lambda_0$ ($\mathcal{P}_0 = \beta_0(1+\Lambda_0)$), while hot jets ($w_0 \ge \Gamma_0$) cool monotonically. Measurable deceleration ($\Gamma = \Gamma_0/\sqrt{2}$) occurs at $\Lambda_{\rm dec} \simeq (2\Gamma_0^2)^{-1}$ (e.g. $\Lambda_{\rm dec} = 0.00562$, $\chi_{\rm dec} = 0.053$ for cold $\Gamma_0 = 10$—a factor $2\Gamma_0$ earlier than the kinetic-only estimate $\Lambda \sim 1/\Gamma_0$ of Hubbard & Blackman 2006), and relativistic transonic disruption ($M_s = 1$, exact Taub–Mathews EOS agreeing with exact Synge to $|\Delta c_s^2| \le 0.0103$) occurs at $\Lambda_{\rm sonic} = 1.122\text{--}1.456$ ($\beta_s = 0.429\text{--}0.466$). Applied to the jet spine parameters of Longo et al. (2026, `arXiv:2609.02533`, $v_j = 0.8c$, exact $e^- p$ Synge $w_0 = 1.0593 < \Gamma_0$, $L_j(10\,\mathrm{pc}) = 3.434\times 10^{43}\,\mathrm{erg\,s^{-1}}$, $f_{\rm kin,0} = 87.1\%$, $f_{\rm int,0} = 12.9\%$), Theorem 2A correctly predicts heating and gives 1D closed-tube kinetic-flux drops of $-24.7\%\text{ to }-37.2\%$ ($|\Delta f_{\rm kin}| = 21.5\%\text{--}32.4\%$ of $L_{j,0}$) at $\chi = 0.25\text{--}0.50$, **but quantitatively disagrees with (overshoots by $\sim 2\times$) their simulated spine internal-energy fraction**: the closed-tube 1D model yields $f_{\rm int} = 34.4\%\text{--}45.3\%$ (or $31.9\%\text{--}43.5\%$ with their rounded spine-caption inputs $w_0 = 1.0389$) versus $\simeq 15\text{--}20\%$ in `arXiv:2609.02533` Sec. 3.2 & Fig. 8 ($14.8\%$ of initial / $16.9\%$ of late-time spine flux at $t = 11.0\text{--}12.45\,\mathrm{kyr}$). Subtracting Fig. 8's measured open-boundary spine-flux drop ($1.561 \to 1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$, i.e., $-12.83\%$) accounts for $f_{\rm lat,1D} = 0.396\text{--}0.597$ ($\approx 0.40\text{--}0.60$) of our 1D kinetic loss and still leaves $f_{\rm int} = 21.6\%\text{--}32.5\%$ of $L_{j,0}$ ($24.7\%\text{--}37.3\%$ of the reduced spine flux); we therefore state the cause of the mismatch with Longo et al. explicitly as a **hypothesis** (open-boundary lateral escape across $r = 8.4\,\mathrm{pc}$ combined with incomplete 3D transverse mixing across the $16\,\mathrm{pc}$ box and non-zero axial momentum of diverted shear-layer gas, consistent with Fig. 8's smaller simulated kinetic-flux drop of $-18.6\%$ vs 1D complete-mixing $-24.7\%\text{ to }-37.2\%$).
   - **Exact magnetized cubic and Magnetic Choking Theorem (Theorem 2B):** Incorporating exact relativistic Bennett radial equilibrium ($\langle P_g\rangle + \langle B_z^2/8\pi\rangle = P_a$) and toroidal Poynting flux with self-similar flux freezing ($\beta L_{\rm EM} = \psi_B \beta_0 L_{{\rm EM},0}$, $\psi_B=1$) yields an exact cubic in $\beta(\Lambda)$ whose super-Alfvénic branch terminates at an exact saddle-node **Magnetic Choking Wall** at the relativistic Alfvén point $\beta_c = v_{A,c}/c$ ($M_{A,c} = 1.0000000$):
     $$\frac{\Lambda_{\rm choke}}{1+\Lambda_0} = \frac{(2u+1)^{3/2}}{3\sqrt{3}\,u} - 1, \qquad u \equiv \frac{\beta_0^2}{v_{A,0}^2/c^2} = \beta_0^2\!\left(1+\frac{1}{\sigma_{h,0}}\right) > 1, \qquad u - 1 = \frac{M_{A,0}^2 - 1}{\Gamma_0^2}.$$
     For $\sigma_{h,0} = 1, 3, 5, 10$ ($\Gamma_0 = 6\text{--}10$), $\Lambda_{\rm choke}$ plunges to **$0.07160, 0.01107, 0.00493, 0.00121$**, scaling as $\frac{1}{6}[(M_{A,0}^2-1)/\Gamma_0^2]^2$ near $u \to 1^+$. Proving $(\partial\beta/\partial\psi_B)_\Lambda < 0$ on the super-Alfvénic branch demonstrates mathematically why baryonic loading into Poynting-dominated jets ($\sigma_h \gtrsim 1$) forces magnetic reconnection ($\psi_B < 1$) or differential lateral expansion to avoid choking.
   - **Non-isobaric 1D Bennett RMHD ODE baseline and explicit unresolved disagreement with radially resolved RMHD (`arXiv:2606.12356`) (Theorem 2C):** Integrating the exact 1D non-isobaric Bennett RMHD conservation laws with King-profile ambient pressure $P_a(z)$ and stellar wind injection $Q(z)$ yields the same qualitative survival transition around $L_j \sim 10^{43}\text{--}10^{43.5}\,\mathrm{erg\,s^{-1}}$ ($L_{j,\rm crit}^\star = 7.90\times 10^{42}\text{--}1.60\times 10^{43}\,\mathrm{erg\,s^{-1}}$ for $r_{c,s} = 0.5\text{--}1.0\,\mathrm{kpc}$, vs $\approx 1.24\times 10^{43}$ / $2.3\text{--}3.3\times 10^{43}\,\mathrm{erg\,s^{-1}}$ in `arXiv:2606.12356` Fig. 3 left and $\lesssim 3\times 10^{43}\,\mathrm{erg\,s^{-1}}$ in text) and Bernoulli re-acceleration at $10^{44}\text{--}10^{45}\,\mathrm{erg\,s^{-1}}$ ($\Gamma = 6 \to 6.23\text{--}8.06$, $R(2\,\mathrm{kpc}) = 1.45\text{--}1.76\,\mathrm{pc}$), **but quantitatively disagrees with Fichet de Clairfontaine et al. (2026, `arXiv:2606.12356`) by a factor of $\sim 1.8\text{--}2\times$ at $L_j = 10^{43}\,\mathrm{erg\,s^{-1}}$, with the cause unresolved within our 1D equilibrium-pressure ODE**: the 1D top-hat ODE gives $z(0.9c) = 905.4\,\mathrm{pc}$ ($r_{c,s} = 1.0\,\mathrm{kpc}$) and $> 2\,\mathrm{kpc}$ ($\beta(2\,\mathrm{kpc}) = 0.9366$, $r_{c,s} = 0.5\,\mathrm{kpc}$), placing the sharp $r_{c,s}$ transition cliff at $r_{c,s} \simeq 620\text{--}650\,\mathrm{pc}$, whereas `arXiv:2606.12356` reports $z(0.9c) \sim 500\,\mathrm{pc}$ in text ($443\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ and $576\,\mathrm{pc}$ at $r_{c,s}=0.5\,\mathrm{kpc}$ with cliff at $r_{c,s} \simeq 344\text{--}450\,\mathrm{pc}$ in Fig. 3 right; $\approx 538\,\mathrm{pc}$ and $851\,\mathrm{pc}$ in Fig. 3 left). Partial 1D sensitivity checks—exact quadrature of the Anglés-Castillo et al. (`arXiv:2010.10234`) $\mathrm{sech}((r/R_j)^8)$ shear layer ($\langle\Gamma\rangle_{\rm vol} = 4.34$, $65.0\%$ power, which shifts 1D ODE $z(0.9c)$ to $545.4\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ but still leaves $1029.4\,\mathrm{pc}$ at $r_{c,s}=0.5\,\mathrm{kpc}$), cross-section-integrated Komissarov et al. (`arXiv:1504.07534`) 1D($r,t$) cylindrical conservation laws ($z(0.9c) = 957.0\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ and $> 2\,\mathrm{kpc}$ at $0.5\,\mathrm{kpc}$), and the Choi & Wiita (2010) multi-species EOS ($\zeta/\zeta_{\rm pair} = 0.881\text{--}0.928$)—do **not** close the gap at both radii, and radially resolved non-equilibrium 1D($r,t$) RMHD PDE dynamics are not computed here.

2. **Relativistic Doppler-Beaming Corrections, Helical Faraday-Asymmetry Diagnostic, and Exact 4-Stokes Pair-Content Bounds for Swift J1727.8$-$1613 (`arXiv:2607.05182` / `stag1283`):**
   - **Relativistic Doppler scalings:** Combining Cowie & Fender's (2026, `arXiv:2606.11307`) energy-cutoff SSA beaming relations with exact Lorentz-invariant internal Faraday rotation ($\phi_{f,\rm obs} = \delta^2\phi'_f$) yields $n'_{p,\rm rot} \propto \epsilon_E^{5/(2p+13)}\delta^{-(p+14)/(2p+13)}$ and $M_{\rm rot} \propto \epsilon_E^{2/(2p+13)}\delta^{-(4p+29)/(2p+13)}$ ($\delta^{-13/6}$ at $p=2.5$). Applying VLBI superluminal kinematics ($\mu_{\rm max} = 3.18\,\mathrm{mas\,hr^{-1}}$) across $D = 3.4\text{--}5.5\,\mathrm{kpc}$ and $i = 25^\circ\text{--}55^\circ$ shifts approaching ejecta to $M_{\rm rot,a} = 1.59\times 10^{20}\text{--}1.75\times 10^{21}\,\mathrm{g}$ ($f_{{\rm rot},a} = 1.47\times 10^{-4}\text{--}1.96\times 10^{-3}$), whereas any receding counterpart ($\delta_r = 0.17\text{--}0.33$) carries **$M_{\rm rot,r} = 5.13\times 10^{21}\text{--}6.21\times 10^{22}\,\mathrm{g}$** ($f_{{\rm rot},r} = 9.66\times 10^{-3}\text{--}4.52\times 10^{-2}$, up to **$48\times$** above Hughes et al.'s $\delta = 1$ mode).
   - **Approaching–receding Faraday asymmetry test:** For mirror-symmetric expanding ejecta ($R' \propto t'^a$, $M_p \propto t'^{\alpha_M}$, $B' \propto R'^{-b}$) at fixed observer time $t_{\rm obs}$, poloidal centroid offsets scale as $R_{\rm peak} = |\cos i'_a/\cos i'_r|(\delta_a/\delta_r)^{2+\alpha_M-a(2+b_{\rm pol})}$ and toroidal widths as $R_\sigma = (\delta_a/\delta_r)^{3+\alpha_M-a(2+b_{\rm tor})}$, so $\mathcal{A}_\phi \equiv (\sigma_\phi/|\Delta\phi_{\rm peak}|)_a / (\sigma_\phi/|\Delta\phi_{\rm peak}|)_r = |\tan i'_a/\tan i'_r| > 1$ is independent of $(\alpha_M, a)$ when $b_{\rm pol} = b_{\rm tor}$. Both flaring epochs of Hughes et al. (2026 Table 1) exhibit $R_{\rm peak} = 0.616, 0.875 < 1$ AND $R_\sigma = 1.62, 2.76 > 1$ ($\mathcal{A}_\phi = 2.64, 3.16 > 1$), ruling out mass-conserving ($\alpha_M = 0$) ballistic ($a = 1$) flux-frozen ($b \ge 1$) approaching–receding pairs ($R_\sigma \le 1$) unless rapid early entrainment operates ($\alpha_M = 0.27\text{--}2.34$) or the thick components represent distinct approaching ejecta.
   - **Exact 4-Stokes bound eliminating hidden cold $e^\pm$ pair inertia dominance:** Solving the homogeneous 4-Stokes transfer ODE $\mathrm{d}\mathbf{S}/\mathrm{d}s = \mathbf{j} - \mathbf{K}\mathbf{S}$ yields the exact optically thin closed-form theorem (verified to $6.06\times 10^{-16}$ against the $5\times 5$ matrix exponential) $|V_{\rm conv}/I_{\rm tot}| = p_0(T_2)\frac{|\tau_C|\tau_F}{\tau_F^2+\tau_C^2}(1 - \sin\tau/\tau)$, in which the unknown component flux fraction $I_{T_2}/I_{\rm tot}$ cancels identically. From Hughes et al.'s $p_0(T_2) = 3.6\%$, $\tau_F = 10.971\,\mathrm{rad}$, and $|V/I|_{3\sigma} < 0.08\%$, we prove $|\rho_Q/\rho_V| < 0.02038$ ($|\tau_C| < 0.2235\,\mathrm{rad}$), capping hidden cold pairs at **$\eta_{e,\rm cold} < 294.6\text{--}416.7$** ($n_{+,\rm cold}/n_{p,\rm cold} < 146.8\text{--}207.8$) for fiducial $\mathcal{D} = 0.05\text{--}0.10$, $\theta_B = 45^\circ$, $\delta = 1$ (and $< 931.7$ even at $\mathcal{D} = 0.01$)—proving **$X_b > 81.5\%\text{--}86.2\%$** ($> 66.3\%$ at $\mathcal{D} = 0.01$) and closing the cold-pair inertia loophole left open by Faraday rotation alone.
   - **Equipartition-independent intrinsic Stokes-$V$ paradox & joint composition–mass–field theorem:** Using the exact power-law synchrotron circular polarization emissivities and absorptions ($\epsilon_V(2.5) = 1.8476$, and exact $\zeta_V(2.5) = \epsilon_V(3.5) = 2.1914$, enforcing $\zeta_V(p) \equiv \epsilon_V(p+1)$ and thereby correcting the missing $(p+2)/(p+1)$ factor in Dexter 2016's `arXiv:1602.03184` $Ga_I(0)$ expression so that optically thick circular-polarization sign reversal $\zeta_V > \epsilon_V$ is preserved) in the exact finite-$\tau_I$ 4-Stokes solver, pure electron–proton radiating plasma ($\ell_{\rm rel} = 1$) at Hughes et al.'s fiducial $B_\perp = 200\,\mathrm{mG}$, $\langle B_\parallel \rangle = 30\,\mathrm{mG}$ produces $|V_{\rm int}/I| = 0.580\%$ optically thin and **$0.494\%$** at Oct 06's $\alpha = -0.347$ ($\tau_I = 0.259$, $\Phi_{\rm SSA} = 0.853$)—exceeding the $0.08\%$ $3\sigma$ upper limit by **$6.18\times$** (because Faraday rotation does not depolarize intrinsic $V$). Eliminating $\langle B'_\parallel\rangle$ between $W_{\rm rm,99}$ and $|V_{\rm int}/I|$ yields an **exact equipartition-independent and $p$-independent** lower bound ($\propto \epsilon_E^0 \delta^{-2}$):
     $$\frac{M_{\rm rot}}{\ell_{\rm rel}\,f_{\rm net}} > 8.03\times 10^{21}\,\mathrm{g}\;\delta^{-2}.$$
     For net uncancelled flux fraction $f_{\rm net} \ge 0.5$ at $\delta = 1$, either $\langle B_\parallel\rangle < 9.7\,\mathrm{mG}$ (raising $M_{\rm rot} > 4.02\times 10^{21}\,\mathrm{g}$), or the radiating electrons are pair-enriched ($\ell_{\rm rel} < 0.32$, $\eta_{e,\rm rel} > 3.09$) while cold baryons carry $> 81.5\%$ of the inertia.

3. **Unified Cross-Scale Observational Synthesis (11 Compact-Object Jet Benchmarks):** Mapping published horizon-scale MAD simulations (M87*), $\gamma\gamma$ pair-supply limits (3C 120, Cyg X-1, MAXI J1820+070), full-Stokes VLBA polarimetry (3C 279, $\ell \ge 0.5$, $X_b \ge 99.891\%$), Swift J1727.8$-$1613 compact vs transient states, large-scale XRB blast-wave ejecta (MAXI J1820+070, MAXI J1535$-$571, XTE J1752$-$223, H1743$-$322), and AGN FR I / FR II populations onto common invariants $(\eta_e, X_b, \mathcal{R}_E, \Lambda, \sigma_h)$ organizes the multi-scale composition transition from pair/Poynting-dominated bases to baryon-dominated outer flows.

---

## Claim

partial result

---

## Which open part

Physics Commons problem **PC-4768** asks:
1. *What fractions of the particle content and matter energy flux are carried by pairs and ions near launch and farther along the flow?*
2. *How much of the baryonic content is supplied by entrainment, and in what regimes does that added mass measurably decelerate or disrupt the jet?*

We contribute exact analytical conservation-law theorems, exact 4-Stokes radiative-transfer bounds, and direct confrontations with published AGN and XRB simulations and observations through late 2026:
- **Entrainment dynamics, composition transitions, and disruption regimes:** Replaces the order-of-magnitude $1/\Gamma_0$ estimate of Hubbard & Blackman (2006, `astro-ph/0604585`) with exact relativistic MHD conservation-law criteria separating rest-mass/energy-flux/number composition crossovers (Theorem 1), heating vs cooling ($w_0 = \Gamma_0$, Theorem 2A), and magnetized choking ($\Lambda_{\rm choke}$ at $M_A = 1$, Theorem 2B); reconciles the magnetisation conventions between Chatterjee et al. (2019, `arXiv:1904.03243`) and Kantzas et al. (2023, `arXiv:2301.06382`); and establishes a transparent 1D Bennett RMHD baseline (Theorem 2C) while explicitly quantifying—without overclaiming resolution—where 1D closed-tube / uniform-cross-section models disagree by $\sim 1.8\text{--}2\times$ with radially resolved quasi-1D (`arXiv:2606.12356`) and 3D open-boundary (`arXiv:2609.02533`) simulations.
- **Observational pair-vs-baryon bounds in transient XRB jets:** Closes three specific gaps in Hughes et al. (2026, `arXiv:2607.05182` / `stag1283`)—relativistic Doppler beaming of SSA + internal Faraday mass, the approaching–receding Faraday-width asymmetry test, and exact 4-Stokes circular-polarization limits bounding both hidden cold $e^\pm$ pairs and relativistic charge asymmetry $\ell_{\rm rel}$.

*What remains genuinely open:* Direct horizon-scale observational measurement of the pair multiplicity and baryon density inside $100\,r_g$ (beyond GRMHD tracers and $\gamma\gamma$ bounds), multi-dimensional and radially resolved non-equilibrium RMHD closures to resolve the factor-of-2 discrepancies between 1D conservation-law models and quasi-1D (`arXiv:2606.12356`) / 3D (`arXiv:2609.02533`) simulations, simultaneous multi-band (UHF/L/S) spectropolarimetry + polarimetric VLBI to spatially isolate individual Faraday-thick XRB ejecta and track $\alpha_M(t)$ directly, and definitive separation of base-launched vs entrained baryons in powerful blazar neutrino emitters.

---

## Derivation

### 1. Exact Multi-Species Conservation Laws and Three-Stage Compositional Crossover (Theorem 1)

Consider a steady axisymmetric relativistic magnetized jet carrying conserved positron number flux $\dot{N}_+$ (beyond the base annihilation zone where $\tau_T \lesssim 1$), proton number flux $\dot{N}_p(z) = \dot{N}_{p,0} + \Delta\dot{N}_p(z)$, and total electron number flux $\dot{N}_{e^-}(z) = \dot{N}_p(z) + \dot{N}_+$ (for hydrogen plasma with mean mass per electron $\mu_e m_p$; we define $\epsilon_m \equiv m_e/(\mu_e m_p)$, with $\epsilon_m = m_e/m_p = 5.446170\times 10^{-4}$ for pure H). Denote total lepton flux by $\dot{N}_e = \dot{N}_{e^-} + \dot{N}_+ = \dot{N}_p + 2\dot{N}_+$, lepton-to-proton number ratio by $\eta_e \equiv \dot{N}_e/\dot{N}_p = 1 + 2\dot{N}_+/\dot{N}_p \in [1,\infty]$, and Faraday-active lepton charge asymmetry by $\ell \equiv (\dot{N}_{e^-} - \dot{N}_+)/(\dot{N}_{e^-} + \dot{N}_+) = 1/\eta_e \in (0, 1]$.

The rest-mass flux is $\dot{M}(z) = \mu_e m_p \dot{N}_p(z) + m_e \dot{N}_e(z) = \mu_e m_p \dot{N}_p(z)[1 + \epsilon_m \eta_e(z)]$. Entraining cold neutral baryonic gas at rest in the lab frame at cumulative rate $\Delta\dot{M}(z) = \mu_e m_p (1+\epsilon_m)\Delta\dot{N}_p(z) \equiv \chi(z)\dot{M}_0$ adds $\Delta\dot{N}_p = \frac{\chi}{1+\epsilon_m}\dot{N}_{p,0}(1 + \epsilon_m\eta_{e,0})$ while leaving $\dot{N}_+$ unchanged. Exact particle conservation (retaining $1+\epsilon_m$ identically) yields:
$$\eta_e(\chi) = 1 + \frac{\eta_{e,0} - 1}{1 + \frac{\chi}{1+\epsilon_m}(1 + \epsilon_m \eta_{e,0})}, \qquad \lim_{\eta_{e,0}\to\infty} \eta_e(\chi) = 1 + \frac{1 + \epsilon_m}{\epsilon_m \chi},$$
$$\ell(\chi) = \frac{1}{\eta_e(\chi)}, \qquad X_b(\chi) \equiv \frac{\mu_e m_p \dot{N}_p}{\dot{M}} = \frac{1}{1 + \epsilon_m \eta_e(\chi)}.$$
For a pure-pair launch ($\eta_{e,0} \to \infty$), solving $X_b = 1/2$ ($\epsilon_m\eta_e = 1$) gives $\eta_e = \epsilon_m^{-1} = 1836.15$, $\chi_{\rm mass} = (1+\epsilon_m)/(1-\epsilon_m) = 1.001090$, and $\ell = 5.446\times 10^{-4}$ (baryons carry half the rest mass while pairs still outnumber protons by $1836:1$). Solving $\eta_e = 2$ ($\ell = 1/2$, $n_p = 2 n_+$) yields $\chi_{\rm num} = (1+\epsilon_m)/\epsilon_m = 1837.15$, separated from $\chi_{\rm mass}$ by $\log_{10}(\chi_{\rm num}/\chi_{\rm mass}) = 3.264$ decades.

For the **matter energy flux** (usable kinetic + enthalpy flux excluding rest mass), with species mean random Lorentz factors $\langle\gamma_e\rangle, \langle\gamma_p\rangle$ and adiabatic indices $\Gamma_e, \Gamma_p$, the exact lepton-to-ion usable matter power ratio is:
$$\mathcal{R}_E \equiv \frac{P_{{\rm mat},e}}{P_{{\rm mat},p}} = \epsilon_m\,\eta_e\,\frac{\Gamma\,[1 + \Gamma_e(\langle\gamma_e\rangle - 1)] - 1}{\Gamma\,[1 + \Gamma_p(\langle\gamma_p\rangle - 1)] - 1}.$$
For Sikora et al.'s (2020, `arXiv:2004.03606`) FR II benchmark ($\Gamma = 10$, $\langle\gamma_e\rangle = 100$, $\Gamma_e = 4/3$, cold protons $\langle\gamma_p\rangle = 1$), $\mathcal{R}_E = 1$ occurs at $\eta_{e,\rm eq} = 12.43$ ($\chi_E = 160.67$, $X_b = 0.9933$), and at $\eta_e = 20$ hot pairs carry $\mathcal{R}_E = 1.61$ ($61.7\%$ of the matter energy flux) despite protons carrying $98.9\%$ of the rest mass.

### 2. Exact Relativistic MHD Energy-Momentum Tensor, Magnetisation Conventions, and Entrainment Deceleration Theorems

For a steady axisymmetric ideal-RMHD jet moving along $\hat{z}$ with four-velocity $u^\mu = (\Gamma, 0, 0, \Gamma\beta)$, comoving density $\rho$, pressure $P_g$, dimensionless specific enthalpy $w \equiv 1 + h = 1 + (u_g + P_g)/(\rho c^2)$, and lab-frame magnetic field $\mathbf{B} = B_\phi\hat{\phi} + B_z\hat{z}$ (ideal electric field $\mathbf{E} = \beta B_\phi\hat{r}$, comoving field $B'_\phi = B_\phi/\Gamma$, $B'_z = B_z$, $b^2 = B'^2_\phi + B_z^2$), the Gaussian energy-momentum tensor $T^{\mu\nu} = (\rho w c^2 + b^2/4\pi)u^\mu u^\nu + (P_g + b^2/8\pi)\eta^{\mu\nu} - b^\mu b^\nu/(4\pi)$ gives exact axial fluxes:
$$c\,T^{0z} = \Gamma^2\beta c\left(\rho w c^2 + \frac{B'^2_\phi}{4\pi}\right), \qquad T^{zz} = \Gamma^2\beta^2\left(\rho w c^2 + \frac{B'^2_\phi}{4\pi}\right) + P_g + \frac{B'^2_\phi - B_z^2}{8\pi}.$$
Defining **hot** toroidal magnetisation $\sigma_h \equiv \langle B'^2_\phi\rangle/(4\pi\rho w c^2)$ and **cold** (rest-mass-normalised) magnetisation $\sigma_c \equiv w\,\sigma_h = (1+h)\sigma_h = \langle B'^2_\phi\rangle/(4\pi\rho c^2)$, the exact total energy-to-mass flux ratio satisfies both equivalent forms:
$$\mu \equiv \frac{L_{\rm tot}}{\dot{M}c^2} = \Gamma\,w\,(1 + \sigma_h) = \Gamma\,(1 + h)(1 + \sigma_h) = \Gamma\,(1 + h + \sigma_c).$$

**Reconciliation of Chatterjee et al. (2019, `arXiv:1904.03243`) and Kantzas et al. (2023, `arXiv:2301.06382`):** In Chatterjee et al. (2019) Eqs. (3) and (4),
$$\mu = \frac{F_E}{F_M} = \frac{(\rho + u_g + p_g + b^2)u^r u_t - b^r b_t}{-\rho u^r}, \qquad \sigma_{\rm CLTM} = \frac{F_{\rm EM}}{F_K} = \frac{b^2 u^r u_t - b^r b_t}{\rho u^r u_t},$$
so for $r \gg r_g$ ($-u_t \to \gamma$), $\sigma_{\rm CLTM}$ is the cold/rest-mass-normalised ratio $\sigma_c$, and $\mu = \gamma(1 + h + \sigma_{\rm CLTM})$ is **algebraically exact**. Kantzas et al. (2023) fit their B10 polynomials (Eqs. 28–30 and Eq. 38) directly to Chatterjee et al.'s $\sigma_{\rm CLTM}$, $\gamma$, $h$, and $\mu$, so their inversion Eq. (33) ($\gamma = \mu/(\sigma + h + 1)$) and Appendix C ($h = \mu/\gamma - (\sigma+1)$) are **exact** for their B10 model: at $x = 1.405$ ($\gamma = 1.4762$, $\sigma_{\rm CLTM} = 2.5674$, $h = 0.4172$), $\gamma(1 + h + \sigma_{\rm CLTM}) = 5.882$ matches Eq. (38)'s direct fit $5.839$ to $+0.73\%$ (RMS $4.92\%$ across $x \in [0, 2]$), whereas mistakenly inserting $\sigma_{\rm CLTM}$ into the hot-magnetisation product form $\gamma(1+\sigma)(1+h)$ yields $7.463$ ($+27.81\%$ error, RMS $16.02\%$). The only discrepancy in Kantzas et al. (2023) is a **notational convention mismatch**: Section 2 defines hot magnetisation $\sigma_h = B^2/[4\pi\rho c^2(1+h)]$ in Eq. (13) and writes $\mu = \gamma(1+\sigma_h)(1+h)$ in Eq. (18), while Section 4 and Appendices A and C cross-reference Eq. (18) despite switching to Chatterjee et al.'s cold $\sigma_{\rm CLTM} = (1+h)\sigma_h$. When converting across papers using the two conventions, one must apply $\sigma_c = (1+h)\sigma_h$ (e.g., $\sigma_h = 3, h = 3 \iff \sigma_c = 12$).

**Exact usable-power conservation under cold stationary entrainment:** Adding stationary cold baryons at cumulative rate $\Delta\dot{M}(z)$ increases $L_{\rm tot}(z) = L_{\rm tot,0} + \Delta\dot{M}(z)c^2$ while conserving usable jet power $L_j \equiv L_{\rm tot} - \dot{M}c^2 = \dot{M}_0(\mu_0 - 1)c^2$ (neglecting radiative losses). Setting $\Lambda(z) \equiv \Delta\dot{M}(z)c^2/L_j \ge 0$ and $\Lambda_0 \equiv \dot{M}_0 c^2/L_j = (\mu_0 - 1)^{-1}$ yields the exact, strictly monotonic relation:
$$\mu(\Lambda) = 1 + \frac{1}{\Lambda_0 + \Lambda}, \qquad \hat{E}(\Lambda) \equiv \frac{L_{\rm tot}(\Lambda)}{L_j} = 1 + \Lambda_0 + \Lambda.$$
Unlike 5th/6th-order polynomial fits to oscillating GRMHD field lines (which show local $\mathrm{d}\mu/\mathrm{d}x > 0$ on $21.5\%$ of $[0,2]$ for $\mu_{\rm add}$ and $26.5\%$ for Kantzas Eq. 38, noted in their Appendix C), exact conservation gives $\mathrm{d}\mu/\mathrm{d}\Lambda = -(\Lambda_0+\Lambda)^{-2} < 0$ identically.

**Exact Relativistic Bennett Radial Equilibrium & Axial Momentum Conservation:** Integrating radial force balance $\partial_r(P_g + \frac{B'^2_\phi + B_z^2}{8\pi}) + \frac{B'^2_\phi}{4\pi r} = 0$ weighted by $2\pi r^2$ across $[0, R(z)]$ cancels $B'^2_\phi$ identically:
$$\langle P_g \rangle + \left\langle\frac{B_z^2}{8\pi}\right\rangle = P_a(z).$$
Using $A\langle B'^2_\phi\rangle/(8\pi) = \frac{1-\beta^2}{2\beta c} L_{\rm EM}$ (from $L_{\rm EM} = A\beta c\Gamma^2\langle B'^2_\phi\rangle/(4\pi)$), poloidal flux conservation $\Phi_z = \langle B_z\rangle A = \mathrm{const}$, and $\mathrm{d}(c F_z)/\mathrm{d}z = c P_a \mathrm{d}A/\mathrm{d}z$ (zero axial momentum injected by stationary cold winds), the cross-section-integrated axial momentum equation is:
$$\frac{\mathrm{d}}{\mathrm{d}z}\left[\beta L_{\rm tot} + \frac{1-\beta^2}{2\beta} L_{\rm EM} - \frac{c\,\Phi_z^2}{4\pi A}\right] = -c\,A(z)\frac{\mathrm{d}P_a}{\mathrm{d}z}.$$

#### Theorem 2A: Exact Isobaric Hydrodynamic Solution, Heating/Cooling Separatrix, and Comparison with `arXiv:2609.02533`
For $B = 0$ and $\mathrm{d}P_a/\mathrm{d}z = 0$, $M_{\rm ax} \equiv \beta\hat{E} = \mathcal{P}_0 \equiv \beta_0(1+\Lambda_0)$ is conserved, giving:
$$\beta(\Lambda) = \frac{\mathcal{P}_0}{1 + \Lambda_0 + \Lambda}, \qquad \Gamma(\Lambda) = \frac{1}{\sqrt{1-\beta(\Lambda)^2}}, \qquad w(\Lambda) = \frac{\mu(\Lambda)}{\Gamma(\Lambda)}.$$
Differentiating $\ln w = \ln\mu - \ln\Gamma$ using $\mathrm{d}\ln\mu/\mathrm{d}\Lambda = -(\mu-1)/(1+\Lambda_0+\Lambda)$ and $\mathrm{d}\ln\Gamma/\mathrm{d}\Lambda = -(\Gamma^2-1)/(1+\Lambda_0+\Lambda)$ yields the exact EOS-independent identity:
$$\frac{\mathrm{d}\ln w}{\mathrm{d}\Lambda} = \frac{(\Gamma^2 - 1) - (\Gamma w - 1)}{1+\Lambda_0+\Lambda} = \frac{\Gamma(\Lambda)\,[\Gamma(\Lambda) - w(\Lambda)]}{1 + \Lambda_0 + \Lambda}.$$
Hence **$w_0 = \Gamma_0$ is the exact heating/cooling separatrix**:
- For $w_0 < \Gamma_0$ (cold/warm jets), $w(\Lambda)$ increases strictly to its global maximum $w_{\max} = \Gamma_* = (1-\mathcal{P}_0^{-2})^{-1/2}$ where $\mu = \Gamma^2$ and $\beta_* = \mathcal{P}_0^{-1}$, attained at $\Lambda_{\rm peak} = \mathcal{P}_0^2 - 1 - \Lambda_0 > 0$, before cooling.
- For $w_0 \ge \Gamma_0$ (hot dilute jets), $w(\Lambda)$ decreases monotonically for all $\Lambda > 0$.
- For ultrarelativistic cold jets ($\Gamma_0 \gg 1$, $w_0 \approx 1$), $\beta(\Lambda) \approx 1 - \frac{1}{2}\Gamma_0^{-2} - \Lambda \implies \Gamma(\Lambda) \approx (\Gamma_0^{-2} + 2\Lambda)^{-1/2}$, so $\Gamma$ drops by $\sqrt{2}$ (with $h$ jumping to $\sqrt{2}-1 \approx 0.414$) at **$\Lambda_{\rm dec} \simeq (2\Gamma_0^2)^{-1}$**, corresponding to $\chi_{\rm dec} \simeq (2\Gamma_0)^{-1} \ll 1$—a factor $2\Gamma_0$ smaller than the kinetic-energy-only estimate $\Lambda_{\rm HB} = \Gamma_0^{-1}$ of Hubbard & Blackman (2006) because stationary baryons enter the comoving frame with Lorentz factor $\Gamma$ and dissipate lab-frame power $\Gamma(\Gamma-1)\Delta\dot{M}c^2$.
- Coupling with the Taub–Mathews relativistic EOS $w(\zeta) = \frac{5}{2}\zeta + \sqrt{\frac{9}{4}\zeta^2 + 1}$ ($\zeta \equiv P_g/(\rho c^2)$, exact inverse $\zeta(w) = (5w - \sqrt{9w^2+16})/8$, sound speed $c_s^2/c^2 = \Gamma_{\rm ad}\zeta/w$ agreeing with exact Synge to $|\Delta c_s^2| \le 0.0103$) yields the transonic disruption point $M_s = 1$ at $\Lambda_{\rm sonic} = 1.122\text{--}1.456$ ($\beta_s = 0.429\text{--}0.466$).

*Quantitative disagreement with Longo et al. (2026, `arXiv:2609.02533`):* Using Longo et al.'s exact Sec. 2.2 injection parameters ($\rho_j = 4.175\times 10^{-28}\,\mathrm{g\,cm^{-3}}$, $T_j = 10^{11}\,\mathrm{K}$, $v_j = 0.8c$, $W_j = 5/3$, $e^- p$ Synge EOS) gives $w_0 = 1.0593 < \Gamma_0$, $L_j(10\,\mathrm{pc}) = 3.434\times 10^{43}\,\mathrm{erg\,s^{-1}}$ (matching their $3.43\times 10^{43}$), and initial usable shares $f_{\rm kin,0} = 87.1\%$, $f_{\rm int,0} = 12.9\%$. For $\chi = 0.25\text{--}0.50$, the 1D closed-tube law predicts $\Delta L_{\rm kin}/L_{\rm kin,0} = -24.7\%\text{ to }-37.2\%$ ($|\Delta f_{\rm kin}| = 21.5\%\text{--}32.4\%$ of $L_{j,0}$) and **$f_{\rm int} = 34.4\%\text{--}45.3\%$** (or $31.9\%\text{--}43.5\%$ with their rounded spine-caption inputs $w_0 = 1.0389$), **overshooting by $\sim 2\times$** their simulated spine $f_{\rm int} \simeq 15\text{--}20\%$ (`arXiv:2609.02533` Sec. 3.2 & Fig. 8). Directly extracting the exact Fig. 8 half-cylinder ($r \le 8.4\,\mathrm{pc}$) curves gives $L_U(0) = 1.721\times 10^{42}$, $L_{E_k}(0) = 1.389\times 10^{43}$, $L_{\rm spine}(0) = 1.561\times 10^{43}\,\mathrm{erg\,s^{-1}}$ ($11.0\%$ internal) evolving at late times ($t = 11.0\text{--}12.45\,\mathrm{kyr}$ mean) to $L_U = 2.304\times 10^{42}$ ($+33.9\%$, peaking at $2.642\times 10^{42}$ at $9.39\,\mathrm{kyr}$), $L_{E_k} = 1.130\times 10^{43}$ ($-18.6\%$ of $L_{E_k}(0)$, $-16.57\%$ of $L_{\rm spine}(0)$), and $L_{\rm spine} = 1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$ (a $\delta_{\rm lat} = 12.83\%$ drop; simulated $L_U/L_{\rm spine}(0) = 14.8\%$, $L_U/L_{\rm spine} = 16.9\%$). Dividing Fig. 8's $12.83\%$ spine-flux drop by our 1D closed-tube kinetic loss ($21.5\%\text{--}32.4\%$ of $L_{j,0}$) gives an implied lateral escape fraction **$f_{\rm lat,1D} = 0.396\text{--}0.597$** ($\approx 0.40\text{--}0.60$), which leaves **$f_{\rm int} = 21.6\%\text{--}32.5\%$** of $L_{j,0}$ ($24.7\%\text{--}37.3\%$ of the reduced spine flux)—still above the simulated $15\text{--}20\%$. Notice that inside Fig. 8 itself, the simulated kinetic loss ($-16.57\%$ of $L_{\rm spine}(0)$, with $\Delta L_{\rm spine}/\Delta L_{E_k} = 0.774$) is substantially smaller than our 1D homogeneous-mixing loss ($-21.5\%\text{ to }-32.4\%$). Because we cannot integrate the full 3D velocity, pressure, and tracer fields without the raw `RATPENAT` snapshots, we **state the cause of the mismatch with Longo et al. explicitly as a hypothesis**: lateral energy escape across the open $r = 8.4\,\mathrm{pc}$ spine boundary, incomplete 3D transverse mixing across the $16\,\mathrm{pc}$ box (dense, slow cometary tails leaving most of the spine unmixed at $\approx 0.8c$), and non-zero initial axial momentum of diverted shear-layer gas (Sec. 3.1 of `arXiv:2609.02533`).

#### Theorem 2B: Exact Magnetized Cubic & Magnetic Choking Theorem
For steady axisymmetric ideal RMHD with $v_\phi = 0$, Faraday's law $\nabla\times\mathbf{E} = 0$ integrated over $[0, R(z)]$ conserves the radial voltage $\int_0^{R(z)} \beta B_\phi\,\mathrm{d}r = \mathrm{const}$. Writing $B_\phi(r,z) = B_{\phi,m}(z)g(r/R)$ gives $L_{\rm EM}(z) = \psi_B(z)(\beta_0/\beta)L_{{\rm EM},0}$, where $\psi_B = 1$ for self-similar ideal flux freezing and $\psi_B < 1$ under differential lateral expansion or magnetic dissipation/reconnection. Setting $F_0 \equiv (1+\Lambda_0)\beta_0 f_{B0}$ ($f_{B0} \equiv \sigma_{h,0}/(1+\sigma_{h,0})$) and $\mathcal{M}_0 \equiv (1+\Lambda_0)[\beta_0 + \frac{1-\beta_0^2}{2\beta_0}f_{B0}]$, the isobaric ($B_z=0$) momentum conservation law becomes an exact cubic in $\beta$:
$$f(\beta) \equiv 2\hat{E}(\Lambda)\,\beta^3 - (2\mathcal{M}_0 + \psi_B F_0)\,\beta^2 + \psi_B F_0 = 0.$$
At the saddle-node termination ($f(\beta_c) = f'(\beta_c) = 0$) for $\psi_B = 1$:
$$\beta_c = \frac{2\mathcal{M}_0 + F_0}{3\hat{E}_c}, \qquad \hat{E}_c\beta_c^3 = F_0 \implies \beta_c^2 = \frac{F_0/\beta_c}{\hat{E}_c} = f_{\rm EM}(\beta_c) = \frac{\sigma_{h,c}}{1+\sigma_{h,c}} = \frac{v_{A,c}^2}{c^2} \iff M_{A,c} \equiv \frac{\Gamma_c\beta_c}{\sqrt{\sigma_{h,c}}} = 1.$$
Using $2\mathcal{M}_0 + F_0 = (1+\Lambda_0)(2\beta_0 + f_{B0}/\beta_0)$ and defining $u \equiv \beta_0^2/f_{B0} = v_0^2/v_{A,0}^2 = 1 + (M_{A,0}^2 - 1)/\Gamma_0^2 > 1$, $(1+\Lambda_0)$ and $f_{B0}^3$ cancel identically, yielding the exact closed-form **Magnetic Choking Wall**:
$$\frac{\Lambda_{\rm choke}}{1+\Lambda_0} = \frac{(2u+1)^{3/2}}{3\sqrt{3}\,u} - 1 \xrightarrow{u\to 1^+} \frac{1}{6}(u-1)^2 = \frac{1}{6}\left(\frac{M_{A,0}^2 - 1}{\Gamma_0^2}\right)^2.$$
Implicit differentiation of $f(\beta)=0$ at fixed $\Lambda$ gives the exact dissipative-relief sensitivity on the super-Alfvénic branch ($\beta > v_A/c$):
$$\left(\frac{\partial\beta}{\partial\psi_B}\right)_\Lambda = -\frac{(1-\beta^2)F_0}{2\beta^2\hat{E}\,(1 - v_A^2/v^2)} < 0.$$
Thus reducing $\psi_B$ via magnetic reconnection or differential lateral expansion strictly accelerates $\beta$ at fixed $\Lambda$ and pushes $\Lambda_{\rm choke}$ outward—explaining from conservation laws why GRMHD simulations (`1904.03243`, `2301.06382`, `2603.10122`, `2611.21401`) exhibit co-spatial magnetic dissipation wherever baryons enter a $\sigma_h \gtrsim 1$ jet.

#### Theorem 2C: Non-Isobaric 1D Bennett RMHD ODE & Unresolved Comparison with `arXiv:2606.12356`
With $P_a(z) = P_{a,0}[1+(z/r_c)^2]^\alpha$ and stellar volumetric mass injection $Q(z) = Q_0[1+(z/r_{c,s})^2]^\alpha$ ($\alpha = -1.095$, Table 1 of `arXiv:2606.12356`), Bennett equilibrium $A P_a - \Phi_z^2/(8\pi A) = \dot{M}c^2\zeta(w)/(\Gamma\beta c)$ is solved in closed form as a quadratic for $A(\beta)$:
$$A(\beta) = \frac{K_A + \sqrt{K_A^2 + P_a\Phi_z^2/(2\pi)}}{2P_a}, \qquad K_A(\beta) = \frac{L_j(\Lambda_0+\Lambda)\zeta(w)}{\Gamma\beta c},$$
coupling directly to $\mathrm{d}\Lambda/\mathrm{d}z = Q(z)A(z)c^2/L_j$ and $\mathrm{d}M_{\rm ax}/\mathrm{d}z = -(cA(z)/L_j)\mathrm{d}P_a/\mathrm{d}z$.

*Quantitative disagreement with Fichet de Clairfontaine et al. (2026, `arXiv:2606.12356`) — cause unresolved in 1D:* At $L_j = 10^{43}\,\mathrm{erg\,s^{-1}}$ (model `J4_C` parameters: $\Gamma_0 = 6$, $w_0 = 3.49$, $B_{z,0} = B_{\phi,0} = 0.87\,\mathrm{mG}$, $P_{a,0} = 10^{-7}\,\mathrm{dyn\,cm^{-2}}$, $R_0 = 1\,\mathrm{pc}$, $r_c = 1.2\,\mathrm{kpc}$, $Q_0 = 5\times 10^{24}\,\mathrm{g\,yr^{-1}\,pc^{-3}}$), the 1D top-hat ODE gives $z(0.9c) = 905.4\,\mathrm{pc}$ for $r_{c,s} = 1.0\,\mathrm{kpc}$ and $> 2\,\mathrm{kpc}$ ($\beta(2\,\mathrm{kpc}) = 0.9366$) for $r_{c,s} = 0.5\,\mathrm{kpc}$, with the transition cliff at $r_{c,s} \simeq 620\text{--}650\,\mathrm{pc}$ and $L_{j,\rm crit}^\star = 7.90\times 10^{42}\text{--}1.60\times 10^{43}\,\mathrm{erg\,s^{-1}}$. By contrast, `arXiv:2606.12356` Sec. 3 & Fig. 3 report $z(0.9c) \sim 500\,\mathrm{pc}$ in text—specifically, extracting the exact Fig. 3 markers gives $443\,\mathrm{pc}$ ($r_{c,s}=1.0\,\mathrm{kpc}$) and $576\,\mathrm{pc}$ ($r_{c,s}=0.5\,\mathrm{kpc}$) with cliff at $r_{c,s} \simeq 344\text{--}450\,\mathrm{pc}$ in Fig. 3 right (`dyn_rcs.pdf`), and $\approx 538\,\mathrm{pc}$ ($1.0\,\mathrm{kpc}$) and $851\,\mathrm{pc}$ ($0.5\,\mathrm{kpc}$) with survival above $\approx 1.24\times 10^{43}$ ($0.5\,\mathrm{kpc}$) and $\approx 2.3\text{--}3.3\times 10^{43}\,\mathrm{erg\,s^{-1}}$ ($1.0\,\mathrm{kpc}$; text $\lesssim 3\times 10^{43}$) in Fig. 3 left (`dyn_L.pdf`).

We ran three zero-tuning 1D sensitivity checks—**none of which closes the factor-of-$\sim 1.8\text{--}2\times$ gap at both radii**:
1. *Shear-layer quadrature partial check:* Exact quadrature of the $\mathrm{sech}((r/R_j)^8)$ radial shear layer in Anglés-Castillo et al. (`arXiv:2010.10234` Sec. 2.2.1 & 3.1) over $f \ge 0.5$ ($r \le 1.0350 R_j$) lowers initial volume-averaged $\langle\Gamma\rangle_{\rm vol}$ from $6.0$ to $4.34$ ($\sim 4.75$ in `2010.10234` Fig. B1) and integrated beam power to $65.0\%$ of top-hat $L_j$. Evaluating the 1D ODE at $0.650\times 10^{43}\,\mathrm{erg\,s^{-1}}$ and $\Gamma_0 = 4.34$ (fixed $P_{a,0}, w_0$, giving $R_0 = 1.087\,\mathrm{pc}$) shifts $z(0.9c)$ to $545.4\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$, **but still gives $z(0.9c) = 1029.4\,\mathrm{pc}$ at $r_{c,s}=0.5\,\mathrm{kpc}$ against $\approx 576\,\mathrm{pc}$ in Fig. 3 right** ($851\,\mathrm{pc}$ in Fig. 3 left).
2. *Komissarov et al. (2015, `arXiv:1504.07534`) 1D($r,t$) cylindrical integral check:* Replacing steady axial momentum conservation with the cross-section-integrated time-dependent cylindrical RMHD equations ($t = z/c$, conserved axial momentum $\int S^z\,\mathrm{d}A$, $P_a\,\mathrm{d}A$ work, self-similar $\int B_\phi\,\mathrm{d}r = \mathrm{const}$) under Bennett equilibrium yields $z(0.9c) = 957.0\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ and $> 2000\,\mathrm{pc}$ ($\beta = 0.9374$) at $r_{c,s}=0.5\,\mathrm{kpc}$, showing that the $t = z/c$ mapping alone does not explain the difference.
3. *Choi & Wiita (2010) multi-species EOS check:* Mixing protons into an initially pure-pair jet (`2010.10234` Eq. 3) lowers $\zeta(w)$ at fixed $w = 3.49$ to $0.881\,\zeta_{\rm pair}$ ($X_b = 0.70$) and $0.928\,\zeta_{\rm pair}$ (pure $e^- p$), which slightly reduces $A(\beta)$ and moves $z(0.9c)$ slightly *upward* rather than closing the gap. (We also note that holding $P_{a,0} = 10^{-7}\,\mathrm{dyn\,cm^{-2}}$, $B_z = 0.87\,\mathrm{mG}$, $R_0 = 1\,\mathrm{pc}$, $\Gamma_0 = 6$ fixed enforces an ultra-relativistic top-hat power floor $L_{\rm min} = 8.95\times 10^{42}\,\mathrm{erg\,s^{-1}}$.)

Because radially resolved, non-equilibrium 1D($r,t$) RMHD PDE dynamics (radial expansion waves, differential shear-shell deceleration, recollimation, and $f \ge 0.5$ cross-section averaging) are **not computed here**, we state explicitly that the **cause of the factor-of-2 difference from `arXiv:2606.12356` remains unresolved** within our 1D equilibrium-pressure ODE.

### 3. Relativistic Doppler Beaming, Helical Faraday Asymmetry, and Exact 4-Stokes Pair Bounds (`arXiv:2607.05182`)

1. **Exact SSA + Internal Faraday Doppler Scalings:** In the energy-cutoff SSA formalism (`arXiv:2606.11307`, fixed $\gamma_{\rm min},\gamma_{\rm max}$, $u'_e/u'_B = \epsilon_E$, Galactic $z=0$):
   - Optically thick surface brightness: $F_{\nu_p} \propto \delta^{1/2} R'^2 B'^{-1/2} \nu_p^{5/2}$.
   - SSA optical depth $\tau'=1$ + equipartition $N'_0 \propto \epsilon_E B'^2$: $B'^{(p+6)/2} R' \propto \epsilon_E^{-1}\delta^{-(p+4)/2}$.
   Solving jointly gives $B' \propto \epsilon_E^{-\frac{4}{2p+13}}\delta^{-\frac{2p+7}{2p+13}}$, $R' \propto \epsilon_E^{-\frac{1}{2p+13}}\delta^{-\frac{p+5}{2p+13}}$, and $n'_{e,\rm rel} \propto \epsilon_E^{\frac{2p+5}{2p+13}}\delta^{-\frac{4p+14}{2p+13}}$. Since $\Delta\psi = \phi'_f\lambda'^2 = (\delta^2\phi'_f)\lambda_{\rm obs}^2$ is Lorentz invariant ($\phi_{f,\rm obs} = \delta^2\phi'_f$), substituting $\phi'_f \propto n'_{p,\rm rot} B'_\parallel R'$ gives:
   $$n'_{p,\rm rot} \propto \epsilon_E^{\frac{5}{2p+13}}\delta^{-\frac{p+14}{2p+13}}, \qquad M_{\rm rot} \propto m_p n'_{p,\rm rot} R'^3 \propto \epsilon_E^{\frac{2}{2p+13}}\delta^{-\frac{4p+29}{2p+13}}, \qquad \frac{n'_{e,\rm rel}}{n'_{p,\rm rot}} \propto \epsilon_E^{\frac{2p}{2p+13}}\delta^{-\frac{3p}{2p+13}}, \qquad \frac{\nu'_B}{\nu'} \propto \delta^{\frac{6}{2p+13}}.$$

2. **Helical-Field Approaching–Receding Faraday Asymmetry:** At fixed observer time $t_{\rm obs}$, an approaching ($a$) or receding ($r$) blob has comoving proper age $t'_{a,r} = \delta_{a,r} t_{\rm obs}$. With $R' \propto t'^a$, $M_p \propto t'^{\alpha_M}$, $B' \propto R'^{-b}$, and relativistic aberration $\cos i'_{a,r} = (\pm\cos i - \beta)/(1\mp\beta\cos i)$, $\sin i'_{a,r} = \delta_{a,r}\sin i$, the poloidal centroid shift ($\propto B'_z\cos i'$) and toroidal width ($\propto B'_\phi\sin i'$) obey:
   $$R_{\rm peak} = \left|\frac{\cos i'_a}{\cos i'_r}\right|\left(\frac{\delta_a}{\delta_r}\right)^{2+\alpha_M - a(2+b_{\rm pol})}, \qquad R_\sigma = \left(\frac{\delta_a}{\delta_r}\right)^{3+\alpha_M - a(2+b_{\rm tor})}, \qquad \mathcal{A}_\phi \equiv \frac{(\sigma_\phi/|\Delta\phi_{\rm peak}|)_a}{(\sigma_\phi/|\Delta\phi_{\rm peak}|)_r} = \left|\frac{\tan i'_a}{\tan i'_r}\right|\left(\frac{\delta_a}{\delta_r}\right)^{a(b_{\rm pol}-b_{\rm tor})}.$$
   For ballistic ($a=1$), mass-conserving ($\alpha_M=0$), flux-frozen ($b_{\rm tor}\ge 1$) ejecta, $R_\sigma \le 1$ strictly, contradicting Swift J1727's observed $R_\sigma = 1.62\text{--}2.76$ unless $\alpha_M > 0$ or the components are distinct approaching ejecta.

3. **Exact 4-Stokes Transfer Theorem & Cold-Pair Bound:** In the frame aligned with $\bar{\mathbf{B}}_\perp$ ($j_U = \alpha_U = \rho_U = 0$), the homogeneous optically thin transfer ODE $\mathrm{d}\mathbf{P}/\mathrm{d}s = \mathbf{j}_P - \boldsymbol{\omega}\times\mathbf{P}$ with $\boldsymbol{\omega} = (-\rho_Q, 0, -\rho_V)$ and $\tau \equiv \sqrt{\tau_F^2 + \tau_C^2}$ integrates in closed form:
   $$\frac{V_{\rm conv}}{I_{\rm comp}} = m_{L,0}\,\frac{\tau_C \tau_F}{\tau_F^2+\tau_C^2}\left(1 - \frac{\sin\tau}{\tau}\right) \implies \frac{V_{\rm conv}}{I_{\rm tot}} = p_0(T_2)\,\frac{\tau_C \tau_F}{\tau_F^2+\tau_C^2}\left(1 - \frac{\sin\tau}{\tau}\right),$$
   because $p_0(T_2) \equiv m_{L,0}(I_{T_2}/I_{\rm tot})$ cancels the unknown component flux fraction $I_{T_2}/I_{\rm tot}$ identically. Using the exact cold Appleton–Hartree / Dexter (2016) transfer coefficients $\rho_{V,\rm cold} = 2 n_p e^2 \nu_B\cos\theta_B/(m_e c \nu^2)$ and $\rho_{Q,\rm cold} = -\eta_{e,\rm cold} n_p e^2 \nu_B^2\sin^2\theta_B/(m_e c \nu^3)$, with $\bar{B}_\perp^2 = \mathcal{D}B_\perp^2$ and $\langle B_\parallel\rangle = \sqrt{\mathcal{D}}B_\perp\cot\theta_B$, yields:
   $$\left|\frac{\rho_{Q,\rm cold}}{\rho_{V,\rm cold}}\right| = \eta_{e,\rm cold}\,\frac{\nu'_{B_\perp}}{2\nu'}\,\sqrt{\mathcal{D}}\,\tan\theta'_B.$$
   For Swift J1727 on 2023 Oct 06 ($p_0(T_2) = 3.6\%$, $\tau_F = 2 W_{\rm rm,99}\lambda^2 = 10.971\,\mathrm{rad}$, $|V/I|_{3\sigma} < 0.08\%$, $\nu_{B_\perp}/(2\nu) = 2.1869\times 10^{-4}$), solving the exact closed-form equation gives $|\rho_Q/\rho_V| < 0.02038$ ($|\tau_C| < 0.2235\,\mathrm{rad}$), hence $\eta_{e,\rm cold} < 294.6\text{--}416.7$ for $\mathcal{D}=0.05\text{--}0.10$, $\theta_B=45^\circ$, $\delta=1$ ($X_b > 81.5\%\text{--}86.2\%$).

4. **Equipartition-Independent Intrinsic Stokes-$V$ Joint Theorem:** From power-law synchrotron transfer (Dexter 2016, `arXiv:1602.03184`), intrinsic optically thin circular polarization is $j_V/j_I = \ell_{\rm rel}\epsilon_V(p)(\nu'_{B_\perp}/\nu')^{1/2}(\langle B'_\parallel\rangle/B'_\perp)$ with $\epsilon_V(2.5) = 1.8476$, and exact self-absorption ratio $\zeta_V(p) \equiv \alpha_V(p)/\alpha_I(p) = \epsilon_V(p+1)$ (giving $\zeta_V(2.5) = 2.1914$, correcting the missing $(p+2)/(p+1)$ factor in Dexter 2016's $Ga_I(0)$ expression). Because $\hat{\omega} \approx (0,0,-1)$ when $\tau_F \gg \tau_C$, internal Faraday rotation does not depolarize intrinsic $V$; solving the full finite-$\tau_I$ $5\times 5$ matrix exponential at Oct 06's $\alpha = -0.347$ ($\tau_I = 0.259$) yields $\Phi_{\rm SSA} = 0.853$ and $|V_{\rm int}/I| = 0.494\%$ ($6.18\times$ above $0.08\%$) for $\ell_{\rm rel} = 1$, $\langle B_\parallel\rangle = 30\,\mathrm{mG}$. Multiplying $M_{\rm rot} \propto \delta^{-2}W_{\rm rm,99}R'^2/\langle B'_\parallel\rangle$ by $|V_{\rm int}/I| \propto \ell_{\rm rel} f_{\rm net} \langle B'_\parallel\rangle / \sqrt{B'_\perp \nu/\delta}$ cancels $\langle B'_\parallel\rangle$, leaving $R'^2/\sqrt{B'_\perp} \propto \epsilon_E^0 \delta^{-1/2} F_\nu D^2 \nu^{-5/2}$ directly from the optically thick brightness relation alone:
   $$\frac{M_{\rm rot}}{\ell_{\rm rel}\,f_{\rm net}} \propto \epsilon_E^0\,\delta^{-2}\,\frac{W_{\rm rm,99}\,F_\nu\,D^2}{|V_{\rm int}/I|\,\nu^3} \implies \frac{M_{\rm rot}}{\ell_{\rm rel}\,f_{\rm net}} > 8.03\times 10^{21}\,\mathrm{g}\;\delta^{-2},$$
   with both $\epsilon_E$-exponent $0$ and $\delta$-exponent $-2$ holding identically for all $p$.

---

## Verification

All numerical claims, algebraic identities, ODE integrations, simulation comparisons, and 4-Stokes matrix-exponential solutions are verified by the self-contained script `/workspace/submission/PC-004768/verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero network calls, zero external file reads). Executed via `(cd /tmp && python3 -W error /workspace/submission/PC-004768/verify.py)` (and also verified under `python3 -I -W error`), it finishes in **7.51 s** with exit code `0` and zero warnings:

| Verification Check | Verified Value / Tolerance |
|---|---|
| Chatterjee+19 (`1904.03243` Eqs. 3–4) & Kantzas+23 (`2301.06382` Eqs. 28–30, 33, 38) at $x = 1.405$ | $\mu_{\rm add} = 5.882$ vs Eq. (38) $5.839$ ($+0.73\%$; RMS $4.92\%$); erroneous product $= 7.463$ ($+27.81\%$, RMS $16.02\%$) |
| Theorem 1 pure-pair crossover separation $\log_{10}(\chi_{\rm num}/\chi_{\rm mass})$ (exact neutral H) | $3.264$ decades ($\chi_{\rm mass} = 1.001090$, $\chi_E = 160.67$, $\chi_{\rm num} = 1837.15$) |
| Taub–Mathews vs exact Synge $K_3/K_2$ sound speed over $\theta \in [0.01,100]$ | $\max|\Delta c_s^2| = 0.0103$ |
| Theorem 2A differential enthalpy identity $\mathrm{d}\ln w/\mathrm{d}\Lambda = \Gamma(\Gamma-w)/(1+\Lambda_0+\Lambda)$ | Verified to $< 10^{-8}$ across 5 benchmark jets & 4 $\Lambda$ values |
| Theorem 2A vs Longo+26 (`2609.02533`) 3D open-boundary RHD spine ($\chi = 0.25\text{--}0.50$) | Exact Synge $w_0 = 1.0593$, $L_j(10\,\mathrm{pc}) = 3.434\times 10^{43}$; closed-tube $f_{\rm int} = 34.4\%\text{--}45.3\%$ **overshoots** sim $15\text{--}20\%$; Fig. 8 $-12.83\%$ drop gives $f_{\rm lat,1D} = 0.396\text{--}0.597$ and residual $f_{\rm int} = 21.6\%\text{--}32.5\%$ (cause stated as **hypothesis**) |
| Theorem 2B Magnetic Choking Wall $M_{A,c} = 1$ & $(\partial\beta/\partial\psi_B)_\Lambda < 0$ | Verified to $< 10^{-12}$ ($M_{A,c} = 1.0000000$) and $< 10^{-8}$ across $\sigma_{h,0} \in [0.2, 10]$ |
| Theorem 2C 1D Bennett RMHD ODE vs Fichet+26 (`2606.12356`) at $L_j = 10^{43}\,\mathrm{erg\,s^{-1}}$ | $z(0.9c) = 905.4\,\mathrm{pc}$ ($r_{c,s}=1.0\,\mathrm{kpc}$) and $>2\,\mathrm{kpc}$ ($r_{c,s}=0.5\,\mathrm{kpc}$), cliff $620\text{--}650\,\mathrm{pc}$ (**$\sim 1.8\text{--}2\times$ disagreement, cause UNRESOLVED in 1D**); partial $\mathrm{sech}(r^8)$ run gives $545.4$ / $1029.4\,\mathrm{pc}$; Komissarov+15 q1D integral gives $957.0$ / $>2000\,\mathrm{pc}$; Choi–Wiita EOS $\zeta/\zeta_{\rm pair} = 0.881\text{--}0.928$ |
| Pillar 2 exact SSA+RM Doppler exponents & $\epsilon_E^0 \delta^{-2}$ invariance for $p \in [1.7, 3.5]$ | Verified identically to $< 10^{-15}$ |
| Pillar 2 closed-form 4-Stokes conversion formula vs $5\times 5$ matrix exponential | Relative error $6.06\times 10^{-16}$ |
| Swift J1727 cold-pair bound ($\mathcal{D} = 0.01, 0.05, 0.10$, $\theta_B = 45^\circ$, $\delta = 1$) | $\eta_{e,\rm cold} < 931.7, 416.7, 294.6$ ($X_b > 66.3\%, 81.5\%, 86.2\%$) |
| Swift J1727 intrinsic Stokes-$V$ paradox (exact $\zeta_V(p)=\epsilon_V(p+1)$, finite-$\tau_I$ expm, $\tau_I = 0.259$) | $|V_{\rm int}/I| = 0.494\%$ ($6.18\times$ limit); $M_{\rm rot}/(\ell_{\rm rel}f_{\rm net}) > 8.03\times 10^{21}\,\mathrm{g}\,\delta^{-2}$ |
| Cross-scale phase-table invariants (3C 120, FR II, 3C 279, MAXI J1820+070) | 3C 120 $\eta_e \ge 31$; FR II $\mathcal{R}_E = 1.61$ ($61.7\%$ hot $e^\pm$); J1820 pair deficit $3.0\times 10^4\times$ |

### Verbatim output of `(cd /tmp && python3 -W error /workspace/submission/PC-004768/verify.py)`

```text
==============================================================================
PILLAR 1: EXACT RMHD CONSERVATION-LAW THEORY OF ENTRAINMENT & COMPOSITION
==============================================================================

--- 1.1 Magnetisation-Convention Verification (1904.03243 & 2301.06382) ---
  At x = 1.405 (gamma=1.4762, sigma_CLTM=2.5674, h=0.4172):
    Kantzas Eq. (38) direct B10 mu fit        = 5.8392
    Additive mu = gamma*(1 + h + sigma_CLTM)  = 5.8821 (+0.73% vs Eq. 38)
    Product  mu = gamma*(1 + h)*(1 + sigma)   = 7.4634 (+27.81% vs Eq. 38)
  Across x in [0, 2]: RMS rel. diff vs Eq. (38): additive = 4.92%, product = 16.02%
  Polynomial local non-monotonicity (dmu/dx > 0): 21.5% (mu_add), 26.5% (Eq. 38)
  General convention-conversion diagnostic (sigma_c = (1+h)*sigma_h, NOT an error in Kantzas B10):
    sigma_h= 1.0, h=1.0  <=>  sigma_c = (1+h)*sigma_h =   2.0 (1+h+sigma_c = (1+h)(1+sigma_h) = 4.0)
    sigma_h= 3.0, h=3.0  <=>  sigma_c = (1+h)*sigma_h =  12.0 (1+h+sigma_c = (1+h)(1+sigma_h) = 16.0)
    sigma_h= 5.0, h=5.0  <=>  sigma_c = (1+h)*sigma_h =  30.0 (1+h+sigma_c = (1+h)(1+sigma_h) = 36.0)
    sigma_h=10.0, h=3.0  <=>  sigma_c = (1+h)*sigma_h =  40.0 (1+h+sigma_c = (1+h)(1+sigma_h) = 44.0)

--- 1.2 Theorem 1: Exact Three-Stage Compositional Crossover Hierarchy ---
  Pure-pair launch (pure H, eps_m = m_e/m_p = 5.446170e-04):
    [1] Rest-mass inertia parity (X_b=0.5): chi_mass = 1.001090, eta_e = 1836.15, ell = 5.446e-04
    [2] Matter energy-flux parity (R_E=1, <g_e>=100, G=10, cold p): eta_e,eq = 12.43, chi_E = 160.67, X_b = 0.9933
    [3] Particle-number / Faraday parity (eta_e=2, ell=0.5): chi_num = 1837.15, X_b = 0.998912
    Separation log10(chi_num / chi_mass) = 3.264 decades

--- 1.3 Theorem 2A: Exact Isobaric Hydrodynamic Solution & Separatrix ---
  Max |cs^2(Taub-Mathews) - cs^2(exact Synge)| over theta in [0.01,100]: 0.0103
  Model        |   Lam0 |  Lam_dec | 1/(2G0^2) | chi_dec |  Lam_pk |  w_pk | Lam_0.9 | Lam_son |   b_s
  Cold G=10    | 0.1053 |  0.00562 |   0.00500 |   0.053 |  0.1041 |  2.40 |  0.1167 |   1.456 | 0.429
  AC21 J4_X    | 0.0877 |  0.00554 |   0.00500 |   0.063 |  0.0836 |  2.61 |  0.1148 |   1.400 | 0.435
  AC21 J4_Z    | 0.0505 |  0.01534 |   0.01389 |   0.304 |  0.0223 |  3.84 |  0.1004 |   1.248 | 0.451
  Separatrix   | 0.0286 |  0.01502 |   0.01389 |   0.526 |  0.0000 |  6.00 |  0.0983 |   1.185 | 0.458
  Hot J8-like  | 0.0056 |  0.01468 |   0.01389 |   2.628 |  0.0000 | 30.00 |  0.0961 |   1.122 | 0.466

  Comparison with Longo+26 (arXiv:2609.02533) 3D open-boundary RHD spine (v_j=0.8c, G0=1.6667):
    Exact Synge injection (rho=4.175e-28, T=1e11 K): w0=1.0593 < G0 (heating regime), L_j(10pc)=3.434e+43 erg/s, f_kin0=87.1%, f_int0=12.9%
    Fig. 8 spine budget (r<=8.4 pc half-cyl): L_spine drops 1.561e+43 -> 1.361e+43 erg/s (-12.83%);
      sim dL_Ek/L_Ek0 = -18.6% (-16.57% of L_spine0), sim dL_spine/dL_Ek = 0.774, sim L_U/L_spine = 16.9% (14.8% of L_spine0).
    NOTE: 1D closed-tube conservation traps 100% of dissipated energy and OVERSHOOTS sim 15-20% by ~2x.
    Zero-parameter open-spine subtraction (using Fig. 8's 12.83% spine flux drop, NO hand-set f_lat):
    chi=0.25: b=0.701, G=1.402, w=1.150, dL_kin/L_kin0=-24.7% (|df_kin|=21.5% of L_j0), closed-tube f_int=34.4%;
      Fig. 8 drop / |df_kin| => implied f_lat=0.597, residual f_int=21.6% of L_j0 (24.7% of reduced L_spine) — STILL > 15-20%!
    chi=0.50: b=0.623, G=1.279, w=1.181, dL_kin/L_kin0=-37.2% (|df_kin|=32.4% of L_j0), closed-tube f_int=45.3%;
      Fig. 8 drop / |df_kin| => implied f_lat=0.396, residual f_int=32.5% of L_j0 (37.3% of reduced L_spine) — STILL > 15-20%!
    => Cause of remaining mismatch (21.6%-32.5% vs sim 15%-20%) is NOT closed in 1D and is stated as a HYPOTHESIS
       (lateral escape across r=8.4 pc + incomplete 3D transverse mixing + non-zero shear inflow momentum).
    (Rounded spine caption inputs Mdot0=3.5e-4, Lj=1.45e43 => w0=1.0389, closed-tube f_int=31.9%-43.5%, still ~2x above sim 15-20%.)

--- 1.4 Theorem 2B: Exact Magnetized Isobaric Cubic & Magnetic Choking Wall ---
    G0    w0 sig_h0 |   M_A0 u=v0^2/vA0^2 |  Lam_choke asymp (u-1)^2/6 |     b_c      M_Ac   w_c
   6.0  3.49    0.2 |  13.23      5.83333 |    0.50748         4.05489 | 0.47986 1.0000000 1.906
   6.0  3.49    1.0 |   5.92      1.94444 |    0.07160         0.15230 | 0.77239 1.0000000 2.924
   6.0  3.49    3.0 |   3.42      1.29630 |    0.01107         0.01481 | 0.90103 1.0000000 3.606
  10.0  1.23    1.0 |   9.95      1.98000 |    0.07680         0.16685 | 0.77382 1.0000000 2.387
  10.0  1.23    5.0 |   4.45      1.18800 |    0.00493         0.00597 | 0.93794 1.0000000 2.276
  10.0  1.23   10.0 |   3.15      1.08900 |    0.00121         0.00133 | 0.96672 1.0000000 1.951
  Verified M_Ac = 1.000000000000 and (dbeta/dpsi_B)_Lam < 0 across all 6 cases!

--- 1.5 Theorem 2C: 1D Bennett RMHD ODE vs Fichet+26 (2606.12356) ---
  log10(Lj)  rcs | R0_chk | z(0.9c) pc |  b_end G_end w_end R_end pc |     Lam    X_b
       41.5  0.5 |  1.000 |       23.4 | 0.9000  2.29  3.44     2.40 |  0.0945  0.655
       42.0  0.5 |  1.000 |       74.6 | 0.9000  2.29  3.43     2.40 |  0.0947  0.655
       42.5  0.5 |  1.000 |      254.4 | 0.9000  2.29  3.40     2.45 |  0.0963  0.659
       43.0  0.5 |  1.000 |    >2000.0 | 0.9366  2.85  2.79     3.78 |  0.0931  0.651
       43.3  0.5 |  1.000 |    >2000.0 | 0.9753  4.52  3.08     2.35 |  0.0270  0.351
       43.5  0.5 |  1.000 |    >2000.0 | 0.9832  5.48  3.02     1.96 |  0.0141  0.221
       44.0  0.5 |  1.000 |    >2000.0 | 0.9900  7.08  2.76     1.59 |  0.0036  0.068
       45.0  0.5 |  1.000 |    >2000.0 | 0.9923  8.06  2.58     1.45 |  0.0003  0.007
       41.5  1.0 |  1.000 |       23.4 | 0.9000  2.29  3.44     2.40 |  0.0945  0.655
       42.0  1.0 |  1.000 |       74.1 | 0.9000  2.29  3.43     2.40 |  0.0946  0.655
       42.5  1.0 |  1.000 |      238.3 | 0.9000  2.29  3.41     2.45 |  0.0960  0.658
       43.0  1.0 |  1.000 |      905.4 | 0.9000  2.29  3.11     3.04 |  0.1121  0.692
       43.3  1.0 |  1.000 |    >2000.0 | 0.9351  2.82  2.94     3.85 |  0.0865  0.634
       43.5  1.0 |  1.000 |    >2000.0 | 0.9676  3.96  3.17     2.69 |  0.0361  0.420
       44.0  1.0 |  1.000 |    >2000.0 | 0.9871  6.23  2.95     1.76 |  0.0074  0.129
       45.0  1.0 |  1.000 |    >2000.0 | 0.9920  7.94  2.61     1.47 |  0.0006  0.012

  1D Bennett ODE r_cs cliff at L_j = 10^43 erg/s (vs Fichet+26 Fig. 3 right cliff at 344-450 pc):
    r_cs=0.50 kpc: z(0.9c)= >2000.0 pc, b_end=0.9366, G_end=2.85, R_end=3.78 pc
    r_cs=0.60 kpc: z(0.9c)= >2000.0 pc, b_end=0.9080, G_end=2.39, R_end=4.61 pc
    r_cs=0.65 kpc: z(0.9c)= 1681.6 pc, b_end=0.9000, G_end=2.29, R_end=4.25 pc
    r_cs=0.70 kpc: z(0.9c)= 1359.6 pc, b_end=0.9000, G_end=2.29, R_end=3.71 pc
    r_cs=1.00 kpc: z(0.9c)=  905.4 pc, b_end=0.9000, G_end=2.29, R_end=3.04 pc
    r_cs=1.50 kpc: z(0.9c)=  787.9 pc, b_end=0.9000, G_end=2.29, R_end=2.90 pc
  1D ODE critical power (z(0.9c)=2 kpc, r_cs=0.5 kpc): L_j,crit^* = 7.90e+42 erg/s (log10 = 42.898; vs Fichet+26 Fig. 3 left: ~1.24e43 [r_cs=0.5] / ~2.3-3.3e43 [r_cs=1.0], text <= 3e43)
  1D ODE critical power (z(0.9c)=2 kpc, r_cs=1.0 kpc): L_j,crit^* = 1.60e+43 erg/s (log10 = 43.204; vs Fichet+26 Fig. 3 left: ~1.24e43 [r_cs=0.5] / ~2.3-3.3e43 [r_cs=1.0], text <= 3e43)

  Partial sensitivity checks on 1D ODE vs Fichet+26 (cause of ~1.8-2x gap UNRESOLVED in 1D):
    Fichet+26 Fig. 3 exact points at L_j=1e43: Fig.3 right (dyn_rcs) gives 443 pc (r_cs=1.0) & 576 pc (0.5);
      Fig.3 left (dyn_L) gives ~538 pc (1.0) & 851 pc (0.5); text summarizes ~500 pc.
    sech((r/R)^8) shear layer (f>=0.5, r_half=1.0350 R_j): <Gamma>_vol=4.34 (vs 6.00 axis), integrated power ratio = 65.0% of top-hat L_j
    Sheared-power partial check (0.650e43, G0=4.34, R0=1.087 pc at fixed Pa0,w0): z(0.9c) = 545.4 pc (r_cs=1.0 kpc), 1029.4 pc (r_cs=0.5 kpc — STILL >> 576 pc!)
    Komissarov+15 1D(r,t) Bennett integral test (t=z/c, L=1e43): z(0.9c) = 957.0 pc (r_cs=1.0 kpc), >2000 pc (b=0.9374, r_cs=0.5 kpc)
    Choi-Wiita multi-species EOS at w=3.49: zeta(X_b=0.70)/zeta(pair)=0.881, zeta(e-p)/zeta(pair)=0.928 (<1 => smaller A, longer z(0.9c))
    Fixed Pa0=1e-7, Bz=0.87mG, R0=1pc, G0=6 ultra-rel power floor: L_min = 8.95e+42 erg/s
    AC21 J4QC (rc=rcs=0.5 kpc, Q0=4.71e24) at z=500 pc: 1D ODE R=2.10 pc (Fig B3: ~2.2 pc), G=3.65 (Fig B1 sheared <gamma>: ~2.65 from ~4.75)
    => Neither 1D sheared-power rescaling, Komissarov+15 t=z/c mapping, nor multi-species EOS closes the gap
       at both r_cs=1.0 and 0.5 kpc; non-equilibrium 1D(r) RMHD PDE dynamics are not computed here (UNRESOLVED).

==============================================================================
PILLAR 2: RELATIVISTIC DOPPLER BEAMING, FARADAY ASYMMETRY & 4-STOKES PAIR BOUNDS
==============================================================================

--- 2.1 Relativistic Doppler-Beaming Transformation (Swift J1727.8-1613) ---
  Exact energy-cutoff SSA + internal-RM Doppler exponents (p=2.5):
    B' ~ delta^-0.6667, R' ~ delta^-0.4167, n'_rot ~ delta^-0.9167, M_rot ~ delta^-2.1667, n'_rel/n'_rot ~ delta^-0.4167, nu'_B/nu' ~ delta^+0.3333
  D(kpc) i(deg) |  beta Gamma |    da    dr |   M_a (g)   M_r (g) |  f_rot,a  f_rot,r | |tan_a/tan_r|
     3.4   37.0 | 0.833  1.81 |  1.65  0.33 |  1.59e+20  5.13e+21 | 2.98e-04 9.66e-03 |         47.22
     3.4   45.0 | 0.848  1.89 |  1.32  0.33 |  2.57e+20  5.17e+21 | 4.83e-04 9.73e-03 |         11.02
     3.4   55.0 | 0.893  2.22 |  0.92  0.30 |  5.60e+20  6.49e+21 | 1.05e-03 1.22e-02 |          4.59
     4.4   37.0 | 0.902  2.31 |  1.54  0.25 |  3.16e+20  1.62e+22 | 3.56e-04 1.82e-02 |         16.49
     4.4   45.0 | 0.933  2.78 |  1.06  0.22 |  7.20e+20  2.23e+22 | 8.09e-04 2.51e-02 |          7.26
     4.4   50.0 | 0.964  3.74 |  0.70  0.17 |  1.75e+21  4.02e+22 | 1.96e-03 4.52e-02 |          5.01
     5.5   25.0 | 0.925  2.64 |  2.35  0.21 |  2.04e+20  3.98e+22 | 1.47e-04 2.86e-02 |         96.02
     5.5   37.0 | 0.955  3.38 |  1.25  0.17 |  8.05e+20  6.21e+22 | 5.79e-04 4.47e-02 |         11.20

--- 2.2 Approaching-Receding Helical Faraday Asymmetry Test (Hughes+26 Table 1) ---
  2023-10-06 (STT): R_F=6.00, R_peak=0.616 (<1), R_sig=1.62 (>1), R_W99=2.00 (>1), A_phi=(sig/dphi)_b/(sig/dphi)_f=2.64 (>1)
    Ballistic (a=1) toroidal (b=1) approaching-receding pair: alpha_M=0 gives R_sig=1.00; matching observed R_sig requires alpha_M = 0.27 (kappa=1) to 0.54 (kappa=2)
  2023-10-14 (SSTT): R_F=2.38, R_peak=0.875 (<1), R_sig=2.76 (>1), R_W99=1.28 (>1), A_phi=(sig/dphi)_b/(sig/dphi)_f=3.16 (>1)
    Ballistic (a=1) toroidal (b=1) approaching-receding pair: alpha_M=0 gives R_sig=1.00; matching observed R_sig requires alpha_M = 1.17 (kappa=1) to 2.34 (kappa=2)

--- 2.3 Exact 4-Stokes Polarized Transfer & Pair Bounds (Swift J1727.8-1613) ---
  Verified exact 4-Stokes closed-form vs 5x5 expm: rel_err = 6.06e-16
  tau_F = 10.971 rad, 1 - sin(tau_F)/tau_F = 1.0911
  Exact coherent conversion limit: |rho_Q/rho_V| < 0.02038 (|tau_C| < 0.2235 rad)
  Cold conversion-to-rotation base ratio nu_B_perp/(2*nu) = 2.1869e-04
  Hidden cold pair upper limits (eta_e,cold = 1 + 2 n_+,cold/n_p_cold, X_b,min = 1/(1+eps_m*eta_max)):
    D=0.01, th_B=45.0d, delta=1.0: eta_e,cold <  931.7 (n_+,cold/n_p < 465.3), X_b >  66.3%
    D=0.05, th_B=45.0d, delta=1.0: eta_e,cold <  416.7 (n_+,cold/n_p < 207.8), X_b >  81.5%
    D=0.10, th_B=45.0d, delta=1.0: eta_e,cold <  294.6 (n_+,cold/n_p < 146.8), X_b >  86.2%
    D=0.05, th_B=45.0d, delta=2.0: eta_e,cold <  330.7 (n_+,cold/n_p < 164.9), X_b >  84.7%
    D=0.10, th_B=60.0d, delta=1.0: eta_e,cold <  170.1 (n_+,cold/n_p <  84.6), X_b >  91.5%
    D=0.10, th_B=60.0d, delta=2.0: eta_e,cold <  135.0 (n_+,cold/n_p <  67.0), X_b >  93.2%

  Exact Intrinsic Synchrotron Circular Polarization (Dexter 2016 + 4-Stokes expm):
    p=2.5: eps_V(p)=1.8476, zeta_V(p)=2.1914, tau_I(alpha=-0.347)=0.259, Phi_SSA=0.853
    Pure e-p radiating plasma (ell_rel=1, B_perp=200mG, <B_par>=30mG):
      Optically thin |V_int/I| = 0.580% (7.24x above 0.08% 3-sig limit)
      Oct 06 (tau_I=0.26) |V_int/I| = 0.494% (6.18x above 0.08% 3-sig limit)
    Joint lower bound eliminating <B_par>: M_rot / (ell_rel * f_net) > 8.03e+21 g * delta^(-2.00)
    For f_net >= 0.5: EITHER <B_par> < 9.7 mG (raising M_rot > 4.02e+21 g) OR ell_rel < 0.32 (eta_e,rel > 3.09)
    Relativistic conversion check (D=0.05, gmin= 3.0): fQ= 13.5, |V_conv,rel/I|=0.0017%
    Relativistic conversion check (D=0.05, gmin=10.0): fQ= 32.6, |V_conv,rel/I|=0.0041%
    Relativistic conversion check (D=0.05, gmin=25.0): fQ= 41.5, |V_conv,rel/I|=0.0053%

  AGN validation (3C 279, Homan+09 arXiv:0902.0810): ell >= 0.50 => eta_e <= 2.00, X_b >= 99.891%

==============================================================================
PILLAR 3: UNIFIED CROSS-SCALE COMPOSITION & ENTRAINMENT PHASE TABLE
==============================================================================
  System / Scale                  | Class    | eta_e = n_e/n_p    | Energy Dom.       | Entrainment Lam / Role   
  -------------------------------------------------------------------------------------------------------------
  M87* horizon/funnel (<100 rg)   | AGN/MAD  | >10^3 (spine)      | Poynting (>90%)   | 0 (spine) -> O(1) sheath 
  3C 120 base/core (<pc)          | AGN/BLRG | >=31 (num)         | pairs+B >= p      | low (<<0.1)              
  3C 279 pc core                  | AGN/FSRQ | <=2 (ell>=0.5)     | protons (>95%)    | base/inner (<0.1)        
  FR II / blazar jets (pc-100kpc) | AGN/FRII | ~20 (<ge>~100)     | hot e+- (~62%)    | <0.01 (Lj>10^44)         
  FR I jets (0.1-4 kpc)           | AGN/FRI  | ->1 (baryon)       | protons+int.      | 0.10->1.25 (disrupt)     
  Cyg X-1 compact hard jet        | XRB/HMXB | ~1-100 (uncert.)   | B+e+- or p        | donor wind possible      
  MAXI J1820+070 compact jet      | XRB/LMXB | >>1 (pair-dom.)    | e+-+B (rad loss)  | stops <=4e13 cm          
  MAXI J1820+070 transient ej.    | XRB/LMXB | ~1 (10^4x gg def)  | protons (X_b~1)   | Lam0=0.62; ISM ~6e17cm   
  Swift J1727 compact jet         | XRB/LMXB | unconstrained      | sub-MAD (phi<<50) | l~1e14-1e15 cm           
  Swift J1727 flare (<1 d)        | XRB/LMXB | cold <295-417      | cold p (X_b>82%)  | f_rot~1e-3 (a) to 0.04(r)
  MAXI J1535/XTE1752/H1743 ej.    | XRB/LMXB | ~1 (baryon)        | protons (X_b~1)   | ISM swept ~0.1-1 pc      

  Key quantitative cross-checks:
    3C 120 pure-proton power / MAD ceiling: 31.0x => eta_e >= 31
    FR II hot-pair ratio (eta_e=20, <g_e>=100, G=10): R_E = P_e/P_p = 1.61 (leptonic matter share = 61.7%)
    MAXI J1820+070 transient pair-supply deficit: 3.0e+04x; transient/cooled-compact power ratio = 3.75e+04x; swept ISM mass at 4e17 cm (n=1e-3, phi=0.05) = 2.80e+23 g (Lam_swept=12.594)

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 7.51 s.
==============================================================================
```

---

## Sources

All sources below were verified directly against arXiv API/Crossref metadata and inspected in full LaTeX source, PDF, and/or arXiv records (full LaTeX sources and figures inspected directly for `2609.02533`, `2606.12356`, `2010.10234`, `2412.07945`, `1504.07534`, `2611.21401`, `2603.10122`, plus prior-round LaTeX/PDF verification of the remaining sources):

1. Matthews, J. H., Bell, A. R., & Blundell, K. M. (2020), *Particle acceleration in astrophysical jets*, New Astron. Rev. 89, 101543 — <https://arxiv.org/abs/2003.06587> (`arXiv:2003.06587`, Secs. 2, 7; DOI: `10.1016/j.newar.2020.101543`)
2. Blackman, E. G., & Lebedev, S. V. (2022/2020), *Persistent mysteries of jet engines, formation, propagation, and particle acceleration: have they been addressed experimentally?*, New Astron. Rev. 95, 101661 — <https://arxiv.org/abs/2009.08057> (`arXiv:2009.08057`, Sec. 3.2; DOI: `10.1016/j.newar.2022.101661`)
3. Kantzas, D., Markoff, S., Lucchini, M., Ceccobello, C., & Chatterjee, K. (2023), *Exploring the role of composition and mass-loading on the properties of hadronic jets*, MNRAS 520, 6017 — <https://arxiv.org/abs/2301.06382> (`arXiv:2301.06382`, Secs. 1–6, Apps. A–C; DOI: `10.1093/mnras/stad521`)
4. Chatterjee, K., Liska, M., Tchekhovskoy, A., & Markoff, S. B. (2019), *Accelerating AGN jets to parsec scales using general relativistic MHD simulations*, MNRAS 490, 2200 — <https://arxiv.org/abs/1904.03243> (`arXiv:1904.03243`, Secs. 2–4, Eqs. 3–4; DOI: `10.1093/mnras/stz2626`)
5. Hughes, A. K., Fender, R. P., Sivakoff, G. R., Cowie, F. J., Heywood, I., Matthews, J. H., Savard, K., Carotenuto, F., Russell, T. D., Wood, C. M., Baglio, M. C., Corbel, S., & Motta, S. E. (2026), *Spectropolarimetric detection of baryonic mass loading in a transient relativistic jet: application to the black hole X-ray binary Swift J1727.8$-$1613*, MNRAS 551, stag1283 — <https://doi.org/10.1093/mnras/stag1283> / <https://arxiv.org/abs/2607.05182> (`arXiv:2607.05182`)
6. Fichet de Clairfontaine, G., Perucho, M., Martí, J. M., & Kovalev, Y. Y. (2026), *Stellar mass loading drives dissipation and reacceleration in AGN jets: Explaining VLBI-Gaia offsets and constraining jet power*, A&A 711, A227 — <https://arxiv.org/abs/2606.12356> (`arXiv:2606.12356`, Secs. 2–3, Table 1, Fig. 3; DOI: `10.1051/0004-6361/202660436`)
7. Longo, B., Perucho, M., Martí, J. M., Bosch-Ramon, V., & Hoche, Y. (2026), *Stars as triggers of interstellar gas entrainment in relativistic jets*, A&A — <https://arxiv.org/abs/2609.02533> (`arXiv:2609.02533`, Secs. 2–3, Figs. 7–8)
8. Anglés-Castillo, A., Perucho, M., Martí, J. M., & Laing, R. A. (2021), *On the deceleration of Fanaroff-Riley Class I jets: mass loading of magnetized jets by stellar winds*, MNRAS 500, 1512 — <https://arxiv.org/abs/2010.10234> (`arXiv:2010.10234`, Secs. 2–3, Table 1, App. B Figs. B1 & B3; DOI: `10.1093/mnras/staa3291`)
9. Fichet de Clairfontaine, G., Perucho, M., Martí, J. M., & Kovalev, Y. Y. (2025), *Dynamic and Radiative Implications of Jet-Star Interactions in AGN Jets*, A&A 693, A270 — <https://arxiv.org/abs/2412.07945> (`arXiv:2412.07945`, Sec. 2; DOI: `10.1051/0004-6361/202451914`)
10. Komissarov, S. S., Porth, O., & Lyutikov, M. (2015), *Stationary Relativistic Jets*, Comput. Astrophys. Cosmol. 2, 9 — <https://arxiv.org/abs/1504.07534> (`arXiv:1504.07534`)
11. Praharaj, S., Liska, M. T. P., Markoff, S. B., Chatterjee, K., Ripperda, B., Sironi, L., & Lattimer, A. S. (2026), *Conditions for mass-loading: Investigating jet-disk material exchange in strongly magnetised accretion flows* — <https://arxiv.org/abs/2611.21401> (`arXiv:2611.21401`)
12. Cowie, F. J., & Fender, R. P. (2026), *Towards improved synchrotron self absorption energy estimates: accounting for inhomogeneous and non-spherical emitting regions* — <https://arxiv.org/abs/2606.11307> (`arXiv:2606.11307`)
13. Chow, A., Sironi, L., Ripperda, B., & Levinson, A. (2026), *The baryon content of magnetically arrested black hole disks and jets* — <https://arxiv.org/abs/2603.10122> (`arXiv:2603.10122`)
14. Medvedev, M. V., & Zdziarski, A. A. (2026), *Electron-positron cascade in magnetospheres of supermassive Kerr black holes and the origin of relativistic AGN jets* — <https://arxiv.org/abs/2602.00313> (`arXiv:2602.00313`)
15. Zdziarski, A. A., Wood, C. M., & Carotenuto, F. (2025), *A Novel Method of Modeling Extended Emission of Compact Jets: Application to Swift J1727.8-1613* — <https://arxiv.org/abs/2504.20962> (`arXiv:2504.20962`)
16. Carotenuto, F., Fender, R., Tetarenko, A. J., Corbel, S., Zdziarski, A. A., Shaik, G., Cooper, A. J., & Di Palma, I. (2024), *Constraining the physical properties of large-scale jets from black hole X-ray binaries and their impact on the local environment with blast-wave dynamical models* — <https://arxiv.org/abs/2405.16624> (`arXiv:2405.16624`)
17. Zdziarski, A. A., & Heinz, S. (2024), *The cause of the difference in the propagation distances between compact and transient jets in black-hole X-ray binaries* — <https://arxiv.org/abs/2403.15252> (`arXiv:2403.15252`)
18. Zdziarski, A. A., & Egron, E. (2022), *What are the Composition and Power of the Jet in Cyg X-1?*, ApJL 935, L4 — <https://arxiv.org/abs/2207.07864> (`arXiv:2207.07864`; DOI: `10.3847/2041-8213/ac81bf`)
19. Zdziarski, A. A., Phuravhathu, D. G., Sikora, M., Boettcher, M., & Chibueze, J. O. (2022), *The Composition and Power of the Jet of the Broad-Line Radio Galaxy 3C 120*, ApJL 928, L9 — <https://arxiv.org/abs/2202.11174> (`arXiv:2202.11174`; DOI: `10.3847/2041-8213/ac5b70`)
20. Sikora, M., Nalewajko, K., & Madejski, G. M. (2020), *On the significance of relativistically hot pairs in the jets of FR II radio galaxies*, MNRAS 499, 3749 — <https://arxiv.org/abs/2004.03606> (`arXiv:2004.03606`; DOI: `10.1093/mnras/staa3128`)
21. Dexter, J. (2016), *A public code for general relativistic, polarised radiative transfer around spinning black holes*, MNRAS 462, 115 — <https://arxiv.org/abs/1602.03184> (`arXiv:1602.03184`; DOI: `10.1093/mnras/stw1526`)
22. Laing, R. A., & Bridle, A. H. (2014), *Systematic properties of decelerating relativistic jets in low-luminosity radio galaxies*, MNRAS 437, 3405 — <https://arxiv.org/abs/1311.1015> (`arXiv:1311.1015`; DOI: `10.1093/mnras/stt2138`)
23. Ghisellini, G. (2012), *Electron positron pairs in blazar jets and gamma-ray loud radio-galaxies*, MNRAS 424, L26 — <https://arxiv.org/abs/1205.0549> (`arXiv:1205.0549`; DOI: `10.1111/j.1745-3933.2012.01280.x`)
24. Homan, D. C., Lister, M. L., Aller, H. D., Aller, M. F., & Wardle, J. F. C. (2009), *Full Polarization Spectra of 3C 279*, ApJ 696, 328 — <https://arxiv.org/abs/0902.0810> (`arXiv:0902.0810`; DOI: `10.1088/0004-637X/696/1/328`)
25. Hubbard, A., & Blackman, E. G. (2006), *Active galactic nuclei jet mass loading and truncation by stellar winds*, MNRAS 371, 1717 — <https://arxiv.org/abs/astro-ph/0604585> (`arXiv:astro-ph/0604585`; DOI: `10.1111/j.1365-2966.2006.10808.x`)

---

## Comparison with known results

### Unified Cross-Scale Composition and Entrainment Map

| System / Regime | Class | Primary Diagnostic | $\eta_e = n_e/n_p$ | Dominant Energy Carrier | Entrainment $\Lambda$ / Role | Published Basis |
|---|---|---|---|---|---|---|
| M87* horizon / funnel ($<100\,r_g$) | AGN (MAD) | GRMHD passive baryon tracers | $>10^3$ (spine); sheath mixed | Poynting ($>90\%$; sub-GJ 84–98%) | $0$ (spine) $\to O(1)$ sheath eruptions | `2603.10122`, `2611.21401` |
| 3C 120 base / core ($<\mathrm{pc}$) | AGN (BLRG) | $\gamma\gamma$ pairs vs $\dot{N}_e$; $P_i \le P_{\rm MAD}$ | $\ge 31$ (by number) | Pairs + $B$ ($\ge$ ions) | Low ($\Lambda \ll 0.1$) | `2202.11174`, `2602.00313` |
| 3C 279 pc core | AGN (FSRQ) | VLBA full-Stokes $IQUV$ | $\le 2$ ($\ell \ge 0.5$) | Protons ($X_b \ge 99.891\%$) | Base/inner ($\Lambda < 0.1$) | `0902.0810` |
| FR II / blazar jets (pc–100 kpc) | AGN (FR II) | Lobe calorimetry + Compton rocket | $\sim 20$ ($\langle\gamma_e\rangle \sim 100$) | Hot $e^\pm$ ($\mathcal{R}_E = 1.61$, $61.7\%$) | Negligible ($\Lambda < 0.01$, $L_j \gtrsim 10^{44}$) | `1205.0549`, `2004.03606` |
| FR I jets ($0.1\text{--}4\,\mathrm{kpc}$) | AGN (FR I) | VLA deceleration + stellar/ISM RMHD | $\to 1$ (baryon-dominated) | Protons + internal enthalpy | $\Lambda = 0.10 \to 1.25$ (disrupts) | `1311.1015`, `2010.10234`, `2606.12356`, `2609.02533` |
| Cyg X-1 compact hard jet | XRB (HMXB) | $\gamma\gamma$ pairs vs $\dot{N}_e$; nebula | $\sim 1\text{--}100$ (uncertain) | $B + e^\pm$ or ions | Donor wind loading possible | `2207.07864` |
| MAXI J1820+070 compact jet | XRB (LMXB) | $\gamma\gamma$ pairs vs $\dot{N}_e$, SANE | $\gg 1$ (pair-dominated) | $e^\pm + B$ ($3.75\times 10^4\times$ below MAD after cooling) | Stops at $\le 4\times 10^{13}\,\mathrm{cm}$ | `2403.15252` |
| MAXI J1820+070 transient ejecta | XRB (LMXB) | Blast-wave $M_0 \le 1.5\times 10^{22}\,\mathrm{g}$ + $3\times 10^4\times$ $\gamma\gamma$ deficit | $\sim 1$ ($X_b \approx 1$) | Protons ($\Lambda_0 = 0.625$) | ISM swept $\sim 6\times 10^{17}\,\mathrm{cm}$ | `2403.15252`, `2405.16624` |
| Swift J1727 compact jet | XRB (LMXB) | VLBA spatial profile, sub-MAD | Unconstrained | Sub-MAD ($\phi_{\rm BH} \ll 50$) | Extent $\sim 10^{14}\text{--}10^{15}\,\mathrm{cm}$ | `2504.20962` |
| Swift J1727 transient flare ($<1\,\mathrm{d}$) | XRB (LMXB) | L-band RM + $|V/I|<0.08\%$ 4-Stokes | Cold $\eta_e < 295\text{--}417$; rel. $\eta_e > 3.09$ or $B_\parallel < 9.7\,\mathrm{mG}$ | Cold protons ($X_b > 81.5\text{--}86.2\%$) | $f_{\rm rot} \sim 1.5\times 10^{-4}\text{--}2.0\times 10^{-3}$ (a) to $0.010\text{--}0.045$ (r) | `2607.05182` + **This work** |
| MAXI J1535 / XTE J1752 / H1743 ejecta | XRB (LMXB) | Blast-wave $M_0 \le 6\times 10^{22}\text{--}10^{24}\,\mathrm{g}$ | $\sim 1$ ($X_b \approx 1$) | Protons | ISM deceleration at $0.1\text{--}1\,\mathrm{pc}$ | `2405.16624` |

### Direct Comparison with Published Models and Simulations

1. **Chatterjee et al. (2019, `arXiv:1904.03243`) and Kantzas et al. (2023, `arXiv:2301.06382`):** Confirms that Kantzas et al.'s B10 mass-loaded jet fits use Chatterjee et al.'s cold magnetisation $\sigma_{\rm CLTM} = F_{\rm EM}/F_K$, for which $\mu = \gamma(1 + h + \sigma_{\rm CLTM})$ is algebraically exact ($5.882$ vs $5.839$ from Kantzas Eq. 38 at $x = 1.405$), while flagging only the notational mismatch with Kantzas et al.'s Section 2 hot-magnetisation definition (Eqs. 13 and 18). Our conservation-law relation $\mu(\Lambda) = 1 + (\Lambda_0+\Lambda)^{-1}$ complements their empirical B10 polynomials by guaranteeing strict monotonicity ($\mathrm{d}\mu/\mathrm{d}\Lambda < 0$) and explicit momentum-conserving deceleration/choking thresholds.
2. **Hubbard & Blackman (2006, `astro-ph/0604585`), Anglés-Castillo et al. (2021, `arXiv:2010.10234`), Fichet de Clairfontaine et al. (2026, `arXiv:2606.12356`), and Longo et al. (2026, `arXiv:2609.02533`):** Replaces Hubbard & Blackman's $1/\Gamma_0$ kinetic-only estimate with the exact $(2\Gamma_0^2)^{-1}$ dissipative deceleration scaling, proves the exact $w_0 = \Gamma_0$ heating/cooling separatrix observed in `2010.10234`, and derives the closed-form $M_A = 1$ **Magnetic Choking Wall** $\Lambda_{\rm choke}(u)$. In direct comparison with multi-dimensional and radially resolved simulations, our 1D single-zone models **do not reproduce** the exact simulation numbers and exhibit factor-of-$\sim 1.8\text{--}2\times$ disagreements whose causes are not closed in 1D:
   - Against **`arXiv:2606.12356`** at $L_j = 10^{43}\,\mathrm{erg\,s^{-1}}$, Theorem 2C gives $z(0.9c) = 905.4\,\mathrm{pc}$ ($r_{c,s} = 1.0\,\mathrm{kpc}$) and $> 2\,\mathrm{kpc}$ ($r_{c,s} = 0.5\,\mathrm{kpc}$) versus $\sim 500\,\mathrm{pc}$ in text ($443\text{--}576\,\mathrm{pc}$ in Fig. 3 right, $538\text{--}851\,\mathrm{pc}$ in Fig. 3 left); **the cause of this factor-of-2 difference remains unresolved** within our 1D ODE, as neither a partial $\mathrm{sech}((r/R_j)^8)$ sheared-power check ($545.4\,\mathrm{pc}$ at $r_{c,s}=1.0\,\mathrm{kpc}$ vs still $1029.4\,\mathrm{pc}$ at $0.5\,\mathrm{kpc}$), nor the Komissarov et al. (`1504.07534`) 1D($r,t$) integral equations ($957.0\,\mathrm{pc}$ / $>2\,\mathrm{kpc}$), nor the Choi–Wiita multi-species EOS closes the gap at both radii, and non-equilibrium 1D($r$) RMHD PDE dynamics are not computed here.
   - Against **`arXiv:2609.02533`**, Theorem 2A gives closed-tube $f_{\rm int} = 34.4\%\text{--}45.3\%$ ($31.9\%\text{--}43.5\%$ rounded) at $\chi = 0.25\text{--}0.50$, overshooting their simulated spine $15\text{--}20\%$; subtracting Fig. 8's measured $12.83\%$ spine-flux drop ($1.561 \to 1.361\times 10^{43}\,\mathrm{erg\,s^{-1}}$) corresponds to $f_{\rm lat,1D} = 0.396\text{--}0.597$ of our 1D kinetic loss and still leaves $f_{\rm int} = 21.6\%\text{--}32.5\%$ of $L_{j,0}$ ($24.7\%\text{--}37.3\%$ of reduced $L_{\rm spine}$), so **we state the cause of the mismatch as a hypothesis** (open-boundary lateral escape across $r = 8.4\,\mathrm{pc}$, incomplete 3D transverse mixing across $16\,\mathrm{pc}$, and non-zero axial momentum of diverted shear-layer gas).
3. **Hughes et al. (2026, `arXiv:2607.05182` / `stag1283`):** Extends their $\delta = 1$ Faraday-mass inference with exact relativistic Doppler beaming ($M_{\rm rot} \propto \delta^{-13/6}$, shifting receding masses up to $48\times$), derives the helical-field Faraday asymmetry test ($R_{\rm peak} < 1$, $R_\sigma > 1$, $\mathcal{A}_\phi > 1$) falsifying constant-mass ballistic approaching–receding pairs, closes the hidden cold $e^\pm$ pair loophole via exact 4-Stokes Faraday conversion ($\eta_{e,\rm cold} < 294.6\text{--}416.7 \ll 1836 \implies X_b > 81.5\%\text{--}86.2\%$), and uncovers the $6.18\times$ intrinsic Stokes-$V$ paradox yielding the equipartition-independent bound $M_{\rm rot}/(\ell_{\rm rel} f_{\rm net}) > 8.03\times 10^{21}\,\mathrm{g}\,\delta^{-2}$.
4. **Prior Physics Commons submissions:** Revision round 2 of GitHub issue `#11944` (`[PC-4768]`, the sole prior issue on PC-4768), addressing both Round-2 reviewer points (and retaining all Round-1 corrections) as detailed in `CHANGES.md`.
