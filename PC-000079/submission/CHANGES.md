# Summary of Revisions Addressing Reviewers' Requests on PC-000079 (Issue #11479)

Every point raised by the reviewers and the automatic arXiv citation check on issue #11479 has been addressed in full in `/workspace/submission/PC-000079/SOLUTION.md` and `/workspace/submission/PC-000079/verify.py` (76.03 s runtime, exit code 0, zero silent fallbacks).

---

## Request 1: Eliminate Solver Fallbacks (`Z_mag = 1e6` in `solve_decaying_B`, `Z = 1e8` in `solve_at_G`) and Revise All Affected `Y_tot`, `Y_bol`, and Conclusions

### Root Cause Diagnosed
- In the previous `verify.py`, `solve_at_G` capped its search at `log10(Z) = 8` and silently fell back to `Z_root = 1e8` when no sign change occurred (leaving `Z_out/Z` between 2 and 7 on five of the six $\Gamma = 300$ benchmarks and on GRB 221009A at $\Gamma = 600$). This occurred because the fixed cutoff `u_max_factor = 3e3` truncated the KN-hardened electron tail far below the equipartition energy $u_{\rm eq}$, pushing the fixed-cutoff root above $10^8$, and the photon grid stopped at $\varepsilon_{\min} = 10^{-6}$ without low-frequency tail completion.
- In `solve_decaying_B`, the search stopped at `log10(Z_mag) = 6` and silently returned `Z_mag = 1e6` on five rows ($\Gamma = 300, \kappa_B \in \{1.0, 0.1, 0.01\}$; $\Gamma = 500, \kappa_B \in \{1.0, 0.1\}$).

### Fixes Implemented
1. **Zero silent fallbacks everywhere:** Replaced both solvers with dynamic bracket expansion (`solve_closure_root` up to $\log_{10} Z = 30$; `solve_exp_decaying_B_uncapped` up to $\log_{10} Z_{\rm mag} = 35$) followed by `brentq` (`xtol=1e-9`/`1e-8`) with mandatory assertions `abs(Z_out / Z_root - 1.0) < 1e-7` and `abs(ln(g_end / gamma_c)) < 1e-7`. If no root is found within the search range, the solver explicitly reports non-existence rather than substituting a fallback value.
2. **Exact analytical low-frequency tail completion & cutoff convergence:** Added the exact incomplete Mellin integral $G_{4/3}(B) = \int_0^B b^{1/3} f_{\rm KN}(b)\,db$ (verified to $1.02\times 10^{-10}$ against `quad`) below $\varepsilon_{\min}$ in `ExactKNSolver`, and evaluated all deep-runaway $\Gamma = 300, 600$ benchmark roots at $u_{\max}/r_\gamma = 10^{10}$ (`280x400`), asserting $Y(u_{\max}) < 10^{-5}$ (and verifying $0.88\%$ convergence against $u_{\max}/r_\gamma = 10^{11}$ on the deepest runaway point, GRB 221009A at $\Gamma = 300$). We also proved analytically in Section 3 of `SOLUTION.md` that for $p < 10/3$ this converged $u_{\max} \gg u_{\rm eq}$ root is the strict cutoff-independent **lower bound** on $Y_{\rm bol}$ (any finite physical cutoff $u_{\max} < u_{\rm eq}$ gives larger $Y_{\rm bol}$).
3. **Theorem 3 decaying-$B$ closure (two complementary zero-fallback treatments):**
   - **Part 5A (Fully self-consistent top-hat magnetized layer):** Solved exact in-layer QED KN closure using `ExactKNSolver` at $(w_0\kappa_B^{4/3}, b_{c,0}\kappa_B^{1/3})$ coupled to exact downstream IC integration (eliminating arbitrary exponential-cutoff choices, matching Theorem 2 identically at $\kappa_B = 1$, zero fallbacks, residuals $\le 3.5\times 10^{-10}$).
   - **Part 5B (Uncapped fixed-observed-spectrum exponential-decay ODE):** Expanded the search dynamically to $\log_{10} Z_{\rm mag} = 35$ with zero fallbacks (residuals $\le 1.3\times 10^{-9}$) and added the magnetic-confinement diagnostic $r_L/\Delta' = \gamma_c m_e c^2/(e B'_i R/\Gamma)$.

