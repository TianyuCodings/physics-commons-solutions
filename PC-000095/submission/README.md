# PC-95 (PC-000095): Unexplained tracking residuals in historical Earth gravity assists

**Claim:** `partial result`

## Summary

This directory contains the revised solution and standalone offline verification suite for Physics Commons problem **PC-95** (*Unexplained tracking residuals in historical Earth gravity assists*), analyzing all **15 characterized Earth gravity assists (1990–2024)** plus the accelerometer-confirmed **BepiColombo Venus-2** flyby and **5 unanalyzed Earth flybys (2015–2026)** using embedded NASA/JPL Horizons ICRF closest-approach state vectors:

1. **Exact Stationary-GR Conservation, Audits of Biswas (2024) & Mirza (2019), and 15-Flyby Benchmark**:
   - **Stationary GR ($\Delta V_\infty \equiv 0$)**: Killing energy conservation ($\mathcal{L}_{\partial_t} g = 0$) enforces zero asymptotic velocity shift in Kerr and linearized Lense-Thirring spacetimes. Numerical Boyer-Lindquist Kerr geodesic integration on a NEAR-like inclined orbit gives $|\Delta V_\infty| = 8.882 \times 10^{-10}\text{ mm/s}$ ($|\Delta Q/Q| = 1.234 \times 10^{-13}$), and direct 1PN GE+GM integration on Iorio (2009) Table 1's NEAR state confirms $|\mathbf{v}\cdot\mathbf{a}_{\rm GM}| = 1.31 \times 10^{-29}\text{ km}^2/\text{s}^3$ and asymptotic $|\Delta V_\infty| = 0.000\text{ mm/s}$.
   - **Refutation of Biswas (2024, `arXiv:2411.12053`)**: Nonzero Frobenius twist ($|\omega| = 6.042 \times 10^{-23}\text{ m}^{-1}$ at NEAR) forbids diagonalization into a static metric; Eqs. (19)–(25) fabricate a spurious $O(A)$ eigenvalue shift inflated by $4.173 \times 10^6\times$ (solid sphere) / $5.034 \times 10^6\times$ (real Earth MoI) and violate Eq. (30) by $+1.579 \times 10^{-24}$; Eqs. (45)–(60) contain five further algebraic/physical errors; and Eq. (60) fails on the 9 post-2005 flybys ($\text{RMSE} = 2.82\text{ mm/s}$, $\chi^2 = 7145.3$, Juno $+7.04\text{ mm/s}$, Solar Orbiter $-4.29\text{ mm/s}$).
   - **Audit of Mirza (2019, *MNRAS* 489, 3232 / `arXiv:1909.08083`)**:
     - *Dimensional invalidity of Eq. (15)*: Mirza's Eq. (15), $K = 4\pi B_0^2 R$, is **not dimensionless**. In geometrized units ($G = c = 1$), $[B_0] = L^{-1}$ ($B_{\rm geom} = 1.437 \times 10^{-25}\text{ cm}^{-1}$ at $0.5\text{ G}$), so $[4\pi B_0^2] = L^{-2} \neq [2\omega/c] = L^{-1}$ and **$[K] = L^{-1}$ (inverse length)**, evaluating to $1.656 \times 10^{-40}\text{ cm}^{-1} = 1.656 \times 10^{-35}\text{ km}^{-1}$ (in cgs: $2.004 \times 10^9\text{ erg cm}^{-2}$). The genuine dimensionless Einstein-Maxwell GR magnetic metric-perturbation scale is $G u_B R_\oplus^2 / c^4 = \frac{1}{8\pi}(B_{\rm geom} R_\oplus)^2 = 3.344 \times 10^{-34}$.
     - *Published Table I vs. stated $1/h$ altitude law*: Mirza's published Table I reproduces rows 1–6 with constant $K = 3.1 \times 10^{-6}$ (actual $V_\infty$) and rows 7–12 with a blanket, altitude-independent $K/10 = 3.1 \times 10^{-7}$ and dummy $V_\infty = 10\text{ km/s}$ (giving $+0.6\text{ mm/s}$ for Juno at $561\text{ km}$, $+1.6\text{ mm/s}$ for EPOXI II at $43{,}415\text{ km}$, and $+1.7\text{ mm/s}$ for EPOXI III with a dropped minus sign; post-2005 Table I $\text{RMSE}(6) = 0.99\text{ mm/s}$, $\chi^2 = 584.9$; extended 9-flyby $\text{RMSE}(9) = 0.84\text{ mm/s}$, $\chi^2 = 613.9$, Solar Orbiter $-0.36\text{ mm/s}$; using actual $V_\infty$: $\text{RMSE}(9) = 0.42\text{ mm/s}$, $\chi^2 = 130.0$, Solar Orbiter $-0.38\text{ mm/s}$). This contradicts Mirza's stated $B_0^2 \propto 1/h$ altitude mechanism, which gives Juno $+11.48$ / Solar Orbiter $-8.42\text{ mm/s}$ uncapped ($\chi^2 = 20{,}320.6$) or Juno $+6.37$ / Solar Orbiter $-3.82\text{ mm/s}$ when capped at $h_0 = 1000\text{ km}$ ($\chi^2 = 5551.6$).
   - **Out-of-Sample Falsification by Solar Orbiter (2021-11-27, $h_p = 453.9\text{ km}$, $\Delta V_\infty = 0$)**: Simultaneously falsifies Acedo (2017) ($+6.95\text{ mm/s}$), Biswas (2024) ($-4.29\text{ mm/s}$), Anderson et al. (2008) ($-3.83\text{ mm/s}$), Jouannic et al. (2015) ($-1.15\text{ mm/s}$, plus Rosetta I $+0.03$ vs $+1.80\text{ mm/s}$), and Mirza's stated $1/h$ altitude law ($-8.42$ uncapped / $-3.82\text{ mm/s}$ capped). Also corrects EPOXI III's flyby date to **2010-06-27**.

