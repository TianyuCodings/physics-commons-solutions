# Summary of Revisions for PC-001116 (Issue `#11640`)

Every numbered reviewer request on GitHub Issue `#11640` (comment `pc-intake:revision-1`) has been investigated against primary opened literature and resolved completely in `verify.py` and `SOLUTION.md`, together with additional self-audited corrections discovered during verification.

---

## Reviewer Request 1 — DOW 150R Test & Published Hawke et al. (2015) Table II / Table III

> *"Please correct the DOW 150R test: the spectrum in verify.py labelled 'Hawke 2015 Table II' does not match Table II (or III) of Hawke et al. 2015 (which has, for example, G = 1.1e5, 4.3e4, 3.0e4 Pa for the first three modes and q = 1,1,1,1,1,7,13,15), and with the published Table II values your script's shear comparison reverses (RMS about 0.098 for your model against 0.073 for the baseline), so please give the true origin of the values or redo the test and its conclusions, noting that the published q and stretch times were fitted to the nonlinear data and so are not predictions from architecture."*

### What Changed
1. **True origin & removal of erroneous spectrum:** Audited `/workspace/work/PC-001116/papers/hawke2015.pdf` (*J. Rheol.* **59**(4), 995–1017, pp. 1014–1015) and all RepTate `data/DOW/` Maxwell-mode files (`MaxwellModes`, `MaxwellModes Nat`, `MaxwellModes Nat Capped`, `DOWLDPEL150R_160C.tts`). The previous `verify.py` 8-mode table (`G = [5.48e4, 3.41e4, ...]`, `tau = [0.01, 0.1, 0.5, ...]`, `q = [1, 1, 1, 2, 4, 8, 12, 16]`, $\eta_0 = 564.0\text{ kPa s}$) did not match Hawke (2015) Table II/III or any RepTate file; it was an erroneous unverified table and has been **removed completely**.
2. **Redone on published Hawke et al. (2015) Tables II and III** ($\eta_0 = 401.2\text{ kPa s}$):
   - Common $(G_{0i}\text{ [Pa]}, \tau_{d0i}\text{ [s]})$: `(1.1e5, 3.5e-3), (4.3e4, 2.1e-2), (3.0e4, 1.2e-1), (1.6e4, 7.1e-1), (8.1e3, 4.2), (3.3e3, 24.5), (949, 144.3), (157, 848)`.
   - **Table II (Full):** $q = [1,1,1,1,1,7,13,15]$, $\tau_{d0}/\tau_{s0} = [1,1,1,1,1,3.00,2.00,1.10]$, $\Psi_w = [1,1,1,1,1,0.50,0.30,0.45]$, $H = [0,0,0,0,0,1.20,1.00,0.70]$.
   - **Table III (Minimal):** $q = [1,1,1,1,5,6,8,11]$, $\tau_{d0}/\tau_{s0} = [1,1,1,1,6.0,3.0,1.8,1.15]$, $\Psi_w = [1,1,1,1,1.0,0.1,0.1,0.1]$, $H = [0,0,0,0,0.0,1.0,0.45,0.40]$.
3. **Explicitly reclassified as a fixed-spectrum constitutive comparison (NOT architecture prediction):** Both `SOLUTION.md` and `verify.py` Block 5B state explicitly that Hawke et al. fitted $(G_{0i}, \tau_{d0i})$ to SAOS and fitted $(q_i, \tau_{s0i}, \Psi_{w,i}, H_i)$ directly to nonlinear DOW 150R data, so this test is strictly a fixed-spectrum constitutive-equation comparison.
4. **Honest reproduction of the Table II reversal & physical diagnosis:** Implemented Hawke et al.'s published CE-B+ES equations (`simulate_hawke_2015`) alongside both literal HCN-NTT (`freeze_q1=False`) and Hawke p. 1014's explicit non-stretching $q=1$ definition (`freeze_q1=True`, where $\lambda \equiv 1$ for $q=1$ and $\tau_{d0}/\tau_{s0} = 1$ is only a placeholder).

