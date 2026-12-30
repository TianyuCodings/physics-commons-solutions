# Revision Summary for PC-000811 (Issue #11606, `pc-intake:revision-2`)

Both Revision Round 2 reviewer requests on Issue #11606 have been addressed completely across `SOLUTION.md`, `README.md`, `verify.py`, and the ready-to-apply GitHub issue replacement sections below. All reported numbers are reproduced cleanly by `python3 -W error verify.py` from the submission directory (exit code **0**, zero warnings, runtime **51.7 s**).

---

## Request 1: Carry revision through to Issue Title, `Which open part`, `Earlier submissions this builds on`, and folder `README.md`

> **Reviewer request:** *"Please carry your revision through to the issue title, the issue sections 'Which open part' and 'Earlier submissions this builds on', and the folder README.md, which still say '0.206 wt% prior-free', '43% prior-free', '>60 sigma at 15.2 mol%' and state positive lower limits on H and higher ones on Si without their conditions (your own LP without H/Si allows H = 0 and Si = 0.06 wt%): label the H/Si-dependent numbers as conditional, including in the title, drop the >60 sigma claim, and state the Fe-C exclusion only for the listed assumption sets."*

### What Changed
1. **Replaced stale folder `README.md` completely (`PC-000811/README.md`):** Removed the Round 0 draft that still contained `"Prior-Free LP Polytope"`, `"43% prior-free"`, `">60 sigma at 15.2 mol%"`, and unqualified H/Si/O lower bounds. The new `README.md` matches `SOLUTION.md` and `verify.py` 100%, with an explicit conditional-vs-without-H/Si title, side-by-side results table, covariance sensitivity framing (Request 2), and assumption-explicit Theorem 2 summary.
2. **Updated `# Title` in `SOLUTION.md`, `README.md`, and provided exact drop-in GitHub Issue Title:**
   - **Old Issue Title:** `[PC-811] Solution: Outer-core light elements from joint inversion: H 0.07-0.21 wt% (median 0.146 wt%), tighter O and Si ranges`
   - **New Issue Title:** `[PC-811] Solution: Outer-core light elements: H 0.070-0.206 wt% LP (0.146 wt% median) conditional on Huang et al. (2026) H/Si vs. 0-0.88 wt% LP without H/Si`
3. **Audited and revised `## Which open part` and `## Comparison with known results` in `SOLUTION.md` AND provided exact drop-in GitHub replacements below** for `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Result` (each comfortably below its GitHub character cap so no section truncates):
   - Every occurrence of `0.070–0.206 wt%` H, `0.146 [0.107–0.187] wt%` H, the `43%` LP ceiling cut, the `48%` Bayesian 90%-CI cut, and positive lower limits (`H >= 0.070 wt%`, `Si >= 2.22 wt%`, PREM `O >= 0.34 wt%`) is explicitly labeled **conditional on Huang et al. (2026) H/Si (plus cosmochemical S, C windows)** and paired with the **without-H/Si** LP bounds (`LP-1a–1d`: `H = 0.000 to 0.601–0.875 wt%`, `O >= 0.00 wt%`, `Si >= 0.06 wt%` on PREM Gan26 / `0.15 wt%` on EPOC Gan26; `verify.py` explicitly asserts `LP-1b` `min Si < 0.07 wt%` and also audits `D_H` sensitivity in `LP-3` over `0.28–0.70`).
   - Dropped `prior-free`, `prior-invariant`, and `>60 sigma` completely across all four deliverables (`SOLUTION.md`, `README.md`, `verify.py`, and all drop-in GitHub blocks).
   - Scoped Theorem 2's Fe–C nucleation exclusion **strictly to the 20 listed baseline and single-perturbation assumption sets (Table V1A, including the assumed linear 330 GPa eutectic limit)** everywhere it appears, paired with the Case 15 combined relaxations (`11.75–16.32 mol%`) and no-eutectic limit (`20.65–24.35 mol%`).

