# Revision Summary for PC-006194 (Issue #12957)

This revision addresses all three reviewer requests from Issue #12957 (`pc-intake:revision-1`), updates `SOLUTION.md` and `verify.py` accordingly, and regenerates all verification outputs cleanly under Python 3.12 with `numpy 2.2.6` and `scipy 1.15.3`.

---

## Point-by-Point Response to Reviewer Requests

### 1. Narrow MZM complex-eigenvalue / unitarity claim and state $g_A(T_c)=0$ condition for $b_2 = -1/12$ in `## Result`

- **MZM complex stability eigenvalues & Borel-summability domain (`## Result` item 3, `## Which open part` item 3, `## Derivation` Sec. 4.3, `## Comparison with known results`, `verify.py` Check 5):**
  - **Removed** all claims that Ribeca's MZM fixed point `u2u2pv` violates reflection positivity / unitarity of a 3D CFT or that complex stability eigenvalues are an established exact property of a $U(2)_L\times U(2)_R$ fixed point.
  - **Added** explicit Borel-summability breakdown in both `SOLUTION.md` (Sec. 4.3 table and text) and `verify.py` Check 5b:
    - Across the 169-point $(b,\alpha)$ grid at $L=6,7,8,9,10$, the fraction of zeros with complex-conjugate stability eigenvalues declines monotonically:
      - $L=6$: `73/128` (**57.0%**; `73` in $q_2^*<0$, `0` in $q_2^*\ge 0$; `0` with $\rho \le -1$)
      - $L=7$: `38/101` (**37.6%**; `38` in $q_2^*<0$, `0` in $q_2^*\ge 0$; `7` with $\rho \le -1$)
      - $L=8$: `16/76` (**21.1%**; `16` in $q_2^*<0$, `0` in $q_2^*\ge 0$; `23` with $\rho \le -1$)
      - $L=9$: `4/20` (**20.0%**; `4` in $q_2^*<0$, `0` in $q_2^*\ge 0$; `0` with $\rho \le -1$)
      - $L=10$: `0/2` (**0.0%**; `0` in $q_2^*<0$, `0` in $q_2^*\ge 0$; `1` with $\rho \le -1$)
    - **100% of all 131 complex-eigenvalue zeros** across $L=6\text{--}10$ in our single-start 169-point scan (and likewise **139/139** across Ribeca's full multi-start $\rho > -1$ zero set in `anc/fixedpoints.json`, where complex fractions are `57.0%, 40.4%, 30.2%, 40.0%, 0.0%`) lie strictly in the non-Borel-summable region $q_2^* < 0$ ($\rho < 0$), while all `4/20` zeros at $L=9$ that enter the Borel-summable domain ($q_2^* \ge 0$, $\rho \in [+0.017, +0.048]$) have purely real positive stability eigenvalues.
    - Fixed Sec. 4.3 table consistency at $L=9, 10$ (separating our single-start grid means from Ribeca's multi-start $\rho > -1$ means), clarified Ribeca's $\rho > -1$ share vs. 3-order selection criterion, and verified that Ribeca's separately selected $L=6$ $\omega_{1,2}$ entries (`1.14`, `1.56`) record $\operatorname{Re}(\omega)$ of complex pairs (`1.138 ± 0.625i`, `1.562 ± 0.450i`).
    - In Pelissetto–Vicari's 5-loop 3D $\overline{\mathrm{MS}}$ 16-point scan (Check 5c), `15/16` points have real positive eigenvalues and only `1/16`—at $(b,\alpha)=(9,3)$, $\rho=+0.0730$—turns complex ($\omega = 1.643 \pm 0.267i$).
    - Complex eigenvalues are therefore presented strictly as a **truncation- and resummation-parameter-dependent artifact** of specific conformal–Borel approximants (predominantly outside the Borel-summable domain), leaving the existence and unitarity of a non-perturbative $U(2)_L\times U(2)_R$ CFT open.
- **Exact $g_A(T_c) = 0$ requirement for $U(2)_L\times U(2)_R$ $b_2 = -1/12$ (`## Result` item 1, `## Derivation` Sec. 2 item 5, `## Comparison with known results`, `verify.py` Check 2):**
  - **Old (`## Result` item 1):** *"any $U(2)_L\times U(2)_R$ CFT with weak $|Q|=1$ axial breaking yields $b_2 = -1/12$..."*
  - **New (`## Result` item 1):** Explicitly states right in `## Result` that $b_2 = -1/12$ ($2.460\times$ larger than $O(4)$), $b_4 = +1/360$ ($9.675\times$), and $b_6 = -1/20160$ ($6.077\times$) at $T_c$ **require exact vanishing of the relevant quadratic axial-breaking coupling $g_A(T_c) = 0$** (and super-linear vanishing $g_A(t) = o(t^{\phi_A})$, since by Theorem 2 even an arbitrarily weak nonzero $g_A(T_c) \neq 0$ triggers RG crossover to 3D $O(4)$ or first order), with $\theta$-dependence generated solely by RG-irrelevant $U_A(1)$-breaking operators ($\Delta_{A,q} > 3$, where $2\Delta_{A,q}-3 > \Delta_{A,q}$ suppresses higher harmonics) or the analytic regular background.

---

### 2. Narrow Theorem 4 to a conditional exclusion of (localization + uniform Giordano bounds) at $T_c$

- **Audit of Giordano's hypotheses (`arXiv:2404.03546` Supp. Mat. Sec. IV.B; `arXiv:2510.24392` Sec. IV.B & App. C.2):**
  - Directly verified from Giordano's papers that the uniform two-point bounds $|\rho_c^{(2)}(\lambda,\lambda';m)| \le C\rho(\lambda;m)\rho(\lambda';m)$ ($\lambda,\lambda'<\lambda_c$), $|\rho_c^{(2)}| \le C'\rho(\lambda;m)$ ($\lambda<\lambda_c<\lambda'$), and uniform bulk integrability with **mass-independent** $(C, C', K_{\lambda_c})$ were motivated *above* $T_c$ ($\xi < \infty$) by independently fluctuating, Poisson-distributed localized modes ($\langle \delta N(\Delta_l)^2\rangle = \langle N(\Delta_l)\rangle$).
  - At a continuous critical point $T = T_c$, diverging critical fluctuations ($\xi(T_c,m) \propto m^{-\nu/(\beta\delta)} \to \infty$) can correlate spatially localized modes across distances up to $\xi(T_c,m)$, so mass-independent constants cannot be assumed without further proof.
- **Restatement of Theorem 4 (`## Result` item 4, `## Which open part` item 4, `## Derivation` Sec. 5.2, `## Comparison with known results`, `verify.py` Check 6):**
  - **Old:** Concluded *"near-zero Dirac modes must delocalize ($\lambda_c(T_c,m) \to 0$) at a continuous chiral transition in both $O(4)$ and $U(2)_L\times U(2)_R$."*
  - **New:** Restated rigorously as a **zero-mode-exact conditional exclusion theorem** excluding only the **joint hypothesis** of (localization below a mass-independent $\lambda_c > 0$ **together with** Giordano's uniform mass-independent two-point bounds $(C, C', K_{\lambda_c})$), without concluding that near-zero modes must delocalize.
  - **Added explicit logical alternatives and quantitative divergence rates (Eq. (34) & `verify.py` Check 6):** At $T = T_c$ in either $O(4)$ or $U(2)_L\times U(2)_R$, either (i) near-zero modes delocalize ($\lambda_c(T_c,m) \to 0$ or a delocalized near-zero band opens), **or** (ii) near-zero modes remain localized below a fixed $\lambda_c > 0$ while diverging critical correlations break Giordano's uniform bounds, requiring at least one of:
    - $C(m) \gtrsim m^{-(1+1/\delta)}$ (`m^{-1.2088}` in $O(4)$, `m^{-1.2275}` in $U(2)\times U(2)$),
    - $C'(m)/\lambda_c \gtrsim m^{-2}$, or
    - $\int_{\lambda_c}^2\!\int_{\lambda_c}^2 |\rho_c^{(2)}|\,d\lambda\,d\lambda' \gtrsim \lambda_c^4\, m^{1/\delta - 3}$ (`m^{-2.7912}` in $O(4)$, `m^{-2.7725}` in $U(2)\times U(2)$).

