# Revision Summary for PC-004099 (Response to Review on Issue #12883)

This document provides a point-by-point response to every reviewer request on Physics Commons Issue `#12883` (`revision-1`), detailing all changes made across `SOLUTION.md` and `verify.py`.

---

## Reviewer Point 1 — Restate Theorem 2A as a Two-Sided Worst-Case Certificate & Withdraw Causal / Ceiling-Cap Claims

**Reviewer request:**
> Please restate Theorem 2A as a two-sided, worst-case certificate and withdraw the causal and 'ceiling/cap' conclusions: your inequality holds at alpha=1 and permits slow-down as well as speed-up (your A3D row at 1e-3 nats allows alpha from about 1.3e-24 to 59), so it does not show why ITOs accelerate slow transitions, that PLaTITO-19M must cap fast folders at 0.655 microseconds (1e-3 nats is also an assumed, not measured, model loss), or that lag explains the difference from CG-SE3-ITO.

**Changes made:**
1. **Restated Theorem 2A strictly as a two-sided worst-case rate-certification envelope:**
   - Replaced all "barrier ceiling" / "hard KL barrier ceiling" / "cap" framing across Title, `Result`, `Which open part`, `Derivation`, `Verification`, `Comparison with known results`, and `verify.py`.
   - Stated the exact inequality as a two-sided worst-case perturbation certificate $\alpha \in [\alpha_-(\Lambda),\, \min(\alpha_+(\Lambda), 1/p)]$, explicitly noting that $\alpha = 1$ always lies strictly inside with zero KL cost and that both slow-downs ($\alpha < 1$, scaling exponentially as $\alpha_- \sim e^{-(1+\Lambda)}$) and speed-ups ($\alpha > 1$, scaling linearly as $\alpha_+ \sim 1 + \Lambda + \ln(1+\Lambda)$) are admitted.
   - Added an explicit **two-sided exact attainment check** in `verify.py` (Part 2A) verifying exact equality of the DPI + Jensen binary-KL bound on HP35 12-state for **both** $5\times$ speedup ($\alpha=5$, diff $= 1.36\times 10^{-20}$) and $5\times$ slowdown ($\alpha=0.2$, diff $= 1.28\times 10^{-17}$).
   - Added an explicit **directional forward-KL asymmetry check** in `verify.py` (Part 2C) and `SOLUTION.md`: at $p = 10^{-5}$, forward KL actually penalizes an $M$-fold *slow-down* **more weakly** than an $M$-fold *speed-up* ($1.59\times$ cheaper at $M=2$, $4.78\times$ cheaper at $M=10$, and **$26.12\times$ cheaper** at $M=100$: $3.615\times 10^{-5}$ vs $9.444\times 10^{-4}$ nats, while reverse KL penalizes $100\times$ speed-up $3.83\times$ more strongly than forward KL). This directly reinforces that forward KL cannot causally explain why ITOs accelerate slow transitions.
2. **Withdrawn causal, ceiling/cap, and lag-explanation claims:**
   - Removed the "Ceiling $\hat{\tau}_{AB}^{\min}$ at $10^{-3}$" column from the 13-transition table, removed the `assert max_tau_ceil_1ns < 0.66` check and the "$0.655\,\mu$s universal sub-microsecond ceiling" claim for PLaTITO-19M, and removed the claim that lag difference explains the empirical contrast between PLaTITO-19M and CG-SE3-ITO.
   - Explicitly disclosed that empirical one-step conditional KL divergences $\varepsilon_{\mathrm{KL}}(\tau)$ are **not reported** in PLaTITO-19M (`arXiv:2602.11216`), CG-SE3-ITO (`arXiv:2305.18046`), or BioEmu2 (`arXiv:2611.27924`), and labeled $\varepsilon_{\mathrm{KL}} = 10^{-3}$ nats/step throughout as an **illustrative / hypothetical (assumed, not measured)** loss threshold.
   - Replaced the old single-sided PLaTITO-19M ceiling table with a **two-sided certification-sensitivity audit** across all 5 DESRES fast-folding proteins (10 transitions) comparing both $\varepsilon_{\mathrm{KL}}^{\mathrm{cert}}(\le 2\times)$ and the full two-sided admissible interval $[\alpha_-, \alpha_+]$ at $\tau = 1$ ns vs $\tau = 200$ ns under the hypothetical $10^{-3}$ nats/step threshold (e.g., A3D folding: $[1.30\times 10^{-24},\; 59.08]$ at $\tau = 1$ ns vs $[4.32\times 10^{-1},\; 1.93]$ at $\tau = 200$ ns; Trp-Cage folding: $[2.00\times 10^{-8},\; 20.76]$ at $\tau = 1$ ns vs $[6.44\times 10^{-1},\; 1.47]$ at $\tau = 200$ ns), explicitly stating that this characterizes worst-case certification sensitivity under an assumed loss threshold rather than causing or capping model predictions.
