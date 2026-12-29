# Revision Summary for Physics Commons PC-000831 (Issue #11889)

This document details how each of the three reviewer requests on GitHub issue `#11889` (`pc-intake:revision-1`) has been addressed in the revised [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py), together with additional technical fixes uncovered while auditing the previous submission.

---

## Reviewer Point 1: Finite Tsodyks–Markram Resource Ceiling ($\xi_{\mathrm{cap}}$) in Theorem 1B and Summary Table

**Reviewer request:** Withdraw or substantially narrow the claim in Theorem 1B and the summary table that long-range correlations need an unbounded resource ceiling, because it was tested only at $\tau_D = 51$; with the submission's own simulator (seeds 11 and 1), $\xi_{\mathrm{cap}} = 2.0$ gives $C(8) \approx 0.15\text{--}0.20$ at $\tau_D = 75$ (vs. $\approx 0$ at $51$), and $\xi_{\mathrm{cap}} = 5.0$ gives $C(8) \approx 0.09\text{--}0.18$ at $\tau_D = 60$.

**Changes made:**
- **Withdrew the unbounded-ceiling claim** throughout `## Result`, Theorem 1B, the Unified Identifiability Table (Row 4), `## Verification`, and `## Comparison with known results`.
- **Reproduced the reviewer's exact numbers** in [verify.py](verify.py) Module `[1B-iii](a)` using the original short-warmup protocol (`n_warm=6000, n_steps=6000`, $t_{\mathrm{warm}} = 120$, seeds `11` and `1`):
  - $\xi_{\mathrm{cap}} = 2.0, \tau_D = 51.0$: $C(8) = +0.0030$ (seed 11), $-0.0009$ (seed 1).
  - $\xi_{\mathrm{cap}} = 2.0, \tau_D = 75.0$: $C(8) = +0.1527$ (seed 11), $+0.1976$ (seed 1).
  - $\xi_{\mathrm{cap}} = 5.0, \tau_D = 51.0$: $C(8) = +0.1056$ (seed 11), $+0.0232$ (seed 1).
  - $\xi_{\mathrm{cap}} = 5.0, \tau_D = 60.0$: $C(8) = +0.1746$ (seed 11), $+0.0938$ (seed 1).
- **Identified the equilibration artifact & derived the exact $(\xi_{\mathrm{cap}}, \tau_D)$ phase boundary (Theorem 1B, part 3):**
  - The previous `n_warm = 6000` ($t_{\mathrm{warm}} = 120$) run at $\xi_{\mathrm{cap}} = 2.0, \tau_D = 51$ was shorter than the recharge timescale $\tau_R = \xi_{\mathrm{cap}}/\delta = 500$; once properly equilibrated ($t_{\mathrm{warm}} = 500$), even $\xi_{\mathrm{cap}} = 2.0, \tau_D = 51$ yields system-spanning avalanches ($\xi = 17.99, s_{\max} = 5143, C(8) = +0.629$).
  - Analytically, adding the finite-ceiling leak $-(\delta/\xi_{\mathrm{cap}})R$ preserves every deterministic and mean-field fixed point $(\rho^*, R^*)$ with $R^* < \xi_{\mathrm{cap}}$ at the exact renormalized timescale $\tau_D(\xi_{\mathrm{cap}}) = \tau_D^{(\infty)}/(1 - R^*/\xi_{\mathrm{cap}})$. Applied to Sun et al. (2025) SI Eq. (B5)'s turning points ($R_1 = 0.8990, \rho_1 = 0.0362$; $R_2 = 0.4387, \rho_2 = 0.7483$), this yields the shifted oscillatory/wave window $[\tau_D^{\mathrm{low}}(\xi_{\mathrm{cap}}), \tau_D^{\mathrm{high}}(\xi_{\mathrm{cap}})]$ and the exact ceiling pinch-off threshold $\xi_{\mathrm{cap}}^{\min} = \frac{R_1 R_2(\rho_2 - \rho_1)}{R_2\rho_2 - R_1\rho_1} = 0.9497$ (at $\tau_D^* = 152.57$).
  - Verified in [verify.py](verify.py) Module `[1B-iii](b)` ($t_{\mathrm{warm}}=500, t_{\mathrm{meas}}=400$, seed 11) with both $C(8)$ and Sun et al.'s spatiotemporal avalanche correlation length $\xi$: finite ceilings $\xi_{\mathrm{cap}} = 5.00, 2.00, 1.20$ all sustain system-spanning avalanches ($\xi = 17.75, 17.44, 17.40$) at their shifted $\tau_D$ and transition to the rigid up state above $\tau_D^{\mathrm{high}}(\xi_{\mathrm{cap}})$ ($95, 115, 150$), whereas below pinch-off ($\xi_{\mathrm{cap}} = 0.80 < 0.9497$) the oscillatory window closes and gives way to static bistability hysteresis ($\tau_D = 220$: low IC $\to \langle\rho\rangle = 0.076$ vs. high IC $\to \langle\rho\rangle = 0.852$, $\xi = 0.00$).

