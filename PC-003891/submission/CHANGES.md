# Summary of Revisions for PC-003891 (PC-3891, Issue `#14943`)

This revision addresses all three numbered reviewer requests on Issue `#14943`, updates `verify.py` and `SOLUTION.md`, and documents every verified primary source and vector-stream data audit in the local working literature notes (`literature.md`).

**Recommended revised issue title (matching strict non-$Q$-phase scope):**
`[PC-3891] Solution: Two-sector quasiclassical model of CeCoIn5 kappa/T outside the Q phase: nodal share 12-21% (J||H||[100]) and 17-32% (J||[110], H||[100]) between 4 and 9 T at 0.1 K`
*(Previously: `...nodal share 16-29% (J||H||[100]) between 4 and 11 T at 0.1 K`, which extended into the $Q$ phase above $9\text{ T}$.)*

---

## Response to Reviewer Request 1: Embedded Experimental Data Audit & Full Re-Fit

> **Request 1:** Correct the embedded experimental data in `verify.py` and rerun every fit, table, and count: (a) remove the four `T = 2.0 K` Paglione Fig. 1(a) legend markers (`8.60, 7.40, 6.20, 5.01`); (b) fix Kim *et al.* (PRL 2017) Fig. 4 (no 9 T curve, `3 T, 0°` $\approx 1.20$ rather than `1.29`, no `1 T, 90°` point); (c) fix Lee *et al.* (no 10 T curve in Fig. S1 of `arXiv:2403.19422` or Fig. 2(a) of `arXiv:2507.16173`).

### Changes made (direct vector-stream verification of every figure)
1. **Paglione *et al.* (PRL 2016, `arXiv:1406.0031`, `Fig1_30May2014.pdf`):**
   - Removed all 4 Panel (a) legend markers at $T = 2.000\text{ K}$: `0 T` (`8.5992`), `1 T` (`7.3994`), `2 T` (`6.1988`), and `4 T` (`5.0097`). Verified from the vector PDF stream that zero legend markers remain in Panels (a), (b), or (c).
   - Added programmatic hygiene assertions in `verify.py` (`verify_dataset_hygiene()`) guaranteeing no legend markers can re-enter.
2. **Kim *et al.* (PRL 2017, OSTI `1374324`, `kim2017_osti.pdf` stream 11, Fig. 4):**
   - Removed the non-existent `9 T` curve (`3` fabricated/misattributed points, including `0.86` at $45^\circ$ from Kim 2016 Fig. 2b).
   - Corrected `3 T, 0°` from `1.29` to **`1.200`** (measured peak at $+0.50^\circ$).
   - Removed the non-existent `1 T, 90°` point (the $1\text{ T}$ sweep at $0.11\text{ K}$ spans only $[-43.1^\circ, +61.5^\circ]$).
   - Replaced hand-estimated values with vector-extracted values at the **actual measured angles** (`11` points total across $H = 1, 3, 5, 7\text{ T}$: $0^\circ$, symmetrized $\pm 45^\circ$ [$1\text{ T}: +45^\circ$], and actual high-angle endpoints $+86.5^\circ$ [$3\text{ T}: 1.300$], $+80.2^\circ$ [$5\text{ T}: 1.127$], $+83.1^\circ$ [$7\text{ T}: 1.011$]).
3. **Lee *et al.* (PRL 2024, `arXiv:2403.19422` Fig. S1 stream 22, cross-checked identically against `arXiv:2507.16173` Fig. 2(a) stream 16):**
   - Removed the non-existent `10 T` point (`2.20`).
   - Replaced hand-read estimates with vector-extracted principal-angle values for all 5 non-$Q$-phase fields present in Fig. S1 (`1, 3, 4, 5, 7 T` at $0^\circ$, symmetrized $\pm 45^\circ$, and symmetrized $\pm 90^\circ$ [$1\text{ T}$ from $-90^\circ$ since the positive sweep stops at $+76.7^\circ$], **`15` points** total, including the previously omitted `4 T` at $45^\circ$ and $90^\circ$).
   - Extracted the `11 T, 90 mK` curve from `arXiv:2507.16173` Fig. 2(a) (`3` points: $0^\circ: 2.237$, $\pm 45^\circ: 1.868$, $\pm 90^\circ: 0.875$) strictly as a separate **out-of-scope $Q$-phase diagnostic** (`EXP_LEE_2025_Q_EXCL`, never fitted).
