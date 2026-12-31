# Summary of Revisions for PC-004415 (Issue #14953)

This document lists each numbered reviewer request from Issue #14953 and explains precisely how it was addressed across `SOLUTION.md` and `verify.py`, together with old vs. new derivations, numerical values, and narrowed claims. Every numerical value reported below is reproduced directly by `python3 verify.py` (exit code `0`, `142.7s`).

---

## Request 1 — Correct the $J_c(0)$ Column of Table 2 (and the $\alpha \to -1^+$ Limit)

> *Reviewer request:* "Please correct the $J_c(0)$ column of Table 2 in `submission/SOLUTION.md` for negative $\alpha$: your `find_rs_Jc_h0` in `verify.py` gives about $0.0576, 0.0698, 0.0827, 0.0916, 0.1052$ and $0.1144$ for $\alpha = -0.90$ to $-0.25$, and the $\alpha \to -1$ limit is $\kappa_{\min}/2 = 0.05$ rather than $0$."

### Changes made
- **`SOLUTION.md` (`## Result` item 3, `## Derivation` Sec. 3, Table 2, `## Verification`):**
  - Added the analytical derivation of the zero-field RS instability $J_c(0)$ in `## Derivation` Sec. 3: at $h = 0$ ($x^* = 0, q = 0$), $m_{\min} + I_1(m_{\min})/I_2(m_{\min}) = \kappa_{\min}$ and $J_c(0) = I_2(m_{\min})^{-1/2}$. As $\alpha \to -1^+$, $P(\kappa) \to \delta(\kappa - \kappa_{\min})$ gives $I_1 \to m_{\min}^{-1}$, $I_2 \to m_{\min}^{-2}$, hence $2 m_{\min} = \kappa_{\min}$ and $\lim_{\alpha \to -1^+} J_c(0) = \kappa_{\min}/2 = 0.05000$ (matching the Wigner semicircle edge $\kappa_{\min} - 2 J = 0$ of the homogeneous harmonic Hessian).
  - Replaced every entry in the $J_c(0)$ column of Table 2 with the converged RS values directly computed and asserted by `verify.py` Suite 1:

| $\alpha$ | Old Table 2 $J_c(0)$ | New Table 2 $J_c(0)$ (`verify.py`) | $m_{\min}$ at $J_c(0)$ |
|---:|---:|---:|---:|
| $-1^+$ | $0$ | **$0.05000$** ($\kappa_{\min}/2$; $\alpha = -0.999 \to 0.050075$) | $0.05000$ |
| $-0.90$ | $0.0369$ | **$0.05759$** | $0.04755$ |
| $-0.75$ | $0.0598$ | **$0.06976$** | $0.04359$ |
| $-0.60$ | $0.0778$ | **$0.08268$** | $0.03932$ |
| $-0.50$ | $0.0886$ | **$0.09159$** | $0.03632$ |
| $-0.35$ | $0.1039$ | **$0.10522$** | $0.03165$ |
| $-0.25$ | $0.1137$ | **$0.11439$** | $0.02846$ |
| $-0.10$ | $0.1279$ | **$0.12811$** | $0.02363$ |
| $0.00$ | $0.13714$ | **$0.13714$** | $0.02043$ |
| $+0.15$ | $0.15046$ | **$0.15039$** | $0.01577$ |
| $+0.30$ | $0.16316$ | **$0.16316$** | $0.01139$ |
| $+0.60$ | $0.18668$ | **$0.18667$** | $0.00416$ |
| $+0.90$ | $0.20669$ | **$0.20656$** | $0.00036$ |
| $+1.125$ | $0.21828$ | **$0.21828$** | $0.00000$ |

