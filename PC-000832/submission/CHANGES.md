# Revision Summary (`CHANGES.md`) for PC-000832 (Issue #11617)

This revision directly addresses all three reviewer requests on `OpenRSI-Foundation/physics-commons#11617`. Every updated number below is reproduced verbatim by `verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, zero external file dependencies, `python3 -W error` clean, exit code `0` in **130.26 s**).

---

## Reviewer Request 1
> *"1. Please redo or withdraw the six-regime brightness and timing synthesis, because the feedback factors typed into suite 7d do not match your own 3D Monte Carlo at the same field, length and radius (for example about 23 rather than 1.08 for the radio-silent flash, which changes its duration from about 1800 to 90 microseconds and its field depletion from 0.3% to 54%, and about 12 to 14 rather than 2.2 for the compact case), and since seed rates and geometries are also chosen by hand, do not state that brightness and timing are accounted for."*

### Actions Taken
1. **Complete withdrawal of the six-regime brightness-and-timing synthesis and removal of all claims that brightness and timing are "accounted for":**
   - Removed the opening claim in `## Result` that the framework "accounts quantitatively for observed brightness, photon energy spectra, and timing relative to lightning leaders across six observational regimes," withdrew the six-regime brightness-and-timing synthesis table in Suite 7d, and stated explicitly in `## Result`, `## Which open part`, and `## Comparison with known results` that observed TGF/FGF brightness and timing are **not** predicted ab initio because $(E_0, d, R_\perp, S_{\mathrm{seed}})$ are unmeasured inputs.
2. **Explicit self-consistency audit reproducing every discrepancy from v1 Suite 7d (`verify.py`, Suite 7d-1):**
   - Ran `run_mc_cylinder` directly at all six identical $(E_0/\delta, d\delta, R_\perp\delta)$ tuples typed into v1 Suite 7d and compared old hand-typed $\Gamma_0$ vs. actual 3D MC $\Gamma_{\mathrm{MC}}$ and resulting ODE outputs:

| v1 Suite 7d Row `(E0/del, d*del, R*del)` | v1 Hand-Typed `G0` (`tau_r`) | 3D MC `Gam_MC` (`tau_MC`) | v1 Dur $\to$ MC Dur | v1 Depl $\to$ MC Depl | MC `N_e_tot` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 1. Stepped `(1250, 10, 10)` | `0.001` (`0.30 us`) | `0.000` (`0.15 us`) | `1.7 -> 1.0 us` | `0.00% -> 0.00%` | `9.49e+10` |
| 2. Weak `(1250, 40, 20)` | `0.030` (`0.60 us`) | `0.008` (`0.45 us`) | `14.5 -> 11.9 us` | `0.03% -> 0.03%` | `1.06e+13` |
| 3. Compact `(1250, 96, 50)` | `2.200` (`0.70 us`) | **`15.522`** (`1.01 us`) | `17.2 -> 20.6 us` | **`30.82% -> 91.76%`** | `6.21e+17` |
| 4a. `+IC-a` `(620, 210, 180)` | `1.350` (`2.20 us`) | **`0.898` (subcritical!)** (`1.31 us`) | `335.2 -> 637.4 us` | **`3.55% -> 0.00%`** | `7.80e+11` |
| 4b. `+IC-b` `(500, 320, 250)` | `1.180` (`2.50 us`) | `1.116` (`1.91 us`) | `704.2 -> 713.3 us` | `1.55% -> 1.01%` | `6.30e+16` |
| 6. FGF `(390, 820, 400)` | `1.080` (`3.80 us`) | **`22.445`** (`5.16 us`) | **`1809.2 -> 122.8 us`** (`90.4 us` at v1 `tau_r`) | **`0.31% -> 49.55%`** (`52.8%` at v1 `tau_r`) | `1.30e+19` |

   - This confirms every discrepancy flagged by the reviewer (`~22.4–23.8` vs. `1.08` for the FGF row, shifting duration from `1809 us` to `90.4 us` at v1 $\tau_r$ / `122.8 us` at $\tau_{\mathrm{MC}}$ and depletion from `0.31%` to `52.8%` / `49.55%`; and `~13.2–15.5` vs. `2.2` for the compact row, shifting depletion from `30.8%` to `91.8%`).
3. **100% MC-self-consistent First-Integral verification (Suite 7b) and parametric + seed-rate sensitivity study (Suite 7d-2):**
   - Eliminated **all** hand-typed feedback factors in BOTH Suite 7b and Suite 7d-2: every $(\Gamma_{\mathrm{MC}}, \tau_{\mathrm{fb,MC}})$ passed to the ODE is computed directly by `run_mc_cylinder` at five genuinely self-consistent 3D geometries (`(390, 615, 400)` $\to \Gamma_{\mathrm{MC}}=1.188$, `(500, 320, 250)` $\to 1.116$, `(620, 222, 180)` $\to 1.661$, `(1000, 108, 80)` $\to 2.030$, `(1250, 82, 50)` $\to 2.874$), verifying the exact first integral to `0.00–0.17%`.
   - Added a 6-order-of-magnitude prescribed seed-rate scan ($S_{\mathrm{seed}} = 10^6, 10^8, 10^{10}, 10^{12}\text{ s}^{-1}$) at fixed self-consistent geometry `(500, 320, 250, delta=0.25)` (`Gam_MC = 1.116`), proving that total fluence stays locked to the first-integral ceiling ($N_e^{\mathrm{tot}} = 6.38\text{–}6.40\times 10^{16}$, depletion `1.02%`) while peak arrival time $t_{\mathrm{pk}}$ shifts by **`914 us`** (`1490.1 -> 576.1 us`)—explicitly demonstrating why timing cannot be claimed as an ab-initio prediction.

