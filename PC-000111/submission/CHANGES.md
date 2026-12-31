# Changes in Revision Round 2 of Issue #11493 (PC-000111 / PC-111)

**Revised submission title (H1 heading of `SOLUTION.md`):**
*Model-by-Model Quintessential-Inflation Application of the Eröncel et al. Scalar Kination Bound (Slow-Roll and Mode-Integrated) and Late-Time Dynamical Audits*

This revision addresses Revision Round 2 Request 1 on Issue #11493 in full, retains all verified Revision Round 1 fixes, corrects three additional technical edge cases surfaced during full smooth-transition mode integration, and provides ready-to-paste synchronized GitHub Issue and `README.md` replacement blocks. All numbers are reproduced end-to-end by `verify.py` (`python3 -B -W error verify.py`, stdlib + `numpy` + `scipy` only, exit code `0`, zero warnings, ~163 s runtime).

---

## Revision Round 2 — Point 1: Withdraw false "strict conservative lower bound" claim; report slow-roll sharp-transition estimates and converged mode-integrated corrections & recomputed bounds

**Reviewer request:**
> "Please withdraw the statement that the slow-roll, sharp-transition evaluation is proven to be a strict conservative lower bound on the scalar dark radiation (Result, Theorem 1, and derivation 1A). Two transition examples cannot establish it, and it fails within your own benchmark range: applying the computation in your qft_kination_check to the tanh model with alpha = 7/3 (gamma = 125) gives QFT/SR_s = 0.98, also with a finer and wider k grid and tighter tolerances, and alpha = 4 (outside your range) gives 0.76. Please present the reheating-temperature floors, N_kin ceilings, n_s caps and scalar-to-tensor ratios as slow-roll sharp-transition estimates and state the model-dependent mode-integration correction, or recompute them from the mode integration."

**Changes made across `SOLUTION.md` (`Result`, `Which open part`, `Derivation` §§1A–1C, `Verification`, `Comparison with known results`) and `verify.py` (Modules 1A–1D, 2A, 4E):**

1. **Complete withdrawal of the false lower-bound claim:**
   - *Old:* Claimed that two smooth-transition examples ($\tanh\ \alpha=1.0$ at $1.43\times$ and Alg-Sigmoid $\phi_0=0.40$ at $2.19\times$) plus Starobinsky Mukhanov–Sasaki ratios *"prove that the slow-roll evaluation is a strict conservative lower bound"*.
   - *New:* Completely removes every "strict conservative lower bound", "strictly conservative", and "slow-roll conservatism" claim across the entire submission (`0` remaining occurrences verified by automated grep), and explicitly proves that the slow-roll sharp-transition evaluation is **not** a universal lower bound.

2. **Exact reproduction & 3-level convergence check of the reviewer's counterexamples (plus a second in-range failure) (`verify.py` Module 1A(ii), `SOLUTION.md` Table 1A):**
   - **`tanh` $\alpha = 7/3, \gamma = 125$ (inside our primary benchmark range):**
     - `orig` (`[-8, 2.2]`, 26 pts, `rtol=1e-8`, 0th-order IC, $x_f \ge 30$): $\kappa_s = \mathrm{QFT}/\mathrm{SR}_s = \mathbf{0.98004}$, $\kappa_t = 0.50929$, $\mathcal{R}_{s/t}^{\rm QFT} = 21.40$.
     - `fine` (`[-10, 3.0]`, 69 pts, `rtol=1e-10`, exact dS BD IC, $x_f \ge 40$): $\kappa_s = \mathbf{0.98091}$, $\kappa_t = 0.50860$, $\mathcal{R}_{s/t}^{\rm QFT} = 21.45$.
     - `ultra` (`[-12, 3.0]` + IR tail, 104 pts, `rtol=1e-11`, exact dS BD IC, $x_f \ge 55$): $\kappa_s = \mathbf{0.98269}$ ($H_{\rm kin,c} = 3.3520$, delay $H_{\rm kin,c}^{-1/3} = 0.6682$, $\kappa_s^{\rm mode} = 1.4707$), $\kappa_t = 0.50888$, $\mathcal{R}_{s/t}^{\rm QFT} = 21.48$.
   - **`tanh` $\alpha = 4.0, \gamma = 125$ (outside primary range):**
     - `orig`: $\kappa_s = \mathbf{0.76160}$, $\kappa_t = 0.42105$, $\mathcal{R}_{s/t}^{\rm QFT} = 16.98$.
     - `fine`: $\kappa_s = \mathbf{0.76265}$, $\kappa_t = 0.42032$, $\mathcal{R}_{s/t}^{\rm QFT} = 17.03$.
     - `ultra`: $\kappa_s = \mathbf{0.76429}$ ($H_{\rm kin,c} = 4.5736$, delay $H_{\rm kin,c}^{-1/3} = 0.6024$, $\kappa_s^{\rm mode} = 1.2687$), $\kappa_t = 0.42060$, $\mathcal{R}_{s/t}^{\rm QFT} = 17.06$.
   - **Second in-range failure discovered:** `Palatini F(R,X) PV` $k = 4, \phi_s = 6.0\,M_{\rm Pl}$ gives $\kappa_s = \mathbf{0.960} < 1$ ($H_{\rm kin,c} = 3.15$, delay $0.682$, $\kappa_t = 0.522$, $\mathcal{R}_{s/t}^{\rm QFT} = 18.4$ vs $\mathcal{R}_{s/t}^{\rm SR} = 10.0$).
   - **Physical explanation (`Derivation` §1A):** Decomposes $\kappa_s = H_{\rm kin,c}^{-1/3}\kappa_s^{\rm mode}$, showing why sharp transitions ($\Delta N_{2.999} \lesssim 0.5$) yield $\kappa_s \gg 1$ via non-slow-roll growth and non-adiabatic UV excitation, whereas broad transitions ($\Delta N_{2.999} \gtrsim 1.1$) yield $\kappa_s < 1$ when smooth-transition kination delay $H_{\rm kin,c}^{-1/3} < 1$ and UV adiabatic smoothing outweigh the residual non-slow-roll enhancement.

