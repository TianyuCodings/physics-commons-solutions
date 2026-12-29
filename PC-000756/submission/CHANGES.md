# Revision Summary for PC-000756 (Issue #11588)

This revision directly addresses both reviewer requests on Physics Commons issue `#11588`. Every newly added numerical check is implemented and asserted in `verify.py` (single-core runtime `6.70 s` under `python3 -W error`, deterministic, exit code `0`).

---

## Verbatim Reviewer Requests (Issue #11588)

> 1. Please withdraw or substantially narrow the claims that the observed shallow magnetic spectrum is not due to residual waves and that the theoretical dichotomy is resolved: with your own noise model and fitting pipeline at SNR 50, using the linear KAW magnetic-to-density ratio from your dispersion relation in place of the cascade closures gives a slope of about -3.8 (against the observed -3.78) and a Fig. 4(c) ratio of about 1.9 at f/f_de = 4 (observed about 2.25, within the one-sigma range of 1.8 to 3.0 that your script quotes), so these two comparisons cannot tell the two explanations apart, and linear damping alone does not exclude nonlinearly driven fluctuations.
> 2. Please present the finite-k_perp rho_e susceptibilities and the slope predictions as conditional on the assumed velocity-space closures, unless you can validate one (for example with nonlinear kinetic simulations): the SNR 50 fit uses only k_perp rho_e from about 0.63 to 2, outside the k_perp rho_e >> 1 entropy-cascade regime, where the closures differ by up to a factor of about 2 and give slopes from -3.6 to -4.0, so the description of this as a zero-free-parameter explanation that closes the gap is not supported.

---

## Point-by-Point Response and Changes Made

### Addressing Reviewer Request 1: Withdrawal of Dichotomy-Resolution & Wave-Exclusion Claims, Verification of SNR = 50 Degeneracy, and Quantitative Degeneracy-Breaking Diagnostics

1. **Withdrawn and narrowed claims (across `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`):**
   - **Withdrawn:** All claims that the theoretical dichotomy of PC-000756 is resolved, that the observed shallow PSP magnetic spectrum is "NOT residual undamped waves," or that our linear damping audit rules out residual/driven electromagnetic fluctuations near $\rho_e$.
   - **Narrowed:** Section 2 of `SOLUTION.md` and Point 1 of `## Result` now frame the linear gyrokinetic / Vlasov–Maxwell dispersion audit strictly as a **free linear mode** damping result (showing that *freely propagating, unforced* linear KAW, cold-electron iKAW, whistler, and Bernstein wave packets cannot survive weakly damped across $k_\perp\rho_e \gtrsim 1$ at PSP parameters).
   - **Explicit nonlinear-driving caveat added (Derivation §2.5 & Result Point 1):** We explicitly state that strong linear Landau damping alone does **not** exclude **nonlinearly driven electromagnetic fluctuations**—such as nonlinearly forced damped KAW-like fluctuations or intermittent electron-scale current sheets / reconnection layers fed by the sub-ion cascade (citing Camporeale & Burgess 2011, `arXiv:1101.6032`; TenBarge & Howes 2013, `arXiv:1304.2958`; Grošelj et al. 2018, 2019, `arXiv:1710.03581`, `arXiv:1806.05741`; Arrò et al. 2022, `arXiv:2112.12753`).