| Quantity / Claim | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Unbounded-ceiling claim | Claimed LRO collapses for $\xi_{\mathrm{cap}} \le 2.0$ and requires $\xi_{\mathrm{cap}} \gg a$ (tested only at $\tau_D = 51$, $t_{\mathrm{warm}} = 120$) | **Withdrawn.** Finite ceilings $\xi_{\mathrm{cap}} > \xi_{\mathrm{cap}}^{\min} \approx 0.950$ preserve LRO/avalanches at shifted $\tau_D(\xi_{\mathrm{cap}}) = \tau_D^{(\infty)}/(1 - R^*/\xi_{\mathrm{cap}})$; below $\xi_{\mathrm{cap}}^{\min}$ static bistability hysteresis replaces waves |
| $\xi_{\mathrm{cap}}=2.0$ check (orig. protocol) | Reported only $\tau_D = 51$: $C(8) = +0.0030$ | Reproduces both $\tau_D = 51$ ($+0.0030 / -0.0009$) and $\tau_D = 75$ ($+0.1527 / +0.1976$) on seeds 11 & 1, plus equilibrated $t_{\mathrm{warm}} = 500$ scan |
| $\xi_{\mathrm{cap}}=5.0$ check (orig. protocol) | Not tested | Reproduces $\tau_D = 51$ ($+0.1056 / +0.0232$) and $\tau_D = 60$ ($+0.1746 / +0.0938$) on seeds 11 & 1, plus equilibrated scan |

---

## Reviewer Point 2: Withdraw MILRO "Refutation" / Universal MD Impossibility Claims & Compute Avalanche Disruption/Recovery

**Reviewer request:** Withdraw the statements that MILRO is refuted and cannot reproduce the monocular deprivation results under any deprivation parameterization, or support them: the cited argument (`arXiv:2604.21071`, Sec. III.3) concerns disruption and recovery of power-law avalanche statistics, which was not computed; the flux identity fixes only $\langle R\rho \rangle$ and is applied to three chosen parameterizations; and the collapse in Theorem 1A is for a truncated system without resource replenishment.

