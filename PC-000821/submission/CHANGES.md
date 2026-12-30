# Summary of Revisions for PC-000821 (Issue #11613 — Revision Round 2)

Both numbered reviewer requests from Revision Round 2 (`#8192032965`) on Issue #11613 have been addressed in full across `SOLUTION.md`, `verify.py`, `README.md`, and the ready-to-apply GitHub issue replacement blocks below.

---

## 1. Reviewer Request 1 (Round 2): Correct Theorem 2 Closed-Form Bound (Result Item 2 & Section 3.1)

> **Verbatim reviewer request:**
> "Please correct the Theorem 2 closed-form bound (Result item 2 and section 3.1): leaving out the initial-condition term 1/(2α0²) makes the right-hand side too large, so the stated inequality does not hold (at u = 96/133, Δtc = 133 yr and τ0 = 10 yr it gives 219.1 yr, above your own 206.0 yr with the term and 211.8 yr non-adiabatic); either include the term in the displayed formula or present the formula as an approximation rather than an exact lower bound, noting that it also uses the adiabatic variance."

- **Mathematical diagnosis & rigorous proof added (`SOLUTION.md` Result item 2 & Section 3.1; `verify.py` Part 2B):**
  1. **Exact initial-condition term restored inside the displayed closed-form formula:** With the stationary pre-ramp initial draw $X_{t_0} \sim \mathcal{N}(0, \sigma^2/(2\alpha_0))$, the exact $(2,2)$ adiabatic Fisher information entry is $\mathcal{I}_{22}^{\mathrm{ad}} = \frac{\Delta t_c}{2\alpha_0} K(u) + \frac{1}{2\alpha_0^2} = \frac{\Delta t_c}{2\alpha_0}[K(u) + (\alpha_0\Delta t_c)^{-1}]$. Retaining this term directly in the Schur complement yields the corrected closed-form bound:
     $$\frac{\mathrm{SD}_{\mathrm{CRLB}}^{\mathrm{exact}}(\hat{t}_c)}{\Delta t_c} \;>\; \frac{\mathrm{SD}_{\mathrm{CRLB}}^{\mathrm{ad}}(\hat{t}_c)}{\Delta t_c} \;=\; \frac{2\sqrt{2}}{\sqrt{(\alpha_0 \Delta t_c)\!\left[G(u) - \dfrac{H(u)^2}{K(u) + (\alpha_0 \Delta t_c)^{-1}}\right]}}.$$
  2. **Rigorous Loewner proof that the exact-IC adiabatic formula is an unconditional strict lower bound on the exact non-adiabatic CRLB:** Because $\alpha(t) = \alpha_0\sqrt{1 - t/\Delta t_c}$ is strictly decreasing on $[0, T]$, the adiabatic variance $v_{\mathrm{ad}}(t) = \sigma^2/(2\alpha(t))$ is strictly increasing ($\dot{v}_{\mathrm{ad}}(t) > 0$), so the non-adiabatic variance lag $e(t) \equiv v_{\mathrm{ad}}(t) - v(t)$ satisfies $\dot{e} + 2\alpha(t)e = \dot{v}_{\mathrm{ad}}(t) > 0$ with $e(0) = 0$, proving $e(t) > 0$ strictly for all $t \in (0, T]$. Consequently, with both Fisher information matrices containing $+\frac{1}{2\alpha_0^2} e_2 e_2^T$,
     $$\mathcal{I}^{\mathrm{ad}} - \mathcal{I}^{\mathrm{exact}} = \frac{1}{\sigma^2}\int_0^T e(t)\,d(t)d(t)^T\,dt \;\succ\; 0 \implies 0 \prec \mathcal{I}^{\mathrm{exact}} \prec \mathcal{I}^{\mathrm{ad}} \implies (\mathcal{I}^{\mathrm{exact}})^{-1} \succ (\mathcal{I}^{\mathrm{ad}})^{-1}.$$
     Therefore, the exact-IC adiabatic formula **strictly bounds the exact non-adiabatic continuous-time CRLB from below** for every $\alpha_0 > 0, \Delta t_c > 0, u \in (0, 1)$, and $\sigma > 0$.
  3. **Explicit diagnosis of the dropped-IC formula:** Omitting $\frac{1}{2\alpha_0^2}$ subtracts a positive-semidefinite rank-1 matrix from $\mathcal{I}^{\mathrm{ad}}$, inflating the RHS and breaking Loewner ordering against $\mathcal{I}^{\mathrm{exact}}$. Thus the old displayed expression without $(\alpha_0\Delta t_c)^{-1}$ is strictly a large-$(\alpha_0\Delta t_c)$ asymptotic approximation (not a lower bound), and is explicitly labeled invalid as a lower bound in `SOLUTION.md` and `verify.py`.
