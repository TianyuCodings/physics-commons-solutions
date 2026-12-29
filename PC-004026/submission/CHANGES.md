# Revision Summary (`CHANGES.md`) — PC-004026 (Issue #11761)

This revision addresses all three numbered reviewer requests on Physics Commons Issue #11761 (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py` accordingly, and audits every cited source directly from downloaded primary texts.

---

## Reviewer Request 1: Reconciling the Four-Regime Classification with the $0.076\,M_\odot$ Hydrostatic Envelope Ceiling & Eliminating Hardcoded Regime Labels

**Reviewer comment:**
> 1. Please reconcile the four-regime classification with your own envelope ceiling: Regime I (subsurface opacity-bump or envelope modulation feasible) includes P Cygni (about 0.1 Msun), the eta Carinae Lesser Eruption (0.1-0.2 Msun), AG Car (15 Msun), WRAY 15-751 (4 Msun) and HR Car (0.3-2.1 Msun), all above your stated maximum of 0.076 Msun, and the regime labels are typed into verify.py or the text rather than derived, so please state explicit assignment criteria and reassign or withdraw the labels accordingly.

**Changes implemented:**
1. **Removed all hardcoded regime strings from `verify.py`:** The input catalog (`eruptive_catalog` and `relic_nebulae`) now stores **only** published physical measurements and documented observational flags (`duration_observed`, `surv_yr`, `periodic_outbursts`, `confirmed_binary`, `xray_compact`). Zero regime labels appear in the input data.
2. **Implemented explicit deterministic algorithmic classification (`classify_event()` in `verify.py`, documented verbatim as criteria `C0`–`C5` in `SOLUTION.md` Sec. 3):**
   - Single-episode Regime I (`C1`) now strictly enforces **both** the star-specific and fiducial hydrostatic Fe-opacity-bump mass ceiling $M_{\rm ej,hi} \le M_{\rm Fe}^{\rm ceil} \equiv \min(0.0760\,M_\odot, M_{\rm Fe}^{\rm star}(M_0, 150\,R_\odot, \beta_b=0.5))$ **and** the **mass-independent** hydrostatic binding-energy ceiling $E_{\rm mech,lo} = E_{\rm kin,lo} + E_{\rm grav,lo} \le 4\pi (150\,R_\odot)^3 P_{\rm Fe}(\beta_b=0.5) = 1.152\times 10^{47}\,\mathrm{erg}$, plus `wind_vel_ok`.
   - Added explicit programmatic assertions (`assert`) in `verify.py` verifying that **no** object assigned to Regime I (or I/III) exceeds either $0.0760\,M_\odot$ or $1.152\times 10^{47}\,\mathrm{erg}$, and that none of the five objects flagged by the reviewer is assigned to single-episode Regime I.
3. **Exact before/after reassignments of all five flagged objects:**

| Object | Published $M_{\rm ej}$ ($M_\odot$) | $M_{\rm Fe}^{\rm ceil}$ ($M_\odot$) | $E_{\rm mech,lo}$ (erg) vs. $1.152\times 10^{47}$ | Previous Label | Revised Algorithmic Label |
|---|---:|---:|---:|---|---|
| **P Cygni (1600 AD)** | `0.08–0.12` | `0.0760` | `1.22e47` ($1.06\times$ above) | `I: Subsurf/Env-OK` | **`Unresolved (>Fe-Bump): Sub-Edd Multi-Cycle/Deep-Env`** (withdrawn from Regime I; $L_{\rm o}/L_{\rm Edd}=0.2\text{–}0.5<1$ over $50\text{–}55\,\mathrm{yr} \approx 5\,\tau_{\rm th,sub}$) |
| **$\eta$ Car LE (1890s)** | `0.10–0.20` | `0.0480` | `4.90e47` ($4.25\times$ above) | `I: Subsurf/Env-OK` | **`III/IV-int (>Fe-Bump): Super-Edd Binary/Post-Merger`** (withdrawn from Regime I; $L_{\rm o}/L_{\rm Edd}=1.1\text{–}2.9>1$, confirmed eccentric binary $\sim 40\,\mathrm{yr}$ post-GE) |
| **AG Carinae** | `15.0` | `0.0760` | `3.49e49` ($303\times$ above) | `Regime I` (text) | **`Relic-Degenerate (Secular Wind vs Deep Eruption)`** (withdrawn from Regime I; unobserved duration: $L/L_{\rm Edd}=0.0114$ over $11\,\mathrm{kyr}$ vs. $6.26$ over $20\,\mathrm{yr}$) |
| **WRAY 15-751** | `4.0` | `0.0760` | `6.85e48` ($59\times$ above) | `Regime I` (text) | **`Relic-Degenerate (Secular Wind vs Deep Eruption)`** (withdrawn from Regime I; $L/L_{\rm Edd}=0.0033$ over $10\,\mathrm{kyr}$ vs. $1.64$ over $20\,\mathrm{yr}$) |
| **HR Carinae** | `0.3–2.1` | `0.0760` | `4.14e47` (`1.38e48` fid) | `Regime I` (text) | **`Relic-Degenerate (Secular Wind vs Deep/Binary Eruption)`** (withdrawn from Regime I; confirmed binary; $L/L_{\rm Edd}=0.0017$ over $5\,\mathrm{kyr}$ vs. $0.43$ over $20\,\mathrm{yr}$) |

