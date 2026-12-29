# Revision Summary for PC-001683 (Issue #11896)

This document summarizes all revisions made to `/workspace/submission/PC-001683/SOLUTION.md` and `/workspace/submission/PC-001683/verify.py` in direct response to the three reviewer requests on issue `#11896`, plus additional precision and citation fixes identified during full re-audit of the primary arXiv sources.

---

## Response to Reviewer Request 1
> *1. Please present the bound $s_{\rm BH} \le s_{\rm GG}(E-|J|)$ (Theorem 1, and the corresponding title and headline claim) as an explicit closed-form version of the entropy maximisation in Kim et al. (`arXiv:2305.08922`, Sec. 3.2), which already shows that at fixed $E$ and $J$ the black hole plus gas mixture has maximal entropy when the core has angular velocity 1, rather than as a new global theorem; any additions, such as the analytic multi-black-hole inequality of Theorem 2, can be stated separately.*

### Exact Changes Made
- **Reframed and demoted previous Theorem 1:** Removed the headline claim and "Theorem 1" label for $s_{\rm BH}(\epsilon, j) \le s_{\rm GG}(\epsilon - |j|)$. In `SOLUTION.md` (Result item 4 and Derivation Sec. 3), $s_{\rm GG}(\tau) = \frac{1}{2}(\sqrt{1+16\tau^2}-1)$ and the algebraic sum-of-squares identity $4\tau^2 - s(s+1) = \frac{(r_+^2+a^2)(1+r_+^2)}{r_+^2(1-|a|)^2(1+|a|)^4}(r_+^2-|a|)^2 \ge 0$ are now explicitly presented as **Proposition 1**, an explicit closed-form algebraic reformulation of the microcanonical entropy maximization already established in Kim et al. (`arXiv:2305.08922`, Sec. 3.2, Eqs. 3.12–3.17).
- **Clarified physical Grey Galaxy domain:** Explicitly noted (and verified across 50,000 random BHs in `verify.py` Sec. 1a) that a physical Grey Galaxy with non-negative gas energy $\Delta\epsilon_{\rm gas} = \epsilon - \epsilon_{\rm SR}(a_{\rm GG}(\tau)) \ge 0$ exists iff $|j| < \epsilon \le \epsilon_{\rm SR}(|j|)$, whereas for $\Omega_H L < 1$ ($\epsilon > \epsilon_{\rm SR}(|j|)$) no physical Grey Galaxy exists and the inequality holds purely algebraically along constant-$\tau$ lines.
- **Separated genuinely new thermodynamic additions:** Reordered the `## Result` section so our genuinely new spectral/WKB results lead (items 1–3), and stated the genuinely new thermodynamic additions separately as **Theorem 1** (analytic multi-black-hole no-fragmentation inequality $\sum_{i=1}^k s_{\rm BH}(\epsilon_i, j_i) < s_{\rm GG}(\epsilon - |j|)$ for arbitrary $k \ge 2$ and finite-$(E, J)$ extension of the non-interacting single-BH plus strict hair inequality beyond `arXiv:2305.08922` Sec. 6.2, within the leading-$O(G^{-1})$ non-interacting mixture model) and **Theorem 2** (exact microcanonical fixed-$J$ Hessian jump and $C_J$ sign flip across $\Omega_H L = 1$, also fixing the missing $G$ factor in $(\partial^2 s/\partial\epsilon^2)_j = -(\pi T_h^2 G C_J)^{-1}$).
- **Recommended updated issue title (for coordinator submission):** Replace `[PC-1683] Solution: Kerr-AdS4 grey galaxy entropy bound s_GG(tau) exceeds black-hole entropy; spectral results on superradiant instability` with a title reflecting the genuinely new contributions, e.g.:
  `[PC-1683] Partial result: Kerr-AdS4 large-m superradiant WKB/overtone theory, large-BH spectral gap, and analytic multi-BH grey galaxy inequalities`.

---

## Response to Reviewer Request 2
> *2. Please relabel $C_{\rm GG}$ and $C_{\rm GG}^{\max}$ as heuristic, convention-dependent estimates (not an exact equilibration exponent or a universal upper bound on the equilibration time), or derive them from a stated equilibration criterion and the dynamics; in your gas model the energy per mode number $n$ behaves roughly as $n \exp(-n/\ell)$ with $\ell = 1/(\beta(1-\omega))$, so only about a quarter of the gas energy lies at $n \le \ell$, and requiring 90% (about $3.9\,\ell$) multiplies the exponent by about $3.9$.*

