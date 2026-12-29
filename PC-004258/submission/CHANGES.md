# Summary of Revisions for Issue #11929 (PC-4258 / PC-004258)

We thank the reviewer for the careful mathematical and physical audit. All three points raised on issue #11929 identified genuine flaws in the previous submission and have been thoroughly corrected in `SOLUTION.md` and `verify.py`.

---

## Response to Reviewer Request 1 (One-loop flow of `u`, absence of a one-loop fixed point, `U_0`, and `z = 2`)

**Reviewer's request:** Correct the claim that $u$ ($= r_D$ at $m=1$) flows to an attractive fixed point $u_* = 1$ with $z = 2$ at one loop, since Eqs. (16)–(19) and (24) give $\frac{du}{dy} = \frac{1 + 3u + 4u\ln(1/u)/(1-u)}{2\pi^2\sigma} > 0$ for every $u > 0$ at $m = 1$ (and integrating `beta_1loop` from $u = 1, \sigma = 1.5$ gives $u \approx 22$ at $\sigma = 0.25$). Revise Sections 3 and 4 accordingly.

**Old claims (removed/corrected):**
- Previous Result #2, Result #3, Section 3, and Section 4 claimed that at one loop $u$ flows monotonically to a unique attractive fixed point $u_* = 1$ (or $r_D^{\rm cov} = 1$) with $z = 2$, erasing $U_0$ from the infrared fixed point, and that both $u \to 0^+$ and $u \to \infty$ are repulsive. That conclusion relied on setting $\frac{d\sigma}{dy} = 0$ ("at fixed $\sigma_*$") while no fixed point in $\sigma$ exists at one loop.

