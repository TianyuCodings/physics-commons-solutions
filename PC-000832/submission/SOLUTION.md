# PC-000832 (PC-832): Production of Runaway Electrons in Lightning-Associated Gamma-Ray Flashes

## Result

We develop a hybrid deterministic/Monte Carlo transport, three-dimensional leader-geometry, and nonlinear self-quenching framework for runaway electron seeding and relativistic feedback in lightning-associated terrestrial gamma-ray flashes (TGFs). Our framework couples **QED/NIST + 2D Fokker–Planck multigroup $S_N$ and 3D Monte Carlo photon transport** (using no empirical feedback-efficiency fits, with published macroscopic RREA avalanche fits $\lambda(E)$) to a **semi-empirical positron feedback channel** (combining NIST XCOM $\sigma_{\mathrm{pp}}$ and analytic relativistic Dirac two-photon annihilation survival $S_+$ with Dwyer 2012's empirical Monte Carlo reversal fits $P_+, P_-$ and Stadnichuk & Svechnikova 2022's single-point GEANT4 fitted knock-on length $l_2 = 11400\text{ kV}/(E - 276\text{ kV/m})$).

We explicitly do **not** claim that observed TGF or flickering gamma-ray flash (FGF) brightness and timing are predicted or accounted for: as demonstrated in our self-consistent sensitivity analysis (Suite 7d-2), observed fluences and durations depend strongly on unmeasured thundercloud/leader geometries $(E_0, d, R_\perp)$ and prescribed seed injection rates $S_{\mathrm{seed}}$. Rather, our verified results establish the following quantitative constraints on seeding, feedback thresholds, photon spectra, and self-quenching dynamics:

### 1. Resolution of the $2.4\times$ Field / $>10^3\times$ Gain Contradiction (Pasko et al. 2023, 2025 vs. Dwyer 2003 / Skeltved et al. 2014)

- **Full 11-Point Comparison Against Skeltved et al. (2014, Fig. 6 GEANT4 LBE):** Skeltved et al. (2014, Fig. 6, p. 9182) plot 11 GEANT4 **LBE** points (red triangles), 11 GEANT4 **LHEP** points (blue triangles), and the continuous black Dwyer (2003) curve. Extracting all 11 plotted GEANT4 LBE red-triangle centroids directly from the PDF vector stream—$d\delta = 19.4, 26.0, 39.0, 57.0, 78.0, 110.0, 185.0, 290.0, 598.0, 1120.0, 3300.0\text{ m}$ at $E/\delta = 2500, 2000, 1500, 1200, 1000, 800, 600, 500, 400, 350, 310\text{ kV/m}$—we benchmark two variants of our combined 1D model (`Mod_CD` using Coleman–Dwyer RREA $\lambda_{\mathrm{CD}}(E)$ and `Mod_LBE` using Skeltved Eq. 15 GEANT4 LBE $\lambda_{\mathrm{LBE}}(E)$, both coupling our multigroup $S_N$ Boltzmann–Fredholm X-ray solver with the semi-empirical positron channel) against all 11 plotted LBE points:
  - **Across ALL 11 plotted Fig. 6 LBE points ($d\delta = 19.4\text{--}3300\text{ m}$, $E/\delta = 310\text{--}2500\text{ kV/m}$):** **`-2.90%` to `+7.27%`** with Coleman–Dwyer RREA parameters (`Mod_CD`, ratios `0.971–1.073`) and **`+1.91%` to `+10.75%`** with GEANT4 LBE parameters (`Mod_LBE`, ratios `1.019–1.108`).
  - **Across the compact + transition subset ($d\delta = 19.4\text{--}290\text{ m}$, 8 plotted points, $E/\delta = 500\text{--}2500\text{ kV/m}$):** **`-0.02%` to `+7.27%`** (`Mod_CD`) and **`+2.14%` to `+10.75%`** (`Mod_LBE`), with errors peaking in the X-ray $\leftrightarrow$ positron transition zone at **`+4.64%` / `+7.51%`** at `(110 m, 800 kV/m)` (`Mod_CD = 837.1`, `Mod_LBE = 860.0 kV/m`, $f_{\mathrm{Pos}} = 0.12$) and **`+7.27%` / `+10.75%`** at `(185 m, 600 kV/m)` (`Mod_CD = 643.6`, `Mod_LBE = 664.5 kV/m`, $f_{\mathrm{Pos}} = 0.45$). This $+4.6\text{--}7.3\%$ (`CD`) / $+7.5\text{--}10.8\%$ (`LBE`) overshoot in the transition zone occurs precisely in the $E/\delta \approx 600\text{--}800\text{ kV/m}$ range where our semi-empirical 1D positron model underestimates GEANT4 in Suite 3 (`20–30%` low at $E/n = 593\text{--}652\text{ kV/m}$) and omits secondary positron bremsstrahlung and $511\text{ keV}$ annihilation photons (which Skeltved et al. 2014, Sec. 1.3 note are included in GEANT4).
  - **Across the compact X-ray-dominated subset ($d\delta = 19.4\text{--}78.0\text{ m}$, 5 plotted points, $f_X = 96\text{--}100\%$):** **`-0.02%` to `+1.77%`** (`Mod_CD`: $2544.3, 2022.6, 1518.3, 1199.8, 1004.5\text{ kV/m}$) and **`+2.14%` to `+3.46%`** (`Mod_LBE`: $2586.4, 2057.2, 1546.5, 1225.7, 1028.6\text{ kV/m}$).
  - **Across the long positron-dominated subset ($d\delta = 598\text{--}3300\text{ m}$, 3 plotted points, $f_{\mathrm{Pos}} = 96\text{--}100\%$):** **`-2.90%` to `-2.06%`** (`Mod_CD`: $391.8, 339.9, 303.4\text{ kV/m}$) and **`+1.91%` to `+3.38%`** (`Mod_LBE`: $409.4, 356.7, 320.5\text{ kV/m}$).
  - **Separate Non-Plotted Text Estimate (`390 kV/m` at `~770 m`):** Skeltved et al. (2014, Sec. 4.3, p. 9186 & Fig. 11 dotted reference lines) separately quote an estimated `390 kV/m` at `~770 m` (`~300 MV`) read from their smoothed Fig. 11 curve; this value is an estimate from the paper's text rather than a plotted Fig. 6 point. Evaluated at $d\delta = 770\text{ m}$, our model gives `366.5 kV/m` (`Mod_CD`, `-6.03%`) and `383.7 kV/m` (`Mod_LBE`, `-1.62%`).
  - Simultaneously, our 1D truncated uncollided-photoelectric eigenvalue reproduces Pasko et al. (2023)'s `E0x` Row 3 ($\xi_{\mathrm{pe}} = 5\times 10^{-3}$) to within **`-1.98%` to `-0.05%`**.
- Pasko et al. (2023, p. 8)'s attribution of the $2.4\times$ lower Dwyer/Skeltved threshold to a sea-level interaction-frequency artifact in Skeltved's 10 km cylinder is refuted (binary-collision similarity scaling at $\delta = 1$ is exact). Instead, scattering-order ($n = 0 \dots 30$, Neumann-vs-$S_N$ discrepancy $< 2\times 10^{-4}$) and spatial-component ablation at the plotted Fig. 6 LBE points proves that truncated uncollided ($n=0$) photoelectric feedback—the sole channel modeled by Pasko et al. (2023, 2025)—accounts for only **$0.08\%$** ($\Gamma_{\mathrm{pe,trunc}}^{(0)} = 7.0\times 10^{-4}$ vs. full $\Gamma_X = 0.8844$, a **$1270.2\times$** shortfall at $d\delta = 19.4\text{ m}, E/\delta = 2500\text{ kV/m}$, and **$2630.9\times$** at $d\delta = 39.0\text{ m}, E/\delta = 1500\text{ kV/m}$). Compact open-air X-ray feedback is driven by a **three-part multiplicative engine** omitted by Pasko et al. (2023, 2025):
  1. **External field-free stopping-zone bremsstrahlung radiator** above $z = d$ ($7.73\times$ boost at $19.4\text{ m}$; $13.41\times$ at $10\text{ m}$; $4.97\times$ at $39.0\text{ m}$);
  2. **Open-air upper ($z > d$) and lower ($z < 0$) Compton albedo** ($11.74\times$ boost at $19.4\text{ m}$; $8.22\times$ at $39.0\text{ m}$ relative to vacuum truncation);
  3. **All-order multi-scatter ($n \ge 2$) Compton downscattering cascade**, providing **$78.9\text{--}80.1\%$** of total X-ray feedback at $d\delta = 10\text{--}39\text{ m}$ with mean scatter order $\langle n \rangle = 4.44\text{--}4.53$ overall ($\langle n \rangle = 6.95\text{--}7.13$ for terminal photoelectric seeds and $2.50\text{--}2.94$ for Compton-recoil seeds). Photoelectric absorption supplies **$29.7\text{--}42.2\%$** of compact X-ray feedback (peaking at $42.2\%$ at $d\delta = 26.0\text{ m}$), with Compton recoil supplying the remaining **$57.8\text{--}70.3\%$**—but those photoelectric seeds arrive predominantly as the terminal step of a $\sim 7$-scatter Compton cascade rather than direct $n = 0$ backward emission.
- In 1D planar open air ($R_\perp = \infty$), combining our QED/FP X-ray operator with the semi-empirical positron channel places the 50/50 X-ray $\leftrightarrow$ Positron crossover at **$d_\times\delta = 198.6\text{ m}$, $E_\times/\delta = 620.4\text{ kV/m}$, $\Delta U_\times = 123.2\text{ MV}$**.

### 2. Positron-Channel Audit (Stadnichuk & Svechnikova 2022), Kinematic Pair Prohibition, and Chilingarian et al. (2025, Sec. 6)

- **Compton Backscattering Pair-Production Prohibition (Analytic QED Kinematics):** For any incident photon energy $k > 0$ and scattering angle $\theta \ge \pi/2$, $k' = \frac{k}{1 + (k/m_e c^2)(1-\cos\theta)} < m_e c^2 = 510.999\text{ keV} < 2 m_e c^2 = 1021.998\text{ keV}$, proving that backscattered photons cannot pair-produce; positron feedback is driven strictly by forward-beamed uncollided (and small-angle forward-scattered) photons inside the high-field region and is unaffected by external air albedo or stopping-zone radiation.
- **Length Audit & Opposite Electric-Field Trend on Stadnichuk & Svechnikova (2022, Table 1):** Replacing Stadnichuk & Svechnikova (2022)'s constant pair-production ($l_+ = 1687.8\text{ m}$) and annihilation ($l_x = 168.8\text{ m}$) lengths with NIST XCOM $\sigma_{\mathrm{pp}}(k)$ and relativistic Dirac annihilation survival $S_+(u; E)$—while retaining Dwyer (2012)'s empirical $P_+, P_-$ and Stadnichuk's single-point GEANT4 fitted $l_2 = 11400\text{ kV}/(E - 276\text{ kV/m})$—exposes two nearly cancelling $\sim 3\times$ length discrepancies in Stadnichuk & Svechnikova (2022): (i) their $l_+ = 1687.8\text{ m}$ is **$3.17\times$ shorter** than the NIST XCOM / screened-BH RREA spectrum-averaged value $\bar{\lambda}_+\delta = 5347.8\text{ m}$; (ii) their fixed $l_x = 168.8\text{ m}$ matches $0.89\lambda_{\mathrm{ann}}^{\mathrm{Dirac}}$ only near birth ($\varepsilon_+ = 1.5\text{ MeV}$, $166.6\text{ m}$), underestimating it by **$2.82\times$** at $7.3\text{ MeV}$ ($476.8\text{ m}$) and **$5.99\times$** at $20\text{ MeV}$ ($1010.3\text{ m}$), which artificially shifts their Eq. (18) cutoff to $276 + 7300/168.8 = 319.25 \approx 320\text{ kV/m}$. At $E/n = 310\text{ kV/m}$, Stadnichuk Eq. (18) gives $\Gamma_+ \equiv 0$, whereas the semi-empirical Dirac model yields $\Gamma_+ = 0.0449$ at $d\delta = 1500\text{ m}$ and $\Gamma_+ = 1.321$ at $d\delta = 2500\text{ m}$.
  - **Transparent Limitation vs. GEANT4 Table 1:** Evaluated across all 11 GEANT4 `option4` points of Stadnichuk & Svechnikova (2022, Table 1) at $10\text{ km}$ ($E = 200\text{--}300\text{ kV/m}$, $U_{\mathrm{G4}} = 9081.1\text{ kV}$), our semi-empirical `Dirac+EmpPos` model gives point-by-point ratios `Model / G4` spanning **`0.684` to `1.156`** (mean **`0.937 ± 0.168`**) and exhibits the **opposite electric-field trend** compared to GEANT4 `option4`: `Dirac+EmpPos` increases monotonically from `0.806` to `1.087` (slope `+0.0028/(kV/m)`, ratio rising `0.694 -> 1.156`, slope `+0.0051/(kV/m)`) while GEANT4 `option4` decreases from `1.16–1.21` down to `0.89–0.94` (slope `-0.0026/(kV/m)`). Replacing the fitted $l_2 = 11400/(E - 276)$ with Stadnichuk's constant sea-level value $l_2\delta = 36\text{ m}$ removes the rising trend (ratios flatten to **`0.579–0.707`**, mean **`0.642 ± 0.038`**), showing that the opposite trend reflects both the semi-empirical $l_2(E)$ / $P_\pm(E)$ scaling and omitted 1D model physics (energy-dependent deviations of actual GEANT4 $\lambda_{\mathrm{RREA}}^{\mathrm{G4}}(E)$ from a single-point hyperbola, omitted positron bremsstrahlung and $511\text{ keV}$ annihilation photons, and fixed $\varepsilon_+(0) = 1.5\text{ MeV}$ CSDA transport).