4. **Kim *et al.* (PRX 2016, `arXiv:1606.05015`, `Fig2.eps`):**
   - Re-verified all `86` non-$Q$-phase $H$-sweep points (Fig. 2b, broken y-axis confirmed) and all `23` $11.0\text{ T}$ $T$-sweep points (Fig. 2a, $T = 0.320\text{--}0.797\text{ K} \ge 0.30\text{ K}$) directly from the vector EPS source.

### Old vs. new dataset counts, calibrated parameters, and fit RMS errors
- **Total verified in-scope non-$Q$-phase points:** changed from `539` (contaminated) to **`505`** (`PagSC_nonQ`: $325 \to 294$, `PagN`: $76 \to 76$, `Lee`: $14 \to 15$, `KimH`: $86 \to 86$, `Kim11T`: $23 \to 23$, `KimA`: $15 \to 11$), plus **`30`** separately tracked out-of-scope $Q$-phase diagnostic points (`27` Paglione + `3` Lee 2025).
- **Re-calibrated intrinsic parameters + fitted $G_{\text{Kim}}$** (via nested global optimization on all 505 verified non-$Q$-phase points, with identical $\Gamma_B, \Gamma_u$ in `GapTable` and the transport kernel):

| Parameter | Old (Issue `#14943`) | New (Revised) |
|---|---:|---:|
| $\eta$ | `0.1243` | **`0.1268`** |
| $\Gamma_B$ | `0.001000` (GapTable used `0.0025`) | **`0.000675`** (consistent in GapTable & transport) |
| $\Gamma_u$ | `0.000101` (GapTable used `0.0003`) | **`0.000055`** (consistent in GapTable & transport) |
| $c_{\text{res}}$ | `1.376` | **`1.148`** |
| $p_{\text{sf}}$ | `2.524` | **`2.527`** |
| $\mu_u$ ($\text{T}^{-1}$) | `0.1728` | **`0.2190`** |
| $\delta_4$ | `0.346` | **`0.746`** |
| $s_{\text{MR}}$ | `0.646` | **`1.307`** |
| $G_{\text{Kim}}$ (fitted) | `0.720` | **`0.725`** |

- **Old vs. new RMS errors across all 6 datasets:**

| Dataset | Old pts / RMS | New pts / RMS |
|---|---:|---:|
| `PagSC_nonQ` | 325 / 14.0% | **294 / 9.9%** (strictly $\Delta>0$, 264 pts: **10.07%**) |
| `PagN` ($13\text{--}17\text{ T}$) | 76 / 10.4% | **76 / 10.6%** |
| `Lee` ($90\text{ mK}$, $1\text{--}7\text{ T}$) | 14 / 11.2% | **15 / 9.5%** |
| `KimH` ($105\text{--}330\text{ mK}$) | 86 / 7.7% | **86 / 6.2%** |
| `Kim11T` ($T \ge 0.30\text{ K}$) | 23 / 10.0% | **23 / 9.9%** |
| `KimA` ($110\text{ mK}$, $1\text{--}7\text{ T}$) | 15 / 8.3% | **11 / 5.5%** |
| Combined $J_{\text{all}}$ / $J_{\text{sc}}$ | 10.49% / 10.50% | **8.82% / 8.41%** |

**Files/sections updated:** `verify.py` (embedded datasets, `PARAMS_FULL`, `verify_dataset_hygiene()`, Checks 3–5); `SOLUTION.md` (`## Result`, `## Derivation` Sec. 4, `## Verification`, `## Comparison with known results`).

---

## Response to Reviewer Request 2: Strict Non-$Q$-Phase Scope ($H \le 9\text{ T}$ for $T < 0.30\text{ K}$)

