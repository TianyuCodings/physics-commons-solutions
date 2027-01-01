# Revision Summary for PC-005340 (Issue #12926)

This document summarizes every change made in `SOLUTION.md` and `verify.py` in direct response to the three review requests on GitHub issue `#12926`.

---

## Request 1: Withdraw Unanimity Overclaims and Report Exact Model Counts at Every $Z$

**Reviewer request:**
> Please correct the unanimity claims and report the model count at each Z: in your own tables only 6 to 20 models have all of the N = 182, 184 and 186 gaps for Z = 78–92 (23 are available from Z = 94), and the three-point sphericity check uses 7 to 16 models for Z = 80–90 (18 only from Z = 92), with octupole values for only BSkG3, BSkG4 and FRDM12, so "23/23" and "18/18" do not hold over the stated ranges.

**How addressed:**
- Removed all overbroad `"23/23"`, `"18/18"`, and `"100% unanimous"` claims over ranges where fewer models are defined (in `## Result`, `## Derivation` Sec. 4, `## Verification`, and `## Comparison with known results`).
- Added a full **per-$Z$ Model-Count and Structural Audit Table** (`## Derivation` Sec. 4; reproduced and asserted in `verify.py` Section `[5]`) reporting exact $k/n(Z)$ fractions at every even $Z = 76\text{–}120$:
  - **Three-gap local peak dominance ($\Delta_{2n}(184) > \Delta_{2n}(182), \Delta_{2n}(186)$):**
    - *Old:* `"100% local peak dominance ... across all 23 models for Z = 78–96"` / `"23/23 models"` over $Z = 80\text{–}94$.
    - *New:* Exact counts $2/2$ ($Z=76$), **$7/7$ ($78$), $6/6$ ($80$), $6/6$ ($82$), $10/10$ ($84$), $12/12$ ($86$), $15/15$ ($88$), $17/17$ ($90$), $20/20$ ($92$)** ($6\text{–}20$ models over $Z = 78\text{–}92$), reaching **$23/23$ only at $Z = 94\text{–}96$** (then $22/23$ at $98$, $21/23$ at $100\text{–}102$, $19/23$ at $104$). Also separately reports pairwise $184 > 182$ counts ($8/8$ at $76$ through $23/23$ at $92\text{–}98$).
  - **Ground-state sphericity ($|\beta_2(Z,184)| < 0.05$):**
    - *Old:* `"100% unanimous for Z = 78–102"` across 18 models.
    - *New:* Explicitly reports **$15/15$ at $Z = 78$** (`BSkG1`, `BSkG2`, `FRDM12` lack $Z = 78$ data) and **$18/18$ across $Z = 80\text{–}102$** ($11/12$ at $Z = 76$, $17/18$ at $Z = 104$).
  - **Three-point stencil sphericity across $(182, 184, 186)$:**
    - *Old:* `"18/18 models ... for Z = 80–94"`.
    - *New:* Explicitly reports **$4/5$ ($Z=78$), $7/7$ ($80$), $9/9$ ($82$), $13/13$ ($84$), $14/14$ ($86, 88$), $16/16$ ($90$)** ($7\text{–}16$ models over $Z = 80\text{–}90$), reaching **$18/18$ only at $Z = 92\text{–}94$** (then $16/18$ at $96$, $15/18$ at $98\text{–}100$, $12/18$ at $102$, $11/18$ at $104$).
  - **Octupole deformations ($\beta_3$):**
    - *Old:* Conflated into the 18-model sphericity statement.
    - *New:* Explicitly states in `## Result`, `## Derivation`, and `verify.py` that $\beta_3$ is available for **only 3 models** (`BSkG3`, `BSkG4`, `FRDM(2012)`), reporting exact counts $0/0$ ($Z=76$), $2/2$ ($Z=78$), $3/3$ ($Z=80\text{–}94$), $1/3$ ($Z=96$), $0/3$ ($Z=98\text{–}106$), $2/3$ ($Z=108$), $3/3$ ($Z=110\text{–}118$), $1/1$ ($Z=120$), and noting that the remaining 15 deformation-resolved models assume reflection symmetry.
  - **Pairing collapse & verified spherical calibration (`EC_sph,v`):** Reports exact pairing-collapse counts ($3/4$ at $76$, $5/6$ at $78$, $6/7$ at $80$, $8/8$ at $82\text{–}102$, $7/8$ at $104$) and updates `EC_sph` to strictly require tabulated $\beta_2$ data (`EC_sph,v`, reporting exact $n_{\rm S}(Z)$) rather than silently passing the 5 mass-only tables without $\beta_2$.

