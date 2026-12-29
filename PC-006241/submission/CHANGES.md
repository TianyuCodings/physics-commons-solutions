# Summary of Changes for PC-006241 (Revision of Issue #11833)

This revision addresses all three numbered reviewer requests on issue `#11833` (`OpenRSI-Foundation/physics-commons`), together with additional mathematical, citation, and cross-reference corrections identified during the adversarial audit. Every numerical value reported below for the revised submission (including the direct before/after comparison of `g_raw` vs `g_eq`) is reproduced verbatim by `/workspace/submission/PC-006241/verify.py` (exit 0 in `162.99s`, Python 3 stdlib + `numpy` + `scipy` only, offline, verified under `env -i python3 -W error` from `/tmp`).

---

## Reviewer Request 1: Correct the Description of Reiterer (`arXiv:1912.03110`) Throughout

**Reviewer request:** Correct the description of Reiterer (`arXiv:1912.03110`) throughout, including the comparison table: Section 6.1 gives a definite construction of all operations (unique given $h$ under its grading conditions), Appendix C provides Mathematica code for them at small arity, and Section 6.2 gives an inductive choice of the contracting homotopy and local color-dual numerators; restate our advance as a different route with explicit Koszul-brace formulas through arity 5 (a recursion beyond that) and explicit numerators, not as the first construction.

**Changes made in `SOLUTION.md`:**
- Removed every characterization of Reiterer (`1912.03110`) as "non-constructive", "existence/uniqueness only", or "existential cobar contraction" across `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` (including the comparison table).
- Explicitly credited Reiterer (`1912.03110`) with:
  1. A definite inductive construction of all operations $\theta_n$ (and hence $\nu_k, \mu_k$) in Section 6.1 (via Lemma 13 and the recursive proof of Theorem 15, Eqs. (5.7)–(5.8)), uniquely fixed given $h$ under the grading and row-degree conditions Eq. (6.4) (p. 3), with nonzero operations at arity $\ge 6$ noted in Footnote 12.
  2. Standalone Wolfram Mathematica code in Appendix C computing $\theta_n$ at small arity and checking axioms $A_k, B_k, C_k$.
  3. The inductive left-to-right choice of a functorial ($H$-equivariant) cobar contracting homotopy $g$ in Section 6.2 (Lemma 17, Eq. (6.19) and Footnote 92) and finite Neumann series Eq. (6.21), yielding local color-dual tree numerators for all multiplicities and helicities via Corollary 5.
