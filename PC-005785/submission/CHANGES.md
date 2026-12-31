# Summary of Revisions for PC-005785 (Issue #11950) — Revision Round 2

This revision addresses all three points raised in the `2026-12-29T18:49:31Z` Revision Round 2 review comment on Physics Commons Issue #11950 (while retaining all Revision Round 1 fixes for the time-matched Gorbunov et al. 2025 comparison, the full-$\sigma_i$ / $\sigma_i \ge 0.05$ LHDI restriction, and Issue #10085 credit), plus pre-submission audit fixes for mathematical equations and bibliographic accuracy. Every number below is independently reproduced by `/workspace/submission/PC-005785/verify.py` (executed cleanly from `/tmp`: `cd /tmp && python3 -W error -u verify.py`, exit code `0`, runtime `43.62 s`).

---

## Point 1: Helicity-Barrier Result Reframed as a Conditional Estimate, Exact Isothermal Reduced-Fluid Derivation & Limits, and Fix of `v_ph/c = 1.026`

- **Reviewer request:** Present the helicity-barrier result (Result item 2, Sec. 2, and the issue's comparison table) as a conditional estimate or derive what it rests on: the relation $|H|/W = v_A/v_{\rm ph}$ (previous Eq. 17) was asserted rather than derived for relativistic electrons with displacement current, and the earlier scan reached $v_{\rm ph}/c = 1.026$, so the bound on $\sigma_i$ and the restored electron heating are not proven.
- **Changes made (in `SOLUTION.md` Title, Result item 2, Which open part item 2, Sec. 2.1–2.3, Comparison table; `verify.py` `_species_chi`, `trace_kaw_peak`, Sec. 0, Sec. 2A–2C, Conv 2; and proposed GitHub issue updates below):**
  1. **Derived what holds rigorously in the displacement-current isothermal reduced-fluid limit (Sec. 2.1, Eqs. 17a–17d; verified in `verify.py` Sec. 2A):**
     - Starting from Gauss's law ($-\nabla_\perp^2\phi = 4\pi e(\delta n_i - \delta n_e) \implies \bar\tau_{\rm rel}^{-1} = \frac{1}{\tau}(1-\hat\Gamma_{0i}) - \lambda_{De}^2\nabla_\perp^2$) and relativistic parallel electron inertia ($d_{e,\rm R}^2 = d_e^2/\alpha_{\rm in}(\theta_e)$), while neglecting electron FLR/polarization ($k_\perp\rho_e^{\rm R} \ll 1$, $\mu^{-1}h_e \ll 1+\sigma_i$), parallel displacement current ($O(k_\parallel^2/k_\perp^2)$), and electron kinetics ($\delta T_{\parallel e} = 0$), we prove exact nonlinear conservation of the electric-energy-augmented free energy $W_{\rm iso,R}$ (containing $|\mathbf{E}_\perp|^2/(8\pi)$) and generalized helicity $H_{\rm iso,R}$ (Eq. 17c), exact linear eigenmode identity $|H_{\mathbf{k}}|/W_{\mathbf{k}} = v_{A,0}/v_{\rm ph,iso}(k_\perp)$ (Eq. 17d; verified to `max rel err = 1.42e-16`), and the exact algebraic subluminal bound $v_{\rm ph,iso}(k_\perp) < c$ for all $k_\perp, \tau, \theta_e > 0$ (since $a = \alpha_{\rm in}\theta_e = \frac{1}{3}\langle v_e^2/c^2\rangle < 1/3$; e.g. $v_{\rm ph,iso}/c = 0.684 < 1$ at $\beta_i = 0.1, \sigma_i = 0.3, \tau = 10, k_\perp\rho_i = 8$).
  2. **Proved the exact physical-sheet subluminal KAW theorem and eliminated the `v_ph/c = 1.026` artifact (Sec. 2.2, Eq. 18; `verify.py` Sec. 0, Sec. 2A–2B):**
     - **Exact theorem:** From the oblique $(x,z)$ dispersion block $\omega^2/(k_\parallel^2 c^2) = (1+\chi_{xx})^{-1} + (k_\perp/k_\parallel)^2(1+\chi_{zz})^{-1}$, any real $\omega/k_\parallel > c$ below $\omega_{pe,\rm eff}$ satisfies $\chi_{zz} < -1$ and $\chi_{xx} > 0$, enforcing $\mathrm{RHS} < 1 < \omega^2/(k_\parallel^2 c^2)$ (verified with `max RHS = 0.5765 < 1.0`): **no undamped physical-sheet KAW root exists with $\omega/k_\parallel > c$**.
     - **Root-cause diagnosis of `v_ph/c = 1.026`:** At $(\beta_i = 0.10, \sigma_i = 0.01, \tau = 1)$, fixed $k_\parallel/k_\perp = 10^{-3}$ pushed $\omega_r \approx 0.86\,\Omega_{ci}$ (exiting gyrokinetic KAW ordering into ion cyclotron resonance) AND $n \ne 0$ analytic-continuation poles crossed the Stokes line $\mathrm{Im}(y_*) = \pm\pi/2$ near $\mathrm{Re}(\omega) = k_\parallel c$.
     - **Fix & new numbers:** Enforcing strict gyrokinetic ordering ($\omega \ll \Omega_{ci}$ via `kpar_over_kperp = min(1e-3, 1e-3*rho_i)`) and smooth holomorphic Landau-sheet continuation (verified continuous across $\mathrm{Re}(\omega) = k_\parallel c$ to `3.359e-4`) eliminates every $v_{\rm ph}/c > 1$ artifact across all 28 scanned states (`poynt <= 4.1e-11`, `vph/c <= 0.9996 < 1.0000` strictly everywhere, printed to 4 decimal places):
       - **Old:** `bi=0.10, si=0.01, tau=1` gave `R_max = 10.333`, `vph/c = 1.026`; `bi=0.10, si=0.30, tau=1` gave `R_max = 2.186`, `vph/c = 1.013` (and several other states had `vph/c = 1.001–1.018`).
       - **New:** `bi=0.10, si=0.01, tau=1` gives `R_sub = 9.233`, `vph/c = 0.9171`, `-g/w = 0.33`, `E2/B2 = 0.30`; `bi=0.10, si=0.30, tau=1` gives `R_sub = 2.158`, `vph/c = 0.9996`, `-g/w = 0.28`, `E2/B2 = 0.44` (`LC? = YES`); across all relativistic pinned states ($\theta_e \gtrsim 1$ with $\rho_i/\rho_e^{\rm R} \gtrsim 4$ or $v_A/c \gtrsim 0.65$), `vph/c` stays in `[0.9171, 0.9996]` with strong damping `-g/w` in `[0.19, 0.37]` and `E2/B2` in `[0.20, 0.89]` (and up to `1.01` at $\theta_e = 0.46$), while electron-FLR-suppressed high-$\beta_i$ states ($\beta_i \gtrsim 0.3, \rho_i/\rho_e^{\rm R} \lesssim 2.5$) peak well below $c$ (`vph/c = 0.5671, -g/w = 0.32` at `bi=0.30, si=0.50, tau=1`; `vph/c = 0.4144, -g/w = 0.44` at `bi=1.00, si=0.10, tau=1`).
  3. **Explicitly reclassified $\sigma_i^{\rm crit}$ and restored electron heating as a *conditional estimate* (not proven) (Sec. 2.1, Sec. 2.3, Result item 2, Comparison table):**
     - **Old:** Presented $|H|/W = v_A/v_{\rm ph}$ as directly establishing an upper critical magnetization $\sigma_i^{\rm crit}$ and proving helicity-barrier collapse / restored electron heating for $\sigma_i > \sigma_i^{\rm crit}$ (including "Helicity-Barrier Collapse" in the Round 1 title and "Proves light-cone pinning..." in the live issue's comparison table).
     - **New:** Explicitly documents all three obstructions that prevent Eq. (17d) from carrying over as an exact theorem to relativistic kinetic Vlasov–Maxwell: (i) electron polarization/FLR ($\mathcal{L}_{\rm pol} - \mathcal{L}_n = \frac{1}{2}k_\perp^2(\rho_e^{\rm R})^2$) breaks exact nonlinear $H$ conservation even in the fluid limit; (ii) electron kinetics ($\delta T_{\parallel e}$) already breaks exact $H$ conservation in nonrelativistic KREHM (Adkins, Meyrand & Squire 2025, `arXiv:2504.16177`, Eqs. 26–27); and (iii) kinetic Vlasov–Maxwell near $v_{\rm ph} \to c$ has strong Landau damping (`-g/w ~ 0.19–0.37`, up to `0.44` in FLR-suppressed states), large electric energy (`E2/B2 ~ 0.20–0.89`, up to `1.01`), non-isothermal parallel stiffening (`v_ph/c = 0.976` vs isothermal `0.684` at `bi=0.1, si=0.3, tau=10, kr=8`), and second-Riemann-sheet branch-point crossing (`LC? = YES`). Consequently, $\sigma_i^{\rm crit}(\sigma_\varepsilon, \beta_i, \tau)$ ($\approx 0.100\text{--}0.110$ at $\sigma_\varepsilon=0.30$ and $0.350\text{--}0.499$ at $\sigma_\varepsilon=0.50$) and any resulting restoration of electron heating are explicitly stated as a **conditional heuristic estimate** pending 3D relativistic PIC simulations of imbalanced low-$\beta_i$ turbulence.

---

## Point 2: Prior-Work Corrections (`arXiv:2504.16177` Authors & `arXiv:2309.10029` Appendix B.1 Mirror Threshold)

- **Reviewer request:** Correct two prior-work statements: (a) `arXiv:2504.16177` is by Adkins, Meyrand, and Squire, with no author named Schwarz (Ref. 17, Sec. 2, comparison tables); (b) `arXiv:2309.10029` Appendix B already derives a relativistic mirror threshold for anisotropic relativistic electrons, so cite it, explain how our Eq. (16) differs, and narrow the issue's statement that no relativistic mirror boundary existed.
- **Changes made:**
  1. **Corrected `arXiv:2504.16177` authors everywhere (zero remaining author occurrences of "Schwarz"):**
     - **Audit finding:** Downloading `arXiv:2504.16177v3` (PDF, XML metadata, and LaTeX source `electron_heating_apj.tex`) confirmed the true authors are **Toby Adkins, Romain Meyrand, and Jonathan Squire** (ApJ 2025). The spurious name "Schwarz" had crept into the initial submission from an AASTeX v7 template comment on line 227 of `electron_heating_apj.tex` (`%% \author[...]{Greg Schwarz}`).
     - **Old:** Cited "Schwarz et al. (2025)" / "Schwarz, G., Adkins, T., Meyrand, R. & Squire, J. (2025)" in `SOLUTION.md` (Result item 2, Sec. 2, Ref. 17, Comparison table), `verify.py` (Sec. 2 header), and Issue #11950's `Earlier submissions` table.
     - **New:** Replaced every single occurrence with **Adkins, T., Meyrand, R. & Squire, J. (2025)** (Ref. 18 in `SOLUTION.md`, Result item 2, Which open part item 2, Sec. 2, Comparison table, `verify.py` Sec. 2 header, and proposed GitHub issue updates below).
     - **Bonus citation-audit fixes:** Verified all 18 arXiv citations against live arXiv + Crossref metadata: corrected Ref. 14 (`arXiv:2312.16172`, Wong & Arzamasskiy 2024) from erroneous `ApJ 977, 173` to **`ApJ 962, 163`**; corrected Ref. 2 (`arXiv:2311.09478`, EHT 2022) from non-existent `Sec. 6.2` to **`Sec. 2.3 & Sec. 5.6`**; corrected Ref. 16 (`arXiv:2411.09556`) to **Salas, L., Liska, M., Markoff, S., Chatterjee, K., Musoke, G., Porth, O., Ripperda, B., Yoon, D. & Mulaudzi, W. (2025), MNRAS 538, 698** with exact arXiv title *Two-temperature treatments in magnetically arrested disk GRMHD simulations more accurately predict light curves of Sagittarius A\**; and added verified journal volumes/pages for Ref. 17 (`MNRAS 537, 2496`) and Ref. 18 (`ApJ 990, 138`).
  2. **Cited `arXiv:2309.10029` Appendix B.1, narrowed all prior-work claims, and added quantitative comparison in `verify.py` Sec. 1D (`SOLUTION.md` Result item 1, Which open part item 1, Sec. 1.3, Ref. 13, Comparison table, and proposed GitHub issue updates):**
     - **Old:** Live GitHub Issue #11950 (`Which open part`) stated *"No closed-form relativistic slow-mode theory or relativistic mirror stability boundary existed,"* and `SOLUTION.md` did not cite `arXiv:2309.10029`.
     - **New:** Removed every claim that no relativistic mirror boundary existed. Explicitly cited **Galishnikova, A., Philippov, A. & Quataert, E. (2023, ApJ 957, 103, `arXiv:2309.10029`, Sec. 2.1 Eqs. 6–7, Appendix B.1 Eqs. B41–B45 & B52, Fig. 14, following Osipov et al. 2017)**, which already derived a relativistic mirror threshold for anisotropic relativistic electrons. Explained and numerically verified (`verify.py` Sec. 1D) all four concrete differences between our Eq. (16) and `2309.10029` Appendix B.1:
       1. *Distribution-function parameterization & $\delta E_\parallel = 0$ equivalence:* Our $u_\perp$-scaled Eq. (2) and GPQ's $u_\parallel$-scaled Eqs. (6)–(7) coincide identically in both NR ($\eta = 1+A, \epsilon_\perp = (1+A)\theta_\parallel$) and UR ($\eta = 1+A, \epsilon_\perp = \theta_\parallel\sqrt{1+A}$) limits and differ by $< 0.02\%$ at trans-relativistic $\theta_e = 1$ (`9.801` vs `9.800`); at $\delta E_\parallel = 0$ with exact physical pressures, Eq. (16) and GPQ's exact $\delta j_{y,e,3}$ integral match identically in the UR limit (`be_noQN = GPQ_ex = 9.776, 1.834, 0.404` at $\beta_{\parallel e} = 10, 2, 0.5$).
       2. *Exact physical pressure normalization vs $P_{\perp,e} \approx n m_e c^2 \epsilon_\perp$ in Eqs. (B41)–(B44):* Substituting $n m_e c^2 = P_{\parallel,e}\eta^\lambda/\epsilon_\perp$ in GPQ Eqs. (B34)–(B44) (exact $P_{\perp,e}/(n m_e c^2\epsilon_\perp) = 1.018\text{--}1.116$ for $\eta = 1.2\text{--}5$) shifts GPQ's UR $\beta_{\parallel e,\rm crit}$ downward by $-5.3\%$ to $-9.5\%$ (`9.262, 1.704, 0.366` vs exact `9.776, 1.834, 0.404`). Eq. (16) keeps $\hat{P}_\parallel(\theta_{\parallel s}, A_s)$ exact. (Also noted the sign flip in GPQ's printed `4\eta^\lambda - 1 - \mathcal{I}` vs positive mirror drive `\mathcal{I} - (4\eta^\lambda - 1)`.)
       3. *Closed-form $\delta E_\parallel$ quasineutrality stabilization vs unevaluated integral Eq. (B52):* Whereas GPQ drops $\delta E_\parallel$ in Eqs. (B41)–(B45) & Fig. 14 and leaves $\delta E_\parallel$ as an unevaluated 2D integral in Eq. (B52), our Eq. (16) evaluates $\omega \to i0^+$ explicitly as $+\frac{\frac{1}{2}\beta_{\parallel i}(A_i - A_e)^2}{\mathcal{Z}_i + \tau_\parallel\mathcal{Z}_e}$. For anisotropic relativistic electrons ($A_i = 0, A_e > 0, \theta_e = 20$), this raises $\Delta_{e,\rm crit}$ by **`+3.4%`** ($\beta_{\parallel e}=10, \tau=1$: `0.0930 -> 0.0961`), **`+6.4%`** ($\beta_{\parallel e}=10, \tau=10$: `0.0930 -> 0.0989`), **`+11.5%`** ($\beta_{\parallel e}=2, \tau=1$: `0.3843 -> 0.4284`), **`+23.4%`** ($\beta_{\parallel e}=2, \tau=10$: `0.3843 -> 0.4743`), and **`+24.1%`** ($\beta_{\parallel e}=0.5, \tau=1$: `1.1068 -> 1.3733`), verified against full $3\times 3$ Vlasov–Maxwell to `2.04e-3 – 2.85e-3` across all 6 electron-driven states.
       4. *Fully relativistic treatment of both species:* Whereas GPQ Eqs. (B45) and (B52) keep ions nonrelativistic ($\beta_{\parallel i}\eta_i(\eta_i - 1)$), Eq. (16) treats both ions and electrons relativistically, verified to `6.19e-4 – 4.35e-3` across 7 ion-driven states up to $\theta_i = 0.25$ and evaluated at warm-ion RIAF / Gorbunov states ($\theta_i = 0.25\text{--}0.76$, shifting $\Delta_{i,\rm crit}$ by `+0.4%` to `+2.1%` vs NR+QN and `+2.9%` to `+8.2%` vs GPQ's $\delta E_\parallel=0$ NR-ion formula).

---

## Point 3: Complete Attribution to the 2026-12-27 Issue #10085 Review Comment & GitHub Issue Synchronization

- **Reviewer request:** The earlier credit request was only partly addressed because the live GitHub issue title and `'Earlier submissions this builds on'` table still presented the slow-mode electron fractions `0.011` and `0.15` without stating that the 2026-12-27 review comment on Issue #10085 had already given about `0.02` and `0.16`.
- **Changes made:**
  1. **Root cause:** In Round 1, only `### Result` and `### Materials` were updated on GitHub Issue #11950 (and `### Result` was truncated at 3500 characters mid-item 1), leaving the original title, `### Which open part does this address?` (1500-char truncated), `### Earlier submissions this builds on` (2500-char truncated), and `### Sources used` (3000-char truncated) stale on GitHub.
  2. **Updated `SOLUTION.md` H1 title** to `# [PC-5785] Solution: Semirelativistic RIAF heating, conditional helicity-barrier estimate, and equilibration bounds (confirming/extending the 2026-12-27 #10085 review slow-mode estimate)` (185 chars, replacing "Helicity-Barrier Collapse" with "conditional helicity-barrier estimate" and matching the GitHub issue title format).
  3. **Provided complete, ready-to-apply, non-truncating replacement text** in the dedicated section below for all five GitHub Issue #11950 fields (`Title`, `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Result`, and `### Sources used`), sized safely below the observed field limits (`1500 / 2500 / 3500 / 3000` chars) so every credit note, prior-work correction, and conditional qualification renders completely on GitHub without mid-sentence truncation.

---

## Additional Numerical & Mathematical Audit Refinements

Replacing the piecewise `Re(w) < k_par*c` pole switch in `_species_chi` with smooth holomorphic Landau-sheet continuation for $n = 0$ and momentum-support / Stokes-strip ($|\mathrm{Im}\,y_*| < 1.35$) guards for $n \ne 0$ (verified continuous across $\mathrm{Re}(\omega) = k_\parallel c$ to `3.359e-4`) also improved high-$\theta_i$ quadrature stability in `verify.py`, and pre-submission red-team auditing caught and fixed several subtle equation/table slips in `SOLUTION.md`:
- **Equations in `SOLUTION.md`:** Restored the missing $1/\gamma$ factor in the momentum-space integral of Eq. (3) ($\int \frac{d^3 u}{\gamma}$, matching `verify.py` and the relativistic limits), corrected the overall sign on the RHS of Eq. (10a) ($\frac{\omega^2}{k_\perp^2 c^2}\chi_{yy} = +\sum_s \beta_s X_s \frac{G}{c} + \sum_s \beta_s \frac{h_s}{\theta_s}\frac{G^2}{c^2}$), corrected the Eq. (13) normalization prefactor in Sec. 1.2 ($\frac{k_\perp^2 c}{|k_\parallel|}|E_y|^2$ rather than $\frac{k_\perp^2 c^2}{|k_\parallel| G}|E_y|^2$), restored the $-\frac{e^2 n_{0e} v_{A,0}}{B_0 T_{0e}}$ prefactor in the Sec. 2.1 nonlinear helicity source, and tightened the relativistic whistler enhancement range in Sec. 3.2 (`57–194%` for $\theta_e = 9\text{--}92$).
- **Section 2B (`verify.py`):** Formatted `vph/c` to 4 decimal places (`<= 0.9996`) so no subluminal state rounds to `1.000`, raised `kr_max` floor to `25.0` so `(0.03, 1.0, 1.0)` and `(0.03, 0.3, 10.0)` honestly detect their branch-point crossings (`LC? = YES`), and replaced the hardcoded kinetic estimate in Sec. 2A with a live Vlasov–Maxwell evaluation at $k_\perp\rho_i = 8$.
- **Section 3C (time-matched Gorbunov et al. 2025 snapshots):** Slight refinement of high-$\theta_i$ late-time `KAWiso` (`0.355–0.863 -> 0.366–0.863`), `3ch(1)` (`1.181–1.533 -> 1.172–1.532`), and `3ch(2)` (`1.414–1.861 -> 1.407–1.861`); `KAWmir` (`0.459–0.855`) and `3ch(0)` (`0.658–0.992`) unchanged.
- **Section 5 (convergence):** `Conv 2` (subluminal KAW) improved `3.36e-3 -> 1.08e-3`; `Conv 3b` (Gorbunov $t = 10.5 P_0$) improved `9.03e-4 -> 2.68e-4`; total runtime `43.62 s` under `python3 -W error`.

---

## Proposed GitHub Issue Field Updates (for Issue #11950)

The exact replacement blocks below are synchronized with `/workspace/submission/PC-005785/SOLUTION.md` and sized to fit cleanly within GitHub/form field limits without truncation.

### Updated Issue Title

```text
[PC-5785] Solution: Semirelativistic RIAF heating, conditional helicity-barrier estimate, and equilibration bounds (confirming/extending the 2026-12-27 #10085 review slow-mode estimate)
```

### Updated `### Which open part does this address?`

```markdown
PC-5785 asks for collisionless RIAFs ($t_{\rm in} < t_{\rm Coul,ei}$): (A) how turbulent heating partitions between electrons and ions across $(\beta_i,\sigma_i)$, and (B) whether collective instabilities couple species faster than Coulomb collisions or on $t_{\rm in}$.

Prior work (`2009.08057`, `2311.09478`, `2410.02872`, `2201.12608`, `2004.04922`, `2402.14089`, `1712.02269`, `2207.05189`, `2309.10029`, `2312.16172`, `2504.16177`, `2501.12448`) and Issue #10085 (incl. its 2026-12-27 review) left four linear-kinetic / local-closure gaps:
1. **Slow/Barnes mode & relativistic mirror boundary:** The 2026-12-27 #10085 review already gave the aperiodic roots ($\approx -0.053i,-0.046i$) and shares ($\approx 0.02,0.16$) at $\beta_i=10,\tau=1$. Open: full-VM $\delta E_\parallel$ refinement, closed-form $O(G)$ theory, and extending Galishnikova, Philippov & Quataert (2023 `2309.10029` App. B.1) to two relativistic species with explicit $\delta E_\parallel$ stabilization.
2. **Low-$\beta_i$ helicity barrier at finite $\sigma_i$:** NR KREHM (Adkins, Meyrand & Squire 2025 `2504.16177`) gives a $\sigma_i$-independent $\beta_e^{\rm crit}$. Open: subluminal/displacement-current KAW bounds and a conditional $\sigma_i^{\rm crit}$ estimate for 3D PIC tests.
3. **Anisotropic heating & time-matched `2410.02872v2` audit** ($t/P_0\ge 8$).
4. **Equilibration:** Full-$\sigma_i$ relativistic EM finite-$\beta_i$ LHDI, firehose exchange, and $\dot{m}_{\rm crit}$.
```

### Updated `### Earlier submissions this builds on`

```markdown
Earlier issues: #10085.

| Topic / Prior Work | Prior Result or Limitation | This Work (Confirmation, Correction, or Advance) |
|---|---|---|
| **2026-12-27 Review on #10085** | Gave aperiodic $\delta B_\parallel$ slow-mode roots at $\beta_i=10,\tau=1$: $-0.053i$ ($\theta_e=10^{-3}$), $-0.046i$ ($\theta_e=19.13$), shares $\approx 0.02,0.16$ (fixing #10085's $0.26\text{--}0.75$). | **Confirms & refines:** $\approx 0.02,0.16$ match pure TTD ($0.0228,0.1595$); full VM ($\delta E_\parallel$) gives $-0.053121i$ ($f_{e,S}=0.01117$) & $-0.045286i$ ($0.15013$). **New:** $O(G)$ Eqs. (7–13), $1.880(T_e/T_i)\sqrt{\theta_i}$ scaling, $(\beta_i,\theta_i,\tau)$ map ($f_{e,S}\le 0.42$). |
| **Relativistic mirror** (Galishnikova, Philippov & Quataert 2023 `2309.10029` App. B.1) | Anisotropic relativistic-electron threshold at $\delta E_\parallel=0$ (B41–B44), NR ions (B45), unevaluated $\delta E_\parallel$ integral (B52). | Extends to Eq. (16): both species relativistic, exact $P_{\parallel s}$ (removing $-5.3\%$ to $-9.5\%$ shift in B41–B44), closed-form $\delta E_\parallel$ stabilization ($+3.4\%$ to $+24.1\%$ in $\Delta_{e,\rm crit}$; matches VM to $0.06\text{--}0.44\%$). |
| **Helicity barrier** (Adkins, Meyrand & Squire 2025 `2504.16177`; `2312.16172`) | NR KREHM gives $\sigma_i$-independent $\beta_e>\beta_e^{\rm crit}$ (kinetic $\delta T_{\parallel e}$ breaks $H$, Eqs. 26–27); GRMHD applied barrier to $\sigma=1$. | Proves $|H_{\mathbf{k}}|/W_{\mathbf{k}}=v_{A,0}/v_{\rm ph,iso}$ & $v_{\rm ph,iso}<c$ in disp.-current isothermal fluid; no undamped physical-sheet KAW has $v_{\rm ph}>c$. **Conditional estimate (not proven):** heuristic $\sigma_i^{\rm crit}\approx 0.10\text{--}0.50$ despite $-\gamma/\omega_r\approx 0.19\text{--}0.37$, $E^2/B^2\approx 0.2\text{--}0.9$; needs 3D PIC. |
| **Anisotropy & `2410.02872v2`** (Kunz+18; Sharma+07) | #10085/#11950 plugged $t=0$ temps + $\beta_i=10$ into Eq. (8) to get `2.109` (not in paper). | Compresses Kunz+18 swing $5\times$ ($7.86\times\to 1.59\times$). Withdraws `2.109`; time-matched $t/P_0=8.5\text{--}14$ KAW ($0.37\text{--}0.86$) underpredicts PIC ($1.57\text{--}1.93$). |
| **LHDI, firehose & Coulomb** (Begelman & Chiueh 1988; #10085) | Untested at finite $\beta_i,\sigma_i$; #10085 lacked $\dot{m}_{\rm crit}$. | Restricts $\gamma_{\rm LHDI}/\Omega_{ci}<0.30$ to $\sigma_i\ge 0.05$ ($0.35,0.49,1.04$ at $\sigma_i=0.02,0.01,0.002$); quantifies firehose ($\nu_o/\Omega_{\rm in}\le 0.034$) & $\dot{m}_{\rm crit}$. |
```

### Updated `### Result`

```markdown
Using relativistic bi-Maxwell–Jüttner Vlasov–Maxwell theory, a displacement-current isothermal fluid model, cascade/viscous closures, EM LHDI dispersion, and Stepney–Guilbert Coulomb rates (`verify.py`, exit 0, `43.62 s`), we obtain four results across RIAF $(\beta_i,\sigma_i,\tau,\Delta_i,\Delta_e)$ space:

1. **Slow/Barnes mode & relativistic mirror boundary (confirming/refining the 2026-12-27 #10085 review & extending `2309.10029` App. B.1).**
   - *Credit & refinement:* The 2026-12-27 #10085 review already gave the aperiodic roots at $\beta_i=10,\tau=1$ ($\approx -0.053i$ at $\theta_e=10^{-3}$; $-0.046i$ at $\theta_e=19.13$) and shares $\approx 0.02,0.16$ (pure TTD: $0.02283,0.15945$); full VM with $\delta E_\parallel$ confirms/refines them to $-0.053121i$ ($f_{e,S}=0.01117$) and $-0.045286i$ ($0.15013$, $13.44\times$).
   - *New:* Closed-form Bessel identities yield $O(G)$ Eqs. (11,13) (matching VM to $2.4\times 10^{-6}\text{--}5.5\times 10^{-3}$), scaling $(Q_e/Q_i)_{S,\rm TTD}=1.880(T_e/T_i)\sqrt{\theta_i}$ ($f_{e,S}=0.28\text{--}0.42$ at $\theta_i=0.05\text{--}0.25,\tau=1$), and two-species relativistic mirror boundary Eq. (16) extending Galishnikova, Philippov & Quataert (2023 `2309.10029` App. B.1 Eqs. B41–B45, B52) with exact pressures and closed-form $\delta E_\parallel$ stabilization ($+3.4\%$ to $+24.1\%$ in $\Delta_{e,\rm crit}$; matches VM to $0.06\text{--}0.44\%$).

2. **Conditional relativistic helicity-barrier estimate (Adkins, Meyrand & Squire 2025 `2504.16177`).**
   - *Proven:* Retaining $\perp$ displacement current in isothermal fluid (no e-FLR/$\delta T_{\parallel e}$) conserves $W_{\rm iso,R}$ (incl. $|\mathbf{E}_\perp|^2/8\pi$) and $H_{\rm iso,R}$, giving exact $|H_{\mathbf{k}}|/W_{\mathbf{k}}=v_{A,0}/v_{\rm ph,iso}$ ($1.4\times 10^{-16}$) and $v_{\rm ph,iso}<c$. In linear VM, no undamped physical-sheet KAW has $\omega/k_\parallel>c$; fixing `v_ph/c=1.026` gives $\mathcal{R}_{\rm sub}<c/v_A$ ($\omega_r/(k_\parallel c)\in[0.917,0.9996]$; $0.414\text{--}0.567$ at $\beta_i\ge 0.3, \rho_i/\rho_e^{\rm R}\lesssim 2.5$).
   - *Conditional (not proven):* Electron FLR, $\delta T_{\parallel e}$ (`2504.16177` Eqs. 26–27), damping ($-\gamma/\omega_r\approx 0.19\text{--}0.37$), $E^2/B^2\approx 0.20\text{--}0.89$, and branch-point crossing break $H$ conservation; $\sigma_i^{\rm crit}\approx 0.10\text{--}0.50$ and restored electron heating are a **conditional estimate** pending 3D PIC.

3. **Anisotropy & time-matched `2410.02872v2` audit.** Relativistic enthalpy compresses Kunz+18's swing $5\times$ ($7.86\times\to 1.59\times\to 1.34\times$) and lowers $Q_{V,i}/Q_{V,e}$ ($1.50$ at $\tau=1$; $3.76\text{--}4.73$ at $\tau=10$). We withdraw `2.109` (not in paper) and `2.16–2.53`; at $t/P_0=8.5\text{--}14$ ($Q_i/Q_e^{\rm PIC}=1.57\text{--}1.93$), KAW ($0.37\text{--}0.86$) underpredicts PIC, viscous ($1.48\text{--}1.91$) tracks $\langle A_{xy,i}\rangle/\langle A_{xy,e}\rangle=1.92\text{--}2.45$, and 3-channel closures ($0.66\text{--}1.86$) quantify nonlinear PIC physics.

4. **Equilibration & $\dot{m}_{\rm crit}$.** EM LHDI scales as $(\beta_i\sigma_i)^{-1/2}$: $\gamma_{\rm LHDI}/\Omega_{ci}<0.30$ holds strictly for $\sigma_i\ge 0.05$, rising to $0.348,0.491,1.040$ at $\sigma_i=0.02,0.01,0.002$ ($\beta_i=0.2,\tau=1$). Firehose stays sub-inflow at $\tau=10$ ($\nu_o/\Omega_{\rm in}\le 0.034$); exact $M,R$-invariant Stepney–Guilbert $\nu_{\rm Coul}/\Omega_{\rm in}$ sets $\dot{m}_{\rm crit}$.
```

### Updated `### Sources used`

```markdown
Every source below was opened and verified directly:
1. Blackman & Lebedev (2022), New Astron. Rev. 95, 101661 (Sec. 2.3) — arXiv:2009.08057
2. EHT Collaboration (2022), ApJL 930, L16 (Sec. 2.3, 5.6) — arXiv:2311.09478
3. Gorbunov et al. (2025), ApJL 982, L28 (Figs. 1–4, Eq. 8) — arXiv:2410.02872v2
4. Mizuno (2022), Universe 8, 85 (Sec. 4–7) — arXiv:2201.12608
5. Schekochihin et al. (2009), ApJS 182, 310 (Eq. 190) — arXiv:0704.0044
6. Sharma et al. (2007), ApJ 667, 714 — arXiv:astro-ph/0703572
7. Howes (2010), MNRAS 409, L104 — arXiv:1009.4212
8. Sironi & Narayan (2015), ApJ 800, 88 — arXiv:1411.5685
9. Kunz et al. (2018), JPP 84, 715840201 — arXiv:1712.02269
10. Kawazura et al. (2020), PRX 10, 041050 — arXiv:2004.04922
11. Zhdankin (2021), ApJ 922, 172 — arXiv:2106.00743
12. Arzamasskiy et al. (2023), PRX 13, 021014 — arXiv:2207.05189
13. Galishnikova, Philippov & Quataert (2023), ApJ 957, 103 (Eqs. 6–7, App. B.1 Eqs. B41–B45 & B52, Fig. 14) — arXiv:2309.10029
14. Wong & Arzamasskiy (2024), ApJ 962, 163 — arXiv:2312.16172
15. Satapathy, Psaltis & Özel (2024), ApJ 969, 100 — arXiv:2402.14089
16. Salas, Liska, Markoff, Chatterjee, Musoke, Porth, Ripperda, Yoon & Mulaudzi (2025), *Two-temperature treatments in magnetically arrested disk GRMHD simulations more accurately predict light curves of Sagittarius A\**, MNRAS 538, 698 — arXiv:2411.09556
17. Chael (2025), MNRAS 537, 2496 — arXiv:2501.12448
18. Adkins, Meyrand & Squire (2025), ApJ 990, 138 — arXiv:2504.16177v3
19. OpenRSI Physics Commons Issue #10085 (incl. 2026-12-27 review comment) — https://github.com/OpenRSI-Foundation/physics-commons/issues/10085
20. OpenRSI Physics Commons Issue #11950 (incl. 2026-12-29 R1 & R2 review comments) — https://github.com/OpenRSI-Foundation/physics-commons/issues/11950
```
