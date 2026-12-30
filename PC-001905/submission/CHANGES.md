# Response to Reviewer Requests on Issue #11685 (PC-001905 — Revision Round 2)

This revision directly addresses the Round 2 review request on Issue `#11685` by fixing the confounded two-factor instantaneous-rejuvenation ablation (`ABL_A`) in `verify.py` so that it changes **only** the threshold renewal rule while holding the threshold-correlated dipole law $M_p(\tau_c)$ fixed, adding a matched-attractor $\rho_{\text{mem}} = 0$ control (`ABL_A_rho0_matched`) and making all non-renewal ablations (`ABL_B`, `ABL_C`, `ABL_D`) strict single-factor perturbations of `OURS_pooled_AR1`, revising all partial-memory claims across `SOLUTION.md` and synchronized `README.md` to match the clean single-factor results, and providing drop-in updated GitHub Issue `#11685` metadata below. All Round 1 deliverables (`generate_data.py` and the 176-glass `data/` archive) remain unchanged and verified.

---

## Round 2 Request 1: Single-Factor Instantaneous-Rejuvenation Ablation (`ABL_A`) and Revised Partial-Memory Claims

> *"Your instantaneous-rejuvenation ablation (ABL_A) changes two things at once, the renewed threshold and the dipole law (later Mp values are drawn directly from the T_p=0.5 probes instead of your threshold-correlated law), so please rerun it changing only the threshold renewal and revise the partial-memory claims to match: with your code and data we get mean N=1024 RMSE 0.0179 for this version against 0.0192 for OURS_pooled_AR1 (0.0477 against 0.0487 at N=400), while partial memory still helps at T_p=0.065 (0.0196 against 0.0245) and for avalanche drop error (17% against 27%)."*

### Root Cause Confirmed
In the previous `verify.py` (`_eval_variant_worker`), `mp_s` contained the branch `if ren == "instant" and k_cur >= 1: return float(hi_sk1[rng.integers(0, len(hi_sk1)), 1])`. Thus the previous `ABL_A_instant_rejuv` changed **two** mechanisms simultaneously for post-yield events ($k \ge 1$): (i) renewing $\tau_c$ i.i.d. from the $T_p = 0.500$ probes ($\langle\tau_c^{(1)}\rangle = 0.284$), and (ii) replacing the threshold-correlated dipole law $M_p(\tau_c)$ (whose post-yield mean at $T_p = 0.065$ is $14.2\text{–}16.0$) with direct draws from $T_p = 0.500$ dipoles ($\langle M_p \rangle = 26.1$). That dipole substitution alone inflated `ABL_A`'s mean RMSE (`0.0179 -> 0.0197` at $N=1024$, `0.0477 -> 0.0547` at $N=400$) and inflated its avalanche drop error (`26.9% -> 41.4%` at $N=1024$, `44.5% -> 53.6%` at $N=400$).

### Changes Made in `verify.py`
1. **Clean single-factor `ABL_A_instant_rejuv`:** Decoupled `mp_mode` from `ren` in `_eval_variant_worker`. `ABL_A_instant_rejuv` now uses `ren="instant"` (renewing $\tau_c$ i.i.d. from $T_p = 0.500$ static probes) with `mp_mode="corr"` — **identical** threshold-correlated $M_p(\tau_c)$ to `OURS_pooled_AR1`.
2. **Matched-attractor $\rho_{\text{mem}} = 0$ control (`ABL_A_rho0_matched`):** Added a second single-factor threshold-renewal ablation with $\rho_{\text{mem}} = 0$ at the **identical** static stationary mean $\tau_{c,\infty}$ (`0.264` at $N=1024$, `0.221` at $N=400$) and stationary width $\sigma_{\text{stat}} = \sigma_\eta/\sqrt{1-\rho_{\text{mem}}^2}$ (`0.155`/`0.154`), holding $M_p(\tau_c)$ fixed, to separate the effect of the attractor shift (`0.284` vs. `0.264`) from positive site-level memory $\rho_{\text{mem}} > 0$.
3. **Diagnostic transparency (`ABL_A_legacy_joint`) & single-factor consistency for `ABL_B..D`:** Kept the previous two-factor variant clearly labeled as diagnostic `ABL_A_legacy_joint` so the exact contribution of the confounded dipole change is transparent, and aligned `ABL_D_uncorr_Mp`, `ABL_C_incompressible`, and `ABL_B_linear_basin` to use `ren="pooled"` so that **every** ablation is a strict single-factor perturbation of `OURS_pooled_AR1`.
4. **Updated assertions & per-$T_p$ printout:** Removed the invalid `rmse_pool < rmse_inst` assertion; verified the true ordering (`ABL_A_instant_rejuv` < `OURS_pooled_AR1` on 4-$T_p$ mean RMSE at both $N=1024$ and $N=400$, while `OURS_pooled_AR1` improves $T_p=0.065$ RMSE and avalanche drop error, and every non-renewal single-factor ablation strictly degrades RMSE). Verified via `cd /tmp && python3 -W error -u /workspace/submission/PC-001905/verify.py` (all 5 suites pass in `30.39s`, exit code `0`, zero warnings).

