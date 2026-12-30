# Revision Round 2 Summary for PC-000757 (Issue #11589)

This document details how each reviewer request in Revision Round 2 on [Issue #11589](https://github.com/OpenRSI-Foundation/physics-commons/issues/11589) has been addressed across `verify.py`, `SOLUTION.md`, `README.md`, and the updated public GitHub issue text.

---

## Request 1

> **Verbatim reviewer request:**
> 1. In verify.py (solve_m3z_fp), the plasma beta passed to the termination-shock solver is pressure/(B_b^2/8pi), but M_A^eff refers to the upstream transverse field sqrt(b_rec^2+b_g^2)*B0, so beta should use that same field (it is then about 9 times larger for B1 and 2 times larger for B2a and B7). Please fix this and update the affected numbers in SOLUTION.md; in our rerun, rescaling only these betas changed r_TS from 1.82 to 1.62 (B1) and from 1.66 to 1.43 (B7a), the TS-disruption drop from 40.0% to 34.4%, and the CS+TS boost from 5195x to 4354x.

### Fix Applied in `verify.py` (`solve_m3z_fp`)

- Replaced the bottle-field plasma betas (`beta_th_tot = (P_th + P_ion) / u_Bb`, `beta_nth = P_nth / u_Bb`, previously clipped at `2.0`) passed to `solve_zone2_rh_shock` with the exact upstream transverse-field plasma betas referenced to the same magnetic field $B_{\perp,1} = \sqrt{b_{\rm rec}^2 + b_g^2}\,B_0$ that defines $M_A^{\rm eff} = \sqrt{\alpha_{\rm fh}} / \sqrt{b_{\rm rec}^2 + b_g^2}$:
  ```python
  u_B_ts = (C['b_rec_out']**2 + b_g**2) * u_B0
  beta_th_ts = (P_th + P_ion) / u_B_ts
  beta_nt_ts = P_nth / u_B_ts
  z2 = solve_zone2_rh_shock(M_A_eff, beta_th=beta_th_ts,
                            beta_nt=beta_nt_ts, gamma_nt=gamma_nt)
  ```
  (The unphysical `2.0` upper clamp on `beta_th_ts` and `beta_nt_ts` was also removed so that `solve_zone2_rh_shock` quenches naturally to $r_{\rm TS} = 1$ whenever $M_f \le 1$; all peak-time benchmark observables are unaffected by removing the clamp, while late-time high-$\beta$ shock quenching is handled cleanly.)
- Rescaling factors $u_{Bb}/u_{B,\rm TS} = B_b^2 / [(b_{\rm rec}^2 + b_g^2)B_0^2]$: **$9.30\times$** for `B1`, **$2.04\times$** for `B2a`/`B2b`, **$1.94\times$** for `B3`, **$1.05\times$** for `B4`, **$1.49\times$** for `B5`, **$0.85\times$** for `B6`, **$2.14\times$** for `B7a`, and **$1.88\times$** for `B8`.
- Added an explicit regression test in `verify.py` Section 3 verifying that `solve_m3z_fp`'s initial step matches a direct call to `solve_zone2_rh_shock` using $u_{B,\rm TS} = (b_{\rm rec}^2 + b_g^2)\,u_{B0}$, and asserting peak $r_{\rm TS}$ for `B1` ($1.62$) and `B7a` ($1.43$).
- Audited all other calls to `solve_zone2_rh_shock` and `ts_guide_field_threshold` in `verify.py` (Sections 2A–2C): all standalone Rankine–Hugoniot tests already define $\beta_1$ directly in the upstream shock frame consistently with $M_A^{\rm eff}$.

### Complete Table of Old vs. New Numbers (`SOLUTION.md`, `README.md`, and `verify.py`)

All four numbers highlighted in the reviewer's rerun match to the last printed digit (`r_TS`: `1.82 -> 1.62` for B1, `1.66 -> 1.43` for B7a; TS-disruption drop: `40.0% -> 34.4%`; CS+TS boost: `5195x -> 4354x`), and every other affected benchmark, phase-map, ablation, sensitivity-audit, Bethe–Heitler, and convergence number has been updated identically across `SOLUTION.md` and `README.md`:

| Quantity / Benchmark | Old (Round 1, $B_b$-beta) | New (Round 2, $B_{\perp,1}$-beta) |
|---|---:|---:|
| **`B1` SOL2017 Early** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.82$ / $2.86\%$ / $12.2\%$ / $5.69$ / $9.19$ / $7.5\times 10^{-16}$ | **$1.62$** / $2.70\%$ / $11.5\%$ / $5.93$ / $9.54$ / $6.0\times 10^{-16}$ |
| **`B2a` SOL2017 Dense** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.70$ / $12.64\%$ / $38.2\%$ / $3.96$ / $8.02$ / $5.3\times 10^{-16}$ | **$1.57$** / $12.31\%$ / $37.3\%$ / $4.05$ / $8.23$ / $1.1\times 10^{-15}$ |
| **`B2b` SOL2017 Cavity** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.74$ / $20.00\%$ / $61.3\%$ / $2.35$ / $5.96$ / $5.1\times 10^{-16}$ | **$1.64$** / $19.84\%$ / $60.7\%$ / $2.39$ / $6.08$ / $5.5\times 10^{-16}$ |
| **`B3` SOL2012-07-19** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.73$ / $15.82\%$ / $49.7\%$ / $3.10$ / $7.12$ / $5.6\times 10^{-16}$ | **$1.54$** / $15.66\%$ / $48.9\%$ / $3.19$ / $7.33$ / $8.2\times 10^{-16}$ |
| **`B4` 2007-12-31** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.55$ / $8.91\%$ / $31.1\%$ / $4.28$ / $9.85$ / $5.6\times 10^{-16}$ | **$1.53$** / $8.90\%$ / $31.0\%$ / $4.29$ / $9.87$ / $6.4\times 10^{-16}$ |
| **`B5` SOL2022-10-02** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.61$ / $30.76\%$ / $67.9\%$ / $2.87$ / $6.26$ / $1.4\times 10^{-15}$ | **$1.47$** / $30.45\%$ / $67.2\%$ / $2.93$ / $6.40$ / $2.1\times 10^{-15}$ |
| **`B6` High $b_g=0.75$** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.05$ / $0.88\%$ / $4.2\%$ / $10.04$ / $19.80$ / $1.7\times 10^{-15}$ | **$1.06$** / $0.90\%$ / $4.3\%$ / $9.94$ / $19.52$ / $2.3\times 10^{-15}$ |
| **`B7a` Chen+2015 TS On** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.66$ / $6.45\%$ / $22.9\%$ / $4.99$ / $8.03$ / $1.2\times 10^{-15}$ | **$1.43$** / $5.89\%$ / $21.1\%$ / $5.33$ / $8.56$ / $1.5\times 10^{-15}$ |
| **`B7b` Chen+2015 TS Off** (unchanged; TS disabled) | $1.00$ / $3.87\%$ / $14.5\%$ / $7.39$ / $14.26$ / $2.2\times 10^{-15}$ | $1.00$ / $3.87\%$ / $14.5\%$ / $7.39$ / $14.26$ / $2.2\times 10^{-15}$ |
| **`B8` Ren+2026 Turb** ($r_{\rm TS}$ / $n_{\rm nth}$ / $u_{\rm nth}/u_e$ / $\delta'_1$ / $\delta'_2$ / $|\Delta U/U|$) | $1.65$ / $9.96\%$ / $31.0\%$ / $4.82$ / $10.61$ / $1.0\times 10^{-15}$ | **$1.50$** / $9.94\%$ / $31.0\%$ / $4.84$ / $10.65$ / $5.1\times 10^{-16}$ |
| **Max global energy error $|\Delta U/U|$ across `B1`–`B8`** | $\le 2.2\times 10^{-15}$ | $\le 2.3\times 10^{-15}$ |
| **Guide-field suppression (`B2a`/`B6`)** | $14.3\times$ | **$13.7\times$** |
| **Chen+2015 TS-disruption drop (`B7a`$\to$`B7b`)** | $-40.0\%$ ($\delta'_1: 4.99\to 7.39$, $\delta_{\rm flux}: 4.49\to 6.89$) | **$-34.4\%$** ($\delta'_1: 5.33\to 7.39$, $\delta_{\rm flux}: 4.83\to 6.89$) |
| **Li+2025 CS+TS synergy (>50 keV boost)** | $5195.0\times$ (TS: $7.15\times 10^{-9}$, CS+TS: $3.71\times 10^{-5}$) | **$4354.5\times$** (TS: $4.32\times 10^{-9}$, CS+TS: $1.88\times 10^{-5}$) |
| **Ren+2026 CS/(Frag+ALT) share (`B8`)** | $38.3\%$ | **$38.4\%$** |
| **Seo+2026 NT-pressure feedback (`B5`)** | $E_{\rm NT}/E_B: 15.8\%\to 6.6\%$, $\delta'_1: 1.81\to 2.87$ | $E_{\rm NT}/E_B: 15.3\%\to 6.5\%$, $\delta'_1: 1.85\to 2.93$ |
| **Triple-coincidence sweep (mod / strong trap)** | $2.3\to 20.0\%$ / $6.6, 33.1, 43.8, 50.8, 55.8\%$ ($\Xi: 0.05\to 6.17$) | $2.2\to 19.8\%$ / $6.2, 32.6, 43.5, 50.7, 55.8\%$ ($\Xi: 0.05\to 6.07$) |
| **4D phase diagram: Coherent TS** | CS $32.3\%$, Z2 $26.8\%$ (TS $25.0\%$), Z3 $40.9\%$, $n_{\rm nth}=10.46\%, \delta'_1=3.60$ | CS $33.9\%$, Z2 $23.0\%$ (TS $21.0\%$), Z3 $43.1\%$, $n_{\rm nth}=9.88\%, \delta'_1=3.78$ |
| **4D phase diagram: CS+Frag / ALT+Turb / High-$b_g$** | $0.56\%$ ($\delta'_1=8.47$) / $29.46\%$ ($2.54$) / $0.96\%$ ($9.40$) | $0.56\%$ ($\delta'_1=8.51$) / $28.89\%$ ($2.61$) / $0.99\%$ ($9.23$) |
| **$\pm 30\%$ OAT sensitivity ranges** | `B2a` $n_{\rm nth}\in[8.1,16.7]\%$, $\delta'_1\in[3.59,4.51]$, quench $[10.9,19.4]\times$, TS drop $[27.3,52.8]\%$, synergy $[387,52418]\times$, `S3` $\delta'_2\in[12.40,14.52]$ ($\delta'_1=3.17$) | `B2a` $n_{\rm nth}\in[7.8,16.3]\%$, $\delta'_1\in[3.68,4.62]$, quench $[10.5,18.6]\times$, TS drop $[23.6,46.8]\%$, synergy $[323,46066]\times$, `S3` $\delta'_2\in[12.82,14.73]$ ($\delta'_1=3.27$) |
| **Chen+2020 0D ablation `n(>300 keV)` full** | $1.56\times 10^4\text{ cm}^{-3}$ | $1.08\times 10^4\text{ cm}^{-3}$ |
| **Scattering sensitivity `S0`–`S3` (Sec. 5C)** | $n_{\rm nth}=23.9\text{--}28.5\%$, $\delta'_2=4.47\text{--}13.52$, HXR $6.4\text{--}13.7\times$ ($R_{\rm HXR}=0.189\text{--}0.271$) | $n_{\rm nth}=23.5\text{--}28.3\%$, $\delta'_2=4.62\text{--}13.81$, HXR $6.5\text{--}13.7\times$ ($R_{\rm HXR}=0.205\text{--}0.290$) |
| **Grid/timestep convergence (`t=15 s`, Sec. 6B)** | $22.034\to 20.111\to 20.061\%$ ($0.25\%$ fine / $9.59\%$ coarse), $\delta'_1: 2.649\to 2.665$, $|\Delta U/U|\le 7.61\times 10^{-16}$ | $21.614\to 19.660\to 19.608\%$ ($0.27\%$ fine / $9.96\%$ coarse), $\delta'_1: 2.741\to 2.757$, $|\Delta U/U|\le 9.88\times 10^{-16}$ |

*(All zero-free-parameter results in Section 1 [2D PDE vs. 4-term $\tau_{\rm esc}$ and MK01/EP18], Sections 2A–2D [standalone RH shock conservation, $b_{g,\rm crit} = 0.779194$, relativistic Jacobian, calibrated Zone 1 CS], Section 4 [SOL2017-09-10 algebraic bounds], Sections 5A–5B [1D transport/delay-inversion bounds and flux-index shift], and Section 6A [pure-Coulomb Maxwell–Jüttner equilibrium] are independent of `solve_m3z_fp`'s shock beta and remain unchanged.)*

---

## Request 2

> **Verbatim reviewer request:**
> 2. The 'Earlier submissions this builds on' field of the issue text still gives the old b_g,crit formula and lists HXR/microwave localization among the things the model adds; please bring that field in line with the revised SOLUTION.md.

### Fix Applied Across Public Issue Fields & `README.md`

- Inspected the live snapshot of GitHub Issue #11589 (`github_issue_11589.md`) and the linked materials `README.md` line by line.
- Found and eliminated **every** remaining piece of stale Round-0 / truncated text:
  1. **`### Earlier submissions this builds on`:** Removed the old erroneous $b_{g,\rm crit} = \sqrt{\alpha_{\rm fh} - b_{\rm rec}^2 - \frac{\gamma}{2}\beta_1}$ formula, removed HXR/microwave localization from what the model adds (explicitly stating that 0D-in-space modeling cannot predict 3D spatial electron localization and instead provides cap-free 1D/0D transport and delay-inversion bounds), updated all Round-2 numbers (`B7` TS-disruption drop `34.4%`, `B8` `38.4%`, `B1` $\delta'_1 = 5.93$, $|\Delta U/U| \le 2.3\times 10^{-15}$), added direct comparison vs. Malyshkin & Kulsrud (2001) and Effenberger & Petrosian (2018), and restored the untruncated text.
  2. **Issue Title, `### Which open part does this address?`, `### Result`, and `### Sources used`:** Synchronized all four fields with revised `SOLUTION.md`, fixing mid-sentence truncations in the live issue body, updating all Round-2 numbers in `### Result`, and correcting the stale Round-0 author misattributions (`Ren, Y.` $\to$ `Ren, Z.`, `Nakamura, T. K. M.` $\to$ `Nakamura, R.`) plus missing references (Malyshkin & Kulsrud 2001; Effenberger & Petrosian 2018; Chang & Cooper 1970) in `### Sources used`.
  3. **`README.md`:** Generated `README.md` as a byte-synchronized copy of the revised Round-2 `SOLUTION.md` (with `# PC-757: ...` heading), replacing the stale Round-0 `README.md` previously in the linked materials repository.

---

## Updated Public Text (GitHub Issue Fields & README.md)

The following fields are ready to replace the corresponding fields in GitHub Issue #11589 verbatim (zero stale Round-0 or Round-1 text, zero truncation), synchronized with `SOLUTION.md` and `README.md`.

### Updated Issue Title

```text
[PC-757] Solution: Parabolic magnetic-bottle escape time (PDE-verified), termination-shock quenching closure, and calibrated three-zone Fokker-Planck flare model
```

### Updated `### Which open part does this address?`

Problem PC-000757 asks for a multiscale physical theory determining, as a function of flare magnetic geometry, the relative roles of the reconnecting current sheet, fragmented outflows / termination shocks, and above-the-looptop magnetic bottle/cusp—together with acceleration and turbulent pitch-angle scattering—in reproducing coronal HXR/microwave localization, nonthermal spectra, and bulk-energization efficiency on impulsive timescales.

As documented across recent literature through 2026, four coupled theoretical gaps remain open:
1. **Continuous magnetic-bottle transport beyond step-mirror approximations:** Classic escape-time interpolations (Malyshkin & Kulsrud 2001; Effenberger & Petrosian 2018, `arXiv:1808.07308`) model a uniform-field box with discontinuous boundary mirrors and omit the $\mathcal{O}(\sqrt{\hat{\lambda}})$ loss-cone separatrix boundary layer, causing $71\text{--}198\%$ errors in a continuously converging parabolic coronal bottle.
2. **Macroscale CS reconnection models (`kglobal`):** Arnold et al. (2021) and Yin et al. (2024, 2025, 2026) quantify guide-field Fermi suppression inside the current sheet, but omit termination-shock quenching, magnetic-bottle mirror trapping, Coulomb collisions, anomalous scattering, and footpoint precipitation.
3. **3D MHD + Parker transport and 2.5D MHD–SDE models:** Kong et al. (2019, 2022a,b), Li et al. (2022, 2025), Chen et al. (2024), Ren et al. (2026), and Seo et al. (2026) resolve spatial MHD geometry (CS, TS, turbulent compressions, SADs), but either fix $b_g = 0$ (or a single value), omit the magnetic-mirror loss cone (isotropic PTE) and Coulomb collisions, or use parametric nonthermal injection $R_i$ without return-current quasi-neutrality closure.
4. **Reconciling microwave vs HXR bulk-energization diagnostics:** No closed algebraic closure reconciles Fleishman et al. (2022)'s near-$100\%$ EOVSA bulk-energization inference on SOL2017-09-10 ROI-1 with Kontar et al. (2023)'s $100\times$ lower RHESSI+AIA HXR limit while accounting for HXR-verified bulk energization in 2007 Dec 31 (Krucker et al. 2010; Oka et al. 2013) and SOL2012-07-19 (Krucker & Battaglia 2014).

This work addresses these gaps at two explicitly distinguished levels:
- **Independently derived and verified laws (zero free parameters):** (i) the four-term parabolic-bottle escape time including the Wiener–Hopf separatrix boundary layer, verified against a 2nd-order 2D $(s, \mu)$ focused-transport PDE and benchmarked against Malyshkin & Kulsrud (2001) and Effenberger & Petrosian (2018); (ii) the perpendicular Rankine–Hugoniot termination-shock jump with nonthermal pressure, corrected guide-field quenching threshold $b_{g,\rm crit}$, and relativistic spectral Jacobian break; (iii) the discrete energy/particle-conserving Chang–Cooper Fokker–Planck formulation; (iv) the broken-spectrum microwave extrapolation bias and two-component cavity-envelope algebraic bounds for SOL2017-09-10; and (v) the trapping-law flux-index shift and 1D advection-diffusion / transport-inversion bounds.
- **Calibrated reduced three-zone closure (`M3Z-FP`):** A spatially lumped, energy-conserving momentum-space PDE coupling all three zones via 13 documented dimensionless constants and per-event flare inputs, evaluated through calibrated consistency checks and $\pm 30\%$ sensitivity audits.

It remains a **partial result** relative to the full problem because it replaces 3D MHD + kinetic wave-generation physics across the full coronal scale separation ($\sim 10^8$) with reduced zone-coupling closures and calibrated parameters, and because 0D-in-space modeling cannot determine 3D spatial electron contrasts (Chen et al. 2020), open-flux escape fractions (Chen et al. 2024), or spatially varying turbulence mean free paths along flare loop legs (Fleishman et al. 2026).

### Updated `### Earlier submissions this builds on`

None (no prior OpenRSI Physics Commons submission exists for PC-757; Issue #11589 is the first submission for PC-757 and this revision updates it directly). Relation to prior published literature:

- **Versus Malyshkin & Kulsrud (2001) and Effenberger & Petrosian (2018, `arXiv:1808.07308`):** Malyshkin & Kulsrud (2001, Eq. 6) and Effenberger & Petrosian (2018, Eq. 2) established the three-term U-shaped escape-time interpolation for uniform-field step-mirror boxes in the large-$R_M$ limit (omitting continuous mirror forces and imposing $f=0$ at the loss cone). When applied directly to a continuously converging moderate-$R_M$ parabolic coronal bottle ($R_M = 1.5\text{--}12$, $\hat{\lambda} \in [0.05, 200]$), those box-mirror interpolations incur maximum relative errors of $119.3\text{--}198.3\%$ (MK01) and $71.1\text{--}170.5\%$ (EP18) against the steady-source 2D $(s, \mu)$ focused-transport PDE—and a three-term parabolic ablation omitting the Wiener–Hopf term still incurs $22.4\text{--}36.9\%$—whereas our derived four-term parabolic formula reduces the error to $4.6\text{--}10.9\%$ with zero free parameters and confirms the derived $\mathcal{O}(\sqrt{\hat{\lambda}})$ Wiener–Hopf coefficient $\mathcal{B}_{\rm para}(R_M)$ to $2\text{--}6\%$ at $\hat{\lambda} = 800$.
- **Versus `kglobal` CS reconnection models (Arnold et al. 2021; Yin et al. 2024, 2025, 2026):** Our calibrated Zone 1 closure reproduces Yin et al. (2024) Tables 2–3 across $b_g = 0.25\text{--}0.75$ using the Arnold et al. (2021) curvature scaling, while our Zone 2 Rankine–Hugoniot analysis adds the closed-form guide-field termination-shock quenching threshold $b_{g,\rm crit} = \sqrt{\frac{\alpha_{\rm fh}}{1 + \frac{\gamma}{2}\beta_1} - b_{\rm rec}^2}$ ($= \sqrt{17/28} = 0.779194$ at $\alpha_{\rm fh}=1, b_{\rm rec}=0.50, \beta_1=0.20, \gamma=5/3$, with $\beta_1$ evaluated self-consistently against the upstream transverse magnetic pressure $(b_{\rm rec}^2 + b_g^2)B_0^2/(8\pi)$) and couples CS outflows into mirror-trapped Zone 3 transport with warm-target Coulomb collisions and return-current quasi-neutrality.
- **Versus 3D MHD + test-particle PTE and 2.5D MHD–SDE models (Li et al. 2025; Ren et al. 2026; Seo et al. 2026):** Li et al. (2025) and Ren et al. (2026) resolve 3D turbulent compression structures without kinetic pressure feedback, Coulomb collisions, or mirror loss cones; Seo et al. (2026) include isotropic $P_{\rm NT}$ backreaction at $b_g = 0$ with parametric injection $R_i$ and no collisions or mirror trapping. Our Rankine–Hugoniot closure analytically explains nonthermal-pressure shock softening ($r_{\rm TS}: 2.087 \to 1.611$) and arbitrary guide-field quenching, while our calibrated `M3Z-FP` solver achieves machine-precision global energy conservation ($|\Delta U/U| \le 2.3\times 10^{-15}$) across warm-target collisions and return-current replenishment. Conversely, 3D MHD models resolve spatial electron localization directly, whereas our spatially lumped 0D closure cannot predict $>100\times$ Y/X contrasts (Chen et al. 2020), 3D open-flux escape fractions (Chen et al. 2024), or spatially heterogeneous leg turbulence (Fleishman et al. 2026) (providing cap-free 1D/0D transport and delay-inversion bounds instead), and shows moderate residual offsets (`B8` CS/(Frag+ALT) $= 38.4\%$ vs Ren et al. 2026's $21\%$; `B7` TS drop $34.4\%$ vs Chen et al. 2015's $62\%$; `B1` $\delta'_1 = 5.93$ vs Chen et al. 2021's $3.6$).
- **Versus SOL2017-09-10 bulk-energization interpretations (Fleishman et al. 2022 vs Kontar et al. 2023):** Rather than treating EOVSA and RHESSI+AIA as contradictory, our algebraic compatibility bounds show that uniform $n_{\rm nth}(>20\text{ keV}) \sim 10^{10}\text{ cm}^{-3}$ violates Kontar et al. (2023)'s thin-target limit by $\sim 80\times$, whereas a broken spectrum ($\delta'_1 = 3.42 \to \delta'_2 = 5.5$ above $E_b = 158\text{ keV}$, giving $39.7\times$ single-PL extrapolation bias) combined with a $70\%$ bulk-energized underdense ALT cavity ($f_V = 0.15\text{--}0.30$, $n_{\rm cav} = (2.39\text{--}3.38)\times 10^9\text{ cm}^{-3}$) inside a dense AIA envelope ($1.08\text{--}1.19\times 10^{10}\text{ cm}^{-3}$) simultaneously satisfies RHESSI, AIA, EOVSA, and magnetic confinement ($\beta_{\rm nth} = 0.019\text{--}0.027 \ll 1$).

### Updated `### Result`

We separate this work into **(A) independently derived and numerically verified analytical/PDE results (zero free parameters)** and **(B) calibrated consistency checks of a reduced three-zone coupled relativistic Fokker–Planck closure (`M3Z-FP`)** linking the reconnecting current sheet (CS), fragmented outflow / termination shock (TS), and above-the-looptop (ALT) magnetic bottle as functions of flare magnetic geometry ($b_g \equiv B_g/B_0$, $\beta$, $R_M \equiv B_{\rm leg}/B_b$, $L_b$, $M_{\rm rec}$, $f_{\rm turb}$, and scattering mean free path $\lambda_{\rm mfp}(p) = \lambda_0 (p/p_{30})^{\alpha_\lambda}$). All numerical checks are reproduced by `verify.py`:

#### A. Independently Derived & Verified Analytical / PDE Results

1. **Zero-free-parameter four-term parabolic magnetic-bottle escape time verified against a 2nd-order 2D $(s, \mu)$ focused-transport PDE (extending Malyshkin & Kulsrud 2001 and Effenberger & Petrosian 2018):** For a continuously converging parabolic magnetic bottle $B(s) = B_b[1 + (R_M - 1)(s/L_b)^2]$ with isotropic pitch-angle diffusion $D_{\mu\mu} = \frac{v}{2\lambda_{\rm mfp}}(1-\mu^2)$, asymptotic analysis yields four parameter-free terms:
   - bounce-averaged weak-diffusion bulk factor $\mathcal{W}_{\rm para}(R_M) = \frac{\pi}{2\arctan\sqrt{R_M-1}}[\ln R_M - 2(1 - R_M^{-1/2})]$ ($\mathcal{O}(\hat{\lambda})$),
   - **Wiener–Hopf loss-cone separatrix boundary-layer factor** $\mathcal{B}_{\rm para}(R_M) = \frac{-\zeta(1/2)\,\pi}{\sqrt{2}\arctan\sqrt{R_M-1}}\frac{\sqrt{R_M}}{(R_M-1)^{1/4}}(1 - R_M^{-1/2})^{3/2}$ ($\mathcal{O}(\hat{\lambda}^{1/2})$),
   - Marshak throat residence $2 R_M I_{\rm vol}(R_M)$ ($\mathcal{O}(1)$), and
   - converging-tube Chapman–Enskog spatial diffusion factor $3\mathcal{G}_{\rm mir}(R_M)$ ($\mathcal{O}(\hat{\lambda}^{-1})$),
   where $\hat{\lambda} \equiv \lambda_{\rm mfp}/L_b$. Directly tested against a 2nd-order discrete-Liouville 2D $(s,\mu)$ focused-transport PDE across $3.6$ decades in $\hat{\lambda} \in [0.05, 200]$ and $R_M \in \{1.5, 3.0, 6.0, 12.0\}$, the four-term formula exhibits a U-shaped minimum at $\hat{\lambda}_*(R_M) = 2.00, 1.36, 1.26, 1.28$, agrees to $\le 0.3\%$ at $\hat{\lambda}=0.05$, $\le 4.5\%$ at $\hat{\lambda}=50$, $\le 1.5\%$ at $\hat{\lambda}=200$, and $\le 10.9\%$ everywhere ($4.6\%, 10.9\%, 10.8\%, 9.4\%$ max relative error). Direct asymptotic extraction at $\hat{\lambda} = 800$ confirms the $\mathcal{O}(\sqrt{\hat{\lambda}})$ coefficient $\mathcal{B}_{\rm para}(R_M)$ to $2\text{--}6\%$ ($B_{\rm eff}/\mathcal{B}_{\rm para} = 1.021, 0.967, 0.943$ for $R_M = 1.5, 3.0, 6.0$). Compared on the same parabolic bottle, omitting $\mathcal{B}_{\rm para}$ raises the max error to $22.4\text{--}36.9\%$, while the uniform-box step-mirror three-term interpolations of Malyshkin & Kulsrud (2001, Eq. 6) and Effenberger & Petrosian (2018, `arXiv:1808.07308`, Eq. 2) incur max errors of $119.3\text{--}198.3\%$ and $71.1\text{--}170.5\%$, respectively.

2. **Perpendicular magnetized Rankine–Hugoniot termination-shock closure, corrected guide-field quenching threshold $b_{g,\rm crit}$, and relativistic Jacobian break:** From the perpendicular fast-mode shock condition $M_f = M_A^{\rm eff}/\sqrt{1 + \frac{\gamma}{2}\beta_1} > 1$ with $M_A^{\rm eff} = \sqrt{\alpha_{\rm fh}}/\sqrt{b_{\rm rec}^2 + b_g^2}$ and upstream plasma beta $\beta_1 = \beta_{\rm th} + \beta_{\rm nt}$ referenced to $B_{\perp,1} = \sqrt{b_{\rm rec}^2 + b_g^2}\,B_0$, the shock-existence threshold is
   $$b_{g,\rm crit} = \sqrt{\frac{\alpha_{\rm fh}}{1 + \frac{\gamma}{2}\beta_1} - b_{\rm rec}^2}.$$
   For $\alpha_{\rm fh}=1.0$, $b_{\rm rec}=0.50$, $\beta_1=0.20$, $\gamma=5/3$, this gives $b_{g,\rm crit} = \sqrt{17/28} = 0.779194$ ($\approx 0.779$). Verified directly against the Rankine–Hugoniot shock solver (conserving mass, momentum, magnetic flux, and energy flux to $< 10^{-14}$), the shock remains compressive below threshold ($r_{\rm TS} = 1.00147 > 1$ at $b_g = 0.778$; $r_{\rm TS} = 1.000123$ at $b_{g,\rm crit} - 10^{-4}$) and quenches cleanly to $r_{\rm TS} = 1$ at and above $b_{g,\rm crit}$ (likewise verified for $\alpha_{\rm fh}=0.90, \beta_{\rm th}=0.15, \beta_{\rm nt}=0.10, \gamma_{\rm nt}=4/3$, where $b_{g,\rm crit} = 0.710806$). The same Rankine–Hugoniot quadratic yields $r_{\rm TS} = 1.606$ at Chen et al. (2015)'s $M_A = 1.5, \beta = 0.02$ (obs $\sim 1.7$), nonthermal-pressure shock softening ($r_{\rm TS}: 2.087 \to 1.611$, $\delta'_{\rm NR}: 2.38 \to 3.45$ as $\beta_{\rm nt}: 0 \to 1.0$), and a closed-form relativistic Jacobian slope $\delta'_{\rm eff}(E)$ steepening from $3.52$ ($30\text{ keV}$) to $4.79$ ($1.5\text{ MeV}$) and $5.95$ ultrarelativistically for $q = 7.95$ (verified to $< 10^{-8}$).

3. **SOL2017-09-10 algebraic reconciliation bounds (Fleishman et al. 2022 vs Kontar et al. 2023) and trapping-law spectral-shift / transport diagnostics:**
   - *Microwave–HXR compatibility:* Combining single-power-law microwave extrapolation bias from a broken spectrum ($\delta'_1 = 3.42 \to \delta'_2 = 5.5$ above $E_b = 158\text{ keV}$ gives a $39.7\times$ overestimate of $n_{\rm nth}(>20\text{ keV})$, ranging from $15.9\times$ at $\delta'_2 = 5.0$ to $100.5\times$ at $\delta'_2 = 6.0$) with a two-component underdense cavity ($f_V = 0.15\text{--}0.30$, $n_{\rm cav} = (2.39\text{--}3.38)\times 10^9\text{ cm}^{-3}$, $70\%$ bulk energization) inside a dense SDO/AIA envelope ($n_{\rm env} = (1.08\text{--}1.19)\times 10^{10}\text{ cm}^{-3}$) algebraically satisfies Kontar et al. (2023)'s RHESSI bound ($f_V n_{\rm nth,cav} n_{\rm cav} \le 1.2\times 10^{18}\text{ cm}^{-6}$), AIA DEM, magnetic confinement ($\beta_{\rm nth} = 0.019\text{--}0.027 \ll 1$), and EOVSA's apparent $>20\text{ keV}$ density ($1.41\text{--}1.99\times 10^{10}\text{ cm}^{-3}$).
   - *Scattering-law sign reversal & honest spatial-localization bounds:* $\Delta\delta^{\rm flux}_{\rm LT-FP} = -d\ln R_{\rm trap}/d\ln E$ reverses sign between strong diffusion ($+0.11$ to $+0.48$) and weak-diffusion mirroring ($-0.13$ to $-0.84$) for $\alpha_\lambda \in \{1/3, 1, 2\}$. Without arbitrary caps, unstated geometric factors, or hardcoded trapping times: (i) Chen et al. (2020) pure residence-time ratio gives $18.7\times$ ($94.9\%$ in bottle; $13.0\times$ / $92.8\%$ at `B2a`), falling $\sim 5\text{--}8\times$ short of $>100\times$ and demonstrating the need for spatially resolved Zone 2–3 re-acceleration; (ii) Chen et al. (2024) 1D steady advection-diffusion gives $f_{\rm esc,up}(f_{\rm open}=1) = 12.50\%$ at $\lambda = 1.5\times 10^8\text{ cm}$ ($5.79\text{--}16.75\%$ over $\lambda = 6\times 10^7\text{--}2.5\times 10^8\text{ cm}$), requiring either external $f_{\rm open} = 0.0070\text{--}0.0707$ or $\lambda_{\rm mfp} \le 2.58\times 10^7\text{ cm}$ to reach $0.1\text{--}1\%$; (iii) Fleishman et al. (2026) evaluated with our own `tau_esc_bottle` gives $\tau_{\rm esc} = 0.51\text{--}1.37\text{ s}$ and kinematic contrast $3.7\text{--}10.0\times$, while inverting for the observed $15\text{--}30\text{ s}$ delays requires strong turbulent scattering $\lambda_{\rm mfp}(100\text{ keV}) = (2.33\text{--}4.69)\times 10^6\text{ cm}$ ($23\text{--}47\text{ km}$) or a longer loop path because Coulomb scattering ($\lambda_{\rm Coul} = 2.16\times 10^{11}\text{ cm} \implies \tau_{\rm esc} \le 6.20\text{ s}$) rules out the weak-diffusion branch.

#### B. Calibrated Three-Zone M3Z-FP Consistency Checks

4. **Energy- and particle-conserving coupled relativistic Chang–Cooper Fokker–Planck PDE (`M3Z-FP`) checked across 8 flare and simulation benchmarks (plus $\pm 30\%$ sensitivity audit):** Combining the verified bottle escape time and Rankine–Hugoniot shock jump (evaluated self-consistently with the upstream transverse-field plasma beta $\beta_{1,\rm TS} = (P_{\rm th} + P_{\rm ion} + P_{\rm nth})/[(b_{\rm rec}^2 + b_g^2)B_0^2/(8\pi)]$) with 13 fixed dimensionless coupling constants and explicitly tabulated per-event flare inputs, the solver maintains $|\Delta U/U| \le 2.3\times 10^{-15}$, $|\Delta n/n| < 10^{-11}$, $N \ge 0$, pure-Coulomb relativistic Maxwell–Jüttner equilibrium ($L_1$ error $2.19\times 10^{-4}$), and grid convergence ($0.27\%$ fine-grid shift). Across `B1`–`B8` with zero per-event constant overrides:
   - calibrated Zone 1 CS guide-field scaling vs Yin et al. (2024) Tables 2–3 ($b_g = 0.25, 0.50, 0.75$: $\delta' = 3.46, 4.84, 7.75$; $f_{\rm nth} = 16.1\%, 5.8\%, 0.7\%$) and full-PDE $13.7\times$ guide-field suppression (`B2a`/`B6`, vs Yin et al. 2024's $12.8\times$);
   - Chen et al. (2015) TS disruption (`B7a`$\to$`B7b`: $r_{\rm TS} = 1.43 \to 1.00$, $-34.4\%$ vs $-62\%$ drop, $\delta'_1: 5.33 \to 7.39$ / $\delta_{\rm flux}: 4.83 \to 6.89$ vs obs $\delta_{\rm thin}: 5.1 \to 6.7$);
   - Li et al. (2025) CS+TS synergy ($4354\times$ $>50\text{ keV}$ boost over TS-only at $T_0 = 16\text{ MK}$);
   - Seo et al. (2026) nonthermal-pressure backreaction (`B5`: $-47\%$ compression suppression, $E_{\rm NT}/E_B: 15.3\% \to 6.5\%$, $\delta'_1: 1.85 \to 2.93$);
   - Ren et al. (2026) turbulent outflow (`B8`: $\delta'_1 = 4.84$ vs $5.1\text{--}5.45$, CS/(Frag+ALT) $= 38.4\%$ vs $\sim 21\%$);
   - bulk-energization saturation and impulsive timescales (`B1`–`B8`: $t_{\rm pk} = 7\text{--}15\text{ s}$, $\tau_{\rm casc} = 1.8\text{--}5.7\text{ s}$; `B1` $r_{\rm TS} = 1.62$; triple-coincidence sweep reaching $50.7\text{--}55.8\%$ for $n_{\rm cav} \le 3\times 10^9\text{ cm}^{-3}$, $R_M = 4.5$, $\lambda_0 = 6\times 10^7\text{ cm}$); and
   - Bethe–Heitler coronal HXR enhancement ($6.5\text{--}13.7\times$ over free streaming across $\alpha_\lambda \in \{0, 1/3, 1, 2\}$, $n_{\rm nth}/n_{\rm tot} = 23.5\text{--}28.3\%$) and parametric weak-diffusion scattering inversion matching Mondal et al. (2024) ($R_{\rm trap} = 18.6 \to 59.5$, $\Delta\delta^{\rm flux}_{\rm LT-FP} = -0.84$ vs $-0.9 \pm 0.3$ for $\alpha_\lambda = 2, \lambda_0 = 4\times 10^{10}\text{ cm}, R_M = 4.5$).

### Updated `### Claim`

```text
partial result
```

### Updated `### Sources used`

Only sources directly opened and verified in this investigation are listed below:

1. Borissov, A., Kontar, E. P., Threlfall, J., & Neukirch, T. (2017), *A&A* 605, A73 — `arXiv:1709.00305`, <https://arxiv.org/abs/1709.00305>
2. Glesener, L., et al. (2023), *BAAS* 55, Issue 3, Whitepaper #129 — `arXiv:2306.05447`, <https://arxiv.org/abs/2306.05447>
3. Fleishman, G. D., Nita, G. M., Chen, B., Yu, S., & Gary, D. E. (2022), *Nature* 606, 674 — `doi:10.1038/s41586-022-04728-8`, `PMC9217745`, <https://pmc.ncbi.nlm.nih.gov/articles/PMC9217745/>
4. Ren, Z., Cheng, X., Wang, Y., & Ding, M. (2026) — `arXiv:2609.02151`, <https://arxiv.org/abs/2609.02151>
5. Nakamura, R., Burch, J. L., Birn, J., et al. (2025), *Space Science Reviews* 221, 17 — `doi:10.1007/s11214-025-01143-z`, `PMC11814039`, <https://pmc.ncbi.nlm.nih.gov/articles/PMC11814039/>
6. Malyshkin, L., & Kulsrud, R. (2001), *ApJ* 549, 402 — `astro-ph/0006073`, `doi:10.1086/319080`, <https://arxiv.org/abs/astro-ph/0006073>
7. Effenberger, F., & Petrosian, V. (2018), *ApJL* 868, L28 — `arXiv:1808.07308`, `doi:10.3847/2041-8213/aaedb3`, <https://arxiv.org/abs/1808.07308>
8. Chen, B., et al. (2020), *Nature Astronomy* 4, 1140 — `arXiv:2005.12757`, <https://arxiv.org/abs/2005.12757>
9. Chen, B., et al. (2021), *ApJL* 908, L55 — `arXiv:2102.05173`, <https://arxiv.org/abs/2102.05173>
10. Kontar, E. P., Emslie, A. G., Motorina, G. G., & Dennis, B. R. (2023), *ApJL* 947, L13 — `arXiv:2304.01088`, <https://arxiv.org/abs/2304.01088>
11. Chen, B., et al. (2024), *ApJ* 971, 85 — `arXiv:2406.00109`, <https://arxiv.org/abs/2406.00109>
12. Fleishman, G. D., Kaltman, T., & Yu, S. (2026) — `arXiv:2602.05024`, <https://arxiv.org/abs/2602.05024>
13. Krucker, S., et al. (2010), *ApJ* 714, 1108 — `doi:10.1088/0004-637X/714/2/1108`, <https://iopscience.iop.org/article/10.1088/0004-637X/714/2/1108>
14. Oka, M., Ishikawa, S., Saint-Hilaire, P., Krucker, S., & Lin, R. P. (2013), *ApJ* 764, 6 — `arXiv:1212.2579`, <https://arxiv.org/abs/1212.2579>
15. Krucker, S., & Battaglia, M. (2014), *ApJ* 780, 107 — `doi:10.1088/0004-637X/780/1/107`, <https://iopscience.iop.org/article/10.1088/0004-637X/780/1/107>
16. Chen, B., et al. (2015), *Science* 350, 1238 — `arXiv:1512.02237`, <https://arxiv.org/abs/1512.02237>
17. Kontar, E. P., Bian, N. H., Emslie, A. G., & Vilmer, N. (2014), *ApJ* 780, 176 — `arXiv:1312.0266`, <https://arxiv.org/abs/1312.0266>
18. Kontar, E. P., et al. (2017), *PRL* 118, 155101 — `arXiv:1703.02392`, <https://arxiv.org/abs/1703.02392>
19. Bian, N. H., Emslie, A. G., Horne, D., & Kontar, E. P. (2018), *ApJ* 852, 127 — `arXiv:1711.11388`, <https://arxiv.org/abs/1711.11388>
20. Mondal, S., Battaglia, A. F., Chen, B., & Yu, S. (2024), *ApJ* 966, 208 — `arXiv:2404.14268`, <https://arxiv.org/abs/2404.14268>
21. Petrosian, V., & Liu, S. (2004), *ApJ* 610, 550 — `astro-ph/0401585`, <https://arxiv.org/abs/astro-ph/0401585>
22. Arnold, H., et al. (2021), *PRL* 126, 135101 — `arXiv:2011.01147`, <https://arxiv.org/abs/2011.01147>
23. Kong, X., et al. (2019), *ApJL* 887, L37 — `arXiv:1911.08064`, <https://arxiv.org/abs/1911.08064>
24. Shen, C., et al. (2022), *Nature Astronomy* 6, 317 — `arXiv:2111.11407`, <https://arxiv.org/abs/2111.11407>
25. Kong, X., et al. (2022a), *ApJ* 933, 93 — `arXiv:2201.02293`, <https://arxiv.org/abs/2201.02293>
26. Kong, X., et al. (2022b), *ApJL* 941, L22 — `arXiv:2211.15333`, <https://arxiv.org/abs/2211.15333>
27. Li, X., Guo, F., Chen, B., Shen, C., & Glesener, L. (2022), *ApJ* 932, 92 — `arXiv:2205.04946`, <https://arxiv.org/abs/2205.04946>
28. Ma, H., Drake, J. F., & Swisdak, M. (2023), *ApJ* 954, 21 — `arXiv:2307.04769`, <https://arxiv.org/abs/2307.04769>
29. Yin, Z., Drake, J. F., & Swisdak, M. (2024), *ApJ* 974, 74 — `arXiv:2407.10933`, <https://arxiv.org/abs/2407.10933>
30. Yin, Z., Drake, J. F., & Swisdak, M. (2025), *ApJ* 995, 159 — `arXiv:2508.00119`, <https://arxiv.org/abs/2508.00119>
31. Yin, Z., Arnold, H., Drake, J. F., & Swisdak, M. (2026), *ApJL* 998, L12 — `arXiv:2512.13394`, <https://arxiv.org/abs/2512.13394>
32. Li, X., et al. (2025) — `arXiv:2508.12990`, <https://arxiv.org/abs/2508.12990>
33. Seo, J., Guo, F., Li, X., Chen, B., Shen, C., & Li, H. (2026), *ApJ* 997, 313 — `arXiv:2611.06763`, <https://arxiv.org/abs/2611.06763>
34. Chang, J. S., & Cooper, G. (1970), *J. Comput. Phys.* 6, 1–16 — `doi:10.1016/0021-9991(70)90001-X`
35. OpenRSI Physics Commons Issue #11589 (2026) — <https://github.com/OpenRSI-Foundation/physics-commons/issues/11589>

### Updated `README.md`

`README.md` has been synchronized byte-for-byte with the body of the revised Round-2 `SOLUTION.md` (lines 2–295) under the heading `# PC-757: Parabolic Magnetic-Bottle Escape Time, Termination-Shock Quenching Closure, and Calibrated Three-Zone Fokker–Planck Modeling of Solar Flare Electron Energization`, replacing the stale Round-0 `README.md` in the linked materials repository.