### Before / After Numbers (Request 1)

| Benchmark ($\Gamma = 300$) | Old `Y_bol` (prev. `Z=1e8` fallback) | New Converged Root `Z` (err) | New Converged `Y_bol` | Peak Shift $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0}$ |
|---|---:|---:|---:|---:|
| Ravasio+19 canonical | $2.20\times 10^2$ (`u=3e3`) | $5.82\times 10^3$ ($6.9\times 10^{-14}$) | **$63.1$** | $1.78\times 10^6$ |
| Oganesyan+17 XRT+GBM | $1.50\times 10^6$ (fallback) | $4.28\times 10^5$ ($3.1\times 10^{-13}$) | **$855$** | $1.55\times 10^9$ |
| GRB 160625B-like | $1.16\times 10^5$ (fallback) | $1.01\times 10^5$ ($2.6\times 10^{-13}$) | **$407$** | $4.83\times 10^8$ |
| Fast-pulse ($\delta t = 10\text{ ms}$) | $3.40\times 10^6$ (fallback) | $2.14\times 10^6$ ($1.2\times 10^{-11}$) | **$3.29\times 10^3$** | $2.10\times 10^{11}$ |
| GRB 221009A ($\delta t = 0.1\text{ s}$) | $4.09\times 10^6$ (fallback) | $2.34\times 10^7$ ($3.8\times 10^{-11}$) | **$1.69\times 10^4$** | $2.49\times 10^{13}$ |
| Poolakkil+21 Short GRB | $2.04\times 10^5$ (fallback) | $3.94\times 10^4$ ($1.1\times 10^{-11}$) | **$246$** | $1.84\times 10^8$ |

| Theorem 3 Decaying-$B$ Row | Old Capped `Z_mag` / `Y_tot` | Uncapped Exp. Fixed-Spec Root `Z_mag` / `Y_tot` (`r_L/Delta'`) | Self-Consistent Top-Hat `Z_mag` / `Y_tot` (`pk_ratio`) |
|---|---|---|---|
| $\Gamma=300, \kappa_B=1.0$ | $1.00\times 10^6$ / $1.04\times 10^6$ | $1.16\times 10^{22}$ / $4.23\times 10^{20}$ (`1.38e16`, unconfined) | $5.85\times 10^3$ / $106.2$ ($1.80\times 10^6$) |
| $\Gamma=300, \kappa_B=0.1$ | $1.00\times 10^6$ / $2.88\times 10^5$ | $2.30\times 10^{18}$ / $1.51\times 10^{17}$ (`2.73e11`, unconfined) | $77.6$ / $8.70$ ($464$) |
| $\Gamma=300, \kappa_B=0.01$ | $1.00\times 10^6$ / $9.20\times 10^4$ | $1.78\times 10^{10}$ / $1.28\times 10^9$ (`2.12e2`, unconfined) | $3.43$ / $1.02$ ($2.12$) |
| $\Gamma=300, \kappa_B=0.003$ | $2.17\times 10^5$ / $1.59\times 10^4$ | $2.24\times 10^5$ / $1.65\times 10^4$ (`7.99e-4`, confined) | $1.57$ / $0.447$ ($1.29$) |
| $\Gamma=300, \kappa_B=0.001$ | $2.53$ / $0.664$ | $2.54$ / $0.665$ (`3.01e-9`, confined) | $1.17$ / $0.280$ ($1.09$) |
| $\Gamma=500, \kappa_B=1.0$ | $1.00\times 10^6$ / $2.18\times 10^5$ | $9.24\times 10^{14}$ / $3.36\times 10^{13}$ (`6.58e8`, unconfined) | $121$ / $6.36$ ($1.08\times 10^3$) |
| $\Gamma=500, \kappa_B=0.1$ | $1.00\times 10^6$ / $1.00\times 10^5$ | $1.60\times 10^{11}$ / $1.05\times 10^{10}$ (`1.14e4`, unconfined) | $4.40$ / $1.23$ ($2.61$) |
| $\Gamma=500, \kappa_B=0.01$ | $4.32$ / $1.08$ | $4.34$ / $1.08$ (`3.09e-8`, confined) | $1.22$ / $0.296$ ($1.12$) |

