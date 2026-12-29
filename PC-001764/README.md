# PC-1764: Transition from electron to negative-ion sheaths at positive bias

## Result

We provide a quantitative 1D multi-species fluid-Poisson, kinetic Vlasov-Poisson, and linear/nonlinear kinetic stability characterization of both open parts of **PC-001764** for low-temperature electronegative discharges containing electrons ($e$), singly charged positive ions ($+$), and singly charged negative ions ($-$), parameterized by bulk electronegativity $\alpha = n_{-0}/n_{e0} \in [0, 10^5]$, temperature ratios $\gamma_- = T_e/T_-$, $\gamma_+ = T_e/T_+$, $\tau = T_+/T_-$, mass ratios $\mu_\pm = m_\pm/m_e$, $M_r = m_+/m_-$, and effective electrode-to-wall area ratio $A_E/A_W$. All numerical tables and assertions below are reproduced by [verify.py](file:///workspace/submission/PC-001764/verify.py) (baseline laboratory parameters $\gamma_- = \gamma_+ = 40$, $\tau = 1$, e.g. $T_e = 2\text{ eV}$, $T_+ = T_- = 0.05\text{ eV}$, across $\text{O}_2$ [$\text{O}_2^+/\text{O}^-$], $\text{H}_2$ [$\text{H}_2^+/\text{H}^-$], $\text{SF}_6$ [$\text{SF}_5^+/\text{SF}_6^-$ and $\text{SF}_5^+/\text{F}^-$], equal-mass $32\text{ u}/32\text{ u}$, and $\text{Ar}^+/\text{H}^-$).

### Part A — Small-Electrode Electron-Sheath to Negative-Ion-Sheath Transition

1. **Generalized Global Current Balance and Area-Ratio Existence Boundary**:
   A monotonic negative sheath ($\phi_E > \phi_p$) exists at a positively biased electrode when
   $$\frac{A_E}{A_W} < \left(\frac{A_E}{A_W}\right)_{\max}(\alpha) = \frac{\Gamma_{+,W}(\alpha)}{\Gamma_{e,E}(\alpha) + \Gamma_{-,E}(\alpha)},$$
   which smoothly bridges the electropositive electron-sheath criterion $\sqrt{m_e/m_+}$ (flowing-Maxwellian Bohm closure) at $\alpha = 0$ to the ion-ion limit $\sqrt{m_-/m_+}$ as $\alpha \to \infty$ (e.g. $0.00414 \to 0.7071$ in $\text{O}_2$; $0.01656 \to 0.7071$ in $\text{H}_2$; $0.00208 \to 1.0722$ in $\text{SF}_5^+/\text{SF}_6^-$; $0.00208 \to 0.3868$ in $\text{SF}_5^+/\text{F}^-$). Below the Braithwaite–Allen/Sheridan wall-flux bifurcation ($\alpha_{\mathrm{BA}} = 2.6222, 4.5495, 5.9981$ for $\gamma_- = 20, 40, 60$), $(A_E/A_W)_{\max}$ dips slightly before jumping upward and rising linearly with $\alpha$. Consequently:
   - **Small electrodes** ($A_E/A_W < \sqrt{m_e/m_+}$, e.g. $A_E/A_W = 10^{-3}$ in $\text{O}_2$) start as a Scheiner–Baalrud electron sheath at $\alpha = 0$ and remain negatively sheathed across all $\alpha \ge 0$, while the bulk plasma potential drops from $\phi_p = 5.332\,T_e/e$ ($\alpha = 0$) to $0.0044\,T_e/e$ ($\alpha = 10^5$), increasing the sheath drop $\Delta\phi_s = \phi_E - \phi_p$ from $9.668\,T_e/e$ to $14.996\,T_e/e$ at fixed $e\phi_E/T_e = 15$.
   - **Intermediate electrodes** ($\sqrt{m_e/m_+} < A_E/A_W < \sqrt{m_-/m_+}$, e.g. $A_E/A_W = 0.05$ in $\text{O}_2$) start with an ion sheath at $\alpha = 0$ and flip to a negative sheath at $\alpha_{\mathrm{flip}} = 34.59$.
   - **Symmetric electrodes** ($A_E/A_W = 1$) can form a monotonic full-drop negative sheath at high $\alpha$ only when $m_- \ge m_+$ (e.g. $\text{SF}_5^+/\text{SF}_6^-$, flipping at $\alpha_{\mathrm{flip}} = 1370.7$ for $\gamma_- = 40$ and $e\phi_E/T_e = 15$); when $m_- < m_+$ ($\sqrt{m_-/m_+} < 1$), current balance limits the anode potential rise above $\phi_p$ to $O(T_-/e)$.

2. **Generalized Negative-Sheath Bohm Criterion and Electron Modification of $V_{-s}$**:
   The 1D three-species sheath-edge criterion $d\rho_q/d\phi|_{\phi_s} \le 0$ yields
   $$\frac{1}{1+\alpha_s}\frac{T_+}{m_e V_{es}^2 - T_e} + \frac{\alpha_s}{1+\alpha_s}\frac{T_+}{m_- V_{-s}^2 - T_-} \le 1.$$
   The individual Bohm speeds $V_{es} = v_{eB} \equiv \sqrt{(T_e+T_+)/m_e}$ and $V_{-s} = c_{s-} \equiv \sqrt{(T_+ + T_-)/m_-}$ satisfy equality identically for all $\alpha_s$. However, when electron acceleration is subsonic or collisionlessly kinetic ($\kappa_e \equiv \frac{T_+}{e n_{es}}|dn_e/d\phi|_{x_s} \neq 1$), the negative-ion entry speed shifts to
   $$V_{-s} = \sqrt{\frac{T_-}{m_-} + \frac{\alpha_s}{1 + \alpha_s - \kappa_e}\frac{T_+}{m_-}}.$$
   For kinetic half-Maxwellian electrons at presheath drop $\eta_s = 0.5\,T_+/e$ ($\gamma_+ = 40$, $\kappa_e = 0.1175$), $V_{-s}/c_{s-} = 0.8750$ at $\alpha_s = 1$ and $0.9795$ at $\alpha_s = 10$, converging to $1.0000$ only as $\alpha_s \to \infty$—providing a quantitative mechanism for the electron-induced negative-ion entry speed deviation reported in symmetric PIC simulations by Oudini et al. (2013).

3. **Three Separated Crossover Electronegativities, Internal Sheath Stratification, Thickness Expansion, and Wall-Field Reduction**:
   Because the Child–Langmuir space-charge weight of each accelerated negative species is $\Gamma_s\sqrt{m_s} \propto n_{s0}\sqrt{T_{\mathrm{eff},s}}$ (mass cancels!), whereas its collected current is $\Gamma_s \propto n_{s0}\sqrt{T_{\mathrm{eff},s}/m_s}$, the transition splits into **three sharply separated thresholds** (for $\gamma_- = 40$, $\tau = 1$, fixed $\Delta\phi_s = 10\,T_e/e$):
   - **Bulk / sheath-edge density crossover**: $\alpha_s = 1$ ($n_{-s} = n_{es}$).
   - **Sheath space-charge, potential, electric-field, and thickness crossover**:
     $$\alpha_{\mathrm{chg,int}} = 2.571 \text{ (50\% integrated sheath charge)}, \quad \alpha_{\mathrm{chg,wall}} = 4.138 \text{ (50\% wall density)}, \quad \alpha_{\mathrm{chg,asym}} = \sqrt{\frac{T_e+T_+}{T_+ + T_-}} = 4.528.$$
     For $1 < \alpha_s < \alpha_{\mathrm{chg,wall}}$, the sheath is **spatially stratified into two layers**: negative ions dominate near the sheath edge, but because colder negative ions accelerate and rarefy faster than hot electrons, electrons overtake negative ions inside the sheath at $x_*/l_s = 0.103$ ($\alpha_s=2$), $0.232$ ($\alpha_s=3$), and $0.748$ ($\alpha_s=4$).
   - **Collected current crossover**:
     $$\alpha_{\mathrm{flux}} = \sqrt{\frac{m_-}{m_e}\frac{T_e+T_+}{T_+ + T_-}} = 193.3\ (\text{H}_2),\quad 773.2\ (\text{O}_2),\quad 842.6\ (\text{SF}_5^+/\text{F}^-),\quad 2335.8\ (\text{SF}_5^+/\text{SF}_6^-).$$
   Thus a **two-decade hybrid negative-sheath regime** ($\alpha_{\mathrm{chg}} \ll \alpha \ll \alpha_{\mathrm{flux}}$, e.g. $5 \ll \alpha \ll 770$ in $\text{O}_2$) exists in which negative ions already govern $>80\%$–$99.6\%$ of the sheath space charge, potential, field, and thickness while electrons still carry $>50\%$–$99\%$ of the collected current.
   - **Thickness and wall electric field at fixed total sheath-edge density $n_{+s}$** (units $\lambda_{D0,s} = \sqrt{\epsilon_0 T_e/(e^2 n_{+s})}$, $E_0 = T_e/(e\lambda_{D0,s})$):
     - At fixed $\Delta\phi_s = 10\,T_e/e$: $l_s/\lambda_{D0,s}$ **expands** by $1.642\times$ in the isothermal Lambert-$W$ fluid model ($6.705 \to 11.007$) and $1.680\times$ in the flowing-Maxwellian Vlasov–Poisson model ($6.548 \to 11.002$; cross-model agreement $<2.4\%$ everywhere), while the wall electric field $|E_E|/E_0$ **drops** by $0.538\times$ ($2.504 \to 1.346$, fluid) / $0.527\times$ ($2.563 \to 1.350$, kinetic). At high bias ($e\Delta\phi_s/T_e \to \infty$), $l_s(\infty)/l_s(0) \to [(T_e+T_+)/(T_++T_-)]^{1/4} = 2.128$ (computed $2.117$ at $\chi_E = 10^5$).
     - At fixed applied bias $e\phi_E/T_e = 15$ ($A_E/A_W = 10^{-3}$ in $\text{O}_2$): the collapse of $\phi_p$ from $5.332$ to $0.006\,T_e/e$ adds further expansion, so $l_s/\lambda_{D0,s}$ grows by **$2.208\times$** ($6.571 \to 14.505$), while $|E_E|/E_0$ falls non-monotonically from $2.476$ ($\alpha=0$) to a minimum of $1.461$ ($\alpha \approx 50$) before rebounding slightly to $1.503$ ($\alpha = 10^4$).

### Part B — Counterstreaming $+$/$-$ Ion–Ion Streaming Instability and Instability-Enhanced Friction (IEF)

1. **Closed-Form Asymptotic Threshold Theorem and Sharp Regime Dichotomy**:
   For Maxwellian $+$/$-$ ions with adiabatic electrons, the long-wavelength ($k \to 0$) threshold reduces to $Z'(\xi_+) + \frac{\alpha}{1+\alpha}\tau Z'(\xi_-) = \frac{2}{(1+\alpha)\gamma_+}$. In the equal-temperature ion-ion limit ($\alpha \to \infty$, $\tau = 1$), this yields a **closed-form mass-ratio-independent theorem**:
   $$\Delta V_c(\alpha \to \infty, \tau = 1) = x_0 (v_{T+} + v_{T-}) = 0.924139\,(c_{s+} + c_{s-}),$$
   where $x_0 = 0.924138873$ is the root of $\operatorname{Re} Z'(x_0) = 0$ (verified to $< 6 \times 10^{-8}$ across $M_r \in [0.87, 40]$). This establishes a sharp physical dichotomy:
   - **Single-boundary negative presheath with stagnant positive ions ($V_+ = 0, V_- = c_{s-}$) and quiescent 1D single-stage volume-sourced columns**: **ion–ion stable** for all moderate-mass gases ($\text{O}_2$, $\text{H}_2$, $\text{SF}_5^+/\text{SF}_6^-$; verified in our 1D volume-sourced $\text{O}_2^+/\text{O}^-$ column BVP at $\alpha=10$, where $\max_x(V_- - V_+) = 1.920\,c_+ < \Delta V_c = 3.125\,c_+$, producing **zero** ion–ion IEF). Single-boundary ion–ion instability at $\tau = 1, \gamma_+ = 40$ requires a light negative ion exceeding the critical mass ratio **$M_{r,\mathrm{crit}} = (m_+/m_-)_{\mathrm{crit}} = 6.103$** (e.g. $\text{SF}_5^+/\text{F}^-$ at $M_r = 6.684$ near $\alpha \approx 0.5$, or $\text{Ar}^+/\text{H}^-$ at $M_r = 40$ across $\alpha \lesssim 7$, consistent with Luo et al. 2025; only for $M_r > [x_0/(1-x_0)]^2 = 148.4$ does single-boundary instability persist to $\alpha \to \infty$).
   - **Counterstreaming boundary / double-layer / extraction flows ($V_+ V_- < 0$)**: **universally unstable** for **every** laboratory gas above a modest critical electronegativity ($\alpha_{\mathrm{II}} = 0.714$ for $\text{SF}_5^+/\text{SF}_6^-$, $0.558$ for $M_r=1$, $0.132$ for $\text{O}_2^+/\text{O}^-$, $4\times 10^{-4}$ for $\text{SF}_5^+/\text{F}^-$), persisting all the way to $\alpha \to \infty$ with near-zero-frequency standing/slowly convecting modes ($\gamma_{\max} = 0.0315\text{--}0.0413\,\omega_{p+}$ at Bohm counterstreaming and $0.242\text{--}0.298\,\omega_{p+}$ at double-layer counterstreaming $\Delta V = 2.5\,v_{T-}$ in $\text{O}_2^+/\text{O}^-$).
   - **3-Species Electron-Driven Mode Handover at Positive Electrodes**: When electrons drift at $V_e = v_{eB}$ in $\text{O}_2$, the Scheiner–Baalrud electron-presheath ion-acoustic growth rate first **increases by $+71.7\%$** from $\gamma_{\max} = 0.2489\,\omega_{p+}$ ($\alpha=0$) to $0.4274\,\omega_{p+}$ ($\alpha=20$) because both ion species oscillate, while its dominant wavelength diverges as $\lambda/\lambda_{D+} = 59.7 \to 1749$ ($\alpha = 0 \to 10^3$, fixed $k_{\max}\lambda_{De} \approx 0.666$). Thus at high $\alpha$ the electron-driven mode is geometrically cut off by finite presheath length, handing over to short-wavelength ($\lambda \sim 29\,\lambda_{D+}$) counterstreaming ion–ion modes.
   - **Collisional Survivability**: Stationary-neutral BGK (and Krook) damping thresholds for $\text{O}_2^+/\text{O}^-$ at $n_+ = 10^{16}\text{ m}^{-3}$ ($T_i = 0.05\text{ eV}$, $\sigma_{\mathrm{in}} = 5\times 10^{-19}\text{ m}^2$) are $p_c^{\mathrm{BGK}} = 84\text{--}130\text{ mTorr}$ ($p_c^{\mathrm{Krook}} = 77\text{--}99\text{ mTorr}$) for Bohm counterstreaming and $1008\text{--}1072\text{ mTorr}$ ($554\text{--}676\text{ mTorr}$) for double-layer counterstreaming—far above typical low-pressure discharges ($0.5\text{--}50\text{ mTorr}$).

2. **Measurable IEF Impact on Relative Drifts, Flows, and Electric-Field Profiles**:
   - **Direct nonlinear 1D-1V Vlasov–Poisson simulations** ($\text{O}_2^+/\text{O}^-$, $\alpha = 5$) match the linear kinetic growth rate to $0.16\%$ (double-layer case) and $3.67\%$ (Bohm case), verify the quasilinear momentum-exchange relation $R_+^{\mathrm{IEF}}/\mathcal{E}_{\mathrm{wave}} = 2k\operatorname{Im}\chi_+$ to **$0.02\%$–$0.64\%$** with action-reaction conservation $|R_+ + R_- + R_e| < 10^{-14}$, and demonstrate **mutual deceleration of both counterstreaming ion species** with relative-drift drops of **$46.8\%$–$47.0\%$** (peak anomalous friction $R_{\mathrm{peak}} = 0.041\text{--}0.092\,n_+ T_+/\lambda_{D+}$), versus $0.0000\%$ drift change ($R_{\mathrm{peak}} = 3.6\times 10^{-7}$) in the stable stagnant-$+$ control.
   - **Self-consistent 1D counterstreaming transition-layer fluid-IEF solutions** ($\text{O}_2^+/\text{O}^-$, $\alpha = 5$, $\nu_n = 0.1$, $L = 2$) show that IEF acts as a powerful **anomalous ion–ion resistivity** directly in parallel with the electric field:
     - At fixed incoming beam speeds ($V_-(0)=2.20\,c_+$, $U_+(L)=1.60\,c_+$), increasing $K_{\mathrm{IEF}} = \nu_{\mathrm{IEF}}/\nu_0$ from $0$ to $5$ **steepens the transition-layer electric field by $17.46\times$** ($\langle |E|\rangle = 0.1585 \to 2.7673$, $\Delta\eta = 0.317 \to 5.535\,T_+/e$) while decelerating exiting negative ions by $23.4\%$ ($2.208 \to 1.691\,c_+$).
     - At fixed potential drop ($\Delta\eta = 3.0\,T_+/e$), increasing $K_{\mathrm{IEF}}$ from $0.5$ to $5.0$ reduces average relative drift by **$45.2\%$** ($6.196 \to 3.392\,c_+$, clamping near $\Delta V_c = 3.101\,c_+$).
     - In local mobility balance at finite $\alpha$ ($n_+ > n_-$), because each negative ion experiences $(1 + 1/\alpha)\times$ stronger IEF drag per particle than each positive ion, negative ions brake asymmetrically harder ($-37.6\%$ vs $-31.3\%$ for $\text{O}_2^+/\text{O}^-$ at $\alpha = 5, |E|=2.0, K_{\mathrm{IEF}}=20$).

---

## Claim

**partial result**

This work provides a complete, internally verified 1D analytical and computational resolution of both parts of PC-001764 (global current balance, generalized negative-sheath Bohm criterion, three-crossover hierarchy, 1D fluid-Poisson and kinetic Vlasov–Poisson sheath profiles, 3-species kinetic dispersion with BGK neutral damping, nonlinear 1D-1V Vlasov–Poisson verification of IEF, and self-consistent 1D fluid-IEF boundary-layer profiles). It is classified honestly as a **partial result** rather than a full solution because: (i) small positively biased electrodes ($A_E/A_W \ll 1$) inherently exhibit 2D presheath funneling, redirected positive-ion flow, and loss-cone EVDF shadowing (Scheiner et al. 2015; Baalrud et al. 2020) not captured in 1D models; and (ii) self-consistent 2D-3V PIC-MCC simulations with gas-specific attachment/detachment chemistry and direct experimental LIF/emissive-probe validation remain open for future confirmation.

---

## Which open part

Both remaining open parts identified in PC-001764 (originally posed in Baalrud et al. 2020, §7.4) are directly addressed:
1. **Small-electrode electron-sheath $\to$ negative-ion-sheath transition** ($A_E/A_W \ll 1$, starting from an electron sheath at $\alpha = 0$): we establish the global area-ratio boundary $(A_E/A_W)_{\max}(\alpha)$, generalized negative-sheath Bohm criterion, three separated crossover electronegativities ($\alpha = 1$, $\alpha_{\mathrm{chg}}$, $\alpha_{\mathrm{flux}}$), internal two-layer sheath stratification, and quantitative layer thickness, potential, and wall electric-field profiles across $\alpha \in [0, 10^5]$, directly contrasting with Oudini et al. (2013)'s symmetric ($A_E/A_W = 1$) geometry.
2. **Opposite-direction $+$/$-$ ion–ion streaming instability and IEF in the plasma-boundary transition**: we compute linear kinetic stability thresholds distinguishing single-boundary presheaths (stable for $M_r < 6.103$ at $\tau = 1$) from counterstreaming double-layer/extraction regions (universally unstable above $\alpha_{\mathrm{II}} \sim 0.1\text{--}0.7$), quantify BGK neutral-pressure thresholds, verify quasilinear IEF and mutual ion deceleration in direct nonlinear 1D-1V Vlasov–Poisson simulations, and solve self-consistent 1D boundary-layer fluid-IEF equations showing quantitative relative-drift clamping and anomalous-resistivity electric-field steepening.

---

## Derivation

### 1. Generalized Global Current Balance and Geometric Criterion (Part A1)

Consider an electrode of effective area $A_E$ biased at $\phi_E > 0$ relative to a grounded chamber wall ($\phi_W = 0$) of area $A_W$, with bulk plasma potential $\phi_p$. Denote bulk densities $n_{e0}$, $n_{-0} = \alpha n_{e0}$, $n_{+0} = (1+\alpha)n_{e0}$, temperature ratios $\gamma_- = T_e/T_-$, $\gamma_+ = T_e/T_+$, $\tau = T_+/T_- = \gamma_-/\gamma_+$, and mass ratios $\mu_\pm = m_\pm/m_e$, $M_r = m_+/m_-$.

At the grounded wall ($\phi_p > 0$), positive ions enter the positive-ion sheath after traversing the Braithwaite–Allen/Sheridan electronegative presheath (potential drop $\eta_s = e\Delta\phi_{\mathrm{ps}}/T_e$, sheath-edge electronegativity $\alpha_{s,+} = \alpha e^{-(\gamma_- - 1)\eta_s}$):
$$\eta_s = \frac{1}{2}\frac{1+\alpha_{s,+}}{1+\gamma_- \alpha_{s,+}}, \qquad u_{B+} = \sqrt{\frac{T_+}{m_+} + \frac{T_e}{m_+}\frac{1+\alpha_{s,+}}{1+\gamma_-\alpha_{s,+}}}, \qquad \Gamma_{+,W}^{\mathrm{B}}(\alpha) = n_{e0}\left(e^{-\eta_s} + \alpha e^{-\gamma_-\eta_s}\right) u_{B+}.$$
For $\gamma_- > 5 + \sqrt{24} \approx 9.899$, $\eta_s(\alpha)$ is triple-valued over a finite $\alpha$ interval; following Sheridan et al. (1999) (reviewed in Singh & Karkari 2021), the physical branch maximizes $\Gamma_{+,W}$, producing a discontinuous jump at $\alpha_{\mathrm{BA}}(\gamma_-)$ ($2.6222, 4.5495, 5.9981$ at $\gamma_- = 20, 40, 60$). Retarded negative species reach the wall with $\Gamma_{e,W} = \frac{1}{4}n_{e0}\bar{v}_e e^{-e\phi_p/T_e}$ and $\Gamma_{-,W} = \frac{1}{4}\alpha n_{e0}\bar{v}_- e^{-e\phi_p/T_-}$, where $\bar{v}_s = \sqrt{8T_s/(\pi m_s)}$.

At the positively biased electrode ($\phi_E > \phi_p$), positive ions are retarded ($\Gamma_{+,E} = \frac{1}{4}(1+\alpha)n_{e0}\bar{v}_+ e^{-e(\phi_E-\phi_p)/T_+}$) while both electrons and negative ions are collected. In the flowing-Maxwellian Bohm closure (Scheiner et al. 2015; Baalrud et al. 2020, §2.1):
$$\Gamma_{e,E} = e^{-1/2} n_{e0}\sqrt{\frac{T_e + T_+}{m_e}}, \qquad \Gamma_{-,E} = e^{-1/2} \alpha n_{e0}\sqrt{\frac{T_+ + T_-}{m_-}}.$$
Global current balance $A_W(\Gamma_{+,W} - \Gamma_{e,W} - \Gamma_{-,W}) = A_E(\Gamma_{e,E} + \Gamma_{-,E} - \Gamma_{+,E})$ with $\Gamma_{e,W}, \Gamma_{-,W}, \Gamma_{+,E} \to 0$ yields the maximum area ratio for a monotonic negative sheath:
$$\left(\frac{A_E}{A_W}\right)_{\max}(\alpha) = \frac{\Gamma_{+,W}^{\mathrm{B}}(\alpha)}{\Gamma_{e,E}(\alpha) + \Gamma_{-,E}(\alpha)} = \frac{\left(e^{-\eta_s} + \alpha e^{-\gamma_-\eta_s}\right)\sqrt{\frac{\tau}{\gamma_-} + \frac{1+\alpha_{s,+}}{1+\gamma_-\alpha_{s,+}}}}{e^{-1/2}\left[\sqrt{\mu_+(1+\gamma_+^{-1})} + \alpha\sqrt{M_r(1+\tau)/\gamma_-}\right]}.$$
Checking both limits:
- As $\alpha \to 0$: $\eta_s = 1/2$, giving $(A_E/A_W)_{\max}(0) = \sqrt{m_e/m_+} = \mu/\alpha_e$ (since $\mu = \sqrt{2\pi e^{-1} m_e/m_+}$ and $\alpha_e = \sqrt{2\pi}e^{-1/2}$ in Baalrud et al. 2020, Eq. 2).
- As $\alpha \to \infty$: $\eta_s \to 1/(2\gamma_-)$, $e^{-\gamma_-\eta_s} \to e^{-1/2}$, giving $(A_E/A_W)_{\max}(\infty) = \sqrt{m_-/m_+}$, confirming the qualitative expectation noted in Baalrud et al. (2020, §7.4).
- For $0 < \alpha < \alpha_{\mathrm{BA}}$: $\Gamma_{+,W}$ stays nearly constant on the electropositive branch while $\Gamma_{-,E}$ grows linearly with $\alpha$, causing a slight pre-bifurcation dip in $(A_E/A_W)_{\max}$ before it jumps at $\alpha_{\mathrm{BA}}$ and increases linearly toward $\sqrt{m_-/m_+}$.

To solve smoothly for $\phi_p(\alpha)$ across all $\alpha$ (including the shallow-sheath ion-ion regime where $e\phi_p/T_i \lesssim 1$ and positive-ion collection reverts to random thermal flux $\frac{1}{4}n_{+0}\bar{v}_+$ per Baalrud et al. 2020, §2.1 & §3.3), each attracted flux is interpolated smoothly via $\Gamma_s(\Delta\phi) = \Gamma_{s,\mathrm{th}} + (\Gamma_{s,\mathrm{B}} - \Gamma_{s,\mathrm{th}})\tanh(e\Delta\phi/T_{\mathrm{eff}})$.

### 2. Generalized Negative-Sheath Bohm Criterion and 1D Sheath Equations (Part A2–A3)

Let the bulk plasma sit at $x \to -\infty$ and the positive electrode at $x = x_E$, with $\phi(x)$ increasing monotonically across the negative sheath ($\phi_E > \phi_s$, $d\phi/dx > 0$, $\rho_q = e(n_+ - n_e - n_-) < 0$). Expanding Poisson's equation $d^2\phi/dx^2 = -\rho_q/\epsilon_0$ around the quasineutral sheath edge $\phi_s$ ($\rho_q(\phi_s) = 0$) requires $d\rho_q/d\phi|_{\phi_s} \le 0$ for a non-oscillatory negative space-charge layer. With Boltzmann positive ions $n_+(\phi) = n_{+s}\exp(-e(\phi-\phi_s)/T_+)$ and collisionless isothermal electron and negative-ion fluids near the sheath edge ($n_s V_s = \text{const}$, $m_s V_s dV_s/d\phi = e - (T_s/n_s)dn_s/d\phi \implies dn_s/d\phi = -e n_s/(m_s V_s^2 - T_s)$), we obtain:
$$\frac{1}{1+\alpha_s}\frac{T_+}{m_e V_{es}^2 - T_e} + \frac{\alpha_s}{1+\alpha_s}\frac{T_+}{m_- V_{-s}^2 - T_-} \le 1,$$
where $\alpha_s = n_{-s}/n_{es}$. Defining $M_{es} = V_{es}/\sqrt{T_e/m_e}$ and $M_{-s} = V_{-s}/\sqrt{T_-/m_-}$:
1. At $\alpha_s = 0$, $V_{es} \ge \sqrt{(T_e+T_+)/m_e} \equiv v_{eB}$ (Scheiner et al. 2015, Eq. 2).
2. At $\alpha_s \to \infty$, $V_{-s} \ge \sqrt{(T_++T_-)/m_-} \equiv c_{s-}$.
3. For arbitrary $\alpha_s$, the individual Bohm pair $(M_{es}, M_{-s}) = (\sqrt{1+\gamma_+^{-1}}, \sqrt{1+\tau})$ satisfies equality identically: $\frac{1}{1+\alpha_s}\cdot 1 + \frac{\alpha_s}{1+\alpha_s}\cdot 1 = 1$.
4. For general (kinetic or subsonic) electron response with normalized sheath-edge gradient $\kappa_e \equiv -\frac{T_+}{e n_{es}}\frac{dn_e}{d\phi}|_{x_s}$ (e.g. for collisionless half-Maxwellian electrons accelerated through presheath potential $\eta_s = e\phi_s/T_+$, $n_e(\eta) = n_{e0}\operatorname{erfcx}(\sqrt{\eta/\gamma_+})$ gives $\kappa_e^{\mathrm{kin}} = \frac{1}{\gamma_+}\left[\frac{1}{\sqrt{\pi \eta_s/\gamma_+}\,\operatorname{erfcx}(\sqrt{\eta_s/\gamma_+})} - 1\right]$), equality yields
   $$m_- V_{-s}^2 = T_- + \frac{\alpha_s}{1 + \alpha_s - \kappa_e}\, T_+,$$
   quantifying how electrons depress (for $\kappa_e < 1$) or elevate (for $\kappa_e > 1$) $V_{-s}$ away from $c_{s-}$.

Inside the collisionless negative sheath ($\chi \equiv e(\phi-\phi_s)/T_e \in [0, \chi_E]$, length $\xi = x/\lambda_{D0,s}$ with $\lambda_{D0,s} = \sqrt{\epsilon_0 T_e/(e^2 n_{+s})}$), we solve Poisson's equation $d^2\chi/d\xi^2 = n_e(\chi) + n_-(\chi) - e^{-\gamma_+\chi}$ under two independent closures:
- **Isothermal Fluid (Lambert-$W$) Closure** (generalizing Scheiner et al. 2015, Eq. 15):
  $$M_e^2 - 2\ln M_e = 2\chi + M_{es}^2 - 2\ln M_{es} \equiv Z_e(\chi), \qquad M_-^2 - 2\ln M_- = 2\gamma_-\chi + M_{-s}^2 - 2\ln M_{-s} \equiv Z_-(\chi),$$
  whose supersonic accelerating branches are $M_s(\chi) = \sqrt{-W_{-1}(-e^{-Z_s(\chi)})}$, giving $n_e(\chi) = \frac{1}{1+\alpha_s}\frac{M_{es}}{M_e(\chi)}$ and $n_-(\chi) = \frac{\alpha_s}{1+\alpha_s}\frac{M_{-s}}{M_-(\chi)}$.
- **Collisionless Kinetic Vlasov–Poisson Closure**:
  For half-line ($v_x \ge 0$) flowing Maxwellians $f_s(v_x, 0) \propto \exp[-(v_x/v_{Ts} - u_{ds})^2] H(v_x)$ (with $u_{ds}$ matched to the Bohm mean speed or $u_{ds} = 0$ for effusive half-Maxwellians), Liouville conservation $v_x^2 = u^2 + v_{Ts}^2 \chi_s$ yields
  $$\frac{n_s^{\mathrm{kin}}(\chi_s)}{n_{s0}} = \frac{\int_0^\infty \frac{u}{\sqrt{u^2 + \chi_s}} e^{-(u - u_{ds})^2}\,du}{\int_0^\infty e^{-(u - u_{ds})^2}\,du}, \qquad \chi_e = \chi, \quad \chi_- = \gamma_-\chi,$$
  reducing analytically to $\operatorname{erfcx}(\sqrt{\chi_s})$ when $u_{ds} = 0$.

Integrating Poisson's equation once gives the first-integral normalized electric field $|E(\chi)| = \sqrt{2\int_0^\chi [n_e(\chi') + n_-(\chi') - e^{-\gamma_+\chi'}]\,d\chi'}$ and spatial coordinate $\xi(\chi) = \int_{\chi_{10\%}}^\chi d\chi'/|E(\chi')|$ from the $10\%$ charge-separation sheath edge to $\chi_E$. For $\chi \gg 1$, both closures obey the two-species negative Child–Langmuir law:
$$\frac{n_-(\chi)}{n_e(\chi)} \to \frac{\Gamma_- \sqrt{m_-}}{\Gamma_e \sqrt{m_e}} = \alpha_s \sqrt{\frac{T_+ + T_-}{T_e + T_+}}, \qquad \frac{l_s(\alpha_s \to \infty)}{l_s(\alpha_s = 0)} \to \left(\frac{T_e + T_+}{T_+ + T_-}\right)^{1/4},$$
whereas the electrode current ratio is $I_-/I_e = \Gamma_-/\Gamma_e = \alpha_s \sqrt{\frac{m_e}{m_-}\frac{T_++T_-}{T_e+T_+}}$, yielding the separated thresholds $\alpha_{\mathrm{chg,asym}} = \sqrt{(T_e+T_+)/(T_++T_-)}$ and $\alpha_{\mathrm{flux}} = \sqrt{(m_-/m_e)(T_e+T_+)/(T_++T_-)}$. Because $n_-(\chi)$ starts above $n_e(\chi)$ at $\chi = 0$ whenever $\alpha_s > 1$ yet drops below $n_e(\chi)$ at $\chi \gg 1$ whenever $\alpha_s < \alpha_{\mathrm{chg,asym}}$, a two-layer stratified sheath forms throughout $1 < \alpha_s < \alpha_{\mathrm{chg,wall}}$.

### 3. 3-Species Kinetic Dispersion, Universal Ion–Ion Theorem, and BGK Damping (Part B1)

Normalizing to positive-ion scales ($\omega_{p+} = \sqrt{e^2 n_+ /(\epsilon_0 m_+)}$, $\lambda_{D+} = \sqrt{\epsilon_0 T_+/(e^2 n_+)}$, $c_+ = \sqrt{T_+/m_+}$, $\hat{k} = k\lambda_{D+}$, $\hat{\omega} = \omega/\omega_{p+}$, $f_e = (1+\alpha)^{-1}$, $f_- = \alpha(1+\alpha)^{-1}$), the 1D electrostatic kinetic dielectric function for drifting Maxwellians $(V_e, V_+, V_-)$ is nonsingular for all $\alpha \in [0, \infty]$:
$$\hat{\varepsilon}(\hat{k}, \hat{\omega}) = 1 - \frac{1}{2\hat{k}^2}\left[\frac{f_e}{\gamma_+} Z'(\xi_e) + Z'(\xi_+) + f_- \tau Z'(\xi_-)\right] = 0, \qquad \xi_s = \frac{\hat{\omega} - \hat{k}\hat{V}_s}{\hat{k} \hat{v}_{Ts}},$$
where $Z(\xi) = i\sqrt{\pi}\,\mathrm{wofz}(\xi)$, $Z'(\xi) = -2[1 + \xi Z(\xi)]$, $\hat{v}_{T+} = \sqrt{2}$, $\hat{v}_{T-} = \sqrt{2M_r/\tau}$, $\hat{v}_{Te} = \sqrt{2\mu_+\gamma_+}$. Note that $\hat{\varepsilon}$ depends only on $q_s^2 = e^2$, while electronegativity enters through $f_e + f_- = 1$ (instead of $n_1 + n_2 = n_e$ for two positive ions), producing an enhanced effective screening ratio $\gamma_{\mathrm{eff}}(\alpha) = (1+\alpha)\gamma_+$.

In the adiabatic-electron limit ($Z'(\xi_e) \to -2$), marginal stability occurs at $\hat{k} \to 0$ (Baalrud et al. 2015), giving the Penrose marginal-stability condition:
$$Z'(u_0) + f_- \tau Z'\!\left(\frac{u_0 - \Delta V_c/v_{T+}}{\sqrt{M_r/\tau}}\right) = \frac{2 f_e}{\gamma_+},$$
where $u_0 \in (0, \Delta V_c/v_{T+})$ solves $\operatorname{Im}[\text{LHS}] = 0$.

**Theorem (Universal Equal-Temperature Ion–Ion Threshold)**: As $\alpha \to \infty$ ($f_e \to 0, f_- \to 1$) with $\tau = 1$ ($T_+ = T_-$), let $x_0 = 0.924138873$ be the unique positive root of $\operatorname{Re} Z'(x_0) = 0$. Choosing $u_0 = x_0$ and $(u_0 - \Delta V_c/v_{T+})/\sqrt{M_r} = -x_0$ makes both real and imaginary parts of $Z'(u_0) + Z'((u_0 - \Delta V_c/v_{T+})/\sqrt{M_r})$ vanish identically for **every** $M_r$, since $\operatorname{Im} Z'(-x_0) = -\operatorname{Im} Z'(x_0)$ and $\operatorname{Re} Z'(-x_0) = \operatorname{Re} Z'(x_0) = 0$. Therefore:
$$\Delta V_c(\alpha \to \infty, \tau = 1) = x_0(v_{T+} + v_{T-}) = x_0(c_{s+} + c_{s-}) \approx 0.924139\,(c_{s+} + c_{s-}).$$
Immediate corollaries: (i) counterstreaming Bohm flows ($|V_- - V_+| = c_{s+} + c_{s-}$) exceed threshold by $1/x_0 - 1 = 8.21\%$ for all $M_r$; (ii) ballistic counterstreaming across a potential drop $\Delta\phi$ becomes unstable whenever $e\Delta\phi/T_i > x_0^2 = 0.8540$; and (iii) single-boundary flow ($V_+ = 0, V_- = c_{s-} = v_{T-}$) remains unstable at $\alpha \to \infty$ only if $v_{T-} > x_0(v_{T+}+v_{T-}) \iff M_r > [x_0/(1-x_0)]^2 = 148.40$ (at finite $\alpha$ and $\gamma_+ = 40$, electron screening lowers the minimum critical mass ratio to $M_{r,\mathrm{crit}} = 6.1032$).

Ion–neutral collisions (frequency $\nu_s$) are modeled both via Krook damping ($\omega \to \omega + i\nu_s$) and particle-conserving BGK relaxation toward a **stationary** neutral Maxwellian ($V_n = 0$, $T_n = T_i$):
$$\chi_s^{\mathrm{BGK-stat}} = -\frac{\omega_{ps}^2}{k^2 v_{Ts}^2}\frac{Z'(\xi_s^c)}{1 + i\frac{\nu_s}{k v_{Ts}} Z(\xi_{n,s}^c)}, \qquad \xi_s^c = \frac{\omega + i\nu_s - k V_s}{k v_{Ts}}, \quad \xi_{n,s}^c = \frac{\omega + i\nu_s}{k v_{Ts}},$$
which recovers ohmic/mobility damping $\chi_s \to i\omega_{ps}^2/(\omega\nu_s)$ as $\nu_s \to \infty$ without the spurious resistive instability produced by relaxing to a drifting background.

### 4. Quasilinear IEF, Nonlinear 1D-1V Vlasov–Poisson, and 1D Boundary-Layer Fluid-IEF Equations (Part B2)

Taking the momentum moment of the spatially averaged Vlasov equation yields the wave-particle friction density:
$$R_s^{\mathrm{IEF}} = q_s\langle \delta n_s\,\delta E\rangle = \sum_k k\epsilon_0 |\delta E_k|^2 \operatorname{Im}\chi_s(k, \omega_k), \qquad \sum_s R_s^{\mathrm{IEF}} = 0.$$
For a dominant growing mode $(k, \omega_k)$ with wave energy density $\mathcal{E}_{\mathrm{wave}} = \frac{1}{2}\epsilon_0\langle\delta E^2\rangle$, $R_+^{\mathrm{IEF}}/\mathcal{E}_{\mathrm{wave}} = 2k\operatorname{Im}\chi_+(k, \omega_k) = -R_-^{\mathrm{IEF}}/\mathcal{E}_{\mathrm{wave}} > 0$ when $V_+ < \omega_r/k < V_-$. Because $+$/$-$ ions have opposite drifts ($V_+ < 0 < V_-$), $R_+^{\mathrm{IEF}} > 0$ opposes $V_+ < 0$ and $R_-^{\mathrm{IEF}} < 0$ opposes $V_- > 0$, **simultaneously decelerating both ion species**.

We verify this directly via a Strang-split Fourier-spectral 1D-1V Vlasov–Poisson solver evolving $f_+(x,v,t)$ and $f_-(x,v,t)$ self-consistently with nonlinear Boltzmann electrons $n_e(x) = f_e e^{\phi/\gamma_+}/\langle e^{\phi/\gamma_+}\rangle$ ($N_x = 64$, $N_v = 256$, velocity domain $\pm 12 v_{\mathrm{th}}$).

To evaluate the steady-state spatial feedback on boundary-layer profiles, we couple $R_{\mathrm{IEF}} = K_{\mathrm{IEF}} n_- \max(0, V_- - V_+ - \Delta V_c)$ into two 1D quasineutral two-ion + Boltzmann-electron boundary models:
1. **1D Volume-Sourced DC Column BVP** ($\xi \in [0, 1]$, cathode at $\xi = 0$ with $V_- = 0$, anode at $\xi = 1$ with $V_+ = 0$, fluxes $g_+ = -S_0(1-\xi)$, $g_- = +r_S S_0 \xi$): the $2\times 2$ momentum-quasineutrality determinant vanishes precisely at the Braithwaite–Allen cathode Bohm speed ($\xi = 0$) and generalized negative-sheath anode Bohm speed ($\xi = 1$).
2. **1D Supersonic Counterstreaming Transition Layer** (constant fluxes $n_+ U_+ = G_+$, $n_- V_- = G_-$ across $x \in [0, L]$ with $U_+ = -V_+ > 1$, $V_- > \sqrt{M_r/\tau}$): eliminating $dU_+/dx$ and $dV_-/dx$ via quasineutrality yields
   $$\frac{d\eta}{dx} = \frac{A_+(\nu_+ n_+ U_+ + R_{\mathrm{IEF}}) + A_-(\frac{\nu_-}{M_r} n_- V_- + R_{\mathrm{IEF}})}{n_+ A_+ + n_- A_- - n_e/\gamma_+}, \qquad A_+ = \frac{1}{U_+^2 - 1}, \quad A_- = \frac{1}{V_-^2/M_r - \tau^{-1}}.$$
   Because $R_{\mathrm{IEF}} > 0$ enters both numerator terms positively, IEF directly amplifies $|E| = d\eta/dx$ as an anomalous ion–ion resistivity. Similarly, in local mobility balance ($|E| = U_+ + f_- K_{\mathrm{IEF}}(\Delta V - \Delta V_c) = M_r^{-1/2} V_- + K_{\mathrm{IEF}}(\Delta V - \Delta V_c)$), solving explicitly gives
   $$\Delta V - \Delta V_c = \frac{(1+\sqrt{M_r})|E| - \Delta V_c}{1 + (f_- + \sqrt{M_r})K_{\mathrm{IEF}}}, \quad U_+ = |E| - f_- \hat{R}, \quad V_- = \sqrt{M_r}(|E| - \hat{R}),$$
   demonstrating both drift clamping ($\Delta V \to \Delta V_c$ as $K_{\mathrm{IEF}} \gg 1$) and finite-$\alpha$ asymmetric negative-ion braking ($1/f_- = 1 + 1/\alpha > 1$).

---

## Verification

All numerical results and theoretical identities are independently verified by [verify.py](file:///workspace/submission/PC-001764/verify.py) (Python 3, stdlib + `numpy` + `scipy` only, no network, **all 6 modules pass with 0 warnings in 33.16 s**, exit code 0). Key reproduced outputs:

### Module 1 — Global Current Balance & Area-Ratio Criterion ($\gamma_- = 40, \tau = 1$, Bohm closure)

| Gas | $(A_E/A_W)_{\max}(0)$ | $\alpha=3.2$ (dip) | $\alpha=10$ | $\alpha=100$ | $\alpha=10^3$ | $\alpha=10^5$ | $\sqrt{m_-/m_+}$ | $\alpha_{\mathrm{flux}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $\text{O}_2$ ($\text{O}_2^+/\text{O}^-$) | $0.00414$ | $0.00412$ | $0.01016$ | $0.0820$ | $0.3993$ | $0.7017$ | $0.7071$ | $773.2$ |
| $\text{H}_2$ ($\text{H}_2^+/\text{H}^-$) | $0.01656$ | $0.01629$ | $0.03915$ | $0.2441$ | $0.5933$ | $0.7058$ | $0.7071$ | $193.3$ |
| $\text{SF}_6$ ($\text{SF}_5^+/\text{SF}_6^-$) | $0.00208$ | $0.00208$ | $0.00514$ | $0.0446$ | $0.3218$ | $1.0477$ | $1.0722$ | $2335.8$ |
| $\text{SF}_6$ ($\text{SF}_5^+/\text{F}^-$) | $0.00208$ | $0.00207$ | $0.00511$ | $0.0415$ | $0.2102$ | $0.3836$ | $0.3868$ | $842.6$ |
| Equal-mass ($32\text{ u}/32\text{ u}$) | $0.00414$ | $0.00413$ | $0.01020$ | $0.0848$ | $0.4782$ | $0.9892$ | $1.0000$ | $1093.5$ |

Braithwaite–Allen/Sheridan jumps: $\alpha_{\mathrm{BA}} = 2.6222, 4.5495, 5.9981$ ($\gamma_- = 20, 40, 60$). Ion-to-negative sheath flip at $e\phi_E/T_e = 15$: $\alpha_{\mathrm{flip}} = 34.59$ (medium $\text{O}_2$ electrode $A_E/A_W = 0.05$) and $\alpha_{\mathrm{flip}} = 1370.7$ (symmetric $\text{SF}_5^+/\text{SF}_6^-$, $A_E/A_W = 1$).

### Modules 2 & 3 — 1D Fluid (Lambert-$W$) vs Kinetic Vlasov–Poisson Negative Sheaths ($\gamma_- = 40, \tau = 1$)

Kinetic quadrature benchmark vs $\operatorname{erfcx}(\sqrt{\chi})$: max relative error $1.88 \times 10^{-6}$. Fixed sheath drop $\Delta\phi_s = 10\,T_e/e$:

| $\alpha_s$ | $l_s/\lambda_{D0,s}$ (Fluid) | $l_s/\lambda_{D0,s}$ (Kinetic) | $|E_E|/E_0$ (Fluid) | $|E_E|/E_0$ (Kinetic) | $f_-^{\mathrm{chg,int}}$ | $f_-^{\mathrm{wall}}$ | $x_*/l_s$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| $0.00$ | $6.7048$ | $6.5483$ | $2.5040$ | $2.5631$ | $0.0000$ | $0.0000$ | — |
| $1.00$ | $8.0450$ | $7.9120$ | $2.0103$ | $2.0483$ | $0.2844$ | $0.1946$ | — |
| $2.00$ | $8.7343$ | $8.6205$ | $1.8161$ | $1.8450$ | $0.4391$ | $0.3258$ | $0.103$ |
| $3.00$ | $9.1591$ | $9.0569$ | $1.7108$ | $1.7344$ | $0.5379$ | $0.4203$ | $0.232$ |
| $4.00$ | $9.4466$ | $9.3544$ | $1.6444$ | $1.6646$ | $0.6066$ | $0.4915$ | $0.748$ |
| $10.00$ | $10.1991$ | $10.1413$ | $1.4892$ | $1.5010$ | $0.7917$ | $0.7073$ | — |
| $50.00$ | $10.8146$ | $10.8012$ | $1.3784$ | $1.3836$ | $0.9495$ | $0.9236$ | — |
| $10^5$ | $11.0073$ | $11.0023$ | $1.3463$ | $1.3496$ | $1.0000$ | $1.0000$ | — |

At $\chi_E = 10^5$, $l_s^{\mathrm{CL}}(\infty)/l_s^{\mathrm{CL}}(0) = 2.1167$ vs analytical $[(T_e+T_+)/(T_++T_-)]^{1/4} = 2.1278$ ($0.52\%$ difference). Half-Maxwellian kinetic closure at $\chi_E = 10$ gives expansion ratio $2.0593$ and wall-field ratio $0.4365$. Combined fixed-bias small-electrode transition ($\text{O}_2$, $A_E/A_W = 10^{-3}$, $e\phi_E/T_e = 15$): $\alpha = 0 \to 773.2 \to 10^4$ gives $\phi_p/T_e = 5.3322 \to 0.0474 \to 0.0060$, $l_s/\lambda_{D0,s} = 6.5705 \to 14.4554 \to 14.5054$, $|E_E|/E_0 = 2.4763 \to 1.5046 \to 1.5034$, $f_-^{\mathrm{chg,int}} = 0 \to 0.9964 \to 0.9997$, and $f_-^{\mathrm{cur}} = 0 \to 0.5000 \to 0.9282$.

### Module 4 — 3-Species Kinetic Dispersion, Universal Theorem & BGK Thresholds

- Asymptotic theorem $\Delta V_c(\infty)/v_{T-} = x_0(1 + M_r^{-1/2})$ verified to $\le 5.4 \times 10^{-8}$ across $M_r \in \{0.870, 1.0, 2.0, 6.684, 40.0\}$.
- Counterstreaming onset $\alpha_{\mathrm{II}} = 0.7138$ ($\text{SF}_5^+/\text{SF}_6^-$), $0.5582$ ($M_r=1$), $0.1321$ ($\text{O}_2^+/\text{O}^-$), $0.0004$ ($\text{SF}_5^+/\text{F}^-$); single-boundary critical mass ratio $M_{r,\mathrm{crit}} = 6.1032$ ($\gamma_+ = 40, \tau = 1$).
- Electron-driven mode handover ($\text{O}_2$, $V_e = v_{eB}$): $\gamma_{\max}/\omega_{p+} = 0.24891$ ($\alpha=0$) $\to 0.42737$ ($\alpha=20$, $+71.7\%$) $\to 0.34287$ ($\alpha=1000$), with $\lambda/\lambda_{D+} = 59.7 \to 273.5 \to 1749.3$.
- $\text{O}_2^+/\text{O}^-$ collisional damping thresholds ($n_+ = 10^{16}\text{ m}^{-3}$, $\sigma_{\mathrm{in}} = 5\times 10^{-19}\text{ m}^2$): Bohm counterstreaming $p_c^{\mathrm{BGK}} = 130.0, 105.5, 84.1\text{ mTorr}$ ($p_c^{\mathrm{Krook}} = 99.1, 90.4, 77.0\text{ mTorr}$) at $\alpha = 1, 5, 100$; double-layer counterstreaming ($\Delta V = 2.5\,v_{T-}$) $p_c^{\mathrm{BGK}} = 1008.3, 1072.0, 1064.0\text{ mTorr}$ ($p_c^{\mathrm{Krook}} = 553.5, 649.1, 675.9\text{ mTorr}$).

### Module 5 — Direct Nonlinear 1D-1V Vlasov–Poisson Simulation ($\text{O}_2^+/\text{O}^-$, $\alpha = 5$)

| Case | $\gamma_{\mathrm{lin}}/\omega_{p+}$ | $\gamma_{\mathrm{sim}}/\omega_{p+}$ (err) | QL $R_+/\mathcal{E}_E$ (th / sim, err) | $V_+$ shift | $V_-$ shift | $\Delta V$ drop | $\max|R_++R_-+R_e|$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1. Bohm counterstreaming | $0.03737$ | $0.03600$ ($3.67\%$) | $4.5450 / 4.5158$ ($0.64\%$) | $-1.414 \to -0.950$ | $+2.000 \to +0.858$ | $47.0\%$ | $7.74\times 10^{-15}$ |
| 2. DL counterstreaming | $0.28524$ | $0.28478$ ($0.16\%$) | $1.2737 / 1.2739$ ($0.02\%$) | $-2.000 \to -1.309$ | $+3.000 \to +1.352$ | $46.8\%$ | $8.91\times 10^{-15}$ |
| 3. Stable control ($V_+=0$) | $0.00000$ | — | — | $0.000 \to 0.000$ | $+2.000 \to +2.000$ | $0.0000\%$ | $<10^{-15}$ |

### Module 6 — Self-Consistent 1D Boundary-Layer Fluid-IEF Profiles ($\text{O}_2^+/\text{O}^-$)

- **6A (Quiescent 1D volume-sourced column, $\alpha = 10, \nu_n = 0.5$)**: $\max_x(V_- - V_+) = 1.9200\,c_+ < \Delta V_c = 3.1248\,c_+ \implies |\Delta S_0| = 0.0$ identically for $K_{\mathrm{IEF}} = 0$ vs $50$.
- **6B (Supersonic counterstreaming layer, $\alpha = 5, \nu_n = 0.1, L = 2.0, \Delta V_c = 3.1009\,c_+$)**:
  - Fixed incoming speeds ($V_-(0)=2.20, U_+(L)=1.60$): for $K_{\mathrm{IEF}} = 0, 0.2, 0.5, 1.0, 2.0, 5.0$, $\Delta\eta = 0.3170, 0.5724, 0.9497, 1.5623, 2.7212, 5.5345\,T_+/e$, so $\langle|E|\rangle/\langle|E_0|\rangle = 1.000, 1.806, 2.996, 4.928, 8.584, 17.459$, while $V_-(L)$ drops from $2.2082$ to $1.6909\,c_+$.
  - Fixed potential drop ($\Delta\eta = 3.0\,T_+/e, U_+(L)=1.50$): for $K_{\mathrm{IEF}} = 0.5, 1.0, 2.0, 5.0$, $\langle\Delta V\rangle = 6.1957, 4.6028, 3.8329, 3.3924\,c_+$ ($45.2\%$ reduction).
- **6C (Local mobility balance, $\alpha = 5, |E| = 2.0, K_{\mathrm{IEF}} = 20$)**: $U_+ = 2.000 \to 1.373$ ($-31.3\%$), $V_- = 2.828 \to 1.765$ ($-37.6\%$), $\Delta V = 4.828 \to 3.138$ (clamped near $\Delta V_c = 3.101$).

---

## Sources

### Full-Text Sources Read Directly
1. S. D. Baalrud, B. Scheiner, B. T. Yee, M. M. Hopkins, and E. V. Barnat, *Interaction of Biased Electrodes and Plasmas: Sheaths, Double Layers and Fireballs*, Plasma Sources Sci. Technol. **29**, 053001 (2020), `arXiv:1911.06424` (<https://arxiv.org/abs/1911.06424>) (source posing PC-1764 in §7.4; electropositive area-ratio criterion §2.1, general Bohm criterion §3.1, two-positive-ion IEF §3.2.2, electron sheaths §4, double sheaths §5).
2. B. Scheiner, S. D. Baalrud, B. T. Yee, M. M. Hopkins, and E. V. Barnat, *Theory of the Electron Sheath and Presheath*, Phys. Plasmas **22**, 123520 (2015), `arXiv:1510.03490` (<https://arxiv.org/abs/1510.03490>) (electron Bohm speed $v_{eB}$, pressure-driven presheath, Lambert-$W$ isothermal electron sheath, and electron-presheath ion-acoustic dispersion).
3. S. D. Baalrud, T. Lafleur, W. Fox, and K. Germaschewski, *Instability-Enhanced Friction in the Presheath of Two-Ion-Species Plasmas*, Plasma Sources Sci. Technol. **24**, 015034 (2015), `arXiv:1410.2773` (<https://arxiv.org/abs/1410.2773>) (kinetic two-ion dispersion threshold $k \to 0$ and PIC-MCC friction-force residual).
4. S. D. Baalrud, *Influence of Ion Streaming Instabilities on Transport Near Plasma Boundaries*, Plasma Sources Sci. Technol. **25**, 025008 (2016), `arXiv:1510.00991` (<https://arxiv.org/abs/1510.00991>) (Penrose criterion, Krook/BGK neutral damping, and two-ion-species IEF transport review).
5. P. Singh and S. K. Karkari, *Addressing the anomalies in determining negative ion parameters using electrostatic probes*, `arXiv:2109.09419` (<https://arxiv.org/abs/2109.09419>, 2021) (review of Braithwaite & Allen 1988, Sheridan, Chabert & Boswell 1999, and Bredin, Chabert & Aanesland 2014 electronegative positive-ion presheath/probe relations).

### Published Progress Records (Abstract & Metadata Verified via HAL / OpenAlex / Crossref; Full Text Paywalled)
6. N. Oudini, J.-L. Raimbault, P. Chabert, A. Meige, and A. Aanesland, *Particle-in-cell simulation of an electronegative plasma under direct current bias studied in a large range of electronegativity*, Phys. Plasmas **20**, 043501 (2013), `doi:10.1063/1.4798501` (<https://doi.org/10.1063/1.4798501>), HAL `hal-01549410v1`.
7. L.-Y. Luo, X.-L. Sun, M.-L. Zhang, Z.-B. Wang, J. Chen, H.-P. Li, D.-J. Jiang, and M.-S. Zhou, *Enhancing ion extraction from decaying plasmas using light negative ions*, J. Phys. D: Appl. Phys. (24 Nov 2025), `doi:10.1088/1361-6463/ae1f25` (<https://doi.org/10.1088/1361-6463/ae1f25>).
8. Physics Commons earlier-submissions check: <https://api.github.com/search/issues?q=repo:OpenRSI-Foundation/physics-commons+%22%5BPC-1764%5D%22+in:title> (`total_count: 0`).

---

## Comparison with known results

0. **Earlier Physics Commons submissions**: Queried GitHub API (`OpenRSI-Foundation/physics-commons` for `"[PC-1764]"`) — **0 prior submissions**.

1. **Baalrud et al. (2020) & Scheiner et al. (2015) [electropositive electron sheaths, $\alpha = 0$]**:
   Our generalized area-ratio criterion $(A_E/A_W)_{\max}(\alpha)$, negative-sheath Bohm criterion, and Lambert-$W$ fluid-Poisson sheath reduce identically at $\alpha = 0$ to Baalrud et al. (2020) Eq. (2) and Scheiner et al. (2015) Eqs. (2) and (15). We extend these across $\alpha \in (0, 10^5]$, quantifying the $\sim \sqrt{m_-/m_+}$ geometric opening anticipated qualitatively in Baalrud et al. (2020) §7.4, discovering the pre-$\alpha_{\mathrm{BA}}$ dip, the three-way separation of $\alpha = 1$, $\alpha_{\mathrm{chg}}$, and $\alpha_{\mathrm{flux}}$, the internal two-layer sheath stratification for $1 < \alpha_s < \alpha_{\mathrm{chg,wall}}$, and the $+71.7\%$ boost followed by $\lambda/\lambda_{D+} \propto \sqrt{1+\alpha}$ geometric cutoff of Scheiner et al.'s electron-presheath ion-acoustic instability.
2. **Oudini et al. (2013) [symmetric parallel plates, $A_E/A_W = 1$]**:
   Oudini et al. found four regimes in symmetric 1D DC-biased PIC-MCC simulations: no negative sheath for $\alpha < 50$, mixed electron/negative-ion neutralization with a negative sheath and electron-perturbed negative-ion entry speed for $50 < \alpha < 10^5$, and pure ion-ion behavior for $\alpha > 10^5$. Our global current-balance theory explains why symmetric electrodes lack an electron sheath at low $\alpha$ ($A_E/A_W = 1 \gg \sqrt{m_e/m_+}$) while small electrodes ($A_E/A_W < \sqrt{m_e/m_+}$) transition smoothly from an electron sheath at $\alpha = 0$ without ever flipping to an ion sheath. Furthermore, our generalized negative-sheath Bohm formula $m_- V_{-s}^2 = T_- + \frac{\alpha_s}{1+\alpha_s-\kappa_e}T_+$ explains quantitatively why electrons perturb $V_{-s}$ away from $c_{s-}$ at intermediate $\alpha$, and our current crossover $\alpha_{\mathrm{flux}} = 2335.8$ ($\text{SF}_5^+/\text{SF}_6^-$) lies squarely inside Oudini et al.'s $50 < \alpha < 10^5$ mixed-flux window while clarifying that sheath **space charge** transitions two orders of magnitude earlier ($\alpha_{\mathrm{chg}} \approx 2.6\text{--}4.5$).
3. **Baalrud et al. (2009, 2011, 2015, 2016) [two-positive-ion IEF] & Luo et al. (2025) [light-negative-ion extraction]**:
   Whereas two co-streaming positive ions merge toward a common speed ($V_1 - V_2 \to \Delta V_c$) with $n_1 + n_2 = n_e$, counterstreaming $+$/$-$ ions obey $n_+ = (1+\alpha)n_e$ and undergo **mutual deceleration** (with asymmetric stronger braking of negative ions at finite $\alpha$) and **anomalous resistivity electric-field steepening**. Our critical mass ratio $M_{r,\mathrm{crit}} = 6.103$ for single-boundary negative-presheath instability directly reconciles why moderate-mass quiescent discharges ($\text{O}_2$, $\text{H}_2$) remain ion–ion stable in single-boundary presheaths unless counterstreaming ($V_+ V_- < 0$) is driven by a double layer or opposing boundary, whereas introducing light negative ions ($M_r \gg 6.1$, such as $\text{H}^-$ in $\text{Ar}^+$ or heavy target ions as in Luo et al. 2025) immediately unlocks ion–ion streaming instability and strong inter-species momentum transfer even at a single extraction sheath.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-103 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