---

### 3. Fix `verify.py` under `numpy 2.2.6` / `scipy 1.15.3` and regenerate all outputs

- **Root cause of line 1072 failure:** In `eval_mzm_betas` at $(\bar u^*, \bar v^*) \approx (-3.2\text{ to }-3.8,\; 5.1\text{ to }5.7)$, alternating monomial cancellation in `BU_MZM_10L`/`BV_MZM_10L` reaches $\sim 10^7$, placing the IEEE-754 float64 evaluation noise floor at $\sim 2\times 10^{-13}\text{--}3\times 10^{-12}$. Consequently, `scipy.optimize.root(..., tol=1e-11)` (MINPACK `hybrd`) can exit with `sol.success = False` (`status=5`) even after converging to residual $\|\beta\| \approx 2\times 10^{-13}$.
- **Fixes in `/workspace/submission/PC-006194/verify.py`:**
  - **Check 1:** Added full complex-$Z$ check on $Z(\mathcal{M}_l, m_s, \theta) = Z(e^{i\theta/2}\mathcal{M}_l, m_s, 0)$ alongside imaginary-part cancellation assertions.
  - **Check 2:** Added explicit verification of $y_h = (5-\eta)/2 = 2.48188(4)$ (fixing `y_h` error propagation in `SOLUTION.md` Sec. 2).
  - **Check 3c:** Fixed uncertainty propagation for Nakayama–Ohtsuki Table IV $\gamma = (3-2\Delta_\phi)/(3-\Delta_{SS}) = 1.293(54)$ and $\gamma+\phi_A = (6-2\Delta_\phi-\Delta_{ST})/(3-\Delta_{SS}) = 2.779(116)$, accounting for both $\delta\Delta_\phi$ and the shared denominator $3-\Delta_{SS}$.
  - **Check 5a (formerly line 1072):** Replaced `assert sol.success` with explicit residual verification `res = float(np.linalg.norm(sol.fun)); assert res < 1e-10` (measured residuals: `2.1e-13` at $L=6$, `1.2e-12` at $L=7$, `1.1e-12` at $L=8$, matching Ribeca's couplings to $< 5\times 10^{-6}$).
  - **Check 5b (formerly line 1112):** Replaced `if sol.success and np.linalg.norm(sol.fun) < 1e-7:` with `if np.linalg.norm(sol.fun) < 1e-7:` so converged grid zeros cannot be dropped by `hybrd` noise-floor status flags (verified identical counts `128, 101, 76, 20, 2` on all 5×169 points), added `mean(u,v)` and `mean_R` output matching the Sec. 4.3 table, and added explicit assertions verifying `131/131` complex pairs in $q_2^* < 0$, `0` in $q_2^* \ge 0$, and `0.0%` at $L=10$.
  - **Check 5c (formerly line 1160):** Replaced `assert sol.success` with `assert np.linalg.norm(sol.fun) < 1e-10` and printed full real vs. complex breakdown (`15/16` real, `1/16` complex at `(b=9, a=3)`, `rho=+0.0730`).
  - **Check 6:** Updated output labels to the conditional exclusion formulation and added assertions verifying the exact `C(m)` divergence gap (`1.2088` in $O(4)$, `1.2275` in $U(2)\times U(2)$) and bulk-integral divergence gap (`2.7912` in $O(4)$, `2.7725` in $U(2)\times U(2)$).
- **Regenerated output:** Executed `(cd /tmp && python3 -B -W error /workspace/submission/PC-006194/verify.py)` under Python 3.12, `numpy 2.2.6`, `scipy 1.15.3` — **exit code `0`, runtime `4.33 s`, zero warnings** — and updated `## Verification` in `SOLUTION.md` verbatim.

---

### Summary of Old vs. New Quantitative Figures

| Quantity | Previous submission (Issue #12957) | Revised submission |
|---|---|---|
| Theorem 1 ($b_2^{O(4)}(0;1)$, $b_4^{O(4)}(0;1)$, $b_6^{O(4)}(0;1)$) | $-0.0338809(12)$, $+0.00028710(2)$, $-8.162\times 10^{-6}$ | Unchanged (re-verified); $U(2)\times U(2)$ $b_2=-1/12$ explicitly conditioned on $g_A(T_c)=0$ |
| Theorem 2 ($\phi_A$, $\gamma_{U(2)}$, $\gamma_{U(2)}+\phi_A$) | $1.486(64)$, $1.293(53)$, $2.779(84)$ | $1.486(64)$, $1.293(54)$, $2.779(116)$ (correlated $3-\Delta_{SS}$ & $\delta\Delta_\phi$ error propagation fixed) |
| Check 5a residuals $\|\beta(\bar u^*,\bar v^*)\|$ ($L=6,7,8$) | Checked `sol.success` (failed on `scipy 1.15.3`) | Verified directly: `2.1e-13`, `1.2e-12`, `1.1e-12` (`< 1e-10`) |
| Check 5b MZM complex pairs by Borel domain ($L=6..10$) | `57.0%, 37.6%, 21.1%, 20.0%, 0.0%` (framed as non-unitarity) | Same fractions; explicitly `131/131` (100%) in $q_2^*<0$, `0/4` in $q_2^*\ge 0$; `0, 7, 23, 0, 1` with $\rho\le -1$ (truncation/parameter feature; Sec. 4.3 $L=9,10$ table rows made self-consistent) |
| Check 5c 5-loop $\overline{\mathrm{MS}}$ complex pairs | `1/16` | `15/16` real, `1/16` complex at `(b=9, a=3)`, `rho=+0.0730`, `omega=1.643 +/- 0.267i` |
| Theorem 4 critical $16m^2 I^{(2)}[f,f]/\chi_\pi$ bounds | $\le -0.79124$ ($O(4)$), $-1.42786$ (CLT), $\le -1.54501$ ($U(2)$) (concluded delocalization) | Same exact bounds; restated as conditional exclusion with exact Giordano $\frac{8C'}{\lambda_c}(1-\frac{\lambda_c}{2})^2$ cross-term bound and explicit $C(m)$ gaps (`1.2088`, `1.2275`) and bulk gaps (`2.7912`, `2.7725`) |
| Citations & bibliographic accuracy (`## Sources`, `## Derivation`) | `2401.06130` had earlier title; listed unvisited web card; Ding Sec. 7.2–7.3, PV Sec. III, unverified EPJST labels | Every source directly downloaded & opened; Ding Secs. 8.2–8.3, PV Sec. IV, `2404.03546` PRD DOI `10.1103/PhysRevD.110.L091504`, exact arXiv titles, and GitHub Issue #8049 date (`2026-12-26`) verified |
