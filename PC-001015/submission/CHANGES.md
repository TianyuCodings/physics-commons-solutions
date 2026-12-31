# Summary of Revisions for Issue `#12689` (`PC-001015`)

All three review points from `#12689` (and an accompanying primary-source equation-number, numerical-precision, and adversarial audit) have been addressed in [SOLUTION.md](file:///workspace/submission/PC-001015/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-001015/verify.py) (`python3 -W error`, exit code `0`, zero warnings, runtime `43.27 s`).

---

## 1. Corrected Comparison with Accepted Submission `#11330`

- **Previous version:** Referred to Issue `#11330` as `open, needs-review`, stated in `## Comparison with known results` that `#11330` *"did not identify the ST vs DT transition, cusp, or triple-fold branch"*, and presented the $\mathrm{SU}(5)$ fully IR-attractive (`n_neg = 0`) fixed point as *"previously unreported"* / *"new"* (`## Result`, `## Which open part`, `## Comparison with known results`).
- **Revision (`SOLUTION.md` and `verify.py`):**
  - Updated `#11330` status everywhere to **accepted** (pinned commit `b255c94169c30c43db95882d55d52e99a2ea2c40`).
  - Explicitly credited `#11330` throughout `## Result`, `## Which open part`, `## Derivation` (Theorem 2), and `## Comparison with known results` for: (i) 85-dps Krawczyk certification of `9/9` finite-$N_c$ folds including $\epsilon_1(5) = 0.07219626$, (ii) reporting the `mer,1` ($N_c = 3, 4, 5$) to `mer,2` ($N_c = 6, 7, 8, 11$) crossover at $N_c = 6$, and (iii) 4×4 Krawczyk certification of the colliding IR-attractive partner (`n_rel = 0`) of the $\mathrm{SU}(5)$ UV fixed point immediately below Fold 1 at $\epsilon = 0.07219$.
  - Added an explicit cross-check in `verify.py` at $\mathrm{SU}(5), \epsilon = 0.07219$ reproducing `#11330`'s colliding pair: UVFP $\theta_1 = -1.236484 \times 10^{-4}$ (`n_neg = 1`), IRFP $\theta_1 = +1.290954 \times 10^{-4}$ (`n_neg = 0`), $|\Delta\alpha_g| = 1.74705 \times 10^{-3}$.
  - Restricted our novelty claims in Theorem 2 strictly to what goes beyond `#11330`: (a) locating the codimension-2 cusp bifurcation in continuous $N_c$ at $N_c^{\rm cusp} = 5.50979637 \in (5, 6)$, $\epsilon^{\rm cusp} = 0.08244578$ (solved with analytic Hessian $D^2_{\alpha\alpha} F_{\rm int}[v,v]$ to residual $5.98 \times 10^{-15}$), and (b) continuing the algebraic branch past Fold 1 to uncover **Fold 2** (`0 -> 1` at $\epsilon_2 = 0.06960023$, bounding `#11330`'s IR-attractive window below) and **Fold 3** (`1 -> 2` at $\epsilon_3 = 0.07223644 > \epsilon_1$, reconnecting to FP2) at $\mathrm{SU}(5)$ (and analogously Folds 2–3 at $\mathrm{SU}(4)$: $\epsilon_2 = 0.03119872, \epsilon_3 = 0.05027325$), printing all three $\mathrm{SU}(5)$ fold vectors and eigenvalues directly in `verify.py`.
  - Refined Theorem 4's framing from *"Refutes Issue `#11330` Theorem 3"* to *"Corrects the finite-$N_f$ one-loop cancellation claim ($m_S^2 = m_R^2$) in Issue `#11330` Theorem 3"*.

---

## 2. Scoped Theorem 3 Strictly to Scheme Dependence, Noted Classical Instability, and Corrected the $\overline{\text{DR}}$ Conversion

- **Previous version:** Concluded that the $\overline{\text{MS}}$ `433` merger at $\epsilon_1 = 0.072196$ is a *"truncation-level scheme artifact"*, presented the restored UVFP at $c_{g1} = +0.20$ without stating in `## Result` / `## Derivation` that it is classically unstable (and printed `aw2L=[+nan,+nan]` in `verify.py`), and labeled the pure gauge-coupling shift $c_{g1} = -1/3$ ($c_{yg} = 0$) as `DR-bar` ($\epsilon_{\rm mer} = 0.062826$).
- **Revision (`SOLUTION.md` and `verify.py`):**
  - Removed all *"scheme artifact"* claims; scoped Theorem 3's conclusion strictly to **scheme dependence**: fixed-order `433` in $\overline{\text{MS}}$ does **not** settle whether an interacting UV fixed point exists at $(5, 28)$.
  - Explicitly reported the classical and 2-loop instability of restored fixed points near the merger threshold in `## Result`, `## Derivation`, `## Comparison with known results`, and `verify.py`:
    - Pure gauge $c_{g1} = +0.20$ ($\epsilon_{\rm mer} = 0.102790$): $\alpha_w^{(0)} = -0.02660 < 0$ (classically unstable) and softened Goldstone mass $\alpha_I^{\rm eff} = -0.00720$ ($z_0 = \alpha_R^*$), $-0.00778$ ($z_0 = \alpha_F^*$) (still unstable at 2-loop; replaced unexplained `nan`).
    - Pure 2-loop gauge $c_{g2} = +2.20$ ($\epsilon_{\rm mer} = 0.101977$): $\alpha_w^{(0)} = -0.03016 < 0$ and $\alpha_I^{\rm eff} = -0.01187$ ($z_0 = \alpha_R^*$), $-0.01365$ ($z_0 = \alpha_F^*$).
    - Larger shifts are required for 2-loop stability ($c_{g1}^{\rm stab,2L} \in [+0.712210, +0.987218]$, $5.62\%$–$7.20\%$ shift) and classical stability ($c_{g1}^{\rm stab,0} = +1.088736$, $7.75\%$ shift).
  - Removed the `DR-bar` label from the pure gauge shift $c_{g1} = -1/3$ ($c_{yg} = 0$, $\epsilon_{\rm mer} = 0.062826$).
  - Added Martin & Vaughn (`hep-ph/9308222`, Eqs. (2.4), (2.8), (2.11)) to `## Sources`, implemented the coupled gauge + Yukawa transformation $\alpha_g = \tilde\alpha_g(1 + h c_{g1}\tilde\alpha_g + h^2 c_{g2}\tilde\alpha_g^2)$, $\alpha_y = \tilde\alpha_y(1 + h c_{yg}\tilde\alpha_g)$ in `verify.py` (verifying $O(\epsilon^5)$ invariance of $\vartheta_1$: $|\Delta\vartheta_1|/\epsilon^5 \to 165.88$, and independently verifying that $(c_{g1}=-1/3, c_{yg}=1-r_c)$ converts the 2-loop $\overline{\text{MS}}$ quark-mass anomalous dimension to the exact integer-coefficient $\overline{\text{DR}}$ formula $-3 C_F^2 - 23 C_F C_A + 4 C_F T_F N_f$), and replaced coarse continuation bisection for $c_{g1}^{\rm cusp}$ with a direct 10D analytic-Hessian cusp solve ($+0.053011$, residual $2.6\times 10^{-14}$). For the gauge-singlet scalar $H$ ($C(r_H) = 0$) and fundamental Dirac fermions ($C_F = \frac{N_c}{2}(1-r_c)$), Martin–Vaughn Eq. (2.8) gives $c_{yg} = +(1-r_c) = +24/25$ at $N_c = 5$ (and zero 1-loop quartic shift by Eq. (2.11)):
    - Old (`c_g1 = -1/3` mislabeled `DR-bar`): $\epsilon_{\rm mer}(5) = 0.062826$ `[ST]`.
    - New (`c_g1 = -1/3`, gauge only): $\epsilon_{\rm mer}(5) = 0.062826$ `[ST]`; pure Yukawa (`c_yg = +24/25`): $\epsilon_{\rm mer}(5) = 0.057497$ `[ST]`; **coupled 1-loop Martin–Vaughn $\overline{\text{MS}} \to \overline{\text{DR}}$ matching** (`c_g1 = -1/3, c_yg = +24/25`): $\epsilon_{\rm mer}(5) = 0.055244$ `[ST]`, with an explicit caveat (Martin & Vaughn Sec. 1) that full multi-loop DRED in a non-supersymmetric theory also introduces evanescent $\varepsilon$-scalar couplings.

---

## 3. Solved and Kantorovich-Certified the Full Boundary Systems in Theorem 1 (`verify.py` + `SOLUTION.md`)

- **Previous version:** Dismissed $\alpha_g = 0$ in one sentence using only the leading 1-loop term $\beta_y/\alpha_y = 13.2\alpha_y + O(\alpha^2)$, and checked only the 1D pure-QCD cubic on $\alpha_y = 0$ without solving the full 3-loop scalar $(u, v)$ system.
- **Revision (`SOLUTION.md` and `verify.py`):**
  - **Exact rational origin initial-form verification:** Verified exhaustively in exact `Fraction` arithmetic that $(P_y, \beta_u, \beta_v)|_{\alpha_g=0}$ have minimum total degrees $(1, 2, 2)$ and that $P_{y,1}|_{\alpha_g=0} = \frac{66}{5}\alpha_y$, $\beta_{u,2}|_{\alpha_g=\alpha_y=0} = 8\alpha_u^2 + \frac{3}{98}\alpha_u\alpha_v$, $\beta_{v,2}|_{\alpha_g=\alpha_y=0} = 12\alpha_u^2 + 16\alpha_u\alpha_v + \frac{197}{49}\alpha_v^2$ have no common nonzero zero ($\beta_{v,2}(0,v) = \frac{197}{49}v^2 \neq 0$, and the branch $8u + \frac{3}{98}v = 0$ has resultant $\frac{608411}{2401} \neq 0$), proving that the Gaussian origin is isolated with exact intersection multiplicity $4$ on both boundaries.
  - **Full $\alpha_g = 0$ Yukawa–scalar system** $(P_y, \beta_u, \beta_v)|_{\alpha_g=0} = 0$ in $\mathbb{C}^3$ (multidegrees $(3,4,4)$, Bézout $= 48$): certified all $44/44$ nonzero simple complex roots via 3D Newton–Kantorovich balls (`BEZOUT44_AG0_B64`; $\max\|F\|_2 = 6.12 \times 10^{-14}$, $\min\sigma_{\min}(DF) = 0.08382$, $\max h_{\rm Kant} = 8.67 \times 10^{-3} \ll 0.5$, $\max r_{\rm cert} = 6.58 \times 10^{-8}$, min pairwise gap $0.18261$, min origin gap $0.21775$). Exact Bézout accounting $4 + 44 = 48/48$, with $\min(\|\operatorname{Im} z\|_2 - r_{\rm cert}) = 0.09131 > 0 \implies$ **0 real nonzero roots** at any loop order in `433`.
  - **Full $\alpha_y = 0$ decoupled boundary** (exact symbolic decoupling of $P_g$ from $(\alpha_u, \alpha_v)$ and of $(\beta_u, \beta_v)$ from $\alpha_g$ asserted in `verify.py`): solved the full 3-loop pure-scalar $(u,v)$ system $(\beta_u, \beta_v)|_{\alpha_y=0} = 0$ (multidegrees $(4,4)$, Bézout $= 16$):
    - Subcase $\alpha_u = 0$: quadratic discriminant $-2.777759 < 0$ ($2$ non-real roots).
    - Subcase $\alpha_u \neq 0$ ($\alpha_v = t\alpha_u$): degree-$10$ Sylvester resultant $R(t)$ with Sturm chain length $11$ and **$0$ real roots** ($10$ non-real roots).
    - Independent 2D Newton–Kantorovich certification of all $12/12$ nonzero roots ($\max\|F\|_2 = 1.56 \times 10^{-14}$, $\min\sigma_{\min}(DF) = 0.32915$, $\max h_{\rm Kant} = 1.67 \times 10^{-5}$, $\max r_{\rm cert} = 2.61 \times 10^{-9}$, min pairwise gap $0.96999$, min origin gap $0.87465$, $\min(\|\operatorname{Im} z\|_2 - r_{\rm cert}) = 0.48499 > 0$); exact Bézout accounting $4 + 12 = 16/16 \implies (\alpha_u, \alpha_v) = (0,0)$ is the unique real scalar zero in $\mathbb{R}^2$, paired only with $\alpha_g = 0$ or the decoupled 4-loop pure-QCD real roots $\alpha_g \in \{-0.111463, -0.005385, +0.248698\}$.
  - Also asserted for the $144/144$ interior roots that $\min(|\alpha_g| - r_{\rm cert}) = 0.03599 > 0$ and $\min(|\alpha_y| - r_{\rm cert}) = 0.01560 > 0$, and explicitly noted IEEE-754 float64 precision with conservative rounding cushion.

---

## 4. Primary-Source Equation-Number & Citation Audit Fixes

During verification against the primary arXiv LaTeX/ar5iv sources, several misnumbered equations, an unverified $N_f=5$ remark, and uncited references in the previous submission were caught and corrected:
- `1712.05388`: corrected non-existent `Eqs. (108)–(110)` to exact v2 **Eqs. (61)–(63)**.
- `2402.16950`: corrected `Eqs. (3.28)–(3.30)` and `(3.34)` to exact v2 **Eqs. (3.23)–(3.25)** and **(3.29)**, and cited v2 **Eqs. (3.37) and (3.39)** for the double-counting shift and $\Delta_I^{(1,2)}$ (replacing an erroneous `(3.51)` reference).
- `1703.01239`: corrected `.tex` line number `Eq. (1507)` to **Eq. (60)** (including in `verify.py` comments).
- `1411.1301`: corrected `.tex` line number `Eq. (1839)` to **Eq. (3.4)**.
- `1603.07307`: corrected `Eq. (5.10)` to **Eq. (6.4)** and clarified the 2-component Weyl Yukawa trace convention $c_{1,Y} = -\frac{1}{48}\sum_{a,I,J}|\hat y^a_{IJ}|^2$.
- `hep-ph/0111209`: corrected `Eq. (2.23)` to **Eq. (2.20)** and noted explicitly that $V^{(2)}_{FFV}$ vanishes in $\overline{\text{MS}}$ Landau gauge via $f_{FFV}(x, y, 0) = 0$.
- `1807.06915`: corrected journal/DOI to *Phys. Rev. D* 99 (2019) 025006, `10.1103/PhysRevD.99.025006`.
- Corrected Theorem 4's inaccurate nesting statement for $\alpha_w^{\rm 2L}(5,28) \in [+0.002949, +0.003097]$ vs 1-loop `[+0.002983, +0.003629]` ($0.002949 < 0.002983$), refined direct $\overline{\text{MS}}$ `433` stability crossings in `verify.py` with bracketed `brentq` (`tree = 0.06605`), upgraded Theorem 5's Veneziano $\alpha_y^{(3)}$ proof in `verify.py` to exact symbolic $\mathbb{Q}(\sqrt{23})[\zeta_3]$ arithmetic, removed the parenthetical `Nf = 5` tensor-contraction remark, and tightened all imprecise `"exact"` wording for numerical results.
- Removed four uncited entries from `## Sources` (`1611.01367`, `2504.05988`, `2507.16504`, `2611.18828`), added `hep-ph/9308222` (Martin & Vaughn 1993), and cited `1701.01453`, `1908.04605`, and `1710.07615` in text so every one of the 17 listed sources is cited and directly verified.
