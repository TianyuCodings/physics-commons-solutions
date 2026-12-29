# Changes in Revision of PC-000031 (Issue #11845)

This document details how each reviewer request on `OpenRSI-Foundation/physics-commons#11845` (PC-000031 / PC-31), together with additional mathematical and citation corrections uncovered during a full audit of the previous submission, has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## 1. Reviewer Request 1: Correction of Fixed-Radius ($r > M$) Exterior Tails in Theorem 2

**Reviewer request:**
> 1. Please correct the fixed-radius tails in Theorem 2 (and the last step of its proof), since the boundary-layer profiles are only valid for $r - M$ of order $1/v$: with $a = \sqrt{e^2 - m^2 - \ell^2/r^2}$ and $\alpha$ its value at $r = M$, our leading-order calculation gives $N^v \sim \frac{4\pi M}{(r-M)^2 v^2}\int \frac{\alpha(e+a)}{a} F_0 \ell\,d\ell$, and $T_{rr} \sim \frac{4\pi M r}{(r-M)^3 v^2}\int \frac{\alpha(e+a)^2}{a} F_0 \ell\,d\ell$, which differ from the stated formulas at every fixed $r > M$ (for $e = 2$, $m = 0$, $\ell = 1.5M$, $r = 2M$ by factors of about $0.83$ and $1.92$).

### Before (previous submission)
The previous submission extrapolated the $O(1/v)$ boundary-layer profiles $(1 + \xi)^{-2}$ and $v(1 + \xi)^{-3}$ (where $\xi = \frac{v(r - M)}{2 M^2}$) directly to fixed $r > M$ by taking $\xi \to \infty$, stating:
$$N^v_{\mathrm{old}}(v, r) \sim \frac{4 M^4 N^v_\infty[f_0]}{(r - M)^2 v^2} = \frac{4\pi M}{(r - M)^2 v^2}\int_0^{\ell_{\mathrm{crit}}}(\mathfrak e + \alpha(\ell))\,\mathcal F_0(\ell)\,\ell\,d\ell,$$
$$T_{rr,\mathrm{old}}(v, r) \sim \frac{8 M^6 C_{vv}[f_0]}{(r - M)^3 v^2} = \frac{4\pi M^2}{(r - M)^3 v^2}\int_0^{\ell_{\mathrm{crit}}}(\mathfrak e + \alpha(\ell))^2\,\mathcal F_0(\ell)\,\ell\,d\ell.$$
That extrapolation was valid only in the overlap regime $1/v \ll r - M \ll M$, because it replaced both $r$ by $M$ and $a(r, \ell) = \sqrt{\mathfrak e^2 - \mathfrak m^2 - \ell^2/r^2}$ by $\alpha(\ell) = a(M, \ell)$, yielding the wrong prefactor at every fixed $r > M$ and even the wrong large-$r$ power ($r^{-3} v^{-2}$ instead of $r^{-2} v^{-2}$) for $T_{rr}$.