- **Critique of Chilingarian et al. (2025, `arXiv:2511.21723`, Sec. 6):** Their estimate $\Gamma_{\mathrm{RFD}} \sim 10^{-10}$ counts only backward-born pair positrons ($f_{\uparrow\downarrow} \sim 10^{-5}$) and omits electric-field reversal of forward-born ($\mu = -1$) positrons. Evaluating Dwyer (2012)'s **empirical Monte Carlo fit** gives $P_+(500\text{ kV/m}) = \mathbf{0.481}$ ($0.349\text{--}0.811$ for $400\text{--}1500\text{ kV/m}$). Independently corroborating the turnaround physics without using Dwyer's fit, our 2D Fokker–Planck backward Kolmogorov PDE augmented with the relativistic Dirac two-photon annihilation killing term yields pair-spectrum-averaged turnaround probability **$P_{+,\mathrm{FP+Dirac}}(500\text{ kV/m}) = 0.255$** (spanning **`0.135–0.581`** across $400\text{--}1500\text{ kV/m}$; continuum-scattering estimate omitting single large-angle Mott scattering)—still $> 2.5\times 10^4\times$ larger than Chilingarian's $\sim 10^{-5}$.

### 3. 3D Finite-Radius Channel Inversion, Conical Leader Polarity Asymmetry, Unscreened Coronas, and Illustrative Colliding-Leader Check