3. **Consistency cleanup in Table 2A:**
   - Standardized all 13 rows to the exact two-state exit probability $p = 1 - e^{-\tau/\tau_{\mathrm{ref}}}$ (replacing the previous mix of $p = \tau/\tau_{\mathrm{ref}}$ on rows 1–5 and $1 - e^{-\tau/\tau_{\mathrm{ref}}}$ on rows 6–13) and computed the HP35 and V-ATPase $g=0.50$ reference MFPTs directly from exact matrices in `verify.py` (fixing the V-ATPase 10-ps row from the old Monte Carlo median $0.01310\,\mu$s / $28.37\times$ to the exact TPT MFPT $0.01247\,\mu$s / $29.81\times$; min 2-state KL $1.427\times 10^{-4} \to 1.509\times 10^{-4}$ nats; HP35 $12\to 1$ row $p: 7.610\times 10^{-3} \to 7.581\times 10^{-3}$, ratio $10.48\times$, min 2-state KL $6.620\times 10^{-3} \to 6.274\times 10^{-3}$ nats, $\varepsilon_{\mathrm{KL}}^{\mathrm{cert}}(\le 2\times): 1.714\times 10^{-4} \to 1.699\times 10^{-4}$ nats).
   - Clarified that Cramér–Rao lag-cancellation uses the irreversible/absorbing two-state exit model $p(k_{AB}) = 1 - e^{-k_{AB}\tau}$ over non-overlapping segments of duration $\tau$ (and noted the factor-of-2 modification for a reversible two-state CTMC with known $\pi_A,\pi_B$).

---

## Reviewer Point 2 — Withdraw Theorem 3's Rare-Event Variance-Reduction Claim (or Demonstrate Without Using the Answer)

**Reviewer request:**
> Please withdraw the rare-event variance-reduction claim of Theorem 3, or demonstrate it with a sampler that does not use the answer: verify.py part 3G draws trajectories from a gated kernel built from the true transition matrix and exact pi and then de-gates them, and the matched step budget does not count the cost of obtaining samples from that kernel without already knowing the kinetics.