### After (revised `SOLUTION.md` and `verify.py`)
1. **Corrected formulas in `## Result` (Theorem 2) and full derivation in `## Derivation` (Sec. 3, Step 4):**
   Without making the $r - M = O(1/v)$ approximation, Step 4 solves the exact fixed-$r$ characteristic arrival time $v_{\mathrm{out}}(r; \mathfrak e - \delta, r_0) = \frac{2 M \alpha(\ell)}{\delta} + O_{r, r_0, \ell}(\log\delta^{-1})$ (verifying identical cancellation of the $1/\eta$ cutoff divergence between inner and outer legs), computes $\left|\partial E/\partial r_0\right|_{v, r} = \frac{2 M \alpha(\ell)}{v^2}\frac{p^v_0}{|p^r_0|}(1 + O(v^{-1}\log v))$, and applies Hamilton's exact fixed-$r$ outgoing momentum and Jacobian
   $$p_r(r, \mathfrak e) = \frac{r(\mathfrak e + a(r, \ell))}{r - M}, \qquad \left.\frac{\partial p_r}{\partial E}\right|_{r, E = \mathfrak e} = \frac{r^2(\mathfrak e + a(r, \ell))}{(r - M)^2 a(r, \ell)},$$
   recovering the reviewer's exact leading-order formulas (together with the companion moments $N^r$, $T^{rr}$, and $S$):
   $$N^v(v, r) = \frac{4\pi M}{(r - M)^2 v^2}\int_0^{\ell_{\mathrm{crit}}}\frac{\alpha(\ell)\big(\mathfrak e + a(r, \ell)\big)}{a(r, \ell)}\,\mathcal F_0(\ell)\,\ell\,d\ell\left(1 + O\!\left(\frac{\log v}{v}\right)\right),$$
   $$T_{rr}(v, r) = \frac{4\pi M r}{(r - M)^3 v^2}\int_0^{\ell_{\mathrm{crit}}}\frac{\alpha(\ell)\big(\mathfrak e + a(r, \ell)\big)^2}{a(r, \ell)}\,\mathcal F_0(\ell)\,\ell\,d\ell\left(1 + O\!\left(\frac{\log v}{v}\right)\right),$$
   $$N^r(v, r) = \frac{4\pi M}{r^2 v^2}\int_0^{\ell_{\mathrm{crit}}}\alpha(\ell)\,\mathcal F_0(\ell)\,\ell\,d\ell\,(1 + o(1)), \qquad T^{rr}(v, r) = \frac{4\pi M(r - M)}{r^3 v^2}\int_0^{\ell_{\mathrm{crit}}}\alpha(\ell)\,a(r, \ell)\,\mathcal F_0(\ell)\,\ell\,d\ell\,(1 + o(1)),$$
   $$S(v, r) = \frac{4\pi M}{r(r - M)v^2}\int_0^{\ell_{\mathrm{crit}}}\frac{\alpha(\ell)\,\mu^2(r)}{a(r, \ell)}\,\mathcal F_0(\ell)\,\ell\,d\ell\,(1 + o(1)).$$
2. **Smooth overlap matching & unchanged Raychaudhuri focusing integral (Sec. 3, Steps 4–5):**
   - As $r \to M^+$ ($1/v \ll r - M \ll M$), $a(r, \ell) \to \alpha(\ell)$ and $r \to M$, matching Step 3's $\xi \to \infty$ boundary-layer asymptotics identically.
   - At large fixed $r$ ($M \ll r \ll v$), both $N^v$ and $T_{rr}$ decay as $O(r^{-2} v^{-2})$, and $4\pi r^2 N^r$ is $r$-independent at leading order (consistent with number conservation).
   - Splitting $\int_M^\infty 4\pi r T_{rr}^{\mathrm{lin}}\,dr$ at $r = M + M v^{-1/2}$ shows rigorously that the outer region $[M + M v^{-1/2}, \infty)$ contributes $O(v^{-1}) \to 0$, so the limiting test-field Raychaudhuri focusing integral $4\pi M^3 C_{vv}[f_0]$ is completely unchanged.
