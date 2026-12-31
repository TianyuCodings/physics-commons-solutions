## Result

We establish four quantitative, independently verified results on the Sandia Z-machine / solar base-of-convection-zone (BCZ) iron-opacity discrepancy, auditing specific components of the July 2026 proposed model by Zhou et al. (`arXiv:2607.21238`) within explicitly bounded theoretical scopes and deriving Pauli-corrected, multi-benchmark variational bounds on the solar-BCZ Rosseland mean:

1. **Bound-vs-Continuum Length-Gauge Completeness Mechanism & Converged Non-Relativistic Direct-Photoionization CI Audit of $\mathrm{Fe}^{16+}$ (`arXiv:2607.21238` Sec. III, Fig. 3):**
   - *Scope:* Non-relativistic direct photoionization of $\mathrm{Fe}^{16+}$ (Slater-$X\alpha$ and self-consistent Roothaan-Hall Hartree-Fock orbital bases, balanced initial $H^{(8)}$ and final-ion $H^{(7)}$ CI up to $n \le 6\text{--}8$ singles and $n \le 4$ singles + `2p2h` doubles). Relativistic Dirac-Coulomb FAC calculations with $n \le 8$ double excitations and bound-bound / autoionizing-resonance opacity (Zhou et al. Fig. 4) are **not** tested here and remain open.
   - *One-orbital bound-continuum completeness mechanism:* Expanding the relaxed $2p$ orbital $P_{2p}^{(B)}$ (9e $\mathrm{Fe}^{17+}$ core) in the bound-only discrete eigenstates $\{P_{np}^{(A)}\}_{n=2}^{8}$ of the unrelaxed 10e ground-state potential $V_A$ recovers $99.9931\%$ of the squared norm (omitted continuum remainder $\|P^{\rm cont}\|^2 = 6.87\times 10^{-5}$, or $0.0069\%$). Yet in **length gauge**, the $r$-operator weights large radii and boosts $\langle P_{np}|r|P_{\varepsilon d}\rangle \propto (\varepsilon - E_{np})^{-2}$ with uniform sign across $n = 3\text{--}8$: at $\varepsilon = 5.0\text{ Ha}$ ($\hbar\omega = 1453\text{ eV}$), the bound-only sum rises from $0.9139\times$ the unexpanded relaxed-$2p$ value ($n=2$, unrelaxed SC) past $1.000$ to **$1.0205$ ($n\le 4$), $1.0605$ ($n\le 6$), and $1.0815$ ($n\le 8$)**—an **$+8.15\%$ overshoot above the relaxed $2p$ cross section** ($+18.3\%$ above unrelaxed SC), because the $0.0069\%$-norm continuum remainder carries an opposite-sign dipole $\Delta M_L/M_L = -4.00\%$ ($-8\%$ in $\sigma$). In **velocity gauge** (dividing $\langle P_{np}|\nabla|P_{\varepsilon d}\rangle$ by the physical many-body $\hbar\omega$), each higher-$n$ term is suppressed by $(\varepsilon - E_{np})/\hbar\omega \ll 1$, reducing the continuum remainder to $+0.47\%$ and restoring monotonic convergence without overshoot ($0.9387 \to 0.9801 \to 0.9876 \to 0.9905$; exact bound$+$continuum closure $= 1.000000$ in both gauges).
   - *Four-basis convergence with balanced initial ($H^{(8)}$) + final ($H^{(7)}$) CI:* Across four orbital bases spanning under-relaxed to over-relaxed $2p$ shells—`BasisA_2p6` (10e ground), `BasisB_2p5` (9e $\mathrm{Fe}^{17+}$ core), `BasisC_2p53p` (10e per-configuration relaxed $2p^5 3p$), and `BasisD_2p43p` (9e final-ion $2p^4 3p$)—on a common continuum potential $V_B$:
     - In **length gauge**, bound-only CI **diverges** across bases as $n_{\max}$ increases: for $2s^2 2p^5 3p\;({}^1S_0)$ at $1460\text{ eV}$, the 4-basis spread grows from **$7.42\%$ ($n\le 3$) $\to 14.67\%$ ($n\le 4$) $\to 23.93\%$ ($n\le 6$)** (`3.013, 2.675, 2.717, 2.432` $\times 10^{-19}\text{ cm}^2$), and at $n\le 8$ `BasisA` reaches `3.084` (`CI/SC = 1.1496`) versus `BasisC` `2.715` (`CI/SC = 0.9883`). On a FAC-like self-potential ($V_{\rm cont}=V_A$, $n\le 6$), `BasisA` length-gauge CI reproduces both Zhou et al.'s Fig. 3 absolute scale and its anomalous ordering where $2p^5 3p$ CI (`3.684`) exceeds closed-shell $2s^2 2p^6$ CI (`3.400`, vs Zhou et al. `3.761` vs `3.315`), whereas velocity gauge restores the physical ordering (`3.019 < 3.143`).
     - In **velocity gauge**, all four bases **converge monotonically** onto one basis-independent cross section: at $1460\text{ eV}$, the 4-basis spread shrinks from **$2.73\%$ ($n\le 3$) $\to 0.83\%$ ($n\le 4$) $\to 0.63\%$ ($n\le 6$)** (`2.780, 2.780, 2.781, 2.763` $\times 10^{-19}\text{ cm}^2$; $1.10\%$ spread at $1600\text{ eV}$, $2.7\%$ at $1800\text{ eV}$, $3.6\%$ at $2000\text{ eV}$), and at $n\le 8$ `BasisA` (`2.786`) and `BasisC` (`2.779`) agree to **$0.25\%$**. For closed-shell $2s^2 2p^6\;({}^1S_0)$, all four bases converge to **`2.882, 2.892, 2.893, 2.882`** at $1460\text{ eV}$ (**$0.41\%$ spread** vs $19\%$ in length gauge).
     - In the configuration-relaxed basis `BasisC_2p53p` (where orbital-relaxation amplitudes $c_n \approx 0$ so bound-continuum error vanishes in *both* gauges), balanced CI yields **`CI/SC = 0.9890–1.0006` (LEN) and `0.9933–1.0017` (VEL)** at $n\le 6$, and **`0.9890–1.0015` (LEN) and `0.9930–1.0026` (VEL)** at $n\le 4$ including `2p2h` doubles (`3d` included; 3-basis velocity-gauge spread $= 0.76\%$ at $1460\text{ eV}$)—within **$-1.2\%$ to $+0.3\%$** of relaxed SC.
   - *Self-consistent Roothaan-Hall HF closed-shell control (`BasisA_HF`):* Enforcing Brillouin's theorem on $2s^2 2p^6$ ($\max|\langle 2s^2 2p^6 | H | 1p1h\rangle| = 1.36\times 10^{-11}\text{ Ha}$) reduces the closed-shell CI shift to **$-0.52\%$ to $-0.59\%$ (VEL)** and **$-0.81\%$ to $-1.09\%$ (LEN)** across $1460\text{--}2000\text{ eV}$ (both $n\le 6$ singles and $n\le 4$ singles+doubles), consistent with the $\sim 1\text{--}2\%$ shift in Zhou et al.'s actual Fig. 3(a) vector data (`0.9835` at $1280\text{ eV}$; `1.0091–1.0170` at $1460\text{--}2000\text{ eV}$).
   - *Balanced initial+final thermal LTE average ($T_e = 180\text{ eV}$, even+odd $2^8 + 2^7 3^1$, $n\le 4$):* Including final-ion $H^{(7)}$ CI across `BasisA_2p6`, `BasisB_2p5`, and `BasisC_2p53p` gives velocity-gauge convergence to **$1.05\%$** at $1460\text{ eV}$ (`2.815, 2.844, 2.840`), with relaxed `BasisC` `CI/SC` $= 0.9884\text{--}0.9919$ (`-0.81%` to `-1.16%`) and `BasisB` `CI/SC` $= 0.9770\text{--}0.9821$ (`-1.79%` to `-2.30%`).
   - *Implication for Zhou et al.:* Within non-relativistic direct photoionization, the $+8\text{--}16\%$ CI enhancement in a frozen ground-state basis arises from (i) an unrelaxed SC baseline deficit plus (ii) bound-only length-gauge continuum-completeness overshoot, and disappears once relaxed orbitals or velocity gauge are used. Whether relativistic Dirac-Coulomb FAC $n\le 8$ doubles or bound-bound / autoionization CI exhibits an analogous Babushkin-vs-Coulomb gauge artifact remains unresolved pending a direct gauge check in FAC.