| Field / File | Old Stale Text (GitHub Issue / Round 0 `README.md`) | Revised Text (Round 2 Deliverables & Drop-Ins Below) |
|---|---|---|
| **Issue Title** | `H 0.07-0.21 wt% (median 0.146 wt%), tighter O and Si ranges` (unqualified) | `H 0.070-0.206 wt% LP (0.146 wt% median) conditional on Huang et al. (2026) H/Si vs. 0-0.88 wt% LP without H/Si` |
| **`Which open part`** | `0.206 wt% prior-free`; `reconcile all three studies prior-free`; truncated Fe–C closure claim | Explicitly separates without-H/Si LP (`H = 0–0.875`, `O >= 0`, `Si >= 0.06 wt%`) from conditional H/Si (`0.070–0.206 wt%`, 43% conditional cut); frames depth correlation strictly as a sensitivity test; scopes Theorem 2 to the 20 listed assumption sets. |
| **`Earlier submissions` (Hirose 2021 row)** | `raises Si lower bound from 0 -> 2.2-3.5 wt%, establishes strictly positive H (>= 0.07 wt%)` (no conditions) | Explicitly notes without-H/Si LP still allows `H = 0`, `O = 0`, `Si = 0.06 wt%`, and that `H >= 0.070` and `Si >= 2.22 wt%` emerge conditionally on Huang et al. (2026) H/Si + S, C. |
| **`Earlier submissions` (Wilson 2025 row)** | `Proven incompatible... >60 sigma at 15.2 mol%` | Excluded strictly for the 20 listed sets (Table V1A, incl. linear eutectic); Case 15 relaxations reach `11.75–16.32 mol%` (`20.65–24.35 mol%` no eutectic); `15.2 mol%` strictly infeasible under `eut<=1.0` (no `>60 sigma`); pure-seismic `2.5–3.8 sigma` at `r=0.80` without eutectic. |
| **`Earlier submissions` (Huang 2026 row)** | `cuts the H upper bound by 43% prior-f` (stale & truncated) | Conditional on H/Si (+ S, C), cuts `0.36 wt%` ceiling by `43%` in LP (`0.206 wt%`) and `48%` in Bayesian synthesis (`0.187 wt%`); without H/Si, LP allows `0–0.875 wt%`. |
| **`PC-000811/README.md`** | Stale Round 0 copy (`Prior-Free LP`, `>60 sigma`, `reconciles`) | Completely rewritten `README.md` in `PC-000811/`, 100% consistent with `SOLUTION.md` and `verify.py`. |

---

## Request 2: Withdraw the claim that depth-correlated errors reconcile Liu & Jing (2024) with Huang et al. (2026) and present Section 2C as a full covariance sensitivity test across PREM and EPOC

> **Reviewer request:** *"Please withdraw or justify the claim that depth-correlated errors reconcile Liu & Jing (2024) with Huang et al. (2026), because your section 2C output gives H/Si = 3.11, 2.04, 0.98 and 0.00 at r_depth = 0, 0.5, 0.8 and 0.95 (PREM, LJ24 Fe) and 0.60-0.67 for EPOC at r_depth = 0.8, so agreement with H/Si of about 1 depends on the chosen r_depth and reference model: either derive r_depth from data independent of the H/Si result and report the EPOC values with it, or present this as a sensitivity test showing the full sweep for both reference models."*

