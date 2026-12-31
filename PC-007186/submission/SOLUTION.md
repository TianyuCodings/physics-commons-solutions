## Result

We establish a unified, numerically converged, self-consistent treatment of $^1S_0$ hyperon pairing ($\Lambda$, $\Xi^-$, $\Xi^0$, $\Sigma^-$), neutrino cooling, relativistic $r$-mode instability windows, and binary neutron-star (BNS) inspiral bulk-viscous heating on the $2\,M_\odot$-compatible relativistic mean-field (RMF) hyperonic equation of state `FSU2H` (`arXiv:1708.08681`, comparing canonical repulsive-$U_\Sigma=+30\,\mathrm{MeV}$ `FSU2H-A`, $M_{\max}=2.027\,M_\odot$, against soft-$U_\Sigma=0\,\mathrm{MeV}$ `FSU2H-C`, where $\Sigma^-$ appears first at $0.315\,\mathrm{fm}^{-3}$). By combining the relativistic Khodel–Khodel–Clark $^1S_0$ BCS gap solver with (i) the full coupled-channel $(\Lambda\Lambda, N\Xi)$ near-physical-point lattice-QCD `HAL QCD (2020)` interaction (`arXiv:1912.08630`, Tables 2–4, exact 3-channel charge-basis $(\Lambda\Lambda, p\Xi^-, n\Xi^0)$ in-medium Schur-complement elimination with RMF energies and asymmetric Pauli blocking), (ii) a retarded Euclidean Matsubara random-phase approximation (RPA) induced pairing interaction built directly from the RMF thermodynamic Landau–Migdal matrix $f_{ab}(0)=\partial\mu_a/\partial n_b - \delta_{ab}/\nu_a$, Sherman–Morrison $e\mu$-screened Coulomb interactions, baryon spin-density fluctuations, and RPA-resummed Gor'kov–Melik-Barkhudarov (GMB) self-screening, and (iii) threshold-resolved piecewise composite Gauss–Legendre radial quadrature ($<0.07\%$ radial and $<0.21\%$ gap-density grid convergence), we obtain four main quantitative results:

1. **Opposite-Sign Medium-Polarization Dichotomy ($\Lambda$ Anti-Screening vs. $\Xi^-$ Screening) and Coupled-Channel $\Lambda\Lambda \leftrightarrow N\Xi$ Enhancement:**
   - **HAL QCD $\Lambda\Lambda$–$N\Xi$ reconciliation (`arXiv:1912.08630`):** Solving the exact $2\times 2$ coupled-channel $(\Lambda\Lambda, N\Xi)$ Schrödinger equation at the lattice masses of Table 1 reproduces the published $t/a=12$ central effective-range parameters $a_0 = -0.8070\,\mathrm{fm}$ (published $-0.81 \pm 0.23^{+0.00}_{-0.13}\,\mathrm{fm}$) and $r_{\rm eff} = 5.44\,\mathrm{fm}$ (published $5.47 \pm 0.78^{+0.09}_{-0.55}\,\mathrm{fm}$) as well as the $t/a=11, 13$ systematic shifts ($a_0 = -0.9370, -0.8286\,\mathrm{fm}$, i.e. $\Delta a_0 = -0.130\,\mathrm{fm}$; $r_{\rm eff} = 4.91, 5.45\,\mathrm{fm}$, i.e. $\Delta r_{\rm eff} = -0.53\,\mathrm{fm}$). Omitting the $\Lambda\Lambda \leftrightarrow N\Xi$ transition potential $\bar{V}^{\Lambda\Lambda}_{N\Xi}$ (single-channel $V^{\Lambda\Lambda}$ alone) weakens the $t/a=12$ scattering length to $a_0 = -0.6875\,\mathrm{fm}$ ($r_{\rm eff}=6.66\,\mathrm{fm}$).
   - **$\Lambda$ hyperons ($I=0$, $q=0$):** Because the $N\Lambda$ density-fluctuation vertex is large ($f_{n\Lambda}\approx 623\,\mathrm{MeV\,fm}^3$ at $n_b=0.50\,\mathrm{fm}^{-3}$), one-pion exchange is forbidden by isospin conservation ($|g_{N\Lambda}|\ll |g_{NN}|$), and the bare $\Lambda\Lambda$ attraction is weak, background baryon density fluctuations produce net **attractive anti-screening**. Under RMF effective masses ($m_\Lambda^*=564\text{--}712\,\mathrm{MeV}$), bare BCS pairing is **completely extinguished** ($\Delta_\Lambda^{\rm bare}=0.0000\,\mathrm{MeV}$ everywhere in `FSU2H-A` and `FSU2H-C`) for **both** single-channel and coupled-channel `HAL QCD` across $t/a=11,12,13$. Adding retarded Matsubara-RPA medium polarization **revives** $^1S_0$ $\Lambda$ superfluidity:
     - **Single-channel `HAL12-1ch` ($V^{\Lambda\Lambda}$ only, self-consistent $a_0=-0.688\,\mathrm{fm}$):** peaks at $\Delta_\Lambda = 0.3320\,\mathrm{MeV}$ ($T_c = 2.18\times 10^9\,\mathrm{K}$, nucleon bath) to $0.4023\,\mathrm{MeV}$ ($T_c = 2.65\times 10^9\,\mathrm{K}$, $\sigma^*$-balanced full bath) at $n_b = 0.56\,\mathrm{fm}^{-3}$ (or $0.3086\,\mathrm{MeV}$ if evaluated with $a_0 = -0.807\,\mathrm{fm}$ in GMB self-screening).
     - **Full coupled-channel `HAL12-cc` (in-medium 3-channel $(\Lambda\Lambda, p\Xi^-, n\Xi^0)$ with both $^{11}S_0$ and $^{31}S_0$ $N\Xi$ potentials, RMF single-particle energies, asymmetric Pauli blocking, and self-consistent $a_0=-0.807\,\mathrm{fm}$):** virtual $\Lambda\Lambda \leftrightarrow N\Xi$ transitions amplify the polarized $\Lambda$ gap by $2.34\times$ over `HAL12-1ch`, peaking at $\Delta_\Lambda = 0.7830\,\mathrm{MeV}$ ($T_c = 5.15\times 10^9\,\mathrm{K}$, nucleon bath, $n_b=0.60\,\mathrm{fm}^{-3}$) to **$0.9411\,\mathrm{MeV}$** ($T_c = 6.19\times 10^9\,\mathrm{K}$, full bath, Galitskii–Feynman `pp+hh` propagator, $n_b=0.64\,\mathrm{fm}^{-3}$; $0.9050\,\mathrm{MeV}$ with Bethe–Goldstone `pp`-only blocking; $0.6173\,\mathrm{MeV}$ at $n_b=0.48\,\mathrm{fm}^{-3}$). In-medium Pauli blocking, RMF effective-mass shifts, and isospin mixing with repulsive $^{31}S_0$ $N\Xi$ reduce the coupled-channel enhancement by $1.93\times$ relative to the unblocked vacuum Feshbach potential ($1.8206\,\mathrm{MeV}$ peak). The sensitivity band for `HAL12-cc` spans $0.3515\text{--}1.2175\,\mathrm{MeV}$ across $\alpha_{N\Lambda}\in[0.30, 0.00]$, $0.2787\,\mathrm{MeV}$ at quasiparticle strength $Z_\Lambda = 0.90$, and $0.9411\text{--}1.1688\,\mathrm{MeV}$ across $t/a=11,12,13$.
     - Medium polarization likewise amplifies Nagara-calibrated `ND2` by $2.24\times$ ($0.0570 \to 0.1276\,\mathrm{MeV}$) and `ESC00` ($0.5676 \to 0.7244\,\mathrm{MeV}$ at $0.36\,\mathrm{fm}^{-3}$, extending closure past $0.48\,\mathrm{fm}^{-3}$).
   - **$\Xi^-$ hyperons ($I=1/2$, $q=-1$):** Because $f_{N\Xi}\approx \frac{1}{2}f_{N\Lambda}$ yields $4\times$ weaker nucleon density-fluctuation attraction while charged $\Xi^-$ suffers screened Coulomb repulsion, OPE-allowed nucleon spin-fluctuation repulsion, and strong GMB self-screening from the near-unitary `ESC08c` attraction ($a_0=-7.25\,\mathrm{fm}$, `arXiv:1608.05192`), medium polarization produces net **repulsive screening**. The bare `ESC08c` peak ($\Delta_{\Xi^-}^{\rm bare} = 2.7707\,\mathrm{MeV}$, $2.1093\,\mathrm{MeV}$ at $n_b=0.48\,\mathrm{fm}^{-3}$) is suppressed by a factor of $2.10\text{--}8.51\times$: to $1.1402\,\mathrm{MeV}$ ($\alpha_{N\Xi}=0$, nucleon bath), $0.3254\,\mathrm{MeV}$ ($\alpha_{N\Xi}=0.25$, nucleon bath), and $1.3215\,\mathrm{MeV}$ peak / $0.2513\,\mathrm{MeV}$ at $0.48\,\mathrm{fm}^{-3}$ ($8.39\times$ reduction, $\sigma^*$-balanced full bath, $\alpha_{N\Xi}=0.25$), and is completely extinguished ($\Delta_{\Xi^-}=0$) if $\alpha_{N\Xi}\ge 0.50$.
   - **$\Xi^0$ and $\Sigma^-$ (Charge-State & Composition Dependence):** $\Xi^0$ remains unpopulated below $M_{\max}$ in both `FSU2H-A` and `FSU2H-C`. In `FSU2H-C` ($U_\Sigma=0\,\mathrm{MeV}$, where $\Sigma^-$ appears first at $0.315\,\mathrm{fm}^{-3}$ and pushes $\Xi^-$ to $0.89\,\mathrm{fm}^{-3}$), a repulsive `ESC08c` $\Sigma^-\Sigma^-$ interaction yields $\Delta_{\Sigma^-}=0.0000\,\mathrm{MeV}$ even with medium polarization, whereas an attractive SU(3) $\{27\}$-plet benchmark is screened from $1.3157\,\mathrm{MeV}$ (bare) to $0.9216\,\mathrm{MeV}$ peak ($0.6633\,\mathrm{MeV}$ at $0.48\,\mathrm{fm}^{-3}$). Early $\Sigma^-$ onset shifts `HAL12-cc` to $0.8071\,\mathrm{MeV}$ peak ($0.5466\,\mathrm{MeV}$ at $0.48\,\mathrm{fm}^{-3}$), shifts `ESC00` peak density from $0.36$ to $0.40\,\mathrm{fm}^{-3}$, and raises polarized `ESC00` at $0.48\,\mathrm{fm}^{-3}$ from $0.0536$ to $0.2009\,\mathrm{MeV}$.

