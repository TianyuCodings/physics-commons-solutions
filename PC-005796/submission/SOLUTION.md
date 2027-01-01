# PC-5796: Low-Energy Cosmic-Ray Release from Supernova Remnants Entering the Radiative Phase

## Result

We establish an analytical and coupled microphysical 1D spherical numerical transport solution for low-energy cosmic-ray (LECR; $E \in [0.005,\,10^5]\,\mathrm{MeV\,nucleon^{-1}}$) release across seven ion species ($\mathrm{H,\,He,\,C,\,O,\,Ne,\,Si,\,Fe}$) from supernova remnants (SNRs) evolving from free expansion through the Sedov–Taylor (ST), rapid-cooling/shell-formation, pressure-driven snowplow (PDS), and momentum-conserving snowplow (MCS) phases, contrasted with non-radiative SNRs in hot superbubbles.

### 1. Physical Mechanisms Setting the Release Rate and Spectrum
Four coupled processes control the time- and energy-dependent escape flux $\dot{N}_{\rm esc}(E,t)$ and cumulative released spectrum:
1. **Non-monotonic two-fluid ion-neutral shell transparency window (Theorem 1):** In the high-wavenumber weakly coupled regime ($\omega_k = k v_{A,i} \gg \nu_{\rm in}$, which governs all $0.01\text{–}1000\,\mathrm{MeV/n}$ ions in a dense radiative shell), the exact two-fluid cubic dispersion relation gives $\Gamma_{\rm IN} = \nu_{\rm in}/2$ independent of $k$ while $v_{A,i} \propto x_i^{-1/2}$. Balancing CR streaming excitation against linear ion-neutral damping produces a unique minimum in self-generated turbulence (maximum diffusive shell transparency) at
   $$x_i^* = \frac{1 + c_{\rm He}(T)}{3} = \frac{1}{3}\quad\text{(pure H)},\qquad x_i^* = 0.33937\quad(T=3000\,\mathrm{K},\;\chi_{\rm He}=0.10).$$
   Once the shell cools and recombines past $x_i^*$ and below the evanescence/cascade-cutoff threshold $\epsilon \equiv x_i/(1-x_i+4\chi_{\rm He}) < 1/8$ ($x_i \lesssim 0.16$), shell wave energy $I_{\rm sh}(1\,\mathrm{MeV})$ collapses from $\sim 10^{-3}\text{–}10^{-5}$ to $\lesssim 10^{-8}\text{–}10^{-12}$, rendering the recombined shell ballistically transparent while driving $v_{A,i}$ above $v_{\rm sh}$ and quenching neutral-upstream DSA.
2. **Shell-recombination electron column bound and characteristic stopping scale (Theorem 2):** Before a cooling radiative shell can recombine from $x_i \approx 1$ to $x_i \lesssim 0.15$ and damp confining waves, the shell itself necessarily accumulates a density- and $B_0$-independent minimum free-electron column $\Sigma_{\rm rec}(x_i) = \int_{t_{\rm cool}}^{t(x_i)} n_{\rm sh}(t)\,x_i(t)\,dt \ge \alpha_B^{-1}(T_{\rm sh})\ln(1/x_i) = 4.29\times 10^{12}\,\mathrm{cm^{-3}\,s}$ at $T_{\rm sh}=5000\,\mathrm{K},\,x_i=0.15$ (boosted to $\Sigma_{\rm ODE} = (0.82\text{–}1.68)\times 10^{13}\,\mathrm{cm^{-3}\,s}$ by self-radiation UV photoionization delay), because $n_{\rm sh} = \chi_{\rm sh} n_0$ cancels identically between Coulomb stopping ($\propto n_{\rm sh} x_i$) and Case-B recombination ($\propto \alpha_B n_{\rm sh} x_i^2$). This defines a **characteristic shell-resident Coulomb stopping scale** (the bare-ion energy whose Coulomb stopping column equals $\Sigma_{\rm ODE}$):
   $$E_{\rm rec}(Z,A) = (24.6\text{–}39.6)\,\left(\frac{Z^2}{A}\right)^{2/3}\,\mathrm{MeV\,nucleon^{-1}}\qquad (\text{pure zero-UV Case-B scale: } 16.0\,(Z^2/A)^{2/3}\,\mathrm{MeV/n}).$$
   **Crucially, $E_{\rm rec}(Z,A)$ is a characteristic upper scale for ions trapped inside the recombining shell over the full recombination window—not a universal stopping floor or hard minimum energy for the released spectrum.** In the coupled transport PDE runs, the released spectrum fills in substantially below $E_{\rm rec}$ via (i) continuous Coulomb cooling down the energy ladder into an $E^{+1/2}$ tail (Theorem 3: $24.2\%$ of surviving particles for $s=1.6$ reside at $E < E_*$ even under uniform column $\Sigma_{\rm ODE}$), (ii) hot-cavity buffering in ionized ambient media (WIM/Fiducial), (iii) partial-column upstream escape of late-injected ions in neutral media (WNM) or under rapid low-$\beta$ diffusion (`S6_Fid_Tat21Diff`), and (iv) Brown–Moak partial stripping ($Q_{\rm eff} < Z$) for heavy ions. Across all six radiative transport runs (`B1–B5`, `S6`), the total lifetime-released ratios span $E_{f50}/E_{\rm rec} = 0.37\text{–}1.34$ ($\mathrm{H}$), $0.82\text{–}2.03$ ($\mathrm{He}$), $0.93\text{–}1.31$ ($\mathrm{O}$), and $0.64\text{–}0.90$ ($\mathrm{Fe}_{\rm bare}$), while $E_{\rm eff,Tat}(E_{\min}=0.1)/E_{\rm rec} = 0.23\text{–}1.07$ ($\mathrm{H}$), $0.46\text{–}1.65$ ($\mathrm{He}$), $0.46\text{–}1.28$ ($\mathrm{O}$), and $0.43\text{–}0.95$ ($\mathrm{Fe}_{\rm bare}$). Even with these factor-of-$2\text{–}4$ fill-in reductions below $E_{\rm rec}$, the scale $E_{\rm rec}$ explains why radiative warm/dense-ISM SNRs remain largely insensitive to $B_0$ ($<15\%$ across $B_0 \in [3,10]\,\mu\mathrm{G}$) and turn over well above $0.1\text{–}3\,\mathrm{MeV/n}$.
3. **Ambient ISM ionization dichotomy (continuous radiative release vs. hot-cavity buffering):** In neutral ambient media (WNM $n_0=0.35\,\mathrm{cm^{-3}}, x_{i,0}=0.02$; dense W44-like $n_0=7.0\,\mathrm{cm^{-3}}, x_{i,0}=0.01$), once the shock overtakes its LyC photoionization front ($t \approx 80\,\mathrm{kyr}$ in WNM), the upstream ion-neutral cascade cutoff drops the escape Péclet number below unity, triggering a $35\times$ surge in $\dot{N}_{\rm esc}(10\,\mathrm{MeV},t)$ (and $>10^3\times$ at $1\,\mathrm{MeV}$) and releasing $>80\text{–}95\%$ of surviving LECRs continuously during the radiative phase. In ionized warm ISM (Fiducial $n_0=1.0, x_{i,0}=0.9$; WIM $n_0=0.35, x_{i,0}=0.8$), upstream ambient turbulence keeps $\mathrm{Pe}_{\rm up}(1\,\mathrm{MeV}) \approx 7\text{–}10$, buffering $69\text{–}83\%$ of surviving $1\text{–}3\,\mathrm{MeV/n}$ ions inside the rarefied hot interior cavity until final merging ($t_{\rm fade}$)—directly producing the drop in WIM proton turnover from $E_{f50}/E_{\rm rec} = 1.79$ (`esc_cont`) to $0.37$ (`tot_rel`).
4. **Two-way rigidity ($A/Q$) and effective-charge ($Q_{\rm eff}^2/A$) splitting:** Because proton-regulated wave spectra satisfy $\lambda_{\rm mfp,s}(E) \propto (A/Q_{\rm eff})^{\alpha-4}\lambda_{\rm mfp,p}(E)$, stopping power $Q_{\rm eff}^2/A$ dominates species splitting over rigidity, while $A/Q \approx 2$ vs. $1$ causes heavy ions (including $\mathrm{He}$) to escape earlier at $\gtrsim 100\,\mathrm{MeV/n}$ (less adiabatic cooling, $\mathrm{He/H}\approx 1.24$ at $1\,\mathrm{GeV/n}$) yet diffuse faster out of the hot cavity into the dense cooling shell at $3\text{–}20\,\mathrm{MeV/n}$.

### 2. Cutoff vs. Gradual Turnover as a Function of Time and Species
- **As a function of time:** During the pre-recombination ST phase ($t \lesssim t_{\rm sf}$), the instantaneous escaping flux exhibits a **steep exponential barrier cutoff** ($d\ln F_{\rm esc}/d\ln E = +4.15$ at $15\,\mathrm{kyr}$ and $+3.09$ at $30\,\mathrm{kyr}$ for $\mathrm{H}$ in $1\text{–}10\,\mathrm{MeV}$ for the fiducial $n_0=1$ SNR, and steep pre-merging continuous escape in superbubble HIM). As the shell collapses and recombines ($t = 50\text{–}300\,\mathrm{kyr}$), the instantaneous escape peak $E_{\rm pk}(E F_{\rm esc})$ cascades downward ($1744 \to 966 \to 295 \to 93\,\mathrm{MeV/n}$ for $\mathrm{H}$; $1513 \to 422 \to 138 \to 51\,\mathrm{MeV/n}$ for $\mathrm{O}$ in Fiducial; down to $62.5\,\mathrm{MeV/n}$ for $\mathrm{H}$ in WNM), and the low-energy slope softens dynamically to a **gradual power-law turnover** ($+1.15$ for $\mathrm{H}$, $+0.86$ for $\mathrm{O}$ in Fiducial; $+0.29 / -0.16$ in WNM).
- **Cumulative lifetime-released spectrum:**
  - Across every **radiative benchmark** (`B1–B5`, `S6`) and the **dense superbubble** (`B7_DenseSB_n005`, $n_0=0.05\,\mathrm{cm^{-3}}, T_0=2\times 10^6\,\mathrm{K}$), the total released spectrum (`tot_rel` = continuous escape + merging release) exhibits a **broad, gradual, multi-decade turnover** ($\Delta_{\rm turn} \equiv \log_{10}(E_{f50}/E_{f10}) = 0.40\text{–}1.32\,\mathrm{dex}$ across species; $0.54\text{–}1.32\,\mathrm{dex}$ for $\mathrm{H}$)—never a sharp step cutoff. Below the turnover, continuous Coulomb cooling maps high-energy ions smoothly into a $dN/dE \propto E^{+1/2}$ ($f(p)\propto p^{-1}$) cooling flow until the Brown–Moak neutralization Bragg peak ($E \sim 0.3\text{–}2\,\mathrm{MeV/n}$ for $\mathrm{C\text{–}Fe}$).
  - In the **tenuous hot superbubble HIM** (`B6_HIM_Tat21`, $n_0=0.01\,\mathrm{cm^{-3}}, T_0=4\times 10^6\,\mathrm{K}$), hot-plasma Chandrasekhar suppression ($W_e(\beta/\beta_e) \propto \beta^3$ below the thermal-electron-speed match energy $E_{{\rm th},e} \equiv (m_p/m_e) k_B T_e \approx 0.63\,\mathrm{MeV/n}$ at $4\times 10^6\,\mathrm{K}$, with Coulomb loss peak near $T_m \approx 1.22\,\mathrm{MeV/n}$ per Mannheim & Schlickeiser 1994 Eq. 4.23) prevents **any** Coulomb turnover in $\mathrm{H}$ or $\mathrm{He}$ above the shock thermal-leakage injection scale ($\sim 0.007\text{–}0.02\,\mathrm{MeV/n}$): the normalized phase-space transmission $f_{\rm norm}(E) \equiv [f(p)p^{\gamma_{\rm he}}]/[f(p_{1\mathrm{G}})p_{1\mathrm{G}}^{\gamma_{\rm he}}]$ reaches a shallow minimum of only $0.897$ for $\mathrm{H}$ (at $0.44\,\mathrm{MeV/n}$) and never drops below $1.000$ for $\mathrm{He}$. Heavier ions ($\mathrm{C,\,O,\,Ne,\,Si,\,Fe}$) undergo only a **partial, non-terminal dip** ($E_{f50} = 0.72,\,1.36,\,1.85,\,1.69,\,1.76\,\mathrm{MeV/n}$; minimum transmission $f_{\rm norm,\min} = 0.375,\,0.201,\,0.111,\,0.123,\,0.101$ near $0.02\text{–}0.16\,\mathrm{MeV/n}$, never crossing $10\%$) before rebounding into an unattenuated sub-$0.1\,\mathrm{MeV/n}$ tail. Consequently, `B6_HIM_Tat21` has **no intrinsic Coulomb/transport cutoff** for $\mathrm{H}$ or $\mathrm{He}$, and number-integral metrics ($E_{\rm eff,Tat}$, $B(\mathrm{H/Fe})$) are controlled by the chosen lower integration limit $E_{\min}$.

### 3. Quantitative Comparison with Tatischeff et al. (2021) ($0.1\text{–}3\,\mathrm{MeV/n}$ Common Cutoff and Table 2 Slopes)
For our stated benchmark shock ($E_{\rm SN}=10^{51}\,\mathrm{erg}$, $M_{\rm ej}=1.4\,M_\odot$, $\alpha_{\rm DSA}=4.2$, $\xi_{\rm CR}=1\%$, $B_0=5\,\mu\mathrm{G}$; plus W44-like $E_{\rm SN}=1.8\times 10^{51}\,\mathrm{erg}, M_{\rm ej}=10\,M_\odot$), we report **integral-limit-independent** spectral diagnostics ($E_{f50}$, $E_{f10}$, $f_{\rm norm,\min}$, and fixed-energy differential flux ratio $R_{\rm diff}(\mathrm{H/Fe}; E) \equiv [(dN/dE)_{\rm H}/(dN/dE)_{\rm Fe}]_E / [(dN/dE)_{\rm H}/(dN/dE)_{\rm Fe}]_{1\,\mathrm{GeV/n}}$) alongside the Tatischeff-equivalent sharp cutoff $E_{\rm eff,Tat}(E_{\min}=0.1\,\mathrm{MeV/n})$ and abundance bias $B(\mathrm{H/Fe}; E_{\min}=0.1\,\mathrm{MeV/n})$ integrated above Tatischeff et al.'s own phenomenological lower bound $E_{\min}=0.1\,\mathrm{MeV/n}$ (with full sensitivity across $E_{\min}\in[0.01,1.0]\,\mathrm{MeV/n}$ verified in `[6a]`):

