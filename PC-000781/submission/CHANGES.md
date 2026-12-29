# Summary of Revisions (Response to Issue #11882 Review)

We thank the reviewers for two sharp, substantive checks that caught both an overstatement in Theorem 3A and an unfair/overstated single-ligand model comparison in Block 6. Every point has been reproduced quantitatively and addressed in `SOLUTION.md` and `verify.py`.

---

## Point 1: Theorem 3A ($p_g \ge 2$ statement, finite-$\tau$ $p_g(\tau)$, and assumptions requiring saturable feedback)

### What was wrong before
- The previous `SOLUTION.md` stated in Theorem 3A that *"with $m \ge 1$ ($p_g \ge 2$) for self-immunity, antagonism vanishes identically ($\eta_{\mathrm{ant}} \le 0$). Thus reconciling $\alpha \approx 2$ with strong antagonism requires non-scale-free saturable feedback."*
- As the reviewer noted:
  1. In the power-law form $O = (\sum_i L_i \tau_i^{p_f}) / (\sum_i L_i \tau_i^{p_g})^{\Gamma}$, **$p_g \ge \alpha$ rules out antagonism only for that value of $\alpha$**, not for $p_g \ge 2$ generally: specifically, $p_g = 2, p_f = 3, \Gamma = 0.5$ gives $\alpha = 4 > p_g$, $\eta_{\mathrm{ant}} = 1/6$, and $FC_{\min}(\rho=10^4) = 0.3924$ (at $x^* = 0.03548$).
  2. In explicit Revised AKPR, the exact local log-slope of the unsaturated mediator response $g_{\mathrm{eff}}(\tau) = q_0(\tau)\tilde{g}(\tau)$ is
     $$p_g(\tau) = \frac{1}{1 + \kappa R_{\mathrm{tot}}\tau} + \frac{m - \phi\tau}{1 + \phi\tau} \in (-1, m+1),$$
     which approaches $m + 1$ **only as $\tau \to 0$** ($\phi\tau \ll 1, \kappa R_{\mathrm{tot}}\tau \ll 1$). At the recalibrated $N=4, m=2$ operating point ($\phi = 135.40\,\mathrm{s}^{-1}, \kappa R_{\mathrm{tot}} = 12.18\,\mathrm{s}^{-1}$), at $\tau_{\mathrm{N4}} = 0.223\,\mathrm{s}$ ($\phi\tau_{\mathrm{N4}} = 30.22$) we have **$p_g(\tau_{\mathrm{N4}}) = -0.6350$**, rising to $+0.6211$ (T4), $+1.3341$ (G4), $+2.3070$ (E1), and $+2.9996 \to m+1$ at $\tau = 10^{-6}\,\mathrm{s}$.

