# Revision Summary for PC-000823 (Issue #11615 — Revision Round 2)

This Round 2 revision addresses the reviewer's request on `OpenRSI-Foundation/physics-commons#11615` (`<!-- pc-intake:revision-2 -->`), recomputing the Li & Xin (2024) beta-spectrum shift with the **same KamLAND likelihood in both runs**, updating every dependent number across `SOLUTION.md`, `verify.py`, `README.md`, and the Ready-to-Apply GitHub issue blocks below, and verifying all results cleanly via `python3 -W error verify.py` (exit code `0`, runtime $\sim 1\text{--}1.5\;\text{min}$; $58.89\;\text{s}$).

---

## Response to Reviewer Request 1 — Like-for-Like Li & Xin (2024) Spectrum Shift with Matched KamLAND Likelihood

**Reviewer request:**
> 1. Please recompute the Li & Xin (2024) spectrum shift with the same KamLAND likelihood in both runs and update every dependent number (the Systematic Shifts finding, the Li & Xin rows of Table 5B and the verify.py check): `sample_likelihood` uses the 2D profile only for `Enomoto07`, so the quoted `+2.12` to `+2.24` TW in `H_rad` also includes a switch to a split Gaussian, and in a simple check the like-for-like shift is about `+3.0` to `+3.7` TW with a split Gaussian on both sides, or `+3.2` to `+3.9` TW with the 2D profile (flux axis rescaled by `34.0/33.5`) on both, with secular cooling lowered correspondingly.

### Root Cause Confirmed in Previous `verify.py`
In Round 1's `verify.py` (`sample_likelihood`, line 807), the branch
```python
if idx == 0 and use_kl_exact and spectrum == "Enomoto07":
    logL -= 0.5 * kl_exact_chi2_array(S_grid[None, :] + sls_c)
```
applied KamLAND's embedded 2D profile (`Fig2_a.dat` along fixed $\mathrm{Th/U} = 3.9$) **only** for `spectrum == "Enomoto07"` and silently fell back to the symmetric split-Gaussian likelihood (`30.7 +/- 4.5 TNU` scaled by `34.0/33.5`) for `spectrum == "LiXin24"`. Because KamLAND's official 2D profile is broader and positively skewed ($30.79^{+4.94}_{-4.63}\;\text{TNU}$; $\Delta\chi^2_{\text{2D}}(20) = 6.01$ vs. $5.65$ Gaussian, $\Delta\chi^2_{\text{2D}}(40) = 3.27$ vs. $4.27$ Gaussian), switching from the 2D profile to the symmetric Gaussian lowers inferred $H_{\text{rad}}$ by **$-0.90\;\text{TW}$** (Enomoto) / **$-1.07\;\text{TW}$** (Li & Xin) in 3-site `E2_SM22` and by **$-1.43\;\text{TW}$** (Enomoto) / **$-1.62\;\text{TW}$** (Li & Xin) in 4-site `E1_LD26`. That likelihood-switch bias confounded Round 1's quoted `+2.12` to `+2.24 TW` shift downward by `1.1 to 1.6 TW`.

### Fix Implemented in `verify.py`
1. **Unified KamLAND 2D-profile evaluation across spectra:** Replaced the `spectrum == "Enomoto07"` gate in `sample_likelihood` with:
   ```python
   if idx == 0 and use_kl_exact:
       logL -= 0.5 * kl_exact_chi2_array((S_grid[None, :] + sls_c) / sc)
   ```
   where `sc = obs_scales[0]` is `1.0` for `Enomoto07` (leaving every Enomoto 2007 baseline number byte-for-byte unchanged) and `LX_KL_SCALE = 34.0 / 33.5` for `LiXin24` (from Li & Xin 2024, `arXiv:2412.07711`, Table 2: KamLAND fixed-$\mathrm{Th/U}$ rate shifts from $33.5 \pm 5.5$ to $34.0 \pm 5.5\;\text{TNU}$, already folding in both the differential U [$-3.47\%$] vs. Th [$-9.00\%$] IBD yield changes and the updated prompt-energy spectral shapes). Dividing by `34.0/33.5` rescales the KamLAND flux/signal axis by `34.0/33.5`, shifting the 1D profile minimum from $30.79^{+4.94}_{-4.63}$ to $31.25^{+5.01}_{-4.70}\;\text{TNU}$ while preserving the non-Gaussian likelihood shape. On the mantle side, `C_U_LX` ($-3.47\%$) and `C_TH_LX` ($-9.00\%$) are propagated separately. Independent cross-checks confirm that an additive shift (fixed $\sigma$), re-slicing `Fig2_a.dat` along the tilted event-ratio ray ($S_{\text{Th}}/S_{\text{U}} = 0.252$), or varying crustal scaling across $[0.950, 0.954]$ each alter $\Delta H_{\text{rad}}$ by $\le 0.11\;\text{TW}$, and 10 independent MC seeds ($N = 80{,}000$) confirm MC standard errors $\le 0.012\;\text{TW}$ on all shifts.
