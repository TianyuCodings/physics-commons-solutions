# PC-000832 (PC-832): Production of Runaway Electrons in Lightning-Associated Gamma-Ray Flashes

**Claim:** `partial result`  
**Full Write-Up & Derivation:** [`SOLUTION.md`](SOLUTION.md)  
**Standalone Verification Suite:** [`verify.py`](verify.py)  
**Revision History & GitHub Issue Updates:** [`CHANGES.md`](CHANGES.md)

## Overview & Model Provenance

This submission presents a hybrid deterministic/Monte Carlo transport, three-dimensional leader-geometry, and nonlinear self-quenching framework for runaway electron seeding and relativistic feedback in lightning-associated terrestrial gamma-ray flashes (TGFs). Full derivations, model input provenance tables, and verbatim verification outputs are given in [`SOLUTION.md`](SOLUTION.md).

- **X-ray photon transport channel (no empirical feedback-efficiency fits):** Couples Thomas–Fermi–Molière screened Bethe–Heitler 2BN/3BN+3BS(a) bremsstrahlung, the 80-row NIST XCOM dry-air photon cross-section table, analytic Klein–Nishina Compton scattering, Sauter K-shell photoelectric angular distributions, and a 2D relativistic Fokker–Planck backward Kolmogorov solver for $P_{\mathrm{run}}(\varepsilon, \mu; E/\delta)$, using published macroscopic RREA avalanche fits ($\mathcal{E}_0 = 7.3\text{ MeV}$; Coleman–Dwyer or GEANT4 LBE $\lambda(E)$).
- **Positron feedback channel (semi-empirical):** Combines NIST XCOM pair production $\sigma_{\mathrm{pp}}(k)$ and analytic relativistic Dirac two-photon annihilation survival $S_+(u; E)$ with **Dwyer (2012)'s empirical Monte Carlo reversal fits $P_+(E/\delta), P_-(E/\delta)$** and **Stadnichuk & Svechnikova (2022, Eq. 17)'s single-point GEANT4 fitted knock-on length $l_2(E/\delta) = 11400\text{ kV}/(E/\delta - 276\text{ kV/m})$**. All positron-dependent outputs are explicitly labeled as semi-empirical.
- **Explicit Scope Limit on Brightness and Timing:** We do **not** claim that observed TGF or flickering gamma-ray flash (FGF) brightness and timing are predicted or accounted for (the v1 synthesis table was withdrawn after auditing its hand-typed feedback factors against 3D MC). As demonstrated in Suite 7d-2 of `verify.py`, observed fluences and durations depend strongly on unmeasured thundercloud/leader geometries $(E_0, d, R_\perp)$ and prescribed seed injection rates $S_{\mathrm{seed}}$.

## Summary of Verified Results