---

## Reviewer Request 2
> *"2. Please present the Wada et al. colliding-leader comparison as an illustrative choice of parameters, or derive the gap voltage and radius independently and show the sensitivity, because with your own code the time at which feedback reaches unity moves from about -13 to -24 microseconds for radii of 20 to 80 m and from about -11 to -26 microseconds for gap voltages of 70 to 90 MV."*

### Actions Taken
1. **Verified directly from Wada et al. (2025, *Science Advances* `10.1126/sciadv.ads6906`, full publisher PDF) what is and is not independently constrained:**
   - Wada et al. measure collision altitude `0.8–0.9 km` (DALMA `±50 m`), average downward negative leader speed `1.8e6 m/s` and upward positive leader speed `0.9e6 m/s` (combined average `2.7 m/us`), and gamma-ray timings (`-31 us` high-sens onset, `-17 us` high-sens saturation / low-sens onset, `-12 us` low-sens saturation, explicitly noting an uncorrected `~3 us` photon propagation delay). They do **not** independently measure $\Delta U_{\mathrm{gap}}$, $R_\perp$, instantaneous closing speed during the final $31\,\mu\text{s}$, or $S_{\mathrm{seed}}$.
2. **Reframed Suite 6 and all text explicitly as an illustrative parameter-range consistency check:**
   - Withdrew the v1 claim of "constraining $\Delta U_{\mathrm{gap}} \approx 75\text{–}90\text{ MV}$" or uniquely predicting `-17 / -12 us`.
   - Isolated the genuinely parameter-robust result: refuting Chilingarian et al. (2025, Sec. 7)'s claim that $\lambda \approx 70\text{ m}$ prevents RREA, since across the entire $\Delta U_{\mathrm{gap}} \in [70, 90]\text{ MV}$ grid, $\lambda(E)$ compresses to **`2.7–12.6 m << 70 m`** (`6.6–11.3` e-foldings).
3. **Added full 20-point 2D `(R_perp, dU_gap)` threshold sensitivity matrix (`Suite 6b`) and seed-rate sensitivity (`Suite 6c`) in `verify.py`:**
   - **Radius sensitivity at $\Delta U_{\mathrm{gap}} = 80\text{ MV}$ ($R_\perp = 20 \to 80\text{ m}$):** $t(\Gamma_{\mathrm{3D}}=1)$ shifts from **`-12.8 us` ($\Delta h^* = 34.9\text{ m}$) to `-23.1 us` ($\Delta h^* = 62.7\text{ m}$)** ($\Delta t = 10.3\,\mu\text{s}$), matching the reviewer's `-13 to -24 us`.
   - **Voltage sensitivity at $R_\perp = 40\text{ m}$ ($\Delta U_{\mathrm{gap}} = 70 \to 90\text{ MV}$):** $t(\Gamma_{\mathrm{3D}}=1)$ shifts from **`-11.0 us` ($\Delta h^* = 30.1\text{ m}$) to `-25.5 us` ($\Delta h^* = 69.1\text{ m}$)** ($\Delta t = 14.4\,\mu\text{s}$), matching the reviewer's `-11 to -26 us`.
   - **2D degeneracy valley:** Pairs `(20 m, ~87 MV)`, `(40 m, 80 MV)`, `(60 m, 75 MV)`, and `(80 m, ~73 MV)` all cross $\Gamma_{\mathrm{3D}} = 1$ near `-17 to -18 us`, proving timing alone does not pin down $(\Delta U_{\mathrm{gap}}, R_\perp)$.
   - **Seed-rate sensitivity (`Suite 6c` at `80 MV, 40 m`):** Scanning $S_{\mathrm{seed}} = 3\times 10^{11} \to 3\times 10^{15}\text{ s}^{-1}$ shifts peak time from `-10.2 us` to `-11.9 us` and fluence $N_e$ from `1.99e16` to `1.01e16` (due to earlier field screening).

---

## Reviewer Request 3
> *"3. Please remove the 'zero-free-parameter' and 'exact QED' descriptions for all positron-dependent results, which use the empirical reversal probabilities P+ and P- and the fitted 11400 kV length, and narrow the related claims accordingly (the GEANT4 Table 1 comparison has point ratios of 0.68 to 1.16 with the opposite field trend, and the reply to Chilingarian et al. rests on evaluating the empirical P+ formula)."*