### Literature Audit & Why the Reconciliation Claim Is Withdrawn
Direct verification of **Liu & Jing (2024)** (*Commun. Earth Environ.* 5, 282, Methods Eq. 9), **Umemoto & Hirose (2020)**, **Dziewonski & Anderson (1981)** (PREM), **Masters & Gubbins (2003)**, and **Irving, Cottaar & Lekić (2018)** (EPOC, *Sci. Adv.* 4, eaar2538) confirms that **no published study independently calibrates the off-diagonal depth-correlation parameter $r_{\text{depth}}$** for the dominant FPMD systematic $V_P$ uncertainty ($\sigma_{V_P}^{\text{sys}} = 0.8\%$ accounts for 94% of the total $V_P$ variance vs. $\sigma_{V_P}^{\text{seis}} = 0.2\%$). While low-dimensional seismic models (PREM polynomials, EPOC 3-parameter Vinet EOS; lag-1 correlation $0.964$ in $\Delta\rho$ and $0.961$ in $\Delta V_P$ between EPOC and PREM) and single-functional FPMD profiles physically imply positive depth correlation, **no single $r_{\text{depth}}$ simultaneously yields $\text{H/Si} \approx 1$ for both PREM and EPOC**.

### What Changed
1. **Withdrew the reconciliation claim completely** across `SOLUTION.md` (`## Result`, `## Claim`, `## Which open part`, `## Derivation` Section 3, `## Verification`, `## Comparison with known results`), `README.md`, `verify.py`, and all GitHub drop-in text.
2. **Expanded Section 2C in `verify.py` and added full Table V0 in `SOLUTION.md`:** Reported the complete 8-point `r_depth` sweep ($r_{\text{depth}} \in \{0.00, 0.25, 0.50, 0.65, 0.75, 0.80, 0.90, 0.95\}$) and exact $V_P$ covariance eigenvalue ratio $\lambda_{\text{mean}}(r)/\lambda_{\text{shape}}(r) = 1.0\times \to 77.0\times$ across **all four** combinations of $\{\text{PREM}, \text{EPOC}\} \times \{\text{LJ24 } 13.6375, \text{Gan26 } 13.4800\text{ g cm}^{-3}\text{ solid Fe}\}$:

| Baseline (Seis + ICB + Eutectic only, no H/Si or S/C priors) | $r=0.00$ | $r=0.25$ | $r=0.50$ | $r=0.65$ | $r=0.75$ | $r=0.80$ | $r=0.90$ | $r=0.95$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **PREM, LJ24 Fe ($13.6375$)** — Molar H/Si | **3.11** | 2.46 | **2.04** | 1.66 | 1.23 | **0.98** | 0.35 | **0.00** |
| **PREM, Gan26 Fe ($13.4800$)** — Molar H/Si | **6.08** | 4.56 | **2.82** | 2.01 | 1.44 | **1.12** | 0.32 | **0.10** |
| **EPOC, LJ24 Fe ($13.6375$)** — Molar H/Si | **1.73** | 1.26 | **1.06** | 0.90 | 0.75 | **0.60** | 0.08 | **0.00** |
| **EPOC, Gan26 Fe ($13.4800$)** — Molar H/Si | **3.46** | 2.59 | **2.20** | 1.65 | 1.03 | **0.67** | 0.24 | **0.00** |

3. **Added Section 4F in `verify.py` and Table V4 in `SOLUTION.md` (16-cell Bayesian MCMC covariance sensitivity sweep across $r_{\text{depth}} \in \{0.00, 0.50, 0.80, 0.95\}$ for PREM & EPOC, Gan26 Fe; all $\hat{R} \le 1.008$):**
   - **WITHOUT H/Si (`M1`):** Median $w_{\text{H}}$ shifts dramatically with $r_{\text{depth}}$ from **$0.518\,[0.257\text{--}0.702]$ ($r=0$) $\to 0.205$ ($0.50$) $\to 0.132$ ($0.80$) $\to 0.072\,[0.006\text{--}0.250]$ wt% ($0.95$)** on PREM, and **$0.334 \to 0.184 \to 0.114 \to 0.048$ wt%** on EPOC (so our balanced without-H/Si Bayesian synthesis `M1`+`M1T` is explicitly labeled as evaluated at benchmark $r_{\text{depth}} = 0.80$).
   - **CONDITIONAL on Huang et al. (2026) H/Si (`M2a`):** Median $w_{\text{H}}$ is nearly invariant across the entire $r_{\text{depth}} \in [0, 0.95]$ sweep (**$0.137, 0.132, 0.131, 0.137$ wt%** on PREM; **$0.146, 0.140, 0.142, 0.143$ wt%** on EPOC), confirming that our conditional-on-H/Si H bounds do **not** depend on choosing $r_{\text{depth}}$.