2. **Converged Neutrino Cooling ($1.85\,M_\odot$ `FSU2H-A` Star, $n_{bc}=0.4898\,\mathrm{fm}^{-3}$, Below Nucleonic DUrca Onset $0.525\,\mathrm{fm}^{-3}$):**
   - Exact threshold-resolved quadrature ($N_r = 96, 192, 384$, max radial change $0.066\%$; threshold-clustered gap grid $N_{n_b}=32, 61, 113$, max density-grid change $0.204\%$) resolves the physical $\sim 100\,\mathrm{m}$ low-$k_{F\Xi^-}$ onset shell ($0.3818 \le n_b \lesssim 0.385\,\mathrm{fm}^{-3}$, $r_{\Xi^-}=5.505\,\mathrm{km}$) where $\Delta_{\Xi^-}^{\rm bare}(n_b)$ rises continuously from zero.
   - **Unpaired protons:** Reviving `HAL QCD` $\Lambda$ pairing reduces redshifted neutrino luminosity $L_\nu^\infty(10^8\,\mathrm{K})$ by $3.14\times$ for `Pol_HAL1_Xi_all` ($4.52\times 10^{38} \to 1.44\times 10^{38}\,\mathrm{erg\,s^{-1}}$) and by **$4.55\times$** for coupled-channel `Pol_HALcc_Xi_all` ($4.52\times 10^{38} \to 9.93\times 10^{37}\,\mathrm{erg\,s^{-1}}$), and at $5\times 10^7\,\mathrm{K}$ by $5.15\times$ (`Pol_HAL1`) and **$6.93\times$** (`Pol_HALcc`, $7.00\times 10^{36} \to 1.01\times 10^{36}\,\mathrm{erg\,s^{-1}}$), while boosting axial-vector hyperon PBF emission at $5\times 10^8\,\mathrm{K}$ by $759\text{--}1240\times$ ($5.26\times 10^{33} \to 3.99\text{--}6.52\times 10^{36}\,\mathrm{erg\,s^{-1}}$). For `ESC00`, polarization lowers $L_\nu^\infty(10^8\,\mathrm{K})$ by $3.54\times$ ($5.80\times 10^{37} \to 1.64\times 10^{37}\,\mathrm{erg\,s^{-1}}$) and by $6.00\times$ at $5\times 10^7\,\mathrm{K}$.
   - **With CCDK-like proton $^1S_0$ superconductivity (closing at $0.52\,\mathrm{fm}^{-3}$):** Proton pairing quenches $\Lambda \to p l \bar\nu_l$, exposing the competition between RPA-screened $\Delta_{\Xi^-}$ and RPA-revived $\Delta_\Lambda$ in the $\Xi^- \to \Lambda l \bar\nu_l$ direct Urca channel:
     - Even in **`Bare_HAL_Xi`** ($\Delta_\Lambda=0$, $\Delta_{\Xi^-}^{\rm bare}$), resolving the thin low-$k_{F\Xi^-}$ onset shell yields $L_\nu^\infty(10^8\,\mathrm{K}) = 9.95\times 10^{36}\,\mathrm{erg\,s^{-1}}$—already **$36.1\times$ brighter** than the constant-large-gap baseline `K26_Lam0_XiInf` ($\Delta_{\Xi^-}\to\infty$, $2.76\times 10^{35}\,\mathrm{erg\,s^{-1}}$).
     - **Single-channel `HAL12-1ch`:** RPA $\Xi^-$ screening widens the leaky shell ($18.5\times$ brighter than `K26_Lam0_XiInf` at $10^8\,\mathrm{K}$ for self-consistent $a_0=-0.688\,\mathrm{fm}$, $5.11\times 10^{36}\,\mathrm{erg\,s^{-1}}$, or $59.8\times$ brighter than `K26_Lam0_XiInf` at $a_0=-0.807\,\mathrm{fm}$, $1.65\times 10^{37}\,\mathrm{erg\,s^{-1}}$), but relative to properly resolved `Bare_HAL_Xi`, the revived $\Delta_\Lambda$ suppresses the onset shell so `Pol_HAL1 / Bare_HAL` is only $0.51\times$ (self-consistent $a_0=-0.688\,\mathrm{fm}$) to $1.66\times$ ($a_0=-0.807\,\mathrm{fm}$) at $10^8\,\mathrm{K}$, rising to $2.47\text{--}4.19\times$ at $2\times 10^8\,\mathrm{K}$ ($3.48\text{--}5.91\times 10^{39}$ vs. $1.41\times 10^{39}\,\mathrm{erg\,s^{-1}}$).
     - **Coupled-channel `HAL12-cc` and `Pol_ESC_Xi_all`:** Once $\Lambda\Lambda \leftrightarrow N\Xi$ coupling is included (`Pol_HALcc_Xi_all`), the stronger $\Lambda$ gap ($\Delta_\Lambda = 0.18\text{--}0.62\,\mathrm{MeV}$ inside the $\Xi^-$ core) **completely closes the $\Xi^- \to \Lambda$ cooling leak**, lowering $L_\nu^\infty(10^8\,\mathrm{K})$ by **$86.5\times$** relative to `Bare_HAL_Xi` down to $1.15\times 10^{35}\,\mathrm{erg\,s^{-1}}$ ($2.40\times$ below `K26_Lam0_XiInf`, and $1.14\times 10^{29}\,\mathrm{erg\,s^{-1}}$ at $5\times 10^7\,\mathrm{K}$). Similarly, `Pol_ESC_Xi_all` suppresses $L_\nu^\infty(10^8\,\mathrm{K})$ by $59.6\times$ below `Bare_HAL_Xi` to $1.67\times 10^{35}\,\mathrm{erg\,s^{-1}}$.