### Actions Taken
1. **Removed `'zero-free-parameter'`, `'zero-fudge-parameter'`, `'zero fudge lengths'`, and `'exact QED'` from ALL positron-dependent results and from the combined framework across `SOLUTION.md` and `verify.py`:**
   - Renamed `CleanQEDEngine` $\to$ `HybridTransportEngine`, `exact_positron_1d` $\to$ `semi_empirical_positron_1d`, `QED_CD`/`QED_LBE` $\to$ `Mod_CD`/`Mod_LBE`, and `ExactQED_Dirac` $\to$ `Dirac+EmpPos`.
   - Added a complete **Model Input Provenance Table** in `SOLUTION.md` (`## Derivation`, Sec. 1) explicitly separating:
     - Analytic QED/NIST cross sections and 2D Fokker–Planck PDE (no empirical feedback-efficiency fits);
     - Published macroscopic RREA fits ($\mathcal{E}_0 = 7.3\text{ MeV}$, Coleman–Dwyer / Skeltved LBE $\lambda(E)$);
     - **Semi-empirical positron-channel fits:** Dwyer (2012) empirical Monte Carlo reversal fits $P_+(E/\delta), P_-(E/\delta)$ (Stadnichuk & Svechnikova 2022, Eqs. 5–6), Stadnichuk & Svechnikova (2022, Eq. 17) single-point GEANT4 fitted knock-on length $l_2(E/\delta) = 11400\text{ kV}/(E/\delta - 276\text{ kV/m})$, fixed initial positron kinetic energy $\varepsilon_+(0) = 1.5\text{ MeV}$, and constant $0.89$ pitch factor.
   - Separated the pure QED/FP X-ray-only negative-cone threshold (`131.8 MV` / `U_l = 263.6 MV`) explicitly from the semi-empirical positron-assisted threshold (`106.5–107.1 MV` / `U_l = 213–214 MV`).
2. **Explicitly reported all 11 point-by-point GEANT4 Table 1 ratios (`0.684–1.156`) AND diagnosed the opposite electric-field trend (`verify.py`, Suite 3 & `SOLUTION.md`):**
   - Reported both the full ratio range **`[0.684, 1.156]`** (mean `0.937 ± 0.168`) and the opposite field trend: GEANT4 `option4` decreases from `1.16–1.21` at `200–210 kV/m` to `0.89–0.94` at `280–300 kV/m` (slope **`-0.0026/(kV/m)`**), whereas `Dirac+EmpPos` increases from `0.806` to `1.087` (slope **`+0.0028/(kV/m)`**, ratio slope **`+0.0051/(kV/m)`**).
   - Added a **constant-$l_2$ diagnostic** (`l_2*n = 36 m`, matching how Stadnichuk & Svechnikova 2022 actually generated Table 1's $L(E)$): holding $l_2$ constant removes the rising trend completely, flattening ratios to **`0.579–0.707`** (mean **`0.642 ± 0.038`**). Transparently stated the omitted physics contributing to the residual shortfall and field slope (omitted positron bremsstrahlung & $511\text{ keV}$ annihilation photons, deviations of true GEANT4 $\lambda_{\mathrm{RREA}}^{\mathrm{G4}}(E)$ from a single-point hyperbola, and fixed $\varepsilon_+(0)=1.5\text{ MeV}$ CSDA transport).
3. **Narrowed and independently corroborated the Chilingarian et al. (2025, Sec. 6) critique (`verify.py`, Suite 3 & `SOLUTION.md`):**
   - Explicitly stated that quoting $P_+(500\text{ kV/m}) = 0.481$ evaluates **Dwyer (2012)'s empirical Monte Carlo fit** (NOT an exact QED calculation).
   - Added an independent **2D Fokker–Planck backward Kolmogorov PDE with relativistic Dirac two-photon annihilation killing term** (`include_annihilation=True`) for forward-born ($\mu = -1$) pair-production positrons averaged over the RREA bremsstrahlung pair spectrum: yields **$P_{+,\mathrm{FP+Dirac}}(500\text{ kV/m}) = 0.255$** (spanning **`0.135–0.581`** across `400–1500 kV/m`)—explicitly labeled as a continuum-scattering Fokker–Planck estimate omitting single large-angle Mott scattering, still $> 2.5\times 10^4\times$ larger than Chilingarian et al.'s $\sim 10^{-5}$ backward-born emission fraction.

---

## Additional Housekeeping Improvements
- **Bibliography integrity (`## Sources`):** Cleaned `## Sources` to list **exclusively** the 16 primary/secondary sources directly opened and verified during this revision (with exact URLs, DOIs, arXiv IDs, and honest access provenance for full PDFs, LaTeX sources, HTML, and OpenAlex abstracts).
- **Earlier submissions section:** Updated `## Comparison with known results` to record `#11617` as the previous (`revision-1`) submission on `OpenRSI-Foundation/physics-commons` (with zero other prior submissions).
- **Verification hygiene:** Confirmed `verify.py` runs cleanly from `/tmp` under `python3 -W error` with zero warnings and zero external dependencies in **130.26 s**.
