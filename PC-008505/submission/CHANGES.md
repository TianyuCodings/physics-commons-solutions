# Revision Summary — PC-008505 (Issue `#15172`)

This document details how each of the three numbered review requests on Physics Commons issue `#15172` has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1
> *Please give the source and derivation of every susceptibility triple `(R21, R32, R42)` hard-coded in the `MODELS` list of `verify.py` (fRG Sets II/III, DSE, 4D-EoS, `'Vovch'`), or label them as assumptions and restate the heights they produce. The two 4D-EoS rows also disagree: `R21=1.35, R32=3.48` gives `R31=4.70` (your `EOS2610_CHI31` value), while `R21=1.85, R32=2.78` gives `5.14`.*

### Changes Made
1. **Removed all undocumented hard-coded `MODELS` rows** and partitioned every equilibrium QCD model explicitly into:
   - **Tier A (zero assumed susceptibilities — complete published or directly evaluated `(R21, R32, R42)` energy curves):**
     - **fRG Set I (`arXiv:2308.15508`, Fig. 10 `chi-GCE.pdf` & Fig. 2 `chi-CE.pdf`):** Re-extracted verbatim from PDF vector paths for Andronic, STAR Fit I, and STAR Fit II (correcting minor prior digitization offsets in Fit I/II and cross-checking SAM-1.0 reproduction of `chi-CE.pdf` across all three freeze-out curves in Check 4).
     - **4D Constant-Entropy Lattice EoS (`arXiv:2610.20806` + `2410.16206` + `2606.28282` + `2601.08823`):** **Directly evaluated from the published equations** in Check 7 of `verify.py` (validated against Table 1 pure-$\mu_B$ CP `(140.94, 114.29, 602.07)` vs `(140.9, 114.3, 602.1)` MeV and Fig. 9 at `5.78 GeV`: `chi2B = 0.2778` vs `0.276`, `R31 = 4.625` vs `4.704`, `R42 = 19.87` vs `19.96`).
       - **Resolves the Andronic 4D-EoS discrepancy completely:** At the GCE $R_{42}^B$ peak (`5.78 GeV`), the directly evaluated triple is `(R21, R32, R42) = (1.364, 3.391, 19.87)` (`R31 = 4.625`). `R21 = 1.85` never occurs on the Andronic FO curve and has been eliminated. Moreover, because Theorem 1 is two-body (`R21 - 1`) dominated and `R21` peaks at `6.00 GeV` (`(1.569, 3.065, 6.77)`), the net-proton $C_4/C_2$ peak shifts from `5.78 GeV` to **`6.00 GeV`**.
       - **Replaces the invented `'Vovch'` `(3.0, 3.5, 50.0)` row:** Directly evaluated from the published equations of `2610.20806` along the Vovchenko freeze-out curve (`arXiv:1512.08025` Eqs. (3)–(4), the curve used in `2610.20806` Fig. 9), yielding a net-proton peak at **`4.80 GeV`** with `(2.274, 7.398, 76.88)`. Because the true skewness `R32 = 7.398` engages a strong negative canonical skewness-squared brake, the Collider peak drops substantially from the previous ungrounded `0.815 -> 0.663` to `0.558 -> 0.492`.
     - **DSE-QCD (`arXiv:2504.05099` Fig. 8 `nBT3.pdf` & Fig. 16 `R42-Frz.pdf` + `arXiv:2603.09336` Table 1 & Fig. 3):** Extracted `n_B(T, u)/T^3` (`u = mu_B/T <= 4.0`) verbatim from `2504.05099` Fig. 8 and computed `(R21, R32)` by analytic thermodynamic differentiation of an odd `sinh`-factored cubic spline `n_B/T^3 = g(T, u) sinh(u)` (validated to `<= 0.8%` against `2603.09336` Fig. 4 `R12` and against `R42Freezeout_main.pdf` at `5.58 GeV`: `2.008` vs `1.920`). This provides Tier A energy curves strictly inside `u <= 4.0` for Lower FO (`4.8–7.7 GeV`, peak `5.58 GeV`: `(1.132, 1.278, 1.920)`), Upper FO (`5.2–7.7 GeV`), and Andronic FO (`6.0–7.7 GeV`).
   - **Tier B (explicitly labeled parametric `R21` assumptions + sensitivity brackets):**
     - **fRG Sets II (`604 MeV`) & III (`704 MeV`, explicitly labeled as a CEP-location proxy for `arXiv:2603.13455` $n_S=0$ since `2603.13455` publishes no susceptibilities):** Full CE `R32, R42` curves extracted verbatim from `2308.15508` Fig. 12 and inverted via SAM-1.0. Because `2308.15508` does not publish `R21` for Sets II/III, `R21(s) = 1 + c21*(R32(s) - 1)` is explicitly labeled as a parametric assumption with central `c21 = 0.34` (calibrated from Set I `0.332–0.356`) and sensitivity bracket `c21 in [0.25, 0.45]`, alongside Fig. 11 peak checks.
     - **DSE Upper FO peak (`4.79 GeV`, `u = 4.24 > 4.0`) & DSE Andronic FO peak (`5.28 GeV`, `u = 4.36 > 4.0`):** Because `u` exceeds the `u = 4.0` upper limit of `2504.05099` Fig. 8, these two peak points are explicitly labeled as Tier B parametric brackets (`R21 in [1.20, 1.45]` / `[1.20, 1.50]`) paired with verbatim published `R42` (`4.261` / `5.447`).
