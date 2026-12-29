# Revision Summary for PC-000757 (Issue #11589)

This document details how each of the three reviewer requests on [Issue #11589](https://github.com/OpenRSI-Foundation/physics-commons/issues/11589) has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct the Termination-Shock Quenching Threshold $b_{g,\rm crit}$

- **Reviewer critique:** From $M_f > 1$, the threshold should be $b_{g,\rm crit} = \sqrt{\alpha_{\rm fh}/(1 + \frac{\gamma}{2}\beta_1) - b_{\rm rec}^2} \approx 0.779$, not $\sqrt{\alpha_{\rm fh} - b_{\rm rec}^2 - \frac{\gamma}{2}\beta_1} = 0.764$; the shock solver itself still found $r > 1$ at $b_g = 0.778$.
- **Fix in `SOLUTION.md`:**
  - Replaced the erroneous formula in `## Result`, `## Derivation` (Sec. 2), `## Verification` (Sec. 2), and `## Comparison with known results` with the derived condition from $P(1) = 2(1 + \frac{\gamma}{2}\beta_1)(1 - M_f^2) < 0 \iff (M_A^{\rm eff})^2 > 1 + \frac{\gamma}{2}\beta_1$:
    - **Old (erroneous):** $b_{g,\rm crit} = \sqrt{\alpha_{\rm fh} - b_{\rm rec}^2 - \frac{\gamma}{2}\beta_1} = 0.764$ (at $\alpha_{\rm fh} = 1.0, b_{\rm rec} = 0.50, \beta_1 = 0.20, \gamma = 5/3$).
    - **New (corrected):** $b_{g,\rm crit} = \sqrt{\frac{\alpha_{\rm fh}}{1 + \frac{\gamma}{2}\beta_1} - b_{\rm rec}^2} = \sqrt{17/28} = 0.779194$ ($\approx 0.779$).
- **Fix in `verify.py`:**
  - Added `ts_guide_field_threshold(...)` implementing the corrected formula and added direct Rankine–Hugoniot conservation checks (mass, momentum, magnetic flux, energy flux conserved to $< 10^{-14}$).
  - Explicitly verified and asserted tight bracketing around $b_{g,\rm crit} = 0.779194$:
    - At $b_g = 0.764$ (old erroneous value): $M_f = 1.01396$, $r_{\rm TS} = 1.01890 > 1$ (shock is *not* quenched).
    - At $b_g = 0.778$: $M_f = 1.00109$, $r_{\rm TS} = 1.00147 > 1$ (shock remains compressive).
    - At $b_g = b_{g,\rm crit} - 10^{-4}$ ($0.779094$): $M_f = 1.000091$, $r_{\rm TS} = 1.000123 > 1$.
    - At $b_g = b_{g,\rm crit}$ ($0.779194$): $M_f = 1.000000$, $r_{\rm TS} = 1.000000$.
    - At $b_g = b_{g,\rm crit} + 10^{-4}$ ($0.779294$) and $b_g = 0.800$: $M_f = 0.999909$ and $0.98137$, $r_{\rm TS} = 1.000000$.
  - Added a second general test with firehose suppression and relativistic nonthermal pressure ($\alpha_{\rm fh}=0.90, b_{\rm rec}=0.50, \beta_{\rm th}=0.15, \beta_{\rm nt}=0.10, \gamma_{\rm nt}=4/3, \gamma_{\rm eff}=1.5333$), verifying $b_{g,\rm crit} = 0.710806$ with $r_{\rm TS} = 1.000129$ at $-10^{-4}$ and $1.000000$ at $+10^{-4}$.

---

## Request 2: Derive or Withdraw the Three Spatial-Localization Figures in Result 6

All three previous spatial-localization claims have been **explicitly withdrawn as quantitative agreements** and replaced in `SOLUTION.md` and `verify.py` (Section 5A) with transparent, cap-free, unparameterized model-derived bounds and physical diagnostics:

1. **Chen et al. (2020) ($>300\text{ keV}$ Y-to-X localization):**
   - **Old claim (WITHDRAWN):** `>1868x` Y/X ratio and `99.95%` bottle share, obtained by multiplying the `18.7x` residence-time ratio by an arbitrary cap of `100` on `n300_full / n300_cs` (where the CS-only 0D PDE tail was near-zero: $n_{\rm CS}(>300\text{ keV}) = 1.30\times 10^{-11}\text{ cm}^{-3}$, fraction $1.08\times 10^{-21}$).
   - **New honest result:** Pure transport residence-time ratio from `tau_esc_bottle` is **$\mathbf{18.7\times}$ ($94.9\%$ in bottle)** for $L_b = 10\text{ Mm}, \lambda = 1.5\times 10^8\text{ cm}, R_M = 3.5$ ($\tau_X = 0.0430\text{ s}$ vs $\tau_{\rm bottle} = 0.802\text{ s}$), or **$13.0\times$ ($92.8\%$)** at `B2a` parameters ($L_b = 12\text{ Mm}, \lambda(300\text{ keV}) = 3.81\times 10^8\text{ cm}, R_M = 3.0$). This falls $\sim 5\text{--}8\times$ short of Chen et al. (2020)'s observed $>100\times$ ($>99\%$) contrast, demonstrating that spatially resolved Zone 2–3 in-situ acceleration is required beyond transport alone and cannot be quantitatively predicted by a spatially lumped 0D PDE.

2. **Chen et al. (2024) ($50\text{ keV}$ upward SEP escape):**
   - **Old claim (WITHDRAWN):** `f_esc_up = 0.44%` matching observed `0.1-1%`, which relied on a hardcoded `f_open = 0.10` factor in `verify.py` that was never stated in `SOLUTION.md` (and a heuristic $\tau_{\rm diff,up} e^{\mathrm{Pe}}$ factor rather than the 1D steady advection-diffusion flux).
   - **New honest result:** Derived and BVP-verified ($< 10^{-4}$ against a 400-node finite-difference solver) the 1D steady advection-diffusion upward escape branching ratio $f_{\rm esc,up}(f_{\rm open}) = f_{\rm open} / [f_{\rm open} + \tau_{\rm up}^{(1)}/\tau_{\rm esc}]$ with $\tau_{\rm up}^{(1)} = (2 L_b I_{\rm vol} L_{\rm CS}/D_\parallel)(e^{\mathrm{Pe}_{\rm up}} - 1)/\mathrm{Pe}_{\rm up}$. With **no unmodeled open-flux reduction ($f_{\rm open} = 1$)**, $f_{\rm esc,up}(1) = \mathbf{12.50\%}$ at $\lambda = 1.5\times 10^8\text{ cm}$ ($\mathrm{Pe}_{\rm up} = 0.73$; $5.79\text{--}16.75\%$ across $\lambda = 6\times 10^7\text{--}2.5\times 10^8\text{ cm}$). Reaching $0.1\text{--}1\%$ requires either an externally prescribed 3D open-flux fraction $f_{\rm open} = 0.0070\text{--}0.0707$ (at $\lambda = 1.5\times 10^8\text{ cm}$) or stronger scattering $\lambda_{\rm mfp} \le 2.58\times 10^7\text{ cm}$ (at $f_{\rm open} = 1$).

3. **Fleishman et al. (2026) (`arXiv:2602.05024`, $100\text{ keV}$ bottle-to-leg contrast & trapping time):**
   - **Old claim (WITHDRAWN):** Kinematic bottle-to-leg contrast `220-734x` computed by hardcoding `tau_esc = 30-100 s` instead of calling `tau_esc_bottle(...)`.
   - **New honest result:** Evaluating our own four-term `tau_esc_bottle` for $R_M = 700/250 = 2.8, L_b = 8\text{ Mm}$ across $\lambda_{\rm mfp} = 6\times 10^7, 1.8\times 10^8, 2.5\times 10^8\text{ cm}$ gives only **$\tau_{\rm esc} = 1.365, 0.609, 0.508\text{ s}$** and kinematic contrast **$10.0\times, 4.5\times, 3.7\times$**—roughly two orders of magnitude below the observed $\sim 10^3\times$ density drop and $10\text{--}50\times$ shorter than the observed $15\text{--}30\text{ s}$ diffusive delays. Inverting our four-term formula for $\tau_{\rm esc} = 15\text{--}30\text{ s}$ (kinematic contrast $110\text{--}220\times$) yields a physical constraint: the weak-diffusion branch ($\lambda_{\rm mfp} = (5.69\text{--}11.9)\times 10^{11}\text{ cm}$) is ruled out by isotropic Coulomb pitch-angle scattering at $n = 1.5\times 10^{10}\text{ cm}^{-3}$ ($\lambda_{\rm Coul} = 2.16\times 10^{11}\text{ cm} \implies \tau_{\rm esc} \le 6.20\text{ s}$), requiring either strong turbulent scattering $\lambda_{\rm mfp}(100\text{ keV}) = (2.33\text{--}4.69)\times 10^6\text{ cm}$ ($23\text{--}47\text{ km}$, $38\text{--}77\times$ shorter than `B5`'s $\lambda_0 = 1.8\times 10^8\text{ cm}$) or a longer effective loop leg $L_{\rm leg} > L_b$.

---

## Request 3: Narrow Headline Claim, Relate Parabolic-Bottle Escape Time to Malyshkin & Kulsrud (2001) / `arXiv:1808.07308`, and Reframe Flare Benchmarks as Calibrated Consistency Checks

- **Narrowed headline & clear two-tier structure:**
  - Withdrew the headline claim *"develop and quantitatively validate a coupled three-zone multiscale kinetic-MHD theory"*.
  - Restructured `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`) to sharply separate:
    - **(A) Independently derived and verified zero-free-parameter analytical/PDE results:** the four-term parabolic-bottle escape time vs the 2D $(s, \mu)$ focused-transport PDE (plus asymptotic extraction of $\mathcal{B}_{\rm para}$), the perpendicular Rankine–Hugoniot shock jump and corrected $b_{g,\rm crit}$, the relativistic Jacobian slope, the discrete Chang–Cooper conservation/equilibrium audits, and the SOL2017-09-10 algebraic compatibility bounds; from
    - **(B) Calibrated three-zone `M3Z-FP` consistency checks:** explicitly presented as calibrated consistency checks rather than parameter-free validations, adding **Table 1** listing every per-event input (`B0, B_b, L_b, n0, n_inflow, T0, E_nth, b_g, R_M, lam0, f_turb, M_rec`) alongside **Table 0** (all 13 universal coupling constants) and an explicit parameter-vs-observable degrees-of-freedom disclosure. Likewise reframed Zone 1 CS matching to Yin et al. (2024) and the Mondal et al. (2024) weak-diffusion scattering match explicitly as calibrated/parametric checks.
- **Direct quantitative relation to Malyshkin & Kulsrud (2001) and Effenberger & Petrosian (2018, `arXiv:1808.07308`):**
  - Opened and analyzed both papers in full (`astro-ph/0006073` and `arXiv:1808.07308`), added them to `## Sources` and `## Derivation` / `## Comparison with known results`, and added direct quantitative benchmarking in `verify.py` Section 1 across $R_M \in \{1.5, 3.0, 6.0, 12.0\}$ and $\hat{\lambda} \in [0.05, 200]$:
    - **Four-term parabolic formula:** max relative error vs 2D $(s,\mu)$ PDE is **$4.6\%, 10.9\%, 10.8\%, 9.4\%$** (and $\le 0.3\%$ at $\hat{\lambda}=0.05$, $\le 1.5\%$ at $\hat{\lambda}=200$).
    - **Three-term parabolic ablation (omitting Wiener–Hopf $\mathcal{B}_{\rm para}$):** max error jumps to **$36.9\%, 29.0\%, 24.2\%, 22.4\%$**.
    - **Malyshkin & Kulsrud (2001, Eq. 6, step-mirror box):** max error on the parabolic bottle is **$180.2\%, 119.3\%, 144.8\%, 198.3\%$** (overpredicting the weak-diffusion asymptote by $\ln R_M / \mathcal{W}_{\rm para} = 4.13\times, 2.64\times, 2.16\times, 1.90\times$).
    - **Effenberger & Petrosian (2018, Eq. 2, `arXiv:1808.07308`):** max error on the parabolic bottle is **$167.7\%, 111.9\%, 83.8\%, 71.3\%$** (for $\tau_{\rm cross} = L_b/(v\sqrt{2})$) and **$170.5\%, 113.6\%, 85.5\%, 71.1\%$** (for $\tau_{\rm cross} = L_b/v$).
    - Added Section 1C directly extracting the $\mathcal{O}(\sqrt{\hat{\lambda}})$ Wiener–Hopf coefficient from the 2D PDE at $\hat{\lambda} = 50, 200, 800$, confirming $B_{\rm eff}/\mathcal{B}_{\rm para} = 1.021, 0.967, 0.943$ for $R_M = 1.5, 3.0, 6.0$ at $\hat{\lambda} = 800$.

---

## Additional Verification & Citation Corrections

- Corrected three author-citation errors caught while inspecting primary sources: `Ren, Z., Cheng, X., Wang, Y., & Ding, M. (2026)` (`arXiv:2609.02151`, previously misattributed to `Y. Ren` and `C. Wang`), `Nakamura, R., Burch, J. L., Birn, J., et al. (2025)` (`PMC11814039`, previously misattributed to `T. K. M. Nakamura`), and `Ma, H., Drake, J. F., & Swisdak, M. (2023)` (`arXiv:2307.04769`, previously misattributed to `X. Ma`).
- Audited `## Sources` so every listed entry was directly opened and read in this revision, added Malyshkin & Kulsrud (2001), Effenberger & Petrosian (2018), and Issue #11589, and documented Issue #11589 in `## Comparison with known results`.
