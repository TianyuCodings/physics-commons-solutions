# Revision Summary (`CHANGES.md`) — PC-003150 (Issue #11424)

This revision directly addresses both numbered reviewer requests on GitHub Issue #11424 (`#issuecomment-8163318768`), narrows the claim level from `improvement of the published record` to **`partial result`**, and updates `SOLUTION.md` and `verify.py` so every claim, citation, and number matches what was derived and tested.

---

## Response to Reviewer Request 1

> *1. Please either derive the `(1+2q95^2)^-1` and `1/M_harm` factors in the collisional diffusivity, or present them as empirical choices: we could not find the `q` factor in Eich and Manz (2021), which the write-up cites for it, greater zonal-flow inertia would ordinarily weaken the flows and raise transport, and a free-exponent refit of your code gives about `q95^-2.1` with the same error, so claims that these closures are physically grounded or resolve the `q` and isotope discrepancies are not yet supported.*

### Exact Changes Made
1. **Both factors in $\chi_{\rm coll}$ are now presented explicitly as empirical / phenomenological closures (NOT first-principles derivations):**
   - `Derivation` now strictly partitions **derived multi-species fluid / structural pieces** ($M_\perp = A_{\rm eff}$ in linear DW $\beta_\nu, \beta_\mu$ and $\rho_{s,\perp}$; $M_{\rm harm}$ in parallel acoustic speed $c_{s,\parallel}$ and $e$–$i$ collisional exchange $\nu_E^{ei}$; quadrature root; two-point SOL series heat-flux balance) from **empirical closures** ($\chi_{\rm coll} = c_{\rm coll}\,w_{\rm coll}\,\frac{T_e^*}{e B_t}\,q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$, collisionless $D_{\rm gB}$, weighting $w_{\rm coll}$, and fitted divertor class factor $\mathcal{R}_{\parallel,\rm div}$).
   - Removed all claims that these closures are "physically grounded," use "zero fitted power-law exponents," or "resolve" the $q_{95}$ and isotope discrepancies from first principles.
2. **Removed the misattributed Eich & Manz (2021) citation and retracted the incorrect Pfirsch–Schlüter zonal-flow-inertia sign argument:**
   - Verified directly by reading the entire 19-page Eich & Manz (2021, NF **61**, 086017, including Appendices A–K) PDF that $(1 + 2 q_{95}^2)^{-1}$ does **not** appear anywhere in Eich & Manz (2021). Eich & Manz (2021) is now cited strictly for what it actually contains: the Stangeby two-point SOL conduction framework (Sec. 4.1 Eq. 9) and $f_{\rm sep} \approx 1/3$ (Sec. 4.1 p. 7).
   - Explicitly acknowledged in `Result` and `Derivation` §3 that greater Pfirsch–Schlüter / neoclassical zonal-flow inertia $(1 + 2 q^2)$ ordinarily *weakens* zonal flows and *raises* turbulent transport (opposite sign to $q_{95}^{-2}$), and that standard fluid collisional edge diffusivities scale positively with $q$.