3. **Both slow-roll sharp-transition estimates AND converged mode-integrated recomputed bounds reported across all five QI universality classes (`SOLUTION.md` Table 1B & Table 2; `verify.py` Modules 1B–1D):**
   - Every analytic integral value ($\mathcal{R}_{s/t}^{\rm SR}, T_{\rm reh}^{\min,\rm SR}, N_{\rm kin}^{\max,\rm SR}, n_s^{\max,\rm SR}$) is explicitly labeled as a **slow-roll sharp-transition estimate** (including Theorem 4's Table 4 stiff S+T envelope).
   - For every UV-finite smooth-transition benchmark, we also tabulate $H_{\rm kin,c}, \kappa_s, \kappa_t$, and the **full mode-integrated recomputed** $\mathcal{R}_{s/t}^{\rm QFT}$, $\log_{10}T_{\rm reh}^{\min,\rm QFT}$, $N_{\rm kin}^{\max,\rm QFT}$ (plus true smooth $\Delta N_{\rm reh}^{\rm true,\max} = N_{\rm kin}^{\max,\rm QFT} + \frac{1}{3}\ln H_{\rm kin,c}$), $N_*^{\max,\rm QFT}$ (including smooth horizon shift $-\frac{1}{3}\ln H_{\rm kin,c}$), $n_s^{\max,\rm QFT}$, $r^{\rm QFT}$, and CMB $z$-scores:
     - *$\tanh$ $\alpha \in [0.1, 7/3]$:* $\kappa_s = 0.983\text{--}3.920$, $\kappa_t = 0.509\text{--}1.427$, $\mathcal{R}_{s/t} = 11.1\text{--}55.6$ (SR) vs $21.5\text{--}152.8$ (QFT), $\log_{10}T_{\rm reh}^{\min} = 7.36\text{--}7.60$ (SR) vs $7.57\text{--}7.81$ (QFT), $N_{\rm kin}^{\max} = 11.79\text{--}11.99$ (SR) vs $11.31\text{--}11.81$ (QFT; $\Delta N_{\rm reh}^{\rm true} = 11.41\text{--}12.22$), $n_s^{\max} = 0.9667\text{--}0.9671$ (SR) vs $0.9665\text{--}0.9669$ (QFT).
     - *Alg-Sigmoid $p = 3$ (`arXiv:2612.31547` Model II, $\phi_0 \in [0.02, 1.00]$):* $\kappa_s = 1.177\text{--}560.0$, $\kappa_t = 0.629\text{--}3.394$, $\log_{10}T_{\rm reh}^{\min} = 7.90\text{--}8.09$ (SR) vs $7.99\text{--}9.98$ (QFT), $n_s^{\max} = 0.9730\text{--}0.9749$ (SR) vs $0.9729\text{--}0.9746$ (QFT). **Updated Table 1 audit:** slow-roll sharp-transition excludes **3 of 6** Model II rows, whereas converged mode integration excludes **4 of 6** rows—adding $(\phi_0 = 0.02, T_{\rm reh} = 10^9\,\mathrm{GeV})$ where $\kappa_s = 560.0$ lifts $\Delta N_{\rm eff}^{\rm QFT} = 2.5950 > 0.13095$ (perturbative at exit with $\Omega_s(\mathrm{end}) = 3.79 \times 10^{-9}$), while $(\phi_0 = 1.00, 10^8\,\mathrm{GeV})$ remains marginally viable at $\Delta N_{\rm eff}^{\rm QFT} = 0.1273 < 0.13095$ (replacing the unverified "before the $\sim 2\times$ QFT enhancement" remark, since $\kappa_s = 1.177$ at $\phi_0 = 1.00$).
     - *NMC Exp ($f_0 \le 0.3\,M_{\rm Pl}$, `arXiv:2608.05079`):* $\kappa_s = 2.324\text{--}3.637$, $\log_{10}T_{\rm reh}^{\min} = 7.75\text{--}7.77$ (SR) vs $8.02\text{--}8.18$ (QFT), $n_s^{\max} = 0.9681$ (SR) vs $0.9679$ (QFT). **Additional rigor fix:** removed $f_0 = 1.0, 1.3\,M_{\rm Pl}$ from Table 1's kination table after proving via direct ODE integration (`verify.py` Module 3B) that $f_0 \in (\sqrt{2/3}, \sqrt{2})$ exits into non-kination power-law deceleration ($w_\phi \to +1/3, -0.211$), not $w = 1$ kination.
     - *Holst Quasi-Pole (`arXiv:2603.15776`, $\delta_\beta = 70, \phi_p = 5.1, 10.4\,M_{\rm Pl}$):* Replaced the oscillating Starobinsky proxy with direct integration of `2603.15776` Eqs. (5) & (7), yielding $\mathcal{R}_{s/t}^{\rm SR} = 15.5$, $\kappa_s = 1.460, 1.424$, $\kappa_t = 0.691, 0.673$, $\mathcal{R}_{s/t}^{\rm QFT} = 32.8$, $\log_{10}T_{\rm reh}^{\min} = 7.61\text{--}7.62$ (SR) vs $7.72\text{--}7.73$ (QFT), $n_s^{\max} = 0.9679$ (SR) vs $0.9677$ (QFT).
     - *Palatini $F(R,X)$ Peebles–Vilenkin (`arXiv:2503.21610`):* Identified that piecewise $k = 2$ has a $C^1$-but-not-$C^2$ curvature discontinuity $\Delta V''(0) \neq 0$ producing a flat UV spectrum $k^4|\beta_k|^2 \approx \mathrm{const}$ (`verify.py` Module 1A(iii); reported as SR sharp-transition baseline with UV-cutoff caveat), whereas $C^3$-smooth $k = 4$ and $C^7$-smooth $k = 8$ are strictly UV-finite ($\kappa_s = 0.960\text{--}32.36$ for $k = 4, \phi_s \in [0.3, 6.0]$; $\kappa_s = 7.912$ for $k = 8, \phi_s = 1.0$). Updated Palatini $k = q = 4$ viable reheating corridors in Table 2 to report both QFT (`[8.71, 14.50]`, `[8.22, 14.50]`, `[7.89, 14.33]`, `[7.50, 14.17]`, width 5.79–6.66 decades) and SR (`[7.57, 14.50]`, `[7.72, 14.50]`, `[7.74, 14.33]`, `[7.53, 14.17]`, overall range `[7.53–7.74, 14.17–14.50]`, width 6.59–6.93 decades), confirming $\log_{10}T_{\rm reh} = 9.00$ remains viable across all four $\phi_s$ ($\Delta N_{\rm eff}^{\rm QFT} = 1.39 \times 10^{-3}\text{--}5.43 \times 10^{-2} < 0.13095$).

---

## Summary of Retained Revision Round 1 Changes

All three Revision Round 1 requests remain fully implemented and verified in `SOLUTION.md` and `verify.py`:
1. **Theorem 2 (`arXiv:2612.31547`):** Universal smooth-connection obstruction and $10^{-16}\,M_{\rm Pl}$ fine-tuning claim withdrawn; 2A restricted strictly to `2612.31547`'s Eq. (12)–(13) global-slope prescription (noting $\tilde{G}_S > 0$ does not bound $g'/g$ where $u \ll 1$; shortfalls $219.3\text{--}220.8$ SR / $219.3\text{--}228.8$ QFT); 2B restricted to pre-freeze-out entry into Eq. (14)'s $k = -1$ attractor; 2C/2D verifies the smooth $C^\infty$ strictly log-concave $\exp(-1/x)$ post-freeze-out bump switch ($\min\tilde{G}_S = 0.5095, \min\tilde{F}_S = 0.8769, w_0 = -0.9238, k_0 = -1.0000$, $\mathcal{O}(0.01\,M_{\rm Pl})$ placement).
2. **Closing synthesis & Palatini $k = q = 4$ late-time audit:** Unbroken inflation-exit $\to$ BBN $\to$ CMB $\to$ $z = 0$ ODEs and profiled DESI DR2 + compressed CMB fits confirm $\phi_F^{\rm crit} = 3.9621\,M_{\rm Pl}$ (within $1.2\%$ of `2503.21610` Table 1's $4.01\,M_{\rm Pl}$), exclude prompt/instant reheating ($\Delta\chi^2 = +17.65\text{ to }+59.70$), and establish 5.79–6.66-decade (QFT) viable non-gravitational reheating corridors.
3. **Literature attributions:** Title and Theorem 1 framed as a model-by-model application and refinement of Eröncel et al. (`arXiv:2501.17226`, Eqs. 28, 32–33, 43); Theorem 3A credits Geng et al. (`arXiv:1705.01329`, JCAP 06 (2017) 011) for $V_0 e^{-\lambda\phi^n}$ and its massive-neutrino late-time trapping coupling ($\beta \ge 1272.3$ to $1.1 \times 10^5$).

---

## GitHub Issue & README.md Synchronization

**Audit finding on live Issue #11493 and pinned `PC-000111/README.md`:**
- The live GitHub Issue #11493 title (*"Kination dark radiation from scalars exceeds tensor contribution by 10.6-182.8x..."*), `Which open part`, and `Earlier submissions` blocks still contain stale pre-Revision-1 text (and truncated mid-sentence in the original posting).
- The pinned `PC-000111/README.md` (commit `8dde17012caa795e9907b72f9722a1b3fca47a7e`, 74,844 bytes) is still the original pre-Revision-1 write-up (containing both the withdrawn Theorem 2 $10^{-16}\,M_{\rm Pl}$ fine-tuning claim and the withdrawn slow-roll "strict conservative lower bound" claim).

**Required synchronization actions when publishing Revision Round 2:**
1. **Replace `PC-000111/README.md` verbatim with `submission/SOLUTION.md`.**
2. **Update Issue #11493 title and body sections using the ready-to-paste blocks below** (each copied verbatim from `submission/SOLUTION.md` and strictly within GitHub issue length caps so zero truncation occurs: `Result` = 3,193 <= 3,200 chars; `Which open part` = 1,345 <= 1,350 chars; `Earlier submissions + Comparison` = 2,256 <= 2,300 chars):

### Revised Issue Title
```
[PC-111] Solution: Model-by-Model Quintessential-Inflation Application of the Eröncel et al. Scalar Kination Bound (Slow-Roll and Mode-Integrated) and Late-Time Dynamical Audits
```

### Claim
```
partial result
```

### Which open part does this address?
```markdown
PC-000111 asks whether primordial inflation and late-time cosmic acceleration share a common dynamical origin (such as quintessential inflation) or arise independently. We resolve four concrete open sub-problems beyond the 2025–2026 literature and earlier PC-111 issues (#10353, #10952):

1. **Scalar+tensor kination bounds (slow-roll & mode-integrated) and Palatini $F(R,X)$ validation:** Applying `2501.17226` across five QI classes with converged Bunch–Davies mode-integration corrections ($\kappa_s\lessgtr 1$) and recomputed bounds, auditing `2612.31547` Table 1, and completing unbroken inflation-to-$z=0$ validation of Palatini $k=q=4$ (`2503.21610`).
2. **Early-to-late matching in luminal KGB (`2612.31547`):** Separating obstructed pre-freeze-out attractor entry from the viable $C^\infty$ post-freeze-out $\exp(-1/x)$ switch ($\mathcal{O}(0.01\,M_{\rm Pl})$ placement).
3. **End-to-end viability of EGB (`2604.14659`) and NMC (`2608.05079`) QI** against late-time acceleration, graceful exit, kination, and DESI DR2+CMB.
4. **Unbroken tracker dynamics of Mishra–Sahni plateaus (`2402.04316`)**, resolving #10353 Referee Comment #1 and mapping the phase-immune small-$N$ corridor.

*Still open:* MCMC of frozen-thawing $C^\infty$-switched KGB; neutrino-coupled EGB; multi-field/DHOST QI; and the UV origin of the $10^{-120}$ hierarchy.
```

### Earlier submissions this builds on
```markdown
Earlier issues: #10353, #10952.

- **Eröncel et al. (`2501.17226`, PRL 135, 101002) & Dimopoulos et al. (`2603.15776`):** `2501.17226` derived the $r$-independent scalar kination bound (Eqs. 28, 32–33) and Eq. (43)'s $\Delta N_{\rm eff,t}/\Delta N_{\rm eff,s}\simeq 0.5\,\epsilon(k_{\rm KD})n_s/(1+n_t)$ (RD tensor prefactor $1/24$). Theorem 1 applies their formalism across five QI classes on a unified Bessel $J_0$ footing ($1/(6\pi)$), gives both slow-roll sharp-transition estimates and converged Bunch–Davies mode-integrated bounds ($\kappa_s\in[0.96,560.0]$, showing why broad transitions yield $\kappa_s<1$), updates limits to `ACT DR6`/`CMB-SPA`, and directly integrates `2603.15776`'s smooth Holst quasi-pole action ($\kappa_s=1.42\text{--}1.46$).
- **Dimopoulos et al. (`2503.21610`, EPJP 140, 1109):** Theorem 1C confirms $\phi_F^{\min}=4.01\,M_{\rm Pl}$ to $1.2\%$ ($\phi_F^{\rm crit}=3.962$) via DESI DR2+CMB, flags the $C^1$ UV jump at $k=2$, and establishes 5.8–6.7-decade (QFT) non-gravitational reheating corridors for $k=q=4$ without heavy-particle decay.
- **Ponomarenko (`2612.31547`):** Beyond `2612.31547`'s GW-only check, scalar kination dark radiation excludes 3/6 (SR) and **4/6 (QFT)** Model II Table 1 rows; Theorem 2 blocks Eq. (12)–(13) global-slope matching and pre-freeze-out entry into Eq. (14)'s $k=-1$ attractor while verifying a $C^\infty$ post-freeze-out $\exp(-1/x)$ switch ($\mathcal{O}(0.01\,M_{\rm Pl})$ placement).
- **Geng et al. (`1705.01329`), Yogesh et al. (`2604.14659`), Park et al. (`2608.05079`), Mishra & Sahni (`2402.04316`):** Theorem 3A reduces uncoupled EGB to Geng et al.'s scaling regime ($\lambda_{\rm eff}\ge 2.515,w_0\ge+0.011$); Theorem 3B invalidates all 16 Table 1 rows of `2608.05079` ($f_0>\sqrt{2}$), flags non-kination deceleration on $(\sqrt{2/3},\sqrt{2})$, and shows worsened DESI $\chi^2$; Theorem 4 supplies the unbroken tracker dynamics and $N_{\rm crit}(n)$ for `2402.04316`.
- **Earlier PC-111 issues (#10353, #10952, #11493):** Resolves #10353 Referee Comment #1; extends accepted #10952 (GW-only) to scalar kination, KGB, EGB/NMC/Palatini, and unbroken plateaus; addresses #11493 Revision 2 by withdrawing the slow-roll lower-bound claim and providing full mode-integrated bounds.
```

### Result
```markdown
We apply Eröncel et al. (`2501.17226`) model-by-model—giving **slow-roll sharp-transition estimates and converged Bunch–Davies mode-integrated bounds**—and audit canonical, KGB, EGB, NMC, Holst, Palatini $F(R,X)$, and plateau quintessential-inflation (QI) models against `ACT DR6`, `CMB-SPA`, `BK18`, and `DESI DR2`+CMB.

1. **Theorem 1 (Slow-Roll Estimates, Mode-Integrated Corrections & Palatini $k=q=4$).** On a unified Bessel $J_0$ footing ($\mathcal{R}_{s/t}^{\rm SR}=\frac{3}{2}I_s/I_t$, refining `2501.17226` $1/24\to 1/(6\pi)$; Eqs. 28, 32–33, 43), slow-roll sharp-transition estimates give $\mathcal{R}_{s/t}^{\rm SR}\in[10.0,241.2]$ ($N_k\sim 1$–$3$ peak, $\epsilon_H\ll 1$). **Slow-roll sharp-transition is NOT a universal lower bound:** mode integration gives $\kappa_s\equiv\Omega_s^{\rm QFT}/\Omega_s^{\rm SR,sharp}=H_{\rm kin,c}^{-1/3}\kappa_s^{\rm mode}\in[0.96,560.0]$ across UV-finite benchmarks, dropping below $1$ at $\tanh\ \alpha=7/3$ ($0.980$–$0.983$), $\tanh\ \alpha=4$ ($0.762$–$0.764$), and Palatini $k=4,\phi_s=6$ ($0.960$) when delay $H_{\rm kin,c}^{-1/3}<1$ dominates. Under `CMB-SPA` ($\Delta N_{\rm eff}<0.13095$) and `P-ACT-LB-D-He` ($<0.13738$), SR / QFT bounds (QFT $n_s$ caps; SR within $+0.0007$) are:
   - *$\tanh$ $\alpha\in[0.1,7/3]$:* $\mathcal{R}_{s/t}=11.1$–$55.6$ / $21.5$–$152.8$; $\log_{10}T_{\rm reh}^{\min}=7.36$–$7.60$ / $7.57$–$7.81$; $N_{\rm kin}^{\max}=11.79$–$11.99$ / $11.31$–$11.81$; $n_s\le 0.9665$–$0.9669$ ($-2.16$ to $-2.31\sigma$ vs `P-ACT-LB`).
   - *Alg-Sigmoid (`2612.31547`, $\phi_0\in[0.02,1]$):* excludes 3/6 (SR) and **4/6 (QFT, $\kappa_s=1.18$–$560.0$)** Table 1 rows (adding $\phi_0=0.02,10^9$ GeV, $\Delta N_{\rm eff}^{\rm QFT}=2.60$); $\log_{10}T_{\rm reh}^{\min}=7.90$–$8.09$ / $7.99$–$9.98$; $n_s\le 0.9729$–$0.9746$.
   - *NMC ($f_0\le 0.3$) & Holst (`2603.15776`):* $\kappa_s=1.42$–$3.64$; $\log_{10}T_{\rm reh}^{\min}=7.61$–$7.77$ / $7.72$–$8.18$; $n_s\le 0.9677$–$0.9679$.
   - *Palatini $k=q=4$ (`2503.21610`, $\phi_s\in[0.3,6]$):* UV-finite ($C^3$; $k=2$ has a $C^1$ UV jump); unbroken ODEs+DESI+CMB give $\phi_F\ge 3.962$ and $\log_{10}T_{\rm reh}\in[7.50\text{–}8.71,14.17\text{–}14.50]$ (QFT; $[7.53\text{–}7.74,14.17\text{–}14.50]$ SR), $\Delta\chi^2=+0.01$–$+4.00$ vs $\Lambda$CDM (trailing CPL by $\ge+8.83$).
2. **Theorem 2 (KGB `2612.31547`).** $\tilde{G}_S>0$ allows arbitrary $g'/g$ for $u\ll 1$; Eq. (12)–(13) shortfalls ($219$–$229$ e-folds) and pre-freeze-out barrier ($w_\phi=1/5$) block Eq. (14)'s $k=-1$ attractor, **while a $C^\infty$ post-freeze-out $\exp(-1/x)$ switch stays stable to $z=0$** ($\min\tilde{G}_S=0.51,\min\tilde{F}_S=0.88,w_0=-0.92$, $\mathcal{O}(0.01)$ tuning).
3. **Theorems 3–4 (EGB, NMC & Plateaus).** Uncoupled EGB (`2604.14659`) reduces to Geng et al. (`1705.01329`) scaling ($\lambda_{\rm eff}\ge 2.515,w_0\ge+0.011$). NMC (`2608.05079`) lacks exit ($f_0>\sqrt{2}$; 16 Table 1 rows invalid) and kination on $(\sqrt{2/3},\sqrt{2})$, worsening DESI $\chi^2$ ($+0.60$–$+1.74$). Mishra–Sahni plateaus (`2402.04316`) hit a steep-wall tracker ($n_{\rm worst}=3,\Delta\chi^2=+46$–$+165$ at $N\ge 3$), leaving a phase-immune corridor ($n=1,N\le 0.79,\Delta\chi^2_{\rm tr}\le+0.41$).
```
