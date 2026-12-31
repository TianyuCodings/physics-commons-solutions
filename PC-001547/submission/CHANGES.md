# Revision Summary for PC-001547 (Revision of Issue #12714)

This document lists each numbered reviewer request from Issue #12714 (`#issuecomment-8184866382`, Dec 29, 2026) and describes exactly how it has been addressed in the revised `SOLUTION.md` and `verify.py`, along with additional citation and verification-script fixes discovered during our audit.

---

## Request 1: Credit Read (`arXiv:2406.13071`) for the core inequality of Theorem 1, withdraw "first proof" / "not in the literature" wording, and state precisely what we add

- **Old text:**
  - `## Result` stated Theorem 1 without crediting Read right at the statement for the core unweighted inequality $C_\rho(x) \le \|\mathbf{v}\|_x^2 \le q_x(\Gamma, \Gamma)$.
  - `## Which open part` claimed *"Neither the published literature nor earlier submission Issue #8801 established a pointwise inequality $C_\rho(x) \le C_4^{\mathrm{inf}}(x \mid q = 0^+)$..."* and `## Comparison with known results` claimed *"Our Theorems 1, 1A, and 1B provide the first rigorous analytical proof of the pointwise bound..."*
  - Also misnumbered the relevant subsection of Read (`arXiv:2406.13071`) as `Sec. 6.3`.
- **New text (`SOLUTION.md`):**
  - Directly at the statement of **Theorem 1** in `## Result`, as well as in `## Which open part`, `## Derivation` (Sec. 2), and `## Comparison with known results`, we explicitly credit the core unweighted-state inequality $0 \le \sup q_{[X]}(\Gamma_1, \Gamma_2) \le \inf q_{[X]}(\Gamma, \Gamma)$ (under the same mixed $p$-spin / $\Sigma$-invariance assumptions as our H1b) to **Read (`arXiv:2406.13071v2`, Sec. VII.C, pp. 58–59, just before Eq. (7.6) in the PDF; numbered Sec. VII.3, just before Eq. (163) in the arXiv HTML)**, noting explicitly that setting $[X] = \{0, x\}$ and averaging over independent $\Gamma_1, \Gamma_2 \sim \kappa_J$ already yields $C_\rho(x) \le \|\mathbf{v}\|_x^2 \le \inf q_x(\Gamma, \Gamma) \le q_x(\Gamma, \Gamma)$.
  - Withdrew **all** `"first proof"` and `"not in the literature"` / `"Neither the published literature..."` wording for that core inequality.
  - Stated precisely what our theorems add beyond Read's inequality:
    1. **Extension to arbitrary reweighted pure-state measures $\nu \ll w_\Gamma$** (barycenters $\overline{\Gamma}_\nu = \int \nu(d\Psi)\,\Psi$, and directly under H1a without mixed $p$-spin perturbations);
    2. **The exact two-term squared-distance (Pythagorean) remainder identity** $q_x(\overline{\Gamma}_\nu, \overline{\Gamma}_\nu) - C_\rho(x) = \mathcal{V}_{\mathrm{meta}}(x) + d_x(\overline{\Gamma}_\nu, \rho_{J,\mathbf{v}})^2$, where $\mathcal{V}_{\mathrm{meta}}(x) = \int_M \kappa_{J,\mathrm{DS}}(d\mathbf{v})\,d_x(\rho_{J,\mathbf{v}}, \rho_J)^2$;
    3. **The conditional step to $C_4^{\mathrm{inf}}(x \mid q = 0^+)$** (and the level-by-level monotonicity chain) via equal-weight $M$-cluster reweightings (Corollary 1A) or power-tilted Ruelle Probability Cascades (Theorem 1B).

---

## Request 2: State headline exponent bound as conditional and for $C_4^{\mathrm{inf}}$, remove "unconditional" and "one-sided violation", and correct the Corollary 1A example