2. **Magnesium K-Shell Continuum Ceiling Strictly Above the $1745\text{ eV}$ $\mathrm{Ly}\beta$ Line ($E \ge 1800\text{ eV}$, Auditing Zhou et al. Supplemental Eqs. S1–S6 & Fig. S2):**
   - *Correction at $1760\text{ eV}$:* Tick-calibrated tracing of Zhou et al.'s Fig. S2 (`mg_opacity_comparison.png`, linear fit residual $\le 0.46\text{ px} \approx 4\text{ cm}^2\text{ g}^{-1}$) confirms that $1760\text{ eV}$ sits only $15.4\text{ eV}$ above the H-like $\mathrm{Mg}^{11+}\;\mathrm{Ly}\beta$ ($1s \to 3p$, $1744.59\text{ eV}$, $f_{13} = 0.07910$) line, where PrismSPECT peaks at $\approx 4043\text{ cm}^2\text{ g}^{-1}$ ($1745\text{ eV}$) and a Lorentzian wing can add $+88$ to $+234\text{ cm}^2\text{ g}^{-1}$ at $1760\text{ eV}$. We therefore **withdraw** the earlier bound-free-only $2615.3\text{ cm}^2\text{ g}^{-1}$ ceiling and derived $+131.8\text{ cm}^2\text{ g}^{-1}$ Z2624 shift limit at $1760\text{ eV}$, and restrict our Mg continuum ceiling to **$E \ge 1800\text{ eV}$**.
   - *Local central screening check at $1800\text{ eV}$:* Solving HF and 3D HNC/ASD plasma-screened Schrödinger equations for $\mathrm{Mg}^{10+}$ at $T_e = 182\text{ eV}, n_e = 3.1\times 10^{22}\text{ cm}^{-3}$ ($\Gamma = 1.860$, HNC residual $8.85\times 10^{-10}$, IPD $= 49.82\text{ eV}$) confirms that local central screening produces an apparent $1.0754\times$ ratio at fixed photoelectron energy $\varepsilon = 40\text{ eV}$ that collapses to **$0.99999\times$** ($< 0.03\%$ across `DH_elec`, `IS`, `HNC_ASD`) at fixed photon energy $\hbar\omega = 1800\text{ eV}$.
   - *Continuum ceiling at $E \ge 1800\text{ eV}$ (including explicit $\mathrm{Ly}\beta/\gamma/\delta$ and higher-Lyman/satellite checks):* Because the K-shell ($1s$) has zero Pauli-blocked downward transitions ($F_{\rm BB}(n\le 15) + F_{\rm BF} = 0.99410$ vs TRK sum $1.00000$), the 100%-occupied hot-plasma K-shell bound-free ceiling ($\max(\mathrm{Mg}^{10+}, \mathrm{Mg}^{9+}) + \kappa_{\rm ff+sc}$) at $1800, 1820, 1850, 1870, 1895\text{ eV}$ is **$2467.6, 2397.9, 2298.0, 2234.6, 2158.6\text{ cm}^2\text{ g}^{-1}$** (cold neutral $\mathrm{Mg}^0 + \kappa_{\rm ff+sc}$: $2507.5, 2436.1, 2334.6, 2269.7, 2192.2\text{ cm}^2\text{ g}^{-1}$; Saha-Boltzmann LTE: $2244.3, 2180.9, 2090.1, 2032.4, 1963.3\text{ cm}^2\text{ g}^{-1}$; diagnostic box at $1800\text{ eV}$: $[2094.7, 2326.3]\text{ cm}^2\text{ g}^{-1}$). Adding a conservative Lorentzian bound-bound wing for $\mathrm{Mg}^{11+}\;\mathrm{Ly}\beta$ ($1744.6\text{ eV}$), $\mathrm{Ly}\gamma$ ($1840.0\text{ eV}$), and $\mathrm{Ly}\delta$ ($1884.2\text{ eV}$) evaluated at the hot/low-$n_e$ diagnostic corner ($f_{\rm H} = 0.113$, HWHM $\gamma = 10\text{ eV}$) raises the ceiling to **$2510.4, 2471.0, 2456.9, 2313.0, 2233.5\text{ cm}^2\text{ g}^{-1}$** (all single-electron $\mathrm{Mg}^{10+}$ $1s^2 \to 1s\,np$ lines lie strictly below $1761.81\text{ eV}$; higher Lyman lines $n \ge 6$ begin at $1908.2\text{ eV}$ near the IPD-merged edge and even if un-dissolved add only $1.5\text{--}8.6\text{ cm}^2\text{ g}^{-1}$ across $1800\text{--}1870\text{ eV}$ and $38.4\text{ cm}^2\text{ g}^{-1}$ at $1895\text{ eV}$; thermally populated $1s\,2l$ autoionizing satellites carry $f_{\rm He}f_{\rm exc} = 2.3\text{--}3.2\%$ while removing a $1s$ electron from bound-free). Zhou et al.'s Fig. S2 nominal curve (**$3392, 3298, 3184, 3061, 3019\text{ cm}^2\text{ g}^{-1}$**) still exceeds the pure hot-K ceiling by **$+37.0\%$ to $+39.9\%$**, the hot-K $+$ conservative Lyman-wing ceiling by **$+29.6\%$** (at $1850\text{ eV}$, $10\text{ eV}$ from $\mathrm{Ly}\gamma$) and **$+32.3\%$ to $+35.2\%$** in the inter-line continuum valleys ($1800, 1820, 1870, 1895\text{ eV}$), and cold neutral $\mathrm{Mg}^0$ by **$+34.9\%$ to $+37.7\%$** (even their $T_e+3\%, n_e-25\%$ curve, $2986\text{--}2721\text{ cm}^2\text{ g}^{-1}$, exceeds the hot-K bound-free ceiling by $+21.0\%$ to $+26.9\%$).
   - *PrismSPECT baseline scope, withdrawal of SCO-RCG-referenced Fe-shift bounds at $1800\text{ eV}$, and $1680\text{ eV}$ ramp sign error:* Zhou et al. (Supplement, Eq. S2) note that Bailey et al. (2015) subtracted a **PrismSPECT** Mg opacity (Extended Data Fig. 2d), whose published curve in both Extended Data Fig. 2d ($\lambda \ge 7.0\,\text{\AA}$) and Zhou et al. Fig. S2 ends near **$1767\text{ eV}$** ($2410\text{ cm}^2\text{ g}^{-1}$, matching the end of Bailey et al.'s Fe measurement). Because no citable PrismSPECT value is available at $1800\text{ eV}$ and Pain et al. (2017) Fig. 14 SCO-RCG ($\approx 2350\text{ cm}^2\text{ g}^{-1}$, computed at $T = 165$ and $195\text{ eV}$) cannot substitute for PrismSPECT there, we **withdraw** the earlier SCO-RCG-referenced Z2624 Fe-shift limits ($+77.3, +105.5, +103.6$, and $168.0\text{ cm}^2\text{ g}^{-1}$) and the comparison with Zhou et al.'s extrapolated $+1032.1\text{ cm}^2\text{ g}^{-1}$ ramp at $1800\text{ eV}$. Our $E \ge 1800\text{ eV}$ ceiling therefore establishes directly (independently of PrismSPECT) that Zhou et al.'s own Mg continuum calculation exceeds physical K-shell ceilings by $+30\text{--}40\%$. Independently, inside the plotted PrismSPECT window at $1680\text{ eV}$, Zhou et al.'s Fig. S2 Eq. (S3) orange dashed linear ramp adds $\approx +937\text{--}958\text{ cm}^2\text{ g}^{-1}$ to Mg (corresponding to $+617\text{--}630\text{ cm}^2\text{ g}^{-1}$ via Eq. S5's $\eta = 0.658$, while Fig. 5b directly plots `Fe_Zhou_Mg - Fe_Zhou_noMg = +577 cm^2/g`, an effective scaling of $\approx 0.60$) even though their own solid Mg curve ($1126\text{ cm}^2\text{ g}^{-1}$) lies *below* PrismSPECT ($1711\text{ cm}^2\text{ g}^{-1}$).

3. **Direct Vector-Data Audit of Z-Machine Cr, Fe, and Ni Spectra (Zhou et al. Figs. 4c & 5a–c; Bailey et al. 2015; Nagayama et al. 2019):**
   - Extracting the lossless vector polylines from Zhou et al. Fig. 4(c)—which plots the **total Fe plasma opacity** (full LTE charge-state mixture at $n_e = 3.1\times 10^{22}\text{ cm}^{-3}$, whose `CI+Scr` curve matches Fig. 5(b)'s `noMg` Fe curve to $< 0.1\%$ across $1400\text{--}1780\text{ eV}$)—demonstrates that their local plasma-screening multiplier persists **above all $\mathrm{Fe}^{16+}\text{--}\mathrm{Fe}^{19+}$ L-shell edges**: `(SC+Scr)/SC` $= 1.1391$ ($1500\text{ eV}$), $1.1542$ ($1600\text{ eV}$), $1.1596$ ($1750\text{ eV}$), and **$1.1585$ at $1780\text{ eV}$** ($200\text{--}520\text{ eV}$ above threshold), confirming that the fixed-$\varepsilon$ IPD coordinate shift propagated into their final plasma opacity curves.
   - Decomposing Zhou et al.'s Fig. 5(b) Fe curve (`Zhou(+Mg)`) by removing **only** this extracted above-threshold screening multiplier from the Fe-only component (`Fe_only / r_scr`) while **retaining** Zhou et al.'s Mg linear-ramp term (since our baseline-independent Mg continuum ceiling applies only at $E \ge 1800\text{ eV}$):
     - At $1500\text{ eV}$ (`3374 = 3337 [Fe] + 37 [Mg]`): removing `/1.1391` from the Fe part gives `2930 + 37 =` **$2967\text{ cm}^2\text{ g}^{-1}$ ($69.8\%$ of Bailey et al.'s $4249\text{ cm}^2\text{ g}^{-1}$)**; conditionally also removing Fig. 4(c) Fe CI (`/1.0751`) while keeping the Mg term gives $2762\text{ cm}^2\text{ g}^{-1}$ ($65.0\%$).
     - At $1600\text{ eV}$ (`3172 = 2834.2 [Fe] + 337.8 [Mg]`): removing `/1.1542` from the Fe part gives `2455.6 + 337.8 = 2793.4 ->` **$2793\text{ cm}^2\text{ g}^{-1}$ ($69.6\%$ of Bailey et al.'s $4012\text{ cm}^2\text{ g}^{-1}$)**; conditionally also removing Fe CI (`/1.0642`) while keeping Mg gives $2645\text{ cm}^2\text{ g}^{-1}$ ($65.9\%$).
     - At $1750\text{ eV}$ (`3058 = 2272 [Fe] + 786 [Mg]`): removing `/1.1596` from the Fe part drops the Fe-only component to $1959\text{ cm}^2\text{ g}^{-1}$ (below the $2157\text{ cm}^2\text{ g}^{-1}$ full-L-shell 8-electron $\mathrm{Fe}^{16+}$ ceiling), and keeping Zhou et al.'s $+786\text{ cm}^2\text{ g}^{-1}$ Mg term yields **$1959 + 786 = 2745\text{ cm}^2\text{ g}^{-1}$ ($68.8\%$ of Bailey et al.'s $3993\text{ cm}^2\text{ g}^{-1}$)**—leaving a $\approx 31\%$ ($1248\text{ cm}^2\text{ g}^{-1}$) shortfall even if both Zhou et al.'s CI and Mg ramp are retained in full. Conditionally also removing Fig. 4(c) Fe CI (`/1.0678`) while keeping the $+786\text{ cm}^2\text{ g}^{-1}$ Mg term yields **$1835 + 786 = 2621\text{ cm}^2\text{ g}^{-1}$ ($65.6\%$ of experiment)**.
   - Endpoint-interpolated integrated window oscillator strengths $f_{\rm win} = \int_{E_1}^{E_2}\kappa(E)\,dE/K_{\rm el}$ reveal a sharp cross-elemental failure on Ni: for $\mathrm{Cr}$ ($900\text{--}1750\text{ eV}$), $f_{\rm win} = 1.795$ (OP), $1.856$ (Zhou+26), $1.906$ (Expt); for $\mathrm{Fe}$ ($980\text{--}1650\text{ eV}$), $2.084$ (OP), $2.336$ (Zhou+26 no-Mg), $2.369$ (Zhou+26 +Mg), $2.929$ (Expt, $+40.5\%$ vs OP); **for $\mathrm{Ni}$ ($1150\text{--}1760\text{ eV}$), Zhou+26 yields $f_{\rm win} = 2.145$ versus Nagayama et al. (2019) Expt $1.563$ and OP $1.477$—overshooting measured Ni by $+37.2\%$ ($+45.2\%$ vs OP; at $1500\text{ eV}$, $3732$ vs $2760\text{ cm}^2\text{ g}^{-1}$, $+35.2\%$)**.
   - High-energy continuum slopes ($\kappa \propto E^{-p}$) over $1480\text{--}1750\text{ eV}$ confirm an anomalously flat measured Fe continuum ($p_{\rm Fe,Expt} = 0.70$ vs $p_{\rm OP} = 2.19$, $p_{\rm Full\text{-}L} = 2.60$; compared to $p_{\rm Cr,Expt} = 2.05$ vs $p_{\rm Cr,OP} = 2.87$). Converting opacity residuals to raw optical depth ($\Delta\tau = \Sigma[\kappa_{\rm Expt}-\kappa_{\rm OP}]$) with the published areal densities ($\Sigma_{\rm Fe} = 8.587\times 10^{-5}\text{ g cm}^{-2}$ in Z2624 vs $\Sigma_{\rm Cr} \approx 2.590\times 10^{-4}\text{ g cm}^{-2}$, $3.02\times$ thicker) shrinks the apparent $6.9\times$ Fe-to-Cr opacity excess at $1750\text{ eV}$ ($+2151$ vs $+311\text{ cm}^2\text{ g}^{-1}$) to **$2.29\times$ in optical depth** ($\Delta\tau_{\rm Fe} = 0.1847$ vs $\Delta\tau_{\rm Cr} = 0.0806$, both rising with photon energy).

4. **Relativistic Pauli-Corrected TRK Budgets & Joint Multi-Benchmark Solar-BCZ Variational Bounds (Correcting Prior Submission `#10083`):**
   - Computing relativistic radial Dirac $1s \to 2p_{1/2,3/2}$ oscillator strengths across $\mathrm{Fe}^{16+}\text{--}\mathrm{Fe}^{20+}$ yields $|f_{2p\to 1s}|_{\rm Dirac} = 0.10463, 0.10764, 0.11061, 0.11352, 0.11634$ per $2p$ electron, adding $\Delta_{\rm Pauli} = +0.6278$ ($\mathrm{Fe}^{16+}$) to $+0.2327$ ($\mathrm{Fe}^{20+}$) to the allowed upward L+M oscillator-strength budget $S_{LM}^{\rm up} = N_{LM} + \Delta_{\rm Pauli}$. For Pain & Benredjem (2025) Table 1 BCZ subshell populations ($N_{LM} = 6.998, \bar{n}_{2p} = 4.328, \bar{n}_{3p} = 0.1468$), **$S_{LM}^{\rm up} = 7.473$** ($+6.79\%$); for the `#10083` reference ($N_{LM} = 7.50, \bar{n}_{2p} = 5.0, \bar{n}_{3p} = 0.15$), **$8.041$** ($+7.21\%$); for Ne-like $\mathrm{Fe}^{16+}$, **$8.628$** ($+7.85\%$).
   - Calibrating the solar-BCZ mixture ($T = 187.9\text{ eV}, \rho = 0.187\text{ g cm}^{-3}$) simultaneously to Buldgen et al. (2025, `arXiv:2504.06891`) OPAS21/OPAL reference opacities ($17.03 / 17.13\text{ cm}^2\text{ g}^{-1}$; seismic targets $18.26$ [$+7.2\%$ AGSS09] and $18.79\text{ cm}^2\text{ g}^{-1}$ [$+9.7\%$ AAG21]) and Krief et al. (2016, `arXiv:1601.01930` Table 1) Fe opacity share (**$24.90\%$**, where $\alpha_{\rm bg} = 0.994$ for AAG21):
     - **Unconstrained Pauli-corrected ceilings** reach **$+29.94\%$ (AGSS09) / $+30.27\%$ (AAG21)** for Pain+25 ($S_{LM}^{\rm up}=7.473$), **$+33.29\% / +33.64\%$** for Ref `#10083` ($8.041$), and **$+36.72\% / +37.08\%$** for Ne-like ($8.628$)—correcting `#10083`'s claim that single-element Fe redistribution is capped below $25\%$ (on a `#10083`-like broader-UTA baseline with $31.9\%$ Fe share, the same Pauli-corrected ceilings are $+22.26\% / +22.51\%$ [Pain+25], $+25.57\% / +25.85\%$ [Ref `#10083`], and $+28.96\% / +29.25\%$ [Ne-like], matching the `#10083` review estimate).
     - **Joint two-multiplier convex KKT frontier** (simultaneously enforcing Pauli-TRK, the Henke/Pain+17 cold-Fe high-energy ceiling for $E \ge 1400\text{ eV}$, and a Hoarty et al. 2023 NIF pure-Fe burn-through floor $\kappa_{R,\rm Fe} \ge (1-\delta_{\rm NIF})\kappa_{R,\rm Fe}^0$, certified to primal-dual optimality gaps $2.86\times 10^{-14}\text{--}4.85\times 10^{-10}$): even with $\delta_{\rm NIF} = 10\%$ ($5\%$), the mathematically optimal Fe distribution retains **$+28.06\% / +28.60\%$** (`+28.03% / +28.57%`) for Pain+25 and **$+31.06\% / +31.63\%$** (`+31.03% / +31.60%`) for Ref `#10083` ($+19.92\% / +20.36\%$ on the $31.9\%$ Fe-share baseline) by placing Fe absorption in the $350\text{--}800\text{ eV}$ inter-UTA valleys rather than above $1250\text{ eV}$.
     - **Direct substitution of digitized Bailey et al. (2015) Fe ($980\text{--}1765\text{ eV}$)** yields $+5.71\%$ (AGSS09) / $+5.58\%$ (AAG21) uncompensated (consistent with Bailey et al.'s $+7 \pm 4\%$), but enforcing Pauli-TRK via sub-L compensation collapses the solar-BCZ gain to **$+3.24\% / +3.03\%$** while slashing pure-Fe NIF burn-through opacity by **$-25.82\%$** ($+2.75\% / +2.55\%$ and $-21.61\%$ on the $31.9\%$ Fe-share baseline). Substituting Zhou et al.'s no-Mg curve yields only $+1.78\% / +1.75\%$ uncompensated and **$+1.15\% / +1.10\%$** under Pauli-TRK.

## Claim

partial result

## Which open part

Physics Commons problem **PC-999** asks (i) what explains the measured-versus-calculated iron opacity difference at $T_e \approx 182\text{ eV}, n_e \approx 3.1\times 10^{22}\text{ cm}^{-3}$, reconciling wavelength-dependent spectra with independent benchmarks (Cr, Ni, NIF burn-through), and (ii) what its quantitative effect is on the solar-BCZ Rosseland mean.

- **Resolved here:**
  1. **Quantitative audit of Zhou et al. (`arXiv:2607.21238`, listed as `[progress]` on PC-999) within clearly delimited scopes:**
     - *Local plasma screening propagation (Part 3A):* Direct vector extraction of Fig. 4(c) (total Fe plasma opacity, matching Fig. 5(b) `noMg` to $< 0.1\%$) shows that the fixed-$\varepsilon$ local screening factor (`+13.9% to +16.0%`) persists $200\text{--}520\text{ eV}$ above all $\mathrm{Fe}^{16+}\text{--}\mathrm{Fe}^{19+}$ L-shell edges (`1.1585` at $1780\text{ eV}$); removing only this above-threshold screening factor from the Fe component while retaining Zhou et al.'s Mg ramp drops their Fig. 5(b) curve to $2967\text{ cm}^2\text{ g}^{-1}$ ($69.8\%$ of experiment) at $1500\text{ eV}$, $2793\text{ cm}^2\text{ g}^{-1}$ ($69.6\%$) at $1600\text{ eV}$, and $2745\text{ cm}^2\text{ g}^{-1}$ ($68.8\%$) at $1750\text{ eV}$ ($65.0\text{--}65.9\%$ conditionally without Fe CI), even before auditing Mg below $1800\text{ eV}$.
     - *Non-relativistic direct-photoionization CI & bound-continuum length-gauge theorem (Part 1):* We prove mathematically and numerically that expanding a relaxed open-L-shell $2p$ orbital in a bound-only ($n \le 8$) unrelaxed ground-state basis causes a large length-gauge overshoot ($+8.15\%$ at $\varepsilon=5\text{ Ha}$ for one orbital; $+10\text{--}15\%$ in balanced many-electron CI) due to a $0.0069\%$-norm omitted continuum projection carrying $-4.0\%$ of the length dipole, whereas velocity gauge converges all four bases to $0.63\%$ at $1460\text{ eV}$ and leaves relaxed-basis CI within $-1.2\%$ to $+0.3\%$ of relaxed SC (and $-0.8\%$ to $-2.3\%$ thermally averaged at $180\text{ eV}$ with final-ion CI included).
     - *Mg K-shell continuum ceiling strictly above the $1745\text{ eV}$ $\mathrm{Ly}\beta$ line (Part 2):* For $E \ge 1800\text{ eV}$ ($1800\text{--}1895\text{ eV}$), Zhou et al.'s Fig. S2 Mg continuum exceeds the hot-plasma 100%-K-shell bound-free ceiling by $+37.0\text{--}39.9\%$ (and still by $+29.6\text{--}35.2\%$ after adding conservative hot-corner $\mathrm{Mg}^{11+}\;\mathrm{Ly}\beta/\gamma/\delta$ Lorentzian wings), demonstrating independently of PrismSPECT that Zhou et al.'s own Mg calculation exceeds physical K-shell continuum ceilings at $E \ge 1800\text{ eV}$; independently, inside the plotted PrismSPECT window at $1680\text{ eV}$, Fig. S2's Eq. (S3) ramp adds $\approx +937\text{--}958\text{ cm}^2\text{ g}^{-1}$ to Mg ($+577\text{ cm}^2\text{ g}^{-1}$ plotted in Fig. 5b) even though Zhou et al.'s solid Mg curve lies below PrismSPECT ($1126$ vs $1711\text{ cm}^2\text{ g}^{-1}$). Earlier SCO-RCG-referenced Z2624 Fe-shift limits at $1800\text{ eV}$ are withdrawn because PrismSPECT terminates near $1767\text{ eV}$.
     - *Cross-elemental Ni overprediction (Part 3B):* Zhou et al.'s combined Fig. 5(c) Ni spectrum overshoots Nagayama et al. (2019) integrated oscillator strength $f_{\rm win}$ ($1150\text{--}1760\text{ eV}$) by $+37.2\%$ ($+35.2\%$ at $1500\text{ eV}$).
  2. **Corrected multi-benchmark solar-BCZ variational bounds (Part 4):** Resolving `#10083`'s Pauli-blocking omission and Fe-share calibration bias via relativistic Dirac $1s\to 2p$ strengths and two-multiplier convex KKT duality shows that while Pauli-TRK + cold-Fe + NIF constraints still mathematically permit $+28\text{--}32\%$ solar-BCZ gains from sub-keV Fe valley filling, any Pauli-TRK-conserving enhancement localized in Bailey et al.'s $980\text{--}1765\text{ eV}$ band yields only $+3.0\text{--}3.2\%$ at the solar BCZ while dropping pure-Fe NIF burn-through by $-25.8\%$.
- **Still open:**
  1. **Relativistic Dirac-Coulomb FAC CI ($n \le 8$ singles+doubles) and bound-bound / autoionizing-resonance CI (Zhou et al. Fig. 4a–b):** Because Part 1 is non-relativistic and treats direct photoionization only, the relativistic and bound-bound/autoionization CI contributions in FAC remain untested and unresolved pending a direct Babushkin-vs-Coulomb gauge convergence audit inside FAC itself.
  2. **PrismSPECT-referenced Mg-subtraction bias across the Z2624 measurement window ($1506\text{--}1767\text{ eV}$) and at $1800\text{ eV}$:** Bounding total Mg opacity inside the $1745\text{--}1767\text{ eV}$ $\mathrm{Ly}\beta$ line-wing region (including $1750$ and $1760\text{ eV}$) requires a full microfield Stark-broadening calculation for $\mathrm{Mg}^{11+}\;\mathrm{Ly}\beta$ and He-like satellites; conversely, at $E \ge 1800\text{ eV}$ (where our baseline-independent Mg continuum ceiling applies), Bailey et al.'s published PrismSPECT curve (Extended Data Fig. 2d) and Fe data have already terminated near $1767\text{ eV}$ ($7.02\,\text{\AA}$). Bounding the residual PrismSPECT-referenced Mg-subtraction bias in Bailey et al.'s inferred Fe opacity therefore remains open.
  3. **Physical or experimental origin of Bailey et al.'s anomalously flat ($p = 0.70$) Fe continuum excess at $1480\text{--}1765\text{ eV}$:** Reconciling Bailey et al.'s high-energy Fe continuum—which exceeds full-L-shell $\mathrm{Fe}^{16+}$ ($3993$ vs $2157\text{ cm}^2\text{ g}^{-1}$ at $1750\text{ eV}$) without a matching Cr/Ni excess—remains open pending independent high-density transmission spectroscopy (e.g., NIF) and TRK-conserving many-body models across Cr, Fe, and Ni simultaneously.

## Derivation

All calculations use CODATA 2018 constants ($1\,\mathrm{Ry} = 13.605693122994\text{ eV}$, $\alpha^{-1} = 137.035999084$, $a_0 = 5.29177210903\times 10^{-9}\text{ cm}$, $\sigma_T = 6.6524587321\times 10^{-25}\text{ cm}^2$) and the oscillator-strength conversion identity
$$\int_{E_1}^{E_2} \kappa_{\rm abs}(E)\,dE = K_{\rm el}\,f_{\rm win}, \qquad K_{\rm el} \equiv \frac{N_A}{A_{\rm el}}\frac{\pi e^2 h}{m_e c\,\mathrm{eV}}.$$

### Part 1: Non-Relativistic Direct-PI CI Audit & Bound-Continuum Length-Gauge Completeness Theorem

Zhou et al. (`arXiv:2607.21238`, Sec. III, Figs. 3–4) use the Flexible Atomic Code (FAC; Gu 2008) with a single ground-configuration orbital basis to compare single-configuration (SC) and configuration-interaction (CI) photoionization of $\mathrm{Fe}^{16+}$ ($Z=26$, frozen $1s^2$ core plus 8 valence electrons in $n \ge 2$). In Fig. 3 they include single and double excitations up to $n \le 8$ (reporting $+8.3\text{--}15.5\%$ direct-PI enhancement for open-L-shell $2s^2 2p^5 3p\;({}^1S_0)$ over $1460\text{--}2000\text{ eV}$ and $+0.9\text{--}1.7\%$ for closed-shell $2s^2 2p^6\;({}^1S_0)$, with $2p^5 3p$ CI exceeding $2s^2 2p^6$ CI by $+13.4\%$ at $1460\text{ eV}$); in Fig. 4 they include single excitations from both initial and final states up to $n \le 6$ plus bound-bound photoexcitation/autoionization.

#### 1.1 One-Orbital Bound-vs-Continuum Completeness Theorem
Consider expanding a relaxed open-L-shell orbital $P_{2p}^{(B)}(r)$ (solved in the 9-electron $\mathrm{Fe}^{17+}$ core potential $V_B$) in the complete eigenbasis of an unrelaxed 10-electron ground-state potential $V_A$:
$$P_{2p}^{(B)}(r) = \sum_{n=2}^{n_{\max}} c_n P_{np}^{(A)}(r) + P_{\rm rem}(r), \qquad c_n = \langle P_{np}^{(A)} | P_{2p}^{(B)} \rangle,$$
where $P_{\rm rem}(r) = \sum_{n > n_{\max}} c_n P_{np}^{(A)}(r) + \int_0^\infty c(\varepsilon') P_{\varepsilon' p}^{(A)}(r)\,d\varepsilon'$ is predominantly the continuum projection onto $V_A$'s positive-energy spectrum. Because $V_B - V_A < 0$ is more attractive and $E_{2p}^{(B)} - E_{np}^{(A)} < 0$, first-order perturbation theory gives $c_n > 0$ with the **same sign** for every $n \ge 3$ and $c_n \propto n^{-3/2}$, so the squared norm converges rapidly ($\sum_{n=2}^8 c_n^2 = 0.999931$, leaving $\|P_{\rm rem}\|^2 = 6.868\times 10^{-5}$, or $0.0069\%$).

However, in **length gauge**, the radial dipole matrix element at fixed photoelectron kinetic energy $\varepsilon$ obeys $\langle P_{np}^{(A)} | r | P_{\varepsilon d}\rangle \propto n^{-3/2}(\varepsilon - E_{np}^{(A)})^{-2}$. Because $\varepsilon - E_{np}^{(A)} \ll \varepsilon - E_{2p}^{(B)} = \hbar\omega$ for $n \ge 3$ at near-threshold $\varepsilon$ (e.g., $\varepsilon = 5.0\text{ Ha}$, $\hbar\omega = 53.4\text{ Ha}$), the higher-$n$ length matrix elements are strongly enhanced with the **same sign** as $c_n$. Consequently, the bound-only sum **overshoots** the direct relaxed-orbital length matrix element $M_L(P_{2p}^{(B)})$ monotonically as $n_{\max}$ increases:
$$\left(\frac{\sum_{n=2}^{n_{\max}} c_n M_L(np)}{\,M_L(P_{2p}^{(B)})\,}\right)^2 = 0.9139\;(n=2) \to 1.0205\;(n\le 4) \to 1.0605\;(n\le 6) \to \mathbf{1.0815}\;(n\le 8),$$
while the tiny $0.0069\%$-norm remainder $P_{\rm rem}$ carries a large negative length dipole $\Delta M_L/M_L = -4.00\%$ ($-8\%$ in $\sigma$) required for completeness ($\text{bound}+\text{rem} = 1.000000$). Conversely, in a too-contracted basis (`BasisD`), every $c_n$ flips sign, producing a symmetric length-gauge **undershoot**.

In **velocity gauge** evaluated at the physical many-body transition energy $\hbar\omega$,
$$M_V(np) \equiv \frac{1}{\hbar\omega}\langle P_{np}^{(A)} | \tfrac{d}{dr} + \tfrac{2}{r} | P_{\varepsilon d}\rangle \approx \frac{\varepsilon - E_{np}^{(A)}}{\hbar\omega}\,M_L(np),$$
each higher-$n$ term is suppressed by the extra factor $(\varepsilon - E_{np}^{(A)})/\hbar\omega \ll 1$. At $\varepsilon = 5.0\text{ Ha}$, this cuts the continuum remainder $8.5\times$ to $\Delta M_V/M_V = +0.47\%$ and gives monotonic convergence without overshoot: $0.9387\;(n=2) \to 0.9801\;(n\le 4) \to 0.9876\;(n\le 6) \to \mathbf{0.9905}\;(n\le 8)$ (closure $= 1.000000$).

#### 1.2 Balanced Initial ($H^{(8)}$) + Final ($H^{(7)}$) Many-Electron CI Across Four Bases
We construct the full non-relativistic 8-valence-electron Hamiltonian inside a frozen $1s^2$ core,
$$\hat{H}^{(8)} = \sum_{i=1}^8 \hat{h}_1(i) + \sum_{1 \le i < j \le 8} \frac{1}{r_{ij}}, \qquad \hat{h}_1 = -\frac{1}{2}\nabla^2 - \frac{Z}{r} + 2\hat{J}_{1s} - \hat{K}_{1s},$$
and the matching 7-electron final-ion Hamiltonian $\hat{H}^{(7)}$ on a fine logarithmic radial mesh ($N = 2400$, $r \in [10^{-5}, 45]\,a_0$ for bound orbitals and Slater integrals, paired with a dedicated fine continuum/dipole mesh $N_c = 7200$, $r \in [10^{-5}, 25]\,a_0$ ensuring $r_{\rm cut} \ge 14.1\,a_0 \gg r_{\rm tp}(8p) \approx 7.5\,a_0$ through $2000\text{ eV}$; fourth-order Numerov shooting; Stobbe $2p$ benchmark max rel. error $9.35\times 10^{-6}$, L/V gauge diff. $3.35\times 10^{-8}$) across four Slater-$X\alpha$ ($\alpha=0.72$, Latter tail $-17/r$) orbital bases:
- **`BasisA_2p6`** (10e ground-state $1s^2 2s^2 2p^6$, under-relaxed for $2p^5 3p$);
- **`BasisB_2p5`** (9e $\mathrm{Fe}^{17+}$ ion-core $1s^2 2s^2 2p^5$);
- **`BasisC_2p53p`** (10e per-configuration relaxed initial state $1s^2 2s^2 2p^5 3p$);
- **`BasisD_2p43p`** (9e final-ion $1s^2 2s^2 2p^4 3p$, over-contracted for $2p^6$ and $2p^5 3p$, corresponding to the previous submission's Basis C).

For each basis and orbital cutoff $n_{\max} \in \{3, 4, 6, 8\}$, we generate **balanced** initial ($N=8$, $M_L=0, M_S=0$) and final-ion ($N=7$, all symmetry blocks $(p_f, M_{L,f}, M_{S,f})$) CI spaces consisting of the reference manifold (`2s^2 2p^6`, `2p^5 3p`, `2s 2p^6 3s` for $N=8$; all 1-electron removals for $N=7$) plus all single excitations out of both initial and final reference determinants (matching the single-excitation structure of Zhou et al. Fig. 4), and additionally test balanced singles $+$ `2p2h` doubles (`3d` included) at $n \le 4$. Including final-ion $H^{(7)}$ CI is essential: without it, rotating orbitals in a singlet $2p^5 3p\;({}^1S_0)$ state leaves an uncanceled factor-of-2 orbital-relaxation amplitude in the $2p^4 3p$ Dyson channel and unrelaxed $H^{(7)}$ thresholds. Direct photoionization amplitudes to every final-ion CI eigenstate $|\Psi_f^{(7)}\rangle$ with photoelectron energy $\varepsilon_f = \hbar\omega/\mathrm{Ha} - (E_f - E_i)$ are evaluated in **both** length gauge ($M_L$) and velocity gauge ($M_V = P_V / \hbar\omega$) on the common physical continuum potential $V_B$ (and also on FAC-like self-potentials $V_{\rm cont}=V_{\rm basis}$).

**Why length and velocity absolute scales differ slightly on $V_B$:** Because $V_B$ is a local Slater-$X\alpha$ potential whose $2p$ eigenvalue ($-1316.6\text{ eV}$) lies $58\text{ eV}$ below the many-body ionization potential ($\approx 1258\text{ eV}$), the exact single-particle commutator $\langle P_{2p}|p|P_{\varepsilon d}\rangle = (\varepsilon - E_{2p}^{X\alpha})\langle P_{2p}|r|P_{\varepsilon d}\rangle$ makes $M_V/M_L \approx (\varepsilon + 1316.6)/(\varepsilon + 1258) \approx 1.04$ ($\sim 8\%$ in $\sigma$) on $V_B$, uniformly across bases. What distinguishes the two gauges across orbital bases is *convergence*:
- In **length gauge**, the 4-basis spread for $2p^5 3p\;({}^1S_0)$ at $1460\text{ eV}$ **diverges** monotonically from $7.42\%$ ($n\le 3$) $\to 14.67\%$ ($n\le 4$) $\to \mathbf{23.93\%}$ ($n\le 6$, `3.013` in `BasisA` vs `2.432` in `BasisD`), reaching `3.084` (`CI/SC = 1.1496`) vs `2.715` (`CI/SC = 0.9883`) at $n\le 8$. This directly diagnoses why our previous length-gauge submission exhibited growing inter-basis divergence from $n\le 3$ to $n\le 4$.
- In **velocity gauge**, the 4-basis spread **collapses monotonically** from $2.73\%$ ($n\le 3$) $\to 0.83\%$ ($n\le 4$) $\to \mathbf{0.63\%}$ ($n\le 6$: `2.780, 2.780, 2.781, 2.763` $\times 10^{-19}\text{ cm}^2$; $1.10\%$ at $1600\text{ eV}$, $2.7\%$ at $1800\text{ eV}$, $3.6\%$ at $2000\text{ eV}$), and to $0.25\%$ between `BasisA` (`2.786`) and `BasisC` (`2.779`) at $n\le 8$. The small residual spread at $2000\text{ eV}$ matches the $1.46\%$ velocity-gauge continuum remainder at $\varepsilon = 25\text{ Ha}$ from Section 1.1.
- In **`BasisC_2p53p`** (where $c_n \approx 0$ eliminates the bound-continuum error in *both* gauges), `CI/SC` stays within **$-1.2\%$ to $+0.4\%$** across all $n \le 3, 4, 6, 8$ (`-1.2%` to `+0.3%` for $n \le 4\text{--}8$ and `2p2h` doubles: `0.9890–1.0015` LEN, `0.9930–1.0026` VEL at $n\le 4$).

#### 1.3 Closed-Shell Brillouin Control (`BasisA_HF`) & Balanced Thermal LTE Average
In the previous submission, closed-shell $2s^2 2p^6$ changed by $-6\%$ to $-10\%$ in `BasisB/C` because $2s^2 2p^6$ was unrelaxed there (triggering the same length-gauge bound-continuum undershoot in reverse), and by $+2.4\%$ in `BasisA` because Slater-$X\alpha$ slightly violates Brillouin's theorem. Rotating `BasisA`'s $(s, p)$ orbitals via self-consistent closed-shell Roothaan-Hall Fock diagonalization (`BasisA_HF`) enforces Brillouin's theorem to $\max|\langle 2s^2 2p^6 | H | 1p1h\rangle| = 1.36\times 10^{-11}\text{ Ha}$, reducing the closed-shell CI shift to **$-0.52\%$ to $-0.59\%$ (VEL)** and **$-0.81\%$ to $-1.09\%$ (LEN)** across $1460\text{--}2000\text{ eV}$ even with `2p2h` doubles—matching the $\sim 1\text{--}2\%$ variation present in Zhou et al.'s actual Fig. 3(a) vector curves.

Extending the balanced initial+final radial CI to the full even+odd $2^8 + 2^7 3^1$ manifold at $T_e = 180\text{ eV}$ ($n \le 4$) converges `BasisA_2p6`, `BasisB_2p5`, and `BasisC_2p53p` in velocity gauge to **$1.05\%$** at $1460\text{ eV}$ (`2.815, 2.844, 2.840`), with `CI/SC = 0.9884–0.9919` (`-0.81%` to `-1.16%`) in `BasisC` and `0.9770–0.9821` (`-1.79%` to `-2.30%`) in `BasisB`, while length gauge in `BasisA` still overshoots (`+6.07%` at $1460\text{ eV}$). Finally, comparing closed-L $\mathrm{Fe}^{15+}$ ($2p^6 3s \to 2p^6 3p$: $\Delta I_{2p} = -1.15\text{ eV}$, $|\langle 3p_g|2p_{\rm exc}\rangle| = 0.00044$) against open-L $\mathrm{Fe}^{16+}$ ($+45.92\text{ eV}$, $0.01685$, $38\times$ larger) and $\mathrm{Fe}^{17+}$ ($+46.28\text{ eV}$, $0.01662$), together with the sudden spectator overlap $|\det S_{\rm spec}|^2 = 0.99216$ ($0.78\%$ shakeup), confirms why ground-state basis mismatch specifically affects open-L-shell configurations.

### Part 2: Magnesium K-Shell Continuum Ceiling Strictly Above the $1745\text{ eV}$ $\mathrm{Ly}\beta$ Line ($E \ge 1800\text{ eV}$)

In Bailey et al. (2015) shot Z2624 ($N_{\rm Fe} = 0.926\times 10^{18}\text{ cm}^{-2}$, $N_{\rm Mg} = 1.40\times 10^{18}\text{ cm}^{-2}$, $\eta = \Sigma_{\rm Mg}/\Sigma_{\rm Fe} = 0.658$, $T_e = 182 \pm 7\text{ eV}$, $n_e = (3.1 \pm 0.8)\times 10^{22}\text{ cm}^{-3}$), the inferred Fe opacity is
$$\kappa_{\rm Fe}^{\rm inf}(E) = \frac{\tau_{\rm tot}(E)}{\Sigma_{\rm Fe}} - \eta\,\kappa_{\rm Mg}^{\rm model}(E).$$

#### 2.1 Why $1760\text{ eV}$ Cannot Be Bounded by Pure Bound-Free Opacity (Withdrawn Bound)
Solving hydrogenic $\mathrm{Mg}^{11+}$ ($Z=12$, $N=2000, r\in[10^{-5}, 60]\,a_0$; Stobbe err. $8.99\times 10^{-6}$, L/V gauge $1.16\times 10^{-9}$, K-shell TRK $F_{\rm BB}(n\le 15)+F_{\rm BF} = 0.56174 + 0.43236 = 0.99410$) yields H-like Lyman transition energies and oscillator strengths above $1700\text{ eV}$ (scaled to NIST $I_{\rm H} = 1962.665\text{ eV}$):
- $\mathrm{Ly}\beta$ ($1s \to 3p$): **$1744.59\text{ eV}$**, $f_{13} = 0.07910$;
- $\mathrm{Ly}\gamma$ ($1s \to 4p$): **$1840.00\text{ eV}$**, $f_{14} = 0.02899$;
- $\mathrm{Ly}\delta$ ($1s \to 5p$): **$1884.16\text{ eV}$**, $f_{15} = 0.01394$.

Tick-calibrated tracing of Zhou et al. Fig. S2 (`mg_opacity_comparison.png`, linear tick-fit max residual $\le 0.46\text{ px} \approx 4\text{ cm}^2\text{ g}^{-1}$) confirms that PrismSPECT peaks at $\approx 4043\text{ cm}^2\text{ g}^{-1}$ at the $1745\text{ eV}$ $\mathrm{Ly}\beta$ line (Zhou et al. peaks at $\approx 5106\text{ cm}^2\text{ g}^{-1}$). Because $1760\text{ eV}$ lies only $15.4\text{ eV}$ from $\mathrm{Ly}\beta$, a Lorentzian $\mathrm{Ly}\beta/\gamma/\delta$ wing contributes $+88.0\text{ cm}^2\text{ g}^{-1}$ at nominal Saha-Boltzmann $f_{\rm H} = 0.057, \gamma = 6\text{ eV}$ (matching PrismSPECT's FWHM $\approx 12\text{ eV}$) and $+233.8\text{ cm}^2\text{ g}^{-1}$ at the hot/low-$n_e$ corner ($f_{\rm H} = 0.113, \gamma = 10\text{ eV}$). Accordingly, a bound-free-only ceiling does **not** hold at $1760\text{ eV}$; we withdraw both the earlier $2615.3\text{ cm}^2\text{ g}^{-1}$ Mg ceiling and the derived $+131.8\text{ cm}^2\text{ g}^{-1}$ Fe-shift bound at $1760\text{ eV}$.

#### 2.2 Baseline-Independent Continuum Ceiling at $E \ge 1800\text{ eV}$, Screening Check, & Withdrawal of SCO-RCG-Referenced Z2624 Fe-Shift Bounds
For $E \ge 1800\text{ eV}$ (above $\mathrm{Ly}\beta$, well above the IPD-depressed He-like K-edge $\sim 1712\text{ eV}$), we solve:
1. Self-consistent HF $\mathrm{Mg}^{10+}$ ($1s^2$, $\Delta\mathrm{SCF}\;I = 1758.16\text{ eV}$ vs NIST $1761.81\text{ eV}$), $\mathrm{Mg}^{9+}$ ($1s^2 2s$, $I_{2s} = 360.62\text{ eV}$ vs NIST $367.49\text{ eV}$), and self-interaction-corrected cold neutral $\mathrm{Mg}^0$ ($N=4000$ fine continuum grid).
2. Plasma-screened $\mathrm{Mg}^{10+}$ in `DH_elec`, `IS`, and 3D `HNC_ASD` ($\Gamma = 1.860$, residual $8.85\times 10^{-10}$, IPD $= 49.82\text{ eV}$): at fixed $\varepsilon = 40\text{ eV}$, `HNC_ASD` gives $1.0754\times$, whereas at fixed $\hbar\omega = 1800\text{ eV}$ it gives **$0.99999\times$** ($< 0.03\%$ across all three models).
3. Saha-Boltzmann LTE ionization balance (Stewart-Pyatt IPD) across nominal ($182\text{ eV}, 3.1\times 10^{22}\text{ cm}^{-3}$) and diagnostic-box corners ($T_e \pm 4\%, n_e \pm 25\%$), plus Kramers free-free ($g_{\rm ff} = 1.15$) and Thomson scattering.

Because every Mg ion carries at most two $1s$ electrons with zero Pauli-blocked downward transitions, any convex mixture of hot-plasma charge states has bound-free $+$ free-free $+$ scattering opacity bounded above by
$$\kappa_{\rm Mg}^{\rm BF+ff+sc}(E) \le \max\!\big(\kappa_{\rm Mg^{10+}}(E),\,\kappa_{\rm Mg^{9+}}(E)\big) + \kappa_{\rm ff+sc}(E) \equiv \kappa_{\rm Mg}^{\rm ceil,hot}(E).$$
At $1800, 1820, 1850, 1870, 1895\text{ eV}$:
- $\kappa_{\rm Mg}^{\rm ceil,hot} = 2467.6, 2397.9, 2298.0, 2234.6, 2158.6\text{ cm}^2\text{ g}^{-1}$ (cold $\mathrm{Mg}^0+\kappa_{\rm ff+sc}$: $2507.5, 2436.1, 2334.6, 2269.7, 2192.2\text{ cm}^2\text{ g}^{-1}$; LTE: $2244.3, 2180.9, 2090.1, 2032.4, 1963.3\text{ cm}^2\text{ g}^{-1}$; LTE diagnostic box at $1800\text{ eV}$: $[2094.7, 2326.3]\text{ cm}^2\text{ g}^{-1}$).
- Adding a conservative Lorentzian bound-bound wing for $\mathrm{Ly}\beta+\mathrm{Ly}\gamma+\mathrm{Ly}\delta$ at the hot/low-$n_e$ corner ($f_{\rm H}=0.113$, HWHM $\gamma = 10\text{ eV}$) gives $2510.4, 2471.0, 2456.9, 2313.0, 2233.5\text{ cm}^2\text{ g}^{-1}$. All single-electron He-like $\mathrm{Mg}^{10+}$ $1s^2\to 1s\,np$ bound-bound lines lie strictly below $1761.81\text{ eV}$ (IPD-depressed $\sim 1712\text{ eV}$); higher $\mathrm{Mg}^{11+}$ Lyman lines ($n \ge 6$) start at $1908.2\text{ eV}$ (near the IPD-merged edge) and even if left un-dissolved at the hot corner add only $1.5, 2.1, 4.3, 8.6, 38.4\text{ cm}^2\text{ g}^{-1}$ across $1800\text{--}1895\text{ eV}$; and excited-state He-like $1s\,2l$ autoionizing satellites carry small Boltzmann population ($f_{\rm He}f_{\rm exc} = 2.3\%$ nominal, $3.2\%$ hot corner, while removing a $1s$ electron from bound-free), contributing at most $\lesssim 60\text{--}80\text{ cm}^2\text{ g}^{-1}$ locally near $\mathrm{Ly}\gamma$.
- Zhou et al.'s Fig. S2 nominal curve ($3392, 3298, 3184, 3061, 3019\text{ cm}^2\text{ g}^{-1}$) still exceeds $\kappa_{\rm Mg}^{\rm ceil,hot}$ by **$+37.0\%$ to $+39.9\%$**, exceeds the hot-K $+$ conservative Lyman-wing ceiling by **$+29.6\%$** at $1850\text{ eV}$ ($10\text{ eV}$ from $\mathrm{Ly}\gamma$) and **$+32.3\%$ to $+35.2\%$** across the continuum valleys ($1800, 1820, 1870, 1895\text{ eV}$), and exceeds cold neutral $\mathrm{Mg}^0$ by **$+34.9\%$ to $+37.7\%$**. Even their lower-density curve ($T_e+3\%, n_e-25\%$: $2986, 2920, 2873, 2721, 2740\text{ cm}^2\text{ g}^{-1}$) exceeds $\kappa_{\rm Mg}^{\rm ceil,hot}$ by $+21.0\%$ to $+26.9\%$.

**Why SCO-RCG-referenced Z2624 Fe-shift bounds at $1800\text{ eV}$ are withdrawn:** In Eq. (S2) of Zhou et al.'s Supplement (and Bailey et al. 2015 Extended Data Fig. 2d), the Mg reference subtracted from the Z2624 transmission is a **PrismSPECT** calculation, not Pain et al. (2017) SCO-RCG. Direct inspection of both Bailey et al. (2015) Extended Data Fig. 2(d) (which starts at $\lambda = 7.0\,\text{\AA} \approx 1771\text{ eV}$) and Zhou et al. Fig. S2 confirms that the published PrismSPECT curve terminates near **$1767\text{ eV}$** ($2410\text{ cm}^2\text{ g}^{-1}$), matching the upper energy limit of Bailey et al.'s Fe measurement. Moreover, Pain et al. (2017) Fig. 14 SCO-RCG ($\approx 2350\text{ cm}^2\text{ g}^{-1}$ at $1800\text{ eV}$) was computed at different conditions ($165\text{ eV}/9\times 10^{21}\text{ cm}^{-3}$ and $195\text{ eV}/4\text{--}6\times 10^{22}\text{ cm}^{-3}$), and inter-code Mg continuum differences of $\sim 100\text{--}200\text{ cm}^2\text{ g}^{-1}$ (cf. our LTE box $[2094.7, 2326.3]\text{ cm}^2\text{ g}^{-1}$ at Z2624 conditions, or Krief et al. 2016 OP $2418$ vs STAR $2554\text{ cm}^2\text{ g}^{-1}$ at $192.9\text{ eV}, 10^{23}\text{ cm}^{-3}$) translate into $66\text{--}132\text{ cm}^2\text{ g}^{-1}$ in Fe units—preventing SCO-RCG from substituting for PrismSPECT to certify tight Fe-shift bounds. We therefore **withdraw** the earlier SCO-RCG-referenced $+77.3, +105.5, +103.6$, and $168.0\text{ cm}^2\text{ g}^{-1}$ Z2624 Fe-shift limits and the comparison with Zhou et al.'s extrapolated $+1032.1\text{ cm}^2\text{ g}^{-1}$ ramp at $1800\text{ eV}$. What remains established is (i) the baseline-independent bound above showing that Zhou et al.'s own Fig. S2 Mg continuum exceeds physical K-shell ceilings by $+30\text{--}40\%$ across $1800\text{--}1895\text{ eV}$, and (ii) directly inside the plotted PrismSPECT window at $1680\text{ eV}$, Zhou et al.'s Fig. S2 Eq. (S3) orange dashed ramp adds $\approx +937\text{--}958\text{ cm}^2\text{ g}^{-1}$ to Mg ($+617\text{--}630\text{ cm}^2\text{ g}^{-1}$ using Eq. S5's $\eta = 0.658$, while Fig. 5b directly plots `+577 cm^2/g`, an effective scaling of $\approx 0.60$) even though their own solid Mg curve ($1126\text{ cm}^2\text{ g}^{-1}$) lies below PrismSPECT ($1711\text{ cm}^2\text{ g}^{-1}$).

### Part 3: Vector-Data, Full-L-Shell, Slope, and Optical-Depth Audit of Z-Machine Cr, Fe, and Ni

All vector polyline vertices from Zhou et al. (`arXiv:2607.21238`) PDF Figures 4(c) and 5(a–c) (plotting Nagayama et al. 2019 Cr and Ni, Bailey et al. 2015 Fe, OP, and Zhou et al.'s `SC`, `SC+Scr`, `CI+Scr`, and `+Mg` spectra) are embedded losslessly in [verify.py](verify.py). Four quantitative results follow:

1. **Above-threshold Fe screening transfer & decomposition (Fig. 4c, retaining Zhou et al.'s Mg ramp):** Zhou et al. Fig. 4(c) plots the **total Fe plasma opacity** (full LTE charge-state mixture at $n_e = 3.1\times 10^{22}\text{ cm}^{-3}$, not $\mathrm{Fe}^{16+}$ alone), and its `CI+Scr` curve matches Fig. 5(b)'s `noMg` Fe curve to $< 0.1\%$ across $1400\text{--}1780\text{ eV}$ (`3337/2836/2272` vs `3337/2834/2272 cm^2 g^-1`). Evaluating `(SC+Scr)/SC` at $1500, 1600, 1750, 1780\text{ eV}$—$200\text{--}520\text{ eV}$ above the L-shell edges of $\mathrm{Fe}^{16+}\text{--}\mathrm{Fe}^{19+}$—gives $1.1391, 1.1542, 1.1596, 1.1585$, showing that the fixed-$\varepsilon$ screening factor propagated directly into their final plasma opacity curves. Because our baseline-independent Mg continuum ceiling applies only at $E \ge 1800\text{ eV}$, we do **not** subtract Zhou et al.'s Mg linear-ramp term (`+37.0, +337.8, +786.0 cm^2/g` at $1500, 1600, 1750\text{ eV}$) from their Fig. 5(b) spectrum. Removing **only** `/r_scr` from the Fe-only component (`Fe_only = 3337.0, 2834.2, 2272.0 cm^2/g` $\to$ `Fe/Scr = 2929.6, 2455.6, 1959.2 cm^2/g`) while keeping Zhou et al.'s Mg term yields **$2967\text{ cm}^2\text{ g}^{-1}$ ($69.8\%$ of Expt $4249$)** at $1500\text{ eV}$, **$2793\text{ cm}^2\text{ g}^{-1}$ ($69.6\%$ of Expt $4012$)** at $1600\text{ eV}$, and **$1959 + 786 = 2745\text{ cm}^2\text{ g}^{-1}$ ($68.8\%$ of Expt $3993$)** at $1750\text{ eV}$—a persistent $\approx 30\text{--}31\%$ shortfall even if both CI and the Mg ramp are retained. Conditionally also dividing the Fe-only part by Fig. 4(c) `CI/Scr` (`1.0751, 1.0642, 1.0678`) while still retaining the Mg term yields $2762$ ($65.0\%$), $2645$ ($65.9\%$), and **$1835 + 786 = 2621\text{ cm}^2\text{ g}^{-1}$ ($65.6\%$ of Expt)** at $1750\text{ eV}$. (The de-screened Fe-only component itself at $1750\text{ eV}$, $1959\text{ cm}^2\text{ g}^{-1}$, sits below the $2157\text{ cm}^2\text{ g}^{-1}$ full-L-shell $\mathrm{Fe}^{16+}$ ceiling.)
2. **Full-L-shell atomic ceiling:** Direct $2s^2 2p^6$ photoionization of Ne-like $\mathrm{Fe}^{16+}$ gives $3222, 2726, 2157\text{ cm}^2\text{ g}^{-1}$ at $1500, 1600, 1750\text{ eV}$ ($p = 2.60$); Bailey et al. ($4249, 4012, 3993\text{ cm}^2\text{ g}^{-1}$) exceeds this 8-L-electron ceiling by $+31.9\%$ to $+85.1\%$.
3. **Cross-elemental integrated oscillator strength $f_{\rm win}$:** Using endpoint-interpolated trapezoidal integration over `[900, 1750] eV` (Cr), `[980, 1650] eV` (Fe), and `[1150, 1760] eV` (Ni), Zhou et al.'s model boosts Ni from $1.477$ (OP) to $2.145$, overshooting Nagayama et al.'s measured Ni ($1.563$) by **$+37.2\%$** ($+35.2\%$ at $1500\text{ eV}$: $3732$ vs $2760\text{ cm}^2\text{ g}^{-1}$).
4. **Slopes and optical-depth scaling:** Log-log fits over $1480\text{--}1750\text{ eV}$ yield $p_{\rm Fe,Expt} = 0.70$ vs $p_{\rm Fe,OP} = 2.19$ ($1480\text{--}1650\text{ eV}$) and $p_{\rm Cr,Expt} = 2.05$ vs $p_{\rm Cr,OP} = 2.87$. Using $\Sigma_{\rm Fe} = 8.587\times 10^{-5}\text{ g cm}^{-2}$ and Nagayama et al.'s thicker Cr target ($\Sigma_{\rm Cr} \approx 2.590\times 10^{-4}\text{ g cm}^{-2}$), the optical-depth residuals $\Delta\tau = \Sigma(\kappa_{\rm Expt}-\kappa_{\rm OP})$ at $1500, 1600, 1750\text{ eV}$ are $\Delta\tau_{\rm Fe} = 0.1441, 0.1525, 0.1847$ versus $\Delta\tau_{\rm Cr} = 0.0179, 0.0552, 0.0806$ (ratio narrowing from $8.06\times$ to $2.29\times$ at $1750\text{ eV}$).

### Part 4: Relativistic Pauli-Corrected TRK Budgets & Two-Multiplier Convex KKT Solar-BCZ Bounds

#### 4.1 Pauli-Blocking Correction to the Exact L+M Oscillator-Strength Sum Rule
By the exact Thomas–Reiche–Kuhn (TRK) sum rule for an ion with $N_K = 2$ closed $1s$ electrons and $N_{LM}$ bound electrons in shells $n \ge 2$, the sum of *signed* dipole oscillator strengths from every occupied orbital $i \in \{L, M, \dots\}$ equals $N_{LM}$:
$$\sum_{i \in LM} \sum_{f > i} f_{i\to f}^{\rm up} + \sum_{i \in LM} f_{i \to 1s}^{\rm down} = N_{LM},$$
where $f_{2p \to 1s} = -\frac{1}{3} f_{1s\to 2p} < 0$ is Pauli-blocked by the filled $1s^2$ core (and similarly $f_{3p\to 1s} = -\frac{1}{3} f_{1s\to 3p}$). Because downward $2p\to 1s$ transitions are absent from the positive absorption spectrum, the **true upward absorption budget** below the K-edge ($7.1\text{ keV}$, $u \ge 37.8$, where $W_R(u) < 10^{-11}$) is strictly larger than $N_{LM}$:
$$S_{LM}^{\rm up} = N_{LM} + \frac{\bar{n}_{2p}}{3}\,f_{1s\to 2p} + \frac{\bar{n}_{3p}}{3}\,f_{1s\to 3p} \equiv N_{LM} + \Delta_{\rm Pauli}.$$
Solving the radial Dirac equation (RK4 shooting, verified on hydrogenic $Z=26$ $1s_{1/2}$ to $0.125\text{ eV}$ out of $9281.745\text{ eV}$, $1.3\times 10^{-5}$ rel.) in self-consistent potentials for $\mathrm{Fe}^{16+}\text{--}\mathrm{Fe}^{20+}$ yields $|f_{2p\to 1s}|_{\rm Dirac} = 0.10463\text{--}0.11634$ per $2p$ electron (relativistic contraction reduces $f_{12}$ by $1.4\text{--}1.5\%$ relative to non-relativistic values). Applying Pain & Benredjem (2025) Table 1 BCZ populations ($\bar{n}_{2p} = 4.328, \bar{n}_{3p} = 0.1468, N_{LM} = 6.998$) gives $S_{LM}^{\rm up} = 7.473$ ($+6.79\%$); `#10083`'s reference ($N_{LM}=7.50, \bar{n}_{2p}=5.0, \bar{n}_{3p}=0.15$) gives $S_{LM}^{\rm up} = 8.041$ ($+7.21\%$); Ne-like $\mathrm{Fe}^{16+}$ gives $S_{LM}^{\rm up} = 8.628$ ($+7.85\%$).

#### 4.2 Two-Multiplier Convex KKT Frontier (Pauli-TRK + Cold-Fe Ceiling + NIF Burn-Through)
At the solar BCZ ($T = 187.9\text{ eV}, \rho = 0.187\text{ g cm}^{-3}, u = \hbar\omega/k_B T$, stimulated-emission factor $s(u) = 1 - e^{-u}$, Rosseland weight $W_R(u) = \frac{15}{4\pi^4}\frac{u^4 e^{-u}}{(1-e^{-u})^2}$), maximizing the solar-mixture Rosseland mean $\kappa_R[\kappa_f]$ over all non-negative Fe absorption profiles $\kappa_f(u)$ is equivalent to the strictly convex minimization problem
$$\min_{\kappa_f(u)} \int_0^{u_{\max}} \frac{W_R(u)}{\kappa_0(u) + X_{\rm Fe}\,s(u)\,\kappa_f(u)}\,du$$
subject to:
1. **Pauli-TRK sum rule:** $\int_0^{u_{\max}} \kappa_f(u)\,du \le S_{\rm budget} = S_{LM}^{\rm up}\,K_{\rm Fe}/T_{\rm eV}$;
2. **Cold-Fe high-energy ceiling:** $0 \le \kappa_f(u) \le \kappa_{\max}(u)$, with $\kappa_{\max}(u) = 3450\,(1500/E_{\rm eV})^{2.55}\text{ cm}^2\text{ g}^{-1}$ for $E \ge 1400\text{ eV}$ (matching the Henke cold-Fe curve in Pain et al. 2017 Fig. 23 to $< 1\%$ across $7\text{--}10\,\text{\AA}$);
3. **Hoarty et al. (2023) NIF pure-Fe burn-through constraint:** $\kappa_{R,\rm Fe}[\kappa_f] \ge (1-\delta_{\rm NIF})\,\kappa_{R,\rm Fe}^0$, i.e.,
$$\int_0^{u_{\max}} \frac{W_R(u)}{\kappa_{\rm Fe,bg}(u) + s(u)\,\kappa_f(u)}\,du \le \frac{\int W_R\,du}{(1-\delta_{\rm NIF})\,\kappa_{R,\rm Fe}^0}.$$

By strict convexity and Slater's condition, the KKT stationarity conditions are necessary and sufficient for the unique global optimum: with dual multipliers $\lambda > 0$ (TRK) and $\mu \ge 0$ (NIF), $\kappa_f^*(u)$ is determined pointwise by
$$F_u(\kappa_f) \equiv W_R(u)\,s(u)\!\left[\frac{X_{\rm Fe}}{\big(\kappa_0(u) + X_{\rm Fe} s(u)\kappa_f\big)^2} + \frac{\mu}{\big(\kappa_{\rm Fe,bg}(u) + s(u)\kappa_f\big)^2}\right] = \lambda,$$
projected onto $[0, \kappa_{\max}(u)]$, reducing as $\kappa_0 \to 0, \mu = 0$ to the stimulated-emission Bernstein–Dyson (2003) identity (verified to $1.03\times 10^{-7}$ relative error). Nested bisection certifies global optimality via both pointwise KKT stationarity/complementary-slackness checks ($< 10^{-9}$) and the discretized primal-dual gap $|\mathcal{P}-\mathcal{D}|/\mathcal{P} \le 4.85\times 10^{-10}$ across all cases.

Calibrating the 10-element background and OP-anchored Fe spectrum simultaneously to Buldgen et al. (2025) (`17.03` AGSS09 OPAS21 / `17.13` AAG21 OPAL) and Krief et al. (2016) Table 1 (`24.90%` Fe share; $\alpha_{\rm bg} = 1.079$ AGSS09, $0.994$ AAG21):
- Unconstrained Pauli-TRK water-filling reaches $+29.94\% / +30.27\%$ (Pain+25) and $+33.29\% / +33.64\%$ (Ref `#10083`), but slashes pure-Fe NIF opacity by $-98.9\%$.
- Imposing *both* the cold-Fe ceiling and NIF burn-through ($\delta_{\rm NIF} = 10\%$ or $5\%$) retains $+28.06\% / +28.60\%$ (Pain+25) and $+31.06\% / +31.63\%$ (Ref `#10083`), because the pure-Fe NIF constraint requires only a small fraction of oscillator strength below $500\text{ eV}$ while leaving the bulk of $S_{LM}^{\rm up}$ free to fill solar-mixture inter-UTA valleys at $350\text{--}800\text{ eV}$.
- Directly inserting Bailey et al.'s measured $980\text{--}1765\text{ eV}$ excess raises solar-BCZ $\kappa_R$ by $+5.71\% / +5.58\%$ uncompensated, and enforcing Pauli-TRK via sub-L compensation collapses the solar-BCZ shift to **$+3.24\% / +3.03\%$** while crashing pure-Fe NIF burn-through by **$-25.82\%$** ($+2.75\% / +2.55\%$ and $-21.61\%$ on the $31.9\%$ Fe-share sensitivity baseline).

## Verification

The standalone verification script [verify.py](verify.py) uses only Python 3 stdlib, `numpy`, and `scipy` (no network calls, no external file reads; all lossless vector spectra from Zhou et al. Figs. 3, 4c, and 5a–c, tick-calibrated Fig. S2 traces, and published benchmark tables are embedded directly with provenance). It asserts every benchmark, convergence tolerance, and quantitative claim:
- **Analytic benchmarks:** H-like $Z=26$ $2p$ energy error $< 10^{-5}\text{ eV}$ (`5.96e-08 eV`), Stobbe $2p$ max rel. err. $< 2\times 10^{-4}$ (`9.35e-06`), L/V gauge diff. $< 2\times 10^{-4}$ (`3.35e-08`); H-like $Z=12$ $1s$ energy error $< 10^{-5}\text{ eV}$ (`7.19e-08 eV`), Stobbe $1s$ err. $< 2\times 10^{-5}$ (`8.99e-06`), L/V gauge diff. $< 10^{-8}$ (`1.16e-09`), K-shell TRK `0.99410`; Dirac $Z=26$ $1s_{1/2}$ error `< 0.25 eV` (`0.125 eV`); Bernstein–Dyson stimulated-emission limit `< 1e-6` (`1.03e-07`).
- **Convergence & invariance checks:** Part 1 one-orbital bound$+$continuum closure `1.000000` in both gauges ($r_{\rm cut} = 14.65\text{--}24.95\,a_0 \gg r_{\rm tp}(8p)$), 4-basis velocity-gauge convergence across $n\le 3\to 4\to 6$ (`2.73% -> 0.83% -> 0.63%` spread for $2p^5 3p\;{}^1S_0$ and `2.68% -> 1.14% -> 0.41%` for $2s^2 2p^6$ at $1460\text{ eV}$; `0.25%` between `BasisA` and `BasisC` at $n\le 8$), `BasisA_HF` Brillouin check `1.36e-11 Ha`, 3-basis `n<=4 + 2p2h` spread `0.76%`, 3-basis balanced thermal LTE spread `1.05%`, bound-grid convergence $N = 1800 \to 2400 \to 3000$ (`< 1e-5` in both gauges), and $n\le 8$ continuum-grid convergence $N_c = 5400 \to 7200 \to 9600$ at $1600$ & $2000\text{ eV}$ (`< 1e-4` rel. change); Part 2 3D HNC residual `8.85e-10`, fine $N=4000$ cold-$\mathrm{Mg}^0$ grid, and higher-Lyman ($n=6\text{--}15$) / excited He-like completeness checks; Part 3 Fig. 4c `CI+Scr` vs Fig. 5b `noMg` total-Fe-plasma agreement (`max rel = 0.06% < 0.2%`); Part 4 frequency-grid $N_u = 1200 \to 2400 \to 4800$ (`+30.3326% -> +30.2683% -> +30.3140%`, change $< 0.05$ percentage points), pointwise KKT interior stationarity and boundary complementary slackness (`< 1e-9`), and convex KKT primal-dual optimality gaps `2.86e-14` to `4.85e-10`.

Executed with warnings elevated to errors (`python3 -W error::RuntimeWarning verify.py`), exit code `0`, runtime `123.6s`. Verbatim output:

```text
==============================================================================
PART 1: NON-RELATIVISTIC DIRECT-PI CI AUDIT & BOUND-CONTINUUM GAUGE THEOREM
==============================================================================
[Benchmark] H-like Z=26 2p: E=-2299.362138 eV (err=5.96e-08 eV)
[Benchmark] Stobbe 2p max rel err=9.35e-06 | L/V gauge max rel diff=3.35e-08

[Zhou+26 Fig. 3 Vector Direct-PI Reference (arXiv:2607.21238 figure3.pdf)]:
  2s2_2p6   CI/SC: @1280: 3.675->3.615 (0.9835) | @1460: 3.260->3.315 (1.0170) | @1600: 2.533->2.565 (1.0125) | @1800: 1.847->1.865 (1.0099) | @2000: 1.418->1.431 (1.0091)
  2p5_3p    CI/SC: @1460: 3.256->3.761 (1.1551) | @1600: 2.513->2.815 (1.1202) | @1800: 1.827->2.006 (1.0981) | @2000: 1.379->1.493 (1.0826)
  Note: Zhou+26 2p5_3p CI exceeds 2s2_2p6 CI by +13.4% at 1460 eV!

[1A: Exact One-Orbital Bound-vs-Continuum Completeness (P_2p^(B) expanded in V_A np, n=2..8)]:
  Bound norm^2 (n<=8) = 0.999931 | Omitted continuum norm^2 = 6.868e-05 (0.0069%)
  eps= 5.0 Ha (hw=1453 eV, r_cut=24.95 a0): n<=2: L=0.9139,V=0.9387 | n<=4: L=1.0205,V=0.9801 | n<=6: L=1.0605,V=0.9876 | n<=8: L=1.0815,V=0.9905
    Continuum remainder: dML/ML=-4.00%, dMV/MV=+0.47% | Closure L=1.000000, V=1.000000
  eps=10.0 Ha (hw=1589 eV, r_cut=22.85 a0): n<=2: L=0.8991,V=0.9344 | n<=4: L=0.9841,V=0.9733 | n<=6: L=1.0084,V=0.9797 | n<=8: L=1.0193,V=0.9820
    Continuum remainder: dML/ML=-0.96%, dMV/MV=+0.90% | Closure L=1.000000, V=1.000000
  eps=25.0 Ha (hw=1997 eV, r_cut=14.65 a0): n<=2: L=0.8782,V=0.9297 | n<=4: L=0.9352,V=0.9643 | n<=6: L=0.9467,V=0.9693 | n<=8: L=0.9510,V=0.9711
    Continuum remainder: dML/ML=+2.48%, dMV/MV=+1.46% | Closure L=1.000000, V=1.000000

[1B: 4-Basis Balanced Initial+Final Singles CI (n<=3, common V_cont=V_B)]:
  BasisA_2p6    (ni= 37, dE=786.62 eV):
    2p6  [LEN]: @1460: 2.665->2.699 (1.0128) | @1600: 2.096->2.118 (1.0104) | @1800: 1.540->1.553 (1.0085) | @2000: 1.164->1.172 (1.0070)
    2p6  [VEL]: @1460: 2.865->2.877 (1.0042) | @1600: 2.262->2.271 (1.0041) | @1800: 1.666->1.673 (1.0040) | @2000: 1.264->1.269 (1.0040)
    2p53p[LEN]: @1460: 2.683->2.828 (1.0541) | @1600: 2.090->2.185 (1.0451) | @1800: 1.517->1.576 (1.0383) | @2000: 1.147->1.185 (1.0331)
    2p53p[VEL]: @1460: 2.693->2.761 (1.0252) | @1600: 2.122->2.174 (1.0245) | @1800: 1.560->1.598 (1.0240) | @2000: 1.185->1.213 (1.0233)
  BasisB_2p5    (ni= 37, dE=789.01 eV):
    2p6  [LEN]: @1460: 2.809->2.650 (0.9432) | @1600: 2.246->2.134 (0.9504) | @1800: 1.676->1.604 (0.9570) | @2000: 1.279->1.230 (0.9619)
    2p6  [VEL]: @1460: 3.018->2.934 (0.9720) | @1600: 2.393->2.329 (0.9731) | @1800: 1.770->1.724 (0.9743) | @2000: 1.345->1.311 (0.9752)
    2p53p[LEN]: @1460: 2.816->2.743 (0.9741) | @1600: 2.234->2.184 (0.9777) | @1800: 1.654->1.624 (0.9821) | @2000: 1.263->1.243 (0.9840)
    2p53p[VEL]: @1460: 2.840->2.819 (0.9928) | @1600: 2.249->2.235 (0.9937) | @1800: 1.662->1.653 (0.9949) | @2000: 1.265->1.259 (0.9954)
  BasisC_2p53p  (ni= 37, dE=786.24 eV):
    2p6  [LEN]: @1460: 2.740->2.641 (0.9637) | @1600: 2.185->2.117 (0.9687) | @1800: 1.630->1.587 (0.9733) | @2000: 1.245->1.216 (0.9765)
    2p6  [VEL]: @1460: 2.981->2.927 (0.9820) | @1600: 2.364->2.323 (0.9828) | @1800: 1.749->1.720 (0.9837) | @2000: 1.330->1.309 (0.9844)
    2p53p[LEN]: @1460: 2.747->2.738 (0.9967) | @1600: 2.172->2.166 (0.9972) | @1800: 1.604->1.602 (0.9985) | @2000: 1.226->1.225 (0.9985)
    2p53p[VEL]: @1460: 2.800->2.806 (1.0022) | @1600: 2.217->2.223 (1.0027) | @1800: 1.638->1.644 (1.0034) | @2000: 1.248->1.253 (1.0037)
  BasisD_2p43p  (ni= 37, dE=790.18 eV):
    2p6  [LEN]: @1460: 2.831->2.560 (0.9046) | @1600: 2.285->2.095 (0.9168) | @1800: 1.725->1.601 (0.9282) | @2000: 1.327->1.243 (0.9366)
    2p6  [VEL]: @1460: 3.097->2.954 (0.9538) | @1600: 2.466->2.356 (0.9554) | @1800: 1.832->1.753 (0.9572) | @2000: 1.396->1.338 (0.9588)
    2p53p[LEN]: @1460: 2.830->2.633 (0.9302) | @1600: 2.269->2.132 (0.9398) | @1800: 1.701->1.615 (0.9496) | @2000: 1.310->1.251 (0.9555)
    2p53p[VEL]: @1460: 2.912->2.836 (0.9739) | @1600: 2.317->2.260 (0.9756) | @1800: 1.720->1.681 (0.9774) | @2000: 1.313->1.285 (0.9787)
  --> 4-Basis Spread @1460 eV: 2p53p [LEN]=7.42% vs [VEL]=2.73% (@1600: 3.95%) | 2p6 [VEL]=2.68%

[1B: 4-Basis Balanced Initial+Final Singles CI (n<=4, common V_cont=V_B)]:
  BasisA_2p6    (ni=101, dE=786.02 eV):
    2p6  [LEN]: @1460: 2.665->2.716 (1.0190) | @1600: 2.096->2.127 (1.0146) | @1800: 1.540->1.557 (1.0114) | @2000: 1.164->1.175 (1.0092)
    2p6  [VEL]: @1460: 2.865->2.880 (1.0052) | @1600: 2.262->2.273 (1.0049) | @1800: 1.666->1.674 (1.0048) | @2000: 1.264->1.270 (1.0047)
    2p53p[LEN]: @1460: 2.683->2.904 (1.0823) | @1600: 2.090->2.236 (1.0699) | @1800: 1.517->1.604 (1.0571) | @2000: 1.147->1.202 (1.0478)
    2p53p[VEL]: @1460: 2.693->2.768 (1.0276) | @1600: 2.122->2.187 (1.0304) | @1800: 1.560->1.607 (1.0300) | @2000: 1.185->1.219 (1.0287)
  BasisB_2p5    (ni=101, dE=786.97 eV):
    2p6  [LEN]: @1460: 2.809->2.576 (0.9170) | @1600: 2.246->2.089 (0.9303) | @1800: 1.676->1.579 (0.9417) | @2000: 1.279->1.214 (0.9493)
    2p6  [VEL]: @1460: 3.018->2.910 (0.9641) | @1600: 2.393->2.312 (0.9658) | @1800: 1.770->1.712 (0.9676) | @2000: 1.345->1.303 (0.9690)
    2p53p[LEN]: @1460: 2.816->2.705 (0.9609) | @1600: 2.234->2.179 (0.9753) | @1800: 1.654->1.622 (0.9812) | @2000: 1.263->1.242 (0.9834)
    2p53p[VEL]: @1460: 2.840->2.791 (0.9827) | @1600: 2.249->2.226 (0.9896) | @1800: 1.662->1.648 (0.9917) | @2000: 1.265->1.255 (0.9922)
  BasisC_2p53p  (ni=101, dE=785.69 eV):
    2p6  [LEN]: @1460: 2.740->2.584 (0.9432) | @1600: 2.185->2.083 (0.9533) | @1800: 1.630->1.568 (0.9618) | @2000: 1.245->1.204 (0.9672)
    2p6  [VEL]: @1460: 2.981->2.908 (0.9757) | @1600: 2.364->2.310 (0.9771) | @1800: 1.749->1.711 (0.9785) | @2000: 1.330->1.303 (0.9796)
    2p53p[LEN]: @1460: 2.747->2.724 (0.9915) | @1600: 2.172->2.170 (0.9991) | @1800: 1.604->1.606 (1.0009) | @2000: 1.226->1.227 (1.0004)
    2p53p[VEL]: @1460: 2.800->2.787 (0.9955) | @1600: 2.217->2.220 (1.0010) | @1800: 1.638->1.642 (1.0025) | @2000: 1.248->1.251 (1.0026)
  BasisD_2p43p  (ni=101, dE=786.77 eV):
    2p6  [LEN]: @1460: 2.831->2.432 (0.8591) | @1600: 2.285->2.014 (0.8816) | @1800: 1.725->1.555 (0.9012) | @2000: 1.327->1.214 (0.9147)
    2p6  [VEL]: @1460: 3.097->2.913 (0.9404) | @1600: 2.466->2.326 (0.9431) | @1800: 1.832->1.733 (0.9459) | @2000: 1.396->1.324 (0.9482)
    2p53p[LEN]: @1460: 2.830->2.532 (0.8947) | @1600: 2.269->2.093 (0.9224) | @1800: 1.701->1.594 (0.9373) | @2000: 1.310->1.239 (0.9459)
    2p53p[VEL]: @1460: 2.912->2.786 (0.9567) | @1600: 2.317->2.237 (0.9656) | @1800: 1.720->1.666 (0.9689) | @2000: 1.313->1.274 (0.9704)
  --> 4-Basis Spread @1460 eV: 2p53p [LEN]=14.67% vs [VEL]=0.83% (@1600: 2.31%) | 2p6 [VEL]=1.14%

[1B: 4-Basis Balanced Initial+Final Singles CI (n<=6, common V_cont=V_B)]:
  BasisA_2p6    (ni=229, dE=785.74 eV):
    2p6  [LEN]: @1460: 2.665->2.734 (1.0258) | @1600: 2.096->2.135 (1.0184) | @1800: 1.540->1.561 (1.0136) | @2000: 1.164->1.176 (1.0108)
    2p6  [VEL]: @1460: 2.865->2.882 (1.0059) | @1600: 2.262->2.274 (1.0055) | @1800: 1.666->1.675 (1.0053) | @2000: 1.264->1.270 (1.0051)
    2p53p[LEN]: @1460: 2.683->3.013 (1.1231) | @1600: 2.090->2.282 (1.0919) | @1800: 1.517->1.626 (1.0719) | @2000: 1.147->1.215 (1.0587)
    2p53p[VEL]: @1460: 2.693->2.780 (1.0322) | @1600: 2.122->2.195 (1.0341) | @1800: 1.560->1.613 (1.0340) | @2000: 1.185->1.223 (1.0323)
  BasisB_2p5    (ni=229, dE=786.34 eV):
    2p6  [LEN]: @1460: 2.809->2.497 (0.8889) | @1600: 2.246->2.047 (0.9117) | @1800: 1.676->1.557 (0.9289) | @2000: 1.279->1.201 (0.9395)
    2p6  [VEL]: @1460: 3.018->2.892 (0.9582) | @1600: 2.393->2.299 (0.9606) | @1800: 1.770->1.704 (0.9630) | @2000: 1.345->1.297 (0.9649)
    2p53p[LEN]: @1460: 2.816->2.675 (0.9501) | @1600: 2.234->2.161 (0.9674) | @1800: 1.654->1.617 (0.9776) | @2000: 1.263->1.238 (0.9807)
    2p53p[VEL]: @1460: 2.840->2.780 (0.9791) | @1600: 2.249->2.217 (0.9858) | @1800: 1.662->1.644 (0.9893) | @2000: 1.265->1.252 (0.9901)
  BasisC_2p53p  (ni=229, dE=785.53 eV):
    2p6  [LEN]: @1460: 2.740->2.519 (0.9195) | @1600: 2.185->2.049 (0.9378) | @1800: 1.630->1.551 (0.9514) | @2000: 1.245->1.195 (0.9593)
    2p6  [VEL]: @1460: 2.981->2.893 (0.9707) | @1600: 2.364->2.299 (0.9728) | @1800: 1.749->1.705 (0.9747) | @2000: 1.330->1.298 (0.9761)
    2p53p[LEN]: @1460: 2.747->2.717 (0.9890) | @1600: 2.172->2.165 (0.9966) | @1800: 1.604->1.605 (1.0006) | @2000: 1.226->1.227 (1.0002)
    2p53p[VEL]: @1460: 2.800->2.781 (0.9933) | @1600: 2.217->2.215 (0.9988) | @1800: 1.638->1.641 (1.0015) | @2000: 1.248->1.250 (1.0017)
  BasisD_2p43p  (ni=229, dE=785.97 eV):
    2p6  [LEN]: @1460: 2.831->2.299 (0.8121) | @1600: 2.285->1.941 (0.8496) | @1800: 1.725->1.516 (0.8790) | @2000: 1.327->1.191 (0.8977)
    2p6  [VEL]: @1460: 3.097->2.882 (0.9304) | @1600: 2.466->2.304 (0.9344) | @1800: 1.832->1.719 (0.9383) | @2000: 1.396->1.314 (0.9413)
    2p53p[LEN]: @1460: 2.830->2.432 (0.8591) | @1600: 2.269->2.039 (0.8987) | @1800: 1.701->1.571 (0.9236) | @2000: 1.310->1.225 (0.9353)
    2p53p[VEL]: @1460: 2.912->2.763 (0.9489) | @1600: 2.317->2.219 (0.9577) | @1800: 1.720->1.656 (0.9630) | @2000: 1.313->1.267 (0.9651)
  --> 4-Basis Spread @1460 eV: 2p53p [LEN]=23.93% vs [VEL]=0.63% (@1600: 1.10%) | 2p6 [VEL]=0.41%

[1B-ext: n<=8 Balanced Singles CI (BasisA_2p6 vs BasisC_2p53p) & FAC-like V_cont=V_basis (n<=6)]:
  BasisA_2p6    (n<=8, ni=357):
    2p53p[LEN]: @1460: 2.683->3.084 (1.1496) | @1600: 2.090->2.304 (1.1024) | @1800: 1.517->1.635 (1.0777) | @2000: 1.147->1.220 (1.0630)
    2p53p[VEL]: @1460: 2.693->2.786 (1.0344) | @1600: 2.122->2.198 (1.0356) | @1800: 1.560->1.615 (1.0354) | @2000: 1.185->1.225 (1.0336)
  BasisC_2p53p  (n<=8, ni=357):
    2p53p[LEN]: @1460: 2.747->2.715 (0.9883) | @1600: 2.172->2.162 (0.9953) | @1800: 1.604->1.604 (1.0001) | @2000: 1.226->1.226 (1.0000)
    2p53p[VEL]: @1460: 2.800->2.779 (0.9926) | @1600: 2.217->2.213 (0.9981) | @1800: 1.638->1.640 (1.0011) | @2000: 1.248->1.250 (1.0013)
  FAC-like BasisA_2p6    (V_cont=V_basis, n<=6):
    2p6  [LEN]: @1460: 3.330->3.400 (1.0210) | @1600: 2.624->2.664 (1.0153) | @1800: 1.923->1.946 (1.0117) | @2000: 1.445->1.459 (1.0094)
    2p6  [VEL]: @1460: 3.126->3.143 (1.0054) | @1600: 2.472->2.485 (1.0051) | @1800: 1.819->1.829 (1.0050) | @2000: 1.376->1.383 (1.0049)
    2p53p[LEN]: @1460: 3.332->3.684 (1.1059) | @1600: 2.604->2.819 (1.0826) | @1800: 1.889->2.016 (1.0669) | @2000: 1.422->1.502 (1.0558)
    2p53p[VEL]: @1460: 2.928->3.019 (1.0310) | @1600: 2.313->2.391 (1.0335) | @1800: 1.701->1.758 (1.0337) | @2000: 1.289->1.331 (1.0322)
  FAC-like BasisC_2p53p  (V_cont=V_basis, n<=6):
    2p6  [LEN]: @1460: 3.139->2.897 (0.9229) | @1600: 2.484->2.333 (0.9392) | @1800: 1.833->1.744 (0.9515) | @2000: 1.385->1.328 (0.9588)
    2p6  [VEL]: @1460: 3.159->3.067 (0.9709) | @1600: 2.495->2.427 (0.9727) | @1800: 1.835->1.788 (0.9746) | @2000: 1.388->1.355 (0.9759)
    2p53p[LEN]: @1460: 3.150->3.111 (0.9876) | @1600: 2.474->2.464 (0.9957) | @1800: 1.808->1.808 (1.0000) | @2000: 1.368->1.368 (0.9997)
    2p53p[VEL]: @1460: 2.968->2.946 (0.9929) | @1600: 2.341->2.337 (0.9986) | @1800: 1.720->1.722 (1.0013) | @2000: 1.303->1.305 (1.0016)

[1C: Exact Roothaan-Hall HF Control (BasisA_HF) & Balanced Singles+Doubles (2p2h, 3d, n<=4)]:
  [Brillouin Check BasisA_HF (n<=6)]: max |<2s^2 2p^6 | H | 1p1h>| = 1.36e-11 Ha
  BasisA_HF (n<=6 singles) 2p6 [LEN]: @1460: 2.764->2.734 (0.9891) | @1600: 2.156->2.135 (0.9902) | @1800: 1.574->1.561 (0.9914) | @2000: 1.186->1.176 (0.9919)
  BasisA_HF (n<=6 singles) 2p6 [VEL]: @1460: 2.899->2.882 (0.9941) | @1600: 2.287->2.274 (0.9943) | @1800: 1.684->1.675 (0.9946) | @2000: 1.277->1.270 (0.9948)
  BasisA_HF     (n<=4 + 2p2h doubles, ni=259):
    2p6  [VEL]: @1460: 2.899->2.882 (0.9941) | @1600: 2.287->2.274 (0.9943) | @1800: 1.684->1.675 (0.9946) | @2000: 1.277->1.270 (0.9947)
    2p53p[LEN]: @1460: 2.809->2.916 (1.0381) | @1600: 2.161->2.244 (1.0384) | @1800: 1.557->1.608 (1.0323) | @2000: 1.173->1.204 (1.0265)
    2p53p[VEL]: @1460: 2.727->2.763 (1.0131) | @1600: 2.147->2.187 (1.0188) | @1800: 1.577->1.607 (1.0190) | @2000: 1.197->1.219 (1.0181)
  BasisB_2p5    (n<=4 + 2p2h doubles, ni=259):
    2p6  [VEL]: @1460: 3.018->2.907 (0.9632) | @1600: 2.393->2.310 (0.9650) | @1800: 1.770->1.711 (0.9667) | @2000: 1.345->1.302 (0.9682)
    2p53p[LEN]: @1460: 2.816->2.699 (0.9586) | @1600: 2.234->2.181 (0.9761) | @1800: 1.654->1.624 (0.9818) | @2000: 1.263->1.242 (0.9838)
    2p53p[VEL]: @1460: 2.840->2.784 (0.9802) | @1600: 2.250->2.226 (0.9897) | @1800: 1.662->1.648 (0.9917) | @2000: 1.265->1.255 (0.9922)
  BasisC_2p53p  (n<=4 + 2p2h doubles, ni=259):
    2p6  [VEL]: @1460: 2.981->2.906 (0.9750) | @1600: 2.364->2.308 (0.9763) | @1800: 1.749->1.710 (0.9777) | @2000: 1.330->1.302 (0.9788)
    2p53p[LEN]: @1460: 2.747->2.717 (0.9890) | @1600: 2.173->2.172 (0.9999) | @1800: 1.605->1.607 (1.0015) | @2000: 1.226->1.227 (1.0008)
    2p53p[VEL]: @1460: 2.800->2.780 (0.9930) | @1600: 2.217->2.220 (1.0010) | @1800: 1.638->1.643 (1.0025) | @2000: 1.248->1.251 (1.0026)
  --> 3-Basis (n<=4 + 2p2h) Spread @1460 eV [VEL] = 0.76%

[1D: Thermal LTE Average at T_e=180 eV (even+odd 2^8+2^7 3^1, n<=4, BALANCED i+f CI, V_cont=V_B)]:
  BasisA_2p6    [LEN]: @1460: 2.674->2.836 (1.0607) | @1600: 2.089->2.191 (1.0486) | @1800: 1.522->1.581 (1.0386) | @2000: 1.149->1.186 (1.0320)
  BasisA_2p6    [VEL]: @1460: 2.765->2.815 (1.0181) | @1600: 2.178->2.218 (1.0182) | @1800: 1.600->1.628 (1.0176) | @2000: 1.213->1.233 (1.0167)
  BasisB_2p5    [LEN]: @1460: 2.811->2.673 (0.9508) | @1600: 2.235->2.147 (0.9607) | @1800: 1.657->1.603 (0.9675) | @2000: 1.263->1.227 (0.9716)
  BasisB_2p5    [VEL]: @1460: 2.911->2.844 (0.9770) | @1600: 2.305->2.258 (0.9798) | @1800: 1.701->1.669 (0.9813) | @2000: 1.291->1.268 (0.9821)
  BasisC_2p53p  [LEN]: @1460: 2.743->2.683 (0.9782) | @1600: 2.175->2.138 (0.9834) | @1800: 1.610->1.589 (0.9866) | @2000: 1.229->1.214 (0.9881)
  BasisC_2p53p  [VEL]: @1460: 2.874->2.840 (0.9884) | @1600: 2.275->2.253 (0.9905) | @1800: 1.679->1.665 (0.9915) | @2000: 1.276->1.266 (0.9919)
  --> 3-Basis Thermal LTE Spread @1460 eV [VEL] = 1.05%

[1E: Closed-L Fe15+ vs Open-L Fe16+/Fe17+ 2p-Orbital Contraction & Sudden Overlap]:
  Fe15+ (closed 2p^6: 3s->3p)   : dI_2p= -1.15 eV | |<3p_g|2p_exc>|=0.00044 | d<r>_2p=+0.051%
  Fe16+ (open 2p^5 3p vs 2p^6)  : dI_2p=+45.92 eV | |<3p_g|2p_exc>|=0.01685 | d<r>_2p=-1.859%
  Fe17+ (open 2p^4 3p vs 2p^5)  : dI_2p=+46.28 eV | |<3p_g|2p_exc>|=0.01662 | d<r>_2p=-1.819%
  Non-orthogonal sudden overlap |det S_spec|^2 (2p^5 3p -> 2p^4 3p) = 0.99216 (shakeup=0.78%)

[Radial & Continuum-Cutoff Grid Convergence Check]:
  BasisC_2p53p (n<=4 balanced i+f CI, 2p5 3p ^1S0 @1600 eV, bound grid N=1800..3000):
    N=1800: [LEN]=2.17035 (CI/SC=0.99910) | [VEL]=2.21953 (CI/SC=1.00097)
    N=2400: [LEN]=2.17034 (CI/SC=0.99910) | [VEL]=2.21953 (CI/SC=1.00097)
    N=3000: [LEN]=2.17034 (CI/SC=0.99910) | [VEL]=2.21953 (CI/SC=1.00097)
  BasisA_2p6 (n<=8 balanced i+f CI, 2p5 3p ^1S0 @1600 & @2000 eV, continuum grid N_c=5400..9600, r_max=25 a0):
    N_c=5400: @1600 [LEN]=2.30760 (1.10394), [VEL]=2.19786 | @2000 [LEN]=1.22265 (1.06567), [VEL]=1.22493
    N_c=7200: @1600 [LEN]=2.30448 (1.10245), [VEL]=2.19786 | @2000 [LEN]=1.21959 (1.06299), [VEL]=1.22485
    N_c=9600: @1600 [LEN]=2.30455 (1.10249), [VEL]=2.19784 | @2000 [LEN]=1.21947 (1.06289), [VEL]=1.22486

==============================================================================
PART 2: MAGNESIUM K-SHELL CONTINUUM CEILING (E >= 1800 eV) & LYMAN-WING AUDIT
==============================================================================
[Benchmark] Mg11+ 1s: E=-1959.219810 eV (err=7.19e-08) | Stobbe err=8.99e-06 | L/V gauge=1.16e-09
[Benchmark] Mg11+ K-shell TRK: F_BB(n<=15)=0.56174 + F_BF=0.43236 = 0.99410 (exact 1.00000)
[Mg11+ Lyman Lines Above 1700 eV]: 1s->3p: 1744.59 eV (f=0.07910) | 1s->4p: 1840.00 eV (f=0.02899) | 1s->5p: 1884.16 eV (f=0.01394)
[HF Ionization] Mg10+ dSCF I=1758.16 eV (NIST 1761.81) | Mg9+ I_2s=360.62 eV (NIST 367.49) | Cold Mg0 1s=1324.3 eV (NIST 1303.0)
[Mg10+ Screening Audit at T_e=182 eV, n_e=3.1e22 cm^-3 (Gamma=1.860, HNC res=8.85e-10)]:
  Isolated: IPD= 0.00 eV | fixed-eps(40eV)=1.0000 | fixed-hw(1800)=2397.8 (1.00000)
  DH_elec : IPD=27.64 eV | fixed-eps(40eV)=1.0407 | fixed-hw(1800)=2397.3 (0.99978)
  IS      : IPD=55.84 eV | fixed-eps(40eV)=1.0850 | fixed-hw(1800)=2397.8 (0.99999)
  HNC_ASD : IPD=49.82 eV | fixed-eps(40eV)=1.0754 | fixed-hw(1800)=2397.8 (0.99999)

[1745-1760 eV Mg11+ Ly-beta Line Wing Check (f_H nom=0.057, hot/low-ne=0.113)]:
  Fig. S2 @1745 eV (Ly-beta peak): PrismSPECT=4043 | Zhou+26=5106 cm^2/g
  Lorentzian Ly-b/g/d wing @1760 eV (15.4 eV from Ly-b): nom(gam=6eV)=+88.0, hot(gam=10eV)=+233.8 cm^2/g
  --> Earlier bound-free-only 1760 eV ceiling (2615 cm^2/g) & +131.8 cm^2/g Z2624 bound WITHDRAWN; rigorous ceiling restricted to E >= 1800 eV.

[Rigorous Mg K-Shell Continuum Ceiling at E >= 1800 eV (Above 1744.6 eV Ly-beta Line)]:
  E=1800 eV: Zhou=3392 (low-ne=2986) | Hot-K=2467.6 (+37.5%) | +Wing(hot,10eV)=2510.4 (+35.1%) | ColdMg0=2507.5 (+35.3%) | LTE=2244.3
  E=1820 eV: Zhou=3298 (low-ne=2920) | Hot-K=2397.9 (+37.5%) | +Wing(hot,10eV)=2471.0 (+33.5%) | ColdMg0=2436.1 (+35.4%) | LTE=2180.9
  E=1850 eV: Zhou=3184 (low-ne=2873) | Hot-K=2298.0 (+38.6%) | +Wing(hot,10eV)=2456.9 (+29.6%) | ColdMg0=2334.6 (+36.4%) | LTE=2090.1
  E=1870 eV: Zhou=3061 (low-ne=2721) | Hot-K=2234.6 (+37.0%) | +Wing(hot,10eV)=2313.0 (+32.3%) | ColdMg0=2269.7 (+34.9%) | LTE=2032.4
  E=1895 eV: Zhou=3019 (low-ne=2740) | Hot-K=2158.6 (+39.9%) | +Wing(hot,10eV)=2233.5 (+35.2%) | ColdMg0=2192.2 (+37.7%) | LTE=1963.3
  Higher Lyman (n=6..15, E>=1908.2 eV, un-dissolved hot-corner wing): 1.5, 2.1, 4.3, 8.6, 38.4 cm^2/g | He*(1s2l exc): nom=2.3%, hot=3.2%
[PrismSPECT Baseline Scope & Withdrawal of SCO-RCG-Referenced Z2624 Bound at 1800 eV]:
  LTE_box@1800=[2094.7, 2326.3] | Hot-K=2467.6 (+hot-wing=2510.4) | ColdMg0=2507.5 cm^2/g
  Fig. S2 PrismSPECT curve ends at ~1767 eV (2410 cm^2/g; Bailey+15 ED Fig. 2d ends at 7.0 A ~ 1771 eV).
  --> Earlier SCO-RCG-referenced Z2624 Fe-shift bounds (+77.3, +105.5, +103.6, 168.0 cm^2/g) and +1032.1 cm^2/g ramp comparison at 1800 eV WITHDRAWN.
  Direct PrismSPECT comparison @1680 eV: Zhou+26 Fig. S2 ramp = +937 cm^2/g (x eta=0.658 -> +617; Fig. 5b plots +577 cm^2/g) EVEN THOUGH Zhou+26 (1126) < PrismSPECT (1711)!

==============================================================================
PART 3: DIRECT VECTOR-DATA AUDIT OF Z-MACHINE Cr, Fe, Ni (FIGS. 4c & 5a-c)
==============================================================================
[Audit 3A: Zhou+26 Fig. 4c Total-Fe-Plasma Screening Ratio (matches Fig. 5b noMg to 0.06%) & Decomposition (Mg Ramp Retained)]:
  E=1500 eV: (SC+Scr)/SC=1.1391 (CI/Scr=1.0751) | Expt=4249 | Zhou(+Mg)=3374 [Fe=3337 +Mg= 37] | Fe/Scr=2930 | Fe/Scr+Mg=2967 (69.8%) | cond_noCI+Mg=2762 (65.0%) | Full-L(8e)=3222
  E=1600 eV: (SC+Scr)/SC=1.1542 (CI/Scr=1.0642) | Expt=4012 | Zhou(+Mg)=3172 [Fe=2834 +Mg=338] | Fe/Scr=2456 | Fe/Scr+Mg=2793 (69.6%) | cond_noCI+Mg=2645 (65.9%) | Full-L(8e)=2726
  E=1750 eV: (SC+Scr)/SC=1.1596 (CI/Scr=1.0678) | Expt=3993 | Zhou(+Mg)=3058 [Fe=2272 +Mg=786] | Fe/Scr=1959 | Fe/Scr+Mg=2745 (68.8%) | cond_noCI+Mg=2621 (65.6%) | Full-L(8e)=2157
  E=1780 eV: (SC+Scr)/SC=1.1585 (CI/Scr=1.0557) [200-520 eV above all Fe16+..Fe19+ edges!]

[Audit 3B: Cross-Elemental Integrated Oscillator Strengths f_win (Endpoint-Exact)]:
  Cr [900-1750 eV]: Cr_OP=1.795 | Cr_Zhou=1.856 | Cr_Expt=1.906
  Fe [980-1650 eV]: Fe_OP=2.084 | Fe_Zhou_noMg=2.336 | Fe_Zhou_Mg=2.369 | Fe_Expt=2.929
  Ni [1150-1760 eV]: Ni_OP=1.477 | Ni_Zhou=2.145 | Ni_Expt=1.563
    --> Zhou+26 OVERSHOOTS Nagayama+19 Ni f_win by +37.2% (+45.2% vs OP); @1500 eV: 3732 vs 2760 (+35.2%)!

[Audit 3C: High-Energy Slopes p in E^-p]: Cr Expt=2.05 vs OP=2.87 | Fe Expt=0.70 vs OP=2.19, Full-L=2.60
[Audit 3D: Optical-Depth Residuals Delta_tau = Sigma*(Expt-OP), Sigma_Fe=8.587e-05, Sigma_Cr=2.590e-04 g/cm^2]:
  E=1500 eV: dk_Fe=+ 1678 (dtau_Fe=0.1441) | dk_Cr=+  69 (dtau_Cr=0.0179) | ratio dtau_Fe/Cr=8.06x
  E=1600 eV: dk_Fe=+ 1776 (dtau_Fe=0.1525) | dk_Cr=+ 213 (dtau_Cr=0.0552) | ratio dtau_Fe/Cr=2.76x
  E=1750 eV: dk_Fe=+ 2151 (dtau_Fe=0.1847) | dk_Cr=+ 311 (dtau_Cr=0.0806) | ratio dtau_Fe/Cr=2.29x

==============================================================================
PART 4: PAULI-CORRECTED TRK BUDGETS & MULTI-BENCHMARK SOLAR-BCZ BOUNDS
==============================================================================
[Dirac Benchmark] H-like Z=26 1s1/2: E=-9281.8696 eV (exact -9281.7450 eV, err=1.25e-01 eV)
[Relativistic Dirac & NR Pauli-Blocking 1s->2p Across Fe16+..Fe20+]:
  Fe16+ (2p^6): f12(NR)=0.31847, f12(Dirac)=0.31389 | |f(2p->1s)|_D=0.10463 | Pauli_2p(D)=+0.6278
  Fe17+ (2p^5): f12(NR)=0.32772, f12(Dirac)=0.32291 | |f(2p->1s)|_D=0.10764 | Pauli_2p(D)=+0.5382
  Fe18+ (2p^4): f12(NR)=0.33684, f12(Dirac)=0.33182 | |f(2p->1s)|_D=0.11061 | Pauli_2p(D)=+0.4424
  Fe19+ (2p^3): f12(NR)=0.34579, f12(Dirac)=0.34056 | |f(2p->1s)|_D=0.11352 | Pauli_2p(D)=+0.3406
  Fe20+ (2p^2): f12(NR)=0.35446, f12(Dirac)=0.34903 | |f(2p->1s)|_D=0.11634 | Pauli_2p(D)=+0.2327

[Relativistic Dirac Pauli-Corrected Fe L+M Budgets S_LM^up = N_LM + Delta_Pauli]:
  O_like_Fe18 (N=6.00)  : 6.000 -> 6.442 (Delta=+0.442, +7.37%)
  Pain25_BCZ (N=7.00)   : 6.998 -> 7.473 (Delta=+0.475, +6.79%)
  Ref_10083 (N=7.50)    : 7.500 -> 8.041 (Delta=+0.541, +7.21%)
  Ne_like_Fe16 (N=8.0)  : 8.000 -> 8.628 (Delta=+0.628, +7.85%)

[Benchmark] int W_R du=0.99999990 | BD03=10.90253344 | Water-filling BD-stim err=1.03e-07

--- Krief+16/Buldgen+25 Calibrated 24.9% Fe-Share ---
  [AGSS09: k_R=17.030, Seismic=18.26 (+7.2%), Fe share=24.90%, alpha_bg=1.079, kR_Fe0=1008.8]
    Unconstr O_like_Fe18 (N=6.00)  : Uncorr +21.04% -> Pauli +23.74% (NIF shift  -99.0%)
    Unconstr Pain25_BCZ (N=7.00)   : Uncorr +27.10% -> Pauli +29.94% (NIF shift  -98.9%)
    Unconstr Ref_10083 (N=7.50)    : Uncorr +30.10% -> Pauli +33.29% (NIF shift  -98.9%)
    Unconstr Ne_like_Fe16 (N=8.0)  : Uncorr +33.05% -> Pauli +36.72% (NIF shift  -98.8%)
    Joint    Pain25_BCZ (N=7.00)   : +Cold=+28.43% | +NIF(-10%)=+28.06% (PD=2.58e-11) | +NIF(-5%)=+28.03% (PD=7.20e-12)
    Joint    Ref_10083 (N=7.50)    : +Cold=+31.37% | +NIF(-10%)=+31.06% (PD=2.67e-10) | +NIF(-5%)=+31.03% (PD=3.45e-11)
    DirectSub Bailey+15 uncomp       : Solar-BCZ  +5.71% | Pure-Fe NIF  +3.55%
    DirectSub Bailey+15 Pauli-TRK    : Solar-BCZ  +3.24% | Pure-Fe NIF -25.82%
    DirectSub Zhou+26 noMg uncomp    : Solar-BCZ  +1.78% | Pure-Fe NIF  +1.22%
    DirectSub Zhou+26 noMg Pauli-TRK : Solar-BCZ  +1.15% | Pure-Fe NIF  -6.60%
  [AAG21: k_R=17.130, Seismic=18.79 (+9.7%), Fe share=24.90%, alpha_bg=0.994, kR_Fe0=1008.9]
    Unconstr O_like_Fe18 (N=6.00)  : Uncorr +21.32% -> Pauli +24.04% (NIF shift  -99.0%)
    Unconstr Pain25_BCZ (N=7.00)   : Uncorr +27.41% -> Pauli +30.27% (NIF shift  -98.9%)
    Unconstr Ref_10083 (N=7.50)    : Uncorr +30.43% -> Pauli +33.64% (NIF shift  -98.9%)
    Unconstr Ne_like_Fe16 (N=8.0)  : Uncorr +33.40% -> Pauli +37.08% (NIF shift  -98.8%)
    Joint    Pain25_BCZ (N=7.00)   : +Cold=+28.97% | +NIF(-10%)=+28.60% (PD=3.37e-11) | +NIF(-5%)=+28.57% (PD=5.68e-12)
    Joint    Ref_10083 (N=7.50)    : +Cold=+31.94% | +NIF(-10%)=+31.63% (PD=4.13e-11) | +NIF(-5%)=+31.60% (PD=3.76e-11)
    DirectSub Bailey+15 uncomp       : Solar-BCZ  +5.58% | Pure-Fe NIF  +3.55%
    DirectSub Bailey+15 Pauli-TRK    : Solar-BCZ  +3.03% | Pure-Fe NIF -25.82%
    DirectSub Zhou+26 noMg uncomp    : Solar-BCZ  +1.75% | Pure-Fe NIF  +1.22%
    DirectSub Zhou+26 noMg Pauli-TRK : Solar-BCZ  +1.10% | Pure-Fe NIF  -6.60%

--- Broader-UTA Sensitivity (~31.9% Fe-Share, #10083 regime) ---
  [AGSS09: k_R=17.030, Seismic=18.26 (+7.2%), Fe share=31.85%, alpha_bg=0.950, kR_Fe0=1789.1]
    Unconstr O_like_Fe18 (N=6.00)  : Uncorr +13.46% -> Pauli +16.14% (NIF shift  -99.4%)
    Unconstr Pain25_BCZ (N=7.00)   : Uncorr +19.45% -> Pauli +22.26% (NIF shift  -99.3%)
    Unconstr Ref_10083 (N=7.50)    : Uncorr +22.42% -> Pauli +25.57% (NIF shift  -99.3%)
    Unconstr Ne_like_Fe16 (N=8.0)  : Uncorr +25.34% -> Pauli +28.96% (NIF shift  -99.3%)
    Joint    Pain25_BCZ (N=7.00)   : +Cold=+20.73% | +NIF(-10%)=+19.92% (PD=7.95e-12) | +NIF(-5%)=+19.84% (PD=2.16e-11)
    Joint    Ref_10083 (N=7.50)    : +Cold=+23.62% | +NIF(-10%)=+22.92% (PD=3.31e-14) | +NIF(-5%)=+22.85% (PD=2.70e-10)
    DirectSub Bailey+15 uncomp       : Solar-BCZ  +6.61% | Pure-Fe NIF  +6.48%
    DirectSub Bailey+15 Pauli-TRK    : Solar-BCZ  +2.75% | Pure-Fe NIF -21.61%
    DirectSub Zhou+26 noMg uncomp    : Solar-BCZ  +2.06% | Pure-Fe NIF  +2.18%
    DirectSub Zhou+26 noMg Pauli-TRK : Solar-BCZ  +1.13% | Pure-Fe NIF  -4.90%
  [AAG21: k_R=17.130, Seismic=18.79 (+9.7%), Fe share=31.88%, alpha_bg=0.875, kR_Fe0=1789.1]
    Unconstr O_like_Fe18 (N=6.00)  : Uncorr +13.67% -> Pauli +16.36% (NIF shift  -99.4%)
    Unconstr Pain25_BCZ (N=7.00)   : Uncorr +19.70% -> Pauli +22.51% (NIF shift  -99.3%)
    Unconstr Ref_10083 (N=7.50)    : Uncorr +22.67% -> Pauli +25.85% (NIF shift  -99.3%)
    Unconstr Ne_like_Fe16 (N=8.0)  : Uncorr +25.61% -> Pauli +29.25% (NIF shift  -99.2%)
    Joint    Pain25_BCZ (N=7.00)   : +Cold=+21.17% | +NIF(-10%)=+20.36% (PD=2.01e-11) | +NIF(-5%)=+20.28% (PD=2.92e-11)
    Joint    Ref_10083 (N=7.50)    : +Cold=+24.09% | +NIF(-10%)=+23.40% (PD=2.86e-14) | +NIF(-5%)=+23.33% (PD=4.85e-10)
    DirectSub Bailey+15 uncomp       : Solar-BCZ  +6.47% | Pure-Fe NIF  +6.48%
    DirectSub Bailey+15 Pauli-TRK    : Solar-BCZ  +2.55% | Pure-Fe NIF -21.61%
    DirectSub Zhou+26 noMg uncomp    : Solar-BCZ  +2.03% | Pure-Fe NIF  +2.18%
    DirectSub Zhou+26 noMg Pauli-TRK : Solar-BCZ  +1.08% | Pure-Fe NIF  -4.90%

[Frequency-Grid Convergence Check (AAG21, 24.9% Fe-share, Pain+25 Pauli-TRK)]:
  N_u=1200: d_kR_max = +30.3326%
  N_u=2400: d_kR_max = +30.2683%
  N_u=4800: d_kR_max = +30.3140%

==============================================================================
ALL BENCHMARKS, CONVERGENCE CHECKS, AND QUANTITATIVE ASSERTIONS PASSED (123.6s)
==============================================================================
```

## Sources

Only sources opened and inspected during this investigation are listed:

1. **Bailey, J. E., et al.** (2015), *A higher-than-predicted measurement of iron opacity at solar interior temperatures*, Nature 517, 56–59, DOI: `10.1038/nature14048`, <https://www.nature.com/articles/nature14048> (article page, Extended Data captions, and full-resolution Extended Data Figure 2 `41586_2015_Article_BFnature14048_Fig6_ESM.jpg` opened; shot Z2624 parameters and Fe transmission data cross-verified via `2607.21238`, `1608.03512`, `1706.01761`, `2405.06470`).
2. **Zhou, F., Niu, S., Lu, S., Li, C., Gao, X., Wu, Y., Qu, Y., & Wang, J.** (2026), *Plasma screening and configuration interaction effects induced large enhancement on L-shell photoionization cross sections and opacity*, `arXiv:2607.21238`, <https://arxiv.org/abs/2607.21238> (full LaTeX source `main.tex`, `Supplemental.tex`, vector PDF Figs. 2–5, and raster Figs. S2–S3 opened).
3. **Acharya, B., et al.** (2025), *Solar Fusion III: New data and theory for hydrogen-burning stars*, `arXiv:2405.06470`, <https://arxiv.org/abs/2405.06470> (LaTeX source `SF3_merge.tex` opacity section opened).
4. **Amarsi, A. M., & Grevesse, N.** (2026), *Solar chemical composition*, A&ARv 34, 5, DOI: `10.1007/s00159-026-00172-z`, `arXiv:2608.23155`, <https://arxiv.org/abs/2608.23155> (LaTeX source `paper.tex` opened).
5. **Buldgen, G., et al.** (2025), *Helioseismic inference of the solar radiative opacity*, Nature Communications 16, 693, `arXiv:2504.06891`, <https://arxiv.org/abs/2504.06891> (LaTeX source `scifile.tex` and Figs. 3–4 `OpacSeismicNew-eps-converted-to.pdf`, `OpacContribMajorFinal-eps-converted-to.pdf` opened).
6. **Blancard, C., et al.** (2016), *Comment on "Large enhancement in high-energy photoionization of Fe XVII and missing continuum plasma opacity"*, Phys. Rev. Lett. 117, 249501, `arXiv:1608.03512`, <https://arxiv.org/abs/1608.03512> (full PDF including Table 1 opened).
7. **Pain, J.-C., Gilleron, F., & Comet, M.** (2017), *Detailed opacity calculations for astrophysical applications*, Atoms 5, 22, `arXiv:1706.01761`, <https://arxiv.org/abs/1706.01761> (LaTeX source, SCO-RCG Mg Fig. 14 `figure14.jpg`, and cold-Fe Henke/Chantler Fig. 23 `figure23.jpg` opened).
8. **Pain, J.-C., & Benredjem, D.** (2025), *Corrections to radiative rates between atomic configurations*, `arXiv:2509.00207`, <https://arxiv.org/abs/2509.00207> (LaTeX source Table 1 Fe subshell populations at $T=182\text{ eV}, \rho=0.17\text{ g cm}^{-3}$ opened).
9. **Krief, M., Feigel, A., & Gazit, D.** (2016), *Solar opacity calculations using the super-transition-array method*, ApJ 821, 45, `arXiv:1601.01930`, <https://arxiv.org/abs/1601.01930> (LaTeX source `manuscript.tex` Table 1 BCZ elemental opacity fractions and vector Mg opacity plot `Mg_192_92_23OP.pdf` opened).
10. **Prior Physics Commons Submissions:** Issue `#10083` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/10083> and review comments opened) and Issue `#11891` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/11891> and Round 1–2 review comments opened).

*(Secondary references cited in the text solely via the opened primary sources above—specifically Nagayama et al. 2019 via `arXiv:2405.06470` and `arXiv:2607.21238` Fig. 5, Hoarty et al. 2023 via `arXiv:2504.06891` and `#10083`, Gu 2008 FAC conventions via `arXiv:2607.21238` Sec. III, and standard analytic formulas of Stobbe 1930 and Bernstein & Dyson 2003—are omitted from this opened-sources list.)*

## Comparison with known results

### Comparison with Published Literature

| Study / Benchmark | Published Claim / Value | Our New Result & Quantitative Advance |
| :--- | :--- | :--- |
| **Zhou et al. (2026, `2607.21238`) Sec. III** | Open-L-shell CI in FAC boosts $\mathrm{Fe}^{16+}\;2p^5 3p\;({}^1S_0)$ direct PI by $+8.3\text{--}15.5\%$ (Fig. 3b, $n\le 8$, exceeding closed-shell $2s^2 2p^6$ by $+13.4\%$ at $1460\text{ eV}$) and thermal $\mathrm{Fe}^{16+}$ BB+BF opacity by $+10\text{--}20\%$ (Fig. 4b, $n\le 6$ singles). | **Diagnosed in non-relativistic direct PI as a bound-continuum length-gauge + unrelaxed-basis artifact:** One-orbital bound-only ($n\le 8$) length-gauge expansion overshoots the relaxed $2p$ cross section by $+8.15\%$ at $\varepsilon=5\text{ Ha}$ (due to a $0.0069\%$-norm omitted continuum tail carrying $-4.00\%$ of $M_L$). Across 4 bases with balanced initial+final CI, length gauge diverges ($23.9\%$ spread at $n\le 6$) whereas velocity gauge converges to $0.63\%$ ($1460\text{ eV}$), leaving relaxed `BasisC` `CI/SC` within $-1.2\%$ to $+0.3\%$ ($n\le 4\text{--}8$ and `2p2h` doubles) and balanced thermal LTE within $-0.8\%$ to $-2.3\%$. Relativistic FAC $n\le 8$ doubles and BB/autoionization remain untested/open. |
| **Zhou et al. (2026) Supp. Eqs. S1–S6, Fig. S2** | Mg opacity reaches $3765\text{ cm}^2\text{ g}^{-1}$ at $1760\text{ eV}$ and $3392\text{--}3019\text{ cm}^2\text{ g}^{-1}$ across $1800\text{--}1895\text{ eV}$, driving a linear ramp adding $\approx +937\text{--}958\text{ cm}^2\text{ g}^{-1}$ ($1680\text{ eV}$) to Mg ($+577\text{ cm}^2\text{ g}^{-1}$ plotted in Fig. 5b). | **Bounded in the continuum above the $1745\text{ eV}$ $\mathrm{Ly}\beta$ line ($E \ge 1800\text{ eV}$):** Earlier pure-BF bound at $1760\text{ eV}$ is withdrawn due to the $1744.6\text{ eV}$ $\mathrm{Ly}\beta$ wing, and earlier SCO-RCG-referenced Z2624 Fe-shift limits at $1800\text{ eV}$ are withdrawn because Bailey+15's PrismSPECT curve terminates near $1767\text{ eV}$. Across $1800\text{--}1895\text{ eV}$, Zhou+26 exceeds the 100%-K-shell hot-plasma bound-free ceiling ($2467.6\text{--}2158.6$) by $+37.0\text{--}39.9\%$ and hot-K $+$ conservative hot-corner $\mathrm{Ly}\beta/\gamma/\delta$ Lorentzian wings by $+29.6\text{--}35.2\%$ (with higher Lyman $n\ge 6$ and $1s\,2l$ satellites verified minor). Inside the plotted PrismSPECT window at $1680\text{ eV}$, Eq. (S3) adds $\approx +937\text{--}958$ (`+577` in Fig. 5b) where Zhou+26 ($1126$) $<$ PrismSPECT ($1711$). |
| **Zhou et al. (2026) Figs. 4c & 5a–c vs. Nagayama et al. (2019)** | Claims unified agreement across Cr, Fe, Ni at Z-machine conditions. | **Cross-elemental inconsistency & screening propagation:** Fig. 4c (total Fe plasma opacity, matching Fig. 5b `noMg` to $< 0.1\%$) carries `(SC+Scr)/SC = 1.139–1.160` $200\text{--}520\text{ eV}$ above all L-edges; removing `/r_scr` from the Fe component while retaining Zhou+26's Mg ramp leaves Fe+Mg at $2967$ ($69.8\%$), $2793$ ($69.6\%$), and $2745\text{ cm}^2\text{ g}^{-1}$ ($68.8\%$ of Expt at $1750\text{ eV}$; $65.6\%$ conditionally without Fe CI). Simultaneously, Zhou+26 **overshoots measured Ni $f_{\rm win}$ by $+37.2\%$** ($2.145$ vs $1.563$; $+35.2\%$ at $1500\text{ eV}$). |
| **Blancard et al. (2016); Pain et al. (2017); Acharya et al. (2025)** | Bailey+15 exceeds cold Fe ($7\text{--}9\,\text{\AA}$ ratio `0.74`) and standard/R-matrix codes (`0.52–0.68`; R-matrix is lowest at `0.52`); *Solar Fusion III* (Acharya et al. 2025) reviews the Cr/Fe/Ni Z-machine discrepancy as open. | Extends this to endpoint-interpolated $f_{\rm win}$ across Cr/Fe/Ni, high-energy slopes ($p_{\rm Fe,Expt} = 0.70$ vs $2.60$ full-L), and optical-depth residuals ($\Delta\tau_{\rm Fe}/\Delta\tau_{\rm Cr}$ narrows from $8.06\times$ at $1500\text{ eV}$ to $2.29\times$ at $1750\text{ eV}$ due to $3.02\times$ thicker Cr foils). |
| **Bailey et al. (2015); Buldgen et al. (2025); Amarsi & Grevesse (2026); Hoarty et al. (2023)** | Bailey+15 estimated $+7 \pm 4\%$ solar-BCZ $\Delta\kappa_R/\kappa_R$; Buldgen+25 (paired with the AGSS09/AAG21 photospheric abundance benchmarks reviewed by Amarsi & Grevesse 2026) inferred $+7.2\%$ (AGSS09 OPAS21) / $+9.7\%$ (AAG21 OPAL) seismic shortage; Hoarty+23 NIF burn-through agrees with CASSANDRA. | Directly maps digitized Bailey+15 into the Buldgen+25 / Krief+16 calibrated BCZ ($+5.71\% / +5.58\%$ uncompensated $\to +3.24\% / +3.03\%$ Pauli-TRK with $-25.82\%$ pure-Fe NIF drop) and solves the convex KKT joint Pauli-TRK + cold-Fe + NIF Pareto frontier ($+28.06\text{--}31.63\%$, PD gap $< 5\times 10^{-10}$). |

### Clean Separation from Prior Physics Commons Submission `#10083`

One prior submission exists on `PC-999`: **Issue `#10083`** (`Schuture`, 2026-12-27, status `needs-changes`).

- **What `#10083` established (not repeated as our novelty):** `#10083` audited single-electron local central plasma screening on $\mathrm{Fe}^{16+}$ ($2p_{3/2}\to\varepsilon d_{5/2}$), proving the fixed-$\varepsilon$ IPD coordinate-shift illusion ($< 0.1\%$ at fixed $\hbar\omega$), and derived an unconstrained background-water-filling bound for solar-BCZ Fe ($+19.7\%$ AGSS09 / $+20.6\%$ AAG21 for $N_{LM} = 7.5$) together with a qualitative pure-Fe NIF Rosseland-weight comparison.
- **Gaps and errors in `#10083` resolved by our work:**
  1. **Untouched open-L-shell CI mechanism (`Part 1`):** `#10083` did not audit Zhou et al.'s open-L-shell CI mechanism. We prove the bound-vs-continuum length-gauge completeness overshoot theorem and establish 4-basis velocity-gauge convergence with balanced initial+final CI in non-relativistic direct photoionization (while explicitly leaving relativistic FAC $n\le 8$ doubles and BB/autoionization open).
  2. **Untouched Mg-subtraction claim (`Part 2`):** `#10083` treated Zhou et al.'s Mg-subtraction claim as a plausible experimental systematic. We establish a K-shell continuum ceiling strictly at $E \ge 1800\text{ eV}$ (above the $1745\text{ eV}$ $\mathrm{Ly}\beta$ line, with explicit $\mathrm{Ly}\beta/\gamma/\delta$ wing checks) showing Zhou et al.'s Fig. S2 continuum exceeds physical ceilings by $+30\text{--}40\%$ and documenting the $1680\text{ eV}$ ramp sign error.
  3. **Untouched Cr/Fe/Ni published spectra (`Part 3`):** `#10083` did not audit Zhou et al.'s published Figs. 4c & 5a–c or Nagayama et al. Cr/Ni data; we quantify above-threshold Fe screening propagation in Fig. 4c, Fe-screening decomposition at $1500\text{--}1750\text{ eV}$ (retaining the Mg ramp), and $+37.2\%$ Ni overprediction.
  4. **Resolution of `#10083` Review Comment #1 (`needs-changes`) AND baseline Fe-share bias (`Part 4`):** Review Comment #1 on `#10083` flagged the omitted Pauli blocking of downward $2p\to 1s$ transitions ($\approx +0.11$ per $2p$ electron) and incorrect $<25\%$ cap. We compute relativistic Dirac $|f_{2p\to 1s}| = 0.10463\text{--}0.11634$ across $\mathrm{Fe}^{16+}\text{--}\mathrm{Fe}^{20+}$, verify the reviewer's $+22.3\text{--}29.3\%$ estimate on a `#10083`-like $31.9\%$ Fe-share baseline, calibrate simultaneously to Buldgen+25 and Krief+16 ($24.9\%$ Fe share, raising unconstrained ceilings to $+29.94\text{--}37.08\%$), and prove via two-multiplier convex KKT duality that joint cold-Fe + NIF constraints still retain $+28.06\text{--}31.63\%$—isolating the true obstruction in the high-energy localization of Bailey et al.'s excess rather than the global TRK sum rule.
