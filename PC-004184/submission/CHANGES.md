# Summary of Revisions for PC-004184 (Issue #14949)

This revision addresses both numbered reviewer requests on GitHub Issue `#14949` and corrects several algebraic, numerical, and bibliographic issues identified during a full audit against the primary arXiv sources.

---

## Reviewer Request 1

> *"Please either restrict the claim in Result and Core Finding 2 (SOLUTION.md, section 2) to the insertion topologies you actually estimate, dropping the refutation of Narozhny's scaling for the full polarization operator, or give the estimate for all 4-loop topologies including vertex corrections. Suite 3 of verify.py imposes the causal cutoff by hand, so its slopes do not test that step."*

### How Request 1 Was Addressed

1. **Strict Scope Restriction & Removal of Full-$\Pi$ Refutation (`SOLUTION.md`: `## Result`, Core Finding 2, Regime Table, `## Which open part`, `## Derivation` Sec. 2, `## Comparison with known results`):**
   - **Dropped** the claim to refute Narozhny's conjectured $g_l = \alpha\chi_l^{2/3}$ scaling for the **full** 4-loop+ photon polarization operator $\Pi_{1,2}$.
   - **Dropped** the unverified one-sentence claim extending the same $g_\Pi$ bound to $r$-bubble photon ladder exchanges across the $e^+e^-$ loop (previous `SOLUTION.md` line 18 and line 103).
   - **Restricted** all claims in `## Result`, Core Finding 2, `## Which open part`, `## Derivation` Sec. 2, and `## Comparison with known results` strictly to **single-leg $r$-bubble electron self-energy insertions onto one internal fermion leg of the 1-loop photon polarization operator $\Pi_{1,2}$** (denoted $\delta\Pi_{1,2}^{(r+2,\text{1-leg})}$, the direct $(r+2)$-loop generalization of Narozhny's 3-loop diagram `(3c)`).
   - **Explicitly enumerated** the uncomputed 4-loop+ topologies that remain open for the full polarization operator:
     1. $r$-bubble ladder exchanges across the $e^+e^-$ loop;
     2. crossed-photon (non-planar) exchanges;
     3. genuine 1PI vertex-correction topologies (whose 1-loop building block scales as $\alpha\chi^{2/3}$, Ref. [8]);
     4. 2-loop internal polarization bubbles; and
     5. field-induced 3-photon splitting/triangle subdiagrams (nonzero in a CCF since the background breaks Furry's theorem, Ref. [10]).
   - Narrowed the Regime II statement in `## Result` and the Regime Table to state that *within the single-leg $r$-bubble insertion subclass*, corrections remain perturbative in $g_\Pi = \alpha\chi_l^{1/3} = \sqrt{\alpha g_l} \ll 1$, while leaving the scaling of the remaining 4-loop+ topologies open.

2. **Cutoff-Free Off-Shell Derivation & Direct $\mu_1$-Contour Verification (`SOLUTION.md` Sec. 2; `verify.py` Suite 3):**
   - **Old derivation & Suite 3:** Imposed $\theta(s_1 - \tilde s_{\rm in})$ via an explicit upper integration cutoff $\sigma_{\max} = \hat S u_{\rm in}^{1/3}/(1+u_{\rm in})$ (and lower cutoff $\sigma_0$) on a pole-approximated model integral in `verify.py` Suite 3, which did not test the causal truncation step itself. (Previous `SOLUTION.md` line 97 also contained an extraneous $(1+u_{\rm in})$ factor in the inner phase variable $\omega_{\rm in} = s/(1+u) = \sigma/(m^2 u^{1/3}\chi_1^{2/3})$.)
   - **New zero-cutoff derivation (`SOLUTION.md` Sec. 2):** Starts directly from the unapproximated off-shell $r$-bubble electron self-energy $\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1,\chi_1)$ ($\mu_1 = p_1^2 - m^2$) of Mironov & Fedotov (`arXiv:2109.00634` [6], Eq. (26c)), retaining both the $\tilde{\mathcal{J}}_{1,2}$ ($\propto \lambda$) term and the off-shell $\mu_1$-linear $\mathcal{J}_{1,2}$ term $-\frac{u^2+u+2}{2u(1+u)}\frac{\mu_1}{m^2}$. Wrapping the $\lambda$-integral around the exact UHP branch cut $\lambda = \lambda_*(\mu_1,u) + iy$ ($\lambda_* = -\frac{u^2}{1+u} + \frac{u}{1+u}\frac{\mu_1}{m^2}$) requires **zero cutoffs** and yields, via double Wick rotation for $m^2\chi_1^{1/3} \ll |\mu_1| \ll m^2\chi_1$ and all $r \ge 2$:
     $$\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1) \simeq i\,\frac{(-1)^r\,\mathcal{I}_r}{2\pi r(r-1)}\,\frac{\alpha^{r+1}\chi_1^r m^{2r}}{(-i\mu_1)^{r-1}}, \qquad \mathcal{I}_r \equiv \sum_{j=1}^2 \int_0^\infty \frac{d\kappa}{\kappa^{r+1}}\,[\pi_j^{\rm E}(0,\kappa)]^r,$$
     with strictly convergent constants $\mathcal{I}_2 = 0.07567199$ ($I_1 = 0.02106064$, $I_2 = 0.05461135$), $\mathcal{I}_3 = 0.00581180$ ($I_1 = 0.00111521$, $I_2 = 0.00469658$), and $\mathcal{I}_4 = 0.00049735$. Exact Bromwich inversion over $\mu_1$ then derives $\delta K_e^{(r)}(s_1, \chi_1) \to \frac{(-1)^r\mathcal{I}_r}{2\pi r(r-1)\,r!}\alpha^{r+1}\chi_1^{r/3}\hat S^r$ ($r \ge 2$) directly, without imposing any proper-time cutoff by hand.
   - **New Suite 3 in `verify.py`:** Replaces the old hand-cut model integral with:
     1. High-precision computation of $\mathcal{I}_{2,3,4}$;
     2. An independent Minkowski-UHP vs Euclidean cross-check of the off-shell self-energy $\mathcal{M}_{V^{(2)}}^{(2)}(+i\chi_1^{2/3} m^2, 10^7)$ (agreement to relative error $4.95\times 10^{-6}$);
     3. **Direct cutoff-free numerical contour integration** of $\delta K_e^{(r)}(s_1, \chi_1) = i\int_{-\infty+i\eta}^{\infty+i\eta} \frac{d\mu_1}{2\pi} \frac{e^{-i\mu_1 s_1}}{\mu_1^2}\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1, \chi_1)$ along $\mu_1 = (\chi_1^{2/3}/\hat S)(\xi+i)$ using the unapproximated Minkowskian UHP $\mathcal{M}_{V^{(2)}}^{(r)}(\mu_1,\chi_1)$ (using the overflow-free Airy connection evaluator `fp_lhp_exact`) with **no** $\sigma_{\max}$, **no** $\sigma_{\min}$, **no** $\theta(s_1 - \tilde s_{\rm in})$, and **no** pole approximation on $\Pi_j$.
   - **Old vs New Suite 3 numbers:**
     - Old (hand-imposed $\sigma_{\max}$ model over $[10^3, 10^9]$): $r=1$ slope `0.4211`, $r=2$ slope `0.6730`, $r=3$ slope `1.0002`, dressed $r=2$ slope `0.6730`.
     - New (direct zero-cutoff $\mu_1$-contour integral over $[10^9, 10^{11}]$): $r=1$ slope `0.3988` ($1/3 + \mathcal{O}(1/\ln\chi_1)$), $r=2$ slope `0.6788` (ratio to analytic asymptote `0.9150` at $10^9$ and `0.9674` at $10^{11}$, analytic $2/3 = 0.6667$), $r=3$ slope `1.0082` (ratio to analytic asymptote `0.9464` at $10^9$ and `0.9828` at $10^{11}$, analytic $1.0000$), dressed-pole $r=2$ slope `0.6787` (shift in $\hat S = 0.0026 \ll 1$).