2. **Both like-for-like methods computed & asserted:** `verify.py` now runs and asserts **both**:
   - **(A) KamLAND 2D profile (axis rescaled by `34.0/33.5`) on BOTH sides** for `3-site E2_SM22`, `4-site E1_LD26`, `3-site BMA {E1..E4}`, and `4-site BMA {E1..E4}`;
   - **(B) KamLAND split-Gaussian (`use_kl_exact=False`) on BOTH sides** for `3-site E2_SM22` and `4-site E1_LD26`, together with explicit assertions on matching opposite shifts in sensible secular cooling $Q_{\text{sec,sens}}$ and the isolated likelihood-switch artifact.
3. **Additional hardening fixes:** Corrected the comment labeling `L_U, L_TH` in `verify.py` as total antineutrino luminosities (6 per $^{238}\mathrm{U}$, 4 per $^{232}\mathrm{Th}$); reordered the `H_core_K` random draw after `Q_CMB` so `3-site E2_SM22 Core 40K` exhibits strict bit-for-bit invariance of $Q_{S,\text{mantle}} = 17.3^{+6.1}_{-7.1}\;\text{TW}$ (asserted in Section 6); and added `4-site E1_LD26 Mantle MSW +1.2%` ($-0.26\;\text{TW}$, vs. $-0.12\;\text{TW}$ for 3-site `E2_SM22`) to `verify.py` and Table 5B.

### Old vs. New Li & Xin (2024) Numbers (All Dependent Quantities Updated)

