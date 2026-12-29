# Revision Summary — PC-003147 (Response to Issue #11731 Review)

Every point raised in Reviewer Comment 2 on Issue `#11731` has been addressed across `SOLUTION.md` and `verify.py`, alongside a full direct audit of all source papers and vector figures.

---

## Reviewer Request 1 — Shear-factor derivation in Eq. (1) & Kumar (2021) $\hat{s}$ scan

> *1. Please correct the derivation of the shear factor in Eq. (1): with $k_x = \hat{s} k_y \theta_0$ and $d\theta_0/dt = \gamma_E/\hat{s}$, one gets $dk_x/dt = k_y \gamma_E$, so the magnetic shear cancels and a $(\gamma_E/\hat{s})^2$ radial-wavenumber enhancement does not follow. Please also withdraw or support the statement that the law captures the $1.78\times$ rise when $\hat{s}$ is doubled in the Kumar scans, since those scans have $\gamma_E = 0$, where Eq. (1) has no $\hat{s}$ dependence and `verify.py` only prints the ratio of the data.*

**Changes made:**
- **Corrected Eq. (1) and its derivation (`SOLUTION.md`, `Result`, `Which open part`, `Derivation §1`, `Comparison`; `verify.py [1A]–[1B]`):**
  - Removed the invalid $(\gamma_E/\hat{s})^2$ shear-enhancement factor everywhere.
  - Explicitly showed that $k_x(\theta,t) = \hat{s}k_y(\theta - \theta_0(t))$ and $d\theta_0/dt = \gamma_E/\hat{s}$ give $dk_x/dt = -k_y\gamma_E$, so **$\hat{s}$ cancels identically** in the flow-shear wavenumber drift $\Delta k_x = k_y\gamma_E\tau_c$.
  - Derived the corrected variance $\langle k_x^2 \rangle_{\rm eff} = k_{x,0}^2 + c_{\rm sh} k_y^2 (\gamma_E \tau_c)^2 = k_{x,0}^2(1 + \kappa_E\gamma_E^2)$ with $\kappa_E = c_{\rm sh}\tau_c^2 / (\hat{s}\theta_{\rm rms})^2$, noting that $\hat{s}\theta_{\rm rms} = k_{x,0}/k_y = O(1)$ stays finite at $\hat{s}=0.05$ due to parallel mode broadening ($\theta_{\rm rms} \sim 10\text{--}15\text{ rad}$), and wrote Eq. (1) cleanly as $Q_e^{\rm em} = (c_1 + c_2\gamma_E^2)(Q_e^{\rm es})^2 / (R/L_{Te})$.
  - Added an explicit scope caveat that Najlaoui (2025) only tests two shear values ($\gamma_E \in \{0, 0.05\}\,v_{\rm th}/R_0$) at fixed $\hat{s}=0.05$, so the dataset constrains the shear-boost magnitude ($1 + \kappa_E\gamma_E^2 = 1.65$ for GKW-es ALL 13) without uniquely isolating $\gamma_E^2$ from alternative $\gamma_E$ mechanisms (e.g., linear parity-symmetry breaking or $\mathbf{E}\times\mathbf{B}$ shear disruption of zonal flows, Sun et al. 2026).
  - Replaced the trivial `||S(2*s)||/||S(s)|| = 2.000000` check in `verify.py [1A]` with direct numerical verification that $dk_x/dt = -k_y\gamma_E$ is identical at $\hat{s}=0.05$ and $\hat{s}=0.10$ ($|\text{diff}| = 3.47\times 10^{-18}$) and that $\langle k_x^2 \rangle_{\rm eff}$ matches the analytic formula to $3.25\times 10^{-7}$.
- **Withdrew the unsupported Kumar (2021) $\hat{s}$-doubling claim (`SOLUTION.md`, `Result`, `Which open part`, `Derivation §1`, `Comparison`; `verify.py [1D]`):**
  - Old text: *"captures the $1.78\times$ rise in $Q_e^{\rm em}/(Q_e^{\rm es})^2$ upon doubling $\hat{s}: 0.05 \to 0.10$."*
  - New text & `verify.py [1D]`: Explicitly states that Kumar's scans have $\gamma_E = 0$, where Eq. (1) has **no $\hat{s}$ dependence** (predicting $Q_e^{\rm em}(\hat{s}=0.10) = 0.1700$ vs GKW $0.3034\text{ MW/m}^2$, i.e. **$-44.0\%$ error**). The observed $1.78\times$ empirical rise in $Q_e^{\rm em}/(Q_e^{\rm es})^2$ (`0.4868 -> 0.8688`) is reported solely as an unmodeled empirical $\hat{s}$ dependence of $c_1(\beta_e, \hat{s}, \nu_e)$ listed under remaining open parts.

---

## Reviewer Request 2 — Consistent single KBM formula, honest comparison vs `#8695`, and leave-that-case-out `GKW-QL` test