### Exact Changes Made
- **Withdrawn claims:** Withdrew all claims that $C_{\rm GG}$ is an "exact equilibration exponent" and that $C_{\rm GG}^{\max}$ is a "universal upper bound on the equilibration time." Relabeled them throughout `SOLUTION.md` and `verify.py` as the **unit-scale ($\alpha=1$) heuristic linear-WKB exponent** $C_{\rm GG}^{(1)}(\epsilon, j)$ and its **Kerr–AdS$_4$ parameter-space supremum** $C_{\rm GG}^{(1),\rm sup}$ (at fixed cutoff convention $\alpha = 1$).
- **Derived exact cumulative chiral-gas energy distribution $F_\beta(\alpha)$:** Starting from Kim et al. (`arXiv:2305.08922`, Sec. 3.1, Eqs. 3.9 & 3.11) and our exact single-sum identity $C_{\rm grav}(\beta) = -\sum_{k=1}^\infty [4k^2\sinh^2(k\beta/2)]^{-1}$, we derived and numerically cross-checked (to $<10^{-12}$ in `verify.py` Sec. 3d) the exact cumulative gas energy fraction carried by modes $\ell \le \alpha\,\ell_*$:
  $$F_\beta(\alpha) = 1 - \frac{1}{|C_{\rm grav}(\beta)|}\sum_{k=1}^\infty \frac{e^{-k\beta}(1+k\alpha)e^{-k\alpha}}{k^2(1-e^{-k\beta})^2}.$$