3. **Converged Dual-Regime Shift of $r$-Mode Instability Windows ($1.85\,M_\odot$ `FSU2H-A`, Extending `arXiv:1911.08407` & `arXiv:2508.04226`):**
   - Computing exact 4-fermion Fourier-convolution superfluid reduction factors $\mathcal{R}(v_1,v_2,v_3,v_4)$ across all five weak non-leptonic channels and direct `FSU2H` thermodynamic bulk viscosity ($\zeta_{\max}/\zeta_{\max}^{\rm fit}=1.33$ at $n_b=0.45\,\mathrm{fm}^{-3}$, reproducing the $1.4$ `FSU2H` factor of `arXiv:2608.28000`) on our threshold-resolved radial grid shows that replacing the $\Delta_\Lambda=0$ assumption of `arXiv:2508.04226` shifts $\nu_c(T^\infty)$ in opposite directions in cold vs. warm stars:
     - **Cold LMXB regime ($3\times 10^7\text{--}10^8\,\mathrm{K}$):** `Pol_HAL1_Xi_all` lowers $\nu_c$ by $152\text{--}229\,\mathrm{Hz}$ ($704.5 \to 483.2\,\mathrm{Hz}$ at $3\times 10^7\,\mathrm{K}$; $893.9 \to 664.5\,\mathrm{Hz}$ at $5\times 10^7\,\mathrm{K}$; $1095.6 \to 944.0\,\mathrm{Hz}$ at $10^8\,\mathrm{K}$), coupled-channel `Pol_HALcc_Xi_all` lowers $\nu_c$ by **$227\text{--}277\,\mathrm{Hz}$** ($450.8, 616.7, 869.0\,\mathrm{Hz}$), and `Pol_ESC_Xi_all` lowers $\nu_c$ to $234.7, 313.2, 420.2\,\mathrm{Hz}$ (compared with `Bare_ESC_Xi`: $272.4, 366.4, 496.6\,\mathrm{Hz}$, where properly resolving the thin outer $\Lambda$ onset shell at $r_\Lambda=7.013\,\mathrm{km}$ sustains higher bulk viscosity than coarse grids).
     - **Warm/hot overdamped regime ($T^\infty \ge 2\times 10^8\,\mathrm{K}$, where $\lambda_{\rm norm} > \lambda_{\max}$):** $\Lambda$ superfluidity pulls $\lambda$ back toward the $\lambda = \lambda_{\max}$ resonance, **increasing** $\nu_c$ from $803.9 \to 922.3\,\mathrm{Hz}$ ($+118.4\,\mathrm{Hz}$) at $2\times 10^8\,\mathrm{K}$ for `Pol_HAL1_Xi_all`; from $803.9 \to 901.9\,\mathrm{Hz}$ ($2\times 10^8\,\mathrm{K}$), $547.2 \to 753.1\,\mathrm{Hz}$ ($+205.9\,\mathrm{Hz}$ at $3\times 10^8\,\mathrm{K}$), and $329.0 \to 380.8\,\mathrm{Hz}$ ($5\times 10^8\,\mathrm{K}$) for `Pol_HALcc_Xi_all`; and by $2.15\text{--}2.78\times$ at $5\times 10^8\text{--}10^9\,\mathrm{K}$ for `Bare_ESC_Xi` ($913.4\,\mathrm{Hz}$ at $5\times 10^8\,\mathrm{K}$) and `Pol_ESC_Xi_all` ($804.5\,\mathrm{Hz}$ at $5\times 10^8\,\mathrm{K}$; $353.4\,\mathrm{Hz}$ at $10^9\,\mathrm{K}$).

4. **Converged BNS Inspiral Bulk-Viscous Heating and Phase-Shift Suppression ($1.85 + 1.4\,M_\odot$ on `FSU2H-A`, Extending `arXiv:2608.28000`):**
   - Integrating the coupled heating and phase-shift ODEs from $\nu_{\rm GW}=10$ to $1000\,\mathrm{Hz}$ ($T_{\rm init}^\infty=10^7\,\mathrm{K}$, converged to $0.21\%$ from $(N_r=64,N_T=36)$ to $(N_r=96,N_T=48)$) reproduces `arXiv:2608.28000`'s normal-$\Lambda$ baseline (`K26_Lam0_XiInf`: $T_{\rm final}^\infty = 4.972\times 10^8\,\mathrm{K}$, $\Delta\phi_{\rm diss} = 5.592\times 10^{-4}\,\mathrm{rad}$).
   - Once the continuous outer $\Lambda$ onset shell ($n_b \in [0.3344, 0.338]\,\mathrm{fm}^{-3}$, $r \approx 7.0\,\mathrm{km}$, where $\Delta_\Lambda \to 0$ seeds initial tidal heating) is resolved, **none** of the models suffer complete thermal lockout at $10^7\,\mathrm{K}$. Instead, stronger $\Lambda$ pairing delays passage through the bulk-viscosity resonance $\lambda = \lambda_{\max}$ to higher orbital frequencies $\omega$, separating thermal heating from integrated GW phase shift:
     - `Pol_HAL1_Xi_all` stays virtually unchanged ($T_{\rm final}^\infty = 4.998\times 10^8\,\mathrm{K}$, $\Delta\phi_{\rm diss} = 5.581\times 10^{-4}\,\mathrm{rad}$).
     - Coupled-channel `Pol_HALcc_Xi_all` reaches a **$14.8\%$ higher** core temperature ($T_{\rm final}^\infty = 5.707\times 10^8\,\mathrm{K}$, $\Delta\phi_{\rm diss} = 5.842\times 10^{-4}\,\mathrm{rad}$).
     - `Bare_ESC_Xi` heats **$55.7\%$ higher** ($T_{\rm final}^\infty = 7.739\times 10^8\,\mathrm{K}$) while cutting $\Delta\phi_{\rm diss}$ by $1.92\times$ ($2.917\times 10^{-4}\,\mathrm{rad}$), and `Pol_ESC_Xi_all` ignites late to $T_{\rm final}^\infty = 4.264\times 10^8\,\mathrm{K}$ while suppressing the GW phase shift by **$9.44\times$** ($\Delta\phi_{\rm diss} = 5.926\times 10^{-5}\,\mathrm{rad}$; note that during strongly suppressed late ignition the subthermal approximation $\delta\mu \ll 2\pi T$ becomes marginal, as also noted for neutron superfluidity in `arXiv:2608.28000`).

---

## Claim

improvement of the published record

---

## Which open part

This work directly addresses the two open components of **PC-7186** restated in *Superfluidity and Vortex Dynamics in Neutron Stars* (`arXiv:2609.01022`, lines 615–636, 704–706):

1. **In-medium polarization, coupled-channel $\Lambda\Lambda \leftrightarrow N\Xi$ mixing, and self-energy modifications of $^1S_0$ hyperon pairing gaps ($\Lambda, \Xi^-, \Xi^0, \Sigma^-$)**—explicitly identified in `arXiv:2609.01022` as *"largely unexplored in the hyperonic sector"* and omitted in prior RMF/CDFT BCS calculations (`arXiv:1002.0204`, `arXiv:1712.00584`, `arXiv:2310.01922`, `arXiv:2612.22456`)—including the first integration of the full near-physical-point coupled-channel lattice-QCD `HAL QCD (2020)` $(\Lambda\Lambda, N\Xi)$ potentials (`arXiv:1912.08630`, Tables 2–4) with coupled multi-component Matsubara-RPA polarization and charge-state/composition scans (`FSU2H-A` vs. `FSU2H-C`).
2. **Self-consistent, threshold-converged propagation of medium-polarized hyperon gaps into both neutrino cooling and rotational/tidal hyperon bulk viscosity**, lifting the normal-$\Lambda$ ($\Delta_\Lambda=0$, $\Delta_{\Xi^-}\to\infty$) assumption explicitly adopted in the 2025–2026 hyperonic $r$-mode (`arXiv:2508.04226`) and BNS inspiral (`arXiv:2608.28000`) studies on the same `FSU2H` EOS.

What remains open (making this an improvement of the published record rather than a full solution) is the experimental and lattice-QCD uncertainty in bare $\Xi\Xi$, $\Sigma\Sigma$, and $N\Lambda/N\Xi$ spin-dependent interactions, hidden-strangeness $\sigma^*$ couplings, suprathermal ($\delta\mu \gtrsim 2\pi T$) bulk viscosity during strongly paired inspirals, and full Eliashberg/three-body-force calculations beyond RMF + Matsubara-RPA.

---

## Derivation

### 1. Hyperonic RMF EOS (`FSU2H`) and Thermodynamic Landau–Migdal Matrix

We adopt the $2\,M_\odot$-compatible `FSU2H` Lagrangian (`arXiv:1708.08681`, Table 1 & Eqs. (lagran), (couplings), (sigma)) with $m_N=939.0$, $m_\sigma=497.479$, $m_\omega=782.500$, $m_\rho=763.000$, $m_\phi=1020.0\,\mathrm{MeV}$, $g_{\sigma N}^2=102.7200$, $g_{\omega N}^2=169.5315$, $g_{\rho N}^2=197.2692$, $\kappa=4.0014\,\mathrm{MeV}$, $\lambda=-0.013298$, $\zeta=0.008$, $\Lambda_\omega=0.045$. Vector hyperon couplings follow flavor SU(6) with the $20\%$ Nagara reduction of $g_{\phi\Lambda}$: $x_{\omega\Lambda}=x_{\omega\Sigma}=2/3$, $x_{\omega\Xi}=1/3$, $x_{\phi\Lambda}=-0.8\sqrt{2}/3$, $x_{\phi\Sigma}=-\sqrt{2}/3$, $x_{\phi\Xi}=-2\sqrt{2}/3$. Scalar couplings match $U_\Lambda^{(N)}(n_0)=-28\,\mathrm{MeV}$ ($x_{\sigma\Lambda}=0.611$) and $U_\Xi^{(N)}(n_0)=-18\,\mathrm{MeV}$ ($x_{\sigma\Xi}=0.316$). We compare:
- **`FSU2H-A` (canonical repulsive $\Sigma$):** $U_\Sigma^{(N)}(n_0)=+30\,\mathrm{MeV}$ ($x_{\sigma\Sigma}=0.4609$, $x_{\rho\Sigma}=2$), giving exact species onsets $n_{b,\Lambda}^{\rm on}=0.33444\,\mathrm{fm}^{-3}$, $n_{b,\Xi^-}^{\rm on}=0.38176\,\mathrm{fm}^{-3}$, and $\Sigma^-$ pushed to $0.575\,\mathrm{fm}^{-3}$ (pure $npe\mu\Lambda\Xi^-$ core throughout $M \le 1.90\,M_\odot$, matching `arXiv:1911.08407`, `arXiv:2508.04226`, `arXiv:2608.28000`).
- **`FSU2H-C` (soft $\Sigma$ upper bound of `arXiv:1708.08681`):** $U_\Sigma^{(N)}(n_0)=0\,\mathrm{MeV}$ ($x_{\sigma\Sigma}=0.541$, $x_{\rho\Sigma}=1$), where $\Sigma^-$ appears first at $0.315\,\mathrm{fm}^{-3}$, $\Lambda$ at $0.350\,\mathrm{fm}^{-3}$, and $\Xi^-$ is suppressed until $0.890\,\mathrm{fm}^{-3}$.

