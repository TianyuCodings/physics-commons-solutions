# Revision Summary (`CHANGES.md`) — PC-005842 (Issue #12948)

This document lists each reviewer request on GitHub issue `#12948` (`comment 8195675227`) and records the exact changes made across `SOLUTION.md` and `verify.py`.

---

## Point 1: Theorem 2(b) State Class & Failure of Unrestricted State-Independence on Massless RN

**Reviewer request:**
> 1. Theorem 2(b): please restrict the state class or prove that the V⁻² coefficient is the same for “any initial Hadamard state”. Smoothness of ω0 − ωU inside D(S) does not control the limit at the Cauchy horizon, and Hollands–Wald–Zahn (arXiv:1912.06047) assume RNdS, β > 1/2 and regularity reaching the cosmological horizon (their footnote 3 says the RN analogue is the absence of radiation coming in from infinity). On massless RN, persistent ingoing radiation gives Hadamard states on D(S) with a different V⁻² coefficient: a coherent state adds an oscillating term (non-negative for minimal coupling), and a (mixed) thermal incoming state at a suitable temperature cancels the coefficient where the Unruh value is negative, as you report at Q/M = 0.99.

**Old statement (`previous/SOLUTION.md`):**
- Claimed in `## Result` (item 2(b)) and `## Derivation` (Sec. 2, Part (b)) that no smooth ($C^2$ or $C^4$) ambient coupled extension exists across $\mathcal{CH}^R$ *"for **any** initial Hadamard state $\omega_0$"*, asserting *"since $\omega_0 - \omega_U$ is smooth on $D(S)$ and Hollands–Wald–Zahn `arXiv:1912.06047` Conclusion 2 / `arXiv:2006.10991` show the leading $C V^{-2}$ coefficient is universal across all Hadamard states"*.

**New statement (`SOLUTION.md` & `verify.py`):**
1. **Restricted Theorem 2(b) explicitly to the admissible asymptotic Hadamard state class $\mathcal{S}_{\mathrm{adm}}(g_0)$:**
   - **RNdS ($\Lambda > 0$):** Explicitly restricts to $\beta := \alpha_{\mathrm{QNM}} / \kappa_- > 1/2$ (with $\mu^2 = m^2 + 4\xi\Lambda > 0$ and the mode-sum limit interchange of `arXiv:1912.06047` Sec. 5.2), and to states $\omega_0$ that are **Hadamard in a neighborhood of an initial Cauchy surface $\Sigma$ of $\mathrm{I} \cup \mathrm{II} \cup \mathrm{III}$ extending across the cosmological horizon $\mathcal{H}_c^-$** (`arXiv:1912.06047`, Fig. 1, Proposition 5.1, Footnote 3). The proof now uses Proposition 5.1's exact $L^p_{\mathrm{loc}}(\mathbb{R}_-)$ ($p > 1$, hence $L^1_{\mathrm{loc}}$) bound on $t_{VV} = \langle :T_{VV}: \rangle_{\omega_0} - \langle :T_{VV}: \rangle_{\omega_U}$ directly against $C_U V^{-2} \notin L^1_{\mathrm{loc}}$ and the continuous $O(\hbar)$ LHS $L_{VV} \in L^1_{\mathrm{loc}}$.
   - **Asymptotically flat RN ($\Lambda = 0$):** Explicitly restricts to Hadamard states $\omega_0$ on $D(S)$ satisfying the **no-persistent-ingoing-radiation condition** from $\mathscr{I}^-$ (`arXiv:1912.06047`, Footnote 3): $\lim_{v \to +\infty}(\langle :T_{vv}: \rangle_{\omega_0} - \langle :T_{vv}: \rangle_{\omega_U}) = 0$, equivalently $\Delta T_{VV} = o(V^{-2})$ as $V \to 0^-$ (explicitly noting $\omega_U$ and compactly supported smooth local/coherent perturbations via Price-law decay `arXiv:1501.04598`).