---

## Reviewer Request 2

> *"Please remove the Regime IV plateau and birefringence values as physical results (Core Finding 4 and the regime table), or present them only as properties of the bare-vertex truncation, unless you show vertex corrections do not change them. By your own estimate the Ward–Takahashi residual is of order one from $\chi \sim 10^{10}$, while Regime IV starts at $2.6\times 10^{12}$."*

### How Request 2 Was Addressed

1. **Removed Regime IV Plateau, Vanishing Dichroism, and Constant Birefringence as Physical QED Predictions (`SOLUTION.md`: `## Result`, Core Finding 4, Regime Table, `## Which open part`, `## Derivation` Sec. 3(b), `## Comparison with known results`; `verify.py` Suites 5–6):**
   - Removed all claims that the $\eta_q \gg 1$ damping-quenching plateau ($-2.300115\times 10^5\,m^2$), vanishing dichroism ($\operatorname{Im}\Pi_2^{\rm DS}/\operatorname{Im}\Pi_1^{\rm DS} \to 1$), or constant birefringence splitting ($+2.196448\times 10^5\,m^2$) are physical QED predictions.
   - Reframed these asymptotics **explicitly and exclusively as mathematical asymptotic properties of the uncontrolled bare-vertex transverse-projected truncation itself** evaluated outside its domain of validity ($\chi_l \ge \chi_{\rm WTI} = 3.92\times 10^9$), useful solely as a diagnostic benchmark for future vertex-corrected resummations, and explicitly stated that $\mathcal{O}(1)$–$\mathcal{O}(10^4)$ unresummed 1PI ladder/transverse-vertex (Chudakov dipole) corrections are expected to alter both the attenuation plateau and refractive splitting in physical QED.
   - Restructured the Regime Map in `## Result` (and Suite 6 of `verify.py`) to cleanly partition the high-$\chi$ plane into:
     - **Controlled bare-vertex domain** ($\chi \ll \chi_{\rm WTI} = 3.92\times 10^9$, where $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| < 1$): Regimes **I** (perturbative), **II** (electron bubble breakdown, $g_\Pi \ll 1$ for 1-leg insertions), and **IIIa** (coupled bare-vertex DS with $|\text{WTI}|/|\Pi_1| < 1$);
     - **Uncontrolled bare-vertex truncation extrapolations** ($\chi \ge \chi_{\rm WTI}$, marked with $*$): Regime **IIIb$^*$** (photon WTI breakdown, $|\text{WTI}|/|\Pi_1| \in [1, 14]$) and **IV$^*$** (bare-vertex truncation asymptotics ONLY, $\chi \gtrsim 2.60\times 10^{12}$, $|\text{WTI}|/|\Pi_1| \gtrsim 14\text{–}10^6$, NOT physical QED).
   - Clarified why the bare-vertex electron attenuation coefficient $B^{(0)} = 1.365531$ ($Z=1$) / $1.368823$ (full 1-loop $Z$) is insensitive to photon WTI breakdown at $\chi_l \ge \chi_{\rm WTI}$ (its Euclidean integral is dominated by $\kappa \sim 1 \ll \chi_{\rm WTI}$, upper-bound feedback $-0.09891\%$), while explicitly noting that multi-loop 1PI vertex corrections in the electron sector itself remain uncomputed.