### Before / After Quantitative Comparison (Reproduced Verbatim by `verify.py`)

#### $N = 1024$ (64 Held-Out AQS Glasses, 5,760 Live EPM Runs)

| Variant | Mean RMSE | Peak Err | SS Err | Overshoot Err | Drop Err | $T_p=0.500$ RMSE | $T_p=0.160$ RMSE | $T_p=0.100$ RMSE | $T_p=0.065$ RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `OURS_pooled_AR1` (static $k=1\to 2$ AR(1), $\rho=0.369, \tau_{c,\infty}=0.264$) | **0.0192** | 9.5% | 7.0% | 7.2% | **17.4%** | 0.0170 | 0.0243 | 0.0159 | **0.0196** |
| `OURS_singleTp_AR1` (single-$T_p$ static AR(1), no $T_p=0.5$ ref.) | **0.0212** | 11.2% | 10.4% | 7.9% | **17.6%** | 0.0283 | 0.0216 | 0.0142 | **0.0209** |
| **`ABL_A_instant_rejuv` (NEW clean single-factor: threshold-only from $T_p=0.500$, same $M_p(\tau_c)$)** | **0.0179** | **7.7%** | 7.1% | 8.1% | **26.9%** | **0.0141** | **0.0181** | **0.0150** | **0.0245** |
| `ABL_A_rho0_matched` (NEW pure $\rho=0$ at same $\tau_{c,\infty}=0.264, \sigma_{\text{stat}}=0.155$) | **0.0199** | 9.7% | 7.3% | 6.6% | **21.4%** | 0.0186 | 0.0235 | 0.0176 | **0.0198** |
| `ABL_A_legacy_joint` (OLD confounded 2-factor: $T_p=0.500$ threshold + $M_p$) | 0.0197 | 6.9% | 5.5% | 6.5% | 41.4% | 0.0128 | 0.0223 | 0.0170 | 0.0266 |
| `ABL_D_uncorr_Mp` (single-factor vs. `OURS_pooled_AR1`: uncorrelated $M_p$) | 0.0255 | 10.4% | 10.6% | 9.6% | 23.5% | — | — | — | — |
| `ABL_C_incompressible` (single-factor vs. `OURS_pooled_AR1`: $K\to\infty$) | 0.0253 | 11.4% | 10.3% | 8.5% | 23.9% | — | — | — | — |
| `ABL_B_linear_basin` (single-factor vs. `OURS_pooled_AR1`: $c_i=0$) | 0.0330 | 24.7% | 11.1% | 17.0% | 17.5% | — | — | — | — |
| `ABL_E_FrozenMatrix` (Frozen Matrix baseline) | 0.3108 | 187.3% | 137.7% | 24.9% | 29.5% | — | — | — | — |

#### $N = 400$ (64 Held-Out AQS Glasses, 5,760 Live EPM Runs)

