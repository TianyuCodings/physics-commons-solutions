# Revision Changelog for PC-006660 (Issue #15011)

This revision addresses all three reviewer requests from Issue #15011 (`revision-1`, 2026-12-30), plus two additional self-identified accuracy fixes (updating the prior-submissions comparison to cover accepted PC-6660 Issue #14675, and removing unopened citations and the unverified `d_e/lambda_De > 30` attribution). All revised numbers below are reproduced verbatim by `python3 /workspace/submission/PC-006660/verify.py` (stdlib + `numpy` + `scipy` only, exit code `0`, runtime `96.07 s`).

---

## Reviewer Request 1 — LHDI / Ng et al. (2024) Table I Disagreement

> *Reviewer request:* Correct the statement that the calculation reproduces and explains Ng et al. (2024) Table I (model/data ratios `0.41` to `2.30`; at $\mu = 1836$ published drag peaks at $\tau_0 = 1$ at `0.044` and falls to `0.030–0.031`, while the model rises from `0.023` to `0.031`). Either show a model that matches these trends or report the disagreement and withdraw/label the LHDI tolerances that rely on it as unvalidated model estimates.

**What changed:**
- **Withdrawn claim:** Completely withdrew the claim that the 1D local EM + $\nabla B$ quasilinear + Winske–Liewer model reproduces or explains Ng et al. (2024) Table I.
- **Full quantitative disagreement reported (Section 3 of `SOLUTION.md` and `verify.py`):**
  - Reported all 15 model/data ratios for both the non-relativistic model (`[0.41, 2.30]`) and a Maxwell–Jüttner thermal-relativistic-$h_{\mathrm{rel}}$ variant (`[0.62, 2.38]`).
  - Explicitly reported that at $\mu = 1836$, Ng et al. Table I peaks at $\tau_0 = 1$ (`0.044`) and falls to `0.038, 0.030, 0.031`, whereas both the NR model (`0.0138 -> 0.0234 -> 0.0301 -> 0.0314 -> 0.0310`) and the Rel-$h$ model (`0.0254 -> 0.0271 -> 0.0310 -> 0.0316 -> 0.0311`) rise from $\tau_0 = 0.5$ to $4$ and miss the $\tau_0 = 1$ peak.