---

## Request 2: Restate Neutron-Rich Quenching as Model-Dependent with Slope Uncertainty, `WS4` Sensitivity, $Z=82$ Proton-Shell Confounding, and Exact `DRHBc` Kink Ratios

**Reviewer request:**
> Please restate the neutron-rich quenching as model-dependent, with an uncertainty on the slope: in the ten-model cohort six models change by 0.15 MeV or less from Z = 82 to 78 (D1M rises), removing WS4 alone cuts the calibrated drop from 0.59 to 0.28 MeV, and the turnover near the Z = 82 proton closure does not separate neutron excess from proton-shell effects; also correct the "2–3 times stronger" continuum kink, since DRHBc is only about 1.3–2.4 times the HO-basis values.

**How addressed:**
- **Restated quenching as model-dependent** throughout `## Result`, `## Derivation` Sec. 5, and `## Comparison with known results`, sharply distinguishing the **robust strengthening** in Regime I ($23/23$ models positive; `Cohort-10` $\alpha_{\rm I} = +0.0984 \pm 0.0376\text{ MeV/unit}$) from the **model-dependent, statistically uncertain quenching** in Regime II ($Z = 82 \to 78$).
- **Tabulated all 10 individual models in `Cohort-10`** (`## Derivation` Sec. 5; `verify.py` Section `[6]`):
  - Explicitly reports that **6/10 models change by $\le 0.15\text{ MeV}$** from $Z = 82$ to $Z = 78$ (`HFB-22`: $-0.060$, `BCPM`: $-0.076$, `UNEDF2`: $-0.121$, `HFB-24`: $-0.150$, `HFB-26`: $-0.150\text{ MeV}$) and **`D1M` rises by $+0.143\text{ MeV}$**, while only 4 models drop by $> 0.15\text{ MeV}$ (`DRHBc`: $-0.450$, `WS4`: $-0.988$, `BSkG3`: $-1.426$, `BSkG4`: $-1.502\text{ MeV}$).
  - Within-`Cohort-10` slope distribution: median $-0.0375\text{ MeV/unit}$ (IQR $[-0.2134, -0.0217]$), mean $-0.1195 \pm 0.1508\text{ MeV/unit}$.
- **Explicit uncertainty on the calibrated quenching slope** (linear-operator `WLS-EC` with conservative Kish $n_{\rm eff}$ on per-model slopes/drops, automatically propagating cross-$Z$ within-model covariance, plus `OLS-EC` and 7-family LOFO jackknife):
  - *Old:* Point estimate only (`-0.1466 MeV/unit` in `Cohort-10`, `-0.1246 MeV/unit` in `Cohort-8`).
  - *New:* `Cohort-10` calibrated slope **$-0.1466 \pm 0.1563\text{ MeV/unit}$** (predictive SE; mean regression SE $\pm 0.0721$; 7-family LOFO jackknife SE $\pm 0.1038$, range $[-0.2250, -0.0700]$; `OLS-EC`: $-0.1179 \pm 0.1749\text{ MeV/unit}$), drop $-0.586 \pm 0.625\text{ MeV}$ (within $1\sigma$ of zero in predictive uncertainty). `Cohort-8` ($Z = 82 \to 76$): $-0.1246 \pm 0.0852\text{ MeV/unit}$ (mean SE $\pm 0.0408$), drop $-0.753 \pm 0.532\text{ MeV}$.
- **Single-model `WS4` sensitivity:**
  - Explicitly reported and asserted in `verify.py` Section `[6]`: removing `WS4` alone cuts the calibrated `Cohort-10` $Z = 82 \to 78$ drop from **$0.59\text{ MeV}$ ($-0.586 \pm 0.625$) to $0.28\text{ MeV}$ ($-0.280 \pm 0.692\text{ MeV}$)** (`3.016 -> 2.736 MeV`) and cuts the slope from **$-0.1466 \pm 0.1563$ to $-0.0700 \pm 0.1729\text{ MeV/unit}$** (and in `Cohort-8` from $-0.753 \to -0.351\text{ MeV}$ and $-0.1246 \to -0.0606 \pm 0.0753\text{ MeV/unit}$).
