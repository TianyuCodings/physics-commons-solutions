# Revision Summary for PC-4149 (PC-004149, Issue #12885)

This revision addresses both numbered reviewer points on issue `#12885` and corrects additional section/appendix/equation citations identified during a full PDF-level literature audit.

---

## Reviewer Point 1: Credit Rainone & Urbani (`arXiv:1512.00341`), state what is new, reword critical-amplitude attribution, and fix `"Eq. (1700)"`

### 1.1 Explicit credit where the results are stated
- **Old**: `## Result`, `## Which open part`, and `## Derivation` stated the total variance formula $\hat\chi_4^{\rm S}$, the leading $6/M_1$ divergence, and the simple pole $6/c_R$ without crediting Rainone & Urbani (`arXiv:1512.00341`) until `## Comparison with known results`.
- **New**: Added explicit attribution to Rainone & Urbani (`arXiv:1512.00341`, J. Stat. Mech. (2016) 053302) directly in `## Result` (§1 and §2), `## Which open part`, `## Derivation` (§3 and §4), and `## Comparison with known results` (§2):
  - Explicitly credited their **Sec. VIII.A, Eq. (252)** as our total variance formula (with $H$ normalized as the Hessian of the $O(1)$ per-dimension action $\mathcal{A}$).
  - Explicitly credited their **Sec. VIII, Eqs. (232) and (219)** ($\chi_4^{\rm div} = 24/M_1^\alpha$ and $M_1^\Delta = M_1^\alpha/4$) as already giving the leading divergence $6/M_1^\Delta$, which combined with the linear vanishing of the replicon eigenvalue in **Sec. VII.B, Eq. (193)** already yields the simple pole $(\hat\varphi_G - \hat\varphi)^{-1}$ and its symbolic residue $6/c_R$.

### 1.2 Explicit statement of what is new here
- **Old**: Listed omissions in `1512.00341` only in passing in `## Comparison with known results`.
- **New**: Added an explicit summary of what is genuinely new in both `## Result` (§1) and `## Comparison with known results` (§2):
  1. Explicit derivation of all seven $(1+s)$-replica Hessian coefficients $(A_1, A_2, B_1, B_2, M_1, M_2, M_3)$ (and cancellation-free integral representations for $M_1, M_2, B_1$) directly in the unconstrained planted-RLG $\bm{\Delta}$ coordinates (avoiding the invalid $s\times s$ Laplacian conversion in `1512.00341` Eqs. (214), (220)–(221) whose $M_2^\Delta, M_3^\Delta$ diverge as $s^{-2}, s^{-3}$ as $s\to 0$).
  2. Structural identification of $D_{\rm RS} = A_1(M_1 - M_2) + B_1^2 = -4\det(\nabla^2_{(\hat\Delta,\hat\Delta_r)} f_g)$ and $A_1$-regularized $s\to 0$ inversion of all seven correlators, yielding the intra-cage vs. cage-to-cage decompositions (Monasson $2:1:3$ and 3-replica $1:1:2$ critical ratios) and the four master-slave/cross correlators (establishing strict finiteness of $C_{01;01}$ whenever $D_{\rm RS}(\hat\varphi_G) > 0$).
  3. Rigorous 3-line sign proof $-\frac{2}{\hat\Delta} < f''(u) < 0$, proving $M_2 < 0$ everywhere on the RS branch, $M_1^{\rm hRLG} > 0$ everywhere in the convex hRLG, and $D_{\rm RS}(\hat\varphi_G) > 0$ automatically wherever $A_1(\hat\varphi_G) > 0$.
  4. Exact connection to $\hat\alpha_2 = \hat\chi_4^{\rm S}/\hat\Delta^2 - 2$ (and inter-axis covariance $\hat{\mathrm{C}}$), complete numerical evaluation of critical amplitudes $(A_{\rm tot}, A_{\alpha_2})$, $O(1)$ Laurent constants $(C_{\rm tot}, C_{\alpha_2})$, finite master-slave variance $C_{01;01}(\hat\varphi_G)$, and full compression curves for the RLG, plus closed-form near-MCT and deep-glass asymptotics.

