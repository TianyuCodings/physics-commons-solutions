# Summary of Revisions for PC-000821 (Issue #11613)

Every numbered reviewer request on Issue #11613 has been addressed in full in `SOLUTION.md` and `verify.py`, along with independent code-verification and source-hygiene checks.

---

## 1. Reviewer Request 1: Correct Theorem 2 Nuisance-Parameter Decomposition (`34.1 yr` vs. `49.4 yr`)

- **Issue raised:** In the previous `SOLUTION.md` (`## Result` item 2 and `## Derivation` Section 3.2), the `2.71×` jump in $\mathrm{SD}(\hat{t}_c)$ from `18.2 yr` to `49.4 yr` (at $\tau_0 = 0.5\ \mathrm{yr}$, $R_{\mathrm{mean}} = 3.0$, clean) was misattributed to freeing only the proxy offset and gain $(m, \Delta\mu)$, whereas `49.4 yr` actually frees $(\alpha_0, \sigma)$ as well, and freeing $(m, \Delta\mu)$ alone gives `34.1 yr` (`1.87×`).
- **Changes made:**
  - Updated `verify.py` (Part 2C) to compute and assert the **complete nested nuisance-parameter ladder** over $\theta = (\Delta t_c, \alpha_0, \sigma, m, \Delta\mu, \beta_1)$ across all four noise scenarios (`Clean`, `HadISST obs err`, `AMV red noise`, `AMV+obs`) and both $\tau_0 = 0.5\ \mathrm{yr}$ and $\tau_0 = 2.0\ \mathrm{yr}$.
  - Corrected `## Result` (item 2), `## Derivation` (Section 3.2), `## Verification` (Part 2C), and `## Comparison with known results` so every section states the exact two-stage decomposition consistently:
    - **Old statement ($\tau_0 = 0.5\ \mathrm{yr}$, $R_{\mathrm{mean}} = 3.0$, clean):** `18.2 yr` (pinned) $\to$ `49.4 yr` (`2.71×`, misattributed to freeing $(m, \Delta\mu)$ alone) $\to$ `50.1 yr` (`+β1 t`).
    - **New exact nested ladder ($\tau_0 = 0.5\ \mathrm{yr}$, $R_{\mathrm{mean}} = 3.0$, clean):**
      - All nuisance parameters pinned $(m, \Delta\mu, \alpha_0, \sigma)$ fixed: **`18.2 yr`**
      - Freeing only $\alpha_0$: **`19.8 yr`** (`1.09×`)
      - Freeing **only** $(m, \Delta\mu)$ (keeping $\alpha_0, \sigma$ fixed): **`34.1 yr`** (**`1.87×`**, eliminating **`99.5%`** of mean-trajectory Fisher information via collinearity with $\mathrm{span}\{1, \sqrt{1-s}\}$)
      - Freeing $(m, \Delta\mu, \alpha_0)$ jointly (keeping $\sigma$ fixed): **`49.4 yr`** (**`2.71×`** over pinned; an additional **`1.45×`** Schur-complement penalty matching $\sqrt{G/(G-H^2/K)} = 1.457\times$ from Theorem 2A)
      - Freeing $(m, \Delta\mu, \alpha_0, \sigma)$ jointly: **`49.4 yr`** (**`2.71×`**, freeing $\sigma$ adds $<0.05\ \mathrm{yr}$)
      - Adding unknown linear trend $\beta_1 t$: **`50.1 yr`** (`2.75×`, matching 3-parameter pure-CSD `50.1 yr`).
    - Analogous exact two-stage numbers are now printed for HadISST error (`18.7 -> 35.8 [1.91×] -> 52.5 [2.80×]`), AMV red noise (`32.0 -> 41.8 [1.31×] -> 61.0 [1.91×]`), AMV+obs (`36.8 -> 46.6 [1.27×] -> 69.0 [1.87×]`), and $\tau_0 = 2.0\ \mathrm{yr}$ (`34.9 -> 67.5 [1.93×] -> 96.2/96.3 [2.76×]` clean; `58.2 -> 105.5 [1.81×] -> 153.0 [2.63×]` AMV+obs).

---

## 2. Reviewer Request 2: Provenance/Derivation of `R_mean = 3.0` and Conditional Sensitivity of `18.2 yr`