- **Updated Theorem 3 conclusions:** Removed the false claim that $\Upsilon_{\rm down} = 68\text{--}182$ ($\Gamma=300$) and $11\text{--}24$ ($\Gamma=500$) hold across all $\kappa_B \in [10^{-3}, 1]$ in the fixed-spectrum ODE (those values came from the `Z_mag = 1e6` cap; at the true unconfined runaway roots $\Upsilon_{\rm down}$ drops to $1.2\text{--}4.1$, while on the confined viable rows $\Upsilon_{\rm down} = 20\text{--}182$). Replaced the qualitative $\kappa_B \lesssim 10^{-3}$ threshold with exact intact-peak viable ceilings in the self-consistent top-hat model: **$\kappa_B \le 0.0050$ ($B'_i \ge 404\text{ G}$, $\Upsilon_{\rm down} = 102$) at $\Gamma = 300$** and **$\kappa_B \le 0.0383$ ($B'_i \ge 87.3\text{ G}$, $\Upsilon_{\rm down} = 12.7$) at $\Gamma = 500$**, and noted the finite-$\Upsilon_{\rm down}$ saturation $1 - \mathcal{O}(1/\Upsilon_{\rm down})$ near the complete-cooling floor $Y_{\rm bol}^{\rm floor} = 0.2046$.

---

## Request 2: Revise GRB 221009A Exclusion at $\Gamma = 600$ — Cutoff Convergence, Variability Timescale Justification, and Withdrawing the "Five Orders of Magnitude" Claim