2. **Added Proposition 2(c) (analytic proof + numerical verification in `verify.py` Suite 2d) proving why unrestricted Hadamard states on massless RN fail state-independence:**
   - **Pure coherent state $\omega_{\phi_{\mathrm{cl}}} = \omega_{\mathrm{ref}} \circ \alpha_{\phi_{\mathrm{cl}}}$:** Constructs a globally smooth real solution $\phi_{\mathrm{cl}} \in C^\infty(D(S))$ vanishing on $\mathcal{H}^- \cup \mathcal{H}^L$ with smoothly switched-on monochromatic ingoing wave $(r\phi_{\mathrm{cl}})|_{\mathscr{I}^-}(v) = A_0 \chi_+(v)\cos(\omega_0 v)$. Proves via Riemann–Lebesgue on the transfer function $H(\omega) = \mathcal{T}^I_{\omega,0}\mathcal{T}^{II}_{\omega,0}$ that $\omega_{\phi_{\mathrm{cl}}}$ is **pure** and **Hadamard** on $D(S)$, yet adds a non-negative (for minimal coupling $\xi = 0$) log-periodic oscillating $V^{-2}$ flux $\Delta T_{VV}^{\mathrm{cl}} = \frac{A_0^2 \omega_0^2}{\kappa_-^2 r_-^2} |\mathcal{T}^I_{\omega_0,0}\mathcal{T}^{II}_{\omega_0,0}|^2 \sin^2(\frac{\omega_0}{\kappa_-}\ln(-V) + \theta_0) V^{-2} + o(V^{-2}) \ge 0$. Verified in `verify.py` at $Q/M = 0.99$, $\omega_0 = 0.15\,M^{-1}$ ($|\mathcal{T}^I_{\omega_0,0}\mathcal{T}^{II}_{\omega_0,0}|^2 = 0.55962$, zero-log-average amplitude $A_0^{\mathrm{avg}} = 7.9733 \times 10^{-3}$, causal switched-on past residual `6.3e-18` and late-time transient `1.24e-04` at $v = 30$).
   - **(Mixed) thermal incoming state $\omega_{U, T_{\mathrm{in}}}$:** Replaces the $\mathscr{I}^-$ vacuum with a KMS state at temperature $T_{\mathrm{in}} > 0$ (recovering $\omega_{\mathrm{HH}}$ at $T_{\mathrm{in}} = T_H = \kappa_+/(2\pi)$), proving $\omega_{U, T_{\mathrm{in}}} - \omega_U \in C^\infty(D(S)^2)$ and deriving the exact positive shift $\Delta\tilde{C}(T_{\mathrm{in}}) = \sum_{\ell=0}^\infty \frac{2\ell+1}{8\pi^2 r_-^2}\int_0^\infty d\omega\, \frac{\omega |\mathcal{T}^I_{\omega\ell}|^2 |\mathcal{T}^{II}_{\omega\ell}|^2}{e^{\omega/T_{\mathrm{in}}} - 1}$. At $Q/M = 0.99$ (where $\tilde{C}_U = -5.42502 \times 10^{-7}\,M^{-4} < 0$ and $\tilde{C}_{\mathrm{HH}} = -4.21870 \times 10^{-7}\,M^{-4} < 0$, $T_H = 1.72434 \times 10^{-2}\,M^{-1}$), `verify.py` solves for the exact cancelling temperature **$T_{\mathrm{in}}^* = 2.37743 \times 10^{-2}\,M^{-1} = 1.3787\,T_H$** with residual $\tilde{C}(T_{\mathrm{in}}^*) = -1.06 \times 10^{-22}$, explicitly noting that $\omega_{U, T_{\mathrm{in}}^*}$ is mixed (whereas Conjecture 9 specifies pure states, and $\omega_{\phi_{\mathrm{cl}}}$ is already pure).

---

## Point 2: Narrowing the Conjecture 9 Resolution Claims

**Reviewer request:**
> 2. Please narrow the statement that four open subproblems of Conjecture 9 are resolved. No result shows that L¹_loc extensions are generically absent: Theorem 1 covers only horizons with returning null geodesics, Theorem 2(b) excludes smooth (C² or C⁴) coupled extensions rather than L¹_loc state extensions, and Theorem 4 treats specially constructed branched covers.

**Old statement (`previous/SOLUTION.md`):**
- `## Which open part`: Stated *"This work directly resolves four open structural and dynamical subproblems of Conjecture 9"* with numbered items `1. Resolved (Theorem 1)`, `2. Resolved (Theorem 2)`, `3. Resolved (Theorem 3)`, `4. Resolved (Theorem 4)`.
- `## Result`: Claimed *"four interlocking rigorous theorems ... Together they resolve the microlocal $L^1_{\mathrm{loc}}$ obstruction ... classify the full fourth-order ... dynamical semiclassical backreaction regularity"*.

