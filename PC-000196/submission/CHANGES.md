# Point-by-Point Response to Round-2 Reviewer Requests on Issue #11526 (PC-000196)

We thank the reviewer for three sharp, substantive Round-2 critiques. Every point has been audited against primary sources (`arXiv:2411.19708`, `arXiv:2411.19709`, `arXiv:2610.36237` vector PDF, and official HEPData records `ins2848254`, `ins2967353`, `ins2967110`, `ins3062822`), fixed in `verify.py`, propagated across `SOLUTION.md`, and prepared below with exact ready-to-paste text to sync GitHub Issue `#11526`.

---

## Point 1: Updating Headline Claims (Issue Title, Advances Section, and Un-Truncated `Result`)

### What was stale in Round 1
- Although Round-1 `SOLUTION.md` and `verify.py` already updated the combined 0–30% $\mathcal{W}_2\{4\}$ excess to `1.8–3.2 sigma` and $\mathcal{W}_2\{2\}$ to `3.2–4.5 sigma`, the live GitHub Issue `#11526` still carried the stale title `...and a >3.6 sigma excess over the W2<=1 ceiling in O+O collisions` and stale Advances text claiming `3.6 sigma (v2{4}) to >5 sigma (v2{2})`. In addition, the Round-1 `## Result` section exceeded 8,000 characters and was truncated mid-sentence on GitHub.

### What was fixed
- Updated the title line of `SOLUTION.md` to `# [PC-196] Solution: Harmonic-resolved $\mathcal{W}_2, \mathcal{W}_3$ flow bounds, $1.8\text{--}3.2\sigma$ ($v_2\{4\}$) to $3.2\text{--}4.5\sigma$ ($v_2\{2\}$) non-conformal O+O excess, and audited identified-hadron model tests`.
- Synchronized every headline claim across `SOLUTION.md` (`Result`, `Claim`, `Derivation`, `Comparison with known results`) and the GitHub Issue Sync Guide below to match `verify.py` exactly:
  - 0–30% $\mathcal{W}_2\{4\}$: **`1.81–3.18 sigma`** (Model A, $\rho_{\rm exp}\in[0,1]$) / **`2.01–3.17 sigma`** (Model B stat/sys-split BLUE, $\rho_{\rm sys}\in[0,1]$), i.e., **`1.8–3.2 sigma`** (realistically `2.0–2.5 sigma` under strong systematic correlation, plus the $\approx -0.39$ midrapidity-vs-FT0C caveat).
  - 0–30% combined $\mathcal{W}_2\{2\}$: **`3.2–4.5 sigma`** (`1.74 ± 0.17–0.23` across $\rho_{\rm exp}\in[0,1]$).
- Compacted all GitHub-synced sections with zero `### ` subheadings so nothing is truncated on GitHub: `## Result` (`3,021` chars, `< 3,350`), `## Claim` (`35` chars, strictly `improvement of the published record`), `## Which open part` (`1,223` chars, `< 1,450`), `## Comparison with known results` (`1,926` chars, `< 2,400`), and `## Sources` (`2,443` chars, `< 2,900`, preserving all 28 arXiv IDs, 4 HEPData records/URLs, 2 DOIs, and the NSAC LRP URL).

---

## Point 2: Corrected Account of `arXiv:2411.19709` and Quantitative Reconciliation of the EoS Shift

### What was inaccurate previously
- The Round-1 issue body and `SOLUTION.md` inaccurately stated that prior conformal kinetic-theory studies (`arXiv:2411.19709`) *"tested $\mathcal{W}_2$ only on Pb+Pb"* and left the equation of state aside.
- In fact, as verified directly from the full LaTeX source and figures of `arXiv:2411.19709` (PRD **111**, 054025 (2025)) and companion `arXiv:2411.19708` (PRD **111**, 054024 (2025)):
  1. `2411.19709` explicitly **proposed $\mathcal{W}$ for RHIC vs LHC O+O** and simulated it in event-by-event conformal kinetic theory and MIS hydrodynamics (Sec. II, Figs. 4–6, Table II; Au+Au vs Pb+Pb in Fig. 7);
  2. `2411.19709` **applied $\mathcal{W}$ to measured Pb+Pb experimental data** at 2.76 vs 5.02 TeV (Fig. 8); and
  3. `2411.19709` **compared conformal vs QCD-EoS hydrodynamics** in Sec. III (Figs. 9–11) using vHLLE with the Steinheimer et al. (2010) chiral EoS (switched from conformal pre-equilibrium at $\tau_{\rm switch}=0.1R$, evolved continuously to $\tau=3R$ **without hadronization or $T_c$ freeze-out**; `2411.19708` §II.D.2).