2. **Upgraded Ward–Takahashi Residual Diagnostic from Asymptotic Estimate to Full Complex Integral (`verify.py` Suites 5–6; `SOLUTION.md` Core Finding 4 & Sec. 3(b)):**
   - **Old `verify.py` Suite 5:** Evaluated the asymptotic $\eta_q \gg 1$ proxy `-(2i/(3*pi)) * B0 * alpha^3 * chi_l * ln(2 * B0 * alpha^2 * chi_l)` at all $\chi_l$, which broke down at $\eta_q \ll 1$ (underestimating $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}|$ by $\sim 12\times$ at $\chi_l = 10^4$ and $\sim 1.5\times$ at $\chi_l = 10^6$, and giving `0` at $\chi_l = 10^2$).
   - **New `verify.py` Suites 5–6:** Evaluates the full complex Ward–Takahashi residual $\text{WTI}_{\rm res}(\chi_l) = -\tilde l^2\widehat{\Pi}(\tilde l^2, \chi_l)$ via the complex Ritus function `f1_complex_lhp(zeta)` consistently in both Suite 5 and Suite 6 (also eliminating an ad hoc `s_Pi = g_Pi^2/(1+g_Pi^2)` switch in old Suite 6 so Suite 5 and Suite 6 agree identically at every shared $\chi$).
   - **Direct breakdown scales determined in Suite 5:**
     - $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| = 0.10$ at $\chi_{0.1} = 1.4346\times 10^7$ ($g = 4.308\times 10^2$, $\eta_q = 0.0177$);
     - $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}| = 1.00$ at **$\chi_{\rm WTI} = 3.9179\times 10^9$** ($g = 1.814\times 10^4$, $\eta_q = 0.1146$; full $Z$: $3.8931\times 10^9$);
     - $|\text{WTI}_{\rm res}|/|\Pi_2^{\rm DS}| = 1.00$ at $\chi_{\rm WTI,\Pi_2} = 9.9518\times 10^9$;
     - Ratio $\chi_3 / \chi_{\rm WTI} = 663.8$ (and $\chi_3 / \chi_{\rm WTI,\Pi_2} = 261.3$), proving quantitatively that the bare-vertex photon loop breaks down **$664\times$ below** the onset scale $\chi_3 = 2.601\times 10^{12}$ of bare-vertex Regime IV$^*$.
   - **Old vs New $|\text{WTI}_{\rm res}|/|\Pi_1^{\rm DS}|$ values:**
     - $\chi_l = 10^2$: `0.00e+00` $\to$ `3.96e-04`
     - $\chi_l = 10^4$: `3.61e-04` $\to$ `4.25e-03`
     - $\chi_l = 10^6$: `2.21e-02` $\to$ `3.29e-02`
     - $\chi_l = 10^8$: `2.02e-01` $\to$ `2.21e-01`
     - $\chi_l = 10^9$: *(not printed)* $\to$ `5.67e-01`
     - $\chi_l = 10^{10}$: `1.54e+00` $\to$ `1.49e+00`
     - $\chi_l = 10^{12}$: `1.49e+01` $\to$ `1.38e+01`
     - $\chi_l = 10^{14}$: `3.82e+02` $\to$ `3.56e+02`
     - $\chi_l = 10^{16}$: `2.34e+04` $\to$ `2.20e+04`
     - $\chi_l = 10^{18}$: `1.82e+06` $\to$ `1.73e+06`