| Variant | Mean RMSE | Peak Err | SS Err | Overshoot Err | Drop Err | $T_p=0.500$ RMSE | $T_p=0.160$ RMSE | $T_p=0.100$ RMSE | $T_p=0.065$ RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `OURS_pooled_AR1` | **0.0487** | 17.9% | 25.2% | 10.5% | **36.6%** | 0.0375 | 0.0640 | 0.0488 | **0.0445** |
| `OURS_singleTp_AR1` | **0.0459** | 20.5% | 23.4% | 9.2% | **35.8%** | 0.0396 | 0.0722 | 0.0338 | **0.0382** |
| **`ABL_A_instant_rejuv` (NEW clean single-factor)** | **0.0477** | **17.6%** | 23.6% | 16.4% | **44.5%** | **0.0336** | **0.0579** | **0.0485** | **0.0509** |
| `ABL_A_rho0_matched` (NEW pure $\rho=0$, matched $\tau_{c,\infty}=0.221$) | **0.0505** | 19.1% | 25.9% | 15.4% | **40.7%** | 0.0359 | 0.0617 | 0.0504 | **0.0540** |
| `ABL_A_legacy_joint` (OLD confounded 2-factor) | 0.0547 | 18.6% | 29.1% | 20.6% | 53.6% | — | — | — | — |
| `ABL_D_uncorr_Mp` (pooled baseline) | 0.0510 | 18.9% | 27.9% | 20.3% | 39.9% | — | — | — | — |
| `ABL_C_incompressible` (pooled baseline) | 0.0562 | 20.8% | 29.3% | 15.5% | 42.4% | — | — | — | — |
| `ABL_B_linear_basin` (pooled baseline) | 0.0620 | 33.6% | 26.9% | 9.1% | 38.1% | — | — | — | — |
| `ABL_E_FrozenMatrix` | 0.3041 | 171.4% | 145.5% | 17.5% | 42.6% | — | — | — | — |

### Summary of Revised Partial-Memory Claims in `SOLUTION.md`
1. **Withdrawn claim:** Removed the claim that `OURS_pooled_AR1` achieves lower 4-$T_p$ mean full-curve RMSE than instantaneous threshold rejuvenation (`ABL_A`). Across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`, we now state explicitly that clean single-factor `ABL_A_instant_rejuv` achieves **lower mean RMSE** than `OURS_pooled_AR1` (`0.0179` vs. `0.0192` at $N=1024$; `0.0477` vs. `0.0487` at $N=400$), and that the primary bulk-RMSE drivers across all preparations are PSD-SCHM flexible harmonic boundaries (`0.0192` vs. FM `0.3108`), anharmonic basin softening (`0.0330`), threshold-correlated dipoles $M_p(\tau_c)$ (`0.0255`), and compressible 2D Eshelby coupling (`0.0253`).
2. **Scoped claims where static $k=1 \to 2$ AR(1) renewal still helps:**
   - **Deeply annealed $T_p = 0.065$:** cuts RMSE by **`19.9%`** at $N=1024$ (`0.0196` vs. `0.0245`; `ss = 0.187` vs. `0.209` against AQS `0.182`) and improves $N=400$ (`0.0445` pooled / `0.0382` single-$T_p$ vs. `0.0509`).
   - **Steady-state avalanche stress drops:** cuts mean drop error by **`35.6%`** at $N=1024$ (`17.4%` vs. `26.9%`, and `1.1%` vs. `12.2%` at $T_p = 0.065$) and from `44.5%` to `36.6%` at $N=400$.
   - **Self-contained single-$T_p$ closure:** `OURS_singleTp_AR1` extracts $\tau_{c,\infty}$ from each preparation alone without an external $T_p = 0.500$ reference glass (`RMSE = 0.0212` / `0.0459`, drop `17.6%` / `35.8%`).
3. **Physical disentanglement (`ABL_A_rho0_matched`) & literature alignment:** Comparing `OURS_pooled_AR1`, `ABL_A_instant_rejuv`, and `ABL_A_rho0_matched` shows that (i) the bulk-RMSE trade-off between `ABL_A_instant_rejuv` (better at warm $T_p = 0.500, 0.160$) and `OURS_pooled_AR1` (better at ultrastable $T_p = 0.065$) is driven primarily by the $+7.6\%$ difference between the $T_p=0.500$ $k=1$ mean (`0.284`) and the static AR(1) attractor (`0.264`), since `ABL_A_rho0_matched` ($\rho=0$ at the same `0.264`) gives virtually identical bulk RMSE (`0.0199` overall, `0.0198` at $T_p=0.065$), whereas (ii) nonzero site-level memory $\rho_{\text{mem}} = 0.369 > 0$ specifically improves steady-state avalanche drop statistics (`17.4%` vs. `21.4%` at $N=1024$; `36.6%` vs. `40.7%` at $N=400$). This aligns directly with Richard (*J. Chem. Phys.* **160**, 094503, 2024, Sec. V.A), who found that instantaneous threshold rejuvenation works well for mean stress–strain curves of continuously polydisperse glasses lacking binary-mixture remixing.

---

## Summary of Earlier Round 1 Fixes Retained
All Round 1 fixes remain intact in this submission: full deterministic atomistic generator `generate_data.py` and `3.62 MB` `data/` archive (176 strictly certified Swap MC inherent structures across $N=1024$ and $N=400$), quantitative Swap MC equilibration proofs (`equilibration_evidence.json`), live pure-NumPy traceability spot-checks (Suites 1–3), seed-`7001` minimization/saddle diagnosis and fix, genuine Swap MC equilibration of $N=400$ glasses ($e_{\text{IS}} = 0.1599$ vs. $N=1024$ `0.1567` at $T_p=0.065$), explicitly restricted modulus/accuracy scope claims, and verified-only sources including earlier Physics Commons submission `#8163`.