| Ensemble / BMA & KamLAND Likelihood | Enomoto (2007) $H_{\text{rad}}$ [TW] | Li & Xin (2024) $H_{\text{rad}}$ [TW] | **$\Delta H_{\text{rad}}$ [TW]** | Enomoto (2007) $Q_{\text{sec,sens}}$ [TW] | Li & Xin (2024) $Q_{\text{sec,sens}}$ [TW] | **$\Delta Q_{\text{sec,sens}}$ [TW]** | Li & Xin $Q_{\text{prim}}$ / $Q_{S,\text{mantle}}$ [TW] | Li & Xin $UR_{\text{conv}}$ |
|---|---|---|---|---|---|---|---|---|
| *Previous Round 1 (mixed: 2D $\to$ split-G) `3-site E2_SM22`* | *$18.8^{+6.4}_{-5.2}$* | *$20.9^{+6.3}_{-5.7}$* | *$+2.12$ (confounded)* | *$22.5^{+5.8}_{-6.8}$* | *$20.4^{+6.1}_{-6.7}$* | *$-2.06$* | *$25.8$ / $15.2$* | *$0.34^{+0.17}_{-0.15}$* |
| *Previous Round 1 (mixed: 2D $\to$ split-G) `4-site E1_LD26`* | *$28.9^{+7.0}_{-6.7}$* | *$31.1^{+6.8}_{-6.6}$* | *$+2.24$ (confounded)* | *$12.5^{+7.1}_{-7.4}$* | *$10.3^{+7.0}_{-7.2}$* | *$-2.22$* | *$15.6$ / $5.0$* | *$0.61^{+0.18}_{-0.17}$* |
| **NEW (A) 2D profile (rescaled `34.0/33.5`) BOTH — `3-site E2_SM22`** | **$18.8^{+6.4}_{-5.2}$** | **$22.0^{+7.1}_{-6.2}$** | **$+3.18$** | **$22.5^{+5.8}_{-6.8}$** | **$19.4^{+6.6}_{-7.4}$** | **$-3.12$** | **$24.7^{+6.5}_{-7.3}$ / $14.2^{+6.9}_{-7.7}$** | **$0.37^{+0.19}_{-0.17}$** |
| **NEW (A) 2D profile (rescaled `34.0/33.5`) BOTH — `4-site E1_LD26`** | **$28.9^{+7.0}_{-6.7}$** | **$32.8^{+7.5}_{-7.1}$** | **$+3.86$** | **$12.5^{+7.1}_{-7.4}$** | **$8.6^{+7.5}_{-7.9}$** | **$-3.87$** | **$13.9^{+7.3}_{-7.7}$ / $3.4^{+7.7}_{-8.1}$** | **$0.65^{+0.19}_{-0.18}$** |
| **NEW (A) 2D profile (rescaled `34.0/33.5`) BOTH — `3-site BMA {E1..E4}`** | **$21.0^{+7.7}_{-6.6}$** | **$24.2^{+8.2}_{-7.6}$** | **$+3.22$** | **$20.4^{+6.9}_{-8.0}$** | **$17.2^{+7.9}_{-8.6}$** | **$-3.20$** | **$22.5^{+7.8}_{-8.5}$ / $11.9^{+8.1}_{-8.8}$** | **$0.43^{+0.22}_{-0.20}$** |
| **NEW (A) 2D profile (rescaled `34.0/33.5`) BOTH — `4-site BMA {E1..E4}`** | **$24.9^{+7.7}_{-7.2}$** | **$28.7^{+8.2}_{-7.9}$** | **$+3.79$** | **$16.5^{+7.6}_{-8.1}$** | **$12.7^{+8.2}_{-8.6}$** | **$-3.78$** | **$18.0^{+8.1}_{-8.4}$ / $7.5^{+8.5}_{-8.8}$** | **$0.54^{+0.21}_{-0.21}$** |
| **NEW (B) Split-Gaussian BOTH — `3-site E2_SM22`** | **$17.9^{+5.8}_{-4.7}$** | **$20.9^{+6.3}_{-5.7}$** | **$+3.01$** | **$23.4^{+5.3}_{-6.2}$** | **$20.4^{+6.1}_{-6.7}$** | **$-2.96$** | **$25.8^{+6.0}_{-6.6}$ / $15.2^{+6.4}_{-7.1}$** | **$0.34^{+0.17}_{-0.15}$** |
| **NEW (B) Split-Gaussian BOTH — `4-site E1_LD26`** | **$27.5^{+6.4}_{-6.2}$** | **$31.1^{+6.8}_{-6.6}$** | **$+3.67$** | **$13.9^{+6.7}_{-6.9}$** | **$10.3^{+7.0}_{-7.2}$** | **$-3.67$** | **$15.6^{+6.9}_{-7.1}$ / $5.0^{+7.3}_{-7.5}$** | **$0.61^{+0.18}_{-0.17}$** |

- **Independent cross-check with Leyton & Dye (2026, Appendix S12):** Our corrected like-for-like 4-site `E1_LD26` shift raises $S_M$ by $+13.3\%$ ($15.0 \to 17.0\;\text{TNU}$) and $H_M$ by $+18.8\%$ ($20.7 \to 24.6\;\text{TW}$; $\Delta H_{\text{rad}} = +3.86\;\text{TW}$), closely matching Leyton & Dye (2026, Appendix S12)'s $+13\%$ in $S_M$ and $+18\%$ ($+3.4\;\text{TW}$) in homogeneous mantle heat once 1D radial marginalization is accounted for.
- **Files updated:**
  - `verify.py`: Fixed `sample_likelihood`, expanded Benchmark C with the `34.0/33.5`-rescaled profile & skewness check, added all 8 like-for-like Li & Xin / split-Gaussian rows plus `4-site E1 Mantle MSW +1.2%`, enforced strict `Core 40K` $Q_{S,\text{mantle}}$ invariance, fixed the `L_U, L_TH` comment, and updated Section 6 assertions (`python3 -W error verify.py`, exit code `0`, runtime $58.89\;\text{s}$).
  - `SOLUTION.md`: Updated Finding #4 (`Systematic Shifts`), Finding #5 (noting $P(Q_{\text{prim}}>0) = 99.43\%$ / $98.05\%$ under Li & Xin 2024), `## Which open part`, `## Derivation` §4 item 1 (with differential U/Th scaling verification), Table 5B (Li & Xin, split-Gaussian, Core $^{40}\mathrm{K}$, and 4-site MSW rows), `## Verification` (verbatim Section 6 output & MC stability audit), `## Sources` (added Enomoto et al. 2007 direct entry & verified DOIs), and `## Comparison with known results`.
  - `README.md`: Rewritten completely so it is 100% consistent with Round 2 `SOLUTION.md`.