2. **Resolution of the Jouannic et al. (2015) Direct-SRP Artifact**:
   - Fixed-SOI forward/backward perigee speed differencing inflates the true energy-equivalent speed change $\Delta\mathcal{E}/V_p$ via perigee-radius mismatches ($\delta r_p = -3.172$ to $-75.731\text{ m}$) by a parameter-free trajectory invariant of **$17.9\times$ (Galileo I)**, **$23.1\times$ (Galileo II)**, and **$45.5\times$ (NEAR)**, ruling out direct SRP.

3. **Untested Albedo-Outgassing Screening Hypothesis & Thermodynamic Feasibility**:
   - Extending Hoffmann & Budnik (2026, `arXiv:2609.23482`) via $32 \times 64$ Gauss-Legendre spherical-cap quadrature (error $3.038 \times 10^{-10}$) establishes the sublimation amplification identity $\mathcal{A}_{\rm sub} = c\,v_{\rm eff}/L_{\rm sub} = 4.503 \times 10^4$–$1.101 \times 10^5$, in-sample separation across all **10 first-pass Earth flybys** ($4/4$ vs $0/6$, Fisher exact $p = 1/210 \approx 0.0048$, excluding all 5 repeat passes Galileo II, Rosetta II/III, EPOXI II/III; excl. Cassini $p = 1/126$; excl. JUICE I $p = 1/84$), $\sim 10^6\times$ Clausius-Clapeyron thermal suppression on Juno and Solar Orbiter vs NEAR, and feasible water-ice sublimation budgets for NEAR ($14.31$–$33.76\text{ g}$) and Galileo I ($8.26$–$19.48\text{ g}$).
   - Explicitly documents proxy limitations (Rosetta III attitude mismatch vs Hoffmann & Budnik's $>4\times$ reconstructed reduction; fluence-only exceedance on cold passes OSIRIS-REx and JUICE Earth-2) and states the explicit 3-condition screening rule (`1st Earth pass` $\land$ $E_{\rm alb} > 50\text{ kJ/m}^2$ $\land$ $I_{\rm alb,peak} > 50\text{ W/m}^2$), predicting null for all 5 unanalyzed flybys pending independent out-of-sample tests.

## Files

- [`SOLUTION.md`](./SOLUTION.md) — Complete derivation, audits, 15-flyby benchmark tables, screening analysis, verification log, and references.
- [`verify.py`](./verify.py) — Standalone offline verification script (`python3 verify.py`, stdlib + `numpy` + `scipy` only, zero network calls, exits `0` in ~3.8 s).
- [`CHANGES.md`](./CHANGES.md) — Point-by-point Revision Round 2 summary (old vs. new numbers and updated GitHub issue fields).

## Verification

```bash
python3 verify.py
```

All assertions pass offline with exit code `0` in ~3.8 seconds (verified under Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3).
