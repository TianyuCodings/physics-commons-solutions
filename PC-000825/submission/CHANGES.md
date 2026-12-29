# Summary of Revisions for PC-000825 (Issue #11652)

This revision directly addresses both reviewer requests from Physics Commons issue `#11652` (`<!-- pc-intake:revision-1 -->`).

---

## Request 1: Inconsistency in Table 1 Row (9) (`7 km basalt + 53 km harzburgite, 2 wt% H2O`)

**Reviewer request:**
> Please correct row (9) of Table 1 (7 km basalt + 53 km harzburgite, 2 wt% water): `verify.py` computes it with `include_comp_660_720=False`, unlike rows (4) to (8) and (10), and with that term switched on the same script gives 2/56 slabs at or below -1.1 MPa/K, 1/56 at or below -1.3 MPa/K and a median of -0.76 MPa/K instead of 25/56, 10/56 and -1.05 (or justify why this row alone should omit the term).

**Changes made:**
1. **Code fix in `verify.py` (Section 3A):** Changed row (9) (`+ DHMS-part 2.0 wt% H2O (t=0, 7+53 km hz)`) from `include_comp_660_720=False` to `include_comp_660_720=True`, making all compositionally layered configurations (rows 4–10) strictly consistent. Added explicit assertions for both the corrected primary row (9) values and the `comp=OFF` sensitivity audit across all layered rows (4)–(10), plus a check using Shen et al. (2026)'s exact 100-km lithosphere split (`7 + 53 + 40 km`, `h_lh_km=40.0`).
2. **Exact old vs. new numbers for Table 1 Row (9):**
   - **Old (`include_comp_660_720=False`, inconsistent):** $\gamma_{\text{eff}} \in [-1.70, -0.76]\,\text{MPa/K}$, median **$-1.05\,\text{MPa/K}$**, **25/56** $\le -1.1\,\text{MPa/K}$, **10/56** $\le -1.3\,\text{MPa/K}$.
   - **New (`include_comp_660_720=True`, consistent with rows 4–8 and 10):** $\gamma_{\text{eff}} \in [-1.45, -0.55]\,\text{MPa/K}$, median **$-0.76\,\text{MPa/K}$**, **2/56** $\le -1.1\,\text{MPa/K}$, **1/56** $\le -1.3\,\text{MPa/K}$.
   - **Check with Shen et al. (2026) `7 + 53 + 40 km` (`h_lh_km=40.0`, `comp=ON`):** $\gamma_{\text{eff}} \in [-1.44, -0.52]\,\text{MPa/K}$, median **$-0.75\,\text{MPa/K}$**, **2/56** $\le -1.1\,\text{MPa/K}$, **1/56** $\le -1.3\,\text{MPa/K}$.
3. **Full compositional transparency across Table 1:** Added companion columns in Table 1 (`SOLUTION.md`) reporting `include_comp_660_720=False` (phase-buoyancy only) and median $\Delta\gamma_{\text{comp}}$ for every layered row (4)–(10):
   - Near-pyrolitic `7+30 km` (rows 4, 5, 7, 8, 10): minimal shift ($\text{median }\Delta\gamma_{\text{comp}} = +0.02\,\text{MPa/K}$).
   - Oceanic plateau `20+30 km` (row 6): strongly upward ($\text{median }\Delta\gamma_{\text{comp}} = -0.55\,\text{MPa/K}$; $1/56 \to 38/56$ $\le -1.1$).
   - Harzburgite-heavy `7+53 km` (row 9): strongly downward ($I_{\text{comp,660-720}} = -105{,}600\,\text{kg m}^{-3}\,\text{km}^2$, $\text{median }\Delta\gamma_{\text{comp}} = +0.28\,\text{MPa/K}$; $25/56 \to 2/56$ $\le -1.1$), showing that thickening pure end-member harzburgite without adding basalt reduces rather than enhances equilibrium 660-km buoyancy.
4. **Propagated everywhere in `SOLUTION.md`:** Updated `## Result` (point 1), `## Which open part`, `## Derivation` (Sect. 1.1 & 1.3), `## Verification` (Table 1), and `## Comparison with known results`.

---

## Request 2: Buoyancy Deficit in Table 2 & Overclaim on the Two-Stage DHMS–NAM Relay