2. **Updated Check 10 (formerly Check 9) sensitivity budget** to eliminate the undocumented `R21 = 1.85, R32 = 2.78` input and explicitly distinguish the Tier A EoS/FO envelope from the Tier B CEP scan.

### Before vs. After Table (Susceptibility Triples & Predicted Heights)

| Model | Previous (`#15172`) Triple `(R21, R32, R42)` & Heights [FXT / Col, FO $\to$ SM] | Revised Triple `(R21, R32, R42)`, Tier & Provenance | Revised Heights [FXT / Col, FO $\to$ SMASH $D_{\mathrm{GCE}}(s)$] |
|---|---|---|---|
| **fRG Set I Andronic** (`5.2` FXT / `6.0` Col) | `(1.684, 3.012, 16.192)` — FXT `0.884->0.812`, Col `0.536->0.481` (`6.0`: `0.498`) | **Tier A** (`2308.15508` `chi-GCE.pdf`): `5.2`: `(1.687, 3.010, 16.19)`; `6.0`: `(1.521, 2.424, 8.76)` | FXT (`5.2`): `0.885 -> 0.810`; Col (`6.0`): `0.547 -> 0.492` |
| **fRG Set I STAR Fit I** (`5.2` FXT / `5.5` Col) | `(1.751, 3.226, 18.180)` — FXT `0.907->0.827`, Col `0.551->0.491` | **Tier A** (`2308.15508` `chi-GCE.pdf` corrected): `5.2`: `(1.792, 3.291, 18.83)`; `5.5`: `(1.722, 3.030, 14.71)` | FXT (`5.2`): `0.919 -> 0.833`; Col (`5.5`): `0.566 -> 0.501` |
| **fRG Set I STAR Fit II** (`6.0` FXT & Col) | `(1.404, 2.115, 7.730)` at `5.5` — FXT `0.801->0.758`, Col `0.487->0.453` | **Tier A** (`2308.15508` `chi-GCE.pdf` corrected): `6.0`: `(1.381, 2.064, 7.18)` | FXT (`6.0`): `0.809 -> 0.762`; Col (`6.0`): `0.510 -> 0.469` |
| **4D-EoS Andronic FO** | Two inconsistent rows at `5.78`: `(1.35, 3.48, 19.96)` (`R31=4.70`) & `(1.85, 2.78, 19.96)` (`R31=5.14`): FXT `0.821-0.954 -> 0.773-0.862`, Col `0.499-0.628 -> 0.463-0.549` | **Tier A** (directly evaluated from `2610.20806` eqs.): at `5.78`: `(1.364, 3.391, 19.87)` (`R31=4.625`); true net-$p$ peak shifted to `6.00`: `(1.569, 3.065, 6.77)` | At `6.00`: FXT `0.879 -> 0.806`, Col `0.551 -> 0.495` (at `5.78`: FXT `0.824 -> 0.770`, Col `0.504 -> 0.463`) |
| **4D-EoS Vovchenko FO** | Ungrounded `(3.00, 3.50, 50.0)` at `4.90`: FXT `1.231->1.041`, Col `0.815->0.663` | **Tier A** (directly evaluated from `2610.20806` + `1512.08025` Eqs. 3–4): peak at `4.80`: `(2.274, 7.398, 76.88)` | At `4.80`: FXT `1.068 -> 0.936`, Col `0.558 -> 0.492` |
| **DSE Lower FO** (`5.58`) | Unprovenanced `(1.15, 1.25, 1.92)`: FXT `0.716->0.702`, Col `0.422->0.409` | **Tier A** (`2504.05099` `nBT3` spline + `2603.09336` Fig. 3): `(1.132, 1.278, 1.920)` (`u=3.47 <= 4.0`) | `5.58`: FXT `0.712 -> 0.698`, Col `0.418 -> 0.406` (monotonic rise `4.8 -> 7.7`) |
| **DSE Upper FO** (`4.79` / `>=5.2`) | Unprovenanced `(1.35, 1.70, 4.261)`: FXT `0.747->0.716`, Col `0.423->0.399` | **Tier A** for `s>=5.2`; **Tier B** at `4.79` (`u=4.24>4.0`): pub `R42=4.261` + assumed `R21 in [1.20, 1.45]` | `4.79`: FXT `0.707-0.774 -> 0.690-0.736`, Col `0.395-0.441 -> 0.381-0.413` (vs `7.7`: `0.715` / `0.457`) |
| **DSE Andronic FO** (`5.28` / `>=6.0`) | *Not included previously* | **Tier A** for `s>=6.0`; **Tier B** at `5.28` (`u=4.36>4.0`): pub `R42=5.447` (`2504.05099` Fig. 16) + assumed `R21 in [1.20, 1.50]` | `5.28`: FXT `0.726-0.819 -> 0.705-0.766`, Col `0.425-0.490 -> 0.407-0.450` (vs `7.7` dip `0.698` / `0.440`) |
| **fRG Set II (`604 MeV`)** | Unprovenanced `(2.20, 4.50, 41.93)` & `(2.50, 5.91, 79.90)` at `4.75`: FXT `1.026-1.150 -> 0.903-0.986`, Col `0.602-0.681 -> 0.520-0.572` | **Tier B** (`2308.15508` Fig. 12 SAM-1.0 inv. full curve + **ASSUMED** `R21 = 1 + c21*(R32-1)`, `c21 = 0.34 [0.25-0.45]`) | FXT (`5.0`): `1.215 [1.096-1.352] -> 1.030 [0.951-1.122]`; Col (`5.2`): `0.758 [0.671-0.856] -> 0.626 [0.569-0.691]` (`Fig. 11` check: `0.995` / `0.551`) |
| **fRG Set III (`704 MeV`, proxy for `2603.13455`)** | Unprovenanced `(1.35, 1.80, 4.51)` & `(1.45, 2.15, 8.53)` at `4.90`: FXT `0.756-0.789 -> 0.723-0.745`, Col `0.430-0.454 -> 0.405-0.421` | **Tier B** (`2308.15508` Fig. 12 SAM-1.0 inv. full curve + **ASSUMED** `c21 = 0.34 [0.25-0.45]`; explicit proxy note for `2603.13455`) | FXT (`6.0`): `0.786 [0.762-0.815] -> 0.747 [0.732-0.765]`; Col (`6.0`): `0.490 [0.469-0.515] -> 0.457 [0.443-0.472]` (`Fig. 11` check: `0.735` / `0.419`) |