---

## Ready-to-Apply GitHub Issue & README Updates

Update `PC-000811/README.md` with the revised `README.md` in the submission folder, and apply the exact drop-in texts below to GitHub Issue #11606.

### Exact Replacement: GitHub Issue Title

```text
[PC-811] Solution: Outer-core light elements: H 0.070-0.206 wt% LP (0.146 wt% median) conditional on Huang et al. (2026) H/Si vs. 0-0.88 wt% LP without H/Si
```

### Exact Replacement: `### Which open part does this address?`

```markdown
**PC-811** seeks outer-core H, C, O, Si, S mass fractions jointly satisfying outer-core $\rho(P), V_P(P)$, ICB partitioning/nucleation, and core-formation constraints.

- **Resolved / tightened:**
  1. **Without-H/Si vs. conditional bounds:** Without Huang et al. (2026) H/Si, LP (`LP-1a–1d`, +S,C) allows H = 0–0.875, O $\ge 0$, Si $\ge 0.06$ wt% (`M1`+`M1T`, $r=0.80$: H = 0.078 [0.006–0.270] wt%). **Conditional on Huang et al. (2026) H/Si** (+S,C), LP gives H = 0.070–0.206 wt% (43% conditional cut vs. 0.36 wt%), Si = 2.22–5.17, PREM O $\ge 0.34$ wt%; Bayesian gives H = 0.146 [0.107–0.187] wt% (48% conditional cut, robust for $r_{\text{depth}}\in[0,0.95]$).
  2. **Covariance sensitivity (PREM & EPOC):** Sweeping $r_{\text{depth}}\in[0,0.95]$ shifts MLE H/Si across $3.11\to 0.00$ (PREM LJ24), $6.08\to 0.10$ (PREM Gan26), $1.73\to 0.00$ (EPOC LJ24), $3.46\to 0.00$ (EPOC Gan26; EPOC 0.60–0.67 at $r=0.80$), showing covariance sensitivity rather than reconciling Liu & Jing (2024) with Huang et al. (2026).
  3. **Assumption-explicit Fe–C audit (Thm. 2):** $x_{\text{C}}^{\max}\le 9.66$ mol% holds strictly for the 20 listed sets (Table V1A, incl. linear eutectic); Case 15 relaxations reach 11.75–16.32 mol% (20.65–24.35 no eutectic; seismic $r=0.80$: 2.5–3.8$\sigma$ no eutectic, 15.2 mol% infeasible under `eut<=1.0`).
- **Open:** Uncalibrated $r_{\text{depth}}$, $\Delta\rho_{\text{ICB}}$, H supply/APT loss, core-$P$ $V_P$, multicomponent eutectics.
```

### Exact Replacement: `### Earlier submissions this builds on`