### What changed in `SOLUTION.md` and `verify.py` (Block 3)
1. **Corrected the power-law criterion and added exact non-asymptotic bounds:** Theorem 3A now proves that in the power-law form ($\Gamma \in (0,1)$), antagonism occurs **if and only if $p_g < \alpha$** (equivalently $p_f > p_g$), so $p_g \ge 2$ eliminates antagonism only when $\alpha \le 2$ (and we explicitly verify $p_g=2, p_f=3, \Gamma=0.5 \implies \alpha=4.0, FC_{\min}(10^4)=0.3924$ alongside $\alpha=2.0, p_g=2.0 \implies FC_{\min} = 1.000000$). For $0 < p_g < p_f < \alpha$, we also prove the exact non-asymptotic bounds valid for all $\rho > 0$: $1/(1 + C_{\mathrm{ant}}^{-1}\rho^{\eta_{\mathrm{ant}}}) \le FC_{\min}(\rho) < C_{\mathrm{ant}}\rho^{-\eta_{\mathrm{ant}}}$ and $FC_{\min}(\rho) \ge (1+\rho)^{-\eta_{\mathrm{ant}}}$.
2. **Restated the saturable-feedback conclusion with the exact assumptions under which it follows:**
   - **Under small-$\tau$ monotonic power-law kinetics** ($\phi\tau_1 \ll 1, \kappa R_{\mathrm{tot}}\tau_1 \ll 1$, constant $\Gamma \in (0,1)$, so $p_g = m+1 \ge 1$ is positive and constant), reconciling $\alpha \approx 2.0\text{--}2.4$ with strong antagonism ($FC \lesssim 0.2$ at $\rho \le 10^4$) is ruled out by Theorem 3A; escaping this ceiling requires **either** finite-$\phi\tau$ non-monotonicity of $g_{\mathrm{eff}}(\tau)$ ($\phi\tau_1 > m$, where $p_g(\tau_1) < 0$) **or** saturable feedback (Regime I $\to$ II $\to$ III).
   - **When finite-$\phi\tau$ non-monotonicity is allowed**, Block 3 now explicitly demonstrates that an **unsaturable** sub-adaptive model ($N=4,m=2,\phi=135.4\,\mathrm{s}^{-1},\Gamma=0.5$) *can* produce $\bar{\alpha}(\mathrm{N4}\to\mathrm{G4}) = 2.56$ alongside $FC_{\min}(L_2=5\times 10^4) = 0.1889$. However, we prove and verify that **saturable feedback** (threshold $C_{m,\mathrm{th}} I_{\mathrm{th}}$ plus finite inhibition ceiling $\psi_{\min} > 0, R_{\mathrm{inh}} < \infty$) is specifically required even for $\phi\tau_1 > m$ to obtain: (a) density-invariant rising-branch collapse with a constant floor $FC_{\mathrm{floor}} > 0$ across $100\times$ shifts in $L_2$ (Theorem 4; the unsaturable model shifts $FC_{\min}$ from $0.1889$ to $0.5765$), (b) bounded worst-case agonist MFPT slowdown at high $L_2$ (Theorem 5), and (c) selective weak-ligand 6F-CD3$\zeta$ potency rescue without perturbing strong agonists (Theorem 3B).

---

## Point 2: Small-sample $\mathrm{AICc}$ & unconstrained-$N$ comparison between saturable AKPR and pure KPR

### What was wrong before
- The previous `SOLUTION.md` and `verify.py` (Block 6) reported uncorrected $\mathrm{AIC}$ and $\mathrm{BIC}$ on $n_{\mathrm{fit}} = 5\text{--}7$ peptide means, imposed a binding bound $N \le 10$ on pure KPR (which hit $N = 10.00$ on OT-I Achar 2021 N4–G4 and Achar 2020 N4–G4, as well as $N \le 6$ in Block 7), and claimed single-ligand potency curves statistically favored saturable AKPR over pure KPR.
- Reproducing the reviewer's exact check confirmed:
  - Under $\mathrm{AICc}_{p=k} = n\ln(\mathrm{MSE}) + 2k + \frac{2k(k+1)}{n - k - 1}$ from the previously reported RMSEs ($N \le 10$), $\Delta\mathrm{AICc}$ (saturable minus pure KPR) is **$-2.18$** (OT-I N4–G4) and **$+2.36$** (OT-I N4–E1), and **$+1.46$, $+7.06$, $+0.62$** for 1G4 Naive+DC, Blasts+U87, and Pooled.
  - Lifting the binding bound from $N \le 10$ to $N \le 100$ on OT-I Achar 2021 (N4–G4) lowers pure-KPR RMSE from **$0.5214$ to $0.4067$** (and $0.3931$ in the 1-parameter $N\to\infty$ deterministic-delay limit $\tau_{\mathrm{kp}} = N/\phi = 0.0637\,\mathrm{s}$), shifting $\Delta\mathrm{AICc}_{p=k}$ from **$-2.18$ to $+0.30$** (favoring pure KPR).