3. **Added complete free-exponent refits, degeneracy checks, and derived-vs-empirical ablations in `verify.py` (`[4]`, `[5a]`, `[10]`) and `SOLUTION.md`:**
   - **Confirmed reviewer's `~q95^-2.1` finding:**
     - `M_qfree` ($q_{95}^{-\alpha_q}$, fixed $M_{\rm harm}^{-1}$, $k=4$): $\alpha_q = 2.0847$, `ALL log-RMSE = 0.2119` (vs `0.2120` for previous `(1+2q95^2)^-1`).
     - `M_5p` (free $q_{95}^{-\alpha_q} M_{\rm harm}^{-\beta_h}$, $k=5$): **$\alpha_q = 2.097$** (95% CI $[1.735, 2.454]$), **$\beta_h = 0.896$** (95% CI $[0.679, 1.075]$), `ALL log-RMSE = 0.2118`.
     - Showed why `(1+2q95^2)^-1` and `q95^-2` are empirically indistinguishable on TC-26: across $q_{95} \in [2.747, 7.340]$, $(1 + 2 q_{95}^2)/(2 q_{95}^2) \in [1.0093, 1.0663]$ with $\mathrm{std}(\ln) = 0.0109$ (`1.1%`), and fitting $(1 + c_q q_{95}^2)^{-1}$ pushes $c_q \to 5.6\times 10^5$ degenerately with $c_{\rm coll}$ at the exact same `ALL log-RMSE = 0.2119`.
     - Tested alternative empirical $(B_{\rm pol}/B_t)^{\alpha_{\rm bp}} M_{\rm harm}^{-\beta_h}$ (`M_bpol`): $\alpha_{\rm bp} = 2.045$, $\beta_h = 0.900$ achieves `ALL log-RMSE = 0.2098` (`SEL = 0.1818`), confirming the factor empirically absorbs the positive-$I_p$/$B_{\rm pol}$ trend of TC-26 rather than a zonal-flow-inertia mechanism.
   - **Added `M_noemp` baseline** (derived/structural core + fitted $\mathcal{R}_{\parallel,\rm vtc}$, **without** empirical $q_{95}$ or $M_{\rm harm}$ diffusivity factors): `ALL log-RMSE = 0.2375` (`SEL = 0.2203`, `LOW = 0.2733`, `Table 1 n_min = 0.111`), isolating the structural gain (`0.2951 -> 0.2375`) from the empirical diffusivity gain (`0.2375 -> 0.2118`).
   - **Added joint mass-separation test (`M_6p`: $M_{\rm harm}^{-\beta_h} M_\perp^{-\beta_p}$):** point estimates $\beta_h = +0.905, \beta_p = -0.009$ with wide 95% bootstrap CIs ($\beta_h \in [-0.251, +1.829]$, $\beta_p \in [-0.938, +1.178]$, $P(\beta_h > \beta_p) = 82.5\%$), explicitly noting that statistical separation rests on only 6 JET H–T points from 3 pulses (with binary fractions inferred from `PGASA`), that full-DB log-RMSE differs by only `0.0002` between $M_{\rm harm}^{-1}$ (`0.2120`) and $M_\perp^{-1}$ (`0.2122`), and that neither Birkenmeier et al. (2022) nor (2023) proposes a harmonic-mass formula.
   - Added explicit note in `Derivation` §3 that fitted latent $\Delta$ (`75.3 mm`) and $\chi_{\rm eff}$ (`10.36 m^2/s`) are effective calibration variables absorbing order-unity constants rather than literal predictions of experimental $\lambda_q$ or L-mode $\chi_{\rm eff}$.

---

## Response to Reviewer Request 2

> *2. Please correct the headline claims in `SOLUTION.md` to match what was tested: remove the 48 to 51% improvement over scalings fitted only to the high-density branch, do not count WEST (one hand-set operating point) as validation, and state that the closures were chosen on the same 689 points, so the leave-one-device-out and other held-out tests are not strictly out-of-sample and the BIC does not account for that choice.*