| Benchmark Environment (Ambient Gas) | Rad.? | $E_{f50}(\mathrm{H,He,O,Fe})$ [MeV/n] | $E_{\rm eff,Tat}(0.1)$ $(\mathrm{H,He,O,Fe})$ [MeV/n] | Split $\frac{E_{\rm Tat}(\mathrm{Fe})}{E_{\rm Tat}(\mathrm{H})}$ | Bias $B(\mathrm{H/Fe};0.1)$ | $R_{\rm diff}(\mathrm{H/Fe})$ at $0.1/1.0/3.0\,\mathrm{MeV/n}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Fiducial ISM** ($n_0=1.0, T_0=8000\,\mathrm{K}, x_{i,0}=0.9$, Active) | Yes | $32.6,\;51.4,\;88.4,\;124.7$ | $25.9,\;40.4,\;83.8,\;130.1$ | $5.02\times$ | $1.94\times$ | $1.68 / 10.32 / 16.10$ |
| **Fiducial ISM** (Quenched DSA at $t_{\rm sf}=36.1\,\mathrm{kyr}$) | Yes | $38.0,\;57.7,\;93.4,\;129.7$ | $30.5,\;46.9,\;91.2,\;141.9$ | $4.65\times$ | $1.84\times$ | $1.66 / 10.26 / 15.38$ |
| **WIM** ($n_0=0.35, T_0=8000\,\mathrm{K}, x_{i,0}=0.8$) | Yes | $9.06,\;20.1,\;57.6,\;99.4$ | $6.98,\;11.4,\;33.1,\;65.5$ | $9.39\times$ | $2.81\times$ | $1.67 / 9.20 / 12.59$ |
| **WNM** ($n_0=0.35, T_0=8000\,\mathrm{K}, x_{i,0}=0.02$) | Yes | $14.5,\;47.2,\;80.3,\;121.5$ | $11.4,\;28.5,\;56.6,\;89.9$ | $7.87\times$ | $2.30\times$ | $0.67 / 8.65 / 17.20$ |
| **Dense W44-like** ($n_0=7.0, T_0=1000\,\mathrm{K}, x_{i,0}=0.01$) | Yes | $44.9,\;80.6,\;112.0,\;134.5$ | $21.1,\;65.3,\;125.2,\;193.9$ | $9.20\times$ | $2.07\times$ | $0.57 / 25.01 / 59.52$ |
| **Fiducial + Tat21 $\beta^{-0.5}$ $D_{\rm ISM}$** ($n_0=1.0, x_{i,0}=0.9$) | Yes | $13.0,\;34.8,\;66.3,\;95.1$ | $6.49,\;14.4,\;32.7,\;63.8$ | $9.84\times$ | $2.77\times$ | $3.22 / 7.08 / 16.42$ |
| **Dense Superbubble** ($n_0=0.05, T_0=2\times 10^6\,\mathrm{K}, x_{i,0}=1$) | **No** | $2.52,\;2.12,\;5.93,\;11.8$ | $1.63,\;1.25,\;4.04,\;7.26$ | $4.45\times$ | $2.80\times$ | $6.84 / 5.42 / 6.39$ |
| **Superbubble HIM** ($n_0=0.01, T_0=4\times 10^6\,\mathrm{K}, x_{i,0}=1$) | **No** | $\text{none},\;\text{none},\;1.36,\;1.76$ | *$E_{\min}$-controlled* (see below) | *$E_{\min}$-ctrl* | *$E_{\min}$-ctrl* | $12.18 / 3.74 / 2.26$ |