---

## Drop-In Updated GitHub Issue #11685 Metadata

The blocks below synchronize the stale Round 0 fields on GitHub Issue `#11685` (`OpenRSI-Foundation/physics-commons#11685`) with revised `SOLUTION.md`, `README.md`, and `verify.py` (every block fits cleanly within GitHub intake character limits: 1,480 / 2,192 / 3,430 chars):

### Suggested Updated Issue Title
```text
[PC-1905] Solution: Traceable zero-bulk-fit PSD-SCHM mapping from static 2D glasses to elastoplastic parameters and single-factor renewal ablations (176 glasses)
```

### Replacement Field: `### Which open part does this address?`
```markdown
Resolves the core open bottleneck of **PC-1905** (Richard et al. 2020; Castellanos, Roux & Patinet 2022; Richard 2024; Berthier et al. 2025): extracting every mesoscopic EPM parameter—local elastic moduli with reduced boundary stiffening, STZ scale $\ell$, initial residual stresses/thresholds, threshold-correlated dipoles $M_p(\tau_c)$, compressible Eshelby coupling, anharmonic basin softening, and a self-contained static $k=1\to 2$ AR(1) renewal rule—directly from **static, unsheared, Swap-MC-equilibrated** 2D glass configurations to predict held-out AQS curves across four $T_p$ with **zero bulk-curve fitting**.

- **Resolved / clarified:** Unprojected SCHM reproduces exact full-glass $\mu_0$ to machine precision; PSD-SCHM matches $N=1024$ ensemble $\mu_0$ within $-0.37\%$ to $+1.87\%$ and cuts EPM RMSE $16.2\times$ vs. Frozen Matrix (`0.0192` vs. `0.3108`). Single-factor ablations show bulk 4-$T_p$ RMSE is driven by PSD-SCHM boundaries, anharmonic softening, $M_p(\tau_c)$, and compressibility, while threshold-only instantaneous renewal (`ABL_A_instant_rejuv`, same $M_p(\tau_c)$) achieves lower 4-$T_p$ mean RMSE (`0.0179` vs. `0.0192` at $N=1024$; `0.0477` vs. `0.0487` at $N=400$), and static AR(1) renewal specifically improves $T_p=0.065$ RMSE (`0.0196` vs. `0.0245`), avalanche drops (`17.4%` vs. `26.9%`), and single-$T_p$ closure.
- **Still open:** 3D tensorial/cyclic/thermal extensions, near-marginal PSD stiffening, and $L < 6\ell$ finite-size scaling.
```