Linearizing the RMF meson field equations at $q=0$ around $\beta$-equilibrium yields the static spin-independent particle–hole Landau–Migdal matrix (in $\mathrm{MeV\,fm}^3$):
$$f_{ab}(0) = (\hbar c)^3 \left[ -\frac{x_{\sigma a}\frac{m_a^*}{E_{Fa}^*} \, x_{\sigma b}\frac{m_b^*}{E_{Fb}^*}}{M_\sigma^2} + \begin{pmatrix}x_{\omega a} & x_{\rho a} I_{3a}\end{pmatrix} \mathbf{M}_V^{-2} \begin{pmatrix}x_{\omega b} \\ x_{\rho b} I_{3b}\end{pmatrix} + \frac{x_{\phi a} x_{\phi b}}{M_\phi^2} \right],$$
where $M_\sigma^2 = m_\sigma^2/g_{\sigma N}^2 + \kappa S + \frac{1}{2}\lambda S^2 + \sum_c x_{\sigma c}^2 (\partial n_{s,c}/\partial m_c^*)_{k_{Fc}}$ incorporates scalar-density self-screening and $\mathbf{M}_V^2$ is the $2\times 2$ $(\omega,\rho)$ mass matrix coupled by $4\Lambda_\omega W R$. By exact thermodynamic differentiation of $\mu_a = E_{Fa}^* + \Sigma_a^0$, this satisfies
$$f_{ab}(0) = \left(\frac{\partial \mu_a}{\partial n_b}\right)_{\{n_{c\ne b}\}} - \frac{\delta_{ab}}{\nu_a}, \qquad \nu_a = \frac{k_{Fa} E_{Fa}^*}{\pi^2 \hbar^2 c^2},$$
verified numerically to relative error $5.46\times 10^{-9}$ across $(n,p,\Lambda,\Xi^-)$ at $n_b=0.50\,\mathrm{fm}^{-3}$, with $\partial\mu/\partial n$ strictly positive definite ($\lambda_{\min} = 370.4\,\mathrm{MeV\,fm}^3 > 0$).

### 2. Coupled-Channel HAL QCD $(\Lambda\Lambda, N\Xi)$ Interaction and In-Medium Schur Elimination

In `arXiv:1912.08630`, the $^{11}S_0$ ($I=0, S=0$) $\Lambda\Lambda$ interaction is extracted as a $2\times 2$ coupled-channel potential coupling $|\Lambda\Lambda\rangle$ to $|N\Xi; I=0\rangle = \frac{1}{\sqrt{2}}(|p\Xi^-\rangle - |n\Xi^0\rangle)$:
- Diagonal $V^{\Lambda\Lambda}(r)$ (Table 2): two short-range repulsive Gaussians plus a squared Yukawa two-pion tail $\lambda_2^{\Lambda\Lambda}[\mathcal{Y}(\rho_2^{\Lambda\Lambda}, m_\pi, r)]^2$, where $\mathcal{Y}(\rho, m, r)=(1-e^{-r^2/\rho^2})e^{-mr}/r$ and $m_\pi = 146\,\mathrm{MeV}$.
- Off-diagonal Hermitian transition $\bar{V}^{\Lambda\Lambda}_{N\Xi}(r)$ (Table 3): two short-range Gaussians plus a single-kaon Yukawa tail $\lambda_1\mathcal{Y}(\rho_1, m_K, r)$ with $m_K = 525\,\mathrm{MeV}$.
- Diagonal $V^{N\Xi}(^{11}S_0)$ and $V^{N\Xi}(^{31}S_0)$ (Table 4): three Gaussians plus one-pion and two-pion Yukawa terms; $^{11}S_0$ is strongly attractive (near unitarity with a virtual pole), whereas $^{31}S_0$ ($I=1$) is strongly repulsive.

Solving the coupled-channel Schrödinger equation in vacuum with Table 1 lattice masses ($m_N=955.3, m_\Lambda=1139.8, m_\Xi=1355.2\,\mathrm{MeV}$) reproduces Eq. (12) of `arXiv:1912.08630` ($a_0=-0.8070\,\mathrm{fm}$, $r_{\rm eff}=5.44\,\mathrm{fm}$ at $t/a=12$; $a_0=-0.9370, -0.8286\,\mathrm{fm}$ at $t/a=11, 13$), and is identically matched in momentum space ($a_0=-0.8070\,\mathrm{fm}$ to $<10^{-4}\,\mathrm{fm}$) by the Feshbach-eliminated effective potential.