> *2. Please report the KBM errors for one stated formula throughout (`34.41/43.13%` is the unscaled form, while the conductive form used for `14.16/25.30%` gives `39.48/53.18%`), and state that on all 13 points `#8695`'s `27.57/39.31%` is lower than your TGLF-driven errors. Please also stop calling the `GKW-QL` test zero-retuning or out-of-sample, because `c1` is fitted on nonlinear results that include the same five cases; a leave-that-case-out fit would be a fair replacement (we get about `29.6%` conductive and `27.9%` unscaled).*

**Changes made:**
- **Single stated primary formula throughout (`SOLUTION.md`, `Result`, `Derivation §1`, `Verification`, `Comparison`; `verify.py [1B]`):**
  - Adopted the derived conductive form Eq. (1), $Q_e^{\rm em} = (c_1 + c_2\gamma_E^2)(Q_e^{\rm es})^2 / (R/L_{Te})$, as the **sole primary formula** across every subset and table:
    - GKW-es ALL 13 LOO: `14.16%` total / `25.30%` flutter (`12 no-C12`: `21.21% / 42.16%`; `12 Fig11-Apar`: `9.05% / 16.06%`).
    - Standalone TGLF-es ALL 13 LOO: **changed headline from mixed `34.41% / 43.13%` (unscaled) to consistent conductive `39.48% / 53.18%`** (`12 no-C12`: `39.41% / 59.60%`; `12 Fig11-Apar`: changed from mixed `21.57% / 14.35%` to consistent conductive `29.99% / 34.92%`).
  - Kept the unscaled variant $(c_1 + c_2\gamma_E^2)(Q_e^{\rm es})^2$ (`15.80%/28.24%` GKW-es ALL 13; `34.41%/43.13%` TGLF-es ALL 13; `41.89%/64.11%` TGLF-es `12 no-C12`) strictly segregated as a labeled companion sensitivity variant.
- **Explicit comparison vs earlier submission `#8695` (`Result`, `Verification`, `Comparison`; `verify.py [1B]`):**
  - Explicitly stated (and asserted in `verify.py`) that on all $N=13$ standalone TGLF-driven points, `#8695`'s 3-parameter closure `M4` (**`27.57%` total / `39.31%` flutter LOO**) achieves **lower** error than both our primary conductive Eq. (1) (`39.48% / 53.18%`) and unscaled companion (`34.41% / 43.13%`).
  - Narrowed the claimed advantage over `#8695` to where it genuinely holds: global convexity & stability with GKW $Q_e(\phi)$ (`14.16%/25.30%` vs `#8695` `M3-hybrid` `86.25%/154.14%` and `M2-hybrid` `22.56%/40.32%`), and lower error with fewer parameters on the $N=12$ standalone TGLF subset excluding high-leverage Case 12 (`39.41%/59.60%` [2p] vs `#8695` `M4` `44.93%/73.88%` [3p]).