- **Additional RS quadrature correction uncovered during the Table 2 audit (`verify.py` Suite 1 & Table 2/3):**
  - Auditing the RS special points $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$ revealed that the previous fixed-breakpoint $H$-quadrature and $m$-exponent $p = \max(2.5, 4/(\alpha+1))$ under-resolved the $m^{\alpha - 1/2}$ integrand singularity as $\alpha \to -1/2^+$ (and the $\delta\kappa^{\alpha - 3/2}$ singularity in $I_{2,\mathrm{edge}}$ near $\alpha = 0.60$), while Picard iteration stalled near $\alpha = 0.90$.
  - Upgraded `verify.py` Part 1 to singularity-free $\theta/x$ quadrature ($H = m x + x^3/6$, $x = \sqrt{2m}\tan\theta$, $x = \sqrt{2\delta\kappa}\tan\phi$) with 1D Brent root-finding in $\ln\sigma$, achieving $|\lambda_R| < 10^{-10}$ across all $\alpha$. Updated Table 2 $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$ and corner slopes accordingly:
    - $\alpha = -0.35$: $(0.1886, 1.59\times 10^{-1}) \to (\mathbf{0.20220, 1.544\times 10^{-1}})$
    - $\alpha = -0.25$: $(0.17873, 6.848\times 10^{-2}) \to (\mathbf{0.17955, 7.049\times 10^{-2}})$
    - $\alpha = -0.10$: $(0.16952, 2.838\times 10^{-2}) \to (\mathbf{0.16887, 2.952\times 10^{-2}})$
    - $\alpha = 0.00$: $(0.16760, 1.780\times 10^{-2}) \to (\mathbf{0.16762, 1.783\times 10^{-2}})$
    - $\alpha = +0.15$: $(0.16998, 8.567\times 10^{-3}) \to (\mathbf{0.16985, 8.593\times 10^{-3}})$
    - $\alpha = +0.90$: $(0.20669, 8.70\times 10^{-6}) \to (\mathbf{0.20669, 9.299\times 10^{-6}})$
    - Corner slope at $\alpha = 0.60$: $(dJ/dh)_{\mathrm{RS},\Lambda=0}$ updated from $+1.155$ to **$+1.2209$** (jump $-0.4286$, linearity $1.9990$); at $\alpha = 0.80$: $(dJ/dh)_{m=0} = +2.6094$ vs $(dJ/dh)_{\mathrm{RS},\Lambda=0} = +1.1114$ (jump $-1.4980$, linearity $1.9975$).

---

## Request 2 — Correct Eq. (13) and Result Item 4 (Remove Erroneous $(\alpha + 1)$ Factor)

> *Reviewer request:* "Please correct Eq. (13) and Result item 4: for $a - a_{\min}$ much larger than $w$ the whole normalised $\kappa$ distribution contributes, so the coefficient of $\ln(J/w)$ should be $(4/3) c_0 \chi_{\rm KH}$ without the factor $(\alpha+1)$, or show where that factor comes from."

### Changes made
- **`SOLUTION.md` (`## Result` item 4, `## Derivation` Sec. 4 Eqs. (12)–(14), Table 4, `## Verification`, `## Comparison with known results`):**
  - **Removed the erroneous factor $(\alpha + 1)$ from the coefficient of $\ln(J/w)$ in Eq. (13) and Result item 4.** The previous submission erroneously carried the edge density $P(\kappa_{\max}) = (\alpha + 1)/w$ (valid only for $a - a_{\min} \ll w$, Eq. (12)) across the whole $w$-interval.
  - **Derived the matched-asymptotic expansion in `## Derivation` Sec. 4:**
    - For $\epsilon = a - a_{\min} \ll w$, only $\delta\kappa = \kappa_{\max} - \kappa \le \epsilon/2$ contributes and $P(a) \propto \frac{\alpha+1}{w}(a - a_{\min})^2$.
    - For $w \ll a - a_{\min} \ll J$, the **entire normalized** distribution ($\int_0^w P_\delta(\delta\kappa)\,d(\delta\kappa) = 1$) contributes, giving $P(a) \simeq \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} J^{-2}(a - a_{\min})$ independent of $\alpha$.
    - Exact inner–outer matching at $y_* = J^{3/2}\bar{y}_*$ yields the corrected Eq. (13):
      $$J^2 \int_{a_{\min}}^{a_{\max}} \frac{P(a)}{(a - a_{\min})^2}\,da = \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}\left[\ln\!\left(\frac{J}{w}\right) + H_{\alpha+1} - 1 + \ln\!\left(\frac{1}{2}\sqrt{\frac{3}{2\bar{\chi}_{\mathrm{KH}}}}\right)\right] + C_{\mathrm{bulk}}^{\mathrm{KH}} + o(1),$$
      where $\alpha$ enters **only at $O(1)$** via the harmonic number $H_{\alpha+1} = \psi(\alpha + 2) + \gamma_E = -\int_0^1 (\alpha+1)(1-u)^\alpha \ln u\,du$.
  - **Verified directly in `verify.py` Suite 5b:** Multi-scale numerical quadrature of the exact double-well integral at $w/J = 10^{-2}, 10^{-3}, 10^{-4}, 10^{-5}$ across $\alpha \in \{-0.75, -0.50, 0.00, 1.00, 2.00, 4.00\}$ (a $20\times$ variation in $\alpha + 1$) matches the $\alpha$-independent slope $\frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}$ and the exact $H_{\alpha+1}$ shift to $\le 2.3\times 10^{-5}$.
