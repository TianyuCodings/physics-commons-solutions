# PC-000823: Present-Day Radiogenic Heat and Secular Cooling of Earth

This directory contains the revised submission (Revision Round 2) for Physics Commons problem **PC-000823** (`OpenRSI-Foundation/physics-commons#11615`).

## Files

- [`SOLUTION.md`](SOLUTION.md) — Complete write-up with analytical derivations (Theorems 1 & 2), 3D lateral-heterogeneity counterexample (Šrámek et al. 2013, Model `P1`), continuous inter-site correlation sweep ($\rho \in [0, 1]$), like-for-like Li & Xin (2024) beta-spectrum shift audit, full Bayesian heat-budget tables, verification summary, primary sources, and literature comparison.
- [`verify.py`](verify.py) — Self-contained Python 3 verification script (standard library, `numpy`, and `scipy` only; no network access; exits `0` under `python3 -W error` in $\sim 1\text{--}1.5\;\text{min}$) that deterministically reproduces every theorem, benchmark, table entry, and automated assertion in `SOLUTION.md`.
- [`CHANGES.md`](CHANGES.md) — Revision Round 2 summary addressing the reviewer's request on the like-for-like Li & Xin (2024) spectrum shift (with old vs. new numbers and ready-to-apply GitHub issue & README replacement text).

## Summary of Headline Results (1D Spherically Symmetric Mantle, Enomoto 2007 Spectra, $\rho = 1.0$, $\rho_H = 1.0$)