Only **NGC 2363-V1** ($0.004\text{–}0.01\,M_\odot$, $1.02\times 10^{46}\,\mathrm{erg}$), **SN 1954J / V12** ($0.005\text{–}0.05\,M_\odot$, $2.27\times 10^{46}\,\mathrm{erg}$), and **HD 5980** ($3\times 10^{-4}\text{–}10^{-3}\,M_\odot$, $2.79\times 10^{45}\,\mathrm{erg}$, tagged **I/III** as a confirmed binary) remain inside single-episode Regime I.

---

## Reviewer Request 2: Reconciling the Two-Stage $\eta$ Carinae Model & Catalog with Morris et al. (2017)'s $\ge 45\,M_\odot$ Limit

**Reviewer comment:**
> 2. Please reconcile the two-stage eta Carinae model with Morris et al. 2017, which you cite: it gives a total nebular mass of at least 45 Msun, above your range of 24.9-38.2 Msun (and your catalog uses 45 Msun as an upper end), so either narrow the claim of matching every eta Carinae observable or explain why that limit does not apply.

**Changes implemented:**
1. **Verified Morris et al. (2017, `arXiv:1706.05112`) and Smith et al. (2003, `doi:10.1086/346278`) verbatim:**
   - Morris et al. (2017) fit the spatially integrated $2.4\text{–}670\,\mu\mathrm{m}$ ISO + *Herschel* SED of the Homunculus Nebula (bulk dust emission inferred within $5''\times 7''$ central equatorial/torus structures) and obtain $M_d = 0.25\,M_\odot$ (Model A, Fe-dominated, conservative $f_{gd}(\mathrm{Fe}) = 200$) and $0.44\,M_\odot$ (Model B, olivine/O-poor silicate, $f_{gd}=100$), yielding **$M_{\rm tot} \ge 45\,M_\odot$ as a conservative lower limit** (Abstract, Sec. 7.2, Sec. 8 item 5). Also corrected Morris et al. (2017)'s bibliographic subtitle from `"Cloud Structure"` to `"Evidence for Fading Opacity"`.
   - Opened Smith et al. (2003, AJ 125, 1458, `doi:10.1086/346278`), which gave the earlier mid-IR blackbody lower limit $\gtrsim 12\,M_\odot$ (polar lobes) and $K = 10^{49.6}\text{–}10^{50}\,\mathrm{erg}$.
2. **Fixed the catalog representation in `verify.py` and `SOLUTION.md`:**
   - **Before:** `Me = [12.0, 45.0] Msun`, `E_tot = 1.5e50–7.9e50 erg`, `L_o/L_Edd = 13.0–112.8` (erroneously treating $45\,M_\odot$ as an upper bound).
   - **After:** Explicitly flagged `Me_hi_is_lower_limit = True`, displaying `12` to `>=45 Msun`, `E_tot = 1.5e50` to `>=7.9e50 erg`, and `L_o/L_Edd = 13.0` to `>=112.8`, plus explicit Morris+17 lower-limit energetics ($E_{\rm grav} \ge 2.44\times 10^{50}\,\mathrm{erg}$, $E_{\rm tot} \ge 3.24\times 10^{50}\,\mathrm{erg}$, $L_{\rm o}/L_{\rm Edd} \ge 29.1$ at $M_{\rm ej} \ge 45\,M_\odot$).