2. **Direct numerical verification of the reviewer's SNR = 50 degeneracy test (`verify.py` Sections [4], [5B], [5C], [6]; `SOLUTION.md` Result Point 2 & Derivation §4.1):**
   Plugging the linear gyrokinetic KAW magnetic-to-density ratio $R_{B/n}^{\mathrm{lin}}(k_\perp\rho_e)$ from our own dispersion solver directly into the identical Mondal et al. (`arXiv:2509.17061`) noise model and fitting pipeline confirms the reviewer's test quantitatively:

   | Observable / Model | Previous Submission | Revised Submission (`verify.py`) | Mondal et al. (`arXiv:2509.17061`) |
   | :--- | :--- | :--- | :--- |
   | Linear GK KAW $\alpha_{2,B}$ ($\mathrm{SNR}_B = 50, \beta_e = 0.40$) | *Not tested* | **`-3.81`** (2c $\theta=90^\circ$: `-3.90`; $k_\perp\rho_e \in [0.63, 1.97]$) | `-3.78 ± 0.04` |
   | Linear GK KAW $\alpha_{2,B}$ ($\mathrm{SNR}_B = 50, \beta_e = 0.33$) | *Not tested* | **`-3.79`** (2c $\theta=90^\circ$: `-3.86`; $k_\perp\rho_e \in [0.57, 1.81]$) | `-3.78 ± 0.04` |
   | Core+Halo 95/5 linear KAW $\alpha_{2,B}$ ($\mathrm{SNR}_B = 50, \beta_e = 0.40$) | *Not tested* | **`-3.78`** ($k_\perp\rho_e \in [0.63, 2.00]$) | `-3.78 ± 0.04` |
   | Linear GK KAW Fig. 4(c) ratio at $f/f_{d_e} = 4$ ($\beta_e = 0.33, \mathrm{SNR}_B = 50$) | *Not tested* | **`1.91`** (2c $\theta=90^\circ$: `2.04`) | `~2.25` ($\pm 1\sigma$: `[1.8, 3.0]`) |
   | Linear GK KAW chord $\Delta\alpha$ ($k_\perp d_e \in [1, 4]$) | *Not reported* | **`-0.856`** (inside EEC closure span `[-1.210, -0.807]`) | — |
   | Fluid cold-electron iKAW (`-11/3`) $\alpha_{2,B}$ / Fig. 4(c) ($f/f_{d_e}=4$) | *Not tested* | **`-3.38`** / **`1.24`** (too shallow; excluded both observationally & by AM–GM bound) | `-3.78 ± 0.04` / `[1.8, 3.0]` |

   We now explicitly conclude that at $\mathrm{SNR}_B = 50$ over $k_\perp\rho_e \lesssim 2\text{--}3$, magnetic spectral slopes and Fig. 4(c) $|\delta\hat{n}^2/\delta\hat{b}^2|$ ratios **cannot discriminate** between a finite-$k_\perp\rho_e$ electron entropy cascade and nonlinearly driven fluctuations obeying linear-KAW-like polarization.

3. **Added quantitative degeneracy-breaking predictions (`verify.py` Sections [4], [5D], [5E]; `SOLUTION.md` Result Point 4 & Derivation §4.2):**
   - **3-axis noisy $C_\parallel = |\delta B_\parallel|^2/|\delta B_\perp|^2$:** Explicitly incorporates isotropic 3-axis magnetometer noise ($N_\parallel = N_B/3, N_\perp = 2N_B/3$, pure-noise limit $0.500$), showing clean separation onto opposite sides of $0.500$ by **$\mathrm{SNR}_B(f_{d_e}) \ge 200$** at $k_\perp\rho_e = 2$ (`0.083` linear KAW vs. `1.104`–`2.673` conditional EEC closures) and **$\mathrm{SNR}_B(f_{d_e}) \ge 500\text{--}1000$** at $k_\perp\rho_e = 3$ (`0.075`/`0.047` vs. `0.884`–`1.710` / `0.963`–`1.973`), while explicitly noting how to distinguish $J_\parallel$ current sheets (low $C_\parallel$, high intermittency/kurtosis) and fluid iKAWs (no $B/n$ steepening).
   - **High-SNR asymptotic slopes over $k_\perp\rho_e \ge 3$:** Added the linear GK KAW polarization curve to the high-SNR comparison (`verify.py` Section [5D]): because $R_{B/n}^{\mathrm{lin}} \propto \ln(k_\perp\rho_e)/(k_\perp\rho_e)^2$ retains a logarithmic slope correction ($\Delta\alpha_{\mathrm{lin}} \approx -2 + 1/\ln k$), it reaches only **$-4.83$** at $\mathrm{SNR}_B = 3\times 10^5$ (**$-4.88$** at $10^6$), whereas all three conditional EEC closures converge tightly together (spread shrinking from `0.40` to `0.04`) to **$-5.09$ to $-5.13$** (within $5\%$ of $-16/3$).
   - **Density–compressive-magnetic cross-coherence $\gamma^2(\delta n_e, \delta B_\parallel)$:** Derived and verified to machine precision (`3.33e-16`), showing $\gamma^2$ collapses as $(k_\perp\rho_e)^{-2}$ (`0.169`–`0.232` at $k_\perp\rho_e = 2$, `0.065`–`0.085` at $k_\perp\rho_e = 3$, `0.022`–`0.036` at $k_\perp\rho_e = 5$) across all three incoherent entropy-cascade closures, versus unity for a single coherent linear eigenmode (with explicit caveat regarding nonlinear broadening).