```markdown
None. Searching `OpenRSI-Foundation/physics-commons` (`[PC-811]`, `PC-811`, `PC-000811`) returned only Issue #11606 (**zero other earlier submissions**). Comparison with the 2014–2026 literature:

| Study | H (wt%) | C | O | Si | S | Key Contrast with Present Synthesis |
|---|---|---|---|---|---|---|
| **Badro et al. (2014, 2015)** | *omitted* | $\le 3.9$ | 2.7–5.4 | 1.9–4.5 | 0–2.4 | Omitted H & nucleation; 2015 overlaps our PREM Gan26/MG82 upper-O models. |
| **Hirose et al. (2021)** | 0–0.26 | ~0.2 | 0.8–5.3 | 0–4.0 | ~1.7 | **Without H/Si**, LP (`LP-1`) still allows H = 0 (to 0.88), O = 0, Si = 0.06 wt% (`M1`+`M1T`, $r=0.80$: H 0.006–0.270, Si 3.17–5.65, O 0.20–3.32). **Conditional on Huang26 H/Si** (+S,C), positive LP floors H $\ge 0.070$, Si $\ge 2.22$ wt% & tighter 90% CIs (H 0.107–0.187, Si 3.45–5.04, O 0.14–3.03) emerge. |
| **Tagawa et al. (2021)** | 0.27–0.61 | — | — | — | — | Overlaps without-H/Si LP (0–0.88) & $r=0$ `M1`; excluded $>0.206$ (LP) / $>0.235$ wt% (union) **conditional on Huang26 H/Si**. |
| **Liu & Jing (2024)** | 0.47±0.16 | ~0 | ~0 | 4.1±1.4 | ~0 | PREM ($r=0$, PBE Fe 13.638), H/Si = 3.11. Covariance sweep (Sec. 2C): H/Si = $3.11\to 0.00$ (PREM LJ24), $6.08\to 0.10$ (PREM Gan26), $1.73\to 0.00$ (EPOC LJ24), $3.46\to 0.00$ (EPOC Gan26) for $r_{\text{depth}}\in[0,0.95]$ (0.60–0.67 EPOC at $r=0.80$): sensitivity test, not a reconciliation with Huang 2026. |
| **Wilson et al. (2025)** | — | 2.4–3.8 (10–15.2%) | — | — | — | Excluded by Thm. 2 **strictly for the 20 listed sets** (Table V1A, incl. linear eutectic: $x_{\text{C}}^{\max}\le 9.66$ mol%; 7.7–9.6$\sigma$ at 10 mol%, infeasible under `eut<=1.0` at 15.2 mol%). Case 15 relaxations reach 11.75–16.32 mol% (20.65–24.35 mol% no eutectic; seismic $r=0.80$: 2.5–3.8$\sigma$ no eutectic, 2.8–5.8$\sigma$ at `eut<=1.15`). |
| **Luo et al. (2025)** | 0.04–0.10 | — | 2.9–3.1 | 3.5–4.1 | — | Matches without-H/Si median H (0.078) & conditional PREM Gan26/MG82 edge. |
| **Huang et al. (2026)** | 0.07–0.36 | — | — | *(2–10)* | — | APT H/Si $\approx 1$. **Conditional on H/Si (+S,C)**, cuts 0.36 wt% H cap by **43% in LP** (0.206 wt%) and **48% in Bayesian synthesis** (0.187 wt%, robust in $r_{\text{depth}}$); without H/Si, LP allows 0–0.875 wt%. |
| **Gan et al. (2026)** | — | — | $\ge 3.4$ | — | — | Shock Fe (13.48 solid); matches PREM `S8-MG82` (O 3.11 [2.09–4.18]). |
```

### Exact Replacement: `### Result` (Concise Non-Truncating Summary Matching Revision 2 `SOLUTION.md`)

