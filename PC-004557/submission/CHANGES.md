# Revision Summary — PC-004557 (Issue #11783)

This revision addresses both reviewer requests on Physics Commons issue `#11783` cleanly, quantitatively, and conservatively across `SOLUTION.md` and `verify.py`.

## Reviewer Request 1: Remove `FP-PIMC (anch.)` from statistical tables and fix independent benchmark count/spread

> *Reviewer request:* "Please remove the 'FP-PIMC (anch.)' rows from the statistical tables, or label them clearly as iFPEOS shifted by a single constant (+0.0081) obtained at 594 GPa, and do not count them as an independent benchmark: your FP-PIMC Hugoniot points start above the highest shot (551.5 GPa), so the 4.254-4.271 values quoted at shot pressures, and their inclusion among the four benchmarks said to 'agree within ±0.4%', are not independent FP-PIMC results."

### Changes made
1. **Removed `FP-PIMC (anch.)` / `FP-PIMC (FB23-anch)` completely** from `eval_models()` and all shot-pressure statistical tables in `verify.py` (Test 5) and `SOLUTION.md` (`## Result`, `## Derivation` Sec. 3, `## Verification`, and `## Comparison with known results` Table Regime A). No anchored or shifted iFPEOS curve is presented at shot pressures.
2. **Corrected the independent-benchmark count and spread at shot pressures ($341.5\text{--}551.5\text{ GPa}$)** to ONLY the **three** genuinely independent converged thermal-XC / PIMC benchmarks directly covering those pressures (`KDT16(128)`, `iFPEOS`, `FPEOS RPIMC`), and moved the direct **four**-independent-benchmark comparison (including unrestricted FP-PIMC of Filinov & Bonitz 2023) strictly to $P \ge 594.38\text{ GPa}$ where FP-PIMC Hugoniot points actually exist (with an explicit assertion `P594 > 551.50` in `verify.py` Test 4).

### Exact Old vs. New Numbers (Request 1)
| Quantity | Previous submission | Revised submission |
|---|---|---|
| `FP-PIMC (anch.)` row in High-$P$ statistical table | Included (`+0.0837 +/- 0.0903` D17, `-0.0162 +/- 0.1224` G26) | **Removed** (not evaluated at shot pressures $P \le 551.5\text{ GPa}$) |
| Quoted FP-PIMC range at shot pressures | `4.254-4.271` (shifted iFPEOS) | **Removed** |
| Independent converged benchmarks at shot pressures ($341.5\text{--}551.5\text{ GPa}$) | Counted 4 (incl. anchored FP-PIMC); quoted `+/-0.4%` (`+/-0.017`) | **3 independent benchmarks** (`KDT16(128)` $4.240\text{--}4.243$, `iFPEOS` $4.247\text{--}4.263$, `FPEOS RPIMC` $4.273\text{--}4.291$): max half-spread **$\pm 0.58\%$ ($\pm 0.0246$)** across all 4 high-$P$ shots, and **$\pm 0.39\%$ ($\pm 0.0168$)** at $495\text{--}552\text{ GPa}$ |
| Direct 4-independent-benchmark comparison including unrestricted FP-PIMC | Conflated with shot pressures | Strictly at **$P = 594.38 \pm 0.41\text{ GPa}$** ($T=125\text{ kK}, \rho_0 = 0.173\text{ g/cm}^3$): `KDT16(128)` $= 4.2401$, `iFPEOS` $= 4.2443$, direct `FP-PIMC` $= 4.2524 \pm 0.0042$, `FPEOS RPIMC` $= 4.2736$ (half-spread **$\pm 0.39\%$**, $\pm 0.0168$); plus $P = 926.68\text{ GPa}$ (`FP-PIMC` $4.2475 \pm 0.0035$ vs `FPEOS RPIMC` $4.2550$, diff $-0.0074$ / $-0.17\%$) |

---

## Reviewer Request 2: Narrow headline claim and state plainly that correlated data do not distinguish thermal-XC models from ground-state PBE

> *Reviewer request:* "Please narrow the headline claim that the discrepancy is quantitatively resolved: your own test also fails to reject 64-atom ground-state PBE without thermal XC (four high-pressure shots, 2017 standard: p = 0.076, chi-square p = 0.50), so say plainly that the data with correlated errors do not distinguish these models and that a non-significant residual does not by itself show that thermal XC accounts for the gap."