**Reviewer request:**
> Please either revise the claim that the two-stage relay gives sustained stagnation and bridges the dry cold-core problem, or show what supplies the missing support: your Table 2 gives a buoyancy ratio of only 50 to 74% from 10 to 40 Myr and below 100% at 60 Myr even with 2 wt% water (below 74% from 10 to 100 Myr with 1 wt%), whereas the Shi et al. (2026) argument you build on relies on near balance (about 97.5%).

**Changes made (both revising the claim AND quantitatively auditing the missing support):**
1. **Explicitly withdrew the overclaim throughout `SOLUTION.md`:**
   - **Old claim:** Claimed that the two-stage AB $\to$ DHMS-dehydration relay gives "sustained stagnation" and "bridges the incompatibility between Shi et al. (2026) and Zhu et al. (2026)."
   - **New claim:** Explicitly states that **the two-stage AB $\to$ DHMS-dehydration relay does *not* achieve Shi et al. (2026)'s static near-balance ($R \approx 97.5\%$) during Earth's observed $\le 60\,\text{Myr}$ transition-zone stagnation window** (Goes et al. 2017) and therefore **does not by itself sustain static stagnation or resolve the dry cold-core problem**.
   - Quantified the exact static shortfall in Table 2A and `verify.py` (Section 3B):
     - At **$2.0\,\text{wt\%}\,\text{H}_2\text{O}$** (Honshu): $R_{\text{w2}} = 73.5\%$ ($10\,\text{Myr}$), $54.6\%$ ($20\,\text{Myr}$), $50.5\%$ ($30\,\text{Myr}$ trough), $66.0\%$ ($40\,\text{Myr}$), and $89.8\%$ ($60\,\text{Myr}$)—leaving an uncompensated downward normal stress $\Delta\sigma_{\text{def}} = 17.2\text{--}27.6\,\text{MPa}$ ($10\text{--}40\,\text{Myr}$) and $4.8\,\text{MPa}$ ($60\,\text{Myr}$), mean $R = 65.7\%$ and mean deficit $19.2\,\text{MPa}$ over $10\text{--}60\,\text{Myr}$. $R_{\text{w2}}$ crosses $97.5\%$ only at **$67.9\,\text{Myr}$** ($100.0\%$ at **$70.6\,\text{Myr}$**), past the $\le 60\,\text{Myr}$ observed age limit of modern stagnant slabs.
     - At **$1.0\,\text{wt\%}\,\text{H}_2\text{O}$**: $R_{\text{w1}} = 33.3\%\text{--}73.5\%$ across $10\text{--}100\,\text{Myr}$ (mean $46.4\%$, mean deficit $29.1\,\text{MPa}$ over $10\text{--}60\,\text{Myr}$).
     - Confirmed the same $20\text{--}30\,\text{Myr}$ trough ($48.1\%\text{--}62.5\%$) and $<97.5\%$ ratio at $60\,\text{Myr}$ ($86.3\%\text{--}94.6\%$) across all five major cold stagnant slabs (Tonga, Honshu, S Kurile, Izu, Calabria).
2. **Exact two-term diagnosis of the shortfall vs. Shi et al. (2026)'s $97.5\%$:**
   - (i) **DHMS water sequestration (Zhu et al. 2026):** Without DHMS sequestration, uniform $2\,\text{wt\%}\,\text{H}_2\text{O}$ yields $R_{\text{noDHMS2}} = 122.0\%\text{--}181.3\%$ across $10\text{--}60\,\text{Myr}$.
   - (ii) **Stratified 3-layer MTZ compositional load vs. Shi et al.'s pure-harzburgite column:** A 3-layer slab (`7+30+63 km`) has near-zero MTZ compositional offset ($-88.0\,\text{kg m}^{-3}\,\text{km}$ discrete / $-44.0$ continuum) versus $-2200.0\,\text{kg m}^{-3}\,\text{km}$ for Shi et al.'s 100-km pure-harzburgite slab ($+2112\,\text{kg m}^{-3}\,\text{km}$ heavier). Even in the pure-harzburgite limit, DHMS sequestration still opens a $20\text{--}30\,\text{Myr}$ trough below $97.5\%$ ($R_{\text{phz,w2}} = 81.3\%\text{--}84.4\%$; $R_{\text{phz,w1}} = 53.7\%\text{--}72.3\%$).