In asymmetric neutron-star matter ($k_{Fn} \gg k_{Fp} > k_{F\Xi^-}$, $k_{F\Xi^0}=0$), asymmetric Pauli blocking breaks isospin degeneracy between $|p\Xi^-\rangle$ and $|n\Xi^0\rangle$ and mixes the $^{11}S_0$ and $^{31}S_0$ $N\Xi$ potentials. Writing the coupled $^1S_0$ BCS gap equations in the 3-channel charge basis $(\Lambda\Lambda, p\Xi^-, n\Xi^0)$—where neither $p\Xi^-$ nor $n\Xi^0$ condenses due to Fermi-surface mismatch ($k_{Fp}\ne k_{F\Xi^-}$, $k_{F\Xi^0}=0$), so $\Delta_{p\Xi^-}, \Delta_{n\Xi^0}$ enter linearly—we eliminate the two $N\Xi$ charge channels exactly via the Schur complement:
$$V_{\rm eff}^{\Lambda\Lambda}(k,k') = V_{0}^{\Lambda\Lambda}(k,k') - \mathbf{V}_{1c}(k,\cdot)\,\mathbf{K}_c\,\big(\mathbf{I} + \mathbf{V}_{cc}\mathbf{K}_c\big)^{-1}\,\mathbf{V}_{c1}(\cdot,k'),$$
where $\mathbf{V}_{1c} = \frac{1}{\sqrt{2}}(+V_0^{\Lambda\Lambda, N\Xi},\, -V_0^{\Lambda\Lambda, N\Xi})$, the $(p\Xi^-, n\Xi^0)$ block is
$$\mathbf{V}_{cc} = \frac{1}{2}\begin{pmatrix} V_0^{N\Xi}(^{11}S_0)+V_0^{N\Xi}(^{31}S_0) & V_0^{N\Xi}(^{31}S_0)-V_0^{N\Xi}(^{11}S_0) \\ V_0^{N\Xi}(^{31}S_0)-V_0^{N\Xi}(^{11}S_0) & V_0^{N\Xi}(^{11}S_0)+V_0^{N\Xi}(^{31}S_0) \end{pmatrix},$$
and the in-medium $N\Xi$ pair propagator weight at $E_{\rm pair}=2\mu_\Lambda = 2\mu_n$ is
$$K_{ab}(q) = \frac{2}{\pi} q^2 dq\,\frac{1 - n_a(q) - n_b(q)}{E_a(q) + E_b(q) - 2\mu_\Lambda}, \qquad E_a(q) = \sqrt{(\hbar c q)^2 + m_a^{*2}} + \Sigma_a^0.$$
Because $k_{Fp} > k_{F\Xi^-}$ throughout the core, $1 - n_p(q) - n_{\Xi^-}(q)$ vanishes identically on $[k_{F\Xi^-}, k_{Fp}]$, keeping $|E_p(q)+E_{\Xi^-}(q)-2\mu_\Lambda|$ strictly bounded away from zero everywhere $K_{p\Xi^-}(q)\ne 0$. Comparing this Galitskii–Feynman (`pp+hh`) propagator against Bethe–Goldstone `pp`-only blocking ($\theta(q>\max(k_{Fa},k_{Fb}))$) changes the peak gap by only $3.8\%$ ($0.9411$ vs. $0.9050\,\mathrm{MeV}$). Because this $s$-channel strangeness-transferring ($K$-exchange) box-and-ladder resummation is topologically distinct from the $t$-channel strangeness-conserving ($\Delta S=0$) particle–hole RPA rings below, there is no double-counting.

### 3. Retarded Matsubara-RPA + Coulomb-Screened + GMB Induced Pairing Interaction

To avoid both double-counting the vacuum $YY$ potential and the unphysical infinite-Debye-frequency artifact of static ($\Omega=0$) RPA at high pairing momenta $k \gg k_{FY}$, we evaluate the bath particle–hole bubbles on the Euclidean Matsubara axis $i\Omega$ with energy transfer scale $\Omega(k,k') = |\xi_Y(k)| + |\xi_Y(k')|$ ($\xi_Y(k) = \sqrt{(\hbar c k)^2 + m_Y^{*2}} - E_{FY}^*$). Each species $a$ uses the exact 3D Matsubara Lindhard function ($x=q/k_{Fa}$, $u=\Omega/(\hbar c q v_{Fa})$, $v_{Fa}=\hbar c k_{Fa}/E_{Fa}^*$):
$$U_{\rm dyn}(x, u) = \frac{1}{2}\!\left[1 - u\left(\arctan\frac{1+x/2}{u} + \arctan\frac{1-x/2}{u}\right) + \frac{1-x^2/4+u^2}{2x}\ln\frac{(1+x/2)^2+u^2}{(1-x/2)^2+u^2}\right],$$
satisfying the exact $f$-sum rule $U_{\rm dyn}(q\to 0, i\Omega) = (q v_{Fa})^2/(3\Omega^2)$. Separating the external bath ($a,b\ne Y$, including $e^-, \mu^-$ with Coulomb interaction $V_C(q)=4\pi\alpha\hbar c/q^2$) from self-polarization ($a=b=Y$) and applying the Sherman–Morrison rank-1 identity (evaluated via the nonsingular form $(\mathbf{\chi}_0^{-1}+\mathbf{F})^{-1} = \mathbf{\chi}_0(\mathbf{I}+\mathbf{F}\mathbf{\chi}_0)^{-1}$) gives:
$$V_{\rm ind}^{YY}(q, i\Omega) = \underbrace{-\mathbf{f}_{Yb}^T \mathbf{A}_d^{-1}\mathbf{f}_{Yb} + \frac{\big(q_Y - \mathbf{q}_b^T\mathbf{A}_d^{-1}\mathbf{f}_{Yb}\big)^2}{V_C(q)^{-1} + \mathbf{q}_b^T \mathbf{A}_d^{-1}\mathbf{q}_b}}_{V_{\rm bath, dens + Coul}(q, i\Omega)} + \underbrace{3\,\mathbf{g}_{Yb}^T \big[\mathbf{\chi}_{0,b}^{-1} + \mathbf{G}_b\big]^{-1}\mathbf{g}_{Yb}}_{V_{\rm bath, spin}(q, i\Omega)} + \underbrace{\frac{\frac{1}{2}|v_{\rm eff}^{YY}(q)|^2 \chi_0^Y(q, i\Omega)}{1 + \frac{1}{2}|v_{\rm eff}^{YY}(q)|\chi_0^Y(q, i\Omega)}}_{V_{\rm self, GMB}(q, i\Omega)},$$
with $\mathbf{F}_{\rm strong}(q)=\mathbf{f}(0)/(1+q^2/m_\omega^2)$ ($75\%$ off-diagonal $Y\ne Y'$ $\phi$ reduction in `bath_mode="all"` to reflect Nagara $\sigma^*$–$\phi$ cancellation; pure nucleon bath `bath_mode="nuc"` reported independently), $G_0^{nn}=0.8$, $g_{np}=0.3g_{nn}$ (`arXiv:1802.00017`), $g_{NY}=\alpha_{NY}g_{nn}$ ($\alpha_{N\Lambda}=0.15\in[0,0.30]$, $\alpha_{N\Xi}=0.25\in[0,0.50]$, $\alpha_{N\Sigma}=0.50$), and Galitskii–Feynman self-screening vertex $v_{\rm eff}^{YY}(0)=(4\pi\hbar^2/m_Y^*)a_0^{YY}/(1+\frac{2}{\pi}k_{FY}|a_0^{YY}|)$ using each potential's self-consistent scattering length ($a_0 = -0.688\,\mathrm{fm}$ for `HAL12-1ch`, $-0.807\,\mathrm{fm}$ for `HAL12-cc`, $-1.00\,\mathrm{fm}$ for `ND2`, $-1.50\,\mathrm{fm}$ for `ESC00`, $-7.25\,\mathrm{fm}$ for `ESC08c` $\Xi\Xi$). Projecting $V_{\rm ind}^{YY}$ onto $^1S_0$ and adding to $V_0^{\rm bare}$ (or $V_{\rm eff}^{\Lambda\Lambda}$), we solve the relativistic $^1S_0$ BCS gap equation
$$\Delta(k) = -\frac{1}{\pi}\int_0^{k_{\max}} dk'\, k'^2 \big[V_0^{\rm bare}(k,k') + V_0^{\rm ind}(k,k')\big] \frac{\Delta(k')}{\sqrt{\xi_Y(k')^2 + \Delta(k')^2}}$$
via the exact Khodel–Khodel–Clark decomposition ($\phi(k)=V_0(k,k_F)/V_0(k_F,k_F)$, $W=V_0-V_{FF}\phi\phi^T$).

### 4. Threshold-Resolved Relativistic TOV Structure, Neutrino Cooling, $r$-Modes & BNS Inspiral

We integrate the relativistic TOV equations for `FSU2H-A` with a high-resolution EOS table ($\Delta n_b = 5\times 10^{-4}\,\mathrm{fm}^{-3}$ across $0.33\text{--}0.42\,\mathrm{fm}^{-3}$) and `dense_output=True` (`rtol=1e-9, atol=1e-12, max_step=50 m`). Because $^1S_0$ gaps turn on steeply near $k_{FY}\to 0^+$ while direct Urca and non-leptonic channels open at sharp momentum-triangle boundaries, we locate every threshold density and radius to $10^{-7}\,\mathrm{fm}^{-3}$ / $0.1\,\mathrm{cm}$:
- $n_{b,\Lambda}^{\rm on}=0.33444\,\mathrm{fm}^{-3}$ ($r_\Lambda = 7.0128\,\mathrm{km}$), $\Lambda\to p e$ ($0.33508$), $\Lambda\to p \mu$ ($0.33850$),
- $n_{b,\Xi^-}^{\rm on}=0.38176\,\mathrm{fm}^{-3}$ ($r_{\Xi^-} = 5.5051\,\mathrm{km}$), $\Xi^-\to\Lambda e$ ($0.38178$, $5.5044\,\mathrm{km}$), $\Xi^-\to\Lambda \mu$ ($0.38296$, $5.4695\,\mathrm{km}$).

All radial integrals use deterministic piecewise composite Gauss–Legendre quadrature split at every threshold radius ($N_r = 96, 192, 384$), paired with logarithmically clustered gap-density tables near both $n_{b,\Lambda}^{\rm on}$ and $n_{b,\Xi^-}^{\rm on}$ ($N_{n_b} = 32, 61, 113$).

- **Neutrino cooling (`arXiv:astro-ph/0012122`, `arXiv:1712.00584`):** $L_\nu^\infty = \int_0^{R_{\rm core}} 4\pi r^2 e^{\Lambda} e^{2\Phi} (Q_{\rm DU} + Q_{\rm PBF} + Q_{\rm MU})\,dr$ with exact 2D two-species $^1S_0$ reduction factor $R_{AA}^{(D)}(v_1,v_2)$, YLS99 $v(\tau)=\Delta(T)/k_BT$, and axial-vector hyperon PBF ($c_A(\Lambda)=-0.73$, $c_A(\Xi^-)=-0.58$, $\zeta_A=6/7$, $N_\nu=3$).
- **Hyperon bulk viscosity, $r$-modes & BNS inspiral heating (`arXiv:1911.08407`, `arXiv:2508.04226`, `arXiv:2608.28000`):** Direct `FSU2H-A` thermodynamic derivatives give $\zeta_{\max}\omega$ and $\lambda_{\max}/\omega$ at fixed $(y_e,y_\mu)$ and equilibrated $2\Lambda\leftrightarrow\Xi^-+p$. All five weak non-leptonic channels use `arXiv:1911.08407` Table 3 matrix factors multiplied by the exact 4-fermion Fourier-convolution reduction factor
$$\mathcal{R}(v_1,v_2,v_3,v_4) = \frac{3}{2\pi^3}\int_0^\infty dt\,\prod_{k=1}^4 g(t; v_k), \qquad g(t; v) = \int_0^\infty dx\,\frac{\cos\!\left(t\sqrt{x^2+v^2}\right)}{\cosh\!\left(\frac{1}{2}\sqrt{x^2+v^2}\right)}.$$
From $\mathrm{Re}\,\zeta = \zeta_{\max}\frac{2\lambda/\lambda_{\max}}{1+(\lambda/\lambda_{\max})^2}$ we solve the $l=2$ $r$-mode balance $\tau_{\rm GW}^{-1}(\nu)=\tau_\zeta^{-1}(\nu,T^\infty)+\tau_\eta^{-1}(T^\infty)$ and integrate the `arXiv:2608.28000` BNS inspiral ODEs $C_{\rm hyp}(T^\infty)dT^\infty/dt=-\dot{E}_{\rm diss}$, $d\Delta\phi_{\rm diss}/dt=-2\Omega\dot{E}_{\rm diss}/\dot{E}_{\rm orb}$ from $\nu_{\rm GW}=10$ to $1000\,\mathrm{Hz}$ on a threshold-resolved hyperon-core quadrature grid.

---

## Verification

`verify.py` is a self-contained Python 3 script (`stdlib` + `numpy` + `scipy` only, no network, thread-capped with `OPENBLAS/OMP/MKL/NUMEXPR_NUM_THREADS=1` before `import numpy`). Its full output is saved in `verify_output.txt`. It verifies:

- **Suite 1 (Published Benchmarks, HAL QCD Reconciliation & Identities):** `FSU2H-A` $P,\varepsilon$ at $4n_0, 5n_0$ within $<1\%$ of `arXiv:1708.08681`; exact 1-channel vs. 2-channel $(\Lambda\Lambda, N\Xi)$ `HAL QCD` ERE across $t/a=11,12,13$ reproducing `arXiv:1912.08630` Eq. (12) ($a_0=-0.8070\,\mathrm{fm}$, $r_{\rm eff}=5.44\,\mathrm{fm}$ at $t/a=12$; $\Delta a_0=-0.130\,\mathrm{fm}$ at $t/a=11$) and momentum-space Feshbach cross-check ($-0.8070\,\mathrm{fm}$); `ESC08c` $\Xi\Xi$ $a_0=-7.386\,\mathrm{fm}$; Wang & Shen (`arXiv:1002.0204`) Table 2 benchmarks to $\le 1\%$; RMF thermodynamic Landau identity to $5.46\times 10^{-9}$; Matsubara $f$-sum rule to $4.05\times 10^{-4}$; 4-fermion and 2-gap DUrca reduction factors.
- **Suite 2 (Coupled Matsubara-RPA & Coupled-Channel HAL QCD Pairing Atlas):** Asserts bare extinction for both 1-ch and 3-ch `HAL QCD`, $>2\times$ coupled-channel enhancement of polarized `HAL QCD` ($0.4023 \to 0.9411\,\mathrm{MeV}$), Pauli/RMF reduction relative to vacuum Feshbach ($1.8206\,\mathrm{MeV}$), `ND2`/`ESC00` enhancement, $2.1\text{--}8.5\times$ `ESC08c` $\Xi^-$ suppression (and extinction at $\alpha_{N\Xi}=0.50$), and `FSU2H-C` $\Sigma^-$-first composition contrast.
- **Suite 3 (2D Grid Convergence, Converged Cooling, $r$-Modes & BNS Inspiral):** Asserts $M_{\max}=2.027\,M_\odot$, `FSU2H` bulk-viscosity factor $\zeta_{\max}/\zeta_{\max}^{\rm fit}=1.33$, strict 2D grid convergence (**$0.066\%$** radial from $N_r=192\to 384$; **$0.204\%$** gap-density from $N_{n_b}=61\to 113$), converged cooling hierarchies (normal-proton suppression; CCDK pSF resolved `Bare_HAL` onset-shell emission $>30\times$ `K26`, `Pol_HAL1(a=-.81)/Bare_HAL` $\approx 1.66\times$, and leak closure by `Pol_HALcc` and `Pol_ESC` $>50\times$ below `Bare_HAL`), converged dual-regime $r$-mode shifts, and converged BNS inspiral heating & phase shifts ($0.21\%$ quadrature convergence).

Actual verbatim output of `python3 -u verify.py` (runtime **92.60 s**, exit code **0**):

```text
==============================================================================
PC-007186 (PC-7186) VERIFICATION SUITE: HYPERON PAIRING, COOLING & ROTATION
==============================================================================

[Suite 1] Published Benchmarks, HAL QCD (1912.08630) Reconciliation & Identities
  FSU2H-A @ 4n0: P=134.69 MeV/fm^3 (pub 134.02), eps=661.44 (pub 661.33)
  FSU2H-A @ 5n0: P=205.80 MeV/fm^3 (pub 205.58), eps=868.41 (pub 868.16)
  HAL QCD (2020, arXiv:1912.08630) ERE at lattice masses (pub t/a=12: a0=-0.81+0.00/-0.13, reff=5.47+0.09/-0.55 fm):
    t11: 1-ch (V_LL only) a0=-0.8145, r_eff=5.79 fm | 2-ch (LL-NXi) a0=-0.9370, r_eff=4.91 fm
    t12: 1-ch (V_LL only) a0=-0.6875, r_eff=6.66 fm | 2-ch (LL-NXi) a0=-0.8070, r_eff=5.44 fm
    t13: 1-ch (V_LL only) a0=-0.6960, r_eff=6.80 fm | 2-ch (LL-NXi) a0=-0.8286, r_eff=5.45 fm
  Momentum-space 2-ch Feshbach cross-check (t12): a0=-0.8070 fm (coord -0.8070 fm)
  ESC08c Xi-Xi scattering length: a0=-7.386 fm (pub -7.25 fm)
  Wang & Shen (2010) TM1 benchmarks: ESC00=0.8117 (pub 0.81), ND1=0.1691 (pub 0.17), ND2=0.1010 (pub 0.10) MeV
  Thermodynamic Landau identity @ nb=0.50 ['n', 'p', 'Lam', 'Xim']: rel_err=5.46e-09, min_eig(dmu/dn)=370.4 MeV fm^3 > 0
  Matsubara f-sum: 2.245259e-04 vs exact 2.246167e-04 (err=4.05e-04)
  Reduction factors: R4(0)=1.000000, R4(5,0,0,0)=1.2628e-01, R4(0,5,5,5)=3.6429e-03, R_DU(5,5)=4.3898e-02

[Suite 2] Coupled Matsubara-RPA ^1S_0 Pairing Atlas (1-ch vs 3-ch Coupled HAL QCD)
  FSU2H-A (U_Sigma=+30 MeV) peak gaps & values at nb=0.48, 0.72 fm^-3:
    Lam_HAL1_bare   : peak=0.0000 MeV (Tc=0.00e9 K) @ nb=0.32 | nb=0.48:0.0000 | nb=0.72:0.0000
    Lam_HAL1_nuc    : peak=0.3320 MeV (Tc=2.18e9 K) @ nb=0.56 | nb=0.48:0.2820 | nb=0.72:0.1579
    Lam_HAL1_all    : peak=0.4023 MeV (Tc=2.65e9 K) @ nb=0.56 | nb=0.48:0.3174 | nb=0.72:0.2342
    Lam_HAL1_a81    : peak=0.3086 MeV (Tc=2.03e9 K) @ nb=0.56 | nb=0.48:0.2434 | nb=0.72:0.1654
    Lam_HALcc_bare  : peak=0.0000 MeV (Tc=0.00e9 K) @ nb=0.32 | nb=0.48:0.0000 | nb=0.72:0.0000
    Lam_HALcc_nuc   : peak=0.7830 MeV (Tc=5.15e9 K) @ nb=0.60 | nb=0.48:0.5633 | nb=0.72:0.6223
    Lam_HALcc_all   : peak=0.9411 MeV (Tc=6.19e9 K) @ nb=0.64 | nb=0.48:0.6173 | nb=0.72:0.8061
    Lam_HALcc_pp    : peak=0.9050 MeV (Tc=5.95e9 K) @ nb=0.64 | nb=0.48:0.6078 | nb=0.72:0.7628
    Lam_HALcc_vac   : peak=1.8206 MeV (Tc=11.98e9 K) @ nb=0.64 | nb=0.48:1.1325 | nb=0.72:1.6708
    Lam_HALcc_a0    : peak=1.2175 MeV (Tc=8.01e9 K) @ nb=0.64 | nb=0.48:0.7935 | nb=0.72:1.0733
    Lam_HALcc_a30   : peak=0.3515 MeV (Tc=2.31e9 K) @ nb=0.60 | nb=0.48:0.2368 | nb=0.72:0.2578
    Lam_HALcc_Z09   : peak=0.2787 MeV (Tc=1.83e9 K) @ nb=0.64 | nb=0.48:0.1748 | nb=0.72:0.2258
    Lam_HALcc11_all : peak=1.1609 MeV (Tc=7.64e9 K) @ nb=0.64 | nb=0.48:0.8231 | nb=0.72:0.9854
    Lam_HALcc13_all : peak=1.1688 MeV (Tc=7.69e9 K) @ nb=0.64 | nb=0.48:0.7040 | nb=0.72:1.0585
    Lam_ND2_bare    : peak=0.0570 MeV (Tc=0.37e9 K) @ nb=0.36 | nb=0.48:0.0000 | nb=0.72:0.0000
    Lam_ND2_all     : peak=0.1276 MeV (Tc=0.84e9 K) @ nb=0.36 | nb=0.48:0.0000 | nb=0.72:0.0000
    Lam_ESC_bare    : peak=0.5676 MeV (Tc=3.73e9 K) @ nb=0.36 | nb=0.48:0.0000 | nb=0.72:0.0000
    Lam_ESC_all     : peak=0.7244 MeV (Tc=4.77e9 K) @ nb=0.36 | nb=0.48:0.0536 | nb=0.72:0.0000
    Xi_bare         : peak=2.7707 MeV (Tc=18.23e9 K) @ nb=0.82 | nb=0.48:2.1093 | nb=0.72:2.7703
    Xi_nuc_a0       : peak=1.1402 MeV (Tc=7.50e9 K) @ nb=0.72 | nb=0.48:0.5815 | nb=0.72:1.1402
    Xi_nuc_a25      : peak=0.3254 MeV (Tc=2.14e9 K) @ nb=0.64 | nb=0.48:0.1551 | nb=0.72:0.3250
    Xi_all_a25      : peak=1.3215 MeV (Tc=8.69e9 K) @ nb=0.82 | nb=0.48:0.2513 | nb=0.72:1.0991
    Xi_nuc_a50      : peak=0.0000 MeV (Tc=0.00e9 K) @ nb=0.32 | nb=0.48:0.0000 | nb=0.72:0.0000
  FSU2H-C (U_Sigma=0 MeV, Sigma- first @ 0.315 fm^-3) peaks & nb=0.48:
    Lam_HAL1_all    : peak=0.4315 MeV @ nb=0.56 | nb=0.48:0.3278
    Lam_HALcc_all   : peak=0.8071 MeV @ nb=0.56 | nb=0.48:0.5466
    Lam_ESC_bare    : peak=0.5225 MeV @ nb=0.40 | nb=0.48:0.0620
    Lam_ESC_all     : peak=0.7370 MeV @ nb=0.40 | nb=0.48:0.2009
    Sig_ESC_pol     : peak=0.0000 MeV @ nb=0.36 | nb=0.48:0.0000
    Sig_27_bare     : peak=1.3157 MeV @ nb=0.48 | nb=0.48:1.3157
    Sig_27_pol50    : peak=0.9216 MeV @ nb=0.56 | nb=0.48:0.6633

[Suite 3] Converged TOV Stars, Cooling, r-Modes & BNS Inspiral Heating (FSU2H-A)
  Exact FSU2H-A thresholds [fm^-3]: Lam=0.33444 (e:0.33508, mu:0.33850), Xi-=0.38176 (e:0.38178, mu:0.38296)
  TOV FSU2H-A: M_max=2.027 Msun (pub 2.02), 1.50 Msun R=12.68 km (nb_c=0.347), 1.85 Msun R=12.78 km (nb_c=0.4898)
  Thermodynamic bulk viscosity @ nb=0.45 (omega=1e4): zmax/fit=1.33 (2608.28000 uses 1.4), lmax/fit=1.11
  1.85 Msun exact threshold radii [km]: r_Xmu=5.4695, r_Xe=5.5044, r_Xi_on=5.5051, r_Lam_on=7.0128, R_core=12.4667

  [3-CONV] 2D Grid Convergence Proof at T^inf = 1e8 K (CCDK pSF cooling & Bare_ESC r-mode):
    Grid (N_nb, N_r)  | Bare_HAL     Pol_HAL1    (P1/B)  | Pol_HALcc   (Pcc/B) | Pol_ESC      | Bare_ESC nu_c
    (N_nb= 32, 192) |  9.876e+36   5.106e+36 (0.517x) |  1.146e+35 (0.012x) |  1.612e+35 |  492.5 Hz
    (N_nb= 61,  96) |  9.916e+36   5.126e+36 (0.517x) |  1.147e+35 (0.012x) |  1.683e+35 |  496.6 Hz
    (N_nb= 61, 192) |  9.949e+36   5.109e+36 (0.513x) |  1.147e+35 (0.012x) |  1.674e+35 |  496.6 Hz
    (N_nb= 61, 384) |  9.956e+36   5.112e+36 (0.513x) |  1.147e+35 (0.012x) |  1.674e+35 |  496.5 Hz
    (N_nb=113, 192) |  9.970e+36   5.109e+36 (0.512x) |  1.147e+35 (0.012x) |  1.674e+35 |  497.6 Hz
    Max relative change: radial (N_r=192->384) = 0.066%, gap-density (N_nb=61->113) = 0.204%

  [3A] Converged 1.85 Msun Neutrino Luminosity L_nu^inf [erg/s] (No-pSF vs CCDK proton ^1S_0):
    Scenario         | No-pSF(5e7)  No-pSF(1e8)  L_PBF(5e8) | pSF(5e7)    pSF(1e8)    pSF(2e8)
    Normal_hyp       |   1.24e+37     7.97e+38    0.00e+00 |  5.53e+36    3.54e+38    2.30e+40
    K26_Lam0_XiInf   |   6.92e+36     4.43e+38    0.00e+00 |  1.48e+31    2.76e+35    3.18e+38
    Bare_HAL_Xi      |   7.00e+36     4.52e+38    5.26e+33 |  8.71e+34    9.95e+36    1.41e+39
    Pol_HAL1_Xi_all  |   1.36e+36     1.44e+38    6.52e+36 |  3.97e+32    5.11e+36    3.48e+39
    Pol_HALcc_Xi_all |   1.01e+36     9.93e+37    3.99e+36 |  1.14e+29    1.15e+35    6.18e+38
    Bare_ESC_Xi      |   5.51e+35     5.80e+37    2.36e+36 |  1.49e+31    2.76e+35    3.13e+38
    Pol_ESC_Xi_all   |   9.19e+34     1.64e+37    2.93e+36 |  5.72e+30    1.67e+35    5.06e+38
    Pol_HAL1(a=-.81) |        ---          ---         ---  |  6.36e+33    1.65e+37    5.91e+39

  [3B] Converged 1.85 Msun r-Mode Critical Frequency nu_c(T^inf) [Hz]:
    Scenario         |  3e7 K  5e7 K   1e8 K   2e8 K   3e8 K   5e8 K   1e9 K   2e9 K
    Normal_hyp       |  709.8   898.9  1093.5   797.6   542.6   326.2   163.3    83.0
    K26_Lam0_XiInf   |  704.5   893.9  1095.6   803.9   547.2   329.0   164.6    83.6
    Bare_HAL_Xi      |  704.5   893.9  1095.6   803.7   546.9   328.7   164.3    83.2
    Pol_HAL1_Xi_all  |  483.2   664.5   944.0   922.3   610.9   331.1   163.3    83.0
    Pol_HALcc_Xi_all |  450.8   616.7   869.0   901.9   753.1   380.8   164.6    83.0
    Bare_ESC_Xi      |  272.4   366.4   496.6   576.5   667.8   913.4   252.8    85.4
    Pol_ESC_Xi_all   |  234.7   313.2   420.2   493.3   574.3   804.5   353.4    93.1

  [3C] Converged BNS Inspiral Core Heating (1.85 + 1.4 Msun, nu_GW: 10->1000 Hz, T_init=1e7 K):
    K26_Lam0_XiInf  : T_final = 4.972 x 10^8 K, Delta_phi_diss = 5.592e-04 rad
    Bare_HAL_Xi     : T_final = 4.960 x 10^8 K, Delta_phi_diss = 5.596e-04 rad
    Pol_HAL1_Xi_all : T_final = 4.998 x 10^8 K, Delta_phi_diss = 5.581e-04 rad
    Pol_HALcc_Xi_all: T_final = 5.707 x 10^8 K, Delta_phi_diss = 5.842e-04 rad
    Bare_ESC_Xi     : T_final = 7.739 x 10^8 K, Delta_phi_diss = 2.917e-04 rad
    Pol_ESC_Xi_all  : T_final = 4.264 x 10^8 K, Delta_phi_diss = 5.926e-05 rad
    Inspiral quadrature convergence (N_r=64,N_T=36 -> N_r=96,N_T=48): max rel diff = 0.21%

==============================================================================
ALL VERIFICATION ASSERTIONS PASSED in 92.60s (exit 0)
==============================================================================
```

---

## Sources

All arXiv sources below were downloaded and verified directly from arXiv e-print LaTeX sources:

1. *Superfluidity and Vortex Dynamics in Neutron Stars* (2026), arXiv:2609.01022 — https://arxiv.org/abs/2609.01022
2. S. Balberg & N. Barnea (1998), *S-wave pairing of $\Lambda$ hyperons in dense matter*, Phys. Rev. C 57, 409 — https://arxiv.org/abs/nucl-th/9709013
3. D. G. Yakovlev, A. D. Kaminker, O. Y. Gnedin & P. Haensel (2001), *Neutrino emission from neutron stars*, Phys. Rep. 354, 1 — https://arxiv.org/abs/astro-ph/0012122
4. I. Vidaña & L. Tolós (2004), *Superfluidity of $\Sigma^-$ hyperons in $\beta$-stable neutron star matter*, Phys. Rev. C 70, 028802 — https://arxiv.org/abs/nucl-th/0405010
5. T. Takatsuka, S. Nishizaki, Y. Yamamoto & R. Tamagaki (2006), *Occurrence of hyperon superfluidity in neutron star cores*, Prog. Theor. Phys. 115, 355 — https://arxiv.org/abs/nucl-th/0601043
6. N. Andersson (2006/2007), *Modelling the dynamics of superfluid neutron stars*, Astrophys. Space Sci. 308, 395 — https://arxiv.org/abs/astro-ph/0610192
7. Y. N. Wang & H. Shen (2010), *Superfluidity of $\Lambda$ hyperons in neutron stars*, Phys. Rev. C 81, 025801 — https://arxiv.org/abs/1002.0204
8. H. Garcilazo, A. Valcarce & J. Vijande (2016), *Maximal isospin few-body systems of nucleons and $\Xi$ hyperons*, Phys. Rev. C 94, 024002 — https://arxiv.org/abs/1608.05192
9. L. Tolos, M. Centelles & A. Ramos (2017), *The Equation of State for the Nucleonic and Hyperonic Core of Neutron Stars*, Publ. Astron. Soc. Aust. 34, e065 (`FSU2H`) — https://arxiv.org/abs/1708.08681
10. A. R. Raduta, A. Sedrakian & F. Weber (2018), *Cooling of hypernuclear compact stars*, MNRAS 475, 4347 — https://arxiv.org/abs/1712.00584
11. A. Sedrakian & J. W. Clark (2019), *Superfluidity in nuclear systems and neutron stars*, Eur. Phys. J. A 55, 167 — https://arxiv.org/abs/1802.00017
12. D. D. Ofengeim, M. E. Gusakov, P. Haensel & M. Fortin (2019), *Bulk viscosity in neutron stars with hyperon cores*, Phys. Rev. D 100, 103017 — https://arxiv.org/abs/1911.08407
13. K. Sasaki et al. (HAL QCD Collaboration, 2020), *$\Lambda\Lambda$ and $N\Xi$ interactions from Lattice QCD near the physical point*, Nucl. Phys. A 998, 121737 — https://arxiv.org/abs/1912.08630
14. Z. M. Htay, A. A. Min, K. S. Myint & Y. Akaishi (2021), *Medium Effect in S-shell Double-$\Lambda$ Hypernuclei and Hyperon Superfluidity in Neutron Star Cores*, Few-Body Systems 62, 10.1007/s00601-021-01660-x
15. T.-T. Sun et al. (2023), *The hyperon superfluidity and the hyperon couplings in neutron stars within the relativistic mean field model*, arXiv:2310.01922 — https://arxiv.org/abs/2310.01922
16. K. Y. Kraav, M. E. Gusakov & E. M. Kantor (2025), *Instability windows of relativistic $r$-modes in stably stratified neutron stars with hyperonic cores*, Phys. Rev. D 112, 043012 — https://arxiv.org/abs/2508.04226
17. E. M. Kantor, M. E. Gusakov & K. Y. Kraav (2026), *Hyperon bulk viscosity effects in neutron-star inspirals*, Phys. Rev. D — https://arxiv.org/abs/2608.28000
18. T. Muto et al. (2026), *Baryon superfluidity in hyperon-mixed kaon-condensed matter*, arXiv:2612.22456 — https://arxiv.org/abs/2612.22456

---

## Comparison with known results

- **Prior Physics Commons submissions:** This revision updates Issue #15100 (`[PC-7186]`, the sole prior submission on `OpenRSI-Foundation/physics-commons`), addressing all three reviewer requests (HAL QCD $\Lambda\Lambda$–$N\Xi$ coupled-channel reconciliation, threshold-resolved 2D radial/density grid convergence, and fully reproducible `verify.py` regeneration); see `CHANGES.md` for a detailed point-by-point summary.
- **vs. Wang & Shen (`arXiv:1002.0204`), Takatsuka et al. (`nucl-th/0601043`) & Htay et al. (2021):** Prior bare-BCS studies showed that weak post-Nagara $\Lambda\Lambda$ potentials produce tiny or vanishing gaps once in-medium effective masses are included. Our bare solver reproduces Wang & Shen Table 2 to $\le 1\%$ (`ESC00`: $0.8117$ vs. $0.81\,\mathrm{MeV}$; `ND1`: $0.1691$ vs. $0.17\,\mathrm{MeV}$; `ND2`: $0.1010$ vs. $0.10\,\mathrm{MeV}$) and confirms complete bare extinction ($\Delta_\Lambda^{\rm bare}=0$) for `HAL QCD (2020)` on `FSU2H` even after including $\Lambda\Lambda \leftrightarrow N\Xi$ coupling. Adding coupled Matsubara-RPA medium polarization overturns the bare-BCS extinction: nucleon density-fluctuation anti-screening revives single-channel `HAL QCD` to $0.33\text{--}0.40\,\mathrm{MeV}$ and in-medium 3-channel coupled `HAL QCD` to $0.78\text{--}0.94\,\mathrm{MeV}$ (with `ND2` doubled to $0.13\,\mathrm{MeV}$).
- **vs. Raduta, Sedrakian & Weber (`arXiv:1712.00584`), `arXiv:2310.01922` & `arXiv:2612.22456`:** Prior hyperonic cooling and RMF pairing studies solved bare BCS without medium polarization, obtaining large unscreened `ESC08c` $\Xi^-$ gaps ($\sim 2\text{--}3\,\mathrm{MeV}$) and omitting lattice-QCD coupled-channel $\Lambda\Lambda$–$N\Xi$ dynamics and bulk viscosity. Our coupled Matsubara-RPA treatment provides the microscopic origin of strong $\Xi^-$ suppression ($2.1\text{--}8.5\times$, down to $0.25\text{--}1.32\,\mathrm{MeV}$) while simultaneously reviving $\Lambda$ pairing, and shows via threshold-resolved cooling integrals that (i) resolving the physical low-$k_{F\Xi^-}$ onset shell in bare BCS already elevates $L_\nu^\infty(10^8\,\mathrm{K})$ by $36\times$ over a $\Delta_{\Xi^-}\to\infty$ step approximation, and (ii) the coupled-channel `HAL12-cc` $\Lambda$ gap ($0.18\text{--}0.62\,\mathrm{MeV}$ inside the $\Xi^-$ core) closes this $\Xi^-\to\Lambda$ HDUrca leak by $86.5\times$ even under strong RPA $\Xi^-$ screening.
- **vs. Ofengeim et al. (`arXiv:1911.08407`), Kraav, Gusakov & Kantor (`arXiv:2508.04226`) & Kantor, Gusakov & Kraav (`arXiv:2608.28000`):** Those studies evaluated hyperon bulk viscosity on `FSU2H` assuming normal $\Lambda$ ($\Delta_\Lambda=0$) and strongly superconducting $\Xi^-$ ($\Delta_{\Xi^-}\to\infty$). We reproduce their `FSU2H` thermodynamic bulk viscosity correction ($\zeta_{\max}/\zeta_{\max}^{\rm fit}=1.33$ vs. their $1.4$) and BNS inspiral baseline ($T_{\rm final}^\infty = 4.972\times 10^8\,\mathrm{K}$ vs. their $\sim 5\times 10^8\,\mathrm{K}$), and show with converged threshold-resolved quadrature that medium-polarized $\Lambda$ and $\Xi^-$ gaps shift $r$-mode stability in a dual-regime manner (lowering cold-LMXB $\nu_c$ by $227\text{--}277\,\mathrm{Hz}$ for `Pol_HALcc` and down to $235\text{--}420\,\mathrm{Hz}$ for `Pol_ESC`, while resonantly increasing warm-regime $\nu_c$ by $+206\,\mathrm{Hz}$ at $3\times 10^8\,\mathrm{K}$ for `Pol_HALcc` and $2.15\text{--}2.45\times$ at $5\times 10^8\text{--}10^9\,\mathrm{K}$ for `Pol_ESC`), and during BNS inspirals shift $T_{\rm final}^\infty$ up to $5.71\times 10^8\,\mathrm{K}$ (`Pol_HALcc`) or $7.74\times 10^8\,\mathrm{K}$ (`Bare_ESC`) via delayed resonance crossing while suppressing $\Delta\phi_{\rm diss}$ by $9.44\times$ for `Pol_ESC` ($5.93\times 10^{-5}\,\mathrm{rad}$).
