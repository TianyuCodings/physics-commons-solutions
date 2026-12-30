# PC-811: Outer-core light elements — H 0.070–0.206 wt% LP (0.146 wt% median) conditional on Huang et al. (2026) H/Si vs. 0–0.88 wt% LP without H/Si

Revision Round 2 submission for Physics Commons problem **PC-811 (`PC-000811`, Issue #11606)**: *Light-element abundances in Earth's liquid outer core*.

For the complete derivation, proofs, verification tables (`V0`, `V1A`, `V1B`, `V2`, `V3`, `V4`), primary sources, and literature comparison, see [`SOLUTION.md`](SOLUTION.md). For the itemized response to reviewers and exact GitHub issue updates, see [`CHANGES.md`](CHANGES.md).

## Summary of Principal Results

1. **Bulk 5-element outer-core mass fractions (explicitly separating without-H/Si vs. conditional-on-Huang-2026-H/Si bounds):**

| Element | Deterministic LP **WITHOUT H/Si** (`LP-1b` PREM / `LP-1c` EPOC, Gan26 Fe + S,C) [All 4 baselines `LP-1a–1d`] | Balanced 8-Model Bayesian **WITHOUT H/Si** (`M1`+`M1T`, benchmark $r_{\text{depth}}=0.80$; varies strongly with $r_{\text{depth}}$): Median [90% CI], wt% | Deterministic LP **CONDITIONAL on Huang26 H/Si $\in [0.85,1.15]$** + S,C (`LP-3` PREM / `LP-4` EPOC, Gan26 Fe) | Balanced 8-Model Bayesian **CONDITIONAL on Huang26 H/Si $= 1.0 \pm 0.15$** (`M2a`+`M3`, robust across $r_{\text{depth}}\in[0,0.95]$): Median [90% CI], wt% | Conditional 21-Model Structural Union (90% union), wt% |
|---|---|---|---|---|---|
| **H** | **0.000–0.875** (PREM) / **0.000–0.739** (EPOC) [**0.000 to 0.601–0.875**] | **0.078 [0.006–0.270]** (9.6 [0.8–33.2] oceans) | **0.070–0.206** (8.6–25.3 oceans; *conditional*) | **0.146 [0.107–0.187]** (18.0 [13.1–23.0] oceans; *conditional*) | **[0.072–0.235]** (8.9–28.9 oceans) |
| **C** | **0.00–0.60** (0.00–1.69 without S,C) | **0.10 [0.01–0.33]** | **0.00–0.60** | **0.10 [0.01–0.33]** | **[0.00–0.48]** |
| **O** | **0.00–5.32** (PREM) / **0.00–4.14** (EPOC) [**min O = 0.00**] | **1.56 [0.20–3.32]** | **0.34–4.81** (PREM) / **0.00–3.63** (EPOC) (*conditional*) | **1.39 [0.14–3.03]** | **[0.04–4.18]** |
| **Si** | **0.06–5.77** (PREM) / **0.15–5.77** (EPOC) [**0.06–6.74**] | **4.56 [3.17–5.65]** | **2.22–5.17** (*conditional*) | **4.29 [3.45–5.04]** | **[2.21–5.31]** |
| **S** | **1.10–2.30** (0.00–5.71 without S,C) | **1.46 [0.96–1.95]** | **1.10–2.30** | **1.45 [0.93–1.96]** | **[0.73–2.11]** |
| **$T_{\text{ICB}}$** | — | **5363 [5056–5642] K** | — | **5329 [5083–5545] K** | **[4810–5620] K** |

- Without Huang et al. (2026)'s H/Si constraint, deterministic LP polytopes (`LP-1a–1d`, retaining S $\in [1.1, 2.3]$, C $\le 0.6$ wt%) allow **$w_{\text{H}} = 0.000$ to $0.601\text{--}0.875$ wt%**, **$w_{\text{O}}^{\min} = 0.00$ wt%**, and **$w_{\text{Si}}$ down to $0.06$ wt%**.
- **Conditional on Huang et al. (2026) H/Si** (plus cosmochemical S, C windows), the H upper bound is cut from Huang et al.'s $0.36$ wt% by **43% in LP** ($0.070\text{--}0.206$ wt%, $w_{\text{Si}} \ge 2.22$ wt%) and **48% in balanced 8-model Bayesian synthesis** ($0.146\,[0.107\text{--}0.187]$ wt%), with positive PREM LP lower limit $w_{\text{O}} \ge 0.34$ wt% ($0.00$ wt% on EPOC).

2. **Theorem 1 & Covariance Sensitivity Test Across PREM and EPOC (`verify.py` Sections 2 & 4F):**
- Under ideal mixing, $\rho_k^{-1}$ and $(\rho_k V_{P,k})^{-2}$ are exact affine functions of $\mathbf{w}$ (verified to $<7\times 10^{-16}$), upper-$V_P$ bounds are convex quadratic inequalities, and coupling seismic + ICB + APT H/Si + S, C collapses the SVD condition number from $\kappa = 660.1$ to $7.0$.
- **Covariance sensitivity test (NOT a reconciliation of Liu & Jing 2024 with Huang et al. 2026):** Sweeping the uncalibrated FPMD depth-error correlation $r_{\text{depth}} \in [0, 0.95]$ drives the unconstrained seismic+ICB+eutectic MLE molar H/Si ratio continuously across **$3.11 \to 2.04 \to 0.98 \to 0.00$** (PREM, LJ24 Fe), **$6.08 \to 2.82 \to 1.12 \to 0.10$** (PREM, Gan26 Fe), **$1.73 \to 1.06 \to 0.60 \to 0.00$** (EPOC, LJ24 Fe), and **$3.46 \to 2.20 \to 0.67 \to 0.00$** (EPOC, Gan26 Fe) at $r_{\text{depth}} = 0, 0.50, 0.80, 0.95$ (with EPOC at $0.60\text{--}0.67$ for $r_{\text{depth}} = 0.80$). Thus agreement with $\text{H/Si} \approx 1$ is strongly parameter- and reference-model-dependent. In Bayesian MCMC (Table V4), without-H/Si `M1` posteriors depend strongly on $r_{\text{depth}}$ ($w_{\text{H}}$ median $0.518 \to 0.072$ wt% on PREM Gan26), whereas conditional-on-H/Si `M2a` H posteriors are nearly invariant ($0.131\text{--}0.137$ wt% PREM, $0.140\text{--}0.146$ wt% EPOC across $r_{\text{depth}} \in [0, 0.95]$).

3. **Theorem 2 — Assumption-Explicit Fe–C Nucleation Audit (`verify.py` Section 3):**
- Excluding Wilson et al. (2025)'s homogeneous binary Fe–C nucleation window ($x_{\text{C}} \ge 10\text{--}11.1\text{ mol\%}$) holds **strictly for the 20 listed baseline and single-perturbation assumption sets (Table V1A, including the assumed linear 330 GPa eutectic limit $\sum w_i/w_i^{\text{eut}} \le 1$)**, which certify $x_{\text{C}}^{\max} \le 9.66\text{ mol\%}$ ($\delta T \ge 465\text{--}672$ K $> 420$ K; all strong-duality gaps $\le 2.5\times 10^{-16}$).
- **Combined relaxations and no-eutectic boundary (Table V1B):** Starting from Case 15 (EPOC + Badro15 Fe, $9.66\text{ mol\%}$), any single relaxation (`MG82`, `D_C=0.50`, `±2.16% tol`, or `eut<=1.15`) raises $x_{\text{C}}^{\max}$ to **$11.75\text{--}12.69\text{ mol\%}$**, and combining `eut<=1.15 + D_C=0.50 + ±2.16% tol` reaches **$16.32\text{ mol\%}$**; dropping the linear eutectic limit entirely gives **$20.65\text{--}24.35\text{ mol\%}$**.
- **Pure-seismic profile likelihood with zero artificial penalty (Table V2):** Without eutectic at $r_{\text{depth}} = 0.80$, PREM pure-seismic tension is **$2.5\sigma$ ($10.0$ mol%), $2.8\sigma$ ($11.07$ mol%), and $3.8\sigma$ ($15.2$ mol%)** ($3.4\text{--}5.1\sigma$ with self-consistent $T_{\text{ICB}}$). Under strict `eut <= 1.0`, pure-seismic tension is $7.7\text{--}9.6\sigma$ at $10$ mol% and **$15.2$ mol% is strictly infeasible** ($\text{eut}_{\min} = 1.061 > 1.0$; no artificial penalty $\sigma$ is reported). Under relaxed `eut <= 1.15` + extreme combined baselines (`EPOC + Badro15 + D_C=0.50 + MG82`), pure-seismic tension at $r_{\text{depth}} = 0.80$ is $2.8\text{--}5.8\sigma$ ($1.9\text{--}3.5\sigma$ with inflated FPMD systematics).

## Files & Reproduction

- [`SOLUTION.md`](SOLUTION.md) — Full revised write-up (Title + 7 required sections).
- [`verify.py`](verify.py) — Standalone Python 3 verification script (`stdlib`, `numpy`, `scipy` only; zero network calls; zero external files).
- [`CHANGES.md`](CHANGES.md) — Itemized Revision Round 2 changelog + exact drop-in replacement text for GitHub Issue #11606.

Run standalone verification:
```bash
python3 -W error verify.py
```
Expected result: exit code `0`, zero warnings, all assertions and dual certificates passed (runtime ~52 s).