**Four rigorously bounded conclusions against Tatischeff et al. (2021):**
1. **Radiative warm/dense-ISM SNRs exceed Tatischeff et al.'s $0.1\text{–}3\,\mathrm{MeV/n}$ common cutoff on both energy scale and species invariance:** Across all radiative benchmarks (`B1–B5`, `S6`), the released spectra exhibit converged, $E_{\min}$-insensitive turnovers (changing by $<1\%$ over $E_{\min}\in[0.01,0.1]\,\mathrm{MeV/n}$ for `B1–B4`, $<10\%$ for `B5` $\mathrm{H/O/Fe}$, and $<9\%$ for `S6` $\mathrm{H/Fe}$, with `S6` $\mathrm{O}$ shifting $33\%$ due to its broad sub-MeV tail) with $E_{\rm eff,Tat}(0.1) = 6.5\text{–}30.5\,\mathrm{MeV/n}$ ($\mathrm{H}$), $32.7\text{–}125.2\,\mathrm{MeV/n}$ ($\mathrm{O}$), and $63.8\text{–}193.9\,\mathrm{MeV/n}$ ($\mathrm{Fe}$)—$2.2\text{–}65\times$ above $3\,\mathrm{MeV/n}$ and split by $4.65\text{–}9.84\times$ between $\mathrm{Fe}$ and $\mathrm{H}$ (even with Tatischeff et al.'s own $\beta^{-0.5}$ diffusion law, $E_{\rm eff,Tat}(0.1) = 6.49,\,32.7,\,63.8\,\mathrm{MeV/n}$).
2. **Non-radiative hot superbubble SNRs reach the sub-$3\,\mathrm{MeV/n}$ regime—with a sharp distinction between $n_{\rm SB}=0.05$ and $0.01\,\mathrm{cm^{-3}}$:** Because superbubble shocks weaken to $\mathcal{M}\sim 1$ without forming a dense recombining shell and benefit from Chandrasekhar hot-plasma Coulomb suppression, a **dense superbubble** ($n_{\rm SB}=0.05\,\mathrm{cm^{-3}}, T_{\rm SB}=2\times 10^6\,\mathrm{K}$) produces genuine, integral-limit-robust turnovers overlapping $[0.1,3]\,\mathrm{MeV/n}$ for light ions ($E_{f50} = 2.52,\,2.12,\,5.93,\,11.8\,\mathrm{MeV/n}$; $E_{\rm eff,Tat}(0.1) = 1.63,\,1.25,\,4.04,\,7.26\,\mathrm{MeV/n}$; varying by $<22\%$ across all four species over $E_{\min}\in[0.01,0.1]\,\mathrm{MeV/n}$). By contrast, in a **tenuous superbubble HIM** ($n_{\rm SB}=0.01\,\mathrm{cm^{-3}}, T_{\rm SB}=4\times 10^6\,\mathrm{K}$), $\mathrm{H}$ and $\mathrm{He}$ suffer virtually no Coulomb turnover ($f_{\rm norm,\min} = 0.90,\,1.00$), while $\mathrm{C\text{–}Fe}$ show only a partial Chandrasekhar dip ($E_{f50}=0.72\text{–}1.76\,\mathrm{MeV/n}$, $f_{\rm norm,\min}=0.38\text{–}0.10$, no $10\%$ crossing) above a rebounding sub-$0.1\,\mathrm{MeV/n}$ power-law tail. Thus, in `B6_HIM`, any number-integral cutoff $E_{\rm eff,Tat}$ and integrated bias $B(\mathrm{H/Fe})$ are **conditional on the chosen lower integration bound $E_{\min}$**: varying $E_{\min} = 0.01 \to 0.03 \to 0.10 \to 0.30 \to 1.00\,\mathrm{MeV/n}$ shifts $E_{\rm eff,Tat}(\mathrm{H})$ directly with $E_{\min}$ ($0.006 \to 0.030 \to 0.101 \to 0.340 \to 0.819\,\mathrm{MeV/n}$), $E_{\rm eff,Tat}(\mathrm{Fe})$ from $0.260 \to 0.517 \to 0.793 \to 1.227 \to 1.801\,\mathrm{MeV/n}$, the $\mathrm{Fe/H}$ split from $42.4\times \to 17.0\times \to 7.89\times \to 3.60\times \to 2.20\times$, and $B(\mathrm{H/Fe})$ from $11.78\times \to 6.68\times \to 4.16\times \to 2.57\times \to 1.89\times$. The **integral-limit-independent** measures of species splitting in `B6_HIM` are instead the partial-dip $E_{f50}(\mathrm{C,O,Fe}) = 0.72, 1.36, 1.76\,\mathrm{MeV/n}$, the partial-ionization Fe shift relative to bare $Q=26$ ($E_{f50}$ lowered $2.75\times$ from $4.83$ to $1.76\,\mathrm{MeV/n}$, $f_{\rm norm,\min}$ lifted $21\times$ from $0.0048$ to $0.1014$), and the differential flux ratios $R_{\rm diff}(\mathrm{H/Fe}) = 12.18\times, 7.38\times, 3.74\times, 2.26\times$ at $0.10, 0.29, 1.01, 2.85\,\mathrm{MeV/n}$.
3. **Systematic abundance-ratio bias from the common-cutoff assumption:** Across all benchmarks with genuine intrinsic turnovers (radiative ISM `B1–B5`, `S6`, and `B7_DenseSB_n005`), species never share a common cutoff ($E_{\rm eff,Tat}(\mathrm{Fe})/E_{\rm eff,Tat}(\mathrm{H}) = 4.45\text{–}9.84\times$ at $E_{\min}=0.1\,\mathrm{MeV/n}$). Anchored at $1\,\mathrm{GeV/n}$, assuming a common sharp cutoff underestimates the true released $(\mathrm{H/Fe})_{\rm rel}$ number ratio above $0.1\,\mathrm{MeV/n}$ by **$B(\mathrm{H/Fe}) = 1.84\text{–}2.81\times$** (radiative ISM and `B7_DenseSB_n005`; conditional $4.16\times$ in `B6_HIM` if truncated at Tatischeff's $E_{\min}=0.1\,\mathrm{MeV/n}$), while overestimating the total proton number released per radiative warm-ISM SNR by **$21\text{–}48\times$** relative to a sharp $0.1\,\mathrm{MeV/n}$ power law (and **$2.6\text{–}5.7\times$** relative to $3.0\,\mathrm{MeV/n}$).
4. **Honest comparison with Voyager 1 LIS and Tatischeff et al. (2021) Table 2 low-energy slopes (NOT resolved by single SNR or two-component release spectra alone):** While in-source $Q_{\rm eff}^2/A$ Coulomb losses reproduce the qualitative ordering $\gamma(\mathrm{H}) \approx \gamma(\mathrm{He}) > \gamma(\mathrm{O}) > \gamma(\mathrm{Fe})$ and show that radiative ISM remnants alone severely over-flatten the $3\text{–}100\,\mathrm{MeV/n}$ spectrum ($\gamma(3\text{–}30) = 1.78\text{–}3.24$ for $\mathrm{H}$, $1.22\text{–}2.16$ for $\mathrm{O}$), **neither our individual superbubble benchmarks nor the $a_{\rm SB}=0.72\text{–}0.80$ HIM+WIM Galactic composite reproduces the Tatischeff et al. (2021) Table 2 inferred source slopes ($\mathrm{H}: 4.10\pm 0.03$, $\mathrm{He}: 3.98^{+0.08}_{-0.20}$, $\mathrm{O}: 3.32^{+0.18}_{-0.24}$) simultaneously across species:**
   - The $a_{\rm SB}=0.72\text{–}0.80$ HIM+WIM composite gives $3\text{–}30\,\mathrm{MeV/n}$ slopes of $\mathrm{H}=4.13\text{–}4.16$, $\mathrm{He}=4.15\text{–}4.18$, and $\mathrm{O}=3.80\text{–}3.82$ (exceeding the $1\sigma$ upper bounds $4.06$ for $\mathrm{He}$ and $3.50$ for $\mathrm{O}$, and steeper still in $10\text{–}100\,\mathrm{MeV/n}$: $4.23\text{–}4.27,\,4.24\text{–}4.27,\,4.14\text{–}4.18$).
   - The dense superbubble (`B7_DenseSB_n005`) alone gives $3\text{–}30\,\mathrm{MeV/n}$ slopes of $\mathrm{H}=3.68$, $\mathrm{He}=3.69$, $\mathrm{O}=2.72$ (all three below the $1\sigma$ intervals) and $10\text{–}100\,\mathrm{MeV/n}$ slopes of $4.22,\,4.23,\,3.88$ (all three above the $1\sigma$ intervals); even its $3\text{–}160\,\mathrm{MeV/n}$ chord slopes ($4.01,\,4.02,\,3.44$) miss $\mathrm{H}$ by $3\sigma$ and conceal strong curvature rather than a piecewise break at $E_{\rm break}\approx 160\text{–}200\,\mathrm{MeV/n}$.
   - Direct comparison to Voyager 1 LIS measurements (Cummings et al. 2016: broad H and He peak at $10\text{–}50\,\mathrm{MeV/n}$, $\mathrm{H/He}=12.2\pm 0.9$ across $3\text{–}346\,\mathrm{MeV/n}$) requires coupling these curved, species-dependent SNR release spectra with Galactic ISM propagation (interstellar ionization losses, low-rigidity diffusion/reacceleration, distinct high-energy source indices $\gamma_{\rm h.e.}$, and discrete-source stochasticity below $\sim 100\,\mathrm{MeV/n}$ as noted by Peron et al. 2026).

## Claim

partial result

## Which open part

This result resolves the 1D spherical analytical and coupled nonlinear transport part of PC-5796 posed by Tatischeff et al. (2021, arXiv:2106.15581) and restated as open by Peron et al. (2026, arXiv:2603.15266), extending well beyond the GeV–TeV adiabatic-only proton treatment of Cristofari et al. (2026, arXiv:2610.08474):
- **Solved here:** Mechanistic 1D prediction of the time-, energy- ($0.005\text{–}10^5\,\mathrm{MeV/n}$), and species-dependent ($\mathrm{H,He,C,O,Ne,Si,Fe}$) escaping ion flux, spectral turnover morphology, integral-limit-independent attenuation diagnostics ($E_{f50}$, $E_{f10}$, $f_{\rm norm,\min}$, $R_{\rm diff}(\mathrm{H/Fe}; E)$), and $E_{\min}$-parametric effective minimum energy $E_{\rm eff,Tat}(Z,A)$ across magnetically-limited cooling and recombining radiative SNR shells versus non-radiative superbubble SNRs, using the exact two-fluid ion-neutral Alfvén wave dispersion/damping, self-consistent streaming wave transport, Coulomb/ionization/fragmentation losses with velocity- and plasma-state-dependent effective charge $Q_{\rm eff}(\beta,Z,x_i,T)$, and conservative moving-mesh $(r,p_n,t)$ Fokker–Planck PDE evolution.
- **Explicitly remaining open (why this is a `partial result`):** Full 3D MHD thin-shell instabilities (nonlinear Vishniac/Rayleigh–Taylor shell fragmentation that can open low-column-density chimneys allowing a fraction of hot-cavity ions to bypass the intact cooling shell before $t_{\rm fade}$), kinetic/hybrid PIC microphysics of sub-MeV ion injection (which sets the true physical lower boundary of tenuous superbubble HIM spectra where Coulomb losses do not create a turnover) and neutral-return-flux shock modification in partially ionized radiative shocks, and global Galactic propagation + discrete-source stochasticity modeling of Voyager 1 (Cummings et al. 2016) + AMS-02 + future MeV gamma-ray observations required to quantitatively reconcile the low-energy $\mathrm{H,He,O}$ slopes.

## Derivation

### 1. Radiative SNR Hydrodynamics, Shell Compression, and Non-Equilibrium Recombination
We model a spherical SNR of explosion energy $E_{\rm SN}$ and ejecta mass $M_{\rm ej}$ expanding into ambient gas of hydrogen number density $n_{H,0}$, helium fraction $\chi_{\rm He}=0.10$ ($\mu_H = 1+4\chi_{\rm He}=1.40$), temperature $T_0$, hydrogen ionization fraction $x_{i,0}$, and magnetic field $B_0$. Following standard radiative-SNR scalings (Petruk et al. 2026, arXiv:2510.21988; Sarkar et al. 2021, arXiv:2010.00477), the transition and shell-formation times are
$$t_{\rm tr} = 2.83\times 10^4\,E_{51}^{4/17} n_{H,0}^{-9/17}\,\mathrm{yr},\qquad t_{\rm sf} = 3.61\times 10^4\,E_{51}^{3/14} n_{H,0}^{-4/7}\,\mathrm{yr}.$$
The remnant enters a radiative phase iff the ST shock velocity at $t_{\rm tr}$ satisfies $v_{\rm ST}(t_{\rm tr}) > 2 c_{s,0}$; for hot superbubbles ($n_0=0.01, T_0=4\times 10^6\,\mathrm{K}$ or $n_0=0.05, T_0=2\times 10^6\,\mathrm{K}$), the shock weakens to $\mathcal{M}\to 1$ before cooling can collapse a shell.

We integrate a 6-variable stiff ODE system (`Radau`, `rtol=1e-7`) for shock radius $R_{\rm sh}(t)$, radial momentum $P_{\rm mom}(t)=(M_{\rm ej}+f_m M_{\rm sw})v_{\rm sh}$, interior bubble thermal energy $E_{\rm bub}(t)$, shell temperature $\ln T_{\rm sh}(t)$, non-equilibrium shell H ionization $x_{i,\rm sh}(t)$, and radiated energy $E_{\rm rad}(t)$:
$$\frac{dP_{\rm mom}}{dt} = 4\pi R_{\rm sh}^2\left(\alpha_P P_{\rm bub} - P_{\rm ext}\right),\qquad \frac{dE_{\rm bub}}{dt} = -2\alpha_P E_{\rm bub}\frac{v_{\rm sh}}{R_{\rm sh}} + (1-w_{\rm rad})H_{\rm sh} - L_{\rm bub} - L_{\rm outer},$$
using the exact adiabatic Rankine–Hugoniot jump $(r_{\rm sub}(\mathcal{M}), T_2/T_0)$ and a smooth solar-metallicity CIE cooling curve $\Lambda(T)$ (as validated for SNR dynamics in Sarkar et al. 2021 and Cristofari 2025). Inside the cooling shell, total pressure balance with tangential magnetic field ($f_{B_\perp}=2/3$) limits compression to the exact quadratic root (Petruk et al. 2026):
$$\rho_0 v_{\rm sh}^2 + P_{\rm mag,0} = n_{H,0}\chi_{\rm sh}(1+x_{i,\rm sh}+\chi_{\rm He})k_B T_{\rm sh} + P_{\rm mag,0}\chi_{\rm sh}^2, \qquad P_{\rm mag,0}=f_{B_\perp}\frac{B_0^2}{8\pi},$$
yielding shell density $n_{\rm sh} = \chi_{\rm sh} n_{H,0}$, shell thickness $\Delta R_{\rm sh} = \min(f_{\rm mass} R_{\rm sh}/(3\chi_{\rm sh}), 0.15 R_{\rm sh})$, and compressed field $B_{\rm sh} = \max(B_0\sqrt{1-f_{B_\perp}+f_{B_\perp}\chi_{\rm sh}^2},\,B_{\rm Bell})$. The shell ionization evolves non-equilibrium via Case-B recombination $\alpha_B(T_{\rm sh}) = 2.54\times 10^{-13} T_4^{-0.8163 - 0.0208\ln T_4}\,\mathrm{cm^3\,s^{-1}}$, collisional ionization $q_{\rm coll}(T_{\rm sh})$, and self-shielded shock + bubble LyC photoionization $q_{\rm ph} = \sigma_{\rm ph}(\Phi_{\rm sh}+\Phi_{\rm bub})f_{\rm shield}(\tau_{\rm LyC}) + \zeta_{\rm CR}$ ($\tau_{\rm LyC}=\sigma_{\rm ph}(1-x_{i,\rm sh})N_{\rm sh}$, $\zeta_{\rm CR}=10^{-16}\,\mathrm{s^{-1}}$):
$$\frac{dx_{i,\rm sh}}{dt} = \left[q_{\rm coll}(T_{\rm sh}) n_{e,\rm sh} + q_{\rm ph}\right](1 - x_{i,\rm sh}) - \alpha_B(T_{\rm sh}) n_{\rm sh} x_{i,\rm sh}^2.$$
The radiative shock UV burst $\Phi_{\rm sh} = \eta_{\rm rad} U_{\rm ion}(v_{\rm sh}) n_{H,0} v_{\rm sh}$ (calibrated to Sarkar et al. 2021) also pre-ionizes upstream neutral gas out to the ionization front $r_{\rm if}(t)$; for Fiducial $n_0=1$, the model reproduces Sarkar et al. (2021) closely: $R(30\,\mathrm{kyr})=19.99\,\mathrm{pc}$ (ref $20\,\mathrm{pc}$), $R(130\,\mathrm{kyr})=29.32\,\mathrm{pc}$ (ref $29\,\mathrm{pc}$), $N_{>13.6\,\mathrm{eV}}=1.93\times 10^{60}$ (ref $2\times 10^{60}$), and $E_{\rm rad}/E_{\rm SN}=0.71$.

### 2. Theorem 1: Exact Two-Fluid Ion-Neutral Dispersion and the $x_i^* = 1/3$ Shell Transparency Window
Alfvén waves resonant with CR ions of rigidity $R$ ($k = r_L^{-1} = e B / (R c)$) obey the exact two-fluid cubic dispersion relation (Recchia et al. 2022, arXiv:2106.04948 Eq. 4):
$$\omega(\omega^2 - \omega_k^2) + i\nu_{\rm in}\left[(1+\epsilon)\omega^2 - \epsilon\omega_k^2\right] = 0,$$
where $\omega_k = k v_{A,i}$, $v_{A,i} = B/\sqrt{4\pi m_p n_H x_i}$, $\epsilon = x_i / (1 - x_i + 4\chi_{\rm He}\Theta_{\rm He^0})$, and the momentum-transfer collision frequency from Pinto & Galli (2008, arXiv:0804.2856) is
$$\nu_{\rm in} = n_H\left[\frac{1-x_i}{2}\langle\sigma_{\rm mt} v\rangle_{{\rm H}^+,{\rm H}} + \frac{4\chi_{\rm He}\Theta_{\rm He^0}}{5}\langle\sigma_{\rm mt} v\rangle_{{\rm H}^+,{\rm He}}\right],$$
with $\langle\sigma_{\rm mt} v\rangle_{{\rm H}^+,{\rm H}} = 0.649\times 10^{-9} T^{0.375}\,\mathrm{cm^3\,s^{-1}}$ and $\langle\sigma_{\rm mt} v\rangle_{{\rm H}^+,{\rm He}} = 1.48\times 10^{-9}\,\mathrm{cm^3\,s^{-1}}$. Writing $\omega = \omega_r - i\Gamma_{\rm IN}$ and solving via cancellation-free Cardano–Vieta roots plus two complex Newton–Raphson steps yields a cubic residual $< 10^{-15}$ across all three regimes: strongly coupled ($\omega_k \ll \sqrt{\epsilon}\nu_{\rm in}$), non-propagating evanescent band ($\epsilon < 1/8$, Cardano discriminant $\Delta \le 0 \implies \omega_r = 0$), and weakly coupled ($\omega_k \gg \nu_{\rm in}$).

For all LECRs ($E \in [0.01,1000]\,\mathrm{MeV/n}$) in a cooling shell ($n_{\rm sh}\sim 10\text{–}40\,\mathrm{cm^{-3}}$, $B_{\rm sh}\sim 20\text{–}60\,\mu\mathrm{G}$), $r_L \sim 10^8\text{–}10^{11}\,\mathrm{cm}$ gives $\omega_k / \nu_{\rm in} \sim 10^3\text{–}10^6 \gg 1$. Expanding the cubic in $\nu_{\rm in}/\omega_k \ll 1$ gives
$$\omega_r = k v_{A,i}\left[1 + \mathcal{O}(\nu_{\rm in}^2/\omega_k^2)\right], \qquad \Gamma_{\rm IN} = \frac{\nu_{\rm in}}{2}\left[1 + \mathcal{O}(\nu_{\rm in}^2/\omega_k^2)\right].$$
In the damped shell, balancing proton CR streaming growth $S_{\rm CR} = -v_{A,i}\partial_r P_{{\rm CR},p}$ against linear ion-neutral damping $2\Gamma_{\rm IN} I_{\rm self} = \nu_{\rm in} I_{\rm self}$ yields
$$I_{\rm self}(k, x_i) = \frac{v_{A,i}(x_i)}{\nu_{\rm in}(x_i)}\left|\frac{\partial P_{{\rm CR},p}}{\partial r}\right| \propto \frac{1}{\sqrt{x_i}\bigl[(1 - x_i) + c_{\rm He}(T)\bigr]}, \qquad c_{\rm He}(T) \equiv \frac{8\chi_{\rm He}}{5}\frac{\langle\sigma_{\rm mt}v\rangle_{{\rm H}^+,{\rm He}}}{\langle\sigma_{\rm mt}v\rangle_{{\rm H}^+,{\rm H}}}.$$
Setting $\partial_{x_i}\bigl[x_i^{1/2}(1 + c_{\rm He} - x_i)\bigr] = 0$ proves a **unique global minimum** of self-generated turbulence (maximum shell diffusive transparency) at
$$x_i^* = \frac{1 + c_{\rm He}(T)}{3} \xrightarrow{\text{pure H}} \frac{1}{3} \qquad (x_i^* = 0.33937\text{ at }T=3000\,\mathrm{K},\;\chi_{\rm He}=0.10).$$
For $x_i$ falling further below $\epsilon < 1/8$ ($x_i \lesssim 0.16$), the turbulent MHD cascade cuts off at the ion-neutral damping scale $l_{\rm min}$ (Xu et al. 2016, arXiv:1506.05585; Brahimi et al. 2020, arXiv:1909.04530; Recchia et al. 2022), extinguishing ambient scattering waves as well while $v_{A,i}\propto x_i^{-1/2}$ rises above $v_{\rm sh}$ and terminates low-energy DSA.

### 3. Theorem 2: Shell-Recombination Electron Column Bound and Characteristic Stopping Scale
Consider the collapsed radiative shell ($T_{\rm sh}\lesssim 10^4\,\mathrm{K}$) recombining from $x_i\approx 1$ to $x_i \ll 1$. Since photoionization and collisional ionization are non-negative, the recombination ODE satisfies
$$-\frac{dx_i}{dt} = \alpha_B(T_{\rm sh}) n_{\rm sh} x_i^2 - \left[q_{\rm coll} n_e + q_{\rm ph}\right](1 - x_i) \le \alpha_B(T_{\rm sh}) n_{\rm sh} x_i^2.$$
Dividing by $\alpha_B(T_{\rm sh}) x_i > 0$ and integrating from cooling onset $t_{\rm cool}$ ($x_i \approx 1$) to the wave-damping transparency epoch $t(x_i)$ yields an exact lower bound on the **shell's accumulated free-electron column**:
$$\Sigma_{\rm rec}(x_i) \equiv \int_{t_{\rm cool}}^{t(x_i)} n_{\rm sh}(t)\,x_i(t)\,dt \;\ge\; \int_{x_i}^{1} \frac{dx}{\alpha_B(T_{\rm sh})\,x} = \frac{1}{\alpha_B(T_{\rm sh})}\ln\!\left(\frac{1}{x_i}\right).$$
Crucially, the shell density $n_{\rm sh} = \chi_{\rm sh} n_{H,0}$ cancels **identically**. Using the non-relativistic Coulomb energy-loss rate per nucleon (Mannheim & Schlickeiser 1994, arXiv:astro-ph/9402042 Eqs. 4.12 & 4.16) for $\beta \gg \beta_e$,
$$-\left(\frac{dE}{dt}\right)_{\rm coul} = \frac{3\sigma_T m_e c^4 \ln\Lambda_C}{2}\sqrt{\frac{m_p}{2 E}}\,\frac{Q_{\rm eff}^2}{A}\,n_e,$$
and integrating $E^{1/2}dE$ over the shell electron column $\Sigma_{\rm ODE}$ defines the **characteristic shell-resident Coulomb stopping scale** (the bare-ion kinetic energy whose Coulomb range equals $\Sigma_{\rm ODE}$):
$$E_{\rm rec}(Z,A) = \left[\frac{9}{4}\sigma_T m_e c^4 \ln\Lambda_C \sqrt{\frac{m_p}{2}}\,\frac{Z^2}{A}\,\Sigma_{\rm ODE}\right]^{2/3}.$$
Evaluating at $x_i=0.15, T_{\rm sh}=5000\,\mathrm{K}$ gives $\Sigma_{\rm CaseB}=4.29\times 10^{12}\,\mathrm{cm^{-3}\,s}$ ($E_{\rm CaseB}(\mathrm{H})=16.0\,\mathrm{MeV/n}$); including shock UV self-radiation delay in the full ODE raises $\Sigma_{\rm ODE}$ to $(0.82\text{–}1.68)\times 10^{13}\,\mathrm{cm^{-3}\,s}$ across $n_0 \in [0.35, 7.0]\,\mathrm{cm^{-3}}$, yielding $E_{\rm rec}(\mathrm{H})=28.4,\,24.6,\,25.8,\,39.6\,\mathrm{MeV/n}$ (Fiducial, WIM, WNM, W44), $E_{\rm rec}(\mathrm{O})=62.0\text{–}99.9\,\mathrm{MeV/n}$, and $E_{\rm rec}(\mathrm{Fe,bare})=129.5\text{–}208.6\,\mathrm{MeV/n}$.

**Why $E_{\rm rec}(Z,A)$ is a characteristic scale, not a minimum-energy floor for the released spectrum:** The bound $\Sigma_{\rm rec}(x_i)$ applies strictly to the shell's electron column from $t_{\rm tr}$ to $t(x_i=0.15)$. In the full 1D transport PDE (`[3b]`), the released spectrum fills in well below $E_{\rm rec}$ for four explicit physical reasons:
1. *Continuous Coulomb cooling fill-in (Theorem 3):* Even under a uniform column $\Sigma_{\rm ODE}$, higher-energy ions cool into $E < E_{\rm rec}$ as an $N(E)\propto E^{+1/2}$ tail ($E_{f10}=0.385\,E_{\rm rec}$, with $24.2\%$ of surviving ions residing below $E_{\rm rec}$ for $s=1.6$).
2. *Hot-cavity buffering in ionized ambient media:* In WIM (`B3`), ions confined inside the rarefied hot interior cavity ($n_{\rm bub} \ll n_{\rm sh}$) bypass the dense shell until merging, lowering proton `tot_rel` from $E_{f50}/E_{\rm rec}=1.79$ (`esc_cont`) to $0.37$ ($E_{\rm eff,Tat}(0.1)/E_{\rm rec}=0.28$, i.e. $6.98$ vs. $24.6\,\mathrm{MeV/n}$).
3. *Late-time shock injection and rapid upstream bypass:* In neutral WNM (`B4`, after overtaking $r_{\rm if}$) and under Tatischeff et al.'s $\beta^{-0.5}$ diffusion law (`S6`), ions injected near or after $t_{\rm sf}$ diffuse upstream after traversing only a fraction of $\Sigma_{\rm ODE}$, yielding proton `tot_rel` ratios $E_{f50}/E_{\rm rec} = 0.56$ (`B4`) and $0.46$ (`S6`) and $E_{\rm eff,Tat}(0.1)/E_{\rm rec} = 0.44$ (`B4`) and $0.23$ (`S6`, i.e. $6.49$ vs. $28.4\,\mathrm{MeV/n}$).
4. *Partial stripping and post-recombination neutral stopping:* Brown–Moak electron capture lowers $Q_{\rm eff}^2/A$ below bare $Z^2/A$ for $\mathrm{Fe}$ ($E_{f50}/E_{\rm rec,bare}=0.64\text{–}0.90$), whereas neutral-gas Bethe–Bloch stopping after $x_i < 0.15$ pushes `esc_cont` $\mathrm{H/He}$ above $E_{\rm rec}$ in Fiducial/WIM/W44 ($E_{f50}/E_{\rm rec}=1.37\text{–}2.12$).

### 4. Theorem 3: Gradual Turnover vs. Barrier Cutoff, Sub-MeV Tail Physics, and Rigidity Scaling
- **Cooling-flow gradual turnover and fill-in below $E_*$:** Under pure Coulomb/Bethe–Bloch cooling $|\dot{E}| = K E^{-1/2}$ ($K \propto (Q_{\rm eff}^2/A) n_e$), the continuity equation $\partial_t N + \partial_E(\dot{E} N) = 0$ for an initial power law $N_0(E) = C E^{-s}$ ($s=(\alpha-1)/2=1.6$ for $\alpha=4.2$) admits the exact Green's function
  $$N(E,t) = C\,E^{1/2}\left(E^{3/2} + E_*^{3/2}\right)^{-(2s+1)/3}, \qquad E_* = \left(\frac{3}{2} K t\right)^{2/3},$$
  which transitions smoothly from $N \propto E^{-s}$ above $E_*$ to $N \propto E^{+1/2}$ ($f(p) \propto p^{-1}$) below $E_*$. Setting $N/N_0 = 0.50$ and $0.10$ gives exact universal turnover ratios $E_{f50}/E_* = (2^{3/(2s+1)}-1)^{-2/3} = 1.346$, $E_{f10}/E_* = (10^{3/(2s+1)}-1)^{-2/3} = 0.385$, width $\Delta_{\rm turn} = 0.54\,\mathrm{dex}$, and surviving fraction at $E < E_*$ equal to $1 - 2^{-(2s-2)/3} = 24.2\%$ (for $s=1.6$)—explicitly showing why a stopping column produces a gradual turnover that fills in below $E_*$, never a hard cutoff.
- **Partial-stripping Bragg tail and hot-plasma Chandrasekhar suppression:** Below $E \sim 1\text{–}2\,\mathrm{MeV/n}$, equilibrium electron capture $Q_{\rm BM}(\beta,Z) = Z[1 - 1.034\exp(-137\beta Z^{-0.688})]$ (Mannheim & Schlickeiser 1994 Eq. 4.34) reduces $Q_{\rm eff}^2/A$ below the Bragg peak, compressing bare $(Z^2/A)^{2/3}$ splitting ($\mathrm{Fe/H}=5.26$) and flattening the sub-MeV tail. Conversely, in hot superbubble plasma ($T_e \sim 2\text{–}4\times 10^6\,\mathrm{K}$), the exact Chandrasekhar plasma-dispersion factor $W_e(\beta/\beta_e) = \mathrm{erf}(x) - \frac{2}{\sqrt{\pi}}(1+m_e/M)x e^{-x^2}$ ($\beta_e=\sqrt{2k_B T_e/(m_e c^2)}$) suppresses Coulomb stopping as $\beta^3$ below the thermal-electron-speed match energy $E_{{\rm th},e} \equiv (m_p/m_e) k_B T_e \approx 0.63\,(T_e/4\times 10^6\,\mathrm{K})\,\mathrm{MeV/n}$ (Coulomb loss peak $T_m \approx 1.22\,(T_e/4\times 10^6\,\mathrm{K})\,\mathrm{MeV/n}$, Mannheim & Schlickeiser 1994 Eq. 4.23). At $n_{\rm SB}=0.01\,\mathrm{cm^{-3}}, T_0=4\times 10^6\,\mathrm{K}$ (`B6_HIM`), the cumulative electron column over $350\,\mathrm{kyr}$ is too small to attenuate $\mathrm{H,He}$ even at $E \sim E_{{\rm th},e}$ ($f_{\rm norm,\min}=0.90, 1.00$), and produces only a partial trough ($f_{\rm norm,\min}=0.38\text{–}0.10$) in thermalized $\mathrm{C\text{–}Fe}$ ($Q_{\rm th}$ from Tatischeff et al. 2021 Table 3) above an unattenuated sub-$0.1\,\mathrm{MeV/n}$ tail whose number integral diverges as $E_{\min}^{-0.6}$. Increasing density to $n_{\rm SB}=0.05\,\mathrm{cm^{-3}}, T_0=2\times 10^6\,\mathrm{K}$ (`B7_DenseSB_n005`) boosts Coulomb losses by $>5\times$ and halves $E_{{\rm th},e}$, producing genuine $>99\%$ turnovers across all seven species ($E_{f50}=2.12\text{–}11.8\,\mathrm{MeV/n}$, $E_{f10}=0.59\text{–}2.47\,\mathrm{MeV/n}$).
- **Exponential barrier cutoff regime:** Only when the upstream escape Péclet number $\mathrm{Pe}_{\rm up}(E) + \phi_{\rm pre}(E) \gg 1$ (early ST phase or pre-merging HIM continuous escape) or an undamped shell has $\Delta R_{\rm sh}/\ell_{\rm loss}(E) \gg 1$ ($\ell_{\rm loss}=\sqrt{D_{\rm sh}\tau_{\rm loss}}$) does the escaping spectrum acquire an exponential cutoff $\propto \exp(-\mathrm{Pe})$ or $\exp(-\Delta R_{\rm sh}/\ell_{\rm loss})$.
- **Self-regulated rigidity invariance:** Because proton streaming drives $I_{\rm self}(k) \propto R^{5-\alpha}$ for $f_p \propto p^{-\alpha}$, the quasi-linear mean free path $\lambda_{\rm mfp,s} \propto R_s / I_{\rm self}(R_s) \propto (A/Q_{\rm eff})^{\alpha-4}\lambda_{\rm mfp,p}$ is completely independent of $A/Q_{\rm eff}$ at $\alpha=4$ and only weakly enhanced ($(A/Q_{\rm eff})^{0.2}$) at $\alpha=4.2$.

### 5. Coupled 1D Spherical Moving-Mesh Fokker–Planck + Wave PDE Formulation
For each species $s\in\{\mathrm{H,He,C,O,Ne,Si,Fe}\}$, we solve the coupled spherical Parker/Fokker–Planck transport equation in $(r, p_n, t)$ (where $p_n = p/A$ is momentum per nucleon) on a 3-zone Arbitrary Lagrangian–Eulerian (ALE) moving mesh spanning Zone 1 (hot cavity $[0, R_{\rm in}(t)]$, $N_{\rm cav}=28$), Zone 2 (cooling/recombining shell $[R_{\rm in}(t), R_{\rm sh}(t)]$, $N_{\rm sh}=36$), and Zone 3 (upstream precursor & escape buffer $[R_{\rm sh}(t), (1+\chi_{\rm esc})R_{\rm sh}(t)]$, $\chi_{\rm esc}=0.15$, $N_{\rm up}=24$), with $N_p=100$ logarithmic bins over $E\in[0.005, 10^5]\,\mathrm{MeV/n}$ and $N_t=400$ logarithmic time steps:
$$\frac{\partial f_s}{\partial t} + \frac{1}{r^2}\frac{\partial}{\partial r}\!\left[r^2\left((u + v_{A,\rm drift})f_s - D_{rr,s}\frac{\partial f_s}{\partial r}\right)\right] = \frac{1}{p_n^2}\frac{\partial}{\partial p_n}\!\left[p_n^2\left(\frac{p_n}{3}(\nabla\cdot\mathbf{u}) + \left|\frac{dp_n}{dt}\right|_{s,\rm loss}\right)f_s\right] - \frac{f_s}{\tau_{{\rm frag},s}} + Q_{{\rm inj},s}.$$
Key numerical and physical ingredients:
1. **Wave-energy PDE:** Coupled to protons ($s=\mathrm{H}$), we evolve $I(r,k,t)$ via an exact analytical Riccati step balancing resolved streaming $S_{\rm CR}=\max(0,-v_{A,\rm eff}\partial_r P_{{\rm CR},p})$ + subgrid shock-precursor streaming $\Gamma_{\rm CR,sh}=\frac{\pi}{8}\frac{v_{A,\rm eff} v_{\rm eff}}{D_B}P_{\rm sh}$ (Drury et al. 1996, arXiv:astro-ph/9510066; Cristofari et al. 2026) with physical precursor damping length $x_d(p)=(D_{\rm pre}/v_{\rm eff})\ln(\Gamma_{\rm CR,sh}/\Gamma_{\rm lin})$ against $\Gamma_{\rm IN} + \Gamma_{\rm FG}(r_L > l_{\rm min}) + a_{\rm NLL} I$ (Recchia et al. 2022). Heavy ions interpolate $I(r,R_s,t)$ and $v_{A,\rm drift}(r,R_s,t)$ strictly by rigidity $R_s=(A/Q_{\rm eff})p_n c/e$, with flux-limited radial diffusivity $D_{rr}=\kappa_{\rm geom} D_{\rm QLT} D_{\rm free}/(D_{\rm QLT}+D_{\rm free})$.
2. **Grid-independent shock-face Scharfetter–Gummel precursor barrier:** Unresolved shock precursors ($x_d(p) < \Delta r_{\rm up,0}$) act in series at the shock face via exact exponential conductance $G_{\rm pre} = A_{\rm sh} v_{\rm eff}/(e^{\phi_{\rm sub}}-1)$, preserving exact particle conservation while preventing grid-dependent ST leakage in neutral media.
3. **Conservative implicit operator splitting:** Radial ALE finite-volume advection–diffusion and momentum-space cooling/adiabatic ($\nabla\cdot\mathbf{u}=-d\ln\rho/dt$ Lagrangian compression/expansion) + nuclear fragmentation are solved via positivity-preserving implicit tridiagonal linear solves, conserving total particle number (`injected = escaped + remaining + thermalized + fragmented`) to $< 2.3\times 10^{-15}$ across all 147 species PDEs.
4. **Thermal-leakage-anchored DSA injection:** Shock injection uses untruncated reference integral $I_{P,\rm ref}$ to normalize $f_0(p_{\rm inj})$ (preventing unphysical low-energy pileup when upstream ion-neutral damping pushes $R_{\max}$ down via Cristofari et al. 2026), shuts off cleanly when $\mathcal{M}<2$ or $v_{\rm sh} < 1.25\,v_{A,i,\rm up}$, and evaluates both continuous escape (`esc_cont`) through $R_{\rm esc}$ and total lifetime release (`tot_rel` = `esc_cont` + merging release at $t_{\rm fade}$). Note that in `B6_HIM_Tat21`, because `tot_rel` for $\mathrm{He}$ is slightly steeper at $10\text{–}100\,\mathrm{MeV/n}$ ($\gamma=4.34$) than at $1\,\mathrm{GeV/n}$ ($\gamma_{\rm he}=4.14$), $f_{\rm norm}(\mathrm{He}) > 1$ everywhere below $1\,\mathrm{GeV/n}$, which is why a sharp-cutoff power-law integral at $E_{\min}=0.1\,\mathrm{MeV/n}$ formally returns $0.072 < 0.10\,\mathrm{MeV/n}$ (just as $\mathrm{H}$ returned $0.006 < 0.01\,\mathrm{MeV/n}$ at $E_{\min}=0.01$)—confirming again that number-integral cutoffs are ill-posed for unattenuated HIM spectra and must be replaced by $E_{f50}$, $f_{\rm norm,\min}$, and $R_{\rm diff}(\mathrm{H/Fe};E)$.

## Verification

The self-contained script `verify.py` (Python 3 standard library, `numpy`, `scipy` only; zero network calls; cgroup-aware parallel runtime $79.84\,\mathrm{s}$ on a 10-CPU quota; exit code `0`) independently verifies:
1. **Analytical theorems & microphysics (`[1]`):** Two-fluid cubic dispersion max relative residual ($6.84\times 10^{-16} < 10^{-14}$), exact evanescence strictly for $\epsilon < 1/8$, non-monotonic shell transparency minimum ($x_i^* = 0.33937$ exact vs. $0.33941$ numerical), neutral H Bethe–Bloch+Bloch $B'$+Lindhard stopping power ($671.1, 102.1, 15.3\,\mathrm{MeV\,cm^2\,g^{-1}}$ at $1, 10, 100\,\mathrm{MeV}$) and ionized/neutral ratio ($3.48\text{–}5.94\times$), pure-cooling analytical Green's function check of the momentum FV solver ($3.22\%$ max relative error over $0.05\text{–}50\,\mathrm{MeV}$, low-$E$ slope $+0.494$ vs. exact $+0.500$, plus exact Theorem 3 fill-in metrics $E_{f50}/E_* = 1.346$, $E_{f10}/E_* = 0.385$, $24.2\%$ below $E_*$), and the shell-recombination column bound $\Sigma_{\rm ODE} \ge \Sigma_{\rm CaseB}$ across all four radiative ISM benchmarks.
2. **Hydrodynamics & conservation (`[2]`):** Sarkar et al. (2021) Fiducial $n_0=1$ hydro benchmark ($R(30\,\mathrm{kyr})=19.99\,\mathrm{pc}$, $R(130\,\mathrm{kyr})=29.32\,\mathrm{pc}$, $N_{\rm UV}=1.93\times 10^{60}$) and machine-precision particle conservation ($\le 2.23\times 10^{-15}$) across all 21 runs (147 species PDEs).
3. **Full 7-species benchmark matrix (`[3]`) & exact transport ratios to $E_{\rm rec}$ (`[3b]`):** Verifying no artificial clamping in $E_{f50}/E_{f10}$ (strictly `none` when uncrossed, as for $\mathrm{H,He}$ in `B6_HIM`) and explicitly quantifying $E_{f50}/E_{\rm rec}$ ($0.37\text{–}1.34$ for $\mathrm{H}$) and $E_{\rm eff,Tat}(0.1)/E_{\rm rec}$ ($0.23\text{–}1.07$ for $\mathrm{H}$) across all radiative runs.
4. **Time-resolved escape evolution (`[4]`), 10-run physical sensitivity suite (`[5]`), $E_{\min}\in[0.01,1.0]\,\mathrm{MeV/n}$ sensitivity table (`[6a]`), integral-limit-independent differential flux ratios $R_{\rm diff}(\mathrm{H/Fe};E)$ & abundance-ratio bias (`[6b]`), honest multi-band slope comparison vs. Tatischeff et al. (2021) Table 2 (`[6c]`), and 3-level joint $(N_r, N_p, N_t)$ grid convergence (`[7]`):** Confirming $< 0.54\text{–}7.60\%$ convergence between baseline ($1.0\times$) and fine ($1.5\times$) grids in Fiducial and $0.19\text{–}4.94\%$ in WNM, $B_0$-invariance ($<15\%$ across $B_0\in[3,10]\,\mu\mathrm{G}$), $<1\%$ $E_{\min}$-sensitivity for radiative `B1–B4` vs. full $E_{\min}$-control in `B6_HIM`, and the $2.75\times$ ($E_{f50}$) / $21\times$ ($f_{\rm norm,\min}$) hot-plasma partial-ionization shift for $\mathrm{Fe}$ in HIM.

Exact verbatim output of `python3 verify.py` (run from `/tmp` with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`):

```text
==================================================================================================
PC-5796 VERIFICATION SUITE: LOW-ENERGY COSMIC-RAY RELEASE FROM RADIATIVE SNRs
==================================================================================================

[1] ANALYTICAL THEOREMS & MICROPHYSICS CHECKS
  Theorem 1 (Two-Fluid Cubic): max rel residual = 6.839e-16 (<1e-14), evanescence strictly eps<1/8 = True
  Theorem 1 (Transparency min): x_i* exact = 0.33937, numerical = 0.33941 (pure H = 1/3)
  Stopping S/rho(H0) [MeV cm^2/g]: 0.1M=1972.3, 1M=671.1, 10M=102.1, 100M=15.3; Ion/Neut(1-100M)=5.94x, 4.26x, 3.48x
  Theorem 3 (Pure-Cooling Green's Fn): max rel err (0.05-50 MeV) = 3.22%, low-E slope = +0.494 (exact +0.500)
  Theorem 3 (Fill-in below E_*, s=1.6): E_f50/E_* = 1.346, E_f10/E_* = 0.385, dex = 0.54, frac(E<E_*) = 24.2%
  Theorem 2 (Shell-Recombination Column Bound Sigma_rec = int n_e dt [t_tr -> x_i=0.15] -> scale E_rec, NOT a release floor):
    Fiducial (n=1.0) : t(x=0.15)= 88.4 kyr | Sigma_ODE=1.01e+13 >= CaseB=4.29e+12 cm^-3 s -> E_rec(H)=28.4, O= 71.5, Fe_bare=149.3 MeV/n (pure Case-B H=16.0)
    WIM (n=0.35)     : t(x=0.15)=318.5 kyr | Sigma_ODE=8.19e+12 >= CaseB=4.29e+12 cm^-3 s -> E_rec(H)=24.6, O= 62.0, Fe_bare=129.5 MeV/n (pure Case-B H=16.0)
    WNM (n=0.35)     : t(x=0.15)=342.7 kyr | Sigma_ODE=8.78e+12 >= CaseB=4.29e+12 cm^-3 s -> E_rec(H)=25.8, O= 64.9, Fe_bare=135.6 MeV/n (pure Case-B H=16.0)
    W44 (n=7.0)      : t(x=0.15)= 24.2 kyr | Sigma_ODE=1.68e+13 >= CaseB=4.36e+12 cm^-3 s -> E_rec(H)=39.6, O= 99.9, Fe_bare=208.6 MeV/n (pure Case-B H=16.2)

[2] HYDRO BENCHMARK & MACHINE-PRECISION CONSERVATION
  Fiducial n=1 vs Sarkar+21: R(30kyr)=19.99 pc (ref 20.0), R(130kyr)=29.32 pc (ref 29.0), N_uv=1.93e+60 (ref 2.0e60), E_rad/E=0.71
  Max particle-conservation error across all 21 runs (147 species PDEs): 2.23e-15 (<1e-12)

[3] 7-SPECIES BENCHMARK MATRIX (E_f50, E_f10, dex, f_min, E_Tat(E_min=0.1) [MeV/n] & SLOPES)

  --- B1_Fiducial_Active (rad=True, t_sf=36.1 kyr, cons=1.31e-15) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  32.56 |   5.50 |  0.77 | 0.000@ 0.010 |     25.927 |    1.78 |      2.72 |     2.38 | 3.79 |  0.26
             He   |  51.38 |   9.24 |  0.74 | 0.000@ 0.010 |     40.444 |    1.76 |      2.21 |     2.10 | 3.80 |  0.32
             C    |  79.97 |  19.95 |  0.60 | 0.000@ 0.010 |     73.373 |    1.30 |      1.40 |     1.45 | 3.77 |  0.31
             O    |  88.42 |  23.27 |  0.58 | 0.000@ 0.010 |     83.848 |    1.22 |      1.21 |     1.31 | 3.77 |  0.31
             Ne   |  95.40 |  25.82 |  0.57 | 0.000@ 0.010 |     92.575 |    1.17 |      1.07 |     1.21 | 3.76 |  0.31
             Si   | 106.61 |  29.85 |  0.55 | 0.000@ 0.010 |    106.699 |    1.14 |      0.89 |     1.08 | 3.74 |  0.30
             Fe   | 124.74 |  35.65 |  0.54 | 0.000@ 0.010 |    130.056 |    1.12 |      0.71 |     0.96 | 3.72 |  0.30
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=3.23x, E_Tat(Fe)/E_Tat(H)=5.02x
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  45.63 |  10.33 |  0.65 | 0.000@ 0.010 |     42.943 |    0.38 |      2.16 |     1.52 | 3.79 |  0.26
             He   |  54.36 |  14.45 |  0.58 | 0.000@ 0.010 |     55.264 |   -0.02 |      1.69 |     1.11 | 3.80 |  0.32
             C    |  81.57 |  23.34 |  0.54 | 0.000@ 0.010 |     84.933 |   -0.49 |      0.84 |     0.44 | 3.77 |  0.31
             O    |  89.78 |  26.17 |  0.54 | 0.000@ 0.010 |     94.726 |   -0.52 |      0.64 |     0.31 | 3.77 |  0.31
             Ne   |  96.64 |  28.58 |  0.53 | 0.000@ 0.010 |    102.943 |   -0.52 |      0.50 |     0.22 | 3.76 |  0.31
             Si   | 107.64 |  32.26 |  0.52 | 0.000@ 0.010 |    116.516 |   -0.45 |      0.32 |     0.14 | 3.74 |  0.30
             Fe   | 125.36 |  37.25 |  0.53 | 0.000@ 0.010 |    138.678 |   -0.23 |      0.25 |     0.17 | 3.72 |  0.30
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=2.21x, E_Tat(Fe)/E_Tat(H)=3.23x

  --- B2_Fiducial_Quenched (rad=True, t_sf=36.1 kyr, cons=1.01e-15) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  37.96 |   6.55 |  0.76 | 0.000@ 0.010 |     30.486 |    1.69 |      2.54 |     2.25 | 3.76 |  0.24
             He   |  57.74 |  11.01 |  0.72 | 0.000@ 0.010 |     46.861 |    1.65 |      2.07 |     1.97 | 3.77 |  0.30
             C    |  85.14 |  21.17 |  0.60 | 0.000@ 0.010 |     80.340 |    1.27 |      1.31 |     1.39 | 3.74 |  0.29
             O    |  93.36 |  24.33 |  0.58 | 0.000@ 0.010 |     91.207 |    1.20 |      1.12 |     1.25 | 3.74 |  0.29
             Ne   | 100.28 |  27.07 |  0.57 | 0.000@ 0.010 |    100.320 |    1.16 |      0.99 |     1.15 | 3.73 |  0.29
             Si   | 111.24 |  31.08 |  0.55 | 0.000@ 0.010 |    115.384 |    1.13 |      0.80 |     1.03 | 3.71 |  0.28
             Fe   | 129.71 |  37.61 |  0.54 | 0.000@ 0.010 |    141.894 |    1.13 |      0.57 |     0.88 | 3.69 |  0.28
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=2.99x, E_Tat(Fe)/E_Tat(H)=4.65x
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  46.28 |  10.72 |  0.64 | 0.000@ 0.010 |     45.347 |    0.15 |      2.11 |     1.40 | 3.76 |  0.24
             He   |  60.14 |  14.94 |  0.60 | 0.000@ 0.010 |     60.544 |   -0.13 |      1.66 |     1.04 | 3.77 |  0.30
             C    |  86.52 |  23.99 |  0.56 | 0.000@ 0.010 |     91.730 |   -0.68 |      0.79 |     0.33 | 3.74 |  0.29
             O    |  94.58 |  27.03 |  0.54 | 0.000@ 0.010 |    102.007 |   -0.73 |      0.57 |     0.18 | 3.74 |  0.29
             Ne   | 101.36 |  29.39 |  0.54 | 0.000@ 0.010 |    110.748 |   -0.74 |      0.41 |     0.09 | 3.73 |  0.29
             Si   | 112.13 |  33.41 |  0.53 | 0.000@ 0.010 |    125.266 |   -0.70 |      0.21 |    -0.02 | 3.71 |  0.28
             Fe   | 130.23 |  39.21 |  0.52 | 0.000@ 0.010 |    150.651 |   -0.49 |      0.06 |    -0.04 | 3.69 |  0.28
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=2.25x, E_Tat(Fe)/E_Tat(H)=3.32x

  --- B3_WIM_Active (rad=True, t_sf=65.8 kyr, cons=5.19e-16) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |   9.06 |   1.62 |  0.75 | 0.000@ 0.010 |      6.980 |    2.80 |      3.51 |     3.25 | 3.90 |  0.31
             He   |  20.11 |   2.04 |  0.99 | 0.000@ 0.010 |     11.394 |    2.88 |      3.36 |     3.18 | 3.94 |  0.37
             C    |  48.53 |   5.12 |  0.98 | 0.000@ 0.010 |     26.951 |    2.30 |      2.81 |     2.64 | 3.93 |  0.36
             O    |  57.60 |   6.57 |  0.94 | 0.000@ 0.010 |     33.050 |    2.16 |      2.65 |     2.49 | 3.92 |  0.36
             Ne   |  65.08 |   7.97 |  0.91 | 0.000@ 0.010 |     38.434 |    2.07 |      2.53 |     2.38 | 3.92 |  0.36
             Si   |  77.05 |  10.63 |  0.86 | 0.000@ 0.010 |     47.635 |    1.97 |      2.34 |     2.23 | 3.91 |  0.36
             Fe   |  99.39 |  17.30 |  0.76 | 0.000@ 0.010 |     65.542 |    1.95 |      2.05 |     2.05 | 3.90 |  0.36
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=4.73x, E_Tat(Fe)/E_Tat(H)=9.39x
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  44.13 |  11.19 |  0.60 | 0.000@ 0.010 |     40.449 |    0.06 |      2.15 |     1.40 | 3.90 |  0.31
             He   |  45.77 |  12.51 |  0.56 | 0.000@ 0.010 |     43.855 |   -0.03 |      2.04 |     1.31 | 3.94 |  0.37
             C    |  65.45 |  19.11 |  0.53 | 0.000@ 0.010 |     63.443 |   -0.58 |      1.25 |     0.65 | 3.93 |  0.36
             O    |  72.26 |  21.36 |  0.53 | 0.000@ 0.010 |     70.192 |   -0.63 |      1.03 |     0.51 | 3.92 |  0.36
             Ne   |  78.06 |  23.33 |  0.52 | 0.000@ 0.010 |     75.967 |   -0.63 |      0.88 |     0.42 | 3.92 |  0.36
             Si   |  87.76 |  26.44 |  0.52 | 0.000@ 0.010 |     85.522 |   -0.57 |      0.67 |     0.32 | 3.91 |  0.36
             Fe   | 105.77 |  31.26 |  0.53 | 0.000@ 0.010 |    101.733 |   -0.30 |      0.53 |     0.33 | 3.90 |  0.36
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=1.74x, E_Tat(Fe)/E_Tat(H)=2.52x

  --- B4_WNM_Active (rad=True, t_sf=65.8 kyr, cons=8.92e-16) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  14.54 |   2.28 |  0.81 | 0.000@ 0.010 |     11.427 |    2.59 |      3.21 |     2.99 | 3.82 |  0.30
             He   |  47.22 |   5.72 |  0.92 | 0.000@ 0.010 |     28.499 |    2.12 |      2.92 |     2.64 | 3.96 |  0.38
             C    |  72.37 |  11.53 |  0.80 | 0.000@ 0.010 |     49.512 |    1.49 |      2.35 |     2.07 | 3.95 |  0.38
             O    |  80.34 |  13.54 |  0.77 | 0.000@ 0.010 |     56.564 |    1.35 |      2.19 |     1.92 | 3.95 |  0.38
             Ne   |  86.94 |  15.29 |  0.75 | 0.000@ 0.010 |     62.496 |    1.27 |      2.06 |     1.81 | 3.94 |  0.38
             Si   |  97.71 |  18.06 |  0.73 | 0.000@ 0.010 |     72.086 |    1.19 |      1.87 |     1.67 | 3.94 |  0.38
             Fe   | 121.49 |  23.11 |  0.72 | 0.000@ 0.010 |     89.904 |    1.13 |      1.66 |     1.52 | 3.94 |  0.38
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=4.95x, E_Tat(Fe)/E_Tat(H)=7.87x
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  15.68 |   2.48 |  0.80 | 0.000@ 0.010 |     12.440 |    2.50 |      3.17 |     2.93 | 3.82 |  0.30
             He   |  47.51 |   6.21 |  0.88 | 0.000@ 0.010 |     30.033 |    1.99 |      2.89 |     2.57 | 3.96 |  0.38
             C    |  72.50 |  11.98 |  0.78 | 0.000@ 0.010 |     50.873 |    1.37 |      2.32 |     2.00 | 3.95 |  0.38
             O    |  80.44 |  13.93 |  0.76 | 0.000@ 0.010 |     57.855 |    1.25 |      2.15 |     1.86 | 3.95 |  0.38
             Ne   |  87.02 |  15.62 |  0.75 | 0.000@ 0.010 |     63.729 |    1.17 |      2.02 |     1.75 | 3.94 |  0.38
             Si   |  97.78 |  18.40 |  0.73 | 0.000@ 0.010 |     73.244 |    1.10 |      1.84 |     1.62 | 3.94 |  0.38
             Fe   | 121.51 |  23.30 |  0.72 | 0.000@ 0.010 |     90.895 |    1.06 |      1.63 |     1.48 | 3.94 |  0.38
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=4.65x, E_Tat(Fe)/E_Tat(H)=7.31x

  --- B5_W44_Active (rad=True, t_sf=13.5 kyr, cons=1.57e-15) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  44.85 |   2.14 |  1.32 | 0.000@ 0.010 |     21.072 |    2.57 |      2.99 |     2.83 | 3.66 |  0.18
             He   |  80.62 |  15.82 |  0.71 | 0.000@ 0.010 |     65.272 |    2.06 |      1.77 |     1.86 | 3.61 |  0.23
             C    | 104.71 |  36.37 |  0.46 | 0.001@ 0.010 |    111.307 |    1.68 |      1.20 |     1.36 | 3.59 |  0.22
             O    | 112.02 |  41.85 |  0.43 | 0.002@ 0.010 |    125.239 |    1.65 |      1.02 |     1.24 | 3.58 |  0.21
             Ne   | 117.88 |  45.10 |  0.42 | 0.002@ 0.010 |    136.887 |    1.63 |      0.88 |     1.15 | 3.57 |  0.21
             Si   | 126.65 |  50.23 |  0.40 | 0.004@ 0.010 |    156.700 |    1.62 |      0.68 |     1.03 | 3.55 |  0.20
             Fe   | 134.53 |  51.94 |  0.41 | 0.002@ 0.010 |    193.911 |    1.31 |      0.17 |     0.65 | 3.53 |  0.19
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=5.94x, E_Tat(Fe)/E_Tat(H)=9.20x
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |  54.17 |   2.21 |  1.39 | 0.000@ 0.010 |     22.945 |    2.62 |      2.92 |     2.81 | 3.66 |  0.18
             He   |  80.96 |  21.08 |  0.58 | 0.000@ 0.010 |     69.834 |    2.07 |      1.51 |     1.73 | 3.61 |  0.23
             C    | 104.89 |  38.77 |  0.43 | 0.001@ 0.010 |    113.987 |    1.72 |      1.04 |     1.29 | 3.59 |  0.22
             O    | 112.15 |  43.24 |  0.41 | 0.002@ 0.010 |    127.366 |    1.68 |      0.89 |     1.18 | 3.58 |  0.21
             Ne   | 117.99 |  46.26 |  0.41 | 0.002@ 0.010 |    138.635 |    1.66 |      0.77 |     1.11 | 3.57 |  0.21
             Si   | 126.72 |  51.07 |  0.39 | 0.004@ 0.010 |    157.948 |    1.64 |      0.60 |     1.00 | 3.55 |  0.20
             Fe   | 134.56 |  52.09 |  0.41 | 0.002@ 0.010 |    194.432 |    1.31 |      0.13 |     0.62 | 3.53 |  0.19
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=5.55x, E_Tat(Fe)/E_Tat(H)=8.47x

  --- B6_HIM_Tat21 (rad=False, t_sf=501.6 kyr, cons=7.91e-16) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |   none |   none |  none | 0.897@ 0.438 |      0.101 |    4.22 |      4.34 |     4.29 | 4.20 |  0.37
             He   |   none |   none |  none | 1.000@966.450 |      0.072 |    4.23 |      4.34 |     4.30 | 4.14 |  0.38
             C    |   0.72 |   none |  none | 0.375@ 0.155 |      0.290 |    3.94 |      4.28 |     4.15 | 4.14 |  0.38
             O    |   1.36 |   none |  none | 0.201@ 0.067 |      0.497 |    3.85 |      4.25 |     4.10 | 4.14 |  0.38
             Ne   |   1.85 |   none |  none | 0.111@ 0.029 |      0.732 |    3.77 |      4.23 |     4.05 | 4.14 |  0.38
             Si   |   1.69 |   none |  none | 0.123@ 0.036 |      0.705 |    3.68 |      4.18 |     3.99 | 4.14 |  0.38
             Fe   |   1.76 |   none |  none | 0.101@ 0.024 |      0.793 |    3.62 |      4.10 |     3.92 | 4.13 |  0.38
             Note: H, He have NO intrinsic 50% turnover (f_min=0.90, 1.00); E_Tat(0.1) is E_min-controlled (see [6a]).
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    | 200.83 |  65.60 |  0.49 | 0.000@ 0.010 |    689.423 |  -11.17 |     -3.76 |    -6.42 | 3.32 |  0.15
             He   | 197.83 |  56.75 |  0.54 | 0.000@ 0.010 |    307.844 |   -8.00 |     -1.94 |    -4.14 | 3.56 |  0.25
             C    | 197.96 |  56.89 |  0.54 | 0.000@ 0.010 |    308.370 |   -7.34 |     -1.94 |    -3.88 | 3.56 |  0.25
             O    | 198.03 |  56.96 |  0.54 | 0.000@ 0.010 |    308.624 |   -7.03 |     -1.94 |    -3.76 | 3.56 |  0.25
             Ne   | 198.10 |  57.02 |  0.54 | 0.000@ 0.010 |    308.865 |   -6.76 |     -1.92 |    -3.64 | 3.56 |  0.25
             Si   | 198.24 |  57.14 |  0.54 | 0.000@ 0.010 |    309.284 |   -6.26 |     -1.88 |    -3.42 | 3.56 |  0.25
             Fe   | 197.66 |  56.40 |  0.54 | 0.000@ 0.010 |    288.812 |   -5.07 |     -1.54 |    -2.76 | 3.58 |  0.26
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=0.45x, E_Tat(Fe)/E_Tat(H)=0.42x

  --- B7_DenseSB_n005 (rad=False, t_sf=200.0 kyr, cons=8.25e-16) ---
  [tot_rel ] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    |   2.52 |   0.72 |  0.54 | 0.005@ 0.010 |      1.631 |    3.68 |      4.22 |     4.01 | 4.17 |  0.34
             He   |   2.12 |   0.59 |  0.56 | 0.008@ 0.010 |      1.252 |    3.69 |      4.23 |     4.02 | 4.10 |  0.36
             C    |   4.83 |   1.38 |  0.55 | 0.002@ 0.010 |      3.162 |    2.92 |      3.99 |     3.58 | 4.09 |  0.36
             O    |   5.93 |   1.66 |  0.55 | 0.001@ 0.010 |      4.036 |    2.72 |      3.88 |     3.44 | 4.09 |  0.36
             Ne   |   6.94 |   1.96 |  0.55 | 0.001@ 0.010 |      4.880 |    2.58 |      3.79 |     3.33 | 4.09 |  0.36
             Si   |   8.70 |   2.19 |  0.60 | 0.001@ 0.010 |      5.746 |    2.42 |      3.63 |     3.18 | 4.09 |  0.36
             Fe   |  11.80 |   2.47 |  0.68 | 0.001@ 0.010 |      7.258 |    2.36 |      3.39 |     3.03 | 4.08 |  0.36
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=2.47x, E_Tat(Fe)/E_Tat(H)=4.45x
  [esc_cont] Spec |  E_f50 |  E_f10 |   dex | f_min@E_dip  | E_Tat(0.1) | g(3-30) | g(10-100) | g(3-160) | g_he | T(1G)
             H    | 148.23 |  40.10 |  0.57 | 0.000@ 0.010 |    290.333 |   -5.30 |     -0.86 |    -2.47 | 3.45 |  0.18
             He   | 173.82 |  39.98 |  0.64 | 0.000@ 0.010 |    196.741 |   -3.57 |      0.01 |    -1.29 | 3.69 |  0.28
             C    | 174.65 |  41.02 |  0.63 | 0.000@ 0.010 |    199.544 |   -3.19 |     -0.11 |    -1.20 | 3.68 |  0.28
             O    | 175.06 |  41.52 |  0.62 | 0.000@ 0.010 |    200.856 |   -3.02 |     -0.15 |    -1.16 | 3.68 |  0.28
             Ne   | 175.48 |  41.95 |  0.62 | 0.000@ 0.010 |    202.104 |   -2.86 |     -0.19 |    -1.12 | 3.68 |  0.28
             Si   | 176.32 |  42.69 |  0.62 | 0.000@ 0.010 |    204.383 |   -2.59 |     -0.23 |    -1.03 | 3.68 |  0.28
             Fe   | 179.80 |  44.24 |  0.61 | 0.000@ 0.010 |    200.569 |   -1.95 |     -0.16 |    -0.74 | 3.71 |  0.29
             Split (E_min=0.1): E_Tat(O)/E_Tat(H)=0.69x, E_Tat(Fe)/E_Tat(H)=0.69x

[3b] EXACT TRANSPORT RATIOS TO SHELL-RECOMBINATION SCALE E_rec (NOT A FLOOR)
  Run                  | Which    | E_rec(H) | E_f50/E_rec (H, He, O, Fe_bare)  | E_Tat(0.1)/E_rec (H, He, O, Fe_bare)
  B1_Fiducial_Active   | tot_rel  |    28.38 |  1.15,  1.81,  1.24,  0.84     |  0.91,  1.43,  1.17,  0.87
  B1_Fiducial_Active   | esc_cont |    28.38 |  1.61,  1.92,  1.26,  0.84     |  1.51,  1.95,  1.32,  0.93
  B2_Fiducial_Quenched | tot_rel  |    28.38 |  1.34,  2.03,  1.31,  0.87     |  1.07,  1.65,  1.28,  0.95
  B2_Fiducial_Quenched | esc_cont |    28.38 |  1.63,  2.12,  1.32,  0.87     |  1.60,  2.13,  1.43,  1.01
  B3_WIM_Active        | tot_rel  |    24.61 |  0.37,  0.82,  0.93,  0.77     |  0.28,  0.46,  0.53,  0.51
  B3_WIM_Active        | esc_cont |    24.61 |  1.79,  1.86,  1.17,  0.82     |  1.64,  1.78,  1.13,  0.79
  B4_WNM_Active        | tot_rel  |    25.76 |  0.56,  1.83,  1.24,  0.90     |  0.44,  1.11,  0.87,  0.66
  B4_WNM_Active        | esc_cont |    25.76 |  0.61,  1.84,  1.24,  0.90     |  0.48,  1.17,  0.89,  0.67
  B5_W44_Active        | tot_rel  |    39.64 |  1.13,  2.03,  1.12,  0.64     |  0.53,  1.65,  1.25,  0.93
  B5_W44_Active        | esc_cont |    39.64 |  1.37,  2.04,  1.12,  0.65     |  0.58,  1.76,  1.28,  0.93
  S6_Fid_Tat21Diff     | tot_rel  |    28.38 |  0.46,  1.23,  0.93,  0.64     |  0.23,  0.51,  0.46,  0.43
  S6_Fid_Tat21Diff     | esc_cont |    28.38 |  0.48,  1.23,  0.93,  0.64     |  0.24,  0.53,  0.46,  0.43

[4] TIME-RESOLVED ESCAPE SPECTRUM EVOLUTION (Fiducial n=1 & WNM n=0.35)
  --- B1_Fiducial_Active ---
  t(kyr) | x_sh  | R(pc) | v(km/s) | E_pk_H | E_pk_O | E_pk_Fe | dlnF/dlnE(1-10M) H / O | F_H(10M) | F_O(10M)
    15.1 | 1.000 |  15.3 |   396.0 | 1744.2 | 1744.2 |  1744.2 |   +4.15 /  +2.37 | 7.38e+33 | 3.22e+34
    30.4 | 1.000 |  20.1 |   222.2 | 1744.2 | 1744.2 |  1744.2 |   +3.09 /  +1.63 | 2.83e+34 | 5.36e+34
    50.6 | 0.878 |  23.0 |    98.3 | 1744.2 | 1744.2 |  1744.2 |   +1.90 /  +1.01 | 5.78e+35 | 7.64e+34
    80.1 | 0.188 |  25.7 |    82.6 | 1744.2 | 1513.1 |  1513.1 |   +1.45 /  +1.05 | 1.28e+36 | 6.04e+34
   131.2 | 0.075 |  29.4 |    61.7 |  966.4 |  422.3 |   422.3 |   +1.36 /  +1.03 | 2.15e+36 | 1.31e+35
   200.6 | 0.056 |  33.1 |    44.4 |  294.9 |  138.3 |   138.3 |   +1.24 /  +0.96 | 3.83e+36 | 3.32e+35
   301.8 | 0.037 |  36.9 |    31.3 |   93.3 |   51.1 |    93.3 |   +1.15 /  +0.86 | 6.29e+36 | 1.17e+36
  --- B4_WNM_Active ---
  t(kyr) | x_sh  | R(pc) | v(km/s) | E_pk_H | E_pk_O | E_pk_Fe | dlnF/dlnE(1-10M) H / O | F_H(10M) | F_O(10M)
    15.2 | 1.000 |  19.0 |   491.0 | 1744.2 | 1744.2 |  1744.2 |   -0.00 /  -0.24 | 1.31e+35 | 2.36e+35
    30.1 | 1.000 |  24.9 |   321.9 | 1744.2 | 1744.2 |  1744.2 |   -0.13 /  -0.31 | 5.40e+35 | 8.79e+35
    50.3 | 1.000 |  30.4 |   211.4 | 1744.2 | 1744.2 |  1744.2 |   +2.34 /  +1.56 | 2.93e+35 | 3.77e+35
    81.2 | 1.000 |  34.8 |    93.7 | 1744.2 | 1308.0 |  1308.0 |   -0.13 /  +0.05 | 1.03e+37 | 1.17e+36
   131.1 | 0.701 |  39.1 |    77.8 | 1744.2 |  825.8 |   702.7 |   -0.75 /  +0.05 | 9.77e+36 | 4.95e+35
   200.2 | 0.296 |  44.0 |    63.1 |  702.7 |  294.9 |   294.9 |   -0.43 /  -0.01 | 1.57e+37 | 1.31e+36
   300.2 | 0.169 |  49.6 |    46.7 |   62.5 |   93.3 |    93.3 |   +0.29 /  -0.16 | 2.31e+37 | 4.01e+36

[5] PHYSICAL SENSITIVITY SWEEPS [tot_rel, E_min=0.1 MeV/n]
  Run                  | H E_f50 | O E_f50 | Fe E_f50 | Fe/H(f50) | H E_Tat | O E_Tat | Fe E_Tat | Fe f_min | gO(10-100)
  B1_Fiducial_Active   |   32.56 |   88.42 |   124.74 |      3.83 |   25.93 |   83.85 |   130.06 |   0.0001 |       1.21
  S1_Fid_BareQ         |   32.56 |   88.42 |   125.15 |      3.84 |   25.97 |   85.44 |   137.00 |   0.0000 |       1.19
  S2_Fid_Kap1.0_Par    |   32.72 |   86.81 |   123.38 |      3.77 |   26.09 |   82.84 |   128.62 |   0.0001 |       1.19
  S3_Fid_Kap0.05_Tan   |   33.12 |   92.81 |   129.61 |      3.91 |   25.96 |   84.10 |   129.95 |   0.0001 |       1.26
  S4_Fid_HardDSA       |   36.90 |   92.12 |   128.46 |      3.48 |   30.10 |   91.11 |   142.78 |   0.0001 |       1.12
  S5_Fid_XiVel1        |   39.20 |   89.51 |   121.57 |      3.10 |   30.11 |   84.66 |   128.55 |   0.0001 |       1.36
  S6_Fid_Tat21Diff     |   12.98 |   66.31 |    95.12 |      7.33 |    6.49 |   32.65 |    63.80 |   0.0008 |       2.04
  S7_Fid_B0_3uG        |   28.77 |   95.57 |   132.43 |      4.60 |   23.03 |   88.55 |   136.81 |   0.0001 |       1.43
  S8_Fid_B0_10uG       |   29.08 |   79.61 |   119.98 |      4.13 |   24.42 |   74.47 |   118.49 |   0.0000 |       1.18
  S9_Fid_ChiEsc025     |   35.27 |   98.07 |   138.71 |      3.93 |   27.59 |   93.27 |   150.12 |   0.0001 |       1.19
  B6_HIM_Tat21         |    none |    1.36 |     1.76 |      none |    0.10 |    0.50 |     0.79 |   0.1014 |       4.25
  S10_HIM_BareQ        |    none |    1.82 |     4.83 |      none |    0.10 |    0.70 |     2.94 |   0.0048 |       4.25

[6a] LOWER-INTEGRATION-LIMIT (E_min) SENSITIVITY OF E_eff_Tat AND B(H/Fe) [tot_rel]
  --- E_min = 0.01 MeV/n ---
    B1_Fiducial_Active  : E_Tat H=25.872, O= 83.601, Fe=129.324 | Fe/H=  5.00x | B(H/Fe)= 1.94x
    B2_Fiducial_Quenched: E_Tat H=30.426, O= 90.955, Fe=141.173 | Fe/H=  4.64x | B(H/Fe)= 1.83x
    B3_WIM_Active       : E_Tat H= 6.940, O= 32.689, Fe= 64.218 | Fe/H=  9.25x | B(H/Fe)= 2.79x
    B4_WNM_Active       : E_Tat H=11.416, O= 56.308, Fe= 89.229 | Fe/H=  7.82x | B(H/Fe)= 2.29x
    B5_W44_Active       : E_Tat H=20.995, O=114.115, Fe=181.605 | Fe/H=  8.65x | B(H/Fe)= 2.03x
    S6_Fid_Tat21Diff    : E_Tat H= 5.973, O= 24.542, Fe= 59.305 | Fe/H=  9.93x | B(H/Fe)= 2.78x
    B7_DenseSB_n005     : E_Tat H= 1.350, O=  3.770, Fe=  6.709 | Fe/H=  4.97x | B(H/Fe)= 3.00x
    B6_HIM_Tat21        : E_Tat H= 0.006, O=  0.101, Fe=  0.260 | Fe/H= 42.42x | B(H/Fe)=11.78x
    S10_HIM_BareQ       : E_Tat H= 0.006, O=  0.207, Fe=  2.377 | Fe/H=387.11x | B(H/Fe)=41.17x
  --- E_min = 0.03 MeV/n ---
    B1_Fiducial_Active  : E_Tat H=25.891, O= 83.708, Fe=129.716 | Fe/H=  5.01x | B(H/Fe)= 1.94x
    B2_Fiducial_Quenched: E_Tat H=30.445, O= 91.063, Fe=141.556 | Fe/H=  4.65x | B(H/Fe)= 1.84x
    B3_WIM_Active       : E_Tat H= 6.953, O= 32.839, Fe= 64.894 | Fe/H=  9.33x | B(H/Fe)= 2.80x
    B4_WNM_Active       : E_Tat H=11.419, O= 56.409, Fe= 89.588 | Fe/H=  7.85x | B(H/Fe)= 2.29x
    B5_W44_Active       : E_Tat H=21.018, O=120.168, Fe=188.973 | Fe/H=  8.99x | B(H/Fe)= 2.05x
    S6_Fid_Tat21Diff    : E_Tat H= 6.203, O= 27.594, Fe= 61.298 | Fe/H=  9.88x | B(H/Fe)= 2.78x
    B7_DenseSB_n005     : E_Tat H= 1.498, O=  3.910, Fe=  6.998 | Fe/H=  4.67x | B(H/Fe)= 2.89x
    B6_HIM_Tat21        : E_Tat H= 0.030, O=  0.274, Fe=  0.517 | Fe/H= 17.03x | B(H/Fe)= 6.68x
    S10_HIM_BareQ       : E_Tat H= 0.030, O=  0.443, Fe=  2.677 | Fe/H= 87.92x | B(H/Fe)=16.91x
  --- E_min = 0.10 MeV/n ---
    B1_Fiducial_Active  : E_Tat H=25.927, O= 83.848, Fe=130.056 | Fe/H=  5.02x | B(H/Fe)= 1.94x
    B2_Fiducial_Quenched: E_Tat H=30.486, O= 91.207, Fe=141.894 | Fe/H=  4.65x | B(H/Fe)= 1.84x
    B3_WIM_Active       : E_Tat H= 6.980, O= 33.050, Fe= 65.542 | Fe/H=  9.39x | B(H/Fe)= 2.81x
    B4_WNM_Active       : E_Tat H=11.427, O= 56.564, Fe= 89.904 | Fe/H=  7.87x | B(H/Fe)= 2.30x
    B5_W44_Active       : E_Tat H=21.072, O=125.239, Fe=193.911 | Fe/H=  9.20x | B(H/Fe)= 2.07x
    S6_Fid_Tat21Diff    : E_Tat H= 6.487, O= 32.654, Fe= 63.803 | Fe/H=  9.84x | B(H/Fe)= 2.77x
    B7_DenseSB_n005     : E_Tat H= 1.631, O=  4.036, Fe=  7.258 | Fe/H=  4.45x | B(H/Fe)= 2.80x
    B6_HIM_Tat21        : E_Tat H= 0.101, O=  0.497, Fe=  0.793 | Fe/H=  7.89x | B(H/Fe)= 4.16x
    S10_HIM_BareQ       : E_Tat H= 0.101, O=  0.698, Fe=  2.938 | Fe/H= 29.16x | B(H/Fe)= 8.71x
  --- E_min = 0.30 MeV/n ---
    B1_Fiducial_Active  : E_Tat H=26.078, O= 84.154, Fe=130.603 | Fe/H=  5.01x | B(H/Fe)= 1.94x
    B2_Fiducial_Quenched: E_Tat H=30.658, O= 91.528, Fe=142.446 | Fe/H=  4.65x | B(H/Fe)= 1.84x
    B3_WIM_Active       : E_Tat H= 7.101, O= 33.546, Fe= 66.691 | Fe/H=  9.39x | B(H/Fe)= 2.81x
    B4_WNM_Active       : E_Tat H=11.475, O= 56.968, Fe= 90.468 | Fe/H=  7.88x | B(H/Fe)= 2.30x
    B5_W44_Active       : E_Tat H=21.449, O=132.914, Fe=198.727 | Fe/H=  9.27x | B(H/Fe)= 2.07x
    S6_Fid_Tat21Diff    : E_Tat H= 7.025, O= 40.677, Fe= 68.269 | Fe/H=  9.72x | B(H/Fe)= 2.75x
    B7_DenseSB_n005     : E_Tat H= 1.831, O=  4.224, Fe=  7.646 | Fe/H=  4.18x | B(H/Fe)= 2.70x
    B6_HIM_Tat21        : E_Tat H= 0.340, O=  0.865, Fe=  1.227 | Fe/H=  3.60x | B(H/Fe)= 2.57x
    S10_HIM_BareQ       : E_Tat H= 0.341, O=  1.078, Fe=  3.290 | Fe/H=  9.65x | B(H/Fe)= 4.48x
  --- E_min = 1.00 MeV/n ---
    B1_Fiducial_Active  : E_Tat H=26.581, O= 84.702, Fe=131.328 | Fe/H=  4.94x | B(H/Fe)= 1.93x
    B2_Fiducial_Quenched: E_Tat H=31.239, O= 92.104, Fe=143.178 | Fe/H=  4.58x | B(H/Fe)= 1.83x
    B3_WIM_Active       : E_Tat H= 7.531, O= 34.503, Fe= 68.371 | Fe/H=  9.08x | B(H/Fe)= 2.77x
    B4_WNM_Active       : E_Tat H=11.751, O= 57.740, Fe= 91.349 | Fe/H=  7.77x | B(H/Fe)= 2.29x
    B5_W44_Active       : E_Tat H=23.155, O=139.761, Fe=201.879 | Fe/H=  8.72x | B(H/Fe)= 2.03x
    S6_Fid_Tat21Diff    : E_Tat H= 7.845, O= 46.974, Fe= 73.005 | Fe/H=  9.31x | B(H/Fe)= 2.69x
    B7_DenseSB_n005     : E_Tat H= 2.131, O=  4.503, Fe=  8.225 | Fe/H=  3.86x | B(H/Fe)= 2.57x
    B6_HIM_Tat21        : E_Tat H= 0.819, O=  1.339, Fe=  1.801 | Fe/H=  2.20x | B(H/Fe)= 1.89x
    S10_HIM_BareQ       : E_Tat H= 0.820, O=  1.540, Fe=  3.691 | Fe/H=  4.50x | B(H/Fe)= 2.83x

[6b] INTEGRAL-LIMIT-INDEPENDENT DIFFERENTIAL FLUX RATIOS R_diff(H/Fe; E) & ABUNDANCE BIAS (E_min=0.1)
  Exact probe bin centers [MeV/n]: [0.102, 0.289, 1.007, 2.846, 9.88]
  Run                  | R_diff(H/Fe) @ 0.1 / 0.3 / 1.0 / 3.0 / 10 MeV/n | B(H/Fe,0.1) | B(He/Fe,0.1) | B(O/Fe,0.1) | N_H(>0.1)/N_PL(0.1, 3.0)
  B1_Fiducial_Active   |  1.68 /  3.91 / 10.32 / 16.10 / 16.58       |       1.94x |        1.63x |       1.20x | 0.023, 0.193
  B2_Fiducial_Quenched |  1.66 /  3.91 / 10.26 / 15.38 / 15.90       |       1.84x |        1.56x |       1.19x | 0.021, 0.177
  B3_WIM_Active        |  1.67 /  3.76 /  9.20 / 12.59 /  8.97       |       2.81x |        2.35x |       1.40x | 0.047, 0.391
  B4_WNM_Active        |  0.67 /  2.00 /  8.65 / 17.20 / 10.26       |       2.30x |        1.79x |       1.26x | 0.033, 0.279
  B5_W44_Active        |  0.57 /  3.45 / 25.01 / 59.52 / 47.92       |       2.07x |        1.39x |       1.13x | 0.022, 0.187
  S6_Fid_Tat21Diff     |  3.22 /  3.78 /  7.08 / 16.42 / 10.03       |       2.77x |        1.92x |       1.34x | 0.044, 0.366
  B7_DenseSB_n005      |  6.84 /  6.33 /  5.42 /  6.39 /  3.25       |       2.80x |        2.69x |       1.41x | 0.174, 1.455
  B6_HIM_Tat21         | 12.18 /  7.38 /  3.74 /  2.26 /  1.46       |       4.16x |        4.03x |       1.33x | 0.992, 8.289 [E_min-ctrl]
  S6_Fid_Tat21Diff He  : E_f50=34.83, E_eff_Tat(0.1)=14.39 MeV/n

[6c] HONEST COMPARISON OF LOW-ENERGY SLOPES VS. TATISCHEFF ET AL. (2021) TABLE 2
  Tat21 Table 2 inferred source slopes (E <= E_break): H = 4.10 +- 0.03 [4.07, 4.13], He = 3.98 +0.08/-0.20 [3.78, 4.06], O = 3.32 +0.18/-0.24 [3.08, 3.50]
  B1_Fiducial_Active   | (3-30) H=1.78 He=1.76 O=1.22 Fe=1.12 [H:OUT,He:OUT,O:OUT] | (10-100) H=2.72 He=2.21 O=1.21 | (3-160) H=2.38 He=2.10 O=1.31
  B3_WIM_Active        | (3-30) H=2.80 He=2.88 O=2.16 Fe=1.95 [H:OUT,He:OUT,O:OUT] | (10-100) H=3.51 He=3.36 O=2.65 | (3-160) H=3.25 He=3.18 O=2.49
  B4_WNM_Active        | (3-30) H=2.59 He=2.12 O=1.35 Fe=1.13 [H:OUT,He:OUT,O:OUT] | (10-100) H=3.21 He=2.92 O=2.19 | (3-160) H=2.99 He=2.64 O=1.92
  B5_W44_Active        | (3-30) H=2.57 He=2.06 O=1.65 Fe=1.31 [H:OUT,He:OUT,O:OUT] | (10-100) H=2.99 He=1.77 O=1.02 | (3-160) H=2.83 He=1.86 O=1.24
  S6_Fid_Tat21Diff     | (3-30) H=3.24 He=2.37 O=1.93 Fe=2.02 [H:OUT,He:OUT,O:OUT] | (10-100) H=3.34 He=2.71 O=2.04 | (3-160) H=3.31 He=2.62 O=2.06
  B7_DenseSB_n005      | (3-30) H=3.68 He=3.69 O=2.72 Fe=2.36 [H:OUT,He:OUT,O:OUT] | (10-100) H=4.22 He=4.23 O=3.88 | (3-160) H=4.01 He=4.02 O=3.44
  B6_HIM_Tat21         | (3-30) H=4.22 He=4.23 O=3.85 Fe=3.62 [H:OUT,He:OUT,O:OUT] | (10-100) H=4.34 He=4.34 O=4.25 | (3-160) H=4.29 He=4.30 O=4.10
  Two-component composite a_SB*HIM(n=0.01) + (1-a_SB)*WIM(n=0.35):
    a_SB=1.00          | (3-30) H=4.22 He=4.23 O=3.85 Fe=3.62 [H:OUT,He:OUT,O:OUT] | (10-100) H=4.34 He=4.34 O=4.25 | (3-160) H=4.29 He=4.30 O=4.10
    a_SB=0.80          | (3-30) H=4.16 He=4.18 O=3.82 Fe=3.61 [H:OUT,He:OUT,O:OUT] | (10-100) H=4.27 He=4.27 O=4.18 | (3-160) H=4.22 He=4.23 O=4.04
    a_SB=0.72          | (3-30) H=4.13 He=4.15 O=3.80 Fe=3.60 [H:IN,He:OUT,O:OUT] | (10-100) H=4.23 He=4.24 O=4.14 | (3-160) H=4.19 He=4.20 O=4.00
    a_SB=0.50          | (3-30) H=4.00 He=4.05 O=3.73 Fe=3.56 [H:OUT,He:IN,O:OUT] | (10-100) H=4.11 He=4.11 O=3.99 | (3-160) H=4.07 He=4.09 O=3.89
    a_SB=0.25          | (3-30) H=3.72 He=3.81 O=3.55 Fe=3.46 [H:OUT,He:IN,O:OUT] | (10-100) H=3.90 He=3.87 O=3.67 | (3-160) H=3.84 He=3.85 O=3.62
    a_SB=0.00          | (3-30) H=2.80 He=2.88 O=2.16 Fe=1.95 [H:OUT,He:OUT,O:OUT] | (10-100) H=3.51 He=3.36 O=2.65 | (3-160) H=3.25 He=3.18 O=2.49

[7] GRID REFINEMENT CONVERGENCE (0.75x vs 1.0x vs 1.5x in N_r, N_p, N_t; E_min=0.1)
  --- Fiducial Active [tot_rel] ---
    H : E_f50= 31.31/ 32.56/ 35.01 (7.00%), E_Tat(0.1)= 25.78/ 25.93/ 28.06 (7.60%), g(10-100)=2.67/2.72/2.58
    He: E_f50= 50.97/ 51.38/ 52.25 (1.66%), E_Tat(0.1)= 40.77/ 40.44/ 43.28 (6.55%), g(10-100)=2.17/2.21/2.08
    O : E_f50= 88.37/ 88.42/ 89.01 (0.66%), E_Tat(0.1)= 86.17/ 83.85/ 85.61 (2.05%), g(10-100)=1.23/1.21/1.00
    Fe: E_f50=123.91/124.74/126.02 (1.01%), E_Tat(0.1)=134.58/130.06/130.77 (0.54%), g(10-100)=0.79/0.71/0.51
  --- WNM Active [tot_rel] ---
    H : E_f50= 14.16/ 14.54/ 14.66 (0.78%), E_Tat(0.1)= 11.38/ 11.43/ 11.45 (0.19%), g(10-100)=3.17/3.21/3.18
    He: E_f50= 43.50/ 47.22/ 49.68 (4.94%), E_Tat(0.1)= 28.09/ 28.50/ 28.72 (0.76%), g(10-100)=2.85/2.92/2.89
    O : E_f50= 75.84/ 80.34/ 83.76 (4.09%), E_Tat(0.1)= 56.81/ 56.56/ 56.12 (0.78%), g(10-100)=2.09/2.19/2.17
    Fe: E_f50=116.63/121.49/126.25 (3.77%), E_Tat(0.1)= 91.95/ 89.90/ 88.39 (1.71%), g(10-100)=1.58/1.66/1.66

ALL VERIFICATION CHECKS PASSED (elapsed = 79.84 s).
```

## Sources

All sources listed below were opened and verified directly from their archival LaTeX e-print or published PDF sources:

1. **Tatischeff, V., Raymond, J. C., Duprat, J., Gabici, S., & Recchia, S. (2021)**, *The Origin of Galactic Cosmic Rays as Revealed by their Composition*, MNRAS 508, 1321. arXiv:[2106.15581](https://arxiv.org/abs/2106.15581) · DOI:[10.1093/mnras/stab2533](https://doi.org/10.1093/mnras/stab2533)
2. **Cristofari, P., Phan, V. H. M., Recchia, S., & Gabici, S. (2026)**, *The Potential Contribution of Radiative Supernova Remnants to the Local Cosmic Ray Spectrum*, A&A 715, A53. arXiv:[2610.08474](https://arxiv.org/abs/2610.08474) · DOI:[10.1051/0004-6361/202662838](https://doi.org/10.1051/0004-6361/202662838)
3. **Peron, G., Recchia, S., Menchiari, S., Marcowith, A., Bykov, A., Pohl, M., & Amato, E. (2026)**, *Cosmic rays: constraints from future MeV detectors*, Space Sci. Rev. (2026). arXiv:[2603.15266](https://arxiv.org/abs/2603.15266)
4. **Cummings, A. C., Stone, E. C., Heikkila, B. C., Lal, N., Webber, W. R., Jóhannesson, G., Moskalenko, I. V., Orlando, E., & Porter, T. A. (2016)**, *Galactic Cosmic Rays in the Local Interstellar Medium: Voyager 1 Observations and Model Results*, ApJ 831, 18. DOI:[10.3847/0004-637X/831/1/18](https://doi.org/10.3847/0004-637X/831/1/18)
5. **Cristofari, P. (2025)**, *Particle acceleration at radiative supernova remnant shocks*, A&A 704, A213. arXiv:[2510.18763](https://arxiv.org/abs/2510.18763) · DOI:[10.1051/0004-6361/202555053](https://doi.org/10.1051/0004-6361/202555053)
6. **Petruk, O., Bandiera, R., Kuzyo, T., Brose, R., & Ingallinera, A. (2026)**, *On the acceleration of cosmic rays at the post-adiabatic shocks of supernova remnants*, A&A 709, A175. arXiv:[2510.21988](https://arxiv.org/abs/2510.21988) · DOI:[10.1051/0004-6361/202557311](https://doi.org/10.1051/0004-6361/202557311)
7. **Zirakashvili, V. N., & Ptuskin, V. S. (2022)**, *Role of the radiative stage for cosmic ray acceleration in SNRs*, MNRAS 510, 2790. arXiv:[2112.09419](https://arxiv.org/abs/2112.09419) · DOI:[10.1093/mnras/stab3691](https://doi.org/10.1093/mnras/stab3691)
8. **Recchia, S., Galli, D., Nava, L., Padovani, M., Gabici, S., Marcowith, A., Ptuskin, V., & Morlino, G. (2022)**, *Grammage of cosmic rays in the proximity of supernova remnants embedded in a partially ionized medium*, A&A 660, A57. arXiv:[2106.04948](https://arxiv.org/abs/2106.04948) · DOI:[10.1051/0004-6361/202142558](https://doi.org/10.1051/0004-6361/202142558)
9. **Pinto, C., & Galli, D. (2008)**, *Three-fluid plasmas in star formation II. Momentum transfer rate coefficients*, A&A 484, 17. arXiv:[0804.2856](https://arxiv.org/abs/0804.2856) · DOI:[10.1051/0004-6361:20078819](https://doi.org/10.1051/0004-6361:20078819)
10. **Jacobs, H., Mertsch, P., & Phan, V. H. M. (2022)**, *Self-confinement of low-energy cosmic rays around supernova remnants*, JCAP 05 (2022) 024. arXiv:[2112.09708](https://arxiv.org/abs/2112.09708) · DOI:[10.1088/1475-7516/2022/05/024](https://doi.org/10.1088/1475-7516/2022/05/024)
11. **Mannheim, K., & Schlickeiser, R. (1994)**, *Interactions of Cosmic Ray Nuclei*, A&A 286, 983. arXiv:[astro-ph/9402042](https://arxiv.org/abs/astro-ph/9402042)
12. **Sarkar, K. C., Gnat, O., & Sternberg, A. (2021)**, *Non-equilibrium ionisation and radiative transport in an evolving supernova remnant*, MNRAS 504, 583. arXiv:[2010.00477](https://arxiv.org/abs/2010.00477) · DOI:[10.1093/mnras/stab582](https://doi.org/10.1093/mnras/stab582)
13. **Cristofari, P., Blasi, P., & Caprioli, D. (2021)**, *Cosmic ray protons and electrons from supernova remnants*, A&A 650, A62. arXiv:[2103.02375](https://arxiv.org/abs/2103.02375) · DOI:[10.1051/0004-6361/202140448](https://doi.org/10.1051/0004-6361/202140448)
14. **Drury, L. O'C., Duffy, P., & Kirk, J. G. (1996)**, *Limits on diffusive shock acceleration in dense and incompletely ionised media*, A&A 309, 1002. arXiv:[astro-ph/9510066](https://arxiv.org/abs/astro-ph/9510066)
15. **Brahimi, L., Marcowith, A., & Ptuskin, V. S. (2020)**, *Non-linear diffusion of cosmic rays escaping from supernova remnants: Cold partially neutral atomic and molecular phases*, A&A 633, A72. arXiv:[1909.04530](https://arxiv.org/abs/1909.04530) · DOI:[10.1051/0004-6361/201936166](https://doi.org/10.1051/0004-6361/201936166)
16. **Xu, S., Yan, H., & Lazarian, A. (2016)**, *Damping of MHD turbulence in partially ionized plasma: implications for cosmic ray propagation*, ApJ 826, 166. arXiv:[1506.05585](https://arxiv.org/abs/1506.05585) · DOI:[10.3847/0004-637X/826/2/166](https://doi.org/10.3847/0004-637X/826/2/166)

## Comparison with known results

### 1. Earlier Physics Commons Submissions
Querying the GitHub API (`OpenRSI-Foundation/physics-commons`) for `"[PC-5796]"` returns only issue `#12942`, which is the prior version of this submission; there are no independent submissions for PC-5796 / PC-005796. This revision directly resolves all three review points raised on issue `#12942` (see `CHANGES.md`).

### 2. Best Published Literature Results and Exact New Contributions
- **Tatischeff et al. (2021, arXiv:2106.15581) `[posed]` & Cummings et al. (2016, ApJ 831, 18):** Combined Voyager 1 LISM spectra (down to $3\,\mathrm{MeV/n}$ for $\mathrm{H,He}$ and $7\text{–}11\,\mathrm{MeV/n}$ for $\mathrm{O,Fe}$) and AMS-02 data via a 1D halo advection–diffusion model to infer species-dependent broken power-law source spectra ($\mathrm{H}: E_{\rm break}=10\pm 2\,\mathrm{GeV/n}, \gamma_{\rm l.e.}=4.10\pm 0.03$; $\mathrm{He}: 200^{+160}_{-120}\,\mathrm{MeV/n}, 3.98^{+0.08}_{-0.20}$; $\mathrm{O}: 160^{+40}_{-30}\,\mathrm{MeV/n}, 3.32^{+0.18}_{-0.24}$), left the $\mathrm{H/He/O}$ slope differences explicitly unexplained, and assumed a **common phenomenological sharp cutoff** $E_{\min}\in[0.1,3]\,\mathrm{MeV/n}$ for all species to infer $\mathrm{H}=(2.21\text{–}6.58)\times 10^6$ and $\mathrm{He}=(1.97\text{–}4.86)\times 10^5$ (normalized to $\mathrm{Fe}\equiv 1000$). **What is new here:** We derive and compute from coupled transport microphysics the actual energy- and species-dependent release spectra, showing that (i) radiative warm/dense-ISM SNRs yield converged turnovers ($E_{\rm eff,Tat}(0.1)=6.5\text{–}30.5\,\mathrm{MeV/n}$ for $\mathrm{H}$, $32.7\text{–}125\,\mathrm{MeV/n}$ for $\mathrm{O}$, $63.8\text{–}194\,\mathrm{MeV/n}$ for $\mathrm{Fe}$) well above $0.1\text{–}3\,\mathrm{MeV/n}$ and far flatter than Tatischeff Table 2; (ii) only non-radiative hot superbubble SNRs reach the sub-$3\,\mathrm{MeV/n}$ range (with genuine turnovers in dense superbubbles $n_{\rm SB}=0.05\,\mathrm{cm^{-3}}$, $E_{\rm eff,Tat}(0.1)=1.63, 4.04, 7.26\,\mathrm{MeV/n}$ for $\mathrm{H,O,Fe}$, and unattenuated $\mathrm{H,He}$ with partial Chandrasekhar $\mathrm{C\text{–}Fe}$ dips at $E_{f50}=0.72\text{–}1.76\,\mathrm{MeV/n}$ in tenuous $n_{\rm SB}=0.01\,\mathrm{cm^{-3}}$ HIM); (iii) replacing the true species-split gradual turnover with a common sharp cutoff introduces a systematic $B(\mathrm{H/Fe};0.1)=1.84\text{–}2.81\times$ bias across all intrinsic-turnover benchmarks (and $R_{\rm diff}(\mathrm{H/Fe}) = 2.26\text{–}12.18\times$ across $0.1\text{–}3\,\mathrm{MeV/n}$ in `B6_HIM`); and (iv) while in-source Coulomb losses produce the qualitative $\mathrm{H}\approx\mathrm{He}>\mathrm{O}>\mathrm{Fe}$ slope ordering, neither individual superbubble remnants nor the $a_{\rm SB}=0.72\text{–}0.80$ HIM+WIM mixture quantitatively matches Tatischeff Table 2 simultaneously across $\mathrm{H,He,O}$, demonstrating that subsequent Galactic propagation and/or discrete-source stochasticity remain essential.
- **Cristofari et al. (2026, arXiv:2610.08474) `[progress]` & Cristofari (2025, arXiv:2510.18763):** Modeled radiative-phase DSA + reacceleration for $1\,\mathrm{GeV}\text{–}10\,\mathrm{TeV}$ protons (and $10\times$ He-enriched Type II CSM) with adiabatic-only losses, linear upstream neutral damping for $p_{\max}$, and instantaneous release at $T_{\rm end}=200\text{–}300\,\mathrm{kyr}$ (constraining $\xi\lesssim 1\%$). **What is new here:** We extend radiative SNR transport three orders of magnitude downward into the $0.005\text{–}100\,\mathrm{MeV/n}$ LECR regime, include coupled Coulomb/ionization/fragmentation losses and velocity/plasma-state-dependent $Q_{\rm eff}(\beta,Z,x_i,T)$ for seven species ($\mathrm{H\text{–}Fe}$), replace instantaneous $T_{\rm end}$ release with self-consistent time-dependent two-fluid Alfvén wave damping and spatial escape through the cooling/recombining shell, and prove Theorems 1–3.
- **Peron et al. (2026, arXiv:2603.15266) `[restated as open]`:** Explicitly restated that time- and energy-dependent CR escape from SNRs and the origin of species-dependent low-energy slopes remain unsolved, while highlighting the role of discrete-source stochasticity below $\sim 100\,\mathrm{MeV}$ where $R_{\rm diff-loss} < 100\,\mathrm{pc}$. **What is new here:** Quantitative time-resolved escape fluxes $\dot{N}_{\rm esc}(E,t)$ across ST $\to$ PDS $\to$ MCS and mechanistic derivation of species-dependent turnover widths ($\Delta_{\rm turn}=0.40\text{–}1.32\,\mathrm{dex}$) and differential low-energy species splitting, alongside a quantitative demonstration that in-source SNR shaping alone does not account for the full Voyager 1 / Tatischeff Table 2 slope pattern.
- **Zirakashvili & Ptuskin (2022, arXiv:2112.09419), Petruk et al. (2026, arXiv:2510.21988), Recchia et al. (2022, arXiv:2106.04948), and Jacobs et al. (2022, arXiv:2112.09708):** Respectively treated GeV–TeV radiative hardening in SNRs (protons/electrons), 1D MHD post-adiabatic radiative shell structure without sub-GeV losses, $\ge 1\,\mathrm{GeV}$ proton escape with instantaneous release, and $\ge 5\,\mathrm{MeV}$ proton self-confinement outside an SNR with an imposed hard $p_{\min}=0.1\,\mathrm{GeV}/c$ cutoff. **What is new here:** Unifying magnetically-limited NEI shell recombination, exact cubic two-fluid Alfvén dispersion/damping (including the $x_i^* = 1/3$ transparency minimum), and multi-species $\mathrm{H\text{–}Fe}$ sub-MeV-to-GeV Fokker–Planck transport inside and across the cooling SNR shell without imposing an arbitrary $p_{\min}$ cutoff, thereby deriving the shell-recombination column bound and characteristic stopping scale $E_{\rm rec}$ (Theorem 2), quantifying how cooling fill-in and spatial bypass populate the released spectrum below $E_{\rm rec}$, and resolving the cutoff-vs.-turnover question.