---

## Additional Algebraic, Numerical, and Bibliographic Audit Fixes

During verification against the primary arXiv TeX sources, the following secondary discrepancies in the previous submission were identified and corrected:

1. **Full MF21 Eq. (26c) Off-Shell $\mu$-Linear Term (`SOLUTION.md` Core Finding 3 & Sec. 3(a); `verify.py` Suite 4):**
   - Retaining the $-\frac{u^2+u+2}{u(1+u)}\frac{\mu}{m^2}\mathcal{J}_{1,2}$ term from Mironov & Fedotov (`2109.00634`, Eq. (26c)) multiplies the off-shell Euclidean integrand in $\mathcal{B}(\omega;\alpha)$ by $(1 - \omega\kappa/Q^2)$.
   - **On-pole fixed point ($\omega = 0$): strictly unchanged** ($B^{(0)} = 1.365531$ for $Z=1$, $1.368823$ for full $Z$).
   - **Bare-shell iterated fixed point ($\omega = \alpha^2 B > 0$):** Updated from `1.314712` (`-3.722%`, $Z=1$) and `1.317721` (`-3.733%`, full $Z$) to **`1.246082`** (`B1 = 0.493424`, `B2 = 0.752658`, **`-8.747%`**, $Z=1$) and **`1.248826`** (**`-8.766%`**, full $Z$).
   - **Bare-shell amplitude at on-pole $B^{(0)}$:** Updated from `1.313236` (`-3.830%`) to **`1.239472`** (`-9.232%`).
   - **Width-scale residue slope $|\partial\delta\mathcal{M}^{(\rm III)}/\partial p^2|$ at $\omega = \alpha^2 B^{(0)}$:** Updated from `0.02887` ($\mathcal{O}(\alpha\ln(1/\alpha))$) to **`0.05402`** ($\mathcal{O}(\alpha\ln^2(1/\alpha))$, soft-photon mass-shell IR logarithm regulated by the electron width).
   - **Off-shell profile $\mathcal{B}(\omega;\alpha)$ ($Z=1$) updated for $\omega > 0$:** `1.330454` ($\omega = 10^{-5}$), `1.214188` ($10^{-4}$), `0.923169` ($10^{-3}$), `0.527920` ($10^{-2}$), `0.193240` ($10^{-1}$).