| Benchmark / Model | Old (erroneous table) | New — Hawke Table II (Full) | New — Hawke Table III (Minimal) |
|---|---:|---:|---:|
| HCN-NTT literal ($q=1$ stretches) Shear / Uext RMS [dec] | `0.105` / `0.127` | **`0.0983`** *(reverses vs CE-A)* / `0.1403` | `0.0641` / `0.0952` |
| HCN-NTT ($q=1$ non-stretching, Hawke p. 1014) Shear / Uext | — | **`0.0631` / `0.1183`** | `0.0640` / `0.0938` |
| `CE-A(Py)` baseline ($q=1$ frozen) Shear / Uext RMS [dec] | `0.111` / `0.136` | **`0.0727` / `0.1623`** | `0.0763` / `0.1370` |
| Hawke (2015) mode-fitted CE-B+ES Shear / Uext RMS [dec] | — | **`0.0594` / `0.0898`** | `0.0722` / `0.1208` |
| Max $\varepsilon=7$ overshoot (HCN lit / HCN frz / CE-A / Hawke) | `1.90×` / — / `1.00×` / — | `1.79×` / `2.11×` / `1.00×` / `1.91×` | `2.00×` / `2.01×` / `1.00×` / `1.73×` |

- **Revised conclusion:** With published Table II parameters, literal HCN-NTT indeed **loses** to `CE-A(Py)` in shear (`0.0983` vs `0.0727 dec`) because allowing Hawke's non-stretching Mode 5 ($\tau_{d0}=4.2\text{ s}, q=1$) to stretch freely without a FENE cap inflates shear stress at $0.3\text{–}3\text{ s}^{-1}$. Enforcing Hawke p. 1014's non-stretching $q=1$ rule improves HCN-NTT to `0.0631 / 0.1183 dec` (beating `CE-A(Py)` `0.0727 / 0.1623 dec`, but still trailing Hawke's mode-specifically fitted Full model `0.0594 / 0.0898 dec`), while on Table III universal-parameter HCN-NTT (`0.0640 / 0.0938 dec`) outperforms both `CE-A(Py)` and Hawke's Minimal model (`0.0722 / 0.1208 dec`).

---

## Reviewer Request 2 — Validation Scope Across Architectures, BoB Labelling, & `PI90k` at $\mathrm{Wi}_R = 13.5$

> *"Please support or withdraw the claim of quantitative zero-fitting nonlinear validation across architectures, since no measured transient or steady nonlinear curve for a model star, comb or pom-pom is compared (the measured nonlinear data are linear PI90k and DOW LDPE only); please also label the 'BoB' results and BoB bug impact percentages as coming from your own re-implementation on your own spectrum (or run BoB itself), and correct the statement that PI90k steady shear is matched up to Wi_R = 13.5, where your output is about 1.8 times the measured value."*

### What Changed
1. **Withdrawn claim of quantitative zero-fitting nonlinear validation across model branched architectures:** Confirmed via an exhaustive audit of RepTate (`1,739` files), Zenodo, Figshare, GitHub, KITopen, DTU Data, and Leeds Research Data that **no open-access raw measured transient or steady nonlinear curves exist for model stars, combs, H-polymers, or pom-poms**. In `SOLUTION.md` and `verify.py` Block 5, we explicitly divide nonlinear tests into:
   - **Tier 1:** True zero-fitting architecture-to-nonlinear curve benchmark — **linear `PI90k` ONLY** (11 raw startup shear curves).
   - **Tier 2:** Fixed-spectrum constitutive comparison — industrial LDPE **`DOW 150R`** on Hawke's fitted Tables II & III.
   - **Tier 3:** **Qualitative/scaling mechanism checks** (PS stars, PS pom-poms, double shear overshoots) and a **single scalar timescale check** (Lentzakis 2014 Table I $\tau_{\text{seg},0}$) — explicitly stating that NO measured transient or steady nonlinear curves for any model star, comb, H-polymer, or pom-pom are compared.
2. **Transparent Python re-implementation labelling for BoB 2.5:** Because no C++ compiler is installed in the verification container and `verify.py` is pure Python, **every** CE-A baseline comparison is now explicitly labelled **`CE-A(Py)`** (our Python re-implementation of BoB 2.5's `pm_shear.cpp` / `pm_uext.cpp` evaluated on our own hierarchical spectrum or fixed Hawke spectrum), and **Block 4B** explicitly states that the BoB 2.5 bug impact percentages (`-74.25%` LVE loss on `100k-2x12-40k`, `-10.4%` to `+92.4%` $\eta_E$ error) come from our Python re-implementation of `output_nlin.cpp` L91/100 on our hierarchical spectrum (not executing compiled BoB 2.5 C++), while the bug existence itself (Block 4A) is directly verified from RepTate's BoB 2.5 C++ source (`output_nlin.cpp` L36–39, L91, L100; `time_step.cpp` L146–150; `calc_pompom.cpp` L75–88).
3. **Corrected `PI90k` steady-shear claim at $\mathrm{Wi}_R = 13.52$:**
   - **Old statement (removed):** *"the projected $\lambda^{-3}$ scaling gives $S_{yy}\sim\lambda^{-3}$ and matches `PI90k` steady shear through $\mathrm{Wi}_R = 13.5$."*
   - **New statement (verified in Block 5A):** Steady shear agrees within **`0.81×–1.26×`** across the 10 lowest rates through **$\mathrm{Wi}_R = 5.41$** (`1.07×` at $\mathrm{Wi}_R = 2.70$, `1.26×` at $\mathrm{Wi}_R = 5.41$), and **overpredicts steady shear by `1.82×`** (`3.24e5 Pa` vs `1.78e5 Pa`, `pk_rat = 2.07×`, transient RMS `0.304 dec`; `1.860×` at `mpd = 5.0`) at the highest rate $\mathrm{Wi}_R = 13.52$.

---

## Reviewer Request 3 — Mode-Discretization Convergence of the Shear-Banding Map

> *"Please redo the shear-banding map with results converged in mode discretization: for PS500k the minimum flow-curve slope changes from -0.0097 at 1.5 modes per decade to -0.0028 at 2, +0.0022 at 3 and +0.0046 at 5 (other settings unchanged), so the reported banding threshold Z_c of about 31 is not established, and the other near-zero cases and architecture-dependent binning choices need the same check."*

### What Changed
1. **Exact $O(M)$ decoupled steady-shear solver (`solve_hcn_ntt_steady_shear_fast`):** Derived and implemented an exact 2-scalar decoupled reduction using the exact analytical orientation root $u = \frac{2}{3}\sinh^2(\frac{1}{3}\operatorname{arcsinh}(3w/\sqrt{2}))$ and an exact integrated-flux $\phi^{-1}$ transformation for comb modes, cross-checked against the full coupled `root()` solver in Block 2D to **`1.33e-11`–`6.35e-11`** on linear, H-polymer, and comb architectures.
2. **Eliminated all architecture-dependent binning & rate-grid differences:** Replaced previous `mpd_b6 = 1.1` vs `1.5` and `n_rates = 18` vs `28` with uniform 40-rate grids across all 17 architectures in Blocks 6A & 6C (plus focused 40-rate $[1.5, 40]/\tau_d$ [`28 pts/dec`] and 200-rate grids in Block 6B), running full mode refinement `mpd = 1.5, 2.0, 3.0, 5.0, 10.0` up to the **unbinned continuum fine-grid limit** (`dt_mult = 1.025`, plus `dt_mult = 1.010` and `1.005` checks).
3. **Corrected `PS500k` sign flip & linear $Z_c$ threshold (old vs. new):**

| Architecture | Old (`mpd = 1.5/1.1`, `n = 28/18`) | New Converged (`UNBIN` / `mpd = 10`, `n = 40`) | `dt_mult = 1.01` check | Status Change |
|---|---:|---:|---:|---|
| `Linear PS90k (Z=6.2)` | `+0.318` (STABLE) | `+0.3245` (STABLE) | — | Unchanged |
| `Linear PS185k (Z=12.8)` | `+0.182` (STABLE) | `+0.1989` (STABLE) | — | Unchanged |
| `Linear PS290k (Z=20.0)` | `+0.0914` (STABLE) | `+0.1062` (STABLE) | — | Unchanged |
| **`Linear PS500k (Z=34.5)`** | **`-0.0097` (BANDING)** | **`+0.0042` (`+0.00266` @ focused 40r, `+0.001794` @ `dt=1.005`, 200r) — STABLE** | **`+0.0036` (STABLE)** | **CORRECTED (flipped to STABLE!)** |
| **`Linear PS550k (Z=37.9)`** *(added)* | — | **`-0.0110` (BANDING)** | **`-0.0115` (BANDING)** | **Establishes true $Z_c = 34.89\text{–}35.08$** |
| `Linear PS1000k (Z=69.0)` | `-0.0969` (BANDING) | `-0.0880` (BANDING) | — | Unchanged |
| `Star 3x90k / 3x130k` | `+0.1595 / +0.1041` | `+0.1797 / +0.1171` | — | Unchanged (STABLE) |
| `H-poly 280k-2x2-25k` | `-0.1555` (BANDING) | `-0.1541` (BANDING) | `-0.1528` | Unchanged (deep BANDING) |
| **`PomPom 280k-2x5-25k`** | `-0.0036` (BANDING) | **`-0.0084` (BANDING — deepens on refinement!)** | **`-0.0071` (BANDING)** | **Confirmed genuine BANDING** |
| **`PomPom 280k-2x6-25k`** *(added)* | — | **`+0.0194` (STABLE)** | **`+0.0208` (STABLE)** | **Pins re-stabilization between $q=5$ & $q=6$** |
| `PomPom 280k-2x22-22k` | `+0.1954` (STABLE) | `+0.1823` (STABLE) | — | Unchanged |
| `PomPom 400k-2x9-23k` | `+0.0629` (STABLE) | `+0.0524` (STABLE) | — | Unchanged |
| `PomPom 100k-2x12-40k (un)` | `+0.2891` (STABLE) | `+0.3126` (STABLE) | — | Unchanged |
| `Comb 290k-3-44k` | `+0.0321` (STABLE) | `+0.0319` (`1.1`: `+0.0167`) (STABLE) | `+0.0301` | Confirmed STABLE |
| `Comb 290k-14-44k` | `+0.2121` (STABLE) | `+0.2134` (STABLE) | — | Confirmed STABLE |
| `Comb 290k-30-44k` | `+0.2487` (`1.1`, `n=18`) | `+0.2227` (`mpd=10`, `n=40`; `1.1`: `+0.2284`) | — | Confirmed STABLE |

- **Linear $Z_c$ withdrawn and replaced:** Old $Z_c \approx 31$ was a coarse-binning artifact; true converged HCN-NTT linear PS threshold across `dt_mult = 1.025, 1.010, 1.005` ($M = 503 \to 2{,}352$) is **$M_c = 505.94\text{–}508.69\text{ kg/mol}$, i.e., $Z_c = 34.89\text{–}35.08$** (matching with and without SORF within $\pm 0.02$).

---

## Additional Self-Audited Fixes

1. **`PS642` comb arm-number typo fixed (`na = 26 -> 29`):** Previous `verify.py` lines 1307 & 1346 typed `na = 26` for `PS642`, contradicting Lentzakis et al. (2014) Table I and Snijkers et al. (2015) Fig. 3 (both specify **`na = 29`**). Fixed to `na = 29` in Blocks 5C-3 and 5C-4 (`PS642` $\tau_{\text{seg},0} = 1.901\text{ s}$, 9-comb mean $|\log_{10}|$ error `0.306 -> 0.302 dec`; double-peak check in Block 5C-3 now also uses uniform `mpd = 1.5` across all 7 architectures).
2. **Published Masubuchi et al. (2021) Table I weights & honest Block 5C limitations:** Updated Block 5C-1 from rounded `180/90/20` to published `187k`, `3x92.4k`, `92.4-92.4-20.5k` and explicitly disclosed that `Star20/Lin187` splits by `1.46×–1.64×`; explicitly disclosed in Block 5C-2 that single-mode backbone FENE fracture yields `0.89–3.52 MPa` (`6–20×` below Schußmann et al. 2024's `~20 MPa` brittle-fracture ceiling) and that same-time LVE `SHF_LVE` differs from Schußmann's arm-relaxed `SHF_max`.
3. **Strict opened-only `## Sources` list & fair `#7402` comparison:** Removed paywalled/unopened citations from `SOLUTION.md` `## Sources` (retaining only the 11 directly downloaded and read primary sources with verified OA URLs and DOIs) and updated the comparison with earlier submission `#7402` to accurately reflect its accepted Revision 2 state.