3. **Explicitly narrowed the two-stage claim and added a quantitative Morris+17 reconciliation audit in `verify.py` (Pillar 5B) and `SOLUTION.md` (Result §4, Derivation §4, Verification §4):**
   - **Removed** all claims of *"reconciling every $\eta$ Carinae observable simultaneously"* / *"matching all $\eta$ Carinae observables"*.
   - Explicitly stated that our directly coupled OHPS19 ($M_{\rm init}=100\,M_\odot$) $\to$ OTQ17 baseline yields $M_{\rm tot} = 24.9\text{–}38.2\,M_\odot$ (matching Smith et al. 2003's $\gtrsim 12\,M_\odot$ benchmark along with bulk speed, fast light-echo tail, $5200\,\mathrm{K}$ photosphere, and radiative/kinetic budgets), **but falls $6.8\text{–}20.1\,M_\odot$ ($15\text{–}45\%$) below Morris et al.'s $\ge 45\,M_\odot$ lower limit**.
   - Quantified three explicit resolutions:
     - Within $M_{\rm init}=100\,M_\odot$, reaching $45\,M_\odot$ requires $m R_{\rm rem} \ge 55.56\,R_\odot$ ($R_{\rm rem} \ge 85.5\,R_\odot$ at $m=0.65 \implies v_\infty \le 424.2\,\mathrm{km\,s}^{-1}$, or $m \ge 0.794$ at $70\,R_\odot \implies v_\infty \le 307.7\,\mathrm{km\,s}^{-1}$) **and** leaves $M_{\rm fin} \le 55.0\,M_\odot$ (conflicting with the $\sim 90\text{–}100\,M_\odot$ surviving primary).
     - Homologous virial scaling of the OHPS19 $f=0.5$ injection to a larger merged progenitor $M_{\rm init} = 150\,M_\odot$ ($R_{\rm init}=43.7\,R_\odot$, $E_{\rm bind} = -1.197\times 10^{51}\,\mathrm{erg}$, $\Delta M_{\rm prompt}=10.8\,M_\odot$) coupled to OTQ17 ($R_{\rm rem}=62.5\text{–}87.5\,R_\odot, m=0.65$) yields $M_{\rm tot} = 37.3\text{–}57.2\,M_\odot$, $M_{\rm fin} = 92.8\text{–}112.7\,M_\odot$, and $v_\infty = 520.7\text{–}616.2\,\mathrm{km\,s}^{-1}$ (presented transparently as a virial scaling estimate pending direct hydrodynamic simulations at $M_{\rm init}\ge 150\,M_\odot$).
     - Documented Morris et al.'s own caveats (Sec. 4.1, 7.2, 8) regarding spatially unresolved geometry, $f_{gd}(\mathrm{Fe})$ and $\rho_{\rm Fe}$ uncertainties, and possible pre-1840s mass contributions.

---

## Reviewer Request 3: Rigorous Separation of Analytic Proofs vs. Numerical Support for Both Wind Ceilings

**Reviewer comment:**
> 3. Please either prove the two wind ceilings in the generality claimed or present them as numerically supported: the bound on the kinetic-to-radiative ratio relies on an asymptotic constant plus finite grids of solutions, and the velocity-Eddington inequality is derived only to first order in the tiring parameter m.

**Changes implemented:**
1. **Withdrew overclaimed "universal theorems" (former Theorems 2 & 3) and explicitly separated analytic proofs from numerical support throughout `SOLUTION.md` and `verify.py`:**
   - **Analytically proved (exact / asymptotic):**
     - Leading-order Kummer outer diffusion-layer profile ($D(s), A(s), s_d = 2.15563631, r_d/R = 1.391700\,m\Gamma_{\rm o}$) and exact asymptotic constant $c_\star = \frac{3^{5/6}}{2^{10/3}}\Gamma(\frac{11}{3}) = 0.9943755592\ldots$ as $\Gamma_{\rm o} \to \infty$ for $m \in (\tfrac{4}{7}, 1)$ (Proposition 1).
     - Exact algebraic conservation identity $\mathcal{R} = (1-m)\Gamma_{\rm o}/\Gamma_{\rm obs} - 1 = \Gamma_{\rm obs}^2/c_0^3 - 1$, yielding the asymptotic limit $\mathcal{R} \sim \Gamma_{\rm obs}^2/c_\star^3 - 1 = 1.01706492\,\Gamma_{\rm obs}^2 - 1$ as $\Gamma_{\rm o} \to \infty$ for $m \in (\tfrac{4}{7}, 1)$, plus the negative sign of the $O(\Gamma_{\rm o}^{-2/3})$ outer-layer drag correction and the $m < \tfrac{4}{7}$ inner adiabatic entropy bound $f_{\max}(m)/C_{\rm sr}(m) > 1$.
     - Exact all-orders ODE bounds: $\Gamma_{\rm obs} \ge 1$ (from $w'(1) = \Gamma_{\rm obs} - 1 \ge 0$) and drag-free comparison bounds $m(w_1+1) < 1 - e^{-m\Gamma_{\rm o}}$, $\ell_{\rm obs} > e^{-m\Gamma_{\rm o}}$, $w_1 < \min(\Gamma_{\rm o}-1, (1-m)/m)$.
     - **New exact all-orders algebraic & integral identities** for the velocity–Eddington margin:
       $$\Gamma_{\rm obs} - (1 + w_1) = (1 + m\Gamma_{\rm o})(w_{\rm bridge} - w_1) = \Gamma_{\rm o}\!\left[D(1) - \int_0^1 D(x)\,dx\right] = m\Gamma_{\rm o}\int_0^1 (w'+1)\!\left[\frac{4(1-t)^2}{\sqrt{w(t)}}\int_0^t \frac{\sqrt{w(x)}}{(1-x)^2}\,dx - t\right] dt,$$
       verified numerically on full nonlinear ODE solutions in `verify.py` (relative error $3.3\times 10^{-5}\text{–}2.5\times 10^{-3}$).
     - Analytic proof of $\Gamma_{\rm obs} > 1 + w_1$ in **both** asymptotic limits: weak tiring $m\Gamma_{\rm o} \ll 1$ ($\Gamma_{\rm obs}-(1+w_1) = +0.0092387\,m\Gamma_{\rm o}^2 + O((m\Gamma_{\rm o})^2\Gamma_{\rm o}) > 0$) and large-$\Gamma_{\rm o}$ stagnation flow ($\Gamma_{\rm obs}-(1+w_1) \sim c_\star[(1-m)\Gamma_{\rm o}]^{1/3} - 1/m \to +\infty$).
   - **Explicitly presented as numerically supported (with open global proof across intermediate finite $m\Gamma_{\rm o} \sim 1$):**
     - Both finite-parameter ceilings $\mathcal{R} \le \mathcal{R}_{\max}(\Gamma_{\rm obs}) < \Gamma_{\rm obs}^2/c_\star^3 - 1$ ($c_0 > c_\star$) and $\Gamma_{\rm obs} > 1 + w_1$ ($w_1 < w_{\rm bridge}$).
     - **Expanded numerical verification grid in `verify.py`:** Increased from 80 points ($\Gamma_{\rm o} \in [1.15, 2500]$, $m/m_{\max} \in [0.005, 0.96]$) to **192 coupled ODE solutions** spanning all four corners ($\Gamma_{\rm o} \in [1.01, 10{,}000]$, $m/m_{\max} \in [0.001, 0.99]$):
       - Before (80 pts): $\max[\mathcal{R} - (\Gamma_{\rm obs}^2/c_\star^3 - 1)] = -0.028955$, $\min[\Gamma_{\rm obs}-(1+w_1)] = +9.55\times 10^{-6}$.
       - After (192 pts): $\min[c_0 - c_\star] = +3.035\times 10^{-3} > 0$, $\max[\mathcal{R} - (\Gamma_{\rm obs}^2/c_\star^3 - 1)] = -0.017268 < 0$, $\min[\Gamma_{\rm obs}-(1+w_1)] = +1.930\times 10^{-7} > 0$, $\min[\Gamma_{\rm obs}-1] = +9.997\times 10^{-5} > 0$, $\min[\ell_{\rm obs}-e^{-m\Gamma_{\rm o}}] = +5.191\times 10^{-11} > 0$.