> **Scope note:** All radial mantle bounds (Theorem 1) and credible intervals assume a **spherically symmetric (1D radial) mantle** with radially non-increasing HPE concentration ($a_X'(r) \le 0$) and **do not include 3D lateral mantle heterogeneity** (e.g., basal piles / LLSVPs, which reach $\approx 1.16\times$ the homogeneous response directly above a 10%-mass, sixfold-enriched CMB pile; Šrámek et al. 2013, Model `P1`).

On the peer-reviewed 3-site dataset (KamLAND 2022 2D profile + Borexino 2020 + SNO+ PRL 2026), unified global LITHO1.0 (`E4_W20`) achieves the lowest $\chi^2$ at every $\rho \in [0, 1]$ ($1.59/2$ at $\rho = 1.0$, $0.78/2$ at $\rho = 0.0$, vs. $1.60/2$ and $1.39/2$ for `E2_SM22`) and is therefore included in our primary equal-weight 4-ensemble Bayesian model average (`BMA {E1..E4}`).

| Quantity | Peer-Reviewed 3-Site **BMA `{E1..E4}`** [Primary] | Peer-Reviewed 3-Site `E4_W20` ($\chi^2 = 1.59/2$) | Peer-Reviewed 3-Site `E2_SM22` ($\chi^2 = 1.60/2$) | Extended 4-Site (+JUNO prel.) **BMA `{E1..E4}`** | Extended 4-Site (+JUNO prel.) `E1_LD26` |
|---|---|---|---|---|---|
| Mantle signal $S_M(\mathrm{U}+\mathrm{Th})$ [TNU] | **$9.0^{+6.0}_{-5.2}$** | $7.8^{+6.5}_{-5.0}$ | $7.2^{+5.0}_{-4.2}$ | **$11.8^{+6.0}_{-5.8}$** | $15.0^{+5.2}_{-5.2}$ |
| Total radiogenic heat $H_{\text{rad}}$ [TW] | **$21.0^{+7.7}_{-6.6}$** $[11.5, 33.9]$ | $18.6^{+8.4}_{-6.3}$ | $18.8^{+6.4}_{-5.2}$ | **$24.9^{+7.7}_{-7.2}$** $[13.7, 37.9]$ | $28.9^{+7.0}_{-6.7}$ |
| Total primordial + IC solidification $Q_{\text{prim}}$ [TW] | **$25.7^{+6.8}_{-7.9}$** $[12.4, 35.8]$ | $28.0^{+6.5}_{-8.6}$ | $27.8^{+5.6}_{-6.6}$ | **$21.8^{+7.5}_{-8.0}$** $[8.4, 33.3]$ | $17.8^{+7.0}_{-7.3}$ |
| Sensible secular cooling $Q_{\text{sec,sens}}$ [TW] | **$20.4^{+6.9}_{-8.0}$** $[6.9, 30.8]$ | $22.7^{+6.6}_{-8.6}$ | $22.5^{+5.8}_{-6.8}$ | **$16.5^{+7.6}_{-8.1}$** $[2.9, 28.3]$ | $12.5^{+7.1}_{-7.4}$ |
| Mantle secular cooling $Q_{S,\text{mantle}}$ [TW] | **$15.1^{+7.2}_{-8.3}$** $[1.3, 26.1]$ | $17.4^{+6.9}_{-8.7}$ | $17.3^{+6.1}_{-7.1}$ | **$11.2^{+7.8}_{-8.3}$** $[-2.7, 23.5]$ | $7.2^{+7.4}_{-7.6}$ |
| Convective Urey ratio $UR_{\text{conv}}$ | **$0.35^{+0.20}_{-0.18}$** | $0.29^{+0.22}_{-0.18}$ | $0.29^{+0.17}_{-0.14}$ | **$0.45^{+0.20}_{-0.20}$** | $0.55^{+0.18}_{-0.17}$ |
| $P(Q_{\text{prim}} > 0)$ / $P(Q_{\text{sec,sens}} > 0)$ | **$99.87\%$ / $99.21\%$** | $99.87\%$ / $99.30\%$ | $99.99\%$ / $99.88\%$ | **$99.50\%$ / $97.57\%$** | $98.99\%$ / $95.13\%$ |

- **Like-for-like Li & Xin (2024) beta-spectrum shift:** Using the **same KamLAND likelihood in both runs**, replacing Enomoto (2007) with Li & Xin (2024) shifts $H_{\text{rad}}$ upward by **$+3.18\text{ to }+3.86\;\text{TW}$** with KamLAND's official 2D profile on both sides (flux/signal axis rescaled by $34.0/33.5$: $+3.18\;\text{TW}$ in 3-site `E2_SM22`, $+3.86\;\text{TW}$ in 4-site `E1_LD26`, $+3.22\;\text{TW}$ in `3-site BMA {E1..E4}` $\to 24.2^{+8.2}_{-7.6}\;\text{TW}$, $+3.79\;\text{TW}$ in `4-site BMA {E1..E4}` $\to 28.7^{+8.2}_{-7.9}\;\text{TW}$), lowering $Q_{\text{sec,sens}}$ by **$-3.12\text{ to }-3.87\;\text{TW}$**; using a split-Gaussian KamLAND likelihood on both sides yields **$+3.01\text{ to }+3.67\;\text{TW}$** in $H_{\text{rad}}$ and **$-2.96\text{ to }-3.67\;\text{TW}$** in $Q_{\text{sec,sens}}$.
- **Inter-site correlation sensitivity ($\rho \in [0, 1]$):** `E1_LD26` 4-site uniform-mantle significance varies smoothly from $3.43\sigma$ ($\rho = 0$) through $3.00\sigma$ ($\rho = 0.50$) to $2.65\sigma$ ($\rho = 1.0$), and `E4_W20` 4-site goodness of fit from $p = 0.085$ ($\rho = 0$) through $p = 0.042$ ($\rho = 0.50$) to $p = 0.010$ ($\rho = 1.0$), without uniquely identifying which modeling assumption fails in the joint 4-site test.

## Reproduce

```bash
python3 -W error verify.py
```

Requires only Python 3 standard library, `numpy`, and `scipy` (no network calls; runtime $\sim 1\text{--}1.5\;\text{min}$, exit code `0`). See [`SOLUTION.md`](SOLUTION.md) for the complete derivation, tables, and sources.