- **Old vs. new numbers at $u = 96/133$, $T = 96\ \mathrm{yr}$, $\Delta t_c = 133\ \mathrm{yr}$ (all asserted in `verify.py` Part 2B):**

| $\tau_0$ (yr) | Old dropped-IC displayed formula (invalid as LB) | New exact-IC adiabatic lower bound (`Adiab-IC`) | Exact non-adiabatic ODE CRLB (`DOP853`) | Relative gap `(Non-Adiab - Adiab-IC) / Non-Adiab` |
|---:|---:|---:|---:|---:|
| 0.25 | 34.6 yr (34.65) | **34.6 yr** (34.58) | **34.6 yr** (34.61) | 0.09% |
| 0.50 | 49.0 yr (49.00) | **48.8 yr** (48.82) | **48.9 yr** (48.90) | 0.18% |
| 1.00 | 69.3 yr (69.29) | **68.8 yr** (68.79) | **69.0 yr** (69.03) | 0.35% |
| 2.00 | 98.0 yr (97.99) | **96.6 yr** (96.61) | **97.3 yr** (97.27) | 0.68% |
| 5.00 | 154.9 yr (154.94) | **149.8 yr** (149.81) | **152.2 yr** (152.18) | 1.55% |
| 10.00 | 219.1 yr (219.12) | **206.0 yr** (206.03) | **211.8 yr** (211.82) | 2.74% |

- **Additional verification in `verify.py` Part 2B:** Added `DOP853` (`rtol=1e-12, atol=1e-14`) integration cross-checked against exponential-midpoint quadrature, explicit assertion of `206.03 < 211.82 < 219.12` at $\tau_0 = 10\ \mathrm{yr}$, strict Loewner eigenvalue check $\lambda_{\min}(\mathcal{I}^{\mathrm{ad}} - \mathcal{I}^{\mathrm{exact}}) > 0$ at every $\tau_0$, and a **56-point global sweep** ($u \in [0.05, 0.98]$, $\alpha_0\Delta t_c \in [0.5, 1000]$) confirming 56/56 strict $\mathcal{I}^{\mathrm{exact}} \prec \mathcal{I}^{\mathrm{ad}}$ and $\mathrm{SD}^{\mathrm{exact}} > \mathrm{SD}^{\mathrm{ad}}$ (minimum ratio `1.000120`).
- **Verification run:** `python3 -W error verify.py` (run from the submission directory) exits with status `0` and zero warnings in **48.75 s**.

---

## 2. Reviewer Request 2 (Round 2): Finish Narrowing Claims in Issue Text & `README.md` to Match Revised `SOLUTION.md`

> **Verbatim reviewer request:**
> "Please finish the earlier request to narrow the claims by updating the issue text to match the revised SOLUTION.md: the 'Which open part' section still says the work 'directly resolves' the core of PC-000821 and is 'Solving' Lohmann's ambiguity, and the comparison under 'Earlier submissions this builds on' still quotes K_WE^crit = 0.8057 Sv instead of 0.8059 Sv."