### Fixes Implemented
1. **Explicit withdrawal of the "five orders of magnitude" claim:** Removed the erroneous claim that uniform-shell electron synchrotron at $\Gamma = 600$ is excluded by $>10^5\times$ ($Y_{\rm bol} = 1.42\times 10^5$). That figure was both unconverged/capped (`Z = 1e8`, `u_max/r_g = 3e3`) and evaluated at $\delta t = 0.1\text{ s}$ rather than Pe'er & Zhang (2024)'s macroscopic pair-line timescales.
2. **Explicit electron-cutoff convergence demonstrated (Section 4B, Part 1):** At $\Gamma = 600, \delta t = 0.1\text{ s}$, raising $u_{\max}/r_\gamma$ across $3\times 10^3 \to 3\times 10^4 \to 3\times 10^5 \to 3\times 10^6 \to 3\times 10^7 \to 3\times 10^8$ yields converged true roots with $Y_{\rm bol} = 4.35\times 10^6 \to 1.19\times 10^3 \to 359 \to 318 \to 310 \to 310$ ($0.21\%$ difference between $3\times 10^7$ and $3\times 10^8$; $Y(u_{\max}) = 1.7\times 10^{-7}$). Because the Bohm synchrotron burnoff cutoff lies lower ($\gamma_{\rm burn}/\gamma_m \approx 404$), $Y_{\rm bol} = 310$ is the strict cutoff-independent lower bound at $\delta t = 0.1\text{ s}$.
3. **Literature-grounded timescale analysis (Section 4B, Part 2 & Part 3):** We downloaded and read Pe'er & Zhang (2024, `arXiv:2407.16241`), Lesage et al. (2023, `arXiv:2303.14172`), Frederiks et al. (2023, `arXiv:2302.13383`), Burns et al. (2023, `arXiv:2302.14037`), and An et al. (2023, `arXiv:2303.01203`), documenting the two distinct physical timescales:
   - **Sub-pulse MVT (Lesage et al. 2023, Sec. 4.2):** $0.01\text{--}1\text{ s}$ outside the BTI and conservatively $\Delta t_{\rm min} \approx 0.1\text{ s}$ during the saturated peak ($R = 2.16\times 10^{15}\text{ cm}$ at $\Gamma = 600$ — which is already incompatible with Pe'er & Zhang's pair-line radius $r_{\rm dis} \sim 3.5\times 10^{16}\text{--}1.08\times 10^{17}\text{ cm}$ in a single uniform shell).
   - **Macroscopic pair-line dissipation timescales (Pe'er & Zhang 2024):** Sec. 4.1 fitted solution $\Gamma = 620, \Delta t^{\rm ob.} = 3.0\text{ s}, r = \Gamma^2 c\Delta t^{\rm ob.} = 3.5\times 10^{16}\text{ cm}$ ($\delta t_{\rm eff} = 1.52\text{ s}$ in $R = 2\Gamma^2 c\delta t$); Eq. (2) fiducial $\Delta t^{\rm ob.} = 10\text{ s}, r = \Gamma^2 c\Delta t^{\rm ob.} = 1.08\times 10^{17}\text{ cm}$ ($\delta t_{\rm eff} = 5.0\text{ s}$); and direct $\Delta t^{\rm ob.} = 10\text{ s}$ inside $R = 2\Gamma^2 c\delta t$ ($\delta t = 8.69\text{ s}$ with $z = 0.151$, or $\delta t = 10.0\text{ s}$).

### Converged GRB 221009A Results Across Timescales (Request 2)

| GRB 221009A Case | $R$ [cm] ($\delta t_{\rm eff}$) | Converged $Y_{\rm bol}$ | Peak Shift $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0}$ | $\Gamma_{\min}(Y \le 1)$ | $\Gamma_{\min}(Y \le 1, \text{pk} \le 1.5)$ | Exact $\gamma_{\rm rel}$ |
|---|---|---:|---:|---:|---:|---:|
| Lesage+23 BTI MVT ($\delta t = 0.1\text{ s}, \Gamma = 600$) | $2.16\times 10^{15}$ ($0.10\text{ s}$) | **$310$** | $2.11\times 10^8$ | $2181$ | **$3004$** | $\ge 2.60$ |
| Lesage+23 upper MVT ($\delta t = 1.0\text{ s}, \Gamma = 600$) | $2.16\times 10^{16}$ ($1.00\text{ s}$) | **$9.21$** | $4.86\times 10^3$ | $1107$ | **$1639$** | $\ge 1.55$ |
| Pe'er & Zhang Sec. 4.1 fit ($\Gamma = 620, \Delta t^{\rm ob.} = 3\text{ s}$) | $3.50\times 10^{16}$ ($1.52\text{ s}$) | **$4.80$** | $615$ | $977$ | **$1460$** | $\ge 1.39$ |
| Intermediate ($\delta t = 2.0\text{ s}, \Gamma = 600$) | $4.32\times 10^{16}$ ($2.00\text{ s}$) | **$3.94$** | $331$ | $899$ | **$1352$** | $\ge 1.35$ |
| Intermediate ($\delta t = 3.0\text{ s}, \Gamma = 600$) | $6.48\times 10^{16}$ ($3.00\text{ s}$) | **$2.52$** | $80.7$ | $795$ | **$1206$** | $\ge 1.25$ |
| Pe'er & Zhang Eq. (2) radius ($\Gamma = 600, \Delta t^{\rm ob.} = 10\text{ s}$) | $1.08\times 10^{17}$ ($5.00\text{ s}$) | **$1.49$** | $16.5$ | $680$ | **$1042$** | $\ge 1.16$ |
| $\Delta t^{\rm ob.}/(1+z) = 8.69\text{ s}$ in $R = 2\Gamma^2 c\delta t$ ($\Gamma = 600$) | $1.88\times 10^{17}$ ($8.69\text{ s}$) | **$0.875$** ($< 1$) | $4.16$ | $574$ | **$889$** | $\ge 1.08$ |
| Direct $\delta t = 10.0\text{ s}$ in $R = 2\Gamma^2 c\delta t$ ($\Gamma = 600$) | $2.16\times 10^{17}$ ($10.0\text{ s}$) | **$0.767$** ($< 1$) | $3.35$ | $550$ | **$853$** | $\ge 1.06$ |
| Konus-WIND peak ($3.4\times 10^{54}, 2.6\text{ MeV}$) @ P&Z Sec. 4.1 | $3.50\times 10^{16}$ ($1.52\text{ s}$) | **$3.74$** | $300$ | $923$ | **$1439$** | $\ge 1.38$ |
| Konus-WIND peak ($3.4\times 10^{54}, 2.6\text{ MeV}$) @ P&Z Eq. (2) | $1.08\times 10^{17}$ ($5.00\text{ s}$) | **$1.21$** | $9.95$ | $639$ | **$1011$** | $\ge 1.14$ |

