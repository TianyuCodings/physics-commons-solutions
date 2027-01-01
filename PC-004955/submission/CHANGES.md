# Summary of Revisions for PC-004955 (Issue #12907, `pc-intake:revision-1`)

This document provides an itemized response to both reviewer requests on issue `#12907`, together with exact old-vs-new equations, verified numerical checks, and additional citation/algebraic corrections made during our full audit. All claims and numbers below are reproduced by `verify.py` (exit code `0`, zero warnings under `python3 -W error -I`, runs in ~10 s isolated, stdlib/`numpy`/`scipy` only, no network).

---

## Response to Reviewer Request 1

> **Reviewer request 1:** *Please withdraw or restrict the claim that the $O(\kappa)$ effective Hamiltonian (System I) has deficiency indices $(0,2)$, no self-adjoint extension and a contracting evolution, because $h(x)$ is self-adjoint for each $x<0$ and so $h-(\varepsilon/2)x^4 h^2$ is self-adjoint by the spectral theorem; your computation covers only the leading-log generator $K_{\mathrm{LL}}$, any statement about escape or a missing late-time limit for the full System I quantum evolution needs its own argument, and the System I drift grows roughly quadratically rather than linearly at large $\xi$.*

### Changes Made

1. **Withdrew the false $(0,2)$ / non-self-adjointness / contracting-semigroup claim for full System I ($\hat{H}_{\mathrm{eff}}^{(1)}(x)$) and proved $(0,0)$ self-adjointness at every fixed $x < 0$:**
   - **Old claim** (`SOLUTION.md` Result item 1, Which open part, Section 3, Comparison with known results): Asserted that both $\hat{K}_{\mathrm{LL}}$ and the $\mathcal{O}(\kappa)$-truncated effective Hamiltonian $\hat{H}_{\mathrm{eff}}^{(1)}$ (System I) have deficiency indices $(n_+, n_-) = (0, 2)$, admit no self-adjoint extension, and generate a contracting semigroup with finite-time escape to $|u| = \infty$.
   - **New treatment** (`SOLUTION.md` Result items 1 & 4, Section 3.1–3.3, Verification, Comparison):
     - **Withdrawn** for full System I. In **Section 3.2**, we prove explicitly that for every fixed $x < 0$, $\hat{h}(x) = \frac{1}{2}(-\partial_y^2 + (1 - 2/x^2)y^2)$ is essentially self-adjoint on $C_c^\infty(\mathbb{R})$ (harmonic oscillator for $|x| > \sqrt{2}$, free kinetic operator for $|x| = \sqrt{2}$, inverted harmonic oscillator for $0 < |x| < \sqrt{2}$, which is limit-point at $\pm\infty$ by the Weyl/Faris–Lavine criterion and unitarily equivalent via metaplectic rotation to the self-adjoint dilation operator $\frac{1}{2}\Omega(q_+ p_+ + p_+ q_+)$). By the **spectral theorem** for the real Borel polynomial $g_x(\lambda) = \lambda - \frac{\varepsilon}{2}x^4\lambda^2$, $\hat{H}_{\mathrm{eff}}^{(1)}(x) = g_x(\hat{h}(x))$ is **self-adjoint** on $\mathcal{D}(\hat{h}(x)^2)$ with **deficiency indices $(n_+, n_-) = (0, 0)$** for every $x < 0$, generating a norm-preserving unitary group $e^{-\mathrm{i} t \hat{H}_{\mathrm{eff}}^{(1)}(x)}$ at fixed $x < 0$.
     - **Restricted** the $(0,2)$ deficiency-index proof (and contracting-semigroup / non-existence of a finite late-time limit proof) strictly to the **reduced first-order advection operators** obtained after discarding the higher-derivative quantum dispersion terms: the leading-log generator $\hat{K}_{\mathrm{LL}} = -\mathrm{i}(u^3\partial_u + \frac{3}{2}u^2)$ (exact $\|\phi_-\|_{L^2(0,\infty)}^2 = \frac{1}{2}$, $(0,2)$ on $L^2(\mathbb{R})$, $(0,1)$ on $L^2_{\mathrm{even}}(\mathbb{R})$) and the first-order slow-manifold advection truncation $\hat{H}_0 = -\frac{\mathrm{i}}{2}(v_u\partial_u + \partial_u v_u)$ of System I (whose finite integral $T_{\mathrm{I}}(1) = \int_1^\infty \mathrm{d}\xi/v_{\mathrm{I}}(\xi) = 1.2302408177 < \infty$ likewise gives $(0,2)$). We note explicitly that discarding $e^{-3s}\hat{H}_{-3} + e^{-6s}\hat{H}_{-6} + e^{-9s}\hat{H}_{-9}$ is a singular perturbation lowering the differential order from 4 to 1 and shifting fixed-$x$ deficiency indices from $(0,0)$ to $(0,2)$.
     - Verified in `verify.py` Section 4: metaplectic equivalence `rel||h - D_dilation|| = 1.51e-16` and `rel||[H_eff^(1), h]|| = 8.37e-17` at $x = -0.5$.

