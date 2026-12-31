# Revision Summary (`CHANGES.md`) — PC-006312 (Issue #14999)

This revision directly addresses both numbered reviewer requests on [issue #14999](https://github.com/OpenRSI-Foundation/physics-commons/issues/14999), updates `SOLUTION.md` and `verify.py` so every figure and claim is verified against primary sources, and corrects two citation titles discovered during direct source re-verification.

---

## Request 1: Revise the bias-removal analysis (`SOLUTION.md` Result item 1 and Table 3; `verify.py` HadGEM3 entries)

**Reviewer request:**
> *1. Please revise the bias-removal analysis (SOLUTION.md Result item 1 and Table 3; verify.py HadGEM3 entries): the HadGEM3-GC31-LL/MM fluxes include the maximum-likelihood offsets of Chapman et al. Table S4, so their differences from DePreSys are not diagnosed surface-flux biases. Using the Table S3 fluxes we obtain about +0.06/+0.03 Sv (LL) and -0.07/-0.07 Sv (MM), so either use diagnosed fluxes or remove these two cases, and restate the shift ranges, the sign of the Atlantic bias and the 3/5 count.*

### Root cause verified from Chapman et al. (2024)
Re-inspecting both the arXiv LaTeX source (`arXiv:2405.10929`) and the published Supporting Information PDF of Chapman et al. (2024, *Environ. Res. Commun.* 6:111003, DOI `10.1088/2515-7620/ad8f98`, Tables S3–S4, Eq. S7) confirms that:
- **Table S3** gives the directly diagnosed piControl (years 2000–2050) surface freshwater fluxes:
  - `HadGEM3-GC3.1-LL`: $F_N^0 = +0.5296$, $F_T^0 = -0.8022$, $F_S^0 = +0.9088$, $F_{IP}^0 = -0.6362\text{ Sv}$ ($F_{\mathrm{Atl}}^0 = -0.2726\text{ Sv}$).
  - `HadGEM3-GC3.1-MM`: $F_N^0 = +0.5996$, $F_T^0 = -0.7527$, $F_S^0 = +1.1260$, $F_{IP}^0 = -0.9729\text{ Sv}$ ($F_{\mathrm{Atl}}^0 = -0.1531\text{ Sv}$).
- **Table S4** gives maximum-likelihood tuning offsets ($\delta_{F_{SNor.}} = -0.1538, \delta_{F_{STrop.}} = +0.0686\text{ Sv}$ for LL; $-0.3197, -0.0393\text{ Sv}$ for MM) introduced to absorb equilibrium salinity offsets from the 3-box reduction with frozen $S_S, S_B$. They are **not** diagnosed GCM surface freshwater fluxes.

### Changes made in `verify.py` and `SOLUTION.md`
1. **Clean code separation (`verify.py`):** Separated `CHAPMAN_S3_LL_F` / `CHAPMAN_S3_MM_F` (Table S3 diagnosed fluxes, stored as `F_diag` and in `HADGEM3_S3_MODELS`) from `CHAPMAN_S4_LL_MLE` / `CHAPMAN_S4_MM_MLE` (Table S4 MLE offsets). Table 3a now uses **exclusively directly diagnosed Table S3 fluxes (`F_diag`)** for `HadGEM3-GC3.1-LL` and `HadGEM3-GC3.1-MM` (and Table 1 fluxes for `FAMOUS_A`, `FAMOUS_B`, `HadGEM2-AO`). Operating MLE baselines remain explicitly labeled in Section 1B/Tables 1–2 only for the standardized perturbation suite, with an explicit check verifying that standardized shifts (`I(+1.5)`, `CMIP6_hi`) differ by $\le 0.0027\text{ Sv}$ between raw Table S3 and MLE baselines.
2. **Before vs. after numbers for Table 3 (`F_diag` vs. `F_DePreSys`, where $F_{\mathrm{Atl}}^{\mathrm{DePreSys}} = -0.2120\text{ Sv}$):**

| Quantity | Previous (erroneously included Table S4 MLE offsets) | Revised (true Table S3 diagnosed fluxes, all 5 AOGCMs) | Revised (3 native Wood 2019 5-box AOGCMs only) |
|---|---|---|---|
| `HadGEM3-GC3.1-LL` $\Delta F_{\mathrm{Atl}}$ | $-0.1458\text{ Sv}$ | **$-0.0606\text{ Sv}$** | — |
| `HadGEM3-GC3.1-LL` $(\Delta H_{\mathrm{usn}}, \Delta H_{\mathrm{lsn}})$ | $(+0.1769, +0.1691)\text{ Sv}$ | **$(+0.0577, +0.0330)\text{ Sv}$** ($\approx +0.06/+0.03\text{ Sv}$) | — |
| `HadGEM3-GC3.1-MM` $\Delta F_{\mathrm{Atl}}$ | $-0.3001\text{ Sv}$ | **$+0.0589\text{ Sv}$ (sign flips positive!)** | — |
| `HadGEM3-GC3.1-MM` $(\Delta H_{\mathrm{usn}}, \Delta H_{\mathrm{lsn}})$ | $(+0.3282, +0.2894)\text{ Sv}$ | **$(-0.0679, -0.0701)\text{ Sv}$** ($\approx -0.07/-0.07\text{ Sv}$) | — |
| Sign of $\Delta F_{\mathrm{Atl}}$ | Claimed all 5/5 negative ($[-0.300, -0.127]\text{ Sv}$) | **Mixed sign: 4/5 negative, 1/5 positive** ($[-0.136, +0.059]\text{ Sv}$) | All 3/3 negative ($[-0.136, -0.127]\text{ Sv}$) |
| $\Delta H_{\mathrm{usn}}$ range (mean) | $[+0.177, +0.328]\text{ Sv}$ (mean $+0.228\text{ Sv}$) | **$[-0.068, +0.236]\text{ Sv}$ (mean $+0.125\text{ Sv}$)** | $[+0.199, +0.236]\text{ Sv}$ (mean $+0.212\text{ Sv}$) |
| $\Delta H_{\mathrm{lsn}}$ range (mean) | $[+0.169, +0.406]\text{ Sv}$ (mean $+0.289\text{ Sv}$) | **$[-0.070, +0.406]\text{ Sv}$ (mean $+0.190\text{ Sv}$)** | $[+0.258, +0.406]\text{ Sv}$ (mean $+0.329\text{ Sv}$) |
| Models crossing $H_{\mathrm{lsn}}=0$ (`ON-only` $\to$ `BISTABLE`) | `3/5` (`FAMOUS_A`, `HadGEM3-LL`, `HadGEM3-MM`) | **`1/5` (`FAMOUS_A` only)**; `0/2` HadGEM3 cross $H_{\mathrm{lsn}}=0$ | `1/3` (`FAMOUS_A` only) |

3. **Added two robustness checks (Table 3b in `verify.py` & `SOLUTION.md`):**
   - **MLE-anchored diagnosed-bias removal** ($\mathbf{F}^{\mathrm{MLE}} \to \mathbf{F}^{\mathrm{MLE}} - (\mathbf{F}^{\mathrm{S3}} - \mathbf{F}^{\mathrm{DePreSys}})$, keeping Table S4's structural offset fixed while removing only the diagnosed Table S3 flux bias): confirms nearly identical shifts of $(+0.0575, +0.0336)\text{ Sv}$ for LL and $(-0.0674, -0.0699)\text{ Sv}$ for MM, with both remaining `ON-only -> ON-only` (`0/2` zero crossings).
   - **Common-ocean diagnosed-flux injection into `DePreSys_1999_2008`** (eliminating the hosing-pattern mismatch between Chapman Table S3 and Wood Table 1): yields $\Delta H_{\mathrm{usn}} \in [-0.0768, +0.1958]\text{ Sv}$ (mean $+0.1105\text{ Sv}$) and $\Delta H_{\mathrm{lsn}} \in [-0.0983, +0.2219]\text{ Sv}$ (mean $+0.1175\text{ Sv}$), with the same sign for every model (`+0.0739/+0.0695` for LL; `-0.0768/-0.0983` for MM).

---

## Request 2: Correct the claim that flux biases turn intrinsically bistable models into spuriously monostable ones relative to DePreSys

**Reviewer request:**
> *2. Please correct or justify the statement in the same section that flux biases turn intrinsically bistable models into spuriously monostable ones: your DePreSys reference calibration itself has H_lsn = +0.127 Sv, which is monostable at H=0 by that criterion.*

### Diagnosis & changes made
1. **Retracted the contradictory claim** in `SOLUTION.md` Result item 1, Table 3, and Comparison item 3 (and removed the old `assert cross_zero_count == 3` in `verify.py`).
2. **Explicitly documented the DePreSys monostability audit (Table 3b in `verify.py`, Result item 1 & Comparison item 3 in `SOLUTION.md`):**
   - In Wood et al. (2019) Table 1, `DePreSys_1999_2008` itself has $H_{\mathrm{lsn}} = +0.1271\text{ Sv} > 0$ ($H_{\mathrm{usn}} = +0.2098\text{ Sv}$, $W = 0.0827\text{ Sv}$, $B_{\mathrm{ov}} = +0.036\text{ Sv}$), i.e., **monostable ON at $H=0$** by the $H_{\mathrm{lsn}} > 0$ criterion.
   - `verify.py` (Table 3b(iii)) isolates the proximate parameter driver: DePreSys's large calibrated northern gyre exchange $K_N = 17.07\text{ Sv}$ (compared to $4.73\text{–}6.58\text{ Sv}$ in all five pre-industrial AOGCMs). Reducing $K_N$ in DePreSys crosses $H_{\mathrm{lsn}} = 0$ at $K_N^* = 11.11\text{ Sv}$, and at an AOGCM-like $K_N = 5.50\text{ Sv}$ DePreSys becomes strongly bistable ($H_{\mathrm{lsn}} = -0.3238\text{ Sv}, H_{\mathrm{usn}} = +0.1166\text{ Sv}, W = 0.4404\text{ Sv}$).
   - Furthermore, replacing $\mathbf{F}^{\mathrm{diag}} \to \mathbf{F}^{\mathrm{DePreSys}}$ while retaining each AOGCM's own ocean parameters produces a hybrid state: only **1/5** (`FAMOUS_A`) crosses $H_{\mathrm{lsn}} = 0$ (`ON-only -> BISTABLE`), while **2/5** (`FAMOUS_B`, `HadGEM2-AO`) cross $H_{\mathrm{usn}} = 0$ into **`OFF-only`** ($H_{\mathrm{usn}} = -0.0146, -0.0324\text{ Sv}$), and imposing any of the 5 diagnosed flux vectors onto DePreSys's own ocean parameters keeps **5/5 `ON-only`** ($H_{\mathrm{lsn}} \in [+0.0287, +0.3490]\text{ Sv}$).
   - **Restated physical conclusion:** Relative to `DePreSys_1999_2008`, the 5-box flux swap does **not** demonstrate that surface-flux biases turn intrinsically bistable models into spuriously monostable ones; instead, it quantifies the isolated boundary shift from diagnosed flux differences and demonstrates **strong compensating biases between surface freshwater fluxes and internal ocean-transport parameters** ($K_N, K_S, T_S - T_0, \lambda, \gamma$). The monostable-vs.-bistable assessment against a bistable observational baseline ($F_{\mathrm{ovS}} < 0 \implies F_H^{(0)} < 0$) is cleanly separated into Section 3 (the 39-model CMIP6 reduced-budget analysis vs. GLORYS12V1 $F_H^{(0)} = -0.131\text{ Sv}$) and Section 4C (Liu et al. 2014), with explicit caveats regarding the structural offset between $F_H^{(0)}$ and $H_{\mathrm{lsn}}$.

---

## Additional Verification Corrections Made
- **Citation titles verified from opened primary documents:** Corrected Dijkstra & van Westen (2026, *Annu. Rev. Mar. Sci.* 18:23–46) title to *"The Probability of an AMOC Collapse Onset in the Twenty-First Century"*, and Chapman et al. (2024, *Environ. Res. Commun.* 6(11):111003, DOI `10.1088/2515-7620/ad8f98`) title to *"Quantifying risk of a noise-induced AMOC collapse from northern and tropical Atlantic Ocean variability"*.
- **Clarified `PHI_SCOMP` and E-CCM `ts`-box provenance:** Clarified in `verify.py` and `SOLUTION.md` that `PHI_SCOMP = (0.057, 0.183, 0.213, 0.547, 0)` is a standard global-ocean surface area partition ($\phi_A = 0.24$, consistent with Chapman Table S3 compensating ratios $-A_T:-A_S:-A_{IP}$ and bracketed over $\phi_A \in [0.20, 0.28]$), and documented the $+0.06\text{ Sv}$ Agulhas-entry `ts`–`s` exchange in E-CCM with an explicit assertion of Theorem 3 invariance on $E_A^1$.
- **Precision in wording:** Restricted the word "exact" strictly to the proved algebraic identities of Theorems 1–4.
