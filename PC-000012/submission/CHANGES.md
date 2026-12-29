# Summary of Revisions for PC-000012 (Issue #11456)

This document lists each numbered reviewer request from issue #11456 (`2026-12-28T20:47:19Z`) and specifies every change made in `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: General Curved Minisuperspace $V(Q)$ vs. $V(t)$, Formal Asymptotic Status, and Failure of $\hat\Omega^2 > 0$ for $|k\eta| < \sqrt{2}$

> *"Please narrow Theorem 1 and the claim for general curved minisuperspace models, or prove the general case: your coordinates (G00 = -2V(t), G0i = 0, S0 = -2M times the integral of V) satisfy the Hamilton-Jacobi equation only if V is constant on the level sets of S0, so a general V(Q) is not covered (the curved test in verify.py also uses V(t)). Either state this restriction or give an explicit reduction for general V(Q) with updated formulas, present the all-orders result as a formal asymptotic construction unless you add remainder bounds, and note that Omega^2 > 0 fails as an operator condition for your de Sitter perturbations when |k eta| < sqrt(2)."*

### Changes Made

1. **Explicit general-$V(Q)$ reduction in Hamilton–Jacobi action coordinates $(s, x^i)$ + Schwarz obstruction of proper-time coordinates:**
   - **Old statement (Theorems 1 & 2):** Assumed WKB-adapted coordinates $(\tilde G_{00} = -2V(t), \tilde G_{0i} = 0, \tilde G_{ij} = g_{ij}(t,x))$ with $S_0 = -2M\int^t V(s)\,ds$ and claimed coverage for general curved minisuperspace models; `verify.py` `[1D]` tested only $V = V(t)$ and $g = g(t)$.
   - **New statement (Theorems 1A/1B & 2A/2B):**
     - Explicitly proved the **Schwarz integrability obstruction** for WKB proper-time orthogonal coordinates: $\partial_i W_0 = \tilde G_{0i} = 0$ and $\partial_t W_0 = -2V$ imply $0 = \partial_t\partial_i W_0 = \partial_i\partial_t W_0 = -2\partial_i V$, restricting $(\tilde G_{00}=-2V, \tilde G_{0i}=0)$ strictly to the $\partial_i V = 0$ subclass (**Theorems 1B & 2B**).
     - Proved the **general $V(Q) > 0$ case** (**Theorems 1A & 2A**) with no symmetry restriction on $V(Q)$ by switching to **Hamilton–Jacobi action coordinates** $s := -W_0(Q)$ and $G^{ab}(\partial_a W_0)(\partial_b x^i) = 0$, which always exist locally whenever $V(Q) > 0$ (since $dW_0$ is exact and timelike) and yield the strictly block-diagonal metric $\tilde G_{ss} = -\frac{1}{2V(s,x)}$, $\tilde G_{si} = 0$, $\tilde G_{ij} = g_{ij}(s,x)$. Rescaling $\Phi = (2Vg)^{1/4}\Psi$ maps $\hat H\Psi = 0$ identically to $[\hbar^2\partial_s^2 + \hat\Omega_s^2(s)]\Phi = 0$ with $\hat\Omega_s^2 = M^2 I + 2M(\hat h_0 + M^{-1}\hat h_1)$, $\hat h_0 = \frac{\hat H_m(s,x)}{2V(s,x)}$, $\hat h_1 = \frac{1}{2}\hat\Pi_i\frac{g^{ij}}{2V}\hat\Pi_j^\dagger - \frac{\hbar^2}{2}\rho^{-1/2}\partial_s^2(\rho^{1/2})$, canceling $V(s,x)$ completely from the leading $O(M^2)$ term.
     - Derived complete closed-form NNLO ($O(M^{-2})$) action-time formulas $\widehat{|\Delta|}_{2,s}$, $\hat U_{2,s} = \exp(-\frac{i\hbar}{4M^2}\partial_s\hat h_0)$, $\hat H_{{\rm eff},s}^{\rm FW}$, and $\hat H_{{\rm eff},s}^{\rm polar}$ (Theorem 2A), and proved analytically and numerically (`err = 1.29e-16`) that multiplying $\hat H_{{\rm eff},s}^{\rm polar}$ by $2V(t)$ recovers the proper-time polar Hamiltonian $\hat H_{\rm eff}^{\rm polar}(t)$ term by term when $\partial_i V = 0$.
   - **New verification in `verify.py` (`[1A]`, `[1B]`, `[1C]`):**
     - `[1A]` Verified an explicit non-adapted analytic HJ map $(Q^0,Q^1)\mapsto (s,x)$ for $W_0 = -e^{Q^0}\cosh(0.6 Q^1)$ with $\min|\partial_x V|_s| = 0.1693 > 0$: $\max|\tilde G_{sx}| = 1.00\times 10^{-16}$, $\max|\tilde G_{ss}+1/(2V)| = 2.22\times 10^{-16}$, HJ residual $1.78\times 10^{-15}$.
     - `[1B]` Replaced the $V(t), g(t)$ curved test with a genuinely $(s,x)$-dependent curved 2D minisuperspace ($V(s,x)$ and $g(s,x)$ both varying with $s$ and $x$, plus non-commuting $2\times 2$ matter with $\|[\hat h_0,\partial_s\hat h_0]\| > 0.5$ and $\|[\hat h_0,\hat h_1]\| > 0.5$): verified $s$-time $\sigma_3$-FW recursion ($k=0\dots 4$, slopes $0.977, 1.945, 2.929, 3.884, 4.816 \approx k+1$) and direct 2nd-order WDW PDE agreement to $O(M^{-3})$ across $M=30,60,120,240$ ($\text{FW}\cdot M^3 = 0.4070 \to 0.4181$, $\text{Pol}\cdot M^3 = 0.3947 \to 0.4052$, $|\Delta Q_{\rm KG}| \le 1.80\times 10^{-12}$, while dropping $\pm\frac{i\hbar}{8M^2}[\hat h_0,\partial_s\hat h_0]$ degrades to a flat $O(M^{-2})$ plateau $0.0205 \to 0.0197$).