### Restated novelty relative to `arXiv:2411.19708`, `2411.19709`, and `2611.05239`
1. **First experimental RHIC-vs-LHC O+O extraction of $(\mathcal{W}_2\{2\}, \mathcal{W}_2\{4\}, \mathcal{W}_3\{2\}, \Delta\mathcal{W}_{32})$** combining STAR 200 GeV with ALICE/CMS/ATLAS 5.36 TeV data with full $4\times 4$ correlated covariance (`1.8–3.2 sigma` in $v_2\{4\}$, `3.2–4.5 sigma` in $v_2\{2\}$ above $\mathcal{W}_2\le 1$, contrasting with Pb+Pb in Fig. 8 of `2411.19709`).
2. **Harmonic-resolved conformal extension to $n=3$ ($\mathcal{W}_3, \Delta\mathcal{W}_{32}$):** proving low-opacity super-linearity ($\mathcal{W}_3^{\max}=1.2110$, $>1$ for $\hat{\gamma}<1.962$), the $9/4$ asymptotic acoustic damping ratio ($c_3/c_2=2.2940$), and two-scale hydrodynamization ($\hat{\gamma}_{\rm hyd}^{(2)}=2.79$ vs $\hat{\gamma}_{\rm hyd}^{(3)}=15.63$ at $5\%$).
3. **Direct 2+1D kinetic modeling of the omitted finite-$T_c$ freeze-out / hadronic decoupling scale $\Lambda_{\rm fo}$** (explicitly left out in `2411.19708` §II.D.2 & `2411.19709` §III), establishing universal factorization $S_2^{\rm part}(\Lambda_{\rm fo})\simeq \Lambda_{\rm fo}/(6+\Lambda_{\rm fo})$ and upgrading the 1D $\hat{\gamma}$ criterion to a 2D $(\hat{\gamma},\Lambda_{\rm fo})$ collision-condition phase map.

### Why `2411.19709` Fig. 11 finds non-conformal $\mathcal{W}$ *slightly lower* than conformal in 20–30% O+O while our freeze-out-coupled HotQCD term adds $+0.36$ to $+0.57$
Upgrading our Section 3 conservative 2+1D HotQCD Eq. (16) hydro solver with a TVD minmod limiter and running **both** continuous evolution to $\tau=3R$ (no $T_c$ freeze-out, matching `2411.19709` Sec. III) **and** isothermal $T_c$ freeze-out ($e_{\rm fo}=e(T_c)=0.3486\text{ GeV/fm}^3$) quantitatively reconciles both results (`verify.py` Section 3):

| System Pair ($\Lambda_{\rm fo}$ RHIC $\to$ LHC) | Continuous $\text{LHC}/\text{RHIC}(\varepsilon_p)$ | Pure Continuous $\mathcal{W}_2^{\rm EoS,cont}$ ($\varepsilon_p$ / CF) | With $T_c$ Freeze-Out $\mathcal{W}_2^{\rm EoS+fo}$ | Cross-Term $\mathcal{W}_2^{\rm EoS\times fo}$ | `2411.19709` Fig. 10a Ideal O+O |
|---|---|---|---|---|---|
| O+O 0–5% (`8.59 -> 24.01`) | **`1.0659`** | **`+0.236` / `+0.198`** | **`+0.471`** | **`+0.272`** | **`1.0675`** (0–10%, matches to `0.15%`!) |
| O+O 30–40% (`5.73 -> 13.40`) | `1.0310` | `+0.120` / `+0.066` | `+0.359` | `+0.292` | `1.012` (20–30%) / `1.007` (30–40%) |
| Peripheral O+O (`2.0 -> 5.73`) | **`0.9926 < 1`** | **`-0.030` / `-0.156`** | `+0.381` | `+0.537` | **`0.991 -> 0.951`** (40–80%, same sign flip!) |
| Au+Au $\to$ Pb+Pb (`10.57 -> 31.88`) | `1.0837` | `+0.302` / `+0.274` | `+0.570` | `+0.296` | — |

