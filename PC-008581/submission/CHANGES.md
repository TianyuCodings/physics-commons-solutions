# Changes Addressing Reviewer Requests on Issue #15175 (PC-008581)

Each of the three numbered reviewer requests on [issue #15175](https://github.com/OpenRSI-Foundation/physics-commons/issues/15175) has been addressed through new derivations, code revisions in `verify.py`, expanded benchmarks, and revised claims in `SOLUTION.md`.

---

## Request 1: Revise the "closed-form probability ... no free fitting parameters" claim, derive/test the five un-derived factors (`2.5`, `1.5`, `0.15`, `1.8`, `0.35`), and report error on out-of-sample transitional clusters

### What changed
1. **Honest characterization of semi-analytic vs. closed-form components (`Result` item 2, `Which open part`, `Derivation` §4):**
   - Withdrew the claim that the primary probability formula is "closed-form ... with no free fitting parameters" (and avoided "parameter-free", explicitly documenting all remaining physical/numerical approximations).
   - Explicitly stated that while the coupled gas/stellar-mass-loss/Hénon evolution ODEs, heating growth budget $\mathcal{M}_{\rm max,heat}$, merger-weighted harmonic-mean companion mass $\bar m_2$, BH conservation law, interloper reserve, and parabolic radial-DF asymptote ($C_{\rm DF,\infty}=9.2362$) are analytical, our primary predictor (`predict_nsc_semianalytic`) is **semi-analytic**, coupling those equations to a pre-simulated single-seed Monte Carlo recoil-chain library ($25{,}000$ chains; $12{,}000$ in non-fiducial 1,728-model factorial cells) for step-by-step kicks, masses, and failed-chain statistics.
   - Separately implemented and benchmarked a **strictly closed-form log-tail Weibull approximation** (`predict_nsc_weibull_closed`, zero per-step MC table lookup at evaluation time, with its explicit analytical step-count/DF-split proxies disclosed in Derivation §4), and diagnosed why the previous linear-space Weibull fit failed by $63\text{--}404\times$ in the low-probability multi-trial tail ($v = 220\,\mathrm{km\,s^{-1}}$, fiducial $\chi_0 \in [0, 0.1]$: MC $0.0049$ vs. linear Weibull $0.000043$ [$113\times$ low] vs. log-tail Weibull $0.0050$).
2. **Replacement and physical derivation of all five heuristic multipliers (`2.5`, `1.5`, `0.15`, `1.8`, `0.35`) plus accretion constants (`2.0`, `1.4`) (`Derivation` §4, `verify.py` §4):**
   - **`2.5`, `1.5` (gauntlet midpoint) & `2.0`, `1.4` (accretion scaling):** Replaced by step-by-step propagation through the first $k_{\rm rec}=16$ merger generations along the evolving heating clock $\Phi(t) = \int \dot E^{4/5}\,dt$ (keying active steps on $\tilde\tau_k > 0$ so zero-kick equal-mass non-spinning mergers are never skipped), evaluating instantaneous $v_{\rm esc}(t_k^{\rm mrg})$, instantaneous radial DF return $t_{\rm DF}(v_k/v_{\rm esc}, m_k)$, and core-only Bondi/Eddington accretion over hardening intervals $[t_{k-1}^{\rm ret}, t_k^{\rm mrg}]$ with leading-order symmetric-mass-ratio recoil scaling $[\eta(q_k/A_k)/\eta(q_k)]^2$. Also replaced the coarse initial time step ($2\times 10^{-3}\Delta t$) with a relaxation-time-resolved grid $\Delta t_{\min} = \min(2\times 10^{-3}\Delta t, 0.05\tau_{\rm rh,0}, 0.1\tau_{\rm ge})$ and computed the merger-weighted companion mass $\bar m_2$ analytically via 8-point Gauss–Legendre quadrature over $[m_{2\rm g}, m_{\rm target}]$.
   - **`0.15` (failed-chain mass-growth duration):** Replaced by the derived expectation $\tilde{\tau}_{\rm fail}(v_{\rm esc}) = \mathbb{E}_{\rm fail}[\sum_{j=1}^{k_{\rm fail}} (m_1^{(j)}m_2^{(j)})^{3/5}(m_1^{(j)}+m_2^{(j)})^{-1/5}/\tau_{\rm ref}]$.
   - **`1.8` (BH depletion per step):** Replaced by BH number conservation $\Delta N_{\rm BH} = N_{3,\rm ej} + 2(1 - f_{\rm GW}) + f_{\rm GW}(1 + 1/\bar k_{\rm fail})$.
   - **`0.35` (interloper reserve factor):** Replaced by 8-point Gauss–Legendre integration of $[1 + N_{3,\rm ej}(M)]/(0.95\bar m_2)$ over $M \in [m_{1\rm g}, m_{\rm target}]$, using center-of-mass momentum conservation $a_{\rm ej,3} = a_{\rm ej}/q_3^2$ (Antonini et al. 2019 Eq. 27) consistently in both semi-analytic and MC models (with remaining approximations $k_{\rm rec}=16$, $0.95\,\bar m_2$, and $f_{\rm GW}^2$ explicitly disclosed in Derivation §4).
3. **Ablation test & out-of-sample transitional validation (`Verification`, `verify.py` §5a–5c):**
   - Added a factor-by-factor ablation table of the five previous constants on the 37 clusters (separately testing `1.8 -> 1.0`, `1.8 -> 2.0`, `0.35 -> 0.0`, and `0.35 -> 1.0`) plus 5 low-mass reservoir-limited clusters ($3\times 10^5\text{--}10^6\,M_\odot$).
   - Built a **28-cluster out-of-sample transitional benchmark** completely disjoint from the original 37 clusters ($8{,}400$ full evolving MC realizations spanning mass, density, metallicity, spin, gas fraction/expulsion/Eddington accretion, available time $3\text{--}10\,\mathrm{Gyr}$, potentials, pairings including $m_2^{6.7}$, recoils, and evolution modes).

### Old vs. New Numbers (Request 1)
| Metric | Previous Heuristic Model | New Derived Semi-Analytic (No Fitted Multipliers) | Strictly Closed-Form Log-Tail Weibull |
|---|---:|---:|---:|
| Original 37 clusters: overall MAE | `0.0309` (`0.0300` in revised lib) | **`0.0185`** | `0.0397` |
| Original 37 clusters: transitional MAE ($0.05 \le P \le 0.95$) | `0.0749` (`0.0723`, $N=13$) | **`0.0391`** ($N=14$; `0.0422` MC-only $N=11$) | `0.1046` ($N=13$) |
| Original 37 clusters: max absolute error | `0.2725` (`0.2714`) | **`0.0899`** | `0.4223` |
| `Gas_t500_f0` ($P_{\rm MC}=0.510$) / `Gas_t500_f1` ($P_{\rm MC}=1.000$) | `0.783` (`0.781`) / `0.917` | **`0.446`** / **`1.000`** | — |
| Low-mass reservoir-limited MAE ($3\times 10^5\text{--}10^6\,M_\odot$, 5 clusters) | `0.1061` (max `0.352`) | **`0.0348`** | — |
| **Out-of-sample 28 clusters**: overall MAE / RMSE / Max | `0.0950` / `0.1163` / `0.2986` | **`0.0353`** / **`0.0543`** / **`0.1739`** | `0.1113` / `0.1562` / `0.4155` |
| **Out-of-sample strictly transitional ($0.05 \le P_{\rm MC} \le 0.95$, $N=24$)**: MAE / RMSE / Bias / Max | `0.1021` / `0.1208` / `+0.0643` / `0.2986` | **`0.0375`** / **`0.0566`** / **`-0.0105`** / **`0.1739`** | `0.1123` / `0.1554` / `-0.0081` / `0.4155` |

---

## Request 2: Correct or qualify the "model-robust" claim (threshold ensemble and real-NSC fractions)

### What changed
1. **Replaced the unqualified "model-robust" claim with a nested 108 $\to$ 1,728-model factorial ensemble and balanced-factorial ANOVA decomposition (`Result` item 3, `Verification`, `verify.py` §6e):**
   - Explicitly included **all four previously omitted axes**: cluster evolution / stellar wind retention (`static`, `henon_only` $\nu_{\rm se}=0$, partial retention $\nu_{\rm se}=0.035$, full mass loss $\nu_{\rm se}=0.07$), steep pairing (`m2_6.7`, core-segregated model motivated by Islam et al. 2026 Model A), metallicity ($Z \in \{2\times 10^{-4}, 2\times 10^{-3}, 2\times 10^{-2}\}$), and cluster-averaged virial escape speed (`plummer_virial` $2\sigma_{\rm 3D}$).
   - Computed an orthogonal main-effect ANOVA variance decomposition (first-order Sobol indices) of $\ln v_{0,50}$ across all 1,728 models showing that **89.0% of the total threshold variance** resides in the three axes whose dominant levels were excluded (`ev` $49.2\%$, `pair` $25.3\%$ [$25.2\%$ `m2_6.7` vs. `sum4`/`random`], `pot` $14.5\%$ [$13.4\%$ virial $2\sigma_{\rm 3D}$ vs. central potentials, only $1.1\%$ within central]; plus `Z` $2.6\%$), while recoil (`0.7%`), DF at $10^7\,M_\odot$ (`0.1%`), and full-reservoir birth spin (`4.1%`) are subdominant; the 7 main effects sum to $96.4\%$ with $3.6\%$ in interactions (led by `pair x Z` at $2.8\%$).
   - Restated the tight $\pm 5.9\%$ IQR explicitly as **conditional** on fixed $\nu_{\rm se}=0.07$, $Z=0.002$, central potentials, and `sum4`/`random` pairing, and quoted the full physical evolving envelope ($\pm 18.9\%$ IQR, $3.01\times$ full span) and grand 7-axis envelope ($\pm 22.3\%$ IQR, $3.76\times$ full span).
2. **Qualified real-NSC fractions with unconditional ranges, expanded 11-prescription brackets, and self-consistent $\nu_{\rm se}$ coupling (`Result` item 6, `verify.py` §8a–8b):**
   - Led with the **full unconditional bracket** across all 3 birth-structure conversions and all 11 prescriptions (adding $Z=2\times 10^{-4}$, `m2_6.7`, and `plummer_virial` to the prior 6-prescription core).
   - Restated `present_day`, `se_birth`, and `henon_birth_10Gyr` explicitly as conditional estimates, quantified `r_h_floor` sensitivity ($0.5/0.2/0.1\,\mathrm{pc}$), and showed that self-consistent forward–backward $\nu_{\rm se} \in \{0, 0.035, 0.07\}$ coupling stabilizes the `se_birth` fiducial fraction ($5.7\%\text{--}7.7\%$ on Neumayer+ 2020; $8.4\%\text{--}11.4\%$ on Georgiev+ 2016).

### Old vs. New Numbers (Request 2)
| Quantity | Previous Submission | Revised Submission |
|---|---|---|
| $M_{\rm cl,0}=10^7\,M_\odot$ conditional 108-model core ($v_{0,50}$ med / IQR / full) | `201.6` / `[190.9, 213.5]` ($\pm 5.6\%$) / `[169.3, 239.4]` | **`204.7`** / **`[193.3, 217.3]` ($\pm 5.9\%$)** / **`[170.8, 241.1]`** (explicitly conditional) |
| + $Z \in [2\times 10^{-4}, 2\times 10^{-2}]$ (216 models) | Omitted from ensemble | **`210.7`** / **`[194.9, 226.7]` ($\pm 7.5\%$)** / **`[167.3, 276.0]`** |
| + Steep pairing `m2_6.7` (324 models, central pot, $\nu_{\rm se}=0.07$) | Omitted from ensemble | **`226.8`** / **`[203.0, 265.5]` ($\pm 13.8\%$)** / **`[167.3, 316.5]`** |
| Physical evolving central-pot ensemble ($\nu_{\rm se} \in \{0, 0.035, 0.07\}$, 972 models) | Omitted from ensemble | **`186.6`** / **`[153.1, 223.7]` ($\pm 18.9\%$)** / **`[105.3, 316.5]`** ($3.01\times$) |
| Grand 7-axis factorial ensemble (incl. `static` & `plummer_virial`, 1,728 models) | Omitted from ensemble | **`181.2`** / **`[145.7, 226.7]` ($\pm 22.3\%$)** / **`[100.3, 377.6]`** ($3.76\times$) |
| Neumayer+ 2020 ($N=120$) headline real-NSC fraction | `7.9%` (`[4.5%, 13.0%]` `se_birth`; `0.9%..24.1%` in sub-bullets) | Unconditional **`[0.0%, 24.4%]`** across 3 conversions & 11 prescriptions; conditional `se_birth` fiducial **`7.7%`** (central `[3.4%, 13.4%]`, full `[2.6%, 13.4%]`; consistent $\nu_{\rm se} \in [0, 0.07]$: **`5.7%–7.7%`**) |
| Georgiev+ 2016 ($N=227$) headline real-NSC fraction | `12.0%` (`[5.5%, 15.5%]` `se_birth`; `1.1%..32.6%` in sub-bullets) | Unconditional **`[0.4%, 32.7%]`** (up to `34.2%` at `r_h_floor=0.1 pc`); conditional `se_birth` fiducial **`11.4%`** (central `[4.2%, 15.8%]`, full `[3.3%, 15.8%]`; consistent $\nu_{\rm se} \in [0, 0.07]$: **`8.4%–11.4%`**) |

---

## Request 3: Report and explain Fragione et al. (2022) mismatches (`0.023%` vs. `1.1e-3` for Model 1E; `0.037%` vs. `0` for Model 8) or withdraw quantitative reconciliation

### What changed
1. **Explicitly withdrew the quantitative reconciliation claim (`Comparison with known results` item 2, `verify.py` §7):**
   - Explicitly reported both previous mismatches (`0.023%` / `2.28e-4` vs. `1.1e-3` for Model 1E — no longer omitted — and `0.037%` / `3.74e-4` vs. `0` for Model 8).
2. **Diagnosed both earlier implementation errors and irreducible model differences (`verify.py` §7a–7b):**
   - Directly opened and checked Fragione et al. (2022, `arXiv:2107.04639`): their Model 1E (Section III.1.5, Eqs. 32–37) uses **constant-mass Hénon evolution ($\nu_{\rm se}=0$)**, whereas our previous Section 7 erroneously applied stellar mass loss (`henon_se_gas`, $\nu_{\rm se}=0.07$); our previous Section 7 also used $Z=0.002$ and $1000\,M_\odot$ (vs. Table 2's $Z=10^{-4}$ and column header $>800\,M_\odot$), offset $\log M_{\rm CL}$ by $-0.165\,\mathrm{dex}$ relative to Eq. (8), and multiplied Eq. (9)'s $r_{\rm h}$ by $4/3$.
   - Added a direct $10^4$-realization Monte Carlo diagnostic (`run_fragione_direct_mc` in `verify.py` §7b) implementing Fragione et al.'s Eqs. (7)–(9), (15)–(25) (Model 1 local core hardening), and (32)–(37) (Model 1E constant-mass Hénon hardening) across both scatter interpretations and both Eq. (3) escape-speed prefactors ($\kappa_\Phi=1.8049$ vs. $2.4110$), plus standard vs. index-inverted Eqs. (26)–(31).
   - Demonstrated that without Fragione et al.'s private `SSE` $Z=10^{-4}$ PPISN BH mass/spin tables, galaxy-mass cutoffs, scatter convention, and Eq. (3)/Eqs. (26–31) implementation choices, single-seed rates span `0` to `5.2e-3` (and $f(>100\,M_\odot)$ stays $5.3\times 10^{-3}\text{--}1.4\times 10^{-2}$ vs. their `1.4e-1`), so only a qualitative/order-of-magnitude explanation of their suppression mechanisms is claimed.

### Old vs. New Numbers (Request 3)
| Fragione+ (2022) Table 2 Model | Published Table 2 ($>800\,M_\odot$) | Previous Submission §7 | Direct Diagnostic MC (`fullscatter`, SO Eq. 3 $\kappa=1.805$ / printed $50\,\mathrm{km\,s^{-1}}$ $\kappa=2.411$) | Direct Diagnostic MC (`fitscatter`) |
|---|---:|---:|---:|---:|
| Model 1 (static, $\chi_0=0$) | `2.9e-3` | `1.79e-3` (`0.179%`) | **`2.10e-3`** / **`5.20e-3`** ($f_{>100}=5.3\times 10^{-3}$ / $1.4\times 10^{-2}$ vs. `1.4e-1`) | `0.00e+00` |
| Model 1E (evolving, $\chi_0=0$) | `1.1e-3` | `2.28e-4` (`0.023%`, omitted in old text; had SE mass-loss bug) | **`1.20e-3`** / **`3.90e-3`** (constant-mass Hénon Eqs. 32–37) | `0.00e+00` |
| Model 8 (static, high-spin) | `0` ($<10^{-4}$) | `3.74e-4` (`0.037%`, std HLZ) | std HLZ: **`5.00e-4`** / **`1.00e-3`**; inv HLZ: **`3.00e-4`** / **`4.00e-4`** | `0.00e+00` |

---

## Additional Citation & Equation-Reference Corrections (Verified Directly Against Opened Sources)
- Corrected Antonini et al. (2019) equation references: $v_{\rm esc,0}$ is **Eq. (6)** (not Eq. 1), recoil formulas are **Eqs. (23)–(26)** (not 23–25), and interloper ejection separation is $a_3 = a_{\rm ej}/q_3^2$ (**Eq. 27**, implemented in both analytic and MC code).
- Corrected Fragione et al. (2022) equation references: both Stone–Ostriker $v_{\rm esc}$ forms are in **Eq. (3)** (not Eq. 4), and recoil formulas are **Eqs. (26)–(31)** (not 16–20).
- Corrected Atallah et al. (2023) radial-DF orbit-averaging reference to **Eqs. (24)–(27)** (not 21–24).
- Corrected Islam & Wadekar (2025, `2511.11536v2`) reference to **Figure 6** (removing inaccurate "Eq. 2 / Fig. 7" reference) and verified exact titles for all 18 opened sources in `## Sources` (removing 3 uninspected/unused citations and adding Barausse & Rezzolla 2009 `0904.2577` actually used in `verify.py`).