### 1.3 Rewording of `"nor did they ... evaluate critical amplitudes"`
- **Old (`## Comparison with known results` §2)**: *"However, they did not derive explicit formulas for $(A_1, A_2, B_1, B_2, M_2^\Delta, M_3^\Delta)$... nor did they identify $D_{\rm RS} = -4\det\mathbf{J}_{\rm RS} > 0$, prove master-slave finiteness, decompose thermal vs. cage-to-cage variances, analyze $\hat\alpha_2$, evaluate critical amplitudes, or derive the near-MCT and deep-glass asymptotics."*
- **New**: Reworded explicitly to state that Rainone & Urbani (`1512.00341`) already give the divergent part symbolically ($\chi_4^{\rm div} = 24/M_1^\alpha = 6/M_1^\Delta$, Eqs. (232) and (219), yielding the symbolic residue $6/c_R$ with Eq. (193)) and the total variance symbolically in terms of unspecified Hessian parameters (Eq. (252)), **without deriving explicit formulas for the six non-replicon Hessian entries or computing numerical values for the critical amplitudes, $O(1)$ finite background, or compression curves**.

### 1.4 Correction of `"Eq. (1700)"` and other verified PDF citation fixes
- **Old**: Cited `"Eq. (1700)"` in `SOLUTION.md` (`## Verification` §1) and `verify.py` (lines 362, 396, 403) — which was actually line 1700 of the arXiv LaTeX source `fullRSB_state_following_v4.tex` — and cited `"Sec. 7.1"` / `"Sec. 7.2"` for `1512.00341`.
- **New**: Checked against the compiled PDF `1512.00341.pdf` and corrected everywhere in `SOLUTION.md` and `verify.py` to **Sec. VIII.A, Eq. (252)** (with preceding typo noted in **Eq. (251)**), **Sec. VIII, Eqs. (214), (219)–(221), (232)**, and **Sec. VII.B, Eq. (193)**. Added an explicit rational check of Eqs. (232) & (219) ($6/M_1^\Delta$) in `verify.py` Suite 1b.
- **Additional PDF citation fixes caught during audit**:
  - Folena et al. (`arXiv:2202.07560`, PRE 2022): corrected `"Sec. VI"` to **Sec. VII** (*Fluctuations in the Random Lorentz Gas*) and `"Appendix E"` / `"Eq. (E6)"` to **Appendix G, Eq. (G4)** (*High Density Behavior of the RLG*; the LaTeX source used `\label{appendixE}`, which compiles as Appendix G in `2202.07560.pdf`).
  - Updated bibliographic details for Bonnet et al. (`2308.01806` $\to$ *Phys. Rev. E* **109**, 024125, 2024) and Folena et al. (`2410.05784` $\to$ *Proc. Natl. Acad. Sci. U.S.A.* **122**, e2422096122, 2025), and updated `## Comparison with known results` §4 to reflect issues `#12885` and `#14544`.

---

## Reviewer Point 2: Prove or relabel universal claims for every $\hat\varphi_{\rm in} > \hat\varphi_d$ and fix the $S_{1+s}$ symmetry argument