3. **Quantified what supplies (and fails to supply) the missing $26\text{--}50\%$ support (`verify.py` Section 3C, `SOLUTION.md` Sect. 1.4 & Table 2B):**
   - **Dynamic viscous support (lower-mantle viscosity jump $\Delta\eta = 20\text{--}50$ + stiff slab):** Demonstrated that Agrusta et al. (2017)'s mobile-trench stagnation threshold ($\gamma_{\text{crit,pyr}} = -1.1$ to $-1.3\,\text{MPa/K}$ at $\Delta\eta = 30$) corresponds on Honshu to only $R_{\text{Agr}} = 60.0\%\text{--}76.4\%$ ($67.2\%$ mean at $-1.2\,\text{MPa/K}$, leaving $17.8\,\text{MPa}$ supported viscously). Added an exact 3-layer finite-mantle 2D incompressible Stokes Rayleigh–Taylor eigenvalue solver (verified against 3 analytical limits) in `verify.py` showing that at $\eta_{\text{UM}} = 10^{21}\,\text{Pa s}$, $\Delta\eta = 30$, $\eta_s = 10^{23}\,\text{Pa s}$:
     - Trough ($30\,\text{Myr}$, $27.6\,\text{MPa}$) e-folding time $\tau_e = \mathbf{102.8\,\text{Myr}}$ ($\mathbf{138.8\,\text{Myr}}$ at Honshu's $1600\,\text{km}$ flat length), exceeding the $\sim 20\text{--}30\,\text{Myr}$ trough duration (versus $24.9\,\text{Myr}$ with $\Delta\eta = 1$).
     - Integrated $0\text{--}60\,\text{Myr}$ linear RT growth exponent **$N_{60} = 0.36$** ($0.27$ at $1600\,\text{km}$) for DHMS $2\,\text{wt\%}\,\text{H}_2\text{O}$ closely matches Agrusta et al.'s $-1.2\,\text{MPa/K}$ benchmark (**$N_{60} = 0.38$** [$0.28$]), whereas $1\,\text{wt\%}$ DHMS ($0.54$), dry RBP+AB ($0.71$), $R=0$ ($1.20$), and $\Delta\eta = 1$ ($1.49\text{--}4.97$) permit substantially faster destabilization.
     - Explicitly noted the caveats: viscous closure still requires high hydration ($\sim 2\,\text{wt\%}$, Zhu et al.'s ceiling) plus $\Delta\eta = 20\text{--}50$ and a stiff slab; $2\,\text{wt\%}$ still dips transiently below $R_{\text{Agr}}$ at $20\text{--}30\,\text{Myr}$ ($50.5\text{--}54.6\%$ vs. $61.6\text{--}74.1\%$); $1\,\text{wt\%}$ stays below $R_{\text{Agr}}$ across $20\text{--}60\,\text{Myr}$; and linear 2D RT neglects nonlinear leading-edge runaway and slab weakening.
   - **Secondary mineralogical candidates audited:** Segregated basalt in 660–720 km ($f=0.75, h=10\text{--}20\,\text{km}$) adds $+34.8\%\text{--}69.6\%$ only locally inside Shi et al.'s 400-km pocket ($f < 0.4$ elsewhere); lower-Mg/Si lherzolite dehydration ($1173\text{--}1373\,\text{K}$) lifts $30\text{--}60\,\text{Myr}$ support ($64.8\%\text{--}98.6\%$) at the expense of low $0\text{--}20\,\text{Myr}$ support ($46.0\text{--}47.6\%$); opx-AB vanishes by $30\,\text{Myr}$; dry MOW disappears before $10\,\text{Myr}$.

---

## Additional Quality & Provenance Cleanups
- Removed unreferenced/unopened source Cerpa et al. (2026) from `## Sources` so every single listed source was directly downloaded, opened, and verified.
- Softened wording ("zero-free-parameter" $\to$ "fixed published parameters / no fitted regression weights") for strict scientific precision.
- Updated `## Comparison with known results` to reference issue `#11652`.
- Re-verified `verify.py` offline from `/tmp` (`python3 -W error`): exits `0` in $< 35\,\text{s}$ with all assertions passing and 100% numerical agreement with `SOLUTION.md` and `CHANGES.md`.
