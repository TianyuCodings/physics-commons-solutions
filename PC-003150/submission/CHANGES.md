# Revision Summary (`CHANGES.md`) — PC-003150 (Issue #11424, Revision Round 2)

This Revision Round 2 directly addresses Reviewer Request 1 on GitHub Issue #11424 (`#issuecomment-8190403800`, `pc-intake:revision-2`) by replacing the stale pre-revision `PC-003150/README.md` with a fully synchronized `README.md` aligned 100% with the revised `submission/SOLUTION.md`, re-verifying all numbers and literature citations, polishing three equation-number citations in `SOLUTION.md` against the opened `arXiv:2605.00624v3` PDF/source, and documenting exact repository and GitHub issue metadata updates required before commenting `/recheck`.

---

## Response to Revision Round 2 Reviewer Request (`#issuecomment-8190403800`)

> *Thank you for your submission. Please address the following points, then comment with `/recheck`:*
>
> *1. Please update PC-003150/README.md, which still shows the original write-up: it presents the q95 and mass factors as Pfirsch-Schlueter physics (citing Eich and Manz 2021) that resolves the discrepancies, claims a 48 to 51% improvement over high-density-only scalings, counts WEST as a fourth-device check, calls the held-out tests strictly out-of-sample and claims an improvement of the published record. Either bring it into line with the revised submission/SOLUTION.md or replace it with a short pointer to that file, then post the new pinned link with /recheck.*

