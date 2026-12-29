# Revision Changes for PC-000011 (Issue #11455)

This document details how each numbered review request on `OpenRSI-Foundation/physics-commons#11455` was addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Review Request 1: Equal-Time RT/HRT Entropy Dependence on $F$ and $V$

**Reviewer's comment:**
> 1. Please correct the statement in Theorem 4 that equal-time RT entropy is strictly blind to F and V: this holds for V = 0, but with a nonzero shift the equal-time surface generally has nonzero E and its entropy depends on both (for example d = 2, H = 1/u, G_u = 1/(4u^2(1-u)), F = (1-u)/u, V = u/2 gives a different width at the same J than V = 0), so restrict or revise the claim and the conclusions drawn from it.

**Old claim (previous `SOLUTION.md`, Theorem 4 bullet "Observable separation"):**
- Claimed unconditionally that *"equal-time RT entropy reconstructs only $(G_u, H_{ab})$ and is strictly blind to $F(u)$ and $V^a(u)$."*

**Revision in `SOLUTION.md` (Theorem 4 summary & Step 4.4) and `verify.py` (Suite 4d):**
1. **Corrected static vs. stationary dichotomy:**
   - Restricted **strict $F$-blindness** explicitly to **static ($V^a \equiv 0$)** spacetimes, where $\Delta t = 0$ forces $E_n = 0$ and $\dot t \equiv 0$, confining the extremal surface to the constant-$t$ slice so $S_n(0, \Delta x_n)$ depends only on $(G_u, H_{ab})$.
   - Explicitly derived in Step 4.4 that for **stationary non-static ($V^a \not\equiv 0$)** spacetimes (where $\partial_t$ is not hypersurface-orthogonal, cf. Hubeny–Rangamani–Takayanagi 2007, Sec. 5.5), imposing $\Delta t = 0$ generically forces a nonzero $J_n$-dependent energy charge $E_n = \kappa_{\rm eq}(J_n) J_n \neq 0$ and $\dot t(u) \not\equiv 0$, so the equal-time HRT surface bends out of the constant-$t$ slice and both its width $\Delta x_n(J_n)$ and entropy $S_n(0, \Delta x_n)$ **depend on both $F(u)$ and $V^a(u)$**.
2. **Revised non-identifiability conclusion:**
   - Replaced the flawed blindness argument with a rigorous proof that equal-time data $S_n(0, \Delta x_n)$ alone still **cannot** uniquely reconstruct $(G_u, F, H_{ab}, V^a)$ or bulk stress-energy $(T_{kk}, T_{0a}, T^\perp_{ab})$ even when $V^a \neq 0$:
     - (i) Under $(t, V^a) \mapsto (-t, -V^a)$, $\Delta t = 0$ and $\mathcal{L}_n$ are identically invariant, so $S_n(0, \Delta x_n; +V) \equiv S_n(0, \Delta x_n; -V)$ (hiding the sign of $V^a$ and $T_{0a}$).
     - (ii) Because $\frac{d\mathcal{A}_n(0, \Delta x_n)}{d(\Delta x_n)} = J_n$ still holds at $\Delta t = 0$, on any smooth branch where the static Abel inverse $\sqrt{G_{u,\rm eff}(u)}$ of $\Delta x_n(J_n)$ is positive, **every** static metric $(G_{u,\rm eff}(u), F_{\rm eff}(u), V_{\rm eff} \equiv 0)$ with arbitrary lapse $F_{\rm eff}(u) > 0$ reproduces the exact same equal-time width and entropy curve $\mathcal{A}_{n,\rm ren}(0, \Delta x_n)$. Hence covariant ($\Delta t \neq 0$) HRT data remain strictly required.