- **Restated mechanism discrimination:** Explicitly stated that at $\Delta t^{\rm ob.} = 10\text{ s}$ ($R = 1.88\text{--}2.16\times 10^{17}\text{ cm}$), $Y_{\rm bol} < 1$ does **not** exclude $\Gamma = 600$ on SSC energetics alone, though peak shifting ($3.35\times\text{--}4.16\times$ for $p = 2.7$; $2.23\times\text{--}2.98\times$ with $Y_{\rm bol} = 1.34\text{--}3.53$ for $p = 3.0\text{--}3.5$) still pushes $\Gamma_{\min}$ to $853\text{--}889$ (only $\sim 1.4\text{--}1.5\times$ above $600$). Rather than an extreme exclusion of electron synchrotron at $r_{\rm dis}$, combining Pe'er & Zhang's large radius $r_{\rm dis} \gg r_{\rm ph}$ with moderate peak-shift tension at $r_{\rm dis}$ and Lesage et al.'s $0.1\text{ s}$ sub-pulse variability points toward localized magnetic-reconnection mini-jets ($\gamma_{\rm rel} \gtrsim 1.4\text{--}2.6$), while proton synchrotron remains excluded even at $\delta t = 10\text{ s}$ ($\eta_{\max}^{(p)} \le 6.5\times 10^{-5}$).

---

## Request 3: Enforce Peak-Energy Preservation Inside All Viability Windows and Update Mini-Jet Requirements

### Fixes Implemented
1. **Smooth sub-grid peak tracking:** Upgraded `solve_at_w_bc` from coarse grid `argmax` (which had $28\%$ bin steps on `n_e = 140`, causing discrete jumps near $\Gamma \approx 1190\text{--}1200$ on the canonical case) to exact 3-point log-quadratic parabolic vertex interpolation (`subgrid_peak`, identical to `eps_pk0`), plus cooling-break tracking (`measure_eb`).
2. **Consistent peak-preservation cut across all benchmarks:** Enforced $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$ (matching Theorem 1) inside **every** quoted viability window, while also reporting the sensitivity to $\le 2.0$ and $\le 1.2$, verifying $\varepsilon_b/\varepsilon_{b,0} \le 1.40$ at all lower edges, and checking that the stricter $Y_{\rm bol} \le 0.2$ edges already satisfy $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \in [1.17, 1.34] \le 1.5$.
3. **Exact mini-jet boost formula:** Updated derived mini-jet Lorentz factor requirements from the ultra-relativistic approximation $\Gamma_{\min}/(2\Gamma_{\rm bulk})$ to the exact on-axis boost inversion $\gamma_{\rm rel,\min} = \frac{1}{2}(\Lambda + \Lambda^{-1})$ ($\Lambda = \Gamma_{\min}/\Gamma_{\rm bulk}$).

### Before / After Viability Lower Edges & Mini-Jet Requirements (Request 3)