---

## Reviewer Request 2
> *Please remove or justify the use of `D_had = 0.67` as a universal factor at all energies: `arXiv:2608.28299` (Sec. IV) says the rescattering effect is strongly energy-dependent and mild away from `4.9 GeV`, and your `SMASH_DATA` ratios differ widely (e.g. GCE `0.59` to `1.04`). Recompute the prominences with energy-dependent factors; using your GCE ratios, the Andronic Collider and Fit II FXT prominences change sign to negative.*

### Changes Made
1. **Removed universal `D_had = 0.67` from every multi-energy curve and prominence calculation.**
2. **Re-digitized `arXiv:2608.28299` Figs. 2 (GCE) and 6 (CE)** at all five energies `{3.0, 3.9, 4.9, 7.2, 7.7} GeV` with uncertainties (Check 8):
   - `D_GCE(s) = (fin - 1)/(init - 1)`: `0.893 ± 0.109` (`3.0`), `0.792 ± 0.031` (`3.9`), `0.672 ± 0.027` (`4.9`), `0.586 ± 0.115` (`7.2`), `1.008 ± 0.217` (`7.7`).
   - Also reported CE raw shifts (`3.9 GeV`: `0.878 -> 1.186` [`+35%` upward!], `4.9 GeV`: `3.183 -> 2.450` [`D_CE = 0.664`], `7.7 GeV`: `1.038 -> 1.039`), explaining why `(fin-1)/(init-1)` is ill-conditioned near `init ≈ 1` in CE while qualitatively reinforcing peak erosion relative to `3.9` and `7.7 GeV`.
3. **Recomputed ALL energy curves and prominences** (`P_{3.9,7.7}` and `P_{3.9,7.2}`) under three explicit prescriptions: freeze-out (`D = 1`), piecewise-linear energy-dependent `D_GCE(s)` with **10,000-draw Monte Carlo uncertainty propagation (`MC` mean ± std and `Pr(P > 0)`)**, and independent microscopic rapidity diffusion (`sigma_diff = 0.22`).
4. **Reported the prominence sign flips prominently in `SOLUTION.md` and enforced them via `assert` in `verify.py`.**

### Before vs. After Table (fRG Set I Topological Prominences $\mathcal{P}_{3.9,7.7}$)

