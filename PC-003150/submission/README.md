# PC-003150 (PC-3150): Predicting isotope-mixture and divertor effects on the tokamak L–H power threshold

> **Revision Notice & Authoritative Write-Up:** This `README.md` supersedes the pre-revision write-up and summarizes the revised submission for Physics Commons problem **PC-003150** ([PC-3150](https://openrsi.foundation/openrsi-physics/#commons/p/PC-3150), Issue [#11424](https://github.com/OpenRSI-Foundation/physics-commons/issues/11424)). The complete derivation, full verification output, and detailed benchmark tables are in **[`submission/SOLUTION.md`](submission/SOLUTION.md)**; the revision history is in **[`submission/CHANGES.md`](submission/CHANGES.md)**; and all numerical results are reproduced by **[`submission/verify.py`](submission/verify.py)** (captured in [`verify_output.txt`](verify_output.txt)).

---

## Claim

**`partial result`**

We present a **semi-empirical** two-branch, multi-species, divertor-coupled extension of the resistive/inertial drift-wave (RDW/IDW) L–H transition framework of De Lucca et al. (2026, PRL **137**, 205101), evaluated across the 689-point, **three-device** ITPA TC-26 metal-wall database (ASDEX Upgrade, Alcator C-Mod, and JET-ILW; Delabie et al. 2026, NF **66**, 036016) covering both density branches and five hydrogenic compositions (H, D, T, H–T, D–T).

Five open limitations keep this contribution at **`partial result`** (detailed in [`submission/SOLUTION.md`](submission/SOLUTION.md)):
1. **Empirical diffusivity closures**: the $q_{95}^{-\alpha_q}$ ($\alpha_q \approx 2.10$) and $M_{\rm harm}^{-\beta_h}$ ($\beta_h \approx 0.90$) factors in $\chi_{\rm coll}$ are phenomenological transport ansatzes selected on TC-26, not first-principles turbulence derivations.
2. **Non-predictive divertor class factor**: $\mathcal{R}_{\parallel,\rm div}$ is a fitted configuration-class constant ($\mathcal{R}_{\parallel,\rm vtc} \approx 1.99$–$2.01$ for JET VT/CORNER, approximated as $1$ elsewhere despite per-configuration variation from `0.53` in JET `V5L` to `1.33` in C-Mod), not predicted *a priori* from geometry and neutral transport.
3. **Limited isotope-mixture evidence**: separation between $M_{\rm harm}$ and $M_\perp = A_{\rm eff}$ rests on only 6 JET H–T points from 3 pulses (`100094, 100095, 100102`) with binary fractions inferred from `PGASA` (producing wide joint bootstrap CIs in `M_6p`), and the single-temperature model does not explain the AUG H–D plateau noted in Yoshida et al. (2025).
4. **Post-selection bias and three-device scope**: all empirical closures were chosen and evaluated on the same 3-device, 689-point TC-26 dataset (WEST is excluded from validation), so held-out splits test conditional parameter transfer within a post-selected model family rather than independent out-of-sample model-selection validation.
5. **Sub-metric trade-offs**: on the high-density branch alone (`SEL482`/`SEL481`), Delabie et al.'s `TC-26(Bpol)` achieves better `log-RMSE` (`0.1722` vs `0.1845`–`0.1847`), and on Delabie Table 1, De Lucca et al.'s published formula achieves better `P_min log-RMSE` (`0.244` vs `0.272`–`0.274`).

---

## Model Overview (Derived Structure vs. Empirical Closures)

Full equations and asymptotic derivations are given in [`submission/SOLUTION.md`](submission/SOLUTION.md) (`## Derivation`). The model explicitly separates:

- **Derived / structural components** (extending De Lucca et al. 2026, Eqs. 2–5):
  1. *Dual multi-species effective masses from cold-ion fluid equations*: arithmetic polarization/Alfvén mass $M_\perp = \sum_s f_s M_s = A_{\rm eff}$ in $(\beta_\nu, \beta_\mu)$ and $\rho_{s,\perp}$; harmonic mass $M_{\rm harm} = (\sum_s f_s / M_s)^{-1} \le M_\perp$ in parallel ion acoustic speed $c_{s,\parallel} = \sqrt{T_e/(m_h M_{\rm harm})}$ and collisional $e$–$i$ energy exchange $\nu_E^{ei} \propto M_{\rm harm}^{-1}$.
  2. *Non-asymptotic quadrature transition root*: $(T_{e,\nu}^*/T_e^*)^5 + (T_{e,\mu}^*/T_e^*)^2 = 1$ using fixed literature thresholds $\beta_\nu^* = 0.07$ and $\beta_\mu^* = 0.06$ from De Lucca et al. (2026).
  3. *Two-point two-leg SOL power balance*: series Spitzer–Härm conduction and acoustic sheath heat flux ($Q_\parallel^{-1} = Q_{\parallel,\rm cond}^{-1} + Q_{\parallel,\rm sh}^{-1}$, using the two-point SOL geometry and $f_{\rm sep} = 1/3$ of Eich & Manz 2021, Sec. 4.1 Eq. 9) matched to perpendicular power crossing the separatrix, yielding a depressed cubic with unique positive effective width $\Delta > 0$ and $P_{\rm LH} = A_{\rm SOL} Q_\parallel \Delta$.

- **Empirical / phenomenological closures** (chosen on TC-26; **not** derived from first principles):
  4. *Empirical collisional diffusivity closure*: $\chi_{\rm coll} = c_{\rm coll}\,w_{\rm coll}\,\frac{T_e^*}{e B_t}\,q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$, with impedance weighting $w_{\rm coll} = [1 + (\beta_\nu(T_e^*)/\beta_\mu(T_e^*))^2]^{-1}$ and collisionless gyro-Bohm channel $D_{\rm gB} = c_{\rm gB}(1 - w_{\rm coll})\rho_{s,\perp}^2 c_{s,\parallel}$. A free-exponent fit on all 689 points (**`M_5p`**, $k=5$) gives $\alpha_q = 2.097$ (95% CI $[1.735, 2.454]$) and $\beta_h = 0.896$ (95% CI $[0.679, 1.075]$), virtually indistinguishable from fixed $(\alpha_q, \beta_h) = (2, 1)$ (**`M_3p(q^-2)`**, $k=3$) or $(1 + 2 q_{95}^2)^{-1} M_{\rm harm}^{-1}$ (**`M_3p(1+2q^2)`**, $k=3$) because $2 q_{95}^2 \in [15.1, 107.8] \gg 1$ across TC-26. Note that $(1 + 2 q_{95}^2)^{-1}$ does **not** appear in Eich & Manz (2021), and greater neoclassical zonal-flow inertia would ordinarily weaken zonal flows and *raise* turbulent transport (opposite sign to $q_{95}^{-2}$); replacing $q_{95}^{-\alpha_q}$ with $(B_{\rm pol}/B_t)^{\alpha_{\rm bp}}$ (`M_bpol`, $\alpha_{\rm bp} = 2.045$) gives a slightly lower `ALL log-RMSE = 0.2098`.
  5. *Fitted divertor parallel-length class factor $\mathcal{R}_{\parallel,\rm div}$*: enters $L_\parallel = \pi q_{95} R\,\mathcal{R}_{\parallel,\rm div}$ and $L_{\rm mode} = q_{95} R\,\mathcal{R}_{\parallel,\rm div}$ while leaving $\beta_\mu$ and $Q_{\parallel,\rm sh}$ invariant ($\mathcal{R}_{\parallel,\rm vtc} = 1.992$ in `M_5p`, $1.998$ in `M_3p(q^-2)`; optional 3-class `M_4p` adds $\mathcal{R}_{\parallel,\rm v5l} = 0.520$). This single fitted class constant links four trends semi-quantitatively: elevated high-$n$ $P_\nu \propto \mathcal{R}_{\parallel,\rm div}^{+3/5}$, elevated transition $T_{e,\nu}^* \propto \mathcal{R}_{\parallel,\rm div}^{+2/5}$ (`1.26x` in JET D VT/CORNER vs HT), lower $n_{e,\min} \propto \mathcal{R}_{\parallel,\rm div}^{-1/3}$, and no divertor enhancement in the sheath-limited low-$n$ limit ($P_{\rm lo} \propto \mathcal{R}_{\parallel,\rm div}^0$).

---

## Summary of Quantitative Results (3 Devices: AUG, C-Mod, JET-ILW)

All numbers below are reproduced identically by `python3 -I submission/verify.py` (`exit 0`, ~9 s).

### 1. Full Two-Branch Database (`ALL689`, `LOW207` — Two-Branch Models Only)

High-density-only scalings (`ITPA 2008`, `TC-26(Bt)`, `TC-26(Bpol)`, `De Lucca Eq. 8`) are excluded from full two-branch comparisons.

| Two-Branch Model | Fitted $k$ | ALL ($N=689$) log-RMSE | ALL rel-RMSE | ALL $R^2$ | LOW ($N=207$) log-RMSE | Mean LODO log-RMSE | Table 1 $n_{e,\min}$ / $P_{\min}$ log-RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| De Lucca et al. (2026) 2-br (`Pd + PI`) | 2 | 0.2951 | 0.3254 | 0.811 | 0.2836 | 0.3039 | 0.199* / 0.244* |
| De Lucca et al. (2026) 2-br (`Pd + Pmu_sh`) | 2 | 0.3216 | 0.3614 | 0.775 | 0.3030 | — | — |
| Empirical 2-br power law (`Bt`) | 9 | 0.2616 | 0.3200 | 0.851 | 0.3530 | — | — |
| Empirical 2-br power law (`Bpol hi + Bt lo`) | 9 | 0.2424 | 0.2872 | 0.872 | 0.3306 | 0.3710 | 0.319 / 0.398 |
| `M_noemp` (structural core + $\mathcal{R}_{\rm vtc}$, no emp. $q/M$) | 3 | 0.2375 | 0.2559 | 0.877 | 0.2733 | 0.2747 | 0.111 / 0.280 |
| **`M_3p(q^-2)`** (fixed empirical $q_{95}^{-2} M_{\rm harm}^{-1}$) | 3 | **0.2119** | **0.2213** | **0.902** | **0.2647** | **0.2379**† | **0.130** / 0.273 |
| `M_3p(1+2q^2)` (equivalent fixed form) | 3 | 0.2120 | 0.2216 | 0.902 | 0.2649 | 0.2382† | 0.130 / 0.272 |
| **`M_5p`** (free empirical $q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$) | 5 | **0.2118** | **0.2206** | **0.903** | **0.2647** | **0.2710**‡ | **0.129** / 0.274 |
| `M_4p(q^-2)` (3-class divertor, + `V5L`) | 4 | 0.2078 | 0.2182 | 0.906 | 0.2643 | — | 0.137 / 0.250 |

*\*De Lucca Table 1 values use published $K_n = 1.21$ and $K_P = 0.0213$ fitted to Table 1; refitting `Pd + PI` on TC-26 gives `0.208 / 0.324`. †Conditional parameter-transfer LODO (closure forms selected on the same 689 points). ‡Nested-fold LODO refitting $(\alpha_q, \beta_h)$ inside each training fold (`M_qfree` refitting $\alpha_q$ only: `0.2537`).*

Relative to De Lucca et al. (2026) two-branch (`0.2951`), `M_5p` / `M_3p(q^-2)` reduces full-database log-RMSE by **28.2%** (with `M_noemp` already achieving `0.2375` before adding empirical $q_{95}$/$M_{\rm harm}$ diffusivity factors). Nominal BIC does not penalize post-selection model search; effective-complexity BIC relative to De Lucca 2-branch (`-1668.8`) remains strongly negative across $k=3$ (`-2118.3`, $\Delta = -449.5$), $k=5$ (`-2106.3`, $\Delta = -437.6$), $k_{\rm eff}=7$ (`-2093.3`, $\Delta = -424.5$), and $k_{\rm eff}=10$ (`-2073.7`, $\Delta = -404.9$).

### 2. High-Density Branch Apples-to-Apples (`SEL482` and `SEL481` Only)

| Model | Fitted $k$ | `SEL482` log-RMSE | `SEL482` rel-RMSE | `SEL481` log-RMSE | `SEL481` rel-RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| ITPA 2008 (`2/M`, quoted in Delabie 2026) | 4 | 0.3557 | 0.3124 | 0.3560 | 0.3127 |
| De Lucca et al. (2026) Eq. (8), pub ($K_\nu=0.325$) | 1 | 0.3749 | 0.3882 | 0.3753 | 0.3886 |
| De Lucca et al. (2026) Eq. (8), TC-26 refit | 1 | 0.3446 | 0.4459 | 0.3449 | 0.4465 |
| Delabie et al. (2026) `TC-26(Bt)` [Table 4] | 5 | 0.2073 | 0.2407 | 0.2071 | 0.2405 |
| **Delabie et al. (2026) `TC-26(Bpol)` [Table 4]** | **5** | **0.1722** | 0.1873 | **0.1713** | 0.1860 |
| `M_3p(q^-2)` (fitted on ALL689) | 3 | 0.1847 | 0.1822 | 0.1840 | 0.1810 |
| `M_5p` (free $\alpha_q, \beta_h$, fitted on ALL689) | 5 | 0.1845 | **0.1813** | 0.1837 | **0.1800** |
| `M_3p(q^-2)` (fitted on SEL only) | 3 | 0.1769 | 0.1825 | 0.1756 | 0.1806 |
| `M_4p(q^-2)` (+ `V5L`, fitted on ALL689) | 4 | 0.1781 | 0.1770 | 0.1773 | 0.1758 |

On the high-density branch alone, `M_5p` and `M_3p(q^-2)` beat `TC-26(Bt)` on both metrics and achieve slightly lower `rel-RMSE` than `TC-26(Bpol)`, **but `TC-26(Bpol)` remains better on `log-RMSE`**. On core-radiation-subtracted $P_{\rm sep} = P_{\rm Lth} - P_{\rm rad,core}$ ($N=620$ total, `SEL450`, `LOW170`), `M_5p` / `M_3p(q^-2)` reach `ALL620 log-RMSE = 0.2376` / `0.2377` (vs `0.3345` for De Lucca 2-branch) and `SEL450 log-RMSE = 0.2116` / `0.2114`, `rel-RMSE = 0.2115` / `0.2112` (vs `0.2389` / `0.2773` for Delabie Eq. 6 `TC-26(Bt, Psep)` and `0.2005` / `0.2199` for a high-$n$-only `TC-26(Bpol, Psep)` refit).

### 3. Minimum-Density Benchmarks, Conditional Parameter Transfer, and Scope

- **Delabie et al. (2026) Table 1 ($N=16$, same 3 devices as TC-26; Table 1 not directly fitted)**: `M_5p` (`M_3p(q^-2)`) reduces `n_min log-RMSE` by **35%** (`0.129` / `0.130` vs `0.199` for De Lucca with fitted $K_n$ and Ryter), **but `P_min log-RMSE` (`0.274` / `0.273`) is worse than De Lucca's published formula (`0.244`)** (improving to `0.250` only with 3-class `M_4p`).
- **Conditional parameter-transfer diagnostics (post-selection caveat)**: Because the closure functional forms (`A1`–`A6`) were selected on the same 689 TC-26 points (with 6 fixed literature constants), held-out splits evaluate **conditional parameter transfer** within a post-selected model family rather than independent out-of-sample model-selection validation:
  - *LODO CV (both branches)*: fixed `M_3p(q^-2)` mean `0.2379` (AUG `0.1968`, C-Mod `0.2959` bias `+0.12`, JET HT `0.2210`); nested-fold refits give `0.2537` (`M_qfree`) and `0.2710` (`M_5p`), vs `0.2747` (`M_noemp`), `0.3039` (De Lucca 2-br), and `0.3710` (`Emp2br(Bp+Bt)`).
  - *Pure-D calibration $\to$ 6 JET H–T points (`100094/95/102`, binary fractions inferred from `PGASA`)*: with fixed $q_{95}^{-2}$, $M_{\rm harm}^{-1}$ gives `log-RMSE = 0.0579` (bias `+0.016`) vs `0.1543` (`+0.137`) for $M_\perp^{-1}$ (with $\alpha_q$ fitted on pure D only: `0.0657` vs `0.1692`). On the full 689-point DB, $M_{\rm harm}^{-1}$ and $M_\perp^{-1}$ differ by only `0.0002` (`0.2120` vs `0.2122`), and joint `M_6p` gives wide 95% bootstrap CIs ($\beta_h = +0.905$ $[-0.251, +1.829]$, $\beta_p = -0.009$ $[-0.938, +1.178]$, $P(\beta_h > \beta_p) = 82.5\%$).
  - *Zero-leakage held-out JET low-$n$ VT/CORNER ($N=16$, trained on the other 673 points)*: `log-RMSE = 0.3138` (bias `-0.215`, `R_vtc = 1.999`) vs `0.7779` (`-0.737`) for a naive $1.67\times$ high-$n$ multiplier.
- **Device scope**: Empirical evaluation is strictly limited to the **3 devices** of TC-26 (AUG, C-Mod, JET-ILW). WEST is **excluded** from validation (Delabie et al. 2026 Sec. 7 quotes only a single approximate operating point without equilibrium $R$ or $q_{95}$). ITER and SPARC numbers in `submission/SOLUTION.md` and `submission/verify.py` are unvalidated illustrative extrapolations under nominal inputs.

---

## Verified Sources

Every source below was directly downloaded, opened, and verified (full list in [`submission/SOLUTION.md`](submission/SOLUTION.md)):

1. B. De Lucca et al., *Theory for the Power Threshold of the L–H Transition in Tokamaks*, Phys. Rev. Lett. **137**, 205101 (2026), <https://doi.org/10.1103/rw25-wy15>, <https://arxiv.org/abs/2605.00624>.
2. E. Delabie et al., *Empirical scaling of the L–H threshold power for metal wall tokamaks using a multi-device database*, Nucl. Fusion **66**, 036016 (2026), <https://doi.org/10.1088/1741-4326/ae39f2> (and 689-row ITPA TC-26 CSV `nfae39f2supp2.csv`).
3. M. Yoshida et al., *Transport and confinement physics: Chapter 2 of the special issue: on the path to tokamak burning plasma operation*, Nucl. Fusion **65**, 033001 (2025), <https://doi.org/10.1088/1741-4326/ad8ced> (Sec. 7.1–7.8).
4. T. Eich, P. Manz, and the ASDEX Upgrade Team, *The separatrix operational space of ASDEX Upgrade due to interchange-drift-Alfvén turbulence*, Nucl. Fusion **61**, 086017 (2021), <https://doi.org/10.1088/1741-4326/ac0412> (cited solely for Sec. 4.1 Eq. 9 two-point SOL conduction geometry and $f_{\rm sep} \approx 1/3$).
5. G. Birkenmeier et al., *The role of isotope mass and transport for H-mode access in tritium containing plasmas at JET with ITER-like wall*, Plasma Phys. Control. Fusion **65**, 054001 (2023), <https://doi.org/10.1088/1361-6587/acc423>.
6. G. Birkenmeier et al., *The power threshold of H-mode access in mixed hydrogen–tritium and pure tritium plasmas at JET with ITER-like wall*, Nucl. Fusion **62**, 086005 (2022), <https://doi.org/10.1088/1741-4326/ac6d6b>.
7. E. R. Solano et al., *L-H transition studies in tritium and deuterium–tritium campaigns at JET with Be wall and W divertor*, Nucl. Fusion **63**, 112011 (2023), <https://doi.org/10.1088/1741-4326/acee12>.
8. C. Silva et al., *Effect of the divertor configuration on the JET edge radial electric field*, Nucl. Fusion **62**, 126057 (2022), <https://doi.org/10.1088/1741-4326/ac97f4>.

---

## Repository Contents & Reproduce

| File | Description |
| :--- | :--- |
| [`submission/SOLUTION.md`](submission/SOLUTION.md) | Authoritative full write-up (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`). |
| [`submission/verify.py`](submission/verify.py) | Standalone Python 3 verification suite embedding the unmodified 689-row TC-26 CSV (SHA-256 verified on load). |
| [`submission/CHANGES.md`](submission/CHANGES.md) | Full Revision Round 1 & Round 2 response log and metadata update checklist. |
| [`verify_output.txt`](verify_output.txt) | Captured stdout from running `python3 -I submission/verify.py`. |

To reproduce all numbers and assertions (Python 3 stdlib, `numpy`, `scipy`; zero network access; ~9 s):

```bash
python3 -I submission/verify.py
```

## Provenance

Initial submission produced by a worker of an agy swarm (`gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) under RSI-Harness (batch WBATCH-041), revised in Round 1 (RBATCH-003) and Round 2 to address all reviewer requests on Issue #11424. Coordinator logs are archived in `trace/` and `log.md`.