2. **Algebraic & Rounding Fixes in `SOLUTION.md`:**
   - **Sec. 1 (Frullani identity, branch-cut & double-Wick signs):** Corrected $K(w) = \int_0^\infty \frac{d\sigma}{\sigma}[e^{-i(\sigma^3/3 + w\sigma)} - e^{-\sigma}] = -\ln(iw) + f_1(w)$ (removed extraneous $-\gamma_E$), explicitly wrote the denominator sign $(-1)$ from $iy - \alpha Z\pi_i \to -(Q^2 + \alpha Z\pi_i^{\rm E})$ in the double-Wick prefactor $(i/2\pi)\cdot(-i)\cdot(+i)\cdot(-1) = -i/(2\pi)$, and clarified the branch-cut discontinuity factor $+2\pi\,dy = (i\,dy)(-2\pi i)$.
   - **Sec. 1 (Ritus 2-loop logarithm):** Corrected perturbative 2-loop leading logarithm coefficient from $-\frac{13}{12\pi\sqrt{3}}\alpha^2\chi m^2\ln\chi$ to the Ritus (1972) / Ref. [5] Eq. (76) coefficient $-\frac{13}{18\pi\sqrt{3}}\alpha^2\chi m^2\ln\chi$ (whereas $\frac{13}{12\pi\sqrt{3}}$ is the exact $\ln(1/\alpha)$ coefficient of $B^{(0)}(\alpha)$).
   - **Sec. 3(b) (Photon WTI divergence sign):** Corrected $l^\mu\Pi_{\mu\nu}^{\rm DS, bare\text{-}vtx}(l)$ sign from $-\Delta_k^{\rm ph}$ to $+\Delta_k^{\rm ph}$ (since $l^\mu - \tilde l^\mu = +\Delta_k^{\rm ph} k^\mu$).
   - **Regime table & consistency polish:** Corrected $-\operatorname{Im}(C_{M0} + \sqrt{\alpha}C_{M2}) = 1.313278$ rounding from `1.314` to `1.313`, aligned the Regime IIIa/IIIb$^*$ $\eta_q$ boundary to `0.115` (consistent with $\eta_q(\chi_{\rm WTI}) = 0.1146$), and tightened the dressed photon pole shift bound from $\le 1.28\times 10^{-3}$ to $\le 1.29\times 10^{-3}$ (matching Suite 5's `1.282e-03`).

3. **Bibliographic Corrections Verified Against Opened arXiv Sources (`SOLUTION.md` `## Sources`):**
   - Fixed titles, author initials, and publication details for Refs. [3] (`2503.19983`, EPJ ST 235, 1641–1796, 2026), [4] (`2504.02608`, arXiv preprint), [9] (`2101.12111`, *Classical resummation and breakdown of strong-field QED*), [10] (`2107.06320`, E. S. Sozinov, *Dyson–Schwinger equations in scalar electrodynamics*, arXiv preprint), [12] (`2306.09932`, *Short-term evolution of electron wave packet in a constant crossed field with radiative corrections*, arXiv preprint), [13] (`2012.12701`, *Loops and polarization in strong-field QED*, New J. Phys. 23, 065001, 2021), and [15] (`2605.12479`, Y. V. Selivanov, A. A. Mironov, A. I. Alexeenko, A. M. Fedotov, *Cutting rules in strong field QED with application to trident pair production*). Added directly opened Ref. [14] (Karbstein `1903.06998`, PRL 122, 211602, 2019). Removed local absolute file path from `## Verification`.

4. **Verification Script Hygiene (`verify.py`):**
   - Confirmed pure Python 3 stdlib + `numpy` + `scipy` only, zero network calls, single-threaded BLAS environment guards (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`), zero warnings under `-W error`, exit code `0`, runtime `66.42 s` ($< 5$ min), and verbatim stdout embedded in `SOLUTION.md` `## Verification`.