- **Issue raised:** `R_mean = 3.0` ($\Delta\mu = 3\sigma_{\mathrm{stat}}$) in `verify.py` lacked a source or derivation, while pinned $\mathrm{SD}(\hat{t}_c)$ varies from ~`34 yr` to ~`10 yr` as $R_{\mathrm{mean}}$ goes from `0` to `6`; therefore the `18.2 yr` agreement with Ditlevsen & Ditlevsen (2023) should be presented as conditional on this choice with full sensitivity shown, not as a reproduction or reconciliation.
- **Changes made:**
  - **Analytical derivation:** Added the exact saddle-node normal-form identity in Section 3.2 and verified it in `verify.py` (Part 2D):
    $$R_{\mathrm{mean}} \equiv \frac{\Delta\mu}{\sigma_{\mathrm{stat}}} = \sqrt{\frac{4|\lambda_0|^{3/2}}{A^{1/2}\sigma^2}} = \sqrt{\frac{3\,\Delta(\lambda_0)}{\sigma^2}},$$
    connecting $R_{\mathrm{mean}}$ directly to the baseline Kramers potential-barrier ratio ($2\Delta(\lambda_0)/\sigma^2 = \frac{2}{3}R_{\mathrm{mean}}^2$).
  - **Explicit provenance & empirical Ditlevsen & Ditlevsen (2023) check:** Explicitly stated that **$R_{\mathrm{mean}} = 3.0$ is an illustrative benchmark choice, not independently fixed from HadISST**. We also extracted Ditlevsen & Ditlevsen (2023)'s own published HadISST parameters ($-A\lambda_0 = 2.34\ \mathrm{yr}^{-2}$, $\lambda_0 = -2.7$, $\sigma^2 = 0.3 \implies A = 0.8667$, $\tau_0 = 0.327\ \mathrm{yr}$, $R_{\mathrm{mean}} = 7.97$, matching $\tau_n(-0.4) = 59.7\ \mathrm{yr} \sim 50\ \mathrm{yr}$ in their Fig. 4a), verified the linearized FIM there (`pin = 6.5 yr`, `+(m,Dm) = 27.1 yr`, `+(m,Dm,a0,sig) = 38.1 yr`, exact discrete `+54 yr pre-1924 baseline = 31.5 yr`, `CSD3 = 41.4 yr`), and noted the August 2025 Author Correction updating Ditlevsen & Ditlevsen's nonlinear Strang-splitting bootstrap 95% CI from `2025–2095` (width `70 yr`, central `2057`) to `2037–2109` (width `72 yr`, central `2065`).
  - **Full sensitivity tables (`verify.py` Part 2D & `SOLUTION.md`):** Tabulated $\mathrm{SD}(\hat{t}_c)$ across $R_{\mathrm{mean}} \in \{0, 1, 2, 3, 4, 5, 6\}$ for $(\tau_0 = 0.5\ \mathrm{yr},\ \text{Clean})$, $(\tau_0 = 0.5\ \mathrm{yr},\ \text{AMV+obs})$, and $(\tau_0 = 2.0\ \mathrm{yr},\ \text{Clean})$:
    - At $\tau_0 = 0.5\ \mathrm{yr}$ (Clean): pinned $\mathrm{SD}(\hat{t}_c)$ spans **`34.3 yr`** ($R_{\mathrm{mean}}=0$) $\to$ **`30.3 yr`** ($1$) $\to$ **`23.5 yr`** ($2$) $\to$ **`18.2 yr`** ($3$) $\to$ **`14.6 yr`** ($4$) $\to$ **`12.1 yr`** ($5$) $\to$ **`10.3 yr`** ($6$).
    - Meanwhile, the unpinned bounds remain nearly $R_{\mathrm{mean}}$-invariant across $[0, 6]$: `34.3–33.5 yr` (free $(m, \Delta\mu)$), `50.1–47.7 yr` (free $(m, \Delta\mu, \alpha_0)$), and `50.1–50.0 yr` (`+β1 t`) in Clean; `46.7–46.3 yr` and `69.4–68.0 yr` in AMV+obs.
  - **Reframed wording:** Removed all claims of "reproducing" or "reconciling" Ditlevsen & Ditlevsen (2023) vs. Ben-Yami et al. (2024); presented the `18.2 yr` numerical proximity strictly as **conditional on $(\tau_0 = 0.5\ \mathrm{yr}, R_{\mathrm{mean}} = 3.0)$**.

---

## 3. Reviewer Request 3: Reframe Theorem 5 Budget Indicator & Narrow Overarching Claims