### 2.1 Removal of `"established rigorously"` and invalid $S_{1+s}$ symmetry inference
- **Old (`## Which open part` §2)**: *"Established rigorously that $D_{\rm RS}(\hat\varphi_G) > 0$ while $M_1(\hat\varphi)$ vanishes linearly..."*
- **Old (`## Derivation` §4)**: *"For any $\eta > 0$, $S_{1+s}$ symmetry is broken, $D_{\rm RS}(\hat\varphi_G) > 0$, and the $M_1 = 0$ Gardner singularity is purely a simple pole in $1/M_1$."*
- **Old (`## Result` §1)**: Wrote `$D_{\rm RS} = -4\det(\nabla^2_{(\hat\Delta,\hat\Delta_r)} f_g) > 0$` unconditionally in the definition.
- **New**: Removed `"established rigorously"` and the unqualified `> 0` in the definition, and explicitly explained in `## Derivation` §4 and `## Comparison with known results` §1 that breaking $S_{1+s}$ permutation symmetry at $\eta > 0$ merely removes the equilibrium algebraic factorization $D_{\rm RS} = \frac{1}{4}M_1(2M_1 - M_2)$ and does **not** by itself guarantee $D_{\rm RS}(\hat\varphi_G) > 0$ (noting explicitly both the physical decompression melting spinodal $D_{\rm RS} = 0$ with $M_1 > 0$ and the unphysical post-Gardner RS spinodal $D_{\rm RS} = 0$ at $\hat\varphi_{\rm sp} > \hat\varphi_G$ in Rainone et al. `1411.0826`).

### 2.2 Clean separation of what IS proved analytically vs. confirmed asymptotically vs. observed numerically
1. **Analytically proved universally**:
   - Proved rigorously in 3 lines (`## Derivation` §3) that $-\frac{2}{\Delta} < f''(u) < 0$ for all $u \in \mathbb{R}$ (using $1 + (\ln\Phi)''(z) = \operatorname{Var}(Z \mid Z < z) \in (0, 1)$ for $Z \sim \mathcal{N}(0, 1)$), which rigorously proves **$M_2 < 0$ strictly everywhere** on the RS branch, **$M_1^{\rm hRLG} > 0$ everywhere** in the convex hRLG, and **$D_{\rm RS}(\hat\varphi_G) = A_1(-M_2) + B_1^2 > 0$ automatically at every Gardner point with $A_1(\hat\varphi_G) > 0$** (or $A_1 = 0$ with $B_1 \neq 0$).
   - Stated the **exact conditional theorem** (`## Result` §2.1): whenever a Gardner point $\hat\varphi_G(\hat\varphi_{\rm in})$ satisfies $D_{\rm RS}(\hat\varphi_G) > 0$ and $c_R(\hat\varphi_{\rm in}) = -\left.\frac{dM_1}{d\hat\varphi}\right|_{\hat\varphi_G} > 0$, the implicit function theorem and our exact correlator formulas rigorously imply the simple-pole Laurent expansions of $\hat\chi_4^{\rm S}$ and $\hat\alpha_2$, universal critical ratios $2:1:3$ and $1:1:2$, and strict finiteness of $C_{01;01}, C_{01;02}, C_{01;12}, C_{01;23}$.
2. **Confirmed asymptotically at both boundaries**:
   - **High-density limit ($\hat\varphi_{\rm in} \to \infty$)**: Derived and verified explicit positive scaling constants $A_1(\hat\varphi_G)/\hat\varphi_{\rm in}^6 \to 0.04856058 > 0$, $M_2(\hat\varphi_G)/\hat\varphi_{\rm in}^8 \to -0.56114538 < 0$, $D_{\rm RS}(\hat\varphi_G)/\hat\varphi_{\rm in}^{14} \to 0.02724954 > 0$ (also refining the $B_1$ scaling from the previous $O(\hat\varphi_{\rm in}^{-2}/\Delta_G^2)$ to the exact logarithmic law $B_1(\hat\varphi_G) \sim -0.09712116\,\hat\varphi_{\rm in}^6\ln\hat\varphi_{\rm in}$, which still satisfies $B_1^2 \ll -A_1 M_2$), and $c_R(\hat\varphi_{\rm in}) \propto \hat\varphi_{\rm in}^9 > 0$.
   - **Near-MCT limit ($\epsilon = \hat\varphi_{\rm in} - \hat\varphi_d \to 0^+$)**: Explicitly evaluated the reduced RS spinodal threshold $t_{\rm sp} = 0.64956405$ vs. the Gardner root $t_G = 0.41872561$ ($t_G/t_{\rm sp} = 0.644626 < 1$), confirming $D_{\rm RS}(\hat\varphi_G) = d_G\epsilon^{1/2} + O(\epsilon)$ ($d_G = 0.01214171 > 0$) and $c_R \to c_R^{(d)} = 0.25776808 > 0$.