Three exact physical mechanisms explain the entire difference:
1. **EoS $\times$ $T_c$-freeze-out cross-term ($+0.27\text{--}+0.30$):** Truncating both conformal and HotQCD fluids at $e(T_c)$ satisfies the exact non-double-counting identity $\ln(\kappa_{\rm QCD}^{\rm fo}/\kappa_{\rm conf}^{\rm cont}) = \ln(\kappa_{\rm conf}^{\rm fo}/\kappa_{\rm conf}^{\rm cont}) + \ln(\kappa_{\rm QCD}^{\rm cont}/\kappa_{\rm conf}^{\rm cont}) + \ln[(\kappa_{\rm QCD}^{\rm fo}/\kappa_{\rm QCD}^{\rm cont})/(\kappa_{\rm conf}^{\rm fo}/\kappa_{\rm conf}^{\rm cont})]$. Because the softer HotQCD EoS accelerates more slowly, cutting off flow at $e(T_c)$ truncates more flow at RHIC than at LHC, adding $+0.272$ (0–5% O+O) to $+0.296$ (Au+Au$\to$Pb+Pb). Because `2411.19709` evolves continuously to $\tau=3R$ without $T_c$ freeze-out, neither $\mathcal{W}_2^{\rm fo}$ nor this cross-term is present. In our revised budget (`verify.py` Section 5), the no-freeze-out baseline ($\eta_{\rm rat}=1$) now strictly uses $\mathcal{W}_2^{\rm EoS,cont}=+0.198$ (yielding $\mathcal{W}_2^{\rm th}=+0.428$, consistent with `2411.19709`), while hard decoupling ($\eta_{\rm rat}=\infty$) uses the exact combined term $\mathcal{W}_2^{\rm EoS+fo}=+0.471$ (giving $\mathcal{W}_2^{\rm th}=+1.811$).
2. **Centrality dependence of continuous QCD ideal hydro (`2411.19709` Fig. 10a):** Even without freeze-out, non-monotonicity of $c_s^2(T)$ around the softest point ($147.4\text{ MeV}$) makes $\mathcal{W}_2^{\rm EoS,cont}$ positive in central 0–10% O+O (`1.066` vs `1.068`), near zero in 20–30% O+O (`1.012`), and negative in peripheral 40–80% O+O (`<1`). `2411.19709` restricted Fig. 11 specifically to **20–30% O+O**.
3. **Finite-viscosity damping in conformal vs non-conformal vHLLE (`2411.19709` Figs. 10–11, `2411.19708` Fig. 10b):** At $\eta/s=0.12$ ($\langle\hat{\gamma}\rangle\approx 3.6$) in 20–30% O+O, conformal MIS hydro has an unphysically steep low-opacity drop (turning negative for $\hat{\gamma}<0.33$, inflating $\mathcal{W}_{\rm conf-hyd}=0.541\pm 0.082 > \mathcal{W}_{\rm KT}=0.473\pm 0.101$), whereas ASW's non-conformal vHLLE runs exhibit a flatter opacity dependence and weaker viscous suppression at low-opacity RHIC events, lowering $\langle\kappa\rangle_{\rm LHC}/\langle\kappa\rangle_{\rm RHIC}$ from `1.171` to `1.120` raw (`1.106` ideal-rescaled in Fig. 10b) and giving $\mathcal{W}_{\rm nc-hyd}=0.368\pm 0.123$ at $\eta/s=0.12$ (and $0.154\pm 0.109$ vs $0.214\pm 0.061$ at $\eta/s=0.04$) in Fig. 11.

---

## Point 3: Data Provenance Audit, Retirement of the `0.45` Hadronic Bound, and Narrowed `Hydro-Frag` Exclusion

### 3A. Complete Experimental Data & Error Provenance Table (`verify.py` Sections 5 & 6)
Every single undocumented constant placeholder (`0.00100`, `0.0015`, `0.0021`) has been eliminated or replaced with an exact mathematically bounded extraction:

| Dataset in `verify.py` | Paper | Verified Source / Extraction Method | Round-2 Audit Fixes |
|---|---|---|---|
| ALICE $p$–Pb HM & $pp$ HM $\pi^\pm, K^\pm, p, K_S^0, \Lambda$ | `arXiv:2411.09323` (*Nat. Commun.* **17**, 2585 (2026)) | **Official HEPData `ins2848254` Tables 1–10** (57 + 57 pts, exact `stat` & `sys`) | **Replaced ALL digitized arrays and constant `0.0015`/`0.0021` stat placeholders** with verbatim HEPData `ins2848254` Tables 1–10! |
| ALICE O+O 0–10% & 10–40% $K_S^0, \Lambda, \phi$ | `arXiv:2610.36237` (Oct 2026; no HEPData posted as of Dec 2026) | **Direct ROOT vector PDF stream** of `Figures/fig2oo_v2_sqm_preliminary_v1_centestimtor.pdf` (`dy=974.176 pt/v2`) | Fixed 3 misread stat bars (`0–10% Lam pT=0.691`: `0.00155`; `10–40% Lam pT=2.705`: `0.00149`; `10–40% phi pT=0.997`: `0.00299`); stored the 22 marker-obscured $K_S^0/\Lambda$ stat bars as `np.nan` and swept them across the **exact ROOT marker-clipping bound `0 <= stat <= 0.00146`** (`1.422 pt`, measured from all visible $K_S^0/\Lambda$ error-bar inner gaps)! |
| ALICE O+O $v_2\{2\}, v_2\{4\}, v_3\{2\}$ | `arXiv:2509.06428` | **Official HEPData `ins2967353`** (`Table v22`, `v24`, `v32`, separate `stat`+`sys`) | Verified exact match; full provenance comments added. |
| ATLAS O+O $v_n(p_T)$ & $v_n^{\rm sub}\{2\}, v_2\{4\}$ | `arXiv:2509.05171` | **Official HEPData `ins2967110`** (`Figure 5a` `v2_sub`/`v3_2PC`, `Figure 6a`) | Verified exact match; full provenance comments added. |
| CMS O+O $v_n^{\rm sub}\{2\}, v_2\{4\}$ | `arXiv:2510.02580` | **Official HEPData `ins3062822`** (`Table 1`, dijet-subtracted, bin-averaged) | Verified exact match; full provenance comments added. |
| STAR O+O 200 GeV $v_2\{2\}, v_2\{4\}, v_3\{2\}$ | `arXiv:2510.19645` (no HEPData posted as of Dec 2026) | **Vector PDF extraction** of `fig_02.pdf`, separate `(stat, sys)` (`9.44%` sys on $v_2\{4\}$) | Documented explicitly in `verify.py` and `SOLUTION.md`. |

### 3B. Retirement of the Ad-Hoc `0.45` Hadronic Bound and `13.5–18.3 sigma` Claims
- The previously hardcoded `0.45` upper bound on $v_2^{\rm had}(\phi)/v_2^{\rm had}(K_S^0)$ was not derived from a transport calculation or published theorem (cross-section uncertainties and $K^+K^-\leftrightarrow\phi$ regeneration prevent a model-independent constant ratio bound).
- We have **cleanly dropped** the `0.45` bound and all `13.5 sigma` / `18.3 sigma` ("OZI double pinch") exclusion claims from `verify.py`, `SOLUTION.md`, and the issue text.
- In their place, `verify.py` reports the **model-independent measured intermediate-$p_T$ ($2.2<p_T<4.5$ GeV/$c$) ratios** (using conservative $\sigma_{\rm stat}^{\rm obsc}=0.00146$):
  - $\langle v_2(\phi)/v_2(K_S^0)\rangle = 0.9729 \pm 0.0388$ (`-0.7 sigma` from 1) in 0–10% and $1.0732 \pm 0.0343$ (`+2.1 sigma`) in 10–40%;
  - $\langle v_2(\phi)/v_2(\Lambda)\rangle = 0.7594 \pm 0.0309$ (**`-7.8 sigma` below 1**) in 0–10% and $0.7927 \pm 0.0261$ (**`-7.9 sigma` below 1**) in 10–40%,
  supplemented qualitatively by OZI suppression (`Shor:1984ui`) and AMPT/hybrid transport literature (`arXiv:2303.06577`, `arXiv:2401.00913`).

### 3C. Strictly Narrowed Parametric Rejection of `Hydro-Frag` & Recomputed Before/After Table
- Every claim of excluding *"all mass-governed models"* has been removed and strictly narrowed to **the specific fitted 8-parameter universal Cooper–Frye blast-wave + power-law fragmentation parametric form (`Hydro-Frag`, and its 10p species-distorted extension)**.