**New statement (`SOLUTION.md`):**
- **Withdrew** the statement that four open subproblems of Conjecture 9 are resolved and removed all `Resolved (Theorem ...)` labels.
- Stated plainly at the top of `## Result`, `## Which open part`, and throughout `## Comparison with known results` that **no result proved here shows that $L^1_{\mathrm{loc}}$ algebraic state extensions are generically absent across dynamical Cauchy horizons — the central $L^1_{\mathrm{loc}}$ non-extension question of Conjecture 9 remains open**.
- Precisely narrowed the scope of all four contributions:
  - **Theorem 1:** Restricted $L^1_{\mathrm{loc}}$ obstruction strictly for Cauchy horizons with returning null geodesics (does not apply to black-hole Cauchy horizons without returning null geodesics).
  - **Theorem 2(b):** Excludes smooth ($C^2$ or $C^4$) $\hbar$-smooth coupled metric extensions for states in $\mathcal{S}_{\mathrm{adm}}(g_0)$, **not** $L^1_{\mathrm{loc}}$ algebraic state extensions or weak $C^0/H^1_{\mathrm{loc}}$ metric extensions.
  - **Proposition 3:** Formal leading-order asymptotic backreaction analysis (not a complete classification or PDE existence/uniqueness theorem).
  - **Theorem 4:** Admissibility dichotomy on specially constructed branched-cover spacetimes (non-generic topologies), not a generic non-extension result.

---

## Point 3: Demoting Theorem 3 to a Formal Leading-Order Analysis & Incorporating Missing Branches

**Reviewer request:**
> 3. Theorem 3: please present it as a formal leading-order analysis rather than a complete classification, or prove it. Bounded R in Regime II (for α + 3β ≠ 0) and A ≡ 0 in Regime III are choices: the V⁻² balance also allows a nonzero constant coefficient of ln(−V) in R in Regime II, and nonzero A in Regime III, where R_VV ≈ 2A/(r₋V) is then not locally integrable.

**Old statement (`previous/SOLUTION.md`):**
- Presented as *"Theorem 3 (Complete Three-Regime 4D Nonlinear Backreaction Regularity Dichotomy across $(\alpha, \beta) \in \mathbb{R}^2$)"*.
- In Regime II ($\alpha \neq 0$), asserted bounded $R$ ($B' = -2A'/r_-$) as forced across all $\beta \in \mathbb{R}$.
- In Regime III ($\alpha = 0, \beta \neq 0$), set $A \equiv 0$ and claimed locally integrable $R_{VV} = O(\ln^2|V|) \in L^p_{\mathrm{loc}}$ as the outcome of Regime III.