3. **Direct numerical verification in `verify.py` (Check 2c):**
   Using exact backward characteristics and exact phase-space integrals (no boundary-layer approximation), Check 2c confirms every formula and reproduces the reviewer's benchmark ratios:
   - **Reviewer benchmark ($\mathfrak e = 2.0$, $\mathfrak m = 0.0$, $\ell = 1.5M$, $r = 2.0M$):** $\alpha = 1.322876$, $a(2M) = 1.854050$, theoretical new/old ratios $N^v_{\mathrm{new}}/N^v_{\mathrm{old}} = 0.827563$ ($\approx 0.83$) and $T_{rr,\mathrm{new}}/T_{rr,\mathrm{old}} = 1.919703$ ($\approx 1.92$). Direct phase-space integration gives:
     - $v = 10^3$: `N^v/new = 1.040082` (vs old `0.860733`), `T_rr/new = 1.037057` (vs old `1.990842`), `N^r/new = 1.039842`, `T^rr/new = 1.036581`, `S/new = 1.043115`;
     - $v = 10^4$: `N^v/new = 1.004877` (vs old `0.831599`), `T_rr/new = 1.004590` (vs old `1.928514`), `N^r/new = 1.004854`, `T^rr/new = 1.004544`, `S/new = 1.005165`;
     - $v = 10^5$: `N^v/new = 1.000583` (vs old `0.828045`), `T_rr/new = 1.000554` (vs old `1.920767`), `N^r/new = 1.000581`, `T^rr/new = 1.000550`, `S/new = 1.000611`.
   - **Additional fixed-$r$ checks at $v = 10^5$:**
     - $(\mathfrak e = 2.0, \mathfrak m = 0.0, \ell = 1.0M, r = 2.0M)$: new/old = `0.943424` ($N^v$), `1.990208` ($T_{rr}$); direct/new = `1.000820` ($N^v$), `1.000784` ($T_{rr}$).
     - $(\mathfrak e = 2.0, \mathfrak m = 0.5, \ell = 1.2M, r = 1.5M)$: new/old = `0.921496` ($N^v$), `1.477925` ($T_{rr}$); direct/new = `1.000683` ($N^v$), `1.000631` ($T_{rr}$).
     - $(\mathfrak e = 2.0, \mathfrak m = 0.5, \ell = 1.2M, r = 4.0M)$: new/old = `0.883205` ($N^v$), `3.927510` ($T_{rr}$); direct/new = `1.000999` ($N^v$), `1.000978` ($T_{rr}$).
   - **Full $\ell$-integral over $[0.2M, 1.8M]$ ($\mathfrak e = 2, \mathfrak m = 0, r = 2M, v = 2\times 10^4$):** `N^v/new = 1.003167` (vs old `0.899788`), `T_rr/new = 1.003005` (vs old `1.970299`).
   - **Overlap matching as $r \to M^+$:** at $r - M = 0.01M$, fixed-$r$ / boundary-layer = `0.992518` ($N^v$), `1.007467` ($T_{rr}$); at $r - M = 0.001M$, `0.999229` ($N^v$), `1.000739` ($T_{rr}$).

---

## 2. Reviewer Request 2: Linear Test-Field Scope vs. Heuristic / Numerical Nonlinear Extensions

**Reviewer request:**
> 2. Please present the metric jump, the failure of uniform $C^0$ convergence, and the persistence of these effects under backreaction (Theorems 2 and 5, and the statements about massive atmospheres drawn from Theorem 1) as linear test-field results with a heuristic or numerical nonlinear extension rather than as proved for the coupled Einstein-Maxwell-Vlasov system, or else supply a nonlinear proof controlling the backreaction in the $O(1/v)$ layer.

Because a rigorous global nonlinear PDE proof controlling coupled metric/Maxwell/Vlasov backreaction inside the shrinking $O(1/v)$ boundary layer as $v \to \infty$ is not established here, we have thoroughly revised **all** sections (`## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`) to draw an unambiguous boundary between proved theorems and heuristic/numerical nonlinear extensions:

1. **Theorem 1 (Fixed-RN Test-Particle Dichotomy vs. Massive Atmospheres):**
   - *Before:* Claimed to show that the non-decaying massive atmosphere allowed in `2402.10190` Conjectures 2–3 does not obstruct asymptotic exterior dispersion in the single-species super-extremal charge regime.
   - *After:* Restated strictly as a **linear test-particle** theorem on fixed RN exteriors ruling out test-particle bound orbits and test-field static massive atmospheres for $\mathfrak e Q \ge \mathfrak m M$. The implication for coupled EMV massive exterior dispersion is moved into an explicitly labeled **Heuristic / numerical nonlinear extension (open for coupled EMV)**, noting Check 5b ($\mathfrak m = 0.5 < \mathfrak e = 2.0$) while explicitly cautioning that Theorem 1 does not control coupled backreaction or rule out nonlinear massive atmospheres / large-amplitude relativistic self-gravitating shells with $Q_{\mathrm{shell}} < M_{\mathrm{shell}}$ (cf. East `arXiv:2511.20567`).