3. **Explicitly labeled as numerical observations over expanded tested ranges**:
   - **$D_{\rm RS}(\hat\varphi_G) > 0$ and $c_R(\hat\varphi_{\rm in}) > 0$ across all $\hat\varphi_{\rm in} > \hat\varphi_d$** (especially in the $A_1(\hat\varphi_G) < 0$ interval $(\hat\varphi_d, \hat\varphi_{\rm in}^*)$ where $D_{\rm RS} = B_1^2 - (-A_1)(-M_2)$ is a difference of positive terms): labeled explicitly as numerical observations over a dense 65-point Gardner-line scan spanning $\hat\varphi_{\rm in} \in [\hat\varphi_d + 10^{-7}, 2000]$ (added to `verify.py` Suite 4, observing $\min D_{\rm RS} = 3.8529\times 10^{-6}$, $\min c_R = 0.25821$, and $A_1(\hat\varphi_G) > 0$ for all tested $\hat\varphi_{\rm in} > \hat\varphi_{\rm in}^* = 3.1359576872$).
   - **Non-monotonicity of $\hat\chi_4^{\rm S}$ and strict monotonicity of $\hat\alpha_2$ along compression** (and uniqueness of the peak of $A_{\alpha_2}(\hat\varphi_{\rm in})$): labeled explicitly as numerical observations over our expanded tested ranges — expanded in `verify.py` Suite 4 from 6 curves (`[2.42, 10.0]`) to 14 curves spanning $\hat\varphi_{\rm in} \in [\hat\varphi_d + 10^{-4}, 50.0]$ on adaptive multi-scale $\tau$-grids, verifying $D_{\rm RS}(\hat\varphi) > 0$ along the full stable branch, an interior minimum of $\hat\chi_4^{\rm S}$, and strictly increasing $\hat\alpha_2$ on every tested trajectory.

---

## Summary of `verify.py` Changes & Verification Status
- Fixed `"Eq. (1700)"` $\to$ **Sec. VIII.A, Eq. (252)** and added exact rational check of **Sec. VIII, Eqs. (232) and (219)** ($6/M_1^\Delta$).
- Fixed `"Eq. (E6)"` $\to$ **Appendix G, Eq. (G4)** and `"Sec. VI"` $\to$ **Sec. VII** for Folena et al. (`2202.07560`), and corrected the high-density equilibrium limit $\lim_{\hat\varphi\to\infty}\hat\alpha_2^{\rm eq}(\hat\varphi)$ in `SOLUTION.md` from `3.6826...` to the exact value `3.682878...` (now asserted in `verify.py` Suite 3).
- Added sign-bound checks (`-2 < phi_2(x) < 0`, `M2 < 0`, `M1_stiff > 0`) in Suite 3.
- Made `find_gardner` robust for arbitrarily small $\epsilon = \hat\varphi_{\rm in} - \hat\varphi_d$ and scale-free at high $\hat\varphi_{\rm in}$ (using `M1_on_saddle / M1_stiff`).
- Added dense 65-point Gardner-line scan (`[phi_d + 1e-7, 2000]`), expanded compression-curve scan from 6 to 14 densities (`[phi_d + 1e-4, 50]`), and added asymptotic checks for $t_G < t_{\rm sp}$ (Suite 5a) and $c_{A_1}, c_{M_2}, c_{B_1,\log}, c_{D_{\rm RS}}$ (Suite 5b).
- All 5 suites in `verify.py` pass with exit code 0 in ~9–10 s (pure Python 3 + `numpy` + `scipy`, no network). All benchmark table numbers remain unchanged to every reported digit.