1. **All 11 Plotted GEANT4 LBE Points of Skeltved et al. (2014, Fig. 6) & Resolution of the Pasko (2023) Discrepancy (Suite 2):**
   - Benchmarked directly against **all 11 plotted Fig. 6 GEANT4 LBE red-triangle points** ($d\delta = 19.4, 26.0, 39.0, 57.0, 78.0, 110.0, 185.0, 290.0, 598.0, 1120.0, 3300.0\text{ m}$ at $E/\delta = 2500\text{--}310\text{ kV/m}$; Fig. 6 also plots 11 LHEP blue triangles and Dwyer 2003's curve), our two 1D model variants (`Mod_CD` with Coleman–Dwyer $\lambda_{\mathrm{CD}}$; `Mod_LBE` with Skeltved Eq. 15 $\lambda_{\mathrm{LBE}}$) yield threshold field errors of **`-2.90%` to `+7.27%`** (`Mod_CD`, ratios `0.971–1.073`) and **`+1.91%` to `+10.75%`** (`Mod_LBE`, ratios `1.019–1.108`).
   - Across the compact X-ray-dominated subset ($19.4\text{--}78.0\text{ m}$, $f_X = 96\text{--}100\%$), agreement is **`-0.02%` to `+1.77%`** (`Mod_CD`) and **`+2.14%` to `+3.46%`** (`Mod_LBE`); across the long positron-dominated subset ($598\text{--}3300\text{ m}$, $f_{\mathrm{Pos}} = 96\text{--}100\%$), agreement is **`-2.90%` to `-2.06%`** (`Mod_CD`) and **`+1.91%` to `+3.38%`** (`Mod_LBE`).
   - Errors peak in the X-ray $\leftrightarrow$ positron transition zone ($19.4\text{--}290\text{ m}$ subset: `-0.02%` to `+7.27%` `Mod_CD`, `+2.14%` to `+10.75%` `Mod_LBE`) at **`+4.64% / +7.51%`** for `(110 m, 800 kV/m)` and **`+7.27% / +10.75%`** for `(185 m, 600 kV/m)`, reflecting our 1D semi-empirical positron shortfall near $600\text{ kV/m}$ and omitted secondary positron bremsstrahlung / $511\text{ keV}$ annihilation photons.
   - **Separate non-plotted text estimate:** Skeltved et al. (2014, Sec. 4.3, p. 9186 & Fig. 11 dotted lines) quote `390 kV/m` at `~770 m` (`~300 MV`) as an estimate from the paper's text/smoothed curve rather than a plotted Fig. 6 point; at $770\text{ m}$, our model gives `366.5 kV/m` (`Mod_CD`, `-6.03%`) and `383.7 kV/m` (`Mod_LBE`, `-1.62%`).
   - Simultaneously reproduces Pasko et al. (2023) `E0x` Row 3 to `-1.98%` to `-0.05%` and decomposes the $2.4\times$ field / $1270\text{--}2631\times$ gain discrepancy into external stopping-zone bremsstrahlung ($5.0\text{--}13.4\times$), open-air Compton albedo ($8.2\text{--}13.4\times$), and all-order multi-scatter ($n \ge 2$) Compton downscattering ($79\text{--}80\%$, $\langle n\rangle_{\mathrm{PE}} \approx 7.0$).
2. **Positron-Channel Audit & Chilingarian et al. (2025, Sec. 6) (Suite 3):**
   - Proves analytic Compton backscattering pair prohibition ($k'(\theta \ge \pi/2) < 511.0\text{ keV} < 1022.0\text{ keV}$) and exposes the dual-$\sim 3\times$ length cancellation and artificial $320\text{ kV/m}$ cutoff in Stadnichuk & Svechnikova (2022).
   - Audits all 11 GEANT4 `option4` Table 1 points transparently: `Dirac+EmpPos` ratios span **`0.684–1.156`** (mean `0.937 ± 0.168`) with the **opposite electric-field trend** (`+0.0028` vs. GEANT4 `-0.0026/(kV/m)`), flattened by holding $l_2\delta = 36\text{ m}$ constant (`0.579–0.707`, mean `0.642 ± 0.038`).
   - Evaluates forward-born positron turnaround against Chilingarian et al. (2025, Sec. 6) using both Dwyer (2012)'s empirical fit ($P_+(500) = 0.481$) and an independent 2D Fokker–Planck + Dirac annihilation PDE ($P_{+,\mathrm{FP+Dirac}}(500) = 0.255$, spanning `0.135–0.581` across `400–1500 kV/m` $\gg 10^{-5}$).
3. **3D Cylinders, Conical Leader Zones, Unscreened Coronas & Illustrative Colliding-Leader Sensitivity (Suites 4–6):**
   - Demonstrates finite-radius X-ray suppression ($23\text{--}357\times$ at $R_\perp\delta = 10\text{--}40\text{ m}$, positron drop $\le 26.2\%$), 3D conical streamer-zone thresholds (pure QED/FP X-ray-only negative cone $128.8 / 257.7\text{ MV}$ vs. semi-empirical positron-assisted $104.9\text{--}105.8 / 209.8\text{--}211.6\text{ MV}$; positive cone $193.0\text{--}198.1 / 386.0\text{--}396.2\text{ MV}$), and strict subcriticality of Celestin et al. (2015) unscreened corona flashes ($\Gamma \le 0.241$ up to $300\text{ MV}$).
   - Presents the Wada et al. (2025) colliding-leader comparison as an illustrative consistency check with a 20-point 2D $(R_\perp, \Delta U_{\mathrm{gap}})$ sensitivity table ($t_{\mathrm{crit}}$ shifts from `-12.8` to `-23.1 us` for $R_\perp = 20 \to 80\text{ m}$ at `80 MV` and `-11.0` to `-25.5 us` for $\Delta U_{\mathrm{gap}} = 70 \to 90\text{ MV}$ at `40 m`), while robustly refuting Chilingarian et al. (2025, Sec. 7) ($\lambda = 2.7\text{--}12.6\text{ m} \ll 70\text{ m}$, `6.7–11.3` e-foldings).
4. **Exact First-Integral Feedback Self-Quenching Theorem & Sensitivity Study (Suite 7):**
   - Proves $\int_0^{x_*} \Gamma(E_0 e^{-y})\,dy = x_* = N_e^{\mathrm{tot}}/N_e^{\mathrm{GC}}(S)$, verified to `0.00–0.17%` using **100% 3D MC-computed** $(\Gamma_{\mathrm{MC}}, \tau_{\mathrm{fb,MC}})$, and shows that a 6-decade $S_{\mathrm{seed}}$ scan shifts peak arrival time by `914 us` at fixed fluence.

## Reproduce

```bash
python3 -W error verify.py
```

Requires Python 3 standard library, `numpy`, and `scipy` only (zero network calls, zero external files; exits `0` with zero warnings in ~3 minutes).