> **Request 2:** Make the fitted data, plateau/metallic-rise tests, and headline/title numbers match the stated non-$Q$-phase scope ($H \le 9\text{ T}$ below $0.30\text{ K}$), removing or clearly separating the `10 T` and `11.5 T` data below `0.30 K` and saying which lie inside the $Q$ phase.

### Changes made
1. **Separated all $H > 9\text{ T}, T < 0.30\text{ K}$ data out of the fit (`verify.py`, `SOLUTION.md` `## Result`):**
   - Moved `27` Paglione points below $0.30\text{ K}$ into `EXP_PAGLIONE_Q_EXCL` (never fitted): `10 T` (`13` pts, $0.074\text{--}0.252\text{ K}$, lying above the $9\text{ T}$ cutoff and straddling/entering the $Q$-phase onset $H_Q(0.10\text{ K}) \approx 9.9\text{ T}$) and `11.5 T` (`14` pts, $0.068\text{--}0.255\text{ K}$, deep inside the $Q$ phase).
   - Added `EXP_LEE_2025_Q_EXCL` (`3` pts at $11\text{ T}, 90\text{ mK}$, deep inside the $Q$ phase) strictly as a non-fitted diagnostic.
   - Reported diagnostic errors separately: `PagQ_excl 10T`: $9.51\%$ RMS (mean $-9.48\%$); `PagQ_excl 11.5T`: $4.97\%$ RMS (mean $-4.75\%$); `LeeQ_11T`: **$30.83\%$ RMS**, with $+51.6\%$ overestimate at $\theta = 90^\circ$ ($1.326$ vs. $0.875$) directly showing the unmodeled $Q$-phase transverse suppression.
2. **Restricted every anomaly metric strictly to the non-$Q$-phase region (`verify.py`, `SOLUTION.md` `## Result` & `## Derivation` Sec. 5):**
   - `flat100`: changed from `6–11.5 T` at `0.10 K` (`9.1%`, which entered the $Q$ phase) to **`4–9 T` at `0.10 K`** (**`9.9%`** span; measured `4–8 T` at $0.111\text{ K}$: `12.3%`).
   - `flat110`: `4–9 T` at `0.105 K`, improved from `9.5%` to **`5.1%`** (measured: `2.8%`).
   - `met100`: replaced the $Q$-phase ratio `0.10 K / 0.45 K at 11.5 T` (`1.68`) with two strictly non-$Q$-phase cooling-rise ratios:
     - `met100_8T` ($8\text{ T}$, $0.11\text{ K} / 0.50\text{ K}$): **`1.30`** (measured: `1.35`);
     - `met100_11p5T` ($11.5\text{ T}$, strictly $T \ge 0.30\text{ K}$, $0.316\text{ K} / 0.481\text{ K}$): **`1.21`** (measured: `1.28`).
   - `met110` ($11.0\text{ T}$, strictly $T \ge 0.30\text{ K}$, $0.32\text{ K} / 0.56\text{ K}$): **`1.28`** (measured: `1.15`; old `1.24`).
3. **Removed $H = 11\text{ T}$ at $T = 0.10\text{ K}$ from the decomposition table, headline numbers, and recommended title:**
   - All $T = 0.10\text{ K}$ rows in `verify.py` Check 5 and `SOLUTION.md` `## Result` now stop strictly at $H = 9\text{ T}$ (with an explicit assertion `assert not (T_K < 0.30 and H_T > 9.0)` in `verify.py`). The $H = 11\text{ T}$ column is evaluated ONLY for $T = 0.33\text{ K}$ and $T = 0.50\text{ K}$ ($T \ge 0.30\text{ K}$, outside the $Q$ phase).
   - Headline $0.10\text{ K}$ nodal shares across $4\text{--}9\text{ T}$: **`12.3%–21.4%`** for $\mathbf{J}\parallel\mathbf{H}\parallel[100]$ (previously quoted up to $11\text{ T}$ as `16%–29%`) and **`17.0%–31.5%`** for $\mathbf{J}\parallel[110], \mathbf{H}\parallel[100]$ (previously `20.7%–39.7%` for $4\text{--}9\text{ T}$ and up to `45.8%` at $11\text{ T}$).