- **Critical downstream correction & narrowed claim uncovered while verifying Request 2 (Eq. (14), Result item 4, Table 4, `verify.py` Suite 5):**
  - Derived the exact $t \to 0^+$ boundary-layer mapping of the pure-quartic double-well SK limit ($\kappa \equiv 0, J = 1$) onto the Ising SK scaling solution (Pankov, arXiv:cond-mat/0512253; $\alpha_{\mathrm{SK}} = 0.301047, c_{\mathrm{SK}} = 0.453213$), yielding Eq. (14):
    $$\bar{c}_0 = \frac{\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}}}{6\bar{\chi}_{\mathrm{KH}}} \approx 0.1668 \quad (\text{replacing the earlier finite-}y\text{ estimate } 0.095), \qquad \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} = \frac{2}{9}\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}} \approx 0.06045.$$
  - **Withdrew the previous finite-$K$ Table 4 estimates $J_{\mathrm{GD},2}/\kappa_{\min} = 4.386, 16.326, 34.696$ (at $r = 1.2, 1.5, 2.0$) and the previous Suite 5b claim that $r = 1.5, J = 2.60$ is in the re-entrant GOE phase.** A direct $K$-refinement audit (`verify.py` Suite 5) showed that at $r = 1.5, J = 2.60$ ($J/w = 52$), a coarse constant-$g$ tail at $K = 22$ gives $\Lambda_{\mathrm{edge}} = -1.02924$ solely because of a nonzero finite-$K$ pseudogap floor $P_{\mathrm{full}}(0) > 0$; refining to $K = 48$ flips $\Lambda_{\mathrm{edge}}$ to $+0.13767$, and resolving the $t^{-1/2}$ double-well tail yields strictly positive $\Lambda_{\mathrm{edge}} = +0.77056, +0.72125, +0.67136$ at $J = 0.85, 2.60, 5.00$ ($J/w = 17, 52, 100$).
  - Because the true continuum log slope $\approx 0.06045$ is small while $1 - C_{\mathrm{bulk}}^{\mathrm{KH}} \approx 0.96$, the re-entrant gapped DIAG $\to$ GOE crossing $J_{\mathrm{GD},2}$ is now stated consistently with Eq. (13)–(14) as an **asymptotic continuum prediction** at exponentially large coupling ratio $J_{\mathrm{GD},2}/w \sim e^{15.8 - (H_{\alpha+1} - 1)} \sim O(10^6\text{--}10^7)$ (for $\alpha = 0$), rather than $O(35\,w)$.

---

## Request 3 — Uniqueness of the Fixed Point $R(c, \alpha) = c$ in Theorem 1