**Changes made:**
1. **Explicit withdrawal of the rare-event variance-reduction claim:**
   - Completely withdrew the rare-event variance-reduction claim from Title, `Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison with known results`.
   - Deleted the circular matched-budget `g < 1` vs `g = 1` Monte Carlo benchmarks on V-ATPase 5-state (`4.1x variance reduction`, `logRMSE 0.422 -> 0.208`) and HP35 12-state at $\tau = 0.2$ ns (`8.5x variance reduction`, `logRMSE 0.549 -> 0.188`) from both `SOLUTION.md` and `verify.py`.
   - Removed the misleading concluding sentence in Derivation 3D ("while the exponential rare-event count gain $P_\tau(b|a)^{g-1}$ reduces the sampling log-error $\epsilon$ exponentially faster than $1/g$ amplifies it") and added an explicit **Scope Boundary** paragraph explaining why Sinkhorn $1/g$-power de-gating is strictly a **post-hoc de-biasing operator** for an already-available score-gated surrogate kernel $P^{(g)}_\tau$ rather than a stand-alone rare-event sampling speedup over unbiased dynamics (constructing/sampling $P^{(g)}_\tau \propto \pi^{1-g} P_\tau^g$ without knowing $P_\tau$ is not free, training $s_{\mathrm{dyn}}$ from unbiased trajectories remains subject to Theorem 2A's Cramér–Rao data requirement, and FKC/MALA correction adds per-step cost).
2. **Retained and strengthened honest finite-sample post-hoc de-biasing robustness audit (Section 3G):**
   - Retained the finite-sample blind-$\hat{g}$ + Sinkhorn de-biasing robustness test on HP35 12-state ($\tau = 10$ ns, 25 trials $\times 50{,}000$ transitions from a given $P^{(g)}_\tau$ at $g \in \{0.75, 0.50\}$), explicitly comparing ONLY against the biased raw gated MFPT (no comparison claiming $g<1$ beats unbiased $g=1$ sampling).
   - Extended Section 3G to test **both** exact $\pi$ and empirically estimated $\hat{\pi}$ ($N_{\mathrm{eq}} = 50{,}000$ independent equilibrium draws), showing robust post-hoc de-biasing in both cases:
     - $g=0.75$: raw biased gated median $400.8$ ns (`logRMSE = 1.192`) $\to$ exact $\pi$: blind $\hat{g} = 0.7503 \pm 0.0405$, known-$g$ median $1317.1$ ns (`logRMSE = 0.045`), blind-$g$ median $1344.3$ ns (`logRMSE = 0.231`); noisy $\hat{\pi}$: blind $\hat{g} = 0.7495 \pm 0.0389$, known-$g$ median $1307.2$ ns (`logRMSE = 0.043`), blind-$g$ median $1347.7$ ns (`logRMSE = 0.224`).
     - $g=0.50$: raw biased gated median $126.2$ ns (`logRMSE = 2.347`) $\to$ exact $\pi$: blind $\hat{g} = 0.5061 \pm 0.0309$, known-$g$ median $1299.1$ ns (`logRMSE = 0.038`), blind-$g$ median $1230.5$ ns (`logRMSE = 0.288`); noisy $\hat{\pi}$: blind $\hat{g} = 0.5066 \pm 0.0311$, known-$g$ median $1302.2$ ns (`logRMSE = 0.038`), blind-$g$ median $1239.7$ ns (`logRMSE = 0.289`).

---

## Reviewer Point 3 — Limit Theorem 2B Strictly to Conditional Asymptotic Decay at Long Lags

**Reviewer request:**
> Please limit the Theorem 2B conclusion to what the bound shows, namely decay at asymptotically long lags conditional on the assumed Lipschitz sensitivity: with the constant C0*sqrt(M_L) unmeasured, it does not restrict lags up to about s_max enough to show that BioEmu2 cannot represent processes slower than s_max or that rollout is strictly required.

**Changes made:**
1. **Restated Theorem 2B strictly as a Conditional Asymptotic Exponential-Gate Decay Bound:**
   - Removed all claims of a sharp "Architectural Horizon", "architecturally incapable of preserving any relaxation mode whose true implied timescale exceeds $s_{\max}$", "precluding single-step recovery of processes slower than $s_{\max}$", and "multi-step autoregressive rollout at $\tau \ll s_{\max}$ is strictly required" across `Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison with known results`.
   - Stated explicitly that the bound $|C_f^\theta(\tau)| \le \min(\|f\|_\infty^2,\, C_0\sqrt{M_L}\,e^{-\tau/s_{\max}})$ holds **conditional on** the assumed uniform (or path-averaged) Lipschitz score-sensitivity integral $M_L < \infty$ (plus standard Girsanov regularity), and proves asymptotic exponential decay $\limsup_{\tau\to\infty}\tau^{-1}\ln|C_f^\theta(\tau)| \le -1/s_{\max}$ at **asymptotically long lags** ($\tau \gg s_{\max}\max(1, \ln(C_0\sqrt{M_L}))$).
   - Explicitly stated that because $C_0\sqrt{M_L}$ is **unmeasured** for BioEmu2, the bound does **not** restrict finite lags up to $\sim s_{\max}$, does **not** prove BioEmu2 cannot represent processes slower than $s_{\max} = 1$ ms, and does **not** prove that autoregressive rollout is strictly required.
   - Added a numerical non-vacuity crossover printout in `verify.py` (Part 2D) showing that for $C_0\sqrt{M_L} = 1, 10, 1000$, the bound at $\tau = s_{\max}$ is $0.37, 3.68, 367.88$ and becomes non-vacuous ($< 1$) only for $\tau > 0.00\,s_{\max}, 2.30\,s_{\max}, 6.91\,s_{\max}$ respectively.

---

## Additional Verification, Mathematical Rigor, and Hygiene Improvements

- **Thread safety in `verify.py`:** Set `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, and `MKL_NUM_THREADS=1` before importing `numpy`/`scipy`.
- **Theorem 1B precision:** Clarified that BioEmu2's published $0.7\text{--}1.2$ kcal/mol figure is a reported state-space free-energy **MAE** used as an illustrative scale for our $L^\infty$ band $\epsilon_F = 1.0$ kcal/mol.
- **Theorem 3C precision:** Noted unconditional uniqueness for every non-uniform 2-state reversible chain via Descartes' rule for exponential sums alongside the explicit multi-state non-degeneracy condition $\mathrm{Var}_i(\mu_i(t)) > 0$ for $t \ne 1$.
- **Theorem 4B precision:** Stated and asserted in `verify.py` the distinct-positive-eigenvalue uniqueness condition on $\widetilde{U}^{(n-1)}$ ($\min\mu = 0.410$, $\min\text{ gap} = 7.20\times 10^{-3}$ for 3-state HP35; $\min\mu = 0.248$, $\min\text{ gap} = 4.05\times 10^{-4}$ for 12-state HP35).
- **Sources hygiene:** Directly downloaded and verified all 12 cited sources (11 arXiv preprints, the *Nature* Gen-COMPAS publication, `rotskoff-group/GMEx`, and `moldyn/HP35`) and removed 4 uncited/unopened papers that appeared in the previous bibliography.
