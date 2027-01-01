# Mass-Weighted Kinematics and Conditional Multidimensional Tunneling Sensitivity Study for N$_2$ Capture and N–N Cleavage in Mo-Nitrogenase (PC-008188 / PC-8188)

## Result

Using the published 490/491-atom and active-core reactant, transition-state (TS), and product DFT Cartesian coordinates and classical barrier heights from Dance (*ChemBioChem* 2026, `PMC13398036`, Scheme 1 and Supporting Information `CBIC-27-e70429-s001.pdf` and `CBIC-27-e70429-s002.pdf`), we establish (1) model-independent mass-weighted reaction-path kinematics and elemental inertia decompositions directly from Dance's geometries, (2) a **conditional parametric sensitivity study** of the quantum hydrogen tunneling transmission coefficient $\kappa_{\rm tun}(T) = k_{\rm quant}(T)/k_{\rm class}(T)$ at enzyme-turnover temperatures ($T = 293.15\text{–}310.15\text{ K}$) as a function of uncomputed PES parameters ($\nu_{\rm 2D}^\ddagger$, $f_{\rm iso}$, $L_{\rm H}$, and 1D barrier width), and (3) a conditional assessment of the kinetic discrepancy with experimental Mo-nitrogenase turnover ($k_{\rm cat} \approx 1.0\text{ s}^{-1}$, $\Delta G^\ddagger_{\rm exp} = 17.45\text{ kcal mol}^{-1}$ at $298.15\text{ K}$). Because Dance's paper and SI do not report DFT Hessian matrices, imaginary frequencies $\nu^\ddagger$, intermediate IRC geometries, or frozen-heavy-atom scans—and no electronic-structure package is executed here—every tunneling factor $\kappa$ in items 2–3 below is explicitly **conditional on the stated PES parameters** rather than an ab initio DFT tunneling factor of these pathways.