### Root Cause
In Revision Round 1 (pinned commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`), `PC-003150/submission/{SOLUTION.md,verify.py,CHANGES.md}` and `PC-003150/verify_output.txt` were updated, but the top-level **`PC-003150/README.md`** (44,554 bytes, 307 lines) was left untouched and still displayed the entire pre-revision write-up.

### Complete Audit of Every Stale Claim Removed from `PC-003150/README.md`

We created `submission/README.md` as a complete, up-to-date replacement for `PC-003150/README.md` that explicitly notes it supersedes the pre-revision write-up, points prominently to `submission/SOLUTION.md`, and eliminates **every** stale claim from commit `0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6`:

| # | Category | Exact Old Stale Text in `PC-003150/README.md` (`0b95bb44...`) | Exact New Text in Replacement `README.md` |
| :-: | :--- | :--- | :--- |
| 1 | **Claim classification** | L28–L32: **`improvement of the published record`**; *"This work substantially advances the published record ... within a single 3-parameter edge-physics model validated quantitatively across four metallic-wall tokamaks (AUG, Alcator C-Mod, JET-ILW, and WEST)."* | **`partial result`**, explicitly listing all five open limitations (empirical diffusivity closures, non-predictive fitted $\mathcal{R}_{\parallel,\rm div}$, limited 6-point JET H–T evidence, post-selection bias & three-device scope, and sub-metric trade-offs). |
| 2 | **$q_{95}$ and $M_{\rm harm}$ diffusivity closures & Eich & Manz (2021) citation** | L5: *"using **zero fitted power-law exponents** and only **3 scalar calibration constants** ($c_{\rm coll} = 46.12$, $c_{\rm gB} = 39.47$, $\mathcal{R}_{\parallel,\rm vtc} = 2.013$)"*<br>L13: *"3. **Collisionality-weighted edge transport and Pfirsch–Schlüter zonal-flow inertia**: ... resolving both De Lucca et al.'s high-density isotope discrepancy ... and its opposite-sign safety-factor scaling"*<br>L79: *"Specifically, the Pfirsch–Schlüter neoclassical polarization enhancement multiplies zonal-flow inertia by $(1 + 2 q_{95}^2)$ (Eich & Manz 2021; standard toroidal Rosenbluth–Hinton / neoclassical polarization factor), reducing the saturated collisional radial heat diffusivity by $(1 + 2 q_{95}^2)^{-1}$"*<br>L151, L289–L290: *"A4. + Pfirsch-Schluter ZF (1+2q^2)^-1"*; *"Resolves the residual high-density isotope scaling gap ... Resolves the opposite-sign safety-factor discrepancy"* | Explicitly partitions **Derived / structural components** from **Empirical / phenomenological closures**: $\chi_{\rm coll} = c_{\rm coll}\,w_{\rm coll}\,\frac{T_e^*}{e B_t}\,q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$ (`M_5p`: $\alpha_q = 2.097$ [95% CI $1.735, 2.454$], $\beta_h = 0.896$ [95% CI $0.679, 1.075$]; equivalent to fixed `M_3p(q^-2)` because $2 q_{95}^2 \in [15.1, 107.8] \gg 1$). Explicitly states $(1 + 2 q_{95}^2)^{-1}$ does **not** appear in Eich & Manz (2021), notes greater neoclassical zonal-flow inertia would ordinarily weaken zonal flows and *raise* transport (opposite sign to $q_{95}^{-2}$), cites Eich & Manz (2021) solely for Sec. 4.1 Eq. 9 two-point SOL geometry and $f_{\rm sep} \approx 1/3$, and removes all "zero fitted power-law exponents" / "resolves discrepancies" claims. |
| 3 | **Full-DB comparison (48–51% claim)** | L18: *"reducing log-RMSE by **28.2%** and BIC by **$-449.3$** relative to De Lucca et al. (2026) two-branch (`0.2951`, $\text{BIC} = -1668.8$) and by **48–51%** relative to Delabie et al. (2026) `TC-26(Bpol)`/`TC-26(Bt)` (`0.4090`/`0.4365`)."*<br>L156–L164, L276–L284: Mixed full-DB tables comparing two-branch models against high-density-only `ITPA 2008`, `TC-26(Bt)`, `TC-26(Bpol)`, and `De Lucca Eq.(Pd)`. | **Removed completely.** Full two-branch table (`ALL689`, `LOW207`) compares strictly against two-branch models only (`De Lucca 2-br`, `Emp2br`, `M_noemp`): `M_5p` (`0.2118`) / `M_3p(q^-2)` (`0.2119`) achieves a **28.2%** reduction vs De Lucca 2-branch (`0.2951`), with `M_noemp` already at `0.2375`. High-density-only scalings are explicitly excluded from full-DB comparisons. |
| 4 | **High-density-only comparison (`SEL482` / `SEL481` / `P_sep`)** | L19, L293–L294: *"with zero fitted exponents, `M_3p` achieves **`rel-RMSE = 0.1822`** (`M_4p`: `0.1770`), outperforming both empirical 5-parameter power-law fits of Delabie et al. (2026): `TC-26(Bt)` (`0.2407`) and `TC-26(Bpol)` (`0.1873`)."* (omitting `TC-26(Bpol)`'s superior `log-RMSE` in headline); *"a **25–26% reduction** below Delabie et al. Eq. (6) (`0.280`)."* | Separate apples-to-apples **`SEL482` and `SEL481`** table reporting **both** `log-RMSE` and `rel-RMSE`, explicitly stating that while `M_5p`/`M_3p(q^-2)` beat `TC-26(Bt)` on both metrics and have slightly lower `rel-RMSE` than `TC-26(Bpol)` (`0.1813`–`0.1822` vs `0.1873`), **`TC-26(Bpol)` remains better on `log-RMSE` (`0.1722` vs `0.1845`–`0.1847` on `SEL482`; `0.1713` vs `0.1837`–`0.1840` on `SEL481`)**. Radiation-subtracted $P_{\rm sep}$ (`SEL450`) reports `0.2114`–`0.2116` (`rel-RMSE` `0.2112`–`0.2115`) vs Delabie Eq. 6 (`0.2389` / `0.2773`) and refit `TC-26(Bpol, Psep)` (`0.2005` / `0.2199`). |
| 5 | **WEST fourth-device claim** | L24: *"4th-device check (WEST): predicts $n_{e,\min} = 4.5\times 10^{19}\,\text{m}^{-3}$ and $P_{\rm LH} = 2.5$ MW ... consistent with experimental $P_{\rm sep} \approx 3$ MW and resolving the $1.45$ MW underprediction of `TC-26(Bpol)`."*<br>L30: *"validated quantitatively across four metallic-wall tokamaks (AUG, Alcator C-Mod, JET-ILW, and WEST)."*<br>L214, L220, L295: WEST projection row and claim *"Resolves the WEST discrepancy"*. | **Removed completely from validation.** Explicitly states evaluation is restricted strictly to the **3 devices** of TC-26 (AUG, C-Mod, JET-ILW), that WEST is excluded (Delabie et al. 2026 Sec. 7 quotes only a single approximate operating point without equilibrium $R$ or $q_{95}$), and that ITER/SPARC figures are unvalidated illustrative extrapolations. |
| 6 | **Held-out / LODO / Table 1 "strict out-of-sample" & BIC claims** | L20–L23, L172–L196, L276–L284: *"Zero-shot multi-device minimum-density benchmark"*; *"Strict out-of-sample generalizations (`M_3p`)"*; *"Blind pure-D $\to$ unseen H–T mixtures ... `0.0592` vs `0.1581`"*; *"OOS JET LOW VTC (N=16): logRMSE=0.300"* (which had `c_gB` leakage); nominal $k=3$ BIC (`-2118.1`) only; omitted worse Table 1 `P_min` in headline. | Explicitly discloses **post-selection caveat**: closures were chosen on the same 689 TC-26 points (plus 6 fixed literature constants), so held-out splits evaluate **conditional parameter transfer** within a post-selected model family rather than independent out-of-sample model-selection validation. Reports nested-fold free-exponent LODO (`M_qfree = 0.2537`, `M_5p = 0.2710` vs fixed `M_3p(q^-2) = 0.2379`), pure-D $\to$ 6 JET H–T (`0.0579` vs `0.1543`, noting `PGASA`-inferred fractions and wide `M_6p` joint CIs), zero-leakage JET LOW VTC (`0.3138`), effective-complexity BIC ($k=3, 5, k_{\rm eff}=7, 10$), and Delabie Table 1 on the same 3 devices disclosing both `n_min` (`0.129`–`0.130` vs `0.199`) and **worse `P_min`** (`0.273`–`0.274` vs De Lucca published `0.244`). |
| 7 | **Stale embedded verification output & unopened sources** | L123–L251: Old pre-revision `verify.py` stdout (`1.95 s`, `M_3p` only, WEST row, old ablation).<br>L15, L98, L264–L265: Cited unopened `Solano et al. (2022, NF 62, 076026)` and `Chankin et al. (2017, NME 12, 273–277)`. | Replaced with clean pointer to [`submission/SOLUTION.md`](submission/SOLUTION.md), [`submission/verify.py`](submission/verify.py) (`~9 s`, revised suite), and [`verify_output.txt`](verify_output.txt), and lists strictly the **8 directly opened and verified sources**. |

---

## Verification of `SOLUTION.md` and `verify.py`

1. **`verify.py` execution**: Copied byte-for-byte from the accepted Revision Round 1 script, executed cleanly in isolated mode from `/tmp` (`cd /tmp && python3 -I -W error submission/verify.py`):
   - **Exit code**: `0` (`ALL ASSERTIONS PASSED SUCCESSFULLY in 9.10 s.`).
   - **Dependencies**: Python 3 stdlib + `numpy` + `scipy` only; zero network access; zero external file reads; embedded 689-row ITPA TC-26 CSV verified against SHA-256 `b900e13fcb7973ae9b85f4df5264e65cc19ed3bef026076739331e3868878582`.
   - **Numerical identity**: Every single numerical value across Sections `[1]`–`[11]` matches the Revision Round 1 `verify_output.txt` and `SOLUTION.md` verbatim.
2. **Direct source verification & minor citation polish in `SOLUTION.md`**:
   - Directly opened and verified all 8 cited papers (`De Lucca et al. 2026` arXiv:2605.00624v3 LaTeX & PDF; `Delabie et al. 2026` PDF; `Yoshida et al. 2025` Sec. 7.1–7.8; `Eich & Manz 2021` full 19-page PDF + Appendices A–K; `Birkenmeier et al. 2023` PDF; `Birkenmeier et al. 2022` PDF; `Solano et al. 2023` PDF; `Silva et al. 2022` PDF).
   - **Equation-number polish in `SOLUTION.md` (`## Derivation`)**: In `arXiv:2605.00624v3` (PRL **137**, 205101), Eq. (1) is the ITPA 2008 scaling `P_LH^ITPA`, so the linear drift-wave system is **Eqs. (2)–(5)** (density Eq. 2, vorticity Eq. 3, generalized parallel Ohm's law / induction Eq. 4, $k_\perp^2$ Eq. 5). Updated three equation references in `SOLUTION.md` (`Eqs. 1–4` $\to$ `Eqs. 2–5`, `Eqs. 1–3` $\to$ `Eqs. 2–4`, `Eq. 3` $\to$ `Eq. 4`) and updated the embedded `verify.py` runtime stamp (`9.10 s`, `python3 -I`). No formulas, numbers, or claims were altered.

---

## Summary of Revision Round 1 (`#issuecomment-8163318768`, Retained)

Revision Round 1 addressed both initial reviewer requests in `submission/SOLUTION.md` and `submission/verify.py`:
- Retracted the Pfirsch–Schlüter / Eich & Manz (2021) derivation claim for $(1 + 2 q_{95}^2)^{-1}$ and presented $q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$ explicitly as empirical diffusivity closures, confirming the reviewer's `~q95^-2.1` free-exponent finding (`M_5p`: $\alpha_q = 2.097$, $\beta_h = 0.896$, `ALL log-RMSE = 0.2118` vs `0.2119` for `q95^-2` and `0.2120` for `(1+2q95^2)^-1`), adding `M_noemp` (`0.2375`), `M_bpol` (`0.2098`), and joint `M_6p` mass-separation bootstrap CIs.
- Removed the 48–51% comparison against high-density-only scalings, split benchmarks into strictly apples-to-apples tables (disclosing `TC-26(Bpol)`'s better `SEL` `log-RMSE` and De Lucca's better Table 1 `P_min`), removed WEST from validation, re-labeled held-out splits as conditional parameter-transfer diagnostics with nested-fold LODO and zero-leakage JET LOW VTC (`0.3138`), added effective-$k_{\rm eff}$ BIC sensitivity, removed unopened citations, and downgraded `## Claim` to **`partial result`**.

---

## Issue & Repository Metadata Updates (Action Checklist Before `/recheck`)

Before posting `/recheck` on GitHub Issue [#11424](https://github.com/OpenRSI-Foundation/physics-commons/issues/11424), apply the following repository and issue updates so that **every** public surface matches the revised submission:

### 1. Repository Updates (`TianyuCodings/physics-commons-solutions`)
1. **Replace `PC-003150/README.md`** with `submission/README.md`.
2. **Update `PC-003150/submission/` files** from this submission directory:
   - `PC-003150/submission/SOLUTION.md`
   - `PC-003150/submission/verify.py` (identical to commit `0b95bb44...`)
   - `PC-003150/submission/CHANGES.md`
3. **Regenerate `PC-003150/verify_output.txt`** (optional, as numerical output is identical):
   ```bash
   python3 -I PC-003150/submission/verify.py > PC-003150/verify_output.txt
   ```
4. **Commit and push** to `TianyuCodings/physics-commons-solutions`, and note the resulting pinned commit SHA `<NEW_SHA>`.

### 2. GitHub Issue #11424 Title & Body Audit (Stale / Truncated Items Found in Live Issue)
Inspecting the live GitHub API payload for Issue #11424 revealed **five metadata items** that should also be updated alongside the `README.md` replacement:

1. **Issue Title (stale "3-constant extension ... theory" framing)**:
   - *Current*: `[PC-3150] Solution: 3-constant extension of the De Lucca et al. (2026) L-H threshold theory fits all 689 TC-26 metal-wall points on both density branches (log-RMSE 0.212)`
   - *Recommended replacement*: `[PC-3150] Partial result: semi-empirical two-branch extension of De Lucca et al. (2026) fits all 689 TC-26 metal-wall points (log-RMSE 0.212)`
2. **`### Result` in Issue Body (currently truncated mid-word!)**:
   - *Current bug*: Item 5 cuts off mid-LaTeX at `inserted into $L_\parallel = \pi q_{95} R\,\ma`, omitting the entire quantitative performance summary.
   - *Ready-to-paste replacement (~2,550 chars, safely below GitHub's 3,500-char limit)*:
     > **Claim: `partial result`.** We present a **semi-empirical** two-branch, multi-species, divertor-coupled extension of De Lucca et al. (2026, PRL **137**, 205101), evaluated on the 689-point, **three-device** ITPA TC-26 metal-wall database (AUG, Alcator C-Mod, JET-ILW; Delabie et al. 2026, NF **66**, 036016; H, D, T, H–T, D–T).
     >
     > **Derived structure vs. empirical closures:** Derived fluid/SOL components combine dual multi-species effective masses ($M_\perp = A_{\rm eff}$ in linear DW $\beta_\nu,\beta_\mu$ and $\rho_{s,\perp}$; $M_{\rm harm} = (\sum_s f_s/M_s)^{-1}$ in $c_{s,\parallel}$ and $\nu_E^{ei}$), a non-asymptotic quadrature root $(T_{e,\nu}^*/T_e^*)^5 + (T_{e,\mu}^*/T_e^*)^2 = 1$, and a two-point conduction+sheath SOL cubic ($f_{\rm sep}=1/3$, Eich & Manz 2021 Sec. 4.1 Eq. 9). Empirical closures chosen on TC-26 (not derived from first principles) are $\chi_{\rm coll} = c_{\rm coll} w_{\rm coll} \frac{T_e^*}{e B_t} q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$ (`M_5p`: $\alpha_q = 2.097\,[1.735,2.454]$, $\beta_h = 0.896\,[0.679,1.075]$; fixed `M_3p(q^-2)` nearly identical) and a fitted JET VT/CORNER parallel-length class factor $\mathcal{R}_{\parallel,\rm vtc} \approx 1.99\text{–}2.01$.
     >
     > **Quantitative benchmarks (reproduced offline by `submission/verify.py`):**
     > - *Full two-branch (`ALL689`, two-branch models only)*: `M_5p` (`0.2118`, $R^2=0.903$, `LOW207 = 0.2647`) and `M_3p(q^-2)` (`0.2119`) reduce full-DB log-RMSE by **28.2%** vs. De Lucca 2-branch (`0.2951`; `M_noemp` without empirical $q/M$ closures is already `0.2375`; 9-param empirical 2-branch is `0.2424`).
     > - *High-density apples-to-apples (`SEL482` / `SEL481`)*: `M_5p` (`0.1845` / `rel-RMSE 0.1813`) beats `TC-26(Bt)` (`0.2073`/`0.2407`) and has slightly lower `rel-RMSE` than `TC-26(Bpol)` (`0.1873`), **but `TC-26(Bpol)` remains better on `log-RMSE` (`0.1722`)**.
     > - *Delabie Table 1 (same 3 devices)*: `n_min log-RMSE = 0.129–0.130` (35% below `0.199`), **but `P_min log-RMSE = 0.273–0.274` is worse than De Lucca published (`0.244`)**.
     > - *Conditional parameter-transfer CV (post-selected closure family; WEST excluded)*: LODO mean `0.2379` (`M_3p(q^-2)`), nested-fold `0.2537` (`M_qfree`) / `0.2710` (`M_5p`) vs. `0.3039` (De Lucca 2-br); pure-D $\to$ 6 JET H–T (`PGASA`-inferred) `0.0579` ($M_{\rm harm}^{-1}$) vs. `0.1543` ($M_\perp^{-1}$), with wide `M_6p` joint bootstrap CIs; zero-leakage JET LOW VTC (`N=16`) `0.3138`.
3. **`### Materials` in Issue Body**:
   - Update the pinned tree link from `https://github.com/TianyuCodings/physics-commons-solutions/tree/0b95bb442fabc3b4d5c89078a2f4b84223b0b3f6/PC-003150` to `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_SHA>/PC-003150`.
4. **`### Sources used` in Issue Body (still lists pre-revision 10 sources)**:
   - *Current bug*: Still lists removed unopened citations #7 (`Solano et al. 2022`) and #8 (`Chankin et al. 2017`) and stale local filenames (`delucca2026_src/main.tex`, `nfae39f2supp1.pdf`).
   - *Ready-to-paste replacement (~1,450 chars, safely below 3,000-char limit)*:
     > 1. B. De Lucca et al., Phys. Rev. Lett. **137**, 205101 (2026), https://doi.org/10.1103/rw25-wy15, https://arxiv.org/abs/2605.00624
     > 2. E. Delabie et al., Nucl. Fusion **66**, 036016 (2026), https://doi.org/10.1088/1741-4326/ae39f2 (and 689-row ITPA TC-26 dataset `nfae39f2supp2.csv`)
     > 3. M. Yoshida et al., Nucl. Fusion **65**, 033001 (2025), https://doi.org/10.1088/1741-4326/ad8ced (Sec. 7.1–7.8)
     > 4. T. Eich, P. Manz & AUG Team, Nucl. Fusion **61**, 086017 (2021), https://doi.org/10.1088/1741-4326/ac0412 (Sec. 4.1 Eq. 9 SOL geometry & $f_{\rm sep} \approx 1/3$ only)
     > 5. G. Birkenmeier et al., Plasma Phys. Control. Fusion **65**, 054001 (2023), https://doi.org/10.1088/1361-6587/acc423
     > 6. G. Birkenmeier et al., Nucl. Fusion **62**, 086005 (2022), https://doi.org/10.1088/1741-4326/ac6d6b
     > 7. E. R. Solano et al., Nucl. Fusion **63**, 112011 (2023), https://doi.org/10.1088/1741-4326/acee12
     > 8. C. Silva et al., Nucl. Fusion **62**, 126057 (2022), https://doi.org/10.1088/1741-4326/ac97f4
5. **`### Notes` in Issue Body (still shows pre-revision Revision-0 review questions)**:
   - *Current bug*: Still refers to the retracted Pfirsch–Schlüter factor `(1+2q95^2)^-1`, pre-revision ablation step `A4` (`0.272 -> 0.239`), old `0.059 vs 0.158`, old `0.300`, `48-51%`, and `WEST`.
   - *Ready-to-paste replacement*:
     > Revision Rounds 1–2 resolved all prior review questions (full audit in `submission/CHANGES.md`). Key caveats retained: (1) $q_{95}^{-\alpha_q}$ and $M_{\rm harm}^{-\beta_h}$ in $\chi_{\rm coll}$ and $\mathcal{R}_{\parallel,\rm vtc}$ are empirical closures selected on the 689-point TC-26 dataset (plus 6 fixed literature constants); (2) binary H–T / D–T fractions are inferred from `PGASA`; (3) evaluation is limited strictly to 3 devices (AUG, C-Mod, JET-ILW; WEST excluded), so CV splits test conditional parameter transfer within a post-selected model family.

### 3. Comment with `/recheck`
After pushing commit `<NEW_SHA>` and updating Issue #11424, post a comment linking `https://github.com/TianyuCodings/physics-commons-solutions/tree/<NEW_SHA>/PC-003150` (noting that `PC-003150/README.md` has been replaced in full alignment with `submission/SOLUTION.md` and the issue metadata has been synchronized) followed by `/recheck`.
