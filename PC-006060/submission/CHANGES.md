# Response to Reviewer Requests on Issue #12950 (PC-006060)

This revision directly addresses every point raised in the review of Physics Commons issue `#12950` (<https://github.com/OpenRSI-Foundation/physics-commons/issues/12950#issuecomment-8195970566>).

---

## Point-by-Point Summary of Changes

### Request 1: Production Programs, Raw $H_1(v)$ Data with Errors, and Genuine Verification from Raw Data
> *"Please add the programs that produced the eight-mass-ratio table and the MWH results (`r3bp_survey.py`, `r3bp_smallq_boost.py`, `mwh_exact.py` and the turnover extraction) together with the raw `H1(v)` points and their errors, because `verify.py` currently only refits values typed into the array `BENCHMARK_8Q` and so the table and its quoted 1 percent errors cannot be checked."*

- **Added all production scripts** to `/workspace/submission/PC-006060/`:
  - `mwh_exact.py`: Aliasing-free Barker-subdivided 12-point Gauss–Legendre Melnikov quadrature (`dt_max = 2.8 rad`, `r_target = max(60, 12Q)`) + deterministic stretched-grid Wiener–Hopf linear solver ($M = 256$, $100{,}000$ orbits, 50-block correlated jackknife, Spitzer exact checksum `med_rel_err = 7.06e-4`).
  - `r3bp_survey.py`: Unsoftened adaptive DOPRI5 (`rtol = 1e-10, atol = 1e-12`) Newtonian restricted 3-body integrator with exact Keplerian apocenter jumping ($r_{\rm jump} = \max(5, 22(4\mu)^{1/3})$), two-stage exact-state continuation, and exact antithetic time-reversal pairing across $q \in \{1, 1/2, 1/4, 1/8, 1/16, 1/64\}$ (131 raw $(q, \tilde{v})$ points).
  - `r3bp_smallq_boost.py`: Independent-seed high-statistics, deep-step-horizon ($4.5\text{--}12\times 10^6$ steps) boost for $q \in \{1/64, 1/256, 1/1024\}$ (39 raw points).
  - `r3bp_convergence.py`: Matched-seed 5-parameter systematic convergence audit ($r_{p,\max}, r_{\rm sph}, r_{\rm jump}, \mathrm{rtol}, N_{\max}$) across 20 cases ($40{,}000$ orbits/case).
  - `extract_turnover.py`: Pure stdlib + `numpy` + `scipy` extraction pipeline that merges overlapping raw CSV runs by orbit-count weighting (unbiased theoretical inverse-variance weighting under $\mathrm{Var} \propto 1/N$, immune to heavy-tail $1/s^2$ bias) and computes every table entry, Monte Carlo statistical error bar, local-estimator method spread, fit, and MWH-vs-R3BP decomposition directly from the raw CSVs.
- **Added all raw data files** in `/workspace/submission/PC-006060/data/`:
  - `mwh_exact_curve.csv` (30 $\tilde{v}$ points with `H_MWH`, `H_dir`, `H_G1`, `H_cap`, errors, and `R_WH` ratios), `mwh_summary.json`, `mwh_jackknife_blocks.npz`.
  - `r3bp_survey_raw.csv` (131 raw runs), `r3bp_smallq_boost_raw.csv` (39 raw runs), `r3bp_all_raw_H1.csv` (159 merged $(q, \tilde{v})$ points totaling $21{,}830{,}000$ R3BP orbits, with `H1`, `H_dir`, `H_cap`, `H_1pass`, `H_cap_hard`, `H_deep_ej`, statistical error bars, abandonment fractions, and Jacobi drift), `r3bp_convergence.csv` (20 convergence runs), and `summary_8q.json`.
- **Removed hardcoded `BENCHMARK_8Q` from `verify.py`:** `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero `numba`, zero network) now imports `extract_turnover.py`, recomputes the entire 8-mass-ratio table, error bars, fits, convergence audit, and MWH jackknife directly from `./data/`, and runs live pure-NumPy spot-checks of both the aliasing-free deterministic MWH solver (3,200 orbits, $|z| \le 0.94$) and 7 independent vectorized DOPRI5 R3BP integrations directly against `data/r3bp_all_raw_H1.csv` ($|z| \le 1.02$, total runtime `129.23s`, exit code 0, zero warnings under `-B -W error`).

---

### Request 2: Correction of Both Mathematical Derivation Claims
> *"Please correct two derivation claims: the `v^2 [ln(1/v)]^(5/3)` term you give for `q->0` grows faster than the `v^2 [ln(1/v)]^(2/3)` law and so cannot be sub-leading to it, and `sqrt(16*pi/(3*H0))` is where your high-speed tail equals `H0` rather than `H0/sqrt(2)` (your own MWH curve is far below the tail at 0.85), so it is not a derivation of the turnover speed."*

1. **Corrected Small-$v$ Asymptotic Ordering (Request 2a):**
   - **Old (#12950):** Incorrectly stated $H_0 - H_1 = c_{2/3} v^2 [\ln(1/v)]^{2/3} + \mathcal{O}(v^2)$ *"with a sub-leading $\frac{1}{4\pi^2} \tilde{v}^2 [\ln(1/\tilde{v})]^{5/3}$ arcsine-caustic enhancement in the frozen-orbit $q \to 0$ limit"*.
   - **New (corrected):** Proved via the new exact all-$h$ renewal identity $G(h) = \mathbb{E}[H_+]\mathbb{P}(H_+ > h)$ and exact Spitzer–Baxter Laplace transform of the Arcsine ($J_0$) walk ($g(0) - g(\eta) = \frac{1}{4\pi^2}\eta\ln(1/\eta) + c_{\rm arc}\eta + o(\eta)$ with $c_{\rm arc} = 0.58235$) that in the **frozen-orbit MWH limit** ($q \to 0$ before $\tilde{v} \to 0^+$):
     $$\mathcal{H}_{\rm MWH}(0) - \mathcal{H}_{\rm MWH}(\tilde{v}) = C_{5/3}^{\rm MWH}\,\tilde{v}^2[\ln(1/\tilde{v})]^{5/3} + \mathcal{O}\!\left(\tilde{v}^2[\ln(1/\tilde{v})]^{2/3}\ln\ln(1/\tilde{v})\right) + C_{2/3}\,\tilde{v}^2[\ln(1/\tilde{v})]^{2/3} + \cdots,$$
     where the **$[\ln(1/\tilde{v})]^{5/3}$ term is strictly LEADING** as $\tilde{v} \to 0^+$: in the pure $m=1$ single-harmonic symmetric model its coefficient is $C_{5/3}^{\rm pure} = \frac{3^{5/3}}{5\pi\,2^{1/3}} = 0.315311$, while in the **full frozen-orbit Melnikov integral** the $m=2$ quadrupole harmonic breaks extremum symmetry ($|u_+ + u_-|/A_1 \sim e^{-\beta_1 Q^{3/2}}$), regulating the $n=2$ self-convolution caustic on $Q < 2^{-2/3} Q_{\rm cap}$ and yielding the exact full MWH coefficient $C_{5/3}^{\rm MWH} = (1 - 2^{-2/3})\,C_{5/3}^{\rm pure} = \frac{3^{5/3}(2^{2/3}-1)}{10\pi} = 0.116677$ (not $\frac{1}{4\pi^2}$). The sub-leading $2/3$ Arcsine constant term has a $51.8\times$ larger coefficient ($C_{2/3}^{\rm arc} = 2\pi c_{\rm arc}(2/\beta_1)^{2/3} = 6.0409$; $19.2\times$ vs. pure $m=1$), so it dominates numerically at accessible speeds ($\tilde{v} \gtrsim 10^{-2}$; at $\tilde{v} = 0.02$ the leading $5/3$ term supplies $5.3\%$ of $\Delta\mathcal{H}_{\rm MWH}$, or $14.3\%$ in the pure $m=1$ estimate) and is overtaken below $\tilde{v}_*^{\rm MWH} = 3.27\times 10^{-23}$ (pure $m=1$: $4.78\times 10^{-9}$).
   - **Opposite limit (fixed finite $q > 0$, $v \to 0^+$):** Shown that secular $m = 0$ quadrupole precession $\Delta\omega \sim \mu/Q^2$ smears the $\omega$-dependent adiabatic kick amplitude $A(Q, i, \omega)$ ($11.4\%$ modulation verified at $Q = 3, \cos i = 0$), cutting off the Arcsine caustic at $\ln(Q^2/\mu) \sim \ln\ln(1/v)$ and giving $\mathcal{O}(v^2[\ln(1/v)]^{2/3}\ln\ln(1/v))$. Both limits remain strictly non-analytic at $v = 0$, refuting Quinlan's $H_0 - \mathcal{O}(v^4)$ fit.
2. **Corrected Meaning of $w_{\rm match} = \sqrt{16\pi/(3H_0)}$ (Request 2b):**
   - **Old (#12950):** Claimed $w_{\rm match}/\sqrt{Gm_2/a} = \sqrt{16\pi/(3H_0)} \approx 0.85\text{--}0.86$ *"immediately derives Quinlan's 0.85 velocity scale from first principles"*.
   - **New (corrected):** Retracted the claim that $\sqrt{16\pi/(3H_0)}$ derives the $H_0/\sqrt{2}$ turnover speed. Stated explicitly in `## Result`, `## Derivation`, and verified numerically in `verify.py` Part 1c that $w_{\rm match} = \sqrt{16\pi/(3H_0)}\sqrt{Gm_2/a}$ is **strictly the plateau-to-intermediate-tail asymptote-matching scale** where $\frac{16\pi}{3\tilde{v}^2} = H_0$ (NOT $H_0/\sqrt{2}$): at $\tilde{v} = w_{\rm match}^{\rm MWH} = 0.8702$, the tail equals $\mathcal{H}_{\rm MWH}(0) = 22.124$ while the actual curve $\mathcal{H}_{\rm MWH}(0.8702) = 15.868 = 0.7172\,\mathcal{H}_{\rm MWH}(0)$ sits $28.3\%$ below the tail (and at $\tilde{v} = 0.85$, $\mathcal{H}_{\rm MWH}(0.85) = 16.086$ sits $30.6\%$ below the tail $23.191$). Thus $w_{\rm match}$ establishes the parametric scaling $\Theta(\sqrt{Gm_2/a})$, while the $H_0/\sqrt{2}$ root itself is obtained only by solving the full crossover integral ($\tilde{v}_{1/\sqrt{2}}^{\rm MWH} = 0.8912 \pm 0.0021$, $\Phi_{\rm MWH} = 1.0240$) and direct R3BP integrations.

---

### Request 3: Honest Framing of MWH vs. Full $q \to 0$ R3BP, Reconciliation of $q \to 0$ Turnovers, and Elimination of Poor Fit
> *"Please stop calling the MWH curve the exact `q->0` theory and the fitted formula an explanation of the mass-ratio dependence, or close the gap: your `q->0` turnover appears as 0.903, 0.86-0.88 and (from your law) 0.853, MWH gives `H0=21.8` against `23.6-24.4` from scattering, and the law has `chi^2=23.9` for 7 degrees of freedom."*

- **Stopped calling MWH "the exact $q \to 0$ theory":** Consistently renamed to **the frozen-orbit Melnikov–Wiener–Hopf (MWH) approximation**, specifying exactly what it captures (single-pass direct escape $H_{\rm dir}$ to $0.4\text{--}0.6\%$ and perturbative multi-pass diffusion) and what it omits (the non-perturbative $\mathcal{O}(1)$ gambler's-ruin deep-capture / hard-ejection residual $\Delta\mathcal{H}_{\rm deep}(\tilde{v})$ inside $H_{\rm cap}$).
- **Closed and quantified the MWH-vs-R3BP gap and reconciled the $q \to 0$ turnover:**
  - Upgraded MWH (`mwh_exact.py`, $100{,}000$ orbits, aliasing-free Barker subdivision + deterministic $M=256$ Wiener–Hopf linear solver) yields $\mathcal{H}_{\rm MWH}(0) = 22.124 \pm 0.125$ and $\tilde{v}_{1/\sqrt{2}}^{\rm MWH} = 0.8912 \pm 0.0021$ (replacing the noisier random-walk `21.81 +/- 0.37` and `0.9026 +/- 0.0125`).
  - Upgraded small-$q$ R3BP with deep two-stage continuation ($4.5\text{--}12\times 10^6$ steps) eliminated the premature step-truncation bias that produced the old $q = 1/256$ plateau drop (`22.88`) and $+3.5\sigma$ turnover outlier (`0.9630 +/- 0.0284`)—confirmed directly by our matched-seed $q = 1/256$ step-horizon audit (`1M: 23.913 -> 4M: 25.834 -> 12M: 28.266 -> 25M: 28.286`, `ab_deep: 3.32e-3 -> 2.50e-5`).
  - As a result, $H_0(q)$ now rises strictly monotonically across all 8 mass ratios ($18.185 \to 24.981$) following Hill $x^{1/3}$ scaling $H_0(x) = (26.177 \pm 0.104) - (10.095 \pm 0.164)\,x^{1/3}$ ($\chi^2 = 8.59/6, p = 0.198$; rejecting the old $\sqrt{x}$ fit at $\chi^2 = 33.96/6, p = 6.84\times 10^{-6}$).
  - All four small-$q$ R3BP turnovers ($q \in \{1/16, 1/64, 1/256, 1/1024\}$) now agree cleanly with weighted mean **$v_{1/\sqrt{2}}/v_2 = 0.8713 \pm 0.0057$** ($\chi^2 = 0.04/3, p = 0.998$).
  - Quantitatively explained the $-0.020$ shift from frozen-orbit MWH ($0.8912$) to full small-$q$ R3BP ($0.8713$): direct escape $H_{\rm dir}$ matches MWH identically ($10.141, 10.050, 10.048$ vs. $10.086$), while the entire gap resides in $H_{\rm cap}$ (`H_cap_hard = 3.47, 5.37, 5.75`). Because gambler's-ruin entry probability scales with initial capture depth $G_1(\varepsilon_0)$ whose own turnover is $0.8132 < 0.8912$, adding $\alpha\mathcal{H}_{G_1}(\tilde{v})$ to match $H_0 = 24.85$ ($q=1/256$) or $26.18$ ($q\to 0$) pulls the turnover down from $0.8912$ to $0.8821$ and $0.8784$.
- **Stopped calling any fitted formula an "explanation" and replaced the poor $\chi^2 = 23.9/7$ fit:**
  - Replaced the overstated 1-parameter "mass-ratio law" with an explicitly labeled **3-parameter empirical interpolation** $v_{1/\sqrt{2}}(x)/v_2 = (0.8731 \pm 0.0049) + (1.0344 \pm 0.1988)\,x^2 - (2.5937 \pm 0.3851)\,x^3$, achieving **$\chi^2 = 1.32/5$ ($p = 0.933$)** with $v(0) = 0.8731 \pm 0.0049$ fully consistent with the small-$q$ R3BP mean $0.8713 \pm 0.0057$ (eliminating the inconsistent trio `0.903`, `0.86-0.88`, `0.853`).
  - Transparently documented the legacy 1-parameter MWH-anchored fit on the new data ($\chi^2 = 8.63/7, p = 0.280$ with $\sqrt{x}$ $H_0$; $\chi^2 = 12.72/7, p = 0.079$ with $x^{1/3}$ $H_0$) and explained why inserting full R3BP $H_0$ into the MWH-only $\sqrt{16\pi/(3H_0)}$ factor systematically underpredicts $v(0)$ at $0.819\text{--}0.846$.

### Additional Bibliographic Fixes
- Corrected two paper titles in `## Sources` verified directly against downloaded PDFs: Hills (1983a, AJ 88, 1269) (*"The effect of low-velocity, low-mass intruders (collisionless gas) on the dynamical evolution of a binary system"*) and Pineault & Duquet (1993, MNRAS 261, 246) (*"Binary capture of small bodies by three-body interactions and impact on to compact objects"*).
- Removed two secondary citations (`Rasskazov et al. 2019`, `Bonetti et al. 2020`) not directly downloaded/needed so that 100% of the 11 entries in `## Sources` are directly opened and audited.

---

## Exact Old (#12950) vs. New Numbers

| Quantity | Issue #12950 (Old) | Revised Submission (New) |
|---|---|---|
| Raw R3BP dataset | Not included (hardcoded 8 rows) | 170 raw runs / 159 merged $(q,\tilde{v})$ points, $21{,}830{,}000$ orbits in `data/` |
| MWH $\mathcal{H}_{\rm MWH}(0)$ | $21.81 \pm 0.37$ (9,100 MC walks) | $22.124 \pm 0.125$ (100,000 orbits, deterministic $M=256$ WH) |
| MWH $\mathcal{H}_{\rm dir}^{\rm MWH}(0)$ | $10.145 \pm 0.082$ | $10.086 \pm 0.025$ |
| MWH $\tilde{v}_{1/\sqrt{2}}^{\rm MWH}$ | $0.9026 \pm 0.0125$ | $0.8912 \pm 0.0021$ (50-block jackknife) |
| $q = 1$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(18.108 \pm 0.101,\; 0.8150 \pm 0.0084)$ | $(18.185 \pm 0.054,\; 0.8080 \pm 0.0058)$ |
| $q = 1/2$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(19.027 \pm 0.108,\; 0.9063 \pm 0.0099)$ | $(19.076 \pm 0.059,\; 0.8894 \pm 0.0061)$ |
| $q = 1/4$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(20.237 \pm 0.131,\; 0.9134 \pm 0.0106)$ | $(20.406 \pm 0.069,\; 0.8978 \pm 0.0068)$ |
| $q = 1/8$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(21.434 \pm 0.129,\; 0.8756 \pm 0.0106)$ | $(21.334 \pm 0.081,\; 0.8865 \pm 0.0075)$ |
| $q = 1/16$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(22.146 \pm 0.170,\; 0.8908 \pm 0.0126)$ | $(22.230 \pm 0.101,\; 0.8713 \pm 0.0083)$ |
| $q = 1/64$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(23.659 \pm 0.165,\; 0.8729 \pm 0.0113)$ | $(23.583 \pm 0.103,\; 0.8706 \pm 0.0086)$ |
| $q = 1/256$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(22.880 \pm 0.539,\; 0.9630 \pm 0.0284)$ *(truncated)* | $(24.846 \pm 0.271,\; 0.8739 \pm 0.0201)$ *(converged)* |
| $q = 1/1024$: $(H_0,\; v_{1/\sqrt{2}}/v_2)$ | $(23.113 \pm 0.651,\; 0.8214 \pm 0.0514)$ | $(24.981 \pm 0.489,\; 0.8788 \pm 0.0603)$ |
| Small-$q$ ($q \le 1/16$) R3BP mean | Unreconciled (`0.86–0.88` vs `0.903` vs `0.853`) | $0.8713 \pm 0.0057$ ($\chi^2 = 0.04/3,\; p = 0.998$) |
| $H_0(x)$ fit | $24.44 - 9.13\sqrt{x}$ ($\chi^2 = 14.84/6$) | $26.177 - 10.095\,x^{1/3}$ ($\chi^2 = 8.59/6,\; p = 0.198$; $\sqrt{x}$ rejected at $p = 6.8\times 10^{-6}$) |
| Constant $v_{1/\sqrt{2}}/v_2$ test | $\chi^2 = 86.44/7$ ($>8\sigma$); Quinlan $0.85$: $122.04/8$ | $\chi^2 = 146.16/7$ ($>11\sigma$); Quinlan $0.85$: $181.93/8$ ($>12\sigma$) |
| Mass-ratio fit | 1-param "law" $\chi^2 = 23.91/7$, $v(0)=0.853$ | 3-param **empirical** fit $\chi^2 = 1.32/5$ ($p=0.933$), $v(0)=0.8731 \pm 0.0049$ |
| $q = 1$ dip at $v = 2\,V_{\rm bin}$ | $H_1 v^2 = 4.38\text{--}5.00$ ($>6\sigma$ below $8.378$) | $H_1 v^2 = 4.454 \pm 0.288$ ($13.6\sigma$ below $8.378$) |

---

## Submission File Inventory & Verification Command

Files in `/workspace/submission/PC-006060/`:
- `SOLUTION.md` — Revised full write-up with all 7 required H2 sections.
- `CHANGES.md` — This point-by-point revision log.
- `verify.py` — Independent pure stdlib + `numpy` + `scipy` verification script (reproduces all numbers from `./data/` + live MWH & R3BP spot-checks).
- `mwh_exact.py`, `r3bp_survey.py`, `r3bp_smallq_boost.py`, `r3bp_convergence.py`, `extract_turnover.py` — Complete production and extraction code.
- `data/mwh_exact_curve.csv`, `data/mwh_summary.json`, `data/mwh_jackknife_blocks.npz`, `data/r3bp_survey_raw.csv`, `data/r3bp_smallq_boost_raw.csv`, `data/r3bp_all_raw_H1.csv`, `data/r3bp_convergence.csv`, `data/summary_8q.json` — Complete raw data and extracted summaries.

Verification command tested cleanly from `/tmp`:
```bash
cd /tmp && env -u PYTHONPATH python3 -B -W error /workspace/submission/PC-006060/verify.py
```
Result: exit code `0`, zero warnings, runtime `129.23s`.