```markdown
We establish audited 5-element outer-core mass-fraction bounds $\mathbf{w}=(w_{\text{H}},w_{\text{C}},w_{\text{O}},w_{\text{Si}},w_{\text{S}})$ coupling 2014–2026 ab initio PREM/EPOC $\rho(P),V_P(P)$ profiles, ICB partitioning and assumed linear 330 GPa eutectic limits, Fe–C nucleation supercooling, and cosmochemical S, C plus Huang et al. (2026) APT H/Si constraints (`verify.py`, 0 warnings, 51.7 s). We explicitly separate **without-H/Si** from **conditional-on-Huang-2026-H/Si** bounds, frame depth correlation strictly as a **covariance sensitivity test** across PREM & EPOC, and scope Theorem 2 strictly to its listed assumption sets:

| El. | LP **WITHOUT H/Si** (`LP-1b` PREM / `LP-1c` EPOC; Gan26 + S,C) [`LP-1a–1d`] | 8-Model Bayes **WITHOUT H/Si** (`M1`+`M1T`, $r=0.80$; varies w/ $r_{\text{depth}}$) | LP **COND. Huang26 H/Si [0.85,1.15]** + S,C (`LP-3`/`LP-4`) | 8-Model Bayes **COND. Huang26 H/Si** (`M2a`+`M3`; robust in $r_{\text{depth}}$) | Cond. 21-Model Union [90%], wt% |
|---|---|---|---|---|---|
| **H** | **0.000–0.875** / **0.000–0.739** [0 to 0.601–0.875] | **0.078 [0.006–0.270]** (9.6 [0.8–33.2] oc.) | **0.070–0.206** (8.6–25.3 oc.; *cond.*) | **0.146 [0.107–0.187]** (18.0 [13.1–23.0] oc.; *cond.*) | **[0.072–0.235]** |
| **C** | **0.00–0.60** (0–1.69 no S,C) | **0.10 [0.01–0.33]** | **0.00–0.60** | **0.10 [0.01–0.33]** | **[0.00–0.48]** |
| **O** | **0.00–5.32** / **0.00–4.14** [min O = 0] | **1.56 [0.20–3.32]** | **0.34–4.81** (PREM) / **0–3.63** (EPOC; *cond.*) | **1.39 [0.14–3.03]** | **[0.04–4.18]** |
| **Si** | **0.06–5.77** / **0.15–5.77** [0.06–6.74] | **4.56 [3.17–5.65]** | **2.22–5.17** (*cond.*) | **4.29 [3.45–5.04]** | **[2.21–5.31]** |
| **S** | **1.10–2.30** (0–5.71 no S,C) | **1.46 [0.96–1.95]** | **1.10–2.30** | **1.45 [0.93–1.96]** | **[0.73–2.11]** |
| **$T_{\text{ICB}}$** | — | **5363 [5056–5642] K** | — | **5329 [5083–5545] K** | **[4810–5620] K** |

- **Result 1 (Without vs. Conditional on Huang26 H/Si):** Without H/Si, LP allows H = 0–0.875, O $\ge 0$, Si $\ge 0.06$ wt%. Conditional on Huang26 H/Si (+S,C), the 0.36 wt% H cap is cut by **43% in LP** (0.070–0.206 wt%) and **48% in Bayesian synthesis** (0.187 wt% 90% CI); conditional H is invariant over $r_{\text{depth}}\in[0,0.95]$ (`M2a` medians 0.131–0.146 vs. without-H/Si `M1` $0.518\to 0.072$ PREM / $0.334\to 0.048$ EPOC). `PREM − EPOC` shifts O by +1.49 to +1.51 wt%.
- **Result 2 (Thm. 1 & Covariance Sensitivity):** $\rho_k^{-1}$ and $(\rho_k V_{P,k})^{-2}$ are exact affine in $\mathbf{w}$ ($<7\times 10^{-16}$); SVD collapses $\kappa = 660.1\to 7.0$. Sweeping $r_{\text{depth}}\in[0,0.95]$ shifts MLE H/Si across $3.11\to 0.00$ (PREM LJ24), $6.08\to 0.10$ (PREM Gan26), $1.73\to 0.00$ (EPOC LJ24), $3.46\to 0.00$ (EPOC Gan26; EPOC 0.60–0.67 at $r=0.80$): depth correlation does **not** reconcile Liu & Jing (2024) with Huang et al. (2026).
- **Result 3 (Thm. 2 — Fe–C Audit):** $x_{\text{C}}^{\max}\le 9.66$ mol% holds strictly for the 20 listed sets (Table V1A, incl. linear eutectic). From Case 15 (9.66 mol%), single relaxations give 11.75–12.69, combined reach 16.32, and no eutectic gives 20.65–24.35 mol%. Penalty-free seismic tension ($r=0.80$, no eut) is 2.5–3.8$\sigma$ (15.2 mol% infeasible under `eut<=1.0`; 2.8–5.8$\sigma$ at `eut<=1.15` + combined baselines). See `SOLUTION.md`.
```