- **Proton-shell ($Z = 82$) confounding:**
  - Explicitly states that a turnover near $Z = 82$ along $N = 184$ cannot separate neutron-excess ($184 - Z$) effects from leaving the $Z = 82$ doubly-magic proton closure. Benchmarks this against bound `AME2020` nuclei ($N = 126$, $Z = 82 \to 80$: $-1.047\text{ MeV}$; $N = 82$, $Z = 50 \to 48$: $-1.996\text{ MeV}$) and decomposes `WS4` across $Z = 82 \to 78$ ($\Delta_{2n}^{\rm sh}: +2.160 \to +0.632\text{ MeV}$, $\Delta_{2n}^{\rm def}: -0.298 \to -1.155\text{ MeV}$).
- **Corrected continuum-pinning kink ratios:**
  - *Old:* Blanket `"2–3 times stronger"` claim for coordinate-space/continuum models (`DRHBc`, `BSkG3`, `BSkG4`) vs. HO-basis EDFs.
  - *New:* Exact per-model ratios verified and asserted in `verify.py` Section `[7]`: continuum **`DRHBc`** ($-0.1760\text{ MeV}/Z$) is **$1.32\text{–}2.40\times$** (median $1.81\times$) the 6 HO-basis EDF values ($-0.0734$ to $-0.1336\text{ MeV}/Z$), while 3D-mesh **`BSkG3`** ($-0.2564$) is **$1.92\text{–}3.50\times$** (median $2.64\times$) and **`BSkG4`** ($-0.3143$) is **$2.35\text{–}4.29\times$** (median $3.24\times$) the HO-basis EDF values (and $4.20\text{–}11.20\times$ the macro-micro kinks of `FRDM(2012)` and `WS4`).

---

## Request 3: Report Full Lower-$Z$ Dependence on Mass-Fitted Models and Reflect in Uncertainties and Persistence Conclusions

**Reviewer request:**
> Beyond the subsample comparison given at Z = 92, please report how the lower-Z calibrated gaps depend on the mass-fitted models and reflect this in the uncertainties and persistence conclusions: rerunning your calibration without HFB-22/24/26, FRDM(2012) and WS4 changes the values from 2.64 ± 0.50 to 1.96 ± 0.91 MeV at Z = 82, from 2.26 to 1.52 MeV at Z = 84, and from 2.18 to 1.42 ± 1.48 MeV at Z = 78.