| Benchmark | Old $\Gamma_{\min}$ ($Y\le 1$ only) | Peak Shift at Old Edge | **New $\Gamma_{\min}$ ($Y\le 1, \text{pk}\le 1.5$)** | Sensitivity ($\text{pk}\le 2.0$ / $\le 1.2$) | Strict Edge ($Y\le 0.2, \text{pk}\le 1.5$) | Updated Mini-Jet $\gamma_{\rm rel}$ (vs. $\Gamma_{\rm bulk}$) |
|---|---:|---:|---:|---:|---:|---|
| Ravasio+19 canonical | $814.4$ | $4.06\times$ ($4.21\times$ coarse) | **$1129.3$** | $970.8$ / $1405.5$ | $1255.6$ ($\text{pk}=1.32$) | $\ge 2.01\text{--}2.21$ ($\Gamma_{\rm bulk}=300$) |
| Oganesyan+17 XRT+GBM | $1169.2$ | $1.88\times$ | **$1269.9$** | $1167.2$ / $1478.7$ | $1526.8$ ($\text{pk}=1.17$) | $\ge 2.23\text{--}2.64$ ($\Gamma_{\rm bulk}=300$) |
| GRB 160625B-like | $1171.3$ | $4.47\times$ | **$1675.1$** | $1429.2$ / $2105.1$ | $1846.4$ ($\text{pk}=1.34$) | $\ge 2.88\text{--}3.16$ ($\Gamma_{\rm bulk}=300$) |
| Fast-pulse ($\delta t = 10\text{ ms}$) | $1548.8$ | $3.07\times$ | **$1962.5$** | $1723.8$ / $2378.3$ | $2236.5$ ($\text{pk}=1.27$) | $\ge 3.35\text{--}3.79$ ($\Gamma_{\rm bulk}=300$) |
| GRB 221009A ($\delta t = 0.1\text{ s}$) | $2183.9$ | $3.96\times$ | **$3004.4$** | $2587.9$ / $3730.1$ | $3347.9$ ($\text{pk}=1.31$) | $\ge 2.60\text{--}2.88$ ($\Gamma_{\rm bulk}=600$; prev. $1.8\text{--}2.8$) |
| Poolakkil+21 Short GRB | $933.2$ | $6.50\times$ | **$1255.7$** | $1110.6$ / $1515.8$ | $1380.6$ ($\text{pk}=1.31$) | $\ge 2.21\text{--}2.41$ ($\Gamma_{\rm bulk}=300$) |

*(Note: on the canonical benchmark, the smooth sub-grid parabolic vertex gives $\Gamma_{\min} = 1129.3$ — converged to $0.005\%$ between `160x220` and `220x320` — whereas the previous coarse `n_e = 140` grid `argmax` stepped discontinuously from $1.57\times$ to $1.23\times$ near $\Gamma \approx 1190\text{--}1200$.)*

---

## Automatic arXiv Citation Check Fixes

All 26 arXiv identifiers in `## Sources` (plus 4 CrossRef DOIs) were queried and verified against `http://export.arxiv.org/api/query` and `https://api.crossref.org/works`:
1. **Fixed wrong arXiv ID for Beniamini & Piran (2013):** Replaced `arXiv:1301.4041` (which belongs to Waldmann et al., *"Blind extraction of an exoplanetary spectrum through Independent Component Analysis"*) with the verified record **`arXiv:1301.5575`** (*"Constraints on the Synchrotron Emission Mechanism in GRBs"*, *ApJ* 769, 69, DOI: `10.1088/0004-637X/769/1/69`).
2. **Aligned title for `arXiv:2303.16223` (Ravasio et al. 2024):** Updated title to match the exact arXiv record *"A bright megaelectronvolt emission line in $\gamma$-ray burst GRB 221009A"*.
3. **Added verified arXiv IDs & newly opened GRB 221009A sources:** Added `arXiv:1206.4054` for Barniol Duran, Bošnjak & Kumar (2012), plus newly opened GRB 221009A primary references Lesage et al. (2023, `arXiv:2303.14172`), Frederiks et al. (2023, `arXiv:2302.13383`), Burns et al. (2023, `arXiv:2302.14037`), and An et al. (2023, `arXiv:2303.01203`), and verified exact arXiv titles on every single entry.