- **Changes made:**
  1. Rewrote `README.md` from scratch so it is 100% aligned with the revised `SOLUTION.md` and `verify.py` (narrowed partial-result scoping, corrected exact-IC Theorem 2 bound, conditional $R_{\mathrm{mean}} = 3.0$ sensitivity, $K_{WE}^{\mathrm{crit}} = 0.8059\ \mathrm{Sv}$, $K_{\mathrm{cusp}} = 21.4561\ \mathrm{Sv}$, MVDR amplification $7.38\text{--}8.21\times$, and Theorem 5 known-threshold monitoring framing).
  2. Verified `SOLUTION.md` and `verify.py` contain zero stale occurrences of the old overstated wording (`directly resolves`, `Solving` Lohmann's ambiguity) or old pre-revision numbers (`0.8057`, `21.4560`, `8.42×`).
  3. Added complete, non-truncating **Ready-to-Apply GitHub Issue replacement blocks** below for **Issue Title**, **`### Which open part does this address?`**, **`### Earlier submissions this builds on`**, and **`### Result`**, sized cleanly to avoid section truncation on GitHub Issue #11613 while remaining 100% faithful to revised `SOLUTION.md`.
  4. Added verified citation to Lohmann & Ditlevsen (2021, *PNAS* `10.1073/pnas.2017989118`) and resolved DOIs for the 2025 Ditlevsen Author Correction (`10.1038/s41467-025-63201-y`) and van Westen, Börner & Dijkstra (2026, `10.1038/s41558-026-02730-w`) in `SOLUTION.md` `## Sources`, and refined Theorem 5 continuous-interpolant root-finding in `verify.py` (`r_FovS* = 0.4460 mSv/yr`, `H_FovS_eq = 0.16884 Sv`, and active-reversal rescue leads `+101.0–314.7 yr`) alongside the continuous $q \to 0^+$ limit check in Part 1B (`-0.002106 yr^-1` at `H = 0.22844 Sv`).

---

## Ready-to-Apply GitHub Issue & README Updates

> **Note:** `README.md` is already updated in full in the submission directory. Below are the exact drop-in replacement blocks for GitHub Issue #11613.

### Replacement Issue Title

```text
[PC-821] Solution: Analytical bounds on AMOC early-warning indicators in low-order box and saddle-node models
```

### Replacement `### Which open part does this address?`

```markdown
### Which open part does this address?

Within low-order ocean box models and the 1D saddle-node normal form, this work gives analytical and statistical bounds on four open questions of PC-000821 (Lohmann 2026 `10.1177/29768659261487105`; Armstrong McKay et al. 2022; Loriani et al. 2025 *ESD* Sec. 2.1.1):
- **Monostable false alarms:** Proves why exact restoring-rate estimators fire false alarms in monostable Cessi (1994) and Wood et al. (2019) via advective slowing down (Theorem 1), establishes $K_{F_{\mathrm{ovS}}} < K_{\mathrm{cusp}} < K_{\mathrm{osc}}$, and finds $T_{\min} \approx 65\text{--}70\ \mathrm{yr}$ to reject monostability (Theorem 4).
- **Proxy/AMV CRLB limits:** Proves the exact-IC closed-form Girsanov CRLB, gives the two-stage nuisance ladder and $R_{\mathrm{mean}}$ sensitivity, and proves $\partial\rho_{\mathrm{eff}}/\partial v_\varepsilon < 0$ (Theorem 2).
- **Partial SPG vs. full AMOC (6-box OSNAP):** Derives $\lambda_{\mathrm{diff}}(H;K_{WE})$ and rank-1 blindness (Theorem 3), and builds an oblique-MVDR filter and joint Neyman–Pearson detector separating full from partial collapse in $T_{\min} \approx 15\ \mathrm{yr}$ (Theorem 4).
- **Forcing-rate $F_{\mathrm{ovS}}^{\min}$ breakdown & budget limits:** Proves freshwater reversal ($r_{F_{\mathrm{ovS}}}^* = 0.4460\ \mathrm{mSv/yr}$) and warming disappearance of $F_{\mathrm{ovS}}^{\min}$, and quantifies known-threshold forcing-monitoring limits (Theorem 5).
```

### Replacement `### Earlier submissions this builds on`

```markdown
### Earlier submissions this builds on

None. A GitHub search of `OpenRSI-Foundation/physics-commons` for `[PC-821]` and `[PC-000821]` found only Issue #11613 (this submission) and no other open or closed submissions.

- **Versus Zimmerman et al. (2025, *GRL*):** Provides the analytical mechanism for monostable CSD false alarms (advective slowing down to $\lambda_{\max} = -0.002160\ \mathrm{yr}^{-1}$ at $K = 27.0\ \mathrm{Sv}$ in Wood and $-(1-\mu^2/3)$ in Cessi; $65\text{--}88\%$ false alarms even for exact $\hat{\lambda}$) and exact ordering $K_{F_{\mathrm{ovS}}} = 15.4280 < K_{\mathrm{cusp}} = 21.4561 < K_{\mathrm{osc}} = 24.0663\ \mathrm{Sv}$.
- **Versus Ditlevsen & Ditlevsen (2023; 2025 Correction) and Ben-Yami et al. (2024):** In the linearized saddle-node normal form, proves the exact-IC adiabatic Girsanov CRLB strictly below the exact non-adiabatic CRLB via $0 \prec \mathcal{I}^{\mathrm{exact}} \prec \mathcal{I}^{\mathrm{ad}}$ ($34.6\text{--}206.0\ \mathrm{yr}$ vs. $34.6\text{--}211.8\ \mathrm{yr}$ for $\tau_0 \in [0.25, 10]\ \mathrm{yr}$), gives the two-stage nuisance ladder ($18.2 \to 34.1 \to 49.4\ \mathrm{yr}$ clean at conditional $R_{\mathrm{mean}}=3.0$; $69.4\text{--}155.7\ \mathrm{yr}$ with AMV+obs) plus $R_{\mathrm{mean}}\in[0,6]$ sensitivity ($34.3\text{--}10.3\ \mathrm{yr}$ pinned vs. near-invariant unpinned), and proves $\partial\rho_{\mathrm{eff}}/\partial v_\varepsilon < 0$.
- **Versus Lohmann (2026, `arXiv:2512.17142`) and Morr, Boers & Ashwin (2024):** In OSNAP-partitioned 6-box `FAMOUS_B`, derives $K_{WE}^{\mathrm{crit}} = 0.8059\ \mathrm{Sv}$ and rank-1 blindness ($|\delta q_{\mathrm{tot}}/\delta q_W| = 0, |\delta F_{\mathrm{ovS}}/\delta q_W| = 0, |\delta T_W/\delta T_E| = 6.4615$), constructs the zero-leakage oblique-MVDR filter ($1.46\times$ partial suppression, $7.38\text{--}8.21\times$ full amplification), and computes Neyman–Pearson ROC-AUC/$T_{\min}$.
- **Versus Lohmann & Ditlevsen (2021), van Westen et al. (2024, 2026), and Ritchie & Sieber (2016):** In `FAMOUS_B`, proves $F_{\mathrm{ovS}}^{\min}$ reverses post-commitment above $r_{F_{\mathrm{ovS}}}^* = 0.4460\ \mathrm{mSv/yr}$ and disappears under thermal/rapid warming ($\chi < 0.00528\ \mathrm{Sv}\ ^\circ\mathrm{C}^{-1}$, $r_T > 0.0178^\circ\mathrm{C/dec}$), while quantifying zero-lag forcing reconstruction and its fragility as known-threshold monitoring (late on 8/10 pathways under $+30\%$ threshold bias).
```

### Replacement `### Result`

```markdown
### Result

In low-order box models—Wood et al. (2019) `FAMOUS_B`, monostable $K=27\ \mathrm{Sv}$, OSNAP 6-box (Li et al. 2021: $w_W=0.13402$), Cessi (1994)—and the linearized 1D saddle-node normal form with AMV/obs noise, we prove five results (full proofs in `SOLUTION.md`):

1. **Advective Slowing Down (Thm. 1):** Weakening $q(H)$ lowers $(q+K)/V$, raising $\lambda_1(H)<0$ to a negative ceiling without bifurcation: $\lambda_{\max}=-(1-\mu^2/3)$ in Cessi ($87.6\%$ AR1/$\hat{\lambda}$ FA, $\mu^2=2$) and $-0.002160\ \mathrm{yr}^{-1}$ in Wood $K=27\ \mathrm{Sv}$ ($3.374\times$ var; $67.0\%$ var, $65.0\%$ AR10/$\hat{\lambda}$ FA). Exact thresholds: $K_{F_{\mathrm{ovS}}}=15.4280<K_{\mathrm{cusp}}=21.4561<K_{\mathrm{osc}}=24.0663<27\ \mathrm{Sv}$; for $K\ge K_{\mathrm{cusp}}$, $F_{\mathrm{ovS}}(H)$ rises strictly ($100\%$).

2. **Exact-IC Girsanov CRLB & Nuisance Ladder (Thm. 2):** For $dX_t=-\alpha_0\sqrt{1-(t-t_0)/\Delta t_c}\,X_t\,dt+\sigma\,dW_t$ with stationary $X_{t_0}\sim\mathcal{N}(0,\sigma^2/(2\alpha_0))$ on $[t_0,t_0+T]$ ($u=T/\Delta t_c$), retaining $\frac{1}{2\alpha_0^2}$ in $\mathcal{I}_{22}$ and proving $v(t)<v_{\mathrm{ad}}(t)\implies 0\prec\mathcal{I}^{\mathrm{exact}}\prec\mathcal{I}^{\mathrm{ad}}$ gives the $\sigma$-independent strict lower bound
   $$\frac{\mathrm{SD}_{\mathrm{CRLB}}^{\mathrm{exact}}(\hat{t}_c)}{\Delta t_c}>\frac{\mathrm{SD}_{\mathrm{CRLB}}^{\mathrm{ad}}(\hat{t}_c)}{\Delta t_c}=\frac{2\sqrt{2}}{\sqrt{(\alpha_0\Delta t_c)[G(u)-H(u)^2/(K(u)+(\alpha_0\Delta t_c)^{-1})]}}.$$
   At $T=96,\Delta t_c=133\ \mathrm{yr}$, exact-IC adiabatic vs. exact non-adiabatic bounds are $34.6/34.6$ ($\tau_0=0.25$), $48.8/48.9$ ($0.5$), $96.6/97.3$ ($2$), $206.0/211.8\ \mathrm{yr}$ ($10\ \mathrm{yr}$; $0.09\text{--}2.74\%$ gap; 56/56 Loewner checks). In the discrete FIM ($\tau_0=0.5\ \mathrm{yr}$, conditional $R_{\mathrm{mean}}=3$, clean), freeing $(m,\Delta\mu)$ lifts $\mathrm{SD}$ $18.2\to 34.1\ \mathrm{yr}$ ($1.87\times$) and also freeing $\alpha_0$ gives $49.4\ \mathrm{yr}$ ($2.71\times$; $69.4\text{--}155.7\ \mathrm{yr}$ with AMV+obs); pinned SD spans $34.3\text{--}10.3\ \mathrm{yr}$ for $R_{\mathrm{mean}}\in[0,6]$, while unpinned bounds stay nearly invariant. Coverage gain obeys $\partial\rho_{\mathrm{eff}}/\partial v_\varepsilon<0$.

3. **Partial-SPG Blindness (Thm. 3):** In 6-box `FAMOUS_B`, $\lambda_{\mathrm{diff}}(H;K_{WE})$ decouples identically: $K_{WE}^{\mathrm{crit}}=0.8059\ \mathrm{Sv}$, $H_{\mathrm{diff}}(0)=0.175102<H_{\mathrm{Hopf}}=0.21899\ \mathrm{Sv}$, $\delta q_{\mathrm{tot}}=\delta F_{\mathrm{ovS}}=0$, $|\delta T_W/\delta T_E|=6.4615$.

4. **Oblique MVDR & NP $T_{\min}$ (Thm. 4):** At $\operatorname{Re}\lambda_1=-0.00250\ \mathrm{yr}^{-1}$, oblique MVDR ($1.49\times 10^{-18}$ leakage) cuts partial-SPG var to $1.46\times$ while boosting full collapse $7.38\text{--}8.21\times$. Joint $[q_W,q_E,F_{\mathrm{ovS}}]$ NP reaches $\mathrm{AUC}\ge 0.90$ in $T_{\min}\approx 15$ (SPG), $30$ (AMV), $65\text{--}70\ \mathrm{yr}$ (monostable).

5. **Rate Reversal of $F_{\mathrm{ovS}}^{\min}$ & Budget Monitoring (Thm. 5):** $F_{\mathrm{ovS}}^{\min}$ turns late above $r_{F_{\mathrm{ovS}}}^*=0.4460\ \mathrm{mSv/yr}$ (and R-tipping) and vanishes for $\chi<0.00528\ \mathrm{Sv}\ ^\circ\mathrm{C}^{-1}$ or $r_T>0.0178^\circ\mathrm{C/dec}$. Summing $N+T$ budgets recovers forcing with zero lag; $80\%$ $\mathcal{B}_{\mathrm{step}}(t)$ monitoring requires known thresholds ($+30\%$ bias is late on 8/10 pathways).
```

---

## Archive: Summary of Revision Round 1 (`#8166898827`)

All three Round 1 reviewer points remain fully satisfied in the current submission:
1. **Theorem 2 nuisance-parameter decomposition:** Full nested ladder (`18.2 -> 19.8 [+a0] -> 34.1 [+(m,Dm), 1.87×] -> 49.4 [+(m,Dm,a0), 2.71×] -> 50.1 [+lin] yr` at $\tau_0 = 0.5\ \mathrm{yr}, R_{\mathrm{mean}} = 3.0$, clean) across all 4 noise regimes and $\tau_0 \in \{0.5, 2.0\}\ \mathrm{yr}$.
2. **Provenance & sensitivity of $R_{\mathrm{mean}} = 3.0$:** Exact saddle-node Kramers-barrier identity $R_{\mathrm{mean}} = \sqrt{3\Delta(\lambda_0)/\sigma^2}$, explicit conditionality of `18.2 yr`, full $R_{\mathrm{mean}} \in [0, 6]$ sensitivity tables (`34.3–10.3 yr` pinned vs. near-invariant unpinned), and Ditlevsen & Ditlevsen (2023; 2025 Author Correction) parameter check.
3. **Theorem 5 reframing & claim narrowing:** $\mathcal{B}_{\mathrm{step}}(t)$ explicitly framed as zero-lag inverse forcing reconstruction paired with known-threshold monitoring ($t_{B80} = \lceil t_{\mathrm{ramp},80}\rceil$, `B@comm > 1`, `+30%` bias late on 8/10 pathways), with all overarching claims scoped strictly to low-order box and saddle-node models.