2. **Formal asymptotic status & explicit finite-order remainder bound:**
   - **Old statement:** Described the all-orders $\sigma_3$-FW recursion without distinguishing fixed-order remainder bounds from the formal asymptotic nature as $k \to \infty$.
   - **New statement:** Explicitly presents the all-orders ($k \to \infty$) construction (and the unbounded-operator case) as a **formal asymptotic $1/M$ construction** (diverging Gevrey-1 factorially, Theorem 3), while proving an explicit finite-order Duhamel + Gronwall norm-drift bound $0 \le \|\tilde\phi_{+,N}(s)\|^2 - Q_{\rm KG} = \|\tilde\phi_{-,N}(s)\|^2 \le \tilde C_N M^{-2N-2}$ ($\tilde C_N' M^{-2N-4}$ with oscillatory integration by parts in $s$-time, $O(M^{-2N-2})$ in $t$-time) for any fixed $N \ge 1$ on bounded smooth operator families with uniform spectral gap $\hat\Omega_s^2 \ge c_0 M^2 I > 0$ on $[s_0, s_1]$.

3. **Explicit failure of $\hat\Omega^2 > 0$ for de Sitter perturbations when $|k\eta| < \sqrt{2}$:**
   - **Old statement:** Assumed $\hat\Omega^2 > 0$ in Theorem 1 and noted superhorizon negative values for $|v_k| > v_{\rm Gribov}$ only late in Theorem 4 without flagging the failure of $\hat\Omega^2 > 0$ as an operator condition in Theorem 1.
   - **New statement:** Explicitly states in **both Theorem 1 and Theorem 4** (`## Result` and `## Derivation`) that $\hat\Omega^2(\eta) > 0$ holds as a strict operator condition on $L^2(\mathbb{R})$ **only** in the subhorizon regime $|k\eta| > \sqrt{2}$ and **fails** for $|k\eta| < \sqrt{2}$ (where $\inf\sigma(\hat\Omega^2(\eta)) = -\infty$), so the superhorizon NNLO evolution is strictly a formal weak-coupling asymptotic expansion valid on states localized well inside $|v_k| \ll v_{\rm Gribov}(\eta)$.
   - **New verification in `verify.py` (`[3A]`):** Direct eigenvalue computation of $\hat\Omega^2(\eta)$ on $[-25, 25]$ across $|k\eta| = \sqrt{2}$ confirms strictly positive $\lambda_{\min} \in \{+40.10, +86.23, +100.69\}$ for $|k\eta| \in \{2.00, 1.50, 1.42\} > \sqrt{2}$ and sharply negative $\lambda_{\min} \in \{-104.40, -11488.82, -78780.76\}$ for $|k\eta| \in \{1.40, 1.00, 0.50\} < \sqrt{2}$.

---

## Reviewer Request 2: Drop "Irreducible" in Theorem 3, Account for the Exact Milne Frame $W = 1/(2|\Phi|^2)$, and Clarify/Extend Asymptotics Beyond $z = 7$

> *"Please drop the word irreducible for the Stokes floor in Theorem 3, or define the class of frames in which it is a lower bound and prove it: in the linear two-component frame built from the exact modulus and phase of your Hankel solution (W = 1/(2|Phi|^2)) the negative-frequency component is identically zero, so the floor is a property of the optimally truncated adiabatic basis, and its asymptotic form currently rests on a saddle estimate and numerics up to z = 7."*

### Changes Made

1. **Dropped "irreducible" completely:**
   - Removed every occurrence of "irreducible" from `SOLUTION.md` and `verify.py`. Theorem 3 now accurately calls the result the **optimal-truncation adiabatic Stokes floor** of local truncated adiabatic bases (such as the iterative $\sigma_3$-FW basis).

2. **Explicit proof and numerical verification of the exact Milne / Lewis–Riesenfeld linear two-component frame ($W = 1/(2|\Phi|^2)$):**
   - Added a complete analytical proof in Theorem 3 (`## Derivation`, Sec. 3) showing that in the fixed, linear, state-independent $\sigma_3$-pseudo-unitary frame built from $W(a) = \frac{1}{2|\Phi_{\rm exact}(a)|^2}$ and $D_a = \partial_a + \frac{W'}{2W}$, the $2\times 2$ Hamiltonian is strictly diagonal $\mathbf{H}^{\rm exact}(a) = W(a)\sigma_3$ and $\psi_-^{\rm exact}(a) \equiv 0$ identically for all $a > 0$. Explained clearly that constructing $W(a)$ uses global non-perturbative boundary-condition data beyond all orders in $1/z$, whereas local adiabatic bases use only finitely many derivatives of $\Omega^2$.
   - **New verification in `verify.py` (`[2A]`):** Verified $|\psi_+^{\rm exact}|^2 = 1.000000000000000$ and $|\psi_-^{\rm exact}|^2 \le 9.92\times 10^{-229}$ across $z\in\{1.5, 3, 7, 15\}$ in 120-digit `decimal` arithmetic, plus dynamic $2\times 2$ Milne Hamiltonian off-diagonal coupling $|H_{12}| = 8.12\times 10^{-10}$ (zero up to 4th-order finite-difference truncation error).

3. **Extended high-precision numerics from $z = 7$ to $z = 25$ (46 orders of magnitude) and corrected the asymptotic prefactor:**
   - **Old statement:** Claimed $\Delta N_+^{\rm min}(z) \sim \frac{1}{2\pi z}e^{-4z}$ with unit prefactor in $a$-time based on the Hankel saddle estimate and float64 numerics stopping at $z = 7$ (`ratio = 0.9585`).
   - **New finding & corrected statement:** Extending the exact Taylor-jet $\sigma_3$-FW recursion to $z = 25$ ($\Delta N_+^{\rm min} = 2.4089\times 10^{-46}$) using 120-digit Python stdlib `decimal` arithmetic (`verify.py` `[2B]`–`[2C]`) revealed that while the **Hankel series itself** converges strictly to $C_{\rm Hankel} = 1$ (ratio $0.8834 \to 0.9741$ at $z=25$, Richardson $0.999963$), the **iterative $\sigma_3$-FW $a$-time ratio actually crosses $1.000$ at $z = 15$ (`1.00140`)** and reaches `1.01715` at $z = 25$ (Richardson $C_{\rm FW}^{(a)} \approx 1.04155$), while the $z$-time ratio ($k_{\rm opt} = 2z - 1$) reaches `0.36135` at $z = 25$ (Richardson $C_{\rm FW}^{(z)} \approx 0.36689$, $C_a/C_z \approx 2.8389$).
   - **Transparent asymptotic status:** Theorem 3 now states explicitly that $\Delta N_+^{\rm min}(z) \sim C_{\rm frame}\,\frac{1}{2\pi z}\,e^{-4z}$ rests on the Borel–Dingle saddle-point instanton estimate combined with 120-digit numerics up to $z = 25$, and lists an analytic closed-form derivation of the scheme- and clock-dependent $O(1)$ prefactors $C_{\rm FW}^{(a)}, C_{\rm FW}^{(z)}$ as open in `## Which open part`.

---

## Reviewer Request 3: Revise Clock-Frame Ambiguity and DRG Claims in Theorem 4 and Open-Part List

> *"Please revise the clock-frame ambiguity and DRG claims in Theorem 4 and the open-part list: the power-spectrum difference comes from evaluating the same operator v^2 in two states related by your unitary U2 and vanishes if the observable is also transformed, so justify physically that v^2 is the right observable in both frames or do not call it an ambiguity; and C2 = 20/3 rules out only simple exponentiation of the NLO term, not a dynamical renormalization group resummation, so that question should not be listed as resolved."*

### Changes Made

1. **Replaced "clock-frame ambiguity" with covariant unitary equivalence vs. bare-$\hat v_k^2$ operator-identification (quantization) shift:**
   - **Old statement (Theorems 2 & 4):** Called $-\frac{3\kappa^2 H_0^4\eta^6}{1+k^2\eta^2}$ an "exact $O(\kappa^2)$ clock-frame ambiguity in the primordial power spectrum" and referred to "operator-valued frame inequivalence."
   - **New statement:**
     - Dropped "ambiguity" and "frame inequivalence" throughout `SOLUTION.md` and `verify.py`.
     - Explicitly proved and verified (`verify.py` `[3B]`, `cov_diff <= 5.6e-16`) **exact unitary equivalence**: transforming both state and observable covariantly under $\hat U_2(\eta)$ ($\hat v_k^2 \mapsto \hat U_2\hat v_k^2\hat U_2^\dagger$) gives identically equal power spectra (zero difference).
     - Accurately characterized $-\frac{3\kappa^2 H_0^4\eta^6}{1+k^2\eta^2}$ as the NNLO ($O(\kappa^2)$) **operator-identification (quantization) difference** between two distinct Hermitian observables sharing the same classical limit $v_k^2$ and agreeing through NLO $O(\kappa)$: bare $\hat v_k^2$ in the polar frame vs. bare $\hat v_k^2$ in the FW (Newton–Wigner-like) frame ($\hat U_2^\dagger\hat v_k^2\hat U_2 - \hat v_k^2 = -\frac{3}{2}\kappa^2 H_0^4\eta^7\{\hat v_k,\hat\pi_k\}_+ + O(\kappa^3)$), which decays as $a^{-6}$ on superhorizon scales.

2. **Narrowed the $C_2 = \frac{20}{3}$ claim to ruling out simple exponentiation only, and removed DRG resummability from the resolved list:**
   - **Old statement:** Claimed $C_2 = \frac{20}{3}$ "disproves naive single-coupling DRG exponentiation (open problem #2 of `2011.06426`)" and listed "DRG resummability of the NLO secular logarithm" as resolved in `## Which open part`.
   - **New statement:**
     - Clarified across `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` that $C_2 = \frac{20}{3} \neq 2$ rules out **only simple (single-coupling linear) exponentiation** $\exp(\kappa\delta_k^{(1)}) = 1 - 2u + 2u^2 + \cdots$, **not** a general Dynamical Renormalization Group (DRG) resummation (`hep-th/9506161`, `0912.1608`).
     - Explicitly demonstrated (and verified algebraically in `verify.py` `[3D]`) that a nonlinear RG power-law envelope $(1 + \frac{14}{3}u)^{-3/7} = 1 - 2u + \frac{20}{3}u^2 + O(u^3)$ reproduces both NLO and NNLO leading logarithms through $O(\kappa^2)$, so testing general nonlinear or multi-coupling DRG flows requires $O(\kappa^3)$ and higher-order computation.
     - Removed DRG resummability from the resolved list and explicitly placed **DRG resummation of superhorizon secular logarithms** in the **"Explicit scope boundary (what remains open)"** list in `## Which open part`.

---

## Additional Verification & Citation Improvements

- Opened and inspected every primary source in `## Sources` directly (adding newly opened primary sources `gr-qc/9604011`, `1511.05545`, `hep-th/9506161`, `0912.1608`, and updating Barontini's published PRR citation to *Phys. Rev. Research* **8**, L022047 (2026) and Chataignier 2020 to PRD **101**, 086001 from the opened `.tex`/HTML records).
- Upgraded `verify.py` `[1D]` to check Faddeev–Popov linearity on the **evolved** state at $t = 0.8$ (`err <= 2.78e-16`), and confirmed clean execution with zero warnings via `cd /tmp && python3 -W error /workspace/submission/PC-000012/verify.py` (exit code `0`, runtime `26.37 s`).