**New statement (`SOLUTION.md` & `verify.py`):**
1. **Re-labeled and reframed as `Proposition 3 (Formal Leading-Order Asymptotic Analysis of 4D Spherical Backreaction across (α, β) ∈ ℝ²)`**, explicitly noting that it is a formal leading-order asymptotic ansatz analysis with a prescribed $C V^{-2} + o(V^{-2})$ flux (neither a complete classification nor a nonlinear coupled PDE existence/uniqueness theorem).
2. **Derived the exact master $V^{-2}$ balance equation and $\Box R$ structure:**
   $$(\alpha + 2\beta)\, c_R + \frac{4\alpha e^{-2\sigma_0(U,0)}}{r_-} A'(U) = C, \qquad B'(U) = -\frac{2 A'(U)}{r_-} - \frac{e^{2\sigma_0(U,0)}}{4} c_R,$$
   with $R = 4\Lambda + c_R(U)\ln(-V) + O(1)$, $R_{VV} = \frac{2 A(U)}{r_- V} + O(\ln^2|V|)$, and $\Box R = -2 e^{-2\sigma_0(U,0)} c_R'(U) V^{-1} + O(\ln|V|)$ — showing explicitly why any **constant** $c_R \in \mathbb{R}$ avoids a $V^{-1}$ pole in $\Box R$.
3. **Explicitly analyzed and numerically verified (`verify.py` Suite 3c–3d) BOTH previously omitted branches:**
   - **Regime II ($\alpha \neq 0, \alpha + 3\beta \neq 0$):** Bounded $R$ ($c_R = 0$) is explicitly identified as a **branch choice**. Every constant $c_R \in \mathbb{R}$ yields a valid $V^{-2}$ balance $A'(U) = \frac{r_- e^{2\sigma_0}}{4\alpha}(C - (\alpha + 2\beta)c_R)$, $B'(U) = -\frac{e^{2\sigma_0}}{2\alpha}(C - \frac{\alpha + 4\beta}{2}c_R)$ with no $V^{-1}$ pole in $\Box R$. Verified in `verify.py` for $c_R = 0$, $c_R = +0.004 \neq 0$ ($|V^2 H + C| = 1.80 \times 10^{-7}$, $dR/d\ln|V| = +0.00400$, $|V\Box R| = 2.42 \times 10^{-5}$, and 4-component $(U,V)/(\theta,\theta)$ log-drift cancellation `7.46e-02 -> 6.09e-04`, `2.09e-02 -> 1.17e-05`), and the special $A \equiv 0$ branch $c_R = C/(\alpha + 2\beta) = 0.00667$ ($|V^2 H + C| = 1.28 \times 10^{-7}$, $V R_{VV} = +2.22 \times 10^{-9}$). Also noted that on the trace-free Bach line $\alpha + 3\beta = 0$, bounded $R$ requires bounded $\langle :T^a{}_a: \rangle_\omega$ (whereas a logarithmic trace $\sim k\ln(-V)$ fixes $c_R = -8\pi G_N k$).
   - **Regime III ($\alpha = 0, \beta \neq 0$):** $c_R \equiv C/(2\beta)$ is fixed, while $A(U)$ is **free** at leading order ($B'(U) = -\frac{e^{2\sigma_0} C}{8\beta} - \frac{2 A'(U)}{r_-}$). $A \equiv 0$ is explicitly presented as a **branch choice**; for any $A(U) \not\equiv 0$, $R_{VV} \approx \frac{2 A(U)}{r_- V} \notin L^1_{\mathrm{loc}}$ is **not locally integrable**. Verified in `verify.py` for $A \equiv 0$, $A(U) = -0.005(-U)$ ($|V^2 H + C| = 6.10 \times 10^{-6}$, $V R_{VV} = -8.89 \times 10^{-3} \implies R_{VV} \notin L^1_{\mathrm{loc}}$), and constant $A(U) = +0.003$ ($|V^2 H + C| = 2.28 \times 10^{-6}$, $V R_{VV} = +1.07 \times 10^{-2} \implies R_{VV} \notin L^1_{\mathrm{loc}}$).

---

## Additional Accuracy & Verification Improvements

- **Numerical scattering upgrade (`verify.py` Suite 2):** Replaced the 3-term outer RN $1/r$ expansion with an exact 8-term recurrence, reducing RN Wronskian errors from `~1e-6` to `<= 7.6e-09` and sharpening the RN zero-flux crossing from `0.9667` to **`0.9653`** (vs. `arXiv:1906.11303`'s `0.9650`), while also verifying the Hartle–Hawking zero crossing at **`0.9682`** (vs. `0.9675`). Added `os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")`.
- **Bibliographic & proof audit (`## Derivation`, `## Sources`, `verify.py`):** Re-opened all cited arXiv sources directly and fixed metadata/citation errors: full 4-author list and JCAP `01 (2023) 040` citation for `arXiv:2205.11671`; author initials in `arXiv:2411.14964` (`G. Neri`) and `arXiv:2609.10755` (`L. Pisani`); journal numbers for `arXiv:2311.06068` (`L061702`) and `arXiv:2501.05549` (`104061`); corrected `arXiv:1912.06047` references to `Sec. 4.2, Theorems 4.4 & 4.6` (replacing erroneous `Sec. 3.2`/`Sec. 3.3 Theorem 3.3`), `arXiv:2612.37425` to `Sec. 3–4`, and `arXiv:2006.10991` docstring in `verify.py` to `Eq. (14b)` (`7 branches`); dropped unverified `J. Phys.: Conf. Ser.` venue on `arXiv:2509.02051`; replaced TeX-source line numbers with proper section/proposition references; added directly opened references `arXiv:1512.08004`, `arXiv:1501.04598`, and `arXiv:1710.01722`; and tightened proof steps in Theorem 1 (Step 1.2), Proposition 2(c)(1) (sign of $\partial_v\phi_{\mathrm{cl}}$), Proposition 3 (Bach-line trace wording), and Theorem 4 (strict-partiality proximity $\operatorname{dist}(\mathbf{x}_0, B_\pm) < t_*/2$).