- **Explicit quantile-dependent numbers verified in `verify.py` Sec. 3d:**
  - Fraction of equilibrium gas energy at $\ell \le \ell_*$ ($\alpha = 1$): $F_{2\pi}(1) = 0.264395$ ($\approx 26.4\%$; pure $k=1$ Gamma(2,1) density $u e^{-u}$ gives $1-2e^{-1}=0.264241$; Chesler's BH at $\beta_{\rm SR}=3.981054$ gives $0.265738$; high-temperature limit $\beta\to 0^+$ gives $0.294079$). Mean scaled mode number at $\beta = 2\pi$: $\langle\ell\rangle/\ell_* = 1.999535$.
  - Exact quantile multipliers $\alpha_q(\beta)$ at $\beta = 2\pi$: $\alpha_{0.50} = 1.677830$, $\alpha_{0.90} = 3.889157$, $\alpha_{0.95} = 4.743310$, $\alpha_{0.99} = 6.637818$ (diverging as $\ln\frac{1}{1-q}$ as $q\to 1^-$).
  - Quantile-parameterized heuristic linear-WKB exponents $C_{\rm GG}^{(q)} = \alpha_q(\beta_{\rm SR})\,C_{\rm GG}^{(1)}$:
    - $\alpha = 1$ ($\approx 26.4\%$ gas): Chesler $= 4.147434$, Kerr–AdS$_4$ sup $= 15.9340519308$
    - $q = 50\%$: Chesler $= 6.939969$, Kerr–AdS$_4$ sup $= 26.734627$
    - $q = 90\%$: Chesler $= 16.109630$, Kerr–AdS$_4$ sup $= 61.970023$
    - $q = 99\%$: Chesler $= 27.510585$, Kerr–AdS$_4$ sup $= 105.767335$
  - Verified strict monotonicity of $C_{\rm GG}^{(1)}$ along a 98-point scan of the extremal curve up to $a_{\rm ext}=0.9999$ (`15.9340518193 < sup`).
- **Explicit dynamical caveats stated:** Clarified that even at fixed $q < 1$, these estimates rely on idealized linear WKB tunneling around an $\Omega_H L = 1$ core in pure 4D Einstein gravity (neglecting nonlinear mode-mode scattering in the disk and early-time radial overtones) and restrict initial data to regular Kerr–AdS$_4$ black holes (whereas sub-extremal initial states can carry unbounded $\Delta\epsilon_{\rm gas}$ at fixed $\tau$).

---

## Response to Reviewer Request 3
> *3. Please withdraw the claim of a quantitative resolution of Chesler's plateau and describe it as a possible explanation: Chesler (`arXiv:2109.06901`) says the $+7\times 10^{-6}$ drift is at the threshold of numerical fidelity and that these rates change significantly at 15% lower resolution, and your $6.4\times 10^{-6}$ comes from rescaling the linear rate $1.06\times 10^{-5}$ by a small difference of two-digit frequencies (changing $1.27$ by $0.005$ gives about $4.8\times 10^{-6}$ to $8.0\times 10^{-6}$).*

### Exact Changes Made
- **Withdrawn claim:** Completely withdrew the claim of a "quantitative resolution" of Chesler's (`arXiv:2109.06901`) apparent plateau and of a quantitative match (`6.42e-6` vs `~7e-6`) to Chesler's $+7\times 10^{-6}$ drift. Reframed Result item 6 and Derivation Sec. 5 strictly as a **plausible qualitative / order-of-magnitude explanation** of the $v = 3060L$ plateau as a finite-time timescale bottleneck.
- **Quoted Chesler's explicit numerical-fidelity caveat:** Directly cited Chesler (`arXiv:2109.06901`, Sec. IV), noting his explicit warning that both the late-time hair decay ($\sim -1.9\times 10^{-5}$) and the tiny $(1,3,3)$ drift ($\partial_v\log|\mathcal{F}^{133}| \sim +7\times 10^{-6}$ at $\Omega_{133}=1.27$) *"lie at the threshold of fidelity of our current numerical simulations"* and *"change significantly"* at $15\%$ reduced resolution.
- **Explicit two-digit frequency uncertainty propagation (`verify.py` Sec. 5):**
  - Stage-1/2 linear $(1,2,2)$ rate across $\Omega_{222} = 1.68 \pm 0.005$: $2.255\times 10^{-3}$ (band $[2.236, 2.274]\times 10^{-3}$).
  - Stage-2/3 area increase across $\Omega_{122} = 1.29 \pm 0.005$: $+11.05\%$ (band $[+10.94\%, +11.17\%]$).
  - Stage-2/3 raw linear Kerr–AdS$_4$ core $(1,3,3)$ rate across $\Omega_{122} = 1.29 \pm 0.005$: $1.062\times 10^{-5}$ (band $[9.163\times 10^{-6}, 1.204\times 10^{-5}]$, $\tau_{133} \in [8.30\times 10^4 L, 1.09\times 10^5 L] = 27.1\text{--}35.7\,v_{\max}$).
  - Heuristic linear-shift rescaling varying $\Omega_{133} = 1.27 \pm 0.005$ at fixed $\Omega_{122} = 1.29$: $6.42\times 10^{-6}$ with rounding band $[4.82\times 10^{-6}, 8.03\times 10^{-6}]$.
  - Joint two-digit rounding band varying both $\Omega_{122} = 1.29 \pm 0.005$ (noting Chesler's Fig. 5 caption also quotes $2\Omega_{122}=2.59$) and $\Omega_{133} = 1.27 \pm 0.005$: $[3.26\times 10^{-6}, 9.48\times 10^{-6}]$.
  - Explicitly noted the additional systematic omission of nonlinear metric backreaction from the finite-amplitude non-axisymmetric hairy black resonator ($|\mathcal{F}^{122}|\approx 0.70$).

---

## Additional Verification & Literature Accuracy Fixes Caught During Audit
1. **Corrected equation/footnote numbers against primary arXiv/ar5iv texts:**
   - Kim et al. (`arXiv:2305.08922`): corrected Sec. 1.5 fn. 19 $\to$ fn. 14; Sec. 3.1 Eqs. 3.11 & 3.13 $\to$ Eqs. 3.7, 3.9, 3.11; added exact references to Eq. 2.26 and Sec. 3.2 Eqs. 3.12–3.17.
   - Cardoso et al. (`arXiv:1312.5323`): corrected Robin BC Eqs. 2.22–2.24 $\to$ Eqs. 2.20–2.22; peak growth rate Eqs. 4.6 & 4.9 $\to$ Eqs. 4.7 & 4.10; explicitly stated the exact radial rescaling $R = \Delta_r R_{\tilde\omega\ell m}^{(-2)}$ relating Eq. (2) to `arXiv:1312.5323` Eq. (2.12).
2. **Corrected Schwarzschild–AdS$_4$ ($r_+=1, \ell=2$) benchmark attributions:** Replaced the misattribution of `3.0331-2.4042i` to Dias–Santos (`1302.1580`, which plots it without printing the digits) with direct citations to the opened primary tables: Cardoso–Lemos (`gr-qc/0105103`, Table 3: `3.033-2.404i` vector) and Michalogiorgakis–Pufu (`hep-th/0612065`, Table 1: `2.156-0.285i` scalar), verifying both in `verify.py` Sec. 2b.
3. **Strengthened Section 6 (Large-BH Spectral Gap):**
   - Computed exact $m=2/3$ scalar onset crossing: $R_+ = 0.456051, \Omega_H = 1.231951$ (replacing approximate `0.455`).
   - Verified the **vector $p=0$ sector** at $(R_+=1.00, \Omega_H=1.050)$ across $m=2,\dots,37$ (`verify.py` Sec. 6b), confirming all vector modes through $m=36$ are damped (crossing superradiant onset only at $m=37$), so the gap $3\le m \le 17$ is completely damped in **both** gravitational sectors.
   - Increased collocation resolution to $(N_x=72, N_z=60)$ for $R_+ \ge 4.0$ (`verify.py` Sec. 6c), refining $R_+=5.0$ from $2.1424\times 10^{-5}$ ($c_2=0.37716$) to the grid-converged $2.141211\times 10^{-5}$ ($c_2=0.37694$, verified against $N_x=88, N_z=70$).