- **Old text:**
  - `## Result` stated the exponent bound directly as $\zeta \le D - \theta(0)$ (mixing the infinite-volume $C_4^{\mathrm{inf}}$ exponent with the problem's finite-volume-conditioned $C_4(r \mid q=0)$ exponent $\theta(0)$ whose identification was listed as open).
  - `## Which open part` was titled *"Unconditional one-sided lattice inequality..."* and claimed to *"prove that any violation of Read's scaling relation must be one-sided ($\zeta < D - \theta(0)$)"*.
  - Corollary 1A parenthetically claimed that arbitrarily large $M$-tuples of disjoint $|q|<\delta$-separated sets are *"automatic for any ultrametric $w_\Gamma$ with infinitely many $\delta$-clusters, e.g., Poisson–Dirichlet $\mathrm{PD}(F(\delta))$ or atomless $w_\Gamma$ with $F(\delta) = P(|q|<\delta) > 0$"*.
- **New text (`SOLUTION.md` & `verify.py`):**
  - Defined $\theta^{\mathrm{inf}}(0^+)$ explicitly via $C_4^{\mathrm{inf}}(x \mid q = 0^+) \sim |x|^{-\theta^{\mathrm{inf}}(0^+)}$ and stated the headline exponent bound throughout `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` **explicitly as conditional** — requiring **(H1a) or (H1b) together with either (i) arbitrarily large $M$-tuples of $\delta$-separated clusters and $q=0$ overlap self-averaging (Corollary 1A) or (ii) a Ruelle Probability Cascade joint law (Theorem 1B)** — and **explicitly as a bound for $C_4^{\mathrm{inf}}$**:
    $$\zeta \;\le\; D - \theta^{\mathrm{inf}}(0^+),$$
    noting explicitly that identifying $C_4^{\mathrm{inf}}(x \mid q = 0^+)$ with the problem's $C_4(r \mid q = 0)$ (i.e. $\theta^{\mathrm{inf}}(0^+) = \theta(0)$) remains open.
  - Removed **every** occurrence of `"unconditional"` and removed the claim that `"any violation of Read's relation must be one-sided"`.
  - **Corrected Corollary 1A and added explicit counterexample & verification:**
    - Removed `"or atomless w_Gamma with F(\delta) > 0"` and restricted valid examples to genuinely infinite-cluster cases (e.g., a countably infinite partition into positive-weight $\delta$-clusters such as $\mathrm{PD}(F(\delta))$ with $F(\delta) \in (0,1)$, or an atomless $w_\Gamma$ with $F(\delta) = 1$ such as a $q=0$ dynamically-frozen state).
    - Added the explicit **two-atomless-clusters counterexample** in both `SOLUTION.md` (Derivation Sec. 2) and `verify.py` (Check 2A'): $w_\Gamma = \frac{1}{2}\mu_A + \frac{1}{2}\mu_B$ with intra-cluster overlap $q_1 > \delta$ and inter-cluster overlap $q = 0$ is atomless with $F(\delta) = 0.50 > 0$ yet has $M_{\max} = 2$. In our concrete Hilbert-space realization ($\|\mathbf{v}\|_x^2 = 0.20$, $q_x(\text{intra}) = +0.50$, $q_x(\text{inter}, q=0) = -0.10$, Proposition-6 constancy error $1.94\times 10^{-16}$), Theorem 1 and the finite-$M=2$ bound $0.20 = \frac{1}{2}(+0.50) + \frac{1}{2}(-0.10)$ hold exactly, while the $M \to \infty$ bound fails strictly ($\operatorname*{ess\,sup}_{|q|<\delta} q_x = -0.10 < 0 < \|\mathbf{v}\|_x^2 = 0.20$).
    - Also added an intermediate-level 3-step RPC power-tilting Monte Carlo check ($j = 2 < r = 3$, using exact Chambers–Mallows–Stuck $m_3$-stable child-cluster sums $S_{\mathbf{a}}$) in `verify.py` (Check 2C) and simplified the diagonal vanishing bound in Theorem 1B directly via $|q_x(\Gamma_{\mathbf{a}}, \Gamma_{\mathbf{a}})| \le 1$.

---

## Request 3: Relabel White–Fisher values as mean-field / infinite-range results (not exact for Read's short-range models) and document the ~9% single-spin-flip instability on $\mathbb{Z}^5, m=2$

- **Old text:**
  - `## Result` (line 19), `## Derivation` (Sec. 4, lines 108–111), `## Verification` (Check 4), and `## Comparison with known results` presented the $T = 0$ values ($\mathcal{V}_{\mathrm{meta}}(\infty) = 2/3$ for $m=2$, $8/\pi^2 \approx 0.81056947$ for $m=3$, etc.) and near-$T_c$ values ($(1-1/m)q_{\mathrm{EA}}^2$) as exact values for Read's short-range White–Fisher $O(m)$ infinite-anisotropy models in $D > 4$.
- **New text (`SOLUTION.md` & `verify.py`):**
  - Strictly relabeled all White–Fisher $O(m)$ values (both at $T = 0$ and near $T_c$, written $C_\rho^{\mathrm{MF}}(\infty)$ and $\mathcal{V}_{\mathrm{meta}}^{\mathrm{MF}}(\infty)$) throughout `SOLUTION.md` and `verify.py` as **mean-field, infinite-range ($H_{\mathrm{MF}} = -(J_0/N)\sum_{i<j}(\mathbf{n}_i\cdot\mathbf{n}_j) s_i s_j$, $z \to \infty$)** benchmark results (Read `arXiv:2406.13071v2`, App. B, Eqs. (B.1)–(B.2)), explicitly **not** exact for Read's short-range nearest-neighbor models on $\mathbb{Z}^D$.
  - Added direct short-range single-spin-flip instability verification in `SOLUTION.md` (Sec. 4) and `verify.py` (Check 4B), citing White–Fisher (`arXiv:cond-mat/0412335`):
    - **10 independent periodic $8^5$ lattices** ($N = 32{,}768$ sites/sample, $327{,}680$ sites total, nearest-neighbor couplings on $\mathbb{Z}^5$, $z = 10$, $m = 2$): flipping a single spin $s_i \to -s_i$ in $s_i = \mathrm{sgn}(\mathbf{n}_i \cdot \mathbf{u})$ strictly lowers the energy at **$8.67\% \pm 0.08\%$** of sites ($\approx 9\%$).
    - **$2.5\times 10^5$-sample i.i.d. local neighborhoods**: **$8.61\% \pm 0.06\%$** (Rao–Blackwell exact $\mathbb{E}[|\phi_i|/\pi] = 8.63\%$) for $\mathbb{Z}^5, m=2$ and **$13.54\% \pm 0.07\%$** for $\mathbb{Z}^5, m=3$, decreasing as $(2\sqrt{\pi z})^{-1} \to 0$ across $\mathbb{Z}^6$ ($7.92\%$), $\mathbb{Z}^{10}$ ($6.20\%$), and $\mathbb{Z}^{50}$ ($2.82\%$ vs asymptotic $2.82\%$) toward $0$ only in the $z \to \infty$ mean-field limit.

---

## Additional Audit Fixes Beyond Requests 1–3

1. **Exact citation corrections verified directly against arXiv TeX/PDF/HTML sources:**
   - Read `arXiv:2406.13071v2`: corrected `Sec. 6.3` $\to$ `Sec. VII.C, pp. 58–59, just before Eq. (7.6)` (PDF) / `Sec. VII.3, just before Eq. (163)` (arXiv HTML), and corrected `Sec. 4.3` $\to$ `Sec. V.C` (line 3179) for the Dirichlet series $\sum_n w_n^x$.
   - Temesvári `arXiv:1312.7310v2`: corrected `Eq. (569)` (which was line 569 of the `.tex` source) $\to$ **`Eq. (25)`**.
   - Janus $D=3$ replicon exponent: cited $\theta(0) = 0.38(2)$ directly from `arXiv:1003.2569` alongside $\theta(0) = 0.377(14)$ quoted in Ruiz-Lorenzo `arXiv:2006.12930` (giving $3 - \theta(0) = 2.62(2)$ / $2.623(14)$ and $\eta_R(3\mathrm{D}) = 0.6900 \pm 0.0100$ / $0.6885 \pm 0.0070$ at $\beta = 2$).
   - Added White–Fisher (`arXiv:cond-mat/0412335`, PRL 96, 137204, 2006) and accepted prior submission **Issue #14637** (`xiaohuang-6`, Dec 30, 2026) to `## Sources` and `## Comparison with known results`.
2. **Part II prefactor fix in `verify.py` (Check 6D) and `SOLUTION.md` (Sec. 5):**
   - Clarified the DKT rescaled momentum $\hat{p}^2 \equiv (u/w^2)p^2$ (`cond-mat/9705215` Eq. (95)), so $\frac{\pi w^2}{4u}p^{-4} = \frac{\pi}{4}\frac{u}{w^2}\hat{p}^{-4}$ (Eq. (138)).
   - Fixed `verify.py` Check 6D where `G_dkt` previously wrote `(u_q / w**2) / p2_ir**2` (masked only by $w = u = 1$) to the exact `(w**2 / u_q) / p2_ir**2` and added a non-unit coupling check at $(w = 1.5, u = 0.7)$ (`G11 = 2.524318e+08` vs `2.524494e+08`, rel error `6.97e-05`).
3. **Theorem 2C Case 3 boundary term precision:** Explicitly noted the $O(p_1)$ UV-cutoff boundary term $p_1 g(1)$ in the integration-by-parts formula in Result 2 and Derivation Sec. 7.
4. **Strict warning-free verification:** Executed `python3 -W error submission/PC-001547/verify.py` (stdlib, `numpy`, `scipy` only; no network; runtime `40.40s` < 5 min; exit code `0`).