| fRG Set I Curve & Cut | Previous (`#15172`, constant `D_had = 0.67`) | Revised FO (`D = 1`) | Revised SMASH `D_GCE(s)` [MC mean ± std, `Pr(P>0)`] | Revised `P_{3.9,7.2}` | Revised Rap-Diff (`0.22`) |
|---|---:|---:|---|---:|---:|
| **Andronic FXT** | `+0.058` | `+0.087` | **`+0.035`** [`+0.032 ± 0.013`, `98.2%`] | `+0.041` | `+0.053` |
| **Andronic Collider** | `+0.004` | `+0.032` | **`-0.023` (SIGN FLIP)** [`-0.023 ± 0.016`, `6.8%`] | `+0.004` | `+0.008` |
| **STAR Fit I FXT** | `+0.067` | `+0.111` | **`+0.056`** [`+0.056 ± 0.009`, `100.0%`] | `+0.056` | `+0.077` |
| **STAR Fit I Collider** | `+0.030` | `+0.077` | **`+0.012`** [`+0.012 ± 0.010`, `87.7%`] | `+0.024` | `+0.035` |
| **STAR Fit II FXT** | `+0.002` | `+0.021` | **`-0.027` (SIGN FLIP)** [`-0.028 ± 0.019`, `6.0%`] | `+0.003` | `+0.003` |
| **STAR Fit II Collider** | `-0.032` | `-0.019` | **`-0.060`** [`-0.061 ± 0.018`, `0.0%`] | `-0.024` | `-0.029` |

---

## Reviewer Request 3
> *Please limit the claims to what is computed. `verify.py` evaluates energy curves and prominence only for fRG Set I, so `'completely absent for DSE and strangeness-neutral CEP'` (and local-maximum survival across that band) needs those curves or removal; `'resolves the four open problems'` of `arXiv:2608.28299` Sec. IV also needs revising, since no hydrodynamic-plus-SMASH evolution with realistic collision geometry is performed.*

### Changes Made
1. **Computed full energy curves and prominences in `verify.py` (Check 9) for EVERY model discussed:**
   - **Tier A:** fRG Set I (Andronic, Fit I, Fit II), 4D-EoS (Andronic FO: `P = +0.115` FXT / `+0.062` Col; Vovchenko FO: `P = +0.267` FXT / `+0.080` Col), DSE Lower FO (`4.8–7.7 GeV`: verified strictly monotonic under SMASH in both FXT `0.681 -> 0.728` and Col `0.374 -> 0.470`), DSE Upper FO (`5.2–7.7 GeV`), and DSE Andronic FO (`6.0–7.7 GeV`).
   - **Tier B:** fRG Set II (`P = +0.178 [+0.144..+0.216]` FXT / `+0.099 [+0.059..+0.143]` Col), fRG Set III (`704 MeV`, explicitly labeled CEP-location proxy to `2603.13455` $n_S=0$: `P = -0.007 [-0.012..0.000]` FXT / `-0.039 [-0.043..-0.034]` Col), plus DSE Upper/Andronic FO peak brackets (`4.79` and `5.28 GeV`).
2. **Tightened all survival/absence statements strictly to what is computed:**
   - Replaced the blanket `"completely absent for DSE and strangeness-neutral CEP"` with explicit per-curve statements: strictly monotonic/absent over `4.8–7.7 GeV` for **DSE Lower FO** (Tier A), Collider strictly below `7.7 GeV` and FXT flat-to-marginal (`+0.021` at top of bracket) for **DSE Upper FO**, modest elevation over the negative `7.7 GeV` dip for **DSE Andronic FO** (`2504.05099` Fig. 16), and negative SMASH prominence across the entire `c21 in [0.25, 0.45]` bracket for **fRG Set III** (explicitly noted as a CEP-location proxy because `2603.13455` publishes no susceptibilities).
3. **Completely revised `## Which open part` and `## Comparison with known results`:**
   - Removed `"resolves the four explicit open problems left in Sec. IV of Lin et al. (arXiv:2608.28299)"`.
   - Explicitly delineated what this semi-analytical work quantifies (proton projection with light nuclei, STAR `(y, p_T)` Cooper–Frye + SAM-3.0 acceptance, static longitudinal stopping/inhomogeneity and finite-$B_0$ checks, multi-EoS/CEP/energy-dependent SMASH sensitivity) vs. what **explicitly remains open** (full 3+1D viscous hydrodynamics coupled to SMASH/UrQMD with realistic non-spherical collision geometry, gradual surface-inward hadronization, dynamical coalescence, simultaneous event-by-event $(B,Q,S)$ conservation, real-time critical slowing down, and published $R_{21}^B$ for fRG Sets II/III and `2603.13455`).