### What changed in `SOLUTION.md` and `verify.py` (Blocks 6 & 7)
1. **Removed the binding $N \le 10$ cap and added $\mathrm{AICc}$ (both $p=k$ and Hurvich–Tsai $p=k+1$) + LOO-CV across all 7 single-ligand datasets:**
   | Dataset ($n_{\mathrm{fit}}$) | Pure KPR RMSE ($N\le 10 \to N\le 100$) | Sat AKPR RMSE | $\Delta\mathrm{AICc}_{p=k}$ ($N\le 10 \to N\le 100$) | $\Delta\mathrm{AICc}_{p=k+1}$ ($N\le 100$) | LOO-CV (KPR / Sat) |
   |---|---:|---:|---:|---:|---:|
   | OT-I Achar 2021 N4–G4 (5) | $0.5214 \to 0.4067$ | $0.0567$ | $-2.18 \to \mathbf{+0.30}$ | $+\infty$ | $0.6312 / 1.2191$ |
   | OT-I Achar 2021 N4–E1 (6) | $0.7139 \to 0.7139$ | $0.3765$ | $+2.32 \to \mathbf{+2.32}$ | $+22.32$ | $3.3797 / 1.1948$ |
   | OT-I Daniels 2006 N4–E1 (6) | $0.2690 \to 0.2690$ | $0.2757$ | $+10.30 \to \mathbf{+10.30}$ | $+30.30$ | — |
   | OT-I Achar 2020 N4–G4 (5) | $0.3242 \to 0.2947$ | $0.1659$ | $+13.30 \to \mathbf{+14.26}$ | $+\infty$ | — |
   | 1G4 Naive+DC (7) | $0.5560 \to 0.5560$ | $0.3741$ | $+1.45 \to \mathbf{+1.45}$ | $+8.45$ | — |
   | 1G4 Blasts+U87 (6) | $0.2634 \to 0.2634$ | $0.2060$ | $+7.05 \to \mathbf{+7.05}$ | $+27.05$ | — |
   | 1G4 Pooled (7) | $0.4483 \to 0.4483$ | $0.2840$ | $+0.61 \to \mathbf{+0.61}$ | $+7.61$ | $1.0613 / 0.4381$ |
2. **Narrowed the single-ligand claim to honest inconclusiveness:** `SOLUTION.md` now explicitly states that **single-ligand potency curves alone are statistically inconclusive (and favor pure KPR under small-sample $\mathrm{AICc}$ on every dataset once $N$ is unconstrained)**, and removes all assertions claiming $\Delta\mathrm{AIC} < -4$ supports saturable AKPR from single-ligand fits alone. Non-parametric MC local slopes are retained strictly as a qualitative check with the explicit MHC-loading saturation caveat.
3. **Clarified quantitatively what DOES separate saturable AKPR from pure KPR (Block 7):** Lifting the $N \le 6$ cap in Block 7 shows that exact finite-$R_{\mathrm{tot}}$ pure KPR can fit single-ligand Achar 2021 N4–G4 down to $\mathrm{RMSE} = 0.3746$ ($N=10$) and $0.2148$ ($N=100$), **yet fails completely on mixture antagonism at every $N \in [4, 100]$** ($FC_{\mathrm{T4}} \ge 1.62$, $FC_{\mathrm{V4}} \ge 1.012$, $FC_{\mathrm{G4}} \ge 0.9958$ at $L_1=184, L_2=5\times 10^4$), whereas recalibrated 4-parameter saturable Revised AKPR ($N=4,m=2$) simultaneously reconciles single-ligand potency ($\mathrm{RMSE}=0.3874$), strong density-shifting antagonism ($FC_{\mathrm{V4}}=0.152, FC_{\mathrm{G4}}=0.156$), 6F-CD3$\zeta$ weak-ligand rescue, self-background immunity, and $T_{10}=1.225\,\mathrm{s}$.

---

## Additional Verification & Citation Fixes
- **Citation accuracy:** Corrected the title and author list of Huhn et al. (2026) (`PMC12811252`), Gaud et al. (2023) (`S. Achar`), Huhn Table 1 `Mapk1` replicate count (`n=4`), and the figure citation for Bourassa et al. (2026) (`Fig. 5C–D of arXiv:2511.18626`).
- **Self-contained `verify.py`:** Embedded verbatim copies of the bundled `data/` files inside `verify.py` (with automatic byte-for-byte check when `data/` is present), eliminated log-power RuntimeWarnings, and verified `cd /tmp && python3 -W error::RuntimeWarning /workspace/submission/PC-000781/verify.py` exits 0 in 20.90 s both with and without adjacent `data/`.