- **Replaced "zero-retuning / out-of-sample" `GKW-QL` claim with leave-that-case-out CV (`Result`, `Verification`, `Comparison`; `verify.py [1C]`):**
  - Old text: *"Transferred with zero retuning to Najlaoui's 5 hybrid `GKW-QL` runs ($\gamma_E = 0$), it cuts total $Q_e$ RMS error from `50.50%` to `27.88%` (unscaled) / `28.78%` (conductive)."*
  - New text & `verify.py [1C]`: Removed "zero-retuning" and "out-of-sample" labels from the full-sample $c_1$ evaluation (explicitly noting those 5 cases were in the full $c_1$ fit). Replaced the headline metric with strict **leave-that-case-out CV** (fitting $c_1^{(-i)}$ on the remaining 6 nonlinear GKW $\gamma_E=0$ runs excluding test case $i$): **`50.50% -> 29.57%`** for primary conductive Eq. (1) and **`27.87%`** for the unscaled companion (matching the reviewer's `~29.6%` / `27.9%` check), alongside in-sample full-$c_1$ (`28.78%` / `27.88%`), TGLF-trained LTCO (`34.78%` / `33.23%`), and leave-all-5-out (`38.31%` / `37.26%`) diagnostics.

---

## Reviewer Request 3 — Narrow NSTX MTM $\gamma_E$ claim & report full cross-device $Q_{\rm NL}/\Pi_{\rm MTM}$ spread

> *3. Please narrow the MTM claims: the NSTX value comes from the one-constant curve `34/(1 + gamma_E/gamma_{E,c})` calibrated on the `gamma_E = 0.09` nonlinear flux, with no growth rates or $\theta_0$ average entering it, so it should be described that way. The cross-device agreement should quote the full spread, since even without the two outliers you discuss, $Q/\Pi$ in your own table ranges from `1227` (Doerk Fig. 6) to `3354` (MAST $\nu_e = 0.42$).*

**Changes made:**
- **Narrowed the NSTX $\gamma_E$ description (`Result`, `Which open part`, `Derivation §3.2`, `Verification`, `Comparison`; `verify.py [3D]`):**
  - Old text: *"$\theta_0$-averaging $\gamma_{\rm MTM}^2$ predicts Patel et al. (2024)'s NSTX $\gamma_E = 0.18\,c_s/a$ flux as `1.84 Q_gB` vs CGYRO `2.10 +/- 0.40 Q_gB` (`-0.64 sigma`)."*
  - New text & `verify.py [3D]`: Explicitly describes `1.84 Q_gB` (vs `2.10 +/- 0.40 Q_gB`, `-0.64 sigma`) as coming from the **one-constant empirical rational curve** $Q_e(\gamma_E) = 34/(1 + \gamma_E/\gamma_{E,c})$ calibrated directly on the $\gamma_E = 0.09\,c_s/a$ nonlinear flux (`3.5 Q_gB`, giving $\gamma_{E,c} = 0.01033\,c_s/a$), explicitly stating that **no linear growth rates and no $\theta_0$ average enter that calculation**, and moving a true linear-input $(k_y, \theta_0)$-averaged closure to remaining open parts.
- **Reported full cross-device $Q_{\rm NL}/\Pi_{\rm MTM}$ spread prominently (`Result`, `Which open part`, `Verification`, `Comparison`; `verify.py [3C]`):**
  - Old text highlighted selective pairs (*"agrees to `6.8%` between Doerk GENE (`1961`) and MAST $\hat{s}=0.70$ (`1827`), within `25%` at MAST $\nu_e=0.82$ (`1479`), and within `1.5x` at NSTX (`2961`)"*) while omitting Doerk Fig. 6 (`1227.0`) and MAST $\nu_e=0.42$ (`3354.5`).
  - New text & `verify.py [3C]`: Removed the "universal" framing and reported the **full spread** upfront:
    - Across the 6 core/ST cases (excluding MAST $r/a=0.6$ and JET pedestal): $Q_{\rm NL}/\Pi_{\rm MTM}$ spans **`1227.0` (Doerk Fig. 6) to `3354.5` (MAST $r/a=0.5, \nu_e=0.42$)** — a **`2.73x`** full spread (geometric mean `2003.1`), plus noting NSTX shifts to `7106.9` if $B_0$-beta `0.06` is used instead of CGYRO's $\beta_{e,\rm unit}=0.025$.
    - Across all 8 physical cases (including MAST $r/a=0.6$ at `261.8` and JET pedestal `ref` at `166.5`): $Q_{\rm NL}/\Pi_{\rm MTM}$ spans **`20.15x`** (`166.5` to `3354.5`).
    - For companion $\Pi_{\rm MTM}^{(2)} = \Pi_{\rm MTM}/(R/L_{Te})$: **`2.54x`** (`4877.0` to `12368.6`) across the 7 physical cases excluding MAST $r/a=0.6$, **`13.68x`** (`904.2` to `12368.6`) across all 8 physical cases, and **`25.54x`** (`904.2` to `23094.9`) if artificial pure-EM `JET nopZAP` is included.

---

## Additional Direct-Audit Corrections Found During Revision

1. **Pillar 2 (STEP Fig. 10 vector color-flag audit, `SOLUTION.md` & `verify.py [2A]–[2C]`):** Direct vector inspection of `Figures/fig10.pdf` from Giacomin et al. (2025, `arXiv:2404.17453v2`) showed that two adjacent markers around $\Lambda \approx 1$ had swapped $\gamma_E$ flags in the previous `verify.py`: `(0.9217, 13.725)` is red ($\gamma_E > 0$) and `(1.0955, 62.239)` is black ($\gamma_E = 0$). Correcting these two flags changes:
   - Sheared subset ($\gamma_E > 0, N=5$): `Q0=15.62, alpha=2.082` $\to$ **`Q0=8.98, alpha=1.644 +/- 0.422`** (`-0.84 sigma` from $\alpha=2$).
   - Unsheared subset ($\gamma_E = 0, N=15$): `Q0=28.92, alpha=2.416` $\to$ **`Q0=31.46, alpha=2.379 +/- 0.358`**.
   - Fixed $\alpha = 2$ + streamer boost (2p): `Q0_sh=14.74, A_str^2=2.22 (A_str=1.49), IN R2=0.821 / 0.433 dex, LOO R2=0.782 / 0.478 dex` $\to$ **`Q0_sh=11.67, A_str^2=3.03 (A_str=1.74, t=2.17), IN R2=0.841 / 0.408 dex, LOO R2=0.812 / 0.444 dex`** (now outperforming Giacomin's 2p empirical fit `LOO R2=0.791 / 0.468 dex` on both in-sample and LOO metrics).
2. **Hamed (2025) Fig. 20 bar-label cross-check (`verify.py [3A]`):** Added verification using Hamed's printed 1-decimal bar labels (`3.3, 2.5, 3.5, 3.9, 4.8, 8.5 MW`) alongside pixel heights (`4.12%` vs `5.79%` zero-parameter `noZF` error; `85.9%` vs `82.4%` ZAP quenching).
3. **Bibliography / arXiv title audit (`SOLUTION.md`, `Sources`):** Explicitly documented both published journal titles and arXiv metadata titles for `arXiv:2207.09211v4` (Ajay et al. 2023) and `arXiv:2303.02379v3` (Giacomin et al. 2023), resolving the automated arXiv title-mismatch notice from Issue `#11731`, and added full verified author lists and Sun et al. (2026, `arXiv:2607.11784v2`).