- **Issue raised:** In Theorem 5, $H_{\mathrm{step}}$ and $\Delta T_{\mathrm{step}}$ are bisected from the same `FAMOUS_B` model and exact-derivative alarm times `t_B80` equal the times at which the prescribed ramps reach 80% of those thresholds, so positive lead is built in rather than showing early warning of an unknown threshold; overarching statements claiming to "resolve the early-warning and forcing-rate core of PC-821" needed narrowing to what these box and normal-form models establish.
- **Changes made:**
  - **Reframed Theorem 5 Part 2 throughout (`Result`, `Claim`, `Which open part`, `Derivation` Sec. 6.2, `Verification` Part 5C, `Comparison`):**
    - Renamed and restated $\mathcal{B}_{\mathrm{step}}(t)$ explicitly as **exact zero-lag inverse forcing reconstruction** paired with **threshold-calibrated forcing monitoring against already-known model thresholds $(H_{\mathrm{step}}, \Delta T_{\mathrm{step}})$**, **not** model-free early warning of an unknown threshold.
    - Updated `verify.py` (Part 5C) to print and assert exact equality between `t_B80` and $\lceil t_{\mathrm{ramp},80}\rceil = \lceil 0.80 / (r_H/H_{\mathrm{step}} + r_T/\Delta T_{\mathrm{step}}) \rceil$ across all 10 pathways (e.g., `540.1 -> 541.0 yr` at $r_H = 0.3\ \mathrm{mSv/yr}$, `81.0 -> 82.0 yr` at $r_H = 2.0\ \mathrm{mSv/yr}$, `161.6 -> 162.0 yr` at $r_T = 0.10^\circ\mathrm{C/dec}$), and to print `B@comm` ($\in [1.0005, 1.1300] > 1$), showing transparently why the positive lead is built into the known-threshold 80% calibration.
    - Added a **threshold-overestimation fragility diagnostic** in `verify.py` (Part 5C): overestimating the unknown threshold by $+30\%$ (shifting the 80% alarm to $\mathcal{B}_{\mathrm{step}} = 1.04$) turns the causal 10-yr monitor **post-commitment (late) on 8 of 10 pathways** (`-2.5 yr` to `-11.4 yr` late, including all 6 freshwater ramps and both fast warming ramps).
  - **Narrowed all overarching claims across `SOLUTION.md`:**
    - Replaced "Five quantitative theorems resolve the distinctive early-warning and forcing-rate core of PC-000821" and "This contribution directly resolves the distinctive early-warning identifiability, partial-vs-full discrimination, and forcing-rate EWS breakdown core of PC-000821" with explicit scoping to what these published low-order box models and 1D saddle-node normal-form models establish.
    - Replaced "Solving Lohmann 2026" and "Reconciling Ditlevsen & Ditlevsen 2023 vs. Ben-Yami et al. 2024" with scoped model-level descriptions.
    - Removed unverified cross-claims regarding PC-000835.

---

## 4. Additional Verification & Citation-Hygiene Refinements

- **Eliminated hardcoded thresholds in `verify.py`:** Dynamically computed `q0 = 15.5445 Sv`, `H_Hopf = 0.21899 Sv` (`0.218995 Sv`), `H_fold = 0.22141 Sv`, and `K_cusp = 21.4561 Sv` (previously hardcoded as `21.4560 Sv` in print output; exact root of $dH/dq|_{q=0^+} = 0$ is `21.456066 Sv`). Using exact `H_Hopf` also updated `K_WE^crit` from `0.8057 Sv` to **`0.8059 Sv`**.
- **Exact eigenvalue matching in Theorem 4:** Replaced coarse grid search for $\mathcal{H}_{3b}$ and $\mathcal{H}_{3c}$ with `brentq` root-finding so all five non-$\mathcal{H}_0$ regimes match $\operatorname{Re}\lambda_1 = -0.00250\ \mathrm{yr}^{-1}$ to `< 1e-5 yr^-1`, refining `Var(MVDR)` from `7.55×` / `8.42×` to **`7.44×` ($\mathcal{H}_{3b}$) / `8.21×` ($\mathcal{H}_{3c}$)**, and explicitly verified `T = 65 yr` in Part 4D (`AUC vs H1 = 0.895` at `65 yr`, `0.916` at `80 yr`, hence $T_{\min} \approx 65\text{–}70\ \mathrm{yr}$).
- **Opened-only `## Sources` & Issue #11613 record:** Verified all 12 entries in `## Sources` against opened files/records, removed unopened secondary citations (`Lozier et al. 2019`, `Born & Stocker 2014`, `Boers 2021`, `Smolders et al. 2025/2026`, `Caesar et al. 2018`, `Swingedouw et al. 2021`), added Wikipedia AMOC, and updated `## Comparison with known results` to record Issue #11613 accurately.
- **Verification runtime:** `cd /tmp && python3 /workspace/submission/PC-000821/verify.py` exits with code `0` in **46.94 s** (Python 3 stdlib, `numpy`, `scipy` only).
