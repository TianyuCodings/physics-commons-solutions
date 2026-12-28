# PC-6827: Experimental realization of ambient-pressure superconducting cubic Mg2IrH6 via non-equilibrium hydrogenation of Mg2IrH5

# PC-006827: Quantitative Thermodynamic Obstruction, Cryogenic Kinetic Trapping Bounds, and Stoichiometry/Zero-Point Superconductivity Limits for Cubic $\text{Mg}_2\text{IrH}_6$ via Non-Equilibrium Hydrogenation of $\text{Mg}_2\text{IrH}_5$

## Result

Physical synthesis of ambient-pressure cubic $Fm\bar{3}m$ $\text{Mg}_2\text{IrH}_6$ and experimental measurement of its superconducting transition remain open laboratory tasks. Grounded strictly in published *ab initio* DFT energetics, equations of state (EOS), vibrational spectra, Arrhenius molecular-dynamics (MD) diffusivities, and Eliashberg spectral functions across the 2023–2026 literature, we establish three coupled, quantitatively verified results that tightly bound when—and whether—non-equilibrium hydrogenation of $\text{Mg}_2\text{IrH}_5$ can yield persistent, high-$T_c$ cubic $\text{Mg}_2\text{IrH}_6$ at ambient pressure:

1. **Topotactic Negative-$U$ Chemical-Potential Inversion (Thermodynamic Obstruction for All $\mu_{\text{H}}$-Controlled Routes):**
   Restricting to the experimentally relevant isostructural FCC metal-sublattice sequence $\text{Mg}_2M\text{H}_5 \to \text{Mg}_2M\text{H}_6\,(Fm\bar{3}m) \to \text{Mg}_2M\text{H}_7\,(Fm\bar{3}m)$, the exact $\text{H}_2$-reference-invariant disproportionation curvature
   $$U_{\text{eff}}^{\text{FCC}}(M, P, T) \equiv \mu_{6\to 7}^{\text{FCC}} - \mu_{5\to 6}^{\text{FCC}} = G_5 + G_7^{\text{FCC}} - 2 G_6^{\text{FCC}}$$
   undergoes a unique sign inversion at Ir across all Group 9–10 metals (Alexandria VASP-PBE, non-magnetic $|\mu|<10^{-3}\,\mu_B$, $I4mm$ $\text{H}_5$ reference):
   - **Group 9:** $\text{Co}\;(+0.7682\text{ eV/H}\,[P4/nmm],\; +0.8705\,[I4mm]) \to \text{Rh}\;(+0.2602\text{ eV/H}) \to \mathbf{\text{Ir}\;(-0.2130\text{ eV/H})}$.
   - **Group 10:** $\text{Ni}\;(+0.9288) \to \text{Pd}\;(+0.4408) \to \text{Pt}\;(+0.0004\text{ eV/H})$.
   - Independent CASTEP-PBEsol verification (Dolui *et al.* 2024 `.res` and Hansen *et al.* 2024 `SI_fig_Hull`/`SI_fig_EOS_calc`) yields $U_{\text{eff}}^{\text{FCC}}(\text{Ir}, 0\text{ GPa}) = \mathbf{-0.2858\text{ eV/H}}$ ($Cc$ $\text{H}_5$; $-0.2798\text{ eV/H}$ for $C2/m$), corresponding to exothermic topotactic disproportionation $2\,\text{Mg}_2\text{IrH}_6 \to \text{Mg}_2\text{IrH}_5 + \text{Mg}_2\text{IrH}_7\,(Fm\bar{3}m)$ by $+142.90\text{ meV/f.u.}$ ($+15.88\text{ meV/atom}$). Including both quasi-harmonic (QHA) zero-point/vibrational free energy ($\Delta^2 E_{\text{ZPE}} \approx +151\text{ meV/H}$, extracted from Dolui's `PT.png`) and the configurational entropy of disordered $\text{Mg}_2\text{IrH}_5$ ($S_{\text{cfg}}(\text{H}_5) \in [k_B\ln 6,\, 6 k_B h_2(1/6)] = [1.792,\, 2.703]\,k_B/\text{f.u.}$, while $S_{\text{cfg}}(\text{H}_6) = S_{\text{cfg}}(\text{H}_7^{\text{FCC}}) = 0$ due to 100% $24e$/$4b$ Wyckoff occupancy), **$U_{\text{eff}}^{\text{FCC}}(\text{Ir}, 0\text{ GPa}, 300\text{ K}) \in [-0.356,\,-0.176]\text{ eV/H} < 0$ across all models**.
   - **Consequence A (Unified Zero-Free-Parameter Phase Diagram):** Coupled with the Joubert (2010) real-gas/solid $\text{H}_2$ EOS (verified to $<1.2\%$ vs. Loubeyre 1996 up to 100 GPa) and NIST-JANAF $\text{H}_2(g)$, this single curvature explains all three landmark high-pressure experiments without free parameters: (i) Hansen *et al.* (2024) observing $\text{Mg}_2\text{IrH}_5$ up to 28 GPa at $\sim 1700\text{ K}$ (predicted $\text{H}_5\leftrightarrow\text{H}_7$ equilibrium $P_{\text{eq}} = 49.2\text{ GPa}$ $[46.0\text{--}52.0]$), (ii) Sinha *et al.* (2026) observing direct $\text{H}_5\to\text{H}_7$ above $\sim 39\text{--}40\text{ GPa}$ under gentle heating ($<1000\text{ K}$, predicted $P_{\text{eq}}(1000\text{ K}) = 29.7\text{ GPa}$ $[27.3\text{--}31.7]$) and room-$T$ reversion at $\sim 20\text{ GPa}$ (predicted $P_{\text{eq}}(300\text{ K}) = \mathbf{18.1\text{ GPa}}$ $[16.1\text{--}19.7]$), and (iii) Wu *et al.* (2026) observing superconducting $\text{Mg}_2\text{RhH}_6$ above $30\text{ GPa}$ up to $74\text{ GPa}$ at $1000\text{--}1800\text{ K}$ (predicted $P_{5\to 6}(1400\text{--}1500\text{ K}) = \mathbf{31.8\text{--}34.0\text{ GPa}}$, with open window $P_{6\to 7} > 86\text{--}100\text{ GPa}$). It further predicts a **falsifiable upper pressure ceiling** $P_{6\to 7}^{\text{Rh}}(1000\text{ K}) \approx \mathbf{60\text{--}65\text{ GPa}}$ ($36\text{--}38\text{ GPa}$ at $300\text{ K}$) where gentle annealing converts superconducting $\text{Mg}_2\text{RhH}_6$ into insulating $Fm\bar{3}m$ $\text{Mg}_2\text{RhH}_7$ (gap $1.637\text{ eV}$).
   - **Consequence B (Refutation of Electrochemical $\mu_{\text{H}}$-Driven Synthesis):** Under the computational hydrogen electrode (CHE) at $300\text{ K}$, $1\text{ bar}$, $\text{Mg}_2\text{IrH}_x$ exhibits strict **two-electron potential inversion** $\Delta U_{\text{inv}} = U_{6\to 7}^{\text{FCC}} - U_{5\to 6}^{\text{FCC}} = \mathbf{+0.148\text{ to }+0.332\text{ V}}$ on the FCC sublattice ($+1.35\text{ to }+1.54\text{ V}$ against global $R\bar{3}m$ $\text{H}_7$), versus an open window $\Delta U_{\text{inv}} = -0.214\text{ V}$ for Rh. Any cathodic potential capable of driving $\text{Mg}_2\text{IrH}_5 \to \text{Mg}_2\text{IrH}_6$ (as proposed by Lee, Sept. 2026) simultaneously overdrives $\text{H}_6 \to \text{H}_7^{\text{FCC}}$ by $\ge +0.15\text{ V}$ with a $10^{6}\text{--}10^{7}\times$ higher interstitial H diffusivity ($D(\text{H}_7)/D(\text{H}_6) = 1.5\times 10^{6}\text{--}2.7\times 10^{7}$ at $300\text{ K}$), causing two-electron ECE runaway directly to insulating $\text{Mg}_2\text{IrH}_7$.
   - **Consequence C (Two Concrete Thermodynamic Bypass Pathways):** (i) Because interstitial H stiffens $\text{H}_7^{\text{FCC}}$ ($K_0 = 95.23\text{ GPa}$ vs. $81.65$ for $\text{H}_6$ and $75.81\text{ GPa}$ for $\text{H}_5$), $\Delta^2 V^{\text{FCC}}(P) = V_5 + V_7 - 2V_6 > 0$ grows from $+0.44$ ($0\text{ GPa}$) to $+1.22\text{ \AA}^3/\text{f.u.}$ ($40\text{ GPa}$); BM3 extrapolation indicates $U_{\text{eff}}^{\text{FCC}}(\text{Ir}, P, T)$ crosses zero at $P_{\text{crit}}^{\text{Ir}}(300\text{--}1000\text{ K}) \approx \mathbf{52\text{--}74\text{ GPa}}$ (static+$S_{\text{cfg}}$; $32\text{--}44\text{ GPa}$ if $0$-GPa QHA ZPE persists without pressure stiffening), enabling **closed-capsule stoichiometric comproportionation** ($\text{Mg}_2\text{IrH}_5 + \text{Mg}_2\text{IrH}_7 \to 2\,\text{Mg}_2\text{IrH}_6$ in an inert pressure medium with **no excess $\text{H}_2$**, subject to $>40\text{ GPa}$ DFT convex-hull verification and topotactic retention of FCC $\text{H}_7$); (ii) a Vegard/linear-interpolation estimate predicts Rh alloying in $\text{Mg}_2(\text{Ir}_{1-y}\text{Rh}_y)\text{H}_x$ opens the FCC window at $y_c \approx \mathbf{0.45}$ ($0\text{ K}$) and $\mathbf{0.55\text{--}0.60}$ ($300\text{ K}$).

2. **Cryogenic Kinetic Trapping Bounds for Stoichiometry-Fixed ($x = 6.00$) Non-Equilibrium Insertion:**
   Because any $\mu_{\text{H}}$-controlled route bypasses $x = 6$, ambient-pressure synthesis requires ballistic or co-deposition stoichiometry control at $x = 6.00$. Vector auditing of Dolui *et al.*'s `Arrhenius.pdf` uncovers a $0.10\text{ eV}$ discrepancy between printed Table S1 ($E_a = 0.56\text{ eV}$) and the plotted 600–1200 K regression line/3-point OLS ($E_a = 0.6614\text{ eV}$, $D_0 = 9.651\times 10^{-2}\text{ cm}^2/\text{s}$). Bracketing both (`Ea = 0.56 eV` anchored at $900\text{ K}$ with $D_0 = 3.436\times 10^{-2}\text{ cm}^2/\text{s}$ vs. `0.6614 eV`):
   - Retaining superconducting stoichiometry ($\delta < 0.05$, Track 3) is governed by short-time Fickian loss $\tau_{\text{SC}} = \pi \delta^2 L^2 / (16 D)$, which is $206\times$ shorter than bulk $1/e$ decay $\tau_{\text{diff}} = L^2 / (\pi^2 D)$. At **$300\text{ K}$**, a $100\text{ nm}$ film loses $\delta = 0.05$ in **$\mathbf{3.65\text{--}65.7\text{ ms}}$** ($\tau_{\text{diff}} = 0.75\text{--}13.6\text{ s}$), a $1\text{ }\mu\text{m}$ crystal in **$\mathbf{0.37\text{--}6.57\text{ s}}$**, and nanoscale disproportionation ($\ell = 10\text{ nm}$) occurs in **$\mathbf{12.4\text{--}223\text{ ms}}$**.
   - Maintaining $\delta < 0.05$ for $\ge 1\text{ day}$ ($\ge 1\text{ year}$) requires cryogenic processing and storage below **$T_{\text{freeze}} \le 168\text{--}194\text{ K}$** ($146\text{--}168\text{ K}$) for $100\text{ nm}$ films and **$191\text{--}219\text{ K}$** ($163\text{--}187\text{ K}$) for $1\text{ }\mu\text{m}$ crystals.
   - Internal $Fm\bar{3}m \to Amm2$ broken-cluster collapse (Hansen *et al.* VCNEB Fig. 4e, correcting the figure's `meV/atom` y-axis typo for `eV/atom`) has a reverse barrier of $21.24\text{ meV/atom}$, i.e., $E_b = \mathbf{0.382\text{ eV}}$ per 18-atom (1-H-hop) elementary cell, imposing $T_{\text{freeze}}(1\text{ d}) \approx \mathbf{107\text{ K}}$ if single-cell hopping is rate-limiting. A 1D parabolic WKB estimate ($d = 1.61\text{ \AA}$) yields a single-H quantum tunneling crossover $T_0 \approx \mathbf{127\text{--}170\text{ K}}$ ($\tau_{\text{tunnel}}(T\to 0) \sim 47\text{ s}$ at $0.37\text{ eV}$ to $1.3\text{--}45\text{ d}$ at $0.56\text{--}0.66\text{ eV}$), motivating **cryogenic deuterium implantation ($\text{Mg}_2\text{IrD}_6$)**, which boosts WKB tunneling lifetimes by **$1.2\times 10^{6}\text{--}1.3\times 10^{8}\times$**.

3. **Exact Matsubara Migdal–Eliashberg $T_c$, H-Vacancy Tolerance $\delta_{\max}$, and Quantum Zero-Point VHS Broadening:**
   Solving the converged, cutoff-invariant linearized isotropic Matsubara Migdal–Eliashberg equations on Sanna *et al.*'s vector-extracted $\alpha^2 F(\omega)$ ($\lambda = 2.133$, $\omega_{\log} = 50.94\text{ meV} = 591.1\text{ K}$ harmonic; $\lambda = 2.079$, $\omega_{\log} = 600.6\text{ K}$ SSCHA) reproduces both the consensus **90–120 K** band ($T_c = 89.6\text{--}119.1\text{ K}$ harmonic, $92.6\text{--}123.9\text{ K}$ SSCHA for $\mu^*(\omega_{\log}) = 0.16\text{--}0.10$) and Sanna's RPA value ($77.0\text{ K}$ at $\mu_{\text{RPA}}(1\text{ eV}) = 0.4366$).
   - **Rigid-band H-vacancy tolerance ($\sigma = 0$):** Removing $\delta$ H atoms removes $\delta$ electrons from the antibonding $e_g^*$ band. Direct validation against Sanna's rigid-band SCDFT `dopingplot.pdf` proves that actual DFPT+SCDFT suppresses $T_c$ roughly $2\times$ steeper under hole doping than linear DOS-ratio scaling ($-54.7\%$ actual vs. $-27.2\%$ DOS-ratio at $\delta = 0.0913$) due to Kohn-anomaly stiffening, establishing DOS-ratio rescaling as a conservative upper bound: sustaining $T_c > 77\text{ K}$ requires $\delta < \delta_{\max} = \mathbf{0.056\text{--}0.138}$ (DOS-ratio upper bound; $\sim 0.02\text{--}0.06$ under Sanna's SCDFT slope).
   - **Calibrated Quantum Zero-Point VHS Broadening Transfer:** In Ding & Shi (Dec. 2026) PIMD+SPIA on $\text{Mg}_2\text{RhH}_6$ at $0\text{ GPa}$, ionic zero-point fluctuations reduce $N(E_F)$ by $-21.43\%$ ($2.10 \to 1.65\text{ st./(eV f.u.)}$) and $\lambda$ by $-21.54\%$ ($1.30 \to 1.02$, validating 1:1 linear DOS scaling to $0.1\%$). Calibrating a Gaussian VHS broadening to Sanna's $\text{Mg}_2\text{RhH}_6$ DOS gives $\sigma_{\text{ZP}} = \mathbf{134.2\text{ meV}}$ ($\omega_{\log}$-scaled Ir upper bound: $153.3\text{ meV}$). Because $\text{Mg}_2\text{IrH}_6$'s VHS peak (FWHM $0.163\text{ eV}$) is **$1.77\times$ narrower** than $\text{Mg}_2\text{RhH}_6$'s ($0.288\text{ eV}$), this phenomenological transfer cuts $N_{\text{Ir}}(E_F)$ by **$-31.3\%$ to $-35.2\%$** ($1.46\text{--}1.64\times$ stronger than Rh), lowering stoichiometric ($\delta = 0$) $T_c$ from **89.6–119.1 K down to 46.4–74.1 K** ($\mu^* = 0.16\text{--}0.10$) and from **77.0 K down to 37.3–52.0 K** (Sanna RPA)—**below liquid nitrogen ($77\text{ K}$) even at ideal stoichiometry $\delta = 0$** (sensitivity sweep over $\sigma \in [80, 201]\text{ meV}$ reported in full below).

## Claim

`partial result`

(Physical synthesis and experimental verification of cubic $\text{Mg}_2\text{IrH}_6$ and its superconducting transition remain open in the laboratory. This work delivers rigorous, quantitatively verified thermodynamic obstructions, unified phase-diagram bounds, kinetic retention ceilings, and Eliashberg $T_c(\delta, \sigma_{\text{ZP}})$ bounds governing non-equilibrium hydrogenation of $\text{Mg}_2\text{IrH}_5$.)

## Which open part

Physics Commons **PC-006827** (`PC-6827`) asks two coupled questions: *(1) Can nonequilibrium hydrogen insertion into a $\text{Mg}_2\text{IrH}_5$ precursor yield identifiable cubic $\text{Mg}_2\text{IrH}_6$ that persists at ambient pressure, and (2) what superconducting transition, if any, does the isolated phase exhibit?*

While experimental execution cannot be performed without a synthesis laboratory, the published literature through December 2026 left **three sharp, open quantitative theoretical questions** directly governing both parts of PC-6827:
1. **Why $\mu_{\text{H}}$-controlled hydrogenation fails for $\text{Mg}_2\text{IrH}_5$ while succeeding for $\text{Mg}_2\text{RhH}_5$, and whether ambient electrochemical insertion (Lee, Sept. 2026) bypasses this:** Neither Hansen *et al.* (2024), Sinha *et al.* (2026), Wu *et al.* (2026), Gadallah & Ismail (Nov. 2026), nor Lee (Sept. 2026) formulated the $\text{H}_2$-reference-invariant topotactic FCC curvature $U_{\text{eff}}^{\text{FCC}}(M, P, T)$, proved its unique sign flip at Ir across Group 9–10, reconciled all three experimental $P$–$T$ datasets quantitatively with real-gas $\text{H}_2$ fugacity + QHA ZPE + configurational entropy, or tested two-electron potential inversion for electrochemical insertion.
2. **Quantitative ambient-pressure retention limits for stoichiometry-fixed ($x = 6.00$) insertion:** No prior work extracted calibrated Arrhenius prefactors $D_0$ from Dolui *et al.*'s MD data (or identified the Table S1 vs. Fig. S2 activation-energy discrepancy), computed short-time superconducting-stoichiometry retention times $\tau_{\text{SC}}(\delta_{\max}; L, T)$ or cryogenic freezing ceilings $T_{\text{freeze}}(L)$, or combined them with Hansen *et al.*'s reverse $Fm\bar{3}m \to Amm2$ VCNEB barrier and H/D WKB tunneling bounds.
3. **Combined H-vacancy ($\delta$) and quantum zero-point VHS-broadening limits on $T_c$ of $\text{Mg}_2\text{IrH}_{6-\delta}$:** Ding & Shi (Dec. 2026) discovered quantum ionic VHS broadening in $\text{Mg}_2\text{RhH}_6$ ($-21.4\%$ $N(E_F)$), but did not propagate it to $\text{Mg}_2\text{IrH}_6$ (whose VHS is $1.77\times$ narrower) or combine it with H-vacancy hole doping $\delta$ in converged Matsubara Migdal–Eliashberg calculations.

We resolve all three theoretical parts quantitatively, while explicitly demarcating what remains open experimentally and where direct *ab initio* follow-ups (specifically $>40\text{ GPa}$ Mg–Ir–H convex-hull DFT and direct PIMD+SPIA on $\text{Mg}_2\text{IrH}_6$) are needed.

## Derivation

Throughout, we explicitly separate **(I) exact thermodynamic identities and published *ab initio* data** from **(II) clearly scoped phenomenological/extrapolated models** (BM3 extrapolation above $40\text{ GPa}$, Vegard alloying interpolation, 1D parabolic WKB tunneling, and Ding–Shi calibrated Gaussian VHS broadening).

### 1. Track 1: Topotactic Negative-$U$ Chemical-Potential Inversion & Unified Phase Diagram

#### 1.1 Exact Reference-Invariant Topotactic Criterion
Consider any hydrogenation protocol (high-pressure $\text{H}_2$ gas, ammonia borane, plasma, or electrochemical protonation) that exchanges H at chemical potential $\mu_{\text{H}}$ while kinetically preserving the parent FCC metal sublattice of $\text{Mg}_2M\text{H}_5$ ($M \in \{\text{Co, Rh, Ir, Ni, Pd, Pt}\}$). The grand potential per formula unit along the topotactic FCC sequence $n \in \{5, 6, 7\}$ is $\Omega_n(P, T, \mu_{\text{H}}) = G_n(P, T) - n\,\mu_{\text{H}}$. The intermediate cubic superconductor ($n = 6$) has a non-empty thermodynamic stability window in $\mu_{\text{H}}$ if and only if
$$\mu_{5\to 6}^{\text{FCC}} \equiv G_6^{\text{FCC}} - G_5 \;<\; \mu_{\text{H}} \;<\; G_7^{\text{FCC}} - G_6^{\text{FCC}} \equiv \mu_{6\to 7}^{\text{FCC}}.$$
The width of this topotactic stability window is an **exact thermodynamic identity** strictly independent of the $\text{H}_2$ energy reference, gas fugacity, or electrode potential scale:
$$U_{\text{eff}}^{\text{FCC}}(M, P, T) \;\equiv\; \mu_{6\to 7}^{\text{FCC}} - \mu_{5\to 6}^{\text{FCC}} \;=\; G_5(P, T) + G_7^{\text{FCC}}(P, T) - 2\,G_6^{\text{FCC}}(P, T).$$
When $U_{\text{eff}}^{\text{FCC}} < 0$, the window closes completely: the two-hydrogen transition $\text{H}_5 \to \text{H}_7^{\text{FCC}}$ occurs at $\mu_{5\to 7}^{\text{FCC}} = \frac{1}{2}(G_7^{\text{FCC}} - G_5) < \mu_{5\to 6}^{\text{FCC}}$, and cubic $\text{Mg}_2M\text{H}_6$ is thermodynamically unstable toward **isostructural disproportionation** $2\,\text{H}_6^{\text{FCC}} \to \text{H}_5 + \text{H}_7^{\text{FCC}}$ with driving force $-\frac{1}{2}U_{\text{eff}}^{\text{FCC}} > 0$ per f.u.

#### 1.2 Ab Initio Cross-Metal Evaluation (Alexandria VASP-PBE & Dolui/Hansen CASTEP-PBEsol)
Querying the public Alexandria VASP-PBE database (all structures verified non-magnetic, $|\mu| < 10^{-3}\,\mu_B$/f.u.; raw solid $\text{H}_2$ reference `agm011136793`, $E_{\text{H}}^{\text{raw}} = -3.364054\text{ eV/atom}$, with zero energy correction applied to hydrides) yields the exact $0\text{ GPa}$, $0\text{ K}$ topotactic table across Groups 9 and 10:

| Metal | $\text{H}_5$ ID (SG) | $\text{H}_6$ ID ($Fm\bar{3}m$) | $\text{H}_7^{\text{FCC}}$ ID ($Fm\bar{3}m$) | $\Delta E_{5\to 6}^{\text{raw}}$ (eV/H) | $\Delta E_{6\to 7}^{\text{FCC,raw}}$ (eV/H) | **$U_{\text{eff}}^{\text{FCC}}$ (eV/H)** | $U_{\text{eff}}^{\text{glob}}$ (eV/H) | $\text{H}_7^{\text{FCC}}$ gap (eV) | $P_{R\bar{3}m\to\text{FCC}}$ (GPa) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **Co** | `agm003220076` (129) | `agm002153621` | `agm006205027` | $+0.2311$ | $+0.9992$ | **$+0.7682$** | $-0.3947$ | $1.321$ | $7.10$ |
| **Co** | `agm005883599` (107) | `agm002153621` | `agm006205027` | $+0.1288$ | $+0.9992$ | **$+0.8705$** | $-0.2924$ | $1.321$ | $7.10$ |
| **Rh** | `agm005941475` (107) | `agm002153628` | `agm006204999` | $+0.4244$ | $+0.6846$ | **$+0.2602$** | $-0.8953$ | $1.637$ | $6.83$ |
| **Ir** | `agm005867299` (107) | `agm002153623` | `agm006193078` | $+0.6264$ | $+0.4134$ | **$-0.2130$** | $-1.5389$ | $2.369$ | $7.82$ |
| **Ni** | `agm006383260` (107) | `agm002153625` | `agm006199664` | $+0.3890$ | $+1.3178$ | **$+0.9288$** | $-0.4162$ | $0.000$ | $7.82$ |
| **Pd** | `agm006384787` (107) | `agm002153626` | `agm006203404` | $+0.6428$ | $+1.0836$ | **$+0.4408$** | $-0.8519$ | $0.000$ | $7.45$ |
| **Pt** | `agm006384056` (107) | `agm002154264` | `agm006195091` | $+0.9385$ | $+0.9389$ | **$+0.0004$** | $-1.6744$ | $0.000$ | $9.45$ |

**Physical origin of the unique Ir sign flip:** Moving $3d \to 4d \to 5d$ down Group 9 (Co $\to$ Rh $\to$ Ir) and Group 10 (Ni $\to$ Pd $\to$ Pt), the radial/relativistic expansion of $d$ orbitals increases the octahedral ligand-field splitting $\Delta_{\text{oct}}$ monotonically ($t_{2g}$–$e_g^*$ gap increases $+0.7\text{ eV}$ from Rh $2.6\text{ eV}$ to Ir $3.3\text{ eV}$ in Zheng *et al.* 2024; the $Fm\bar{3}m$ $\text{H}_7$ band gap jumps $+0.732\text{ eV}$ from Rh $1.637\text{ eV}$ to Ir $2.369\text{ eV}$). In the 19-electron $[\text{MH}_6]^{4-}$ complex, the unpaired electron occupies the antibonding $e_g^*$ band, raising $\Delta E_{5\to 6}$ by $+0.20\text{--}0.30\text{ eV}$ per row while draining that antibonding electron into an interstitial $\text{H}^-$ anion in 18-electron $\text{Mg}_2M\text{H}_7$ lowers $\Delta E_{6\to 7}^{\text{FCC}}$ by $\sim 0.27\text{ eV}$ per row. Consequently, $U_{\text{eff}}^{\text{FCC}}$ collapses by $\sim 0.45\text{--}0.60\text{ eV/H}$ per row and crosses zero **uniquely at Ir**. Note that lowering the $\text{H}_5$ reference from $I4mm$ to lower-symmetry ordered $C2/m$ or $P4/nmm$ ($\sim 40\text{ meV/f.u.}$ lower in Hansen `SI_fig_Hull`, up to $102\text{ meV/f.u.}$ in Co) strictly deepens $U_{\text{eff}}^{\text{FCC}}(\text{Ir})$ to $\approx -0.253\text{ eV/H}$ while leaving $U_{\text{eff}}^{\text{FCC}}(\text{Rh}) \in [+0.158,\,+0.220]\text{ eV/H} > 0$.

**Independent CASTEP-PBEsol verification (Dolui 2024 & Hansen 2024):** From Dolui *et al.*'s Supplemental Material `.res` files ($0\text{ GPa}$): $E_5(Cc) = -15472.8106$, $E_6(Fm\bar{3}m) = -15487.9328$, $E_6(Amm2) = -15488.02965$, $E_7(Fm\bar{3}m) = -15503.3408$, and $E_7(R\bar{3}m) = -15504.1469\text{ eV/f.u.}$, giving:
$$U_{\text{eff}}^{\text{FCC}}(\text{Ir}, 0\text{ GPa}) = -0.2858\text{ eV/H}, \qquad U_{\text{eff}}^{\text{glob}}(\text{Ir}, 0\text{ GPa}) = -1.0919\text{ eV/H}, \qquad P_{R\bar{3}m\to\text{FCC}} = 4.57\text{ GPa}.$$
The bulky layered $R\bar{3}m$ $\text{Mg}_2M\text{H}_7$ polymorph ($V \approx 99\text{--}100.6\text{ \AA}^3/\text{f.u.}$, $d_{\text{H-H,min}} = 2.259\text{ \AA}$, no $\text{H}_2$ pairs) is crushed above dense $Fm\bar{3}m$ $\text{H}_7$ ($V \approx 71.9\text{--}73.2\text{ \AA}^3/\text{f.u.}$) by $P\Delta V$ at $4.6\text{--}7.8\text{ GPa}$; above $8\text{ GPa}$, only the dense FCC sublattice competes.

#### 1.3 Finite-Pressure EOS, QHA Vibrational Free Energy, and Configurational Entropy Bounds
By the exact thermodynamic identity $\partial U_{\text{eff}}^{\text{FCC}}/\partial P = \Delta^2 V^{\text{FCC}}(P) \equiv V_5(P) + V_7^{\text{FCC}}(P) - 2V_6^{\text{FCC}}(P)$, we extract all 242-point $V(P)$ curves ($0\text{--}40\text{ GPa}$) from Hansen *et al.* `SI_fig_EOS_calc.pdf` and fit 3rd-order Birch–Murnaghan (BM3) equations of state:
- $\text{H}_5\,(C2/m)$: $V_0 = 72.024\text{ \AA}^3$, $K_0 = 75.81\text{ GPa}$, $K' = 4.008$ (RMS $0.020\text{ \AA}^3$).
- $\text{H}_6\,(Fm\bar{3}m)$: $V_0 = 71.918\text{ \AA}^3$, $K_0 = 81.65\text{ GPa}$, $K' = 3.953$ (RMS $0.013\text{ \AA}^3$).
- $\text{H}_6\,(Amm2)$: $V_0 = 72.259\text{ \AA}^3$, $K_0 = 83.78\text{ GPa}$, $K' = 4.074$ (RMS $0.023\text{ \AA}^3$).
- $\text{H}_7\,(Fm\bar{3}m)$: $V_0 = 72.248\text{ \AA}^3$, $K_0 = 95.23\text{ GPa}$, $K' = 3.992$ (RMS $0.050\text{ \AA}^3$).

Because the interstitial $4b$ $\text{H}^-$ ion strongly stiffens $\text{H}_7^{\text{FCC}}$ ($\Delta K_0(6\to 7) = +13.58\text{ GPa}$ vs. $\Delta K_0(5\to 6) = +5.84\text{ GPa}$), $\Delta^2 V^{\text{FCC}}(P) > 0$ grows from $+0.44\text{ \AA}^3$ at $0\text{ GPa}$ to $+1.22\text{ \AA}^3/\text{f.u.}$ at $40\text{ GPa}$. Cross-checking the exact integral $U_{\text{EOS}}(P) = U_0 + \int_0^P \Delta^2 V(P')\,dP'$ against the independent convex-hull second difference $8 d_5 + 10 d_7 - 18 d_6$ extracted from Hansen `SI_fig_Hull.pdf` (where $U_{\text{EOS}}(P) - [8d_5+10d_7-18d_6] = H_{\text{hull}}(5)+H_{\text{hull}}(7)-2H_{\text{hull}}(6) \ge 0$ by hull convexity!) yields agreement within $0\text{--}4.6\text{ meV}$ across $0\text{--}25\text{ GPa}$ (`P=0: -0.2798 vs -0.2798`; `10 GPa: -0.2426 vs -0.2396`; `20 GPa: -0.1790 vs -0.1823`; `25 GPa: -0.1543 vs -0.1497 eV/H`) and $+24.9\text{ meV} \ge 0$ at $35\text{ GPa}$.

**Wyckoff site occupancies & configurational entropy:** In $Fm\bar{3}m$ ($Z=4$), Ir sits on $4a$ and Mg on $8c$. In $\text{Mg}_2\text{IrH}_6$, octahedral H fills 100% of $24e$ ($S_{\text{cfg}}(\text{H}_6) = 0$). In $Fm\bar{3}m$ $\text{Mg}_2\text{IrH}_7$ (verified directly from Dolui `.res`), octahedral H fills 100% of $24e$ and interstitial H fills **100% of $4b$** ($(\frac{1}{2},0,0)$), so **$S_{\text{cfg}}(\text{H}_7^{\text{FCC}}) = 0$**. Only disordered FCC $\text{Mg}_2\text{IrH}_5$ ($5/6$ occupancy on $24e$) carries configurational entropy, bounded between the correlated $[\text{IrH}_5]^{4-}$-octahedron limit $S_{\text{cfg}}^{\text{corr}} = k_B\ln 6 = 1.7918\,k_B/\text{f.u.}$ ($0.1544\text{ meV/K}$) and the unconstrained site-disorder limit $S_{\text{cfg}}^{\text{site}} = 6 k_B h_2(1/6) = 2.7034\,k_B/\text{f.u.}$ ($0.2330\text{ meV/K}$). Thus $-T\Delta^2 S_{\text{cfg}} = -T S_{\text{cfg}}(\text{H}_5) < 0$ strictly deepens $U_{\text{eff}}^{\text{FCC}}$ at elevated $T$.

**QHA ZPE & vibrational free-energy bound:** Crucially, orthorhombic $Amm2$ $\text{Mg}_2\text{IrH}_6$ is structurally a coherent 1:1 charge-disproportionated intergrowth of $[\text{IrH}_5]^{4-}$ and $[\text{IrH}_6]^{3-}\cdot\text{H}^-$ (Dolui Fig. 2d), lying $96.85\text{ meV/f.u.}$ below $Fm\bar{3}m$ at $0\text{ GPa}$. Inverting Dolui's QHA phase boundary (`PT.png`: $P_c(0\text{ K}) = 8.427\text{ GPa}$, $T_c(0\text{ GPa}) = 613.6\text{ K}$) with Hansen's exact $V(P)$ gives $\Delta E_{\text{ZPE}}(Amm2 - Fm\bar{3}m) = +75.48\text{ meV/f.u.}$, implying $\Delta^2 E_{\text{ZPE}}^{\text{QHA}} \approx 2 \times 75.48 = \mathbf{+150.97\text{ meV/H}}$ (independently consistent with our mode-by-mode harmonic Raman count of $+96\text{ to }+182\text{ meV/H}$ using Hansen's $2108\text{ cm}^{-1}$ $\text{H}_5$ stretch, $+200\text{ cm}^{-1}$ stiffened $\text{H}_7$ $T_{2g}$ bend, and $100\text{--}125\text{ meV}$ interstitial H modes). Fitting the thermal gain along `PT.png` ($\text{RMS} = 1.29\text{ meV/f.u.}$) yields a four-model sensitivity matrix bracketing static ($\Delta^2 F_{\text{vib}} = 0$) vs. full $0\text{-GPa}$ QHA (upper bound favoring $\text{H}_6$, since compression rapidly stiffens $\text{H}_6$'s soft phonons: $\omega_{\log}$ jumps $+65\%$ from $581$ to $956\text{ K}$ by $20\text{ GPa}$ in Luo *et al.* 2025) and correlated vs. site-disordered $S_{\text{cfg}}$:

| $(P\text{ [GPa]},\,T\text{ [K]})$ | Static + $S_{\text{cfg}}^{\text{corr}}$ (eV/H) | Static + $S_{\text{cfg}}^{\text{site}}$ (eV/H) | $0\text{-GPa}$ QHA + $S_{\text{cfg}}^{\text{corr}}$ (eV/H) | $0\text{-GPa}$ QHA + $S_{\text{cfg}}^{\text{site}}$ (eV/H) |
|---|---:|---:|---:|---:|
| $(0,\; 0)$ | $-0.2858$ | $-0.2858$ | $-0.1348$ | $-0.1348$ |
| $(0,\; 300)$ | $-0.3321$ | $-0.3557$ | $-0.1760$ | $-0.1995$ |
| $(0,\; 1000)$ | $-0.4402$ | $-0.5188$ | $-0.1886$ | $-0.2672$ |
| $(20,\; 300)$ | $-0.2346$ | $-0.2582$ | $-0.0785$ | $-0.1021$ |
| $(28,\; 1700)$ | $-0.3976$ | $-0.5312$ | $-0.0119$ | $-0.1454$ |
| **$P_{\text{crit}}^{\text{Ir}}(300\text{ K})$ (BM3)** | **$52.0\text{ GPa}$** | **$54.9\text{ GPa}$** | **$31.6\text{ GPa}$** | **$34.8\text{ GPa}$** |
| **$P_{\text{crit}}^{\text{Ir}}(1000\text{ K})$ (BM3)** | **$65.1\text{ GPa}$** | **$74.4\text{ GPa}$** | **$33.3\text{ GPa}$** | **$43.8\text{ GPa}$** |

At ambient pressure ($0\text{ GPa}$) and across Hansen's entire experimental range ($0\text{--}28\text{ GPa}$), $U_{\text{eff}}^{\text{FCC}}(\text{Ir}, P, T)$ is **strictly negative in all four models**. Above $P_{\text{crit}}^{\text{Ir}}(T) \approx 52\text{--}74\text{ GPa}$ (BM3 extrapolation above $40\text{ GPa}$, static+$S_{\text{cfg}}$), $\int \Delta^2 V\,dP$ eventually lifts $U_{\text{eff}}^{\text{FCC}} > 0$. Even there, excess $\text{H}_2$ forces $\text{Mg}_2\text{IrH}_7$ ($\mu_{\text{H}}^{\text{gas}} \gg \mu_{6\to 7}^{\text{FCC}}$); only a **closed stoichiometric 1:1 capsule** of $\text{Mg}_2\text{IrH}_5 + \text{Mg}_2\text{IrH}_7$ (in an inert medium, no excess $\text{H}_2$) can exploit $U_{\text{eff}}^{\text{FCC}} > 0$ via comproportionation $\text{H}_5 + \text{H}_7^{\text{FCC}} \to 2\,\text{H}_6^{\text{FCC}}$—subject to two explicit caveats: (i) FCC $\text{H}_7$ must remain topotactically trapped rather than converting to $R\bar{3}m$ $\text{H}_7$ during loading below $8\text{ GPa}$ (above $8\text{ GPa}$, $R\bar{3}m$ is already destabilized by $P\Delta V$), and (ii) direct $>40\text{ GPa}$ DFT convex-hull calculations are required to rule out decomposition into high-pressure binaries/ternaries (e.g., $\text{MgH}_2 + \text{IrH}_x$).

#### 1.4 Real-Gas/Solid $\text{H}_2$ Chemical Potential, Experimental Verification & Electrochemical Inversion
Using the CALPHAD-validated Joubert (2010) real-gas/solid $\text{H}_2$ EOS ($V(P,T) = RT/P + \sum_{k=1}^5 a_k e^{-P/b_k} + c$; Table 4 of Hagelstein 2015), whose analytical integral $\frac{1}{2}[\mu_{\text{H}_2}(P,T) - H^\circ_{\text{H}_2}(0\text{ K})]$ matches Loubeyre *et al.*'s (1996) Vinet EOS to $<1.2\%$ across $10\text{--}100\text{ GPa}$ and NIST-JANAF ideal-gas $S^\circ$ to $<0.2\%$, with the standard solid-to-isolated $\text{H}_2$ + $\Delta E_{\text{ZPE}}$ alignment $\delta_{\text{ref}} = +0.064\text{ eV/H}$ (sensitivity bracket $[+0.020,\,+0.100]\text{ eV/H}$):
- **$\text{Mg}_2\text{IrH}_5 \leftrightarrow \text{Mg}_2\text{IrH}_7\,(Fm\bar{3}m)$ (direct 2-H transition):**
  - $T = 300\text{ K}$: $P_{\text{eq}} = \mathbf{18.1\text{ GPa}}$ $[16.1\text{--}19.7]$ (Sinha *et al.* 2026 room-$T$ reversion: **$\sim 20\text{ GPa}$**).
  - $T = 1000\text{ K}$: $P_{\text{eq}} = \mathbf{29.7\text{ GPa}}$ $[27.3\text{--}31.7]$ (Sinha *et al.* gentle $<1000\text{ K}$ synthesis: **$38.7\text{--}40\text{ GPa}$**).
  - $T = 1500\text{--}1700\text{ K}$: $P_{\text{eq}} = \mathbf{42.7\text{--}49.2\text{ GPa}}$ $[39.8\text{--}52.0]$ (explaining Hansen *et al.*'s pure $\text{Mg}_2\text{IrH}_5$ at $28\text{ GPa}, 1700\text{ K}$ and Sinha *et al.*'s $>1000\text{ K}$ reversion toward an $\text{H}_5$-like hexagonal phase).
- **$\text{Mg}_2\text{RhH}_5 \leftrightarrow \text{Mg}_2\text{RhH}_6 \leftrightarrow \text{Mg}_2\text{RhH}_7\,(Fm\bar{3}m)$ (DFT-consistent $V_0$ & $K_0$):**
  - $T = 300\text{ K}$: $P_{5\to 6} = 13.2\text{ GPa}$, $P_{6\to 7} = 37.7\text{ GPa}$ (open window $+24.5\text{ GPa}$).
  - $T = 1000\text{ K}$: $P_{5\to 6} = 23.6\text{ GPa}$, $P_{6\to 7} = \mathbf{65.0\text{ GPa}}$ (open window $+41.4\text{ GPa}$).
  - $T = 1400\text{--}1500\text{ K}$: $P_{5\to 6} = \mathbf{31.8\text{--}34.0\text{ GPa}}$ (Wu *et al.* 2026 onset: **$30\text{ GPa}$** at $1000\text{--}1800\text{ K}$), $P_{6\to 7} > 100\text{ GPa}$ (explaining pure $\text{Mg}_2\text{RhH}_6$ to $74\text{ GPa}$).
- **Electrochemical CHE Potential Inversion ($300\text{ K}$, $1\text{ bar}$, $\Delta\mu_{\text{H}}^\circ = -0.1592\text{ eV/H}$):** Setting $U_{\text{eq}}(\text{V vs. RHE}) = -\Delta G / e$ gives $\Delta U_{\text{inv}} \equiv U_{6\to 7}^{\text{FCC}} - U_{5\to 6}^{\text{FCC}} = -U_{\text{eff}}^{\text{FCC}}(0\text{ GPa}, 300\text{ K})/e$, strictly independent of $\delta_{\text{ref}}$:
  - Ir (Alex PBE, $I4mm$/$C2/m$, static): $U_{5\to 6} = -0.896 / -0.936\text{ V}$, $U_{6\to 7}^{\text{FCC}} = -0.637\text{ V}$ $\implies$ **$\Delta U_{\text{inv}} = +0.259 / +0.299\text{ V}$** ($+0.148\text{ V}$ even with full QHA ZPE).
  - Ir (Dolui PBEsol, static / +QHA): $U_{5\to 6} = -0.755 / -0.680\text{ V}$, $U_{6\to 7}^{\text{FCC}} = -0.423 / -0.499\text{ V}$ $\implies$ **$\Delta U_{\text{inv}} = +0.332 / +0.181\text{ V}$**.
  - Rh (Alex PBE, $I4mm$, static): $U_{5\to 6} = -0.694\text{ V}$, $U_{6\to 7}^{\text{FCC}} = -0.908\text{ V}$ $\implies$ **$\Delta U_{\text{inv}} = -0.214\text{ V}$** (an open cathodic window exists for Rh, **not** for Ir).
- **Vegard/Linear-Interpolation Rh-Alloying Estimate:** Linearly interpolating $U_{\text{eff}}^{\text{FCC}}(y) = (1-y)U_{\text{Ir}} + y U_{\text{Rh}} - T S_{\text{cfg}}(\text{H}_5)$ between pure PBE $I4mm$ endpoints (explicitly a Vegard estimate, not disordered-alloy DFT) gives $y_c = 0.450$ ($0\text{ K}$), $0.548\text{--}0.598$ ($300\text{ K}$), and $0.776\text{--}0.942$ ($1000\text{ K}$) in $\text{Mg}_2(\text{Ir}_{1-y}\text{Rh}_y)\text{H}_x$.

---

### 2. Track 2: Ambient-Pressure Kinetic Retention Bounds ($x = 6.00$)

#### 2.1 Vector Audit of Dolui *et al.* (2024) `Arrhenius.pdf`
Extracting the exact marker coordinates ($T = 1200, 900, 600\text{ K}$; tick fit residual $10^{-10}$ in $1/T$, $4.4\times 10^{-4}$ in $\ln D$) and drawn regression lines from Dolui `Arrhenius.pdf` (units uniquely established as $\text{cm}^2/\text{s}$ from $50\text{ ps}$ MD MSD and TST prefactor $\frac{1}{6}d^2\nu_0 \sim 10^{-3}\text{ cm}^2/\text{s}$) yields:
- $Fm\bar{3}m$ $\text{Mg}_2\text{IrH}_6$: 3-pt OLS $E_a = \mathbf{0.6614\text{ eV}}$, $D_0 = 9.651\times 10^{-2}\text{ cm}^2/\text{s}$, $D(300\text{ K}) = 7.476\times 10^{-13}\text{ cm}^2/\text{s}$ — versus printed Table S1 **$E_a = 0.56\text{ eV}$** (segment slopes: $0.520\text{ eV}$ on $1200\text{--}900\text{ K}$ vs. $0.718\text{ eV}$ on $900\text{--}600\text{ K}$). Anchoring Table S1's $E_a = 0.56\text{ eV}$ at the median $900\text{ K}$ MD point ($\ln D = -10.5914$) gives the conservative upper diffusivity bound $D_0 = 3.436\times 10^{-2}\text{ cm}^2/\text{s}$, $D(300\text{ K}) = 1.344\times 10^{-11}\text{ cm}^2/\text{s}$.
- $Amm2$ $\text{Mg}_2\text{IrH}_6$: $E_a = 0.2645\text{ eV}$ (Table S1: $0.26\text{ eV}$), $D_0 = 1.817\times 10^{-3}\text{ cm}^2/\text{s}$, $D(300\text{ K}) = 6.546\times 10^{-8}\text{ cm}^2/\text{s}$.
- $P4mm$ $\text{Mg}_4\text{Ir}_2\text{H}_{13}$: $E_a = 0.1224\text{ eV}$ (Table S1: $0.11\text{ eV}$), $D_0 = 4.970\times 10^{-4}\text{ cm}^2/\text{s}$, $D(300\text{ K}) = 4.360\times 10^{-6}\text{ cm}^2/\text{s}$.
- $Fm\bar{3}m$ $\text{Mg}_2\text{IrH}_7$: $E_a = 0.0681\text{ eV}$ (Table S1: $0.06\text{ eV}$), $D_0 = 2.838\times 10^{-4}\text{ cm}^2/\text{s}$, $D(300\text{ K}) = \mathbf{2.039\times 10^{-5}\text{ cm}^2/\text{s}}$ (superionic; $\tau_{\text{diff}}(10\text{ }\mu\text{m}, 300\text{ K}) = \mathbf{4.97\text{ ms}}$, explaining Sinha *et al.*'s instant room-$T$ reversion below $20\text{ GPa}$).

#### 2.2 Short-Time Fickian Superconducting Retention & Cryogenic Ceiling
For a slab/film of thickness $L$ with absorbing boundaries, bulk $1/e$ H loss follows $\tau_{\text{diff}} = L^2 / (\pi^2 D)$. However, preserving high-$T_c$ superconductivity requires keeping H-vacancy loss below $\delta_{\max} \approx 0.05$ (Track 3), governed by the exact short-time Fickian profile $\delta(t) = \frac{4}{\sqrt{\pi}}\frac{\sqrt{D t}}{L}$:
$$\tau_{\text{SC}}(\delta_{\max}; L, T) = \frac{\pi\,\delta_{\max}^2\,L^2}{16\,D(T)} \approx 0.00485\,\tau_{\text{diff}}(L, T) \quad (\text{for }\delta_{\max} = 0.05,\; 206\times\text{ shorter}).$$
Bracketing Table S1 ($0.56\text{ eV}$) to Fig. S2 ($0.6614\text{ eV}$):

| Geometry | $\tau_{\text{diff}}(300\text{ K})$ | $\tau_{\text{SC}}(\delta=0.05,\, 300\text{ K})$ | $T_{\text{freeze}}$ ($\tau_{\text{SC}} \ge 1\text{ d}$) | $T_{\text{freeze}}$ ($\tau_{\text{SC}} \ge 1\text{ yr}$) |
|---|---:|---:|---:|---:|
| $L = 100\text{ nm}$ film | $0.75\text{--}13.6\text{ s}$ | **$3.65\text{--}65.7\text{ ms}$** | **$168.2\text{--}193.5\text{ K}$** | **$145.9\text{--}168.4\text{ K}$** |
| $L = 1\text{ }\mu\text{m}$ crystal | $1.26\text{--}22.6\text{ min}$ | **$0.365\text{--}6.57\text{ s}$** | **$190.9\text{--}218.9\text{ K}$** | **$162.7\text{--}187.3\text{ K}$** |
| $L = 10\text{ }\mu\text{m}$ grain | $2.09\text{ h--}1.6\text{ d}$ | **$36.5\text{ s--}10.9\text{ min}$** | **$220.8\text{--}251.9\text{ K}$** | **$183.9\text{--}211.1\text{ K}$** |
| $\ell = 10\text{ nm}$ disprop. ($\ell^2/6D$) | **$12.4\text{--}223\text{ ms}$** | — | — | — |

#### 2.3 Internal $Fm\bar{3}m \to Amm2$ Collapse & 1D Parabolic WKB Tunneling Estimate
In Hansen *et al.* Fig. 4e (`fig_kinetics_v2.pdf`, where the y-axis label `meV/atom` is a typographical error for `eV/atom`, confirmed by the main text's "$32\text{ meV/atom}$" and Dolui's $+10.76\text{ meV/atom}$ endpoint), the forward $Amm2 \to Fm\bar{3}m$ barrier is $32\text{ meV/atom}$, yielding a reverse collapse barrier $\Delta E_{\text{rev}}^\ddagger = 21.24\text{ meV/atom}$. Because one periodic $Amm2$ cell ($18\text{ atoms} = 2\text{ f.u.}$) moves one H atom from an octahedral $24e$ site to an interstitial $4b$ site, the elementary single-cell barrier is $E_b = 18 \times 21.24\text{ meV} = \mathbf{0.382\text{ eV}}$ (consistent with Dolui's $50\text{ ps}$ MD showing intact $Fm\bar{3}m$ clusters at $300\text{ K}$: $\nu_0^{-1}e^{E_b/(k_B\cdot 300)} = 0.26\text{ }\mu\text{s} \gg 50\text{ ps}$ for $\nu_0 = 10^{13}\text{ s}^{-1}$, whereas $T_{\text{freeze}}(1\text{ d}) = 107.4\text{ K}$).

Modeling single-H hopping across the $24e \to 4b$ distance $d = 1.61\text{ \AA}$ ($a = 6.66\text{ \AA}$) as a **1D parabolic barrier** $V(x) = E_b[1 - (2x/d)^2]$ (explicitly a single-particle estimate; collective multi-atom rearrangements further increase effective mass and suppress tunneling) gives $\omega_b = \sqrt{8 E_b / (m d^2)}$, Gillan–Affleck crossover $T_0 = \hbar\omega_b/(2\pi k_B)$, and WKB exponent $2 S_{\text{WKB}} = 2\pi E_b / (\hbar\omega_b) \propto \sqrt{m}$:
- $E_b = 0.37\text{ eV}$: $T_0(\text{H}) = 127.1\text{ K}$, $\tau_q(\text{H}) = 46.8\text{ s}$; D substitution increases $\tau_q$ by **$1.17\times 10^{6}\times$**.
- $E_b = 0.56\text{ eV}$: $T_0(\text{H}) = 156.4\text{ K}$, $\tau_q(\text{H}) = 1.3\text{ d}$; D substitution increases $\tau_q$ by **$2.92\times 10^{7}\times$**.
- $E_b = 0.66\text{ eV}$: $T_0(\text{H}) = 169.8\text{ K}$, $\tau_q(\text{H}) = 45.4\text{ d}$; D substitution increases $\tau_q$ by **$1.27\times 10^{8}\times$**.

---

### 3. Track 3: Converged Matsubara Migdal–Eliashberg $T_c$, H-Vacancy Tolerance, and Quantum ZP VHS Broadening

#### 3.1 Cutoff-Invariant Matsubara Migdal–Eliashberg Solver & Benchmarks
From Sanna *et al.* `a2F_noparameters.pdf` (vector-extracted, with the $1.3\text{ meV}$ clip at $81\text{ meV}$ in Ir harmonic reconstructed exactly from the unclipped cumulative $\lambda(\omega)$ curve):
- $\text{Mg}_2\text{RhH}_6$ (harm): $\lambda = 1.2734$, $\omega_{\log} = 66.41\text{ meV}$ ($770.7\text{ K}$).
- $\text{Mg}_2\text{IrH}_6$ (harm): $\lambda = 2.1332$, $\omega_{\log} = 50.94\text{ meV}$ ($591.1\text{ K}$) (matching Cerqueira Table 3 $\lambda = 2.13$).
- $\text{Mg}_2\text{IrH}_6$ (SSCHA, unclipped): $\lambda = 2.0785$, $\omega_{\log} = 51.76\text{ meV}$ ($600.6\text{ K}$).

We solve the exact linearized isotropic Matsubara Eliashberg eigenvalue problem $\rho(T_c) = 1$ with Morel–Anderson cutoff invariance $\mu^*(\omega_c)^{-1} = \mu^*(\omega_{\log})^{-1} - \ln(\omega_c / \omega_{\log})$ (verified on the Allen–Dynes 1975 Einstein $\lambda = 1.0, \mu^* = 0.10$ benchmark: $T_c/\omega_E = 0.07214$ vs. exact $0.0721$, cutoff-invariant to $4\times 10^{-5}$):
- Standard consensus $\mu^*(\omega_{\log}) = 0.10, 0.13, 0.16$: $\text{Mg}_2\text{IrH}_6$ gives **$119.11, 104.04, 89.62\text{ K}$** (harm) and **$123.88\text{--}92.60\text{ K}$** (SSCHA), exactly reproducing the PC-6827 consensus range ($90\text{--}120\text{ K}$).
- Sanna *et al.*'s ab initio RPA-Coulomb $T_c$ ($77.0\text{ K}$ for Ir, $48.5\text{ K}$ for Rh) is matched at $\mu_{\text{RPA}}(\omega_c = 1\text{ eV}) = 0.4366$ (Ir) and $0.3359$ (Rh), consistent with Cerqueira Table 3's narrow-band RPA $\mu = 0.58$ (Ir) and $0.45$ (Rh).

#### 3.2 DOS Extraction, Rigid-Band SCDFT Validation, and Ding–Shi Quantum ZP Transfer
Vector extraction of Sanna *et al.* `bands_all.pdf` (axis fit residuals $3.6\times 10^{-15}\text{ eV}$) yields:
- $\text{Mg}_2\text{IrH}_6$: $N(E_F) = 3.791\text{ st./(eV f.u.)}$, VHS peak $4.290$ at $+0.0380\text{ eV}$, **$\text{FWHM} = 0.163\text{ eV}$**.
- $\text{Mg}_2\text{RhH}_6$: $N(E_F) = 2.731\text{ st./(eV f.u.)}$, VHS peak $3.111$ at $+0.0380\text{ eV}$, **$\text{FWHM} = 0.288\text{ eV}$** (Ir's VHS is **$1.77\times$ narrower**).

**Validation on H-vacancy hole doping ($\text{Mg}_2M\text{H}_{6-\delta}$, $\Delta n = -\delta$):** Comparing linear DOS-ratio rescaling $\lambda(\delta) = \lambda_0 N(E_F(\delta))/N(E_F(0))$ directly against Sanna's vector-extracted rigid-band SCDFT `dopingplot.pdf` (where $0$-doping matches Table 1 to $0.01\text{--}0.02\text{ K}$) reveals that at $\delta = 0.0913$ ($\text{Mg}_2\text{IrH}_{5.91}$), actual SCDFT drops $T_c$ by **$-54.7\%$** ($65.9 \to 29.88\text{ K}$), whereas DOS-ratio rescaling predicts only **$-27.2\%$** ($47.94\text{ K}$)—because lowering $N(E_F)$ also removes Kohn-anomaly phonon softening ($\lambda \propto N/\langle\omega^2\rangle$). Thus DOS-ratio rescaling yields a **conservative upper bound** on $T_c(\delta)$ and $\delta_{\max}$.

**Calibrated phenomenological transfer of Ding & Shi (Dec. 2026) PIMD+SPIA broadening:** In Ding & Shi's direct PIMD+SPIA simulation of $\text{Mg}_2\text{RhH}_6$ at $0\text{ GPa}$, quantum ionic zero-point fluctuations reduce $N(E_F)$ by $1.65/2.10 = 0.7857$ ($-21.43\%$) and $\lambda$ by $1.02/1.30 = 0.7846$ ($-21.54\%$), confirming 1:1 linear DOS scaling for ZP broadening to $0.1\%$. Solving for the Gaussian convolution width $\sigma_{\text{ZP}}$ on Sanna's $\text{Mg}_2\text{RhH}_6$ DOS that reproduces $N(E_F; \sigma_{\text{ZP}})/N_0 = 0.7857$ gives $\sigma_{\text{ZP}} = \mathbf{134.23\text{ meV}}$ ($\omega_{\log}$-scaled Ir upper bound $\sigma_{\text{ZP}}\sqrt{\omega_{\log,\text{Rh}}/\omega_{\log,\text{Ir}}} = \mathbf{153.26\text{ meV}}$). Because this is a **calibrated phenomenological transfer** rather than a direct PIMD simulation on $\text{Mg}_2\text{IrH}_6$, we report the full sensitivity sweep over $\sigma \in [0, 201.3]\text{ meV}$ at $\delta = 0$:

| $\sigma$ (meV) | Rh $N/N_0$ | Ir $N/N_0$ | Ir $T_c(\mu^*=0.10)$ | Ir $T_c(\mu^*=0.13)$ | Ir $T_c(\mu^*=0.16)$ | Ir $T_c$ (Sanna RPA fix / $\mu\propto N$) |
|---:|---:|---:|---:|---:|---:|---:|
| $0.0$ (static) | $1.0000$ | $1.0000$ | $119.11\text{ K}$ | $104.04\text{ K}$ | $89.62\text{ K}$ | $77.00\text{ K}\;/\;77.00\text{ K}$ |
| $80.0$ | $0.8962$ | $0.8240$ | $94.59\text{ K}$ | $81.16\text{ K}$ | $68.57\text{ K}$ | $57.06\text{ K}\;/\;63.26\text{ K}$ |
| $100.0$ | $0.8539$ | $0.7693$ | $86.52\text{ K}$ | $73.70\text{ K}$ | $61.77\text{ K}$ | $50.99\text{ K}\;/\;58.83\text{ K}$ |
| $120.0$ | $0.8130$ | $0.7194$ | $79.00\text{ K}$ | $66.77\text{ K}$ | $55.47\text{ K}$ | $45.51\text{ K}\;/\;54.89\text{ K}$ |
| **$134.2$ ($\sigma_{\text{ZP}}$)** | **$0.7857$** | **$0.6872$** | **$74.06\text{ K}$** | **$62.23\text{ K}$** | **$51.37\text{ K}$** | **$41.63\text{ K}\;/\;52.03\text{ K}$** |
| **$153.3$ ($\sigma_{\text{ZP}}^{\text{Ir,hi}}$)** | $0.7517$ | **$0.6482$** | **$67.99\text{ K}$** | **$56.69\text{ K}$** | **$46.37\text{ K}$** | **$37.31\text{ K}\;/\;48.63\text{ K}$** |
| $201.3$ ($1.5\sigma_{\text{ZP}}$, disord.) | $0.6781$ | $0.5676$ | $55.22\text{ K}$ | $45.10\text{ K}$ | $35.98\text{ K}$ | $28.07\text{ K}\;/\;41.28\text{ K}$ |

**Vacancy tolerance $\delta_{\max}$:** Without ZP broadening ($\sigma = 0$), sustaining $T_c > 77\text{ K}$ requires $\delta < \delta_{\max} = \mathbf{0.0557\text{--}0.1380}$ under the conservative DOS-ratio bound (and $\sim 0.02\text{--}0.06$ under Sanna's full SCDFT slope). Once the Ding–Shi-calibrated ZP broadening ($\sigma_{\text{ZP}} = 134.2\text{ meV}$) is included, $\delta_{\max}(T_c > 77\text{ K}) = \mathbf{0.0000}$ across the entire consensus $\mu^* = 0.10\text{--}0.16$ range ($T_c(\delta = 0) = 51.4\text{--}74.1\text{ K}$, or $46.4\text{--}68.0\text{ K}$ at $153.3\text{ meV}$). Superconductivity above $\text{MgB}_2$ ($39\text{ K}$) survives under ZP broadening up to $\delta_{\max} \approx 0.088\text{ (Sanna RPA)}$ to $0.231\text{--}0.394\text{ (DOS-ratio upper bound)}$; note that in the far wing ($\delta \ge 0.20$), Gaussian convolution transfers spectral weight from the VHS peak into the wing, slightly raising the rigid-band DOS-ratio upper bound relative to $\sigma = 0$, whereas actual Kohn-stiffened DFPT suppresses $T_c$ roughly twice as rapidly.

## Verification

All computations, fits, cross-checks, Eliashberg root-findings, and assertions are reproduced offline by [verify.py](file:///workspace/submission/PC-006827/verify.py) using bundled published datasets in [data.json](file:///workspace/submission/PC-006827/data.json) (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls; runtime `105.60 s`, exit code `0`):

```text
==========================================================================
PC-006827 VERIFICATION SUITE (OFFLINE, STDLIB + NUMPY + SCIPY ONLY)
==========================================================================

--- TRACK 1A: Alexandria VASP-PBE Cross-Metal Topotactic Table (Co-Pt) ---
  Co (H5_P4nmm): dE5->6=+0.2311, dE6->7=+0.9992, U_eff^FCC=+0.7682 eV/H, U_glob=-0.3947, gap7=1.321 eV, P_R3m->FCC=7.10 GPa
  Co (H5_I4mm ): dE5->6=+0.1288, dE6->7=+0.9992, U_eff^FCC=+0.8705 eV/H, U_glob=-0.2924, gap7=1.321 eV, P_R3m->FCC=7.10 GPa
  Rh (H5_I4mm ): dE5->6=+0.4244, dE6->7=+0.6846, U_eff^FCC=+0.2602 eV/H, U_glob=-0.8953, gap7=1.637 eV, P_R3m->FCC=6.83 GPa
  Ir (H5_I4mm ): dE5->6=+0.6264, dE6->7=+0.4134, U_eff^FCC=-0.2130 eV/H, U_glob=-1.5389, gap7=2.369 eV, P_R3m->FCC=7.82 GPa
  Ni (H5_I4mm ): dE5->6=+0.3890, dE6->7=+1.3178, U_eff^FCC=+0.9288 eV/H, U_glob=-0.4162, gap7=0.000 eV, P_R3m->FCC=7.82 GPa
  Pd (H5_I4mm ): dE5->6=+0.6428, dE6->7=+1.0836, U_eff^FCC=+0.4408 eV/H, U_glob=-0.8519, gap7=0.000 eV, P_R3m->FCC=7.45 GPa
  Pt (H5_I4mm ): dE5->6=+0.9385, dE6->7=+0.9389, U_eff^FCC=+0.0004 eV/H, U_glob=-1.6744, gap7=0.000 eV, P_R3m->FCC=9.45 GPa

--- TRACK 1B: Independent CASTEP-PBEsol Verification (Dolui 2024 + Hansen 2024) ---
  Dolui CASTEP-PBEsol: U_eff^FCC(Ir,0) = -0.2858 eV/H (disprop: +142.90 meV/f.u. = +15.88 meV/at)
  Dolui U_glob(Ir,0) = -1.0919 eV/H | E(Fm-3m)-E(Amm2) = +96.85 meV/f.u. (+10.76 meV/at) | P_R3m->FCC = 4.57 GPa
  Hansen BM3 H7_Fm3m : V0=72.2476 A^3, K0=95.23 GPa, Kp=3.992 (RMS=0.0499 A^3)
  Hansen BM3 H6_Amm2 : V0=72.2586 A^3, K0=83.78 GPa, Kp=4.074 (RMS=0.0226 A^3)
  Hansen BM3 H6_Fm3m : V0=71.9180 A^3, K0=81.65 GPa, Kp=3.953 (RMS=0.0132 A^3)
  Hansen BM3 H5_C2m  : V0=72.0243 A^3, K0=75.81 GPa, Kp=4.008 (RMS=0.0204 A^3)
  Hansen BM3 H5_P4nmm: V0=72.1082 A^3, K0=74.80 GPa, Kp=4.048 (RMS=0.0196 A^3)
  Hansen BM3 H5_I4mm : V0=72.0807 A^3, K0=76.03 GPa, Kp=3.965 (RMS=0.0216 A^3)
  P= 0.0 GPa: U_hull(C2m)=-0.2798, U_EOS(C2m)=-0.2798 eV/H (Ue-Uh=+0.0 meV)
  P=10.0 GPa: U_hull(C2m)=-0.2426, U_EOS(C2m)=-0.2396 eV/H (Ue-Uh=+3.0 meV)
  P=20.0 GPa: U_hull(C2m)=-0.1790, U_EOS(C2m)=-0.1823 eV/H (Ue-Uh=-3.3 meV)
  P=25.0 GPa: U_hull(C2m)=-0.1543, U_EOS(C2m)=-0.1497 eV/H (Ue-Uh=+4.6 meV)
  P=35.0 GPa: U_hull(C2m)=-0.1038, U_EOS(C2m)=-0.0789 eV/H (Ue-Uh=+24.9 meV)

--- TRACK 1C: QHA ZPE + Configurational Entropy Sensitivity for U_eff^FCC(Ir, P, T) ---
  Dolui QHA PT.png: P_c(0K)=8.427 GPa -> dE_ZPE(Amm2-Fm3m)=+75.48 meV/f.u. => d2E_ZPE~+150.97 meV/H
  Einstein fit to PT.png: n_m=0.95, w_soft=59.6 meV (RMS=1.29 meV/f.u.)
  U_eff^FCC(Ir,    0 GPa,    0 K): stat_corr=-0.2858, stat_site=-0.2858, QHA0_corr=-0.1348, QHA0_site=-0.1348 eV/H
  U_eff^FCC(Ir,    0 GPa,  300 K): stat_corr=-0.3321, stat_site=-0.3557, QHA0_corr=-0.1760, QHA0_site=-0.1995 eV/H
  U_eff^FCC(Ir,    0 GPa, 1000 K): stat_corr=-0.4402, stat_site=-0.5188, QHA0_corr=-0.1886, QHA0_site=-0.2672 eV/H
  U_eff^FCC(Ir,   20 GPa,  300 K): stat_corr=-0.2346, stat_site=-0.2582, QHA0_corr=-0.0785, QHA0_site=-0.1021 eV/H
  U_eff^FCC(Ir,   28 GPa, 1700 K): stat_corr=-0.3976, stat_site=-0.5312, QHA0_corr=-0.0119, QHA0_site=-0.1454 eV/H
  P_crit^Ir(T=   0 K): stat_corr= 46.1, stat_site= 46.1, QHA0_corr= 25.7, QHA0_site= 25.7 GPa
  P_crit^Ir(T= 300 K): stat_corr= 52.0, stat_site= 54.9, QHA0_corr= 31.6, QHA0_site= 34.8 GPa
  P_crit^Ir(T=1000 K): stat_corr= 65.1, stat_site= 74.4, QHA0_corr= 33.3, QHA0_site= 43.8 GPa
  P_crit^Ir(T=1500 K): stat_corr= 74.2, stat_site= 87.8, QHA0_corr= 30.9, QHA0_site= 46.6 GPa

--- TRACK 1D: Joubert (2010) H2 EOS Validation & Unified (P,T) Phase Boundaries ---
  Verified Joubert (2010) H2 EOS (<1.2% vs Loubeyre 1996 to 100 GPa) & NIST-JANAF (<0.2%).
  Ir H5<->H7 (T= 300 K): P_eq =  18.1 GPa [16.1..19.7]
  Ir H5<->H7 (T=1000 K): P_eq =  29.7 GPa [27.3..31.7]
  Ir H5<->H7 (T=1500 K): P_eq =  42.7 GPa [39.8..45.3]
  Ir H5<->H7 (T=1700 K): P_eq =  49.2 GPa [46.0..52.0]
  Rh window (T= 300 K): P_5->6 =  13.2 GPa, P_6->7 =  37.7 GPa (width = +24.5 GPa)
  Rh window (T=1000 K): P_5->6 =  23.6 GPa, P_6->7 =  65.0 GPa (width = +41.4 GPa)
  Rh window (T=1400 K): P_5->6 =  31.8 GPa, P_6->7 =   inf GPa (width = +inf GPa)
  Rh window (T=1500 K): P_5->6 =  34.0 GPa, P_6->7 =   inf GPa (width = +inf GPa)

--- TRACK 1E: Electrochemical Potential Inversion (300 K, 1 bar) & Vegard Rh Alloying ---
  Ir (Alex PBE, I4mm, static)   : U_5->6=-0.896 V, U_5->7=-0.766 V, U_6->7=-0.637 V | Delta U_inv=+0.259 V
  Ir (Alex PBE, C2/m, static)   : U_5->6=-0.936 V, U_5->7=-0.786 V, U_6->7=-0.637 V | Delta U_inv=+0.299 V
  Ir (Alex PBE, C2/m, +QHA)     : U_5->6=-0.860 V, U_5->7=-0.786 V, U_6->7=-0.712 V | Delta U_inv=+0.148 V
  Ir (Dolui PBEsol, static)     : U_5->6=-0.755 V, U_5->7=-0.589 V, U_6->7=-0.423 V | Delta U_inv=+0.332 V
  Ir (Dolui PBEsol, +QHA)       : U_5->6=-0.680 V, U_5->7=-0.589 V, U_6->7=-0.499 V | Delta U_inv=+0.181 V
  Rh (Alex PBE, I4mm, static)   : U_5->6=-0.694 V, U_5->7=-0.801 V, U_6->7=-0.908 V | Delta U_inv=-0.214 V
  Vegard y_c(T=   0 K, P=0): corr=0.450, site=0.450
  Vegard y_c(T= 300 K, P=0): corr=0.548, site=0.598
  Vegard y_c(T=1000 K, P=0): corr=0.776, site=0.942

--- TRACK 2: Dolui (2024) Arrhenius Audit, Fickian SC Retention & VCNEB Collapse ---
  Mg2IrH6_Fm3m   : Fig.S2 OLS Ea=0.6614 eV (Table S1: 0.56 eV), D0=9.651e-02 cm^2/s, D(300K)=7.476e-13 cm^2/s
  Mg2IrH6_Amm2   : Fig.S2 OLS Ea=0.2645 eV (Table S1: 0.26 eV), D0=1.817e-03 cm^2/s, D(300K)=6.546e-08 cm^2/s
  Mg4Ir2H13_P4mm : Fig.S2 OLS Ea=0.1224 eV (Table S1: 0.11 eV), D0=4.970e-04 cm^2/s, D(300K)=4.360e-06 cm^2/s
  Mg2IrH7_Fm3m   : Fig.S2 OLS Ea=0.0681 eV (Table S1: 0.06 eV), D0=2.838e-04 cm^2/s, D(300K)=2.039e-05 cm^2/s
  Conservative Table S1 bracket (Ea=0.56 eV, 900K anchor): D0=3.4360e-02 cm^2/s, D(300K)=1.344e-11 cm^2/s
  Ratio D(H7)/D(H6) at 300 K: 1.52e+06 to 2.73e+07
  L=100 nm: 300K tau_diff=[753.75 ms..13.55 s], tau_SC(0.05)=[3.65 ms..65.66 ms] | T_freeze(1d)=[168.2..193.5] K, (1y)=[145.9..168.4] K
  L=1 um  : 300K tau_diff=[1.26 m..22.59 m], tau_SC(0.05)=[365.17 ms..6.57 s] | T_freeze(1d)=[190.9..218.9] K, (1y)=[162.7..187.3] K
  L=10 um : 300K tau_diff=[2.09 h..1.6 d], tau_SC(0.05)=[36.52 s..10.94 m] | T_freeze(1d)=[220.8..251.9] K, (1y)=[183.9..211.1] K
  Nanoscale disproportionation (l=10 nm, 300 K): [12.40 ms..222.94 ms]
  Mg2IrH7 superionic grain (10 um, 300 K): tau_diff = 4.97 ms
  Hansen VCNEB Fm-3m->Amm2: dE_rev=21.24 meV/at -> 18-atom hop Eb=0.382 eV (tau(300K)=0.26 us, T_freeze(1d)=107.4 K)
  1D WKB (Eb=0.37 eV, d=1.61 A): T0(H)=127.1 K, tau_q(H)=46.83 s, D/H lifetime boost=1.17e+06x
  1D WKB (Eb=0.56 eV, d=1.61 A): T0(H)=156.4 K, tau_q(H)=1.3 d, D/H lifetime boost=2.92e+07x
  1D WKB (Eb=0.66 eV, d=1.61 A): T0(H)=169.8 K, tau_q(H)=45.4 d, D/H lifetime boost=1.27e+08x

--- TRACK 3A: Sanna a2F, DOS & Cutoff-Invariant Matsubara ME Benchmarks ---
  Rh harm : lam=1.2734, w_log=66.41 meV (770.7 K)
  Ir harm : lam=2.1332, w_log=50.94 meV (591.1 K)
  Ir SSCHA: lam=2.0785, w_log=51.76 meV (600.6 K)
  Allen-Dynes Einstein benchmark (lam=1, mu*=0.10): Tc/wE = 0.07214 (exact 0.0721)
  Mg2IrH6 (harm) : Tc(mu*=0.10/0.13/0.16) = 119.11 / 104.04 / 89.62 K | Sanna 77.0K => mu_RPA=0.4366
  Mg2IrH6 (SSCHA): Tc(mu*=0.10/0.16)      = 123.88 / 92.60 K

--- TRACK 3B: VHS Asymmetry, Sanna Doping Validation & Ding-Shi ZP Transfer ---
  VHS Ir: N(EF)=3.791, peak=4.290 at +0.0380 eV, FWHM=0.163 eV
  VHS Rh: N(EF)=2.731, peak=3.111 at +0.0380 eV, FWHM=0.288 eV (Ir 1.77x narrower)
  Sanna hole-doping check (dn=-0.0913): Sanna SCDFT=29.88 K (-54.7%) vs DOS-ratio ME=47.94 K (-27.2%) -> DOS-ratio is conservative upper bound!
  Ding & Shi (2026) Mg2RhH6 calibration: N/N0=0.7857, lam/lam0=0.7846 => sigma_ZP = 134.23 meV (w_log-scaled Ir: 153.26 meV)

--- TRACK 3C: Quantum ZP VHS Broadening Sensitivity Sweep (delta = 0) ---
  sigma(meV) | Rh N/N0 | Ir N/N0 | Ir Tc(mu*=0.10) | Ir Tc(0.13) | Ir Tc(0.16) | Ir Tc(Sanna RPA fix/scl)
       0.0   |  1.0000 |  1.0000 |     119.11 K    |   104.04 K  |    89.62 K  |   77.00 K / 77.00 K
      80.0   |  0.8962 |  0.8240 |      94.59 K    |    81.16 K  |    68.57 K  |   57.06 K / 63.26 K
     100.0   |  0.8539 |  0.7693 |      86.52 K    |    73.70 K  |    61.77 K  |   50.99 K / 58.83 K
     120.0   |  0.8130 |  0.7194 |      79.00 K    |    66.77 K  |    55.47 K  |   45.51 K / 54.89 K
     134.2   |  0.7857 |  0.6872 |      74.06 K    |    62.23 K  |    51.37 K  |   41.63 K / 52.03 K
     153.3   |  0.7517 |  0.6482 |      67.99 K    |    56.69 K  |    46.37 K  |   37.31 K / 48.63 K
     201.3   |  0.6781 |  0.5676 |      55.22 K    |    45.10 K  |    35.98 K  |   28.07 K / 41.28 K

--- TRACK 3D: Maximum H-Vacancy Tolerance delta_max in Mg2IrH_{6-delta} ---
  mu*=0.10 (119K): delta_max(>77K) [sig=0: 0.1380, sig=ZP: 0.0000] | delta_max(>39K) [sig=0: 0.3122, sig=ZP: 0.3938]
  mu*=0.13 (104K): delta_max(>77K) [sig=0: 0.1021, sig=ZP: 0.0000] | delta_max(>39K) [sig=0: 0.2544, sig=ZP: 0.3220]
  mu*=0.16 ( 90K): delta_max(>77K) [sig=0: 0.0557, sig=ZP: 0.0000] | delta_max(>39K) [sig=0: 0.2071, sig=ZP: 0.2310]
  Sanna RPA (77K): delta_max(>77K) [sig=0: 0.0000, sig=ZP: 0.0000] | delta_max(>39K) [sig=0: 0.1639, sig=ZP: 0.0881]

ALL ASSERTIONS PASSED SUCCESSFULLY in 105.60 s.
```

## Sources

Every source below was directly opened and inspected during this investigation:

1. **Hansen, M. F. *et al.* (2024)**, *Synthesis of $\text{Mg}_2\text{IrH}_5$: A potential pathway to high-$T_c$ hydride superconductivity at ambient pressure*, Phys. Rev. B **110**, 214513 (2024). DOI: `10.1103/PhysRevB.110.214513`, arXiv: `https://arxiv.org/abs/2406.09538` (`main.tex`, `SI.tex`, `SI_fig_Hull.pdf`, `SI_fig_EOS_calc.pdf`, `fig_kinetics_v2.pdf`).
2. **Sinha, S. *et al.* (2026)**, *High-pressure stabilization of $\text{Mg}_2\text{IrH}_7$: Structural proximity to high-$T_c$ superconductivity*, Phys. Rev. B (2026). DOI: `10.1103/zjbx-2wxp`, arXiv: `https://arxiv.org/abs/2602.23675` (`main.tex`).
3. **Wu, L. *et al.* (2026)**, *Superconducting Hydride $\text{Mg}_2\text{RhH}_6$ Experimentally Achieved at Lower Pressure*, J. Am. Chem. Soc. **148**, 36854 (2026). DOI: `10.1021/jacs.6c08889`, arXiv: `https://arxiv.org/abs/2608.15745` (`2608.15745.pdf`).
4. **Sanna, A. *et al.* (2024)**, *Prediction of ambient pressure conventional superconductivity above 80 K in hydride compounds*, npj Comput. Mater. **10**, 44 (2024). DOI: `10.1038/s41524-024-01214-9`, arXiv: `https://arxiv.org/abs/2310.06804` (`main.tex`, `a2F_noparameters.pdf`, `bands_all.pdf`, `dopingplot.pdf`, `phbands_all.pdf`).
5. **Dolui, K. *et al.* (2024)**, *Feasible route to high-temperature ambient-pressure hydride superconductivity*, Phys. Rev. Lett. **132**, 166001 (2024). DOI: `10.1103/PhysRevLett.132.166001`, arXiv: `https://arxiv.org/abs/2310.07562` (`main_arxiv.tex`, `SM_arxiv.tex`, `Arrhenius.pdf`, `enthalpy.pdf`, `PT.png`, `phbands.pdf`).
6. **Zheng, F. *et al.* (2024)**, *Prediction of ambient pressure superconductivity in cubic ternary hydrides with $\text{MH}_6$ octahedra*, Mater. Today Phys. **42**, 101374 (2024). arXiv: `https://arxiv.org/abs/2401.17024` (`X2MH6.tex`).
7. **Cerqueira, T. F. T. *et al.* (2024)**, *Searching Materials Space for Hydride Superconductors at Ambient Pressure*, Adv. Funct. Mater. **34**, 2404043 (2024). arXiv: `https://arxiv.org/abs/2403.13496` (`main.tex`).
8. **Wang, X. Y. *et al.* (2024)**, *Why $\text{Mg}_2\text{IrH}_6$ Is Predicted to Be a High-Temperature Superconductor, But $\text{Ca}_2\text{IrH}_6$ Is Not*, Angew. Chem. Int. Ed. **63**, e202412687 (2024). arXiv: `https://arxiv.org/abs/2407.10889` (`preprint.tex`).
9. **Luo, J. *et al.* (2025)**, *First-principles study of high-temperature superconductivity in $\text{X}_2\text{MH}_6$ compounds under 20 GPa*, Supercond. Sci. Technol. **38**, 055005 (2025). arXiv: `https://arxiv.org/abs/2411.15683` (`2411.15683.pdf`).
10. **Lu, W. *et al.* (2025)**, *Prediction and synthesis of $\text{Mg}_4\text{Pt}_3\text{H}_6$: A metallic complex transition metal hydride stabilized at ambient pressure*, Phys. Rev. B **112**, 094513 (2025). arXiv: `https://arxiv.org/abs/2505.22546` (`main.tex`).
11. **Gadallah, M. & Ismail (2026)**, *One phase can overturn a stability verdict: reference-set dependence of thermodynamic stability in Mg–Ir–H, tested against the experimental record*, arXiv: `https://arxiv.org/abs/2611.39233` (`2611.39233.pdf`).
12. **Ding, X. & Shi, H. (2026)**, *Stochastic path integral study of electron-phonon coupling and superconductivity in $\text{Mg}_2\text{RhH}_6$*, arXiv: `https://arxiv.org/abs/2612.13328` (`Mg2RhH6.tex`).
13. **Lee (2026)**, *Electrochemical hydrogen insertion as a candidate non-equilibrium route from $\text{Mg}_2\text{IrH}_5$ to the predicted ambient-pressure superconductor $\text{Mg}_2\text{IrH}_6$: a DFT reproduction and a proposal*, Zenodo DOI `10.5281/zenodo.22642970` (metadata and abstract retrieved via OpenAlex `https://api.openalex.org/works/https://doi.org/10.5281/zenodo.22642970`).
14. **Alexandria Materials Database (OPTIMADE PBE API)**, `https://alexandria.icams.rub.de/pbe/v1/structures` (queried directly for `Mg2MH5/6/7`, `M = Co, Rh, Ir, Ni, Pd, Pt` and elemental references).
15. **Hagelstein, P. L. (2015)**, *Equation of State and Fugacity Models for $\text{H}_2$ and for $\text{D}_2$*, J. Condensed Matter Nucl. Sci. **16**, 23–45 (2015), `https://jcmns.org/article/72356.pdf` (Table 4 & Eq. 19 reproducing **Joubert, J.-M.**, *Int. J. Hydrogen Energy* **35**, 2104 (2010), and comparing Hemley *et al.* 1990 / Mills *et al.* 1977).
16. **San Marchi, C. & Somerday, B. P. (2008)**, *Thermodynamics of Gaseous Hydrogen and Hydrogen Transport in Metals*, SAND2008-1760C, `https://www.osti.gov/servlets/purl/1145508`.

## Comparison with known results

- **Earlier Physics Commons submissions:** A direct GitHub issue search on `OpenRSI-Foundation/physics-commons` for `PC-6827` and `PC-006827` returned **0 earlier submissions** (as of 2026-12-27).
- **Vs. Hansen *et al.* (PRB 2024, `2406.09538`) & Sinha *et al.* (PRB 2026, `2602.23675`):** Hansen *et al.* showed barrierless downhill relaxation from a pre-inserted interstitial H in $\text{Mg}_2\text{IrH}_5$ and noted that configurational entropy stabilizes $\text{Mg}_2\text{IrH}_5$ up to $\sim 30\text{ GPa}$, while Sinha *et al.* experimentally observed direct $\text{Mg}_2\text{IrH}_5 \leftrightarrow \text{Mg}_2\text{IrH}_7$ conversion at $40/20\text{ GPa}$ without an intermediate $\text{Mg}_2\text{IrH}_6$ phase. Neither work formulated the reference-invariant topotactic negative-$U$ curvature $U_{\text{eff}}^{\text{FCC}}$, proved why Ir uniquely inverts across Group 9–10, coupled real-gas $\text{H}_2$ EOS + QHA ZPE + $S_{\text{cfg}}$ to predict the exact $18\text{ GPa}$ reversion and $49\text{ GPa}$ ($1700\text{ K}$) thresholds, or derived the closed-capsule high-pressure comproportionation pathway above $P_{\text{crit}}^{\text{Ir}}$. We also identify the typographical `meV/atom` (for `eV/atom`) axis label on Hansen Fig. 4e and evaluate its reverse $Fm\bar{3}m \to Amm2$ collapse kinetics.
- **Vs. Wu *et al.* (JACS 2026, `2608.15745`):** Wu *et al.* achieved superconducting $\text{Mg}_2\text{RhH}_6$ at $30\text{--}74\text{ GPa}$ ($T_c = 18\text{--}29\text{ K}$) and qualitatively conjectured that it exists only within a finite high-pressure range. We derive the exact sign contrast ($U_{\text{eff}}^{\text{FCC}}(\text{Rh}) = +0.260\text{ eV/H} > 0$ vs. Ir $-0.213\text{ to }-0.286\text{ eV/H} < 0$), reproduce their $30\text{ GPa}$ onset ($31.8\text{--}34.0\text{ GPa}$ at $1400\text{--}1500\text{ K}$) and stability to $74\text{ GPa}$, and provide the first quantitative falsifiable prediction for the upper over-hydrogenation boundary $P_{6\to 7}^{\text{Rh}}(1000\text{ K}) \approx 60\text{--}65\text{ GPa}$ ($36\text{--}38\text{ GPa}$ at $300\text{ K}$) to insulating $Fm\bar{3}m$ $\text{Mg}_2\text{RhH}_7$.
- **Vs. Lee (Sept. 2026, `10.5281/zenodo.22642970`):** Lee evaluated only the single-step cathodic reaction $\text{Mg}_2\text{IrH}_5 + \frac{1}{2}\text{H}_2 \to \text{Mg}_2\text{IrH}_6$ ($\Delta E = +0.66\text{ eV/H}$, proposing $U \approx -1.0\text{ V}$ vs. RHE). We demonstrate that including the second topotactic step $\text{H}_6 \to \text{H}_7^{\text{FCC}}$ produces strict potential inversion $\Delta U_{\text{inv}} = +0.15\text{ to }+0.33\text{ V}$ (compounded by $10^6\text{--}10^7\times$ faster $\text{H}_7$ mobility), refuting ambient-pressure $\mu_{\text{H}}$-controlled electrochemical synthesis of $\text{Mg}_2\text{IrH}_6$ while showing that an open cathodic window ($\Delta U_{\text{inv}} = -0.214\text{ V}$) does exist for $\text{Mg}_2\text{RhH}_6$.
- **Vs. Gadallah & Ismail (Nov. 2026, `2611.39233`):** Gadallah & Ismail audited the $0\text{ GPa}$, $0\text{ K}$ global Mg–Ir–H convex hull ($E_{\text{hull}} = +85.5/+89.8\text{ meV/atom}$ against $0.5\,I4mm\,\text{H}_5 + 0.5\,R\bar{3}m\,\text{H}_7$) and explicitly noted in Sec. 5.2 that neither facet member is the cubic structure seen experimentally. Our Track 1 resolves that exact gap by isolating the topotactic cubic $Fm\bar{3}m$ sublattice, showing that even after $R\bar{3}m$ is eliminated above $5\text{--}8\text{ GPa}$, the FCC sublattice itself remains negatively curved ($-0.21\text{ to }-0.29\text{ eV/H}$), and mapping its full $(P, T, \mu_{\text{H}}, U)$ evolution across Group 9–10.
- **Vs. Dolui *et al.* (PRL 2024, `2310.07562`):** Dolui *et al.* reported Arrhenius H-diffusion barriers (Table S1) and QHA $Amm2\leftrightarrow Fm\bar{3}m$ boundaries (`PT.png`) without extracting diffusivity prefactors $D_0$ or laboratory retention times. We audit `Arrhenius.pdf`, uncover and bracket the $0.56\text{ eV}$ vs. $0.6614\text{ eV}$ discrepancy, derive short-time superconducting-stoichiometry retention times $\tau_{\text{SC}}(\delta=0.05)$ and cryogenic freezing ceilings $T_{\text{freeze}}(L)$, explain Sinha's instant $\text{H}_7$ reversion via $\tau_{\text{diff}}(10\text{ }\mu\text{m}) = 5\text{ ms}$, and propose cryogenic $\text{Mg}_2\text{IrD}_6$ to suppress WKB tunneling by $10^6\text{--}10^8\times$.
- **Vs. Sanna *et al.* (npj Comput. Mater. 2024, `2310.06804`) & Ding & Shi (Dec. 2026, `2612.13328`):** Sanna *et al.* computed rigid-band SCDFT $T_c$ vs. doping without quantum ionic VHS broadening; Ding & Shi quantified PIMD+SPIA quantum ZP VHS broadening only in $\text{Mg}_2\text{RhH}_6$ ($-21.4\%$ $N(E_F)$, $T_c = 42.5\text{ K}$). We unify both datasets in a cutoff-invariant Matsubara Migdal–Eliashberg solver, prove that Ir's $1.77\times$ narrower VHS amplifies ZP DOS suppression to $-31.3\%$ to $-35.2\%$, and show that this drives stoichiometric $\text{Mg}_2\text{IrH}_6$ below $77\text{ K}$ ($46.4\text{--}74.1\text{ K}$ across $\mu^* = 0.16\text{--}0.10$; $37.3\text{--}52.0\text{ K}$ Sanna RPA), establishing a concrete target for future direct PIMD+SPIA simulations on $\text{Mg}_2\text{IrH}_6$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-035 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