### Replacement Field: `### Earlier submissions this builds on`
```markdown
- **Earlier Physics Commons submissions:** Builds on and revises Issue `#11685` (Round 1 added full deterministic `generate_data.py` + `data/` archive of 176 Swap-MC-equilibrated certified glasses, fixed the legacy seed-`7001` saddle bug, and reconciled $N=400$; Round 2 fixed the confounded two-factor `ABL_A` ablation to a clean single-factor threshold-renewal test and revised partial-memory claims accordingly) and extends Issue `#8163` (which studied 12 2D-POLY/2D-BLJ samples with empirically tuned Soft/Thawed buffers) by replacing ad-hoc stiffness ratios with parameter-free Schur elimination and evaluating on 64 strictly held-out AQS glasses per size.
- **Frozen / Thawed Matrix (Rottler, Ruscher & Sollich, *JCP* 2023):** Rigid FM overestimates $N=1024$ moduli by $+17.9\%$–$+66.5\%$, chokes $A_p$ by $4.2\times$–$4.4\times$, and gives EPM RMSE `0.3108`. Unprojected SCHM matches $\mu_0$ to machine precision, and parameter-free PSD-SCHM agrees with $N=1024$ ensemble $\mu_0$ within $<1.9\%$ and cuts RMSE $16.2\times$ (subject to documented PSD stiffening on near-marginal cavities).
- **Castellanos, Roux & Patinet (*Acta Mater.* 2022):** Calibrated gradual-rejuvenation memory parameters against bulk stress–strain curves; we implement flexible harmonic exterior boundaries via Schur elimination and extract the $k=1\to 2$ AR(1) kernel ($\rho_{\text{mem}}=0.369, \tau_{c,\infty}=0.264$) directly from static unsheared configurations with zero bulk fitting.
- **Richard (*JCP* 2024):** Used FM bond micromechanics, instantaneous complete rejuvenation from high $T_p$, and one bulk-fitted strain scale $\epsilon_{\text{pl}} \simeq 0.065$. We eliminate the free bulk scale via static $M_p(\tau_c)$, compressible $K_0/\mu_0$, and anharmonic softening. Our clean single-factor ablation directly confirms Richard (Sec. V.A) on 4-$T_p$ mean RMSE (`0.0179` instantaneous threshold renewal vs. `0.0192` pooled AR(1) at $N=1024$; `0.0477` vs. `0.0487` at $N=400$), while static AR(1) renewal removes the high-$T_p$ reference requirement, cuts $T_p=0.065$ RMSE by `19.9%` (`0.0196` vs. `0.0245`), and cuts avalanche drop error by `35.6%` (`17.4%` vs. `26.9%`; `21.4%` at matched $\rho=0$).
```

### Replacement Field: `### Result`
```markdown
We build and verify a traceable, zero-bulk-refit mapping from **static, unsheared** 2D continuously polydisperse soft-sphere glasses ($\rho=1.0, r_c=1.25\sigma_{ij}, \epsilon=0.2$) to a compressible anharmonic Galerkin-Eshelby EPM across $T_p \in \{0.500, 0.160, 0.100, 0.065\}$ (details in `submission/SOLUTION.md`). All **176 certified glasses** (`96` at $N=1024$: 32 static + 64 held-out AQS; `80` at $N=400$: 16 static + 64 held-out AQS) are generated deterministically by `generate_data.py` in `data/` (`3.62 MB`).

1. **Swap MC Equilibration & Certified Minima:** Exact rank-window Swap MC ($18.2\times$–$136.5\times\tau_\alpha^{\text{swap}}$, $|F_s| \le 0.024$, cross-checked vs. standard MC) + FIRE 2.0 + Cholesky certification ($\max|\mathbf{F}| < 10^{-11}$, $\lambda_{\min}(\mathcal{H}_{\text{free}}) \ge 0.00278$ at $N=1024$, $\ge 0.0116$ at $N=400$; fixes legacy seed-`7001` saddle $\lambda_{\min}=-0.05357 \to +0.03410, \mu_0=1.096 \to 4.850$, all 16 cavities $\mu_{\text{psd}}/\mu_0 \in [0.76, 1.29]$).
2. **Exact Unprojected SCHM vs. Scoped PSD-SCHM:** Unprojected SCHM matches $\mu_0$ to machine precision ($<10^{-11}$ live; $\le 2.32\times 10^{-7}$ stored). PSD projection ($\mathbf{S}_{BB} \mapsto \mathbf{S}_{BB}^+$, active in $21.9\%$–$95.1\%$ of $N=1024$ cavities) prevents boundary runaway without tunable pinning, matches $N=1024$ ensemble $\mu_0$ within $-0.37\%$ to $+1.87\%$ (vs. FM $+17.9\%$–$+66.5\%$), and fixes $\ell = \sqrt{A_p} \in [5.27, 5.46]\sigma$ ($M=6$), while individual/near-marginal cavities vary widely (up to $+292.9\%$ PSD stiffening on $N=400$ seed `201002`).
3. **Static $k=1\to 2$ Dipoles & AR(1) Renewal:** Static probing ($n=1{,}023$ pairs at $N=1024$) extracts correlated $M_p(\tau_c)$ and $\tau_c^{(k+1)} = (1-\rho_{\text{mem}})\tau_{c,\infty} + \rho_{\text{mem}}\tau_c^{(k)} + \eta^{(k)}$ with pooled $\rho_{\text{mem}}=0.369, \tau_{c,\infty}=0.264, \sigma_\eta=0.144$ (single-$T_p$ attractors $0.223$–$0.288$).
4. **Held-Out AQS Predictions & Single-Factor Ablations ($N=1024$ & $N=400$, 5,760 EPM runs each):**
   - **$N=1024$:** `OURS_pooled_AR1` gives mean `RMSE = 0.0192` (peak `9.5%`, ss `7.0%`, overshoot `7.2%`, drop `17.4%`; $T_p=0.065$: `RMSE = 0.0196`, peak `0.352` vs. `0.356`, ss `0.187` vs. `0.182`); `OURS_singleTp_AR1` gives `RMSE = 0.0212` (drop `17.6%`). Non-renewal single-factor ablations worsen RMSE: `ABL_E_FrozenMatrix = 0.3108` ($16.2\times$), `ABL_B_linear_basin = 0.0330`, `ABL_D_uncorr_Mp = 0.0255`, `ABL_C_incompressible = 0.0253`.
   - **Clean single-factor `ABL_A_instant_rejuv` (same $M_p(\tau_c)$):** achieves **lower 4-$T_p$ mean RMSE** than `OURS_pooled_AR1` (**`0.0179` vs. `0.0192`** at $N=1024$; **`0.0477` vs. `0.0487`** at $N=400$), while `OURS_pooled_AR1` cuts $T_p=0.065$ RMSE by **`19.9%`** (`0.0196` vs. `0.0245`; $N=400$: `0.0445` vs. `0.0509`) and avalanche drop error by **`35.6%`** (`17.4%` vs. `26.9%`; $N=400$: `36.6%` vs. `44.5%`). Matched-attractor $\rho=0$ (`ABL_A_rho0_matched`: `RMSE = 0.0199`, $T_p=0.065$: `0.0198`, drop `21.4%`) isolates $\rho_{\text{mem}}>0$ as improving avalanche drops while the attractor shift (`0.264` vs. `0.284`) drives the $T_p=0.065$ bulk-RMSE gain.
   - **$N=400$:** Equilibration + converged AQS cut $T_p=0.065$ RMSE $2.8\times$ (`0.1056 -> 0.0382` single-$T_p$ / `0.0445` pooled; mean `0.0459`/`0.0487` vs. FM `0.3041`); $\sim 0.02$ RMSE claims apply strictly to $N \ge 1024$ ($L \ge 6\ell$).
```

### Replacement Field: `### Sources used`
*(Replace `### Sources used` on Issue `#11685` verbatim with the 9 directly downloaded and verified sources in `## Sources` of `submission/SOLUTION.md` and `README.md`, removing the outdated Round 0 `search_web`-only sandbox note and unused Round 0 citations.)*