> *Reviewer request:* "Please either prove uniqueness of the fixed point $R(c, \alpha) = c$ in Theorem 1 (the Intermediate Value Theorem gives existence only, and $R$ is not obviously decreasing in $c$) or state uniqueness as a numerical observation over the tested $\alpha$."

### Changes made
- **`SOLUTION.md` (`## Result` item 1, `## Which open part` item 1, `## Derivation` Sec. 2 Theorem 1, Table 1, `## Verification`):**
  - Narrowed the analytical claim in Theorem 1 so that the Intermediate Value Theorem establishes **existence** of at least one fixed point $c_*(\alpha) \in (0, c_{\mathrm{crit}}(\alpha))$ for all $\alpha \in (-1, 1/2)$ (also adding the Schrödinger-operator transformation $V_{\mathrm{eff}}(z; c) = \frac{1}{4}(\frac{z}{2} + 2c\mathcal{M}_0)^2 - \frac{1}{4} + c\mathcal{M}_0' > \frac{z^2}{16} - \frac{1}{4}$ to prove $\theta_0(c) > 0$ for all $c > 0$).
  - Explicitly stated **uniqueness as a numerical observation over all tested $\alpha \in \{-1^+, -0.90, -0.75, -0.60, -0.50, -0.25, 0.00, +0.25, +0.40\}$**, explicitly noting that $R(c, \alpha)$ is **not** decreasing in $c$ for $\alpha \lesssim 0$ ($\partial_c R > 0$ at small $c$, reaching $+0.3635$ as $\alpha \to -1^+$).
- **`verify.py` (Suite 2b) & Table 1:**
  - Added a dense 30-point scan of $R(c, \alpha)$ and $g_\alpha(c) = R(c, \alpha) - c$ across $c \in [0.002, 0.148]$ ($c_{\mathrm{crit}}(-1^+) = 0.15250$) for all 9 tested $\alpha$ values, reporting $\max_c \partial_c R \in [-0.2586, +0.3635] < 1$, $\max_c \partial_c(R - c) \le -0.6365 < 0$, and confirming exactly `1` zero crossing in every tested case.

---

## Additional Consistency, Reproducibility, and Citation Audits

- **Full reproducibility in `verify.py` & verbatim stdout in `SOLUTION.md`:** Expanded `verify.py` (pure Python 3 + `numpy` + `scipy`, single-threaded BLAS, $\le 24$ workers, zero network calls) so it reproduces **every** row of Tables 1–4, the two-sided $\alpha = 0$ continuum bracket ($J_{\mathrm{end}} = 0.16331 \pm 0.00016$), the two-sided $m \equiv 0$ bracket ($1/\bar{\chi}_0 \in [2.410, 2.603]$ at $K = 90$, replacing the overly tight $2.551 \pm 0.004$ uncertainty), and all finite-field points in Table 3 (eliminating the previous $\alpha = 0.60$ non-monotonic wiggle between $0.50\,h_{\mathrm{sp}}$ and $0.70\,h_{\mathrm{sp}}$ and clarifying the $O(10^{-5})$ finite-$K$ tail-step offset at the smallest $h > 0$ points). Embedded the complete verbatim stdout of `verify.py` (`142.7s`, exit code `0`) in `## Verification`.
- **Literature verification (`## Sources`, `## Derivation` Sec. 1):** Downloaded and inspected the LaTeX sources of all cited arXiv papers (`2611.27564`, `2106.16221`, `2012.11558`, `2607.23603`, `cond-mat/0512253`) plus GitHub Issue #13611. Corrected the equation-number references for Folena & Urbani (`arXiv:2106.16221v3`: missing factor of $2$ in the Burgers drift of Eq. (9) and sign of the double-well replicon term in Eq. (12); Eq. (8) Fokker–Planck already carries the minus sign), added the DOI `10.1103/wtds-jlcz` for Suda, Lerner & Bouchbinder (`arXiv:2607.23603`), and added Pankov (`arXiv:cond-mat/0512253`, DOI `10.1103/PhysRevLett.96.197204`) to `## Sources`.