3. **Explicit numerical verification of the reviewer's counterexample (`verify.py`, Suite 4d):**
   - For $d=2, H=1/u, G_u = 1/(4u^2(1-u)), F=(1-u)/u$ at $J = 1.5$:
     - $V = 0$: $\Delta x = 1.60943791 = \ln 5$, $E_{\rm eq} = 0$, strictly blind to $F \mapsto F e^{-0.3 u}$ ($\text{diff} = 0.0$).
     - $V = u/2$: equal-time ($\Delta t = 0$) forces $E_{\rm eq} = -0.249540 \neq 0$ ($\kappa_{\rm eq} = -0.166360$), shifting the width to $\Delta x = 1.63136941$ ($\delta\Delta x = +0.021931$ vs. $V = 0$), shifting the entropy at fixed width by $\delta\mathcal{A}_{\rm ren} = +0.006697$, and responding to $F \mapsto F e^{-0.3 u}$ by $\delta\Delta x = +0.001988$.
     - $V = -u/2$: identical $\Delta x$ and $\mathcal{A}_{\rm ren}$ to $0.0 \times 10^0$.
     - Explicit static Abel mimic ($V_{\rm eff} = 0$, arbitrary $F_{\rm eff}(u) > 0$): matches both $\Delta x$ and $\mathcal{A}_{\rm ren}$ of the $V = u/2$ model to $6.83 \times 10^{-9}$.

---

## Review Request 2: Radial Null Component $T_{kk} \ge 0$ vs. Full Bulk Null Energy Condition

**Reviewer's comment:**
> 2. Please restate the "bulk NEC holds if and only if" criterion in Theorem 4 as a criterion for the radial null component T_kk only (a necessary condition for the NEC), or also control the other null directions: for ds^2 = dr^2 + e^{2A(r)}(-f(r)dt^2 + dx^2) with A'' < 0 and f equal to 1 plus a small compactly supported bump, the radial condition holds while the null contraction along t and x becomes negative somewhere.

**Old claim (previous `SOLUTION.md`, Theorem 4 bullet "Entropic NEC equivalence"):**
- Claimed *"the bulk Null Energy Condition $T_{kk}(u) \ge 0$ holds if and only if $-\frac{d\ln\mathcal{Q}(u)}{du} \ge \frac{1}{u}\operatorname{Tr}(\Sigma(u)^2) \ge 0$"*, conflating the radial null component $T_{kk} \ge 0$ with the full bulk NEC.

**Revision in `SOLUTION.md` (Theorem 4 summary & Steps 4.1–4.3) and `verify.py` (Suites 4a, 4b, 4c, 4e):**
1. **Explicit restatement of the radial monotonicity criterion:**
   - Restated $-\frac{d\ln\mathcal{Q}(u)}{du} \ge \frac{1}{u}\operatorname{Tr}(\Sigma(u)^2)$ explicitly as an exact equivalence for the **radial null component $T_{kk}(u) \ge 0$ only** — a **necessary** (and strictly insufficient) condition for the full bulk NEC.