2. **Theorem 2 (Linear Test-Field Extremal RN Layer & First-Order Linearized Bondi Jump):**
   - *Before:* Presented the Raychaudhuri metric jump and refutation of uniform $C^0$ convergence up to $\mathcal H^+$ as applying to generic extremal charged-Vlasov evolutions in general.
   - *After:* Restated strictly as a **linear test-field** theorem on fixed extremal RN, with the Bondi-gauge jump formulated explicitly for the **first-order linearized / test-field** Bondi factor $b^{(1)}$ solving $\partial_r\log b^{(1)} = 4\pi r T_{rr}^{\mathrm{lin}}$. Persistence of the metric jump and failure of uniform $C^0$ convergence in the coupled nonlinear EMV system are moved into an explicitly labeled **Heuristic / numerical nonlinear extension (open for coupled EMV)**, noting that backreaction enters at leading $O(1)$ order inside the $O(1/v)$ layer and citing Proposition 5 and finite-time numerical evidence (Checks 5b, 5d, $v \le 90$).
3. **Theorem 3 (Fixed Subextremal RN Linear Test-Field Transient):**
   - Explicitly scoped to the **linear test-field** charged Vlasov equation on fixed subextremal RN, with Check 5c labeled as the corresponding numerical nonlinear extension.
4. **Theorem 4 (Coupled Nonlinear EMV in Restricted Bouncing-Beam Class):**
   - Clearly distinguished as our single **coupled nonlinear EMV** theorem, restricted to the time-symmetric bouncing-beam Banach space around Kehle–Unger's critical data where all matter crosses $\mathcal H^+$ in finite advanced time (no late-time $O(1/v)$ boundary layer).
5. **Former Theorem 5 $\to$ Proposition 5 (Formal Autonomous Self-Similar Reduction — Heuristic Nonlinear Model):**
   - *Before:* Presented as "Theorem 5" and asserted in its proof that nonlinear backreaction preserves both $b_{\mathcal H^+} = B(0) < 1$ and $T_{rr}|_{\mathcal H^+} \propto v$.
   - *After:* Reframed as **Proposition 5 (Formal Autonomous Self-Similar Boundary-Layer Reduction — Heuristic Nonlinear Model)**, stating explicitly that it is a formal leading-order matched-asymptotic scaling reduction (not a proof of global nonlinear existence, stability, or asymptotic persistence of solutions in coupled EMV), noting that $O(\varepsilon^2)$ shifts in the saddle eigenvalue $\lambda_+$ could modulate late-time dynamics over $s = \ln v$, and labeling Checks 5a–5d strictly as finite-time ($v \le 90$) numerical nonlinear PDE evidence.
6. **`## Which open part` and `## Comparison with known results`:**
   - Rewritten to list three explicit open coupled nonlinear EMV problems: (i) nonlinear PDE control of coupled backreaction in the $O(1/v)$ layer as $v \to \infty$, (ii) rigorous proof of nonlinear massive exterior dispersion for $\mathfrak e Q > \mathfrak m M$, and (iii) global existence and $C^1$ regularity of the codimension-one threshold hypersurface in the unrestricted moduli space with generic exterior tails.

---

## 3. Additional Mathematical, Verification, and Citation Corrections

During the full proof and literature audit, we also identified and fixed the following errors from the previous submission:

1. **Two algebraic corrections in Proposition 5 (formerly Theorem 5), verified in new Check 5-pre:**
   - **Rescaled Vlasov density & source term:** The previous ansatz $f(v, r, p_r, \ell) = \tilde f(s, X, P, \ell)$ omitted the Jacobian factor $v$ in $dp_r = v\,dP$ (since the filament width is $\Delta p_r = O(1) \implies \Delta P = O(1/v)$). Defining the $O(1)$ measure density $\tilde g(s, \tilde X, P, \ell) \doteq v\,f(v, M + \tilde X/v, v P, \ell)$ yields $f\,dp_r = \tilde g\,dP$ and the exact autonomous transport equation
     $$\partial_s \tilde g + \{\tilde g, \mathcal H_{\mathrm{ss}}\}_{\tilde X, P} = \tilde g,$$
     for which Theorem 2's linear boundary-layer filament is an exact stationary distributional solution (verified to machine precision `6.66e-16` in Check 5-pre).
   - **Leading-order $O(v^{-1})$ matter terms in the metric-aspect constraint:** The previous derivation dropped $-4\pi r a T_{rr}$ and $-4\pi r S$ from $\partial_r a$, even though both are $O(v^{-1})$ — the exact same leading order as $\partial_r a = v^{-1}\partial_{\tilde X} A_{\mathrm{sc}}$! Using the exact radial identity $\partial_r(r a b) = b(1 - q^2/r^2 - 4\pi r^2 S)$ yields the corrected leading-order constraint
     $$\partial_{\tilde X}\big(B A_{\mathrm{sc}}\big) = B\left(\frac{2(\tilde X - \tilde q)}{M^2} - \mathcal S\right).$$
     Feeding Theorem 2's linear filament (Raychaudhuri amplitude $\varepsilon = 4\pi M^3 C_{vv}[f_0]$) into this corrected system produces exact horizon-accretion consistency $c_q - c_r = \frac{M^2}{2}\mathcal S(0)$, a purely rational $O(\varepsilon)$ metric product $B A_{\mathrm{sc}}(Y) - 2 c_r = \frac{Y^2}{M^2}(1 - \frac{4\varepsilon M^2}{2 M^2 + Y}) + O(\varepsilon^2)$ (all logarithmic terms cancel), and a vanishing $O(\varepsilon)$ shift in the saddle eigenvalue ($|\lambda_+ - 1|/\varepsilon \le 2.25\times 10^{-7}$ at $\varepsilon = 10^{-6}$, Check 5-pre).
2. **Theorem 3 error order and direct transient verification:**
   - Corrected the relative error term in Theorem 3's horizon profiles $N^v|_{\mathcal H^+}$ and $T_{rr}|_{\mathcal H^+}$ from $O(\kappa)$ to $O(\kappa\log\kappa^{-1})$ (inherited from $\kappa v_{\mathrm{hit}} = \ln\frac{s}{s-1} + O(\kappa\log\kappa^{-1})$).
   - Added a direct exact-characteristic transient check at $\Delta Q = 10^{-5}$ ($\kappa = 0.004432$) in Check 3 of `verify.py`: at $\kappa v \in \{0.40, \ln 2, 1.50\}$, `N^v/pred = 0.976–0.978` and `T_rr/pred = 0.972–0.974`, matching the $O(\kappa\log\kappa^{-1}) \approx 0.024$ correction.
3. **Verified primary-source numbering & URLs (`## Sources`):**
   - Verified directly against the extracted arXiv LaTeX/HTML sources and EMS Press PDF:
     - `arXiv:2402.10190v1`: corrected `Remark 1.6` $\to$ `Remark 1.12`, `Eqs. (3.44)–(3.45)` $\to$ `Eqs. (3.69)–(3.70)`, `Def. 5.1` $\to$ `Definition 5.3`, `Prop. 5.1` $\to$ `Proposition 5.5`, `Lemma 5.1` $\to$ `Lemma 5.8`, `Prop. 5.2` $\to$ `Proposition 5.30`, and `Sec. 5.7.3` $\to$ `Sec. 5.7.4`.
     - `arXiv:2603.10378v1`: verified exact references to Theorems I–IV, Conjecture 1.18, Theorem 1.19, Sec. 1.2.4.2, Conjecture 1.25, and Sec. 1.2.5.2.
     - Oberwolfach Report No. 36/2024 (Unger, *Extremal critical collapse*, pp. 2096–2098, DOI `10.4171/OWR/2024/36`): opened and verified the actual PDF at `https://ems.press/content/serial-article-files/50049` (recording that `.../PC-000031/50049` returned HTTP 404).
4. **`verify.py` updates and clean end-to-end execution:**
   - Added Check 2c (fixed-$r$ tails across 4 parameter sets, $\ell$-integral, and $r \to M^+$ overlap matching), Check 3 direct transient profile check, and Check 5-pre (corrected Proposition 5 checks).
   - Vectorized CIC deposition via `np.bincount` and tuned quadrature tolerances so the complete script passes under `python3 -W error` with exit code `0` and zero warnings in `185.4s` (`3m 6s`, well under the 5-minute limit).