2. **Corrected the large-$\xi$ asymptotic growth of the System I drift from linear to exact quadratic:**
   - **Old statement** (`SOLUTION.md` Section 3, line 146): Falsely stated that $v_{\mathrm{I}}(\xi)$ "grows linearly as $v_{\mathrm{I}}(\xi) \sim c\,\xi$ at large $\xi$" (which would have made $\int^\infty \mathrm{d}\xi/v_{\mathrm{I}} = \infty$, contradicting finite-time classical escape!).
   - **New derivation** (`SOLUTION.md` Section 3.3): From the exact superhorizon ($k=0$) classical System I ODE $\mathrm{d}p_{\mathrm{I}}/\mathrm{d}\xi = (2Q\xi - 2p_{\mathrm{I}})/(Q p_{\mathrm{I}} - \xi)$ with $Q = 1 - \frac{1}{2}(p_{\mathrm{I}}^2 - 2\xi^2)$, matching orders $\mathcal{O}(\xi^1)$ and $\mathcal{O}(\xi^0)$ proves the exact **quadratic** asymptotic expansion:
     $$p_{\mathrm{I}}(\xi) = \sqrt{2}\,\xi - 2^{-1/4} + \left(\frac{3}{4} + \frac{1}{\sqrt{2}}\right)\xi^{-1} + \mathcal{O}(\xi^{-2}), \qquad Q_{\mathrm{I}}(\xi) = 2^{1/4}\,\xi - \sqrt{2} + \mathcal{O}(\xi^{-1}),$$
     $$v_{\mathrm{I}}(\xi) = Q_{\mathrm{I}}(\xi)p_{\mathrm{I}}(\xi) - \xi = 2^{3/4}\,\xi^2 - 4\,\xi + \mathcal{O}(1), \qquad 2^{3/4} = 1.681792830507\ldots$$
     This yields a strictly **finite** classical slow-manifold escape time $T_{\mathrm{I}}(\xi) = \frac{3}{4\xi^2} - \frac{5}{8}\ln\xi + C_{\mathrm{I}} + \mathcal{O}(\xi^2)$ with $C_{\mathrm{I}} = 0.2896646589$ and $T_{\mathrm{I}}(1) = 1.2302408177$.
   - Verified in `verify.py` Section 4 up to $\xi = 5000$: $\sqrt{2}\xi - p_{\mathrm{I}} = 0.840606 \to 2^{-1/4} = 0.840896$, $(r - r_0)\xi = -1.4535 \to -(\frac{3}{4} + \frac{1}{\sqrt{2}}) = -1.4571$, $v_{\mathrm{I}}/\xi^2 = 1.680994 \to 2^{3/4} = 1.681793$, $(v_{\mathrm{I}} - 2^{3/4}\xi^2)/\xi = -3.9919 \to -4.0$, and log-slope $\mathrm{d}\ln v_{\mathrm{I}}/\mathrm{d}\ln\xi = 2.000474 \to 2$.