### Changes made
1. **Withdrew the "quantitatively resolve" headline claim** throughout `SOLUTION.md` (`## Result`, `## Claim`, `## Which open part`, `## Derivation`, and `## Comparison with known results`) and downgraded `## Claim` from `improvement of the published record` to **`partial result`**.
2. **Stated plainly in `## Result`, `## Which open part`, `## Derivation` Sec. 4, and `## Comparison with known results`** that even 64-atom ground-state PBE without thermal XC is not rejected at $\alpha = 0.05$ once correlated quartz uncertainties are propagated (4 high-$P$ shots, D17: $+0.1600 \pm 0.0903$, $z = +1.77, p_z = 0.076, \chi^2/4 = 0.84, p_{\chi^2} = 0.502$; all 10 shots, D17: $z = +1.64, p_z = 0.101, p_{\chi^2} = 0.943$; G26 4 high-$P$ shots: $z = +0.50, p_z = 0.618, p_{\chi^2} = 0.899$), that the data with correlated errors do **not** distinguish thermal-XC models from ground-state PBE, and that a non-significant residual does not by itself show that thermal XC accounts for the gap.
3. **Added Test 8 in `verify.py` and a dedicated Pairwise Model-Discrimination Power & $3\sigma$ Precision table in `SOLUTION.md`** computing exact $\Delta\chi^2$, zero-free-parameter Bayes factors $B_{AB}$, Neyman–Pearson Mahalanobis separations $d_{\text{Mah}}$ (both full correlated and statistical-only $d_{\text{stat}}$), two-sided $\alpha=0.05$ statistical power, and exact $3\sigma$ uncertainty / $\sigma_{\Gamma_{\text{eff}}}$ precision requirements across 7 model pairs under both D17 and G26.

### Exact Old vs. New Numbers & Claims (Request 2)
| Item | Previous submission | Revised submission |
|---|---|---|
| Headline opening in `## Result` | *"We quantitatively resolve the theoretical, statistical, and uncertainty-propagation decomposition..."* | Explicitly states analysis **does not claim experimental resolution by thermal XC**; data with correlated errors fail to reject PBE(64) ($p_z = 0.076, p_{\chi^2} = 0.502$) and **do not distinguish** thermal-XC models from ground-state PBE |
| `## Claim` classification | `improvement of the published record` | **`partial result`** |
| Pure thermal XC (`KDT16(64)` vs `PBE(64)`, 4 high-$P$ shots, $\overline{\Delta\eta} = +0.0281$) | Not quantified via pairwise discrimination | **D17:** $\Delta\chi^2 = +1.09$, $B = 1.73$, $d_{\text{Mah}} = 0.34\sigma$ ($d_{\text{stat}} = 0.71\sigma$), Power$_{5\%} = 6.3\%$; **G26:** $\Delta\chi^2 = +0.35$, $B = 1.19$, $d_{\text{Mah}} = 0.24\sigma$, Power$_{5\%} = 5.7\%$. **$3\sigma$ requires:** $8.9\times$ (D17) / $12.3\times$ (G26) uncertainty reduction ($\sigma_{\text{GLS}} \le 0.0094$, $\sigma_{\Gamma_{\text{eff}}} \le 0.0043$ D17 / $0.0035$ G26) |
| Full model contrast (`iFPEOS` vs `PBE(64)`, 4 high-$P$ shots, $\overline{\Delta\eta} = +0.0684$) | Not quantified via pairwise discrimination | **D17:** $\Delta\chi^2 = +2.07$, $B = 2.81$, $d_{\text{Mah}} = 0.76\sigma$ ($d_{\text{stat}} = 1.61\sigma$), Power$_{5\%} = 11.8\%$; **G26:** $\Delta\chi^2 = +0.15$, $B = 1.08$, $d_{\text{Mah}} = 0.57\sigma$, Power$_{5\%} = 8.8\%$. **$3\sigma$ requires:** $4.0\times$ (D17) / $5.3\times$ (G26) reduction ($\sigma_{\text{GLS}} \le 0.0228$, $\sigma_{\Gamma_{\text{eff}}} \le 0.0104$ D17 / $0.0087$ G26) |
| `iFPEOS` vs `PBE(FS-corr est.)` (4 high-$P$ shots, $\overline{\Delta\eta} = +0.0419$) | Not quantified via pairwise discrimination | **D17:** $\Delta\chi^2 = +1.11$, $B = 1.74$, $d_{\text{Mah}} = 0.46\sigma$, Power$_{5\%} = 7.5\%$; **G26:** $\Delta\chi^2 = -0.03$, $B = 0.99$, $d_{\text{Mah}} = 0.36\sigma$, Power$_{5\%} = 6.5\%$ |