**New equations, proofs, and numbers (`SOLUTION.md` Result #2–#3, Sections 3–4; `verify.py` Test 5a–5b):**
1. **Exact one-loop runaway proved analytically and numerically:** We explicitly derive and verify Eq. (25) at $m = 1$:
   $$\left.\frac{d\sigma}{dy}\right|_{m=1} = -\frac{1}{\pi^2}[1 + L(u)] < 0, \qquad \left.\frac{du}{dy}\right|_{m=1} = \frac{1 + 3u + 4u\,L(u)}{2\pi^2\sigma} > 0 \qquad (\forall\, u > 0,\; \sigma > 0),$$
   where $L(r) = \frac{\ln(1/r)}{1-r}$ (verified in `verify.py` to relative error $2.95 \times 10^{-16}$). We further prove analytically that on $\sigma_{xy}^{\rm Dirac} = 0$ (and throughout the weak-coupling domain $|\theta_{\rm eff}| \le 1$), **both $\frac{d\sigma}{dy} < 0$ and $\frac{du}{dy} > 0$ hold strictly for all $m \ge 1, \sigma > 0, u > 0$**.
2. **Coupled ODE integration (`verify.py` Table 1):** Integrating `beta_1loop` from $(\sigma_0 = 1.5, \sigma_{xy,0}^{\rm Dirac} = 0, u_0)$ down to $\sigma = 0.25$ yields:
   - $u_0 = 1.00$: $u(0.25) = 22.44344$ at $m = 1$ ($22.43840, 22.43448, 22.43054$ at $m = 2, 3, 5$), with $z_{\rm eff}$ dropping from $2.0000$ to $1.8064$;
   - $u_0 = 0.01$: $u(0.25) = 2.16381$ at $m = 1$ ($2.12638, 2.09783, 2.06961$ at $m = 2, 3, 5$), shooting past $u = 1$;
   - $u_0 = 0.10$: $u(0.25) = 4.73032$ at $m = 1$; $u_0 = 10.0$: $u(0.25) = 164.20247$ at $m = 1$;
   - Large-$u$ asymptotic runaway at $m = 1$ obeys $z_{\rm F} \propto \sigma^{1/2}$ and $u \propto \sigma^{-3/2}$ ($u(0.25) = 1498.3770$ vs. $u_0(\sigma/\sigma_0)^{-3/2} = 1469.6938$ from $u_0 = 100$, ratio $1.01952$).
3. **Corrected interpretation of $r_D^{\rm cov} = 1$, $U_0$, and $z(m) = 2$:**
   - All claims of one-loop attraction to $u_* = 1$, one-loop erasure of $U_0$, one-loop $z = 2$, and one-loop repulsion from large $u$ are withdrawn.
   - $r_D^{\rm cov} = 1$ is accurately identified as the zero locus of $\beta_{z_{\rm F}}^{\rm 1-loop}$ (a local maximum of $z_{\rm F}(y)$ along the runaway flow, and an attractive point only on an artificial fixed-$(\sigma, \sigma_{xy}^{\rm Dirac})$ slice that is *not* a one-loop fixed point and ignores $O(1)$ strong-coupling/instanton corrections to $\beta_{z_{\rm F}}$).
   - At $m = 1$, erasure/irrelevance of $U_0$ is clearly attributed to the known non-perturbative IQH fixed point (`cond-mat/9906454`, `1011.3616`, `1901.10412`) rather than one-loop RG.
   - $z(m) = 2$ (Eqs. (26)–(27)) is explicitly presented as a **conditional all-orders scaling identity**, conditional on the non-perturbative existence of a critical fixed point with $\sigma_* \in (0,\infty)$, $\eta_\chi = 0$, and $u_* \in (0,\infty)$ (with the boundary caveats $u_* \to 0$ and $u_* \to \infty$ stated transparently).

---

## Response to Reviewer Request 2 (Superuniversality of `gamma(m)`, uncomputed `C_even`/`C_Hall`, and 1-instanton `gamma ~ 0.18`)

**Reviewer's request:** Withdraw or clearly mark as a conjecture the conclusion that superuniversality of $\gamma(m)$ is broken, since weak-coupling flows do not describe a critical point, $C_{\rm even}$ and $C_{\rm Hall}$ in Eq. (28) are not computed at the strongly coupled fixed point, and the one-instanton diagnostic gives $\gamma \approx 0.18$ at $m = 1$ ($1/\gamma = 5.45$), far from $\approx 2.3$ implied by $\kappa = 0.22$ and $z = 2$.

**Old claims (withdrawn):**
- Previous Result #4 and Section 5 concluded that across one-loop RG, large-$N_f$, and one-loop + one-instanton diagnostics, screened $m \ge 2$ transitions break superuniversality of $\gamma(m)$, and reported one-instanton ratios $\gamma_{\rm 1-inst}(m)/\gamma_{\rm 1-inst}(1)$ increasing by $2\text{--}15\%$ with $m$.

**New treatment (`SOLUTION.md` Result #4, Claim, Section 5(a); `verify.py` Test 5c–5d):**
1. **Conclusion withdrawn and marked as an open conjecture:** We explicitly withdraw the claim that breaking of superuniversality of $\gamma(m)$ is established. We distinguish sharply between:
   - *Rigorously established:* breakdown of the $1/r$ superuniversality *mechanism* of `2006.11862` (non-decoupling of the $O(1)$ marginal CS term $\lambda_m$, explicit $\mathcal{T}_{\rm cf}$-breaking coupling $S_{{\rm CS},Q}$, logarithmically divergent one-loop $\beta_{\sigma_{xy}^{\rm Dirac}} \neq 0$ for $m \ge 2$, and $m$-dependent weak-coupling RG beta functions and RPA propagators); vs.
   - *Open / conjectural:* whether $\gamma(m)$ at the strongly coupled critical fixed point actually varies with $m$ (stated explicitly as an unproved conjecture).
2. **Explicit accounting of all three obstructions:**
   - Weak-coupling one-loop RG has no critical fixed point and cannot determine $\gamma(m)$.
   - The $1/N_f$ equation (now Eq. (29)) is explicitly identified as a kinematic parameterization under the uncontrolled diffusive RPA polarization ansatz and $u_* = 1$, with $C_{\rm even}$ and $C_{\rm Hall}$ **uncomputed** at the strongly coupled $N_f = \infty$ IQH fixed point—hence not a proof that $\gamma(m) \neq \gamma(1)$.
   - The one-instanton $\gamma_{\rm 1-inst}(m)/\gamma_{\rm 1-inst}(1)$ table is **removed** from our claims; instead, Section 5(a) and `verify.py` Test 5d explicitly diagnose why the 1-loop + 1-instanton truncation (Eq. (30)) fails quantitatively even at $m = 1$: its exact eigenvalue $y_1 = 8 - \frac{4}{\pi\sigma_*^{\rm B}}$ gives
     - $\sigma_*^{\rm B}(1) = 0.50$: $y_1 = 5.45352 \implies \gamma_{\rm 1-inst}(1) = 0.18337$,
     - $\sigma_*^{\rm B}(1) = 0.70$: $y_1 = 6.18109 \implies \gamma_{\rm 1-inst}(1) = 0.16178$,
     - $\sigma_*^{\rm B}(1) = 1.00$: $y_1 = 6.72676 \implies \gamma_{\rm 1-inst}(1) = 0.14866$,
     more than an order of magnitude smaller than the physical IQH value $\gamma \approx 2.3\text{--}2.6$ (and $\gamma \approx 2.3$ implied by $\kappa = 0.22$ and $z = 2$ in `2605.30129`).

---

## Response to Reviewer Request 3 (Low-temperature dephasing and `kappa` between `m = 1` and `m >= 2`)

**Reviewer's request:** Remove or re-derive the claimed difference in low-temperature dephasing and $\kappa$ between $m = 1$ and $m \ge 2$, because Eq. (10) has a transverse gauge propagator of the same form at $m = 1$ (and by Eq. (27) it is weaker, not stronger, for $m \ge 2$ at $u = 1$), and the Chern–Simons level $\lambda_m$ is not the coupling of the gauge field to the composite fermions that drives this dephasing.

**Old claims (removed):**
- Previous Result #4 and Section 5(d) claimed a sharp asymptotic ($T \to 0$) dephasing asymmetry in which $m = 1$ breaks single-parameter scaling ($z_T \simeq 1.23$) while $m \ge 2$ preserves $z_T = z = 2$ down to $T \to 0$ via $\lambda_m \neq 0$ sustaining transverse-gauge dephasing (`0804.2215` Eq. (445)).

**New treatment (`SOLUTION.md` Result #4, Claim, Section 5(b); `verify.py` Test 1b, Test 5e):**
1. **Claimed dephasing asymmetry completely removed.**
2. **Exact propagator and coupling clarification:**
   - We explicitly note that the transverse gauge propagator $D_{TT}(q,\Omega; m) = (\tilde{\sigma}_m |\Omega| + \tilde{\chi}_m q^2)^{-1}$ of Eq. (10) has the *identical* diffusive form at $m = 1$ ($\lambda_1 = 0$) and at $m \ge 2$, and that at fixed $(\sigma, z_{\rm F}, \chi)$—and identically at $u = 1$ via Eq. (28)—the CS term strictly *suppresses* $D_{TT}$ by $f_1(m) = \frac{1}{1+\theta_m^2} < 1$ (verified in `verify.py` Test 5e: at $\sigma = 1/(4\pi), u = 1$, $D_{TT}(m)/D_{TT}(1) = 0.80000, 0.69231, 0.60976, 0.55249$ for $m = 2, 3, 5, 10$; and at $\sigma = 3.91, u = 1$, $0.999896, 0.999816, 0.999735, 0.999665$).
   - We clarify that the parameter $\lambda = e^*/e$ driving transverse-gauge dephasing in `0804.2215` is the fermion–gauge coupling ($e^*/e = 1$ from $D_j = \partial_j - i a_j$ for **all** $m \ge 1$, including $m = 1$), *not* the Chern–Simons level $\lambda_m = \frac{m-1}{4\pi m}$.
   - We explain why the perturbative weak-disorder CF metallic dephasing formula of `0804.2215` cannot be extrapolated to the strongly coupled critical point (doing so would falsely predict $z_T = 2$ at $m = 1$ even at $U_0 = 0$, where the exact dual electron theory is strictly non-interacting with $1/\tau_\varphi^{\rm el} \equiv 0$, contradicting `cond-mat/9906454` and `1011.3616`).
3. **Clean statement on $\kappa(m)$:** Where standard single-parameter temperature scaling ($z_T = z$) applies, conditional $z(m) = 2$ implies $\kappa(m) = \frac{1}{2\gamma(m)}$ (reducing the comparison of $\kappa(m)$ across $m$ directly to the open question of $\gamma(m)$), while whether single-parameter scaling ($z_T = z = 2$) holds asymptotically as $T \to 0$ for $m \ge 2$ remains open.

---

## Minor Formatting & Verification Improvements

- Formatted `## Claim` as plain text `partial result` (no markdown bold or backticks) and ensured `SOLUTION.md` contains exact 7 `##` sections.
- Updated `## Sources` to include only sources directly opened and verified during this revision (adding `cond-mat/9608003` and `cond-mat/0106446`, which were checked for the exact Mirlin–Wölfle exchange prefactor and the exact $z = d + (\frac{d\ln z}{dy})_*$ sign).
- Rebuilt Test 5 of `verify.py` to test all revised claims end-to-end under `python3 -W error` with exit code 0 and zero warnings.