---

### Addressing Reviewer Request 2: Conditional Framing of Finite-$k_\perp\rho_e$ Susceptibilities and Explicit Closure-Spread Quantification

1. **Dropped unsupported "zero-free-parameter explanation that closes the gap" framing:**
   - Every occurrence of `"zero-free-parameter"` and `"closes the ≈0.94 gap"` has been removed from `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Comparison with known results`).
   - All finite-$k_\perp\rho_e$ magnetic susceptibility formulas (Gibbs $W_{\mathrm{eff}}^{-1}$, canonical-$g_e$ white-noise, canonical-$g_e$ phase-mixed, and multi-component core–halo generalizations), Fig. 4(c) curves, and slope predictions are now presented strictly as **conditional on the assumed velocity-space closure** (clearly distinguishing the kinematic field-inversion equation Eq. (18) from the assumed two-point velocity-space covariance ansatz).

2. **Explicitly documented non-asymptotic fit window and closure-to-closure sensitivity (`verify.py` Section [4], [5B]; `SOLUTION.md` Result Point 3 & Derivation §3.4):**

   | Metric | Previous Framing | Revised Framing & Quantified Value (`verify.py`) |
   | :--- | :--- | :--- |
   | $\mathrm{SNR}_B = 50$ fit range in $k_\perp\rho_e$ | Only upper bound printed (`k_re < 1.83..2.07`) | Explicitly highlighted as non-asymptotic window **$k_\perp\rho_e \in [0.63, 1.83\text{--}2.07]$** ($\beta_e = 0.40$) and **$[0.57, 1.69\text{--}1.94]$** ($\beta_e = 0.33$), outside $k_\perp\rho_e \gg 1$ |
   | Closure spread in $R_{B/n}(k)$ over $k_\perp\rho_e \in [0.63, 2.00]$ | *Not reported* | Explicitly quantified & asserted: **$1.994\times$** max/min across 3 benchmark closures (peak at $k_\perp\rho_e = 1.50$), **$2.277\times$** across 7 kernel/width variants; **$1.661\times$** in normalized $R(k)/R(k_{d_e})$ |
   | Local slope artifact at $k_\perp d_e = 1$ ($k_\perp\rho_e = 0.63$) | Printed without caveat | Explicitly noted that `g_e`-wn (`+0.134`) and `g_e`-pm (`+0.033`) have slightly positive local slopes at $k_\perp\rho_e = 0.63$, showing extrapolation outside $k_\perp\rho_e \gg 1$ |
   | $\mathrm{SNR}_B = 50$ slope spread across closures | Presented as "tightly bracketing `-3.78`" | Presented as **closure-conditional span `-3.59` to `-4.01`** (`-3.70` to `-4.01` single-Maxwellian $\beta_e = 0.40$; `-3.61` to `-3.96` $\beta_e = 0.33$; `-3.59` to `-3.95` with $5\text{--}10\%$ halo) |
   | Non-Maxwellian $v_\parallel$ moment sensitivity ($r_\parallel \in [0.25, 1.0]$) | Fixed $r_\parallel = 0.5$ | Explicitly tested: $C_\parallel(k_\perp\rho_e = 3)$ varies from `2.180` ($r_\parallel=0.25$) to `1.090` ($0.50$) to `0.545` ($1.00$), remaining $O(1)$ vs. `0.0155` for linear KAW |
   | Validation requirement | Noted only in `Which open part` | Explicitly stated in `Result`, `Which open part`, `Derivation`, and `Comparison`: validating which velocity-space closure (if any) holds at $k_\perp\rho_e \sim 1$ requires nonlinear 3D kinetic simulations or direct velocity-space measurements |

---

### Additional Audit & Cleanup
- Verified all 17 references in `## Sources` directly against downloaded arXiv source files and abstracts (`/workspace/work/PC-000756/literature.md`), removed an unused citation (`arXiv:2604.18472`) that was not referenced in the body, added opened kinetic-turbulence simulation references (`arXiv:1101.6032`, `arXiv:1710.03581`, `arXiv:1806.05741`, `arXiv:2112.12753`) supporting the nonlinear-driving caveat, and ensured all titles, arXiv identifiers, and DOIs match opened records.
- Audited `SOLUTION.md`, `CHANGES.md`, and `verify.py` to remove unproved claims and avoid overclaiming adjectives.