3. **Provided an explicit, properly scoped argument for time-dependent System I dynamics and withdrew any unsupported claim of a rigorous quantum no-late-time-limit proof for full System I:**
   - **Time-dependent classical mechanism:** Contrasted fixed-$x$ evolution (where $\hat{h}(x)$ is conserved so classical trajectories grow only exponentially) with the time-dependent System I evolution, where the exact Heisenberg identity $\mathrm{d}\hat{h}/\mathrm{d}x = (2/x^3)\hat{y}^2 \le 0$ (classically $\frac{\mathrm{d}}{\mathrm{d}N}(e^{4N}k_0) = -2e^{4N}\xi^2 \le 0$) drives $Q = 1 - k_0 \to +\infty$ and finite-$N$ classical blowup ($p/\xi \to \sqrt{2}$) both on and off the slow manifold (verified for $\Delta p = 0, \pm 0.5, -2.0$ in `verify.py`).
   - **Full quantum System I PDE diagnostics:** Verified the exact unitary phase-removed operator identity $\hat{H}_s = \hat{H}_0 + e^{-3s}\hat{H}_{-3} + e^{-6s}\hat{H}_{-6} + e^{-9s}\hat{H}_{-9}$ (residual $1.962\times 10^{-12}$); showed via absorbing-boundary (CAP) Crank–Nicolson evolution that once wall checkerboard reflections are absorbed, full 4th-order System I tracks $\hat{H}_0$ to 5 digits at $s_0 = 2.0$ ($P(|u|<5) = 0.917796$ vs $0.917796$) and 3–4 digits at $s_0 = 0.5$ ($0.917186$); confirmed box-size growth of $2\langle u^2\rangle$ (`2.07085` $\to$ `2.77944`) with norm $= 1$ in unitary boxes and in direct untransformed comoving-frame evolution retaining $k^2$.
   - **Explicit scope restriction:** Explicitly stated in Result item 4 and Section 3.3 that we do **not** claim a rigorous functional-analytic proof of norm loss or a missing late-time limit for the full time-dependent 4th-order quantum System I PDE on $\mathbb{R}$ (given fixed-$x$ self-adjointness and high-momentum incoming branches of its 4th-order symbol). Instead, the necessity of returning to the exact all-orders WDW equation in Section 4 rests rigorously on the perturbative breakdown of the $\mathcal{O}(\kappa)$ truncation itself at $\xi = \mathcal{O}(1)$ (dropping $\mathcal{O}(\kappa^2)$ terms that shift $C_1$ by $+\frac{15}{4}$ and destroying the square-root Gribov horizon branch point at $2\varepsilon x^4 h = -1$).

---

## Response to Reviewer Request 2

> **Reviewer request 2:** *Please correct the slow-manifold derivation in Section 4: with $p=F'/3$ the relation $A'=-\xi p'$ does not follow and the printed equation $\mathrm{d}p/\mathrm{d}\xi = 2\xi/(p-\xi A)$ is incompatible with $p=\xi+O(\xi^3)$, whereas your $\tau$ system follows from $p=-F'/3$ and gives $\mathrm{d}p/\mathrm{d}\xi = (2\xi - 2pA)/(p-\xi A)$.*

### Changes Made

- **Corrected every sign and algebraic step in `SOLUTION.md` Section 4 (items 1 and 2):**

| Quantity / Relation | Old (erroneous) printed text in Section 4 | New (exact) derivation in Section 4 |
| :--- | :--- | :--- |
| Canonical momentum $p(\xi)$ | $p(\xi) := \frac{1}{3}F'(\xi)$ | $p(\xi) := -\frac{1}{3}F'(\xi)$ (matching Bunch–Davies $F(\xi) = 1 - \frac{3}{2}\xi^2 - \frac{1}{8}\xi^4 + \cdots \implies p = \xi + \frac{1}{6}\xi^3 - \cdots$) |
| $A(\xi)$ in terms of $F, p$ | $A(\xi) = F(\xi) - \xi p(\xi)$ | $A(\xi) = F(\xi) - \frac{1}{3}\xi F'(\xi) = F(\xi) + \xi p(\xi)$ |
| Spatial phase derivative | $\partial_\xi(-\frac{\mathrm{i}}{3}ZF) = -\mathrm{i}Zp(\xi)$ | $\partial_\xi(-\frac{\mathrm{i}}{3}ZF) = +\mathrm{i}Zp(\xi)$ |
| Derivative $A'(\xi)$ | $A'(\xi) = -\xi p'(\xi)$ (missing $F'-p$ term!) | $A'(\xi) = F'(\xi) + p(\xi) + \xi p'(\xi) = -2p(\xi) + \xi p'(\xi)$ |
| Slow-manifold ODE | $\dfrac{\mathrm{d}p}{\mathrm{d}\xi} = \dfrac{2\xi}{p - \xi A}$ (incompatible with $p = \xi + \mathcal{O}(\xi^3)$) | $\dfrac{\mathrm{d}p}{\mathrm{d}\xi} = \dfrac{2\xi - 2pA}{p - \xi A}$ (yields $p(\xi) = \xi + \frac{1}{6}\xi^3 - \frac{5}{72}\xi^5 + \frac{103}{1296}\xi^7 + \cdots$) |
| $\tau$-system consistency | Stated without consistent derivation | $\frac{\mathrm{d}\xi}{\mathrm{d}\tau} = p - \xi A$, $\frac{\mathrm{d}p}{\mathrm{d}\tau} = 2\xi - 2pA$, $\frac{\mathrm{d}A}{\mathrm{d}\tau} = (-2p + \xi p')(p - \xi A) = 2(\xi^2 - p^2)$, $\frac{\mathrm{d}N}{\mathrm{d}\tau} = A$ |
| $\mathcal{O}(Z^1)$ transport sign | Sign of $2p\partial_\xi\mathcal{A} + p'\mathcal{A}$ did not match $-\mathrm{i}Zp$ | Explicitly derived from $\partial_\xi(-\frac{\mathrm{i}}{3}ZF) = +\mathrm{i}Zp$, giving $2A(\partial_N - \xi\partial_\xi)\mathcal{A} + (3A - \xi A')\mathcal{A} + 2p\partial_\xi\mathcal{A} + p'\mathcal{A} = 0$ |