### Exact Changes Made
1. **Removed the 48–51% full-database improvement claim against high-density-only scalings (`TC-26(Bt)`, `TC-26(Bpol)`):**
   - Split all benchmarks in `SOLUTION.md` (`Result`, `Verification`, `Comparison with known results`) and `verify.py` (`[5a]` vs `[5b]`, `[6]`) into strictly apples-to-apples tables:
     - **Full two-branch comparison (`ALL689`, `LOW207`)**: compares **only** against two-branch models (`De Lucca 2-br Pd+PI`, `De Lucca 2-br Pd+Pmu_sh`, 9-parameter empirical two-branch power laws `Emp2br(Bt)` and `Emp2br(Bp+Bt)`, and `M_noemp`). High-density-only scalings are completely removed from full-DB comparisons.
     - **High-density-only comparison (`SEL482` and Delabie's exact `SEL481`)**: reports **both** `log-RMSE` and `rel-RMSE` side-by-side against `ITPA 2008`, `De Lucca Eq.(Pd)` (published & TC-26 refit), `Delabie TC-26(Bt)`, and `Delabie TC-26(Bpol)`. Explicitly states in `Result`, `Claim`, and `Comparison` that while `M_5p`/`M_3p` achieve slightly lower `rel-RMSE` (`0.1813`–`0.1822` vs `0.1873` on `SEL482`), **`TC-26(Bpol)` achieves better `log-RMSE` (`0.1722` vs `0.1845`–`0.1847`; `0.1713` vs `0.1837`–`0.1840` on `SEL481`)**.
     - **Radiation-subtracted $P_{\rm sep}$ (`N=620`, `SEL450`, `LOW170`)**: compares apples-to-apples against `De Lucca 2-br (P_sep)` on `ALL620`/`LOW170`, and against Delabie Eq. (6) `TC-26(Bt, Psep)` (`log-RMSE 0.2389`, `rel-RMSE 0.2773` on `SEL450`) and a `TC-26(Bpol, Psep)` refit (`log-RMSE 0.2005`, `rel-RMSE 0.2199` on `SEL450`) strictly on `SEL450`.
     - **Delabie Table 1 ($N=16$)**: explicitly discloses both the `n_min` improvement (`0.129`–`0.130` vs `0.199`) and the **`P_min` degradation relative to De Lucca's published formula (`0.273`–`0.274` vs `0.244`)**, and notes that Table 1 comes from the same 3 devices represented in TC-26.
2. **Removed WEST completely from validation claims (and from `verify.py` assertions):**
   - Removed all claims of "four metallic-wall tokamaks" and removed WEST from `Result`, `Claim`, `Verification`, `Comparison with known results`, and `verify.py`.
   - Stated explicitly that evaluation is limited to the **3 devices** of TC-26 (AUG, C-Mod, JET-ILW), and labeled ITER/SPARC outputs strictly as unvalidated illustrative extrapolations under nominal inputs.
3. **Explicitly disclosed post-selection bias for LODO CV, held-out splits, and BIC (plus added nested-fold LODO, zero-leakage JET LOW VTC test, and effective-$k_{\rm eff}$ BIC sensitivity):**
   - Re-labeled all cross-validation checks in `Result`, `Verification`, and `Comparison` as **conditional parameter-transfer diagnostics** (explicitly NOT strictly out-of-sample model-selection validation, because closures `A1`–`A6` were selected on the same 689 points along with 6 fixed literature constants).
   - Added **nested-fold free-exponent LODO CV** (refitting $\alpha_q$ and $\beta_h$ inside each training fold): mean `0.2537` (`M_qfree`) and `0.2710` (`M_5p`), vs `0.2379` (`M_3p(q^-2)`), `0.2747` (`M_noemp`), `0.3039` (`De Lucca 2-br`), and `0.3710` (`Emp2br(Bp+Bt)`).
   - Fixed a subtle data-leakage bug in the previous `verify.py` Section `[7](c)` (where `c_gB` from the full-689 fit had been held fixed during the "OOS JET LOW VTC" check): now trains `(c_coll, c_gB, R_vtc)` on the other `673` points with zero `JET LOW VTC` leakage, giving `R_vtc = 1.999` and held-out `JET LOW VTC` `log-RMSE = 0.3138` (`bias = -0.215`, vs `0.7779` / `bias = -0.737` for naive $1.67\times$).
   - Explicitly stated that nominal BIC (`-2118.3` for `M_3p(q^-2)`, `-2118.1` for `M_3p(1+2q^2)`) does not account for functional-form search; added free-exponent BIC (`M_5p`, $k=5$: `-2106.3`, $\Delta = -437.6$ vs De Lucca 2-branch) and effective-complexity sensitivity ($k_{\rm eff}=7$: `-2093.3`, $\Delta = -424.5$; $k_{\rm eff}=10$: `-2073.7`, $\Delta = -404.9$).
4. **Source hygiene & claim downgrade:**
   - Downgraded `## Claim` from `improvement of the published record` to **`partial result`** (matching the actual scope and Issue #11424).
   - Removed unopened citations (`Solano et al. 2022`, `Chankin et al. 2017`) from `## Sources`; every listed source in `## Sources` (8 papers) was directly downloaded, opened, and verified.

---

## Old vs. New Headline Numbers & Claims

| Item | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| **Claim classification** | `improvement of the published record` | **`partial result`** |
| **Primary $\chi_{\rm coll}$ closure** | Fixed `(1+2q95^2)^-1 M_harm^-1` (claimed derived / Eich & Manz 2021) | **Empirical** `q95^(-alpha_q) M_harm^(-beta_h)` (`M_5p`: $\alpha_q = 2.097$, $\beta_h = 0.896$; plus fixed `M_3p(q^-2)` & `M_3p(1+2q^2)` shown equivalent) |
| **Eich & Manz (2021) citation** | Cited for `(1+2q95^2)^-1` in $\chi_{\rm coll}$ | Cited **only** for Sec. 4.1 Eq. 9 two-point SOL & $f_{\rm sep}=1/3$ |
| **Full-DB (`ALL689`) comparison** | Claimed "48–51% improvement" over hi-$n$-only `TC-26(Bpol)`/`TC-26(Bt)` | **Removed**; compared strictly vs 2-branch models: `0.2118` (`M_5p`) / `0.2119` (`M_3p`) vs `0.2951` (De Lucca 2-br, `-28.2%`), `0.2424` (9-param `Emp2br`), `0.2375` (`M_noemp`) |
| **High-$n$ (`SEL482` / `SEL481`)** | Claimed `M_3p` "outperforms" `TC-26(Bpol)` via `rel-RMSE` (`0.1822` vs `0.1873`) | Reports both metrics: `M_5p`/`M_3p` lower `rel-RMSE` (`0.1813`–`0.1822` vs `0.1873`), **worse `log-RMSE` (`0.1845`–`0.1847` vs `0.1722`)** |
| **Table 1 (`N=16`) benchmark** | Highlighted `n_min` (`0.130` vs `0.199`) as "zero-shot" | Notes same 3 devices as TC-26; reports both `n_min` (`0.129`–`0.130` vs `0.199`) and **worse `P_min` (`0.273`–`0.274` vs `0.244`)** |
| **WEST operating point** | Counted as "4th-device validation" | **Removed completely from validation** (3 devices validated: AUG, C-Mod, JET-ILW) |
| **LODO CV & held-out tests** | Called "strict out-of-sample generalizations" (`0.2382`) | Re-labeled **conditional parameter transfer** (post-selected on 689 pts); added nested-fold free-exponent LODO (`M_qfree = 0.2537`, `M_5p = 0.2710`) & zero-leakage `JET LOW VTC` (`0.3138`) |
| **BIC reporting** | Nominal $k=3$ BIC (`-2118.1`) only | Explicitly notes BIC omits post-selection search; reports $k=5$ (`-2106.3`), $k_{\rm eff}=7$ (`-2093.3`), $k_{\rm eff}=10$ (`-2073.7`) |
| **Pure-D $\to$ JET H–T (6 pts)** | `0.0592` vs `0.1581` (`M_3p(1+2q^2)`) | `0.0579` vs `0.1543` (`M_3p(q^-2)`), `0.0657` vs `0.1692` (`M_qfree`), plus joint `M_6p` CI ($\beta_h \in [-0.25, +1.83]$, $\beta_p \in [-0.94, +1.18]$) |
| **`verify.py` runtime / status** | `1.95 s`, `exit 0` | `8.75 s` (includes 200-bootstrap CIs for 3 models + nested LODO), `exit 0` |