---

## Ready-to-Apply GitHub Issue & README Updates

During our audit of live Issue `#11615` and the pinned repository `README.md`, we found that the issue's `### Which open part does this address?`, `### Earlier submissions this builds on`, and `### Result` sections were truncated and still contained stale Round-0 / Round-1 text. Below are concise, cap-compliant replacement texts matching Round 2 `SOLUTION.md` (Title $\le 200$, Which open part $\le 1500$, Earlier submissions $\le 2500$, Result $\le 3500$ chars; `README.md` in this directory is ready to replace the pinned repository `README.md` directly).

### Issue Title
```text
[PC-823] Solution: Multi-site geoneutrino synthesis of Earth's radiogenic heat and secular cooling power, with mantle and crust separation and 40K constraint
```

### `### Which open part does this address?`
```markdown
PC-000823 asks how much of Earth's $\sim 47\;\text{TW}$ surface heat loss comes from radiogenic heating ($H_{\text{rad}}$ from U, Th, and sub-threshold $^{40}\mathrm{K}$) versus secular cooling ($Q_{\text{sec}}$), separating mantle and crustal geoneutrinos.

Through Dec 2026, published syntheses leave three quantitative gaps resolved here:
1. **1D radial bounds + MORB DM floor:** Building on Dye (2010) and Šrámek et al. (2013, Sec. 4.2, 10%-mass basal ratio $0.76$), we formalize the homogeneous upper-response limit for continuous radially non-increasing profiles $a_X'(r)\le 0$ and add a thickness-independent inverse upper bound on $H_M$ from a pointwise MORB DM floor, restricting bounds to 1D spherically symmetric mantles and verifying Šrámek et al.'s (Model `P1`) 3D basal-pile counterexample.
2. **Bellini et al. (2021, `arXiv:2109.01482`):** Used only KamLAND 2019 + Borexino 2020 at fixed $\rho=1$, predating KamLAND 2022, SNO+ PRL 2026, JUNO *Nature* 2026 $\sin^2\theta_{12}$, Sammon & McDonough (2022), and Li & Xin (2024); treated $H_{\text{LS}}, H_M$ as independent ($\rho_H=0$); and merged $Q_L+Q_G$ into bulk cooling $C$.
3. **Leyton & Dye (Dec 2026, `arXiv:2611.16715v3`):** Assumed independent site errors ($\rho=0$) and $\rho_H=0$, omitted secular cooling, $^{40}\mathrm{K}$ mass balance, radial marginalization, and multi-ensemble BMA (`{E1..E4}`), and mixed peer-reviewed sites with preliminary JUNO data.
```

### `### Earlier submissions this builds on`
```markdown
None. Searching `OpenRSI-Foundation/physics-commons` (`[PC-823]`, `PC-823`, `PC-000823`) returned only this issue (`#11615`, revised here) and no other submissions. Comparison with published benchmarks (1D radial mantle, Enomoto 2007):