- **Added explicit programmatic verification in `verify.py` Section 3:**
  - Exact rational series (`fractions.Fraction`) proving $F(\xi) = 1 - \frac{3}{2}\xi^2 - \frac{1}{8}\xi^4 + \frac{5}{144}\xi^6 + \cdots$, $p(\xi) = -\frac{1}{3}F'(\xi) = \xi + \frac{1}{6}\xi^3 - \frac{5}{72}\xi^5 + \frac{103}{1296}\xi^7 + \cdots$, $A(\xi) = F(\xi) + \xi p(\xi) = 1 - \frac{1}{2}\xi^2 + \frac{1}{24}\xi^4 - \frac{5}{144}\xi^6 + \cdots$, and $A' = -2p + \xi p'$ identically.
  - Global verification along the DOP853 numerical trajectory on $(0, \xi_{\mathrm{tp}})$: $|A' - (-2p + \xi p')| \le 1.09\times 10^{-14}$, $|F' - (-3p)| \le 1.09\times 10^{-14}$, and $|\mathrm{d}p/\mathrm{d}\xi - (2\xi - 2pA)/(p - \xi A)| = 0$.
  - Note: all downstream numerical quantities from the $\tau$-system ($\xi_{\mathrm{tp}} = 1.476399235213$, $p_{\mathrm{tp}} = 1.832896451925$, $C_{\mathrm{WDW}} = -0.691236590669$, $\kappa_{\mathrm{WDW}} = 0.159633400149$, master formula, resurgence, peaks, and CMB matching) were already computed from the exact $\tau$-system and remain completely unchanged.

---

## Additional Audit Fixes (Literature Citations & Subleading Sign Typo)

During our primary-source verification against the downloaded arXiv TeX/HTML sources (`2011.06426`, `2306.14948`, `2412.19782`, `2205.09147`, `1901.08391`, `2406.11756`, `2608.07164`), we also identified and fixed:

1. **Printed equation and section numbers in `2011.06426` and `2306.14948`** (`SOLUTION.md` Which open part, Section 1, Verification, Comparison; `verify.py` Section 1):
   - Replaced accidental LaTeX source line numbers from the previous draft (`2011.06426` Eqs. 423, 513, 771, 791–792, 910, 921–922, 950; `2306.14948` Eqs. 538, 588, 760) with the true printed equation numbers verified directly against the TeX/HTML sources: `2011.06426` Eqs. (65), (79), (91) & (117), (121)–(122), (148), (150), (155) and `2306.14948` Eqs. (66), (74)–(75), (80)–(81), (95), (103).
   - Corrected `2011.06426` Section `IV.B.4` $\to$ Section `IV.D`.
   - Updated the earlier Physics Commons submissions entry in `## Comparison with known results` to record issue `#12907` (this revision).
2. **Subleading $\mathcal{O}(x^2)$ comoving-frame commutator sign** (`SOLUTION.md` Section 2):
   - Corrected $\frac{\mathrm{i}\varepsilon^2}{8}x^8[\hat{h}, \partial_x\hat{h}] = +\frac{\varepsilon^2}{2}x^2 u^2 - \frac{\mathrm{i}\varepsilon^2}{4}x^5(2u\partial_u + 1)$ to $-\frac{\varepsilon^2}{2}x^2 u^2 - \frac{\mathrm{i}\varepsilon^2}{4}x^5(2u\partial_u + 1)$ (since $(-\mathrm{i})(-\mathrm{i}) = -1$; suppressed by $x^2 = e^{-2N}$ so LL/NLL are unaffected; `verify.py` already used the exact sign in Section 2 and now also checks this comoving-frame identity explicitly to $5.93\times 10^{-5}$).