- **1D vs. 3D MC Cross-Check & Transverse Scale Separation:** Independent 3D vectorized track-length Monte Carlo agrees with our 1D $S_N$ solver at $R_\perp = \infty$ within **`-3.5%` to `+10.0%`** on $\Gamma_X$ across $d\delta = 19.4\text{--}300\text{ m}$ (`1.008, 1.015, 1.074, 1.100, 0.965`) and **`+2.4%` to `+18.3%`** on $\Gamma_{\mathrm{Pos}}$ (small-angle forward Compton pair enhancement in 3D MC). Multi-scatter X-ray feedback seeds spread transversely over **$\rho_{\mathrm{rms},X}\delta = 188.3\text{--}498.6\text{ m}$**—**$10\text{--}26\times$ wider** than positron transverse diffusion ($\rho_{\mathrm{rms},+}\delta \approx 19.5\text{ m}$ from Sedelnikov et al. 2025)—and incur round-trip times **$\tau_{\mathrm{fb},X}\delta = 1.11\text{--}2.62\,\mu\text{s}$**.
- **Finite-Radius Channel-Inversion Effect (Subject to Semi-Empirical Positron Channel):** Shrinking a cylinder from $R_\perp = \infty$ to leader scales ($R_\perp\delta = 10\text{--}40\text{ m}$) suppresses $\Gamma_X$ by **$23\text{--}357\times$** while $\Gamma_{\mathrm{Pos}}$ drops by $\le 26.2\%$. At $d\delta = 75\text{ m}, E/\delta = 1000\text{ kV/m}$, the model's positron share $f_{\mathrm{Pos}}$ inverts from **$4.2\%$** ($R_\perp = \infty$) to **$46.2\%$** ($40\text{ m}$), **$75.1\%$** ($20\text{ m}$), and **$92.1\%$** ($10\text{ m}$). Along the 3D threshold surface $E_0/\delta(d\delta, R_\perp\delta)$, the 50/50 crossover shifts from **$d_\times\delta = 198.6\text{ m}$** ($R_\perp = \infty$) down to **$\approx 75\text{ m}$** at $R_\perp\delta = 20\text{ m}$ ($f_{\mathrm{Pos}} = 0.50$ at $d\delta = 75\text{ m}, R_\perp\delta = 20\text{ m}$).
- **Conical Leader Streamer Zones (Field-Focused Positron Inversion):** In a 3D conical negative leader streamer zone ($E_{\mathrm{cr}}^-/\delta = 1250\text{ kV/m}$, $\Delta U_{\mathrm{st}} = E_{\mathrm{cr}}^- L_s$, $U_l = 2\Delta U_{\mathrm{st}}$), neutral X-rays radiating from the wide outer cap suffer $(\lambda/L_s)^2$ apex demagnification, setting the **pure QED/FP X-ray-only threshold** at **$\Delta U_{\mathrm{st}} = 128.8\text{ MV}$ ($U_l = 257.7\text{ MV}$)** (vs. Pasko 2023's 1D PE $160 / 320\text{ MV}$). Including our semi-empirical positron channel—whose positrons are electrically focused straight along converging radial field lines back to the apex—lowers the negative-cone threshold to **$\Delta U_{\mathrm{st}}^{\mathrm{crit},-} = 104.9\text{--}105.8\text{ MV}$ ($U_l^{\mathrm{crit},-} = 209.8\text{--}211.6\text{ MV}$, $L_s\delta = 83.9\text{--}84.6\text{ m}$)** with **$f_{\mathrm{Pos}} = 88.2\text{--}94.3\%$** ($\theta_c = 45^\circ\text{--}30^\circ$), remaining positron-dominated ($f_{\mathrm{Pos}} = 73.1\text{--}80.6\%$, $\Delta U_{\mathrm{st}} = 110.2\text{--}115.6\text{ MV}$) for apex-overshoot core cutoffs $r_0\delta = 5\text{--}10\text{ m}$. Positive streamer cones ($E_{\mathrm{cr}}^+/\delta = 440\text{ kV/m}$) require **$\Delta U_{\mathrm{st}}^{\mathrm{crit},+} = 193.0\text{--}198.1\text{ MV}$ ($U_l^{\mathrm{crit},+} = 386.0\text{--}396.2\text{ MV}$)** with **$f_{\mathrm{Pos}} = 92.8\text{--}97.2\%$**.
- **Unscreened Negative Corona Flashes (Celestin et al. 2015, Eq. 1):** Reproducing $\Delta U_{\mathrm{eff}} = 1.00, 1.87, 10.74, 27.67, 52.07\text{ MV}$ (vs. Celestin $1.1, 2.0, 11.0, 28.0, 53.0\text{ MV}$) and $M_{1\mathrm{p}} = 1.10\text{--}95.03$, our conservative on-axis upper bound gives $\Gamma_{\mathrm{corona}} \le 0.241$ ($\Gamma_X \le 0.0033$) even at $U_l = 300\text{ MV}$, confirming that unscreened corona flashes are strictly single-pass thermal-runaway sources without supercritical feedback.
- **Colliding Leaders (Wada et al. 2025 vs. Chilingarian et al. 2025, Sec. 7) — Illustrative Consistency Check & Sensitivity:** Wada et al. (2025) measure collision altitude $0.8\text{--}0.9\text{ km}$ ($\delta \approx 0.918$), average leader speeds $1.8$ and $0.9\text{ m}/\mu\text{s}$ ($v_{\mathrm{cl}} \approx 2.7\text{ m}/\mu\text{s}$), and gamma-ray timings ($-31\,\mu\text{s}$ onset, $-17\,\mu\text{s}$ high-sens saturation, $-12\,\mu\text{s}$ low-sens saturation, noting an uncorrected $\sim 3\,\mu\text{s}$ propagation delay), but do **not** independently measure $\Delta U_{\mathrm{gap}}$, $R_\perp$, instantaneous closing speed, or $S_{\mathrm{seed}}$.
  - **Parameter-Robust Refutation of Chilingarian Sec. 7:** Across the entire plausible $\Delta U_{\mathrm{gap}} \in [70, 90]\text{ MV}$ range, the RREA e-folding length in the closing gap compresses to **$\lambda(E) = 2.7\text{--}12.6\text{ m} \ll 70\text{ m}$** ($6.7\text{--}11.3$ e-foldings), robustly refuting Chilingarian et al. (2025, Sec. 7)'s weak-field $\lambda \approx 70\text{ m}$ objection.
  - **Illustrative Check & Full 2D `(R_perp, dU_gap)` Sensitivity:** An illustrative parameter choice $(\Delta U_{\mathrm{gap}} = 80\text{ MV}, R_\perp = 40\text{ m}, S_{\mathrm{seed}} = 3\times 10^{13}\text{ s}^{-1})$ crosses $\Gamma_{\mathrm{3D}} = 1$ at $t_{\mathrm{crit}} = -17.8\text{ to }-18.1\,\mu\text{s}$ ($\Delta h^* \approx 49\text{ m}$) and ramps $10\times$ at $-17.4\,\mu\text{s}$ and $100\times$/peak at $-14.6\text{ to }-11.2\,\mu\text{s}$. However, our full 2D sensitivity matrix (Suite 6b) demonstrates strong degeneracy: at $\Delta U_{\mathrm{gap}} = 80\text{ MV}$, varying $R_\perp = 20 \to 80\text{ m}$ shifts $t(\Gamma_{\mathrm{3D}}=1)$ from **$-12.8\,\mu\text{s}$ to $-23.1\,\mu\text{s}$** ($\Delta t = 10.3\,\mu\text{s}$); at $R_\perp = 40\text{ m}$, varying $\Delta U_{\mathrm{gap}} = 70 \to 90\text{ MV}$ shifts $t(\Gamma_{\mathrm{3D}}=1)$ from **$-11.0\,\mu\text{s}$ to $-25.5\,\mu\text{s}$** ($\Delta t = 14.4\,\mu\text{s}$); and pairs along the trade-off valley `(20 m, ~87 MV)`, `(40 m, 80 MV)`, `(60 m, 75 MV)`, `(80 m, ~73 MV)` all cross unity near $-17\text{ to }-18\,\mu\text{s}$. Thus Wada et al.'s timing is consistent with a broad parameter valley, not a unique determination of $(\Delta U_{\mathrm{gap}}, R_\perp)$.

### 4. Exact First-Integral Feedback Self-Quenching Law, Spectral Cutoffs, and Self-Consistent Sensitivity Study

- **First-Integral Feedback Self-Quenching Theorem:** Coupling Gourbin & Celestin (2024a, Eqs. 1, 3, 5) with supercritical feedback relaxation $dF/dt = [(\Gamma(E)-1)/\tau_{\mathrm{fb}}]F$, in the quasi-steady attachment regime ($\eta_{\mathrm{att}} = (\Gamma_0-1)/(\nu_{\mathrm{att}}\tau_{\mathrm{fb}}) \ll 1$) the ODE system admits the exact first integral
  $$\frac{N_e^{\mathrm{tot}}}{N_e^{\mathrm{GC}}(S)} = \ln\!\left(\frac{E_0}{E_{\mathrm{final}}}\right) = x_*(\Gamma_0, a), \qquad \int_0^{x_*} \Gamma\!\left(E_0 e^{-y}\right) dy = x_*, \qquad a = \frac{d\delta\,(E_0/\delta)}{U_0},$$
  where $N_e^{\mathrm{GC}}(S) = \frac{\varepsilon_0 \lambda_i \nu_{\mathrm{att}}}{q_e \mu_e} S \approx 2.011\times 10^{12}(\delta/0.254)\,S\text{ [m}^{-2}\text{]}$ is Gourbin & Celestin (2024a, Eq. 5). Verified in Suite 7b using **100% MC-computed $(\Gamma_{\mathrm{MC}}, \tau_{\mathrm{fb,MC}})$** at five self-consistent 3D geometries ($\Gamma_{\mathrm{MC}} \in [1.116, 2.874]$), the first integral matches the quasi-steady ODE to **`0.00–0.17%`** (with positive finite-attachment overshoot bounded by $\lesssim 0.65\,\eta_{\mathrm{att}}$).
- **Minimum Transverse Area Bound (Gourbin & Celestin 2024a, Eq. 5):** At $12\text{ km}$ ($\delta = 0.254$), producing $N_e = 10^{17}, 10^{18}, 10^{19}$ runaway electrons before $1/e$ Maxwell field screening requires minimum transverse radii **$R_{\perp,\min} = 125.8, 397.8, 1258.0\text{ m}$** ($R_{\perp,\min}\delta = 32.0, 101.0, 319.5\text{ m}$).
- **Screened Bethe–Heitler Spectral Cutoffs (Suite 7a):** $>10.55\text{ MeV}$ $^{14}\mathrm{N}(\gamma,n)^{13}\mathrm{N}$ photonuclear photons are strictly zero at stepped-leader drops $\Delta U_{\mathrm{eff}} \le 2\text{ MV}$ ($k_{99\%} = 0.69\text{--}1.15\text{ MeV}$), reach $f(>10.55\text{ MeV}) = 1.05\%$ at $\Delta U_{\mathrm{eff}} = 28\text{ MV}$, and saturate at the full RREA value **$1.42\%$** ($k_{99\%} = 11.98\text{ MeV}$) for $\Delta U_{\mathrm{eff}} \ge 50\text{ MV}$.
- **Withdrawal of v1 Six-Regime Synthesis & Self-Consistent Sensitivity Study (Suite 7d):** Auditing the withdrawn v1 Suite 7d table against our own 3D MC at identical $(E_0/\delta, d\delta, R_\perp\delta)$ exposes severe mismatches in the old hand-typed feedback factors (e.g., `(390, 820, 400)` yields $\Gamma_{\mathrm{MC}} = 22.45$ rather than `1.08`, collapsing duration from `1809.2 us` to `122.8 us` [`90.4 us` at v1 $\tau_r=3.80\,\mu\text{s}$] and increasing depletion from `0.31%` to `49.55%` [`52.8%` at v1 $\tau_r$]; `(1250, 96, 50)` yields $\Gamma_{\mathrm{MC}} = 15.52$ rather than `2.20`, increasing depletion from `30.82%` to `91.76%`; `(620, 210, 180)` yields subcritical $\Gamma_{\mathrm{MC}} = 0.898$ rather than `1.35`). Replacing it with a 100% MC-consistent parametric & seed-rate sensitivity study (Suite 7d-2) proves two structural properties:
  1. For genuinely marginal supercritical geometries ($\Gamma_{\mathrm{MC}} \approx 1.12\text{--}1.19$, e.g., `(390, 615, 400)` and `(500, 320, 250)`), self-quenching depletes only **$x_* \approx 1.0\text{--}1.1\%$** of $E_0$ with millisecond-scale pulse durations (`821–1144 us`), whereas strongly supercritical compact geometries ($\Gamma_{\mathrm{MC}} = 2.87$ at `(1250, 82, 50)`) deplete **$26.4\%$** in `27.4 us`.
  2. Varying the unmeasured seed rate $S_{\mathrm{seed}}$ across **6 orders of magnitude** ($10^6 \to 10^{12}\text{ s}^{-1}$) at fixed self-consistent geometry `(500, 320, 250)` ($\Gamma_{\mathrm{MC}} = 1.116$) leaves total fluence locked at the first-integral ceiling ($N_e^{\mathrm{tot}} = 6.38\text{--}6.40\times 10^{16}$, depletion `1.02%`) while shifting peak arrival time $t_{\mathrm{pk}}$ by **`914 us`** (`1490.1 -> 576.1 us`). Therefore, **qualitative seeding/feedback regimes** can be demarcated by $(\Delta U_{\mathrm{eff}}, \Gamma_{\mathrm{3D}}, R_{\perp,\min})$—thermal-runaway single-pass emission at low $\Delta U_{\mathrm{eff}}$ / $\Gamma_{\mathrm{3D}} \ll 1$ vs. supercritical feedback above the 3D threshold surface—but **observed brightness and leader-relative timing cannot be claimed as ab-initio predictions** without independent measurements of $(E_0, d, R_\perp, S_{\mathrm{seed}})$.

## Claim

partial result

## Which open part

This contribution addresses specific theoretical and quantitative disputes identified in Dwyer (2008, 2025), Skeltved et al. (2014), Stadnichuk & Svechnikova (2022), Pasko et al. (2023, 2025), Sedelnikov et al. (2025), Gourbin & Celestin (2024a), Wada et al. (2025), and Chilingarian et al. (2025):

1. **Resolves the $2.4\times$ field / $>10^3\times$ gain discrepancy** between Pasko et al. (2023, 2025) and Dwyer (2003) / Skeltved et al. (2014) GEANT4 by scattering-order ($n=0\dots 30$) and spatial-boundary ablation from QED/NIST + 2D Fokker–Planck photon transport (using no empirical feedback-efficiency fits, with published RREA $\lambda(E)$), benchmarked against all 11 plotted Fig. 6 GEANT4 LBE points of Skeltved et al. (2014).
2. **Establishes a coupled 3D finite-radius and nonplanar leader feedback threshold study** (cylinders $E_0/\delta(d\delta, R_\perp\delta)$, conical negative/positive streamer zones, Celestin et al. 2015 unscreened corona flashes, and an illustrative sensitivity analysis of Wada et al. 2025 colliding leaders)—explicitly noted as open by Pasko et al. (2025, Sec. 4.4) and Stadnichuk & Svechnikova (2022, Sec. 6).
3. **Audits published positron-feedback approximations** in Stadnichuk & Svechnikova (2022) (exposing the dual-$3\times$ length discrepancy and artificial $320\text{ kV/m}$ cutoff while transparently documenting the opposite electric-field trend against GEANT4 Table 1) and evaluates the two objections of Chilingarian et al. (2025, Secs. 6–7) using both Dwyer (2012)'s empirical $P_+$ and an independent 2D Fokker–Planck + Dirac annihilation PDE.
4. **Proves the exact First-Integral Feedback Self-Quenching Theorem** generalizing Gourbin & Celestin (2024a, Eq. 5) to arbitrary supercritical $\Gamma_0 > 1$, verified with 100% MC-consistent parameters, and quantifies why observed brightness and timing remain sensitive to unmeasured $(E_0, d, R_\perp, S_{\mathrm{seed}})$.

**What remains open (and why the claim is `partial result`):**
- Direct in-situ measurements of thundercloud electric-field profiles $(E_0, d, R_\perp)$, leader potentials, and seed electron injection rates $S_{\mathrm{seed}}$ during TGFs do not exist; consequently, observed TGF/FGF brightness and leader-relative timing are **not** predicted ab initio here.
- All positron-dependent results rely on **semi-empirical fits**—specifically Dwyer (2012)'s empirical Monte Carlo reversal probabilities $P_+(E/\delta), P_-(E/\delta)$ and Stadnichuk & Svechnikova (2022, Eq. 17)'s single-point GEANT4 fitted knock-on length $l_2(E/\delta) = 11400\text{ kV}/(E/\delta - 276\text{ kV/m})$—rather than a full microscopic positron Monte Carlo; as Suites 2 and 3 show, this 1D semi-empirical positron operator exhibits the opposite electric-field trend compared to GEANT4 `option4` Table 1 (ratios `0.684–1.156`) and contributes to a $+4.6\text{--}7.3\%$ (`Mod_CD`) / $+7.5\text{--}10.8\%$ (`Mod_LBE`) threshold overshoot in the $110\text{--}185\text{ m}$ ($600\text{--}800\text{ kV/m}$) transition zone of Skeltved et al. (2014, Fig. 6).
- Both photon and positron Green's functions adopt published steady-RREA macroscopic fits ($\mathcal{E}_0 = 7.3\text{ MeV}$, Coleman–Dwyer or LBE $\lambda(E)$) and omit (i) sub-$500\text{ keV}$ Møller spectrum softening in high fields, (ii) secondary bremsstrahlung and $511\text{ keV}$ annihilation photons emitted by returning positrons, and (iii) self-consistent 3D electromagnetic PIC simulations of branching leaders coupled to feedback and space charge.

## Derivation

### 1. Model Input Provenance Separation

To distinguish analytic QED / NIST XCOM transport components from adopted literature fits and semi-empirical positron parameterizations, Table 1 classifies every input in `verify.py`:

| Component | Mathematical Form / Data Source | Classification | Where Used |
| :--- | :--- | :--- | :--- |
| Bremsstrahlung emission | Screened Bethe–Heitler Koch & Motz (1959) 2BN/3BN + 3BS(a) TFM screening ($Z=7.2$, $\langle Z(Z+1)\rangle = 59.2$) | Analytic QED cross section (no feedback fits) | All Suites (1–7) |
| Photon cross sections | 80-row NIST XCOM dry-air table ($\sigma_{\mathrm{pe}}, \sigma_c, \sigma_{\mathrm{pp}}, \sigma_t$; Pasko 2023 `doi:10.26208/5SGE-R820`) + analytic Klein–Nishina & Sauter K-shell angles | Standard QED / NIST data (no feedback fits) | All Suites (1–7) |
| Electron runaway capture $P_{\mathrm{run}}(\varepsilon,\mu; E/\delta)$ | 2D relativistic Fokker–Planck backward Kolmogorov PDE with ICRU 37 Bethe–Bloch ($I=85.7\text{ eV}$) & Molière Mott–Rutherford $\lambda_{\mathrm{tr}}^{-1}$ | Continuum kinetic PDE (no fitted efficiency parameters) | Suites 1e, 2, 4, 5, 6, 7 |
| Positron annihilation $\sigma_{\mathrm{ann}}^{\mathrm{Dirac}}(\gamma)$ | Relativistic Dirac two-photon in-flight annihilation cross section | Analytic QED cross section | Suites 2, 3, 4, 5, 6, 7 |
| Macroscopic RREA parameters | $\mathcal{E}_0 = 7.3\text{ MeV}$, $\lambda_{\mathrm{CD}} = 7300\text{ kV}/(E-276\text{ kV/m})$, $v_r = 0.89c$ (Coleman & Dwyer 2006); LBE $7400/(E-298)$, $0.90c$ (Skeltved 2014) | **Published RREA MC fits** | Suites 1b, 2–7 |
| Positron reversal $P_+, P_-$ & knock-on length $l_2$ | Dwyer (2012) empirical MC fits $P_+(E/\delta), P_-(E/\delta)$ (Stadnichuk 2022 Eqs. 5–6); Stadnichuk (2022 Eq. 17) single-point GEANT4 fit $l_2 = 11400\text{ kV}/(E/\delta - 276\text{ kV/m})$; fixed $\varepsilon_+(0)=1.5\text{ MeV}$ & $0.89$ pitch factor | **Semi-empirical positron fits** | All positron-dependent outputs (Suites 2a/2d, 3, 4b–c, 5a, 6, 7b/7d) |
| Self-quenching transport constants | $\lambda_i\delta = 5.08\times 10^{-4}\text{ m}$, $\nu_{\mathrm{att}}/\delta = 7.87\times 10^6\text{ s}^{-1}$, $\mu_e\delta = 0.0279\text{ m}^2/(\text{V}\cdot\text{s})$ | Published fluid parameters (Gourbin & Celestin 2024a) | Suites 6c, 7b–7d |

### 2. QED Cross Sections, Angular Quadrature, and 2D Fokker–Planck Runaway Capture

Let dry air at sea level ($\delta = 1$) have molecular density $n_0 = 2.688\times 10^{25}\text{ m}^{-3}$ ($80\%\text{ N}_2, 20\%\text{ O}_2$, $Z_{\mathrm{mol}} = 14.4$, $\langle Z(Z+1)\rangle = 59.2$, $Z_{\mathrm{eff}} = \sqrt{59.2}$). Under binary-collision similarity scaling, reduced lengths $l\delta$, times $t\delta$, and fields $E/\delta$ are invariant (broken weakly at low altitudes by 3-body attachment).

1. **Screened Bethe–Heitler Differential Bremsstrahlung:** Because Koch & Motz (1959) Formula 2BN peaks within $1 - c \sim \gamma_e^{-2} \lesssim 10^{-4}$ at $10\text{--}60\text{ MeV}$, we integrate 2BN on a 90-point clustered angular grid reaching $1 - c = 10^{-6}$, verifying across $5\text{ keV}\text{--}60\text{ MeV}$ that
   $$\max_{\varepsilon > 1.2 k,\, k > 10\text{ keV}}\left|\frac{\int_{-1}^1 2\pi\,\frac{d^2\sigma_{\mathrm{2BN}}}{dk\,d\Omega}\,dc}{\frac{d\sigma_{\mathrm{3BN}}}{dk}} - 1\right| = 5.45\times 10^{-3},$$
   multiply by Koch & Motz (1959) Formula 3BS(a) Thomas–Fermi–Molière screening $S_{\mathrm{scr}}(\varepsilon, k; Z=7.2)$, and project onto lab-frame angle bins via an azimuthally integrated Fisher pitch-angle matrix (column-normalized to $1$ within $10^{-12}$). Integrated over $f_e(\varepsilon) = \mathcal{E}_0^{-1} e^{-\varepsilon/\mathcal{E}_0}$ ($\mathcal{E}_0 = 7.3\text{ MeV}$), the bremsstrahlung rate $\alpha(\varepsilon_{\mathrm{th}})$ matches Skeltved et al. (2014, Eq. 17) within $0.966\text{--}1.239$ across $0.1\text{--}10\text{ MeV}$.
2. **Photon Attenuation & Analytic Compton Backscatter Pair-Prohibition Bound:** NIST XCOM dry-air $(\sigma_t, \sigma_c, \sigma_{\mathrm{pe}}, \sigma_{\mathrm{pp}})$ are embedded verbatim; for $k \in [0.1, 10]\text{ MeV}$, $14.4\,\sigma_{\mathrm{KN}}$ matches NIST XCOM $\sigma_c$ to $8.84\times 10^{-3}$. For any scattering angle $\theta \ge \pi/2$ ($\cos\theta \le 0$),
   $$k'(\theta \ge \pi/2) = \frac{k}{1 + (k/m_e c^2)(1-\cos\theta)} \le \frac{k}{1 + k/m_e c^2} < m_e c^2 = 510.999\text{ keV} < 2 m_e c^2 = 1021.998\text{ keV},$$
   proving that Compton-backscattered photons cannot create $e^+e^-$ pairs.
3. **2D Fokker–Planck Backward Kolmogorov PDE for $P_{\mathrm{run}}$ (and Positron Turnaround with Dirac Annihilation):** A newborn electron (or positron, with $\mu$ measured along the accelerating electric force) enters runaway with probability satisfying
   $$\left(e E \mu - F_D(\varepsilon)\right)\frac{\partial P_{\mathrm{run}}}{\partial \varepsilon} + \frac{e E(1-\mu^2)}{p v}\frac{\partial P_{\mathrm{run}}}{\partial \mu} + \frac{1}{2\lambda_{\mathrm{tr}}(\varepsilon)}\frac{\partial}{\partial \mu}\!\left[(1-\mu^2)\frac{\partial P_{\mathrm{run}}}{\partial \mu}\right] - \kappa_{\mathrm{ann}}(\varepsilon)\,P_{\mathrm{run}} = 0,$$
   with ICRU 37 Bethe–Bloch drag $F_D(\varepsilon)$ ($I = 85.7\text{ eV}$) and Molière-screened Mott–Rutherford $\lambda_{\mathrm{tr}}^{-1}(\varepsilon)$. For electrons ($\kappa_{\mathrm{ann}} \equiv 0$), convolving $P_{\mathrm{run}}$ with Sauter K-shell photoelectric and Klein–Nishina recoil kinematics gives $P_{\mathrm{pe}}(k,\mu_\gamma; E/\delta)$ and $P_c(k,\mu_\gamma; E/\delta)$; at $E = 436, 3270\text{ kV/m}$, $\varepsilon_{50}(\mu=1) = 333.5, 15.4\text{ keV}$ and $\varepsilon_{50}(\mathrm{iso}) = 662.3, 28.1\text{ keV}$ bracket Lehtinen et al. (1999, Table 2) Monte Carlo values ($549, 24\text{ keV}$). For forward-born pair positrons ($\mu = -1$, moving against the electric force on $e^+$) with radiative drag $\varepsilon/X_0$ and relativistic Dirac two-photon annihilation killing rate $\kappa_{\mathrm{ann}}(\varepsilon) = n_e \sigma_{\mathrm{ann}}^{\mathrm{Dirac}}(\gamma)$, averaging $P_{\mathrm{run}}(\varepsilon_+, \mu=-1)$ over the RREA bremsstrahlung pair-production energy spectrum gives an independent continuum-scattering estimate $P_{+,\mathrm{FP+Dirac}}(E/\delta)$ ($0.135\text{--}0.581$ across $400\text{--}1500\text{ kV/m}$; $0.255$ at $500\text{ kV/m}$). Because Fokker–Planck pitch-angle diffusion omits single large-angle Mott scatterings, $P_{+,\mathrm{FP+Dirac}}$ lies roughly a factor of $1.5\text{--}2.5$ below Dwyer (2012)'s full Monte Carlo fit $P_+$ ($0.349\text{--}0.811$; $0.481$ at $500\text{ kV/m}$), while still exceeding Chilingarian et al. (2025, Sec. 6)'s backward-born estimate ($\sim 10^{-5}$) by more than four orders of magnitude.

### 3. 1D Multigroup $S_N$ Boltzmann–Fredholm Photon Operator and Semi-Empirical Dirac Positron Operator

Let the high-field region occupy $z \in [0, d]$ inside open air ($z \in [-200\text{ m}, d + 450\text{ m}]$ at $\delta = 1$). Electrons exiting $z = d$ decelerate in the field-free stopping zone ($z > d$) under $d\varepsilon/ds = -F_D(\varepsilon) - \varepsilon/X_0$ ($X_0 = 283.2\text{ m}$) while isotropizing via $\langle \mu_e\rangle(s) = \langle \mu_e\rangle_0 \exp(-\int ds'/\lambda_{\mathrm{tr}})$, producing external bremsstrahlung source $Q_{\mathrm{ext}}(z, k, \mu)$ that amplifies emitted photon fluence by $\mathcal{B}_{\mathrm{stop}} \sim 1 + (\text{stopping range})/\lambda(E) \approx 3.9\text{--}13.4\times$ ($E/\delta = 1000\text{--}4543\text{ kV/m}$). Partitioning photon flux into strictly forward unreversed flux $\Phi_{\mathrm{fwd\text{-}only}}$ and feedback flux $\Phi_{\mathrm{fb}}$ (emitted with $\mu < 0$ or scattered at least once into $\mu < 0$, avoiding double-counting primary RREA bremsstrahlung):
$$\mu\frac{\partial \Phi_{\mathrm{fb}}}{\partial z} + k_t(k)\Phi_{\mathrm{fb}} = Q_{\mathrm{brem}}^{(\mu<0)} + \mathcal{S}_C^{(\mu<0)}\Phi_{\mathrm{fwd\text{-}only}} + \mathcal{S}_C\Phi_{\mathrm{fb}},$$
coupling $\Phi_{\mathrm{fb}}$ inside $[0, d]$ to $G(z, z') = v_r^{-1} e^{(z-z')/\lambda}\mathbf{1}_{z>z'}$ yields the linear Perron–Frobenius eigenproblem $\Gamma_X n_r = G[\Sigma_{\mathrm{pe}} + \Sigma_c]\Phi_{\mathrm{fb}}[n_r]$. Expanding in scattering order $n = 0, 1, \dots, 30$ matches the infinite-order $S_N$ eigenvalue to $< 2\times 10^{-4}$.

For the **semi-empirical positron channel**, forward photons ($k > 1.022\text{ MeV}, \mu > 0$) inside $[0, d]$ create pairs at rate $n_0\sigma_{\mathrm{pp}}(k)/\mu$. A positron born at $z_p$ is assigned Dwyer (2012)'s empirical reversal probability $P_+(E/\delta)$, accelerates backward over $u = z_p - z$ from fixed $\varepsilon_+(0) = 1.5\text{ MeV}$ under $d\varepsilon_+/du = eE - F_D(\varepsilon_+) - \varepsilon_+/X_0$, survives two-photon annihilation with relativistic Dirac probability
$$S_+(u; E) = \exp\!\left(-\int_0^u \frac{n_e\,\sigma_{\mathrm{ann}}^{\mathrm{Dirac}}(\varepsilon_+(u'))}{0.89}\,du'\right), \quad \sigma_{\mathrm{ann}}^{\mathrm{Dirac}}(\gamma) = \frac{\pi r_e^2}{\gamma + 1}\!\left[\frac{\gamma^2 + 4\gamma + 1}{\gamma^2 - 1}\ln\!\left(\gamma + \sqrt{\gamma^2 - 1}\right) - \frac{\gamma + 3}{\sqrt{\gamma^2 - 1}}\right],$$
and generates secondary runaway electrons at rate $P_-(E/\delta)/l_2(E)$ using Dwyer (2012)'s empirical $P_-$ and Stadnichuk & Svechnikova (2022, Eq. 17)'s single-point GEANT4 fit $l_2(E/\delta) = 11400\text{ kV}/(E/\delta - 276\text{ kV/m})$. The resulting 1D Fredholm operator
$$(\mathcal{K}_+ f)(z) = \frac{P_+ P_-}{l_2}\int_0^d dz_0\, f(z_0) \int_{\max(z, z_0)}^d dz_p\, S_+(z_p - z; E)\, R_{\mathrm{pp}}(z_p - z_0),$$
with $R_{\mathrm{pp}}(\Delta) = \sum_{k>1.022\text{ MeV},\,\mu>0} \frac{q_{k,\mu}\sigma_{\mathrm{pp},k}/\mu}{\lambda^{-1} + k_{t,k}/\mu}\left(e^{\Delta/\lambda} - e^{-(k_{t,k}/\mu)\Delta}\right)$, yields $\Gamma_{\mathrm{Pos}}$.

**Root-Cause Diagnosis of Both the Fig. 6 Transition-Zone Overshoot (`110–185 m`) and the Opposite Field Trend on Stadnichuk & Svechnikova (2022) Table 1:**
- Across all 11 plotted GEANT4 LBE points of Skeltved et al. (2014, Fig. 6), our solver agrees tightly in the X-ray-dominated compact regime (`19.4–78 m`: `-0.02%` to `+1.77%` `Mod_CD`; `+2.14%` to `+3.46%` `Mod_LBE`) and in the long positron-dominated regime (`598–3300 m`: `-2.90%` to `-2.06%` `Mod_CD`; `+1.91%` to `+3.38%` `Mod_LBE`), while overshooting by `+4.64%` / `+7.51%` at `(110 m, 800 kV/m)` and `+7.27%` / `+10.75%` at `(185 m, 600 kV/m)`.
- Independently, Stadnichuk & Svechnikova (2022, Sec. 5) calibrated $\lambda_{\mathrm{RREA}}^{\mathrm{G4}} = 85\text{ m}$ at a single point ($200\text{ kV/m}, 10\text{ km}$, giving $U_{\mathrm{G4}} = 9081.1\text{ kV}$) and generated their Table 1 lengths $L(E)$ using a **constant** knock-on length $l_2\delta = 36\text{ m}$ ($106.6\text{ m}$ at $10\text{ km}$). When $l_2 = 11400/(E - 276)$ is used instead, $P_+ P_- / l_2$ rises faster with $E$ than GEANT4 `option4` predicts, producing the opposite field slope (`Dirac+EmpPos`: $0.806 \to 1.087$, slope $+0.0028/(\text{kV/m})$ vs. GEANT4 `option4`: $1.16\text{--}1.21 \to 0.89\text{--}0.94$, slope $-0.0026/(\text{kV/m})$; ratio $0.684 \to 1.156$). Holding $l_2\delta = 36\text{ m}$ constant in our same Dirac+NIST operator eliminates the rising trend (ratios flatten to $0.579\text{--}0.707$, mean $0.642 \pm 0.038$).
- Crucially, the low-field end of Table 1 ($E = 200\text{--}220\text{ kV/m}$ at $n = 0.33755$, i.e. $E/n = 593\text{--}652\text{ kV/m}$) is the **exact same reduced-field regime** as Skeltved's transition point `(185 m, 600 kV/m)`! Both the $\sim 20\text{--}30\%$ positron shortfall at $E/n \approx 600\text{ kV/m}$ in Suite 3 and the $+7.3\%/+10.8\%$ threshold overshoot at `(185 m, 600 kV/m)` in Suite 2 stem from the same three simplifications in the 1D semi-empirical positron operator: (i) omitted positron bremsstrahlung and $511\text{ keV}$ annihilation photons (which Skeltved et al. 2014, Sec. 1.3 explicitly note are included in GEANT4 and enhance feedback in intermediate-to-low fields), (ii) deviations of actual GEANT4 $\lambda_{\mathrm{RREA}}^{\mathrm{G4}}(E)$ and positron reversal/knock-on efficiencies from single-formula fits, and (iii) fixed $\varepsilon_+(0) = 1.5\text{ MeV}$ CSDA transport rather than full positron straggling/scattering.

### 4. 3D Track-Length Monte Carlo for Cylinders, Cones, Unscreened Coronas, and Colliding Leaders

Our independent 3D vectorized track-length Monte Carlo solver uses the same screened 2BN source, NIST XCOM cross sections, Kahn Klein–Nishina sampler, Fokker–Planck $P_{\mathrm{pe}}, P_c$, and semi-empirical Dirac positron return yield $Y_+(z_b) = \frac{P_+ P_-}{l_2}\int_0^{z_b} S_+(u; E) e^{-(z_b-u)/\lambda}\,du$:

1. **Closed-Form Segment Integration & 2-Stratum Sampling:** Sampling $20\%$ of initial photons from $\mu < 0$ and $80\%$ from $\mu \ge 0$ with unbiased stratum weights suppresses variance at large $d/\lambda$. For any ray intersecting cylinder $\{0 \le z \le d, \rho \le R_\perp\}$ along $[s_{\mathrm{lo}}, s_{\mathrm{hi}}]$ of length $L = s_{\mathrm{hi}} - s_{\mathrm{lo}}$, the avalanche-weighted X-ray track-length integral and first moment (for round-trip time $\tau_{\mathrm{fb}}$) are evaluated in closed form:
   $$I_0 = \int_{s_{\mathrm{lo}}}^{s_{\mathrm{hi}}} e^{-(z_0 + u_z s)/\lambda}\,ds = L\,e^{-z_{\mathrm{mid}}/\lambda}\frac{\sinh x}{x}, \qquad \bar{s} = s_{\mathrm{mid}} - \frac{L}{2}\!\left(\coth x - \frac{1}{x}\right), \qquad x = \frac{u_z L}{2\lambda}.$$
2. **Conical Streamer Zones:** For $\theta_c \le \pi/2$, the spherical-cap cone $\mathcal{C} = \{r \le L_s,\, z \ge r\cos\theta_c\}$ is convex, so every ray intersects $\mathcal{C}$ in at most one interval $[s_{\mathrm{lo}}, s_{\mathrm{hi}}]$. In a negative cone ($E_{\mathrm{cr}}^- = 1250\text{ kV/m}$), electrons accelerate outward ($r_0 \to L_s$) and pair positrons focus strictly inward along $-\hat{r}$ back to the apex, whereas neutral X-rays emitted near $r \approx L_s$ suffer $(\lambda/L_s)^2$ solid-angle demagnification returning to $r \lesssim \lambda$.
3. **Unscreened Negative Corona Flash (Celestin et al. 2015, Eq. 1):** With $E_z(r, z) = \min[\alpha U_l/(r^2+z^2)^{\beta/2} + E_0,\, 50\text{ kV/cm}]$ ($\alpha = 0.066, \beta = 1.1$, published ambient $E_0 = 10, 10, 60, 80, 100\text{ kV/m}$ for $U_l = 5, 10, 60, 160, 300\text{ MV}$), we precompute the 2D remaining e-folding map $N_{\mathrm{ef}}(r, z)$ across $r^2+z^2 \le z_t^2$, place the primary beam on axis (strict upper bound), and bound positrons conservatively by $0.84\cdot 0.80\cdot (\Delta U_{\mathrm{eff}}/11.4\text{ MV})\cdot M_{1\mathrm{p}}$ with $S_+ \equiv 1$.
4. **Colliding Leaders (Wada et al. 2025) 2D `(R_perp, dU_gap)` Scan:** At $h = 0.85\text{ km}$ ($\delta = 0.918$), gap separation closes as $\Delta h(t) = 84\text{ m} - 2.7\,(t + 31\,\mu\text{s})$. Evaluating `run_mc_cylinder` across the 20-point grid $\Delta U_{\mathrm{gap}} \in \{70, 75, 80, 85, 90\}\text{ MV} \times R_\perp \in \{20, 40, 60, 80\}\text{ m}$ determines the unity-crossing separation $\Delta h^*$ and time $t_{\mathrm{crit}} = -31 + (84 - \Delta h^*)/2.7$ directly from 3D MC without assuming any fixed $(R_\perp, \Delta U_{\mathrm{gap}})$.

### 5. Proof of the First-Integral Feedback Self-Quenching Theorem

Consider a supercritical feedback discharge ($\Gamma_0 > 1$) in cross-sectional area $S = \pi R_\perp^2$ with exit runaway flux $F(t)$ [$\text{e}^-/\text{s}$], low-energy free electron density $n_e(t)$, spatially averaged field $E(t)$, constant round-trip delay $\tau_{\mathrm{fb}}$, and negligible external seed current after initiation:
$$\frac{dF}{dt} = \frac{\Gamma(E) - 1}{\tau_{\mathrm{fb}}} F, \qquad \frac{dn_e}{dt} = \frac{F}{S \lambda_i} - \nu_{\mathrm{att}} n_e, \qquad \frac{d\ln E}{dt} = -\frac{q_e \mu_e}{\varepsilon_0} n_e,$$
using Gourbin & Celestin (2024a, Eqs. 1, 3, 5) parameters calibrated to $12\text{ km}$ ($\delta = 0.254$): $\lambda_i\delta = 5.08\times 10^{-4}\text{ m}$, $\nu_{\mathrm{att}}/\delta = 7.87\times 10^6\text{ s}^{-1}$, $\mu_e\delta = 0.0279\text{ m}^2/(\text{V}\cdot\text{s})$, giving $N_e^{\mathrm{GC}}(S) = \frac{\varepsilon_0 \lambda_i \nu_{\mathrm{att}}}{q_e \mu_e} S = 2.011\times 10^{12}(\delta/0.254)\,S\text{ [m}^{-2}\text{]}$.

1. **Exact Global Conservation Identity:** Integrating the attachment equation over a complete pulse ($n_e(\pm\infty) = 0$) gives $\int_{-\infty}^\infty n_e\,dt = N_e^{\mathrm{tot}}/(S\lambda_i\nu_{\mathrm{att}})$, and integrating Maxwell relaxation yields identically
   $$\ln\!\left(\frac{E_0}{E_{\mathrm{final}}}\right) \equiv \frac{N_e^{\mathrm{tot}}}{N_e^{\mathrm{GC}}(S)}.$$
2. **Exact First Integral in the Quasi-Steady Attachment Limit ($\eta_{\mathrm{att}} \equiv \frac{\Gamma_0 - 1}{\nu_{\mathrm{att}}\tau_{\mathrm{fb}}} \ll 1$):** Substituting $n_e = F/(S\lambda_i\nu_{\mathrm{att}})$ gives $d\ln E/dt = -F/N_e^{\mathrm{GC}}$. Dividing the feedback ODE by the field ODE eliminates $t$ and $F$:
   $$\frac{dF}{d\ln E} = -\frac{N_e^{\mathrm{GC}}}{\tau_{\mathrm{fb}}}\bigl(\Gamma(E) - 1\bigr).$$
   Integrating between initial and final quenched states ($F \to 0^+$) gives the exact implicit equation for $x_* = N_e^{\mathrm{tot}}/N_e^{\mathrm{GC}} = \ln(E_0/E_{\mathrm{final}})$:
   $$\int_0^{x_*} \Gamma\!\left(E_0 e^{-y}\right) dy = x_*$$
   (which for field-dependent $\tau_{\mathrm{fb}}(E)$ generalizes directly to $\int_0^{x_*} \frac{\Gamma(E_0 e^{-y}) - 1}{\tau_{\mathrm{fb}}(E_0 e^{-y})}\,dy = 0$). For $\Gamma(E) = \Gamma_0 \exp\!\bigl(-a(1 - E/E_0)\bigr)$ with $a = d\delta\,(E_0/\delta)/U_0$, marginal supercriticality ($\Gamma_0 - 1 \ll 1$) yields $x_* \simeq \frac{2\ln\Gamma_0}{a} \ll 1$, whereas finite attachment lag $\eta_{\mathrm{att}} > 0$ introduces a controlled positive overshoot bounded by $\lesssim 0.65\,\eta_{\mathrm{att}}$. Crucially, in Suite 7b and Suite 7d-2 every $(\Gamma_0, \tau_{\mathrm{fb}})$ fed into the ODE is computed directly by `run_mc_cylinder` at the stated 3D geometry $(E_0/\delta, d\delta, R_\perp\delta)$, enforcing 100% self-consistency between 3D transport and nonlinear relaxation.

## Verification

The complete, self-contained verification script `verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, zero external file dependencies, with the 80-row NIST XCOM dry-air table and Pasko 2023 `gapsize`/`E0x` reference data embedded verbatim) was executed under `python3 -W error` and passed all 7 verification suites cleanly (exit code `0`, zero warnings) in **162.12 s**.

Summary of verified assertions:
- **Suite 1:** 2BN-vs-3BN angular integral max error `5.4488e-3` (`< 1e-2`); screened Bethe–Heitler RREA $\alpha(\varepsilon_{\mathrm{th}})$ vs. Skeltved (2014) Eq. (17) within `0.966–1.239`; Klein–Nishina $\times 14.4$ vs. NIST XCOM max error `8.8394e-3` (`< 1.5e-2`); Compton backscatter kinematic bound `510.9987 keV < 510.9990 keV < 1021.9979 keV`; Fokker–Planck $P_{\mathrm{run}}$ vs. Lehtinen (1999) Table 2.
- **Suite 2:** 1D `Mod_CD` and `Mod_LBE` threshold curves evaluated against **ALL 11 plotted GEANT4 LBE points** of Skeltved et al. (2014, Fig. 6, `19.4–3300 m`, `310–2500 kV/m`): full error range **`-2.90%` to `+7.27%`** (`Mod_CD`, ratios `0.971–1.073`) and **`+1.91%` to `+10.75%`** (`Mod_LBE`, ratios `1.019–1.108`), with compact + transition (`19.4–290 m`) spanning **`-0.02%` to `+7.27%`** (`Mod_CD`) and **`+2.14%` to `+10.75%`** (`Mod_LBE`), transition peaks **`+4.64% / +7.51%`** at `(110 m, 800 kV/m)` and **`+7.27% / +10.75%`** at `(185 m, 600 kV/m)`, and compact X-ray-dominated subset (`19.4–78 m`, `f_X = 96–100%`) spanning **`-0.02%` to `+1.77%`** (`Mod_CD`) and **`+2.14%` to `+3.46%`** (`Mod_LBE`); separate check against the non-plotted Skeltved Sec. 4.3 / Fig. 11 text estimate `(770 m, 390 kV/m)` gives `366.5 kV/m (-6.03%)` (`Mod_CD`) and `383.7 kV/m (-1.62%)` (`Mod_LBE`); Pasko (2023) `E0x` Row 3 reproduced within `-1.98%` to `-0.05%`; Neumann scattering-order sum ($n=0\dots 30$) matches infinite-order $S_N$ to `< 2e-4`; `Full / Trunc_n0PE = 1270.2x` (`19.4 m`) and `2630.9x` (`39.0 m`); 1D crossover `198.6 m, 620.4 kV/m, 123.2 MV`; 2-level grid refinement (`(42,6,28)` vs. `(56,8,44)`) agrees within `-3.21%` to `-1.24%` ($\Gamma_X$) and `-1.33%` to `-0.62%` ($\Gamma_{\mathrm{Pos}}$).
- **Suite 3:** All 11 GEANT4 `option4` Table 1 points of Stadnichuk & Svechnikova (2022) audited point-by-point: `Dirac+EmpPos` ratios span **`0.684–1.156`** (mean `0.937 +/- 0.168`) with the **opposite electric-field trend** (`G4` slope `-0.0026/(kV/m)` vs. model slope `+0.0028/(kV/m)`, ratio slope `+0.0051/(kV/m)`); constant-$l_2$ diagnostic (`l_2*n = 36 m`) removes the rising trend (`ratio 0.579–0.707`, mean `0.642 +/- 0.038`); dual-$3\times$ length audit (`l_+ = 5347.8 m` vs. `1687.8 m`, `0.89*l_ann = 166.6 -> 476.8 -> 1010.3 m` vs. `168.8 m`, artificial cutoff `319.25 kV/m`); low-field semi-empirical test at $310\text{ kV/m}, 2500\text{ m}$ (`Gamma_+ = 1.321` vs. Stadnichuk `0.000`); Chilingarian (2025, Sec. 6) audit showing both Dwyer (2012) empirical $P_+(500) = 0.481$ and independent 2D Fokker–Planck + Dirac annihilation PDE turnaround $P_{+,\mathrm{FP+Dirac}}(500) = 0.255$ (`0.135–0.581` across `400–1500 kV/m`).
- **Suite 4:** Independent 1D $S_N$ vs. 3D Track-Length MC cross-check at $R_\perp = \infty$ matches within `0.965–1.100` on $\Gamma_X$ and `1.024–1.183` on $\Gamma_{\mathrm{Pos}}$ across $19.4\text{--}300\text{ m}$; finite-radius channel inversion (`f_Pos: 0.042 -> 0.462 -> 0.751 -> 0.921` at $d\delta = 75\text{ m}$); 25-point 3D threshold surface $E_0/\delta(d\delta, R_\perp\delta)$.
- **Suite 5:** 3D conical negative and positive leader thresholds with 3-seed error bars (all verified within `0.965–1.011` of $\Gamma_{\mathrm{tot}} = 1.00$), finite-apex sensitivity ($r_0\delta = 0, 5, 10\text{ m}$), and pure QED/FP X-ray-only comparison (`128.8 MV` vs. semi-empirical-positron `104.9 MV`); Celestin et al. (2015) unscreened corona flash reproduces $\Delta U_{\mathrm{eff}}$ and confirms strict subcriticality ($\Gamma_X \le 0.0033$, $\Gamma_{\mathrm{tot,ub}} \le 0.241$ up to $300\text{ MV}$).
- **Suite 6:** Wada et al. (2025) colliding-leader illustrative baseline (`80 MV, 40 m`) + full 20-point 2D `(R_perp, dU_gap)` sensitivity table confirming $t(\Gamma_{\mathrm{3D}}=1)$ shifts from **`-12.8 us` to `-23.1 us`** for $R_\perp \in [20, 80]\text{ m}$ (at `80 MV`) and from **`-11.0 us` to `-25.5 us`** for $\Delta U_{\mathrm{gap}} \in [70, 90]\text{ MV}$ (at `40 m`), plus seed-rate sensitivity and robust $\lambda(E) = 2.7\text{--}12.6\text{ m} \ll 70\text{ m}$ (`6.7–11.3` e-foldings) refutation of Chilingarian (2025, Sec. 7).
- **Suite 7:** Screened Bethe–Heitler spectra & $>10.55\text{ MeV}$ photonuclear threshold; First-Integral Feedback Self-Quenching Theorem verified against coupled ODE to `0.00–0.17%` using **100% MC-computed** $(\Gamma_{\mathrm{MC}}, \tau_{\mathrm{fb,MC}})$; Gourbin & Celestin (2024a) minimum-radius bound; explicit audit of all 6 withdrawn v1 Suite 7d rows (`22.45` vs. `1.08` for FGF; `15.52` vs. `2.20` for compact; `0.898` subcritical vs. `1.35` for `+IC-a`); and self-consistent parametric & 6-decade seed-rate sensitivity study (`t_pk: 1490.1 -> 576.1 us`, `N_e = 6.38-6.40e16`).

Verbatim output of `verify.py`:

```text
Initializing HybridTransportEngine (QED/FP X-ray + semi-empirical Dirac positron; Nk=42, Nmu_half=6)...
Engine initialized in 2.75 s.

====================================================================================================
SUITE 1: QED CROSS-SECTION IDENTITIES, KINEMATIC BOUND & 2D FOKKER-PLANCK P_RUN
====================================================================================================
  [1a] Max |int(2BN dOmega)/3BN - 1| across 5 keV - 60 MeV: 5.4488e-03
  [1b] Screened Bethe-Heitler RREA rate alpha(eps_th) vs Skeltved (2014) Eq. (17) [us^-1]:
       eps_th= 0.1 MeV: alpha_QED= 3.661 us^-1, Skeltved Eq.(17)= 3.791 us^-1 (ratio=0.966)
       eps_th= 0.5 MeV: alpha_QED= 1.769 us^-1, Skeltved Eq.(17)= 1.592 us^-1 (ratio=1.112)
       eps_th= 1.0 MeV: alpha_QED= 1.236 us^-1, Skeltved Eq.(17)= 1.071 us^-1 (ratio=1.154)
       eps_th= 5.0 MeV: alpha_QED= 0.434 us^-1, Skeltved Eq.(17)= 0.375 us^-1 (ratio=1.157)
       eps_th=10.0 MeV: alpha_QED= 0.261 us^-1, Skeltved Eq.(17)= 0.210 us^-1 (ratio=1.239)
  [1c] Max |14.4*sigma_KN / sigma_c_XCOM - 1| for k in [0.1, 10] MeV: 8.8394e-03
  [1d] Exact Compton backscattering bound sup_{k, theta>=pi/2} k' = 510.9987 keV < m_e c^2 = 510.9990 keV < 2 m_e c^2 = 1021.9979 keV
  [1e] Fokker-Planck P_run at E= 436 kV/m: eps_50(mu=1)=333.5 keV, eps_50(iso)=662.3 keV (Lehtinen 1999 Table 2: 549 keV)
  [1e] Fokker-Planck P_run at E=3270 kV/m: eps_50(mu=1)= 15.4 keV, eps_50(iso)= 28.1 keV (Lehtinen 1999 Table 2: 24 keV)
  SUITE 1 PASSED.

====================================================================================================
SUITE 2: 1D QED/FP X-RAY + SEMI-EMPIRICAL POSITRON BENCHMARKS (SKELTVED 2014 & PASKO 2023), ABLATION & CONVERGENCE
====================================================================================================
  [2a-1] Comparison vs ALL 11 plotted GEANT4 LBE points of Skeltved et al. (2014, Fig. 6):
   d*del | Sk_LBE |  Mod_CD  CD_err dU(MV)   f_X  f_PE f_Pos | Mod_LBE LBE_err |   Trunc | Pasko23
  -----------------------------------------------------------------------------------------------------------
    19.4 |   2500 |  2544.3  +1.77%   49.4  1.00  0.39  0.00 |  2586.4  +3.46% |  4654.9 |  6153.3
    26.0 |   2000 |  2022.6  +1.13%   52.6  1.00  0.42  0.00 |  2057.2  +2.86% |  3434.4 |  4663.6
    39.0 |   1500 |  1518.3  +1.22%   59.2  0.99  0.42  0.01 |  1546.5  +3.10% |  2305.6 |  3243.4
    57.0 |   1200 |  1199.8  -0.02%   68.4  0.98  0.37  0.02 |  1225.7  +2.14% |  1632.4 |  2364.5
    78.0 |   1000 |  1004.5  +0.45%   78.3  0.96  0.30  0.04 |  1028.6  +2.86% |  1255.9 |  1827.5
   110.0 |    800 |   837.1  +4.64%   92.1  0.88  0.20  0.12 |   860.0  +7.51% |   963.1 |  1415.7
   185.0 |    600 |   643.6  +7.27%  119.1  0.55  0.05  0.45 |   664.5 +10.75% |   672.0 |   999.3
   290.0 |    500 |   515.6  +3.13%  149.5  0.23  0.01  0.77 |   535.7  +7.14% |   520.8 |   789.0
   598.0 |    400 |   391.8  -2.06%  234.3  0.04  0.00  0.96 |   409.4  +2.35% |   392.0 |   584.7
  1120.0 |    350 |   339.9  -2.90%  380.6  0.01  0.00  0.99 |   356.7  +1.91% |   339.9 |   459.9
  3300.0 |    310 |   303.4  -2.12% 1001.3  0.00  0.00  1.00 |   320.5  +3.38% |   303.4 |   367.5
  -> All 11 plotted Fig. 6 LBE points (19.4-3300 m, 310-2500 kV/m):
     Mod_CD : -2.90% to +7.27% (ratio 0.971-1.073)
     Mod_LBE: +1.91% to +10.75% (ratio 1.019-1.108)
  -> Compact + transition subset (19.4-290 m, 8 plotted points, 500-2500 kV/m):
     Mod_CD : -0.02% to +7.27% | Mod_LBE: +2.14% to +10.75%
     Transition peaks: (110 m, 800 kV/m) CD +4.64% / LBE +7.51%; (185 m, 600 kV/m) CD +7.27% / LBE +10.75%
  -> Compact X-ray-dominated subset (19.4-78 m, 5 plotted points, f_X=96-100%):
     Mod_CD : -0.02% to +1.77% | Mod_LBE: +2.14% to +3.46%

  [2a-2] Separate Non-Plotted Reference Points (NOT plotted in Skeltved Fig. 6):
       d*del= 10.0 m (Pasko 2023 min gap (not in Skeltved Fig. 6)): Mod_CD=4543.3, Mod_LBE=4610.3, dU=45.4 MV, f_X=1.00, f_PE=0.30, Trunc=9466.4, Pasko23=11820.5
       d*del=770.0 m (Skeltved Sec. 4.3 / Fig. 11 text est. (~300 MV)): ref=390 kV/m | Mod_CD= 366.5 (-6.03%), Mod_LBE= 383.7 (-1.62%), f_X=0.02, f_Pos=0.98, Pasko23=525.4

  [2b] Reproduction of Pasko (2023) E0x Row 3 (xi_pe=5e-3):
       d*del= 10.0 m: Pasko=11820.5 kV/m, Repro_1D=11796.9 kV/m (err=-0.20%)
       d*del= 20.0 m: Pasko= 5941.8 kV/m, Repro_1D= 5938.8 kV/m (err=-0.05%)
       d*del= 40.0 m: Pasko= 3163.4 kV/m, Repro_1D= 3112.1 kV/m (err=-1.62%)
       d*del=100.0 m: Pasko= 1504.8 kV/m, Repro_1D= 1475.0 kV/m (err=-1.98%)
       d*del=300.0 m: Pasko=  776.0 kV/m, Repro_1D=  772.6 kV/m (err=-0.44%)

  [2c] Scattering-Order (n=0..30) & Spatial-Component Ablation:
      d      E |    Full   n=0PE    n=0C     n=1    n>=2 |   NoLow   NoStp   Trunc |  f_PE f_n>=2  StpX  AirX
   10.0 4543.3 |  0.9996  0.0135  0.0372  0.1508  0.7983 |  0.6185  0.0746  0.0056 | 0.297  0.799 13.41 13.40
   19.4 2500.0 |  0.8844  0.0066  0.0375  0.1321  0.7083 |  0.5740  0.1144  0.0097 | 0.395  0.801  7.73 11.74
       -> d=19.4m: Trunc n=0 PE=0.00070 (Full/Trunc_n0PE = 1270.2x!), <n>_all=4.53, <n>_PE=6.95, <n>_C=2.94
   26.0 2000.0 |  0.9144  0.0047  0.0426  0.1348  0.7323 |  0.6086  0.1441  0.0137 | 0.422  0.801  6.34 10.52
   39.0 1500.0 |  0.8887  0.0025  0.0510  0.1343  0.7010 |  0.6263  0.1787  0.0218 | 0.418  0.789  4.97  8.22
       -> d=39.0m: Trunc n=0 PE=0.00034 (Full/Trunc_n0PE = 2630.9x!), <n>_all=4.44, <n>_PE=7.13, <n>_C=2.50
   78.0 1000.0 |  0.9089  0.0009  0.0882  0.1635  0.6564 |  0.7368  0.2357  0.0518 | 0.311  0.722  3.86  4.55
  290.0  500.0 |  0.1289  0.0000  0.0347  0.0387  0.0555 |  0.1258  0.0422  0.0358 | 0.023  0.430  3.06  1.18

  [2d] 1D X-ray <-> Positron crossover (semi-empirical positron): d*del=198.6 m, E0/del=620.4 kV/m, dU=123.2 MV (Gam_X=0.5000, Gam_Pos=0.5000)

  [2e] Grid Refinement Convergence (Nk=42,Nmu_h=6,N_in=28) vs (Nk=56,Nmu_h=8,N_in=44):
       d= 19.4m E=2500.0: Gam_X diff=-1.24%, Gam_Pos diff=-1.33%
       d= 39.0m E=1500.0: Gam_X diff=-1.58%, Gam_Pos diff=-1.17%
       d=290.0m E= 500.0: Gam_X diff=-3.21%, Gam_Pos diff=-0.62%
  SUITE 2 PASSED.

====================================================================================================
SUITE 3: SEMI-EMPIRICAL POSITRON BENCHMARK (STADNICHUK 2022 TABLE 1 & FIELD TREND), LENGTH AUDIT & CHILINGARIAN SEC. 6
====================================================================================================
  Note: Positron model combines NIST XCOM sigma_pp and relativistic Dirac annihilation S_+ with
        Dwyer (2012) empirical P_+, P_- fits and Stadnichuk (2022, Eq. 17) fitted l_2 = 11400/(E-276) kV.
  10 km n = 0.33755 | GEANT4 option4 U_RREA (Sec. 5) = 9081.1 kV (1.244 x CD 7300 kV)
    E=200 kV/m, L=778.00 m: G4=1.16, Dirac+EmpPos=0.806 (ratio=0.694) | const l2*n=36m: 0.806 (ratio=0.695)
    E=210 kV/m, L=719.50 m: G4=1.21, Dirac+EmpPos=0.827 (ratio=0.684) | const l2*n=36m: 0.757 (ratio=0.626)
    E=220 kV/m, L=670.25 m: G4=1.06, Dirac+EmpPos=0.852 (ratio=0.803) | const l2*n=36m: 0.718 (ratio=0.677)
    E=230 kV/m, L=628.20 m: G4=0.97, Dirac+EmpPos=0.878 (ratio=0.905) | const l2*n=36m: 0.686 (ratio=0.707)
    E=240 kV/m, L=591.80 m: G4=1.05, Dirac+EmpPos=0.905 (ratio=0.862) | const l2*n=36m: 0.659 (ratio=0.628)
    E=250 kV/m, L=560.00 m: G4=1.10, Dirac+EmpPos=0.935 (ratio=0.850) | const l2*n=36m: 0.637 (ratio=0.579)
    E=260 kV/m, L=531.85 m: G4=0.98, Dirac+EmpPos=0.963 (ratio=0.983) | const l2*n=36m: 0.617 (ratio=0.630)
    E=270 kV/m, L=506.85 m: G4=0.92, Dirac+EmpPos=0.994 (ratio=1.081) | const l2*n=36m: 0.601 (ratio=0.653)
    E=280 kV/m, L=484.40 m: G4=0.89, Dirac+EmpPos=1.025 (ratio=1.151) | const l2*n=36m: 0.586 (ratio=0.659)
    E=290 kV/m, L=464.15 m: G4=0.93, Dirac+EmpPos=1.056 (ratio=1.135) | const l2*n=36m: 0.573 (ratio=0.616)
    E=300 kV/m, L=445.75 m: G4=0.94, Dirac+EmpPos=1.087 (ratio=1.156) | const l2*n=36m: 0.562 (ratio=0.597)
  Summary (fitted l_2=11400/(E-276)): ratio range [0.684, 1.156], mean=0.937 +/- 0.168
  OPPOSITE FIELD-TREND AUDIT: G4 slope=-0.0026/(kV/m) (decreasing), Dirac+EmpPos slope=+0.0028/(kV/m) (increasing), ratio slope=+0.0051/(kV/m)
  Constant-l2 diagnostic (l_2*n=36 m, Stadnichuk Table 1 generation): ratio range [0.579, 0.707], mean=0.642 +/- 0.038 (removes rising trend)

  Dual-3x Length Error Audit (NIST XCOM + Dirac survival vs Stadnichuk 2022 fixed lengths):
    NIST/BH >1.022 MeV brem MFP l_gam = 247.6 m (Stadnichuk: 202.5 m)
    NIST XCOM RREA spectrum-avg pair MFP l_+ = 5347.8 m vs Stadnichuk 1687.8 m (3.17x too short)
    Dirac 0.89*l_ann: 1.5 MeV=166.6 m, 7.3 MeV=476.8 m (2.82x), 20 MeV=1010.3 m (5.99x) vs fixed l_x=168.8 m
    Artificial cutoff shift in Stadnichuk Eq.(18): 276 + 7300/168.8 = 319.25 ~ 320 kV/m
    Low-field test E/n=310 kV/m: Stadnichuk Eq.(18) = 0.000; Dirac+EmpPos: Gamma_+(1500m)=0.0449, Gamma_+(2500m)=1.321

  Chilingarian et al. (2025, Sec. 6) Positron Turnaround Audit (forward-born mu=-1 -> backward runaway):
    E/n= 400.0 kV/m: Dwyer(2012) empirical P_+=0.349 | 2D FP+Dirac PDE (pair-avg)=0.135 (at 1.5 MeV: 0.084) >> Chilingarian ~1e-5
    E/n= 500.0 kV/m: Dwyer(2012) empirical P_+=0.481 | 2D FP+Dirac PDE (pair-avg)=0.255 (at 1.5 MeV: 0.210) >> Chilingarian ~1e-5
    E/n= 700.0 kV/m: Dwyer(2012) empirical P_+=0.627 | 2D FP+Dirac PDE (pair-avg)=0.399 (at 1.5 MeV: 0.382) >> Chilingarian ~1e-5
    E/n=1000.0 kV/m: Dwyer(2012) empirical P_+=0.740 | 2D FP+Dirac PDE (pair-avg)=0.504 (at 1.5 MeV: 0.510) >> Chilingarian ~1e-5
    E/n=1500.0 kV/m: Dwyer(2012) empirical P_+=0.811 | 2D FP+Dirac PDE (pair-avg)=0.581 (at 1.5 MeV: 0.601) >> Chilingarian ~1e-5
  SUITE 3 PASSED.

====================================================================================================
SUITE 4: DOUBLE-INDEPENDENT 1D vs 3D MC CROSS-CHECK & 3D FINITE-RADIUS CHANNEL INVERSION
====================================================================================================
      d      E |    1D_X  MC_X (3-seed)  X_rat |  1D_Pos  MC_Pos (3-sd)  P_rat |  tauX  rRMS  <n>
  ------------------------------------------------------------------------------------------------------
   19.4 2500.0 |  0.8844 0.8914+/-0.0102  1.008 |  0.0012 0.0014+/-0.0000  1.183 |  1.11 188.3 4.53
   40.0 1500.0 |  1.0336 1.0487+/-0.0157  1.015 |  0.0069 0.0075+/-0.0001  1.086 |  1.29 218.3 4.58
   75.0 1000.0 |  0.7089 0.7615+/-0.0266  1.074 |  0.0303 0.0320+/-0.0005  1.057 |  1.39 254.8 3.34
  150.0  717.1 |  0.7603 0.8367+/-0.0915  1.100 |  0.2886 0.2955+/-0.0052  1.024 |  1.84 326.7 2.47
  300.0  500.0 |  0.1570 0.1515+/-0.0498  0.965 |  0.5934 0.6539+/-0.0134  1.102 |  2.62 498.6 1.62

  [4b] Finite-Radius Channel Inversion at d*del=75 m, E/del=1000 kV/m:
       R*del= 10m: Gam_X=0.0021 (0.0028x), f_PE(X)=0.734, Gam_Pos=0.0243 (0.738x) -> f_Pos=0.921
       R*del= 20m: Gam_X=0.0085 (0.0114x), f_PE(X)=0.616, Gam_Pos=0.0256 (0.779x) -> f_Pos=0.751
       R*del= 40m: Gam_X=0.0326 (0.0437x), f_PE(X)=0.616, Gam_Pos=0.0280 (0.852x) -> f_Pos=0.462
       R*del= 80m: Gam_X=0.0996 (0.1333x), f_PE(X)=0.504, Gam_Pos=0.0321 (0.975x) -> f_Pos=0.243
       R*del=150m: Gam_X=0.2273 (0.3042x), f_PE(X)=0.447, Gam_Pos=0.0312 (0.947x) -> f_Pos=0.121
       R*del=infm: Gam_X=0.7470 (1.0000x), f_PE(X)=0.312, Gam_Pos=0.0329 (1.000x) -> f_Pos=0.042

  [4c] 3D Cylinder Threshold Surface E0/del(d*del, R_perp*del) [kV/m] and Positron Fraction (f_Pos):
  d*del | R= 20 E0(fP) | R= 40 E0(fP) | R= 80 E0(fP) | R=150 E0(fP) | R=inf E0(fP)
   19.4 |  3712(0.01) |  3320(0.01) |  2988(0.00) |  2787(0.00) |  2544(0.00)
   40.0 |  2105(0.08) |  1914(0.04) |  1728(0.02) |  1634(0.01) |  1494(0.01)
   75.0 |  1338(0.50) |  1257(0.31) |  1186(0.15) |  1116(0.09) |  1027(0.04)
  150.0 |   795(0.99) |   787(0.90) |   778(0.84) |   756(0.67) |   715(0.28)
  300.0 |   520(1.00) |   517(1.00) |   514(0.99) |   511(0.99) |   508(0.79)
  SUITE 4 PASSED.

====================================================================================================
SUITE 5: 3D CONICAL LEADER STREAMER ZONES & CELESTIN (2015) UNSCREENED CORONA FLASH
====================================================================================================
  [5a] 3D Conical Streamer Zone Critical Potentials (dU_st = E_cr*L_s; U_l = 2*dU_st; semi-empirical positron):
       Pol  th  r0 |  dU_st_cr   U_l_cr  L_s(m) |   Gam_X (3-sd) Gam_Pos (3-sd)  f_Pos
  negative  30   0 |   105.8MV  211.6MV    84.6 | 0.0559+/-0.0007 0.9273+/-0.0256  0.943
  negative  45   0 |   104.9MV  209.8MV    83.9 | 0.1136+/-0.0039 0.8529+/-0.0251  0.882
  negative  45   5 |   110.2MV  220.4MV    88.1 | 0.1889+/-0.0085 0.7855+/-0.0145  0.806
  negative  45  10 |   115.6MV  231.2MV    92.5 | 0.2595+/-0.0094 0.7059+/-0.0210  0.731
  positive  30   0 |   198.1MV  396.2MV   450.2 | 0.0288+/-0.0068 0.9817+/-0.0228  0.972
  positive  45   0 |   193.0MV  386.0MV   438.6 | 0.0696+/-0.0184 0.9016+/-0.0234  0.928
  -> Negative cone (45 deg) X-ray-ONLY threshold: dU_st = 128.8 MV (U_l = 257.7 MV; 3-seed Gam_X = 0.9190+/-0.1255; vs Pasko 2023 1D PE 160 / 320 MV)

  [5b] Celestin, Xu, & Pasko (2015) Eq. (1) Unscreened Negative Corona Flash (strict on-axis upper bound):
    U_l   E0  z_in    z_t  dU_eff Cel15    M_1p |    Gam_X Gam_P_ub  Gam_Tot
      5   10  0.08    1.2    1.00   1.1    1.10 |  0.00000  0.00000  0.00000
     10   10  0.16    2.3    1.87   2.0    1.19 |  0.00000  0.00000  0.00000
     60   60  0.82   14.1   10.74  11.0    2.66 |  0.00001  0.00009  0.00010
    160   80  2.00   37.5   27.67  28.0   11.87 |  0.00023  0.00567  0.00591
    300  100  3.56   73.2   52.07  53.0   95.03 |  0.00327  0.23817  0.24144
  SUITE 5 PASSED.

====================================================================================================
SUITE 6: WADA ET AL. (2025) COLLIDING LEADERS — ILLUSTRATIVE CHECK & 2D (R_perp, dU_gap) SENSITIVITY
====================================================================================================
  Note: Wada et al. (2025) do NOT independently measure dU_gap, R_perp, instantaneous v_cl, or S_seed
        (and note an uncorrected ~3 us photon propagation delay). Below is an illustrative consistency
        check plus the full 2D (R_perp, dU_gap) threshold sensitivity and seed-rate ODE sensitivity.

  [6a] Illustrative baseline (h=0.85 km, delta=0.918, dU_gap=80 MV, R_perp=40 m, v_cl=2.7 m/us):
  dh(m)   E/del lr(m) dh/lr |  1D_Tot  R=40_X  R=40_P  R=40_T tau40(us)
   84.0  1037.5 10.44  8.04 |  1.3472  0.0478  0.0527  0.1004     0.729
   65.0  1340.7  7.47  8.70 |  4.9582  0.2629  0.0656  0.3285     0.845
   55.0  1584.5  6.08  9.05 |  9.6443  0.5430  0.0754  0.6183     0.836
   45.0  1936.6  4.79  9.40 | 18.1334  1.1930  0.0753  1.2683     0.812
   35.0  2489.9  3.59  9.74 | 32.7026  3.0279  0.0632  3.0910     0.761
   30.0  2904.9  3.02  9.92 | 43.0135  4.1939  0.0525  4.2464     0.698

  [6b] Full 2D (R_perp, dU_gap) Sensitivity of Unity-Feedback Crossing Time t_crit [us] (dh* [m]):
  dU(MV)   lr(84->30m) | R=20m t(dh*) | R=40m t(dh*) | R=60m t(dh*) | R=80m t(dh*)
  --------------------------------------------------------------------------------------
      70  12.6-> 3.5 m |   > -8.8(<24) | -11.0(30.1m) | -13.9(37.7m) | -15.9(43.4m)
      75  11.4-> 3.2 m |  -9.0(24.6m) | -14.9(40.4m) | -17.3(47.0m) | -19.5(53.0m)
      80  10.4-> 3.0 m | -12.8(34.9m) | -18.1(49.1m) | -21.3(57.9m) | -23.1(62.7m)
      85   9.6-> 2.8 m | -16.1(43.9m) | -21.3(57.7m) | -25.2(68.2m) | -27.2(73.6m)
      90   8.9-> 2.7 m | -20.5(55.7m) | -25.5(69.1m) | -29.0(78.6m) |  <-31.0(>84)
  -> Radius sensitivity at 80 MV (R=20 -> 80 m): t_crit shifts from -12.8 us to -23.1 us (delta=10.3 us)
  -> Voltage sensitivity at 40 m (dU=70 -> 90 MV): t_crit shifts from -11.0 us to -25.5 us (delta=14.4 us)
  -> Robust conclusion (Chilingarian Sec. 7): across ALL dU in [70, 90] MV, lr = 2.7-12.6 m << 70 m (6.7-11.3 e-foldings).

  [6c] Illustrative Closing-Gap ODE (dU_gap=80 MV, R_perp=40 m) & Seed-Rate Sensitivity:
    S_seed=3e+11 s^-1: Gam=1 at -17.8 us | 10x at -17.4 us | 100x at -14.6 us | peak at -10.2 us | N_e=1.99e+16
    S_seed=3e+13 s^-1: Gam=1 at -17.8 us | 10x at -17.4 us | 100x at -14.6 us | peak at -11.2 us | N_e=1.59e+16 (illustrative)
    S_seed=3e+15 s^-1: Gam=1 at -17.2 us | 10x at -16.9 us | 100x at -13.5 us | peak at -11.9 us | N_e=1.01e+16
  SUITE 6 PASSED.

====================================================================================================
SUITE 7: PHOTON SPECTRA, MC-CONSISTENT FIRST-INTEGRAL THEOREM, v1 AUDIT & SENSITIVITY STUDY
====================================================================================================
  [7a] Screened Bethe-Heitler Photon Spectra vs Effective Potential Drop dU_eff:
                 Regime (dU_eff) |  <k>(>50k)  f(>1MeV)  f(>10.55) k_99%(MeV)
        Stepped U_l=5MV (1.1 MV) |    161.0keV    0.0002    0.00000       0.69
       Stepped U_l=10MV (2.0 MV) |    225.8keV    0.0194    0.00000       1.15
    Weak corona U_l=60MV (11 MV) |    694.0keV    0.1939    0.00005       5.70
    Med corona U_l=160MV (28 MV) |   1066.0keV    0.2536    0.01046      10.68
   Full corona U_l=300MV (53 MV) |   1155.7keV    0.2611    0.01401      11.98
         Full RREA (dU >= 70 MV) |   1160.8keV    0.2614    0.01420      11.98

  [7b] First-Integral Feedback Self-Quenching Theorem vs Coupled ODE (100% MC-computed Gam0 & tau_r):
     E0     d    R |  GamMC tau_r     a | x_* (exact) x_QSA_ODE ErrQS% | x_PhysODE eta_att  E_f/E0  2lnG/a
    390   615  400 |  1.188  3.56  32.9 |    0.010855  0.010855  +0.00% |  0.010879  0.0067  0.9892 0.01050
    500   320  250 |  1.116  1.91  21.9 |    0.010222  0.010223  +0.00% |  0.010249  0.0077  0.9898 0.01000
    620   222  180 |  1.661  1.41  18.9 |    0.060362  0.060385  +0.04% |  0.061643  0.0597  0.9402 0.05382
   1000   108   80 |  2.030  1.00  14.8 |    0.114053  0.114152  +0.09% |  0.119604  0.1306  0.8873 0.09573
   1250    82   50 |  2.874  0.97  14.0 |    0.200327  0.200666  +0.17% |  0.220121  0.2458  0.8024 0.15037

  [7c] Gourbin & Celestin (2024a, Eq. 5) Minimum Transverse Radius Bound at 12 km (Sigma_q=2.011e+12 m^-2):
       N_e = 1e+14 -> R_perp,min =    4.0 m (R_perp,min*delta =   1.0 m)
       N_e = 1e+17 -> R_perp,min =  125.8 m (R_perp,min*delta =  32.0 m)
       N_e = 1e+18 -> R_perp,min =  397.8 m (R_perp,min*delta = 101.0 m)
       N_e = 1e+19 -> R_perp,min = 1258.0 m (R_perp,min*delta = 319.5 m)

  [7d-1] Audit of Withdrawn v1 Suite 7d (3D MC at identical v1 (E0, d, R) vs v1 hand-typed G0):
              v1 Row (E0, d, R) |  v1 G0  Gam_MC tauMC |  v1 Dur  MC Dur | v1 Depl MC Depl |    MC N_e
      1. Stepped (1250, 10, 10) |  0.001   0.000  0.15 |    1.7u    1.0u |   0.00%   0.00% |  9.49e+10
         2. Weak (1250, 40, 20) |  0.030   0.008  0.45 |   14.5u   11.9u |   0.03%   0.03% |  1.06e+13
      3. Compact (1250, 96, 50) |  2.200  15.522  1.01 |   17.2u   20.6u |  30.82%  91.76% |  6.21e+17
      4a. +IC-a (620, 210, 180) |  1.350   0.898  1.31 |  335.2u  637.4u |   3.55%   0.00% |  7.80e+11
      4b. +IC-b (500, 320, 250) |  1.180   1.116  1.91 |  704.2u  713.3u |   1.55%   1.01% |  6.30e+16
         6. FGF (390, 820, 400) |  1.080  22.445  5.16 | 1809.2u  122.8u |   0.31%  49.55% |  1.30e+19
       -> At v1 tau_r=3.80 us with Gam_MC=22.44: Dur=90.4 us, Depl=52.8% (confirming reviewer ~90 us & ~54%)

  [7d-2] Self-Consistent Parametric & Seed-Rate Sensitivity (100% MC-computed Gam_MC & tau_MC):
          Geometry (E0, d, R, del) & S_seed |  GamMC tauMC |   N_e_tot      N_GC |   t_pk     Dur   FWHM  Depl%
          Marginal (390,615,400,0.21) S=1e7 |  1.188  3.56 |  2.06e+17  1.90e+19 | 1963.9u 1144.2u 336.4u  1.08%
          Marginal (500,320,250,0.25) S=1e6 |  1.116  1.91 |  6.38e+16  6.22e+18 | 1490.1u  821.0u 241.6u  1.02%
          Marginal (500,320,250,0.25) S=1e8 |  1.116  1.91 |  6.38e+16  6.22e+18 | 1185.7u  821.0u 241.6u  1.02%
         Marginal (500,320,250,0.25) S=1e10 |  1.116  1.91 |  6.38e+16  6.22e+18 | 881.2u  821.0u 241.6u  1.02%
         Marginal (500,320,250,0.25) S=1e12 |  1.116  1.91 |  6.40e+16  6.22e+18 | 576.1u  818.6u 240.9u  1.02%
         Moderate (620,222,180,0.25) S=1e10 |  1.661  1.41 |  1.99e+17  3.22e+18 | 150.3u  122.7u  35.6u  5.98%
         Supercrit (1250,82,50,0.25) S=5e16 |  2.874  0.97 |  7.61e+16  2.49e+17 |   6.0u   27.4u   7.9u 26.36%
  -> Seed-rate scan (1e6 -> 1e12 s^-1 at fixed 500,320,250): t_pk shifts 1490.1 -> 576.1 us, while N_e stays near first-integral ceiling (6.38e+16-6.40e+16).
  SUITE 7 PASSED.

====================================================================================================
ALL 7 VERIFICATION SUITES PASSED CLEANLY (EXIT 0) IN 162.12 s.
====================================================================================================
```

## Sources

Only sources directly opened and examined during this investigation and its revisions are listed (with exact provenance of access):

1. **Dwyer (2008)**, *Source mechanisms of terrestrial gamma-ray flashes (TGFs)*, J. Geophys. Res.: Atmospheres, 113(D10), D10103 — `https://doi.org/10.1029/2007JD009248` (abstract & metadata retrieved via OpenAlex; equations cross-referenced via Skeltved et al. 2014 & Celestin et al. 2015).
2. **Pasko, Celestin, Bourdon, Janalizadeh, Pervez, Jansky, & Gourbin (2025)**, *Photoelectric Effect in Air Explains Lightning Initiation and Terrestrial Gamma Ray Flashes*, J. Geophys. Res.: Atmospheres, 130(14), e2025JD043897 — `https://doi.org/10.1029/2025JD043897` (full PDF opened via DTU Orbit: `https://backend.orbit.dtu.dk/ws/portalfiles/portal/409545863/JGR_Atmospheres_-_2025_-_Pasko_-_Photoelectric_Effect_in_Air_Explains_Lightning_Initiation_and_Terrestrial_Gamma_Ray.pdf`).
3. **Dwyer (2025)**, *Energetic Particles Produced by Thunderstorm Electric Fields*, J. Geophys. Res.: Atmospheres, 130(2), e2024JD042193 — `https://doi.org/10.1029/2024JD042193` (abstract & metadata retrieved via OpenAlex; direct quotes verified in Chilingarian et al. 2025 & Pasko et al. 2025).
4. **Wikipedia contributors (2026)**, *"Terrestrial gamma-ray flash"* — `https://en.wikipedia.org/wiki/Terrestrial_gamma-ray_flash` (HTML opened).
5. **Pasko, Celestin, Bourdon, Janalizadeh, & Jansky (2023)**, *Conditions for Inception of Relativistic Runaway Discharges in Air*, Geophys. Res. Lett., 50(7), e2022GL102710 — `https://doi.org/10.1029/2022GL102710` (full PDF opened via HAL `https://hal.science/hal-04054942/document`) and embedded NIST XCOM / `E0x` dataset `https://doi.org/10.26208/5SGE-R820`.
6. **Pasko, Celestin, & Bourdon (2024)**, *Photoelectric Feedback Mechanism for Acceleration of Runaway Electrons in Gas Discharges at High Overvoltages*, Phys. Rev. Lett., 133(23), 235301 — `https://doi.org/10.1103/PhysRevLett.133.235301` (full PDF opened via HAL `https://hal.science/hal-04825895/document`).
7. **Broberg Skeltved, Østgaard, Carlson, Gjesteland, & Celestin (2014)**, *Modeling the relativistic runaway electron avalanche and the feedback mechanism with GEANT4*, J. Geophys. Res.: Space Physics, 119, 9174–9191 — `https://doi.org/10.1002/2014JA020504` (`https://arxiv.org/pdf/1605.07771`, full published PDF opened; all 11 Fig. 6 LBE/LHEP plotted coordinates extracted directly from PDF vector stream; Sec. 4.3 / Fig. 11 `390 kV/m, ~770 m` text estimate verified verbatim; also cites Coleman & Dwyer 2006 and Lehtinen et al. 1999 Table 2).
8. **Celestin, Xu, & Pasko (2015)**, *Variability in fluence and spectrum of high-energy photon bursts produced by lightning leaders*, J. Geophys. Res.: Space Physics, 120(12), 10712–10723 — `https://doi.org/10.1002/2015JA021410` (full PDF opened via HAL `https://insu.hal.science/insu-01351316/document`).
9. **Gourbin & Celestin (2024a)**, *On the Self-Quenching of Relativistic Runaway Electron Avalanches Producing Terrestrial Gamma Ray Flashes*, Geophys. Res. Lett., 51(10), e2023GL107488 — `https://doi.org/10.1029/2023GL107488` (full PDF opened via HAL `https://insu.hal.science/insu-04652293/document`).
10. **Gourbin & Celestin (2024b)**, *Self-Consistent Modeling of Relativistic Runaway Electron Beams Giving Rise to Terrestrial Gamma-Ray Flashes*, J. Geophys. Res.: Space Physics, 129(5), e2023JA032278 — `https://doi.org/10.1029/2023JA032278` (HAL PDF `https://insu.hal.science/insu-04652292/document` & OpenAlex metadata opened).
11. **Stadnichuk & Svechnikova (2022)**, *The criterion for infinite positron feedback in dynamics of relativistic runaway electron avalanches*, `https://arxiv.org/abs/2201.13220` (`arXiv:2201.13220`, full LaTeX source opened; published in *Atmospheric Research*, 277, 106329 under *The criterion for self-sustaining production of relativistic runaway electron avalanches by the positron feedback in thunderstorms*).
12. **Sedelnikov, Stadnichuk, Kim, Anuaruly, & Zemlianskaya (2025)**, *Influence of the finite transverse size of the accelerating region on the relativistic feedback*, J. Atmos. Sol.-Terr. Phys., 269, 106475 — `https://doi.org/10.1016/j.jastp.2025.106475` (`https://arxiv.org/abs/2306.03059`, full LaTeX source opened).
13. **Østgaard et al. (2024)**, *Flickering gamma-ray flashes, the missing link between gamma glows and TGFs*, Nature, 634(8032), 53–56 — `https://doi.org/10.1038/s41586-024-07893-0` (full accepted manuscript PDF opened via University of Bath Research Portal).
14. **Wada et al. (2025)**, *Downward terrestrial gamma-ray flash associated with collision of lightning leaders*, Science Advances, 11(21), eads6906 — `https://doi.org/10.1126/sciadv.ads6906` (full publisher PDF opened via Osaka University Knowledge Archive: `https://ir.library.osaka-u.ac.jp/repo/ouka/all/102923/SciAdv_11_21_eads6906.pdf`).
15. **Chilingarian, Hovhannisyan, Sargsyan, & Zazyan (2025)**, *High-Energy Atmospheric Radiation: From Thunderstorm Ground Enhancements to Terrestrial Gamma-Ray Flashes* — `https://arxiv.org/abs/2511.21723` (`https://arxiv.org/pdf/2511.21723`, full PDF opened).
16. **OpenAlex metadata & abstracts opened for cross-checking**: Dwyer (2003, `https://doi.org/10.1029/2003GL017781`; 2007, `https://doi.org/10.1063/1.2709652`; 2012, `https://doi.org/10.1029/2011JA017160` — empirical $P_+, P_-$ formulas cross-verified verbatim in Stadnichuk & Svechnikova 2022 Eqs. 5–6), Skeie et al. (2022, `https://doi.org/10.1029/2022JD037128`), Mezentsev et al. (2024, `https://doi.org/10.1029/2024GL110554`).

## Comparison with known results

### Earlier Physics Commons Submissions
A search of `OpenRSI-Foundation/physics-commons` issues for `"[PC-832]"` and `"PC-000832"` returns only **#11617** (`https://github.com/OpenRSI-Foundation/physics-commons/issues/11617`), the previous versions (`v1` and `revision-1`) of this submission; no other prior submissions exist. Both Round 2 reviewer requests on `#11617` (and all three Round 1 requests) are addressed in detail in `CHANGES.md`.

### Quantitative Comparison with Best Published Results

| Topic / Benchmark | Best Published Result (Source) | Present Result (`verify.py`) | Scope, Improvement & Limitations |
| :--- | :--- | :--- | :--- |
| **1D feedback threshold (all 11 Fig. 6 LBE points, $d\delta = 19.4\text{--}3300\text{ m}$)** | Skeltved et al. (2014, Fig. 6 GEANT4 LBE, 11 plotted points): $2500, 2000, 1500, 1200, 1000, 800, 600, 500, 400, 350, 310\text{ kV/m}$ at $19.4, 26, 39, 57, 78, 110, 185, 290, 598, 1120, 3300\text{ m}$ (plus Sec. 4.3 / Fig. 11 non-plotted text estimate $390\text{ kV/m}$ at $\sim 770\text{ m}$); Pasko et al. (2023 `E0x`): $6153\text{--}368\text{ kV/m}$ ($2.4\times$ higher at compact scales) | All 11 plotted Fig. 6 LBE points: `Mod_CD` **`-2.90%` to `+7.27%`** (`0.971–1.073`); `Mod_LBE` **`+1.91%` to `+10.75%`** (`1.019–1.108`). Compact X-ray subset ($19.4\text{--}78\text{ m}$, $f_X = 96\text{--}100\%$): **`-0.02%` to `+1.77%`** (`CD`), **`+2.14%` to `+3.46%`** (`LBE`). Transition peaks: **`+4.64% / +7.51%`** at `(110 m, 800 kV/m)` and **`+7.27% / +10.75%`** at `(185 m, 600 kV/m)`. Long positron subset ($598\text{--}3300\text{ m}$): **`-2.90%` to `-2.06%`** (`CD`), **`+1.91%` to `+3.38%`** (`LBE`). Non-plotted Sec. 4.3 text estimate `(770 m, 390 kV/m)`: `366.5 (-6.03%)` / `383.7 (-1.62%)`. Pasko `E0x` reproduced to $< 2\%$. | Deterministic QED/FP X-ray operator (no empirical feedback-efficiency fits; using published $\lambda(E)$) resolves the $2.4\times$ field / $1270\text{--}2631\times$ gain discrepancy via $5.0\text{--}13.4\times$ stopping zone $\times$ $8.2\text{--}13.4\times$ open-air albedo $\times$ $79\text{--}80\%$ multi-scatter ($n\ge 2$, $\langle n\rangle_{\mathrm{PE}} \approx 7.0$). Points with $d\delta \ge 110\text{ m}$ incorporate the semi-empirical positron channel, whose $+4.6\text{--}7.3\%$ (`CD`) / $+7.5\text{--}10.8\%$ (`LBE`) overshoot at $110\text{--}185\text{ m}$ mirrors Suite 3's $600\text{ kV/m}$ positron shortfall and omitted positron bremsstrahlung / $511\text{ keV}$ photons. |
| **1D X-ray $\leftrightarrow$ Positron crossover** | Dwyer (2003, 2007, 2012): positron feedback dominates at weaker fields / larger lengths and X-ray at stronger fields; Skeltved et al. (2014, Sec. 1.3 & 3.2) reported total feedback without separating X-ray vs. positron channels; Pasko (2023) omitted positrons & Compton | 1D crossover: $d_\times\delta = 198.6\text{ m}$, $E_\times/\delta = 620.4\text{ kV/m}$, $\Delta U_\times = 123.2\text{ MV}$; compact PE share $30\text{--}42\%$ ($10\text{--}39\text{ m}$) | Pinpoints 1D multi-channel crossover (subject to semi-empirical positron channel) and proves compact photoelectric seeds arrive overwhelmingly via $\sim 7$-scatter Compton cascades rather than direct $n=0$. |
| **Positron feedback analytical theory & Table 1 benchmark** | Stadnichuk & Svechnikova (2022, Table 1 & Eq. 18): empirical $l_+ = 1687.8\text{ m}$, $l_x = 168.8\text{ m}$ (artificial cutoff $320\text{ kV/m}$); Chilingarian et al. (2025, Sec. 6): $\Gamma_{\mathrm{RFD}} \sim 10^{-10}$ | Semi-empirical `Dirac+EmpPos` vs. Table 1: point ratios **`0.684–1.156`** (mean `0.937 ± 0.168`) with **opposite field trend** (`+0.0028` vs. G4 `-0.0026/(kV/m)`); constant $l_2\delta=36\text{ m}$ flattens ratios to `0.579–0.707` (`0.642 ± 0.038`). NIST XCOM / screened-BH RREA spectrum-averaged $\bar{\lambda}_+\delta = 5347.8\text{ m}$, Dirac $0.89\lambda_{\mathrm{ann}} = 166.6 \to 1010.3\text{ m}$. Chilingarian Sec. 6: Dwyer empirical $P_+(500) = 0.481$ & independent 2D FP+Dirac PDE $0.255$ (`>> 1e-5`). | Exposes dual-$3\times$ length cancellation and artificial $320\text{ kV/m}$ cutoff, proves analytic Compton-backscatter pair prohibition, and corroborates positron field-turnaround via 2D FP+Dirac PDE—while transparently noting reliance on empirical $P_+, P_-, l_2$ and the opposite Table 1 field trend. |
| **Finite transverse size $R_\perp\delta$** | Sedelnikov et al. (2025, Eq. 9): positron-only $D\tau = 836\text{ m}^2$ ($\rho_{\mathrm{rms},+}\delta \approx 19.5\text{ m}$) | 3D MC: $\rho_{\mathrm{rms},X}\delta = 188\text{--}499\text{ m}$ ($10\text{--}26\times$ wider than positrons); $\tau_{\mathrm{fb},X}\delta = 1.11\text{--}2.62\,\mu\text{s}$; 25-point 3D surface $E_0/\delta(d\delta, R_\perp\delta)$ | Demonstrates the **Finite-Radius Channel-Inversion Effect**: compact $R_\perp\delta = 10\text{--}40\text{ m}$ suppresses X-rays $23\text{--}357\times$ while sparing positrons ($\le 26.2\%$ drop), shifting the 50/50 crossover from $198.6\text{ m}$ down to $\sim 75\text{ m}$ at $R_\perp\delta = 20\text{ m}$ (with semi-empirical positron channel). |
| **Nonplanar leader cones & unscreened corona flashes** | Pasko (2023, p. 7; 2025, Sec. 4.4): 1D PE estimate $\Delta U_{\mathrm{st}} \approx 160\text{ MV}$ ($U_l \approx 320\text{ MV}$) neg., $554\text{ MV}$ pos.; 3D left open. Celestin et al. (2015): single-pass only | Pure QED/FP X-ray-only negative cone: $\Delta U_{\mathrm{st}} = 128.8\text{ MV}$ ($U_l = 257.7\text{ MV}$). With semi-empirical positrons: negative cone $\Delta U_{\mathrm{st}}^{\mathrm{crit},-} = 104.9\text{--}105.8\text{ MV}$ ($U_l = 209.8\text{--}211.6\text{ MV}$, $f_{\mathrm{Pos}} = 88\text{--}94\%$); positive cone $193.0\text{--}198.1\text{ MV}$ ($U_l = 386\text{--}396\text{ MV}$). Unscreened corona: $\Gamma \le 0.241$ ($\Gamma_X \le 0.0033$) at $300\text{ MV}$. | Quantifies 3D conical leader thresholds (separating pure QED/FP X-ray-only vs. semi-empirical positron-assisted thresholds) and shows unscreened corona flashes cannot reach supercritical feedback. |
| **Colliding-leader downward TGF (Wada et al. 2025)** | Wada et al. (2025): onset $-31\,\mu\text{s}$, saturations $-17, -12\,\mu\text{s}$ (uncorrected $\sim 3\,\mu\text{s}$ delay; $\Delta U_{\mathrm{gap}}, R_\perp$ unmeasured); Chilingarian et al. (2025, Sec. 7): claimed $\lambda \approx 70\text{ m}$ forbids RREA | Illustrative `(80 MV, 40 m)`: $t(\Gamma_{\mathrm{3D}}=1) = -17.8\text{ to }-18.1\,\mu\text{s}$; 2D sensitivity: $R = 20 \to 80\text{ m}$ shifts $t_{\mathrm{crit}}$ across **`-12.8` to `-23.1 us`**; $\Delta U = 70 \to 90\text{ MV}$ shifts $t_{\mathrm{crit}}$ across **`-11.0` to `-25.5 us`**; $\lambda = 2.7\text{--}12.6\text{ m} \ll 70\text{ m}$ across all `70–90 MV` | Robustly refutes Chilingarian's weak-field $\lambda \approx 70\text{ m}$ objection across all plausible gap potentials; presents Wada et al.'s timing transparently as an illustrative parameter-valley consistency check rather than a unique parameter constraint. |
| **Self-quenching ceiling & sensitivity** | Gourbin & Celestin (2024a, Eq. 5): $N_e^{\mathrm{GC}} = \frac{\varepsilon_0\lambda_i\nu_{\mathrm{att}}}{q_e\mu_e} S \sim 10^{17}$ (constant-injection limit) | Exact first integral $N_e^{\mathrm{tot}}/N_e^{\mathrm{GC}} = x_*(\Gamma_0, a)$ verified to `0.00–0.17%` with **100% MC-computed** $(\Gamma_{\mathrm{MC}}, \tau_{\mathrm{fb,MC}})$; $R_{\perp,\min}(10^{18}\text{--}10^{19}) = 398\text{--}1258\text{ m}$ at $12\text{ km}$; 6-decade $S_{\mathrm{seed}}$ scan shifts $t_{\mathrm{pk}}$ by `914 us` at fixed $N_e^{\mathrm{tot}} = 6.38\text{--}6.40\times 10^{16}$ | Generalizes Gourbin–Celestin Eq. (5) to supercritical feedback with full 3D MC self-consistency (withdrawing the inconsistent v1 synthesis) and proves why observed brightness and timing cannot be claimed as ab-initio predictions without independent measurements of $(E_0, d, R_\perp, S_{\mathrm{seed}})$. |