| Study | Datasets | $\rho$ | Anti-Corr. | $S_M$ [TNU] | $H_{\text{rad}}$ [TW] | $Q_{\text{prim}}$ [TW] | $Q_{\text{sec,sens}}$ [TW] | $Q_{S,\text{mantle}}$ [TW] | $UR_{\text{conv}}$ |
|---|---|---|---|---|---|---|---|---|---|
| **Gando et al. (2011)** | KL11+BX10 | $0$ | No | — | $\sim 24\pm 9$ | $\sim 23\pm 9$ | — | — | — |
| **Agostini et al. (2020)** | BX20 only | N/A | No | $21.2^{+9.5}_{-9.0}$ | $38.2^{+13.6}_{-12.7}$ | — | — | — | — |
| **Bellini et al. (2021)** | KL19+BX20 | $1.0$ | No | $8.9^{+5.1}_{-5.5}$ | $20.8^{+7.3}_{-7.9}$ | $26\pm 8$ | — | $15\pm 8$ | $0.35^{+0.19}_{-0.20}$ |
| **Sammon & McDonough (2022)** | BX20 only | N/A | No | $\sim 14.7$ | $\sim 20$ vs $38$ | — | — | — | — |
| **Leyton & Dye (2026)** | 4-site (+JUNO) | $0$ | No | $14.8\pm 4.5$ | $26\pm 6$ (hom.) | — | — | — | — |
| **3-site BMA `{E1..E4}` [Main]** | **KL22+BX20+SNO+** | **$[0,1]$ ($1$)** | **Yes** | **$9.0^{+6.0}_{-5.2}$** | **$21.0^{+7.7}_{-6.6}$** | **$25.7^{+6.8}_{-7.9}$** | **$20.4^{+6.9}_{-8.0}$** | **$15.1^{+7.2}_{-8.3}$** | **$0.35^{+0.20}_{-0.18}$** |
| **3-site `E4_W20` ($\chi^2=1.59/2$)** | **KL22+BX20+SNO+** | **$1.0$** | **Yes** | **$7.8^{+6.5}_{-5.0}$** | **$18.6^{+8.4}_{-6.3}$** | **$28.0^{+6.5}_{-8.6}$** | **$22.7^{+6.6}_{-8.6}$** | **$17.4^{+6.9}_{-8.7}$** | **$0.29^{+0.22}_{-0.18}$** |
| **3-site `E2_SM22` ($\chi^2=1.60/2$)** | **KL22+BX20+SNO+** | **$1.0$** | **Yes** | **$7.2^{+5.0}_{-4.2}$** | **$18.8^{+6.4}_{-5.2}$** | **$27.8^{+5.6}_{-6.6}$** | **$22.5^{+5.8}_{-6.8}$** | **$17.3^{+6.1}_{-7.1}$** | **$0.29^{+0.17}_{-0.14}$** |
| **4-site BMA `{E1..E4}` (+JUNO)** | **+JUNO prel.** | **$[0,1]$ ($1$)** | **Yes** | **$11.8^{+6.0}_{-5.8}$** | **$24.9^{+7.7}_{-7.2}$** | **$21.8^{+7.5}_{-8.0}$** | **$16.5^{+7.6}_{-8.1}$** | **$11.2^{+7.8}_{-8.3}$** | **$0.45^{+0.20}_{-0.20}$** |
| **4-site `E1_LD26` (+JUNO)** | **+JUNO prel.** | **$[0,1]$ ($1$)** | **Yes** | **$15.0^{+5.2}_{-5.2}$** | **$28.9^{+7.0}_{-6.7}$** | **$17.8^{+7.0}_{-7.3}$** | **$12.5^{+7.1}_{-7.4}$** | **$7.2^{+7.4}_{-7.6}$** | **$0.55^{+0.18}_{-0.17}$** |
```

### `### Result`
```markdown
Multi-site geoneutrino synthesis separating peer-reviewed 3-site data (**KamLAND** 2022 2D profile, **Borexino** 2020, **SNO+** PRL 2026) from a 4-site run adding preliminary **JUNO** 207.2d ($73\pm 11$ TNU, `arXiv:2609.37895`), with **JUNO *Nature* 2026** $\langle P_{ee}\rangle_{\mathrm{vac}}=0.54837\pm 0.00640$, inter-site FFC/CLM correlation $\rho\in[0,1]$, crust–mantle anti-correlation $\rho_H\in[0,1]$, 1D PREM bounds + MORB DM floor, $^{40}\mathrm{K}$ mass balance, and $Q_{\mathrm{IC}}=5.3\pm 1.5$ TW separated from $Q_{\mathrm{sec,sens}}$ and $Q_{S,\mathrm{mantle}}$ ($Q_{\mathrm{surf}}=47\pm 2$ TW, Enomoto 2007).

> **Scope:** All Theorem 1 bounds and intervals assume a **1D spherically symmetric mantle** ($a_X'(r)\le 0$) and **exclude 3D lateral heterogeneity** (Šrámek et al. 2013 Model `P1` 10%-mass, $E=6$ pile gives $1.15\text{--}1.17\times$ homogeneous response above it, $0.77\times$ antipodally).

Because `E4_W20` (LITHO1.0) has the lowest 3-site $\chi^2$ at all $\rho\in[0,1]$ ($1.59/2$ at $\rho=1$, $0.78/2$ at $\rho=0$, vs. $1.60/2$, $1.39/2$ for `E2_SM22`), our primary BMA averages `{E1..E4}`. Medians, 68% CIs, [90% CIs] at $\rho=\rho_H=1$:

| Quantity | 3-Site **BMA `{E1..E4}`** | 3-Site `E4_W20` | 3-Site `E2_SM22` | 4-Site **BMA `{E1..E4}`** | 4-Site `E1_LD26` |
|---|---|---|---|---|---|
| $S_M$ [TNU] | **$9.0^{+6.0}_{-5.2}$** | $7.8^{+6.5}_{-5.0}$ | $7.2^{+5.0}_{-4.2}$ | **$11.8^{+6.0}_{-5.8}$** | $15.0^{+5.2}_{-5.2}$ |
| $H_{\mathrm{rad}}$ [TW] | **$21.0^{+7.7}_{-6.6}$** $[11.5,33.9]$ | $18.6^{+8.4}_{-6.3}$ | $18.8^{+6.4}_{-5.2}$ | **$24.9^{+7.7}_{-7.2}$** $[13.7,37.9]$ | $28.9^{+7.0}_{-6.7}$ |
| $Q_{\mathrm{prim}}$ [TW] | **$25.7^{+6.8}_{-7.9}$** $[12.4,35.8]$ | $28.0^{+6.5}_{-8.6}$ | $27.8^{+5.6}_{-6.6}$ | **$21.8^{+7.5}_{-8.0}$** $[8.4,33.3]$ | $17.8^{+7.0}_{-7.3}$ |
| $Q_{\mathrm{sec,sens}}$ [TW] | **$20.4^{+6.9}_{-8.0}$** $[6.9,30.8]$ | $22.7^{+6.6}_{-8.6}$ | $22.5^{+5.8}_{-6.8}$ | **$16.5^{+7.6}_{-8.1}$** $[2.9,28.3]$ | $12.5^{+7.1}_{-7.4}$ |
| $Q_{S,\mathrm{mantle}}$ [TW] | **$15.1^{+7.2}_{-8.3}$** $[1.3,26.1]$ | $17.4^{+6.9}_{-8.7}$ | $17.3^{+6.1}_{-7.1}$ | **$11.2^{+7.8}_{-8.3}$** $[-2.7,23.5]$ | $7.2^{+7.4}_{-7.6}$ |
| $UR_{\mathrm{conv}}$ | **$0.35^{+0.20}_{-0.18}$** | $0.29^{+0.22}_{-0.18}$ | $0.29^{+0.17}_{-0.14}$ | **$0.45^{+0.20}_{-0.20}$** | $0.55^{+0.18}_{-0.17}$ |
| $P(Q_{\mathrm{prim}}>0)$/$P(Q_{\mathrm{sec,sens}}>0)$ | **$99.87\%$/$99.21\%$** | $99.87\%$/$99.30\%$ | $99.99\%$/$99.88\%$ | **$99.50\%$/$97.57\%$** | $98.99\%$/$95.13\%$ |

**Key findings:** (1) **Theorem 1** (1D radial mantles; Dye 2010 & Šrámek et al. 2013 Sec. 4.2, ratio $0.76$): MORB DM floor tightens the CMB $H_{\mathrm{rad}}$ bound by $0.87$ TW. (2) **Theorem 2:** $d\mathrm{Var}_{\mathrm{GLS}}(\hat{S}_M;\rho)/d\rho > 0$; $H_{\mathrm{LS}}\text{--}H_M$ anti-correlation cuts $H_{\mathrm{rad}}$ half-width by $13.3\text{--}14.1\%$. (3) **$\rho$-sweep:** `E1_LD26` 4-site sig. $3.43\sigma$ ($\rho=0$)$\to 3.00\sigma$ ($0.5$)$\to 2.65\sigma$ ($1$); `E4_W20` $\chi^2/3$ $6.61$ ($p=0.085$)$\to 8.19$ ($0.042$)$\to 11.39$ ($0.010$), without identifying which assumption fails. (4) **Li & Xin (2024) like-for-like shift:** $+3.18$ to $+3.86$ TW in $H_{\mathrm{rad}}$ ($-3.12$ to $-3.87$ TW in $Q_{\mathrm{sec,sens}}$) with rescaled ($34.0/33.5$) 2D KL profile (`3s BMA`: $21.0\to 24.2$ TW, $99.43\%$; `4s BMA`: $24.9\to 28.7$ TW, $98.05\%$), and $+3.01$ to $+3.67$ TW ($-2.96$ to $-3.67$ TW) with split-Gaussian on both sides.
```