- Reframed our contribution accurately throughout as an **alternative construction route** (via a depth-preserving coalgebra isomorphism from the ambient strict $\mathrm{BV}^{\Box_{\mathrm{HdR}}}$-algebra $\mathfrak{a}_\#$, extending `2612.06426` from SDYM to full 4D YM) providing closed-form Koszul-brace formulas through arity 5, a formal-diffeomorphism PDE recursion for all $n \ge 6$ (verified explicitly through $n = 6$), an all-arity cyclicity proof for $\theta_n$ (and BV-cyclicity for $b_n$), a curved-space extension to 4-manifolds with parallel non-null self-dual $\omega_+$, an explicit $S_{r+1}$-equivariant matrix cobar homotopy $g_{\mathrm{eq}} = g_{\mathrm{av}} u g_{\mathrm{av}}$, closed-form 4- and 5-point local BCJ formulas, and verified local $S_{n-1}$-equivariant numerators through 6-point NMHV.

---

## Reviewer Request 2: Prove All-Arity Cyclicity Rigorously (or Restrict Claim) and State Exact $\mathbb{CP}^2$ Test Scope

**Reviewer request:** Prove the all-arity cyclicity claim, in particular that solving $d_\alpha(\widetilde{\Theta}) = \Theta$ preserves cyclic symmetry at each step (currently only asserted in Theorem 3), or else restrict the claim and the resolution of Reiterer's pairing question to checked arities; also state explicitly that the $\mathbb{CP}^2$ test covers only $d, h, \Box, f_1, g_1$ and no higher operation.

**Changes made in `SOLUTION.md` and `verify.py`:**
1. **Replaced the flawed Theorem 3 proof with a complete all-arity proof:**
   - **Audit finding on `#11833`:** The previous assertion in Theorem 3 that each $\boldsymbol{\Lambda}_k(u)$ is individually skew-adjoint/cyclic was **false** — individual Koszul pieces $F_r$ ($r$ even, e.g. $\boldsymbol{\Lambda}_2(0) = F_2$ and $F_4$) and $G_r$ ($r$ odd, e.g. $G_3, G_5$) are *not* cyclic (`verify.py` now demonstrates explicitly that $\min|\langle F_2(x,y), z\rangle \pm \langle x, F_2(y,z)\rangle| = 2.21\times 10^{-1}$).
   - **New all-arity proof (`SOLUTION.md`, Derivation Sec. 3, Theorem 3):** Using the functor of points over a graded-commutative ring $\mathcal{R}$ on the degree-$+2$ slice $X_{\mathcal{R}}^2$, we extract from $\boldsymbol{\Psi}(u) := \boldsymbol{\Phi}_{\mathrm{tot}}(u)^{-1}$ (via $\Delta_{\mathrm{ord}}$ and $\delta$) the formal diffeomorphism $\psi_u(\phi) \in X_{\mathcal{R}}^2[[u,\phi]]$ (regular at $u = 0$, $\psi_u(0)=0$, $d\psi_u|_0 = e^{-L(u)}$), derive the Frobenius-manifold PDE $u\,(D^2\psi_u)_\phi(v,w) + d\psi_u|_\phi(v)\cdot d\psi_u|_\phi(w) = d\psi_u|_\phi(T_\phi(v,w))$, form the flat connection $J_u(\phi) = M_{\exp_\cdot(\psi_u(\phi)/u)}\circ d\psi_u|_\phi$, and prove that the pairing pullback $\Omega_u(\phi) := J_{-u}(\phi)^* J_u(\phi)$ is **regular at $u = 0$** (since $(\psi_u - \psi_{-u})/u$ contains no negative powers of $u$) with $\Omega_u(0) = e^{-L(-u)^*} e^{-L(u)} = \mathrm{Id}$ and $u\,\partial_v \Omega_u(\phi) = \Omega_u(\phi)\mathcal{T}_v(\phi) - \mathcal{T}_v(\phi)^*\Omega_u(\phi)$. Comparing $O(u^1)$ vs $O(u^0)$ by induction on homogeneous degree $N \ge 1$ in $\phi$ proves simultaneously $\Omega_u(\phi) \equiv \mathrm{Id}$ and $\mathcal{T}_v(\phi)^* = \mathcal{T}_v(\phi)$ to all orders, polarizing to strict cyclicity $\langle \theta_n(x_1,\dots,x_n), x_0\rangle = \langle x_1, \theta_n(x_2,\dots,x_n,x_0)\rangle$ for **all $n \ge 2$** (and pointwise-to-global cyclicity on curved $(M_4, g)$).
   - **New numerical corroboration in `verify.py`:**
     - Universal Frobenius-algebra check on $\mathbb{R}[x]/(x^4)$ with random $f_1^*=+f_1, g_1^*=-g_1$: $\max|\Omega_u(\phi) - I| = 2.22\times 10^{-16}$ ($\deg_\phi \le 3, \deg_u \le 2$) and relative cyclicity of $\theta_2,\dots,\theta_6 \le 7.9\times 10^{-16}$.
     - Direct $\mathbb{Z}$-graded Grassmann check of Theorem 3 on the actual 32-component $\mathfrak{a}_\#$ with odd + even coordinates (`degs=(1,1,2)` and `(1,1,1)`): graded adjoint $\langle A(Y), Z\rangle_{\mathcal{R}} = \langle Y, A^*(Z)\rangle_{\mathcal{R}}$ to $\le 1.68\times 10^{-14}$ (`12.0`–`13.3` error without Koszul sign $(-1)^{|e_\alpha||e_\gamma|}$), $|M_E^* - M_E| = 0.0\times 10^0$, and $|\Omega_u(\phi) - I| \le 2.48\times 10^{-16}$ (`1.70`–`1.80` error without Koszul sign).
     - PDE recursion matches Koszul-brace formulas on $\mathfrak{a}_\#$ for $n=3,4,5$ to $1.2\times 10^{-16}, 1.5\times 10^{-16}, 9.4\times 10^{-17}$.
     - Extended physical $\mathfrak{a}$ verification from $n \le 5$ (previous `#11833`) to **$n = 6$** in both Lorentzian and Euclidean signatures (including mixed-parity cyclic shift & graded transposition checks), confirming nonzero $\theta_6$ (`|th|_a = 3.03` Lorentzian, `6.71` Euclidean) with `sub <= 9.0e-16`, `id <= 1.8e-15`, `cyc(th) <= 6.3e-16`, `BV-cyc(b) <= 1.6e-14`, `[h,b] <= 1.4e-14`, `Depth0 <= 1.1e-13`.
   - **Narrowed framing of Reiterer's pairing question (`1912.03110`, Sec. 1 Question 3):** Explicitly clarified that we resolve the classical/algebraic pairing question (strict cyclicity of all $\theta_n$ and BV-cyclicity of all $b_n = [h,\theta_n]$, which reduces to strict cyclicity on $\ker h$, matching the strict $n=2$ Schouten–de Rham algebra), while off $\ker h$ the $b_n$ satisfy BV-cyclicity rather than strict $L_\infty$-cyclicity and loop-level quantization/anomalies in Reiterer's Question 3 remain open.
2. **Explicit $\mathbb{CP}^2$ test scope (plus added curved arity 2 & 3 checks):**
   - Explicitly stated in `## Result`, `## Which open part`, `## Verification`, `## Comparison with known results`, and `verify.py` stdout that the previous `#11833` $\mathbb{CP}^2$ test covered only the linear operators $(d_\#, h_\#, h, \Box_{\mathrm{HdR}}, f_1, g_1)$, and that the revised `verify.py` tests those linear operators (all $\le 2.78\times 10^{-13}$) **plus** the arity-2 and arity-3 curved operations $(\theta_2, b_2, \theta_3, b_3)$ in 3-jet Taylor arithmetic (`|theta_3| = 13.34`, `sub = 0.0e+00`, `ideal = 4.4e-15`, `pt-cyc = 5.4e-15`, Depth $-1$ $|S + [d_\#,\theta_3]| = 2.01\times 10^{-14}$ vs $|S| = 89.79$, $[h, b_3] = 4.78\times 10^{-12}$, Depth $0$ at $n=2$: $2.01\times 10^{-14}$ vs `71.29`, Depth $0$ at $n=3$: $1.37\times 10^{-12}$ vs `840.74`).
   - Explicitly noted that arities $n \ge 4$ on curved 4-manifolds follow analytically from Theorems 1–3 and are **not** separately run in 3-jet arithmetic.

---

## Reviewer Request 3: Repair $S_{r+1}$-Equivariance of the Cobar Contracting Homotopy $g$

**Reviewer request:** Remove or repair the claim that $g$ is $S_{r+1}$-equivariant (at $n=6$, relabelling input gluons changed numerators by up to ~12% in previous `verify.py`), noting that an equivariant choice can be obtained by averaging $g$ over $S_{r+1}$ to get $g_{\mathrm{av}}$ and using $g_{\mathrm{eq}} = g_{\mathrm{av}} u g_{\mathrm{av}}$, which must be implemented and rechecked.

**Changes made in `SOLUTION.md` and `verify.py`:**
- **Root cause identified:** Proposition 4 in `#11833` computed Hodge pseudoinverses and orthogonal complements using the standard Euclidean inner product in the non-$S_{r+1}$-invariant cycle-partition basis of $\mathcal{K}_r$, breaking $S_{r+1}$-equivariance for $r \ge 3$ ($\max_i\|[\rho(s_i), g_{\mathrm{raw}}]\|_\infty = 3.06\times 10^{-1}$ on $\mathcal{K}_3$ and $4.32\times 10^{-1}$ on $\mathcal{K}_4$).
- **Repaired construction (`SOLUTION.md`, Derivation Sec. 4, Proposition 4):** Implemented exact $S_{r+1}$-averaging of $g_{\mathrm{raw}}$ via the sparse left-coset chain $S_2 \le S_3 \le \cdots \le S_{r+1}$ (requiring only $r(r+1)/2$ sparse conjugations by adjacent transpositions $s_i = (i, i+1)$) to obtain $g_{\mathrm{av}}$, followed by
  $$g_{\mathrm{eq}} := g_{\mathrm{av}} u g_{\mathrm{av}},$$
  and proved algebraically that $u g_{\mathrm{av}} u = u$ and $u g_{\mathrm{av}}^2 u = 0$ imply $g_{\mathrm{eq}}^2 = 0$, $u g_{\mathrm{eq}} + g_{\mathrm{eq}} u = I$, $v g_{\mathrm{eq}} + g_{\mathrm{eq}} v = 0$, and $[\rho(\sigma), g_{\mathrm{eq}}] = 0$ for all $\sigma \in S_{r+1}$. Added canonical $O(\dim)$ diagonal Koszul parity-sign transport $D(\mathbf{p})$ from $\mathbf{p}=\mathbf{0}$ to arbitrary mixed parity tuples $\mathbf{p} \in \{0,1\}^{r+1}$, preserving both $S_{r+1}$-equivariance across mixed parities and exact anticommutation $\mathcal{D}(d) g_{\mathrm{eq}} + g_{\mathrm{eq}} \mathcal{D}(d) = \mathcal{D}(h) g_{\mathrm{eq}} + g_{\mathrm{eq}} \mathcal{D}(h) = 0$.
- **Clarified scope of numerator permutation symmetry:** Because $N_T^{\mathrm{cobar}}(x_1,\dots,x_{n-1}; x_n) = \langle x_n, \mathsf{p}(w_T^{\mathrm{gca}})\rangle$ keeps root leg $x_n$ fixed, $S_{r+1}$-equivariance of $g_{\mathrm{eq}}$ ($r = n-2$) gives strict **$S_{n-1}$-equivariance** under all relabellings of $\{x_1,\dots,x_{n-1}\}$; full $S_n$ crossing symmetry involving leg $x_n$ is explicitly not claimed.

### Old (`#11833` / `g_raw`) vs New (`g_eq`) Numerical Comparison

| Quantity | Old (`#11833` / `g_raw`) | New (`g_eq = g_av u g_av`) |
|---|---|---|
| Equivariance $\max_i\|[\rho(s_i), g]\|_\infty$ on $\mathcal{K}_3$ ($m=4$, $\dim 192$) | `3.06e-01` | `3.3e-16` |
| Equivariance $\max_i\|[\rho(s_i), g]\|_\infty$ on $\mathcal{K}_4$ ($m=5$, $\dim 1920$) | `4.32e-01` | `5.0e-16` |
| Parity-transport check $\mathcal{D}(d)g + g\mathcal{D}(d)$, $\mathcal{D}(h)g + g\mathcal{D}(h)$ ($\mathcal{K}_1\dots\mathcal{K}_4$, all slots, odd & mixed parity) | not explicitly tested | `0.0e+00`, `0.0e+00` |
| Homotopy identities on $\mathcal{K}_4$: $g^2$, $ug+gu-I$, $vg+gv$ | `3.5e-16`, `1.6e-15`, `2.5e-15` | `1.5e-16`, `8.9e-16`, `7.8e-16` |
| $n=6$ `(-1,1,-1,1,-1,1)` relabelling `swap(0,1)` error (rel. to $\max\|N\|$) | `2.13e-02` (kinematics-dependent; ~12% in referee check) | `1.71e-15` |
| $n=6$ `(-1,1,-1,1,-1,1)` relabelling `swap(1,2)` error (rel. to $\max\|N\|$) | `1.37e-02` | `1.85e-15` |
| $n=4$ $S_3$-relabelling error (3 perms across 3 nonvanishing helicities) | not tested | `4.12e-16` – `3.07e-15` |
| $n=5$ $S_4$-relabelling error (3 perms across 3 helicities) | not tested | `3.99e-16` – `7.18e-16` |
| $n=6$ $S_5$-relabelling error (3 perms incl. `(3,0,4,1,2)`, 4 helicities) | failed (`2.13e-02`) | `1.73e-15` – `2.61e-15` |
| $n=4,5,6$ max relative Jacobi residual | `5.54e-15` | `5.26e-15` |
| $n=4,5,6$ max error vs Feynman-gauge Berends–Giele YM | `6.00e-12` | `9.58e-12` |
| $n=4,5,6$ max gauge / Ward error | `3.74e-14` | `2.71e-14` |
| Physical $\mathfrak{a}$ arity verification range (Lorentzian & Euclidean) | $n = 2,\dots,5$ | $n = 2,\dots,6$ (nonzero $\theta_6$) |
| Curved $\mathbb{CP}^2$ 3-jet verification scope | linear $(d_\#, h_\#, h, \Box, f_1, g_1)$ only | linear + arity 2 & 3 $(\theta_2, b_2, \theta_3, b_3)$ |
| Total `verify.py` runtime | `42.91s` | `162.99s` |

---

## Additional Audit Corrections

1. **Corrected Theorem 1(1)–(2) on full $\mathfrak{a}_\#$:** Replaced the SDYM-only claim that $[h_\#, f_1] = -[d_\#, g_1]$ and $[f_1, [d_\#, f_1]] = 0$ hold separately (both are individually nonzero on $\Omega^4\epsilon$) with the exact combined $\mathcal{O}(u^2)$ Maurer–Cartan identity $[d_\#, g_1] + [h_\#, f_1] + \frac{1}{2}[f_1, [d_\#, f_1]] = 0$ (now verified explicitly in `verify.py` to `1.11e-16` Lorentzian / `0.00e+00` Euclidean), corrected the $\Omega^4\epsilon \to \Omega^0$ normalization identity to $c_z c_w \sigma (\star_4\mathrm{vol}_g) = c_g$, completed the $\mathcal{O}(u^3)$–$\mathcal{O}(u^5)$ bidegree vanishing argument, and replaced the Kähler-only $-i d^c$ remark with the signature-independent proof of $[L_{\omega_+}, \Box_{\mathrm{HdR}}] = 0$ valid in both Lorentzian and Riemannian signatures.
2. **Tightened proofs of Theorems 2, 3, and Proposition 4:** Explicitly separated all row-degree cases in Theorem 2 (including row-1 ideal preservation with $n \ge 3$); wrote out the graded-adjoint Koszul sign $(-1)^{|e_\alpha||e_\gamma|}$, scalar Euler homogeneity, and exact polarization Koszul-sign matching in Theorem 3; added the block upper-triangularity, short-exact-sequence acyclicity of $\bar{U}_C$, and non-uniqueness remark in Proposition 4; and tightened the wording on Reiterer Lemma 10 / Footnote 38 regarding Lorentz non-invariance of $h$.
3. **Fixed cross-reference numbering in Reiterer (`1912.03110`):** Corrected `Lemma 2` $\to$ `Lemma 10` (Lorentz non-invariance of $h$), `Lemma 6` $\to$ `Lemma 17` (cobar construction), and `Eq. (3.1)` $\to$ `Lemma 9, Eq. (3.3)` (subquotient definition of $\mathfrak{a}$), and verified all equation numbers `(3.3), (5.7)–(5.8), (6.4), (6.19), (6.21)`, footnotes `12, 38, 92`, and Appendix `C` verbatim against the downloaded LaTeX source.
4. **Fixed section references in Bonezzi et al. (`2612.06426`):** Corrected `Sec. 4–5` $\to$ `Sec. 3–4` and `Sec. 5.3` $\to$ `Sec. 4.3` (ideal preservation proof).
5. **Audited `## Sources`:** Restricted `## Sources` strictly to the 7 arXiv preprints directly downloaded and inspected in full PDF/LaTeX source plus GitHub issues `#11833` and `#7845`, removing 8 un-inspected secondary references that appeared in `#11833`.
