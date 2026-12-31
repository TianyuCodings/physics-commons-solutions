# Revision Log for PC-001758 (Issue #12734, Revision 1)

This document details every change made in response to the three numbered reviewer requests on issue `#12734`, together with additional consistency fixes found during our audit.

---

## Reviewer Request 1: Refill-Time Comparison (Part 4B)

**Reviewer request:**
> Please correct the refill-time comparison: Idema and Campanell's accepted manuscript states that their estimate for the Fig. 3 case is in the tens-of-μs range with argon, so the 6.6–7.3 μs values should not be presented as their estimate and the claim of periods 6–9 times longer should be removed (if you keep your own evaluation of their verbal recipe, label it as yours and note that it differs from the value they quote).

**How addressed:**
- Verified the verbatim statement in Idema & Campanell's accepted manuscript (`LLNL-JRNL-2017586`, OSTI `3389385`, Sec. III.A.2, p. 5): *"For parameters considered in the example of Fig. 3, the estimate is in the tens-of-$\mu$s range with argon ions."*
- Removed all claims that our integrated refill periods ($42.42\text{--}60.07\,\mu\text{s}$ for $\Gamma_{\rm emit}' \in [4.8, 50]$, rising to $71.91\,\mu\text{s}$ at $\Gamma_{\rm emit}' = 100$) are "$6\text{--}9\times$ longer" than Idema & Campanell's estimate across `## Result`, `## Derivation` (Part 4B), `## Verification`, `## Comparison with known results`, and `verify.py`.
- Stopped presenting `6.6–7.3 μs` as Idema & Campanell's estimate. Explicitly stated that our integrated periods are consistent with the "tens-of-$\mu$s range with argon ions" quoted in their accepted manuscript, while resolving the full $\Gamma_{\rm emit}'$-dependence (including critical slowing down near breakdown and the non-monotonic minimum near $\Gamma_{\rm emit}' \approx 8\text{--}10$).
- Retained our direct evaluation of the constant-endpoint ratio $T_{\rm const,ours} = \tau_0(u_{\rm crit}-1)/[K(1 - e^{-(u_{\rm crit}-1)/H})] = 6.63\text{--}12.72\,\mu\text{s}$ over $\Gamma_{\rm emit}' \in [4.8, 100]$ solely as a parenthetical reference in Part 4B and `verify.py` (labeled `own_const_ratio`), explicitly identified as **our own evaluation** of their verbal constant-endpoint ratio and explicitly noted to differ from the "tens-of-$\mu$s" range they quote.
- **Additional number fix in Part 4B prose:** Corrected the stale $\tau_0 = 8.98\,\mu\text{s}$ typo in the previous `SOLUTION.md` (line 181) to the exact value $\tau_0 = R_{\rm cat}/v_{{\rm th},i} = 5.7025\,\mu\text{s}$ ($v_{{\rm th},i} = 175.36\text{ m/s}$ for Ar$^+$ at $T_i = 0.08\text{ eV}$) that `verify.py` actually used.

| Quantity | Old (`previous/SOLUTION.md`) | New (Revision 1) |
| :--- | :--- | :--- |
| Attributed Idema & Campanell Fig. 3 refill estimate | `6.6–7.3 μs` ("$6\text{--}9\times$ longer") | `"in the tens-of-μs range with argon ions"` (accepted manuscript Sec. III.A.2); "$6\text{--}9\times$ longer" claim **removed** |
| Constant-endpoint verbal ratio (`6.63–12.72 μs` over $\Gamma_{\rm emit}' \in [4.8, 100]$) | Presented as Idema & Campanell's rough estimate | Explicitly labeled as **our own evaluation** (`own_const_ratio`) and noted to differ from their quoted tens-of-$\mu$s range |
| Thermal transit timescale $\tau_0$ in Part 4B prose | `8.98 μs` (typo; contradicted `verify.py`) | `5.7025 μs` (exact; matches `verify.py`) |

---

## Reviewer Request 2: Non-Flat TIP Current Increases (Part 4A)

**Reviewer request:**
> Please redo or withdraw the non-flat TIP current increases (Part 4A): the root of Eq. (4.3) you use is not zero at u = 1, where the TIP has zero width (χ is about 0.16 at Θ_T = 0.4 and 0.77 at Θ_T = 1), and no continuous solution starting from χ = 0 exists for u > 1, so the reported enhancements include a potential jump that is neither stated nor modelled.

**How addressed:**
- Reproduced the exact failure of Eq. (4.3), $G(\chi) \equiv e^{\chi/\Theta_T} e^\chi \operatorname{erfc}(\sqrt{\chi}) = u^d$: because $H'(\chi) \to -\infty$ as $\chi \to 0^+$, $G(\chi) = 1 - \frac{2}{\sqrt{\pi}}\sqrt{\chi} + O(\chi)$ drops below $1$ to a minimum $G(\chi_{\min}) < 1$ ($0.89410$ at $\Theta_T=0.4$, $0.78612$ at $\Theta_T=1.0$) before returning to $1$ at $\chi_1 = 0.15950$ ($\Theta_T=0.4$) and $0.76820$ ($\Theta_T=1.0$), confirming that no continuous solution starting from $\chi(1) = 0$ exists for $u > 1$.
- Investigated a full matched-asymptotic 3-layer repair (inner 1D Sagdeev–Poisson electron-Bohm layer $\chi: 0 \to \chi_s$ with $n_i(0)/n_e(0) = \alpha < 1$, quasineutral TIP, and 4-species outer MSCL double layer including the penetrating trapped-ion tail) and found that (i) the inner-layer ion deficit $\alpha < 1$ reduces $P_{\rm loss}$ and shrinks $u_{\max}$, nearly canceling $F_{\rm MSCL}$ ($+0.9\%$ to $+4.8\%$ without passing ions); (ii) including passing-ion space charge reverses the sign of the net shift ($-5.5\%$ to $-7.6\%$ spherical, $-1.2\%$ to $-2.3\%$ cylindrical); and (iii) at breakdown ($\Phi_{\rm bar} = 0$), any rising TIP potential exceeds $\phi_{\rm cat} = -V_b$, where Boltzmann trapped-ion confinement fails for $\lambda_{\rm CX} > r_{\rm MSCL} - R_{\rm cat}$.
- **Cleanly withdrew** all Part 4A non-flat TIP current-increase claims (`F_MSCL = 1.0588–1.1600`, `$+12.60\%$ to $+44.55\%$ (spherical)`, `$+6.15\%$ to $+20.41\%$ (cylindrical)`, and `$+1.74\%$ to $+44.55\%$`) from `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py`.
- Retained in Part 4A only: (i) the flat-TIP ($\chi_0 = 0$) Takamura–Sagdeev MSCL double-layer verification reproducing $\Gamma_{\rm ep}' = 0.6103$ ($C_{te} = 3.1731$, $M = 1.1121$), and (ii) a concise diagnostic note documenting the $H'(0^+) = -\infty$ kinetic obstruction (verified numerically in `verify.py` Part 4A). Listed quantitative non-flat TIP shifts as an open kinetic problem in `## Claim`.

| Claim | Old (`previous/SOLUTION.md`) | New (Revision 1) |
| :--- | :--- | :--- |
| Non-flat TIP $\Gamma_{e,\max}'$ shift ($H=5, \Theta_T \in [0.4, 1.0]$) | $+12.60\%$ to $+44.55\%$ ($d=2$); $+6.15\%$ to $+20.41\%$ ($d=1$); $F_{\rm MSCL} = 1.0588\text{--}1.1600$ | **Withdrawn** (replaced by flat-TIP $\Gamma_{\rm ep}' = 0.6103$ benchmark + kinetic obstruction note verifying $\chi_1 = 0.15950$ at $\Theta_T=0.4$, $0.76820$ at $\Theta_T=1.0$) |

---

## Reviewer Request 3: Two Validation Statements (Part 2D & Part 5)

**Reviewer request:**
> Please correct two validation statements: although H = 4 exceeds your H_crit for Johnson and Campanell's Sec. 3.3 run, your predicted steady emission range 1.491–1.632 contains neither of its trapped-ion space-charge-limited states (at 5/3 and 2.5 times the marginal emission), so the run does not confirm the prediction; and the Part 5 runs do not test every prediction of Parts 1–4 (for example the H_crit boundary, the saddle and Hopf results, the non-flat shift and the refill periods), so please say which predictions they actually test.

**How addressed (Part 3a — Johnson & Campanell 2021 Sec. 3.3):**
- Replaced all statements claiming that Johnson & Campanell's Sec. 3.3 run confirms or matches the 1D steady emission window (`SOLUTION.md` Part 2 Case C, `Verification`, `Comparison with known results`, and `verify.py` Part 2D).
- Explicitly reported both simulated trapped-ion SCL states ($\Gamma/\Gamma_{\rm MSCL} = 5/3 \approx 1.667$ and $7.5/3 = 2.5$) and global inverse-mode collapse ($\Gamma/\Gamma_{\rm MSCL} = 10/3 \approx 3.333$ and $5.0$), and explicitly stated (and asserted in `verify.py`) that **neither** the $\Gamma_{\rm ep}' = 0.610$ 1D window ($[1.491, 1.632]$, $H_{\rm crit} = 1.432$) **nor** the Takamura planar $\Gamma_{\rm ep}' = 0.806$ window ($[1.410, 1.469]$, $H_{\rm crit} = 1.982$) contains $5/3$ or $2.5$, so the run does **not** confirm the quantitative 1D passive-escape prediction.
- Documented the specific physical and numerical reasons for the discrepancy directly from Johnson & Campanell (2021): constrained global mean plasma density, strong electron thermalizing collisions inside the TIP ($e_{\rm mfp} = L_{\rm emit} = 10\text{ mm}$), thick sheaths ($\lambda_D \approx 6\text{ mm} \sim L_{\rm emit}$), 2D square cathode geometry, self-spike ion ejection observed at $\Gamma = 5$, and continuum numerical velocity-space diffusion across the thin barrier.

**How addressed (Part 3b — Part 5 kinetic PDE test scope):**
- Removed the overclaiming statement `"Across seven paired runs (five regimes plus two collisionless controls), the PDE results verify every qualitative and quantitative prediction of Parts 1–4"` from `SOLUTION.md`.
- Added an explicit **Verification Scope Table** in Part 5 specifying exactly which predictions of Parts 1–4 are tested by the Part 5 kinetic runs (and at what level: direct vs. qualitative/order-of-magnitude) and explicitly listing every analytical prediction **not** tested by Part 5: thin-sheath $H_{\rm crit}$ & forbidden-$\Theta_T$ window (Part 1), cylindrical end-pumping/dielectric/well-ionization/recombination thresholds (Part 2), self-sustained Sengupta & Campanell saddle and $p<1$ Hopf dynamics (Part 3), and thin-sheath Ar$^+$ refill period & $\Gamma_{\rm emit}'\to\infty$ asymptotic limits (Part 4B).
- Added one paired kinetic run (**Run 5.6**: spherical $d=2, R_{\rm cat}=8, \lambda_{\rm CX}=2, H=0.25$) alongside Run 5.5 ($H=1.0$) directly demonstrating that lowering $H$ at fixed spherical geometry and $\Theta_T = 0.4$ destabilizes the steady spherical TIP (`0.0%` ptp) into a stationary periodic limit cycle (`10.3%` ptp, $T_{\rm osc} = 196.0\,\omega_{pe}^{-1}$ across 3 late-time peaks, retaining $\langle\Phi_{\rm bar}\rangle_t = 0.228\,T_e/e$), while clearly noting that this is a finite-$\lambda_D$ qualitative destabilization check rather than a quantitative test of the thin-sheath $H_{\rm crit}$ formula.

---

## Additional Audit Fixes
- **Part 2 Channel 1 formula typo:** Replaced `$\Gamma_{\rm ep}$` (bulk plasma electron flux) with the correct upstream Bohm ion flux `$\Gamma_i = N_{\rm up}\sqrt{T_e/m_i} = \Gamma_{\rm ep}\sqrt{2\pi m_e/m_i}$` in $P_{\rm CX}$.
- **Part 1 uniqueness proof for $h_{\max}$:** Strengthened the proof of uniqueness of $x_*$ on $(0,1)$ using $h'''(x) = -(3-2x)/(1-x)^2 < 0$ everywhere on $(0,1)$.
- **Part 2C Kraus & Raitses (2018) framing:** Explicitly noted that Kraus & Raitses measured a floating filament, whereas our $X_{\rm unb}$ evaluation applies our strongly biased cathode threshold across their Xe pressure range.
- **Part 3 rigorous Hopf subcriticality proof:** Added direct computation of the Kuznetsov first Lyapunov coefficient at $(\Delta_{{\rm iz},H}, x^*, r_v^*)$ ($\ell_1 = +6.976\times 10^{-2} > 0$) and explicit basin-of-attraction checks on the linearly stable side $\Delta_{\rm iz} = 1.005\,\Delta_{{\rm iz},H}$ ($\Delta x_0 = 0.15$ converges, $\Delta x_0 = 0.20$ escapes to $R_{\rm ct}$ at $79.4\,\mu\text{s}$), replacing the earlier inference from the $-2\%$ unstable-side run alone.
- **Part 5 ion thermal-grid resolution & grid-refinement transparency:** Increased `Nv_i` from `81` to `121` in cylindrical Runs 5.7–5.8 and added `assert abs(v_th_i_grid - vthi) < 1e-12` across all 8 kinetic runs so the stated $T_i = 0.02$ is strictly resolved without grid flooring (updating Run 5.7 `<Je>` from `1.8900 -> 1.8709`, Run 5.8 `<Je>` from `4.2939 -> 4.3001`, `ptp` from `57.0% -> 56.6%`, `phi_mid_ptp` from `2.627 -> 2.592`, preserving `<Phi_bar> = 0.478`). Added an explicit grid-refinement sensitivity note (`Nr=240, dt=0.05` on Runs 5.5–5.6 and `Nr=200, dt=0.05` on Run 5.8).
- **Wording & metadata cleanup:** Removed `"from first principles"` / `"first-principles"` phrasing in favor of direct specification of the 1D planar Sagdeev–Poisson integral; updated `## Sources` to reflect exact files opened in full vs. metadata/abstracts verified, and updated the GitHub `[PC-1758]` search note to reflect issue `#12734` as the prior version of this submission (no other independent submissions).