**Changes made:**
- **Withdrew all statements claiming MILRO is "refuted"** or **"cannot reproduce Ma et al.'s MD results under any deprivation parameterization"** across `## Result`, `## Which open part`, Theorems 1A–1B, the Unified Identifiability Table (Row 4), `## Verification`, `## Comparison with known results`, and [verify.py](verify.py). Corrected the section citation from `Sec. III.C` to **`arXiv:2604.21071v3` Sec. III.3**.
- **Explicitly scoped Theorem 1A** to Sun et al. (2025) Sec. III Eq. (3) / SI Eq. (A1) — the **truncated replenishment-free PDE** ($\delta = 0$, omitting Landau–Ginzburg terms and noise). Clarified that Theorem 1A proves the omitted replenishment and bistable terms are essential (contradicting Sec. III's claim that they are ignorable), not that the full replenished SPDE collapses.
- **Explicitly scoped the stationary flux identity** $\langle R\rho \rangle = \delta\tau_D$ (and finite-ceiling generalization $\delta\tau_D(1 - \langle R\rangle/\xi_{\mathrm{cap}})$) as fixing **only the stationary expectation of $R\rho$**, tested on three specific fixed-$(\delta, \tau_D)$ deprivation parameterizations rather than arbitrary parameterizations. Explicitly listed general deprivation parameterizations (co-varying $\delta, \tau_D$, or coupled homeostatic synaptic plasticity) under open questions in `## Which open part`.
- **Directly implemented and ran Sun et al. (2025) Sec. VI.B spatiotemporal avalanche statistics** (threshold $\epsilon = 0.5$, 4-NN causal chaining within $\Delta_{tw} = 0.3$, percolation correlation length $\xi$, and discrete MLE exponent $\alpha_s$) on properly equilibrated 2D SPDE perturbation runs ($t_{\mathrm{warm}} = 600, t_{\mathrm{meas}} = 1000, t_{\mathrm{pert}} = 400$, seed 11) in [verify.py](verify.py) Module `[1B-iv]`:
  - **Transient resource shock ($R \to 0.15 R$, directly testing `arXiv:2604.21071` Sec. III.3):** Disrupts avalanches in MID $[480, 600]$ ($n_{\mathrm{av}} = 0, \xi = 0.00$) and **fully recovers both broad avalanches** ($n_{\mathrm{av}} = 449, s_{\max} = 5529, \xi = 18.08, \alpha_s = 1.82$) **and mean activity** ($\langle\rho\rangle: 0.369 \to 0.367$) in LATE $[600, 1000]$, explicitly confirming the qualitative recovery mechanism of `arXiv:2604.21071` Sec. III.3.
  - **Sustained excitability shift ($a: 1.00 \to 1.30$, fixed $\delta, \tau_D$):** Fixing a short-window transient artifact in the previous submission (which had measured `-93.4%` at $t \in [160, 240]$ while $R$ was still recharging), equilibrated runs show that avalanches are transiently disrupted in MID $[480, 600]$ ($n_{\mathrm{av}} = 0, \xi = 0.00$) and **recover in LATE $[600, 1000]$** ($n_{\mathrm{av}} = 368, s_{\max} = 3740, \xi = 17.42, \alpha_s = 1.80$) once $\langle R \rangle$ climbs from $0.622 \to 0.901$; however, stationary flux conservation ($\langle R\rho\rangle = 0.2143 \approx 0.204$) keeps $\langle\rho\rangle$ permanently depressed by **$-34.1\%$** ($0.369 \to 0.243$; deterministic $\rho^*$ shift $-41.6\%$) — i.e., avalanche recovery without firing-rate homeostasis.
  - **Sustained high-$h$ step ($h: 0.08 \to 0.04$):** Lowers $\langle\rho\rangle$ from $0.593 \to 0.481$ ($-18.9\%$) while doubling global oscillation amplitude ($\mathrm{std}(\bar\rho): 0.183 \to 0.365$, $\mathrm{Tr}\,J(0): +0.0138 \to +0.1675$; avalanches persist with $n_{\mathrm{av}}: 5029 \to 830, \xi: 17.67 \to 18.14$).
  - **Sustained low-$h$ step ($h: 10^{-7} \to 5\times 10^{-8}$):** Negligible disruption (MID $\xi = 17.95$, LATE $\xi = 17.72$).

| Quantity / Claim | Previous Submission | Revised Submission |
| :--- | :--- | :--- |
| Overall MILRO claim | "Refutation of MILRO"; "cannot reproduce Ma et al. MD under any deprivation parameterization" | **Withdrawn.** Scoped to structural audit of Sun et al. (2025) Eqs. (1)–(3) and tested fixed-$(\delta, \tau_D)$ perturbations; general parameterizations explicitly left open |
| Theorem 1A scope | Implied refutation of MILRO LRO | Explicitly scoped to Sun et al. Sec. III's **truncated replenishment-free PDE** ($\delta = 0$), showing omitted terms are essential |
| Post-perturbation avalanches | Not computed; cited `Sec. III.C` | Computed via Sun et al. Sec. VI.B algorithm; confirms avalanche disruption & recovery for transient $R$-shock and sustained $a$-step (`arXiv:2604.21071v3` Sec. III.3), while quantifying rate–avalanche split under $\langle R\rho\rangle = \delta\tau_D$ |
| Sustained $a: 1.00 \to 1.30$ SPDE $\langle\rho\rangle$ | `-93.4%` (`0.8174 -> 0.0543`, unequilibrated transient) | Equilibrated `-34.1%` (`0.369 -> 0.243`) with recovered avalanches ($\xi = 17.42, \alpha_s = 1.80$) and $\langle R\rangle: 0.622 \to 0.901$ |

---

## Reviewer Point 3: Remove Claim That the Masking Strip Explains Ma et al.'s `< 0.5%` Result

**Reviewer request:** Remove the claim that the masking strip explains the `< 0.5%` result of Ma et al., because in their preprint (`bioRxiv 503243v1`) that figure is the share of simulated models, over three network connectivity parameters, that satisfied the experimental constraints, whereas `0.649%` is a width in the mismatch between E and I input deprivation that depends on chosen weights and tolerance (and is not below `0.5%`).

**Changes made:**
- **Verified directly from Ma et al.'s primary text** (`Neuron` 2019 PMC6934140 Results & Fig. 3B; preprint `bioRxiv 503243v1`, DOI `10.1101/503243`): *"We explored >400 combinations of three parameters: i) the fraction of inhibitory neurons in the network, ii) the fraction of excitatory neurons contacted by each inhibitory neuron, and iii) the fraction of inhibitory neurons receiving external input. Less than 0.5% of the models satisfied these constraints (Fig 3B)."*
- **Removed every claim** in `## Result`, Theorem 2.3, `## Comparison with known results`, and [verify.py](verify.py) (line 436) stating that the `0.649%` masking strip explains or matches Ma et al.'s `< 0.5%` model fraction (and also removed the overclaim that Theorem 2.3 explains Fig. 3C's insensitivity to STDP, SS, and $W_{EE}$).
- **Retained Theorem 2.3 strictly as what it proves:** an exact acute linear-response sensitivity law for differential afferent deprivation $(\epsilon_E, \epsilon_I)$ prior to slow plasticity, with strip width $\Delta(\epsilon_I - \epsilon_E) = 2\delta_{\mathrm{tol}} \frac{D r_E^*}{W_{EI} h_I} \propto (1-\lambda_+)$ ($0.649\%$ for our illustrative baseline weights at $\lambda_+ = 0.99, \delta_{\mathrm{tol}} = 0.25$—explicitly stating its dependence on weights, equilibrium drives, and tolerance $\delta_{\mathrm{tol}}$, and explicitly contrasting it with Ma et al.'s `< 0.5%` share of 3-parameter spiking-network models).

---

## Additional Technical Tightening from Internal Audit

1. **Ma et al. (2019) STAR Methods plasticity topology (Theorem 2.2):** Replaced the loose claim that Ma et al.'s STAR Methods literally sets $(f_E, f_I) = (1, 0)$ with the exact published statement: in Ma et al. STAR Methods, I-SS acts only on $I\to I$ ($f_I = 0$), while E-SS acts on both $E\to E$ and $I\to E$ alongside inhibitory STDP on $I\to E$; thus $(f_E, f_I) = (1, 0)$ is a pure disinhibitory boundary case of the $f_E + f_I = 1$ invariant family.
2. **Exact Automatic ISN threshold (Theorem 2.4, part 1):** Replaced the qualitative statement with the exact identity $W_{EE} = \lambda_+ + \frac{W_{EI} W_{IE}}{\lambda_+ + W_{II}} > \lambda_+$, proving $W_{EE} > 1$ strictly whenever $1 - \lambda_+ < \frac{W_{EI} W_{IE}}{\lambda_+ + W_{II}}$.
3. **Prior GitHub submissions (`## Comparison with known results`):** Updated to reference `#11889` accurately as the prior version of this PC-831 submission.