2. **Analytic & numerical analysis of the reviewer's compact-bump counterexample (Step 4.3 & Suite 4c-i):**
   - For $ds^2 = dr^2 + e^{2A(r)}(-f(r)dt^2 + dx^2)$, proved $R_{kk} = -A'' + \frac{A' f'}{2 f}$ and $R_\perp = \frac{1}{e^{2A}\sqrt{f}}\frac{d}{dr}\!\left(e^{2A}\frac{f'}{2\sqrt{f}}\right)$, so for ANY nonzero compactly supported bump $f = 1 + \varepsilon\phi(r)$ on $[r_1, r_2]$, $\int_{r_1}^{r_2} e^{2A}\sqrt{f}\,R_\perp\,dr = \bigl[e^{2A} f'/(2\sqrt{f})\bigr]_{r_1}^{r_2} = 0$ guarantees $R_\perp < 0$ somewhere inside $(r_1, r_2)$ even when $A'' < 0$ and $|\varepsilon|$ is small enough that $R_{kk} > 0$ everywhere.
   - Numerically verified in Suite 4c-i ($A(r) = r - 0.25 e^{-2r}$, $f = 1 + 0.05\,\text{bump}(r)$ centered at $r_0 = 1.0$, half-width $0.4$): $\min R_{kk} = +0.022872 > 0$ everywhere, $\min R_\perp = -0.316746 < 0$, $R_\perp(r_0) = -0.112886$ (exact match to $f''(r_0)/(2 f(r_0))$), and $\int e^{2A}\sqrt{f}\,R_\perp\,dr = 8.65 \times 10^{-9}$.
3. **Complete control of ALL null directions (Steps 4.1–4.2 & Suites 4a, 4b, 4c-ii, 4e):**
   - Proved $R_{\nu 0} = R_{\nu a} \equiv 0$ identically and derived the exact $(d+1)$-dimensional ($d \ge 2$) **transverse null Ricci tensor** in the canonical coordinate $u$ for arbitrary anisotropy and shift $V^a(u)$:
     $$(R^\perp)^a{}_b(u) \equiv R_{00}\delta^a{}_b + R^a{}_b = \sqrt{\frac{u}{G_u F}}\,\frac{d}{du}\!\left[\frac{\sqrt{F}}{2\sqrt{u\,G_u}}\left(\frac{\tilde f'}{\tilde f}\,\delta^a{}_b - \frac{1}{u}\Sigma^a{}_b\right)\right] - \frac{\|V'\|_H^2\,\delta^a{}_b + V'^a (H V')_b}{2 G_u F}, \qquad \tilde f \equiv u^{\frac{1}{d-1}} F.$$
   - Derived the exact null decomposition $R(n, n) = \cos^2\theta\,R_{kk} + \sin^2\theta\,R_\perp(\hat m) + 2\sin\theta\,G_{0a}\hat m^a$ for every null vector $n = e_0 + \cos\theta\,\nu + \sin\theta\,\hat m$ ($H_{ab}\hat m^a \hat m^b = 1$) and proved the **exact necessary-and-sufficient criterion for the full bulk NEC**: (1) $R_{kk} \ge 0$, (2) $R_\perp(\hat m) \ge 2|G_{0a}\hat m^a|$ for all $H$-unit $\hat m$, and (3) $(G_{0a}\hat m^a)^2 \le R_{kk}(R_\perp(\hat m) - R_{kk})$ whenever $R_\perp(\hat m) - R_{kk} > |G_{0a}\hat m^a|$ (reducing for $T_{0a} = 0$ to $R_{kk} \ge 0$ and $R^\perp_{ab} \succeq 0$).
   - Verified $(R^\perp)_{ab}$ and 15 random oblique null contractions per dimension ($d=2, 3, 4$) against full numerical Christoffel-Ricci computation to $8.79 \times 10^{-11}$–$2.75 \times 10^{-8}$ (Suite 4a), verified exact $R_\perp = 0$ in rotating BTZ (Suite 4b), constructed an explicit smooth 3D stationary counterexample showing condition (3) is genuinely independent of (1)+(2) ($R_{kk} = +0.018683 > 0$, $R(\ell_+) = +0.530205 > 0$, $R(\ell_-) = +1.301718 > 0$, yet oblique $R(n_*, n_*) = -0.022778 < 0$, matching the exact formula to $3.09 \times 10^{-16}$, Suite 4c-ii), and upgraded the end-to-end boundary-to-bulk recovery (Suite 4e) to recover **both** $8\pi G_N T_{kk}(0.30)$ (rel. err. $3.74 \times 10^{-8}$, improved from $4.70 \times 10^{-4}$) and the full $2 \times 2$ transverse null stress-energy tensor $8\pi G_N T^\perp_{ab}(0.30)$ (Frobenius rel. err. $2.53 \times 10^{-6}$).

---

## Review Request 3: Complete Necessary-and-Sufficient Conditions in Theorem 1 & Result Summary

**Reviewer's comment:**
> 3. Please either prove the "necessary and sufficient" conditions claimed in the Result summary or state them as necessary only: Theorem 1 lists necessary conditions, and the converse in Step 1.3 does not assume the condition on rho/(partial_w u) or address when data from several orientations come from one positive, asymptotically AdS metric.

**Old claim (previous `SOLUTION.md`, Result summary line 5, Theorem 1, Step 1.3):**
- Result summary claimed *"sharp necessary and sufficient geometric conditions"*, whereas Theorem 1 stated only necessary conditions, and the brief converse remark in Step 1.3 omitted $\mathcal{D}_\kappa(\rho_{\kappa,n}/\partial_w u) = 0$, positivity/monotonicity ($\rho > 0$, $\partial_w u > 0$, global diffeomorphism onto a connected $I_\kappa \times (0, u_0)$ slab), multi-orientation positive definiteness $M(u) \succ 0$, asymptotically AdS$_{d+1}$ UV falloff, and verification that the reconstructed metric actually reproduces the input boundary data $\{\mathcal{A}_{n,\rm ren}\}$.

**Revision in `SOLUTION.md` (Result summary, Theorem 1, Steps 1.2–1.4) and `verify.py` (Suites 1c, 1d, 1e):**
1. **Complete matched-hypothesis iff formulation of Theorem 1:**
   - Defined explicitly the asymptotically AdS$_{d+1}$ stationary metric class $\mathcal{M}_{\rm AdS}(u_0; L, \gamma)$ ($\gamma > \frac{d-2}{2(d-1)}$) and stated the exact four-part **necessary and sufficient** conditions **(C1)–(C4)** characterizing when a smooth family $\{\mathcal{A}_{n,\rm ren}(\Delta t, \Delta x_n)\}_{n \in S^{d-2}}$ arises as the on-shell extremal-surface area functional of a **unique** metric in $\mathcal{M}_{\rm AdS}(u_0; L, \gamma)$ on a smooth, caustic-free, monotone ($\Phi'_{\kappa,n} > 0$) covariant HRT branch over $I_\kappa \times (0, u_0)$:
     - **(C1)** Nondegenerate Hamilton–Jacobi diffeomorphism $(\Delta t, \Delta x_n) \mapsto (\kappa, w_*)$, continuous UV vanishing $h_{j,n}(\kappa, 0) = 0$, and smooth Abel transforms $\rho_{\kappa,n} > 0$, $B_{\kappa,n}$ with $w\rho_{\kappa,n}, B_{\kappa,n}\rho_{\kappa,n} \in L^1_{\rm loc}[0, W_{\kappa,n})$.
     - **(C2)** $\mathcal{D}_\kappa B_{\kappa,n} > 0$, **both** characteristic PDEs $\mathcal{D}_\kappa^2 B_{\kappa,n} = 0$ and $\mathcal{D}_\kappa(\rho_{\kappa,n}/\partial_w u_n) = 0$, radial positivity/monotonicity $u_n > 0, \partial_w u_n > 0$, $\lim_{w \to 0^+} u_n = 0$, and uniform depth $\lim_{w \to W_{\kappa,n}^-} u_n = u_0$.
     - **(C3)** Multi-orientation compatibility & strict positive definiteness: $\tilde F_n(u) = n_a M^{ab}(u) n_b$ with symmetric positive-definite $M(u) \succ 0$, orientation-independent ratio $r(u) = \tilde G_n(u)/\tilde F_n(u) > 0$ ($d \ge 3$), and linear shift $V_n(u) = n_a V^a(u)$.
     - **(C4)** Asymptotically AdS$_{d+1}$ UV falloff on $(M^{ab}, r, V^a)$ with $\gamma > \frac{d-2}{2(d-1)}$ and UV renormalization matching $\mathcal{A}_{n,\rm ren}^{\rm AdS_{d+1}(L)}$ as $w_* \to 0^+$.
2. **Complete proof of BOTH directions (Steps 1.2–1.4):**
   - Step 1.2 proves Forward (Necessity) of **(C1)–(C4)**, including explicit $L^1$ integrability of $w\rho_{\kappa,n}, B_{\kappa,n}\rho_{\kappa,n} = O(w^{-\frac{d-2}{2(d-1)}})$ and convergence of $\mathcal{A}_{n,\rm ren} - \mathcal{A}_{n,\rm ren}^{\rm AdS} = O(w_*^{\gamma - \frac{d-2}{2(d-1)}}) \to 0$.
   - Step 1.3 proves Converse (Single-orientation): proves the exact forward Abel recovery from **(C1)** via Fubini + split-interval differentiation, proves $\Psi_n: (\kappa, w) \mapsto (\kappa, u_n)$ is a **global $C^\infty$ diffeomorphism** onto $I_\kappa \times (0, u_0)$ pushing $\mathcal{D}_\kappa$ forward to $\partial_\kappa|_u$, and uses **both** $\mathcal{D}_\kappa^2 B_{\kappa,n} = 0$ and $\mathcal{D}_\kappa(\rho_{\kappa,n}/\partial_w u_n) = 0$ on the connected $I_\kappa$ fibers to obtain $u$-only positive functions $(\tilde F_n(u), \tilde G_n(u), V_n(u))$.
   - Step 1.4 proves Converse (Multi-orientation & data reproduction): constructs ONE smooth positive-definite metric $(G_u, F, H_{ab}, V^a)$ with $G_u > 0, F > 0, H_{ab} \succ 0, \det H_{ab} = u^{-1}$, verifies $(G_u, F, H_{ab}, V^a) \in \mathcal{M}_{\rm AdS}(u_0; L, \gamma)$ from **(C4)**, verifies exact reproduction of $(\Delta x_n, \Delta t)$ and $\mathcal{A}_{n,\rm ren}$ (fixing the integration constant to zero via the UV limit in **(C4)**), and proves uniqueness.
3. **Numerical verification (`verify.py`, Suites 1c–1e):**
   - Suite 1c explicitly asserts $M(u) \succ 0$ and $\det H(u) = 1/u$.
   - Suite 1d now verifies **both** characteristic PDEs: $|\mathcal{D}_\kappa^2 B|/|\mathcal{D}_\kappa B| = 4.240 \times 10^{-10}$ and $|\mathcal{D}_\kappa(\rho/\partial_w u)|/(\rho/\partial_w u) = 1.889 \times 10^{-8}$.
   - Suite 1e explicitly tests necessity of the added converse hypotheses: (i) perturbing $\rho \mapsto (1 + 0.5\kappa w)\rho$ preserves $\mathcal{D}_\kappa^2 B = 0$ identically yet violates $\mathcal{D}_\kappa(\rho/\partial_w u) = 0$ ($1.210 \times 10^{-1}$) and yields a $4.721\%$ mismatch in $\tilde G_n$ at fixed $u$; (ii) positive basis values $(\tilde F_{e_1}, \tilde F_{e_2}, \tilde F_{(e_1+e_2)/\sqrt{2}}) = (2, 2, 4.5)$ produce a non-positive matrix $M$ with $\lambda_{\min}(M) = -0.500 < 0$.

---

## Additional Audit & Precision Improvements

- **Theorem 2 wording refinement:** Clarified that $\kappa_H(n) = -n_a\Omega_H^a$ is the unique fixed-$\kappa$ channel whose characteristic potential remains finite and strictly increasing in a *near-horizon neighborhood* (and free of a near-horizon divergence barrier), avoiding an unproved global monotonicity claim for arbitrary non-vacuum metrics with interior bumps.
- **Theorem 3 perturbation-invisibility justification:** Explicitly noted in Step 3.2.4 and verified in Suite 3d (`bump(r_+) == 0`) that the horizon at $r = r_+$ also lies strictly outside the compact support $[r_1, r_2] \subset (r_+, r_*^{\rm cov})$, ensuring both connected and disconnected+horizon minimal saddles are identically unchanged.
- **Literature & author-list corrections (`Sources` & `Comparison with known results`):** Downloaded and verified all 26 cited primary sources directly into `/workspace/work/PC-000011/papers/`; restored two coauthors omitted in the previous submission (`I-Sheng Yang` on Freivogel et al. 2014, arXiv:1412.5175; `He-Lin Zhou` on Ji et al. 2025, arXiv:2505.08534); added primary citations for Ryu–Takayanagi (`hep-th/0603001`), Hubeny–Rangamani–Takayanagi (`0705.0016`, Sec. 5.5), Bilson (`0807.3695`, `1012.1812`), and Jokela–Pönni (`2007.00010`); and documented the GitHub prior-submission check (`#11455` and 0 other `[PC-11]` issues).
