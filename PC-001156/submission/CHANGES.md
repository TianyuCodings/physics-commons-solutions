# Changes Addressing Review Comments on PC-001156 (Issue `#11893`)

This revision addresses all three numbered points in review comment `#8171917556` on `OpenRSI-Foundation/physics-commons#11893`, updates [verify.py](verify.py) to compute and assert every newly added check offline, and corrects a minor secondary citation attribution (`PMC13319035` is P. S. Timoshina & A. G. Zaraisky, *Front. Cell Dev. Biol.* **14**, 1858676, 2026).

---

## Point 1: Theorem 2 Background Dependence on Off-Diagonal Couplings ($T_{\rm off}$)

- **Reviewer request:** Theorem 2 previously claimed that $\mathbf{s}_{\rm mat}^{(0)}$ is strictly independent of all off-diagonal couplings, yet it is integrated along the full-network wild-type trajectory and changes when off-diagonal couplings are rescaled there (`Scaled_R1b` 5-circuit median maternal cancellation: `57.7%` as fitted, `69.2%` halved, `54.5%` removed). Present Theorem 2 as a split at a fixed fitted-network background (or redo it on an uncoupled background) and revise all `"unconfounded"` / `"non-confounded"` wording and the claim to resolve `#9890`'s confound accordingly.
- **What changed in [SOLUTION.md](SOLUTION.md), [verify.py](verify.py), and [data/PROVENANCE.md](data/PROVENANCE.md):**
  1. **Restated Theorem 2 precisely** as a **fixed-background tangent-space Dyson operator decomposition at the fitted wild-type operating point** $(\mathbf{V}_{\rm WT}(t), u_{\rm WT}(t))$. The derivation now explicitly separates where $T_{\rm off}$ is removed (linearized perturbation feedback $\mathbf{J}_{\rm cross} = 0$ in $\Phi_0$) from where $T_{\rm off}$ still enters implicitly (through the wild-type trajectory $\mathbf{V}_{\rm WT}(t)$ and sigmoidal gain $g_i^a[\mathbf{V}_{\rm WT}] = R_a\Phi'(u_{{\rm WT}, i}^a)$). Similarly, Theorem 3 now explicitly states that the Lyapunov/SDE `NoCross` comparison holds the fitted WT operating point ($\kappa=1$) fixed.
  2. **Added and verified the full background-coupling sweep $T_{\rm off} \to \kappa T_{\rm off}$ ($\kappa \in \{1.0, 0.5, 0.0\}$) plus strictly $T$-independent unweighted input forcing** in Section 3 of `verify.py` (with explicit assertions):
     - `Scaled_R1b` (5 circuits): strictly $T$-independent unweighted $\delta u_{\rm mat}(B+C+T)$ = **`51.0%`** (`50.2%–51.5%`); $\Phi_0$ maternal cancellation = **`57.7%`** ($\kappa=1.0$, WT $T_8$ RMS `17.8`) $\to$ **`69.2%`** ($\kappa=0.5$, WT RMS `47.0`) $\to$ **`54.5%`** ($\kappa=0.0$ counterfactual uncoupled background, WT RMS `130.8`, `s0_mat = 232.11`).
     - `POL23` (23 circuits): unweighted `42.3%`; $\Phi_0$ `42.5%` ($\kappa=1.0$) $\to$ `42.0%` ($\kappa=0.5$) $\to$ `33.0%` ($\kappa=0.0$).
     - `Verd 2017` ($D=0$): `61.3%` ($\kappa=1.0$) $\to$ `63.2%` ($\kappa=0.5$) $\to$ `52.6%` ($\kappa=0.0$).
     - `Crombach dm_hkgn53_sss`: `61.0%` ($\kappa=1.0$) $\to$ `61.1%` ($\kappa=0.5$) $\to$ `47.5%` ($\kappa=0.0$).
  3. **Removed all `"unconfounded"` and `"non-confounded"` wording** across `SOLUTION.md`, `verify.py`, and `data/PROVENANCE.md`, and narrowed the claim regarding `#9890` Critique #1: our fixed-background Dyson split eliminates `#9890`'s *explicit* off-diagonal perturbation-propagation confound (`83.3% -> 57.7%`, matching `#9890`'s reviewer's `57.8%` clamped value), while demonstrating explicitly that complete $T_{\rm off}$-independence cannot be achieved without leaving the wild-type expression manifold.

---

## Point 2: Complete 7-Mutant Out-of-Sample Lyapunov Audit (`bcd_osk`) & Claim Withdrawal

- **Reviewer request:** The claim that out-of-sample predictions reproduce the destabilization ordering omitted `bcd_osk`, which the same code predicts at `2.36x` (`Scaled_R1b`) or `3.85x` (`POL23`) against an observed `0.99x`. Report all seven mutants and withdraw or narrow that claim.
- **What changed in [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py):**
  1. **Reported all 7 mutants explicitly** (`etsl`, `osk`, `bcd_only`, `bcdE1`, `bcd_tsl`, **`bcd_osk`**, `bcd_nos_tsl`) side-by-side in the empirical/Lyapunov comparison table in `SOLUTION.md` and in Section 5B of `verify.py`, including `SD_sh/WT`, `|g'|/WT`, and shift-projected numerator `num/WT` for every mutant.
  2. **Withdrew the claim that out-of-sample Lyapunov predictions reproduce the destabilization ordering.** Added exact rank correlations across all 7 mutants in `verify.py` and `SOLUTION.md`:
     - `Scaled_R1b` (5): all-7 Spearman $\rho = +0.536$ ($p = 0.215$, Kendall $\tau = +0.429$); 6 patterned mutants incl. `bcd_osk` $\rho = +0.371$ ($p = 0.468$); only excluding `bcd_osk` gives $\rho = +0.886$ ($p = 0.019$).
     - `POL23` (matched 5): all-7 Spearman $\rho = +0.464$ ($p = 0.294$, $\tau = +0.333$); 6 patterned incl. `bcd_osk` $\rho = +0.314$ ($p = 0.544$); excluding `bcd_osk` $\rho = +0.771$ ($p = 0.072$).
     - Narrowed the surviving positive observation strictly to what holds: the models reproduce the WT shift-mode scale (`0.89–0.94%` vs. empirical median `0.73%` EL) and show higher destabilization on Bcd-loss than Torso/Nos-loss on the 6 non-`bcd_osk` genotypes, while failing on the full 7-mutant cube.
  3. **Added quantitative diagnosis of the `bcd_osk` failure:** Verified directly on Petkova's `bcd_osk` (`gt==2`, $N=15$) that empirical `bcd_osk` is bilaterally mirror-symmetric across `[0.10, 0.90]` EL (`r(x, 1-x)`: `Hb = +0.997`, `Gt = +0.991`, `Kr = +0.999` centered at `0.485`; `Kni` nearly absent `max = 0.035`; trunk `rms_SD/WT = 0.698`, `num/WT = 0.28x`, `|g'|/WT = 0.29x` $\Rightarrow$ `0.99x`), because anterior+posterior terminal Torso/Tll pins both poles symmetrically. The 35–92% trunk models omit anterior terminal pinning and `hkb` (and use constant expression-independent white noise $\sigma_{\rm int} = 2.5$), causing `POL23` to collapse `|g'|/WT` to `0.11x` (`num = 0.41x` $\Rightarrow$ **`3.85x`**) and `Scaled_R1b` to retain an unpinned autonomous gradient (`|g'|/WT = 0.65x`, `num = 1.49x` $\Rightarrow$ **`2.36x`**).

---

## Point 3: Order-Dependence & Symmetric Attribution (Shapley + Interaction Terms)

- **Reviewer request:** The separate factors depend on the order in which effects are switched on (the extra noise-masking factor is `2.58x` in one order and `1.19x` in the other, and in the `ScR1b_007` table the maternal factor is `0.58` without cross-regulation vs. `0.18` with it). Report the alternative orderings or a symmetric attribution with its interaction term, and do not present one ordering as the unique separate contributions.
- **What changed in [SOLUTION.md](SOLUTION.md) and [verify.py](verify.py):**
  Added BOTH all alternative sequential orderings AND exact order-symmetric log-additive attributions (Shapley geometric-mean factors + baseline-referenced multiplicative interaction terms) across all three factorized results, explicitly withdrawing any presentation of a single switching order as unique separate contributions:
  1. **Corollary 1A (zero-mode noise-masking on Slepian–Bangs $\Delta I_{\rm mean}$):**
     - `ScR1b_007` (total `x0.228`, `-77.2%`):
       - **Order A ($\mathbf{s} \to \Sigma$):** $\mathbf{s} = \times 0.587$ (`1.70x` drop), $\Sigma = \times 0.388$ (**`2.58x`** drop).
       - **Order B ($\Sigma \to \mathbf{s}$):** $\Sigma = \times 0.843$ (**`1.19x`** drop), $\mathbf{s} = \times 0.270$ (`3.70x` drop).
       - **Symmetric Shapley + Interaction:** $\mathbf{s} = \times 0.398$ (`2.51x`, `62.2%`), $\Sigma = \times 0.572$ (`1.75x`, `37.8%`), exact alignment interaction $I_{\mathbf{s}\times\Sigma} = \times 0.460$ (**`2.17x` synergy**, accounting for `52.5%` of total log reduction).
     - Extended to all 5 `Scaled_R1b` circuits: Order A $\Sigma$ `2.48x–3.04x` (median `2.68x`) vs. Order B $\Sigma$ `1.16x–1.57x` (median `1.26x`); Shapley medians $\mathbf{s} = 2.44\times$ (`61.0%`), $\Sigma = 1.88\times$ (`39.0%`); alignment synergy `1.70x–2.61x` (median `2.17x`).
  2. **`ScR1b_007` $2\times 2$ (`BcdOnly`/`JointMat` $\times$ `NoCross`/`FullCross`, $D/L^2$ active):**
     - `rms|s|` (total `x0.120`): Order `Mat->Cross` (`x0.576`, `x0.208`) vs. `Cross->Mat` (`x0.654`, `x0.183`); Shapley `Mat = x0.325` (`53.0%`), `Cross = x0.369` (`47.0%`); interaction $I = \times 0.318$ (`3.15x` synergy, `54.0%` of log drop).
     - $\Delta I_{\rm mean}$ (total `x0.212`): Order `Mat->Cross` (`x0.930`, `x0.228`) vs. `Cross->Mat` (`x0.368`, `x0.576`); Shapley `Mat = x0.732` (`20.1%`), `Cross = x0.289` (`79.9%`); $I = \times 0.620$ (`1.61x` synergy; 5-circuit medians also reported).
     - $\Delta I_{\rm var}$ (total `x0.150`): Order `Mat->Cross` (`x0.863`, `x0.174`) vs. `Cross->Mat` (`x0.479`, `x0.314`); Shapley `Mat = x0.520` (`34.5%`), `Cross = x0.289` (`65.5%`); $I = \times 0.363$ (`2.75x` synergy).
  3. **Theorem 2 $2^3$ (`Mat`, `Diff`, `Cross`) on `Scaled_R1b` and `POL23`:**
     - Replaced the single-ordering cascade (`x0.623 * x0.822 * x0.214`) with the complete 6-ordering table (`Mat`: `x0.623–x0.208`, `Diff`: `x0.892–x0.477`, `Cross`: `x0.740–x0.214`), symmetric 3-factor Shapley component-wise medians (`Mat = x0.367` [`44.6%`], `Cross = x0.433` [`38.1%`], `Diff = x0.696` [`16.8%`]), and baseline-referenced main (`0.623, 0.892, 0.740`) + interaction factors (`Mat×Cross = 0.518`, `Diff×Cross = 0.851`, `Mat×Diff = 0.922`, `Mat×Diff×Cross = 0.679`; combined interaction `x0.272`, `60.2%` of total log suppression; exact multiplicative and 100% log-additive closure holds to `<1e-12` per circuit while component-wise medians across the 5 circuits differ slightly, e.g. `99.5%` share sum and `0.111` vs. `0.115` total), plus matching `POL23` Shapley/interaction results.