---

## Response to Reviewer Request 3: Revised Claims on $G_{\text{Kim}}$ and Refitted Ablations

> **Request 3:** Revise two unsupported claims: (a) $G_{\text{Kim}} = 0.72$ is inconsistent with the embedded zero-field Kim/Paglione ratio ($0.55\text{--}0.59$ between $0.1$ and $0.33\text{ K}$), so justify it differently or state it is a fitted factor; (b) either refit the remaining parameters in each ablation or stop saying all five mechanisms are proven indispensable.

### 3(a) Transparent treatment of $G_{\text{Kim}} = 0.725$
- **Removed** the false statement that $G_{\text{Kim}}$ is consistent with the zero-field ratio (`SOLUTION.md` `## Result`, `## Claim`, `## Derivation` Sec. 4).
- **Explicitly stated** that $G_{\text{Kim}} = 0.725$ is a **fitted inter-sample normalization factor**, and added an automated ratio audit in `verify.py` Check 3 reporting all three empirical Kim/Paglione ratios:
  - Zero-field ($H = 0$, $105\text{--}330\text{ mK}$): **`0.548` to `0.591`** (mean `0.574`);
  - Finite-field longitudinal ($\theta = 0^\circ$, $110\text{ mK}$): **`0.691`** at $1\text{ T}$, **`0.710`** at $4\text{ T}$ (interp.), **`0.712`** at $6\text{ T}$ (interp.);
  - Normal state ($11\text{ T}, \theta=45^\circ$ vs. $11.5\text{ T}, \theta=0^\circ$, $0.62\text{--}0.80\text{ K}$): **`0.543` to `0.561`** (lower than the longitudinal factor because $\theta = 45^\circ$ transverse orbital MR already suppresses the light-band contribution; removing MR in `Refit: No orbital MR` drops the optimal $G_{\text{Kim}}$ to `0.582`).
- Demonstrated quantitatively in `verify.py` that forcing $G_{\text{Kim}} = 0.574$ (the zero-field mean) degrades `KimH` from $6.2\%$ to $19.7\%$ and `KimA` from $5.5\%$ to $20.8\%$. Explained transparently that the discrepancy between zero-field (`0.55–0.59`) and finite-field longitudinal (`0.69–0.71`) ratios reflects crystal-dependent residual disorder in addition to geometry, plus weak-coupling BCS underprediction of Paglione's zero-field peak.

### 3(b) Fully refitted ablations & narrowed Pauli-limiting claim
- **Replaced** the previous ad-hoc analytical `No Pauli` formula with a self-consistent purely orbital `GapTable(Z_ab = 0)` solved from the Matsubara gap equation.
- **Performed full nested parameter refitting for EVERY ablation** (re-optimizing all remaining free parameters, including $G_{\text{Kim}}$; freeing normal-state $c_N, h_N, \beta_N, \alpha_N$ in `No uncondensed`; and running three distinct purely orbital `No Pauli` refits: fixed physical $B_0 = 28.5\text{ T}$ on $J_{\text{all}}$, fixed $B_0 = 28.5\text{ T}$ on $J_{\text{sc}}$, and free orbital $B_0$ on $J_{\text{all}}$), and embedded **both** the 5 fixed-parameter and 7 fully refitted ablations in `verify.py` Check 4 and `SOLUTION.md` `## Derivation` Sec. 5:

| Mechanism ablated | Fixed-param $J_{\text{all}} / J_{\text{sc}}$ | **Refitted $J_{\text{all}} / J_{\text{sc}}$** | Key failure remaining after full refitting |
|---|---:|---:|---|
| **FULL (all 5 active)** | **8.82% / 8.41%** | **8.82% / 8.41%** | Baseline (`fl110=5.1%`, `met8=1.30`, `met110=1.28`, `k0/k90=1.50`) |
| No uncondensed ($\eta=0$) | 75.56% / 79.30% | **29.13% / 29.53%** | Fails all 6 datasets (`PagSC=40.2%`), destroys both plateaus (`31.5%`, `31.1%`) & anisotropy (`0.97`) |
| No QCP inelastic ($\Gamma_{\text{in}}=0$) | 360.90% / 310.00% | **338.43% / 277.93%** | Blows up $T$-dependence (`PagSC=616.2%`), inverts all metallic cooling rises (`met8=0.84`, `met11.5=0.77`, `met110=0.74`) |
| No vortex scattering | 148.33% / 162.42% | **16.79% / 17.86%** | Fails `PagSC=24.4%`, `KimH=18.2%`, destroys both plateaus (`29.9%`, `44.8%`) |
| No orbital MR ($\mu_u=0$) | 31.25% / 33.90% | **16.57% / 17.59%** | Fails `Lee=25.8%`, `KimA=21.0%`, eliminates anisotropy (`k0/k90=1.00`) |
| No Pauli ($B_0=28.5\text{ T}$, $J_{\text{all}}$) | 21.96% / 11.19% | **19.99% / 10.05%** | Fails normal state (`PagN=43.5%`, $H_{c2}^{\text{orb}}=42.5\text{ T}$), **but SC RMS rises modestly (`10.05%`)** |
| No Pauli ($B_0=28.5\text{ T}$, $J_{\text{sc}}$) | — | **20.45% / 9.11%** | Fails normal state (`PagN=45.8%`), **SC RMS only `+0.70%` above FULL (`9.11%`)** |
| No Pauli (free $B_0 \to 8.70\text{ T}$) | — | **9.31% / 8.67%** | **Mimics $\kappa/T$ RMS (`+0.49%`)**, but violates physical $H_{c2}(T)$ slope ($H_{c2}(2\text{ K})=2.21\text{ T}$ vs. $4.58\text{ T}$), 1st-order jump ($0.065$ vs. $0.556$), & in-plane $H_{c2}$ isotropy ($16\%$ vs. $\sim 1\text{--}2\%$) |

- **Narrowed claim (`SOLUTION.md` `## Claim` & `## Derivation` Sec. 5):** Stopped claiming that $\kappa/T$ fits alone prove all five mechanisms indispensable. Stated transparently that four mechanisms (uncondensed carriers, QCP inelastic scattering, vortex Andreev scattering, and transverse orbital MR) are forced directly by the non-$Q$-phase $\kappa/T$ data even after full parameter refitting, whereas Pauli limiting is required by independent phase-diagram and thermodynamic constraints ($B_0 \approx 28.5\text{ T}$ / normal-state boundary above $11.7\text{ T}$, initial slope $-dH_{c2}/dT|_{T_c}$, first-order transition jump, and near-isotropic in-plane $H_{c2}$) rather than by the restricted $H \le 9\text{ T}$ superconducting $\kappa/T$ RMS alone.

---

## Additional Technical & Citation Corrections Caught During Revision

1. **GapTable / transport impurity consistency (`verify.py`):** Fixed the mismatch where the prior `verify.py` built `GapTable` with hardcoded `g_B=0.0025, g_u=0.0003` while evaluating transport at `g_B=0.0010, g_u=0.0001`. Every model now uses a self-consistent `GapTable` matching its own impurity regime.
2. **Citation & source hygiene (`SOLUTION.md` `## Sources`):**
   - Corrected the misattributed `arXiv:1103.0564` citation from Howald *et al.* JPSJ **80**, 024710 (2011) to its actual paper: L. Howald, G. Knebel, D. Aoki, G. Lapertot, and J.-P. Brison, *Upper critical field of $\mathrm{CeCoIn_5}$*, New J. Phys. **13**, 113039 (2011).
   - Removed 3 papers from `## Sources` that were not directly opened during this revision (`cond-mat/0606191`, `cond-mat/9904077`, `cond-mat/9801105`), retaining exclusively the 14 sources downloaded and directly verified.
3. **Verbatim verification output (`SOLUTION.md` `## Verification`):** Embedded the complete verbatim output of `python3 verify.py` (exit code `0`, using only stdlib + `numpy` + `scipy` with single-threaded BLAS and `<= 16` workers).