**How addressed:**
- **Full $Z = 76\text{–}120$ sensitivity analysis excluding the 5 mass-fitted models (`HFB-22`, `HFB-24`, `HFB-26`, `FRDM(2012)`, `WS4`):** Added side-by-side columns in the main calibrated $\Delta_{2n}(Z)$ table (`## Derivation` Sec. 3) and full subset-sensitivity checks (`No-MassFit` WLS [global & subset-family weights], `No-MassFit` OLS, `MF-14`, `No-MacMic`, `No-HFB2x`, `EC_Pb208`, `WLS-LOFO`, and OOS $N = 82 \to 126$ without mass-fitted models) in `verify.py` Sections `[2]–[4]`:
  - **$Z = 78$:** $2.18 \pm 0.84\text{ MeV}$ ($n=10$) $\to$ **$1.42 \pm 1.48\text{ MeV}$** ($n=6$, $\delta_{\rm MF} = -0.76$, $\sigma_{\rm tot} = 1.13\text{ MeV}$; `OLS` $0.66 \pm 1.31\text{ MeV}$).
  - **$Z = 80$:** $2.48 \pm 0.61\text{ MeV}$ ($n=12$) $\to$ **$2.01 \pm 1.06\text{ MeV}$** ($n=7$, $\delta_{\rm MF} = -0.48$, $\sigma_{\rm tot} = 0.77\text{ MeV}$; `OLS` $1.38 \pm 0.75\text{ MeV}$).
  - **$Z = 82$:** $2.64 \pm 0.50\text{ MeV}$ ($n=14$) $\to$ **$1.96 \pm 0.91\text{ MeV}$** ($n=9$, $\delta_{\rm MF} = -0.68$, $\sigma_{\rm tot} = 0.84\text{ MeV}$; `OLS` $1.93 \pm 0.63\text{ MeV}$).
  - **$Z = 84$:** $2.26 \pm 0.55\text{ MeV}$ ($n=18$) $\to$ **$1.52 \pm 0.50\text{ MeV}$** ($n=13$, $\delta_{\rm MF} = -0.74$, $\sigma_{\rm tot} = 0.93\text{ MeV}$; `OLS` $1.58 \pm 0.48\text{ MeV}$).
  - **$Z = 86$:** $2.17 \pm 0.52$ $\to$ **$1.71 \pm 0.52\text{ MeV}$** ($n=14$, $\delta_{\rm MF} = -0.46$).
  - **$Z = 88$:** $2.14 \pm 0.50$ $\to$ **$1.73 \pm 0.55\text{ MeV}$** ($n=14$, $\delta_{\rm MF} = -0.42$).
  - **$Z = 90$:** $2.20 \pm 0.49$ $\to$ **$1.87 \pm 0.61\text{ MeV}$** ($n=16$, $\delta_{\rm MF} = -0.33$).
  - **$Z = 92$:** $2.17 \pm 0.50$ $\to$ **$1.90 \pm 0.61\text{ MeV}$** ($n=18$, $\delta_{\rm MF} = -0.28$).
  - **$Z = 94\text{–}96$:** Tight agreement ($\delta_{\rm MF} = -0.12$ to $-0.08\text{ MeV}$); for $Z = 98\text{–}104$, `No-MassFit` is slightly higher by $+0.15$ to $+0.30\text{ MeV}$.
- **Explained the physical and statistical mechanism:** Only the 5 mass-fitted models lie near zero bias at $N = 126$ ($b_{126} \in [-0.464, +0.018]\text{ MeV}$); without them, `SkP` ($+0.401\text{ MeV}$) is the sole low-bias anchor for $Z = 84\text{–}92$, and for $Z \le 82$ (`SkP` drops out) every remaining microscopic EDF has $b_{126} \ge +1.555\text{ MeV}$, turning `WLS-EC` into a wide extrapolation (and similarly degrading $N = 82 \to 126$ OOS RMSE from $0.769$ to $1.314\text{ MeV}$).
- **Updated uncertainties and persistence conclusions directly:**
  - *Old:* Claimed persistence unconditionally `"across the entire heavy r-process path Z = 80–98"` with narrow predictive uncertainties (`±0.50–0.61 MeV` at $Z = 80\text{–}84$).
  - *New:* Explicitly partitions persistence into:
    1. **Robustly established spherical closure across $Z = 84\text{–}98$** ($> 2.4\sigma$ above $\Delta_{2n}^{\rm LDM}$ in *both* full and `No-MassFit` ensembles);
    2. **Doubly-magic candidate $Z = 82$ ($^{266}\text{Pb}$)** still favored ($2.64 \pm 0.50$ full, $3.20 \pm 0.32$ `EC_Pb208`, $1.96 \pm 0.91$ `No-MassFit`, $1.8\sigma$ above LDM), now explicitly carrying a $\sim 0.7\text{ MeV}$ model-family systematic uncertainty ($\sigma_{\rm tot} = 0.84\text{ MeV}$);
    3. **Model-family-dependent lower-$Z$ shelf ($Z \le 80$, especially $Z \le 78$)** where `No-MassFit` drops to $2.01 \pm 1.06$ (`OLS` $1.38 \pm 0.75$) at $Z = 80$ and **$1.42 \pm 1.48\text{ MeV}$** (`OLS` $0.66 \pm 1.31$) at $Z = 78$—overlapping both $\Delta_{2n}^{\rm LDM} = 0.27\text{ MeV}$ and zero within $1\sigma$—so persistence below $Z = 80$ cannot be claimed unconditionally.
    4. Also added mass-fit/WS4 sensitivity to the $r$-process waiting-point ladder ($S_{2n}^0 = 2\text{ MeV}$ width shifts from $\Delta Z = 7.0$ full `Cohort-10` to $10.1$ without `WS4` and $9.9$ without mass-fitted models).