1. **Mass-Weighted Inertia Decomposition (Unconditional Geometric Result from Dance's Published DFT Coordinates):**
   - **Pathway 1 — N$_2$ Capture** (`pre-capture` $\to$ `Fe2-brNH-NH-Fe6H`; $V^\ddagger = 26, 28, 29\text{ kcal mol}^{-1}$, $\Delta E = -15, -14, -14\text{ kcal mol}^{-1}$ across electronic states `47(1/2)`, `35(3/2)`, `47(3/2)`):
     - In Eckart/Kabsch mass-weighted coordinates, the uniform 24-atom catalytic core (`7 Fe + Mo + Cc + 10 S + reacting N422/N424 + H365/H366/H368`, excluding the spectator end-on $\text{N}_2$ on Fe2) has arc length $\Delta s_1(R\to\text{TS}) = 5.015\text{–}6.709\text{ amu}^{1/2}\text{\AA}$ ($5.271\text{–}7.248$ full 490-atom model) and $\Delta s_2(\text{TS}\to P) = 4.289\text{–}4.677\text{ amu}^{1/2}\text{\AA}$ ($6.867\text{–}7.324$ full model).
     - The transferring hydrogen `7Hn` (`H366`, Fe7 $\to$ N$_a$) carries only **$1.09\text{–}1.88\%$** of the $R\to\text{TS}$ active-core mass-weighted squared displacement ($2.69\text{–}3.00\%$ of the quadratic-Lagrange TS tangent $\hat{\mathbf{t}}_{\rm TS}$; all H atoms: $1.11\text{–}1.93\%$ $R\to\text{TS}$). **Heavy atoms carry $98.1\text{–}98.9\%$** of the $R\to\text{TS}$ inertia: **N = $65.3\text{–}80.4\%$**, **Fe = $9.1\text{–}15.0\%$**, **S = $8.1\text{–}18.7\%$** (H-normalized effective mass $m_{\rm eff}^{\rm (H)} = 53.5\text{–}92.7\text{ amu}$ on $R\to\text{TS}$, $33.6\text{–}37.4\text{ amu}$ on $\hat{\mathbf{t}}_{\rm TS}$).
     - Critically, the second transferring hydrogen `S2BH` (`H368`, S2B $\to$ N$_b$) **has not begun transferring at the TS** ($r_{\rm S2B-H} = 1.364\text{–}1.366\text{ \AA}$ in $R$ vs $1.364\text{–}1.377\text{ \AA}$ at TS; $|\Delta r| < 0.015\text{ \AA}$) and transfers downhill post-TS, providing no concerted tunneling assistance across the barrier. Meanwhile, $d(\text{Fe7–N}_a)$ compresses by $0.82\text{–}1.05\text{ \AA}$ ($3.777\text{–}3.938\text{ \AA} \to 2.891\text{–}2.987\text{ \AA}$) and $\text{N}\equiv\text{N}$ stretches from $1.112\text{–}1.114\text{ \AA}$ to $1.165\text{–}1.181\text{ \AA}$.
   - **Pathway 2 — N–N Bond Cleavage to First NH$_3$** (`S2BH-Fe2-brNH-NH2-Fe6H` $\to$ `S2BH-Fe2-brNH-Fe6NH3`; $V^\ddagger = 34, 32, 32, 34\text{ kcal mol}^{-1}$, $\Delta E = -30, -37, -37, -35\text{ kcal mol}^{-1}$ across `35(1/2)`, `35(3/2)`, `47(3/2)`, `47(1/2)`):
     - Active-core (25 atoms) arc length is $\Delta s_1 = 2.275\text{–}2.923\text{ amu}^{1/2}\text{\AA}$ ($2.566\text{–}3.162$ full 491-atom model) and $\Delta s_2 = 4.368\text{–}5.024\text{ amu}^{1/2}\text{\AA}$ ($4.826\text{–}5.509$ full model). *(Data audit finding: Dance's SI `CBIC-27-e70429-s002.pdf` pp. 299–304 for `47, S=1/2` accidentally duplicates the pp. 293–298 TS coordinate block verbatim to 9 decimal places under the product header despite distinct spin densities and filename; the three complete triplets `35(1/2)`, `35(3/2)`, `47(3/2)` are intact.)*
     - Transferring hydrogen `6Hx` (`H365`, Fe6 $\to$ N$_b$) carries **$8.42\text{–}12.33\%$** of active-core $R\to\text{TS}$ $\Delta s_{\rm MW}^2$ ($5.35\text{–}8.20\%$ of $\hat{\mathbf{t}}_{\rm TS}$), while **all heavy atoms carry $87.3\text{–}91.1\%$** of $R\to\text{TS}$ inertia, dominated by **Fe ($54.8\text{–}60.8\%$)** (`Fe6` displaces by $|\Delta\mathbf{r}_{\rm Fe6}| = 0.195\text{–}0.264\text{ \AA}$, contracting $r_{\rm Cc-Fe6}$ by $0.20\text{–}0.28\text{ \AA}$ from $2.181\text{–}2.231\text{ \AA}$ to $1.943\text{–}1.983\text{ \AA}$), **N ($23.7\text{–}26.5\%$, rising to $53.4\text{–}58.7\%$ on $\hat{\mathbf{t}}_{\rm TS}$)** ($r_{\rm N-N}$ ruptures $1.363\text{–}1.382 \to 1.698\text{–}1.716 \to 2.679\text{–}2.748\text{ \AA}$), and **S ($5.5\text{–}7.5\%$)** (Fe + N + S = $86.5\text{–}90.0\%$, remaining $0.8\text{–}1.1\%$ on Mo + Cc; $m_{\rm eff}^{\rm (H)} = 8.2\text{–}12.0\text{ amu}$ on $R\to\text{TS}$, $12.3\text{–}18.8\text{ amu}$ on $\hat{\mathbf{t}}_{\rm TS}$). At the TS, `H365` is already nearly bonded to N$_b$ ($r_{\rm N_b-H} = 1.101\text{–}1.143\text{ \AA}$) and deflects by $\theta_{\rm H} = 95.5^\circ\text{–}110.5^\circ$ post-TS, riding as a bound passenger on the departing $\text{NH}_3$.
   - **Contrast with Control Step** (`Fe2-brNH2-Fe6H` $\to$ `Fe6NH3`, second $\text{NH}_3$ formation, classical $V^\ddagger = 21\text{ kcal mol}^{-1}$, no N–N cleavage): `H367` carries **$43.43\%$** of core (23-atom) $R\to\text{TS}$ inertia ($m_{\rm eff}^{\rm (H)} = 2.3\text{ amu}$), heavy-atom progress at the TS is only $t_Q = 0.06$ (vs $0.53\text{–}0.64$ in P1 and $0.26\text{–}0.27$ with large orthogonal Fe6 recoil in P2), and $\frac{1}{2}(r_{\rm D-H}-r_{\rm A-H}) = -0.010\text{ \AA}$.
   - **Table S2 audit (`CBIC-27-e70429-s001.pdf`, pp. 11–13):** The 45-atom (P1) and 47-atom (P2) truncated TS models match the 24-atom (P1) and 25-atom (P2) catalytic cores of the `35(3/2)` TSs from `s002.pdf` to $< 7.1\times 10^{-6}\text{ \AA}$ (Table S2 Model 1 likewise excludes the spectator Fe2-bound $\text{N}_2$); neither SI file provides Hessians, frequencies, or IRCs.

2. **Conditional Parametric Sensitivity Study of $\kappa_{\rm tun}(T)$ at $T = 293.15\text{–}310.15\text{ K}$ (Reconciled Across All Explored Regimes):**
   - **1D Smooth-Barrier Benchmarks (conditioned on smooth cubic-Hermite / 5%-Eckart widths spanning $(\Delta s_1, \Delta s_2)$, without corner-cutting):**
     - **Pathway 1:** Model coupled MEP $\nu^\ddagger_{\rm Hrm} = 271\text{–}322\text{ cm}^{-1}$ ($T_c = 62.2\text{–}73.7\text{ K}$) $\implies$ $\kappa_{\rm 1D}(298.15\text{ K}) = 1.057\text{–}1.178$ ($1.610\text{–}2.058$ under a $2\times$-sharpened plateau test; $\text{KIE}_{\rm MEP} = 1.003\text{–}1.005$), suppressed by $3.80\times 10^5\text{ to }6.34\times 10^7\times$ relative to a frozen-heavy pure-H-arc Eckart benchmark ($\nu_{\rm Harc} = 2382\text{–}2790\text{ cm}^{-1}$, $\kappa_{\rm Harc} = 4.25\times 10^5\text{–}7.35\times 10^7$).
     - **Pathway 2:** Model coupled MEP $\nu^\ddagger_{\rm Hrm} = 476\text{–}576\text{ cm}^{-1}$ ($T_c = 109.0\text{–}132.0\text{ K}$) $\implies$ $\kappa_{\rm 1D}(298.15\text{ K}) = 1.260\text{–}1.640$ ($5.578\text{–}21.817$ if $2\times$-sharpened; $\text{KIE}_{\rm MEP} = 1.019\text{–}1.042$), suppressed by $2.17\times 10^6\text{ to }8.25\times 10^6\times$ relative to the pure-H-arc benchmark ($\nu_{\rm Harc} = 2312\text{–}2385\text{ cm}^{-1}$, $\kappa_{\rm Harc} = 3.03\times 10^6\text{–}1.35\times 10^7$).
   - **Full 2D Coupled Corner-Cutting Sensitivity Map (`GatedEckart2D` & `CalibratedEVB2D`, $T = 298.15\text{ K}$):** Because $f_{\rm iso} = E_{\rm gate}^{\rm iso}/V^\ddagger$, $\nu_{\rm 2D}^\ddagger$, and $L_{\rm H}$ are not computed from DFT here, we report the **complete** explored sensitivity envelope across all coupled parameter regimes ($f_{\rm iso} \in [0.30, 0.80]$, without imposing any unproved lower cutoff on $f_{\rm iso}$), alongside the uncoupled $f_{\rm iso}=0$ limit:

   | Conditional 2D Regime ($T = 298.15\text{ K}$) | Pathway 1 (`47(1/2)`, $V^\ddagger=26$) $\kappa_{\rm 2D}$ ($\Delta\Delta G^\ddagger$, kcal/mol) | Pathway 2 (`35(3/2)`–`35(1/2)`, $V^\ddagger=32\text{–}34$) $\kappa_{\rm 2D}$ ($\Delta\Delta G^\ddagger$, kcal/mol) |
   |---|---|---|
   | **Fixed $\nu_{\rm 2D}^\ddagger = 1400\text{ cm}^{-1}$, $f_{\rm iso} \in [0.30, 0.80]$** (microcanonical 2D) | $6.76\text{–}14.09$ ($1.13\text{–}1.57$) | $11.92\text{–}19.01$ ($1.47\text{–}1.74$) |
   | **Fixed $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $f_{\rm iso} \in [0.50, 0.80]$** (micro 2D / canonical RPI) | $17.76\text{–}67.26$ / RPI $14.61\text{–}56.43$ ($1.70\text{–}2.49$) | $62.72\text{–}211.33$ / RPI $46.46\text{–}166.23$ ($2.45\text{–}3.17$) |
   | **Fixed $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $f_{\rm iso} = 0.30$** (micro 2D / canonical RPI) | $148.13$ / RPI $129.05$ ($2.96$; KIE $18.60$) | $342.89\text{–}440.55$ / RPI $286.96\text{–}369.57$ ($3.46\text{–}3.61$; KIE $35.8\text{–}44.6$) |
   | **Fixed H-arc $L_{\rm H} = 0.20\text{ amu}^{1/2}\text{\AA}$, $f_{\rm iso} \in [0.30, 0.80]$** | $2.46\text{–}55.6$ ($0.53\text{–}2.38$; $\nu_{\rm 2D}^\ddagger = 946\text{–}1645\text{ cm}^{-1}$) | $5.13\text{–}462$ ($0.97\text{–}3.64$; $\nu_{\rm 2D}^\ddagger = 1168\text{–}1836\text{ cm}^{-1}$) |
   | **Fixed sharp $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$, $f_{\rm iso} \in [0.50, 0.80]$** | $4.44\text{–}85.8$ ($0.88\text{–}2.64$; $\nu_{\rm 2D}^\ddagger = 1223\text{–}1851\text{ cm}^{-1}$) | $15.6\text{–}991$ ($1.63\text{–}4.09$; $\nu_{\rm 2D}^\ddagger = 1466\text{–}2069\text{ cm}^{-1}$) |
   | **Fixed sharp $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$, $f_{\rm iso} = 0.30$** (extreme coupled corner) | $1.89\times 10^3$ ($4.47$; $\nu_{\rm 2D}^\ddagger = 2191\text{ cm}^{-1}$, KIE $59.2$) | $6.26\times 10^4$ ($6.54$; $\nu_{\rm 2D}^\ddagger = 2437\text{ cm}^{-1}$, KIE $315.5$) |
   | **Independent EVB (`CalibratedEVB2D`), $f_{\rm gate} \in [0.40, 0.85]$** | $3.36\text{–}369.74$ ($0.72\text{–}3.50$; $53.67$ at $f_{\rm gate}=0.55$) | $4.67\text{–}2499.01$ ($0.91\text{–}4.64$; $185.88$ at $f_{\rm gate}=0.55$) |
   | **Uncoupled zero-gating benchmark ($f_{\rm iso} = 0.00$)** | $905$ (at $1800\text{ cm}^{-1}$); $5.21\times 10^4$ ($L_{\rm H}=0.20$); $3.39\times 10^7$ ($L_{\rm H}=0.15$) | $3122\text{–}4088$ ($1800\text{ cm}^{-1}$); $6.73\times 10^7$ ($L_{\rm H}=0.20$); $1.42\times 10^{11}$ ($L_{\rm H}=0.15$) |

   - Across $T = 293.15\text{–}310.15\text{ K}$ (Section 3E), $\kappa_{\rm 2D}$ decreases monotonically with $T$: e.g., at $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, P1 varies over $37.15\text{–}65.52$ ($f_{\rm iso}=0.55$) and $85.63\text{–}191.16$ ($f_{\rm iso}=0.30$); P2 (`35(3/2)`) varies over $81.97\text{–}185.70$ ($f_{\rm iso}=0.55$) and $169.03\text{–}477.72$ ($f_{\rm iso}=0.30$).
   - **Triple-isotope H/D/T Swain–Schaad & physiological Arrhenius KIE($T$) diagnostic (Section 3F, $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $T = 278.15\text{–}318.15\text{ K}$):** The tunneling-sensitive Swain–Schaad exponent $\mathrm{SSE}_{\rm tun}(\mathrm{H/T}:\mathrm{D/T}) = \ln(\kappa_{\rm H}/\kappa_{\rm T})/\ln(\kappa_{\rm D}/\kappa_{\rm T})$ (semiclassical ZPE value $(m_{\rm H}^{-1/2} - m_{\rm T}^{-1/2})/(m_{\rm D}^{-1/2} - m_{\rm T}^{-1/2}) = 3.2628$) and physiological Arrhenius tunneling activation-energy difference $\Delta E_a^{\rm tun}(\mathrm{D}-\mathrm{H})$ both decrease strictly monotonically with heavy-atom gating $f_{\rm iso} \in \{0.00, 0.30, 0.55, 0.80\}$: for P1 (`47(1/2)`), $\mathrm{SSE}_{\rm tun}$ falls $5.54 \to 4.58 \to 4.04 \to 3.44$ and $\Delta E_a^{\rm tun}(\mathrm{D}-\mathrm{H})$ drops $9.61 \to 5.24 \to 3.21 \to 1.47\text{ kcal mol}^{-1}$ while $(A_{\rm H}/A_{\rm D})_{\rm tun}$ rises toward unity ($<10^{-3} \to 0.003 \to 0.036 \to 0.278$); for P2 (`35(3/2)`), $\mathrm{SSE}_{\rm tun}$ falls $6.18 \to 4.93 \to 4.33 \to 3.63$ and $\Delta E_a^{\rm tun}(\mathrm{D}-\mathrm{H})$ drops $12.83 \to 7.21 \to 5.03 \to 3.04\text{ kcal mol}^{-1}$ ($(A_{\rm H}/A_{\rm D})_{\rm tun} \to 0.038$), providing dual isotopic/thermal probes of heavy-atom gating (connecting to Dance 2026b, `PMC13717048`).

3. **Conditional Assessment of the Kinetic Discrepancy with Measured NH$_3$ Production ($k_{\rm cat} \approx 1.0\text{ s}^{-1}$):**
   - Classical Eyring rates at $298.15\text{ K}$ are $k_{\rm TST} = 5.434\times 10^{-7}\text{ to }3.436\times 10^{-9}\text{ s}^{-1}$ for Pathway 1 (requiring $\kappa_{\rm req} = 1.84\times 10^6\text{ to }2.91\times 10^8$, $\Delta\Delta G^\ddagger_{\rm req} = 8.55\text{–}11.55\text{ kcal mol}^{-1}$) and $2.173\times 10^{-11}\text{ to }7.432\times 10^{-13}\text{ s}^{-1}$ for Pathway 2 (requiring $\kappa_{\rm req} = 4.60\times 10^{10}\text{ to }1.35\times 10^{12}$, $\Delta\Delta G^\ddagger_{\rm req} = 14.55\text{–}16.55\text{ kcal mol}^{-1}$).
   - **Conditional outcome across the entire coupled sensitivity grid ($f_{\rm iso} \ge 0.30$):**
     - At $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $f_{\rm iso} = 0.55$: $k_{\rm quant} = 2.98\times 10^{-5}\text{ to }2.45\times 10^{-7}\text{ s}^{-1}$ for P1 (**$4.53\text{–}6.61$ decades slow**) and $3.13\times 10^{-9}\text{ to }1.32\times 10^{-10}\text{ s}^{-1}$ for P2 (**$8.51\text{–}9.88$ decades slow**).
     - At lower gating $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $f_{\rm iso} = 0.30$: $k_{\rm quant} = 8.05\times 10^{-5}\text{ to }7.19\times 10^{-7}\text{ s}^{-1}$ for P1 (**$4.09\text{–}6.14$ decades slow**) and $7.47\times 10^{-9}\text{ to }3.27\times 10^{-10}\text{ s}^{-1}$ for P2 (**$8.13\text{–}9.48$ decades slow**). Even on EVB at $f_{\rm gate} = 0.40$, gaps remain **$3.70$ decades** (P1) and **$8.73$ decades** (P2).
     - Even at the **sharpest coupled corner** ($f_{\rm iso} = 0.30$, $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$, giving $\nu_{\rm 2D}^\ddagger = 2191\text{ cm}^{-1}$ in P1 and $2437\text{ cm}^{-1}$ in P2): $k_{\rm quant} = 1.03\times 10^{-3}\text{ s}^{-1}$ for P1 `47(1/2)` (**$2.99$ decades slow**, KIE $59.2$) and $1.36\times 10^{-6}\text{ s}^{-1}$ for P2 `35(3/2)` (**$5.87$ decades slow**, KIE $315.5$). Even an additional generous $-2.0\text{ kcal mol}^{-1}$ ZPE allowance ($29.24\times$) still leaves P1 $\sim 33\times$ slow and P2 $> 2.5\times 10^4\times$ slow at this extreme coupled corner (by contrast, the Control step $V^\ddagger = 21\text{ kcal mol}^{-1}$ reaches $0.343\text{ s}^{-1}$ at $f_{\rm iso}=0.15$, $10.0\text{ s}^{-1}$ with $-2\text{ kcal mol}^{-1}$ ZPE, and $1.11\text{ s}^{-1}$ at $f_{\rm iso}=0$).
   - **Conditionality of the Heavy-Atom-Gating Ceiling & KIE Falsification Bound:**
     - The heavy-atom-gating ceiling $\kappa_{\rm tun}^{\rm no\text{-}heavy\text{-}tun}(T) \le \exp\!\big(\beta(V^\ddagger - E_{\rm gate}^{\rm iso})\big)$ (equivalently $\Delta G^\ddagger_{\rm eff} \ge E_{\rm gate}^{\rm iso}$) is exact in functional form given $E_{\rm gate}^{\rm iso}$, **but is NOT PES-independent in numerical terms until $E_{\rm gate}^{\rm iso}$ is computed from electronic structure on Dance's structures.** Specifically, the singular $m_{\rm H}\to 0$ ceiling alone precludes $k_{\rm quant} \ge 1.0\text{ s}^{-1}$ **if and only if** $E_{\rm gate}^{\rm iso} > 17.45\text{ kcal mol}^{-1}$ ($f_{\rm iso} > 0.671$ for P1 `47(1/2)`, $> 0.602$ for P1 `47(3/2)`, $> 0.545$ for P2 `35(3/2)`, $> 0.513$ for P2 `35(1/2)`). For $E_{\rm gate}^{\rm iso} < 17.45\text{ kcal mol}^{-1}$ (such as $f_{\rm iso} = 0.30$, where the singular ceiling is $2.19\times 10^{13}$ in P1 and $2.63\times 10^{16}\text{–}2.79\times 10^{17}$ in P2), the rate limitation comes instead from finite H mass through the assumed $(\nu_{\rm 2D}^\ddagger, L_{\rm H})$.
     - **Independent KIE Falsification Bound:** Tunneling *can* exceed $1.0\text{ s}^{-1}$ in our sensitivity grid if heavy-atom gating vanishes ($f_{\rm iso} \to 0$) and the barrier is ultra-narrow (e.g., $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$ gives $k_{\rm quant} = 18.4\text{ s}^{-1}$ for P1 and $3.08\text{ s}^{-1}$ for P2). However, even in the zero-gating pure-H Eckart limit ($f_{\rm iso}=0$), reaching $k_{\rm quant}(298.15\text{ K}) = 1.0\text{ s}^{-1}$ requires $\nu_{\rm H}^\ddagger \ge 2540\text{–}2950\text{ cm}^{-1}$ (P1) and $\ge 3280\text{–}3541\text{ cm}^{-1}$ (P2), which forces an astronomical tunneling isotope effect of **$\text{KIE}_{\rm tun} = 1.98\times 10^3\text{ to }1.98\times 10^4$** — contradicting the experimental $\text{D}_2\text{O}$ solvent isotope insensitivity of total nitrogenase product-formation rate (MacArdle & Rees 2022, `PMC9706557`). Thus, conditional on either (i) coupled gating $f_{\rm iso} \ge 0.30$ with realistic curvatures ($\nu_{\rm 2D}^\ddagger \le 2400\text{ cm}^{-1}$) or (ii) absence of an experimental $\sim 10^3\text{–}10^4$ KIE, H-atom tunneling does not resolve the kinetic discrepancy with measured $\text{NH}_3$ production.

## Claim

partial result

**Justification of claim scope:** This work delivers (a) model-independent Eckart-frame mass-weighted reaction-path kinematics and elemental inertia decompositions directly from Dance's full 490/491-atom and uniform active-core DFT geometries (plus identification of the `s002.pdf` p. 299 duplicate erratum and audit of Table S2 in `s001.pdf`); (b) a converged, cross-verified **conditional sensitivity study** of 1D and 2D multidimensional tunneling factors ($\text{ZCT}$, $\text{LCT}$, closed-form-turning-point spectral 2D Maupertuis–Jacobi instanton, and canonical 2D Ring-Polymer Instanton with discrete 2D fluctuation determinant across two independent 2D PES families) over assumed $(\nu_{\rm 2D}^\ddagger, f_{\rm iso}, L_{\rm H})$; and (c) an explicit parameterization of the heavy-atom-gating ceiling as a function of unknown $E_{\rm gate}^{\rm iso}$ together with a zero-gating KIE falsification threshold. It is a `partial result` (not a `full solution`) because Dance's SI contains no DFT Hessians, IRCs, or frozen-heavy-atom scans, and electronic-structure calculations on the Table S2 FeMo-co models (to determine the actual DFT values of $\nu^\ddagger$, $E_{\rm gate}^{\rm iso}$, $L_{\rm H}$, and $\Delta\text{ZPE}^\ddagger$) cannot be performed in a `numpy`/`scipy`-only environment and remain open electronic-structure tasks.

## Which open part

Addresses the open question posed in Dance (*ChemBioChem* 2026a, `PMC13398036`, Sections 6.6, 7.3, 8; *ChemBioChem* 2026b, `PMC13717048`, Discussion) and summarized in PC-8188:
1. Quantifying the kinematic and inertial coupling of substrate N and active-site Fe and S atoms to transferring H directly from Dance's published DFT structures for both the N$_2$-capture (`pre-capture` $\to$ `Fe2-brNH-NH-Fe6H`) and N–N-cleavage (`S2BH-Fe2-brNH-NH2-Fe6H` $\to$ `S2BH-Fe2-brNH-Fe6NH3`) pathways.
2. Mapping the conditional tunneling rate enhancement $\kappa_{\rm tun}(T)$ at $T = 293.15\text{–}310.15\text{ K}$ across assumed barrier widths, saddle curvatures $\nu_{\rm 2D}^\ddagger$, and heavy-atom gating fractions $f_{\rm iso}$ using converged 1D scattering and 2D multidimensional instanton methods.
3. Establishing the quantitative conditions on $(E_{\rm gate}^{\rm iso}, \nu_{\rm 2D}^\ddagger, L_{\rm H}, \text{KIE})$ under which H-atom tunneling can or cannot ease the discrepancy with measured Mo-nitrogenase $\text{NH}_3$ production ($k_{\rm cat} \approx 1\text{ s}^{-1}$).

## Derivation

### 1. Mass-Weighted Reaction-Path Kinematics and Inertia Decomposition

Let $\mathbf{R}, \mathbf{T}, \mathbf{P} \in \mathbb{R}^{N \times 3}$ denote the published DFT Cartesian coordinates of the reactant, transition state, and product from Dance (2026a) `CBIC-27-e70429-s002.pdf` (using Dance's official Fe numbering from p. 1: `Fe1=Fe143`, `Fe2=Fe140`, `Fe3=Fe141`, `Fe4=Fe142`, `Fe5=Fe139`, `Fe6=Fe145`, `Fe7=Fe144`; embedded in `verify.py` rounded to $10^{-5}\text{ \AA}$, verified against the raw PDF to $\le 5\times 10^{-6}\text{ \AA}$). Using standard monoisotopic atomic masses ($m_{\rm H} = 1.007825$, $m_{\rm D} = 2.014102$, $m_{\rm C} = 12.0$, $m_{\rm N} = 14.003074$, $m_{\rm O} = 15.994915$, $m_{\rm S} = 31.972071$, $m_{\rm Fe} = 55.934938$, $m_{\rm Mo} = 97.905405\text{ amu}$), we align $\mathbf{R}$ and $\mathbf{P}$ onto $\mathbf{T}$ via mass-weighted Kabsch–Eckart superposition so that the Eckart zero-translation and zero-angular-momentum conditions hold identically:
$$\sum_{A=1}^N m_A \Delta\mathbf{r}_A = \mathbf{0}, \qquad \sum_{A=1}^N m_A\,\mathbf{r}_A^{\rm TS} \times \Delta\mathbf{r}_A = \mathbf{0}.$$
In mass-weighted coordinates $\mathbf{x}_A = \sqrt{m_A}\,\mathbf{r}_A$ ($\text{amu}^{1/2}\text{\AA}$), the reactant-to-TS, TS-to-product, and chord lengths are:
$$\Delta s_1 = \|\mathbf{x}_{\rm TS} - \mathbf{x}_R\|, \qquad \Delta s_2 = \|\mathbf{x}_P - \mathbf{x}_{\rm TS}\|, \qquad \Delta s_{\rm chord} = \|\mathbf{x}_P - \mathbf{x}_R\|.$$
To separate genuine catalytic-site inertia from distant protein/water relaxation drift (such as a Val70 methyl rotation in Pathway 1 $\text{TS}\to P$), we analyze both the full 490/491/486-atom models and the strict uniform catalytic core (`7 Fe + Mo + Cc + 10 S + reacting N + reacting/adjacent H`: 24 atoms in P1 excluding the spectator Fe2-bound end-on $\text{N}_2$, 25 atoms in P2, and 23 atoms in CTRL), which accounts for $78.6\text{–}90.5\%$ of full-model $\Delta s_1^2$ ($88.7\text{–}95.1\%$ of linear $\Delta s_1$) across Pathways 1–2 and $52.6\%$ of $\Delta s_1^2$ ($72.5\%$ of $\Delta s_1$) in the Control step.

From the three-point mass-weighted trajectory $\mathbf{x}(-\Delta s_1) = \mathbf{x}_R$, $\mathbf{x}(0) = \mathbf{x}_{\rm TS}$, $\mathbf{x}(+\Delta s_2) = \mathbf{x}_P$, the unique quadratic-Lagrange (minimum-curvature) unit tangent $\hat{\mathbf{t}}_{\rm TS}$ and normal path curvature $\kappa_{\rm path}$ at the TS are:
$$\mathbf{t}_{\rm TS} = \frac{\Delta s_2}{\Delta s_1 + \Delta s_2}\frac{\mathbf{x}_{\rm TS} - \mathbf{x}_R}{\Delta s_1} + \frac{\Delta s_1}{\Delta s_1 + \Delta s_2}\frac{\mathbf{x}_P - \mathbf{x}_{\rm TS}}{\Delta s_2}, \qquad \hat{\mathbf{t}}_{\rm TS} = \frac{\mathbf{t}_{\rm TS}}{\|\mathbf{t}_{\rm TS}\|},$$
$$\mathbf{k}_{\rm TS} = \frac{2}{\Delta s_1 + \Delta s_2}\left(\frac{\mathbf{x}_P - \mathbf{x}_{\rm TS}}{\Delta s_2} - \frac{\mathbf{x}_{\rm TS} - \mathbf{x}_R}{\Delta s_1}\right), \qquad \kappa_{\rm path} = \frac{\|\mathbf{k}_{\rm TS} - (\mathbf{k}_{\rm TS}\cdot\hat{\mathbf{t}}_{\rm TS})\hat{\mathbf{t}}_{\rm TS}\|}{\|\mathbf{t}_{\rm TS}\|^2}.$$
Because kinetic energy along any coupled path parameterized by the Cartesian displacement $r_{\rm H}$ of the transferring hydrogen satisfies $T = \frac{1}{2}\sum_A m_A \|\dot{\mathbf{r}}_A\|^2 = \frac{1}{2} m_{\rm eff}^{\rm (H)} \dot{r}_{\rm H}^2$, the H-normalized effective mass and coupled-vs-pure-H imaginary frequency scaling are:
$$m_{\rm eff}^{\rm (H)} = \frac{m_{\rm H}}{f_{\rm H_{xfer}}}, \qquad f_{\rm H_{xfer}} = \frac{m_{\rm H}\|\Delta\mathbf{r}_{\rm H}\|^2}{\sum_A m_A \|\Delta\mathbf{r}_A\|^2}, \qquad \frac{\omega^\ddagger_{\rm coupled}}{\omega^\ddagger_{\rm H\text{-}only}} = \sqrt{f_{\rm H_{xfer}}}.$$

**Summary of Extracted Active-Core Kinematics (verified in `verify.py` Section 1; geometry-derived quantities):**

| Pathway / State | $V^\ddagger$ / $\Delta E$ (kcal/mol) | $\Delta s_1$ / $\Delta s_2$ ($\text{amu}^{1/2}\text{\AA}$) | $s_Q/s_{\rm H}$ ($R\to\text{TS}$) | $t_Q$ | $f_{\rm H_{xfer}}$ ($R\to\text{TS}$ / $\hat{\mathbf{t}}_{\rm TS}$) | Heavy $R\to\text{TS}$: N / Fe / S (%) | $m_{\rm eff}^{\rm (H)}$ ($R\to\text{TS}$ / $\hat{\mathbf{t}}_{\rm TS}$, amu) | $\theta_{\rm H}$ ($^\circ$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **P1** `47(1/2)` | $26 / -15$ | $6.709 / 4.672$ | $8.60$ | $0.64$ | $1.34\% / 2.93\%$ | $65.3 / 14.2 / 18.7$ | $75.5 / 34.4$ | $49.8$ |
| **P1** `35(3/2)` | $28 / -14$ | $5.015 / 4.677$ | $7.22$ | $0.53$ | $1.88\% / 3.00\%$ | $80.4 / 9.1 / 8.1$ | $53.5 / 33.6$ | $30.3$ |
| **P1** `47(3/2)` | $29 / -14$ | $6.080 / 4.289$ | $9.54$ | $0.62$ | $1.09\% / 2.69\%$ | $66.9 / 15.0 / 16.6$ | $92.7 / 37.4$ | $41.1$ |
| **P2** `35(1/2)` | $34 / -30$ | $2.275 / 4.368$ | $2.67$ | $0.27$ | $12.33\% / 8.20\%$ | $26.1 / 54.8 / 5.6$ | $8.2 / 12.3$ | $95.5$ |
| **P2** `35(3/2)` | $32 / -37$ | $2.822 / 4.992$ | $3.25$ | $0.26$ | $8.64\% / 5.35\%$ | $23.7 / 60.8 / 5.5$ | $11.7 / 18.8$ | $110.5$ |
| **P2** `47(3/2)` | $32 / -37$ | $2.923 / 5.024$ | $3.30$ | $0.26$ | $8.42\% / 6.13\%$ | $26.5 / 55.5 / 7.5$ | $12.0 / 16.4$ | $101.0$ |
| **CTRL** `47(1)` | $21 / -26$ | $1.935 / 5.747$ | $1.14$ | $0.06$ | $43.43\% / 43.85\%$ | $5.2 / 23.5 / 25.4$ | $2.3 / 2.3$ | $35.3$ |

Three model-independent structural findings follow directly from these coordinates:
1. **Sequential post-TS second H transfer in Pathway 1:** `S2B–H368` stays fixed at $1.364\text{–}1.377\text{ \AA}$ at the TS and transfers only downhill after the saddle (`S2B–H368` $\to 2.202\text{–}2.339\text{ \AA}$). Simultaneously, `N422` ($N_a$) and `N424` ($N_b$) translate substantially to compress $d(\text{Fe7–N}_a)$ from $3.777\text{–}3.938\text{ \AA}$ to $2.891\text{–}2.987\text{ \AA}$ while stretching `Na–Nb` ($1.112\text{–}1.114 \to 1.165\text{–}1.181\text{ \AA}$).
2. **Octet-gated N–N rupture and Fe6 recoil in Pathway 2:** In reactant `S2BH-Fe2-brNH-NH2-Fe6H`, `N373` (`Nb`) is already 4-coordinate saturated ($\text{Fe6–NH}_2\text{–NH–Fe2}$). Forming `Nb–H365` requires an $S_N2$-like Walden inversion expelling `Na` (`N372–N373`: $1.363\text{–}1.382 \to 1.698\text{–}1.716 \to 2.679\text{–}2.748\text{ \AA}$) accompanied by recoil of `Fe6` (`55.93 amu`, $|\Delta\mathbf{r}_{\rm Fe6}| = 0.195\text{–}0.264\text{ \AA}$) toward `Cc`, contracting $r_{\rm Cc-Fe6}$ by $0.20\text{–}0.28\text{ \AA}$ ($2.181\text{–}2.231 \to 1.943\text{–}1.983\text{ \AA}$). Because `H365` already reaches $r_{\rm N_b-H} = 1.101\text{–}1.143\text{ \AA}$ at the TS, its post-TS displacement turns by $\theta_{\rm H} = 95.5^\circ\text{–}110.5^\circ$ as it rides along with the departing $\text{NH}_3$.
3. **Diagnostic contrast with the Control step (`Fe2-brNH2-Fe6H` $\to$ `Fe6NH3`):** Because no N–N bond ruptures, heavy atoms barely move pre-TS ($t_Q = 0.06$), leaving a symmetric H-transfer TS with $43.43\%$ pure-H inertia ($m_{\rm eff}^{\rm (H)} = 2.3\text{ amu}$). *(Scheme 1 prints $17\text{ kcal mol}^{-1}$ on `35(1)` with an explicit box noting "tunneling correction of $4\text{ kcal mol}^{-1}$ included here", giving classical $V^\ddagger = 21\text{ kcal mol}^{-1}$; `s002.pdf` pp. 435–452 supplies the `47, S=1` coordinates.)*

---

### 2. Conditional 1D Quantum Tunneling Benchmarks (Smooth Coupled-Arc vs Frozen-Heavy Limit)

Because Dance's SI contains no ab initio IRC profile or Hessian, our 1D calculations are explicitly **conditional benchmarks** illustrating how heavy-atom mass-weighted arc length controls 1D tunneling if the reaction proceeds along a smooth single-barrier 1D profile spanning $(-\Delta s_1, 0, +\Delta s_2)$ (with mass $\mu \equiv 1\text{ amu}$). The 1D quantum transmission coefficient is:
$$\kappa_{\rm 1D}(T) = \beta e^{\beta V_1} \int_{E_{\min}}^\infty P(E)\,e^{-\beta E}\,dE, \qquad \Delta\Delta G^\ddagger_{\rm tun}(T) = k_B T \ln \kappa_{\rm tun}(T),$$
where $V_1 = V^\ddagger$, $V_2 = V^\ddagger - \Delta E$, and $E_{\min} = \max(0, V_1 - V_2) = 0$. We evaluate $P(E)$ by two independent quantum solvers:
1. **Exact Analytic Asymmetric Eckart Barrier (Eckart 1930):** $V(s) = A y/(1+y) + B y/(1+y)^2$ with $y = e^{s/L_e}$, $A = V_1 - V_2$, $B = (\sqrt{V_1}+\sqrt{V_2})^2$, and peak curvature $F^\ddagger = (\omega^\ddagger)^2 = 2V_1 V_2/(B L_e^2)$,
   $$P_{\rm Eckart}(E) = \frac{\cosh[2\pi(\alpha_1+\alpha_2)] - \cosh[2\pi(\alpha_1-\alpha_2)]}{\cosh[2\pi(\alpha_1+\alpha_2)] + \cosh(2\pi\delta)},$$
   with $2\pi\alpha_1 = \frac{4\pi}{\hbar\omega^\ddagger}\sqrt{\frac{V_1 V_2 E}{B}}$, $2\pi\alpha_2 = \frac{4\pi}{\hbar\omega^\ddagger}\sqrt{\frac{V_1 V_2 (E+V_2-V_1)}{B}}$, and $2\pi\delta = \pi\sqrt{16 V_1 V_2/(\hbar\omega^\ddagger)^2 - 1}$.
2. **High-Accuracy 1D Numerical Schrödinger Scattering Solver (Log-Derivative Riccati Propagation):** Solving $-\frac{\hbar^2}{2}\psi'' + V(s)\psi = E\psi$ backward from $y(s_R) = i k_R$ via piecewise-constant hyperbolic/trigonometric Möbius updates tracking $\operatorname{Re}(y)$ and $\ln\operatorname{Im}(y)$ separately. On Eckart ($V_1=26, V_2=41, \nu^\ddagger=1500\text{ cm}^{-1}$), this reproduces $P_{\rm Eckart}(E)$ across $P \in [5\times 10^{-18}, 0.99]$ to maximum relative error $6.09\times 10^{-5}$.

Applying the numerical Schrödinger solver to the asymmetric cubic-Hermite barrier anchored directly to $(-\Delta s_1, 0, +\Delta s_2)$ matches analytic Eckart at the geometric-mean curvature $\nu_{\rm Hrm}$ within $< 0.1\text{–}3.6\%$ across all 7 structures. Under these smooth 1D barrier-width assumptions:
- **Pathway 1:** $\nu_{\rm Hrm} = 271\text{–}322\text{ cm}^{-1}$ ($T_c = 62.2\text{–}73.7\text{ K}$) $\implies$ $\kappa_{\rm 1D}(298.15\text{ K}) = 1.057\text{–}1.178$ ($1.610\text{–}2.058$ under a $2\times$-sharpened curvature sensitivity test; $\text{KIE}_{\rm MEP} = 1.003\text{–}1.005$).
- **Pathway 2:** $\nu_{\rm Hrm} = 476\text{–}576\text{ cm}^{-1}$ ($T_c = 109.0\text{–}132.0\text{ K}$) $\implies$ $\kappa_{\rm 1D}(298.15\text{ K}) = 1.260\text{–}1.640$ ($5.578\text{–}21.817$ if $2\times$-sharpened; $\text{KIE}_{\rm MEP} = 1.019\text{–}1.042$).
- **Frozen-heavy pure-H-arc benchmark ($m_{\rm heavy} \to \infty$):** Replacing $\Delta s_1 + \Delta s_2$ by the H-only arc $s_{{\rm H},1} + s_{{\rm H},2}$ gives $\kappa_{\rm Harc} = 4.25\times 10^5\text{–}7.35\times 10^7$ (P1) and $3.03\times 10^6\text{–}1.35\times 10^7$ (P2), quantifying a **$10^5\text{–}10^7$-fold kinematic mass-scaling suppression** along a 1D coupled path (compared with only $28.2\times$ in the Control step). Note that a genuine DFT IRC could exhibit a locally sharper H-dominated peak atop a flatter heavy-atom approach plateau, which is precisely why Section 3 moves to a 2D coupled corner-cutting sensitivity analysis.

---

### 3. Conditional 2D Multidimensional Corner-Cutting Sensitivity Study & Variational Inequalities

Because 1D MEP models forbid heavy–light corner-cutting (Marcus & Coltrin 1977), we project the active core into the orthonormal 2D mass-weighted subspace $(q, Q)$ spanned by the transferring H ($q$) and the collective heavy-atom displacement ($Q$, anchored to Dance's active-core chord $\Delta Q = s_{Q,\rm chord} = 8.083\text{–}9.122\text{ amu}^{1/2}\text{\AA}$ in P1 and $5.384\text{–}5.854\text{ amu}^{1/2}\text{\AA}$ in P2). Because $\nu_{\rm 2D}^\ddagger$, $f_{\rm iso}$, and $L_{\rm H}$ are not computed from DFT here, we map $\kappa_{\rm tun}(T)$ systematically across **two independent 2D PES families** as a conditional parametric sensitivity study:

1. **Model 1 — Heavy-Atom-Gated 2D Eckart-Reorganization PES (`GatedEckart2D`):**
   $$V(q, Q) = [1 - \sigma(q)]\,V_R(Q) + \sigma(q)\,V_P(Q) + B_{\rm H}\,\sigma(q)[1 - \sigma(q)], \qquad \sigma(q) = \frac{1}{1 + e^{-q/L_{\rm H}}},$$
   with $V_R(Q) = \frac{1}{2} F_Q Q^2$ and $V_P(Q) = \Delta E + \frac{1}{2} F_Q (Q - \Delta Q)^2$. Analytic properties:
   - For $f_{\rm iso} > 0$, the total reorganization sum satisfies $\lambda_Q + B_{\rm H} = (\sqrt{V_1} + \sqrt{V_2})^2$, where $\lambda_Q = \frac{1}{2} F_Q \Delta Q^2 = (\sqrt{E_{\rm gate}^{\rm iso}} + \sqrt{E_{\rm gate}^{\rm iso} - \Delta E})^2 \ge |\Delta E|$ fixes the isoenergetic heavy-atom crossing $V_R(Q_{\rm iso}) = V_P(Q_{\rm iso}) = E_{\rm gate}^{\rm iso} \equiv f_{\rm iso} V_1$. For the uncoupled zero-gating benchmark (`f_iso = 0.00`), the model sets $\lambda_Q = 0, \Delta Q_{\rm eff} = 0$ so that $Q$ decouples completely and the surface reduces identically to the pure 1D asymmetric Eckart barrier (distinct from the exothermic activationless limit $f_{\rm iso} \to 0^+$, where Marcus reorganization remains $\lambda_Q \to |\Delta E|$).
   - Closed-form index-1 saddle point at $s^\ddagger = \frac{\sqrt{V_1}}{\sqrt{V_1}+\sqrt{V_2}}$, $Q^\ddagger = s^\ddagger \Delta Q$, $q^\ddagger = L_{\rm H}\ln\!\frac{s^\ddagger}{1-s^\ddagger}$, with height $V(q^\ddagger, Q^\ddagger) = V_1$ and analytic Hessian.
   - **Closed-form turning curves:** At any energy $E < V_1$, the turning-curve equation $V(q, Q) = E$ is quadratic in $\sigma = \sigma(q)$,
     $$B_{\rm H}\sigma^2 - \big(V_P(Q) - V_R(Q) + B_{\rm H}\big)\sigma + \big(E - V_R(Q)\big) = 0,$$
     yielding exact analytic reactant and product turning points $q_{\rm in}(Q_1)$, $q_{\rm out}(Q_2)$ and implicit derivatives $dq_{\rm in}/dQ_1 = -\partial_Q V/\partial_q V$, $dq_{\rm out}/dQ_2 = -\partial_Q V/\partial_q V$.
   - We sweep the full grid: (i) **fixed 2D saddle curvature** $\nu_{\rm 2D}^\ddagger \in \{1400, 1800\}\text{ cm}^{-1}$ across $f_{\rm iso} \in \{0.00, 0.30, 0.50, 0.65, 0.80\}$, and (ii) **fixed assumed H-jump width** $L_{\rm H} \in \{0.15, 0.20\}\text{ amu}^{1/2}\text{\AA}$ (matching the gated H-jump $0.525\text{–}0.610\text{ \AA}$ vs full H arc) across $f_{\rm iso} \in \{0.00, 0.30, 0.50, 0.65, 0.80\}$.

2. **Model 2 — Calibrated Two-State Harmonic EVB PES (`CalibratedEVB2D`):**
   $$V_{\rm EVB}(q, Q) = \frac{V_R + V_P}{2} - \sqrt{\left(\frac{V_R - V_P}{2}\right)^2 + \Delta_{\rm el}^2} - V_{\min},$$
   anchored to Dance's full H arc $\Delta q = s_{{\rm H},1} + s_{{\rm H},2}$, heavy chord $\Delta Q$, bare H stretch $\nu_q = 2000\text{ cm}^{-1}$, and calibrated to $(V_1, \Delta E, V_{\rm heavy}(Q^\ddagger) = f_{\rm gate} V_1)$ across $f_{\rm gate} \in \{0.40, 0.55, 0.70, 0.85\}$.

#### Four Multidimensional Tunneling Methods & Variational Ordering Relations (Corrected)

On `GatedEckart2D`, we evaluate four multidimensional methods:
1. **ZCT:** Converged WKB action $W_{\rm ZCT}(E)$ along the 2D steepest-descent MEP ($\Delta s = 0.006$), using cubic-spline turning-point root finding (`brentq`) and 64-point Gauss–Legendre quadrature.
2. **LCT:** Numerical optimization of the straight-line corner-cutting chord action $W_{\rm LCT}(E)$ over turning points $(Q_1, Q_2)$ using closed-form turning points $q_{\rm in}(Q_1), q_{\rm out}(Q_2)$, 64-point Gauss–Legendre quadrature, and multi-start L-BFGS-B.
3. **Converged Microcanonical 2D Maupertuis–Jacobi Instanton (`2Dinst`):** Global minimization of $W_{\rm 2D}(E) = \inf_{\gamma:\mathcal{R}_E\to\mathcal{P}_E}\int_\gamma \sqrt{2(V-E)}\,\|d\mathbf{z}\|$ using a **gauge-fixed, $1/m$-preconditioned monotonic-$q$ spectral turning-point parameterization**,
   $$q(t) = (1-t)\,q_{\rm in}(Q_1) + t\,q_{\rm out}(Q_2), \qquad Q(t) = (1-t)\,Q_1 + t\,Q_2 + \sum_{m=1}^{K} \frac{y_m}{m} \sin(m\pi t), \quad t \in [0, 1],$$
   initialized at the LCT optimum $(Q_1^{\rm LCT}, Q_2^{\rm LCT}, \mathbf{0})$ with analytic gradients and 64-point Gauss–Legendre quadrature ($K = 6$, satisfying strict variational nesting $W_{K=10}(E) \le W_{K=6}(E)$ to machine precision and verified against $K = 10$ to relative error $7.58\times 10^{-6}$ in $\kappa_{\rm 2D}$ on `P2 35(1/2), f_iso = 0.30`). All three microcanonical actions are thermally integrated via the identical 1D Kemble transmission integral $\kappa(T) = \beta e^{\beta V_1}\int [1 + e^{2W(E)/\hbar}]^{-1} e^{-\beta E}\,dE$ with monotone PCHIP interpolation of $W(E)$ on a 23-point energy grid.
4. **Direct Canonical 2D Ring-Polymer Instanton (`RPI`, Richardson 2018):** Damped Newton–Raphson solution of $\nabla S_E[\mathbf{z}_0,\dots,\mathbf{z}_N] = \mathbf{0}$ ($\|\nabla S_E\| < 10^{-8}$) on an $N = 48$ half-ring discretization (full closed ring $P = 96$; bead convergence verified against $N = 96$, $P = 192$ to $0.22\%$ in $\kappa_{\rm RPI}$ and $0.0046\%$ in $S_E/\hbar$), computing the discrete 2D fluctuation-determinant rate enhancement:
   $$\kappa_{\rm RPI}(T) = \sqrt{\frac{2\pi P B_P}{\beta\hbar^2}}\,\left[\frac{\prod_{j=1}^{2P-1} \eta_j^{\rm ref}}{\prod_{j=1}^{2P-1} |\eta_j^{\rm inst}|}\right]^{1/2} \exp\!\left(\beta V_1 - \frac{S_E^{\rm RPI}}{\hbar}\right), \qquad B_P = \sum_{k=0}^{P-1} \|\mathbf{z}_{k+1} - \mathbf{z}_k\|^2.$$

**Variational Ordering Relations (Correction of Earlier Statement):**
We explicitly correct the erroneous claim that $\kappa_{\rm ZCT} \le \kappa_{\rm LCT} \le \kappa_{\text{2D instanton}}$ holds everywhere. The exact mathematical relations are:
- **What strictly holds (microcanonical action minimization & Legendre duality):** Because both the MEP segment ($\gamma_{\rm ZCT}$) and every straight-line chord ($\gamma_{\rm LCT}$) belong to the admissible path family connecting $\mathcal{R}_E$ to $\mathcal{P}_E$,
  $$W_{\rm 2D}(E) \;\le\; \min\!\big(W_{\rm ZCT}(E),\, W_{\rm LCT}(E)\big) \quad \forall\, E < V_1 \;\;\Longrightarrow\;\; \max\!\big(\kappa_{\rm ZCT}(T),\, \kappa_{\rm LCT}(T)\big) \;\le\; \kappa_{\rm 2D,micro}(T)$$
  under the same 1D Kemble transmission formula. Likewise, the continuum canonical RPI Euclidean action satisfies the exact Legendre identity $S_E^{\rm RPI}(\beta)/\hbar = \min_E[\beta E + 2 W_{\rm 2D}(E)/\hbar] \le \min_E[\beta E + 2 W_{\rm LCT}(E)/\hbar]$. In `verify.py` Section 3B, $W_{\rm 2D}(E) \le \min(W_{\rm ZCT}, W_{\rm LCT})$ holds at every energy to $< 10^{-6}$, and discrete $S_E^{\rm RPI}/\hbar$ ($N=48$) matches $\beta E_{\rm RPI} + 2 W_{\rm 2D}(E_{\rm RPI})/\hbar$ to $0.002\text{–}0.012\%$ across all 15 cases (and Richardson-extrapolated $N=48\to 96$ matches to $10^{-4}$: `54.1432` vs `54.1432`).
- **What does NOT hold universally:**
  1. **$\kappa_{\rm ZCT} \le \kappa_{\rm LCT}$ is not a universal theorem:** Neither the curved MEP nor straight-line chords nest inside the other; on non-convex or S-shaped ridges, straight chords can exceed the MEP action. (On our convexly coupled 2D surfaces, corner-cutting produces $\kappa_{\rm ZCT} < \kappa_{\rm LCT}$ across the sensitivity grid, but this is a surface-specific property, not a general inequality.)
  2. **Neither direction of $\kappa_{\rm LCT} \lessgtr \kappa_{\rm RPI}$ holds universally:** Although $S_E^{\rm RPI}/\hbar$ minimizes the Euclidean action, the canonical 2D RPI rate $\kappa_{\rm RPI}$ differs from 1D-Kemble microcanonical `LCT` by (a) the **2D transverse fluctuation determinant** (orthogonal-mode stability ratio along the curved tunneling orbit relative to the saddle) and (b) the **steepest-descent thermal prefactor** (which diverges as $(T_c - T)^{-1/2}$ as $T \to T_c^-$). On all 12 coupled ($f_{\rm iso} > 0$) rows of Table 3B at $T = 298.15\text{ K}$ and $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, transverse stiffening along the tunneling orbit lowers $\kappa_{\rm RPI}$ by $13\text{–}26\%$ below $\kappa_{\rm 2D,micro}$, outweighing the small ($0.1\text{–}1.7\%$) curved-path action gain over LCT and yielding **$\kappa_{\rm RPI} < \kappa_{\rm LCT}$** (e.g., for `P2 35(1/2)`, $f_{\rm iso} = 0.30$: $\kappa_{\rm ZCT} = 331.87$, $\kappa_{\rm LCT} = 437.89$, $\kappa_{\rm 2D,micro} = 440.55$, while $\kappa_{\rm RPI} = 369.57 < \kappa_{\rm LCT}$, and $\kappa_{\rm RPI} < \kappa_{\rm ZCT}$ at higher gating $f_{\rm iso} \ge 0.50$ in P1 and $f_{\rm iso} \ge 0.65\text{–}0.80$ in P2). Conversely, as verified in `verify.py` Section 3A on the **exact same coupled PES** (`P2 35(1/2)`, $f_{\rm iso} = 0.30$, $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$, $T_c = 412.2\text{ K}$), $\kappa_{\rm RPI} / \kappa_{\rm LCT}$ reverses sign at **both** ends of the temperature axis: in deep tunneling ($T = 90\text{ K}$), the curved-path action advantage $\exp[2(W_{\rm LCT}-W_{\rm 2D})/\hbar]$ overcomes the fluctuation determinant ($\kappa_{\rm RPI}/\kappa_{\rm LCT} = 1.303 > 1$), while approaching crossover ($T = 380\text{ K}$), the $(T_c - T)^{-1/2}$ steepest-descent prefactor also gives $\kappa_{\rm RPI}/\kappa_{\rm LCT} = 1.390 > 1$.

*(Diagnostic note on the previous numerical artifact: in the earlier version, `P2 35(1/2)` at $f_{\rm iso}=0.30$ exhibited `LCT = 414.52 > 2Dinst = 408.20` purely because the unconstrained penalized Dijkstra-spline optimizer had vanishing gradients when endpoints drifted into $V < E$, stalling above the true geodesic; the closed-form turning-point spectral solver removes that artifact, yielding `LCT = 437.89 < 2Dinst = 440.55` alongside `RPI = 369.57`.)*

**Key Quantitative Patterns in the 2D Sensitivity Study (Sections 3B–3E):**
- In every coupled row of Table 3B at $298.15\text{ K}$, the optimal 2D instanton climbs thermally in $Q$ close to $Q^\ddagger$ ($Q_{\rm in} = 3.83\text{–}3.93$ in P1 where $Q^\ddagger = 4.04$; $Q_{\rm in} = 2.05\text{–}2.17$ in P2 where $Q^\ddagger = 2.27\text{–}2.37$), tunneling only $\Delta Q_{\rm tun} = 0.06\text{–}0.30\text{ amu}^{1/2}\text{\AA}$ in the heavy coordinate while H cuts across $q$.
- Raising assumed $f_{\rm iso}$ from $0 \to 0.30 \to 0.50 \to 0.80$ at fixed $\nu_{\rm 2D}^\ddagger = 1800\text{ cm}^{-1}$ lowers $\kappa_{\rm 2D,micro}$ from $905 \to 148 \to 67.3 \to 17.8$ (RPI: $916 \to 129 \to 56.4 \to 14.6$) in P1 `47(1/2)`, from $3122 \to 343 \to 170 \to 62.7$ (RPI: $3151 \to 287 \to 134 \to 46.5$) in P2 `35(3/2)`, and from $4088 \to 441 \to 211 \to 77.5$ (RPI: $4125 \to 370 \to 166 \to 57.0$) in P2 `35(1/2)`.
- At fixed sharp H-jump width $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$, raising $f_{\rm iso}$ from $0 \to 0.30 \to 0.50 \to 0.80$ collapses $\kappa_{\rm 2D}$ by $4\text{–}10$ orders of magnitude: $3.39\times 10^7 \to 1.89\times 10^3 \to 85.8 \to 4.44$ in P1 `47(1/2)` and $1.42\times 10^{11} \to 6.26\times 10^4 \to 991 \to 15.6$ in P2 `35(3/2)`.
- **PES-form cross-check (`CalibratedEVB2D`):** At $f_{\rm gate} = 0.55$, EVB 2D RPI gives $\kappa = 53.67$ ($\Delta\Delta G^\ddagger = 2.36\text{ kcal mol}^{-1}$) for P1 and $185.88$ ($3.10\text{ kcal mol}^{-1}$) for P2 `35(1/2)`, closely matching `GatedEckart2D` at $f_{\rm iso} = 0.55, 1800\text{ cm}^{-1}$ ($54.77$ and $177.2$). At lower gating $f_{\rm gate} = 0.40$, EVB RPI rises to $369.74$ (P1) and $2499.01$ (P2).

---

### 4. Heavy-Atom-Gating Ceiling (Conditioned on $E_{\rm gate}^{\rm iso}$), Morse Heuristics, and KIE Falsification

**Proposition (Heavy-Atom-Gating Ceiling — Exact Functional Bound, Numerically Conditional on $E_{\rm gate}^{\rm iso}$).** Let $V(\mathbf{q}, \mathbf{Q})$ be any smooth Born–Oppenheimer PES partitioned into light H coordinate(s) $\mathbf{q}$ and heavy-atom coordinates $\mathbf{Q}$, with reactant minimum $0$, saddle height $V^\ddagger$, and adiabatic reactant/product heavy-atom floors $V_R(\mathbf{Q}) = \min_{\mathbf{q}\in\Omega_R} V(\mathbf{q},\mathbf{Q})$ and $V_P(\mathbf{Q}) = \min_{\mathbf{q}\in\Omega_P} V(\mathbf{q},\mathbf{Q})$. Define the **isoenergetic heavy-atom gating threshold**
$$E_{\rm gate}^{\rm iso} \equiv \min_{\mathbf{Q}}\max\!\big(V_R(\mathbf{Q}),\, V_P(\mathbf{Q})\big).$$
For any tunneling trajectory without heavy-atom tunneling ($\Delta\mathbf{Q}_{\rm forb} = \mathbf{0}$), energy conservation restricts tunneling to $E \ge E_{\rm gate}^{\rm iso}$. Even in the singular $m_{\rm H} \to 0$ limit ($P_{\rm H}(E) \equiv 1$ for all $E \ge E_{\rm gate}^{\rm iso}$),
$$\kappa_{\rm tun}^{\rm no\text{-}heavy\text{-}tun}(T) = \beta e^{\beta V^\ddagger}\int_{E_{\rm gate}^{\rm iso}}^\infty P_{\rm H}(E)\,e^{-\beta E}\,dE \;\le\; \exp\!\Big(\beta\big(V^\ddagger - E_{\rm gate}^{\rm iso}\big)\Big) \;\Longleftrightarrow\; \Delta G^\ddagger_{\rm eff}(T) \ge E_{\rm gate}^{\rm iso}.$$
For finite $m_{\rm H} = 1.0078\text{ amu}$, writing $E = E_{\rm gate}^{\rm iso} + \epsilon_{\rm H}$ tightens this to $\kappa_{\rm tun}^{\rm no\text{-}heavy\text{-}tun}(T) \le \kappa_{\rm 1D,H}(T;\, V^\ddagger - E_{\rm gate}^{\rm iso}, \nu_{\rm H}^\ddagger)$, while heavy-atom tunneling below $E_{\rm gate}^{\rm iso}$ adds a modest factor ($\sim 1.1\text{–}1.5$) when $T_{c,Q} \ll T$.

**Crucial Conditionality:** Although the functional inequality above does not depend on the shape of the H-transfer barrier above $E_{\rm gate}^{\rm iso}$, **its numerical value is NOT PES-independent until $E_{\rm gate}^{\rm iso}$ is computed from electronic structure on Dance's structures** (e.g., via a constrained heavy-atom scan or IRC on the Table S2 models). Section 4A of `verify.py` tabulates this dependence explicitly:
- At $298.15\text{ K}$, the singular $m_{\rm H}\to 0$ gating ceiling alone forbids $k_{\rm quant} \ge 1.0\text{ s}^{-1}$ ($\Delta G^\ddagger_{\rm eff} \le 17.45\text{ kcal mol}^{-1}$) **if and only if** $E_{\rm gate}^{\rm iso} > 17.45\text{ kcal mol}^{-1}$, corresponding to $f_{\rm iso} > 0.671$ (P1 `47(1/2)`), $> 0.602$ (P1 `47(3/2)`), $> 0.545$ (P2 `35(3/2)`), and $> 0.513$ (P2 `35(1/2)`).
- Below those thresholds (e.g., at $f_{\rm iso} = 0.30$, where the singular ceiling is $2.19\times 10^{13}$ for P1 `47(1/2)` and $2.63\times 10^{16}\text{–}2.79\times 10^{17}$ for P2), the gating ceiling alone does not exclude $1.0\text{ s}^{-1}$; instead, finite H mass (via assumed $\nu_{\rm 2D}^\ddagger$ or $L_{\rm H}$) and the KIE falsification bound govern the rate.

**Heuristic Gas-Phase Morse Benchmarks (Order-of-Magnitude Context Only, NOT Ab Initio $E_{\rm gate}^{\rm iso}$):**
- **Pathway 1:** Stretching an isolated $\text{N}\equiv\text{N}$ triple bond ($D_e = 228\text{ kcal mol}^{-1}$, $\nu = 2359\text{ cm}^{-1}$, $k = 3304\text{ kcal mol}^{-1}\text{\AA}^{-2}$) by $+0.069\text{ \AA}$ (the `47(1/2)` $R\to\text{TS}$ stretch; $+0.051\text{ to }+0.069\text{ \AA}$ across P1) costs $E_{\rm Morse} = 6.55\text{ kcal mol}^{-1}$ ($25.2\%$ of $V^\ddagger = 26\text{ kcal mol}^{-1}$), before Fe–N / Fe–S / Fe–Cc reorganization; Marcus minimum reorganization is $\lambda_{\min} = (\sqrt{26}+\sqrt{41})^2 = 132.3\text{ kcal mol}^{-1}$. Notice that $25.2\%$ does *not* derive $f_{\rm iso} \ge 0.45$, which is why we keep $f_{\rm iso} = 0.30$ (and down to $0$) explicitly in all sensitivity tables.
- **Pathway 2:** Stretching an isolated $\text{N–N}$ single bond ($D_e = 65\text{ kcal mol}^{-1}$, $\nu = 1050\text{ cm}^{-1}$, $k = 655\text{ kcal mol}^{-1}\text{\AA}^{-2}$) by $+0.340\text{ \AA}$ (the mean stretch of the two $V^\ddagger = 32\text{ kcal mol}^{-1}$ states: $+0.353\text{ \AA}$ in `35(3/2)` and $+0.328\text{ \AA}$ in `47(3/2)`; $+0.316\text{ \AA}$ in `35(1/2)`) costs $E_{\rm Morse} = 18.52\text{ kcal mol}^{-1}$ ($57.9\%$ of $V^\ddagger = 32\text{ kcal mol}^{-1}$), and $\lambda_{\min} = (\sqrt{32}+\sqrt{69})^2 = 195.0\text{ kcal mol}^{-1}$. While suggestive of substantial heavy-atom gating, the actual $E_{\rm gate}^{\rm iso}$ on FeMo-co requires an electronic-structure calculation.

**Clarification of Dance's AADH Analogy and Zero-Gating KIE Falsification Bound:**
Dance (2026a, Section 6.6) referenced Masgrau et al. (2006) (AADH, tunneling $\sim 10\text{ kcal mol}^{-1}$ below the barrier top) and estimated barrier reductions directly from $V^\ddagger - E^*$. Because transmission at the representative tunneling energy $E^*$ is exponentially small ($P(E^*) \approx e^{-2W(E^*)/\hbar}$), the actual effective activation free-energy lowering is strictly smaller:
$$\Delta\Delta G^\ddagger_{\rm tun} \approx (V^\ddagger - E^*) - k_B T \cdot \frac{2W(E^*)}{\hbar} \ll V^\ddagger - E^*.$$
Finally, even in the zero-gating pure-H Eckart limit ($f_{\rm iso} = 0$), forcing $k_{\rm quant}(298.15\text{ K}) = 1.0\text{ s}^{-1}$ requires $\nu_{\rm H}^\ddagger \ge 2540\text{–}2950\text{ cm}^{-1}$ ($T_c = 582\text{–}675\text{ K}$, P1) and $\ge 3280\text{–}3541\text{ cm}^{-1}$ ($T_c = 751\text{–}811\text{ K}$, P2), which simultaneously forces $\text{KIE}_{\rm tun} = 1.98\times 10^3\text{ to }1.98\times 10^4$ — contradicting the measured insensitivity of total Mo-nitrogenase product-formation rate to $\text{D}_2\text{O}$ (MacArdle & Rees 2022, `PMC9706557`).

## Verification

The standalone verification script `/workspace/submission/PC-008188/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, zero external files; embeds uniform active-core coordinates from Dance 2026a `CBIC-27-e70429-s002.pdf` rounded to $10^{-5}\text{ \AA}$) was executed from `/tmp` with `PYTHONPATH=""` under Python 3.12.16, `numpy 2.2.6`, and `scipy 1.15.3` with strict warning checking (`-W error`):

```bash
cd /tmp && PYTHONPATH="" python3 -u -W error /workspace/submission/PC-008188/verify.py
```

Observed output (exit code `0`, zero warnings, elapsed `89.90 s`):

```text
==================================================================================================
SECTION 1: EXACT MASS-WEIGHTED KINEMATICS & INERTIA DECOMPOSITION (DANCE 2026a SI)
==================================================================================================

[P1_47_1/2] V1=26.0, dE=-15.0 kcal/mol | Core N=24 (Full N=490)
  MW arc (core): s1=6.709, s2=4.672, s1+s2=11.381, chord=9.236 amu^(1/2)*A [Full model: s1=7.248, s2=7.284; core/full s1^2=85.7%]
  H vs Heavy (core): sH(R->TS)=0.775, sH(TS->P)=0.819, sQ(R->TS)=6.664, sQ(R->P)=9.122 | sQ/sH(R->TS)=8.60 | t_Q=0.64 | ang_H=49.8 deg
  R->TS inertia (% of s1^2): H366= 1.34%, allH= 1.51%, N= 65.3%, Fe= 14.2%, S= 18.7% | m_eff^(H)=75.5 amu
  TS tangent (% of t_hat^2): H366= 2.93%, allH= 5.24%, N= 38.3%, Fe= 32.1%, S= 23.0% | m_eff_tan=34.4 amu | kappa_path=0.314
  Bonds: Fe144-H366=1.502->1.789->2.774 A | N422-H366=2.796->1.308->1.033 A | D-A=3.938->2.891->3.217 A | ang(D-H-A)=130.3->137.4->106.1 deg | dr_H_gated=0.525 A
  P1 secondary: S2B-H368=1.366->1.369->2.202 A (untransferred at TS!) | Na-Nb=1.112->1.181->1.326 A

[P1_35_3/2] V1=28.0, dE=-14.0 kcal/mol | Core N=24 (Full N=490)
  MW arc (core): s1=5.015, s2=4.677, s1+s2=9.691, chord=8.206 amu^(1/2)*A [Full model: s1=5.271, s2=6.867; core/full s1^2=90.5%]
  H vs Heavy (core): sH(R->TS)=0.688, sH(TS->P)=0.773, sQ(R->TS)=4.967, sQ(R->P)=8.083 | sQ/sH(R->TS)=7.22 | t_Q=0.53 | ang_H=30.3 deg
  R->TS inertia (% of s1^2): H366= 1.88%, allH= 1.93%, N= 80.4%, Fe=  9.1%, S=  8.1% | m_eff^(H)=53.5 amu
  TS tangent (% of t_hat^2): H366= 3.00%, allH= 4.47%, N= 53.9%, Fe= 24.7%, S= 16.0% | m_eff_tan=33.6 amu | kappa_path=0.306
  Bonds: Fe144-H366=1.473->1.812->2.790 A | N422-H366=2.542->1.332->1.029 A | D-A=3.802->2.987->3.231 A | ang(D-H-A)=141.0->143.1->106.1 deg | dr_H_gated=0.610 A
  P1 secondary: S2B-H368=1.364->1.377->2.339 A (untransferred at TS!) | Na-Nb=1.114->1.165->1.329 A

[P1_47_3/2] V1=29.0, dE=-14.0 kcal/mol | Core N=24 (Full N=490)
  MW arc (core): s1=6.080, s2=4.289, s1+s2=10.369, chord=9.005 amu^(1/2)*A [Full model: s1=6.480, s2=7.324; core/full s1^2=88.0%]
  H vs Heavy (core): sH(R->TS)=0.634, sH(TS->P)=0.784, sQ(R->TS)=6.047, sQ(R->P)=8.907 | sQ/sH(R->TS)=9.54 | t_Q=0.62 | ang_H=41.1 deg
  R->TS inertia (% of s1^2): H366= 1.09%, allH= 1.11%, N= 66.9%, Fe= 15.0%, S= 16.6% | m_eff^(H)=92.7 amu
  TS tangent (% of t_hat^2): H366= 2.69%, allH= 4.84%, N= 45.7%, Fe= 28.4%, S= 20.1% | m_eff_tan=37.4 amu | kappa_path=0.256
  Bonds: Fe144-H366=1.486->1.774->2.744 A | N422-H366=2.480->1.332->1.030 A | D-A=3.777->2.931->3.207 A | ang(D-H-A)=143.3->140.9->107.5 deg | dr_H_gated=0.556 A
  P1 secondary: S2B-H368=1.364->1.364->2.272 A (untransferred at TS!) | Na-Nb=1.113->1.177->1.327 A

[P2_35_1/2] V1=34.0, dE=-30.0 kcal/mol | Core N=25 (Full N=491)
  MW arc (core): s1=2.275, s2=4.368, s1+s2=6.643, chord=5.538 amu^(1/2)*A [Full model: s1=2.566, s2=4.826; core/full s1^2=78.6%]
  H vs Heavy (core): sH(R->TS)=0.799, sH(TS->P)=1.101, sQ(R->TS)=2.130, sQ(R->P)=5.384 | sQ/sH(R->TS)=2.67 | t_Q=0.27 | ang_H=95.5 deg
  R->TS inertia (% of s1^2): H365=12.33%, allH=12.74%, N= 26.1%, Fe= 54.8%, S=  5.6% | m_eff^(H)=8.2 amu
  TS tangent (% of t_hat^2): H365= 8.20%, allH= 9.66%, N= 53.4%, Fe= 33.1%, S=  3.3% | m_eff_tan=12.3 amu | kappa_path=0.492
  Bonds: Fe145-H365=1.508->1.754->2.792 A | N373-H365=2.153->1.143->1.023 A | D-A=1.898->1.939->2.100 A | ang(D-H-A)=59.4->81.1->39.1 deg | dr_H_gated=0.256 A
  P2 heavy-bond rupture: Na-Nb=1.382->1.698->2.679 A | Cc-Fe6=2.181->1.983->2.003 A | |dr(Fe6)|=0.195 A

[P2_35_3/2] V1=32.0, dE=-37.0 kcal/mol | Core N=25 (Full N=491)
  MW arc (core): s1=2.822, s2=4.992, s1+s2=7.814, chord=5.955 amu^(1/2)*A [Full model: s1=3.162, s2=5.509; core/full s1^2=79.7%]
  H vs Heavy (core): sH(R->TS)=0.830, sH(TS->P)=1.058, sQ(R->TS)=2.698, sQ(R->P)=5.854 | sQ/sH(R->TS)=3.25 | t_Q=0.26 | ang_H=110.5 deg
  R->TS inertia (% of s1^2): H365= 8.64%, allH= 8.93%, N= 23.7%, Fe= 60.8%, S=  5.5% | m_eff^(H)=11.7 amu
  TS tangent (% of t_hat^2): H365= 5.35%, allH= 7.34%, N= 57.8%, Fe= 31.6%, S=  2.7% | m_eff_tan=18.8 amu | kappa_path=0.576
  Bonds: Fe145-H365=1.515->1.804->2.648 A | N373-H365=2.228->1.130->1.025 A | D-A=1.903->1.988->2.074 A | ang(D-H-A)=57.4->81.8->46.1 deg | dr_H_gated=0.293 A
  P2 heavy-bond rupture: Na-Nb=1.363->1.716->2.748 A | Cc-Fe6=2.231->1.953->2.079 A | |dr(Fe6)|=0.264 A

[P2_47_3/2] V1=32.0, dE=-37.0 kcal/mol | Core N=25 (Full N=491)
  MW arc (core): s1=2.923, s2=5.024, s1+s2=7.947, chord=5.959 amu^(1/2)*A [Full model: s1=3.149, s2=5.391; core/full s1^2=86.1%]
  H vs Heavy (core): sH(R->TS)=0.848, sH(TS->P)=1.100, sQ(R->TS)=2.797, sQ(R->P)=5.826 | sQ/sH(R->TS)=3.30 | t_Q=0.26 | ang_H=101.0 deg
  R->TS inertia (% of s1^2): H365= 8.42%, allH= 9.40%, N= 26.5%, Fe= 55.5%, S=  7.5% | m_eff^(H)=12.0 amu
  TS tangent (% of t_hat^2): H365= 6.13%, allH= 8.50%, N= 58.7%, Fe= 29.5%, S=  2.3% | m_eff_tan=16.4 amu | kappa_path=0.596
  Bonds: Fe145-H365=1.530->1.811->2.752 A | N373-H365=2.240->1.101->1.024 A | D-A=1.890->2.004->2.058 A | ang(D-H-A)=56.5->83.2->38.9 deg | dr_H_gated=0.282 A
  P2 heavy-bond rupture: Na-Nb=1.375->1.703->2.721 A | Cc-Fe6=2.224->1.943->2.070 A | |dr(Fe6)|=0.262 A

[CTRL_47_1] V1=21.0, dE=-26.0 kcal/mol | Core N=23 (Full N=486)
  MW arc (core): s1=1.935, s2=5.747, s1+s2=7.681, chord=6.227 amu^(1/2)*A [Full model: s1=2.667, s2=6.885; core/full s1^2=52.6%]
  H vs Heavy (core): sH(R->TS)=1.275, sH(TS->P)=1.200, sQ(R->TS)=1.455, sQ(R->P)=5.763 | sQ/sH(R->TS)=1.14 | t_Q=0.06 | ang_H=35.3 deg
  R->TS inertia (% of s1^2): H367=43.43%, allH=45.71%, N=  5.2%, Fe= 23.5%, S= 25.4% | m_eff^(H)=2.3 amu
  TS tangent (% of t_hat^2): H367=43.85%, allH=45.72%, N=  4.7%, Fe= 30.9%, S= 18.5% | m_eff_tan=2.3 amu | kappa_path=0.487
  Bonds: Fe145-H367=1.502->1.530->2.626 A | N370-H367=2.556->1.549->1.022 A | D-A=1.984->2.025->2.090 A | ang(D-H-A)=50.8->82.2->48.3 deg | dr_H_gated=0.524 A

==================================================================================================
SECTION 2: CONDITIONAL 1D QUANTUM TUNNELING BENCHMARKS (SMOOTH BARRIER WIDTHS VS PURE-H ARC)
==================================================================================================
  1D Schrodinger vs Analytic Eckart (P = 5e-18 to 0.99): max_rel_err = 6.09e-05 [PASS]

  Conditional 1D Coupled-Arc vs Frozen-Heavy Pure-H-Arc Benchmarks at T = 298.15 K:
  (Barrier widths modeled from R-TS-P mass-weighted arcs; no DFT IRC/Hessian available)
  State       nu_Hrm  Tc(K)  SchHrm  EckHrm   Eck5%   Eck2x  KIEMEP | nuHarc     k_Harc   Suppress
  P1_47_1/2      271   62.2   1.057   1.076   1.119   1.610   1.003 |   2382   4.25e+05   3.80e+05
  P1_35_3/2      322   73.7   1.105   1.109   1.178   2.058   1.005 |   2668   1.45e+07   1.23e+07
  P1_47_3/2      310   70.9   1.083   1.101   1.159   1.898   1.004 |   2790   7.35e+07   6.34e+07
  P2_35_1/2      576  132.0   1.414   1.414   1.640  21.817   1.042 |   2375   1.35e+07   8.25e+06
  P2_35_3/2      486  111.2   1.281   1.273   1.414   6.077   1.019 |   2385   7.34e+06   5.19e+06
  P2_47_3/2      476  109.0   1.268   1.260   1.397   5.578   1.021 |   2312   3.03e+06   2.17e+06
  CTRL_47_1      447  102.4   1.182   1.226   1.264   2.934   1.076 |   1485   3.57e+01   2.82e+01

==================================================================================================
SECTION 3: CONDITIONAL 2D MULTIDIMENSIONAL SENSITIVITY STUDY (ZCT, LCT, 2D-MICRO, 2D-RPI, EVB)
==================================================================================================
  3A. Converged 2D RPI & Spectral Geodesic Validation (T = 298.15 K):
      1D Eckart (V1=26, V2=41, nu=1800): N=48 S=39.9432, k_RPI=916.08; N=96 S=39.9462, k_RPI=913.68 vs Exact=963.06 (ratio=0.949)
      Coupled P2_35_1/2 (f_iso=0.30, 1800 cm^-1): k_2D(K=6)=440.549 vs k_2D(K=10)=440.552 (rel=7.58e-06)
      Bead convergence: N=48 (S=54.1398, k_RPI=369.57), N=96 (S=54.1423, k_RPI=368.77), S_Rich=54.1432 vs S_leg=54.1432 [PASS]
      RPI/LCT non-universality on same PES: T=90 K -> 1.303 (>1); T=298.15 K -> 0.844 (<1); T=380 K -> 1.390 (>1) [PASS]

  3B. Conditional 2D Sensitivity at Fixed Saddle Curvature nu_2D# = 1800 & 1400 cm^-1 (T = 298.15 K):
      [Exact invariants verified: W_2D(E) <= min(W_ZCT(E), W_LCT(E)), max(ZCT,LCT) <= 2Dinst,
       and S_RPI/hbar = min_E(beta*E + 2*W_2D); on these 12 coupled rows at 298.15 K, RPI < LCT via
       2D transverse fluctuation det (not universal across all T/PES; see bidirectional check in 3A)]

  --- Fixed 2D Saddle Curvature nu_2D# = 1800 cm^-1 (Tc = 412.2 K) ---

  [P1_47_1/2] V1=26, dE=-15 kcal/mol, dQ_core=9.122 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00   905.43   905.43   905.43   4.03   916.08  39.943  39.947   90.36  0.00-> 0.00
   0.30   7.80   127.57   147.97   148.13   2.96   129.05  41.522  41.525   18.60  3.83-> 3.89
   0.50  13.00    57.81    67.09    67.26   2.49    56.43  42.149  42.150    9.60  3.88-> 3.96
   0.65  16.90    31.03    35.59    35.74   2.12    29.51  42.612  42.613    5.76  3.91-> 4.01
   0.80  20.80    15.68    17.64    17.76   1.70    14.61  43.070  43.071    3.33  3.93-> 4.06

  [P2_35_3/2] V1=32, dE=-37 kcal/mol, dQ_core=5.854 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00  3121.51  3121.51  3121.51   4.77  3150.50  48.933  48.938  276.37  0.00-> 0.00
   0.30   9.60   237.48   340.43   342.89   3.46   286.96  50.980  50.983   35.78  2.13-> 2.28
   0.50  16.00   122.48   167.89   169.79   3.04   133.82  51.602  51.604   18.18  2.15-> 2.35
   0.65  20.80    77.94   100.63   102.07   2.74    77.19  52.043  52.045   10.87  2.16-> 2.40
   0.80  25.60    51.40    61.69    62.72   2.45    46.46  52.458  52.460    6.32  2.17-> 2.45

  [P2_35_1/2] V1=34, dE=-30 kcal/mol, dQ_core=5.384 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00  4088.38  4088.38  4088.38   4.93  4125.36  52.073  52.079  355.61 -0.00->-0.00
   0.30  10.20   331.87   437.89   440.55   3.61   369.57  54.140  54.143   44.56  2.05-> 2.21
   0.50  17.00   162.72   209.28   211.33   3.17   166.23  54.798  54.801   21.76  2.06-> 2.28
   0.65  22.10   100.26   124.08   125.63   2.86    94.54  55.258  55.260   12.72  2.07-> 2.32
   0.80  27.20    64.74    76.32    77.46   2.58    57.04  55.681  55.683    7.26  2.07-> 2.37

  --- Fixed 2D Saddle Curvature nu_2D# = 1400 cm^-1 (Tc = 320.6 K) ---

  [P1_47_1/2] V1=26, dE=-15 kcal/mol, dQ_core=9.122 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00    22.17    22.17    22.17   1.84 (near Tc)      --  43.628    6.97           --
   0.30   7.80    13.66    14.09    14.09   1.57 (near Tc)      --  43.732    4.62           --
   0.50  13.00    10.65    11.08    11.09   1.43 (near Tc)      --  43.772    3.72           --
   0.65  16.90     8.51     8.89     8.90   1.30 (near Tc)      --  43.800    3.04           --
   0.80  20.80     6.44     6.75     6.76   1.13 (near Tc)      --  43.831    2.36           --

  [P2_35_3/2] V1=32, dE=-37 kcal/mol, dQ_core=5.854 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00    28.68    28.68    28.68   1.99 (near Tc)      --  53.675    8.84           --
   0.30   9.60    16.69    17.87    17.90   1.71 (near Tc)      --  53.813    5.48           --
   0.50  16.00    14.15    15.16    15.20   1.61 (near Tc)      --  53.851    4.52           --
   0.65  20.80    12.58    13.39    13.43   1.54 (near Tc)      --  53.877    3.83           --
   0.80  25.60    11.32    11.88    11.92   1.47 (near Tc)      --  53.901    3.14           --

  [P2_35_1/2] V1=34, dE=-30 kcal/mol, dQ_core=5.384 amu^(1/2)*A:
  f_iso E_gate      ZCT      LCT   2Dinst ddG_2D      RPI   S_RPI   S_leg  KIE_2D    Q_in->out
   0.00   0.00    29.94    29.94    29.94   2.01 (near Tc)      --  57.038    9.20           --
   0.30  10.20    18.10    19.00    19.01   1.74 (near Tc)      --  57.174    5.80           --
   0.50  17.00    15.33    16.13    16.16   1.65 (near Tc)      --  57.215    4.77           --
   0.65  22.10    13.63    14.30    14.34   1.58 (near Tc)      --  57.240    4.04           --
   0.80  27.20    12.31    12.80    12.84   1.51 (near Tc)      --  57.266    3.32           --

  3C. Geometry-Anchored 2D Sensitivity (Fixed Assumed H-Jump Width L_H, T = 298.15 K):

  P1_47_1/2 gated L_H=0.15:
    f_iso=0.00 (Eg= 0.00, nu2D#= 2906 cm^-1): kappa_2D=   3.39e+07 (ddG=10.27 kcal/mol) | KIE_2D= 2386.76
    f_iso=0.30 (Eg= 7.80, nu2D#= 2191 cm^-1): kappa_2D=   1.89e+03 (ddG= 4.47 kcal/mol) | KIE_2D=   59.24
    f_iso=0.50 (Eg=13.00, nu2D#= 1851 cm^-1): kappa_2D=   8.58e+01 (ddG= 2.64 kcal/mol) | KIE_2D=   10.75
    f_iso=0.65 (Eg=16.90, nu2D#= 1560 cm^-1): kappa_2D=   1.53e+01 (ddG= 1.62 kcal/mol) | KIE_2D=    3.97
    f_iso=0.80 (Eg=20.80, nu2D#= 1223 cm^-1): kappa_2D=   4.44e+00 (ddG= 0.88 kcal/mol) | KIE_2D=    1.97

  P1_47_1/2 H-arc L_H=0.20:
    f_iso=0.00 (Eg= 0.00, nu2D#= 2180 cm^-1): kappa_2D=   5.21e+04 (ddG= 6.43 kcal/mol) | KIE_2D=  754.02
    f_iso=0.30 (Eg= 7.80, nu2D#= 1645 cm^-1): kappa_2D=   5.56e+01 (ddG= 2.38 kcal/mol) | KIE_2D=   10.66
    f_iso=0.50 (Eg=13.00, nu2D#= 1393 cm^-1): kappa_2D=   1.08e+01 (ddG= 1.41 kcal/mol) | KIE_2D=    3.66
    f_iso=0.65 (Eg=16.90, nu2D#= 1181 cm^-1): kappa_2D=   4.58e+00 (ddG= 0.90 kcal/mol) | KIE_2D=    2.16
    f_iso=0.80 (Eg=20.80, nu2D#=  946 cm^-1): kappa_2D=   2.46e+00 (ddG= 0.53 kcal/mol) | KIE_2D=    1.50

  P2_35_3/2 gated L_H=0.15:
    f_iso=0.00 (Eg= 0.00, nu2D#= 3445 cm^-1): kappa_2D=   1.42e+11 (ddG=15.21 kcal/mol) | KIE_2D=11064.50
    f_iso=0.30 (Eg= 9.60, nu2D#= 2437 cm^-1): kappa_2D=   6.26e+04 (ddG= 6.54 kcal/mol) | KIE_2D=  315.50
    f_iso=0.50 (Eg=16.00, nu2D#= 2069 cm^-1): kappa_2D=   9.91e+02 (ddG= 4.09 kcal/mol) | KIE_2D=   40.80
    f_iso=0.65 (Eg=20.80, nu2D#= 1774 cm^-1): kappa_2D=   8.87e+01 (ddG= 2.66 kcal/mol) | KIE_2D=   10.20
    f_iso=0.80 (Eg=25.60, nu2D#= 1466 cm^-1): kappa_2D=   1.56e+01 (ddG= 1.63 kcal/mol) | KIE_2D=    3.56

  P2_35_3/2 H-arc L_H=0.20:
    f_iso=0.00 (Eg= 0.00, nu2D#= 2584 cm^-1): kappa_2D=   6.73e+07 (ddG=10.68 kcal/mol) | KIE_2D=14737.95
    f_iso=0.30 (Eg= 9.60, nu2D#= 1836 cm^-1): kappa_2D=   4.62e+02 (ddG= 3.64 kcal/mol) | KIE_2D=   42.51
    f_iso=0.50 (Eg=16.00, nu2D#= 1571 cm^-1): kappa_2D=   3.97e+01 (ddG= 2.18 kcal/mol) | KIE_2D=    8.07
    f_iso=0.65 (Eg=20.80, nu2D#= 1368 cm^-1): kappa_2D=   1.16e+01 (ddG= 1.45 kcal/mol) | KIE_2D=    3.54
    f_iso=0.80 (Eg=25.60, nu2D#= 1168 cm^-1): kappa_2D=   5.13e+00 (ddG= 0.97 kcal/mol) | KIE_2D=    2.08

  CTRL_47_1 H-arc L_H=0.27:
    f_iso=0.00 (Eg= 0.00, nu2D#= 1562 cm^-1): kappa_2D=   6.02e+01 (ddG= 2.43 kcal/mol) | KIE_2D=   13.26
    f_iso=0.30 (Eg= 6.30, nu2D#= 1111 cm^-1): kappa_2D=   4.18e+00 (ddG= 0.85 kcal/mol) | KIE_2D=    2.13
    f_iso=0.50 (Eg=10.50, nu2D#=  966 cm^-1): kappa_2D=   2.75e+00 (ddG= 0.60 kcal/mol) | KIE_2D=    1.64
    f_iso=0.65 (Eg=13.65, nu2D#=  861 cm^-1): kappa_2D=   2.18e+00 (ddG= 0.46 kcal/mol) | KIE_2D=    1.42
    f_iso=0.80 (Eg=16.80, nu2D#=  764 cm^-1): kappa_2D=   1.83e+00 (ddG= 0.36 kcal/mol) | KIE_2D=    1.27

  3D. Independent 2D PES Cross-Check (Two-State EVB using Dance's Full H Arc sH1+sH2, T = 298.15 K):
  [P1_47_1/2] dq_arc=1.594, dQ=9.122, V1=26, dE=-15:
    f_gate=0.40 (nu2D#= 1750 cm^-1): kappa_EVB_RPI=  369.74 (ddG=3.50 kcal/mol, S=40.66, Q:4.03->4.10)
    f_gate=0.55 (nu2D#= 1567 cm^-1): kappa_EVB_RPI=   53.67 (ddG=2.36 kcal/mol, S=42.68, Q:4.13->4.21)
    f_gate=0.70 (nu2D#= 1368 cm^-1, near/above Tc): kappa_Eck=  8.35 (ddG=1.26 kcal/mol)
    f_gate=0.85 (nu2D#= 1134 cm^-1, near/above Tc): kappa_Eck=  3.36 (ddG=0.72 kcal/mol)
  [P2_35_1/2] dq_arc=1.900, dQ=5.384, V1=34, dE=-30:
    f_gate=0.40 (nu2D#= 1774 cm^-1): kappa_EVB_RPI= 2499.01 (ddG=4.64 kcal/mol, S=52.40, Q:2.20->2.36)
    f_gate=0.55 (nu2D#= 1606 cm^-1): kappa_EVB_RPI=  185.88 (ddG=3.10 kcal/mol, S=55.11, Q:2.26->2.45)
    f_gate=0.70 (nu2D#= 1435 cm^-1, near/above Tc): kappa_Eck= 12.71 (ddG=1.51 kcal/mol)
    f_gate=0.85 (nu2D#= 1256 cm^-1, near/above Tc): kappa_Eck=  4.67 (ddG=0.91 kcal/mol)

  3E. Enzyme-Turnover Temperature Dependence (293.15 - 310.15 K, f_iso = 0.30 & 0.55, nu_2D# = 1400 & 1800 cm^-1):
  [P1_47_1/2] f_iso=0.30, nu_2D#=1400 cm^-1 (Tc=320.6 K):
    T=293.15 K: kappa_2D(H)=  16.15 (ddG=1.62 kcal/mol) | kappa_2D(D)=  3.20 | KIE_2D= 5.04
    T=298.15 K: kappa_2D(H)=  14.09 (ddG=1.57 kcal/mol) | kappa_2D(D)=  3.05 | KIE_2D= 4.62
    T=303.15 K: kappa_2D(H)=  12.42 (ddG=1.52 kcal/mol) | kappa_2D(D)=  2.92 | KIE_2D= 4.26
    T=310.15 K: kappa_2D(H)=  10.57 (ddG=1.45 kcal/mol) | kappa_2D(D)=  2.75 | KIE_2D= 3.84
  [P1_47_1/2] f_iso=0.30, nu_2D#=1800 cm^-1 (Tc=412.2 K):
    T=293.15 K: kappa_2D(H)= 191.16 (ddG=3.06 kcal/mol) | kappa_2D(D)=  8.83 | KIE_2D=21.66
    T=298.15 K: kappa_2D(H)= 148.13 (ddG=2.96 kcal/mol) | kappa_2D(D)=  7.97 | KIE_2D=18.60
    T=303.15 K: kappa_2D(H)= 116.66 (ddG=2.87 kcal/mol) | kappa_2D(D)=  7.24 | KIE_2D=16.10
    T=310.15 K: kappa_2D(H)=  85.63 (ddG=2.74 kcal/mol) | kappa_2D(D)=  6.42 | KIE_2D=13.35
  [P1_47_1/2] f_iso=0.55, nu_2D#=1400 cm^-1 (Tc=320.6 K):
    T=293.15 K: kappa_2D(H)=  11.53 (ddG=1.42 kcal/mol) | kappa_2D(D)=  3.10 | KIE_2D= 3.72
    T=298.15 K: kappa_2D(H)=  10.35 (ddG=1.38 kcal/mol) | kappa_2D(D)=  2.96 | KIE_2D= 3.49
    T=303.15 K: kappa_2D(H)=   9.37 (ddG=1.35 kcal/mol) | kappa_2D(D)=  2.84 | KIE_2D= 3.30
    T=310.15 K: kappa_2D(H)=   8.23 (ddG=1.30 kcal/mol) | kappa_2D(D)=  2.69 | KIE_2D= 3.06
  [P1_47_1/2] f_iso=0.55, nu_2D#=1800 cm^-1 (Tc=412.2 K):
    T=293.15 K: kappa_2D(H)=  65.52 (ddG=2.44 kcal/mol) | kappa_2D(D)=  7.36 | KIE_2D= 8.91
    T=298.15 K: kappa_2D(H)=  54.77 (ddG=2.37 kcal/mol) | kappa_2D(D)=  6.75 | KIE_2D= 8.12
    T=303.15 K: kappa_2D(H)=  46.27 (ddG=2.31 kcal/mol) | kappa_2D(D)=  6.23 | KIE_2D= 7.43
    T=310.15 K: kappa_2D(H)=  37.15 (ddG=2.23 kcal/mol) | kappa_2D(D)=  5.61 | KIE_2D= 6.62
  [P2_35_3/2] f_iso=0.30, nu_2D#=1400 cm^-1 (Tc=320.6 K):
    T=293.15 K: kappa_2D(H)=  21.10 (ddG=1.78 kcal/mol) | kappa_2D(D)=  3.44 | KIE_2D= 6.13
    T=298.15 K: kappa_2D(H)=  17.90 (ddG=1.71 kcal/mol) | kappa_2D(D)=  3.26 | KIE_2D= 5.48
    T=303.15 K: kappa_2D(H)=  15.39 (ddG=1.65 kcal/mol) | kappa_2D(D)=  3.11 | KIE_2D= 4.95
    T=310.15 K: kappa_2D(H)=  12.72 (ddG=1.57 kcal/mol) | kappa_2D(D)=  2.92 | KIE_2D= 4.36
  [P2_35_3/2] f_iso=0.30, nu_2D#=1800 cm^-1 (Tc=412.2 K):
    T=293.15 K: kappa_2D(H)= 477.72 (ddG=3.59 kcal/mol) | kappa_2D(D)= 10.82 | KIE_2D=44.14
    T=298.15 K: kappa_2D(H)= 342.89 (ddG=3.46 kcal/mol) | kappa_2D(D)=  9.58 | KIE_2D=35.78
    T=303.15 K: kappa_2D(H)= 251.68 (ddG=3.33 kcal/mol) | kappa_2D(D)=  8.57 | KIE_2D=29.37
    T=310.15 K: kappa_2D(H)= 169.03 (ddG=3.16 kcal/mol) | kappa_2D(D)=  7.44 | KIE_2D=22.72
  [P2_35_3/2] f_iso=0.55, nu_2D#=1400 cm^-1 (Tc=320.6 K):
    T=293.15 K: kappa_2D(H)=  16.81 (ddG=1.64 kcal/mol) | kappa_2D(D)=  3.59 | KIE_2D= 4.68
    T=298.15 K: kappa_2D(H)=  14.58 (ddG=1.59 kcal/mol) | kappa_2D(D)=  3.40 | KIE_2D= 4.29
    T=303.15 K: kappa_2D(H)=  12.79 (ddG=1.54 kcal/mol) | kappa_2D(D)=  3.23 | KIE_2D= 3.96
    T=310.15 K: kappa_2D(H)=  10.83 (ddG=1.47 kcal/mol) | kappa_2D(D)=  3.03 | KIE_2D= 3.58
  [P2_35_3/2] f_iso=0.55, nu_2D#=1800 cm^-1 (Tc=412.2 K):
    T=293.15 K: kappa_2D(H)= 185.70 (ddG=3.04 kcal/mol) | kappa_2D(D)= 10.46 | KIE_2D=17.76
    T=298.15 K: kappa_2D(H)= 143.06 (ddG=2.94 kcal/mol) | kappa_2D(D)=  9.32 | KIE_2D=15.34
    T=303.15 K: kappa_2D(H)= 112.16 (ddG=2.84 kcal/mol) | kappa_2D(D)=  8.39 | KIE_2D=13.37
    T=310.15 K: kappa_2D(H)=  81.97 (ddG=2.72 kcal/mol) | kappa_2D(D)=  7.33 | KIE_2D=11.18

  3F. H/D/T Swain-Schaad Exponent & Physiological Arrhenius KIE(T) Diagnostic (nu_2D# = 1800 cm^-1; T=278.15..318.15 K; semiclassical ZPE: H/T:D/T = 3.26, H/T:H/D = 1.442):
  [P1_47_1/2] V#=26, dE=-15, dQ=9.122:
    f_iso=0.00: kH= 905.43, kD= 10.02, kT= 3.71 | H/D= 90.36, H/T=243.78 | SSE(H/T:D/T)=5.54 (H/T:H/D=1.220) | dEa_tun(D-H)=9.61 kcal/mol, (A_H/A_D)_tun=0.000
    f_iso=0.30: kH= 148.13, kD=  7.97, kT= 3.52 | H/D= 18.60, H/T= 42.11 | SSE(H/T:D/T)=4.58 (H/T:H/D=1.280) | dEa_tun(D-H)=5.24 kcal/mol, (A_H/A_D)_tun=0.003
    f_iso=0.55: kH=  54.77, kD=  6.75, kT= 3.39 | H/D=  8.12, H/T= 16.16 | SSE(H/T:D/T)=4.04 (H/T:H/D=1.329) | dEa_tun(D-H)=3.21 kcal/mol, (A_H/A_D)_tun=0.036
    f_iso=0.80: kH=  17.76, kD=  5.33, kT= 3.25 | H/D=  3.33, H/T=  5.46 | SSE(H/T:D/T)=3.44 (H/T:H/D=1.410) | dEa_tun(D-H)=1.47 kcal/mol, (A_H/A_D)_tun=0.278
  [P2_35_3/2] V#=32, dE=-37, dQ=5.854:
    f_iso=0.00: kH=3121.51, kD= 11.29, kT= 3.82 | H/D=276.37, H/T=817.88 | SSE(H/T:D/T)=6.18 (H/T:H/D=1.193) | dEa_tun(D-H)=12.83 kcal/mol, (A_H/A_D)_tun=0.000
    f_iso=0.30: kH= 342.89, kD=  9.58, kT= 3.86 | H/D= 35.78, H/T= 88.93 | SSE(H/T:D/T)=4.93 (H/T:H/D=1.254) | dEa_tun(D-H)=7.21 kcal/mol, (A_H/A_D)_tun=0.000
    f_iso=0.55: kH= 143.06, kD=  9.32, kT= 4.11 | H/D= 15.34, H/T= 34.84 | SSE(H/T:D/T)=4.33 (H/T:H/D=1.300) | dEa_tun(D-H)=5.03 kcal/mol, (A_H/A_D)_tun=0.003
    f_iso=0.80: kH=  62.72, kD=  9.93, kT= 4.93 | H/D=  6.32, H/T= 12.73 | SSE(H/T:D/T)=3.63 (H/T:H/D=1.380) | dEa_tun(D-H)=3.04 kcal/mol, (A_H/A_D)_tun=0.038

==================================================================================================
SECTION 4: GATING CEILING (FUNCTION OF E_gate), MORSE HEURISTICS, TURNOVER & KIE FALSIFICATION
==================================================================================================
  4A. Heavy-Atom-Gating Ceiling as an Explicit Function of Unknown E_gate^iso (T = 298.15 K, dG#_exp = 17.45 kcal/mol):
      (Exact functional bound kappa_no_heavy_tun <= exp(beta*(V# - E_gate)); numerically conditional on E_gate!)
      [P1_47_1/2] V#=26, k_TST=5.434e-07 s^-1, k_req=1.84e+06 | m_H->0 ceiling blocks 1 s^-1 iff E_gate > 17.45 (f_iso > 0.671):
        f=0.00(Eg= 0.0): ceil=1.14e+19, 1D_1800= 963.1 | f=0.30(Eg= 7.8): ceil=2.19e+13, 1D_1800= 267.3 | f=0.50(Eg=13.0): ceil=3.38e+09, 1D_1800= 103.8
        f=0.65(Eg=16.9): ceil=4.68e+06, 1D_1800=  46.3 | f=0.80(Eg=20.8): ceil=6.48e+03, 1D_1800=  17.0
      [P1_47_3/2] V#=29, k_TST=3.436e-09 s^-1, k_req=2.91e+08 | m_H->0 ceiling blocks 1 s^-1 iff E_gate > 17.45 (f_iso > 0.602):
        f=0.00(Eg= 0.0): ceil=1.81e+21, 1D_1800=1501.6 | f=0.30(Eg= 8.7): ceil=7.59e+14, 1D_1800= 376.6 | f=0.50(Eg=14.5): ceil=4.25e+10, 1D_1800= 137.0
        f=0.65(Eg=18.9): ceil=2.75e+07, 1D_1800=  58.2 | f=0.80(Eg=23.2): ceil=1.78e+04, 1D_1800=  20.4
      [P2_35_3/2] V#=32, k_TST=2.173e-11 s^-1, k_req=4.60e+10 | m_H->0 ceiling blocks 1 s^-1 iff E_gate > 17.45 (f_iso > 0.545):
        f=0.00(Eg= 0.0): ceil=2.86e+23, 1D_1800=3258.2 | f=0.30(Eg= 9.6): ceil=2.63e+16, 1D_1800= 623.0 | f=0.50(Eg=16.0): ceil=5.35e+11, 1D_1800= 188.6
        f=0.65(Eg=20.8): ceil=1.62e+08, 1D_1800=  70.4 | f=0.80(Eg=25.6): ceil=4.91e+04, 1D_1800=  22.1
      [P2_35_1/2] V#=34, k_TST=7.432e-13 s^-1, k_req=1.35e+12 | m_H->0 ceiling blocks 1 s^-1 iff E_gate > 17.45 (f_iso > 0.513):
        f=0.00(Eg= 0.0): ceil=8.36e+24, 1D_1800=4268.8 | f=0.30(Eg=10.2): ceil=2.79e+17, 1D_1800= 782.7 | f=0.50(Eg=17.0): ceil=2.89e+12, 1D_1800= 229.3
        f=0.65(Eg=22.1): ceil=5.28e+08, 1D_1800=  83.1 | f=0.80(Eg=27.2): ceil=9.65e+04, 1D_1800=  25.2

  4B. Heuristic Gas-Phase Morse N-N Stretch Benchmarks (NOT ab initio DFT E_gate):
      P1 N===N stretch (+0.069 A): k=3304 kcal/(mol*A^2), E_Morse = 6.55 kcal/mol (25.2% of V#=26); Marcus lam_min = 132.3 kcal/mol
      P2 N-N   stretch (+0.340 A): k=655 kcal/(mol*A^2), E_Morse = 18.52 kcal/mol (57.9% of V#=32); Marcus lam_min = 195.0 kcal/mol

  4C. Conditional Turnover Comparison at T = 298.15 K (k_B*T/h = 6.212e+12 s^-1, k_exp = 1.0 s^-1 -> dG#_exp = 17.45 kcal/mol, -2 kcal/mol ZPE factor = 29.24x):
  Pathway / State  V# k_TST(s^-1)     k_req | k2D(0.55,1800)  k_q(0.55) Gap55 | k2D(0.30,1800)  k_q(0.30) Gap30
  P1_47_1/2       26   5.434e-07  1.84e+06 |           54.8   2.98e-05  4.53 |          148.1   8.05e-05  4.09
  P1_35_3/2       28   1.858e-08  5.38e+07 |           67.6   1.26e-06  5.90 |          189.1   3.51e-06  5.45
  P1_47_3/2       29   3.436e-09  2.91e+08 |           71.3   2.45e-07  6.61 |          209.1   7.19e-07  6.14
  P2_35_3/2       32   2.173e-11  4.60e+10 |          143.1   3.11e-09  8.51 |          342.9   7.45e-09  8.13
  P2_47_3/2       32   2.173e-11  4.60e+10 |          143.8   3.13e-09  8.51 |          343.8   7.47e-09  8.13
  P2_35_1/2       34   7.432e-13  1.35e+12 |          177.2   1.32e-10  9.88 |          440.5   3.27e-10  9.48
  CTRL_47_1 (V#=21, k_TST=2.513e-03 s^-1, k_req=3.98e+02): at f_iso=0.15,1800 -> k2D=136.6, k_q=3.43e-01 s^-1 (with -2 ZPE: 1.00e+01); at f_iso=0.00 -> k2D=442.2, k_q=1.11e+00 s^-1

  Extreme coupled sensitivity corners at T = 298.15 K (reconciled with Sections 3C & 3D):
      P1 47(1/2) [f_iso=0.30, L_H=0.15, nu2D#=2191 cm^-1]: kappa=1.89e+03, k_q=1.03e-03 s^-1 (gap=2.99 dec, KIE=59.2)
      P2 35(3/2) [f_iso=0.30, L_H=0.15, nu2D#=2437 cm^-1]: kappa=6.26e+04, k_q=1.36e-06 s^-1 (gap=5.87 dec, KIE=315.5)
      P1 47(1/2) [EVB f_gate=0.40]: kappa_RPI=369.74, k_q=2.01e-04 s^-1 (gap=3.70 dec)
      P2 35(1/2) [EVB f_gate=0.40]: kappa_RPI=2499.01, k_q=1.86e-09 s^-1 (gap=8.73 dec)
      Zero-gating limit [f_iso=0.00, L_H=0.15]: P1 k_q=1.84e+01 s^-1 (KIE=2387); P2 k_q=3.08e+00 s^-1 (KIE=11064)

  4D. KIE Falsification Bound (Pure-H Zero-Gating Limit Required to Reach k_quant = 1.0 s^-1 at 298.15 K):
      P1 47(1/2) [V#=26, dE=-15]: requires pure-H nu# >=   2540 cm^-1 (Tc=  582 K) -> forces KIE_tun =   1.98e+03
      P1 47(3/2) [V#=29, dE=-14]: requires pure-H nu# >=   2950 cm^-1 (Tc=  675 K) -> forces KIE_tun =   6.25e+03
      P2 35(3/2) [V#=32, dE=-37]: requires pure-H nu# >=   3280 cm^-1 (Tc=  751 K) -> forces KIE_tun =   1.38e+04
      P2 35(1/2) [V#=34, dE=-30]: requires pure-H nu# >=   3541 cm^-1 (Tc=  811 K) -> forces KIE_tun =   1.98e+04

==================================================================================================
ALL VERIFICATION CHECKS PASSED (elapsed: 89.90 s)
==================================================================================================
```

## Sources

Only sources whose full text/SI PDFs or verified bibliographic/abstract records were directly consulted during this investigation are listed below; standard analytical tunneling frameworks (Eckart 1930 barrier, Marcus–Coltrin corner-cutting, ZCT/LCT) are referenced by name in the text:

1. **Dance, I. (2026a).** *A Proposed Complete-Cycle Mechanism for Conversion of N2 to NH3 by Mo-Nitrogenase.* ChemBioChem **27**, e70429. DOI: `10.1002/cbic.70429` | URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC13398036/> (full article XML, Scheme 1 panels, and Supporting Information `CBIC-27-e70429-s001.pdf` including Table S2 and `CBIC-27-e70429-s002.pdf` Cartesian coordinates downloaded from PMC Cloud Open Data and audited directly).
2. **Dance, I. (2026b).** *Explorations of the Hydrogenation of D2 by Nitrogenase.* ChemBioChem **27**, e70570. DOI: `10.1002/cbic.70570` | URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC13717048/> (full article XML and SI `CBIC-27-e70570-s001.pdf` downloaded and audited).
3. **MacArdle, S. G. & Rees, D. C. (2022).** *Solvent Deuterium Isotope Effects of Substrate Reduction by Nitrogenase from Azotobacter vinelandii.* J. Am. Chem. Soc. **144**, 21125–21135. DOI: `10.1021/jacs.2c07574` | URL: <https://pmc.ncbi.nlm.nih.gov/articles/PMC9706557/> (full text XML opened via EuropePMC; confirms total product-formation rate is largely insensitive to $\text{D}_2\text{O}$, with H/D incorporation isotope effects $1.4\pm 0.05$ for $\text{C}_2\text{H}_4$, $4.2\pm 0.1$ for $\text{H}_2$, and $4.4\pm 0.1$ for $\text{CH}_4$).
4. **Dance, I. (2024a).** *The activating capture of N2 at the active site of Mo–nitrogenase.* Dalton Transactions **53**, 14193–14211. DOI: `10.1039/d4dt01866d` | URL: <https://doi.org/10.1039/d4dt01866d> (abstract and bibliographic record verified via OpenAlex; full text closed access).
5. **Dance, I. (2024b).** *The mechanism of Mo-nitrogenase: from N2 capture to first release of NH3.* Dalton Transactions **53**, 19360–19377. DOI: `10.1039/d4dt02606c` | URL: <https://doi.org/10.1039/d4dt02606c> (abstract and bibliographic record verified via OpenAlex; full text closed access).
6. **Harris, D. F., Badalyan, A., & Seefeldt, L. C. (2022).** *Mechanistic Insights into Nitrogenase FeMo-Cofactor Catalysis Through a Steady-State Kinetic Model.* Biochemistry **61**, 2131–2137. DOI: `10.1021/acs.biochem.2c00415` | URL: <https://pubmed.ncbi.nlm.nih.gov/36057865/> (PubMed bibliographic record verified; cited in `PMC13398036` and `10.1039/d4dt02606c` for $k \approx 1\text{ s}^{-1}$ and post-HNNH slow step).
7. **Masgrau, L., Roujeinikova, A., Johannissen, L. O., et al. (2006).** *Atomic Description of an Enzyme Reaction Dominated by Proton Tunneling.* Science **312**, 237–241. DOI: `10.1126/science.1126002` | URL: <https://pubmed.ncbi.nlm.nih.gov/16614214/> (PubMed bibliographic record verified; cited in `PMC13398036` Section 6.6 for the $\sim 0.6\text{ \AA}$, $\sim 10\text{ kcal mol}^{-1}$ AADH benchmark).
8. **Richardson, J. O. (2018).** *Perspective: Ring-polymer instanton theory.* J. Chem. Phys. **148**, 200901. DOI: `10.1063/1.5028352` | Open-Access ETH Research Collection: <https://doi.org/10.3929/ethz-b-000266058> (canonical ring-polymer instanton formalism implemented in Section 3).

## Comparison with known results

1. **Earlier Physics Commons Submissions:** GitHub API searches of `OpenRSI-Foundation/physics-commons` for `"[PC-8188]"` confirmed only issue `#13078` (the earlier version of this submission); no other submissions exist.
2. **Comparison with Dance (2024a, 2024b, 2026a, 2026b):**
   - Dance (2024a, `10.1039/d4dt01866d`, abstract) described separating the H-atom component and heavy-atom adaptation components along an N$_2$-capture trajectory in the context of possible H-atom tunneling, and Dance (2026a, `PMC13398036`; 2026b, `PMC13717048`) left quantitative tunneling rates open while providing 45- and 47-atom truncated TS models in Supporting Table S2 (`CBIC-27-e70429-s001.pdf`) for future electronic-structure tunneling calculations and estimating a $\sim 4\text{ kcal mol}^{-1}$ tunneling reduction only for the second $\text{NH}_3$ formation step (`Fe2-brNH2-Fe6H -> Fe6NH3`, our Control step).
   - **What is genuinely new here:**
     1. *Model-independent geometry-derived kinematics* across all published intact spin/broken-symmetry states of Pathway 1, Pathway 2, and the Control step from `CBIC-27-e70429-s002.pdf` ($98.1\text{–}98.9\%$ heavy-atom inertia and untransferred `S2BH` at the TS in P1; $87.3\text{–}91.1\%$ heavy-atom inertia [$86.5\text{–}90.0\%$ Fe/N/S] and $\theta_{\rm H} = 95.5^\circ\text{–}110.5^\circ$ passenger deflection in P2; vs $43.43\%$ pure-H inertia and $t_Q = 0.06$ in the Control step — plus direct confirmation of the p. 299 duplicate erratum for P2 `47, S=1/2` and verification that Table S2 matches the uniform 24- and 25-atom `35(3/2)` TS cores to $< 7.1\times 10^{-6}\text{ \AA}$).
     2. *A converged conditional 1D and 2D multidimensional sensitivity study* (`ZCT`, `LCT`, gauge-fixed turning-point spectral 2D Maupertuis–Jacobi instanton, and canonical 2D RPI across two independent 2D PES families) quantifying $\kappa_{\rm tun}(T)$ and H/D KIEs across the complete coupled parameter space ($f_{\rm iso} \in [0.30, 0.80]$, $\nu_{\rm 2D}^\ddagger \in [1400, 1800]\text{ cm}^{-1}$, $L_{\rm H} \in \{0.15, 0.20\}\text{ amu}^{1/2}\text{\AA}$, plus EVB $f_{\rm gate} \in [0.40, 0.85]$ and the zero-gating benchmark $f_{\rm iso} = 0$), together with the rigorous distinction between microcanonical action minimization ($\max(\kappa_{\rm ZCT}, \kappa_{\rm LCT}) \le \kappa_{\rm 2D,micro}$) and canonical 2D RPI (where $\kappa_{\rm RPI} < \kappa_{\rm LCT}$ across all 12 coupled rows at $298.15\text{ K}$, while $\kappa_{\rm RPI} > \kappa_{\rm LCT}$ occurs on the same PES both in deep tunneling at $90\text{ K}$ and approaching $T_c^-$ at $380\text{ K}$).
     3. *Clarification of Dance's AADH tunneling-depth heuristic* ($\Delta\Delta G^\ddagger_{\rm tun} \ll V^\ddagger - E^*$), *explicit $E_{\rm gate}^{\rm iso}$-conditioned heavy-atom-gating ceiling* (showing $E_{\rm gate}^{\rm iso} > 17.45\text{ kcal mol}^{-1}$ is required for gating alone to preclude $1\text{ s}^{-1}$), and *zero-gating KIE falsification bound* ($\nu_{\rm H}^\ddagger \ge 2540\text{–}3541\text{ cm}^{-1}$, $\text{KIE}_{\rm tun} = 1.98\times 10^3\text{–}1.98\times 10^4$), showing conditionally that H-atom tunneling leaves $3.0\text{–}6.6$ (P1) and $5.9\text{–}9.9$ (P2) orders of magnitude unresolved across the coupled sensitivity grid ($f_{\rm iso} \ge 0.30$, up to $L_{\rm H} = 0.15\text{ amu}^{1/2}\text{\AA}$).
3. **Remaining Open Electronic-Structure Tasks:** Computing ab initio DFT Hessians ($\omega^\ddagger$, $\Delta\text{ZPE}^\ddagger$), IRCs, and frozen-heavy-atom barrier scans ($E_{\rm gate}^{\rm iso}$, $L_{\rm H}$) on Dance's Table S2 truncated TS models (and full 490-atom QM/MM models), followed by on-the-fly ab initio ring-polymer instanton or VTST-SCT/$\mu$OMT calculations and multi-functional barrier re-evaluations (as also urged by Dance 2026a, Section 7.3), remain open computational tasks.