- **Analytical physical diagnosis added:**
  - At $\mu = 100$: $V_d/v_{thi} = 0.819 < 1$, $L_n/\rho_i = 1.553 > 1$, and $\gamma/\Omega_{ci,\mathrm{loc}} = 0.20\text{--}0.63 < 1$ (violating the unmagnetized-ion $\gamma \gg \Omega_{ci}$ and strong-drift assumptions, overpredicting Table I by `2.13–2.30x` at $\tau_0 \ge 2$, and predicting $|\delta n_e|/n_e$ varying `2.7x` with $\mu$, contrary to Ng et al.'s finding).
  - At $\mu = 1836, \tau_0 \le 1$: $\mathrm{Im}[\zeta_i Z(\zeta_i)]/\tilde{k}_M$ decreases monotonically (`1.185 -> 0.704 -> 0.371`), pinpointing the missing $\tau_0 = 1$ peak to the cold Winske–Liewer Eq. (1) saturation ansatz underpredicting Ng et al. Fig. 4's simulated $\delta E_{\mathrm{rms}}$ at $\tau_0 \le 1$ by `~1.4–1.8x`.
- **LHDI tolerances separated & relabeled:**
  - **Old:** Put `LHDI anomalous drag D_anom (10%): mu >= 941.6, tau >= 4.02` and `LHDI power <dE^2>/(BvA)^2 (10%): mu >= 1652.5, tau >= 3.77` into the primary tolerance table as validated thresholds.
  - **New:** Kept ONLY the **1D local linear dispersion** bounds (`kM*re, gam/Oci0`: $\mu \ge 296.7$, $\tau_0 \ge 4.13$ at $10\%$) in Table 1 (explicitly scoped to local linear eigenmodes), and moved `D_anom` (`941.6, 4.02`) and `P_E,WL` (`1652.5, 3.77`) into Table 2 explicitly labeled **`[UNVALIDATED]` 1D QL+WL model estimates (fails Ng24)**.

---

## Reviewer Request 2 — Buneman "Mass-Ratio Suppression Paradox" & Stop-Time / Noise Convergence

> *Reviewer request:* Redo or withdraw the Buneman "mass-ratio suppression paradox" and onset boundaries: reruns at $\mu = 1836, \tau = 4$ stopped near $t = 61$ give small seed/particle-dependent values (`0.003` to `0.14`), whereas by $t = 200$ they all reach `0.48–0.62`, so the result depends on stop time and particle noise and was not shown to be converged for noise-seeded runs.

**What changed:**
- **Withdrawn claims:** Completely withdrew the Buneman "mass-ratio suppression paradox" (`>60x` drop at $\tau = 4$ when raising $\mu = 100 \to 1836$) and the stop-time convective onset boundaries (`tau_onset = 2.05, 3.08, 4.76, 7.85` at $N_e = 5.5$ and `3.89, 5.73, 8.75, 14.35` at $N_e = 10$).
- **Direct audit & physical explanation added (Sections 4B and 5B):**
  - Reproduced the reviewer's finding at $(\mu = 1836, \tau = 4, L_x = 64\,\lambda_{De})$ across $N_{\mathrm{ppc}} \in \{64, 128, 512\}$ (3 seeds): $W_E(t \le 61.2)$ collapses as $1/N_{\mathrm{ppc}}$ (`0.01854 -> 0.00912 -> 0.00321`, proving it was an unconverged shot-noise tail), whereas by $t \le 250$ all runs saturate (`0.62–0.97`, and `0.535 +/- 0.033` in the continuum $L_x = 256\,\lambda_{De}$ box).
  - Computed the exact kinetic Buneman wave-packet group velocity $v_g = \partial\omega_r/\partial k$ at $k_M$: $v_g/u_{\mathrm{eff}} = 0.241$ at $(\mu = 1836, \tau = 4)$ (`4.1x` slower than $u_{\mathrm{eff}}$, consistent with the cold $u_d/3$ limit reduced by thermal dispersion), proving that truncating at $t_{\mathrm{tr}} = L_{\mathrm{EDR}}/u_{\mathrm{eff}}$ was also physically incorrect ($N_{e,\mathrm{wp}} = 11.85$ vs old $2.86$ for $L_{\mathrm{EDR}} = 12\,d_e$).
- **Replaced with fully saturated, stop-time-independent, numerically converged Buneman PIC (Sections 5C and 5E):**
  - Added direct **noise-seeded** convergence tests at the actual operating box ($L_x = 256\,\lambda_{De}, \mu = 1836, \tau = 4, t_{\mathrm{end}} = 290$): $\Delta x \in \{1.0, 0.5, 0.25\}$, $\Delta t \in \{0.20, 0.10\}$, $N_{\mathrm{ppc}} \in \{96, 192\}$, plus box-size convergence $L_x \in \{64, 128, 256, 320\}$ ($L_x = 256$ gives `0.5456 +/- 0.0173` vs `0.5564 +/- 0.0845` at $L_x = 320$, `1.9%` difference).
  - **Old vs. New Buneman thresholds ($10\%$ tolerance in $W_E/W_{B0}$):**
    - *Old:* $\mu_{\min} = 1379.5$ (assumed cold $\mu^{-1/3}$ power law), $\tau_{\min} = 14.35$ (assumed $N_e = 10$ with $t_{\mathrm{tr}} = L_{\mathrm{EDR}}/u_{\mathrm{eff}}$).
    - *New (Continuum box $L_x = 256\,\lambda_{De}$, $t_{\mathrm{end}} \gg t_{\mathrm{sat}}$):* $\tau_{\min} = 4.0$ (relativistic drift slowing: `-57.8%` at $\tau=0.5$, `-35.5%` at $\tau=1.0$, `-1.9%` peak / `+9.5%` post-sat at $\tau=4.0$) and $\mu_{\min} = 1500$ directly measured on the grid (`+35.3%` at $\mu=100$, `+32.2%` at $400$, `+21.2%` at $800$, `+14.6%` at $1200$, `-0.4%` at $1500$; empirical warm-kinetic fit $W_{E,\mathrm{pk}} \propto \mu^{-0.107}$ for $\mu \ge 100$).
    - *New (Finite physical EDR $L_{\mathrm{EDR}} = 4\,d_e \Rightarrow L_x = \min(20\tau, 256)\,\lambda_{De}$, $\mu = 1836$, $t_{\mathrm{end}} \gg t_{\mathrm{sat}}$):* Exact $N_{\mathrm{ppc}}$-independent geometric wavelength cutoff at $\tau_{\mathrm{geom}} = 1.064$ (`-99.3%` at $\tau=0.5$, `-96.2%` at $\tau=1.0$), coherent few-mode box-resonance overshoot (`+20.7%` to `+135.4%` across $\tau = 1.25\text{--}6.0$), and multi-mode continuum convergence at **$\tau_{\min} = 8.0$** (`+8.9%` at $\tau=8$, `+8.6%` at $\tau=10$, `+3.2%` at $\tau=12$).

---

## Reviewer Request 3 — Tolerance Table Provenance, Interpolation, and Mobile-Ion Crescent-UH Runs

> *Reviewer request:* Keep in the tolerance table only thresholds determined by our calculations, or clearly mark literature/assumed entries (pointing out hand-entered $\mu = 400$ for laminar EDR, assumed Buneman power law & $N_e$, and Crescent Model 3B's `41.96` interpolated between $\tau = 32$ and $46$ in immobile-ion runs that cannot test $\mu = 400$).

**What changed:**
- **Tolerance table strictly split into Table 1 and Table 2 with explicit `Method / Provenance` column:**
  - **Table 1** contains **ONLY** thresholds directly computed by `verify.py` (exact algebraic/relativistic identities, exact Vlasov–Maxwell linear dispersion roots, and converged mobile-ion 1D3V ES-PIC thresholds read directly off dense grids without coarse interpolation). Whenever one parameter is unconstrained or untested, it is marked explicitly (`N/A (indep.)`, `<= 25 (tested)`, `1836 (tested)`).
  - **Table 2** segregates all literature-derived thresholds (`mu >= 400` from Egedal et al. 2023), analytical inversions of cited scalings (Liu et al. 2022 `S_lope, R_Hall, dPzz`; Shay et al. 2014 tentative `M_Te`), and unvalidated 1D LHDI model estimates (`D_anom`, `P_E,WL`).
- **Crescent Model 3B (`41.96`) audited and withdrawn; upgraded Model 3A to mobile-ion dense-grid PIC:**
  - **Audit (Section 5B):** Verified that noise-seeded magnetized-beam Model 3B (`crescent_mag` truncated at $t \le \frac{\pi}{2}\tau$) suffers the same $N_{\mathrm{ppc}}$-non-convergence as truncated Buneman (`0.00975 -> 0.00406 -> 0.00108` at $\tau=16$ and `0.04247 -> 0.03810 -> 0.02318` at $\tau=32$ across $N_{\mathrm{ppc}} = 64 \to 512$, while continuing to grow to `0.021–0.045` by $t=64$). Withdrew the `41.96` threshold and removed the untested `mu = 400` label.
  - **Old vs. New Crescent-UH thresholds (Model 3A, meandering beam, `immobile_ions=False`):**
    - *Old:* Immobile ions (`mu` untested, listed `400.0`), coarse $\tau$ grid (`32, 46` interpolated to `41.96` for 3B; `0.5` truncated at $t=60$ giving `-59.5%` for 3A).
    - *New:* Full **mobile-ion** 1D3V PIC (`Lx = 128 lDe`, 6 seeds) on a dense 15-point $\tau$ grid (`0.5, 1, 1.5, 2, 3, 4, 6, 8, 10, 12, 14, 16, 24, 32, 46`, with $t_{\mathrm{end}} = 200$ at $\tau = 0.5$ so every run saturates) plus explicit noise-seeded $(\Delta x, \Delta t, N_{\mathrm{ppc}})$ convergence checks (`Section 5C-3`). Linear dispersion $\gamma/\omega_{pe}$ gives **$\tau_{\min} = 3.47$** ($10\%$); nonlinear $W_E/W_{B0}$ gives **$\tau_{\min} = 6.0$** ($20\%$) and **$\tau_{\min} = 14.0$** ($10\%$: `-10.10%` at $\tau=12$, `-8.18%` at $\tau=14$, `-6.44%` at $\tau=16$, `-4.39%` at $\tau=24$, `-3.08%` at $\tau=32$, paired-seed std `2.89–4.23%`). Explicit mobile-ion scans across $\mu \in \{25, 100, 400, 1836\}$ confirm $W_E/(nT_e)$ varies by $\le 3.83\%$ down to $\mu = 25$ (`<= 25 (tested)`).
- **Exact Maxwell–Jüttner thermal threshold:** Upgraded $\tau_{\mathrm{th}}(10\%)$ from the non-relativistic expansion $\sqrt{3\beta_e/(4\epsilon)}$ (`1.34` MP, `0.68` tail) to the exact Maxwell–Jüttner root $\langle\gamma_e\rangle(\theta_e) - 1 = \epsilon$ (`1.39` MP, `0.71` tail).

---

## Additional Integrity Fixes

- **Prior Physics Commons submissions:** Replaced the outdated statement that no prior submissions existed for PC-6660 with an accurate comparison to accepted Issue #14675 (Qingyun Qian, 2026-12-30).
- **Sources hygiene:** Restricted `## Sources` strictly to the 10 directly downloaded/opened PDFs plus Issue #14675, removing previously listed sources not opened in this work (`arXiv:1905.08797`, `arXiv:2202.09004`) and removing the `d_e/lambda_De > 30` numerical attribution that was not present in Graham et al. (2025).