| Test (Section 6) | Round 1 (constant `0.0010`/`0.0015` stat) | Round 2 Audited Result |
|---|---|---|
| O+O combined `Hydro-Frag (8p)` (38 dof) | `11.05s` (u) / `11.68s` (c) | **`10.31–11.71 sigma` (u) / `10.95–12.37 sigma` (c)** across $0\le\sigma_{\rm stat}^{\rm obsc}\le 0.00146$ (`>10.3 sigma` strictly conservative at max `0.00146`!) |
| O+O combined `Coal+Frag (8p)` (38 dof) | `31.40` ($p=0.77$) | **`29.67–34.59` ($p=0.63\text{--}0.83$ u) / `30.32–35.23` ($p=0.60\text{--}0.81$ c)**; $\Delta\chi^2 = +177.9\text{--}+209.8$ (u) / $+193.6\text{--}+228.0$ (c) |
| `OZI 0.45 hadronic bound` | `13.5 sigma` / `18.3 sigma` | **RETIRED** (replaced by measured $\phi/K_S^0 = 0.973\pm 0.039, 1.073\pm 0.034$ & $\phi/\Lambda = 0.759\pm 0.031, 0.793\pm 0.026$) |
| `2411.09323` $p$–Pb HM ALL 5 (HEPData `ins2848254`) | `HF=210.40`, `Coal=62.97` ($\Delta\chi^2=+147.42$, $p_T>0.45$) | **Full HEPData ($N=57$):** `HF=371.14`, `Coal=100.21` (**$\Delta\chi^2=+270.93$**); $p_T>0.45$: `249.76` vs `59.53` ($\Delta\chi^2=+190.23$) |
| `2411.09323` $p$–Pb HM NO $\pi^\pm$ (HEPData `ins2848254`) | `HF=100.17`, `Coal=24.36` ($\Delta\chi^2=+75.81$, $p_T>0.45$) | **Full HEPData ($N=41$):** `HF=200.89`, `Coal=50.61` (**$\Delta\chi^2=+150.28$**); $p_T>0.45$: `125.51` vs `25.48` ($\chi^2/\text{ndf}=0.80$, $\Delta\chi^2=+100.03$) |
| `2411.09323` $pp$ HM ALL 5 & NO $\pi^\pm$ (HEPData `ins2848254`) | NO $\pi^\pm$: `HF=57.91`, `Coal=75.87` ($\Delta\chi^2=-17.96$) | **Full HEPData ALL 5 ($N=57$):** `HF=560.64`, `Coal=597.53` ($\Delta\chi^2=-36.89$; $p_T>0.45$: `365.03` vs `216.41`, $\Delta\chi^2=+148.62$); **NO $\pi^\pm$ ($N=41$):** `HF=102.63`, `Coal=117.23` ($\Delta\chi^2=-14.60$; $p_T>0.45$: `92.32` vs `111.88`) — confirms $pp$ identifiability gap without $\phi$ |

---

## GitHub Issue `#11526` & Materials Repo Sync Guide

To ensure the live GitHub issue `#11526` and materials repository match Round 2 with zero stale Round-1 claims or mid-sentence truncations, apply these exact updates before posting `/recheck`:

1. **Updated GitHub Issue `#11526` Title:**
   ```text
   [PC-196] Solution: Harmonic-resolved W2/W3 flow bounds, 1.8–3.2 sigma (v2{4}) to 3.2–4.5 sigma (v2{2}) non-conformal O+O excess, and audited identified-hadron model tests
   ```

2. **Updated `### Which open part does this address?` section (`1,223` chars, zero `### ` subheadings):**
   Copy verbatim from `## Which open part` in `SOLUTION.md`.

3. **Updated `### Earlier submissions / Advances` section (`1,926` chars, zero `### ` subheadings):**
   Copy verbatim from `## Comparison with known results` in `SOLUTION.md` (correcting the account of `arXiv:2411.19709`, replacing `3.6 sigma` / `>5 sigma` with `1.8–3.2 sigma` / `3.2–4.5 sigma`, narrowing `Hydro-Frag` to the fitted parametric form, and removing `13.5–18.3 sigma`).

4. **Updated `### Result` section (`3,021` chars, `< 3,350` cap, zero `### ` subheadings) and `### Claim` (`improvement of the published record`):**
   Copy verbatim from `## Result` and `## Claim` in `SOLUTION.md`.

5. **Updated `### Sources used` section (`2,443` chars, `< 2,900` cap, zero `### ` subheadings):**
   Copy verbatim from `## Sources` in `SOLUTION.md` (all 28 arXiv IDs, 4 official HEPData records/URLs, 2 DOIs, and NSAC LRP URL preserved without truncation).

6. **Materials Repo & `README.md` Sync Checklist:**
   - Replace `PC-000196/submission/{SOLUTION.md,verify.py,CHANGES.md}` and regenerate `PC-000196/verify_output.txt` from `python3 -W error verify.py` (all 24 assertions passing in ~30 s, exit 0, zero warnings).
   - Update any summary lines in the repository `README.md` (if present) to remove `>3.6 sigma`, `>5 sigma`, `13.5–18.3 sigma`, `all mass-governed`, and `tested W2 only on Pb+Pb`.
   - Update the pinned commit URL in `### Materials` of Issue `#11526` and post `CHANGES.md` with `/recheck`.
